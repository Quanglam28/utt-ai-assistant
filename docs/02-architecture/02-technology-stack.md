# 02. ĐẶC TẢ VÀ CHỐT STACK CÔNG NGHỆ (TECHNOLOGY STACK SPECIFICATION)

| Thuộc tính | Nội dung |
|---|---|
| **Dự án** | UTT AI Assistant – Trợ lý thông minh hỗ trợ hỏi đáp quy định và dịch vụ sinh viên UTT |
| **Giai đoạn** | **STEP 2: Thiết kế Kiến trúc và Giải pháp Kỹ thuật** |
| **Phiên bản tài liệu** | 2.0 – Technology Baseline |
| **Tác giả** | Solution Architect & Technical Project Manager |
| **Căn cứ quyết định** | Phân công nhóm 4 người, tiến độ 14 tuần, không gian máy tính sinh viên, yêu cầu RAG tiếng Việt chính xác cao |

---

## 2.1. Phân tích chi tiết các thành phần công nghệ

### 2.1.1. Tầng Giao diện Người dùng (Frontend Technologies)

#### 1. React 18+
- **Dùng để làm gì:** Thư viện nền tảng xây dựng toàn bộ giao diện Cổng thông tin demo UTT, Chatbot Widget nổi, các thành phần tương tác (Markdown chat, Quick Prompts, Thẻ trích dẫn) và trang quản trị văn bản.
- **Tại sao chọn:** React là tiêu chuẩn công nghiệp hiện đại, có hệ sinh thái thư viện phong phú nhất thế giới, tài liệu hỗ trợ dồi dào, phù hợp với kỹ năng của sinh viên CNTT.
- **Ưu điểm:** Cơ chế Virtual DOM tối ưu hiệu năng; mô hình Component tái sử dụng cao; cơ chế Hooks (`useState`, `useEffect`, `useReducer`) giúp quản lý trạng thái luồng hội thoại rõ ràng.
- **Hạn chế:** Cần cấu hình kèm các thư viện bổ trợ về định tuyến và styling; không có kiến trúc ràng buộc sẵn như Angular.
- **Khả năng tích hợp:** Tích hợp mượt mà với Vite, TypeScript và các thư viện UI hiện đại.
- **Chi phí & Rủi ro:** Mã nguồn mở hoàn toàn miễn phí ($0). Rủi ro quản lý re-render dư thừa được khắc phục bằng `useMemo` và `useCallback`.
- **Phương án thay thế:** *Vue.js* (dễ học nhưng ít phổ biến trong tuyển dụng bằng React), *Next.js* (mạnh về SSR nhưng dư thừa độ phức tạp cho một dự án SPA demo trong 14 tuần).

#### 2. TypeScript 5+
- **Dùng để làm gì:** Ngôn ngữ lập trình chính cho Frontend, định nghĩa các Interface/Type cho toàn bộ dữ liệu phản hồi từ Backend (Message, Citation, Document, Chunk).
- **Tại sao chọn:** Đảm bảo an toàn kiểu dữ liệu tĩnh (Type Safety), ngăn chặn lỗi cú pháp `undefined` hay `null` runtime vốn rất phổ biến trong JavaScript.
- **Ưu điểm:** Khả năng tự động hoàn thành mã (IntelliSense) xuất sắc trong VS Code; phát hiện lỗi ngay lúc biên dịch; tạo thành hợp đồng dữ liệu rõ ràng giữa Frontend (Thành viên 4) và Backend (Thành viên 2).
- **Hạn chế:** Tốn thêm thời gian khai báo type ban đầu.
- **Phương án thay thế:** *JavaScript thuần* (nhanh ban đầu nhưng cực kỳ rủi ro khi tích hợp hệ thống ở tuần 12).

#### 3. Vite 5+
- **Dùng để làm gì:** Công cụ xây dựng và máy chủ phát triển (Build Tool & Dev Server).
- **Tại sao chọn:** Tốc độ khởi động cực nhanh (tính bằng mili-giây) nhờ kiến trúc Native ES Modules (ESM) và Hot Module Replacement (HMR) tức thì.
- **Ưu điểm:** Nhanh gấp 10 - 20 lần so với Create-React-App (Webpack cũ); cấu hình gọn nhẹ; tối ưu hóa kích thước bundle đầu ra khi đóng gói sản xuất (`vite build`).
- **Phương án thay thế:** *Webpack / CRA* (chậm chạp, đã bị deprecated), *Next.js Turbopack* (phụ thuộc framework Next.js).

