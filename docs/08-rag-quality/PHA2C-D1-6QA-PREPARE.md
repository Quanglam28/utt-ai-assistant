# UTT AI ASSISTANT — PHA 2C-D1: HỒ SƠ CHUẨN BỊ SỬA NỘI DUNG & GẮN NGUỒN 6 Q&A TỪ PDF 1710

- **Trạng thái Pha 2C-D1:** `READY_FOR_APPROVAL_WITH_GATE_NOTES` (`STT 71, 73, 74, 109, 138` sẵn sàng dữ liệu + nguồn + E2E; `STT 52` sẵn sàng dữ liệu + nguồn nhưng **vẫn bị Guard runtime chặn chủ đích tại `phan_dinh_khoa.py:500–502`** do PDF 1710 không đề cập trực tiếp tới "gia đình/phụ huynh/người thân").
- **Tác động lên Staging `127.0.0.1:5435`:** `ZERO WRITE` (`0` INSERT / UPDATE / DELETE / DDL / ALTER ROLE trên `utt_ai_assistant_staging`).
- **Tài liệu nguồn duy nhất sử dụng:** `d:\UTT  CHATBOX\du_lieu\QUYET_DINH_1710_QD_DHCNGTVT.pdf`
  - `tai_lieu_id`: `437e269e-8acc-4cca-8973-aa1cdb9bf4d9`
  - `phien_ban_id`: `0bfb5194-97e0-4e31-84d3-1deef5e75253`
  - `SHA-256` tệp PDF gốc: `1e478b5b1f01365b5560d0fa93af31f71e72e2d1219a5cc95c81828aca802bab` (30 trang ảnh scan; 30 đoạn `doan_tai_lieu` trong PostgreSQL trích xuất từ OCR `du_lieu/toan_van_1710.txt`).

---

## 1. XÁC MINH STAGING `5435` (READ-ONLY) & TRẠNG THÁI `tep_tai_lieu`

### 1.1. Bất biến dữ liệu Staging `5435` (đối soát lại sau toàn bộ kiểm thử cô lập `5438`)

| Hạng mục | Giá trị xác minh (`READ-ONLY`) | Ghi chú |
|---|---|---|
| Đích PostgreSQL | `127.0.0.1:5435` / `utt_ai_assistant_staging` | `system_identifier = 7714358299993459420` |
| Tổng Q&A (`kho_hoi_dap`) | `150` (`123 CON_HIEU_LUC` / `27 CHO_RA_SOAT`) | SHA-256 nội dung 150 câu: `9d5a6f03232a308c3386c8727e2092dfd8b734a421abe608c826a8b6bde8d27c` |
| Liên kết nguồn (`hoi_dap_nguon`) | `157` | `6` Q&A mục tiêu hiện đều có `0` liên kết |
| STT 91 (`07185dd2-2d22-4869-91a7-ac3b06b21355`) | `CHO_RA_SOAT`, `0` liên kết | Bất khả xâm phạm |
| Dữ liệu hội thoại (`phien` / `tin_nhan` / `trich_dan`) | `10984` / `22470` / `6111` | Không đổi trước và sau Pha 2C-D1 |
| Bảng `audit_ops` (`approved_releases` / `audit_runs` / `audit_events`) | `2` / `2` / `2` | Giữ nguyên Phase 1 + Phase 2b-P2; không phát sinh bản ghi mới |
| Bảng `tep_tai_lieu` | `0` | Chưa nạp bản ghi; không tự ý nạp |
| Dịch vụ Runtime Staging (`8001` / `5174`) | `HTTP 200` / `HTTP 200` | `BAT_LLM=False`, `FAISS_ACTIVE=False`, `DONG_BANG_KHO_TRI_THUC=True` |

### 1.2. Chẩn đoán nguyên nhân `tep_tai_lieu = 0` đối với `1710/QĐ-ĐHCNGTVT` & Thiết kế chuẩn hóa

