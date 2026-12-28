"""Khởi động từ gốc dự án bằng python -m uvicorn app.main:app."""
import os
os.environ.setdefault("LOKY_MAX_CPU_COUNT","1")
from contextlib import asynccontextmanager
from typing import Annotated
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field, model_validator
from src.segment import read_bundle, segment
from src.data import FEATURES, ROOT
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from src.segment import FILE, digest
import json

STATIC = ROOT / "app" / "static"
SNAPSHOT = ROOT / "app" / "dashboard.json"

Money = Annotated[float, Field(strict=True, ge=0, allow_inf_nan=False, description="Chi tiêu năm (m.u.)")]
SAMPLE = dict(Fresh=5300, Milk=7800, Grocery=12000, Frozen=1000, Detergents_Paper=4800, Delicassen=1400)


class Spending(BaseModel):
    model_config = ConfigDict(extra="forbid", json_schema_extra={"examples":[SAMPLE]})
    Fresh: Money
    Milk: Money
    Grocery: Money
    Frozen: Money
    Detergents_Paper: Money
    Delicassen: Money

    @model_validator(mode="after")
    def positive_total(self):
        if not any(self.model_dump().values()):
            raise ValueError("Cần ít nhất một khoản chi dương.")
        return self


class Profile(BaseModel):
    name: str
    count: int
    median: dict[str,float]
    channel_counts: dict[str,int]
    region_counts: dict[str,int]
    far_threshold: float
    interpretation: str


class Calculation(BaseModel):
    log_value: list[float]
    mean: list[float]
    std: list[float]
    standardized: list[float]
    centers: list[list[float]]
    squared_terms: list[list[float]]


class Response(BaseModel):
    status: str
    calculation: Calculation
    version: str
    cluster: int
    name: str
    distance: float
    second_distance: float
    relative_gap: float
    near_boundary: bool
    far_from_center: bool
    outside_train: list[str]
    warnings: list[str]
    profile: Profile
    unit: str
    pca: list[float]


class Issue(BaseModel):
    field: str
    message: str


class Invalid(BaseModel):
    detail: list[Issue]


@asynccontextmanager
async def lifespan(app):
    try:
        app.state.model = read_bundle()
    except Exception as exc:
        raise RuntimeError("Không nạp được models/segment.joblib. Kiểm tra gói dự án và phiên bản thư viện.") from exc
    app.state.snapshot_ok = SNAPSHOT.is_file() and json.loads(
        SNAPSHOT.read_text(encoding="utf-8"))["model_sha"] == digest(FILE)
    yield


app = FastAPI(title="Project 22 · Phân khúc khách hàng bán sỉ",version="1.0.0",lifespan=lifespan,
              description="Gửi sáu khoản chi năm. Khoảng cách được đo sau log1p và chuẩn hóa.")


@app.middleware("http")
async def validate_media(request: Request, call_next):
    if request.method=="POST" and request.url.path.rstrip("/")=="/api/segment":
        media = request.headers.get("content-type","").split(";")[0].strip().lower()
        if media != "application/json":
            return JSONResponse(status_code=415,content={"detail":"Cần Content-Type application/json."})
    return await call_next(request)


@app.exception_handler(RequestValidationError)
async def invalid(request: Request, exc: RequestValidationError):
    translations = {"missing":"Thiếu khoản chi bắt buộc.", "extra_forbidden":"Trường không được phép.",
                    "float_type":"Phải gửi số, không gửi chuỗi, null hoặc boolean.",
                    "finite_number":"Giá trị phải hữu hạn.", "greater_than_equal":"Chi tiêu không thể âm.",
                    "json_invalid":"JSON không hợp lệ.", "value_error":"Cần ít nhất một khoản chi dương."}
    details = [{"field":".".join(str(v) for v in e["loc"][1:]) or "body",
                "message":translations.get(e["type"],"Cần đối tượng JSON có sáu khoản chi hợp lệ.")}
               for e in exc.errors()]
    status = 400 if any(e["type"]=="json_invalid" for e in exc.errors()) else 422
    return JSONResponse(status_code=status,content={"detail":details})


@app.get("/health")
def health(request: Request):
    return {"status":"ok","model_version":request.app.state.model["config"]["version"]}


@app.get("/api/model")
def metadata(request: Request):
    """Xem miền quan sát, ngưỡng và hồ sơ trên tập Train."""
    model=request.app.state.model
    return dict(config=model["config"], ranges=model["ranges"], profiles=model["profiles"],
                unit="m.u./năm", features=FEATURES,
                limits="Khoảng cách không phải xác suất. Cần rà soát hồ sơ có cảnh báo.")


@app.post("/api/segment",response_model=Response,
          responses={400:{"model":Invalid},422:{"model":Invalid},
                     415:{"description":"Cần Content-Type application/json"}})
def predict(data: Spending, request: Request):
    """Gán một khách theo tâm gần nhất. Không huấn luyện lại hoặc ghi dữ liệu khách."""
    return segment(request.app.state.model, data.model_dump())

app.mount("/static", StaticFiles(directory=STATIC), name="static")


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(STATIC / "index.html", headers={"Cache-Control":"no-cache"})


@app.get("/api/dashboard", response_class=FileResponse)
def dashboard(request: Request):
    """Kết quả tính sẵn. Thay đổi K trên giao diện không thay đổi Pipeline gán khách."""
    if not request.app.state.snapshot_ok:
        return JSONResponse(status_code=503,content={"detail":"Dữ liệu biểu đồ khác phiên bản mô hình. Kiểm tra các tệp trong gói."})
    return FileResponse(SNAPSHOT,media_type="application/json",headers={"Cache-Control":"no-cache"})
