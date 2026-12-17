# HƯỚNG DẪN GÁN NHÃN & KIỂM ĐỊNH DỮ LIỆU (LABELING GUIDELINE)

## 1. ĐỊNH NGHĨA CÁC NHÃN TRẠNG THÁI

### A. Nhãn xác thực nguồn (`trang_thai_xac_minh` / `PhienBanTaiLieu.trang_thai_hieu_luc`)
- **`DA_XAC_MINH` / `DA_XAC_MINH_HIEU_LUC`:** Đã đối chiếu được văn bản gốc chính thức của UTT, thông tin số liệu (mức thu, thời hạn, điều khoản) nhất quán với văn bản ban hành.
- **`CHUA_XAC_MINH`:** Chưa có tệp PDF/DOCX gốc đối chiếu hoặc có mâu thuẫn số liệu chưa được giải trình (ví dụ: `456`, `128`, `108`, `3318`). **Tuyệt đối không trả lời công khai.**

### B. Nhãn hiệu lực áp dụng (`trang_thai_hieu_luc`)
- **`CON_HIEU_LUC`:** Văn bản/Q&A đang còn hiệu lực áp dụng hiện hành.
- **`CHO_RA_SOAT`:** Đang tạm dừng sử dụng để rà soát (ví dụ 36 Q&A học phí/thanh toán/thi đua/nợ học phí bị cô lập trên staging).
- **`HET_HIEU_LUC`:** Văn bản đã hết thời gian áp dụng hoặc bị thay thế.

### C. Nhãn phạm vi truy cập (`pham_vi_truy_cap`)
- **`CONG_KHAI`:** Sinh viên, phụ huynh, thí sinh và khách vãng lai đều được tra cứu.
- **`NOI_BO_GIANG_VIEN`:** Chỉ giảng viên và cán bộ có scope phù hợp mới được xem.
- **`NOI_BO_CAN_BO`:** Tài liệu nghiệp vụ nội bộ (`102/QC-DHCNGTVT-NB`, `3318/QC-ĐHCNGTVT`), chỉ tài khoản có scope `tai_lieu:noi_bo_can_bo` mới được truy cập.

---

## 2. QUY TẮC GÁN NHÃN & QUYẾT ĐỊNH TRUY XUẤT

Một bản ghi (Q&A hoặc đoạn văn bản) **CHỈ ĐƯỢC PHÉP** tham gia trả lời công khai khi thỏa mãn đồng thời:
1. `la_thu_nghiem == False`
2. `trang_thai_xac_minh` ∈ `{DA_XAC_MINH, DA_XAC_MINH_HIEU_LUC}`
3. `trang_thai_hieu_luc` ∈ `{CON_HIEU_LUC, DA_XAC_MINH_HIEU_LUC}`
4. `pham_vi_truy_cap` ∈ `pham_vi_cho_phep` (trích từ JWT đã ký, không lấy từ UI `doi_tuong`)
5. Có liên kết nguồn thực tế (`so_hieu`, `ten_tai_lieu`, ưu tiên `ma_doan`/`chunk_id`).

---

## 3. VÍ DỤ ĐÚNG / SAI & XỬ LÝ TRƯỜNG HỢP KHÔNG CHẮC CHẮN

| Bản ghi minh họa | Trạng thái | Căn cứ | Được trả lời công khai? | Lý do |
|---|---|---|---|---|
| Chính sách miễn giảm học phí con thương binh (`1d0f9096`) | `DA_XAC_MINH` / `CON_HIEU_LUC` | `512/QD-DHCNGTVT-CTHSSV` (Điều 8, Tr.2) | **Có (`DA_TRA_LOI`)** | Đủ xác minh, công khai, có chunk nguồn thực tế. |
| Tiêu chuẩn học bổng Xuất sắc | `DA_XAC_MINH` / `CON_HIEU_LUC` | `512/QD-DHCNGTVT-CTHSSV` (Điều 4, Tr.1) | **Có (`DA_TRA_LOI`)** | Đúng điều khoản, không suy diễn sang học phí. |
| Quy chế chi tiêu nội bộ (`102/QC-DHCNGTVT-NB`) | `NOI_BO_CAN_BO` | Tài liệu nội bộ | **Không với Guest (`THIEU_CAN_CU` / `403`)** | Chặn theo RBAC JWT scopes. |
| Thông tin chuyển khoản / STK ngân hàng (`108`, `128`) | `CHUA_XAC_MINH` | Không có PDF gốc đối chiếu | **Không (`THIEU_CAN_CU`)** | Rủi ro gian lận/chuyển nhầm; hướng dẫn liên hệ Phòng TC-KT. |
| Mức học phí `590k/650k` & hạn `30/10` (`456`) | `CHUA_XAC_MINH` | Chưa có PDF gốc, mâu thuẫn `18/09/2024` | **Không (`THIEU_CAN_CU`)** | Nguyên tắc: **không chắc chắn → chuyển `CHO_RA_SOAT` / `CHUA_XAC_MINH`**, không tự thay bằng số khác. |
