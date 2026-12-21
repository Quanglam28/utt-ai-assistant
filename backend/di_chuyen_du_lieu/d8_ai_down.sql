BEGIN;
DO $$
BEGIN
 IF current_database() !~ '^utt_d[78]_(dev|test)(_[a-z0-9_]+)?$'
    OR inet_server_port() IS NULL OR inet_server_port() IN (5432,5433,5435,5438,55464)
 THEN RAISE EXCEPTION 'D8 AI requires a separate D8 DEV/test cluster'; END IF;
END $$;
SET LOCAL search_path = pg_catalog;

-- Chỉ gỡ dữ liệu phụ của Preview. Giữ nguyên mọi đợt, khóa QA và lịch sử.
LOCK TABLE d8.tac_dong_qa IN ACCESS EXCLUSIVE MODE;
DELETE FROM d8.tac_dong_qa WHERE dot_id IS NULL AND phien_ban_id_ai IS NOT NULL;
ALTER TABLE d8.tac_dong_qa
 DROP CONSTRAINT d8_ai_tac_dong,
 DROP CONSTRAINT d8_ai_chu_so_huu,
 ALTER COLUMN dot_id SET NOT NULL,
 ADD UNIQUE NULLS NOT DISTINCT(dot_id,qa_id,de_xuat_id),
 DROP COLUMN phien_ban_id_ai, DROP COLUMN preview_hash_ai,
 DROP COLUMN nhan_ai, DROP COLUMN ly_do_ai, DROP COLUMN trich_dan_doan_moi_ai,
 DROP COLUMN so_trang_doi_chieu_ai, DROP COLUMN do_tin_cay_ai,
 DROP COLUMN nha_cung_cap_ai, DROP COLUMN model_ai,
 DROP COLUMN nguoi_yeu_cau_ai_id, DROP COLUMN phan_tich_ai_luc;
COMMIT;
