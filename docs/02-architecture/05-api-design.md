# 05. THIẾT KẾ GIAO DIỆN LẬP TRÌNH ỨNG DỤNG (RESTFUL API SPECIFICATION)

| Thuộc tính | Nội dung |
|---|---|
| **Dự án** | UTT AI Assistant – Trợ lý thông minh hỗ trợ hỏi đáp quy định và dịch vụ sinh viên UTT |
| **Giai đoạn** | **STEP 2: Thiết kế Kiến trúc và Giải pháp Kỹ thuật** |
| **Phiên bản tài liệu** | 2.0 – API Contract Baseline |
| **Tiêu chuẩn thiết kế** | RESTful API, JSON Payload, Chuẩn OpenAPI 3.1 / Swagger 2.0 |
| **Tiền tố đường dẫn (Base URL)** | `https://api.utt-assistant.edu.vn/api/v1` (hoặc `http://localhost:8000/api/v1`) |

---

## 5.1. Chuẩn hóa Cấu trúc Dữ liệu và Xử lý Lỗi (API Standards)

### 5.1.1. Cấu trúc Phản hồi Thành công (Success Response Envelope)
Mọi phản hồi thành công trả về mã HTTP `200 OK` hoặc `201 Created` đều tuân thủ cấu trúc đồng nhất:
```json
{
  "success": true,
  "data": { ... },
  "metadata": {
    "request_id": "f81d4fae-7dec-11d0-a765-00a0c91e6bf6",
    "timestamp": "2026-11-12T14:30:00Z"
  }
}
```

### 5.1.2. Cấu trúc Phản hồi Lỗi Chuẩn hóa (Error Response Envelope)
Khi có lỗi nghiệp vụ hoặc kỹ thuật, hệ thống trả về mã lỗi HTTP tương ứng kèm thân thông báo chi tiết:
```json
{
  "success": false,
  "error": {
    "code": "INSUFFICIENT_EVIDENCE",
    "message": "Không tìm thấy đủ căn cứ pháp lý trong kho văn bản để giải đáp câu hỏi này.",
    "details": [
      {
        "field": "query",
        "issue": "Similarity score 0.21 thấp hơn ngưỡng tin cậy 0.35"
      }
    ],
    "request_id": "f81d4fae-7dec-11d0-a765-00a0c91e6bf6",
    "timestamp": "2026-11-12T14:30:00Z"
  }
}
```

### 5.1.3. Bảng Mã lỗi Nghiệp vụ Đặc thù (Application Error Codes)

| Mã lỗi HTTP | Mã lỗi nghiệp vụ (`code`) | Ý nghĩa và Tình huống xảy ra |
|---|---|---|
| **400 Bad Request** | `INVALID_INPUT` | Dữ liệu đầu vào sai định dạng, thiếu trường bắt buộc hoặc độ dài không hợp lệ. |
| **400 Bad Request** | `DUPLICATE_FILE_CHECKSUM` | Tệp tải lên trùng lặp mã băm SHA-256 với tệp đã có trong hệ thống. |
| **401 Unauthorized** | `AUTH_TOKEN_EXPIRED` | Mã thông báo JWT xác thực quản trị đã hết hạn. |
| **403 Forbidden** | `PERMISSION_DENIED` | Người dùng không đủ quyền truy cập tài nguyên quản trị. |
| **404 Not Found** | `RESOURCE_NOT_FOUND` | Không tìm thấy tài liệu, phiên bản hoặc phiên hội thoại yêu cầu. |
| **422 Unprocessable** | `UNSUPPORTED_DOCUMENT_TYPE`| Định dạng tệp không được hỗ trợ (chỉ nhận PDF và DOCX). |
| **429 Too Many Req** | `RATE_LIMIT_EXCEEDED` | Địa chỉ IP hoặc phiên chat vượt quá giới hạn 20 truy vấn / phút. |
| **500 Internal Error**| `LLM_API_TIMEOUT` | Dịch vụ LLM API bên ngoài không phản hồi kịp thời trong thời gian timeout. |
| **500 Internal Error**| `INDEX_UNAVAILABLE` | Chỉ mục FAISS hoặc BM25 chưa sẵn sàng để thực hiện truy vấn. |

