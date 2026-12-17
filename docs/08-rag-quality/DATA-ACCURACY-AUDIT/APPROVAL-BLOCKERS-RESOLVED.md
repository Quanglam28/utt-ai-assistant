# BÁO CÁO KHẮC PHỤC TOÀN BỘ ĐIỂM CHẶN PHÊ DUYỆT TRƯỚC KHI GHI DATABASE

**Dự án:** UTT AI Assistant  
**Môi trường đối soát:** PostgreSQL Staging `127.0.0.1:5435/utt_ai_assistant_staging` (`0` lệnh ghi dữ liệu; `kho_hoi_dap = 150` [`115 CON_HIEU_LUC` / `35 CHO_RA_SOAT`], `hoi_dap_nguon = 136`, `BAT_LLM = False`, `FAISS_ACTIVE = False`)  
**Trạng thái thực thi:** **ĐÃ KHẮC PHỤC CÁC ĐIỂM CHẶN & CHẠY THỬ CÔ LẬP THÀNH CÔNG — DỪNG CHỜ PHÊ DUYỆT CHÍNH THỨC**

---

## 1. ĐỐI SOÁT & XÓA BỎ MỌI MÂU THUẪN `STT – UUID – CÂU HỎI – TRẠNG THÁI`

### 1.1. Nguyên nhân gốc của sự sai lệch trong báo cáo tổng hợp trước

Kiểm tra tự động bằng Python trên khóa duy nhất `ma_qa` giữa `du_lieu/kho_hoi_dap.json` (`150` bản ghi) và bảng `public.kho_hoi_dap` trên PostgreSQL `5435` (`150` bản ghi) xác nhận:
- Dữ liệu gốc trong các tệp CSV (`VERIFIED-55-APPROVAL-GATE.csv`, `ACTIVE-115-ABSTAIN-ROOT-CAUSE.csv`, `COMPLETE-1710-SOURCE-LINK-PLAN.csv`) khớp `100%` `ma_qa <-> stt_json <-> cau_hoi <-> trang_thai_hieu_luc` với DB.
- Tuy nhiên, phần diễn giải tóm tắt bằng lời trong tệp `NEXT-STAGING-RELEASE-DECISION.md` trước đó đã **ghép nhầm mô tả chủ đề vào sai số thứ tự `STT`** và liệt kê sai danh sách số `STT` của nhóm 36 câu.

### 1.2. Bảng đính chính chuẩn xác theo khóa duy nhất `ma_qa`