#### 4. Tailwind CSS 3+
- **Dùng để làm gì:** Khung định kiểu giao diện theo định hướng Utility-First, xây dựng dải màu thương hiệu nhận diện UTT (Navy Blue, Orange, White).
- **Tại sao chọn:** Giúp phát triển giao diện nhanh chóng trực tiếp trong mã JSX mà không cần viết các tệp CSS riêng biệt, đảm bảo tính nhất quán tuyệt đối về khoảng cách (spacing), kích thước chữ (typography) và màu sắc.
- **Ưu điểm:** Dễ dàng xây dựng giao diện thích ứng đa nền tảng (Responsive) thông qua các tiền tố `sm:`, `md:`, `lg:`; kích thước file CSS cuối cùng siêu nhẹ nhờ tính năng Purge CSS tự động loại bỏ class không dùng.
- **Phương án thay thế:** *Bootstrap 5* (giao diện lỗi thời, khó tùy biến sâu), *Material UI / Ant Design* (quá nặng, ghi đè style thương hiệu UTT phức tạp).

#### 5. Axios & React Router v6
- **Dùng để làm gì:** Axios phụ trách gọi RESTful API đến máy chủ FastAPI; React Router quản lý việc chuyển đổi giữa Trang chủ sinh viên và Trang quản trị văn bản.
- **Ưu điểm của Axios:** Tự động chuyển đổi dữ liệu JSON; hỗ trợ Request/Response Interceptors mạnh mẽ để đính kèm `session_id`, `request_id` và bắt mã lỗi tập trung (HTTP 401, 429, 500).

---

### 2.1.2. Tầng Máy chủ và Nghiệp vụ (Backend Technologies)

#### 1. Python 3.10+
- **Dùng để làm gì:** Ngôn ngữ lập trình máy chủBackend và lõi trí tuệ nhân tạo RAG.
- **Tại sao chọn:** Python là ngôn ngữ "thống trị" tuyệt đối trong lĩnh vực Trí tuệ Nhân tạo, Xử lý ngôn ngữ tự nhiên (NLP) và Khoa học dữ liệu. Toàn bộ các thư viện RAG hàng đầu (PyTorch, FAISS, Sentence-Transformers, PyMuPDF) đều có thư viện gốc hoặc binding tối ưu bằng Python.
- **Ưu điểm:** Cú pháp trong sáng, năng suất lập trình cao; tính năng Type Hinting mạnh mẽ từ bản 3.10+; hệ sinh thái thư viện phong phú nhất thế giới.
- **Hạn chế:** Tốc độ thực thi CPU đơn luồng chậm hơn Go/C++, tuy nhiên các tác vụ nặng về vector và ma trận đều được tính toán bằng C++/CUDA phía dưới.
- **Phương án thay thế:** *Node.js / TypeScript* (mạnh về web nhưng hệ sinh thái thư viện AI/Vector search nội bộ rất nghèo nàn), *Java/Spring Boot* (quá cồng kềnh, khó tích hợp mô hình nhúng cục bộ).

#### 2. FastAPI Framework
- **Dùng để làm gì:** Khung ứng dụng web máy chủ phát triển RESTful APIs.
- **Tại sao chọn:** FastAPI là một trong những framework Python nhanh nhất hiện nay, xây dựng trên chuẩn Starlette và Pydantic, hỗ trợ Asynchronous (`async`/`await`) nguyên bản.
- **Ưu điểm:**
  - Tự động sinh tài liệu API tương tác chuẩn hóa qua **Swagger UI (`/docs`)** và **ReDoc (`/redoc`)**, giúp Frontend (Thành viên 4) có thể xem và thử nghiệm API ngay lập tức.
  - Tự động xác thực dữ liệu đầu vào và chuyển đổi kiểu dữ liệu thông qua Pydantic schemas.
  - Hệ thống Dependency Injection (DI) thông minh, giúp quản lý kết nối CSDL và các dịch vụ AI gọn gàng.
- **Phương án thay thế:** *Flask* (quá đơn sơ, thiếu async và tự động tạo docs), *Django* (quá cồng kềnh, thiên về monolithic MVC truyền thống).

