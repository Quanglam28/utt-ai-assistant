# 04. ĐẶC TẢ TÁC NHÂN VÀ USE CASE (ACTOR & USE CASE SPECIFICATION)

| Thuộc tính | Nội dung |
|---|---|
| **Dự án** | UTT AI Assistant |
| **Giai đoạn** | STEP 1 – Đặc tả yêu cầu phần mềm |
| **Mục đích** | Xác định danh sách Actor, các Use Case, mối quan hệ và kịch bản chi tiết |

---

## 4.1. Danh sách Tác nhân (Actors)

Hệ thống UTT AI Assistant phân định rõ ràng giữa các tác nhân người dùng (Human Actors) và các tác nhân hệ thống bên ngoài (System Actors):

| Mã Actor | Tên tác nhân | Loại | Vai trò và Quyền hạn chính |
|---|---|---|---|
| **ACT-01** | Sinh viên / Khách vãng lai | Người dùng | Truy cập cổng thông tin UTT demo, mở chatbot widget, gửi câu hỏi tiếng Việt, nhận câu trả lời có trích dẫn nguồn, đối chiếu trích dẫn văn bản gốc, phản hồi đánh giá câu trả lời. |
| **ACT-02** | Cán bộ / Giảng viên UTT | Người dùng | Tra cứu quy định đào tạo, quy chế công tác sinh viên, hướng dẫn biểu mẫu phục vụ công tác cố vấn học tập và giảng dạy. |
| **ACT-03** | Quản trị viên nội dung (Content Admin) | Quản trị | Tải lên tài liệu PDF/DOCX, khai báo và biên tập siêu dữ liệu văn bản, xác minh trạng thái hiệu lực, kích hoạt pipeline xử lý và lập chỉ mục. |
| **ACT-04** | Quản trị viên hệ thống (System Admin) | Quản trị | Cấu hình tham số hệ thống RAG (ngưỡng tương đồng, top-K, prompt version), quản lý tài khoản nội bộ, theo dõi nhật ký audit log và tình trạng tài nguyên. |
| **ACT-05** | Người đánh giá (Evaluator) | Quản trị/Nghiên cứu | Quản lý bộ dữ liệu câu hỏi kiểm thử (Benchmark), kích hoạt đo lường tự động (Recall@K, MRR, Rubric), theo dõi và xuất báo cáo khoa học. |
| **ACT-06** | Dịch vụ LLM API bên ngoài | Hệ thống ngoài | Tiếp nhận prompt kèm ngữ cảnh (Context) đã chuẩn hóa, sinh văn bản phản hồi tiếng Việt theo định dạng có cấu trúc JSON. |
| **ACT-07** | Mô hình AI nhúng & Tái xếp hạng | Thành phần AI | Sinh vector embedding cho câu hỏi/đoạn văn bản (`multilingual-e5-small`) và chấm điểm tương đồng trực tiếp (`Cross-Encoder Reranker`). |

---

## 4.2. Danh sách Use Case tổng thể

Hệ thống bao gồm 20 Use Case chuẩn hóa, phân thành 4 phân hệ chính:

