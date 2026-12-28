# Quyết định trước đánh giá cuối

Giữ nguyên tập Train gồm 308 dòng và Validation 66 dòng từ ngày 1. Không gộp Validation vào Train. Tệp models/config.json ghi cấu hình chốt.

- Sau log1p và StandardScaler, với 20 lần khởi tạo mỗi lượt, K = 2 có Silhouette Validation trung bình 0,2836 và ARI trung bình 1,0000. K = 3 đạt 0,2490 và 0,8638. Đây là trung bình trên 10 seed, khác với lượt triển khai dùng seed 42.
- Chọn K = 2, n_init = 20, seed 42. K = 3 tách thêm một nhóm có mức mua cao ở nhiều ngành hàng nhưng kém ổn định hơn. Hai nhóm chính có chênh lệch trung vị chi tiêu rõ trên thang tiền gốc. Không lấy Channel hoặc Region làm nhãn đúng hoặc tiêu chí chọn.
- Khoảng cách đo bằng Euclid trên 6 biến đã xử lý. Với d1 và d2 lần lượt là khoảng cách gần nhất và gần thứ hai, g = (d2 − d1) / d2. Gắn cờ gần ranh giới nếu g ≤ 0,10. Khi đó d1 đạt ít nhất 90% d2. Đây là quy ước cảnh báo của dự án.
- Gắn cờ xa nếu d1 cao hơn phân vị 95 của d1 trên Train ở cụm đó. Cảnh báo riêng khi một khoản nằm ngoài khoảng min–max Train. Không thay giá trị hoặc loại khách vì cờ cảnh báo.
- PCA chỉ dùng để minh họa, fit trên Train sau chuẩn hóa. Tâm và nhãn do K-Means sáu chiều xác định.
- Đánh giá cuối một lần với cùng 66 khách cho mô hình đã chốt và hai mốc K = 2 ngày 1. So sánh Silhouette trong hệ tọa độ log chuẩn hóa. Báo tổng bình phương khoảng cách trên từng thang riêng. Với tập Test, phân tích nhóm, khoảng cách, ngoại lệ và Silhouette âm, không dùng kết quả để điều chỉnh tham số.

Nguồn số liệu trước kiểm thử nằm trong exp3_stability.csv, candidates.csv và exp4_profiles.csv. Nguồn dữ liệu [Cardoso, M. (2013), UCI Wholesale customers](https://doi.org/10.24432/C5030X).
