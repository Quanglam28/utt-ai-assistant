# 06. THIẾT KẾ GIAO DIỆN VÀ TRẢI NGHIỆM NGƯỜI DÙNG (UI/UX DESIGN SPECIFICATION)

| Thuộc tính | Nội dung |
|---|---|
| **Dự án** | UTT AI Assistant – Trợ lý thông minh hỗ trợ hỏi đáp quy định và dịch vụ sinh viên UTT |
| **Giai đoạn** | **STEP 2: Thiết kế Kiến trúc và Giải pháp Kỹ thuật** |
| **Phiên bản tài liệu** | 2.0 – UI/UX Design Baseline |
| **Ngôn ngữ thiết kế** | Tiếng Việt chuẩn mực, Giao diện phẳng hiện đại, Nhận diện thương hiệu UTT |
| **Mô hình tương tác tham chiếu** | Floating Chatbot Widget góc phải (tham chiếu phong cách tương tác của Phenikaa AI, không sao chép nguyên bản) |

---

## 6.1. Nguyên lý Thiết kế và Hệ thống Nhận diện Thương hiệu (Branding Guidelines)

### 6.1.1. Bảng màu Nhận diện UTT (Color Palette)
Giao diện áp dụng bảng màu quy chuẩn của Trường Đại học Công nghệ Giao thông vận tải:
- **Màu chủ đạo (Primary - Navy Blue):** `#0B3B60` – Thể hiện sự tin cậy, chính thống, sư phạm. Dùng cho Header, Thanh điều hướng, Khung Chatbot Widget, Nút hành động chính.
- **Màu điểm nhấn (Secondary/Accent - UTT Orange):** `#E87722` – Thể hiện tính năng động, sáng tạo của sinh viên. Dùng cho Nút Launcher Chatbot, Huy hiệu nổi bật, Trạng thái Active và Call-to-Action.
- **Màu nền (Background):** `#F8FAFC` (Slate 50) và `#FFFFFF` – Nền sáng, tạo độ tương phản cao, dễ đọc cho văn bản hành chính.
- **Màu cảnh báo & Trạng thái (Status Colors):**
  - *Thành công (Success):* `#10B981` (Xanh lá) – Tài liệu đã lập chỉ mục (`READY`), Trích dẫn hợp lệ.
  - *Cảnh báo mâu thuẫn / Thiếu căn cứ (Warning):* `#F59E0B` (Vàng hổ phách) – Trạng thái `INSUFFICIENT_EVIDENCE`, Cảnh báo văn bản mâu thuẫn, Trạng thái `UNKNOWN`.
  - *Lỗi (Error):* `#EF4444` (Đỏ) – Lỗi mạng, tệp hỏng (`FAILED`), Quá giới hạn truy vấn.

### 6.1.2. Kiểu chữ (Typography)
- Phông chữ tiêu chuẩn: `Inter`, `Roboto` hoặc font hệ thống `system-ui, -apple-system, sans-serif` tối ưu hiển thị tiếng Việt có dấu hoàn hảo trên mọi hệ điều hành (Windows, macOS, iOS, Android).
- Tỷ lệ tương phản chữ/nền luôn đạt tối thiểu $4.5:1$ theo chuẩn **WCAG 2.1 Cấp độ AA**.

---

## 6.2. Sơ đồ Luồng Điều hướng Giao diện (Mermaid UI Navigation Flow)