| Mã UC | Tên Use Case | Phân hệ | Actor chính | Mức ưu tiên | FR liên quan |
|---|---|---|---|---|---|
| **UC-001** | Truy cập trang chủ và mở Chatbot Widget | Tương tác & Hỏi đáp | ACT-01, ACT-02 | Must | FR-011 |
| **UC-002** | Gửi câu hỏi tiếng Việt | Tương tác & Hỏi đáp | ACT-01, ACT-02 | Must | FR-011, FR-024 |
| **UC-003** | Tiền xử lý câu hỏi & Chuẩn hóa từ viết tắt | Tìm kiếm & RAG | Hệ thống, ACT-07 | Should | FR-005, FR-011 |
| **UC-004** | Truy xuất đoạn văn bản theo từ khóa (BM25) | Tìm kiếm & RAG | Hệ thống | Must | FR-006 |
| **UC-005** | Truy xuất đoạn văn bản theo ngữ nghĩa (Dense Vector) | Tìm kiếm & RAG | Hệ thống, ACT-07 | Must | FR-007, FR-008 |
| **UC-006** | Hợp nhất kết quả tìm kiếm lai (Hybrid Search) | Tìm kiếm & RAG | Hệ thống | Should | FR-009 |
| **UC-007** | Tái xếp hạng ứng viên (Cross-Encoder Reranking) | Tìm kiếm & RAG | Hệ thống, ACT-07 | Should | FR-010 |
| **UC-008** | Sinh câu trả lời RAG có dẫn nguồn minh bạch | Tìm kiếm & RAG | Hệ thống, ACT-06 | Must | FR-012, FR-013 |
| **UC-009** | Xử lý từ chối khi thiếu căn cứ (Abstention) | Chống ảo giác | Hệ thống | Must | FR-015 |
| **UC-010** | Phát hiện và cảnh báo thông tin mâu thuẫn | Chống ảo giác | Hệ thống | Must | FR-016 |
| **UC-011** | Xem chi tiết và đối chiếu nguồn trích dẫn | Tương tác & Hỏi đáp | ACT-01, ACT-02 | Must | FR-013, FR-014 |
| **UC-012** | Duy trì hội thoại đa lượt trong phiên | Tương tác & Hỏi đáp | ACT-01, ACT-02 | Should | FR-019, FR-020 |
| **UC-013** | Tải lên tài liệu và khai báo siêu dữ liệu | Quản lý tri thức | ACT-03 | Must | FR-001, FR-002 |
| **UC-014** | Quản lý phiên bản và trạng thái hiệu lực văn bản | Quản lý tri thức | ACT-03 | Must | FR-001, FR-017 |
| **UC-015** | Kích hoạt xử lý văn bản và lập chỉ mục (Index) | Quản lý tri thức | ACT-03, Hệ thống | Must | FR-003, FR-004, FR-006, FR-007, FR-018 |
| **UC-016** | Giám sát tiến trình xử lý tài liệu (Pipeline Status)| Quản lý tri thức | ACT-03, ACT-04 | Should | FR-021 |
| **UC-017** | Quản lý cấu hình hệ thống và xem Audit Log | Quản trị hệ thống | ACT-04 | Must | FR-024 |
| **UC-018** | Quản lý bộ câu hỏi kiểm thử (Benchmark Dataset) | Đánh giá & Báo cáo | ACT-05 | Must | FR-023 |
| **UC-019** | Chạy đánh giá đo lường tự động | Đánh giá & Báo cáo | ACT-05, Hệ thống | Must | FR-023 |
| **UC-020** | Xem và xuất báo cáo kết quả đánh giá | Đánh giá & Báo cáo | ACT-05 | Must | FR-023 |

---

## 4.3. Đặc tả Use Case chi tiết

### UC-001: Truy cập trang chủ và mở Chatbot Widget
- **Mục tiêu:** Cho phép người dùng truy cập cổng thông tin UTT demo và mở giao diện hội thoại thông minh.
- **Actor:** ACT-01 (Sinh viên/Khách), ACT-02 (Cán bộ).
- **Tiền điều kiện:** Trình duyệt kết nối mạng Internet, dịch vụ web frontend hoạt động bình thường.
- **Kích hoạt (Trigger):** Người dùng bấm vào nút Launcher Chatbot ở góc dưới bên phải màn hình.
- **Luồng chính (Main Flow):**
  1. Người dùng truy cập URL hệ thống.
  2. Giao diện trang chủ UTT hiển thị đầy đủ banner, tin tức, thông báo và nút Floating Chatbot Widget kèm bong bóng chào mừng.
  3. Người dùng nhấp vào nút Chatbot Widget.
  4. Hệ thống mở cửa sổ chat kích thước tiêu chuẩn, hiển thị lời chào mở đầu và danh sách câu hỏi gợi ý nhanh (Quick Prompts).
  5. Hệ thống khởi tạo một phiên hội thoại mới (`session_id`).
- **Luồng ngoại lệ (Alternative / Exception Flow):**
  - *Backend hoặc mạng tạm thời mất kết nối:* Cửa sổ chat hiển thị biểu tượng cảnh báo vàng: "Dịch vụ trợ lý học vụ đang khởi động hoặc tạm thời gián đoạn. Vui lòng thử lại sau giây lát."
