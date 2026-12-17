# 04. Actor và Use Case Specification

## 4.1. Actor

| Actor ID | Actor | Mô tả | Quyền chính |
|---|---|---|---|
| ACT-01 | Khách truy cập/Sinh viên | Người tra cứu thông tin | Đặt câu hỏi, xem câu trả lời và nguồn |
| ACT-02 | Giảng viên/Cán bộ | Người dùng tra cứu trong phạm vi tài liệu | Đặt câu hỏi, xem nguồn |
| ACT-03 | Quản trị viên nội dung | Người quản lý kho tài liệu | Nạp, sửa metadata, quản lý phiên bản, kích hoạt lập chỉ mục |
| ACT-04 | Quản trị hệ thống | Người vận hành ứng dụng | Cấu hình, phân quyền, xem log/trạng thái |
| ACT-05 | Người đánh giá | Thành viên chạy đánh giá | Quản lý bộ câu hỏi, chạy benchmark, xem báo cáo |
| ACT-06 | Dịch vụ LLM API | Hệ thống ngoài | Nhận prompt/context và trả nội dung sinh |
| ACT-07 | Dịch vụ embedding/model | Thành phần mô hình | Tạo embedding và điểm rerank |

## 4.2. Danh sách Use Case

| UC ID | Tên Use Case | Actor chính | Mức |
|---|---|---|---|
| UC-001 | Truy cập trang chủ và mở chatbot | ACT-01, ACT-02 | Must |
| UC-002 | Gửi câu hỏi tiếng Việt | ACT-01, ACT-02 | Must |
| UC-003 | Chuẩn hóa câu hỏi và viết tắt | Hệ thống | Should |
| UC-004 | Truy xuất đoạn theo từ khóa | Hệ thống | Must |
| UC-005 | Truy xuất đoạn theo ngữ nghĩa | Hệ thống | Must |
| UC-006 | Hợp nhất kết quả Hybrid Search | Hệ thống | Should |
| UC-007 | Xếp hạng lại bằng Cross-Encoder | Hệ thống | Should |
| UC-008 | Sinh câu trả lời có dẫn nguồn | ACT-06, hệ thống | Must |
| UC-009 | Xử lý câu hỏi thiếu căn cứ | Hệ thống | Must |
| UC-010 | Cảnh báo nguồn mâu thuẫn/chưa xác minh | Hệ thống | Must |
| UC-011 | Xem chi tiết nguồn trích dẫn | ACT-01, ACT-02 | Must |
| UC-012 | Tiếp tục hội thoại nhiều lượt | ACT-01, ACT-02 | Should |
| UC-013 | Nạp tài liệu mới | ACT-03 | Must |
| UC-014 | Cập nhật metadata và phiên bản | ACT-03 | Must |
| UC-015 | Xử lý và lập chỉ mục tài liệu | ACT-03, hệ thống | Must |
| UC-016 | Theo dõi trạng thái tài liệu | ACT-03, ACT-04 | Should |
| UC-017 | Quản lý người dùng/quyền truy cập | ACT-04 | Could/Should |
| UC-018 | Quản lý bộ câu hỏi đánh giá | ACT-05 | Must |
| UC-019 | Chạy đánh giá retrieval và answer | ACT-05 | Must |
| UC-020 | Xem/xuất báo cáo đánh giá | ACT-05 | Must |

## 4.3. Đặc tả Use Case chi tiết

### UC-001 – Truy cập trang chủ và mở chatbot
- **Mục tiêu:** Người dùng vào website và mở cửa sổ trợ lý.
- **Actor:** ACT-01, ACT-02.
- **Tiền điều kiện:** Website khả dụng.
- **Luồng chính:**
  1. Người dùng truy cập website.
  2. Hệ thống hiển thị trang chủ theo nhận diện UTT.
  3. Hệ thống hiển thị launcher và lời chào chatbot.
  4. Người dùng nhấn launcher.
  5. Hệ thống mở cửa sổ hội thoại.
- **Ngoại lệ:** Nếu script/API chat chưa khả dụng, giao diện hiển thị thông báo dịch vụ tạm thời không khả dụng.
- **Hậu điều kiện:** Cửa sổ chat sẵn sàng nhận câu hỏi.
- **Liên quan:** UI-001…UI-006.

