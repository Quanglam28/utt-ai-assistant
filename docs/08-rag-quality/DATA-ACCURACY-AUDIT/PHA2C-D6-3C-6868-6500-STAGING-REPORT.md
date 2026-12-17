# PHA 2C-D6-3C — Triển khai QĐ 6868 và 6500 trên Staging

Ngày 17/12/2026 · PostgreSQL 127.0.0.1 cổng 5435 · utt_ai_assistant_staging · system_identifier 7714358299993459420

## Phê duyệt và thực thi

| Thuộc tính | Giá trị |
|---|---|
| Operation | PHASE2C_D6_3_6868_6500_APPLY |
| Plan / phiên bản | PHA2C_D6_3_6868_6500 / 1.0 |
| approval_id | `a196d1a4-ff17-49ce-bff5-fc485fb0a51e` |
| run_id từ consumed_approvals.target_run_id | `e2d27460-0bd7-43db-a50a-3c8f70c60cf1` |
| Khóa / TTL | UTT-OWNER-RSA2048-2026 / 1800 giây |
| SHA-256 SPKI | `1e363f2a17e39fd8d2c637c77db6215cb3d4af83d77daadc1d6abc5a25f6184d` |
| SHA-256 manifest | `4bed6bba00ccfd655105580d62acea2d75b95a83a3c0de22894faea0f2ed8c34` |
| SHA-256 signature | `337b5146462d4ddf14b214b8a77cf768ff28e8a08142eeee9e706988bd3b9b66` |
| SHA-256 SQL APPLY | `d392f9b573974d4f0f2d49f3daa43cf6b426daa5de51a9c2ceccddb1857eeaf2` |

OpenSSL của XAMPP trả exit 1 khi dùng đường dẫn tuyệt đối. Chạy từ thư mục Vault với đường dẫn tương đối đến cùng khóa công khai, chữ ký và manifest trả Verified OK, exit 0. Runner dry-verify-only xác nhận verified=true, executed=false, exit 0. Đối chiếu SQL đăng ký khớp từng byte với bản sinh từ manifest đã xác minh và hai hash. Khóa đăng ký đang bật và khớp SPKI.

- REG_EXIT = 0. utt_dba_breakglass chạy psql -X với ON_ERROR_STOP=1, INSERT 0 1 và COMMIT.
- EXEC_EXIT = 0. utt_migrator chạy Trusted Runner đúng một lần ở chế độ thực thi, verified=true, executed=true, BEGIN / DO / COMMIT. Không thực thi UNDO hoặc khôi phục Staging.

## Backup và DBA Gate

Thư mục [staging_p2c_pre_d6_3_20261217_172449](../../../backups/staging_p2c_pre_d6_3_20261217_172449/SHA256SUMS.txt). Đã tính lại và khớp cả ba SHA-256 sau APPLY.

| Tệp | SHA-256 |
|---|---|
| utt_ai_assistant_staging_pre_d6_3.dump | `d4aa1db21aa0c5e6a95cf6a16686b56410e6337f5d74fcf58f6fb0fba0d14581` |
| globals_no_passwords.sql | `3c7cbd8008d708270a0e956558dc7dcf5d3161b70dd43b59ac42e76a1f137d98` |
| metadata_pre_d6_3.json | `c6dbb17847a2d5bcad8765a59d24f98c8f304cd14a012065e1072e326559b68e` |

pg_dump -Fc, pg_dumpall --globals-only --no-role-passwords và pg_restore --exit-on-error đều exit 0. Bản khôi phục utt_pre_d6_3_20261217_172449 trên 5438, sysid 7719108662472740996, khớp baseline. Gate trên 5435 COMMIT exit 0, 6 hàm SECURITY DEFINER, 12 trigger liên quan đang hoạt động, dữ liệu 44 bảng bất biến qua bước Gate. Đã sao chép hai PDF từ khu cách ly và kiểm định bằng Runner. Hậu kiểm khớp kích thước và SHA-256 của 16/16 tệp đã khóa.