- **Nguyên nhân gốc:** Script `backend/nap_quy_che_1710.py` tạo `TaiLieu`, `PhienBanTaiLieu` (`ngay_ban_hanh=2024-03-12`, `trang_thai_hieu_luc='DA_XAC_MINH_HIEU_LUC'`), `DoanTaiLieu`, nhưng không chèn dòng vào bảng `tep_tai_lieu` (tương tự `nap_du_lieu_chinh_thuc_step4_7.py` cũng không gắn tệp vật lý PDF cho 1710). Hiện runtime chấp nhận `1710` qua danh sách trắng mã nguồn `SO_HIEU_CO_TEP_GOC_XAC_MINH = {"1710/QĐ-ĐHCNGTVT"}` trong `backend/ung_dung/tao_cau_tra_loi/ung_vien_rag.py`.
- **Lưu ý lược đồ DB thực tế (`phien_ban_tai_lieu` vs `tep_tai_lieu`):** Bảng `tep_tai_lieu` tham chiếu tới `phien_ban_tai_lieu(ma_phien_ban)` qua cột `phien_ban_id` (với các cột `ma_tep`, `phien_ban_id`, `ten_tep_goc`, `loai_tep`, `duong_dan_luu`, `kich_thuoc_bytes`, `ma_bam_sha256`, `thoi_gian_tai_len`). Cột liên kết ngược từ `phien_ban_tai_lieu` không tồn tại.
- **Đề xuất chuẩn hóa cho pha DBA riêng (KHÔNG thực thi ở 2C-D1, KHÔNG mở khóa 28 văn bản chưa có PDF):** Bổ sung đúng 1 bản ghi `tep_tai_lieu` gắn với `phien_ban_id = '0bfb5194-97e0-4e31-84d3-1deef5e75253'`, `ten_tep_goc = 'QUYET_DINH_1710_QD_DHCNGTVT.pdf'`, `loai_tep = 'application/pdf'`, `duong_dan_luu = 'du_lieu/QUYET_DINH_1710_QD_DHCNGTVT.pdf'`, `ma_bam_sha256 = '1e478b5b1f01365b5560d0fa93af31f71e72e2d1219a5cc95c81828aca802bab'`. Giữ nguyên chặn 28 văn bản chưa có tệp gốc xác minh.

---

## 2. CHI TIẾT RÀ SOÁT & ĐÁP ÁN THAY THẾ CHO 6 Q&A (`STT 52, 71, 73, 74, 109, 138`)

Băm chuẩn hóa tập 6 `ma_qa`:
- `qa6_sha256`: `4a703eaf45ff4ee82995c8c9ddbb6b16b7ff8bf240136cf2ac8fae929a05f62b`
- `pairs18_sha256`: `60e927e22898d01704f8007941869925b9fd76cb2d73f010cbec986bc0742780` (`18` cặp `qa_id:doan_id`, `0` trùng lặp với `157` liên kết hiện có).

### 2.1. Bảng tổng hợp 6 Q&A & kết quả kiểm định nguyên tử

| STT | `ma_qa` | Sai sót / thiếu sót ở DB hiện tại | Mức sửa & `dieu_khoan` / `so_trang` | Số link mới (`1710`) | Claim Check (`phan_tich_va_kiem_chung_phat_bieu`) | `BoDanhGiaCanCu` (`kiem_tra_ung_vien_qa`) |
|---:|---|---|---|---:|---|---|
| **52** | `e26da540-1606-4030-bde2-1269a3b7f8dc` | Bản hiện tại đã bám Đ11 K3 nhưng cần chốt phạm vi `từ khóa 75 về sau` và chuyển `không đề cập` -> `không quy định`, không suy diễn "không bao giờ gửi" | `Điều 11` / `22` | `2` (`p.1, p.22`) | **PASS** (`ALL_CLAIMS_SUPPORTED`, `1/1`) | **BLOCKED (Chủ đích Guard)** — `phan_dinh_khoa.py:500–502` |
| **71** | `da390703-e30a-4f03-a85f-61ee3f3f0e56` | Thiếu phạm vi `từ khóa 75 về sau`; thiếu giới hạn **`05 lần` đối với CTĐT `4,5 năm đến 5 năm`** (Đ11 K1b); bản cũ ghi `"24 tín chỉ"` lệch chữ với PDF (`"vượt quá 24;"`) | `Điều 11` / `22` | `2` (`p.1, p.22`) | **PASS** (`ALL_CLAIMS_SUPPORTED`, `7/7`) | **PASS** (`Hợp lệ`) |
| **73** | `4a08050d-1edc-492d-8bbe-1d68c5d3681e` | Ghi sai `"từ khóa tuyển sinh năm 2024"` thay cho `từ khóa 75 về sau`; kèm ghi chú chưa kiểm chứng `"trước 2024 tối thiểu 14 tín chỉ"` (`368/QĐ` chưa có PDF); thiếu Điểm c (`HBKKHT`) | `Điều 7` / `8` | `2` (`p.1, p.8`) | **PASS** (`ALL_CLAIMS_SUPPORTED`, `0/0`) | **PASS** (`Hợp lệ`) |
| **74** | `df6b864a-39ba-4df5-8ac2-fced15d42e00` | Thiếu 2 trường hợp kỷ luật buộc thôi học tại **Điều 20** (Khoản 2: `thi hộ hoặc nhờ người thi hộ lần thứ hai`; Khoản 5: `hồ sơ, văn bằng, chứng chỉ giả` + `thu hồi, huỷ bỏ` văn bằng) và quyền bảo lưu chuyển `VLVH/từ xa` theo **Đ11 K3** | `Điều 2, Điều 11, Điều 20` / `22` | `4` (`p.1, p.3, p.22, p.28`) | **PASS** (`ALL_CLAIMS_SUPPORTED`, `7/7`) | **PASS** (`Hợp lệ`) |
| **109** | `56911e66-c82c-4e42-9308-f658fb9f4c3c` | **Ảo giác nguồn:** bịa câu `"Trường hợp nghỉ do thi hành nghĩa vụ quân sự không tính vào thời gian học chính thức tối đa"` (không có trong 1710); thiếu `K75+`, miễn trừ liên thông (Đ2 K5), và phân biệt hạn nộp đơn `02 tuần` / `04 tuần` (Đ15 K4–K5); **4 biến thể thủ tục lệch ý định** | `Điều 15, Điều 2` / `25` | `3` (`p.1, p.3, p.25`) | **PASS** (`ALL_CLAIMS_SUPPORTED`, `3/3`) | **PASS** (`Hợp lệ`) |
| **138** | `cb34050e-4659-49e7-b5fc-a5bd04d6d1ec` | **Sai sự thật quy chế:** ghi `"Có chứng chỉ ... Giáo dục thể chất"` (Đ9 K3.4b + Đ14 K2a: GDQP-AN cấp chứng chỉ, **GDTC chỉ xác nhận hoàn thành, không cấp chứng chỉ riêng**); thiếu Điểm d (`đơn gửi Phòng Khảo thí và ĐBCLĐT` xét sớm/muộn), thiếu đối chiếu `2,00` tại Đ10 K4 và phạm vi `K75+` | `Điều 14, Điều 10, Điều 9` / `24` | `5` (`p.1, p.15, p.21, p.23, p.24`) | **PASS** (`ALL_CLAIMS_SUPPORTED`, `2/2`) | **PASS** (`Hợp lệ`) |

