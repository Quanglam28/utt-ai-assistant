# PHA 2C-D6-2B-1 — CHẨN ĐOÁN NGUYÊN NHÂN GỐC & ĐỀ XUẤT VÁ 3 CÂU BENCHMARK `1710` (`CH-004`, `CH-006`, `CH-007`)

- **Giai đoạn:** `PHA 2C-D6-2B-1` *(100% READ-ONLY + Savepoint Rollback; **0** sửa đổi mã nguồn/test/DB; **0** dòng ghi xuống PostgreSQL Staging `5435`)*
- **Ngày thực hiện:** `17/12/2026`
- **Gói được chọn từ `D6-2A`:** **`D6-2B-Opt1`** (`CH-004`, `CH-006`, `CH-007`)
- **Kết luận tổng thể:** **`PASS_READY_FOR_CODE_ONLY_PATCH`**
  - Cả **3/3** câu (`CH-004`, `CH-006`, `CH-007`) đều có **đủ căn cứ 100%** trong `1710/QĐ-ĐHCNGTVT` (`DB_PHYSICAL`).
  - Cả **3/3** câu đều giải quyết sạch **100% ở tầng Runtime (code-only, chỉ sửa 2 tệp `bo_sinh.py` và `phan_dinh_khoa.py`)**, **KHÔNG** đụng DB, **KHÔNG** cần ký RSA, **KHÔNG** hạ chuẩn kiểm định căn cứ hay nới lỏng Guard `G1–G11`.
  - **Phát hiện thưởng (Bonus Guard Leak):** Truy vết 9 câu phát hiện thêm **1 lỗ hổng rò rỉ phạm vi có sẵn** trên **`CH-004-K74`** (*"Sinh viên K74 có thời gian tối đa..."* đang trả `DA_TRA_LOI` bằng `4030/QĐ-ĐHCNGTVT` Trang 5 — *Điều 5. Trách nhiệm thi hành*!). Đề xuất vá luôn tại `phan_dinh_khoa.py:593` để **siết chặt thêm** Guard.

---

## 1. Xác minh Tiền điều kiện (Precondition)

| Hạng mục | Giá trị đo được | Trạng thái |
|---|---|:---:|
| PostgreSQL Staging | `127.0.0.1:5435` / `utt_ai_assistant_staging` / PID `67432` | **PASS** |
| `system_identifier` | `7714358299993459420` | **PASS** |
| `kho_hoi_dap` | `150` = **`125 CON_HIEU_LUC` / `25 CHO_RA_SOAT`** | **PASS** |
| `tai_lieu` / `tep_tai_lieu` / `hoi_dap_nguon` | `32` / `4` / `208` | **PASS** |
| Liên kết `512/QD-DHCNGTVT-CTHSSV` | **`0`** | **PASS** |
| `STT 52` (`e26da540`) / `STT 91` (`07185dd2`) | `('CHO_RA_SOAT', 2)` / `('CHO_RA_SOAT', 0)` | **PASS** |
| `du_lieu/*.pdf` | Đúng **4** tệp (`1710`, `4030`, `2754`, `238`) | **PASS** |
| Hội thoại trước kiểm toán (`conv_before`) | **`(10987, 22478, 6111)`** *(lưu ý: tăng `+1` phiên / `+2` tin so với mốc `10986/22476` ở cuối `D6-2A` trước khi lệnh này chạy; hậu kiểm xác nhận lệnh này ghi `0` dòng)* | **PASS** |
| Backend `8001` (`/` & `/openapi.json`) | PID `93176` — HTTP **`200`** / **`200`** | **PASS** |
| Frontend `5174` (`/`) | PID `44312` — HTTP **`200`** | **PASS** |
| Xác nhận trực tiếp Benchmark `CH-001..CH-020` | **`14/20`** — đúng 6 câu `THIEU_CAN_CU`: `CH-004`, `CH-006`, `CH-007`, `CH-013`, `CH-017`, `CH-019` | **PASS** |

---

## 2. Phần 1 — Kiểm chứng Nguyên văn Căn cứ trong `1710/QĐ-ĐHCNGTVT`

*(Nguồn: `ma_tai_lieu = 437e269e-8acc-4cca-8973-aa1cdb9bf4d9`, `ma_phien_ban = 0bfb5194-97e0-4e31-84d3-1deef5e75253`)*

