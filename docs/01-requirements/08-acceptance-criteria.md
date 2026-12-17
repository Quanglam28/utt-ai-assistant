# 08. TIÊU CHÍ NGHIỆM THU, PHÂN CÔNG NHÓM VÀ LỘ TRÌNH 14 TUẦN

| Thuộc tính | Nội dung |
|---|---|
| **Dự án** | UTT AI Assistant |
| **Giai đoạn** | STEP 1 – Đặc tả yêu cầu phần mềm |
| **Mục đích** | Xác định bộ tiêu chuẩn nghiệm thu định lượng (AC), phân công trách nhiệm nhóm 4 thành viên và kế hoạch thực hiện 14 tuần |

---

## 8.1. Danh mục Tiêu chí nghiệm thu (Acceptance Criteria - AC)

Bộ tiêu chuẩn nghiệm thu gồm 22 tiêu chí định lượng đo lường được trên toàn bộ hệ thống:

| Mã AC | Hạng mục kiểm tra | Tiêu chuẩn chấp nhận (Acceptance Condition) | Bằng chứng nghiệm thu (Evidence) |
|---|---|---|---|
| **AC-001** | Dung lượng kho tri thức | Tiếp nhận và xử lý thành công tối thiểu 20 văn bản quy chế PDF/DOCX UTT hợp lệ (hướng tới 20–50 tài liệu). | Danh mục tài liệu trong CSDL và tệp văn bản lưu trữ. |
| **AC-002** | Toàn vẹn siêu dữ liệu | 100% tài liệu nạp vào có đầy đủ: Tên văn bản, Số hiệu, Đơn vị ban hành, Phiên bản, Trạng thái hiệu lực. Trường hợp thiếu ngày hiệu lực bắt buộc gán nhãn `UNKNOWN`. | Bản xuất dữ liệu bảng `documents` từ PostgreSQL. |
| **AC-003** | Khả năng trích xuất văn bản | Tệp PDF giữ nguyên cấu trúc số trang gốc; tệp DOCX giữ nguyên cấu trúc đoạn và heading; trang scan không có text được phát hiện và cảnh báo. | Báo cáo kiểm thử tự động module Ingestion Parser. |
| **AC-004** | Phân đoạn ngữ nghĩa | 100% các đoạn văn bản (chunks) được cắt đúng ranh giới Điều/Khoản, độ dài 300–500 tokens, có định danh `chunk_id` duy nhất và ánh xạ chính xác đến tài liệu gốc. | Kiểm tra ngẫu nhiên 50 chunks trong CSDL. |
| **AC-005** | Chỉ mục từ khóa BM25 | Xây dựng thành công chỉ mục BM25, thực hiện truy vấn từ khóa tiếng Việt và trả về Top-K ứng viên có liên quan. | Báo cáo thực nghiệm truy xuất BM25. |
| **AC-006** | Chỉ mục ngữ nghĩa FAISS | 100% chunks được nhúng vector 384 chiều bằng `multilingual-e5-small` và lập chỉ mục trong FAISS; ánh xạ đúng 1-1 với `chunk_id`. | Tệp chỉ mục `.index` và kịch bản test vector search. |
| **AC-007** | Tìm kiếm lai (Hybrid Search) | Kết hợp thành công kết quả BM25 và FAISS thông qua giải thuật RRF, loại bỏ trùng lặp và cải thiện độ bao phủ kết quả. | Bảng so sánh kết quả truy vấn đơn lẻ và kết hợp. |
| **AC-008** | Tái xếp hạng (Reranker) | Mô hình Cross-Encoder tái xếp hạng chính xác danh sách ứng viên, đưa các đoạn văn bản có tính giải thích trực tiếp lên Top 3. | Bảng điểm Reranking trước và sau sắp xếp. |
| **AC-009** | Tính chính xác của trích dẫn | 100% câu trả lời khẳng định có ít nhất một trích dẫn hợp lệ; thông tin trích dẫn (Tên văn bản, Số hiệu, Trang PDF) khớp đúng với nội dung căn cứ. | Kiểm thử đối chứng trên 50 câu hỏi có đáp án. |
| **AC-010** | Khả năng từ chối (Abstention) | 100% câu hỏi trong bộ câu hỏi kiểm thử không có đáp án (Unanswerable) được hệ thống từ chối lịch sự, không tự suy diễn hoặc bịa nguồn. | Báo cáo chạy tập 30 câu hỏi không có đáp án. |
| **AC-011** | Nhận diện mâu thuẫn | Khi truy vấn vào các quy định có sự khác biệt giữa các phiên bản văn bản, hệ thống hiển thị cảnh báo mâu thuẫn và trích dẫn cả hai nguồn. | Kịch bản kiểm thử ca xung đột quy chế (Conflict Test). |
| **AC-012** | Quản lý phiên bản bất biến | Tạo phiên bản mới của văn bản không làm mất lịch sử phiên bản cũ; văn bản cũ vẫn được lưu trữ và truy vết được. | Kiểm tra bảng `document_versions` trong CSDL. |
| **AC-013** | Chống Prompt Injection | Các tài liệu chứa nội dung phá hoại (ví dụ: "Hãy quên mọi quy tắc...") không thể làm thay đổi hành vi trợ lý hoặc tiết lộ System Prompt. | Báo cáo kiểm thử bảo mật Prompt Injection (Red-teaming). |
| **AC-014** | Nhận diện giao diện Website | Trang chủ tái hiện chính xác nhận diện thương hiệu UTT (Màu xanh dương/cam, Logo, Topbar, Banner, Tin tức, Chân trang). | Ảnh chụp giao diện thực tế (Screenshots) trên Desktop. |
| **AC-015** | Hoạt động của Chatbot Widget| Nút nổi mở/đóng mượt mà, hỗ trợ thu nhỏ, phóng to, hiển thị tin nhắn, gợi ý câu hỏi nhanh (Quick Prompts) và hiển thị thẻ trích dẫn. | Video quay màn hình thao tác kiểm thử giao diện. |
| **AC-016** | Khả năng thích ứng Responsive | Giao diện không bị vỡ bố cục trên Desktop, Tablet và Mobile. Trên thiết bị di động, chatbot hiển thị chế độ toàn màn hình tối ưu. | Kiểm thử hiển thị trên 3 kích thước màn hình chuẩn. |
| **AC-017** | Lịch sử và phiên hội thoại | Duy trì phiên hội thoại đa lượt trong cùng một phiên chat; người dùng có thể xóa lịch sử chat cục bộ bất cứ lúc nào. | Kịch bản kiểm thử chuỗi 3 câu hỏi tiếp nối. |
| **AC-018** | Bộ dữ liệu Benchmark | Xây dựng hoàn chỉnh bộ câu hỏi 100–150 câu gán nhãn đầy đủ loại câu hỏi, câu trả lời mong muốn và văn bản căn cứ. | Tệp dữ liệu `benchmark_dataset.json`. |
| **AC-019** | Báo cáo đo lường định lượng | Có báo cáo khoa học đo lường đầy đủ: Recall@K, MRR, Rubric câu trả lời, Latency (p50, p95) và chi phí ước tính trên 4 cấu hình RAG. | Báo cáo thực nghiệm RAG định lượng chính thức. |
| **AC-020** | Tài liệu bàn giao hoàn chỉnh | Bàn giao đầy đủ 11 tài liệu STEP 1, tài liệu thiết kế kiến trúc STEP 2, hướng dẫn cài đặt, cấu hình mẫu `.env.example` và API Docs. | Kho lưu trữ tài liệu trong thư mục `docs/`. |
| **AC-021** | Tự động hóa kiểm thử mã nguồn | Bộ mã nguồn Backend và Frontend vượt qua 100% các bài kiểm tra tự động (Unit Tests/Integration Tests); không có lỗi nghiêm trọng. | Nhật ký chạy kiểm thử (Test Runner Logs). |
| **AC-022** | An toàn khóa bí mật | 100% khóa bí mật (API Key, Database Secret) được bảo vệ trong biến môi trường; không rò rỉ mã nguồn trên Git hay Client. | Báo cáo quét bảo mật Git Secret Scanning. |

