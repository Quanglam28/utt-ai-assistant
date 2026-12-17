-- =============================================================================
-- TỆP: PHASE1-STAGING-STRICT-GUARD.sql (PHIÊN BẢN V3 - RELEASE ARTIFACT INTEGRITY GATE)
-- DỰ ÁN: UTT AI Assistant
-- MÔI TRƯỜNG ĐÍCH DUY NHẤT: `utt_ai_assistant_staging` trên cổng 5435
--                           (system_identifier = 7714358299993459420).
-- TRẠNG THÁI HIỆN TẠI: CHƯA ĐƯỢC PHÉP CHẠY (CHỜ DBA TÁCH 4 ROLE & NGƯỜI DUYỆT KÝ ARTIFACT).
--
-- CƠ CHẾ TOÀN VẸN ARTIFACT ĐÃ KÝ & TÁCH QUYỀN ĐỘC LẬP (ZERO CUSTOM CRYPTO):
--   1. KHÔNG TỰ VIẾT MẬT MÃ TÙY BIẾN TRONG PL/pgSQL & KHÔNG LẤY SCRIPT_SHA256 TỰ THAM CHIẾU:
--      - Toàn bộ chữ ký số sử dụng chuẩn công nghiệp X.509 / PEM RSA-2048
--        (`RSASSA-PKCS1-v1_5` + `SHA-256`, kiểm chứng độc lập bằng `openssl dgst -sha256 -verify`
--        và thư viện chuẩn `cryptography` trong `backend/cong_cu/chay_artifact_sql_da_ky.py`).
--      - Trusted Runner đọc tệp `.sql` đúng 1 lần vào RAM, xác minh chữ ký RSA-2048 trên
--        `.manifest.json` VÀ đối chiếu `sha256(sql_bytes) == manifest.sql_file_sha256`
--        TRƯỚC khi mở kết nối DB, rồi truyền trực tiếp `sql_bytes` qua `stdin` tới `psql`
--        (0 đọc lại tệp trên đĩa = 0 TOCTOU; sửa dù chỉ 1 byte sẽ DỪNG TRƯỚC MỌI KẾT NỐI DB).
--   2. XÁC MINH ĐỘC LẬP GIỮA NGƯỜI PHÊ DUYỆT VÀ NGƯỜI TRIỂN KHAI TRONG CSDL:
--      - Kênh Người phê duyệt / DBA độc lập (`utt_audit_owner`) ghim trước bản phát hành vào
--        `audit_ops.approved_releases` (bảng mà `utt_migrator` CHỈ CÓ QUYỀN `SELECT`, 0 quyền ghi!).
--      - Bước 0 & Bước 1 đối chiếu trực tiếp `utt.approval_id` và `utt.runner_verified_script_sha256`
--        với `audit_ops.approved_releases`, đồng thời tự tính động `QA8_SHA256` (8 UUID) và
--        `PAIRS21_SHA256` (21 cặp liên kết) từ dữ liệu thực thi để chặn mọi hành vi vượt rào `psql`.
--   3. KHÔNG lưu bí mật phê duyệt hay chữ ký thô trong `audit_ops` (chỉ lưu mã băm SHA-256).
-- =============================================================================

BEGIN;

SET LOCAL lock_timeout = '3s';
SET LOCAL statement_timeout = '15s';

-- =============================================================================
-- BƯỚC 0: STRICT ENVIRONMENT, LEAST-PRIVILEGE & SEPARATION-OF-DUTIES GUARD
--         (CHẠY TRƯỚC MỌI CÂU LỆNH; KỊCH BẢN MIGRATION KHÔNG CHỨA BẤT KỲ DDL NÀO)
-- =============================================================================
DO $strict_staging_guard$
DECLARE
    v_expected_db       CONSTANT TEXT   := 'utt_ai_assistant_staging';
    v_expected_sys_id   CONSTANT BIGINT := 7714358299993459420;
    v_expected_port     CONSTANT INT    := 5435;
    v_expected_role     CONSTANT TEXT   := 'utt_migrator';
    v_expected_mode     CONSTANT TEXT   := 'STAGING_5435_APPROVED';

    v_cur_db            TEXT := current_database();
    v_cur_user          TEXT := current_user;
    v_sess_user         TEXT := session_user;
    v_cur_port          INT  := inet_server_port();
    v_cur_sys_id        BIGINT;
    v_exec_target       TEXT := coalesce(current_setting('utt.execution_target', true), '');
    v_approval_id_txt   TEXT := trim(coalesce(current_setting('utt.approval_id', true), ''));
    v_runner_sha256     TEXT := lower(trim(coalesce(current_setting('utt.runner_verified_script_sha256', true), '')));

    v_is_super          BOOLEAN;
    v_can_createrole    BOOLEAN;
    v_can_createdb      BOOLEAN;
    v_can_repl          BOOLEAN;
    v_can_bypassrls     BOOLEAN;
    v_always_trig_cnt   INT;
    v_owned_audit_cnt   INT;
