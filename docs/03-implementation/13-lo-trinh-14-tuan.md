# 13. KẾ HOẠCH VÀ LỘ TRÌNH TRIỂN KHAI 14 TUẦN
## DỰ ÁN UTT AI ASSISTANT (ĐỀ TÀI 04)

| Tuần | Nội dung Công việc | Kết quả Đầu ra | Phụ trách chính |
|---|---|---|---|
| **W01** | Kiểm tra yêu cầu SRS, chốt kiến trúc hệ thống, chuẩn bị môi trường Docker & WSL 2 | Bộ tài liệu STEP 1 & STEP 2 hoàn thiện | TV1, TV2 |
| **W02** | Xây dựng Docker Compose, PostgreSQL 16 (cổng 5433), Backend FastAPI nền tảng, Frontend Vite React | Docker Compose chạy được, cấu trúc khung mã nguồn tiếng Việt | TV2, TV4 |
| **W03** | Khởi tạo CSDL 16 bảng chuẩn 3NF, cấu hình Alembic Migrations, viết API CRUD tài liệu cơ bản | Migration 001 thành công, API `/api/v1/tai-lieu` hoạt động | TV2 |
| **W04** | Xây dựng module đọc tệp PDF/DOCX, trích xuất text và lưu số trang vật lý, kiểm tra cảnh báo scan | Module `trich_xuat.py` hoàn thành, nạp thử 10 văn bản UTT | TV3, TV1 |
| **W05** | Xây dựng bộ chia đoạn Chunking (3 chiến lược), xây dựng từ điển từ viết tắt học vụ UTT (HP, SV, ĐKHP, TKB), tích hợp BM25 Okapi | Module `bo_chia_doan.py`, `tu_dien.py`, `bo_tim_kiem.py` | TV3, TV1 |
| **W06** | Tích hợp mô hình Vector Multilingual-E5-Small và lưu trữ FAISS vector index | Tạo thành công chỉ mục FAISS trên tập văn bản mẫu | TV3 |
| **W07** | Xây dựng RAG Pipeline: kết nối LLM API (Gemini / OpenAI), áp dụng Anti-injection system prompt | Pipeline RAG trả lời câu hỏi cơ bản | TV3, TV2 |
| **W08** | Hoàn thiện cơ chế trích dẫn nguồn văn bản (tên tệp, phiên bản, số trang) và thuật toán từ chối an toàn khi thiếu căn cứ | API `/api/v1/cau-hoi` trả về đầy đủ trích dẫn số trang | TV3, TV4 |
| **W09** | Xây dựng module phân biệt trạng thái hiệu lực pháp lý (`DA_XAC_MINH_HIEU_LUC`, `HET_HIEU_LUC`, `CO_MAU_THUAN`), quản lý phiên bản | Tính năng cảnh báo văn bản hết hiệu lực | TV1, TV2 |
| **W10** | Trọng tâm nâng cao 1: Tích hợp Hybrid Search (BM25 + FAISS qua RRF $k=60$) và Cross-Encoder Reranker | Đo lường cải thiện độ chính xác truy xuất | TV3 |
| **W11** | Hoàn thiện toàn diện giao diện React: Chatbot nổi góc phải, trang Cổng thông tin, giao diện trích dẫn nguồn, lưu lịch sử phiên | Giao diện hoàn chỉnh theo màu nhận diện UTT | TV4 |
| **W12** | Xây dựng bộ 100–150 câu hỏi benchmark kiểm thử (có đáp án & không có đáp án, câu hỏi từ viết tắt, câu hỏi tự nhiên) | Bảng dữ liệu `cau_hoi_kiem_thu` | TV1, TV3 |
| **W13** | Trọng tâm nâng cao 2: Chạy thực nghiệm so sánh 3 chiến lược Chunking đo lường Recall@5, MRR và độ trễ, tối ưu hóa hệ thống | Bảng số liệu thực nghiệm khoa học | TV3, TV2 |
| **W14** | Kiểm thử tích hợp toàn diện, nghiệm thu dự án, hoàn thiện báo cáo tốt nghiệp và slide bảo vệ | Báo cáo hoàn chỉnh, hệ thống demo sẵn sàng | Cả nhóm |
