# BÁO CÁO PHA 2C-D4b-1: HOÀN THIỆN XÁC MINH TỆP GỐC TỪ DB, TRUSTED RUNNER D4 VÀ KIỂM THỬ TOÀN TRÌNH TRÊN CỤM CÔ LẬP

- **Trạng thái cổng:** `READY_FOR_D4B2_APPROVAL` (D4b-1 hoàn tất 100%, ZERO thay đổi DDL/DML trên Staging `5435`, ZERO restart Backend `8001` / Frontend `5174`, chưa tạo `release_p2c_d4`)
- **Ngày hoàn tất:** 2026-12-14
- **Phạm vi thực hiện:** Chỉ tích hợp xác minh tệp PDF vật lý kết hợp `public.tep_tai_lieu` cho `1710/QĐ-ĐHCNGTVT`, hoàn thiện Trusted Runner D4 + bộ SQL Gate/Register/Undo + script ký tương tác, và kiểm thử toàn trình 4 cấu hình (`A`, `B`, `C`, `D`) trên PostgreSQL cô lập `127.0.0.1:5438`.

---

## 1. XÁC MINH BASELINE STAGING `5435` (READ-ONLY)

Staging `127.0.0.1:5435` (`utt_ai_assistant_staging`) hoàn toàn nguyên vẹn trước và sau toàn bộ quá trình chuẩn bị D4b-1:

| Hạng mục | Giá trị xác minh thực tế |
|---|---|
| Host / Port / Database | `127.0.0.1:5435` / `utt_ai_assistant_staging` |
| `system_identifier` | `7714358299993459420` |
| `kho_hoi_dap` | `150` (`128 CON_HIEU_LUC` / `22 CHO_RA_SOAT`) |
| `hoi_dap_nguon` | `175` |
| `tep_tai_lieu` | `0` |
| `STT 52` (`e26da540-1606-4030-bde2-1269a3b7f8dc`) | `CHO_RA_SOAT`, `2` liên kết |
| `STT 91` (`07185dd2-2d22-4869-91a7-ac3b06b21355`) | `CHO_RA_SOAT`, `0` liên kết |
| Dữ liệu hội thoại (`phien_hoi_thoai` / `tin_nhan` / `trich_dan_tin_nhan`) | `10984` / `22470` / `6111` |
| `audit_ops` (`approved_releases` / `consumed_approvals` / `audit_runs` / `audit_events`) | `4` / `4` / `4` / `4` |
| Backend `8001` (`http://127.0.0.1:8001/docs`) | Đang chạy ổn định (`HTTP 200`, không restart) |
| Frontend `5174` (`http://127.0.0.1:5174/`) | Đang chạy ổn định (`HTTP 200`, không restart) |
| Cổng cô lập `5438` hậu kiểm | `PORT_5438 = False` (đã dừng và dọn sạch cụm tạm) |

---

## 2. XÁC MINH TỆP PDF 1710 GỐC VÀ ĐƯỜNG DẪN THƯ MỤC `du_lieu/`

- **Tệp PDF vật lý thực tế:** `D:\UTT  CHATBOX\du_lieu\QUYET_DINH_1710_QD_DHCNGTVT.pdf` (nằm tại thư mục `du_lieu/` ở gốc repository, không phải `backend/du_lieu/`).
- **Kích thước byte:** `1021476` bytes
- **SHA-256:** `1e478b5b1f01365b5560d0fa93af31f71e72e2d1219a5cc95c81828aca802bab`
- **`tai_lieu_id`:** `437e269e-8acc-4cca-8973-aa1cdb9bf4d9`
- **`phien_ban_id`:** `0bfb5194-97e0-4e31-84d3-1deef5e75253` (`DA_XAC_MINH_HIEU_LUC`, `30` đoạn `doan_tai_lieu`, `da_xoa = FALSE`)

---

## 3. TÍCH HỢP XÁC MINH NGUỒN TỪ DATABASE VÀ TỆP VẬT LÝ

