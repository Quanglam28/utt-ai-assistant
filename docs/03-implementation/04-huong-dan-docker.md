# 04. HƯỚNG DẪN TRIỂN KHAI VÀ VẬN HÀNH DOCKER
## HỆ THỐNG TRỢ LÝ THÔNG MINH UTT AI ASSISTANT

| Thuộc tính | Nội dung |
|---|---|
| **Dự án** | UTT AI Assistant – Trợ lý thông minh hỏi đáp quy chế đào tạo & dịch vụ sinh viên UTT |
| **Giai đoạn** | **STEP 3: Xây dựng Nền tảng và Triển khai Mã nguồn** |
| **Hệ thống điều phối** | **Docker Desktop + Docker Compose (WSL 2)** |
| **Hệ quản trị CSDL** | **PostgreSQL 16 (Container cổng 5432 / Host Windows cổng 5433)** |

---

## 1. Cấu hình Môi trường và Kiến trúc Cổng

Hệ thống UTT AI Assistant được đóng gói và vận hành độc lập thông qua Docker Compose với 3 dịch vụ chính:

| Tên Dịch vụ | Công nghệ | Cổng Container | Cổng Host Windows | Vai trò |
|---|---|---|---|---|
| `db` | PostgreSQL 16 Alpine | `5432` | `5433` | Cơ sở dữ liệu quan hệ (16 bảng chuẩn 3NF tiếng Việt). Tránh xung đột với cổng 5432 của PostgreSQL Windows. |
| `backend` | Python 3.11 + FastAPI | `8000` | `8000` | API nghiệp vụ, Ingestion Pipeline, RAG BM25 & Vector E5. |
| `frontend` | React 18 + Vite + TS | `5173` | `5173` | Giao diện cổng thông tin sinh viên và Chatbot widget nổi. |

---

## 2. Hướng dẫn Thiết lập Ban đầu

### Bước 1: Cài đặt Docker Desktop và kích hoạt WSL 2
1. Tải và cài đặt Docker Desktop cho Windows.
2. Mở **Docker Desktop Settings** -> **General** -> Đảm bảo tích chọn **Use the WSL 2 based engine**.
3. Vào **Resources** -> **WSL integration** -> Bật kích hoạt cho phân phối **Ubuntu**.

### Bước 2: Chuẩn bị tệp cấu hình `.env`
Sao chép từ tệp mẫu:
```bash
cp .env.example .env
```
Kiểm tra các tham số trong `.env`:
- `CSDL_CONG=5432` (nội bộ container)
- `CONG_DATABASE_NGOAI=5433` (kết nối từ Windows qua pgAdmin)
- `CSDL_NGUOI_DUNG=utt_ung_dung`
- `CSDL_MAT_KHAU=utt_mat_khau_bao_mat_2026`
- `CSDL_TEN=utt_ai_assistant`

---

## 3. Khởi động và Dừng Hệ thống

### 3.1. Kiểm tra tính hợp lệ của cấu hình
```bash
docker compose config
```

### 3.2. Xây dựng (Build) các container
```bash
docker compose build
```

### 3.3. Khởi chạy toàn bộ hệ thống ở chế độ ngầm (Detached mode)
```bash
docker compose up -d
```

### 3.4. Kiểm tra trạng thái hoạt động của các container
```bash
docker compose ps
```
Cả 3 container (`utt_csdl_postgres`, `utt_backend_fastapi`, `utt_frontend_react`) phải ở trạng thái `running` (hoặc `healthy` đối với database).

### 3.5. Xem nhật ký hoạt động (Logs)
- Xem toàn bộ nhật ký:
  ```bash
  docker compose logs -f
  ```
- Xem nhật ký riêng của từng dịch vụ:
  ```bash
  docker compose logs -f backend
  docker compose logs -f db
  docker compose logs -f frontend
  ```

### 3.6. Dừng hệ thống an toàn (KHÔNG làm mất dữ liệu)
```bash
docker compose down
```
> [!CAUTION]
> **QUY TẮC AN TOÀN BẮT BUỘC:** Tuyệt đối KHÔNG sử dụng cờ `-v` (`docker compose down -v`) vì lệnh này sẽ xóa vĩnh viễn Volume lưu trữ dữ liệu `utt_du_lieu_postgres_volume` của PostgreSQL!

---

## 4. Hướng dẫn Kết nối Quản trị PostgreSQL bằng pgAdmin 4 trên Windows

Để quản trị cơ sở dữ liệu `utt_ai_assistant` chạy trong Docker bằng phần mềm pgAdmin 4 cài trên máy Windows:

1. Mở **pgAdmin 4** trên Windows.
2. Nhấp chuột phải vào mục **Servers** -> **Register** -> **Server...**
3. Tại tab **General**:
   - `Name`: `UTT AI Assistant - Docker`
4. Tại tab **Connection**:
   - `Host name/address`: `localhost`
   - `Port`: `5433` *(Lưu ý: Sử dụng cổng 5433 ánh xạ từ Docker, KHÔNG dùng 5432)*
   - `Maintenance database`: `utt_ai_assistant`
   - `Username`: `utt_ung_dung`
   - `Password`: `utt_mat_khau_bao_mat_2026` (hoặc mật khẩu bạn đã đặt trong file `.env`)
   - Tích chọn **Save password**.
5. Bấm **Save** để kết nối. Bạn sẽ thấy 16 bảng CSDL tiếng Việt đã được khởi tạo đầy đủ trong schema `public`.

---

## 5. Quản lý Di chuyển CSDL (Alembic Migrations)

Khi có sự thay đổi mô hình CSDL trong `backend/ung_dung/mo_hinh/csdl.py`:

### Chạy migration nâng cấp lên phiên bản mới nhất:
```bash
docker compose exec backend alembic upgrade head
```

### Kiểm tra lịch sử migration:
```bash
docker compose exec backend alembic history
```

---

## 6. Sao lưu và Khôi phục Cơ sở Dữ liệu

### 6.1. Sao lưu dữ liệu ra file SQL trên máy Host:
```bash
docker compose exec -T db pg_dump -U utt_ung_dung -d utt_ai_assistant > du_lieu_sao_luu.sql
```

### 6.2. Khôi phục dữ liệu từ file SQL:
```bash
docker compose exec -T db psql -U utt_ung_dung -d utt_ai_assistant < du_lieu_sao_luu.sql
```
