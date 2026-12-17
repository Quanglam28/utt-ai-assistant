# PHA 2C-D5b-1d — BÁO CÁO BACKUP PRE-D5 VÀ ÁP DỤNG DBA SECURITY GATE D5

## 1. Kết luận tổng hợp
**Trạng thái:** `DBA_GATE_D5_PASS`

- Tạo thành công backup checkpoint pre-D5 mới từ PostgreSQL Staging `5435` và khôi phục kiểm chứng đầy đủ trên cụm cô lập `5438`.
- Kiểm thử thành công `PHASE2C-DBA-D5-GATE.sql`, `SECURITY DEFINER`, `15` ca âm tính + RBAC (bao gồm `SET LOCAL plpgsql.check_asserts = off`), tương thích `Apply + Undo` với khóa thử nghiệm và `84/84` pytest + `25/25` scope trên bản restore `5438`.
- Áp dụng thành công đúng artifact `PHASE2C-DBA-D5-GATE.sql` (SHA-256 `359516167f8a9dd6eb2c600643958a5e51b5332f22b9e9846223ea3a604a4d35`) lên Staging `127.0.0.1:5435` (`COMMIT`, exit `0`) và hậu kiểm toàn diện với `84/84` pytest + `25/25` scope + `12/20` benchmark + `5/5` unanswerable.
- Chưa nạp PDF `4030`, chưa chạy SQL Apply D5, chưa đăng ký `approved_release` D5, chưa sử dụng khóa riêng RSA thật.

---

## 2. Đường dẫn & SHA-256 Backup Checkpoint Pre-D5

- **Thư mục backup riêng mới (không ghi đè D3/D4):**
  `D:\UTT  CHATBOX\backups\staging_p2c_pre_d5_20261214_213530_661034c1`
- **Thời điểm thực hiện (UTC):** `2026-12-14T14:35:30.259054+00:00` → `2026-12-14T14:35:31.902915+00:00`
- **Exit code:** `pg_dump -Fc` exit `0`; `pg_dumpall --globals-only --no-role-passwords` exit `0`
- **Thành phần & SHA-256 (`SHA256SUMS.txt`):**

| Tệp | Kích thước (bytes) | SHA-256 |
|---|---|---|
| `utt_ai_assistant_staging_pre_d5.dump` | `3.263.365` | `523bdd3af88093008aab42c90d6812f95c58bb2d2221adf7b7b93042949a8422` |
| `globals_no_passwords.sql` | `1.286` | `0cd7fff55bf10ad4d3f8dde7e017517d6ed576789fd5371cfd10bca2c707610c` |
| `metadata_pre_d5.json` | `6.066` | `224124982d3c61d7337a31c6f819fc37f62670dc1fe8c173e6b440070f1206e9` |

---

## 3. Kết quả Restore Test trên PostgreSQL Cô lập `5438` (`sysid=7719108662472740996`)

- Drop & tạo lại DB sạch trên `127.0.0.1:5438`, kiểm tra SHA-256 dump (`523bdd3a...`), chạy `pg_restore --exit-on-error` đạt exit `0`.
- Kiểm chứng trực tiếp khả năng truy vấn sử dụng được và các bất biến sau restore:
  - `kho_hoi_dap = 150` (`128 CON_HIEU_LUC / 22 CHO_RA_SOAT`), `hoi_dap_nguon = 175`, `tai_lieu = 29`, `tep_tai_lieu = 1` (`1710/QĐ-ĐHCNGTVT`).
  - `audit_ops = 5 approved_releases / 5 consumed_approvals / 5 audit_runs / 5 audit_events / 1 audit_created_files`.
  - `STT 52 = ('CHO_RA_SOAT', 2)`, `STT 91 = ('CHO_RA_SOAT', 0)`, `11` liên kết `512` nguyên vẹn.
  - Hội thoại = `10984 / 22470 / 6111`.
  - `32` trigger cũ hiện diện, `utt_ung_dung` giữ `NOLOGIN` (đăng nhập trực tiếp bị từ chối `FATAL: role "utt_ung_dung" is not permitted to log in`), `utt_app_runtime` có `0` quyền `INSERT/UPDATE/DELETE/TRUNCATE` trên bảng tri thức & audit.
  - Truy vấn nối `kho_hoi_dap -> hoi_dap_nguon -> doan_tai_lieu` hoạt động bình thường.

---

## 4. Artifact D5 Đã Khóa & Bằng chứng Thực thi DBA Gate D5 trên Staging `5435`