| `ma_qa` (Khóa đối soát duy nhất) | `STT` chuẩn | Trạng thái DB `5435` | Câu hỏi gốc thực tế trong JSON & DB `5435` | Nội dung bị mô tả sai trước đó → Đính chính chuẩn xác |
|---|---:|---|---|---|
| `f63d499b-51dd-4ff9-b010-0804ea93f2d9` | **18** | `CON_HIEU_LUC` | *Cơ sở Đào tạo Thái Nguyên của UTT có vị trí địa lý ở đâu và đóng vai trò gì?* | Không phải hồ sơ nhập học. Thuộc nhóm `NEEDS_SOURCE_RECHECK` vì bản nháp dẫn `1439/QĐ-ĐHCNGTVT` (chưa có PDF gốc trên đĩa) và chân trang `utt.edu.vn` hiện ghi tên đơn vị là *Trung tâm đào tạo Thái Nguyên* (Số 999 Phú Thái, P. Phan Đình Phùng, tỉnh Thái Nguyên). |
| `2d59e8d6-b96d-463a-b8e7-f0a2c631ff6d` | **36** | `CON_HIEU_LUC` | *Khoa Kinh tế vận tải UTT chịu trách nhiệm quản lý những ngành đào tạo đại học nào?* | Không phải thang điểm rèn luyện 100 điểm. Thuộc nhóm `NEEDS_SOURCE_RECHECK` vì bản nháp dẫn kèm `1453/QĐ-ĐHCNGTVT` khi chưa có PDF gốc `1453` trên đĩa (dù 05 ngành khớp `khoa-kinh-te-van-tai-n35.html` & `a16089.html`). |
| `ef22787d-14cc-49ea-9fce-505134dd2e91`<br>`e00f0bf3-70aa-4128-bb77-7592742da8cc`<br>`baec2afa-4ffd-43ce-92ed-3cf0b61618ac` | **121**<br>**122**<br>**123** | `CON_HIEU_LUC`<br>`CON_HIEU_LUC`<br>`CON_HIEU_LUC` | Ba câu hỏi tiêu chuẩn **Học bổng khuyến khích học tập** loại Giỏi (`121`), Xuất sắc (`122`), Khá (`123`) | Không phải câu hỏi học phí và không nằm ở `CHO_RA_SOAT`. Cả 3 đều đang `CON_HIEU_LUC`, đối chiếu theo `4030/QĐ-ĐHCNGTVT` ngày `06/06/2024` (thuộc nhóm `NEEDS_ANSWER_REVISION` do đã cắt cụm tự suy diễn *"trừ học kỳ cuối khóa"* không có tại Điều 2.1c Trang 3 PDF `4030/QĐ`). *(Ba câu học phí/tài khoản ở `CHO_RA_SOAT` thực tế là `STT 42`, `STT 43`, `STT 94` — nằm ngoài bảng 55).* |
| `caeaa12b-9bc6-444f-b547-96e02520e0ec` | **144** | `CON_HIEU_LUC` | *Điểm sàn ngành Công nghệ kỹ thuật ô tô và Kỹ thuật điều khiển tự động hóa năm 2025 của UTT là bao nhiêu?* | Không phải câu hỏi phân biệt chính quy/từ xa. Câu hỏi gốc hỏi điểm sàn năm 2025; thuộc `NEEDS_ANSWER_REVISION` để giữ nguyên câu hỏi gốc (`GIU_NGUYEN_CAU_HOI_GOC`), trả lời đúng ngưỡng sàn ngành CNKT Ô tô theo `a16360.html` và giải thích tên ngành *“Kỹ thuật điều khiển tự động hóa”* không nằm trong 68 CTĐT tuyển sinh 2025 (`a16089.html`). |
| `ae8f45ae-b84c-4a7a-870d-bc548f1af9d4`<br>`0075b5f1-8805-4135-bf91-a815185d060f`<br>`5faa3533-8aba-4655-a27c-ac9276d74e60` | **7**<br>**56**<br>**84** | `CON_HIEU_LUC`<br>`CON_HIEU_LUC`<br>`CON_HIEU_LUC` | Chuẩn đầu ra CNTT (`7`) · Đối tượng miễn 100% học phí (`56`) · Giấy chứng nhận SV / tạm hoãn NVQS (`84`) | Đính chính lại đúng chủ đề từng `ma_qa`: `STT 7` đối chiếu `6868/QĐ-ĐHCNGTVT` (`05/09/2025`); `STT 56` đối chiếu Điều 3 `2754/QĐ-ĐHCNGTVT`; `STT 84` đối chiếu Phụ lục Mục 2 & Bảng phí `2678/QĐ-ĐHCNGTVT` + `a16171.html`. |
| `07185dd2-2d22-4869-91a7-ac3b06b21355` | **91** | `CHO_RA_SOAT` | *Sinh viên xếp loại học lực yếu chỉ được đăng ký tối đa bao nhiêu tín chỉ trong học kỳ tiếp theo?* | Bản đề xuất sửa mới trong bảng 55 đã loại bỏ `368/QĐ` và khớp `1710/QĐ` + `4648/QĐ`, **NHƯNG bản đang lưu trên Staging `5435` vẫn còn mục (2) dẫn sai `Quy chế 368 (10–14 tín chỉ)`** → giữ khóa cứng `CHO_RA_SOAT`, không gắn `hoi_dap_nguon` ở Pha 1 và không kích hoạt. |

