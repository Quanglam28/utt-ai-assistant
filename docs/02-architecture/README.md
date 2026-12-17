# BỘ TÀI LIỆU THIẾT KẾ KIẾN TRÚC VÀ GIẢI PHÁP KỸ THUẬT – DỰ ÁN UTT AI ASSISTANT

| Thuộc tính | Nội dung |
|---|---|
| **Dự án** | UTT AI Assistant – Trợ lý thông minh hỗ trợ hỏi đáp quy định và dịch vụ sinh viên UTT |
| **Giai đoạn** | **STEP 2: Thiết kế Kiến trúc và Giải pháp Kỹ thuật (System Architecture & Technical Design)** |
| **Phiên bản tài liệu** | **2.0 – Architecture Baseline Chính thức** |
| **Trạng thái phê duyệt** | Đã hoàn thành 100% thiết kế kỹ thuật, sẵn sàng nghiệm thu chuyển giao sang STEP 3 |
| **Quy mô dự án** | 14 tuần – 4 thành viên |

---

## 1. Mục đích và Ý nghĩa của Bộ tài liệu STEP 2

Bộ tài liệu này được xây dựng bởi vai trò kết hợp của **Solution Architect, Senior Software Architect, Database Architect và Senior AI Engineer**. Đây là tài liệu thiết kế kỹ thuật chi tiết nhất, đóng vai trò:
1. **Bản thiết kế kỹ thuật (Blueprints):** Định hình toàn bộ cấu trúc mã nguồn, mô hình dữ liệu quan hệ, quy trình xử lý AI và hợp đồng API trước khi tiến hành viết mã nguồn.
2. **Loại bỏ rủi ro tích hợp:** Khắc phục triệt để hiện tượng xung đột mã định danh, thiếu trường dữ liệu, hoặc không tương thích giữa Frontend và Backend ở các tuần sau.
3. **Phân định rõ ràng trách nhiệm:** Mỗi thành viên trong nhóm 4 người nắm chắc 100% phạm vi công việc, sản phẩm bàn giao, hợp đồng giao tiếp kỹ thuật và tiêu chí hoàn thành.

---

## 2. Mục lục Bộ tài liệu Kiến trúc Kỹ thuật (11 Tài liệu chuyên sâu)

