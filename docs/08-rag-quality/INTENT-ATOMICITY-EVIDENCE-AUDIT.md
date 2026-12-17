# BÁO CÁO SỬA TÁCH Ý ĐỊNH & KIỂM ĐỊNH CĂN CỨ THEO TỪNG VẾ

> **Môi trường:** PostgreSQL staging `127.0.0.1:5435/utt_ai_assistant_staging` (`BAT_LLM=False`, `FAISS_ACTIVE=False`, `BAT_SUBCHUNK_DIEU=False`).  
> **Trạng thái dữ liệu:** `CON_HIEU_LUC = 116`, `CHO_RA_SOAT = 34`, 150 Q&A gốc trong `du_lieu/kho_hoi_dap.json` không thay đổi (SHA-256 khớp 100%), nguồn `102, 108, 128, 3318, 456` giữ `CHUA_XAC_MINH`, 4 Q&A `3318` giữ `NOI_BO_CAN_BO`.

---

## 1. NGUYÊN NHÂN GỐC & LOGIC TÁCH Ý ĐỊNH TRƯỚC / SAU

| Hạng mục | Trước khi sửa | Sau khi sửa |
|---|---|---|
| **Tách câu hỏi đa ý định** (`dieu_tuyen.py`) | Tách thô trên `và` / `;` khi có từ vị ngữ chung chung (`bao`, `thế`...), làm mất chủ ngữ/đối tượng ở vế sau: `NO_COHORT_2` tách thành `"tối đa bao nhiêu tín chỉ"` (kéo `1710` tr.3); `Q13` tách thành `"xử lý thế nào"` (kéo `1710` tr.28 / `512` / `782`). | Thay bằng `tach_y_dinh_thong_minh()` trong `phan_dinh_khoa.py`: phân biệt **cùng chủ đề – nhiều thuộc tính** (KHÔNG tách) với **nhiều chủ đề độc lập** (tách và bảo toàn ngữ cảnh khóa/năm học). |
| **Kiểm định chủ đề & đối tượng** (`bo_danh_gia_can_cu.py`) | Chưa chặn quy chế điểm sinh viên (`1710` tr.21) khi hỏi thi đua cán bộ (`3318`); `_doan_la_can_cu_hoc_phi_hop_le` khớp nhầm cụm `"mức học phí"` trong `512` (*"120% mức học phí"*). | Bổ sung `kiem_tra_chu_de_va_doi_tuong_hop_le()` chặn `1710/368/512` với câu hỏi cán bộ/thi đua; chặn `512` với câu hỏi `MUC_THU` học phí; loại `1710` tr.3/19/23/26 lạc chủ đề khi hỏi giới hạn tín chỉ. |
| **Câu hỏi có/không về số tín chỉ K75** (`bo_sinh.py`) | `K75_2` trả đoạn thô tr.8 chưa giải thích điều kiện phụ thuộc trần `3/2`. | Giải thích rõ việc được phép đăng ký 24 tín chỉ phụ thuộc giới hạn tối đa `3/2` khối lượng TB một học kỳ chuẩn của CTĐT (`1710` Điều 7 Khoản 2 tr.8). |

### Tệp mã nguồn đã sửa (Rollback giới hạn đúng các tệp này)
1. [`backend/ung_dung/tien_ich/phan_dinh_khoa.py`](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/tien_ich/phan_dinh_khoa.py) (`nhan_dien_chu_de_ve`, `tach_y_dinh_thong_minh`, `kiem_tra_chu_de_va_doi_tuong_hop_le`)
2. [`backend/ung_dung/api/v1/dieu_tuyen.py`](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/api/v1/dieu_tuyen.py) (dùng `tach_y_dinh_thong_minh` và lọc `"điểm f"`/`"loại f"`)
3. [`backend/ung_dung/tao_cau_tra_loi/bo_danh_gia_can_cu.py`](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/bo_danh_gia_can_cu.py) (sửa `_doan_la_can_cu_hoc_phi_hop_le`, gọi `kiem_tra_chu_de_va_doi_tuong_hop_le`)
4. [`backend/ung_dung/tim_kiem/bo_reranker.py`](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/tim_kiem/bo_reranker.py) (nhận diện thuật ngữ `khối lượng tối thiểu/tối đa` của `1710` Điều 7)
5. [`backend/ung_dung/tao_cau_tra_loi/bo_sinh.py`](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/bo_sinh.py) (trả lời có điều kiện cho câu hỏi mức tín chỉ K75+ và loại đoạn lạc chủ đề)

---

## 2. SO SÁNH PHẢN HỒI NGUYÊN VĂN TRƯỚC / SAU (4 LỖI TRỌNG TÂM)

### A. `NO_COHORT_2` — *"Trong một học kỳ chính được đăng ký tối thiểu và tối đa bao nhiêu tín chỉ?"*
- **Trước:** Tách thành 2 vế, trả `368/QĐ-ĐHCNGTVT` (tr.1) + **`1710/QĐ-ĐHCNGTVT` (tr.3 – sai chủ đề)**.
- **Sau (`DA_TRA_LOI`, PASS):** Không tách vế; trình bày cả hai phạm vi khóa kèm đúng 2 citation:
  - `1710/QĐ-ĐHCNGTVT` tr.8 (`ma_doan=18f4b794-1d1d-4520-8b2d-1640436a9f4e`): tối thiểu `2/3`, tối đa `3/2` khối lượng TB một học kỳ chuẩn (từ K75).
  - `368/QĐ-ĐHCNGTVT` tr.1 (`ma_doan=6cd0834d-3d41-4f0b-8096-1c6617fffc8f`): tối thiểu `14`, tối đa `24` tín chỉ (CPA >= 3.20 tối đa `28`, trước K75).