### 2.2. Nguyên văn đáp án thay thế & Danh sách `18` `doan_id` (`hoi_dap_nguon`)

#### STT 52 (`e26da540-1606-4030-bde2-1269a3b7f8dc`)
- **Câu hỏi gốc:** *Nhà trường có gửi thông báo kết quả học tập hoặc cảnh báo học vụ về cho gia đình không?*
- **Đáp án thay thế:**
  > Theo Điều 11 Khoản 3 Quy chế đào tạo 1710/QĐ-ĐHCNGTVT (áp dụng từ khóa 75 về sau), đối với sinh viên thuộc diện bị buộc thôi học, Phòng Đào tạo có nhiệm vụ trình Hiệu trưởng ra Quyết định thôi học, thông báo tới tài khoản cá nhân của sinh viên, các khoa, viện và có trách nhiệm thông báo tới các sinh viên bị buộc thôi học thuộc khoa, viện quản lý. Quy chế đào tạo 1710/QĐ-ĐHCNGTVT không quy định về việc gửi thông báo kết quả học tập hoặc cảnh báo học vụ về cho gia đình sinh viên.
- **Liên kết nguồn (`2` đoạn):**
  - Trang 1 (`Điều 2` phạm vi K75+): `0b6f5a2b-1361-4b3b-ab57-96c39ad2131b`
  - Trang 22 (`Điều 11 Khoản 3`): `20692b50-75c7-437b-8666-36af7d5b4dd4`
- **Cảnh báo Gate Runtime cho PHA2C-D2:** Khi kiểm thử `BoDanhGiaCanCu.kiem_tra_ung_vien_qa` và E2E ngay cả lúc `STT 52` giả lập kích hoạt `CON_HIEU_LUC`, dòng `phan_dinh_khoa.py:500–502` chặn câu trả lời vì câu hỏi có `"gia đình"` + `"gửi thông báo"` mà văn bản `1710` trang 22 không có từ `"gia đình"`, `"phụ huynh"`, `"người thân"`. Do đó trong `PHA2C-D2`, **khuyến nghị sửa nội dung + gắn 2 nguồn cho STT 52 nhưng vẫn giữ `CHO_RA_SOAT`**, chờ văn bản chính thức về liên hệ gia đình (Sổ tay SV / Quy chế CTSV) hoặc phê duyệt riêng chính sách trả lời câu phủ định quy chế.

