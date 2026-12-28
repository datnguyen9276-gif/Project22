# Project 22 · Phân khúc khách hàng bán sỉ theo cơ cấu chi tiêu

**Học máy cơ bản · 12523W.1 · Ngày 1**  
Đã chạy trên Windows với Anaconda Python 3.13.9, scikit-learn 1.7.2. Thư mục có sẵn dữ liệu, bảng và biểu đồ. Có thể xem kết quả ngay mà không cần chạy lại.

## Mở bằng VS Code hoặc Jupyter

1. Giải nén toàn bộ, mở thư mục Project22. Mở `Project22_Ngay1.ipynb`.
2. Chọn kernel Python có đủ các thư viện. Với máy đã có môi trường phù hợp, bấm **Run All**. Notebook tự tạo các thư mục và ghi lại kết quả trong reports. Chạy từ thư mục dự án để dùng bản CSV đi kèm.
3. Nếu cần tạo môi trường mới, mở PowerShell tại thư mục có README này. Khuyến nghị Python 3.13. Các lệnh sau không thay đổi môi trường Python mặc định.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m jupyterlab
```

Trong VS Code có thể chọn kernel .venv thay cho lệnh mở JupyterLab cuối. Nếu thiếu CSV, cần mạng để tải lại từ UCI. Nếu checksum khác, hãy kiểm tra nguồn và định dạng xuống dòng thay vì bỏ kiểm tra.

## Chạy bằng mã Python

Trong môi trường đã cài đủ thư viện, đứng ở thư mục có README này. Chạy các lệnh dưới đây. Nếu dùng môi trường riêng chưa kích hoạt, thay python bằng `.\.venv\Scripts\python.exe`.

```powershell
python src/train.py
python -m unittest discover -s tests -v
```

Lệnh đầu tái tạo toàn bộ kết quả ngày 1. Lệnh thứ hai kiểm thử các bảng đã tạo và tính lại một cấu hình. Notebook và mã Python thực hiện cùng quy trình, chỉ cần chọn một cách chạy chính. Khi thay đổi seed, tập dữ liệu hoặc phiên bản thư viện cần tính lại bảng và cập nhật phần diễn giải.

## Mở tệp nào để xem kết quả?

| Mục đích | Tệp hoặc thư mục |
|---|---|
| Tóm tắt bài toán và cách bảo vệ lựa chọn | reports/Ngay1.md |
| Kiểm tra xuất xứ, đơn vị, từ điển biến | data/README.md |
| Đọc tệp, kiểm tra, chia tập | src/data.py |
| Pipeline, vòng lặp, so sánh độ ổn định | src/train.py |
| Vẽ 7 hình PNG | src/plots.py và reports/figures/ |
| Kiểm tra dòng thuộc tập nào | reports/split.csv, mã dòng bắt đầu từ 1 |
| Chất lượng, thống kê, ngoại lệ | reports/quality.csv, eda_train.csv, correlation.csv, outliers_train.csv |
| Mốc K = 2 | reports/baseline_k2.csv |
| 420 lượt thử và 42 cấu hình tổng hợp | reports/runs.csv, summary.csv |
| Nhãn Validation và 1.890 cặp seed | reports/validation_labels.csv, ari_pairs.csv |
| So sánh, Elbow và ổn định | reports/exp1_common_space.csv, exp2_elbow.csv, exp3_stability.csv |

Mã cụm bắt đầu từ 0 trong mỗi lần chạy, có thể đổi thứ tự giữa các seed. Cột val_sizes ghi số khách theo thứ tự mã cụm. sil_val dùng hệ tọa độ riêng của mô hình. sil_ref chấm lại cùng nhãn trên tọa độ log1p và chuẩn hóa. sd là độ lệch chuẩn mẫu. val_min trong bảng tổng hợp là kích thước cụm nhỏ nhất quan sát được trong các lượt. Ô trống đầu tiên của inertia_drop_pct do không có K liền trước trong dải thử.

## Phạm vi

Ngày 1 chỉ dùng Train và Validation để học và so sánh. Test được giữ riêng theo split.csv. Chưa chốt mô hình, chưa lưu mô hình phục vụ web. Khi làm tiếp, giữ nguyên phép chia, không dùng Channel, Region hoặc Test để chọn K. Thí nghiệm 4, phân tích lỗi chi tiết, đánh giá cuối, API, web, báo cáo chính thức và slide thuộc các ngày tiếp theo.

**Nguồn** — Cardoso, M. (2013). [Wholesale customers](https://doi.org/10.24432/C5030X). UCI Machine Learning Repository. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Tài liệu K-Means](https://scikit-learn.org/stable/modules/clustering.html#k-means).
