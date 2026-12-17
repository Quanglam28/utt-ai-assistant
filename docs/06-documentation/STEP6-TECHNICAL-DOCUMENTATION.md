# TÀI LIỆU KỸ THUẬT HỆ THỐNG — UTT AI ASSISTANT (STEP 6)

**Phiên bản:** 1.1 (Chuẩn hóa sau rà soát đối chiếu mã nguồn)  
**Ngày lập:** 01/12/2026  
**Chế độ vận hành xác minh:** Offline / Zero-Cost Mode (`BAT_LLM=False`, `GEMINI_API_KEY=""`, `FAISS_ACTIVE=False`)

---

## 1. TỔNG QUAN KIẾN TRÚC VÀ TRẠNG THÁI THÀNH PHẦN

Hệ thống **UTT AI Assistant** là trợ lý hỏi đáp quy chế đào tạo, tuyển sinh và công tác sinh viên cho Trường Đại học Công nghệ Giao thông vận tải (UTT).

### Trạng thái thực tế của từng thành phần
| Thành phần | Trạng thái thực tế | Bằng chứng mã nguồn & triển khai |
|---|---|---|
| **Frontend React + Vite** (`frontend/Dockerfile`) | **Đã triển khai (Dev Server)** | Phục vụ qua **Vite development server** (`CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]`, cổng `5173`), **chưa** đóng gói static bundle qua Nginx. |
| **Backend FastAPI** (`backend/ung_dung/chinh.py`, `api/v1/dieu_tuyen.py`) | **Đã triển khai & kiểm thử** | Cổng `8000`, `24` endpoint `/api/v1/...` (hỏi đáp, xác thực JWT, quản lý tài liệu/phiên bản, quản trị Q&A). |
| **PostgreSQL 16** (`docker-compose.yml`, `csdl.py`) | **Đã thiết kế & cấu hình** | Container `utt_csdl_postgres`, cổng host `5433 -> 5432`, volume bền vững `utt_du_lieu_postgres_volume`. *(Docker Desktop không chạy trong phiên kiểm tra 01/12/2026).* |
| **Kho dữ liệu Q&A & Văn bản** (`du_lieu/kho_hoi_dap.json`, `toan_van_1710.txt`, `nap_du_lieu_chinh_thuc_step4_7.py`) | **Hoạt động** | `150` Q&A trong JSON (`141` `DA_XAC_MINH` được nạp; `9` `CHUA_XAC_MINH` bị loại gồm `3` câu thử nghiệm `NOI_BO_CAN_BO` và `6` câu công khai chưa xác minh) + `30` trang QĐ `1710` + `32` trang văn bản chính thức = **`203` đoạn xác minh**. |
| **BM25 Okapi + Multi-Criteria Reranker** | **Hoạt động thực tế** | `bo_tim_kiem.py`, `bo_reranker.py` (từ điển viết tắt `tu_dien.py`, lọc nguồn chưa xác minh/nội bộ). |
| **Answerability & Citation Guard** | **Hoạt động thực tế** | `bo_danh_gia_can_cu.py`, `bo_sinh.py` (OOV, IDF coverage, bigram nguyên từ, kiểm tra tiền đề bất hợp pháp/ghép văn bản). |
| **FAISS Adapter + MiniLM** (`tim_kiem_vector.py`) | **Đã viết mã, CHƯA HOẠT ĐỘNG (`FAISS_ACTIVE=False`)** | Cache HF Windows thiếu trọng số (`modules.json` 0 byte); fallback an toàn về BM25-only + Reranker, `tim_kiem()` trả `[]`. |
| **Gemini Adapter & Rate Limiter** (`bo_sinh.py`, `bo_kiem_soat_han_muc.py`) | **Đã viết mã & kiểm thử mock, CHƯA KÍCH HOẠT** | `BAT_LLM=False`, `GEMINI_API_KEY=""`, `GEMINI_FREE_TIER_ONLY=True`. |

