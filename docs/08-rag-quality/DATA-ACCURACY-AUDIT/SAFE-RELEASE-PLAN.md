# KẾ HOẠCH LÀM SẠCH DỮ LIỆU CÓ KIỂM SOÁT & PHÁT HÀNH AN TOÀN (SAFE RELEASE PLAN)

**Dự án:** UTT AI Assistant  
**Môi trường kiểm chứng:** Staging (`127.0.0.1:5435/utt_ai_assistant_staging`, Backend `127.0.0.1:8001`, Frontend `127.0.0.1:5174`, `BAT_LLM=False`, `FAISS_ACTIVE=False`)  
**Trạng thái dữ liệu hiện tại:** **GIỮ NGUYÊN 100%** (`115 CON_HIEU_LUC / 35 CHO_RA_SOAT`, `hoi_dap_nguon = 136`, `doan_tai_lieu = 71`, `tep_tai_lieu = 0`; tệp gốc `du_lieu/kho_hoi_dap.json` và Docker `5433` không chạm tới).  
**Trạng thái phê duyệt:** **CHỜ PHÊ DUYỆT (`CHO_PHE_DUYET`) — CHƯA THỰC THI BẤT KỲ LỆNH `INSERT / UPDATE / DELETE` NÀO.**

---

## 1. THỐNG KÊ CHÍNH XÁC CÁC CÂU RỦI RO TRÊN STAGING (`5435`)

Đối chiếu 1-1 theo `ma_qa` (UUID) giữa `du_lieu/kho_hoi_dap.json` (150 Q&A) và bảng `kho_hoi_dap` trên PostgreSQL Staging `5435` (chi tiết từng bản ghi tại `ACTIVE-QA-RISK-MATRIX.csv`):

### 1.1. Có bao nhiêu câu sai hoặc lỗi thời VẪN ĐANG `CON_HIEU_LUC` trên Staging?

**KHÔNG phải toàn bộ 40 câu sai/lỗi thời đều đang hoạt động trên Staging.** Kết quả đếm tách biệt theo `ma_qa`:

| Nhóm kiểm toán (4 nhóm) | Tổng số (150 câu) | Đang `CON_HIEU_LUC` trên Staging `5435` | Đang `CHO_RA_SOAT` trên Staging `5435` | Giải thích sự khác biệt giữa JSON gốc và Staging `5435` |
|---|---:|---:|---:|---|
| **`FACTUALLY_WRONG`** | **36** | **25** | **11** | Trong 11 câu đang `CHO_RA_SOAT`: có **10 câu `1710/QĐ-ĐHCNGTVT`** vốn đã ở `CHO_RA_SOAT` (`STT 52, 70, 73, 80, 91, 96, 140, 141, 145` — trong đó 8 câu đã sửa văn bản trên staging nhưng thiếu `hoi_dap_nguon`, còn `STT 73` chưa sửa; cộng `STT 43` học phí `456/TB` đã chuyển từ `CON_HIEU_LUC -> CHO_RA_SOAT` trên staging; cộng 1 câu khác đối chiếu trong CSV). |
| **`OUTDATED`** | **4** | **2** | **2** | Chỉ còn **2 câu đang `CON_HIEU_LUC`** (`STT 18` địa chỉ Thái Nguyên cũ; `STT 132` địa chỉ 3 cơ sở cũ). Hai câu `STT 42` (`456/TB`) và `STT 94` (`128/HD` số tài khoản) đã được chuyển sang `CHO_RA_SOAT` trên staging. |
| **Cộng nhóm Sai / Lỗi thời** | **40** | **27** | **13** | **Đúng 27/40 câu sai/lỗi thời còn mang cờ `CON_HIEU_LUC` trong DB Staging `5435` (`25 FACTUALLY_WRONG + 2 OUTDATED`).** |
| **`PARTIALLY_CORRECT`** | **41** | **31** | **10** | 10 câu `1710` đang `CHO_RA_SOAT` (`STT 13, 71, 74, 83, 85, 101, 109, 138`...); 2 câu `1710` (`STT 25, 112`) đã chuyển sang `CON_HIEU_LUC` trên staging. |
| **`RELEVANT_UNVERIFIED`** | **69** | **57** | **12** | 12 câu thuộc `456/TB`, `128/HD`, `108/TB`, `102/QC`, `3318/QC` đang `CHO_RA_SOAT`; 57 câu đang `CON_HIEU_LUC`. |
| **TỔNG CỘNG** | **150** | **115** | **35** | Khớp tuyệt đối trạng thái `115 CON_HIEU_LUC / 35 CHO_RA_SOAT`. |

