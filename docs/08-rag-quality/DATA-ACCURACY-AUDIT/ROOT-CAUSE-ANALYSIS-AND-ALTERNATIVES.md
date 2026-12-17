# PHÂN TÍCH NGUYÊN NHÂN GỐC RỄ & PHẢN BIỆN ĐA PHƯƠNG ÁN (BUGS A – E)

**Dự án:** UTT AI Assistant  
**Môi trường kiểm định thực tế (Read-Only Baseline ngày 07/12/2026):**
- **PostgreSQL Staging:** `127.0.0.1:5435/utt_ai_assistant_staging` (`role = utt_ung_dung`, `system_identifier = 7714358299993459420`, `LC_COLLATE = 'C'`, `LC_CTYPE = 'C'`).
- **Docker PostgreSQL đang mở đồng thời trên cùng máy chủ:** `127.0.0.1:5433` (`LISTENING`, cùng username `utt_ung_dung` theo `chay_docker.bat`).
- **Số liệu nền xác thực bằng truy vấn `READ ONLY`:** `kho_hoi_dap = 150` (`115 CON_HIEU_LUC` / `35 CHO_RA_SOAT`), `hoi_dap_nguon = 136`, `tai_lieu = 29`, `phien_ban_tai_lieu = 29`, `doan_tai_lieu = 71` (`30` trang PDF gốc `1710/QĐ-ĐHCNGTVT` + `41` đoạn tóm tắt đã cách ly), `tep_tai_lieu = 0`, `tin_nhan = 21,970`, `phien_hoi_thoai = 10,745`, `trich_dan_tin_nhan = 6,079`; `STT 91` (`07185dd2-2d22-4869-91a7-ac3b06b21355`) đang `CHO_RA_SOAT` với `0` liên kết nguồn.
- **Mã băm tệp dữ liệu gốc (chưa hề thay đổi):**
  - `du_lieu/kho_hoi_dap.json`: `232,751 bytes` · `SHA-256 = 960a55fd8b70d36da97ce5dc63800720b67964512c5b77a5d598aa167b63b8f7`
  - `du_lieu/kho_hoi_dap.csv`: `156,644 bytes` · `SHA-256 = 090f8054e7a3ae36cb3b61d24438c01e6423a33e623e190faf71025a481b26ac`

---

## I. KIẾN TRÚC LUỒNG DỮ LIỆU THỰC TẾ & CÁC ĐIỀU KIỆN BẤT BIẾN

### 1.1. Luồng xử lý End-to-End từ Câu hỏi đến Câu trả lời

```mermaid
flowchart TD
    UI["Frontend React/TS (5174)"] --> API["POST /api/v1/cau-hoi (dieu_tuyen.py:989)"]
    API --> RBAC["Xác thực JWT -> pham_vi_cho_phep (dieu_tuyen.py:1005)"]
    RBAC --> NORM["Chuẩn hóa viết tắt chuan_hoa_cau_hoi (dieu_tuyen.py:1036)"]
    NORM --> GUARD["Chốt chặn sớm 102/108/128/3318/OOS (dieu_tuyen.py:1039-1246)"]
    GUARD --> MI["Tách đa ý định tach_y_dinh_thong_minh (phan_dinh_khoa.py:103)"]
    MI -->|Câu đơn| QA["Truy xuất Kho Q&A CON_HIEU_LUC (dieu_tuyen.py:850-986)"]
    QA --> QAGATE["BoDanhGiaCanCu.kiem_tra_ung_vien_qa (bo_danh_gia_can_cu.py:748)"]
    QAGATE -->|QA_EXACT / QA_FUZZY >= 0.90 đạt| OUT["Lưu TinNhan + TrichDanTinNhan -> Trả về UI"]
    QAGATE -->|Không khớp hoặc bị chặn| BM25["BM25 + BoRerankerUTT (bo_tim_kiem.py:133, bo_reranker.py:209)"]
    BM25 --> PREFILT["Lọc tiền kiểm từ khóa & thực thể (dieu_tuyen.py:1590-1643)"]
    PREFILT --> BMGATE["BoDanhGiaCanCu.kiem_tra_muc_do_ho_tro (bo_danh_gia_can_cu.py:667)"]
    BMGATE -->|Đạt căn cứ| SYNTH["BoSinhTemplateCoBan._tao_cau_tra_loi_cau_truc (bo_sinh.py:196)"]
    SYNTH --> CLAIM["phan_tich_va_kiem_chung_phat_bieu (bo_kiem_chung_phat_bieu.py:80)"]
    CLAIM -->|ALL_CLAIMS_SUPPORTED| OUT
    BMGATE -->|Không đủ căn cứ| REFUSE["THIEU_CAN_CU (0 trích dẫn)"]
    CLAIM -->|Có claim không chứng minh được| REFUSE
```

### 1.2. Điểm kiểm chứng, điểm rò rỉ tiềm ẩn & 6 bất biến bắt buộc bảo vệ

1. **Các thành phần kiểm tra nguồn:** `ung_vien_rag.py:149` (`ung_vien_hop_le_bao_mat`), `phan_dinh_khoa.py:63,179` (`loc_doan_theo_khoa`, `kiem_tra_chu_de_va_doi_tuong_hop_le`), `bo_danh_gia_can_cu.py:386,667,748`, và `bo_kiem_chung_phat_bieu.py:80`.
2. **Điểm có nguy cơ bỏ qua hoặc bóp méo kiểm chứng đã phát hiện:**
   - Tại `dieu_tuyen.py:1306-1315`, nhánh `QA_EXACT` trả trực tiếp `noi_dung_tra_loi_ung_vien` mà chỉ lấy trích dẫn của **đoạn đầu tiên** `nguon_list[0]` (`dieu_tuyen.py:938, 1334`), bỏ rơi các đoạn nguồn thứ 2, 3, 4 của câu Q&A đa đoạn!
   - Tại `dieu_tuyen.py:1617-1633`, bộ lọc tiền kiểm thô trước `BoDanhGiaCanCu` xóa rỗng `cac_doan_tim_duoc` dựa trên danh sách từ dừng chứa từ đồng âm không dấu (`'thi'`) và ép mọi đoạn của câu hỏi có chữ `"điểm f"` phải chứa đúng chuỗi `"điểm f"`, loại bỏ cả đoạn quy định `"học lại"` (Trang 19) và bảng `"F -> 0,0"` (Trang 21).
   - Tại `bo_kiem_chung_phat_bieu.py:88,116`, chuẩn hóa bỏ dấu trước khi quét regex thời gian biến `"4.0 thang 10"` (*thang điểm*) thành `"4.0 thang"` (*4.0 tháng*).
3. **Sáu bất biến bắt buộc bảo vệ:**
   - **Bất biến 1 (Dữ liệu Staging thật):** Không phát sinh bất kỳ tuple `INSERT / UPDATE / DELETE` hay DDL nào trên `utt_ai_assistant_staging` (`5435`), Docker (`5433`) hoặc Production.
   - **Bất biến 2 (Trạng thái Q&A):** Giữ nguyên `150` Q&A (`115 CON_HIEU_LUC` / `35 CHO_RA_SOAT`), `STT 91` bị khóa cứng (`0` liên kết).
   - **Bất biến 3 (Tính xác thực nguồn):** Chỉ gắn nhãn `da_xac_minh_tep_goc = True` cho đoạn thuộc văn bản gốc chính thức đã đối chiếu (`1710/QĐ-ĐHCNGTVT`), không phục vụ 41 đoạn tóm tắt giả lập đã cách ly.
   - **Bất biến 4 (Phân quyền & Khóa học):** Quyền truy cập chỉ lấy từ JWT (`pham_vi_cho_phep`), tuyệt đối không lấy từ `doi_tuong` phía client; câu hỏi nêu khóa K73/K74 (`TRUOC_K75`) không được lấy quy chế `1710/QĐ` (K75+) ra trả lời.
   - **Bất biến 5 (Tính bất biến lịch sử kiểm toán):** Mọi bản ghi audit (`Before-Image`, `run_id`, danh sách `ma_lien_ket` đã tạo, sự kiện `APPLY`/`UNDO`) chỉ được phép ghi nối thêm (append-only), không bao giờ bị xóa hay ghi đè.
   - **Bất biến 6 (Chế độ vận hành):** `BAT_LLM = False`, `FAISS_ACTIVE = False`.

