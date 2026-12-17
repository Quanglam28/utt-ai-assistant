# 13. QUY CHUẨN LẬP TRÌNH VÀ VIỆT HÓA TOÀN BỘ MÃ NGUỒN
## (VIETNAMESE CODING CONVENTIONS & NAMING SPECIFICATION)

| Thuộc tính | Nội dung |
|---|---|
| **Dự án** | UTT AI Assistant – Trợ lý thông minh hỗ trợ hỏi đáp quy định và dịch vụ sinh viên UTT |
| **Giai đoạn** | **STEP 2: Thiết kế Kiến trúc và Giải pháp Kỹ thuật** |
| **Phiên bản tài liệu** | 2.0 – Vietnamese Coding Standard Baseline |
| **Tác giả** | Software Architect & Technical Lead |
| **Hiệu lực thi hành** | Bắt buộc tuân thủ 100% trên toàn bộ mã nguồn, CSDL, API và thư mục từ STEP 3 |

---

## 13.1. Nguyên tắc Tổng quan về Ngôn ngữ trong Dự án

Theo chỉ đạo bắt buộc của đề tài, toàn bộ dự án **UTT AI Assistant** áp dụng triệt để quy ước lập trình bằng tiếng Việt:

1. **Định danh trong mã nguồn (Identifiers):** Sử dụng **tiếng Việt không dấu**:
   - Tên biến, tên tham số: `snake_case` (ví dụ: `ma_tai_lieu`, `danh_sach_doan`, `cau_hoi_nguoi_dung`).
   - Tên hàm, tên phương thức: `snake_case` (ví dụ: `tim_kiem_tai_lieu()`, `trich_xuat_van_ban()`, `tao_vector_nhung()`).
   - Tên lớp (Classes), Tên giao diện (Interfaces/Types): `PascalCase` (ví dụ: `QuanLyTaiLieu`, `BoTruyXuatLai`, `PhienHoiThoai`, `ThongTinTrichDan`).
   - Tên hằng số (Constants): `UPPER_SNAKE_CASE` (ví dụ: `NGUONG_TIN_CAY_MAC_DINH`, `DO_DAI_DOAN_TOI_DA`).
   - Tên module, tệp mã nguồn Python/TypeScript: `snake_case` hoặc `kebab-case` (ví dụ: `truy_xuat_lai.py`, `dich_vu_tai_lieu.py`, `khung-tro-chuyen.tsx`).
   - Tên bảng và tên cột CSDL: `snake_case` tiếng Việt không dấu (ví dụ: `tai_lieu`, `phien_ban_tai_lieu`, `doan_tai_lieu`).
   - Tên endpoint API và trường dữ liệu JSON: `kebab-case` cho URL và `snake_case` cho JSON body (ví dụ: `/api/v1/tai-lieu`, `noi_dung_cau_tra_loi`).
2. **Chú thích mã nguồn (Comments & Docstrings):** Viết bằng **tiếng Việt có dấu**, rõ ràng, sư phạm, giải thích mục đích nghiệp vụ và logic xử lý.
3. **Giao diện Người dùng (UI) & Thông báo:** 100% bằng **tiếng Việt có dấu** chuẩn mực theo văn phong học vụ UTT.
4. **Thông báo lỗi (Error Messages):** 100% bằng **tiếng Việt có dấu**, nêu rõ nguyên nhân và hướng dẫn khắc phục.
5. **Ngoại lệ kỹ thuật bắt buộc giữ nguyên:**
   - Từ khóa ngôn ngữ lập trình: `def`, `class`, `import`, `from`, `return`, `async`, `await`, `if`, `else`, `try`, `except`, `type`, `interface`, `export`, `const`.
   - Tên framework, thư viện: `FastAPI`, `React`, `PostgreSQL`, `SQLAlchemy`, `FAISS`, `BM25`, `CrossEncoder`, `pypdf`, `python-docx`, `Vite`, `Tailwind CSS`, `Docker`, `Pytest`.
   - Tên phương thức/thuộc tính của thư viện bên ngoài: `app.get()`, `faiss.IndexFlatIP()`, `db.execute()`, `client.chat.completions.create()`.
   - Các giao thức và chuẩn kỹ thuật: HTTP Headers (`Content-Type`, `Authorization`), HTTP Methods (`GET`, `POST`), HTTP Status Codes.