### B. `Q13_EXACT` / `Q13_K75` / `Q13_K74` — *"Học phần bị điểm F có bị tính vào điểm trung bình tích lũy không và xử lý thế nào?"*
- **Trước:** Tách *"xử lý thế nào"* kéo **`1710` tr.28 (liên thông)** ở `Q13_EXACT`/`Q13_K75` và kéo **`512` + `782`** ở `Q13_K74`.
- **Sau (`Q13_EXACT`, `Q13_FUZZY`, `Q13_PARA`, `Q13_K75` -> PASS):** Không tách vế; trả nguyên vẹn Q&A `#13` kèm `1710/QĐ-ĐHCNGTVT` tr.15 (`ma_doan=f9c22986-62ed-4320-9307-a7e2b5ae04da`), không còn tr.28 hay liên thông.
- **Sau (`Q13_K74` -> FAIL theo tiêu chí `368 p.2`, Abstain an toàn `THIEU_CAN_CU`):** Hệ thống chặn `1710`, `512`, `782` nhưng `368` tr.2 trong DB chỉ ghi `"Loại F (dưới 4.0): 0.0 (Không đạt, bắt buộc phải học lại học phần)"` (không nêu rõ có tính vào GPA tích lũy trước khi học lại hay không và dùng `"Loại F"` thay `"điểm F"`), nên `BoDanhGiaCanCu` từ chối an toàn `THIEU_CAN_CU`.

### C. `GROUP_D_3318` — *"Tiêu chuẩn xếp loại thi đua viên chức hoàn thành xuất sắc nhiệm vụ (loại A) tại UTT là gì?"*
- **Trước:** Trả nhầm bảng quy đổi điểm chữ A/B+/B của sinh viên từ `1710` tr.21.
- **Sau (Guest, `SINH_VIEN`, JWT không hợp lệ -> PASS 3/3):** Trả **`THIEU_CAN_CU`**, `citations=[]`, không rò rỉ `3318` và không dùng nhầm `1710`.

### D. Đa ý định học phí – học bổng — *"Quy định mức học phí và chính sách học bổng khuyến khích của UTT?"*
- **Sau (`DA_TRA_LOI`, PASS):** Tách thành 2 vế độc lập:
  - Ý 1 (*Quy định mức học phí*): *"Chưa có đủ căn cứ xác thực trong cơ sở dữ liệu hiện hành cho nội dung này."* (không bịa số tiền, không lấy `512`).
  - Ý 2 (*chính sách học bổng khuyến khích của UTT*): Trả đúng Điều 4 QĐ `512/QD-DHCNGTVT-CTHSSV` tr.1 (`ma_doan=e88742d8-a0c5-46f5-bf2a-5cabcb0ead61`).

---

## 3. TỔNG HỢP KẾT QUẢ KIỂM THỬ ĐA ĐIỀU KIỆN (29/30 PASS)

Chi tiết đầy đủ nằm tại [`INTENT-REGRESSION-RESULTS.json`](./INTENT-REGRESSION-RESULTS.json):

| Nhóm kiểm thử | Số ca PASS / Tổng | Ghi nhận chi tiết |
|---|---:|---|
| Khóa K74 / K75 / Không nêu khóa | **7 / 7** | `K74_1..3` (`368` p.1); `K75_1..2` (`1710` p.8, `K75_2` giải thích điều kiện `3/2`); `NO_COHORT_1..2` (cả `1710` p.8 & `368` p.1) |
| Kiểm tra `#13` và `#32` | **9 / 10** | `#32`: 5/5 PASS (`Q32_K74` trả `THIEU_CAN_CU`); `#13`: 4/5 PASS, `Q13_K74` FAIL tiêu chí `368 p.2` (trả `THIEU_CAN_CU` an toàn) |
| Đa ý định học phí–học bổng, `D10`, `T5`, `P5`, `P6` | **5 / 5** | `HOC_PHI_HOC_BONG` PASS; `D10` PASS (`512` tr.1–2); `T5, P5, P6` PASS (`THIEU_CAN_CU`) |
| Chặn Nhóm C & D (Guest, Sinh viên, Bad JWT) | **6 / 6** | Tất cả trả `THIEU_CAN_CU`, `citations=[]` |
| Câu diễn đạt mới ngoài benchmark (`UNSEEN_*`) | **2 / 2** | `UNSEEN_RUT_MON_PARA` (`1710` p.8) & `UNSEEN_K74_BAO_LUU` (`THIEU_CAN_CU`) |
| Live Chat (`POST /api/v1/live-chat/phien`) | **PASS** | HTTP `201`, tạo phiên `#UTT-90174F` |

*Đã dừng để chờ kiểm toán độc lập.*