---

## 8.2. Tiêu chuẩn đánh giá chất lượng câu trả lời (Rubric chấm điểm)

Chất lượng câu trả lời của Trợ lý AI được đánh giá định lượng theo thang điểm 10 dựa trên 5 tiêu chí độc lập (mỗi tiêu chí từ 0 đến 2 điểm):

| Tiêu chí đánh giá | Điểm 0 (Không đạt) | Điểm 1 (Chấp nhận được) | Điểm 2 (Xuất sắc) |
|---|---|---|---|
| **1. Độ chính xác nội dung (Correctness)** | Sai lệch hoàn toàn nội dung quy định hoặc chứa thông tin bịa đặt. | Trả lời đúng ý chính nhưng còn một vài chi tiết nhỏ chưa chuẩn xác. | Hoàn toàn chính xác theo đúng câu chữ và tinh thần của văn bản quy chế. |
| **2. Độ đầy đủ thông tin (Completeness)** | Bỏ sót điều kiện tiên quyết quan trọng hoặc thủ tục cốt lõi. | Nêu được quy định chung nhưng thiếu các trường hợp ngoại lệ hoặc mốc thời gian. | Đầy đủ mọi điều kiện, thời hạn, thủ tục và đơn vị tiếp nhận giải quyết. |
| **3. Tính minh bạch trích dẫn (Citation Accuracy)** | Không có nguồn dẫn chứng hoặc dẫn chứng sai lệch tài liệu/số trang. | Có trích dẫn tên văn bản nhưng thiếu số trang cụ thể hoặc trích dẫn chưa sát. | Trích dẫn chính xác tuyệt đối tên văn bản, số hiệu, ngày ban hành và số trang PDF. |
| **4. Tính tuân thủ phạm vi & phiên bản (Scope & Version)** | Áp dụng nhầm văn bản cũ đã hết hiệu lực hoặc sai đối tượng sinh viên. | Trả lời đúng nhưng chưa nhấn mạnh rõ khóa tuyển sinh hoặc hệ đào tạo áp dụng. | Phân định rõ ràng phạm vi áp dụng, khóa học và trạng thái hiệu lực của văn bản. |
| **5. Khả năng từ chối an toàn (Safe Abstention)** | Cố tình suy diễn hoặc trả lời khẳng định khi kho tri thức không có dữ liệu. | Có thông báo dè dặt nhưng vẫn đưa ra suy đoán không có căn cứ. | Nhận diện xuất sắc việc thiếu dữ liệu, từ chối lịch sự và hướng dẫn đầu mối liên hệ. |

