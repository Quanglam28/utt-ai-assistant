# PHA 2C-D5d-3A — BÁO CÁO OCR BẢN SAO NĐ 238/2025, TÁCH SẠCH QĐ 2754 & KIỂM CHỨNG GROUNDING NHÁP 4 UUID NHÓM A

- **Giai đoạn:** `PHA 2C-D5d-3A` *(100% READ-ONLY đối với Staging `5435` và tệp gốc trong `pha2c_d5b1a\`)*
- **Trạng thái tổng thể:** `COMPLETED_READY_FOR_D5D3B` *(4/4 UUID Nhóm A đạt `PASS` trên `bo_kiem_chung_phat_bieu.py` in-memory; 0 DDL/DML; 0 sửa code runtime/test; 0 chép PDF vào `du_lieu/`)*
- **Ngày thực hiện:** `17/12/2026`
- **Thư mục làm việc cách ly:** `D:\UTT  CHATBOX\du_lieu_cach_ly\pha2c_d5d3_ocr_work\`
- **Quyết định áp dụng:** `Q3=3A`, `Q4=4A`, `Q5=5A` *(không đưa địa chỉ/giờ thu chỉ có trong `.docx`)*, `Q6=6A`, `CC-A` *(giữ 1 UUID `cc86bb2f` với 3 mục tách vế rõ ràng)*.

---

## 0. XỬ LÝ MỞ KHÓA MÔI TRƯỜNG & KIỂM TRA TIỀN ĐIỀU KIỆN / HẬU KIỂM

### 0.1. Cài đặt OCR cục bộ & Khởi động lại cụm Staging
1. **Công cụ OCR tiếng Việt 100% cục bộ (Phương án 1):**
   - **Tesseract-OCR `v5.5.0.20241111`** (`leptonica-1.85.0`) cài ở phạm vi người dùng (không cần quyền Administrator) tại `C:\Users\Admin\AppData\Local\Programs\Tesseract-OCR\tesseract.exe`.
   - **Mô hình tiếng Việt `vie.traineddata`** từ `tesseract-ocr/tessdata_best` (`12,435,550` bytes) tại `tessdata\vie.traineddata`.
   - **PyMuPDF (`pymupdf 2.2`)** cài qua `pip` cho Python 3.12 (`C:\Users\Admin\AppData\Local\Programs\Python\Python312\python.exe`).
   - Toàn bộ quá trình render PDF và nhận dạng chữ chạy **100% offline trên máy**, tuyệt đối không gửi tài liệu ra bất kỳ API bên ngoài nào.
2. **Xử lý stale `postmaster.pid` & Khởi động cụm Staging:**
   - Xác nhận PID `78596` không còn tồn tại; sao lưu `postmaster.pid` thành `postmaster.pid.stale.78596.bak` trước khi gỡ bỏ.
   - *(Ghi chú trung thực vận hành)*: Ở lần gọi `pg_ctl start` đầu tiên không truyền `-o "-p 5435 -h 127.0.0.1"`, cụm `pg_staging` mặc định lắng nghe `5432` trong vài giây (do `postgresql.conf` không khóa cứng `port = 5435`) và tiến trình tự kết thúc khi lệnh shell non-daemon đóng; không có dữ liệu nào bị ghi hay chỉnh sửa, và không kill bất kỳ `postgres.exe` nào khác đang chạy trên máy. Sau đó cụm `pg_staging` được khởi động ổn định bằng `postgres.exe -D ...\scratch\pg_staging -p 5435 -h 127.0.0.1` ở chế độ daemon (`IsDaemon=true`).
   - **3 daemon Staging đang hoạt động:**
     - PostgreSQL Staging `127.0.0.1:5435` (`task-33`)
     - Backend FastAPI Staging `http://127.0.0.1:8001` (`task-40`, chạy với `utt_app_runtime`, `MOI_TRUONG=staging`, `CHE_DO_XAC_MINH_TEP_GOC=DB_ONLY`, `BAT_BUOC_TEP_GOC_TU_DB=True`, `BAT_LLM=False`, `FAISS_ACTIVE=False`, `DONG_BANG_KHO_TRI_THUC=True`)
     - Frontend Vite Staging `http://127.0.0.1:5174` (`task-41`, `VITE_API_URL=http://127.0.0.1:8001`)

### 0.2. Bảng đối chiếu Tiền điều kiện & Hậu kiểm (Pre vs. Post)

Truy vấn DB thực hiện 100% `READ-ONLY` qua tài khoản `utt_app_runtime` với `SET TRANSACTION READ ONLY`:

| Hạng mục kiểm tra | Kỳ vọng | Tiền điều kiện | Hậu kiểm | Kết quả |
|---|---|---|---|:---:|
| `system_identifier` (`pg_control_system()`) | `7714358299993459420` | `7714358299993459420` | `7714358299993459420` | **PASS** |
| `kho_hoi_dap` (`Tổng / CON_HIEU_LUC / CHO_RA_SOAT`) | `150 (125 / 25)` | `(150, 125, 25)` | `(150, 125, 25)` | **PASS** |
| `tai_lieu` | `30` | `30` | `30` | **PASS** |
| `tep_tai_lieu` | `2` (`1710`, `4030`) | `2` (`QD_4030...pdf`, `QUYET_DINH_1710...pdf`) | `2` (`QD_4030...pdf`, `QUYET_DINH_1710...pdf`) | **PASS** |
| `hoi_dap_nguon` | `180` | `180` | `180` | **PASS** |
| `STT 52` (`e26da540-1606-4030-bde2-1269a3b7f8dc`) | `('CHO_RA_SOAT', 2)` | `('CHO_RA_SOAT', 2)` | `('CHO_RA_SOAT', 2)` | **PASS** |
| `STT 91` (`07185dd2-2d22-4869-91a7-ac3b06b21355`) | `('CHO_RA_SOAT', 0)` | `('CHO_RA_SOAT', 0)` | `('CHO_RA_SOAT', 0)` | **PASS** |
| `du_lieu/*.pdf` | Đúng 2 tệp (`1710`, `4030`) | 2 tệp | 2 tệp | **PASS** |
| `QD_2754_2024_UTT_Mien_giam_hoc_phi.pdf` (bytes) | `1,788,500` | `1,788,500` | `1,788,500` | **PASS** |
| `QD_2754` SHA-256 | `52f61b17eb1702efc471479dfa58706bf611661389d716bf528268af7bbb44de` | Khớp 100% | Khớp 100% | **PASS** |
| `ND_238_2025_ND_CP.signed.pdf` (bytes) | `1,625,263` | `1,625,263` | `1,625,263` | **PASS** |
| `ND_238` SHA-256 | `b9bb871fa524482a1f61d48ba953c0ae5f776326df34292298cf7ce0d2bf5c46` | Khớp 100% | Khớp 100% | **PASS** |
| Backend `http://127.0.0.1:8001/docs` | HTTP `200` | HTTP `200` | HTTP `200` | **PASS** |
| Frontend `http://127.0.0.1:5174/` | HTTP `200` | HTTP `200` | HTTP `200` | **PASS** |

---

## 1. PHẦN 1 — OCR BẢN SAO `ND_238_2025_ND_CP.signed.pdf` (35 TRANG) & ĐỐI SOÁT ĐIỀU KHOẢN

### 1.1. Tổng quan chất lượng OCR 35/35 trang
- **Bản sao xử lý:** `pha2c_d5d3_ocr_work\source_copies\ND_238_2025_ND_CP.signed.pdf` *(khớp 100% SHA-256 với tệp gốc)*.
- **Cấu hình:** PyMuPDF render **300 DPI** → Tesseract 5.5.0 `--oem 1 --psm 3 -l vie` (`tessdata_best`), 6 tiến trình song song.
- **Tổng hợp:** **35/35 trang** xuất thành công tại `nd238_ocr_pages\page_01.txt .. page_35.txt` | Tổng **`77,964` ký tự** | Độ tin cậy trung bình (mean word confidence): **`93.46%`** | Tổng thời gian: **`151.78s`**.
- **Nhận xét phân bố độ tin cậy:**
  - Các trang điều khoản trọng yếu (`tr. 14–22`, `tr. 28–29`): đạt **`92.99% – 95.70%`** (chỉ 0–9 từ `<60%`/trang).
  - Các trang có bảng biểu hoặc dấu đỏ/khung biểu mẫu (`tr. 9`: `89.04%`, `tr. 32`: `80.87%`, `tr. 33`: `86.07%`, `tr. 35`: `87.86%`) có độ tin cậy thấp hơn do chữ ký/dấu mộc và kẻ bảng.
  - Chi tiết từng trang lưu tại `nd238_ocr_metrics.json`.

### 1.2. Phát hiện pháp lý & đối soát quan trọng so với bản nháp `D5d-1`

Toàn bộ các trang scan 300 DPI chứa Phần mở đầu và 7 điều khoản trọng yếu (`tr. 1, 14, 15, 16, 17, 19, 21, 22, 28, 29`) đã được **đối chiếu trực quan từng chữ trên ảnh PNG** để sửa sạch mọi lỗi dấu OCR (ví dụ: `chỉ phí` → `chi phí`, `Đồi tượng` → `Đối tượng`, `Phụ lục JII` → `Phụ lục III`, `xã khu vực II` → `xã khu vực III` do vệt kẻ dọc scan ở tr. 16, `học bồ sung` → `học bổ sung`, đồng thời sửa lỗi chép nhầm `, hỗ trợ` trong tên trích dẫn `NĐ 81/2021/NĐ-CP` tại `Điều 28 K4` tr. 28: `"miễn, giảm, hỗ trợ học phí"` → `"miễn, giảm học phí"`). Quá trình đối soát phát hiện **4 điểm sai lệch/khác biệt quan trọng** so với bản nháp `D5d-1`:

1. **Tần suất nộp bổ sung giấy xác nhận hộ nghèo/cận nghèo (`Điều 18 Khoản 7`, tr. 19):**
   - Bản nháp `D5d-1` ghi *"vào đầu năm"*.
   - **Nguyên văn `NĐ 238/2025 Điều 18 K7` (tr. 19):** *"Riêng đối với người học thuộc diện hộ nghèo, hộ cận nghèo thì vào **mỗi đầu học kỳ** phải nộp bổ sung giấy xác nhận hộ nghèo, hộ cận nghèo để làm căn cứ xem xét miễn, giảm học phí và hỗ trợ chi phí học tập cho kỳ học tiếp theo."*
   - **Khác biệt với `QĐ 2754 Điều 9 K2` (tr. 5):** `QĐ 2754` ghi *"vào **đầu năm hành chính**"*. Cần tách rõ 2 mốc trong câu trả lời `3a260751`.
2. **Câu chữ về "học lại / học kỳ hè / học kỳ dự thính" (`Điều 19 Khoản 8`, tr. 21):**
   - Tìm kiếm trên toàn bộ 35 trang OCR: **`học kỳ hè` = 0 lần**, **`học kỳ dự thính` = 0 lần**!
   - **Nguyên văn `NĐ 238/2025 Điều 19 K8` (tr. 21):** *"Không áp dụng chế độ miễn, giảm, hỗ trợ học phí và hỗ trợ chi phí học tập trong thời gian người học bị kỷ luật ngừng học hoặc buộc thôi học, bảo lưu, **học lưu ban, học lại, học bổ sung**. Trường hợp người học phải dừng học; học lại, bảo lưu, lưu ban (không quá một lần) do ốm đau, tai nạn hoặc dừng học vì lý do bất khả kháng không do kỷ luật hoặc tự thôi học thì thủ trưởng cơ sở giáo dục xem xét cho tiếp tục học tập theo quy định và tiếp tục được hưởng chính sách hỗ trợ quy định tại Nghị định này."*
   - Do đó **phải bỏ** cụm *"học kỳ hè hay học kỳ dự thính"* và *"trả nợ"* (không có trong `238/2025` lẫn `2754`), thay bằng đúng nguyên văn Điều 19 Khoản 8 (kèm ngoại lệ 1 lần bất khả kháng/ốm đau/tai nạn).
3. **Biểu mẫu, loại bản sao & tên cổng nộp trực tuyến (`Điều 18 Khoản 3`, tr. 17):**
   - Biểu mẫu: **Phụ lục III** (tr. 32).
   - Loại bản sao chấp nhận: bản sao chứng thực, **bản sao kèm bản chính để đối chiếu**, hoặc **bản sao từ sổ gốc**.
   - 3 kênh nộp: nộp trực tiếp, qua bưu điện, hoặc qua **cổng dịch vụ công quốc gia** *(không phải "Cổng dịch vụ công trực tuyến" chung chung)*.
4. **Chủ thể hộ nghèo/cận nghèo đối với SV DTTS (`Điều 15 Khoản 7`, tr. 14):**
   - Nguyên văn ghi rõ: *"có cha hoặc mẹ hoặc cả cha và mẹ **hoặc ông, bà (trong trường hợp ở với ông, bà)** thuộc hộ nghèo hoặc hộ cận nghèo theo quy định của Thủ tướng Chính phủ"*.

### 1.3. Bảng đối soát điều khoản trọng yếu của `238/2025/NĐ-CP`

| Điều / Khoản | Trang PDF | Nội dung trọng yếu đã đối soát nguyên văn | Tình trạng hiệu đính |
|---|---:|---|---|
| **Phần mở đầu** | `1` | `238/2025/NĐ-CP`, Hà Nội, **ngày 03 tháng 9 năm 2025**. | `PROOFREAD_100PCT_VISUAL_SCAN` |
| **Điều 15** (K1–K14) | `14–15` | **K2**: Đối tượng theo Pháp lệnh Ưu đãi người có công với cách mạng. **K3**: SV khuyết tật. **K4**: 16–22 tuổi học GDĐH **văn bằng thứ nhất** hưởng trợ cấp XH hàng tháng theo **khoản 1 và khoản 2 Điều 5 NĐ 20/2021/NĐ-CP**. **K5**: Hệ cử tuyển. **K7**: SV DTTS có cha/mẹ/cả cha mẹ/ông, bà (nếu ở với ông, bà) thuộc hộ nghèo/cận nghèo. **K8**: Mác-Lênin & Tư tưởng Hồ Chí Minh. **K10**: SV DTTS rất ít người ở vùng KTXH khó khăn hoặc đặc biệt khó khăn. **K11**: Chương trình, đề án của CP/TTg. | `PROOFREAD_100PCT_VISUAL_SCAN` |
| **Điều 16** (K1–K3) | `15` | **K1 (giảm 70%)**: (a) nghệ thuật truyền thống/đặc thù; (b) nhã nhạc, chèo, tuồng... / nghề nặng nhọc độc hại GDNN; (c) SV DTTS (ngoài DTTS rất ít người) có bản thân và cha/mẹ thường trú tại thôn/bản ĐBKK, xã KV III, xã ĐBKK bãi ngang/ven biển/hải đảo. **K2 (giảm 50%)**: con có cha/mẹ bị TNLĐ hoặc BNN hưởng trợ cấp thường xuyên. **K3**: Hỗ trợ học phí (mầm non/phổ thông/GDTX tư thục; sau ĐH y tế đặc thù tư thục). | `PROOFREAD_100PCT_VISUAL_SCAN` |
| **Điều 17** (K1–K4) | `16` | **Xác nhận 100%:** HTCPHT tại Điều 17 **CHỈ** áp dụng cho trẻ em mầm non, học sinh phổ thông, học viên GDTX theo chương trình GDPT — **KHÔNG** áp dụng cho sinh viên đại học. *(HTCPHT cho SV đại học DTTS hộ nghèo/cận nghèo tiếp tục thực hiện theo `QĐ 66/2013/QĐ-TTg`.)* | `PROOFREAD_100PCT_VISUAL_SCAN` |
| **Điều 18 K3** | `17` | GDNN & GDĐH công lập: trong vòng **45 ngày làm việc** kể từ ngày nhập học; đơn theo **Phụ lục III**; 3 hình thức nộp (trực tiếp / bưu điện / cổng dịch vụ công quốc gia); nộp muộn được xem xét hưởng kể từ thời điểm nộp hồ sơ; 10 ngày làm việc sau hạn nộp Thủ trưởng phê duyệt. *(Lưu ý nguyên văn bản ký số ghi `khoản 3, khoản 4 Điều 15` cho quyết định trợ cấp XH/giấy xác nhận mồ côi.)* | `PROOFREAD_100PCT_VISUAL_SCAN` |
| **Điều 18 K7** | `19` | Làm **01 bộ hồ sơ nộp lần đầu** cho cả thời gian học tập. Riêng hộ nghèo/hộ cận nghèo nộp bổ sung giấy xác nhận vào **mỗi đầu học kỳ**. | `PROOFREAD_100PCT_VISUAL_SCAN` |
| **Điều 19 K4–K11** | `21–22` | **K6**: Học nhiều trường/khoa/ngành cùng lúc chỉ hưởng 1 chế độ. **K8**: Không áp dụng khi bị kỷ luật ngừng học/buộc thôi học, bảo lưu, học lưu ban, học lại, học bổ sung (trừ ngoại lệ không quá 1 lần do ốm đau, tai nạn, bất khả kháng). **K9**: Tối đa **10 tháng/năm học** cho GDNN/GDĐH, chi trả **2 lần/năm** vào đầu các học kỳ *(nguyên văn bản ký số lặp cụm `, hỗ trợ học phí` ở đầu K9, giữ nguyên văn)*. **K10**: HTCPHT Đ17 mức 150.000đ/tháng, tối đa 9 tháng/năm học. **K11 (tr. 22)**: Truy lĩnh hoặc giảm trừ nếu chưa nhận đúng hạn. | `PROOFREAD_100PCT_VISUAL_SCAN` |
| **Điều 28** (K1–K4) | `28` | **K3**: Không phải nộp lại giấy tờ nếu cơ quan khai thác được dữ liệu điện tử đầy đủ trong CSDL quốc gia về dân cư và các CSDL chuyên ngành. **K4**: Chuyển tiếp miễn học phí đến khi tốt nghiệp cho SV các chuyên ngành Lao, Phong, Tâm thần, Giám định pháp Y, Pháp y tâm thần, Giải phẫu bệnh công lập theo chỉ tiêu đặt hàng (K14 Đ15 NĐ 81/2021). | `PROOFREAD_100PCT_VISUAL_SCAN` |
| **Điều 29** (K1–K2) | `28–29` | **K1**: Có hiệu lực **kể từ ngày ký ban hành (`03/09/2025`)** và thay thế `81/2021/NĐ-CP` (27/08/2021) và `97/2023/NĐ-CP` (31/12/2023). Ký thay Thủ tướng: **Phó Thủ tướng Lê Thành Long**. | `PROOFREAD_100PCT_VISUAL_SCAN` |

### 1.4. Danh sách 12 phân đoạn (`doan_tai_lieu` nháp) đã hiệu đính của `238/2025/NĐ-CP`

Lưu tại `nd238_proofread_key_chunks.json` và `nd238_proofread_key_chunks.txt` *(toàn bộ 35 trang OCR thô còn lại — `Điều 1–14`, `Điều 18 K4–K6`, `Điều 19 K1–K3`, `Điều 20–27`, `Phụ lục I–VI` — lưu ở `nd238_all_35p_raw_ocr.txt` với trạng thái `RAW_OCR_UNPROOFREAD`, chưa nạp BM25 nếu chưa hiệu đính)*:

| Mã nháp | Trang | Điều / Khoản | Trạng thái hiệu đính | Nạp BM25 |
|---|---:|---|---|:---:|
| `ND238-C00` | `1` | Tiêu đề & Căn cứ ban hành (`03/09/2025`) | `PROOFREAD_100PCT_VISUAL_SCAN` | `True` |
| `ND238-C15A` | `14` | Điều 15 (Khoản 1–11) | `PROOFREAD_100PCT_VISUAL_SCAN` | `True` |
| `ND238-C15B` | `15` | Điều 15 (Khoản 12–14) | `PROOFREAD_100PCT_VISUAL_SCAN` | `True` |
| `ND238-C16` | `15` | Điều 16 (Toàn điều — giảm 70%/50% & hỗ trợ HP) | `PROOFREAD_100PCT_VISUAL_SCAN` | `True` |
| `ND238-C17` | `16` | Điều 17 (Toàn điều — HTCPHT mầm non/PT/GDTX) | `PROOFREAD_100PCT_VISUAL_SCAN` | `True` |
| `ND238-C18A` | `16–17` | Điều 18 (Khoản 1–2) | `PROOFREAD_100PCT_VISUAL_SCAN` | `True` |
| `ND238-C18B` | `17` | Điều 18 (Khoản 3 — GDNN & GDĐH công lập) | `PROOFREAD_100PCT_VISUAL_SCAN` | `True` |
| `ND238-C18C` | `19` | Điều 18 (Khoản 7 — Tần suất nộp hồ sơ) | `PROOFREAD_100PCT_VISUAL_SCAN` | `True` |
| `ND238-C19A` | `21` | Điều 19 (Khoản 4–10 — Cơ chế & Giới hạn hưởng) | `PROOFREAD_100PCT_VISUAL_SCAN` | `True` |
| `ND238-C19B` | `22` | Điều 19 (Khoản 11 — Truy lĩnh) | `PROOFREAD_100PCT_VISUAL_SCAN` | `True` |
| `ND238-C28` | `28` | Điều 28 (Toàn điều — CSDL dân cư & chuyển tiếp y tế) | `PROOFREAD_100PCT_VISUAL_SCAN` | `True` |
| `ND238-C29` | `28–29` | Điều 29 (Toàn điều — Hiệu lực thi hành & chữ ký) | `PROOFREAD_100PCT_VISUAL_SCAN` | `True` |

---

## 2. PHẦN 2 — TÁCH SẠCH PHÂN ĐOẠN DỰ KIẾN CHO `QD_2754_2024_UTT_Mien_giam_hoc_phi.pdf`

### 2.1. Kết quả tách loại vỏ `2677/QĐ-ĐHCNGTVT`
- Trích xuất 9/9 trang từ bản sao qua `pypdf` (khớp `XuLyTepTaiLieu`), chuẩn hóa Unicode NFC (sửa lỗi `ı` không chấm, dấu tổ hợp tách khoảng trắng và khoảng trắng tách giữa từ như `côn g`, `ng hèo`, `202 1`, `8 1/2021`, `35/2014/TTLT -\nBGDĐT-BTC` → `35/2014/TTLT-BGDĐT-BTC`).
- Đã tách sạch **3 khối tờ vỏ `2677/QĐ-ĐHCNGTVT` giống hệt nhau** (mỗi khối `1,478` ký tự, tổng **`4,434` ký tự**) tại **trang 1, trang 6 và trang 7**, lưu riêng vào `qd2754_stripped_2677_audit.txt` để kiểm toán.
- Kiểm tra tự động: **`0/14` chunk** còn chứa chuỗi `"2677"` hoặc `"Quy chế công tác sinh viên"` trong `noi_dung`.

### 2.2. Xử lý lỗi in gốc trong `2754` (không làm sai lệch văn bản pháp lý)
Giữ nguyên văn gốc của văn bản và chèn ghi chú trung lập `[Ghi chú hiệu đính bản gốc: ...]` ngay trong chunk + metadata `ghi_chu_loi_in_goc`:
1. **Lỗi in gốc #1 (Trang 4, trước Điều 9):** Bản gốc in nhầm `"CHƯƠNG IV"` thay vì `"CHƯƠNG VI: TỔ CHỨC THỰC HIỆN"`.
2. **Lỗi in gốc #2 (Trang 4, Điều 8 Khoản 1):** Bản gốc dẫn chiếu lệch 1 bậc số khoản Điều 3 **và đảo ngược Điều 6 ↔ Điều 7**:
   - Mục giấy xác nhận khuyết tật in `"Khoản 2 Điều 3 và Điều 6"` *(thực tế: khuyết tật ở Khoản 3 Điều 3; SV khuyết tật hộ nghèo/cận nghèo ở Điều 7)*.
   - Mục giấy chứng nhận hộ nghèo/cận nghèo in `"Khoản 3 Điều 3 và Điều 7"` *(thực tế: DTTS hộ nghèo/cận nghèo ở Khoản 4 Điều 3; HTCPHT ở Điều 6)*.
   - Mục sổ hộ khẩu/tạm trú in `"khoản 4 Điều 3 và Điều 4"` *(thực tế: DTTS rất ít người ở Khoản 5 Điều 3)*.
3. **Lỗi in gốc #3 (Trang 8–9, Mẫu 02 & Mẫu 03):** Tiêu đề là *Đơn đề nghị hỗ trợ chi phí học tập*, nhưng thân mẫu in nhầm cụm *"được miễn, giảm học phí"* và dẫn `NĐ 81/2021/NĐ-CP`.
4. **Ghi chú số hiệu trang 1 (`42/2013`):** Cả `pypdf` lẫn `fitz` đều xác nhận bản PDF gốc trang 1 in nguyên văn `42/2013/TTLT-BGDĐT-BTC` *(lược `BLĐTBXH` so với số hiệu thực tế `42/2013/TTLT-BGDĐT-BLĐTBXH-BTC`)*. Đã giữ nguyên văn trong chunk và câu trả lời `cc86bb2f` để khớp tài liệu gốc, đồng thời ghi chú trong `ghi_chu_loi_in_goc` của Chunk 1.

### 2.3. Danh sách 14 phân đoạn sạch dự kiến (`qd2754_clean_chunks.json`)

| TT | Trang PDF | Điều / Khoản | Loại | Nạp BM25 | Ghi chú |
|---:|---:|---|---|:---:|---|
| `1` | `1` | Quyết định ban hành (Điều 1–3) | `QUYET_DINH` | `True` | Đã tách sạch vỏ `2677` (`1,478` ký tự) |
| `2` | `2` | Chương I — Điều 1–2 | `QUY_DINH` | `True` | Phạm vi & đối tượng áp dụng |
| `3` | `2–3` | Chương II — Điều 3 | `QUY_DINH` | `True` | Ghép liền trang 2–3 (đủ 5 khoản miễn HP) |
| `4` | `3` | Chương II — Điều 4 | `QUY_DINH` | `True` | Giảm 70% học phí |
| `5` | `3` | Chương II — Điều 5 | `QUY_DINH` | `True` | Giảm 50% học phí |
| `6` | `3` | Chương III — Điều 6 | `QUY_DINH` | `True` | HTCPHT (DTTS hộ nghèo/cận nghèo) |
| `7` | `3` | Chương IV — Điều 7 | `QUY_DINH` | `True` | Học bổng & phương tiện học tập SV khuyết tật |
| `8` | `4` | Chương V — Điều 8 | `QUY_DINH` | `True` | Gắn ghi chú lỗi in gốc #2 (K1) |
| `9` | `4–5` | Chương VI [in nhầm IV] — Điều 9 | `QUY_DINH` | `True` | Gắn ghi chú lỗi in gốc #1; ghép liền trang 4–5 |
| `10` | `5` | Chương VI [in nhầm IV] — Điều 10 | `QUY_DINH` | `True` | Trách nhiệm thi hành |
| `11` | `6` | Chương VI [in nhầm IV] — Điều 11 | `QUY_DINH` | `True` | Đã tách sạch vỏ `2677` (`1,478` ký tự) |
| `12` | `7` | Biểu mẫu — Mẫu 01 | `BIEU_MAU` | `False` | Đã tách sạch vỏ `2677`; dẫn NĐ 81/2021 cũ |
| `13` | `8` | Biểu mẫu — Mẫu 02 | `BIEU_MAU` | `False` | Gắn ghi chú lỗi in gốc #3 |
| `14` | `9` | Biểu mẫu — Mẫu 03 | `BIEU_MAU` | `False` | Gắn ghi chú lỗi in gốc #3 |

---

## 3. PHẦN 3 — KIỂM THỬ GROUNDING NHÁP (`bo_kiem_chung_phat_bieu.py`) CHO 4 UUID NHÓM A

Chạy 100% in-memory (không ghi DB) bằng `phan_tich_va_kiem_chung_phat_bieu` (`backend/ung_dung/tao_cau_tra_loi/bo_kiem_chung_phat_bieu.py`) **và** gọi trực tiếp hàm đầy đủ `BoDanhGiaCanCu.kiem_tra_ung_vien_qa` (`backend/ung_dung/tao_cau_tra_loi/bo_danh_gia_can_cu.py`, gồm kiểm tra chủ đề/đối tượng, khớp ý định, độ phủ `content_words`/bigram, số liệu/liên hệ và `phan_tich_va_kiem_chung_phat_bieu`, với cờ `co_tep_goc_xac_minh=True` / `ly_do_xac_minh_tep_goc='XAC_MINH_TEP_GOC_DB_THANH_CONG'` giả lập chế độ `DB_ONLY`). Các đoạn nguồn được nối bằng `"\n\n"` khớp đúng cơ chế runtime tại `dieu_tuyen.py:1105`. Kết quả `BoDanhGiaCanCu.kiem_tra_ung_vien_qa` đạt **`16/16 PASS`** (4 UUID × 2 `so_hieu` chính `2754/QĐ-ĐHCNGTVT` / `238/2025/NĐ-CP` × 2 chế độ `QA_EXACT` / `QA_FUZZY`) trên câu hỏi gốc và toàn bộ câu diễn đạt lại không chứa năm `2026`.

### 3.1. So sánh kết quả Pass 1 (Bản nháp D5d-1) vs. Pass 2 (Bản hiệu đính cuối)

| STT | UUID | Pass 1 (`D5d-1` gốc) | Nguyên nhân rớt chính ở Pass 1 | Pass 2 (Bản cuối) | `bad_claims` | `bdg_miss_nums` |
|---|---|---|---|---:|---:|---|
| `STT56/DB4` | `0075b5f1` | **FAIL** (4 lỗi) | `100%` không có trong nguyên văn Điều 3/15; 3 câu quá dài có `>=5` token diễn giải ngoài nguồn (gồm cụm `"học kỳ hè/dự thính"`). | **PASS** | `0` | `[]` |
| `STT11/DB19` | `1d0f9096` | **FAIL** (6 lỗi) | `100%`, và việc nhắc lại con số bịa cũ `70%`, `21%`, `81%` bị regex `%` đánh rớt; 2 câu quá dài. | **PASS** | `0` | `[]` |
| `STT30/DB46` | `3a260751` | **FAIL** (1 lỗi) | `01 lan` bị `CONTRADICTED` (văn bản gốc ghi `"01 bộ hồ sơ nộp lần đầu"`, không phải `"01 lần"`). | **PASS** | `0` | `[]` |
| `STT89/DB121` | `cc86bb2f` | **FAIL** (5 lỗi) | `100%`, `50%`, `70%`; câu `THIEU_CAN_CU` thiếu đúng cụm `"chưa có đủ căn cứ"` để được miễn kiểm tra độ phủ tại dòng 283. | **PASS** | `0` | `[]` |

### 3.2. Cấu hình liên kết `hoi_dap_nguon` dự kiến & Cảnh báo cho pha đóng gói SQL
- **`0075b5f1`:** `QĐ 2754` (`#1, #2, #3`) + `NĐ 238/2025` (`C00, C15A, C19A, C29`).
- **`1d0f9096`:** `QĐ 2754` (`#1, #2, #3, #9`) + `NĐ 238/2025` (`C00, C15A, C19A, C29`).
- **`3a260751`:** `QĐ 2754` (`#1, #8, #9`) + `NĐ 238/2025` (`C00, C18B, C18C, C28, C29`).
- **`cc86bb2f`:** `QĐ 2754` (`#1, #2, #3, #6, #7`) + `NĐ 238/2025` (`C00, C15A, C17, C29`) — **tuyệt đối không gắn `4030/QĐ-ĐHCNGTVT`**.
- **Cảnh báo kỹ thuật quan trọng cho pha SQL/G7–G11:**
  1. Bắt buộc gắn kèm **`ND238-C00`** (tr. 1) trong `hoi_dap_nguon` vì `Điều 29 K1` chỉ ghi *"kể từ ngày ký ban hành"*, còn chuỗi `"ngày 03 tháng 9 năm 2025"` nằm ở `ND238-C00` (nếu thiếu `C00`, `bo_danh_gia_can_cu.py` sẽ đánh rớt `03 tháng` và `9 năm`).
  2. Không viết ký tự `100%` (hoặc lặp lại `21%`, `81%`, `50%`, `70%` để bác bỏ) trong `cau_tra_loi` vì cả `bo_kiem_chung_phat_bieu.py` và `bo_danh_gia_can_cu.py` kiểm tra mọi số `%` bằng khớp chuỗi dương tính. Nếu pha G7–G11 muốn hỗ trợ chữ `"miễn 100% học phí"`, có thể bổ sung luật tương đương trong validator (nhưng trong pha này giữ nguyên văn bản `miễn học phí` / `miễn toàn bộ mức học phí phải đóng` là chuẩn xác nhất và **0 sửa code**).
  3. Toàn văn 4 câu trả lời cuối cùng được lưu nguyên vẹn dạng JSON có SHA-256 tại `pha2c_d5d3_ocr_work\dry_run_4uuid_results.json` (trường `answer_final`).

---

## 4. PHẦN 4 — BẢNG SHA-256 TỆP ĐẦU RA & HẠNG MỤC CÒN LẠI

### 4.1. Danh mục tệp trong `D:\UTT  CHATBOX\du_lieu_cach_ly\pha2c_d5d3_ocr_work\`

| Tên tệp | Kích thước (bytes) | SHA-256 |
|---|---:|---|
| `nd238_proofread_key_chunks.json` | `28,900` | `47f6ab76f39351eb359cd9ddeb73c16f4423ba9be619636f9d89e28f204dde7d` |
| `nd238_proofread_key_chunks.txt` | `25,127` | `5bfc962a4554545ea66787700e3859b37b21f619c487a1e8454ae87bd1d25bad` |
| `nd238_all_35p_raw_ocr.txt` | `107,243` | `27eb55664918874faa9878093d66b0ddffe679d39e2fa1d54742c4b09952c5e5` |
| `nd238_ocr_metrics.json` | `6,780` | `589d7745a2c76b6280fc8e3668ce784da12d90afc691b4ebcec156d595f5a268` |
| `qd2754_clean_chunks.json` | `27,468` | `4bf0266fbc7bbf2a9ca934ed888c122dfdc76799c611de6d94dc7988f9df2a7a` |
| `qd2754_full_clean_text.txt` | `19,642` | `d8b59f01ac6b9d9d3815747fdd2b775ddb808fa8e6fc6f3f16b3ef530a59cd35` |
| `qd2754_stripped_2677_audit.txt` | `6,028` | `22067aedf3f5a07870a033c4f1576f40e6006771fed6d94c210f23892280aad8` |
| `qd2754_extract_metrics.json` | `695` | `a02fd937d6f065e62170a4b31454933583436d643021c0caa89fb8cb62f0c327` |
| `dry_run_4uuid_results.json` | `13,468` | `c1f34ce3b850a0cfc10e40bc5565dd0c4a00a0699f44e5bace7cd66f996f71ed` |
| `run_ocr_and_extract.py` | `5,366` | `dde57d7ca1da7cfd97cedbf22b2c38218fdb7b0797f7788bd4cb07fdd93270aa` |
| `build_qd2754_clean.py` | `15,015` | `ff1f302ac7841f5de8291bb7b635cef0c1817404d973565b41ca0b441386e4db` |
| `build_nd238_proofread.py` | `30,530` | `348cb37ed938ab23c257cb348f5fd2a56bce30387f73ce93d32420d3c8b2f604` |
| `dry_run_grounding.py` | `14,190` | `2d45a8e622eb5d85562a37c169c89ace8cc7f374c79acba29a625be634118608` |
| `dry_run_final.py` | `17,522` | `c4c5a521d7f0ff6e005b67ccc061b0f52f95d35a385a6a43f100c662977f4f18` |

*(Ngoài ra còn các thư mục con: `source_copies/`, `nd238_rendered_png/` [35 PNG 300 DPI], `nd238_ocr_pages/` [35 TXT], `qd2754_raw_pages/` [18 TXT `pypdf`+`fitz`], `qd2754_clean_pages/` [9 TXT].)*

### 4.2. Giới hạn & Rủi ro còn lại (cần xử lý ở pha tiếp theo)
- **Các điều khoản ngoài phạm vi 4 UUID Nhóm A của `NĐ 238/2025`** (`Điều 1–14`, `Điều 18 K4–K6`, `Điều 19 K1–K3`, `Điều 20–27`, `Phụ lục I–VI` — bao gồm bảng trần học phí): mới ở mức `RAW_OCR_UNPROOFREAD`, chưa hiệu đính thủ công từng ô bảng; không nên nạp BM25 trước khi hiệu đính.
- **`xac_minh_tep_goc.py` `DB_ONLY` đầu cuối với DB thật** chưa thể chạy trên `2754`/`238` vì theo lệnh pha này chưa chép PDF vào `du_lieu/` và chưa nạp `tep_tai_lieu` (còn toàn bộ logic `BoDanhGiaCanCu.kiem_tra_ung_vien_qa` đã được kiểm thử thật in-memory đạt `16/16 PASS`).
- **Đã xác minh `dieu_tuyen.py:1181` & ràng buộc `hoi_dap_nguon`:**
  - `dieu_tuyen.py:1181` nằm trong `_xay_dung_cac_trich_dan_qa` (chỉ tạo danh sách trích dẫn DTO, **không** chạy kiểm định `kiem_tra_ung_vien_qa`), nên không gây rớt `03 tháng` / `9 năm`. Tuy nhiên tham số `gioi_han=4` giới hạn hiển thị **4 đoạn nguồn đầu tiên**, do đó ở pha SQL `D5d-3B` cần sắp thứ tự ưu tiên chèn `hoi_dap_nguon` sao cho các đoạn trọng tâm của cả `2754` và `238` nằm trong top 4.
  - Bảng `hoi_dap_nguon` trên Staging `5435` chỉ có khóa chính `ma_lien_ket` và 4 khóa ngoại (không có ràng buộc `UNIQUE` chặn 1 UUID liên kết 7–9 `doan_id` xuyên suốt `2754` + `238`).
- **Lỗi runtime phát hiện sẵn cho pha `G7–G11` (`bo_danh_gia_can_cu.py:1104-1107`):** Khi người dùng hỏi câu chứa từ khóa `"học phí"` kèm năm `2026` (ví dụ: `"sinh viên miễn học phí năm 2026 gồm những ai"` hoặc `"hạn nộp hồ sơ miễn giảm học phí năm 2026"`), nhánh kiểm tra năm học phí trả về từ chối *"Kho dữ liệu chưa có thông báo mức thu học phí áp dụng cho năm 2026"* do chuỗi `"2026"` không có trong `ans_text + src_text` (dù `NĐ 238/2025` là chính sách miễn, giảm có hiệu lực liên tục từ `03/09/2025`, không phải thông báo mức thu học phí theo năm). Pha `D5d-3A` giữ nguyên code theo lệnh cấm; cần vá trong `G7–G11`.
