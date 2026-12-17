# PHA 2C-D6-3A — BÁO CÁO OCR CỤC BỘ 12 TRANG CHUẨN ĐẦU RA (`6868/QĐ` & `6500/QĐ`), KIỂM TOÁN 3 Q&A NGUỒN `1892` & DRY-RUN GROUNDING

- **Giai đoạn:** `PHA 2C-D6-3A` *(Gói `D6-2B-Opt3` — 100% READ-ONLY trên PostgreSQL Staging `127.0.0.1:5435`; OCR 100% ngoại tuyến; **0** sửa đổi mã nguồn/test/DB; **0** DDL/DML; **0** chép tệp vào `du_lieu/`)*
- **Ngày thực hiện:** `17/12/2026`
- **Trạng thái tổng thể:** **`PASS_READY_FOR_D6_3B_DECISION`** *(12/12 trang OCR `91.21%` mean conf + hiệu đính trực quan 100% `PROOFREAD_100PCT_VISUAL_SCAN`; 2/3 Q&A `CAN_SUA` đã PASS dry-run grounding `kc=True` & `qa_gate=True`; 1/3 Q&A `Placement Test` `a0792008` xác nhận **`THIEU_CAN_CU`** vì `6500/QĐ` không quy định)*
- **Thư mục cách ly:** [pha2c_d6_3_chuan_dau_ra](file:///D:/UTT%20%20CHATBOX/du_lieu_cach_ly/pha2c_d6_3_chuan_dau_ra)

---

## 1. Xác minh Tiền điều kiện & Hậu kiểm READ-ONLY

| Hạng mục | Trước & Sau kiểm toán | Trạng thái |
|---|---|:---:|
| PostgreSQL Staging | `127.0.0.1:5435` / `utt_ai_assistant_staging` / PID `67432` | **PASS** |
| `system_identifier` | `7714358299993459420` | **PASS** |
| `kho_hoi_dap` / `tai_lieu` / `tep_tai_lieu` / `hoi_dap_nguon` | `(150, 125, 25)` / `32` / `4` / `208` | **PASS** |
| Liên kết `512` / `STT 52` / `STT 91` | `0` / `('CHO_RA_SOAT', 2)` / `('CHO_RA_SOAT', 0)` | **PASS** |
| Hội thoại (`conv_before` == `conv_after`) | **`(10987, 22478, 6111)`** (`0` dòng phát sinh) | **PASS** |
| `du_lieu/*.pdf` | Đúng **4** tệp (`1710`, `4030`, `2754`, `238`) | **PASS** |
| Backend `8001` / Frontend `5174` | PID `18184` (`/` & `/openapi.json` HTTP `200`) / PID `44312` (HTTP `200`) | **PASS** |
| 2 PDF gốc trong `scratch/official_pdfs/` | Khớp 100% SHA-256 trước & sau (`0` byte thay đổi) | **PASS** |

---

## 2. Phần 1 — Kết quả OCR Cục bộ (12/12 Trang) & Hiệu đính Trực quan (`PROOFREAD_100PCT_VISUAL_SCAN`)

- **Công cụ:** PyMuPDF (`300 DPI`, `2481x3509`) → Tesseract-OCR `v5.5.0.20241111` (`--oem 1 --psm 3 -l vie`, `tessdata_best/vie.traineddata`), **100% offline**.
- **Độ tin cậy trung bình toàn bộ 12 trang:** **`91.21%`**
  - `6868` (6 trang): `p01=92.79%`, `p02=90.32%`, `p03=94.85%`, `p04=90.91%`, `p05=92.83%`, `p06=94.01%`.
  - `6500` (6 trang): `p01=90.68%`, `p02=77.24%` *(có dấu đỏ đè)*, `p03=93.82%`, `p04=95.71%`, `p05=95.68%`, `p06=85.66%` *(2 bảng quy đổi)*.
- **Các lỗi OCR nghiêm trọng đã phát hiện & sửa sạch qua đối chiếu trực quan 12/12 ảnh PNG:**
  - Số hiệu viết tay trên `6868`: Tesseract đọc nhầm thành `2069` (p1), `o8 6ÿ` (p3), `b9 (9` (p5), `0# b9` (p6) → **xác nhận trực quan `6868/QĐ-ĐHCNGTVT` ngày `05 tháng 9 năm 2025`**.
  - Số hiệu/ngày trên `6500`: Tesseract đọc nhầm thành `6000` / `ngày ¿Ô tháng °` → **xác nhận trực quan `6500/QĐ-ĐHCNGTVT` ngày `20 tháng 8 năm 2024`**.
  - `6868` p1: OCR đọc `Nghị quyết 05/2025/NQ-HĐT ngày 26 tháng 3` → **sửa thành `tháng 5`**.
  - `6500` p6 Phụ lục 1 (dòng `B2 / Bậc 4`): OCR đọc Cambridge Tests `160-170` → **sửa thành `160-179`**.

### 2.1. Xác minh pháp lý trực tiếp từ văn bản gốc

| Tiêu chí | `6868/QĐ-ĐHCNGTVT` (CNTT) | `6500/QĐ-ĐHCNGTVT` (Ngoại ngữ) |
|---|---|---|
| Cơ quan ban hành | **BỘ XÂY DỰNG** — Trường ĐH Công nghệ GTVT | **BỘ GIAO THÔNG VẬN TẢI** — Trường ĐH Công nghệ GTVT |
| Ngày ban hành / Hiệu lực | `05/09/2025` — Hiệu lực **kể từ ngày ký** | `20/08/2024` — Hiệu lực **kể từ ngày ký** |
| Người ký & dấu đỏ | **PGS. TS. Nguyễn Hoàng Long** (Hiệu trưởng) | **PGS.TS. Nguyễn Hoàng Long** (Hiệu trưởng) |
| Phạm vi áp dụng | Sinh viên trình độ đại học của Trường *(Điều 1; không giới hạn khóa riêng; bắt buộc đối với SV không chuyên CNTT)* | Sinh viên **tốt nghiệp trình độ đại học từ năm học 2024-2025**; **không áp dụng** đối với lưu học sinh nước ngoài *(Điều 1 Khoản 2–3)* |
| Điều khoản bãi bỏ | Bãi bỏ chung: *"Những quy định trước đây, trái với Quy định này đều bị bãi bỏ"* *(không nêu đích danh `1892/QĐ`)* | Bãi bỏ chung: *"Những quy định trước đây, trái với Quy định này đều bị bãi bỏ"* *(không nêu đích danh `1892/QĐ`)* |
| Vỏ thừa / lỗi in ấn | **Không** có vỏ thừa. 6 trang sạch (19 ngành CĐ ở PL01, 16 ngành ĐH ở PL02). | **Không** có vỏ thừa. Lỗi in ấn nhỏ ở p1: `"của của Thủ tướng chính phủ"`. |
| Thời hạn hiệu lực chứng chỉ | **Không quy định** trong văn bản (không tự bịa). | **Không quy định** trong văn bản (không tự bịa). |

---

## 3. Phần 2 — Kiểm toán 3 Q&A Nguồn `1892/QĐ-ĐHCNGTVT-ĐT` & Quét Toàn kho `150` Q&A

- **Hiện trạng `1892/QĐ-ĐHCNGTVT-ĐT` (`733961e9-a366-41c7-bc62-9bedfc11a659`):** Chỉ có **2 đoạn tổng hợp siêu ngắn** (`367` B + `184` B), `0` `tep_tai_lieu`, `3` Q&A `CON_HIEU_LUC`.
- **Quét toàn kho `150` Q&A theo từ khóa chuẩn đầu ra:** Có `10` câu trúng từ khóa:
  - `3` câu thuộc `1892` (`91c5966c`, `a0792008`, `ae8f45ae`) — **phạm vi `D6-3`**.
  - `4` câu thuộc Tuyển sinh 2025 (`1a87c429`, `2c7da6c4`, `ccf52ae6`, `faff5d46`) — **ngoài phạm vi (đã khóa D6-A)**.
  - `2` câu thuộc Khoa CNTT `1457` (`2fb6f1a7`, `b9b5d15b`) và `1` câu thuộc `3827` (`aaa61b25`, chu kỳ rà soát CTĐT) — **ngoài phạm vi**.

### 3.1. Đối chiếu chi tiết 3 Q&A nguồn `1892`

| UUID | `bien_the` | Câu hỏi | Sai lệch chính so với bản gốc `6500` / `6868` | Phân loại | Thứ tự chèn `hoi_dap_nguon` (`gioi_han=4`) |
|---|---:|---|---|:---:|---|
| `91c5966c-d103-4389-9cf4-996017987b56` | `6` | Chuẩn đầu ra Ngoại ngữ để xét tốt nghiệp đại học chính quy UTT là chứng chỉ gì? | Dẫn số hiệu cũ `1892`; ghi **IELTS `4.5`** *(bản gốc `6500` PL1 Bậc 3 / B1 là **`4.0–5.0`**!)*; thiếu phân mức **song ngữ/tăng cường (Bậc 4)**, **Ngôn ngữ Anh (Bậc 5 + NN2 Bậc 3)**, **liên kết quốc tế**, thiếu `Cambridge Tests`/`Aptis`/`PTE`/`TOEFL iBT`, thiếu thi nội bộ UTT và thiếu lưu ý **cấm thi tại nhà/trực tuyến** (Điều 3 Khoản 6). | **`CAN_SUA`** | `6500` Trang **`3, 4, 5, 6`** *(gỡ liên kết `1892` `d99f2fe9`)* |
| `a0792008-2b51-4ae5-a255-065cfc686402` | `3` | Nhà trường có tổ chức kiểm tra trình độ tiếng Anh đầu vào cho tân sinh viên không? | Hiện `doan_id = NULL`, nêu **Placement Test** phân lớp & miễn học phần tiếng Anh cơ bản. **`6500/QĐ` và `6868/QĐ` HOÀN TOÀN KHÔNG quy định Placement Test!** | **`THIEU_CAN_CU`** | **Đề xuất chuyển `CHO_RA_SOAT` & gỡ liên kết `1892` `9ecfd854`** |
| `ae8f45ae-b84c-4a7a-870d-bc548f1af9d4` | `3` | Chuẩn đầu ra Công nghệ thông tin bắt buộc để xét cấp bằng tốt nghiệp UTT là gì? | Dẫn số hiệu cũ `1892`; ghi **MOS `từ 2 bài thi Word, Excel đạt 700/1000`** *(bản gốc `6868` Điều 3 Khoản 4 ghi **`MOS - 03 mô đun`**, không nêu `700/1000`!)*; thiếu phạm vi **06 mô đun**, đối tượng **không chuyên CNTT**, và các trường hợp công nhận bằng TC/CĐ (PL01)/ĐH (PL02). | **`CAN_SUA`** | `6868` Trang **`3, 4, 5, 6`** *(gỡ liên kết `1892` `3e077622`)* |

---

## 4. Phần 3 — Dry-Run Grounding, Tác động Test & Thiết kế Guard Mới (`G12+`)

### 4.1. Dry-Run Grounding In-Memory (`DB_ONLY`, `0` ghi DB)
Chạy trên bản nháp trong [dry_run_grounding_results.json](file:///D:/UTT%20%20CHATBOX/du_lieu_cach_ly/pha2c_d6_3_chuan_dau_ra/dry_run_grounding_results.json):
- **`91c5966c` (`6500/QĐ`):** `phan_tich_va_kiem_chung_phat_bieu` = **`True` (`ALL_CLAIMS_SUPPORTED`)** | `BoDanhGiaCanCu.kiem_tra_ung_vien_qa` = **`True` (`Hợp lệ`)** | `0` lỗi `NOT_IN_EVIDENCE` / `CONTRADICTED`.
- **`ae8f45ae` (`6868/QĐ`):** `phan_tich_va_kiem_chung_phat_bieu` = **`True` (`ALL_CLAIMS_SUPPORTED`)** | `BoDanhGiaCanCu.kiem_tra_ung_vien_qa` = **`True` (`Hợp lệ`)** | `0` lỗi `NOT_IN_EVIDENCE` / `CONTRADICTED`.

### 4.2. Tác động trực tiếp lên `96/96` Pytest & `25/25` Scope (`SC-01..SC-25`)
Khi nạp `6868` & `6500` ở `D6-3B`, cần cập nhật có điều kiện **3 vị trí** (tương tự cơ chế `_co_2754_238_vat_ly` đã làm ở `D5d-3B`):
1. `test_an_toan_du_lieu_runtime_staging.py:88`: Hiện kiểm tra `"Chuẩn đầu ra Công nghệ thông tin bắt buộc..."` cấm `["1892/QĐ", "1441/QĐ", "2 bài thi Word"]` và kỳ vọng `THIEU_CAN_CU` → thêm nhánh `if _co_6868_6500_vat_ly(db): assert DA_TRA_LOI` (vẫn cấm chuỗi cũ, trích dẫn `6868`).
2. `test_pha2c_d4_db_only_source_verification.py:256`: `q_other_doc` đang dùng câu CĐR CNTT để kiểm thử `DB_ONLY` chặn tài liệu thiếu PDF → đổi sang tài liệu vẫn thiếu PDF (vd. `215/QD` KTX hoặc `1672/QĐ`).
3. `SC-24` trong `SCOPE_CASES`: `"Chuẩn đầu ra tiếng Anh bắt buộc để xét tốt nghiệp UTT là gì?"` đang kỳ vọng `THIEU_CAN_CU` → sẽ đổi sang **`DA_TRA_LOI`** (từ `6500/QĐ`).

### 4.3. Thiết kế Runtime Guard mới (`G12+`) cho `D6-3B`
- **G12 (Tách CĐR Ngoại ngữ `6500` ↔ Tuyển sinh đầu vào):** Chặn `6500/QĐ` khi câu hỏi hỏi về *quy đổi IELTS xét tuyển đại học / cộng điểm tuyển sinh / tuyển sinh 2025* (vốn thuộc `01/DA` đang bị chặn).
- **G13 (Chặn chéo `6868`/`6500` ↔ `1710`/`4030`/`2754`/`238`):** Chặn `6868`/`6500` trên các câu hỏi học vụ chung (`1710`), học bổng (`4030`), học phí/MGHP (`2754`/`238`), Placement Test đầu vào (`a0792008`), và lưu học sinh nước ngoài (Điều 1 Khoản 3 `6500`).
- **G14 (Chặn mốc sai `1892` cũ & cập nhật regex số hiệu):** Cấm phát sinh `"1892/QĐ"`, `"2 bài thi Word"`, `"700/1000"` và bổ sung `6868|6500` vào regex số hiệu trong `bo_danh_gia_can_cu.py`.

---

## 5. Bảng SHA-256 Toàn bộ Tệp Đầu ra (`D:\UTT  CHATBOX\du_lieu_cach_ly\pha2c_d6_3_chuan_dau_ra\`)

| Tệp | Kích thước (B) | SHA-256 |
|---|---:|---|
| [source_copies/QD_6868_2025_CDR_CNTT.pdf](file:///D:/UTT%20%20CHATBOX/du_lieu_cach_ly/pha2c_d6_3_chuan_dau_ra/source_copies/QD_6868_2025_CDR_CNTT.pdf) | `1,392,112` | `95210c27be75be39c5c1f0144f48bd3d5b23580148e0bfeb53ec1e7a8f1ec56d` |
| [source_copies/QD_6500_2024_CDR_NGOAI_NGU.pdf](file:///D:/UTT%20%20CHATBOX/du_lieu_cach_ly/pha2c_d6_3_chuan_dau_ra/source_copies/QD_6500_2024_CDR_NGOAI_NGU.pdf) | `1,505,602` | `9342386d7471b3426362d5d54111ce48520698385a0705df4531756c2e5b0973` |
| [qd6868_proofread_chunks.json](file:///D:/UTT%20%20CHATBOX/du_lieu_cach_ly/pha2c_d6_3_chuan_dau_ra/qd6868_proofread_chunks.json) | `9,475` | `edb2462ffc835b8aa57a876614f71800f94aea6242952e3eceac41c8dc9094ae` |
| [qd6868_proofread_chunks.txt](file:///D:/UTT%20%20CHATBOX/du_lieu_cach_ly/pha2c_d6_3_chuan_dau_ra/qd6868_proofread_chunks.txt) | `7,918` | `77fbb0352656945a436020d4613b9cd41af07c9096cae8d52244da721c10f18d` |
| [qd6500_proofread_chunks.json](file:///D:/UTT%20%20CHATBOX/du_lieu_cach_ly/pha2c_d6_3_chuan_dau_ra/qd6500_proofread_chunks.json) | `11,775` | `a220bdebacf9821c607c742850af6e38d8872f0926b2e5ec6e847ed56de6ef7c` |
| [qd6500_proofread_chunks.txt](file:///D:/UTT%20%20CHATBOX/du_lieu_cach_ly/pha2c_d6_3_chuan_dau_ra/qd6500_proofread_chunks.txt) | `10,208` | `70da4ae30350e8fd35b3266fa6202510921eddba39531ec3a5c1738708dd3e53` |
| [dry_run_grounding_results.json](file:///D:/UTT%20%20CHATBOX/du_lieu_cach_ly/pha2c_d6_3_chuan_dau_ra/dry_run_grounding_results.json) | `4,668` | `a11bc523142961320588c2faaf9410069673004015cb9c9759a6bbb6970188dc` |
| [ocr_raw/6868_raw_full.txt](file:///D:/UTT%20%20CHATBOX/du_lieu_cach_ly/pha2c_d6_3_chuan_dau_ra/ocr_raw/6868_raw_full.txt) | `9,593` | `56309dde9c42817f22d0e1017e6ce609c7c4da77789ec89e1346fbc9556efdd5` |
| [ocr_raw/6500_raw_full.txt](file:///D:/UTT%20%20CHATBOX/du_lieu_cach_ly/pha2c_d6_3_chuan_dau_ra/ocr_raw/6500_raw_full.txt) | `11,179` | `e9dd4e1e94816d7ae2d8788c7871d762a338373c1c02733bc552e731793f4dea` |
| [ocr_raw/ocr_summary.json](file:///D:/UTT%20%20CHATBOX/du_lieu_cach_ly/pha2c_d6_3_chuan_dau_ra/ocr_raw/ocr_summary.json) | `1,617` | `9588b2cc218a755d7fae05a85ea1d3c34882c21ab5a0f9c814c0f676e4e64c57` |

*(Cùng 12 ảnh PNG 300 DPI trong `pages_300dpi\6868_p01..06.png` và `6500_p01..06.png`.)*

---

## 6. `DECISIONS NEEDED FROM OWNER`

Đề nghị Chủ dự án chốt **4 quyết định** cho **`PHA 2C-D6-3B`** (trên cụm cô lập `5438`):
1. **Q1 (2 Q&A `91c5966c` & `ae8f45ae`):** Chấp thuận **`1A` (Khuyến nghị)** — cập nhật `cau_tra_loi` theo bản nháp đã PASS dry-run grounding, gỡ 2 liên kết `1892` cũ, gắn 4 liên kết/câu sang `6500` (Trang 3–6) và `6868` (Trang 3–6)?
2. **Q2 (Placement Test `a0792008`):** Chấp thuận **`2A` (Khuyến nghị)** — chuyển `a0792008` sang **`CHO_RA_SOAT`** và gỡ liên kết `1892` (`9ecfd854`) do `6500/QĐ` không quy định Placement Test *(tương tự Nhóm B2 trong `D5d-2`)*?
3. **Q3 (Xử lý bản ghi `1892/QĐ-ĐHCNGTVT-ĐT` cũ):** Chấp thuận **`3A` (Khuyến nghị)** — giữ nguyên bản ghi `tai_lieu` `1892` ở trạng thái cô lập `0` liên kết *(tương tự `512` sau `D5d-3C`)*, không xóa vật lý; thêm mới 2 bản ghi `tai_lieu` (`6868`, `6500`)?
4. **Q4 (Cập nhật test & `SCOPE_CASES`):** Chấp thuận **`4A` (Khuyến nghị)** — thêm stage profile `P2C_D6_3_6868_6500` trong `conftest.py`, cập nhật có điều kiện `test_an_toan_du_lieu_runtime_staging.py:88`, `test_pha2c_d4_db_only_source_verification.py:256`, và đổi `SC-24` sang `DA_TRA_LOI` khi `6500` đã nạp?