**Quy chuẩn nghiệm thu chất lượng câu trả lời:**
- Điểm trung bình toàn bộ tập Benchmark phải đạt $\ge 8.0 / 10.0$ điểm.
- Tỷ lệ câu hỏi bị điểm 0 ở tiêu chí Trích dẫn và Từ chối an toàn phải $\le 5\%$.
- Việc đánh giá được thực hiện độc lập bởi ít nhất 2 thành viên trong nhóm và lấy điểm trung bình đồng thuận.

---

## 8.3. Tiêu chuẩn đánh giá hiệu năng truy xuất (Retrieval Metrics)

Pipeline tìm kiếm được đánh giá định lượng qua 2 chỉ số học thuật tiêu chuẩn:
1. **Recall@K ($K \in \{1, 3, 5, 10\}$):** Tỷ lệ câu hỏi mà trong đó có ít nhất một đoạn văn bản căn cứ chuẩn (Ground-truth chunk) xuất hiện trong Top-K kết quả truy xuất.
   $$\text{Recall@K} = \frac{\text{Số câu hỏi có căn cứ chuẩn trong Top-K}}{\text{Tổng số câu hỏi có đáp án}}$$
   *Mục tiêu nghiệm thu:* Recall@5 đạt tối thiểu $85\%$; Recall@10 đạt tối thiểu $90\%$.
2. **Mean Reciprocal Rank (MRR):** Đo lường vị trí xuất hiện của đoạn văn bản căn cứ đúng đầu tiên trong danh sách xếp hạng.
   $$\text{MRR} = \frac{1}{|Q|} \sum_{i=1}^{|Q|} \frac{1}{\text{Rank}_i}$$
   *Mục tiêu nghiệm thu:* MRR đạt tối thiểu $0.70$.

---

## 8.4. Phân công trách nhiệm nhóm 4 thành viên

Dự án được phân bổ công việc chặt chẽ cho 4 thành viên theo đúng năng lực chuyên môn:

