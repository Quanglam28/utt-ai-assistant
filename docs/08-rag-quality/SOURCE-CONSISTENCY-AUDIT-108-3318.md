# BÁO CÁO KIỂM TRA NHẤT QUÁN TRẠNG THÁI NGUỒN `108` VÀ `3318`

**Ngày kiểm tra:** 03/12/2026  
**Môi trường:** PostgreSQL Staging `127.0.0.1:5435/utt_ai_assistant_staging` (chỉ đọc, chưa thay đổi trạng thái `108` hay `3318`).

---

## 1. TRẠNG THÁI HIỆN TẠI & NGUỒN GỐC XÁC MINH

| Số hiệu | `pham_vi_truy_cap` | `trang_thai_hieu_luc` | `nguoi_xac_minh` | Bản gốc (`tep_tai_lieu`) | Q&A liên quan | Trong BM25 (`dong_bo_toan_bo`) |
|---|---|---|---|---|---|---|
| **`108/TB-TCKT-2025`** | `CONG_KHAI` | `DA_XAC_MINH_HIEU_LUC` | `he_thong_staging` | **Không có** (`None`) | 1 Q&A (`288ecd5c`: `CHUA_XAC_MINH / CHO_RA_SOAT`) | **`1` đoạn** (`242355a8`) |
| **`3318/QC-ĐHCNGTVT`** | `CONG_KHAI` | `DA_XAC_MINH_HIEU_LUC` | `he_thong_staging` | **Không có** (`None`) | 2 Q&A (`c786aed0`, `01ed2c21`: `CHUA_XAC_MINH / CHO_RA_SOAT`) | **`1` đoạn** (`9d6c417d`) |

- **Nguyên nhân không nhất quán:** Cả `108` và `3318` đều được seed với `nguoi_xac_minh = 'he_thong_staging'`, **không có tệp gốc (`ten_tep_goc = None`, `duong_dan_luu = None`)**, tương tự `456` và `128`. Vì `trang_thai_hieu_luc` đang là `DA_XAC_MINH_HIEU_LUC`, `dong_bo_chi_muc.py` vẫn nạp cả 2 đoạn vào chỉ mục BM25 (`bm25_108_count = 1`, `bm25_3318_count = 1`).

---

## 2. TÌNH TRẠNG TRUY CẬP THỰC TẾ THEO TỪNG ĐƯỜNG & VAI TRÒ

| Đường truy cập | `108/TB-TCKT-2025` | `3318/QC-ĐHCNGTVT` | Cơ chế kiểm soát thực tế |
|---|---|---|---|
| **`QA_EXACT` / `QA_FUZZY`** | **Bị chặn** | **Bị chặn** | 3 Q&A đều `CHUA_XAC_MINH / CHO_RA_SOAT`; `SO_HIEU_BI_CHAN_MAC_DINH` trong `ung_vien_rag.py:18` chặn thêm theo số hiệu. |
| **`POST /api/v1/cau-hoi`** (BM25 / Đa ý định / Guest / Sinh viên / Cán bộ) | **Bị chặn** | **Bị chặn** | Bị chặn ở tầng truy xuất & kiểm định bởi danh sách cứng trong `dong_bo_chi_muc.py:263`, `bo_reranker.py:160`, `bo_danh_gia_can_cu.py:497` và `PHAM_VI_DICH_VU_VA_BAO_MAT` (bất kể JWT `CONG_KHAI` hay `NOI_BO_CAN_BO`). Kiểm thử thực tế trả `THIEU_CAN_CU` (`[]`). |
| **`POST /api/v1/tim-kiem`** | **Bị chặn** | **Bị chặn** | Gọi qua `dong_bo_chi_muc.py:263`, không trả `108` hay `3318`. |
| **`GET /api/v1/tai-lieu`** (không cần JWT) | **BỊ LỘ METADATA** | **BỊ LỘ METADATA** | Trả `CONG_KHAI` và `DA_XAC_MINH_HIEU_LUC` công khai. |
| **`GET /api/v1/tai-lieu/{id}/noi-dung-trich-xuat`** (không cần JWT) | **BỊ LỘ TOÀN VĂN** (`HTTP 200`) | **BỊ LỘ TOÀN VĂN** (`HTTP 200`) | Trả nguyên văn đoạn `242355a8` (`108`) và `9d6c417d` (`3318`) mà không kiểm tra auth hay `SO_HIEU_BI_CHAN_MAC_DINH`. |

