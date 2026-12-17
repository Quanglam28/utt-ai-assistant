# 02. Phạm vi và giới hạn dự án

## 2.1. Trong phạm vi (In Scope)

### Nhóm A – Website và trải nghiệm người dùng
- Trang chủ demo theo bố cục website UTT: thanh tiện ích, logo/header, menu, banner, tin tức/sự kiện, thông báo, footer.
- Chatbot nổi: launcher, lời chào, cửa sổ chat, phóng to/thu nhỏ/đóng.
- Giao diện hội thoại, câu hỏi gợi ý, trạng thái đang xử lý/lỗi, nguồn trích dẫn.
- Responsive desktop, tablet và mobile.
- Trang quản trị cơ bản cho tài liệu và trạng thái lập chỉ mục (nếu được phân quyền).

### Nhóm B – Tài liệu và tri thức
- Nạp PDF và DOCX; có thể hỗ trợ TXT nếu cần cho dữ liệu thử nghiệm.
- Lưu metadata: tên file, loại file, đơn vị ban hành, số/ký hiệu, phiên bản, ngày ban hành, ngày hiệu lực, trạng thái, nguồn, phạm vi áp dụng.
- Trích xuất nội dung, giữ số trang đối với PDF; lưu định vị đoạn đối với DOCX.
- Làm sạch văn bản, chia đoạn, tạo embedding và lập chỉ mục.
- Quản lý cập nhật phiên bản và lập chỉ mục lại có kiểm soát.

### Nhóm C – Truy xuất và sinh câu trả lời
- Baseline từ khóa: BM25; có thể bổ sung TF-IDF làm mốc so sánh.
- Semantic retrieval: multilingual-e5-small + FAISS.
- Hybrid Search kết hợp kết quả từ khóa và vector.
- Cross-Encoder reranking là hạng mục nâng cao bắt buộc theo phạm vi nhóm chọn.
- LLM API sinh câu trả lời chỉ dựa trên ngữ cảnh được cung cấp.
- Trả lời kèm nguồn; từ chối hoặc yêu cầu làm rõ khi không đủ căn cứ.
- Kiểm tra tài liệu/phiên bản/phạm vi trước khi khẳng định tính áp dụng.

### Nhóm D – Hội thoại và đánh giá
- Lưu lịch sử hội thoại trong phạm vi tài khoản/phiên được cho phép.
- Hội thoại nhiều lượt với kiểm soát ngữ cảnh.
- Bộ 100–150 câu hỏi, gồm câu có đáp án, không có đáp án, viết tắt, nhiều nguồn, khác phiên bản và mâu thuẫn.
- Đánh giá Recall@K, MRR, độ đúng, độ đầy đủ, citation accuracy, khả năng từ chối, latency và chi phí.

## 2.2. Ngoài phạm vi (Out of Scope)

- Thay thế website chính thức hoặc hệ thống quản lý đào tạo của UTT.
- Tự động đăng ký học phần, đóng học phí, xác nhận hồ sơ hoặc thực hiện giao dịch.
- Truy cập dữ liệu cá nhân/học vụ thật của sinh viên nếu chưa được trường cấp quyền và API.
- Đưa ra tư vấn pháp lý có tính ràng buộc hoặc quyết định thay cán bộ có thẩm quyền.
- Tự động khẳng định văn bản còn hiệu lực chỉ dựa trên ngày tải lên hoặc suy luận của LLM.
- Huấn luyện một mô hình ngôn ngữ lớn từ đầu.
- Cam kết hỗ trợ mọi loại file, mọi ngôn ngữ hoặc mọi định dạng scan/OCR trong phiên bản đầu.
- Tích hợp đăng nhập một lần (SSO) của UTT nếu chưa có tài liệu/API/ủy quyền.
- Triển khai production chính thức trên hạ tầng của trường.

## 2.3. Phạm vi dữ liệu

| Hạng mục | Mục tiêu |
|---|---|
| Tài liệu | 20–50 tài liệu tiếng Việt được phép sử dụng |
| Định dạng ưu tiên | PDF, DOCX |
| Câu hỏi đánh giá | 100–150 câu |
| Câu hỏi có đáp án | Có căn cứ rõ trong kho |
| Câu hỏi không có đáp án | Không có căn cứ trong kho hoặc thiếu dữ kiện |
| Câu hỏi viết tắt | Có từ điển viết tắt/biến thể đã xác minh |
| Phiên bản | Lưu riêng từng phiên bản, không ghi đè mất lịch sử |

## 2.4. Ranh giới dữ liệu và trách nhiệm

- Người quản trị chịu trách nhiệm xác nhận nguồn gốc, quyền sử dụng và metadata do con người cung cấp.
- Hệ thống chỉ phản ánh trạng thái hiệu lực đã được xác minh hoặc đánh dấu chưa xác minh.
- Kết quả tìm kiếm không đồng nghĩa với kết luận văn bản đang có hiệu lực.
- Nếu nhiều văn bản có nội dung khác nhau mà chưa đủ căn cứ xác định quan hệ thay thế/sửa đổi, chatbot phải nêu sự khác biệt và cảnh báo.

## 2.5. Phân kỳ ưu tiên

| Mức | Nội dung |
|---|---|
| Must | Nạp tài liệu, metadata, truy xuất, trả lời có nguồn, từ chối khi thiếu căn cứ, lưu phiên bản, đánh giá |
| Should | Hybrid Search, reranking, lịch sử hội thoại, admin quản lý tài liệu |
| Could | Từ điển viết tắt mở rộng, dashboard phân tích, OCR tài liệu scan, phản hồi hữu ích/không hữu ích |
| Won't (phiên bản đồ án) | Thực hiện nghiệp vụ học vụ thật, SSO thật, quyết định pháp lý tự động |

## 2.6. Điều kiện thay đổi phạm vi

Mọi yêu cầu mới phải được ghi vào Change Log, nêu lý do, tác động tới thời gian 14 tuần, dữ liệu, kiến trúc và kiểm thử. Nhóm chỉ nhận thêm chức năng khi không làm ảnh hưởng các tiêu chí Must.
