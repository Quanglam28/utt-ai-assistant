-- =============================================================================
-- TỆP: PHASE1-TARGETED-UNDO-VERIFIED.sql
-- DỰ ÁN: UTT AI Assistant
-- MỤC ĐÍCH: Hoàn tác có mục tiêu (Targeted Undo) ĐÚNG VÀ CHỈ ĐÚNG các dòng
--           ma_lien_ket do lô PHASE1_1710_LINKS_V2 tạo ra trong public.hoi_dap_nguon,
--           bảo toàn tuyệt đối mọi liên kết đã tồn tại trước batch (Before-Image),
--           không đụng chạm kho_hoi_dap, tin_nhan, phien_hoi_thoai hay bảng khác.
-- TRẠNG THÁI: CHƯA CHẠY TRÊN STAGING THẬT (utt_ai_assistant_staging).
--             Đã kiểm thử và đo thời gian thực tế trên CSDL khôi phục cô lập.
-- =============================================================================

BEGIN;

SET LOCAL lock_timeout = '3s';
SET LOCAL statement_timeout = '15s';

DO $$
DECLARE
    v_batch_id              CONSTANT VARCHAR(64) := 'PHASE1_1710_LINKS_V2';
    v_batch_status          VARCHAR(20);
    v_pre_total_recorded    INT;
    v_pre_target_recorded   INT;
    v_expected_delete       INT;

    v_qa_total_before       INT;
    v_qa_active_before      INT;
    v_qa_hold_before        INT;
    v_qa_max_upd_before     TIMESTAMPTZ;
    v_msg_before            BIGINT;
    v_sess_before           BIGINT;
    v_cite_before           BIGINT;
    v_links_before_undo     INT;

    v_deleted               INT := 0;
    v_preserved_pre_links   INT;
    v_remaining_batch_rows  INT;

    v_qa_total_after        INT;
    v_qa_active_after       INT;
    v_qa_hold_after         INT;
    v_qa_max_upd_after      TIMESTAMPTZ;
    v_msg_after             BIGINT;
    v_sess_after            BIGINT;
    v_cite_after            BIGINT;
    v_links_after_undo      INT;
