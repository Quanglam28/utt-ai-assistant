"""khoi_tao_16_bang_csdl_tieng_viet

Revision ID: 001_khoi_tao_csdl
Revises: 
Create Date: 2026-11-14 23:30:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = '001_khoi_tao_csdl'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # 1. Bảng nguoi_dung
    op.create_table(
        'nguoi_dung',
        sa.Column('ma_nguoi_dung', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('ten_dang_nhap', sa.String(50), nullable=False, unique=True),
        sa.Column('email', sa.String(100), nullable=False, unique=True),
        sa.Column('mat_khau_ma_hoa', sa.String(255), nullable=False),
        sa.Column('ho_va_ten', sa.String(100), nullable=False),
        sa.Column('dang_hoat_dong', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('thoi_gian_tao', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False)
    )

    # 2. Bảng vai_tro
    op.create_table(
        'vai_tro',
        sa.Column('ma_vai_tro', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('ten_vai_tro', sa.String(50), nullable=False, unique=True),
        sa.Column('mo_ta', sa.String(255), nullable=True)
    )

    # 3. Bảng vai_tro_nguoi_dung
    op.create_table(
        'vai_tro_nguoi_dung',
        sa.Column('ma_nguoi_dung', postgresql.UUID(as_uuid=True), sa.ForeignKey('nguoi_dung.ma_nguoi_dung', ondelete='CASCADE'), primary_key=True),
        sa.Column('ma_vai_tro', sa.Integer(), sa.ForeignKey('vai_tro.ma_vai_tro', ondelete='CASCADE'), primary_key=True)
    )

    # 4. Bảng tai_lieu
    op.create_table(
        'tai_lieu',
        sa.Column('ma_tai_lieu', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('tieu_de', sa.String(255), nullable=False),
        sa.Column('so_hieu', sa.String(100), nullable=False, unique=True),
        sa.Column('don_vi_ban_hanh', sa.String(100), nullable=False),
        sa.Column('pham_vi_ap_dung', sa.Text(), nullable=True),
        sa.Column('da_xoa', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('nguoi_tao_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('nguoi_dung.ma_nguoi_dung'), nullable=True),
        sa.Column('thoi_gian_tao', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False)
    )

    # 5. Bảng phien_ban_tai_lieu
    op.create_table(
        'phien_ban_tai_lieu',
        sa.Column('ma_phien_ban', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('tai_lieu_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('tai_lieu.ma_tai_lieu', ondelete='RESTRICT'), nullable=False),
        sa.Column('nhan_phien_ban', sa.String(30), nullable=False),
        sa.Column('ngay_ban_hanh', sa.Date(), nullable=False),
        sa.Column('ngay_hieu_luc', sa.Date(), nullable=True),
        sa.Column('ngay_het_hieu_luc', sa.Date(), nullable=True),
        sa.Column('trang_thai_hieu_luc', sa.String(30), nullable=False, server_default='CHUA_XAC_MINH'),
        sa.Column('trang_thai_xu_ly', sa.String(30), nullable=False, server_default='DRAFT'),
        sa.Column('phien_ban_thay_the_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('phien_ban_tai_lieu.ma_phien_ban'), nullable=True),
        sa.Column('ghi_chu', sa.Text(), nullable=True),
        sa.Column('thoi_gian_tao', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint('tai_lieu_id', 'nhan_phien_ban', name='uq_tai_lieu_phien_ban')
    )

    # 6. Bảng tep_tai_lieu
    op.create_table(
        'tep_tai_lieu',
        sa.Column('ma_tep', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('phien_ban_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('phien_ban_tai_lieu.ma_phien_ban', ondelete='CASCADE'), nullable=False, unique=True),
        sa.Column('ten_tep_goc', sa.String(255), nullable=False),
        sa.Column('loai_tep', sa.String(10), nullable=False),
        sa.Column('duong_dan_luu', sa.String(500), nullable=False),
        sa.Column('kich_thuoc_bytes', sa.BigInteger(), nullable=False),
        sa.Column('ma_bam_sha256', sa.String(64), nullable=False, unique=True),
        sa.Column('thoi_gian_tai_len', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False)
    )

    # 7. Bảng tac_vu_xu_ly
    op.create_table(
        'tac_vu_xu_ly',
        sa.Column('ma_tac_vu', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('phien_ban_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('phien_ban_tai_lieu.ma_phien_ban', ondelete='CASCADE'), nullable=False),
        sa.Column('trang_thai', sa.String(30), nullable=False, server_default='DANG_XU_LY'),
        sa.Column('tong_so_trang', sa.Integer(), server_default='0'),
        sa.Column('tong_so_doan', sa.Integer(), server_default='0'),
        sa.Column('thong_bao_loi', sa.Text(), nullable=True),
        sa.Column('thoi_gian_bat_dau', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('thoi_gian_hoan_thanh', sa.DateTime(timezone=True), nullable=True)
    )

    # 8. Bảng trang_tai_lieu
    op.create_table(
        'trang_tai_lieu',
        sa.Column('ma_trang', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('phien_ban_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('phien_ban_tai_lieu.ma_phien_ban', ondelete='CASCADE'), nullable=False),
        sa.Column('so_trang', sa.Integer(), nullable=False),
        sa.Column('van_ban_tho', sa.Text(), nullable=False),
        sa.Column('canh_bao_scan', sa.Boolean(), server_default='false')
    )

    # 9. Bảng doan_tai_lieu
    op.create_table(
        'doan_tai_lieu',
        sa.Column('ma_doan', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('phien_ban_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('phien_ban_tai_lieu.ma_phien_ban', ondelete='CASCADE'), nullable=False),
        sa.Column('trang_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('trang_tai_lieu.ma_trang', ondelete='SET NULL'), nullable=True),
        sa.Column('thu_tu_doan', sa.Integer(), nullable=False),
        sa.Column('noi_dung', sa.Text(), nullable=False),
        sa.Column('so_trang', sa.Integer(), nullable=True),
        sa.Column('duong_dan_tieu_de', sa.Text(), nullable=True),
        sa.Column('so_luong_token', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('faiss_id', sa.BigInteger(), unique=True, nullable=True),
        sa.Column('thoi_gian_tao', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False)
    )

    # 10. Bảng sieu_du_lieu_tai_lieu
    op.create_table(
        'sieu_du_lieu_tai_lieu',
        sa.Column('ma_sieu_du_lieu', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('phien_ban_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('phien_ban_tai_lieu.ma_phien_ban', ondelete='CASCADE'), nullable=False),
        sa.Column('khoa_sieu_du_lieu', sa.String(100), nullable=False),
        sa.Column('gia_tri_sieu_du_lieu', sa.Text(), nullable=False)
    )

    # 11. Bảng tu_dien_thuat_ngu
    op.create_table(
        'tu_dien_thuat_ngu',
        sa.Column('ma_thuat_ngu', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('tu_viet_tat', sa.String(50), nullable=False, unique=True),
        sa.Column('cum_tu_day_du', sa.String(255), nullable=False),
        sa.Column('giai_thich', sa.Text(), nullable=True)
    )

    # 12. Bảng phien_hoi_thoai
    op.create_table(
        'phien_hoi_thoai',
        sa.Column('ma_phien', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('khoa_phien', sa.String(100), nullable=False, unique=True),
        sa.Column('nguoi_dung_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('nguoi_dung.ma_nguoi_dung', ondelete='SET NULL'), nullable=True),
        sa.Column('dia_chi_ip', sa.String(45), nullable=True),
        sa.Column('thong_tin_thiet_bi', sa.String(255), nullable=True),
        sa.Column('thoi_gian_tao', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('thoi_gian_tuong_tac_cuoi', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False)
    )

    # 13. Bảng tin_nhan
    op.create_table(
        'tin_nhan',
        sa.Column('ma_tin_nhan', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('phien_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('phien_hoi_thoai.ma_phien', ondelete='CASCADE'), nullable=False),
        sa.Column('vai_tro', sa.String(20), nullable=False),
        sa.Column('noi_dung', sa.Text(), nullable=False),
        sa.Column('y_dinh_truy_van', sa.String(50), nullable=True),
        sa.Column('co_trang_thai', sa.String(30), server_default='BINH_THUONG'),
        sa.Column('thoi_gian_xu_ly_ms', sa.Float(), nullable=True),
        sa.Column('tong_so_token', sa.Integer(), nullable=True),
        sa.Column('thoi_gian_tao', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False)
    )

    # 14. Bảng trich_dan_tin_nhan
    op.create_table(
        'trich_dan_tin_nhan',
        sa.Column('ma_trich_dan', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('tin_nhan_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('tin_nhan.ma_tin_nhan', ondelete='CASCADE'), nullable=False),
        sa.Column('doan_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('doan_tai_lieu.ma_doan', ondelete='RESTRICT'), nullable=False),
        sa.Column('so_trang', sa.Integer(), nullable=True),
        sa.Column('doan_trich_yeu', sa.Text(), nullable=False),
        sa.Column('diem_tin_cay', sa.Float(), nullable=False),
        sa.Column('thu_tu_uu_tien', sa.Integer(), nullable=False, server_default='1')
    )

    # 15. Bảng danh_gia_phan_hoi
    op.create_table(
        'danh_gia_phan_hoi',
        sa.Column('ma_danh_gia', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('tin_nhan_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('tin_nhan.ma_tin_nhan', ondelete='CASCADE'), nullable=False, unique=True),
        sa.Column('hai_long', sa.Boolean(), nullable=False),
        sa.Column('ly_do', sa.String(50), nullable=True),
        sa.Column('nhan_xet_chi_tiet', sa.Text(), nullable=True),
        sa.Column('thoi_gian_tao', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False)
    )

    # 16. Bảng cau_hoi_kiem_thu, ket_qua_kiem_thu, nhat_ky_he_thong, cau_hinh_he_thong
    op.create_table(
        'cau_hoi_kiem_thu',
        sa.Column('ma_cau_hoi', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('noi_dung_cau_hoi', sa.Text(), nullable=False),
        sa.Column('cau_tra_loi_chuan', sa.Text(), nullable=True),
        sa.Column('tai_lieu_dich_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('tai_lieu.ma_tai_lieu'), nullable=True),
        sa.Column('so_trang_dich', sa.Integer(), nullable=True),
        sa.Column('chu_de', sa.String(50), nullable=False),
        sa.Column('co_dap_an', sa.Boolean(), server_default='true', nullable=False)
    )

    op.create_table(
        'ket_qua_kiem_thu',
        sa.Column('ma_ket_qua', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('cau_hoi_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('cau_hoi_kiem_thu.ma_cau_hoi', ondelete='CASCADE'), nullable=False),
        sa.Column('chien_luoc_chunking', sa.String(50), nullable=False),
        sa.Column('phuong_phap_truy_xuat', sa.String(50), nullable=False),
        sa.Column('do_chinh_xac_recall_5', sa.Float(), nullable=False),
        sa.Column('chi_so_mrr', sa.Float(), nullable=False),
        sa.Column('thoi_gian_phan_hoi_ms', sa.Float(), nullable=False),
        sa.Column('thoi_gian_chay', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False)
    )

    op.create_table(
        'nhat_ky_he_thong',
        sa.Column('ma_nhat_ky', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('nguoi_thuc_hien_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('nguoi_dung.ma_nguoi_dung', ondelete='SET NULL'), nullable=True),
        sa.Column('hanh_dong', sa.String(100), nullable=False),
        sa.Column('thuc_the_tac_dong', sa.String(50), nullable=True),
        sa.Column('ma_thuc_the', sa.String(100), nullable=True),
        sa.Column('chi_tiet', sa.Text(), nullable=True),
        sa.Column('dia_chi_ip', sa.String(45), nullable=True),
        sa.Column('thoi_gian_tao', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False)
    )

    op.create_table(
        'cau_hinh_he_thong',
        sa.Column('khoa_cau_hinh', sa.String(100), primary_key=True),
        sa.Column('gia_tri_cau_hinh', sa.Text(), nullable=False),
        sa.Column('mo_ta', sa.String(255), nullable=True),
        sa.Column('thoi_gian_cap_nhat', sa.DateTime(timezone=True), server_default=sa.func.now())
    )


def downgrade() -> None:
    op.drop_table('cau_hinh_he_thong')
    op.drop_table('nhat_ky_he_thong')
    op.drop_table('ket_qua_kiem_thu')
    op.drop_table('cau_hoi_kiem_thu')
    op.drop_table('danh_gia_phan_hoi')
    op.drop_table('trich_dan_tin_nhan')
    op.drop_table('tin_nhan')
    op.drop_table('phien_hoi_thoai')
    op.drop_table('tu_dien_thuat_ngu')
    op.drop_table('sieu_du_lieu_tai_lieu')
    op.drop_table('doan_tai_lieu')
    op.drop_table('trang_tai_lieu')
    op.drop_table('tac_vu_xu_ly')
    op.drop_table('tep_tai_lieu')
    op.drop_table('phien_ban_tai_lieu')
    op.drop_table('tai_lieu')
    op.drop_table('vai_tro_nguoi_dung')
    op.drop_table('vai_tro')
    op.drop_table('nguoi_dung')
