# PHA 2C-D5d-1 — HỒ SƠ XÁC MINH NGUỒN 2754/238 & ĐỀ XUẤT XỬ LÝ 7 Q&A NGUỒN `512` (CHƯA GHI STAGING)

- **Giai đoạn:** `PHA 2C-D5d-1` (Chuẩn bị hồ sơ nguồn & Bản nháp xử lý — 100% READ-ONLY)
- **Trạng thái tổng thể:** `DRAFT_FOR_OWNER_APPROVAL` *(CHƯA ghi DDL/DML lên PostgreSQL Staging `5435`, CHƯA chép PDF vào `du_lieu/`, CHƯA sửa mã nguồn/test)*
- **Mục tiêu:** Kiểm kê & xác minh căn cứ tệp gốc trong thư mục cách ly `D:\UTT  CHATBOX\du_lieu_cach_ly\pha2c_d5b1a\`, soạn phương án xử lý 7 UUID còn gắn `512/QD-DHCNGTVT-CTHSSV` (3 Nhóm B2 + 4 Nhóm A), đánh giá đầy đủ tác động lên baseline/test/runtime và trình các quyết định bắt buộc để Chủ dự án phê duyệt trước khi đóng gói SQL Apply/Undo thử nghiệm trên cụm PostgreSQL cô lập `5438`.

---

## 0. XÁC MINH TIỀN ĐIỀU KIỆN & BẤT BIẾN STAGING `5435` (READ-ONLY)

Truy vấn thực hiện 100% READ-ONLY qua tài khoản ít quyền **`utt_app_runtime`** trong giao dịch **`SET TRANSACTION READ ONLY`** trên PostgreSQL Staging `127.0.0.1:5435` (`utt_ai_assistant_staging`):

| Hạng mục kiểm tra | Giá trị đo thực tế | Trạng thái |
|---|---|---|
| `SELECT system_identifier FROM pg_control_system();` | `7714358299993459420` | **PASS** |
| `public.kho_hoi_dap` (`Tổng / CON_HIEU_LUC / CHO_RA_SOAT`) | `150` (`128` / `22`) | **PASS** |
| `public.tai_lieu` / `public.tep_tai_lieu` / `public.hoi_dap_nguon` | `30` / `2` (`1710`, `4030`) / `183` | **PASS** |
| `512/QD-DHCNGTVT-CTHSSV` (`ma_tai_lieu = f4346f0f-fa42-4e6b-bdfd-f65ba0ab36fe`) | Phiên bản `e360145d-95e3-441d-9f9a-d4494f8492cf` (`2024.1`, `DA_XAC_MINH_HIEU_LUC`), `2` đoạn (`doan_tai_lieu`), `0` tệp (`tep_tai_lieu`), còn **`7` liên kết** (`4` Nhóm A + `3` Nhóm B2) | **PASS** |
| `STT 52` (`e26da540-1606-4030-bde2-1269a3b7f8dc`) | `('CHO_RA_SOAT', 2)` | **PASS** |
| `STT 91` (`07185dd2-2d22-4869-91a7-ac3b06b21355`) | `('CHO_RA_SOAT', 0)` | **PASS** |
| Bảng hội thoại (`phien_hoi_thoai / tin_nhan / trich_dan_tin_nhan`) | `10984` / `22470` / `6111` | **PASS** |
| Bộ pytest hiện hành (`pytest kiem_thu --collect-only -q`) | `84 tests collected` trên 8 file kiểm thử (bỏ qua `test_quick.py`, `test_tim_kiem_4_cau.py`, `test_10_ca_that_bai.py` theo `conftest.py:17-21`) | **PASS** |

---

## PHẦN 1 — KIỂM KÊ & XÁC MINH TỆP GỐC TRONG THƯ MỤC CÁCH LY

Thư mục cách ly: `D:\UTT  CHATBOX\du_lieu_cach_ly\pha2c_d5b1a\`

### 1.1. Bảng Kiểm Định Byte, Số Trang, SHA-256 & Khả Năng Trích Xuất Text

Kiểm tra trực tiếp bằng `XuLyTepTaiLieu.tinh_ma_bam_sha256` và `XuLyTepTaiLieu.trich_xuat_pdf` (`pypdf`) tại `backend/ung_dung/xu_ly_tai_lieu/trich_xuat.py:17-52`:

| Tên tệp trong thư mục cách ly | Định dạng | Kích thước (bytes) | Số trang | SHA-256 | Trích xuất text (`XuLyTepTaiLieu` / `pypdf`) | Tình trạng text layer / OCR |
|---|---|---:|---:|---|---|---|
| `QD_2754_2024_UTT_Mien_giam_hoc_phi.pdf` | `.pdf` | `1,788,500` | `9` | `52f61b17eb1702efc471479dfa58706bf611661389d716bf528268af7bbb44de` | **`9/9` trang có text**, `0` trang `canh_bao_scan=True`, tổng **`19,867` ký tự** | **Có text layer đầy đủ** *(không cần OCR; nhưng có lồng tờ QĐ `2677/QĐ-ĐHCNGTVT` ở trang 1, 6, 7 và lỗi đánh số nội bộ)* |
| `ND_238_2025_ND_CP.signed.pdf` | `.pdf` | `1,625,263` | `35` | `b9bb871fa524482a1f61d48ba953c0ae5f776326df34292298cf7ce0d2bf5c46` | **`0/35` trang có text**, `35/35` trang `canh_bao_scan=True`, tổng **`0` ký tự** | **Bản scan ký số — KHÔNG có text layer (bắt buộc OCR từ bản sao làm việc & kiểm chứng từng trang trước khi nạp `doan_tai_lieu`)** |
| `chinhphu_81_2021__81.signed.pdf` | `.pdf` | `2,662,654` | `48` | `29aa3fe123b84bb074abc6d8c3512d9534fef620b22fbbe6680a2eca3d5d6f31` | **`0/48` trang có text**, `48/48` trang `canh_bao_scan=True`, tổng **`0` ký tự** | **Bản scan ký số — KHÔNG có text layer + ĐÃ HẾT HIỆU LỰC từ `03/09/2025` (Điều 29 K1 NĐ `238/2025`)** |
| `chinhphu_97_2023__97-cp.signed.pdf` | `.pdf` | `376,724` | `7` | `38baf8cdf2bc665712ee16710c94ef575c6bfda3d531027be18befe815537eae` | **`0/7` trang có text**, `7/7` trang `canh_bao_scan=True`, tổng **`0` ký tự** | **Bản scan ký số — KHÔNG có text layer + ĐÃ HẾT HIỆU LỰC từ `03/09/2025` (Điều 29 K1 NĐ `238/2025`)** |

**Chi tiết cấu trúc & khiếm khuyết nội bộ của `QD_2754_2024_UTT_Mien_giam_hoc_phi.pdf` (đối chiếu `_extracted/QD_2754_2024_UTT_Mien_giam_hoc_phi.txt`):**
- **Trang 1 (`4,130` ký tự):** Chứa cả QĐ `2754/QĐ-ĐHCNGTVT` (16/04/2024, dấu đỏ) **và** bản sao tờ Quyết định `2677/QĐ-ĐHCNGTVT` (16/04/2024, Quy chế CTSV — chỉ có tờ Quyết định, không có Quy chế đính kèm).
- **Trang 2–5 (`1,982` / `2,385` / `2,061` / `2,092` ký tự):** Nội dung Quy định hướng dẫn thực hiện chính sách MGHP & HTCPHT gồm `CHƯƠNG I` (Điều 1–2), `CHƯƠNG II` (Điều 3–5), `CHƯƠNG III` (Điều 6), `CHƯƠNG IV` (Điều 7), `CHƯƠNG V` (Điều 8), và chương cuối cùng **bị đánh nhầm số trong bản gốc thành `CHƯƠNG IV`** *(thay vì Chương VI: Tổ chức thực hiện, Điều 9–10)*.
- **Trang 6 (`1,960` ký tự):** Điều 11 (Hiệu lực thi hành) + ký tên `TS. Nguyễn Văn Lâm` (dấu đỏ) + **lồng lại tờ QĐ `2677`**.
- **Trang 7 (`2,719` ký tự):** Mẫu 01 (Đơn đề nghị MGHP dẫn NĐ `81/2021`, xác nhận của Khoa/Viện quản lý) + **lồng lại tờ QĐ `2677`**.
- **Trang 8–9 (`1,306` / `1,232` ký tự):** Mẫu 02 & Mẫu 03 (Đơn đề nghị HTCPHT dẫn NĐ `81/2021`, nhưng phần thân mẫu in nhầm cụm *"được miễn, giảm học phí"*).
- **Lỗi dẫn chiếu nội bộ tại Điều 8 Khoản 1 (Trang 4):** Dòng giấy tờ khuyết tật in nhầm *"Khoản 2 Điều 3"* (thay vì Khoản 3), dòng DTTS hộ nghèo/cận nghèo in nhầm *"Khoản 3 Điều 3"* (thay vì Khoản 4), và dòng sổ hộ khẩu/tạm trú in *"khoản 4 Điều 3"* (thay vì Khoản 5). Khi nạp chunk và soạn Q&A không được chép máy móc số khoản dẫn chiếu bị lệch này.

**Các tệp Thông báo UTT không phải PDF gốc đã thu thập để đối chiếu (thuộc `utt.edu.vn`):**

| Mã bài / Kỳ áp dụng | Tệp trong thư mục cách ly | Định dạng | Kích thước (bytes) | SHA-256 |
|---|---|---|---:|---|
| `a17323` — Kỳ I `2026–2027` (`07/09–21/09/2026`) | `utt_2026_2027_hk1__d2ba7-Th--g-b--o-MGHP-2026-2027-ky-1.docx` | `.docx` | `35,546` | `4dcc7556ef3e1ff5aa0938bdc8408a6150f4f76250b0b3d51e74405883df1c91` |
| `a17323` — Trang công bố HTML | `utt_2026_2027_hk1.html` | `.html` | `27,210` | `e26f0d7bf5029586bbf60abd2574df3fdd72f70da02d5606f2747237087a567b` |
| `a16917` — Kỳ II `2025–2026` (`02/03–09/03/2026`) | `redir_25_26_hk2__5b50e-Thong-bao-Mien-giam-hoc-phi-2025-2026-ky-2.docx` | `.docx` | `35,459` | `bca4dce071c3ec3ef0eb737bca8cb2ff060e9bb2fa78bc4cbca61241bac11857` |
| `a16917` — Trang công bố HTML | `redir_25_26_hk2.html` | `.html` | `87,330` | `5bb38249b1ef1e33783c51cd85082d99733856dde45a4b2a5608e7ef73950040` |
| `a17024` — Kỳ I `2025–2026` (`09/09–22/09/2025`) | `redir_khac_25_26__69d4f-Thong-bao-MGHP-2025-2026.docx` | `.docx` | `35,590` | `f018bd1c1bd28c3d99e1689348062c278ef206748e6406395cd7d766b9b80c75` |
| `a17024` — Trang công bố HTML | `redir_khac_25_26.html` | `.html` | `96,374` | `8bbdc1783db835f2c26dd6123f51d85585f299b0d79dc2d436d094654db8df62` |
| `a16498` — Kỳ I `2025–2026` (`09/09–18/09/2025`) | `redir_25_26_hk1.html` | `.html` | `44,900` | `93fb8de2964ee2c3d32a4366334a120552589977600342129f6a7ea07736250a` |

*(Ghi chú đầy đủ kho cách ly: Ngoài bảng trên, thư mục `pha2c_d5b1a` còn lưu `QD_4030_2024_UTT_Hoc_bong_KKHT.pdf` đã nạp ở D5b-2, `Quy_che_TDKT_UTT.pdf` [3034], `redir_hb_kd_1__54114-TB...doc` [a17324], `utt_hb_index.pdf` và các trang HTML đối chiếu từ `chinhphu.vn` / `utt.edu.vn`.)*

### 1.2. Phân Loại Chuẩn PDF Gốc `SOURCE_READY` vs. Bị Chặn cho Pha D5d/D6

Đối chiếu **Mục 15.1 Runbook** *(chỉ PDF gốc chính thức mới được coi là nguồn đăng ký hợp lệ; không dùng `.docx`, `.html` hay bản chuyển đổi định dạng giả lập PDF gốc)* và bộ xác minh `tep_tai_lieu` ([`xac_minh_tep_goc.py`](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/xac_minh_tep_goc.py) + [`trich_xuat.py`](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/xu_ly_tai_lieu/trich_xuat.py)):

| Văn bản | Phân loại sẵn sàng đăng ký `tep_tai_lieu` | Lý do kỹ thuật & pháp lý chi tiết | Điều kiện mở khóa ở Pha D5d/D6 |
|---|---|---|---|
| **`QD_2754_2024_UTT_Mien_giam_hoc_phi.pdf`** (`2754/QĐ-ĐHCNGTVT`) | **`SOURCE_READY` (cấp tệp PDF)** / **`PARTIAL` (cấp hiệu lực chuyển tiếp)** | PDF chính thức từ `utt.edu.vn`, có dấu đỏ trang 1 & 6, text layer sạch (`19,867` ký tự / `9` trang, `0` scan). **Tuy nhiên:** (1) Lồng 3 trang vỏ QĐ `2677` (tr. 1, 6, 7); (2) Căn cứ NĐ `81/2021` (đã bị NĐ `238/2025` thay thế từ `03/09/2025`), nên Điều 3 K2 mới ghi K1 Đ5 NĐ `20/2021` và Điều 8 K2 ghi hạn tháng 10/tháng 3 tại VP Một cửa (khác năm `2025–2027` và từng xung đột với `2678/QĐ-ĐHCNGTVT`). | Có thể đăng ký `tep_tai_lieu` cho phạm vi `2024–2025` + phần HTCPHT/SVKT dẫn `66/2013` & `42/2013`, **NHƯNG bắt buộc** phải đi kèm bản tách sạch trang `2677` trong `doan_tai_lieu` (không để chunk tr.1/6/7 phát nhầm nội dung CTSV `2677`) và chạy cùng gói `238/2025` hoặc gắn Guard chuyển tiếp để không phát thông tin `2024` cho năm `2025–2027`. |
| **`ND_238_2025_ND_CP.signed.pdf`** (`238/2025/NĐ-CP`) | **`BLOCKED` (`BLOCKED_NO_TEXT_LAYER`)** | Là PDF gốc ký số từ `datafiles.chinhphu.vn`, **nhưng là bản scan 35 trang (`0` ký tự text layer)**. Nếu nạp thẳng qua pipeline chuẩn sẽ tạo 35 trang rỗng (`canh_bao_scan=True`), BM25/Validator không đọc được điều khoản nào. *(Các số trang/Điều/Khoản `238/2025` nêu trong báo cáo D5b-1a/D5c cần được đối soát lại trên bản OCR trước khi băm `doan_tai_lieu`.)* | **Không ghi đè file gốc.** Phải tạo bản OCR ở thư mục làm việc riêng (hoặc xin bản PDF có text layer từ nguồn Công báo/CSDL VBPL) và hiệu đính chính tả 100% trước khi nạp `trang_tai_lieu`/`doan_tai_lieu`, đồng thời giữ bản PDF scan ký số nguyên gốc làm `tep_tai_lieu`. |
| **`chinhphu_81_2021__81.signed.pdf`** (`81/2021/NĐ-CP`) & **`chinhphu_97_2023__97-cp.signed.pdf`** (`97/2023/NĐ-CP`) | **`BLOCKED` (`BLOCKED_NO_TEXT_LAYER` + `SUPERSEDED_EXPIRED`)** | Cả hai đều là PDF scan (`0` ký tự trên `48` trang và `7` trang) **và đã bị thay thế toàn bộ** bởi Điều 29 K1 NĐ `238/2025/NĐ-CP` kể từ `03/09/2025` (trừ điều khoản chuyển tiếp y tế đặc thù tại Điều 28 K4). | **Không đăng ký làm nguồn `CON_HIEU_LUC`**. Chỉ giữ trong thư mục cách ly làm tư liệu đối chiếu lịch sử năm `2024–2025`. |
| **Thông báo UTT `a17323` (`2026–2027` HK1), `a16917` (`2025–2026` HK2), `a17024` & `a16498` (`2025–2026` HK1)** | **`BLOCKED` (`BLOCKED_NOT_OFFICIAL_PDF`)** | Chỉ thu thập được ở dạng **`.docx` và `.html`** từ cổng `utt.edu.vn` (không có bản scan/PDF ký đóng dấu). Dù [`xac_minh_tep_goc.py:44`](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/xac_minh_tep_goc.py#L44) cho phép `_LOAI_TEP_CHO_PHEP = {"pdf", "docx"}`, **Mục 15.1 Runbook** cấm coi `.docx`/HTML hay file tự convert PDF là PDF gốc xác thực. | Cần Chủ dự án quyết định: (a) liên hệ Phòng Đào tạo/CTSV xin bản PDF scan có dấu đỏ của Thông báo HK I `2026–2027` (`a17323`), **HOẶC** (b) giữ nguyên rule không hardcode địa chỉ/hạn nộp từ `.docx` trong Q&A `3a260751` và chỉ hướng dẫn sinh viên tra cứu Thông báo thu hồ sơ từng kỳ trên cổng UTT. |

---

## PHẦN 2 — BẢN NHÁP XỬ LÝ 3 UUID NHÓM B2 (`THIEU_CAN_CU`)

### 2.1. Danh sách 3 UUID Nhóm B2 & Hiện trạng DB Staging `5435`

Cả 3 bản ghi hiện đều đang gắn `512/QD-DHCNGTVT-CTHSSV` (`tai_lieu_id = f4346f0f-fa42-4e6b-bdfd-f65ba0ab36fe`) với **`doan_id = NULL`**, không có trong `4030`, `2754`, `238/2025`, `3034` (`TDKT`), hay `a17324` (`54114-TB` học bổng khuyến học thiên tai/khó khăn):

| STT JSON / STT DB | UUID (`ma_qa`) | `ma_lien_ket` (`hoi_dap_nguon`) | Trạng thái hiện tại DB | Nội dung nguyên văn hiện tại | Nhóm chính sách (Mục 15.3) |
|---:|---|---|---|---|---|
| `126` / `74` | `6e15d902-a949-4541-bfd8-6ed22c1e522d` | `7dd3c2cc-166e-44c9-89ad-960ab020db59` (`doan_id = NULL`) | `CON_HIEU_LUC` / `DA_XAC_MINH` / `CONG_KHAI` | **Hỏi:** *Trường UTT có chính sách học bổng đầu vào nào dành cho học sinh giỏi quốc gia, quốc tế?*<br>**Đáp:** *Theo Quy định 512/QD-DHCNGTVT-CTHSSV, thí sinh đạt giải Nhất, Nhì, Ba trong kỳ thi chọn học sinh giỏi quốc gia hoặc cuộc thi KHKT quốc tế khi nhập học UTT sẽ được cấp học bổng toàn phần 100% học phí năm học đầu tiên và ưu tiên xét chọn các chương trình học bổng doanh nghiệp.* | `(5) Học bổng đầu vào` + `(6) Học bổng doanh nghiệp/tài trợ` *(cần `TACH_VE` khi có nguồn)* |
| `90` / `81` | `7c2ae4cc-1fa5-4c0f-a237-09c755ba4fa0` | `c0f535b2-7df7-4ad6-8699-715d5884be98` (`doan_id = NULL`) | `CON_HIEU_LUC` / `DA_XAC_MINH` / `CONG_KHAI` | **Hỏi:** *Sinh viên tốt nghiệp loại Giỏi và Xuất sắc tại UTT nhận được chính sách khen thưởng gì?*<br>**Đáp:** *Sinh viên tốt nghiệp loại Xuất sắc, Giỏi toàn khóa được Hiệu trưởng tặng Giấy khen, tiền thưởng theo quy định khen thưởng, được vinh danh trong lễ bế giảng và được ưu tiên kết nối giới thiệu việc làm với các tập đoàn đối tác chiến lược của trường.* | `(8) Khen thưởng tốt nghiệp` |
| `113` / `100` | `a4b694c8-56a9-40b8-a026-7187eaa4d08f` | `02834934-d0ca-4599-8c9a-73c48ec6df7a` (`doan_id = NULL`) | `CON_HIEU_LUC` / `DA_XAC_MINH` / `CONG_KHAI` | **Hỏi:** *Thủ khoa và Á khoa kỳ tuyển sinh đại học vào UTT nhận được mức học bổng đầu vào như thế nào?*<br>**Đáp:** *Theo Quy định 512/QD-DHCNGTVT-CTHSSV, Thủ khoa đầu vào toàn trường được trao học bổng tương đương 100% học phí toàn khóa học (4 năm) nếu duy trì học lực giỏi; Á khoa và Thủ khoa các ngành được miễn 100% học phí năm thứ nhất.* | `(5) Học bổng đầu vào` + `(7) Học bổng Thủ khoa/Á khoa` |

*(Lưu ý: Mỗi UUID trên còn có `3` bản ghi biến thể trong `public.bien_the_cau_hoi` và các bản ghi phân loại trong `hoi_dap_doi_tuong`, `hoi_dap_chu_de`. Khi chuyển `trang_thai_hieu_luc = 'CHO_RA_SOAT'`, hàm `tim_kiem_kho_hoi_dap` tại [`dieu_tuyen.py:889`](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/api/v1/dieu_tuyen.py#L889) lọc `KhoHoiDap.trang_thai_hieu_luc == "CON_HIEU_LUC"`, nên cả câu gốc lẫn 3 biến thể đều tự động ngừng phục vụ.)*

### 2.2. Phương Án Xử Lý Đề Xuất cho 3 UUID Nhóm B2

- **Phương án B2-1 (Khuyến nghị):**
  1. Cập nhật `public.kho_hoi_dap`: chuyển `trang_thai_hieu_luc` từ `'CON_HIEU_LUC'` sang **`'CHO_RA_SOAT'`** cho đúng 3 UUID (`6e15d902`, `7c2ae4cc`, `a4b694c8`), giữ nguyên `cau_hoi`, `cau_tra_loi` (ghi nhận lý do vào `lich_su_cap_nhat_hoi_dap` / `audit_ops`).
  2. **Gỡ (`DELETE`)** đúng `3` liên kết sai lệch trong `public.hoi_dap_nguon` (`7dd3c2cc`, `c0f535b2`, `02834934`) trỏ về `512/QD-DHCNGTVT-CTHSSV` (chụp pre-image toàn bộ vào bảng audit trước khi xóa để `TARGETED-UNDO` khôi phục nguyên trạng 100% theo `run_id`, tương tự `STT 91` đang ở `('CHO_RA_SOAT', 0)`).
  3. Ghi chú riêng đối với `6e15d902`: khi Chủ dự án bổ sung được nguồn PDF chính thức ở Pha D6, bắt buộc tách thành **2 Q&A độc lập**: `(a)` Học bổng đầu vào HSG quốc gia/quốc tế và `(b)` Học bổng doanh nghiệp/tài trợ.
- **Phương án B2-2 (Dự phòng):**
  1. Chỉ chuyển `trang_thai_hieu_luc` sang `'CHO_RA_SOAT'` cho 3 UUID (`6e15d902`, `7c2ae4cc`, `a4b694c8`).
  2. **Giữ nguyên** 3 liên kết `512` trong `hoi_dap_nguon` (tương tự `STT 52` đang ở `('CHO_RA_SOAT', 2)`).
  - *Nhược điểm của B2-2:* Vẫn để lại rác liên kết trỏ về văn bản `512` đã bị chứng minh sai số hiệu/không có PDF (`doan_id = NULL`), dễ gây nhầm lẫn nếu kích hoạt lại Q&A sau này mà quên rà lại nguồn.

### 2.3. Đánh Giá Tác Động Chi Tiết (Baseline 150 Q&A, 84 Pytest, 25/25 Scope, Benchmark 13/20 + 5/5)

| Hạng mục kiểm định | Hiện tại (sau D5b-2) | Sau khi xử lý 3 UUID B2 (Chặng B2) | Tác động kỹ thuật & File/Dòng cần chú ý |
|---|---|---|---|
| **Baseline 150 Q&A** | `150` (`128 CON_HIEU_LUC / 22 CHO_RA_SOAT`), `183` `hoi_dap_nguon`, `7` link `512` | **`150` (`125 CON_HIEU_LUC / 25 CHO_RA_SOAT`)**<br>- Phương án B2-1: `180` `hoi_dap_nguon` (`4` link `512` còn lại của Nhóm A)<br>- Phương án B2-2: `183` `hoi_dap_nguon` | Giảm đúng 3 Q&A chưa có căn cứ khỏi trạng thái `CON_HIEU_LUC`. Tuân thủ 100% nguyên tắc Zero Hallucination (không giữ `CON_HIEU_LUC` không nguồn). |
| **84 Pytest** (`backend/kiem_thu/` gồm 8 file) | `84 passed` với `UTT_TEST_RELEASE_STAGE=P2C_D5_4030` | **`80/84` tự động PASS; `4/84` test BẮT BUỘC cập nhật stage profile trong `conftest.py`** | **Kiểm tra trực tiếp mã nguồn 8 file pytest:**<br>1. [`conftest.py:154-192`](file:///D:/UTT%20%20CHATBOX/backend/kiem_thu/conftest.py#L154-L192) (`xac_minh_ho_so_trang_thai_pha2c`): stage `P2C_D5_4030` đang khóa cứng `active=128, hold=22, links=183` (dòng `168-169`, `179-181`). Nếu đổi Staging sang `125/25` (và `180` links theo B2-1), **4 test gọi hàm này sẽ FAIL**:<br> - [`test_pha2b_p1_guard_fixes.py:258`](file:///D:/UTT%20%20CHATBOX/backend/kiem_thu/test_pha2b_p1_guard_fixes.py#L258) (`test_regression_35_cho_ra_soat_excluded_and_5_risk_and_rbac`)<br> - [`test_pha2b_p2_post_activation.py:46`](file:///D:/UTT%20%20CHATBOX/backend/kiem_thu/test_pha2b_p2_post_activation.py#L46) (`test_post_p2c_123_active_27_review_and_8_k75_plus_pass`)<br> - [`test_pha2b_p2_post_activation.py:91`](file:///D:/UTT%20%20CHATBOX/backend/kiem_thu/test_pha2b_p2_post_activation.py#L91) (`test_post_p2c_27_review_excluded_and_5_risk_and_rbac`)<br> - [`test_pha2b_p2_post_activation.py:155`](file:///D:/UTT%20%20CHATBOX/backend/kiem_thu/test_pha2b_p2_post_activation.py#L155) (`test_post_p2d_negative_procedure_and_multi_intent_not_hijacked_by_qa_fuzzy`)<br>2. **Cách xử lý chuẩn (tương tự D5b-1c đã thêm `P2C_D5_4030`):** Bổ sung 1 stage profile mới (ví dụ `P2C_D5D_512_B2` với `active=125, hold=25, links=180` hoặc `183`) vào `conftest.py` mà không sửa logic kiểm tra; vòng lặp kiểm tra `hold_rows` bị loại khỏi `tim_kiem_kho_hoi_dap` (`P1:262-265`, `P2:95-98`) sẽ tự động kiểm tra đủ `25` bản ghi `CHO_RA_SOAT`. *(Lưu ý: tên hàm cũ chứa chuỗi `35_cho_ra_soat`/`27_review` chỉ mang tính lịch sử, không ảnh hưởng assertion.)*<br>3. [`test_pha2c_d5b1c_4030_guard.py:181-184`](file:///D:/UTT%20%20CHATBOX/backend/kiem_thu/test_pha2c_d5b1c_4030_guard.py#L181-L184), [`test_boost_root_cause_fixes.py:311`](file:///D:/UTT%20%20CHATBOX/backend/kiem_thu/test_boost_root_cause_fixes.py#L311), [`test_an_toan_du_lieu_runtime_staging.py`](file:///D:/UTT%20%20CHATBOX/backend/kiem_thu/test_an_toan_du_lieu_runtime_staging.py): Tiếp tục **PASS 100%** sau Chặng B2. *(Lưu ý tách biệt cho Chặng kích hoạt Nhóm A ở Mục 3.5.)* |
| **25/25 Scope (`SC-01..SC-25`)** | `25/25 PASS` | **`25/25 PASS` (0 ảnh hưởng)** | Các biến thể phạm vi (`K75`, `K74`, `K73`, MSV `74DCHT21001`, `SO_SANH`, `TU_XA`, `CH-025`, K75 TKB/phòng học, quy định chung TKB, `STT 52`, `STT 91`, `1892`, `102/QC`) không có ca nào kỳ vọng `DA_TRA_LOI` từ 3 UUID Nhóm B2. |
| **Benchmark `13/20 + 5/5`** (`cau_hoi_danh_gia.py`) | `13/20` (`DA_TRA_LOI`) + `5/5` (`THIEU_CAN_CU`) | **`13/20 + 5/5` (0 ảnh hưởng)** | Đã rà soát toàn bộ `BO_CAU_HOI_KIEM_THU_CHUAN` ([`cau_hoi_danh_gia.py:10-255`](file:///D:/UTT%20%20CHATBOX/du_lieu/bo_du_lieu_danh_gia/cau_hoi_danh_gia.py#L10-L255)): `13` câu đạt là `12` câu từ `1710` + `CH-015` từ `4030`; `5` câu unanswerable là `CH-021..CH-025`; không có câu nào trong `CH-001..CH-025` hỏi về học bổng đầu vào hay khen thưởng tốt nghiệp. *(Khi kích hoạt nguồn `2754`+`238` ở pha D6, `CH-014` có khả năng tăng từ `13/20` lên `14/20`.)* |
## PHẦN 3 — BẢN NHÁP SỬA ĐỔI & TÁCH VẾ CHO 4 UUID NHÓM A

> **Điều kiện tiên quyết kỹ thuật & pháp lý trước khi đưa 4 UUID Nhóm A về `DA_TRA_LOI`:**
> 1. Hiện tại cả 4 UUID Nhóm A (`0075b5f1`, `1d0f9096`, `3a260751`, `cc86bb2f`) đều đang bị chặn `THIEU_CAN_CU` dưới `DB_ONLY` vì còn gắn `512` (`tep=0`). Muốn 4 câu này phục vụ được ở pha D5d/D6, hệ thống **phải đăng ký đủ tệp gốc hợp lệ** (`2754/QĐ-ĐHCNGTVT` đã loại nhiễu `2677` + bản OCR đã hiệu đính của `238/2025/NĐ-CP`) và áp dụng **Runtime Guard mới (`G7–G11`)**.
> 2. **Ràng buộc Grounding tự động của hệ thống ([`bo_danh_gia_can_cu.py:1109-1158`](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/bo_danh_gia_can_cu.py#L1109-L1158) & [`bo_kiem_chung_phat_bieu.py:156-300`](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/bo_kiem_chung_phat_bieu.py#L156-L300)):** Mọi con số (`%`, `ngày`, `tháng`, `năm`, `tuổi`), địa danh (`Hà Nội`, `Triều Khúc`, `Thanh Xuân`...) và khái niệm cốt lõi trong `cau_tra_loi` của Q&A **bắt buộc phải tồn tại trong các đoạn `doan_tai_lieu` được gắn trong `hoi_dap_nguon`**. Nếu đưa chi tiết chỉ có trong file `.docx` chưa được đăng ký (`Văn phòng Tuyển sinh, 54 Triều Khúc, Thanh Xuân — Bàn số 3`, `16h`, `xét sang kỳ sau`) vào `cau_tra_loi` trong khi `hoi_dap_nguon` chỉ trỏ về `2754` + `238/2025`, `bo_kiem_chung_phat_bieu` sẽ đánh rớt (`NOT_IN_EVIDENCE` / `DIA_DIEM`)! Do đó các bản nháp dưới đây chỉ giữ những mệnh đề **chứng minh được 100% từ `2754` + `238/2025`** (còn lịch nộp từng kỳ chỉ hướng dẫn sinh viên tra cứu cổng UTT trừ khi Chủ dự án cung cấp PDF dấu đỏ Thông báo kỳ hiện hành).
> 3. **Lưu ý xác minh bản scan `238/2025/NĐ-CP`:** Vì `ND_238_2025_ND_CP.signed.pdf` có `0/35` trang text layer, các trích dẫn `Điều 15`, `Điều 16`, `Điều 18 K3`, `Điều 19 K9`, `Điều 28 K3–K4`, `Điều 29 K1` bên dưới kế thừa từ kiểm toán D5b-1a/D5c và **phải kiểm chứng lại đúng số trang/đoạn trên bản OCR trước khi gán `doan_id`**.

### 3.1. UUID `0075b5f1-8805-4135-bf91-a815185d060f` (STT JSON `56` / STT DB `4`)

- **Câu hỏi nguyên văn:** *"Những đối tượng sinh viên nào được miễn 100% học phí theo quy định chế độ chính sách?"*
- **Liên kết hiện tại:** `hoi_dap_nguon` `47a7270d-7fa3-4d3b-ad29-c40dda5d544f` → `512/QD-DHCNGTVT-CTHSSV` (`doan_id = 39024188`, tr. 2).

| Tiêu chí | Nội dung hiện tại trong DB | Nội dung đề xuất mới (Bản nháp) |
|---|---|---|
| **Nội dung câu trả lời (`cau_tra_loi`)** | *"Theo Điều 8 Quy định 512/QD-DHCNGTVT-CTHSSV, sinh viên được miễn 100% học phí gồm: 1) Con liệt sĩ; con thương binh, con bệnh binh suy giảm KNLĐ từ 81% trở lên; 2) Sinh viên khuyết tật nặng hoặc đặc biệt nặng; 3) Sinh viên dân tộc thiểu số thuộc hộ nghèo/cận nghèo tại vùng có điều kiện KTXH đặc biệt khó khăn."* | *"Chính sách miễn 100% học phí đối với sinh viên hệ đại học chính quy tại UTT áp dụng theo quy định chuyển tiếp từng năm học (**năm học 2024–2025** thực hiện theo Điều 3 Quy định ban hành kèm Quyết định 2754/QĐ-ĐHCNGTVT trên nền Nghị định 81/2021/NĐ-CP và 97/2023/NĐ-CP; **từ ngày 03/09/2025 cho các năm học 2025–2026 và 2026–2027** thực hiện theo Điều 15 Nghị định 238/2025/NĐ-CP thay thế Nghị định 81/2021/NĐ-CP và 97/2023/NĐ-CP, kết hợp Thông báo triển khai từng học kỳ của UTT), gồm các nhóm đối tượng sau:*<br>*1. **Người có công với cách mạng và thân nhân người có công** (áp dụng cho con thương binh, con bệnh binh, con người hưởng chính sách như thương binh mà **không phân biệt tỷ lệ phần trăm suy giảm khả năng lao động**): Con liệt sĩ; con thương binh; con bệnh binh; con người hưởng chính sách như thương binh; con người hoạt động cách mạng trước ngày 01/01/1945 hoặc từ ngày 01/01/1945 đến ngày khởi nghĩa tháng Tám năm 1945; con Anh hùng Lực lượng vũ trang nhân dân, con Anh hùng Lao động trong thời kỳ kháng chiến; con người hoạt động kháng chiến bị nhiễm chất độc hóa học (và các diện người có công/thân nhân theo Điều 3 Khoản 1 QĐ 2754 / Điều 15 NĐ 238/2025/NĐ-CP).*<br>*2. **Sinh viên khuyết tật** (áp dụng chung cho sinh viên bị khuyết tật theo quy định, không thu hẹp riêng mức nặng hay đặc biệt nặng).*<br>*3. **Sinh viên là người dân tộc thiểu số thuộc hộ nghèo hoặc hộ cận nghèo** (không bắt buộc điều kiện cư trú tại vùng đặc biệt khó khăn).*<br>*4. **Sinh viên là người dân tộc thiểu số rất ít người** (16 dân tộc: La Hủ, La Ha, Pà Thẻn, Lự, Ngái, Chứt, Lô Lô, Mảng, Cống, Cờ Lao, Bố Y, Si La, Pu Péo, Rơ Măm, BRâu, Ơ Đu) có nơi thường trú tại vùng có điều kiện kinh tế – xã hội khó khăn hoặc đặc biệt khó khăn.*<br>*5. **Sinh viên bảo trợ xã hội (16 đến 22 tuổi) hưởng trợ cấp xã hội hàng tháng:** Năm học 2024–2025 áp dụng đối tượng mồ côi không có nguồn nuôi dưỡng theo Khoản 1 Điều 5 Nghị định 20/2021/NĐ-CP (Điều 3 Khoản 2 QĐ 2754); từ ngày 03/09/2025 (năm học 2025–2027) theo Khoản 4 Điều 15 Nghị định 238/2025/NĐ-CP mở rộng cho sinh viên đang học giáo dục đại học văn bằng thứ nhất thuộc **Khoản 1 và Khoản 2 Điều 5 Nghị định 20/2021/NĐ-CP**.*<br>*(Lưu ý: Chính sách miễn học phí chỉ áp dụng đối với các học phần chính trong 2 học kỳ chính, không áp dụng cho học phần học lại/trả nợ, học kỳ hè hay học kỳ dự thính; thời gian hưởng tối đa theo khung thời gian đào tạo chuẩn của chương trình/không quá 10 tháng/năm học theo quy định của Nghị định 238/2025/NĐ-CP.)*" |
| **Điểm sửa bắt buộc đã xử lý** | Gắn `512`; đặt sai ngưỡng `81%` cho con TB/BB; thu hẹp sai `khuyết tật nặng/đặc biệt nặng`; trộn sai 2 diện DTTS; bỏ sót nhóm Đ5 NĐ `20/2021`. | Gỡ bỏ hoàn toàn `512`, `81%`, thu hẹp khuyết tật nặng; tách rạch ròi 2 diện DTTS; bổ sung đủ nhóm bảo trợ XH K1/K2 Đ5 NĐ `20/2021`; ghi rõ chuyển tiếp `2754` (2024–2025) → `238/2025` (từ `03/09/2025`). |
| **Nguồn gắn đề xuất (`hoi_dap_nguon`)** | `512/QD-DHCNGTVT-CTHSSV` (tr. 2) | **Gỡ `512`**, thay bằng: **`2754/QĐ-ĐHCNGTVT`** (Điều 3, tr. 2–3) **+** **`238/2025/NĐ-CP`** (Điều 15, Điều 19 K9, Điều 29 K1 — *sau khi hoàn tất OCR & đối soát từng đoạn*). |
| **Metadata `dieu_khoan` / `so_trang`** | `Điều 8` / `2` | `Điều 3 (QĐ 2754) & Điều 15 (NĐ 238/2025)` / `2` |

---

### 3.2. UUID `1d0f9096-5811-4cf0-8512-84677b17b405` (STT JSON `11` / STT DB `19`)

- **Câu hỏi nguyên văn:** *"Con em thương binh, bệnh binh học tại UTT được hưởng chính sách miễn giảm học phí thế nào?"*
- **Liên kết hiện tại:** `hoi_dap_nguon` `4abfe8af-04c1-4264-a35e-b9aadaf9de7d` → `512/QD-DHCNGTVT-CTHSSV` (`doan_id = 39024188`, tr. 2).

| Tiêu chí | Nội dung hiện tại trong DB | Nội dung đề xuất mới (Bản nháp) |
|---|---|---|
| **Nội dung câu trả lời (`cau_tra_loi`)** | *"Theo Điều 8 Quy định 512/QD-DHCNGTVT-CTHSSV, con thương binh hoặc bệnh binh suy giảm KNLĐ từ 81% trở lên được miễn 100% học phí; con thương binh, bệnh binh suy giảm KNLĐ từ 21% đến dưới 81% được giảm 70% học phí theo quy định chính sách của Nhà nước."* | *"Sinh viên hệ đại học chính quy là **con thương binh, con bệnh binh hoặc con của người được hưởng chính sách như thương binh** học tại UTT đều được hưởng chế độ **miễn 100% học phí** (không phân biệt tỷ lệ phần trăm suy giảm khả năng lao động và không có mức chia giảm 70% theo mốc 21%–dưới 81%).*<br>*- **Chuyển tiếp hiệu lực theo năm học:** Năm học **2024–2025** thực hiện theo Điều 3 Khoản 1 Quy định ban hành kèm Quyết định 2754/QĐ-ĐHCNGTVT (trên nền Nghị định 81/2021/NĐ-CP và 97/2023/NĐ-CP); **từ ngày 03/09/2025** (áp dụng cho năm học **2025–2026 và 2026–2027**) thực hiện theo Điều 15 Khoản 2 Nghị định 238/2025/NĐ-CP (văn bản thay thế Nghị định 81/2021/NĐ-CP và 97/2023/NĐ-CP) kèm Thông báo triển khai từng học kỳ của Nhà trường.*<br>*- **Lưu ý phạm vi:** Theo Điều 9 Khoản 3 Quy định ban hành kèm QĐ 2754/QĐ-ĐHCNGTVT, sinh viên cùng lúc học ở nhiều trường và đã được hưởng chế độ miễn, giảm học phí tại trường khác sẽ không được hưởng thêm tại UTT; chế độ chỉ áp dụng cho học phần chính trong các học kỳ chính (không áp dụng cho học phần học lại, học kỳ hè hay học kỳ dự thính)."* |
| **Điểm sửa bắt buộc đã xử lý** | Viện dẫn sai `512`; bịa ngưỡng `>=81%` miễn 100% và `21%–dưới 81%` giảm 70%. | Xóa bỏ 100% ngưỡng `81%` và `21%–dưới 81%` giảm 70%; khẳng định miễn **100%** không chia tỷ lệ % KNLĐ; nêu rõ chuyển tiếp `2754` (2024–2025) → `238/2025` (từ `03/09/2025`) và giới hạn hưởng 1 trường / học kỳ chính. *(Lưu ý khi gán đoạn `doan_id`: đảm bảo đoạn liên kết của `238/2025` có phần quy định học lại/học kỳ hè, nếu không phải tách lưu ý đó chỉ gắn khi cả 2 đoạn nguồn đều có.)* |
| **Nguồn gắn đề xuất (`hoi_dap_nguon`)** | `512/QD-DHCNGTVT-CTHSSV` (tr. 2) | **Gỡ `512`**, thay bằng: **`2754/QĐ-ĐHCNGTVT`** (Điều 3 K1, Điều 9 K3, tr. 2, 5) **+** **`238/2025/NĐ-CP`** (Điều 15 K2, Điều 29 K1). |
| **Metadata `dieu_khoan` / `so_trang`** | `Điều 8` / `2` | `Điều 3 Khoản 1 (QĐ 2754) & Điều 15 Khoản 2 (NĐ 238/2025)` / `2` |

---

### 3.3. UUID `3a260751-0691-4ad7-ac56-071326596a3c` (STT JSON `30` / STT DB `46`)

- **Câu hỏi nguyên văn:** *"Hồ sơ và thời gian nộp hồ sơ xin miễn giảm học phí cho sinh viên UTT như thế nào?"*
- **Liên kết hiện tại:** `hoi_dap_nguon` `6d524316-d3c2-4154-a2d5-ff0bba304329` → `512/QD-DHCNGTVT-CTHSSV` (**`doan_id = NULL`**).
- **Lịch sử xung đột nguồn cần lưu ý ([`STT30-DEADLINE-SOURCE-RECONCILIATION.md`](file:///D:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/STT30-DEADLINE-SOURCE-RECONCILIATION.md)):**
  - Giai đoạn `2024–2025`: Có sự khác nhau giữa **QĐ `2754/QĐ-ĐHCNGTVT`** (16/04/2024, Đ8 K2a: HK I *đến hết tháng 10*, HK II *đầu tháng 02 đến hết tháng 3* tại *Văn phòng Một cửa các Cơ sở đào tạo*) và **QĐ `2678/QĐ-ĐHCNGTVT`** (ký cùng ngày 16/04/2024, Phụ lục TT 6: HK I *từ tháng 9 đến hết tháng 11*, HK II *từ tháng 12 đến hết tháng 3* tại *Văn phòng Tiếp công dân và người học*).
  - Giai đoạn từ **`03/09/2025` (`2025–2027`)**: Khung pháp lý chung tại **Điều 18 Khoản 3 NĐ `238/2025/NĐ-CP`** quy định **45 ngày làm việc** kể từ ngày nhập học (nộp trực tiếp, bưu điện hoặc Cổng DVCQG; nộp muộn xét từ thời điểm nộp), trong khi Thông báo triển khai thực tế từng học kỳ của UTT (hiện mới có bản `.docx`/HTML `a16498`, `a17024`, `a16917`, `a17323` — **chưa có PDF dấu đỏ**) ấn định đợt thu bản cứng ngắn ngày (~10 ngày làm việc) theo từng kỳ. Vì vậy **không hardcode thời hạn ngày cụ thể của năm cũ hay chi tiết chưa có PDF dấu đỏ (`Bàn số 3`, `54 Triều Khúc`) vào câu trả lời**.

| Tiêu chí | Nội dung hiện tại trong DB | Nội dung đề xuất mới (Bản nháp) |
|---|---|---|
| **Nội dung câu trả lời (`cau_tra_loi`)** | *"Hồ sơ gồm: Đơn xin miễn giảm học phí (theo mẫu) và Bản sao công chứng giấy tờ minh chứng diện chính sách (thẻ thương binh, giấy chứng nhận hộ nghèo...). Sinh viên nộp về Phòng Công tác HSSV trong vòng 30 ngày kể từ ngày bắt đầu học kỳ mới."* | *"Thủ tục, hồ sơ và thời hạn nộp hồ sơ đề nghị miễn, giảm học phí tại UTT được quy định rõ theo khung pháp lý chung và thông báo triển khai từng học kỳ như sau:*<br>*1. **Thành phần hồ sơ cơ bản:** Đơn đề nghị miễn, giảm học phí theo mẫu hiện hành (năm học 2024–2025 theo Mẫu 01 QĐ 2754/QĐ-ĐHCNGTVT; từ ngày 03/09/2025 cho năm học 2025–2027 theo mẫu căn cứ Nghị định 238/2025/NĐ-CP) kèm bản sao có chứng thực giấy tờ chứng minh đúng đối tượng (giấy khai sinh, giấy xác nhận người có công/khuyết tật/hộ nghèo hoặc hộ cận nghèo/trợ cấp xã hội/thường trú vùng khó khăn hoặc sổ hưởng trợ cấp tai nạn lao động – bệnh nghề nghiệp tùy từng diện). Theo quy định tại Điều 9 Khoản 2 QĐ 2754/QĐ-ĐHCNGTVT và Nghị định 238/2025/NĐ-CP, sinh viên chỉ làm hồ sơ nộp 01 lần đầu cho cả khóa học (riêng diện hộ nghèo, hộ cận nghèo nộp bổ sung giấy chứng nhận vào đầu năm); theo Khoản 3 Điều 28 Nghị định 238/2025/NĐ-CP, người học không phải nộp lại giấy tờ chứng minh đối tượng nếu thông tin đã có trong Cơ sở dữ liệu quốc gia về dân cư hoặc cơ sở dữ liệu chuyên ngành đã kết nối.*<br>*2. **Khung pháp lý chung về thời hạn & hình thức nộp (từ ngày 03/09/2025, năm học 2025–2027):** Theo **Điều 18 Khoản 3 Nghị định 238/2025/NĐ-CP** (thay thế Nghị định 81/2021/NĐ-CP và 97/2023/NĐ-CP), trong thời hạn **45 ngày làm việc** kể từ ngày nhập học, sinh viên nộp đơn và giấy tờ chứng minh đối tượng theo một trong các hình thức: trực tiếp, qua bưu điện hoặc trên Cổng dịch vụ công trực tuyến; trường hợp nộp muộn hơn thời hạn sẽ được xem xét hưởng kể từ thời điểm nộp hồ sơ. (Trước đó, trong năm học **2024–2025**, thời hạn theo Điều 8 Khoản 2 QĐ 2754/QĐ-ĐHCNGTVT là từ đầu năm học đến hết tháng 10 đối với HK I và từ đầu tháng 02 đến hết tháng 3 đối với HK II tại Văn phòng Một cửa các Cơ sở đào tạo.)*<br>*3. **Lịch thu hồ sơ thực tế từng học kỳ tại UTT:** Lịch tiếp nhận hồ sơ bản cứng, biểu mẫu đính kèm và địa điểm bàn tiếp nhận cụ thể được Nhà trường ấn định riêng theo từng học kỳ. **Sinh viên cần theo dõi trực tiếp Thông báo thu hồ sơ miễn, giảm học phí của học kỳ đang học trên Cổng thông tin điện tử chính thức của UTT (`utt.edu.vn`)** để nộp đúng thời hạn quy định của kỳ đó."* |
| **Điểm sửa bắt buộc đã xử lý** | Bịa sai `"Phòng Công tác HSSV trong vòng 30 ngày"`; thiếu quy định nộp 1 lần/khóa & bổ sung đầu năm hộ nghèo; trộn mốc `2024` sang `2025–2027`. | Xóa bỏ hoàn toàn `"Phòng Công tác HSSV trong vòng 30 ngày"`; tách rõ khung Điều 18 K3 NĐ `238/2025` (`45 ngày làm việc`, 3 kênh nộp) + Điều 28 K3 + khung cũ `2754` (`2024–2025`); không hardcode thời hạn ngày cụ thể của năm cũ hay địa điểm chỉ có trong `.docx` (`Bàn số 3`, `54 Triều Khúc`) để tránh lỗi kiểm chứng phát biểu khi chưa có PDF Thông báo dấu đỏ; hướng dẫn sinh viên tra cứu Thông báo từng kỳ trên cổng UTT. |
| **Nguồn gắn đề xuất (`hoi_dap_nguon`)** | `512/QD-DHCNGTVT-CTHSSV` (`doan_id = NULL`) | **Gỡ `512`**, thay bằng: **`238/2025/NĐ-CP`** (Điều 18 K3, Điều 28 K3) **+** **`2754/QĐ-ĐHCNGTVT`** (Điều 8 K1–K2, Điều 9 K2, tr. 4–5). *(Chỉ bổ sung `a17323` hoặc chi tiết `Bàn số 3` khi Chủ dự án cấp PDF dấu đỏ hoặc phê duyệt ngoại lệ `.docx`.)* |
| **Metadata `dieu_khoan` / `so_trang`** | `Điều 8` / `2` | `Điều 18 Khoản 3 (NĐ 238/2025) & Điều 8, 9 (QĐ 2754)` / `4` |

---

### 3.4. UUID `cc86bb2f-d66d-48c5-b533-c6d4b9dd1a7a` (STT JSON `89` / STT DB `121`) — CÂU HỖN HỢP BẮT BUỘC TÁCH VẾ

- **Câu hỏi nguyên văn:** *"Sinh viên thuộc hộ nghèo, cận nghèo được hỗ trợ chi phí học tập và học bổng ra sao?"*
- **Liên kết hiện tại:** `hoi_dap_nguon` `89370055-1a3a-4537-90d5-71cf5284bad7` → `512/QD-DHCNGTVT-CTHSSV` (`doan_id = 39024188`, tr. 2).
- **Nguyên tắc bất di bất dịch:** **TUYỆT ĐỐI KHÔNG gán `4030/QĐ-ĐHCNGTVT`** vào bất kỳ vế nào của câu hỏi này (vì `4030` là HBKKHT xét theo TBCHT/ĐRL/15 tín chỉ, không xét theo tiêu chí hộ nghèo/cận nghèo hay học bổng doanh nghiệp).

#### Phương án Tách Vế (`TACH_VE`):

- **Vế 1 (Chính sách miễn học phí, HTCPHT & hỗ trợ phương tiện học tập — `CAN_SUA`, có căn cứ từ `2754` + `238/2025` + `QĐ 66/2013/QĐ-TTg` + `TTLT 42/2013`):**
  - Xóa bỏ hoàn toàn thông tin sai *"giảm 50% đến 70% học phí"* cho sinh viên hộ nghèo, cận nghèo nói chung (quy định không có mức giảm 50%–70% đại trà cho diện này).
  - Nêu rõ 2 diện đối tượng cụ thể thuộc hộ nghèo/cận nghèo có chế độ hỗ trợ từ Nhà nước:
    1. **Sinh viên là người dân tộc thiểu số thuộc hộ nghèo hoặc hộ cận nghèo** (theo chuẩn nghèo/cận nghèo từng thời kỳ):
       - **Miễn 100% học phí** (năm `2024–2025`: Điều 3 Khoản 4 QĐ `2754`; từ `03/09/2025` cho `2025–2027`: Điều 15 Khoản 7 NĐ `238/2025/NĐ-CP`).
       - **Hỗ trợ chi phí học tập (HTCPHT)** theo **Quyết định `66/2013/QĐ-TTg`** (tiếp tục áp dụng ở `2024–2027` vì Điều 17 NĐ `238/2025` chỉ điều chỉnh mầm non/phổ thông/GDTX): áp dụng cho sinh viên hệ đại học chính quy, **KHÔNG áp dụng** đối với sinh viên cử tuyển, đối tượng chính sách được xét tuyển, đào tạo theo địa chỉ, đào tạo liên thông và văn bằng hai (Điều 2 & Điều 6 QĐ `2754/QĐ-ĐHCNGTVT`).
    2. **Sinh viên bị tàn tật, khuyết tật thuộc hộ nghèo hoặc hộ cận nghèo**:
       - Ngoài diện miễn 100% học phí cho sinh viên khuyết tật, được hưởng **chính sách học bổng và hỗ trợ phương tiện, đồ dùng học tập** theo **Thông tư liên tịch `42/2013/TTLT-BGDĐT-BTC`** (Điều 2 & Điều 7 QĐ `2754/QĐ-ĐHCNGTVT`).
- **Vế 2 (Học bổng doanh nghiệp / tài trợ ngoài ngân sách — `THIEU_CAN_CU`):**
  - Mệnh đề *"ưu tiên xét cấp các gói học bổng tài trợ của doanh nghiệp hợp tác với UTT"* **không có trong** `2754/QĐ-ĐHCNGTVT`, `238/2025/NĐ-CP`, `66/2013/QĐ-TTg`, hay `4030/QĐ-ĐHCNGTVT` (thông báo `a17324` chỉ xét học bổng khuyến học khai giảng `2026–2027` cho sinh viên có hoàn cảnh khó khăn/thiên tai bão lũ).
  - **Bắt buộc đánh dấu `THIEU_CAN_CU` cho Vế 2** (tuyệt đối không giữ khẳng định học bổng doanh nghiệp như bản cũ và tuyệt đối không gán `4030`).

| Tiêu chí | Nội dung hiện tại trong DB (`cc86bb2f`) | Nội dung đề xuất mới sau tách vế (Bản nháp) |
|---|---|---|
| **Nội dung câu trả lời (`cau_tra_loi`)** | *"Sinh viên thuộc hộ nghèo, cận nghèo theo chuẩn nghèo quốc gia được giảm 50% đến 70% học phí, được cấp tiền hỗ trợ chi phí học tập theo Quyết định 66/2013/QĐ-TTg của Thủ tướng Chính phủ và được ưu tiên xét cấp các gói học bổng tài trợ của doanh nghiệp hợp tác với UTT."* | *"Đối với sinh viên thuộc hộ nghèo, hộ cận nghèo tại UTT, chính sách hỗ trợ được áp dụng theo từng nhóm đối tượng cụ thể (không có chế độ giảm 50%–70% học phí đại trà cho mọi sinh viên hộ nghèo, cận nghèo):*<br>*1. **Vế Miễn học phí & Hỗ trợ chi phí học tập (đã có căn cứ):** Chỉ **sinh viên là người dân tộc thiểu số** thuộc hộ nghèo hoặc hộ cận nghèo theo quy định của Thủ tướng Chính phủ mới được **miễn 100% học phí** (năm học 2024–2025 theo Điều 3 Khoản 4 QĐ 2754/QĐ-ĐHCNGTVT; từ ngày 03/09/2025 cho năm học 2025–2027 theo Điều 15 Khoản 7 Nghị định 238/2025/NĐ-CP) và được **hỗ trợ chi phí học tập theo Quyết định 66/2013/QĐ-TTg** đối với sinh viên hệ đại học chính quy (không áp dụng cho sinh viên cử tuyển, đối tượng chính sách được xét tuyển, đào tạo theo địa chỉ, đào tạo liên thông và văn bằng hai theo Điều 2 và Điều 6 QĐ 2754/QĐ-ĐHCNGTVT).*<br>*2. **Vế Học bổng & Hỗ trợ phương tiện học tập cho sinh viên khuyết tật hộ nghèo/cận nghèo (đã có căn cứ):** **Sinh viên bị tàn tật, khuyết tật** thuộc hộ nghèo hoặc hộ cận nghèo, ngoài miễn 100% học phí, được hưởng **chính sách học bổng và hỗ trợ phương tiện, đồ dùng học tập** theo Thông tư liên tịch 42/2013/TTLT-BGDĐT-BTC (Điều 2 và Điều 7 QĐ 2754/QĐ-ĐHCNGTVT).*<br>*3. **Vế Học bổng tài trợ của doanh nghiệp (`THIEU_CAN_CU`):** Hệ thống hiện chưa có văn bản quy chế gốc đã xác minh quy định tiêu chí ưu tiên hoặc mức cấp học bổng tài trợ của doanh nghiệp đối với sinh viên hộ nghèo, cận nghèo (chính sách này không thuộc QĐ 2754/QĐ-ĐHCNGTVT, NĐ 238/2025/NĐ-CP hay QĐ 4030/QĐ-ĐHCNGTVT về học bổng khuyến khích học tập). Sinh viên vui lòng theo dõi thông báo từng đợt trên cổng thông tin chính thức của UTT (`utt.edu.vn`)."* |
| **Cách tổ chức bản ghi DB** | 1 Q&A hỗn hợp (`cc86bb2f`) gắn `512` | **Phương án `CC-A` (Giữ 1 UUID `cc86bb2f` + tách 3 mục rõ ràng trong câu trả lời):** Cập nhật `cc86bb2f` theo nội dung tách vế trên, giữ tổng `150` Q&A trong `kho_hoi_dap`, đảm bảo `test_g3` (`tach_y_dinh_thong_minh(cc86bb2f) == []`) tiếp tục khớp nguyên vẹn.<br>**Phương án `CC-B` (Tách thành 2 UUID DB độc lập):** Cập nhật `cc86bb2f` chỉ giữ Vế 1–2 (MGHP & HTCPHT DTTS + hỗ trợ SV khuyết tật nghèo/cận nghèo) với nguồn `2754` + `238/2025` + `66/2013`; tạo thêm 1 UUID mới cho Vế 2 (Học bổng doanh nghiệp cho SV hộ nghèo/cận nghèo) ở trạng thái **`CHO_RA_SOAT`** (`THIEU_CAN_CU`, `0` liên kết). *(Lưu ý: `CC-B` làm tăng tổng `kho_hoi_dap` từ `150` lên `151` và cần cập nhật `conftest.py`.)* |
| **Nguồn gắn đề xuất (`hoi_dap_nguon`)** | `512/QD-DHCNGTVT-CTHSSV` (tr. 2) | **Gỡ `512`**, thay bằng: **`2754/QĐ-ĐHCNGTVT`** (tr. 1 đoạn căn cứ `66/2013` & `42/2013`, tr. 2–3 Điều 2, 3 K4, 6, 7) **+** **`238/2025/NĐ-CP`** (Điều 15 K7). **Tuyệt đối không gắn `4030`.** |
| **Metadata `dieu_khoan` / `so_trang`** | `Điều 8` / `2` | `Điều 2, 3, 6, 7 (QĐ 2754) & Điều 15 K7 (NĐ 238/2025)` / `2` |
### 3.5. Đề Xuất Runtime Guard Mới (`G7–G11`, tương tự `G1–G6`) & Đánh Giá Tác Động Mã nguồn/Test cho Nhóm A

Trước khi nạp `2754/QĐ-ĐHCNGTVT` + `238/2025/NĐ-CP` và mở khóa 4 UUID Nhóm A ở pha kế tiếp, cần thiết kế bổ sung **`5` Runtime Guard (`G7–G11`)** và xử lý các điểm hardcode `"512"` / lọc năm học còn sót trong codebase:

#### A. Thiết kế Runtime Guard mới (`G7–G11`)

1. **`G7` — Chặn chéo 2 chiều giữa `2754`/`238` (MGHP/HTCPHT) và `4030` (HBKKHT):**
   - Trong [`phan_dinh_khoa.py:477-502`](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tien_ich/phan_dinh_khoa.py#L477-L502): mở rộng chặn **`"2754"`** và **`"238"`** khi câu hỏi hỏi về **HBKKHT** (`tbcht`, `gpa`, `loai kha`, `loai gioi`, `loai xuat sac`, `15 tin chi`, `diem f` xét học bổng), cũng như học bổng đầu vào / Thủ khoa / Á khoa / doanh nghiệp / khen thưởng tốt nghiệp *(chỉ ngoại lệ duy nhất với cụm `"hoc bong"` khi câu hỏi đồng thời nhắc `"khuyet tat"` + `"ho ngheo"` / `"can ngheo"` thuộc Điều 7 QĐ `2754` / TTLT `42/2013`)*.
   - Giữ nguyên chặn **`"4030"`** ở [`phan_dinh_khoa.py:462-476`](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tien_ich/phan_dinh_khoa.py#L462-L476) đối với toàn bộ câu hỏi miễn giảm học phí, HTCPHT, hộ nghèo/cận nghèo, thương binh/bệnh binh, khuyết tật, DTTS (`cc86bb2f`, `0075b5f1`, `1d0f9096`, `3a260751`).
   - Đồng thời mở rộng chặn **`"2754"`** và **`"238"`** ở các nhánh không thuộc phạm vi trong `phan_dinh_khoa.py`:
     - Nhánh hỏi cán bộ/giảng viên & sau đại học ([dòng `374, 377`](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tien_ich/phan_dinh_khoa.py#L374-L378)): thêm `"2754"`, `"4030"`.
     - Nhánh hỏi `diem f` không kèm `hoc bong` ([dòng `388`](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tien_ich/phan_dinh_khoa.py#L388)): thêm `"2754"`, `"238"`, `"4030"`.
     - Nhánh hỏi mức thu/giá tín chỉ học phí chung không nhắc miễn giảm ([dòng `445`](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tien_ich/phan_dinh_khoa.py#L445)): thêm `"2754"`, `"4030"` (và chặn `"238"` nếu đoạn chỉ nói chế độ miễn/giảm chứ không có biểu mức thu theo tín chỉ).
     - Nhánh hỏi xếp loại điểm rèn luyện & tốt nghiệp ([dòng `562`](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tien_ich/phan_dinh_khoa.py#L562)): thêm `"2754"`, `"238"`, `"4030"`.
2. **`G8` — Chặn phát biểu sai lệch lịch sử của `512` & bắt buộc tách nhóm đối tượng chính sách:**
   - Trong [`bo_kiem_chung_phat_bieu.py`](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/bo_kiem_chung_phat_bieu.py) & [`phan_dinh_khoa.py:470-476`](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tien_ich/phan_dinh_khoa.py#L470-L476):
     - Chặn tuyệt đối nếu câu trả lời khẳng định các mốc sai của `512` (`"81%"`, `"21% đến dưới 81%"`, `"50% đến 70%"`, `"phòng công tác hssv"`, `"30 ngày"`) mà không nằm trong ngữ cảnh phủ định/đính chính (`"không phân biệt"`, `"không có chế độ giảm 50%–70%"`).
     - Buộc khớp đúng nhóm đối tượng (`con thuong binh` vs `dtts ho ngheo` vs `dtts rat it nguoi` vs `khuyet tat ho ngheo` vs `bao tro xa hoi` K1/K2 Đ5 NĐ `20/2021`), không đánh đồng SV hộ nghèo nói chung với SV DTTS hộ nghèo (miễn 100% HP + HTCPHT QĐ `66/2013`) hay SV khuyết tật hộ nghèo (TTLT `42/2013`).
3. **`G9` — Guard chuyển tiếp năm học (`2024–2025` vs từ `03/09/2025` / `2025–2027`):**
   - Tương tự `nhan_dien_khoa_tuyen_sinh()` (`1710` vs `368`), bổ sung hàm `nhan_dien_nam_hoc_chinh_sach(cau_hoi)` phân biệt `NAM_2024_2025` (nền `2754` + `81/2021` + `97/2023`, hạn tháng 10/tháng 3 tại VP Một cửa, bảo trợ xã hội K1 Đ5 NĐ `20/2021`) và `TU_2025_2027` (từ `03/09/2025`, nền `238/2025/NĐ-CP` thay thế `81/2021` và `97/2023`, khung 45 ngày làm việc Đ18 K3, bảo trợ xã hội K1 & K2 Đ5 NĐ `20/2021` ĐH văn bằng 1).
   - Chặn tuyệt đối việc trả lời thời hạn `2024–2025` (`hết tháng 10`, `tháng 02 đến hết tháng 3`, `Văn phòng Một cửa`) hoặc nền `81/2021` đơn lẻ cho câu hỏi thuộc năm học `2025–2026` / `2026–2027`.
4. **`G10` — Guard cho `3a260751` (Không dùng `2677` lồng ghép trong PDF `2754` & Sửa kiểm tra năm học ở `bo_danh_gia_can_cu.py:1104-1107`):**
   - Loại bỏ/lọc sạch các trang hoặc đoạn chỉ chứa tờ Quyết định `2677/QĐ-ĐHCNGTVT` (tr. 1, 6, 7 của PDF `2754`) khi chia đoạn nạp BM25 để câu hỏi CTSV không trả lời nhầm từ vỏ quyết định rỗng của `2677`.
   - Sửa [`bo_danh_gia_can_cu.py:1104-1107`](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/bo_danh_gia_can_cu.py#L1104-L1107): hiện tại câu kiểm tra năm học áp dụng cho mọi câu chứa `"học phí"` (`if "học phí" in ch_lower`) dễ chặn nhầm câu hỏi về **miễn giảm học phí** năm `2026` nếu văn bản `238/2025` ghi `"từ 03/09/2025"` hoặc Q&A ghi `"2025–2027"`. Cần thu hẹp dòng `1104` chỉ áp dụng cho câu hỏi **mức thu học phí** (không áp dụng nhầm cho chính sách miễn giảm học phí đã có `238/2025` hiệu lực từ `03/09/2025`), hoặc hỗ trợ đối chiếu khoảng năm `2025–2027`.
5. **`G11` — Dọn bỏ lệ thuộc `"512"` trong `bo_tim_kiem.py`, `bo_reranker.py` & `bo_danh_gia_can_cu.py`, đồng thời bảo toàn `test_g3` (`cc86bb2f`):**
   - Trong [`bo_tim_kiem.py:185, 212-213`](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tim_kiem/bo_tim_kiem.py#L185-L213) và [`bo_reranker.py:202-209, 231`](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tim_kiem/bo_reranker.py#L202-L231): thay thế hardcode `"512"` bằng phân tách rõ miền **HBKKHT (`4030`)** vs **MGHP/HTCPHT (`2754`, `238`)**; bổ sung `"4030|2754|238"` vào regex số hiệu tại [`bo_danh_gia_can_cu.py:841`](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/bo_danh_gia_can_cu.py#L841).
   - **Bảo toàn tuyệt đối [`test_pha2c_d5b1c_4030_guard.py:141-143`](file:///D:/UTT%20%20CHATBOX/backend/kiem_thu/test_pha2c_d5b1c_4030_guard.py#L141-L143):** Không làm thay đổi kết quả `tach_y_dinh_thong_minh("Sinh viên thuộc hộ nghèo, cận nghèo được hỗ trợ chi phí học tập và học bổng ra sao?") == []`; xử lý tách vế học bổng doanh nghiệp (`THIEU_CAN_CU`) ngay trong câu trả lời đã chuẩn hóa của `cc86bb2f` (hoặc qua cơ chế tách câu hỏi riêng nếu chọn Phương án `CC-B`).

#### B. Tác động kiểm thử nếu chuyển từ Chặng B2 sang Chặng kích hoạt Nhóm A (D5d/D6)

- **Nếu ở D5d chỉ thực thi phần B2 (và cập nhật nội dung Nhóm A nhưng CHƯA nạp PDF `2754`/`238` vào `tep_tai_lieu`):** Nhóm A vẫn trả `THIEU_CAN_CU` dưới `DB_ONLY`, nên **`test_an_toan_du_lieu_runtime_staging.py`** và **`test_pha2c_d5b1c_4030_guard.py`** tiếp tục **PASS 100%** (chỉ cần thêm stage profile vào `conftest.py` cho `4` test trạng thái).
- **Khi kích hoạt PDF `2754` + `238/2025` cho Nhóm A ở D5d/D6:** Có **`2` file pytest / `4` assertion** bắt buộc phải cập nhật từ kiểm thử âm tính sang kiểm thử dương tính có kiểm soát:
  1. [`test_an_toan_du_lieu_runtime_staging.py:60-61`](file:///D:/UTT%20%20CHATBOX/backend/kiem_thu/test_an_toan_du_lieu_runtime_staging.py#L60-L61): `test_tu_choi_an_toan_khong_phat_thong_tin_sai` hiện đang đưa `"Những đối tượng sinh viên nào được miễn 100% học phí theo quy định chế độ chính sách?"` (`0075b5f1`) vào danh sách phải trả `THIEU_CAN_CU` -> cần tách sang ca kiểm thử dương tính: trả `DA_TRA_LOI` từ `2754`/`238` **nhưng vẫn cấm tuyệt đối `"81%"`, `"512/QD"`, `"nặng hoặc đặc biệt nặng"`**.
  2. [`test_pha2c_d5b1c_4030_guard.py:178, 185, 186`](file:///D:/UTT%20%20CHATBOX/backend/kiem_thu/test_pha2c_d5b1c_4030_guard.py#L178-L186): `test_e2e_db_only_hien_trang_va_bao_ve_am_tinh` hiện đặt `cc86bb2f`, `0075b5f1`, `1d0f9096` trong `neg_questions` -> cần phân nhánh điều kiện theo `co_2754_238_vat_ly` (tương tự `co_4030_vat_ly` ở dòng `170-211`): khi chưa nạp trả `THIEU_CAN_CU`, khi đã nạp phải trả `DA_TRA_LOI` với trích dẫn `2754`/`238`, **0 trích dẫn `4030`**, **không chứa `81%`, `21%`, `50% đến 70%`**, và đối với `cc86bb2f` phải nêu rõ vế học bổng doanh nghiệp chưa có căn cứ.

---

## PHẦN 4 — KIẾN TRÚC TRIỂN KHAI AN TOÀN (DỰ KIẾN CHO PHA D5d-2 / D6 SAU KHI ĐƯỢC DUYỆT)

1. **Tách 2 chặng Apply độc lập (khuyến nghị):**
   - **Chặng 1 (D5d-2 — Xử lý dứt điểm rác `512` của Nhóm B2 & dọn DB sạch):**
     - Chỉ chuyển `6e15d902`, `7c2ae4cc`, `a4b694c8` sang `CHO_RA_SOAT` (+ gỡ 3 link `512` nếu chọn `B2-1`), giữ `150` Q&A (`125/25`).
     - Không phụ thuộc OCR `238/2025` hay PDF Thông báo `2026–2027`; có thể thử nghiệm ngay trên PostgreSQL cô lập `5438` với Pre-backup `pg_dump -Fc`, ký RSA-2048 từ khóa thật, và `TARGETED-UNDO` theo `run_id` bảo toàn 100% `STT 52`, `STT 91` và dữ liệu hội thoại (`10984/22470/6111`).
   - **Chặng 2 (D5d-3 / D6 — Nạp nguồn `2754` + `238/2025` OCR & Sửa 4 UUID Nhóm A):**
     - Hoàn tất OCR + hiệu đính 100% 35 trang `238/2025/NĐ-CP`, đối soát từng đoạn `2754` (loại vỏ `2677` ở tr. 1, 6, 7), cập nhật Runtime Guard `G7–G11`, kiểm thử 3 cấu hình (`Pre-Apply -> Apply -> Targeted Undo`) trên cụm cô lập `5438` trước khi xin phê duyệt lên Staging `5435`.
2. **Bất biến bắt buộc giữ nguyên ở mọi chặng:**
   - `STT 52` (`e26da540-1606-4030-bde2-1269a3b7f8dc`): `('CHO_RA_SOAT', 2)`
   - `STT 91` (`07185dd2-2d22-4869-91a7-ac3b06b21355`): `('CHO_RA_SOAT', 0)`
   - Bảng hội thoại (`phien_hoi_thoai / tin_nhan / trich_dan_tin_nhan`): `0` đột biến
   - `4` UUID `4030/QĐ-ĐHCNGTVT` (`22ab2d84`, `baec2afa`, `e00f0bf3`, `ef22787d`): giữ nguyên `CON_HIEU_LUC` và `12` liên kết `4030`.

---

## PHẦN 5 — DECISIONS NEEDED FROM OWNER (CHỦ DỰ ÁN TICK CHỌN TRƯỚC KHI VIẾT SQL)

Vui lòng Chủ dự án chọn phương án cho từng hạng mục dưới đây trước khi đội ngũ kỹ thuật viết SQL Apply/Undo thử nghiệm trên cụm cô lập `5438`:

- **[Q1] Xử lý liên kết `512` của 3 UUID Nhóm B2 (`6e15d902`, `7c2ae4cc`, `a4b694c8`) khi chuyển sang `CHO_RA_SOAT`:**
  - [ ] **Lựa chọn 1A *(Khuyến nghị)*:** Chuyển 3 UUID sang `CHO_RA_SOAT` **VÀ GỠ (`DELETE`)** 3 liên kết sai lệch trong `hoi_dap_nguon` trỏ về `512` (`183 -> 180` links; chụp pre-image đầy đủ để Undo theo `run_id`, tương tự `STT 91`).
  - [ ] **Lựa chọn 1B:** Chỉ chuyển 3 UUID sang `CHO_RA_SOAT`, **giữ nguyên** 3 liên kết `512` (`183` links, tương tự `STT 52`).

- **[Q2] Lộ trình thực thi giữa Nhóm B2 (`3` UUID) và Nhóm A (`4` UUID):**
  - [ ] **Lựa chọn 2A *(Khuyến nghị)*:** Tách thành 2 gói độc lập — **Gói D5d-2** xử lý ngay 3 UUID Nhóm B2 (`128/22 -> 125/25`) và cập nhật `conftest.py`; **Gói D5d-3 / D6** xử lý 4 UUID Nhóm A sau khi hoàn tất OCR `238/2025/NĐ-CP` và triển khai Runtime Guard `G7–G11`.
  - [ ] **Lựa chọn 2B:** Gộp sửa text 4 UUID Nhóm A vào cùng gói D5d-2 *(Lưu ý: nếu chưa nạp PDF `2754`+`238`, cả 4 câu Nhóm A vẫn phải giữ chặn `THIEU_CAN_CU` cho đến D6, hoặc tạm chuyển `CHO_RA_SOAT` chờ nguồn)*.

- **[Q3] Cách xử lý câu hỗn hợp `cc86bb2f` (Vế 1–2: MGHP/HTCPHT/SVKT vs Vế 3: Học bổng doanh nghiệp):**
  - [ ] **Lựa chọn 3A *(Khuyến nghị cho D5d)*:** **Phương án `CC-A`** — Giữ 1 UUID `cc86bb2f` trong `kho_hoi_dap`, sửa `cau_tra_loi` tách rành mạch 3 mục (trong đó mục Học bổng doanh nghiệp ghi rõ `THIEU_CAN_CU`, tuyệt đối không gán `4030`), giữ tổng số `150` Q&A và bảo toàn `test_g3`.
  - [ ] **Lựa chọn 3B:** **Phương án `CC-B`** — Tách thành 2 bản ghi trong `kho_hoi_dap` (`cc86bb2f` chỉ giữ Vế 1–2; sinh 1 UUID mới cho Học bổng doanh nghiệp đặt ở `CHO_RA_SOAT`, tổng `kho_hoi_dap` tăng `150 -> 151`).

- **[Q4] Cách xử lý bản scan 35 trang `ND_238_2025_ND_CP.signed.pdf` cho Pha D5d/D6:**
  - [ ] **Lựa chọn 4A *(Khuyến nghị)*:** Tạo bản OCR tại thư mục làm việc riêng (tuyệt đối không ghi đè file PDF scan ký số gốc), kiểm duyệt chính tả 100% từng điều khoản (`Đ15, Đ16, Đ17, Đ18 K3, Đ19 K9, Đ28 K3–K4, Đ29 K1`) để nạp `trang_tai_lieu`/`doan_tai_lieu`, đồng thời đăng ký file `ND_238_2025_ND_CP.signed.pdf` nguyên gốc vào `tep_tai_lieu`.
  - [ ] **Lựa chọn 4B:** Chủ dự án cung cấp trực tiếp bản PDF `238/2025/NĐ-CP` có sẵn text layer chính thức từ Công báo/CSDL VBPL để thay thế bước OCR.

- **[Q5] Nguồn pháp lý cấp Trường cho Thông báo MGHP kỳ `2026–2027` (`a17323`) & `3a260751` (STT 30):**
  - [ ] **Lựa chọn 5A *(Khuyến nghị theo Mục 15.1 Runbook)*:** Không dùng file `.docx`/HTML làm nguồn `tep_tai_lieu`; trong `3a260751` chỉ giữ khung pháp lý chung (`Điều 18 K3 NĐ 238/2025` + chuyển tiếp `2754`) và hướng dẫn sinh viên tra cứu Thông báo thu hồ sơ từng học kỳ trên cổng `utt.edu.vn`.
  - [ ] **Lựa chọn 5B:** Chủ dự án bổ sung bản PDF scan có dấu đỏ của Thông báo HK I `2026–2027` (`a17323`) và/hoặc QĐ sửa đổi `2754` (nếu có) từ Phòng Đào tạo/CTSV để nạp bổ sung vào `tep_tai_lieu` ở Pha D6.
  - [ ] **Lựa chọn 5C:** Phê duyệt ngoại lệ sử dụng file `.docx` `a17323` (`utt_2026_2027_hk1__d2ba7...docx`) làm nguồn tạm *(Yêu cầu xác nhận miễn trừ bằng văn bản đối với Mục 15.1 Runbook)*.

- **[Q6] Xác nhận xử lý 3 trang lồng QĐ `2677` (tr. 1, 6, 7) trong `QD_2754_2024_UTT_Mien_giam_hoc_phi.pdf`:**
  - [ ] **Lựa chọn 6A *(Khuyến nghị)*:** Giữ nguyên file PDF vật lý gốc `QD_2754` cho `tep_tai_lieu` (bảo toàn SHA-256 `52f61b17...`), nhưng ở bước nạp `doan_tai_lieu` / Runtime Guard `G10` lọc tách sạch phần QĐ `2677` lồng ở trang 1, 6, 7 để không gây trích dẫn sai sang Quy chế CTSV `2677`.

- **[Q7] Phê duyệt phạm vi cập nhật Pytest khi triển khai:**
  - [ ] **Lựa chọn 7A *(Khuyến nghị)*:** Phê duyệt thêm stage profile `P2C_D5D_512_B2` (`125/25`, `180` hoặc `183` links) vào `conftest.py` cho Chặng B2; và khi kích hoạt Nhóm A ở D5d/D6, phê duyệt cập nhật 2 file test âm tính cũ (`test_an_toan_du_lieu_runtime_staging.py:60-61` và `test_pha2c_d5b1c_4030_guard.py:178,185,186`) sang kiểm thử dương tính có kiểm soát chống hồi quy `512`.