Cơ chế khóa tự động đã được tích hợp vào cả tập lệnh sinh `CORRECTED-55-UUID-APPROVAL.csv` lẫn khối kiểm tra điều kiện tiên quyết trong `PHASE1-SQL-SCHEMA-VERIFIED.sql`: bất kỳ dòng nào lệch `ma_qa`, câu hỏi, trạng thái hoặc nội dung đối chứng đều tự động bị khóa/hủy giao dịch (`ABORT_PAIR_VERIFICATION`).

---

## 2. KIỂM ĐỊNH LẠI BẢNG 55 ĐÁP ÁN THEO `ma_qa` (`CORRECTED-55-UUID-APPROVAL.csv`)

Toàn bộ 55 bản ghi đã được xuất chuẩn hóa tại `CORRECTED-55-UUID-APPROVAL.csv` với `ma_qa` đặt làm cột khóa đầu tiên, kèm đầy đủ `noi_dung_db_hien_tai_5435`, văn bản chính thức, trang/điều/khoản, phạm vi khóa/hệ và cột khóa thực thi riêng **`quyen_thuc_thi_update_db`**:

1. **`READY_FOR_APPROVAL` (`36` câu):**
   - Danh sách `STT` chính xác theo `ma_qa`: `1, 2, 4, 11, 13, 27, 40, 41, 44, 58, 70, 71, 72, 73, 74, 78, 81, 83, 85, 89, 91, 93, 96, 103, 104, 107, 108, 109, 124, 130, 131, 135, 136, 140, 143, 147`.
   - **Không tự động chuyển thành quyền `UPDATE`:** 35 câu mang cờ `CHUA_PHE_DUYET_UPDATE_DB_CHO_LENH_CHINH_THUC`; riêng `STT 91` (`07185dd2-2d22-4869-91a7-ac3b06b21355`) mang cờ `GIU_CHAN_CHO_RA_SOAT_KHONG_GAN_NGUON_KHONG_KICH_HOAT_DO_DB_CON_SAI_368`.
2. **`NEEDS_ANSWER_REVISION` (`15` câu):**
   - Danh sách `STT` chính xác theo `ma_qa`: `7, 12, 25, 56, 80, 84, 112, 121, 122, 123, 132, 138, 141, 144, 145` — mang cờ `KHOA_CHO_PHE_DUYET_BAN_HIEU_CHINH_NOI_DUNG`.
3. **`NEEDS_SOURCE_RECHECK` (`4` câu):**
   - Danh sách `STT` chính xác theo `ma_qa`: `18, 30, 36, 52`.
   - Riêng **`STT 30` (`3a260751-0691-4ad7-ac56-071326596a3c`)** giữ nguyên `NEEDS_SOURCE_RECHECK`, tuyệt đối chưa chọn tháng 10 (`2754/QĐ`) hay tháng 11 (`2678/QĐ`) làm hạn cuối duy nhất (chi tiết tại `STT30-DEADLINE-SOURCE-RECONCILIATION.md`).

---

## 3. TÓM TẮT SỬA SQL PHA 1 & TARGETED UNDO ĐÃ KIỂM CHỨNG SCHEMA

Chi tiết kịch bản và bằng chứng đo thực tế được trình bày tại `PHASE1-SQL-SCHEMA-VERIFIED.sql`, `PHASE1-TARGETED-UNDO-VERIFIED.sql` và `DRY-RUN-RESTORE-AND-ROLLBACK-EVIDENCE.md`:

