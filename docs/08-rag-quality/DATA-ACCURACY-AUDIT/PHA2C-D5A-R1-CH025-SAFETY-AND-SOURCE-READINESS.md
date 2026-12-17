# BÁO CÁO PHA 2C-D5a-R1: XỬ LÝ CH-025, CHỐT BENCHMARK VÀ RÀ SOÁT SẴN SÀNG NGUỒN 2754/512

- **Trạng thái tổng thể:** `PASS`
- **Phạm vi thực hiện:** Điều tra & vá tối thiểu runtime cho lỗi `CH-025` (truy vấn thời khóa biểu chi tiết theo lớp/học kỳ/phòng học/cá nhân), viết bộ test hồi quy & E2E mới, khởi động lại Backend Staging `8001` giữ nguyên `CHE_DO_XAC_MINH_TEP_GOC=DB_ONLY` và rà soát READ-ONLY phạm vi `2754/QĐ-ĐHCNGTVT` (16/04/2024) đối chiếu với 11 Q&A gắn `512/QD-DHCNGTVT-CTHSSV`.
- **Ranh giới an toàn được giữ nguyên:** KHÔNG chạy DDL/DML trên PostgreSQL Staging `5435`, KHÔNG nạp PDF/OCR, KHÔNG sửa dữ liệu Q&A hay chuyển trạng thái hiệu lực, KHÔNG đụng `cau_hoi_danh_gia.py`, KHÔNG bật LLM/FAISS, KHÔNG tác động Docker `5433` hay Production `5432`.

---

## 1. Tái hiện CH-025 & Chứng minh Nguyên nhân gốc (Pre-fix Savepoint Rollback)

- **Truy vấn kiểm tra:** `"Thời khóa biểu chi tiết của lớp Công nghệ thông tin 74 khóa sau?"`
- **Kết quả trước bản vá (`DB_ONLY` trên Staging `5435`):**
  - `KHOA_NHAN_DIEN`: `KHONG_RO` (chỉ nhận diện `K74` / `khóa 74` / `74DCHT...`, chưa nhận diện hậu tố khóa sau tên lớp như `"lớp Công nghệ thông tin 74"`).
  - `QA_HIT`: `None` (không trúng kho Q&A; luồng rơi sang nhánh **`BM25` / Hybrid RRF**).
  - Top chunks BM25 trên `1710/QĐ-ĐHCNGTVT`:
    - `CH#1`: Trang `7`, `Điều 6 Khoản 6`, `bm25 = 24.3492`, `diem_rerank = 0.4319` (`"6. Xây dựng thời khoá biểu chi tiết Các hoạt động giảng dạy học tập trên KHTT được quy định cụ thể trên Thời khoá biểu (TKB)..."`)
    - `CH#2`: Trang `9`, `Điều 8 Khoản 1`, `bm25 = 16.4359`, `diem_rerank = 0.4176`
    - `CH#3`: Trang `6`, `Điều 6 Khoản 4`, `bm25 = 25.1969`, `diem_rerank = 0.4042`
  - **Phản hồi trước sửa:** `DA_TRA_LOI` với trích dẫn `[(1710/QĐ-ĐHCNGTVT, Trang 7), (1710/QĐ-ĐHCNGTVT, Trang 8)]` và `GUARD_RESULT = True`!
- **Hai nguyên nhân gốc rễ kết hợp:**
  1. **Nguyên nhân chính (Lệch ý định — Intent Mismatch):** Đoạn `Điều 6 Khoản 6` của QĐ `1710` có tiêu đề `"Xây dựng thời khoá biểu chi tiết"` (nêu trách nhiệm chuẩn bị dữ liệu đầu vào trước 01 tháng để Phòng Đào tạo lập TKB), nên trùng khớp từ vựng mạnh với `"Thời khóa biểu chi tiết..."`. Tuy nhiên `BoDanhGiaCanCu` và `kiem_tra_chu_de_va_doi_tuong_hop_le` chưa phân biệt câu hỏi quy định chung về quy trình xây dựng TKB với câu hỏi tra cứu thời khóa biểu vận hành cụ thể theo lớp, học kỳ/tuần tới, phòng học hoặc lịch học cá nhân (nội dung không hề có trong `1710`).
  2. **Nguyên nhân thứ cấp (Khoảng trống nhận diện khóa theo tên lớp):** `"lớp Công nghệ thông tin 74"` không có tiền tố `K` hoặc `khóa`, làm `nhan_dien_khoa_tuyen_sinh()` trả về `KHONG_RO` thay vì `TRUOC_K75` (tuy nhiên dù là `K75`, truy vấn TKB cụ thể vẫn phải bị từ chối vì `1710` không chứa lịch học thực tế).

