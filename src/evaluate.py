"""Đánh giá cuối một lần. Lần gọi sau chỉ đọc kết quả đã lưu."""
import json
import os
import pandas as pd
import numpy as np
from sklearn.metrics import silhouette_samples
from threadpoolctl import threadpool_limits
from .data import OUT, FEATURES, save_csv
from .segment import read_bundle, diagnose, FILE, digest
from .finalize import parts, write_json
from .train import make_model, safe_silhouette

RESULT = OUT / "test_final.json"


def evaluate():
    if RESULT.exists():
        saved = json.loads(RESULT.read_text(encoding="utf-8"))
        print("Đọc kết quả Test đã lưu, không chạy lại.")
        if saved["model_sha256"] != digest(FILE):
            print("Lưu ý: tệp mô hình đã thay đổi. Kết quả chỉ áp dụng cho bản có SHA trong báo cáo.")
        return saved
    bundle = read_bundle()
    train, _, test = parts()
    x = test[FEATURES]
    pipe = bundle["pipeline"]
    coord = pipe[:-1].transform(x)
    d = diagnose(bundle, test)
    d["silhouette"] = silhouette_samples(coord, d.cluster)
    d[["PC1","PC2"]] = bundle["pca"].transform(coord)
    results = []
    for name, model in [("baseline_raw",make_model("raw",2,"auto",42)),
                        ("baseline_log",make_model("log_scale",2,"auto",42)),
                        ("final",pipe)]:
        if name == "final":
            y = d.cluster.to_numpy()
            distances = d.distance.to_numpy()
        else:
            model.fit(train[FEATURES])
            distances_all = model.transform(x)
            y = distances_all.argmin(axis=1)
            distances = distances_all.min(axis=1)
        results.append(dict(model=name, silhouette_common=safe_silhouette(coord,y),
                            silhouette_native=safe_silhouette(x if name=="baseline_raw" else coord,y),
                            sum_squared_distance_native=float(distances@distances),
                            sizes=np.bincount(y,minlength=2).tolist()))
    table = d.groupby("cluster").agg(n=("gap","size"),mean_distance=("distance","mean"),
              mean_silhouette=("silhouette","mean"),near=("near","sum"),far=("far","sum"),
              negative=("silhouette",lambda a:int((a<0).sum()))).reset_index()
    save_csv(table, "test_groups")
    save_csv(d.reset_index(),"diagnostics_test")
    save_csv(pd.DataFrame(results),"test_comparison")
    result = dict(model_sha256=digest(FILE), config=bundle["config"], samples=len(x),
             comparisons=results, near=int(d.near.sum()), far=int(d.far.sum()),
             negative=int((d.silhouette<0).sum()), outside=int((d.outside!="").sum()),
             mean_distance=float(d.distance.mean()))
    write_json(RESULT,result)
    return result


if __name__ == "__main__":
    with threadpool_limits(limits=1):
        print(json.dumps(evaluate(), indent=2,ensure_ascii=False))
