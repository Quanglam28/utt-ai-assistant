# BẰNG CHỨNG CUỐI CÙNG VỀ BẤT BIẾN DỮ LIỆU PHA 1 (`150 = 115/35`) & CHỐT CHẤT LƯỢNG 8 API ADMIN

- **Dự án:** UTT AI Assistant — Final Phase 1 Release Blocker Resolution (Mục 1 & Mục 3)
- **Ngày xác minh:** `2026-12-08`
- **Môi trường thực nghiệm ghi:** Cụm PostgreSQL 16 cô lập dùng một lần trên `127.0.0.1:5438` (khôi phục nguyên bản từ `utt_staging_full.dump` của Staging `5435`, đã xóa sạch thư mục tạm sau khi trích xuất log).
- **Trạng thái môi trường thật:** Staging `127.0.0.1:5435/utt_ai_assistant_staging`, 3 tệp dữ liệu gốc trong `du_lieu/`, Docker (`5433`) và Production (`5432`) **được giữ nguyên 100% (`0` DML, `0` DDL, `0` thay đổi role)**.

---

## 1. GIẢI QUYẾT MÂU THUẪN TRẠNG THÁI `115/35` VÀ `107/43` (MỤC 1)

### 1.1. Kết luận điều tra nguyên nhân gốc rễ (`Root Cause`)

1. **Thực tế mã SQL và log thực thi trên CSDL cô lập (`5438`):**
   - Trong [PHASE1-STAGING-STRICT-GUARD.sql](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/PHASE1-STAGING-STRICT-GUARD.sql) (V3), **không có bất kỳ câu lệnh `UPDATE`, `INSERT` hay `DELETE` nào trên bảng `public.kho_hoi_dap`**. Thao tác DML duy nhất trên schema `public` là `INSERT INTO public.hoi_dap_nguon` (tối đa `+21` dòng liên kết nguồn `1710/QĐ-ĐHCNGTVT` cho `8` UUID Q&A mục tiêu).
   - Cả `8` bản ghi Q&A mục tiêu của Pha 1 (`STT 13, 70, 83, 85, 96, 140, 141, 145`) **vốn đã nằm sẵn trong nhóm `35` bản ghi `CHO_RA_SOAT`** ngay từ dữ liệu baseline của Staging (điều kiện đối soát dòng 518: `WHERE k.trang_thai_hieu_luc = 'CHO_RA_SOAT'`). Pha 1 chỉ gắn liên kết đoạn nguồn cho `8` bản ghi này và **giữ nguyên trạng thái `CHO_RA_SOAT`** của chúng.
   - Do đó, phân bố trạng thái của `public.kho_hoi_dap` cả **trước khi chạy**, **sau khi chạy Apply V3**, và **sau khi hoàn tác Undo V2** đều giữ nguyên tuyệt đối là **`150` tổng = `115 CON_HIEU_LUC` / `35 CHO_RA_SOAT`** (`0` trạng thái bị thay đổi).
2. **Nguyên nhân xuất hiện con số `107/43` trong báo cáo cũ:**
   - Hai vị trí dòng `23` và dòng `78` của bản trước [FINAL-PHASE1-RELEASE-GATE.md](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/FINAL-PHASE1-RELEASE-GATE.md) là **lỗi biên tập báo cáo thuần túy**: người viết báo cáo đã lấy nhầm `115 - 8 = 107` và `35 + 8 = 43` mà quên rằng `8` Q&A mục tiêu vốn đã thuộc sẵn tập `35 CHO_RA_SOAT` từ trước Pha 1.
   - Cả hai vị trí dòng `23` và dòng `78` (cùng dòng `39` về quyền `utt_migrator`) trong [FINAL-PHASE1-RELEASE-GATE.md](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/FINAL-PHASE1-RELEASE-GATE.md) đã được hiệu đính chính xác về `150` Q&A (`115 CON_HIEU_LUC / 35 CHO_RA_SOAT`).

### 1.2. Đối chiếu trực tiếp Log thực thi Apply V3 & Undo V2 trên CSDL cô lập `5438`