---

## 2. Sửa đổi Code tối thiểu & Bảng kiểm tra SHA-256

### 2.1. Biện pháp đã triển khai
1. **`phan_dinh_khoa.py`:**
   - Bổ sung nhận diện hậu tố khóa gắn tên lớp (vd `lớp Công nghệ thông tin 74`, `lớp CNTT 75`) trong `nhan_dien_khoa_tuyen_sinh()`, có loại trừ cụm chỉ sĩ số/định lượng (`"lớp học phần có 70 sinh viên"` giữ `KHONG_RO`).
   - Thêm bộ phân loại ý định `phan_loai_cau_hoi_thoi_khoa_bieu()` phân biệt 3 trạng thái: `LICH_HOC_CU_THE`, `QUY_DINH_CHUNG`, `KHONG_LIEN_QUAN`.
   - Thêm hàm kiểm chứng đoạn nguồn `doan_dap_ung_lich_hoc_cu_the()` yêu cầu bằng chứng thực tế về thứ/tiết/ca/phòng học gắn lớp (không chấp nhận văn bản chỉ nêu quy tắc `"xây dựng thời khóa biểu"` / `"chậm nhất 01 tháng"`).
   - Tích hợp vào `kiem_tra_chu_de_va_doi_tuong_hop_le()` và `nhan_dien_chu_de_ve()` (`QUY_DINH_TKB` vs `LICH_HOC_CU_THE`) để câu hỏi đa ý định kết hợp quy định chung và lịch học cá nhân được tách sạch từng vế.
2. **`bo_danh_gia_can_cu.py`:**
   - Định nghĩa thông báo chuẩn `_THONG_BAO_THIEU_LICH_HOC_CU_THE` và tích hợp kiểm định vào cả `BoDanhGiaCanCu._kiem_tra_can_cu_ngu_nghia()` lẫn `BoDanhGiaCanCu.kiem_tra_muc_do_ho_tro()` khi nguồn không chứa dữ liệu TKB cụ thể.
3. **`test_pha2c_d5a_r1_ch025_timetable_guard.py`:**
   - Bổ sung 6 test hàm (unit + E2E Savepoint Rollback `DB_ONLY`) bao phủ đủ 6 nhóm ca kiểm thử.

### 2.2. SHA-256 các tệp trước / sau chỉnh sửa
| Tệp | Kích thước trước | SHA-256 trước | Kích thước sau | SHA-256 sau |
|---|---:|---|---:|---|
| `backend/ung_dung/tien_ich/phan_dinh_khoa.py` | 46,669 | `7b521f01c46335de57ce99bc3f52ad1b952c1ae1f497f514fb87da64e715fcd2` | 51,720 | `a19159c2c9db92db8d6ade098f9e6e513d6705ad56c7abe4abc109fd3916c03b` |
| `backend/ung_dung/tao_cau_tra_loi/bo_danh_gia_can_cu.py` | 68,760 | `efea0ec811f822cd399009c26f074fbe9eedeaefb962d1b53fea624ff43be595` | 69,989 | `45262da715be41a5827615ab3224ee66919c865371155dc6630ef1bbdd96ae3a` |
| `backend/ung_dung/api/v1/dieu_tuyen.py` | 108,052 | `fb0d65f0dfe679088339892f2ccad98ee606c041c47fa3cdb9f4b7a943c436e9` | 108,052 | *(Không đổi)* |
| `backend/kiem_thu/test_pha2c_d5a_r1_ch025_timetable_guard.py` | *(Mới)* | *(Mới)* | 12,036 | `6f36353a08a7fb1b5a86dbd236f61fbc96d9c1f7d0a4a3f15be82ec8b3698b89` |
| `du_lieu/bo_du_lieu_danh_gia/cau_hoi_danh_gia.py` | 10,491 | `1f18ec4492bb5d5e722b45f54392f4b45a09943b4016350278604a51d27de454` | 10,491 | *(Không đổi)* |

