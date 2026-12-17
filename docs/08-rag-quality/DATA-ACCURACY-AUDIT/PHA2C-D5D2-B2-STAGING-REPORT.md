# BÁO CÁO TRIỂN KHAI STAGING — PHA 2C-D5d-2 (GÓI B2 NGUỒN 512)

**Trạng thái tổng thể:** `PASS` (COMMIT thành công trên PostgreSQL Staging `127.0.0.1:5435`, hậu kiểm toàn diện PASS, không ghi dữ liệu hội thoại thử nghiệm).

---

## 1. Môi trường & Dịch vụ Staging sau triển khai

| Thành phần | Giá trị xác minh | Ghi chú |
|---|---|---|
| PostgreSQL Staging | `127.0.0.1:5435`, DB `utt_ai_assistant_staging` | `system_identifier = 7714358299993459420`, PID `78596` |
| Backend FastAPI Staging | `http://127.0.0.1:8001` | PID mới `79340` (sau Apply), HTTP `200` tại `/` và `/openapi.json`; đồng bộ `119` đoạn văn bản vào RAM BM25 (`utt_app_runtime`, `DB_ONLY`, `BAT_BUOC_TEP_GOC_TU_DB=True`, `BAT_LLM=False`, `FAISS_ACTIVE=False`, `DONG_BANG_KHO_TRI_THUC=True`, `CHE_DO_CHIA_DOAN_BO_NHO=DIEU_KHOAN_LIEN_TRANG`, `BAT_SUBCHUNK_DIEU=False`) |
| Frontend Vite Staging | `http://127.0.0.1:5174` | PID `80016`, `VITE_API_URL=http://127.0.0.1:8001`, HTTP `200` |
| Production `5432` & Docker `5433` | Không tác động | Giữ nguyên |

---

## 2. Backup Checkpoint Pre-D5d-2 & Restore Test Cô lập (`5438`)