```mermaid
flowchart LR
    U["Người dùng (7 nhóm đối tượng)"] --> FE["React Vite Dev Server (:5173)"]
    FE -->|"HTTP/JSON + JWT"| API["FastAPI Backend (:8000)"]
    API --> AUTH["JWT (3 vai trò RBAC) & Privacy Guard"]
    AUTH --> NORM["Chuẩn hóa câu hỏi & từ điển UTT"]
    NORM --> BM25["BM25 Okapi (203 đoạn xác minh)"]
    NORM -.->|"FAISS_ACTIVE=False (Fallback)"| FAISS["FAISS IndexFlatIP"]
    BM25 --> RERANK["Multi-Criteria Reranker & Lọc nguồn"]
    FAISS -.-> RERANK
    RERANK --> GUARD["Answerability & Semantic Guard"]
    GUARD -->|"THIEU_CAN_CU"| REFUSE["Từ chối an toàn (0 trích dẫn)"]
    GUARD -->|"DA_TRA_LOI"| GEN["BoSinhTemplateCoBan (4 phần + trích dẫn)"]
    GEN -.->|"BAT_LLM=False"| GEM["Gemini Adapter + Rate Limiter"]
    API --> PG[("PostgreSQL 16 (utt_csdl_postgres)")]
```

---

## 2. THIẾT KẾ CSDL POSTGRESQL (ĐỐI CHIẾU `backend/ung_dung/mo_hinh/csdl.py`)

`csdl.py` khởi đầu với **16 bảng lõi 3NF (STEP 2)** và được mở rộng thêm **13 bảng** ở STEP 4.6 (cá nhân hóa đối tượng/chủ đề) và STEP 4.8 (kho Q&A chuẩn), tổng cộng **29 bảng ORM thực tế**:

| Nhóm | Tên bảng (`__tablename__`) | Chức năng | Khóa chính (PK) | Khóa ngoại (FK) & Ràng buộc chính |
|---|---|---|---|---|
| **1. Người dùng** | `nguoi_dung` | Tài khoản người dùng & cán bộ | `ma_nguoi_dung` (UUID) | `ten_dang_nhap` UNIQUE, `email` UNIQUE |
| **1. Người dùng** | `vai_tro` | Danh mục vai trò JWT (`QUAN_TRI_VIEN`, `CAN_BO_DAO_TAO`, `SINH_VIEN`) | `ma_vai_tro` (INT) | `ten_vai_tro` UNIQUE |
| **1. Người dùng** | `vai_tro_nguoi_dung` | Liên kết N-N người dùng – vai trò | `(ma_nguoi_dung, ma_vai_tro)` | FK `nguoi_dung` (CASCADE), FK `vai_tro` (CASCADE) |
| **2. Tài liệu** | `tai_lieu` | Hồ sơ tài liệu logic & cờ bảo mật | `ma_tai_lieu` (UUID) | `so_hieu` UNIQUE, FK `nguoi_tao_id -> nguoi_dung`, `la_thu_nghiem`, `pham_vi_truy_cap` |
| **2. Tài liệu** | `phien_ban_tai_lieu` | Phiên bản hiệu lực văn bản | `ma_phien_ban` (UUID) | FK `tai_lieu_id -> tai_lieu` (RESTRICT), FK tự tham chiếu `phien_ban_thay_the_id`, UNIQUE `(tai_lieu_id, nhan_phien_ban)` |
| **2. Tài liệu** | `tep_tai_lieu` | Tệp PDF/DOCX vật lý & mã băm | `ma_tep` (UUID) | FK `phien_ban_id` (CASCADE, UNIQUE), `ma_bam_sha256` UNIQUE |
| **2. Tài liệu** | `tac_vu_xu_ly` | Tiến trình trích xuất/chunking | `ma_tac_vu` (UUID) | FK `phien_ban_id -> phien_ban_tai_lieu` (CASCADE) |
| **2. Tài liệu** | `trang_tai_lieu` | Văn bản thô theo số trang | `ma_trang` (UUID) | FK `phien_ban_id -> phien_ban_tai_lieu` (CASCADE) |
| **2. Tài liệu** | `doan_tai_lieu` | Phân đoạn RAG & chỉ mục | `ma_doan` (UUID) | FK `phien_ban_id` (CASCADE), FK `trang_id -> trang_tai_lieu` (SET NULL), `faiss_id` UNIQUE |
| **2. Tài liệu** | `sieu_du_lieu_tai_lieu` | Siêu dữ liệu cặp khóa–giá trị | `ma_sieu_du_lieu` (UUID) | FK `phien_ban_id -> phien_ban_tai_lieu` (CASCADE) |
| **2. Tài liệu** | `tu_dien_thuat_ngu` | Từ viết tắt học vụ UTT | `ma_thuat_ngu` (UUID) | `tu_viet_tat` UNIQUE |
| **2.5 Cá nhân hóa** | `doi_tuong_nguoi_dung` | Danh mục 7 nhóm đối tượng | `ma_doi_tuong` (VARCHAR 50) | PK `ma_doi_tuong` |
| **2.5 Cá nhân hóa** | `chu_de_tai_lieu` | Danh mục chủ đề nghiệp vụ | `ma_chu_de` (VARCHAR 50) | PK `ma_chu_de` |
| **2.5 Cá nhân hóa** | `tai_lieu_doi_tuong` | Liên kết N-N tài liệu – đối tượng | `(ma_tai_lieu, ma_doi_tuong)` | FK `tai_lieu` (CASCADE), FK `doi_tuong_nguoi_dung` (CASCADE) |
| **2.5 Cá nhân hóa** | `tai_lieu_chu_de` | Liên kết N-N tài liệu – chủ đề | `(ma_tai_lieu, ma_chu_de)` | FK `tai_lieu` (CASCADE), FK `chu_de_tai_lieu` (CASCADE) |
| **3. Hội thoại** | `phien_hoi_thoai` | Phiên trò chuyện người dùng | `ma_phien` (UUID) | `khoa_phien` UNIQUE, FK `nguoi_dung_id -> nguoi_dung` (SET NULL) |
| **3. Hội thoại** | `tin_nhan` | Từng lượt hỏi/đáp & trạng thái | `ma_tin_nhan` (UUID) | FK `phien_id -> phien_hoi_thoai` (CASCADE) |
| **3. Hội thoại** | `trich_dan_tin_nhan` | Trích dẫn nguồn cho câu trả lời | `ma_trich_dan` (UUID) | FK `tin_nhan_id` (CASCADE), FK `doan_id -> doan_tai_lieu` (RESTRICT) |
| **4. Đánh giá** | `danh_gia_phan_hoi` | Phản hồi Like/Dislike | `ma_danh_gia` (UUID) | FK `tin_nhan_id -> tin_nhan` (CASCADE, UNIQUE) |
| **4. Đánh giá** | `cau_hoi_kiem_thu` | Bộ câu hỏi đánh giá chuẩn | `ma_cau_hoi` (UUID) | FK `tai_lieu_dich_id -> tai_lieu` |
| **4. Đánh giá** | `ket_qua_kiem_thu` | Kết quả đo Recall/MRR/Latency | `ma_ket_qua` (UUID) | FK `cau_hoi_id -> cau_hoi_kiem_thu` (CASCADE) |
| **4. Đánh giá** | `nhat_ky_he_thong` | Nhật ký kiểm toán & bảo mật | `ma_nhat_ky` (UUID) | FK `nguoi_thuc_hien_id -> nguoi_dung` (SET NULL) |
| **4. Đánh giá** | `cau_hinh_he_thong` | Tham số cấu hình động | `khoa_cau_hinh` (VARCHAR) | PK `khoa_cau_hinh` |
| **5. Kho Q&A** | `kho_hoi_dap` | Kho cặp Q&A chính thức UTT | `ma_qa` (UUID) | `trang_thai_xac_minh`, `trang_thai_hieu_luc`, `pham_vi_truy_cap`, `la_thu_nghiem` |
| **5. Kho Q&A** | `bien_the_cau_hoi` | Biến thể câu hỏi (viết tắt, không dấu) | `ma_bien_the` (UUID) | FK `qa_id -> kho_hoi_dap` (CASCADE) |
| **5. Kho Q&A** | `hoi_dap_nguon` | Liên kết Q&A với tài liệu/đoạn | `ma_lien_ket` (UUID) | FK `qa_id` (CASCADE), FK `tai_lieu_id`, `phien_ban_id`, `doan_id` (SET NULL) |
| **5. Kho Q&A** | `hoi_dap_doi_tuong` | Liên kết N-N Q&A – đối tượng | `(qa_id, ma_doi_tuong)` | FK `qa_id -> kho_hoi_dap` (CASCADE) |
| **5. Kho Q&A** | `hoi_dap_chu_de` | Liên kết N-N Q&A – chủ đề | `(qa_id, ma_chu_de)` | FK `qa_id -> kho_hoi_dap` (CASCADE) |
| **5. Kho Q&A** | `lich_su_cap_nhat_hoi_dap` | Lịch sử chỉnh sửa cặp Q&A | `ma_lich_su` (UUID) | FK `qa_id -> kho_hoi_dap` (CASCADE) |

### Sơ đồ quan hệ thực thể cốt lõi (ERD)

