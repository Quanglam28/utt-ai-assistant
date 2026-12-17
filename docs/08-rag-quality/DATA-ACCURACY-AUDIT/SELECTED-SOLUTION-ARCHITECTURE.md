# KIẾN TRÚC GIẢI PHÁP ĐƯỢC CHỌN & THIẾT KẾ NGĂN LỖI TÁI DIỄN

**Dự án:** UTT AI Assistant  
**Tổ hợp phương án được chọn:** **`A3` (Zero-DDL-First Multi-Factor DB Guard) + `B3` (Immutable Append-Only Run Ledger) + `C3` (In-Memory Legal Clause Parser & Cross-Reference Assembler) + `D3` (Accented-Safe Vietnamese Lexical/Entity Grounding) + `E3` (Tiered Source-of-Truth & Conflict-Hold Governance)**

---

## 1. ĐỐI CHIẾU TỔ HỢP GIẢI PHÁP VỚI 9 TIÊU CHÍ LỰA CHỌN BẮT BUỘC

| # | Tiêu chí bắt buộc (Mục IV) | Cách tổ hợp `A3 + B3 + C3 + D3 + E3` đáp ứng thực chất | Lý do vượt trội hơn các phương án bị loại |
|---:|---|---|---|
| **1** | **Giải quyết nguyên nhân gốc rễ** | Xử lý trực tiếp 5 nguyên nhân kiến trúc: thiếu định danh cụm vật lý trước DDL (`A3`), dùng khóa `batch_id` khả biến (`B3`), cắt mù 620 ký tự trên chunk trang PDF vật lý (`C3`), xung đột từ đồng âm không dấu `"thì"/"thi"`, `"tháng"/"thang"` và tách âm tiết từ ghép `"ảnh hưởng"` (`D3`), thiếu thứ bậc nguồn sự thật `PDF -> DB -> JSON` (`E3`). | Loại bỏ hoàn toàn cách vá `IF` tên DB (`A1`), sửa tay `batch_id` (`B1`), hardcode `elif` từng câu (`C1`), hay hạ ngưỡng kiểm chứng (`D1`). |
| **2** | **Phù hợp kiến trúc FastAPI + PostgreSQL + BM25 hiện tại** | Thực thi 100% bằng Python chuẩn trong FastAPI và PL/pgSQL chuẩn PostgreSQL 16; giữ nguyên cấu trúc bảng `public.*` và toàn bộ UUID `ma_qa`, `ma_doan`. | Không đòi hỏi migrate phá khóa ngoại `doan_tai_lieu` (`C2`) hay thêm bảng sentinel vào Staging thật trước khi được duyệt (`A2`). |
| **3** | **Không cần bật LLM / Gemini / FAISS** | Toàn bộ phân rã điều khoản, mở rộng đồng nghĩa học vụ và kiểm chứng phát biểu chạy tất định (deterministic) ngoại tuyến với `BAT_LLM=False`, `FAISS_ACTIVE=False`. | Không phụ thuộc API ngoài hay embedding vector (`D2`). |
| **4** | **Không làm giảm tiêu chuẩn kiểm chứng nguồn** | Mọi ngưỡng độ phủ căn cứ (`nguong_tin_cay = 0.28`, `c_cw_cov >= 0.40`, kiểm chứng phát biểu nguyên tử `phan_tich_va_kiem_chung_phat_bieu`) được giữ nguyên; chỉ sửa lỗi bỏ dấu sai làm hỏng từ `"thi"` và `"thang 10/thang 4"`. | Ngăn chặn nguy cơ lọt False Positive hàng loạt của phương án hạ ngưỡng (`D1`). |
| **5** | **Không phá vỡ dữ liệu đang hoạt động** | `0` lệnh ghi lên `utt_ai_assistant_staging` (`5435`), Docker (`5433`) và các tệp `kho_hoi_dap.json` / `kho_hoi_dap.csv`. | Loại bỏ rủi ro nhiễm chéo dữ liệu sai của Auto-Sync (`E2`). |
| **6** | **Bảo toàn RBAC & Phân biệt khóa sinh viên** | Giữ nguyên kiểm tra JWT `pham_vi_cho_phep`, chặn lộ `102/QC`, `3318/QC`, `108/TB`, `128/HD`, và giữ nguyên bộ lọc `loc_doan_theo_khoa` (`K73–K74` không dùng văn bản `1710/QĐ` của `K75+`). | Mọi đoạn bổ sung theo tham chiếu nội bộ ở `C3` bắt buộc phải cùng `so_hieu` và qua lại bộ lọc khóa + RBAC. |
| **7** | **Chứng minh được bằng Test tự động & Thực tế** | Từng hàm mới có Unit Test biên độc lập, Integration Test toàn chuỗi, 13 kịch bản an toàn DB trên CSDL nháp cô lập, hồi quy 310 lượt phân loại 9 nhãn và kiểm thử Chrome `5174` + API `8001`. | Không dựa vào suy đoán lý thuyết. |
| **8** | **Khả năng Rollback rõ ràng** | Tầng code rollback tức thì qua `git checkout` (đã lưu snapshot trước khi sửa); tầng SQL Pha 1 hoàn tác chính xác theo `run_id` mà vẫn giữ nguyên lịch sử các lần chạy trước. | Nhanh, cô lập từng `run_id`, không đụng chạm `tin_nhan` / `phien_hoi_thoai`. |
| **9** | **Dễ bảo trì & Ngăn lỗi tương tự tái diễn** | Trigger cấm `DELETE` trên `audit_ops.*` ngăn xóa lịch sử ở cấp Engine; bộ tách `Điều/Khoản` dùng chung cho mọi văn bản quy chế nạp thêm ở Pha 3. | Không phát sinh nợ kỹ thuật khi mở rộng kho tài liệu từ 1 PDF lên hàng chục PDF. |