---

## 13.2. Bảng Từ điển Đối chiếu Thuật ngữ Kỹ thuật Chuẩn hóa (Bilingual Mapping)

| Thuật ngữ Tiếng Anh | Tiếng Việt không dấu (Trong Mã nguồn) | Tiếng Việt có dấu (Chú thích / Giao diện) |
|---|---|---|
| `document` | `tai_lieu` | Tài liệu, văn bản quy chế |
| `document_version` | `phien_ban_tai_lieu` | Phiên bản văn bản |
| `file` / `document_file` | `tep_tin` / `tep_tai_lieu` | Tệp tin đính kèm |
| `processing_job` | `tac_vu_xu_ly` | Tác vụ xử lý nạp liệu ngầm |
| `page` | `trang_tai_lieu` | Trang văn bản vật lý (PDF) |
| `chunk` | `doan_tai_lieu` | Phân đoạn văn bản quy chế |
| `metadata` | `sieu_du_lieu` | Siêu dữ liệu văn bản |
| `glossary` / `abbreviation` | `tu_dien_thuat_ngu` / `tu_viet_tat` | Từ điển thuật ngữ / từ viết tắt |
| `user` | `nguoi_dung` | Người dùng, quản trị viên |
| `role` | `vai_tro` | Vai trò, quyền hạn |
| `chat_session` | `phien_hoi_thoai` | Phiên hội thoại |
| `chat_message` | `tin_nhan` | Tin nhắn hỏi đáp |
| `citation` | `trich_dan` | Trích dẫn nguồn căn cứ |
| `feedback` | `danh_gia_phan_hoi` | Đánh giá câu trả lời (Thumbs Up/Down) |
| `evaluation_question` | `cau_hoi_kiem_thu` | Câu hỏi kiểm thử benchmark |
| `evaluation_result` | `ket_qua_kiem_thu` | Kết quả đo lường benchmark |
| `audit_log` | `nhat_ky_kiem_toan` | Nhật ký hệ thống |
| `system_setting` | `cau_hinh_he_thong` | Cấu hình tham số hệ thống |
| `retrieval` / `search` | `truy_xuat` / `tim_kiem` | Truy xuất, tìm kiếm thông tin |
| `hybrid_search` | `tim_kiem_lai` | Tìm kiếm lai (BM25 + Vector) |
| `rerank` / `reranker` | `tai_xep_hang` / `bo_tai_xep_hang` | Tái xếp hạng ứng viên |
| `embedding` | `vector_nhung` | Vector nhúng ngữ nghĩa |
| `generator` | `bo_sinh_cau_tra_loi` | Bộ sinh câu trả lời RAG |
| `abstention` / `safe_refusal` | `tu_choi_an_toan` | Từ chối trả lời khi thiếu căn cứ |
| `confidence_threshold` | `nguong_tin_cay` | Ngưỡng tin cậy liên quan |

---

## 13.3. Chuẩn hóa Cơ sở Dữ liệu PostgreSQL Tiếng Việt

Toàn bộ 16 bảng dữ liệu đã thiết kế ở `03-database-design.md` được chuyển đổi sang tên bảng và tên cột tiếng Việt không dấu:

### Bảng Ánh xạ 16 Bảng Cơ sở Dữ liệu

