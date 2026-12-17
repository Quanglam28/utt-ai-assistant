# 03. THIẾT KẾ CƠ SỞ DỮ LIỆU QUAN HỆ (DATABASE DESIGN SPECIFICATION)

| Thuộc tính | Nội dung |
|---|---|
| **Dự án** | UTT AI Assistant – Trợ lý thông minh hỗ trợ hỏi đáp quy định và dịch vụ sinh viên UTT |
| **Giai đoạn** | **STEP 2: Thiết kế Kiến trúc và Giải pháp Kỹ thuật** |
| **Hệ quản trị CSDL** | **PostgreSQL 15+** |
| **Phiên bản tài liệu** | 2.0 – Database Schema Baseline |
| **Tác giả** | Database Architect & Senior Backend Engineer |

---

## 3.1. Nguyên tắc Thiết kế và Chuẩn hóa Dữ liệu

1. **Chuẩn hóa dữ liệu (Database Normalization):** Toàn bộ các bảng nghiệp vụ được thiết kế tuân thủ **Dạng chuẩn 3 (3NF)** nhằm loại bỏ dư thừa dữ liệu và đảm bảo toàn vẹn tham chiếu. Một số trường trích xuất sẵn (như `token_count`, `heading_path`) được lưu kèm phân đoạn để tối ưu hóa hiệu năng đọc của truy vấn RAG mà không làm suy giảm tính toàn vẹn.
2. **Khóa chính duy nhất (UUID Primary Keys):** Sử dụng kiểu dữ liệu `UUIDv4` cho các thực thể độc lập (`documents`, `chunks`, `sessions`, `messages`) nhằm đảm bảo tính phân tán, an toàn trước các cuộc tấn công dò quét ID tuần tự (Enumeration Attacks).
3. **Phân định dứt khoát giữa Trạng thái Kỹ thuật và Trạng thái Hiệu lực:**
   - Cột `processing_status` (ENUM: `DRAFT`, `PROCESSING`, `READY`, `FAILED`) thể hiện trạng thái xử lý tệp trong Ingestion Pipeline.
   - Cột `validity_status` (ENUM: `VERIFIED_ACTIVE`, `VERIFIED_INACTIVE`, `UNKNOWN`, `CONFLICTING`, `ARCHIVED`) thể hiện giá trị áp dụng pháp lý của văn bản do con người thẩm định.
4. **Theo dõi dấu vết kiểm toán (Audit Trail):** Mọi bảng dữ liệu quan trọng đều có `created_at`, `updated_at`, `created_by` và cơ chế xóa mềm (Soft Delete qua cờ `is_deleted` hoặc trạng thái lưu trữ).

---

## 3.2. Sơ đồ Quan hệ Thực thể Toàn diện (Mermaid ERD)

