# PHA 2C-D6-2A — KIỂM KÊ 20 PDF SẴN CÓ & ÁNH XẠ 6 CÂU BENCHMARK CÒN THIẾU

- **Giai đoạn:** `PHA 2C-D6-2A` *(100% READ-ONLY trên PostgreSQL Staging `127.0.0.1:5435`; không chạy OCR; không sửa mã nguồn/test; không chép tệp vào `D:\UTT  CHATBOX\du_lieu\`)*
- **Ngày thực hiện:** `17/12/2026`
- **Quyết định nền từ `D6-1`:** **D6-A + D6-C** *(giữ `P2 + P3` Tuyển sinh 2025 bị chặn dưới `DB_ONLY`; kiểm kê 20 PDF trong `scratch/official_pdfs/` và giải phẫu 6 câu benchmark chưa đạt)*
- **Tài khoản DB sử dụng:** `utt_app_runtime` với `SET TRANSACTION READ ONLY`
- **Trạng thái tổng thể:** **`PASS`** *(đã kiểm kê 20/20 PDF + 1 PNG bằng `XuLyTepTaiLieu`; phát hiện 3/6 câu benchmark chưa đạt thực tế đã có nguồn trong `1710/QĐ-ĐHCNGTVT`)*

---

## 1. Xác minh Tiền điều kiện (Precondition)

| Hạng mục | Giá trị đo được | Trạng thái |
|---|---|:---:|
| PostgreSQL Staging | `127.0.0.1:5435` / `utt_ai_assistant_staging` / PID `67432` | **PASS** |
| `system_identifier` | `7714358299993459420` | **PASS** |
| `kho_hoi_dap` | `150` = **`125 CON_HIEU_LUC` / `25 CHO_RA_SOAT`** | **PASS** |
| `tai_lieu` / `tep_tai_lieu` / `hoi_dap_nguon` | `32` / `4` / `208` | **PASS** |
| Liên kết `512/QD-DHCNGTVT-CTHSSV` còn lại | **`0`** | **PASS** |
| `STT 52` (`e26da540`) / `STT 91` (`07185dd2`) | `('CHO_RA_SOAT', 2)` / `('CHO_RA_SOAT', 0)` | **PASS** |
| `du_lieu/*.pdf` | Đúng **4** tệp (`1710`, `4030`, `2754`, `238`) | **PASS** |
| Hội thoại trước kiểm toán (`conv_before`) | **`(10986, 22476, 6111)`** | **PASS** |
| Backend `8001` (`/` & `/openapi.json`) | PID `93176` — HTTP **`200`** / **`200`** | **PASS** |
| Frontend `5174` (`/`) | PID `44312` — HTTP **`200`** | **PASS** |

---

## 2. Phần 1 — Kiểm kê Toàn bộ 20 Tệp PDF trong `scratch/official_pdfs/`

Thư mục gốc: `C:\Users\Admin\.gemini\antigravity\brain\aa8bad3e-87d7-48b2-b29f-2ba7b3840502\scratch\official_pdfs\` *(không có thư mục con)*.
Công cụ: `XuLyTepTaiLieu.tinh_ma_bam_sha256` & `XuLyTepTaiLieu.trich_xuat_pdf` (`pypdf`, `canh_bao_scan = len(van_ban) < 50`).

- **Tệp không phải PDF (1 tệp):** `hoc_phi_2026_2027_table.png` (`33,455` B, ảnh chụp bảng học phí 2026–2027 — không đủ điều kiện đăng ký `tep_tai_lieu`).
- **Kiểm tra phạm vi `NOI_BO_CAN_BO` (`3318`, `102`):** **`0/20`** tệp trùng phạm vi nội bộ.
- **Tóm tắt phân loại 20 PDF:**
  - `ALREADY_REGISTERED`: **`3`** tệp *(2 văn bản duy nhất: `4030` trùng byte ở 2 tệp + `2754`)*
  - `SOURCE_READY`: **`4`** tệp *(`1545`, `4029`, `2677`, `2678` — có text layer sạch)*
  - `SUPERSEDED_OR_PARTIAL`: **`2`** tệp *(`4648/QĐ` 2023 bị `1710` thay thế cho K75+; `mot_cua_a16171` chỉ là phụ lục ảnh chụp 872 chars)*
  - `NEEDS_OCR`: **`11`** tệp *(PDF scan thuần, `0` ký tự `pypdf` — chưa chạy OCR)*

| # | Tên tệp | Kích thước (B) | Trang | Text / Scan warn / Ký tự | SHA-256 đầy đủ | Số hiệu, ngày ban hành, trích yếu & nguồn tải *(theo text/log `scratch/`)* | Trạng thái | Ánh xạ `public.tai_lieu` Staging `5435` |
|---:|---|---:|---:|---|---|---|---|---|
| 1 | `hbkkht.pdf` | `1,654,160` | 6 | `6/6` / `0` / `8,002` | `b226d05c74ae4df10888d4fe1a9e3d031e52afd86babee74e8dc1700b1b9856a` | `4030/QĐ-ĐHCNGTVT` (06/06/2024) — HBKKHT. Nguồn: `utt.edu.vn/vn/daotao/attachment/download?...` | `ALREADY_REGISTERED` | `76b2cd94` (`4` act / `0` hold / `12` links) |
| 2 | `n399_item_3_att_1.pdf` | `1,654,160` | 6 | `6/6` / `0` / `8,002` | `b226d05c74ae4df10888d4fe1a9e3d031e52afd86babee74e8dc1700b1b9856a` | **Trùng byte-for-byte** với `hbkkht.pdf` (`4030/QĐ-ĐHCNGTVT`). | `ALREADY_REGISTERED` | `76b2cd94` *(trùng #1)* |
| 3 | `n399_item_3_att_4.pdf` | `1,788,500` | 9 | `9/9` / `0` / `19,867` | `52f61b17eb1702efc471479dfa58706bf611661389d716bf528268af7bbb44de` | `2754/QĐ-ĐHCNGTVT` (16/04/2024) — MGHP & HTCPHT. Nguồn: `utt.edu.vn` (`n399`). | `ALREADY_REGISTERED` | `1abe8b3b` (`4` act / `0` hold / `15` links) |
| 4 | `tu_xa_1545_a16288_att_0.pdf` | `486,944` | 37 | `37/37` / `1` / `67,732` | `67836d384c2ba8fc1f767cc0459ae5dffaa2e83af9b769ae0bfaae807ccbd174` | **`1545/QĐ-ĐHCNGTVT`** (12/03/2025, Bộ Xây dựng) — Quy chế đào tạo từ xa trình độ ĐH. Nguồn: `khoataichuc` (`a16288`). | **`SOURCE_READY`** | **`8b7dccf5`** `1545/QĐ-ĐHCNGTVT` (`1` act / `0` hold / `1` link) |
| 5 | `n399_item_3_att_0.pdf` | `1,268,051` | 5 | `5/5` / `0` / `9,391` | `7ba82fa16316eabd7640e70ae15d2e76e49668c1ecd6459435065efc2d213f42` | `4029/QĐ-ĐHCNGTVT` (06/06/2024, Bộ GTVT) — Quy định thi SV giỏi, Olympic. Nguồn: `daotao` (`n399`). | `SOURCE_READY` | `NOT_IN_DB_SCOPE` |
| 6 | `n399_item_3_att_2.pdf` | `2,962,540` | 17 | `16/17` / `1` / `36,612` | `7e0149cd99cbec719c86ebb90a52498bb7df83f936fcb1c70f3183d66a9b1af6` | `2677/QĐ-ĐHCNGTVT` (16/04/2024, Bộ GTVT) — Quy chế công tác sinh viên. Nguồn: `daotao` (`n399`). | `SOURCE_READY` | Chưa có dòng riêng *(bổ trợ `542/TB-CTHSSV-2024` `a5856707`: `2` act / `2` links)* |
| 7 | `n399_item_3_att_3.pdf` | `1,407,747` | 9 | `8/9` / `1` / `13,780` | `99b9030c19ed7d741d1e36d047aabffc99f6020e65a0aaf071a45e551768b8b2` | `2678/QĐ-ĐHCNGTVT` (16/04/2024, Bộ GTVT) — Quy chế VP "Tiếp công dân và người học". Nguồn: `daotao` (`n399`). | `SOURCE_READY` | Chưa có dòng riêng *(liên quan `845/QĐ-ĐHCNGTVT-VP` `2ec1fb81`: `5` act / `5` links)* |
| 8 | `qc_2023_a15082_0.pdf` | `494,025` | 36 | `36/36` / `0` / `58,675` | `ffbd172971dc158a28debe1e5323b531d0b0dff9b1ea880ab7b589b3fb5d3995` | `4648/QĐ-ĐHCNGTVT` (24/07/2023, Bộ GTVT) — Quy chế ĐTĐH tín chỉ (cũ, trước `1710`). Nguồn: `daotao` (`a15082`). | `SUPERSEDED_OR_PARTIAL` | Bị `1710` thay thế cho K75+; không khớp trực tiếp `368/QĐ` (`65a6fd20`: `0` act / `1` hold) |
| 9 | `mot_cua_a16171_att_0.pdf` | `1,085,615` | 6 | `6/6` / `2` / `872` | `4aea63a6dd52f3bb386602fb4f86fb0398f1fa6f9ffa21c2b89a6775dcd9ce90` | Phụ lục *Hướng dẫn sử dụng Hệ thống hành chính điện tử 2025* (chủ yếu ảnh chụp màn hình). Nguồn: `utt` (`a16171`). | `SUPERSEDED_OR_PARTIAL` | Chỉ là phụ lục *(thiếu toàn văn `845/QĐ-ĐHCNGTVT-VP` `2ec1fb81`: `5` act / `5` links)* |
| 10 | `3789_khcn.pdf` | `1,582,651` | 23 | `0/23` / `23` / `0` | `4738eb01d221e10aa63b2a5243173541d3613b2eb0c170081c93d3cbca997223` | `3789/QĐ-ĐHCNGTVT` — Quy định hoạt động KHCN *(scan, chưa OCR ngày ký)*. Nguồn: `utt` (`attachment/download`). | `NEEDS_OCR` | **`90ae4019`** `3789/QĐ-ĐHCNGTVT` (`4` act / `0` hold / `4` links) |
| 11 | `n399_item_1_att_0.pdf` | `1,392,112` | 6 | `0/6` / `6` / `0` | `95210c27be75be39c5c1f0144f48bd3d5b23580148e0bfeb53ec1e7a8f1ec56d` | `6868/QĐ-ĐHCNGTVT` (05/09/2025) — Chuẩn đầu ra CNTT *(scan dấu đỏ gốc, theo log `dump_55_full.txt`)*. Nguồn: `daotao` (`a16508`). | `NEEDS_OCR` | **`733961e9`** `1892/QĐ-ĐHCNGTVT-ĐT` (`3` act / `0` hold / `3` links — phần CNTT) |
| 12 | `6868_cntt.pdf` | `345,923` | 6 | `0/6` / `6` / `0` | `1bb0107b47269c2a977e43d77fbea824bf558f905a4508ea021f0ac1bc54d898` | Bản nén `6868/QĐ-ĐHCNGTVT` từ `itc.utt.edu.vn/wp-content/uploads/2025/09/2c674-cntt.pdf`. | `NEEDS_OCR` | Trùng nội dung #11 *(ưu tiên #11)* |
| 13 | `n399_item_2_att_0.pdf` | `1,505,602` | 6 | `0/6` / `6` / `0` | `9342386d7471b3426362d5d54111ce48520698385a0705df4531756c2e5b0973` | `6500/QĐ-ĐHCNGTVT` (20/08/2024) — Chuẩn đầu ra Ngoại ngữ *(theo log `generate_active_115_root_cause.py`)*. Nguồn: `daotao` (`n399`). | `NEEDS_OCR` | **`733961e9`** `1892/QĐ-ĐHCNGTVT-ĐT` *(phần Ngoại ngữ — ghép #11 phủ 3/3 Q&A)* |
| 14 | `giang_vien_a15896_att_0.pdf` | `6,101,321` | 22 | `0/22` / `22` / `0` | `e647e310f4d9193184fbf7aa687d5f4e5b4e4c29125ddd32429bd4704bfef819` | `332/QĐ-ĐHCNGTVT` (12/01/2024) — Chế độ làm việc giảng viên *(theo log `scratch/`)*. Nguồn: `daotao` (`a15896`). | `NEEDS_OCR` | **`1de3c093`** `689/QD-DHCNGTVT-KHCN` (`5` act / `0` hold / `5` links) |
| 15 | `n399_item_0_att_0.pdf` | `7,757,189` | 15 | `0/15` / `15` / `0` | `3ed84d5d9e2238aaa5ba747ec5820d1b18c7006d1eda9aab9b0b886ecfe88d40` | Quy định đánh giá điểm rèn luyện UTT *(tên tệp decode `Q-nh-gi-i-m-r-n-luy-n-UTT.pdf`, chưa rõ số hiệu/năm)*. Nguồn: `daotao` (`n399`). | `NEEDS_OCR` | **`e88982d8`** `921/TB-CTHSSV-2024` (`3` act / `0` hold / `3` links) |
| 16 | `n399_item_3_att_5.pdf` | `3,317,817` | 10 | `0/10` / `10` / `0` | `a9093ca50b01c758a7109a3479de91bcfdf03a478f0d1585607fb6e4e737fa8e` | `5172/QĐ-ĐHCNGTVT` (10/08/2023) — Đánh giá ĐRL 2023 *(theo log `scratch/`)*. Nguồn: `daotao` (`n399`). | `NEEDS_OCR` | Cùng nhóm ĐRL với #15 *(cần kiểm tra bản mới hơn trước khi nạp)* |
| 17 | `gvcn_2023_07.pdf` | `18,901,025` | 13 | `0/13` / `13` / `0` | `258808372ca99443881d74d56e480d55c18a15687276383b24aa6671bcd777e1` | `4696/QĐ-ĐHCNGTVT` (25/04/2023) — Quy định GVCN-CVHT *(theo log `dump_55_full.txt`, Điều 6 Trang 4)*. | `NEEDS_OCR` | `NOT_IN_DB_SCOPE` *(bổ trợ xử lý `STT 52` thông báo cho gia đình)* |
| 18 | `n399_item_3_att_6.pdf` | `3,789,699` | 7 | `0/7` / `7` / `0` | `9d09d58b815aa83d06f5bbc98b3da37bd145991b1c28580457497e77c6bee99a` | Quy định Ban cán sự lớp *(tên tệp decode `6.-q---ban-c--n-s----l---p.pdf`, chưa rõ số hiệu)*. Nguồn: `daotao` (`n399`). | `NEEDS_OCR` | `NOT_IN_DB_SCOPE` |
| 19 | `n399_item_3_att_7.pdf` | `1,155,093` | 2 | `0/2` / `2` / `0` | `2c7bd94989eaf98893e8cdb0f96243923cd84cdb345c514d59e39763050d5d31` | Nội quy sinh viên *(tên tệp decode `10.-n---i-quy-sinh-vi--n.pdf`, chưa rõ số hiệu)*. Nguồn: `daotao` (`n399`). | `NEEDS_OCR` | `NOT_IN_DB_SCOPE` *(bổ trợ `542/TB-CTHSSV-2024`)* |
| 20 | `van_hoa_hoc_duong_09.pdf` | `2,528,342` | 8 | `0/8` / `8` / `0` | `b2ef7770858903bf05612d3c15f5d52f889e6004e217f3587c827ab3a740cf08` | Văn hóa học đường *(chưa có URL decode trong `deep_utt_pdfs_text.txt`, chưa rõ số hiệu/ngày)*. | `NEEDS_OCR` | Có thể bổ trợ `a5856707` `542/TB-CTHSSV-2024` (`2` act / `2` links) |

*(Ghi chú: 20/20 tệp đều được băm bằng `XuLyTepTaiLieu.tinh_ma_bam_sha256`; kết quả JSON lưu tại `scratch/p2cd6_2a/d6_2a_inventory.json`.)*

---

## 3. Phần 2 — Giải phẫu 6 Câu Benchmark Chưa Đạt (`14/20` → `?/20`)

Theo nhật ký `PHA 2C-D5A-R1` (`12/20`, thiếu 8 câu `CH-004, CH-006, CH-007, CH-013, CH-014, CH-015, CH-017, CH-019`), sau đó `D5b-2` tăng `+CH-015` (`13/20`) và `D5d-3C` tăng `+CH-014` (`14/20`). **6 câu còn lại đang trả `THIEU_CAN_CU`:**

| Mã câu | Nguyên văn câu hỏi | `tai_lieu_dich` | Nguyên nhân đang trả `THIEU_CAN_CU` | 20 PDF sẵn có giải quyết trực tiếp? |
|---|---|---|---|---|
| **`CH-004`** | Thời gian tối đa để sinh viên hoàn thành chương trình đào tạo đại học là bao lâu? | Quy chế đào tạo đại học UTT | **`1710/QĐ-ĐHCNGTVT` ĐÃ LÀ `DB_PHYSICAL` và CÓ `4` đoạn chứa `"thời gian tối đa"`**, nhưng DB có **`0` Q&A** khớp trực tiếp → phải fallback BM25 và bị Guard/truy xuất loại. | **Không cần PDF mới** *(lỗi truy xuất/Guard/thiếu Q&A trên `1710` đã nạp)* |
| **`CH-006`** | Điểm F có được tính vào điểm trung bình chung học kỳ không? | Quy chế đào tạo đại học UTT | **`1710` ĐÃ CÓ `3` đoạn chứa `"điểm F"`**; Q&A `ac23ef00` (`CON_HIEU_LUC`) lại hỏi về **điểm trung bình tích lũy** (không phải *học kỳ*) nên bị lệch ý định/Guard chặn. | **Không cần PDF mới** *(đã có trong `1710`)* |
| **`CH-007`** | Quy định về việc chuyển ngành, chuyển cơ sở đào tạo của sinh viên? | Quy chế đào tạo đại học UTT | **`1710` ĐÃ CÓ `1` đoạn chứa `"chuyển cơ sở"`**; Q&A `a8684a92` (`CON_HIEU_LUC`) chỉ hỏi **chuyển ngành** (thiếu vế *chuyển cơ sở đào tạo*) nên bị đa ý định/Guard chặn. | **Không cần PDF mới** *(đã có trong `1710`)* |
| **`CH-013`** | Hạn nộp học phí học kỳ I năm học 2024-2025 là ngày nào? | Thông báo thu học phí HK I 2024–2025 | Q&A `0050c98c` đang **`CHO_RA_SOAT`**, gắn `456/TB-DHCNGTVT-TCKT` **thiếu PDF gốc** *(chỉ có ảnh `hoc_phi_2026_2027_table.png`, không phải PDF 2024–2025)*. | **KHÔNG** |
| **`CH-017`** | Thời gian ĐKHP kỳ phụ hè cho sv khóa 73 khi nào mở? | Thông báo lịch đăng ký học phần hè | **`0` Q&A**; hỏi **khóa 73** (ngoài phạm vi `1710` K75+) và hỏi **lịch mở cụ thể** (cần Thông báo lịch ĐKHP hè riêng). `4648/QĐ` 2023 không chứa ngày mở cụ thể của từng kỳ. | **KHÔNG** |
| **`CH-019`** | Thủ tục xin cấp lại mật khẩu tài khoản học vụ tại TTCNTT? | Sổ tay sinh viên UTT | Q&A `1a7481f9` (`CON_HIEU_LUC`) gắn `782/HD-ĐT-2024` **thiếu PDF gốc**. | **KHÔNG** |

**Dự báo tác động điểm Benchmark:**
- Chỉ nạp PDF từ `scratch/official_pdfs/`: **`14/20 → 14/20` (`+0`)**.
- Chẩn đoán & xử lý 3 câu `1710` (`CH-004`, `CH-006`, `CH-007`): tiềm năng **`14/20 → 17/20` (`+3`)**.

---

## 4. Phần 3 — Đánh giá Nhanh Q&A Liên kết & Xếp hạng Top 3 Gói cho `PHA 2C-D6-2B`

### 4.1. Đánh giá sơ bộ Q&A liên kết trên Staging `5435`
- **`1545/QĐ-ĐHCNGTVT` (1 Q&A `be49ddae`):** Hỏi về hệ đào tạo từ xa (Blended Learning). Rủi ro chính: trộn phạm vi với ĐHCQ (`1710`) nếu không có Guard tách hệ đào tạo từ xa ↔ chính quy.
- **`1892/QĐ-ĐHCNGTVT-ĐT` (3 Q&A `91c5966c`, `a0792008`, `ae8f45ae`):** 2 câu Ngoại ngữ (Bậc 3/6, Placement Test) + 1 câu CNTT (Chuẩn kỹ năng CNTT cơ bản). Q&A hiện dẫn số hiệu cũ `1892`, cần đối chiếu/cập nhật sang **`6500/QĐ`** (Ngoại ngữ, 20/08/2024) và **`6868/QĐ`** (CNTT, 05/09/2025 — lưu ý kiểm tra MOS 3 bài).
- **`3789/QĐ-ĐHCNGTVT` (4 Q&A):** NCKH sinh viên & giảng viên (có số tiền thưởng `3/2/1` triệu, định mức giờ NCKH — cần đối chiếu từng số liệu sau khi OCR 23 trang).
- **`689/QD-DHCNGTVT-KHCN` (5 Q&A):** Định mức giờ chuẩn giảng viên (`270` giờ, giảm `80%/70%`, ĐATN `15` giờ — nhiều số liệu trong `332/QĐ` khác hẳn, vd. log `scratch/` ghi ĐATN/KLTN `7,5` giờ!). Cần OCR 22 trang và sửa mạnh + Guard tách giảng viên vs sinh viên.
- **`845/QĐ-ĐHCNGTVT-VP` (5 Q&A):** Một cửa điện tử (`24–48` giờ, `4` giờ kiểm tra). **Chưa đủ nguồn** vì `mot_cua_a16171_att_0.pdf` chỉ là phụ lục ảnh chụp 872 chars.
- **`921/TB-CTHSSV-2024` (3 Q&A):** Điểm rèn luyện (thang 100, xếp loại). Cần OCR `n399_item_0` (15p) / `n399_item_3_att_5` (10p) và xác định bản mới nhất + điều chỉnh Guard `G5`.

### 4.2. Bảng xếp hạng Top 3 Gói đề xuất cho `PHA 2C-D6-2B`

| Hạng | Tên gói đề xuất | Nguồn / Nhu cầu OCR | Q&A `CON_HIEU_LUC` mở khóa | Tác động Benchmark | Độ phức tạp & Guard mới |
|---:|---|---|---:|---:|---|
| **1** | **`D6-2B-Opt1`: Gói `1710-Bench` (`CH-004`, `CH-006`, `CH-007`)** | Đã có `1710` `DB_PHYSICAL` (**`0` OCR**, **`0` PDF mới**) | Giữ `125` *(cải thiện trả lời 3 câu benchmark)* | **`14/20 → 17/20` (`+3`)** | **Thấp–Trung bình:** Chẩn đoán truy xuất BM25/Guard/đa ý định trên `1710`; không cần thay đổi PDF. |
| **2** | **`D6-2B-Opt2`: Gói `1545/QĐ-ĐHCNGTVT` (Đào tạo từ xa)** | `SOURCE_READY` (`37/37` text, **`0` OCR**) | **`+1`** Q&A (`be49ddae`) | `14/20` (`+0`) | **Thấp:** Sửa tối thiểu 1 Q&A + Guard tách ĐTTX (`1545`) ↔ ĐHCQ (`1710`). |
| **3** | **`D6-2B-Opt3`: Gói Chuẩn đầu ra (`6868/QĐ` + `6500/QĐ`)** | `NEEDS_OCR` nhẹ (**`12` trang** scan tổng cộng: 6 + 6) | **`+3`** Q&A (`1892/QĐ` cũ) | `14/20` (`+0`) | **Trung bình:** OCR 12 trang + proofread; cập nhật 3 Q&A từ `1892` sang `6868`/`6500`; Guard tách chuẩn đầu ra ↔ IELTS tuyển sinh. |

*(Các gói `NEEDS_OCR` nặng hơn: `3789` = 23p / `+4` Q&A; `332` giảng viên = 22p / `+5` Q&A; `921` ĐRL = 15p / `+3` Q&A — nên để sau Top 3.)*

---

## 5. `DECISIONS NEEDED FROM OWNER`

Đề nghị Chủ dự án chọn **1 gói** để triển khai tiếp ở **`PHA 2C-D6-2B`**:
1. **`D6-2B-Opt1` (Khuyến nghị ưu tiên điểm Benchmark):** Chẩn đoán & xử lý `CH-004`, `CH-006`, `CH-007` trên `1710/QĐ-ĐHCNGTVT` để nâng benchmark lên **`17/20`**, không cần OCR hay nạp PDF mới.
2. **`D6-2B-Opt2` (Ưu tiên nạp PDF sạch nhanh nhất):** Triển khai `1545/QĐ-ĐHCNGTVT` (`SOURCE_READY`, 37/37 text) trên cụm cô lập `5438` kèm Guard tách ĐTTX ↔ ĐHCQ.
3. **`D6-2B-Opt3` (Ưu tiên mở khóa Q&A sinh viên với chi phí OCR thấp nhất):** OCR 12 trang `6868/QĐ` (CNTT) + `6500/QĐ` (Ngoại ngữ) thay thế `1892/QĐ-ĐHCNGTVT-ĐT` (`+3` Q&A).