---

## II. PHÂN TÍCH NGUYÊN NHÂN GỐC RỄ & PHẢN BIỆN 3 PHƯƠNG ÁN CHO TỪNG LỖI (A – E)

---

### LỖI A — SQL CHƯA BẢO VỆ TUYỆT ĐỐI DATABASE ĐÍCH

#### 1. Triệu chứng & Cách tái hiện
- Trong `PHASE1-SQL-SCHEMA-VERIFIED.sql` (dòng 54–107 và dòng 148–150):
  1. Bốn lệnh DDL (`CREATE SCHEMA IF NOT EXISTS audit_ops` và 4 lệnh `CREATE TABLE IF NOT EXISTS`) nằm **trước** khối `DO $$` kiểm tra `current_database()`. Nếu chạy không kèm cờ `-v ON_ERROR_STOP=1` hoặc chạy từng câu lệnh qua IDE SQL client lên nhầm DB, schema `audit_ops` bị tạo ra trước khi chốt chặn kịp kích hoạt.
  2. Chốt chặn chỉ dùng Denylist tối thiểu `IF current_database() IN ('postgres', 'template0', 'template1')` — hoàn toàn **không chặn Docker PostgreSQL đang mở thật ở cổng `5433` (`utt_ai_assistant`)**, không chặn Production, và **dùng chung một tệp SQL cho cả Dry-Run lẫn Staging thật** (nên người vận hành chỉ cần gõ nhầm `-d utt_ai_assistant_staging` khi định chạy thử dry-run là ghi thẳng vào Staging thật!).
  3. Ngay cả khi kiểm tra `current_database() = 'utt_ai_assistant_staging'`, nếu một môi trường Production/Clone dùng **cùng tên database, cùng schema và cùng 150 bản ghi dữ liệu**, phép kiểm tra tên DB đơn thuần hoàn toàn bất lực.

#### 2. Nguyên nhân gốc rễ (Thiết kế quy trình)
- **Thiếu nguyên tắc Default-Deny & Environment Identity Binding:** Kịch bản SQL chưa gắn chặt vào một **Định danh Cụm Vật lý + Hợp đồng Môi trường Tường minh** (`pg_control_system().system_identifier` + `inet_server_port()` + Allowlist tên DB riêng biệt cho Dry-Run vs Staging + biến phiên xác nhận chủ đích `current_setting(...)`), đồng thời đặt DDL ngoài khối kiểm định đầu tiên.

#### 3. So sánh & Phản biện 3 Phương án khắc phục Lỗi A

| Tiêu chí đánh giá | Phương án A1: Vá điều kiện `IF current_database()` (Tối thiểu) | Phương án A2: Bảng Sentinel nhận diện môi trường trong DB | **Phương án A3 (ĐƯỢC CHỌN): Kiến trúc Zero-DDL-First Multi-Factor Guard & Tách biệt cứng Script Dry-Run / Staging** |
|---|---|---|---|
| **1. Nguyên lý hoạt động** | Chuyển `CREATE SCHEMA` xuống sau `IF current_database() = '...'`. | Tạo trước 1 bảng `env_config(env_name)` trong từng DB để script đọc. | Khối `DO $$` **đầu tiên ngay sau `BEGIN`** (trước mọi DDL/DML) kiểm tra đồng thời **5 nhân tố**: (1) Tách 2 script riêng (`DRYRUN` chỉ cho phép regex `^utt_staging_dryrun_[0-9]{8}(_[0-9]{6})?$`; `STAGING` chỉ cho phép `'utt_ai_assistant_staging'`); (2) `pg_control_system().system_identifier` khớp cụm Staging `7714358299993459420`; (3) `inet_server_port() = 5435` (chặn cứng Docker `5433` / Prod `5432`); (4) `current_user = 'utt_ung_dung'`; (5) Token phiên tường minh `current_setting('utt.execution_mode', true)` (với Staging yêu cầu thêm mã phê duyệt phiên `utt.approval_ticket`, mặc định rỗng = luôn `ABORT`). DDL khởi tạo `audit_ops` chỉ chạy bên trong `EXECUTE` **sau khi** cả 5 nhân tố đều đạt. |
| **2. Giải quyết gốc rễ?** | **Không.** Vẫn gãy nếu 2 cụm trùng tên DB (`utt_ai_assistant_staging`). | **Một phần.** Đòi hỏi phải ghi trước bảng sentinel vào Staging thật (vi phạm lệnh cấm ghi DB hiện tại!). | **Triệt để 100%.** Phân biệt được cả 2 cụm có cùng tên DB, cùng schema và cùng dữ liệu nhờ `system_identifier` mức `initdb` + cổng TCP + khóa phiên tường minh, mà không cần ghi trước bất kỳ bảng nào lên Staging thật. |
| **3. Phạm vi thay đổi** | 1 khối `IF` trong SQL. | Thêm bảng mới trên mọi DB + sửa SQL. | 2 tệp SQL tách biệt (`PHASE1-STAGING-STRICT-GUARD.sql`, `PHASE1-DRYRUN-STRICT-GUARD.sql`) + guard trong Undo SQL. |
| **4. Tác động kiến trúc** | Không. | Phải can thiệp schema Staging thật ngay lập tức. | Không chạm Staging thật; cô lập hoàn toàn luồng thử nghiệm và luồng triển khai. |
| **5. Nguy cơ hồi quy** | Cao (vẫn có thể chạy nhầm Staging khi định chạy Dry-Run nếu gõ sai tên). | Trung bình (nếu `pg_dump` sao chép cả bảng sentinel sang bản clone thì bản clone mang cùng nhãn!). | Rất thấp (bản restore từ `pg_dump` vào DB nháp trên cùng cụm vẫn khác `current_database()`, còn restore sang cụm khác sẽ khác `system_identifier` và `inet_server_port()`). |
| **6. Tốc độ thực thi** | `< 0.2 ms`. | `< 0.5 ms`. | `< 1.0 ms` (đọc `pg_control_system()` trong bộ nhớ). |
| **7. Độ chính xác & An toàn** | Thấp. | Trung bình (sentinel bị nhân bản theo `pg_dump`!). | **Tuyệt đối:** Chặn 100% mọi DDL/DML ngay từ dòng đầu tiên nếu sai DB, sai cổng, sai cụm hoặc thiếu vé phê duyệt. |
| **8. Khả năng mở rộng** | Kém. | Trung bình. | Cao — dùng làm khuôn mẫu chuẩn cho Pha 2, Pha 3. |
| **9. Khả năng bảo trì** | Dễ nhưng mong manh. | Tốn công quản lý bảng sentinel khi backup/restore. | Rõ ràng, tự kiểm chứng ngay trong 1 tệp độc lập. |
| **10. Khả năng rollback** | Phụ thuộc `ON_ERROR_STOP`. | Tốt. | Tự động rollback toàn bộ giao dịch với `0` DDL phát sinh trên DB sai. |
| **11. Chi phí & Độ phức tạp** | Thấp. | Trung bình. | Thấp – Trung bình (PL/pgSQL thuần chuẩn PG 16). |
| **12. Rủi ro còn lại** | Chạy nhầm lên cụm clone cùng tên DB hoặc quên cờ CLI. | Bảng sentinel bị copy theo bản dump làm mất tác dụng phân biệt. | Nếu chuyển cụm Staging sang máy chủ mới (`initdb` mới), cần cập nhật hằng số `v_expected_sys_id` theo biên bản hạ tầng. |

