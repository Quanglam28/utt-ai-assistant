# UTT AI ASSISTANT — RUNBOOK BÀN GIAO DỰ ÁN (HẬU `PHA 2C-D5d-3C`)

- **Phiên bản / Mốc chốt sổ:** `PHA2C_D5D3C_2754_238_PASS`
- **Ngày xuất bản:** `17/12/2026` *(lập trong `PHA 2C-D6-1`, chế độ 100% READ-ONLY trên Staging `5435`)*
- **Lưu ý minh bạch về bản gốc:** Tệp `UTT_AI_ASSISTANT_PROJECT_RUNBOOK_HANDOVER.md` không tồn tại trong thư mục workspace `D:\UTT  CHATBOX` tại thời điểm lập báo cáo; trong kho chỉ có 3 tài liệu bàn giao kỹ thuật cũ hơn (`STEP6-FINAL-HANDOVER.md`, `LIVECHAT-ARCHITECTURE-AND-HANDOVER.md`, `SAFE-OFFLINE-RAG-HANDOVER.md`). Tệp này được tạo mới hoàn toàn làm sổ bàn giao chốt sau mốc `PHA 2C-D5d-3C`, không ghi đè bất kỳ tệp cũ nào.

---

## 1. Môi trường & Dịch vụ Staging đang vận hành

| Thành phần | Đích / Cổng | Định danh / PID | Trạng thái | Ghi chú cấu hình bắt buộc |
|---|---|---:|:---:|---|
| PostgreSQL Staging | `127.0.0.1:5435` (`utt_ai_assistant_staging`) | PID `67432` / `sysid = 7714358299993459420` | **UP** | Đích Staging duy nhất. Không nhầm sang Production `5432` hoặc Docker `5433`. Tài khoản superuser cũ `utt_ung_dung` đã bị khóa đường đăng nhập (A4b). |
| Backend FastAPI Staging | `http://127.0.0.1:8001` | PID `93176` *(task-18726)* | **HTTP 200** | `/` và `/openapi.json` trả `200`. Đồng bộ **`142` đoạn văn bản** vào RAM BM25 (`119 + 11 (2754) + 12 (238)`). Giữ `CSDL_NGUOI_DUNG=utt_app_runtime`, `MOI_TRUONG=staging`, `BAT_BUOC_MUC_TIEU_STAGING=True`, `CHE_DO_XAC_MINH_TEP_GOC=DB_ONLY`, `BAT_BUOC_TEP_GOC_TU_DB=True`, `BAT_LLM=False`, `FAISS_ACTIVE=False`, `DONG_BANG_KHO_TRI_THUC=True`, `CHE_DO_CHIA_DOAN_BO_NHO=DIEU_KHOAN_LIEN_TRANG`, `BAT_SUBCHUNK_DIEU=False`. |
| Frontend Vite Staging | `http://127.0.0.1:5174` | PID `44312` | **HTTP 200** | Kết nối tới Backend Staging `8001`. |
| PostgreSQL Cô lập *(Lab)* | `127.0.0.1:5438` | PID `93684` / `sysid = 7719108662472740996` | **UP** | Chỉ dùng cho restore test backup và mô phỏng 3 chặng (Pre-Apply / Post-Apply / Post-Undo). |

---

## 2. Baseline CSDL & Kiểm thử Hậu `PHA 2C-D5d-3C`

Xác minh trực tiếp bằng `utt_app_runtime` trong giao dịch `SET TRANSACTION READ ONLY`:

- `system_identifier`: `7714358299993459420`
- `kho_hoi_dap`: **`150`** Q&A = **`125 CON_HIEU_LUC` / `25 CHO_RA_SOAT`**
- `tai_lieu`: **`32`** *(4 `DB_PHYSICAL`, 28 thiếu PDF gốc bị chặn an toàn dưới `DB_ONLY`)*
- `tep_tai_lieu`: **`4`** *(tương ứng 4 tệp PDF vật lý trong `D:\UTT  CHATBOX\du_lieu\`)*
- `hoi_dap_nguon`: **`208`** liên kết; **`0` liên kết `512/QD-DHCNGTVT-CTHSSV` còn lại trên toàn DB**
- Bất biến đặc biệt:
  - `STT 52`: `CHO_RA_SOAT`, `2` liên kết
  - `STT 91`: `CHO_RA_SOAT`, `0` liên kết
  - 3 UUID Nhóm B2 (`6e15d902`, `7c2ae4cc`, `a4b694c8`): `CHO_RA_SOAT`, `0` liên kết *(đã gỡ trong D5d-2)*
  - 4 UUID `4030` (HBKKHT): giữ `12` liên kết
- Bảng hội thoại: `phien_hoi_thoai = 10986`, `tin_nhan = 22476`, `trich_dan_tin_nhan = 6111`
- `audit_ops` *(theo báo cáo `PHA 2C-D5d-3C`, `utt_app_runtime` bị chặn đọc bảng này theo đúng RBAC ít quyền)*: **`(8, 8, 8, 8, 4, 22, 11)`** (`approved_releases=8`, `consumed_approvals=8`, `audit_runs=8`, `audit_events=8`, `audit_created_files=4`, `audit_before_image_qa_v2=22`, `audit_before_image_links=11`)
- Chỉ mục RAM BM25 Backend `8001`: **`142` đoạn**
- Kết quả kiểm thử đã khóa:
  - Pytest (stage `P2C_D5D3_2754_238` trong `conftest.py`): **`90/90` PASS** (`78.01s`)
  - Bộ phạm vi (scope): **`25/25` PASS**
  - Benchmark `BO_CAU_HOI_KIEM_THU_CHUAN`: **`14/20` câu có đáp án (`DA_TRA_LOI`, bao gồm `CH-014`) + `5/5` câu không có đáp án bị từ chối đúng (`THIEU_CAN_CU`)**

---

## 3. Kho Khóa Ký RSA-2048 & Đường dẫn Vault mới

Do ổ `E:` đã được gộp vào ổ `D:`, toàn bộ Vault khóa phê duyệt hiện nằm tại:

- **Thư mục Vault:** `D:\Ổ e cũ\UTT_Approver_Vault\`
- **Khóa công khai:** [utt_owner_rsa2048_public.pem](file:///D:/%E1%BB%94%20e%20c%C5%A9/UTT_Approver_Vault/utt_owner_rsa2048_public.pem)
- **Khóa riêng mã hóa:** `D:\Ổ e cũ\UTT_Approver_Vault\utt_owner_rsa2048_enc.pem` *(CHỈ Chủ dự án tự mở bằng passphrase tương tác trong PowerShell riêng; Antigravity tuyệt đối không đọc/mở)*
- `key_id`: `UTT-OWNER-RSA2048-2026`
- `pubkey_sha256` (SPKI DER): `1e363f2a17e39fd8d2c637c77db6215cb3d4af83d77daadc1d6abc5a25f6184d`

---

## 4. 4 Tệp PDF Vật lý `DB_PHYSICAL` trong `D:\UTT  CHATBOX\du_lieu\`

| # | Số hiệu | Tệp vật lý (`D:\UTT  CHATBOX\du_lieu\`) | Kích thước (bytes) | SHA-256 | Số đoạn (`doan`) | `tai_lieu` / `phien_ban` / `tep` UUID |
|---:|---|---|---:|---|---:|---|
| 1 | `1710/QĐ-ĐHCNGTVT` | [QUYET_DINH_1710_QD_DHCNGTVT.pdf](file:///D:/UTT%20%20CHATBOX/du_lieu/QUYET_DINH_1710_QD_DHCNGTVT.pdf) | `1,021,476` | `1e478b5b1f01365b5560d0fa93af31f71e72e2d1219a5cc95c81828aca802bab` | `30` | `tl: 437e269e-8acc-4cca-8973-aa1cdb9bf4d9` / `pb: 0bfb5194-97e0-4e31-84d3-1deef5e75253` |
| 2 | `4030/QĐ-ĐHCNGTVT` | [QUYET_DINH_4030_QD_DHCNGTVT.pdf](file:///D:/UTT%20%20CHATBOX/du_lieu/QUYET_DINH_4030_QD_DHCNGTVT.pdf) | `1,654,160` | `b226d05c74ae4df10888d4fe1a9e3d031e52afd86babee74e8dc1700b1b9856a` | `6` | `tl: 76b2cd94-37c7-5fbd-8b98-7d9a3619bead` |
| 3 | `2754/QĐ-ĐHCNGTVT` | [QUYET_DINH_2754_QD_DHCNGTVT.pdf](file:///D:/UTT%20%20CHATBOX/du_lieu/QUYET_DINH_2754_QD_DHCNGTVT.pdf) | `1,788,500` | `52f61b17eb1702efc471479dfa58706bf611661389d716bf528268af7bbb44de` | `11` | `tl: 1abe8b3b-0119-5bca-8d18-34ab6ba9e0d9` / `pb: 8702788c-42cb-59d4-a4d0-6a01d68608cc` / `tep: 1fe3131b-8387-59db-9dc4-53bb217e801f` |
| 4 | `238/2025/NĐ-CP` | [NGHI_DINH_238_2025_ND_CP.pdf](file:///D:/UTT%20%20CHATBOX/du_lieu/NGHI_DINH_238_2025_ND_CP.pdf) | `1,625,263` | `b9bb871fa524482a1f61d48ba953c0ae5f776326df34292298cf7ce0d2bf5c46` | `12` | `tl: 9ef286c1-0636-51e6-8ca3-f5ff11c9be2e` / `pb: 79113b3f-0193-5680-998f-343ae8af22c3` / `tep: 5bbcfbba-1ee4-5d08-8445-742110e28ed4` |

*(Ghi chú: 2 tệp kiểm thử `TEST_DOC_*` trong `du_lieu/tai_lieu_goc/` không thuộc `tep_tai_lieu` vận hành.)*

---

## 5. Lịch sử Giao dịch Đã Ký (`approval_id` / `run_id`) & Backup Checkpoints

### 5.1. Lịch sử 8 giao dịch COMMIT trên Staging `5435`
*(Các `approval_id`/`run_id` dưới đây trích từ báo cáo nghiệm thu từng pha và nhật ký chốt sổ; do `utt_app_runtime` không có quyền `SELECT` bảng `audit_ops`, không truy vấn trực tiếp `audit_ops` bằng `utt_dba_breakglass` trong pha READ-ONLY này.)*

| # | Pha / Mốc | Nội dung chính | `approval_id` | `run_id` | Báo cáo tham chiếu |
|---:|---|---|---|---|---|
| 1 | `B2-K2c` | Apply V3: thêm 21 liên kết nguồn (`136 -> 157`) | `912114cb-cac4-441b-a050-1cb5d9d5c011` | `93cc3e82-4d46-479b-be89-8b3d8687b71d` | Nhật ký B2 Closeout (`13/12/2026`) |
| 2 | `PHA 2B-P2c-2` | Kích hoạt 8 Q&A loại A (`115/35 -> 123/27`) | *(lưu trong `audit_ops` Staging)* | `8cff6ee5-96f3-4b1c-b715-9706691de3fd` | Nhật ký P2c-2 (`13/12/2026`) |
| 3 | `PHA 2C-D2b` | Sửa 6 Q&A & thêm 18 liên kết (`157 -> 175`) | *(lưu trong `audit_ops` Staging)* | *(lưu trong `audit_ops` Staging)* | Nhật ký D2b (`13/12/2026`) |
| 4 | `PHA 2C-D3b-2` | Kích hoạt 5 Q&A (`123/27 -> 128/22`) | *(lưu trong `audit_ops` Staging)* | *(lưu trong `audit_ops` Staging)* | Nhật ký D3b-2 (`14/12/2026`) |
| 5 | `PHA 2C-D4b-2b` | Đăng ký PDF `1710` (`tep_tai_lieu: 0 -> 1`) | `789f2bd8-bfc5-4e15-a9b4-ddbf62f29c62` | `1c7d9204-e7bf-4e79-82d4-eaaf97cad4d8` | [PHA2C-D4B2B-REGISTER-1710-REPORT.md](file:///D:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/PHA2C-D4B2B-REGISTER-1710-REPORT.md) |
| 6 | `PHA 2C-D5b-2` | Nạp PDF `4030` (`tep=2`, `hdn=183`) | `77dd6022-f536-49c0-8295-0ba0f92fa598` | `5bbc4d00-71f2-4a19-bdd6-133a37a5293c` | [PHA2C-D5B2-APPLY-4030-STAGING-REPORT.md](file:///D:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/PHA2C-D5B2-APPLY-4030-STAGING-REPORT.md) |
| 7 | `PHA 2C-D5d-2` | Gỡ 3 liên kết `512` Nhóm B2 & đưa về `CHO_RA_SOAT` (`125/25`, `hdn=180`) | `9d7b7dfa-3c21-4daa-84b5-5310acab1d72` | `e8831502-e9f4-415f-976a-b030123abe10` | [PHA2C-D5D2-B2-STAGING-REPORT.md](file:///D:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/PHA2C-D5D2-B2-STAGING-REPORT.md) |
| 8 | `PHA 2C-D5d-3C` | Nạp PDF `2754` & `238`, gỡ 4 liên kết `512` cuối cùng (`tl=32`, `tep=4`, `hdn=208`) | `17e79d38-ac98-417c-802c-1c88fb01343a` | `d11f9464-bdc4-443b-b1ac-85229432da0d` | [PHA2C-D5D3C-2754-238-STAGING-REPORT.md](file:///D:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/PHA2C-D5D3C-2754-238-STAGING-REPORT.md) |

*(Mỗi giao dịch tương ứng 1 `approval_id` / 1 `run_id`, khớp tổng `audit_runs = 8`.)*

### 5.2. 3 Backup Checkpoints gần nhất (đều đã restore test `PASS` trên `5438`)

| Checkpoint | Thư mục (`D:\UTT  CHATBOX\backups\`) | Tệp `.dump` (bytes) | SHA-256 tệp `.dump` |
|---|---|---:|---|
| `pre_d5` *(trước `4030`)* | [staging_p2c_pre_d5_20261214_213530_661034c1](file:///D:/UTT%20%20CHATBOX/backups/staging_p2c_pre_d5_20261214_213530_661034c1) | `3,263,365` | `523bdd3af88093008aab42c90d6812f95c58bb2d2221adf7b7b93042949a8422` |
| `pre_d5d2` *(trước Nhóm B2)* | [staging_p2c_pre_d5d2_20261215_214741](file:///D:/UTT%20%20CHATBOX/backups/staging_p2c_pre_d5d2_20261215_214741) | `3,306,424` | `c25225a1ef5ebaf92e1f2034d13582af881958569c740ffac6e8884103c61a27` |
| `pre_d5d3` *(trước `2754`/`238`)* | [staging_p2c_pre_d5d3_20261217_152005](file:///D:/UTT%20%20CHATBOX/backups/staging_p2c_pre_d5d3_20261217_152005) | `3,327,477` | `e5a575996f4085db053c58362f220e01563cb027d042b1286433836798a19bbc` |

*(Các checkpoint cũ hơn vẫn được bảo toàn nguyên vẹn: `staging_b1_20261212`, `staging_b2_post_apply_20261213`, `staging_p2_pre_dba_gate_20261213_1902`, `staging_p2c_pre_dba_gate_20261213_2243`, `staging_p2c_post_d2b_20261213_2334`, `staging_p2c_pre_d4_20261214_1251`.)*

---

## 6. Danh mục Runtime Guard Đang Hoạt Động (`G1–G11`)

- **G1:** Nhận diện TBCHT & dấu phẩy/chấm thập phân khi xét điều kiện HBKKHT (`4030`).
- **G2:** Phân loại học bổng & tách đa ý định (chặn `4030` cho học bổng doanh nghiệp/tài trợ/đầu vào/khen thưởng tốt nghiệp).
- **G3:** Phân biệt học bổng (`4030`) với chính sách học phí / MGHP / HTCPHT.
- **G4:** Không kéo nhầm `4030` vào câu hỏi ĐKHP / kỳ phụ hè (`CH-017`).
- **G5:** Chặn `1710`/`368`/`4030` cho câu hỏi thang/xếp loại điểm rèn luyện.
- **G6:** Bảo vệ nhánh quy đổi điểm hệ 10 / điểm chữ / thang 4 (bao gồm biến thể `K73`).
- **G7:** Chặn chéo 2 chiều `2754`/`238` ↔ `4030` và các miền học vụ/lịch sử/mức thu tín chỉ chung; giữ ngoại lệ duy nhất cho `"học bổng"` kèm `"khuyết tật"` + `"hộ nghèo"/"cận nghèo"` (Điều 7 QĐ `2754`).
- **G8:** Chặn mốc sai lịch sử `512` (`81%`, `21%`, `50% đến 70%`, `Phòng Công tác HSSV`, `30 ngày`, `512/QD`) và tách bạch đối tượng MGHP.
- **G9:** Phân định chuyển tiếp năm học chính sách (`NAM_2024_2025` vs `TU_2025_2027` từ `03/09/2025` vs `CHUYEN_TIEP` vs `NGOAI_PHAM_VI_NAM`).
- **G10:** Không chặn nhầm câu hỏi MGHP/HTCPHT kèm năm `2026`/`2027`; chuẩn hóa tương đương `"miễn 100% học phí"` → `"miễn học phí"`; lọc sạch vỏ `2677/QĐ-ĐHCNGTVT` và giữ nguyên ranh giới chunk trong `dong_bo_chi_muc.py`.
- **G11:** Xóa sạch hardcode `"512"` khỏi `bo_tim_kiem.py` và `bo_reranker.py`; cập nhật regex số hiệu `4030|2754|238` trong `bo_danh_gia_can_cu.py`.

---

## 7. Danh mục 28/32 Tài liệu Thiếu PDF Gốc (Đang bị chặn dưới `DB_ONLY`)

Tổng cộng `32 - 4 = 28` tài liệu chưa có tệp vật lý trong `tep_tai_lieu` (trong đó **`27` tài liệu còn `>= 1` liên kết Q&A**, **`1` tài liệu `0` liên kết (`512`)**, và **`2` tài liệu `NOI_BO_CAN_BO` bị khóa `BLOCKED` vĩnh viễn**):

| # | Số hiệu | `pham_vi_truy_cap` | Q&A | Liên kết | Đoạn | Ghi chú / Trạng thái |
|---:|---|---|---:|---:|---:|---|
| 1 | `01/DA-DHCNGTVT-2025` | `CONG_KHAI` | 23 | 23 | 4 | **P2** — Kiểm toán trong `PHA 2C-D6-1` (thiếu PDF gốc) |
| 2 | `01/GT-DHCNGTVT` | `CONG_KHAI` | 13 | 13 | 3 | Thiếu PDF gốc |
| 3 | `215/QD-DHCNGTVT-KTX` | `CONG_KHAI` | 7 | 7 | 1 | Thiếu PDF gốc |
| 4 | `1672/QĐ-ĐHCNGTVT-KTĐBCL` | `CONG_KHAI` | 6 | 6 | 1 | Thiếu PDF gốc |
| 5 | `456/TB-DHCNGTVT-TCKT` | `CONG_KHAI` | 6 | 6 | 2 | Thiếu PDF gốc (mức thu học phí 2024–2025) |
| 6 | `312/TB-HĐTS-2025` | `CONG_KHAI` | 5 | 5 | 1 | **P3** — Kiểm toán trong `PHA 2C-D6-1` (thiếu PDF gốc) |
| 7 | `689/QD-DHCNGTVT-KHCN` | `CONG_KHAI` | 5 | 5 | 2 | Thiếu PDF gốc |
| 8 | `845/QĐ-ĐHCNGTVT-VP` | `CONG_KHAI` | 5 | 5 | 1 | Thiếu PDF gốc (một cửa điện tử) |
| 9 | `3318/QC-ĐHCNGTVT` | **`NOI_BO_CAN_BO`** | 4 | 4 | 1 | **BLOCKED vĩnh viễn (nội bộ)** |
| 10 | `3789/QĐ-ĐHCNGTVT` | `CONG_KHAI` | 4 | 4 | 1 | Thiếu PDF gốc |
| 11 | `4027/QĐ-ĐHCNGTVT` | `CONG_KHAI` | 4 | 4 | 1 | Thiếu PDF gốc |
| 12 | `782/HD-ĐT-2024` | `CONG_KHAI` | 4 | 4 | 1 | Thiếu PDF gốc |
| 13 | `102/QC-DHCNGTVT-NB` | **`NOI_BO_CAN_BO`** | 3 | 3 | 2 | **BLOCKED vĩnh viễn (nội bộ)** |
| 14 | `128/HD-TCKT-2024` | `CONG_KHAI` | 3 | 3 | 1 | Thiếu PDF gốc |
| 15 | `1453/QĐ-ĐHCNGTVT` | `CONG_KHAI` | 3 | 3 | 1 | Thiếu PDF gốc |
| 16 | `1892/QĐ-ĐHCNGTVT-ĐT` | `CONG_KHAI` | 3 | 3 | 2 | Thiếu PDF gốc |
| 17 | `2104/QC-ĐHCNGTVT-TCCB` | `CONG_KHAI` | 3 | 3 | 1 | Thiếu PDF gốc |
| 18 | `3827/QĐ-ĐHCNGTVT` | `CONG_KHAI` | 3 | 3 | 1 | Thiếu PDF gốc |
| 19 | `921/TB-CTHSSV-2024` | `CONG_KHAI` | 3 | 3 | 1 | Thiếu PDF gốc |
| 20 | `12/QC-HĐT-2023` | `CONG_KHAI` | 2 | 2 | 1 | Thiếu PDF gốc |
| 21 | `1439/QĐ-ĐHCNGTVT` | `CONG_KHAI` | 2 | 2 | 1 | Thiếu PDF gốc |
| 22 | `1441/QĐ-ĐHCNGTVT` | `CONG_KHAI` | 2 | 2 | 1 | Thiếu PDF gốc |
| 23 | `1457/QĐ-ĐHCNGTVT` | `CONG_KHAI` | 2 | 2 | 1 | Thiếu PDF gốc |
| 24 | `542/TB-CTHSSV-2024` | `CONG_KHAI` | 2 | 2 | 1 | Thiếu PDF gốc |
| 25 | `108/TB-TCKT-2025` | `CONG_KHAI` | 1 | 1 | 1 | Thiếu PDF gốc |
| 26 | `1545/QĐ-ĐHCNGTVT` | `CONG_KHAI` | 1 | 1 | 1 | Thiếu PDF gốc |
| 27 | `368/QĐ-ĐHCNGTVT` | `CONG_KHAI` | 1 | 1 | 4 | Thiếu PDF gốc |
| 28 | `512/QD-DHCNGTVT-CTHSSV` | `CONG_KHAI` | **0** | **0** | 2 | Đã cô lập sạch (`0` liên kết sau `D5d-3C`) |

---

## 8. Quy tắc Vận hành Cốt lõi Cho Các Pha Tiếp Theo

1. **Khóa `sysid` & môi trường:** Mọi thao tác ghi đều chỉ được chạy sau khi xác nhận đúng `127.0.0.1:5435` và `system_identifier = 7714358299993459420`; không tự chuyển sang `5432` hay `5433`.
2. **Ít quyền (`Least Privilege`):** Kiểm toán đọc chỉ dùng `utt_app_runtime` + `SET TRANSACTION READ ONLY`. Không dùng `utt_dba_breakglass` khi không có phê duyệt riêng.
3. **Ký số bắt buộc:** Mọi thay đổi tri thức/liên kết đều đi qua chuỗi `Backup + Restore test 5438` → `DBA Gate` → `Trusted Runner` + chữ ký RSA-2048 (`UTT-OWNER-RSA2048-2026`, TTL `1800s`) do Chủ dự án tự ký tương tác.
4. **Không coi HTML/DOCX là PDF gốc:** Dưới `DB_ONLY`, chỉ đăng ký vào `tep_tai_lieu` các tệp PDF chính thức có thể kiểm chứng SHA-256 và đối chiếu điều/khoản.
