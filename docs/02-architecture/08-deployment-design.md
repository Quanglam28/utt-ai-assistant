# 08. THIẾT KẾ TRIỂN KHAI VÀ VẬN HÀNH (DEPLOYMENT & OPERATIONS DESIGN)

| Thuộc tính | Nội dung |
|---|---|
| **Dự án** | UTT AI Assistant – Trợ lý thông minh hỗ trợ hỏi đáp quy định và dịch vụ sinh viên UTT |
| **Giai đoạn** | **STEP 2: Thiết kế Kiến trúc và Giải pháp Kỹ thuật** |
| **Phiên bản tài liệu** | 2.0 – Deployment Baseline |
| **Tác giả** | Solution Architect & DevOps Lead |
| **Mô hình triển khai** | Đóng gói Container hóa (Docker & Docker Compose), Tối ưu hóa cho kinh phí sinh viên |

---

## 8.1. Mô hình Ba Môi trường Triển khai (Environment Strategy)

Hệ thống thiết lập 3 môi trường phân tách rõ ràng để phục vụ quy trình phát triển và kiểm thử của nhóm 4 thành viên trong 14 tuần:

| Thuộc tính | Môi trường Phát triển (Development) | Môi trường Kiểm thử (Testing / Staging) | Môi trường Demo & Nghiệm thu (Production Demo) |
|---|---|---|---|
| **Mục đích** | Lập trình tính năng từng ngày của 4 thành viên. | Chạy kiểm thử tự động E2E, đo lường Benchmark 100–150 câu. | Trình diễn báo cáo đồ án trước Hội đồng chấm thi. |
| **Hạ tầng** | Máy tính cá nhân cục bộ (Localhost). | Máy tính cá nhân cấu hình mạnh hoặc Máy chủ ảo VPS. | Đóng gói Docker hoàn chỉnh hoặc Triển khai Cloud (Vercel + Render). |
| **Frontend** | Vite Dev Server (`http://localhost:5173`) kèm HMR. | Bản build tĩnh chạy thử nghiệm trên Nginx Container. | Tĩnh hóa SPA lưu trữ trên Vercel / Nginx (HTTPS). |
| **Backend** | `uvicorn app.main:app --reload` (`port 8000`). | Docker Container Backend (`port 8000`). | Docker Container Backend quản lý qua Docker Compose. |
| **PostgreSQL**| Container Docker nội bộ hoặc Postgres cài cục bộ. | Container Docker PostgreSQL có dữ liệu kiểm thử chuẩn. | Container Docker PostgreSQL kèm Volume lưu trữ bền vững. |
| **Vector Index**| Tệp `.index` cục bộ lưu trong thư mục dự án. | Tệp `.index` chuẩn hóa được sao lưu định kỳ. | Tệp `.index` tối ưu nạp sẵn trên Volume đĩa. |
| **LLM API** | Key thử nghiệm cá nhân (Hạn mức giới hạn $5). | Key thử nghiệm dùng chung cho nhóm đánh giá ($15). | Key chính thức nạp sẵn số dư ($20 - $30) cho buổi bảo vệ. |

---

## 8.2. Cấu trúc Đóng gói Docker và Containerization

Hệ thống được đóng gói thành các dịch vụ độc lập thông qua **Docker Compose**:

```
[Internet / Client]
        │
        ▼ (Port 80 / 443)
┌────────────────────────────────────────────────────────┐
│ NGINX REVERSE PROXY CONTAINER                          │
│ - Phục vụ tĩnh: Frontend React SPA Bundle              │
│ - Chuyển tiếp động: /api/v1/* -> backend:8000          │
└───────────────────────────┬────────────────────────────┘
                            │ (Docker Internal Network)
┌───────────────────────────▼────────────────────────────┐
│ FASTAPI BACKEND CONTAINER                              │
│ - Python 3.11-slim Base Image                          │
│ - Uvicorn ASGI Server                                  │
│ - In-Memory AI Engine (FAISS + E5 Embedding + BM25)    │
└─────────────┬────────────────────────────┬─────────────┘
              │                            │
              ▼ (Async TCP Port 5432)      ▼ (Mounted Volumes)
┌───────────────────────────┐    ┌───────────────────────┐
│ POSTGRESQL 15 CONTAINER   │    │ PERSISTENT VOLUMES    │
│ - CSDL Quan hệ            │    │ - postgres_data/      │
│ - User, Documents, Logs   │    │ - storage_vault/      │
└───────────────────────────┘    │ - storage_indices/    │
                                 └───────────────────────┘
```

