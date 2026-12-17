# PHA 2C-D5d-2 — BÁO CÁO ĐÓNG GÓI ARTIFACT & KIỂM THỬ CÔ LẬP 3 CHẶNG TRÊN `5438`

## 1. Kết luận tổng hợp
**Trạng thái:** `PHA2C_D5D2_ISOLATED_5438_PASS`

- **Quyết định áp dụng (Q1–Q7):** Thực thi theo đúng lựa chọn khuyến nghị từ Chủ dự án (`Q1=1A`, `Q2=2A`, `Q3=3A`, `Q4=4A`, `Q5=5A`, `Q6=6A`, `Q7=7A`): tách riêng **Gói D5d-2** xử lý `3` UUID Nhóm B2 (`6e15d902-a949-4541-bfd8-6ed22c1e522d`, `7c2ae4cc-1fa5-4c0f-a237-09c755ba4fa0`, `a4b694c8-56a9-40b8-a026-7187eaa4d08f`) chuyển `CON_HIEU_LUC -> CHO_RA_SOAT` và gỡ đúng `3` liên kết `512` sai lệch (`02834934-d0ca-4599-8c9a-73c48ec6df7a`, `7dd3c2cc-166e-44c9-89ad-960ab020db59`, `c0f535b2-7df7-4ad6-8699-715d5884be98`).
- **Phạm vi thực thi:** CHỈ ghi thử nghiệm trên cụm PostgreSQL cô lập `127.0.0.1:5438` (`system_identifier = 7719108662472740996`); PostgreSQL Staging `127.0.0.1:5435` (`system_identifier = 7714358299993459420`) giữ 100% bất biến (không chạy bất kỳ DDL/DML nào lên `5435`, không dùng khóa RSA thật, không sửa 4 UUID Nhóm A, không chép PDF vào `du_lieu/`).
- **Vòng đời 3 chặng trên `5438`:** `Pre-Apply` (`84/84` pytest, `25/25` scope, `13/20 + 5/5`) → `Post-Apply` (`125/25`, `180` links, `9/9` kiểm thử âm tính/RBAC với `plpgsql.check_asserts = off`, `3/3` B2 trả `THIEU_CAN_CU`, `84/84` pytest `P2C_D5D_512_B2`, `25/25` scope, `13/20 + 5/5`) → `Post-Targeted-Undo` (`128/22`, `183` links, khớp **100% SHA-256 snapshot `kho_hoi_dap` & `hoi_dap_nguon`**, khôi phục đúng `3` UUID `ma_lien_ket`, `84/84` pytest `P2C_D5_4030`).
- **Hậu kiểm Staging `5435`:** Bất biến 100%, `84/84` pytest `P2C_D5_4030` PASS trực tiếp trên `5435` (Savepoint Rollback).

---

## 2. Danh sách Artifact Mới, `conftest.py` & SHA-256

| Tệp | Kích thước (bytes) | SHA-256 | Vai trò |
|---|---:|---|---|
| `docs/08-rag-quality/DATA-ACCURACY-AUDIT/PHASE2C-DBA-D5D2-GATE.sql` | `38.892` | `15f3fc5709ae1167d81a2babafaca35c03ae7ba7de4de30578f1dddf15d4699d` | Mở rộng constraint/trigger `audit_ops` & `kho_hoi_dap`/`hoi_dap_nguon` cho `PHASE2C_D5D2_B2_APPLY` & `PHASE2C_D5D2_B2_UNDO` (100% `RAISE EXCEPTION`, giữ nguyên mọi guard D1–D5, `STT 52/91`, `4030`, Nhóm A) |
| `docs/08-rag-quality/DATA-ACCURACY-AUDIT/PHASE2C-D5D2-B2-APPLY-DRAFT.sql` | `6.622` | `ac50da11865c871a13fd8a4c914c24ddfa2c286a829b6d8bb4af566eff2e1d62` | Chuyển đúng `3` UUID Nhóm B2 sang `CHO_RA_SOAT`, gỡ `3` link `512`, chụp before-image vào `audit_before_image_qa_v2` & `audit_before_image_links` |
| `docs/08-rag-quality/DATA-ACCURACY-AUDIT/PHASE2C-D5D2-B2-TARGETED-UNDO-DRAFT.sql` | `3.860` | `5a3d9ff654e84cd8a8c9b81c3441a980fd7d3944e48e3eff303d18ec4df99928` | Khôi phục nguyên trạng `3` UUID về `CON_HIEU_LUC` (cùng `thoi_gian_cap_nhat`) và khôi phục `3` link `512` giữ nguyên `ma_lien_ket` theo `target_run_id` |
| `backend/cong_cu/chay_artifact_sql_p2c_d5d2.py` | `25.487` | `5446036a9202fd784f8ea008c0e02092a693d771ccc3aa8ddba15036d06b5d66` | Trusted Runner D5d-2 (0-TOCTOU single-read stdin-to-psql, getpass encrypted PEM, `--dry-verify-only`, pin `QA3_SCOPE_SHA256` & `DEL_LINKS3_SHA256`) |
| `backend/kiem_thu/conftest.py` | `8.559` | `b79a03b1009e416483074a177d9429a38329c3c6344c0e3705d673065ee94524` | Thêm stage profile `P2C_D5D_512_B2` (`active=125, hold=25, links=180`), giữ nguyên `P2C_D5_4030` |

