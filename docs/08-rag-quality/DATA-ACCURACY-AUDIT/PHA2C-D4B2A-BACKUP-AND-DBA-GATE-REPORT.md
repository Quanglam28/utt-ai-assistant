# BÁO CÁO PHA 2C-D4b-2a: BACKUP PRE-D4 VÀ ÁP DỤNG DBA SECURITY GATE D4

- **Kết quả cổng:** `DBA_GATE_D4_PASS`
- **Ngày thực hiện:** 2026-12-14
- **Phạm vi:** Tạo backup checkpoint pre-D4 trên Staging `5435`, khôi phục kiểm chứng toàn vẹn trên cụm cô lập `5438`, kiểm thử RBAC/trigger bảo mật D4 (cả khi `plpgsql.check_asserts = off`), áp dụng `PHASE2C-DBA-D4-GATE.sql` trên Staging `5435` và hậu kiểm không ghi dữ liệu thử nghiệm.
- **Chưa thực thi (theo phạm vi phê duyệt):** Chưa tự ký manifest, chưa mở `UTT_P2C_D4_KY_MANIFEST.lnk`, chưa đọc private key/passphrase, chưa đăng ký `approved_releases` D4, chưa chạy `PHASE2C-D4-REGISTER-1710.sql` / `PHASE2C-D4-TARGETED-UNDO.sql`, chưa chuyển Backend `8001` sang `DB_ONLY`, chưa restart `8001`.

---

## 1. XÁC MINH BASELINE TRƯỚC TRIỂN KHAI & PDF `1710`

- **PostgreSQL Staging (`127.0.0.1:5435`, `utt_ai_assistant_staging`, `system_identifier = 7714358299993459420`):**
  - `150` Q&A = `128 CON_HIEU_LUC` / `22 CHO_RA_SOAT`
  - `hoi_dap_nguon = 175`
  - `tep_tai_lieu = 0`
  - `STT 52`: `CHO_RA_SOAT`, `2` liên kết
  - `STT 91`: `CHO_RA_SOAT`, `0` liên kết
  - Hội thoại: `10984` `phien_hoi_thoai` / `22470` `tin_nhan` / `6111` `trich_dan_tin_nhan`
  - `audit_ops`: `4/4/4/4` (`0` approval D4, `0` D4 run)
