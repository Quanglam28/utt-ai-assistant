# 11. PHÂN CÔNG TRÁCH NHIỆM KỸ THUẬT NHÓM 4 THÀNH VIÊN (TEAM TECHNICAL RESPONSIBILITY)

| Thuộc tính | Nội dung |
|---|---|
| **Dự án** | UTT AI Assistant – Trợ lý thông minh hỗ trợ hỏi đáp quy định và dịch vụ sinh viên UTT |
| **Giai đoạn** | **STEP 2: Thiết kế Kiến trúc và Giải pháp Kỹ thuật** |
| **Phiên bản tài liệu** | 2.0 – Responsibility Baseline |
| **Nguyên tắc phân công** | Trách nhiệm đơn nhất (Single Accountability), Hợp đồng giao tiếp kỹ thuật rõ ràng (Clear Interfaces) |

---

## 11.1. Sơ đồ Phối hợp và Giao tiếp Kỹ thuật giữa 4 Thành viên

```mermaid
graph TD
  M1["<b>Thành viên 1 (BA & Data)</b><br>Quản lý yêu cầu, Chuẩn hóa văn bản,<br>Metadata, Từ điển viết tắt, Bộ Benchmark"]
  M2["<b>Thành viên 2 (Backend & DB)</b><br>Kiến trúc hệ thống, CSDL PostgreSQL,<br>FastAPI REST APIs, Ingestion Service"]
  M3["<b>Thành viên 3 (AI & RAG)</b><br>Semantic Chunking, BM25 + FAISS,<br>RRF Hybrid, Cross-Encoder, LLM API"]
  M4["<b>Thành viên 4 (Frontend & QA)</b><br>React + TypeScript + Tailwind UI,<br>Chatbot Widget, Tích hợp E2E, QA Test"]

  M1 -->|"Giao diện 1: Tệp văn bản sạch & Metadata Sheet"| M2
  M1 -->|"Giao diện 2: utt_glossary.json & benchmark_dataset.json"| M3
  M2 -->|"Giao diện 3: CSDL ORM Models & Ingestion Jobs"| M3
  M2 -->|"Giao diện 4: RESTful API Swagger Contract (/api/v1/*)"| M4
  M3 -->|"Giao diện 5: Python Service Contract (rag_coordinator.py)"| M2
  M4 -->|"Giao diện 6: Báo cáo Lỗi (Bug Tracking) & Đánh giá UAT"| M1
  M4 -->|"Giao diện 6: Báo cáo Lỗi (Bug Tracking) & Đánh giá UAT"| M2
  M4 -->|"Giao diện 6: Báo cáo Lỗi (Bug Tracking) & Đánh giá UAT"| M3
```

---

## 11.2. Phân công Trách nhiệm Chi tiết cho từng Thành viên

### Thành viên 1: Business Analyst, Quản lý Tài liệu và Chuẩn hóa Dữ liệu (BA & Data Specialist)
- **Vai trò chuyên môn:** Senior Business Analyst & Data Steward.
- **Phạm vi kỹ thuật phụ trách:**
  - Quản trị toàn bộ vòng đời yêu cầu phần mềm (SRS, RTM, Scope Change Log).
  - Thu thập, số hóa và thẩm định tính pháp lý của kho 20–50 văn bản quy chế đào tạo, học phí, công tác sinh viên của UTT.
  - Chuẩn hóa siêu dữ liệu (Metadata): Xác định số hiệu văn bản, ngày ban hành, ngày có hiệu lực, trạng thái hiệu lực (`VERIFIED_ACTIVE`, `UNKNOWN`, `CONFLICTING`).
  - Xây dựng từ điển thuật ngữ và từ viết tắt của sinh viên UTT (`utt_glossary.json`).
  - Xây dựng bộ câu hỏi kiểm thử chuẩn (Benchmark Dataset gồm 100–150 câu hỏi có nhãn ground-truth answer và ground-truth chunk IDs).
  - Chủ trì phối hợp với Thành viên 3 chấm điểm chất lượng câu trả lời theo Rubric 10 điểm.