**Mã băm khóa phạm vi D5d-2 (pinned):**
- `QA3_SCOPE_SHA256` = `2b50242245fbf370de3bbf4379a421e61363fa82fa398f4d2472dc26ef337944`
- `DEL_LINKS3_SHA256` = `ff9c39313d5536e1865efcf6523a52c46d101feffcd136f327756cc5ff244201`
- Các artifact chốt trước đó (`PHASE2C-DBA-D5-GATE.sql`, `chay_artifact_sql_p2c_d5.py`, backup pre-D4/pre-D5) giữ nguyên không thay đổi.

---

## 3. Đồng bộ bản sao `5435 -> 5438` & Kết quả 3 Chặng trên Cụm Cô lập `5438`

### 3.1. Bước 1 — Đồng bộ bản sao Staging sau D5b-2 sang `5438`
- Tạo dump READ-ONLY riêng cho lab tại `scratch\p2cd5d2_lab\staging_post_d5b2_for_5438.dump` (`3.306.424` bytes, SHA-256 `931d811f94fd8dc12020b950f07e219a63cad716e5fcadd0234559569c00ba68`, không ghi đè backup pre-D4/pre-D5).
- Khôi phục sạch trên cụm cô lập `127.0.0.1:5438` (`sysid = 7719108662472740996`, `pg_restore --exit-on-error` exit `0`): `kho_hoi_dap = 150 (128/22)`, `tai_lieu = 30`, `tep_tai_lieu = 2` (`1710`, `4030`), `hoi_dap_nguon = 183`, `STT 52 = ('CHO_RA_SOAT', 2)`, `STT 91 = ('CHO_RA_SOAT', 0)`, `conv = (10984, 22470, 6111)`.

### 3.2. Chặng Pre-Apply (`5438`)
- Baseline: `150 (128 CON_HIEU_LUC / 22 CHO_RA_SOAT)`, `183` liên kết.
- Snapshot SHA-256 trước Apply:
  - `kho_hoi_dap`: `467a7a4856057bbdf16fc7b38583c9ec5e7fca1b3cb1f123a48791ad86d02a01`
  - `hoi_dap_nguon`: `81ecb0c708bbfe19550617b7696860c1367ad04f59150d272097eddcdd9d165a`
- Kiểm thử: **`84 passed, 6 warnings in 75.54s`** (`UTT_TEST_RELEASE_STAGE=P2C_D5_4030`), **`25/25` scope PASS**, **benchmark `13/20 + 5/5` PASS**.

### 3.3. Chặng Post-Apply (`5438`, khóa thử nghiệm `UTT-TEST-5438-D5`)
- `PHASE2C-DBA-D5D2-GATE.sql` apply thành công trên `5438` (`14` hàm `SECURITY DEFINER` ghim `search_path=pg_catalog, audit_ops, public`, `51` trigger active `O`/`A`).
- Thực thi `PHASE2C-D5D2-B2-APPLY-DRAFT.sql` via `chay_artifact_sql_p2c_d5d2.py` -> `run_id = 89901eec-5c10-4d10-bc7f-2ed352f41c67`.
- Kiểm chứng hậu Apply trên `5438`:
  - `kho_hoi_dap = 150` (`125 CON_HIEU_LUC / 25 CHO_RA_SOAT`), `hoi_dap_nguon = 180` (còn đúng `4` liên kết `512` Nhóm A, `12` liên kết `4030`).
  - `4` UUID `4030`, `STT 52 = ('CHO_RA_SOAT', 2)`, `STT 91 = ('CHO_RA_SOAT', 0)`, `conv = (10984, 22470, 6111)` bất biến 100%.
  - **`3/3` UUID Nhóm B2** bị loại hoàn toàn khỏi `tim_kiem_kho_hoi_dap` và trả `THIEU_CAN_CU` (`0` trích dẫn) qua `xu_ly_cau_hoi_sinh_vien`.
  - **Kiểm thử âm tính & RBAC (`9/9` PASS, có `SET LOCAL plpgsql.check_asserts = off`):**
    1. `NEG_DIRECT_QA_UPD` -> `P0001` (`ABORT_UNAPPROVED_DML_ON_KHO_HOI_DAP`)
    2. `NEG_DIRECT_HDN_DEL` -> `P0001` (`ABORT_UNAPPROVED_DML_ON_HOI_DAP_NGUON`)
    3. `NEG_STT91_BLOCKED` -> `P0001` (`ABORT_UNAPPROVED_DML_ON_KHO_HOI_DAP`)
    4. `NEG_AUDIT_IMMUTABLE` -> `42501` (`permission denied`)
    5. `NEG_RT_QA` -> `42501` (`permission denied`)
    6. `NEG_RT_HDN` -> `42501` (`permission denied`)
    7. `NEG_1BYTE_TAMPER` -> `PY_GUARD` (`ABORT_RUNNER_SQL_TAMPER_DETECTED`)
    8. `NEG_WRONG_SYSID` -> `PY_GUARD` (`ABORT_RUNNER_SYSID_PIN_MISMATCH`)
    9. `NEG_REPLAY` -> `PY_GUARD` (`ABORT_D5D2_PREFLIGHT_ALREADY_CONSUMED`)
  - **Runtime & Pytest:** **`84 passed, 6 warnings in 67.10s`** (`UTT_TEST_RELEASE_STAGE=P2C_D5D_512_B2`), **`25/25` scope PASS**, **benchmark `13/20 + 5/5` PASS**.