- **Hậu điều kiện:** Cửa sổ chat sẵn sàng tiếp nhận câu hỏi của người dùng.

### UC-002: Gửi câu hỏi tiếng Việt
- **Mục tiêu:** Tiếp nhận câu hỏi tra cứu thông tin học vụ từ người dùng và kích hoạt quy trình xử lý.
- **Actor:** ACT-01, ACT-02.
- **Tiền điều kiện:** Chatbot Widget đang mở; ô nhập liệu không để trống.
- **Luồng chính:**
  1. Người dùng nhập câu hỏi vào ô chat (hoặc nhấp chọn một Quick Prompt) và nhấn phím Enter (hoặc nút Gửi).
  2. Giao diện hiển thị tin nhắn của người dùng căn phải trong khung chat.
  3. Giao diện hiển thị trạng thái AI đang phân tích (Hiệu ứng Loading/Typing Indicator).
  4. Hệ thống gán mã `request_id`, ghi nhận phiên và chuyển tiếp câu truy vấn đến Backend FastAPI thông qua REST API.
- **Luồng ngoại lệ:**
  - *Câu hỏi rỗng hoặc chỉ chứa khoảng trắng:* Nút gửi bị vô hiệu hóa; nếu nhấn Enter, hệ thống rung nhẹ ô nhập liệu và hiển thị tooltip nhắc nhở.
  - *Câu hỏi vượt quá độ dài cho phép (> 500 ký tự):* Hệ thống thông báo yêu cầu người dùng rút gọn câu hỏi để đảm bảo chất lượng tìm kiếm.
- **Hậu điều kiện:** Câu hỏi hợp lệ được chuyển vào pipeline RAG để tìm kiếm và trả lời.

### UC-008: Sinh câu trả lời RAG có dẫn nguồn minh bạch
- **Mục tiêu:** Tạo sinh câu trả lời tiếng Việt chính xác dựa trên tập ngữ cảnh đã lọc, đính kèm trích dẫn văn bản cụ thể.
- **Actor:** Hệ thống, ACT-06 (LLM API).
- **Tiền điều kiện:** Đã có danh sách các đoạn văn bản (Top Chunks) từ bước tìm kiếm và tái xếp hạng đạt ngưỡng tin cậy.
- **Luồng chính:**
  1. Hệ thống lắp ráp Prompt theo cấu trúc chuẩn: System Instruction chống injection + Ngữ cảnh văn bản (được đánh dấu mã `chunk_id`, tên văn bản, trang) + Lịch sử gần nhất + Câu hỏi hiện tại.
  2. Hệ thống gọi LLM API với tham số nhiệt độ thấp (`temperature = 0.1`) và yêu cầu trả về cấu trúc JSON xác định.
  3. LLM API xử lý và trả về câu trả lời hoàn chỉnh kèm mảng danh sách các `citation_id` đã sử dụng.
  4. Hệ thống kiểm định tính toàn vẹn của Citation (xác thực các citation ID trả về phải thực sự nằm trong Context gửi đi).
  5. Hệ thống lưu câu trả lời vào CSDL và trả về Frontend hiển thị: Nội dung trả lời định dạng Markdown và các thẻ trích dẫn nguồn (Citation Cards).
- **Luồng ngoại lệ:**
  - *LLM API bị quá tải hoặc lỗi mạng (HTTP 429/500/Timeout):* Hệ thống thử lại (retry) tối đa 2 lần. Nếu vẫn lỗi, chuyển sang thông báo lỗi thân thiện: "Hệ thống đang quá tải, vui lòng gửi lại câu hỏi sau ít phút."
- **Hậu điều kiện:** Người dùng đọc được câu trả lời rõ ràng và thấy nguồn gốc kiểm chứng.

