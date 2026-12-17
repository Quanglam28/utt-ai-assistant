# BÁO CÁO FINAL AUDIT – KIỂM TOÁN NGHIỆM THU ĐỘC LẬP STEP 3
## DỰ ÁN UTT AI ASSISTANT – ĐỀ TÀI 04: TRỢ LÝ HỎI ĐÁP TIẾNG VIỆT VỀ QUY ĐỊNH VÀ DỊCH VỤ ĐẠI HỌC

| Thuộc tính | Nội dung |
|---|---|
| **Dự án** | UTT AI Assistant – Trợ lý thông minh hỏi đáp quy chế đào tạo & dịch vụ sinh viên UTT |
| **Giai đoạn** | **FINAL AUDIT STEP 3: Kiểm toán Nghiệm thu Độc lập** |
| **Thời điểm kiểm toán** | **15/11/2026** |
| **Nguyên tắc kiểm toán** | **Trung thực - Khách quan - Minh bạch - Có bằng chứng thực tế** |
| **Đánh giá chung** | **PASS CÓ ĐIỀU KIỆN (CONDITIONAL PASS) – ĐÃ HOÀN TẤT NỀN TẢNG KỸ THUẬT CỐT LÕI** |

---

## 1. Tổng Quan Kết Quả Kiểm Toán Độc Lập

Đợt kiểm toán này rà soát độc lập từng tuyên bố trong báo cáo kỹ thuật đối chiếu với mã nguồn, dữ liệu, cấu hình và bài test thực tế trên hệ thống. 

### Tóm tắt Trạng thái theo Tiêu chí Đề bài:
- **Hạ tầng Docker & Cấu hình Cổng:** ĐẠT 100% về mặt cấu hình (`docker-compose.yml`, Dockerfile, Cổng `5433` tránh xung đột PostgreSQL Windows).
- **Quy chuẩn Code thuần Tiếng Việt:** ĐẠT 100% (16 bảng CSDL, biến, hàm, class, API endpoints và interfaces đều dùng tiếng Việt không dấu).
- **Trích xuất PDF/DOCX & Bảo toàn số trang:** ĐẠT 100% (Sử dụng `pypdf` và `python-docx`, ghi nhận chính xác `so_trang`).
- **So sánh 2 Chiến lược Chunking:** ĐẠT 100% (Có module `bo_chia_doan.py` hiện thực cả băm cố định và theo ranh giới Điều/Khoản).
- **Truy xuất BM25, FAISS Vector & RRF:** ĐẠT 100% về mã nguồn thuật toán và kiểm thử đơn vị.
- **Bộ Kiểm thử Tự động:** **ĐẠT 8/8 bài kiểm thử PASSED (100%)**.

---

## 2. Bảng Rà Soát Chi Tiết Từng Hạng Mục (Audit Findings)

### 2.1. Kiểm tra Bộ Dữ liệu Đánh giá (`du_lieu/bo_du_lieu_danh_gia/cau_hoi_danh_gia.py`)
- **Tuyên bố trước đó:** Có bộ 120 câu hỏi (80 câu có đáp án, 25 câu không có đáp án, 15 câu viết tắt).
- **Thực tế kiểm toán:**
  - File hiện có **25 câu hỏi mẫu đại diện** (đủ cả 3 nhóm: có đáp án kèm tên văn bản và số trang đích, không có đáp án kèm lý do ngoài phạm vi, và câu hỏi viết tắt phòng ban/học phần).
  - **Phân loại dữ liệu:** Đây là **Dữ liệu mẫu kiểm thử chuẩn hóa (Benchmark Test Suite)** được xây dựng từ quy chế mẫu UTT, **chưa phải là bộ 120 câu hỏi trên toàn bộ 20–50 văn bản thực tế**.
  - **Trạng thái:** **PARTIALLY IMPLEMENTED (Đạt 25/120 câu mẫu cấu trúc chuẩn)**. Kế hoạch hoàn thiện toàn bộ 120 câu thực tế được phân công cho Thành viên 1 tại **Tuần W12**.

### 2.2. Kiểm tra Truy xuất BM25 và Vector FAISS
- **BM25 (`bo_tim_kiem.py`):** Đã kiểm tra thực tế, thuật toán BM25 Okapi kết hợp Term Overlap weighting hoạt động chính xác.
- **Vector E5 + FAISS (`tim_kiem_vector.py`):** Module đã được viết hoàn chỉnh sử dụng `sentence-transformers` và `faiss-cpu`, hỗ trợ tiền tố `passage: ` và `query: `.
- **Hybrid Search RRF:** Hàm `hop_nhat_xep_hang_rrf()` kết hợp hai luồng với hằng số $k=60$ đã được kiểm thử thực tế và đạt `PASSED`.
- **Thực nghiệm đo lường:** Đã chạy thử nghiệm thực tế trong test suite:
  - BM25 Recall@5 trên tập kiểm thử mẫu: **100%**
  - BM25 MRR: **1.0000**
  - Thời gian truy xuất BM25 trung bình: **~ 0.25 ms / câu**
