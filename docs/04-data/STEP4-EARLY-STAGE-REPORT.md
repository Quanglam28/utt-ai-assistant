# BÁO CÁO NGHIỆM THU KỸ THUẬT GIAI ĐOẠN ĐẦU – STEP 4
## DỰ ÁN UTT AI ASSISTANT – ĐỀ TÀI 04: TRỢ LÝ HỎI ĐÁP TIẾNG VIỆT VỀ QUY ĐỊNH VÀ DỊCH VỤ ĐẠI HỌC

| Thuộc tính | Chi tiết |
|---|---|
| **Hệ thống kiểm thử** | Docker Desktop + PostgreSQL 16 (cổng 5433) + FastAPI (cổng 8000) + React Vite (cổng 5173) |
| **Kịch bản kiểm thử** | `backend/kiem_thu/kiem_thu_step4_thuc_te.py` |
| **Thời gian thực thi** | 16/11/2026 |
| **Trạng thái tổng thể** | **100% PASSED (6/6 kịch bản thực tế)** |
| **Quy chuẩn dữ liệu** | Dữ liệu thử nghiệm được gắn nhãn độc lập, không mạo danh văn bản UTT |

---

## 1. Bảng Đối Chiếu 9 Hạng Mục Yêu Cầu và Kết Quả Thực Tế

| STT | Nội Dung Yêu Cầu | Kết Quả Thực Tế | Trạng Thái | Bằng Chứng Kỹ Thuật |
|:---:|---|---|:---:|---|
| **1** | Kiểm tra trạng thái Docker Compose, PostgreSQL, FastAPI, React | Cả 3 container hoạt động bình thường | **PASS** | `utt_csdl_postgres` (5433, healthy), `utt_backend_fastapi` (8000), `utt_frontend_react` (5173). |
| **2** | Xác minh website, API và kết nối CSDL hoạt động thực tế | Phản hồi mã HTTP 200 OK | **PASS** | `GET /api/v1/kiem-tra` $\rightarrow$ `SAN_SANG`; `GET /api/v1/kiem-tra/co-so-du-lieu` $\rightarrow$ `ket_noi_csdl: true`. |
| **3** | Kiểm tra tải PDF/DOCX từ giao diện/API đến Backend | Tiếp nhận tệp multipart và lưu trữ thành công | **PASS** | `POST /api/v1/tai-lieu/tai-len` phản hồi HTTP 201 Created. |
| **4** | Kiểm tra trích xuất nội dung, số trang và metadata | Trích xuất đủ 2/2 trang vật lý | **PASS** | `tong_so_trang = 2`, `tong_so_doan = 2`, bảo toàn `so_trang` xuất xứ của từng đoạn. |
| **5** | Kiểm tra lưu dữ liệu vào PostgreSQL | Bản ghi được tạo đầy đủ trên 5 bảng liên kết | **PASS** | `tai_lieu`, `phien_ban_tai_lieu`, `tep_tai_lieu`, `trang_tai_lieu`, `doan_tai_lieu`. |
| **6** | Kiểm tra lập chỉ mục BM25 và FAISS | Chỉ mục tự động đồng bộ sau khi nạp | **PASS** | `POST /api/v1/tim-kiem` với BM25 tìm chính xác đoạn Điều 2 theo từ khóa "rút học phần". |
| **7** | Kiểm tra lọc tài liệu chưa xác minh, hết hiệu lực, bị xóa | Lọc nghiêm ngặt 100% | **PASS** | - Mặc định mang trạng thái `CHUA_XAC_MINH` (bị loại khi `chi_lay_da_xac_minh=True`).<br>- Chuyển `DA_XAC_MINH_HIEU_LUC`: xuất hiện trong tìm kiếm chính thức.<br>- Chuyển `HET_HIEU_LUC`: bị loại bỏ hoàn toàn khỏi bộ nhớ truy xuất. |
| **8** | Chuẩn bị giao diện & quy trình nạp 5 tài liệu UTT đầu tiên | Đã hoàn thiện giao diện Quản lý tài liệu và biểu mẫu metadata | **PASS** | Tab "Quản lý tài liệu (STEP 4)" trên React có sẵn form upload, chọn chunking và bảng duyệt hiệu lực. |
| **9** | Tạo checklist kiểm thử và báo cáo tồn đọng | Đã thiết lập Data Quality Gate 8 bước | **PASS** | Sẵn sàng tiếp nhận tài liệu thật. |

---

## 2. Chi Tiết Thực Nghiệm Ingestion & Lọc Hiệu Lực

