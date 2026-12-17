# PHA 2C-D5d-3C — BÁO CÁO TRIỂN KHAI CHÍNH THỨC `2754/QĐ-ĐHCNGTVT` & `238/2025/NĐ-CP` TRÊN STAGING `5435`

- **Giai đoạn:** `PHA 2C-D5d-3C` *(Chặng 1 + Chặng 2)*
- **Trạng thái tổng thể:** `PASS` *(COMMIT thành công trên PostgreSQL Staging `127.0.0.1:5435`; Backend `8001` đã khởi động lại sạch nạp Guard `G7–G11` và đồng bộ `142` đoạn RAM BM25; hậu kiểm toàn diện `PASS`; `0` dòng hội thoại test phát sinh)*
- **Ngày thực hiện:** `17/12/2026`
- **Phạm vi tác động:** Chỉ trên PostgreSQL Staging `127.0.0.1:5435` (`system_identifier = 7714358299993459420`), `D:\UTT  CHATBOX\du_lieu\` và Backend Staging `127.0.0.1:8001`. Production `5432`, Docker `5433`, Frontend `5174` và `28/32` tài liệu thiếu PDF không bị tác động.

---

## 1. Môi trường & Dịch vụ Staging sau triển khai

| Thành phần | Địa chỉ / Đích | PID | Trạng thái | Ghi chú cấu hình |
|---|---|---:|:---:|---|
| PostgreSQL Staging | `127.0.0.1:5435` (`utt_ai_assistant_staging`) | `67432` | **UP** | `system_identifier = 7714358299993459420` |
| Backend FastAPI Staging | `http://127.0.0.1:8001` | **`93176`** *(mới)* | **HTTP 200** | Đã dừng PID cũ `88492`; `/` và `/openapi.json` trả HTTP `200`; đồng bộ **`142` đoạn văn bản** vào RAM BM25 (`119 + 11 (2754) + 12 (238)`). Giữ nguyên `utt_app_runtime`, `MOI_TRUONG=staging`, `CHE_DO_XAC_MINH_TEP_GOC=DB_ONLY`, `BAT_BUOC_TEP_GOC_TU_DB=True`, `BAT_LLM=False`, `FAISS_ACTIVE=False`, `DONG_BANG_KHO_TRI_THUC=True`, `CHE_DO_CHIA_DOAN_BO_NHO=DIEU_KHOAN_LIEN_TRANG`, `BAT_SUBCHUNK_DIEU=False`. |
| Frontend Vite Staging | `http://127.0.0.1:5174` | `44312` | **HTTP 200** | Giữ nguyên, không restart. |

---

## 2. Backup Checkpoint Pre-D5d-3 & Restore Test Cô lập (`5438`)