Log `NOTICE` nguyên văn từ `psql` khi thực thi qua trình chạy đã ký [chay_artifact_sql_da_ky.py](file:///d:/UTT%20%20CHATBOX/backend/cong_cu/chay_artifact_sql_da_ky.py) dưới tài khoản `utt_migrator`:

```text
-- 1. Thực thi Apply V3 đã ký:
NOTICE:  STAGING_APPLY_OK run_id=89604197-d082-4771-b751-93965001b833 approval_id=13b9a68f-25b6-46c6-8c81-70c269a637bd: inserted=21 new row(s), total_hoi_dap_nguon=157, CON_HIEU_LUC=115, CHO_RA_SOAT=35, qa150_sha256=cd39c50b9c5c5b8f1a1620ad0263e14aa9ed79711733d204f32eb29b7a20245d, STT91_links=0.

-- 2. Thực thi Undo V2 đã ký cho đúng run_id=89604197-d082-4771-b751-93965001b833:
NOTICE:  STRICT_RUN_ID_UNDO_OK run_id=89604197-d082-4771-b751-93965001b833 approval_id=3e65a4cc-4392-486c-8e34-86f193ca58ea: deleted=21 row(s), preserved_pre_links=0, total_hoi_dap_nguon=136, CON_HIEU_LUC=115, CHO_RA_SOAT=35, qa150_sha256=cd39c50b9c5c5b8f1a1620ad0263e14aa9ed79711733d204f32eb29b7a20245d, audit_runs_preserved=1, audit_events_total=2.
```

### 1.3. Bảng đối soát truy vấn đếm trạng thái & So sánh đầy đủ `150` UUID trước / sau

Hàm `audit_ops.compute_kho_hoi_dap_sha256()` băm toàn bộ `150` dòng theo thứ tự `ma_qa` trên tất cả các cột (`ma_qa`, `trang_thai_hieu_luc`, `trang_thai_xac_minh`, `pham_vi_truy_cap`, `la_thu_nghiem`, `sha256(cau_hoi)`, `sha256(cau_tra_loi)`, `dieu_khoan`, `so_trang`, `url_nguon`, `thoi_gian_cap_nhat` chuẩn UTC microsecond):

| Chỉ số kiểm chứng | Trước Apply V3 (`Baseline`) | Sau Apply V3 (`+21 links`) | Sau Undo V2 (`Rollback`) | Độ lệch (`Diff`) |
| :--- | :---: | :---: | :---: | :---: |
| Tổng số dòng `public.kho_hoi_dap` | `150` | `150` | `150` | **`0`** |
| Số dòng `trang_thai_hieu_luc = 'CON_HIEU_LUC'` | **`115`** | **`115`** | **`115`** | **`0`** |
| Số dòng `trang_thai_hieu_luc = 'CHO_RA_SOAT'` | **`35`** | **`35`** | **`35`** | **`0`** |
| Số dòng trạng thái khác | `0` | `0` | `0` | **`0`** |
| Số UUID thêm mới / bị xóa trong `150` UUID | `0 / 0` | `0 / 0` | `0 / 0` | **`0`** |
| Số UUID bị đổi `trang_thai_hieu_luc` hoặc `trang_thai_xac_minh` | — | **`0 / 150`** | **`0 / 150`** | **`0`** |
| Số UUID bị đổi nội dung (`cau_hoi`, `cau_tra_loi`, `dieu_khoan`, `so_trang`, `url_nguon`) | — | **`0 / 150`** | **`0 / 150`** | **`0`** |
| Số UUID bị đổi `thoi_gian_cap_nhat` | — | **`0 / 150`** | **`0 / 150`** | **`0`** |
| Mã băm SHA-256 toàn bảng `150` dòng `kho_hoi_dap` | `cd39c50b9c5c5b8f...b7a20245d` | `cd39c50b9c5c5b8f...b7a20245d` | `cd39c50b9c5c5b8f...b7a20245d` | **Khớp 100% (`cd39c50b9c5c5b8f1a1620ad0263e14aa9ed79711733d204f32eb29b7a20245d`)** |
| Tổng số dòng `public.hoi_dap_nguon` | `136` | `157` (`+21`) | `136` (`-21`) | **`+21` khi Apply / `0` sau Undo** |
| Mã băm SHA-256 tập liên kết `hoi_dap_nguon` | `e9f6957a6337b058...6657807bc` | `76ace41b709386ab...6af741233` | `e9f6957a6337b058...6657807bc` | **Khôi phục bit-for-bit (`e9f6957a6337b058cda52e1592384ddf8991623115e6b36191734bc6657807bc`)** |
| Trạng thái & liên kết của bản ghi khóa cứng `STT 91` (`07185dd2-...`) | `CHO_RA_SOAT` (`0` link) | `CHO_RA_SOAT` (`0` link) | `CHO_RA_SOAT` (`0` link) | **`0` thay đổi** |

Trạng thái chi tiết của đúng `8` UUID Q&A mục tiêu sau khi chạy Apply V3 (tổng cộng đúng `2 + 2 + 2 + 2 + 2 + 3 + 4 + 4 = 21` liên kết nguồn mới, tất cả giữ nguyên `CHO_RA_SOAT`):

| STT JSON | `ma_qa` (UUID) | `trang_thai_hieu_luc` (Trước -> Sau) | `trang_thai_xac_minh` (Trước -> Sau) | Số liên kết `1710/QĐ` gắn mới |
| :-: | :--- | :---: | :---: | :-: |
| `13` | `dea7c68a-59cc-402c-b180-36f26edb0257` | `CHO_RA_SOAT -> CHO_RA_SOAT` | `DA_XAC_MINH -> DA_XAC_MINH` | `2` |
| `70` | `3ad10334-d677-4a95-a584-c47db43eaf95` | `CHO_RA_SOAT -> CHO_RA_SOAT` | `DA_XAC_MINH -> DA_XAC_MINH` | `2` |
| `83` | `a8684a92-f6a6-4738-84dd-a1f173023e1b` | `CHO_RA_SOAT -> CHO_RA_SOAT` | `DA_XAC_MINH -> DA_XAC_MINH` | `3` |
| `85` | `1bb98959-1553-49a2-a0fb-ce4c36a4d4fe` | `CHO_RA_SOAT -> CHO_RA_SOAT` | `DA_XAC_MINH -> DA_XAC_MINH` | `2` |
| `96` | `ead23672-c7e4-4078-9924-6c39a6cf382a` | `CHO_RA_SOAT -> CHO_RA_SOAT` | `DA_XAC_MINH -> DA_XAC_MINH` | `4` |
| `140` | `5db03556-61e1-4eeb-b17d-a4ba2b620733` | `CHO_RA_SOAT -> CHO_RA_SOAT` | `DA_XAC_MINH -> DA_XAC_MINH` | `2` |
| `141` | `4c2cf9a4-e070-44ad-b7f7-4109df926c25` | `CHO_RA_SOAT -> CHO_RA_SOAT` | `DA_XAC_MINH -> DA_XAC_MINH` | `2` |
| `145` | `199c133b-47c5-4396-b45b-5909fe80a916` | `CHO_RA_SOAT -> CHO_RA_SOAT` | `DA_XAC_MINH -> DA_XAC_MINH` | `4` |

### 1.4. Bằng chứng bổ sung `ASSERT 115/35` vào hậu kiểm giao dịch

Cả 3 tệp SQL bảo vệ giao dịch — [PHASE1-STAGING-STRICT-GUARD.sql](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/PHASE1-STAGING-STRICT-GUARD.sql) (dòng `485–489` và `625–637`), [STRICT-RUN-ID-UNDO.sql](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/STRICT-RUN-ID-UNDO.sql) (dòng `495–499`, `531–534`, `598–604`) và `CONSTRAINT TRIGGER` mức `COMMIT` trong [PHASE1-DBA-4ROLE-AND-PRIVILEGE-GATE.sql](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/PHASE1-DBA-4ROLE-AND-PRIVILEGE-GATE.sql) (dòng `453–465`) — đều đã được bổ sung lệnh `ASSERT` nguyên bản của PL/pgSQL kèm `RAISE EXCEPTION` kép:

```sql
v_qa150_sha256_after := audit_ops.compute_kho_hoi_dap_sha256();

ASSERT v_qa_total_after = 150
   AND v_qa_active_after = 115
   AND v_qa_hold_after = 35
   AND v_qa_total_after = v_qa_total_before
   AND v_qa_active_after = v_qa_active_before
   AND v_qa_hold_after = v_qa_hold_before
   AND v_qa150_sha256_after = v_qa150_sha256_before,
    format('ASSERT_POST_QA_115_35_UNCHANGED_FAILED: before=%s(%s/%s) after=%s(%s/%s) sha_before=%s sha_after=%s',
           v_qa_total_before, v_qa_active_before, v_qa_hold_before,
           v_qa_total_after, v_qa_active_after, v_qa_hold_after,
           v_qa150_sha256_before, v_qa150_sha256_after);
```

- **Kiểm thử âm tính (`Negative Injection Test`) trên cụm cô lập `5438`:** Khi giả lập thay đổi `1` trạng thái thành `116 CON_HIEU_LUC / 34 CHO_RA_SOAT` trước khi gọi Apply V3, giao dịch bị hủy ngay lập tức với lỗi `SQLSTATE P0004`:
  ```text
  ERROR:  ASSERT_PRE_QA_115_35_BASELINE_FAILED: total=150 active=116 hold=34
  ```

---

## 2. CHỐT CHẤT LƯỢNG 8 API ADMIN KHI ĐÓNG BĂNG KHO TRI THỨC (MỤC 3)

### 2.1. Phân tích nguyên nhân gốc & So sánh 3 phương án kiến trúc

Trước khi khắc phục, dưới tài khoản `utt_app_runtime` (`SELECT`-only trên toàn bộ bảng tri thức), cả 8 API ghi Admin CMS bị PostgreSQL từ chối với `SQLSTATE 42501` dẫn tới `HTTP 500`, riêng `POST /api/v1/tai-lieu/tai-len` ghi tệp vật lý vào `du_lieu/` trước khi gọi `db.flush()` (nguy cơ để lại tệp mồ côi), còn `PATCH /api/v1/tai-lieu/phien-ban/{id}/hieu-luc` bỏ qua `UPDATE` nếu gửi trùng trạng thái hiện tại.

| Phương án | Cơ chế | Phản biện kỹ thuật | Quyết định |
| :--- | :--- | :--- | :---: |
| **PA 3A:** Chỉ bắt `SQLSTATE 42501` ở Exception Handler toàn cục | Bắt `DBAPIError (pgcode=42501)` trong `chinh.py` và trả `503` | **Không đạt:** Tệp upload trong `/tai-lieu/tai-len` vẫn bị ghi xuống đĩa trước khi chạm câu lệnh SQL `INSERT`, và `PATCH /hieu-luc` gửi trùng trạng thái không phát sinh SQL nên lọt `200 OK`. | Loại nếu dùng đơn lẻ |
| **PA 3B:** Chỉ kiểm tra biến cấu hình `DONG_BANG_KHO_TRI_THUC` | Dependency chặn `503` khi `DONG_BANG_KHO_TRI_THUC=True` | **Không đủ chiều sâu:** Nếu người vận hành vô ý đặt `DONG_BANG_KHO_TRI_THUC=false` trong `.env` trong khi DB vẫn chạy bằng `utt_app_runtime` chỉ-đọc, lỗi `42501 -> 500` và tệp mồ côi sẽ tái xuất hiện. | Loại nếu dùng đơn lẻ |
| **PA 3C (Đã triển khai):** Phòng thủ 3 lớp (`Pre-Flight Flag` + `DB ACL Pre-Check` + `Zero-Orphan Cleanup & Global 42501 Handler`) | 1) Dependency `kiem_tra_cho_phep_ghi_kho_tri_thuc` trong [dieu_tuyen.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/api/v1/dieu_tuyen.py) chạy **sau** `kiem_tra_quyen_quan_tri` (giữ nguyên `401/403` cho khách/sinh viên) và **trước** thân hàm cả 8 API;<br>2) Kiểm tra cả cờ [cai_dat.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/cau_hinh/cai_dat.py) `DONG_BANG_KHO_TRI_THUC` lẫn `has_table_privilege(current_user, ...)` của PostgreSQL trước khi đọc `UploadFile`;<br>3) Khối `try/finally` tự xóa tệp vật lý nếu giao dịch chưa `commit` + Handler `DBAPIError (42501) -> HTTP 503` không lộ SQL trong [chinh.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/chinh.py). | **Đạt tuyệt đối cả 5 tiêu chí:** Chặn upload trước khi chạm đĩa (`0` byte ghi đĩa, `0` tệp mồ côi), chặn cả `PATCH` trùng trạng thái, không bao giờ lọt `HTTP 500`, và **giữ nguyên `0` quyền ghi trên `utt_app_runtime`**. | **CHỌN** |

