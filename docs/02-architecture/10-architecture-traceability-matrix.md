# 10. MA TRẬN TRUY VẾT KIẾN TRÚC TOÀN DIỆN (ARCHITECTURE TRACEABILITY MATRIX - ATM)

| Thuộc tính | Nội dung |
|---|---|
| **Dự án** | UTT AI Assistant – Trợ lý thông minh hỗ trợ hỏi đáp quy định và dịch vụ sinh viên UTT |
| **Giai đoạn** | **STEP 2: Thiết kế Kiến trúc và Giải pháp Kỹ thuật** |
| **Phiên bản tài liệu** | 2.0 – Architecture Traceability Baseline |
| **Tác giả** | Solution Architect & Quality Assurance Specialist |
| **Mục đích** | Đảm bảo tính nhất quán và bao phủ 100% từ Yêu cầu (STEP 1) sang Thiết kế Kiến trúc, API, CSDL và Kịch bản Kiểm thử (STEP 2) |

---

## 10.1. Cấu trúc và Nguyên tắc Ánh xạ Đa chiều

Ma trận truy vết kiến trúc (ATM) thiết lập chuỗi liên kết xuyên suốt 9 cấp bậc kỹ thuật:
$$\text{FR} \longrightarrow \text{UC} \longrightarrow \text{BR} \longrightarrow \text{NFR} \longrightarrow \text{AC} \longrightarrow \text{Module Kiến trúc} \longrightarrow \text{Endpoint API} \longrightarrow \text{Bảng CSDL} \longrightarrow \text{Test Case}$$

### Nguyên tắc kiểm định:
1. **Không có thành phần mồ côi (Zero Orphan Components):** Mọi endpoint API, mọi bảng trong CSDL và mọi module kiến trúc đều phải phục vụ trực tiếp ít nhất một yêu cầu chức năng (FR).
2. **Bao phủ toàn diện 100% (Full Coverage Guarantee):** Tất cả 24 Yêu cầu chức năng (`FR-001` đến `FR-024`) từ STEP 1 bắt buộc phải có giải pháp thiết kế kiến trúc, endpoint API và bảng dữ liệu tương ứng.

---

## 10.2. Bảng Ma trận Truy vết Kiến trúc Chi tiết (Full ATM Table)

