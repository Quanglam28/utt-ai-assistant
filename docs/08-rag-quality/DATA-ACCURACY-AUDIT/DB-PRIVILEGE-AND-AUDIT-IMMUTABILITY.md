# KIỂM TOÁN ĐẶC QUYỀN DATABASE & TÍNH BẤT BIẾN THỰC TẾ CỦA SỔ CÁI AUDIT (`audit_ops`)

- **Dự án:** UTT AI Assistant
- **Đối tượng kiểm toán:** Cụm PostgreSQL 16 Staging `127.0.0.1:5435` (`utt_ai_assistant_staging`, `system_identifier = 7714358299993459420`)
- **Nguyên tắc:** Kiểm toán **CHỈ ĐỌC (`TRANSACTION READ ONLY`)** trên Staging `5435`; mọi phép thử tấn công vượt trigger và tạo role mới được thực thi trên cụm PostgreSQL 16 nháp cô lập khởi tạo riêng trên cổng `5438` (**0 thay đổi `pg_authid` hay dữ liệu trên cổng `5435`**).

---

## 1. Xác minh Thực tế Đặc quyền của Tài khoản `utt_ung_dung` trên Staging `5435`

Truy vấn chỉ đọc trên danh mục hệ thống `pg_roles` và `pg_class` của `127.0.0.1:5435/utt_ai_assistant_staging` cho kết quả xác thực:

```json
[
  {
    "rolname": "utt_ung_dung",
    "rolsuper": true,
    "rolinherit": true,
    "rolcreaterole": true,
    "rolcreatedb": true,
    "rolcanlogin": true,
    "rolreplication": true,
    "rolbypassrls": true
  }
]
```

**Phát hiện gốc rễ nghiêm trọng:**
1. `utt_ung_dung` hiện là **tài khoản người dùng duy nhất** trên cụm PostgreSQL cổng `5435` và **ĐANG LÀ `SUPERUSER` (`rolsuper = true`)** kèm toàn bộ các cờ đặc quyền cao nhất (`rolcreaterole`, `rolcreatedb`, `rolreplication`, `rolbypassrls`), đồng thời là chủ sở hữu (`relowner`) của cả **33/33 bảng** trong schema `public`.
2. Cả ứng dụng Backend FastAPI (`URL_CSDL`) lẫn các phiên chạy script migration `psql` hiện đều dùng chung chính tài khoản `utt_ung_dung` này.

---

## 2. Phân tích & Bằng chứng Thực nghiệm Vượt Bỏ Trigger của `utt_ung_dung`

Trả lời trực tiếp 3 câu hỏi kiểm toán kèm bằng chứng thực nghiệm trên cụm nháp cô lập cổng `5438` (`system_identifier = 7716603302843973232`):

### 2.1. `utt_ung_dung` có thể `DISABLE TRIGGER` / `DROP TRIGGER` (hoặc bỏ qua trigger không cần DDL) hay không?
- **CÓ — theo cả 3 con đường:**
  1. **Vượt ngầm không cần DDL (`SET LOCAL session_replication_role = 'replica'`):** Với quyền `rolsuper = true` (hoặc `rolreplication`), `utt_ung_dung` chỉ cần chạy `SET LOCAL session_replication_role = 'replica'; DELETE FROM audit_ops.audit_runs;` là xóa sạch lịch sử kiểm toán mà **không kích hoạt trigger mặc định (`ORIGIN`) và không để lại dấu vết DDL**!
     - *Bằng chứng thực nghiệm `SEC_02`:* `Audit rows dropped 2 -> 1 with ZERO DDL using session_replication_role='replica' as superuser utt_ung_dung` (**ĐÃ CHỨNG MINH**).
  2. **`DISABLE TRIGGER`:** Vì là `superuser` kiêm chủ sở hữu bảng (`table owner`), `utt_ung_dung` chạy được `ALTER TABLE audit_ops.audit_runs DISABLE TRIGGER trg_forbid_row_mutation;` rồi `DELETE` toàn bộ bảng.
     - *Bằng chứng thực nghiệm `SEC_03`:* `DISABLE TRIGGER succeeded; audit rows wiped 1 -> 0` (**ĐÃ CHỨNG MINH**).
  3. **`DROP TRIGGER`:** `utt_ung_dung` chạy được `DROP TRIGGER trg_forbid_row_mutation ON audit_ops.audit_runs;`.
     - *Bằng chứng thực nghiệm `SEC_04`:* `DROP TRIGGER` thành công (**ĐÃ CHỨNG MINH**).

