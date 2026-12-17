# UTT AI Assistant — Tài liệu Kiến trúc & Bàn giao Tính năng Live Chat Cán bộ Tư vấn

## 1. Tổng quan Kiến trúc

Tính năng **Live Chat Cán bộ Tư vấn** được tích hợp trực tiếp vào hệ thống **FastAPI + React TypeScript + PostgreSQL** hiện có của UTT AI Assistant theo nguyên tắc mở rộng bổ sung (additive), giữ nguyên 29 bảng ORM cũ, 150 Q&A (`du_lieu/kho_hoi_dap.json`), cấu hình offline (`BAT_LLM=False`, `GEMINI_API_KEY=""`, `FAISS_ACTIVE=False`) và kết quả benchmark STEP 5.

### Luồng nghiệp vụ chính
1. **Sinh viên / Thí sinh / Khách (`ManHinhTroChuyen.tsx`)**:
   - Kiểm tra trạng thái trực tuyến thực tế của cán bộ (`GET /api/v1/live-chat/trang-thai-can-bo`).
   - Nhấn **"Gặp cán bộ tư vấn"** -> gọi `POST /api/v1/live-chat/phien` kèm ngữ cảnh tối đa 6 tin nhắn AI gần nhất -> tạo phiên `CHO_TIEP_NHAN` và tự động sinh Ticket (`TK-YYYYMMDD-XXXX`), trả về `session_token` bí mật lưu tại `localStorage` (`utt_live_chat_session_v1`).
   - Kết nối WebSocket `WS /api/v1/live-chat/ws/phien/{ma_phien}?token=...&role=nguoi_dung` (kèm cơ chế tự động kết nối lại + đồng bộ HTTP dự phòng mỗi 8 giây nếu WebSocket gián đoạn).
   - Khi đang ở chế độ Live Chat, hệ thống **ngắt phản hồi tự động của AI**, chỉ trao đổi hai chiều với cán bộ UTT.
   - Sau khi nhấn **"Kết thúc"** (hoặc cán bộ đóng phiên), phiên chuyển `DA_KET_THUC`, khóa ô nhập liệu và cho phép quay lại AI Chat.
2. **Cán bộ Tư vấn / Quản trị (`BangDieuKhienCanBo.tsx` tại `/can-bo`, `/can-bo/login`)**:
   - Đăng nhập bằng JWT thực (`POST /api/v1/xac-thuc/dang-nhap`), **không hardcode mật khẩu mẫu**.
   - Gửi heartbeat trực tuyến định kỳ 20 giây (`POST /api/v1/live-chat/can-bo/heartbeat`) và kết nối `WS /api/v1/live-chat/ws/quan-tri?token=<jwt>`.
   - Giao diện điều hành gồm 4 phân hệ: **Tổng quan**, **Live Chat** (hàng chờ, đang tư vấn, đã kết thúc, tiếp nhận nguyên tử, đóng phiên), **Quản lý Tickets** (lọc, tìm kiếm, cập nhật trạng thái/mức độ ưu tiên/ghi chú nội bộ), và **Kho Tài liệu** (tái sử dụng `<QuanLyTaiLieu />`).

---

## 2. Cơ sở dữ liệu & Di trú (Additive Schema)

- Migration bổ sung: `backend/ung_dung/co_so_du_lieu/migrations/002_live_chat_additive.sql`
- Rollback an toàn: `backend/ung_dung/co_so_du_lieu/migrations/002_live_chat_rollback.sql`
- 4 bảng mới trong `backend/ung_dung/mo_hinh/csdl.py`:
  1. `phien_ho_tro_truc_tiep` (`PhienHoTroTrucTiep`)
  2. `tin_nhan_ho_tro` (`TinNhanHoTro`)
  3. `ticket_ho_tro` (`TicketHoTro`)
  4. `trang_thai_can_bo` (`TrangThaiCanBo`)

---

## 3. Danh sách Endpoint REST & WebSocket (`/api/v1/live-chat`)

