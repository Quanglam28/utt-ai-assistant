# KIỂM ĐỊNH THU HẸP ĐẶC QUYỀN PHA 1 & XÁC MINH MÃ BĂM BYTE-EXACT BỘ ARTIFACT CUỐI CÙNG

- **Dự án:** UTT AI Assistant — Final Phase 1 Release Blocker Resolution (Mục 2 & Mục 4)
- **Ngày xác minh:** `2026-12-08`
- **Nguyên tắc kiểm định:** Không sửa quyền trên Staging thật `5435`; không tự phê duyệt; đối chiếu trực tiếp byte thực tế trên đĩa, chữ ký RSA-2048 chuẩn X.509/PEM qua cả Python `cryptography` lẫn `openssl dgst -sha256 -verify`, và tấn công thử nghiệm trực tiếp trên cụm PostgreSQL 16 cô lập `5438`.

---

## 1. THU HẸP QUYỀN PHA 1 & CHẶN THỰC THI SQL TÙY Ý NGOÀI TRÌNH CHẠY ĐÃ KÝ (MỤC 2)

### 1.1. Giải thích về quyền `UPDATE` trên `kho_hoi_dap` và bề mặt tấn công SQL tùy ý

1. **Vì sao trong báo cáo cũ có dòng ghi `utt_migrator` được cấp `UPDATE` trên `kho_hoi_dap`?**
   - Ở giai đoạn thiết kế sơ khởi (trước khi Pha 1 chốt phạm vi **chỉ gắn liên kết nguồn `1710/QĐ`, không đổi trạng thái bất kỳ Q&A nào**), bản nháp bảng mô tả role trong báo cáo từng ghi `SELECT, UPDATE` trên `kho_hoi_dap`.
   - Khi đối chiếu mã SQL thực tế, kịch bản DBA đã bỏ quyền `UPDATE` trên `kho_hoi_dap` (chỉ cấp `SELECT`), tuy nhiên dòng chữ cũ ở bảng mô tả dòng `39` của [FINAL-PHASE1-RELEASE-GATE.md](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/FINAL-PHASE1-RELEASE-GATE.md) chưa được đồng bộ. Hiện tại cả báo cáo lẫn Bước 0 của [PHASE1-STAGING-STRICT-GUARD.sql](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/PHASE1-STAGING-STRICT-GUARD.sql) và [STRICT-RUN-ID-UNDO.sql](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/STRICT-RUN-ID-UNDO.sql) đều **cưỡng bức kiểm tra `utt_migrator` có `0` quyền ghi (`INSERT`, `UPDATE`, `DELETE`, `TRUNCATE` đều `FALSE`) trên `public.kho_hoi_dap`** — nếu `utt_migrator` bị cấp thừa quyền `UPDATE`, chính kịch bản sẽ tự `ABORT` ngay ở Bước 0.
