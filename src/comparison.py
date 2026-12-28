"""Thí nghiệm bổ sung sau khi chốt mô hình. Chạy python -m src.comparison.

Cố định K=2. Chỉ dùng Train và Validation. Không huấn luyện khi phục vụ web.
"""
from itertools import combinations

import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import cut_tree, dendrogram, linkage
from scipy.spatial.distance import cdist
from sklearn.cluster import KMeans
from sklearn.metrics import (adjusted_rand_score, calinski_harabasz_score,
                             davies_bouldin_score, silhouette_score)
from sklearn.mixture import GaussianMixture
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits

from .data import FEATURES, ROOT, save_csv
from .finalize import parts, write_json
from .segment import FILE, digest, read_bundle

METHODS = ("kmeans", "ward", "gmm")
TITLES = ("K-Means", "Ward", "GMM")
SEEDS = range(10)
SNAPSHOT = ROOT / "app/static/comparison.json"


def fit_pair(method, x, v, seed=42):
    """Học trên x. Với Ward, mở rộng sang v bằng tâm của hai nhánh Train."""
    if method == "ward":
        tree = linkage(x, method="ward", metric="euclidean")
        labels = cut_tree(tree, n_clusters=2).ravel()
        means = np.stack([x[labels == i].mean(axis=0) for i in (0, 1)])
        return labels, cdist(v, means).argmin(axis=1), tree
    if method == "gmm":
        m = GaussianMixture(n_components=2, covariance_type="full", n_init=20,
                            reg_covar=1e-6, max_iter=300, random_state=seed).fit(x)
        if not m.converged_:
            raise RuntimeError("GMM chưa hội tụ.")
        return m.predict(x), m.predict(v), None
    if method != "kmeans":
        raise ValueError(method)
    m = KMeans(n_clusters=2, init="k-means++", algorithm="lloyd", n_init=20,
               random_state=seed, max_iter=300, tol=1e-4).fit(x)
    return m.labels_, m.predict(v), None


def align(base_train, labels_train, labels_val):
    """Chỉ đồng bộ màu giữa ba hình bằng Train. Hoán vị 0/1 không đổi phân hoạch."""
    if np.sum(labels_train != base_train) > len(base_train) / 2:
        return 1 - labels_train, 1 - labels_val
    return labels_train, labels_val


def scores(x, labels):
    counts = np.bincount(labels, minlength=2)
    if len(counts) != 2 or not counts.min():
        raise ValueError("Phải có hai nhóm khác rỗng để tính các chỉ số.")
    return dict(n=len(x), sizes=counts.tolist(), minority=float(counts.min()/len(x)),
                ratio=float(counts.max()/counts.min()),
                sil=float(silhouette_score(x, labels)),
                db=float(davies_bouldin_score(x, labels)),
                ch=float(calinski_harabasz_score(x, labels)))


def ward_view(tree, train_labels):
    """Rút gọn 308 lá thành 12 nhánh. Vị trí và chiều cao giữ theo phép gộp thật."""
    d = dendrogram(tree, truncate_mode="lastp", p=12, no_plot=True)
    n = len(train_labels)
    nodes = [[i] for i in range(n)]
    for a, b, *_ in tree:
        nodes.append(nodes[int(a)] + nodes[int(b)])
    leaves = []
    for leaf in d["leaves"]:
        group = np.unique(train_labels[nodes[leaf]])
        if len(group) != 1:
            raise ValueError("Cây rút gọn đã gộp hai cụm khác nhau.")
        leaves.append(dict(n=len(nodes[leaf]), label=int(group[0])))
    level = float((tree[-2, 2]+tree[-1, 2])/2)
    return dict(leaves=leaves, x=d["icoord"], y=d["dcoord"], cut=level,
                last=float(tree[-1, 2]), previous=float(tree[-2, 2]))


