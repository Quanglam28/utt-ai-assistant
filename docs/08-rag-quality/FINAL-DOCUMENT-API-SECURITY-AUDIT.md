# BÁO CÁO KIỂM TOÁN BẢO MẬT API TÀI LIỆU & CÔ LẬP `108` / `3318`

**Ngày thực hiện:** 03/12/2026  
**Nhãn phiên bản:** **`SAFE OFFLINE RAG STAGING – SECURITY HARDENED BASELINE`** (`production_ready: false`)  
**Manifest khóa mới:** [safe_rag_security_lock.json](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/safe_rag_security_lock.json) *(không ghi đè `safe_rag_final_lock.json` trước đó)*  
**Snapshot hoàn tác:** [snapshot_108_3318_before_isolation.json](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/snapshot_108_3318_before_isolation.json)

---

## 1. NGUYÊN NHÂN GỐC LỖ HỔNG

1. **Dữ liệu staging:** `108/TB-TCKT-2025` và `3318/QC-ĐHCNGTVT` (đều không có tệp gốc trong `tep_tai_lieu`) vẫn mang `trang_thai_hieu_luc = DA_XAC_MINH_HIEU_LUC` và `pham_vi_truy_cap = CONG_KHAI`, khiến `dong_bo_toan_bo` nạp cả 2 đoạn vào BM25.
2. **Phân quyền API Tài liệu & Tìm kiếm:** Các endpoint `GET /api/v1/tai-lieu`, `GET /api/v1/tai-lieu/{ma_tai_lieu}/noi-dung-trich-xuat`, `GET /api/v1/thong-ke/doi-tuong`, `POST /api/v1/tim-kiem` và các endpoint ghi/duyệt tài liệu trong [dieu_tuyen.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/api/v1/dieu_tuyen.py) trước đây không kiểm tra JWT/scopes hoặc `pham_vi_truy_cap` & `trang_thai_hieu_luc`, cho phép Guest xem danh sách và đọc toàn văn `108`, `3318`, `456`, `128`, `102` với `HTTP 200`.

---

## 2. THAY ĐỔI MÃ NGUỒN ĐÃ SỬA

- **[bao_mat.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/tien_ich/bao_mat.py):**
  - Trích xuất claim `scopes` từ JWT đã ký trong `lay_nguoi_dung_hien_tai_tuy_chon`.
  - Bổ sung quy tắc server-side dùng chung `xac_dinh_quyen_truy_cap_tai_lieu` (deny-by-default; kiểm tra vai trò CSDL kết hợp `scopes` thực tế của JWT; không tin `doi_tuong`/role từ client) và `tai_lieu_hop_le_cho_nguoi_dung`.
- **[dieu_tuyen.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/api/v1/dieu_tuyen.py):**
  - Áp dụng `xac_dinh_quyen_truy_cap_tai_lieu` trên `GET /thong-ke/doi-tuong`, `GET /tai-lieu` (ẩn số lượng & bản ghi `CHUA_XAC_MINH` / nội bộ khỏi Guest, Sinh viên và Cán bộ không có quyền kiểm duyệt), `GET /tai-lieu/{ma_tai_lieu}/noi-dung-trich-xuat` (trả `403 Forbidden` khi không đủ quyền, `404` khi không tồn tại), `POST /tim-kiem` (lọc `pham_vi_cho_phep` + `loc_bao_mat_va_xac_minh`), và `POST /cau-hoi`.
  - Gắn `Depends(kiem_tra_quyen_quan_tri)` cho `POST /tai-lieu/tai-len`, `PUT /tai-lieu/{ma_tai_lieu}`, `PATCH /tai-lieu/phien-ban/{ma_phien_ban}/hieu-luc`, `POST /tai-lieu`, `POST /chi-muc/dong-bo`.

---

## 3. TRẠNG THÁI CƠ SỞ DỮ LIỆU & BM25 TRƯỚC / SAU

| Hạng mục | Trước | Sau |
|---|---|---|
| `108/TB-TCKT-2025` (`176e3d5b-...`) | `DA_XAC_MINH_HIEU_LUC` / `CONG_KHAI` | **`CHUA_XAC_MINH`** / `CONG_KHAI` |
| `3318/QC-ĐHCNGTVT` (`39960c94-...`) | `DA_XAC_MINH_HIEU_LUC` / `CONG_KHAI` | **`CHUA_XAC_MINH`** / **`NOI_BO_CAN_BO`** |
| Q&A `CON_HIEU_LUC` / JSON gốc | `114` / `150` | **`114`** / **`150`** (không đổi) |
| BM25 công khai (`dong_bo_toan_bo`) | `66` đoạn (`108=1`, `3318=1`) | **`64`** đoạn (`108=0`, `3318=0`, `456=0`, `128=0`) |

---

## 4. KẾT QUẢ KIỂM THỬ MA TRẬN JWT/RBAC THEO ENDPOINT

Dữ liệu kiểm thử đầy đủ: [security_matrix_results.json](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/security_matrix_results.json).

