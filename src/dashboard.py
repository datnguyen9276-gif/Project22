"""Dựng dữ liệu hiển thị ngoại tuyến. Không đánh giá lại Test."""
import json
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits
from .data import ROOT, OUT, FEATURES
from .finalize import parts, write_json
from .segment import read_bundle, FILE, digest
from .train import make_model, safe_silhouette, SEEDS
from sklearn.metrics import adjusted_rand_score
from itertools import combinations

DEST = ROOT / "app" / "dashboard.json"


def share_experiment(train, validation, cfg):
    """Kiểm tra ảnh hưởng của quy mô bằng tỷ trọng. Chỉ dùng Train và Validation."""
    as_share = lambda x: x.div(x.sum(axis=1), axis=0)
    t, v = as_share(train), as_share(validation)
    labels, scores = [], []
    for seed in SEEDS:
        model = make_model("raw", cfg["k"], cfg["n_init"], seed).fit(t)
        y = model.predict(v)
        scores.append(safe_silhouette(v,y))
        labels.append(y)
    ari = [adjusted_rand_score(a,b) for a,b in combinations(labels,2)]
    ref = make_model("raw",cfg["k"],cfg["n_init"],cfg["seed"]).fit(t)
    return dict(centers=ref["km"].cluster_centers_.tolist(),
                sizes=np.bincount(ref["km"].labels_).tolist(),
                ari=float(np.mean(ari)), silhouette=float(np.mean(scores)))


def build():
    saved = read_bundle()
    cfg = saved["config"]
    final = json.loads((OUT / "test_final.json").read_text(encoding="utf-8"))
    if final["model_sha256"] != digest(FILE):
        raise ValueError("Mô hình đã thay đổi so với bản đánh giá.")
    train, validation, _ = parts()
    data = train[FEATURES]
    pca = saved["pca"]
    obj = {"model_sha":final["model_sha256"], "experiments":{}, "samples":{},
           "variance":pca.explained_variance_ratio_.tolist(), "test":final}
    obj["shareExperiment"] = share_experiment(data, validation[FEATURES], cfg)
    obj["distances"] = {}
    for part in ["train","validation","test"]:
        diag = pd.read_csv(OUT / f"diagnostics_{part}.csv")
        obj["samples"][part] = diag[["row_id","PC1","PC2","cluster","distance"]].round(5).values.tolist()
        # K = 2 dùng lại khoảng cách đã lưu, kể cả Test.
        for r in diag.itertuples():
            pair = [round(r.distance,6), round(r.second,6)]
            obj["distances"][str(r.row_id)] = pair if r.cluster==0 else pair[::-1]
    for k in range(2,9):
        if k == cfg["k"]:
            pipe = saved["pipeline"]
        else:
            pipe = make_model(cfg["mode"],k,cfg["n_init"],cfg["seed"]).fit(data)
        labels = pipe["km"].labels_
        if k==2:
            check=dict(zip(train.index,labels))
            assert all(check[row[0]]==row[3] for row in obj["samples"]["train"])
        distances = pipe.transform(data)
        profiles = []
        for i in range(k):
            group = train[labels==i]
            profiles.append(dict(id=i, n=len(group), median=group[FEATURES].median().tolist(),
                                 share=group[FEATURES].div(group[FEATURES].sum(axis=1),axis=0).mean().tolist(),
                                 channel=[int((group.Channel==j).sum()) for j in (1,2)],
                                 region=[int((group.Region==j).sum()) for j in (1,2,3)]))
        obj["experiments"][str(k)] = dict(profiles=profiles,
            labels={str(i):int(label) for i,label in zip(train.index,labels)},
            distances={str(idx):row.round(6).tolist() for idx,row in zip(train.index,distances)},
            centers=pca.transform(pipe["km"].cluster_centers_).round(5).tolist())
    for key,file in [("metrics","summary"),("groups","test_groups"),("base","baseline_k2")]:
        obj[key] = json.loads(pd.read_csv(OUT/(file+".csv")).to_json(orient="records"))
    obj["examples"]=json.loads((ROOT/"app/examples.json").read_text(encoding="utf-8"))
    write_json(DEST,obj)
    return obj


if __name__=="__main__":
    with threadpool_limits(limits=1):
        result=build()
        print("Số khách huấn luyện theo K", [sum(g["n"] for g in x["profiles"]) for x in result["experiments"].values()])

