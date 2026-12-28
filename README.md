# Project 22 · Phân khúc khách hàng bán sỉ theo cơ cấu chi tiêu

**Học máy cơ bản · 12523W.1 · Website Segma và API chạy trên máy cá nhân**

## 1. Mở website trên Windows

1. Giải nén toàn bộ tệp ZIP vào thư mục có quyền ghi. Để tránh ghi đè các thay đổi riêng, giữ bản cũ ở thư mục khác. Mở thư mục Project22 vừa giải nén.
2. Với Python 3.11–3.13 đã có trong PATH hoặc Python Launcher, nhấp đúp **Chay_Web.cmd**. Lần đầu cần Internet để cài thư viện cho web vào .venv. Phông chữ, biểu đồ, dữ liệu và mô hình đều có sẵn trong dự án.
3. Đợi trình duyệt tự mở. Nếu trình duyệt không mở, sao chép địa chỉ Website hiện trong cửa sổ lệnh. Mặc định là http://127.0.0.1:8000/ và chương trình thử các cổng kế tiếp nếu cổng này bận. Giữ cửa sổ lệnh mở trong lúc demo. Nhấn Ctrl+C để tắt.
4. Muốn xem API, nhấn Tài liệu API ở chân trang. Trang Swagger /docs cần mạng để tải thư viện hiển thị. Năm màn hình chính hoạt động không cần Internet sau khi cài đặt.

Không mở trực tiếp file HTML hoặc dùng Live Server. Frontend được phục vụ cùng FastAPI. Chay_API.cmd cũ vẫn có thể khởi động thủ công ở cổng 8000.

### Trình tự demo

1. **Tổng quan**. Lọc 440 khách theo tập và chọn từng cụm trên thanh thống kê. Bản đồ và số lượng dùng cùng tập được chọn. Bảng mô tả bên dưới luôn dùng 308 khách huấn luyện. Chọn “Xem ví dụ từ tập huấn luyện” để so sánh khoảng cách PCA với sáu chiều thật của khách #69.
2. **Phân tích khách**. Chọn mẫu để chạy ngay, hoặc nhập đủ sáu khoản cùng năm và đơn vị rồi nhấn Phân tích khách. Web hiểu 4800 và 4.800 là bốn nghìn tám trăm. Dùng dấu phẩy cho phần lẻ, ví dụ 4.800,50. Mỗi ô nhận tối đa 12 chữ số nguyên và 2 chữ số thập phân. Điền 0 cho khoản không có chi tiêu. Xem tổng năm trước khi gửi.
3. **Xem quá trình tính toán**. Kiểm tra sáu giá trị log1p, tham số chuẩn hóa, tọa độ hai tâm và từng số hạng của khoảng cách. Thử thêm mẫu gần ranh giới và xa tâm. Khi có cảnh báo, đối chiếu cả hai hồ sơ và kiểm tra số liệu trước khi đưa ra đề xuất bán hàng.
4. **So sánh cụm**. Đổi K từ 2 đến 8, chọn một cụm, xem trung vị, tỷ trọng, kênh và khu vực hoặc xuất bảng CSV. Mỗi tỷ trọng là trung bình tỷ lệ chi của từng khách. Các cách chia đã tính trước trên tập huấn luyện với seed 42, n_init = 20. Mã cụm chỉ có ý nghĩa trong từng phương án. Thay đổi K trên trang này không đổi mô hình gán khách mới.
5. **Đánh giá mô hình**. Chọn n_init để xem thực nghiệm theo K. Đồ thị ARI so sánh ba cấu hình với 10 seed trên cùng tập xác thực. Kết quả kiểm thử cuối và thẻ mô hình đọc từ tệp đã lưu. Ở phần “Nếu khách chỉ chi bằng một phần tư?”, nhấn **Thử hai mức chi** để kiểm tra ảnh hưởng của quy mô.

6. **Đối chứng**. Mở **Xác thực (66)**, xem các chỉ số, chọn **Tô nổi 9 khách** rồi mở danh sách. Khách #138 được K-Means xếp vào cụm 0, Ward và GMM vào cụm 1. Đổi sang **Huấn luyện (308)** để xem quy mô hai nhóm. Phía dưới có độ ổn định, cây Ward và ma trận tương quan Pearson. Chọn một ô của ma trận để đọc hệ số.

### So sánh sau khi đã chốt mô hình

