# BÁO CÁO KIỂM TOÁN ĐỘ CHÍNH XÁC & CĂN CỨ NGUỒN KHO 150 Q&A – UTT AI ASSISTANT

- **Ngày kiểm toán:** 2026-12-06
- **Phạm vi dữ liệu:** `du_lieu/kho_hoi_dap.json` (150 Q&A), `du_lieu/kho_hoi_dap.csv` (150 Q&A), `du_lieu/danh_muc_tai_lieu.json` (29 tài liệu / 56 URL), và PostgreSQL staging `127.0.0.1:5435/utt_ai_assistant_staging`.
- **Nguyên tắc thực hiện:** Thuần kiểm toán dữ liệu (Read-Only). Không sửa JSON/CSV gốc, không sửa DB staging `5435`, Docker `5433` hay production; không bịa PDF/URL hoặc nội dung thay thế khi thiếu căn cứ.

---

## 1. TỔNG QUAN ĐIỀU HÀNH (TRẢ LỜI 4 CÂU HỎI CỐT LÕI)

| Câu hỏi kiểm toán | Kết luận định lượng & thực chất |
|---|---|
| **1. Bao nhiêu câu trả lời thực sự đúng và đủ căn cứ?** | **14/150 (9.3%)** đạt `VERIFIED_CORRECT` (STT: 13, 52, 74, 80, 83, 85, 96, 101, 109, 112, 138, 140, 141, 145). Tất cả đều được đối chiếu trực tiếp với toàn văn `1710/QĐ-ĐHCNGTVT` (`toan_van_1710.txt` + PDF gốc + `a15936.html`). |
| **2. Bao nhiêu câu đúng trọng tâm nhưng chưa có căn cứ xác minh thực sự?** | **93/150 (62.0%)** đạt `RELEVANT_UNVERIFIED`. Câu trả lời bám sát câu hỏi nhưng tài liệu viện dẫn không có PDF/toàn văn gốc trên ổ đĩa và link nguồn trên `utt.edu.vn` trả soft-404/trang chung. |
| **3. Bao nhiêu câu lệch câu hỏi, suy diễn, sai một phần, lỗi thời, hoặc sai sự thật?** | **43/150 (28.7%)**, gồm: **34** `PARTIALLY_CORRECT` (suy diễn/thêm chi tiết không nằm trong đoạn nguồn), **7** `FACTUALLY_WRONG` (mâu thuẫn trực tiếp với nguồn chính thức/DB), và **2** `OUTDATED` (lỗi thời so với thông tin hiện hành trên `utt.edu.vn`). Về mặt chủ đề câu hỏi, `150/150` đạt `relevance_score = 5` (không có câu lạc đề hoàn toàn trong kho gốc). |
| **4. Có nên tiếp tục phê duyệt dữ liệu hàng loạt không? Thứ tự làm sạch chuẩn là gì?** | **KHÔNG NÊN phê duyệt hàng loạt.** Việc có URL `HTTP 200`, có `ma_doan`, hoặc gán nhãn `DA_XAC_MINH` không đồng nghĩa nội dung đúng. Cần giữ nguyên trạng thái `115 CON_HIEU_LUC / 35 CHO_RA_SOAT` và xử lý theo đúng 4 bước: **(1)** Sửa/chặn ngay **16 ca P0** (sai sự thật, lỗi thời, thêm chi tiết sai); **(2)** Thu thập & xác minh PDF/văn bản gốc cho 28/29 tài liệu còn thiếu; **(3)** Rà soát **91 ca P1** sau khi có văn bản gốc; **(4)** Chuẩn hóa **29 ca P2** (chính tả/đồng bộ `1710` & `hoi_dap_nguon`). |

---

## 2. PHƯƠNG PHÁP KIỂM TOÁN & PHÂN TÁCH MỨC ĐỘ TIN CẬY

Kiểm toán kết hợp đối chiếu thực địa ngoài Internet (`utt.edu.vn` via `curl.exe` + `search_web`), toàn văn `1710/QĐ-ĐHCNGTVT` trên ổ đĩa, và đối chiếu đoạn DB `doan_tai_lieu` trong PostgreSQL staging `5435`:

