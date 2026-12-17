# PHA 2C-D5c — BÁO CÁO RÀ SOÁT 11 Q&A NGUỒN 512 & LẬP DANH MỤC ƯU TIÊN 28 TÀI LIỆU THIẾU PDF GỐC (READ-ONLY)

## 1. XÁC MINH TIỀN ĐIỀU KIỆN & BASELINE STAGING `5435` (PRECONDITION)

Truy vấn thực hiện 100% READ-ONLY qua tài khoản ít quyền **`utt_app_runtime`** với giao dịch **`SET TRANSACTION READ ONLY`** trên PostgreSQL Staging `127.0.0.1:5435` (`utt_ai_assistant_staging`); tuyệt đối không sử dụng `utt_dba_breakglass`, `utt_migrator`, hay `postgres`.

| Hạng mục kiểm tra | Kỳ vọng Baseline sau D5b-2 | Kết quả đo thực tế | Trạng thái |
|---|---|---|---|
| `SELECT system_identifier FROM pg_control_system();` | `7714358299993459420` | `7714358299993459420` | **PASS** |
| `public.kho_hoi_dap` (`tổng / CON_HIEU_LUC / CHO_RA_SOAT`) | `150 (128 / 22)` | `(150, 128, 22)` | **PASS** |
| `public.tai_lieu` / `public.tep_tai_lieu` / `public.hoi_dap_nguon` | `30` / `2` / `183` | `30` / `2` / `183` | **PASS** |
| `tep_tai_lieu` hợp lệ | `1710` và `4030` | `1710/QĐ-ĐHCNGTVT` (`1.021.476` B, SHA-256 `1e478b5b1f01365b5560d0fa93af31f71e72e2d1219a5cc95c81828aca802bab`) & `4030/QĐ-ĐHCNGTVT` (`1.654.160` B, SHA-256 `b226d05c74ae4df10888d4fe1a9e3d031e52afd86babee74e8dc1700b1b9856a`) | **PASS** |
| Liên kết trong `hoi_dap_nguon` | `12` liên kết `4030`, `7` liên kết `512` | `4030/QĐ-ĐHCNGTVT`: **`12`** (`4` Q&A); `512/QD-DHCNGTVT-CTHSSV`: **`7`** (`7` Q&A); `1710/QĐ-ĐHCNGTVT`: `44` (`16` Q&A); `27` tài liệu thiếu PDF còn lại: `120` (`120` Q&A); `0` liên kết mồ côi `tai_lieu_id IS NULL`; `3` Q&A `CHO_RA_SOAT` có `0` liên kết | **PASS (kèm đính chính nhãn)** |
| `STT 52` (`e26da540-1606-4030-bde2-1269a3b7f8dc`) | `('CHO_RA_SOAT', 2)` | `('CHO_RA_SOAT', 2)` | **PASS** |
| `STT 91` (`07185dd2-2d22-4869-91a7-ac3b06b21355`) | `('CHO_RA_SOAT', 0)` | `('CHO_RA_SOAT', 0)` | **PASS** |
| Bảng hội thoại (`phien_hoi_thoai / tin_nhan / trich_dan_tin_nhan`) | `10984 / 22470 / 6111` | `(10984, 22470, 6111)` | **PASS** |
| `D:\UTT  CHATBOX\du_lieu\*.pdf` | Chỉ 2 tệp `1710` & `4030` | Đúng 2 tệp: `QUYET_DINH_1710_QD_DHCNGTVT.pdf` (`1.021.476` B), `QUYET_DINH_4030_QD_DHCNGTVT.pdf` (`1.654.160` B) | **PASS** |
| HTTP `127.0.0.1:8001/`, `/openapi.json`, `127.0.0.1:5174/` | `HTTP 200` | Cả 3 endpoint đều trả `HTTP 200` | **PASS** |
| `audit_ops.*` (`6/6/6/6/2/16`) | `6/6/6/6/2/16` | `utt_app_runtime` nhận `ERROR: permission denied for schema audit_ops` (thiết kế tách quyền least-privilege); đối chiếu gián tiếp qua báo cáo D5b-2 đã ký nghiệm thu `6/6/6/6/2/16` | **CHƯA TRỰC TIẾP ĐỌC DO PHÂN QUYỀN READ-ONLY** |

### Đính chính kỹ thuật quan trọng sau D5b-2
- Trong lệnh thực thi và báo cáo `PHA2C-D5B2-APPLY-4030-STAGING-REPORT.md` (mục 4.1), `7` liên kết `512` còn lại từng được ghi nhãn là `"7 liên kết 512 nhóm B"`.
- **Thực tế truy vấn trực tiếp trên Staging `5435`:** `7` liên kết `512/QD-DHCNGTVT-CTHSSV` hiện còn gồm **`4` liên kết thuộc Nhóm A** (`0075b5f1`, `1d0f9096`, `3a260751`, `cc86bb2f`) và **`3` liên kết thuộc Nhóm B** (`6e15d902`, `7c2ae4cc`, `a4b694c8`). Còn **`4` UUID thuộc mảng HBKKHT của Nhóm B** (`22ab2d84`, `baec2afa`, `e00f0bf3`, `ef22787d`) đã được D5b-2 cập nhật nội dung và chuyển toàn bộ sang **`4030/QĐ-ĐHCNGTVT`** (`3` liên kết/UUID = `12` liên kết `4030`).

---

## 2. PHẦN A — RÀ SOÁT NGUYÊN VĂN 11 Q&A NGUỒN `512` (MỤC 6.3, 6.4, 7 & 15.3 RUNBOOK)

### 2.1. Tổng hợp Phân loại 11 UUID & Tách bạch 11 Nhóm Chính sách (Mục 15.3)

11 nhóm chính sách tách bạch độc lập theo Mục 15.3: `(1) Miễn học phí`, `(2) Giảm học phí`, `(3) Hỗ trợ chi phí học tập`, `(4) HBKKHT`, `(5) Học bổng đầu vào`, `(6) Học bổng doanh nghiệp/tài trợ`, `(7) Học bổng Thủ khoa/Á khoa`, `(8) Khen thưởng tốt nghiệp`, `(9) Hộ nghèo/cận nghèo`, `(10) Thương binh/bệnh binh`, `(11) Sinh viên khuyết tật`.

*(Ghi chú cột STT: `STT JSON` là vị trí 1-based trong `du_lieu/kho_hoi_dap.json["danh_sach_qa"]` — khớp chuẩn với `STT 52`, `STT 91`; `STT DB` là `row_number() OVER (ORDER BY thoi_gian_tao, ma_qa)`.)*

| Nhóm | UUID (`ma_qa`) | STT JSON / STT DB | Trạng thái DB | Nguồn hiện tại trong `hoi_dap_nguon` | Nhóm chính sách Mục 15.3 liên quan | Nhãn phân loại (Mục 7.3) |
|---|---|---|---|---|---|---|
| **A** | `0075b5f1-8805-4135-bf91-a815185d060f` | `56` / `4` | `CON_HIEU_LUC` | `512/QD-DHCNGTVT-CTHSSV` (`1` link, đoạn `39024188` tr.2) | `(1) Miễn học phí`, `(9) Hộ nghèo/cận nghèo`, `(10) Thương binh/bệnh binh`, `(11) Sinh viên khuyết tật` | **`CAN_SUA`** + **`CAN_XAC_MINH_THEM`** *(chuyển tiếp `2754` → `238/2025`)* |
| **A** | `1d0f9096-5811-4cf0-8512-84677b17b405` | `11` / `19` | `CON_HIEU_LUC` | `512/QD-DHCNGTVT-CTHSSV` (`1` link, đoạn `39024188` tr.2) | `(1) Miễn học phí`, `(10) Thương binh/bệnh binh` *(câu cũ nhầm sang `(2) Giảm học phí 70%`)* | **`CAN_SUA`** + **`CAN_XAC_MINH_THEM`** *(cần xác nhận QĐ thay thế `2754` & phạm vi `học lại/hè`)* |
| **A** | `3a260751-0691-4ad7-ac56-071326596a3c` | `30` / `46` | `CON_HIEU_LUC` | `512/QD-DHCNGTVT-CTHSSV` (`1` link, `doan_id = NULL`) | `(1) Miễn học phí`, `(2) Giảm học phí` *(tách riêng thời hạn/hồ sơ với `(3) HTCPHT`)* | **`CAN_SUA`** + **`CAN_XAC_MINH_THEM`** *(mâu thuẫn hạn/kênh nộp `238/2025` Đ18 K3 vs Thông báo UTT)* |
| **A** | `cc86bb2f-d66d-48c5-b533-c6d4b9dd1a7a` | `89` / `121` | `CON_HIEU_LUC` | `512/QD-DHCNGTVT-CTHSSV` (`1` link, đoạn `39024188` tr.2) | `(1) Miễn học phí`, `(3) Hỗ trợ chi phí học tập`, `(6) Học bổng doanh nghiệp/tài trợ`, `(9) Hộ nghèo/cận nghèo`, `(11) Sinh viên khuyết tật` *(TUYỆT ĐỐI KHÔNG dùng `4030`)* | **`TACH_VE`** + **`CAN_SUA`** *(vế HP/HTCPHT/SVKT)* + **`THIEU_CAN_CU`** *(vế HB doanh nghiệp)* |
| **B** | `22ab2d84-71df-4be4-ba03-455f87f957c3` | `78` / `25` | `CON_HIEU_LUC` | `4030/QĐ-ĐHCNGTVT` (`3` links: tr.3, 4, 6; đã cập nhật D5b-2) | `(4) HBKKHT` | **`GIU_NGUYEN`** |
| **B** | `baec2afa-4ffd-43ce-92ed-3cf0b61618ac` | `123` / `112` | `CON_HIEU_LUC` | `4030/QĐ-ĐHCNGTVT` (`3` links: tr.3, 4, 6; đã cập nhật D5b-2) | `(4) HBKKHT` | **`GIU_NGUYEN`** |
| **B** | `e00f0bf3-70aa-4128-bb77-7592742da8cc` | `122` / `130` | `CON_HIEU_LUC` | `4030/QĐ-ĐHCNGTVT` (`3` links: tr.3, 4, 6; đã cập nhật D5b-2) | `(4) HBKKHT` | **`GIU_NGUYEN`** |
| **B** | `ef22787d-14cc-49ea-9fce-505134dd2e91` | `121` / `141` | `CON_HIEU_LUC` | `4030/QĐ-ĐHCNGTVT` (`3` links: tr.3, 4, 6; đã cập nhật D5b-2) | `(4) HBKKHT` | **`GIU_NGUYEN`** |
| **B** | `6e15d902-a949-4541-bfd8-6ed22c1e522d` | `126` / `74` | `CON_HIEU_LUC` | `512/QD-DHCNGTVT-CTHSSV` (`1` link, `doan_id = NULL`) | `(5) Học bổng đầu vào`, `(6) Học bổng doanh nghiệp/tài trợ` | **`THIEU_CAN_CU`** + **`TACH_VE`** *(tách 2 loại HB khi có nguồn)* |
| **B** | `7c2ae4cc-1fa5-4c0f-a237-09c755ba4fa0` | `90` / `81` | `CON_HIEU_LUC` | `512/QD-DHCNGTVT-CTHSSV` (`1` link, `doan_id = NULL`) | `(8) Khen thưởng tốt nghiệp` | **`THIEU_CAN_CU`** |
| **B** | `a4b694c8-56a9-40b8-a026-7187eaa4d08f` | `113` / `100` | `CON_HIEU_LUC` | `512/QD-DHCNGTVT-CTHSSV` (`1` link, `doan_id = NULL`) | `(5) Học bổng đầu vào`, `(7) Học bổng Thủ khoa/Á khoa` | **`THIEU_CAN_CU`** |