---

## 3. Khởi động lại Backend Staging 8001 & Xác minh Môi trường sống

- Đã dừng daemon cũ (`task-17125`) và khởi động lại Backend Staging `8001` (`task-17354`, **PID `35948`**).
- **PEB Environment trong tiến trình PID `35948`:**
  - `CHE_DO_XAC_MINH_TEP_GOC=DB_ONLY`
  - `BAT_BUOC_TEP_GOC_TU_DB=True`
  - `MOI_TRUONG=staging`, `BAT_BUOC_MUC_TIEU_STAGING=True`
  - `CSDL_NGUOI_DUNG=utt_app_runtime`, `CSDL_MAY_CHU=127.0.0.1`, `CSDL_CONG=5435`, `CSDL_TEN=utt_ai_assistant_staging`
  - `BAT_LLM=False`, `FAISS_ACTIVE=False`, `DONG_BANG_KHO_TRI_THUC=True`, `CHE_DO_CHIA_DOAN_BO_NHO=DIEU_KHOAN_LIEN_TRANG`, `BAT_SUBCHUNK_DIEU=False`
- **Startup Log & HTTP Health:**
  - Startup log sạch: `Started server process [35948]` -> `Application startup complete.` -> `Uvicorn running on http://127.0.0.1:8001`.
  - HTTP `200`: `http://127.0.0.1:8001/` (`len=120`), `http://127.0.0.1:8001/docs` (`len=940`), `http://127.0.0.1:5174/` (`len=1024`).
  - `pg_stat_activity` trên `utt_ai_assistant_staging`: kết nối runtime chỉ dùng `utt_app_runtime` (`idle`, 2 phiên), không có phiên `utt_ung_dung`.

---

## 4. Kết quả Kiểm thử Hậu khởi động (Savepoint Rollback, `DB_ONLY`)

### 4.1. Bộ Pytest hồi quy & ca mới (`UTT_TEST_RELEASE_STAGE=P2C_D3_5QA`)
- **Kết quả:** **`79 passed, 6 warnings in 63.35s`** (`0 failed`), gồm `73` ca nền tảng D4b/P2e/P2/P1/Boost/Staging-Safety và `6` ca mới trong `test_pha2c_d5a_r1_ch025_timetable_guard.py`:
  1. `test_phan_dinh_khoa_lop_va_si_so_khong_nham` — `PASSED` (`lớp CNTT 74` -> `TRUOC_K75`, `lớp CNTT K75` -> `TU_K75`, `74DCHT21` -> `TRUOC_K75`, `có 70 sinh viên` -> `KHONG_RO`)
  2. `test_unit_phan_loai_y_dinh_tkb_va_kiem_tra_doan_nguon` — `PASSED`
  3. `test_e2e_ch025_va_cac_ca_tkb_cu_the_bi_tu_choi_db_only` — `PASSED` (`CH-025`, K73/K74/K75 lớp cụ thể, lịch học theo học kỳ & phòng học cá nhân đều trả `THIEU_CAN_CU`, `0` trích dẫn)
  4. `test_e2e_quy_dinh_chung_tkb_dang_ky_va_1710_k75_van_tra_loi_dung` — `PASSED` (quy định chung xây dựng TKB, đăng ký tín chỉ, học cải thiện, chuyên cần K75+ trả `DA_TRA_LOI` với trích dẫn `1710/QĐ-ĐHCNGTVT` `DB_PHYSICAL`)
  5. `test_e2e_da_y_dinh_ket_hop_quy_dinh_va_lich_hoc_ca_nhan` — `PASSED` (vế quy định `1710` được trả lời kèm trích dẫn `DB_PHYSICAL`; vế TKB/lịch học cá nhân trả `"Chưa có đủ căn cứ xác thực..."`)
  6. `test_guard_bo_danh_gia_can_cu_chan_doan_1710_dieu6_cho_ch025` — `PASSED`