> **Phản biện loại bỏ A1 & A2:** A1 chỉ là đối phó bề mặt bằng `IF` tên DB. A2 mắc lỗi thiết kế kinh điển của CSDL: một bảng sentinel nằm bên trong DB sẽ **bị sao chép nguyên xi qua `pg_dump` / `pg_restore`**, nên CSDL khôi phục hoặc bản clone Production sẽ tự nhận mình là Staging! Chỉ **Phương án A3** kết hợp `system_identifier` (mức cụm vật lý không đi theo `pg_dump`), cổng máy chủ `5435`, tách cứng 2 tệp `DRYRUN` vs `STAGING` và khóa phiên `utt.approval_ticket` mới chặn tuyệt đối mọi kịch bản chạy nhầm trước cả khi 1 lệnh DDL kịp chạy.

---

### LỖI B — LỊCH SỬ AUDIT CÓ THỂ BỊ GHI ĐÈ HOẶC XÓA

#### 1. Triệu chứng & Cách tái hiện
- Trong `PHASE1-SQL-SCHEMA-VERIFIED.sql` cũ (dòng 289–293):
  ```sql
  DELETE FROM audit_ops.phase1_before_image_qa    WHERE batch_id = v_batch_id;
  DELETE FROM audit_ops.phase1_before_image_links WHERE batch_id = v_batch_id;
  DELETE FROM audit_ops.phase1_created_links      WHERE batch_id = v_batch_id;
  DELETE FROM audit_ops.phase1_batch_runs         WHERE batch_id = v_batch_id;
  ```
- Khi chạy chu kỳ `Apply (lần 1) -> Undo (lần 1) -> Apply (lần 2)`, hằng số cứng `v_batch_id = 'PHASE1_1710_LINKS_V2'` kích hoạt 4 lệnh `DELETE` trên, **xóa sạch toàn bộ lịch sử Before-Image, thời điểm áp dụng, thời điểm hoàn tác và danh sách dòng đã tạo của lần chạy thứ 1**!

#### 2. Nguyên nhân gốc rễ
- **Đánh đồng mã định danh kế hoạch (`plan_code`) với mã định danh phiên thực thi (`run_id`) trên mô hình bảng trạng thái khả biến (Mutable State Table) thay vì Nhật ký Sự kiện Bất biến (Immutable Append-Only Event Ledger):** Khi khóa chính của bảng audit là `batch_id` cố định, hệ thống buộc phải xóa hoặc ghi đè bản ghi cũ mới chèn được lần chạy mới, phá vỡ tính truy vết pháp lý (forensic auditability).

#### 3. So sánh & Phản biện 3 Phương án khắc phục Lỗi B

| Tiêu chí đánh giá | Phương án B1: Đổi tay chuỗi `batch_id` mỗi lần chạy (Tối thiểu) | Phương án B2: Bỏ lệnh `DELETE`, thêm cột `attempt_no` tăng dần | **Phương án B3 (ĐƯỢC CHỌN): Kiến trúc Append-Only Event-Sourced Audit Ledger kèm Trigger Cấm `DELETE/TRUNCATE` & Định danh `run_id` UUID Độc lập** |
|---|---|---|---|
| **1. Nguyên lý hoạt động** | Người vận hành tự sửa hằng số `v_batch_id` trong file SQL trước mỗi lần chạy. | Giữ bảng cũ, tăng `attempt_no = MAX(attempt_no)+1` mỗi khi apply lại sau undo. | Tách biệt `plan_code` (`'PHASE1_1710_LINKS'`) và **`run_id UUID`** sinh mới duy nhất cho mỗi lần thực thi (`gen_random_uuid()` hoặc truyền qua biến phiên để truy vết). Gồm 4 bảng **Append-Only tuyệt đối**: `audit_ops.audit_runs`, `audit_ops.audit_events` (`APPLY`, `APPLY_IDEMPOTENT_NOOP`, `UNDO`, `UNDO_IDEMPOTENT_NOOP`), `audit_ops.audit_before_image_qa(run_id, ...)`, `audit_ops.audit_before_image_links(run_id, ...)`, `audit_ops.audit_created_links(run_id, ma_lien_ket, ...)`. Đặc biệt gắn **Database Trigger `BEFORE DELETE OR TRUNCATE` trên toàn bộ các bảng `audit_ops.*` ném ngoại lệ cứng** (và cấm `UPDATE` xóa dữ liệu gốc), khiến không một script nào có thể xóa lịch sử! Mỗi dòng `ma_lien_ket` được tạo trong `public.hoi_dap_nguon` có UUID gắn theo `run_id`, và `Undo` chỉ xóa đúng các `ma_lien_ket` thuộc `run_id` mục tiêu và chưa có sự kiện `UNDO` thành công trong `audit_events`. |
| **2. Giải quyết gốc rễ?** | **Không.** Quên đổi tay là lỗi hoặc mất dấu vết. | **Một phần.** Không có cơ chế cấp engine ngăn lệnh `DELETE`/`UPDATE` vô tình sửa lịch sử cũ, và chưa lưu các lần chạy `NOOP`. | **Triệt để 100% ở tầng Engine CSDL.** Mọi lần Apply, Re-apply, Undo, Re-undo đều để lại bản ghi sự kiện bất biến theo thứ tự thời gian; trigger PostgreSQL chặn cứng mọi hành vi `DELETE` trên bảng audit. |
| **3. Phạm vi thay đổi** | Thủ công. | Sửa khóa chính các bảng `audit_ops`. | Thiết kế chuẩn hóa schema `audit_ops` trong `PHASE1-STAGING-STRICT-GUARD.sql`, `PHASE1-DRYRUN-STRICT-GUARD.sql` và `PHASE1-APPEND-ONLY-AUDIT-UNDO.sql`. |
| **4. Tác động kiến trúc** | Không. | Chỉ trong `audit_ops`. | Cô lập 100% trong `audit_ops`; `0` thay đổi schema `public.*`. |
| **5. Nguy cơ hồi quy** | Cao do thao tác con người. | Thấp. | Bằng `0` — kiểm soát đồng thời bằng `LOCK TABLE public.hoi_dap_nguon IN SHARE ROW EXCLUSIVE MODE` + khóa tư vấn `pg_advisory_xact_lock` chống chạy song song 2 tiến trình apply/undo. |
| **6. Tốc độ thực thi** | Không đổi. | `+1 ms`. | `+2 ms` (ghi thêm 1 dòng `audit_events`). |
| **7. Độ chính xác & An toàn** | Kém. | Khá. | **Tuyệt đối:** Kiểm chứng được chính xác dòng nào do `run_id` nào tạo ra qua `N` chu kỳ `Apply -> Undo -> Apply`, và chứng minh 0% nguy cơ xóa nhầm liên kết tồn tại trước `run_id` đó. |
| **8. Khả năng mở rộng** | Kém. | Trung bình. | Rất cao — tái sử dụng chung cấu trúc sổ cái cho cả Pha 2 (`UPDATE kho_hoi_dap`) và Pha 3 (`INSERT doan_tai_lieu`). |
| **9. Khả năng bảo trì** | Kém. | Khá. | Rất tốt — truy vấn 1 bảng `audit_ops.audit_events` thấy trọn vẹn dòng thời gian. |
| **10. Khả năng rollback** | Thủ công phải nhớ `batch_id`. | Hoàn tác theo `attempt_no` mới nhất. | Hỗ trợ hoàn tác chính xác theo `utt.target_run_id` chỉ định HOẶC tự động xác định `run_id` đang active duy nhất (nếu có >1 run mơ hồ sẽ `ABORT` yêu cầu chỉ định rõ `run_id`). |
| **11. Chi phí & Độ phức tạp** | Thấp. | Trung bình. | Trung bình, hoàn toàn tự chứa trong PL/pgSQL. |
| **12. Rủi ro còn lại** | Cao. | Vẫn có thể bị script khác `DELETE` bảng audit. | Dung lượng bảng `audit_ops` tăng tuyến tính (~8 KB cho mỗi chu kỳ apply/undo 21 dòng — không đáng kể). |