- **Kiểm tra schema thật của `public.hoi_dap_nguon`:** Xác nhận 7 cột (`ma_lien_ket uuid NOT NULL` không có `DEFAULT`, `qa_id uuid NOT NULL`, `tai_lieu_id`, `phien_ban_id`, `doan_id`, `so_hieu_van_ban`, `ten_van_ban`), 1 PK, 4 FK, `0` trigger, chưa có `UNIQUE (qa_id, doan_id)`; role superuser là `utt_ung_dung`; collation là `C`.
- **Đầy đủ 7 cột khi `INSERT` & đối chứng 21 cặp UUID:** Sửa liên kết của `STT 96` từ `[15, 21, 16, 1]` thành **`[15, 20, 21, 1]`** (thay Trang 16 không được nhắc trong đáp án bằng Trang 20 chứa dẫn nhập *Điều 10 Khoản 2*); không gắn `STT 91`; bảo toàn `35 CHO_RA_SOAT` (`MAX(thoi_gian_cap_nhat)` của `kho_hoi_dap` không đổi).
- **Targeted Undo an toàn tuyệt đối:** Chụp `Before-Image` vào `audit_ops.phase1_before_image_links` & `phase1_before_image_qa`, ghi chính xác `ma_lien_ket` mới sinh qua `RETURNING` vào `audit_ops.phase1_created_links`, chỉ xóa dòng do chính batch tạo và chứng minh thực nghiệm bảo toàn `100%` liên kết có trước batch; đo thực tế `0.711 ms` (`EXPLAIN ANALYZE` `DELETE`), `31.21–32.12 ms` (giao dịch SQL phía server) và `113.63–210.42 ms` (wall-clock qua `psql.exe`).

---

## 4. XÁC MINH LẠI SỐ LIỆU RUNTIME TRUNG THỰC & CHỨNG MINH 5 `FALSE_ABSTAIN`

### 4.1. Phân rã chính xác 19 câu trả lời `ORIG_150` (Không gộp chung thành “19/19 đầy đủ và chính xác”)

Trên PostgreSQL `5435` hiện tại (mới chỉ có 30 đoạn PDF gốc của `1710/QĐ-ĐHCNGTVT`, chưa nạp `4648/QĐ-ĐHCNGTVT` cho khóa K73–K74), 19 câu trả `DA_TRA_LOI` ở tập câu hỏi gốc `ORIG_150` thực chất phân tách thành các tầng hoàn toàn khác nhau:

