# D8 — Quản lý vòng đời tài liệu

## Phạm vi và dữ liệu

D8 chỉ dùng cụm DEV/test riêng. Bốn cờ D7/D8 mặc định tắt. Khi bật `BAT_QUAN_LY_VONG_DOI_TAI_LIEU`, ứng dụng đăng ký API dưới `/api/v1/d8/tai-lieu` và bổ sung bộ điều phối câu hỏi. Khi đóng băng kho, API chặn thao tác ghi và giao diện khóa tải lên, duyệt, hoàn tác.

Hai migration `backend/di_chuyen_du_lieu/d8_up.sql` và `d8_down.sql` tạo và tháo schema `d8`. DOWN xóa dữ liệu D8, chỉ dùng để tháo môi trường thử. Schema có 14 bảng.

| Nhóm | Bảng |
|---|---|
| Văn bản, PDF và trích xuất | `tai_lieu`, `phien_ban`, `tep`, `trang`, `doan`, `tac_vu_xu_ly` |
| Phân loại và bản đích D6/D8 | `phan_loai`, `quan_he_tai_lieu`, `pham_vi_ap_dung` |
| Phát hành, tác động và lịch sử | `dot_phat_hanh`, `tac_dong_qa`, `nguon_qa`, `trich_dan_tin_nhan`, `lich_su_thao_tac` |

## Bốn tình huống

| Loại | Hiệu lực |
|---|---|
| `THEM_MOI` | Số hiệu mới, không liên kết bản cũ. |
| `THAY_THE_TOAN_BO` | Số hiệu mới thay bản đích từ ngày áp dụng. |
| `SUA_DOI_MOT_PHAN` | Chỉ thay điều khoản trong phạm vi khóa, hệ và đối tượng áp dụng. Bản cũ vẫn dùng ngoài phạm vi đó. |
| `DINH_CHINH_PDF` | Giữ số hiệu, tăng phiên bản và bảo toàn lịch sử PDF. |

**Preview.** Cán bộ kiểm tra PDF, phân loại, lưu nháp rồi xem tác động đến QA, đề xuất D7, trích dẫn và trang cần rà soát. Khi duyệt, máy chủ kiểm tra người duyệt, phiên bản, SHA-256, phạm vi và tính lại `preview_hash`. Nếu dữ liệu đã đổi, người duyệt phải xem lại. Chỉ mục D8 được kiểm tra trước khi commit và chuyển sang sử dụng sau commit.

**Rollback.** Quản trị viên nhập lý do để tạo đợt hoàn tác. Hệ thống chặn hoàn tác nếu còn đợt phụ thuộc và kiểm tra PDF nền D6 khi có mã băm. Bản bị thu hồi vẫn tra được trong lịch sử. Hiệu lực được tính theo ngày tại Việt Nam và các đợt chưa hoàn tác.

## Tìm và gợi ý bản cũ

`POST /kiem-tra-pdf` dùng quyền tải tài liệu D8, đọc tệp tạm rồi xóa khi kiểm tra xong. Trường `goi_y` chứa tối đa 5 phiên bản đang hiệu lực của D6 và D8. Không gọi API ngoài hay LLM.

1. Regex chuẩn hóa dấu, dấu gạch và khoảng trắng trên mọi trang. Ưu tiên số hiệu trùng ở đầu PDF, tiếp theo là số hiệu kèm hành động, rồi dẫn chiếu đơn thuần. Lý do kèm số trang. Dẫn chiếu trong phần căn cứ chưa đủ để kết luận thay thế.
2. BM25Plus tạo chỉ mục riêng trong từng yêu cầu từ tiêu đề và đoạn đầu các bản đang hiệu lực. Truy vấn lấy phần mở đầu PDF mới, gồm tiêu đề nếu trích xuất được. Cần ít nhất hai từ khóa chung. Điểm tương đối chỉ dùng xếp hạng. Không nạp lại BM25 hay cập nhật IDF D6.
3. Tham số tùy chọn `rerank` của `goi_y.suggest` đang để trống. Sau này có thể xếp lại các ứng viên nội dung đã lọc. Tầng này không thêm bản hết hạn hoặc thay thứ tự ưu tiên của kết quả Regex.

Wizard gọi `GET /?chi_dang_hieu_luc=true` với `q`, `chu_de` và `doi_tuong`. Chọn gợi ý hoặc **Cập nhật / Thay thế** để kế thừa đơn vị ban hành, đối tượng, chủ đề và quyền truy cập. Cán bộ xác nhận tình huống trước khi lưu. Không mở rộng quyền của tài liệu nội bộ.

## Kiểm thử ngày 18/12/2026

| Hạng mục | Kết quả |
|---|---|
| `python -B -X utf8 kiem_thu/chay_d8_doc_lap.py` từ backend | 37/37, gồm Regex, Top 5, BM25, trạng thái, phân quyền, kiểm tra bất biến D6 và duyệt đồng thời |
| `python -B -X utf8 kiem_thu/chay_d7_doc_lap.py` | 35/35 |
| Pytest D6-4C | 105/105 trên bản sao tạm của cụm Staging đã ngừng, không khởi động cụm gốc |
| SHA-256 và kích thước theo báo cáo D6-4B | 13/13 khớp, PDF 1545 triển khai cũng khớp |
| Ruff và `npm run build` | 0 lỗi. Vite cảnh báo gói chính vượt 500 kB |
| Edge 159, 1440 × 900 và 390 × 900 | `GoiY.pdf` gợi ý thay thế `MAU-12/D8` đầu tiên. Tìm số hiệu, chọn nhanh và bốn trường kế thừa đạt. Không có lỗi console |

Hồi quy D6 dùng `UTT_TEST_RELEASE_STAGE=P2C_D6_4_1545`, `UTT_TEST_READ_ONLY=1`, `PGOPTIONS=-c default_transaction_read_only=on`, tắt bốn cờ D7/D8, `-p no:cacheprovider` và `--basetemp` ngoài repo. Bản sao chỉ lắng nghe trên loopback cổng 5435 đang trống theo điều kiện của fixture chỉ đọc. Đã dừng và xóa bản sao sau kiểm thử. Không chạy migration trên Staging.
