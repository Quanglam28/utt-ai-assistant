# PHA 2C-D5d-3B — BÁO CÁO VÁ RUNTIME GUARD G7–G11, ĐÓNG GÓI ARTIFACT & KIỂM THỬ 3 CHẶNG TRÊN CỤM CÔ LẬP 5438

- **Giai đoạn:** `PHA 2C-D5d-3B` *(Ghi DB thử nghiệm 100% trên PostgreSQL cô lập `127.0.0.1:5438`; Staging `127.0.0.1:5435` và `D:\UTT  CHATBOX\du_lieu\` 100% READ-ONLY / bất biến)*
- **Trạng thái tổng thể:** `READY_FOR_D5D3C_APPROVAL` *(3/3 chặng `5438` PASS; `90/90` pytest PASS ở Pre-Apply, Post-Apply, Post-Undo và Staging `5435`; Targeted Undo đạt **100% SHA-256 parity**; `0` DDL/DML lên `5435`; `0` tệp PDF mới trong `du_lieu/`; không dùng khóa RSA thật; không restart Backend `8001` / Frontend `5174`)*
- **Ngày thực hiện:** `17/12/2026`
- **Cụm cô lập thử nghiệm:** `127.0.0.1:5438` (`system_identifier = 7719108662472740996`), thư mục tệp vật lý mô phỏng riêng `C:\Users\Admin\.gemini\antigravity\brain\aa8bad3e-87d7-48b2-b29f-2ba7b3840502\scratch\p2cd5d3b\sim_du_lieu\` (chứa 4 PDF `1710`, `4030`, `2754`, `238`).
- **Khóa ký thử nghiệm:** `UTT-TEST-5438-D5` (`scratch\p2cd5b_1b_lab\test_5438_enc.pem`, chỉ đăng ký trên `5438`, không chạm khóa RSA thật `UTT-OWNER-RSA2048-2026`).

---

## 1. Xác minh 5 Đầu vào đã khóa từ PHA 2C-D5d-3A

Toàn bộ 5 tệp đầu vào khớp **100% kích thước & SHA-256** cả trước và sau khi chạy (không đổi 1 byte):

| Tệp nguồn | Kích thước (bytes) | SHA-256 | Kết quả |
|---|---:|---|:---:|
| [QD_2754_2024_UTT_Mien_giam_hoc_phi.pdf](file:///D:/UTT%20%20CHATBOX/du_lieu_cach_ly/pha2c_d5b1a/QD_2754_2024_UTT_Mien_giam_hoc_phi.pdf) | `1,788,500` | `52f61b17eb1702efc471479dfa58706bf611661389d716bf528268af7bbb44de` | **PASS** |
| [ND_238_2025_ND_CP.signed.pdf](file:///D:/UTT%20%20CHATBOX/du_lieu_cach_ly/pha2c_d5b1a/ND_238_2025_ND_CP.signed.pdf) | `1,625,263` | `b9bb871fa524482a1f61d48ba953c0ae5f776326df34292298cf7ce0d2bf5c46` | **PASS** |
| [nd238_proofread_key_chunks.json](file:///D:/UTT%20%20CHATBOX/du_lieu_cach_ly/pha2c_d5d3_ocr_work/nd238_proofread_key_chunks.json) | `28,900` | `47f6ab76f39351eb359cd9ddeb73c16f4423ba9be619636f9d89e28f204dde7d` | **PASS** |
| [qd2754_clean_chunks.json](file:///D:/UTT%20%20CHATBOX/du_lieu_cach_ly/pha2c_d5d3_ocr_work/qd2754_clean_chunks.json) | `27,468` | `4bf0266fbc7bbf2a9ca934ed888c122dfdc76799c611de6d94dc7988f9df2a7a` | **PASS** |
| [dry_run_4uuid_results.json](file:///D:/UTT%20%20CHATBOX/du_lieu_cach_ly/pha2c_d5d3_ocr_work/dry_run_4uuid_results.json) | `13,468` | `c1f34ce3b850a0cfc10e40bc5565dd0c4a00a0699f44e5bace7cd66f996f71ed` | **PASS** |

---

## 2. Bước 1 — Tóm tắt Vá Runtime Guard `G7–G11` & Cập nhật Kiểm thử

### 2.1. Các Guard đã triển khai
- **G7 (Chặn chéo 2 chiều `2754`/`238` ↔ `4030`):** Trong [phan_dinh_khoa.py](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tien_ich/phan_dinh_khoa.py), chặn `2754`/`238` trên các nhánh HBKKHT, học bổng đầu vào/doanh nghiệp/khen thưởng tốt nghiệp, cán bộ/SĐH, điểm F, mức thu tín chỉ chung, xếp loại ĐRL, lịch sử thành lập/truyền thống trường *(tránh khớp nhầm "nghệ thuật truyền thống" ở Điều 16 NĐ 238)*, và các câu hỏi học vụ chung (`bảo lưu`, `nghỉ học tạm thời`, `chuyển ngành`... ngoài MGHP); giữ ngoại lệ duy nhất cho `"học bổng"` kèm `"khuyết tật"` + `"hộ nghèo"/"cận nghèo"` (Điều 7 QĐ 2754) và nhận diện `"ho tro hoc phi"` sau chuẩn hóa từ điển cho `cc86bb2f`. Bảo toàn toàn bộ guard `G1–G6` của `4030`.
- **G8 (Chặn mốc sai lịch sử `512` & tách bạch đối tượng):** Trong [bo_kiem_chung_phat_bieu.py](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/bo_kiem_chung_phat_bieu.py) và [phan_dinh_khoa.py](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tien_ich/phan_dinh_khoa.py), chặn khẳng định `81%`, `21%`, `50% đến 70%`, `Phòng Công tác HSSV`, `30 ngày`, `512/QD`; tách bạch nhóm đối tượng (con TB/BB không giảm 50%/70%, hộ nghèo đại học phải gắn DTTS/khuyết tật, Điều 17 NĐ 238 chỉ áp dụng mầm non/phổ thông/GDTX).
- **G9 (Chuyển tiếp năm học chính sách):** Hàm `nhan_dien_nam_hoc_chinh_sach` phân biệt `NAM_2024_2025` vs `TU_2025_2027` (từ `03/09/2025`) vs `CHUYEN_TIEP` vs `NGOAI_PHAM_VI_NAM`; chặn trả lời thời hạn cũ `2754` hoặc nền `81/2021` đơn lẻ cho câu hỏi năm `2025–2027`.
- **G10 (Vá lỗi `bo_danh_gia_can_cu.py:1104-1107` & lọc vỏ `2677`):** Tách câu hỏi chính sách MGHP/HTCPHT (`la_cau_hoi_chinh_sach_mien_giam_htcpht`) khỏi câu hỏi mức thu tín chỉ; không chặn nhầm câu hỏi MGHP/HTCPHT kèm năm `2026`/`2027` trong cả [bo_danh_gia_can_cu.py](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/bo_danh_gia_can_cu.py) và [dieu_tuyen.py](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/api/v1/dieu_tuyen.py). Bổ sung tương đương ngữ nghĩa `"miễn 100% học phí"` → `"miễn học phí"` khi tách token/bigram trong `bo_danh_gia_can_cu.py` (không làm đứt bigram `"miễn học"`, vẫn giữ nguyên văn câu trả lời không ghi `"100%"`). Lọc sạch vỏ `2677/QĐ-ĐHCNGTVT` và giữ nguyên ranh giới chunk đã chia sẵn điều/khoản trong [dong_bo_chi_muc.py](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/quan_ly_phien_ban/dong_bo_chi_muc.py).
- **G11 (Dọn hardcode `"512"`):** Xóa sạch hardcode `"512"` khỏi [bo_tim_kiem.py](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tim_kiem/bo_tim_kiem.py) và [bo_reranker.py](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tim_kiem/bo_reranker.py) (`0` lần xuất hiện còn lại), tách rõ miền `4030` vs `2754`/`238`, bổ sung `4030|2754|238` vào regex số hiệu ở `bo_danh_gia_can_cu.py:847`, bảo toàn `tach_y_dinh_thong_minh(cc86bb2f) == []`.

### 2.2. Cập nhật Kiểm thử (`Q7=7A`)
- [conftest.py](file:///D:/UTT%20%20CHATBOX/backend/kiem_thu/conftest.py): Thêm stage `P2C_D5D3_2754_238` (`total=150, active=125, hold=25, links=208, d3_status="CON_HIEU_LUC"`), giữ nguyên `P2C_D5D_512_B2` (`180`) và `P2C_D5_4030` (`183`).
- [test_an_toan_du_lieu_runtime_staging.py](file:///D:/UTT%20%20CHATBOX/backend/kiem_thu/test_an_toan_du_lieu_runtime_staging.py) & [test_pha2c_d5b1c_4030_guard.py](file:///D:/UTT%20%20CHATBOX/backend/kiem_thu/test_pha2c_d5b1c_4030_guard.py): Cập nhật có điều kiện `co_2754_238_vat_ly` (khi chưa nạp trả `THIEU_CAN_CU`, khi đã nạp trả `DA_TRA_LOI` từ `2754`/`238`, `0` trích dẫn `4030`, cấm mốc sai `512`).
- [test_pha2c_d5d3_2754_238_guard.py](file:///D:/UTT%20%20CHATBOX/backend/kiem_thu/test_pha2c_d5d3_2754_238_guard.py): Thêm **6 bài test mới** (tổng `84 + 6 = 90` pytest) phủ đủ `G7–G11`, câu hỏi năm `2026`, `cc86bb2f`, `CH-017`/`CH-025`, 3 UUID Nhóm B2 (`CHO_RA_SOAT`) và `6/6` HBKKHT dương tính.

---

## 3. Bước 2 — 4 Artifact D5d-3 & Khóa Mã định danh

- **UUIDv5 cố định (`2754/QĐ-ĐHCNGTVT`):** `tai_lieu = 1abe8b3b-0119-5bca-8d18-34ab6ba9e0d9`, `phien_ban = 8702788c-42cb-59d4-a4d0-6a01d68608cc`, `tep = 1fe3131b-8387-59db-9dc4-53bb217e801f` (`11` chunk BM25 sạch, `6` trang, `0` chuỗi `"2677"`).
- **UUIDv5 cố định (`238/2025/NĐ-CP`):** `tai_lieu = 9ef286c1-0636-51e6-8ca3-f5ff11c9be2e`, `phien_ban = 79113b3f-0193-5680-998f-343ae8af22c3`, `tep = 5bbcfbba-1ee4-5d08-8445-742110e28ed4` (`12` chunk `PROOFREAD_100PCT_VISUAL_SCAN`, `9` trang).
- **4 liên kết `512` cũ bị gỡ (`OLD_512_LINKS4_SHA256 = fc9ed9831095806660999059cf28065632ec33d1f71d3fb7cf063c477e8ba0a4`):**
  `47a7270d-7fa3-4d3b-ad29-c40dda5d544f` (`0075b5f1`), `4abfe8af-04c1-4264-a35e-b9aadaf9de7d` (`1d0f9096`), `6d524316-d3c2-4154-a2d5-ff0bba304329` (`3a260751`), `89370055-1a3a-4537-90d5-71cf5284bad7` (`cc86bb2f`).
- **32 liên kết mới (`180 - 4 + 32 = 208`):** `7 + 8 + 8 + 9 = 32`, sắp thứ tự ưu tiên 4 đoạn đầu mỗi UUID bao phủ **cả `2754` và `238`** (phù hợp `gioi_han=4` ở `dieu_tuyen.py:1171`), cả 4 UUID đều gắn kèm `ND238-C00` (tr. 1, `"ngày 03 tháng 9 năm 2025"`).
- **Canonical Hashes:**
  - `QA4_SCOPE_SHA256`: `fa346b7168311c1df10cec841b8e12ed56073cc29b50a8778782a7fa06652778`
  - `PAIRS32_SHA256`: `e7fd6c36b64954b74f1cf4286afa09908428a922a03c84d282efdb11751cc82b`
  - `DEL_LINKS32_SHA256`: `c0dc8cdb8da71ca04cdfdaa796075ddeb77ef0084eadc0682861bc00899bce6d`

*(Lưu ý: Trong lần chạy thử đầu trên `5438`, phát hiện lỗi PL/pgSQL khi gộp `ELSIF TG_TABLE_NAME = ... AND NEW.ma_phien_ban ...` trong `guard_d5_doc_table_dml()`; đã sửa sang `IF` lồng nhau theo chuẩn D5 và build lại `PHASE2C-DBA-D5D3-GATE.sql`.)*

---

## 4. Bước 3 — Kết quả Kiểm thử 3 Chặng trên Cụm Cô lập `5438`

- **Đồng bộ nguồn `5435 → 5438`:** `pg_dump` READ-ONLY (`3,327,477` B) → `pg_restore --exit-on-error` `rc = 0` (`150 = 125/25`, `tai_lieu = 30`, `tep_tai_lieu = 2`, `hoi_dap_nguon = 180`).
- **Run IDs thử nghiệm:** `APPLY approval_id = d5d675a3-faa1-43c0-8e8f-24911bcf4a09`, `apply_run_id = 0b48af10-5538-4c7f-864b-a9b0f2dfa5b3`; `UNDO approval_id = a086a6b0-51fd-45f2-9f14-f02418b530ca`.

| Chặng | Counts `(QA, Act, Hold, TL, TEP, HDN, Rem512)` | `DB_PHYSICAL` | Pytest (`9` tệp) | Scope | Benchmark | `CH-014` |
|---|---|---:|---|---:|---|:---:|
| **Pre-Apply** | `(150, 125, 25, 30, 2, 180, 4)` | `2` (`28` blocked) | `90 passed` (`64.73s`) | `25/25` | `13/20 + 5/5` | `THIEU_CAN_CU` |
| **Post-Apply** | `(150, 125, 25, 32, 4, 208, 0)` | `4` (`28` blocked) | `90 passed` (`78.67s`) | `25/25` | `14/20 + 5/5` | **`DA_TRA_LOI`** |
| **Post-Undo** | `(150, 125, 25, 30, 2, 180, 4)` | `2` (`28` blocked) | `90 passed` (`68.45s`) | `25/25` | `13/20 + 5/5` | `THIEU_CAN_CU` |

- **Kiểm thử âm tính & RBAC (`SET LOCAL plpgsql.check_asserts = off`):**
  - Sửa 1 byte SQL sau khi ký → `ABORT_RUNNER_SQL_TAMPER_DETECTED` (**PASS**).
  - `DIRECT_QA_UPDATE`, `DIRECT_STT91_UPDATE`, `DIRECT_B2_UPDATE`, `DIRECT_HDN_DELETE`, `DIRECT_TEP_INSERT` qua `utt_migrator` → **5/5 BLOCKED** (**PASS**).
- **Đối chiếu 100% SHA-256 Parity (Pre-Apply vs. Post-Undo):**
  - `kho_hoi_dap` SHA-256: `f6cd4bcca7b461321786bf79611e98a6578741708483dc2515b3677d11957aa7` (**KHỚP 100%**).
  - `hoi_dap_nguon` SHA-256: `e49c567e456c5debe1f25503bbc45c7859ed80bea653069f241d154d2fbf7a09` (**KHỚP 100%**).

---

## 5. Bước 4 — Hậu kiểm Staging `5435` (100% Bất biến)

- **Dịch vụ đang chạy (không restart):** PostgreSQL `5435` (PID `67432`), Backend `8001` (PID `88492`), Frontend `5174` (PID `44312`).
- **Truy vấn `READ ONLY` trên `5435`:** `system_identifier = 7714358299993459420`, `kho_hoi_dap = (150, 125, 25)`, `tai_lieu = 30`, `tep_tai_lieu = 2`, `hoi_dap_nguon = 180`, `STT 52 = ('CHO_RA_SOAT', 2)`, `STT 91 = ('CHO_RA_SOAT', 0)`, `du_lieu/*.pdf` chỉ có đúng `QUYET_DINH_1710_QD_DHCNGTVT.pdf` và `QUYET_DINH_4030_QD_DHCNGTVT.pdf`.
- *(Ghi chú minh bạch bảng hội thoại)*: `conv = (10986, 22476, 6111)` (tăng 2 phiên / 6 tin nhắn từ trước khi chạy pha này, timestamp `2026-12-16 20:43:59+07` và `2026-12-17 11:02:25+07`; mọi phiên pytest đều xác nhận `before_session == after_session` = 0 dòng ghi).
- **Pytest hồi quy trực tiếp trên Staging `5435` (`UTT_TEST_RELEASE_STAGE=P2C_D5D_512_B2`, Savepoint Rollback):** **`90 passed in 72.48s`** (`EXIT = 0`).

---

## 6. Bảng SHA-256 Toàn bộ Tệp Đã Vá, Test Mới & 4 Artifact D5d-3

### 6.1. Mã nguồn Runtime đã vá (`7` tệp — bản sao gốc trước vá lưu tại `scratch\p2cd5d3b\prepatch_reconstructed\`)

| Tệp | Kích thước (bytes) | SHA-256 |
|---|---:|---|
| [dieu_tuyen.py](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/api/v1/dieu_tuyen.py) | `108,986` | `54e0db3c5087d67d996d677f4caa9b3d87e34c5bbceb904972a8a888963862f4` |
| [dong_bo_chi_muc.py](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/quan_ly_phien_ban/dong_bo_chi_muc.py) | `23,648` | `699adbf973458b3c642c8df0df4c3fdf1476816afe4faa07376b91957cd7a270` |
| [bo_danh_gia_can_cu.py](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/bo_danh_gia_can_cu.py) | `72,285` | `eb996ac9fc808a4f7440b7e5b21a8add2a3beae0231ecc4528a2b35c99962d80` |
| [bo_kiem_chung_phat_bieu.py](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/bo_kiem_chung_phat_bieu.py) | `24,555` | `cd5d9735d7d8b5afe3ccfa7af7f96bbaf6a45cc3ce62b09270b0901e6c74954e` |
| [phan_dinh_khoa.py](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tien_ich/phan_dinh_khoa.py) | `69,905` | `28179b95f94aa77bf9e46b62580f65e998b1758315e36e53c425329e3f6585a9` |
| [bo_reranker.py](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tim_kiem/bo_reranker.py) | `18,209` | `9ceb3ffb0e1314ce24c9a604d31db0aca0fe0bd753f0f11b796f03b1d1698b28` |
| [bo_tim_kiem.py](file:///D:/UTT%20%20CHATBOX/backend/ung_dung/tim_kiem/bo_tim_kiem.py) | `20,511` | `b067a127207a932d8c0066cb614d903d227439515b6671bca2cd3beaacc8b5a8` |

### 6.2. Tệp Kiểm thử đã cập nhật / thêm mới (`4` tệp)

| Tệp | Kích thước (bytes) | SHA-256 |
|---|---:|---|
| [conftest.py](file:///D:/UTT%20%20CHATBOX/backend/kiem_thu/conftest.py) | `8,713` | `d6b1fe863c6d569a855e4c0dbfd7b56c041e27de95b5cceec728622745e61f20` |
| [test_an_toan_du_lieu_runtime_staging.py](file:///D:/UTT%20%20CHATBOX/backend/kiem_thu/test_an_toan_du_lieu_runtime_staging.py) | `12,061` | `aabbcfa950a3fc583fb6faa3851cd17a8527932fabb3dcf06e10c6477cdbd18a` |
| [test_pha2c_d5b1c_4030_guard.py](file:///D:/UTT%20%20CHATBOX/backend/kiem_thu/test_pha2c_d5b1c_4030_guard.py) | `16,067` | `cef6ad3708c7b9e450f606dc5469dda4bb26aab0e825284d305baef5179494d8` |
| [test_pha2c_d5d3_2754_238_guard.py](file:///D:/UTT%20%20CHATBOX/backend/kiem_thu/test_pha2c_d5d3_2754_238_guard.py) | `13,814` | `6a174bba3e679ac1f4d77cfeb5d56fdbc31791b0b5bb9be5d57ef32ccc9ddc8b` |

### 6.3. 4 Artifact Triển khai D5d-3

| Artifact | Kích thước (bytes) | SHA-256 |
|---|---:|---|
| [PHASE2C-DBA-D5D3-GATE.sql](file:///D:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/PHASE2C-DBA-D5D3-GATE.sql) | `56,882` | `1dbbf49d0a1a9458a9960340b56ed01405a2de2baeed99b891056bc8a780a64c` |
| [PHASE2C-D5D3-2754-238-APPLY-DRAFT.sql](file:///D:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/PHASE2C-D5D3-2754-238-APPLY-DRAFT.sql) | `129,045` | `2f4f3d7e3b5c6ab09772af852d06f75e2686ef2c41dd97f5dc1f597ba779c274` |
| [PHASE2C-D5D3-2754-238-TARGETED-UNDO-DRAFT.sql](file:///D:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/PHASE2C-D5D3-2754-238-TARGETED-UNDO-DRAFT.sql) | `6,553` | `1e56459bdd9cca6c812003695ce07e783fa607d1b7eac2f379bb45e688ec9fd9` |
| [chay_artifact_sql_p2c_d5d3.py](file:///D:/UTT%20%20CHATBOX/backend/cong_cu/chay_artifact_sql_p2c_d5d3.py) | `25,169` | `04dd9ee5bc8cb64defe82b7c6279b25a930f83f0ff38a280d8e1aa94f7fb89c1` |

---

## 7. Kết luận

**PHA 2C-D5d-3B đã hoàn tất toàn diện (`READY_FOR_D5D3C_APPROVAL`).** Sẵn sàng để bạn rà soát và ban hành lệnh triển khai chính thức **PHA 2C-D5d-3C** lên Staging `127.0.0.1:5435` (backup pre-D5d-3, áp dụng `PHASE2C-DBA-D5D3-GATE.sql`, quảng bá 2 PDF `2754`/`238` vào `du_lieu/`, tự ký RSA-2048 qua `UTT-OWNER-RSA2048-2026`, chạy Apply và khởi động lại sạch Backend `8001`).
