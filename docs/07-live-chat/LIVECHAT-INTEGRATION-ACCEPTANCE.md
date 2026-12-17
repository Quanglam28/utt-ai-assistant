# UTT AI Assistant — Báo cáo Nghiệm thu Tích hợp Live Chat (Staging)

- **Ngày cập nhật**: `2026-12-02`
- **Kết luận nghiệm thu**: **PASS** (Đạt toàn diện trên môi trường Staging: PostgreSQL 16.16, Multi-worker `LISTEN/NOTIFY`, Bảo mật WebSocket/RBAC, E2E Backend/Frontend và Kiểm thử Hai Ngữ cảnh Trình duyệt Desktop & Mobile).
- **Trạng thái triển khai**: Chờ phê duyệt nghiệm thu (chưa triển khai production theo đúng ràng buộc).

---

## 1. Cấu hình Môi trường Staging

- **CSDL Staging**: PostgreSQL `16.16` (64-bit) chạy cô lập trên `127.0.0.1:5435`, database `utt_ai_assistant_staging` (không chạm tới CSDL host cổng `5433`, không sửa/xóa Docker volume, không ảnh hưởng 150 Q&A).
- **Backend Staging**:
  - Staging UI Backend: `uvicorn ung_dung.chinh:ung_dung --host 127.0.0.1 --port 8000`
  - Multi-worker test: Worker 1 (`127.0.0.1:8001`) & Worker 2 (`127.0.0.1:8002`)
  - Tham số ràng buộc: `BAT_LLM=False`, `GEMINI_API_KEY=""`, `FAISS_ACTIVE=False`.
- **Frontend Staging**: `vite --port 5173 --host 127.0.0.1` (`npm run build` PASS: `1655 modules`, `8.45s`, exit code `0`).
- **Trình duyệt kiểm thử**: Microsoft Edge `158.0.4370.45` điều khiển qua Playwright với **2 Browser Context độc lập** (Context A: Sinh viên/Khách; Context B: Cán bộ tư vấn — không dùng cookie hay hồ sơ cá nhân).

---

## 2. Kết quả Bảo mật Token, WebSocket & Chống spam