#### 3. Pydantic v2 & SQLAlchemy 2.0 (Asyncpg)
- **Dùng để làm gì:** Pydantic quản lý các Data Transfer Objects (DTOs), xác thực và chuẩn hóa dữ liệu Request/Response; SQLAlchemy 2.0 đóng vai trò Object-Relational Mapping (ORM) thao tác với CSDL PostgreSQL bất đồng bộ qua driver `asyncpg`.
- **Ưu điểm:** Pydantic v2 được viết lại bằng Rust cho tốc độ xác thực nhanh gấp 5 - 20 lần; SQLAlchemy 2.0 hỗ trợ cú pháp `select()` hiện đại và an toàn tuyệt đối trước các lỗi SQL Injection.

---

### 2.1.3. Tầng Trí tuệ Nhân tạo và Tìm kiếm (AI & RAG Technologies)

#### 1. multilingual-e5-small (Mô hình Embedding)
- **Dùng để làm gì:** Chuyển đổi các đoạn văn bản quy chế và câu hỏi của sinh viên thành vector số học 384 chiều biểu diễn ngữ nghĩa.
- **Tại sao chọn:** Mô hình thuộc dòng E5 của Microsoft, đứng trong nhóm đầu bảng xếp hạng MTEB đa ngôn ngữ, đặc biệt xuất sắc với tiếng Việt trong phân khúc mô hình nhỏ gọn.
- **Ưu điểm:** Kích thước nhẹ (chỉ khoảng 470MB dung lượng, 117M tham số), có thể chạy mượt mà trên CPU máy tính cá nhân của sinh viên với độ trễ nhúng $\le 20\text{ ms/chunk}$; vector 384 chiều tiết kiệm 75% bộ nhớ so với các mô hình 1536 chiều của OpenAI (`text-embedding-3-small`).
- **Quy tắc đặc thù:** Bắt buộc tuân thủ tiền tố: `"passage: "` cho tài liệu và `"query: "` cho câu hỏi truy vấn.
- **Phương án thay thế:** *OpenAI text-embedding-ada-002 / text-embedding-3-small* (chất lượng tốt nhưng mất phí theo token, phụ thuộc mạng Internet, vi phạm tính tự chủ dữ liệu), *BKAI PhoBERT* (tốt cho phân loại nhưng không tối ưu trực tiếp cho bài toán similarity search dạng sentence/passage).

#### 2. FAISS (Facebook AI Similarity Search)
- **Dùng để làm gì:** Thư viện lập chỉ mục và tìm kiếm vector tương đồng mật độ cao cho kho tri thức.
- **Tại sao chọn:** Thư viện mã nguồn mở tiêu chuẩn vàng được phát triển bởi Meta AI, viết bằng C++ tối ưu tập lệnh SIMD (AVX2), cho tốc độ tìm kiếm hàng chục nghìn vector trong dưới 5 mili-giây.
- **Cấu hình lựa chọn:** Sử dụng `IndexFlatIP` (Exact Inner Product Search) trên các vector đã được chuẩn hóa L2 (tương đương Cosine Similarity tuyệt đối, không có sai số do xấp xỉ).
- **Phương án thay thế:** *pgvector* (tiện lợi vì nằm trong Postgres, nhưng khi dữ liệu lớn thì tốc độ và khả năng tùy biến các giải thuật tìm kiếm kém hơn FAISS chuyên dụng; dự án giữ FAISS ở tầng AI Service và lưu ánh xạ ID vào Postgres), *ChromaDB / Milvus / Qdrant* (nặng nề, tốn tài nguyên container phụ trợ không cần thiết cho quy mô 20–50 tài liệu).

#### 3. BM25 (Best Matching 25)
- **Dùng để làm gì:** Thuật toán tìm kiếm từ khóa chính xác, đóng vai trò một trong hai nhánh của tìm kiếm lai (Hybrid Search).
- **Tại sao chọn:** Ngôn ngữ văn bản hành chính của UTT chứa rất nhiều thuật ngữ chuyên biệt, số hiệu quyết định (ví dụ: `1234/QĐ-ĐHCNGTVT`), mã học phần, tên điều khoản. Tìm kiếm vector ngữ nghĩa đôi khi bị "mờ" (semantic drift) trước các con số này. BM25 giải quyết triệt để vấn đề này bằng cách khớp chính xác thuật ngữ.
- **Phương án thay thế:** *Elasticsearch* (quá nặng, đòi hỏi tối thiểu 2 - 4GB RAM cho JVM, không phù hợp cho máy tính sinh viên).

