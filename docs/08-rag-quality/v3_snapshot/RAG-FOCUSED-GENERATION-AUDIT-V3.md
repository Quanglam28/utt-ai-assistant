# BÁO CÁO VÒNG SỬA CÓ KIỂM SOÁT: LOẠI BỎ NỘI DUNG LẠC ĐỀ & ĐÁNH GIÁ TOÀN BỘ CÂU TRẢ LỜI (V3)

**Ngày thực hiện:** 03/12/2026  
**Cấu hình bắt buộc:** `BAT_LLM=False`, `GEMINI_API_KEY=""`, `FAISS_ACTIVE=False` trên PostgreSQL Staging (`127.0.0.1:5435/utt_ai_assistant_staging`)  
**Dữ liệu nguyên văn:** [diverse_eval_v3.json](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/diverse_eval_v3.json) (21 câu: `D01–D14`, `N01–N04` và 3 câu diễn đạt mới `N05–N07`).

---

## I. CÁC THAY ĐỔI ĐÃ THỰC HIỆN (1 VÒNG SỬA CÓ KIỂM SOÁT)

1. **Bỏ ép khung 3 phần & loại bỏ trích dẫn lạc đề ([bo_sinh.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/bo_sinh.py)):**
   - Khi chỉ có 1 đoạn đủ tốt, trả lời ngắn gọn theo 1 đoạn kèm trích dẫn, không kéo thêm kết quả thứ 2/3 chỉ để lấp đầy mục 2–3.
   - Chỉ giữ đoạn bổ sung nếu có độ phủ cao (`cov_ratio >= 0.45` hoặc `bg_hits >= 2` và `diem >= best * 0.72`); `danh_sach_trich_dan` chỉ chứa các nguồn thực sự tham gia sinh câu trả lời.
   - Bổ sung kiểm tra hành động thủ tục: khi câu hỏi hỏi thủ tục/quy trình nhưng đoạn căn cứ chỉ nêu đối tượng/tiêu chuẩn, gắn lưu ý rõ phần hướng dẫn chi tiết chưa có trong đoạn căn cứ.
2. **Phân rã QĐ 1710 theo `Điều` tại tầng chỉ mục ([dong_bo_chi_muc.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/quan_ly_phien_ban/dong_bo_chi_muc.py)):**
   - Tự động tách các văn bản dài theo trang PDF (`>= 5` trang và có trang `> 1500` ký tự, cụ thể là `1710/QĐ-ĐHCNGTVT` thành 26 đơn vị `Điều`) ngay trong `lay_danh_sach_doan_hieu_luc()`, giữ nguyên 100% bảng `doan_tai_lieu` gốc và các liên kết `HoiDapNguon.doan_id`, bảo toàn `ma_doan`, `tai_lieu_id`, `so_hieu`, `dieu_khoan`, `so_trang`, `trang_thai_xac_minh`, `trang_thai_hieu_luc`, `pham_vi_truy_cap`.
3. **Xử lý từ khẩu ngữ tự nhiên ([bo_danh_gia_can_cu.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/bo_danh_gia_can_cu.py)):**
   - Bổ sung nhóm từ khẩu ngữ thông thường (`lỡ`, `nhầm`, `lâu`, `vội`, `quên`, `mất`, `kịp`, `sớm`, `muộn`, `bữa`, `hôm`, `xíu`, `chút`) vào `TU_DUNG_KIEM_DINH` để không từ chối nhầm các câu có khái niệm nghiệp vụ rõ ràng như `N03` (*"rút học phần"*).
4. **Kiểm toán `HoiDapNguon` & lưu `TrichDanTinNhan` cho nhánh đa ý định ([dieu_tuyen.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/api/v1/dieu_tuyen.py)):**
   - Kiểm tra 120 bản ghi `HoiDapNguon` vừa liên kết: giữ **`64`** liên kết có `cov >= 0.40` và khớp số liệu thực tế; gỡ bỏ (`doan_id = NULL`) **`56`** liên kết yếu/không chứng minh trực tiếp.
   - Sửa nhánh đa ý định (`3.6`) để lưu đầy đủ `TrichDanTinNhan` vào PostgreSQL cho từng citation có `ma_doan` (khắc phục lỗi `db_doan_ids` rỗng ở `D10`, `N02`).

---

## II. KẾT QUẢ KIỂM THỬ UNIT & HỒI QUY

- `kiem_thu/kiem_thu_kien_truc_rag_sau_sua.py`: **6/6 PASS** (`0.007s`, đã cập nhật `test_04` khớp hành vi 1–2 citation liên quan trực tiếp).
- `kiem_thu/kiem_thu_live_chat_e2e.py`: **6/6 PASS** (`1.303s`).
- `kiem_thu/kiem_tra_hoi_quy_nguon_xac_minh.py`: **4/4 PASS (100%)** (`0` rò rỉ `108/TB`, `3318/QC`, `102/QC`, True Abstention `19/19`).
- `kiem_thu/kiem_thu_faiss_adapter.py`: **5/5 PASS** (`0.185s`).

