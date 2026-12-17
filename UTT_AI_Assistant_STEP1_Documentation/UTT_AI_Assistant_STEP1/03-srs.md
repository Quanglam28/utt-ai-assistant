# 03. Software Requirements Specification (SRS)

## 3.1. Mục đích tài liệu

Tài liệu xác định yêu cầu phần mềm cho UTT AI Assistant, làm cơ sở thống nhất giữa 4 thành viên, thiết kế hệ thống, triển khai, kiểm thử và nghiệm thu.

## 3.2. Mô tả sản phẩm

UTT AI Assistant là website demo độc lập mang nhận diện UTT, có giao diện trang chủ tham chiếu website trường và chatbot nổi. Chatbot hỗ trợ hỏi đáp tiếng Việt về quy định và dịch vụ sinh viên dựa trên kho tài liệu đã được nạp, sử dụng pipeline RAG và LLM API. Mọi câu trả lời liên quan quy định phải có căn cứ truy xuất được hoặc thông báo không đủ căn cứ.

## 3.3. Người dùng và môi trường vận hành

- Sinh viên: tra cứu quy định, thủ tục, dịch vụ.
- Giảng viên/cán bộ: tra cứu thông tin trong phạm vi tài liệu được cung cấp.
- Quản trị viên nội dung: nạp, cập nhật, xác minh metadata và quản lý trạng thái tài liệu.
- Quản trị hệ thống: cấu hình, giám sát và xử lý lỗi.
- Người đánh giá: chạy bộ câu hỏi chuẩn và xem báo cáo đánh giá.

Môi trường mục tiêu: trình duyệt desktop và mobile; backend Python; frontend React; cơ sở dữ liệu quan hệ; chỉ mục vector; nhà cung cấp LLM API được nhóm lựa chọn.

## 3.4. Quy ước ưu tiên

- **Must:** bắt buộc để nghiệm thu.
- **Should:** cần có nếu không phát sinh rủi ro lớn.
- **Could:** cải tiến.
- **TBD:** cần nhóm xác nhận bằng quyết định có ghi nhận.

## 3.5. Yêu cầu chức năng (Functional Requirements)

| ID | Yêu cầu | Ưu tiên | Tiêu chí kiểm tra |
|---|---|---|---|
| FR-001 | Quản trị viên tạo hồ sơ tài liệu và khai báo metadata | Must | Lưu được tên, loại, nguồn, đơn vị, phiên bản, ngày ban hành/hiệu lực |
| FR-002 | Hệ thống nhận PDF/DOCX trong giới hạn cấu hình | Must | File hợp lệ được tiếp nhận; file lỗi/không hỗ trợ bị từ chối có thông báo |
| FR-003 | Trích xuất văn bản từ tài liệu | Must | Nội dung được trích xuất; PDF giữ số trang |
| FR-004 | Làm sạch và chia văn bản thành các đoạn có định danh | Must | Mỗi đoạn có document/version/page/chunk reference |
| FR-005 | Lập chỉ mục từ khóa BM25 hoặc TF-IDF | Must | Có thể truy vấn và trả về top-K |
| FR-006 | Tạo embedding bằng multilingual-e5-small và lập chỉ mục FAISS | Must | Vector gắn với ID đoạn và phiên bản |
| FR-007 | Hỗ trợ tìm kiếm ngữ nghĩa | Must | Câu hỏi diễn đạt khác từ tài liệu vẫn tìm được đoạn liên quan |
| FR-008 | Hỗ trợ Hybrid Search | Should/Must theo lựa chọn nâng cao | Kết hợp kết quả keyword và vector, có phương pháp hợp nhất được mô tả |
| FR-009 | Hỗ trợ Cross-Encoder reranking | Should/Must theo lựa chọn nâng cao | Xếp hạng lại tập ứng viên trước khi tạo prompt |
| FR-010 | Người dùng gửi câu hỏi tiếng Việt qua chatbot | Must | Câu hỏi được gửi và nhận phản hồi trạng thái |
| FR-011 | Chuẩn hóa viết tắt/biến thể đã xác minh | Should | Ví dụ viết tắt được mở rộng mà không làm đổi nghĩa |
| FR-012 | Sinh câu trả lời từ các đoạn truy xuất | Must | Nội dung trả lời được hỗ trợ bởi context; không tự tạo căn cứ |
| FR-013 | Hiển thị nguồn của từng luận điểm hoặc câu trả lời | Must | Có tên tài liệu, phiên bản, ngày và trang/định vị |
| FR-014 | Mở/đối chiếu nguồn đã trích dẫn | Must | Người dùng xác định được tài liệu và vị trí căn cứ |
| FR-015 | Xử lý câu hỏi không có thông tin trong kho | Must | Thông báo không đủ căn cứ, không bịa đáp án |
| FR-016 | Phát hiện/biểu thị tài liệu mâu thuẫn | Must | Cảnh báo, hiển thị nguồn liên quan, không tự kết luận |
| FR-017 | Kiểm soát phiên bản và trạng thái hiệu lực | Must | Không mặc định tài liệu mới tải lên là đang hiệu lực |
| FR-018 | Quản lý cập nhật và lập chỉ mục lại | Should | Phiên bản mới không làm mất lịch sử phiên bản cũ |
| FR-019 | Hỗ trợ hội thoại nhiều lượt có kiểm soát | Should | Ngữ cảnh trước chỉ được dùng khi còn phù hợp; không làm sai phạm vi |
| FR-020 | Lưu lịch sử hội thoại theo chính sách dữ liệu | Should | Người dùng xem lại phiên trong phạm vi được phép |
| FR-021 | Quản trị viên xem trạng thái xử lý tài liệu | Should | Có trạng thái queued/processing/success/failed |
| FR-022 | Thu thập đánh giá câu trả lời | Could | Người dùng có thể đánh giá hữu ích/không hữu ích |
| FR-023 | Chạy bộ câu hỏi đánh giá và xuất kết quả | Must | Có kết quả truy xuất, câu trả lời, nguồn, latency và chi phí |
| FR-024 | Ghi log kỹ thuật phục vụ truy vết lỗi | Must | Log có request ID, thời gian, trạng thái; không ghi bí mật/API key |