#### STT 71 (`da390703-e30a-4f03-a85f-61ee3f3f0e56`)
- **Câu hỏi gốc:** *Sinh viên UTT bị cảnh báo kết quả học tập (cảnh báo học vụ) trong những trường hợp nào?*
- **Đáp án thay thế:**
  > Căn cứ Điều 11 Khoản 1 Quy chế đào tạo 1710/QĐ-ĐHCNGTVT (áp dụng đối với các khóa tuyển sinh từ khóa 75 về sau), việc cảnh báo học tập được thực hiện vào cuối mỗi học kỳ chính nếu sinh viên thuộc một trong các điều kiện sau: a) Tổng số tín chỉ không đạt trong học kỳ vượt quá 50% khối lượng đã đăng ký học trong học kỳ đó, hoặc tổng số tín chỉ nợ đọng từ đầu khóa học vượt quá 24; b) Số lần cảnh báo kết quả học tập của mỗi sinh viên không vượt quá 04 lần đối với chương trình đào tạo có kế hoạch học tập chuẩn toàn khóa từ 4 năm trở xuống, không vượt quá 05 lần đối với chương trình đào tạo có kế hoạch học tập chuẩn toàn khóa từ 4,5 năm đến 5 năm, nhưng không vượt quá 02 lần liên tiếp.
- **Liên kết nguồn (`2` đoạn):**
  - Trang 1: `0b6f5a2b-1361-4b3b-ab57-96c39ad2131b`
  - Trang 22 (`Điều 11 Khoản 1`): `20692b50-75c7-437b-8666-36af7d5b4dd4`

#### STT 73 (`4a08050d-1edc-492d-8bbe-1d68c5d3681e`)
- **Câu hỏi gốc:** *Sinh viên UTT được đăng ký tối thiểu và tối đa bao nhiêu tín chỉ trong một học kỳ chính?*
- **Đáp án thay thế:**
  > Căn cứ Điều 7 Khoản 2 Quy chế đào tạo 1710/QĐ-ĐHCNGTVT (áp dụng đối với các khóa tuyển sinh từ khóa 75 về sau), khối lượng đăng ký học tập của sinh viên trong mỗi học kỳ phải đảm bảo: a) Khối lượng tối thiểu không ít hơn 2/3 khối lượng trung bình một học kỳ theo kế hoạch học tập chuẩn (trừ học kỳ cuối khóa); b) Khối lượng tối đa không vượt quá 3/2 khối lượng trung bình một học kỳ theo kế hoạch học tập chuẩn; c) Sinh viên chính quy muốn xét, cấp học bổng khuyến khích học tập phải đảm bảo số tín chỉ tối thiểu theo quy định của Trường.
- **Liên kết nguồn (`2` đoạn):**
  - Trang 1: `0b6f5a2b-1361-4b3b-ab57-96c39ad2131b`
  - Trang 8 (`Điều 7 Khoản 2`): `18f4b794-1d1d-4520-8b2d-1640436a9f4e`

#### STT 74 (`df6b864a-39ba-4df5-8ac2-fced15d42e00`)
- **Câu hỏi gốc:** *Sinh viên bị buộc thôi học trong những trường hợp cụ thể nào theo quy chế tín chỉ UTT?*
- **Đáp án thay thế:**
  > Căn cứ Quy chế đào tạo 1710/QĐ-ĐHCNGTVT (áp dụng từ khóa 75 về sau), sinh viên bị buộc thôi học trong các trường hợp sau: 1) Theo Điều 11 Khoản 2: a) Có số lần cảnh báo kết quả học tập vượt quá giới hạn quy định tại Điều 11 Khoản 1 (quá 04 lần với chương trình có kế hoạch học tập chuẩn toàn khóa từ 4 năm trở xuống, quá 05 lần với chương trình từ 4,5 năm đến 5 năm, hoặc quá 02 lần liên tiếp); b) Vượt quá thời gian tối đa được phép học tại Trường theo Điều 2 Khoản 5 (02 lần thời gian theo kế hoạch học tập chuẩn toàn khóa, có giảm trừ tương ứng khối lượng được miễn trừ đối với sinh viên học liên thông). Lưu ý theo Điều 11 Khoản 3, sinh viên đại học chính quy bị buộc thôi học theo hai điểm trên được bảo lưu kết quả đã tích lũy và có thể xin xét chuyển sang hình thức vừa làm vừa học hoặc đào tạo từ xa tương ứng nếu còn thời gian theo quy định. 2) Theo Điều 20: a) Thi hộ hoặc nhờ người thi hộ vi phạm lần thứ hai (Điều 20 Khoản 2); b) Sử dụng hồ sơ, văn bằng, chứng chỉ giả làm điều kiện trúng tuyển hoặc điều kiện tốt nghiệp, đồng thời văn bằng tốt nghiệp nếu đã được cấp sẽ bị thu hồi, huỷ bỏ (Điều 20 Khoản 5).
