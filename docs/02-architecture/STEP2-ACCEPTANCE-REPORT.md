# BÁO CÁO NGHIỆM THU VÀ THẨM ĐỊNH THIẾT KẾ KỸ THUẬT (STEP 2 ACCEPTANCE REPORT)

| Thuộc tính | Nội dung |
|---|---|
| **Dự án** | UTT AI Assistant – Trợ lý thông minh hỗ trợ hỏi đáp quy định và dịch vụ sinh viên UTT |
| **Giai đoạn thẩm định** | **STEP 2: Thiết kế Kiến trúc và Giải pháp Kỹ thuật (System Architecture & Technical Design)** |
| **Phiên bản báo cáo** | 2.0 – Final Acceptance Report |
| **Ngày lập báo cáo** | 12/11/2026 |
| **Hội đồng thẩm định** | Solution Architect, Database Architect, Senior AI Engineer, QA Lead |

---

## 1. Danh sách Tệp Tài liệu Đã Hoàn thành trong STEP 2

Toàn bộ 12 tài liệu thiết kế kỹ thuật chuyên sâu đã được khởi tạo hoàn chỉnh tại thư mục [`docs/02-architecture/`](file:///d:/UTT%20%20CHATBOX/docs/02-architecture/):

1. [`01-system-architecture.md`](./01-system-architecture.md) – Thiết kế kiến trúc phân tầng, kiến trúc các phân hệ và 4 sơ đồ Mermaid (System Architecture, Component, Deployment, Data Flow).
2. [`02-technology-stack.md`](./02-technology-stack.md) – Phân tích chi tiết ưu nhược điểm công nghệ, rủi ro, phương án thay thế và Bảng chốt stack công nghệ chính thức.
3. [`03-database-design.md`](./03-database-design.md) – Thiết kế CSDL PostgreSQL 15+ gồm 16 bảng, ràng buộc, chỉ mục tối ưu và sơ đồ ERD Mermaid toàn diện.
4. [`04-rag-pipeline-design.md`](./04-rag-pipeline-design.md) – Thiết kế chi tiết quy trình nạp liệu Ingestion, quy trình hỏi đáp RAG, giải thuật RRF, Cross-Encoder, Prompt an toàn và Sơ đồ Sequence.
5. [`05-api-design.md`](./05-api-design.md) – Thiết kế 12 nhóm RESTful API có phiên bản `/api/v1/*`, schema JSON chuẩn hóa, ví dụ cụ thể và bảng mã lỗi nghiệp vụ.
6. [`06-ui-ux-design.md`](./06-ui-ux-design.md) – Thiết kế giao diện nhận diện thương hiệu UTT, 10 màn hình cốt lõi, cơ chế Chatbot Widget nổi (tham chiếu Phenikaa), trạng thái từ chối an toàn và sơ đồ UI Flow.
7. [`07-security-design.md`](./07-security-design.md) – Thiết kế bảo mật phòng thủ theo chiều sâu (OWASP Top 10 Web & LLM), phòng chống Indirect Prompt Injection, kiểm soát quyền RBAC và an toàn tệp tải lên.
8. [`08-deployment-design.md`](./08-deployment-design.md) – Thiết kế 3 môi trường triển khai, cấu hình Docker Compose, tệp mẫu biến môi trường `.env.example`, sao lưu CSDL và phương án demo 0đ.
9. [`09-test-design.md`](./09-test-design.md) – Chiến lược kiểm thử 8 cấp độ, bộ 9 chỉ số đo lường RAG (Recall@K, MRR, Faithfulness, Citation), rubric chấm điểm 10 điểm và ma trận kiểm thử tích hợp.
10. [`10-architecture-traceability-matrix.md`](./10-architecture-traceability-matrix.md) – Ma trận truy vết kiến trúc 9 cấp bậc, kiểm chứng độ bao phủ 100% đối với toàn bộ yêu cầu STEP 1.
11. [`11-team-technical-responsibility.md`](./11-team-technical-responsibility.md) – Phân công trách nhiệm kỹ thuật cho nhóm 4 thành viên theo nguyên tắc Trách nhiệm đơn nhất và ma trận RASI chi tiết.
12. [`12-official-requirement-alignment.md`](./12-official-requirement-alignment.md) – Bản đối chiếu và điều chỉnh theo yêu cầu chính thức ĐỀ TÀI 04, phân định cơ bản/nâng cao, khung thực nghiệm so sánh chunking.
13. [`13-vietnamese-coding-convention.md`](./13-vietnamese-coding-convention.md) – Quy chuẩn lập trình và Việt hóa toàn bộ mã nguồn: Tên biến, hàm, lớp, bảng CSDL, endpoint API, cấu trúc thư mục và adapter.
14. [`README.md`](./README.md) – Hướng dẫn đọc, bảng mục lục liên kết và cẩm nang định hướng cho toàn bộ thư mục kiến trúc.

---

## 2. Tóm tắt Nội dung Chính của Từng Tài liệu

- **Kiến trúc hệ thống (`01`):** Áp dụng mô hình Clean Architecture phân tầng độc lập. RAG được thiết kế theo mô hình hai luồng (Dual-path: Offline Ingestion & Online Inference). Có đầy đủ 4 sơ đồ Mermaid trực quan.
- **Stack công nghệ (`02`):** Chốt bộ công nghệ tối ưu cho đồ án: React 18 + TypeScript + Tailwind CSS (Frontend), FastAPI + Python 3.10+ (Backend), PostgreSQL 15+ (CSDL), FAISS + multilingual-e5-small + BM25 + Cross-Encoder (AI RAG), OpenAI GPT-4o-mini / Gemini Flash (LLM API).
- **Thiết kế CSDL (`03`):** 16 bảng chuẩn hóa 3NF, sử dụng khóa chính UUIDv4, đánh chỉ mục B-Tree và GIN tối ưu, phân định rõ rệt giữa Trạng thái kỹ thuật (`DRAFT`, `PROCESSING`, `READY`, `FAILED`) và Trạng thái hiệu lực nghiệp vụ (`VERIFIED_ACTIVE`, `UNKNOWN`, `CONFLICTING`, `VERIFIED_INACTIVE`).
- **Quy trình RAG (`04`):** Quy trình Ingestion 10 bước bảo toàn số trang PDF vật lý và cấu trúc Điều/Khoản. Quy trình QA kết hợp tìm kiếm lai BM25 + FAISS qua RRF ($k=60$) và Cross-Encoder Reranker ($\tau=0.35$). Prompt đóng gói thẻ XML chống prompt injection gián tiếp.
- **Thiết kế API (`05`):** 12 nhóm API RESTful có cấu trúc phản hồi `thanh_cong`/`loi` đồng nhất, hỗ trợ truy vết qua `ma_yeu_cau`, định nghĩa đầy đủ schema Request/Response và ví dụ JSON trực quan.
- **Thiết kế UI/UX (`06`):** Tái hiện nhận diện UTT (Navy Blue `#0B3B60`, Orange `#E87722`), Chatbot Widget nổi góc phải hỗ trợ 3 trạng thái kích thước (kèm Full-screen mobile), thẻ trích dẫn Citation Card có popover xem trước trang gốc, hộp cảnh báo màu vàng khi từ chối an toàn hoặc có mâu thuẫn văn bản.
- **Thiết kế Bảo mật (`07`):** Phòng thủ theo chiều sâu: Xác thực Bearer JWT, phân quyền RBAC 4 vai trò, cách ly tệp tải lên (SHA-256, dung lượng $\le 20\text{MB}$), phòng chống Indirect Prompt Injection, không lưu secret trong Git, Rate limiting 20 req/phút.
- **Thiết kế Triển khai (`08`):** Đóng gói Docker Compose, tệp mẫu biến môi trường `.env.example`, quy trình backup/restore dữ liệu và phương án demo cục bộ hoàn toàn miễn phí (0 VNĐ).
- **Thiết kế Kiểm thử (`09`):** 8 cấp độ kiểm thử, bộ 9 chỉ số đo lường RAG học thuật (Recall@5 $\ge 85\%$, MRR $\ge 0.70$), rubric chấm điểm 10 điểm và ma trận kiểm thử liên kết.
- **Ma trận truy vết (`10`):** Ánh xạ 9 cấp bậc $FR \rightarrow UC \rightarrow BR \rightarrow NFR \rightarrow AC \rightarrow Module \rightarrow API \rightarrow DB \rightarrow Test$, đạt độ bao phủ $100\%$ ($24/24$ FRs).
- **Phân công trách nhiệm (`11`):** Phân công 4 thành viên theo nguyên tắc Trách nhiệm đơn nhất (Single Accountability) và ma trận RASI chi tiết.
- **Đối chiếu Đề tài 04 (`12`):** Bản đối chiếu toàn diện bám sát đề bài chính thức, phân định rõ chức năng cơ bản vs. nâng cao, ưu tiên 2 trọng tâm nâng cao (Hybrid Search Reranking và So sánh thực nghiệm các chiến lược Chunking).
- **Quy chuẩn Việt hóa (`13`):** Quy chuẩn lập trình bắt buộc: Tên biến, hàm, lớp, module, bảng CSDL, endpoint API sử dụng tiếng Việt không dấu; chú thích, thông báo lỗi và giao diện tiếng Việt có dấu; adapter pattern cho thư viện ngoài.

---

## 3. Các Quyết định Kiến trúc Quan trọng Đã Thống nhất (Key Architectural Decisions)

1. **Quyết định 1 – Kiến trúc Hai luồng RAG Tách biệt (Dual-Path RAG):** Tách riêng luồng xử lý văn bản nặng (Ingestion ngầm bất đồng bộ) khỏi luồng phục vụ hỏi đáp trực tiếp (Inference thời gian thực), đảm bảo độ trễ trả lời người dùng luôn đạt $p95 \le 15\text{s}$.
2. **Quyết định 2 – Tìm kiếm Lai RRF kết hợp Cross-Encoder Reranker:** Không sử dụng duy nhất tìm kiếm ngữ nghĩa vector (vì dễ mất các số hiệu quyết định học vụ) mà kết hợp song song BM25 và FAISS qua thuật toán Reciprocal Rank Fusion, sau đó dùng Cross-Encoder tinh lọc Top 3-5 đoạn đạt điểm $\ge 0.35$.
3. **Quyết định 3 – Phân định Tuyệt đối giữa Trạng thái Kỹ thuật và Trạng thái Hiệu lực:** Nghiêm cấm coi tệp đã lập chỉ mục (`READY`) là văn bản đang có hiệu lực thi hành; trạng thái hiệu lực pháp lý bắt buộc do Quản trị viên con người xác nhận (`VERIFIED_ACTIVE`, `UNKNOWN`, `CONFLICTING`).
4. **Quyết định 4 – Đóng gói Ngữ cảnh chống Indirect Prompt Injection (XML Sandboxing):** Coi toàn bộ văn bản quy chế là dữ liệu thô không tin cậy, bao bọc trong thẻ XML `<context_document>`, chỉ thị LLM bỏ qua mọi mệnh lệnh nằm trong tài liệu.
5. **Quyết định 5 – Kiến trúc Định danh Phiên phi Trạng thái (Stateless Anonymous Session):** Sinh viên không cần đăng nhập vẫn hỏi đáp được qua `session_id`, loại bỏ rủi ro rò rỉ dữ liệu cá nhân sinh viên và tối ưu hóa tính tiện dụng.
6. **Quyết định 6 – Chiến lược Triển khai Demo Tiết kiệm (0 VNĐ):** Đóng gói trọn vẹn trong Docker Compose chạy Localhost độc lập trên máy tính cá nhân cho buổi bảo vệ đồ án, không phụ thuộc vào Internet hội trường trường, sử dụng mô hình GPT-4o-mini với chi phí dưới $0.5$ USD cho toàn bộ buổi báo cáo.
7. **Quyết định 7 – Bám sát 2 Trọng tâm Nâng cao của Đề tài 04:** Thiết lập rõ ràng lộ trình thực nghiệm: (1) Hybrid Search kết hợp BM25 + FAISS qua RRF có Cross-Encoder Reranking; (2) So sánh định lượng 3 chiến lược Chunking (Fixed-size 300/500/800t, Semantic Quy chế Điều/Khoản, Hierarchical) tới Recall@K và MRR.
8. **Quyết định 8 – Quy định Bắt buộc Việt hóa Toàn bộ Mã nguồn:** Thiết lập quy ước xuyên suốt dự án từ STEP 3: Tên biến, hàm, lớp, module, thư mục, bảng/cột CSDL và endpoint API sử dụng tiếng Việt không dấu; chú thích, thông báo lỗi và UI sử dụng tiếng Việt có dấu.

---

## 4. Các Giả định và Vấn đề Cần Xác nhận Tiếp theo (Open Issues & Next Actions)

Dựa trên bảng TBD từ STEP 1 (`docs/01-requirements/11-risk-and-assumptions.md`), nhóm duy trì kế hoạch làm việc với Nhà trường trong Tuần 2 và Tuần 3:
- **Vấn đề 1:** Thành viên 1 tiếp tục thu thập danh mục văn bản quy chế đào tạo chính thức áp dụng cho các khóa tuyển sinh (Khóa 71, 72, 73, 74) từ Phòng Đào tạo.
- **Vấn đề 2:** Nhóm chuẩn bị kinh phí dự trù $15 - $20 USD cho tài khoản OpenAI / Google Gemini API dùng chung cho đợt kiểm thử tích hợp ở Tuần 13.
- **Vấn đề 3:** Tạm thời đưa chức năng OCR tài liệu scan vào nhóm `Could Have` (không bắt buộc cho bản nghiệm thu đầu tiên), tập trung xử lý xuất sắc các văn bản PDF/DOCX kỹ thuật số chuẩn bằng `pypdf` và `python-docx`.

---

## 5. Danh sách Tiêu chí Thẩm định Nghiệm thu STEP 2 (Checklist PASS / FAIL)

| STT | Tiêu chí Kiểm định Kỹ thuật | Trạng thái | Đánh giá Chi tiết |
|:---:|---|:---:|---|
| **01** | Đủ 14 tệp tài liệu trong `docs/02-architecture/` theo đúng danh mục bắt buộc | **PASS** | Đã tạo đủ 14 tệp Markdown có nội dung sâu sắc, chi tiết, không có tệp trống. |
| **02** | Toàn bộ các sơ đồ Mermaid có cú pháp chuẩn, hiển thị chính xác | **PASS** | Đã kiểm tra cú pháp Mermaid cho Sơ đồ Kiến trúc, ERD, Sequence, UI Flow, Deployment. |
| **03** | Tính nhất quán tuyệt đối với tài liệu STEP 1 (FR, NFR, BR, UC, AC, Actor) | **PASS** | Bảo toàn nguyên vẹn 24 FRs, 30 NFRs, 15 BRs, 20 UCs, 22 ACs, 7 Actors; không tự ý đổi ID. |
| **04** | Stack công nghệ được phân tích sâu sắc, có ưu/nhược điểm, phương án thay thế | **PASS** | Bảng chốt công nghệ phân định rõ ràng vai trò và người phụ trách cho từng tầng. |
| **05** | Thiết kế CSDL PostgreSQL chi tiết, có khóa chính UUID, chỉ mục, ràng buộc và ERD | **PASS** | 16 bảng dữ liệu chuẩn hóa 3NF, có phân định trạng thái kỹ thuật và nghiệp vụ. |
| **06** | Thiết kế API RESTful có versioning `/api/v1/*`, schema JSON, ví dụ và mã lỗi | **PASS** | 12 nhóm API với đầy đủ các phương thức, validation rules và cấu hình lỗi chuẩn hóa. |
| **07** | Thiết kế RAG Pipeline hoàn chỉnh (Ingestion 10 bước & QA Sequence có RRF + Rerank) | **PASS** | Bảo toàn số trang PDF, Semantic Chunking Điều/Khoản, Prompt an toàn chống injection. |
| **08** | Thiết kế Bảo mật toàn diện theo chuẩn OWASP Top 10 Web & LLM | **PASS** | Chống Indirect Prompt Injection, Bearer JWT RBAC, Rate Limiting, Safe Logging. |
| **09** | Ma trận truy vết kiến trúc (ATM) đạt độ bao phủ 100% | **PASS** | Ánh xạ đầy đủ $24/24$ FRs sang Module, API, CSDL và Test Scenarios, không có khoảng trống. |
| **10** | Phân công trách nhiệm kỹ thuật rõ ràng cho 4 thành viên theo ma trận RASI | **PASS** | Áp dụng nguyên tắc Trách nhiệm đơn nhất (Single Accountability), không chồng chéo vai trò. |
| **11** | Tuân thủ nghiêm ngặt yêu cầu chính thức của ĐỀ TÀI 04 | **PASS** | 20–50 tài liệu, 100–150 câu hỏi, pypdf/docx, BM25 baseline, E5+FAISS, 2 nội dung nâng cao, không SSO/ĐKHP thật. |
| **12** | Quy chuẩn lập trình và Việt hóa toàn bộ mã nguồn | **PASS** | Hoàn thành tài liệu 13 chuẩn hóa định danh tiếng Việt không dấu, CSDL, API và adapter pattern. |
| **13** | Tuân thủ nghiêm ngặt quy tắc giai đoạn: CHỈ THIẾT KẾ, TUYỆT ĐỐI CHƯA VIẾT CODE ỨNG DỤNG | **PASS** | Chưa tạo mã nguồn React/Python, chưa tạo DB thật, chưa cài package, không gọi LLM API. |

---

## 6. KẾT LUẬN NGHIỆM THU STEP 2

### **KẾT QUẢ: PASS (ĐẠT CHUẨN XUẤT SẮC)**

> **Ý kiến kết luận của Solution Architect:**  
> Toàn bộ hồ sơ **STEP 2: Thiết kế Kiến trúc và Giải pháp Kỹ thuật** cho dự án **UTT AI Assistant** đã được hoàn thiện chuyên sâu, đối chiếu và bám sát $100\%$ đề bài chính thức của **ĐỀ TÀI 04**, đồng thời thiết lập hoàn chỉnh **Quy chuẩn Việt hóa toàn bộ mã nguồn**. Hệ thống đáp ứng xuất sắc các tiêu chuẩn kỹ nghệ phần mềm và sẵn sàng chuyển sang **STEP 3: Triển khai Cài đặt Môi trường, Xây dựng Khung Ứng dụng Backend & Frontend, và Khởi tạo Cơ sở Dữ liệu**.
