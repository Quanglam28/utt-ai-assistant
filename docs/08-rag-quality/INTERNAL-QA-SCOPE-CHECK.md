# KIỂM TRA PHÂN QUYỀN NHÓM D (3318) & CHỈ MỤC BM25 71/64

> **Môi trường:** PostgreSQL staging `127.0.0.1:5435/utt_ai_assistant_staging`.

---

## 1. ĐỒNG BỘ METADATA 4 Q&A NHÓM D LIÊN QUAN `3318/QC-ĐHCNGTVT`

### 1.1. Snapshot & Xác nhận FK trước cập nhật

Đã kiểm tra FK `hoi_dap_nguon.tai_lieu_id` trỏ đúng tới `3318/QC-ĐHCNGTVT` (`tai_lieu.pham_vi_truy_cap = 'NOI_BO_CAN_BO'`, `phien_ban_tai_lieu.trang_thai_hieu_luc = 'CHUA_XAC_MINH'`):

| Mã QA | Câu hỏi | `pham_vi` trước | `pham_vi` sau | `xac_minh` | `hieu_luc` |
|---|---|---|---|---|---|
| `b1094d3b-63cc-4b17-991b-e95dc081ed95` | Những trường hợp nào cán bộ, viên chức bị hạ bậc thi đua xuống loại B hoặc loại C trong tháng? | `CONG_KHAI` | **`NOI_BO_CAN_BO`** | `CHUA_XAC_MINH` | `CHO_RA_SOAT` |
| `1a60e47c-ea12-4598-a93b-ceffa502f4a8` | Quy định về thời gian làm việc hành chính và chấm công đối với cán bộ, nhân viên khối phòng ban? | `CONG_KHAI` | **`NOI_BO_CAN_BO`** | `CHUA_XAC_MINH` | `CHO_RA_SOAT` |
| `c786aed0-6c6d-48b6-a887-81a6eb3168d7` | Tiêu chuẩn xếp loại thi đua viên chức hoàn thành xuất sắc nhiệm vụ (loại A) hàng tháng đối với cán bộ khối phòng ban? | `CONG_KHAI` | **`NOI_BO_CAN_BO`** | `CHUA_XAC_MINH` | `CHO_RA_SOAT` |
| `01ed2c21-d236-4946-8d65-59a193d3817a` | Đánh giá, xếp loại kết quả lao động hàng tháng của viên chức giảng dạy (loại A, B, C) theo tiêu chí nào? | `CONG_KHAI` | **`NOI_BO_CAN_BO`** | `CHUA_XAC_MINH` | `CHO_RA_SOAT` |

- **Rollback metadata:** Cập nhật lại `pham_vi_truy_cap = 'CONG_KHAI'` cho 4 UUID trên từ snapshot `snapshot_3318_group_d_before.json`.
- **Kiểm tra không rò rỉ cho Guest / Sinh viên:**
  - `GET /api/v1/tai-lieu` (Guest): trả 10 tài liệu công khai, **0** bản ghi `3318/QC-ĐHCNGTVT` hay `102/QC-DHCNGTVT-NB`.
  - `POST /api/v1/tim-kiem` (Guest) với `"3318"`, `"thi đua loại A"`, `"hạ bậc thi đua"`, `"chấm công"`: **0** đoạn trả về từ `3318` hay `102`.
  - `POST /api/v1/cau-hoi` với `doi_tuong=KHAC` / `SINH_VIEN`: **0** rò rỉ nội dung `3318` hay `102`.

---

## 2. KIỂM TRA CHỈ MỤC BM25 71/64

### 2.1. Vì sao 71 đoạn được nạp vào bộ nhớ trong khi chỉ có 64 đoạn công khai?

Trong [`dong_bo_chi_muc.py`](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/quan_ly_phien_ban/dong_bo_chi_muc.py) (hàm `dong_bo_toan_bo` khởi động với `chi_lay_da_xac_minh=False`), `lay_danh_sach_doan_hieu_luc` nạp toàn bộ đoạn không bị `HET_HIEU_LUC` để phục vụ cả endpoint kiểm duyệt nội bộ/thử nghiệm khi admin truyền cờ tương ứng:
- **64 đoạn** thuộc tài liệu `DA_XAC_MINH_HIEU_LUC` và `CONG_KHAI` (`la_thu_nghiem=False`).
- **7 đoạn** thuộc 5 tài liệu `CHUA_XAC_MINH`:
  - `102/QC-DHCNGTVT-NB`: 2 đoạn (`NOI_BO_CAN_BO`)
  - `108/TB-TCKT-2025`: 1 đoạn
  - `128/HD-TCKT-2024`: 1 đoạn
  - `3318/QC-ĐHCNGTVT`: 1 đoạn (`NOI_BO_CAN_BO`)
  - `456/TB-DHCNGTVT-TCKT`: 2 đoạn

### 2.2. Có nhánh truy xuất nào bỏ qua lọc quyền và xác minh không?

Đã kiểm tra toàn bộ các đường truy xuất công khai trong [`dieu_tuyen.py`](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/api/v1/dieu_tuyen.py), [`dong_bo_chi_muc.py`](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/quan_ly_phien_ban/dong_bo_chi_muc.py), [`bo_reranker.py`](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/tim_kiem/bo_reranker.py) và [`bo_danh_gia_can_cu.py`](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/bo_danh_gia_can_cu.py):
1. `POST /api/v1/cau-hoi` (cả nhánh đơn ý định, đa ý định và Q&A): luôn ép `chi_lay_da_xac_minh=True`, `bao_gom_thu_nghiem=False`, lọc `pham_vi_cho_phep` từ JWT (Guest/Sinh viên chỉ có `["CONG_KHAI"]`) và chặn cứng `108`, `128`, `3318`, `102`.
2. `POST /api/v1/tim-kiem`: nếu người dùng không có quyền kiểm duyệt (`not quyen["co_quyen_kiem_duyet"]`), API tự ghi đè `chi_lay_xac_minh=True`, `bao_gom_thu_nghiem=False` và lọc lại bằng `loc_bao_mat_va_xac_minh`.
3. **Kết luận:** Không có nhánh công khai nào bỏ qua lọc quyền/xác minh; 7 đoạn chưa xác minh chỉ tồn tại trong danh sách bộ nhớ dùng chung cho kiểm duyệt và **không thể lọt vào tập ứng viên trả lời công khai**. Do đó giữ nguyên kiến trúc chỉ mục hiện tại để tránh ảnh hưởng kiểm duyệt/hồi quy không cần thiết.
