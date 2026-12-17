# BÁO CÁO PHA 2C-D4b-2b: ĐĂNG KÝ PDF 1710/QĐ-ĐHCNGTVT ĐÃ XÁC MINH TRÊN STAGING

- **Trạng thái:** `PASS`
- **Ngày thực thi:** 2026-12-14
- **Đích:** `127.0.0.1:5435` (`utt_ai_assistant_staging`, `system_identifier = 7714358299993459420`)
- **`approval_id`:** `789f2bd8-bfc5-4e15-a9b4-ddbf62f29c62`
- **`run_id`:** `1c7d9204-e7bf-4e79-82d4-eaaf97cad4d8`
- **`ma_tep`:** `b526b5f3-79d3-44e9-8718-f23281901d9b`

---

## 1. XÁC MINH BỘ RELEASE ĐÃ KÝ & TIỀN KIỂM

- Thư mục phát hành đã ký bởi chủ dự án: `E:\UTT_Approver_Vault\release_p2c_d4\` (`PHASE2C_D4_REGISTER_1710.manifest.json`, `.manifest.sig`, `dba_register_p2c_d4_1710.sql`).
- **Xác minh chữ ký RSA-2048 (`key_id = UTT-OWNER-RSA2048-2026`, `pubkey_sha256 = 1e363f2a17e39fd8d2c637c77db6215cb3d4af83d77daadc1d6abc5a25f6184d`):**
  - OpenSSL `dgst -sha256 -verify`: `Verified OK`
  - Trusted Runner D4 (`chay_artifact_sql_p2c_d4.py --dry-verify-only`): `verified = True`, `operation_code = PHASE2C_REGISTER_1710_PDF`, còn hạn TTL `1773` giây (trong `1800` giây) trước khi đăng ký.
- **Đối soát SHA-256 artifact & backup pre-D4:**
  - `chay_artifact_sql_p2c_d4.py`: `40ca791afa8028e312278dbd2de77803a6cbbf9fa4ef0bae61ae955ed148ff7f`
  - `PHASE2C-D4-REGISTER-1710.sql`: `774d81634b00f7dcb48893305a75339583c3f9fded07d4f4e4c0ac06b5c979a9`
  - `PHASE2C-DBA-D4-GATE.sql` (đã COMMIT ở D4b-2a): `796e294aabd6e80f6903e5f51fbb564d5b8a315f922ac6be70cd6ef63bf94847`
  - Backup pre-D4 (`D:\UTT  CHATBOX\backups\staging_p2c_pre_d4_20261214_1251\utt_ai_assistant_staging_pre_d4.dump`): `30bcf4a69495cf41ea0e01717535fab3d0ef9e5c1ae7950bc52b0eddc407dcb1`
- **Tệp PDF vật lý & liên kết tri thức:**
  - [QUYET_DINH_1710_QD_DHCNGTVT.pdf](file:///D:/UTT%20%20CHATBOX/du_lieu/QUYET_DINH_1710_QD_DHCNGTVT.pdf): `1021476` bytes, SHA-256 `1e478b5b1f01365b5560d0fa93af31f71e72e2d1219a5cc95c81828aca802bab`, nằm trong `du_lieu/` tin cậy (0 symlink/junction), `tai_lieu_id = 437e269e-8acc-4cca-8973-aa1cdb9bf4d9`, `phien_ban_id = 0bfb5194-97e0-4e31-84d3-1deef5e75253` (`DA_XAC_MINH_HIEU_LUC`, `30` đoạn).

---

## 2. BẰNG CHỨNG ĐĂNG KÝ APPROVAL & THỰC THI QUA TRUSTED RUNNER D4

1. **Đăng ký `approved_releases` bằng `utt_dba_breakglass`:**
   - Lệnh `psql -X -v ON_ERROR_STOP=1 -h 127.0.0.1 -p 5435 -U utt_dba_breakglass -d utt_ai_assistant_staging -f E:\UTT_Approver_Vault\release_p2c_d4\dba_register_p2c_d4_1710.sql`
   - Kết quả: `BEGIN / SET / INSERT 0 1 / RESET / COMMIT`, `DBA_REGISTER_EXIT=0`.
2. **Thực thi `PHASE2C-D4-REGISTER-1710.sql` qua `chay_artifact_sql_p2c_d4.py verify-and-exec` dưới `utt_migrator`:**
   - Kết quả JSON runner: `{"verified": true, "executed": true, "returncode": 0, "approval_id": "789f2bd8-bfc5-4e15-a9b4-ddbf62f29c62", "operation_code": "PHASE2C_REGISTER_1710_PDF", "sql_file_sha256": "774d81634b00f7dcb48893305a75339583c3f9fded07d4f4e4c0ac06b5c979a9", "sql_file_size_bytes": 5533, "stdout": "BEGIN\r\nDO\r\nCOMMIT\r\n", "stderr": ""}`
   - `RUNNER_D4_EXEC_EXIT=0`.

---

## 3. HẬU KIỂM CƠ SỞ DỮ LIỆU, PDF VẬT LÝ, AUDIT VÀ RBAC/TRIGGER

- **`public.tep_tai_lieu` = `1` bản ghi duy nhất:**
  - `ma_tep = b526b5f3-79d3-44e9-8718-f23281901d9b`
  - `phien_ban_id = 0bfb5194-97e0-4e31-84d3-1deef5e75253`
  - `ten_tep_goc = QUYET_DINH_1710_QD_DHCNGTVT.pdf`, `loai_tep = pdf`
  - `duong_dan_luu = du_lieu/QUYET_DINH_1710_QD_DHCNGTVT.pdf`
  - `kich_thuoc_bytes = 1021476`, `ma_bam_sha256 = 1e478b5b1f01365b5560d0fa93af31f71e72e2d1219a5cc95c81828aca802bab`
  - Số bản ghi `tep_tai_lieu` cho `28` văn bản còn lại: `0`.
- **SHA-256 tệp PDF vật lý sau giao dịch:** `1021476` bytes, `1e478b5b1f01365b5560d0fa93af31f71e72e2d1219a5cc95c81828aca802bab` (khớp tuyệt đối).
- **Bảng kiểm toán `audit_ops`:**
  - `approved_releases = 5`, `consumed_approvals = 5`, `audit_runs = 5`, `audit_events = 5`, `audit_created_files = 1`.
  - Bản ghi sự kiện `APPLY` (`affected_rows = 1`) gắn đúng `run_id = 1c7d9204-e7bf-4e79-82d4-eaaf97cad4d8` và `approval_id = 789f2bd8-bfc5-4e15-a9b4-ddbf62f29c62`.
- **Bất biến Q&A, nguồn và hội thoại:**
  - `150` Q&A = `128 CON_HIEU_LUC` / `22 CHO_RA_SOAT`
  - `hoi_dap_nguon = 175`
  - `STT 52 = ('CHO_RA_SOAT', 2)`
  - `STT 91 = ('CHO_RA_SOAT', 0)`
  - Hội thoại giữ nguyên `10984` `phien_hoi_thoai` / `22470` `tin_nhan` / `6111` `trich_dan_tin_nhan`.
- **RBAC & Trigger:**
  - Replay cùng `approval_id` bị Runner chặn ngay: `ABORT_D4_APPROVAL_ALREADY_CONSUMED`.
  - `utt_app_runtime` bị từ chối `INSERT`/`UPDATE`/`DELETE` trên `tep_tai_lieu`; `utt_migrator` bị chặn `UPDATE`/`DELETE` trực tiếp; `utt_ung_dung.rolcanlogin = False`.

---

## 4. HẬU KIỂM RUNTIME & PHẠM VI 28 TÀI LIỆU THIẾU PDF

- **Backend `8001` (PID `41976`) và Frontend `5174`:** Đang chạy liên tục không restart (`HTTP 200` trên `http://127.0.0.1:8001/docs` và `http://127.0.0.1:5174/`). **Backend `8001` chưa chuyển sang `DB_ONLY`.**
- **Kiểm thử hồi quy Savepoint Rollback trực tiếp trên Staging `5435`:**
  - Bộ 73 bài kiểm thử (`68` ca hồi quy K73/K74/`TU_XA`/`NOI_BO_CAN_BO`/STT91/1710 + `5` ca D4): **`73 passed, 6 warnings in 64.62s`** (`0 failed, 0 skipped`, 0 dòng hội thoại phát sinh).
  - Đối soát toàn bộ `29` phiên bản trong DB dưới `xac_minh_nhieu_phien_ban(..., che_do='DB_ONLY')`: chỉ `1/29` (`1710/QĐ-ĐHCNGTVT`) đạt, toàn bộ `28` văn bản còn lại đều bị chặn (`STAGING_28_DOCS_BLOCKED_IN_DB_ONLY=PASS`).