### 3.1. Module dùng chung `xac_minh_tep_goc.py`
Tệp mới: [xac_minh_tep_goc.py](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/xac_minh_tep_goc.py)

Hai chế độ vận hành đọc qua biến môi trường `CHE_DO_XAC_MINH_TEP_GOC` (hoặc `BAT_BUOC_TEP_GOC_TU_DB`):
1. **`CHUYEN_TIEP` (mặc định khi chưa bật cờ):**
   - Ưu tiên xác minh bản ghi `public.tep_tai_lieu` kết hợp tệp vật lý trong `du_lieu/`.
   - **Chỉ** khi `tep_tai_lieu` chưa có bản ghi nào cho `phien_ban_id` hợp lệ (`DA_XAC_MINH_HIEU_LUC` và `da_xoa = FALSE`) mới tham chiếu tập chuyển tiếp `SO_HIEU_CO_TEP_GOC_XAC_MINH = {"1710/QĐ-ĐHCNGTVT"}`.
   - Nếu đã có bản ghi `tep_tai_lieu` nhưng sai SHA-256 / sai kích thước / thiếu tệp / sai đường dẫn / hoặc lỗi đọc DB (`LOI_TRUY_VAN_DB`) -> **FAIL CLOSED** ngay cả trong `CHUYEN_TIEP`.
2. **`DB_ONLY` (khi `CHE_DO_XAC_MINH_TEP_GOC=DB_ONLY` hoặc `BAT_BUOC_TEP_GOC_TU_DB=True`):**
   - **Bỏ qua hoàn toàn** danh sách trắng hardcode `SO_HIEU_CO_TEP_GOC_XAC_MINH`.
   - Mọi nguồn tài liệu (Q&A và BM25/Hybrid) bắt buộc có đúng `1` bản ghi `tep_tai_lieu` gắn với `phien_ban_id` đang `DA_XAC_MINH_HIEU_LUC`, đường dẫn an toàn `^du_lieu/[A-Za-z0-9_./-]+$` (chặn null byte, backslash, ổ đĩa/đường dẫn tuyệt đối, `..`, symlink và Windows directory junction trỏ ra ngoài `du_lieu/`), khớp `st_size == kich_thuoc_bytes` và `hmac.compare_digest` SHA-256.
   - Bất kỳ thiếu sót hoặc lỗi nào đều trả `hop_le = False`, khiến cả cờ `da_xac_minh_tep_goc = False` lẫn tầng `BoDanhGiaCanCu` từ chối an toàn (`THIEU_CAN_CU`).

### 3.2. Các điểm tích hợp runtime đã cập nhật
- [dong_bo_chi_muc.py](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/quan_ly_phien_ban/dong_bo_chi_muc.py): Gọi `xac_minh_nhieu_phien_ban` khi nạp đoạn hiệu lực và gắn `co_tep_goc_xac_minh`, `nguon_xac_minh_tep_goc`, `ly_do_xac_minh_tep_goc` lên `ds_trang_chuan` (tự động bảo toàn qua `tach_dieu_khoan_lien_trang_trong_bo_nho`).
- [dieu_tuyen.py](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/api/v1/dieu_tuyen.py):
  - Trong `tim_kiem_kho_hoi_dap`: gọi `xac_minh_nhieu_phien_ban` theo `doan_goc.phien_ban_id` ở thời điểm truy vấn và gắn cờ lên cả Q&A lẫn `danh_sach_doan_nguon`.
  - Trong `_xay_dung_cac_trich_dan_qa`: truyền tiếp `phien_ban_id`, `co_tep_goc_xac_minh`, `nguon_xac_minh_tep_goc`, `ly_do_xac_minh_tep_goc`.
  - Dùng helper chung `_lam_tuoi_xac_minh_tep_goc_cac_doan` ở cả nhánh chuẩn lẫn nhánh đa ý định (`len(cac_ve_da_y_dinh) >= 2`) để kiểm tra lại DB + đĩa tại thời điểm truy vấn (không phụ thuộc cache chỉ mục RAM cũ).