```mermaid
erDiagram
    nguoi_dung ||--o{ vai_tro_nguoi_dung : "co"
    vai_tro ||--o{ vai_tro_nguoi_dung : "gan_cho"
    tai_lieu ||--o{ phien_ban_tai_lieu : "gom"
    phien_ban_tai_lieu ||--o| tep_tai_lieu : "luu_tep"
    phien_ban_tai_lieu ||--o{ trang_tai_lieu : "chua"
    phien_ban_tai_lieu ||--o{ doan_tai_lieu : "bam_thanh"
    trang_tai_lieu ||--o{ doan_tai_lieu : "chua"
    phien_hoi_thoai ||--o{ tin_nhan : "gom"
    tin_nhan ||--o{ trich_dan_tin_nhan : "trich_dan"
    doan_tai_lieu ||--o{ trich_dan_tin_nhan : "la_nguon"
    tin_nhan ||--o| danh_gia_phan_hoi : "duoc_danh_gia"
    kho_hoi_dap ||--o{ bien_the_cau_hoi : "co_bien_the"
    kho_hoi_dap ||--o{ hoi_dap_nguon : "tham_chieu"
```

---

## 3. CHUẨN HÓA 7 NHÓM ĐỐI TƯỢNG VÀ PHÂN QUYỀN JWT

### 3.1. Danh mục chính xác 7 nhóm `doi_tuong` (Cá nhân hóa — khớp Frontend & `bo_sinh.py`)
1. `HOC_SINH_THPT` (Học sinh THPT)
2. `THI_SINH` (Thí sinh dự tuyển)
3. `SINH_VIEN` (Sinh viên UTT)
4. `PHU_HUYNH` (Phụ huynh)
5. `GIANG_VIEN` (Giảng viên)
6. `CAN_BO` (Cán bộ)
7. `KHAC` (Đối tượng khác)

### 3.2. Phân biệt rạch ròi `doi_tuong` vs Vai trò JWT (RBAC)
- **`doi_tuong`** (chọn từ giao diện React `BieuMauChaoMung.tsx` / `ManHinhTroChuyen.tsx`): **chỉ dùng để cá nhân hóa** lời mở đầu, ngữ điệu và gợi ý ngữ cảnh câu hỏi. **Không cấp quyền truy cập tài liệu nội bộ.**
- **Vai trò JWT** (`vai_tro`: `QUAN_TRI_VIEN`, `CAN_BO_DAO_TAO`, `SINH_VIEN`): **dùng để phân quyền RBAC** ở tầng API (`dieu_tuyen.py`). Khách công khai hoặc client tự gửi `doi_tuong="CAN_BO"` không có JWT hợp lệ vẫn chỉ nhận phạm vi `["CONG_KHAI"]` (`TC_SEC_03 PASS`).

---

## 4. DANH MỤC API ENDPOINTS CHÍNH (`backend/ung_dung/api/v1/dieu_tuyen.py`)

- **Kiểm tra hệ thống:** `GET /api/v1/kiem-tra`, `GET /api/v1/kiem-tra/co-so-du-lieu`, `GET /api/v1/kiem-tra/llm`
- **Xác thực:** `POST /api/v1/xac-thuc/dang-nhap`
- **Cá nhân hóa:** `GET /api/v1/doi-tuong`, `GET /api/v1/chu-de`, `GET /api/v1/thong-ke/doi-tuong`
- **Quản lý tài liệu & phiên bản:** `GET /api/v1/tai-lieu`, `POST /api/v1/tai-lieu`, `POST /api/v1/tai-lieu/tai-len`, `GET /api/v1/tai-lieu/{ma_tai_lieu}/noi-dung-trich-xuat`, `PUT /api/v1/tai-lieu/{ma_tai_lieu}`, `PATCH /api/v1/tai-lieu/phien-ban/{ma_phien_ban}/hieu-luc`
- **Hội thoại, RAG & Tìm kiếm:** `POST /api/v1/phien-hoi-thoai`, `POST /api/v1/cau-hoi`, `POST /api/v1/tim-kiem`, `POST /api/v1/chi-muc/dong-bo`, `POST /api/v1/danh-gia`
- **Quản trị kho Q&A:** `GET/POST /api/v1/quan-tri/hoi-dap`, `GET/PUT/DELETE /api/v1/quan-tri/hoi-dap/{ma_qa}`, `POST /api/v1/quan-tri/hoi-dap/{ma_qa}/bien-the`


---