```mermaid
flowchart TD
  UserPortal["Trang chủ Cổng thông tin UTT Demo"] --> Launcher["Nút Chatbot Widget nổi (Góc dưới phải)"]
  Launcher --> ChatWindow["Cửa sổ Chatbot Thông minh"]
  
  subgraph CHAT_INTERACTIONS ["Tương tác trong Chatbot"]
    ChatWindow --> QuickPrompt["Bấm Câu hỏi Gợi ý nhanh"]
    ChatWindow --> InputQuery["Gõ câu hỏi tiếng Việt"]
    QuickPrompt --> ProcessingState["Trạng thái Đang phân tích (Typing...)"]
    InputQuery --> ProcessingState
    ProcessingState --> AnswerNormal["Hiển thị Câu trả lời + Thẻ trích dẫn"]
    ProcessingState --> AnswerAbstain["Hiển thị Từ chối an toàn (Khung cảnh báo vàng)"]
    ProcessingState --> AnswerConflict["Hiển thị Trả lời đa chiều + Cảnh báo mâu thuẫn"]
    AnswerNormal --> ClickCitation["Bấm Thẻ Trích dẫn (Citation Card)"]
    ClickCitation --> SourceModal["Popover/Modal Xem trước Trang văn bản gốc"]
    AnswerNormal --> Feedback["Đánh giá Hữu ích (Thumbs Up/Down)"]
  end

  UserPortal --> AdminLogin["Đăng nhập Quản trị viên"]
  AdminLogin --> AdminDashboard["Bảng điều khiển Quản trị (Admin Portal)"]
  
  subgraph ADMIN_MODULES ["Các phân hệ Quản trị"]
    AdminDashboard --> DocManagement["Quản lý Danh mục Văn bản & Phiên bản"]
    AdminDashboard --> IngestionUpload["Tải lên Văn bản mới (PDF/DOCX)"]
    AdminDashboard --> PipelineMonitor["Giám sát Tiến trình Lập chỉ mục ngầm"]
    AdminDashboard --> GlossaryAdmin["Quản trị Từ điển Thuật ngữ UTT"]
    AdminDashboard --> BenchmarkView["Chạy Đánh giá RAG & Xem Báo cáo"]
  end
```

---

## 6.3. Đặc tả 10 Màn hình và Thành phần Giao diện Cốt lõi

### Màn hình 1: Trang chủ Cổng thông tin Demo UTT (UTT Portal Home)
- **Bố cục:**
  - *Topbar:* Thông tin liên hệ, hotline tuyển sinh, cơ sở Hà Nội - Vĩnh Phúc - Thái Nguyên.
  - *Header:* Logo UTT chính thức bên trái, thanh tìm kiếm thông tin chung, thanh điều hướng (Trang chủ, Giới thiệu, Đào tạo, Tuyển sinh, Nghiên cứu khoa học, Sinh viên).
  - *Hero Banner:* Hình ảnh giảng đường, cơ sở vật chất UTT và khẩu hiệu chào mừng sinh viên.
  - *Khối Tin tức & Thông báo:* 2 cột phân chia rõ: "Thông báo học vụ mới nhất" và "Tin tức hoạt động sinh viên".
  - *Footer:* Địa chỉ các cơ sở, thông tin bản quyền và liên kết mạng xã hội của trường.
- **Vai trò:** Tạo dựng bối cảnh thực tế cho người dùng trải nghiệm trợ lý trong môi trường số của UTT.

---

### Màn hình 2: Giao diện Chatbot Widget Nổi (Floating Assistant)
- **Vị trí:** Cố định ở góc dưới bên phải màn hình (`bottom: 24px; right: 24px; z-index: 999`).
- **Thành phần cấu tạo:**
  1. *Launcher Icon:* Nút tròn kích thước $60 \times 60\text{ px}$ mang màu cam UTT (`#E87722`) với biểu tượng tin nhắn/robot sinh động. Có huy hiệu thông báo (Greeting Badge) tự động hiển thị: *"Chào bạn! Mình là Trợ lý UTT, bạn cần hỏi quy chế gì không?"*.
  2. *Cửa sổ Chat (Chat Window):* 
     - Trạng thái chuẩn: $420\text{ px}$ chiều rộng, $620\text{ px}$ chiều cao, bo góc $16\text{ px}$, bóng đổ 3D mềm mại.
     - Thanh tiêu đề: Logo UTT thu nhỏ, tên "UTT AI Assistant", nút Thu nhỏ (`-`), Phóng to cực đại (`⤢`), và Đóng (`✕`).
     - Thanh Quick Prompts: Các thẻ pill có thể cuộn ngang: `"Điều kiện xét học bổng?"`, `"Quy định đăng ký học lại?"`, `"Hạn nộp học phí kỳ này?"`, `"Cách tính điểm rèn luyện?"`.
     - Khung hội thoại: Bong bóng chat phân biệt rõ ràng: Tin nhắn sinh viên màu xanh Navy nhạt căn phải; tin nhắn Trợ lý màu trắng viền xám nhạt căn trái, hỗ trợ Markdown (in đậm, danh sách chấm, bảng biểu).
     - Khung nhập liệu: Ô input hỗ trợ gõ nhiều dòng, nút Gửi (Send Icon) tự động sáng lên khi có ký tự.

---