### UC-002 – Gửi câu hỏi tiếng Việt
- **Mục tiêu:** Gửi câu hỏi về quy định/dịch vụ sinh viên.
- **Actor:** ACT-01, ACT-02.
- **Tiền điều kiện:** Chatbot mở; câu hỏi không rỗng.
- **Luồng chính:**
  1. Người dùng nhập câu hỏi.
  2. Hệ thống kiểm tra đầu vào và giới hạn độ dài.
  3. Hệ thống tạo request ID và ghi nhận phiên.
  4. Hệ thống chuyển câu hỏi tới pipeline RAG.
  5. UI hiển thị trạng thái đang xử lý.
- **Ngoại lệ:** Câu hỏi rỗng/quá dài bị yêu cầu chỉnh sửa; lỗi mạng hiển thị nút thử lại.
- **Hậu điều kiện:** Câu hỏi được tiếp nhận hoặc trả lỗi có kiểm soát.

### UC-003 – Chuẩn hóa câu hỏi và viết tắt
- **Mục tiêu:** Chuẩn hóa cách viết, nhận diện từ viết tắt đã xác minh.
- **Actor:** Hệ thống.
- **Tiền điều kiện:** Có câu hỏi hợp lệ.
- **Luồng chính:** Chuẩn hóa khoảng trắng/dấu câu; tra từ điển viết tắt; giữ câu gốc; tạo phiên bản chuẩn hóa.
- **Ngoại lệ:** Viết tắt không rõ nghĩa thì không tự mở rộng; hỏi lại người dùng nếu ảnh hưởng kết quả.
- **Hậu điều kiện:** Có câu gốc và câu chuẩn hóa để truy xuất.
- **Quy tắc:** BR-006.

### UC-004 – Truy xuất theo từ khóa
- **Mục tiêu:** Tìm đoạn chứa từ/cụm từ quan trọng.
- **Actor:** Hệ thống.
- **Tiền điều kiện:** Chỉ mục BM25 sẵn sàng.
- **Luồng chính:** Phân tích câu hỏi; truy vấn BM25; trả top-K đoạn cùng metadata/score.
- **Ngoại lệ:** Chỉ mục chưa có hoặc lỗi thì ghi log và dùng phương án fallback nếu được cấu hình.
- **Hậu điều kiện:** Danh sách ứng viên keyword được tạo.

### UC-005 – Truy xuất theo ngữ nghĩa
- **Mục tiêu:** Tìm đoạn tương đồng về ý nghĩa.
- **Actor:** Hệ thống, ACT-07.
- **Tiền điều kiện:** Embedding model và FAISS index sẵn sàng.
- **Luồng chính:** Tạo embedding câu hỏi theo đúng prefix của model; tìm vector gần nhất; ánh xạ về chunk và metadata.
- **Ngoại lệ:** Index/model lỗi thì ghi nhận và fallback theo chính sách.
- **Hậu điều kiện:** Danh sách ứng viên semantic được tạo.

### UC-006 – Hybrid Search
- **Mục tiêu:** Kết hợp keyword và semantic retrieval.
- **Actor:** Hệ thống.
- **Tiền điều kiện:** UC-004 và UC-005 có kết quả.
- **Luồng chính:** Chuẩn hóa điểm hoặc dùng Reciprocal Rank Fusion; hợp nhất theo chunk ID; loại trùng; giữ nguồn gốc điểm.
- **Ngoại lệ:** Một nhánh lỗi thì trả kết quả nhánh còn lại và ghi nhận suy giảm.
- **Hậu điều kiện:** Danh sách ứng viên kết hợp được tạo.

### UC-007 – Reranking
- **Mục tiêu:** Xếp hạng lại ứng viên phù hợp nhất với câu hỏi.
- **Actor:** Hệ thống, ACT-07.
- **Tiền điều kiện:** Có danh sách ứng viên Hybrid.
- **Luồng chính:** Ghép query với từng chunk; Cross-Encoder tính điểm; sắp xếp giảm dần; chọn top-N làm context.
- **Ngoại lệ:** Reranker lỗi thì dùng thứ tự Hybrid và ghi log.
- **Hậu điều kiện:** Context được xếp hạng lại.

