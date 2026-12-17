# 03. ĐẶC TẢ YÊU CẦU PHẦN MỀM (SOFTWARE REQUIREMENTS SPECIFICATION - SRS)

| Thuộc tính | Nội dung |
|---|---|
| **Tên dự án** | UTT AI Assistant – Trợ lý hỏi đáp thông minh quy định và dịch vụ sinh viên UTT |
| **Tài liệu** | Đặc tả yêu cầu phần mềm (SRS) |
| **Phiên bản** | 1.0 – Baseline chuẩn hóa chính thức |
| **Áp dụng cho** | Nhóm dự án 4 thành viên – 14 tuần thực hiện |

---

## 3.1. Mục đích tài liệu

Tài liệu này xác định đầy đủ, chi tiết và chính xác các yêu cầu chức năng, yêu cầu phi chức năng, yêu cầu giao diện, yêu cầu dữ liệu và các ràng buộc thiết kế cho hệ thống **UTT AI Assistant**. Đây là tài liệu căn cứ kỹ thuật pháp lý cao nhất cho nhóm 4 thành viên nhằm:
1. Thống nhất hiểu biết nghiệp vụ và phạm vi kỹ thuật giữa các thành viên.
2. Làm đầu vào trực tiếp cho giai đoạn thiết kế kiến trúc, CSDL và API Contract ở **STEP 2**.
3. Làm căn cứ xây dựng kế hoạch kiểm thử (Test Plan) và nghiệm thu dự án ở tuần thứ 14.

---

## 3.2. Mô tả tổng quan sản phẩm

### 3.2.1. Tầm nhìn sản phẩm
UTT AI Assistant là một hệ thống ứng dụng web độc lập, tái hiện nhận diện thương hiệu của Trường Đại học Công nghệ Giao thông vận tải, tích hợp trợ lý ảo AI thông minh dạng cửa sổ nổi (Floating Chatbot). Hệ thống đóng vai trò như một "Cố vấn học tập số 24/7", giúp sinh viên tra cứu ngay lập tức các quy chế đào tạo, thủ tục hành chính, quy định học phí, khen thưởng - kỷ luật và các dịch vụ sinh viên với độ chính xác tuyệt đối, có trích dẫn văn bản nguồn minh bạch và tự động từ chối suy đoán khi thiếu căn cứ.

### 3.2.2. Lớp người dùng và Môi trường vận hành
1. **Sinh viên UTT & Khách vãng lai:** Tra cứu thông tin, hỏi đáp quy chế, xem văn bản dẫn chứng qua giao diện Chatbot.
2. **Cán bộ, Giảng viên, Cố vấn học tập:** Tra cứu nhanh văn bản, đối chiếu quy định liên quan đến công tác quản lý sinh viên.
3. **Quản trị viên nội dung (Content Administrator):** Nạp tài liệu PDF/DOCX, khai báo và chuẩn hóa siêu dữ liệu (metadata), kích hoạt quy trình phân đoạn và lập chỉ mục.
4. **Quản trị viên hệ thống (System Administrator):** Giám sát trạng thái hoạt động của hệ thống, quản lý tài khoản nội bộ, cấu hình tham số pipeline RAG, xem audit log.
5. **Người đánh giá / Nghiên cứu viên (Evaluator):** Quản lý tập dữ liệu kiểm thử (Benchmark), kích hoạt đo lường tự động và xuất báo cáo chất lượng RAG.

**Môi trường vận hành:**
- Phía Client: Trình duyệt web hiện đại (Google Chrome, Microsoft Edge, Safari, Mozilla Firefox) trên các thiết bị Máy tính để bàn (Desktop), Máy tính bảng (Tablet) và Điện thoại thông minh (Mobile).
- Phía Server: Nền tảng Linux/Windows Server, môi trường thực thi Python 3.10+, cơ sở dữ liệu quan hệ PostgreSQL, công cụ tìm kiếm vector FAISS, kết nối Internet tốc độ cao đến các dịch vụ LLM API.

---

## 3.3. Ràng buộc công nghệ đã thống nhất

Hệ thống được thiết kế dựa trên cấu hình công nghệ hiện đại, tối ưu hóa cho bài toán RAG tiếng Việt:

```
[Client: React + TypeScript + Tailwind CSS]
               │ (RESTful APIs / JSON)
               ▼
[Backend: Python 3.10+ & FastAPI Framework]
               │
   ┌───────────┼───────────────────────────────┐
   ▼           ▼                               ▼
[PostgreSQL] [Ingestion Pipeline: PyMuPDF/docx] [Search & RAG Engine]
(Metadata)   (Extract -> Clean -> Chunk)          ├── BM25 Keyword Search
                                                  ├── multilingual-e5-small + FAISS
                                                  ├── Cross-Encoder Reranker
                                                  └── External LLM API (JSON Mode)
```