| Phương thức | Đường dẫn | Xác thực / Quyền | Mô tả |
| :--- | :--- | :--- | :--- |
| `GET` | `/trang-thai-can-bo` | Công khai | Trả về `so_can_bo_online`, `co_can_bo_truc_tuyen`, `thong_bao` trung thực |
| `POST` | `/phien` | Công khai | Tạo phiên Live Chat + Ticket + lưu ngữ cảnh AI; trả về `session_token` |
| `GET` | `/phien/{ma_phien}` | `X-LiveChat-Token` hoặc JWT cán bộ | Lấy chi tiết phiên & lịch sử tin nhắn |
| `POST` | `/phien/{ma_phien}/tin-nhan` | `X-LiveChat-Token` hoặc JWT cán bộ | Gửi tin nhắn (làm sạch XSS, dedup `client_msg_id`, chống spam) |
| `POST` | `/phien/{ma_phien}/dong` | `X-LiveChat-Token` hoặc JWT cán bộ | Đóng phiên (`DA_KET_THUC`) và phát sự kiện `DONG_PHIEN` |
| `POST` | `/can-bo/heartbeat` | JWT (`CAN_BO_DAO_TAO` / `QUAN_TRI_VIEN`) | Cập nhật trạng thái trực tuyến của cán bộ |
| `GET` | `/quan-tri/tong-quan` | JWT quản trị/cán bộ | Thống kê hàng chờ, đang tư vấn, đã kết thúc, ticket mở, cán bộ online |
| `GET` | `/quan-tri/phien` | JWT quản trị/cán bộ | Liệt kê danh sách phiên theo trạng thái & phạm vi RBAC |
| `POST` | `/quan-tri/phien/{ma_phien}/tiep-nhan` | JWT quản trị/cán bộ | Tiếp nhận phiên nguyên tử (`UPDATE ... WHERE trang_thai = 'CHO_TIEP_NHAN'`); trả `409` nếu đã có cán bộ khác nhận |
| `GET` | `/quan-tri/tickets` | JWT quản trị/cán bộ | Liệt kê & tìm kiếm ticket theo trạng thái / từ khóa |
| `PATCH` | `/quan-tri/tickets/{ma_ticket}` | JWT quản trị/cán bộ | Cập nhật trạng thái, mức độ ưu tiên (`THAP`/`TRUNG_BINH`/`CAO`), phân công, ghi chú nội bộ |
| `WS` | `/ws/phien/{ma_phien}` | Query `token` + `role` | Kênh WebSocket hai chiều cho phiên tư vấn |
| `WS` | `/ws/quan-tri` | Query `token` (JWT cán bộ) | Kênh WebSocket thông báo hàng chờ & sự kiện cho dashboard cán bộ |

---

## 4. Cơ chế An toàn & Bảo mật đã cài đặt

- **RBAC & Xác thực phiên**: Cán bộ dùng JWT (`QUAN_TRI_VIEN` / `CAN_BO_DAO_TAO`), sinh viên/khách dùng `session_token` băm SHA-256 (`bam_session_token` / `xac_minh_session_token`). Tài khoản `SINH_VIEN` bị chặn `403` tại tất cả route quản trị.
- **Tiếp nhận nguyên tử (Atomic Claim)**: Sử dụng câu lệnh `UPDATE` có điều kiện `trang_thai == 'CHO_TIEP_NHAN'` và kiểm tra `rowcount == 1`, ngăn 2 cán bộ nhận trùng cùng 1 phiên (`409 Conflict`).
- **Chống XSS & Spam**: `lam_sach_van_ban_live_chat()` loại bỏ thẻ nguy hiểm/script; `BoChongSpamLiveChat` giới hạn tối đa 10 tin / 10 giây (`429 Too Many Requests`); chống trùng tin nhắn qua `client_msg_id`.
- **Khóa phiên sau kết thúc**: Mọi yêu cầu gửi tin qua HTTP hoặc WebSocket vào phiên `DA_KET_THUC` đều bị từ chối.

---

## 5. Danh sách Tệp đã Tạo / Cập nhật