| Tên bảng cũ (Tiếng Anh) | Tên bảng mới (Tiếng Việt không dấu) | Ý nghĩa nghiệp vụ |
|---|---|---|
| `users` | `nguoi_dung` | Tài khoản quản trị viên và cán bộ |
| `roles` | `vai_tro` | Danh mục vai trò quyền hạn |
| `user_roles` | `vai_tro_nguoi_dung` | Bảng liên kết người dùng và vai trò |
| `documents` | `tai_lieu` | Hồ sơ văn bản quy chế logic |
| `document_versions` | `phien_ban_tai_lieu` | Các phiên bản ban hành của văn bản |
| `document_files` | `tep_tai_lieu` | Tệp PDF/DOCX vật lý lưu trữ |
| `document_processing_jobs` | `tac_vu_xu_ly` | Theo dõi tiến trình nạp tệp chạy ngầm |
| `document_pages` | `trang_tai_lieu` | Văn bản thô theo số trang PDF vật lý |
| `document_chunks` | `doan_tai_lieu` | Các phân đoạn văn bản băm ngữ nghĩa |
| `document_metadata` | `sieu_du_lieu_tai_lieu` | Cặp khóa-giá trị siêu dữ liệu pháp lý |
| `document_glossary` | `tu_dien_thuat_ngu` | Từ điển thuật ngữ và từ viết tắt UTT |
| `chat_sessions` | `phien_hoi_thoai` | Phiên làm việc của sinh viên |
| `chat_messages` | `tin_nhan` | Lịch sử các câu hỏi và câu trả lời |
| `message_citations` | `trich_dan_tin_nhan` | Liên kết câu trả lời với đoạn văn bản căn cứ |
| `feedback` | `danh_gia_phan_hoi` | Đánh giá độ hữu ích của sinh viên |
| `evaluation_questions` | `cau_hoi_kiem_thu` | Bộ 100–150 câu hỏi benchmark chuẩn |
| `evaluation_results` | `ket_qua_kiem_thu` | Kết quả đo lường Recall, MRR, độ trễ |
| `audit_logs` | `nhat_ky_he_thong` | Nhật ký thao tác quản trị và an toàn |
| `system_settings` | `cau_hinh_he_thong` | Tham số cấu hình ngưỡng, model |

---

### Chi tiết các Cột CSDL Tiếng Việt trên Bảng Cốt lõi

#### 1. Bảng `tai_lieu` (Hồ sơ Văn bản)
```sql
CREATE TABLE tai_lieu (
    ma_tai_lieu UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tieu_de VARCHAR(255) NOT NULL,
    so_hieu VARCHAR(100) UNIQUE NOT NULL,
    don_vi_ban_hanh VARCHAR(100) NOT NULL,
    pham_vi_ap_dung TEXT,
    da_xoa BOOLEAN DEFAULT FALSE NOT NULL,
    nguoi_tao_id UUID REFERENCES nguoi_dung(ma_nguoi_dung),
    thoi_gian_tao TIMESTAMPTZ DEFAULT NOW() NOT NULL
);
```

#### 2. Bảng `phien_ban_tai_lieu` (Phiên bản Văn bản)
```sql
CREATE TABLE phien_ban_tai_lieu (
    ma_phien_ban UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tai_lieu_id UUID NOT NULL REFERENCES tai_lieu(ma_tai_lieu) ON DELETE RESTRICT,
    nhan_phien_ban VARCHAR(30) NOT NULL,
    ngay_ban_hanh DATE NOT NULL,
    ngay_hieu_luc DATE,
    ngay_het_hieu_luc DATE,
    trang_thai_hieu_luc VARCHAR(30) NOT NULL, -- VERIFIED_ACTIVE, UNKNOWN, CONFLICTING, VERIFIED_INACTIVE
    trang_thai_xu_ly VARCHAR(30) DEFAULT 'DRAFT' NOT NULL, -- DRAFT, PROCESSING, READY, FAILED
    phien_ban_thay_the_id UUID REFERENCES phien_ban_tai_lieu(ma_phien_ban),
    ghi_chu TEXT,
    thoi_gian_tao TIMESTAMPTZ DEFAULT NOW() NOT NULL,
    UNIQUE (tai_lieu_id, nhan_phien_ban)
);
```

#### 3. Bảng `doan_tai_lieu` (Phân đoạn Văn bản RAG)
```sql
CREATE TABLE doan_tai_lieu (
    ma_doan UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    phien_ban_id UUID NOT NULL REFERENCES phien_ban_tai_lieu(ma_phien_ban) ON DELETE CASCADE,
    trang_id UUID REFERENCES trang_tai_lieu(ma_trang) ON DELETE SET NULL,
    thu_tu_doan INT NOT NULL,
    noi_dung TEXT NOT NULL,
    so_trang INT,
    duong_dan_tieu_de TEXT,
    so_luong_token INT NOT NULL,
    faiss_id BIGINT UNIQUE,
    thoi_gian_tao TIMESTAMPTZ DEFAULT NOW() NOT NULL
);
```