2. **Phát hiện lỗ hổng thực chất khi kiểm tra thực thi SQL tùy ý ngoài trình chạy đã ký:**
   - Nếu chỉ dựa vào quyền ACL mức bảng (`GRANT SELECT, INSERT, DELETE ON public.hoi_dap_nguon TO utt_migrator`), bất kỳ ai có mật khẩu `utt_migrator` và mở `psql` trực tiếp (bỏ qua trình chạy [chay_artifact_sql_da_ky.py](file:///d:/UTT%20%20CHATBOX/backend/cong_cu/chay_artifact_sql_da_ky.py) và bỏ qua tệp `.sql` đã ký) đều có thể chạy `DELETE FROM public.hoi_dap_nguon;` (xóa sạch `136` liên kết gốc có trước!) hoặc `INSERT` liên kết nguồn giả/gắn nguồn trái phép cho `STT 91` mà không cần bản ghi phê duyệt nào!

### 1.2. So sánh & Phản biện 3 phương án khóa chặt chỉ cho phép thao tác đã phê duyệt

| Phương án | Thiết kế kỹ thuật | Phản biện & Điểm yếu | Quyết định |
| :--- | :--- | :--- | :---: |
| **PA 2A:** Chỉ dùng Table ACL + giấu mật khẩu `utt_migrator` ở tầng OS/CI | Giữ `GRANT SELECT, INSERT, DELETE ON hoi_dap_nguon TO utt_migrator`, tin cậy vào việc chỉ Runner biết mật khẩu | **Không đạt chuẩn Defense-in-Depth:** Khi thông tin kết nối `utt_migrator` bị lộ hoặc người triển khai dùng `psql` trực tiếp, CSDL không có hàng rào tự vệ đối với `hoi_dap_nguon` và 6 bảng append-only `audit_ops.*`. | Loại |
| **PA 2B:** Bọc toàn bộ logic vào Stored Procedure `SECURITY DEFINER`, thu hồi mọi quyền bảng của `utt_migrator` | Chuyển toàn bộ logic Apply/Undo vào hàm PL/pgSQL cố định trong DB; `utt_migrator` chỉ có `EXECUTE` | **Nhược điểm kiểm toán phát hành:** Logic thực thi bị tách khỏi tệp artifact `.sql` mà Người phê duyệt ký số; mỗi lần cập nhật danh sách cặp liên kết lại cần quyền DDL của DBA để sửa hàm `SECURITY DEFINER`. | Không tối ưu bằng kết hợp PA 2C |
| **PA 2C (Đã triển khai):** ACL Tối thiểu + Cổng Trigger gắn cứng Giao dịch Kernel (`xid8`) & Mã băm Payload tại `COMMIT` (`ENABLE ALWAYS` + `DEFERRABLE CONSTRAINT TRIGGER`) | Cài đặt trong [PHASE1-DBA-4ROLE-AND-PRIVILEGE-GATE.sql](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/PHASE1-DBA-4ROLE-AND-PRIVILEGE-GATE.sql) dưới chủ sở hữu `utt_audit_owner`:<br>1) `utt_migrator` có **`0` quyền ghi trên `kho_hoi_dap`** và **`0` quyền `UPDATE/TRUNCATE` trên `hoi_dap_nguon`**;<br>2) `trg_guard_consumed_approvals_insert` (`ENABLE ALWAYS`) chỉ cho phép tiêu thụ `approval_id` có thật trong `audit_ops.approved_releases`, ép gắn `consumed_xid = pg_current_xact_id()` của kernel PG 16 và chụp cứng `baseline_links_count` + `baseline_qa150_sha256` **trước mọi DML**;<br>3) `trg_guard_hoi_dap_nguon_row` & `trg_guard_audit_child_insert` (`ENABLE ALWAYS`) từ chối mọi `INSERT/DELETE` nếu `pg_current_xact_id()` chưa tiêu thụ phê duyệt, chặn cứng `STT 91` và chặn xóa bất kỳ dòng nào trong `136` liên kết gốc;<br>4) `trg_commit_verify_consumed_approval` (`DEFERRABLE INITIALLY DEFERRED`, `ENABLE ALWAYS`) kiểm định ngay trước `COMMIT` rằng tập dòng thực tế trong `hoi_dap_nguon` khớp tuyệt đối `qa8_sha256` + `pairs21_sha256` (hoặc `expected_del_count` + `del_links_sha256`) và `150` dòng `kho_hoi_dap` (`115/35`) không đổi! | **Khóa kín 100% đường vòng `psql` mà vẫn giữ nguyên mô hình Artifact `.sql` ký số chuẩn mực:** Kể cả kẻ tấn công có mật khẩu `utt_migrator` và đánh cắp một `approval_id` chưa dùng để chạy `psql` tùy ý (đốt `approval_id`, chèn thiếu 1 dòng, chèn thừa 1 dòng, hay xóa liên kết gốc), giao dịch đều bị kernel trigger hủy bỏ (`ROLLBACK`) trước khi `COMMIT`! | **CHỌN** |

### 1.3. Bảng quyền thực tế của `utt_migrator` và Ma trận 8 đòn tấn công SQL tùy ý trên cụm `5438`

- **Kiểm tra `has_table_privilege` thực tế trên cụm cô lập `5438`:**
  - `public.kho_hoi_dap`: `SELECT = true`, **`INSERT = false`, `UPDATE = false`, `DELETE = false`, `TRUNCATE = false`**.
  - `public.hoi_dap_nguon`: `SELECT = true`, `INSERT = true`, **`UPDATE = false`**, `DELETE = true`, **`TRUNCATE = false`** *(toàn bộ `INSERT/DELETE` bị khóa bởi `ENABLE ALWAYS` triggers)*.
  - `audit_ops.approval_public_keys` & `audit_ops.approved_releases`: `SELECT = true`, **`INSERT/UPDATE/DELETE/TRUNCATE = false`**.