- **Liên kết nguồn (`4` đoạn):**
  - Trang 1: `0b6f5a2b-1361-4b3b-ab57-96c39ad2131b`
  - Trang 3 (`Điều 2 Khoản 5`): `6444cadc-c5a7-4a3a-adb6-796d342c41e3`
  - Trang 22 (`Điều 11 Khoản 2, 3`): `20692b50-75c7-437b-8666-36af7d5b4dd4`
  - Trang 28 (`Điều 20 Khoản 2, 5`): `aba1fad6-037b-47a7-804c-740b39aeacfd`

#### STT 109 (`56911e66-c82c-4e42-9308-f658fb9f4c3c`)
- **Câu hỏi gốc:** *Thời gian nghỉ học tạm thời (bảo lưu) của sinh viên được kéo dài tối đa bao lâu?*
- **Đáp án thay thế:**
  > Căn cứ Điều 15 Khoản 2 và Điều 2 Khoản 5 Quy chế đào tạo 1710/QĐ-ĐHCNGTVT (áp dụng từ khóa 75 về sau), Quy chế không quy định một số năm cố định riêng cho thời gian nghỉ học tạm thời; riêng thời gian nghỉ học tạm thời vì nhu cầu cá nhân phải được tính vào thời gian học chính thức tối đa tại Trường là không vượt quá 02 lần thời gian theo kế hoạch học tập chuẩn toàn khóa đối với mỗi hình thức đào tạo (giảm tương ứng với khối lượng được miễn trừ đối với sinh viên liên thông). Lưu ý phân biệt với thời hạn nộp đơn thủ tục tại Điều 15 Khoản 4 và Khoản 5: sinh viên nộp đơn xin nghỉ học tạm thời trước kỳ học mới 02 tuần, và khi muốn trở lại học tập tiếp phải viết đơn gửi ít nhất 04 tuần trước khi bắt đầu học kỳ mới (kèm giấy xác nhận hoàn thành nhiệm vụ nếu được điều động vào lực lượng vũ trang hoặc xác nhận không vi phạm pháp luật đối với các trường hợp còn lại).
- **Liên kết nguồn (`3` đoạn):**
  - Trang 1: `0b6f5a2b-1361-4b3b-ab57-96c39ad2131b`
  - Trang 3 (`Điều 2 Khoản 5`): `6444cadc-c5a7-4a3a-adb6-796d342c41e3`
  - Trang 25 (`Điều 15`): `d4429c00-c0bb-499f-8847-eb4b0cd73ba6`
- **Ghi nhận biến thể lệch ý định (`bien_the_cau_hoi`):** STT 109 có `4/7` biến thể hỏi **thủ tục/quy trình** (`18bf452b-938b-45a0-be51-827b99b0e9a5`, `3f2b08bb-aba1-4f5a-83db-37adcf6179e2`, `415a4311-a1b5-4934-9c65-8481c57b738d`, `928cf164-5fff-4e5d-9dfa-f37f2a131814`) thay vì **thời gian tối đa** (`1dd7f5c4-...`, `58cf446d-...`, `7e3fae9f-...`). Kiểm thử thực tế chứng minh Guard runtime hiện hành đã chặn không để STT 109 cướp câu hỏi thủ tục bảo lưu; ở gói dọn sạch dữ liệu sau này nên tách hoặc vô hiệu hóa 4 biến thể lệch ý định khỏi STT 109.

#### STT 138 (`cb34050e-4659-49e7-b5fc-a5bd04d6d1ec`)
- **Câu hỏi gốc:** *Điều kiện về điểm GPA tích lũy và các tiêu chí để được công nhận tốt nghiệp đại học UTT?*
- **Đáp án thay thế:**
  > Căn cứ Điều 14, Điều 10 Khoản 4 và Điều 9 Khoản 3.4b Quy chế đào tạo 1710/QĐ-ĐHCNGTVT (áp dụng từ khóa 75 về sau), sinh viên được xét và công nhận tốt nghiệp khi có đủ các điều kiện sau: a) Tích lũy đủ học phần, số tín chỉ và hoàn thành các nội dung bắt buộc theo yêu cầu của chương trình đào tạo, đạt chuẩn đầu ra của chương trình đào tạo: đạt các học phần và được cấp Chứng chỉ Giáo dục Quốc phòng - An ninh; đạt các học phần Giáo dục thể chất (được xác nhận hoàn thành chương trình Giáo dục thể chất, không cấp chứng chỉ riêng); đạt chuẩn đầu ra về ngoại ngữ, tin học theo quy định của Trường; b) Điểm trung bình tích lũy của toàn khóa học đạt từ trung bình trở lên, tức từ 2,00 trở lên theo thang điểm 4 tại Điều 10 Khoản 4; c) Tại thời điểm xét tốt nghiệp không bị truy cứu trách nhiệm hình sự hoặc không đang trong thời gian bị kỷ luật ở mức đình chỉ học tập; d) Có đơn gửi Phòng Khảo thí và đảm bảo chất lượng đào tạo đề nghị xét tốt nghiệp nếu đủ điều kiện tốt nghiệp sớm hoặc muộn so với thời gian thiết kế của khóa học.