- **Sản phẩm đầu ra cụ thể:**
  - Kho 20–50 tệp PDF/DOCX văn bản quy chế UTT sạch, không bị lỗi font hay scan hỏng.
  - Tệp bảng tính siêu dữ liệu tổng hợp `utt_document_metadata.xlsx`.
  - Tệp từ điển `backend/app/rag/data/utt_glossary.json`.
  - Tệp dữ liệu kiểm thử chuẩn `backend/tests/benchmark/benchmark_dataset.json`.
  - Bộ tài liệu phân tích nghiệp vụ hoàn chỉnh (STEP 1 & hướng dẫn sử dụng).
- **Giao diện làm việc với thành viên khác:**
  - Bàn giao văn bản sạch và metadata chuẩn cho **Thành viên 2** nạp vào CSDL.
  - Bàn giao tập từ điển và bộ câu hỏi đánh giá cho **Thành viên 3** chạy benchmark.
  - Thẩm định tính chính xác của thuật ngữ tiếng Việt hiển thị trên giao diện của **Thành viên 4**.
- **Tiêu chí hoàn thành (DoD):** 100% văn bản nạp vào có nguồn gốc minh bạch; bộ benchmark đạt tối thiểu 100 câu đa dạng các nhóm câu hỏi; từ điển viết tắt bao phủ đầy đủ các thuật ngữ UTT thông dụng.

---

### Thành viên 2: Thiết kế Kiến trúc, Database và Backend (Software Architect & Backend Lead)
- **Vai trò chuyên môn:** Software Architect & Senior Backend Engineer.
- **Phạm vi kỹ thuật phụ trách:**
  - Thiết kế và triển khai CSDL quan hệ PostgreSQL 15+ (Schema DDL, Migrations qua Alembic).
  - Xây dựng ứng dụng máy chủ Backend hiệu năng cao bằng Python 3.10+ và FastAPI.
  - Triển khai toàn bộ 12 nhóm RESTful API có phiên bản `/api/v1/*` theo tài liệu `05-api-design.md`.
  - Hiện thực hóa cơ chế bảo mật: Xác thực Bearer JWT, phân quyền RBAC, phòng chống SQL Injection qua SQLAlchemy 2.0 ORM, Rate Limiting (SlowAPI).
  - Phát triển module Ingestion trích xuất tệp (PyMuPDF, python-docx), quản lý kho lưu trữ tệp vật lý cách ly an toàn (`storage/vault/`).
  - Đóng gói container Docker và cấu hình `docker-compose.yml`.
  - Tích hợp module AI RAG của **Thành viên 3** vào quy trình gọi API chính của Backend.
- **Sản phẩm đầu ra cụ thể:**
  - Toàn bộ mã nguồn thư mục `backend/` tuân thủ chuẩn Clean Architecture.
  - Script khởi tạo CSDL và tệp migration `alembic/versions/`.
  - Tài liệu API tương tác tự động Swagger UI (`http://localhost:8000/docs`).
  - Tệp cấu hình Docker (`Dockerfile`, `docker-compose.yml`) chạy ổn định.
- **Giao diện làm việc với thành viên khác:**
  - Nhận văn bản và metadata từ **Thành viên 1** để nạp CSDL.
  - Cung cấp Python Service Interface để nhúng module AI của **Thành viên 3**.
  - Cung cấp tài liệu API Contract chuẩn hóa và Mock Server cho **Thành viên 4** lập trình Frontend độc lập.
- **Tiêu chí hoàn thành (DoD):** 100% endpoint API hoạt động đúng đặc tả, thời gian phản hồi nội bộ $\le 150\text{ ms}$, độ bao phủ kiểm thử tự động Backend $\ge 70\%$, không rò rỉ mã bí mật.