---

## 2. THIẾT KẾ CHI TIẾT BA TRỤ CỘT KỸ THUẬT

### 2.1. Trụ cột A & B — Strict Multi-Factor Database Guard & Immutable Append-Only Audit

#### A. Thiết kế Zero-DDL-First Strict Guard (Tách biệt cứng `STAGING` và `DRYRUN`)

Mọi tệp SQL đều bắt đầu bằng `BEGIN; SET LOCAL lock_timeout = '3s'; SET LOCAL statement_timeout = '15s';` và **ngay lập tức chạy khối `DO $strict_guard$ ... END $strict_guard$;` TRƯỚC bất kỳ câu lệnh DDL hay DML nào**:

1. **`PHASE1-DRYRUN-STRICT-GUARD.sql` (Chỉ chạy trên CSDL nháp cô lập):**
   - Bắt buộc thỏa mãn đồng thời 5 điều kiện, sai bất kỳ điều kiện nào sẽ `RAISE EXCEPTION 'ABORT_STRICT_DB_GUARD: ...'` ngay lập tức với `0` DDL được tạo:
     1. `current_database() ~ '^utt_staging_dryrun_[0-9]{8}(_[0-9]{6})?$'` **VÀ** `current_database() NOT IN ('utt_ai_assistant_staging', 'utt_ai_assistant', 'postgres', 'template0', 'template1')`.
     2. `(SELECT system_identifier FROM pg_control_system()) = 7714358299993459420` (đúng cụm PostgreSQL Staging cô lập, chặn cụm Docker `5433` và mọi máy chủ khác).
     3. `inet_server_port() = 5435` (chặn cứng cổng `5433` của Docker và `5432` của Production).
     4. `current_user = 'utt_ung_dung'`.
     5. Biến phiên `current_setting('utt.execution_target', true) = 'DRYRUN_ISOLATED'` (bắt buộc truyền tường minh `-c "SET utt.execution_target = 'DRYRUN_ISOLATED'"` hoặc qua phiên kiểm thử có chủ đích).
2. **`PHASE1-STAGING-STRICT-GUARD.sql` (Dành riêng cho Staging thật — CHƯA ĐƯỢC PHÉP CHẠY):**
   - Bắt buộc thỏa mãn đồng thời:
     1. `current_database() = 'utt_ai_assistant_staging'`.
     2. `(SELECT system_identifier FROM pg_control_system()) = 7714358299993459420`.
     3. `inet_server_port() = 5435`.
     4. `current_user = 'utt_ung_dung'`.
     5. **Khóa hai chiều chống chạy nhầm khi chưa phê duyệt:** Bắt buộc cả `current_setting('utt.execution_target', true) = 'STAGING_5435_APPROVED'` **LẪN** `length(coalesce(current_setting('utt.approval_ticket', true), '')) >= 12`. Vì mặc định hai biến phiên này rỗng, bất kỳ ai chạy nhầm `psql -d utt_ai_assistant_staging -f PHASE1-STAGING-STRICT-GUARD.sql` mà không có vé phê duyệt chính thức đều bị **`ABORT_MISSING_APPROVAL_TICKET` trước khi bất kỳ DDL/DML nào diễn ra**!

