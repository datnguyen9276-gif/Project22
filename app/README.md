# API phân khúc · Phiên bản 1.0.0

Từ thư mục Project22 chạy `python -m uvicorn app.main:app --host 127.0.0.1 --port 8000` sau khi cài requirements.txt. Nếu dùng môi trường ảo, gọi Python trong môi trường đó. Không cần chạy notebook hoặc huấn luyện lại. Chỉ mở máy chủ trên máy cá nhân. Nhấn Ctrl+C trong terminal để dừng.

| Phương thức | Đường dẫn | Mục đích |
|---|---|---|
| GET | / | Trang tổng quan của Segma |
| GET | /api/dashboard | Kết quả PCA theo từng tập, hồ sơ K từ 2 đến 8 và thí nghiệm lưu sẵn |
| GET | /health | Kiểm tra máy chủ và phiên bản |
| GET | /api/model | Cấu hình, miền Train, ngưỡng, hồ sơ các cụm |
| POST | /api/segment | Nhận JSON của một khách và trả kết quả |
| GET | /docs | Tài liệu tương tác của FastAPI |
| GET | /openapi.json | Đặc tả máy đọc được, có bản kèm theo tại app/openapi.json |

## Thử nhanh

Mở http://127.0.0.1:8000/docs, chọn POST /api/segment, chọn Try it out rồi Execute. Nếu không có mạng để tải giao diện tài liệu, dùng PowerShell ở cửa sổ khác, mở đúng thư mục Project22.

```powershell
$cases = Get-Content -LiteralPath app/examples.json -Raw | ConvertFrom-Json
$body = $cases.gan_ranh_gioi | ConvertTo-Json
Invoke-RestMethod -Uri http://127.0.0.1:8000/api/segment -Method Post -ContentType 'application/json' -Body $body | ConvertTo-Json -Depth 6
```

Đổi gan_ranh_gioi thành tap_hoa, do_tuoi hoặc xa_tam để thử các tình huống khác. Các mẫu được tạo riêng để demo.

### Ví dụ yêu cầu

```json
{"Fresh":5300,"Milk":7800,"Grocery":12000,"Frozen":1000,"Detergents_Paper":4800,"Delicassen":1400}
```

Mỗi khoản là số hữu hạn, không âm, cùng đơn vị m.u. trên một năm. Cần ít nhất một khoản dương để có cơ cấu chi tiêu. Không gửi Channel, Region, ID hay chuỗi biểu diễn số. Giữ đúng chính tả Delicassen theo tệp gốc. Giới hạn min–max thực nghiệm xem qua /api/model. Giá trị hợp lệ nằm ngoài khoảng Train sẽ có cảnh báo, không bị thay bằng số khác.

Trên giao diện, 4.800,50 là bốn nghìn tám trăm phẩy năm. Gửi trực tiếp qua API phải dùng số JSON 4800.50. Dấu chấm trong số JSON là dấu thập phân.

### Ví dụ kết quả rút gọn

```json
{"status":"typical","cluster":0,"name":"Tạp hóa và sữa","distance":0.304103,"second_distance":2.735285,"relative_gap":0.888822,"near_boundary":false,"far_from_center":false,"outside_train":[],"warnings":[]}
```

Trường pca gồm hai tọa độ trình bày trên bản đồ, tính sau khi gán cụm. Xem app/response.json để thấy phản hồi đầy đủ gồm phiên bản, đơn vị và profile. Trường profile.median chứa trung vị sáu khoản trên thang gốc của các khách Train thuộc cụm. profile.channel_counts và region_counts mô tả số khách theo mã trong data/README.md. distance và second_distance là khoảng cách Euclid sau log1p và chuẩn hóa, không tính bằng tiền. relative_gap là chênh lệch chia cho khoảng cách thứ hai, không phải độ tin cậy.

Trường `status` nhận `typical` với khách thông thường, `boundary` nếu chênh lệch tương đối không quá 10%, hoặc `review` nếu ngoài miền huấn luyện hay xa hơn phân vị 95% của khoảng cách trong cụm. Khi cùng có nhiều dấu hiệu, `review` được ưu tiên. Xem thêm các cờ và `warnings` để biết từng nguyên nhân.

Trường `calculation` chứa log_value, mean, std, standardized, centers và squared_terms, theo thứ tự sáu đặc trưng của /api/model. Mỗi hàng trong centers và squared_terms tương ứng một mã cụm. Lấy căn của tổng một hàng squared_terms để kiểm tra khoảng cách tới tâm đó.

| HTTP | Khi nào xảy ra |
|---|---|
| 200 | Đã gán cụm. Xem thêm warnings nếu có |
| 400 | Sai cú pháp JSON |
| 405 | Sai phương thức, chẳng hạn GET thay cho POST |
| 415 | Thiếu hoặc sai Content-Type application/json |
| 422 | Thiếu hoặc thừa trường, số âm, sai kiểu, số không hữu hạn hoặc tất cả bằng 0 |

Ví dụ khi Milk âm, phản hồi 422 là `{"detail":[{"field":"Milk","message":"Chi tiêu không thể âm."}]}`.

Ứng dụng đọc mô hình khi khởi động, không ghi dữ liệu khách xuống đĩa. Tệp Joblib chỉ nên nạp từ bản phát hành tin cậy. Nếu thiếu tệp hoặc sai checksum, máy chủ dừng khi khởi động để tránh trả kết quả sai.

## Màn hình Đối chứng

Trên trang chính, chọn **Đối chứng** hoặc mở `/#doi-chung`. Trang dùng `/static/comparison.json` được tính trước bởi `python -m src.comparison`, kiểm tra phiên bản mô hình với dữ liệu của `/api/dashboard`. Chạy lệnh bằng môi trường đầy đủ trong requirements.txt nếu cần tái tạo hình và các bảng. Chạy web thông thường chỉ cần requirements-web.txt.

Đối chứng chỉ dùng hai tập Train và Validation. Chuyển tập ở đầu trang để đổi bảng điểm, quy mô, danh sách khách và ba hình chiếu. Cây Ward và tương quan dùng riêng Train. Độ ổn định được đo trên Validation. Cả hai phương pháp Ward và GMM chỉ dùng cho phân tích ngoại tuyến. API `POST /api/segment` vẫn gán khách bằng K-Means K = 2.