### 2.2. `utt_ung_dung` có thể `ALTER TABLE` / `DROP TABLE` các bảng `audit_ops.*` hay không?
- **CÓ:** Vì vừa có `rolsuper = true` vừa là `relowner`, `utt_ung_dung` có toàn quyền `ALTER TABLE audit_ops.audit_runs ...` và `DROP TABLE audit_ops.audit_runs CASCADE;`.
  - *Bằng chứng thực nghiệm `SEC_04`:* `ALTER TABLE + DROP TABLE succeeded (to_regclass = None)` (**ĐÃ CHỨNG MINH**).

### 2.3. Người chạy ứng dụng (hoặc tiến trình FastAPI bị khai thác lỗi) có thể sửa lịch sử trực tiếp không?
- **CÓ (nếu chưa tách role):** Do FastAPI đang kết nối bằng `URL_CSDL=postgresql+psycopg://utt_ung_dung@127.0.0.1:5435/utt_ai_assistant_staging`, bất kỳ ai sở hữu chuỗi kết nối ứng dụng hoặc khai thác được một điểm tiêm SQL đều chạy với đặc quyền `SUPERUSER`, có thể sửa/xóa trực tiếp cả `audit_ops.*` lẫn `public.kho_hoi_dap` và `public.tai_lieu`.
- **Kết luận trung thực:** Chừng nào `utt_ung_dung` còn là `superuser` dùng chung cho cả ứng dụng lẫn migration, trigger `forbid_audit_mutation()` chỉ bảo vệ chống lỗi vô ý của script thông thường chứ **chưa tạo ra tính bất biến cứng trước chủ thể nắm tài khoản thực thi**.

---

## 3. So sánh & Phản biện 3 Phương án Phân quyền Bảo vệ Tính Bất biến của Audit

| Tiêu chí | Phương án 2A: Giữ 1 tài khoản `utt_ung_dung`, chỉ hạ `ALTER ROLE utt_ung_dung NOSUPERUSER` | Phương án 2B: Tách 2 tài khoản (`utt_app_runtime` và `utt_migrator`), để `utt_migrator` tự tạo `audit_ops` | **Phương án 2C (ĐƯỢC CHỌN): Phân tách 4 Role Độc lập (`utt_audit_owner`, `utt_approver`, `utt_migrator`, `utt_app_runtime`) + `ENABLE ALWAYS TRIGGER`** |
| :--- | :--- | :--- | :--- |
| **Chặn ứng dụng FastAPI sửa Audit & Tri thức** | **KHÔNG:** Ứng dụng vẫn dùng chung tài khoản với migration, vẫn ghi/xóa được `hoi_dap_nguon` và sở hữu các bảng hiện có. | **ĐẠT:** `utt_app_runtime` bị thu hồi toàn bộ quyền trên `audit_ops` và quyền ghi trên bảng tri thức. | **ĐẠT TUYỆT ĐỐI:** `utt_app_runtime` có `0` quyền trên `audit_ops`, chỉ `SELECT` trên 23 bảng tri thức/RBAC và chỉ `SELECT, INSERT, UPDATE` trên 10 bảng phiên chat/hỗ trợ. |
| **Chặn tài khoản Migration `DISABLE/DROP TRIGGER` hoặc `DROP TABLE audit_ops`** | **KHÔNG:** `utt_ung_dung` vẫn là chủ sở hữu (`relowner`) của bảng do mình tạo; trong PostgreSQL, **table owner không cần superuser vẫn `DISABLE/DROP TRIGGER` và `DROP TABLE` được**! | **KHÔNG:** Nếu `utt_migrator` chạy `CREATE TABLE audit_ops.*`, `utt_migrator` trở thành `relowner` và vẫn tự `DROP TRIGGER` / `DROP TABLE` được! | **ĐẠT:** `utt_audit_owner` (`NOLOGIN, NOSUPERUSER`) sở hữu độc quyền `audit_ops.*`; `utt_migrator` không phải owner nên mọi lệnh `DISABLE/DROP TRIGGER`, `ALTER/DROP TABLE` đều bị PostgreSQL từ chối ở cấp Engine! |
| **Chặn vượt trigger qua `session_replication_role = 'replica'`** | Chặn được với `NOSUPERUSER`, nhưng vẫn hở nếu admin bật replica mode. | Trigger mặc định (`ORIGIN`) vẫn bị bỏ qua nếu có tiến trình chạy ở chế độ `replica`. | **ĐẠT KÉP (Defense-in-Depth):** (1) `utt_migrator` không có quyền đổi `session_replication_role`; (2) Mọi trigger trên `audit_ops` đều đặt `ENABLE ALWAYS TRIGGER` (`tgenabled = 'A'`), kích hoạt chặn ngay cả trong chế độ `replica`! |
| **Bảo vệ khóa phê duyệt & Lịch sử `run_id`** | Không tách được quyền tự cấp vé phê duyệt. | `utt_migrator` sở hữu schema `audit_ops` nên tự chèn khóa công khai giả được. | **ĐẠT:** `utt_migrator` chỉ có `SELECT` trên `audit_ops.approval_public_keys` (`0` quyền ghi) và chỉ có `SELECT, INSERT` trên 6 bảng sổ cái (`0` `UPDATE/DELETE/TRUNCATE`), bảo toàn 100% mọi `run_id`. |