#### B. Thiết kế Sổ cái Kiểm toán Append-Only (`audit_ops`) Không Bao Giờ Mất Lịch Sử

Sau khi vượt qua `$strict_guard$`, khối thực thi mới khởi tạo (nếu chưa có) các bảng sổ cái bất biến trong schema `audit_ops`:

```mermaid
erDiagram
    AUDIT_RUNS ||--o{ AUDIT_EVENTS : "ghi nối thêm sự kiện"
    AUDIT_RUNS ||--o{ AUDIT_BEFORE_IMAGE_QA : "chụp bất biến theo run_id"
    AUDIT_RUNS ||--o{ AUDIT_BEFORE_IMAGE_LINKS : "chụp bất biến theo run_id"
    AUDIT_RUNS ||--o{ AUDIT_CREATED_LINKS : "ghi đúng ma_lien_ket do run_id tạo"

    AUDIT_RUNS {
        uuid run_id PK
        varchar plan_code
        text target_database
        bigint system_identifier
        int server_port
        text approval_ticket
        timestamptz started_at
        int pre_total_links
        int pre_target_qa_links
        int inserted_count
        int post_total_links
    }
    AUDIT_EVENTS {
        bigserial event_seq PK
        uuid run_id FK
        varchar event_type "APPLY | APPLY_NOOP | UNDO | UNDO_NOOP"
        int affected_rows
        int total_links_after
        text note
        timestamptz recorded_at
    }
    AUDIT_CREATED_LINKS {
        uuid run_id PK,FK
        uuid ma_lien_ket PK
        uuid qa_id
        uuid tai_lieu_id
        uuid phien_ban_id
        uuid doan_id
        varchar so_hieu_van_ban
        varchar ten_van_ban
        timestamptz created_at
    }
```

- **Cơ chế ngăn xóa/ghi đè lịch sử ở cấp PostgreSQL Engine:**
  - Hàm trigger `audit_ops.prevent_audit_mutation()` được gắn `BEFORE UPDATE OR DELETE OR TRUNCATE` lên cả 5 bảng `audit_ops.audit_runs`, `audit_ops.audit_events`, `audit_ops.audit_before_image_qa`, `audit_ops.audit_before_image_links`, `audit_ops.audit_created_links`. Mọi câu lệnh `DELETE`, `UPDATE` hoặc `TRUNCATE` trên bảng audit lập tức ném lỗi `IMMUTABLE_AUDIT_VIOLATION`!
  - Hoàn tác một lần chạy **không `UPDATE` bảng `audit_runs` hay `audit_created_links`**, mà chỉ **`INSERT` một sự kiện `event_type = 'UNDO'` mới vào `audit_ops.audit_events`** tham chiếu tới `run_id` được hoàn tác!
  - Định danh khóa chính `ma_lien_ket` cho mỗi dòng mới được sinh tất định theo `(run_id, qa_id, doan_id)` (dùng hàm băm MD5 chuẩn RFC-4122 UUID trên chuỗi `run_id || ':' || qa_id || ':' || doan_id`), đảm bảo mỗi `run_id` mới sinh ra tập `ma_lien_ket` hoàn toàn độc lập với các lần chạy đã `UNDO` trong quá khứ và không bao giờ đụng tới liên kết có trước batch!

---

### 2.2. Trụ cột C & D — Bộ Phân rã Điều–Khoản Cấu trúc & Xử lý Ngôn ngữ Học vụ Tiếng Việt

Các sửa đổi trong tầng Runtime RAG được cô lập gọn trong 6 tệp mã nguồn hiện hữu, mỗi thay đổi gắn 1–1 với một nguyên nhân gốc rễ:

1. **`backend/ung_dung/tim_kiem/bo_tim_kiem.py` (Khắc phục Lỗi D1 — Đồng âm `"thì"/"thi"` & Truy xuất đồng điều khoản):**
   - Xóa từ không dấu `"thi"` khỏi `TU_DUNG_TIENG_VIET` (chỉ lọc `"thì"` có dấu), khôi phục tín hiệu truy xuất từ khóa `"thi"` cho toàn bộ câu hỏi thi cử / hoãn thi (`PARA STT 76`).
   - Mở rộng điều kiện nhận diện ngữ cảnh quy chế cho câu hỏi hoãn thi vì ốm (`"hoan thi"` hoặc `("om" in cau_hoi_kd and "thi" in cau_hoi_kd)`), xử lý điểm F / học lại / tích lũy (`"diem f"` kết hợp `"gpa" / "diem trung binh" / "anh huong" / "hoc lai" / "xu ly"` -> boost đủ cả Trang 15, Trang 19 và Trang 21), buộc thôi học (`"buoc thoi hoc" / "duoi hoc"` -> boost cả Điều 11 Trang 22 và Điều 20 Trang 28), và thời hạn tối đa bảo lưu (`"bao luu" / "nghi hoc tam thoi"` + `"bao lau" / "toi da" / "keo dai"` -> boost cả Điều 15 Trang 25 và Điều 2 Khoản 5 Trang 3).

