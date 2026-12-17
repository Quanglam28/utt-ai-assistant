# PHA 2C-D5b-1a: THU THẬP VÀ ĐỐI CHIẾU NGUỒN HỌC PHÍ – HỌC BỔNG CHÍNH THỨC (THAY THẾ `512/QD-DHCNGTVT-CTHSSV`)

## 1. Kết luận Trạng thái Chung: `PARTIAL`

- **Phạm vi đã hoàn tất:** Thu thập bản sao tài liệu công khai chính thức từ `vanban.chinhphu.vn` / `datafiles.chinhphu.vn` và `utt.edu.vn` vào **thư mục cách ly riêng** (`D:\UTT  CHATBOX\du_lieu_cach_ly\pha2c_d5b1a\`), đối chiếu READ-ONLY với toàn bộ 11 Q&A `CON_HIEU_LUC` đang gắn `512/QD-DHCNGTVT-CTHSSV` trên PostgreSQL Staging `5435`.
- **Vì sao đạt `PARTIAL` (chưa `SOURCE_READY` toàn bộ):**
  - Đã thu được **PDF gốc chính thức** cho 2 mảng độc lập: **(1) Chính sách miễn, giảm học phí & hỗ trợ chi phí học tập** (`2754/QĐ-ĐHCNGTVT` 16/04/2024 + `238/2025/NĐ-CP` 03/09/2025 + Thông báo triển khai `2025–2026` và `2026–2027`) và **(2) Học bổng khuyến khích học tập** (`4030/QĐ-ĐHCNGTVT` 06/06/2024).
  - **Vẫn `MISSING`** các văn bản gốc quy định về: **Học bổng đầu vào Thủ khoa/Á khoa toàn khóa (4 năm)**, **Học bổng đầu vào HSG quốc gia/quốc tế**, **Toàn văn Quy chế Công tác sinh viên `2677/QĐ-ĐHCNGTVT` (16/04/2024)** kèm điều khoản **khen thưởng sinh viên tốt nghiệp Giỏi/Xuất sắc**, và **Chính sách học bổng doanh nghiệp**.

---

## 2. Danh sách Tài liệu Chính thức Tìm được & Thông tin Kiểm định

*(Toàn bộ tệp được giữ nguyên định dạng gốc; không thực thi macro, không chuyển đổi HTML/DOCX sang PDF để giả lập PDF gốc.)*

| STT | Số hiệu / Tên tài liệu | Ngày ban hành | Cơ quan ban hành | URL nguồn & Trang công bố | Định dạng | Phạm vi & Hiệu lực | Khả năng thay thế `512` |
|---|---|---|---|---|---|---|---|
| **1** | **Nghị định `238/2025/NĐ-CP`** *(Quy định chính sách học phí, miễn, giảm, hỗ trợ học phí, hỗ trợ CPHT và giá dịch vụ GDĐT)* | 03/09/2025 | Chính phủ (Phó TTg Lê Thành Long ký) | Trang: `https://vanban.chinhphu.vn/?classid=1&docid=215169&pageid=27160&typegroupid=4`<br>PDF ký số: `https://datafiles.chinhphu.vn/cpp/files/vbpq/2025/9/238-ndcp.signed.pdf` | PDF scan ký số (35 trang) | Hiệu lực từ **03/09/2025** (Điều 29 K1). **Thay thế `81/2021/NĐ-CP` và `97/2023/NĐ-CP`**. | Nền pháp lý cấp Chính phủ cho năm học `2025–2026` và `2026–2027` về miễn/giảm HP (Đ15, Đ16, Đ18). |
| **2** | **Nghị định `81/2021/NĐ-CP`** *(nền trước `238/2025`)* | 27/08/2021 | Chính phủ | Trang: `https://vanban.chinhphu.vn/default.aspx?pageid=27160&docid=203950`<br>PDF: `https://datafiles.chinhphu.vn/cpp/files/vbpq/2021/08/81.signed.pdf` | PDF scan ký số (48 trang) | **Đã bị thay thế** bởi `238/2025/NĐ-CP` (Điều 29 K1), trừ điều khoản chuyển tiếp riêng (Điều 28 K4). | Chỉ để đối chiếu giai đoạn `2024–2025` và kiểm chứng `2754`. |
| **3** | **Nghị định `97/2023/NĐ-CP`** *(sửa đổi `81/2021`)* | 31/12/2023 | Chính phủ | Trang: `https://vanban.chinhphu.vn/?pageid=27160&docid=209344&classid=1&orggroupid=2`<br>PDF: `https://datafiles.chinhphu.vn/cpp/files/vbpq/2024/01/97-cp.signed.pdf` | PDF scan ký số (7 trang) | **Đã bị thay thế** bởi `238/2025/NĐ-CP` (Điều 29 K1). | Đối chiếu giai đoạn `2024–2025`. |
| **4** | **Quyết định `2754/QĐ-ĐHCNGTVT`** *(Quy định hướng dẫn thực hiện chính sách miễn, giảm học phí và hỗ trợ chi phí học tập đối với SV UTT)* | 16/04/2024 | Hiệu trưởng Trường ĐH Công nghệ GTVT (TS. Nguyễn Văn Lâm ký) | PDF: `https://www.utt.edu.vn/vn/daotao/attachment/download?file=MDNkODYtMDguLW1pLS0tbi1naS0tLW0taC0tLWMtcGgtLS5wZGY=` | PDF có text layer (9 trang, 19.867 ký tự) + dấu đỏ trang 1, 6 | Hiệu lực từ HK I `2024–2025` (Điều 2/Điều 11). Lưu ý: PDF còn lồng ghép tờ quyết định `2677/QĐ-ĐHCNGTVT` (CTSV) ở trang 1, 6, 7; dẫn NĐ `81/2021` nên phần thủ tục/một số đối tượng cần đọc kèm `238/2025` & Thông báo UTT mới nhất. | Thay thế phần **miễn, giảm HP & HTCPHT** (Nhóm A), **KHÔNG** bao gồm HBKKHT hay học bổng đầu vào. |
| **5** | **Quyết định `4030/QĐ-ĐHCNGTVT`** *(Quy định xét, cấp học bổng khuyến khích học tập đối với sinh viên hệ chính quy UTT)* | 06/06/2024 | Hiệu trưởng Trường ĐH Công nghệ GTVT (TS. Nguyễn Văn Lâm ký) | PDF: `https://www.utt.edu.vn/vn/daotao/attachment/download?file=NzUwZWYtMDIuLWgtLS1jLWItLS1uZy1ra2h0LnBkZg==` | PDF có text layer (6 trang, 8.002 ký tự) + dấu đỏ trang 2, 6 | Hiệu lực từ HK I `2024–2025` (Điều 2/Điều 6); **còn hiệu lực** (căn cứ QĐ 44/2007, TT 31/2013, NĐ 84/2020 — không bị `238/2025` thay thế). | Thay thế trực tiếp phần **HBKKHT** (4 câu Nhóm B: `22ab2d84`, `baec2afa`, `e00f0bf3`, `ef22787d`). |
| **6** | **Thông báo MGHP & HTCPHT Kỳ I năm học `2026–2027`** | 07/09/2026 *(trên portal UTT)* | Trường ĐH Công nghệ GTVT (Bộ Xây dựng) | HTML: `https://utt.edu.vn/vn/daotao/tin-tuc/thong-bao/tin-tuc/thong-bao/thong-bao-ve-viec-mien-giam-hoc-phi-va-ho-tro-chi-phi-hoc-tap-cho-sinh-vien-dien-chinh-sach-ky-i-nam-hoc-2026-2027-a17323.html`<br>DOCX: `https://utt.edu.vn/vn/daotao/attachment/download?file=ZDJiYTctVGgtLWctYi0tby1NR0hQLTIwMjYtMjAyNy1reS0xLmRvY3g=` | HTML + DOCX (không macro) | Triển khai thực tế Kỳ I `2026–2027`; viện dẫn trực tiếp **NĐ `238/2025/NĐ-CP`** và **QĐ `66/2013/QĐ-TTg`**; thu hồ sơ `07/09/2026–16h 21/09/2026` tại VP Tuyển sinh 54 Triều Khúc (Bàn số 3). | Nguồn triển khai mới nhất (`2026–2027`). |
| **7** | **Thông báo MGHP & HTCPHT Kỳ II năm học `2025–2026`** | 02/03/2026 *(kèm trong TB)* | Trường ĐH Công nghệ GTVT (Bộ Xây dựng) | HTML: `https://www.utt.edu.vn/vn/utt/thong-bao/thong-bao-ve-viec-mien-giam-hoc-phi-va-ho-tro-chi-phi-hoc-tap-cho-sinh-vien-dien-chinh-sach-a16917.html`<br>DOCX: `https://www.utt.edu.vn/vn/utt/attachment/download?file=NWI1MGUtVGhvbmctYmFvLU1pZW4tZ2lhbS1ob2MtcGhpLTIwMjUtMjAyNi1reS0yLmRvY3g=` | HTML + DOCX (không macro) | Triển khai thực tế HK II `2025–2026` (`02/03/2026–09/03/2026`), đã chuyển sang mẫu đơn viện dẫn `238/2025/NĐ-CP`. | Đối chiếu lịch sử `2025–2026`. |
| **8** | **Thông báo MGHP & HTCPHT Kỳ I năm học `2025–2026`** | 12/09/2025 | Trường ĐH Công nghệ GTVT (Bộ Xây dựng) | HTML (`a16498`): `https://utt.edu.vn/vn/daotao/thong-bao/thong-bao-ve-viec-mien-giam-hoc-phi-va-ho-tro-chi-phi-hoc-tap-cho-sv-dien-chinh-sach-a16498.html`<br>HTML+DOCX (`a17024`): `https://utt.edu.vn/vn/utt/thong-bao/thong-bao-ve-viec-mien-giam-hoc-phi-va-ho-tro-chi-phi-hoc-tap-cho-sv-dien-chinh-sach-a17024.html` | HTML + DOCX | `a16498`: thu `09/09–18/09/2025`; `a17024` (DOCX): `09/09–22/09/2025`, dẫn `238/2025/NĐ-CP`. | Đối chiếu `2025–2026`. |
| **9** | **Quyết định `3034/QĐ-ĐHCNGTVT`** *(Quy định công tác Thi đua, Khen thưởng UTT)* | 28/06/2019 | Trường ĐH Công nghệ GTVT | HTML: `https://www.utt.edu.vn/vn/utt/van-ban/quy-dinh-ve-cong-tac-thi-dua-khen-thuong-cua-truong-dai-hoc-cong-nghe-gtvt-a11654.html`<br>PDF: `https://www.utt.edu.vn/vn/utt/attachment/download?file=MTk1NDYtUXV5LWNoZS1UREtULVVUVC5wZGY=` | PDF (19 trang) | Quy định thi đua khen thưởng cán bộ/tập thể (`tốt nghiệp=0`, `thủ khoa=0`, `học bổng=0`). | **Không thay thế được** `QA#7` (khen thưởng SV tốt nghiệp). |
| **10** | **Thông báo Xét Học bổng Khuyến học Khai giảng `2026–2027`** | 07/09/2026 | Trường ĐH Công nghệ GTVT | HTML: `https://www.utt.edu.vn/vn/daotao/thong-bao/thong-bao-xet-hoc-bong-khuyen-hoc-khai-giang-nam-hoc-20262027-a17324.html` + file `.doc` | HTML + `.doc` | Chỉ xét học bổng khuyến học cho SV nghèo vượt khó / bị thiên tai bão lũ năm `2025–2026`. | **Không chứng minh** học bổng Thủ khoa/HSG quốc gia/doanh nghiệp. |

---

## 3. Đường dẫn Tệp Cách ly & Bảng SHA-256

Thư mục cách ly độc lập (tách hoàn toàn khỏi `du_lieu/` vận hành): `D:\UTT  CHATBOX\du_lieu_cach_ly\pha2c_d5b1a\`

| Tên tệp trong thư mục cách ly | Định dạng | Kích thước (bytes) | Số trang (PDF) | SHA-256 |
|---|---|---:|---:|---|
| `QD_2754_2024_UTT_Mien_giam_hoc_phi.pdf` | `.pdf` | 1,788,500 | 9 | `52f61b17eb1702efc471479dfa58706bf611661389d716bf528268af7bbb44de` |
| `QD_4030_2024_UTT_Hoc_bong_KKHT.pdf` | `.pdf` | 1,654,160 | 6 | `b226d05c74ae4df10888d4fe1a9e3d031e52afd86babee74e8dc1700b1b9856a` |
| `ND_238_2025_ND_CP.signed.pdf` | `.pdf` | 1,625,263 | 35 | `b9bb871fa524482a1f61d48ba953c0ae5f776326df34292298cf7ce0d2bf5c46` |
| `chinhphu_81_2021__81.signed.pdf` | `.pdf` | 2,662,654 | 48 | `29aa3fe123b84bb074abc6d8c3512d9534fef620b22fbbe6680a2eca3d5d6f31` |
| `chinhphu_97_2023__97-cp.signed.pdf` | `.pdf` | 376,724 | 7 | `38baf8cdf2bc665712ee16710c94ef575c6bfda3d531027be18befe815537eae` |
| `Quy_che_TDKT_UTT.pdf` | `.pdf` | 236,929 | 19 | `c32e3663d56e32a38208852f9483ba7c6143b70a2645a3b1908002d863d984b8` |
| `utt_2026_2027_hk1__d2ba7-Th--g-b--o-MGHP-2026-2027-ky-1.docx` | `.docx` | 35,546 | — | `4dcc7556ef3e1ff5aa0938bdc8408a6150f4f76250b0b3d51e74405883df1c91` |
| `redir_25_26_hk2__5b50e-Thong-bao-Mien-giam-hoc-phi-2025-2026-ky-2.docx` | `.docx` | 35,459 | — | `bca4dce071c3ec3ef0eb737bca8cb2ff060e9bb2fa78bc4cbca61241bac11857` |
| `redir_khac_25_26__69d4f-Thong-bao-MGHP-2025-2026.docx` | `.docx` | 35,590 | — | `f018bd1c1bd28c3d99e1689348062c278ef206748e6406395cd7d766b9b80c75` |
| `redir_hb_kd_1__54114-TB-h---c-b---ng-khuy---n-h---c-khai-giang-2026-2027.doc` | `.doc` | 64,512 | — | `31f45dfab48e10969994fec568f32ea61091c3d7b62f82f2a44280b5fed7443c` |
| `utt_2026_2027_hk1.html` | `.html` | 27,210 | — | `e26f0d7bf5029586bbf60abd2574df3fdd72f70da02d5606f2747237087a567b` |
| `redir_25_26_hk2.html` | `.html` | 87,330 | — | `5bb38249b1ef1e33783c51cd85082d99733856dde45a4b2a5608e7ef73950040` |
| `redir_25_26_hk1.html` | `.html` | 44,900 | — | `93fb8de2964ee2c3d32a4366334a120552589977600342129f6a7ea07736250a` |
| `redir_khac_25_26.html` | `.html` | 96,374 | — | `8bbdc1783db835f2c26dd6123f51d85585f299b0d79dc2d436d094654db8df62` |
| `chinhphu_238_page.html` | `.html` | 86,536 | — | `b395a9f6b83fab63b1729c361740d56b9598f3af25309884a3b5293345f041e7` |

*(Ngoài ra trong thư mục cách ly còn lưu các trang index HTML `chinhphu_81_2021.html`, `chinhphu_97_2023.html`, `redir_hb_kd_1.html`, `ctsv_*.html`, `daotao_*.html` phục vụ kiểm tra vết công bố.)*

---

## 4. Đối chiếu Hiệu lực Chính sách theo Thời điểm (2024 – 2026–2027)

| Nội dung chính sách | Năm học `2024–2025` | Năm học `2025–2026` *(từ 03/09/2025)* | Năm học `2026–2027` *(Kỳ I: 07/09/2026)* | Ghi chú hiệu lực / Chuyển tiếp |
|---|---|---|---|---|
| **Văn bản Chính phủ về học phí & MGHP** | `81/2021/NĐ-CP` + `97/2023/NĐ-CP` | **`238/2025/NĐ-CP`** (hiệu lực 03/09/2025, **thay thế** `81/2021` & `97/2023` tại Điều 29 K1) | **`238/2025/NĐ-CP`** | Mọi mẫu đơn UTT từ HK I `2025–2026` (`a17024`), HK II `2025–2026` (`a16917`) và HK I `2026–2027` (`a17323`) đã đổi căn cứ sang **`238/2025/NĐ-CP`**. |
| **Văn bản nội bộ UTT về MGHP & HTCPHT** | `2754/QĐ-ĐHCNGTVT` (16/04/2024, hiệu lực từ HK I `2024–2025`) | `2754` chưa thấy QĐ bãi bỏ trực tiếp, nhưng biểu mẫu & đối tượng đã cập nhật theo `238/2025` qua các Thông báo HK1 & HK2 | `2754` *(khung chung chưa bị bãi bỏ)* + **Thông báo Kỳ I `2026–2027`** theo `238/2025` & QĐ `66/2013/QĐ-TTg` | **`CAN_XAC_MINH_THEM`:** `2754` vẫn dẫn `81/2021` trên văn bản 2024 (Điều 3 K2 chỉ ghi Khoản 1 Đ5 NĐ 20/2021; Điều 8 K2 ghi hết tháng 10/tháng 3 tại Một cửa), trong khi Thông báo 2025–2027 mở rộng Khoản 1 **và Khoản 2** Đ5 NĐ 20/2021 (Đ15 K4 `238/2025`) và thu hồ sơ tại VP Tuyển sinh Bàn số 3 theo đợt ngắn ngày. Không được trộn thời hạn 2024 vào 2026–2027. |
| **Hỗ trợ chi phí học tập (SV ĐH DTTS hộ nghèo/cận nghèo)** | `2754` Điều 6 + QĐ `66/2013/QĐ-TTg` + TTLT `35/2014` | QĐ `66/2013/QĐ-TTg` (Thông báo HK1/HK2 UTT vẫn dẫn trực tiếp) | QĐ `66/2013/QĐ-TTg` (Thông báo Kỳ I `2026–2027` Mục III.1 dẫn trực tiếp) | Điều 17 `238/2025/NĐ-CP` chỉ quy định HTCPHT cho mầm non/phổ thông/GDTX; đối tượng SV đại học DTTS nghèo/cận nghèo vẫn áp dụng theo QĐ `66/2013/QĐ-TTg` + `2754` Điều 2 & Điều 6. |
| **Thời hạn nộp hồ sơ MGHP tại ĐH công lập / UTT** | `2754` Đ8 K2: đầu năm đến hết tháng 10 (HK1); đầu tháng 2 đến hết tháng 3 (HK2) tại **Một cửa** | NĐ `238/2025` Đ18 K3: **45 ngày làm việc** kể từ ngày nhập học.<br>UTT HK1 (`09/09–18/09/2025` / `09/09–22/09/2025`), HK2 (`02/03–09/03/2026`) tại **VP Tuyển sinh 54 Triều Khúc (Bàn 3)** | NĐ `238/2025` Đ18 K3: **45 ngày làm việc**.<br>UTT HK1 `2026–2027`: **`07/09/2026 – 16h 21/09/2026`** tại VP Tuyển sinh Bàn số 3 (nộp muộn xét kỳ sau) | Phải tách rõ **quy định khung NĐ `238/2025`** vs **lịch thu hồ sơ từng kỳ trên Thông báo UTT**; tuyệt đối bỏ thông tin sai `"Phòng CTHSSV trong vòng 30 ngày"` của `512`. |
| **Học bổng KKHT (chính quy)** | **`4030/QĐ-ĐHCNGTVT`** (06/06/2024, từ HK I `2024–2025`) | `4030/QĐ-ĐHCNGTVT` (còn hiệu lực) | `4030/QĐ-ĐHCNGTVT` (còn hiệu lực) | Tách hoàn toàn khỏi `2754` và `238/2025`. |
| **Học bổng đầu vào & Khen thưởng tốt nghiệp** | Chưa có PDF gốc hợp lệ | Chưa có PDF gốc hợp lệ | Chưa có PDF gốc hợp lệ (`a17324` chỉ là HB khuyến học khó khăn/thiên tai) | `MISSING` — không tự gán sang `2754`, `4030`, hay `3034` (`TDKT`). |

---

## 5. Bảng Phân loại 11 Q&A đang gắn `512/QD-DHCNGTVT-CTHSSV`

| Nhóm | UUID (`ma_qa`) | Câu hỏi nguyên văn trong DB | Kết luận đối chiếu & Đề xuất | Văn bản nguồn đúng / Trang, Điều, Khoản | Phạm vi năm học & đối tượng |
|---|---|---|---|---|---|
| **A** | `0075b5f1-8805-4135-bf91-a815185d060f` | Những đối tượng sinh viên nào được miễn 100% học phí theo quy định chế độ chính sách? | **`CAN_SUA`** *(Sai giới hạn `81%`, sai mức khuyết tật, nhầm điều kiện vùng hộ nghèo DTTS)* | `2754/QĐ-ĐHCNGTVT` (Đ3, tr. 2–3); `238/2025/NĐ-CP` (Đ15, tr. 14–15); TB HK1 `2026–2027` (Mục II.1–II.5) | ĐH chính quy & liên thông CQ; phân rõ trước/từ `238/2025` (K1 vs K1–K2 Đ5 NĐ 20/2021). |
| **A** | `1d0f9096-5811-4cf0-8512-84677b17b405` | Con em thương binh, bệnh binh học tại UTT được hưởng chính sách miễn giảm học phí thế nào? | **`CAN_SUA`** *(Sai hoàn toàn mốc `81%` miễn 100% và `21%–81%` giảm 70%)* | `2754/QĐ-ĐHCNGTVT` (Đ3 K1, tr. 2); `238/2025/NĐ-CP` (Đ15 K2, tr. 14); TB HK1 `2026–2027` (Mục II STT 1) | ĐH chính quy (miễn 100%, không phân biệt % KNLĐ; 2 kỳ chính, không áp dụng học lại/hè). |
| **A** | `3a260751-0691-4ad7-ac56-071326596a3c` | Hồ sơ và thời gian nộp hồ sơ xin miễn giảm học phí cho sinh viên UTT như thế nào? | **`CAN_SUA`** *(Sai "Phòng CTHSSV trong vòng 30 ngày"; phải tách 2024 vs 2025–2027)* | `2754` (Đ8 K1–K2, tr. 4 — 2024–2025); `238/2025/NĐ-CP` (Đ18 K3, tr. 17 — 45 ngày làm việc); TB HK1 `2026–2027` | ĐH chính quy, liên thông CQ (bổ sung giấy xác nhận chưa đi làm). |
| **A** | `cc86bb2f-d66d-48c5-b533-c6d4b9dd1a7a` | Sinh viên thuộc hộ nghèo, cận nghèo được hỗ trợ chi phí học tập và học bổng ra sao? | **`TACH_VE` + `CAN_SUA`** *(Sai "giảm 50%–70% HP"; phải giới hạn DTTS / khuyết tật; vế HB doanh nghiệp thiếu nguồn)* | `2754` (Đ3 K4, Đ6, Đ7, tr. 3); `238/2025/NĐ-CP` (Đ15 K7, tr. 14); QĐ `66/2013/QĐ-TTg`; TB HK1 `2026–2027` (Mục III) | ĐH chính quy là DTTS hộ nghèo/cận nghèo (trừ cử tuyển, địa chỉ, LT, VB2) & SV khuyết tật nghèo/cận nghèo. |
| **B** | `22ab2d84-71df-4be4-ba03-455f87f957c3` | Sinh viên có môn học bị điểm F hoặc bị kỷ luật có được xét học bổng khuyến khích học tập không? | **`CAN_SUA`** *(Đúng hướng "Không", nhưng thiếu điều kiện lần 1 phải đạt từ `D+` trở lên và tối thiểu 15 TC)* | `4030/QĐ-ĐHCNGTVT` (Đ2 điểm b, c, e, tr. 3) | ĐH chính quy tập trung (từ HK I `2024–2025`). |
| **B** | `baec2afa-4ffd-43ce-92ed-3cf0b61618ac` | Tiêu chuẩn để sinh viên đạt Học bổng khuyến khích học tập loại Khá tại UTT là gì? | **`CAN_SUA`** *(Ghi sai nguồn `512`; sửa GPA `2,50–3,19`, ĐRL loại Khá trở lên, `>=15` TC, lần 1 `>=D+`, mức `100%`)* | `4030/QĐ-ĐHCNGTVT` (Đ2, Bảng tr. 3–4) | ĐH chính quy tập trung (từ HK I `2024–2025`). |
| **B** | `e00f0bf3-70aa-4128-bb77-7592742da8cc` | Tiêu chuẩn điểm học tập và điểm rèn luyện để đạt Học bổng khuyến khích học tập loại Xuất sắc tại UTT? | **`CAN_SUA`** *(Ghi sai nguồn `512`; thiếu ngưỡng `>=D+` lần 1, `>=15` TC, không kỷ luật, mức `120%` & mục liên thông)* | `4030/QĐ-ĐHCNGTVT` (Đ1, Đ2, Bảng tr. 3–4) | ĐH chính quy & mục riêng ĐH liên thông CQ (`>=3,60`, ĐRL Xuất sắc). |
| **B** | `ef22787d-14cc-49ea-9fce-505134dd2e91` | Tiêu chuẩn điểm học tập và điểm rèn luyện để đạt Học bổng khuyến khích học tập loại Giỏi? | **`CAN_SUA`** *(Ghi sai nguồn `512`; thiếu ngưỡng `>=D+` lần 1, `>=15` TC, mức `110%`)* | `4030/QĐ-ĐHCNGTVT` (Đ2, Bảng tr. 3–4) | ĐH chính quy tập trung (từ HK I `2024–2025`). |
| **B** | `6e15d902-a949-4541-bfd8-6ed22c1e522d` | Trường UTT có chính sách học bổng đầu vào nào dành cho học sinh giỏi quốc gia, quốc tế? | **`THIEU_CAN_CU`** *(MISSING)* | Không có trong `2754`, `4030`, `238/2025`, `3034` | Tân sinh viên diện HSG quốc gia/quốc tế (chờ QĐ chính thức). |
| **B** | `7c2ae4cc-1fa5-4c0f-a237-09c755ba4fa0` | Sinh viên tốt nghiệp loại Giỏi và Xuất sắc tại UTT nhận được chính sách khen thưởng gì? | **`THIEU_CAN_CU`** *(MISSING)* | Cần toàn văn Quy chế CTSV (`2677/QĐ-ĐHCNGTVT` 16/04/2024 chưa thấy bản quy chế đính kèm); `3034` TDKT không quy định SV tốt nghiệp | SV tốt nghiệp ĐH chính quy Giỏi/Xuất sắc. |
| **B** | `a4b694c8-56a9-40b8-a026-7187eaa4d08f` | Thủ khoa và Á khoa kỳ tuyển sinh đại học vào UTT nhận được mức học bổng đầu vào như thế nào? | **`THIEU_CAN_CU`** *(MISSING)* | Không có trong `2754`, `4030`, `238/2025`; `a17324` chỉ xét hoàn cảnh khó khăn/thiên tai | Thủ khoa/Á khoa tuyển sinh ĐH (chờ QĐ chính thức). |

---

## 6. Chi tiết Các Mệnh đề Cần Sửa hoặc Tách Vế

1. **Xóa bỏ triệt để ngưỡng `81%` và `21%–dưới 81%` sai (`0075b5f1`, `1d0f9096`):** Cả `2754` (Điều 3 K1) lẫn `238/2025` (Điều 15 K2) đều miễn **100% học phí** cho con thương binh, con bệnh binh, con người hưởng chính sách như thương binh mà không chia bậc phần trăm suy giảm KNLĐ.
2. **Sửa điều kiện hộ nghèo/cận nghèo & tách vế học bổng doanh nghiệp (`cc86bb2f`):** Loại bỏ hoàn toàn mệnh đề *"hộ nghèo, cận nghèo được giảm 50% đến 70% học phí"*; nêu đúng diện hưởng là **SV dân tộc thiểu số** thuộc hộ nghèo/cận nghèo (miễn 100% HP + HTCPHT theo QĐ `66/2013/QĐ-TTg`, loại trừ cử tuyển/địa chỉ/LT/VB2) và **SV khuyết tật** hộ nghèo/cận nghèo (học bổng & hỗ trợ phương tiện đồ dùng học tập). **Tách vế** *"ưu tiên học bổng tài trợ của doanh nghiệp"* ra khỏi câu miễn giảm học phí/HTCPHT vì `2754`/`238/2025` không quy định.
3. **Sửa địa điểm & tách thời hạn nộp hồ sơ theo mốc năm học (`3a260751`):** Không giữ `"Phòng Công tác HSSV trong vòng 30 ngày"`. Phải phân biệt: (i) khung NĐ `238/2025` Đ18 K3 (**45 ngày làm việc** kể từ ngày nhập học, mẫu Phụ lục III), (ii) thông báo từng kỳ của UTT (ví dụ HK I `2026–2027`: **`07/09–16h 21/09/2026`** bản cứng tại VP Tuyển sinh 54 Triều Khúc Bàn số 3; nộp muộn xét kỳ sau), và (iii) quy định `2754` (2024: hết tháng 10 / hết tháng 3 tại Một cửa).
4. **Cập nhật chuẩn điều kiện xét HBKKHT (`22ab2d84`, `baec2afa`, `e00f0bf3`, `ef22787d`):** Thay viện dẫn `512/QD` bằng **`4030/QĐ-ĐHCNGTVT`**, bổ sung bắt buộc **điểm tất cả học phần lần thi thứ nhất đạt từ `D+` trở lên** (không chỉ tránh điểm `F`), **đăng ký tối thiểu `15` tín chỉ**, **không vi phạm kỷ luật từ Khiển trách trở lên**, nêu đúng định mức `100%` / `110%` / `120%` mức học phí tín chỉ (5 tháng/kỳ) và lưu ý riêng hệ liên thông chính quy.
5. **Cách ly `3` câu chưa có văn bản gốc (`6e15d902`, `7c2ae4cc`, `a4b694c8`):** Không được giữ trạng thái `CON_HIEU_LUC` dưới nguồn `512` hay gán nhầm sang `2754`/`4030`; thiết kế gói sau phải chuyển về `CHO_RA_SOAT` (hoặc tách/gỡ nguồn `512`) cho đến khi có văn bản gốc.

---

## 7. Danh sách Nguồn Chưa Tìm được (`MISSING`)

1. **Toàn văn Quy chế Công tác sinh viên kèm theo Quyết định `2677/QĐ-ĐHCNGTVT` ngày `16/04/2024`** (trang `a13946.html` chỉ có bản tin 2022; trong PDF `2754` chỉ lồng tờ Quyết định 1 trang `2677` mà thiếu nội dung Quy chế đính kèm).
2. **Văn bản/Quy định chính thức của UTT về Học bổng đầu vào (Thủ khoa toàn trường miễn 4 năm, Á khoa/Thủ khoa ngành miễn năm 1, HSG quốc gia/quốc tế)**.
3. **Quy định về xét chọn/ưu tiên Học bổng tài trợ từ doanh nghiệp đối tác cho sinh viên hộ nghèo/cận nghèo hoặc HSG**.
4. **Quyết định sửa đổi/cập nhật thay thế `2754/QĐ-ĐHCNGTVT` năm 2025–2026 (nếu Nhà trường có ban hành QĐ mới thay cho thông báo lẻ theo kỳ)** — hiện mới xác minh qua các Thông báo triển khai trên `utt.edu.vn` dẫn `238/2025/NĐ-CP`.

---

## 8. Đề xuất Tài liệu Đầu tiên Đủ Điều kiện Đăng ký

- **Ứng viên sạch nhất để mở đợt D5b kế tiếp (Khuyến nghị ưu tiên #1):** **`QD_4030_2024_UTT_Hoc_bong_KKHT.pdf` (`4030/QĐ-ĐHCNGTVT`, 6 trang)**.
  - **Lý do:** Là PDF chính thức tải trực tiếp từ `utt.edu.vn/vn/daotao`, có lớp text đầy đủ sạch sẽ (`8.002` ký tự, 6 trang), đóng dấu đỏ cơ quan ban hành, **không bị xung đột chuyển tiếp** bởi `238/2025/NĐ-CP`, và giải quyết dứt điểm **4 Q&A HBKKHT** (`22ab2d84`, `baec2afa`, `e00f0bf3`, `ef22787d`) với 100% mệnh đề kiểm chứng được.
- **Đề xuất gói tiếp theo (nhóm MGHP/HTCPHT):** Đăng ký **cặp tài liệu `238/2025/NĐ-CP` (`ND_238_2025_ND_CP.signed.pdf`, 35 trang) + `2754/QĐ-ĐHCNGTVT` (`QD_2754_2024_UTT_Mien_giam_hoc_phi.pdf`, 9 trang — lưu ý tách/ghi chú phần Quyết định `2677` lồng ở trang 1, 6, 7)** cùng **bản chuẩn hóa thông báo triển khai Kỳ I `2026–2027`** từ `utt_2026_2027_hk1__d2ba7...docx` để bảo đảm khi sửa `0075b5f1`, `1d0f9096`, `3a260751`, `cc86bb2f` không phát sinh câu trả lời viện dẫn nhầm NĐ `81/2021` hay thời hạn nộp 2024 cho sinh viên năm `2026–2027`.
- *Lưu ý đối với Thông báo `.docx`/`.doc` (`a17323`, `a16917`, `a17024`, `a17324`):* Cần chính sách xử lý nguồn `.docx` chính thức từ Chủ dự án (không chuyển đổi giả thành PDF gốc rồi khai báo là PDF gốc).

---

## 9. Mô phỏng Tác động & Thiết kế Bảo vệ Dữ liệu / Targeted Undo (Chỉ ở mức Thiết kế)

- **Dự báo tác động trên tập 11 Q&A gắn `512` (không suy đoán ngoài chứng cứ):**
  - **Nếu nạp `4030/QĐ-ĐHCNGTVT`:** Sửa & xác minh được **`4/11`** câu (`22ab2d84`, `baec2afa`, `e00f0bf3`, `ef22787d`).
  - **Nếu nạp thêm `2754/QĐ-ĐHCNGTVT` + `238/2025/NĐ-CP` (kèm mốc `2026–2027`):** Sửa & xác minh thêm **`3/11`** câu trọn vẹn (`0075b5f1`, `1d0f9096`, `3a260751`) + **`1/11`** câu sau khi **`TACH_VE`** loại bỏ mệnh đề học bổng doanh nghiệp (`cc86bb2f`), tổng cộng tối đa **`8/11`** câu có thể phục vụ hợp lệ (hiện tại 11 câu này đang bị chặn hoàn toàn dưới `DB_ONLY` do `512` chưa có PDF gốc).
  - **Vẫn thiếu nguồn (`3/11` câu):** `6e15d902`, `7c2ae4cc`, `a4b694c8` **bắt buộc phải chuyển `CHO_RA_SOAT`** (không để `CON_HIEU_LUC` mồ côi nguồn).
- **Thiết kế Quy trình Triển khai & Targeted Undo cho đợt sau (chỉ kích hoạt khi có phê duyệt mới):**
  1. **Sao lưu & cô lập:** Tạo dump `pg_dump -Fc` mới trước mọi DDL/DML; mọi thử nghiệm nạp đoạn văn bản, đăng ký `tep_tai_lieu`, sửa `cau_tra_loi` & chuyển liên kết `hoi_dap_nguon` phải chạy thử trên PostgreSQL cô lập `5438` trước.
  2. **Tách pha DBA Gate & Trusted Runner:** Cập nhật RBAC `utt_migrator` + `audit_ops` theo đúng phạm vi mới (bổ sung bảng/cột cho phép: đăng ký `tai_lieu`/`phien_ban_tai_lieu`/`doan_tai_lieu`/`tep_tai_lieu` mới, sửa đúng danh sách `ma_qa` được duyệt và cập nhật/thay thế đúng `hoi_dap_nguon` từ `512` sang `4030`/`2754`/`238`), khóa chặt `approved_releases` + chữ ký RSA-2048 từ khóa ngoài repo.
  3. **Targeted Undo theo `run_id`:** Lưu ảnh chụp pre-image (`kho_hoi_dap` + `hoi_dap_nguon` của 11 UUID + ID các bản ghi mới trong `tai_lieu`/`phien_ban_tai_lieu`/`doan_tai_lieu`/`tep_tai_lieu`) vào `audit_ops` để có thể hoàn nguyên chính xác từng dòng theo `run_id` mà không ảnh hưởng dữ liệu hội thoại hay các Q&A khác.

---

## 10. Xác nhận Toàn bộ Bất biến Staging (Đọc trực tiếp sau hoàn tất thu thập)

Kiểm tra READ-ONLY trên PostgreSQL Staging `127.0.0.1:5435` (`utt_ai_assistant_staging`, `system_identifier = 7714358299993459420`) ngay trước khi kết thúc phiên:

- `kho_hoi_dap`: **`150`** (`128 CON_HIEU_LUC / 22 CHO_RA_SOAT`)
- `hoi_dap_nguon`: **`175`** (trong đó `512/QD-DHCNGTVT-CTHSSV` giữ nguyên `11` liên kết, chưa gỡ/đổi)
- `tep_tai_lieu`: **`1`** (chỉ `1710/QĐ-ĐHCNGTVT`)
- `du_lieu/` vận hành: chỉ chứa duy nhất PDF gốc `QUYET_DINH_1710_QD_DHCNGTVT.pdf` (`1,021,476` bytes, SHA-256 `1e478b5b1f01365b5560d0fa93af31f71e72e2d1219a5cc95c81828aca802bab`)
- `audit_ops`: **`5 approved_releases / 5 consumed_approvals / 5 audit_runs / 5 audit_events / 1 audit_created_files`**
- `STT 52` (`e26da540-1606-4030-bde2-1269a3b7f8dc`): **`CHO_RA_SOAT`**, `2` liên kết
- `STT 91` (`07185dd2-2d22-4869-91a7-ac3b06b21355`): **`CHO_RA_SOAT`**, `0` liên kết
- Bảng hội thoại: **`10984 phien_hoi_thoai / 22470 tin_nhan / 6111 trich_dan_tin_nhan`**
- Backend Staging `8001` giữ nguyên trạng thái `DB_ONLY`; LLM/FAISS vẫn tắt; Docker `5433` và Production `5432` không bị tác động.

---

**DỪNG TẠI ĐÂY — Chờ Chủ dự án xem xét báo cáo và ban hành quyết định phê duyệt riêng trước khi thực hiện bất kỳ bước nạp nguồn hay sửa đổi dữ liệu tri thức nào.**