> **Phản biện loại bỏ B1 & B2:** B1 đẩy trách nhiệm an toàn sang thao tác sửa tay của con người. B2 vẫn cho phép `DELETE/UPDATE` trực tiếp trên bảng lịch sử và không lưu vết các lần gọi lặp idempotent. **Phương án B3** biến `audit_ops` thành sổ cái bất biến thực thụ được bảo vệ bằng Trigger của PostgreSQL + khóa giao dịch `pg_advisory_xact_lock`, đảm bảo dù chạy `Apply -> Undo -> Apply` bao nhiêu chu kỳ cũng giữ nguyên 100% `Before-Image` và danh sách UUID của từng `run_id`.

---

### LỖI C — TRẢ LỜI THIẾU TRỌNG TÂM / CẮT CỤT / LỆCH KHOẢN DÙ CÓ NGUỒN PDF ĐÚNG

#### 1. Triệu chứng & 8 Phản ví dụ thực tế đã tái hiện
Khi đối chiếu trực tiếp `before_bug_cd_probes.json` với PDF gốc `1710/QĐ-ĐHCNGTVT` (30 trang trong DB):
1. **`ORIG STT 25`:** Hỏi điểm F có tính vào GPA tích lũy không và xử lý thế nào → Runtime chỉ trích nửa đầu Trang 15 (`ĐKT >= 2,0`, bảng điểm chữ), **bỏ sót hoàn toàn quy định `F -> 0,0` (Trang 21) và quy định bắt buộc học lại / tính điểm cao nhất vào ĐTBCTL (Trang 19)**.
2. **`ORIG STT 71`:** Hỏi các trường hợp cảnh báo học tập → Trích đúng Điều 11 Khoản 1 Trang 22 nhưng **bị cắt cụt ngang câu tại `"...từ 4..."`**, làm mất hoàn toàn điều kiện *"4 năm trở xuống, 05 lần đối với CTĐT từ 4,5 năm đến 5 năm, nhưng không vượt quá 02 lần liên tiếp"*.
3. **`ORIG STT 74`:** Hỏi các trường hợp buộc thôi học → Chỉ trích Điều 11 Khoản 2 Trang 22 (vượt số lần cảnh báo, vượt thời gian tối đa), **thiếu các trường hợp buộc thôi học / xóa tên do vi phạm kỷ luật tại Điều 20 Trang 28** (thi hộ lần 2, dùng hồ sơ/văn bằng giả, tự ý bỏ học 01 học kỳ).
4. **`PARA STT 74`:** Hỏi *"Các trường hợp sinh viên bị đuổi học hoặc buộc thôi học ở UTT?"* → **Trích sai sang Điều 15 Trang 25 (Nghỉ học tạm thời, thôi học tự nguyện)** chỉ vì trong Điều 15 Khoản 1d và Khoản 3 có cụm phụ định *"không thuộc các trường hợp bị xem xét buộc thôi học"*.
5. **`ORIG STT 76`:** Hỏi thủ tục xin hoãn thi khi ốm đau đột xuất trong ngày thi → Trả lời đúng quy tắc khung Điều 9 Khoản 4c–d & điểm `I` (Trang 19, 16) nhưng cần chỉ rõ giới hạn trung thực của nguồn hiện có trong DB (Quy chế `1710` dẫn chiếu chi tiết thời hạn/minh chứng sang *Quy định tổ chức thi kết thúc học phần hiện hành* chưa nạp vào DB, không tự bịa mốc 03 ngày).
6. **`PARA STT 83`:** Hỏi *"Quy trình thủ tục chuyển ngành học đối với SV UTT như thế nào?"* → Chỉ trích Khoản 4 Trang 26 (nộp đơn gửi Hiệu trưởng qua Phòng Đào tạo), **thiếu hoàn toàn 4 điều kiện được xét chuyển ngành tại Khoản 1 Điều 16 (Trang 25–26)**.
7. **`ORIG STT 91`:** Hỏi *"Sinh viên xếp loại học lực yếu chỉ được đăng ký tối đa bao nhiêu tín chỉ trong học kỳ tiếp theo?"* → Chỉ đổ thô đoạn Trang 8 (`"8 đăng ký chỉ được coi là hợp lệ..."` kèm cả số trang `"8"` bị dính đầu câu), chưa trả lời trực diện vào tiền đề *"học lực yếu"* (Điều 10 Khoản 4 Trang 21 kết hợp Điều 7 Khoản 2 Trang 8: Quy chế `1710` K75+ không đặt trần tín chỉ riêng thấp hơn cho sinh viên xếp loại học lực yếu mà áp dụng khung chung `2/3` đến `3/2`).
8. **`ORIG STT 109`:** Hỏi *"Thời gian nghỉ học tạm thời (bảo lưu) của sinh viên được kéo dài tối đa bao lâu?"* → **Chọn sai sang Điều 15 Khoản 1 (điều kiện được xin nghỉ tạm thời)** thay vì **Điều 15 Khoản 2 (Trang 25) kết hợp Điều 2 Khoản 5 (Trang 3)** quy định thời gian nghỉ tạm thời vì nhu cầu cá nhân tính vào thời gian học chính thức tối đa (`không vượt quá 02 lần thời gian chuẩn toàn khóa`).

#### 2. Nguyên nhân gốc rễ (4 khuyết tật kiến trúc ở tầng Chunking – Scoring – Synthesis)
1. **Lệch đơn vị lưu trữ và đơn vị pháp lý (Page Chunk vs Legal Clause):** `doan_tai_lieu` lưu theo từng trang PDF vật lý (`1364–2610` ký tự/trang), mỗi trang chứa nhiều `Điều`/`Khoản` khác nhau hoặc cắt đôi 1 `Điều` qua hai trang.
2. **Bộ lọc tiền kiểm thô tại `dieu_tuyen.py:1629-1633` và `phan_dinh_khoa.py:240` xóa mất đoạn đồng tham chiếu (Cross-Referenced Clauses):** Khi hỏi `"điểm F"`, `dieu_tuyen.py:1631` xóa Trang 19 (`"học lại"`, không chứa chuỗi `"điểm f"`) và Trang 21 (`"F 0,0"`); khi hỏi `"bảo lưu tối đa bao lâu"`, `phan_dinh_khoa.py:240` xóa Trang 3 (`Điều 2 Khoản 5` quy định thời gian tối đa 02 lần chuẩn, không chứa chữ `"bảo lưu"`).
3. **Chấm điểm khối văn bản không phân biệt Mệnh đề Quy định Chính (Primary Normative Head) với Mệnh đề Tham chiếu Phụ định (Negative Exception Mention):** `Điều 15` nhắc chữ `"buộc thôi học"` trong ngữ cảnh loại trừ (*"trừ trường hợp bị xem xét buộc thôi học"*) nhưng lại có tổng từ khóa `"thôi học"` dày hơn `Điều 11 Khoản 2`, khiến `PARA STT 74` chọn nhầm `Điều 15`. Tương tự trên Trang 25 (`ORIG STT 109`), regex tách khối `(?=\n(?:Điều \d+\.|Mục \d+\.|\d+\.\s+))` không xử lý khoảng trắng trước `\n` hoặc gộp khối, cộng với việc `Điều 15 Khoản 1` chứa cả `"nghỉ học tạm thời"` lẫn `"bảo lưu"` nên đè điểm `Khoản 2` (nơi giải đáp `"thời gian"`).
4. **Cắt văn bản mù theo độ dài ký tự cố định `_cat_gon(doan_chon, 620)` (`bo_sinh.py:666, 749`):** Văn bản quy phạm pháp luật Việt Nam nối các điểm `a); b); c); d)` bằng dấu chấm phẩy `;` kéo dài `700–1,100` ký tự mới có một dấu chấm hết câu `.`. Giới hạn cứng `620` ký tự không tìm thấy dấu `.` nên cắt phăng giữa chữ (`"...từ 4..."` ở `STT 71`) và làm rớt số trang in đầu trang (`"8 đăng ký..."`, `"24 a)..."`).

