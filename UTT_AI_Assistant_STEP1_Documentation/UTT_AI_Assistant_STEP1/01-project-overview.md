# 01. Tổng quan dự án – UTT AI Assistant

| Thuộc tính | Nội dung |
|---|---|
| Tên dự án | UTT AI Assistant – Trợ lý hỏi đáp tiếng Việt về quy định và dịch vụ sinh viên |
| Đơn vị mục tiêu | Trường Đại học Công nghệ Giao thông vận tải (UTT) |
| Loại sản phẩm | Website UTT tích hợp chatbot AI nổi |
| Phiên bản tài liệu | 1.0 – STEP 1 |
| Thời lượng dự kiến | 14 tuần |
| Nhân sự | 4 thành viên |
| Trạng thái | Dự thảo baseline để nhóm rà soát và phê duyệt |
| Phương pháp | Phát triển theo giai đoạn, ưu tiên RAG có dẫn nguồn |

## 1.1. Bối cảnh

Sinh viên cần tra cứu thông tin về đăng ký học phần, học vụ, học phí, công tác sinh viên và các dịch vụ của trường. Thông tin có thể nằm trong nhiều tài liệu tiếng Việt, có phiên bản, ngày ban hành và ngày hiệu lực khác nhau. Việc tìm thủ công tốn thời gian và có nguy cơ sử dụng nhầm văn bản cũ hoặc diễn giải thiếu căn cứ.

## 1.2. Mục tiêu

1. Xây dựng kho tri thức từ 20–50 tài liệu tiếng Việt được phép sử dụng.
2. Cho phép người dùng đặt câu hỏi bằng tiếng Việt tự nhiên, kể cả câu có viết tắt thông dụng.
3. Truy xuất các đoạn liên quan và sinh câu trả lời dựa trên nội dung đã truy xuất.
4. Hiển thị nguồn có thể kiểm tra: tên tài liệu, phiên bản, ngày tài liệu và số trang/định vị.
5. Phát hiện trường hợp thiếu nguồn, tài liệu mâu thuẫn hoặc chưa xác định được phạm vi áp dụng; không tự suy diễn quy định hiện hành.
6. So sánh BM25/TF-IDF với embedding và đánh giá phương án Hybrid Search + Reranking.
7. Đánh giá bằng bộ 100–150 câu hỏi có đáp án và không có đáp án.

## 1.3. Sản phẩm bàn giao

- Website theo nhận diện và bố cục tham chiếu UTT, tích hợp chatbot nổi có cách tương tác tương tự chatbot Phenikaa; không sao chép logo, tài sản thương hiệu hoặc mã nguồn của bên thứ ba.
- Giao diện chatbot: mở/đóng, thu nhỏ/phóng to, gửi câu hỏi, lịch sử phiên, câu hỏi gợi ý, nguồn trích dẫn và phản hồi.
- Backend API và pipeline RAG.
- Kho tài liệu, metadata, phiên bản và chỉ mục tìm kiếm.
- Trang/quy trình quản trị tài liệu ở mức phù hợp với đồ án.
- Bộ dữ liệu đánh giá và báo cáo thực nghiệm.
- Tài liệu SRS, thiết kế, hướng dẫn triển khai, kiểm thử và báo cáo.

## 1.4. Giả định và quyết định cần xác nhận

| Mã | Giả định/điểm cần xác nhận | Cách xử lý |
|---|---|---|
| A-01 | Nhóm được phép sử dụng tài liệu UTT để xây dựng kho tri thức | Xin/ghi nhận nguồn và quyền sử dụng trước khi nạp |
| A-02 | LLM sử dụng API bên ngoài | Chọn nhà cung cấp sau khi so sánh chi phí, chính sách dữ liệu và chất lượng tiếng Việt |
| A-03 | Website là sản phẩm demo độc lập, không thay thế website chính thức | Dùng nội dung/ảnh được phép; ghi rõ đây là sản phẩm đồ án |
| A-04 | Không có tích hợp hệ thống học vụ thật nếu chưa được cấp API | Dùng tài liệu công khai và dữ liệu demo có kiểm soát |
| A-05 | Quy tắc xác định hiệu lực có thể thiếu ở một số tài liệu | Hệ thống phải gắn trạng thái “chưa xác minh”, không tự kết luận |

## 1.5. Định nghĩa

- **RAG:** Retrieval-Augmented Generation – sinh câu trả lời dựa trên các đoạn tài liệu truy xuất.
- **Chunk/đoạn:** Đơn vị văn bản được tách từ tài liệu để tìm kiếm.
- **Embedding:** Vector biểu diễn ngữ nghĩa của văn bản.
- **BM25:** Thuật toán truy xuất theo từ khóa.
- **FAISS:** Thư viện tìm kiếm vector tương đồng.
- **Reranking:** Xếp hạng lại các kết quả truy xuất bằng mô hình Cross-Encoder.
- **Citation/nguồn dẫn:** Tham chiếu tới tài liệu và vị trí chứa căn cứ.
- **Phiên bản:** Bản phát hành cụ thể của một tài liệu.
- **Ngày hiệu lực:** Ngày mà nội dung quy định bắt đầu được áp dụng theo văn bản.
- **Không có căn cứ:** Không tìm được nguồn đủ hỗ trợ câu trả lời trong kho tài liệu đã nạp.

## 1.6. Tiêu chí thành công cấp dự án

Dự án được xem là đạt mục tiêu khi:
- Nạp và quản lý được tối thiểu 20 tài liệu hợp lệ, hướng tới 20–50 tài liệu.
- Có bộ đánh giá tối thiểu 100 câu hỏi, mục tiêu 100–150 câu.
- Người dùng đặt câu hỏi và nhận câu trả lời có nguồn hoặc nhận thông báo không đủ căn cứ.
- Nguồn hiển thị truy ngược được đến file và trang/định vị phù hợp.
- Có thực nghiệm so sánh truy xuất từ khóa, ngữ nghĩa và Hybrid + Reranking.
- Có báo cáo Recall@K, MRR, chất lượng câu trả lời, citation, độ trễ và chi phí.
- Không còn lỗi nghiêm trọng làm sai lệch phiên bản hoặc bịa nguồn trong các ca nghiệm thu đã định nghĩa.