- **PDF gốc `1710/QĐ-ĐHCNGTVT`:**
  - Tệp vật lý: [QUYET_DINH_1710_QD_DHCNGTVT.pdf](file:///D:/UTT%20%20CHATBOX/du_lieu/QUYET_DINH_1710_QD_DHCNGTVT.pdf) (`1021476` bytes, SHA-256 `1e478b5b1f01365b5560d0fa93af31f71e72e2d1219a5cc95c81828aca802bab`, `phien_ban_id = 0bfb5194-97e0-4e31-84d3-1deef5e75253`, `30` đoạn `DA_XAC_MINH_HIEU_LUC`).

---

## 2. BACKUP CHECKPOINT PRE-D4 & KIỂM THỬ RESTORE CÔ LẬP (`5438`)

- **Thư mục backup mới:** `D:\UTT  CHATBOX\backups\staging_p2c_pre_d4_20261214_1251\` (không ghi đè backup cũ, không chứa private key hay password hash).
- **Thành phần & SHA-256:**
  - `utt_ai_assistant_staging_pre_d4.dump` (`pg_dump -Fc`): `3246263` bytes — SHA-256 `30bcf4a69495cf41ea0e01717535fab3d0ef9e5c1ae7950bc52b0eddc407dcb1`
  - `globals_no_passwords.sql` (`pg_dumpall --globals-only --no-role-passwords`): `1241` bytes — SHA-256 `d1224d6d933bc9f6f1f92424993375dc1a40fd1d26eb70dc6a76bd441ac4aa5d` (đã kiểm chứng không chứa `PASSWORD` / `SCRAM-SHA-256`)
  - Kèm `metadata_pre_d4.json` và `SHA256SUMS.txt`.
- **Kết quả restore thực tế trên cụm cô lập `127.0.0.1:5438` (`sysid = 7719033490061096416`):**
  - `150` Q&A (`128/22`), `175` liên kết, `tep_tai_lieu = 0`, `audit_ops = 4/4/4/4`, `STT 52 = ('CHO_RA_SOAT', 2)`, `STT 91 = ('CHO_RA_SOAT', 0)`, `10984 / 22470 / 6111`, `30` dòng `information_schema.triggers`, `6` role (không tính `postgres`), `utt_ung_dung.rolcanlogin = False`. **PASS**.

---

## 3. KIỂM TRA & THỬ NGHIỆM DBA GATE D4 TRƯỚC KHI ÁP DỤNG

- **Artifact áp dụng:** [PHASE2C-DBA-D4-GATE.sql](file:///D:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/PHASE2C-DBA-D4-GATE.sql)
- **SHA-256 bắt buộc & xác minh:** `796e294aabd6e80f6903e5f51fbb564d5b8a315f922ac6be70cd6ef63bf94847`
- **Kiểm thử trên DB restore cô lập `5438` (đặt `SET plpgsql.check_asserts = off`, dùng khóa test tạm chỉ trong lab):**
  1. `CHECK_0_UNBOUND_CONSUMED_BLOCKED=OK`: Chèn `consumed_approvals` thiếu binding runner -> `ABORT_GATE_ARTIFACT_MISMATCH`.
  2. `CHECK_1_UNAPPROVED_INSERT_BLOCKED=OK`: `utt_migrator` tự ý `INSERT tep_tai_lieu` ngoài approval -> `ABORT_D4_UNAPPROVED_TEP_DML`.
  3. `CHECK_2_APP_RUNTIME_DML_DENIED=OK`: `utt_app_runtime` thử `INSERT`/`UPDATE`/`DELETE`/`TRUNCATE` trên `tep_tai_lieu` -> `permission denied`.
  4. `CHECK_3_WRONG_PHIEN_BAN_BLOCKED=OK`: Sai `phien_ban_id` -> `ABORT_D4_OUT_OF_SCOPE_PHIEN_BAN`.
  5. `CHECK_4_BAD_SHA_SIZE_BLOCKED=OK`: Sai SHA-256 hoặc sai `kich_thuoc_bytes` -> `ABORT_D4_PDF_METADATA_MISMATCH`.
  6. `CHECK_5_UNSAFE_PATH_BLOCKED=OK`: Đường dẫn `du_lieu/../secret.pdf` -> `ABORT_D4_PDF_METADATA_MISMATCH`.
  7. `CHECK_6_DUPLICATE_MULTIROW_BLOCKED=OK`: Chèn 2 dòng trong 1 giao dịch D4 -> `duplicate key` / `ABORT_D4_COMMIT_TEP_COUNT`.
  8. `CHECK_7_INCOMPLETE_AUDIT_COMMIT_BLOCKED=OK`: Thiếu `audit_created_files`/`audit_events` -> `ABORT_D4_COMMIT_AUDIT_FILE_MISSING`.
  9. `CHECK_8_REPLAY_APPROVAL_BLOCKED=OK`: Replay `approval_id` đã tiêu thụ -> `ABORT_D4_APPROVAL_ALREADY_CONSUMED`.
  10. `CHECK_9_LEGACY_GATES_AND_AUDIT_IMMUTABILITY=OK`: Gate Pha 1..D3 trên `kho_hoi_dap` và quyền bất biến của `audit_created_files` vẫn hoạt động.
- **Kiểm thử hồi quy Pytest trên `5438` sau Gate D4 (`CHUYEN_TIEP`, `UTT_TEST_RELEASE_STAGE=P2C_D3_5QA`):**
  - `73 passed, 6 warnings in 62.15s` (`0 failed, 0 skipped`).

---

## 4. ÁP DỤNG & HẬU KIỂM TRÊN STAGING `127.0.0.1:5435`

- **Thực thi chính thức:** Chạy [PHASE2C-DBA-D4-GATE.sql](file:///D:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/PHASE2C-DBA-D4-GATE.sql) bằng `utt_dba_breakglass` qua `psql -X -v ON_ERROR_STOP=1 -h 127.0.0.1 -p 5435 -U utt_dba_breakglass -d utt_ai_assistant_staging` -> exit code `0`, `COMMIT` thành công (`STAGING_5435_GATE_D4_EXIT=0`).
- **Hậu kiểm bảo mật trực tiếp trên Staging `5435` (chế độ rollback khi thử DML):**
  - `STAGING_POST_MIGRATOR_UNAPPROVED_BLOCKED=OK` (`plpgsql.check_asserts = off` -> `ABORT_D4_UNAPPROVED_TEP_DML`, đã rollback).
  - `STAGING_POST_RUNTIME_WRITE_DENIED=OK` (`utt_app_runtime` bị `permission denied`, đã rollback).
  - Hiện diện đầy đủ `audit_ops.audit_created_files`, trigger `trg_guard_d4_consumed_approvals_insert`, `trg_commit_verify_d4_release`, `trg_guard_tep_tai_lieu_row`, `trg_guard_tep_tai_lieu_truncate` (`38` dòng trong `information_schema.triggers`, cộng thêm `trg_guard_tep_tai_lieu_truncate`).
- **Xác nhận dữ liệu & dịch vụ Staging hậu áp dụng:**
  - `kho_hoi_dap = 150` (`128 CON_HIEU_LUC` / `22 CHO_RA_SOAT`)
  - `hoi_dap_nguon = 175`
  - `tep_tai_lieu = 0`
  - `STT 52 = CHO_RA_SOAT` (`2` nguồn); `STT 91 = CHO_RA_SOAT` (`0` nguồn)
  - `audit_ops = 4/4/4/4` (`0` approval D4, `0` D4 run, `audit_created_files = 0`)
  - Hội thoại giữ nguyên `10984 / 22470 / 6111` (không phát sinh dữ liệu test)
  - `utt_ung_dung.rolcanlogin = False`
  - `E:\UTT_Approver_Vault\release_p2c_d4` chưa tồn tại (`False`)
  - Backend `8001` (`HTTP 200`), Frontend `5174` (`HTTP 200`), cổng `5438` đã đóng và dọn sạch (`PORT_5438=False`).
