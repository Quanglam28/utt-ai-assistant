# 12. PHÂN CÔNG KỸ THUẬT VÀ TRÁCH NHIỆM NHÓM 4 THÀNH VIÊN
## DỰ ÁN UTT AI ASSISTANT (ĐỀ TÀI 04)

| Thuộc tính | Nội dung |
|---|---|
| **Dự án** | UTT AI Assistant – Trợ lý thông minh hỏi đáp quy chế đào tạo & dịch vụ sinh viên UTT |
| **Giai đoạn** | **STEP 3: Xây dựng Nền tảng và Triển khai Mã nguồn** |
| **Quy mô nhóm** | 4 Thành viên chuyên trách |

---

## 1. Phân công Vai trò Chi tiết

### Thành viên 1: Business Analyst & Quản lý Dữ liệu Học vụ (Data Specialist)
- **Nhiệm vụ chính:**
  - Thu thập, số hóa và làm sạch 20–50 văn bản quy chế, thông báo học vụ chính thức của UTT.
  - Xây dựng và quản lý Từ điển viết tắt thuật ngữ UTT (`tu_dien_thuat_ngu`).
  - Xây dựng bộ 100–150 câu hỏi benchmark kèm đáp án chuẩn và số trang căn cứ kiểm chứng (`cau_hoi_kiem_thu`).
  - Phân loại và quản lý trạng thái hiệu lực pháp lý của văn bản (`DA_XAC_MINH_HIEU_LUC`, `HET_HIEU_LUC`, `CO_MAU_THUAN`).

### Thành viên 2: Software Architect & Backend/Database Engineer
- **Nhiệm vụ chính:**
  - Quản lý kiến trúc CSDL PostgreSQL 16 trong Docker (16 bảng chuẩn 3NF tiếng Việt).
  - Viết và quản lý các bản di chuyển dữ liệu Alembic Migrations (`di_chuyen_du_lieu/`).
  - Phát triển Backend FastAPI (`ung_dung/api/v1/dieu_tuyen.py`, `ung_dung/chinh.py`).
  - Đóng gói môi trường Docker Compose và kiểm soát an toàn bảo mật, biến môi trường `.env`.

### Thành viên 3: AI & RAG Engineer
- **Nhiệm vụ chính:**
  - Phát triển bộ băm đoạn văn bản (`ung_dung/chia_doan/bo_chia_doan.py`) với 3 chiến lược: Cố định 300/500 từ, Theo Điều/Khoản quy chế, và Phân cấp.
  - Xây dựng mô hình tìm kiếm kết hợp Hybrid Search (BM25 Okapi + Multilingual E5 Small trên FAISS) thông qua giải thuật RRF $k=60$ (`ung_dung/tim_kiem/bo_tim_kiem.py`).
  - Triển khai bộ sinh câu trả lời RAG có đối chiếu trích dẫn số trang và cơ chế từ chối an toàn khi thiếu căn cứ (`ung_dung/tao_cau_tra_loi/bo_sinh.py`).
  - Chạy thực nghiệm đo lường các chỉ số Recall@5, MRR và độ trễ trên bộ benchmark.

### Thành viên 4: Frontend & QA Engineer
- **Nhiệm vụ chính:**
  - Phát triển giao diện người dùng React 18 + TypeScript + Tailwind CSS theo nhận diện UTT (Xanh đậm `#0B3B60`, Cam `#E87722`).
  - Xây dựng Floating Chatbot Widget nổi ở góc phải màn hình (`thanh_phan/tro_ly_ao/HopThoaiTroLyAo.tsx`).
  - Phát triển khối hiển thị nguồn trích dẫn pháp lý (`thanh_phan/tro_ly_ao/DanhSachNguon.tsx`) minh bạch số trang và độ tin cậy.
  - Viết và thực thi bộ kiểm thử tự động pytest và kiểm thử tích hợp E2E.