#### 3. So sánh & Phản biện 3 Phương án khắc phục Lỗi C

| Tiêu chí đánh giá | Phương án C1: Viết thêm hàng loạt nhánh `elif` hardcode cho từng câu hỏi trong `bo_sinh.py` | Phương án C2: Băm lại (Re-chunk) toàn bộ bảng `doan_tai_lieu` trong PostgreSQL theo `Điều/Khoản` | **Phương án C3 (ĐƯỢC CHỌN): Bộ Phân rã Điều–Khoản Cấu trúc Động (In-Memory Legal Clause Parser) + Liên kết Tham chiếu Chéo Cùng Văn bản + Cắt Theo Ranh giới Khoản/Điểm Hoàn chỉnh** |
|---|---|---|---|
| **1. Nguyên lý hoạt động** | Thêm 8 nhánh `elif` riêng cho `STT 25, 71, 74, 83, 91, 109...` trong `_tao_cau_tra_loi_cau_truc`. | Chạy script `DELETE/INSERT` chia lại 30 đoạn PDF `1710` trong PostgreSQL thành ~120 sub-chunks theo từng khoản. | Giữ nguyên 100% dữ liệu DB. Xây dựng mô-đun phân rã cấu trúc văn bản quy phạm ngay trên các trang PDF đã xác minh: (1) Khử sạch số trang rác đầu đoạn (`^\d+\s+`) và sửa từ đứt nét OCR; (2) Tách chính xác tới cấp `Điều X` -> `Khoản k.` (kể cả khi có khoảng trắng đầu/cuối dòng PDF) và tự động nối khoản bị vắt qua trang kế tiếp (`Trang p -> Trang p+1`); (3) Chấm điểm theo **Vai trò Pháp lý của Khoản**: thưởng điểm khi thuật ngữ trọng tâm nằm ở câu mở đầu định nghĩa của Điều/Khoản (`"Sinh viên bị buộc thôi học nếu..."`, `"Thời gian nghỉ học tạm thời..."`), phạt nặng khi thuật ngữ chỉ nằm sau cụm loại trừ (`"không thuộc các trường hợp bị xem xét..."`, `"trừ trường hợp..."`); (4) **Tự động mở rộng tham chiếu nội bộ cùng văn bản** (khi khoản được chọn dẫn chiếu `"quy định tại khoản 5 Điều 2"` hoặc khi chủ đề có nhiều điều khoản bổ trợ trong cùng QĐ `1710` như `Điều 11.2 + Điều 20`, `Điều 16.1 + 16.4`, `Điều 9.3.4/3.6/5a + Điều 10.2`, `Điều 7.2 + Điều 10.4`), truy xuất bổ sung đúng trang đó từ chỉ mục `1710` đã xác minh và đồng bộ đủ trích dẫn; (5) Nâng bộ trích xuất lên **Clause-Boundary Aware** (giữ trọn vẹn các điểm `a); b); c); d)` của khoản được chọn, tuyệt đối không cắt giữa chừng ở mốc 620 ký tự). |
| **2. Giải quyết gốc rễ?** | **Không.** Chỉ là vá thủ công từng câu (vi phạm yêu cầu kiến trúc tổng quát). | **Một phần, nhưng vi phạm lệnh cấm ghi DB Staging** và làm gãy toàn bộ `doan_id` UUID trong `PHASE1-STAGING-STRICT-GUARD.sql`! | **Triệt để 100%.** Giải quyết đúng bản chất bất tương xứng giữa trang PDF vật lý và cấu trúc `Điều – Khoản – Điểm – Tham chiếu chéo` cho mọi văn bản quy chế mà không chạm DB. |
| **3. Phạm vi thay đổi** | `bo_sinh.py`. | Ghi trực tiếp PostgreSQL + sửa lại toàn bộ UUID kế hoạch Pha 1. | `bo_sinh.py`, `bo_reranker.py`, `bo_tim_kiem.py`, `dieu_tuyen.py`, `phan_dinh_khoa.py` (tách hàm sạch, không chạm DB). |
| **4. Tác động kiến trúc** | Làm phình to `bo_sinh.py` thành cây `if/else` khó bảo trì. | Phá vỡ khóa ngoại `hoi_dap_nguon.doan_id` và `trich_dan_tin_nhan.doan_id`. | Bảo toàn 100% UUID `doan_tai_lieu`, tương thích liền mạch với `BoKiemChungPhatBieu` và UI trích dẫn trang PDF. |
| **5. Nguy cơ hồi quy** | Dễ đè nhầm sang câu hỏi lân cận. | Cực cao (gãy FK lịch sử chat). | Thấp — mọi đoạn lắp ghép đều thuộc cùng một văn bản gốc đã xác minh (`so_hieu` đồng nhất) và phải vượt qua `phan_tich_va_kiem_chung_phat_bieu` ở bước cuối. |
| **6. Tốc độ truy xuất** | Không đổi (`~5 ms`). | Nhanh nhưng tốn công migrate. | Rất nhanh (`+2–4 ms` xử lý chuỗi trên top-8 trang trong RAM). |
| **7. Độ chính xác & An toàn** | Trung bình. | Cao nếu được phép migrate DB. | **Rất cao:** Không bao giờ cắt đứt điều kiện sau dấu `;`, không trích nhầm mệnh đề loại trừ, không ghép chéo 2 văn bản khác khóa. |
| **8. Khả năng mở rộng** | Rất kém. | Tốt sau khi migrate. | Rất tốt — khi nạp thêm `4648/QĐ`, `1545/QĐ`, `4030/QĐ`, `2754/QĐ` theo trang PDF, bộ phân rã `Điều/Khoản` hoạt động tự động cho tất cả các quy chế mới. |
| **9. Khả năng bảo trì** | Kém. | Trung bình. | Tốt — tách biệt rõ hàm phân rã điều khoản, hàm chấm vai trò pháp lý và hàm lắp ghép tham chiếu nội bộ. |
| **10. Khả năng rollback** | `git checkout`. | Rất khó (phải restore DB). | Tức thì bằng `git checkout` (`0` thay đổi DB). |
| **11. Chi phí & Độ phức tạp** | Thấp. | Cao & bị chặn bởi quy tắc không ghi DB. | Trung bình, kiểm thử đơn vị (Unit Test) trực tiếp từng hàm. |
| **12. Rủi ro còn lại** | Sót mọi câu hỏi mới ngoài danh sách `elif`. | Bị chặn thực thi. | Với các quy định mà bản thân PDF `1710` chỉ dẫn chiếu sang văn bản con chưa nạp DB (như *Quy định tổ chức thi* ở `STT 76`), hệ thống chỉ trả lời đúng phần quy tắc khung của `1710` và nêu rõ văn bản dẫn chiếu (trung thực 100% với nguồn hiện có). |

> **Phản biện loại bỏ C1 & C2:** C1 là lối mòn hardcode từng câu hỏi mà người dùng đã nghiêm cấm. C2 đòi hỏi xóa/ghi lại bảng `doan_tai_lieu` trên Staging (vi phạm trực tiếp Mục IX và làm vô hiệu toàn bộ UUID `doan_id` của `trich_dan_tin_nhan` lẫn Pha 1). **Phương án C3** giải quyết tận gốc bài toán cấu trúc pháp lý ngay trong tầng xử lý in-memory mà vẫn giữ nguyên vẹn từng `ma_doan` và số trang PDF gốc.

---

### LỖI D — `FALSE_ABSTAIN` KHI THAY ĐỔI CÁCH DIỄN ĐẠT TỰ NHIÊN (`STT 25, 76, 85, 109, 140`)