1. **Không truyền token qua URL WebSocket**:
   - Backend từ chối `?token=` (`4401`); cả hai context xác thực qua khung tin nhắn đầu tiên `{"loai": "AUTH", "token": "..."}`.
   - Kiểm tra thực tế 7 kết nối WebSocket trong [browser_test_log.json](file:///d:/UTT%20%20CHATBOX/docs/07-live-chat/evidence/browser_test_log.json): `0` URL chứa `token=`, mọi trường `token` trong log đã được ẩn (`***REDACTED***`).
2. **Kiểm tra Origin & RBAC**:
   - `_kiem_tra_origin_ws()` từ chối Origin ngoài danh sách cho phép (`4403`).
   - Vai trò `CAN_BO`/`NGUOI_DUNG` suy luận hoàn toàn từ token phía server; `role` giả mạo từ client bị bỏ qua.
   - Tài khoản `SINH_VIEN` bị chặn `403` tại API & WS quản trị; token hết hạn hoặc sai bị từ chối; Ticket ẩn `ghi_chu_noi_bo` với người dùng thường.
3. **Chống spam phân tán & XSS**:
   - Giới hạn 10 tin / 10 giây kiểm tra cả cục bộ và trên bảng `tin_nhan_ho_tro` dùng chung giữa các worker (`429` khi vượt ngưỡng xuyên worker).
   - Giao diện React render văn bản thuần (không dùng `dangerouslySetInnerHTML`) kết hợp `lam_sach_van_ban_live_chat()` phía backend.

---

## 3. Kết quả Migration & Lưu trữ PostgreSQL 16.16 Staging

- Pre-migration: `29` bảng ORM cũ + backup `pg_dump -Fc` (`55,374 bytes`, `pg_restore --list` xác nhận `29` bảng dữ liệu).
- Áp dụng [002_live_chat_additive.sql](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/co_so_du_lieu/migrations/002_live_chat_additive.sql): tổng **`33`** bảng (`29` cũ bảo toàn nguyên vẹn + `4` mới: `phien_ho_tro_truc_tiep`, `tin_nhan_ho_tro`, `ticket_ho_tro`, `trang_thai_can_bo`), `PK=4`, `FK=7`, `UNIQUE uq_livechat_client_msg=1`.
- Xác nhận dữ liệu thực tế lưu trên PostgreSQL sau vòng kiểm thử trình duyệt:
  - `phien_ho_tro_truc_tiep`: `6` phiên (`phien_da_ket_thuc`: `4`)
  - `tin_nhan_ho_tro`: `32` tin nhắn
  - `ticket_ho_tro`: `6` ticket

---

## 4. Kết quả Kiểm thử Đa Worker Thực tế (`LISTEN/NOTIFY`)

Chạy [kiem_thu_multi_worker_pg.py](file:///d:/UTT%20%20CHATBOX/backend/kiem_thu/kiem_thu_multi_worker_pg.py) trên 2 tiến trình Uvicorn (`8001` & `8002`):
- Cả 2 worker hoạt động ở chế độ `MULTI_WORKER_PG_ACTIVE`.
- Giao tiếp WebSocket 2 chiều xuyên Worker 1 ↔ Worker 2 qua `pg_notify` sau khi commit PostgreSQL.
- Tiếp nhận đồng thời giữa Worker 1 và Worker 2 trả về `[200, 409]`.
- Chống spam phân tán xuyên 2 worker chặn tin thứ 11 (`429`).
- Khi ngắt kết nối `LISTEN` (`pg_terminate_backend`), hệ thống báo trung thực `DEGRADED_SINGLE_WORKER` và tự reconnect về `MULTI_WORKER_PG_ACTIVE` sau `2.5s`.

---

## 5. Kết quả Kiểm thử Hai Trình duyệt Thực tế (Desktop & Mobile)

Kịch bản [kiem_thu_trinh_duyet_live_chat.py](file:///d:/UTT%20%20CHATBOX/backend/kiem_thu/kiem_thu_trinh_duyet_live_chat.py) đạt **8/8 bước PASS**, `PAGE_ERRORS: 0`:

1. `1_can_bo_login`: **PASS** — Đăng nhập `/can-bo/login` bằng tài khoản staging `canbo_utt`.
2. `2_sinh_vien_yeu_cau_live_chat`: **PASS** — Nhấn `"Gặp cán bộ tư vấn"`, hiển thị `Đang chờ cán bộ tiếp nhận` (`CHO_TIEP_NHAN`) & mã Ticket `TK-...`.
3. `3_can_bo_tiep_nhan`: **PASS** — Phiên mới xuất hiện trên Dashboard cán bộ; nhấn `"Tiếp nhận tư vấn"` thành công.
4. `4_nhan_tin_hai_chieu_realtime`: **PASS** — Sinh viên gửi `"Em cần hỗ trợ hồ sơ nhập học"` và Cán bộ trả lời `"Chào em, thầy đã tiếp nhận hồ sơ của em."` tức thời hai chiều.
5. `5_reload_giu_lich_su`: **PASS** — Reload cả 2 trình duyệt, lịch sử hội thoại vẫn giữ nguyên.
6. `6_reconnect_dong_bo_khong_trung`: **PASS** — Ngắt mạng Context Sinh viên, Cán bộ gửi `"Tin nhắn đồng bộ sau khi mất mạng"`, bật lại mạng -> Sinh viên tự đồng bộ đủ và không trùng lặp (`count == 1`).
7. `7_dong_phien_va_quay_lai_ai`: **PASS** — Cán bộ đóng phiên, ô nhập Sinh viên bị khóa (`disabled`), kiểm tra tab `Quản lý Tickets` & `Tổng quan`, Sinh viên nhấn `"Quay lại AI Chat"` và hỏi đáp AI bình thường.
8. `8_responsive_mobile`: **PASS** — Kiểm tra giao diện Mobile `390x844` ở cả phía Sinh viên và Dashboard Cán bộ.

### Ảnh chụp Giao diện Thực tế (UTT Staging)
- Đăng nhập cán bộ (Desktop): [01_can_bo_login_desktop.png](file:///d:/UTT%20%20CHATBOX/docs/07-live-chat/evidence/01_can_bo_login_desktop.png)
- Sinh viên chờ tiếp nhận (Desktop): [02_sinh_vien_cho_tiep_nhan_desktop.png](file:///d:/UTT%20%20CHATBOX/docs/07-live-chat/evidence/02_sinh_vien_cho_tiep_nhan_desktop.png)
- Cán bộ chat trực tiếp (Desktop): [03_can_bo_live_chat_desktop.png](file:///d:/UTT%20%20CHATBOX/docs/07-live-chat/evidence/03_can_bo_live_chat_desktop.png)
- Sinh viên chat trực tiếp (Desktop): [04_sinh_vien_live_chat_desktop.png](file:///d:/UTT%20%20CHATBOX/docs/07-live-chat/evidence/04_sinh_vien_live_chat_desktop.png)
- Sinh viên sau đóng phiên (Desktop): [05_sinh_vien_da_dong_desktop.png](file:///d:/UTT%20%20CHATBOX/docs/07-live-chat/evidence/05_sinh_vien_da_dong_desktop.png)
- Quản lý Tickets (Desktop): [06_can_bo_tickets_desktop.png](file:///d:/UTT%20%20CHATBOX/docs/07-live-chat/evidence/06_can_bo_tickets_desktop.png)
- Tổng quan Dashboard (Desktop): [07_can_bo_tong_quan_desktop.png](file:///d:/UTT%20%20CHATBOX/docs/07-live-chat/evidence/07_can_bo_tong_quan_desktop.png)
- Quay lại AI Chat sau Live Chat (Desktop): [08_sinh_vien_ai_chat_sau_live_chat.png](file:///d:/UTT%20%20CHATBOX/docs/07-live-chat/evidence/08_sinh_vien_ai_chat_sau_live_chat.png)
- Widget Sinh viên (Mobile `390x844`): [09_sinh_vien_mobile.png](file:///d:/UTT%20%20CHATBOX/docs/07-live-chat/evidence/09_sinh_vien_mobile.png)
- Dashboard Cán bộ (Mobile `390x844`): [10_can_bo_mobile.png](file:///d:/UTT%20%20CHATBOX/docs/07-live-chat/evidence/10_can_bo_mobile.png)
- Log WebSocket/Console đã ẩn token: [browser_test_log.json](file:///d:/UTT%20%20CHATBOX/docs/07-live-chat/evidence/browser_test_log.json)

---

## 6. Các Lỗi Đã Phát hiện và Sửa chữa

1. **Windows `ProactorEventLoop` + `psycopg.AsyncConnection` (`InterfaceError`)**: Chuyển `khoi_dong_pg_listener()` trong [trung_tam_ws.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/live_chat/trung_tam_ws.py) sang `threading.Thread` + `psycopg.connect` tương thích cả Windows và Linux.
2. **Mất màn hình Live Chat khi reload trang sinh viên**: Cập nhật [HopThoaiTroLyAo.tsx](file:///d:/UTT%20%20CHATBOX/frontend/src/thanh_phan/tro_ly_ao/HopThoaiTroLyAo.tsx) tự khôi phục `man_hinh = 'tro_chuyen'` nếu phát hiện `utt_live_chat_session_v1` trong `localStorage`.
3. **Lỗi responsive trên Mobile tại Dashboard Cán bộ**: Cập nhật [BangDieuKhienCanBo.tsx](file:///d:/UTT%20%20CHATBOX/frontend/src/trang/BangDieuKhienCanBo.tsx) chuyển sidebar thành ngăn kéo trượt (`md:static`) có nút hamburger trên Mobile và xếp dọc danh sách phiên + khung chat ở màn hình nhỏ.

---

## 7. Kiểm thử Tự động Tổng hợp

- `npm run build` (`tsc && vite build`): **PASS** (`8.45s`, `1655` modules).
- [kiem_thu_live_chat_e2e.py](file:///d:/UTT%20%20CHATBOX/backend/kiem_thu/kiem_thu_live_chat_e2e.py): **6/6 PASS** (`1.447s`).
- [kiem_thu_multi_worker_pg.py](file:///d:/UTT%20%20CHATBOX/backend/kiem_thu/kiem_thu_multi_worker_pg.py): **PASS** (`exit code 0`).
- [kiem_thu_trinh_duyet_live_chat.py](file:///d:/UTT%20%20CHATBOX/backend/kiem_thu/kiem_thu_trinh_duyet_live_chat.py): **8/8 bước PASS** (`exit code 0`).
- [kiem_thu_faiss_adapter.py](file:///d:/UTT%20%20CHATBOX/backend/kiem_thu/kiem_thu_faiss_adapter.py): **5/5 PASS** (`0.027s`).
