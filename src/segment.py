"""Hàm suy luận dùng chung cho phân tích và API. Không học tham số ở đây."""
from pathlib import Path
import hashlib
import json
import joblib
import numpy as np
import pandas as pd
from .data import ROOT, FEATURES

DIR = ROOT / "models"
FILE = DIR / "segment.joblib"
CONFIG = DIR / "config.json"
RECEIPT = DIR / "manifest.json"


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_bundle():
    # Chỉ nạp tệp tin cậy của dự án, không nhận đường dẫn từ người gọi API.
    meta = json.loads(RECEIPT.read_text(encoding="utf-8"))
    if digest(FILE) != meta["sha256"]:
        raise ValueError("Mô hình không khớp với manifest.")
    bundle = joblib.load(FILE)
    if bundle["config"] != json.loads(CONFIG.read_text(encoding="utf-8")):
        raise ValueError("Cấu hình và mô hình khác phiên bản.")
    return bundle


def measure(pipe, frame):
    """Đo trong đủ sáu chiều sau tiền xử lý, không dùng tọa độ PCA."""
    distances = pipe.transform(frame[FEATURES])
    order = np.argsort(distances, axis=1, kind="stable")
    d1, d2 = np.take_along_axis(distances, order[:, :2], axis=1).T
    gap = (d2 - d1) / np.maximum(d2, 1e-12)
    return pd.DataFrame(dict(cluster=order[:, 0], distance=d1, second=d2, gap=gap),
                        index=frame.index)


def diagnose(bundle, frame):
    result = measure(bundle["pipeline"], frame)
    result["near"] = result.gap <= bundle["config"]["near_gap"]
    cutoffs = {i: p["far_threshold"] for i, p in bundle["profiles"].items()}
    result["far"] = result.distance > result.cluster.map(cutoffs)
    limits = bundle["ranges"]
    outside = pd.DataFrame({f: ~frame[f].between(*limits[f]) for f in FEATURES})
    result["outside"] = outside.apply(lambda r: ",".join(r.index[r]), axis=1)
    return result


def segment(bundle, values):
    x = pd.DataFrame([values], columns=FEATURES, dtype=float)
    row = diagnose(bundle, x).iloc[0]
    cid = int(row.cluster)
    profile = bundle["profiles"][cid]
    alerts = []
    if row.outside:
        alerts.append("Ngoài khoảng chi tiêu quan sát trên Train ở " + row.outside + ".")
    if row.near:
        alerts.append("Khoảng cách tới hai tâm gần bằng nhau. Cần đối chiếu cả hai hồ sơ.")
    if row.far:
        alerts.append("Xa tâm hơn ngưỡng 95% của cụm trên Train. Hồ sơ có thể ít đại diện.")
    pipe = bundle["pipeline"]
    scaler = pipe["scale"]
    z = pipe[:-1].transform(x)
    centers = pipe["km"].cluster_centers_
    coords = bundle["pca"].transform(z)[0]
    # Đây là các giá trị thật của Pipeline, không tính khoảng cách trên hình PCA.
    steps = dict(log_value=np.log1p(x.to_numpy()[0]).tolist(),
                 mean=scaler.mean_.tolist(), std=scaler.scale_.tolist(),
                 standardized=z[0].tolist(), centers=centers.tolist(),
                 squared_terms=np.square(z[0]-centers).tolist())
    status = "review" if row.far or row.outside else ("boundary" if row.near else "typical")
    if status!="typical":
        profile = {**profile, "interpretation": (
            "Hồ sơ bất thường. Chỉ tham khảo tâm gần nhất và kiểm tra lại số liệu trước khi tư vấn."
            if status=="review" else "Hai tâm gần như cách đều khách. Hãy đối chiếu cả hai hồ sơ trước khi tư vấn.")}
    if row.near and status=="review":
        profile["interpretation"] += " Hồ sơ cũng gần ranh giới hai nhóm."
    return dict(status=status, calculation=steps, pca=coords.round(6).tolist(), version=bundle["config"]["version"], cluster=cid, name=profile["name"],
                distance=round(float(row.distance), 6), second_distance=round(float(row.second), 6),
                relative_gap=round(float(row.gap), 6), near_boundary=bool(row.near),
                far_from_center=bool(row.far), outside_train=row.outside.split(",") if row.outside else [],
                warnings=alerts, profile=profile, unit="m.u./năm")