### 2.1. `CH-004` — *"Thời gian tối đa để sinh viên hoàn thành chương trình đào tạo đại học là bao lâu?"*
- **Kết luận căn cứ:** **`ĐỦ CĂN CỨ 100%`**
- **Đoạn nguồn chính:** `ma_doan = 6444cadc-c5a7-4a3a-adb6-796d342c41e3` | Trang `3` | `Quy chế đào tạo 1710/QĐ-ĐHCNGTVT > Trang 3`
  - **Điều 2 Khoản 4a–b:** *"a) Thời gian theo kế hoạch học tập chuẩn toàn khoá đối với hình thức đào tạo chính quy phải phù hợp với thời gian quy định trong Khung cơ cấu hệ thống giáo dục quốc dân, đồng thời đảm bảo đa số sinh viên hoàn thành chương trình đào tạo. b) Thời gian theo kế hoạch học tập chuẩn toàn khoá đối với hình thức đào tạo vừa làm vừa học dài hơn tối thiểu 20% so với hình thức đào tạo chính quy của cùng chương trình đào tạo."*
  - **Điều 2 Khoản 5:** *"Thời gian tối đa để sinh viên hoàn thành khoá học không vượt quá 02 lần thời gian theo kế hoạch học tập chuẩn toàn khoá đối với mỗi hình thức đào tạo. Đối với sinh viên học liên thông đã được miễn trừ khối lượng tín chỉ tích lũy, thời gian tối đa để sinh viên hoàn thành khóa học được xác định trên cơ sở thời gian theo kế hoạch học tập chuẩn toàn khoá giảm tương ứng với khối lượng được miễn trừ."*
  - **Lưu ý quan trọng:** `1710` **KHÔNG** ghi ví dụ `"4 năm"` hay `"8 năm"` tại Trang 3. *(Các đoạn phụ khác nhắc lại Khoản 5 Điều 2: Trang 22 `20692b50`, Trang 24 `0f812d74`, Trang 27 `d9ba6cf2`.)*

### 2.2. `CH-006` — *"Điểm F có được tính vào điểm trung bình chung học kỳ không?"*
- **Kết luận căn cứ:** **`ĐỦ CĂN CỨ 100%`**
- **Đoạn nguồn chính:**
  - `ma_doan = 9272a128-bfc7-484b-8fcb-6ccec511e440` | Trang `15` — **Điều 9 Mục 3.4c:** *"c) Loại không đạt: F: dưới 4,0."* *(Không có chữ `"điểm"` ngay sau `4,0`.)*
  - `ma_doan = ead8431e-9781-403b-a56f-3347646b9ad9` | Trang `16` — **Điều 9 Mục 3.4d:** Các điểm chữ đặc biệt `I, X, R` không tính vào điểm trung bình học tập.
  - `ma_doan = 64d8903f-b526-4e0d-bcd1-fbf56cb71bf6` | Trang `21` — **Điều 10 Khoản 2 & 3:** Bảng quy đổi `A=4,0 ... D=1,0, F=0,0` *(không có chữ `"điểm"` ngay sau `0,0`)*; Khoản 3: *"Những điểm chữ không được quy định tại khoản 2 Điều này không được tính vào các điểm trung bình chung học kỳ, năm học hoặc tích lũy."* → Do `F` **được quy định** tại Khoản 2, điểm `F` **có được tính** vào ĐTB chung học kỳ, năm học và tích lũy.
- **Đối chiếu Q&A `ac23ef00-476e-453b-a044-3fa72c11e6ad` (`CON_HIEU_LUC`):** *"Căn cứ theo Điều 9 và Điều 10 Quyết định 1710/QĐ-ĐHCNGTVT, học phần bị điểm F (dưới 4.0 thang 10 tương đương 0.0 thang 4) được tính vào điểm trung bình học kỳ và tích lũy cho đến khi sinh viên học lại đạt điểm mới..."* → **Đúng**, đã qua `BoDanhGiaCanCu.kiem_tra_ung_vien_qa` (`True, 'Hợp lệ'`) và qua `phan_tich_va_kiem_chung_phat_bieu` (`ALL_CLAIMS_SUPPORTED`).

