"""Dữ liệu gốc và phép chia cố định của Project 22."""
from pathlib import Path
import hashlib
import io
import urllib.request
import zipfile

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parents[1] if "__file__" in globals() else Path.cwd()
RAW = ROOT / "data/raw/wholesale.csv"
OUT = ROOT / "reports"
FIG = OUT / "figures"
URL = "https://archive.ics.uci.edu/static/public/292/wholesale+customers.zip"
SHA = "c3d018c643565b85cee733c4a2ac76dd76e080e857cb23f0ccfcc2e15a6c17ef"
FEATURES = ["Fresh", "Milk", "Grocery", "Frozen", "Detergents_Paper", "Delicassen"]
VN = ["Đồ tươi", "Sữa", "Tạp hóa", "Đông lạnh", "Tẩy rửa và giấy", "Đặc sản"]
SPLIT_SEED = 42


def load_data():
    """Đọc bản có sẵn hoặc tải đúng tệp gốc. Không tự sửa dữ liệu sai."""
    if RAW.exists():
        content = RAW.read_bytes()
    else:
        with urllib.request.urlopen(URL, timeout=40) as response:
            with zipfile.ZipFile(io.BytesIO(response.read())) as archive:
                content = archive.read("Wholesale customers data.csv")
    if hashlib.sha256(content).hexdigest() != SHA:
        raise ValueError("CSV khác bản UCI đã kiểm chứng. Hãy kiểm tra phiên bản tệp.")
    df = pd.read_csv(io.BytesIO(content))
    if list(df) != ["Channel", "Region", *FEATURES] or df.shape != (440, 8):
        raise ValueError("Cấu trúc tệp không đúng với UCI 292.")
    if df.isna().any().any() or df.duplicated().any():
        raise ValueError("Có ô thiếu hoặc dòng trùng. Cần rà soát trước khi chia tập.")
    if not all(pd.api.types.is_integer_dtype(t) for t in df.dtypes):
        raise ValueError("Dữ liệu gốc phải chứa các số nguyên.")
    if (df[FEATURES] < 0).any().any() or not df.Channel.isin([1, 2]).all() or not df.Region.isin([1, 2, 3]).all():
        raise ValueError("Có giá trị ngoài miền hợp lệ.")
    RAW.parent.mkdir(parents=True, exist_ok=True)
    if not RAW.exists():
        RAW.write_bytes(content)
    df.index = pd.RangeIndex(1, len(df) + 1, name="row_id")
    return df


def split_data(df):
    """Tách theo dòng. Không phân tầng theo kênh hoặc vùng."""
    train, rest = train_test_split(df, train_size=308, random_state=SPLIT_SEED)
    val, test = train_test_split(rest, test_size=66, random_state=SPLIT_SEED)
    return train, val, test


def save_csv(frame, name):
    OUT.mkdir(parents=True, exist_ok=True)
    frame.to_csv(OUT / (name + ".csv"), index=False, encoding="utf-8-sig")


def prepare():
    df = load_data()
    train, val, test = split_data(df)
    parts = {"train": train, "validation": val, "test": test}
    manifest = pd.concat([pd.DataFrame({"row_id": frame.index, "split": key})
                          for key, frame in parts.items()]).sort_values("row_id")
    if not manifest.row_id.is_unique or len(manifest) != len(df):
        raise ValueError("Các tập chồng lấn hoặc thiếu dòng.")
    save_csv(manifest, "split")
    quality = pd.DataFrame([dict(rows=len(df), columns=len(df.columns),
                                 missing=int(df.isna().sum().sum()), duplicates=int(df.duplicated().sum()),
                                 negative=int((df[FEATURES] < 0).sum().sum()), removed=0)])
    save_csv(quality, "quality")
    print("Kiểm tra cấu trúc và chất lượng CSV gốc")
    print(quality.to_string(index=False))
    print("Số dòng mỗi tập", {k: len(v) for k, v in parts.items()})
    # Chỉ trả về sáu cột chi tiêu của hai tập được phép dùng hôm nay.
    return train[FEATURES].copy(), val[FEATURES].copy()


if __name__ == "__main__" and "__file__" in globals():
    prepare()
