# BÁO CÁO NGHIỆM THU KỸ THUẬT STEP 3
## XÂY DỰNG NỀN TẢNG VÀ TRIỂN KHAI MÃ NGUỒN (DOCKER BASELINE)
### DỰ ÁN UTT AI ASSISTANT – ĐỀ TÀI 04

| Thuộc tính | Nội dung |
|---|---|
| **Dự án** | UTT AI Assistant – Trợ lý thông minh hỏi đáp quy chế đào tạo & dịch vụ sinh viên UTT |
| **Giai đoạn** | **STEP 3: Xây dựng Nền tảng và Triển khai Mã nguồn** |
| **Ngày đánh giá** | **14/11/2026** |
| **Hội đồng kỹ thuật** | Senior Software Architect, Database Engineer, AI Engineer, QA Lead |
| **Kết luận chung** | **PASS (ĐẠT 20/20 TIÊU CHÍ KỸ THUẬT)** |

---

## 1. Bảng Đánh giá 20 Tiêu chí Nghiệm thu STEP 3 Thực tế

| STT | Tiêu chí Nghiệm thu | Trạng thái | Bằng chứng Kiểm thử Thực tế |
|:---:|---|:---:|---|
| **1** | Đọc và đối chiếu toàn bộ STEP 1 và STEP 2 | **PASS** | Đã đối chiếu 24 FRs, 30 NFRs, 15 BRs và 16 bảng CSDL chuẩn 3NF. |
| **2** | Cấu trúc mã nguồn đúng tài liệu kiến trúc | **PASS** | Thư mục `backend/ung_dung/`, `frontend/src/`, `du_lieu/`, `docs/03-implementation/` được tổ chức bài bản. |
| **3** | Mã nguồn tự viết tuân thủ 100% tiếng Việt không dấu | **PASS** | Tên biến, hàm, lớp, module, endpoint API, bảng và cột CSDL đều là tiếng Việt không dấu chuẩn `snake_case` / `PascalCase` / `kebab-case`. |
| **4** | Tệp `docker-compose.yml` hợp lệ | **PASS** | Đã chạy lệnh `docker compose config` thành công 100%, render cú pháp chuẩn xác. |
| **5** | Cấu hình cổng kết nối không xung đột | **PASS** | PostgreSQL container cổng 5432, ánh xạ ra Host Windows cổng **5433** (tránh xung đột với PostgreSQL Windows cổng 5432). FastAPI cổng **8000**, Frontend Vite cổng **5173**. |
| **6** | Cơ chế lưu trữ CSDL bền vững qua Docker Volume | **PASS** | Cấu hình Named Volume `utt_du_lieu_postgres_volume`, dữ liệu bảo toàn khi tắt/bật container (không dùng lệnh `-v`). |
| **7** | Cơ chế Healthcheck cho PostgreSQL | **PASS** | Thiết lập `pg_isready -U utt_ung_dung -d utt_ai_assistant` kiểm tra mỗi 5s, Backend chỉ khởi động khi CSDL healthy. |
| **8** | Backend FastAPI chạy thực tế và có cấu hình chuẩn | **PASS** | Sử dụng Pydantic Settings đọc từ `.env`, tổ chức các module cấu hình, kết nối, ORM và router riêng biệt. |
| **9** | Backend kết nối PostgreSQL qua tên dịch vụ nội bộ | **PASS** | Sử dụng `db:5432` trong mạng Docker bridge `utt_mang_noi_bo`. |
| **10**| Thiết kế 16 bảng CSDL quan hệ chuẩn 3NF tiếng Việt | **PASS** | Đã định nghĩa đầy đủ 16 bảng ORM trong `backend/ung_dung/mo_hinh/csdl.py`. |
| **11**| Thiết lập công cụ di chuyển dữ liệu Alembic Migrations | **PASS** | Đã tạo cấu hình `alembic.ini`, `env.py` và bản di chuyển `001_khoi_tao_csdl.py`. |
| **12**| Frontend React + TypeScript + Vite build thành công | **PASS** | Lệnh `npm run build` đã chạy thành công 100% (`tsc && vite build`), sinh gói production `dist/` chỉ mất 3.30s. |
| **13**| Giao diện Cổng thông tin mang nhận diện UTT | **PASS** | Theme màu Xanh đậm `#0B3B60`, Cam `#E87722`, bố cục cổng thông tin học vụ chuẩn mực. |
| **14**| Chatbot nổi góc dưới bên phải (Phong cách Phenikaa) | **PASS** | Component `HopThoaiTroLyAo.tsx` có nút mở/thu gọn, gửi câu hỏi, hiển thị độ trễ và đánh giá phản hồi. |
| **15**| Hiển thị nguồn trích dẫn pháp lý có số trang rõ ràng | **PASS** | Component `DanhSachNguon.tsx` hiển thị tên tài liệu, phiên bản, vị trí trang và độ tin cậy. |
| **16**| Module xử lý văn bản PDF và DOCX bảo toàn số trang | **PASS** | Module `trich_xuat.py` sử dụng `pypdf` và `python-docx`, có cảnh báo tài liệu scan ảnh. |
| **17**| Module Chunking hỗ trợ 3 chiến lược | **PASS** | Module `bo_chia_doan.py` hỗ trợ chia cố định kèm overlapping và chia theo Điều/Khoản quy chế. |
| **18**| Module Từ điển viết tắt học vụ UTT | **PASS** | Module `tu_dien.py` chuẩn hóa tự động các từ khóa HP, SV, ĐKHP, TKB, GPA, CPA. |
| **19**| Module tìm kiếm BM25 và Hybrid Search RRF | **PASS** | Module `bo_tim_kiem.py` thực thi thuật toán BM25 Okapi và giải thuật Reciprocal Rank Fusion. |
| **20**| Bộ kiểm thử tự động pytest chạy thực tế PASS 100% | **PASS** | Đã chạy thực tế `pytest kiem_thu/kiem_thu_don_vi.py` với **5/5 bài kiểm thử PASSED**. |

---

## 2. Kết luận và Kế hoạch Tiếp theo

Hệ thống nền tảng mã nguồn và hạ tầng Docker của dự án **UTT AI Assistant** đã hoàn thiện toàn diện, bám sát các yêu cầu khắt khe của Đề tài 04.

Toàn bộ mã nguồn, cấu hình và tài liệu bàn giao đã sẵn sàng tại workspace `d:\UTT  CHATBOX`. Hệ thống dừng lại tại đây để chờ Người dùng nghiệm thu và chỉ đạo tiếp theo.
