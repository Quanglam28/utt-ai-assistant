# PHA 2C-D5b-2 — BÁO CÁO QUẢNG BÁ PDF 4030 & APPLY D5 TRÊN STAGING

## 1. Kết luận tổng hợp
**Trạng thái:** `PHA2C_D5B2_APPLY_4030_PASS`

- **Môi trường đích xác thực:** PostgreSQL Staging `127.0.0.1:5435` | Database `utt_ai_assistant_staging` | `system_identifier = 7714358299993459420`.
- **Chặng 1:** Đã quảng bá PDF `4030/QĐ-ĐHCNGTVT` sang `D:\UTT  CHATBOX\du_lieu\QUYET_DINH_4030_QD_DHCNGTVT.pdf` (giữ nguyên bản cách ly), khớp `1.654.160` bytes và SHA-256 `b226d05c74ae4df10888d4fe1a9e3d031e52afd86babee74e8dc1700b1b9856a`.
- **Chặng 2:** Chủ dự án đã tự ký manifest RSA-2048 qua khóa thật `UTT-OWNER-RSA2048-2026`. Đã xác minh chữ ký (`Verified OK` / `--dry-verify-only`), đăng ký `approved_releases` qua role DBA (`REG_EXIT: 0`), thực thi một lần duy nhất `PHASE2C-D5-APPLY-4030-DRAFT.sql` qua Trusted Runner `chay_artifact_sql_p2c_d5.py` (`EXEC_EXIT: 0`), khởi động lại Backend `127.0.0.1:8001` để đồng bộ chỉ mục RAM (`119` đoạn) và hoàn tất toàn bộ bộ hậu kiểm.

---

## 2. Định danh Phát hành, Chữ ký & Artifact SHA-256

### 2.1. Thông tin Release D5 đã COMMIT
| Trường kiểm toán | Giá trị thực tế |
|---|---|
| `approval_id` | `77dd6022-f536-49c0-8295-0ba0f92fa598` |
| `run_id` | `5bbc4d00-71f2-4a19-bdd6-133a37a5293c` |
| `key_id` | `UTT-OWNER-RSA2048-2026` |
| `pubkey_sha256` | `1e363f2a17e39fd8d2c637c77db6215cb3d4af83d77daadc1d6abc5a25f6184d` |
| `operation_code` / `plan_code` | `PHASE2C_D5_4030_APPLY` / `PHASE2C_D5_4030_APPLY` |
| `script_version` | `PHASE2C-D5-APPLY-4030-V1` |
| `manifest_sha256` | `9e559f288df70fe01cb9d487d99df1e18e27df49f8d7a80b77c367e2a94b1ddc` |
| `signature_sha256` | `19750cefac77c7e470fd2fe47900386a72b06875a029a98bdfe6019c61804385` |
| `issued_at_epoch` .. `expires_at_epoch` | `1797334394` .. `1797336194` (TTL `1800s`) |
| Tệp manifest / chữ ký / SQL đăng ký | `E:\UTT_Approver_Vault\release_p2c_d5\PHASE2C_D5_4030_APPLY.manifest.json`, `.sig`, `dba_register_p2c_d5_4030.sql` |

### 2.2. Đối soát Byte & SHA-256 Artifact & PDF 4030
| Tệp | Kích thước (bytes) | SHA-256 | Trạng thái |
|---|---|---|---|
| PDF 4030 cách ly (`QD_4030_2024_UTT_Hoc_bong_KKHT.pdf`) | `1.654.160` | `b226d05c74ae4df10888d4fe1a9e3d031e52afd86babee74e8dc1700b1b9856a` | Giữ nguyên |
| PDF 4030 vận hành (`du_lieu/QUYET_DINH_4030_QD_DHCNGTVT.pdf`) | `1.654.160` | `b226d05c74ae4df10888d4fe1a9e3d031e52afd86babee74e8dc1700b1b9856a` | Khớp 100% |
| `PHASE2C-D5-APPLY-4030-DRAFT.sql` | `42.868` | `f81549523e585dacd645b720cdde73fb1bcfd199ae853b2defe9edbad15e5204` | Khớp 100% |
| `backend/cong_cu/chay_artifact_sql_p2c_d5.py` | `28.056` | `de7c7922746733af253bd04f8a5942f78f5bbd3ca6f5a72118155cff1e6bb6d4` | Khớp 100% |
| `PHASE2C-D5-TARGETED-UNDO-DRAFT.sql` (chưa chạy) | `6.902` | `e58475854e35169754dc690207fed3becf004640b70ffcb988a098cd3de1b89b` | Giữ nguyên |

