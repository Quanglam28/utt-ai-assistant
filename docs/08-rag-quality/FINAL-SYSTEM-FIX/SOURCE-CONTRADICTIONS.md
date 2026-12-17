# BÁO CÁO ĐỐI CHIẾU NGUỒN GỐC & MÂU THUẪN TÀI LIỆU (SOURCE PROVENANCE & CONTRADICTIONS)

## 1. Phân loại xuất xứ 4 cấp (A / B / C / D) — Không lấy cờ DB `DA_XAC_MINH` làm bằng chứng xuất xứ

- **Nhóm A (Có tệp PDF/HTML chính thức đủ nội dung trên đĩa & đã đối chiếu):** Chỉ duy nhất **`1710/QĐ-ĐHCNGTVT`** (`du_lieu/QUYET_DINH_1710_QD_DHCNGTVT.pdf`, `du_lieu/trang_1710.html`, `du_lieu/toan_van_1710.txt`).
- **Nhóm B (Chỉ có đoạn nội dung + metadata trong DB `5435`, `tep_tai_lieu = 0`, chưa có PDF/HTML gốc trên đĩa):** `23` văn bản công khai còn lại ở trạng thái DB `DA_XAC_MINH_HIEU_LUC` (bao gồm `2104`, `512`, `215`, `312`, `1457`, `01/GT`, `368`, `01/DA`, `12/QC`, `689`, `1672`, `1892`, ...).
- **Nhóm C (Nguồn chưa xác minh / nội bộ bị chặn):** `5` văn bản (`102/QC-DHCNGTVT-NB`, `108/TB-TCKT-2025`, `128/HD-TCKT-2024`, `3318/QC-ĐHCNGTVT`, `456/TB-DHCNGTVT-TCKT`).
- **Nhóm D:** Không tìm được căn cứ -> `THIEU_CAN_CU`.

## 2. Kết quả rà soát 6 tài liệu trọng điểm (`2104`, `512`, `215`, `312`, `1457`, `01/GT`)

| Số hiệu | Phân loại thực tế | URL trong `danh_muc_tai_lieu.json` | Đối chiếu nguồn chính thức `utt.edu.vn` & nội dung DB | Kết luận |
| --- | --- | --- | --- | --- |
| `312/TB-HĐTS-2025` | **B (Không có PDF)** | `https://utt.edu.vn/tuyensinh/thong-bao-diem-san-xet-tuyen-n312.html` (URL dạng `-n312.html` placeholder) | DB ghi CNTT/Ô tô/Logistics `18.00–21.00`, KTXD `16.00–17.50`, Vĩnh Phúc/Thái Nguyên `15.00`. **Thông báo chính thức ngày 21/07/2025 tại [a16360.html](https://utt.edu.vn/vn/tuyensinh/tuyen-sinh-dai-hoc/thong-bao-diem-san-dang-ky-xet-tuyen-dai-hoc-chinh-quy-nam-2025-a16360.html) ghi PT2 `>= 16.00` (riêng Luật `>= 18.00`, Toán/Văn `>= 6.0`), PT3 `>= 18.00`, TSA `>= 40.18`, HSA `>= 56.75`, SPT `>= 10.95`**, đồng thời nhấn mạnh đây là điểm sàn nộp hồ sơ, không phải điểm chuẩn. | **MÂU THUẪN TRỰC TIẾP VỚI NGUỒN WEB CHÍNH THỨC — CẦN CHỜ DUYỆT SỬA/THAY THẾ SQL** |
| `01/GT-DHCNGTVT` | **B (Không có PDF)** | `https://utt.edu.vn/vn/utt/gioi-thieu-n18.html` (URL `-n18.html`) | Trụ sở Hà Nội `(024) 3854 4264` và Vĩnh Phúc `(0211) 3867 405` khớp `utt.edu.vn`; riêng **Cơ sở Thái Nguyên** DB ghi `(0208) 3856 465` trong khi trang `utt.edu.vn` hiện ghi `0208.385.6545` (và đổi địa danh sau sáp nhập hành chính). | **LỆCH SỐ ĐIỆN THOẠI THÁI NGUYÊN & THIẾU FILE GỐC** |
| `2104/QC-ĐHCNGTVT-TCCB` | **B (Không có PDF)** | `https://utt.edu.vn/vn/to-chuc-can-bo/quy-che-boi-duong-vien-chuc-n2104.html` (URL `-n2104.html`) | Tra cứu `utt.edu.vn` không thấy văn bản số hiệu `2104/QC`. Bên cạnh đó Q&A `#16` trong DB lại ghi `03 lần + bồi hoàn kinh phí` trái với đoạn DB Điều 6 ghi `tối thiểu 05 năm`. | **CHƯA XÁC MINH ĐƯỢC FILE GỐC; Q&A #16 TRÁI ĐOẠN DB** |
| `512/QD-DHCNGTVT-CTHSSV` | **B (Không có PDF)** | `https://utt.edu.vn/vn/utt/quy-dinh-hoc-bong-n45.html` (URL `-n45.html`) | Tra cứu `utt.edu.vn` không thấy số hiệu `512/QD`. Đoạn DB Điều 4 chỉ quy định `không có điểm F` & `>= 14 tín chỉ`, không đề cập điều kiện `kỷ luật Khiển trách` như Q&A `#15` từng khẳng định. | **CHƯA XÁC MINH ĐƯỢC FILE GỐC; Q&A #15 VƯỢT QUÁ NGUỒN** |
| `215/QD-DHCNGTVT-KTX` | **B (Không có PDF)** | `https://utt.edu.vn/vn/utt/ky-tuc-xa-sinh-vien-n50.html` (URL `-n50.html`) | Tra cứu `utt.edu.vn` không thấy số hiệu `215/QD`. Đoạn DB Điều 3 chỉ nêu `05h30–23h00`, không có `an ninh 24/7`, `Hà Nội và Vĩnh Phúc`, hay `thủ tục đăng ký` (`#100`). | **CHƯA XÁC MINH ĐƯỢC FILE GỐC; Q&A #75 VƯỢT QUÁ NGUỒN** |
| `1457/QĐ-ĐHCNGTVT` | **B (Không có PDF)** | `https://utt.edu.vn/vn/utt/co-cau-to-chuc/khoa-cong-nghe-thong-tin-n1457.html` (URL `-n1457.html`) | Số hiệu Quyết định `1457/QĐ-ĐHCNGTVT` (23/08/2011, thành lập Khoa CNTT) có xác nhận trên `utt.edu.vn`, nhưng chưa lưu file PDF gốc trong `du_lieu/` và không có danh sách phòng thí nghiệm (`#86`). | **SỐ HIỆU THẬT NHƯNG THIẾU FILE PDF GỐC ĐỐI CHIẾU** |

*(Không thực hiện cập nhật SQL hay thay đổi dữ liệu 115/35 theo đúng giới hạn phê duyệt.)*
