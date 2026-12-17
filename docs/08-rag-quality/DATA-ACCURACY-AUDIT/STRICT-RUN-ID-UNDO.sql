-- =============================================================================
-- TỆP: STRICT-RUN-ID-UNDO.sql (PHIÊN BẢN V2 - RELEASE ARTIFACT INTEGRITY GATE)
-- DỰ ÁN: UTT AI Assistant
-- MÔI TRƯỜNG ĐÍCH DUY NHẤT: `utt_ai_assistant_staging` trên cổng 5435
--                           (system_identifier = 7714358299993459420).
-- TRẠNG THÁI HIỆN TẠI: CHƯA ĐƯỢC PHÉP CHẠY.
--
-- BẢO ĐẢM HOÀN TÁC CHẶT CHẼ THEO RUN_ID & TOÀN VẸN ARTIFACT ĐÃ KÝ (ZERO CUSTOM CRYPTO):
--   1. TUYỆT ĐỐI KHÔNG tự động chọn `run_id` gần nhất hay active run:
--      Bắt buộc truyền `utt.undo_run_id` tường minh, không rỗng; nếu thiếu, sai định dạng,
--      không tồn tại, khác `plan_code`, khác `target_database`/`system_identifier`,
--      hoặc tập UUID Q&A không khớp đúng 8 UUID của Pha 1 -> ABORT NGAY TRƯỚC MỌI DML!
--   2. KIỂM ĐỊNH TRƯỚC TẬP `ma_lien_ket` DỰ KIẾN XÓA:
--      Dựng trước `tmp_expected_delete_links` từ `audit_created_links(run_id)` loại trừ
--      `audit_before_image_links(run_id)`, đối chiếu 1-1 với `public.hoi_dap_nguon` hiện tại
--      và tính `DEL_LINKS_SHA256` TRƯỚC mọi DML.
--   3. XÁC MINH TOÀN VẸN ARTIFACT ĐÃ KÝ & SỔ ĐĂNG KÝ PHÁT HÀNH ĐỘC LẬP (`approved_releases`):
--      - Trusted Runner (`chay_artifact_sql_da_ky.py`) xác minh chữ ký chuẩn PEM RSA-2048
--        (`RSASSA-PKCS1-v1_5` + `SHA-256`) trên `.manifest.json` VÀ đối chiếu trực tiếp
--        `sha256(sql_bytes) == manifest.sql_file_sha256` trước khi truyền qua `stdin` tới `psql`.
--      - Kịch bản SQL đối chiếu `utt.approval_id` và `utt.runner_verified_script_sha256` với
--        bảng chỉ-đọc `audit_ops.approved_releases` (thuộc `utt_audit_owner`, `utt_migrator` 0 quyền ghi!)
--        cùng `TARGET_RUN_ID`, `QA8_SHA256`, `DEL_COUNT`, `DEL_LINKS_SHA256`.
--   4. BẢO TOÀN 100% DỮ LIỆU CÓ TRƯỚC & LỊCH SỬ APPEND-ONLY (`UNDO` / `UNDO_NOOP`).
-- =============================================================================

BEGIN;

SET LOCAL lock_timeout = '3s';
SET LOCAL statement_timeout = '15s';