## Dịch vụ và dữ liệu

Đã dừng PID 18184 bằng terminate trên Windows và khởi động lại Uvicorn cùng cấu hình, PID **88752**. Log khởi động ghi nhận **174 đoạn BM25**. Phiên kiểm thử độc lập cũng đồng bộ 174 đoạn. Giữ utt_app_runtime, MOI_TRUONG=staging, BAT_BUOC_MUC_TIEU_STAGING=True, CHE_DO_XAC_MINH_TEP_GOC=DB_ONLY, BAT_BUOC_TEP_GOC_TU_DB=True, BAT_LLM=False, FAISS_ACTIVE=False, DONG_BANG_KHO_TRI_THUC=True, CHE_DO_CHIA_DOAN_BO_NHO=DIEU_KHOAN_LIEN_TRANG và BAT_SUBCHUNK_DIEU=False. HTTP 200 tại 8001/ và 8001/openapi.json. Frontend 5174/ HTTP 200, giữ PID 44312. PostgreSQL giữ PID 67432.

| Chỉ số READ ONLY | Trước | Sau |
|---|---|---|
| QA tổng / còn hiệu lực / chờ rà soát | 150 / 125 / 25 | 150 / 124 / 26 |
| Tài liệu / tệp / liên kết | 32 / 4 / 208 | 34 / 6 / 213 |
| STT 52 / STT 91 | CHO_RA_SOAT, 2 / CHO_RA_SOAT, 0 | CHO_RA_SOAT, 2 / CHO_RA_SOAT, 0 |
| Phiên / tin nhắn / trích dẫn | 10988 / 22484 / 6111 | 10988 / 22484 / 6111 |

Không còn liên kết 1892 hoặc 512. Nhóm B2 (6e15d902, 7c2ae4cc, a4b694c8) và a0792008 đều CHO_RA_SOAT với 0 liên kết. DB_PHYSICAL xác minh 6/34 tài liệu gồm 1710, 4030, 2754, 238, 6868, 6500. 28 tài liệu còn lại bị chặn.

## Hồi quy

Chạy với UTT_TEST_RELEASE_STAGE=P2C_D6_3_6868_6500 và Savepoint Rollback. Các câu hỏi thử đi qua hàm xử lý của ứng dụng trong phiên rollback. HTTP chỉ kiểm tra khả dụng.

- 91c5966c và ae8f45ae trả DA_TRA_LOI, mỗi câu có 4 trích dẫn lần lượt từ 6500 và 6868. Không thấy 1892, 2 bài thi Word hoặc 700/1000 trong câu trả lời.
- a0792008, quy đổi IELTS tuyển sinh 2025 và lưu học sinh nước ngoài đều trả THIEU_CAN_CU, không có trích dẫn.
- Scope 25/25, SC-24 trả DA_TRA_LOI theo kỳ vọng sau APPLY. Dùng bộ câu hỏi D6-3B và cập nhật kỳ vọng SC-24 trong bộ nhớ. Đã bổ sung thư mục gốc vào PYTHONPATH sau lỗi import bộ benchmark.
- Benchmark đạt mốc yêu cầu 17/20 câu có đáp án và 5/5 câu cần từ chối. Ba câu còn trả THIEU_CAN_CU hỏi hạn nộp học phí học kỳ I 2024–2025, lịch đăng ký kỳ phụ hè K73 và thủ tục cấp lại mật khẩu học vụ tại TTCNTT. Scope và benchmark exit 0.
- Pytest lần đầu exit 1 với 95 bài đạt và 5 lỗi thiết lập fixture trong sandbox. Chạy lại toàn bộ với thư mục tạm riêng và tắt cacheprovider, không sửa bài kiểm thử. Kết quả **100 passed, 6 warnings in 79.75s**, exit 0. Sáu cảnh báo liên quan cấu hình Pydantic cũ. Đã xác nhận không phát sinh dòng hội thoại sau rollback.