### UC-008 – Sinh câu trả lời có nguồn
- **Mục tiêu:** Sinh câu trả lời dựa trên context.
- **Actor:** ACT-06, hệ thống.
- **Tiền điều kiện:** Có context đạt ngưỡng và metadata nguồn hợp lệ.
- **Luồng chính:** Xây prompt có chỉ dẫn chống prompt injection từ tài liệu; gửi query/context tới LLM API; kiểm tra citation IDs; trả câu trả lời và nguồn.
- **Ngoại lệ:** LLM timeout/quota lỗi thì thông báo; không tự bịa câu trả lời.
- **Hậu điều kiện:** Câu trả lời và danh sách citation được lưu/trả.
- **Quy tắc:** BR-001, BR-002, BR-003, BR-008.

### UC-009 – Câu hỏi không có căn cứ
- **Mục tiêu:** Không tạo câu trả lời không được tài liệu hỗ trợ.
- **Actor:** Hệ thống.
- **Tiền điều kiện:** Truy xuất không đạt ngưỡng hoặc không có đoạn hỗ trợ.
- **Luồng chính:** Phân loại thiếu căn cứ; trả lời rằng kho hiện tại chưa có đủ thông tin; gợi ý người dùng liên hệ đơn vị phù hợp nếu có dữ liệu đã xác minh.
- **Ngoại lệ:** Nếu câu hỏi mơ hồ, yêu cầu làm rõ.
- **Hậu điều kiện:** Không có khẳng định chính sách không căn cứ.

### UC-010 – Cảnh báo mâu thuẫn/chưa xác minh
- **Mục tiêu:** Làm rõ khi các tài liệu khác nhau hoặc metadata hiệu lực chưa được xác minh.
- **Actor:** Hệ thống.
- **Tiền điều kiện:** Có nhiều nguồn liên quan hoặc validity_status=unknown/conflicting.
- **Luồng chính:** So sánh nội dung/metadata; hiển thị nguồn và điểm khác biệt; nêu rõ chưa đủ căn cứ chọn văn bản áp dụng.
- **Ngoại lệ:** Nếu có văn bản thay thế/sửa đổi được xác minh, hiển thị quan hệ đó nhưng vẫn dẫn nguồn.
- **Hậu điều kiện:** Người dùng nhận cảnh báo thay vì kết luận sai.

### UC-011 – Xem nguồn trích dẫn
- **Mục tiêu:** Kiểm tra căn cứ câu trả lời.
- **Actor:** ACT-01, ACT-02.
- **Tiền điều kiện:** Câu trả lời có citation.
- **Luồng chính:** Người dùng chọn nguồn; UI hiển thị tên file, phiên bản, ngày, trang/định vị và đoạn hỗ trợ.
- **Ngoại lệ:** File không còn khả dụng thì hiển thị metadata và thông báo.
- **Hậu điều kiện:** Người dùng có thể đối chiếu nguồn.

### UC-012 – Hội thoại nhiều lượt
- **Mục tiêu:** Tiếp tục trao đổi dựa trên ngữ cảnh trước.
- **Actor:** ACT-01, ACT-02.
- **Tiền điều kiện:** Có conversation ID.
- **Luồng chính:** Người dùng hỏi tiếp; hệ thống xác định tham chiếu ngữ cảnh; truy xuất lại căn cứ cho câu hỏi mới; không chỉ dựa vào câu trả lời cũ.
- **Ngoại lệ:** Nếu đại từ/tham chiếu mơ hồ, hỏi làm rõ.
- **Hậu điều kiện:** Lượt mới có nguồn riêng và không kế thừa kết luận thiếu căn cứ.

### UC-013 – Nạp tài liệu
- **Mục tiêu:** Thêm tài liệu được phép vào kho.
- **Actor:** ACT-03.
- **Tiền điều kiện:** Người dùng có quyền; file hợp lệ.
- **Luồng chính:** Chọn file; khai báo metadata; xác nhận quyền/nguồn; tải lên; hệ thống tạo hồ sơ tài liệu.
- **Ngoại lệ:** Trùng checksum hoặc thiếu metadata bắt buộc thì cảnh báo.
- **Hậu điều kiện:** Tài liệu ở trạng thái chờ xử lý.

### UC-014 – Cập nhật metadata/phiên bản
- **Mục tiêu:** Quản lý các bản tài liệu.
- **Actor:** ACT-03.
- **Tiền điều kiện:** Tài liệu tồn tại.
- **Luồng chính:** Tạo version mới; nhập ngày/số văn bản/quan hệ thay thế; lưu lịch sử; không ghi đè bản cũ.
- **Ngoại lệ:** Metadata mâu thuẫn/thiếu thì đánh dấu chưa xác minh.
- **Hậu điều kiện:** Có lịch sử phiên bản và trạng thái rõ ràng.