---

## 4. Ma trận Phân quyền Tối thiểu (Least-Privilege Role Matrix) Đề xuất cho Staging `5435`

> [!IMPORTANT]
> Kịch bản DDL dưới đây **CHƯA ĐƯỢC CHẠY** trên `127.0.0.1:5435` để tuân thủ tuyệt đối lệnh cấm thay đổi quyền Staging thật trước khi được phê duyệt. Kịch bản đã được kiểm thử thực tế thành công 100% trên cụm nháp cổng `5438`.

### 4.1. Bảng Ma trận Đặc quyền 4 Role

| Role | Cờ đăng nhập & Đặc quyền cụm | Quyền trên `public` (23 bảng Tri thức & RBAC) | Quyền trên `public` (10 bảng Hội thoại / Hỗ trợ) | Quyền trên `audit_ops.approval_public_keys` | Quyền trên 6 bảng Sổ cái `audit_ops.*` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`utt_audit_owner`** | `NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS NOINHERIT` | Không truy cập | Không truy cập | **Chủ sở hữu (`OWNER`)** — DBA dùng `SET ROLE utt_audit_owner` khi đăng ký khóa công khai của Người duyệt | **Chủ sở hữu (`OWNER`)** + gắn 12 `ENABLE ALWAYS TRIGGER` |
| **`utt_approver`** | `NOLOGIN` (Giữ khóa bí mật RSA-2048 ngoại tuyến độc lập ngoài DB) | Không cần quyền thực thi SQL | Không truy cập | Định danh chủ thể ký chứng chỉ phê duyệt ngoại tuyến | Không trực tiếp sửa bảng |
| **`utt_migrator`** | `LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS NOINHERIT` | `SELECT` trên `kho_hoi_dap`, `tai_lieu`, `phien_ban_tai_lieu`, `doan_tai_lieu`; **`SELECT, INSERT, DELETE` duy nhất trên `hoi_dap_nguon`** (`0` quyền sửa `kho_hoi_dap`!) | Chỉ `SELECT` đếm đối soát bất biến (`tin_nhan`, `phien_hoi_thoai`, `trich_dan_tin_nhan`) | **Chỉ `SELECT`** (`0 INSERT`, `0 UPDATE`, `0 DELETE`, `0 TRUNCATE`) | **Chỉ `SELECT, INSERT` (Append-Only)** (`0 UPDATE`, `0 DELETE`, `0 TRUNCATE`, `0 DDL`) |
| **`utt_app_runtime`** | `LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS NOINHERIT` | **Chỉ `SELECT`** (`0` quyền sửa Q&A, liên kết nguồn hay tài liệu!) | `SELECT, INSERT, UPDATE` (`phien_hoi_thoai`, `tin_nhan`, `trich_dan_tin_nhan`, `danh_gia_phan_hoi`, `nhat_ky_he_thong`, `phien_ho_tro_truc_tiep`, `tac_vu_xu_ly`, `ticket_ho_tro`, `tin_nhan_ho_tro`, `trang_thai_can_bo`) | **`0` quyền (`REVOKE ALL`)** | **`0` quyền (`REVOKE ALL ON SCHEMA audit_ops`)** |