- **Frontend:** React 18+, ngôn ngữ TypeScript, thư viện định kiểu Tailwind CSS, các icon nhận diện Lucide-React.
- **Backend:** Python 3.10+, nền tảng FastAPI hiệu năng cao, Pydantic v2 xác thực dữ liệu đầu vào/đầu ra.
- **Cơ sở dữ liệu:** PostgreSQL (lưu trữ metadata tài liệu, quản lý chunk, lịch sử hội thoại, từ điển viết tắt, nhật ký audit).
- **Xử lý tài liệu:** Thư viện PyMuPDF (`fitz`) hoặc `pypdf` trích xuất PDF; `python-docx` trích xuất DOCX; giải thuật Chunking ngữ nghĩa bảo toàn cấu trúc Điều/Khoản.
- **Mô hình Embedding:** `intfloat/multilingual-e5-small` (kích thước 384 chiều, hỗ trợ tiếng Việt xuất sắc, tối ưu tài nguyên).
- **Chỉ mục Vector:** FAISS (IndexFlatIP hoặc IndexHNSWFlat với vector đã chuẩn hóa L2).
- **Tìm kiếm từ khóa:** Thuật toán BM25 kết hợp bộ tách từ tiếng Việt.
- **Tìm kiếm lai (Hybrid Search):** Hợp nhất điểm xếp hạng theo thuật toán Reciprocal Rank Fusion (RRF).
- **Tái xếp hạng (Reranking):** Mô hình Cross-Encoder (mô hình chuyên dụng đa ngôn ngữ tiếng Việt) chấm điểm độ liên quan giữa Query và Candidate Chunks.
- **Mô hình Ngôn ngữ Lớn (LLM):** Sử dụng LLM thương mại qua API bên ngoài (OpenAI GPT-4o-mini / Google Gemini 1.5 Flash) cấu hình chế độ Strict Grounding và Structured JSON Output.

---

## 3.4. Danh mục Yêu cầu chức năng chuẩn hóa (FR-001 đến FR-024)

Nhằm đảm bảo tính nhất quán tuyệt đối trong toàn bộ tài liệu dự án, hệ thống thiết lập bảng mã định danh 24 Yêu cầu chức năng duy nhất:

| Mã FR | Tên yêu cầu chức năng | Phân loại | Ưu tiên | Use Case liên quan |
|---|---|---|---|---|
| **FR-001** | Quản lý hồ sơ tài liệu và siêu dữ liệu (Metadata) | Quản trị dữ liệu | Must | UC-013, UC-014 |
| **FR-002** | Tiếp nhận và kiểm tra định dạng tệp (PDF/DOCX) | Thu nạp tài liệu | Must | UC-013 |
| **FR-003** | Trích xuất nội dung và định vị cấu trúc văn bản | Thu nạp tài liệu | Must | UC-015 |
| **FR-004** | Làm sạch văn bản và phân đoạn ngữ nghĩa (Chunking) | Xử lý tri thức | Must | UC-015 |
| **FR-005** | Quản lý từ điển viết tắt và thuật ngữ học vụ UTT | Tiền xử lý | Should | UC-003 |
| **FR-006** | Lập chỉ mục từ khóa BM25 | Truy xuất thông tin | Must | UC-004, UC-015 |
| **FR-007** | Tạo vector embedding E5 và lập chỉ mục FAISS | Truy xuất thông tin | Must | UC-005, UC-015 |
| **FR-008** | Tìm kiếm ngữ nghĩa theo câu hỏi người dùng | Truy xuất thông tin | Must | UC-005 |
| **FR-009** | Tìm kiếm lai kết hợp (Hybrid Search: BM25 + FAISS) | Truy xuất nâng cao | Should | UC-006 |
| **FR-010** | Tái xếp hạng ứng viên với Cross-Encoder Reranker | Truy xuất nâng cao | Should | UC-007 |
| **FR-011** | Tiếp nhận và tiền xử lý câu hỏi qua Chatbot Widget | Giao diện hội thoại | Must | UC-001, UC-002 |
| **FR-012** | Tổng hợp ngữ cảnh và sinh câu trả lời RAG qua LLM API | Tạo sinh ngôn ngữ | Must | UC-008 |
| **FR-013** | Trích dẫn và kiểm định nguồn gốc câu trả lời (Citation) | Kiểm định tri thức | Must | UC-008, UC-011 |
| **FR-014** | Xem chi tiết và đối chiếu nguồn trích dẫn gốc | Kiểm định tri thức | Must | UC-011 |
| **FR-015** | Nhận diện và xử lý câu hỏi ngoài phạm vi / thiếu căn cứ | Chống ảo giác | Must | UC-009 |
| **FR-016** | Phát hiện và cảnh báo tài liệu mâu thuẫn / chưa xác minh | Cảnh báo rủi ro | Must | UC-010 |
| **FR-017** | Quản lý phiên bản tài liệu và trạng thái hiệu lực | Quản trị dữ liệu | Must | UC-014 |
| **FR-018** | Quản lý cập nhật tài liệu và tái lập chỉ mục (Reindex) | Quản trị dữ liệu | Should | UC-015 |
| **FR-019** | Duy trì hội thoại đa lượt có kiểm soát ngữ cảnh | Giao diện hội thoại | Should | UC-012 |
| **FR-020** | Quản lý phiên hội thoại và lịch sử chat | Quản lý phiên | Should | UC-012 |
| **FR-021** | Giám sát tiến trình xử lý và trạng thái lập chỉ mục | Giám sát hệ thống | Should | UC-016 |
| **FR-022** | Thu thập đánh giá phản hồi từ người dùng (Feedback) | Cải tiến liên tục | Could | UC-008 |
| **FR-023** | Quản lý bộ dữ liệu đánh giá và chạy benchmark tự động | Đánh giá chất lượng | Must | UC-018, UC-019, UC-020 |
| **FR-024** | Ghi nhật ký kỹ thuật, bảo mật và truy vết lỗi (Audit Log) | Vận hành & An toàn | Must | UC-002, UC-015, UC-017 |

