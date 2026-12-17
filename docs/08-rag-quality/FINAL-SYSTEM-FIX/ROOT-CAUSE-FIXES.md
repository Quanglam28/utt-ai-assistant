# ROOT-CAUSE-FIXES

## 1. Phạm vi và nguyên tắc sửa lỗi
Tất cả các bản sửa được thực hiện ở tầng **nhận diện ý định, kiểm định chủ đề/đối tượng, đánh giá căn cứ và định dạng câu trả lời** (không hardcode riêng từng câu hỏi, không sửa 150 Q&A JSON gốc, giữ nguyên `115 CON_HIEU_LUC / 35 CHO_RA_SOAT` trên PostgreSQL staging `5435`, tắt LLM/Gemini/FAISS).

## 2. Các nguyên nhân gốc đã sửa trong đợt này

1. **Lọc chủ đề và đối tượng trên truy vấn tín chỉ, học bổng, bảo lưu và điểm sàn (`backend/ung_dung/tien_ich/phan_dinh_khoa.py` — `kiem_tra_chu_de_va_doi_tuong_hop_le`)**:
   - **Rule 3 (Tín chỉ / Học phần)**: Chặn văn bản cơ cấu tổ chức (`1441`, `1453`, `1457`, `1439`, `12/QC`) và văn bản tuyển sinh (`01/DA`, `312/TB`, `01/GT`, `1672`) khi câu hỏi hỏi về đăng ký tín chỉ/học phần (trừ khi hỏi trực tiếp chức năng Phòng Đào tạo hoặc tuyển sinh).
   - **Rule 4 (Bảo lưu)**: Khi câu hỏi có `"trúng tuyển"` kèm `"bảo lưu"`, bắt buộc đoạn nguồn phải chứa `"bao luu ket qua trung tuyen"`.
   - **Rule 5b (Học bổng)**: Chặn `1710`, `368`, `1672` đối với các câu hỏi học bổng (khi không hỏi tốt nghiệp), giúp các câu về GPA học bổng hoặc điểm F/kỷ luật xét học bổng định tuyến đúng về `512/QD-DHCNGTVT-CTHSSV`.
   - **Rule 8 (Điểm sàn / Điểm chuẩn)**: Nhận diện tên ngành cụ thể (`nganh `, `cntt`, `cong nghe thong tin`, `o to`, `logistics`, `xay dung`, `luat`, `ke toan`, `tai chinh`, `quan tri`) khi không hỏi `"khoi nganh"`/`"toan truong"`, chặn lấy ngưỡng chung `15.00` hoặc khoảng điểm theo khối ngành để trả lời thành điểm sàn riêng của ngành.

2. **Tách ý định đa chủ đề không làm vỡ điều kiện đơn (`backend/ung_dung/tien_ich/phan_dinh_khoa.py` — `tach_y_dinh_thong_minh`)**:
   - Loại bỏ `\bhoặc\b` khỏi biểu thức tách đa ý định để không cắt câu hỏi có hai điều kiện thay thế trên cùng một chủ đề (ví dụ: `"điểm F hoặc bị kỷ luật có được xét cấp học bổng..."`).

3. **Chuẩn hóa tiền tố/hậu tố giao tiếp cho cả câu có dấu và không dấu (`backend/ung_dung/api/v1/dieu_tuyen.py` — `_bo_tien_to_giao_tiep`)**:
   - Lược bỏ cụm giao tiếp tiếng Việt không dấu và có dấu (`ad oi`, `cho em hoi`, `voi a`, `nhe`, `nha`, `thay`, `co`) trước khi đối chiếu Q&A (`ch_kd`, `ch_kd_chuan`).

4. **Kiểm định từ vựng & điểm tin cậy cho truy vấn không dấu và chế độ BM25-only (`backend/ung_dung/tao_cau_tra_loi/bo_danh_gia_can_cu.py`)**:
   - Bổ sung từ vựng không dấu `ws_kd` vào `_corpus_words` và `_df_counts` trong `cap_nhat_tri_thuc_kho`, đồng thời đối chiếu không dấu `top_wset` / `top_bgset` trong `_kiem_tra_can_cu_ngu_nghia` và mở rộng `TU_DUNG_KIEM_DINH` / `TU_VUNG_THE_CHE_DUNG_CHUNG` sang dạng không dấu.
   - Sửa ngưỡng tin cậy bước 4 trong `kiem_tra_muc_do_ho_tro`: khi tắt FAISS (`FAISS_ACTIVE=False`), điểm RRF chỉ đạt khoảng `0.016–0.05`; nếu đoạn nguồn đã vượt qua kiểm định ngữ nghĩa `_kiem_tra_can_cu_ngu_nghia` và có `diem_bm25 > 0.0` với `diem_tin_cay >= 0.015`, không từ chối oan dưới ngưỡng `0.28`.

5. **Chống cắt cụt giữa câu và số thứ tự rỗng (`backend/ung_dung/tao_cau_tra_loi/bo_sinh.py` — `_cat_gon`)**:
   - Loại bỏ mục đánh số rỗng ở cuối đoạn (`"2."`, `"4."`) và ưu tiên cắt tại ranh giới câu hoàn chỉnh trong cửa sổ giới hạn.

## 3. Rollback & Snapshot
Bản sao lưu các tệp trước khi sửa đã được lưu tại `C:\Users\Admin\.gemini\antigravity\brain\aa8bad3e-87d7-48b2-b29f-2ba7b3840502\scratch\backup_before_final_fix\`:
- `bo_danh_gia_can_cu.py` (SHA256: `F54DB8B619612F606C5AD1A539A16EE2CF87C32C084F649313A20805EB0CF409`)
- `bo_sinh.py` (SHA256: `973A656EF0A3CFF580D2D1768B0F7A431DAA408BC94E7E81254A6A2BCADF16DD`)
- `dieu_tuyen.py` (SHA256: `0F1583CDD1D7F6C4BE973F9DD02CCD8BFF05CA5328F006178031F6A0C8CDC3A8`)
- `phan_dinh_khoa.py` (SHA256: `FC01DECB2C318DE2940A35B8DF73D5FA0663C62DD93B8C3BB82E16A33C538D05`)