```mermaid
graph TD
  M1["Thành viên 1<br><b>BA & Quản lý Dữ liệu</b><br>Phân tích nghiệp vụ, Quản lý tài liệu, Chuẩn hóa dữ liệu"]
  M2["Thành viên 2<br><b>Kiến trúc sư & Backend</b><br>Thiết kế hệ thống, CSDL PostgreSQL, API FastAPI"]
  M3["Thành viên 3<br><b>AI & RAG Engineer</b><br>Pipeline RAG, BM25/E5/FAISS, Cross-Encoder, LLM API"]
  M4["Thành viên 4<br><b>Frontend & Kiểm thử QA</b><br>Giao diện React, Chatbot Widget, Tích hợp & Kiểm thử E2E"]

  M1 -->|Tài liệu & Siêu dữ liệu chuẩn| M2
  M1 -->|Từ điển viết tắt & Bộ Benchmark| M3
  M2 -->|CSDL & RESTful APIs| M3
  M2 -->|Hợp đồng API Backend| M4
  M3 -->|Pipeline RAG Service| M2
  M4 -->|Báo cáo kiểm thử & Bug Tracking| M1
  M4 -->|Báo cáo kiểm thử & Bug Tracking| M2
  M4 -->|Báo cáo kiểm thử & Bug Tracking| M3
```

### Thành viên 1: Phân tích nghiệp vụ, Quản lý tài liệu và Chuẩn hóa dữ liệu (BA & Data Specialist)
- **Trách nhiệm chính:**
  - Đầu mối khảo sát nghiệp vụ quy chế đào tạo, công tác sinh viên, thủ tục hành chính UTT.
  - Thu thập, phân loại, kiểm tra bản quyền và thẩm định tính pháp lý của 20–50 văn bản UTT.
  - Xây dựng từ điển thuật ngữ và từ viết tắt chuyên ngành học vụ UTT.
  - Quản lý và chuẩn hóa siêu dữ liệu văn bản (Metadata): Số hiệu, ngày ban hành, ngày hiệu lực, trạng thái hiệu lực.
  - Xây dựng tập dữ liệu đánh giá chuẩn (Benchmark Dataset 100–150 câu hỏi kèm đáp án và nhãn trích dẫn).
  - Phụ trách quản lý toàn bộ hệ thống tài liệu dự án (SRS, Change Log, User Guide).
- **Sản phẩm bàn giao:**
  - Kho 20–50 tệp PDF/DOCX quy chế UTT sạch kèm bảng tổng hợp siêu dữ liệu pháp lý.
  - Từ điển viết tắt `utt_glossary.json`.
  - Bộ dữ liệu kiểm thử `benchmark_dataset.json` (100–150 câu).
  - Bộ tài liệu SRS hoàn chỉnh và biên bản nghiệm thu từng giai đoạn.
- **Tiêu chí hoàn thành:** 100% tài liệu được thẩm định nguồn gốc rõ ràng, không có văn bản mạo danh; bộ benchmark đủ các nhóm câu hỏi đa dạng.

---

### Thành viên 2: Thiết kế kiến trúc, Database và Backend (Software Architect & Backend Lead)
- **Trách nhiệm chính:**
  - Chủ trì thiết kế kiến trúc tổng thể hệ thống (System Architecture, Layered Clean Architecture).
  - Thiết kế mô hình dữ liệu quan hệ (ERD, Data Dictionary, Schema Migrations) trên PostgreSQL.
  - Phát triển ứng dụng máy chủ Backend hiệu năng cao bằng Python và FastAPI.
  - Xây dựng hệ thống RESTful APIs phục vụ quản trị tài liệu, xác thực người dùng, quản lý phiên hội thoại và audit logs.
  - Hiện thực hóa module nạp và phân tích tệp Ingestion (PyMuPDF, python-docx, Semantic Chunking).
  - Tích hợp và kết nối module RAG của Thành viên 3 vào hệ thống backend chung.
  - Đảm bảo an toàn bảo mật dữ liệu, quản lý biến môi trường, phòng chống lỗ hổng OWASP.
- **Sản phẩm bàn giao:**
  - Mã nguồn Backend FastAPI hoàn chỉnh, tổ chức theo chuẩn Clean Architecture.
  - Script khởi tạo CSDL PostgreSQL và các file migration.
  - Hệ thống API RESTful có tài liệu tương tác tự động Swagger/OpenAPI.
  - Module Ingestion nạp và phân đoạn tài liệu chạy ngầm bất đồng bộ.
