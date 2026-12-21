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
 THEN RAISE EXCEPTION 'OCR requires a separate D8 DEV/test cluster'; END IF;
END $$;
SET LOCAL search_path = pg_catalog;

-- PDF ảnh thuần chưa có đoạn trước khi cán bộ xác nhận text.
ALTER TABLE d8.tac_vu_xu_ly
 DROP CONSTRAINT tac_vu_xu_ly_tong_so_doan_check,
 ADD CONSTRAINT d8_ocr_doan CHECK(tong_so_doan>0 OR
    (tong_so_doan=0 AND trang_thai='CAN_KIEM_TRA_SCAN'));

ALTER TABLE d8.trang
 ADD COLUMN nguon_trich_xuat text NOT NULL DEFAULT 'TEXT_PDF'
   CHECK(nguon_trich_xuat IN ('TEXT_PDF','OCR')),
 ADD COLUMN trang_thai_ocr text NOT NULL DEFAULT 'KHONG_CAN'
   CHECK(trang_thai_ocr IN ('KHONG_CAN','CHO_OCR','DANG_OCR','CAN_SOAT','DA_SOAT','LOI_OCR')),
 ADD COLUMN van_ban_ocr_tho text,
 ADD COLUMN van_ban_hieu_dinh text,
 ADD COLUMN diem_tin_cay_ocr real CHECK(diem_tin_cay_ocr BETWEEN 0 AND 100),
 ADD COLUMN canh_bao_thuc_the jsonb NOT NULL DEFAULT '[]' CHECK(jsonb_typeof(canh_bao_thuc_the)='array'),
 ADD COLUMN lech_so_hieu boolean NOT NULL DEFAULT false,
 ADD COLUMN loi_ocr text,
 ADD COLUMN nguoi_soat_ocr_id uuid REFERENCES public.nguoi_dung(ma_nguoi_dung),
 ADD COLUMN thoi_gian_soat_ocr timestamptz,
 ADD CONSTRAINT d8_ocr_state CHECK(
    (trang_thai_ocr='KHONG_CAN' OR canh_bao_scan)
    AND (nguon_trich_xuat='OCR')=(van_ban_ocr_tho IS NOT NULL)
    AND (trang_thai_ocr IN ('CAN_SOAT','DA_SOAT'))=(van_ban_ocr_tho IS NOT NULL)
    AND (trang_thai_ocr='DA_SOAT')=(nguoi_soat_ocr_id IS NOT NULL)
    AND (nguoi_soat_ocr_id IS NULL)=(thoi_gian_soat_ocr IS NULL));

UPDATE d8.trang t SET trang_thai_ocr='CHO_OCR'
 FROM d8.phien_ban p WHERE p.id=t.phien_ban_id AND t.canh_bao_scan
 AND p.trang_thai NOT IN ('DA_PHAT_HANH','TU_CHOI');

CREATE FUNCTION d8.bao_ve_ocr() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 IF TG_OP='INSERT' THEN
   IF NEW.canh_bao_scan THEN NEW.trang_thai_ocr='CHO_OCR'; END IF;
 ELSIF NOT OLD.canh_bao_scan OR (OLD.van_ban_ocr_tho IS NOT NULL AND
    (NEW.van_ban_ocr_tho,NEW.diem_tin_cay_ocr) IS DISTINCT FROM
    (OLD.van_ban_ocr_tho,OLD.diem_tin_cay_ocr)) THEN
   RAISE EXCEPTION 'Immutable source';
 END IF;
 RETURN NEW;
END $$;
CREATE TRIGGER bao_ve_ocr BEFORE INSERT OR UPDATE ON d8.trang
 FOR EACH ROW EXECUTE FUNCTION d8.bao_ve_ocr();

CREATE TABLE d8.tac_vu_ocr (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 stt bigint GENERATED ALWAYS AS IDENTITY UNIQUE,
 phien_ban_id uuid NOT NULL REFERENCES d8.tac_vu_xu_ly(phien_ban_id),
 nguoi_chay_id uuid NOT NULL REFERENCES public.nguoi_dung(ma_nguoi_dung),
 trang_thai text NOT NULL DEFAULT 'DANG_OCR'
    CHECK(trang_thai IN ('DANG_OCR','HOAN_TAT','LOI_OCR')),
 tong_so_trang int NOT NULL CHECK(tong_so_trang>0),
 so_trang_xong int NOT NULL DEFAULT 0 CHECK(so_trang_xong>=0),
 so_trang_loi int NOT NULL DEFAULT 0 CHECK(so_trang_loi>=0),
 bat_dau timestamptz NOT NULL DEFAULT clock_timestamp(),
 han_chot timestamptz NOT NULL,
 ket_thuc timestamptz,
 loi text,
 CHECK(so_trang_xong+so_trang_loi<=tong_so_trang)
);
CREATE UNIQUE INDEX d8_mot_ocr ON d8.tac_vu_ocr(phien_ban_id) WHERE trang_thai='DANG_OCR';

-- Không cấp DELETE trên d8.doan. Chỉ chủ bản nháp qua API mới yêu cầu chia lại đoạn.
CREATE FUNCTION d8.chia_lai_ocr(v uuid, n integer, xong boolean)
RETURNS void LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $$
BEGIN
 PERFORM pg_advisory_xact_lock(807712);
 PERFORM 1 FROM d8.phien_ban WHERE id=v AND trang_thai IN ('BAN_NHAP','YEU_CAU_CHINH_SUA') FOR UPDATE;
 IF NOT FOUND OR NOT EXISTS(SELECT 1 FROM d8.trang WHERE phien_ban_id=v AND canh_bao_scan)
 THEN RAISE EXCEPTION 'Expected a scan draft'; END IF;
 DELETE FROM d8.doan WHERE phien_ban_id=v;
 UPDATE d8.tac_vu_xu_ly SET tong_so_doan=n,
   trang_thai=CASE WHEN xong THEN 'HOAN_TAT' ELSE 'CAN_KIEM_TRA_SCAN' END WHERE phien_ban_id=v;
END $$;
REVOKE ALL ON FUNCTION d8.chia_lai_ocr(uuid,integer,boolean) FROM PUBLIC;
DO $$
BEGIN
 IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'utt_app_runtime') THEN
  GRANT EXECUTE ON FUNCTION d8.chia_lai_ocr(uuid,integer,boolean) TO utt_app_runtime;
  GRANT UPDATE(nguon_trich_xuat,trang_thai_ocr,van_ban_ocr_tho,van_ban_hieu_dinh,
   diem_tin_cay_ocr,canh_bao_thuc_the,lech_so_hieu,loi_ocr,nguoi_soat_ocr_id,thoi_gian_soat_ocr)
   ON d8.trang TO utt_app_runtime;
  GRANT SELECT,INSERT,UPDATE(trang_thai,so_trang_xong,so_trang_loi,ket_thuc,loi)
   ON d8.tac_vu_ocr TO utt_app_runtime;
 END IF;
END $$;
COMMIT;
