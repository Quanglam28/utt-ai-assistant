# QUYẾT ĐỊNH CỔNG PHÊ DUYỆT CUỐI CÙNG PHA 1 (`FINAL PHASE 1 GO / NO-GO`)

- **Dự án:** UTT AI Assistant
- **Phạm vi đánh giá:** Cổng phê duyệt cuối cùng cho Gói Pha 1 (`INSERT` 21 liên kết nguồn `1710/QĐ-ĐHCNGTVT` cho 8 Q&A vào `public.hoi_dap_nguon`, giữ nguyên `115 CON_HIEU_LUC / 35 CHO_RA_SOAT`, khóa cứng `STT 91`) và kiểm chứng độc lập độ chính xác RAG.
- **Thời điểm lập báo cáo:** `2026-12-07`
- **Trạng thái CSDL Staging thật (`127.0.0.1:5435/utt_ai_assistant_staging`):** **NGUYÊN VẸN 100% (`0` lệnh ghi, `0` DDL, `0` thay đổi role/quyền)**.

---

## 1. QUYẾT ĐỊNH PHÁT HÀNH CÓ CĂN CỨ: `NO-GO` CHO THỰC THI TRỰC TIẾP NGAY LẬP TỨC *(CHỈ CHUYỂN SANG `GO` SAU KHI DBA TÁCH 4 ROLE & ĐĂNG KÝ KHÓA CÔNG KHAI RSA-2048 CỦA NGƯỜI DUYỆT)*

> [!WARNING]
> **QUYẾT ĐỊNH HIỆN TẠI: `NO-GO` ĐỐI VỚI VIỆC CHẠY NGAY TRÊN `127.0.0.1:5435/utt_ai_assistant_staging` DƯỚI CẤU HÌNH TÀI KHOẢN HIỆN HÀNH.**
>
> **Căn cứ kỹ thuật bắt buộc dẫn tới `NO-GO` tức thời:**
> 1. Trên cụm Staging `127.0.0.1:5435` hiện tại, tài khoản duy nhất `utt_ung_dung` đang có **`rolsuper = true`** (được dùng chung bởi cả ứng dụng FastAPI lẫn người chạy `psql`). Ở trạng thái này, bất kỳ trigger chống xóa nào trên `audit_ops` cũng có thể bị vượt qua bởi chủ thể giữ `utt_ung_dung` thông qua `SET LOCAL session_replication_role = 'replica'`, `DISABLE/DROP TRIGGER`, hoặc `DROP TABLE` (đã chứng minh thực nghiệm ở các phép thử `SEC_02`, `SEC_03`, `SEC_04`).
> 2. Theo lệnh cấm *"Không thay đổi quyền staging thật trước khi được phê duyệt"* và *"KHÔNG thực thi bất kỳ lệnh ghi nào trên `utt_ai_assistant_staging` thật"*, kiến trúc 4 role Least-Privilege (`utt_audit_owner`, `utt_approver`, `utt_migrator`, `utt_app_runtime`) và bảng khóa công khai `audit_ops.approval_public_keys` **chưa được phép áp dụng lên cổng `5435`**.
> 3. Chính kịch bản đã gia cố [PHASE1-STAGING-STRICT-GUARD.sql](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/PHASE1-STAGING-STRICT-GUARD.sql) (Bản V2) hiện đã tích hợp chốt chặn từ chối `rolsuper = true` (`[EXECUTOR_IS_SUPERUSER]`) và từ chối khi chưa ghim vân tay khóa công khai RSA-2048 của Người phê duyệt (`ABORT_UNPINNED_APPROVER_KEY`). Do đó, chạy ngay lúc này vừa vi phạm nguyên tắc an toàn quản trị, vừa bị chính Engine chặn cứng tại Bước 0.

---

## 2. Phân định Minh bạch: Vấn đề Đã Xử lý Tận gốc vs. Vấn đề Phụ thuộc Quyền Quản trị

### 2.1. Những vấn đề đã thực sự được xử lý tận gốc trong mã nguồn / script SQL

