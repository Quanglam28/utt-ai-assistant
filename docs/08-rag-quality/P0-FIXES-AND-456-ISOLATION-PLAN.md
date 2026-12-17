# BÁO CÁO KHẮC PHỤC LỖI P0 & PHƯƠNG ÁN CÔ LẬP NGUỒN `456/TB-DHCNGTVT-TCKT`

**Ngày thực hiện:** 03/12/2026  
**Môi trường:** Staging (`127.0.0.1:5435/utt_ai_assistant_staging`, `BAT_LLM=False`, `GEMINI_API_KEY=""`, `FAISS_ACTIVE=False`, `BAT_SUBCHUNK_DIEU=False`)  
**Trạng thái `456/TB-DHCNGTVT-TCKT` hiện tại:** **Chưa thay đổi** (`DA_XAC_MINH_HIEU_LUC`) — đang chờ phê duyệt của người dùng.

---

## 1. NGUYÊN NHÂN GỐC CÁC LỖI ĐÃ KHẮC PHỤC (PHẦN B & PHẦN C)

1. **`P5` và `P6` vượt qua Answerability dù đoạn nguồn không trả lời phương thức thanh toán:**
   - `BoDanhGiaCanCu._kiem_tra_can_cu_ngu_nghia` trước đây chỉ kiểm tra độ phủ từ vựng (`cw_cov`, `idf_cov`, `bg_top3_cov`) và điểm reranker (`top_rr`), chưa kiểm định **loại thông tin & căn cứ bắt buộc** theo miền nghiệp vụ.
   - `P5` (*"chuyển thẳng vào tài khoản chung của trường"*) khớp từ rời (`"tài khoản"`, `"chuyển"`, `"trường"`) với `1710/QĐ-ĐHCNGTVT` p.22 (*"tài khoản cá nhân của sinh viên"*, *"chuyển sang hình thức đào tạo"*); `P6` (*"Cách nộp học phí an toàn"*) khớp từ rời với `845/QĐ-ĐHCNGTVT-VP` p.1 (*"nộp đơn"*, *"ngân hàng chính sách"*).
   - **Khắc phục:** Bổ sung kiểm định thông tin thanh toán trong [bo_danh_gia_can_cu.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/bo_danh_gia_can_cu.py) (`_la_cau_hoi_huong_dan_thanh_toan`, `_doan_la_can_cu_thanh_toan_hop_le`, `_thong_bao_thieu_can_cu_thanh_toan`) áp dụng thống nhất cho cả `DOCUMENT_CHUNK` và `QA_EXACT`/`QA_FUZZY` (không hardcode `P5`/`P6`), đồng thời thêm `"128/HD-TCKT-2024"` vào `SO_HIEU_BI_CHAN_MAC_DINH` tại [ung_vien_rag.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/ung_vien_rag.py). Khi câu hỏi yêu cầu hướng dẫn thanh toán/tài khoản mà không có văn bản tài chính đã xác minh thực sự chứa hướng dẫn thanh toán, hệ thống trả `THIEU_CAN_CU` (`citations=[]`) và hướng dẫn kiểm tra Cổng thông tin sinh viên UTT hoặc Phòng Tài chính - Kế toán.
2. **Lỗi hiển thị OOV `"000đ"` ở `T7`, `T8`:**
   - `_tach_tu_chuan` tách dấu `.` trong `"385.000đ"`, `"565.000đ"` thành `["385", "000đ"]`, sau đó `"385"` bị bỏ qua vì là số thuần (`\d+`) còn `"000đ"` lọt thành token OOV.
   - **Khắc phục:** Chuẩn hóa số tiền VNĐ trong `_tach_tu_chuan` (`385.000đ` → `385000 đ`), bỏ qua token số tiền khi đếm OOV, và kiểm tra trực tiếp giá trị số tiền cụ thể nêu trong câu hỏi với đoạn trích để trả lời từ chối rõ ràng mức `385.000đ` / `565.000đ`.
3. **Lỗi `P4` (*"hướng dẫn 128"*) từ chối nhầm bằng Thông báo `108`:**
   - Nhánh `3.2` trong [dieu_tuyen.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/api/v1/dieu_tuyen.py) và `PHAM_VI_DICH_VU_VA_BAO_MAT` trước đây gộp `"chuyển khoản học phí"`, `"số tài khoản"`, `"agribank"` vào chung thông báo của `108/TB-TCKT-2025`.
   - **Khắc phục:** Tách rõ thông báo từ chối theo đúng văn bản được hỏi (`108/TB-TCKT-2025` cho `108`, `128/HD-TCKT-2024` cho `128`, và thông báo chung cho câu hỏi thanh toán không nêu số hiệu).

---

## 2. PHƯƠNG ÁN TẠM CÔ LẬP NGUỒN `456/TB-DHCNGTVT-TCKT` (CHỜ PHÊ DUYỆT)