def stability(train, val):
    """Kiểm tra riêng khởi tạo và thay đổi mẫu. Luôn so trên cùng Validation."""
    records = []
    many = {k: {} for k in METHODS}
    n = int(np.floor(.90 * len(train)))
    for mode in ("init", "subsample"):
        assignments = {k: [] for k in METHODS}
        for seed in SEEDS:
            if mode == "init":
                sub, start = train, seed
            else:
                ids = np.sort(np.random.default_rng(seed).choice(len(train), n, replace=False))
                sub, start = train[ids], 42
            scaler = StandardScaler().fit(sub)
            x, v = scaler.transform(sub), scaler.transform(val)
            for method in METHODS:
                if method == "ward" and mode == "init":
                    continue  # Ward không có khởi tạo ngẫu nhiên.
                _, labels, _ = fit_pair(method, x, v, start)
                assignments[method].append(labels)
        for method, sets in assignments.items():
            if not sets:
                many[method][mode] = None
                continue
            ari = []
            for a, b in combinations(SEEDS, 2):
                score = float(adjusted_rand_score(sets[a], sets[b]))
                ari.append(score)
                records.append(dict(method=method, variation=mode, a=a, b=b, ari=score))
            many[method][mode] = dict(mean=float(np.mean(ari)), low=min(ari),
                                      high=max(ari), pairs=len(ari))
    return many, records, n


def compare(train, validation, saved):
    """Dùng lại đúng scaler, PCA và K-Means đã chốt. Không có đối số Test."""
    if len(train) != 308 or len(validation) != 66 or not train.index.intersection(validation.index).empty:
        raise ValueError("Hai tập phải đúng kích thước và độc lập.")
    a, b = train[FEATURES], validation[FEATURES]
    km = saved["pipeline"]
    if km["km"].n_clusters != 2:
        raise ValueError("Thí nghiệm đặt trước K = 2.")
    with threadpool_limits(limits=1):
        x = km[:-1].transform(a)
        v = km[:-1].transform(b)
        raw_train, raw_val = np.log1p(a.to_numpy()), np.log1p(b.to_numpy())
        scaler = StandardScaler().fit(raw_train)
        np.testing.assert_allclose(x, scaler.transform(raw_train), atol=1e-10)
        np.testing.assert_allclose(v, scaler.transform(raw_val), atol=1e-10)
        reference, ref_val = km.predict(a), km.predict(b)
        np.testing.assert_array_equal(reference, km["km"].labels_)
        stats, pairs, n = stability(raw_train, raw_val)
        results, projections = [], {}
        for part, frame, z in (("train", a, x), ("validation", b, v)):
            xy = saved["pca"].transform(z)
            projections[part] = [[int(row), float(p), float(q)]
                                 for row, (p, q) in zip(frame.index, xy)]
        for method, name in zip(METHODS, TITLES):
            if method == "kmeans":
                t, u = reference, ref_val
            else:
                t, u, tree = fit_pair(method, x, v)
                t, u = align(reference, t, u)
                if method == "ward":
                    ward = ward_view(tree, t)
            record = dict(method=method, name=name, stability=stats[method])
            for split, z, labels, base in (("train", x, t, reference), ("validation", v, u, ref_val)):
                record[split] = dict(**scores(z, labels), labels=labels.tolist(),
                                     changed=int((labels != base).sum()))
            results.append(record)
    data = dict(model_sha=digest(FILE), k=2, seed=42, sub_n=n, seeds=list(SEEDS),
                methods=results, points=projections, ward=ward,
                corr=a.corr(method="pearson").to_numpy().tolist(), features=FEATURES,
                variance=saved["pca"].explained_variance_ratio_.tolist())
    return data, pairs


def run():
    train, validation, _ = parts()
    return compare(train, validation, read_bundle())


def score_table(data):
    rows = []
    for m in data["methods"]:
        for split in ("train", "validation"):
            r = m[split]
            rows.append(dict(method=m["name"], split=split, n=r["n"],
                             group_0=r["sizes"][0], group_1=r["sizes"][1],
                             minority_share=r["minority"], largest_to_smallest=r["ratio"],
                             silhouette=r["sil"], davies_bouldin=r["db"],
                             calinski_harabasz=r["ch"], changed_vs_kmeans=r["changed"]))
    return pd.DataFrame(rows)


def export(data, pairs):
    save_csv(score_table(data), "comparison_scores")
    save_csv(pd.DataFrame(pairs), "comparison_stability")
    rows = []
    for part, points in data["points"].items():
        for i, (row_id, x, y) in enumerate(points):
            rows.append(dict(row_id=row_id, split=part, PC1=x, PC2=y,
                             **{m["method"]: m[part]["labels"][i] for m in data["methods"]}))
    save_csv(pd.DataFrame(rows), "comparison_labels")
    write_json(SNAPSHOT, data)


if __name__ == "__main__":
    from .comparison_figures import render
    data, pairs = run()
    export(data, pairs)
    render(data)
    print(score_table(data).round(4).to_string(index=False))