### 4.1. SHA-256 các artifact D5 và runtime patch
| Tệp | SHA-256 | Trạng thái |
|---|---|---|
| `PHASE2C-DBA-D5-GATE.sql` (ĐÃ ÁP DỤNG) | `359516167f8a9dd6eb2c600643958a5e51b5332f22b9e9846223ea3a604a4d35` | Khớp trước thực thi |
| `PHASE2C-D5-APPLY-4030-DRAFT.sql` (CHƯA CHẠY TRÊN STAGING) | `f81549523e585dacd645b720cdde73fb1bcfd199ae853b2defe9edbad15e5204` | Giữ nguyên |
| `PHASE2C-D5-TARGETED-UNDO-DRAFT.sql` (CHƯA CHẠY TRÊN STAGING) | `e58475854e35169754dc690207fed3becf004640b70ffcb988a098cd3de1b89b` | Giữ nguyên |
| `backend/cong_cu/chay_artifact_sql_p2c_d5.py` | `de7c7922746733af253bd04f8a5942f78f5bbd3ca6f5a72118155cff1e6bb6d4` | Giữ nguyên |
| `backend/ung_dung/tien_ich/phan_dinh_khoa.py` | `2d8fd4291477e1162471fa5de0ba616744761db4ce51332291f7952f56727509` | Đang chạy trên `8001` |
| `backend/ung_dung/tao_cau_tra_loi/bo_danh_gia_can_cu.py` | `45262da715be41a5827615ab3224ee66919c865371155dc6630ef1bbdd96ae3a` | Không thay đổi |
| `backend/kiem_thu/test_pha2c_d5b1c_4030_guard.py` | `410c45b19dbcc465cd6b4b830df765be9f80a4608d0fa9c4d6f8ac7517cc6b06` | Không thay đổi |
| `backend/kiem_thu/conftest.py` | `e731fc852c169953348b10689c101d7b294ccf913ba0c15508ac96511028080c` | Không thay đổi |

### 4.2. Thực thi trên Staging `5435`
- Mục tiêu xác minh ngay trước thực thi: `utt_ai_assistant_staging|7714358299993459420` (`127.0.0.1:5435`, vai trò `utt_dba_breakglass`).
- Lệnh: `psql.exe -X -v ON_ERROR_STOP=1 -h 127.0.0.1 -p 5435 -U utt_dba_breakglass -d utt_ai_assistant_staging -f PHASE2C-DBA-D5-GATE.sql`.
- Kết quả: hoàn tất `BEGIN` → `DO` → `ALTER TABLE` (6 lệnh) → `CREATE TABLE audit_ops.audit_d5_created_doc_objects` → `GRANT/REVOKE` → `CREATE FUNCTION` (6 hàm) → `CREATE TRIGGER` / `CREATE CONSTRAINT TRIGGER` → **`COMMIT`**, exit code **`0`**.

---

## 5. Kết quả Kiểm thử Âm tính, RBAC & Trigger (trên `5438` & `5435`)

### 5.1. Kiểm thử trên bản restore cô lập `5438` (có `SET LOCAL plpgsql.check_asserts = off`)
- `SECURITY DEFINER`: cả `12/12` hàm trong `audit_ops` đều cố định `search_path=pg_catalog, audit_ops, public`.
- Triggers D3 + D4 + D5: `49` trigger đang bật (`O`/`A`), không làm suy yếu bất kỳ Gate nào.
- **15/15 ca âm tính & RBAC PASS** (toàn bộ rollback sạch):
  1. `N1_unapproved_qa_update` (`P0001` — `ABORT_UNAPPROVED_DML_ON_KHO_HOI_DAP`)
  2. `N2_unapproved_tep_insert` (`P0001` — `ABORT_D4_UNAPPROVED_TEP_DML`)
  3. `N2b_unapproved_tai_lieu_insert` (`P0001` — `ABORT_D5_UNAPPROVED_DOC_DML`)
  4. `N3_wrong_pdf_sha_in_tx` (`P0001` — `ABORT_D5_PDF_METADATA_MISMATCH`)
  5. `N4_wrong_doc_in_link` (`P0001` — `ABORT_D5_OUT_OF_SCOPE_LINK_DOC`)
  6. `N5_unsafe_path_traversal` (`P0001` — `ABORT_D5_PDF_METADATA_MISMATCH`)
  7. `N6a_out_of_scope_stt52` (`P0001` — `ABORT_D5_OUT_OF_SCOPE_OR_NONPUBLIC_QA`)
  8. `N6b_blocked_stt91` (`P0001` — `ABORT_GATE_STT91_BLOCKED`)
  9. `N6c_out_of_scope_other_512` (`P0001` — `ABORT_D5_OUT_OF_SCOPE_QA_UUID`)
  10. `N10_incomplete_commit_asserts_off` (`P0001` — `ABORT_D5_COMMIT_APPLY_COUNTS`)
  11. `N_audit_immutable` (`42501` — `permission denied` khi xóa `audit_ops.audit_events`)
  12. `N7_1byte_sql_tamper` (`PY_GUARD` — `ABORT_RUNNER_SQL_TAMPER_DETECTED`)
  13. `N8_wrong_sysid_pin` (`PY_GUARD` — `ABORT_RUNNER_SYSID_PIN_MISMATCH`)
  14. `N9_runtime_dml_denied` (`42501` — `permission denied` cho `utt_app_runtime` trên `tai_lieu`)
  15. `N11_approval_replay_blocked` (`PY_GUARD` — `ABORT_D5_PREFLIGHT_ALREADY_CONSUMED`)