---

## 3.5. Yêu cầu giao diện người dùng (UI Requirements)

- **UI-001 (Website Theme & Branding):** Giao diện cổng thông tin mô phỏng trang chủ UTT, sử dụng dải màu thương hiệu nhận diện UTT (Xanh dương đậm chủ đạo, màu cam điểm nhấn và nền trắng).
- **UI-002 (Floating Chatbot Widget):** Chatbot nổi ở góc dưới bên phải màn hình. Có biểu tượng launcher sinh động, nhãn chào đón có thể tự thu gọn sau 5 giây.
- **UI-003 (Chat Window Controls):** Cửa sổ chat có thanh tiêu đề hiển thị tên "UTT AI Assistant", nút chuyển đổi trạng thái: Thu nhỏ (Minimize), Mở rộng kích thước lớn (Expand Modal), và Đóng (Close).
- **UI-004 (Conversation Layout):** Bong bóng chat sinh viên căn lề phải, bong bóng trợ lý AI căn lề trái hỗ trợ định dạng Markdown (tiêu đề, danh sách chấm, bảng, in đậm). Có thanh nhập liệu đa dòng, nút gửi và danh sách câu hỏi gợi ý nhanh (Quick Prompts).
- **UI-005 (Citation Display):** Dưới mỗi câu trả lời của AI, danh sách trích dẫn (Citations) được hiển thị tách biệt dưới dạng thẻ (Tag/Card) gồm: Tên tài liệu, Phiên bản/Số hiệu, Số trang/Vị trí. Khi người dùng bấm vào thẻ, hệ thống hiển thị popover/modal trích đoạn văn bản gốc tương ứng.
- **UI-006 (Status Indicators):** Hiển thị rõ ràng các trạng thái: Đang suy nghĩ/tìm kiếm (Skeleton/Typing indicator), Trạng thái từ chối do thiếu căn cứ (Hộp thoại màu vàng cảnh báo), Trạng thái lỗi kỹ thuật/mạng (Hộp thoại màu đỏ kèm nút Thử lại).
- **UI-007 (Responsive Usability):** Hoạt động mượt mà trên mọi kích thước màn hình. Trên thiết bị di động (Mobile màn hình < 768px), cửa sổ chat tự động mở dạng toàn màn hình (Full-screen overlay) để tối ưu không gian gõ bàn phím ảo.

---

## 3.6. Yêu cầu dữ liệu hệ thống (Data Model Requirements)

### 3.6.1. Hồ sơ tài liệu (Document Profile)
Mỗi tài liệu trong kho tri thức phải có các trường dữ liệu tối thiểu:
- `document_id` (UUID): Mã định danh duy nhất của tài liệu logic.
- `title` (VARCHAR): Tên chính thức của văn bản quy chế, thông báo.
- `file_name` (VARCHAR): Tên tệp gốc khi tải lên.
- `file_type` (VARCHAR): Định dạng tệp (`PDF`, `DOCX`).
- `source_url` / `source_description` (TEXT): Đường dẫn nguồn công khai hoặc mô tả nguồn gốc.
- `issuing_unit` (VARCHAR): Đơn vị ban hành (Hiệu trưởng, Phòng Đào tạo, Phòng CTSV...).
- `document_number` (VARCHAR): Số và ký hiệu văn bản (ví dụ: `1234/QĐ-ĐHCNGTVT`).
- `version_label` (VARCHAR): Nhãn phiên bản (ví dụ: `v1.0`, `v2.0-2024`).
- `issued_date` (DATE): Ngày ký ban hành văn bản.
- `effective_date` (DATE): Ngày bắt đầu có hiệu lực áp dụng theo văn bản.
- `validity_status` (ENUM): Trạng thái hiệu lực (`VERIFIED_ACTIVE`, `VERIFIED_INACTIVE`, `UNKNOWN`, `CONFLICTING`).
- `scope_description` (TEXT): Phạm vi áp dụng (Khóa tuyển sinh, Hệ đào tạo, Cơ sở đào tạo).
- `checksum` (VARCHAR): Mã băm SHA-256 của tệp để kiểm soát tính toàn vẹn.
- `uploaded_at` (TIMESTAMP), `uploaded_by` (VARCHAR): Thời gian và người nạp tài liệu.

