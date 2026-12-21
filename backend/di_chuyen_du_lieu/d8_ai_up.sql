BEGIN;
DO $$
BEGIN
 IF current_setting('app.allow_cloud_prod', true) IS DISTINCT FROM 'on' AND NOT (
    current_database() = 'utt_ai_assistant_staging'
    AND inet_server_port() = 5435
    AND current_setting('app.allow_staging_5435', true) = 'on'
 ) AND (
    current_database() !~ '^utt_d[78]_(dev|test)(_[a-z0-9_]+)?$'
    OR inet_server_port() IS NULL OR inet_server_port() IN (5432,5433,5435,5438,55464)
 )
 THEN RAISE EXCEPTION 'D8 AI requires a separate D8 DEV/test cluster'; END IF;
END $$;
SET LOCAL search_path = pg_catalog;

-- D8 chỉ tạo đợt khi duyệt. Tách kết quả Preview khỏi các khóa QA của từng đợt.
ALTER TABLE d8.tac_dong_qa
 DROP CONSTRAINT tac_dong_qa_dot_id_qa_id_de_xuat_id_key,
 ALTER COLUMN dot_id DROP NOT NULL,
 ADD COLUMN phien_ban_id_ai uuid REFERENCES d8.phien_ban,
 ADD COLUMN preview_hash_ai text CHECK(preview_hash_ai ~ '^[0-9a-f]{64}$'),
 ADD COLUMN nhan_ai text CHECK(nhan_ai IN
   ('MAU_THUAN_TRUC_TIEP','CAN_BO_SUNG_PHAM_VI','KHONG_DOI_RO_RANG')),
 ADD COLUMN ly_do_ai text,
 ADD COLUMN trich_dan_doan_moi_ai text,
 ADD COLUMN so_trang_doi_chieu_ai integer CHECK(so_trang_doi_chieu_ai>0),
 ADD COLUMN do_tin_cay_ai smallint CHECK(do_tin_cay_ai BETWEEN 0 AND 100),
 ADD COLUMN nha_cung_cap_ai text,
 ADD COLUMN model_ai text,
 ADD COLUMN nguoi_yeu_cau_ai_id uuid REFERENCES public.nguoi_dung,
 ADD COLUMN phan_tich_ai_luc timestamptz,
 ADD CONSTRAINT d8_ai_chu_so_huu CHECK(
   (dot_id IS NOT NULL AND phien_ban_id_ai IS NULL) OR
   (dot_id IS NULL AND phien_ban_id_ai IS NOT NULL AND preview_hash_ai IS NOT NULL
    AND nhan_ai IS NOT NULL AND trang_thai='CHO_RA_SOAT')),
 ADD CONSTRAINT d8_ai_tac_dong UNIQUE NULLS NOT DISTINCT
   (dot_id,phien_ban_id_ai,qa_id,de_xuat_id);

-- SELECT và INSERT đã có từ D8. Không cấp UPDATE trên khóa hay trạng thái.
DO $$
BEGIN
 IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'utt_app_runtime') THEN
  GRANT UPDATE(preview_hash_ai,nhan_ai,ly_do_ai,trich_dan_doan_moi_ai,so_trang_doi_chieu_ai,
   do_tin_cay_ai,nha_cung_cap_ai,model_ai,nguoi_yeu_cau_ai_id,phan_tich_ai_luc)
   ON d8.tac_dong_qa TO utt_app_runtime;
 END IF;
END $$;
COMMIT;