- Mô phỏng Apply + Undo bằng khóa thử nghiệm `UTT-TEST-5438-D5` trên `5438` khớp parity 100%, **`84/84` pytest (`78.21s`)** và **`25/25` scope** PASS.

### 5.2. Kiểm thử DML rollback & hồi quy trực tiếp trên Staging `5435` sau Gate D5
- Phép thử DML trực tiếp trong transaction rollback trên `5435` (`check_asserts=off`):
  - `STAGING_NEG_QA_BLOCKED_ROLLBACK`: `P0001` (`ABORT_UNAPPROVED_DML_ON_KHO_HOI_DAP`)
  - `STAGING_NEG_DOC_BLOCKED_ROLLBACK`: `P0001` (`ABORT_D5_UNAPPROVED_DOC_DML`)
  - `STAGING_NEG_TEP_BLOCKED_ROLLBACK`: `P0001` (`ABORT_D4_UNAPPROVED_TEP_DML`)
  - `STAGING_NEG_RUNTIME_BLOCKED`: `42501` (`permission denied`)
- Kiểm thử hồi quy trên Staging `5435` (`UTT_TEST_RELEASE_STAGE=P2C_D3_5QA`, Savepoint Rollback):
  - **`84/84` Pytest PASS** (`75.14s`)
  - **`25/25` kiểm thử phạm vi PASS**
  - Benchmark 25 câu: **`12/20`** có đáp án, **`5/5`** từ chối đúng
  - **`4/4` Q&A HBKKHT** vẫn trả `THIEU_CAN_CU` (do chưa nạp PDF `4030`)
- Dịch vụ web: Backend `127.0.0.1:8001` (`DB_ONLY`, `PID 40176`) trả HTTP `200`, Frontend `127.0.0.1:5174` trả HTTP `200` (không cần restart).

---

## 6. Đối soát Bất biến & Trạng thái Chưa Apply của Staging `5435`

| Hạng mục kiểm tra | Kết quả đo sau Gate D5 | Xác nhận |
|---|---|---|
| `system_identifier` | `7714358299993459420` | Đúng Staging |
| `kho_hoi_dap` (`tot / active / hold`) | `150 / 128 / 22` | Không thay đổi |
| `hoi_dap_nguon` / `tai_lieu` / `tep_tai_lieu` | `175` / `29` / `1` (`1710` DB_PHYSICAL duy nhất) | Không thay đổi |
| `audit_ops` (`releases/consumed/runs/events/files`) | `5 / 5 / 5 / 5 / 1` | Không thay đổi |
| `audit_ops.audit_d5_created_doc_objects` | `0` bản ghi | Chưa Apply D5 |
| `approved_releases` cho D5 / khóa công khai | `0` release D5 / chỉ `UTT-OWNER-RSA2048-2026` | Không có approval D5 |
| `STT 52` / `STT 91` | `('CHO_RA_SOAT', 2)` / `('CHO_RA_SOAT', 0)` | Nguyên vẹn |
| `11` liên kết `512` (`4` mục tiêu + `7` còn lại) | `11` | Nguyên vẹn |
| Hội thoại (`phien / tin_nhan / trich_dan`) | `10984 / 22470 / 6111` | Không tăng |
| `du_lieu/*.pdf` | Chỉ `QUYET_DINH_1710_QD_DHCNGTVT.pdf` (`1.021.476` bytes) | Chưa đưa `4030` vào `du_lieu/` |
| `SECURITY DEFINER` / active triggers | `12` hàm an toàn / `49` trigger active | Đầy đủ |
| `utt_ung_dung` | `rolcanlogin = False` (`NOLOGIN`) | Đã khóa |

---

## 7. Điều kiện còn thiếu cho bước ký và đăng ký nguồn `4030`

1. Phê duyệt riêng bước **quảng bá tệp PDF `4030`** từ `D:\UTT  CHATBOX\du_lieu_cach_ly\pha2c_d5b1a\QD_4030_2024_UTT_Hoc_bong_KKHT.pdf` sang `D:\UTT  CHATBOX\du_lieu\QUYET_DINH_4030_QD_DHCNGTVT.pdf` (kiểm tra khớp `1.654.160` bytes và SHA-256 `b226d05c74ae4df10888d4fe1a9e3d031e52afd86babee74e8dc1700b1b9856a`).
2. Chủ dự án **tự ký manifest RSA-2048** bằng khóa thật `UTT-OWNER-RSA2048-2026` qua `chay_artifact_sql_p2c_d5.py sign` (TTL `1800s`, đích `127.0.0.1:5435`, `system_identifier = 7714358299993459420`).
3. Phê duyệt DBA **đăng ký `approved_releases`** từ SQL đăng ký và thực thi một lần `PHASE2C-D5-APPLY-4030-DRAFT.sql` thông qua Trusted Runner `chay_artifact_sql_p2c_d5.py`, sau đó đồng bộ lại chỉ mục RAM cho Backend `8001`.