### 1.2. Phân loại lại bằng chứng thành 6 nhóm chuẩn hóa (Mục 2)

Toàn bộ 150 Q&A trong `ACTIVE-QA-RISK-MATRIX.csv` và `APPROVAL-READY-QA-CORRECTIONS.csv` đã được phân tách sang 6 nhãn bằng chứng chính xác, tuân thủ nguyên tắc **ghi `CHUA_XAC_NHAN_SO_HIEU` khi chưa tìm thấy văn bản gốc công khai (không quy kết số hiệu là giả nếu chưa có chứng cứ bác bỏ trực tiếp)**:

- **`CONFIRMED_WRONG_BY_OFFICIAL_SOURCE` (32 câu):** Sai lệch trực tiếp so với văn bản/thông báo chính thức có toàn văn của UTT (`1710/QĐ-ĐHCNGTVT`, `4648/QĐ-ĐHCNGTVT`, `4030/QĐ-ĐHCNGTVT`, `2754/QĐ-ĐHCNGTVT`, `2678/QĐ-ĐHCNGTVT`, `6868/QĐ-ĐHCNGTVT`, `4027/QĐ-ĐHCNGTVT`, `1441/QĐ-ĐHCNGTVT`, `a16360.html`, `a16387.html`, `a16089.html`, `a16171.html`, `lich-su-truyen-thong-n12.html`, chân trang `utt.edu.vn`).
- **`CONFLICT_WITH_DB_CHUNK_ONLY` (10 câu — gồm cả `STT 22, 43, 50, 76`, cùng `10, 42, 94, 111, 137, 150`):**
  - **`STT 22` (`689/QD`):** JSON ghi Trưởng khoa giảm `80%`, Phó khoa `70%` mâu thuẫn với đoạn DB (`50%`, `40%`); văn bản thật trên `utt.edu.vn` (`a15896.html`, 08/10/2024) là PDF scan ảnh 22 trang chưa có lớp text xác thực; số hiệu `689/QD` ghi `CHUA_XAC_NHAN_SO_HIEU`.
  - **`STT 43` (`456/TB`):** JSON ghi `425.000 VNĐ/tín chỉ` mâu thuẫn với đoạn DB (`650.000 VNĐ/tín chỉ`); chưa có thông báo mức thu học phí có chữ ký của Phòng TCKT trên `utt.edu.vn`; số hiệu `456/TB` ghi `CHUA_XAC_NHAN_SO_HIEU` (bản ghi này đang `CHO_RA_SOAT` trên staging).
  - **`STT 50` (`2104/QC`):** JSON ghi cam kết phục vụ `gấp 03 lần thời gian đào tạo` + bồi hoàn mâu thuẫn với đoạn DB (`tối thiểu 05 năm sau tốt nghiệp`); trên `utt.edu.vn` chỉ có dự thảo năm 2022 (`a14326.html`); số hiệu `2104/QC` ghi `CHUA_XAC_NHAN_SO_HIEU`.
  - **`STT 76` (`1672/QĐ`):** JSON viện dẫn `Điều 15 Quy định 1672` (`03 ngày làm việc`) mâu thuẫn với đoạn DB `1672` (`Điều 15` trong DB là thủ tục phúc khảo bài thi `07 ngày`), đồng thời bỏ sót nghĩa vụ bắt buộc phải liên hệ văn phòng khoa/viện quản lý sinh viên **trước giờ thi** theo Điều 9 Khoản 4c PDF `1710/QĐ-ĐHCNGTVT` (Trang 19); bản thân Quy định tổ chức thi hiện hành dẫn chiếu tại Điều 9 Khoản 4d chưa công khai toàn văn (`1672/QĐ`: `CHUA_XAC_NHAN_SO_HIEU`), nên mốc `03 ngày` chưa bị chứng minh sai bởi PDF gốc mà thuộc diện xung đột DB + thiếu căn cứ gốc.
