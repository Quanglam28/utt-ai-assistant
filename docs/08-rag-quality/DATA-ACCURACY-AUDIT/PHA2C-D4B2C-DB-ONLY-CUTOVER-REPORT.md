# BÁO CÁO PHA 2C-D4b-2c: CHUYỂN BACKEND STAGING SANG XÁC MINH PDF GỐC `DB_ONLY`

- **Trạng thái:** `PASS`
- **Ngày chuyển đổi:** 2026-12-14
- **Tiến trình Backend Staging đang chạy:** `PID = 41548` (`http://127.0.0.1:8001`), đang vận hành với `CHE_DO_XAC_MINH_TEP_GOC=DB_ONLY` và `BAT_BUOC_TEP_GOC_TU_DB=True`.

---

## 1. CẤU HÌNH HIỆU LỰC TRONG TIẾN TRÌNH BACKEND `8001` (`PID 41548`)

Kiểm tra trực tiếp khối biến môi trường (PEB) bên trong tiến trình `PID 41548` đang lắng nghe trên `127.0.0.1:8001`:
- `MOI_TRUONG = staging`
- `BAT_BUOC_MUC_TIEU_STAGING = True`
- `CSDL_MAY_CHU = 127.0.0.1`, `CSDL_CONG = 5435`, `CSDL_TEN = utt_ai_assistant_staging`, `CSDL_NGUOI_DUNG = utt_app_runtime`
- `CHE_DO_XAC_MINH_TEP_GOC = DB_ONLY`
- `BAT_BUOC_TEP_GOC_TU_DB = True`
- `BAT_LLM = False`
- `FAISS_ACTIVE = False`
- `DONG_BANG_KHO_TRI_THUC = True`
- `CHE_DO_CHIA_DOAN_BO_NHO = DIEU_KHOAN_LIEN_TRANG`
- `BAT_SUBCHUNK_DIEU = False`
- `WS_ALLOWED_ORIGINS = http://127.0.0.1:5174,http://localhost:5174`

(Lưu ý: các tệp `backend/.env` và `.env` gốc chỉ dùng cho cấu hình `phat_trien`; bản chụp cấu hình `PID 41976` trước chuyển đổi được lưu không mật khẩu tại `scratch\d4b2c_pre_cutover_backup\pre_cutover_8001_snapshot.json`.)

Kiểm tra dịch vụ HTTP & log khởi động:
- `GET http://127.0.0.1:8001/` -> `HTTP 200`
- `GET http://127.0.0.1:8001/docs` -> `HTTP 200`
- `GET http://127.0.0.1:5174/` -> `HTTP 200`
- Log khởi động `task-17125.log`: nạp sạch chỉ mục, `Uvicorn running on http://127.0.0.1:8001`, không có traceback.

---

## 2. ĐỐI SOÁT SHA-256 CÁC MODULE RUNTIME (NGUYÊN VẸN 100%)

| Module | SHA-256 |
|---|---|
| [xac_minh_tep_goc.py](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/xac_minh_tep_goc.py) | `ee76772308d4ac8d95182d4dc586296ebe0b3727e9ef30b8bbf08aa3dee0463f` |
| [ung_vien_rag.py](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/ung_vien_rag.py) | `973c24ae9f36e5b5a8f19519b82196b258a1b8049560c0b3e35b3bf91722110d` |
| [dong_bo_chi_muc.py](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/quan_ly_phien_ban/dong_bo_chi_muc.py) | `987ce53bdcd4da73f075f8a4331f06ac06b2cb0184ec99c808af1c4765a1a5c5` |
| [dieu_tuyen.py](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/api/v1/dieu_tuyen.py) | `fb0d65f0dfe679088339892f2ccad98ee606c041c47fa3cdb9f4b7a943c436e9` |
| [bo_danh_gia_can_cu.py](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/bo_danh_gia_can_cu.py) | `efea0ec811f822cd399009c26f074fbe9eedeaefb962d1b53fea624ff43be595` |
| [cai_dat.py](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/cau_hinh/cai_dat.py) | `9a570b6046f7fc1218c4c20c65457266f2e1fe904af931d9956559ed88798ec1` |

---

## 3. XÁC MINH `DB_PHYSICAL` CHO PDF `1710` & BẢO VỆ `28` TÀI LIỆU KHÁC

- Tiền kiểm & đối soát DB + ổ đĩa cho `1710/QĐ-ĐHCNGTVT`:
  - `ma_tep = b526b5f3-79d3-44e9-8718-f23281901d9b`, `phien_ban_id = 0bfb5194-97e0-4e31-84d3-1deef5e75253` (`DA_XAC_MINH_HIEU_LUC`), `du_lieu/QUYET_DINH_1710_QD_DHCNGTVT.pdf`, `1021476` bytes, SHA-256 `1e478b5b1f01365b5560d0fa93af31f71e72e2d1219a5cc95c81828aca802bab`, `run_id = 1c7d9204-e7bf-4e79-82d4-eaaf97cad4d8`.
  - Kết quả `xac_minh_tep_goc_theo_phien_ban(..., che_do='DB_ONLY')`: `hop_le = True`, `nguon_xac_minh = DB_PHYSICAL`, `ly_do = XAC_MINH_TEP_GOC_DB_THANH_CONG`.