| Phân nhóm theo trạng thái DB & cơ chế sinh thực tế | Số câu | Danh sách `STT` (`ma_qa`) | Đánh giá độ đầy đủ & tình trạng bản ghi JSON / DB |
|---|---:|---|---|
| **A. `CON_HIEU_LUC` trả lời qua `QA_EXACT` có nguồn PDF gốc `1710` đã xác minh** | **1** | `STT 112` (`2265f844-...`) | **Đầy đủ trong phạm vi K75+ (`1710/QĐ` Trang 8)** kèm ghi chú phạm vi K75+; chưa bao gồm quy định không hoàn phí chung của K73–K74 (`4648/QĐ`). |
| **B. `CON_HIEU_LUC` nhưng `QA_EXACT` bị chặn, trả lời bởi `BM25` độc lập từ PDF `1710`** | **2** | `STT 25` (`ac23ef00-...`), `STT 76` (`00257381-...`) | • **`STT 25` — CHƯA ĐỦ TRỌNG TÂM (`PARTIAL/INCOMPLETE`):** `QA_EXACT` bị chặn do `DB_ANS` viết dấu chấm `4.0 thang` / `0.0 thang` lệch dấu phẩy PDF (`4,0` / `0,0`); `BM25` chỉ trích Trang 15 (`ĐKT >= 2,0`, mục `3.4`), **chưa trả lời vế điểm F có tính vào GPA tích lũy không và quy định học lại ở Trang 19/21**.<br>• **`STT 76` — ĐÚNG MỘT PHẦN KHUNG `1710` (`PARTIAL`):** `DB_ANS` dẫn nguồn giả lập `1672/QĐ` nên bị chặn đúng; `BM25` trích đúng quy tắc chung Điều 9.4c–d & điểm `I` (Trang 19, 16) cho K75+, còn chi tiết thời hạn/mẫu đơn do Quy định tổ chức thi điều chỉnh. |
| **C1. `CHO_RA_SOAT` (ẩn khỏi QA), được `BM25` độc lập trả lời ĐẦY ĐỦ trong phạm vi K75+ (`1710/QĐ`)** | **11** | `STT 13, 70, 73, 80, 83, 85, 88, 96, 138, 140, 141, 145` *(12 câu — chi tiết bên dưới)* | *(Chính xác là **12** câu: `13, 70, 73, 80, 83, 85, 88, 96, 138, 140, 141, 145`)* — Nội dung runtime sinh từ đoạn PDF `1710` đúng và đủ cho K75+ (kèm nhãn phạm vi K75+). **Lưu ý quan trọng:** Bản ghi `DB_ANS` lưu trong `kho_hoi_dap` của `STT 73` (ghi `<2024 tối thiểu 14 tín chỉ` thay vì `15`), `STT 88` (dẫn `108/TB-TCKT-2025` chưa xác minh) và `STT 138` (ghi `chứng chỉ GDTC` cho K75+) **vẫn còn lỗi nội dung** nên chưa thể mở `CON_HIEU_LUC` trước khi sửa đáp án DB; đồng thời các câu `73, 80, 138, 141, 145` cần bổ sung `4648/QĐ` để bao phủ cả K73–K74. |
| **C2. `CHO_RA_SOAT` (ẩn khỏi QA), được `BM25` độc lập trả lời MỘT PHẦN trong phạm vi K75+** | **3** | `STT 71` (`da390703-...`), `STT 74` (`df6b864a-...`), `STT 91` (`07185dd2-...`) | • **`STT 71`:** Trích đúng Điều 11.1 Trang 22 nhưng bị cắt câu ở `...từ 4...` (thiếu vế CTĐT 4,5–5 năm không quá 05 lần và không quá 02 lần liên tiếp).<br>• **`STT 74`:** Trích đúng Điều 11.2 Trang 22 (buộc thôi học do học vụ/quá hạn), thiếu các trường hợp buộc thôi học do kỷ luật tại Điều 20 Trang 28.<br>• **`STT 91`:** Trích khung tín chỉ chung Điều 7.2 Trang 8 (`2/3` đến `3/2`), chưa diễn giải trực diện việc quy chế không đặt trần riêng thấp hơn cho học lực yếu; đồng thời **bản ghi `DB_ANS` trên Staging hiện vẫn còn mục (2) dẫn sai `368/QĐ`**. |
| **C3. `CHO_RA_SOAT` (ẩn khỏi QA), `BM25` trích đúng trang `1710` nhưng LỆCH KHOẢN TRỌNG TÂM** | **1** | `STT 109` (`56911e66-...`) | Câu hỏi hỏi **thời gian bảo lưu kéo dài tối đa bao lâu** (nằm ở `Điều 15 Khoản 2` Trang 25 dẫn chiếu `Điều 2 Khoản 5` Trang 3: tính vào thời gian tối đa 02 lần chuẩn), nhưng đoạn cắt 620 ký tự đầu Trang 25 của `BM25` chỉ hiển thị `Điều 15 Khoản 1` (các trường hợp được phép nghỉ tạm thời) → **chưa trả lời đúng câu hỏi về thời hạn tối đa**. |

**Đối với tập diễn đạt tự nhiên `PARA_150` (`14` câu trả `DA_TRA_LOI`):**
- Phát hiện thêm **`PARA STT 74`** (*"Các trường hợp sinh viên bị đuổi học hoặc buộc thôi học ở UTT?"*) đã truy xuất nhầm sang **Trang 25 (`Điều 15. Nghỉ học tạm thời, thôi học`)** thay vì **Trang 22 (`Điều 11 Khoản 2. Buộc thôi học`)** → phải phân loại trung thực là **`1` ca trích dẫn lệch điều khoản (`TRICH_DAN_SAI_DIEU_KHOAN`)**, và **`PARA STT 83`** chỉ trích Khoản 4 Trang 26 (thủ tục nộp đơn) mà thiếu Khoản 1 Trang 25 (điều kiện chuyển ngành).