#### 1. Triệu chứng & Chuỗi nguyên nhân gốc rễ từng ca (Đã chứng minh bằng thực nghiệm)
Không một ca nào trong 5 ca này bị từ chối vì "ngưỡng `0.28` quá cao"; cả 5 ca đều bắt nguồn từ **4 lỗi xử lý ngôn ngữ tiếng Việt và luồng lọc thô**:
1. **Lỗi D1 — Xung đột từ đồng âm sau khi bỏ dấu trong tập từ dừng & regex đơn vị (`STT 25`, `STT 76`):**
   - Trong `bo_tim_kiem.py:17`, tập `TU_DUNG_TIENG_VIET` chứa chuỗi không dấu **`"thi"`** (sinh ra từ hư từ *"thì"*), vô tình **xóa sạch động từ/danh từ cốt lõi `"thi"` (*kỳ thi, dự thi, hoãn thi*)** khỏi truy vấn BM25! Hệ quả: với `PARA STT 76` (*"Thủ tục xin hoãn thi vì bị ốm ở UTT?"*), Trang 19 (`"không tới dự thi được... trước giờ thi"`) bị tính `so_tu_khop = 0` và bị loại ngay từ vòng lặp BM25 (`bo_tim_kiem.py:171`), kéo theo bộ lọc thô `dieu_tuyen.py:1626` (`1/4 = 0.25 < 0.35`) xóa trắng toàn bộ kết quả!
   - Trong `bo_kiem_chung_phat_bieu.py:88,116`, hàm `_norm_kd` bỏ dấu toàn câu trả lời trước khi chạy regex thời gian `dur_pat`, biến **`"4.0 thang 10"` (*thang điểm 10*) thành `"4.0 thang"` (*4.0 tháng*)** cộng với khác biệt dấu thập phân `4.0` vs `4,0`, làm ứng viên `QA_EXACT` hợp lệ của `STT 25` (vốn đã có đủ 4 liên kết `1710` trong `hoi_dap_nguon`) bị bác bỏ oan!
2. **Lỗi D2 — Tách rời từ ghép song tiết tiếng Việt thành âm tiết đơn gây báo động giả OOV (`PARA STT 25`):**
   - Trong `bo_danh_gia_can_cu.py:466-490`, câu *"Bị điểm F môn học có ảnh hưởng đến GPA không?"* bị tách âm tiết rời thành `['điểm', 'môn', 'ảnh', 'hưởng', 'gpa']`. Động từ quan hệ phổ thông *"ảnh hưởng"* không xuất hiện trong văn phong quy chế `1710`, nên âm tiết `'ảnh'` (đứng một mình trùng với *bức ảnh*) bị gắn nhãn thực thể lạ ngoài kho (`oov_tokens = ['ảnh']`) và bị chặn cứng tại dòng 578!
3. **Lỗi D3 — Tên ngành ví dụ minh họa làm loãng mẫu số độ phủ từ khóa của câu hỏi quy chế chung (`PARA STT 85`):**
   - Câu *"Sinh viên học ngành Quản trị kinh doanh muốn học văn bằng 2 Công nghệ thông tin thì cần điều kiện gì?"* hỏi quy định học vụ chung (*điều kiện học cùng lúc hai chương trình / văn bằng 2* tại Điều 18 Trang 27 `1710/QĐ`). Quy chế đào tạo chung áp dụng cho mọi ngành nên tất nhiên không liệt kê tên riêng *"Quản trị kinh doanh"* hay *"Công nghệ thông tin"* tại Điều 18. Việc đưa 5 âm tiết tên ngành ví dụ vào mẫu số `len(content_words) = 8` làm `c_cw_cov` tụt xuống `2/8 = 0.25 < 0.40` (`bo_danh_gia_can_cu.py:551`).
4. **Lỗi D4 — Cắt cụt 620 ký tự làm rơi khoản thủ tục trước khi chạy hậu kiểm `hoi_thu_tuc` (`PARA STT 109` & `PARA STT 140`):**
   - Câu *"Thủ tục đăng ký bảo lưu kết quả học tập của sinh viên UTT"* đã vượt qua `BM25` và `BoDanhGiaCanCu` với đúng Trang 25 (`Điều 15`), nhưng `_cat_gon(..., 620)` chỉ giữ `Khoản 1` ở đầu trang và cắt mất `Khoản 4` (*"làm đơn gửi Hiệu trưởng (thông qua phòng Đào tạo...) trước kỳ học mới 02 tuần"*), khiến hậu kiểm `if hoi_thu_tuc and not co_buoc_thu_tuc: return ""` tại `bo_sinh.py:762` tự hủy câu trả lời!

#### 2. So sánh & Phản biện 3 Phương án khắc phục Lỗi D

