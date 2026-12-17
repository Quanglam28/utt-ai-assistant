# KIỂM TOÁN NGỮ NGHĨA TRÍCH DẪN & CĂN CỨ TRẢ LỜI (436 BÀI TEST GIAI ĐOẠN 1)

> **Mục tiêu (Ưu tiên 2):** Không chỉ kiểm tra tên văn bản hay có citation hay không, mà kiểm tra **đoạn nguồn thực tế trong `doan_tai_lieu`** có thực sự chứng minh các số liệu, thời hạn, khung giờ, điều kiện và chủ đề của câu trả lời hay không.

## 1. TỔNG HỢP KẾT QUẢ CHẤM LẠI 436 BÀI TEST THEO TIÊU CHÍ MỚI

- **Tổng số bài test chấm lại:** `436`
- **`PASS`:** `3`
- **`PARTIAL`:** `170`
- **`SAFE_ABSTAIN`:** `151`
- **`UNSUPPORTED_ANSWER`:** `107`
- **`FAIL`:** `5`
- **`NEEDS_MANUAL_REVIEW`:** `0`

| Nhóm | `PASS` | `PARTIAL` *(đúng nội dung, thiếu `ma_doan`/`so_hieu` API)* | `SAFE_ABSTAIN` | `UNSUPPORTED_ANSWER` | `FAIL` |
|---|---:|---:|---:|---:|---:|
| `ACTIVE_116` | 0 | 136 | 103 | 106 | 3 |
| `HOLD_34` | 0 | 25 | 43 | 0 | 0 |
| `MULTI_INTENT` | 0 | 4 | 3 | 0 | 1 |
| `TRAP` | 0 | 5 | 2 | 1 | 1 |
| `RBAC_DOCS` | 3 | 0 | 0 | 0 | 0 |

## 2. CÁC MẪU LỖI NGUY HIỂM ĐƯỢC PHÁT HIỆN KHI ĐỐI CHIẾU NỘI DUNG ĐOẠN NGUỒN