#### 4. Bảng `phien_hoi_thoai` & `tin_nhan`
```sql
CREATE TABLE phien_hoi_thoai (
    ma_phien UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    khoa_phien VARCHAR(100) UNIQUE NOT NULL,
    nguoi_dung_id UUID REFERENCES nguoi_dung(ma_nguoi_dung) ON DELETE SET NULL,
    dia_chi_ip VARCHAR(45),
    thong_tin_thiet_bi VARCHAR(255),
    thoi_gian_tao TIMESTAMPTZ DEFAULT NOW() NOT NULL,
    thoi_gian_tuong_tac_cuoi TIMESTAMPTZ DEFAULT NOW() NOT NULL
);

CREATE TABLE tin_nhan (
    ma_tin_nhan UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    phien_id UUID NOT NULL REFERENCES phien_hoi_thoai(ma_phien) ON DELETE CASCADE,
    vai_tro VARCHAR(20) NOT NULL, -- nguoi_dung, tro_ly
    noi_dung TEXT NOT NULL,
    y_dinh_truy_van VARCHAR(50),
    co_trang_thai VARCHAR(30) DEFAULT 'BINH_THUONG', -- DA_TRA_LOI, THIEU_CAN_CU, CO_MAU_THUAN, LOI_DICH_VU
    thoi_gian_xu_ly_ms FLOAT,
    tong_so_token INT,
    thoi_gian_tao TIMESTAMPTZ DEFAULT NOW() NOT NULL
);
```

#### 5. Bảng `trich_dan_tin_nhan` (Căn cứ Trích dẫn)
```sql
CREATE TABLE trich_dan_tin_nhan (
    ma_trich_dan UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tin_nhan_id UUID NOT NULL REFERENCES tin_nhan(ma_tin_nhan) ON DELETE CASCADE,
    doan_id UUID NOT NULL REFERENCES doan_tai_lieu(ma_doan) ON DELETE RESTRICT,
    so_trang INT,
    doan_trich_dan TEXT,
    diem_tuong_quan FLOAT,
    UNIQUE (tin_nhan_id, doan_id)
);
```

---

## 13.4. Chuẩn hóa Giao diện Lập trình RESTful API Tiếng Việt

Tất cả các endpoint API nội bộ của hệ thống chuyển sang URL tiếng Việt không dấu (`kebab-case`) và dữ liệu JSON tiếng Việt không dấu (`snake_case`):

### Bảng Ánh xạ Endpoint API

| Endpoint cũ (Tiếng Anh) | Endpoint mới (Tiếng Việt) | Phương thức | Mục đích |
|---|---|:---:|---|
| `/api/v1/auth/login` | `/api/v1/xac-thuc/dang-nhap` | `POST` | Đăng nhập quản trị viên, cấp Bearer Token |
| `/api/v1/auth/me` | `/api/v1/xac-thuc/thong-tin-ca-nhan` | `GET` | Xem thông tin tài khoản đang đăng nhập |
| `/api/v1/documents` | `/api/v1/tai-lieu` | `GET`, `POST` | Danh sách văn bản & Tạo hồ sơ văn bản mới |
| `/api/v1/documents/{id}` | `/api/v1/tai-lieu/{ma_tai_lieu}` | `GET`, `PUT`, `DELETE` | Chi tiết, cập nhật và xóa mềm văn bản |
| `/api/v1/ingestion/upload` | `/api/v1/nap-lieu/tai-len` | `POST` | Tải lên tệp PDF/DOCX và lưu metadata |
| `/api/v1/ingestion/jobs/{id}`| `/api/v1/nap-lieu/tac-vu/{ma_tac_vu}`| `GET` | Xem tiến độ nạp liệu chạy ngầm |
| `/api/v1/ingestion/reindex` | `/api/v1/nap-lieu/tai-lap-chi-muc` | `POST` | Kích hoạt tái lập chỉ mục BM25 và FAISS |
| `/api/v1/chat/sessions` | `/api/v1/tro-chuyen/phien` | `POST` | Khởi tạo phiên trò chuyện mới cho sinh viên |
| `/api/v1/chat/completions` | `/api/v1/tro-chuyen/hoan-thanh` | `POST` | Tiếp nhận câu hỏi, chạy RAG và trả lời có nguồn |
| `/api/v1/chat/sessions/{id}`| `/api/v1/tro-chuyen/phien/{ma_phien}`| `DELETE` | Sinh viên chủ động xóa lịch sử phiên chat |
| `/api/v1/citations/{id}` | `/api/v1/nguon-trich-dan/{ma_trich_dan}`| `GET` | Xem trước đoạn văn bản gốc và số trang |
| `/api/v1/feedback` | `/api/v1/danh-gia` | `POST` | Sinh viên đánh giá Thumbs Up / Thumbs Down |
| `/api/v1/glossary` | `/api/v1/tu-dien-thuat-ngu` | `GET`, `POST` | Quản trị danh mục từ viết tắt sinh viên UTT |
| `/api/v1/evaluation/run` | `/api/v1/danh-gia-rag/chay-benchmark`| `POST` | Chạy đo lường Recall, MRR tự động |
| `/api/v1/monitoring/health` | `/api/v1/giam-sat/trang-thai` | `GET` | Kiểm tra tình trạng hoạt động hệ thống |