-- =============================================================================
-- BƯỚC 0: STRICT ENVIRONMENT, MANDATORY RUN_ID & LEAST-PRIVILEGE GUARD
--         (CHẠY TRƯỚC MỌI THAO TÁC; ABORT NGAY NẾU THIẾU RUN_ID HOẶC SAI QUYỀN)
-- =============================================================================
DO $strict_undo_guard$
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
    v_requested_undo_id TEXT := trim(coalesce(current_setting('utt.undo_run_id', true), ''));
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

    -- 2. Kiểm tra cổng TCP vật lý = 5435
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

    -- 5. BẮT BUỘC TRUYỀN RUN_ID KHÔNG RỖNG VÀ ĐÚNG ĐỊNH DẠNG UUID NGAY TẠI BƯỚC 0
    IF v_requested_undo_id = '' THEN
        RAISE EXCEPTION 'ABORT_STRICT_UNDO [MISSING_MANDATORY_RUN_ID]: utt.undo_run_id must be explicitly provided and non-empty; auto-selection of run_id is strictly forbidden on Staging!';
    END IF;

    IF v_requested_undo_id !~* '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$' THEN
        RAISE EXCEPTION 'ABORT_STRICT_UNDO [INVALID_RUN_ID_FORMAT]: utt.undo_run_id "%" is not a valid canonical UUID!',
            v_requested_undo_id;
    END IF;

    -- 6. Kiểm tra Least Privilege & Separation of Duties
    SELECT bool_or(rolsuper), bool_or(rolcreaterole), bool_or(rolcreatedb),
           bool_or(rolreplication), bool_or(rolbypassrls)
      INTO v_is_super, v_can_createrole, v_can_createdb, v_can_repl, v_can_bypassrls
      FROM pg_roles
     WHERE rolname IN (v_cur_user, v_sess_user);

    IF coalesce(v_is_super, true) THEN
        RAISE EXCEPTION 'ABORT_PRIVILEGE_VIOLATION [EXECUTOR_IS_SUPERUSER]: Role "%" / session "%" has SUPERUSER privilege; least-privilege role utt_migrator is required!',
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

    IF (EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'utt_approver') AND pg_has_role(v_cur_user, 'utt_approver', 'MEMBER'))
       OR (EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'utt_audit_owner') AND pg_has_role(v_cur_user, 'utt_audit_owner', 'MEMBER')) THEN
        RAISE EXCEPTION 'ABORT_SOD_VIOLATION [EXECUTOR_HOLDS_PRIVILEGED_MEMBERSHIP]: Executor "%" cannot belong to utt_approver or utt_audit_owner!',
            v_cur_user;
    END IF;

    IF to_regclass('audit_ops.approval_public_keys') IS NULL
       OR to_regclass('audit_ops.approved_releases') IS NULL
       OR to_regclass('audit_ops.consumed_approvals') IS NULL
       OR to_regclass('audit_ops.audit_runs') IS NULL
       OR to_regclass('audit_ops.audit_events') IS NULL
       OR to_regclass('audit_ops.audit_before_image_qa') IS NULL
       OR to_regclass('audit_ops.audit_before_image_links') IS NULL
       OR to_regclass('audit_ops.audit_created_links') IS NULL THEN
        RAISE EXCEPTION 'ABORT_MISSING_AUDIT_LEDGER: Complete audit_ops ledger & approved_releases are absent; refusing blind DELETE!';
    END IF;

    IF has_table_privilege(v_cur_user, 'audit_ops.approval_public_keys', 'INSERT')
       OR has_table_privilege(v_cur_user, 'audit_ops.approval_public_keys', 'UPDATE')
       OR has_table_privilege(v_cur_user, 'audit_ops.approval_public_keys', 'DELETE')
       OR has_table_privilege(v_cur_user, 'audit_ops.approval_public_keys', 'TRUNCATE')
       OR has_table_privilege(v_cur_user, 'audit_ops.approved_releases', 'INSERT')
       OR has_table_privilege(v_cur_user, 'audit_ops.approved_releases', 'UPDATE')
       OR has_table_privilege(v_cur_user, 'audit_ops.approved_releases', 'DELETE')
       OR has_table_privilege(v_cur_user, 'audit_ops.approved_releases', 'TRUNCATE')
       OR has_table_privilege(v_cur_user, 'audit_ops.audit_runs', 'UPDATE')
       OR has_table_privilege(v_cur_user, 'audit_ops.audit_runs', 'DELETE')
       OR has_table_privilege(v_cur_user, 'audit_ops.audit_runs', 'TRUNCATE') THEN
        RAISE EXCEPTION 'ABORT_SOD_VIOLATION [EXECUTOR_CAN_MUTATE_AUDIT_OR_RELEASES]: Executor "%" has forbidden mutation rights on audit_ops!',
            v_cur_user;
    END IF;

    IF has_table_privilege(v_cur_user, 'public.kho_hoi_dap', 'INSERT')
       OR has_table_privilege(v_cur_user, 'public.kho_hoi_dap', 'UPDATE')
       OR has_table_privilege(v_cur_user, 'public.kho_hoi_dap', 'DELETE')
       OR has_table_privilege(v_cur_user, 'public.kho_hoi_dap', 'TRUNCATE')
       OR has_table_privilege(v_cur_user, 'public.hoi_dap_nguon', 'UPDATE')
       OR has_table_privilege(v_cur_user, 'public.hoi_dap_nguon', 'TRUNCATE') THEN
        RAISE EXCEPTION 'ABORT_PRIVILEGE_VIOLATION [EXCESSIVE_PUBLIC_WRITE_PRIVS]: Phase 1 executor "%" must hold 0 write privs on kho_hoi_dap and 0 UPDATE/TRUNCATE on hoi_dap_nguon!',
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
        RAISE EXCEPTION 'ABORT_MISSING_UNDO_APPROVAL_ID: Dedicated UUID utt.approval_id from Trusted Runner is required!';
    END IF;

    IF v_runner_sha256 !~ '^[0-9a-f]{64}$' THEN
        RAISE EXCEPTION 'ABORT_MISSING_RUNNER_SCRIPT_HASH: Valid 64-hex utt.runner_verified_script_sha256 from Trusted Runner is required!';
    END IF;
