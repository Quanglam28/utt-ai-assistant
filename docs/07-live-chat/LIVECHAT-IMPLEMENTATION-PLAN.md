# KẾ HOẠCH TÍCH HỢP & THAY ĐỔI SCHEMA — LIVE CHAT CÁN BỘ TƯ VẤN UTT

**Ngày lập:** 01/12/2026  
**Mục tiêu:** Tích hợp luồng Live Chat hai chiều thời gian thực giữa người dùng (sinh viên/khách) và cán bộ UTT vào hệ thống FastAPI + React + PostgreSQL hiện có, giữ nguyên 150 Q&A, cấu hình `BAT_LLM=False`, `FAISS_ACTIVE=False` và giao diện chatbot RAG hiện tại.

---

## 1. DANH SÁCH FILE SẼ TẠO MỚI VÀ CHỈNH SỬA

### A. Backend (FastAPI + PostgreSQL)
| Trạng thái | Đường dẫn | Mục đích |
|---|---|---|
| **Chỉnh sửa** | `backend/ung_dung/mo_hinh/csdl.py` | Bổ sung 4 bảng cộng thêm (`phien_ho_tro_truc_tiep`, `tin_nhan_ho_tro`, `ticket_ho_tro`, `trang_thai_can_bo`) liên kết khóa ngoại với `nguoi_dung` và `phien_hoi_thoai` (không sửa/xóa 29 bảng cũ). |
| **Tạo mới** | `backend/ung_dung/co_so_du_lieu/migrations/002_live_chat_additive.sql` & `002_live_chat_rollback.sql` | Script SQL migration cộng thêm (idempotent `CREATE TABLE IF NOT EXISTS`) và script rollback an toàn. |
| **Chỉnh sửa** | `backend/ung_dung/luoc_do/khuon_mau.py` | Bổ sung Pydantic DTO cho Live Chat Session, Message, Ticket, Overview, Heartbeat. |
| **Chỉnh sửa** | `backend/ung_dung/tien_ich/bao_mat.py` | Bổ sung hàm tạo/băm `session_token` khách không thể đoán, kiểm tra quyền `CAN_BO_DAO_TAO` / `QUAN_TRI_VIEN`, và kiểm tra quyền WebSocket. |
| **Tạo mới** | `backend/ung_dung/live_chat/trung_tam_ws.py` | Quản lý kết nối WebSocket theo phiên & kênh quản trị, hỗ trợ phát sự kiện đa worker qua PostgreSQL `LISTEN/NOTIFY` (fallback in-process khi chạy test SQLite/đơn tiến trình). |
| **Tạo mới** | `backend/ung_dung/api/v1/live_chat.py` | Router `/api/v1/live-chat/*`: tạo phiên, hàng chờ, tiếp nhận nguyên tử (`rowcount == 1`), gửi/nhận tin nhắn chống spam/XSS, đóng phiên, tickets, heartbeat cán bộ và WebSocket endpoints. |
| **Chỉnh sửa** | `backend/ung_dung/chinh.py` | Gắn `live_chat_router` vào FastAPI app. |

### B. Frontend (React TypeScript + Tailwind)
| Trạng thái | Đường dẫn | Mục đích |
|---|---|---|
| **Chỉnh sửa** | `frontend/src/kieu_du_lieu/mo_hinh.ts` | Bổ sung TypeScript interfaces cho Live Chat & Tickets. |
| **Chỉnh sửa** | `frontend/src/dich_vu/dich_vu_api.ts` | Bổ sung Axios client (kèm JWT Bearer / `X-LiveChat-Token`) và WebSocket URL helper. |
| **Chỉnh sửa** | `frontend/src/thanh_phan/tro_ly_ao/ManHinhTroChuyen.tsx` & `DauHopThoai.tsx` | Bổ sung nút `"Gặp cán bộ tư vấn"`, trạng thái hàng chờ/offline trung thực, kết nối WebSocket tự động nối lại, phân biệt tin nhắn AI / Cán bộ / Hệ thống / Người dùng, lưu phiên vào `localStorage`, nút kết thúc phiên. |
| **Tạo mới** | `frontend/src/trang/BangDieuKhienCanBo.tsx` | Dashboard quản trị UTT (`/can-bo`, `/can-bo/login`) gồm đăng nhập JWT, 4 mục: Tổng quan, Live Chat realtime, Quản lý Tickets, và tái sử dụng `<QuanLyTaiLieu />` cho Kho tài liệu. |
| **Chỉnh sửa** | `frontend/src/UngDung.tsx` | Hỗ trợ điều hướng giữa `<TrangChu />` và `<BangDieuKhienCanBo />` (`/can-bo`, `/can-bo/login`) không làm vỡ trang chủ cũ. |