BEGIN
    -- 1. Kiểm tra định danh CSDL đích
    IF v_cur_db IS DISTINCT FROM v_expected_db THEN
        RAISE EXCEPTION 'ABORT_STRICT_DB_GUARD [STAGING_ONLY]: Expected database "%", connected to "%"',
            v_expected_db, v_cur_db;
    END IF;

    -- 2. Kiểm tra cổng TCP vật lý = 5435 (chặn cứng Docker 5433 & Production 5432)
    IF v_cur_port IS DISTINCT FROM v_expected_port THEN
        RAISE EXCEPTION 'ABORT_STRICT_DB_GUARD [WRONG_PORT]: Expected port %, connected to port %',
            v_expected_port, coalesce(v_cur_port::text, 'LOCAL_SOCKET_OR_NULL');
    END IF;

    -- 3. Kiểm tra định danh cụm vật lý mức initdb
    SELECT system_identifier INTO v_cur_sys_id FROM pg_control_system();
    IF v_cur_sys_id IS DISTINCT FROM v_expected_sys_id THEN
        RAISE EXCEPTION 'ABORT_STRICT_DB_GUARD [WRONG_CLUSTER]: Expected system_identifier %, got %',
            v_expected_sys_id, v_cur_sys_id;
    END IF;

    -- 4. Kiểm tra chế độ thực thi tường minh
    IF v_exec_target IS DISTINCT FROM v_expected_mode THEN
        RAISE EXCEPTION 'ABORT_STRICT_DB_GUARD [UNAPPROVED_EXECUTION]: utt.execution_target must equal "%", got "%"',
            v_expected_mode, v_exec_target;
    END IF;

    -- 5. Kiểm tra Least Privilege: CẤM superuser (utt_ung_dung) và bắt buộc chạy bằng utt_migrator
    SELECT bool_or(rolsuper), bool_or(rolcreaterole), bool_or(rolcreatedb),
           bool_or(rolreplication), bool_or(rolbypassrls)
      INTO v_is_super, v_can_createrole, v_can_createdb, v_can_repl, v_can_bypassrls
      FROM pg_roles
     WHERE rolname IN (v_cur_user, v_sess_user);

    IF coalesce(v_is_super, true) THEN
        RAISE EXCEPTION 'ABORT_PRIVILEGE_VIOLATION [EXECUTOR_IS_SUPERUSER]: Role "%" / session "%" has SUPERUSER privilege; DBA must apply 4-role least-privilege split first!',
            v_cur_user, v_sess_user;
    END IF;

    IF v_cur_user IS DISTINCT FROM v_expected_role OR v_sess_user IS DISTINCT FROM v_expected_role THEN
        RAISE EXCEPTION 'ABORT_PRIVILEGE_VIOLATION [WRONG_EXECUTOR_ROLE]: Expected dedicated role "%", got current="%" / session="%"',
            v_expected_role, v_cur_user, v_sess_user;
    END IF;

    IF v_can_createrole OR v_can_createdb OR v_can_repl OR v_can_bypassrls THEN
        RAISE EXCEPTION 'ABORT_PRIVILEGE_VIOLATION [EXCESSIVE_ROLE_FLAGS]: Executor role "%" must not hold CREATEROLE/CREATEDB/REPLICATION/BYPASSRLS!',
            v_cur_user;
    END IF;

    -- 6. Kiểm tra Separation of Duties (SoD): Người thực thi KHÔNG được giữ quyền phê duyệt hoặc sở hữu audit_ops
    IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'utt_approver')
       AND pg_has_role(v_cur_user, 'utt_approver', 'MEMBER') THEN
        RAISE EXCEPTION 'ABORT_SOD_VIOLATION [EXECUTOR_HAS_APPROVER_ROLE]: Executor "%" must never be a member of utt_approver!', v_cur_user;
    END IF;

    IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'utt_audit_owner')
       AND pg_has_role(v_cur_user, 'utt_audit_owner', 'MEMBER') THEN
        RAISE EXCEPTION 'ABORT_SOD_VIOLATION [EXECUTOR_HAS_AUDIT_OWNER_ROLE]: Executor "%" must never be a member of utt_audit_owner!', v_cur_user;
    END IF;

    IF to_regclass('audit_ops.approval_public_keys') IS NULL
       OR to_regclass('audit_ops.approved_releases') IS NULL
       OR to_regclass('audit_ops.consumed_approvals') IS NULL
       OR to_regclass('audit_ops.audit_runs') IS NULL
       OR to_regclass('audit_ops.audit_events') IS NULL
       OR to_regclass('audit_ops.audit_before_image_qa') IS NULL
       OR to_regclass('audit_ops.audit_before_image_links') IS NULL
       OR to_regclass('audit_ops.audit_created_links') IS NULL THEN
        RAISE EXCEPTION 'ABORT_MISSING_IMMUTABLE_AUDIT_SCHEMA: audit_ops ledger & approved_releases must be pre-provisioned by DBA/utt_audit_owner!';
    END IF;

    IF has_table_privilege(v_cur_user, 'audit_ops.approval_public_keys', 'INSERT')
       OR has_table_privilege(v_cur_user, 'audit_ops.approval_public_keys', 'UPDATE')
       OR has_table_privilege(v_cur_user, 'audit_ops.approval_public_keys', 'DELETE')
       OR has_table_privilege(v_cur_user, 'audit_ops.approval_public_keys', 'TRUNCATE')
       OR has_table_privilege(v_cur_user, 'audit_ops.approved_releases', 'INSERT')
       OR has_table_privilege(v_cur_user, 'audit_ops.approved_releases', 'UPDATE')
       OR has_table_privilege(v_cur_user, 'audit_ops.approved_releases', 'DELETE')
       OR has_table_privilege(v_cur_user, 'audit_ops.approved_releases', 'TRUNCATE') THEN
        RAISE EXCEPTION 'ABORT_SOD_VIOLATION [EXECUTOR_CAN_MUTATE_APPROVAL_REGISTRY]: Executor "%" must NOT have write privilege on approval_public_keys or approved_releases!',
            v_cur_user;
    END IF;

    IF has_table_privilege(v_cur_user, 'audit_ops.audit_runs', 'UPDATE')
       OR has_table_privilege(v_cur_user, 'audit_ops.audit_runs', 'DELETE')
       OR has_table_privilege(v_cur_user, 'audit_ops.audit_runs', 'TRUNCATE') THEN
        RAISE EXCEPTION 'ABORT_SOD_VIOLATION [EXECUTOR_CAN_MUTATE_AUDIT_LEDGER]: Executor "%" must NOT have UPDATE/DELETE/TRUNCATE on audit_ops!',
            v_cur_user;
    END IF;

    -- 6b. Kiểm tra thu hẹp quyền Pha 1: utt_migrator CHỈ có SELECT trên kho_hoi_dap (0 INSERT/UPDATE/DELETE/TRUNCATE)
    --     và KHÔNG có quyền UPDATE/TRUNCATE trên hoi_dap_nguon
    IF has_table_privilege(v_cur_user, 'public.kho_hoi_dap', 'INSERT')
       OR has_table_privilege(v_cur_user, 'public.kho_hoi_dap', 'UPDATE')
       OR has_table_privilege(v_cur_user, 'public.kho_hoi_dap', 'DELETE')
       OR has_table_privilege(v_cur_user, 'public.kho_hoi_dap', 'TRUNCATE') THEN
        RAISE EXCEPTION 'ABORT_PRIVILEGE_VIOLATION [EXCESSIVE_KHO_HOI_DAP_PRIVS]: Phase 1 executor "%" must NEVER hold INSERT/UPDATE/DELETE/TRUNCATE on public.kho_hoi_dap!',
            v_cur_user;
    END IF;

    IF has_table_privilege(v_cur_user, 'public.hoi_dap_nguon', 'UPDATE')
       OR has_table_privilege(v_cur_user, 'public.hoi_dap_nguon', 'TRUNCATE') THEN
        RAISE EXCEPTION 'ABORT_PRIVILEGE_VIOLATION [EXCESSIVE_HOI_DAP_NGUON_PRIVS]: Phase 1 executor "%" must NOT hold UPDATE/TRUNCATE on public.hoi_dap_nguon!',
            v_cur_user;
    END IF;

    SELECT COUNT(*) INTO v_owned_audit_cnt
    FROM pg_class c
    JOIN pg_namespace n ON n.oid = c.relnamespace
    WHERE n.nspname = 'audit_ops'
      AND c.relkind = 'r'
      AND pg_get_userbyid(c.relowner) = v_cur_user;

    IF v_owned_audit_cnt <> 0 THEN
        RAISE EXCEPTION 'ABORT_SOD_VIOLATION [EXECUTOR_OWNS_AUDIT_TABLES]: Executor "%" owns % table(s) in audit_ops!',
            v_cur_user, v_owned_audit_cnt;
    END IF;

    SELECT COUNT(*) INTO v_always_trig_cnt
    FROM pg_trigger tg
    JOIN pg_class c ON c.oid = tg.tgrelid
    JOIN pg_namespace n ON n.oid = c.relnamespace
    WHERE n.nspname = 'audit_ops'
      AND c.relname IN (
          'approved_releases',
          'consumed_approvals',
          'audit_runs',
          'audit_events',
          'audit_before_image_qa',
          'audit_before_image_links',
          'audit_created_links'
      )
      AND tg.tgname IN ('trg_forbid_row_mutation', 'trg_forbid_truncate')
      AND tg.tgenabled = 'A';

    IF v_always_trig_cnt <> 14 THEN
        RAISE EXCEPTION 'ABORT_IMMUTABILITY_TRIGGER_MISSING: Expected 14 ENABLE ALWAYS triggers (tgenabled=A) on 7 audit_ops tables, found %',
            v_always_trig_cnt;
    END IF;

    -- Kiểm tra bắt buộc cổng chặn SQL tùy ý (ENABLE ALWAYS payload-bound triggers trên hoi_dap_nguon & consumed_approvals)
    SELECT COUNT(*) INTO v_always_trig_cnt
    FROM pg_trigger tg
    JOIN pg_class c ON c.oid = tg.tgrelid
    JOIN pg_namespace n ON n.oid = c.relnamespace
    WHERE (
            (n.nspname = 'public' AND c.relname = 'hoi_dap_nguon' AND tg.tgname IN ('trg_guard_hoi_dap_nguon_row', 'trg_guard_hoi_dap_nguon_truncate'))
         OR (n.nspname = 'audit_ops' AND c.relname = 'consumed_approvals' AND tg.tgname IN ('trg_guard_consumed_approvals_insert', 'trg_commit_verify_consumed_approval'))
          )
      AND tg.tgenabled = 'A';

    IF v_always_trig_cnt <> 4 THEN
        RAISE EXCEPTION 'ABORT_MISSING_PAYLOAD_GATE_TRIGGERS: Expected 4 ENABLE ALWAYS payload-gate triggers (hoi_dap_nguon + consumed_approvals), found %',
            v_always_trig_cnt;
    END IF;

    IF v_approval_id_txt = '' OR v_approval_id_txt !~* '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$' THEN
        RAISE EXCEPTION 'ABORT_INVALID_APPROVAL_ID: Valid UUID utt.approval_id from Trusted Runner is required; arbitrary strings are rejected!';
    END IF;

    IF v_runner_sha256 !~ '^[0-9a-f]{64}$' THEN
        RAISE EXCEPTION 'ABORT_MISSING_RUNNER_SCRIPT_HASH: Valid 64-hex utt.runner_verified_script_sha256 from Trusted Runner is required!';
    END IF;
