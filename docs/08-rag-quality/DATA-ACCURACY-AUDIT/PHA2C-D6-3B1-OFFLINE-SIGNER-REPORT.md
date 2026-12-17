# PHA 2C-D6-3B.1 — Kiểm thử công cụ ký RSA ngoại tuyến

Ngày 17/12/2026. Công cụ đạt kiểm thử ký, xác minh và đăng ký thử. Chờ Chủ dự án duyệt hash trước D6-3C. Chưa kiểm đếm trực tiếp PDF vật lý trên Staging do giới hạn truy cập ở Mục 2.

## Tệp đề nghị khóa

| Tệp | Byte | SHA-256 |
|---|---:|---|
| `backend/cong_cu/ky_manifest_p2c_d6_3.py` | 6342 | `9bcd52f046012b1133cc83838b5899b579d5c2d77efa398cda17061b392c7c05` |

Đối chiếu trước và sau thử nghiệm đạt 15/15. Hậu kiểm trực tiếp theo danh sách trong lệnh bàn giao khớp cả kích thước và SHA-256 của 2 PDF cách ly, 5 tệp runtime, 4 tệp kiểm thử, Runner và 3 tệp SQL. Không sửa các tệp này.

## Giao diện và phạm vi chữ ký

Chạy `python backend/cong_cu/ky_manifest_p2c_d6_3.py sign --help` để xem tham số. Cả `--help` và `sign --help` đều thành công. Công cụ chỉ lấy mật khẩu qua getpass, từ chối chế độ nhập hiện rõ, dùng PEM mã hóa RSA-2048, SHA-256 và PKCS#1 v1.5. Không có tham số hay biến môi trường nhận mật khẩu. Không kết nối CSDL.

Công cụ kiểm tra SHA-256 SQL theo từng thao tác, giới hạn TTL 1–1800 giây, mặc định 1800. Chỉ nhận hai cặp cổng/sysid đã duyệt và DB utt_ai_assistant_staging. Cổng 5435 yêu cầu đúng mã khóa Chủ dự án và SHA-256 SPKI đã ghim. Cổng 5438 loại trừ khóa thật. Manifest ghi target_host 127.0.0.1. Khi thực thi sau này cần truyền rõ `--host 127.0.0.1` vì Runner hiện không đối chiếu trường host trong manifest.

Dùng hàm chuẩn hóa JSON và tạo SQL của dự án. Trường pubkey_sha256 theo Runner D6-3. Ánh xạ QA3_SCOPE vào qa8_sha256, OLD_1892_LINKS3 vào old_1892_links3_sha256, PAIRS8 vào pairs21_sha256 khi APPLY, DEL_LINKS8 vào del_links_sha256 khi UNDO với del_count bằng 8. UNDO bắt buộc target_run_id dạng UUID. Trường old_1892_links3_sha256 nằm trong nội dung ký, không có cột riêng trong SQL đăng ký.

## Kết quả thử nghiệm cách ly

Khóa RSA-2048 mã hóa dùng một lần. Chỉ mô phỏng getpass trong tiến trình thử nghiệm. Dùng bản sao Runner giống nguyên byte tại test_signer_5438/backend/cong_cu để CLI tự tìm hai PDF sao từ source_copies vào thư mục mô phỏng. Dùng plan_code PHA2C_D6_3_6868_6500 và script_version 1.0 theo thử nghiệm D6-3B. Đầu ra gồm manifest.json, manifest.sig và dba_register_p2c_d6_3.sql.

| Phép thử | Kết quả |
|---|---|
| OpenSSL dgst -sha256 -verify cho APPLY và UNDO | Verified OK, exit 0 |
| Runner verify-and-exec --dry-verify-only cho cả hai | verified=true, executed=false, exit 0. Hash manifest và chữ ký trùng kết quả signer |
| Thay một byte key_id trong từng manifest, JSON vẫn hợp lệ | OpenSSL exit 1 và Runner exit 1, ABORT_D6_3_INVALID_SIGNATURE |
| Thay một byte trên bản sao SQL APPLY | Runner exit 1, ABORT_RUNNER_SQL_TAMPER_DETECTED. OpenSSL xác minh trực tiếp manifest |
| UNDO thiếu target-run-id, ghi đè khi chưa cho phép | Từ chối trước khi hỏi mật khẩu |
| UNDO với --overwrite và UUID hợp lệ | Ký và xác minh thành công |

OpenSSL đi kèm Git gặp lỗi tạo signal pipe trên Windows. Đã chạy lại trọn bộ bằng `C:\xampp\apache\bin\openssl.exe`. Thư mục test_signer_5438 đã được xóa sau mỗi lần chạy, gồm cả khóa tạm.

### Đăng ký thử APPLY trên 127.0.0.1 cổng 5438

- Sysid 7719108662472740996, DB utt_ai_assistant_staging. Kiểm tra hai ràng buộc approved_releases_operation_code_check và approved_releases_check1 đã được xác thực và chứa mã APPLY D6-3.
- approval_id thử nghiệm `45464719-dbc0-47c2-99ca-1a0c72589a68`, thời điểm phát hành 1797502730, hết hạn 1797504530 (epoch).
- SHA-256 manifest `371bf516d7612ae8225a3676d4f5d23c9e8bd37a873601050f67800bc382af9a`.
- SHA-256 chữ ký `a8616d0c211bf584d2d67e49223c8420964634fa0816f977b1dabfab48ff52fa`.
- Dùng utt_dba_breakglass mở BEGIN, thêm khóa công khai thử, chạy nguyên phần thân SQL đăng ký gồm SET LOCAL ROLE utt_audit_owner và INSERT, bỏ cặp BEGIN/COMMIT của tệp trong bộ nhớ. SET CONSTRAINTS ALL IMMEDIATE thành công. Trước ROLLBACK thấy 1 khóa và 1 bản đăng ký khớp hash. Sau ROLLBACK truy vấn lại được 0 và 0. Không chạy SQL APPLY hay UNDO.

## Hậu kiểm Staging

Truy vấn 127.0.0.1 cổng 5435 bằng utt_app_runtime với SET TRANSACTION READ ONLY, transaction_read_only=on, sau đó ROLLBACK. Sysid 7714358299993459420.

| Chỉ số | Kết quả |
|---|---|
| QA tổng / còn hiệu lực / chờ rà soát | 150 / 125 / 25 |
| tai_lieu / tep_tai_lieu / hoi_dap_nguon / liên kết 512 | 32 / 4 / 208 / 0 |
| STT 52 và 91 | (CHO_RA_SOAT, 2) và (CHO_RA_SOAT, 0) |
| Phiên / tin nhắn / trích dẫn | 10988 / 22484 / 6111, khớp baseline |
| Đường dẫn PDF trong tep_tai_lieu | 1710, 4030, 2754, 238 |
| PostgreSQL 5435 | PID 67432 |
| Backend 8001 | PID 18184, HTTP 200 cho / và /openapi.json |
| Frontend 5174 | PID 44312, HTTP 200 cho / |

PID trước và sau giữ nguyên. Mục 2 cấm truy cập thư mục du_lieu thật nên chưa xác nhận độc lập số PDF trên đĩa ở Mục 5. Bốn đường dẫn trong CSDL không loại trừ tệp thừa hoặc thiếu trên đĩa. Không truy cập Vault thật, 5432 hoặc 5433. Không khởi động lại dịch vụ và chưa tiếp tục D6-3C.