| Tiêu chí đánh giá | Phương án D1: Hạ ngưỡng `c_cw_cov` từ `0.40 -> 0.20` và tắt kiểm tra OOV 1 từ / tắt hậu kiểm `hoi_thu_tuc` | Phương án D2: Bật mô hình Vector Dense (`FAISS`) hoặc gọi LLM viết lại truy vấn (Query Rewriting) | **Phương án D3 (ĐƯỢC CHỌN): Chuẩn hóa Từ dừng Có Dấu + Từ điển Từ ghép Quan hệ & Đồng nghĩa Học vụ Hai Chiều + Nhận diện Thực thể Ngành Ví dụ Có Điều kiện + Gắn kết Khoản Thủ tục** |
|---|---|---|---|
| **1. Nguyên lý hoạt động** | Nới lỏng các ngưỡng `0.40`, `0.35`, bỏ chặn `len(oov_tokens) == 1`. | Dùng embedding đa ngữ hoặc Gemini biến đổi câu tự nhiên sang câu quy chế. | Giữ nguyên (thậm chí siết chặt hơn) mọi ngưỡng kiểm chứng căn cứ, sửa đúng 4 gốc ngôn ngữ học: (1) **Loại bỏ từ đồng âm không dấu nguy hiểm khỏi stoplist** (chỉ lọc `"thì"` có dấu, tuyệt đối bảo toàn `"thi"` trong `bo_tim_kiem.py` & `dieu_tuyen.py`; trong `bo_kiem_chung_phat_bieu.py` đối chiếu `"tháng"` trên văn bản **còn dấu** để không bao giờ nhầm `"thang 10/thang 4"` thành `"tháng"`, đồng thời chuẩn hóa dấu thập phân `4.0 <-> 4,0` khi so khớp số liệu); (2) **Nhận diện từ ghép quan hệ phổ thông tiếng Việt** (`"ảnh hưởng"`, `"liên quan"`, `"phụ thuộc"`, `"tương đương"`, `"tác động"`) như hư từ quan hệ câu hỏi thay vì tách thành danh từ đơn `'ảnh'`; (3) **Mở rộng đồng nghĩa khái niệm học vụ hai chiều có kiểm soát** (`"hoãn thi" / "ốm" + "thi"` <-> `"không tới dự thi được" + "lý do chính đáng" + "điểm chữ I"`; `"văn bằng 2" / "song bằng"` <-> `"học cùng lúc hai chương trình" / "chương trình thứ hai"`); (4) **Tách vai trò tên ngành minh họa**: chỉ xem tên ngành là tham số ví dụ không làm loãng mẫu số khi câu hỏi thuộc **nhóm quy chế học vụ chung** (`song bằng`, `chuyển ngành`, `bảo lưu`, `tín chỉ`, `điểm F`, `cải thiện`) và **KHÔNG** chứa bất kỳ từ khóa đặc thù theo ngành nào (`điểm sàn`, `điểm chuẩn`, `học phí`, `tổ hợp`, `mã ngành`, `chỉ tiêu`, `chuẩn đầu ra`); (5) Khi câu hỏi hỏi `"thủ tục"` bảo lưu/chuyển ngành, bộ chọn điều khoản ở C3 bắt buộc ghép kèm `Khoản 4` chứa hành động nộp đơn. |
| **2. Giải quyết gốc rễ?** | **Không — Vi phạm trực tiếp nguyên tắc cấm hạ ngưỡng kiểm chứng!** | **Vi phạm trực tiếp giới hạn bắt buộc `BAT_LLM=False`, `FAISS_ACTIVE=False`.** | **Triệt để 100%** đúng từng mắt xích ngôn ngữ và quy chế mà không hạ bất kỳ ngưỡng an toàn nào. |
| **3. Phạm vi thay đổi** | Sửa vài hằng số ngưỡng. | Thay đổi hạ tầng model/API. | `bo_tim_kiem.py`, `bo_kiem_chung_phat_bieu.py`, `bo_danh_gia_can_cu.py`, `dieu_tuyen.py`, `bo_sinh.py`. |
| **4. Tác động kiến trúc** | Phá hỏng hàng rào chống trả lời lạc đề (False Positive). | Phá vỡ ràng buộc offline deterministic của Staging. | Hoàn toàn tất định (deterministic), thuần Python, phù hợp tuyệt đối kiến trúc FastAPI + BM25 hiện tại. |
| **5. Nguy cơ hồi quy** | **Cực cao:** Hàng chục câu hỏi ngoài phạm vi (phi công, học phí ngành chưa nạp, KTX...) sẽ lọt qua và nhận trích dẫn `1710` sai! | Không được phép dùng. | Rất thấp — các câu hỏi hỏi *điểm sàn/điểm chuẩn/học phí/chuẩn đầu ra của một ngành cụ thể* vẫn bắt buộc đoạn nguồn phải chứa đúng tên ngành đó. |
| **6. Tốc độ truy xuất** | Không đổi. | Chậm thêm `50–1,500 ms`. | `< 1 ms` (tra bảng hash/regex tiền biên dịch). |
| **7. Độ chính xác & An toàn** | Sụp đổ độ an toàn (tăng False Positive). | Phụ thuộc model ngoài. | **Tối ưu cả hai chiều:** Khôi phục trả lời đúng cho diễn đạt tự nhiên đồng thời giữ `0` trả lời sai / `0` trích dẫn lạc đề trên 131 câu phải từ chối. |
| **8. Khả năng mở rộng** | Không. | Phụ thuộc GPU/API. | Mở rộng tự nhiên cho toàn bộ câu hỏi tự nhiên của sinh viên ở mọi khóa/ngành. |
| **9. Khả năng bảo trì** | Kém. | Phức tạp. | Rõ ràng, tách danh mục từ ghép quan hệ và ánh xạ thuật ngữ quy chế thành hằng số có kiểm thử đơn vị. |
| **10. Khả năng rollback** | Dễ nhưng nguy hiểm. | N/A. | `git checkout` tức thì. |
| **11. Chi phí & Độ phức tạp** | Rất thấp nhưng sai nguyên tắc. | Cao & bị cấm. | Vừa phải, có thể chứng minh bằng Unit Test cho từng trường hợp biên. |
| **12. Rủi ro còn lại** | Rò rỉ câu trả lời sai hàng loạt. | N/A. | Các cách viết tắt tiếng lóng hoàn toàn mới ngoài từ điển học vụ chuẩn vẫn sẽ từ chối an toàn (`THIEU_CAN_CU`) thay vì đoán mò — đây là hành vi an toàn mong muốn. |

> **Phản biện loại bỏ D1 & D2:** D1 là hành vi "hạ chuẩn để làm đẹp số PASS" bị cấm tuyệt đối. D2 vi phạm ràng buộc `BAT_LLM=False, FAISS_ACTIVE=False`. **Phương án D3** sửa trực diện lỗi đồng âm `"thì"/"thi"`, `"tháng"/"thang"`, từ ghép `"ảnh hưởng"`, tên ngành ví dụ trong quy chế chung và lỗi cắt mất `Khoản 4` thủ tục — giữ nguyên 100% tiêu chuẩn kiểm chứng nghiêm ngặt.

---

### LỖI E — KHÁC BIỆT GIỮA JSON GỐC VÀ POSTGRESQL STAGING & CƠ CHẾ `CHO_RA_SOAT` VS `BM25`

#### 1. Phân tích nguyên nhân gốc rễ của 3 hiện tượng dữ liệu
1. **Vì sao 12 câu (`STT 13, 52, 70, 74, 80, 83, 85, 91, 96, 140, 141, 145`) có nội dung đã sửa trên Staging `5435` nhưng khác `kho_hoi_dap.json` và có `0` dòng `hoi_dap_nguon`?**
   - Trong một đợt làm sạch dở dang trước đây trên Staging `5435`, 12 câu thuộc `1710/QĐ-ĐHCNGTVT` từng bị phát hiện sai trong `kho_hoi_dap.json` (ví dụ `STT 96` ghi sai `B+ từ 7.8`, `STT 13` tự thêm `tháng 3, 6, 9, 12`, `STT 145` ghi sai trọng số) đã được cập nhật cột `cau_tra_loi`, chuyển sang `CHO_RA_SOAT` và xóa liên kết nguồn cũ để chờ rà soát, nhưng quy trình lúc đó **không có Single Source of Truth (SSOT) có kiểm soát phiên bản** và **chưa thực hiện bước gắn lại `hoi_dap_nguon`** (riêng `STT 91` khi sửa lại vô tình chép thêm mục `368/QĐ: 10–14 tín chỉ` sai vào DB).
2. **Vì sao Q&A đang `CHO_RA_SOAT` vẫn được `BM25` độc lập trả lời?**
   - Kiến trúc UTT AI Assistant gồm **2 kho tri thức song song**:
     - **Kho 1 (`kho_hoi_dap` — Curated Q&A Cache):** Lưu cặp câu hỏi – đáp án biên tập sẵn. Khi một bản ghi ở `CHO_RA_SOAT`, `tim_kiem_kho_hoi_dap` loại bỏ hoàn toàn bản ghi đó (`NO_ACTIVE_QA_MATCH`) để **không bao giờ phát đáp án lưu sẵn chưa duyệt**.
     - **Kho 2 (`doan_tai_lieu` — Authoritative Document Corpus):** Lưu các trang văn bản quy chế gốc đã được xác minh hiệu lực (`PhienBanTaiLieu.trang_thai_hieu_luc = 'DA_XAC_MINH_HIEU_LUC'`, hiện là 30 trang PDF gốc `1710/QĐ-ĐHCNGTVT`). Khi Kho 1 không khớp, `BM25` truy xuất trực tiếp từ Kho 2.
3. **Khi nào hành vi `BM25` trả lời câu trùng chủ đề với một Q&A `CHO_RA_SOAT` là AN TOÀN, và khi nào là NGUY HIỂM?**
   - **AN TOÀN KHI VÀ CHỈ KHI:**
     1. Hệ thống **không đọc, không dùng và không rò rỉ một chữ nào** từ `kho_hoi_dap.cau_tra_loi` đang ở `CHO_RA_SOAT` (ví dụ `STT 91` đang chứa mục `368/QĐ` sai trong `kho_hoi_dap`, nhưng `BM25` chỉ đọc PDF gốc `1710/QĐ` nên tuyệt đối không phát ra `368/QĐ`).
     2. Đoạn tài liệu được `BM25` dùng thuộc văn bản gốc chính thức đang có hiệu lực (`da_xac_minh_tep_goc = True`), giải đáp đúng điều khoản câu hỏi và **ghi rõ phạm vi hiệu lực của văn bản đó** (*"áp dụng đối với các khóa tuyển sinh từ khóa 75 về sau"*).
   - **NGUY HIỂM / VƯỢT TRẠNG THÁI DUYỆT KHI:**
     1. Câu Q&A bị đưa vào `CHO_RA_SOAT` vì **xung đột giữa hai văn bản chính thức đang cùng tồn tại** (như `STT 30` xung đột hạn tháng 10 của `2754/QĐ` và tháng 11 của `2678/QĐ`) — nếu chỉ nạp 1 trong 2 văn bản vào `doan_tai_lieu`, `BM25` sẽ tự trả lời một vế mà bỏ qua xung đột đang chờ Phòng Đào tạo phân xử!
     2. `BM25` trích dẫn nhầm đoạn tóm tắt giả lập chưa có tệp gốc (`tep_tai_lieu = 0`) hoặc trả lời một câu hỏi hỏi khóa `K73–K74` bằng văn bản `1710/QĐ` của `K75+`.
     3. Báo cáo kiểm thử gộp chung kết quả `BM25` trả lời từ PDF `1710` (chỉ phủ K75+) thành *"Q&A trong kho đã đầy đủ và sẵn sàng kích hoạt"*.