---

## 3. Nhật ký Thực thi Chặng 2 & Đồng bộ Backend `8001`

1. **Xác minh chữ ký trước đăng ký:**
   - `openssl.exe dgst -sha256 -verify`: `Verified OK` (exit `0`).
   - `chay_artifact_sql_p2c_d5.py verify-and-exec --dry-verify-only`: `{"verified": true, "executed": false, "approval_id": "77dd6022-f536-49c0-8295-0ba0f92fa598", ...}` (exit `0`).
2. **Đăng ký `approved_releases`:**
   - `psql.exe -X -v ON_ERROR_STOP=1 -h 127.0.0.1 -p 5435 -U utt_dba_breakglass -d utt_ai_assistant_staging -f dba_register_p2c_d5_4030.sql`
   - Kết quả: `REG_EXIT: 0`, output `BEGIN / SET / INSERT 0 1 / RESET / COMMIT`.
3. **Thực thi Apply 4030 qua Trusted Runner (`utt_migrator`):**
   - `chay_artifact_sql_p2c_d5.py verify-and-exec --execution-target STAGING_5435_D5_4030 --db-host 127.0.0.1 --db-port 5435 --db-name utt_ai_assistant_staging --db-user utt_migrator`
   - Kết quả: `EXEC_EXIT: 0`, `{"verified": true, "executed": true, "returncode": 0, ... "stdout": "BEGIN\r\nDO\r\nCOMMIT\r\n"}`.
4. **Đồng bộ chỉ mục RAM Backend `127.0.0.1:8001`:**
   - Khởi động lại sạch daemon FastAPI `8001` (`PID 65016`) với nguyên cấu hình Staging chốt: `MOI_TRUONG=staging`, `BAT_BUOC_MUC_TIEU_STAGING=True`, `CSDL_NGUOI_DUNG=utt_app_runtime`, `CSDL_CONG=5435`, `CHE_DO_XAC_MINH_TEP_GOC=DB_ONLY`, `BAT_BUOC_TEP_GOC_TU_DB=True`, `BAT_LLM=False`, `FAISS_ACTIVE=False`, `DONG_BANG_KHO_TRI_THUC=True`, `CHE_DO_CHIA_DOAN_BO_NHO=DIEU_KHOAN_LIEN_TRANG`, `BAT_SUBCHUNK_DIEU=False`.
   - Log khởi động `task-18004.log`: `>> [KHỞI ĐỘNG] Đã đồng bộ 119 đoạn văn bản vào BM25 & FAISS.` (tăng từ `105` đoạn trước Apply).
   - Endpoints: `GET http://127.0.0.1:8001/` -> HTTP `200`, `GET http://127.0.0.1:8001/openapi.json` -> HTTP `200`, `GET http://127.0.0.1:5174/` -> HTTP `200`.

---

## 4. Kết quả Hậu kiểm Bất biến Database & Runtime Staging `5435`

### 4.1. Bất biến CSDL & Audit sau Apply (truy vấn `READ ONLY`)
| Hạng mục | Giá trị đo được | Kết luận |
|---|---|---|
| `system_identifier` | `7714358299993459420` | Đúng Staging `5435` |
| `kho_hoi_dap` (`tot / CON_HIEU_LUC / CHO_RA_SOAT`) | `150 / 128 / 22` | Không thay đổi trạng thái Q&A |
| `tai_lieu` / `tep_tai_lieu` | `30` / `2` | Chỉ tăng đúng `4030` |
| `hoi_dap_nguon` | `183` (`175 - 4 + 12`) | Khớp `pre=175, inserted=12, post=183` |
| Liên kết `4030` / liên kết `512` nhóm B | `12` / `7` | Nhóm B `7` liên kết nguyên vẹn |
| `STT 52` / `STT 91` | `('CHO_RA_SOAT', 2)` / `('CHO_RA_SOAT', 0)` | Nguyên vẹn |
| `audit_ops` (`releases/consumed/runs/events/files/d5_doc_objs`) | `6 / 6 / 6 / 6 / 2 / 16` | Ghi đủ, `event_seq=6 APPLY affected_rows=37` |
| Tệp tạo mới (`audit_created_files`) | `ma_tep=3b61c417-aa74-5a68-b311-34a903e44d34`, `du_lieu/QUYET_DINH_4030_QD_DHCNGTVT.pdf`, `1.654.160` bytes | Khớp SHA-256 `b226d05c...` |
| Hội thoại (`phien_hoi_thoai / tin_nhan / trich_dan_tin_nhan`) | `10984 / 22470 / 6111` | Không phát sinh bản ghi test |