### UC-009: Xử lý từ chối khi thiếu căn cứ (Abstention)
- **Mục tiêu:** Ngăn chặn tuyệt đối hiện tượng bịa đặt thông tin khi dữ liệu trong kho tri thức không đủ căn cứ để trả lời.
- **Actor:** Hệ thống.
- **Tiền điều kiện:** Điểm số tương đồng của kết quả tìm kiếm thấp hơn ngưỡng tin cậy tối thiểu (Similarity Threshold) hoặc không có đoạn văn bản nào khớp.
- **Luồng chính:**
  1. Hệ thống xác định truy vấn không đủ điều kiện ngữ cảnh tin cậy để gửi tới LLM sinh khẳng định chính sách.
  2. Hệ thống định tuyến sang mẫu phản hồi an toàn: "Rất tiếc, trong kho văn bản quy chế hiện tại của Nhà trường mà trợ lý được cung cấp chưa có thông tin cụ thể về câu hỏi của bạn."
  3. Hệ thống gợi ý sinh viên:
     - Thử diễn đạt lại câu hỏi bằng từ khóa khác hoặc nêu rõ tên khoa/ngành học.
     - Liên hệ trực tiếp đơn vị phụ trách (Phòng Đào tạo / Phòng Công tác sinh viên / Cố vấn học tập) để được hỗ trợ chính thức.
  4. Giao diện hiển thị cảnh báo với khung màu vàng dịu, không hiển thị thẻ trích dẫn giả mạo.
- **Hậu điều kiện:** Sinh viên nhận được thông tin từ chối minh bạch, tránh hiểu lầm quy định.

### UC-010: Phát hiện và cảnh báo thông tin mâu thuẫn
- **Mục tiêu:** Minh bạch hóa thông tin khi hai văn bản trong kho tri thức có quy định khác nhau về cùng một vấn đề.
- **Actor:** Hệ thống.
- **Tiền điều kiện:** Kết quả tìm kiếm trả về các đoạn văn bản từ hai tài liệu có `validity_status = CONFLICTING` hoặc quy định khác nhau nhưng chưa có quan hệ bãi bỏ xác thực.
- **Luồng chính:**
  1. Hệ thống tổng hợp cả hai luồng thông tin vào ngữ cảnh.
  2. Prompt hướng dẫn LLM trình bày rõ sự khác biệt giữa hai văn bản:
     - Nêu rõ văn bản A (Số hiệu, Ngày ban hành) quy định thế nào.
     - Nêu rõ văn bản B (Số hiệu, Ngày ban hành) quy định thế nào.
  3. Đính kèm thông điệp cảnh báo nổi bật: "Chú ý: Hiện có sự khác biệt giữa các văn bản quy định. Đề nghị sinh viên liên hệ Phòng Đào tạo để được xác nhận văn bản áp dụng chính thức cho khóa học của mình."
  4. Cung cấp trích dẫn của cả hai văn bản.
- **Hậu điều kiện:** Sinh viên nắm được bức tranh toàn diện và rủi ro mâu thuẫn văn bản.

### UC-013: Tải lên tài liệu và khai báo siêu dữ liệu
- **Mục tiêu:** Nạp văn bản quy chế, biểu mẫu mới vào kho tri thức của hệ thống.
- **Actor:** ACT-03 (Quản trị viên nội dung).
- **Tiền điều kiện:** Quản trị viên đã đăng nhập thành công vào trang quản trị.
- **Luồng chính:**
  1. Quản trị viên chọn tệp tải lên (PDF hoặc DOCX, dung lượng ≤ 20MB).
  2. Hệ thống kiểm tra mã băm SHA-256 để đảm bảo tệp chưa từng tồn tại trong hệ thống.
  3. Quản trị viên điền biểu mẫu siêu dữ liệu (Metadata Form): Tên văn bản, Đơn vị ban hành, Số ký hiệu, Nhãn phiên bản, Ngày ban hành, Ngày hiệu lực, Trạng thái hiệu lực nghiệp vụ, Phạm vi áp dụng.
  4. Quản trị viên nhấn nút "Lưu hồ sơ tài liệu".
  5. Hệ thống lưu tệp vào thư mục lưu trữ an toàn, ghi nhận bản ghi vào CSDL PostgreSQL với trạng thái `PENDING_INGESTION`.
- **Luồng ngoại lệ:**
  - *Tệp trùng lặp mã băm Checksum:* Hệ thống hiển thị cảnh báo: "Tệp này đã tồn tại trong kho tri thức với mã tài liệu [DOC-xxx]. Bạn có muốn cập nhật phiên bản mới thay vì nạp mới?"
  - *Thiếu trường siêu dữ liệu bắt buộc:* Hệ thống bôi đỏ các ô thiếu và ngăn chặn submit.
