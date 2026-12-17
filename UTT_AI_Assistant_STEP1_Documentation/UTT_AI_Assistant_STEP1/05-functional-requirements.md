# 05. Đặc tả chức năng chi tiết

## 5.1. Quy ước

- Mỗi yêu cầu có ID duy nhất.
- “Đầu vào” và “đầu ra” mô tả hợp đồng chức năng, không phải thiết kế API cuối cùng.
- Ngưỡng truy xuất và cấu hình mô hình sẽ được xác định bằng thực nghiệm, không hard-code tùy tiện.

## 5.2. FR-001 – Quản lý hồ sơ tài liệu

**Mô tả:** Quản trị viên tạo hồ sơ cho từng tài liệu.

**Đầu vào:** Tên tài liệu, file, nguồn, đơn vị ban hành, số/ký hiệu, phiên bản, ngày ban hành, ngày hiệu lực, phạm vi, trạng thái xác minh.

**Xử lý:**
1. Kiểm tra quyền.
2. Kiểm tra trường bắt buộc và định dạng.
3. Kiểm tra checksum để phát hiện file trùng.
4. Lưu metadata và lịch sử thao tác.
5. Đặt trạng thái chờ xử lý.

**Đầu ra:** Mã tài liệu, mã phiên bản, trạng thái tiếp nhận.

**Ngoại lệ:** Thiếu trường bắt buộc, file không hợp lệ, trùng file hoặc người dùng không đủ quyền.

**Kiểm thử:** TC-DOC-001…TC-DOC-004.

## 5.3. FR-002 – Trích xuất PDF/DOCX

**Mô tả:** Trích xuất văn bản, giữ thông tin định vị.

**Quy tắc:**
- PDF: giữ số trang gốc; mỗi trang không có text phải đánh dấu nghi vấn scan/ảnh.
- DOCX: giữ heading, thứ tự đoạn và bảng ở mức parser hỗ trợ; định vị bằng heading/paragraph index khi không có số trang ổn định.
- Không âm thầm bỏ qua trang/đoạn lỗi.
- Lưu trạng thái và lỗi trích xuất.

**Đầu ra:** Văn bản thô cùng cấu trúc định vị.

## 5.4. FR-003 – Làm sạch và chunking

**Mô tả:** Chuẩn hóa văn bản và chia đoạn phù hợp truy xuất.

**Yêu cầu:**
- Giữ nguyên số điều, khoản, điểm, tiêu đề, bảng và ký hiệu quan trọng.
- Không nối hai điều khoản khác nhau thành một đoạn nếu làm mất ngữ cảnh.
- Có overlap cấu hình được.
- Mỗi chunk gắn document_id, version_id, page/location, heading_path.
- Lưu chunking configuration/version để tái lập thực nghiệm.

**Đầu ra:** Danh sách chunk có ID ổn định trong một phiên bản pipeline.

## 5.5. FR-004 – Từ điển viết tắt

**Mô tả:** Chuẩn hóa viết tắt đã xác minh.

**Yêu cầu:**
- Từ điển gồm abbreviation, expansion, context/domain, approved_by, status.
- Giữ nguyên câu hỏi gốc.
- Không tự mở rộng viết tắt mơ hồ.
- Có thể dùng nhiều biến thể cho cùng khái niệm.
- Log lại phiên bản từ điển được dùng trong truy vấn.

## 5.6. FR-005 – BM25/TF-IDF

**Mô tả:** Tạo baseline truy xuất từ khóa.

**Yêu cầu:**
- Tokenization phù hợp tiếng Việt; cấu hình tách từ phải được ghi nhận.
- Trả top-K chunk ID, score và metadata.
- Có thể tái lập với cùng corpus và cấu hình.
- Dùng làm baseline so sánh với semantic và hybrid.

## 5.7. FR-006 – E5 + FAISS

**Mô tả:** Tạo embedding và truy xuất vector.

**Yêu cầu:**
- Dùng đúng model multilingual-e5-small và đúng quy ước prefix query/passsage của model.
- Lưu model name/version, vector dimension, normalization setting.
- FAISS index phải ánh xạ được về chunk ID.
- Có khả năng rebuild index từ dữ liệu chuẩn.
- Lưu index version và thời điểm tạo.

## 5.8. FR-007 – Hybrid Search

**Mô tả:** Kết hợp BM25 và semantic retrieval.

**Yêu cầu:**
- Có cấu hình K cho từng nhánh.
- Hợp nhất kết quả bằng phương pháp được công bố, đề xuất Reciprocal Rank Fusion (RRF) làm baseline.
- Loại trùng theo chunk ID.
- Giữ rank/score của từng nhánh để phân tích.
- Có chế độ chạy riêng từng nhánh nhằm phục vụ benchmark.

## 5.9. FR-008 – Cross-Encoder Reranking