### 2.2. Đối chiếu Hiệu lực & Chuyển tiếp theo Năm học cho Nhóm A (`2024–2025`, `2025–2026`, `2026–2027`)

Chứng cứ từ thư mục cách ly `D:\UTT  CHATBOX\du_lieu_cach_ly\pha2c_d5b1a\` (gồm `QD_2754_2024_UTT_Mien_giam_hoc_phi.pdf`, bản scan ký số `ND_238_2025_ND_CP.signed.pdf`, `chinhphu_81_2021__81.signed.pdf`, `chinhphu_97_2023__97-cp.signed.pdf`, và các Thông báo UTT `a16498`, `a17024`, `a16917`, `a17323`):

1. **Năm học `2024–2025` (nền NĐ `81/2021/NĐ-CP` + NĐ `97/2023/NĐ-CP` + QĐ `2754/QĐ-ĐHCNGTVT`):**
   - QĐ `2754/QĐ-ĐHCNGTVT` (16/04/2024, hiệu lực từ HK I `2024–2025`, căn cứ `81/2021`, `97/2023`, TTLT `42/2013`, QĐ `66/2013/QĐ-TTg`, TTLT `35/2014`).
   - Điều 3 K2 mới nêu đối tượng thuộc **Khoản 1 Điều 5** NĐ `20/2021/NĐ-CP` (mồ côi không nguồn nuôi dưỡng, không quá 22 tuổi).
   - Điều 8 K2 quy định nộp từ **đầu năm học đến hết tháng 10 (HK I)** và **đầu tháng 02 đến hết tháng 3 (HK II)** tại **Văn phòng Một cửa các Cơ sở đào tạo**; *"không chịu trách nhiệm hoàn trả học phí cho những sinh viên không nộp hồ sơ theo đúng thời gian quy định"*. Mẫu 01/02/03 dẫn NĐ `81/2021` và ghi `Xác nhận của Khoa/Viện quản lý`.
2. **Năm học `2025–2026` (nền NĐ `238/2025/NĐ-CP` + Thông báo HK I `a16498`/`a17024` & HK II `a16917`):**
   - NĐ `238/2025/NĐ-CP` ban hành và có hiệu lực kể từ **`03/09/2025`**, **thay thế toàn bộ** NĐ `81/2021/NĐ-CP` và NĐ `97/2023/NĐ-CP` (Điều 29 K1, tr. 28). Điều khoản chuyển tiếp duy nhất tại **Điều 28 K4 (tr. 28)** chỉ áp dụng cho một số chuyên ngành y tế đặc thù (Lao, Phong, Tâm thần, Giám định pháp Y, Pháp y tâm thần, Giải phẫu bệnh) — **không có điều khoản chuyển tiếp chung** cho đối tượng SV đại học thông thường.
   - Thông báo triển khai thực tế của UTT (`a16498` ngày `12/09/2025`, `a17024` thu `09/09–22/09/2025`, `a16917` HK II thu `02/03–09/03/2026`) đã **đổi mẫu đơn sang căn cứ NĐ `238/2025/NĐ-CP`**, mở rộng STT 5 theo Điều 15 K4 NĐ `238/2025` sang **Khoản 1 và Khoản 2 Điều 5** NĐ `20/2021/NĐ-CP` (trong NĐ `238/2025` ghi rõ điều kiện *"đang học giáo dục đại học văn bằng thứ nhất"*), và chuyển nơi nhận bản cứng về **VP Tuyển sinh, 54 Triều Khúc, Thanh Xuân, Hà Nội (Bàn số 3)** với mẫu đơn ghi `Xác nhận của Phòng Đào tạo`.
   - Chính sách HTCPHT cho SV ĐH DTTS hộ nghèo/cận nghèo tiếp tục dẫn **QĐ `66/2013/QĐ-TTg`** (vì Điều 17 NĐ `238/2025` tr. 16 chỉ điều chỉnh mầm non/phổ thông/GDTX).
3. **Năm học `2026–2027` (nền NĐ `238/2025/NĐ-CP` + Thông báo Kỳ I `a17323`):**
   - Thông báo Kỳ I `2026–2027` (`a17323`, thu **`07/09/2026 – 16h 21/09/2026`** tại VP Tuyển sinh Bàn số 3) giữ căn cứ `238/2025/NĐ-CP` và `QĐ 66/2013/QĐ-TTg`, cập nhật một phần hồ sơ theo mô hình chính quyền 2 cấp (`UBND xã, phường, đặc khu trực thuộc cấp tỉnh` tại STT 5 và xác nhận thường trú tại STT 6), nhưng vẫn giữ câu chữ cũ `UBND cấp huyện` (STT 2) và `sổ hộ khẩu` (STT 4), dù Điều 28 K3 NĐ `238/2025` miễn nộp giấy tờ nếu dữ liệu đã có trong CSDL quốc gia về dân cư.
4. **Điểm `CAN_XAC_MINH_THEM` bắt buộc ghi rõ cho Nhóm A:**
   - UTT **chưa có Quyết định PDF chính thức** sửa đổi/thay thế `2754/QĐ-ĐHCNGTVT` (2024).
   - Có **mâu thuẫn quy trình giữa khung NĐ `238/2025` Điều 18 K3 (tr. 17) với Thông báo UTT `2025–2027` (`a17323`, `a16917`, `a17024`)**: Nghị định cho phép **`45 ngày làm việc`** kể từ ngày nhập học, nộp qua **`3 kênh` (trực tiếp / bưu điện / Cổng DVCQG)** và nộp muộn được **xem xét hưởng kể từ thời điểm nộp hồ sơ**; trong khi Thông báo UTT ấn định thu **bản cứng** trong **~10 ngày làm việc** tại Bàn số 3 và ghi *"nếu nộp muộn hơn thời hạn quy định thì hồ sơ của sinh viên sẽ được dùng để xét chế độ trong kỳ học tiếp theo"*.
   - Ngoài ra, các Thông báo `2025–2027` thu được là `.docx`/HTML (không phải PDF ký đóng dấu theo Mục 15.1), và `ND_238_2025_ND_CP.signed.pdf` là PDF scan 35 trang chưa có lớp text OCR trong `_extracted/`. Tuyệt đối không áp thời hạn năm học cũ sang năm học mới.

### 2.3. Rà soát chi tiết từng UUID — Nhóm A (4 UUID)

#### A1. `0075b5f1-8805-4135-bf91-a815185d060f` — STT JSON `56` (`STT DB = 4`)
- **Trạng thái hiện tại:** `CON_HIEU_LUC` | `DA_XAC_MINH` | `CONG_KHAI` | `dieu_khoan = Điều 8`, `so_trang = 2`.
- **Câu hỏi nguyên văn:** *"Những đối tượng sinh viên nào được miễn 100% học phí theo quy định chế độ chính sách?"*
- **Câu trả lời nguyên văn trong DB:** *"Theo Điều 8 Quy định 512/QD-DHCNGTVT-CTHSSV, sinh viên được miễn 100% học phí gồm: 1) Con liệt sĩ; con thương binh, con bệnh binh suy giảm KNLĐ từ 81% trở lên; 2) Sinh viên khuyết tật nặng hoặc đặc biệt nặng; 3) Sinh viên dân tộc thiểu số thuộc hộ nghèo/cận nghèo tại vùng có điều kiện KTXH đặc biệt khó khăn."*
- **Tóm tắt từng mệnh đề & đối chiếu sai lệch:**
  - *Mệnh đề 1 (viện dẫn nguồn):* Viện dẫn `Điều 8 Quy định 512/QD-DHCNGTVT-CTHSSV` → **SAI NGUỒN** (`512` không khớp văn bản thật UTT; đoạn `39024188` trong DB là bản tóm tắt sai nội dung, thiếu PDF gốc).
  - *Mệnh đề 2 (người có công / thương binh / bệnh binh):* Thu hẹp thành `con thương binh, con bệnh binh suy giảm KNLĐ từ 81% trở lên` → **SAI NGHIÊM TRỌNG**. Theo `2754` Đ3 K1 (tr. 2–3), `238/2025` Đ15 K2 (tr. 14) và Thông báo `a17323` Mục II STT 1, con thương binh, con bệnh binh, con người hưởng chính sách như thương binh được miễn 100% **không phân biệt tỷ lệ % KNLĐ**, cùng các diện người có công khác (con người HĐCM trước/từ 01/01/1945, con AHLĐ/AHLLVTND, con người nhiễm chất độc hóa học...).
  - *Mệnh đề 3 (khuyết tật):* Thu hẹp thành `khuyết tật nặng hoặc đặc biệt nặng` → **SAI**. `2754` Đ3 K3, `238/2025` Đ15 K3 và `a17323` STT 2 đều ghi `Sinh viên khuyết tật` nói chung.
  - *Mệnh đề 4 (DTTS hộ nghèo/cận nghèo):* Gộp sai thành `dân tộc thiểu số thuộc hộ nghèo/cận nghèo tại vùng có điều kiện KTXH đặc biệt khó khăn` → **TRỘN SAI 2 NHÓM ĐỘC LẬP**. Cả `2754` Đ3 K4–K5, `238/2025` Đ15 K7 & K10 và `a17323` STT 3–4 đều tách rõ: (a) SV DTTS có cha/mẹ (hoặc ông/bà nếu ở với ông/bà) thuộc hộ nghèo hoặc hộ cận nghèo (không bắt buộc vùng ĐBKK), và (b) SV DTTS rất ít người (16 dân tộc) ở vùng có ĐK KT-XH khó khăn hoặc ĐBKK.
  - *Bỏ sót nhóm bảo trợ xã hội:* Chưa nêu nhóm SV 16–22 tuổi hưởng trợ cấp xã hội hàng tháng theo Đ5 NĐ `20/2021/NĐ-CP` (2024–2025: K1 Đ5 theo `2754` Đ3 K2; từ 2025–2026: K1 & K2 Đ5, ĐH văn bằng thứ nhất theo `238/2025` Đ15 K4 & `a17323` STT 5).
- **Liên kết `hoi_dap_nguon` hiện tại:** `1` liên kết (`47a7270d-7fa3-4d3b-ad29-c40dda5d544f`) → `512/QD-DHCNGTVT-CTHSSV`, `doan_id = 39024188-ec70-4e45-8479-e9793331391b` (tr. 2).
- **Phân tách chính sách & Hiệu lực:** Nhóm `(1) Miễn học phí` (liên quan đối tượng `(9)`, `(10)`, `(11)`). Phải ghi rõ áp dụng 2 kỳ chính, học phần chính (không áp dụng học lại/hè, tối đa 10 tháng/năm theo Đ19 K9 `238/2025`) và tách chuyển tiếp `2754` (2024–2025) vs `238/2025` (2025–2027).
- **Nhãn phân loại:** **`CAN_SUA`** + **`CAN_XAC_MINH_THEM`**.

#### A2. `1d0f9096-5811-4cf0-8512-84677b17b405` — STT JSON `11` (`STT DB = 19`)
- **Trạng thái hiện tại:** `CON_HIEU_LUC` | `DA_XAC_MINH` | `CONG_KHAI` | `dieu_khoan = Điều 8`, `so_trang = 2`.
- **Câu hỏi nguyên văn:** *"Con em thương binh, bệnh binh học tại UTT được hưởng chính sách miễn giảm học phí thế nào?"*
- **Câu trả lời nguyên văn trong DB:** *"Theo Điều 8 Quy định 512/QD-DHCNGTVT-CTHSSV, con thương binh hoặc bệnh binh suy giảm KNLĐ từ 81% trở lên được miễn 100% học phí; con thương binh, bệnh binh suy giảm KNLĐ từ 21% đến dưới 81% được giảm 70% học phí theo quy định chính sách của Nhà nước."*
- **Tóm tắt từng mệnh đề & đối chiếu sai lệch:**
  - *Mệnh đề 1:* Viện dẫn `Điều 8 Quy định 512/QD-DHCNGTVT-CTHSSV` → **SAI NGUỒN**.
  - *Mệnh đề 2 & 3:* Đặt ngưỡng `>= 81%` miễn 100% và `21%–dưới 81%` giảm 70% → **SAI HOÀN TOÀN**. Theo `2754` Đ3 K1 (tr. 2), `238/2025` Đ15 K2 (tr. 14) và `a17323` STT 1, con thương binh, con bệnh binh, con người hưởng chính sách như thương binh đều được **miễn 100% học phí** (không chia tỷ lệ % KNLĐ; tỷ lệ giảm `70%` trong `2754` Đ4 / `238/2025` Đ16 K1c là dành cho SV DTTS ở thôn/bản ĐBKK, xã KV III, xã bãi ngang).
- **Liên kết `hoi_dap_nguon` hiện tại:** `1` liên kết (`4abfe8af-04c1-4264-a35e-b9aadaf9de7d`) → `512/QD-DHCNGTVT-CTHSSV`, `doan_id = 39024188-ec70-4e45-8479-e9793331391b` (tr. 2).
- **Phân tách chính sách & Hiệu lực:** Thuộc `(1) Miễn học phí` & `(10) Thương binh/bệnh binh` (tách khỏi `(2) Giảm học phí 70%`). Mức miễn 100% thống nhất qua `2024–2027`, nhưng cần làm rõ nền pháp lý chuyển tiếp (`81/2021` + `2754` → `238/2025`) và giới hạn không áp dụng cho học lại/kỳ hè/học kỳ dự thính.
- **Nhãn phân loại:** **`CAN_SUA`** + **`CAN_XAC_MINH_THEM`** *(xác nhận QĐ cập nhật `2754` và phạm vi học lại/hè)*.

#### A3. `3a260751-0691-4ad7-ac56-071326596a3c` — STT JSON `30` (`STT DB = 46`)
- **Trạng thái hiện tại:** `CON_HIEU_LUC` | `DA_XAC_MINH` | `CONG_KHAI` | `dieu_khoan = Điều 8`, `so_trang = 2`.
- **Câu hỏi nguyên văn:** *"Hồ sơ và thời gian nộp hồ sơ xin miễn giảm học phí cho sinh viên UTT như thế nào?"*
- **Câu trả lời nguyên văn trong DB:** *"Hồ sơ gồm: Đơn xin miễn giảm học phí (theo mẫu) và Bản sao công chứng giấy tờ minh chứng diện chính sách (thẻ thương binh, giấy chứng nhận hộ nghèo...). Sinh viên nộp về Phòng Công tác HSSV trong vòng 30 ngày kể từ ngày bắt đầu học kỳ mới."*
- **Tóm tắt từng mệnh đề & đối chiếu sai lệch:**
  - *Mệnh đề 1 (hồ sơ):* Nêu chung chung, thiếu giấy khai sinh chứng thực (bắt buộc cho đa số diện thân nhân/DTTS), thiếu giấy xác nhận chưa đi làm với SV liên thông CQ, thiếu quy định nộp 1 lần cả khóa (trừ hộ nghèo/cận nghèo nộp bổ sung đầu năm theo Đ9 K2 `2754` / Đ18 K7 `238/2025` / Lưu ý `a17323`).
  - *Mệnh đề 2 (nơi nộp & thời hạn):* Ghi `"Phòng Công tác HSSV trong vòng 30 ngày kể từ ngày bắt đầu học kỳ mới"` → **SAI HOÀN TOÀN** cả theo `2754` (`2024–2025`: đầu năm đến hết tháng 10 / đầu tháng 2 đến hết tháng 3 tại **Văn phòng Một cửa các Cơ sở đào tạo**), theo khung `238/2025` Đ18 K3 (`45 ngày làm việc` kể từ ngày nhập học, trực tiếp/bưu điện/DVCQG, nộp muộn xét từ thời điểm nộp), và theo Thông báo UTT thực tế (`2025–2026` HK1 `09/09–18/09` & `09/09–22/09/2025`, HK2 `02/03–09/03/2026`; `2026–2027` HK1 `07/09/2026–16h 21/09/2026` tại **VP Tuyển sinh, 54 Triều Khúc, Bàn số 3**, nộp muộn chuyển kỳ sau).
- **Liên kết `hoi_dap_nguon` hiện tại:** `1` liên kết (`6d524316-d3c2-4154-a2d5-ff0bba304329`) → `512/QD-DHCNGTVT-CTHSSV`, **`doan_id = NULL`**.
- **Phân tách chính sách & Hiệu lực:** Nhóm `(1) Miễn học phí` & `(2) Giảm học phí` (tách riêng hồ sơ/mẫu đơn với `(3) HTCPHT`). Tuyệt đối không dùng hạn `2024–2025` cho `2025–2027`.
- **Nhãn phân loại:** **`CAN_SUA`** + **`CAN_XAC_MINH_THEM`** *(xác minh PDF chính thức thông báo kỳ hiện hành & giải quyết mâu thuẫn kênh/hạn nộp giữa Đ18 K3 `238/2025` và thông báo Bàn số 3)*.

#### A4. `cc86bb2f-d66d-48c5-b533-c6d4b9dd1a7a` — STT JSON `89` (`STT DB = 121`) *(CÂU HỖN HỢP BẮT BUỘC TÁCH VẾ)*
- **Trạng thái hiện tại:** `CON_HIEU_LUC` | `DA_XAC_MINH` | `CONG_KHAI` | `dieu_khoan = Điều 8`, `so_trang = 2`.
- **Câu hỏi nguyên văn:** *"Sinh viên thuộc hộ nghèo, cận nghèo được hỗ trợ chi phí học tập và học bổng ra sao?"*
- **Câu trả lời nguyên văn trong DB:** *"Sinh viên thuộc hộ nghèo, cận nghèo theo chuẩn nghèo quốc gia được giảm 50% đến 70% học phí, được cấp tiền hỗ trợ chi phí học tập theo Quyết định 66/2013/QĐ-TTg của Thủ tướng Chính phủ và được ưu tiên xét cấp các gói học bổng tài trợ của doanh nghiệp hợp tác với UTT."*
- **Tách rõ từng vế (TUYỆT ĐỐI KHÔNG dùng `4030` cho vế học phí / hỗ trợ):**
  - **Vế 1 — Học phí cho hộ nghèo/cận nghèo:** `"giảm 50% đến 70% học phí"` → **SAI HOÀN TOÀN**. Không có mức giảm 50%–70% đại trà cho mọi SV hộ nghèo/cận nghèo. Theo `2754` Đ3 K4, `238/2025` Đ15 K7 và `a17323` STT 3, chỉ **SV là người dân tộc thiểu số** có cha/mẹ (hoặc ông/bà nếu ở với ông/bà) thuộc hộ nghèo/cận nghèo mới được **miễn 100% học phí**.
  - **Vế 2 — Hỗ trợ chi phí học tập (HTCPHT) & hỗ trợ phương tiện học tập:** `"cấp tiền hỗ trợ chi phí học tập theo QĐ 66/2013/QĐ-TTg"` → **THIẾU ĐIỀU KIỆN ĐỐI TƯỢNG BẮT BUỘC**. Theo `2754` Đ2 & Đ6 và `a17323` Mục III.1, HTCPHT theo `QĐ 66/2013/QĐ-TTg` chỉ áp dụng cho **SV là người dân tộc thiểu số thuộc hộ nghèo/cận nghèo** học ĐH chính quy và **không áp dụng** cho SV cử tuyển, đối tượng chính sách được xét tuyển, đào tạo theo địa chỉ, liên thông và văn bằng hai. Còn **SV khuyết tật thuộc hộ nghèo/cận nghèo** thuộc diện **chính sách học bổng và hỗ trợ phương tiện, đồ dùng học tập** (`2754` Đ2 & Đ7, TTLT `42/2013`, `a17323` Mục III.2).
  - **Vế 3 — Học bổng tài trợ của doanh nghiệp:** `"ưu tiên xét cấp các gói học bổng tài trợ của doanh nghiệp hợp tác với UTT"` → **`THIEU_CAN_CU`**. Không có trong `2754`, `238/2025`, `66/2013/QĐ-TTg` hay `4030`; thông báo `a17324` (`07/09/2026`) chỉ xét học bổng khuyến học khai giảng `2026–2027` cho SV nghèo/thiên tai bão lũ. Phải tách hẳn thành Q&A/mệnh đề riêng.
- **Liên kết `hoi_dap_nguon` hiện tại:** `1` liên kết (`89370055-1a3a-4537-90d5-71cf5284bad7`) → `512/QD-DHCNGTVT-CTHSSV`, `doan_id = 39024188-ec70-4e45-8479-e9793331391b` (tr. 2).
- **Nhãn phân loại:** **`TACH_VE`** + **`CAN_SUA`** *(vế học phí + HTCPHT + hỗ trợ SV khuyết tật)* + **`THIEU_CAN_CU`** *(vế học bổng doanh nghiệp)*.

---

### 2.4. Rà soát chi tiết từng UUID — Nhóm B (7 UUID)

#### Nhóm B1 — 4 UUID mảng HBKKHT (ĐÃ chuyển sang `4030/QĐ-ĐHCNGTVT` tại D5b-2)

##### B1. `22ab2d84-71df-4be4-ba03-455f87f957c3` — STT JSON `78` (`STT DB = 25`)
- **Trạng thái hiện tại:** `CON_HIEU_LUC` | `DA_XAC_MINH` | `CONG_KHAI` | `dieu_khoan = Điều 2`, `so_trang = 3` | cập nhật `2026-12-15 18:34:16.560308+07`.
- **Câu hỏi nguyên văn:** *"Sinh viên có môn học bị điểm F hoặc bị kỷ luật có được xét học bổng khuyến khích học tập không?"*
- **Câu trả lời nguyên văn trong DB:** *"Không. Theo Điều 2 Quy định xét, cấp học bổng khuyến khích học tập ban hành kèm Quyết định 4030/QĐ-ĐHCNGTVT (áp dụng đối với sinh viên hệ chính quy tập trung từ học kỳ I năm học 2024 - 2025), sinh viên đủ điều kiện xét học bổng phải có điểm TBCHT của học kỳ xét tính theo kết quả đánh giá học phần ở lần thi thứ nhất đạt từ D+ trở lên và không vi phạm kỷ luật từ khiển trách trở lên trong học kỳ xét HBKKHT (đồng thời đạt TBCHT từ loại Khá trở lên, đăng ký tối thiểu 15 tín chỉ và có điểm rèn luyện từ loại khá trở lên). Do đó, sinh viên có học phần bị điểm F hoặc bị kỷ luật từ khiển trách trở lên sẽ không đủ điều kiện xét cấp HBKKHT."*
- **Đối chiếu PDF gốc `4030/QĐ-ĐHCNGTVT`:** Khớp 100% Điều 1 (tr. 3), Điều 2 điểm a, b, c, d, e (tr. 3) và Điều 6 (tr. 6).
- **Liên kết `hoi_dap_nguon`:** `3` liên kết tới `4030/QĐ-ĐHCNGTVT` (tr. 3, 4, 6).
- **Nhóm chính sách:** `(4) HBKKHT`. **Nhãn phân loại:** **`GIU_NGUYEN`**.

##### B2. `baec2afa-4ffd-43ce-92ed-3cf0b61618ac` — STT JSON `123` (`STT DB = 112`)
- **Trạng thái hiện tại:** `CON_HIEU_LUC` | `DA_XAC_MINH` | `CONG_KHAI` | `dieu_khoan = Điều 2`, `so_trang = 4` | cập nhật `2026-12-15 18:34:16.562525+07`.
- **Câu hỏi nguyên văn:** *"Tiêu chuẩn để sinh viên đạt Học bổng khuyến khích học tập loại Khá tại UTT là gì?"*
- **Câu trả lời nguyên văn trong DB:** *"Theo Điều 2 Quy định xét, cấp học bổng khuyến khích học tập ban hành kèm Quyết định 4030/QĐ-ĐHCNGTVT (hiệu lực từ học kỳ I năm học 2024 - 2025, áp dụng cho sinh viên hệ chính quy tập trung), tiêu chuẩn đạt học bổng loại Khá gồm: điểm TBCHT đạt từ 2,50 đến 3,19 (thang điểm 4) và điểm rèn luyện đạt loại khá trở lên; đồng thời kết quả đánh giá học phần ở lần thi thứ nhất đạt từ D+ trở lên, số tín chỉ đăng ký trong kỳ xét tối thiểu 15 tín chỉ trở lên và không vi phạm kỷ luật từ khiển trách trở lên trong học kỳ xét HBKKHT."*
- **Đối chiếu PDF gốc `4030/QĐ-ĐHCNGTVT`:** Khớp 100% Điều 2 & Bảng mục 1 (tr. 3–4).
- **Liên kết `hoi_dap_nguon`:** `3` liên kết tới `4030/QĐ-ĐHCNGTVT` (tr. 3, 4, 6).
- **Nhóm chính sách:** `(4) HBKKHT`. **Nhãn phân loại:** **`GIU_NGUYEN`**.

##### B3. `e00f0bf3-70aa-4128-bb77-7592742da8cc` — STT JSON `122` (`STT DB = 130`)
- **Trạng thái hiện tại:** `CON_HIEU_LUC` | `DA_XAC_MINH` | `CONG_KHAI` | `dieu_khoan = Điều 2`, `so_trang = 4` | cập nhật `2026-12-15 18:34:16.563111+07`.
- **Câu hỏi nguyên văn:** *"Tiêu chuẩn điểm học tập và điểm rèn luyện để đạt Học bổng khuyến khích học tập loại Xuất sắc tại UTT?"*
- **Câu trả lời nguyên văn trong DB:** *"Theo Điều 2 Quy định xét, cấp học bổng khuyến khích học tập ban hành kèm Quyết định 4030/QĐ-ĐHCNGTVT (hiệu lực từ học kỳ I năm học 2024 - 2025, áp dụng cho sinh viên hệ chính quy tập trung), tiêu chuẩn đạt học bổng loại Xuất sắc gồm: điểm TBCHT đạt từ 3,60 đến 4,00 (thang điểm 4) và điểm rèn luyện đạt loại Xuất sắc; đồng thời kết quả đánh giá học phần ở lần thi thứ nhất đạt từ D+ trở lên, số tín chỉ đăng ký trong kỳ xét tối thiểu 15 tín chỉ trở lên và không vi phạm kỷ luật từ khiển trách trở lên trong học kỳ xét HBKKHT."*
- **Đối chiếu PDF gốc `4030/QĐ-ĐHCNGTVT`:** Khớp 100% Điều 2 & Bảng mục 3 (tr. 3–4) cho hệ chính quy tập trung *(Điều 1 tr. 3 còn có quỹ riêng cho hệ liên thông chính quy: TBCHT `>= 3,60`, ĐRL Xuất sắc, không vi phạm kỷ luật)*.
- **Liên kết `hoi_dap_nguon`:** `3` liên kết tới `4030/QĐ-ĐHCNGTVT` (tr. 3, 4, 6).
- **Nhóm chính sách:** `(4) HBKKHT`. **Nhãn phân loại:** **`GIU_NGUYEN`**.

##### B4. `ef22787d-14cc-49ea-9fce-505134dd2e91` — STT JSON `121` (`STT DB = 141`)
- **Trạng thái hiện tại:** `CON_HIEU_LUC` | `DA_XAC_MINH` | `CONG_KHAI` | `dieu_khoan = Điều 2`, `so_trang = 4` | cập nhật `2026-12-15 18:34:16.563241+07`.
- **Câu hỏi nguyên văn:** *"Tiêu chuẩn điểm học tập và điểm rèn luyện để đạt Học bổng khuyến khích học tập loại Giỏi?"*
- **Câu trả lời nguyên văn trong DB:** *"Theo Điều 2 Quy định xét, cấp học bổng khuyến khích học tập ban hành kèm Quyết định 4030/QĐ-ĐHCNGTVT (hiệu lực từ học kỳ I năm học 2024 - 2025, áp dụng cho sinh viên hệ chính quy tập trung), tiêu chuẩn đạt học bổng loại Giỏi gồm: điểm TBCHT đạt từ 3,20 đến 3,59 (thang điểm 4) và điểm rèn luyện đạt loại tốt trở lên; đồng thời kết quả đánh giá học phần ở lần thi thứ nhất đạt từ D+ trở lên, số tín chỉ đăng ký trong kỳ xét tối thiểu 15 tín chỉ trở lên và không vi phạm kỷ luật từ khiển trách trở lên trong học kỳ xét HBKKHT."*
- **Đối chiếu PDF gốc `4030/QĐ-ĐHCNGTVT`:** Khớp 100% Điều 2 & Bảng mục 2 (tr. 3–4).
- **Liên kết `hoi_dap_nguon`:** `3` liên kết tới `4030/QĐ-ĐHCNGTVT` (tr. 3, 4, 6).
- **Nhóm chính sách:** `(4) HBKKHT`. **Nhãn phân loại:** **`GIU_NGUYEN`**.

#### Nhóm B2 — 3 UUID Học bổng đầu vào / Doanh nghiệp / Khen thưởng tốt nghiệp (VẪN gắn `512`, KHÔNG thuộc `4030`)

##### B5. `6e15d902-a949-4541-bfd8-6ed22c1e522d` — STT JSON `126` (`STT DB = 74`)
- **Trạng thái hiện tại:** `CON_HIEU_LUC` | `DA_XAC_MINH` | `CONG_KHAI` | `dieu_khoan = Điều 4`, `so_trang = 1`.
- **Câu hỏi nguyên văn:** *"Trường UTT có chính sách học bổng đầu vào nào dành cho học sinh giỏi quốc gia, quốc tế?"*
- **Câu trả lời nguyên văn trong DB:** *"Theo Quy định 512/QD-DHCNGTVT-CTHSSV, thí sinh đạt giải Nhất, Nhì, Ba trong kỳ thi chọn học sinh giỏi quốc gia hoặc cuộc thi KHKT quốc tế khi nhập học UTT sẽ được cấp học bổng toàn phần 100% học phí năm học đầu tiên và ưu tiên xét chọn các chương trình học bổng doanh nghiệp."*
- **Phân tích & đối chiếu:** Gồm 2 nhóm chính sách tách biệt: `(5) Học bổng đầu vào` và `(6) Học bổng doanh nghiệp/tài trợ`. Viện dẫn `512` không có PDF gốc (đoạn tr. 1 của `512` trong DB chỉ nói về HBKKHT, hoàn toàn không chứa nội dung này). Không nằm trong `4030`, `2754`, `238/2025`, `a17324`, hay `3034`.
- **Liên kết `hoi_dap_nguon`:** `1` liên kết (`7dd3c2cc-166e-44c9-89ad-960ab020db59`) → `512/QD-DHCNGTVT-CTHSSV`, **`doan_id = NULL`**.
- **Nhãn phân loại:** **`THIEU_CAN_CU`** + **`TACH_VE`** *(khi có nguồn gốc riêng cho 2 chính sách `(5)` và `(6)`).*

##### B6. `7c2ae4cc-1fa5-4c0f-a237-09c755ba4fa0` — STT JSON `90` (`STT DB = 81`)
- **Trạng thái hiện tại:** `CON_HIEU_LUC` | `DA_XAC_MINH` | `CONG_KHAI` | `dieu_khoan = Điều 4`, `so_trang = 1`.
- **Câu hỏi nguyên văn:** *"Sinh viên tốt nghiệp loại Giỏi và Xuất sắc tại UTT nhận được chính sách khen thưởng gì?"*
- **Câu trả lời nguyên văn trong DB:** *"Sinh viên tốt nghiệp loại Xuất sắc, Giỏi toàn khóa được Hiệu trưởng tặng Giấy khen, tiền thưởng theo quy định khen thưởng, được vinh danh trong lễ bế giảng và được ưu tiên kết nối giới thiệu việc làm với các tập đoàn đối tác chiến lược của trường."*
- **Phân tích & đối chiếu:** Thuộc nhóm `(8) Khen thưởng tốt nghiệp`. Không có trong `4030`, `2754`, `238/2025`, và đã kiểm tra `Quy_che_TDKT_UTT.txt` (`3034/QĐ-ĐHCNGTVT`) có `0` lượt xuất hiện từ khóa `tốt nghiệp`, `sinh viên`, `học bổng`, `thủ khoa`. Cần toàn văn Quy chế CTSV `2677/QĐ-ĐHCNGTVT` (16/04/2024) hoặc quy định khen thưởng SV tốt nghiệp chính thức.
- **Liên kết `hoi_dap_nguon`:** `1` liên kết (`c0f535b2-7df7-4ad6-8699-715d5884be98`) → `512/QD-DHCNGTVT-CTHSSV`, **`doan_id = NULL`**.
- **Nhãn phân loại:** **`THIEU_CAN_CU`**.

##### B7. `a4b694c8-56a9-40b8-a026-7187eaa4d08f` — STT JSON `113` (`STT DB = 100`)
- **Trạng thái hiện tại:** `CON_HIEU_LUC` | `DA_XAC_MINH` | `CONG_KHAI` | `dieu_khoan = Điều 4`, `so_trang = 1`.
- **Câu hỏi nguyên văn:** *"Thủ khoa và Á khoa kỳ tuyển sinh đại học vào UTT nhận được mức học bổng đầu vào như thế nào?"*
- **Câu trả lời nguyên văn trong DB:** *"Theo Quy định 512/QD-DHCNGTVT-CTHSSV, Thủ khoa đầu vào toàn trường được trao học bổng tương đương 100% học phí toàn khóa học (4 năm) nếu duy trì học lực giỏi; Á khoa và Thủ khoa các ngành được miễn 100% học phí năm thứ nhất."*
- **Phân tích & đối chiếu:** Thuộc nhóm `(5) Học bổng đầu vào` & `(7) Học bổng Thủ khoa/Á khoa`. Không nằm trong `4030`, `2754`, `238/2025`, `a17324`, hay `3034`.
- **Liên kết `hoi_dap_nguon`:** `1` liên kết (`02834934-d0ca-4599-8c9a-73c48ec6df7a`) → `512/QD-DHCNGTVT-CTHSSV`, **`doan_id = NULL`**.
- **Nhãn phân loại:** **`THIEU_CAN_CU`**.

---

## 3. PHẦN B — DANH MỤC ƯU TIÊN 28 TÀI LIỆU THIẾU PDF GỐC (MỤC 5.4, 15.1 & 15.2 RUNBOOK)

### 3.1. Tổng quan & Nguyên tắc Mục 15.1
- Trong `30` bản ghi `public.tai_lieu`, mới có `2` tài liệu có PDF gốc hợp lệ trong `public.tep_tai_lieu` (`1710/QĐ-ĐHCNGTVT` gắn `16` Q&A [`15 HL / 1 RS`], `4030/QĐ-ĐHCNGTVT` gắn `4` Q&A [`4 HL / 0 RS`]). Ngoài ra có `3` Q&A `CHO_RA_SOAT` có `0` liên kết.
- Còn đúng **`28`** tài liệu chưa có bản ghi `tep_tai_lieu` (`tep = 0`), tham chiếu tới **`127` Q&A** (`109 CON_HIEU_LUC / 18 CHO_RA_SOAT`, `127` liên kết trong `hoi_dap_nguon`; không có Q&A nào gắn >1 tài liệu).
- Toàn bộ `28` số hiệu đều đang bị chặn tại `SO_HIEU_BI_CHAN_MAC_DINH` (`backend/ung_dung/tao_cau_tra_loi/ung_vien_rag.py:27-59`) dưới `DB_ONLY`.
- **Nguyên tắc Mục 15.1:** Chỉ PDF gốc chính thức mới được coi là nguồn đăng ký hợp lệ; trang HTML (`utt.edu.vn`), file `.docx`/`.doc` (`a17323`, `a16917`, `a17024`, `a17324`) hay bản chuyển đổi định dạng không được coi là PDF gốc.

### 3.2. Phân 4 Nhóm theo Mục 5.4 Runbook

| Nhóm (Mục 5.4) | Mô tả | Số tài liệu | Tổng Q&A | `CON_HIEU_LUC` | `CHO_RA_SOAT` |
|---|---|---:|---:|---:|---:|
| **Nhóm 1** | Cần thay thế / chỉnh số hiệu | **7** | **46** | **45** | **1** |
| **Nhóm 2** | Số hiệu khớp trên UTT nhưng DB chỉ có tóm tắt một đoạn | **7** | **20** | **20** | **0** |
| **Nhóm 3** | Tài liệu công khai chưa tìm thấy bản gốc trên cổng công khai | **12** | **54** | **44** | **10** |
| **Nhóm 4** | Tài liệu nội bộ cán bộ (`NOI_BO_CAN_BO` — **bắt buộc giữ hạn chế truy cập**) | **2** | **7** | **0** | **7** |
| **Tổng cộng** | | **28** | **127** | **109** | **18** |

### 3.3. Bảng Metadata Chi tiết 28 Tài liệu Thiếu PDF & Thứ tự Ưu tiên Pha D6 (Mục 15.2)

*(Khung trạng thái Mục 15.2: `SOURCE_READY / PARTIAL / BLOCKED / MISSING / CAN_XAC_MINH_THEM`.)*

| Thứ tự ưu tiên D6 | `document_id` (`ma_tai_lieu`) | Số hiệu (`so_hieu`) | Tên / Trích yếu (`tieu_de`) | Nhóm (Mục 5.4) | Q&A tham chiếu (`Tổng = HL / RS`) | Trạng thái Mục 15.2 | Ghi chú nguồn gốc & Hướng xử lý D6 |
|---:|---|---|---|---:|---|---|---|
| **P1** | `f4346f0f-fa42-4e6b-bdfd-f65ba0ab36fe` | `512/QD-DHCNGTVT-CTHSSV` | Quy định xét, cấp học bổng khuyến khích học tập và chế độ miễn giảm học phí cho sinh viên UTT | **Nhóm 1** | **7** (`7 HL / 0 RS`) | **`PARTIAL`** + **`CAN_XAC_MINH_THEM`** | Đã tách 4 câu HBKKHT sang `4030`; đã có PDF `2754` & `238/2025` trong cách ly cho 4 câu Nhóm A nhưng cần xác minh chuyển tiếp & PDF Thông báo `2026–2027`; 3 câu HB đầu vào/doanh nghiệp/khen thưởng tốt nghiệp vẫn `MISSING` (`2677` toàn văn, QĐ HB đầu vào). |
| **P2** | `0c26d8e8-d30e-41ba-a683-064e47340381` | `01/DA-DHCNGTVT-2025` | Đề án tuyển sinh trình độ đại học chính quy Trường Đại học Công nghệ Giao thông vận tải năm 2025 | **Nhóm 1** | **23** (`23 HL / 0 RS`) | **`MISSING`** + **`CAN_XAC_MINH_THEM`** | Nhiều câu hỏi nhất (`23` HL); 3/4 đoạn DB mâu thuẫn `a16089`/`a16360` (điểm sàn 15.00, mã GTP, học bạ). Cần chủ dự án cung cấp PDF Đề án/Thông báo tuyển sinh chính quy gốc. |
| **P3** | `71498453-c2b1-40d8-9ab3-1b1d49a5b8dc` | `312/TB-HĐTS-2025` | Thông báo ngưỡng điểm nhận hồ sơ xét tuyển đại học chính quy đợt 1 năm 2025 | **Nhóm 1** | **5** (`5 HL / 0 RS`) | **`MISSING`** + **`CAN_XAC_MINH_THEM`** | Đi cùng gói P2 (Tuyển sinh 2025, nâng tổng phủ mảng Tuyển sinh lên `28` Q&A HL); bản DB mâu thuẫn điểm sàn chính thức công bố trên UTT. |
| **P4** | `8b7dccf5-5681-4ea7-9f60-f1342eea260a` | `1545/QĐ-ĐHCNGTVT` | Quyết định ban hành Quy chế đào tạo từ xa trình độ đại học của Trường Đại học Công nghệ Giao thông vận tải | **Nhóm 1** | **1** (`1 HL / 0 RS`) | **`MISSING`** + **`CAN_XAC_MINH_THEM`** | Bản DB ghi ngày `2023-06-20` trái QĐ `1545` (`12/03/2025`) trên `utt.edu.vn`. Cần PDF gốc + Guard tách hệ từ xa khỏi `1710`. |
| **P5** | `a8d8d5ea-c0e9-456c-b25b-154416d135df` | `1672/QĐ-ĐHCNGTVT-KTĐBCL` | Quy định công tác khảo thí, coi thi, chấm thi và giải quyết khiếu nại, phúc khảo bài thi kết thúc học phần | **Nhóm 1** | **6** (`6 HL / 0 RS`) | **`MISSING`** + **`CAN_XAC_MINH_THEM`** | Trên `utt.edu.vn`, số `1672/QĐ` thực tế là QĐ Hội đồng GS/PGS 2022 (lệch chủ đề). Cần chủ dự án cấp đúng số hiệu & PDF Quy định khảo thí hiện hành. |
| **P6** | `733961e9-a366-41c7-bc62-9bedfc11a659` | `1892/QĐ-ĐHCNGTVT-ĐT` | Quy định chuẩn đầu ra Ngoại ngữ và Công nghệ thông tin đối với sinh viên trình độ đại học chính quy | **Nhóm 1** | **3** (`3 HL / 0 RS`) | **`MISSING`** + **`CAN_XAC_MINH_THEM`** | Không khớp số hiệu công khai trên `utt.edu.vn`; cần đối chiếu bản gốc chuẩn đầu ra Ngoại ngữ/CNTT thực tế. |
| **P7** | `56dacb4a-1205-418e-9710-5ca1517fd855` | `3827/QĐ-ĐHCNGTVT` | Quy định xây dựng, thẩm định, ban hành, rà soát, đánh giá, cập nhật chuẩn đầu ra và chương trình đào tạo | **Nhóm 2** | **3** (`3 HL / 0 RS`) | **`MISSING`** | Số hiệu khớp (`29/06/2022` trên `utt.edu.vn`), DB chỉ có 1 đoạn tóm tắt; thu thập PDF gốc cùng nhóm đào tạo/chuẩn đầu ra. |
| **P8** | `c4cb0ea9-f267-4048-8359-e5d5c83fb452` | `01/GT-DHCNGTVT` | Giới thiệu tổng quan Trường Đại học Công nghệ Giao thông vận tải, cơ cấu tổ chức và các cơ sở đào tạo | **Nhóm 3** | **13** (`13 HL / 0 RS`) | **`MISSING`** + **`CAN_XAC_MINH_THEM`** | `13` Q&A HL nhưng bản DB dính địa chỉ P. Tân Thịnh cũ / Sắc lệnh 54; chưa có PDF chính thức. |
| **P9** | `a4575176-82e0-47b3-a668-1ffe44d01795` | `1439/QĐ-ĐHCNGTVT` | Quyết định thành lập Cơ sở Đào tạo Thái Nguyên thuộc Trường Đại học Công nghệ Giao thông vận tải | **Nhóm 2** | **2** (`2 HL / 0 RS`) | **`MISSING`** + **`CAN_XAC_MINH_THEM`** | Số hiệu khớp `23/08/2011` trên `utt.edu.vn`, nhưng bản DB ghi địa chỉ P. Tân Thịnh cũ (khác Số 999 Phú Thái, P. Phan Đình Phùng hiện nay). |
| **P10** | `143ce547-62c3-4171-89f4-db134582fb3b` | `1453/QĐ-ĐHCNGTVT` | Quyết định thành lập Khoa Kinh tế vận tải Trường Đại học Công nghệ Giao thông vận tải | **Nhóm 2** | **3** (`3 HL / 0 RS`) | **`MISSING`** | Số hiệu khớp `23/08/2011` trên `utt.edu.vn`, DB chỉ có 1 đoạn tóm tắt. |
| **P11** | `b7b86df4-8583-4091-8441-0ab437bf6d61` | `1441/QĐ-ĐHCNGTVT` | Quyết định thành lập Phòng Đào tạo Trường Đại học Công nghệ Giao thông vận tải | **Nhóm 2** | **2** (`2 HL / 0 RS`) | **`MISSING`** | Số hiệu khớp `23/08/2011` trên `utt.edu.vn`, DB chỉ có 1 đoạn tóm tắt. |
| **P12** | `58b71bb8-9e1d-45de-8149-65a7a150845d` | `1457/QĐ-ĐHCNGTVT` | Quyết định thành lập Khoa Công nghệ thông tin Trường Đại học Công nghệ Giao thông vận tải | **Nhóm 2** | **2** (`2 HL / 0 RS`) | **`MISSING`** | Số hiệu khớp `23/08/2011` trên `utt.edu.vn`, DB chỉ có 1 đoạn tóm tắt. |
| **P13** | `83bbcaf3-9d25-4d52-8c43-76c3f634038f` | `215/QD-DHCNGTVT-KTX` | Quy định quản lý, sử dụng Ký túc xá và an ninh trật tự sinh viên nội trú Trường Đại học Công nghệ GTVT | **Nhóm 3** | **7** (`7 HL / 0 RS`) | **`MISSING`** | Phục vụ trực tiếp đời sống SV (`7` HL); chưa thấy PDF công khai, cần chủ dự án xuất từ e-office/CTHSSV. |
| **P14** | `2ec1fb81-9869-4369-b6ba-2d0884458416` | `845/QĐ-ĐHCNGTVT-VP` | Quy định giải quyết thủ tục hành chính điện tử cho sinh viên qua Cổng dịch vụ một cửa điện tử UTT | **Nhóm 3** | **5** (`5 HL / 0 RS`) | **`MISSING`** | Phục vụ thủ tục hành chính SV (`5` HL); chưa có PDF gốc công khai. |
| **P15** | `a3269193-81c2-4c30-be8c-ae264cb8963f` | `782/HD-ĐT-2024` | Hướng dẫn đăng ký học phần và xử lý học vụ trực tuyến trên Cổng thông tin đào tạo (portal.utt.edu.vn) | **Nhóm 3** | **4** (`4 HL / 0 RS`) | **`MISSING`** | Cần PDF hướng dẫn chính thức từ Phòng Đào tạo (`4` HL). |
| **P16** | `e88982d8-4465-415f-8ba4-d9ba32ad5bb7` | `921/TB-CTHSSV-2024` | Thông báo quy định đánh giá điểm rèn luyện sinh viên Trường Đại học Công nghệ GTVT | **Nhóm 3** | **3** (`3 HL / 0 RS`) | **`MISSING`** | Liên quan trực tiếp tiêu chí ĐRL khi xét HBKKHT `4030` (`3` HL); cần PDF quy chế đánh giá ĐRL hiện hành. |
| **P17** | `50d38b18-3627-413d-8a5f-76801f957ed7` | `456/TB-DHCNGTVT-TCKT` | Thông báo mức thu học phí và thời hạn nộp học phí năm học 2024 - 2025 | **Nhóm 3** | **6** (`0 HL / 6 RS`) | **`MISSING`** + **`CAN_XAC_MINH_THEM`** | Đang `CHUA_XAC_MINH` & `CHO_RA_SOAT`; rủi ro sai mức học phí theo năm học/tín chỉ. Phải thay bằng PDF thông báo học phí có dấu đỏ từ TCKT. |
| **P18** | `cea1c6e7-b287-4f53-8938-e2b26b33ab83` | `128/HD-TCKT-2024` | Hướng dẫn nộp học phí trực tuyến qua tài khoản định danh ngân hàng Agribank và BIDV UTT | **Nhóm 3** | **3** (`0 HL / 3 RS`) | **`MISSING`** + **`CAN_XAC_MINH_THEM`** | Đang `CHUA_XAC_MINH` & `CHO_RA_SOAT`; **rủi ro rất cao về STK ngân hàng**. Chỉ mở nếu có PDF dấu đỏ từ TCKT. |
| **P19** | `a8776cc3-9140-4b2f-9db2-966dfd6a54fd` | `108/TB-TCKT-2025` | Thông báo thời hạn nộp học phí học kỳ 2 và cảnh báo xử lý học vụ đối với sinh viên nợ đọng học phí | **Nhóm 3** | **1** (`0 HL / 1 RS`) | **`MISSING`** + **`CAN_XAC_MINH_THEM`** | Đang `CHUA_XAC_MINH` & `CHO_RA_SOAT`; cần PDF thông báo học phí/xử lý nợ học phí chính thức từ TCKT. |
| **P20** | `65a6fd20-3638-4f0f-b3ef-284464ea3af5` | `368/QĐ-ĐHCNGTVT` | Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ Trường Đại học Công nghệ Giao thông vận tải | **Nhóm 1** | **1** (`0 HL / 1 RS`) | **`MISSING`** + **`CAN_XAC_MINH_THEM`** | Đã bị thay thế bởi `1710/QĐ-ĐHCNGTVT` cho K75+; cần xác nhận bản Quy chế cũ áp dụng cho K73–K74 hay lưu trữ/gắn lại nguồn. |
| **P21** | `038623cd-04f1-4c0f-b849-6df98683c2ba` | `4027/QĐ-ĐHCNGTVT` | Nội quy ra, vào cơ quan của Trường Đại học Công nghệ Giao thông vận tải | **Nhóm 2** | **4** (`4 HL / 0 RS`) | **`MISSING`** + **`CAN_XAC_MINH_THEM`** | Số hiệu khớp `02/12/2016` trên `utt.edu.vn`, nhưng đoạn DB có chi tiết thêm so với nội quy công khai. |
| **P22** | `90ae4019-e1c5-4b3b-b31a-25601cccab60` | `3789/QĐ-ĐHCNGTVT` | Quy định hoạt động Khoa học và Công nghệ của Trường Đại học Công nghệ Giao thông vận tải | **Nhóm 2** | **4** (`4 HL / 0 RS`) | **`MISSING`** | Số hiệu khớp `14/11/2018` trên `utt.edu.vn`, DB chỉ có 1 đoạn tóm tắt. |
| **P23** | `1de3c093-72c2-44b0-b455-b8844035a2c4` | `689/QD-DHCNGTVT-KHCN` | Quy định chế độ làm việc, định mức giờ chuẩn giảng dạy và NCKH của giảng viên Trường ĐH Công nghệ GTVT | **Nhóm 3** | **5** (`5 HL / 0 RS`) | **`MISSING`** | Đối tượng giảng viên/nghiên cứu (`5` HL); chưa thấy PDF công khai. |
| **P24** | `53ce6b2a-7aac-41bb-84e8-5fa5c163b44b` | `2104/QC-ĐHCNGTVT-TCCB` | Quy chế đào tạo, bồi dưỡng viên chức và người lao động Trường Đại học Công nghệ GTVT | **Nhóm 3** | **3** (`3 HL / 0 RS`) | **`MISSING`** | Đối tượng viên chức/người lao động (`3` HL); chưa thấy PDF công khai. |
| **P25** | `b2cab6d8-7fc2-4b3d-8a30-91d35ee33e24` | `12/QC-HĐT-2023` | Quy chế tổ chức và hoạt động của Hội đồng trường Trường Đại học Công nghệ Giao thông Vận tải | **Nhóm 3** | **2** (`2 HL / 0 RS`) | **`MISSING`** | Văn bản quản trị tổ chức (`2` HL); chưa thấy PDF công khai. |
| **P26** | `a5856707-0d76-442e-9790-56c3d2f5073d` | `542/TB-CTHSSV-2024` | Thông báo việc chấp hành nội quy, quy chế học tập và văn hóa học đường của sinh viên UTT | **Nhóm 3** | **2** (`2 HL / 0 RS`) | **`MISSING`** | Văn bản CTHSSV (`2` HL); chưa thấy PDF công khai. |
| **Không mở khóa (Nội bộ)** | `1e65d4a5-3bcd-4bcf-8bed-caf1709863c1` | `3318/QC-ĐHCNGTVT` | Quy chế đánh giá, xếp loại kết quả lao động hàng tháng để làm căn cứ trả thu nhập tăng thêm cho viên chức, người lao động | **Nhóm 4** | **4** (`0 HL / 4 RS`) | **`BLOCKED`** | `NOI_BO_CAN_BO`, `CHUA_XAC_MINH`. **Bắt buộc giữ hạn chế truy cập**, tuyệt đối không mở công khai. |
| **Không mở khóa (Nội bộ)** | `6a0db23b-fac4-45ec-8e1a-fcc276fb81cb` | `102/QC-DHCNGTVT-NB` | Quy chế chi tiêu nội bộ và định mức tài chính cơ quan Trường Đại học Công nghệ Giao thông vận tải | **Nhóm 4** | **3** (`0 HL / 3 RS`) | **`BLOCKED`** | `NOI_BO_CAN_BO`, `CHUA_XAC_MINH`. **Bắt buộc giữ hạn chế truy cập**, tuyệt đối không mở công khai. |

---

## 4. HẬU KIỂM BẤT BIẾN STAGING `5435` (SAU KHI HOÀN TẤT TOÀN BỘ TRUY VẤN READ-ONLY)

Chạy lại truy vấn `READ ONLY` (`utt_app_runtime`) vào thời điểm `2026-12-15 20:29:36 +07:00`:
- `system_identifier`: `7714358299993459420` (khớp 100%).
- `public.kho_hoi_dap`: `(150, 128, 22)` (không đổi).
- `public.tai_lieu` / `public.tep_tai_lieu` / `public.hoi_dap_nguon`: `(30, 2, 183)` (không đổi).
- `STT 52` (`e26da540-1606-4030-bde2-1269a3b7f8dc`): `('CHO_RA_SOAT', 2)` (không đổi).
- `STT 91` (`07185dd2-2d22-4869-91a7-ac3b06b21355`): `('CHO_RA_SOAT', 0)` (không đổi).
- Bảng hội thoại: `phien_hoi_thoai = 10984`, `tin_nhan = 22470`, `trich_dan_tin_nhan = 6111` (không đổi).
- Thư mục `D:\UTT  CHATBOX\du_lieu\*.pdf`: chỉ đúng 2 tệp `QUYET_DINH_1710_QD_DHCNGTVT.pdf` (`1.021.476` B) và `QUYET_DINH_4030_QD_DHCNGTVT.pdf` (`1.654.160` B).
- HTTP `127.0.0.1:8001/`, `127.0.0.1:8001/openapi.json`: trả `HTTP 200` ở lần kiểm tra `20:29:36 +07:00`, sau đó daemon `task-18004` bị hệ thống ngoài hủy lúc `20:36:59 +07:00` (`13:36:59Z`) nên ở lượt hậu kiểm `20:39:08 +07:00` trả `WinError 10061` (tuân thủ `CẤM restart Backend 8001/Frontend 5174`, không khởi động lại).
- HTTP `127.0.0.1:5174/`: trả `HTTP 200` ở cả hai thời điểm (`20:29:36` và `20:39:08 +07:00`).

---

## 5. KHUNG BÁO CÁO CHUẨN THEO MỤC 20 RUNBOOK

```text
PROJECT: UTT AI Assistant
PHASE: PHA 2C-D5c (Bước 5 & chuẩn bị Bước 6 — 100% READ-ONLY)
DATE/TIME: 2026-12-15 20:39:08 +07:00
ENVIRONMENT: Staging (PostgreSQL 127.0.0.1:5435 / DB utt_ai_assistant_staging; Backend 127.0.0.1:8001 DB_ONLY; Frontend 127.0.0.1:5174)
TARGET: 11 UUID nguồn 512/QD-DHCNGTVT-CTHSSV & 28 bản ghi public.tai_lieu thiếu PDF gốc trong public.tep_tai_lieu
SYSTEM_IDENTIFIER: 7714358299993459420
APPROVAL_REFERENCE: LỆNH THỰC THI READ-ONLY — PHA 2C-D5c (Mục 0.3, 5.4, 6.3, 6.4, 7, 7.3, 14, 15.1, 15.2, 15.3, 20 Runbook)
STATUS: PARTIAL

