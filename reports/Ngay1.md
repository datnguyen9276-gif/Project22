# Project 22 · Kết quả ngày 1

**Câu hỏi nghiên cứu.** Sau khi biến đổi log1p và chuẩn hóa, K-Means có tìm được các nhóm khách hàng bán sỉ ổn định và có thể giải thích qua cơ cấu chi tiêu năm hay không?

Một nhà phân phối muốn điều chỉnh danh mục và dịch vụ theo các kiểu mua hàng. Đầu vào gồm sáu tổng chi tiêu khi kết thúc một năm, cùng đơn vị tiền tệ quy ước. Sản phẩm cuối sẽ trả về mã cụm, khoảng cách tới tâm và hồ sơ nhóm. Ngày 1 tập trung vào độ gọn, độ tách biệt và độ ổn định. Ý nghĩa kinh doanh cần được kiểm tra thêm bằng trung vị thực tế.

## 1. Kiểm soát dữ liệu

Tệp 440 khách hàng có 8 cột gốc, không có dữ liệu thiếu, chi tiêu âm hay dòng trùng hoàn toàn. Từ 440 dòng giữ lại tất cả, chọn ngẫu nhiên 308 dòng Train, 66 Validation và 66 Test với seed chia tập 42. Không phân tầng theo Channel hoặc Region. Giữ cố định phép chia giữa mọi thí nghiệm. Chỉ học bộ chuẩn hóa và tâm từ Train. Không dự đoán hoặc đánh giá trên Test.

**Mốc không phân cụm** là trung vị của từng cột trên toàn bộ Train. Nếu chỉ dùng một hồ sơ, khách điển hình được mô tả như sau.

| Chỉ tiêu trên Train | Đồ tươi | Sữa | Tạp hóa | Đông lạnh | Tẩy rửa và giấy | Đặc sản |
|---|---:|---:|---:|---:|---:|---:|
| Trung vị (m.u./năm) | 8.130 | 3.664 | 4.755,5 | 1.456,5 | 823 | 914,5 |
| Số khoản chi ngoài ngưỡng IQR | 12 | 20 | 19 | 19 | 22 | 19 |

Có 65 khách vượt ngưỡng ở ít nhất một biến. Một khách có thể vượt nhiều ngưỡng. Do chưa có căn cứ coi các dòng này là nhập sai, giữ nguyên toàn bộ và kiểm tra tác động của log1p. Log1p làm giảm độ lệch của đặc sản từ 10,30 xuống −1,04. Chuẩn hóa sau đó giúp hạn chế việc cột có độ phân tán lớn chi phối khoảng cách.

## 2. So sánh công bằng

- **Mốc K = 2.** K-Means với n_init = auto và random_state = 42 cho Silhouette 0,2836 sau tiền xử lý. Mô hình học trên tiền gốc đạt 0,5536 trong tọa độ tiền gốc và 0,1009 khi chấm cùng nhãn trên tọa độ log chuẩn hóa.
- **Thí nghiệm 1.** Với K = 2, n_init = 10 và trung bình 10 seed, nhãn từ tiền gốc đạt 0,1846 trên hệ tọa độ chung. Nhãn từ log1p và chuẩn hóa đạt 0,2835. Chênh lệch 0,0988 chỉ có ý nghĩa theo cách đo này. Không so trực tiếp Inertia của hai thang đo.
- **Thí nghiệm 2.** Cùng thang log chuẩn hóa, Inertia giảm khi K tăng. Không có khuỷu duy nhất rõ rệt. Tăng K có thể chia nhỏ nhóm mà không cải thiện độ tách biệt.
- **Thí nghiệm 3.** Mỗi cấu hình có 10 seed, sinh 45 cặp để tính ARI. Tổng cộng 420 lượt fit, 42 cấu hình và 1.890 cặp. Không cộng hai lượt baseline vào 420.

![Elbow và Silhouette](figures/06_elbow_silhouette.png)

| K | Inertia Train | Silhouette Validation | ARI trung bình | Số khách ít nhất trong một cụm Validation |
|---:|---:|---:|---:|---:|
| 2 | 1.273,37 | 0,2835 | 0,9879 | 28 |
| 3 | 1.070,25 | 0,2564 | 0,8951 | 11 |
| 4 | 950,89 | 0,1743 | 0,9333 | 7 |
| 5 | 866,11 | 0,2124 | 0,8089 | 7 |
| 6 | 800,34 | 0,2203 | 0,8456 | 2 |
| 7 | 741,46 | 0,2074 | 0,7386 | 2 |
| 8 | 701,28 | 0,1673 | 0,6006 | 1 |

Bảng dùng n_init = 10. Ba cột chỉ số lấy trung bình qua các lượt hoặc cặp seed. Cột cuối lấy giá trị nhỏ nhất qua 10 lượt. Nguồn cho các bảng và hình là tính toán của dự án từ [Cardoso, M. (2013), UCI Wholesale customers](https://doi.org/10.24432/C5030X), CC BY 4.0. Có thể đối chiếu trong eda_train.csv, baseline_k2.csv, exp1_common_space.csv, exp2_elbow.csv và exp3_stability.csv.

## 3. Cách giải thích khi vấn đáp

**Tại sao không lấy K = 8 khi Inertia thấp nhất?** Thêm tâm giúp các điểm gần tâm hơn. Nhưng K = 8 có lần chỉ một khách Validation thuộc cụm nhỏ nhất và ARI trung bình còn 0,6006. Khó diễn giải nhóm nhỏ và thiếu ổn định.

**Vì sao ưu tiên K = 2?** Với n_init = 10, K = 2 cho Silhouette và ARI cao nhất trong dải đã thử. Khi tăng n_init lên 20, cả 10 seed chia 66 khách Validation giống nhau sau khi bỏ qua tên cụm. Đó là sự nhất quán trên mẫu cố định. Silhouette 0,2836 vẫn cho thấy các nhóm chưa tách rõ. Chưa thể kết luận K = 2 tốt nhất cho kinh doanh.

**Có vượt baseline hay không?** Điểm 0,2836 của K = 2, n_init = 20 ngang mốc K = 2 mặc định đã xử lý. Một lần khởi tạo của baseline đã tìm thấy cách chia tốt trên mẫu này. Nhiều lần khởi tạo cho thấy kết quả có thể lặp lại. Không tuyên bố tăng điểm.

**Cần kiểm tra gì tiếp?** Đối chiếu trung vị chi tiêu trên thang gốc cho K = 2 và K = 3, kiểm tra cụm có phản ánh cơ cấu hay chủ yếu phản ánh quy mô. Chỉ dùng Channel và Region để mô tả sau khi phân cụm. Sau khi chốt cấu hình mới đánh giá Test một lần. Phân tích các điểm sát ranh giới và ngoại lệ trước khi phục vụ trên web.

## 4. Nhật ký ngày 25/12/2026

Đã lấy bản dữ liệu UCI, tạo phép chia, khám phá Train, xây dựng hai mốc, chạy ba thí nghiệm và kiểm thử. Chưa đẩy kho Git lên mạng. Công cụ hỗ trợ là ChatGPT/Codex để tạo mã và diễn giải. Kiểm chứng bằng chạy độc lập notebook và chương trình Python, so sánh bảng tổng hợp, chạy năm kiểm thử bằng unittest. Thời gian tự học và phần đóng góp cá nhân cần được người thực hiện ghi theo thực tế.