- **Hậu điều kiện:** Hồ sơ tài liệu được tạo thành công và sẵn sàng để lập chỉ mục.

### UC-015: Kích hoạt xử lý văn bản và lập chỉ mục (Index)
- **Mục tiêu:** Chuyển đổi tệp tài liệu thô thành các chỉ mục tìm kiếm từ khóa và vector.
- **Actor:** ACT-03 (Quản trị viên nội dung), Hệ thống.
- **Tiền điều kiện:** Tài liệu đã có hồ sơ metadata và ở trạng thái sẵn sàng xử lý.
- **Luồng chính:**
  1. Quản trị viên bấm nút "Bắt đầu lập chỉ mục" cho tài liệu đã chọn.
  2. Trạng thái tài liệu chuyển sang `PROCESSING`.
  3. Pipeline Ingestion thực hiện tuần tự:
     - Trích xuất văn bản (giữ số trang PDF, heading DOCX).
     - Làm sạch văn bản và phân đoạn ngữ nghĩa (Semantic Chunking).
     - Cập nhật chỉ mục từ khóa BM25.
     - Tạo embedding qua mô hình `multilingual-e5-small` và cập nhật chỉ mục FAISS.
  4. Hệ thống kiểm tra số lượng chunk và vector tạo ra, cập nhật trạng thái tài liệu thành `READY`.
  5. Ghi log kiểm toán thao tác thành công.
- **Luồng ngoại lệ:**
  - *Tệp PDF scan thuần ảnh không có lớp text:* Pipeline phát hiện text trích xuất rỗng, cập nhật trạng thái thành `FAILED` kèm thông báo lỗi: "Tệp scan không có lớp ký tự. Vui lòng sử dụng tệp có text hoặc chạy OCR trước khi nạp."
- **Hậu điều kiện:** Tài liệu chính thức tham gia vào kho tri thức phục vụ tìm kiếm hỏi đáp.

---

## 4.4. Ma trận phân quyền Tác nhân – Use Case (Actor - UC Matrix)

| Mã Use Case | Tên Use Case | Sinh viên (ACT-01) | Cán bộ (ACT-02) | Admin nội dung (ACT-03) | Admin hệ thống (ACT-04) | Evaluator (ACT-05) |
|---|---|:---:|:---:|:---:|:---:|:---:|
| **UC-001** | Truy cập trang chủ & mở Chatbot | **X** | **X** | **X** | **X** | **X** |
| **UC-002** | Gửi câu hỏi tiếng Việt | **X** | **X** | **X** | **X** | **X** |
| **UC-008** | Nhận câu trả lời có dẫn nguồn | **X** | **X** | **X** | **X** | **X** |
| **UC-009** | Nhận thông báo từ chối khi thiếu căn cứ | **X** | **X** | **X** | **X** | **X** |
| **UC-010** | Nhận cảnh báo thông tin mâu thuẫn | **X** | **X** | **X** | **X** | **X** |
| **UC-011** | Xem chi tiết nguồn trích dẫn | **X** | **X** | **X** | **X** | **X** |
| **UC-012** | Duy trì hội thoại đa lượt | **X** | **X** | **X** | **X** | **X** |
| **UC-013** | Tải lên tài liệu & khai báo metadata | – | – | **X** | **X** | – |
| **UC-014** | Quản lý phiên bản & trạng thái hiệu lực | – | – | **X** | **X** | – |
| **UC-015** | Kích hoạt xử lý & lập chỉ mục | – | – | **X** | **X** | – |
| **UC-016** | Giám sát tiến trình xử lý tài liệu | – | – | **X** | **X** | – |
| **UC-017** | Quản lý cấu hình & xem Audit Log | – | – | – | **X** | – |
| **UC-018** | Quản lý bộ dữ liệu đánh giá | – | – | – | – | **X** |
| **UC-019** | Chạy đánh giá đo lường tự động | – | – | – | – | **X** |
| **UC-020** | Xem và xuất báo cáo đánh giá | – | – | – | – | **X** |

---

## 4.5. Sơ đồ Use Case tổng thể (Mermaid Diagram)