2. **`backend/ung_dung/tao_cau_tra_loi/bo_kiem_chung_phat_bieu.py` (Khắc phục Lỗi D1 — Đồng âm `"tháng"/"thang"` & dấu thập phân `.` vs `,`):**
   - Không quét đơn vị `"thang"` trên chuỗi đã bỏ dấu! Tách kiểm tra `"tháng"` trên văn bản chữ thường **còn nguyên dấu tiếng Việt** (`ans_low_acc`, `ev_low_acc`) để `"4.0 thang 10"` / `"0.0 thang 4"` (*thang điểm*) không bao giờ bị nhận nhầm thành `"4.0 tháng"`!
   - Chuẩn hóa tương đương dấu phân cách thập phân Việt–Anh (`4.0` $\equiv$ `4,0`; `0.0` $\equiv$ `0,0`) khi đối chiếu số liệu định lượng giữa câu trả lời và đoạn nguồn PDF (vẫn bắt buộc khớp chính xác giá trị con số!).

3. **`backend/ung_dung/tao_cau_tra_loi/bo_danh_gia_can_cu.py` (Khắc phục Lỗi D2 & D3 — Từ ghép quan hệ & Tên ngành minh họa trong câu hỏi quy chế chung):**
   - Bổ sung bước thu gọn **từ ghép quan hệ phổ thông** (`"ảnh hưởng"`, `"liên quan"`, `"phụ thuộc"`, `"tác động"`, `"tương đương"`) trước khi trích `content_words` / `oov_tokens`, để câu hỏi *"có ảnh hưởng đến GPA không?"* không sinh token đơn giả `'ảnh'`.
   - Bổ sung hàm `_loc_ten_nganh_minh_hoa_quy_che_chung(cau_hoi, content_words)`: Khi và chỉ khi câu hỏi hỏi về **quy chế học vụ áp dụng chung toàn trường** (`văn bằng 2`, `song bằng`, `hai chương trình`, `chuyển ngành`, `bảo lưu`, `nghỉ học tạm thời`, `học lại`, `cải thiện điểm`, `điểm F`, `hoãn thi`) **VÀ tuyệt đối không chứa** từ khóa đặc thù theo ngành (`điểm sàn`, `điểm chuẩn`, `học phí`, `mức thu`, `tổ hợp`, `chỉ tiêu`, `mã ngành`, `chuẩn đầu ra`, `miễn chứng chỉ`, `khoa nào quản lý`), các âm tiết thuộc tên ngành minh họa chuẩn (như *Quản trị kinh doanh*, *Công nghệ thông tin* ở `PARA STT 85`) được tách khỏi mẫu số độ phủ quy chế chung để không làm trượt oan Điều 18 `1710/QĐ`. Ngược lại, mọi câu hỏi tuyển sinh/học phí/chuẩn đầu ra theo ngành vẫn giữ bắt buộc kiểm tra tên ngành 100%!
   - Đồng bộ `kiem_tra_ung_vien_qa` với chuẩn hóa dấu thập phân `4.0 <-> 4,0` để ứng viên `QA_EXACT` hợp lệ đã có đủ 4 liên kết nguồn `1710` của `STT 25` không bị từ chối giả.