### Kết luận về rủi ro lọt nguồn (Nhiệm vụ 3)
1. **Qua đường sinh câu trả lời công khai (`POST /api/v1/cau-hoi`):** **Không lọt** ở thời điểm hiện tại nhờ bộ lọc cứng theo số hiệu ở 4 điểm (`dong_bo_chi_muc.py`, `bo_reranker.py`, `ung_vien_rag.py`, `bo_danh_gia_can_cu.py`), dù đoạn `108` và `3318` vẫn nằm trong bộ nhớ BM25 (`1` đoạn mỗi văn bản).
2. **Qua API Tài liệu công khai (`GET /api/v1/tai-lieu` và `GET /api/v1/tai-lieu/{id}/noi-dung-trich-xuat`):** **CÓ RỦI RO LỌT NGUỒN THỰC TẾ** — bất kỳ người dùng Guest nào cũng đọc được toàn văn đoạn trích xuất của `108` và `3318` với `HTTP 200` và thấy trạng thái hiển thị `DA_XAC_MINH_HIEU_LUC`.

---

## 3. PHÂN BIỆT 3 NHÓM TRẠNG THÁI (NHIỆM VỤ 4)

1. **`CHƯA XÁC MINH` về tính xác thực:**
   - Gồm `456/TB-DHCNGTVT-TCKT`, `128/HD-TCKT-2024`, và **cả `108/TB-TCKT-2025`** (đều không có tệp gốc trong `tep_tai_lieu`, thông báo hệ thống ghi rõ *"Thông báo 108/TB-TCKT-2025 hiện đang ở trạng thái CHƯA XÁC MINH"*).
2. **`ĐÃ XÁC MINH nhưng KHÔNG CÔNG KHAI`:**
   - Ví dụ `102/QC-DHCNGTVT-NB` (`pham_vi_truy_cap = NOI_BO_CAN_BO`).
   - Đối với **`3318/QC-ĐHCNGTVT`** (quy chế trả thu nhập tăng thêm cho viên chức, người lao động): nếu chưa có bản gốc xác minh thì thuộc nhóm **CHƯA XÁC MINH**; nếu sau này có bản gốc nội bộ thì thuộc nhóm **ĐÃ XÁC MINH nhưng KHÔNG CÔNG KHAI** (`NOI_BO_CAN_BO` / `NOI_BO_GIANG_VIEN`), tuyệt đối không để `CONG_KHAI`.
3. **`ĐÃ XÁC MINH và CÔNG KHAI`:**
   - Các văn bản có nguồn gốc rõ ràng và `CONG_KHAI` như `1710/QĐ-ĐHCNGTVT`, `512/QD-DHCNGTVT-CTHSSV`, `845/QĐ-ĐHCNGTVT-VP`, `312/TB-HĐTS-2025`, `368/QĐ-ĐHCNGTVT`, `921/TB-CTHSSV-2024`, `01/DA`.

---

## 4. KIỂM TRA CHECKSUM `safe_rag_final_lock.json` (NHIỆM VỤ 5)

- Đã đối chiếu lại SHA-256 toàn bộ **12/12 tệp** trong [safe_rag_final_lock.json](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/safe_rag_final_lock.json): **`ALL_CHECKSUMS_MATCH: True`** (khớp 100% mã nguồn RAG, `kho_hoi_dap.json` và các snapshot/báo cáo sau lần sửa cuối).

---

## 5. ĐỀ XUẤT PHƯƠNG ÁN & TÁC ĐỘNG (CHỜ PHÊ DUYỆT)

1. **Chuẩn hóa trạng thái CSDL staging (khớp với bản chất chưa có tệp gốc):**
   - Chuyển `PhienBanTaiLieu` `108/TB-TCKT-2025` (`176e3d5b-...`) → **`CHUA_XAC_MINH`**.
   - Chuyển `PhienBanTaiLieu` `3318/QC-ĐHCNGTVT` (`39960c94-...`) → **`CHUA_XAC_MINH`** (và/hoặc `pham_vi_truy_cap = 'NOI_BO_CAN_BO'` nếu định danh là quy chế nội bộ).
   - **Tác động:** Sau `dong_bo_toan_bo(db, chi_lay_da_xac_minh=True)`, BM25 giảm `66 → 64` đoạn (`bm25_108_count = 0`, `bm25_3318_count = 0`), Q&A giữ nguyên `114` câu hiệu lực, không ảnh hưởng bất kỳ câu trả lời hợp lệ nào.
2. **Đóng lỗ hổng lộ văn bản qua API Tài liệu (`GET /tai-lieu` & `GET /tai-lieu/{id}/noi-dung-trich-xuat`):**
   - Bổ sung kiểm tra `pham_vi_truy_cap` theo JWT (Guest/Sinh viên chỉ xem `CONG_KHAI` và `DA_XAC_MINH_HIEU_LUC`), ẩn hoặc chặn trả toàn văn với tài liệu `CHUA_XAC_MINH` / nội bộ khi chưa có quyền cán bộ.
   - **Tác động:** Khép kín hoàn toàn rủi ro đọc lén `108`, `3318`, `456`, `128`, `102` qua API tài liệu, đồng thời giữ nguyên luồng trả lời RAG và Live Chat.