### Minh họa tệp `docker-compose.yml` chuẩn hóa:
```yaml
version: '3.8'

services:
  database:
    image: postgres:15-alpine
    container_name: utt_assistant_db
    restart: always
    environment:
      POSTGRES_DB: utt_assistant
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"
    networks:
      - utt_network
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres"]
      interval: 10s
      timeout: 5s
      retries: 5

  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile
    container_name: utt_assistant_backend
    restart: always
    depends_on:
      database:
        condition: service_healthy
    environment:
      - ENVIRONMENT=production
      - DATABASE_URL=postgresql+asyncpg://postgres:${POSTGRES_PASSWORD}@database:5432/utt_assistant
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - JWT_SECRET_KEY=${JWT_SECRET_KEY}
    volumes:
      - ./backend/storage/vault:/app/storage/vault
      - ./backend/storage/indices:/app/storage/indices
    ports:
      - "8000:8000"
    networks:
      - utt_network

  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile
    container_name: utt_assistant_frontend
    restart: always
    ports:
      - "80:80"
      - "443:443"
    depends_on:
      - backend
    networks:
      - utt_network

volumes:
  postgres_data:
    driver: local

networks:
  utt_network:
    driver: bridge
```

---

## 8.3. Bảng Đặc tả Biến Môi trường Toàn diện (`.env.example`)

Mọi cấu hình hệ thống được điều khiển tập trung thông qua tệp biến môi trường, tuyệt đối không hard-code trong mã nguồn:

```ini
# ==============================================================================
# UTT AI ASSISTANT - ENVIRONMENT CONFIGURATION TEMPLATE
# Sao chép tệp này thành .env và điền các giá trị thực tế trước khi khởi động
# ==============================================================================

# 1. Cấu hình Môi trường Chung
ENVIRONMENT=development                # development | staging | production
DEBUG=False
PROJECT_NAME="UTT AI Assistant"
API_V1_PREFIX="/api/v1"

# 2. Cấu hình Cơ sở Dữ liệu PostgreSQL
POSTGRES_SERVER=localhost
POSTGRES_PORT=5432
POSTGRES_DB=utt_assistant
POSTGRES_USER=postgres
POSTGRES_PASSWORD=ChangeThisPasswordToStrongSecret!
DATABASE_URL=postgresql+asyncpg://postgres:ChangeThisPasswordToStrongSecret!@localhost:5432/utt_assistant

# 3. Bảo mật Xác thực JWT Quản trị
JWT_SECRET_KEY=ChangeThisToVeryLongRandomSecretKeyAtLeast256BitsLength123456
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=480       # 8 tiếng làm việc

# 4. Cấu hình Trí tuệ Nhân tạo & LLM API
LLM_PROVIDER=openai                   # openai | gemini
OPENAI_API_KEY=sk-proj-YourActualOpenAIKeyGoesHereXYZ123
OPENAI_MODEL_NAME=gpt-4o-mini
GEMINI_API_KEY=AIzaSyYourActualGoogleGeminiKeyGoesHere
GEMINI_MODEL_NAME=gemini-3.8-flash
LLM_TEMPERATURE=0.1
LLM_MAX_TOKENS=800
LLM_TIMEOUT_SECONDS=30

# 5. Cấu hình Mô hình Embedding & FAISS
EMBEDDING_MODEL_NAME=intfloat/multilingual-e5-small
EMBEDDING_DEVICE=cpu                  # cpu | cuda
FAISS_INDEX_PATH=storage/indices/faiss_v1.index
BM25_INDEX_PATH=storage/indices/bm25_v1.pkl

# 6. Tham số Truy xuất RAG
CHUNK_SIZE=400                        # Số tokens mục tiêu mỗi chunk
CHUNK_OVERLAP=60                      # Số tokens gối đầu
TOP_K_BM25=20
TOP_K_VECTOR=20
TOP_K_RRF=15
CONFIDENCE_THRESHOLD=0.35             # Ngưỡng tin cậy Cross-Encoder ([0, 1])

# 7. Lưu trữ Tệp tin Vật lý
STORAGE_VAULT_PATH=storage/vault/
MAX_UPLOAD_SIZE_MB=20
```

