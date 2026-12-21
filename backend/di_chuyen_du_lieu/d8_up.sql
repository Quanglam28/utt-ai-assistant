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
 THEN RAISE EXCEPTION 'D8 requires a separate DEV/test cluster'; END IF;
END $$;
SET LOCAL search_path = pg_catalog;

CREATE SCHEMA d8;
REVOKE ALL ON SCHEMA d8 FROM PUBLIC;
DO $$
BEGIN
 IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'utt_app_runtime') THEN
  REVOKE ALL ON SCHEMA d8 FROM utt_app_runtime;
 END IF;
END $$;

CREATE TABLE d8.tai_lieu (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 so_hieu varchar(100) NOT NULL CHECK (btrim(so_hieu)<>''),
 tai_lieu_goc_id uuid UNIQUE REFERENCES public.tai_lieu(ma_tai_lieu),
 nguoi_tao_id uuid NOT NULL REFERENCES public.nguoi_dung(ma_nguoi_dung),
 tao_luc timestamptz NOT NULL DEFAULT now()
);
CREATE UNIQUE INDEX d8_so_hieu ON d8.tai_lieu(upper(btrim(so_hieu)));

CREATE TABLE d8.phien_ban (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 tai_lieu_id uuid NOT NULL REFERENCES d8.tai_lieu,
 nhan_phien_ban integer NOT NULL CHECK(nhan_phien_ban>0),
 UNIQUE(tai_lieu_id,nhan_phien_ban),
 tieu_de varchar(255) NOT NULL CHECK(btrim(tieu_de)<>''),
 don_vi_ban_hanh varchar(150) NOT NULL,
 ngay_ban_hanh date NOT NULL,
 ngay_hieu_luc date NOT NULL,
 loai text NOT NULL CHECK(loai IN ('THEM_MOI','THAY_THE_TOAN_BO','SUA_DOI_MOT_PHAN','DINH_CHINH_PDF')),
 phien_ban integer NOT NULL DEFAULT 1 CHECK(phien_ban>0),
 nguoi_tao_id uuid NOT NULL REFERENCES public.nguoi_dung(ma_nguoi_dung),
 nguoi_duyet_id uuid REFERENCES public.nguoi_dung(ma_nguoi_dung),
 CHECK (nguoi_duyet_id IS NULL OR nguoi_duyet_id <> nguoi_tao_id),
 trang_thai text NOT NULL DEFAULT 'BAN_NHAP' CHECK(trang_thai IN
   ('BAN_NHAP','CHO_RA_SOAT','YEU_CAU_CHINH_SUA','TU_CHOI','DA_PHAT_HANH')),
 CHECK ((trang_thai='DA_PHAT_HANH')=(nguoi_duyet_id IS NOT NULL)),
 tao_luc timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE d8.tep (
 phien_ban_id uuid PRIMARY KEY REFERENCES d8.phien_ban,
 ten_tep_goc varchar(255) NOT NULL,
 sha256 text UNIQUE NOT NULL CHECK(sha256 ~ '^[a-f0-9]{64}$'),
 kich_thuoc_bytes bigint NOT NULL CHECK(kich_thuoc_bytes>0),
 duong_dan_luu text NOT NULL UNIQUE,
 CHECK(duong_dan_luu IN ('du_lieu/d8/cach_ly/'||sha256||'.pdf',
         'du_lieu/d8/da_phat_hanh/'||sha256||'/document.pdf'))
);
ALTER TABLE d8.phien_ban ADD CONSTRAINT d8_bat_buoc_tep
 FOREIGN KEY(id) REFERENCES d8.tep(phien_ban_id) DEFERRABLE INITIALLY DEFERRED;

CREATE TABLE d8.trang (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 phien_ban_id uuid NOT NULL REFERENCES d8.phien_ban,
 so_trang integer NOT NULL CHECK(so_trang>0),
 van_ban_tho text NOT NULL, canh_bao_scan boolean NOT NULL,
 UNIQUE(phien_ban_id,so_trang)
);
CREATE TABLE d8.doan (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 phien_ban_id uuid NOT NULL, so_trang integer NOT NULL,
 FOREIGN KEY(phien_ban_id,so_trang) REFERENCES d8.trang(phien_ban_id,so_trang),
 thu_tu integer NOT NULL, noi_dung text NOT NULL CHECK(btrim(noi_dung)<>''),
 dieu_khoan text, UNIQUE(phien_ban_id,thu_tu), UNIQUE(id,phien_ban_id)
);
CREATE TABLE d8.phan_loai (
 phien_ban_id uuid PRIMARY KEY REFERENCES d8.phien_ban,
 chu_de text NOT NULL, pham_vi_truy_cap text NOT NULL
 CHECK(pham_vi_truy_cap IN ('CONG_KHAI','NOI_BO_CAN_BO','NOI_BO_GIANG_VIEN'))
);
CREATE TABLE d8.quan_he_tai_lieu (
 phien_ban_moi_id uuid PRIMARY KEY REFERENCES d8.phien_ban,
 phien_ban_cu_id uuid REFERENCES d8.phien_ban,
 phien_ban_d6_id uuid REFERENCES public.phien_ban_tai_lieu(ma_phien_ban),
 CHECK(num_nonnulls(phien_ban_cu_id,phien_ban_d6_id)=1),
 CHECK(phien_ban_cu_id <> phien_ban_moi_id)
);
CREATE FUNCTION d8.kiem_tra_quan_he() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 PERFORM pg_advisory_xact_lock(807712);
 IF EXISTS (
  WITH RECURSIVE truoc(id) AS (
    SELECT NEW.phien_ban_cu_id
    UNION SELECT q.phien_ban_cu_id FROM d8.quan_he_tai_lieu q
    JOIN truoc t ON t.id=q.phien_ban_moi_id
  ) SELECT 1 FROM truoc WHERE id=NEW.phien_ban_moi_id
 ) THEN RAISE EXCEPTION 'D8: circular reference'; END IF;
 RETURN NEW;
END $$;
CREATE TRIGGER khong_vong_lap BEFORE INSERT OR UPDATE ON d8.quan_he_tai_lieu
 FOR EACH ROW EXECUTE FUNCTION d8.kiem_tra_quan_he();

CREATE TABLE d8.pham_vi_ap_dung (
 phien_ban_id uuid PRIMARY KEY REFERENCES d8.phien_ban,
 dieu_khoan text, khoa_tu integer CHECK(khoa_tu BETWEEN 1 AND 99),
 khoa_den integer CHECK(khoa_den BETWEEN 1 AND 99), CHECK(khoa_tu<=khoa_den),
 he_dao_tao text NOT NULL CHECK(he_dao_tao IN ('TAT_CA','CHINH_QUY','TU_XA','VLVH','LIEN_THONG')),
 doi_tuong text NOT NULL
);
CREATE TABLE d8.tac_vu_xu_ly (
 phien_ban_id uuid PRIMARY KEY REFERENCES d8.phien_ban,
 tong_so_trang int NOT NULL CHECK(tong_so_trang>0),
 tong_so_doan int NOT NULL CHECK(tong_so_doan>0),
 trang_thai text NOT NULL CHECK(trang_thai IN ('HOAN_TAT','CAN_KIEM_TRA_SCAN'))
);
CREATE TABLE d8.dot_phat_hanh (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 stt bigint GENERATED ALWAYS AS IDENTITY UNIQUE,
 phien_ban_id uuid NOT NULL REFERENCES d8.phien_ban,
 dot_truoc_id uuid REFERENCES d8.dot_phat_hanh,
 hoan_tac_id uuid UNIQUE REFERENCES d8.dot_phat_hanh,
 nguoi_thuc_hien_id uuid NOT NULL REFERENCES public.nguoi_dung(ma_nguoi_dung),
 preview_hash text NOT NULL CHECK(preview_hash ~ '^[a-f0-9]{64}$'),
 ly_do text NOT NULL, tao_luc timestamptz NOT NULL DEFAULT now(),
 CHECK(id IS DISTINCT FROM hoan_tac_id AND id IS DISTINCT FROM dot_truoc_id)
);
CREATE UNIQUE INDEX d8_mot_lan ON d8.dot_phat_hanh(phien_ban_id) WHERE hoan_tac_id IS NULL;
CREATE TABLE d8.tac_dong_qa (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 dot_id uuid NOT NULL REFERENCES d8.dot_phat_hanh,
 qa_id uuid REFERENCES public.kho_hoi_dap(ma_qa),
 de_xuat_id uuid,
 CHECK(num_nonnulls(qa_id,de_xuat_id)=1),
 trang_thai text NOT NULL DEFAULT 'CHO_RA_SOAT' CHECK(trang_thai IN ('CHO_RA_SOAT','DA_XAC_MINH')),
 UNIQUE NULLS NOT DISTINCT(dot_id,qa_id,de_xuat_id)
);
DO $$ BEGIN
 IF to_regclass('public.de_xuat_hoi_dap') IS NOT NULL THEN
  ALTER TABLE d8.tac_dong_qa ADD FOREIGN KEY(de_xuat_id) REFERENCES public.de_xuat_hoi_dap(ma_de_xuat);
 ELSE
  ALTER TABLE d8.tac_dong_qa ADD CHECK(de_xuat_id IS NULL);
 END IF;
END $$;
CREATE TABLE d8.nguon_qa (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 tac_dong_id uuid NOT NULL REFERENCES d8.tac_dong_qa,
 doan_d6_id uuid REFERENCES public.doan_tai_lieu(ma_doan),
 doan_d8_id uuid REFERENCES d8.doan,
 CHECK(num_nonnulls(doan_d6_id,doan_d8_id)=1)
);
CREATE TABLE d8.trich_dan_tin_nhan (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 tin_nhan_id uuid NOT NULL REFERENCES public.tin_nhan(ma_tin_nhan),
 doan_id uuid NOT NULL, phien_ban_id uuid NOT NULL,
 FOREIGN KEY(doan_id,phien_ban_id) REFERENCES d8.doan(id,phien_ban_id),
 doan_trich_yeu text NOT NULL, so_trang integer NOT NULL,
 UNIQUE(tin_nhan_id,doan_id)
);
CREATE TABLE d8.lich_su_thao_tac (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 phien_ban_id uuid NOT NULL REFERENCES d8.phien_ban,
 nguoi_thuc_hien_id uuid NOT NULL REFERENCES public.nguoi_dung(ma_nguoi_dung),
 hanh_dong text NOT NULL, chi_tiet text NOT NULL, tao_luc timestamptz NOT NULL DEFAULT now()
);

CREATE FUNCTION d8.khoa_noi_dung() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE v uuid;
BEGIN
 v := coalesce((to_jsonb(NEW)->>'phien_ban_id')::uuid,
               (to_jsonb(NEW)->>'phien_ban_moi_id')::uuid, (to_jsonb(NEW)->>'id')::uuid);
 IF TG_TABLE_NAME='phien_ban' THEN
  IF OLD.trang_thai IN ('DA_PHAT_HANH','TU_CHOI') OR NEW.phien_ban<>OLD.phien_ban+1 THEN
   RAISE EXCEPTION 'D8: immutable version';
  END IF;
 ELSIF EXISTS(SELECT 1 FROM d8.phien_ban WHERE id=v AND trang_thai IN ('DA_PHAT_HANH','TU_CHOI') FOR SHARE)
 THEN RAISE EXCEPTION 'D8: immutable content'; END IF;
 RETURN NEW;
END $$;
CREATE TRIGGER khoa_ban BEFORE UPDATE ON d8.phien_ban FOR EACH ROW EXECUTE FUNCTION d8.khoa_noi_dung();
DO $$ DECLARE t text;
BEGIN
 FOREACH t IN ARRAY ARRAY['tep','trang','doan','quan_he_tai_lieu','phan_loai','pham_vi_ap_dung','tac_vu_xu_ly']
 LOOP
  EXECUTE format('CREATE TRIGGER khoa_noi_dung BEFORE INSERT OR UPDATE ON d8.%I FOR EACH ROW EXECUTE FUNCTION d8.khoa_noi_dung()',t);
 END LOOP;
END $$;
REVOKE ALL ON ALL TABLES IN SCHEMA d8 FROM PUBLIC;
DO $$
BEGIN
 IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'utt_app_runtime') THEN
  REVOKE ALL ON ALL TABLES IN SCHEMA d8 FROM utt_app_runtime;
  GRANT USAGE ON SCHEMA d8 TO utt_app_runtime;
  GRANT SELECT,INSERT ON ALL TABLES IN SCHEMA d8 TO utt_app_runtime;
  GRANT UPDATE(tieu_de,don_vi_ban_hanh,ngay_hieu_luc,trang_thai,nguoi_duyet_id,phien_ban)
   ON d8.phien_ban TO utt_app_runtime;
  GRANT UPDATE(duong_dan_luu) ON d8.tep TO utt_app_runtime;
  GRANT UPDATE(dieu_khoan,khoa_tu,khoa_den,he_dao_tao,doi_tuong) ON d8.pham_vi_ap_dung TO utt_app_runtime;
 END IF;
END $$;
COMMIT;