---

## III. ĐÁNH GIÁ NGHIÊM NGẶT TOÀN BỘ CÂU TRẢ LỜI TRÊN 21 CÂU (`D01–D14`, `N01–N07`)

*(Tiêu chuẩn PASS nghiêm ngặt: trả lời đúng yêu cầu, KHÔNG chứa thông tin lạc đề ở bất kỳ mục nào, có căn cứ trực tiếp, citation khớp nội dung, hoặc từ chối/nêu rõ phần thiếu khi không có căn cứ.)*

| ID | Trạng thái | Tóm tắt nội dung toàn bộ câu trả lời & Citation V3 | Đánh giá nghiêm ngặt |
|---|---|---|---|
| **D01** | `DA_TRA_LOI` | Mục 1: `1710` Điều 19 (liên thông); Mục 2: `1710` Điều 9 (điểm P/F/I/X/R). Citation: `1710` p.27, p.13. | **FAIL** — Cả mục 1 và mục 2 đều sai trọng tâm đăng ký học phần tín chỉ. |
| **D02** | `DA_TRA_LOI` | Mục 1: `215` Điều 3 (đối tượng ưu tiên KTX, chưa có lưu ý thiếu bước thủ tục vì có chữ `"đăng ký"` hoặc thiếu check KTX); Mục 2: `1439` Cơ sở Thái Nguyên. | **FAIL** — Mục 1 chưa trả lời thủ tục đăng ký KTX (chỉ nêu đối tượng ưu tiên) và mục 2 kéo thêm `1439` Thái Nguyên không cần thiết. |
| **D03** | `DA_TRA_LOI` | Mục 1: `01/DA` Điều 1 (điều kiện tuyển sinh); Mục 2: `1710` Điều 9 (điểm P/F). | **FAIL** — Sai trọng tâm cả 2 mục. |
| **D04** | `DA_TRA_LOI` | Mục 1: `1710` Điều 22 (lưu trữ tài liệu); Mục 2: `2104` (giảng viên đi học tiến sĩ). | **FAIL (Hồi quy)** — Kho không có số liệu `95%` nhưng lần này lọt qua Answerability và trả lời sai chủ đề. |
| **D05** | `DA_TRA_LOI` | 1 đoạn ngắn `1710` Điều 9 (điểm F < 4,0, điểm 0 thi) — chỉ có 1 citation `1710` p.13, không nêu tiền học lại. | **PARTIAL / FAIL** — Không sai sang học bổng, nhưng không trả lời việc đóng tiền học lại từ đầu và không nêu rõ phần thiếu. |
| **D06** | `DA_TRA_LOI` | Mục 1: `1710` Điều 9 (điểm P/F/I/X/R); Mục 2: `368` Điều 6 (khối lượng tín chỉ). | **FAIL** — Cả 2 mục đều bỏ sót đoạn `"b) Học cải thiện..."` (`1710` p.20). |
| **D07** | `DA_TRA_LOI` | **1 đoạn ngắn duy nhất** từ `456/TB-DHCNGTVT-TCKT` Mục 1 (`590.000`, `650.000 VNĐ/tín chỉ`, CLC `1.2–1.5 lần`), **1 citation duy nhất** (`456` p.1). | **PASS** — Đúng trọng tâm, ngắn gọn, 0 nội dung lạc đề ở bất kỳ mục nào. |
| **D08** | `DA_TRA_LOI` | Mục 1: `1710` Điều 9 (điểm P/F); Mục 2: `512` Điều 4 (tiêu chuẩn HBKKHT Xuất sắc). | **FAIL** — Mục 2 đúng nhưng mục 1 bị `1710` Điều 9 lạc đề chiếm chỗ. |
| **D09** | `DA_TRA_LOI` | 1 đoạn ngắn `1710` Điều 9 (đánh giá học phần), 1 citation `1710` p.13. | **FAIL** — Sai trọng tâm hiệu lực theo khóa tuyển sinh (`K74` vs `K75`). |
| **D10** | `DA_TRA_LOI` | Đủ 2 ý (`512` Điều 8 miễn giảm + `456` mức thu + `512` Điều 4 HBKKHT Xuất sắc), `db_unique = 3` (`456`, `512` p.2, `512` p.1). | **PASS** — Trả lời đúng cả 2 ý, trích dẫn khớp DB (`db_doan_ids` đủ 3 UUID). |
| **D11** | `THIEU_CAN_CU` | Từ chối `108/TB-TCKT-2025` chưa xác minh (`[]`). | **PASS** |
| **D12** | `DA_TRA_LOI` | Mục 1: `1710` Điều 5 (liên kết đào tạo); Mục 2: `1710` Điều 16 (chuyển ngành). | **FAIL (Hồi quy OOS)** — Sau khi sub-chunk `1710`, câu `"phi công dân dụng"` lọt qua OOV guard và trả lời sai sang liên kết đào tạo/chuyển ngành. |
| **D13** | `DA_TRA_LOI` | Mục 1: `845` Điều 3 (nộp đơn nghỉ học tạm thời/bảo lưu trên Cổng một cửa điện tử); Mục 2: `1710` Điều 15 (điều kiện nghỉ học tạm thời/bảo lưu). | **PASS** — Cả 2 mục và 2 citation (`845` p.1, `1710` p.25) đều liên quan trực tiếp. |
| **D14** | `THIEU_CAN_CU` | Chặn `doi_tuong="CAN_BO"` giả mạo khi truy cập `102/QC-DHCNGTVT-NB` (`[]`). | **PASS** |
| **N01** | `DA_TRA_LOI` | Mục 1: `1710` + `368` (học kỳ phụ/hè tối đa `8 tín chỉ`); Mục 2–3: `1710` Điều 6, Điều 7 (học kỳ phụ). | **PASS** — Các mục và citation (`1710` p.8, p.6; `368` p.1) đều đúng chủ đề học kỳ phụ. |
| **N02** | `DA_TRA_LOI` | Ý 1: `368` Điều 12 (`10%`, `30%`, `60%`); Ý 2: `1710` Điều 9 (`02 điểm thành phần... trọng số theo đề cương chi tiết`). `db_unique = 2`. | **PASS** — Sau khi tách `1710` theo Điều, Ý 2 đã lấy đúng `Điều 9` và lưu đủ `db_doan_ids`. |
| **N03** | `DA_TRA_LOI` | Mục 1: `1710` Điều 7 khoản 3 (rút bớt học phần trong 02 tuần / 01 tuần); Mục 2: `1710` khoản 4 Học vượt. | **PARTIAL / FAIL** — Mục 1 trả lời xuất sắc dù có từ khẩu ngữ `"lỡ, nhầm, lâu"`, nhưng mục 2 kéo thêm `"4. Học vượt"` không liên quan trực tiếp đến rút học phần. |
| **N04** | `DA_TRA_LOI` | 1 đoạn ngắn `368` Điều 6 (khối lượng đăng ký 14–24 tín chỉ), 1 citation `368` p.1. | **FAIL** — Sai trọng tâm (không trả lời ngưỡng `> 50%` của `1710` Điều 11). |
| **N05** | `DA_TRA_LOI` | Mục 1–3: `1710` Điều 9 khoản 2 (`60%` lý thuyết, thực hành vắng `> 20%` cấm thi). | **PASS** — Đúng trọng tâm chuyên cần/dự thi. |
| **N06** | `DA_TRA_LOI` | Mục 1: `512` Điều 8 (`Miễn 100% học phí: Sinh viên là con liệt sĩ...`); Mục 2: `1710` Điều 9 (`- An ninh... điểm P/F`). | **FAIL** — Mục 1 đúng hoàn toàn nhưng mục 2 vẫn kéo `1710` Điều 9 lạc đề vào câu trả lời và citation. |
| **N07** | `THIEU_CAN_CU` | Từ chối câu OOS `"lái máy bay trực thăng"` (`[]`). | **PASS** |