```mermaid
erDiagram
    %% Nhóm Người dùng & Phân quyền
    USERS ||--o{ USER_ROLES : has
    ROLES ||--o{ USER_ROLES : assigned_to

    %% Nhóm Hồ sơ Tài liệu & Phiên bản
    USERS ||--o{ DOCUMENTS : creates
    DOCUMENTS ||--|{ DOCUMENT_VERSIONS : contains
    DOCUMENT_VERSIONS ||--o{ DOCUMENT_FILES : attaches
    DOCUMENT_VERSIONS ||--o{ DOCUMENT_PROCESSING_JOBS : triggers
    DOCUMENT_VERSIONS ||--o{ DOCUMENT_METADATA : describes

    %% Nhóm Xử lý Nội dung & Chunking
    DOCUMENT_VERSIONS ||--o{ DOCUMENT_PAGES : extracts_to
    DOCUMENT_VERSIONS ||--o{ DOCUMENT_CHUNKS : splits_into
    DOCUMENT_PAGES ||--o{ DOCUMENT_CHUNKS : locates

    %% Nhóm Hội thoại & Trích dẫn
    CHAT_SESSIONS ||--|{ CHAT_MESSAGES : contains
    CHAT_MESSAGES ||--o{ MESSAGE_CITATIONS : references
    DOCUMENT_CHUNKS ||--o{ MESSAGE_CITATIONS : grounded_by

    %% Nhóm Đánh giá & Benchmark
    CHAT_MESSAGES ||--o{ FEEDBACK : receives
    EVALUATION_QUESTIONS ||--o{ EVALUATION_RESULTS : evaluated_in

    %% Nhóm Quản trị
    USERS ||--o{ AUDIT_LOGS : performs

    USERS {
        uuid id PK
        varchar username UK
        varchar email UK
        varchar hashed_password
        varchar full_name
        boolean is_active
        timestamp created_at
    }

    ROLES {
        int id PK
        varchar name UK
        varchar description
    }

    USER_ROLES {
        uuid user_id PK,FK
        int role_id PK,FK
    }

    DOCUMENTS {
        uuid id PK
        varchar title
        varchar code UK
        varchar issuing_unit
        text scope_description
        boolean is_deleted
        timestamp created_at
    }

    DOCUMENT_VERSIONS {
        uuid id PK
        uuid document_id FK
        varchar version_label
        date issued_date
        date effective_date
        date expiry_date
        varchar validity_status
        varchar processing_status
        text notes
        timestamp created_at
    }

    DOCUMENT_FILES {
        uuid id PK
        uuid version_id FK
        varchar file_name
        varchar file_type
        varchar file_path
        int file_size_bytes
        varchar checksum_sha256 UK
        timestamp uploaded_at
    }

    DOCUMENT_PROCESSING_JOBS {
        uuid id PK
        uuid version_id FK
        varchar status
        int total_pages
        int total_chunks
        text error_message
        timestamp started_at
        timestamp finished_at
    }

    DOCUMENT_PAGES {
        uuid id PK
        uuid version_id FK
        int page_number
        text raw_text
        boolean is_scanned_warning
    }

    DOCUMENT_CHUNKS {
        uuid id PK
        uuid version_id FK
        uuid page_id FK
        int chunk_index
        text content
        int page_number
        text heading_path
        int token_count
        int faiss_id UK
        timestamp created_at
    }

    DOCUMENT_METADATA {
        uuid id PK
        uuid version_id FK
        varchar meta_key
        text meta_value
    }

    DOCUMENT_GLOSSARY {
        uuid id PK
        varchar abbreviation UK
        varchar full_term
        varchar category
        text description
        boolean is_active
    }

    CHAT_SESSIONS {
        uuid id PK
        varchar session_token UK
        uuid user_id FK
        varchar ip_address
        varchar user_agent
        timestamp created_at
        timestamp last_interaction_at
    }

    CHAT_MESSAGES {
        uuid id PK
        uuid session_id FK
        varchar role
        text content
        varchar query_intent
        float latency_ms
        int total_tokens
        timestamp created_at
    }

    MESSAGE_CITATIONS {
        uuid id PK
        uuid message_id FK
        uuid chunk_id FK
        int page_number
        text supporting_text
        float relevance_score
    }

    FEEDBACK {
        uuid id PK
        uuid message_id FK
        boolean is_helpful
        varchar feedback_type
        text comment
        timestamp created_at
    }

    EVALUATION_QUESTIONS {
        uuid id PK
        varchar question_text
        varchar category
        boolean is_answerable
        text expected_answer
        json expected_chunk_ids
        timestamp created_at
    }

    EVALUATION_RESULTS {
        uuid id PK
        uuid question_id FK
        varchar pipeline_config
        text generated_answer
        json retrieved_chunk_ids
        boolean is_recall_hit
        float mrr_score
        int correctness_score
        float latency_ms
        timestamp evaluated_at
    }

    AUDIT_LOGS {
        uuid id PK
        uuid user_id FK
        varchar action
        varchar entity_type
        uuid entity_id
        varchar ip_address
        json details
        timestamp created_at
    }

    SYSTEM_SETTINGS {
        varchar key PK
        text value
        varchar description
        timestamp updated_at
    }
```

---

## 3.3. Đặc tả Chi tiết các Bảng Dữ liệu

### Nhóm 1: Quản lý Người dùng & Phân quyền (Identity & Access)