END $strict_undo_guard$;

-- =============================================================================
-- BƯỚC 1: KIỂM ĐỊNH RUN_ID, ĐỐI SOÁT DANH SÁCH ma_lien_ket TRƯỚC KHI XÓA,
--         ĐỐI CHIẾU SỔ ĐĂNG KÝ PHÁT HÀNH ĐỘC LẬP (approved_releases) & HOÀN TÁC
-- =============================================================================
DO $strict_run_id_undo$
DECLARE
    v_op_code               CONSTANT VARCHAR(32) := 'PHASE1_UNDO';
    v_plan_code             CONSTANT VARCHAR(64) := 'PHASE1_1710_LINKS';
    v_script_version        CONSTANT VARCHAR(64) := 'STRICT-RUN-ID-UNDO-V2';

    v_tl_1710               CONSTANT UUID := '437e269e-8acc-4cca-8973-aa1cdb9bf4d9';
    v_pb_1710               CONSTANT UUID := '0bfb5194-97e0-4e31-84d3-1deef5e75253';
    v_blocked_stt91         CONSTANT UUID := '07185dd2-2d22-4869-91a7-ac3b06b21355';

    v_target_run_id         UUID := lower(trim(current_setting('utt.undo_run_id')))::uuid;
    v_approval_id           UUID := lower(trim(current_setting('utt.approval_id')))::uuid;
    v_runner_sha256         TEXT := lower(trim(current_setting('utt.runner_verified_script_sha256')));
    v_now_epoch             BIGINT := extract(epoch FROM clock_timestamp())::bigint;

    v_rel                   audit_ops.approved_releases%ROWTYPE;
    v_key_enabled           BOOLEAN;

    v_sys_id                BIGINT;
    v_run_plan_code         VARCHAR(64);
    v_run_target_db         TEXT;
    v_run_sys_id            BIGINT;
    v_run_port              INT;
    v_run_inserted_count    INT;
    v_pre_total_recorded    INT;
    v_pre_target_recorded   INT;
    v_already_undone        BOOLEAN;

    v_expected_qa8_sha256   TEXT;
    v_run_qa8_count         INT;
    v_run_qa8_sha256        TEXT;
    v_foreign_created_cnt   INT;

    v_expected_del_count    INT;
    v_live_matching_del_cnt INT;
    v_remaining_run_rows    INT;
    v_del_links_sha256      TEXT;

    v_audit_runs_before     INT;
    v_audit_events_before   INT;
    v_qa_total_before       INT;
    v_qa_active_before      INT;
    v_qa_hold_before        INT;
    v_qa_max_upd_before     TIMESTAMPTZ;
    v_qa150_sha256_before   TEXT;
    v_msg_before            BIGINT;
    v_sess_before           BIGINT;
    v_cite_before           BIGINT;
    v_links_before_undo     INT;

    v_deleted               INT := 0;
    v_preserved_pre_links   INT;

    v_audit_runs_after      INT;
    v_audit_events_after    INT;
    v_qa_total_after        INT;
    v_qa_active_after       INT;
    v_qa_hold_after         INT;
    v_qa_max_upd_after      TIMESTAMPTZ;
    v_qa150_sha256_after    TEXT;
    v_msg_after             BIGINT;
    v_sess_after            BIGINT;
    v_cite_after            BIGINT;
    v_links_after_undo      INT;