---

## 5.2. Danh mục Phân nhóm API Chi tiết

Hệ thống bao gồm 12 nhóm API với đầy đủ các phương thức CRUD, hỏi đáp và quản trị:

```
/api/v1/
├── auth/                 # Xác thực & Quản lý Token Quản trị
├── users/                # Quản lý Tài khoản Quản trị nội bộ
├── documents/            # Quản lý Hồ sơ Văn bản Quy chế
├── ingestion/            # Nạp tệp, Trích xuất, Chunking & Reindex
├── chat/                 # Phiên hội thoại & Sinh câu trả lời RAG
├── citations/            # Đối chiếu và Xem trước trích đoạn văn bản gốc
├── feedback/             # Thu thập đánh giá Thumbs Up/Down từ sinh viên
├── glossary/             # Quản lý Từ điển thuật ngữ & Từ viết tắt UTT
├── evaluation/           # Quản lý Benchmark & Chạy đo lường tự động
├── admin/                # Cấu hình tham số hệ thống & Xem Audit Log
└── monitoring/           # Health check & Kiểm tra trạng thái tài nguyên
```

---

## 5.3. Đặc tả Chi tiết các Endpoint Cốt lõi

### Nhóm 1: Xác thực Quản trị (Authentication)

#### 1. `POST /api/v1/auth/login`
- **Mục đích:** Xác thực Quản trị viên nội dung / Quản trị hệ thống, cấp Bearer Token.
- **Quyền truy cập:** Công khai (Public).
- **Request Body (JSON):**
  ```json
  {
    "username": "admin_utt",
    "password": "SecurePassword123!"
  }
  ```
- **Response (200 OK):**
  ```json
  {
    "success": true,
    "data": {
      "access_token": "eyJhbGciOiJIUzI1NiIsIn...",
      "token_type": "bearer",
      "expires_in_seconds": 28800,
      "user": {
        "id": "550e8400-e29b-41d4-a716-446655440000",
        "username": "admin_utt",
        "full_name": "Quản trị viên Đào tạo",
        "roles": ["CONTENT_MANAGER", "ADMIN"]
      }
    }
  }
  ```

---

### Nhóm 2: Quản lý Phiên hội thoại & Hỏi đáp RAG (Chat & QA)

#### 2. `POST /api/v1/chat/sessions`
- **Mục đích:** Khởi tạo một phiên trò chuyện mới cho sinh viên hoặc khách vãng lai.
- **Quyền truy cập:** Công khai (Không bắt buộc đăng nhập).
- **Request Body:** `{}` (Tùy chọn truyền `device_info`).
- **Response (201 Created):**
  ```json
  {
    "success": true,
    "data": {
      "session_id": "7b2e8a9c-1d3f-4a5b-9c7e-8a1b2c3d4e5f",
      "created_at": "2026-11-12T14:35:00Z"
    }
  }
  ```

#### 3. `POST /api/v1/chat/completions` (Endpoint Quan trọng nhất của Hệ thống)
- **Mục đích:** Tiếp nhận câu hỏi tiếng Việt của sinh viên, kích hoạt toàn bộ pipeline RAG (Hybrid Search + Reranker + Prompt Guard + LLM) và trả về câu trả lời có cấu trúc kèm danh sách thẻ trích dẫn.
- **Quyền truy cập:** Công khai (Rate Limit: 20 requests / phút / IP).
- **Request Headers:** `Content-Type: application/json`, `X-Session-ID: 7b2e8a9c-1d3f...`.
- **Request Body (JSON):**
  ```json
  {
    "session_id": "7b2e8a9c-1d3f-4a5b-9c7e-8a1b2c3d4e5f",
    "query": "Điều kiện để sinh viên được đăng ký học cải thiện điểm là gì?",
    "include_history": true
  }
  ```
