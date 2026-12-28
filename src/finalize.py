"""Chạy bằng python -m src.finalize. Không đọc kết quả Test để chọn tham số."""
import json
import platform
import sklearn
import numpy as np
import pandas as pd
import joblib
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_samples
from threadpoolctl import threadpool_limits
from .data import FEATURES, OUT, SHA, SPLIT_SEED, load_data, split_data, save_csv
from .train import make_model, safe_silhouette
from .segment import CONFIG, FILE, RECEIPT, digest, measure, diagnose


def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False)+"\n", encoding="utf-8")


def parts():
    parts = split_data(load_data())
    manifest = pd.read_csv(OUT / "split.csv").set_index("row_id")
    for name, frame in zip(["train","validation","test"],parts):
        if set(manifest.index[manifest.split == name]) != set(frame.index):
            raise ValueError("Tập dữ liệu không khớp ngày 1.")
    return parts


def describe(train, labels, k):
    x = train[FEATURES]
    shares = 100*x.div(x.sum(axis=1), axis=0)
    medians = x.groupby(labels).median()
    records = []
    for cid, med in medians.iterrows():
        group = train[labels == cid]
        counts = {f"{f}_{j}":int((group[f]==j).sum())
                  for f, ids in [("Channel",[1,2]),("Region",[1,2,3])] for j in ids}
        records.append(dict(k=k, cluster=int(cid), count=len(group), **med.to_dict(), **counts))
    ratios = shares.groupby(labels).median().rename_axis("cluster").reset_index()
    ratios.insert(0,"k",k)
    return pd.DataFrame(records), ratios


def fit():
    cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
    if cfg["features"] != FEATURES or cfg["split_seed"] != SPLIT_SEED or cfg["k"] != 2:
        raise ValueError("Cấu hình không tương thích với báo cáo.")
    train, val, _ = parts()
    x = train[FEATURES]
    models, tables, shares, comparison = {}, [], [], []
    for k in [2,3]:
        m = make_model(cfg["mode"], k, cfg["n_init"], cfg["seed"]).fit(x)
        models[k] = m
        profile, share = describe(train, m["km"].labels_, k)
        tables.append(profile)
        shares.append(share)
        zval = m[:-1].transform(val[FEATURES])
        comparison.append(dict(k=k,seed=cfg["seed"],n_init=cfg["n_init"],
                          train_inertia=m["km"].inertia_,
                          validation_silhouette=safe_silhouette(zval, m.predict(val[FEATURES]))))
    save_csv(pd.concat(tables), "exp4_profiles")
    save_csv(pd.concat(shares), "exp4_median_shares_pct")
    save_csv(pd.DataFrame(comparison), "candidates")
    pipe = models[cfg["k"]]
    df = measure(pipe, x)
    profiles = {}
    for cid in range(cfg["k"]):
        group = train[df.cluster == cid]
        med = group[FEATURES].median().to_dict()
        grocery = med["Grocery"] > med["Fresh"]
        profiles[cid] = dict(
            name="Tạp hóa và sữa" if grocery else "Thực phẩm tươi và đông lạnh",
            count=len(group), median=med,
            channel_counts={str(j):int((group.Channel==j).sum()) for j in (1,2)},
            region_counts={str(j):int((group.Region==j).sum()) for j in (1,2,3)},
            far_threshold=float(df.loc[group.index, "distance"].quantile(cfg["far_quantile"])),
            interpretation=("Ưu tiên khảo sát nhu cầu bổ sung tạp hóa, sữa và vật tư vệ sinh."
                            if grocery else "Ưu tiên khảo sát lịch giao thực phẩm tươi và nhu cầu bảo quản lạnh."))
    z = pipe[:-1].transform(x)
    pca = PCA(n_components=2, svd_solver="full").fit(z)
    bundle = dict(config=cfg, pipeline=pipe, pca=pca, profiles=profiles,
                  ranges={f:[int(x[f].min()),int(x[f].max())] for f in FEATURES})
    save_csv(pd.DataFrame(pca.components_, columns=FEATURES).assign(
        axis=["PC1","PC2"],variance=pca.explained_variance_ratio_), "pca_axes")
    for name, frame in [("train",train),("validation",val)]:
        d = diagnose(bundle, frame)
        coords = pipe[:-1].transform(frame[FEATURES])
        d["silhouette"] = silhouette_samples(coords, d.cluster)
        d[["PC1","PC2"]] = pca.transform(coords)
        save_csv(d.reset_index(), "diagnostics_"+name)
    joblib.dump(bundle, FILE, compress=3)
    meta = dict(sha256=digest(FILE), dataset_sha256=SHA, python=platform.python_version(),
                sklearn=sklearn.__version__, train_size=len(x), profiles=profiles, ranges=bundle["ranges"],
                pca_variance=pca.explained_variance_ratio_.tolist(), config=cfg)
    write_json(RECEIPT,meta)
    print(pd.DataFrame(comparison).to_string(index=False))
    print("PCA",meta["pca_variance"])
    print("Ngưỡng xa tâm", [p["far_threshold"] for p in profiles.values()])
    return bundle


if __name__ == "__main__":
    with threadpool_limits(limits=1):
        fit()
