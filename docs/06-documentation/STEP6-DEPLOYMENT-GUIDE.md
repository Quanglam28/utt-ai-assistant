# HƯỚNG DẪN CÀI ĐẶT, SAO LƯU VÀ VẬN HÀNH OFFLINE — UTT AI ASSISTANT (STEP 6)

**Ngày cập nhật:** 01/12/2026  
**Phạm vi:** Hướng dẫn vận hành nội bộ/kiểm thử offline (`BAT_LLM=False`, `FAISS_ACTIVE=False`) và quy trình sao lưu PostgreSQL an toàn. **Chưa mở triển khai production.**

---

## 1. YÊU CẦU MÔI TRƯỜNG & CẤU HÌNH BẮT BUỘC

- **Hệ điều hành:** Windows 10/11 (PowerShell) + Docker Desktop (Linux containers).
- **Python:** 3.12 (`pip install -r backend/requirements.txt`).
- **Node.js:** 20 (`frontend/Dockerfile` sử dụng `node:20-alpine`, chạy Vite dev server trên cổng `5173`).
- **Biến môi trường an toàn mặc định (`docker-compose.yml`):**
  - `BAT_LLM=False`
  - `GEMINI_API_KEY=""`
  - `GEMINI_FREE_TIER_ONLY=True`
  - `GIOI_HAN_RPM_GEMINI=15`, `GIOI_HAN_RPD_GEMINI=1500`, `GIOI_HAN_TOKEN_PHUT=1000000`
  - PostgreSQL 16: `CSDL_TEN=utt_ai_assistant`, `CSDL_NGUOI_DUNG=utt_ung_dung`, cổng host `5433 -> 5432`.

---

## 2. VẬN HÀNH BẰNG DOCKER COMPOSE

```powershell
# Khởi động 3 container: utt_csdl_postgres, utt_backend_fastapi, utt_frontend_react
docker compose up -d

# Bắt buộc xác minh tên container thực tế đang chạy trước khi thao tác DB
docker compose ps
```

> **CẢNH BÁO TUYỆT ĐỐI:** Không bao giờ chạy `docker compose down -v` vì lệnh `-v` sẽ xóa volume bền vững `utt_du_lieu_postgres_volume`. Khi dừng hệ thống, chỉ dùng `docker compose stop` hoặc `docker compose down`.

---

## 3. QUY TRÌNH SAO LƯU & KIỂM THỬ KHÔI PHỤC POSTGRESQL AN TOÀN

*(Không thực thi lệnh xóa, `DROP DATABASE`, `TRUNCATE` hay restore trực tiếp vào CSDL đang hoạt động).*

1. **Xác minh container PostgreSQL đang chạy:**
   `docker compose ps` -> xác nhận container `utt_csdl_postgres` ở trạng thái `Up (healthy)`.
2. **Tạo bản sao lưu định dạng nhị phân custom (`-Fc`) bên trong container và chép ra host bằng `docker cp` (tránh lỗi mã hóa/CRLF của PowerShell redirect `>`):**
   ```powershell
   $backupName = "utt_backup_$(Get-Date -Format yyyyMMdd_HHmmss).dump"
   docker exec utt_csdl_postgres pg_dump -U utt_ung_dung -d utt_ai_assistant -Fc -f "/tmp/$backupName"
   New-Item -ItemType Directory -Force -Path "D:\UTT  CHATBOX\backups" | Out-Null
   docker cp "utt_csdl_postgres:/tmp/$backupName" "D:\UTT  CHATBOX\backups\$backupName"
   docker exec utt_csdl_postgres rm -f "/tmp/$backupName"
   ```
3. **Kiểm tra tệp sao lưu tồn tại và hợp lệ bằng `pg_restore --list`:**
   ```powershell
   Get-Item "D:\UTT  CHATBOX\backups\$backupName"
   docker cp "D:\UTT  CHATBOX\backups\$backupName" "utt_csdl_postgres:/tmp/verify.dump"
   docker exec utt_csdl_postgres pg_restore --list /tmp/verify.dump | Select-Object -First 25
   ```