#### 4. Reciprocal Rank Fusion (RRF) & Cross-Encoder Reranker
- **Dùng để làm gì:** 
  - RRF hợp nhất danh sách ứng viên từ nhánh BM25 và FAISS mà không phụ thuộc vào biên độ điểm số khác biệt giữa hai thuật toán.
  - Cross-Encoder (mô hình reranker đa ngôn ngữ chuyên dụng) nhận cặp `(Câu hỏi, Chunk)` để chấm điểm độ tương quan trực tiếp, đưa các đoạn có tính giải thích tốt nhất lên vị trí Top 3.
- **Ưu điểm:** Nâng chỉ số Recall@5 từ 75% lên trên 85% và cải thiện MRR vượt bậc so với việc chỉ sử dụng một nhánh tìm kiếm đơn lẻ.

#### 5. LLM API (OpenAI GPT-4o-mini hoặc Google Gemini 1.5 Flash)
- **Dùng để làm gì:** Tiếp nhận ngữ cảnh văn bản đã tinh lọc và câu hỏi của sinh viên, sinh câu trả lời tiếng Việt mạch lạc, dễ hiểu, tuân thủ nghiêm ngặt dữ kiện và trích xuất danh sách `citation_ids`.
- **Tại sao chọn API thương mại:** 
  - Chất lượng tiếng Việt vượt trội, khả năng tuân thủ định dạng JSON Output tuyệt đối.
  - Chi phí cực kỳ rẻ: GPT-4o-mini (~ $0.15 / 1 triệu input tokens, $0.60 / 1 triệu output tokens) hoặc Gemini 1.5 Flash (có gói miễn phí thử nghiệm hào phóng). Tổng ngân sách cho toàn bộ 14 tuần kiểm thử chỉ dưới 15 - 20 USD.
  - Không đòi hỏi máy chủ phải có GPU chuyên dụng đắt tiền (NVIDIA A100/H100).
- **Phương án thay thế:** *Self-hosted LLM (Llama 3, PhoGPT)*: Đòi hỏi máy chủ tối thiểu 16GB VRAM, tốc độ sinh chậm trên CPU, chất lượng tuân thủ JSON tiếng Việt kém hơn.

---

### 2.1.4. Tầng Dữ liệu và Lưu trữ (Database & Storage)

#### 1. PostgreSQL 15+
- **Dùng để làm gì:** Cơ sở dữ liệu quan hệ chính của toàn bộ hệ thống.
- **Tại sao chọn:** Hệ quản trị CSDL quan hệ mã nguồn mở mạnh mẽ, đáng tin cậy nhất hiện nay, hỗ trợ kiểu dữ liệu JSONB linh hoạt, toàn vẹn dữ liệu ACID và bảo mật cao.
- **Dữ liệu lưu trữ:** Toàn bộ bảng người dùng, phiên bản tài liệu, siêu dữ liệu pháp lý, nội dung text của chunks, lịch sử phiên chat, tin nhắn, trích dẫn, audit log và kết quả đánh giá benchmark.

#### 2. Local File System Vault
- **Dùng để làm gì:** Lưu trữ an toàn các tệp PDF và DOCX gốc được tải lên.
- **Cấu hình:** Thư mục cô lập `/app/storage/vault/` có phân quyền chặt chẽ, không cho phép thực thi kịch bản (No-execution flag).

---

### 2.1.5. Công cụ Hỗ trợ Phát triển, Kiểm thử và Vận hành

| Công nghệ | Mục đích sử dụng trong dự án | Lý do lựa chọn |
|---|---|---|
| **Git & GitHub** | Quản lý phiên bản mã nguồn, tài liệu, phân nhánh tính năng (Feature Branching) và Review chéo giữa 4 thành viên. | Tiêu chuẩn bắt buộc của ngành công nghệ phần mềm; hỗ trợ Issue Tracker và Project Board miễn phí. |
| **Docker & Docker Compose** | Đóng gói môi trường Backend, CSDL PostgreSQL thành các container đồng nhất, đảm bảo chạy đúng trên mọi máy của 4 thành viên. | Loại bỏ hoàn toàn lỗi "chạy được trên máy tôi nhưng lỗi trên máy bạn" (It works on my machine issue). |
| **PyMuPDF (`fitz`)** | Thư viện phân tích cú pháp tệp PDF tiếng Việt. | Tốc độ trích xuất nhanh gấp 5 - 10 lần so với `pypdf`, giữ chính xác tọa độ số trang vật lý của văn bản. |
| **python-docx** | Phân tích cú pháp tệp văn bản Microsoft Word (.docx). | Đọc chuẩn xác cây mục lục tiêu đề (Heading hierarchy) và các bảng biểu quy chế. |
| **Pytest & Pytest-asyncio** | Khung kiểm thử tự động cho mã nguồn Python Backend. | Hỗ trợ kiểm thử bất đồng bộ, hệ thống fixture mạnh mẽ, báo cáo độ bao phủ mã (Coverage report). |
| **Loguru** | Thư viện ghi nhật ký kỹ thuật (Logging) cho Python. | Cấu hình đơn giản, tự động xoay vòng file log (Log rotation), định dạng JSON có màu trực quan, hỗ trợ gắn Request ID. |