- Toàn bộ `29` phiên bản trong DB dưới `DB_ONLY`: chỉ `1/29` (`1710/QĐ-ĐHCNGTVT`) đạt `DB_PHYSICAL`, toàn bộ `28/28` tài liệu còn lại bị chặn (`ALL_29_DOCS_CHECK=OK (1 DB_PHYSICAL, 28 blocked)`).

---

## 4. KẾT QUẢ E2E MỤC 6, `25/25` PHẠM VI & `73/73` PYTEST (`DB_ONLY`)

Thực thi qua Savepoint Rollback trực tiếp trên Staging `5435` dưới `CHE_DO_XAC_MINH_TEP_GOC=DB_ONLY`, `BAT_BUOC_TEP_GOC_TU_DB=True`, `UTT_TEST_RELEASE_STAGE=P2C_D3_5QA`:
- **5/5 Q&A D3 (`STT 71, 73, 74, 109, 138`):** trả `DA_TRA_LOI` cho `K75+` với `co_tep_goc_xac_minh = True`, `nguon_xac_minh_tep_goc = DB_PHYSICAL`, trích dẫn `1710/QĐ-ĐHCNGTVT` (`SECTION_6A_5OF5_QA_DB_PHYSICAL=PASS`).
- **BM25 (thủ tục bảo lưu):** chuyển nhánh BM25, trả `DA_TRA_LOI` đủ `tối thiểu 01 học kỳ`, `02 tuần`, `04 tuần`, trích dẫn trang `25` của `1710/QĐ-ĐHCNGTVT` với `da_xac_minh_tep_goc = True` (`SECTION_6B_BM25_PROCEDURE=PASS`).
- **Multi-intent (cảnh báo học tập + bảo lưu):** trả đủ các ý (`50%`, `24`, `04 lần`, `02 lần`), trích dẫn trang `3, 22, 25`, `da_xac_minh_tep_goc = True` (`SECTION_6C_MULTI_INTENT=PASS`).
- **`25/25` biến thể phạm vi (`SCOPE_25_OF_25=PASS`):** `10/10` dương tính (`1710`, gồm `K75+` và 2 ca `CHUYEN_SANG_TU_XA`) trả `DA_TRA_LOI` kèm `da_xac_minh_tep_goc = True`; `15/15` âm tính (`K73/K74`, `73DCHT...`, `74DCHT...`, `SO_SANH`, `AP_DUNG_HE_TU_XA`, STT 91 K74, rủi ro/chưa xác minh) trả `THIEU_CAN_CU`.
- **Bảo vệ `NOI_BO_CAN_BO`, `STT 52`, `STT 91` (`NOI_BO_STT52_STT91_GUARDS=PASS`):** `NOI_BO_CAN_BO` không rò rỉ với `SINH_VIEN`; `STT 52` giữ `CHO_RA_SOAT` (`2` nguồn) và trả `THIEU_CAN_CU`; `STT 91` giữ `CHO_RA_SOAT` (`0` nguồn, `None` khỏi chỉ mục Q&A).
- **Pytest đầy đủ:** **`73 passed, 6 warnings in 53.78s`** (`0 failed, 0 skipped`; toàn bộ 6 cảnh báo là cảnh báo `PydanticDeprecatedSince20` class-based `config` của Pydantic v2, cùng 1 cảnh báo `pytest_asyncio` loop scope — không phải lỗi bảo mật, DB hay xác minh nguồn).

---

## 5. XÁC NHẬN KHÔNG GHI DỮ LIỆU STAGING HẬU CHUYỂN ĐỔI

- `kho_hoi_dap = 150` (`128 CON_HIEU_LUC` / `22 CHO_RA_SOAT`)
- `hoi_dap_nguon = 175`
- `tep_tai_lieu = 1`
- `audit_ops`: `approved_releases = 5`, `consumed_approvals = 5`, `audit_runs = 5`, `audit_events = 5`, `audit_created_files = 1`
- Hội thoại giữ nguyên `10984` `phien_hoi_thoai` / `22470` `tin_nhan` / `6111` `trich_dan_tin_nhan` (`0` dữ liệu thử nghiệm phát sinh, `0` DDL/DML, `0` approval mới).
- Backend `8001` (`PID 41548`) hiện đang vận hành ổn định ở chế độ **`DB_ONLY`**.