Mục 12–15 trong [notebook](Project22_KMeans.ipynb) trả lời câu hỏi nếu giữ nguyên dữ liệu, K và tiền xử lý thì kết quả thay đổi thế nào khi đổi thuật toán. Không chấm lại Test. Điểm dưới đây tính trên **cùng 66 khách Validation**, sau log1p và chuẩn hóa theo 308 khách Train. K = 2, seed 42 cho hai thuật toán có khởi tạo ngẫu nhiên.

| Thuật toán | Silhouette ↑ | Davies–Bouldin ↓ | Calinski–Harabasz ↑ | Quy mô | Số khách khác K-Means |
|---|---:|---:|---:|---:|---:|
| K-Means | 0,2836 | 1,3000 | 29,7925 | 28 / 38 | 0 |
| Ward | 0,2692 | 1,3243 | 28,2299 | 28 / 38 | 4 |
| GMM | 0,2557 | 1,3715 | 26,2379 | 28 / 38 | 6 |

K-Means có điểm thuận lợi nhất trên ba thước đo hình học trong thí nghiệm này. Các nhóm còn chồng lấn. Chưa thể kết luận về doanh thu hoặc tính tối ưu với nhà phân phối khác. Hai tập khách khác K-Means có một khách chung nên tổng cộng có 9 khách khác nhau. Các mã nhóm được ghép theo mức trùng tối đa với K-Means trên Train, chỉ để đồng nhất màu giữa các hình.

![Ba phương pháp trên cùng khách xác thực](reports/figures/12_validation_models.png)

- **K-Means** dùng mô hình đã lưu và khoảng cách Euclid sáu chiều. Đây là phương pháp duy nhất dùng cho API gán khách hàng mới.
- **Ward** gộp các nhánh trên Train. Để gán Validation, dùng quy tắc bổ sung là chọn tâm trung bình của nhánh Train gần nhất. [Cây Ward](reports/figures/13_ward_tree.png) rút gọn 308 lá thành 12 nhánh, đường cắt ở giữa hai lần gộp cuối.
- **GMM** dùng hai thành phần Gaussian với hiệp phương sai đầy đủ, tối đa 300 vòng, 20 lần khởi tạo. Chọn thành phần có xác suất hậu nghiệm lớn nhất để tính điểm.
- **Quy mô cụm.** So tỷ trọng nhóm nhỏ và tỷ lệ nhóm lớn / nhóm nhỏ. Không có nhãn phân khúc thật. Vì thế không dùng F1 phân loại, không tạo thêm khách bằng SMOTE. Channel và Region chỉ mô tả sau phân cụm.
- **Độ ổn định.** Đổi seed từ 0 đến 9 trên cùng Train cho ARI trung bình 1 ở K-Means và GMM. Ward không có khởi tạo ngẫu nhiên. Đổi mẫu Train 10 lần, mỗi lần rút 277 khách không hoàn lại, học lại bộ chuẩn hóa và ba thuật toán trên cùng mẫu. ARI trung bình trên 45 cặp phân hoạch Validation lần lượt là 0,9359 (K-Means), 0,8349 (Ward), 0,8190 (GMM). Khi đổi mẫu, độ ổn định có thể giảm dù các khởi tạo trùng khớp. Đây không phải tỷ lệ phân loại đúng.

### Ý nghĩa của cơ cấu chi tiêu

Mô hình chính dùng sáu mức chi sau log1p và chuẩn hóa. Giữ nguyên tỷ trọng và thay đổi quy mô vẫn có thể làm đổi cụm. Thí nghiệm phụ dùng K-Means trên sáu tỷ trọng của mỗi khách, chỉ dùng tập huấn luyện và xác thực. Tâm A và B áp dụng cho riêng thí nghiệm này. Không so trực tiếp Silhouette tính trên hai hệ tọa độ khác nhau. Không dùng kết quả kiểm thử để điều chỉnh thí nghiệm phụ.

Xem mã trong app/static, app/main.py, src/segment.py và src/dashboard.py. Vị trí PCA của khách mới được tính bởi API từ phép chiếu đã lưu, độc lập với quyết định gán cụm trong sáu chiều. Nguồn font Be Vietnam Pro đi kèm theo SIL Open Font License trong app/static/files/OFL.txt. Đồ thị SVG được dựng trực tiếp từ dữ liệu.

Mở **Project22_KMeans.ipynb** để xem quá trình học máy và các kết quả đã chạy, gồm đối chứng ở cuối notebook. Thư mục app chứa ví dụ yêu cầu, phản hồi và đặc tả API.

## 2. Cách chạy thủ công

