# Hồ sơ dữ liệu • UCI 292

**Nguồn** — Cardoso, M. (2013). [Wholesale customers](https://archive.ics.uci.edu/dataset/292/wholesale+customers) [Dataset]. UCI Machine Learning Repository. [DOI 10.24432/C5030X](https://doi.org/10.24432/C5030X). Tải ngày 25/12/2026. Giấy phép [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Khi chia sẻ lại cần ghi nguồn, liên kết giấy phép và nêu các thay đổi.

- [Gói ZIP gốc](https://archive.ics.uci.edu/static/public/292/wholesale+customers.zip) chứa `Wholesale customers data.csv`. Bản lưu `raw/wholesale.csv` chỉ đổi tên, giữ nguyên byte.
- SHA-256 của CSV là `c3d018c643565b85cee733c4a2ac76dd76e080e857cb23f0ccfcc2e15a6c17ef`.
- Từ thư mục gốc chạy `python src/data.py`. Nếu thiếu CSV, mã tự tải, kiểm tra rồi lưu. Các phép biến đổi chỉ tạo dữ liệu dẫn xuất.
- Một dòng đại diện cho một khách hàng bán sỉ. Tệp không có ID khách hàng, ngày giao dịch hoặc nhãn phân khúc. Giả định các dòng độc lập theo mô tả nguồn. Không thể xác minh hai hồ sơ khác nhau có cùng chủ sở hữu.
- Thời điểm phân khúc là sau khi tổng hợp đủ một năm chi tiêu. Đầu vào khách mới cũng cần cùng kỳ và đơn vị. Không suy ra tiền Việt hoặc euro từ đơn vị tiền tệ quy ước (m.u.).

## Từ điển dữ liệu

| Trường | Kiểu gốc | Đơn vị hoặc mã | Ý nghĩa | Vai trò và thời điểm có |
|---|---|---|---|---|
| Fresh | int | m.u./năm | Thực phẩm tươi | Đầu vào cuối kỳ |
| Milk | int | m.u./năm | Sữa và chế phẩm sữa | Đầu vào cuối kỳ |
| Grocery | int | m.u./năm | Hàng tạp hóa | Đầu vào cuối kỳ |
| Frozen | int | m.u./năm | Thực phẩm đông lạnh | Đầu vào cuối kỳ |
| Detergents_Paper | int | m.u./năm | Chất tẩy rửa và giấy | Đầu vào cuối kỳ |
| Delicassen | int | m.u./năm | Thực phẩm đặc sản | Đầu vào cuối kỳ |
| Channel | int phân loại | 1 HoReCa, 2 bán lẻ | Kênh khách hàng | Có trong hồ sơ, chỉ mô tả sau phân cụm |
| Region | int phân loại | 1 Lisbon, 2 Oporto, 3 khác | Vùng | Có trong hồ sơ, chỉ mô tả sau phân cụm |
| row_id | int tạo thêm | 1–440 | Thứ tự dòng, bỏ qua tiêu đề | Truy vết khi đọc, không dùng để học |

HoReCa gồm khách sạn, nhà hàng và quán cà phê. Dù danh mục UCI liệt kê Region ở vai trò đích, Project 22 là phân cụm không giám sát nên không sử dụng nhãn đích. Không dùng kênh/vùng để chia phân tầng, chọn K hoặc kiểm tra độ đúng.

## Chất lượng và phạm vi

440 dòng, 8 cột gốc, không có ô thiếu, dòng trùng hoàn toàn hoặc chi tiêu âm, không loại dòng nào. Kiểm tra cấu trúc trên tệp gốc trước khi chia. Các ngưỡng ngoại lệ và thống kê mô tả chỉ tính trên Train. Xem `reports/quality.csv`, `reports/eda_train.csv` và `reports/outliers_train.csv`. Các giá trị chi tiêu lớn có thể phản ánh quy mô mua hàng thực. Giữ lại để so sánh với log1p, không xóa cơ học theo IQR.

Dữ liệu có quy mô nhỏ, chỉ phản ánh khách của một nhà phân phối. Cụm là mô tả hành vi mua trong kỳ, không dùng để từ chối dịch vụ hoặc xếp hạng giá trị con người.