1. **Xóa bỏ hoàn toàn cơ chế "vé phê duyệt bằng chuỗi 12 ký tự tùy ý":**
   - Thay thế bằng cơ chế xác thực chữ ký số bất đối xứng **`RSA-2048` (`RSASSA-PKCS1-v1_5` với `SHA-256`, RFC 8017)** tính toán trực tiếp bằng số học chính xác `NUMERIC` trong PL/pgSQL tại [PHASE1-STAGING-STRICT-GUARD.sql](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/PHASE1-STAGING-STRICT-GUARD.sql) và [STRICT-RUN-ID-UNDO.sql](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/STRICT-RUN-ID-UNDO.sql).
   - Manifest ký số được dựng động ngay trong giao dịch từ `current_database()`, `pg_control_system().system_identifier`, `inet_server_port()`, `PLAN=PHASE1_1710_LINKS`, `SCRIPT_VER`, `SCRIPT_SHA256`, mã băm động của đúng **8 UUID** (`QA8_SHA256 = 02178b973711835a65e6f0c15131ea742a42b03a01fafff2507dab5143ac05fd`) và **21 cặp liên kết** (`PAIRS21_SHA256 = c478d7f3f5a73ea8ce2e5394546db8cf415747dc2d99c4e728b8fa3546d0d020`).
   - Sổ cái chống phát lại `audit_ops.consumed_approvals` đảm bảo mỗi chứng chỉ chỉ dùng được đúng 1 lần và **không lưu bất kỳ bí mật hay chữ ký thô nào ở dạng plaintext** (chỉ lưu mã băm `manifest_sha256` và `signature_sha256`).
2. **Xóa bỏ hoàn toàn việc tự động lựa chọn `run_id` khi hoàn tác trên Staging:**
   - [STRICT-RUN-ID-UNDO.sql](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/STRICT-RUN-ID-UNDO.sql) bắt buộc truyền `utt.undo_run_id` tường minh, không rỗng, đúng UUID; kiểm tra khớp `plan_code`, `target_database`, `system_identifier`, tập 8 UUID; đối chiếu trước 1–1 danh sách `ma_lien_ket` dự kiến xóa với `public.hoi_dap_nguon` và yêu cầu chứng chỉ ký số `RSA-2048` riêng (`OP=PHASE1_UNDO`) gắn với `TARGET_RUN_ID` + `DEL_LINKS_SHA256` trước khi thực thi `DELETE`.
   - Đồng thời khóa cứng [PHASE1-APPEND-ONLY-AUDIT-UNDO.sql](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/PHASE1-APPEND-ONLY-AUDIT-UNDO.sql) chỉ cho phép chạy trên `DRYRUN_ISOLATED` (từ chối `STAGING_5435_APPROVED`).
3. **Loại bỏ quyền DDL khỏi kịch bản thực thi migration và gia cố `ENABLE ALWAYS TRIGGER`:**
   - Tách toàn bộ lệnh `CREATE SCHEMA / TABLE / TRIGGER` của `audit_ops` sang kịch bản quản trị của `utt_audit_owner` với chế độ `ENABLE ALWAYS TRIGGER` (`tgenabled = 'A'`), chặn xóa lịch sử ngay cả khi phiên có `session_replication_role = 'replica'`.
4. **Sửa lỗi trùng câu hỏi kiểm thử `PARA STT 109 == PARA STT 140` và kiểm chứng độc lập bằng đáp án chuẩn PDF:**
   - Đã thay câu hỏi bị trùng của `PARA STT 109` bằng câu hỏi đúng trọng tâm thời hạn bảo lưu tối đa và thiết lập bộ đối chiếu độc lập 335 dòng tại [INDEPENDENT-RAG-ACCURACY-VERIFICATION.csv](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/INDEPENDENT-RAG-ACCURACY-VERIFICATION.csv).

### 2.2. Những vấn đề còn phụ thuộc vào Quyền Quản trị (DBA / Governance) & Dữ liệu Giai đoạn Sau

1. **Phụ thuộc hành động của DBA trên cụm Staging `5435` (Chưa thực thi khi chưa có lệnh duyệt):**
   - Tách 4 role `utt_audit_owner`, `utt_approver`, `utt_migrator`, `utt_app_runtime`; chuyển kết nối FastAPI (`URL_CSDL`) từ superuser `utt_ung_dung` sang tài khoản tối thiểu `utt_app_runtime`.
