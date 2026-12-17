# MÔ TẢ DỮ LIỆU (DATASET DESCRIPTION) – UTT AI ASSISTANT

**Phiên bản đối chiếu:** `SAFE OFFLINE RAG STAGING – SECURITY HARDENED BASELINE` (`production_ready=false`)  
**Cơ sở dữ liệu:** PostgreSQL Staging (`127.0.0.1:5435/utt_ai_assistant_staging`)

---

## 1. NGUỒN DỮ LIỆU CHÍNH

Hệ thống sử dụng hai nguồn dữ liệu cấu trúc trong kho tri thức UTT:

1. **Kho Hỏi – Đáp (`du_lieu/kho_hoi_dap.json` & bảng `kho_hoi_dap`):**
   - Phiên bản kho: `2.2-UUIDv4-RFC4122`.
   - Quy mô gốc: **`150` cặp Q&A** (gồm câu hỏi chính, biến thể câu hỏi, câu trả lời, `so_hieu_van_ban`, `dieu_khoan`, `so_trang`, đối tượng, chủ đề, trạng thái xác minh, hiệu lực và phạm vi truy cập).
2. **Kho Văn bản Quy chế / Thông báo (bảng `tai_lieu`, `phien_ban_tai_lieu`, `doan_tai_lieu`):**
   - Lưu trữ toàn văn các quyết định, quy chế, thông báo của UTT đã được bóc tách trang và băm đoạn (chunking) theo Điều/Khoản/Mục.
   - Ví dụ các văn bản công khai đã xác minh: `1710/QĐ-ĐHCNGTVT` (Quy chế đào tạo tín chỉ), `512/QD-DHCNGTVT-CTHSSV` (Học bổng & miễn giảm học phí), `845/QĐ-ĐHCNGTVT-VP` (Thủ tục một cửa điện tử), `312/TB-HĐTS-2025` (Tuyển sinh), `368/QĐ-ĐHCNGTVT`, `921/TB-CTHSSV-2024`, `01/DA`.

---

## 2. THỐNG KÊ DỮ LIỆU HIỆN HÀNH TRÊN STAGING

*(Đối chiếu trực tiếp từ [safe_rag_security_lock.json](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/safe_rag_security_lock.json) và [post_isolation_staging_snapshot.json](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/post_isolation_staging_snapshot.json))*

| Chỉ số | Số lượng | Ghi chú phân biệt |
|---|---:|---|
| **Q&A gốc trong JSON (`kho_hoi_dap.json`)** | **150** | Không bị chỉnh sửa nội dung gốc (gồm 141 `DA_XAC_MINH`, 6 `CHUA_XAC_MINH`, 3 `la_thu_nghiem` trong tệp gốc). |
| **Q&A `DA_XAC_MINH / CON_HIEU_LUC` trên staging** | **114** | Được phép tham gia luồng trả lời công khai sau khi qua Answerability & RBAC. |
| **Q&A `CHO_RA_SOAT` trên staging** | **36** | Gồm `27` `DA_XAC_MINH / CHO_RA_SOAT` và `9` `CHUA_XAC_MINH / CHO_RA_SOAT` (đã cô lập khỏi luồng công khai). |
| **Đoạn chỉ mục BM25 công khai (`chi_lay_da_xac_minh=True`)** | **64** | **Là số đoạn văn bản (chunks)** trong chỉ mục BM25, không cộng gộp với số Q&A. |
| **Đoạn `108`, `128`, `456`, `3318` trong BM25** | **0** | Đã cô lập hoàn toàn sang `CHUA_XAC_MINH`. |
| **Tài liệu công khai hiển thị cho Guest (`GET /tai-lieu`)** | **24** | So với `29` tài liệu khi xem bằng tài khoản kiểm duyệt có đủ scope. |

---

## 3. ĐIỀU KIỆN SỬ DỤNG & CÁC HẠN CHẾ DỮ LIỆU

- **Quản lý độc lập 3 thuộc tính:** Tính xác thực (`DA_XAC_MINH` / `CHUA_XAC_MINH`), Hiệu lực (`CON_HIEU_LUC` / `CHO_RA_SOAT` / `HET_HIEU_LUC`), và Quyền truy cập (`CONG_KHAI` / `NOI_BO_CAN_BO` / `NOI_BO_GIANG_VIEN`).
- **Hạn chế hiện tại:**
  1. Bốn nguồn `456/TB-DHCNGTVT-TCKT`, `128/HD-TCKT-2024`, `108/TB-TCKT-2025`, `3318/QC-ĐHCNGTVT` chưa có tệp gốc PDF/DOCX trong `tep_tai_lieu` nên đang ở trạng thái `CHUA_XAC_MINH`.
  2. Kho hiện chưa nạp PDF gốc thông báo mức thu học phí 2024–2025 (`4731/TB-ĐHCNGTVT`), năm học 2026–2027 và văn bản quy chế Thư viện.