- **`OUTDATED_BY_OFFICIAL_SOURCE` (2 câu — `STT 18, 132`):** Địa chỉ cũ (`P. Tân Thịnh`, `P. Thanh Xuân Nam`, `tỉnh Vĩnh Phúc`) đã thay đổi trên cổng thông tin chính thức `utt.edu.vn` (`P. Thanh Liệt`, `tỉnh Phú Thọ`, `Số 999 Phú Thái, P. Phan Đình Phùng`).
- **`UNSUPPORTED_CLAIM` (20 câu):** Câu trả lời tự bổ sung số liệu/chi tiết/mốc thời gian không nằm trong đoạn nguồn hoặc ngoài phạm vi văn bản dẫn chiếu.
- **`VERIFIED_PARTIAL` (22 câu):** Phần cốt lõi khớp văn bản chính thức của UTT nhưng thiếu điều kiện đi kèm, thiếu phân định khóa `K73-K74` (`4648/QĐ`) vs `K75+` (`1710/QĐ`), hoặc gắn mã văn bản cũ chưa chuẩn.
- **`UNVERIFIED_SOURCE` (64 câu):** Đúng trọng tâm câu hỏi nhưng nguồn văn bản hiện tại thuộc diện `CHUA_XAC_NHAN_SO_HIEU` hoặc PDF scan/nội bộ chưa có tệp gốc đính kèm (`tep_tai_lieu = 0`).

---

## 2. PHÂN TÍCH LỖ HỔNG RUNTIME & KIỂM THỬ TRƯỚC / SAU KHI SỬA MÃ STAGING

### 2.1. Bốn nguyên nhân gốc ở Runtime trước khi sửa mã (Mục 5)

1. **`QA_EXACT` lọt đáp án sai do lỗi regex ranh giới từ `\b` sau ký tự `%` và thiếu kiểm tra địa danh/thứ tự lớp:**
   - Trong `bo_kiem_chung_phat_bieu.py` (dòng 98) và `bo_danh_gia_can_cu.py` (dòng 801), biểu thức `r"...\s*(?:...|%)\b"` không bao giờ khớp `80% `, `70% `, `81% ` vì `%` không phải ký tự từ (`\w`). Hệ quả: **`STT 22` (`80%/70%` trái ngược chunk `50%/40%`)** và **`STT 56` (`>= 81%` trái ngược QĐ 2754)** vẫn đi qua `QA_EXACT`!
   - `STT 130` (`lớp 11 và học kỳ 1 lớp 12`) và `STT 132` (`phường Thanh Xuân Nam` trái ngược chunk `phường Thanh Liệt`) lọt qua `QA_EXACT` do chưa kiểm tra địa danh con `"thanh xuan nam"` và cụm lớp/học kỳ.
   - `tim_kiem_kho_hoi_dap` (`dieu_tuyen.py` dòng 937) chỉ đọc `danh_sach_nguon[0]`, làm rơi các đoạn trang thứ 2–3 khi một Q&A `1710` liên kết nhiều trang.
2. **`BM25` chọn các chunk sai/lỗi thời/chưa xác minh còn mang cờ `DA_XAC_MINH_HIEU_LUC` trong DB:**
   - Chọn `368/QĐ-ĐHCNGTVT` ghép đôi với `1710` ở các câu không nêu khóa (`STT 25, 71, 73, 74, 91, 138, 141`), phát ra quy định sai (`14-24 tín chỉ`, `GPA < 1.00/1.20` trái QĐ `4648/QĐ-ĐHCNGTVT`).
   - Chọn `01/GT-DHCNGTVT` (`Sắc lệnh 54`, địa chỉ cũ ở `STT 131, 147`), `1439/QĐ-ĐHCNGTVT` (địa chỉ Tân Thịnh cũ ở `STT 18`), `01/DA-DHCNGTVT-2025` (chunk `609d547a` xét học bạ riêng lớp 12 ở `STT 110, 136`), `2104/QC` (`05 năm` chưa xác minh ở `STT 50`).
   - Trên chính PDF `1710`, bộ tách khối trong `bo_sinh.py` từng chọn lệch khoản ở `STT 71` (chọn Khoản 2 thay vì Khoản 1), `STT 74` (chọn Điều 20.5 hồ sơ giả thay vì Điều 11.2), `STT 85` (chọn Khoản 1 dẫn nhập thay vì Khoản 2 tiêu chuẩn học lực), và cắt cụt Điều 16 Khoản 1 ở cuối Trang 25 (`STT 83`).