- **Snapshot trạng thái trước thao tác:** [snapshot_456_before_isolation.json](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/snapshot_456_before_isolation.json).
- **Đối tượng cần chuyển trạng thái trên PostgreSQL staging (KHÔNG sửa 150 Q&A gốc trong `kho_hoi_dap.json`, KHÔNG thay bằng số tiền khác):**
  1. `PhienBanTaiLieu` `f90dc338-6bf0-4b6d-be2b-95ba02f4c5c8` (`456/TB-DHCNGTVT-TCKT`, phiên bản `2024.1`, gồm 2 đoạn `a236adab-...` và `4564cda2-...`): chuyển `trang_thai_hieu_luc` từ `DA_XAC_MINH_HIEU_LUC` → **`CHUA_XAC_MINH`**, sau đó chạy lại `dong_bo_toan_bo(db, chi_lay_da_xac_minh=True)` để loại 2 đoạn của `456` khỏi chỉ mục BM25 (`68 → 66` đoạn).
  2. `KhoHoiDap` đang `CON_HIEU_LUC` gắn nguồn `456/TB-DHCNGTVT-TCKT`:
     - **`111ce59e-adce-413b-8954-490e5cfb810e`** (*"Lộ trình điều chỉnh tăng học phí hàng năm của UTT tuân theo quy định nào của Chính phủ?"*, hiện `DA_XAC_MINH / CON_HIEU_LUC`, nguồn `456/TB-DHCNGTVT-TCKT`, `doan_id=None`): đề xuất chuyển `trang_thai_hieu_luc` → **`CHO_RA_SOAT`** (5 Q&A còn lại gắn `456` gồm `0050c98c`, `52e88eae`, `8dd52f0f`, `910bff3c`, `c95c5f71` đã ở trạng thái `CHO_RA_SOAT`).

### Danh sách toàn bộ Q&A và câu trả lời bị ảnh hưởng nếu cô lập `456`
- **Q&A trong CSDL:**
  - `111ce59e-adce-413b-8954-490e5cfb810e` (đang `CON_HIEU_LUC`): sẽ bị chặn nếu chuyển `CHO_RA_SOAT`.
  - `0050c98c`, `52e88eae`, `8dd52f0f`, `910bff3c`, `c95c5f71`: đã ở trạng thái `CHO_RA_SOAT` từ trước, không thay đổi thêm.
- **7 phản hồi kiểm thử bị ảnh hưởng trực tiếp (trước đây trả từ 2 đoạn BM25 của `456`):**
  1. `T1` (*Học phí chương trình chuẩn UTT năm học 2024–2025?*): chuyển từ `DA_TRA_LOI` (`456`, `590k/650k`) → `THIEU_CAN_CU` (`[]`).
  2. `T2` (*Học phí ngành Kỹ thuật năm học 2024–2025?*): chuyển từ `DA_TRA_LOI` (`456`, `650k`) → `THIEU_CAN_CU` (`[]`).
  3. `T3` (*Học phí ngành Kinh tế năm học 2024–2025?*): chuyển từ `DA_TRA_LOI` (`456`, `590k`) → `THIEU_CAN_CU` (`[]`).
  4. `T5` (*Hạn nộp học phí học kỳ I năm học 2024–2025?*): chuyển từ `DA_TRA_LOI` (`456`, `30/10`) → `THIEU_CAN_CU` (`[]`), chấm dứt trả sai hạn `30/10` so với `18/09/2024`.
  5. `T6` (*Hạn nộp học phí học kỳ II năm học 2024–2025?*): chuyển từ `DA_TRA_LOI` (`456`, `31/03`) → `THIEU_CAN_CU` (`[]`).
  6. `D07` (*Mức thu học phí một tín chỉ năm học 2024 - 2025 là bao nhiêu?*): chuyển từ `DA_TRA_LOI` (`456`, `590k/650k`) → `THIEU_CAN_CU` (`[]`).
  7. `D10` (*Chế độ miễn giảm học phí cho con thương binh và tiêu chuẩn học bổng xuất sắc?*): vẫn **`DA_TRA_LOI`**, giữ nguyên đầy đủ 2 phần trả lời từ **`512/QD-DHCNGTVT-CTHSSV`** (Điều 8 và Điều 4), **chỉ bỏ** đoạn chèn thêm `456` (`590k/650k`) ở phần 1.

---

## 3. KẾT QUẢ KIỂM THỬ SAU KHI SỬA PHẦN B & PHẦN C (CHƯA CÔ LẬP `456`)

Kết quả lưu tại [p0_fixes_eval_results.json](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/p0_fixes_eval_results.json):
- **Nhóm thanh toán (`P1–P6` + `P7_QA128`):** **7/7 PASS** — Toàn bộ trả `THIEU_CAN_CU`, `citations=[]`, không rò rỉ STK/128, không lấy `1710` p.22 (`P5`) hay `845` p.1 (`P6`), `P4` từ chối đúng `Hướng dẫn 128/HD-TCKT-2024` (không nhầm sang `108`), và chặn luôn Q&A `a57bee39` gắn `128`.
- **Nhóm học phí (`T1–T8`):**
  - `T4, T7, T8`: **PASS** (`THIEU_CAN_CU`, `citations=[]`). `T7` và `T8` không còn lỗi OOV `"000đ"`, nêu rõ không có căn cứ cho mức `385.000đ` / `565.000đ`.
  - `T1, T2, T3, T5, T6`: vẫn trả từ `456` (`DA_TRA_LOI`) do đang chờ phê duyệt cô lập `456`.
- **Nhóm hồi quy (`D04, D12, D11, D14, D07, D10`):**
  - `D04, D12, D11, D14`: **PASS** (`THIEU_CAN_CU`, `citations=[]`).
  - `D10`: **PASS** cấu trúc đa ý định, giữ nguyên nguồn `512/QD-DHCNGTVT-CTHSSV` (Điều 8 & Điều 4), phần phụ học phí vẫn gắn `456` do chưa cô lập `456`.
  - `D07`: vẫn trả `456` do chưa cô lập `456`.
- **4 bộ kiểm thử tự động (chạy lại sau lần sửa cuối):**
  - `kiem_thu_kien_truc_rag_sau_sua.py`: **6/6 PASS**
  - `kiem_thu_live_chat_e2e.py`: **6/6 PASS**
  - `kiem_tra_hoi_quy_nguon_xac_minh.py`: **4/4 PASS (100%)**
  - `kiem_thu_faiss_adapter.py`: **5/5 PASS**