### 4.2. Kịch bản DDL Chuẩn bị Sẵn Chờ DBA Phê duyệt Thực thi

```sql
BEGIN;

CREATE ROLE utt_audit_owner NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS NOINHERIT;
CREATE ROLE utt_approver    NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS NOINHERIT;
CREATE ROLE utt_migrator    LOGIN PASSWORD '<DBA_SET_STRONG_SECRET_1>' NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS NOINHERIT;
CREATE ROLE utt_app_runtime LOGIN PASSWORD '<DBA_SET_STRONG_SECRET_2>' NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS NOINHERIT;

REVOKE CREATE ON SCHEMA public FROM PUBLIC, utt_migrator, utt_app_runtime;
GRANT USAGE ON SCHEMA public TO utt_migrator, utt_app_runtime;

CREATE SCHEMA IF NOT EXISTS audit_ops AUTHORIZATION utt_audit_owner;
REVOKE ALL ON SCHEMA audit_ops FROM PUBLIC, utt_app_runtime;

SET LOCAL ROLE utt_audit_owner;

CREATE TABLE IF NOT EXISTS audit_ops.approval_public_keys (
    key_id                  VARCHAR(64) PRIMARY KEY,
    rsa_modulus_hex         TEXT NOT NULL CHECK (length(rsa_modulus_hex) = 512 AND rsa_modulus_hex ~ '^[89a-f][0-9a-f]+$'),
    rsa_exponent            INT  NOT NULL CHECK (rsa_exponent = 65537),
    pubkey_sha256           CHAR(64) NOT NULL,
    approver_identity       TEXT NOT NULL,
    enabled                 BOOLEAN NOT NULL DEFAULT TRUE,
    registered_at           TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
    CHECK (pubkey_sha256 = encode(sha256(convert_to(rsa_modulus_hex || ':' || rsa_exponent::text, 'UTF8')), 'hex'))
);

CREATE TABLE IF NOT EXISTS audit_ops.consumed_approvals (
    approval_id             UUID PRIMARY KEY,
    key_id                  VARCHAR(64) NOT NULL REFERENCES audit_ops.approval_public_keys(key_id),
    operation_code          VARCHAR(32) NOT NULL CHECK (operation_code IN ('PHASE1_APPLY', 'PHASE1_UNDO')),
    plan_code               VARCHAR(64) NOT NULL,
    target_run_id           UUID NOT NULL,
    script_version          VARCHAR(64) NOT NULL,
    script_sha256           CHAR(64) NOT NULL,
    manifest_sha256         CHAR(64) NOT NULL,
    signature_sha256        CHAR(64) NOT NULL,
    issued_at_epoch         BIGINT NOT NULL,
    expires_at_epoch        BIGINT NOT NULL,
    consumed_by             TEXT NOT NULL,
    consumed_at             TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp()
);

-- (Cùng 5 bảng sổ cái append-only: audit_runs, audit_events, audit_before_image_qa,
--  audit_before_image_links, audit_created_links gắn ENABLE ALWAYS TRIGGER trg_forbid_row_mutation & trg_forbid_truncate)

RESET ROLE;

GRANT USAGE ON SCHEMA audit_ops TO utt_migrator;
GRANT SELECT ON audit_ops.approval_public_keys TO utt_migrator;
GRANT SELECT, INSERT ON
    audit_ops.consumed_approvals,
    audit_ops.audit_runs,
    audit_ops.audit_events,
    audit_ops.audit_before_image_qa,
    audit_ops.audit_before_image_links,
    audit_ops.audit_created_links
TO utt_migrator;
GRANT USAGE, SELECT ON SEQUENCE audit_ops.audit_events_event_seq_seq TO utt_migrator;

GRANT SELECT ON public.kho_hoi_dap, public.tai_lieu, public.phien_ban_tai_lieu, public.doan_tai_lieu,
                public.tin_nhan, public.phien_hoi_thoai, public.trich_dan_tin_nhan TO utt_migrator;
GRANT SELECT, INSERT, DELETE ON public.hoi_dap_nguon TO utt_migrator;

-- Phân quyền chỉ đọc tri thức + chỉ ghi bảng hội thoại cho utt_app_runtime (33 bảng thực tế)
GRANT SELECT ON
    public.bien_the_cau_hoi, public.cau_hinh_he_thong, public.cau_hoi_kiem_thu, public.chu_de_tai_lieu,
    public.doan_tai_lieu, public.doi_tuong_nguoi_dung, public.hoi_dap_chu_de, public.hoi_dap_doi_tuong,
    public.hoi_dap_nguon, public.ket_qua_kiem_thu, public.kho_hoi_dap, public.lich_su_cap_nhat_hoi_dap,
    public.nguoi_dung, public.phien_ban_tai_lieu, public.sieu_du_lieu_tai_lieu, public.tai_lieu,
    public.tai_lieu_chu_de, public.tai_lieu_doi_tuong, public.tep_tai_lieu, public.trang_tai_lieu,
    public.tu_dien_thuat_ngu, public.vai_tro, public.vai_tro_nguoi_dung
TO utt_app_runtime;

GRANT SELECT, INSERT, UPDATE ON
    public.danh_gia_phan_hoi, public.nhat_ky_he_thong, public.phien_ho_tro_truc_tiep, public.phien_hoi_thoai,
    public.tac_vu_xu_ly, public.ticket_ho_tro, public.tin_nhan, public.tin_nhan_ho_tro,
    public.trang_thai_can_bo, public.trich_dan_tin_nhan
TO utt_app_runtime;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO utt_app_runtime;

COMMIT;
```