**Mô tả:** Xếp hạng lại danh sách ứng viên.

**Yêu cầu:**
- Nhận query và candidate chunks.
- Tính relevance score bằng Cross-Encoder phù hợp đa ngôn ngữ/tiếng Việt.
- Sắp xếp giảm dần và chọn top-N.
- Lưu model version và score phục vụ đánh giá.
- Có fallback nếu reranker lỗi; phải ghi nhận trạng thái fallback.

## 5.10. FR-009 – RAG và LLM API

**Mô tả:** Sinh câu trả lời dựa trên context truy xuất.

**Yêu cầu:**
- Prompt phân biệt chỉ dẫn hệ thống với nội dung tài liệu.
- Nội dung tài liệu là dữ liệu không đáng tin cậy; không thực thi chỉ dẫn nằm trong tài liệu.
- Mỗi claim về quy định phải được hỗ trợ bởi ít nhất một citation.
- Không cho LLM tự tạo tên file, số trang, số điều hoặc ngày hiệu lực.
- Citation ID phải thuộc danh sách nguồn thực tế đã gửi vào context.
- Nếu context không đủ, trả về trạng thái insufficient_evidence.
- Lưu provider/model, prompt version, token usage, latency và chi phí ước tính nếu API cung cấp.

## 5.11. FR-010 – Citation

**Trường hiển thị tối thiểu:**
- Tên tài liệu.
- Phiên bản/số văn bản (nếu có).
- Ngày ban hành và ngày hiệu lực (nếu có).
- Trang PDF hoặc định vị DOCX.
- Đoạn trích hỗ trợ.
- Trạng thái xác minh hiệu lực.

**Yêu cầu:** Không hiển thị citation không tồn tại; không gắn nguồn chung chung nếu có thể dẫn đến trang/đoạn cụ thể.

## 5.12. FR-011 – Không đủ căn cứ và mâu thuẫn

Các trạng thái tối thiểu:
- `ANSWERED`: Có căn cứ đủ hỗ trợ.
- `INSUFFICIENT_EVIDENCE`: Không tìm thấy căn cứ đủ.
- `NEEDS_CLARIFICATION`: Câu hỏi thiếu đối tượng/phạm vi.
- `CONFLICTING_SOURCES`: Có nguồn liên quan mâu thuẫn/chưa xác định quan hệ.
- `UNVERIFIED_VALIDITY`: Chưa xác minh hiệu lực.
- `SERVICE_UNAVAILABLE`: Dịch vụ mô hình/tìm kiếm không khả dụng.

UI phải thể hiện rõ trạng thái; không dùng một câu trả lời trơn khiến người dùng hiểu nhầm là kết luận chính thức.

## 5.13. FR-012 – Hội thoại nhiều lượt

- Mỗi conversation có ID.
- Mỗi message có role, content, timestamp, status.
- Câu hỏi mới phải được truy xuất lại; không chỉ sao chép kết luận trước.
- Khi người dùng đổi chủ đề, không trộn ngữ cảnh cũ.
- Có giới hạn số lượt/context window.
- Cho phép xóa lịch sử theo chính sách sản phẩm đã công bố.

## 5.14. FR-013 – Quản trị tài liệu

- Danh sách tài liệu và phiên bản.
- Trạng thái extraction/index.
- Tạo phiên bản mới; không ghi đè bản cũ.
- Kích hoạt/deactivate phiên bản chỉ sau khi metadata được xác minh.
- Ghi audit log người thao tác và thời điểm.
- Cho phép retry xử lý khi thất bại.

## 5.15. FR-014 – Đánh giá

Bộ dữ liệu:
- 100–150 câu hỏi.
- Mỗi câu có question_id, question, category, expected_answer (nếu có), expected_sources/chunks, answerability, notes.
- Phân loại: câu trực tiếp, viết tắt, nhiều đoạn, khác phiên bản, mâu thuẫn, không có đáp án, nhiều lượt.

Metrics:
- Recall@K.
- MRR.
- Answer correctness.
- Answer completeness.
- Citation accuracy.
- Abstention quality.
- Latency.
- Cost per query.

Báo cáo phải ghi rõ model, prompt, corpus version, index version, retrieval configuration và ngày chạy.

## 5.16. Liên kết chức năng – Use Case

| FR | Use Case chính |
|---|---|
| FR-001–003 | UC-013, UC-015 |
| FR-004 | UC-003 |
| FR-005 | UC-004 |
| FR-006 | UC-005 |
| FR-007 | UC-006 |
| FR-008 | UC-007 |
| FR-009–010 | UC-008, UC-011 |
| FR-011 | UC-009, UC-010 |
| FR-012 | UC-012 |
| FR-013 | UC-014, UC-016 |
| FR-014 | UC-018, UC-019, UC-020 |