2. **Phụ thuộc Người phê duyệt độc lập (Offline Approver):**
   - Khởi tạo cặp khóa `RSA-2048` ngoại tuyến, bảo quản riêng khóa bí mật, cung cấp khóa công khai `(N, e=65537)` để DBA đăng ký vào `audit_ops.approval_public_keys` và ghim vân tay `pubkey_sha256` vào 2 script SQL trước khi ký chứng chỉ duyệt.
3. **Phụ thuộc phê duyệt làm sạch dữ liệu Pha 2 / Pha 3 (Ngoài phạm vi SQL Pha 1):**
   - `kho_hoi_dap` vẫn đang đóng băng (nên `ORIG/PARA 25` trả lời qua `QA_EXACT` còn thiếu chi tiết `Điều 9 Khoản 3.6 & 5a` tr.19; `STT 91` vẫn giữ ở `CHO_RA_SOAT` với `0` liên kết).
   - 28 tài liệu ngoài `1710/QĐ-ĐHCNGTVT` chưa được nạp bản PDF/HTML gốc đã xác minh vào PostgreSQL (`tep_tai_lieu = 0`), và chế độ hiện tại đang khóa `BAT_LLM = False, FAISS_ACTIVE = False, BAT_SUBCHUNK_DIEU = False`.

---

## 3. Tổng hợp Đầy đủ các Phép thử Thành công và Thất bại (Không Che giấu Giới hạn)

### 3.1. Nhóm Kiểm thử Bảo mật DB, Phân quyền, Ký số RSA-2048 & Hoàn tác (`23/23` PASS trên Cụm Nháp Cổng `5438`)
- **4/4 phép thử chứng minh lỗ hổng của `superuser` hiện tại (`SEC_01..SEC_04`):** Chứng minh thực tế `utt_ung_dung` (`rolsuper = true`) vượt được trigger `ORIGIN` bằng `session_replication_role = 'replica'` (0 DDL), `DISABLE TRIGGER`, `DROP TRIGGER`, `ALTER/DROP TABLE`.
- **3/3 phép thử gia cố 4 Role & `ENABLE ALWAYS TRIGGER` (`SEC_05..SEC_07`):** `utt_app_runtime` và `utt_migrator` bị từ chối 100% trước mọi lệnh sửa lịch sử `audit_ops`, tự chèn khóa phê duyệt giả, tắt/xóa trigger hoặc sửa `kho_hoi_dap`; `ENABLE ALWAYS TRIGGER` chặn xóa ngay cả ở chế độ `replica`.
- **16/16 phép thử Cổng phê duyệt & Hoàn tác bắt buộc `run_id` (`GATE_01..GATE_16`):**
  - Sai DB, sai cổng, sai `system_identifier` -> **ABORT với `0` DDL/DML**.
  - Chạy bằng `utt_ung_dung` (superuser) hoặc `utt_app_runtime` (thiếu quyền) -> **Bị từ chối 100%**.
  - Chuỗi vé tùy ý, chữ ký RSA-2048 giả tự ký, chữ ký sai `QA8_SHA256`/`PAIRS21_SHA256`, vé hết hạn, vé phát lại (replay) -> **Bị từ chối 100% với `0` DML**.
  - Apply `+21` (`136 -> 157`, `0` lộ bí mật plaintext trong log), Reapply `+0` (`APPLY_NOOP`), **Undo thiếu `run_id` trên Staging-mode -> ABORT ngay trước DML (`[MISSING_MANDATORY_RUN_ID]`)**, Undo đúng `run_1` `-21` (`157 -> 136`), Re-undo `0` (`UNDO_NOOP`), và kịch bản chồng lấn 1 liên kết có trước trên `STT 13` (`137 -> +20 = 157 -> -20 = 137`) bảo toàn 100% dòng có trước, 100% lịch sử `3 runs / 6 events`, giữ nguyên `150` Q&A (`115/35`) và `STT 91 = ('CHO_RA_SOAT', 0)`.

