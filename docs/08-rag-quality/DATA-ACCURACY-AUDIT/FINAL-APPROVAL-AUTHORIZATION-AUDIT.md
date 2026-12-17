# KIỂM TOÁN & KIẾN TRÚC BẢO VỆ QUYỀN PHÊ DUYỆT ĐỘC LẬP (FINAL APPROVAL AUTHORIZATION AUDIT)

- **Dự án:** UTT AI Assistant
- **Gói mục tiêu:** Pha 1 (`PHASE1_1710_LINKS` — Gắn 21 liên kết nguồn `1710/QĐ-ĐHCNGTVT` cho 8 bản ghi `kho_hoi_dap`, giữ nguyên `115 CON_HIEU_LUC / 35 CHO_RA_SOAT`, khóa cứng `STT 91`)
- **Môi trường đích (CHƯA THỰC THI):** `127.0.0.1:5435/utt_ai_assistant_staging` (`system_identifier = 7714358299993459420`)
- **Tài liệu liên quan:**
  - [PHASE1-STAGING-STRICT-GUARD.sql](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/PHASE1-STAGING-STRICT-GUARD.sql) *(Phiên bản V2)*
  - [STRICT-RUN-ID-UNDO.sql](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/STRICT-RUN-ID-UNDO.sql) *(Phiên bản V1)*
  - [DB-PRIVILEGE-AND-AUDIT-IMMUTABILITY.md](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/DB-PRIVILEGE-AND-AUDIT-IMMUTABILITY.md)

---

## 1. Phân tích nguyên nhân gốc rễ (Root-Cause Analysis)

### 1.1. Lỗ hổng của cơ chế kiểm tra `length(utt.approval_ticket) >= 12` (Bản V1)
Ở phiên bản V1 của `PHASE1-STAGING-STRICT-GUARD.sql`, chốt chặn Bước 0 chỉ kiểm tra:
```sql
IF length(v_approval_ticket) < 12 THEN
    RAISE EXCEPTION 'ABORT_STRICT_DB_GUARD [MISSING_APPROVAL_TICKET]...';
END IF;
```
**Nguyên nhân gốc rễ khiến cơ chế V1 chỉ là chốt chống bấm nhầm (anti-typo), KHÔNG phải xác thực phê duyệt (authorization):**
1. **Không tách biệt chủ thể thực thi và chủ thể phê duyệt (No Separation of Duties):** Biến phiên PostgreSQL (`SET utt.approval_ticket = '...'`) nằm hoàn toàn dưới quyền điều khiển của chính người mở phiên `psql`. Bất kỳ ai có quyền chạy SQL đều tự gán được chuỗi `"APPROVE-FAKE-123456"` để vượt qua điều kiện `>= 12` ký tự.
2. **Không ràng buộc mật mã với nội dung thực thi (No Payload Binding):** Chuỗi vé tùy ý không gắn với mã kế hoạch (`PHASE1_1710_LINKS`), không gắn với tập **8 UUID `ma_qa`**, không gắn với **21 cặp `(qa_id, doan_id)`**, không gắn với mã băm phiên bản script hay định danh vật lý của cụm CSDL (`database`, `system_identifier`, `port`), và dùng chung được cho cả `APPLY` lẫn `UNDO`.
3. **Không chống phát lại (No Replay Protection):** Một mã vé văn bản tĩnh có thể bị sao chép từ lịch sử kiểm toán (`audit_ops.audit_runs.approval_ticket`) để chạy lại trái phép.
4. **Rủi ro lưu chuỗi vé thô trong nhật ký:** Lưu trực tiếp chuỗi vé nguyên bản vào cột `approval_ticket` làm lộ thông tin xác thực nếu vé chứa bí mật chia sẻ.
5. **Thiếu kiểm định đặc quyền tối thiểu của phiên thực thi:** Chấp nhận `current_user = 'utt_ung_dung'` (vốn đang có cờ `rolsuper = true` trên cổng `5435`), cho phép người thực thi vừa tự chạy script vừa có toàn quyền can thiệp bảng kiểm toán.