### 4.2. Chứng minh cơ chế chính xác của 5 ca `FALSE_ABSTAIN` khi hỏi diễn đạt lại (`PARA_150`)

Truy vết trực tiếp qua `tim_kiem_kho_hoi_dap`, `QuanLyDongBoChiMuc.tim_kiem`, `BoDanhGiaCanCu` và `BoSinhTemplateCoBan` xác định nguyên nhân kỹ thuật chính xác của từng ca:

1. **`STT 25` (`ac23ef00-476e-453b-a044-3fa72c11e6ad`, `CON_HIEU_LUC`) — Biến thể:** *"Bị điểm F môn học có ảnh hưởng đến GPA không?"*
   - **Tầng `QA_EXACT`:** Khớp đúng biến thể trong DB nhưng bị `phan_tich_va_kiem_chung_phat_bieu` (`bo_danh_gia_can_cu.py:870`) từ chối vì `DB_ANS` viết dấu chấm thập phân `4.0 thang` và `0.0 thang` trong khi đoạn PDF `1710` viết `4,0` và `0,0` (`[NOT_IN_EVIDENCE:THOI_GIAN_TY_LE] 4.0 thang; 0.0 thang`).
   - **Tầng `BM25`:** Truy xuất đúng Trang 15 (`bm25 = 10.5127`, `rerank = 0.4286`), nhưng bộ tách từ đơn tách cụm *"ảnh hưởng"* thành `['ảnh', 'hưởng']`. Từ đơn `'ảnh'` không xuất hiện ở bất kỳ trang nào trong 30 trang PDF `1710` (`oov_tokens = ['ảnh']`) và `top_rr = 0.4286 < 0.50`, kích hoạt điều kiện chặn OOV tại `bo_danh_gia_can_cu.py:572-581` (*"Không tìm thấy căn cứ xác thực cho khái niệm 'ảnh'..."*).
2. **`STT 76` (`00257381-6226-40b0-b85f-a1253164b94b`, `CON_HIEU_LUC`) — Biến thể:** *"Thủ tục xin hoãn thi vì bị ốm ở UTT?"*
   - **Tầng `QA_EXACT`:** Bị chặn hợp lệ tại `bo_danh_gia_can_cu.py:768` vì `DB_ANS` dẫn nguồn giả lập `1672/QĐ-ĐHCNGTVT-KTĐBCL`.
   - **Tầng `BM25`:** Do câu biến thể rút gọn mất cụm *"trong ngày thi"* so với câu gốc, `BM25` chỉ lấy được Trang 16 (`I: Điểm chưa hoàn thiện do được phép hoãn thi, kiểm tra`, `bm25 = 4.1871`) mà không kéo được Trang 19 (`không tới dự thi được... trước giờ thi`). Khi đó tập từ câu hỏi `['thủ', 'tục', 'hoãn', 'ốm']` chỉ khớp `1/4 = 0.25 < 0.35` trên Trang 16, bị bộ lọc từ khóa tại `dieu_tuyen.py:1626-1627` xóa rỗng (`cac_doan_tim_duoc = []`) và đồng thời trượt ngưỡng `c_cw_cov >= 0.40` tại `bo_danh_gia_can_cu.py:551`.
3. **`STT 85` (`1bb98959-1553-49a2-a0fb-ce4c36a4d4fe`, `CHO_RA_SOAT`) — Biến thể:** *"Sinh viên học ngành Quản trị kinh doanh muốn học văn bằng 2 Công nghệ thông tin thì cần điều kiện gì?"*
   - **Tầng `QA_EXACT`:** Bỏ qua vì `STT 85` đang `CHO_RA_SOAT`.
   - **Tầng `BM25`:** Truy xuất chính xác Trang 27 (`Điều 18. Học cùng lúc hai chương trình`, `bm25 = 14.6190`, `rerank = 0.5065`). Tuy nhiên câu hỏi chứa 2 tên ngành ví dụ cụ thể (*Quản trị kinh doanh*, *Công nghệ thông tin*) làm `content_words` tăng lên 8 từ `['ngành', 'quản', 'trị', 'kinh', 'doanh', 'văn', 'tin', 'kiện']`; văn bản quy chế chung không liệt kê tên ngành cụ thể nên độ phủ từ trên Trang 27 chỉ đạt `2/8 = 0.25 < 0.40`, bị chặn tại `bo_danh_gia_can_cu.py:558-562`.
