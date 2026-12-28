# Project 22 · Phân khúc khách hàng bán sỉ theo cơ cấu chi tiêu

**Học máy cơ bản · 12523W.1 · Đã hoàn tất ngày 1 và ngày 2 đến hết buổi chiều**

Giải nén toàn bộ rồi mở thư mục **Project22** trong VS Code. Gói đã chứa dữ liệu, mô hình, 11 hình, kết quả và API. Có thể chạy API ngay mà không huấn luyện lại. Chưa triển khai giao diện của buổi tối.

## 1. Mở trước tệp nào?

- **Xem bài làm** — mở Project22_KMeans.ipynb. Các mục 1–6 là ngày 1, mục 7–10 là sáng ngày 2, mục 11 là chiều ngày 2. Các ô đã có kết quả.
- **Thử API trên Windows** — với Python 3.13 sẵn trong PATH, nhấp đúp Chay_API.cmd. Lần đầu chương trình có thể cần mạng để cài thư viện vào .venv trong thư mục này. Đợi dòng Application startup complete, mở http://127.0.0.1:8000/docs rồi chọn POST /api/segment → Try it out → Execute. Dừng bằng Ctrl+C. Trang /docs là tài liệu API.
- **Đọc kết quả ngắn** — mở models/README.md và reports/selection.md. Để xem ví dụ trả về, mở app/response.json.

## 2. Cách chạy thủ công

Đã kiểm tra trên Windows, Python 3.13.9 và scikit-learn 1.7.2. Trong PowerShell tại thư mục có README này, tạo môi trường riêng một lần nếu chưa có.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Trong VS Code chọn kernel của .venv rồi Run All, hoặc mở JupyterLab bằng `.\.venv\Scripts\python.exe -m jupyterlab`. Chạy notebook sẽ tái tạo thí nghiệm Train và Validation. Các ô Test chỉ đọc kết quả đã lưu. Không mở riêng notebook ở thư mục khác.

Chạy máy chủ bằng lệnh sau nếu chưa dùng Chay_API.cmd.

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Chạy 13 kiểm thử bằng `.\.venv\Scripts\python.exe -m unittest discover -s tests -v`. Các kiểm thử không dự đoán lại trên Test.

## 3. Tái lập và kiểm tra kết quả

Trong môi trường Python đã cài yêu cầu, thực hiện trên **bản sao** nếu muốn huấn luyện lại. Các lệnh dưới đây dùng python của môi trường đã kích hoạt.

| Lệnh | Tác dụng |
|---|---|
| python src/data.py | Kiểm tra CSV, tải lại nếu thiếu và tạo split.csv |
| python src/train.py | EDA, các mốc và 420 lượt thử trên Train/Validation |
| python -m src.finalize | Học lại Pipeline trên Train, tạo hồ sơ và PCA, ghi đè mô hình trong bản sao |
| python -m src.evaluate | Đọc báo cáo Test đã lưu. Chỉ đánh giá khi chưa tồn tại báo cáo cuối |
| python -m src.figures | Dựng lại hình 08–11 từ các bảng đã lưu |
| python -m unittest discover -s tests -v | Kiểm tra xử lý dữ liệu, mô hình, kết quả và API |

Để tái lập độc lập từ đầu, dùng một thư mục mới chỉ có mã nguồn src, app, tests, requirements.txt, dữ liệu data và models/config.json. Chạy lần lượt các lệnh trên. Không dùng kết quả Test để chỉnh tham số. Không ghi đè kết quả gốc. Nếu tái huấn luyện bằng môi trường khác, thứ tự mã cụm, số thực và checksum có thể thay đổi.

## 4. Tra cứu hồ sơ

| Vị trí | Nội dung |
|---|---|
| data/README.md | Nguồn, giấy phép, checksum, từ điển dữ liệu và kiểm tra chất lượng |
| reports/Ngay1.md | Nhận xét ban đầu và gợi ý vấn đáp |
| reports/split.csv, quality.csv, eda_train.csv, outliers_train.csv, correlation.csv | Phép chia, chất lượng, thống kê chỉ trên Train |
| reports/baseline_k2.csv, runs.csv, summary.csv | Mốc và 42 cấu hình tổng hợp |
| reports/validation_labels.csv, ari_pairs.csv | Nhãn Validation và 1.890 cặp seed |
| reports/exp1… đến exp4… | Bốn thí nghiệm bắt buộc, gồm trung vị tiền, tỷ trọng, kênh và vùng |
| reports/candidates.csv, selection.md | So sánh K = 2 và 3 với seed triển khai và lý do chốt |
| reports/diagnostics_*.csv, pca_axes.csv | Khoảng cách, cờ cảnh báo, Silhouette từng dòng, PCA |
| reports/test_final.json, test_groups.csv, test_comparison.csv | Kết quả cuối trên 66 khách và đối chiếu baseline |
| reports/figures/ | 11 hình PNG có nhãn tiếng Việt |
| models/ | Joblib, cấu hình, manifest và thẻ mô hình |
| app/ | FastAPI, đặc tả OpenAPI, hướng dẫn, bốn mẫu thử và phản hồi |
| tests/ | Kiểm thử bằng unittest |

**Nhật ký giai đoạn 2.** Ngày 25/12/2026, tiếp tục trên cùng kho Git. Hoàn tất hồ sơ, khóa cấu hình trước Test, lưu mô hình, tạo biểu đồ, xây API và kiểm thử. Công cụ hỗ trợ là ChatGPT/Codex. Kết quả được kiểm tra bằng notebook, kiểm thử tự động và yêu cầu HTTP cục bộ. Ghi thời gian làm việc cá nhân theo thực tế.

**Nguồn** — Cardoso, M. (2013). [Wholesale customers](https://doi.org/10.24432/C5030X). UCI Machine Learning Repository. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Xem thêm [K-Means](https://scikit-learn.org/stable/modules/clustering.html#k-means).