Toàn bộ tài liệu được lưu trữ có hệ thống trong thư mục [`docs/02-architecture/`](file:///d:/UTT%20%20CHATBOX/docs/02-architecture/):

| STT | Tên tệp tài liệu | Kích thước | Mô tả nội dung tóm tắt | Trạng thái |
|:---:|---|:---:|---|:---:|
| **01** | [`01-system-architecture.md`](./01-system-architecture.md) | ~14 KB | Kiến trúc phân tầng (Clean Architecture), kiến trúc Frontend, Backend, AI/RAG, Lưu trữ, Bảo mật, Triển khai và 4 sơ đồ Mermaid chi tiết. | **Hoàn thành** |
| **02** | [`02-technology-stack.md`](./02-technology-stack.md) | ~13 KB | Phân tích sâu ưu/nhược điểm, lý do lựa chọn, rủi ro, phương án thay thế và Bảng STACK CÔNG NGHỆ CHỐT CHÍNH THỨC. | **Hoàn thành** |
| **03** | [`03-database-design.md`](./03-database-design.md) | ~16 KB | Thiết kế CSDL PostgreSQL 15+ gồm 16 bảng dữ liệu, khóa chính UUID, chỉ mục, ràng buộc, phân định trạng thái và sơ đồ ERD Mermaid toàn diện. | **Hoàn thành** |
| **04** | [`04-rag-pipeline-design.md`](./04-rag-pipeline-design.md) | ~17 KB | Đặc tả chi tiết 2 quy trình: Ingestion Pipeline (10 bước) và Question Answering Pipeline (Hybrid Search RRF + Reranker + Prompt an toàn + Sơ đồ Sequence). | **Hoàn thành** |
| **05** | [`05-api-design.md`](./05-api-design.md) | ~17 KB | Đặc tả chi tiết 12 nhóm RESTful API có phiên bản `/api/v1/*`, định dạng JSON chuẩn hóa, schema Request/Response, ví dụ JSON và bảng mã lỗi. | **Hoàn thành** |
| **06** | [`06-ui-ux-design.md`](./06-ui-ux-design.md) | ~15 KB | Thiết kế giao diện nhận diện thương hiệu UTT, 10 màn hình cốt lõi, cơ chế Chatbot Widget nổi (tham chiếu Phenikaa), trạng thái từ chối an toàn và sơ đồ UI Flow. | **Hoàn thành** |
| **07** | [`07-security-design.md`](./07-security-design.md) | ~14 KB | Thiết kế bảo mật phòng thủ theo chiều sâu (OWASP Top 10 Web & LLM): Chống Indirect Prompt Injection, xác thực Bearer JWT, RBAC, Rate Limiting, Safe Logging. | **Hoàn thành** |
| **08** | [`08-deployment-design.md`](./08-deployment-design.md) | ~13 KB | Thiết kế 3 môi trường (Dev, Staging, Prod Demo), cấu hình Docker Compose, tệp mẫu biến môi trường `.env.example`, sao lưu CSDL và phương án demo 0đ. | **Hoàn thành** |
| **09** | [`09-test-design.md`](./09-test-design.md) | ~13 KB | Chiến lược kiểm thử 8 cấp độ, bộ 9 chỉ số đo lường RAG (Recall@K, MRR, Faithfulness, Citation), rubric chấm điểm 10 điểm và ma trận kiểm thử tích hợp. | **Hoàn thành** |
| **10** | [`10-architecture-traceability-matrix.md`](./10-architecture-traceability-matrix.md) | ~12 KB | Ma trận truy vết kiến trúc toàn diện 9 cấp bậc, kiểm chứng độ bao phủ 100% đối với 24 FR, 15 BR và 22 AC từ STEP 1. | **Hoàn thành** |
| **11** | [`11-team-technical-responsibility.md`](./11-team-technical-responsibility.md) | ~13 KB | Phân công trách nhiệm kỹ thuật cho nhóm 4 thành viên theo nguyên tắc Trách nhiệm đơn nhất (Single Accountability) và ma trận RASI chi tiết. | **Hoàn thành** |
| **12** | [`12-official-requirement-alignment.md`](./12-official-requirement-alignment.md) | ~23 KB | Bản đối chiếu và điều chỉnh theo yêu cầu chính thức ĐỀ TÀI 04, phân định cơ bản/nâng cao, khung thực nghiệm chunking. | **Hoàn thành** |
| **13** | [`13-vietnamese-coding-convention.md`](./13-vietnamese-coding-convention.md) | ~17 KB | Quy chuẩn lập trình và Việt hóa toàn bộ mã nguồn: Tên biến, hàm, lớp, CSDL, API, cấu trúc thư mục và adapter. | **Hoàn thành** |
| **14** | [`STEP2-ACCEPTANCE-REPORT.md`](./STEP2-ACCEPTANCE-REPORT.md) | ~14 KB | Báo cáo nghiệm thu và thẩm định kỹ thuật STEP 2 với 13 tiêu chí PASS toàn diện. | **Hoàn thành** |

---

## 3. Tóm tắt Quyết định Kỹ thuật và Stack Công nghệ Đã Chốt

1. **Frontend:** React 18 + TypeScript + Vite + Tailwind CSS + Lucide Icons + Axios.
2. **Backend:** Python 3.10+ + FastAPI Framework + Pydantic v2 + SQLAlchemy 2.0 (Async) + asyncpg.
3. **Database & Storage:** PostgreSQL 15+ (CSDL quan hệ) + FAISS (IndexFlatIP vector search) + rank-bm25 (Keyword search) + File System Vault (Tệp PDF/DOCX cô lập).
4. **AI & RAG Engine:**
   - Embedding Model: `intfloat/multilingual-e5-small` (384 chiều, chạy tối ưu trên CPU cục bộ).
   - Fusion Algorithm: Reciprocal Rank Fusion (RRF, $k=60$) kết hợp kết quả từ BM25 và FAISS.
   - Reranker Model: Cross-Encoder chuyên dụng đa ngôn ngữ tiếng Việt (ngưỡng cắt $\tau = 0.35$).
   - Generation LLM: OpenAI GPT-4o-mini (hoặc Google Gemini 1.5 Flash) cấu hình chế độ Structured JSON Output.
5. **Containerization & Deployment:** Docker & Docker Compose, hỗ trợ chạy Localhost độc lập (0đ) và sẵn sàng deploy Cloud tiết kiệm chi phí.

---

## 4. Hướng dẫn Chuyển tiếp sang STEP 3

> [!IMPORTANT]
> **Quy tắc chuyển giao:**
> - Toàn bộ tài liệu thiết kế kỹ thuật ở **STEP 2** đã được hoàn thiện độc lập và khách quan, không viết mã nguồn ứng dụng trước khi được phê duyệt.
> - Sau khi người dùng/nhóm xác nhận báo cáo nghiệm thu **`STEP2-ACCEPTANCE-REPORT.md`**, nhóm sẽ chính thức bắt đầu **STEP 3: Triển khai Cài đặt Môi trường, Xây dựng Khung Ứng dụng Backend & Frontend, và Thiết lập CSDL PostgreSQL**.