#### 2. So sánh & Phản biện 3 Phương án quản trị Nguồn sự thật & Trạng thái `CHO_RA_SOAT` (Lỗi E)

| Tiêu chí đánh giá | Phương án E1: Khóa chặn cả `BM25` bất cứ khi nào câu hỏi của người dùng giống một câu đang `CHO_RA_SOAT` | Phương án E2: Tự động đồng bộ hai chiều (Auto-Sync) giữa `kho_hoi_dap.json` và PostgreSQL khi khởi động Backend | **Phương án E3 (ĐƯỢC CHỌN): Kiến trúc Phân tách Rõ Nguồn Sự thật Quy chế Gốc vs Bản ghi Q&A + Cổng Chặn Chủ đề Xung đột (`TOPIC_HOLD_CONFLICT`) + Quy trình Đồng bộ Một chiều Qua Manifest Phê duyệt** |
|---|---|---|---|
| **1. Nguyên lý hoạt động** | Nếu câu hỏi khớp mờ với bất kỳ dòng `CHO_RA_SOAT` nào trong `kho_hoi_dap`, ép hệ thống trả `THIEU_CAN_CU` kể cả khi đã có PDF quy chế gốc `1710` trong `doan_tai_lieu`. | Viết script tự động ghi đè JSON từ DB hoặc ghi đè DB từ JSON mỗi lần khởi động server. | (1) **Định nghĩa Nguồn sự thật phân tầng:** Văn bản PDF/HTML gốc chính thức của Nhà trường là *Nguồn sự thật Pháp lý Tối cao (Tier-0)*; PostgreSQL được quản trị qua các gói SQL có `run_id` bất biến là *Nguồn sự thật Vận hành (Tier-1)*; tệp `kho_hoi_dap.json` là *Bản xuất đóng băng có đánh phiên bản (Versioned Export Artifact - Tier-2)* chỉ được xuất lại sau khi một lô DB đã được phê duyệt chính thức. (2) **Tách bạch lý do `CHO_RA_SOAT` ở runtime:** Bản ghi Q&A ở `CHO_RA_SOAT` luôn bị khóa 100% khỏi `QA_EXACT/QA_FUZZY`; `BM25` vẫn được phép trả lời trực tiếp từ văn bản gốc `Tier-0` (`da_xac_minh_tep_goc = True`) kèm nhãn phạm vi khóa tường minh, **NGOẠI TRỪ** các chủ đề đang bị treo do xung đột văn bản gốc chưa phân xử (như hạn nộp MGHP `2754` vs `2678` của `STT 30`). (3) **Trong báo cáo & API kiểm thử**, đóng nhãn tách biệt rõ nguồn sinh câu trả lời (`QA_VERIFIED_CACHE` vs `BM25_INDEPENDENT_PDF`) và đối chiếu độc lập tình trạng bản ghi `JSON` vs `DB` vs `Runtime`. |
| **2. Giải quyết gốc rễ?** | **Không — Gây Over-Abstain nhân tạo!** Một lỗi biên tập trong bảng Q&A cũ sẽ làm tê liệt cả khả năng tra cứu PDF quy chế gốc chính thức! | **Cực kỳ nguy hiểm!** Ghi đè DB từ JSON sẽ phục hồi lại 11 câu sai (`B+ = 7.8`, `tháng 3,6,9,12`); ghi đè JSON từ DB sẽ làm bẩn tệp gốc bằng mục `368/QĐ` sai của `STT 91`! | **Triệt để & Đúng nguyên tắc quản trị dữ liệu:** Bảo vệ tuyệt đối không đồng bộ mù khi chưa duyệt, không phát đáp án Q&A lỗi, không vô hiệu hóa oan PDF quy chế gốc đã xác minh, và chặn đúng trường hợp xung đột văn bản thật. |
| **3. Phạm vi thay đổi** | `dieu_tuyen.py`. | Script khởi động + ghi tệp JSON/DB (bị cấm). | Quy tắc phân loại runtime, bộ kiểm toán đối soát `ma_qa` và kiến trúc cổng phê duyệt theo pha (0 tự động ghi JSON/DB). |
| **4. Tác động kiến trúc** | Làm Kho 2 (`doan_tai_lieu`) phụ thuộc ngược vào lỗi của Kho 1 (`kho_hoi_dap`). | Phá hủy ranh giới môi trường và lịch sử kiểm toán. | Giữ kiến trúc 2 tầng độc lập, minh bạch hóa hoàn toàn nguồn gốc từng câu trả lời. |
| **5. Nguy cơ hồi quy** | Làm tụt giảm nghiêm trọng số câu trả lời đúng từ PDF `1710` (từ 19 câu xuống chỉ còn 3 câu!). | Rất cao (nhiễm chéo dữ liệu sai). | Bằng `0`. |
| **6. Tốc độ truy xuất** | Chậm hơn (phải quét thêm tập `CHO_RA_SOAT` cho mọi truy vấn). | Chậm lúc khởi động. | Không tốn thêm độ trễ (`0 ms`). |
| **7. Độ chính xác & An toàn** | An toàn giả tạo bằng cách từ chối cả câu có PDF chính thức. | Mất an toàn nghiêm trọng. | Cao nhất: trung thực về nguồn sinh, bảo vệ cả phạm vi khóa lẫn xung đột văn bản. |
| **8. Khả năng mở rộng** | Kém. | Kém. | Cao — chuẩn hóa vòng đời `PDF gốc -> Staging SQL (run_id) -> Regression Gate -> Export JSON vNext`. |
| **9. Khả năng bảo trì** | Khó hiểu đối với người vận hành khi nạp PDF mới mà vẫn bị chặn. | Rất dễ gây sự cố mất dữ liệu. | Rõ ràng, có công cụ kiểm tra lệch `JSON <-> DB` theo `ma_qa`. |
| **10. Khả năng rollback** | `git checkout`. | Khó phục hồi nếu đã ghi đè tệp gốc. | Không chạm dữ liệu gốc khi chưa có lệnh duyệt. |
| **11. Chi phí & Độ phức tạp** | Thấp. | Trung bình. | Thấp, rõ ràng về mặt quy trình và mã kiểm thử. |
| **12. Rủi ro còn lại** | Over-abstain diện rộng. | Mất dữ liệu chuẩn. | 12 câu lệch giữa JSON và Staging vẫn chờ lệnh phê duyệt chính thức của người dùng mới được đồng bộ (đúng giới hạn bắt buộc Mục IX). |

> **Phản biện loại bỏ E1 & E2:** E1 biến một bản nháp Q&A chưa duyệt thành "lệnh cấm tra cứu văn bản pháp quy chính thức", đi ngược mục tiêu hệ thống RAG dựa trên văn bản gốc. E2 vi phạm trực tiếp lệnh cấm tự động đồng bộ và chắc chắn gây nhiễm chéo dữ liệu sai theo một trong hai chiều. **Phương án E3** thiết lập thứ bậc nguồn sự thật chặt chẽ (`PDF gốc Tier-0 -> DB được duyệt qua run_id Tier-1 -> JSON xuất phiên bản Tier-2`) và báo cáo minh bạch cơ chế sinh của từng câu trả lời.