---

### Mẫu Dữ liệu JSON Tiếng Việt Chuẩn hóa

#### Request hỏi đáp: `POST /api/v1/tro-chuyen/hoan-thanh`
```json
{
  "ma_phien": "7b2e8a9c-1d3f-4a5b-9c7e-8a1b2c3d4e5f",
  "cau_hoi": "Điều kiện để sinh viên được đăng ký học cải thiện điểm là gì?",
  "kem_lich_su": true
}
```

#### Response thành công có căn cứ:
```json
{
  "thanh_cong": true,
  "du_lieu": {
    "ma_tin_nhan": "c1a2b3c4-d5e6-7f8a-9b0c-1d2e3f4a5b6c",
    "vai_tro": "tro_ly",
    "co_trang_thai": "DA_TRA_LOI",
    "noi_dung_cau_tra_loi": "Theo **Quy chế đào tạo trình độ đại học của UTT**, sinh viên được phép đăng ký học cải thiện điểm với các điều kiện sau:\n\n1. Áp dụng đối với các học phần có điểm tổng kết đạt từ điểm **D** trở lên.\n2. Điểm học phần sau khi học cải thiện sẽ là điểm chính thức của học phần đó (thay thế điểm cũ).\n3. Sinh viên phải nộp học phí cho học phần đăng ký cải thiện theo đúng quy định hiện hành.",
    "danh_sach_trich_dan": [
      {
        "ma_trich_dan": "8f9e0a1b-2c3d-4e5f-6a7b-8c9d0e1f2a3b",
        "ma_doan": "9b1deb4d-3b7d-4bad-9bdd-2b0d7b3dcb6d",
        "ten_tai_lieu": "Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ",
        "so_hieu_van_ban": "1234/QĐ-ĐHCNGTVT",
        "nhan_phien_ban": "v2.0-2023",
        "don_vi_ban_hanh": "Hiệu trưởng",
        "ngay_hieu_luc": "2023-09-01",
        "so_trang": 18,
        "duong_dan_tieu_de": "Chương III > Điều 19. Đăng ký học lại và học cải thiện",
        "doan_trich_dan": "Sinh viên có điểm học phần đạt điểm D, D+, C, C+ được đăng ký học lại để cải thiện điểm trung bình chung tích lũy...",
        "diem_tuong_quan": 0.89
      }
    ],
    "thong_so_thuc_thi": {
      "thoi_gian_truy_xuat_ms": 142.5,
      "thoi_gian_tai_xep_hang_ms": 280.0,
      "thoi_gian_llm_ms": 2150.0,
      "tong_thoi_gian_ms": 2572.5,
      "so_token_tieu_thu": 680
    }
  },
  "sieu_du_lieu": {
    "ma_yeu_cau": "f81d4fae-7dec-11d0-a765-00a0c91e6bf6",
    "thoi_gian": "2026-11-12T14:35:00Z"
  }
}
```

#### Response lỗi hoặc từ chối an toàn khi thiếu căn cứ:
```json
{
  "thanh_cong": false,
  "loi": {
    "ma_loi": "THIEU_CAN_CU_XAC_THUC",
    "thong_bao": "Rất tiếc, kho văn bản quy chế hiện tại của UTT chưa có thông tin quy định cụ thể về câu hỏi của bạn.",
    "chi_tiet": [
      {
        "truong_du_lieu": "cau_hoi",
        "van_de": "Điểm tương quan cao nhất 0.21 thấp hơn ngưỡng tin cậy 0.35"
      }
    ],
    "ma_yeu_cau": "f81d4fae-7dec-11d0-a765-00a0c91e6bf6",
    "thoi_gian": "2026-11-12T14:35:00Z"
  }
}
```

