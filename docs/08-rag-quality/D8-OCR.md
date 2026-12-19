# D8-OCR — Nhận dạng và hiệu đính PDF scan

## Kích hoạt và dữ liệu

`BAT_OCR_PDF_SCAN = False` theo mặc định. Backend chỉ đăng ký các route OCR khi bật cả cờ này và `BAT_QUAN_LY_VONG_DOI_TAI_LIEU`. Khi tắt OCR, Kho Tài liệu ẩn các điều khiển OCR và giữ cảnh báo scan của D8. Khi `DONG_BANG_KHO_TRI_THUC=True`, cán bộ vẫn xem được tài liệu, các thao tác ghi bị khóa.

Trên cụm DEV/test riêng đã có D8, áp dụng `backend/di_chuyen_du_lieu/d8_ocr_up.sql` trước khi bật OCR. Bảng `d8.tac_vu_ocr` lưu tiến độ, thời hạn và lỗi theo phiên bản. Các cột mới của `d8.trang` gồm

- `nguon_trich_xuat`, `trang_thai_ocr`, `diem_tin_cay_ocr`, `loi_ocr`.
- `van_ban_ocr_tho` bất biến sau khi nhận dạng, `van_ban_hieu_dinh` lưu riêng.
- `canh_bao_thuc_the`, `lech_so_hieu`, `nguoi_soat_ocr_id`, `thoi_gian_soat_ocr`.

`d8_ocr_down.sql` xóa dữ liệu và cấu trúc OCR. Tắt OCR trước khi tháo. Migration từ chối nếu còn tác vụ chạy hoặc có bản nháp chưa có đoạn, không tương thích ràng buộc D8 cũ.

## Nhận dạng và kiểm duyệt

`TesseractOcrAdapter` triển khai `OcrEngine` bằng Tesseract cục bộ với gói `vie`. PyMuPDF và Pillow dựng ảnh 270 DPI, tối đa 12 MP/trang. Mỗi tác vụ xử lý tối đa 20 trang, giới hạn 45 giây/trang và 300 giây/tác vụ. Tài liệu nội bộ bị chặn khi dùng adapter dịch vụ ngoài. Với PDF hỗn hợp, chỉ trang có `canh_bao_scan` mới được đưa vào hàng đợi. Các trang chữ còn lại giữ nguyên.

Các đường dẫn dưới đây nối sau `/api/v1/d8/tai-lieu`. `{id}` là mã phiên bản.

| Phương thức | Đường dẫn | Tác dụng |
|---|---|---|
| GET | `/ocr/trang-thai` | Kiểm tra Tesseract, gói tiếng Việt và giới hạn |
| POST | `/{id}/ocr/chay` | Chạy nền các trang chờ hoặc thử lại trang lỗi, trả HTTP 202 |
| GET | `/{id}/ocr/tien-do` | Xem tác vụ và kết quả từng trang |
| GET | `/{id}/ocr/trang/{so_trang}/anh` | Đọc ảnh PNG gốc có xác thực |
| PATCH | `/{id}/ocr/trang/{so_trang}` | Lưu hiệu đính hoặc xác nhận đã soát |

`SoiOcrTaiLieuD8.tsx` mở hộp thoại hai cột ảnh gốc và văn bản, xếp dọc trên điện thoại. Ảnh được tải bằng `fetch` với `Authorization: Bearer`. URL Blob được thu hồi khi đổi trang, đóng hộp thoại hoặc rời màn hình. Giao diện thu gọn năm nhóm thực thể gồm số hiệu, số tiền, ngày tháng, điểm/tín chỉ và mã khóa. Cảnh báo dòng dưới 70/100 và số hiệu đầu tiên trên trang 1 lệch khai báo luôn hiện khi có.

Chỉ người tạo được chạy và hiệu đính bản nháp hoặc bản yêu cầu sửa. Lưu hiệu đính đưa trang về `CAN_SOAT`. Xác nhận chuyển sang `DA_SOAT`. Mỗi lần lưu chia lại đoạn, tăng phiên bản và làm thay đổi `preview_hash`. Cần tải lại Preview trước khi gửi. Backend trả HTTP 409 khi phát hành nếu Preview đã cũ hoặc còn trang scan chưa xác nhận.

## Hồi quy chốt ngày 19/12/2026

Các bộ chạy tuần tự. Ba lệnh đầu chạy từ `backend/` trên PostgreSQL 16 tạm riêng.

| Kiểm tra | Kết quả |
|---|---|
| `python -B -X utf8 kiem_thu/chay_d8_doc_lap.py --ocr` | 12/12, gồm Tesseract `vie` thật |
| `python -B -X utf8 kiem_thu/chay_d8_doc_lap.py` | 38/38 |
| `python -B -X utf8 kiem_thu/chay_d7_doc_lap.py` | 35/35 |
| Pytest D6-4C chỉ đọc | 105/105 |
| **Tổng** | **190/190**, không bỏ qua |
| Ruff trên 13 tệp Python | 0 lỗi |
| `npm run build` trong `frontend/` | 0 lỗi, Vite cảnh báo gói chính 504,95 kB |
| SHA-256 và kích thước theo [báo cáo D6-4B](DATA-ACCURACY-AUDIT/PHA2C-D6-4B-1545-GUARD-AND-ISOLATED-5438-REPORT.md) | 13/13 khớp |
| `git diff --check` | 0 lỗi |

D6-4C chạy trên bản sao tạm tại `127.0.0.1:5435`, với `UTT_TEST_RELEASE_STAGE=P2C_D6_4_1545`, `UTT_TEST_READ_ONLY=1`, `PGOPTIONS=-c default_transaction_read_only=on` và cả năm cờ D7/D8/OCR tắt. Pytest dùng `-p no:cacheprovider` và `--basetemp` ngoài repo. Đã dừng và xóa bản sao. Cụm Staging gốc không khởi động.