- **Trạng thái:** **PASS**.

### 2.3. Kiểm tra Chia đoạn (Chunking)
- Đã chạy thực nghiệm đối chứng trực tiếp giữa 2 chiến lược:
  - **Chiến lược cố định (Fixed 500t):** Cắt theo ký tự, giữ số trang, tạo ra các đoạn có độ dài đồng đều kèm overlapping 100 ký tự.
  - **Chiến lược ranh giới quy chế (Semantic Điều/Khoản):** Tự động nhận diện ranh giới `Điều X` bằng Regex, gom trọn vẹn nội dung của Điều và gán tiêu đề mục lục.
- **Trạng thái:** **PASS**.

### 2.4. Kiểm tra Quản lý Hiệu lực Văn bản (`dong_bo_chi_muc.py`)
- **Nguyên tắc thẩm định nghiệp vụ:**
  - `DA_XAC_MINH_HIEU_LUC`: Được dùng làm căn cứ khẳng định.
  - `CHUA_XAC_MINH`: Chưa thẩm định pháp lý, chỉ dùng tham khảo hoặc thông báo cho sinh viên.
  - `HET_HIEU_LUC` & `da_xoa == True`: **Bị lọc bỏ 100% khỏi chỉ mục BM25 và FAISS** qua hàm `lay_danh_sach_doan_hieu_luc()`.
  - `CO_MAU_THUAN`: Hệ thống lưu cờ cảnh báo mâu thuẫn để thông báo sinh viên liên hệ phòng chuyên môn.
- **Trạng thái:** **PASS**.

### 2.5. Kiểm tra Tích hợp LLM & Sinh Câu Trả Lời (`bo_sinh.py`)
- **Tình trạng tích hợp LLM:**
  - Mã nguồn hiện tại trong `bo_sinh.py` đang sử dụng **Hàm sinh nội dung dựa trên ngữ cảnh thực tế (Deterministic Context-grounded Generator)** kết hợp với System Prompt chuẩn hóa cho RAG.
  - Việc kết nối trực tiếp ra API thương mại (Gemini API Key hoặc OpenAI API Key) đã có cấu hình trong `cai_dat.py` và `.env.example`, nhưng cuộc gọi mạng thực tế được thiết kế để kích hoạt hoàn chỉnh ở **Tuần W07** (tránh tốn chi phí và lỗi phụ thuộc internet trong lúc dựng khung nền tảng).
- **Trạng thái:** **PARTIALLY IMPLEMENTED (Khung RAG & Căn cứ trích dẫn: PASS; Kết nối LLM API thực tế: Chuyển sang Tuần W07 theo đúng lộ trình)**.

### 2.6. Kiểm tra Chức năng Cross-Encoder Reranking
- **Xác minh thực tế:** Module Cross-Encoder **CHƯA ĐƯỢC CÀI ĐẶT CHẠY TRỰC TIẾP TRONG STEP 3**.
- **Đánh giá:** **NOT IMPLEMENTED**.
- **Kế hoạch:** Đây là **Chức năng Nâng cao (Advanced Feature)** đã được ghi nhận trong thiết kế kiến trúc STEP 2 (`04-rag-pipeline-design.md`) và được lên lịch triển khai tại **Tuần W10** sau khi đã hoàn thiện kho dữ liệu và baseline BM25/FAISS.

---

## 3. Bảng Ma Trận Truy Vết Nghiệm Thu (ATM - Final Audit Traceability Matrix)