- [ung_vien_rag.py](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/ung_vien_rag.py): Chuẩn hóa và bảo toàn cờ `phien_ban_id`, `co_tep_goc_xac_minh`, `nguon_xac_minh_tep_goc`, `ly_do_xac_minh_tep_goc` trên Q&A, đoạn BM25, `xay_dung_trich_dan_tu_ung_vien`, và `mo_rong_trich_dan_lien_trang`.
- [bo_danh_gia_can_cu.py](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/bo_danh_gia_can_cu.py): Enforce fail-closed trong chế độ `DB_ONLY` (và mọi lỗi toàn vẹn tệp/DB ở bất kỳ chế độ nào) cho cả nhánh BM25 (`danh_gia_can_cu` / `kiem_tra_muc_do_ho_tro`) lẫn nhánh Q&A (`kiem_tra_ung_vien_qa`).
- [cai_dat.py](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/cau_hinh/cai_dat.py): Khai báo `CHE_DO_XAC_MINH_TEP_GOC` (mặc định `"CHUYEN_TIEP"`) và `BAT_BUOC_TEP_GOC_TU_DB` (mặc định `False`).

---

## 4. ARTIFACT TRUSTED RUNNER D4, SQL GATE/REGISTER/UNDO VÀ CÔNG CỤ KÝ TƯƠNG TÁC

Runner V1/V2/P2/P2C-D2/P2C-D3 đã khóa được giữ nguyên 100% (`chay_artifact_sql_p2c_d3.py` SHA-256 = `dcf6c7bfd17d62a3f0301eae9ff670e1f770d45410dc905c5a851826b0845e6c`, `PHASE2C-DBA-D3-GATE.sql` SHA-256 = `e340f22d56534a76d5e5c68ca3d41eef382e1346f46942d2e5eadc6ab609ac7e`, `PHASE2C-D3-ACTIVATE-5QA.sql` SHA-256 = `d6a0a9f8d9df15681792ef6906907fd6a58037a790460332583fd4bda96ebe6d`).