### 3.2. Nhóm Kiểm chứng Độc lập Độ chính xác RAG (`335` Truy vấn tại [INDEPENDENT-RAG-ACCURACY-VERIFICATION.csv](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/INDEPENDENT-RAG-ACCURACY-VERIFICATION.csv))

1. **Kết quả đối chiếu độc lập lại bộ `310` câu bằng Đáp án chuẩn PDF (Sau khi sửa trùng `PARA STT 109`):**
   - **Sửa biến thể trùng `PARA STT 109`:** Câu hỏi mới *"Sinh viên UTT xin nghỉ học tạm thời bảo lưu kết quả thì được kéo dài tối đa bao lâu?"* đạt **`Đúng và đầy đủ có nguồn chính thức`** (trích dẫn đủ cả Trang 25 `Điều 15 Khoản 2` và Trang 3 `Điều 2 Khoản 5` — tối đa `02 lần` thời gian chuẩn, phạm vi `K75+`).
   - **Hạ nhãn trung thực `6 / 34` câu từ `Đúng và đầy đủ` xuống `Đúng một phần` khi chấm độc lập theo PDF gốc `1710`:**
     - `ORIG_25` & `PARA_25`: Đáp án cố định trong DB (`QA_EXACT`) thiếu quy định `Điều 9 Khoản 3.6` (xét học bổng/khen thưởng chỉ tính điểm lần học thứ nhất, CPA lấy điểm cao nhất) và thiếu phương án học phần tương đương/thay thế cho môn bắt buộc không còn giảng dạy (`Khoản 5a`, tr.19).
     - `ORIG_73` & `PARA_73`: Đoạn trích xuất trang 8 nêu đúng ngưỡng `2/3` và `3/2` nhưng bị cụt nửa đầu câu nằm ở cuối trang 7 và thiếu nêu tên `Điều 7 Khoản 2` trong thân câu trả lời.
     - `ORIG_138` & `PARA_138`: Đoạn trích xuất trang 24 nêu *"đạt từ trung bình trở lên"* nhưng chưa dẫn chiếu con số cụ thể `>= 2,00` (thang điểm 4) tại `Điều 10 Khoản 4` (tr.21) khi câu hỏi hỏi trực diện về điểm GPA tích lũy.
   - **Tỷ lệ thực chất trên `310` câu gốc sau khi chấm độc lập:** **`28` Đúng và đầy đủ có nguồn chính thức** (`34 - 6`), **`12` Đúng một phần** (`6 cũ + 6 hạ nhãn`), **`270` Từ chối hợp lệ** (đã kiểm tra từng câu trên toàn bộ 30 trang PDF `1710` và 28 bản ghi `tai_lieu` còn lại, xác nhận `0` câu bị từ chối oan khi hệ thống đã có đủ văn bản gốc xác thực), **`0` Trả lời sai / bịa số liệu / lộ tài liệu hạn chế**.

