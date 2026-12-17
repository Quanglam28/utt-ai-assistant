# UTT AI Assistant — Bản Kiểm kê & Khóa Bằng chứng Live Chat (SHA-256)

- **Ngày khóa bằng chứng**: `2026-12-02`
- **Trạng thái**:
  - **Live Chat**: `PASS` trên môi trường **PostgreSQL 16.16 Staging** (`127.0.0.1:5435`, 33 bảng).
  - **STEP 5 RAG**: Giữ nguyên `CONDITIONAL PASS` (không sửa số liệu đã đóng băng).
  - **Triển khai Production**: Chưa triển khai.

---

## 1. Bảng Kiểm kê Tệp Bằng chứng & Mã băm SHA-256

| STT | Tệp bằng chứng | Kích thước (bytes) | SHA-256 |
| :--- | :--- | ---: | :--- |
| 1 | `docs/07-live-chat/LIVECHAT-INTEGRATION-ACCEPTANCE.md` | 9415 | `00C82E612FC0FCF9D65419CAB3F634848FED5A20E6D6095812C294249F7E4232` |
| 2 | `docs/07-live-chat/LIVECHAT-ARCHITECTURE-AND-HANDOVER.md` | 8895 | `0D7DDB9B0B6D61F3CBD6DF02D2B6FD9A5904B66796407D3474487B0AF9CCCEE4` |
| 3 | `docs/07-live-chat/LIVECHAT-IMPLEMENTATION-PLAN.md` | 5517 | `334DE5876EE21BF782712D5AD8B721D1DB4AD361D66D354361BDD7E61BAE9AE7` |
| 4 | `docs/07-live-chat/evidence/browser_test_log.json` | 14472 | `E2702B3BBBEF26C24ED5D36887CDA0CA27C35ED005879C77864C8E1B52E135BE` |
| 5 | `docs/07-live-chat/evidence/01_can_bo_login_desktop.png` | 24684 | `0769750BB4BC5736B7126786BBC9ED97D173170AEA04C4C26960813028D08917` |
| 6 | `docs/07-live-chat/evidence/02_sinh_vien_cho_tiep_nhan_desktop.png` | 820889 | `57B77755068C637891AAAF224D279BE057565ED9148D757A6021349E4DAFDFB8` |
| 7 | `docs/07-live-chat/evidence/03_can_bo_live_chat_desktop.png` | 75996 | `AB332065DDF9471C7A4872845B9F06FDFBD4EB61868A23AAB8799BDD9A3DA52A` |
| 8 | `docs/07-live-chat/evidence/04_sinh_vien_live_chat_desktop.png` | 833120 | `EDBB96D18737279D105FA4CE8B7E087B304903A4148C065112A92DA1C41A5637` |
| 9 | `docs/07-live-chat/evidence/05_sinh_vien_da_dong_desktop.png` | 835746 | `2321D5B55BA950D1CD2F379CC49929267AEAEEFFB528CCFE96E563C6D8826F2A` |
| 10 | `docs/07-live-chat/evidence/06_can_bo_tickets_desktop.png` | 92420 | `BB9E7518A61B728841201B287EAFC1CE32BB21FF22911AA81D3AE5489EC169B8` |
| 11 | `docs/07-live-chat/evidence/07_can_bo_tong_quan_desktop.png` | 39441 | `25894E3B44F7988FA539290D5C9383764959AA8DE2E31A9A8A7A3F4940C3D810` |
| 12 | `docs/07-live-chat/evidence/08_sinh_vien_ai_chat_sau_live_chat.png` | 561822 | `B4F8D68A22D3DC6B0AE9D6FF453E44DB3E70B3B35655E0007BD5BA67EB20E333` |
| 13 | `docs/07-live-chat/evidence/09_sinh_vien_mobile.png` | 95984 | `3D3EBEB7A367692DA3DF02F2465E160E186E5CBF72FA2649F4386B668056C894` |
| 14 | `docs/07-live-chat/evidence/10_can_bo_mobile.png` | 47016 | `1B9926DC8B695C91489325D6376DC5F8EBDA4D806FC2CD0411131856EF7E966B` |

---

## 2. Kết quả Kiểm thử Đã Khóa

- **Kiểm thử Trình duyệt Hai Ngữ cảnh (`kiem_thu_trinh_duyet_live_chat.py`)**: **8/8 bước PASS**, `PAGE_ERRORS: 0`, `WS_URLS_CHECKED: 7` (không truyền token qua URL).
- **Kiểm thử E2E Backend (`kiem_thu_live_chat_e2e.py`)**: **6/6 PASS** (`1.447s`).
- **Kiểm thử Đa Worker PostgreSQL (`kiem_thu_multi_worker_pg.py`)**: **PASS** (`MULTI_WORKER_PG_ACTIVE`, `[200, 409]` tiếp nhận đồng thời, `429` chống spam phân tán, tự phục hồi `LISTEN/NOTIFY` sau `2.5s`).
- **Migration PostgreSQL 16.16 Staging**: `29 -> 33` bảng (`002_live_chat_additive.sql`), backup `pg_dump -Fc` (`55,374 bytes`, `29` mục `TABLE DATA`), `PK=4`, `FK=7`, `UNIQUE uq_livechat_client_msg=1`.
- **Frontend Build (`npm run build`)**: **PASS** (`8.45s`, `1655` modules).
- **FAISS Adapter Regression (`kiem_thu_faiss_adapter.py`)**: **5/5 PASS** (`0.027s`).

---

## 3. Danh sách Tệp Mã nguồn Đã Tạo / Thay đổi cho Live Chat

### Backend
- `backend/ung_dung/co_so_du_lieu/migrations/002_live_chat_additive.sql`
- `backend/ung_dung/co_so_du_lieu/migrations/002_live_chat_rollback.sql`
- `backend/ung_dung/mo_hinh/csdl.py`
- `backend/ung_dung/luoc_do/khuon_mau.py`
- `backend/ung_dung/tien_ich/bao_mat.py`
- `backend/ung_dung/live_chat/__init__.py`
- `backend/ung_dung/live_chat/trung_tam_ws.py`
- `backend/ung_dung/api/v1/live_chat.py`
- `backend/ung_dung/chinh.py`
- `backend/kiem_thu/kiem_thu_live_chat_e2e.py`
- `backend/kiem_thu/kiem_thu_multi_worker_pg.py`
- `backend/kiem_thu/kiem_thu_trinh_duyet_live_chat.py`

### Frontend
- `frontend/src/kieu_du_lieu/mo_hinh.ts`
- `frontend/src/dich_vu/dich_vu_api.ts`
- `frontend/src/thanh_phan/tro_ly_ao/HopThoaiTroLyAo.tsx`
- `frontend/src/thanh_phan/tro_ly_ao/ManHinhTroChuyen.tsx`
- `frontend/src/trang/BangDieuKhienCanBo.tsx`
- `frontend/src/UngDung.tsx`
