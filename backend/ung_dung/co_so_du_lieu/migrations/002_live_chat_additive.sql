-- Migration cộng thêm cho tính năng Live Chat Cán bộ Tư vấn UTT (002_live_chat_additive.sql)
-- Không DROP, không TRUNCATE, không sửa đổi các bảng hiện có.

CREATE TABLE IF NOT EXISTS phien_ho_tro_truc_tiep (
    ma_phien_ho_tro UUID PRIMARY KEY,
    phien_hoi_thoai_id UUID REFERENCES phien_hoi_thoai(ma_phien) ON DELETE SET NULL,
    ma_khach_truy_cap_hash VARCHAR(64) NOT NULL,
    ma_hien_thi VARCHAR(30) NOT NULL,
    ten_nguoi_yeu_cau VARCHAR(100),
    doi_tuong VARCHAR(50) NOT NULL DEFAULT 'KHAC',
    chu_de_ho_tro VARCHAR(255),
    trang_thai VARCHAR(30) NOT NULL DEFAULT 'CHO_TIEP_NHAN',
    can_bo_phu_trach_id UUID REFERENCES nguoi_dung(ma_nguoi_dung) ON DELETE SET NULL,
    nguoi_dong_phien VARCHAR(30),
    thoi_gian_tao TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    thoi_gian_tiep_nhan TIMESTAMPTZ,
    thoi_gian_ket_thuc TIMESTAMPTZ,
    thoi_gian_cap_nhat TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS ix_phien_ho_tro_trang_thai ON phien_ho_tro_truc_tiep(trang_thai);
CREATE INDEX IF NOT EXISTS ix_phien_ho_tro_can_bo ON phien_ho_tro_truc_tiep(can_bo_phu_trach_id);

CREATE TABLE IF NOT EXISTS tin_nhan_ho_tro (
    ma_tin_nhan UUID PRIMARY KEY,
    phien_ho_tro_id UUID NOT NULL REFERENCES phien_ho_tro_truc_tiep(ma_phien_ho_tro) ON DELETE CASCADE,
    client_msg_id VARCHAR(64),
    nguoi_gui_loai VARCHAR(20) NOT NULL,
    nguoi_gui_id UUID REFERENCES nguoi_dung(ma_nguoi_dung) ON DELETE SET NULL,
    ten_nguoi_gui VARCHAR(100) NOT NULL,
    noi_dung TEXT NOT NULL,
    thoi_gian_gui TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_livechat_client_msg UNIQUE (phien_ho_tro_id, client_msg_id)
);

CREATE INDEX IF NOT EXISTS ix_tin_nhan_ho_tro_phien ON tin_nhan_ho_tro(phien_ho_tro_id, thoi_gian_gui);

CREATE TABLE IF NOT EXISTS ticket_ho_tro (
    ma_ticket UUID PRIMARY KEY,
    ma_ticket_hien_thi VARCHAR(30) NOT NULL UNIQUE,
    phien_ho_tro_id UUID REFERENCES phien_ho_tro_truc_tiep(ma_phien_ho_tro) ON DELETE SET NULL,
    tieu_de VARCHAR(255) NOT NULL,
    mo_ta TEXT,
    trang_thai VARCHAR(30) NOT NULL DEFAULT 'MOI',
    muc_do_uu_tien VARCHAR(20) NOT NULL DEFAULT 'TRUNG_BINH',
    can_bo_phu_trach_id UUID REFERENCES nguoi_dung(ma_nguoi_dung) ON DELETE SET NULL,
    ghi_chu_noi_bo TEXT,
    thoi_gian_tao TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    thoi_gian_cap_nhat TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS ix_ticket_ho_tro_trang_thai ON ticket_ho_tro(trang_thai);

CREATE TABLE IF NOT EXISTS trang_thai_can_bo (
    can_bo_id UUID PRIMARY KEY REFERENCES nguoi_dung(ma_nguoi_dung) ON DELETE CASCADE,
    dang_truc_tuyen BOOLEAN NOT NULL DEFAULT FALSE,
    lan_cuoi_hoat_dong TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