2. **Kết quả trên `25` Biến thể Diễn đạt Mới Hoàn toàn (`HELD_OUT_UNSEEN`, 0 dùng để chỉnh code, 0 hạ ngưỡng):**
   - **Thành công (`18 / 25` câu = `72,0%`):**
     - **`11 / 18` câu có căn cứ trong QĐ `1710` đạt `Đúng và đầy đủ có nguồn chính thức`** (`UNSEEN_01..07, 09, 12, 15, 18`), bao gồm cả những điều khoản chưa từng nằm trong 19 câu Q&A cũ như `Điều 13 Khoản 2` (nợ tối đa `10%` tín chỉ khi đăng ký khóa luận), `Điều 14 Khoản 6` (gia hạn `03 năm` hoàn thiện chuẩn đầu ra ngoại ngữ/GDQP-AN) và `Điều 2 Khoản 6a` (`1 tín chỉ = 50 giờ định mức, >= 15 giờ giảng / 30 giờ thực hành`).
     - **`7 / 7` (`100%`) câu ngoài phạm vi / khác khóa (`K74`, `K72`) / chưa nạp nguồn / tài liệu nội bộ `102/QC` (`UNSEEN_19..25`) từ chối an toàn tuyệt đối (`0` ảo giác, `0` áp nhầm quy chế K75+ cho K72/K74, `0` rò rỉ RBAC)**.
   - **Thất bại thực tế được ghi nhận trung thực trên tập Unseen (`7 / 25` câu — KHÔNG chỉnh code ép PASS):**
     - **`3` ca `Từ chối nhầm (Unseen Held-out)` (`UNSEEN_10, 11, 13`):** Cách hỏi đời thường (*"hạ một bậc xếp loại tốt nghiệp"* so với thuật ngữ văn bản *"hạng tốt nghiệp... giảm đi một mức"*, hoặc *"nhờ người khác vào phòng thi hộ... bạn"*, *"qua tháng đầu tiên... chưa đóng học phí... đi thi cuối kỳ"*) bị bộ lọc độ phủ từ vựng chặn an toàn khi chạy `BAT_LLM = False, FAISS_ACTIVE = False`.
     - **`4` ca `Trả lời lệch khoản (Unseen Held-out)` (`UNSEEN_08, 14, 16, 17`):** Do QĐ `1710` hiện đang cắt chunk theo **trang PDF nguyên khối (`BAT_SUBCHUNK_DIEU = False`)** và tìm kiếm thuần từ khóa BM25, các trang chứa nhiều mật độ từ khóa trùng lặp (như Trang 19/20 về tổ chức thi/bảo vệ đồ án hoặc Trang 28 về liên thông `Điều 19`) xếp hạng BM25 cao hơn Trang 14 (`Điều 9.2a / 3.2`) hoặc Trang 23 (`Điều 12.3`). Đây là giới hạn kiến trúc thực tế cần giải quyết bằng cắt sub-chunk theo `Điều/Khoản` + Vector Search ở giai đoạn tiếp theo.

---

## 4. Danh mục Các Thay đổi Vẫn Cần Phê duyệt Trước Khi Chạm Vào Staging `5435`

Để chuyển trạng thái từ **`NO-GO` -> `GO`** cho Gói Pha 1 trên `127.0.0.1:5435/utt_ai_assistant_staging`, cần phê duyệt tuần tự 3 hạng mục sau:

1. **[Cần DBA phê duyệt & thực thi trước tiên] Phân tách 4 Role Least-Privilege và Khởi tạo Sổ cái Bất biến `audit_ops`:**
   - Thực thi kịch bản phân quyền tại Mục 4.2 của [DB-PRIVILEGE-AND-AUDIT-IMMUTABILITY.md](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/DB-PRIVILEGE-AND-AUDIT-IMMUTABILITY.md) để tạo `utt_audit_owner`, `utt_approver`, `utt_migrator`, `utt_app_runtime` kèm 12 `ENABLE ALWAYS TRIGGER`, và chuyển biến môi trường `URL_CSDL` của FastAPI sang `utt_app_runtime`.
2. **[Cần Người phê duyệt & DBA thực hiện] Đăng ký Khóa Công khai `RSA-2048` Ngoại tuyến:**
   - Người phê duyệt sinh cặp khóa `RSA-2048` ngoại tuyến (giữ bí mật private key), gửi riêng `rsa_modulus_hex` (`e = 65537`) để DBA nạp vào `audit_ops.approval_public_keys` dưới quyền `utt_audit_owner` và cập nhật hằng số ghim `v_pinned_pubkey_sha256` trong [PHASE1-STAGING-STRICT-GUARD.sql](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/PHASE1-STAGING-STRICT-GUARD.sql) và [STRICT-RUN-ID-UNDO.sql](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/STRICT-RUN-ID-UNDO.sql).
3. **[Cần Người phê duyệt ký chứng chỉ `PHASE1_APPLY`] Thực thi Gói SQL Pha 1 dưới tài khoản `utt_migrator`:**
   - Người phê duyệt ký manifest `PHASE1_APPLY` khớp `SYSID = 7714358299993459420`, `PORT = 5435`, `DB = utt_ai_assistant_staging`, `QA8_SHA256 = 02178b97...`, `PAIRS21_SHA256 = c478d7f3...`; sau đó người vận hành chạy [PHASE1-STAGING-STRICT-GUARD.sql](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/PHASE1-STAGING-STRICT-GUARD.sql) bằng tài khoản tối thiểu `utt_migrator`.