### Màn hình 3: Màn hình Đăng nhập Quản trị (Admin Login)
- Biểu mẫu đăng nhập sạch sẽ, gồm ô nhập Tên đăng nhập/Email, Mật khẩu, nút "Đăng nhập hệ thống".
- Có thông báo hướng dẫn: *"Cổng dành riêng cho cán bộ quản lý nội dung và kỹ thuật viên hệ thống UTT"*.
- Xử lý xác thực JWT an toàn, tự động lưu token vào bộ nhớ mã hóa và chuyển hướng về Dashboard.

---

### Màn hình 4: Lịch sử Cuộc trò chuyện & Quản lý Phiên (Session Management)
- Tích hợp trực tiếp trên thanh công cụ của Chatbot Widget.
- Nút "Cuộc trò chuyện mới" (`+`) giúp sinh viên xóa ngữ cảnh cũ và bắt đầu hỏi về chủ đề mới.
- Nút "Xóa lịch sử" kèm hộp thoại xác nhận: *"Hệ thống sẽ xóa toàn bộ nội dung trò chuyện trên thiết bị của bạn nhằm bảo vệ quyền riêng tư"*.

---

### Màn hình 5: Chi tiết Câu trả lời và Thẻ Trích dẫn (Citation Cards & Popover)
- **Thiết kế Thẻ Trích dẫn (Citation Card):**
  - Đặt ngay bên dưới nội dung câu trả lời của AI.
  - Giao diện dạng thẻ nhỏ gọn có biểu tượng tập tài liệu:
    `[📄 Quy chế đào tạo tín chỉ (1234/QĐ) - Trang 18]`
  - Di chuột vào thẻ sẽ hiển thị tooltip: *"Bấm để xem đoạn văn bản quy chế gốc"*.
- **Cửa sổ Xem trước Nguồn (Source Preview Modal/Popover):**
  - Khi sinh viên nhấp vào thẻ, một modal popover xuất hiện hiển thị:
    - Tên đầy đủ văn bản: *Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ*.
    - Số ký hiệu: *1234/QĐ-ĐHCNGTVT* | Đơn vị ban hành: *Hiệu trưởng*.
    - Ngày hiệu lực: *01/09/2023* | Trạng thái: *Đang có hiệu lực*.
    - Vị trí: *Trang 18, Chương III, Điều 19*.
    - Đoạn trích dẫn nguyên văn bằng chứng được bôi màu vàng nổi bật trên nền văn bản sạch.

---

### Màn hình 6: Trang Quản lý Hồ sơ Tài liệu (Document Management)
- Bảng danh mục tài liệu với các cột: Mã tài liệu, Tên văn bản quy chế, Đơn vị ban hành, Phiên bản, Ngày hiệu lực.
- **Hệ thống nhãn màu trực quan:**
  - Cột *Trạng thái Kỹ thuật (Processing Status):* `READY` (Xanh lá), `PROCESSING` (Xanh dương - có spinner xoay tròn), `FAILED` (Đỏ kèm icon xem lỗi).
  - Cột *Trạng thái Hiệu lực (Validity Status):* `VERIFIED_ACTIVE` (Xanh đậm), `UNKNOWN` (Vàng), `CONFLICTING` (Cam), `VERIFIED_INACTIVE` (Xám).
- Các nút thao tác nhanh: Xem chi tiết, Tải lên phiên bản mới, Kích hoạt Reindex, Xóa mềm.

---

### Màn hình 7: Màn hình Chi tiết Tài liệu & Danh sách Chunks
- Hiển thị toàn bộ thông tin siêu dữ liệu pháp lý của văn bản.
- Cây phả hệ phiên bản (Version Tree): Cho biết văn bản này thay thế cho quyết định cũ nào và có văn bản sửa đổi bổ sung nào kèm theo.
- Danh sách các phân đoạn (Chunks Viewer): Quản trị viên có thể xem trước văn bản được băm thành bao nhiêu đoạn, số trang tương ứng, số lượng token của từng đoạn và ID trong FAISS.

---

### Màn hình 8: Trang Quản trị Cấu hình Hệ thống & Từ điển Thuật ngữ
- **Cấu hình tham số RAG:** Thanh trượt (Slider) điều chỉnh ngưỡng tin cậy tương đồng ($\tau \in [0.1, 0.9]$), cấu hình Top-K cho BM25, FAISS và Reranker.
- **Bảng Quản trị Từ điển Viết tắt (Glossary Table):** Danh sách từ viết tắt sinh viên (`ĐKHP`, `ĐRL`, `KHTN`, `CTSV`) cho phép Quản trị viên thêm/sửa/xóa cụm từ giải nghĩa chính thức và phân loại lĩnh vực.