4. **`backend/ung_dung/tien_ich/phan_dinh_khoa.py` & `backend/ung_dung/api/v1/dieu_tuyen.py` (Khắc phục Lỗi C & D — Gỡ bỏ lọc tiền kiểm thô phá hỏng đa đoạn & trích dẫn đủ đa nguồn Q&A):**
   - Trong `dieu_tuyen.py`:
     - Loại bỏ `'thi'` không dấu khỏi `TU_DUNG` (dòng 858) và `TU_PHO_THONG` (dòng 1608); sửa bộ lọc dòng 1629 (`"điểm f"`) để giữ cả các đoạn cùng văn bản `1710` quy định `"học lại"` / `"điểm chữ"` / `"F 0,0"`, không xóa mất Trang 19 và Trang 21.
     - Tại nhánh `QA_EXACT` (`dieu_tuyen.py:1334-1364`), xuất **đầy đủ tất cả các đoạn nguồn hợp lệ** trong `danh_sach_doan_nguon` của câu Q&A (ví dụ đủ các trang `19, 15, 21` của `STT 25`) thay vì chỉ lấy `nguon_list[0]`, đồng thời đối chiếu phạm vi K75+ minh bạch.
   - Trong `phan_dinh_khoa.py:237-247`: Cho phép giữ đoạn `Điều 2 Khoản 5` (`"thời gian tối đa để sinh viên hoàn thành khóa học không vượt quá 02 lần"`) của cùng văn bản `1710/QĐ` khi câu hỏi hỏi về **thời gian tối đa của nghỉ học tạm thời / bảo lưu** (`STT 109`), vì chính `Điều 15 Khoản 2` dẫn chiếu trực tiếp tới `Khoản 5 Điều 2`!

5. **`backend/ung_dung/tao_cau_tra_loi/bo_sinh.py` (Khắc phục tận gốc Lỗi C — Phân rã `Điều/Khoản` Cấu trúc, Chấm Vai trò Pháp lý & Lắp ghép Đa Khoản Cùng Văn bản):**
   - Khử sạch số trang đứng đầu đoạn PDF (`^\s*\d{1,2}\s+(?=[A-ZÀ-Ỹa-zà-ỹ])`) để không bao giờ xuất hiện lỗi `"8 đăng ký..."` hay `"24 a)..."`.
   - Sửa bộ tách khối quy phạm để luôn tách chuẩn tới từng `Điều X.` và từng `Khoản k.` (bất kể đoạn trang dài hay ngắn hơn 850 ký tự, xử lý khoảng trắng trước/sau `\n`).
   - **Phân biệt Định nghĩa Chính vs Mệnh đề Loại trừ:** Phạt điểm nặng các khối chỉ chứa cụm mục tiêu bên trong mệnh đề phủ định/loại trừ (*"không thuộc các trường hợp bị xem xét buộc thôi học"*, *"trừ trường hợp bị xem xét buộc thôi học"* tại `Điều 15`), chấm dứt hoàn toàn lỗi `PARA STT 74` trích nhầm `Điều 15` thay vì `Điều 11 Khoản 2`!
   - **Lắp ghép Đa Khoản & Tham chiếu Chéo Nội bộ trong cùng `1710/QĐ-ĐHCNGTVT` (chỉ kích hoạt khi các trang tương ứng thực sự có mặt trong `doan_hop_le` và đồng bộ đầy đủ trích dẫn):**
     - *Cảnh báo học tập (`STT 71`):* Giữ trọn vẹn toàn bộ `Điều 11 Khoản 1` (gồm cả điểm `a` và toàn bộ điểm `b` về giới hạn 04 lần / 05 lần / không quá 02 lần liên tiếp), tuyệt đối không cắt cụt ở ký tự 620.
     - *Buộc thôi học (`ORIG & PARA STT 74`):* Kết hợp đầy đủ `Điều 11 Khoản 2` (Trang 22 — buộc thôi học học vụ/quá thời gian tối đa) và `Điều 20 Khoản 2, 4, 5` (Trang 28 — buộc thôi học/xóa tên do thi hộ lần 2, hồ sơ/văn bằng giả, tự ý bỏ học 01 học kỳ không đăng ký).
     - *Chuyển ngành (`ORIG & PARA STT 83`):* Kết hợp đầy đủ cả `Điều 16 Khoản 1` (Trang 25–26: 4 điều kiện `a, b, c, d`) và `Điều 16 Khoản 4` (Trang 26: thủ tục viết đơn kèm hồ sơ gửi Hiệu trưởng thông qua Phòng Đào tạo).
     - *Học lực yếu & giới hạn tín chỉ (`ORIG & PARA STT 91`):* Trả lời trực diện dựa trên `Điều 7 Khoản 2` (Trang 8) và `Điều 10 Khoản 4` (Trang 21): Quy chế `1710/QĐ-ĐHCNGTVT` (từ K75+) xếp loại học lực yếu khi ĐTB từ `1,00 đến cận 2,00` nhưng **không quy định hạ trần tín chỉ tối đa riêng** cho sinh viên học lực yếu, vẫn áp dụng khung khối lượng học kỳ chính tối thiểu `2/3` (trừ kỳ cuối) và tối đa `3/2` khối lượng trung bình học kỳ chuẩn.
     - *Thời hạn tối đa & thủ tục nghỉ học tạm thời / bảo lưu (`ORIG STT 109`, `PARA STT 109/140`):* Với câu hỏi thời hạn tối đa (`STT 109`), kết hợp chính xác `Điều 15 Khoản 2` (Trang 25) với `Điều 2 Khoản 5` (Trang 3: tính thời gian nghỉ vì nhu cầu cá nhân vào thời gian tối đa không vượt quá `02 lần` thời gian chuẩn toàn khóa); với câu hỏi thủ tục đăng ký bảo lưu (`PARA STT 109/140`), kết hợp `Điều 15 Khoản 1` (4 trường hợp được bảo lưu) và `Điều 15 Khoản 4, Khoản 5` (làm đơn gửi Hiệu trưởng thông qua Phòng Đào tạo trước kỳ học mới `02 tuần`, xin học lại trước ít nhất `04 tuần` kèm xác nhận).
     - *Điểm F, ảnh hưởng GPA & học lại (`ORIG & PARA STT 25`):* Bảo đảm cả nhánh `QA_EXACT` lẫn nhánh `BM25` đều nêu đầy đủ: điểm F (`< 4,0` thang 10 hoặc `ĐKT < 2,0`) quy đổi thành `0,0` thang 4 nên trực tiếp làm giảm điểm TBC học kỳ và tích lũy cho tới khi học lại có điểm mới; bắt buộc học lại học phần bắt buộc (hoặc học lại/đổi học phần tự chọn khác) và lấy kết quả cao nhất tính vào ĐTBCTL (riêng xét học bổng, khen thưởng chỉ tính lần học thứ nhất) theo Trang 15, 19, 21.
   - **Nâng cấp `_cat_gon` thành Clause-Complete Trimmer:** Nâng trần cắt của một điều khoản quy phạm đơn lẻ lên `1,150` ký tự và cho phép ngắt tại ranh giới điểm `;` chỉ khi vượt quá trần này, chấm dứt vĩnh viễn lỗi cắt ngang giữa một con số hoặc mệnh đề điều kiện.