- **`HUMAN_INSPECTED_PRIORITY`: 23 câu** — Đọc kiểm trực tiếp từng chữ đối chiếu với thông báo tuyển sinh `a16360.html` (21/07/2025), học phí/thanh toán/liên hệ/chuẩn đầu ra/phúc khảo trên `utt.edu.vn`, và đoạn DB (`689`, `2104`, `512`, `215`, `01/GT`, `1672`).
- **`AUTO_CROSSCHECKED_1710_FULLTEXT`: 19 câu** — Đối chiếu tự động với toàn văn `toan_van_1710.txt` (611 dòng).
- **`AUTO_DB_CHUNK_CHECK`: 108 câu** — Kiểm tra khớp phát biểu với đoạn `doan_tai_lieu` hiện có trong staging DB (lưu ý: đoạn DB chưa có PDF gốc xác minh nên chỉ phát hiện thêm chi tiết suy diễn/`PARTIALLY_CORRECT`, không kết luận `VERIFIED_CORRECT`).

---

## 3. KẾT QUẢ KIỂM TRA 56 URL NGUỒN (`ALL-SOURCE-URL-AUDIT.csv`)

- Tổng số URL duy nhất trong `danh_muc_tai_lieu.json`: **56 URL** (`WEB_PAGE`: 29, `PDF_LINK`: 27).
- Khi kiểm tra bằng `curl.exe` (Windows Root CA store), **56/56 URL trả `HTTP 200`**, nhưng kiểm tra thực chất nội dung HTML/Content-Type phản hồi cho thấy:
  - **27/27 `PDF_LINK` (100%) trả `text/html` soft-404**, không phải file PDF thực.
  - **28/29 `WEB_PAGE` trả trang chung / soft-404** (không chứa số hiệu văn bản mục tiêu).
  - **Chỉ 1/56 URL (`a15936.html` của `1710/QĐ-ĐHCNGTVT`) khớp đúng tài liệu mục tiêu** và có file PDF/toàn văn gốc trên ổ đĩa (`has_local_pdf_or_html_on_disk = True`).

---

## 4. ĐỐI CHIẾU `kho_hoi_dap.json` vs `kho_hoi_dap.csv` vs STAGING DB `5435` (`JSON-VS-STAGING-DIFFERENCES.csv`)

- **`kho_hoi_dap.json` & `kho_hoi_dap.csv`:** Khớp nhau 100% với **150 Q&A** (`122 CON_HIEU_LUC / 28 CHO_RA_SOAT`).
- **PostgreSQL Staging (`127.0.0.1:5435/utt_ai_assistant_staging`):** **150 Q&A** (`115 CON_HIEU_LUC / 35 CHO_RA_SOAT`), `hoi_dap_nguon = 136`, `tai_lieu = 29`, `phien_ban_tai_lieu = 29`, `doan_tai_lieu = 71`, `tep_tai_lieu = 0`.
- **Các sai lệch phát hiện giữa JSON và Staging DB:**
  - **11 khác biệt trạng thái (`status_diff`):** 9 câu từ `CON_HIEU_LUC -> CHO_RA_SOAT` (STT: `14, 24, 42, 43, 47, 49, 59, 94, 111`) và 2 câu từ `CHO_RA_SOAT -> CON_HIEU_LUC` (STT: `25, 112`).
  - **12 câu khác nội dung `cau_tra_loi`:** STT `13, 52, 70, 74, 80, 83, 85, 91, 96, 140, 141, 145` (đều thuộc `1710/QĐ-ĐHCNGTVT`).
  - **67 câu có `doan_id IS NULL`** trong DB (`64` câu giữ nguyên trạng thái + `3` câu có `status_diff`).
  - **17 câu không có dòng nào trong `hoi_dap_nguon`** (`12` câu `1710` bị sửa nội dung + `5` câu khác).

---

## 5. PHÂN TÍCH 150 Q&A & 211 PHÁT BIỂU CỐT LÕI (CLAIMS)

### 5.1. Phân bố nhãn 150 Q&A (`ALL-150-QA-RELEVANCE-ACCURACY.csv`)

| Nhãn chính (`primary_label`) | Số lượng | Tỷ lệ | Ý nghĩa kiểm toán |
|---|---:|---:|---|
| `VERIFIED_CORRECT` | 14 | 9.3% | Đúng nội dung và có văn bản gốc `1710` đối chiếu trực tiếp. |
| `RELEVANT_UNVERIFIED` | 93 | 62.0% | Trả lời đúng trọng tâm câu hỏi nhưng chưa có PDF/nguồn gốc xác minh. |
| `PARTIALLY_CORRECT` | 34 | 22.7% | Có phần khớp đoạn DB nhưng tự thêm chi tiết/điều kiện chưa có căn cứ. |
| `FACTUALLY_WRONG` | 7 | 4.7% | Sai sự thật hoặc mâu thuẫn trực tiếp với nguồn chính thức/đoạn DB. |
| `OUTDATED` | 2 | 1.3% | Số liệu/quy trình lỗi thời so với thông tin công khai mới nhất trên `utt.edu.vn`. |