### 2.2. Kết quả kiểm thử thực nghiệm đủ 8 API Admin trên cụm cô lập `5438` (dưới `utt_app_runtime`)

Kiểm thử thực hiện bằng tài khoản quản trị thực trong CSDL (`canbo_utt`, vai trò `CAN_BO_DAO_TAO`), đồng thời kiểm tra phân quyền khách (`HTTP 401`) và sinh viên (`HTTP 403`), ở cả **Chế độ A (`DONG_BANG_KHO_TRI_THUC=true`)** và **Chế độ B (`DONG_BANG_KHO_TRI_THUC=false` nhưng kết nối bằng `utt_app_runtime` chỉ-đọc)**:

| STT | Phương thức & Endpoint | Chế độ A (`Flag=true`) | Chế độ B (`Flag=false`, DB Read-Only Pre-Check) | Ghi tệp vật lý / Tệp mồ côi | Lọt `42501 -> HTTP 500`? |
| :-: | :--- | :---: | :---: | :---: | :---: |
| `1` | `POST /api/v1/tai-lieu` | `HTTP 503` (`KHO_TRI_THUC_DANG_DONG_BANG`) | `HTTP 503` (`CSDL_KHO_TRI_THUC_CHE_DO_CHI_DOC`) | Không áp dụng | **Không (`0`)** |
| `2` | `POST /api/v1/tai-lieu/tai-len` *(upload PDF thật)* | `HTTP 503` *(chặn trước `open()`)* | `HTTP 503` *(chặn trước `open()`)* | **`0` tệp ghi / `0` tệp mồ côi** (`du_lieu/` giữ nguyên `23 -> 23` tệp) | **Không (`0`)** |
| `3` | `PUT /api/v1/tai-lieu/{ma_tai_lieu}` | `HTTP 503` (`KHO_TRI_THUC_DANG_DONG_BANG`) | `HTTP 503` (`CSDL_KHO_TRI_THUC_CHE_DO_CHI_DOC`) | Không áp dụng | **Không (`0`)** |
| `4` | `PATCH /api/v1/tai-lieu/phien-ban/{ma_phien_ban}/hieu-luc` *(cả đổi trạng thái & gửi trùng trạng thái)* | `HTTP 503` (`KHO_TRI_THUC_DANG_DONG_BANG`) | `HTTP 503` (`CSDL_KHO_TRI_THUC_CHE_DO_CHI_DOC`) | Không áp dụng | **Không (`0`)** |
| `5` | `POST /api/v1/quan-tri/hoi-dap` | `HTTP 503` (`KHO_TRI_THUC_DANG_DONG_BANG`) | `HTTP 503` (`CSDL_KHO_TRI_THUC_CHE_DO_CHI_DOC`) | Không áp dụng | **Không (`0`)** |
| `6` | `PUT /api/v1/quan-tri/hoi-dap/{ma_qa}` | `HTTP 503` (`KHO_TRI_THUC_DANG_DONG_BANG`) | `HTTP 503` (`CSDL_KHO_TRI_THUC_CHE_DO_CHI_DOC`) | Không áp dụng | **Không (`0`)** |
| `7` | `DELETE /api/v1/quan-tri/hoi-dap/{ma_qa}` | `HTTP 503` (`KHO_TRI_THUC_DANG_DONG_BANG`) | `HTTP 503` (`CSDL_KHO_TRI_THUC_CHE_DO_CHI_DOC`) | Không áp dụng | **Không (`0`)** |
| `8` | `POST /api/v1/quan-tri/hoi-dap/{ma_qa}/bien-the` | `HTTP 503` (`KHO_TRI_THUC_DANG_DONG_BANG`) | `HTTP 503` (`CSDL_KHO_TRI_THUC_CHE_DO_CHI_DOC`) | Không áp dụng | **Không (`0`)** |