### 2.3. `CH-007` — *"Quy định về việc chuyển ngành, chuyển cơ sở đào tạo của sinh viên?"*
- **Kết luận căn cứ:** **`ĐỦ CĂN CỨ 100%` (cả 2 vế)**
- **Đoạn nguồn chính:**
  - `ma_doan = d4429c00-c0bb-499f-8847-eb4b0cd73ba6` | Trang `25` — **Điều 16. Chuyển ngành, chuyển nơi học, chuyển cơ sở đào tạo, chuyển hình thức học**, Khoản 1: *"Sinh viên được xem xét chuyển sang học một chương trình, một ngành đào tạo khác, hoặc một cơ sở khác của Trường cần đủ các điều kiện sau: a) Không đang là sinh viên trình độ năm thứ nhất hoặc năm cuối khóa... b) Đạt điều kiện trúng tuyển... c) Cơ sở đào tạo, trụ sở chính (hoặc phân hiệu) có đủ các điều kiện bảo đảm chất lượng..."*
  - `ma_doan = b27b995a-4637-4919-9946-1df4e7b43fbc` | Trang `26` — **Điều 16 Khoản 1d** *(được sự đồng ý của Trưởng phòng Đào tạo, người phụ trách phân hiệu và Hiệu trưởng)*, **Khoản 2** *(chuyển Trường)*, **Khoản 3** *(chuyển sang VLVH/từ xa)*, **Khoản 4** *(viết đơn kèm hồ sơ gửi Hiệu trưởng qua Phòng Đào tạo)*.
- **Đối chiếu Q&A `a8684a92-f6a6-4738-84dd-a1f173023e1b` (`CON_HIEU_LUC`):** Đã bao phủ đầy đủ **Điều 16 Khoản 1 (a–d) và Khoản 4** cho cả chuyển ngành lẫn chuyển cơ sở khác của Trường.

---

## 3. Phần 2 — Truy vết Pipeline Runtime (9 Truy vấn, Savepoint Rollback)