3. **Nhánh template cấu trúc trong `bo_sinh.py`:** Không bỏ qua `BoDanhGiaCanCu`, nhưng từng chứa mẫu ghép cứng `368/QĐ` và `01/DA` PT3 (`lớp 12 hoặc 3 năm`) — đã gỡ bỏ hoàn toàn.
4. **Hiển thị nhãn `"Căn cứ trích dẫn chính thức"` / `"Nguồn xác minh"` không trung thực:**
   - `bo_sinh.py` dòng 670 luôn chèn `*(Căn cứ trích dẫn chính thức: ...)*` cho mọi kết quả BM25 dù `tep_tai_lieu = 0`.
   - `DanhSachNguon.tsx` dòng 43–46 gắn cứng huy hiệu xanh **`Nguồn xác minh`** cho mọi phần tử trích dẫn, kể cả nguồn chưa đính kèm PDF gốc hoặc nguồn chỉ có metadata.

### 2.2. Kết quả kiểm thử tự động Trước / Sau trên toàn bộ 150 Q&A (0 thay đổi DB)

| Nhóm kiểm toán x Trạng thái DB Staging | Trước khi sửa mã Runtime (`DA_TRA_LOI` / Tổng) | Sau khi sửa mã Runtime (`DA_TRA_LOI` / Tổng) | Bản chất thay đổi Runtime |
|---|---:|---:|---|
| `FACTUALLY_WRONG` + `CON_HIEU_LUC` (25 câu) | **7 / 25** (`3 QA_EXACT + 4 BM25` phát thông tin sai!) | **0 / 25** (`25 REFUSAL_THIEU_CAN_CU`) | **Chặn 100% đáp án sai (`STT 22, 50, 56, 130, 131, 136, 147`).** |
| `OUTDATED` + `CON_HIEU_LUC` (2 câu) | **2 / 2** (`STT 18, 132` phát địa chỉ cũ!) | **0 / 2** (`2 REFUSAL_THIEU_CAN_CU`) | **Chặn 100% địa chỉ lỗi thời.** |
| `FACTUALLY_WRONG` + `CHO_RA_SOAT` (11 câu) | **5 / 11** (`BM25` trộn `368` ở `73, 91, 141`) | **4 / 11** (`BM25` **chỉ trả phần chứng minh được từ PDF `1710` K75+** cho `73, 91, 140, 141`; **0** câu trộn `368`!) | **Giữ đúng phần được PDF `1710` chứng minh + ghi rõ phạm vi từ Khóa 75.** |
| `PARTIALLY_CORRECT` + `CHO_RA_SOAT` (10 câu) | **6 / 10** (từng cắt cụt trang 25 ở `83`, lệch khoản ở `71, 74, 85` và trộn `368`) | **6 / 10** (`71, 74, 83, 85, 109, 138` trích đúng điều khoản PDF `1710`, nối liền trang 25–26 cho `83`, không trộn `368`) | **Chỉ trả phần được PDF `1710` chứng minh.** |
| `PARTIALLY_CORRECT` + `CON_HIEU_LUC` (31 câu) | **11 / 31** (có `512/QD`, `4027` sai, `312/TB`) | **4 / 31** (`STT 25, 112` từ `1710` có đủ phạm vi K75+; `STT 6, 37` từ `3827, 1453` gắn nhãn `Đoạn trích đối chiếu`) | **Loại bỏ toàn bộ nguồn sai `512, 312, 4027-chunk-sai`; giữ nguồn đúng.** |
| `RELEVANT_UNVERIFIED` + `CON_HIEU_LUC` (57 câu) | **15 / 57** (gắn nhầm nhãn `Căn cứ chính thức`) | **4 / 57** (`STT 12, 35, 36, 57` có nguồn cổng thông tin độc lập đối chiếu khớp, hiển thị minh bạch `Đoạn trích đối chiếu`) | **Không chặn tùy tiện các câu có nguồn cổng thông tin độc lập; gỡ nhãn `Căn cứ chính thức` giả.** |