---

### Thành viên 3: AI Engineer, RAG, Truy xuất tài liệu và Sinh câu trả lời (AI & RAG Specialist)
- **Vai trò chuyên môn:** Senior AI Engineer & NLP Specialist.
- **Phạm vi kỹ thuật phụ trách:**
  - Hiện thực hóa giải thuật phân đoạn ngữ nghĩa (Semantic Chunking) bảo toàn cấu trúc Điều/Khoản.
  - Xây dựng công cụ tìm kiếm từ khóa BM25 kết hợp bộ tách từ tiếng Việt.
  - Triển khai mô hình `multilingual-e5-small` và xây dựng chỉ mục vector FAISS IndexFlatIP.
  - Hiện thực hóa giải thuật tìm kiếm lai (Hybrid Search) kết hợp BM25 + FAISS qua RRF ($k=60$).
  - Tích hợp mô hình Cross-Encoder Reranker và tinh chỉnh ngưỡng tin cậy ($\tau = 0.35$).
  - Thiết kế cấu trúc Prompt an toàn chống Indirect Prompt Injection (sử dụng thẻ XML).
  - Tích hợp LLM API (OpenAI GPT-4o-mini / Gemini Flash) với chế độ Structured JSON Output.
  - Hiện thực hóa logic kiểm định trích dẫn (Citation Verification), từ chối an toàn khi thiếu căn cứ (Safe Abstention), và phát hiện mâu thuẫn văn bản (Conflict Resolver).
  - Xây dựng kịch bản tự động hóa đo lường Benchmark (`evaluate_rag.py`).
- **Sản phẩm đầu ra cụ thể:**
  - Gói module AI hoàn chỉnh nằm trong `backend/app/rag/`.
  - Tệp chỉ mục đĩa `faiss_v1.index` và `bm25_v1.pkl`.
  - Kịch bản đo lường tự động `backend/tests/benchmark/evaluate_rag.py`.
  - Báo cáo khoa học thực nghiệm so sánh 4 cấu hình RAG (BM25 vs. E5 vs. Hybrid vs. Rerank).
- **Giao diện làm việc với thành viên khác:**
  - Tiếp nhận bộ từ điển và câu hỏi benchmark từ **Thành viên 1**.
  - Đóng gói logic RAG thành Service Class độc lập bàn giao cho **Thành viên 2** nhúng vào FastAPI.
  - Thống nhất cấu trúc dữ liệu thẻ trích dẫn (Citation Card schema) với **Thành viên 4**.
- **Tiêu chí hoàn thành (DoD):** Recall@5 $\ge 85\%$, MRR $\ge 0.70$, tỷ lệ từ chối thành công khi thiếu căn cứ $\ge 90\%$, 100% câu trả lời khẳng định có trích dẫn hợp lệ.

---

### Thành viên 4: Frontend React, Giao diện Chatbot, Tích hợp và Kiểm thử (Frontend & QA Lead)
- **Vai trò chuyên môn:** Senior Frontend Engineer & QA Automation Lead.
- **Phạm vi kỹ thuật phụ trách:**
  - Phát triển ứng dụng Web SPA bằng React 18, TypeScript, Vite và Tailwind CSS.
  - Xây dựng giao diện Trang chủ Cổng thông tin demo UTT theo chuẩn nhận diện thương hiệu trường.
  - Phát triển Floating Chatbot Widget ở góc phải màn hình với đầy đủ 3 trạng thái kích thước (Thu nhỏ, Chuẩn, Toàn màn hình trên Mobile).
  - Phát triển các thành phần tương tác: Bong bóng chat Markdown, thanh Quick Prompts, hiệu ứng Typing, thẻ trích dẫn Citation Card, Modal popover xem trước văn bản gốc.
  - Phát triển giao diện Trang quản trị văn bản và Bảng điều khiển tiến trình nạp liệu.
  - Tích hợp toàn diện Frontend với Backend APIs thông qua Axios Client có xử lý lỗi tập trung.
  - Chủ trì lập Kế hoạch kiểm thử tổng thể (Test Plan), điều phối thực hiện kiểm thử tự động và kiểm thử thủ công (E2E Testing, Cross-Browser Testing, Responsive Testing).
  - Quản lý nhật ký lỗi (Bug Tracking Sheet) và chuẩn bị kịch bản demo bảo vệ đồ án.
