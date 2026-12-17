# PHA 2C-D6-1 — BÁO CÁO KIỂM TOÁN NGUỒN & 28 Q&A GÓI TUYỂN SINH 2025 (`P2 + P3`)

- **Giai đoạn:** `PHA 2C-D6-1` *(100% READ-ONLY trên PostgreSQL Staging `127.0.0.1:5435`)*
- **Ngày thực hiện:** `17/12/2026`
- **Tài khoản DB sử dụng:** `utt_app_runtime` với `SET TRANSACTION READ ONLY` *(không dùng `utt_dba_breakglass`, `utt_migrator` hay `postgres`)*
- **Kết luận nguồn tổng thể:** **`BLOCKED_MISSING_OFFICIAL_PDF`** *(Không có tệp PDF chính thức Tuyển sinh ĐH chính quy 2025 nào tồn tại cục bộ hoặc công bố đính kèm trên `utt.edu.vn`; dữ liệu DB hiện tại là 5 đoạn tổng hợp ngắn, tự mâu thuẫn nghiêm trọng và sai lệch lớn so với thông báo công khai năm 2025)*
- **Tài liệu Runbook kèm theo:** [UTT_AI_ASSISTANT_PROJECT_RUNBOOK_HANDOVER_POST_D5D3C.md](file:///D:/UTT%20%20CHATBOX/UTT_AI_ASSISTANT_PROJECT_RUNBOOK_HANDOVER_POST_D5D3C.md)

---

## 1. Xác minh Tiền điều kiện (Precondition) & Hậu kiểm READ-ONLY

| Hạng mục | Giá trị đo được (Precondition) | Trạng thái |
|---|---|:---:|
| PostgreSQL Staging | `127.0.0.1:5435` / `utt_ai_assistant_staging` / PID `67432` | **PASS** |
| `system_identifier` | `7714358299993459420` | **PASS** |
| `kho_hoi_dap` | `150` = **`125 CON_HIEU_LUC` / `25 CHO_RA_SOAT`** | **PASS** |
| `tai_lieu` / `tep_tai_lieu` / `hoi_dap_nguon` | `32` / `4` / `208` | **PASS** |
| Liên kết `512/QD-DHCNGTVT-CTHSSV` còn lại | **`0`** | **PASS** |
| `STT 52` / `STT 91` | `('CHO_RA_SOAT', 2)` / `('CHO_RA_SOAT', 0)` | **PASS** |
| Hội thoại trước kiểm toán (`conv_before`) | `(10986, 22476, 6111)` | **PASS** |
| Backend `8001` / Frontend `5174` | PID `93176` (HTTP `200`) / PID `44312` (HTTP `200`) | **PASS** |

*(Lưu ý: `utt_app_runtime` không có quyền `SELECT` `audit_ops.audit_runs` — `InsufficientPrivilege` đúng thiết kế RBAC ít quyền. Hậu kiểm cuối pha xác nhận `conv_after == conv_before` và `du_lieu/*.pdf` giữ nguyên 4 tệp được ghi nhận trong câu trả lời chốt pha.)*

---

## 2. Giao thoa Benchmark (`BO_CAU_HOI_KIEM_THU_CHUAN`)

Đối chiếu toàn bộ **25/25** câu (`CH-001..CH-025`):

- **Số câu liên quan Tuyển sinh 2025:** **`0/25`** *(0 câu có đáp án `CH-001..CH-020`, 0 câu không có đáp án `CH-021..CH-025`)*.
- **Tác động điểm Benchmark:** Mở khóa `P2 + P3` giữ nguyên **`14/20 + 5/5` (`+0`)**, dù mở khóa thêm 28 Q&A tuyển sinh công khai.
- **Khuyến nghị:** Nếu triển khai `P2 + P3` ở `D6-2`, cần bổ sung riêng một bộ benchmark kiểm thử Tuyển sinh 2025 độc lập (dương tính + âm tính phân biệt 2025 vs 2026/2027, điểm sàn vs điểm chuẩn, ĐH chính quy vs liên thông/từ xa/SĐH).

---

## 3. Kiểm kê Nguồn PDF Gốc (Cục bộ & `utt.edu.vn`)

### 3.1. Kho cục bộ
| Vị trí kiểm tra | Kết quả | Trạng thái |
|---|---|:---:|
| `D:\UTT  CHATBOX\du_lieu\` | Chỉ có đúng 4 PDF đã đăng ký (`1710`, `4030`, `2754`, `238`). `0` PDF tuyển sinh 2025. | `MISSING` |
| `D:\UTT  CHATBOX\du_lieu\tai_lieu_goc\` | Chỉ có 2 tệp kiểm thử `TEST_DOC_*`. | `MISSING` |
| `D:\UTT  CHATBOX\du_lieu_cach_ly\` | Chỉ có `81`, `97`, `238`, `2754`, `4030`, `Quy_che_TDKT_UTT`, `utt_hb_index`, 3 `.docx` MGHP. | `MISSING` |
| `scratch\official_pdfs\` | 20 tệp PDF tải trước đây (`3789`, `6868`, `4029`, `4030`, `2677`, `2678`, `2754`, `1545` từ xa, `mot_cua`, `qc_2023`, v.v.). `0` PDF Tuyển sinh ĐH chính quy 2025. | `MISSING` |

### 3.2. Nguồn công khai trên `utt.edu.vn`
Đã kiểm tra trực tiếp 5 trang chính thức (tất cả trả HTTP `200`, quét đầy đủ `.pdf`, `attachment/download?file=`, `drive.google.com`, `<iframe>`, `.doc`/`.docx`/`.xlsx`/`.zip`, và `href` tải tệp):

| Trang / Mã bài | URL chính thức | HTTP | Kích thước HTML | Tệp đính kèm PDF/DOC/iframe | Phân loại |
|---|---|:---:|---:|---:|---|
| Danh mục Đề án (`n1104`) | `https://utt.edu.vn/vn/tuyensinh/tuyen-sinh/de-anthong-tin-tuyen-sinh-n1104.html` | `200` | `56,332` B | `0` *(chỉ trỏ bài `a16309` cho 2025)* | `BLOCKED_NOT_OFFICIAL_PDF` |
| Thông tin TS 2025 (`a16309`) | `https://www.utt.edu.vn/vn/tuyensinh/tuyen-sinh-dai-hoc/thong-tin-tuyen-sinh-truong-dai-hoc-cong-nghe-gtvt-nam-2025-gta-a16309.html` | `200` | `204,872` B | `0` | `BLOCKED_NOT_OFFICIAL_PDF` |
| Điểm sàn 2025 (`a16360`) | `https://utt.edu.vn/vn/tuyensinh/tuyen-sinh-dai-hoc/thong-bao-diem-san-dang-ky-xet-tuyen-dai-hoc-chinh-quy-nam-2025-a16360.html` | `200` | `55,580` B | `0` | `BLOCKED_NOT_OFFICIAL_PDF` |
| Điểm chuẩn 2025 (`a16387`) | `https://utt.edu.vn/vn/tuyensinh/tuyen-sinh-dai-hoc/thong-bao-diem-chuan-trung-tuyen-dai-hoc-chinh-quy-nam-2025-a16387.html` | `200` | `125,127` B | `0` | `BLOCKED_NOT_OFFICIAL_PDF` |
| Phương hướng TS 2025 (`a16088`) | `https://utt.edu.vn/vn/tuyensinh/tuyen-sinh/dai-hoc-chinh-quy/phuong-huong-tuyen-sinh-dai-hoc-chinh-quy-nam-2025-a16088.html` | `200` | `111,701` B | `0` | `BLOCKED_NOT_OFFICIAL_PDF` |

*(Ghi chú: Thư mục cách ly `D:\UTT  CHATBOX\du_lieu_cach_ly\pha2c_d6_tuyensinh\` không tải về bất kỳ tệp nào vì `0` tệp PDF gốc chính thức được tìm thấy; tuyệt đối không coi trang HTML, `.docx` hay tệp tự chuyển đổi là PDF gốc. Các truy vấn tìm kiếm `filetype:pdf` trên `utt.edu.vn` chỉ ra thông báo PDF cho hệ **đào tạo từ xa** và **thạc sĩ** 2025, không có Đề án/Thông tin TS ĐH chính quy 2025.)*

### 3.3. Hiện trạng 5 đoạn tổng hợp trong DB (`doan_tai_lieu`)
- **`P2` — `01/DA-DHCNGTVT-2025`** (`0c26d8e8-d30e-41ba-a683-064e47340381`): `4` đoạn tổng hợp siêu ngắn, tổng **`2,196` bytes** (`716 + 647 + 136 + 697`), `0` `tep_tai_lieu`, **`11/23` Q&A có `doan_id = NULL`**.
- **`P3` — `312/TB-HĐTS-2025`** (`71498453-c2b1-40d8-9ab3-1b1d49a5b8dc`): `1` đoạn tổng hợp siêu ngắn, tổng **`424` bytes**, `0` `tep_tai_lieu`, **`1/5` Q&A có `doan_id = NULL`**.
- **Tổng `doan_id = NULL`:** **`12/28` Q&A**.

---

## 4. Các Mâu thuẫn & Sai lệch Nghiêm trọng Đã Phát hiện

1. **Mã trường:** `01/DA` đoạn 1 ghi `GTA (Hà Nội), GTP (Vĩnh Phúc/Phú Thọ)`; trên `utt.edu.vn` 2025 (`a16309`, `a16360`) ghi mã trường **`GTA`**.
2. **Điểm sàn 2025 tự mâu thuẫn & sai lệch hoàn toàn:**
   - `01/DA` đoạn 1 ghi điểm sàn chung `15.00`.
   - `312/TB` đoạn 1 ghi CNTT/Ô tô/Logistics `18.00–21.00`, Xây dựng `16.00–17.50`, Kinh tế `17.00–19.00`, Vĩnh Phúc/Thái Nguyên `15.00`.
   - Các Q&A `P3` lại tự ghi khác cả `312/TB`: CNTT `22.00` (`1a87c429`), Logistics `21.50` / KT `20.00` (`ef003f29`), Xây dựng `18.00–19.00` (`6ca75db0`), Ô tô `21.00–21.50` (`caeaa12b`).
   - Đối chiếu thông báo HTML công khai `a16360` *(chỉ dùng để phát hiện sai lệch, không dùng làm nguồn gốc)*: **PT2 (THPT 2025) `≥ 16.00`** *(riêng ngành Luật `≥ 18.00`)*; **PT3 (Học bạ kết hợp) `≥ 18.00`**; **PT4 (TSA) `≥ 40.18/100`**; **PT5 (HSA) `≥ 56.75/150`**; **PT6 (SPT) `≥ 10.95/30`** *(không phải `4` phương thức, và không phải HSA `75/150`, TSA `50/100` như `5a6b76a6`!)*.
3. **Đảo thứ tự phương thức & thiếu PT5/PT6:** `01/DA` đoạn 2 ghi `PT2 = THPT 2025`, `PT3 = Học bạ`, `PT4 = ĐGNL/ĐGTD`; nhưng Q&A `6b7c6a5a` (#14) đảo thành `PT2 = Học bạ`, `PT3 = THPT 2025`. Cả hai đều thiếu `PT5/PT6` so với `a16360`.
4. **Thông tin "xét tuyển sớm" đã lỗi thời:** Q&A `763f8cee` (#15) và `53f45ac2` (#10) nêu *xét tuyển sớm học bạ `15/03/2025–15/06/2025`, lệ phí `20.000 VNĐ/nguyện vọng`* — năm 2025 Bộ GD&ĐT bãi bỏ xét tuyển sớm.
5. **Quy đổi IELTS:** `ccf52ae6` (#19) và `faff5d46` (#23) ghi `IELTS >= 5.0` (`5.0→8.0`, `5.5→8.5`, `6.0→10.0`), chưa có PDF gốc xác minh (thông tin công khai 2025 có mốc `IELTS >= 4.5`).
6. **Trộn lẫn "điểm chuẩn nhận hồ sơ" với "điểm trúng tuyển":** `96d584a5` (#26) suy đoán cơ sở Vĩnh Phúc/Thái Nguyên "thấp hơn `1.0` đến `3.0` điểm".
7. **Thông tin liên hệ & URL không có `doan_id`:** `2f6e9d5c` (#04) nêu số điện thoại `024.3854.7536`, `0988.354.888`, Phòng 102 - Nhà H1, `doan_id = NULL`; `4dc39f5e` (#09) & `b529cb09` (#18) nêu `utt.edu.vn/tuyensinh` (trong khi `01/DA` ghi `tuyensinh.utt.edu.vn`).

---

## 5. Bảng Kiểm toán Đầy đủ 28 UUID (`23 P2 + 5 P3`)

*(Lưu ý: Toàn bộ 28/28 câu đều đang thiếu PDF gốc trong `tep_tai_lieu`, nên hiện bị chặn an toàn bởi `DB_ONLY`. Nhãn sơ bộ dưới đây đánh giá cả **tính chính xác nội dung** lẫn **khả năng truy xuất nguồn**.)*

| # | Nhóm | UUID đầy đủ | `doan_id` | Câu hỏi (nguyên văn) | Tóm tắt câu trả lời DB | Sai lệch / Cờ cảnh báo | Nhãn sơ bộ |
|---:|:---:|---|:---:|---|---|---|:---:|
| 1 | P2 | `278644eb-0bf1-4472-b968-b757d6ce779a` | Có | Học sinh lớp 12 cần đáp ứng điều kiện gì để nộp hồ sơ xét tuyển vào UTT năm 2025? | Tốt nghiệp THPT/tương đương; đủ sức khỏe; đạt điểm sàn từng phương thức. | Thiếu PDF gốc; nội dung chung khớp quy chế. | `CAN_XAC_MINH_THEM` |
| 2 | P2 | `296ab778-7499-4bfd-b8cf-ef783567446a` | **NULL** | Thí sinh đạt giải học sinh giỏi cấp tỉnh có được cộng điểm ưu tiên xét tuyển vào UTT không? | Cộng điểm ưu tiên: Nhất 2.0, Nhì 1.5, Ba 1.0. | `NO_DOAN_ID`; mốc cộng điểm thưởng/ưu tiên chưa có PDF gốc (cần phân biệt điểm cộng vs điểm ưu tiên theo quy chế Bộ 2025). | `THIEU_CAN_CU` |
| 3 | P2 | `2c7da6c4-f456-4a84-969f-8c9788173453` | Có | Trường UTT có những chương trình đào tạo chất lượng cao hoặc tăng cường tiếng Anh nào? | Cầu đường hợp tác Nhật Bản, CNTT tăng cường tiếng Anh, Logistics chuẩn quốc tế. | Đoạn `01/DA` không nêu các CTĐT CLC này; thiếu PDF gốc. | `THIEU_CAN_CU` |
| 4 | P2 | `2f6e9d5c-3b4f-4895-9635-1fb3aeaab862` | **NULL** | Số hotline và kênh tư vấn tuyển sinh trực tiếp của Hội đồng tuyển sinh UTT là gì? | `024.3854.7536`, `0988.354.888`, `tuyensinh@utt.edu.vn`, P102-H1 54 Triều Khúc. | `NO_DOAN_ID`; số điện thoại/địa chỉ không nằm trong 4 đoạn DB, thiếu PDF gốc. | `THIEU_CAN_CU` |
| 5 | P2 | `3045b39b-32f8-46b2-ad3a-78ae74ddde61` | Có | Thí sinh có thể rút hồ sơ hoặc hủy xác nhận nhập học sau khi đã nộp không? | Rút trước hạn; hủy xác nhận nhập học cần HĐTS đồng ý. | Không có trong 4 đoạn `01/DA`; thiếu PDF gốc. | `CAN_XAC_MINH_THEM` |
| 6 | P2 | `32248985-3023-4915-bd8b-16e09fbb1815` | **NULL** | Thí sinh trúng tuyển xác nhận nhập học trực tuyến trên Cổng thông tin của Bộ GD&ĐT như thế nào? | Đăng nhập `thisinh.thitotnghiepthpt.edu.vn`, chọn `GTA`, bấm xác nhận. | `NO_DOAN_ID`; URL không nằm trong DB; thiếu PDF gốc. | `CAN_XAC_MINH_THEM` |
| 7 | P2 | `355b56f1-8822-43db-940a-9dbf0be87ca0` | Có | Thí sinh tự do đã tốt nghiệp THPT từ các năm trước có được nộp hồ sơ xét tuyển vào UTT không? | Được xét bằng điểm thi THPT năm hiện tại hoặc học bạ THPT. | Cần xác minh quy định chương trình 2006 vs 2018 năm 2025; thiếu PDF gốc. | `CAN_XAC_MINH_THEM` |
| 8 | P2 | `3dc4d42b-b3ed-4e13-8ed7-9280b63790aa` | Có | Thí sinh khuyết tật hoặc thuộc diện dân tộc thiểu số được hưởng chính sách ưu tiên xét tuyển gì? | Khuyết tật nặng/DTTS rất ít người xét tuyển thẳng; KV1 cộng 0.75. | Cần kiểm tra mức khuyết tật *đặc biệt nặng* vs *nặng* theo Quy chế Bộ; thiếu PDF gốc. | `CAN_SUA` |
| 9 | P2 | `4dc39f5e-6627-4d5a-9023-ea3ca07ac06f` | Có | Học sinh THPT có thể tra cứu thông tin tuyển sinh chính thức của UTT ở địa chỉ trang web nào? | `utt.edu.vn/tuyensinh`, `utt.edu.vn/vn/`, Fanpage. | Thiếu `xettuyen.utt.edu.vn` / lệch với `tuyensinh.utt.edu.vn` trong `01/DA`; thiếu PDF gốc. | `CAN_XAC_MINH_THEM` |
| 10 | P2 | `53f45ac2-1acc-4a82-8b72-bcf43fbbea7c` | **NULL** | Lệ phí đăng ký xét tuyển đại học tại UTT là bao nhiêu và nộp theo phương thức nào? | **Xét tuyển sớm** `20.000 VNĐ/nguyện vọng`, quét QR trên phần mềm trường. | `NO_DOAN_ID`; **sai/lỗi thời** (2025 bỏ xét tuyển sớm; lệ phí ĐKXT chung nộp trên cổng Bộ). | `CAN_SUA` |
| 11 | P2 | `5a6b76a6-080e-4247-a5cd-05faa4fd6c17` | **NULL** | UTT có xét tuyển theo kết quả kỳ thi Đánh giá năng lực của ĐHQGHN và Đánh giá tư duy của ĐHBKHN không? | HSA từ **`75/150`**, TSA từ **`50/100`**. | `NO_DOAN_ID`; **sai số liệu** so với `a16360` (HSA `≥ 56.75/150`, TSA `≥ 40.18/100`). | `CAN_SUA` |
| 12 | P2 | `63cef06f-2367-40e6-810e-13652fe21693` | Có | Thời gian công bố danh sách trúng tuyển đợt 1 đại học chính quy UTT là khi nào? | Theo khung Bộ GD&ĐT, thường khoảng 20–22/8 hàng năm. | Không nêu trong 4 đoạn `01/DA`; thiếu PDF gốc. | `CAN_XAC_MINH_THEM` |
| 13 | P2 | `68a2b6cb-b223-41c6-ab83-f84f30f9b363` | Có | Phương thức xét tuyển bằng điểm thi tốt nghiệp THPT năm 2025 của UTT được tính như thế nào? | Tổng 3 môn + điểm ưu tiên, không nhân hệ số trừ khi có quy định riêng. | Thiếu công thức giảm dần điểm ưu tiên từ `22.5` điểm; thiếu PDF gốc. | `CAN_XAC_MINH_THEM` |
| 14 | P2 | `6b7c6a5a-84a4-41bb-862e-1551d03796da` | Có | Trường UTT áp dụng những phương thức xét tuyển đại học chính nào trong năm 2025? | 4 PT: PT1 thẳng, **PT2 học bạ (11 + HK1 12)**, **PT3 THPT**, PT4 ĐGNL/ĐGTD. | **Tự mâu thuẫn** với `01/DA` (đảo PT2↔PT3) & sai so với `a16360` (thiếu PT5, PT6; 2025 xét cả năm 12). | `CAN_SUA` |
| 15 | P2 | `763f8cee-5e71-4b9d-b42d-14c3fc13b780` | Có | Thời gian nhận hồ sơ xét tuyển sớm bằng phương thức học bạ THPT năm 2025 là khi nào? | **Xét tuyển sớm** từ `15/03/2025` đến `15/06/2025`. | **Sai/lỗi thời** (Bộ GD&ĐT 2025 bãi bỏ xét tuyển sớm). | `CAN_SUA` |
| 16 | P2 | `78aa43ec-8c87-4666-ac3b-37e7182b919a` | Có | Thí sinh đăng ký nhiều nguyện vọng vào UTT có bị trừ điểm so với nguyện vọng 1 không? | Không, xét bình đẳng theo điểm xét tuyển. | Đúng nguyên tắc chung của Bộ, nhưng chưa có PDF gốc trong DB. | `CAN_XAC_MINH_THEM` |
| 17 | P2 | `8b2dbd48-289d-4a0b-9577-3ea5333a8033` | **NULL** | Các tổ hợp môn xét tuyển phổ biến của UTT gồm những tổ hợp nào? | A00, A01, D01, D07, C01. | `NO_DOAN_ID`; năm 2025 có thêm nhiều tổ hợp mới theo CT 2018; thiếu PDF gốc. | `CAN_XAC_MINH_THEM` |
| 18 | P2 | `b529cb09-e4eb-40ef-8133-16bf61e68e06` | **NULL** | Học sinh THPT đăng ký xét tuyển học bạ trực tuyến vào UTT như thế nào? | Vào `utt.edu.vn/tuyensinh`, chọn 'Đăng ký xét học bạ', nhập điểm & tải ảnh học bạ. | `NO_DOAN_ID`; 2025 ĐKXT chung trên hệ thống Bộ + cập nhật minh chứng; thiếu PDF gốc. | `CAN_SUA` |
| 19 | P2 | `ccf52ae6-519f-482c-a57a-0409258c29fc` | **NULL** | Điều kiện xét tuyển kết hợp chứng chỉ tiếng Anh quốc tế (IELTS, TOEFL, VSTEP) vào UTT thế nào? | **IELTS `≥ 5.0`** (`5.0→8.0`, `5.5→8.5`, `6.0→10.0`), TOEFL iBT `≥ 45`, VSTEP `≥ B1`. | `NO_DOAN_ID`; **nghi sai bảng quy đổi** (thông tin công khai 2025 có mốc IELTS `≥ 4.5`); thiếu PDF gốc. | `CAN_SUA` |
| 20 | P2 | `d3b6e94d-08be-456e-905c-6d18742e84ae` | **NULL** | Những ngành học mới mở của UTT trong năm tuyển sinh 2025 là những ngành nào? | Đường sắt tốc độ cao & đô thị, Vi mạch bán dẫn, AI ứng dụng. | `NO_DOAN_ID`; chưa có PDF gốc xác nhận đúng tên/mã ngành mới 2025. | `CAN_XAC_MINH_THEM` |
| 21 | P2 | `e6e6f28e-9da5-473d-8e8b-aff26288e96e` | Có | Thí sinh trúng tuyển cần chuẩn bị những hồ sơ gì khi đến trường làm thủ tục nhập học trực tiếp? | 6 loại giấy tờ (giấy báo, học bạ, GCN tốt nghiệp, khai sinh/CCCD, Đảng/Đoàn, ưu tiên). | Không có trong 4 đoạn `01/DA`; thiếu giấy chuyển nghĩa vụ quân sự (nếu có) & PDF gốc. | `THIEU_CAN_CU` |
| 22 | P2 | `f80915b7-1cf6-42da-b58d-ada401fb91ef` | **NULL** | Hồ sơ đăng ký xét tuyển thẳng vào UTT gồm những loại giấy tờ gì? | Phiếu ĐK, bản sao giải thưởng, học bạ, 2 ảnh 3x4, 2 phong bì dán tem. | `NO_DOAN_ID`; không có trong DB; thiếu PDF gốc. | `THIEU_CAN_CU` |
| 23 | P2 | `faff5d46-e3e8-41ec-9c5f-348f08b52764` | **NULL** | Khối ngành Trí tuệ nhân tạo và Công nghệ thông tin UTT có chính sách ưu tiên xét tuyển gì? | Ưu tiên IELTS `≥ 5.0`, HSG tỉnh Tin/Toán/Lý, tốt nghiệp lớp chuyên. | `NO_DOAN_ID`; không có trong DB; lệch mốc IELTS `4.5`; thiếu PDF gốc. | `THIEU_CAN_CU` |
| 24 | P3 | `1a87c429-d32e-44a2-932d-0549b192fa63` | Có | Điểm sàn nhận hồ sơ xét tuyển khối ngành Công nghệ thông tin UTT năm 2025 là bao nhiêu điểm? | Từ **`22.00` điểm** tại Hà Nội (theo `312/TB`). | **Tự mâu thuẫn** `312/TB` (`18–21`), `01/DA` (`15`) & **sai** so với `a16360` (`≥ 16.00`). | `CAN_SUA` |
| 25 | P3 | `6ca75db0-7f80-4900-85ed-eac2edc41fd1` | Có | Điểm sàn các ngành Kỹ thuật xây dựng công trình giao thông của UTT năm 2025 là bao nhiêu? | Từ **`18.00–19.00` điểm**. | **Tự mâu thuẫn** `312/TB` (`16–17.5`) & **sai** so với `a16360` (`≥ 16.00`). | `CAN_SUA` |
| 26 | P3 | `96d584a5-a9cf-429f-8650-0ecd494520d6` | **NULL** | Thí sinh xét tuyển vào Cơ sở Vĩnh Phúc và Thái Nguyên có điểm chuẩn khác Trụ sở Hà Nội không? | **"Điểm chuẩn nhận hồ sơ"** và điểm trúng tuyển thường thấp hơn `1.0–3.0` điểm. | `NO_DOAN_ID`; **trộn khái niệm** điểm sàn vs điểm chuẩn; suy đoán `1–3` điểm không căn cứ. | `TACH_VE` |
| 27 | P3 | `caeaa12b-9bc6-444f-b547-96e02520e0ec` | Có | Điểm sàn ngành Công nghệ kỹ thuật ô tô và Kỹ thuật điều khiển tự động hóa năm 2025 của UTT là bao nhiêu? | Từ **`21.00–21.50` điểm** (theo `312/TB`). | **Tự mâu thuẫn** `312/TB` (`18–21`) & **sai** so với `a16360` (`≥ 16.00`). | `CAN_SUA` |
| 28 | P3 | `ef003f29-1d35-4add-aa80-f90c8d7ba6d0` | Có | Điểm sàn ngành Logistics và Quản trị kinh doanh năm 2025 của UTT lấy bao nhiêu điểm? | Logistics **`21.50`**, QTKD/TCNH/KT **`20.00`** (theo `312/TB`). | **Tự mâu thuẫn** `312/TB` (`18–21` / `17–19`) & **sai** so với `a16360` (`≥ 16.00`). | `CAN_SUA` |

**Thống kê nhãn sơ bộ (28 Q&A):**
- `GIU_NGUYEN`: **`0`**
- `CAN_SUA`: **`11`** (`#8, #10, #11, #14, #15, #18, #19, #24, #25, #27, #28`)
- `TACH_VE`: **`1`** (`#26`)
- `THIEU_CAN_CU`: **`6`** (`#2, #3, #4, #21, #22, #23`)
- `CAN_XAC_MINH_THEM`: **`10`** (`#1, #5, #6, #7, #9, #12, #13, #16, #17, #20` = **`10`** câu)
- *(Tổng: `0 + 11 + 1 + 6 + 10 = 28`.)*

---

## 6. Rủi ro Trộn Phạm vi (Scope-Mixing Guard) Cho Pha D6

Nếu về sau có PDF gốc Tuyển sinh 2025 và tiến hành nạp, cần bổ sung Guard mới (dự kiến `G12+`) để chặn:
1. **Năm tuyển sinh (`2025` vs `2026`/`2027`):** Không lấy điểm sàn/điểm chuẩn/phương thức `2025` trả lời cho câu hỏi tuyển sinh `2026`/`2027` (hoặc ngược lại).
2. **Hệ đào tạo:** Chặn dùng nguồn ĐH chính quy trả lời cho câu hỏi **liên thông, văn bằng 2, đào tạo từ xa (`1545`), thạc sĩ/tiến sĩ**.
3. **Điểm sàn vs Điểm chuẩn trúng tuyển:** Không trả lời điểm chuẩn bằng điểm sàn nhận hồ sơ (`a16360` vs `a16387`).
4. **Cơ sở đào tạo:** Không suy đoán mức chênh `1–3` điểm giữa Hà Nội (`GTA`), Vĩnh Phúc và Thái Nguyên khi văn bản không quy định.
5. **Chính sách cũ (xét tuyển sớm, `512`):** Chặn khẳng định "xét tuyển sớm học bạ tháng 3–6" và chặn trộn học phí/MGHP (`2754`/`238`) hoặc học bổng (`4030`) vào câu hỏi tuyển sinh.

---

## 7. `DECISIONS NEEDED FROM OWNER`

Do **0 tệp PDF gốc chính thức** cho `P2` (`01/DA-DHCNGTVT-2025`) và `P3` (`312/TB-HĐTS-2025`) được tìm thấy công khai, đề nghị Chủ dự án phê duyệt **1 trong 3 phương án**:

- **Phương án D6-A (Khuyến nghị — Giữ nguyên tắc `DB_ONLY`):**
  - Tạm giữ `P2 + P3` ở trạng thái bị chặn `DB_ONLY` (không nạp HTML/DOCX).
  - Chủ dự án cung cấp trực tiếp bản PDF gốc chính thức có dấu đỏ/chữ ký số từ Nhà trường (nếu có) vào `D:\UTT  CHATBOX\du_lieu_cach_ly\pha2c_d6_tuyensinh\`, sau đó mới chạy `D6-2` (OCR/kiểm chứng + viết lại 28 Q&A + Guard `G12+` + bộ benchmark TS 2025).
- **Phương án D6-B (Dọn sạch 28 Q&A sai lệch trên DB trước — tương tự `D5d-2`):**
  - Chuyển toàn bộ hoặc `12` Q&A sai lệch nặng (`11 CAN_SUA + 1 TACH_VE`) sang `CHO_RA_SOAT` để phòng ngừa trường hợp sau này tắt `DB_ONLY` hoặc xuất báo cáo sai, giữ nguyên `0` `tep_tai_lieu`. (Yêu cầu gói SQL ký số RSA-2048 riêng.)
- **Phương án D6-C (Tạm gác gói Tuyển sinh 2025, chuyển sang tài liệu có PDF gốc sẵn):**
  - Lưu ý trong `scratch/official_pdfs/` đã có sẵn một số PDF chính thức (`1545/QĐ-ĐHCNGTVT` đào tạo từ xa, `3789/QĐ-ĐHCNGTVT`, `mot_cua_a16171`, `4029`, `2677`, `2678`, `qc_2023`, v.v.) — có thể ưu tiên kiểm toán và nạp các tài liệu đã có PDF vật lý hoặc `456/TB` học phí / `CH-013`, `CH-019` để tăng trực tiếp điểm benchmark `14/20`.