---

## 2.2. Bảng STACK CÔNG NGHỆ CHỐT CHÍNH THỨC (Final Technology Stack Table)

Sau khi cân nhắc toàn diện các yếu tố: Khả năng của nhóm 4 sinh viên, thời gian 14 tuần, ngân sách tài chính hạn chế (< 50 USD), và tính khả thi trên môi trường máy tính cá nhân, nhóm dự án **chính thức chốt bộ Stack công nghệ** như sau:

| Phân hệ / Tầng | Công nghệ lựa chọn | Phiên bản khuyến nghị | Mục đích sử dụng chính | Người chịu trách nhiệm |
|---|---|---|---|:---:|
| **Frontend Framework** | **React** | 18.3+ | Xây dựng giao diện ứng dụng SPA và Chatbot Widget | Thành viên 4 |
| **Frontend Language** | **TypeScript** | 5.4+ | Đảm bảo Type-safe cho toàn bộ UI components và DTOs | Thành viên 4 |
| **Frontend Build Tool** | **Vite** | 5.2+ | Máy chủ phát triển HMR siêu nhanh và đóng gói bundle | Thành viên 4 |
| **Frontend Styling** | **Tailwind CSS** | 3.4+ | Định kiểu giao diện nhận diện UTT, Responsive layout | Thành viên 4 |
| **Frontend Routing** | **React Router DOM** | 6.22+ | Quản lý điều hướng Trang chủ sinh viên & Admin Portal | Thành viên 4 |
| **Backend Language** | **Python** | 3.10 hoặc 3.11 | Ngôn ngữ nền tảng cho Backend API và xử lý AI | Thành viên 2 |
| **Backend Framework** | **FastAPI** | 0.110+ | Xây dựng RESTful APIs bất đồng bộ hiệu năng cao | Thành viên 2 |
| **Data Validation** | **Pydantic** | 2.6+ | Xác thực và chuẩn hóa cấu trúc dữ liệu Request/Response | Thành viên 2 |
| **ORM / DB Driver** | **SQLAlchemy + asyncpg**| 2.0+ / 0.29+ | Thao tác CSDL PostgreSQL bất đồng bộ chống SQLi | Thành viên 2 |
| **Relational Database**| **PostgreSQL** | 15+ hoặc 16+ | CSDL chính lưu trữ metadata, chunks, sessions, logs | Thành viên 2 |
| **Document Parsers** | **PyMuPDF + python-docx**| 1.24+ / 1.1+ | Trích xuất văn bản PDF giữ số trang và DOCX giữ heading | Thành viên 1 & 2 |
| **Embedding Model** | **multilingual-e5-small**| HuggingFace | Mô hình nhúng 384 chiều tiếng Việt (Chạy CPU/Torch) | Thành viên 3 |
| **Vector Index** | **FAISS (`faiss-cpu`)** | 1.8+ | Chỉ mục vector tương đồng cosine tốc độ mili-giây | Thành viên 3 |
| **Keyword Search** | **rank-bm25** | 0.2.2+ | Tìm kiếm từ khóa chính xác kết hợp tách từ tiếng Việt | Thành viên 3 |
| **Reranker Model** | **Cross-Encoder (BGE/Multilingual)**| HuggingFace | Tái xếp hạng danh sách ứng viên trước khi gọi LLM | Thành viên 3 |
| **Generation LLM** | **OpenAI GPT-4o-mini**<br>*(hoặc Gemini 1.5 Flash)* | API v1 | Sinh câu trả lời có cấu trúc JSON, trích xuất citation | Thành viên 3 |
| **Containerization** | **Docker & Docker Compose**| 24+ / v2 | Đóng gói môi trường Backend và Database đồng bộ | Thành viên 2 |
| **Testing Tools** | **Pytest / Vitest** | Mới nhất | Kiểm thử tự động Backend API và Frontend Components | Thành viên 4 |