- **Validation Rules:**
  - `query`: Kiểu chuỗi, độ dài tối thiểu 2 ký tự, tối đa 500 ký tự, không được chỉ chứa ký tự đặc biệt.
  - `session_id`: Chuỗi UUID hợp lệ đã tồn tại trong CSDL.
- **Response (200 OK - Trường hợp có đầy đủ căn cứ):**
  ```json
  {
    "success": true,
    "data": {
      "message_id": "c1a2b3c4-d5e6-7f8a-9b0c-1d2e3f4a5b6c",
      "role": "assistant",
      "status_flag": "ANSWERED",
      "answer_markdown": "Theo **Quy chế đào tạo trình độ đại học của UTT**, sinh viên được phép đăng ký học cải thiện điểm với các điều kiện sau:\n\n1. Áp dụng đối với các học phần có điểm tổng kết đạt từ điểm **D** trở lên.\n2. Điểm học phần sau khi học cải thiện sẽ là điểm chính thức của học phần đó (thay thế điểm cũ).\n3. Sinh viên phải nộp học phí cho học phần đăng ký cải thiện theo đúng quy định hiện hành.",
      "citations": [
        {
          "citation_id": "8f9e0a1b-2c3d-4e5f-6a7b-8c9d0e1f2a3b",
          "chunk_id": "9b1deb4d-3b7d-4bad-9bdd-2b0d7b3dcb6d",
          "document_title": "Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ",
          "document_code": "1234/QĐ-ĐHCNGTVT",
          "version_label": "v2.0-2023",
          "issuing_unit": "Hiệu trưởng",
          "effective_date": "2023-09-01",
          "page_number": 18,
          "heading_path": "Chương III > Điều 19. Đăng ký học lại và học cải thiện",
          "supporting_excerpt": "Sinh viên có điểm học phần đạt điểm D, D+, C, C+ được đăng ký học lại để cải thiện điểm trung bình chung tích lũy. Điểm cao nhất trong các lần học sẽ được chọn làm điểm chính thức...",
          "relevance_score": 0.89
        }
      ],
      "execution_metrics": {
        "retrieval_latency_ms": 142.5,
        "rerank_latency_ms": 280.0,
        "llm_latency_ms": 2150.0,
        "total_latency_ms": 2572.5,
        "tokens_used": 680
      }
    }
  }
  ```
- **Response (200 OK - Trường hợp thiếu căn cứ / Từ chối an toàn):**
  ```json
  {
    "success": true,
    "data": {
      "message_id": "e5f6a7b8-c9d0-1e2f-3a4b-5c6d7e8f9a0b",
      "role": "assistant",
      "status_flag": "INSUFFICIENT_EVIDENCE",
      "answer_markdown": "Rất tiếc, trong kho văn bản quy chế hiện tại của Nhà trường mà trợ lý được cung cấp chưa có thông tin quy định cụ thể về câu hỏi của bạn.\n\n**Gợi ý hỗ trợ:**\n- Bạn vui lòng liên hệ trực tiếp **Phòng Đào tạo** (Phòng 102 - Nhà H1) hoặc gửi email đến `daotao@utt.edu.vn` để được hướng dẫn chính thức.",
      "citations": [],
      "execution_metrics": {
        "retrieval_latency_ms": 120.0,
        "total_latency_ms": 135.0,
        "tokens_used": 0
      }
    }
  }
  ```

#### 4. `GET /api/v1/chat/sessions/{session_id}/messages`
- **Mục đích:** Lấy toàn bộ lịch sử tin nhắn của một phiên hội thoại.
- **Quyền truy cập:** Công khai theo `session_id`.
- **Response (200 OK):** Danh sách các tin nhắn sắp xếp theo `created_at` tăng dần.