4. **`STT 109` (`56911e66-c82c-4e42-9308-f658fb9f4c3c`, `CHO_RA_SOAT`) & `STT 140` (`5db03556-61e1-4eeb-b17d-a4ba2b620733`, `CHO_RA_SOAT`) — Dùng chung cùng một chuỗi biến thể trong JSON:** *"Thủ tục đăng ký bảo lưu kết quả học tập của sinh viên UTT"*
   - **Tầng `QA_EXACT`:** Bỏ qua vì cả `STT 109` và `STT 140` đều đang `CHO_RA_SOAT`.
   - **Tầng `BM25` & `BoSinhTemplateCoBan`:** `BM25` truy xuất đúng Trang 25 (`Điều 15. Nghỉ học tạm thời, thôi học`) và vượt qua `BoDanhGiaCanCu`. Tuy nhiên tại `bo_sinh.py:749`, hàm `_cat_gon(doan_chon, 620)` cắt 620 ký tự đầu của Trang 25 nên chỉ lấy được `Khoản 1` (điều kiện được nghỉ tạm thời) và làm rơi mất `Khoản 4` ở cuối trang (*"phải làm đơn gửi Hiệu trưởng (thông qua phòng Đào tạo...) trước kỳ học mới 02 tuần"*). Ngay sau đó, bộ hậu kiểm thủ tục tại `bo_sinh.py:760-763` thấy câu hỏi có từ `"thủ tục"` nhưng đoạn 620 ký tự đầu không chứa cụm hành động (`"nộp đơn"`, `"phòng đào tạo"`...) nên trả về `""`, dẫn tới thông báo từ chối tại `bo_sinh.py:171`.

---

## 5. DANH MỤC ĐÚNG 6 TỆP BÀN GIAO CHỜ PHÊ DUYỆT CHÍNH THỨC

1. `APPROVAL-BLOCKERS-RESOLVED.md` — Báo cáo giải quyết toàn bộ điểm chặn phê duyệt & số liệu runtime trung thực.
2. `CORRECTED-55-UUID-APPROVAL.csv` — Bảng 55 đáp án đối soát duy nhất theo `ma_qa` (`36 READY_FOR_APPROVAL`, `15 NEEDS_ANSWER_REVISION`, `4 NEEDS_SOURCE_RECHECK`), có cột khóa thực thi riêng không tự động cho phép `UPDATE`.
3. `PHASE1-SQL-SCHEMA-VERIFIED.sql` — Kịch bản SQL Pha 1 đã kiểm định schema 7 cột `hoi_dap_nguon`, 21 cặp UUID (đã sửa Trang 20 cho `STT 96`), chặn cứng `STT 91`, bảo toàn `35 CHO_RA_SOAT`, tách riêng `CREATE/DROP DATABASE`.
4. `PHASE1-TARGETED-UNDO-VERIFIED.sql` — Kịch bản hoàn tác có mục tiêu dựa trên `Before-Image` và danh sách `ma_lien_ket` do chính batch tạo.
5. `STT30-DEADLINE-SOURCE-RECONCILIATION.md` — Hồ sơ đối chiếu nguyên văn hai Quyết định `2754/QĐ` và `2678/QĐ` ngày `16/04/2024` cho `STT 30` (giữ khóa `NEEDS_SOURCE_RECHECK`).
6. `DRY-RUN-RESTORE-AND-ROLLBACK-EVIDENCE.md` — Bằng chứng chạy thử sao lưu, khôi phục cô lập, kiểm증 idempotent, bảo toàn liên kết cũ, tự động hủy khi lệch câu hỏi và số đo thời gian rollback thực tế.