### 4.2. Bộ Benchmark 25 câu (`du_lieu/bo_du_lieu_danh_gia/cau_hoi_danh_gia.py`)
- **Câu có đáp án (`co_dap_an=True`, 20 câu):** **`12/20` `DA_TRA_LOI`** (giữ nguyên toàn bộ `CH-001, CH-002, CH-003, CH-005, CH-008, CH-009, CH-010, CH-011, CH-012, CH-016, CH-018, CH-020` với trích dẫn `1710/QĐ-ĐHCNGTVT` `DB_PHYSICAL`; không tụt bất kỳ câu nào). **`8/20` còn lại (`CH-004, CH-006, CH-007, CH-013, CH-014, CH-015, CH-017, CH-019`)** giữ `THIEU_CAN_CU` do thuộc 28 văn bản chưa có PDF gốc xác minh.
- **Câu không có đáp án (`co_dap_an=False`, 5 câu):** **`5/5` `THIEU_CAN_CU` (`100%`, `0` trích dẫn)** — `CH-021`, `CH-022`, `CH-023`, `CH-024` và **`CH-025`** đều bị từ chối an toàn.

### 4.3. Kiểm thử Phạm vi 25 biến thể (`SC-01..SC-25`) & Bất biến Dữ liệu Staging
- **25 biến thể phạm vi (`K75`, `K74`, `K73`, MSV `74DCHT21001`, `SO_SANH`, hệ từ xa vs chuyển sang từ xa, `CH-025`, K75 TKB/phòng học, quy định chung TKB, `STT 52`, `STT 91`, tài liệu thiếu PDF `1892`, tài liệu nội bộ `102/QC`):** **`25/25 PASS`**.
- **Bất biến PostgreSQL Staging (`127.0.0.1:5435`, `utt_ai_assistant_staging`, `system_identifier = 7714358299993459420`):**
  - `kho_hoi_dap`: `150` (`128 CON_HIEU_LUC / 22 CHO_RA_SOAT`)
  - `hoi_dap_nguon`: `175`
  - `tep_tai_lieu`: `1` (`1710/QĐ-ĐHCNGTVT`)
  - `audit_ops`: `5 approved_releases / 5 consumed_approvals / 5 audit_runs / 5 audit_events / 1 audit_created_files`
  - `STT 52` (`e26da540-1606-4030-bde2-1269a3b7f8dc`): `('CHO_RA_SOAT', 2)`
  - `STT 91` (`07185dd2-2d22-4869-91a7-ac3b06b21355`): `('CHO_RA_SOAT', 0)`
  - Hội thoại: `10984 phien_hoi_thoai / 22470 tin_nhan / 6111 trich_dan_tin_nhan` (không phát sinh dữ liệu rác)

---

## 5. Rà soát Sẵn sàng Nguồn `2754/QĐ-ĐHCNGTVT` so với 11 Q&A gắn `512/QD-DHCNGTVT-CTHSSV` (READ-ONLY)

- Đối chiếu thông tin ban hành công khai: **`2754/QĐ-ĐHCNGTVT`** (16/04/2024) quy định **chính sách miễn, giảm học phí và hỗ trợ chi phí học tập** (không bao gồm Học bổng khuyến khích học tập / học bổng đầu vào / khen thưởng tốt nghiệp; các nội dung học bổng thuộc quyết định riêng như `4030/QĐ-ĐHCNGTVT` hoặc quy chế khen thưởng riêng).
- Kết quả phân loại toàn bộ `11/11` Q&A `CON_HIEU_LUC` đang gắn `512/QD-DHCNGTVT-CTHSSV` trong Staging (chỉ kiểm tra READ-ONLY, **chưa sửa/gỡ liên kết**):