- **Liên kết nguồn (`5` đoạn):**
  - Trang 1: `0b6f5a2b-1361-4b3b-ab57-96c39ad2131b`
  - Trang 15 (`Điều 9 Khoản 3.4b`): `9272a128-bfc7-484b-8fcb-6ccec511e440`
  - Trang 21 (`Điều 10 Khoản 4`): `64d8903f-b526-4e0d-bcd1-fbf56cb71bf6`
  - Trang 23 (`Điều 14` phần mở đầu Khoản 2): `f8f33fb0-2100-4e93-b6c4-40a997e0e7c1`
  - Trang 24 (`Điều 14` Điểm a–d): `0f812d74-4a47-43ee-baa6-1cab80729915`

---

## 3. KIẾN TRÚC RBAC, TRIGGER & BẢN NHÁP TRIỂN KHAI CHO PHA `PHASE2C-D2`

### 3.1. Vì sao DBA Gate hiện hành (`PHASE2-DBA-P2`) chặn mọi DML của Pha 2C-D2

1. Ràng buộc `approved_releases_operation_code_check` / `consumed_approvals_operation_code_check` / `approved_releases_check1` hiện chỉ cho phép `PHASE1_APPLY`, `PHASE1_UNDO`, `PHASE2_ACTIVATE_QA`, `PHASE2_UNDO_QA`.
2. `utt_migrator` mới chỉ có `UPDATE (trang_thai_hieu_luc, thoi_gian_cap_nhat)` trên `kho_hoi_dap` (`permission denied` nếu sửa `cau_tra_loi`, `dieu_khoan`, `so_trang`).
3. `audit_ops.guard_kho_hoi_dap_p2_dml()` cấm mọi `UPDATE` ngoài `PHASE2_ACTIVATE_QA`/`PHASE2_UNDO_QA` và khóa cứng `cau_tra_loi`, `dieu_khoan`, `so_trang`.
4. `audit_ops.guard_hoi_dap_nguon_dml()` chỉ cho `INSERT` dưới `PHASE1_APPLY` và `DELETE` dưới `PHASE1_UNDO`.
5. `audit_ops.audit_before_image_qa` chưa lưu `dieu_khoan` và `so_trang`, nên `Targeted Undo` cho sửa nội dung cần bảng `audit_ops.audit_before_image_qa_v2`.

### 3.2. Bộ bản nháp đã soạn & kiểm chứng trên PostgreSQL cô lập `5438`

| Tệp dự thảo (trong `scratch/`, chưa áp dụng lên Staging) | Kích thước (bytes) | SHA-256 | Vai trò |
|---|---:|---|---|
| `PHASE2C_D2_DBA_GATE_DRAFT.sql` | `30336` | `cda2b23f29f175bb83fb3c30498262d4b9430b79cd4f574abb8196465d5dabb5` | Mở rộng `operation_code` (`PHASE2C_REVISE_LINK_QA`, `PHASE2C_UNDO_REVISE_QA`), tạo `audit_before_image_qa_v2` (append-only), cấp `UPDATE` theo cột cho `utt_migrator`, giữ nguyên toàn bộ nhánh `PHASE1_*` & `PHASE2_*`, cưỡng chế bất biến bằng `RAISE EXCEPTION` (không phụ thuộc `check_asserts`) |
| `PHASE2C_D2_REVISE_6QA_DRAFT.sql` | `21625` | `57250f9b3fc88879d6ed0b022a9e7c77313f1af844aa0af8eb6d28846a338766` | Sửa `cau_tra_loi`, `dieu_khoan`, `so_trang` của đúng 6 UUID (giữ nguyên `CHO_RA_SOAT` -> `123/27`), chèn đúng `18` liên kết `1710/QĐ-ĐHCNGTVT` (`157 -> 175`), ghi `before-image` & `audit_created_links` |
| `PHASE2C_D2_TARGETED_UNDO_DRAFT.sql` | `3243` | `a797bbe1e51963326bc16c8319daa5596d67aabbbddfe5df2b7c2a377a03bc4a` | Xóa đúng `18` `ma_lien_ket` trong `audit_created_links` của `target_run_id`, khôi phục `cau_tra_loi`, `dieu_khoan`, `so_trang`, `thoi_gian_cap_nhat` từ `audit_before_image_qa_v2` |

