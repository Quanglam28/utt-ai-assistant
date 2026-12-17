# BỘ TÀI LIỆU ĐẶC TẢ YÊU CẦU PHẦN MỀM (SRS) – DỰ ÁN UTT AI ASSISTANT

| Thuộc tính | Nội dung |
|---|---|
| **Tên dự án** | UTT AI Assistant – Trợ lý thông minh hỗ trợ hỏi đáp quy định và dịch vụ sinh viên UTT |
| **Giai đoạn** | **STEP 1: Phân tích nghiệp vụ và Đặc tả yêu cầu phần mềm** |
| **Phiên bản tài liệu** | **1.0 – Baseline chuẩn hóa hoàn chỉnh** |
| **Trạng thái phê duyệt** | Sẵn sàng nghiệm thu nội bộ nhóm và trình Giảng viên hướng dẫn |
| **Quy mô dự án** | 14 tuần – 4 thành viên |

---

## 1. Mục đích và Ý nghĩa của Bộ tài liệu STEP 1

Bộ tài liệu này được xây dựng bởi vai trò kết hợp của **Senior Business Analyst, Software Architect và Technical Project Manager**. Đây là sản phẩm trí tuệ nền tảng của giai đoạn STEP 1, đóng vai trò:
1. **Chuẩn mực hóa pháp lý kỹ thuật:** Xác định ranh giới chức năng rõ ràng, giải quyết triệt để các mâu thuẫn mã định danh, loại bỏ tình trạng suy đoán quy định học vụ UTT.
2. **Khung sườn cho STEP 2:** Làm đầu vào trực tiếp, không thể thay đổi cho giai đoạn thiết kế kiến trúc phân tầng, CSDL quan hệ (ERD/Data Dictionary) và hợp đồng API (API Contract).
3. **Cơ sở nghiệm thu khoa học:** Đảm bảo toàn bộ 24 Yêu cầu chức năng (FR) đều được truy vết sang Use Case, Quy tắc nghiệp vụ và Tiêu chí nghiệm thu định lượng (AC).

---

## 2. Mục lục Bộ tài liệu chuẩn hóa (11 Tài liệu chuyên sâu)

Toàn bộ tài liệu được lưu trữ có hệ thống trong thư mục `docs/01-requirements/`:

| STT | Tên tệp tài liệu | Mô tả tóm tắt nội dung | Trạng thái |
|:---:|---|---|:---:|
| **01** | [`01-project-overview.md`](./01-project-overview.md) | Tổng quan dự án, bối cảnh đào tạo UTT, mục tiêu SMART, định hướng giao diện UTT + Chatbot nổi, tiêu chí thành công cấp dự án. | **Hoàn thành** |
| **02** | [`02-scope.md`](./02-scope.md) | Ranh giới Trong phạm vi (In Scope: Nhóm A, B, C, D), Ngoài phạm vi (Out of Scope), phân loại MoSCoW và quy trình kiểm soát thay đổi. | **Hoàn thành** |
| **03** | [`03-srs.md`](./03-srs.md) | Đặc tả yêu cầu phần mềm tổng thể (SRS), cấu hình công nghệ, danh mục chuẩn 24 FR, yêu cầu giao diện (UI), yêu cầu dữ liệu và an toàn. | **Hoàn thành** |
| **04** | [`04-actor-usecase.md`](./04-actor-usecase.md) | Đặc tả 7 Tác nhân (ACT), 20 Use Case (UC) chi tiết, ma trận phân quyền tác nhân và Sơ đồ Use Case toàn diện bằng Mermaid. | **Hoàn thành** |
| **05** | [`05-functional-requirements.md`](./05-functional-requirements.md) | Đặc tả chi tiết 24 Yêu cầu chức năng (FR-001 đến FR-024) gồm Input, Output, Logic xử lý và kịch bản ngoại lệ, khắc phục xung đột ID. | **Hoàn thành** |
| **06** | [`06-non-functional-requirements.md`](./06-non-functional-requirements.md) | 30 Yêu cầu phi chức năng (NFR) đo lường được: Hiệu năng p50/p95, độ sẵn sàng, bảo mật khóa API, chống prompt injection, WCAG 2.1 AA. | **Hoàn thành** |
| **07** | [`07-business-rules.md`](./07-business-rules.md) | 15 Quy tắc nghiệp vụ bất biến (BR), phân định rõ ràng giữa Trạng thái kỹ thuật (`READY`) và Trạng thái hiệu lực nghiệp vụ (`VERIFIED_ACTIVE`). | **Hoàn thành** |
| **08** | [`08-acceptance-criteria.md`](./08-acceptance-criteria.md) | 22 Tiêu chí nghiệm thu (AC), rubric chấm điểm câu trả lời 10 điểm, phân công 4 thành viên và kế hoạch chi tiết 14 tuần (W01 - W14). | **Hoàn thành** |
| **09** | [`09-requirement-traceability-matrix.md`](./09-requirement-traceability-matrix.md) | Ma trận truy vết yêu cầu (RTM) liên kết toàn diện $FR \leftrightarrow UC \leftrightarrow BR \leftrightarrow NFR \leftrightarrow AC \leftrightarrow TC$ đạt độ bao phủ 100%. | **Hoàn thành** |
| **10** | [`10-system-context.md`](./10-system-context.md) | Mô hình hóa ngữ cảnh hệ thống, ranh giới kỹ thuật, các thực thể ngoài, giao thức kết nối và Sơ đồ System Context bằng Mermaid. | **Hoàn thành** |
| **11** | [`11-risk-and-assumptions.md`](./11-risk-and-assumptions.md) | Bảng giả định kỹ thuật, ma trận đánh giá rủi ro, kế hoạch giảm thiểu và danh mục 8 câu hỏi/vấn đề mở cần xác nhận với Nhà trường. | **Hoàn thành** |