### UC-015 – Xử lý và lập chỉ mục
- **Mục tiêu:** Tạo chunk và chỉ mục cho tài liệu.
- **Actor:** ACT-03, hệ thống.
- **Tiền điều kiện:** Tài liệu đã được tiếp nhận.
- **Luồng chính:** Trích xuất; làm sạch; chia đoạn; gắn metadata; tạo BM25 index; tạo embedding; cập nhật FAISS; kiểm tra số lượng chunk.
- **Ngoại lệ:** File scan/không trích xuất được thì báo lỗi hoặc yêu cầu OCR/nhập lại; không đánh dấu thành công giả.
- **Hậu điều kiện:** Tài liệu có trạng thái index success hoặc failed kèm lý do.

### UC-016 – Theo dõi trạng thái tài liệu
- **Mục tiêu:** Xem tiến độ xử lý.
- **Actor:** ACT-03, ACT-04.
- **Luồng chính:** Mở danh sách; xem trạng thái, thời điểm, lỗi; yêu cầu xử lý lại khi phù hợp.
- **Hậu điều kiện:** Người quản trị biết tài liệu đã sẵn sàng truy xuất hay chưa.

### UC-017 – Quản lý người dùng và quyền
- **Mục tiêu:** Giới hạn chức năng quản trị.
- **Actor:** ACT-04.
- **Luồng chính:** Tạo/cập nhật vai trò; gán quyền; ghi log thay đổi.
- **Ngoại lệ:** Từ chối thao tác không đủ quyền.
- **Ghi chú:** Có thể triển khai mức tối thiểu cho đồ án; không giả định tích hợp SSO UTT.

### UC-018 – Quản lý bộ câu hỏi đánh giá
- **Mục tiêu:** Quản lý bộ benchmark.
- **Actor:** ACT-05.
- **Luồng chính:** Nhập câu hỏi, expected answer, expected source/chunk, loại câu hỏi, mức độ; kiểm tra dữ liệu.
- **Hậu điều kiện:** Bộ câu hỏi có version và trạng thái.

### UC-019 – Chạy đánh giá
- **Mục tiêu:** Đo retrieval và answer quality.
- **Actor:** ACT-05.
- **Luồng chính:** Chọn cấu hình; chạy benchmark; tính Recall@K/MRR; chấm rubric; ghi latency/cost; lưu kết quả.
- **Ngoại lệ:** Câu hỏi thiếu nhãn chuẩn được loại khỏi metric tương ứng và ghi rõ.
- **Hậu điều kiện:** Có kết quả tái lập theo cấu hình/model/index version.

### UC-020 – Xem/xuất báo cáo
- **Mục tiêu:** So sánh các cấu hình.
- **Actor:** ACT-05.
- **Luồng chính:** Chọn lần chạy; xem bảng/biểu đồ; xuất CSV/Markdown.
- **Hậu điều kiện:** Có báo cáo phục vụ đánh giá và bảo vệ.

## 4.4. Ma trận Actor – Use Case

| Use Case | Sinh viên | Cán bộ | Admin nội dung | Admin hệ thống | Evaluator |
|---|---:|---:|---:|---:|---:|
| UC-001–002 | ✓ | ✓ | ✓ | ✓ | ✓ |
| UC-011–012 | ✓ | ✓ | ✓ | ✓ | ✓ |
| UC-013–016 | – | – | ✓ | ✓ | – |
| UC-017 | – | – | – | ✓ | – |
| UC-018–020 | – | – | – | – | ✓ |

## 4.5. Sơ đồ Use Case dạng văn bản

```mermaid
flowchart LR
  S[Sinh viên / Khách truy cập] --> U1((Mở chatbot))
  S --> U2((Đặt câu hỏi))
  S --> U3((Xem câu trả lời và nguồn))
  S --> U4((Tiếp tục hội thoại))
  A[Quản trị nội dung] --> U5((Nạp tài liệu))
  A --> U6((Quản lý phiên bản))
  A --> U7((Theo dõi lập chỉ mục))
  E[Người đánh giá] --> U8((Quản lý bộ câu hỏi))
  E --> U9((Chạy đánh giá))
  E --> U10((Xem báo cáo))
  U2 --> RAG[Pipeline RAG]
  RAG --> U3
```
