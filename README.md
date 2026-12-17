# UTT AI ASSISTANT – TRỢ LÝ HỎI ĐÁP QUY CHẾ VÀ DỊCH VỤ SINH VIÊN
## ĐỀ TÀI 04: TRỢ LÝ HỎI ĐÁP TIẾNG VIỆT VỀ QUY ĐỊNH VÀ DỊCH VỤ TRONG TRƯỜNG ĐẠI HỌC

Hệ thống trợ lý AI thông minh giải đáp quy chế đào tạo, học vụ, học phí và dịch vụ sinh viên cho **Trường Đại học Công nghệ Giao thông vận tải (UTT)** dựa trên phương pháp **Retrieval-Augmented Generation (RAG)** kết hợp tìm kiếm lai (Hybrid Search: BM25 + FAISS Vector) và đối chiếu trích dẫn số trang chính xác.

---

## 1. Yêu cầu Môi trường

- **Hệ điều hành:** Windows 10/11 với WSL 2 (Ubuntu).
- **Container Engine:** Docker Desktop (đã bật tích hợp WSL 2).
- **Điều phối dịch vụ:** Docker Compose v2 trở lên.
- **Quản trị CSDL (tùy chọn):** pgAdmin 4 cài trên máy Windows.

---

## 2. Cấu trúc Cổng Dịch vụ (Không xung đột)

| Dịch vụ | Môi trường Container | Môi trường Windows Host |
|---|---|---|
| **PostgreSQL 16** | `db:5432` | `localhost:5433` (tránh xung đột với cổng 5432 của Postgres Windows) |
| **Backend FastAPI** | `backend:8000` | `http://localhost:8000` |
| **Frontend React** | `frontend:5173` | `http://localhost:5173` |

---

## 3. Hướng dẫn Khởi chạy Nhanh bằng Docker Compose

### Bước 1: Chuẩn bị tệp môi trường
```bash
cp .env.example .env
```

### Bước 2: Khởi động hệ thống
```bash
docker compose up -d
```

### Bước 3: Kiểm tra trạng thái
```bash
docker compose ps
```

- Truy cập Cổng thông tin & Trợ lý ảo: [http://localhost:5173](http://localhost:5173)
- Truy cập Swagger API Backend: [http://localhost:8000/docs](http://localhost:8000/docs)

### Bước 4: Dừng hệ thống an toàn (Bảo toàn dữ liệu CSDL)
```bash
docker compose down
```
*(Tuyệt đối không dùng cờ `-v` để tránh mất volume dữ liệu)*

---

## 4. Kết nối PostgreSQL Docker từ pgAdmin 4 trên Windows

- **Host name/address:** `localhost`
- **Port:** `5433`
- **Maintenance database:** `utt_ai_assistant`
- **Username:** `utt_ung_dung`
- **Password:** `utt_mat_khau_bao_mat_2026`

---

## 5. Quy chuẩn Lập trình và Cấu trúc Thư mục

- Toàn bộ định danh trong mã nguồn (biến, hàm, lớp, CSDL, API) tuân thủ nghiêm ngặt **100% tiếng Việt không dấu**.
- Giao diện người dùng, chú thích (comments), thông báo lỗi và tài liệu sử dụng **tiếng Việt có dấu**.
- Tài liệu chi tiết nằm tại:
  - `docs/01-requirements/`: Đặc tả Yêu cầu SRS (STEP 1).
  - `docs/02-architecture/`: Thiết kế Kiến trúc Kỹ thuật (STEP 2).
  - `docs/03-implementation/`: Hướng dẫn Triển khai & Vận hành (STEP 3).