---

## 3. Cấu hình Công nghệ Định hướng đã Thống nhất

- **Giao diện Người dùng (Frontend):** React 18+, TypeScript, Tailwind CSS, Lucide-React. Thiết kế Web Portal nhận diện UTT tích hợp Chatbot Widget nổi ở góc dưới bên phải (tham chiếu tương tác Phenikaa).
- **Máy chủ Ứng dụng (Backend):** Python 3.10+, FastAPI framework, Pydantic v2 xác thực schema, cấu trúc phân tầng Clean Architecture.
- **Cơ sở Dữ liệu (Database):** PostgreSQL (quản lý metadata văn bản, chunks, lịch sử phiên chat, từ điển viết tắt, audit logs).
- **Mô hình Trí tuệ Nhân tạo (AI & RAG Engine):**
  - *Embedding Model:* `intfloat/multilingual-e5-small` (384 chiều, tối ưu tiếng Việt).
  - *Vector Search:* Thư viện FAISS (`IndexFlatIP` tương đương cosine similarity).
  - *Keyword Search:* Thuật toán BM25 kết hợp tách từ tiếng Việt.
  - *Hybrid Search:* Hợp nhất điểm xếp hạng theo thuật toán Reciprocal Rank Fusion (RRF).
  - *Reranking:* Mô hình Cross-Encoder chuyên dụng đa ngôn ngữ tiếng Việt.
  - *Generation LLM:* Gọi API thương mại (OpenAI GPT-4o-mini hoặc Google Gemini 1.5 Flash) cấu hình chế độ Structured JSON Output.
- **Xử lý Tài liệu (Ingestion Pipeline):** Thư viện PyMuPDF (`fitz`), `python-docx`, giải thuật Semantic Chunking giữ số trang và cấu trúc Điều/Khoản.

---

## 4. Bảng Quy ước Mã định danh Chuẩn hóa