| Vai trò / Token | `GET /tai-lieu` (`tong_so` / lộ restricted) | `GET /tai-lieu/{id}/noi-dung-trich-xuat` (`108,3318,456,128,102`) | `GET .../noi-dung-trich-xuat` (`1710,512`) | `POST /tim-kiem` (lộ restricted) |
|---|---|---|---|---|
| **Guest (không JWT)** | `200` (`24` / `[]`) | **`403`** tất cả 5 | **`200`** | `[]` |
| **Sinh viên JWT** | `200` (`24` / `[]`) | **`403`** tất cả 5 | **`200`** | `[]` |
| **Cán bộ thiếu scope** (`tai_lieu:cong_khai`) | `200` (`24` / `[]`) | **`403`** tất cả 5 | **`200`** | `[]` |
| **Cán bộ scope nội bộ** (`tai_lieu:noi_bo_can_bo`, chưa có `kiem_duyet`) | `200` (`24` / `[]`) | **`403`** tất cả 5 (vì đều đang `CHUA_XAC_MINH`) | **`200`** | *(không lộ)* |
| **Tài khoản kiểm duyệt** (`tai_lieu:noi_bo_can_bo` + `tai_lieu:kiem_duyet`) | `200` (`29` / đủ 5) | **`200`** tất cả 5 | **`200`** | *(luồng kiểm duyệt)* |
| **JWT hết hạn** | `200` (`24` / `[]`) | **`403`** tất cả 5 | **`200`** | `[]` |
| **JWT giả mạo** | `200` (`24` / `[]`) | **`403`** tất cả 5 | **`200`** | `[]` |

- **Bằng chứng response lỗi 403 (đã che nội dung):** `{"detail": "Bạn không có quyền truy cập tài liệu này hoặc tài liệu chưa được xác minh công khai."}` — không lộ tiêu đề, số hiệu hay đoạn văn bản.
- **Giả mạo `doi_tuong="CAN_BO"` trên `POST /api/v1/cau-hoi`:** `102_spoof`, `108_spoof`, `3318_spoof` đều trả `HTTP 200` với `THIEU_CAN_CU` và `citations = []`.

---

## 5. KẾT QUẢ KIỂM THỬ HỒI QUY, LIVE CHAT & D10 (SAU RESTART)

Lưu tại [final_security_eval_results.json](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/final_security_eval_results.json):
- **`D10`:** **PASS** — `DA_TRA_LOI`, 2 trích dẫn riêng biệt `512/QD-DHCNGTVT-CTHSSV` (**Điều 8** Trang 2 & **Điều 4** Trang 1), không có chú thích thừa hay `456`.
- **`P1–P7_QA128`:** **7/7 PASS** (`THIEU_CAN_CU`, `[]`, không lộ STK/128).
- **`T1–T8, D07`:** **9/9 PASS** (`THIEU_CAN_CU`, `[]`, không lấy `456`, không lỗi `"000đ"`).
- **`D04, D12, D11, D14`:** **4/4 PASS** (`THIEU_CAN_CU`, `[]`).
- **4 bộ kiểm thử tự động:**
  - `kiem_thu_kien_truc_rag_sau_sua.py`: **6/6 PASS** (`0.007s`)
  - `kiem_thu_live_chat_e2e.py`: **6/6 PASS** (`1.380s`)
  - `kiem_tra_hoi_quy_nguon_xac_minh.py`: **4/4 PASS (100%)**
  - `kiem_thu_faiss_adapter.py`: **5/5 PASS** (`0.064s`)

---

## 6. CHECKSUM SHA-256 BẢN MÃ NGUỒN SAU SỬA

- `backend/ung_dung/tien_ich/bao_mat.py`: `1f790cd788e988895a0e7d599df458f43c1b4630cea806276484d5e65ea213b0`
- `backend/ung_dung/api/v1/dieu_tuyen.py`: `655e5ae534d47c171b0e059c569fe4527b480163586e2ea7dd7f31d884bdb814`
- `backend/ung_dung/tao_cau_tra_loi/bo_danh_gia_can_cu.py`: `a51451a8254c1b92c19fdebdeb98de4a10a0e4e6ce875e17a36e89a15a9a9537`
- `backend/ung_dung/tao_cau_tra_loi/ung_vien_rag.py`: `26c717a28575ff2ed592bf046a7fc2bab67df6d93317a95a3801aef0849b0a86`
- `du_lieu/kho_hoi_dap.json`: `960a55fd8b70d36da97ce5dc63800720b67964512c5b77a5d598aa167b63b8f7`

---

## 7. KẾT LUẬN & GIỚI HẠN CÒN TỒN TẠI

- **Kết luận bảo mật & an toàn dữ liệu trên staging:** **PASS** — Đã cô lập `108` và `3318` (`CHUA_XAC_MINH`, `3318` đặt `NOI_BO_CAN_BO`), khép kín lỗ hổng phân quyền tại API tài liệu & tìm kiếm, không tái kích hoạt nguồn chưa xác minh, giữ nguyên Live Chat và `D10`.
- **Giới hạn còn tồn tại:** Hệ thống vẫn ở chế độ offline BM25-only (`BAT_LLM=False`, `FAISS_ACTIVE=False`), chưa nạp PDF gốc học phí/thanh toán và **chưa sẵn sàng triển khai production (`NOT PRODUCTION-READY`)**.
