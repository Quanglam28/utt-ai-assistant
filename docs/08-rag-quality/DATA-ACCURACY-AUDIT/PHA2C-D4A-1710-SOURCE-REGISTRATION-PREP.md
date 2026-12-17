# PHA 2C-D4a: BÁO CÁO CHUẨN BỊ CHUẨN HÓA NGUỒN PDF 1710 (`1710/QĐ-ĐHCNGTVT`)

## 1. KẾT LUẬN TỔNG QUAN: **`PASS`**

- Đã hoàn tất kiểm tra nguồn gốc PDF `1710/QĐ-ĐHCNGTVT`, phân tích cơ chế tin cậy nguồn trong runtime, thiết kế DBA Security Gate D4 + SQL Apply/Undo dự thảo, và mô phỏng toàn trình trên PostgreSQL cô lập `5438` (`68/68` Pytest PASS trước, trong và sau Targeted Undo; `100%` ca âm tính sai SHA/sai phiên bản/đường dẫn không an toàn/trùng lặp/thiếu phê duyệt bị chặn với `plpgsql.check_asserts = off`).
- **PostgreSQL Staging `5435`** giữ nguyên chế độ READ-ONLY (`150` Q&A = `128/22`, `175` liên kết, `tep_tai_lieu = 0`, `audit_ops = 4/4/4/4`, hội thoại `10984/22470/6111`). Chưa đăng ký PDF hoặc sửa `ung_vien_rag.py` trên Staging.

---

## 2. KẾT QUẢ ĐỐI CHIẾU PDF GỐC `1710/QĐ-ĐHCNGTVT`