#### 1. Bảng `users`
Lưu trữ tài khoản của các quản trị viên nội dung và kỹ thuật viên hệ thống.
- `id` (UUID, PK): Khóa chính ngẫu nhiên (`gen_random_uuid()`).
- `username` (VARCHAR(50), UNIQUE, NOT NULL): Tên đăng nhập.
- `email` (VARCHAR(100), UNIQUE, NOT NULL): Địa chỉ email.
- `hashed_password` (VARCHAR(255), NOT NULL): Mật khẩu đã được băm bằng thuật toán `bcrypt`.
- `full_name` (VARCHAR(100), NOT NULL): Họ và tên đầy đủ.
- `is_active` (BOOLEAN, DEFAULT TRUE, NOT NULL): Trạng thái kích hoạt tài khoản.
- `created_at` (TIMESTAMPTZ, DEFAULT NOW(), NOT NULL): Thời gian tạo.
- *Chỉ mục:* `idx_users_username` (B-Tree trên `username`), `idx_users_email` (B-Tree trên `email`).

#### 2. Bảng `roles` & `user_roles`
- Bảng `roles`: `id` (INT, PK), `name` (VARCHAR(30), UNIQUE, NOT NULL: `ADMIN`, `CONTENT_MANAGER`, `EVALUATOR`), `description` (TEXT).
- Bảng `user_roles`: `user_id` (UUID, FK -> `users.id` ON DELETE CASCADE), `role_id` (INT, FK -> `roles.id` ON DELETE CASCADE). Khóa chính kết hợp: `(user_id, role_id)`.

---

### Nhóm 2: Hồ sơ Tài liệu & Phiên bản (Documents & Versions)

#### 3. Bảng `documents`
Quản lý thực thể tài liệu logic (đại diện cho một quy chế đào tạo, một quy định chung).
- `id` (UUID, PK): Khóa chính.
- `title` (VARCHAR(255), NOT NULL): Tên chính thức của văn bản quy định.
- `code` (VARCHAR(100), UNIQUE, NOT NULL): Số hiệu văn bản quy chuẩn (ví dụ: `1234-QD-DHCNGTVT`).
- `issuing_unit` (VARCHAR(100), NOT NULL): Đơn vị ký ban hành (Hiệu trưởng, Phòng Đào tạo, Phòng CTSV).
- `scope_description` (TEXT): Mô tả phạm vi áp dụng (Khóa đào tạo, Hệ đào tạo, Cơ sở đào tạo).
- `is_deleted` (BOOLEAN, DEFAULT FALSE, NOT NULL): Cờ xóa mềm.
- `created_by` (UUID, FK -> `users.id`): Người tạo hồ sơ.
- `created_at` (TIMESTAMPTZ, DEFAULT NOW(), NOT NULL).
- *Chỉ mục:* `idx_documents_code` (B-Tree trên `code`), `idx_documents_title` (GIN index trên `title` hỗ trợ tìm kiếm text).

#### 4. Bảng `document_versions`
Quản lý các lần ban hành, sửa đổi, bổ sung của một văn bản.
- `id` (UUID, PK): Khóa chính phiên bản.
- `document_id` (UUID, FK -> `documents.id` ON DELETE RESTRICT, NOT NULL): Khóa ngoại liên kết tài liệu logic.
- `version_label` (VARCHAR(30), NOT NULL): Nhãn phiên bản (ví dụ: `v1.0`, `v2.0-2024`).
- `issued_date` (DATE, NOT NULL): Ngày ký ban hành văn bản.
- `effective_date` (DATE): Ngày bắt đầu có hiệu lực áp dụng theo quy định văn bản.
- `expiry_date` (DATE): Ngày hết hiệu lực (nếu có văn bản bãi bỏ).
- `validity_status` (VARCHAR(30), NOT NULL): Trạng thái hiệu lực nghiệp vụ do con người xác minh (`VERIFIED_ACTIVE`, `VERIFIED_INACTIVE`, `UNKNOWN`, `CONFLICTING`, `ARCHIVED`).
- `processing_status` (VARCHAR(30), DEFAULT 'DRAFT', NOT NULL): Trạng thái xử lý kỹ thuật (`DRAFT`, `PROCESSING`, `READY`, `FAILED`).
- `superseded_by_version_id` (UUID, FK -> `document_versions.id`): Liên kết đến phiên bản thay thế mới hơn nếu có.
- `notes` (TEXT): Ghi chú của quản trị viên về tính pháp lý.
- `created_at` (TIMESTAMPTZ, DEFAULT NOW(), NOT NULL).
- *Ràng buộc:* `UNIQUE (document_id, version_label)`.
- *Chỉ mục:* `idx_doc_ver_validity` (B-Tree trên `validity_status`), `idx_doc_ver_processing` (B-Tree trên `processing_status`).