| Tag | `nhan_dien_khoa` | `tach_y_dinh` | `tim_kiem_kho_hoi_dap` | `BM25` / `loc_doan_theo_khoa` | Dòng từ chối cuối cùng & Lý do (`ly_do`) | Kết quả |
|---|---|---|---|---|---|---|
| **`CH-004`** | `KHONG_RO` | `[]` | `None` | `in=81 → out=10` (top: p.3, 3, 24) | [bo_sinh.py:191](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/bo_sinh.py#L191) — `KC.passed=False`: `[CONTRADICTED:THOI_GIAN_TY_LE] 4 nam; 8 nam; [NOT_IN_EVIDENCE:THONG_TIN_BO_SUNG]` | `THIEU_CAN_CU` |
| `CH-004-K75` | `TU_K75` | `[]` | `None` | Tương tự `CH-004` | [bo_sinh.py:191](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/bo_sinh.py#L191) | `THIEU_CAN_CU` |
| **`CH-004-K74`** | `TRUOC_K75` | `[]` | `None` | `in=88 → out=10` **(top: `4030` p.5!)** | **RÒ RỈ PHẠM VI!** `1710` bị chặn đúng, nhưng `4030` p.5 không bị chặn ở `phan_dinh_khoa.py:593` | **`DA_TRA_LOI` (LỖI!)** |
| **`CH-006`** | `KHONG_RO` | `[]` | `ac23ef00` (`DB_PHYSICAL`, `kiem_tra=True`, `KC=True`) | `in=59 → out=9/8` (top: p.15, 19, 19) | [bo_sinh.py:191](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/bo_sinh.py#L191) — `KC.passed=False`: `[NOT_IN_EVIDENCE:THOI_GIAN_TY_LE] 4,0 diem; 0,0 diem` | `THIEU_CAN_CU` |
| `CH-006-K75` | `TU_K75` | `[]` | `ac23ef00` (`DB_PHYSICAL`) | Tương tự `CH-006` | [bo_sinh.py:191](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/bo_sinh.py#L191) | `THIEU_CAN_CU` |
| `CH-006-K74` | `TRUOC_K75` | `[]` | `ac23ef00` (`DB_PHYSICAL`) | `out=0` *(chặn đúng K74)* | [bo_danh_gia_can_cu.py:902](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/bo_danh_gia_can_cu.py#L902) | `THIEU_CAN_CU` *(đúng)* |
| **`CH-007`** | `KHONG_RO` | `[]` | `d4249eb5` (`01/GT`, `NONE` → `False`) | BM25 top `1710` p.26/25 (`40.87`), nhưng **`loc_doan_theo_khoa: in=66 → out=0`** | [bo_danh_gia_can_cu.py:902](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/bo_danh_gia_can_cu.py#L902) do [phan_dinh_khoa.py:847](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tien_ich/phan_dinh_khoa.py#L847) | `THIEU_CAN_CU` |
| `CH-007-K75` | `TU_K75` | `[]` | `a8684a92` (`1710`, `DB_PHYSICAL` → `False` vì `"không phù hợp chủ đề"`) | **`loc_doan_theo_khoa: in=70 → out=0`** | [bo_danh_gia_can_cu.py:902](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/bo_danh_gia_can_cu.py#L902) do [phan_dinh_khoa.py:847](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tien_ich/phan_dinh_khoa.py#L847) | `THIEU_CAN_CU` |
| `CH-007-K74` | `TRUOC_K75` | `[]` | `a8684a92` (`DB_PHYSICAL`) | `out=0` *(chặn đúng K74)* | [bo_danh_gia_can_cu.py:902](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/bo_danh_gia_can_cu.py#L902) | `THIEU_CAN_CU` *(đúng)* |

---

## 4. Phần 3 — Đề xuất Bản vá Tối thiểu (100% Code-Only) & Đánh giá Rủi ro

**Cả 4 điểm sửa đều KHÔNG chạm `bo_kiem_chung_phat_bieu.py`, KHÔNG chạm ngưỡng điểm, KHÔNG chạm DB/RSA, KHÔNG nới lỏng `G1–G11`:**

### 4.1. Sửa `CH-004` — [bo_sinh.py:386-399](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/bo_sinh.py#L386-L399)
- **Nguyên nhân:** Template cứng **tự bịa** ví dụ `"4 năm"` và `"8 năm"` (dòng 389) và diễn giải tự do `"được thiết kế phù hợp Khung cơ cấu..."` (dòng 393), khiến bộ kiểm chứng phát biểu chặn **đúng**.
- **Đề xuất sửa:**
  - Xóa câu ví dụ `"Do đó, với chương trình đại học chính quy có thời gian chuẩn 4 năm, thời gian tối đa là 8 năm..."` (dòng 389).
  - Chỉnh dòng 392–394 bám sát nguyên văn Điều 2 Khoản 4a: `"phải phù hợp với thời gian quy định trong Khung cơ cấu hệ thống giáo dục quốc dân, đồng thời đảm bảo đa số sinh viên hoàn thành chương trình đào tạo"`.
  - Đồng thời kiểm tra dòng 398 (`"Điều 15 (Trang 25)"`) — nếu Trang 25 không có trong `ev_used`, bỏ tham chiếu ngoài trang trích dẫn để tránh `NOT_IN_EVIDENCE`.
- **Rủi ro hồi quy:** **Không làm yếu Guard** — thực tế giúp câu trả lời **trung thực hơn** với nguyên văn `1710`.

### 4.2. Sửa `CH-006` — [bo_sinh.py:310-321](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/bo_sinh.py#L310-L321)
- **Nguyên nhân:** Template cứng viết `"dưới 4,0 điểm theo thang điểm 10 ... quy đổi ra 0,0 điểm thang điểm 4"` (dòng 313), trong khi `1710` Trang 15 ghi `"F: dưới 4,0."` và Trang 21 ghi `"F 0,0"` (không có chữ `"điểm"`). Ngoài ra template chưa nêu rõ kết luận **có tính** vào ĐTB chung học kỳ theo Điều 10 Khoản 3.
- **Đề xuất sửa:**
  - Dòng 313: đổi `"4,0 điểm theo thang điểm 10"` → `"4,0 theo thang điểm 10"`, đổi `"0,0 điểm thang điểm 4"` → `"0,0 theo thang điểm 4"`.
  - Bổ sung 1 câu sát nguyên văn Điều 10 Khoản 2–3 (nêu rõ `F` thuộc bảng quy đổi Khoản 2 nên được tính vào điểm trung bình chung học kỳ, năm học và tích lũy; chỉ các điểm chữ ngoài Khoản 2 mới không được tính).
- **Rủi ro hồi quy:** **Không làm yếu nhánh lọc `diem f`** (`phan_dinh_khoa.py:523` giữ nguyên 100%; `SC-01`, `SC-02`, `SC-03` K74/K73 và `4030` `22ab2d84` không bị ảnh hưởng).

### 4.3. Sửa `CH-007` — [phan_dinh_khoa.py:847](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tien_ich/phan_dinh_khoa.py#L847)
- **Nguyên nhân:** Dòng 847 kiểm tra `any(k in ch_kd for k in ["dia chi", "tru so chinh", "co so dao tao", "so 54"])` để chặn `1710` cho câu hỏi *địa chỉ vật lý*, vô tình bắt nhầm cụm `"chuyen co so dao tao"` (thủ tục chuyển cơ sở học tập theo Điều 16 `1710`).
- **Đề xuất sửa:**
  ```python
  la_hoi_chuyen_hoc_vu = any(
      x in ch_kd for x in ["chuyen co so", "chuyen nganh", "chuyen truong", "chuyen noi hoc"]
  )
  la_hoi_dia_chi_ro = any(k in ch_kd for k in ["dia chi", "tru so chinh", "so 54", "o dau"])
  if la_hoi_dia_chi_ro or ("co so dao tao" in ch_kd and not la_hoi_chuyen_hoc_vu):
  ```
- **Rủi ro hồi quy:** **Không làm yếu Guard địa chỉ** — mọi câu hỏi `"địa chỉ cơ sở đào tạo"`, `"trụ sở chính ở đâu"`, `"số 54"` vẫn chặn `1710` như cũ; các câu `"chuyển cơ sở đào tạo"` không bị xóa sạch 66/70 đoạn `1710` nữa.

### 4.4. *(Bonus — Siết chặt Guard)* Sửa rò rỉ `CH-004-K74` — [phan_dinh_khoa.py:593](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tien_ich/phan_dinh_khoa.py#L593)
- **Nguyên nhân:** Khi `K74` hỏi `"thời gian tối đa để hoàn thành chương trình đào tạo đại học"`, `1710` bị chặn đúng (`TRUOC_K75`), nhưng `4030/QĐ-ĐHCNGTVT` (HBKKHT) p.5 lọt qua vì dòng 593 chưa liệt kê `"thoi gian toi da"`, `"hoan thanh chuong trinh"`, `"hoan thanh khoa hoc"`.
- **Đề xuất sửa:** Bổ sung `"thoi gian toi da"`, `"hoan thanh chuong trinh"`, `"hoan thanh khoa hoc"` vào danh sách từ khóa học vụ chung chặn `["4030", "2754", "238"]` tại dòng 593 *(với điều kiện `not la_hoi_chinh_sach_mghp and "hoc bong" not in ch_kd`)*.
- **Rủi ro hồi quy:** **Chỉ siết chặt thêm Guard**, không nới lỏng bất kỳ nhánh nào (`6/6` HBKKHT dương tính đều có `"hoc bong"` nên không bị ảnh hưởng).

### 4.5. Kiểm tra xung đột tiềm ẩn với các bộ test hiện hành
- `test_pha2b_p1_guard_fixes.py`, `test_pha2b_p2_post_activation.py`: Không đổi regex căn cứ hay nhánh `QA_FUZZY`.
- `test_pha2c_d5b1c_4030_guard.py`, `test_pha2c_d5d3_2754_238_guard.py`: Không đổi `G1–G11`; giữ nguyên điều kiện `"hoc bong"` và `la_hoi_chinh_sach_mghp`.
- `25/25` scope (`SC-01..SC-25`) & `5/5` unanswerable (`CH-021..CH-025`): `CH-004-K74` chuyển từ `DA_TRA_LOI` (sai) → `THIEU_CAN_CU` (đúng); `CH-006-K74`, `CH-007-K74` giữ nguyên `THIEU_CAN_CU`; `CH-017`, `CH-025` không bị ảnh hưởng.

---

## 5. `DECISIONS NEEDED FROM OWNER`

Đề nghị Chủ dự án phê duyệt **1 trong 2 phương án** cho **`PHA 2C-D6-2B-2`**:
1. **`D6-2B2-Full` (Khuyến nghị):** Áp dụng cả **4** điểm vá tối thiểu (3 câu `CH-004`, `CH-006`, `CH-007` + vá rò rỉ `CH-004-K74`), bổ sung unit test mới cho 4 ca này, chạy đủ `pytest` (`90+`), `25/25` scope, `20+5` benchmark (kỳ vọng **`17/20 + 5/5`**), rồi khởi động lại sạch Backend Staging `8001` khi toàn bộ `PASS`.
2. **`D6-2B2-BenchOnly`:** Chỉ áp dụng **3** điểm vá `CH-004`, `CH-006`, `CH-007` (để lại `CH-004-K74` cho pha riêng — không khuyến nghị vì đã phát hiện rõ rò rỉ `4030`).