Thư mục backup mới (không ghi đè pre-D4/pre-D5/pre-D5d-2): [staging_p2c_pre_d5d3_20261217_152005](file:///D:/UTT%20%20CHATBOX/backups/staging_p2c_pre_d5d3_20261217_152005)

| Tệp | Kích thước (bytes) | SHA-256 | Kết quả |
|---|---:|---|---|
| [utt_ai_assistant_staging_pre_d5d3.dump](file:///D:/UTT%20%20CHATBOX/backups/staging_p2c_pre_d5d3_20261217_152005/utt_ai_assistant_staging_pre_d5d3.dump) | `3,327,477` | `e5a575996f4085db053c58362f220e01563cb027d042b1286433836798a19bbc` | `pg_dump` exit `0`; `pg_restore --exit-on-error` trên `5438` (`sysid = 7719108662472740996`) exit `0`, khớp 100% baseline (`qa=(150, 125, 25)`, `tl=30`, `tep=2`, `hdn=180`, `conv=(10986, 22476, 6111)`) |
| [globals_no_passwords.sql](file:///D:/UTT%20%20CHATBOX/backups/staging_p2c_pre_d5d3_20261217_152005/globals_no_passwords.sql) | `1,241` | `910385a25e2bf01d043e85ab91ea43824327a38869a46fcea4b3a4d06b08cb18` | `pg_dumpall --globals-only --no-role-passwords` exit `0` |
| [metadata_pre_d5d3.json](file:///D:/UTT%20%20CHATBOX/backups/staging_p2c_pre_d5d3_20261217_152005/metadata_pre_d5d3.json) | `1,452` | `ca3566daf5a5711bbb641951a6f0ca12f27e09b462454821b67c20896fa4d491` | Hợp lệ |
| [SHA256SUMS.txt](file:///D:/UTT%20%20CHATBOX/backups/staging_p2c_pre_d5d3_20261217_152005/SHA256SUMS.txt) | `288` | `cd90c21c01bcf2acadb1dc7b98c0512378e38002159ed1cfb15b06609853ebda` | Hợp lệ |

---

## 3. DBA Gate D5d-3, Quảng bá PDF & Xác minh Chữ ký RSA-2048

- **Khóa 17/17 tệp đầu vào (trước Chặng 1):** Khớp **100%** kích thước & SHA-256 (2 PDF nguồn, 4 artifact D5d-3, 7 tệp runtime `G7–G11`, 4 tệp kiểm thử theo báo cáo [PHA2C-D5D3B-GUARD-AND-ISOLATED-5438-REPORT.md](file:///D:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/PHA2C-D5D3B-GUARD-AND-ISOLATED-5438-REPORT.md)).
- **Áp dụng DBA Gate D5d-3 ([PHASE2C-DBA-D5D3-GATE.sql](file:///D:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/PHASE2C-DBA-D5D3-GATE.sql)):** `GATE_D5D3_STAGING_EXIT = 0` (`COMMIT`), `sec_fns = 16`, `trgs = 53`, dữ liệu Staging bất biến.
- **Quảng bá 2 PDF vào `du_lieu/` (giữ nguyên bản gốc tại `pha2c_d5b1a\`):**
  - [QUYET_DINH_2754_QD_DHCNGTVT.pdf](file:///D:/UTT%20%20CHATBOX/du_lieu/QUYET_DINH_2754_QD_DHCNGTVT.pdf) (`1,788,500` B | `52f61b17eb1702efc471479dfa58706bf611661389d716bf528268af7bbb44de`)
  - [NGHI_DINH_238_2025_ND_CP.pdf](file:///D:/UTT%20%20CHATBOX/du_lieu/NGHI_DINH_238_2025_ND_CP.pdf) (`1,625,263` B | `b9bb871fa524482a1f61d48ba953c0ae5f776326df34292298cf7ce0d2bf5c46`)
  - Hàm kiểm tra tệp vật lý của [chay_artifact_sql_p2c_d5d3.py](file:///D:/UTT%20%20CHATBOX/backend/cong_cu/chay_artifact_sql_p2c_d5d3.py) báo **PASS**.
- **Chữ ký RSA-2048 & Bộ release (`D:\Ổ e cũ\UTT_Approver_Vault\release_p2c_d5d3\`):**
  - Khóa công khai: [utt_owner_rsa2048_public.pem](file:///D:/%E1%BB%94%20e%20c%C5%A9/UTT_Approver_Vault/utt_owner_rsa2048_public.pem) (`key_id = UTT-OWNER-RSA2048-2026`, `pubkey_sha256 = 1e363f2a17e39fd8d2c637c77db6215cb3d4af83d77daadc1d6abc5a25f6184d`). Không đọc khóa riêng mã hóa hay passphrase.
  - [PHASE2C_D5D3_2754_238_APPLY.manifest.json](file:///D:/%E1%BB%94%20e%20c%C5%A9/UTT_Approver_Vault/release_p2c_d5d3/PHASE2C_D5D3_2754_238_APPLY.manifest.json): `884` B | SHA-256 `cd1208989d9b04848cbc127b0f59df94669eb6574935fbd2db25b77b803aa65e` (`iat = 1797495688`, `exp = 1797497488`).
  - [PHASE2C_D5D3_2754_238_APPLY.manifest.sig](file:///D:/%E1%BB%94%20e%20c%C5%A9/UTT_Approver_Vault/release_p2c_d5d3/PHASE2C_D5D3_2754_238_APPLY.manifest.sig): `256` B | SHA-256 `658e985892eb2484d0df4069e310cc47d286aac93abfd74503ca5e3721e5e800`.
- **Mã định danh giao dịch & Mã thoát thực thi:**
  - `approval_id = 17e79d38-ac98-417c-802c-1c88fb01343a`
  - `run_id = d11f9464-bdc4-443b-b1ac-85229432da0d`
  - `OPENSSL_EXIT = 0` (`Verified OK`)
  - `DRY_EXIT = 0` (`verified: true`)
  - `REG_EXIT = 0` (`utt_dba_breakglass` qua UTF-8 stdin tới `psql.exe`: `BEGIN / SET / INSERT 0 1 / RESET / COMMIT`)
  - `EXEC_EXIT = 0` (`utt_migrator` qua Trusted Runner D5d-3: `verified=True`, `executed=True`, `stdout="BEGIN\r\nDO\r\nCOMMIT\r\n"`)

---

## 4. Hậu kiểm Toàn diện trên Staging `5435`

### 4.1. Bất biến CSDL (`READ ONLY`)
- `system_identifier`: `7714358299993459420`
- `kho_hoi_dap`: `150` Q&A = **`125 CON_HIEU_LUC` / `25 CHO_RA_SOAT`**
- `tai_lieu`: **`32`** (`+2`: `2754/QĐ-ĐHCNGTVT`, `238/2025/NĐ-CP`)
- `tep_tai_lieu`: **`4`** (`1710`, `4030`, `2754`, `238`)
- `hoi_dap_nguon`: **`208`** (`180 - 4 + 32`); **`0` liên kết `512` còn lại trên toàn DB**
- `STT 52`: `('CHO_RA_SOAT', 2)`; `STT 91`: `('CHO_RA_SOAT', 0)`
- `3/3` UUID Nhóm B2 (`6e15d902`, `7c2ae4cc`, `a4b694c8`): `('CHO_RA_SOAT', 0)`
- `4/4` UUID `4030`: giữ nguyên `12` liên kết
- Bảng hội thoại (trước & sau toàn bộ kiểm thử Savepoint Rollback): **`(10986, 22476, 6111)`** (`0` dòng phát sinh)
- `audit_ops`: **`(8, 8, 8, 8, 4, 22, 11)`** (`approved_releases=8`, `consumed_approvals=8`, `audit_runs=8`, `audit_events=8`, `audit_created_files=4`, `audit_before_image_qa_v2=22`, `audit_before_image_links=11`)

### 4.2. Kiểm thử Runtime & Pytest (Savepoint Rollback trên `5435`)

| Hạng mục kiểm thử | Kết quả | Chi tiết |
|---|---|---|
| `DB_PHYSICAL` | **PASS (`4/32`)** | Hợp lệ: `1710/QĐ-ĐHCNGTVT`, `238/2025/NĐ-CP`, `2754/QĐ-ĐHCNGTVT`, `4030/QĐ-ĐHCNGTVT`; **`28/32`** tài liệu thiếu PDF bị chặn |
| `4/4` UUID Nhóm A | **PASS (`4/4`)** | Đều trả `DA_TRA_LOI`, `0` trích dẫn `4030`, `0` `"2677"`, `0` mốc sai `512`; top-4 trích dẫn: `0075b5f1` (`2754, 238, 238, 2754`), `1d0f9096` (`2754, 238, 238, 2754`), `3a260751` (`238, 238, 2754, 2754`), `cc86bb2f` (`2754, 2754, 238, 238`, nêu rõ vế HB doanh nghiệp `"chưa có đủ căn cứ"`) |
| `G10` câu hỏi năm `2026` | **PASS** | Miễn/giảm học phí `2026` → `DA_TRA_LOI`; mức thu tín chỉ `2026` → `THIEU_CAN_CU` |
| `6/6` HBKKHT dương tính `4030` | **PASS (`6/6`)** | Toàn bộ trả `DA_TRA_LOI` |
| `3/3` Nhóm B2 + `CH-017` + `CH-025` | **PASS** | Toàn bộ trả `THIEU_CAN_CU` |
| Pytest (`UTT_TEST_RELEASE_STAGE=P2C_D5D3_2754_238`) | **PASS (`90/90`)** | `90 passed in 78.01s (0:01:18)` (`EXIT = 0`) |
| Kiểm thử phạm vi (`scope_cases`) | **PASS (`25/25`)** | `0` sai lệch |
| Benchmark chuẩn (`BO_CAU_HOI_KIEM_THU_CHUAN`) | **PASS (`14/20 + 5/5`)** | `CH-014 = DA_TRA_LOI`, `5/5` câu không có đáp án từ chối đúng |

---

## 5. Kết luận

Triển khai chính thức **PHA 2C-D5d-3C** trên PostgreSQL Staging `127.0.0.1:5435` và Backend Staging `127.0.0.1:8001` đã hoàn tất an toàn và **PASS 100%**. Không chạy Targeted Undo (`PHASE2C-D5D3-2754-238-TARGETED-UNDO-DRAFT.sql`) hay restore backup trừ khi có phê duyệt riêng.