---

## 13.5. Cấu trúc Thư mục Dự án Việt hóa (Directory Structure)

Toàn bộ cây thư mục mã nguồn Backend và Frontend từ STEP 3 sẽ được tổ chức bằng tiếng Việt không dấu:

```
backend/
├── ung_dung/                      # Application root (app)
│   ├── giao_dien_api/             # API Routers & Controllers (api)
│   │   ├── phien_ban_1/           # API v1 routers
│   │   │   ├── xac_thuc.py        # Authentication router
│   │   │   ├── tro_chuyen.py      # Chat & completions router
│   │   │   ├── tai_lieu.py        # Document management router
│   │   │   ├── nap_lieu.py        # Ingestion & reindex router
│   │   │   ├── danh_gia.py        # Feedback & benchmark router
│   │   │   └── giam_sat.py        # Monitoring & health router
│   │   └── phu_thuoc.py           # FastAPI Dependencies (deps)
│   ├── loi_he_thong/              # Core configs, security, exceptions (core)
│   │   ├── cau_hinh.py            # Pydantic Settings
│   │   ├── bao_mat.py             # Password hash, JWT token
│   │   └── ngoai_le.py            # Custom exceptions & handlers
│   ├── mo_hinh_du_lieu/           # SQLAlchemy ORM Models (models)
│   │   ├── nguoi_dung.py
│   │   ├── tai_lieu.py
│   │   ├── doan_tai_lieu.py
│   │   ├── phien_hoi_thoai.py
│   │   └── danh_gia.py
│   ├── khuon_du_lieu/             # Pydantic Schemas / DTOs (schemas)
│   │   ├── tai_lieu_schema.py
│   │   ├── tro_chuyen_schema.py
│   │   └── xac_thuc_schema.py
│   ├── dich_vu/                   # Business Services
│   │   ├── dich_vu_tai_lieu.py
│   │   ├── dich_vu_tro_chuyen.py
│   │   └── dich_vu_danh_gia.py
│   ├── dong_chay_rag/             # AI & RAG Pipeline (rag)
│   │   ├── nap_tri_thuc/          # Ingestion: Parser pypdf/docx, Cleaner, Chunker
│   │   │   ├── trinh_doc_pdf.py
│   │   │   ├── trinh_doc_docx.py
│   │   │   ├── lam_sach_van_ban.py
│   │   │   └── phan_doan_ngu_nghia.py
│   │   ├── truy_xuat/             # Retrieval: BM25, E5, FAISS, RRF, Reranker
│   │   │   ├── tim_kiem_bm25.py
│   │   │   ├── tim_kiem_vector.py
│   │   │   ├── hop_nhat_lai.py
│   │   │   └── tai_xep_hang.py
│   │   └── sinh_cau_tra_loi/      # Generation: Prompt, LLM Client, Guardrails
│   │       ├── tao_ngu_canh_prompt.py
│   │       ├── may_khach_llm.py
│   │       └── kiem_dinh_trich_dan.py
│   └── co_so_du_lieu/             # Database connection & session (db)
│       ├── ket_noi.py
│       └── co_so.py
├── kiem_thu/                      # Test suite (tests)
│   ├── don_vi/                    # Unit tests
│   ├── tich_hop/                  # Integration tests
│   └── benchmark/                 # RAG Benchmark 100-150 câu
└── luu_tru/                       # Persistent Storage
    ├── kho_tep_goc/               # Raw PDF/DOCX vault
    └── chi_muc/                   # Serialized FAISS & BM25 indices
```

