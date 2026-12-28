"""Ba thí nghiệm ngày 1. Chạy từ thư mục dự án bằng python src/train.py."""
import os
os.environ.setdefault("LOKY_MAX_CPU_COUNT", "1")
if __package__:
    from .data import prepare, save_csv, FEATURES
else:
    from data import prepare, save_csv, FEATURES

from itertools import combinations
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score, silhouette_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler
from threadpoolctl import threadpool_limits

KS = range(2, 9)
SEEDS = range(10)
RESTARTS = (1, 10, 20)
MODES = ("raw", "log_scale")


def make_model(mode, k, n_init, seed):
    """Tạo pipeline mới cho mỗi lần chạy để tránh dùng lại trạng thái đã học."""
    if mode not in MODES:
        raise ValueError("Cách xử lý không hợp lệ")
    steps = []
    if mode == "log_scale":
        steps = [("log", FunctionTransformer(np.log1p, inverse_func=np.expm1)),
                 ("scale", StandardScaler())]
    km = KMeans(n_clusters=k, init="k-means++", n_init=n_init, random_state=seed,
                max_iter=300, tol=1e-4, algorithm="lloyd")
    return Pipeline(steps + [("km", km)])


def safe_silhouette(x, labels):
    count = len(np.unique(labels))
    return silhouette_score(x, labels) if 1 < count < len(x) else np.nan


def fit_once(train, val, ref_val, mode, k, n_init, seed):
    """Fit trên Train. Mọi nhãn Validation đều do predict sinh ra."""
    model = make_model(mode, k, n_init, seed)
    model.fit(train)
    km = model.named_steps["km"]
    labels = model.predict(val)
    # Không dùng fit_transform trên Validation.
    x_val = model[:-1].transform(val) if mode == "log_scale" else val.to_numpy()
    sizes = np.bincount(labels, minlength=k)
    record = dict(mode=mode, k=k, n_init=n_init, seed=seed,
                  inertia_train=km.inertia_, iterations=km.n_iter_,
                  sil_val=safe_silhouette(x_val, labels),
                  sil_ref=safe_silhouette(ref_val, labels),
                  train_min=int(np.bincount(km.labels_, minlength=k).min()),
                  val_min=int(sizes.min()), val_clusters=int((sizes > 0).sum()),
                  val_sizes="|".join(map(str, sizes)))
    return record, labels


def reference_space(train, val):
    # Không gian chung chỉ để so sánh hai bộ nhãn trong cùng hệ tọa độ.
    scaler = StandardScaler().fit(np.log1p(train))
    return scaler.transform(np.log1p(val))


def baseline(train, val):
    # Thống kê không chia cụm đã có trong bảng EDA. Không tính Silhouette cho K=1.
    ref = reference_space(train, val)
    with threadpool_limits(limits=1):
        rows = [fit_once(train, val, ref, mode, 2, "auto", 42)[0] for mode in MODES]
    table = pd.DataFrame(rows)
    save_csv(table, "baseline_k2")
    return table


def grid_search(train, val):
    """Giữ nguyên phép chia. Chỉ thay cách biểu diễn, K, số lần khởi tạo và seed."""
    ref = reference_space(train, val)
    runs, pairs, assignments = [], [], []
    with threadpool_limits(limits=1):
        for mode in MODES:
            for k in KS:
                for n_init in RESTARTS:
                    predictions = {}
                    for seed in SEEDS:
                        row, labels = fit_once(train, val, ref, mode, k, n_init, seed)
                        runs.append(row)
                        predictions[seed] = labels
                        assignments.append([mode, k, n_init, seed, *labels])
                    # ARI so sánh cặp phân hoạch kể cả khi mã cụm bị hoán đổi.
                    for a, b in combinations(SEEDS, 2):
                        pairs.append([mode, k, n_init, a, b,
                                      adjusted_rand_score(predictions[a], predictions[b])])
    keys = ["mode", "k", "n_init"]
    detail = pd.DataFrame(runs)
    ari = pd.DataFrame(pairs, columns=keys + ["seed_a", "seed_b", "ari"])
    labels = pd.DataFrame(assignments, columns=keys + ["seed"] + [f"row_{i}" for i in val.index])
    save_csv(detail, "runs")
    save_csv(ari, "ari_pairs")
    save_csv(labels, "validation_labels")
    table = detail.groupby(keys, as_index=False).agg(
        inertia_mean=("inertia_train", "mean"), inertia_sd=("inertia_train", "std"),
        sil_mean=("sil_val", "mean"), sil_sd=("sil_val", "std"),
        sil_min=("sil_val", "min"), sil_max=("sil_val", "max"),
        ref_mean=("sil_ref", "mean"), ref_sd=("sil_ref", "std"),
        train_min=("train_min", "min"), val_min=("val_min", "min"),
        val_clusters_min=("val_clusters", "min"), valid_seeds=("sil_val", "count"))
    stability = ari.groupby(keys, as_index=False).agg(
        ari_mean=("ari", "mean"), ari_min=("ari", "min"), ari_sd=("ari", "std"))
    summary = table.merge(stability, on=keys, validate="one_to_one")
    save_csv(summary, "summary")
    return summary


def compare(summary):
    # Cố định trước n_init=10 để minh họa. Giữ tất cả cấu hình trong summary.csv.
    view = summary[summary.n_init == 10]
    comparison = view.pivot(index="k", columns="mode", values="ref_mean").reset_index()
    comparison["delta"] = comparison.log_scale - comparison.raw
    save_csv(comparison, "exp1_common_space")
    main = view[view["mode"] == "log_scale"].copy()
    main["inertia_drop_pct"] = -100 * main.inertia_mean.pct_change()
    save_csv(main, "exp2_elbow")
    stability = summary[summary["mode"] == "log_scale"].copy()
    save_csv(stability, "exp3_stability")
    return comparison, main, stability


if __name__ == "__main__":
    from plots import eda, draw_results
    x_train, x_val = prepare()
    eda(x_train)
    print(baseline(x_train, x_val).round(4).to_string(index=False))
    results = grid_search(x_train, x_val)
    comparison, main, stability = compare(results)
    draw_results(comparison, main, stability)
    print(main.round(4).to_string(index=False))