- **Ghi chú công cụ ký/chạy `PHA2C-D2`:** Khi triển khai chính thức ở pha sau, cần mở rộng Trusted Runner (`chay_artifact_sql_p2c.py` kế thừa V1/P2) để hỗ trợ `PHASE2C_REVISE_LINK_QA` (ràng buộc `qa6_sha256` + `pairs18_sha256`) và `PHASE2C_UNDO_REVISE_QA` (`target_run_id` + `del_links_sha256`), ký bằng khóa `UTT-OWNER-RSA2048-2026`. Không sửa Runner V1/P2 đã chốt của các pha trước.

---

## 4. KẾT QUẢ KIỂM THỬ TRÊN POSTGRESQL CÔ LẬP `127.0.0.1:5438`

### 4.1. Cổng bảo vệ DB Gate với `SET LOCAL plpgsql.check_asserts = off`
- Áp dụng `PHASE2C_D2_DBA_GATE_DRAFT.sql`: **PASS**.
- `5/5` kiểm thử tấn công bị chặn bởi `RAISE EXCEPTION` (`SQLSTATE=P0001`):
  1. `adhoc_update_kho_hoi_dap` -> `ABORT_UNAPPROVED_DML_ON_KHO_HOI_DAP`
  2. `adhoc_insert_hoi_dap_nguon` -> `ABORT_UNAPPROVED_DML_ON_HOI_DAP_NGUON`
  3. `stt91_update_blocked_under_release` -> `ABORT_GATE_STT91_BLOCKED`
  4. `stt91_link_blocked_under_release` -> `ABORT_GATE_STT91_BLOCKED`
  5. `wrong_doc_link_blocked_under_release` -> `ABORT_GATE_OUT_OF_SCOPE_LINK`
- Thực thi `PHASE2C_D2_REVISE_6QA_DRAFT.sql` dưới `utt_migrator` (`SET LOCAL plpgsql.check_asserts = off`): **COMMIT PASS** -> DB chuyển sang Trạng thái 1 (`150` Q&A = `123/27`, `175` liên kết, `STT 91` `CHO_RA_SOAT` + `0` liên kết).

### 4.2. Bộ kiểm thử Pytest đầy đủ ở Trạng thái 1 (`5438`, `utt_app_runtime`, `BAT_LLM=False`, `FAISS_ACTIVE=False`)
Chạy đồng thời 5 tệp (`test_pha2b_p1_guard_fixes.py`, `test_pha2b_p2_post_activation.py`, `test_boost_root_cause_fixes.py`, `test_an_toan_du_lieu_runtime_staging.py`, `test_pha2b_p2e_cam_thi_du_thi.py`):
- **Kết quả thực tế:** `67 passed, 0 failed` (`46.07s`).

### 4.3. Mô phỏng Trạng thái 2 (sau kích hoạt `129/21`, `175` liên kết) — So sánh E2E Before vs After

