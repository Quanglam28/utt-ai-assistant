# UTT AI Assistant — Kịch bản Demo Đồ án (5–7 phút)

- **Mục tiêu**: Trình diễn trọn vẹn luồng tích hợp **Chatbot AI (RAG) + Live Chat Cán bộ Tư vấn + Quản lý Tickets** trên môi trường Staging (`BAT_LLM=False`, `FAISS_ACTIVE=False`, PostgreSQL 16 với 33 bảng).
- **Chuẩn bị trước giờ bảo vệ**:
  - Mở sẵn 2 cửa sổ trình duyệt tách biệt (hoặc 1 cửa sổ thường + 1 cửa sổ Ẩn danh):
    - **Cửa sổ A (Sinh viên)**: `http://127.0.0.1:5173/`
    - **Cửa sổ B (Cán bộ)**: `http://127.0.0.1:5173/can-bo/login`
  - Chuẩn bị sẵn thông tin đăng nhập tài khoản cán bộ staging (không ghi mật khẩu vào tài liệu hay slide).
  - Mở sẵn thư mục ảnh dự phòng [evidence/](file:///d:/UTT%20%20CHATBOX/docs/07-live-chat/evidence/) phòng trường hợp mất mạng hoặc lỗi trình chiếu.

---

## Lịch trình Trình diễn Chi tiết (Tổng ~6 phút)

| Thời lượng | Bước | Thao tác thực tế | Điểm nhấn thuyết minh & Ảnh dự phòng |
| :--- | :--- | :--- | :--- |
| **0:00 – 0:45** | **1. Sinh viên hỏi Chatbot AI** | Tại Cửa sổ A, chọn đối tượng `Sinh viên UTT` (hoặc chế độ Khách) và gửi 1 câu hỏi quy chế/học phí. | Nhấn mạnh hệ thống RAG trả lời có trích dẫn nguồn chính thống và cá nhân hóa theo 7 nhóm đối tượng. |
| **0:45 – 1:15** | **2. Nhấn "Gặp cán bộ tư vấn"** | Nhấn nút **"Gặp cán bộ tư vấn"** ngay trên thanh trạng thái của widget chatbox. | Hệ thống chuyển sang trạng thái `Đang chờ cán bộ tiếp nhận`, tự động sinh mã Ticket `TK-...` và đính kèm ngữ cảnh hỏi đáp AI trước đó. Ảnh dự phòng: [02_sinh_vien_cho_tiep_nhan_desktop.png](file:///d:/UTT%20%20CHATBOX/docs/07-live-chat/evidence/02_sinh_vien_cho_tiep_nhan_desktop.png) |
| **1:15 – 2:00** | **3. Cán bộ đăng nhập Dashboard** | Chuyển sang Cửa sổ B (`/can-bo/login`), đăng nhập bằng tài khoản cán bộ hợp lệ (JWT RBAC). | Giải thích phân quyền JWT (`CAN_BO_DAO_TAO` / `QUAN_TRI_VIEN`), không lưu mật khẩu mẫu trong mã nguồn, heartbeat báo trực tuyến thực tế. Ảnh dự phòng: [01_can_bo_login_desktop.png](file:///d:/UTT%20%20CHATBOX/docs/07-live-chat/evidence/01_can_bo_login_desktop.png) |
| **2:00 – 2:45** | **4. Cán bộ tiếp nhận phiên** | Trong tab **Live Chat**, chọn phiên đang `Chờ tiếp nhận` và nhấn **"Tiếp nhận tư vấn"**. | Nhấn mạnh cơ chế tiếp nhận nguyên tử (`UPDATE ... WHERE trang_thai='CHO_TIEP_NHAN'`), ngăn 2 cán bộ nhận trùng (`409 Conflict`). |
| **2:45 – 4:00** | **5. Chat hai chiều thời gian thực** | Cửa sổ A gửi *"Em cần hỗ trợ hồ sơ nhập học"*; Cửa sổ B trả lời ngay và ngược lại. Có thể bấm `F5` reload nhẹ để chứng minh lịch sử còn nguyên. | WebSocket xác thực bằng `AUTH` frame (không lộ token trên URL), đồng bộ đa worker qua PostgreSQL `LISTEN/NOTIFY`, tự khử trùng `client_msg_id` và chống spam 10 tin/10s. Ảnh dự phòng: [03_can_bo_live_chat_desktop.png](file:///d:/UTT%20%20CHATBOX/docs/07-live-chat/evidence/03_can_bo_live_chat_desktop.png), [04_sinh_vien_live_chat_desktop.png](file:///d:/UTT%20%20CHATBOX/docs/07-live-chat/evidence/04_sinh_vien_live_chat_desktop.png) |
| **4:00 – 4:45** | **6. Mở & quản lý Ticket** | Trên Cửa sổ B, chuyển sang tab **Quản lý Tickets**, lọc/tìm ticket vừa tạo, cập nhật trạng thái hoặc ghi chú nội bộ. | Nhấn mạnh `ghi_chu_noi_bo` chỉ hiển thị với cán bộ, hoàn toàn ẩn với phía sinh viên. Ảnh dự phòng: [06_can_bo_tickets_desktop.png](file:///d:/UTT%20%20CHATBOX/docs/07-live-chat/evidence/06_can_bo_tickets_desktop.png), [07_can_bo_tong_quan_desktop.png](file:///d:/UTT%20%20CHATBOX/docs/07-live-chat/evidence/07_can_bo_tong_quan_desktop.png) |
| **4:45 – 5:15** | **7. Đóng phiên hỗ trợ** | Quay lại tab **Live Chat** trên Cửa sổ B, nhấn **"Đóng phiên"**. Quan sát Cửa sổ A. | Cửa sổ A nhận sự kiện `DONG_PHIEN` ngay lập tức, hiển thị `Cuộc trò chuyện đã kết thúc` và khóa ô nhập liệu. Ảnh dự phòng: [05_sinh_vien_da_dong_desktop.png](file:///d:/UTT%20%20CHATBOX/docs/07-live-chat/evidence/05_sinh_vien_da_dong_desktop.png) |
| **5:15 – 6:00** | **8. Sinh viên quay lại AI Chat** | Tại Cửa sổ A, nhấn **"Quay lại AI Chat"** và đặt thêm 1 câu hỏi cho Chatbot AI. | Chứng minh tính năng AI RAG cũ vẫn hoạt động liên tục và có giao diện responsive trên Mobile. Ảnh dự phòng: [08_sinh_vien_ai_chat_sau_live_chat.png](file:///d:/UTT%20%20CHATBOX/docs/07-live-chat/evidence/08_sinh_vien_ai_chat_sau_live_chat.png), [09_sinh_vien_mobile.png](file:///d:/UTT%20%20CHATBOX/docs/07-live-chat/evidence/09_sinh_vien_mobile.png), [10_can_bo_mobile.png](file:///d:/UTT%20%20CHATBOX/docs/07-live-chat/evidence/10_can_bo_mobile.png) |

---

## Bộ Ảnh Dự phòng Đã Làm Sạch (Không Token, Không Thông tin Đăng nhập)

Toàn bộ ảnh trong `docs/07-live-chat/evidence/` được chụp trực tiếp từ môi trường Staging (Microsoft Edge `1440x900` & `390x844`), đã được kiểm tra không chứa JWT, `session_token`, mật khẩu hay dữ liệu cá nhân thật, và được khóa mã băm SHA-256 trong [LIVECHAT-EVIDENCE-MANIFEST.md](file:///d:/UTT%20%20CHATBOX/docs/07-live-chat/LIVECHAT-EVIDENCE-MANIFEST.md).