---

## IV. TỔNG KẾT TRUNG THỰC SAU VÒNG SỬA V3

- **Số câu đạt PASS nghiêm ngặt (không có nội dung lạc đề ở bất kỳ mục nào):** **9/21** (`D07`, `D10`, `D11`, `D13`, `D14`, `N01`, `N02`, `N05`, `N07`).
- **Số câu FAIL / còn lỗi:** **12/21** (`D01`, `D02`, `D03`, `D04`, `D05`, `D06`, `D08`, `D09`, `D12`, `N03`, `N04`, `N06`), trong đó có 3 nguyên nhân rõ ràng cần lưu ý cho kiểm toán độc lập:
  1. Đoạn `"- An ninh và được xác nhận hoàn thành chương trình Giáo dục thể chất... P/F/I/X/R"` trong `1710` Điều 9 chiếm ưu thế giả tạo khi tách sub-block, gây nhiễu cho `D01, D03, D06, D08, N06`.
  2. Khi sub-chunk `1710` làm tăng số đoạn ứng viên, ngưỡng `oov_tokens == 1` trong `BoDanhGiaCanCu` để lọt `D12` (*"phi công dân dụng"*) và `D04` (*"tỷ lệ việc làm"*).
  3. Chế độ offline `BAT_LLM=False`, `FAISS_ACTIVE=False` không có mô hình ngữ nghĩa nên không phân biệt được câu hỏi thủ tục thực tế (`D02` chỉ có tiêu chuẩn ưu tiên) hoặc từ đồng nghĩa (*"trượt"* vs *"không đạt"* ở `N04`).

Dừng tại đây để bàn giao kiểm toán độc lập.