4. **Thử nghiệm khôi phục vào CSDL thử nghiệm riêng (tuyệt đối không đè lên `utt_ai_assistant`):**
   ```powershell
   docker exec utt_csdl_postgres createdb -U utt_ung_dung utt_ai_assistant_restore_test
   docker exec utt_csdl_postgres pg_restore -U utt_ung_dung -d utt_ai_assistant_restore_test --no-owner /tmp/verify.dump
   docker exec utt_csdl_postgres psql -U utt_ung_dung -d utt_ai_assistant_restore_test -c "\dt"
   ```

---

## 4. CHẠY KIỂM THỬ OFFLINE & CẤU HÌNH CACHE HUGGING FACE TRÊN Ổ D

```powershell
# Bộ benchmark, đối soát số học & kiểm toán
python backend/kiem_thu/chay_danh_gia_step5.py
python backend/kiem_thu/doi_soat_so_hoc_step5.py
python backend/kiem_thu/kiem_toan_ngu_nghia_20_cau.py
python backend/kiem_thu/kiem_chung_citation_20_cau.py

# Bộ kiểm thử FAISS Adapter (mock & kiểm tra lỗi runtime, không tải model)
python backend/kiem_thu/kiem_thu_faiss_adapter.py

# Bảo mật, nguồn chưa xác minh & Rate Limiter đa tiến trình
python backend/kiem_thu/kiem_tra_hoi_quy_nguon_xac_minh.py
python backend/kiem_thu/kiem_tra_bao_mat_toan_dien_step5.py
python backend/kiem_thu/kiem_tra_da_tien_trinh_process_pool.py
```

Khi được cấp phép tải trọng số `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`, cấu hình `HF_HOME` hoặc `HF_HUB_CACHE` trỏ sang ổ `D:\` (adapter tự phân giải `HF_HUB_CACHE` hoặc `HF_HOME\hub`):
```powershell
$env:HF_HOME = "D:\UTT  CHATBOX\.cache\huggingface"
```


---

## 7. TRIỂN KHAI & KIỂM CHỨNG LIVE CHAT TRÊN STAGING (CẬP NHẬT 02/12/2026)

### 7.1. Quy trình Migration Cộng thêm (Không Áp dụng Lên Production khi Chưa Duyệt)
- **Phân biệt schema**: Môi trường chưa chạy migration vẫn có **29 bảng**; môi trường PostgreSQL 16.16 Staging sau migration có **33 bảng**.
- **Sao lưu trước migration**: Thực hiện `pg_dump -Fc` và kiểm tra bằng `pg_restore --list` trước khi chạy [002_live_chat_additive.sql](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/co_so_du_lieu/migrations/002_live_chat_additive.sql).
- **Rollback an toàn**: Chỉ sử dụng [002_live_chat_rollback.sql](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/co_so_du_lieu/migrations/002_live_chat_rollback.sql) trên môi trường thử nghiệm/staging; không chạy `DROP TABLE` trên CSDL có dữ liệu thật.

### 7.2. Cấu hình Môi trường & Kiểm thử Tự động Live Chat
- Biến môi trường bổ sung tùy chọn cho WebSocket Origin khi triển khai domain riêng: `WS_ALLOWED_ORIGINS` (phân cách bằng dấu phẩy, mặc định cho phép `localhost`/`127.0.0.1` cổng `5173`, `8000`, `4173`).
- Bộ kiểm thử Live Chat (giữ nguyên `BAT_LLM=False`, `GEMINI_API_KEY=""`, `FAISS_ACTIVE=False`):
```powershell
python backend/kiem_thu/kiem_thu_live_chat_e2e.py
python backend/kiem_thu/kiem_thu_multi_worker_pg.py
python backend/kiem_thu/kiem_thu_trinh_duyet_live_chat.py
```

### 7.3. Hạn chế & Công việc Cần Hoàn thiện Trước Production
1. Bật `HTTPS`/`WSS` qua reverse proxy và cấu hình `WS_ALLOWED_ORIGINS` theo tên miền chính thức của UTT.
2. Tạo tài khoản cán bộ tư vấn chính thức qua quản trị CSDL/API (tuyệt đối không dùng tài khoản thử nghiệm hoặc hardcode mật khẩu).
3. Xem xét chuyển JWT/token từ `localStorage` sang `HttpOnly` cookie nếu chính sách an ninh thông tin production yêu cầu.
4. Áp dụng `002_live_chat_additive.sql` trên CSDL đích sau khi có quyết định phê duyệt triển khai production và bản sao lưu `pg_dump -Fc` hợp lệ.