#### 5. `DELETE /api/v1/chat/sessions/{session_id}`
- **Mục đích:** Người dùng chủ động xóa sạch lịch sử hội thoại trên máy chủ (Bảo vệ quyền riêng tư theo BR-015).
- **Quyền truy cập:** Công khai theo `session_id`.
- **Response (200 OK):** `{ "success": true, "message": "Đã xóa toàn bộ lịch sử cuộc trò chuyện." }`.

---

### Nhóm 3: Đối chiếu Nguồn trích dẫn (Citations)

#### 6. `GET /api/v1/citations/{citation_id}/preview`
- **Mục đích:** Trả về nội dung toàn diện của trang văn bản hoặc đoạn văn bản gốc khi sinh viên bấm vào Thẻ trích dẫn (Citation Card) trên giao diện.
- **Quyền truy cập:** Công khai.
- **Response (200 OK):**
  ```json
  {
    "success": true,
    "data": {
      "citation_id": "8f9e0a1b-2c3d-4e5f-6a7b-8c9d0e1f2a3b",
      "document": {
        "id": "3a4b5c6d-7e8f-9a0b-1c2d-3e4f5a6b7c8d",
        "title": "Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ",
        "code": "1234/QĐ-ĐHCNGTVT",
        "issuing_unit": "Hiệu trưởng Trường Đại học Công nghệ GTVT",
        "issued_date": "2023-08-15",
        "effective_date": "2023-09-01",
        "validity_status": "VERIFIED_ACTIVE"
      },
      "location": {
        "page_number": 18,
        "heading_path": "Chương III > Điều 19. Đăng ký học lại và học cải thiện"
      },
      "full_chunk_text": "Điều 19. Đăng ký học lại và học cải thiện\n1. Sinh viên có điểm học phần F, F+ bắt buộc phải đăng ký học lại...\n2. Sinh viên có điểm học phần đạt điểm D, D+, C, C+ được đăng ký học lại để cải thiện điểm...",
      "supporting_excerpt": "Sinh viên có điểm học phần đạt điểm D, D+, C, C+ được đăng ký học lại để cải thiện điểm..."
    }
  }
  ```

---

### Nhóm 4: Quản trị Hồ sơ Tài liệu & Nạp liệu (Documents & Ingestion)

#### 7. `POST /api/v1/ingestion/upload`
- **Mục đích:** Tải lên tệp văn bản PDF hoặc DOCX mới kèm khai báo siêu dữ liệu pháp lý.
- **Quyền truy cập:** Yêu cầu quyền Quản trị (`CONTENT_MANAGER` hoặc `ADMIN`).
- **Request Format:** `multipart/form-data`.
- **Form Fields:**
  - `file`: Tệp tin nhị phân (PDF/DOCX, dung lượng $\le 20\text{MB}$).
  - `title` (string): Tên chính thức văn bản.
  - `code` (string): Số hiệu văn bản (ví dụ: `1234/QĐ-ĐHCNGTVT`).
  - `issuing_unit` (string): Đơn vị ban hành.
  - `version_label` (string): Nhãn phiên bản (ví dụ: `v1.0`).
  - `issued_date` (string, YYYY-MM-DD): Ngày ban hành.
  - `effective_date` (string, YYYY-MM-DD, optional): Ngày hiệu lực.
  - `validity_status` (string): `VERIFIED_ACTIVE`, `UNKNOWN`, `CONFLICTING`.
  - `scope_description` (string, optional): Phạm vi áp dụng.
- **Response (201 Created):**
  ```json
  {
    "success": true,
    "data": {
      "document_id": "3a4b5c6d-7e8f-9a0b-1c2d-3e4f5a6b7c8d",
      "version_id": "5e6f7a8b-9c0d-1e2f-3a4b-5c6d7e8f9a0b",
      "job_id": "job_99887766-5544-3322-1100-aabbccddeeff",
      "file_name": "Quy_che_dao_tao_2023.pdf",
      "checksum_sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
      "processing_status": "QUEUED"
    }
  }
  ```