Trong PowerShell tại thư mục có README này, tạo môi trường riêng một lần nếu chưa có. Dùng requirements-web.txt nếu chỉ chạy web, hoặc requirements.txt để có cả Jupyter, biểu đồ và thí nghiệm. Nếu đã dùng Chay_Web.cmd, có thể bỏ dòng tạo môi trường và chỉ cài thêm gói đầy đủ khi cần notebook.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Trong VS Code chọn kernel của .venv rồi Run All, hoặc mở JupyterLab bằng `.\.venv\Scripts\python.exe -m jupyterlab`. Chạy notebook sẽ tái tạo thí nghiệm Train và Validation. Các ô Test chỉ đọc kết quả đã lưu. Không mở riêng notebook ở thư mục khác.

Chạy máy chủ bằng lệnh sau nếu chưa dùng Chay_Web.cmd hoặc Chay_API.cmd.

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Chạy bộ kiểm thử bằng `.\.venv\Scripts\python.exe -m unittest discover -s tests -v`. Các kiểm thử không dự đoán lại trên Test.

## 3. Tái lập và kiểm tra kết quả

Trong môi trường Python đã cài yêu cầu, thực hiện trên **bản sao** nếu muốn huấn luyện lại. Các lệnh dưới đây dùng python của môi trường đã kích hoạt.

| Lệnh | Tác dụng |
|---|---|
| python src/data.py | Kiểm tra CSV, tải lại nếu thiếu và tạo split.csv |
| python src/train.py | EDA, các mốc và 420 lượt thử trên Train/Validation |
| python -m src.finalize | Học lại Pipeline trên Train, tạo hồ sơ và PCA, ghi đè mô hình trong bản sao |
| python -m src.evaluate | Đọc báo cáo Test đã lưu. Chỉ đánh giá khi chưa tồn tại báo cáo cuối |
| python -m src.figures | Dựng lại hình 08–11 từ các bảng đã lưu |
| python -m src.dashboard | Dựng app/dashboard.json từ Train, Validation và kết quả đã lưu trước khi bật website |
| python -m src.comparison | Tái tạo các bảng đối chứng, dữ liệu trang Đối chứng và hình 12–13 từ Train và Validation |\n| python -m unittest discover -s tests -v | Kiểm tra xử lý dữ liệu, mô hình, kết quả và API |

Để tái lập độc lập từ đầu, dùng một thư mục mới chỉ có mã nguồn src, app (gồm static), tests, launch.py, requirements.txt, dữ liệu data và models/config.json. Chạy lần lượt các lệnh trên. Không dùng kết quả Test để chỉnh tham số. Không ghi đè kết quả gốc. Nếu tái huấn luyện bằng môi trường khác, thứ tự mã cụm, số thực và checksum có thể thay đổi.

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
| reports/comparison_scores.csv | Điểm và quy mô riêng cho từng phương pháp trên Train và Validation |
| reports/comparison_labels.csv | Mã nhóm và tọa độ PCA của 374 khách thuộc hai tập trên |
| reports/comparison_stability.csv | 225 cặp ARI theo thuật toán và phép thử độ ổn định |
| app/static/comparison.json | Dữ liệu vẽ biểu đồ, mức cắt của cây, ma trận và điểm đối chứng |
| reports/figures/ | 13 hình PNG có nhãn tiếng Việt |
| models/ | Joblib, cấu hình, manifest và thẻ mô hình |
| app/ | Năm màn hình, FastAPI, đặc tả OpenAPI, dữ liệu hiển thị, hướng dẫn và mẫu |
| tests/ | Kiểm thử bằng unittest |

**Nhật ký giai đoạn 2.** Ngày 25/12/2026, tiếp tục trên cùng kho Git. Hoàn tất hồ sơ, khóa cấu hình trước Test, lưu mô hình, tạo biểu đồ, xây API và kiểm thử. Công cụ hỗ trợ là ChatGPT/Codex. Kết quả được kiểm tra bằng notebook, kiểm thử tự động và yêu cầu HTTP cục bộ. Ghi thời gian làm việc cá nhân theo thực tế.

**Nguồn** — Cardoso, M. (2013). [Wholesale customers](https://doi.org/10.24432/C5030X). UCI Machine Learning Repository. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Xem thêm [K-Means](https://scikit-learn.org/stable/modules/clustering.html#k-means).

**Nhật ký bổ sung ngày 29/12/2026.** Bổ sung đối chứng Ward và GMM, kiểm tra độ ổn định khi đổi mẫu, cây Ward, ma trận tương quan và kiểm thử trên Segma. Công cụ hỗ trợ là ChatGPT/Codex. Giữ nguyên dữ liệu gốc, mô hình chính và kết quả Test đã lưu.