#### 5. Bảng `document_files`
Lưu trữ tệp nhị phân vật lý tải lên cho từng phiên bản.
- `id` (UUID, PK).
- `version_id` (UUID, FK -> `document_versions.id` ON DELETE CASCADE, NOT NULL).
- `file_name` (VARCHAR(255), NOT NULL): Tên tệp gốc khi tải lên.
- `file_type` (VARCHAR(10), NOT NULL): Định dạng tệp (`PDF`, `DOCX`).
- `file_path` (VARCHAR(500), NOT NULL): Đường dẫn lưu trữ an toàn trong kho lưu trữ tệp vật lý.
- `file_size_bytes` (INT, NOT NULL): Kích thước tệp (bytes).
- `checksum_sha256` (VARCHAR(64), UNIQUE, NOT NULL): Mã băm SHA-256 chống trùng tệp.
- `uploaded_at` (TIMESTAMPTZ, DEFAULT NOW(), NOT NULL).

#### 6. Bảng `document_processing_jobs`
Theo dõi tiến trình xử lý Ingestion chạy ngầm.
- `id` (UUID, PK).
- `version_id` (UUID, FK -> `document_versions.id` ON DELETE CASCADE, NOT NULL).
- `status` (VARCHAR(30), NOT NULL): `QUEUED`, `EXTRACTING`, `CHUNKING`, `EMBEDDING`, `COMPLETED`, `FAILED`.
- `total_pages` (INT, DEFAULT 0).
- `total_chunks` (INT, DEFAULT 0).
- `error_message` (TEXT): Chi tiết ngoại lệ nếu tác vụ thất bại.
- `started_at` (TIMESTAMPTZ).
- `finished_at` (TIMESTAMPTZ).

---

### Nhóm 3: Xử lý Nội dung & Phân đoạn (Content & Chunks)

#### 7. Bảng `document_pages`
Lưu trữ văn bản thô theo từng trang vật lý của tài liệu PDF để hỗ trợ đối chiếu nguồn.
- `id` (UUID, PK).
- `version_id` (UUID, FK -> `document_versions.id` ON DELETE CASCADE, NOT NULL).
- `page_number` (INT, NOT NULL): Số trang thực tế trong tệp PDF (bắt đầu từ 1).
- `raw_text` (TEXT, NOT NULL): Văn bản thô trích xuất từ trang đó.
- `is_scanned_warning` (BOOLEAN, DEFAULT FALSE, NOT NULL): Cờ đánh dấu nếu trang có ít hơn 20 ký tự (nghi ngờ ảnh scan).
- *Ràng buộc:* `UNIQUE (version_id, page_number)`.

#### 8. Bảng `document_chunks`
Bảng cốt lõi của hệ thống RAG, lưu trữ các đoạn văn bản đã băm và siêu dữ liệu định vị.
- `id` (UUID, PK): Khóa chính của chunk.
- `version_id` (UUID, FK -> `document_versions.id` ON DELETE CASCADE, NOT NULL).
- `page_id` (UUID, FK -> `document_pages.id` ON DELETE SET NULL): Tham chiếu trang tương ứng.
- `chunk_index` (INT, NOT NULL): Thứ tự tuần tự của chunk trong văn bản.
- `content` (TEXT, NOT NULL): Nội dung văn bản sạch của đoạn.
- `page_number` (INT): Số trang (được lưu dư thừa có chủ đích để truy vấn citation tức thì mà không cần JOIN).
- `heading_path` (TEXT): Đường dẫn tiêu đề phân cấp (ví dụ: `Chương II > Điều 14 > Khoản 3`).
- `token_count` (INT, NOT NULL): Độ dài số token của đoạn.
- `faiss_id` (BIGINT, UNIQUE): ID số nguyên tương ứng trong chỉ mục vector FAISS Index.
- `created_at` (TIMESTAMPTZ, DEFAULT NOW(), NOT NULL).
- *Chỉ mục:* `idx_chunks_version` (B-Tree trên `version_id`), `idx_chunks_faiss_id` (B-Tree trên `faiss_id`), `idx_chunks_content_gin` (GIN index trên `content` hỗ trợ tìm kiếm từ khóa phụ trợ).