Hệ thống tuân thủ nghiêm ngặt quy ước mã định danh duy nhất xuyên suốt tất cả tài liệu:
- `ACT-xxx`: Mã tác nhân người dùng hoặc hệ thống ngoài (ACT-01 đến ACT-07).
- `UC-xxx`: Mã trường hợp sử dụng (UC-001 đến UC-020).
- `FR-xxx`: Mã yêu cầu chức năng (FR-001 đến FR-024).
- `NFR-xxx`: Mã yêu cầu phi chức năng (NFR-001 đến NFR-030).
- `BR-xxx`: Mã quy tắc nghiệp vụ bất biến (BR-001 đến BR-015).
- `AC-xxx`: Mã tiêu chí nghiệm thu định lượng (AC-001 đến AC-022).
- `TC-xxx`: Mã kịch bản kiểm thử (Test Scenario / Test Case).

---

## 5. Tóm tắt Phân công Nhóm 4 Người và Tiến độ 14 Tuần

| Thành viên | Vai trò chuyên môn | Trách nhiệm chính trong dự án | Mốc sản phẩm cốt lõi |
|---|---|---|---|
| **Thành viên 1** | **BA & Quản lý Dữ liệu** | Phân tích nghiệp vụ, Quản lý tài liệu quy chế UTT, Chuẩn hóa siêu dữ liệu, Xây dựng từ điển viết tắt, Quản trị bộ Benchmark 100–150 câu. | Bộ tài liệu SRS, Kho văn bản UTT chuẩn, Bộ câu hỏi kiểm thử. |
| **Thành viên 2** | **Kiến trúc sư & Backend** | Thiết kế kiến trúc phần mềm, Thiết kế CSDL PostgreSQL, Phát triển RESTful API FastAPI, Module Ingestion trích xuất văn bản và băm đoạn. | Mã nguồn Backend, Script CSDL, Swagger API Docs, Ingestion Engine. |
| **Thành viên 3** | **AI & RAG Engineer** | Xây dựng Pipeline tìm kiếm lai (BM25 + FAISS qua RRF), Tích hợp Cross-Encoder Reranker, Thiết kế Prompt RAG, Kết nối LLM API và đo lường Benchmark. | Retrieval Module, Vector Index, RAG Engine an toàn, Báo cáo thực nghiệm. |
| **Thành viên 4** | **Frontend & Kiểm thử QA** | Phát triển ứng dụng React + TypeScript + Tailwind CSS, Thiết kế Website UTT và Chatbot Widget nổi, Tích hợp End-to-End, Lập Test Plan và điều phối QA. | Ứng dụng Frontend hoàn chỉnh, Chatbot Widget, Báo cáo kiểm thử E2E. |

**Tóm tắt các Cổng kiểm soát (Milestones):**
- **M1 (Tuần 1):** Phê duyệt Baseline STEP 1 (Tài liệu SRS, RTM, Risk, Scope).
- **M2 (Tuần 2):** Phê duyệt Thiết kế STEP 2 (Kiến trúc phân tầng, ERD CSDL, API Specs).
- **M3 (Tuần 4):** Kho tri thức 20 văn bản UTT và Ingestion Engine hoạt động ổn định.
- **M4 (Tuần 8):** Đóng gói Pipeline truy xuất tối ưu (Recall@5 $\ge 85\%$).
- **M5 (Tuần 10):** Đóng gói Pipeline RAG an toàn, chống ảo giác và có trích dẫn chuẩn.
- **M6 (Tuần 12):** Tích hợp hoàn chỉnh hệ thống Frontend và Backend.
- **M7 (Tuần 14):** Chạy toàn bộ Benchmark, nghiệm thu sản phẩm và bảo vệ đồ án tốt nghiệp.

---

## 6. Hướng dẫn Chuyển tiếp sang STEP 2

> [!IMPORTANT]
> **Quy tắc chuyển giao:**
> - Giai đoạn **STEP 1** chính thức hoàn thành khi tất cả các thành viên trong nhóm và Giảng viên hướng dẫn xác nhận phê duyệt bộ tài liệu này.
> - **Tuyệt đối không được viết mã nguồn ứng dụng (React/Python) hoặc tạo CSDL thật** khi chưa hoàn thành tài liệu thiết kế chi tiết ở **STEP 2** (Bao gồm: Sơ đồ kiến trúc tầng, Thiết kế CSDL quan hệ ERD chi tiết, Data Dictionary, OpenAPI Specs và Threat Model).
