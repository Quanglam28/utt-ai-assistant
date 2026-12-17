# PHA 2C-D5b-1b — CHUẨN BỊ & MÔ PHỎNG GÓI HỌC BỔNG KKHT `4030/QĐ-ĐHCNGTVT` TRÊN CSDL CÔ LẬP `5438`

**Trạng thái tổng hợp:** `ISOLATED_5438_PASS_WITH_RUNTIME_PREREQUISITE` (Dữ liệu SQL, DBA Gate D5, Trusted Runner D5 và Targeted Undo đạt 100% trên cụm cô lập `5438`; **PHÁT HIỆN 4 điều kiện tiên quyết ở tầng Runtime Guard `phan_dinh_khoa.py` bắt buộc phải vá trước khi đưa `4030` lên Staging `5435` / Backend `8001`**).

> [!IMPORTANT]
> **Ranh giới thực thi đã tuân thủ tuyệt đối:**
> - **KHÔNG** ghi DDL/DML lên Staging `127.0.0.1:5435` (`system_identifier = 7714358299993459420`).
> - **KHÔNG** khởi động lại hoặc chỉnh sửa mã nguồn vận hành Backend `8001` (`DB_ONLY`).
> - **KHÔNG** sao chép PDF `4030` vào thư mục vận hành `D:\UTT  CHATBOX\du_lieu\` (vẫn chỉ có duy nhất `QUYET_DINH_1710_QD_DHCNGTVT.pdf`).
> - **KHÔNG** sử dụng khóa riêng RSA-2048 thật (`UTT-OWNER-RSA2048-2026`), không ký manifest/đăng ký `approved_releases` lên Staging `5435`, không sửa `SO_HIEU_BI_CHAN_MAC_DINH`, không đụng 7 Q&A còn lại của `512`, không bật LLM/FAISS.

---

## 1. Xác minh Baseline Staging `5435` & Nguồn PDF `4030/QĐ-ĐHCNGTVT`

### 1.1. Staging `5435` (READ-ONLY trước & sau toàn bộ kiểm thử)
| Hạng mục | Giá trị đo thực tế | Trạng thái |
|---|---|---|
| Đích PostgreSQL | `127.0.0.1:5435` / `utt_ai_assistant_staging` | Khớp |
| `system_identifier` | `7714358299993459420` | Khớp |
| `kho_hoi_dap` | `150` (`128 CON_HIEU_LUC` / `22 CHO_RA_SOAT`) | Nguyên vẹn |
| `hoi_dap_nguon` | `175` (trong đó `11` liên kết tới `512`, gồm `4` Q&A mục tiêu + `7` Q&A ngoài phạm vi D5b-1b) | Nguyên vẹn |
| `tai_lieu` / `tep_tai_lieu` | `29` tài liệu / `1` tệp (`1710/QĐ-ĐHCNGTVT`) | Nguyên vẹn |
| `audit_ops` | `approved_releases=5`, `consumed_approvals=5`, `audit_runs=5`, `audit_events=5`, `audit_created_files=1` | Nguyên vẹn |
| `approval_public_keys` | Chỉ có `UTT-OWNER-RSA2048-2026` | Nguyên vẹn |
| `STT 52` (`e26da540-...`) | `CHO_RA_SOAT`, `2` liên kết | Nguyên vẹn |
| `STT 91` (`07185dd2-...`) | `CHO_RA_SOAT`, `0` liên kết | Nguyên vẹn |
| Bảng hội thoại | `phien_hoi_thoai=10984`, `tin_nhan=22470`, `trich_dan_tin_nhan=6111` | Nguyên vẹn |
| `du_lieu/*.pdf` | Chỉ có `QUYET_DINH_1710_QD_DHCNGTVT.pdf` (`1.021.476` bytes) | Nguyên vẹn |

### 1.2. Xác thực tệp PDF `4030/QĐ-ĐHCNGTVT` tại vùng cách ly
- Đường dẫn cách ly: `D:\UTT  CHATBOX\du_lieu_cach_ly\pha2c_d5b1a\QD_4030_2024_UTT_Hoc_bong_KKHT.pdf`
- Dung lượng & cấu trúc: `1.654.160` bytes, `6` trang (văn bản chữ gốc, không phải scan cần OCR).
- SHA-256: `b226d05c74ae4df10888d4fe1a9e3d031e52afd86babee74e8dc1700b1b9856a`.
- URL công bố chính thức: `https://www.utt.edu.vn/vn/daotao/attachment/download?file=NzUwZWYtMDIuLWgtLS1jLWItLS1uZy1ra2h0LnBkZg==`.
- Xác thực thị giác & hiệu lực hiện hành: Trang 2 và trang 6 có dấu đỏ `"BỘ GIAO THÔNG VẬN TẢI - TRƯỜNG ĐẠI HỌC CÔNG NGHỆ GIAO THÔNG VẬN TẢI"` và chữ ký Phó Hiệu trưởng `TS. Nguyễn Văn Lâm`; ngày ban hành `06/06/2024`, hiệu lực từ học kỳ I năm học `2024 - 2025` (Điều 2 Quyết định, Điều 6 Quy định), bãi bỏ các văn bản trước đây trái với Quyết định này. Các thông báo xét HBKKHT gần nhất trên `utt.edu.vn` cho HK I `2025-2026` (`a17144.html`) và HK II `2025-2026` (`a17406.html`) tiếp tục áp dụng khung này, chưa có quyết định mới thay thế `4030/QĐ-ĐHCNGTVT`.
- Quan hệ với `1710`: Điều 7 Khoản 2 Điểm c của `1710` chỉ dẫn chiếu điều kiện số tín chỉ tối thiểu về quy định xét, cấp HBKKHT riêng của Trường (`4030`). Bản thân `4030` áp dụng cho sinh viên **hệ chính quy tập trung** theo từng học kỳ (không tách theo mốc khóa tuyển sinh `K73/K74/K75+`), nhưng **không** bao phủ học bổng đầu vào, học bổng doanh nghiệp, miễn giảm học phí hay khen thưởng tốt nghiệp.

---

## 2. Bộ 4 Artifact Nháp Đã Xây Dựng & Mã Hash SHA-256

| Artifact | Vai trò | Kích thước (bytes) | SHA-256 |
|---|---|---|---|
| `docs/08-rag-quality/DATA-ACCURACY-AUDIT/PHASE2C-DBA-D5-GATE.sql` | Mở rộng `audit_ops`, thêm `audit_d5_created_doc_objects`, khóa RBAC + trigger `SECURITY DEFINER` cho `tai_lieu`/`phien_ban`/`trang`/`doan`/`chu_de`/`doi_tuong`/`tep_tai_lieu`/`kho_hoi_dap`/`hoi_dap_nguon` | `47.822` | `359516167f8a9dd6eb2c600643958a5e51b5332f22b9e9846223ea3a604a4d35` |
| `docs/08-rag-quality/DATA-ACCURACY-AUDIT/PHASE2C-D5-APPLY-4030-DRAFT.sql` | Nạp `tai_lieu` `4030`, phiên bản `2024.1`, `6` trang, `6` chunk, mapping `HOC_PHI_HOC_BONG`/`SINH_VIEN`, `1` `tep_tai_lieu`, sửa `4` Q&A mục tiêu, thay `4` link `512` bằng `12` link `4030` (`175 -> 183`) | `42.868` | `f81549523e585dacd645b720cdde73fb1bcfd199ae853b2defe9edbad15e5204` |
| `docs/08-rag-quality/DATA-ACCURACY-AUDIT/PHASE2C-D5-TARGETED-UNDO-DRAFT.sql` | Xóa đúng `12` link `4030`, khôi phục nguyên trạng `4` link `512` (giữ nguyên các giá trị `NULL` cũ), hoàn nguyên `4` dòng `kho_hoi_dap`, xóa `1` tệp và `16` bản ghi `4030` theo `target_run_id` | `6.902` | `e58475854e35169754dc690207fed3becf004640b70ffcb988a098cd3de1b89b` |
| `backend/cong_cu/chay_artifact_sql_p2c_d5.py` | Trusted Runner D5 (`sign` với PEM mã hóa trong bộ nhớ & `verify-and-exec` single-read `stdin` qua `psql`, kiểm tra tệp vật lý `4030` & preflight `DB`) | `28.056` | `de7c7922746733af253bd04f8a5942f78f5bbd3ca6f5a72118155cff1e6bb6d4` |

### Tham số định danh & hash khóa phạm vi (Pinned Constants)
- `TL_4030_UUID`: `76b2cd94-37c7-5fbd-8b98-7d9a3619bead`
- `PB_4030_UUID`: `340f30ed-0ea0-5c22-a27f-0b11d4063191`
- `TEP_4030_UUID`: `3b61c417-aa74-5a68-b311-34a903e44d34`
- `duong_dan_luu`: `du_lieu/QUYET_DINH_4030_QD_DHCNGTVT.pdf` (`kich_thuoc_bytes = 1654160`, `ma_bam_sha256 = b226d05c74ae4df10888d4fe1a9e3d031e52afd86babee74e8dc1700b1b9856a`)
- `QA4_SCOPE_SHA256`: `09a4f8be993275bc0f6280eff68e3d11107639158d34615a54346c03802dcc20`
- `PAIRS12_SHA256`: `3b187c5bc39ad2f1924029110c43499a030c9952625bbbebc6347ffe124be4d3`
- `DEL_LINKS12_SHA256`: `5e0de9425bb4f5e8c7da59d6949b7e136726f4467c6652dbc70d4561e7021d6c`
- `QA4_CONTENT_SHA256`: `5245235324da1aa662d3ff7d38da7307bf05d1026e285f453dc07dc9f14f45ed`
- `OLD_LINKS4_SHA256`: `db502e7533e74456413468a8b2788af3febc9308b0a53519da8c9a6ba2e271b`

---

## 3. Phạm vi 4 Q&A HBKKHT Sửa Đổi & 12 Liên Kết Nguồn `4030`

> [!NOTE]
> Trong PDF `4030/QĐ-ĐHCNGTVT` (trang 3–4, Điều 2), điểm rèn luyện dùng xếp loại (**Khá trở lên**, **tốt trở lên**, **Xuất sắc**) và điểm TBCHT thang 4 dùng dấu phẩy thập phân (`2,50 đến 3,19`; `3,20 đến 3,59`; `3,60 đến 4,00`); văn bản không ghi các mốc điểm rèn luyện `65 / 80 / 90` như `512`. Các đáp án thay thế đã loại bỏ hoàn toàn số `512` không có trong `4030`.

| STT / UUID `ma_qa` | Nội dung thay thế tóm tắt (`dieu_khoan`, `so_trang`) | Liên kết cũ bị gỡ (`512`) | Liên kết mới thêm (`4030`) |
|---|---|---|---|
| `22ab2d84-71df-4be4-ba03-455f87f957c3` | Không đủ điều kiện nếu có môn dưới D+ (gồm điểm F) ở lần thi thứ nhất hoặc bị kỷ luật từ khiển trách trở lên (`Điều 2`, trang `3`) | `60ce98ea-...` (`1` link) | `3` link: Trang `3`, `4`, `6` |
| `baec2afa-4ffd-43ce-92ed-3cf0b61618ac` | Loại Khá: TBCHT `2,50–3,19`, ĐRL loại khá trở lên, ĐG học phần lần 1 từ `D+` trở lên, `>= 15` tín chỉ, không kỷ luật từ khiển trách (`Điều 2`, trang `4`) | `58b70c5a-...` (`1` link) | `3` link: Trang `4`, `3`, `6` |
| `e00f0bf3-70aa-4128-bb77-7592742da8cc` | Loại Xuất sắc: TBCHT `3,60–4,00`, ĐRL loại Xuất sắc, ĐG học phần lần 1 từ `D+` trở lên, `>= 15` tín chỉ, không kỷ luật từ khiển trách (`Điều 2`, trang `4`) | `df8a6c94-...` (`1` link) | `3` link: Trang `4`, `3`, `6` |
| `ef22787d-14cc-49ea-9fce-505134dd2e91` | Loại Giỏi: TBCHT `3,20–3,59`, ĐRL loại tốt trở lên, ĐG học phần lần 1 từ `D+` trở lên, `>= 15` tín chỉ, không kỷ luật từ khiển trách (`Điều 2`, trang `4`) | `8554ee0f-...` (`1` link) | `3` link: Trang `4`, `3`, `6` |

- Tổng biến động `hoi_dap_nguon`: `-4` (chỉ 4 link `512` của 4 câu trên) + `12` (`4030`) = **`+8` net** (`175 -> 183`).

---

## 4. Kết quả Kiểm thử Toàn trình trên PostgreSQL Cô lập `5438`

Cụm PostgreSQL `5438` (`system_identifier = 7719108662472740996`) được phục hồi sạch từ snapshot Staging (`staging_snapshot.dump`, SHA-256 `a3d6eb58d341b65bac1c77873fcd6bf7c08b3f164df2454f5e59c4cb26d1c02b`). Mô phỏng vật lý đọc từ thư mục cách ly `sim_du_lieu/`.

### 4.1. Stage A (Trước Apply)
- Baseline `5438`: `150` Q&A (`128/22`), `hoi_dap_nguon=175`, `tep_tai_lieu=1`, `tai_lieu=29`.
- `DB_ONLY`: cả `4/4` câu HBKKHT trả `THIEU_CAN_CU` (`cits=0`).
- Benchmark & Scope: `ans=12/20`, `unans_refused=5/5`, `scope=25/25`.

### 4.2. Stage B — 14 Kiểm thử Âm tính (có `SET LOCAL plpgsql.check_asserts = off`) & Apply Có Chữ Ký
Tất cả **14/14** ca kiểm thử âm tính đều bị chặn an toàn (SQLSTATE `P0001` / `42501` / Python `PermissionError`), rollback hoàn toàn không làm lệch bất biến:
1. `N1_unapproved_qa_update`: `P0001` — `ABORT_UNAPPROVED_DML_ON_KHO_HOI_DAP`
2. `N2_unapproved_tep_insert`: `P0001` — `ABORT_D4_UNAPPROVED_TEP_DML`
3. `N2b_unapproved_tai_lieu_insert`: `P0001` — `ABORT_D5_UNAPPROVED_DOC_DML`
4. `N3_wrong_pdf_sha_in_tx`: `P0001` — `ABORT_D5_PDF_METADATA_MISMATCH`
5. `N4_wrong_doc_in_link`: `P0001` — `ABORT_D5_OUT_OF_SCOPE_LINK_DOC`
6. `N5_unsafe_path_traversal`: `P0001` — `ABORT_D5_PDF_METADATA_MISMATCH`
7. `N6a_out_of_scope_stt52`: `P0001` — `ABORT_D5_OUT_OF_SCOPE_OR_NONPUBLIC_QA`
8. `N6b_blocked_stt91`: `P0001` — `ABORT_GATE_STT91_BLOCKED`
9. `N6c_out_of_scope_other_512_mghp`: `P0001` — `ABORT_D5_OUT_OF_SCOPE_QA_UUID`
10. `N7_1byte_sql_tamper`: Python `ABORT_RUNNER_SQL_TAMPER_DETECTED`
11. `N8_wrong_sysid_pin`: Python `ABORT_RUNNER_SYSID_PIN_MISMATCH` (`7719108662472740996 != 7714358299993459420`)
12. `N9_runtime_dml_denied`: `42501` — `permission denied for table tai_lieu` (role `utt_app_runtime`)
13. `N10_incomplete_commit_check_asserts_off`: `P0001` — `ABORT_D5_COMMIT_APPLY_COUNTS` (trigger trì hoãn hoạt động độc lập với `ASSERT`)
14. `N11_approval_replay_blocked` (hậu Apply): Python `ABORT_D5_PREFLIGHT_ALREADY_CONSUMED`

Kết quả `APPLY` (khóa thử nghiệm `UTT-TEST-5438-D5`): `returncode = 0`, `approval_id = ac55ae2a-3a8a-446e-90c6-c6a8aa46f7ff`, `run_id = bf90a8fa-93f8-498b-87e7-91062f3cb295`.
- Sau Apply: `kho_hoi_dap=150 (128/22)`, `hoi_dap_nguon=183`, `tep_tai_lieu=2` (`1710` + `4030`), `tai_lieu=30`, `phien_ban_tai_lieu=30`, `trang_tai_lieu=72`, `doan_tai_lieu=77`, `REMAINING_512_LINKS=7`, `STT52=('CHO_RA_SOAT', 2)`, `STT91=('CHO_RA_SOAT', 0)`, hội thoại `10984/22470/6111`.
- Xác minh `DB_ONLY` trên toàn bộ 30 tài liệu: đúng **2/30 PASS** (`1710/QĐ-ĐHCNGTVT`, `4030/QĐ-ĐHCNGTVT`), **28/30** bị chặn fail-closed.

### 4.3. Stage C — Phát hiện 4 Điều kiện Tiên quyết Runtime Guard (`phan_dinh_khoa.py`)
Kiểm thử E2E sau Apply trên runtime **chưa sửa** (`Backend 8001` hiện hành) phát hiện **4 điểm chặn bắt buộc phải xử lý ở một gói sửa Runtime riêng trước khi Apply `4030` lên Staging**:

| STT | Câu hỏi / Ca kiểm thử | Hành vi Runtime hiện tại sau Apply `4030` | Nguyên nhân gốc rễ (`phan_dinh_khoa.py`) |
|---|---|---|---|
| **G1** | `baec2afa` (Khá), `e00f0bf3` (Xuất sắc), `ef22787d` (Giỏi), `HB-05-K74`, `HB-06-K75` | Trả `THIEU_CAN_CU` dù đã nạp `4030` và có `22ab2d84` + `CH-015` PASS | Dòng `452`: chỉ kiểm tra `["gpa", "3.60", "3.20", "2.50"]`, thiếu chuẩn tiếng Việt `"tbcht", "3,60", "3,20", "2,50"` trong `4030` |
| **G2** | `NEG-DOANHNGHIEP`: `"Học bổng tài trợ doanh nghiệp năm 2026 tại UTT xét theo điều kiện nào?"` | Trả nhầm `DA_TRA_LOI` trích `4030` trang `3–4` | Dòng `454`: mới chặn `"dau vao"`, `"hoc sinh gioi quoc gia"`, chưa chặn `"doanh nghiep"`, `"tai tro"`, `"thu khoa"`, `"a khoa"` khi đoạn không chứa từ khóa đó |
| **G3** | `NEG-HONGHEO` (`cc86bb2f`): `"Sinh viên thuộc hộ nghèo, cận nghèo được hỗ trợ chi phí học tập và học bổng ra sao?"` | Trả nhầm `DA_TRA_LOI` trích `4030` trang `4` | Dòng `439–446`: chưa buộc đoạn nguồn cho câu hỏi `"ho ngheo"`, `"can ngheo"`, `"ho tro chi phi hoc tap"`, `"thuong binh"`, `"benh binh"`, `"khuyet tat"` phải thực sự chứa từ khóa chính sách đó |
| **G4** | `CH-017`: `"Thời gian ĐKHP kỳ phụ hè cho sv khóa 73 khi nào mở?"` | Trả nhầm `DA_TRA_LOI` trích `4030` trang `4–5` (`cảnh báo/chi trả trong 01 tuần đầu kỳ`) | Thiếu quy tắc chặn `4030` (văn bản HBKKHT) khi câu hỏi hỏi `"dkhp"`, `"dang ky hoc phan"`, `"ky phu"`, `"hoc ky he"`, `"ky he"` |

Khi mô phỏng **trong bộ nhớ** đồng thời cả 4 quy tắc Guard G1–G4 trên `5438` (không sửa file vận hành):
- **6/6** ca HBKKHT dương tính (`22ab2d84`, `baec2afa`, `e00f0bf3`, `ef22787d`, `HB-05-K74`, `HB-06-K75`) đều đạt `DA_TRA_LOI` với trích dẫn `DB_ONLY` (`4030/QĐ-ĐHCNGTVT`, trang `3/4/6`, `da_xac_minh_tep_goc = True`).
- **9/9** ca âm tính (`NEG-DAUVAO`, `NEG-THUKHOA`, `NEG-TOTNGHIEP`, `NEG-DOANHNGHIEP`, `NEG-MGHP`, `NEG-CON-TB`, `NEG-HOSO-MGHP`, `NEG-HONGHEO`, `CH-017`) đều từ chối an toàn (`THIEU_CAN_CU`).
- Benchmark `BO_CAU_HOI_KIEM_THU_CHUAN`: tăng sạch từ `12/20` lên **`13/20`** (`CH-015` bắt đầu trả lời đúng từ `4030`), `5/5` câu không có đáp án tiếp tục từ chối đúng.

### 4.4. Stage D & E — Targeted Undo & Hồi quy Pytest Hậu Undo
- Ký & chạy `PHASE2C-D5-TARGETED-UNDO-DRAFT.sql` (`approval_id = 6654bd5b-2605-4684-8db7-4b6e8789e427`, `returncode = 0`):
  - `qa=[150, 128, 22]`, `hoi_dap_nguon=175`, `tep_tai_lieu=1`, `tai_lieu=29`, `phien_ban=29`, `trang=66`, `doan=71`, hội thoại `10984/22470/6111`.
  - `qa150_sha` trước & sau Undo trùng khớp 100%: `f28dfb4baa37ed02ab206969501600e600b21730ddb5e6377a3b5c2c9f72bc12`.
  - `hdn_sha` trước & sau Undo trùng khớp 100%: `412a1c2b40579539babbb809d0d8d49be49c50674bf18c8ba3ed3ae3d9b014c5` (khôi phục đúng 4 UUID liên kết `512` ban đầu cùng giá trị `NULL`).
  - `4/4` Q&A HBKKHT bị chặn trở lại (`THIEU_CAN_CU`).
- Toàn bộ **`79/79` kiểm thử `pytest`** (`test_an_toan_du_lieu_runtime_staging.py` + `test_boost_root_cause_fixes.py` + `test_pha2b_p1_guard_fixes.py` + `test_pha2b_p2_post_activation.py` + `test_pha2b_p2e_cam_thi_du_thi.py` + `test_pha2c_d4_db_only_source_verification.py` + `test_pha2c_d5a_r1_ch025_timetable_guard.py`, với `UTT_TEST_RELEASE_STAGE=P2C_D3_5QA`) trên `5438` hậu Undo: **`79 passed, 0 failed`**.

---

## 5. Phân loại READ-ONLY 7 Q&A Còn Lại Đang Gắn `512` (Giữ Cách Ly Tại D5b-1b)

| `ma_qa` | Câu hỏi | Nhóm & Tài liệu đích | Trạng thái tại D5b-1b |
|---|---|---|---|
| `0075b5f1-8805-4135-bf91-a815185d060f` | Đối tượng sinh viên được miễn 100% học phí | Nhóm **MGHP/HTCPHT** — Cần **QĐ 2754/QĐ-ĐHCNGTVT**, **Nghị định 238/2025/NĐ-CP** & thông báo UTT mới nhất | Giữ cách ly (`THIEU_CAN_CU`) |
| `1d0f9096-5811-4cf0-8512-84677b17b405` | Con em thương binh, bệnh binh hưởng miễn giảm học phí | Nhóm **MGHP/HTCPHT** — Cần **QĐ 2754** + **NĐ 238/2025/NĐ-CP** (lưu ý `512` cũ lệch mức giảm) | Giữ cách ly (`THIEU_CAN_CU`) |
| `3a260751-0691-4ad7-ac56-071326596a3c` | Hồ sơ và thời gian nộp hồ sơ xin miễn giảm học phí | Nhóm **MGHP/HTCPHT** — Cần **QĐ 2754** + thông báo triển khai hàng kỳ | Giữ cách ly (`THIEU_CAN_CU`) |
| `cc86bb2f-d66d-48c5-b533-c6d4b9dd1a7a` | Sinh viên hộ nghèo, cận nghèo hỗ trợ chi phí học tập & học bổng | Nhóm **MGHP/HTCPHT + HB doanh nghiệp** — Cần **QĐ 2754** + **NĐ 238/2025** | Giữ cách ly (`THIEU_CAN_CU`) |
| `6e15d902-a949-4541-bfd8-6ed22c1e522d` | Chính sách học bổng đầu vào học sinh giỏi quốc gia, quốc tế | Nhóm **Đầu vào / Khen thưởng** — Không thuộc `4030`, **CHƯA CÓ** văn bản PDF chính thức hợp lệ (`MISSING`) | Giữ cách ly (`THIEU_CAN_CU`) |
| `a4b694c8-56a9-40b8-a026-7187eaa4d08f` | Học bổng Thủ khoa và Á khoa kỳ tuyển sinh đại học | Nhóm **Đầu vào / Khen thưởng** — Không thuộc `4030`, **CHƯA CÓ** văn bản PDF chính thức hợp lệ (`MISSING`) | Giữ cách ly (`THIEU_CAN_CU`) |
| `7c2ae4cc-1fa5-4c0f-a237-09c755ba4fa0` | Khen thưởng sinh viên tốt nghiệp loại Giỏi và Xuất sắc | Nhóm **Khen thưởng tốt nghiệp** — Không thuộc `4030`, **CHƯA CÓ** văn bản PDF quy chế công tác HSSV/thi đua khen thưởng (`MISSING`) | Giữ cách ly (`THIEU_CAN_CU`) |

---

## 6. Trình tự Khuyến nghị Để Tiến tới Triển khai Thật (Chưa Phê duyệt Tại Bước Này)

1. **Bước tiếp theo 1 (BẮT BUỘC — Runtime Guard Patch):** Phê duyệt sửa tối thiểu `phan_dinh_khoa.py` khắc phục đúng 4 lỗi G1–G4 đã chứng minh ở Mục 4.3, bổ sung test đơn vị/hồi quy vào `backend/kiem_thu/`.
2. **Bước tiếp theo 2 (Backup + Gate D5):** Tạo backup `pg_dump -Fc` pre-D5 của Staging `5435`, chạy restore test cô lập, rồi DBA chạy `PHASE2C-DBA-D5-GATE.sql`.
3. **Bước tiếp theo 3 (Promotion PDF + Ký & Apply D5):** Quảng bá tệp PDF `4030` sang `du_lieu/QUYET_DINH_4030_QD_DHCNGTVT.pdf` kiểm tra khớp SHA-256 `b226d05c...`, Chủ dự án tự ký manifest bằng `chay_artifact_sql_p2c_d5.py sign` với khóa thật `UTT-OWNER-RSA2048-2026`, DBA đăng ký `approved_releases` và chạy Apply; sau đó đồng bộ chỉ mục RAM / khởi động lại Backend `8001`.
4. **Bước tiếp theo 4 (Tách riêng khỏi 4030):** Xử lý riêng gói **MGHP/HTCPHT (`2754` + `238/2025/NĐ-CP`)** cho 4 Q&A học phí chính sách (`0075b5f1`, `1d0f9096`, `3a260751`, `cc86bb2f`) và tìm nguồn chính thức cho 3 câu đầu vào/khen thưởng tốt nghiệp.