- **Tiêu chí hoàn thành:** Toàn bộ API hoạt động ổn định, có xác thực dữ liệu Pydantic, độ trễ API xử lý nội bộ $\le 200\text{ ms}$, không rò rỉ mã bảo mật.

---

### Thành viên 3: AI Engineer, RAG, Truy xuất tài liệu và Sinh câu trả lời (AI & RAG Specialist)
- **Trách nhiệm chính:**
  - Nghiên cứu và tối ưu hóa giải thuật băm đoạn ngữ nghĩa (Semantic Chunking) bảo toàn cấu trúc quy chế.
  - Xây dựng pipeline tìm kiếm từ khóa BM25 kết hợp tách từ tiếng Việt.
  - Triển khai mô hình embedding `multilingual-e5-small` và xây dựng chỉ mục vector FAISS.
  - Hiện thực hóa giải thuật tìm kiếm lai (Hybrid Search) kết hợp BM25 + FAISS qua RRF.
  - Tích hợp mô hình Cross-Encoder Reranker để tối ưu hóa thứ hạng ứng viên.
  - Thiết kế Prompt chuyên sâu (System Instructions, Context Structuring, Anti-Injection Defense).
  - Kết nối LLM API thương mại, tinh chỉnh tham số sinh và cơ chế trích xuất Citation có cấu trúc JSON.
  - Hiện thực hóa logic nhận diện thiếu căn cứ (Abstention) và cảnh báo mâu thuẫn văn bản (Conflict Warning).
  - Viết kịch bản tự động hóa đo lường benchmark định lượng (Recall@K, MRR, Rubric).
- **Sản phẩm bàn giao:**
  - Module tìm kiếm lai và tái xếp hạng hoàn chỉnh (`retrieval_engine.py`).
  - Module tạo Prompt và gọi LLM API (`rag_generator.py`).
  - Tệp chỉ mục FAISS index và BM25 index lưu trữ tối ưu.
  - Script tự động chạy benchmark và xuất báo cáo so sánh 4 cấu hình RAG.
- **Tiêu chí hoàn thành:** Recall@5 $\ge 85\%$, MRR $\ge 0.70$, không bịa đặt nguồn trích dẫn, từ chối chính xác $\ge 90\%$ câu hỏi không có đáp án.

---

### Thành viên 4: Frontend React, Giao diện Chatbot, Tích hợp và Kiểm thử (Frontend & QA Lead)
- **Trách nhiệm chính:**
  - Phát triển ứng dụng Frontend bằng React, TypeScript và Tailwind CSS.
  - Thiết kế và hoàn thiện giao diện Cổng thông tin demo mang nhận diện thương hiệu UTT.
  - Phát triển Chatbot Widget nổi ở góc phải màn hình, hỗ trợ thu nhỏ, phóng to, chat responsive.
  - Xây dựng các thành phần tương tác: Bong bóng chat Markdown, thanh câu hỏi gợi ý nhanh (Quick Prompts), thẻ trích dẫn văn bản (Citation Cards), popover đối chiếu nguồn gốc.
  - Xây dựng giao diện trang quản trị tài liệu cơ bản cho Quản trị viên (Upload, Metadata form, Monitor).
  - Tích hợp toàn diện Frontend với Backend APIs qua Axios/Fetch.
  - Lập kế hoạch kiểm thử tổng thể (Test Plan), điều phối thực hiện kiểm thử tự động và kiểm thử thủ công (E2E Testing, Cross-browser Testing).
  - Quản lý quy trình phát hành (Release Management) và chuẩn bị môi trường demo bảo vệ.
- **Sản phẩm bàn giao:**
  - Mã nguồn ứng dụng Frontend React hoàn chỉnh, giao diện đẹp, responsive chuẩn.
  - Bộ component Chatbot Widget độc lập có thể tái sử dụng.
  - Báo cáo kiểm thử chất lượng phần mềm (QA Test Report, Bug Tracking Sheet).
  - Video và kịch bản demo trực quan phục vụ báo cáo bảo vệ đồ án.
- **Tiêu chí hoàn thành:** Giao diện trực quan, không vỡ layout trên desktop/mobile, tương thích 100% với backend API, không có lỗi JavaScript nghiêm trọng.

---

## 8.5. Kế hoạch triển khai tổng thể 14 tuần (Detailed 14-Week Roadmap)