1. PRECONDITION
- system_identifier = 7714358299993459420 (PASS).
- Truy vấn bằng role ít quyền utt_app_runtime trong giao dịch SET TRANSACTION READ ONLY (không dùng utt_dba_breakglass, utt_migrator, postgres).
- Baseline Staging 5435 khớp: kho_hoi_dap = 150 (128 CON_HIEU_LUC / 22 CHO_RA_SOAT); tai_lieu = 30; tep_tai_lieu = 2 (1710, 4030); hoi_dap_nguon = 183 (12 liên kết 4030; 7 liên kết 512 gồm 4 Nhóm A + 3 Nhóm B); STT 52 = ('CHO_RA_SOAT', 2); STT 91 = ('CHO_RA_SOAT', 0); phien_hoi_thoai = 10984 / tin_nhan = 22470 / trich_dan_tin_nhan = 6111.
- du_lieu/*.pdf chỉ có 2 tệp (1710, 4030). HTTP 8001/, /openapi.json, 5174/ = 200.
- Ghi nhận giới hạn đọc: schema audit_ops trả permission denied cho utt_app_runtime (chưa đọc trực tiếp 6/6/6/6/2/16 trong phiên này; tham chiếu báo cáo D5b-2).

2. EXECUTION SUMMARY (READ-ONLY)
- Phần A: Đọc nguyên văn 11 UUID nguồn 512 từ DB, đối chiếu với 4030 (PDF 6 trang), 2754 (PDF 9 trang), NĐ 238/2025 (PDF scan 35 trang), NĐ 81/2021, NĐ 97/2023, Quy chế TDKT 3034 (PDF 19 trang) và các Thông báo UTT 2025–2027 (a16498, a17024, a16917, a17323, a17324) trong du_lieu_cach_ly/pha2c_d5b1a.
- Phần B: Kiểm kê đủ 28 bản ghi tai_lieu thiếu tep_tai_lieu, phân 4 nhóm theo Mục 5.4 (7 + 7 + 12 + 2 = 28, gắn 127 Q&A = 109 HL / 18 RS), gắn trạng thái Mục 15.2 và xếp hạng P1–P26 + 2 tài liệu nội bộ BLOCKED cho Pha D6.

3. FINDINGS & CLASSIFICATION
- 4 UUID HBKKHT (22ab2d84, baec2afa, e00f0bf3, ef22787d): Đã chuyển sang 4030 ở D5b-2, khớp 100% PDF gốc -> GIU_NGUYEN.
- 4 UUID Nhóm A (0075b5f1, 1d0f9096, 3a260751, cc86bb2f): Còn gắn 512; sai nguồn, sai ngưỡng 81% / 21%–81% / 50%–70%, sai nơi/hạn nộp -> CAN_SUA + CAN_XAC_MINH_THEM (riêng cc86bb2f bắt buộc TACH_VE + CAN_SUA + THIEU_CAN_CU cho vế HB doanh nghiệp, không dùng 4030).
- 3 UUID Nhóm B còn lại (6e15d902, 7c2ae4cc, a4b694c8): Còn gắn 512 (doan_id = NULL), không thuộc 4030/2754/3034/a17324 -> THIEU_CAN_CU (riêng 6e15d902 kèm TACH_VE).
- 28 tài liệu thiếu PDF: 1 PARTIAL + CAN_XAC_MINH_THEM (512), 25 MISSING (trong đó 10 có CAN_XAC_MINH_THEM), 2 BLOCKED (3318/QC-ĐHCNGTVT, 102/QC-DHCNGTVT-NB — NOI_BO_CAN_BO).

4. NON-ACTIONS (CÁC VIỆC KHÔNG THỰC HIỆN THEO LỆNH CẤM)
- KHÔNG chạy bất kỳ lệnh DDL/DML/TRUNCATE nào trên Staging 5435.
- KHÔNG sửa nội dung Q&A, hoi_dap_nguon, tai_lieu, tep_tai_lieu, bảng audit, role, trigger, STT 52, STT 91.
- KHÔNG tạo hội thoại kiểm thử; KHÔNG chép thêm PDF vào du_lieu/; KHÔNG mở khóa 28 tài liệu thiếu PDF.
- KHÔNG restart Backend 8001 / Frontend 5174; KHÔNG bật LLM/FAISS; KHÔNG chạm Production/Docker; KHÔNG dùng private key/Trusted Runner.

5. POST-CHECK
- Xác nhận lại tại 2026-12-15 20:39:08 +07:00 toàn bộ baseline Staging 5435 (150 Q&A, 30 tài liệu, 2 tệp, 183 liên kết, STT 52, STT 91, 10984/22470/6111, du_lieu/*.pdf) bất biến 100%; Frontend 5174 HTTP 200; Backend 8001 từng đạt HTTP 200 trước khi daemon task-18004 bị hủy lúc 20:36:59 +07:00 (không restart theo lệnh cấm).

6. RISKS & OPEN GAPS
- Chưa đọc trực tiếp schema audit_ops bằng utt_app_runtime do least-privilege.
- Chưa có QĐ PDF chính thức của UTT thay thế/cập nhật 2754 sang NĐ 238/2025 và giải trình chênh lệch thủ tục/thời hạn nộp hồ sơ tại Điều 18 K3 (45 ngày làm việc, 3 kênh nộp, hưởng từ lúc nộp) so với Thông báo kỳ 2025–2027 (Bàn số 3, bản cứng, chuyển kỳ sau).
- Các Thông báo UTT 2025–2027 hiện có chỉ ở dạng .docx/.html (chưa có PDF dấu đỏ theo Mục 15.1); ND 238/2025 chưa có lớp text OCR đầy đủ trong _extracted/.
- Vẫn thiếu hoàn toàn văn bản gốc cho 3 câu Nhóm B2 (2677 toàn văn, HB đầu vào Thủ khoa/Á khoa/HSG QG-QT, HB doanh nghiệp) và 27 tài liệu thiếu PDF khác (trừ 512 đang PARTIAL).

7. REQUIRED APPROVALS FOR NEXT STEP (D5d / D6)
- Phê duyệt riêng của Chủ dự án để: (a) Xử lý 7 UUID còn gắn 512 (chuyển 3 câu THIEU_CAN_CU về CHO_RA_SOAT; quyết định phương án chuyển tiếp 2754 vs 238/2025 và trạng thái pháp lý của Thông báo .docx 2026–2027 trước khi sửa 4 câu Nhóm A); (b) Thu thập PDF gốc theo thứ tự P1–P26 cho Pha D6 (giữ BLOCKED vĩnh viễn trạng thái công khai cho 2 tài liệu Nhóm 4 NOI_BO_CAN_BO).

8. FINAL STATUS
- PARTIAL (Hoàn thành 100% kiểm kê/đối soát READ-ONLY và lập danh mục ưu tiên; đạt PARTIAL do phần audit_ops bị giới hạn quyền đọc ở utt_app_runtime và nguồn gốc cho 3 câu Nhóm B2 cùng 27/28 tài liệu + xác nhận chuyển tiếp 2754->238/2025 còn thiếu/cần xác minh thêm trước Pha D6).
```