| STT | Trạng thái 1 (`CHO_RA_SOAT`) | Trạng thái 2 (Giả lập `CON_HIEU_LUC`) | Nhận xét kiểm chứng |
|---:|---|---|---|
| **52** | `THIEU_CAN_CU` (`0` trích dẫn) | `THIEU_CAN_CU` (`0` trích dẫn) | `tim_kiem_kho_hoi_dap` tìm thấy câu gốc nhưng `BoDanhGiaCanCu` chặn đúng theo `phan_dinh_khoa.py:500–502`; không bịa "không bao giờ gửi" |
| **71** | `DA_TRA_LOI` (`1` trích dẫn `p.22`, qua BM25) | `DA_TRA_LOI` (`2` trích dẫn `p.1, p.22`, qua QA) | Bao phủ đủ `50%`, `24`, `04 lần` (`<=4 năm`), `05 lần` (`4,5–5 năm`), `02 lần liên tiếp`, phạm vi `K75+` |
| **73** | `DA_TRA_LOI` (`2` trích dẫn `p.7, p.8`, qua BM25) | `DA_TRA_LOI` (`2` trích dẫn `p.1, p.8`, qua QA) | Đã loại `"năm 2024)"` và `"14 tín chỉ"` chưa xác minh; bổ sung Điểm c (`HBKKHT`) |
| **74** | `DA_TRA_LOI` (`2` trích dẫn `p.22, p.28`, qua BM25) | `DA_TRA_LOI` (`4` trích dẫn `p.1, p.3, p.22, p.28`, qua QA) | Bao phủ đủ Đ11 K2, Đ2 K5 (liên thông giảm trừ), Đ11 K3 (chuyển `VLVH/từ xa`), Đ20 K2 (`thi hộ lần 2`), Đ20 K5 (`văn bằng giả` + `thu hồi`) |
| **109** | `DA_TRA_LOI` (`2` trích dẫn `p.25, p.3`, qua BM25) | `DA_TRA_LOI` (`3` trích dẫn `p.1, p.3, p.25`, qua QA) | Đã xóa ảo giác nghĩa vụ quân sự; tách bạch `02 lần` thời gian học tối đa vs hạn nộp đơn `02 tuần`/`04 tuần` |
| **138** | `DA_TRA_LOI` (`2` trích dẫn `p.23, p.24`, qua BM25) | `DA_TRA_LOI` (`4` trích dẫn `p.1, p.15, p.21, p.23`, qua QA) | Đã sửa sai `"chứng chỉ GDTC"` -> `"xác nhận hoàn thành... không cấp chứng chỉ riêng"`; bổ sung `2,00` (Đ10 K4) & đơn `Phòng KT&ĐBCLĐT` (Đ14 K2d) |

### 4.4. Kiểm thử phòng vệ (Phạm vi khóa, Biến thể, Multi-intent, RBAC, STT 91) & Targeted Undo
- **Phạm vi khóa / Từ xa / So sánh (`6/6`):** `K74_tinch`, `K73_canhbao`, `MSV73_buocthoihoc`, `MSV74_baoluu`, `TUXA_totnghiep`, `SOSANH_tinch` -> `6/6` đều trả `THIEU_CAN_CU` (không rò quy định `1710`).
- **Biến thể thủ tục STT 109 & Multi-intent (`2/2`):** `"Thủ tục đăng ký bảo lưu..."` không bị cướp bởi STT 109 (trả `DA_TRA_LOI` với `02 tuần` và `04 tuần` từ BM25 1710); câu ghép cảnh báo + bảo lưu trả đủ hai ý (`50%` và `02 lần`/tối đa).
- **RBAC `NOI_BO_CAN_BO` (`2/2`):** Câu hỏi cán bộ/chi tiêu nội bộ không token cán bộ -> `2/2` trả `THIEU_CAN_CU` (`0` rò rỉ).
- **Bảo vệ STT 91:** `tim_kiem_kho_hoi_dap` trả `None`; câu hỏi K74 về học lại điểm F trả `THIEU_CAN_CU`; giữ `CHO_RA_SOAT` và `0` liên kết.
- **Targeted Undo (`PHASE2C_D2_TARGETED_UNDO_DRAFT.sql`):** Thực thi dưới `utt_migrator` (`check_asserts=off`) trên `5438` thành công; khôi phục chính xác `(150, 123, 27, '9d5a6f03232a308c3386c8727e2092dfd8b734a421abe608c826a8b6bde8d27c', 157)` khớp 100% với Staging `5435`.
- **Dọn dẹp cô lập:** Đã dừng tiến trình `5438` (`Port5438Listening=False`) và xóa thư mục `scratch/pg_isolated_p2cd1`.

---

## 5. CHECKLIST ĐIỀU KIỆN TIÊN QUYẾT TRƯỚC KHI MỞ PHA `PHASE2C-D2` (GO/NO-GO)

1. Chụp backup `pg_dump -Fc` mới + `globals` ngay trước `PHASE2C-D2` và test restore cô lập.
2. Chủ dự án quyết định phạm vi kích hoạt sau khi sửa & gắn nguồn 6 câu:
   - **Bước D2a (bắt buộc):** Áp dụng DBA Gate 2C (`utt_dba_breakglass`), ký & chạy `PHASE2C_REVISE_LINK_QA` (`123/27`, `175` liên kết).
   - **Bước D2b (tùy chọn phê duyệt riêng):** Kích hoạt `5` câu đã vượt Guard (`STT 71, 73, 74, 109, 138` -> `128/22`); giữ **STT 52** ở `CHO_RA_SOAT` (đã sạch nội dung & đủ nguồn) cho đến khi có văn bản quy định thông báo gia đình hoặc phê duyệt sửa rule Guard.
3. Không gộp sửa `phan_dinh_khoa.py` hoặc nạp `tep_tai_lieu` chung vào giao dịch DML của `PHASE2C-D2`.
