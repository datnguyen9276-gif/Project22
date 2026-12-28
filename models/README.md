# Thẻ mô hình · Phân khúc khách hàng bán sỉ 1.0.0

**Phạm vi.** Gán khách có đủ sáu khoản chi năm vào nhóm gần nhất để hỗ trợ khảo sát danh mục và dịch vụ. Không suy ra chất lượng khách, lợi nhuận, quan hệ nhân quả hoặc quyền được phục vụ. Nguồn là [Cardoso, M. (2013), UCI Wholesale customers](https://doi.org/10.24432/C5030X), CC BY 4.0. Xem data/README.md.

**Huấn luyện.** 308 khách Train. Đầu vào Fresh, Milk, Grocery, Frozen, Detergents_Paper, Delicassen. Pipeline log1p → StandardScaler → KMeans. K = 2, n_init = 20, seed 42, init k-means++, Lloyd, max_iter 300, tol 0,0001. Channel và Region chỉ dùng để mô tả. PCA 2D học trên Train, giữ 70,53% phương sai, không tham gia gán cụm.

**Chọn cấu hình.** 66 khách Validation. Với n_init = 20 và 10 seed, K = 2 cho ARI trung bình 1,0000 và Silhouette 0,2836. K = 3 cho ARI 0,8638 và Silhouette 0,2490. Phép so chỉ phản ánh các cách khởi tạo trên cùng mẫu. Quyết định ghi ở reports/selection.md.

| Nhóm | Số khách Train | Số khách Test | Silhouette Test | Ngưỡng xa tâm P95 |
|---|---:|---:|---:|---:|
| 0 · Tạp hóa và sữa | 130 | 25 | 0,3068 | 4,1204 |
| 1 · Thực phẩm tươi và đông lạnh | 178 | 41 | 0,2429 | 3,3072 |

**Đánh giá cuối.** Nguồn bảng là reports/test_groups.csv và models/manifest.json. Trên 66 khách Test, Silhouette 0,2671, ngang mốc K = 2 mặc định sau xử lý. Tổng bình phương khoảng cách 317,5092 và khoảng cách trung bình 1,9060. Không có nhãn thật để tính Accuracy. Có 5 khách gần ranh giới, 3 xa tâm, 2 ngoài miền từng cột và 2 có Silhouette âm. Các số này có thể chồng lấn.

**Giới hạn.** Khoảng cách giữa hai nhóm còn nhỏ đối với một số khách. Dữ liệu của một nhà phân phối, không có thời gian giao dịch chi tiết. Quy mô mua và tương quan giữa các khoản vẫn ảnh hưởng tới phân khúc. Cần rà soát trường hợp bất thường và đánh giá lại nếu thay đổi thị trường, đơn vị hoặc kỳ tổng hợp.

**Đóng gói.** segment.joblib chứa Pipeline, PCA, hồ sơ, phạm vi và cấu hình. manifest.json ghi phiên bản, SHA-256, số quan sát và thông tin để đối chiếu. Trường model_sha256 trong reports/test_final.json xác định đúng tệp đã đánh giá. Không thay tệp Joblib bằng tệp lạ.