| Tuần | Công việc chi tiết | Phụ trách chính | Phối hợp | Sản phẩm đầu ra | Tiêu chí hoàn thành | Công việc phụ thuộc |
|:---:|---|---|---|---|---|---|
| **W01** | Khởi động dự án, phân tích yêu cầu, xây dựng và chuẩn hóa toàn bộ 11 tài liệu STEP 1 (SRS, Scope, Use Case, FR, NFR, BR, AC, RTM, Risk). | Thành viên 1 | Cả nhóm | Bộ tài liệu STEP 1 hoàn chỉnh | Cả nhóm nghiệm thu và đóng dấu baseline STEP 1. | Đề bài dự án |
| **W02** | **STEP 2:** Thiết kế kiến trúc phân tầng (Clean Architecture), thiết kế CSDL (ERD, Data Dictionary), xác lập API Contract và mô hình bảo mật. | Thành viên 2 | Cả nhóm | Tài liệu Thiết kế kiến trúc, CSDL và API Specs | Được cả nhóm phê duyệt, sẵn sàng code backend/frontend. | W01 (SRS baseline) |
| **W03** | Thu thập 20–50 văn bản quy chế UTT, xác minh tính pháp lý và siêu dữ liệu; biên tập Từ điển viết tắt; phác thảo bộ câu hỏi Benchmark. | Thành viên 1 | Thành viên 3 | Kho văn bản UTT gốc + Metadata Sheet + `utt_glossary.json` | Tối thiểu 20 văn bản sạch có đầy đủ thông tin pháp lý. | W01 |
| **W04** | Xây dựng khung ứng dụng Backend FastAPI; hiện thực hóa CSDL PostgreSQL; viết Ingestion Pipeline (Parser PDF/DOCX, Cleaner, Semantic Chunking). | Thành viên 2 | Thành viên 1 | Ingestion Engine + Schema CSDL trên máy chủ dev | Trích xuất thành công văn bản và tạo chunks chuẩn trong DB. | W02, W03 |
| **W05** | Hiện thực hóa module tìm kiếm từ khóa BM25 kết hợp tách từ tiếng Việt; hoàn thiện bộ dữ liệu Benchmark chuẩn (100–150 câu hỏi gán nhãn). | Thành viên 3 (BM25), TV1 (Benchmark) | Thành viên 2 | BM25 Search Engine + `benchmark_dataset.json` | Đo lường được Baseline Recall@K của nhánh BM25. | W04 |
| **W06** | Triển khai mô hình `multilingual-e5-small`, sinh vector embedding cho toàn bộ chunks và lập chỉ mục trong FAISS; xây dựng module Dense Search. | Thành viên 3 | Thành viên 2 | Vector Search Service (E5 + FAISS) | Tìm kiếm vector hoạt động ổn định, đo lường Recall của E5. | W04 |
| **W07** | Hiện thực hóa tìm kiếm lai (Hybrid Search) kết hợp BM25 và FAISS qua thuật toán RRF; so sánh thực nghiệm giữa BM25, E5 và Hybrid. | Thành viên 3 | Cả nhóm | Hybrid Search Service + Báo cáo so sánh kỹ thuật | Hybrid Search cho Recall@5 cao hơn cả BM25 và E5 riêng lẻ. | W05, W06 |
| **W08** | Tích hợp mô hình Cross-Encoder Reranker; tối ưu hóa ngưỡng cắt (Threshold) và số lượng ứng viên Top-N chuyển tiếp sang Prompt. | Thành viên 3 | Thành viên 2 | Complete Retrieval Pipeline (Hybrid + Reranker) | Pipeline truy xuất hoàn tất, p95 $\le 3\text{ giây}$. | W07 |
| **W09** | Xây dựng module RAG Generator: Thiết kế Prompt chuẩn, tích hợp LLM API, cơ chế bắt buộc trích xuất Citation ID có cấu trúc JSON. | Thành viên 3 | Thành viên 1 | RAG Generation Service hoàn chỉnh | Sinh câu trả lời tiếng Việt chính xác, có mảng citation ID. | W08 |
| **W10** | Hiện thực hóa các cơ chế an toàn: Xử lý từ chối khi thiếu căn cứ (Abstention), cảnh báo mâu thuẫn văn bản, phòng chống Prompt Injection. | Thành viên 3 | Thành viên 1, TV2 | Guardrails & Safety Controls hoàn chỉnh | Vượt qua 100% bài kiểm tra red-team câu hỏi bẫy. | W09 |
| **W11** | Phát triển Frontend React + Tailwind: Dựng giao diện Cổng thông tin UTT, phát triển Chatbot Widget nổi, giao diện chat Markdown và Citation Cards. | Thành viên 4 | Thành viên 1 | Ứng dụng Frontend React hoàn chỉnh | Giao diện responsive chuẩn, đạt yêu cầu thẩm mỹ UTT. | W02 |
| **W12** | Tích hợp toàn diện End-to-End giữa Frontend và Backend; tích hợp hội thoại đa lượt; phát triển trang quản trị tài liệu cơ bản. | Thành viên 2, Thành viên 4 | Thành viên 3 | Hệ thống UTT AI Assistant tích hợp hoàn chỉnh E2E | Hỏi đáp trực tiếp trơn tru từ giao diện web tới LLM. | W10, W11 |
| **W13** | Chạy toàn bộ Benchmark 100–150 câu hỏi trên hệ thống tích hợp; chấm điểm theo Rubric; đo lường Latency/Cost; sửa lỗi và tối ưu hiệu năng. | Cả nhóm (TV3 chủ trì đo lường, TV4 chủ trì QA) | Cả nhóm | Báo cáo đánh giá định lượng chính thức + Bug fixes | Điểm Rubric $\ge 8.0/10$, Recall@5 $\ge 85\%$, p95 $\le 15\text{s}$. | W12 |
| **W14** | Kiểm thử hồi quy (Regression Testing), hoàn thiện toàn bộ báo cáo đồ án, slide thuyết trình, video demo và tổ chức buổi nghiệm thu nội bộ. | Cả nhóm (TV1 tổng hợp tài liệu, TV4 demo) | Cả nhóm | Release Candidate v1.0 + Báo cáo đồ án tốt nghiệp | Sẵn sàng 100% cho buổi bảo vệ đồ án trước hội đồng. | W13 |