- **Mẫu JSON phản hồi bảo trì chuẩn hóa (`HTTP 503 Service Unavailable`):**
  ```json
  {
    "detail": {
      "ma_loi": "KHO_TRI_THUC_DANG_DONG_BANG",
      "che_do_bao_tri": true,
      "thong_bao": "Kho tri thức hiện đang ở chế độ đóng băng bảo trì (Read-Only Knowledge Freeze) để bảo toàn tính toàn vẹn dữ liệu. Mọi thao tác tải lên, thêm, sửa, xóa tài liệu và Q&A qua API quản trị tạm thời ngừng tiếp nhận; cập nhật dữ liệu chỉ được thực hiện qua gói Artifact SQL đã ký phê duyệt."
    }
  }
  ```
- **Kiểm chứng lớp phòng thủ thứ 3 (`Global SQLSTATE 42501 Catch`):** Probe cưỡng bức phát lệnh `DELETE FROM public.kho_hoi_dap WHERE 1=0` trực tiếp dưới `utt_app_runtime` được handler `xu_ly_loi_dbapi` bắt gọn thành `HTTP 503` (`leaked_sql = false`, `0` lộ câu lệnh SQL nội bộ).
- **Kiểm chứng hồi quy Runtime & Unit/Integration Test:** Các API đọc/đồng bộ RAM/hỏi đáp (`GET /api/v1/tai-lieu`, `GET /api/v1/quan-tri/hoi-dap`, `POST /api/v1/chi-muc/dong-bo`, `POST /api/v1/cau-hoi`) trả `HTTP 200` bình thường, và bộ `pytest` [test_boost_root_cause_fixes.py](file:///d:/UTT%20%20CHATBOX/backend/kiem_thu/test_boost_root_cause_fixes.py) đạt **`18/18 PASSED`** dưới `utt_app_runtime`.