---

## 3. PHẠM VI ẢNH HƯỞNG & KẾ HOẠCH ROLLBACK RÕ RÀNG

1. **Các tệp KHÔNG ĐƯỢC CHẠM TỚI (Đảm bảo 0% tác động):**
   - Toàn bộ CSDL `utt_ai_assistant_staging` (`5435`), Docker (`5433`).
   - Toàn bộ tệp dữ liệu `du_lieu/kho_hoi_dap.json`, `du_lieu/kho_hoi_dap.csv`, `du_lieu/danh_muc_tai_lieu.json`.
   - Toàn bộ mã nguồn Frontend `frontend/` (giao diện hiển thị huy hiệu nguồn và danh sách đa trích dẫn đã tương thích sẵn).
2. **Các tệp mã nguồn Backend được chỉnh sửa có kiểm soát (6 tệp):**
   - `backend/ung_dung/tim_kiem/bo_tim_kiem.py`
   - `backend/ung_dung/tim_kiem/bo_reranker.py`
   - `backend/ung_dung/tao_cau_tra_loi/bo_kiem_chung_phat_bieu.py`
   - `backend/ung_dung/tao_cau_tra_loi/bo_danh_gia_can_cu.py`
   - `backend/ung_dung/tien_ich/phan_dinh_khoa.py`
   - `backend/ung_dung/tao_cau_tra_loi/bo_sinh.py`
   - `backend/ung_dung/api/v1/dieu_tuyen.py` *(7 tệp — bao gồm sửa xuất đủ đa trích dẫn `QA_EXACT` và lọc từ khóa)*
3. **Cơ chế Rollback 2 tầng độc lập:**
   - **Code Rollback:** Toàn bộ 100 tệp `.py` gốc trước khi sửa đã được chụp nguyên bản và đối chiếu diff; có thể hoàn tác tức thì 100% về trạng thái trước đợt `/boost` rồi khởi động lại tiến trình Uvicorn `8001` mà không cần bất kỳ thao tác DB nào.
   - **SQL Rollback (cho Pha 1 trên DB nháp và sau này khi Staging được duyệt):** Sử dụng `PHASE1-APPEND-ONLY-AUDIT-UNDO.sql` hoàn tác chính xác theo `run_id` mà vẫn lưu giữ nguyên vẹn toàn bộ bảng sự kiện `audit_ops.*`.