- **Sản phẩm đầu ra cụ thể:**
  - Toàn bộ mã nguồn thư mục `frontend/` hoàn chỉnh, build không có lỗi TypeScript hay linter.
  - Bộ component Chatbot Widget độc lập, có khả năng nhúng vào bất kỳ trang web nào.
  - Báo cáo chất lượng kiểm thử phần mềm (QA Test Execution Report).
  - Video quay màn hình thao tác kiểm thử và kịch bản demo thuyết trình.
- **Giao diện làm việc với thành viên khác:**
  - Nhận diện phản hồi thẩm mỹ và ngữ nghĩa từ **Thành viên 1**.
  - Kết nối dữ liệu theo tài liệu API Contract của **Thành viên 2**.
  - Hiển thị chính xác cấu trúc Markdown và Citation Cards của **Thành viên 3**.
  - Báo cáo bug cho **Thành viên 2** và **Thành viên 3** xử lý khi tích hợp.
- **Tiêu chí hoàn thành (DoD):** Giao diện chuẩn thẩm mỹ UTT, hoạt động mượt mà trên Chrome, Edge, Safari (cả Desktop và Mobile), kết nối API không có lỗi 4xx/5xx bất thường, vượt qua 100% các ca kiểm thử E2E.

---

## 11.3. Bảng Ma trận Trách nhiệm RASI (Responsible, Accountable, Support, Informed)

| Hạng mục Công việc cốt lõi | Thành viên 1 (BA) | Thành viên 2 (Backend) | Thành viên 3 (AI/RAG) | Thành viên 4 (Frontend) |
|---|:---:|:---:|:---:|:---:|
| **1. Đặc tả yêu cầu & Quản lý phạm vi** | **A / R** | S | S | S |
| **2. Thu thập văn bản UTT & Thẩm định hiệu lực**| **A / R** | S | I | I |
| **3. Xây dựng CSDL PostgreSQL & Migrations** | I | **A / R** | S | I |
| **4. Phát triển RESTful APIs & Bảo mật JWT** | I | **A / R** | S | S |
| **5. Parser PDF/DOCX & Ingestion Pipeline** | S | **A / R** | S | I |
| **6. Semantic Chunking & FAISS Vector Index** | I | S | **A / R** | I |
| **7. Hybrid Search (BM25 + RRF) & Reranking**| I | S | **A / R** | I |
| **8. Prompt Guardrails & LLM Integration** | S | S | **A / R** | I |
| **9. Phát triển Giao diện React & Chatbot Widget**| I | S | I | **A / R** |
| **10. Tích hợp Hệ thống Toàn trình (E2E)** | I | S | S | **A / R** |
| **11. Chạy Benchmark Đánh giá RAG 100 câu** | S | I | **A / R** | S |
| **12. Kiểm thử Tự động & Báo cáo QA Đồ án** | S | S | S | **A / R** |

*Ghi chú mã RASI:*
- **A (Accountable):** Người chịu trách nhiệm cao nhất về kết quả cuối cùng (Chỉ có 1 người duy nhất cho mỗi hạng mục).
- **R (Responsible):** Người trực tiếp bắt tay thực thi công việc.
- **S (Support):** Người phối hợp hỗ trợ kỹ thuật hoặc cung cấp dữ liệu đầu vào.
- **I (Informed):** Người được thông báo kết quả sau khi hoàn thành.