Thư mục backup: [staging_p2c_pre_d5d2_20261215_214741](file:///D:/UTT%20%20CHATBOX/backups/staging_p2c_pre_d5d2_20261215_214741)

| Tệp | Kích thước (bytes) | SHA-256 | Kết quả |
|---|---:|---|---|
| [utt_ai_assistant_staging_pre_d5d2.dump](file:///D:/UTT%20%20CHATBOX/backups/staging_p2c_pre_d5d2_20261215_214741/utt_ai_assistant_staging_pre_d5d2.dump) | `3,306,424` | `c25225a1ef5ebaf92e1f2034d13582af881958569c740ffac6e8884103c61a27` | `pg_dump` exit `0`; `pg_restore --exit-on-error` trên `5438` exit `0` (`qa=(150, 128, 22)`, `tl=30`, `tep=2`, `hdn=183`, `conv=(10984, 22470, 6111)`) |
| [globals_no_passwords.sql](file:///D:/UTT%20%20CHATBOX/backups/staging_p2c_pre_d5d2_20261215_214741/globals_no_passwords.sql) | `1,241` | `a218736a28019ec126faaee5c78f4ab76bb3b56ef6bfd9202d3eaf0386366e9e` | `pg_dumpall` exit `0` |
| [metadata_pre_d5d2.json](file:///D:/UTT%20%20CHATBOX/backups/staging_p2c_pre_d5d2_20261215_214741/metadata_pre_d5d2.json) | `1,261` | `4d2f7e7637c37e88df95712c1a0c7856a5cfa05291666174debc613ed752dd6a` | Hợp lệ |

---

## 3. Khóa Artifact & DBA Gate D5d-2

Toàn bộ artifact giữ nguyên 100% byte sau triển khai:

| Artifact | Kích thước (bytes) | SHA-256 |
|---|---:|---|
| [PHASE2C-DBA-D5D2-GATE.sql](file:///D:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/PHASE2C-DBA-D5D2-GATE.sql) | `38,892` | `15f3fc5709ae1167d81a2babafaca35c03ae7ba7de4de30578f1dddf15d4699d` |
| [PHASE2C-D5D2-B2-APPLY-DRAFT.sql](file:///D:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/PHASE2C-D5D2-B2-APPLY-DRAFT.sql) | `6,622` | `ac50da11865c871a13fd8a4c914c24ddfa2c286a829b6d8bb4af566eff2e1d62` |
| [PHASE2C-D5D2-B2-TARGETED-UNDO-DRAFT.sql](file:///D:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/PHASE2C-D5D2-B2-TARGETED-UNDO-DRAFT.sql) | `3,860` | `5a3d9ff654e84cd8a8c9b81c3441a980fd7d3944e48e3eff303d18ec4df99928` |
| [chay_artifact_sql_p2c_d5d2.py](file:///D:/UTT%20%20CHATBOX/backend/cong_cu/chay_artifact_sql_p2c_d5d2.py) | `25,487` | `5446036a9202fd784f8ea008c0e02092a693d771ccc3aa8ddba15036d06b5d66` |
| [conftest.py](file:///D:/UTT%20%20CHATBOX/backend/kiem_thu/conftest.py) | `8,559` | `b79a03b1009e416483074a177d9429a38329c3c6344c0e3705d673065ee94524` |

- **Áp dụng DBA Gate D5d-2:** `GATE_D5D2_STAGING_EXIT = 0` (`COMMIT`, `sec_fns = 14`, `trgs = 51`).

---

## 4. Xác minh Chữ ký RSA-2048, Đăng ký Approval & Thực thi Apply D5d-2

- **Vị trí Vault mới (sau gộp ổ E: vào D:):** `D:\Ổ e cũ\UTT_Approver_Vault\`
- **Khóa công khai:** [utt_owner_rsa2048_public.pem](file:///D:/%E1%BB%94%20e%20c%C5%A9/UTT_Approver_Vault/utt_owner_rsa2048_public.pem) (`key_id = UTT-OWNER-RSA2048-2026`, `pubkey_sha256 = 1e363f2a17e39fd8d2c637c77db6215cb3d4af83d77daadc1d6abc5a25f6184d`). Không đọc khóa riêng mã hóa hay passphrase.
- **Manifest & Chữ ký mới (`release_p2c_d5d2`):**
  - [PHASE2C_D5D2_B2_APPLY.manifest.json](file:///D:/%E1%BB%94%20e%20c%C5%A9/UTT_Approver_Vault/release_p2c_d5d2/PHASE2C_D5D2_B2_APPLY.manifest.json) (`882` bytes, SHA-256 `81c329ab2d887c2f3b99e62485df55dcbd79bdeb995ba75d78316283823f5f24`, `issued_at_epoch = 1797425558`, `expires_at_epoch = 1797427358`).
  - [PHASE2C_D5D2_B2_APPLY.manifest.sig](file:///D:/%E1%BB%94%20e%20c%C5%A9/UTT_Approver_Vault/release_p2c_d5d2/PHASE2C_D5D2_B2_APPLY.manifest.sig) (`256` bytes, SHA-256 `2e02ed3d2edfe4504a9a8e5c49f86b0c62002cae490711086d9b004dea5c5bef`).
  - [dba_register_p2c_d5d2_b2.sql](file:///D:/%E1%BB%94%20e%20c%C5%A9/UTT_Approver_Vault/release_p2c_d5d2/dba_register_p2c_d5d2_b2.sql)
- **Mã định danh giao dịch:**
  - `approval_id = 9d7b7dfa-3c21-4daa-84b5-5310acab1d72`
  - `run_id = e8831502-e9f4-415f-976a-b030123abe10`
- **Các mã thoát thực thi:**
  - `OPENSSL_EXIT = 0` (`Verified OK`)
  - `DRY_EXIT = 0` (`chay_artifact_sql_p2c_d5d2.py verify-and-exec --dry-verify-only` -> `verified: true`)
  - `REG_EXIT = 0` (đăng ký `approved_releases` bằng `utt_dba_breakglass` qua UTF-8 stdin tới `psql.exe`: `BEGIN / SET / INSERT 0 1 / RESET / COMMIT`)
  - `EXEC_EXIT = 0` (`chay_artifact_sql_p2c_d5d2.py verify-and-exec` bằng `utt_migrator`: `verified=true`, `executed=true`, `returncode=0`, `stdout="BEGIN\r\nDO\r\nCOMMIT\r\n"`)

---

## 5. Đối chiếu Bất biến CSDL & Kiểm thử Hậu kiểm

### 5.1. Bất biến CSDL Staging (`127.0.0.1:5435`, giao dịch `READ ONLY`)

- `system_identifier`: `7714358299993459420`
- `public.kho_hoi_dap`: tổng `150` Q&A = `125 CON_HIEU_LUC` / `25 CHO_RA_SOAT` (giảm 3 câu Nhóm B2 từ `128/22`).
- `public.hoi_dap_nguon`: `180` liên kết (giảm 3 liên kết `512` của Nhóm B2 từ `183`).
- `public.tai_lieu`: `30`; `public.tep_tai_lieu`: `2` tài liệu vật lý:
  - `1710/QĐ-ĐHCNGTVT` ([QUYET_DINH_1710_QD_DHCNGTVT.pdf](file:///D:/UTT%20%20CHATBOX/du_lieu/QUYET_DINH_1710_QD_DHCNGTVT.pdf), `1,021,476` bytes, SHA-256 `1e478b5b1f01365b5560d0fa93af31f71e72e2d1219a5cc95c81828aca802bab`)
  - `4030/QĐ-ĐHCNGTVT` ([QUYET_DINH_4030_QD_DHCNGTVT.pdf](file:///D:/UTT%20%20CHATBOX/du_lieu/QUYET_DINH_4030_QD_DHCNGTVT.pdf), `1,654,160` bytes, SHA-256 `b226d05c74ae4df10888d4fe1a9e3d031e52afd86babee74e8dc1700b1b9856a`)
- **3 UUID Nhóm B2 đã xử lý:** đều ở trạng thái `CHO_RA_SOAT`, `0` liên kết nguồn:
  - `6e15d902-a949-4541-bfd8-6ed22c1e522d`
  - `7c2ae4cc-1fa5-4c0f-a237-09c755ba4fa0`
  - `a4b694c8-56a9-40b8-a026-7187eaa4d08f`
- **4 UUID Nhóm A nguồn `512` còn lại (`CON_HIEU_LUC`, không sửa):**
  - `0075b5f1-8805-4135-bf91-a815185d060f`, `1d0f9096-5811-4cf0-8512-84677b17b405`, `3a260751-0691-4ad7-ac56-071326596a3c`, `cc86bb2f-d66d-48c5-b533-c6d4b9dd1a7a`.
- **4 Q&A `4030` (`CON_HIEU_LUC`, `12` liên kết, không sửa):**
  - `22ab2d84-71df-4be4-ba03-455f87f957c3`, `baec2afa-4ffd-43ce-92ed-3cf0b61618ac`, `e00f0bf3-70aa-4128-bb77-7592742da8cc`, `ef22787d-14cc-49ea-9fce-505134dd2e91`.
- **STT kiểm soát:** STT 52 giữ `('CHO_RA_SOAT', 2)`; STT 91 giữ `('CHO_RA_SOAT', 0)`.
- **Dữ liệu hội thoại (cả trước và sau kiểm thử Savepoint Rollback):** `phien_hoi_thoai = 10984`, `tin_nhan = 22470`, `trich_dan_tin_nhan = 6111`.
- **`audit_ops` sau Apply D5d-2:**
  - `approved_releases = 7`, `consumed_approvals = 7`, `audit_runs = 7`, `audit_events = 7`, `audit_created_files = 2`, `audit_before_image_qa_v2 = 18` (`3` bản ghi cho `run_id = e8831502-e9f4-415f-976a-b030123abe10`), `audit_before_image_links = 7` (`3` bản ghi cho `run_id = e8831502-e9f4-415f-976a-b030123abe10`).
  - Bản ghi `audit_runs` của `PHASE2C_D5D2_B2_APPLY`: `pre_total_links = 183`, `post_total_links = 180`.

### 5.2. Kết quả Kiểm thử Runtime & Pytest (Savepoint Rollback trên `5435`)

| Hạng mục kiểm thử | Kết quả | Chi tiết xác minh |
|---|---|---|
| Kiểm tra `3/3` Q&A Nhóm B2 ([p2cd5d2_post_apply_verify_staging.py](file:///C:/Users/Admin/.gemini/antigravity/brain/aa8bad3e-87d7-48b2-b29f-2ba7b3840502/scratch/p2cd5d2_post_apply_verify_staging.py)) | `3/3 PASS` | Cả 3 UUID B2 đều không được chọn trong `tim_kiem_kho_hoi_dap` (`6e15d902...` và `7c2ae4cc...` trả `None`; `a4b694c8...` bị loại trừ và ứng viên mờ `e19c0a8e...` bị Guard chặn), cả 3 câu trả về `THIEU_CAN_CU` với `0` trích dẫn |
| Pytest toàn bộ (`UTT_TEST_RELEASE_STAGE=P2C_D5D_512_B2`) | `84 passed, 6 warnings in 77.90s` (`PYTEST_EXIT = 0`) | 8 tệp kiểm thử Staging (`test_an_toan_du_lieu_runtime_staging.py`, `test_boost_root_cause_fixes.py`, `test_pha2b_p1_guard_fixes.py`, `test_pha2b_p2_post_activation.py`, `test_pha2b_p2e_cam_thi_du_thi.py`, `test_pha2c_d4_db_only_source_verification.py`, `test_pha2c_d5a_r1_ch025_timetable_guard.py`, `test_pha2c_d5b1c_4030_guard.py`) |
| Kiểm thử phạm vi (`scope_cases`) | `25/25 PASS` | `0` ca sai lệch (`fails=[]`) |
| Benchmark chuẩn (`BO_CAU_HOI_KIEM_THU_CHUAN`) | `13/20 + 5/5 PASS` | Đáp ứng đúng baseline dự kiến sau D5b-2/D5d-2 |

---

## 6. Kết luận

Triển khai **PHA 2C-D5d-2 (Gói B2 nguồn 512)** trên PostgreSQL Staging `127.0.0.1:5435` đã hoàn tất an toàn, đầy đủ dấu vết kiểm toán (`approval_id = 9d7b7dfa-3c21-4daa-84b5-5310acab1d72`, `run_id = e8831502-e9f4-415f-976a-b030123abe10`) và toàn bộ bài kiểm thử hồi quy/bảo mật đều `PASS`. Không chạy Targeted Undo trừ khi có phê duyệt riêng.