### 3.4. Chặng Post-Targeted-Undo (`5438`, `target_run_id = 89901eec-5c10-4d10-bc7f-2ed352f41c67`)
- Ký & chạy `PHASE2C-D5D2-B2-TARGETED-UNDO-DRAFT.sql` via `chay_artifact_sql_p2c_d5d2.py` (`undo_approval_id = 4f9607d1-7aed-4b07-abaf-eed27394ffef`, exit `0`).
- Kiểm chứng khôi phục:
  - `kho_hoi_dap = 150 (128/22)`, `hoi_dap_nguon = 183`.
  - Khôi phục đúng 3 `ma_lien_ket` cũ: `02834934-d0ca-4599-8c9a-73c48ec6df7a`, `7dd3c2cc-166e-44c9-89ad-960ab020db59`, `c0f535b2-7df7-4ad6-8699-715d5884be98`.
  - **SHA-256 Parity 100%:** `kho_hoi_dap` = `467a7a48...` (`parity_qa=True`), `hoi_dap_nguon` = `81ecb0c7...` (`parity_hdn=True`).
  - **Pytest:** **`84 passed, 6 warnings in 69.50s`** (`UTT_TEST_RELEASE_STAGE=P2C_D5_4030`).

---

## 4. Hậu kiểm Staging `5435` (100% READ-ONLY)

- **`system_identifier`:** `7714358299993459420` (khớp).
- **Bất biến Staging:** `kho_hoi_dap = 150 (128/22)`, `tai_lieu = 30`, `tep_tai_lieu = 2`, `hoi_dap_nguon = 183`, `STT 52 = ('CHO_RA_SOAT', 2)`, `STT 91 = ('CHO_RA_SOAT', 0)`, hội thoại `10984 / 22470 / 6111`.
- **`du_lieu/*.pdf`:** Chỉ đúng `QUYET_DINH_1710_QD_DHCNGTVT.pdf` (`1.021.476` B) và `QUYET_DINH_4030_QD_DHCNGTVT.pdf` (`1.654.160` B).
- **Pytest trên Staging `5435` (`UTT_TEST_RELEASE_STAGE=P2C_D5_4030`, Savepoint Rollback):** **`84 passed, 6 warnings in 68.71s`** (`STAGING_PYTEST_EXIT: 0`, `conftest.py` không gây hồi quy).
- **Dịch vụ web (không restart theo lệnh cấm):** Frontend `127.0.0.1:5174/` trả **HTTP `200`**; Backend `127.0.0.1:8001/` (`task-18087`) từng bị hệ thống ngoài hủy lúc `21:09:51 +07:00` (`14:09:51Z`) nên tại thời điểm hậu kiểm trả `WinError 10061` (tuân thủ `KHÔNG restart Backend 8001 / Frontend 5174`, giữ nguyên không tự bật lại).

---

## 5. Bước Tiếp Theo Chờ Phê Duyệt Chính Thức Lên Staging `5435`
1. Phê duyệt tạo Pre-D5d-2 Backup Checkpoint trên Staging `5435` + áp dụng `PHASE2C-DBA-D5D2-GATE.sql` (SHA-256 `15f3fc5709ae1167d81a2babafaca35c03ae7ba7de4de30578f1dddf15d4699d`).
2. Chủ dự án tự ký manifest `PHASE2C_D5D2_B2_APPLY` bằng khóa thật `UTT-OWNER-RSA2048-2026` qua `chay_artifact_sql_p2c_d5d2.py sign`.
3. Phê duyệt đăng ký `approved_releases` và chạy `PHASE2C-D5D2-B2-APPLY-DRAFT.sql` một lần duy nhất trên Staging `5435`, sau đó khởi động lại Backend `8001` và chạy `84/84` Pytest (`P2C_D5D_512_B2`).