### 1.2. Nguyên nhân gốc rễ của rủi ro tự chọn `run_id` khi hoàn tác (`UNDO`)
Ở bản `PHASE1-APPEND-ONLY-AUDIT-UNDO.sql` cũ, khi biến `utt.undo_run_id` để trống, kịch bản tự động truy vấn `audit_ops.audit_runs` để chọn `run_id` có `inserted_count > 0` chưa hoàn tác hoặc lần chạy gần nhất (`ORDER BY started_at DESC LIMIT 1`). Trên môi trường Staging thật, hành vi tự suy diễn mục tiêu xóa tạo rủi ro hoàn tác nhầm batch nếu quản trị viên quên truyền tham số hoặc có nhiều phiên kiểm thử nối tiếp.

---

## 2. So sánh và Phản biện 4 Phương án Kiến trúc Xác thực Phê duyệt (`>= 3` phương án)

| Tiêu chí đánh giá | Phương án 1A: Mật mã đối xứng `HMAC-SHA256` trong SQL / DB | Phương án 1B: Bảng cấp quyền 2 Role thuần CSDL (`approval_grants`) | Phương án 1C: Trình bọc kiểm duyệt bên ngoài (`Python CLI Wrapper`) | **Phương án 1D (ĐƯỢC CHỌN): Chữ ký số bất đối xứng `RSA-2048` (`PKCS#1 v1.5 SHA-256`) trong PL/pgSQL + Phân tách 4 Role Least-Privilege & Sổ cái chống Replay** |
| :--- | :--- | :--- | :--- | :--- |
| **Cơ chế cốt lõi** | Tính `HMAC_SHA256(K, manifest)` ngay trong SQL để đối chiếu token. | Người duyệt đăng nhập role `utt_approver` chèn dòng duyệt vào bảng chỉ-đọc với `utt_migrator`. | Script Python ngoài DB kiểm tra chữ ký rồi mới gọi `psql`. | Người duyệt ký ngoại tuyến bằng **Khóa bí mật RSA-2048**; PL/pgSQL tự dựng manifest từ dữ liệu thật và xác minh bằng **Khóa công khai $(N, e=65537)$** lưu chỉ-đọc bởi `utt_audit_owner` + ghim SHA-256 trong SQL. |
| **Độc lập với người chạy SQL** | **THẤT BẠI:** Mật mã đối xứng dùng **cùng một khóa bí mật `K`** để ký và xác minh. Bất kỳ ai đọc được SQL/hàm xác minh là lấy được `K` để tự ký vé giả. | **Đạt một phần:** Độc lập sau khi tách role DB, nhưng phụ thuộc hoàn toàn vào quản trị tài khoản nội bộ DB; không có bằng chứng chữ ký ngoại tuyến. | **THẤT BẠI:** Người có quyền kết nối cổng `5435` có thể chạy thẳng `psql -f ...` bỏ qua trình bọc Python. | **ĐẠT:** Biết toàn bộ mã nguồn SQL và khóa công khai $(N, e=65537)$ vẫn **không thể giả mạo chữ ký** nếu không có khóa bí mật RSA-2048 ngoại tuyến. |
| **Gắn chặt 8 UUID + 21 cặp + Script + Môi trường** | Có thể băm vào thông điệp nhưng bị vô hiệu vì lộ khóa `K`. | Phải nhập thủ công nhiều cột băm qua phiên SQL của người duyệt. | Rời rạc giữa file trên đĩa và dữ liệu thực tế lúc giao dịch chạy. | **ĐẠT TUYỆT ĐỐI:** PL/pgSQL tự tính động `QA8_SHA256`, `PAIRS21_SHA256` (hoặc `TARGET_RUN_ID` + `DEL_LINKS_SHA256` khi Undo), `current_database()`, `system_identifier`, `inet_server_port()` ngay trong giao dịch. |
| **Không lưu bí mật plaintext trong Audit Log** | Nguy cơ rò rỉ khóa đối xứng hoặc replay token nếu ghi log. | Không có bí mật mật mã. | Không bảo vệ ở tầng DB. | **ĐẠT:** Khóa bí mật không bao giờ đi vào phiên SQL; bảng `consumed_approvals` và `audit_runs` chỉ lưu `approval_id`, `key_id`, `manifest_sha256`, `signature_sha256` (**0 lưu chữ ký thô hay bí mật**). |
| **Kiểm soát Least Privilege & Không tự cấp quyền** | Không giải quyết được bài toán superuser. | Bị vô hiệu nếu tài khoản chạy vẫn là `superuser`. | Không kiểm soát quyền DB. | **ĐẠT:** Chặn cứng `rolsuper = TRUE` ngay Bước 0; bắt buộc role `utt_migrator` không thuộc `utt_approver`/`utt_audit_owner` và có `0` quyền ghi trên `approval_public_keys`. |
| **Phụ thuộc Extension ngoài** | Cần cài `CREATE EXTENSION pgcrypto` (đòi quyền superuser). | Không cần extension. | Cần môi trường Python cố định. | **0 CẦN CÀI EXTENSION:** Dùng trực tiếp `sha256(bytea)` chuẩn của PostgreSQL 16 và số học nguyên lớn chính xác tuyệt đối `NUMERIC` (hỗ trợ tới `131.072` chữ số thập phân). |