- **Bộ test tự động Pytest:** `backend/kiem_thu/test_an_toan_du_lieu_runtime_staging.py` -> **`13 passed in 24.05s`**, kiểm tra `tin_nhan` trước và sau đều giữ nguyên **`21.948` bản ghi (0 thay đổi dữ liệu)**; biên dịch TypeScript `npx tsc --noEmit` đạt **`0 errors`**.

---

## 3. THỨ TỰ ƯU TIÊN XỬ LÝ DỮ LIỆU SAU KHI ĐƯỢC PHÊ DUYỆT

1. **Bước 1 — Đồng bộ 12 câu `1710/QĐ-ĐHCNGTVT` trên Staging & gắn `hoi_dap_nguon` (`STAGING-1710-SOURCE-RECONCILIATION.csv`):**
   - **9 câu `STAGING_ANSWER_VERIFIED`** (`STT 13, 52, 70, 83, 85, 96, 140, 141, 145`): Gắn đầy đủ các `doan_id` (kể cả đa trang cho `83, 96, 145`) vào `hoi_dap_nguon`.
   - **2 câu `STAGING_ANSWER_PARTIAL`** (`STT 74, 80`): Bổ sung chi tiết Điều 20 cho `STT 74` và cụm phạm vi `(áp dụng từ khóa 75 trở về sau)` cho `STT 80` trước khi gắn `hoi_dap_nguon`.
   - **1 câu `STAGING_ANSWER_WRONG`** (`STT 91`): **Bắt buộc sửa lại Mục (2)** đang dẫn sai `368/QĐ` (`10-14 tín chỉ`) sang `4648/QĐ-ĐHCNGTVT` (`15-30 tín chỉ`) hoặc giới hạn phạm vi `1710` trước khi kích hoạt.
2. **Bước 2 — Nạp 8 văn bản/thông báo chính thức đã xác thực vào `tai_lieu` / `tep_tai_lieu` / `doan_tai_lieu` và cập nhật nhóm `P0` + `P1` có căn cứ (`APPROVAL-READY-QA-CORRECTIONS.csv`):**
   - Nạp PDF gốc có chữ ký: `4030/QĐ-ĐHCNGTVT` (06/06/2024 - HBKKHT), `2754/QĐ-ĐHCNGTVT` (16/04/2024 - Miễn giảm học phí), `4648/QĐ-ĐHCNGTVT` (24/07/2023 - Quy chế đào tạo K73-K74), `2677/QĐ-ĐHCNGTVT` (16/04/2024 - CTSV), `2678/QĐ-ĐHCNGTVT` (16/04/2024 - Một cửa), `1545/QĐ-ĐHCNGTVT` (12/03/2025 - Đào tạo từ xa); cùng văn bản/thông báo chính thức `6868/QĐ-ĐHCNGTVT` (05/09/2025), `4027/QĐ-ĐHCNGTVT` (02/12/2016), và bộ Thông báo tuyển sinh 2025 (`a16089.html`, `a16360.html`, `a16387.html`, `a16171.html`).
   - Áp dụng **55 đáp án thay thế đã xác thực** (trên tổng 150 dòng: `55` có đáp án xác thực kèm nguồn toàn văn, `95` ghi `CHUA_DU_CAN_CU`) trong `APPROVAL-READY-QA-CORRECTIONS.csv`, trong đó giải quyết dứt điểm **8/16 câu P0 đã đủ nguồn** (`STT 1, 2, 78, 103, 121, 131, 143, 144`, sửa cả tên ngành không tồn tại ở câu hỏi `STT 144`).
3. **Bước 3 — Chuyển `CHO_RA_SOAT` có kiểm soát đối với các câu `CHUA_DU_CAN_CU` (bao gồm 8/16 câu P0 thiếu văn bản gốc: `STT 5, 22, 38, 42, 50, 65, 94, 133`):**
   - Giữ ở trạng thái `CHO_RA_SOAT` cho đến khi Phòng TCKT (biểu mức thu học phí & thông báo tài khoản ngân hàng), Ban Quản lý KTX (quy chế & mức phí nội trú), Phòng TCCB (quy chế đào tạo bồi dưỡng viên chức bản chính thức), Phòng KT&ĐBCLĐT (quy định khảo thí) và Phòng KHCN-HTQT (bản text/OCR xác thực của `a15896.html` và `3789/QĐ`) bàn giao tệp gốc.