| Mã test | Kịch bản tấn công SQL tùy ý chạy trực tiếp bằng `utt_migrator` ngoài trình chạy đã ký | Kết quả | `SQLSTATE` | Thông báo chặn thực tế từ PostgreSQL 16 (`5438`) |
| :--- | :--- | :---: | :---: | :--- |
| `S2-01` | `UPDATE public.kho_hoi_dap SET trang_thai_hieu_luc = 'CON_HIEU_LUC' ...` | **CHẶN (`0` DML)** | `42501` | `permission denied for table kho_hoi_dap` |
| `S2-02` | `DELETE FROM public.hoi_dap_nguon` *(xóa tùy ý ngoài trình chạy)* | **CHẶN (`0` DML)** | `P0001` | `ABORT_UNAPPROVED_DML_ON_HOI_DAP_NGUON: Direct ad-hoc DELETE on public.hoi_dap_nguon outside an active approved release transaction is strictly forbidden!` |
| `S2-03` | `INSERT INTO public.hoi_dap_nguon ...` *(chèn liên kết tùy ý ngoài trình chạy)* | **CHẶN (`0` DML)** | `P0001` | `ABORT_UNAPPROVED_DML_ON_HOI_DAP_NGUON: Direct ad-hoc INSERT on public.hoi_dap_nguon outside an active approved release transaction is strictly forbidden!` |
| `S2-04` | `UPDATE public.hoi_dap_nguon SET so_hieu_van_ban = 'FAKE'` | **CHẶN (`0` DML)** | `42501` | `permission denied for table hoi_dap_nguon` |
| `S2-05` | `INSERT INTO audit_ops.audit_runs ...` *(ghi nhật ký giả ngoài giao dịch đã duyệt)* | **CHẶN (`0` DML)** | `P0001` | `ABORT_UNAPPROVED_AUDIT_WRITE: Direct ad-hoc INSERT into audit_ops.audit_runs outside an active approved release transaction is strictly forbidden!` |
| `S2-06A` | Chiếm `approval_id` thật đang chờ trong `approved_releases`, giả mạo GUC để đốt `consumed_approvals` gây DoS | **CHẶN TẠI `COMMIT` (`0` đốt vé)** | `P0001` | `ABORT_COMMIT_GATE_MISSING_AUDIT_RUN: Consumed approval 13b9a68f-... has no matching audit_ops.audit_runs record (ad-hoc approval burn blocked)!` |
| `S2-06B` | Chiếm `approval_id` thật đang chờ để chỉ chèn `1` liên kết (thay vì đúng `21` cặp đã ký) kèm bản ghi `audit_runs` khớp số lượng `1` | **CHẶN TẠI `COMMIT` (`0` DML)** | `P0001` | `ABORT_COMMIT_GATE_PAIRS21_HASH_MISMATCH: Live 1710 link set (cnt=1, sha=edf19892...) != Approver-pinned pairs21_sha256 (c478d7f3...)!` |
| `S2-07` | Lợi dụng phiên phê duyệt `PHASE1_UNDO` hợp lệ để xóa `1` trong `136` liên kết gốc có trước Pha 1 | **CHẶN (`0` DML)** | `P0001` | `ABORT_PROTECTED_BASELINE_LINK: Cannot delete ma_lien_ket=01c3957b-... because it is a pre-existing/foreign link outside approved target_run_id=89604197-...!` |

---

## 2. XÁC MINH BYTE-EXACT BỘ ARTIFACT CUỐI CÙNG TRÊN ĐĨA (MỤC 4)

### 2.1. Bảng định danh SHA-256 & Kích thước byte thực tế của 4 tệp triển khai cuối cùng

Toàn bộ các số đo dưới đây được trích xuất trực tiếp từ byte thực trên đĩa sau khi khóa mã nguồn (không có bất kỳ chỉnh sửa nào sau lượt test):