### Phản biện thẳng thắn giới hạn của Phương án 1D (Không tuyên bố "an toàn tuyệt đối")
- **Điểm mạnh cốt lõi:** Ngay cả khi kẻ tấn công hoặc người vận hành đọc toàn bộ kho mã nguồn, xem toàn bộ dữ liệu bảng `audit_ops.*`, và nắm toàn quyền trên tài khoản thực thi `utt_migrator`, họ **không thể tự tạo vé phê duyệt hợp lệ** (vì bài toán khai căn bậc $e = 65537$ modulo $N$ 2048-bit không giải được khi không có khóa bí mật ngoại tuyến) và **không thể tráo khóa công khai** (vì `utt_migrator` không có quyền ghi vào `audit_ops.approval_public_keys` VÀ mã băm khóa công khai còn được ghim kép trong script đã duyệt).
- **Giới hạn quản trị cần nêu rõ:** Nếu một quản trị viên hệ thống nắm quyền **OS Administrator / PostgreSQL Superuser** cố tình sửa đồng thời cả mã nguồn script SQL lẫn bảng `audit_ops.approval_public_keys` và tự chạy SQL dưới quyền `utt_migrator`, không cơ chế phần mềm đơn lẻ nào trên cùng máy chủ chặn được người nắm quyền root vật lý. Do đó, tính toàn vẹn cuối cùng đòi hỏi **DBA tách role trước** và **Người phê duyệt giữ khóa bí mật RSA-2048 độc lập ngoài máy chủ DB**.

---

## 3. So sánh 3 Phương án Thiết kế Hoàn tác (`UNDO`) trên Staging