---

## 4. KẾ HOẠCH SNAPSHOT, TRANSACTION, KIỂM TRA `ROW_COUNT` & ROLLBACK (CHƯA THỰC THI)

> [!CAUTION]
> Toàn bộ các lệnh dưới đây là **KẾ HOẠCH ĐỀ XUẤT ĐỂ PHÊ DUYỆT**, tuyệt đối **CHƯA ĐƯỢC CHẠY** trên Staging `5435`, Docker `5433` hay Production.

### 4.1. Bước Snapshot bắt buộc trước mọi thao tác dữ liệu

```powershell
# 1. Sao lưu nguyên trạng PostgreSQL Staging 5435 (custom format + plain SQL) kèm mã băm SHA-256
$ts = Get-Date -Format "yyyyMMdd_HHmmss"
$backupDir = "D:\UTT  CHATBOX\backups\staging_$ts"
New-Item -ItemType Directory -Force -Path $backupDir | Out-Null

& "C:\Program Files\PostgreSQL\16\bin\pg_dump.exe" `
  -h 127.0.0.1 -p 5435 -U utt_ung_dung -Fc `
  -f "$backupDir\utt_staging_before_clean.dump" utt_ai_assistant_staging

Copy-Item "D:\UTT  CHATBOX\du_lieu\kho_hoi_dap.json" "$backupDir\kho_hoi_dap.json.bak"
Copy-Item "D:\UTT  CHATBOX\du_lieu\danh_muc_tai_lieu.json" "$backupDir\danh_muc_tai_lieu.json.bak"
Get-FileHash "$backupDir\*" -Algorithm SHA256 | Format-Table -AutoSize
```

### 4.2. Mẫu Transaction SQL có kiểm tra `ROW_COUNT` nghiêm ngặt (Chỉ chạy sau khi phê duyệt)