---

### Màn hình 9: Trang Đánh giá Câu trả lời & Benchmark Runner
- Danh sách phản hồi Thumbs Up / Thumbs Down của sinh viên kèm lý do phân loại.
- Giao diện kích hoạt Benchmark: Chọn cấu hình chạy (BM25, E5, Hybrid, Rerank) và nút bấm "Chạy kiểm thử 100 câu hỏi".
- Hiển thị biểu đồ cột so sánh trực quan chỉ số Recall@5, MRR và thời gian phản hồi giữa các cấu hình RAG.

---

### Màn hình 10: Trang Giám sát Tiến trình & Tài nguyên Hệ thống (Pipeline Monitor)
- Bảng hiển thị các tác vụ nạp liệu chạy ngầm trong Background Task.
- Thanh tiến trình phần trăm (Progress Bar): Đang trích xuất -> Đang làm sạch -> Đang băm đoạn -> Đang tạo embedding -> Đang cập nhật FAISS.
- Trạng thái sức khỏe dịch vụ: Kết nối PostgreSQL, Dung lượng bộ nhớ FAISS Index, Kết nối LLM API.

---

## 6.4. Thiết kế các Trạng thái Giao diện Đặc biệt (Special UI States)

### 1. Trạng thái Đang xử lý (Analyzing / Typing Indicator)
Khi sinh viên gửi câu hỏi, giao diện lập tức hiển thị hiệu ứng 3 chấm động (Bouncing Dots) kèm dòng chữ mờ: *"Trợ lý đang tra cứu quy chế và đối chiếu nguồn..."*. Nút gửi chuyển sang trạng thái loading để tránh người dùng bấm liên tục.

### 2. Trạng thái Từ chối an toàn khi thiếu căn cứ (Safe Abstention State)
Khi câu hỏi không có căn cứ trong kho văn bản, câu trả lời không hiển thị trơn như văn bản thường mà được bao bọc trong một **Hộp thoại Thông báo màu vàng dịu (Warning Amber Box)**:
```
┌────────────────────────────────────────────────────────────────────────┐
│ ⚠️ THÔNG BÁO TỪ KHO QUY CHẾ UTT                                        │
│ Rất tiếc, kho tri thức văn bản hiện tại của Nhà trường chưa có quy định│
│ cụ thể để giải đáp câu hỏi này của bạn.                                │
│                                                                        │
│ 📌 Đầu mối hỗ trợ chính thức:                                          │
│ • Phòng Đào tạo: Phòng 102 - Nhà H1 (Email: daotao@utt.edu.vn)         │
│ • Phòng Công tác sinh viên: Phòng 104 - Nhà H1                         │
└────────────────────────────────────────────────────────────────────────┘
```

### 3. Trạng thái Cảnh báo Văn bản Mâu thuẫn (Conflict Warning State)
Khi câu hỏi chạm vào quy định có sự khác nhau giữa các văn bản chưa bãi bỏ, giao diện hiển thị hộp cảnh báo màu cam nổi bật ở đầu câu trả lời:
```
┌────────────────────────────────────────────────────────────────────────┐
│ 🔔 LƯU Ý: PHÁT HIỆN SỰ KHÁC BIỆT GIỮA CÁC VĂN BẢN QUY ĐỊNH              │
│ Trợ lý ghi nhận có 2 văn bản quy định về nội dung này:                 │
│ 1. Quyết định 1234/QĐ (năm 2021): Quy định mức điểm là 2.0.            │
│ 2. Quyết định 5678/QĐ (năm 2023): Quy định mức điểm là 2.5.            │
│ 👉 Đề nghị bạn liên hệ Phòng Đào tạo để xác định chính xác văn bản áp   │
│ dụng cho khóa tuyển sinh của mình.                                     │
└────────────────────────────────────────────────────────────────────────┘
```

### 4. Trải nghiệm trên Thiết bị Di động (Mobile-First Experience)
- Khi màn hình $< 768\text{ px}$, nút Chat Launcher vẫn nằm góc phải.
- Khi người dùng chạm mở chatbot, cửa sổ hội thoại tự động mở rộng thành **Chế độ Toàn màn hình (Full-Screen Overlay)**, che toàn bộ nội dung web để tối đa hóa không gian đọc và thuận tiện khi bàn phím ảo của điện thoại bật lên.
- Nút "Thu nhỏ" ở góc trên cùng bên phải cho phép đóng cửa sổ quay về trang chủ bất cứ lúc nào.