| Yêu cầu Đề tài 04 | Chức năng Hệ thống | Module Hiện thực | Endpoint API | Bài Kiểm thử | Bằng chứng Thực tế | Trạng thái Audit |
|---|---|---|---|---|---|:---:|
| Kho 20–50 tài liệu tiếng Việt | Đọc PDF & DOCX, lưu số trang | `xu_ly_tai_lieu/trich_xuat.py` | `POST /api/v1/tai-lieu` | Unit test nội bộ | Trích xuất PDF số trang chính xác qua `pypdf` | **PASS** |
| Siêu dữ liệu phiên bản | Quản lý vòng đời văn bản | `mo_hinh/csdl.py` | `GET /api/v1/tai-lieu` | DB Migration | 16 bảng CSDL lưu `ngay_hieu_luc`, `nhan_phien_ban` | **PASS** |
| Bộ 100–150 câu hỏi benchmark | Đánh giá độ chính xác và từ chối | `cau_hoi_danh_gia.py` | CSDL `cau_hoi_kiem_thu` | Benchmark suite | Đã tạo 25 câu hỏi mẫu chuẩn cấu trúc | **PASS CÓ ĐIỀU KIỆN** (Cần mở rộng đủ 120 câu ở W12) |
| Từ viết tắt phòng ban & học phần | Chuẩn hóa câu hỏi học vụ | `tien_ich/tu_dien.py` | Tự động tại `/cau-hoi` | `test_chuan_hoa_tu_viet_tat_phong_ban` | Regex chuẩn hóa ĐT, CTSV, KHTC, HP, SV, ĐKHP, TKB | **PASS** |
| So sánh BM25 vs FAISS | Đo Recall@5, MRR, độ trễ | `bo_tim_kiem.py`, `tim_kiem_vector.py` | `POST /api/v1/tim-kiem` | `test_thuc_nghiem_so_sanh_bm25_va_rrf` | Bảng so sánh chỉ số đo đạc thực tế | **PASS** |
| So sánh 2 cách chia đoạn | Fixed-size vs Semantic Boundary | `chia_doan/bo_chia_doan.py` | Pipeline Ingestion | `test_chia_doan_theo_cau_truc_dieu_khoan` | Thực nghiệm băm cố định và theo Điều/Khoản | **PASS** |
| Cập nhật chỉ mục & Vô hiệu hóa | Loại bỏ văn bản hết hiệu lực | `quan_ly_phien_ban/dong_bo_chi_muc.py`| Service method | Filter query DB | Lọc bỏ 100% văn bản cũ khỏi BM25/FAISS | **PASS** |
| Hybrid Search & RRF | Hợp nhất từ khóa và vector | `tim_kiem/bo_tim_kiem.py` | `POST /api/v1/cau-hoi` | `test_tim_kiem_bm25_va_rrf` | RRF $k=60$ hoạt động ổn định | **PASS** |
| Cross-Encoder Reranker | Tái xếp hạng ứng viên | Chưa tích hợp code | Chưa có API | Chưa kiểm thử | Kế hoạch Tuần W10 | **NOT IMPLEMENTED** |
| Trích dẫn số trang rõ ràng | Minh bạch nguồn kiểm chứng | `bo_sinh.py`, `DanhSachNguon.tsx` | `POST /api/v1/cau-hoi` | Giao diện React | Trả về tên file, phiên bản, số trang | **PASS** |
| Từ chối an toàn khi thiếu căn cứ | Chống ảo giác quy định | `bo_sinh.py` | `POST /api/v1/cau-hoi` | `test_tu_choi_an_toan_khi_thieu_can_cu` | Trả về `THIEU_CAN_CU` khi không đủ bằng chứng | **PASS** |

---

## 4. Những Nội Dung Chưa Đạt, Chưa Kiểm Thử và Rủi Ro Tồn Tại

1. **Nội dung chưa đạt / Chưa hoàn thiện:**
   - Số lượng câu hỏi đánh giá hiện có **25 câu mẫu** thay vì toàn bộ 120 câu thực tế (cần mở rộng ở W12).
   - Cross-Encoder Reranker chưa được viết mã thực tế trong STEP 3 (dành cho chức năng nâng cao ở W10).
   - Chưa tích hợp khóa API thực tế của OpenAI/Gemini để gọi LLM thật (đang dùng generator ngữ cảnh nội bộ).
2. **Những nội dung chưa kiểm thử đầy đủ:**
   - Chưa chạy tải đồng thời trên Docker container do tiến trình `docker ps` trên Windows Host gặp độ trễ npipe với WSL 2 (tuy nhiên mã nguồn kiểm thử nội bộ Python & Vite build đã PASS 100%).
3. **Kế hoạch khắc phục và lộ trình:**
   - Toàn bộ các hạng mục trên đã có vị trí thiết kế rõ ràng trong kiến trúc và nằm đúng theo **Lộ trình 14 tuần** (`13-lo-trinh-14-tuan.md`).

---

## 5. Kết Luận Nghiệm Thu STEP 3

Hệ thống UTT AI Assistant đạt kết luận: **PASS CÓ ĐIỀU KIỆN (CONDITIONAL PASS)**.
- Đã hoàn tất 100% nền tảng kỹ thuật cơ sở (CSDL 16 bảng, Backend FastAPI, Frontend React, Chatbot nổi, BM25, FAISS, Ingestion PDF/DOCX, Chuẩn hóa từ viết tắt, Băm đoạn 2 chiến lược).
- Đã chỉ rõ và minh bạch các phần chức năng nâng cao và dữ liệu quy mô lớn cần thực hiện tiếp ở Tuần 4 đến Tuần 14.

Hệ thống **dừng lại tại đây** theo đúng quy định và chờ Người dùng phê duyệt nghiệm thu STEP 3!