### 5.2. Phân bố 211 phát biểu (`CLAIM-BY-CLAIM-VERIFICATION.csv`)

- `UNVERIFIED`: **139** | `UNSUPPORTED`: **39** | `CORRECT`: **24** | `CONTRADICTED`: **7** | `OUTDATED`: **2**.

### 5.3. Chi tiết 16 ca ưu tiên P0 cần xử lý ngay (`PROPOSED-QA-CORRECTIONS.csv`)

| STT JSON | Mã Q&A (`ma_qa`) | Trạng thái xác minh | Tóm tắt vấn đề phát hiện |
|---:|---|---|---|
| 1 | `ef003f29...` | `CONTRADICTED` | Câu trả lời nêu điểm sàn riêng từng ngành (21.50/22.00/20.00/18-21) trái với Thông báo chính thức ngày 21/07/2025 trên utt.edu.vn (a16360.html): PT2 >= 16.00 chung (riêng Luật >= 18.00), PT3 >= 18.00, TSA >= 40.18, HSA >= 56.75, SPT >= 10.95. |
| 2 | `1a87c429...` | `CONTRADICTED` | Câu trả lời nêu điểm sàn riêng từng ngành (21.50/22.00/20.00/18-21) trái với Thông báo chính thức ngày 21/07/2025 trên utt.edu.vn (a16360.html): PT2 >= 16.00 chung (riêng Luật >= 18.00), PT3 >= 18.00, TSA >= 40.18, HSA >= 56.75, SPT >= 10.95. |
| 5 | `f9004c53...` | `UNSUPPORTED` | Đáp án tự thêm chi tiết không có trong đoạn DB 215 (24/7, Hà Nội/Vĩnh Phúc, giá 250.000-500.000đ, hoặc quy định về muộn). Chưa có PDF gốc 215. |
| 22 | `87a9be74...` | `CONTRADICTED` | JSON ghi Trưởng khoa giảm 80%, Phó khoa giảm 70%, mâu thuẫn với đoạn DB 689 (Trưởng khoa giảm 50%, Phó khoa giảm 40%, Trưởng bộ môn 30%). Chưa có PDF gốc 689 để chốt cuối cùng. |
| 38 | `223be654...` | `UNSUPPORTED` | Đáp án tự thêm chi tiết không có trong đoạn DB 215 (24/7, Hà Nội/Vĩnh Phúc, giá 250.000-500.000đ, hoặc quy định về muộn). Chưa có PDF gốc 215. |
| 42 | `8dd52f0f...` | `OUTDATED` | Số liệu tài khoản/mức thu (1460... Hà Tây hoặc 385.000đ/TC) lệch với thông tin công khai trên utt.edu.vn (2024-2025: 397.000đ KT / 470.000đ KT-CN; thanh toán QR/định danh V100118+MSV, V5UTTHP+MSV). Văn bản 128/456 ở trạng thái CHUA_XAC_MINH. |
| 50 | `2360000a...` | `CONTRADICTED` | JSON ghi phục vụ tối thiểu gấp 03 lần thời gian đào tạo và bồi hoàn kinh phí; đoạn DB 2104 Điều 6 ghi tối thiểu 05 năm sau tốt nghiệp và không nêu bồi hoàn. Chưa có PDF gốc 2104. |
| 65 | `0089c846...` | `UNSUPPORTED` | Đáp án tự thêm chi tiết không có trong đoạn DB 215 (24/7, Hà Nội/Vĩnh Phúc, giá 250.000-500.000đ, hoặc quy định về muộn). Chưa có PDF gốc 215. |
| 78 | `22ab2d84...` | `UNSUPPORTED` | Đáp án thêm điều kiện 'bị kỷ luật từ mức Khiển trách trở lên' không có trong đoạn DB 512 Điều 4 (chỉ có điểm F và >= 14 tín chỉ). Chưa có PDF gốc 512. |
| 94 | `a0586f87...` | `OUTDATED` | Số liệu tài khoản/mức thu (1460... Hà Tây hoặc 385.000đ/TC) lệch với thông tin công khai trên utt.edu.vn (2024-2025: 397.000đ KT / 470.000đ KT-CN; thanh toán QR/định danh V100118+MSV, V5UTTHP+MSV). Văn bản 128/456 ở trạng thái CHUA_XAC_MINH. |
| 103 | `96d584a5...` | `CONTRADICTED` | Câu trả lời nêu điểm sàn riêng từng ngành (21.50/22.00/20.00/18-21) trái với Thông báo chính thức ngày 21/07/2025 trên utt.edu.vn (a16360.html): PT2 >= 16.00 chung (riêng Luật >= 18.00), PT3 >= 18.00, TSA >= 40.18, HSA >= 56.75, SPT >= 10.95. |
| 121 | `ef22787d...` | `UNSUPPORTED` | Đáp án thêm điều kiện 'bị kỷ luật từ mức Khiển trách trở lên' không có trong đoạn DB 512 Điều 4 (chỉ có điểm F và >= 14 tín chỉ). Chưa có PDF gốc 512. |
| 131 | `fcd5bd50...` | `UNSUPPORTED` | Câu trả lời thêm phát biểu không nằm trong đoạn DB liên kết: 75 nam. Chưa có PDF gốc. |
| 133 | `9baec88b...` | `UNSUPPORTED` | Đáp án tự thêm chi tiết không có trong đoạn DB 215 (24/7, Hà Nội/Vĩnh Phúc, giá 250.000-500.000đ, hoặc quy định về muộn). Chưa có PDF gốc 215. |
| 143 | `6ca75db0...` | `CONTRADICTED` | Câu trả lời nêu điểm sàn riêng từng ngành (21.50/22.00/20.00/18-21) trái với Thông báo chính thức ngày 21/07/2025 trên utt.edu.vn (a16360.html): PT2 >= 16.00 chung (riêng Luật >= 18.00), PT3 >= 18.00, TSA >= 40.18, HSA >= 56.75, SPT >= 10.95. |
| 144 | `caeaa12b...` | `CONTRADICTED` | Câu trả lời nêu điểm sàn riêng từng ngành (21.50/22.00/20.00/18-21) trái với Thông báo chính thức ngày 21/07/2025 trên utt.edu.vn (a16360.html): PT2 >= 16.00 chung (riêng Luật >= 18.00), PT3 >= 18.00, TSA >= 40.18, HSA >= 56.75, SPT >= 10.95. |