1. **Phương án 3A — Tự động chọn `run_id` active duy nhất (Cơ chế cũ):** Tiện cho môi trường nháp nhưng vi phạm nguyên tắc tường minh trên Staging; nếu người vận hành chạy nhầm lệnh hoàn tác không tham số, hệ thống tự xóa batch gần nhất. -> **Loại bỏ trên Staging.**
2. **Phương án 3B — Bắt buộc `utt.undo_run_id` nhưng dùng chung vé phê duyệt của `APPLY`:** Tránh tự chọn `run_id`, nhưng cho phép người thực thi tự ý rollback dữ liệu đã phát hành mà không có quyết định phê duyệt hoàn tác riêng. -> **Loại bỏ.**
3. **Phương án 3C (ĐƯỢC CHỌN trong [STRICT-RUN-ID-UNDO.sql](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/STRICT-RUN-ID-UNDO.sql)):**
   - Xóa bỏ 100% nhánh tự chọn `run_id` (đồng thời khóa cứng `PHASE1-APPEND-ONLY-AUDIT-UNDO.sql` chỉ cho phép `DRYRUN_ISOLATED`).
   - Nếu `utt.undo_run_id` rỗng, sai định dạng UUID, không tồn tại, sai `plan_code`, sai `target_database`/`system_identifier`/`port`, hoặc tập Q&A trong `audit_before_image_qa` không khớp đúng **8 UUID chuẩn của Pha 1** (`QA8_SHA256`) -> **ABORT ngay trước mọi câu lệnh DML**.
   - Dựng trước bảng tạm `tmp_expected_delete_links`, đối chiếu 1–1 với `public.hoi_dap_nguon` hiện hành và tính mã băm `DEL_LINKS_SHA256` của toàn bộ `ma_lien_ket` dự kiến xóa.
   - Bắt buộc xác thực chứng chỉ ký số `RSA-2048` riêng có `OP=PHASE1_UNDO` gắn trực tiếp với `TARGET_RUN_ID`, `DEL_COUNT` và `DEL_LINKS_SHA256` trước khi thực thi `DELETE`.

---

## 4. Đặc tả Kỹ thuật Cơ chế Ký số & Xác minh `RSA-2048` Thuần PL/pgSQL

### 4.1. Cấu trúc Canonical Manifest (Tự tính động bên trong SQL)

- **Đối với `PHASE1-STAGING-STRICT-GUARD.sql` (`OP=PHASE1_APPLY`):**
  ```text
  UTT-APPROVAL-V1|OP=PHASE1_APPLY|PLAN=PHASE1_1710_LINKS|DB=utt_ai_assistant_staging|SYSID=7714358299993459420|PORT=5435|SCRIPT_VER=PHASE1-STAGING-STRICT-GUARD-V2|QA8_SHA256=02178b973711835a65e6f0c15131ea742a42b03a01fafff2507dab5143ac05fd|PAIRS21_SHA256=c478d7f3f5a73ea8ce2e5394546db8cf415747dc2d99c4e728b8fa3546d0d020|SCRIPT_SHA256=<64hex>|KEY_ID=<key_id>|APPROVAL_ID=<uuid>|IAT=<epoch>|EXP=<epoch>
  ```
  Trong đó:
  - `QA8_SHA256` (`02178b973711835a65e6f0c15131ea742a42b03a01fafff2507dab5143ac05fd`): SHA-256 tính trực tiếp từ danh sách 8 UUID `ma_qa` phân biệt đã sắp xếp tăng dần trong bảng tạm thực thi.
  - `PAIRS21_SHA256` (`c478d7f3f5a73ea8ce2e5394546db8cf415747dc2d99c4e728b8fa3546d0d020`): SHA-256 tính trực tiếp từ 21 bộ `qa_id:doan_id:tai_lieu_id:phien_ban_id:p<trang>` đã sắp xếp chuẩn tắc.

- **Đối với `STRICT-RUN-ID-UNDO.sql` (`OP=PHASE1_UNDO`):**
  ```text
  UTT-APPROVAL-V1|OP=PHASE1_UNDO|PLAN=PHASE1_1710_LINKS|DB=utt_ai_assistant_staging|SYSID=7714358299993459420|PORT=5435|SCRIPT_VER=STRICT-RUN-ID-UNDO-V1|TARGET_RUN_ID=<run_uuid>|QA8_SHA256=02178b973711835a65e6f0c15131ea742a42b03a01fafff2507dab5143ac05fd|DEL_COUNT=<n>|DEL_LINKS_SHA256=<64hex>|SCRIPT_SHA256=<64hex>|KEY_ID=<key_id>|APPROVAL_ID=<uuid>|IAT=<epoch>|EXP=<epoch>
  ```