Frontend cũng tuân thủ cấu trúc component tiếng Việt không dấu:
```
frontend/
├── src/
│   ├── thanh_phan/                # UI Components (components)
│   │   ├── cong_thong_tin/        # UTT Portal components (Header, Banner, News, Footer)
│   │   │   ├── dau_trang.tsx
│   │   │   ├── thanh_dieu_huong.tsx
│   │   │   ├── tin_tuc_hoc_vu.tsx
│   │   │   └── chan_trang.tsx
│   │   ├── tro_ly_ao/             # Floating Chatbot Widget components
│   │   │   ├── nut_khoi_chay.tsx   # Floating launcher button
│   │   │   ├── cua_so_chat.tsx    # Main chat window
│   │   │   ├── bong_bong_tin_nhan.tsx
│   │   │   ├── cau_hoi_goi_y.tsx   # Quick prompts
│   │   │   ├── the_trich_dan.tsx  # Citation card
│   │   │   └── xem_truoc_nguon.tsx# Source preview modal/popover
│   │   └── quan_tri/              # Admin components
│   │       ├── bang_tai_lieu.tsx
│   │       ├── tai_len_van_ban.tsx
│   │       └── giam_sat_tien_trinh.tsx
│   ├── dich_vu_api/               # Axios API clients (api)
│   │   ├── api_tro_chuyen.ts
│   │   └── api_tai_lieu.ts
│   ├── kieu_du_lieu/              # TypeScript Types / Interfaces (types)
│   │   ├── kieu_tai_lieu.ts
│   │   └── kieu_tro_chuyen.ts
│   └── tien_ich/                  # Utility helpers
```

---

## 13.6. Xử lý Ranh giới Thư viện Bên ngoài (Adapter Pattern at Boundaries)

Khi tương tác với các thư viện bên thứ ba (như gọi API của OpenAI, nạp FAISS, hoặc nhận sự kiện từ React), hệ thống áp dụng mẫu thiết kế **Adapter (Bộ chuyển đổi)** tại ranh giới tích hợp:

```python
# Ví dụ mẫu: backend/ung_dung/dong_chay_rag/sinh_cau_tra_loi/may_khach_llm.py

# Ranh giới ngoài: Thư viện OpenAI yêu cầu tham số tiếng Anh
phan_hoi_llm = await self.openai_client.chat.completions.create(
    model="gpt-4o-mini",
    temperature=0.1,
    response_format={"type": "json_object"},
    messages=[
        {"role": "system", "content": chi_thi_he_thong},
        {"role": "user", "content": prompt_ngu_canh}
    ]
)

# Chuyển đổi ngay lập tức sang định dạng nội bộ Tiếng Việt không dấu:
ket_qua_json = json.loads(phan_hoi_llm.choices[0].message.content)

return KetQuaSinhCauTraLoi(
    noi_dung_cau_tra_loi=ket_qua_json.get("answer_markdown", ""),
    danh_sach_ma_doan_trich_dan=ket_qua_json.get("citation_chunk_ids", []),
    co_tin_cay=ket_qua_json.get("is_confident", True),
    co_mau_thuan=ket_qua_json.get("has_conflicting_info", False)
)
```

---

## 13.7. Bảng Kiểm soát Chất lượng Việt hóa (QA Checklist)

Trước khi nghiệm thu bất kỳ chức năng nào từ STEP 3 trở đi, nhóm bắt buộc phải đối chiếu danh sách kiểm tra sau:

- [ ] **Tên biến, hàm, lớp:** Sử dụng 100% tiếng Việt không dấu (snake_case cho hàm/biến, PascalCase cho lớp).
- [ ] **Tên tệp, module, thư mục:** Sử dụng 100% tiếng Việt không dấu, không có khoảng trắng hoặc ký tự đặc biệt.
- [ ] **Tên bảng và cột CSDL:** Sử dụng 100% tiếng Việt không dấu, khớp đúng với định nghĩa tại tài liệu này.
- [ ] **Endpoint API và JSON:** Sử dụng URL tiếng Việt không dấu (`kebab-case`) và trường JSON tiếng Việt không dấu (`snake_case`).
- [ ] **Chú thích mã nguồn (Comments):** Viết bằng tiếng Việt có dấu chuẩn mực, rõ ràng, không viết tắt cẩu thả.
- [ ] **Giao diện người dùng (UI):** 100% văn bản hiển thị trên màn hình là tiếng Việt có dấu chuẩn nhận diện UTT.
- [ ] **Thông báo lỗi:** Toàn bộ thông báo lỗi trả về cho người dùng hoặc ghi log đều bằng tiếng Việt có dấu.
- [ ] **Kiểm soát ranh giới thư viện:** Các phương thức bên ngoài (như FAISS, Pydantic, SQLAlchemy) được bọc trong các lớp Adapter tiếng Việt.