### 4.2. Kiểm thử Thực thi Runtime, Âm/Dương tính, Benchmark, Scope & Pytest
- **`DB_PHYSICAL` dưới `DB_ONLY`:** nhận đủ **`2` tệp hợp lệ** `['1710/QĐ-ĐHCNGTVT', '4030/QĐ-ĐHCNGTVT']`; **`28/30` tài liệu** thiếu PDF gốc vẫn bị chặn (`BLOCKED_COUNT=28`).
- **6/6 ca HBKKHT dương tính PASS:** toàn bộ 6 câu (`điểm F/kỷ luật`, `loại Khá`, `loại Xuất sắc`, `loại Giỏi`, `K74 loại Giỏi`, `K75 loại Khá`) đều trả `DA_TRA_LOI` kèm trích dẫn `4030/QĐ-ĐHCNGTVT` đã xác minh tệp gốc.
- **9/9 ca âm tính PASS:** toàn bộ 9 câu (`hộ nghèo/cận nghèo cc86bb2f`, `ĐKHP kỳ phụ hè K73 CH-017`, `TKB CNTT 74 CH-025`, `học bổng đầu vào HSG quốc gia`, `Thủ khoa/Á khoa`, `khen thưởng tốt nghiệp`, `học bổng doanh nghiệp 2026`, `miễn 100% học phí`, `con em thương binh/bệnh binh`) đều trả `THIEU_CAN_CU` với `0` trích dẫn.
- **Bảo vệ đích danh:**
  - `CH-017` -> `('THIEU_CAN_CU', 0)`
  - `CH-025` -> `('THIEU_CAN_CU', 0)`
  - Ca hỗn hợp `cc86bb2f-d66d-48c5-b533-c6d4b9dd1a7a` (*"Sinh viên thuộc hộ nghèo, cận nghèo được hỗ trợ chi phí học tập và học bổng ra sao?"*) vẫn giữ liên kết `[None]` và trả `THIEU_CAN_CU` (không bị trả nhầm bằng `4030`).
- **Benchmark 25 câu (`BO_CAU_HOI_KIEM_THU_CHUAN`):** **`13/20` có đáp án** (`DA_TRA_LOI`, tăng từ `12/20` trước Apply) và **`5/5` unanswerable** từ chối đúng (`THIEU_CAN_CU`, `0` trích dẫn).
- **Kiểm thử phạm vi (`SC-01..SC-25`):** **`25/25` PASS**.
- **Pytest toàn bộ 8 bộ test (`UTT_TEST_RELEASE_STAGE=P2C_D5_4030`, Savepoint Rollback trên Staging `5435`):** **`84 passed, 6 warnings in 70.34s`** (exit code `0`).

---

## 5. Tuân thủ & Dự phòng
- Không đụng Production `5432`, Docker `5433`, không thay đổi `BAT_LLM=False` hay `FAISS_ACTIVE=False`, không sửa 7 liên kết `512` ngoài phạm vi và không mở khóa 28 tài liệu thiếu PDF.
- Backup tham chiếu Pre-D5 (`D:\UTT  CHATBOX\backups\staging_p2c_pre_d5_20261214_213530_661034c1`) và script `PHASE2C-D5-TARGETED-UNDO-DRAFT.sql` (SHA-256 `e58475854e35169754dc690207fed3becf004640b70ffcb988a098cd3de1b89b`) được giữ nguyên làm phương án dự phòng nếu có lệnh riêng.