#### 8. `GET /api/v1/ingestion/jobs/{job_id}`
- **Mục đích:** Kiểm tra tiến độ xử lý tệp chạy ngầm của Background Task.
- **Quyền truy cập:** Yêu cầu quyền Quản trị.
- **Response (200 OK):**
  ```json
  {
    "success": true,
    "data": {
      "job_id": "job_99887766-5544-3322-1100-aabbccddeeff",
      "version_id": "5e6f7a8b-9c0d-1e2f-3a4b-5c6d7e8f9a0b",
      "status": "COMPLETED",
      "progress_percentage": 100,
      "total_pages": 45,
      "total_chunks": 128,
      "started_at": "2026-11-12T14:40:00Z",
      "finished_at": "2026-11-12T14:40:32Z",
      "error_message": null
    }
  }
  ```

#### 9. `POST /api/v1/ingestion/reindex`
- **Mục đích:** Kích hoạt tái lập toàn bộ chỉ mục tìm kiếm (BM25 và FAISS) áp dụng cơ chế Shadow Indexing không gián đoạn dịch vụ.
- **Quyền truy cập:** Yêu cầu quyền `ADMIN`.
- **Response (202 Accepted):** `{ "success": true, "message": "Tiến trình Reindex nền đã được khởi chạy thành công." }`.

---

### Nhóm 5: Đánh giá Phản hồi & Benchmark (Feedback & Evaluation)

#### 10. `POST /api/v1/feedback`
- **Mục đích:** Thu thập đánh giá của sinh viên về câu trả lời của trợ lý (Thumbs Up/Down).
- **Quyền truy cập:** Công khai.
- **Request Body (JSON):**
  ```json
  {
    "message_id": "c1a2b3c4-d5e6-7f8a-9b0c-1d2e3f4a5b6c",
    "is_helpful": false,
    "feedback_type": "MISSING_DETAILS",
    "comment": "Câu trả lời chưa nêu rõ mức học phí học cải thiện là bao nhiêu tiền 1 tín chỉ."
  }
  ```
- **Response (201 Created):** `{ "success": true, "message": "Cảm ơn bạn đã gửi phản hồi!" }`.

#### 11. `POST /api/v1/evaluation/benchmark/run`
- **Mục đích:** Kích hoạt chạy tự động bộ câu hỏi kiểm thử chuẩn (100–150 câu) qua 4 cấu hình RAG để đo lường định lượng phục vụ báo cáo đồ án.
- **Quyền truy cập:** Yêu cầu quyền `EVALUATOR` hoặc `ADMIN`.
- **Request Body (JSON):**
  ```json
  {
    "pipeline_configs": ["BM25_ONLY", "DENSE_E5_ONLY", "HYBRID_RRF", "HYBRID_RERANK"],
    "top_k_values": [1, 3, 5, 10]
  }
  ```
- **Response (200 OK):** Trả về báo cáo so sánh định lượng Recall@K, MRR, độ trễ và chi phí ước tính.

---

### Nhóm 6: Giám sát Trạng thái Hệ thống (Monitoring)

#### 12. `GET /api/v1/monitoring/health`
- **Mục đích:** Liveness & Readiness probe cho máy chủ và Docker container.
- **Quyền truy cập:** Công khai.
- **Response (200 OK):**
  ```json
  {
    "status": "healthy",
    "version": "2.0.0",
    "services": {
      "database_postgresql": "connected",
      "faiss_vector_index": "loaded (total_vectors: 2450)",
      "bm25_keyword_index": "loaded",
      "llm_api_provider": "available"
    },
    "system_time": "2026-11-12T14:45:00Z"
  }
  ```