END $strict_staging_guard$;

-- =============================================================================
-- BƯỚC 1: ĐỐI SOÁT BẢN PHÁT HÀNH ĐÃ DUYỆT ĐỘC LẬP (approved_releases) & MÃ BĂM
--         DỮ LIỆU ĐỘNG (QA8_SHA256 + PAIRS21_SHA256) & GẮN 21 LIÊN KẾT NGUỒN
-- =============================================================================
DO $phase1_staging_apply$
DECLARE
    v_op_code               CONSTANT VARCHAR(32) := 'PHASE1_APPLY';
    v_plan_code             CONSTANT VARCHAR(64) := 'PHASE1_1710_LINKS';
    v_script_version        CONSTANT VARCHAR(64) := 'PHASE1-STAGING-STRICT-GUARD-V3';
    v_exec_mode             CONSTANT VARCHAR(32) := 'STAGING_5435_APPROVED';

    v_tl_1710               CONSTANT UUID := '437e269e-8acc-4cca-8973-aa1cdb9bf4d9';
    v_pb_1710               CONSTANT UUID := '0bfb5194-97e0-4e31-84d3-1deef5e75253';
    v_blocked_stt91         CONSTANT UUID := '07185dd2-2d22-4869-91a7-ac3b06b21355';

    v_requested_run_id      TEXT := trim(coalesce(current_setting('utt.run_id', true), ''));
    v_approval_id           UUID := lower(trim(current_setting('utt.approval_id')))::uuid;
    v_runner_sha256         TEXT := lower(trim(current_setting('utt.runner_verified_script_sha256')));
    v_now_epoch             BIGINT := extract(epoch FROM clock_timestamp())::bigint;

    v_rel                   audit_ops.approved_releases%ROWTYPE;
    v_key_enabled           BOOLEAN;

    v_qa8_count             INT;
    v_qa8_sha256            TEXT;
    v_pairs21_count         INT;
    v_pairs21_sha256        TEXT;

    v_run_id                UUID;
    v_sys_id                BIGINT;
    v_so_hieu_1710          VARCHAR;
    v_ten_vb_1710           VARCHAR;

    v_col_count             INT;
    v_pk_ok                 BOOLEAN;
    v_fk_count              INT;
    v_tg_count              INT;

    v_qa_total_before       INT;
    v_qa_active_before      INT;
    v_qa_hold_before        INT;
    v_qa_max_upd_before     TIMESTAMPTZ;
    v_qa150_sha256_before   TEXT;
    v_msg_before            BIGINT;
    v_sess_before           BIGINT;
    v_cite_before           BIGINT;
    v_links_before          INT;
    v_pre_target_links      INT;
    v_stt91_links           INT;
    v_stt91_status          VARCHAR;
    v_chunks_1710           INT;

    v_verified_pairs        INT;
    v_inserted              INT;

    v_qa_total_after        INT;
    v_qa_active_after       INT;
    v_qa_hold_after         INT;
    v_qa_max_upd_after      TIMESTAMPTZ;
    v_qa150_sha256_after    TEXT;
    v_msg_after             BIGINT;
    v_sess_after            BIGINT;
    v_cite_after            BIGINT;
    v_links_after           INT;
    v_target_1710_links     INT;
    v_null_col_rows         INT;