---

## 6. TỔNG HỢP ĐỀ XUẤT CHỈNH SỬA & LỘ TRÌNH LÀM SẠCH (`PROPOSED-QA-CORRECTIONS.csv`)

- Tổng số Q&A có đề xuất xử lý/bổ sung căn cứ: **136/150** (`14` câu `VERIFIED_CORRECT` không cần sửa).
- Phân bổ mức độ ưu tiên: **`P0`: 16** | **`P1`: 91** | **`P2`: 29**.
- **Lộ trình khuyến nghị:**
  1. **Giai đoạn 1 (P0 - 16 câu):** Chuyển hoặc giữ ở `CHO_RA_SOAT` (không để `CON_HIEU_LUC` phát ra câu sai), cập nhật lại số liệu điểm sàn 2025 (`a16360.html`), học phí/thanh toán 2024–2025, và làm rõ mâu thuẫn nội bộ DB (`689`, `2104`, `512`, `215`).
  2. **Giai đoạn 2 (Thu thập nguồn gốc):** Yêu cầu đơn vị quản trị cung cấp PDF/văn bản gốc cho 28 tài liệu còn lại trong `danh_muc_tai_lieu.json` (đặc biệt xác minh các số hiệu `2104/QC`, `512/QD`, `215/QD`, `689/QD` vốn không tìm thấy trên `utt.edu.vn`).
  3. **Giai đoạn 3 (P1 - 91 câu & P2 - 29 câu):** Đối chiếu lại từng câu với văn bản gốc sau khi có PDF, đồng thời đồng bộ lại `hoi_dap_nguon` và `doan_id` bị thiếu trong staging DB.

---

## 7. HẠN CHẾ CỦA ĐỢT KIỂM TOÁN

- Trên ổ đĩa hiện chỉ có toàn văn đầy đủ của **1/29 văn bản** (`1710/QĐ-ĐHCNGTVT`), nên **93/150 câu** thuộc các văn bản nội bộ/chưa có PDF gốc chỉ có thể kết luận `RELEVANT_UNVERIFIED`.
- Các câu thuộc nhóm `1710` có nội dung chưa sửa theo thông tư/quy chế mới hơn (nếu có ban hành sau 2023) cần đơn vị đào tạo xác nhận thêm tính hiệu lực hiện hành.