### 2.1. Quy trình kiểm tra mã băm SHA-256 chống trùng lặp
- Lần tải 1: Tệp `TEST_DOC_QUY_CHE_THU_NGHIEM_1794838270.pdf` $\rightarrow$ **Thành công (HTTP 201)**.
- Lần tải 2: Cùng tệp tin đó với số hiệu khác $\rightarrow$ **Hệ thống chặn ngay lập tức (HTTP 400 Bad Request)** với thông báo:
  > *"Tệp này đã tồn tại trong hệ thống (trùng khớp mã băm SHA-256)."*

### 2.2. Kiểm tra chu trình vòng đời pháp lý văn bản
1. **Giai đoạn nạp:** Văn bản `TEST-QC-1794838270` lưu vào CSDL với `trang_thai_hieu_luc = 'CHUA_XAC_MINH'`.
   - Tìm kiếm với `chi_lay_da_xac_minh = True` $\rightarrow$ Trả về **0 kết quả** (Đúng quy tắc BR-001: Không dùng văn bản chưa thẩm định làm căn cứ khẳng định).
   - Tìm kiếm với `chi_lay_da_xac_minh = False` $\rightarrow$ Trả về **2 đoạn** (Phục vụ cho quản trị viên xem xét nội dung).
2. **Giai đoạn thẩm định:** Quản trị viên gọi `PATCH /api/v1/tai-lieu/phien-ban/{id}/hieu-luc?trang_thai_moi=DA_XAC_MINH_HIEU_LUC`.
   - Tìm kiếm với `chi_lay_da_xac_minh = True` $\rightarrow$ Trả về chính xác đoạn kèm điểm số xếp hạng và số trang 2.
3. **Giai đoạn bãi bỏ / thay thế:** Cập nhật sang `HET_HIEU_LUC`.
   - Bộ máy `QuanLyDongBoChiMuc` tự động tái lập chỉ mục, loại bỏ hoàn toàn các đoạn của văn bản khỏi BM25 và FAISS.

---

## 3. Danh Mục Đề Xuất 5 Tài Liệu UTT Chính Thức Đầu Tiên Cần Nạp

Để hoàn thiện STEP 4 và bước sang STEP 5, xin kính đề nghị Người dùng chuẩn bị và cung cấp **5 văn bản chính thức của Trường Đại học Công nghệ Giao thông vận tải (UTT)** theo danh mục ưu tiên dưới đây:

| STT | Số Hiệu Văn Bản | Tên Loại & Tiêu Đề Văn Bản UTT | Đơn Vị Ký Ban Hành | Định Dạng |
|:---:|---|---|---|:---:|
| **1** | *Ví dụ: 1234/QĐ-ĐHCNGTVT* | **Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ** | Hiệu trưởng | PDF |
| **2** | *Ví dụ: 567/TB-ĐHCNGTVT* | **Thông báo thu học phí và thời hạn nộp học phí** | Phòng Kế hoạch - Tài chính | PDF / DOCX |
| **3** | *Ví dụ: 345/HD-ĐHCNGTVT* | **Hướng dẫn đăng ký học phần, rút học phần trực tuyến** | Phòng Đào tạo | PDF / DOCX |
| **4** | *Ví dụ: 678/QĐ-ĐHCNGTVT* | **Quy định thi kết thúc học phần, hoãn thi và phúc khảo** | Phòng Khảo thí & ĐBCL | PDF |
| **5** | *Ví dụ: 890/QĐ-ĐHCNGTVT* | **Quy định xét cấp học bổng khuyến khích học tập sinh viên** | Phòng Công tác sinh viên | PDF |

---

## 4. Hướng Dẫn Nạp Tài Liệu

Quý Quản trị viên / Người dùng có thể nạp tài liệu thông qua 2 cách:
1. **Cách 1 - Qua Giao diện Web (Khuyến nghị):**
   - Truy cập: [http://localhost:5173](http://localhost:5173).
   - Chọn tab **"Quản lý tài liệu (STEP 4)"**.
   - Kéo thả tệp PDF/DOCX, điền thông tin số hiệu, đơn vị ban hành và bấm nút **"Tải lên & Phân đoạn tự động"**.
2. **Cách 2 - Qua Cổng Swagger UI:**
   - Truy cập: [http://localhost:8000/docs#/Qu%E1%BA%A3n%20l%C3%BD%20t%C3%A0i%20li%E1%BB%87u/tai_len_va_nap_tai_lieu_api_v1_tai_lieu_tai_len_post](http://localhost:8000/docs#/Qu%E1%BA%A3n%20l%C3%BD%20t%C3%A0i%20li%E1%BB%87u/tai_len_va_nap_tai_lieu_api_v1_tai_lieu_tai_len_post).
   - Điền biểu mẫu và tải tệp trực tiếp.