### Backend
- `backend/ung_dung/co_so_du_lieu/migrations/002_live_chat_additive.sql` (Mới)
- `backend/ung_dung/co_so_du_lieu/migrations/002_live_chat_rollback.sql` (Mới)
- `backend/ung_dung/mo_hinh/csdl.py` (Cập nhật — thêm 4 bảng Live Chat)
- `backend/ung_dung/luoc_do/khuon_mau.py` (Cập nhật — thêm DTO Live Chat & Ticket)
- `backend/ung_dung/tien_ich/bao_mat.py` (Cập nhật — thêm token phiên, làm sạch XSS, xác thực WS JWT)
- `backend/ung_dung/live_chat/__init__.py` & `backend/ung_dung/live_chat/trung_tam_ws.py` (Mới)
- `backend/ung_dung/api/v1/live_chat.py` (Mới)
- `backend/ung_dung/chinh.py` (Cập nhật — gắn `live_chat_router` và vòng đời `trung_tam_ws`)
- `backend/kiem_thu/kiem_thu_live_chat_e2e.py` (Mới)

### Frontend
- `frontend/src/kieu_du_lieu/mo_hinh.ts` (Cập nhật — thêm DTO Live Chat, Ticket, Đăng nhập)
- `frontend/src/dich_vu/dich_vu_api.ts` (Cập nhật — thêm API Live Chat, Auth, `taoUrlWebSocketLiveChat`)
- `frontend/src/thanh_phan/tro_ly_ao/ManHinhTroChuyen.tsx` (Cập nhật — nút `"Gặp cán bộ tư vấn"`, chế độ Live Chat, WS + HTTP fallback, lưu phiên `localStorage`)
- `frontend/src/trang/BangDieuKhienCanBo.tsx` (Mới — Bảng điều hành cán bộ UTT)
- `frontend/src/UngDung.tsx` (Cập nhật — định tuyến `/can-bo` và `/can-bo/login`)

### Tài liệu
- `docs/07-live-chat/LIVECHAT-IMPLEMENTATION-PLAN.md` (Mới)
- `docs/07-live-chat/LIVECHAT-ARCHITECTURE-AND-HANDOVER.md` (Mới)

---

## 6. Kết quả Kiểm thử Thực tế

1. **Build Frontend (`cd frontend && npm run build`)**:
   - `tsc && vite build` thoát mã `0` trong `4.26s`, biên dịch thành công `1655 modules`.
2. **Kiểm thử E2E & Bảo mật Backend (`python backend/kiem_thu/kiem_thu_live_chat_e2e.py`)**:
   - Chạy trên CSDL SQLite cô lập tạm thời (không ảnh hưởng PostgreSQL/Docker volume và dữ liệu Q&A).
   - Kết quả: **6/6 test case (bao phủ 12 kịch bản KB1–KB12) PASS trong `1.368s` (`OK`, exit code `0`)**:
     - `test_01_trang_thai_offline_va_tao_phien_lich_su_ai` — OK
     - `test_02_bao_mat_rbac_va_token_truy_cap` — OK
     - `test_03_heartbeat_tiep_nhan_nguyen_tu_va_chong_tranh_chap` — OK
     - `test_04_websocket_hai_chieu_va_bao_mat_ws` — OK
     - `test_05_xss_idempotency_spam_va_khoa_khi_dong_phien` — OK
     - `test_06_quan_ly_ticket_va_tong_quan` — OK

---

## 7. Lưu ý Triển khai & Giới hạn Còn lại

- Khi triển khai lên PostgreSQL thực tế, cần chạy `002_live_chat_additive.sql` để tạo 4 bảng mới (hoặc để `CoSoOrm.metadata.create_all` khởi tạo khi bảng chưa tồn tại).
- Trong đợt kiểm thử cô lập lần này chưa chạy kiểm thử đa tiến trình thực trên PostgreSQL `LISTEN/NOTIFY` và chưa mở trình duyệt trực tiếp trên container đang chạy; khuyến nghị kiểm tra thực địa trên môi trường staging trước khi mở cho sinh viên.