---

## 5. Bằng chứng Kiểm chứng Sau Khi Áp dụng Mô hình 4 Role trên Cụm Nháp Cổng `5438`

| Mã phép thử | Tác nhân thực thi | Thao tác tấn công / Kiểm chứng | Kết quả thực tế từ PostgreSQL 16 Engine | Kết luận |
| :--- | :--- | :--- | :--- | :---: |
| `SEC_05a` | `utt_app_runtime` | `SELECT COUNT(*) FROM audit_ops.audit_runs` | `DENIED (InsufficientPrivilege)` | **BỊ CHẶN 100%** |
| `SEC_05b` | `utt_app_runtime` | `UPDATE public.kho_hoi_dap ...` / `DELETE FROM public.hoi_dap_nguon` / `DELETE FROM public.tai_lieu` | `DENIED (InsufficientPrivilege)` cả 3 lệnh; `SELECT` tri thức vẫn đọc bình thường (`150` Q&A) | **BỊ CHẶN 100%** |
| `SEC_06a` | `utt_migrator` | `SET session_replication_role = 'replica'` | `DENIED (InsufficientPrivilege)` | **BỊ CHẶN 100%** |
| `SEC_06b` | `utt_migrator` | `ALTER TABLE audit_ops.audit_runs DISABLE TRIGGER ...` và `DROP TRIGGER ...` | `DENIED (InsufficientPrivilege: must be owner of table audit_runs)` | **BỊ CHẶN 100%** |
| `SEC_06c` | `utt_migrator` | `ALTER TABLE audit_ops.audit_runs ...` và `DROP TABLE audit_ops.audit_runs CASCADE` | `DENIED (InsufficientPrivilege: must be owner of table audit_runs)` | **BỊ CHẶN 100%** |
| `SEC_06d` | `utt_migrator` | `INSERT INTO audit_ops.approval_public_keys (...)` (cố tự chèn khóa phê duyệt giả) | `DENIED (InsufficientPrivilege)` | **BỊ CHẶN 100%** |
| `SEC_06e` | `utt_migrator` | `UPDATE public.kho_hoi_dap SET trang_thai_hieu_luc = 'CON_HIEU_LUC'` | `DENIED (InsufficientPrivilege)` | **BỊ CHẶN 100%** |
| `SEC_07` | Phiên đặt `session_replication_role = 'replica'` | `DELETE FROM audit_ops.audit_runs` khi đã bật `ENABLE ALWAYS TRIGGER` (`tgenabled = 'A'`) | `IMMUTABLE_AUDIT_VIOLATION: Operation DELETE on audit_ops.audit_runs is strictly forbidden` | **CHẶN NGAY CẢ TRONG CHẾ ĐỘ REPLICA** |