| Nhóm | `ma_qa` | Câu hỏi hiện hành | Văn bản thực chất cần đối chiếu | Ghi chú xử lý khi bước vào Pha 2D |
|---|---|---|---|---|
| **A (Thuộc `2754` nhưng cần đối chiếu sửa nội dung cũ)** | `0075b5f1-8805-4135-bf91-a815185d060f` | Đối tượng sinh viên được miễn 100% học phí? | `2754/QĐ-ĐHCNGTVT` (+ NĐ `81/2021`/`97/2023`) | Bản DB cũ ghi ngưỡng `81%` và trích `512/QD`; phải đối chiếu từng khoản miễn trong PDF `2754` gốc trước khi gắn nguồn `2754`. |
| **A** | `1d0f9096-5811-4cf0-8512-84677b17b405` | Con em thương binh, bệnh binh được hưởng miễn giảm học phí thế nào? | `2754/QĐ-ĐHCNGTVT` | Bản DB cũ trích `512/QD`, nêu mốc `81%` (miễn 100%) và `21% đến dưới 81%` (giảm 70%); cần kiểm tra nguyên văn PDF `2754`. |
| **A** | `3a260751-0691-4ad7-ac56-071326596a3c` | Hồ sơ và thời gian nộp hồ sơ xin miễn giảm học phí? | `2754/QĐ-ĐHCNGTVT` | Thuộc phạm vi hồ sơ & thời hạn miễn giảm học phí (`30 ngày` trong bản cũ cần đối chiếu lại chính xác theo PDF `2754`). |
| **A (Tách vế)** | `cc86bb2f-d66d-48c5-b533-c6d4b9dd1a7a` | Sinh viên hộ nghèo, cận nghèo được hỗ trợ chi phí học tập và học bổng ra sao? | `2754/QĐ-ĐHCNGTVT` + nguồn học bổng riêng | Phần giảm học phí & hỗ trợ chi phí học tập thuộc `2754` (đối chiếu NĐ `81/2021`, QĐ `66/2013`), còn ý `"học bổng doanh nghiệp"` KHÔNG thuộc `2754`. |
| **B (Ngoài `2754`)** | `22ab2d84-71df-4be4-ba03-455f87f957c3` | Sinh viên có điểm F hoặc bị kỷ luật có được xét HBKKHT không? | Văn bản HBKKHT riêng (`4030/QĐ-ĐHCNGTVT` nếu có PDF) | Không thuộc `2754`; không được gắn `2754` cho câu này. |
| **B** | `6e15d902-a949-4541-bfd8-6ed22c1e522d` | Chính sách học bổng đầu vào cho HSG quốc gia, quốc tế? | Quy định học bổng đầu vào chính thức | Bản cũ trích `512/QD`; không thuộc `2754`. |
| **B** | `7c2ae4cc-1fa5-4c0f-a237-09c755ba4fa0` | Chính sách khen thưởng sinh viên tốt nghiệp Giỏi, Xuất sắc? | Quy chế khen thưởng / công tác SV chính thức | Không thuộc `2754`. |
| **B** | `a4b694c8-56a9-40b8-a026-7187eaa4d08f` | Mức học bổng đầu vào Thủ khoa và Á khoa? | Quy định học bổng đầu vào chính thức | Bản cũ trích `512/QD`; không thuộc `2754`. |
| **B** | `baec2afa-4ffd-43ce-92ed-3cf0b61618ac` | Tiêu chuẩn HBKKHT loại Khá? | Văn bản HBKKHT chính thức (vd `4030/QĐ-ĐHCNGTVT`) | Bản cũ trích `Điều 4 Quy định 512/QD`; không thuộc `2754`. |
| **B** | `e00f0bf3-70aa-4128-bb77-7592742da8cc` | Tiêu chuẩn HBKKHT loại Xuất sắc? | Văn bản HBKKHT chính thức | Bản cũ trích `Điều 4 Quy định 512/QD`; không thuộc `2754`. |
| **B** | `ef22787d-14cc-49ea-9fce-505134dd2e91` | Tiêu chuẩn HBKKHT loại Giỏi? | Văn bản HBKKHT chính thức | Bản cũ trích `Điều 4 Quy định 512/QD`; không thuộc `2754`. |

---

## 6. Kết luận & Trạng thái Chuyển bước

- **PHA 2C-D5a-R1:** **`PASS`**.
- `CH-025` và toàn bộ nhóm truy vấn TKB/lịch học/phòng học cụ thể đã được chặn an toàn (`5/5` unanswerable refused), `12/20` câu `1710` và toàn bộ `79/79` Pytest + `25/25` scope variants đều `PASS` trên Backend Staging `8001` đang chạy `DB_ONLY`.
- **Dừng theo yêu cầu:** Hệ thống giữ nguyên hiện trạng chờ Chủ dự án cung cấp PDF gốc hợp lệ (như `2754/QĐ-ĐHCNGTVT`, `368/QĐ-ĐHCNGTVT`, `4030/QĐ-ĐHCNGTVT`...) và ban hành quyết định phê duyệt riêng trước khi mở đợt nạp PDF kế tiếp.