## 5. MỞ RỘNG TÍNH NĂNG LIVE CHAT CÁN BỘ TƯ VẤN (CẬP NHẬT 02/12/2026)

### 5.1. Kiến trúc & Phân hệ Mới
- **Backend**: Router `/api/v1/live-chat` ([live_chat.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/api/v1/live_chat.py)) và Hub WebSocket đa worker ([trung_tam_ws.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/live_chat/trung_tam_ws.py)) dùng PostgreSQL `LISTEN/NOTIFY` (`utt_live_chat_events`) trên luồng nền `threading.Thread` (tương thích Windows `ProactorEventLoop` và Linux), tự báo `DEGRADED_SINGLE_WORKER` khi mất kết nối listener.
- **Frontend**:
  - Widget Sinh viên ([ManHinhTroChuyen.tsx](file:///d:/UTT%20%20CHATBOX/frontend/src/thanh_phan/tro_ly_ao/ManHinhTroChuyen.tsx), [HopThoaiTroLyAo.tsx](file:///d:/UTT%20%20CHATBOX/frontend/src/thanh_phan/tro_ly_ao/HopThoaiTroLyAo.tsx)): Nút **"Gặp cán bộ tư vấn"**, ngắt auto-reply AI khi đang Live Chat, đồng bộ WS + polling dự phòng 8s, khôi phục phiên qua `localStorage` (`utt_live_chat_session_v1`).
  - Dashboard Cán bộ `/can-bo` & `/can-bo/login` ([BangDieuKhienCanBo.tsx](file:///d:/UTT%20%20CHATBOX/frontend/src/trang/BangDieuKhienCanBo.tsx)): Đăng nhập JWT thực (không hardcode mật khẩu), 4 tab (`Tổng quan`, `Live Chat`, `Quản lý Tickets`, `Kho Tài liệu` tái sử dụng `<QuanLyTaiLieu />`), hỗ trợ Desktop & Mobile.

### 5.2. Trạng thái Schema CSDL (33 Bảng Staging vs 29 Bảng Gốc)
- **Môi trường chưa migrate / production hiện tại**: Giữ nguyên **29 bảng** ORM ban đầu.
- **Môi trường PostgreSQL 16.16 Staging** (sau khi áp dụng [002_live_chat_additive.sql](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/co_so_du_lieu/migrations/002_live_chat_additive.sql)): **33 bảng**, bổ sung **4 bảng**:
  1. `phien_ho_tro_truc_tiep` (`PhienHoTroTrucTiep`)
  2. `tin_nhan_ho_tro` (`TinNhanHoTro`, kèm ràng buộc `uq_livechat_client_msg` chống trùng `client_msg_id`)
  3. `ticket_ho_tro` (`TicketHoTro`)
  4. `trang_thai_can_bo` (`TrangThaiCanBo`)

### 5.3. Danh mục REST API & WebSocket Live Chat (`/api/v1/live-chat`)
- **Sinh viên / Công khai**: `GET /trang-thai-can-bo`, `POST /phien`, `GET /phien/{ma_phien}`, `POST /phien/{ma_phien}/tin-nhan`, `POST /phien/{ma_phien}/dong`
- **Cán bộ / Quản trị (JWT RBAC)**: `POST /can-bo/heartbeat`, `GET /quan-tri/tong-quan`, `GET /quan-tri/phien`, `POST /quan-tri/phien/{ma_phien}/tiep-nhan` (tiếp nhận nguyên tử `rowcount == 1`, trả `409` nếu tranh chấp), `GET /quan-tri/tickets`, `PATCH /quan-tri/tickets/{ma_ticket}`
- **WebSocket**: `WS /ws/phien/{ma_phien}`, `WS /ws/quan-tri`

### 5.4. Bảo mật, Chống spam & Toàn vẹn Dữ liệu
- **WebSocket `AUTH` frame & Origin check**: Chặn `?token=` trên URL (`4401`), kiểm tra `Origin` (`4403`), xác thực qua khung `{"loai": "AUTH", "token": "..."}`, không tin `role` client gửi, xác thực lại JWT cán bộ trên mỗi tin nhắn WS.
- **Xác thực khách & Chống spam phân tán**: `X-LiveChat-Token` băm SHA-256 (`xac_minh_session_token`); chống spam giới hạn `10 tin / 10 giây` kết hợp sliding window và truy vấn PostgreSQL dùng chung giữa các worker (`429`); làm sạch XSS (`lam_sach_van_ban_live_chat`).