## 3.6. Yêu cầu giao diện

- UI-001: Trang chủ sử dụng nhận diện UTT, bố cục tham chiếu ảnh website UTT do nhóm cung cấp.
- UI-002: Chatbot nổi có nút launcher, bong bóng chào, cửa sổ hội thoại.
- UI-003: Cửa sổ chat có tiêu đề, trạng thái, lịch sử tin nhắn, ô nhập và nút gửi.
- UI-004: Có trạng thái đang xử lý, lỗi kết nối, không có căn cứ và câu trả lời thành công.
- UI-005: Nguồn hiển thị tách biệt với nội dung trả lời và có thông tin phiên bản/trang.
- UI-006: Chatbot không che nội dung thiết yếu; mobile chuyển sang dạng gần toàn màn hình.
- UI-007: Không dùng logo/ảnh/tài sản của Phenikaa; chỉ tham khảo mô hình tương tác và bố cục ở mức khái quát.

## 3.7. Yêu cầu dữ liệu

Mỗi tài liệu tối thiểu có:
- document_id, title, file_name, file_type, source_url hoặc source_description.
- issuing_unit, document_number nếu có.
- version_label, issued_date, effective_date, expiry_date nếu có.
- validity_status: verified_active / verified_inactive / unknown / conflicting.
- scope_description, uploaded_at, uploaded_by, checksum.
- extraction_status, index_status.

Mỗi đoạn tối thiểu có:
- chunk_id, document_id, version_id, chunk_index, content.
- page_number hoặc location_reference.
- heading_path nếu trích xuất được.
- token_count/character_count.
- embedding_model và index_version.
- metadata dùng lọc truy xuất.

Mỗi nguồn dẫn tối thiểu có:
- citation_id, answer_id, chunk_id, document_id, version_id.
- page_number/location_reference, quoted_support hoặc supporting_excerpt.
- relevance/rerank score nếu được lưu để đánh giá.

## 3.8. Yêu cầu đầu ra câu trả lời

Câu trả lời cần:
1. Trả lời trực tiếp, rõ ràng, tiếng Việt.
2. Nêu điều kiện/đối tượng áp dụng nếu tài liệu có quy định.
3. Đính kèm nguồn cụ thể: tên tài liệu, phiên bản, ngày và trang/định vị.
4. Nêu rõ khi nguồn chưa xác minh hiệu lực.
5. Cảnh báo khi nguồn mâu thuẫn.
6. Từ chối kết luận khi không có căn cứ đủ mạnh.
7. Không trình bày suy luận của mô hình như quy định chính thức.

## 3.9. Ràng buộc kỹ thuật cấp yêu cầu

- Frontend: React + TypeScript.
- Backend: Python + FastAPI.
- Database nghiệp vụ: PostgreSQL (đề xuất; xác nhận ở STEP 2).
- Parsing: pypdf, python-docx.
- Retrieval baseline: BM25/TF-IDF.
- Embedding: intfloat/multilingual-e5-small.
- Vector retrieval: FAISS.
- Advanced retrieval: Hybrid Search + Cross-Encoder.
- LLM: API; nhà cung cấp/model TBD.
- UI style: website UTT + chatbot nổi tham chiếu Phenikaa.
- Không viết code trong STEP 1; đây là tài liệu yêu cầu.

## 3.10. Ràng buộc và phụ thuộc

- Phụ thuộc quyền truy cập và chất lượng tài liệu.
- Phụ thuộc quota, độ trễ, giá và điều khoản dữ liệu của LLM API.
- Kết quả OCR (nếu có) có thể sai; cần đánh dấu tài liệu scan.
- Metadata ngày hiệu lực phải được con người xác minh.
- FAISS index phải có cơ chế đồng bộ và tái tạo từ dữ liệu chuẩn.
- Không gửi dữ liệu nhạy cảm hoặc dữ liệu cá nhân lên LLM API nếu chưa được phê duyệt.

## 3.11. Traceability

Mỗi FR phải liên kết ít nhất một UC và một test case trong các bước sau. FR không có test case không được coi là sẵn sàng nghiệm thu.