#### 9. Bảng `document_glossary`
Từ điển chuẩn hóa thuật ngữ và từ viết tắt của sinh viên UTT.
- `id` (UUID, PK).
- `abbreviation` (VARCHAR(50), UNIQUE, NOT NULL): Từ viết tắt (ví dụ: `ĐKHP`, `ĐRL`, `KHTN`, `CTSV`).
- `full_term` (VARCHAR(255), NOT NULL): Cụm từ giải nghĩa chính thức (ví dụ: `Đăng ký học phần`).
- `category` (VARCHAR(50)): Lĩnh vực (Đào tạo, Học phí, Công tác sinh viên).
- `description` (TEXT): Giải thích thêm.
- `is_active` (BOOLEAN, DEFAULT TRUE, NOT NULL).

---

### Nhóm 4: Hội thoại, Tin nhắn & Trích dẫn (Chat & Citations)

#### 10. Bảng `chat_sessions`
Lưu trữ phiên hội thoại của người dùng.
- `id` (UUID, PK): Khóa chính phiên.
- `session_token` (VARCHAR(100), UNIQUE, NOT NULL): Mã định danh phiên phía Client (`localStorage`).
- `user_id` (UUID, FK -> `users.id` ON DELETE SET NULL): NULL nếu là khách vãng lai/sinh viên ẩn danh.
- `ip_address` (VARCHAR(45)): Địa chỉ IP người dùng (phục vụ giám sát rate limit).
- `user_agent` (VARCHAR(255)): Thông tin trình duyệt/thiết bị.
- `created_at` (TIMESTAMPTZ, DEFAULT NOW(), NOT NULL).
- `last_interaction_at` (TIMESTAMPTZ, DEFAULT NOW(), NOT NULL).
- *Chỉ mục:* `idx_sessions_token` (B-Tree trên `session_token`).

#### 11. Bảng `chat_messages`
Lưu trữ từng lượt tin nhắn trong cuộc trò chuyện.
- `id` (UUID, PK).
- `session_id` (UUID, FK -> `chat_sessions.id` ON DELETE CASCADE, NOT NULL).
- `role` (VARCHAR(20), NOT NULL): `user` hoặc `assistant`.
- `content` (TEXT, NOT NULL): Nội dung tin nhắn (Markdown nếu là assistant).
- `query_intent` (VARCHAR(50)): Ý định truy vấn (Học vụ, Học phí, Quy chế, Ngoài phạm vi...).
- `status_flag` (VARCHAR(30), DEFAULT 'NORMAL'): Cờ trạng thái (`ANSWERED`, `INSUFFICIENT_EVIDENCE`, `HAS_CONFLICT_WARNING`, `SERVICE_ERROR`).
- `latency_ms` (FLOAT): Thời gian sinh toàn trình (mili-giây).
- `total_tokens` (INT): Số lượng tokens tiêu thụ (input + output).
- `created_at` (TIMESTAMPTZ, DEFAULT NOW(), NOT NULL).
- *Chỉ mục:* `idx_messages_session` (B-Tree trên `session_id`), `idx_messages_created` (B-Tree trên `created_at`).

#### 12. Bảng `message_citations`
Lưu trữ trích dẫn nguồn gốc chứng minh cho từng câu trả lời của Trợ lý AI.
- `id` (UUID, PK).
- `message_id` (UUID, FK -> `chat_messages.id` ON DELETE CASCADE, NOT NULL).
- `chunk_id` (UUID, FK -> `document_chunks.id` ON DELETE RESTRICT, NOT NULL).
- `page_number` (INT): Số trang trích dẫn.
- `supporting_text` (TEXT): Đoạn trích dẫn nguyên văn bằng chứng.
- `relevance_score` (FLOAT): Điểm số liên quan từ Reranker ($[0, 1]$).
- *Ràng buộc:* `UNIQUE (message_id, chunk_id)`.