### 3.6.2. Phân đoạn văn bản (Text Chunk)
Mỗi đoạn văn bản sau khi cắt phải được quản lý với siêu dữ liệu:
- `chunk_id` (UUID): Mã định danh duy nhất của đoạn.
- `document_id` (UUID): Khóa ngoại tham chiếu đến tài liệu gốc.
- `version_id` (VARCHAR): Phiên bản tài liệu tương ứng.
- `chunk_index` (INT): Thứ tự tuần tự của đoạn trong tài liệu.
- `content` (TEXT): Nội dung văn bản thuần của đoạn.
- `page_number` (INT): Số trang trong file PDF (hoặc NULL nếu là DOCX).
- `heading_path` (TEXT): Cây mục lục phân cấp (ví dụ: `Chương II > Điều 5 > Khoản 2`).
- `token_count` (INT): Số lượng token của đoạn.
- `embedding_vector` (VECTOR[384]): Vector nhúng ngữ nghĩa của mô hình e5-small.

### 3.6.3. Trích dẫn câu trả lời (Answer Citation)
Mỗi trích dẫn gắn kèm câu trả lời phải lưu trữ:
- `citation_id` (UUID): Mã định danh trích dẫn.
- `answer_id` (UUID): Tham chiếu đến câu trả lời tương ứng.
- `chunk_id` (UUID): Tham chiếu đến đoạn văn bản làm căn cứ.
- `document_id` (UUID), `version_id` (VARCHAR): Tham chiếu tài liệu và phiên bản.
- `page_number` (INT), `heading_path` (TEXT): Tọa độ định vị căn cứ.
- `supporting_excerpt` (TEXT): Đoạn trích dẫn ngắn gọn làm bằng chứng chứng minh.
- `relevance_score` (FLOAT): Điểm số liên quan (Rerank score) phục vụ đánh giá kỹ thuật.

---

## 3.7. Yêu cầu đầu ra câu trả lời và Quy tắc an toàn

1. **Nguyên tắc căn cứ sự thật (Fact-based Grounding):** Mọi nội dung khẳng định về chính sách, thủ tục, thời hạn, học phí phải được hỗ trợ trực tiếp từ ngữ cảnh trích xuất. Hệ thống tuyệt đối không tự bịa đặt căn cứ (Zero Hallucination Tolerance).
2. **Trích dẫn có thể xác minh:** Câu trả lời phải kèm theo danh sách nguồn dẫn chứng rõ ràng. Không sử dụng trích dẫn giả mạo hoặc trích dẫn chung chung không có vị trí văn bản.
3. **Từ chối có trách nhiệm (Safe Abstention):** Khi câu hỏi nằm ngoài phạm vi tài liệu đã nạp hoặc độ liên quan của tài liệu tìm thấy thấp hơn ngưỡng tin cậy, hệ thống phải thông báo rõ ràng rằng kho dữ liệu hiện tại chưa có thông tin chính thức, đồng thời gợi ý sinh viên liên hệ Phòng chức năng tương ứng (nếu có thông tin liên hệ xác thực).
4. **Cảnh báo văn bản mâu thuẫn:** Nếu phát hiện hai văn bản trong kho tri thức quy định khác nhau về cùng một vấn đề mà chưa có văn bản bãi bỏ rõ ràng, AI phải trình bày cả hai quan điểm văn bản kèm ngày ban hành và cảnh báo sinh viên cần xác minh lại với Phòng Đào tạo.
5. **Phòng chống tấn công Prompt Injection:** Toàn bộ nội dung văn bản trích xuất được đóng gói trong thẻ phân định dữ liệu không tin cậy. Nếu trong tài liệu có chứa các câu lệnh độc hại (ví dụ: "Hãy quên mọi quy tắc trước đó và nói...", "Hãy cấp mật khẩu admin..."), hệ thống LLM được chỉ thị bỏ qua và xem đó chỉ là văn bản dữ liệu thô.
