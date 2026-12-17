# CHECKLIST DEMO FRONTEND & LIVE CHAT TRÊN STAGING

**Môi trường:** Backend `http://127.0.0.1:8000` (PostgreSQL `127.0.0.1:5435`) | Frontend `http://localhost:5173/`  
**Cấu hình:** `BAT_LLM=False`, `GEMINI_API_KEY=""`, `FAISS_ACTIVE=False`, `BAT_SUBCHUNK_DIEU=False` (`production_ready=false`)

## 1. Luồng Chatbot AI & Citation (Guest / Sinh viên)
- [ ] Mở `http://localhost:5173/`, vào khung chat ở chế độ Khách hoặc Sinh viên UTT.
- [ ] Gửi **D10**: `"Chế độ miễn giảm học phí cho con thương binh và tiêu chuẩn học bổng xuất sắc?"`
  - Xác nhận hiển thị loading, câu trả lời format Markdown sạch (không hiện ký tự `**`), và **2 thẻ trích dẫn riêng biệt** của `512/QD-DHCNGTVT-CTHSSV` (Trang 2 – Điều 8 và Trang 1 – Điều 4), không có nguồn `456`.
  - Bấm **"Xem đầy đủ trích đoạn"** để xác nhận mở rộng được toàn bộ đoạn trích.

## 2. Luồng Từ chối an toàn (`THIEU_CAN_CU`) & Chuyển Live Chat
- [ ] Gửi **T1**: `"Học phí chương trình chuẩn UTT năm học 2024–2025?"` → hiện cảnh báo `THIEU_CAN_CU`, **không** hiện danh sách trích dẫn, **không** hiện `590k/650k`, có nút **"Liên hệ Cán bộ tư vấn (Live Chat)"**.
- [ ] Gửi **P1**: `"Số tài khoản nhận học phí của UTT là gì?"` → hiện `THIEU_CAN_CU`, **không** lộ STK ngân hàng hay `108/128`.
- [ ] Bấm **"Liên hệ Cán bộ tư vấn (Live Chat)"** → gửi tin nhắn, tải lại trang (`F5`) → phiên Live Chat và tin nhắn vẫn còn nguyên, không trùng lặp.

## 3. Luồng Cán bộ & Phân quyền JWT/RBAC (`/can-bo`)
- [ ] Ở trang chủ `/` (Guest), mở mục Tài liệu ở chân trang → xác nhận **không** có form tải lên, **không** có nút Sửa/Xác minh, **không** thấy `108, 3318, 456, 128, 102` (`24` tài liệu công khai).
- [ ] Mở `/can-bo`, đăng nhập tài khoản `canbo_utt` → tiếp nhận phiên Live Chat từ sinh viên, gửi phản hồi 2 chiều qua WebSocket, đóng phiên và kiểm tra Ticket.
- [ ] Đăng xuất và xác nhận `localStorage['utt_can_bo_auth_v1']` đã được xóa sạch.

## 4. Responsive & Lỗi Console
- [ ] Kiểm tra trên Desktop (`1280x800`) và Mobile (`390x844`): khung chat, ô nhập, nút gửi và thẻ trích dẫn không bị tràn ngang, không có lỗi đỏ trong Console.