### C. Kiểm thử & Tài liệu bàn giao
| Trạng thái | Đường dẫn | Mục đích |
|---|---|---|
| **Tạo mới** | `backend/kiem_thu/kiem_thu_live_chat_e2e.py` | Kiểm thử 12+ tình huống E2E bắt buộc, bảo mật WebSocket, race condition 2 cán bộ cùng nhận 1 phiên, RBAC ticket, chống spam/XSS/injection và kiểm tra RAG cũ hoạt động bình thường. |
| **Tạo mới** | `docs/07-live-chat/LIVECHAT-ARCHITECTURE-AND-HANDOVER.md` | Tài liệu kiến trúc, API/WebSocket, thay đổi DB, kết quả test thực tế, hướng dẫn sử dụng và giới hạn còn lại. |

---

## 2. THAY ĐỔI DATABASE SCHEMA (CỘNG THÊM 100%, CÓ ROLLBACK)

- **Không `DROP`, không `TRUNCATE`, không sửa cấu trúc 29 bảng hiện có** (`phien_hoi_thoai`, `tin_nhan`, `kho_hoi_dap`, `tai_lieu` được giữ nguyên vẹn).
- **4 bảng mới cộng thêm:**
  1. `phien_ho_tro_truc_tiep`: lưu `ma_phien_ho_tro` (UUID PK), `phien_hoi_thoai_id` (FK -> `phien_hoi_thoai`), `ma_khach_truy_cap_hash` (SHA-256 của session token), `ma_hien_thi`, `ten_nguoi_yeu_cau`, `doi_tuong`, `chu_de_ho_tro`, `trang_thai` (`CHO_TIEP_NHAN`, `DANG_TU_VAN`, `DA_KET_THUC`, `DA_HUY`), `can_bo_phu_trach_id` (FK -> `nguoi_dung`), `nguoi_dong_phien`, các mốc thời gian.
  2. `tin_nhan_ho_tro`: lưu `ma_tin_nhan` (UUID PK), `phien_ho_tro_id` (FK -> `phien_ho_tro_truc_tiep` CASCADE), `client_msg_id` (UNIQUE cùng `phien_ho_tro_id` chống nhân đôi tin nhắn), `nguoi_gui_loai` (`NGUOI_DUNG`, `CAN_BO`, `TRO_LY_AI`, `HE_THONG`), `nguoi_gui_id` (FK -> `nguoi_dung`), `ten_nguoi_gui`, `noi_dung`, `thoi_gian_gui`.
  3. `ticket_ho_tro`: lưu `ma_ticket` (UUID PK), `ma_ticket_hien_thi` (UNIQUE), `phien_ho_tro_id` (FK -> `phien_ho_tro_truc_tiep`), `tieu_de`, `mo_ta`, `trang_thai` (`MOI`, `DANG_XU_LY`, `DA_GIAI_QUYET`, `DA_DONG`), `muc_do_uu_tien`, `can_bo_phu_trach_id` (FK -> `nguoi_dung`), `ghi_chu_noi_bo` (chỉ hiển thị cho cán bộ).
  4. `trang_thai_can_bo`: lưu `can_bo_id` (UUID PK FK -> `nguoi_dung`), `dang_truc_tuyen`, `lan_cuoi_hoat_dong` để phản ánh trung thực số cán bộ đang trực tuyến.
