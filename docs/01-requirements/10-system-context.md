# 10. NGỮ CẢNH HỆ THỐNG VÀ RANH GIỚI KỸ THUẬT (SYSTEM CONTEXT SPECIFICATION)

| Thuộc tính | Nội dung |
|---|---|
| **Dự án** | UTT AI Assistant |
| **Giai đoạn** | STEP 1 – Đặc tả yêu cầu phần mềm |
| **Mục đích** | Mô hình hóa ranh giới kỹ thuật (System Boundary), các thực thể ngoài (External Entities), luồng thông tin và giao thức kết nối của hệ thống |

---

## 10.1. Ranh giới hệ thống (System Boundary)

Hệ thống **UTT AI Assistant** được xác lập trong một ranh giới kỹ thuật đóng, độc lập với các hệ thống lõi nội bộ của Nhà trường nhằm bảo đảm an toàn thông tin và tính khả thi trong thời gian 14 tuần:

- **Bên trong ranh giới hệ thống (Inside System Boundary):**
  1. *Ứng dụng Web Frontend:* Cổng thông tin demo UTT và Chatbot Widget nổi (React + TypeScript).
  2. *Máy chủ Backend API:* Xử lý logic nghiệp vụ, quản lý phiên và điều phối truy xuất (FastAPI).
  3. *Pipeline Xử lý Dữ liệu (Ingestion Pipeline):* Parser PDF/DOCX, Module làm sạch văn bản, Băm đoạn ngữ nghĩa (Semantic Chunking).
  4. *Công cụ Truy xuất Thông tin (Search Engine):* Chỉ mục từ khóa BM25, Mô hình embedding nội bộ `multilingual-e5-small`, Chỉ mục vector FAISS, Thuật toán RRF Hybrid Search và Cross-Encoder Reranker.
  5. *Cơ sở dữ liệu Quan hệ:* PostgreSQL lưu trữ hồ sơ tài liệu, siêu dữ liệu, lịch sử phiên chat, từ điển viết tắt và audit logs.
  6. *Hệ thống Giám sát & Đánh giá:* Module quản lý tập Benchmark và đo lường tự động (Recall, MRR, Rubric).
- **Bên ngoài ranh giới hệ thống (Outside System Boundary):**
  1. *Dịch vụ LLM API thương mại bên ngoài:* OpenAI API / Google Gemini API cung cấp khả năng tạo sinh ngôn ngữ.
  2. *Nguồn văn bản quy chế UTT công khai:* Các văn bản, thông báo, biểu mẫu công khai trên cổng thông tin `utt.edu.vn` được tải về thủ công hoặc thu thập có kiểm soát.
  3. *Trình duyệt người dùng (Client Browsers):* Thiết bị máy tính, điện thoại cá nhân của sinh viên và cán bộ.

---

## 10.2. Các Thực thể Bên ngoài và Giao tiếp (External Entities)

| Thực thể ngoài | Loại thực thể | Mục đích tương tác | Giao thức / Phương thức kết nối | Dữ liệu truyền đi | Dữ liệu nhận về |
|---|---|---|---|---|---|
| **Sinh viên / Khách vãng lai** | Người dùng (User) | Gửi câu hỏi tra cứu, xem câu trả lời và nguồn trích dẫn. | HTTPS / Trình duyệt Web (Desktop/Mobile) | Câu hỏi tiếng Việt, thao tác bấm nguồn, feedback. | Câu trả lời Markdown, thẻ trích dẫn nguồn, thông báo từ chối. |
| **Cán bộ / Giảng viên** | Người dùng (User) | Tra cứu văn bản quy chế phục vụ cố vấn học tập. | HTTPS / Trình duyệt Web | Câu hỏi tra cứu quy chế, số hiệu văn bản. | Trích dẫn quy định, số trang và ngày hiệu lực. |
| **Quản trị viên nội dung** | Quản trị (Admin) | Nạp văn bản mới, khai báo metadata, kích hoạt lập chỉ mục. | HTTPS / RESTful API (Giao diện Quản trị) | Tệp PDF/DOCX, biểu mẫu metadata, lệnh Reindex. | Trạng thái tiếp nhận, tiến trình xử lý, cảnh báo lỗi. |
| **Quản trị viên hệ thống** | Quản trị (Admin) | Cấu hình tham số RAG, kiểm tra tài nguyên và audit log. | HTTPS / RESTful API (JWT Authenticated) | Tham số cấu hình, truy vấn log theo thời gian. | Bản ghi Audit log, chỉ số hiệu năng hệ thống. |
| **Người đánh giá (Evaluator)** | Nghiên cứu (Research)| Quản lý bộ Benchmark, kích hoạt đo lường tự động. | CLI / Script nội bộ / REST API | Tệp `benchmark_dataset.json`, cấu hình chạy. | Báo cáo đo lường Recall@K, MRR, điểm Rubric, Latency. |
| **Dịch vụ LLM API bên ngoài** | Hệ thống ngoài (SaaS)| Sinh câu trả lời dựa trên ngữ cảnh được cung cấp. | HTTPS / TLS 1.3 / JSON REST API | Prompt có cấu trúc (System Instruction + Context Chunks + Query). | Chuỗi JSON chứa câu trả lời và mảng citation IDs. |

---

## 10.3. Sơ đồ Ngữ cảnh Hệ thống (System Context Diagram - Mermaid)

Dưới đây là sơ đồ ngữ cảnh (Level 0 / Level 1) thể hiện toàn bộ ranh giới, luồng dữ liệu và giao thức kết nối:

```mermaid
flowchart TB
  %% Khai báo các thực thể người dùng
  subgraph USERS ["NGƯỜI DÙNG & QUẢN TRỊ VIÊN"]
    Student["Sinh viên / Khách vãng lai<br>(ACT-01 / ACT-02)"]
    Admin["Quản trị viên nội dung & Hệ thống<br>(ACT-03 / ACT-04)"]
    Evaluator["Người đánh giá / Nghiên cứu<br>(ACT-05)"]
  end

  %% Ranh giới hệ thống UTT AI Assistant
  subgraph BOUNDARY ["RANH GIỚI HỆ THỐNG UTT AI ASSISTANT"]
    direction TB
    
    subgraph FRONTEND ["Tầng Trình bày (Frontend Web)"]
      WebPortal["Website Cổng thông tin Demo UTT<br>(React + TypeScript + Tailwind)"]
      ChatWidget["Chatbot Widget nổi (Floating Assistant)<br>(Markdown + Quick Prompts + Citation Cards)"]
      AdminUI["Giao diện Quản trị & Giám sát Ingestion"]
    end

    subgraph BACKEND ["Tầng Xử lý Nghiệp vụ (Backend API)"]
      FastAPI_Core["Máy chủ FastAPI REST Core<br>(Auth, Session, Routers, Pydantic)"]
      IngestionService["Ingestion Engine<br>(PyMuPDF / docx / Semantic Chunking)"]
      SearchCoordinator["RAG Search Coordinator<br>(Query Rewriting, Hybrid RRF, Reranker)"]
    end

    subgraph STORAGE ["Tầng Lưu trữ & Chỉ mục (Storage Layer)"]
      PostgresDB[("CSDL PostgreSQL<br>Hồ sơ văn bản, Metadata, Sessions, Logs")]
      FAISS_Index[("Chỉ mục Vector FAISS<br>IndexFlatIP 384-d vectors")]
      BM25_Index[("Chỉ mục Từ khóa BM25<br>Inverted Term Index")]
    end
  end

  %% Khai báo thực thể dịch vụ bên ngoài
  subgraph EXTERNAL ["DỊCH VỤ NGOÀI & NGUỒN DỮ LIỆU"]
    LLM_Service["Dịch vụ LLM API thương mại<br>(OpenAI GPT-4o-mini / Google Gemini)"]
    DocSource["Văn bản Quy chế UTT công khai<br>(PDF / DOCX từ Cổng thông tin UTT)"]
  end

  %% Kết nối luồng dữ liệu Người dùng -> Frontend
  Student -->|"(1) HTTPS: Hỏi đáp quy chế"| ChatWidget
  Admin -->|"(2) HTTPS: Nạp tài liệu & Metadata"| AdminUI
  Evaluator -->|"(3) HTTPS / CLI: Kích hoạt Benchmark"| AdminUI

  %% Kết nối Frontend -> Backend
  ChatWidget -->|"(4) REST JSON: Query, Session ID"| FastAPI_Core
  AdminUI -->|"(5) Multipart Form-Data: Tệp PDF/DOCX"| IngestionService

  %% Luồng nội bộ Backend -> Storage
  FastAPI_Core --> SearchCoordinator
  IngestionService -->|"(6) Lưu Metadata & Chunks"| PostgresDB
  IngestionService -->|"(7) Cập nhật Inverted Index"| BM25_Index
  IngestionService -->|"(8) Sinh Embedding & Nạp Vector"| FAISS_Index

  SearchCoordinator -->|"(9) BM25 Search"| BM25_Index
  SearchCoordinator -->|"(10) Vector Search"| FAISS_Index
  SearchCoordinator -->|"(11) Truy vấn Metadata trích dẫn"| PostgresDB

  %% Luồng Backend -> Dịch vụ ngoài
  SearchCoordinator -->|"(12) HTTPS POST: Prompt + Context Chunks"| LLM_Service
  LLM_Service -->|"(13) JSON Response: Câu trả lời + Citation IDs"| SearchCoordinator

  %% Phản hồi về người dùng
  SearchCoordinator -->|"(14) Kết quả hoàn chỉnh"| FastAPI_Core
  FastAPI_Core -->|"(15) Phản hồi Markdown + Thẻ trích dẫn"| ChatWidget

  %% Nạp văn bản gốc
  DocSource -.->|"(0) Thu thập văn bản được phép"| Admin
```

---

## 10.4. Các Điểm giao diện kỹ thuật (Interface Contracts)

1. **Giao diện Client – Server (Frontend <-> Backend):**
   - Giao thức: HTTPS (TLS 1.3), dữ liệu truyền tải định dạng JSON.
   - Cơ chế xác thực: Không bắt buộc đăng nhập cho sinh viên hỏi đáp (Session-based via `session_id`); bắt buộc Bearer JWT Token đối với các thao tác của Quản trị viên (`/api/v1/admin/*`).
2. **Giao diện Backend – LLM API (FastAPI <-> LLM Provider):**
   - Giao thức: HTTPS RESTful API qua cổng 443.
   - Phương thức: `POST /v1/chat/completions` (OpenAI format compatible).
   - Định dạng đầu ra: Bắt buộc kích hoạt chế độ `response_format: { type: "json_object" }` để kiểm soát chặt chẽ danh sách `citation_ids` và giảm thiểu lỗi cú pháp.
3. **Giao diện Dữ liệu nội bộ (Backend <-> PostgreSQL & FAISS):**
   - Kết nối CSDL: Thư viện `asyncpg` / `SQLAlchemy 2.0` với Connection Pooling.
   - Thao tác Vector: Thư viện Python `faiss-cpu` (hoặc `faiss-gpu` nếu có phần cứng) thao tác bộ nhớ trực tiếp trong cùng tiến trình hoặc qua service nội bộ tốc độ cao.