---

## 8.4. Quy trình Vận hành, Sao lưu và Khôi phục (Backup & Disaster Recovery)

### 8.4.1. Quy trình Sao lưu Dữ liệu (Backup Procedure)
Thực hiện định kỳ hàng tuần hoặc trước mỗi đợt nạp văn bản lớn:
1. **Sao lưu Cơ sở dữ liệu PostgreSQL:**
   Sử dụng lệnh `pg_dump` nén nhị phân:
   ```bash
   docker exec -t utt_assistant_db pg_dump -U postgres -F c -b -v -f /var/lib/postgresql/data/backup_utt_$(date +%Y%m%d).dump utt_assistant
   ```
2. **Sao lưu Chỉ mục Vector và Tệp gốc:**
   Sao chép toàn bộ thư mục `storage/vault/` và `storage/indices/` sang thư mục lưu trữ đám mây an toàn (Google Drive / One Drive).

### 8.4.2. Quy trình Khôi phục Sau Sự cố (Disaster Recovery)
Nếu máy chủ bị hỏng hoặc cơ sở dữ liệu gặp lỗi:
1. Khởi động lại container CSDL mới từ tệp `docker-compose.yml`.
2. Khôi phục CSDL bằng lệnh:
   ```bash
   docker exec -i utt_assistant_db pg_restore -U postgres -d utt_assistant -v /var/lib/postgresql/data/backup_utt_20261112.dump
   ```
3. Nếu tệp chỉ mục FAISS bị hỏng: Gọi API `/api/v1/ingestion/reindex` với quyền `ADMIN` để hệ thống tự động đọc lại các chunk từ PostgreSQL và tái tạo lại toàn bộ chỉ mục FAISS trong vòng 30 giây.

---

## 8.5. Kế hoạch Triển khai Demo Đồ án Tiết kiệm Chi phí (Student Budget Plan)

Nhằm đảm bảo dự án vận hành mượt mà trong buổi báo cáo tốt nghiệp với chi phí bằng **0 VNĐ hoặc dưới 20 USD**:

1. **Phương án 1 (Local Demo - Hoàn toàn Miễn phí 0đ, Khuyến nghị chính cho buổi bảo vệ):**
   - Chạy toàn bộ hệ thống trên 01 máy tính xách tay cấu hình Core i5 / Ryzen 5, RAM 16GB.
   - Sử dụng Docker Compose chạy đồng thời PostgreSQL và Backend FastAPI.
   - Frontend chạy bản build tĩnh trên trình duyệt.
   - LLM sử dụng OpenAI GPT-4o-mini (tiêu tốn khoảng 0.5 USD cho toàn bộ buổi demo bảo vệ).
   - *Ưu điểm:* Hoàn toàn độc lập, không lo rủi ro mất mạng Internet tại hội trường trường.
2. **Phương án 2 (Cloud Demo - Trực tuyến phục vụ sinh viên thử nghiệm):**
   - **Frontend:** Triển khai miễn phí trên nền tảng **Vercel** hoặc **Netlify** (băng thông 100GB/tháng miễn phí).
   - **Backend & Database:** Triển khai trên **Render.com** (Free Tier) hoặc máy chủ ảo VPS giá rẻ (Hetzner / CloudFly ~ 100.000 VNĐ / tháng).