### 4.2. Thuật toán xác minh `RSASSA-PKCS1-v1_5` (`SHA-256`, RFC 8017) trong PL/pgSQL
1. Đọc khóa công khai `(rsa_modulus_hex, rsa_exponent = 65537, pubkey_sha256)` từ `audit_ops.approval_public_keys` (sở hữu bởi `utt_audit_owner`, `utt_migrator` chỉ có quyền `SELECT`), đối chiếu khớp `v_pinned_pubkey_sha256`.
2. Chuyển `rsa_modulus_hex` và chữ ký `v_sig_hex` (đúng `512` ký tự hex = `256` byte) sang kiểu số nguyên lớn chính xác tuyệt đối `NUMERIC` qua 64 khối 32-bit không dấu (`('x00000000' || substr(...))::bit(64)::bigint`).
3. Kiểm tra điều kiện biên nghiêm ngặt của RFC 8017 Mục 8.2.2: $N \equiv 1 \pmod 2$ và $0 \le s < N$.
4. Tính lũy thừa modulo $m = s^{65537} \bmod N$ bằng **16 phép bình phương có rút gọn `mod(..., v_n_num)` + 1 phép nhân** (mỗi tích trung gian tối đa `1.234` chữ số thập phân, nằm gọn trong giới hạn chính xác tuyệt đối `131.072` chữ số của PostgreSQL `NUMERIC`).
5. Giải mã $m$ ra chuỗi `512` ký tự hex `v_em_actual_hex` và so khớp từng byte với khung đệm chuẩn `EMSA-PKCS1-v1_5` (RFC 8017 Mục 9.2 cho `SHA-256`, chống hoàn toàn tấn công Bleichenbacher):
   $$\text{EM}_{\text{expected}} = \texttt{0001} \,\|\, \texttt{ff}^{\times 202} \,\|\, \texttt{00} \,\|\, \texttt{3031300d060960864801650304020105000420} \,\|\, \text{hex}(\text{SHA-256}(M))$$
6. Ghi nhận tiêu thụ một lần vào `audit_ops.consumed_approvals(approval_id PRIMARY KEY, ...)` với **chỉ các trường băm SHA-256** (`manifest_sha256`, `signature_sha256`).

---

## 5. Bằng chứng Kiểm thử Thực nghiệm trên Cụm PostgreSQL 16 Cô lập (Cổng `5438`)

Toàn bộ cơ chế đã được kiểm thử thực tế trên cụm PostgreSQL 16 khởi tạo mới bằng `initdb` trên cổng `5438` (`system_identifier = 7716603302843973232`, khôi phục từ bản dump chuẩn `utt_staging_full.dump`, **0 chạm vào cổng `5435`**):