| Thành phần | Đường dẫn | Kích thước (bytes) | SHA-256 |
|---|---|---|---|
| **Trusted Runner D4** | [chay_artifact_sql_p2c_d4.py](file:///D:/UTT%20%20CHATBOX/backend/cong_cu/chay_artifact_sql_p2c_d4.py) | `29109` | `40ca791afa8028e312278dbd2de77803a6cbbf9fa4ef0bae61ae955ed148ff7f` |
| **DBA Gate D4** | [PHASE2C-DBA-D4-GATE.sql](file:///D:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/PHASE2C-DBA-D4-GATE.sql) | `16247` | `796e294aabd6e80f6903e5f51fbb564d5b8a315f922ac6be70cd6ef63bf94847` |
| **SQL Register 1710** | [PHASE2C-D4-REGISTER-1710.sql](file:///D:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/PHASE2C-D4-REGISTER-1710.sql) | `5533` | `774d81634b00f7dcb48893305a75339583c3f9fded07d4f4e4c0ac06b5c979a9` |
| **SQL Targeted Undo D4** | [PHASE2C-D4-TARGETED-UNDO.sql](file:///D:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/PHASE2C-D4-TARGETED-UNDO.sql) | `2858` | `a8cddf2853acca276a8ffb0f1b27c23e95f6a1bbcfae4312d1543bc737e42bbf` |
| **Script ký tương tác (ngoài repo)** | `E:\UTT_Approver_Vault\p2c_d4_ky_manifest_tuong_tac.ps1` | `10502` | `e69c75c51e4a22ed055e768c8351c9bad6021463b555b01c50f3e49c49bb1b5f` |
| **Shortcut Desktop** | `C:\Users\Admin\OneDrive\Desktop\UTT_P2C_D4_KY_MANIFEST.lnk` | N/A | Chưa chạy (`release_p2c_d4` chưa tồn tại) |

Hằng số phạm vi đã khóa trong Runner D4:
- `PINNED_1710_SCOPE_SHA256 = 3feee57b48b8c530d9c753e9da7856265e645182d085aa54101c1b832a0c9526`
- `PINNED_PDF_1710_SHA256 = 1e478b5b1f01365b5560d0fa93af31f71e72e2d1219a5cc95c81828aca802bab`

### Bảng băm toàn bộ tệp mã nguồn & kiểm thử đã tạo/cập nhật

| Tệp | Kích thước (bytes) | SHA-256 |
|---|---|---|
| [xac_minh_tep_goc.py](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/xac_minh_tep_goc.py) | `20265` | `ee76772308d4ac8d95182d4dc586296ebe0b3727e9ef30b8bbf08aa3dee0463f` |
| [ung_vien_rag.py](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/ung_vien_rag.py) | `14300` | `973c24ae9f36e5b5a8f19519b82196b258a1b8049560c0b3e35b3bf91722110d` |
| [dong_bo_chi_muc.py](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/quan_ly_phien_ban/dong_bo_chi_muc.py) | `22865` | `987ce53bdcd4da73f075f8a4331f06ac06b2cb0184ec99c808af1c4765a1a5c5` |
| [dieu_tuyen.py](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/api/v1/dieu_tuyen.py) | `108052` | `fb0d65f0dfe679088339892f2ccad98ee606c041c47fa3cdb9f4b7a943c436e9` |
| [bo_danh_gia_can_cu.py](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/bo_danh_gia_can_cu.py) | `68760` | `efea0ec811f822cd399009c26f074fbe9eedeaefb962d1b53fea624ff43be595` |
| [cai_dat.py](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/cau_hinh/cai_dat.py) | `6794` | `9a570b6046f7fc1218c4c20c65457266f2e1fe904af931d9956559ed88798ec1` |
| [test_pha2b_p1_guard_fixes.py](file:///D:/UTT%20%20CHATBOX/backend/kiem_thu/test_pha2b_p1_guard_fixes.py) | `16974` | `42d1b7d30d6603a15ae38938035ceb103f90cbd02c4e1368c4b8d42f4cfc0be8` |
| [test_boost_root_cause_fixes.py](file:///D:/UTT%20%20CHATBOX/backend/kiem_thu/test_boost_root_cause_fixes.py) | `22724` | `91f916f5e096a9f19195a29b5e42d7554b2be230fd8d453178d1d0180dba1976` |
| [test_pha2c_d4_db_only_source_verification.py](file:///D:/UTT%20%20CHATBOX/backend/kiem_thu/test_pha2c_d4_db_only_source_verification.py) | `14696` | `488712304ed37d99bbb120e85750655a67ab446adb7eb0636464f5d400ad5eba` |

---

## 5. KẾT QUẢ KIỂM THỬ TOÀN TRÌNH TRÊN POSTGRESQL CÔ LẬP `127.0.0.1:5438`

Cụm PostgreSQL cô lập `5438` được khôi phục từ bản `pg_dump -Fc` READ-ONLY của Staging `5435` (`sysid = 7719021129037721836`, baseline `150` Q&A = `128/22`, `175` liên kết, `tep_tai_lieu = 0`).

1. **DBA Gate D4 & Bảo vệ Trigger (`plpgsql.check_asserts = off`):**
   - `PHASE2C-DBA-D4-GATE.sql` COMMIT thành công trên `5438`.
   - `utt_migrator` tự ý `INSERT INTO public.tep_tai_lieu` ngoài giao dịch phê duyệt (khi tắt `check_asserts`): bị chặn bởi `ABORT_D4_UNAPPROVED_TEP_DML`.
   - `utt_app_runtime` thử ghi `public.tep_tai_lieu`: bị chặn bởi `permission denied`.
   - Thử thay đổi `1` byte trên `PHASE2C-D4-REGISTER-1710.sql` sau khi ký (bằng khóa test tạm): Runner D4 chặn trước `psql` với `ABORT_RUNNER_SQL_TAMPER_DETECTED`.
2. **Thực thi `PHASE2C-D4-REGISTER-1710.sql` bằng khóa test tạm trên `5438`:**
   - Thành công (`approval_id = e39a553f-43f3-4902-9046-e2de269dfee6`, `run_id = 7a8b7079-9728-4ff9-9ea5-e36a2c949cdd`).
   - Sau giao dịch: `tep_tai_lieu = 1` (`0bfb5194-...` | `1e478b5b...` | `1021476`), `audit_created_files = 1`, `audit_runs = 5`, `audit_events = 5`, `150` Q&A giữ nguyên `128/22` và `175` liên kết.
3. **Config B (`tep_tai_lieu = 1`, `CHE_DO_XAC_MINH_TEP_GOC=DB_ONLY`):**
   - **Pytest đầy đủ (`68` ca hồi quy + `5` ca mới D4):** `73 passed, 6 warnings in 56.26s` (0 failed, 0 skipped — sau lần sửa mã cuối cùng).
   - **Kiểm tra toàn bộ 29 tài liệu trong `DB_ONLY`:** chỉ duy nhất `1` phiên bản `1710/QĐ-ĐHCNGTVT` (`0bfb5194-...`) vượt qua (`DB_PHYSICAL`); toàn bộ `28` văn bản còn lại bị chặn (`ALL_DOCS_DB_ONLY_CHECK=PASS (total=29, verified_1710=1, blocked_others=28)`).
   - **25 biến thể phạm vi trong `DB_ONLY`:** `10/10` dương tính (`1710`, gồm `K75+` và 2 ca `CHUYEN_SANG_TU_XA` theo `Điều 11/16`) trả `DA_TRA_LOI` với `da_xac_minh_tep_goc = True`; `15/15` âm tính (`K73`, `K74`, `MSV 73/74`, `SO_SANH`, `AP_DUNG_HE_TU_XA`, rủi ro/chưa xác minh) trả `THIEU_CAN_CU`.
4. **Config C (Các ca âm tính `DB_ONLY` fail-closed):**
   - Trong [test_pha2c_d4_db_only_source_verification.py](file:///D:/UTT%20%20CHATBOX/backend/kiem_thu/test_pha2c_d4_db_only_source_verification.py) và chạy trực tiếp trên `5438`: thiếu bản ghi `tep_tai_lieu`, sai 1 byte tệp vật lý (`SHA256_TEP_KHONG_KHOP`), sai hash trong DB, thiếu file vật lý (`TEP_VAT_LY_KHONG_TON_TAI`), sai `phien_ban_id` (`TEP_SAI_PHIEN_BAN_ID`), phiên bản `CHO_RA_SOAT` / `da_xoa=True` (`PHIEN_BAN_KHONG_HIEU_LUC_HOAC_DA_XOA`), đường dẫn tuyệt đối / `..` / backslash / null byte, Windows junction (`mklink /J`) và symlink trỏ ra ngoài `du_lieu/`, cùng lỗi đọc DB (`LOI_TRUY_VAN_DB`) -> **100% bị chặn fail-closed** (`THIEU_CAN_CU`, `da_xac_minh_tep_goc = False`).
5. **Config D (`PHASE2C-D4-TARGETED-UNDO.sql` trên `5438`):**
   - Thực thi qua Runner D4 với `target_run_id = 7a8b7079-9728-4ff9-9ea5-e36a2c949cdd` -> thành công (`approval_id = 47784199-60f1-4f64-89e4-c1faa79cf154`).
   - Sau Undo: `tep_tai_lieu = 0`, `150` Q&A (`128/22`), `175` liên kết, `approved_releases = 6`, `consumed_approvals = 6`, `audit_events` có `1` bản ghi `UNDO`.
   - Dưới `DB_ONLY` sau Undo: câu hỏi `1710` bị chặn ngay lập tức (`THIEU_CAN_CU`).
   - Dưới `CHUYEN_TIEP` sau Undo (cấu hình thực tế của Staging trước khi chạy D4b-2): `73 passed, 6 warnings in 49.74s` (0 failed, 0 skipped — sau lần sửa mã cuối cùng).

---

## 6. KẾ HOẠCH CHUYỂN ĐỔI AN TOÀN CHO PHA D4b-2 (CHƯA THỰC THI)

1. **Bước 0 — Backup mới pre-D4 trên Staging `5435`:**
   - Hiện tại backup mới nhất dưới `D:\UTT  CHATBOX\backups\` là `staging_p2c_post_d2b_20261213_2334` (trước khi kích hoạt 5 Q&A D3). Do đó khi bước vào D4b-2, tạo thư mục checkpoint mới (ví dụ `D:\UTT  CHATBOX\backups\staging_p2c_pre_d4_20261214`), chạy `pg_dump -Fc` + `pg_dumpall --globals-only`, ghi `SHA256SUMS` và khôi phục kiểm chứng trên cổng `5438` đủ `150` (`128/22`), `175` liên kết, `tep_tai_lieu = 0`, `audit_ops = 4/4/4/4`.
2. **Bước 1 — Chủ dự án tự ký manifest D4:**
   - Nhấp đúp shortcut `C:\Users\Admin\OneDrive\Desktop\UTT_P2C_D4_KY_MANIFEST.lnk` để tự nhập passphrase khóa riêng RSA-2048 (`E:\UTT_Approver_Vault\utt_owner_rsa2048_enc.pem`) và sinh bộ `E:\UTT_Approver_Vault\release_p2c_d4\` (`PHASE2C_D4_REGISTER_1710.manifest.json`, `.sig`, `dba_register_p2c_d4_1710.sql`) có hiệu lực `1800` giây.
   - Bàn giao kết quả `KY_MANIFEST_P2C_D4: PASS` để phê duyệt riêng bước D4b-2.
3. **Bước 2 — Triển khai D4b-2 (chỉ khi có phê duyệt D4b-2):**
   - Áp dụng `PHASE2C-DBA-D4-GATE.sql` bằng `utt_dba_breakglass` trên `5435`.
   - Đăng ký `dba_register_p2c_d4_1710.sql` (`approved_releases`).
   - Thực thi `PHASE2C-D4-REGISTER-1710.sql` qua `chay_artifact_sql_p2c_d4.py verify-and-exec` với `utt_migrator`.
   - Kiểm tra hậu giao dịch: `tep_tai_lieu = 1`, `150` Q&A (`128/22`), `175` liên kết, `STT 52`/`STT 91` không đổi.
4. **Bước 3 — Chuyển đổi Backend `8001` sang `CHE_DO_XAC_MINH_TEP_GOC=DB_ONLY` (khi được duyệt restart):**
   - Trong bước D4b-2/cutover, khởi động lại Backend `8001` giữ nguyên `BAT_LLM=False`, `FAISS_ACTIVE=False`, `DONG_BANG_KHO_TRI_THUC=True`, `CHE_DO_CHIA_DOAN_BO_NHO=DIEU_KHOAN_LIEN_TRANG`, `BAT_SUBCHUNK_DIEU=False` và bổ sung `CHE_DO_XAC_MINH_TEP_GOC=DB_ONLY`.
   - Smoke test HTTP + kiểm tra phản hồi `1710` (`da_xac_minh_tep_goc=True`) và `28` văn bản chưa đăng ký (`THIEU_CAN_CU`).
5. **Phương án quay lui (Rollback):**
   - Nếu có lỗi hậu đăng ký `tep_tai_lieu`: ký và chạy `PHASE2C-D4-TARGETED-UNDO.sql` theo `run_id` của giao dịch `PHASE2C_REGISTER_1710_PDF` (đưa `tep_tai_lieu` về `0`), đặt `CHE_DO_XAC_MINH_TEP_GOC=CHUYEN_TIEP`, hoặc khôi phục bản `pg_dump -Fc` pre-D4 nếu cần quay lui toàn phần schema.
