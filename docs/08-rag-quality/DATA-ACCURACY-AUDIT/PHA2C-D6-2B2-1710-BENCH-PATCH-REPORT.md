# PHA 2C-D6-2B-2 — BÁO CÁO VÁ RUNTIME 3 CÂU BENCHMARK `1710` (`CH-004`, `CH-006`, `CH-007`) + BỊT RÒ RỈ `CH-004-K74`

- **Giai đoạn:** `PHA 2C-D6-2B-2` *(Phương án `D6-2B2-Full` — 100% code-only)*
- **Ngày thực hiện:** `17/12/2026`
- **Trạng thái tổng thể:** **`PASS`** *(Benchmark **`14/20 → 17/20` (`+3`)** + **`5/5`** unanswerable; **`25/25`** scope PASS; **`96/96`** pytest PASS; **`CH-004-K74`** đã bịt rò rỉ `4030`; Backend `8001` đã khởi động lại sạch với PID **`18184`**; **`0`** dòng ghi DB; **`0`** DDL/DML)*
- **Báo cáo chẩn đoán gốc:** [PHA2C-D6-2B1-1710-BENCH-ROOT-CAUSE-PROPOSAL.md](file:///D:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/PHA2C-D6-2B1-1710-BENCH-ROOT-CAUSE-PROPOSAL.md)

---

## 1. Khóa SHA-256 Trước / Sau & Bản sao Pre-patch

Thư mục sao lưu pre-patch: `C:\Users\Admin\.gemini\antigravity\brain\aa8bad3e-87d7-48b2-b29f-2ba7b3840502\scratch\p2cd6_2b2\prepatch\`

| Tệp | Kích thước & SHA-256 **TRƯỚC** | Kích thước & SHA-256 **SAU** | Ghi chú |
|---|---|---|---|
| [bo_sinh.py](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/bo_sinh.py) | `104,213` B / `6dca4c091fda6bbd3fcdf5b38ca530ba53f4d77ff573b2e939250aa6191edd6c` | `104,511` B / `a003d1eaed732bb9a5f787b7813a734989528f759e3f7d70bfcca9d4d7daaf90` | Vá `CH-004` (`L386–399`) & `CH-006` (`L313–321`) |
| [phan_dinh_khoa.py](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tien_ich/phan_dinh_khoa.py) | `69,905` B / `28179b95f94aa77bf9e46b62580f65e998b1758315e36e53c425329e3f6585a9` | `70,230` B / `5d781237f4e99c8048e3df6dbb79b21787c0b9e07c60a987bb19de0a913ec87b` | Vá `CH-007` (`L847`) & bịt rò rỉ `CH-004-K74` (`L593`) |
| [test_pha2c_d6_2b2_1710_bench_fixes.py](file:///D:/UTT%20%20CHATBOX/backend/kiem_thu/test_pha2c_d6_2b2_1710_bench_fixes.py) | *(mới)* | `4,943` B / `d82c5fbb1aa9d18a75a2ffdbc61518e10db0dd6bae1bcf09cee7f36c1880ea1a` | `6` test hồi quy (Savepoint Rollback) |

*(Không sửa `bo_kiem_chung_phat_bieu.py`, `bo_danh_gia_can_cu.py`, `conftest.py` hay bất kỳ tệp test cũ nào.)*

---

## 2. Tóm tắt 4 Điểm vá Tối thiểu Đã Áp dụng

1. **`CH-004` ([bo_sinh.py](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/bo_sinh.py#L386-L399)):** Xóa ví dụ tự bịa `"4 năm"` / `"8 năm"`, bám sát nguyên văn Điều 2 Khoản 4a–5 `1710/QĐ-ĐHCNGTVT` (Trang 3), bỏ tham chiếu ngoài trang trích dẫn `"Điều 15 (Trang 25)"`.
2. **`CH-006` ([bo_sinh.py](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/bo_sinh.py#L313-L321)):** Bỏ chữ `"điểm"` ngay sau `4,0` và `0,0` khớp nguyên văn Trang 15 & Trang 21 `1710`; bổ sung câu sát nguyên văn Điều 10 Khoản 2–3 khẳng định điểm `F` **có được tính** vào điểm trung bình chung học kỳ, năm học và tích lũy. Giữ nguyên nhánh lọc `diem f` tại `phan_dinh_khoa.py:523`.
3. **`CH-007` ([phan_dinh_khoa.py](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tien_ich/phan_dinh_khoa.py#L847)):** Tách `la_hoi_chuyen_hoc_vu` và `la_hoi_dia_chi_ro`; chỉ kích hoạt luật chặn `1710` cho `"co so dao tao"` khi không thuộc cụm chuyển học vụ (`chuyen co so`, `chuyen nganh`, `chuyen truong`, `chuyen noi hoc`).
4. **Bịt rò rỉ `CH-004-K74` ([phan_dinh_khoa.py](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tien_ich/phan_dinh_khoa.py#L593)):** Bổ sung `"thoi gian toi da"`, `"hoan thanh chuong trinh"`, `"hoan thanh khoa hoc"` vào danh sách học vụ chung chặn `["4030", "2754", "238"]` (giữ `not la_hoi_chinh_sach_mghp and "hoc bong" not in ch_kd`).

---

## 3. Kết quả Kiểm thử Toàn diện (Savepoint Rollback trên Staging `5435`)

### 3.1. Các ca mục tiêu (`CH-004`, `CH-006`, `CH-007`, `CH-004-K74`, Địa chỉ)

| Ca kiểm thử | Trạng thái | Trích dẫn | `bo_kiem_chung_phat_bieu` | Kết quả |
|---|---|---|---|---|
| `CH-004` | `DA_TRA_LOI` | `1710` (Trang `3, 3, 24`) | `(True, 'ALL_CLAIMS_SUPPORTED')` | **PASS** *(không chứa `"4 năm"`/`"8 năm"`)* |
| `CH-004-K75` | `DA_TRA_LOI` | `1710` (Trang `3, 3, 24`) | `(True, 'ALL_CLAIMS_SUPPORTED')` | **PASS** |
| **`CH-004-K74`** | **`THIEU_CAN_CU`** | `[]` | `None` | **PASS** *(đã bịt rò rỉ `4030`)* |
| `CH-006` | `DA_TRA_LOI` | `1710` (Trang `15, 16, 19, 20, 21`) | `(True, 'ALL_CLAIMS_SUPPORTED')` | **PASS** *(khẳng định có tính vào ĐTB học kỳ)* |
| `CH-006-K75` | `DA_TRA_LOI` | `1710` (Trang `15, 16, 19, 20, 21`) | `(True, 'ALL_CLAIMS_SUPPORTED')` | **PASS** |
| `CH-007` | `DA_TRA_LOI` | `1710` (Trang `26, 25`) | `(True, 'ALL_CLAIMS_SUPPORTED')` | **PASS** *(Điều 16 Khoản 1)* |
| `CH-007-K75` | `DA_TRA_LOI` | `1710` (Trang `26, 25`) | `(True, 'ALL_CLAIMS_SUPPORTED')` | **PASS** |
| `ADDR-1` | `THIEU_CAN_CU` | `[]` | `None` | **PASS** *(vẫn chặn `1710` cho địa chỉ)* |

### 3.2. Bộ hồi quy & Benchmark (`UTT_TEST_RELEASE_STAGE=P2C_D5D3_2754_238`)
- **Pytest toàn bộ `kiem_thu/`:** **`96/96` PASS** *(lần chạy 1: `95 passed, 1 failed` do đảo thứ tự tham số `loc_doan_theo_khoa([doan_2754, doan_238], q)` trong tệp test mới, toàn bộ `90/90` test cũ + `5/5` E2E mới PASS; lần chạy lại tệp test mới sau khi sửa tham số: **`6 passed in 12.71s`**)*.
- **Kiểm thử phạm vi (`SC-01..SC-25`):** **`25/25` PASS** (`fails=[]`).
- **Benchmark chuẩn (`BO_CAU_HOI_KIEM_THU_CHUAN`):** **`17/20` (`DA_TRA_LOI`, tăng `+3`: `CH-004`, `CH-006`, `CH-007`; 3 câu còn lại vẫn là `CH-013`, `CH-017`, `CH-019`) + `5/5` unanswerable (`THIEU_CAN_CU`)**.

---

## 4. Khởi động lại sạch Backend Staging `8001` & Hậu kiểm cuối pha

- **Backend `127.0.0.1:8001`:** Đã dừng PID cũ `93176` (`task-18726`) và khởi động lại sạch daemon mới **PID `18184`** (`task-18977`), giữ nguyên 100% biến môi trường Staging (`utt_app_runtime`, `DB_ONLY`, `BAT_LLM=False`, `FAISS_ACTIVE=False`, `DONG_BANG_KHO_TRI_THUC=True`, `DIEU_KHOAN_LIEN_TRANG`, `BAT_SUBCHUNK_DIEU=False`).
- **HTTP:** `8001/` = `200`, `8001/openapi.json` = `200`, `5174/` = `200` (Frontend giữ nguyên PID `44312`, PostgreSQL Staging giữ nguyên PID `67432`).
- **Bất biến DB Staging `5435` (`READ ONLY`):**
  - `system_identifier = 7714358299993459420`
  - `kho_hoi_dap = (150, 125, 25)` | `tai_lieu = 32` | `tep_tai_lieu = 4` | `hoi_dap_nguon = 208` | `rem512 = 0`
  - `STT 52 = ('CHO_RA_SOAT', 2)` | `STT 91 = ('CHO_RA_SOAT', 0)`
  - `conv_before = (10987, 22478, 6111)` → **`conv_after = (10987, 22478, 6111)`** (**`0` dòng phát sinh**)
  - `D:\UTT  CHATBOX\du_lieu\*.pdf`: đúng **4** tệp (`1710`, `4030`, `2754`, `238`).
