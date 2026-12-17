# 02. CẤU TRÚC MÃ NGUỒN VÀ QUY TẮC VIỆT HÓA
## DỰ ÁN UTT AI ASSISTANT (ĐỀ TÀI 04)

| Thuộc tính | Nội dung |
|---|---|
| **Dự án** | UTT AI Assistant – Trợ lý thông minh hỏi đáp quy chế đào tạo & dịch vụ sinh viên UTT |
| **Giai đoạn** | **STEP 3: Xây dựng Nền tảng và Triển khai Mã nguồn** |
| **Quy ước mã nguồn** | **100% tiếng Việt không dấu (mã định danh), tiếng Việt có dấu (chú thích, thông báo, giao diện)** |

---

## 1. Cấu trúc Cây Thư mục Dự án

```
UTT-AI-ASSISTANT/
├── .env.example                     # Mẫu biến môi trường Docker & Backend
├── .env                             # Cấu hình môi trường cục bộ (không commit)
├── .gitignore                       # Danh sách loại trừ commit Git
├── docker-compose.yml               # File điều phối 3 dịch vụ Docker (db, backend, frontend)
├── README.md                        # Hướng dẫn tổng quan khởi chạy dự án
│
├── backend/                         # Dịch vụ Backend Python + FastAPI
│   ├── Dockerfile                   # Dockerfile đóng gói backend Python 3.11
│   ├── .dockerignore                # Bỏ qua tệp rác khi build image
│   ├── requirements.txt             # Danh sách thư viện Python
│   ├── alembic.ini                  # Cấu hình di chuyển dữ liệu Alembic
│   ├── di_chuyen_du_lieu/           # Thư mục chứa các bản ghi migrations
│   │   ├── env.py
│   │   └── versions/
│   │       └── 001_khoi_tao_csdl.py # Bản di chuyển 16 bảng CSDL tiếng Việt
│   ├── kiem_thu/                    # Bộ kiểm thử tự động pytest
│   │   └── kiem_thu_don_vi.py
│   └── ung_dung/                    # Toàn bộ mã nguồn nghiệp vụ chính
│       ├── chinh.py                 # Điểm khởi chạy ứng dụng FastAPI
│       ├── cau_hinh/                # Cấu hình Pydantic Settings
│       │   └── cai_dat.py
│       ├── co_so_du_lieu/           # Kết nối ORM SQLAlchemy
│       │   └── ket_noi.py
│       ├── mo_hinh/                 # Định nghĩa 16 bảng ORM tiếng Việt
│       │   └── csdl.py
│       ├── luoc_do/                 # Lược đồ Pydantic kiểm tra dữ liệu
│       │   └── khuon_mau.py
│       ├── api/v1/                  # Định tuyến RESTful API V1
│       │   └── dieu_tuyen.py
│       ├── xu_ly_tai_lieu/          # Trích xuất PDF và DOCX
│       │   └── trich_xuat.py
│       ├── chia_doan/               # Băm đoạn văn bản quy chế
│       │   └── bo_chia_doan.py
│       ├── tim_kiem/                # Tìm kiếm BM25 và Hybrid RRF
│       │   └── bo_tim_kiem.py
│       ├── tao_cau_tra_loi/         # RAG Generator & kiểm tra căn cứ
│       │   └── bo_sinh.py
│       └── tien_ich/                # Từ điển viết tắt học vụ UTT
│           └── tu_dien.py
│
├── frontend/                        # Dịch vụ Frontend React + TypeScript + Vite
│   ├── Dockerfile                   # Dockerfile đóng gói frontend Node 20
│   ├── .dockerignore
│   ├── package.json                 # Thư viện npm và scripts
│   ├── vite.config.ts               # Cấu hình Vite bundler
│   ├── tsconfig.json                # Cấu hình TypeScript
│   ├── tailwind.config.js           # Cấu hình màu nhận diện UTT
│   ├── postcss.config.js
│   ├── index.html                   # HTML gốc
│   └── src/
│       ├── chinh.tsx                # Điểm khởi chạy React DOM
│       ├── UngDung.tsx              # Component ứng dụng chính
│       ├── index.css                # CSS Tailwind
│       ├── kieu_du_lieu/            # Interfaces TypeScript tiếng Việt
│       │   └── mo_hinh.ts
│       ├── dich_vu/                 # Gọi API backend qua Axios
│       │   └── dich_vu_api.ts
│       ├── thanh_phan/              # Các UI components
│       │   └── tro_ly_ao/
│       │       ├── HopThoaiTroLyAo.tsx   # Chatbot nổi góc phải
│       │       └── DanhSachNguon.tsx     # Danh sách trích dẫn nguồn
│       └── trang/                   # Các trang màn hình
│           └── TrangChu.tsx         # Cổng thông tin & tra cứu
│
├── du_lieu/                         # Thư mục lưu trữ dữ liệu văn bản và vector
│   ├── tai_lieu_goc/                # Lưu tệp PDF, DOCX tải lên
│   ├── tai_lieu_da_xu_ly/           # Văn bản thô đã trích xuất
│   ├── chi_muc_vector/              # Chỉ mục FAISS vector
│   └── bo_du_lieu_danh_gia/         # 100-150 câu hỏi benchmark
│
└── docs/                            # Tài liệu dự án
    ├── 01-requirements/             # Tài liệu SRS STEP 1
    ├── 02-architecture/             # Tài liệu Kiến trúc STEP 2
    └── 03-implementation/           # Tài liệu Triển khai STEP 3
```

---

## 2. Bảng Đối chiếu Quy chuẩn Đặt tên Tiếng Việt Không Dấu

| Khái niệm | Quy ước trong Code | Ví dụ cụ thể |
|---|---|---|
| Bảng CSDL | `snake_case` | `tai_lieu`, `phien_ban_tai_lieu`, `doan_tai_lieu`, `tin_nhan` |
| Cột CSDL | `snake_case` | `ma_tai_lieu`, `so_hieu`, `so_trang`, `noi_dung`, `diem_tin_cay` |
| Tên biến & tham số | `snake_case` | `cau_hoi`, `danh_sach_doan`, `noi_dung_tra_loi` |
| Tên hàm & phương thức | `snake_case` | `trich_xuat_pdf()`, `chia_doan_co_dinh()`, `chuan_hoa_cau_hoi()` |
| Tên lớp (Classes) | `PascalCase` | `TaiLieu`, `ChiaDoanTaiLieu`, `BoMayTimKiemBM25` |
| Tên Component React | `PascalCase` | `HopThoaiTroLyAo`, `DanhSachNguonTrichDan`, `TrangChu` |
| Tên file mã nguồn | `snake_case` / `PascalCase` | `bo_sinh.py`, `dich_vu_api.ts`, `TrangChu.tsx` |
| Tên endpoint API | `kebab-case` | `/api/v1/kiem-tra`, `/api/v1/tai-lieu`, `/api/v1/cau-hoi` |
| Thuộc tính JSON | `snake_case` | `ma_tin_nhan`, `noi_dung_cau_hoi`, `danh_sach_trich_dan` |