BEGIN
    PERFORM pg_advisory_xact_lock(17102024, 1);
    LOCK TABLE public.hoi_dap_nguon IN SHARE ROW EXCLUSIVE MODE;

    -- 1. Chống phát lại (single-use replay protection) trước khi thực thi
    IF EXISTS (SELECT 1 FROM audit_ops.consumed_approvals WHERE approval_id = v_approval_id) THEN
        RAISE EXCEPTION 'ABORT_REPLAYED_APPROVAL_ID: approval_id % has already been consumed; single-use policy enforced!',
            v_approval_id;
    END IF;

    -- 2. Tra cứu bản phát hành đã được Người phê duyệt / DBA ghim độc lập vào audit_ops.approved_releases
    SELECT r.*
      INTO v_rel
      FROM audit_ops.approved_releases r
     WHERE r.approval_id = v_approval_id;

    IF v_rel.approval_id IS NULL THEN
        RAISE EXCEPTION 'ABORT_UNREGISTERED_RELEASE_APPROVAL: approval_id % is NOT registered in audit_ops.approved_releases by Approver/DBA!',
            v_approval_id;
    END IF;

    SELECT k.enabled
      INTO v_key_enabled
      FROM audit_ops.approval_public_keys k
     WHERE k.key_id = v_rel.key_id;

    IF coalesce(v_key_enabled, FALSE) IS NOT TRUE THEN
        RAISE EXCEPTION 'ABORT_DISABLED_APPROVER_KEY: Approver public key "%" is missing or disabled!', v_rel.key_id;
    END IF;

    SELECT system_identifier INTO v_sys_id FROM pg_control_system();

    IF v_rel.operation_code IS DISTINCT FROM v_op_code
       OR v_rel.plan_code IS DISTINCT FROM v_plan_code
       OR v_rel.script_version IS DISTINCT FROM v_script_version THEN
        RAISE EXCEPTION 'ABORT_RELEASE_METADATA_MISMATCH: Approved release (op=%, plan=%, ver=%) does not match script (op=%, plan=%, ver=%)!',
            v_rel.operation_code, v_rel.plan_code, v_rel.script_version,
            v_op_code, v_plan_code, v_script_version;
    END IF;

    IF v_rel.target_database IS DISTINCT FROM current_database()
       OR v_rel.system_identifier IS DISTINCT FROM v_sys_id
       OR v_rel.server_port IS DISTINCT FROM inet_server_port() THEN
        RAISE EXCEPTION 'ABORT_RELEASE_ENVIRONMENT_MISMATCH: Approved release targets (% / sys=% / port=%), current is (% / sys=% / port=%)!',
            v_rel.target_database, v_rel.system_identifier, v_rel.server_port,
            current_database(), v_sys_id, inet_server_port();
    END IF;

    IF v_rel.expires_at_epoch <= v_rel.issued_at_epoch
       OR v_now_epoch > v_rel.expires_at_epoch
       OR v_rel.issued_at_epoch > (v_now_epoch + 300) THEN
        RAISE EXCEPTION 'ABORT_EXPIRED_RELEASE_APPROVAL: Release window [%..%] invalid at epoch %!',
            v_rel.issued_at_epoch, v_rel.expires_at_epoch, v_now_epoch;
    END IF;

    IF trim(v_rel.expected_script_sha256) IS DISTINCT FROM v_runner_sha256 THEN
        RAISE EXCEPTION 'ABORT_SCRIPT_SHA256_MISMATCH: Runner script SHA-256 (%) does not match Approver-pinned expected_script_sha256 (%)!',
            v_runner_sha256, trim(v_rel.expected_script_sha256);
    END IF;

    IF v_requested_run_id <> '' THEN
        IF v_requested_run_id !~* '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$' THEN
            RAISE EXCEPTION 'ABORT_INVALID_RUN_ID_FORMAT: utt.run_id "%" is not a valid UUID!', v_requested_run_id;
        END IF;
        v_run_id := lower(v_requested_run_id)::uuid;
    ELSE
        v_run_id := gen_random_uuid();
    END IF;

    IF EXISTS (SELECT 1 FROM audit_ops.audit_runs WHERE run_id = v_run_id) THEN
        RAISE EXCEPTION 'ABORT_DUPLICATE_RUN_ID: run_id % already exists in audit_ops.audit_runs; reuse is forbidden!', v_run_id;
    END IF;

    -- 3. Dựng bảng tạm 21 cặp liên kết để tự tính động QA8_SHA256 & PAIRS21_SHA256 và đối chiếu với approved_releases
    CREATE TEMP TABLE tmp_phase1_verified_links (
        stt_json                INT NOT NULL,
        ma_lien_ket             UUID NOT NULL PRIMARY KEY,
        qa_id                   UUID NOT NULL,
        doan_id                 UUID NOT NULL,
        expected_page           INT NOT NULL,
        expected_q_snippet      TEXT NOT NULL,
        expected_a_snippet      TEXT NOT NULL,
        expected_chunk_snippet  TEXT NOT NULL,
        UNIQUE (qa_id, doan_id)
    ) ON COMMIT DROP;

    INSERT INTO tmp_phase1_verified_links (
        stt_json, ma_lien_ket, qa_id, doan_id, expected_page,
        expected_q_snippet, expected_a_snippet, expected_chunk_snippet
    )
    SELECT
        raw.stt_json,
        md5(v_run_id::text || ':' || raw.qa_id::text || ':' || raw.doan_id::text)::uuid,
        raw.qa_id::uuid,
        raw.doan_id::uuid,
        raw.expected_page,
        raw.expected_q_snippet,
        raw.expected_a_snippet,
        raw.expected_chunk_snippet
    FROM (VALUES
        (13,  'dea7c68a-59cc-402c-b180-36f26edb0257', 'f8f33fb0-2100-4e93-b6c4-40a997e0e7c1', 23, 'Các đợt xét tốt nghiệp', 'tối thiểu 4 đợt', 'tối thiểu 4 đợt'),
        (13,  'dea7c68a-59cc-402c-b180-36f26edb0257', '0b6f5a2b-1361-4b3b-ab57-96c39ad2131b', 1,  'Các đợt xét tốt nghiệp', 'từ khóa 75 trở về sau', 'từ khóa 75 về sau'),
        (70,  '3ad10334-d677-4a95-a584-c47db43eaf95', '0f812d74-4a47-43ee-baa6-1cab80729915', 24, 'Sau khi tốt nghiệp bao lâu', 'trong thời hạn 03 tháng', 'trong thời hạn 03 tháng'),
        (70,  '3ad10334-d677-4a95-a584-c47db43eaf95', '0b6f5a2b-1361-4b3b-ab57-96c39ad2131b', 1,  'Sau khi tốt nghiệp bao lâu', 'từ khóa 75 trở về sau', 'từ khóa 75 về sau'),
        (83,  'a8684a92-f6a6-4738-84dd-a1f173023e1b', 'd4429c00-c0bb-499f-8847-eb4b0cd73ba6', 25, 'chuyển ngành học trong trường UTT', 'năm thứ nhất hoặc năm cuối khóa', 'chuyển sang học một chương trình'),
        (83,  'a8684a92-f6a6-4738-84dd-a1f173023e1b', 'b27b995a-4637-4919-9946-1df4e7b43fbc', 26, 'chuyển ngành học trong trường UTT', 'Trưởng phòng Đào tạo', 'trưởng phòng Đào tạo'),
        (83,  'a8684a92-f6a6-4738-84dd-a1f173023e1b', '0b6f5a2b-1361-4b3b-ab57-96c39ad2131b', 1,  'chuyển ngành học trong trường UTT', 'từ khóa 75 trở về sau', 'từ khóa 75 về sau'),
        (85,  '1bb98959-1553-49a2-a0fb-ce4c36a4d4fe', 'd9ba6cf2-2bc4-4ca6-b331-5aa2d9c05063', 27, 'học cùng lúc hai chương trình', 'chương trình thứ hai sớm nhất', 'chương trình thứ hai'),
        (85,  '1bb98959-1553-49a2-a0fb-ce4c36a4d4fe', '0b6f5a2b-1361-4b3b-ab57-96c39ad2131b', 1,  'học cùng lúc hai chương trình', 'từ khóa 75 trở về sau', 'từ khóa 75 về sau'),
        (96,  'ead23672-c7e4-4078-9924-6c39a6cf382a', '9272a128-bfc7-484b-8fcb-6ccec511e440', 15, 'Thang điểm đánh giá học phần', '8,0 đến 8,4', '8,0 đến 8,4'),
        (96,  'ead23672-c7e4-4078-9924-6c39a6cf382a', 'f37ce6ea-5764-446e-abb2-8e75e06c7263', 20, 'Thang điểm đánh giá học phần', 'Điều 10 Khoản 2', 'điểm chữ của học phần được quy đổi về điểm số'),
        (96,  'ead23672-c7e4-4078-9924-6c39a6cf382a', '64d8903f-b526-4e0d-bcd1-fbf56cb71bf6', 21, 'Thang điểm đánh giá học phần', '3,5', '3,5'),
        (96,  'ead23672-c7e4-4078-9924-6c39a6cf382a', '0b6f5a2b-1361-4b3b-ab57-96c39ad2131b', 1,  'Thang điểm đánh giá học phần', 'từ khóa 75 trở về sau', 'từ khóa 75 về sau'),
        (140, '5db03556-61e1-4eeb-b17d-a4ba2b620733', 'd4429c00-c0bb-499f-8847-eb4b0cd73ba6', 25, 'xin nghỉ học tạm thời', 'tối thiểu 01 học kỳ tại Trường', 'tối thiểu 01 học kỳ'),
        (140, '5db03556-61e1-4eeb-b17d-a4ba2b620733', '0b6f5a2b-1361-4b3b-ab57-96c39ad2131b', 1,  'xin nghỉ học tạm thời', 'từ khóa 75 trở về sau', 'từ khóa 75 về sau'),
        (141, '4c2cf9a4-e070-44ad-b7f7-4109df926c25', 'f9c22986-62ed-4320-9307-a7e2b5ae04da', 19, 'học cải thiện điểm học phần', 'kế hoạch học tập chuẩn toàn khóa', 'học cải thiện'),
        (141, '4c2cf9a4-e070-44ad-b7f7-4109df926c25', '0b6f5a2b-1361-4b3b-ab57-96c39ad2131b', 1,  'học cải thiện điểm học phần', 'từ khóa 75 trở về sau', 'từ khóa 75 về sau'),
        (145, '199c133b-47c5-4396-b45b-5909fe80a916', 'cdf1ae66-7262-4f3f-823f-e83825baa119', 13, 'Điểm tổng hợp học phần', 'tối thiểu 02 điểm thành phần', '02 điểm thành'),
        (145, '199c133b-47c5-4396-b45b-5909fe80a916', '0fd6dcf6-8f45-4b1c-b818-2be7ba386e04', 14, 'Điểm tổng hợp học phần', '0,2*ĐCC', '0,2'),
        (145, '199c133b-47c5-4396-b45b-5909fe80a916', '9272a128-bfc7-484b-8fcb-6ccec511e440', 15, 'Điểm tổng hợp học phần', 'ĐKT >= 2,0', '2,0'),
        (145, '199c133b-47c5-4396-b45b-5909fe80a916', '0b6f5a2b-1361-4b3b-ab57-96c39ad2131b', 1,  'Điểm tổng hợp học phần', 'từ khóa 75 trở về sau', 'từ khóa 75 về sau')
    ) AS raw(stt_json, qa_id, doan_id, expected_page, expected_q_snippet, expected_a_snippet, expected_chunk_snippet);

    IF EXISTS (SELECT 1 FROM tmp_phase1_verified_links WHERE qa_id = v_blocked_stt91) THEN
        RAISE EXCEPTION 'ABORT_SAFETY_STT91: Blocked STT 91 must never appear in Phase 1 link table!';
    END IF;

    SELECT COUNT(*),
           encode(sha256(convert_to(string_agg(qa_txt, ',' ORDER BY qa_txt), 'UTF8')), 'hex')
      INTO v_qa8_count, v_qa8_sha256
      FROM (SELECT DISTINCT lower(qa_id::text) AS qa_txt FROM tmp_phase1_verified_links) s;

    SELECT COUNT(*),
           encode(sha256(convert_to(string_agg(
               lower(qa_id::text) || ':' || lower(doan_id::text) || ':' || lower(v_tl_1710::text) || ':' || lower(v_pb_1710::text) || ':p' || expected_page::text,
               '|' ORDER BY lower(qa_id::text), lower(doan_id::text)
           ), 'UTF8')), 'hex')
      INTO v_pairs21_count, v_pairs21_sha256
      FROM tmp_phase1_verified_links;

    IF v_qa8_count <> 8 OR v_pairs21_count <> 21 THEN
        RAISE EXCEPTION 'ABORT_PAYLOAD_CARDINALITY: Expected 8 distinct Q&As and 21 link pairs, got % and %',
            v_qa8_count, v_pairs21_count;
    END IF;

    IF v_qa8_sha256 IS DISTINCT FROM trim(v_rel.qa8_sha256)
       OR v_pairs21_sha256 IS DISTINCT FROM trim(coalesce(v_rel.pairs21_sha256, '')) THEN
        RAISE EXCEPTION 'ABORT_PAYLOAD_HASH_MISMATCH: Live SQL payload hashes (qa8=%, pairs21=%) do not match Approver-pinned hashes (qa8=%, pairs21=%)!',
            v_qa8_sha256, v_pairs21_sha256, trim(v_rel.qa8_sha256), trim(coalesce(v_rel.pairs21_sha256, ''));
    END IF;

    -- 4. Kiểm tra Schema, Ràng buộc Khóa ngoại & Preconditions Dữ liệu
    SELECT COUNT(*) INTO v_col_count
    FROM information_schema.columns
    WHERE table_schema = 'public'
      AND table_name = 'hoi_dap_nguon'
      AND (
          (column_name = 'ma_lien_ket'     AND data_type = 'uuid'              AND is_nullable = 'NO')
       OR (column_name = 'qa_id'           AND data_type = 'uuid'              AND is_nullable = 'NO')
       OR (column_name = 'tai_lieu_id'     AND data_type = 'uuid'              AND is_nullable = 'YES')
       OR (column_name = 'phien_ban_id'    AND data_type = 'uuid'              AND is_nullable = 'YES')
       OR (column_name = 'doan_id'         AND data_type = 'uuid'              AND is_nullable = 'YES')
       OR (column_name = 'so_hieu_van_ban' AND data_type = 'character varying' AND is_nullable = 'YES')
       OR (column_name = 'ten_van_ban'     AND data_type = 'character varying' AND is_nullable = 'YES')
      );
    IF v_col_count <> 7 THEN
        RAISE EXCEPTION 'ABORT_SCHEMA_MISMATCH: Expected 7 verified columns on public.hoi_dap_nguon, matched %', v_col_count;
    END IF;

    SELECT EXISTS (
        SELECT 1 FROM pg_constraint c JOIN pg_class t ON c.conrelid = t.oid
        WHERE t.relname = 'hoi_dap_nguon' AND c.contype = 'p'
          AND pg_get_constraintdef(c.oid) = 'PRIMARY KEY (ma_lien_ket)'
    ) INTO v_pk_ok;
    IF NOT v_pk_ok THEN
        RAISE EXCEPTION 'ABORT_SCHEMA_PK: Missing PRIMARY KEY (ma_lien_ket) on public.hoi_dap_nguon';
    END IF;

    SELECT COUNT(*) INTO v_fk_count
    FROM pg_constraint c JOIN pg_class t ON c.conrelid = t.oid
    WHERE t.relname = 'hoi_dap_nguon' AND c.contype = 'f';
    IF v_fk_count <> 4 THEN
        RAISE EXCEPTION 'ABORT_SCHEMA_FK: Expected 4 FOREIGN KEY constraints on public.hoi_dap_nguon, found %', v_fk_count;
    END IF;

    SELECT COUNT(*) INTO v_tg_count
    FROM pg_trigger tg
    JOIN pg_class t ON tg.tgrelid = t.oid
    JOIN pg_namespace n ON n.oid = t.relnamespace
    WHERE n.nspname = 'public'
      AND t.relname IN ('hoi_dap_nguon', 'kho_hoi_dap')
      AND NOT tg.tgisinternal
      AND NOT (t.relname = 'hoi_dap_nguon' AND tg.tgname IN ('trg_guard_hoi_dap_nguon_row', 'trg_guard_hoi_dap_nguon_truncate'));
    IF v_tg_count <> 0 THEN
        RAISE EXCEPTION 'ABORT_UNEXPECTED_TRIGGER: Found % unapproved user trigger(s) on hoi_dap_nguon/kho_hoi_dap', v_tg_count;
    END IF;

    SELECT COUNT(*),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CON_HIEU_LUC'),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CHO_RA_SOAT'),
           MAX(thoi_gian_cap_nhat)
      INTO v_qa_total_before, v_qa_active_before, v_qa_hold_before, v_qa_max_upd_before
      FROM public.kho_hoi_dap;

    v_qa150_sha256_before := audit_ops.compute_kho_hoi_dap_sha256();

    ASSERT v_qa_total_before = 150
       AND v_qa_active_before = 115
       AND v_qa_hold_before = 35,
        format('ASSERT_PRE_QA_115_35_BASELINE_FAILED: total=%s active=%s hold=%s',
               v_qa_total_before, v_qa_active_before, v_qa_hold_before);

    IF v_qa_total_before <> 150 OR v_qa_active_before <> 115 OR v_qa_hold_before <> 35 THEN
        RAISE EXCEPTION 'ABORT_QA_BASELINE: Expected 150 (115/35) in kho_hoi_dap, found % (% / %)',
            v_qa_total_before, v_qa_active_before, v_qa_hold_before;
    END IF;

    SELECT t.so_hieu, t.tieu_de, COUNT(d.ma_doan)
      INTO v_so_hieu_1710, v_ten_vb_1710, v_chunks_1710
      FROM public.tai_lieu t
      JOIN public.phien_ban_tai_lieu pb ON pb.tai_lieu_id = t.ma_tai_lieu
      JOIN public.doan_tai_lieu d ON d.phien_ban_id = pb.ma_phien_ban
     WHERE t.ma_tai_lieu = v_tl_1710
       AND pb.ma_phien_ban = v_pb_1710
       AND t.da_xoa = FALSE
       AND pb.trang_thai_hieu_luc = 'DA_XAC_MINH_HIEU_LUC'
     GROUP BY t.so_hieu, t.tieu_de;

    IF v_so_hieu_1710 IS DISTINCT FROM '1710/QĐ-ĐHCNGTVT' OR v_chunks_1710 <> 30 THEN
        RAISE EXCEPTION 'ABORT_DOC_1710: Invalid 1710/QD metadata or chunk count (so_hieu=%, chunks=%)',
            v_so_hieu_1710, v_chunks_1710;
    END IF;

    SELECT trang_thai_hieu_luc INTO v_stt91_status FROM public.kho_hoi_dap WHERE ma_qa = v_blocked_stt91;
    SELECT COUNT(*) INTO v_stt91_links FROM public.hoi_dap_nguon WHERE qa_id = v_blocked_stt91;
    IF v_stt91_status IS DISTINCT FROM 'CHO_RA_SOAT' OR v_stt91_links <> 0 THEN
        RAISE EXCEPTION 'ABORT_BLOCKED_STT91: STT 91 must remain CHO_RA_SOAT with 0 links (status=%, links=%)',
            v_stt91_status, v_stt91_links;
    END IF;

    SELECT COUNT(*) INTO v_verified_pairs
    FROM tmp_phase1_verified_links t
    JOIN public.kho_hoi_dap k ON k.ma_qa = t.qa_id
    JOIN public.doan_tai_lieu d ON d.ma_doan = t.doan_id
    JOIN public.phien_ban_tai_lieu pb ON pb.ma_phien_ban = d.phien_ban_id
    WHERE k.trang_thai_hieu_luc = 'CHO_RA_SOAT'
      AND regexp_replace(k.cau_hoi, '\s+', ' ', 'g') LIKE '%' || t.expected_q_snippet || '%'
      AND regexp_replace(k.cau_tra_loi, '\s+', ' ', 'g') LIKE '%' || t.expected_a_snippet || '%'
      AND pb.tai_lieu_id = v_tl_1710
      AND d.phien_ban_id = v_pb_1710
      AND d.so_trang = t.expected_page
      AND regexp_replace(d.noi_dung, '\s+', ' ', 'g') LIKE '%' || t.expected_chunk_snippet || '%';

    IF v_verified_pairs <> 21 THEN
        RAISE EXCEPTION 'ABORT_PAIR_VERIFICATION: Expected 21 verified pairs, matched only %', v_verified_pairs;
    END IF;

    SELECT COUNT(*) INTO v_msg_before   FROM public.tin_nhan;
    SELECT COUNT(*) INTO v_sess_before  FROM public.phien_hoi_thoai;
    SELECT COUNT(*) INTO v_cite_before  FROM public.trich_dan_tin_nhan;
    SELECT COUNT(*) INTO v_links_before FROM public.hoi_dap_nguon;

    SELECT COUNT(*) INTO v_pre_target_links
    FROM public.hoi_dap_nguon h
    WHERE h.qa_id IN (SELECT DISTINCT qa_id FROM tmp_phase1_verified_links);

    -- 5. Ghi nhận tiêu thụ phê duyệt (CHỈ LƯU SHA-256, 0 LƯU BÍ MẬT HAY CHỮ KÝ THÔ!)
    INSERT INTO audit_ops.consumed_approvals (
        approval_id, key_id, operation_code, plan_code, target_run_id,
        script_version, script_sha256, manifest_sha256, signature_sha256,
        issued_at_epoch, expires_at_epoch, consumed_by
    ) VALUES (
        v_approval_id, v_rel.key_id, v_op_code, v_plan_code, v_run_id,
        v_script_version, trim(v_rel.expected_script_sha256), trim(v_rel.manifest_sha256), trim(v_rel.signature_sha256),
        v_rel.issued_at_epoch, v_rel.expires_at_epoch, current_user
    );

    INSERT INTO audit_ops.audit_runs (
        run_id, plan_code, execution_mode, target_database, system_identifier,
        server_port, approval_id, approver_key_id, manifest_sha256, signature_sha256,
        pre_total_links, pre_target_qa_links, inserted_count, post_total_links
    )
    SELECT
        v_run_id, v_plan_code, v_exec_mode, current_database(), v_sys_id,
        inet_server_port(), v_approval_id, v_rel.key_id, trim(v_rel.manifest_sha256), trim(v_rel.signature_sha256),
        v_links_before, v_pre_target_links,
        COUNT(*) FILTER (WHERE NOT EXISTS (
            SELECT 1 FROM public.hoi_dap_nguon h
            WHERE h.qa_id = t.qa_id AND h.doan_id = t.doan_id
              AND h.tai_lieu_id = v_tl_1710 AND h.phien_ban_id = v_pb_1710
        )),
        v_links_before + COUNT(*) FILTER (WHERE NOT EXISTS (
            SELECT 1 FROM public.hoi_dap_nguon h
            WHERE h.qa_id = t.qa_id AND h.doan_id = t.doan_id
              AND h.tai_lieu_id = v_tl_1710 AND h.phien_ban_id = v_pb_1710
        ))
    FROM tmp_phase1_verified_links t;

    INSERT INTO audit_ops.audit_before_image_qa (
        run_id, ma_qa, cau_hoi, cau_tra_loi, trang_thai_xac_minh,
        trang_thai_hieu_luc, pham_vi_truy_cap, la_thu_nghiem, thoi_gian_cap_nhat
    )
    SELECT v_run_id, k.ma_qa, k.cau_hoi, k.cau_tra_loi, k.trang_thai_xac_minh,
           k.trang_thai_hieu_luc, k.pham_vi_truy_cap, k.la_thu_nghiem, k.thoi_gian_cap_nhat
    FROM public.kho_hoi_dap k
    WHERE k.ma_qa IN (SELECT DISTINCT qa_id FROM tmp_phase1_verified_links);

    INSERT INTO audit_ops.audit_before_image_links (
        run_id, ma_lien_ket, qa_id, tai_lieu_id, phien_ban_id, doan_id, so_hieu_van_ban, ten_van_ban
    )
    SELECT v_run_id, h.ma_lien_ket, h.qa_id, h.tai_lieu_id, h.phien_ban_id,
           h.doan_id, h.so_hieu_van_ban, h.ten_van_ban
    FROM public.hoi_dap_nguon h
    WHERE h.qa_id IN (SELECT DISTINCT qa_id FROM tmp_phase1_verified_links);

    -- 6. Gắn 21 liên kết nguồn (Idempotent INSERT ... WHERE NOT EXISTS)
    WITH inserted_rows AS (
        INSERT INTO public.hoi_dap_nguon (
            ma_lien_ket, qa_id, tai_lieu_id, phien_ban_id, doan_id, so_hieu_van_ban, ten_van_ban
        )
        SELECT
            t.ma_lien_ket, t.qa_id, v_tl_1710, v_pb_1710, t.doan_id, v_so_hieu_1710, v_ten_vb_1710
        FROM tmp_phase1_verified_links t
        WHERE NOT EXISTS (
            SELECT 1 FROM public.hoi_dap_nguon h
            WHERE h.qa_id = t.qa_id
              AND h.doan_id = t.doan_id
              AND h.tai_lieu_id = v_tl_1710
              AND h.phien_ban_id = v_pb_1710
        )
        RETURNING ma_lien_ket, qa_id, tai_lieu_id, phien_ban_id, doan_id, so_hieu_van_ban, ten_van_ban
    )
    INSERT INTO audit_ops.audit_created_links (
        run_id, ma_lien_ket, qa_id, tai_lieu_id, phien_ban_id, doan_id, so_hieu_van_ban, ten_van_ban
    )
    SELECT
        v_run_id, i.ma_lien_ket, i.qa_id, i.tai_lieu_id, i.phien_ban_id, i.doan_id, i.so_hieu_van_ban, i.ten_van_ban
    FROM inserted_rows i;

    GET DIAGNOSTICS v_inserted = ROW_COUNT;

    -- 7. Hậu kiểm toàn vẹn (Post-Assertions: BẮT BUỘC ASSERT 150 = 115 CON_HIEU_LUC / 35 CHO_RA_SOAT & SHA-256 150 DÒNG KHÔNG ĐỔI)
    SELECT COUNT(*),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CON_HIEU_LUC'),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CHO_RA_SOAT'),
           MAX(thoi_gian_cap_nhat)
      INTO v_qa_total_after, v_qa_active_after, v_qa_hold_after, v_qa_max_upd_after
      FROM public.kho_hoi_dap;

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

    IF v_qa_total_after <> 150 OR v_qa_active_after <> 115 OR v_qa_hold_after <> 35
       OR v_qa_max_upd_after IS DISTINCT FROM v_qa_max_upd_before
       OR v_qa150_sha256_after IS DISTINCT FROM v_qa150_sha256_before THEN
        RAISE EXCEPTION 'ABORT_POST_QA_MUTATED: kho_hoi_dap invariant 150 (115/35) or 150-row SHA-256 digest changed!';
    END IF;

    IF EXISTS (SELECT 1 FROM public.hoi_dap_nguon WHERE qa_id = v_blocked_stt91) THEN
        RAISE EXCEPTION 'ABORT_POST_STT91: Blocked STT 91 unexpectedly gained a source link!';
    END IF;

    SELECT COUNT(*) INTO v_target_1710_links
    FROM public.hoi_dap_nguon h
    JOIN tmp_phase1_verified_links t ON t.qa_id = h.qa_id AND t.doan_id = h.doan_id
    WHERE h.tai_lieu_id = v_tl_1710 AND h.phien_ban_id = v_pb_1710;

    SELECT COUNT(*) INTO v_null_col_rows
    FROM audit_ops.audit_created_links c
    JOIN public.hoi_dap_nguon h ON h.ma_lien_ket = c.ma_lien_ket
    WHERE c.run_id = v_run_id
      AND (
          h.tai_lieu_id IS NULL OR h.phien_ban_id IS NULL OR h.doan_id IS NULL
       OR h.so_hieu_van_ban IS NULL OR h.ten_van_ban IS NULL
      );

    SELECT COUNT(*) INTO v_links_after FROM public.hoi_dap_nguon;
    SELECT COUNT(*) INTO v_msg_after   FROM public.tin_nhan;
    SELECT COUNT(*) INTO v_sess_after  FROM public.phien_hoi_thoai;
    SELECT COUNT(*) INTO v_cite_after  FROM public.trich_dan_tin_nhan;

    IF v_target_1710_links <> 21
       OR v_null_col_rows <> 0
       OR v_links_after <> (v_links_before + v_inserted) THEN
        RAISE EXCEPTION 'ABORT_POST_LINKS: target_1710_links=%, null_cols=%, before=%, inserted=%, after=%',
            v_target_1710_links, v_null_col_rows, v_links_before, v_inserted, v_links_after;
    END IF;

    IF v_msg_after <> v_msg_before OR v_sess_after <> v_sess_before OR v_cite_after <> v_cite_before THEN
        RAISE EXCEPTION 'ABORT_POST_CHAT_TABLES_TOUCHED: msg=%->%, sess=%->%, cite=%->%',
            v_msg_before, v_msg_after, v_sess_before, v_sess_after, v_cite_before, v_cite_after;
    END IF;

    INSERT INTO audit_ops.audit_events (
        run_id, approval_id, event_type, actor_user, affected_rows, total_links_after, note
    ) VALUES (
        v_run_id,
        v_approval_id,
        CASE WHEN v_inserted > 0 THEN 'APPLY' ELSE 'APPLY_NOOP' END,
        current_user,
        v_inserted,
        v_links_after,
        format('Signed-manifest & approved_releases verified Staging Phase 1 apply approval_id=%s key_id=%s script_sha256=%s (pre_target=%s, inserted=%s)',
               v_approval_id, v_rel.key_id, trim(v_rel.expected_script_sha256), v_pre_target_links, v_inserted)
    );

    RAISE NOTICE 'STAGING_APPLY_OK run_id=% approval_id=%: inserted=% new row(s), total_hoi_dap_nguon=%, CON_HIEU_LUC=115, CHO_RA_SOAT=35, qa150_sha256=%, STT91_links=0.',
        v_run_id, v_approval_id, v_inserted, v_links_after, v_qa150_sha256_after;
END $phase1_staging_apply$;

COMMIT;
