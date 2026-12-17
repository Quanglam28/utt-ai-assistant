# KIỂM ĐỊNH TÍNH TOÀN VẸN ARTIFACT SQL ĐÃ KÝ (`SIGNED-SQL-ARTIFACT-INTEGRITY-REVIEW`)

- **Dự án:** UTT AI Assistant — Cổng kiểm định Release Engineering cuối cùng (Pha 1)
- **Tệp mã nguồn kiểm tra trực tiếp:**
  - [PHASE1-STAGING-STRICT-GUARD.sql](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/PHASE1-STAGING-STRICT-GUARD.sql) (nâng cấp từ V2 sang V3)
  - [STRICT-RUN-ID-UNDO.sql](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/STRICT-RUN-ID-UNDO.sql) (nâng cấp từ V1 sang V2)
  - [chay_artifact_sql_da_ky.py](file:///d:/UTT%20%20CHATBOX/backend/cong_cu/chay_artifact_sql_da_ky.py) (Trình ký chuẩn X.509 PEM RSA-2048 & Trusted Runner không TOCTOU)
- **Trạng thái trên Staging thật (`127.0.0.1:5435`):** **0 DDL / 0 DML** (toàn bộ kiểm thử chạy trên cụm PostgreSQL 16 cô lập cổng `5438`).

---

## 1. Phân tích nguyên nhân gốc rễ trực tiếp trên mã Apply V2 và Undo V1

### 1.1. Bằng chứng trực tiếp trong mã nguồn cũ (Apply V2 & Undo V1)
Khi đối chiếu trực tiếp mã nguồn PL/pgSQL của bản Apply V2 và Undo V1 trước khi nâng cấp:
1. Tại bước bóc tách chứng chỉ phiên (`utt.approval_cert` / `utt.undo_approval_cert`):
   ```sql
   v_script_sha256 := lower(v_cert_parts[6]);
   ```
2. Ngay sau đó, khi dựng chuỗi `v_canonical_manifest` để xác minh chữ ký RSA-2048:
   ```sql
   v_canonical_manifest := format(
       'UTT-APPROVAL-V1|...|QA8_SHA256=%s|PAIRS21_SHA256=%s|SCRIPT_SHA256=%s|...',
       ..., v_qa8_sha256, v_pairs21_sha256, v_script_sha256, ...
   );
   ```
3. **Kết luận kỹ thuật trung thực:**
   - Trong khi `v_qa8_sha256` và `v_pairs21_sha256` (hoặc `v_del_links_sha256` ở kịch bản Undo) được **tính toán động** từ bảng tạm bên trong SQL, biến `v_script_sha256` lại được **đọc từ chính chuỗi chứng chỉ đầu vào `v_cert_parts[6]` rồi đưa ngược vào `v_canonical_manifest`**.
   - Điều này chỉ chứng minh rằng *Người phê duyệt đã ký lên giá trị chuỗi 64 ký tự hex nằm ở trường thứ 6 của chứng chỉ*, **KHÔNG chứng minh được tệp `.sql` đang được `psql` đọc trên đĩa của người triển khai có mã băm SHA-256 trùng với giá trị đó**.
   - Hệ quả: Nếu sau khi Người phê duyệt ký chứng chỉ, tệp `.sql` bị sửa đổi **1 byte** (hoặc chèn thêm câu lệnh SQL ngoài bảng `VALUES` 21 cặp liên kết, hoặc vô hiệu hóa một khối hậu kiểm `RAISE EXCEPTION`), miễn là người chạy vẫn truyền nguyên chứng chỉ cũ qua `psql`, khối PL/pgSQL vẫn đọc `v_cert_parts[6]` cũ và chữ ký RSA-2048 bên trong PL/pgSQL **vẫn khớp**.

### 1.2. Thực nghiệm chứng minh vì sao PL/pgSQL phía Server không thể tự băm tệp `.sql` phía Client (`Test S1-00`)
Kiểm thử thực nghiệm trực tiếp trên PostgreSQL 16 (`127.0.0.1:5438`) chứng minh hai giới hạn kiến trúc của giao thức `libpq` / `psql`:
1. **Giới hạn cắt cụt `pg_stat_activity.query`:** Tham số mặc định `track_activity_query_size = 1kB` cắt cụt `pg_stat_activity.query` ở **`1023` byte** (trong khi kịch bản Apply/Undo dài `24–32 KB`).
2. **Giới hạn tách lệnh của `psql` đối với `current_query()`:** Khi chạy tệp thử nghiệm `probe_multistmt.sql` (`338` byte gồm chú thích đầu tệp `-- OUTER_FILE_HEADER_9911`, `BEGIN;`, `SET LOCAL lock_timeout = '3s';`, `DO $probe$ ...;`, `COMMIT;`), kết quả thực tế từ PostgreSQL 16 trả về:
   - `CQ_LEN = 260` byte (nhỏ hơn `338` byte của tệp),
   - `CQ_HAS_LOCK_STMT = false`, `CQ_HAS_OUTER_HEADER = false`.
   - Nguyên nhân: `psql` phân tách tệp `.sql` theo dấu `;` ở phía client và gửi từng câu lệnh độc lập tới server. Khối `DO` không bao giờ nhìn thấy các câu lệnh đứng trước hoặc đứng sau nó trong cùng tệp `.sql`, đồng thời role ít quyền `utt_migrator` (`NOSUPERUSER`) bị cấm gọi `pg_read_binary_file()`.
3. Ngoài ra, vòng lặp lũy thừa modulo `NUMERIC` 2048-bit tự viết trong PL/pgSQL ở bản V2 là **mật mã tự triển khai ở tầng ứng dụng SQL**, khó kiểm toán độc lập hơn so với chuẩn công nghiệp OpenSSL / X.509 SubjectPublicKeyInfo PEM.

---

## 2. So sánh và phản biện 4 phương án kiến trúc

| Tiêu chí đánh giá | Phương án 1: Trình chạy đáng tin cậy kiểm tra hash trước `psql` (đơn lẻ) | Phương án 2: Phát hành gói Artifact bất biến kèm Manifest đã ký (đơn lẻ) | Phương án 3: Cơ chế xác minh độc lập Người duyệt – Người triển khai qua bảng DB `approved_releases` (đơn lẻ) | Phương án 4 (LỰA CHỌN): Kết hợp Chuẩn Artifact Manifest PEM RSA-2048 + Zero-TOCTOU `stdin` Runner + Ghim độc lập `audit_ops.approved_releases` |
|---|---|---|---|---|
| **Cơ chế mật mã** | Băm `hashlib.sha256` trong Python trước khi gọi `psql` | Chữ ký chuẩn X.509 PEM RSA-2048 (`RSASSA-PKCS1-v1_5` + `SHA-256`) trên `.manifest.json`, kiểm chứng được bằng `openssl dgst -sha256 -verify` | Không tự viết mật mã trong SQL; DBA/Approver nạp bản ghi phê duyệt vào bảng chỉ-đọc `audit_ops.approved_releases` | **Chuẩn công nghiệp 100%** (`cryptography` / OpenSSL X.509 PEM RSA-2048 + `SHA-256`), **loại bỏ hoàn toàn mật mã BigInt tự viết trong PL/pgSQL** |
| **Chặn sửa 1 byte trên tệp `.sql` sau khi ký** | **Đạt (100%)** nếu đọc 1 lần vào RAM và truyền qua `stdin` tới `psql` | Phụ thuộc công cụ kiểm tra trước khi thực thi | Bản thân DB engine không thấy byte tệp `.sql` trên máy client nếu người chạy gọi thẳng `psql` | **Đạt (100%)** — phát hiện sửa 1 byte ở cả chú thích, khoảng trắng và thân SQL, dừng **trước khi mở kết nối DB (0 DDL/0 DML)** |
| **Chống lỗ hổng TOCTOU (tráo tệp giữa bước kiểm tra và bước chạy `psql -f`)** | Đạt nếu dùng `stdin`, **KHÔNG đạt** nếu gọi `psql -f <path>` | Không tự chống TOCTOU nếu không đi kèm runner truyền `stdin` | Không áp dụng ở phía tệp | **Đạt tuyệt đối** — `sql_bytes = sql_path.read_bytes()` đọc đúng 1 lần vào RAM, xác minh xong truyền thẳng `input=sql_bytes` vào `psql` (`0` đọc lại đĩa) |
| **Phản biện điểm yếu khi đứng một mình** | Nếu người triển khai nắm mật khẩu `utt_migrator`, họ có thể bỏ qua runner và chạy `psql` trực tiếp | Nếu chỉ phát hành gói tĩnh mà DB không đối chiếu `approval_id`, người có quyền DB vẫn chạy được script ngoài luồng | Nếu không có runner băm tệp `.sql` trước `psql`, người giữ `approval_id` chưa tiêu thụ có thể sửa câu lệnh phụ ngoài phạm vi `QA8_SHA256`/`PAIRS21_SHA256` | **Khép kín hai chiều:** Runner khóa toàn vẹn từng byte tệp `.sql` trước `psql`; DB khóa `approved_releases` (`SELECT`-only cho `utt_migrator`), single-use `consumed_approvals`, và tự tính động `QA8_SHA256` + `PAIRS21_SHA256` / `DEL_LINKS_SHA256` |

### Lý do lựa chọn Phương án 4 (Kết hợp 2 + 1 + 3, không dùng mật mã tùy biến)
1. **Không tự triển khai mật mã tùy biến:** Xóa bỏ hoàn toàn đoạn mã số học lớn `NUMERIC` tự tính `s^65537 mod N` trong PL/pgSQL. Toàn bộ khâu ký và xác minh chữ ký dùng thư viện chuẩn `cryptography` (`PKCS1v15()` + `SHA256()`) trên khóa chuẩn **X.509 SubjectPublicKeyInfo PEM RSA-2048**, tương thích 1-1 với lệnh chuẩn `openssl dgst -sha256 -verify`.
2. **Chứng minh trực tiếp mã băm của chính byte SQL được thực thi (Zero-TOCTOU):** Trong [chay_artifact_sql_da_ky.py](file:///d:/UTT%20%20CHATBOX/backend/cong_cu/chay_artifact_sql_da_ky.py), tệp `.sql` được đọc đúng một lần duy nhất vào bộ nhớ (`sql_bytes`), đối chiếu `hmac.compare_digest(sha256(sql_bytes), manifest["sql_file_sha256"])` và kích thước byte trước khi khởi tạo tiến trình `psql`, rồi bơm nguyên văn `sql_bytes` từ RAM qua đường ống `stdin` vào `psql`. Các tham số phiên (`utt.execution_target`, `utt.approval_id`, `utt.runner_verified_script_sha256`, `utt.undo_run_id`) được truyền qua biến môi trường `PGOPTIONS` để không làm biến đổi dù chỉ 1 byte của luồng `sql_bytes`.
3. **Độc lập giữa Người phê duyệt và Người triển khai trong CSDL:** Bảng `audit_ops.approved_releases` thuộc sở hữu độc quyền của `utt_audit_owner`, gắn `ENABLE ALWAYS TRIGGER` cấm `UPDATE/DELETE/TRUNCATE`, và `utt_migrator` **chỉ có quyền `SELECT`** (`0` quyền ghi). Người triển khai không thể tự đăng ký `approval_id` hay sửa `expected_script_sha256`.

---

## 3. Kết quả kiểm thử thực nghiệm trên cụm PostgreSQL 16 cô lập (`127.0.0.1:5438`)

Toàn bộ 8 bài kiểm thử thực tế đã được thực thi tuần tự trên CSDL nháp khôi phục từ bản sao lưu đầy đủ `utt_staging_full.dump`:

| Mã test | Kịch bản kiểm thử thực tế | Kết quả mong đợi | Kết quả thực tế trên PG 16 (`5438`) | Trạng thái |
|---|---|---|---|---|
| `S1-00` | Kiểm tra giới hạn `pg_stat_activity.query` và `current_query()` trên tệp đa câu lệnh `338` byte | Chứng minh server SQL không nhìn thấy toàn bộ tệp client | `track_activity_query_size=1kB` (`1023B`); `CQ_LEN=260 < 338`, `CQ_HAS_LOCK_STMT=f`, `CQ_HAS_OUTER_HEADER=f` | **PASS** |
| `S1-01` | **Sửa đúng 1 byte trong dòng chú thích (`'R'` -> `'r'`)** của [PHASE1-STAGING-STRICT-GUARD.sql](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/PHASE1-STAGING-STRICT-GUARD.sql) sau khi ký | Dừng ngay trước `psql`, **0 kết nối ghi, 0 DDL/DML** | Bị chặn bởi `ABORT_RUNNER_SQL_TAMPER_DETECTED`; `hoi_dap_nguon = 136`, `consumed = 0`, `runs = 0` | **PASS** |
| `S1-02` | **Sửa đúng 1 byte trong thân lệnh SQL (`'15s'` -> `'16s'`)** của Apply V3 sau khi ký | Dừng ngay trước `psql`, **0 kết nối ghi, 0 DDL/DML** | Bị chặn bởi `ABORT_RUNNER_SQL_TAMPER_DETECTED`; `hoi_dap_nguon = 136`, `consumed = 0`, `runs = 0` | **PASS** |
| `S1-03` | Kẻ tấn công tự cập nhật `sql_file_sha256` trong `.manifest.json` cho khớp tệp đã sửa 1 byte (không có khóa riêng Approver) | Xác minh chữ ký PEM RSA-2048 thất bại trước `psql` | Bị chặn bởi `ABORT_RUNNER_INVALID_SIGNATURE`; `hoi_dap_nguon = 136`, `0` ghi DB | **PASS** |
| `S1-04` | `utt_migrator` cố xóa/ghi `audit_ops.approved_releases` hoặc bỏ qua Runner gọi thẳng `psql` với hash tệp đã sửa | Bị chặn bởi ACL `42501` và `ABORT_SCRIPT_SHA256_MISMATCH` | `DELETE approved_releases` -> `SQLSTATE 42501`; `psql` trực tiếp -> `rc=3`, `ABORT_SCRIPT_SHA256_MISMATCH`, `0` DML | **PASS** |
| `S1-05` | Thực thi gói Apply V3 nguyên vẹn đã ký qua Trusted Runner | `+21` liên kết (`136 -> 157`), `115/35` nguyên vẹn, `STT 91 = 0` | `STAGING_APPLY_OK`: `hoi_dap_nguon = 157`, `kho_hoi_dap = 150 (115/35)`, `stt91_links = 0`, `runs = 1`, `events = 1` | **PASS** |
| `S1-06` | Phát lại (Replay) đúng gói Apply V3 đã chạy thành công | Bị chặn bởi chính sách single-use `consumed_approvals` | Bị chặn bởi `ABORT_REPLAYED_APPROVAL_ID`; `hoi_dap_nguon` giữ nguyên `157` | **PASS** |
| `S1-07` | **Sửa 1 byte cuối tệp [STRICT-RUN-ID-UNDO.sql](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/STRICT-RUN-ID-UNDO.sql) sau khi ký** -> bị chặn; sau đó chạy bản Undo V2 nguyên vẹn | Bản sửa 1 byte dừng trước `psql`; bản nguyên vẹn hoàn tác `157 -> 136` | Sửa 1 byte bị chặn trước `psql` (`157`); bản chuẩn hoàn tác `157 -> 136`, giữ nguyên append-only (`runs=1, events=2`) | **PASS** |

---

## 4. Ranh giới tin cậy còn lại (Residual Risk) và biện pháp kiểm soát vận hành

> [!IMPORTANT]
> **Phân tích minh bạch ranh giới giữa OS Runner và PostgreSQL Server:**
> Vì PostgreSQL backend không thể tự đọc tệp `.sql` trên máy client, nếu một cá nhân được trao **đồng thời** (1) mật khẩu trực tiếp của `utt_migrator`, (2) một `approval_id` hợp lệ vừa được DBA nạp vào `approved_releases` nhưng **chưa bị tiêu thụ**, và (3) quyền mở shell chạy `psql` thủ công kèm cờ giả mạo `-c utt.runner_verified_script_sha256=<hash_cu>`, thì PostgreSQL vẫn chặn mọi thay đổi đối với 8 UUID / 21 cặp liên kết (`QA8_SHA256`, `PAIRS21_SHA256`, `DEL_LINKS_SHA256`) và chặn mọi DDL/bảng ngoài `hoi_dap_nguon`, nhưng không tự kiểm chứng được phần chú thích/câu lệnh phụ bên ngoài bảng băm dữ liệu.
>
> **Biện pháp khóa kín 100% khi triển khai thực tế:**
> Đặt mật khẩu `utt_migrator` trong Secret Vault của CI/CD Runner / Bastion Job chỉ cho phép gọi entrypoint cố định [chay_artifact_sql_da_ky.py](file:///d:/UTT%20%20CHATBOX/backend/cong_cu/chay_artifact_sql_da_ky.py) (người vận hành không nhận mật khẩu `utt_migrator` thô để mở `psql` tự do), kết hợp cửa sổ hiệu lực ngắn (`ttl_seconds = 900`) và tiêu thụ một lần (`consumed_approvals`).