Dưới đây là sơ đồ Use Case thể hiện đầy đủ các tác nhân, gói chức năng và mối quan hệ giữa các Use Case:

```mermaid
flowchart TB
  %% Khai báo Actors
  subgraph ACTORS ["CÁC TÁC NHÂN (ACTORS)"]
    direction TB
    Student["Sinh viên / Khách vãng lai<br>(ACT-01 / ACT-02)"]
    ContentAdmin["Quản trị viên nội dung<br>(ACT-03)"]
    SysAdmin["Quản trị hệ thống<br>(ACT-04)"]
    Evaluator["Người đánh giá / Nghiên cứu<br>(ACT-05)"]
    LLM_API["Dịch vụ LLM API<br>(ACT-06)"]
    AI_Models["Mô hình E5 & Reranker<br>(ACT-07)"]
  end

  %% Phân hệ 1: Hỏi đáp người dùng
  subgraph SUB_CHAT ["PHÂN HỆ GIAO DIỆN & HỎI ĐÁP"]
    UC001(["UC-001: Mở Chatbot Widget"])
    UC002(["UC-002: Gửi câu hỏi tiếng Việt"])
    UC011(["UC-011: Xem chi tiết nguồn trích dẫn"])
    UC012(["UC-012: Hội thoại đa lượt"])
  end

  %% Phân hệ 2: Pipeline RAG cốt lõi
  subgraph SUB_RAG ["PHÂN HỆ TRUY XUẤT & RAG PIPELINE"]
    UC003(["UC-003: Chuẩn hóa câu hỏi & viết tắt"])
    UC004(["UC-004: Truy xuất từ khóa BM25"])
    UC005(["UC-005: Truy xuất vector E5"])
    UC006(["UC-006: Tìm kiếm lai Hybrid"])
    UC007(["UC-007: Tái xếp hạng Reranker"])
    UC008(["UC-008: Sinh câu trả lời có nguồn"])
    UC009(["UC-009: Từ chối khi thiếu căn cứ"])
    UC010(["UC-010: Cảnh báo mâu thuẫn"])
  end

  %% Phân hệ 3: Quản lý tri thức
  subgraph SUB_DOC ["PHÂN HỆ QUẢN LÝ TRI THỨC"]
    UC013(["UC-013: Nạp tài liệu & Metadata"])
    UC014(["UC-014: Quản lý phiên bản & hiệu lực"])
    UC015(["UC-015: Xử lý văn bản & Lập chỉ mục"])
    UC016(["UC-016: Theo dõi trạng thái Pipeline"])
  end

  %% Phân hệ 4: Quản trị & Đánh giá
  subgraph SUB_ADMIN ["PHÂN HỆ QUẢN TRỊ & ĐÁNH GIÁ"]
    UC017(["UC-017: Quản trị cấu hình & Audit Log"])
    UC018(["UC-018: Quản lý bộ Benchmark"])
    UC019(["UC-019: Chạy kiểm thử tự động"])
    UC020(["UC-020: Xuất báo cáo đánh giá"])
  end

  %% Liên kết Tác nhân người dùng
  Student --> UC001
  Student --> UC002
  Student --> UC011
  Student --> UC012

  ContentAdmin --> UC013
  ContentAdmin --> UC014
  ContentAdmin --> UC015
  ContentAdmin --> UC016

  SysAdmin --> UC016
  SysAdmin --> UC017

  Evaluator --> UC018
  Evaluator --> UC019
  Evaluator --> UC020

  %% Quan hệ nội tại Use Case (Include / Extend)
  UC002 -.->|"<<include>>"| UC003
  UC003 -.->|"<<include>>"| UC006
  UC006 -.->|"<<include>>"| UC004
  UC006 -.->|"<<include>>"| UC005
  UC006 -.->|"<<include>>"| UC007
  UC007 -.->|"<<include>>"| UC008
  UC008 -.->|"<<extend>>"| UC009
  UC008 -.->|"<<extend>>"| UC010
  UC008 -.->|"<<include>>"| UC011

  UC013 -.->|"<<include>>"| UC014
  UC014 -.->|"<<include>>"| UC015

  %% Tác nhân hệ thống ngoài
  UC005 --- AI_Models
  UC007 --- AI_Models
  UC008 --- LLM_API
```