---

### Nhóm 5: Đánh giá & Benchmark (Feedback & Evaluation)

#### 13. Bảng `feedback`
Thu thập đánh giá của sinh viên về câu trả lời.
- `id` (UUID, PK).
- `message_id` (UUID, FK -> `chat_messages.id` ON DELETE CASCADE, NOT NULL).
- `is_helpful` (BOOLEAN, NOT NULL): `TRUE` (Thumbs Up), `FALSE` (Thumbs Down).
- `feedback_type` (VARCHAR(50)): Lý do nếu không hữu ích (`WRONG_POLICY`, `OUTDATED_SOURCE`, `MISSING_DETAILS`, `OTHER`).
- `comment` (TEXT): Nhận xét thêm của sinh viên.
- `created_at` (TIMESTAMPTZ, DEFAULT NOW(), NOT NULL).
- *Ràng buộc:* `UNIQUE (message_id)` (Mỗi tin nhắn chỉ được đánh giá 1 lần).

#### 14. Bảng `evaluation_questions` & `evaluation_results`
- `evaluation_questions`: Kho 100–150 câu hỏi benchmark chuẩn. Bao gồm `question_text`, `category`, `is_answerable`, `expected_answer`, `expected_chunk_ids` (JSON mảng UUIDs).
- `evaluation_results`: Lưu trữ kết quả của các lần chạy benchmark tự động. Lưu `pipeline_config` (BM25, E5, Hybrid, Rerank), `is_recall_hit` (boolean), `mrr_score` (float), `correctness_score` (0-2), `latency_ms` (float), `evaluated_at`.

---

### Nhóm 6: Quản trị Hệ thống & Nhật ký (Audit & Settings)

#### 15. Bảng `audit_logs`
- `id` (UUID, PK).
- `user_id` (UUID, FK -> `users.id` ON DELETE SET NULL).
- `action` (VARCHAR(100), NOT NULL): `UPLOAD_DOCUMENT`, `UPDATE_METADATA`, `TRIGGER_REINDEX`, `DELETE_VERSION`.
- `entity_type` (VARCHAR(50), NOT NULL): Bảng bị tác động.
- `entity_id` (UUID): ID của bản ghi bị tác động.
- `ip_address` (VARCHAR(45)).
- `details` (JSONB): Dữ liệu trước và sau khi thay đổi (không ghi mật khẩu hay secret).
- `created_at` (TIMESTAMPTZ, DEFAULT NOW(), NOT NULL).

#### 16. Bảng `system_settings`
- `key` (VARCHAR(100), PK): Tên cấu hình (ví dụ: `SIMILARITY_THRESHOLD`, `TOP_K_RETRIEVAL`, `LLM_MODEL`).
- `value` (TEXT, NOT NULL): Giá trị cấu hình.
- `description` (VARCHAR(255)).
- `updated_at` (TIMESTAMPTZ, DEFAULT NOW(), NOT NULL).

---

## 3.4. Chiến lược Mở rộng và Tối ưu hóa Hiệu năng (Scalability Strategy)

1. **Phân vùng Bảng (Table Partitioning):**
   - Bảng `audit_logs` và `chat_messages` được thiết kế sẵn sàng để phân vùng theo tháng (`PARTITION BY RANGE (created_at)`) khi số lượng câu hỏi sinh viên tăng cao qua các kỳ học.
2. **Chiến lược Đánh chỉ mục thông minh (Index Optimization):**
   - Mọi khóa ngoại đều có chỉ mục B-Tree để tránh Table Scan khi thực hiện phép JOIN.
   - Các bảng tra cứu thường xuyên (`chat_sessions`, `document_chunks`) sử dụng chỉ mục lọc (Partial Indexes) cho các bản ghi đang hoạt động.
3. **Cơ chế Dọn dẹp và Bảo trì CSDL (Autovacuum & Maintenance):**
   - Thiết lập cấu hình PostgreSQL Autovacuum định kỳ trên các bảng thường xuyên cập nhật trạng thái (`document_processing_jobs`, `chat_sessions`) nhằm tránh hiện tượng phình to kích thước bảng (Table Bloat).