BEGIN
    PERFORM pg_advisory_xact_lock(17102024, 1);
    LOCK TABLE public.hoi_dap_nguon IN SHARE ROW EXCLUSIVE MODE;

    SELECT system_identifier INTO v_sys_id FROM pg_control_system();

    -- 1. Kiểm tra run_id tồn tại và thuộc đúng batch (plan_code), đúng database, đúng cụm & cổng
    SELECT r.plan_code, r.target_database, r.system_identifier, r.server_port,
           r.inserted_count, r.pre_total_links, r.pre_target_qa_links,
           EXISTS (SELECT 1 FROM audit_ops.audit_events e WHERE e.run_id = r.run_id AND e.event_type = 'UNDO')
      INTO v_run_plan_code, v_run_target_db, v_run_sys_id, v_run_port,
           v_run_inserted_count, v_pre_total_recorded, v_pre_target_recorded, v_already_undone
      FROM audit_ops.audit_runs r
     WHERE r.run_id = v_target_run_id;

    IF v_run_plan_code IS NULL THEN
        RAISE EXCEPTION 'ABORT_STRICT_UNDO [RUN_ID_NOT_FOUND]: run_id % does not exist in audit_ops.audit_runs!',
            v_target_run_id;
    END IF;

    IF v_run_plan_code IS DISTINCT FROM v_plan_code THEN
        RAISE EXCEPTION 'ABORT_STRICT_UNDO [WRONG_PLAN_BATCH]: run_id % belongs to plan "%", expected "%"',
            v_target_run_id, v_run_plan_code, v_plan_code;
    END IF;

    IF v_run_target_db IS DISTINCT FROM current_database()
       OR v_run_sys_id IS DISTINCT FROM v_sys_id
       OR v_run_port IS DISTINCT FROM inet_server_port() THEN
        RAISE EXCEPTION 'ABORT_STRICT_UNDO [WRONG_ENVIRONMENT_BINDING]: run_id % was recorded on (% / sys=% / port=%), current is (% / sys=% / port=%)',
            v_target_run_id, v_run_target_db, v_run_sys_id, v_run_port,
            current_database(), v_sys_id, inet_server_port();
    END IF;

    -- 2. Kiểm tra run_id thuộc đúng danh sách 8 UUID chuẩn của Pha 1 (không lẫn bất kỳ UUID lạ hay STT 91)
    CREATE TEMP TABLE tmp_expected_phase1_qa8 (
        qa_id UUID PRIMARY KEY
    ) ON COMMIT DROP;

    INSERT INTO tmp_expected_phase1_qa8 (qa_id) VALUES
        ('dea7c68a-59cc-402c-b180-36f26edb0257'::uuid),
        ('3ad10334-d677-4a95-a584-c47db43eaf95'::uuid),
        ('a8684a92-f6a6-4738-84dd-a1f173023e1b'::uuid),
        ('1bb98959-1553-49a2-a0fb-ce4c36a4d4fe'::uuid),
        ('ead23672-c7e4-4078-9924-6c39a6cf382a'::uuid),
        ('5db03556-61e1-4eeb-b17d-a4ba2b620733'::uuid),
        ('4c2cf9a4-e070-44ad-b7f7-4109df926c25'::uuid),
        ('199c133b-47c5-4396-b45b-5909fe80a916'::uuid);

    SELECT encode(sha256(convert_to(string_agg(lower(qa_id::text), ',' ORDER BY lower(qa_id::text)), 'UTF8')), 'hex')
      INTO v_expected_qa8_sha256
      FROM tmp_expected_phase1_qa8;

    SELECT COUNT(*),
           coalesce(encode(sha256(convert_to(string_agg(lower(ma_qa::text), ',' ORDER BY lower(ma_qa::text)), 'UTF8')), 'hex'), '')
      INTO v_run_qa8_count, v_run_qa8_sha256
      FROM audit_ops.audit_before_image_qa
     WHERE run_id = v_target_run_id;

    IF v_run_qa8_count <> 8 OR v_run_qa8_sha256 IS DISTINCT FROM v_expected_qa8_sha256 THEN
        RAISE EXCEPTION 'ABORT_STRICT_UNDO [RUN_UUID_SET_MISMATCH]: run_id % recorded QA set (count=%, sha256=%) does not match exact 8 Phase 1 UUIDs!',
            v_target_run_id, v_run_qa8_count, v_run_qa8_sha256;
    END IF;

    SELECT COUNT(*) INTO v_foreign_created_cnt
    FROM audit_ops.audit_created_links c
    WHERE c.run_id = v_target_run_id
      AND (
          c.qa_id = v_blocked_stt91
       OR NOT EXISTS (SELECT 1 FROM tmp_expected_phase1_qa8 q WHERE q.qa_id = c.qa_id)
       OR c.tai_lieu_id IS DISTINCT FROM v_tl_1710
       OR c.phien_ban_id IS DISTINCT FROM v_pb_1710
      );

    IF v_foreign_created_cnt <> 0 THEN
        RAISE EXCEPTION 'ABORT_STRICT_UNDO [FOREIGN_OR_BLOCKED_UUID_IN_RUN]: run_id % contains % created link(s) outside the approved 8-QA / 1710 scope!',
            v_target_run_id, v_foreign_created_cnt;
    END IF;

    -- 3. KIỂM TRA TRƯỚC DANH SÁCH ma_lien_ket DỰ KIẾN XÓA TRƯỚC MỌI DML
    CREATE TEMP TABLE tmp_expected_delete_links (
        ma_lien_ket     UUID PRIMARY KEY,
        qa_id           UUID NOT NULL,
        tai_lieu_id     UUID NOT NULL,
        phien_ban_id    UUID NOT NULL,
        doan_id         UUID NOT NULL
    ) ON COMMIT DROP;

    IF v_already_undone OR v_run_inserted_count = 0 THEN
        SELECT COUNT(*) INTO v_remaining_run_rows
        FROM public.hoi_dap_nguon h
        JOIN audit_ops.audit_created_links c ON c.ma_lien_ket = h.ma_lien_ket
        WHERE c.run_id = v_target_run_id;

        IF v_remaining_run_rows <> 0 THEN
            RAISE EXCEPTION 'ABORT_STRICT_UNDO [CORRUPT_UNDO_STATE]: run_id % was marked undone/noop, yet % created row(s) still exist!',
                v_target_run_id, v_remaining_run_rows;
        END IF;

        v_expected_del_count := 0;
        v_del_links_sha256   := encode(sha256(convert_to('EMPTY_UNDO_NOOP', 'UTF8')), 'hex');
    ELSE
        INSERT INTO tmp_expected_delete_links (ma_lien_ket, qa_id, tai_lieu_id, phien_ban_id, doan_id)
        SELECT c.ma_lien_ket, c.qa_id, c.tai_lieu_id, c.phien_ban_id, c.doan_id
        FROM audit_ops.audit_created_links c
        WHERE c.run_id = v_target_run_id
          AND NOT EXISTS (
              SELECT 1 FROM audit_ops.audit_before_image_links b
              WHERE b.run_id = v_target_run_id
                AND b.ma_lien_ket = c.ma_lien_ket
          );

        SELECT COUNT(*) INTO v_expected_del_count FROM tmp_expected_delete_links;

        IF v_expected_del_count <> v_run_inserted_count THEN
            RAISE EXCEPTION 'ABORT_STRICT_UNDO [PRE_DELETE_CANDIDATE_COUNT_MISMATCH]: Expected % recorded link(s) to delete for run_id %, computed %!',
                v_run_inserted_count, v_target_run_id, v_expected_del_count;
        END IF;

        SELECT COUNT(*) INTO v_live_matching_del_cnt
        FROM tmp_expected_delete_links d
        JOIN public.hoi_dap_nguon h
          ON h.ma_lien_ket = d.ma_lien_ket
         AND h.qa_id = d.qa_id
         AND h.tai_lieu_id = d.tai_lieu_id
         AND h.phien_ban_id = d.phien_ban_id
         AND h.doan_id = d.doan_id;

        IF v_live_matching_del_cnt <> v_expected_del_count THEN
            RAISE EXCEPTION 'ABORT_STRICT_UNDO [PRE_DELETE_LIVE_DRIFT]: Expected all % ma_lien_ket row(s) of run_id % intact in public.hoi_dap_nguon before delete, matched only %!',
                v_expected_del_count, v_target_run_id, v_live_matching_del_cnt;
        END IF;

        SELECT encode(sha256(convert_to(string_agg(lower(ma_lien_ket::text), ',' ORDER BY lower(ma_lien_ket::text)), 'UTF8')), 'hex')
          INTO v_del_links_sha256
          FROM tmp_expected_delete_links;
    END IF;

    -- 4. ĐỐI SOÁT BẢN PHÁT HÀNH UNDO ĐÃ DUYỆT ĐỘC LẬP TRONG audit_ops.approved_releases (TRƯỚC MỌI DML!)
    IF EXISTS (SELECT 1 FROM audit_ops.consumed_approvals WHERE approval_id = v_approval_id) THEN
        RAISE EXCEPTION 'ABORT_REPLAYED_UNDO_APPROVAL: approval_id % has already been consumed!', v_approval_id;
    END IF;

    SELECT r.*
      INTO v_rel
      FROM audit_ops.approved_releases r
     WHERE r.approval_id = v_approval_id;

    IF v_rel.approval_id IS NULL THEN
        RAISE EXCEPTION 'ABORT_UNREGISTERED_UNDO_RELEASE: approval_id % is NOT registered in audit_ops.approved_releases by Approver/DBA!',
            v_approval_id;
    END IF;

    SELECT k.enabled
      INTO v_key_enabled
      FROM audit_ops.approval_public_keys k
     WHERE k.key_id = v_rel.key_id;

    IF coalesce(v_key_enabled, FALSE) IS NOT TRUE THEN
        RAISE EXCEPTION 'ABORT_DISABLED_APPROVER_KEY: Approver public key "%" is missing or disabled!', v_rel.key_id;
    END IF;

    IF v_rel.operation_code IS DISTINCT FROM v_op_code
       OR v_rel.plan_code IS DISTINCT FROM v_plan_code
       OR v_rel.script_version IS DISTINCT FROM v_script_version THEN
        RAISE EXCEPTION 'ABORT_UNDO_RELEASE_METADATA_MISMATCH: Approved release (op=%, plan=%, ver=%) does not match UNDO script (op=%, plan=%, ver=%)!',
            v_rel.operation_code, v_rel.plan_code, v_rel.script_version,
            v_op_code, v_plan_code, v_script_version;
    END IF;

    IF v_rel.target_database IS DISTINCT FROM current_database()
       OR v_rel.system_identifier IS DISTINCT FROM v_sys_id
       OR v_rel.server_port IS DISTINCT FROM inet_server_port() THEN
        RAISE EXCEPTION 'ABORT_UNDO_RELEASE_ENV_MISMATCH: Approved release targets (% / sys=% / port=%), current is (% / sys=% / port=%)!',
            v_rel.target_database, v_rel.system_identifier, v_rel.server_port,
            current_database(), v_sys_id, inet_server_port();
    END IF;

    IF v_rel.expires_at_epoch <= v_rel.issued_at_epoch
       OR v_now_epoch > v_rel.expires_at_epoch
       OR v_rel.issued_at_epoch > (v_now_epoch + 300) THEN
        RAISE EXCEPTION 'ABORT_EXPIRED_UNDO_RELEASE: UNDO release window [%..%] invalid at epoch %!',
            v_rel.issued_at_epoch, v_rel.expires_at_epoch, v_now_epoch;
    END IF;

    IF trim(v_rel.expected_script_sha256) IS DISTINCT FROM v_runner_sha256 THEN
        RAISE EXCEPTION 'ABORT_UNDO_SCRIPT_SHA256_MISMATCH: Runner script SHA-256 (%) does not match Approver-pinned expected_script_sha256 (%)!',
            v_runner_sha256, trim(v_rel.expected_script_sha256);
    END IF;

    IF v_rel.target_run_id IS DISTINCT FROM v_target_run_id
       OR trim(v_rel.qa8_sha256) IS DISTINCT FROM v_run_qa8_sha256
       OR v_rel.expected_del_count IS DISTINCT FROM v_expected_del_count
       OR trim(coalesce(v_rel.del_links_sha256, '')) IS DISTINCT FROM v_del_links_sha256 THEN
        RAISE EXCEPTION 'ABORT_UNDO_SCOPE_MISMATCH: Approved UNDO scope (run=%, del_cnt=%, del_sha=%) does not match live target (run=%, del_cnt=%, del_sha=%)!',
            v_rel.target_run_id, v_rel.expected_del_count, trim(coalesce(v_rel.del_links_sha256, '')),
            v_target_run_id, v_expected_del_count, v_del_links_sha256;
    END IF;

    -- 5. Chụp chỉ số baseline trước DML
    SELECT COUNT(*) INTO v_audit_runs_before   FROM audit_ops.audit_runs;
    SELECT COUNT(*) INTO v_audit_events_before FROM audit_ops.audit_events;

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
        format('ASSERT_UNDO_PRE_QA_115_35_FAILED: total=%s active=%s hold=%s',
               v_qa_total_before, v_qa_active_before, v_qa_hold_before);

    IF v_qa_total_before <> 150 OR v_qa_active_before <> 115 OR v_qa_hold_before <> 35 THEN
        RAISE EXCEPTION 'ABORT_UNDO_QA_BASELINE: Expected 150 (115/35) in kho_hoi_dap before undo, found % (% / %)',
            v_qa_total_before, v_qa_active_before, v_qa_hold_before;
    END IF;

    SELECT COUNT(*) INTO v_msg_before        FROM public.tin_nhan;
    SELECT COUNT(*) INTO v_sess_before       FROM public.phien_hoi_thoai;
    SELECT COUNT(*) INTO v_cite_before       FROM public.trich_dan_tin_nhan;
    SELECT COUNT(*) INTO v_links_before_undo FROM public.hoi_dap_nguon;

    -- Ghi nhận tiêu thụ phê duyệt UNDO (CHỈ LƯU MÃ BĂM SHA-256, 0 LƯU BÍ MẬT PLAINTEXT)
    INSERT INTO audit_ops.consumed_approvals (
        approval_id, key_id, operation_code, plan_code, target_run_id,
        script_version, script_sha256, manifest_sha256, signature_sha256,
        issued_at_epoch, expires_at_epoch, consumed_by
    ) VALUES (
        v_approval_id, v_rel.key_id, v_op_code, v_plan_code, v_target_run_id,
        v_script_version, trim(v_rel.expected_script_sha256), trim(v_rel.manifest_sha256), trim(v_rel.signature_sha256),
        v_rel.issued_at_epoch, v_rel.expires_at_epoch, current_user
    );

    -- 6. Nếu là Re-Undo idempotent (hoặc Undo lần chạy APPLY_NOOP) -> 0 DELETE, ghi nối thêm UNDO_NOOP
    IF v_expected_del_count = 0 THEN
        INSERT INTO audit_ops.audit_events (
            run_id, approval_id, event_type, actor_user, affected_rows, total_links_after, note
        ) VALUES (
            v_target_run_id, v_approval_id, 'UNDO_NOOP', current_user, 0, v_links_before_undo,
            format('Signed-manifest & approved_releases verified idempotent re-undo approval_id=%s key_id=%s: 0 rows deleted, all prior audit history preserved.',
                   v_approval_id, v_rel.key_id)
        );

        v_qa150_sha256_after := audit_ops.compute_kho_hoi_dap_sha256();
        ASSERT v_qa_total_before = 150 AND v_qa_active_before = 115 AND v_qa_hold_before = 35
           AND v_qa150_sha256_after = v_qa150_sha256_before,
            'ASSERT_UNDO_NOOP_QA_115_35_UNCHANGED_FAILED';

        RAISE NOTICE 'STRICT_UNDO_NOOP run_id=% approval_id=%: 0 rows deleted, total_hoi_dap_nguon=%, CON_HIEU_LUC=115, CHO_RA_SOAT=35.',
            v_target_run_id, v_approval_id, v_links_before_undo;
        RETURN;
    END IF;

    -- 7. Chỉ xóa đúng tập ma_lien_ket đã kiểm định trước trong tmp_expected_delete_links
    DELETE FROM public.hoi_dap_nguon h
    USING tmp_expected_delete_links d
    WHERE h.ma_lien_ket = d.ma_lien_ket
      AND h.qa_id = d.qa_id
      AND h.tai_lieu_id = d.tai_lieu_id
      AND h.phien_ban_id = d.phien_ban_id
      AND h.doan_id = d.doan_id;

    GET DIAGNOSTICS v_deleted = ROW_COUNT;

    IF v_deleted <> v_expected_del_count THEN
        RAISE EXCEPTION 'ABORT_UNDO_ROWCOUNT_MISMATCH: Expected to delete % pre-verified row(s) for run_id %, deleted %',
            v_expected_del_count, v_target_run_id, v_deleted;
    END IF;

    -- 8. Xác minh 100% liên kết có trước batch (audit_before_image_links) còn nguyên vẹn tuyệt đối
    SELECT COUNT(*) INTO v_preserved_pre_links
    FROM audit_ops.audit_before_image_links b
    JOIN public.hoi_dap_nguon h
      ON h.ma_lien_ket = b.ma_lien_ket
     AND h.qa_id = b.qa_id
     AND h.tai_lieu_id IS NOT DISTINCT FROM b.tai_lieu_id
     AND h.phien_ban_id IS NOT DISTINCT FROM b.phien_ban_id
     AND h.doan_id IS NOT DISTINCT FROM b.doan_id
     AND h.so_hieu_van_ban IS NOT DISTINCT FROM b.so_hieu_van_ban
     AND h.ten_van_ban IS NOT DISTINCT FROM b.ten_van_ban
    WHERE b.run_id = v_target_run_id;

    IF v_preserved_pre_links <> v_pre_target_recorded THEN
        RAISE EXCEPTION 'ABORT_BEFORE_IMAGE_VIOLATION: Expected % pre-existing target link(s) intact for run_id %, found %',
            v_pre_target_recorded, v_target_run_id, v_preserved_pre_links;
    END IF;

    SELECT COUNT(*) INTO v_links_after_undo FROM public.hoi_dap_nguon;

    INSERT INTO audit_ops.audit_events (
        run_id, approval_id, event_type, actor_user, affected_rows, total_links_after, note
    ) VALUES (
        v_target_run_id, v_approval_id, 'UNDO', current_user, v_deleted, v_links_after_undo,
        format('Signed-manifest & approved_releases verified strict undo approval_id=%s key_id=%s del_links_sha256=%s (deleted=%s, preserved_pre_links=%s)',
               v_approval_id, v_rel.key_id, v_del_links_sha256, v_deleted, v_preserved_pre_links)
    );

    -- 9. Hậu kiểm toàn vẹn (Post-Assertions)
    SELECT COUNT(*) INTO v_audit_runs_after   FROM audit_ops.audit_runs;
    SELECT COUNT(*) INTO v_audit_events_after FROM audit_ops.audit_events;

    IF v_audit_runs_after <> v_audit_runs_before
       OR v_audit_events_after <> (v_audit_events_before + 1) THEN
        RAISE EXCEPTION 'ABORT_AUDIT_HISTORY_TAMPERED: audit_runs=%->%, audit_events=%->%',
            v_audit_runs_before, v_audit_runs_after, v_audit_events_before, v_audit_events_after;
    END IF;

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
       AND v_qa150_sha256_after = v_qa150_sha256_before,
        format('ASSERT_UNDO_POST_QA_115_35_UNCHANGED_FAILED: total=%s active=%s hold=%s sha_before=%s sha_after=%s',
               v_qa_total_after, v_qa_active_after, v_qa_hold_after, v_qa150_sha256_before, v_qa150_sha256_after);

    IF v_qa_total_after <> 150
       OR v_qa_active_after <> 115
       OR v_qa_hold_after <> 35
       OR v_qa_max_upd_after IS DISTINCT FROM v_qa_max_upd_before
       OR v_qa150_sha256_after IS DISTINCT FROM v_qa150_sha256_before THEN
        RAISE EXCEPTION 'ABORT_QA_TOUCHED_DURING_UNDO: kho_hoi_dap invariant 150 (115/35) or SHA-256 digest changed!';
    END IF;

    IF EXISTS (SELECT 1 FROM public.hoi_dap_nguon WHERE qa_id = v_blocked_stt91) THEN
        RAISE EXCEPTION 'ABORT_POST_STT91_DURING_UNDO: Blocked STT 91 has a source link!';
    END IF;

    SELECT COUNT(*) INTO v_msg_after  FROM public.tin_nhan;
    SELECT COUNT(*) INTO v_sess_after FROM public.phien_hoi_thoai;
    SELECT COUNT(*) INTO v_cite_after FROM public.trich_dan_tin_nhan;

    IF v_msg_after <> v_msg_before OR v_sess_after <> v_sess_before OR v_cite_after <> v_cite_before THEN
        RAISE EXCEPTION 'ABORT_CHAT_TOUCHED_DURING_UNDO: msg/sess/cite count changed!';
    END IF;

    RAISE NOTICE 'STRICT_RUN_ID_UNDO_OK run_id=% approval_id=%: deleted=% row(s), preserved_pre_links=%, total_hoi_dap_nguon=%, CON_HIEU_LUC=115, CHO_RA_SOAT=35, qa150_sha256=%, audit_runs_preserved=%, audit_events_total=%.',
        v_target_run_id, v_approval_id, v_deleted, v_preserved_pre_links, v_links_after_undo, v_qa150_sha256_after, v_audit_runs_after, v_audit_events_after;
END $strict_run_id_undo$;

COMMIT;