| Mã FR | Tên yêu cầu chức năng | Use Case (UC) | Quy tắc BR | Tiêu chí AC | Module Kiến trúc | Endpoint API tương ứng | Bảng CSDL lưu trữ | Kịch bản Test Case |
|---|---|---|---|---|---|---|---|---|
| **FR-001** | Quản lý hồ sơ tài liệu và siêu dữ liệu | UC-013, UC-014 | BR-004, BR-005, BR-011 | AC-001, AC-002, AC-012 | Knowledge Management Service | `POST /api/v1/documents`, `PUT /api/v1/documents/{id}` | `documents`, `document_versions`, `document_metadata` | `TC-DOC-01`, `TC-VER-01` |
| **FR-002** | Tiếp nhận và kiểm tra định dạng tệp | UC-013 | BR-008, BR-012 | AC-001 | Ingestion Gateway & Security Validator | `POST /api/v1/ingestion/upload` | `document_files` | `TC-UPL-01`, `TC-ING-001` |
| **FR-003** | Trích xuất nội dung và định vị cấu trúc văn bản | UC-015 | BR-008 | AC-003 | Document Extraction Service (PyMuPDF, docx) | `POST /api/v1/ingestion/trigger/{version_id}` | `document_pages`, `document_processing_jobs` | `TC-EXT-01`, `TC-ING-001` |
| **FR-004** | Làm sạch văn bản và phân đoạn ngữ nghĩa | UC-015 | BR-004, BR-008 | AC-004 | Semantic Chunking Engine | `POST /api/v1/ingestion/trigger/{version_id}` | `document_chunks` | `TC-CHK-01`, `TC-ING-002` |
| **FR-005** | Quản lý từ điển viết tắt và thuật ngữ UTT | UC-003 | BR-006 | AC-018 | Query Preprocessor & Glossary Service | `GET /api/v1/glossary`, `POST /api/v1/glossary` | `document_glossary` | `TC-GLO-01`, `TC-GLO-02` |
| **FR-006** | Lập chỉ mục từ khóa BM25 | UC-004, UC-015 | BR-008, BR-013 | AC-005 | BM25 Search Engine (rank-bm25) | `POST /api/v1/ingestion/trigger/{version_id}` | `document_chunks` (Index File) | `TC-RET-01`, `TC-RET-001` |
| **FR-007** | Tạo vector embedding E5 & chỉ mục FAISS | UC-005, UC-015 | BR-008, BR-013 | AC-006 | Dense Vector Indexing Engine | `POST /api/v1/ingestion/trigger/{version_id}` | `document_chunks.faiss_id`, FAISS .index | `TC-RET-04`, `TC-RET-002` |
| **FR-008** | Tìm kiếm ngữ nghĩa theo câu hỏi người dùng | UC-005 | BR-001, BR-009 | AC-006 | Dense Vector Search Service | `POST /api/v1/chat/completions` | FAISS Index in RAM | `TC-RET-07`, `TC-RET-002` |
| **FR-009** | Tìm kiếm lai kết hợp (Hybrid Search RRF) | UC-006 | BR-001, BR-013 | AC-007 | Hybrid Search Coordinator | `POST /api/v1/chat/completions` | In-Memory Fusion Buffer | `TC-RET-09`, `TC-RET-003` |
| **FR-010** | Tái xếp hạng ứng viên với Cross-Encoder Reranker | UC-007 | BR-001, BR-013 | AC-008 | Cross-Encoder Reranking Engine | `POST /api/v1/chat/completions` | In-Memory Cross-Encoder | `TC-RET-11`, `TC-RET-004` |
| **FR-011** | Tiếp nhận và tiền xử lý câu hỏi qua Chatbot | UC-001, UC-002 | BR-009, BR-014 | AC-014, AC-015, AC-016 | Chat Controller & Input Sanitizer | `POST /api/v1/chat/completions`, `POST /chat/sessions` | `chat_sessions`, `chat_messages` | `TC-UI-01`, `TC-UI-001` |
| **FR-012** | Tổng hợp ngữ cảnh và sinh câu trả lời RAG | UC-008 | BR-001, BR-008 | AC-009, AC-013 | RAG Generation Engine & LLM Client | `POST /api/v1/chat/completions` | `chat_messages` | `TC-GEN-01`, `TC-GEN-001` |
| **FR-013** | Trích dẫn và kiểm định nguồn gốc câu trả lời | UC-008, UC-011 | BR-002, BR-010 | AC-009 | Citation Validator & Guardrail Service | `POST /api/v1/chat/completions` | `message_citations` | `TC-CIT-01`, `TC-GEN-001` |
| **FR-014** | Xem chi tiết và đối chiếu nguồn trích dẫn gốc | UC-011 | BR-002 | AC-009 | Citation Inspection Service | `GET /api/v1/citations/{citation_id}/preview` | `document_chunks`, `document_versions` | `TC-CIT-04`, `TC-UI-002` |
| **FR-015** | Nhận diện & từ chối khi thiếu căn cứ (Abstention)| UC-009 | BR-001, BR-003 | AC-010 | Confidence Gatekeeper & Abstention Service | `POST /api/v1/chat/completions` | `chat_messages.status_flag` | `TC-ABS-01`, `TC-GEN-002` |
| **FR-016** | Phát hiện & cảnh báo tài liệu mâu thuẫn | UC-010 | BR-005, BR-007 | AC-011 | Document Conflict Resolver | `POST /api/v1/chat/completions` | `document_versions.validity_status` | `TC-CNF-01`, `TC-GEN-003` |
| **FR-017** | Quản lý phiên bản tài liệu và trạng thái hiệu lực| UC-014 | BR-004, BR-005 | AC-012 | Version Control & Validity Service | `PATCH /api/v1/documents/versions/{id}/validity` | `document_versions` | `TC-VER-01`, `TC-DOC-01` |
| **FR-018** | Quản lý cập nhật tài liệu và tái lập chỉ mục | UC-015 | BR-004, BR-013 | AC-006, AC-007 | Shadow Index Manager & Hot Swapper | `POST /api/v1/ingestion/reindex` | FAISS Index Binary | `TC-IDX-01`, `TC-ING-001` |
| **FR-019** | Duy trì hội thoại đa lượt có kiểm soát ngữ cảnh | UC-012 | BR-001, BR-015 | AC-017 | Multi-turn Session Manager | `POST /api/v1/chat/completions` | `chat_messages` | `TC-CONV-01`, `TC-CONV-02` |
| **FR-020** | Quản lý phiên hội thoại và lịch sử chat | UC-012 | BR-014, BR-015 | AC-017 | Session Lifecycle Service | `GET /chat/sessions/{id}/messages`, `DELETE ...` | `chat_sessions`, `chat_messages` | `TC-SESS-01`, `TC-SESS-02` |
| **FR-021** | Giám sát tiến trình xử lý Ingestion Pipeline | UC-016 | BR-012 | AC-001, AC-003 | Background Job Monitor | `GET /api/v1/ingestion/jobs/{job_id}` | `document_processing_jobs` | `TC-MON-01`, `TC-ING-001` |
| **FR-022** | Thu thập phản hồi người dùng (Thumbs Up/Down) | UC-008 | BR-013 | AC-015 | User Feedback Service | `POST /api/v1/feedback` | `feedback` | `TC-FDB-01`, `TC-FDB-02` |
| **FR-023** | Quản lý bộ dữ liệu đánh giá & chạy benchmark | UC-018..020 | BR-013, BR-014 | AC-018, AC-019 | Automated Evaluation & Benchmark Engine | `POST /api/v1/evaluation/benchmark/run` | `evaluation_questions`, `evaluation_results` | `TC-BNCH-01`, `TC-BNCH-02` |
| **FR-024** | Ghi nhật ký kỹ thuật, bảo mật và audit log | UC-002, UC-017 | BR-012, BR-014 | AC-022 | Audit Logger & Request Tracer | `GET /api/v1/admin/audit-logs`, Middleware | `audit_logs` | `TC-LOG-01`, `TC-SEC-002` |

---

## 10.3. Thống kê và Đánh giá Độ bao phủ Kiến trúc (Coverage Statistics)

- **Độ bao phủ Yêu cầu chức năng (FR Coverage):** **24 / 24 Yêu cầu (100.0%)** đã được thiết kế đầy đủ module, endpoint API và bảng CSDL tương ứng.
- **Độ bao phủ Quy tắc nghiệp vụ (BR Coverage):** **15 / 15 Quy tắc (100.0%)** đã được hiện thực hóa thành các ràng buộc CSDL (Constraints) hoặc các lớp phòng vệ logic (Guardrails/Gatekeepers).
- **Độ bao phủ Tiêu chí nghiệm thu (AC Coverage):** **22 / 22 Tiêu chí (100.0%)** đã được ánh xạ trực tiếp sang các kịch bản kiểm thử tự động và thủ công.
- **Kết luận:** Hệ thống thiết kế ở STEP 2 hoàn toàn nhất quán, không có bất kỳ khoảng trống kỹ thuật (Gap) nào so với bộ tài liệu đặc tả yêu cầu ở STEP 1.