BEGIN
    -- 0. Chốt chặn tên CSDL hệ thống
    IF current_database() IN ('postgres', 'template0', 'template1') THEN
        RAISE EXCEPTION 'ABORT_UNSAFE_DB: Cannot execute undo on system database %', current_database();
    END IF;

    -- 1. Chụp trạng thái các bảng ngoài phạm vi trước khi hoàn tác để đối chiếu bất biến
    SELECT COUNT(*),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CON_HIEU_LUC'),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CHO_RA_SOAT'),
           MAX(thoi_gian_cap_nhat)
      INTO v_qa_total_before, v_qa_active_before, v_qa_hold_before, v_qa_max_upd_before
      FROM public.kho_hoi_dap;

    SELECT COUNT(*) INTO v_msg_before        FROM public.tin_nhan;
    SELECT COUNT(*) INTO v_sess_before       FROM public.phien_hoi_thoai;
    SELECT COUNT(*) INTO v_cite_before       FROM public.trich_dan_tin_nhan;
    SELECT COUNT(*) INTO v_links_before_undo FROM public.hoi_dap_nguon;

    -- 2. Kiểm tra sự tồn tại của sổ cái batch và Before-Image
    IF to_regclass('audit_ops.phase1_batch_runs') IS NULL
       OR to_regclass('audit_ops.phase1_created_links') IS NULL
       OR to_regclass('audit_ops.phase1_before_image_links') IS NULL THEN
        RAISE EXCEPTION 'ABORT_MISSING_AUDIT_LEDGER: audit_ops ledger tables do not exist; refusing blind DELETE!';
    END IF;

    LOCK TABLE public.hoi_dap_nguon IN SHARE ROW EXCLUSIVE MODE;

    SELECT status, pre_total_links, pre_target_qa_links, inserted_links_count
      INTO v_batch_status, v_pre_total_recorded, v_pre_target_recorded, v_expected_delete
      FROM audit_ops.phase1_batch_runs
     WHERE batch_id = v_batch_id;

    IF v_batch_status IS NULL THEN
        RAISE EXCEPTION 'ABORT_BATCH_NOT_FOUND: No batch record found for batch_id=%', v_batch_id;
    END IF;

    -- Idempotency khi chạy lại lệnh Undo lần 2 sau khi đã hoàn tác
    IF v_batch_status = 'UNDONE' THEN
        SELECT COUNT(*) INTO v_remaining_batch_rows
        FROM public.hoi_dap_nguon h
        JOIN audit_ops.phase1_created_links c ON c.ma_lien_ket = h.ma_lien_ket
        WHERE c.batch_id = v_batch_id;

        IF v_remaining_batch_rows <> 0 THEN
            RAISE EXCEPTION 'ABORT_CORRUPT_UNDONE_STATE: Batch marked UNDONE but % created row(s) still exist!',
                v_remaining_batch_rows;
        END IF;

        RAISE NOTICE 'PHASE1_UNDO_IDEMPOTENT_NOOP on db=%: Batch % was already undone; 0 rows deleted.',
            current_database(), v_batch_id;
        RETURN;
    END IF;

    -- 3. Chỉ xóa các dòng có ma_lien_ket nằm trong phase1_created_links (do chính batch này tạo)
    --    VÀ tuyệt đối KHÔNG nằm trong phase1_before_image_links (bảo toàn 100% liên kết có trước batch)
    DELETE FROM public.hoi_dap_nguon h
    WHERE EXISTS (
        SELECT 1
        FROM audit_ops.phase1_created_links c
        WHERE c.batch_id = v_batch_id
          AND c.ma_lien_ket = h.ma_lien_ket
          AND c.undone_at IS NULL
    )
    AND NOT EXISTS (
        SELECT 1
        FROM audit_ops.phase1_before_image_links b
        WHERE b.batch_id = v_batch_id
          AND b.ma_lien_ket = h.ma_lien_ket
    );

    GET DIAGNOSTICS v_deleted = ROW_COUNT;

    IF v_deleted <> v_expected_delete THEN
        RAISE EXCEPTION 'ABORT_UNDO_ROWCOUNT_MISMATCH: Expected to delete % batch-created row(s), deleted %',
            v_expected_delete, v_deleted;
    END IF;

    -- 4. Đối chiếu Before-Image: mọi liên kết có trước batch trên 8 câu mục tiêu phải còn nguyên 100%
    SELECT COUNT(*) INTO v_preserved_pre_links
    FROM audit_ops.phase1_before_image_links b
    JOIN public.hoi_dap_nguon h
      ON h.ma_lien_ket = b.ma_lien_ket
     AND h.qa_id = b.qa_id
     AND h.tai_lieu_id IS NOT DISTINCT FROM b.tai_lieu_id
     AND h.phien_ban_id IS NOT DISTINCT FROM b.phien_ban_id
     AND h.doan_id IS NOT DISTINCT FROM b.doan_id
     AND h.so_hieu_van_ban IS NOT DISTINCT FROM b.so_hieu_van_ban
     AND h.ten_van_ban IS NOT DISTINCT FROM b.ten_van_ban
    WHERE b.batch_id = v_batch_id;

    IF v_preserved_pre_links <> v_pre_target_recorded THEN
        RAISE EXCEPTION 'ABORT_BEFORE_IMAGE_VIOLATION: Expected % pre-existing target link(s) intact, found %',
            v_pre_target_recorded, v_preserved_pre_links;
    END IF;

    -- Đối chiếu Before-Image trên kho_hoi_dap của 8 câu mục tiêu
    IF EXISTS (
        SELECT 1
        FROM audit_ops.phase1_before_image_qa bq
        JOIN public.kho_hoi_dap k ON k.ma_qa = bq.ma_qa
        WHERE bq.batch_id = v_batch_id
          AND (
              k.cau_hoi IS DISTINCT FROM bq.cau_hoi
           OR k.cau_tra_loi IS DISTINCT FROM bq.cau_tra_loi
           OR k.trang_thai_hieu_luc IS DISTINCT FROM bq.trang_thai_hieu_luc
           OR k.trang_thai_xac_minh IS DISTINCT FROM bq.trang_thai_xac_minh
           OR k.thoi_gian_cap_nhat IS DISTINCT FROM bq.thoi_gian_cap_nhat
          )
    ) THEN
        RAISE EXCEPTION 'ABORT_QA_BEFORE_IMAGE_DIFF: Target kho_hoi_dap rows differ from Before-Image!';
    END IF;

    -- 5. Kiểm tra Postconditions toàn cục (0 ảnh hưởng sang bảng hội thoại hay bảng khác)
    SELECT COUNT(*),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CON_HIEU_LUC'),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CHO_RA_SOAT'),
           MAX(thoi_gian_cap_nhat)
      INTO v_qa_total_after, v_qa_active_after, v_qa_hold_after, v_qa_max_upd_after
      FROM public.kho_hoi_dap;

    SELECT COUNT(*) INTO v_links_after_undo FROM public.hoi_dap_nguon;
    SELECT COUNT(*) INTO v_msg_after        FROM public.tin_nhan;
    SELECT COUNT(*) INTO v_sess_after       FROM public.phien_hoi_thoai;
    SELECT COUNT(*) INTO v_cite_after       FROM public.trich_dan_tin_nhan;

    IF v_links_after_undo <> (v_links_before_undo - v_deleted)
       OR v_links_after_undo <> v_pre_total_recorded THEN
        RAISE EXCEPTION 'ABORT_POST_UNDO_COUNT: before_undo=%, deleted=%, after_undo=%, pre_batch_recorded=%',
            v_links_before_undo, v_deleted, v_links_after_undo, v_pre_total_recorded;
    END IF;

    IF v_qa_total_after <> v_qa_total_before
       OR v_qa_active_after <> v_qa_active_before
       OR v_qa_hold_after <> v_qa_hold_before
       OR v_qa_max_upd_after IS DISTINCT FROM v_qa_max_upd_before
       OR v_msg_after <> v_msg_before
       OR v_sess_after <> v_sess_before
       OR v_cite_after <> v_cite_before THEN
        RAISE EXCEPTION 'ABORT_OUT_OF_SCOPE_MUTATION: Non-target table counts changed during undo!';
    END IF;

    -- 6. Cập nhật dấu vết hoàn tác vào sổ cái audit_ops
    UPDATE audit_ops.phase1_created_links
       SET undone_at = clock_timestamp()
     WHERE batch_id = v_batch_id AND undone_at IS NULL;

    UPDATE audit_ops.phase1_batch_runs
       SET status = 'UNDONE',
           undone_at = clock_timestamp()
     WHERE batch_id = v_batch_id;

    RAISE NOTICE 'PHASE1_UNDO_OK on db=%: deleted=% batch-created row(s), preserved=% pre-existing target link(s), total_hoi_dap_nguon=%.',
        current_database(), v_deleted, v_preserved_pre_links, v_links_after_undo;
END $$;

COMMIT;