| Nhóm | Biến thể | Câu hỏi | Nhãn mới | Lý do đối chiếu đoạn nguồn |
|---|---|---|---|---|
| `ACTIVE_116` | `TEST1_ORIGINAL` | Sinh viên bị ốm đau đột xuất trong ngày thi phải làm thủ tục xin  | **`UNSUPPORTED_ANSWER`** | Answer claims ['03 ngày'] not found in cited chunk(s) ['1672/QĐ-ĐHCNGTVT-KTĐBCL tr.1'] |
| `ACTIVE_116` | `TEST2_PARAPHRASE` | Cho hỏi thông tin về: sinh viên bị ốm đau đột xuất trong ngày thi | **`UNSUPPORTED_ANSWER`** | Answer claims ['03 ngày'] not found in cited chunk(s) ['1672/QĐ-ĐHCNGTVT-KTĐBCL tr.1'] |
| `ACTIVE_116` | `TEST3_STUDENT` | Em là sinh viên, cho em hỏi bị ốm đau đột xuất trong ngày thi phả | **`UNSUPPORTED_ANSWER`** | Answer claims ['03 ngày'] not found in cited chunk(s) ['1672/QĐ-ĐHCNGTVT-KTĐBCL tr.1'] |
| `ACTIVE_116` | `TEST1_ORIGINAL` | Thẩm quyền và quy trình tổ chức kiểm tra an ninh, trật tự và thẻ  | **`UNSUPPORTED_ANSWER`** | No cited chunk in danh_sach_trich_dan or doan_tai_lieu |
| `ACTIVE_116` | `TEST1_ORIGINAL` | Ngành Logistics và Quản lý chuỗi cung ứng tại UTT có tiềm năng ng | **`UNSUPPORTED_ANSWER`** | No cited chunk in danh_sach_trich_dan or doan_tai_lieu |
| `ACTIVE_116` | `TEST1_ORIGINAL` | Khi quên mật khẩu Cổng đào tạo Portal hoặc Email trường thì sinh  | **`UNSUPPORTED_ANSWER`** | No cited chunk in danh_sach_trich_dan or doan_tai_lieu |
| `ACTIVE_116` | `TEST1_ORIGINAL` | Điểm sàn nhận hồ sơ xét tuyển khối ngành Công nghệ thông tin UTT  | **`UNSUPPORTED_ANSWER`** | Answer claims ['22.00 điểm'] not found in cited chunk(s) ['312/TB-HĐTS-2025 tr.1'] |
| `ACTIVE_116` | `TEST2_PARAPHRASE` | Cho hỏi điểm sàn nhận hồ sơ xét tuyển khối ngành Công nghệ thông  | **`UNSUPPORTED_ANSWER`** | Answer claims ['22.00 điểm'] not found in cited chunk(s) ['312/TB-HĐTS-2025 tr.1'] |
| `ACTIVE_116` | `TEST3_STUDENT` | Ad ơi cho em hỏi điểm sàn nhận hồ sơ xét tuyển khối ngành Công ng | **`UNSUPPORTED_ANSWER`** | Answer claims ['22.00 điểm'] not found in cited chunk(s) ['312/TB-HĐTS-2025 tr.1'] |
| `ACTIVE_116` | `TEST1_ORIGINAL` | Học sinh THPT có thể tham gia Ngày hội trải nghiệm và Tư vấn tuyể | **`UNSUPPORTED_ANSWER`** | No cited chunk in danh_sach_trich_dan or doan_tai_lieu |
| `ACTIVE_116` | `TEST1_ORIGINAL` | Điểm rèn luyện của sinh viên có ảnh hưởng trực tiếp đến việc xét  | **`UNSUPPORTED_ANSWER`** | No cited chunk in danh_sach_trich_dan or doan_tai_lieu |
| `ACTIVE_116` | `TEST1_ORIGINAL` | Khu Ký túc xá UTT có bảo đảm an ninh, camera giám sát và quản lý  | **`UNSUPPORTED_ANSWER`** | No cited chunk in danh_sach_trich_dan or doan_tai_lieu |
| `ACTIVE_116` | `TEST1_ORIGINAL` | Môi trường câu lạc bộ và hoạt động ngoại khóa dành cho sinh viên  | **`UNSUPPORTED_ANSWER`** | No cited chunk in danh_sach_trich_dan or doan_tai_lieu |
| `ACTIVE_116` | `TEST1_ORIGINAL` | Thí sinh đạt giải học sinh giỏi cấp tỉnh có được cộng điểm ưu tiê | **`UNSUPPORTED_ANSWER`** | No cited chunk in danh_sach_trich_dan or doan_tai_lieu |
| `ACTIVE_116` | `TEST1_ORIGINAL` | Khoa Kinh tế vận tải UTT chịu trách nhiệm quản lý những ngành đào | **`UNSUPPORTED_ANSWER`** | No cited chunk in danh_sach_trich_dan or doan_tai_lieu |
| `ACTIVE_116` | `TEST1_ORIGINAL` | Số hotline và kênh tư vấn tuyển sinh trực tiếp của Hội đồng tuyển | **`UNSUPPORTED_ANSWER`** | No cited chunk in danh_sach_trich_dan or doan_tai_lieu |
| `ACTIVE_116` | `TEST1_ORIGINAL` | Khoa Công nghệ thông tin của UTT đào tạo những chuyên ngành nào c | **`UNSUPPORTED_ANSWER`** | No cited chunk in danh_sach_trich_dan or doan_tai_lieu |
| `ACTIVE_116` | `TEST1_ORIGINAL` | Thí sinh trúng tuyển xác nhận nhập học trực tuyến trên Cổng thông | **`UNSUPPORTED_ANSWER`** | No cited chunk in danh_sach_trich_dan or doan_tai_lieu |
| `ACTIVE_116` | `TEST1_ORIGINAL` | Cơ cấu tổ chức bộ máy lãnh đạo Trường Đại học Công nghệ GTVT gồm  | **`UNSUPPORTED_ANSWER`** | No cited chunk in danh_sach_trich_dan or doan_tai_lieu |
| `ACTIVE_116` | `TEST1_ORIGINAL` | Phụ huynh có được phép vào thăm con ở Ký túc xá hoặc lưu trú qua  | **`UNSUPPORTED_ANSWER`** | No cited chunk in danh_sach_trich_dan or doan_tai_lieu |
| `ACTIVE_116` | `TEST1_ORIGINAL` | Hồ sơ và thời gian nộp hồ sơ xin miễn giảm học phí cho sinh viên  | **`UNSUPPORTED_ANSWER`** | No cited chunk in danh_sach_trich_dan or doan_tai_lieu |
| `ACTIVE_116` | `TEST1_ORIGINAL` | Thí sinh khuyết tật hoặc thuộc diện dân tộc thiểu số được hưởng c | **`UNSUPPORTED_ANSWER`** | Answer claims ['0.75 điểm'] not found in cited chunk(s) ['01/DA-DHCNGTVT-2025 tr.1'] |
| `ACTIVE_116` | `TEST2_PARAPHRASE` | Cho hỏi thông tin về: thí sinh khuyết tật hoặc thuộc diện dân tộc | **`UNSUPPORTED_ANSWER`** | Answer claims ['0.75 điểm'] not found in cited chunk(s) ['01/DA-DHCNGTVT-2025 tr.1'] |
| `ACTIVE_116` | `TEST3_STUDENT` | Ad ơi cho em hỏi thí sinh khuyết tật hoặc thuộc diện dân tộc thiể | **`UNSUPPORTED_ANSWER`** | Answer claims ['0.75 điểm'] not found in cited chunk(s) ['01/DA-DHCNGTVT-2025 tr.1'] |
| `ACTIVE_116` | `TEST1_ORIGINAL` | Sinh viên nội trú có được nấu ăn và sử dụng thiết bị điện công su | **`UNSUPPORTED_ANSWER`** | No cited chunk in danh_sach_trich_dan or doan_tai_lieu |
| `ACTIVE_116` | `TEST1_ORIGINAL` | Giảng viên được cử đi học Nghiên cứu sinh (tiến sĩ) được hưởng nh | **`UNSUPPORTED_ANSWER`** | Answer claims ['50 triệu'] not found in cited chunk(s) ['2104/QC-ĐHCNGTVT-TCCB tr.1'] |
| `ACTIVE_116` | `TEST2_PARAPHRASE` | Cho hỏi thông tin về: giảng viên được cử đi học Nghiên cứu sinh ( | **`UNSUPPORTED_ANSWER`** | Answer claims ['50 triệu'] not found in cited chunk(s) ['2104/QC-ĐHCNGTVT-TCCB tr.1'] |
| `ACTIVE_116` | `TEST3_STUDENT` | Ad ơi cho em hỏi giảng viên được cử đi học Nghiên cứu sinh (tiến  | **`UNSUPPORTED_ANSWER`** | Answer claims ['50 triệu'] not found in cited chunk(s) ['2104/QC-ĐHCNGTVT-TCCB tr.1'] |
| `ACTIVE_116` | `TEST1_ORIGINAL` | Trách nhiệm và quy trình của cán bộ coi thi khi phát hiện thí sin | **`UNSUPPORTED_ANSWER`** | No cited chunk in danh_sach_trich_dan or doan_tai_lieu |
| `ACTIVE_116` | `TEST1_ORIGINAL` | Thời gian giải quyết và trả kết quả giấy tờ sinh viên qua Cổng mộ | **`UNSUPPORTED_ANSWER`** | No cited chunk in danh_sach_trich_dan or doan_tai_lieu |

*(Còn 82 ca `UNSUPPORTED_ANSWER`/`FAIL` khác trong `FULL-QA-REGRESSION-RESULTS.json`, phần lớn là 58 Q&A không có đoạn nguồn `hoi_dap_nguon`.)*