| Mã bài test | Kịch bản kiểm thử thực tế | Kết quả mong đợi | Bằng chứng thực tế thu được | Trạng thái |
| :--- | :--- | :--- | :--- | :---: |
| `GATE_01` | Chạy script vào sai database (`postgres`) | ABORT Bước 0, `0` DDL/DML | `ABORT_STRICT_DB_GUARD [STAGING_ONLY]`, `audit_ops_on_postgres = None` | **PASS** |
| `GATE_02` | Chạy bản gốc (cổng `5435`) vào cổng `5438` | ABORT Bước 0, `0` DDL/DML | `ABORT_STRICT_DB_GUARD [WRONG_PORT]: Expected port 5435, connected to port 5438` | **PASS** |
| `GATE_03` | Đúng tên DB & cổng nhưng khác `system_identifier` | ABORT Bước 0, `0` DDL/DML | `ABORT_STRICT_DB_GUARD [WRONG_CLUSTER]: Expected 7714358299993459420, got 7716603302843973232` | **PASS** |
| `GATE_04` | Chạy bằng tài khoản superuser `utt_ung_dung` | Từ chối do vi phạm Least Privilege | `ABORT_PRIVILEGE_VIOLATION [EXECUTOR_IS_SUPERUSER]` | **PASS** |
| `GATE_05` | Chạy bằng tài khoản ứng dụng `utt_app_runtime` | Từ chối do không đúng role migration | `ABORT_PRIVILEGE_VIOLATION [WRONG_EXECUTOR_ROLE]` | **PASS** |
| `GATE_06` | Đặt chuỗi tùy ý `APPROVE-PHASE1-ARBITRARY-STRING-20261207` | Từ chối ngay lập tức, `0` DML | `ABORT_INVALID_APPROVAL_CERT [MALFORMED_ENVELOPE]` | **PASS** |
| `GATE_07` | Người thực thi tự sinh khóa RSA-2048 giả để tự ký manifest | Từ chối chữ ký mật mã, `0` DML | `ABORT_CRYPTO_VERIFICATION_FAILED [INVALID_RSA2048_SIGNATURE]` | **PASS** |
| `GATE_08` | Chữ ký thật của Người duyệt nhưng lệch `QA8_SHA256`, lệch `PAIRS21_SHA256` hoặc hết hạn `EXP` | Từ chối cả 3 trường hợp, `hoi_dap_nguon = 136` | Cả 3 ca ABORT (`[INVALID_RSA2048_SIGNATURE]` / `[EXPIRED_OR_NOT_YET_VALID]`), `136` dòng nguyên vẹn | **PASS** |
| `GATE_09` | Ký số RSA-2048 hợp lệ -> Apply 21 dòng bởi `utt_migrator` & quét rò rỉ bí mật trong `audit_ops` | `136 -> 157` (`+21`), `0` bí mật/chữ ký thô trong log | `run_1 = 5d309ee6-852d-4615-b665-f3ea3f97560b`, `hoi_dap_nguon = 157`, `raw_cert_or_sig_in_audit_log = False` | **PASS** |
| `GATE_10` | Phát lại (Replay) chính chứng chỉ hợp lệ vừa dùng ở `GATE_09` | Chặn phát lại 100%, `0` DML | `ABORT_REPLAYED_APPROVAL_CERT: approval_id acd9d78c-... has already been consumed` | **PASS** |
| `GATE_11` | Reapply lần 2 với chứng chỉ mới hợp lệ | `+0` dòng (`157 -> 157`), ghi `APPLY_NOOP` | `run_2 = 73464b03-...`, `hoi_dap_nguon = 157`, `event = ('APPLY_NOOP', 0)` | **PASS** |
| `GATE_12` | **Chạy `STRICT-RUN-ID-UNDO.sql` thiếu hoặc rỗng `utt.undo_run_id` trên Staging-mode** | **ABORT ngay Bước 0 trước mọi DML** | `ABORT_STRICT_UNDO [MISSING_MANDATORY_RUN_ID]`, `hoi_dap_nguon = 157` | **PASS** |
| `GATE_13` | Truyền `run_id` sai định dạng / không tồn tại / lấy vé `APPLY` đưa cho `UNDO` | ABORT cả 3 trường hợp trước DML | `bad_uuid=ABORT`, `unknown_run_id=ABORT`, `apply_cert_on_undo=ABORT` | **PASS** |
| `GATE_14` | Undo đúng `run_1` với vé `PHASE1_UNDO` ký trên đúng 21 `ma_lien_ket` dự kiến xóa | Xóa đúng `-21` dòng (`157 -> 136`), nối sự kiện `UNDO` | `hoi_dap_nguon = 136`, toàn bộ lịch sử `audit_ops` giữ nguyên | **PASS** |
| `GATE_15` | Re-undo lại chính `run_1` | Xóa `0` dòng (`136 -> 136`), nối `UNDO_NOOP` | `hoi_dap_nguon = 136`, `last_event = ('UNDO_NOOP', 0)` | **PASS** |
| `GATE_16` | Có sẵn 1 liên kết trước batch trên `STT 13` (`137`) -> Apply (`+20 = 157`) -> Undo (`-20 = 137`) | Bảo toàn 100% liên kết có trước, 150 Q&A (`115/35`), `STT 91 = 0`, đủ 3 `runs` & 6 `events` | `hoi_dap_nguon = 137`, `pre_existing_link_alive = 1`, `qa = (150, 115, 35)`, `stt91 = ('CHO_RA_SOAT', 0)`, `runs = 3`, `events = 6` | **PASS** |