- **Đường dẫn kiểm chuẩn (tương đối trong repo):** `du_lieu/QUYET_DINH_1710_QD_DHCNGTVT.pdf` ([QUYET_DINH_1710_QD_DHCNGTVT.pdf](file:///d:/UTT%20%20CHATBOX/du_lieu/QUYET_DINH_1710_QD_DHCNGTVT.pdf))
- **Kích thước vật lý:** `1,021,476` bytes (`> 0`), tồn tại thật và đọc được bình thường.
- **SHA-256:** `1e478b5b1f01365b5560d0fa93af31f71e72e2d1219a5cc95c81828aca802bab` (khớp tuyệt đối SHA-256 kỳ vọng).
- **Cấu trúc trang & OCR:** `30` trang PDF khổ A4 (`595.56 x 842.04` pt); `0` trang có text layer nhúng (PDF scan ảnh gốc đã được OCR ngoài khi nạp DB).
- **Khớp dữ liệu DB hiện hành trên Staging `5435`:**
  - `tai_lieu`: `ma_tai_lieu = 437e269e-8acc-4cca-8973-aa1cdb9bf4d9`, `so_hieu = '1710/QĐ-ĐHCNGTVT'`, `pham_vi_truy_cap = 'CONG_KHAI'`.
  - `phien_ban_tai_lieu`: `ma_phien_ban = 0bfb5194-97e0-4e31-84d3-1deef5e75253`, `nhan_phien_ban = '2024.1'`, `trang_thai_hieu_luc = 'DA_XAC_MINH_HIEU_LUC'`.
  - `trang_tai_lieu`: `30` trang (trang `1..30`).
  - `doan_tai_lieu`: `30` đoạn (đủ dải `pages = [1..30]`; kiểm tra trang 1 quốc hiệu/số hiệu `1710/QĐ-ĐHCNGTVT`, trang 22 Điều 11, trang 25 Điều 15, trang 30 Điều 24 khớp cấu trúc).
  - `tep_tai_lieu`: hiện tại **`0` bản ghi** (chưa có bản ghi trùng lặp).
  - `hoi_dap_nguon`: `44` liên kết trỏ về `1710` (trong tổng số `175` liên kết toàn kho).

---

## 3. SƠ ĐỒ QUAN HỆ `tai_lieu / phien_ban_tai_lieu / tep_tai_lieu / doan_tai_lieu`

```mermaid
erDiagram
    TAI_LIEU ||--o{ PHIEN_BAN_TAI_LIEU : "ma_tai_lieu -> tai_lieu_id (29/29)"
    PHIEN_BAN_TAI_LIEU ||--o| TEP_TAI_LIEU : "ma_phien_ban -> phien_ban_id UNIQUE (0/29 hien tai -> 1/29 sau D4)"
    PHIEN_BAN_TAI_LIEU ||--o{ TRANG_TAI_LIEU : "ma_phien_ban -> phien_ban_id (66 tong, 30 cho 1710)"
    PHIEN_BAN_TAI_LIEU ||--o{ DOAN_TAI_LIEU : "ma_phien_ban -> phien_ban_id (71 tong, 30 cho 1710)"
    DOAN_TAI_LIEU ||--o{ HOI_DAP_NGUON : "ma_doan -> doan_id (175 tong, 44 cho 1710)"
    KHO_HOI_DAP ||--o{ HOI_DAP_NGUON : "ma_qa -> qa_id (150 QA: 128/22)"
```

- **Chỉ mục & ràng buộc hiện có trên `public.tep_tai_lieu`:**
  - PK `tep_tai_lieu_pkey (ma_tep)`
  - UNIQUE `tep_tai_lieu_phien_ban_id_key (phien_ban_id)` + FK `REFERENCES phien_ban_tai_lieu(ma_phien_ban) ON DELETE CASCADE`
  - UNIQUE `ix_tep_tai_lieu_ma_bam_sha256 (ma_bam_sha256)`
  - **Khoảng trống trước D4:** chưa có trigger bảo vệ DML (`TEP_TAI_LIEU_TRIGGERS = []`), chưa có CHECK constraint format `ma_bam_sha256` (`^[0-9a-f]{64}$`), `kich_thuoc_bytes > 0`, `duong_dan_luu` an toàn; `utt_migrator` hiện chưa có quyền ghi trên `public.tep_tai_lieu`.

---

## 4. NGUYÊN NHÂN & CÁCH XỬ LÝ PHỤ THUỘC DANH SÁCH TRẮNG HARDCODE

- **Phát hiện thực tế trong code:**
  - Tại [ung_vien_rag.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/ung_vien_rag.py#L20-L228): `SO_HIEU_CO_TEP_GOC_XAC_MINH = {"1710/QĐ-ĐHCNGTVT"}` và hàm `xay_dung_trich_dan_tu_ung_vien` gán `da_xm_tep = bool(so_hieu in SO_HIEU_CO_TEP_GOC_XAC_MINH)`.
  - Hiện tại [dong_bo_chi_muc.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/quan_ly_phien_ban/dong_bo_chi_muc.py) (luồng BM25) và `tim_kiem_kho_hoi_dap` trong [dieu_tuyen.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/api/v1/dieu_tuyen.py) **chưa truy vấn `tep_tai_lieu`**.
  - **Kết luận:** Nếu chỉ `INSERT` 1 dòng vào `tep_tai_lieu` mà chưa cập nhật runtime đọc từ DB thì **chưa đủ** để gỡ bỏ `SO_HIEU_CO_TEP_GOC_XAC_MINH`.
- **Thiết kế thay thế phụ thuộc hardcode bằng xác minh từ DB (áp dụng khi được phê duyệt D4):**
  1. Ở luồng đồng bộ BM25 (`dong_bo_chi_muc.lay_danh_sach_doan_hieu_luc`) và luồng tải Q&A (`tim_kiem_kho_hoi_dap`): `LEFT JOIN` bảng `tep_tai_lieu` theo `phien_ban_id`.
  2. Một nguồn chỉ được đánh dấu `co_tep_goc_xac_minh = True` khi thỏa đồng thời:
     - `PhienBanTaiLieu.trang_thai_hieu_luc == 'DA_XAC_MINH_HIEU_LUC'`, `TaiLieu.da_xoa == False`, `not TaiLieu.la_thu_nghiem`, `so_hieu not in SO_HIEU_BI_CHAN_MAC_DINH`.
     - Có bản ghi `TepTaiLieu` hợp lệ (`ma_tep IS NOT NULL`, `kich_thuoc_bytes > 0`, `ma_bam_sha256` 64 hex, `duong_dan_luu` nằm an toàn dưới thư mục tài liệu của repo).
     - Tệp vật lý tồn tại trên đĩa tại đường dẫn đã resolve an toàn và SHA-256 thực tế khớp `TepTaiLieu.ma_bam_sha256` (đã xác minh lúc đồng bộ chỉ mục / đọc cấu hình).
  3. Tại `ung_vien_rag.xay_dung_trich_dan_tu_ung_vien`: ưu tiên `co_tep_goc_xac_minh` từ ứng viên đã xác minh từ DB; 28 tài liệu không có dòng trong `tep_tai_lieu` mặc định luôn trả `da_xac_minh_tep_goc = False`.

---

## 5. SQL DỰ THẢO, CƠ CHẾ RBAC & PHÊ DUYỆT ĐỀ XUẤT

Bộ 3 artifact dự thảo đã tạo và kiểm thử cô lập trên `5438` (không áp dụng lên Staging `5435`):

| Artifact dự thảo | Kích thước | SHA-256 | Vai trò |
| --- | ---: | --- | --- |
| `PHASE2C_DBA_D4_GATE_DRAFT.sql` | 13,840 B | `01d3a29000e1438261a94e3068e021cf9848b282af19470384faee2ad4fdaf8b` | Siết CHECK trên `tep_tai_lieu`, lập `audit_ops.audit_created_files`, trigger `guard_tep_tai_lieu_dml()`, commit gate `verify_d4_release_commit()`, mở `operation_code` D4 và cấp quyền `INSERT/DELETE` có trigger bảo vệ cho `utt_migrator` (`utt_app_runtime` chỉ `SELECT`). |
| `PHASE2C_D4_REGISTER_1710_DRAFT.sql` | 4,036 B | `a3b9a8e24370e9aa1182ab6a5ccec43e2da5744cf6760b9bec1d52b679d576d1` | Tiền kiểm `tep_tai_lieu = 0` và đủ `30` đoạn của `1710` (`0bfb5194-...`), ghi `consumed_approvals` + `audit_runs` + `audit_created_files`, chèn đúng `1` dòng `tep_tai_lieu` với SHA-256 `1e478b5b...`, kích thước `1021476`, đường dẫn `du_lieu/QUYET_DINH_1710_QD_DHCNGTVT.pdf`, ghi `audit_events`. |
| `PHASE2C_D4_TARGETED_UNDO_DRAFT.sql` | 2,294 B | `1c52407320c937086963ec27c7e39c6f6451b1599b3db1897da955af54a6ca92` | Xóa đúng bản ghi `ma_tep` đã ghi trong `audit_ops.audit_created_files` theo `target_run_id`, khẳng định `tep_tai_lieu = 0`, ghi `audit_events` `'UNDO'`. |

- **Thiết kế Trusted Runner D4 (tách biệt với Runner D3 đã khóa):** Tái sử dụng khung manifest RSA-2048 (`TTL = 1800s`, nhập passphrase tương tác qua `getpass` + console check, 100% tách biệt với `chay_artifact_sql_p2c_d3.py`), bổ sung `ALLOWED_OPS_D4 = ('PHASE2C_REGISTER_1710_PDF', 'PHASE2C_UNDO_1710_PDF')` và ghim `phien_ban_id = 0bfb5194-...`, `pdf_sha256 = 1e478b5b...`, `pdf_bytes = 1021476`.

---

## 6. KẾT QUẢ KIỂM THỬ TRÊN DB CÔ LẬP (`127.0.0.1:5438`)

1. **Pytest trước mô phỏng (`tep_tai_lieu = 0`, `128/22`):** **`68 passed, 0 failed`** (`48.53s`).
2. **Áp dụng DBA Gate D4 dự thảo trên `5438` & kiểm thử âm tính (`SET plpgsql.check_asserts = off`):**
   - `utt_app_runtime` ghi vào `tep_tai_lieu`: chặn (`SQLSTATE=42501`).
   - `utt_migrator` `INSERT` ngoài approval: chặn (`SQLSTATE=P0001`, `ABORT_D4_UNAPPROVED_TEP_DML`).
   - Sai SHA-256 (`0000...` hoặc không phải 64 hex): chặn (`SQLSTATE=P0001`).
   - Sai kích thước bytes (`999`): chặn (`SQLSTATE=P0001`).
   - Gán nhầm cho 1 trong 28 tài liệu khác (`07da3773-...`): chặn (`SQLSTATE=P0001`, `ABORT_D4_OUT_OF_SCOPE_PHIEN_BAN`).
   - Đường dẫn không an toàn (`../secret.pdf`): chặn (`SQLSTATE=P0001`).
   - Chèn trùng lặp lần 2 sau khi đã có 1 dòng: chặn (`SQLSTATE=P0001`, `ABORT_D4_BASELINE_TEP_NONZERO`).
3. **Mô phỏng Apply D4 (`tep_tai_lieu = 1`, `1/29` tài liệu có PDF, `28/29` tài liệu còn lại vẫn `0`):**
   - Nguyên mẫu xác minh nguồn từ DB trong bộ nhớ (bỏ whitelist `SO_HIEU_CO_TEP_GOC_XAC_MINH`, đối chiếu DB + SHA-256 tệp đĩa): **PASS** (`1710` nhận `da_xac_minh_tep_goc = True` trên cả nhánh Q&A và BM25; tài liệu thiếu PDF nhận `False`; `25/25` kiểm thử phạm vi khóa/từ xa/so sánh trả `THIEU_CAN_CU`).
   - Bộ **68 bài Pytest sau mô phỏng (`tep_tai_lieu = 1`):** **`68 passed, 0 failed`** (`47.74s`).

---

## 7. KẾT QUẢ TARGETED UNDO TRÊN `5438`

- Thực thi `PHASE2C_D4_TARGETED_UNDO_DRAFT.sql` qua approval có ký test cho `run_id = fc63ccc0-d81f-4953-86ee-a17bdaa6cf40`:
  - Khôi phục chính xác `tep_tai_lieu = 0`, `kho_hoi_dap = 150` (`128 CON_HIEU_LUC / 22 CHO_RA_SOAT`), `hoi_dap_nguon = 175`, `audit_events` ghi nhận `('UNDO', 1)`.
  - Chạy lại **68 bài Pytest sau Targeted Undo:** **`68 passed, 0 failed`** (`48.59s`).

---

## 8. XÁC NHẬN TOÀN BỘ BẤT BIẾN STAGING `5435`

Sau khi tắt và dọn sạch cụm cô lập `5438` (`PORT_5438=False`):
- Staging `127.0.0.1:5435` (`system_identifier = 7714358299993459420`):
  - `kho_hoi_dap = 150` (`128 CON_HIEU_LUC / 22 CHO_RA_SOAT`)
  - `hoi_dap_nguon = 175`
  - `tep_tai_lieu = 0`
  - `audit_ops`: `approved_releases = 4`, `consumed_approvals = 4`, `audit_runs = 4`, `audit_events = 4`
  - Dữ liệu hội thoại: `phien_hoi_thoai = 10984`, `tin_nhan = 22470`, `trich_dan_tin_nhan = 6111`
- Các artifact D3 (`chay_artifact_sql_p2c_d3.py` sha256 `dcf6c7bf...`) và `ung_vien_rag.py` (`881864a5...`) nguyên vẹn 100%; `8001` và `5174` vẫn trả HTTP `200`.

---

## 9. ĐỀ XUẤT QUY TRÌNH ĐĂNG KÝ CHÍNH THỨC Ở PHA SAU (`D4b`)

1. **Pha 2C-D4b-1 (DBA Gate D4 + Trusted Runner D4):** Chốt `PHASE2C-DBA-D4-GATE.sql`, tạo `chay_artifact_sql_p2c_d4.py` + script ký tương tác, tạo backup checkpoint hậu D3, áp dụng DBA Gate D4 lên Staging `5435`.
2. **Pha 2C-D4b-2 (Đăng ký PDF 1710 có chữ ký RSA-2048):** Chủ dự án ký manifest `PHASE2C_REGISTER_1710_PDF`, DBA đăng ký `approved_releases` và chạy SQL qua Trusted Runner D4 để ghi đúng `1` dòng `tep_tai_lieu` cho `1710/QĐ-ĐHCNGTVT`.
3. **Pha 2C-D4b-3 (Cập nhật runtime bỏ phụ thuộc hardcode cho 1710 & Hậu kiểm):** Cập nhật tối thiểu `dong_bo_chi_muc.py`, `dieu_tuyen.py`, `ung_vien_rag.py` để xác minh `da_xac_minh_tep_goc` từ `tep_tai_lieu` + SHA-256 trên đĩa (giữ chặn mặc định đối với 28 tài liệu chưa có PDF gốc), khởi động lại `8001`, và chạy hồi quy đầy đủ bằng savepoint rollback.