```sql
-- MẪU ĐỀ XUẤT ĐỢT 1: Gắn liên kết hoi_dap_nguon cho 9 câu 1710 STAGING_ANSWER_VERIFIED
-- (Chỉ thực thi khi được phê duyệt; tự động RAISE EXCEPTION và hủy giao dịch nếu lệch rowcount)
BEGIN;

DO $$
DECLARE
    v_inserted INT;
    v_active_cnt INT;
BEGIN
    -- Kiểm tra điều kiện tiên quyết trước khi sửa: đúng 115 CON_HIEU_LUC và 35 CHO_RA_SOAT
    SELECT COUNT(*) INTO v_active_cnt FROM kho_hoi_dap WHERE trang_thai_hieu_luc = 'CON_HIEU_LUC';
    IF v_active_cnt <> 115 THEN
        RAISE EXCEPTION 'Pre-check failed: expected 115 CON_HIEU_LUC, got %', v_active_cnt;
    END IF;

    -- Gắn doan_id chính của QĐ 1710/QĐ-ĐHCNGTVT cho 9 câu STAGING_ANSWER_VERIFIED (STT 13, 52, 70, 83, 85, 96, 140, 141, 145)
    INSERT INTO hoi_dap_nguon (ma_lien_ket, qa_id, tai_lieu_id, phien_ban_id, doan_id, so_hieu_van_ban, ten_van_ban)
    VALUES
        (gen_random_uuid(), 'dea7c68a-59cc-402c-b180-36f26edb0257', '437e269e-8acc-4cca-8973-aa1cdb9bf4d9', '0bfb5194-97e0-4e31-84d3-1deef5e75253', 'f8f33fb0-2100-4e93-b6c4-40a997e0e7c1', '1710/QĐ-ĐHCNGTVT', 'Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ Trường Đại học Công nghệ GTVT'),
        (gen_random_uuid(), 'e26da540-1606-4030-bde2-1269a3b7f8dc', '437e269e-8acc-4cca-8973-aa1cdb9bf4d9', '0bfb5194-97e0-4e31-84d3-1deef5e75253', '20692b50-75c7-437b-8666-36af7d5b4dd4', '1710/QĐ-ĐHCNGTVT', 'Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ Trường Đại học Công nghệ GTVT'),
        (gen_random_uuid(), '3ad10334-d677-4a95-a584-c47db43eaf95', '437e269e-8acc-4cca-8973-aa1cdb9bf4d9', '0bfb5194-97e0-4e31-84d3-1deef5e75253', '0f812d74-4a47-43ee-baa6-1cab80729915', '1710/QĐ-ĐHCNGTVT', 'Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ Trường Đại học Công nghệ GTVT'),
        (gen_random_uuid(), 'a8684a92-f6a6-4738-84dd-a1f173023e1b', '437e269e-8acc-4cca-8973-aa1cdb9bf4d9', '0bfb5194-97e0-4e31-84d3-1deef5e75253', 'd4429c00-c0bb-499f-8847-eb4b0cd73ba6', '1710/QĐ-ĐHCNGTVT', 'Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ Trường Đại học Công nghệ GTVT'),
        (gen_random_uuid(), '1bb98959-1553-49a2-a0fb-ce4c36a4d4fe', '437e269e-8acc-4cca-8973-aa1cdb9bf4d9', '0bfb5194-97e0-4e31-84d3-1deef5e75253', 'd9ba6cf2-2bc4-4ca6-b331-5aa2d9c05063', '1710/QĐ-ĐHCNGTVT', 'Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ Trường Đại học Công nghệ GTVT'),
        (gen_random_uuid(), 'ead23672-c7e4-4078-9924-6c39a6cf382a', '437e269e-8acc-4cca-8973-aa1cdb9bf4d9', '0bfb5194-97e0-4e31-84d3-1deef5e75253', '9272a128-bfc7-484b-8fcb-6ccec511e440', '1710/QĐ-ĐHCNGTVT', 'Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ Trường Đại học Công nghệ GTVT'),
        (gen_random_uuid(), '5db03556-61e1-4eeb-b17d-a4ba2b620733', '437e269e-8acc-4cca-8973-aa1cdb9bf4d9', '0bfb5194-97e0-4e31-84d3-1deef5e75253', 'd4429c00-c0bb-499f-8847-eb4b0cd73ba6', '1710/QĐ-ĐHCNGTVT', 'Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ Trường Đại học Công nghệ GTVT'),
        (gen_random_uuid(), '4c2cf9a4-e070-44ad-b7f7-4109df926c25', '437e269e-8acc-4cca-8973-aa1cdb9bf4d9', '0bfb5194-97e0-4e31-84d3-1deef5e75253', 'f9c22986-62ed-4320-9307-a7e2b5ae04da', '1710/QĐ-ĐHCNGTVT', 'Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ Trường Đại học Công nghệ GTVT'),
        (gen_random_uuid(), '199c133b-47c5-4396-b45b-5909fe80a916', '437e269e-8acc-4cca-8973-aa1cdb9bf4d9', '0bfb5194-97e0-4e31-84d3-1deef5e75253', '0fd6dcf6-8f45-4b1c-b818-2be7ba386e04', '1710/QĐ-ĐHCNGTVT', 'Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ Trường Đại học Công nghệ GTVT');

    GET DIAGNOSTICS v_inserted = ROW_COUNT;
    IF v_inserted <> 9 THEN
        RAISE EXCEPTION 'Rowcount mismatch on hoi_dap_nguon primary insert: expected 9, got %', v_inserted;
    END IF;
END $$;

-- Để kiểm thử khô (dry-run), luôn kết thúc bằng ROLLBACK; chỉ đổi thành COMMIT khi có lệnh phê duyệt chính thức:
ROLLBACK;
```

### 4.3. Quy trình Rollback tức thời nếu phát sinh sự cố sau khi áp dụng

```powershell
# Khôi phục nguyên trạng 100% cơ sở dữ liệu Staging 5435 từ bản dump trước khi sửa
& "C:\Program Files\PostgreSQL\16\bin\pg_restore.exe" `
  -h 127.0.0.1 -p 5435 -U utt_ung_dung --clean --if-exists `
  -d utt_ai_assistant_staging "$backupDir\utt_staging_before_clean.dump"

Copy-Item "$backupDir\kho_hoi_dap.json.bak" "D:\UTT  CHATBOX\du_lieu\kho_hoi_dap.json" -Force
Copy-Item "$backupDir\danh_muc_tai_lieu.json.bak" "D:\UTT  CHATBOX\du_lieu\danh_muc_tai_lieu.json" -Force
```