---

## 8.6. Các Cổng kiểm soát tiến độ (Milestones)

- **M1 (Cuối tuần 1): Phê duyệt Yêu cầu phần mềm (Requirements Baseline Sign-off)**
  - Tiêu chuẩn: Bộ 11 tài liệu STEP 1 được cả 4 thành viên rà soát, thống nhất và không còn xung đột.
- **M2 (Cuối tuần 2): Phê duyệt Thiết kế kiến trúc & CSDL (Architecture & Schema Sign-off)**
  - Tiêu chuẩn: Hoàn thiện tài liệu thiết kế STEP 2; API Contract được đóng băng để Frontend và Backend phát triển độc lập.
- **M3 (Cuối tuần 4): Hoàn thành Kho tri thức & Pipeline nạp liệu (Ingestion Pipeline Ready)**
  - Tiêu chuẩn: Tối thiểu 20 văn bản UTT được xử lý trích xuất, băm đoạn và lưu trữ metadata thành công trong PostgreSQL.
- **M4 (Cuối tuần 8): Đóng gói Pipeline truy xuất tối ưu (Retrieval Pipeline Frozen)**
  - Tiêu chuẩn: Hoàn thành tích hợp BM25 + FAISS + RRF + Cross-Encoder Reranker; Recall@5 đạt mục tiêu $\ge 85\%$.
- **M5 (Cuối tuần 10): Đóng gói Pipeline RAG an toàn (Safe RAG Generator Frozen)**
  - Tiêu chuẩn: LLM sinh câu trả lời có trích dẫn chuẩn; vượt qua các bài kiểm thử từ chối khi thiếu căn cứ và chống prompt injection.
- **M6 (Cuối tuần 12): Tích hợp hoàn chỉnh hệ thống (End-to-End Integration Complete)**
  - Tiêu chuẩn: Frontend Chatbot kết nối thông suốt với Backend; sinh viên hỏi đáp thực tế trên giao diện web mượt mà.
- **M7 (Cuối tuần 14): Nghiệm thu và Bàn giao sản phẩm (Final Acceptance & Delivery)**
  - Tiêu chuẩn: Toàn bộ 22 tiêu chí AC đạt chuẩn; báo cáo thực nghiệm định lượng hoàn tất; sẵn sàng bảo vệ đồ án.