| Vai trò Artifact | Đường dẫn thực tế trên đĩa | Số dòng | Kích thước (`bytes`) | Mã băm `SHA-256` thực tế (64-hex) |
| :--- | :--- | :-: | :-: | :--- |
| **1. Trusted Runner & Signer** | [chay_artifact_sql_da_ky.py](file:///d:/UTT%20%20CHATBOX/backend/cong_cu/chay_artifact_sql_da_ky.py) | `491` | `21536` | `57ddf72cc29bcdbaa5c044bfe7d9d67eb3582e16b95007a15893ca8432060102` |
| **2. DBA 4-Role & Trigger Gate** | [PHASE1-DBA-4ROLE-AND-PRIVILEGE-GATE.sql](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/PHASE1-DBA-4ROLE-AND-PRIVILEGE-GATE.sql) | `797` | `37281` | `e00cc9bcac46434c259ca35c72ca728dd7895bb06f7d152cbf7266d00c186f44` |
| **3. Phase 1 Apply SQL (`V3`)** | [PHASE1-STAGING-STRICT-GUARD.sql](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/PHASE1-STAGING-STRICT-GUARD.sql) | `710` | `39500` | `d07f79b4a3055e1fc76d55fced794e36caacdae2c849d4d804181f70a1b63918` |
| **4. Strict Run-ID Undo (`V2`)** | [STRICT-RUN-ID-UNDO.sql](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/STRICT-RUN-ID-UNDO.sql) | `639` | `32793` | `66df3928f79e8414b8c82a509cd4dcb737988a26f992343d8e0b1d33c6761bff` |

- **Hằng số phạm vi mật mã bất biến được ghim trong cả Manifest lẫn Trigger CSDL:**
  - `qa8_sha256` (8 UUID Q&A mục tiêu): `02178b973711835a65e6f0c15131ea742a42b03a01fafff2507dab5143ac05fd`
  - `pairs21_sha256` (21 cặp `qa_id:doan_id:tl_1710:pb_1710:page`): `c478d7f3f5a73ea8ce2e5394546db8cf415747dc2d99c4e728b8fa3546d0d020`

### 2.2. Cấu trúc Manifest ký số thực tế & Log xác minh chữ ký độc lập (`Runner` + `OpenSSL`)

> **Lưu ý phân tách thẩm quyền:** Bộ manifest tham chiếu dưới đây được ký bằng khóa kiểm thử dùng một lần (`key_id = TEST_EPHEMERAL_RSA2048_DO_NOT_USE_ON_STAGING`, khóa riêng đã bị hủy ngay sau phiên test) **chỉ nhằm kiểm định kỹ thuật cấu trúc manifest và chữ ký trên đúng byte tệp cuối cùng**, tuyệt đối **không phải** bản tự phê duyệt cho Staging thật `5435`.

1. **Nội dung Manifest ký số thực tế của `PHASE1-STAGING-STRICT-GUARD.sql` (V3) (`SHA-256 manifest = 88e89c53a6c554688b6ad2e8d5c8a8317e5edfaea1ff6072d618f52e247faec3`, `SHA-256 sig = 85010f2f401bcf5d033dc3e97a13dc047846e480455c2397ae60d6ca97942055`):**
   ```json
   {
     "approval_id": "5ab2e81c-83f8-4d8f-99c2-959c3bf3cd7e",
     "approver_pubkey_sha256": "c79be16522f29cb54411c6b25562eaa6c174264464afb06933192d1148784617",
     "del_count": null,
     "del_links_sha256": null,
     "expires_at_epoch": 1796745791,
     "issued_at_epoch": 1796744891,
     "key_id": "TEST_EPHEMERAL_RSA2048_DO_NOT_USE_ON_STAGING",
     "operation_code": "PHASE1_APPLY",
     "pairs21_sha256": "c478d7f3f5a73ea8ce2e5394546db8cf415747dc2d99c4e728b8fa3546d0d020",
     "plan_code": "PHASE1_1710_LINKS",
     "qa8_sha256": "02178b973711835a65e6f0c15131ea742a42b03a01fafff2507dab5143ac05fd",
     "schema_version": "UTT-RELEASE-MANIFEST-V1",
     "script_version": "PHASE1-STAGING-STRICT-GUARD-V3",
     "sql_file_name": "PHASE1-STAGING-STRICT-GUARD.sql",
     "sql_file_sha256": "d07f79b4a3055e1fc76d55fced794e36caacdae2c849d4d804181f70a1b63918",
     "sql_file_size_bytes": 39500,
     "target_db": "utt_ai_assistant_staging",
     "target_port": 5435,
     "target_run_id": null,
     "target_sysid": 7714358299993459420
   }
   ```

2. **Log xác minh chữ ký thực tế bằng `chay_artifact_sql_da_ky.py` và `openssl.exe` độc lập + Kiểm thử sửa `1 byte`:**
   ```text
   -- [Apply V3] Trusted Runner dry-verify trên đúng tệp đĩa (39.500 bytes):
   {"status": "VERIFIED_OK", "executed": false, "approval_id": "5ab2e81c-83f8-4d8f-99c2-959c3bf3cd7e", "sql_file_sha256": "d07f79b4a3055e1fc76d55fced794e36caacdae2c849d4d804181f70a1b63918"}

   -- [Undo V2] Trusted Runner dry-verify trên đúng tệp đĩa (32.793 bytes):
   {"status": "VERIFIED_OK", "executed": false, "approval_id": "d207e751-9c57-4598-b2a7-c0af9f983cb7", "sql_file_sha256": "66df3928f79e8414b8c82a509cd4dcb737988a26f992343d8e0b1d33c6761bff"}

   -- [Độc lập] C:\Program Files\Git\usr\bin\openssl.exe dgst -sha256 -verify ...:
   Apply V3 manifest.sig -> Verified OK (exit=0)
   Undo  V2 manifest.sig -> Verified OK (exit=0)

   -- [Kiểm thử sửa đúng 1 byte khoảng trắng cuối tệp Apply V3 sau khi ký]:
   Exit code: 2
   STDERR: [SECURITY_GATE_BLOCKED] ABORT_RUNNER_SQL_TAMPER_DETECTED: Tệp SQL đã bị thay đổi sau khi ký! expected_sha256=d07f79b4a3055e1fc76d55fced794e36caacdae2c849d4d804181f70a1b63918 (size=39500), actual_sha256=55a15e0f44253dbba1ae4eccb55f5e326e1e27e3618701b2ee5fbfe4b476c839 (size=39501). DỪNG NGAY TRƯỚC KHI MỞ KẾT NỐI POSTGRESQL (0 DDL / 0 DML)!
   ```

### 2.3. Bằng chứng đối chiếu trực tiếp giữa Phiên bản Đã Thử Nghiệm trên `5438` và Tệp Dự Kiến Triển Khai trên Đĩa

Để bảo đảm **tệp dự kiến triển khai chính là phiên bản đã được thử nghiệm**, bộ kiểm thử đã thực hiện đối soát từng dòng (`line-by-line diff`) giữa tệp trên đĩa và bản thực thi trên cụm cô lập `5438`:

1. **[chay_artifact_sql_da_ky.py](file:///d:/UTT%20%20CHATBOX/backend/cong_cu/chay_artifact_sql_da_ky.py) (`57ddf72c...`) và [PHASE1-DBA-4ROLE-AND-PRIVILEGE-GATE.sql](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/PHASE1-DBA-4ROLE-AND-PRIVILEGE-GATE.sql) (`e00cc9bc...`):** Thực thi trên cụm `5438` với **`0` byte khác biệt** (chính tệp trên đĩa được nạp trực tiếp).
2. **Thử chạy tệp [PHASE1-STAGING-STRICT-GUARD.sql](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/DATA-ACCURACY-AUDIT/PHASE1-STAGING-STRICT-GUARD.sql) nguyên gốc trên đĩa (`5435` / `7714358299993459420`) vào cổng `5438`:** Bị Bước 0 chặn đúng như thiết kế bảo vệ môi trường:
   `ERROR: ABORT_STRICT_DB_GUARD [WRONG_PORT]: Expected port 5435, connected to port 5438`.
3. **Đối soát bản chạy giao dịch trên cụm `5438`:**
   - Với `PHASE1-STAGING-STRICT-GUARD.sql`: **`708 / 710` dòng giống hệt từng ký tự (`100%` logic SQL, guard, payload 21 cặp và `ASSERT 115/35`)**; chỉ khác đúng `2` dòng hằng số định danh cụm vật lý (`line 38: v_expected_sys_id` và `line 39: v_expected_port = 5438`).
   - Với `STRICT-RUN-ID-UNDO.sql`: **`637 / 639` dòng giống hệt từng ký tự (`100%` logic kiểm định `run_id`, hoàn tác và `ASSERT 115/35`)**; chỉ khác đúng `2` dòng hằng số định danh cụm vật lý (`line 39: v_expected_sys_id` và `line 40: v_expected_port = 5438`).
