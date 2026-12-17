"""002_ca_nhan_hoa_doi_tuong_chu_de

Revision ID: 002_ca_nhan_hoa
Revises: 001_khoi_tao_csdl
Create Date: 2026-11-17 22:40:00.000000

Nâng cấp schema phục vụ chức năng cá nhân hóa AI RAG theo 7 nhóm đối tượng và danh mục chủ đề:
- Bảng doi_tuong_nguoi_dung (7 nhóm chuẩn)
- Bảng chu_de_tai_lieu (8 nhóm chủ đề chuẩn)
- Bảng liên kết nhiều-nhiều tai_lieu_doi_tuong
- Bảng liên kết nhiều-nhiều tai_lieu_chu_de
- Cột pham_vi_truy_cap cho bảng tai_lieu (CONG_KHAI, NOI_BO_CAN_BO, NOI_BO_GIANG_VIEN)
- Cột doi_tuong cho bảng phien_hoi_thoai
- Cột doi_tuong_nguoi_dung cho bảng tin_nhan
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = '002_ca_nhan_hoa'
down_revision = '001_khoi_tao_csdl'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # 1. Bảng danh mục đối tượng người dùng
    op.create_table(
        'doi_tuong_nguoi_dung',
        sa.Column('ma_doi_tuong', sa.String(50), primary_key=True),
        sa.Column('ten_doi_tuong', sa.String(100), nullable=False),
        sa.Column('mo_ta', sa.Text(), nullable=True),
        sa.Column('thu_tu_hien_thi', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('thoi_gian_tao', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False)
    )

    # 2. Bảng danh mục chủ đề tài liệu
    op.create_table(
        'chu_de_tai_lieu',
        sa.Column('ma_chu_de', sa.String(50), primary_key=True),
        sa.Column('ten_chu_de', sa.String(100), nullable=False),
        sa.Column('mo_ta', sa.Text(), nullable=True),
        sa.Column('thu_tu_hien_thi', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('thoi_gian_tao', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False)
    )

    # 3. Bảng quan hệ nhiều-nhiều tai_lieu_doi_tuong
    op.create_table(
        'tai_lieu_doi_tuong',
        sa.Column('ma_tai_lieu', postgresql.UUID(as_uuid=True), sa.ForeignKey('tai_lieu.ma_tai_lieu', ondelete='CASCADE'), primary_key=True),
        sa.Column('ma_doi_tuong', sa.String(50), sa.ForeignKey('doi_tuong_nguoi_dung.ma_doi_tuong', ondelete='CASCADE'), primary_key=True),
        sa.Column('thoi_gian_tao', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False)
    )

    # 4. Bảng quan hệ nhiều-nhiều tai_lieu_chu_de
    op.create_table(
        'tai_lieu_chu_de',
        sa.Column('ma_tai_lieu', postgresql.UUID(as_uuid=True), sa.ForeignKey('tai_lieu.ma_tai_lieu', ondelete='CASCADE'), primary_key=True),
        sa.Column('ma_chu_de', sa.String(50), sa.ForeignKey('chu_de_tai_lieu.ma_chu_de', ondelete='CASCADE'), primary_key=True),
        sa.Column('thoi_gian_tao', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False)
    )

    # 5. Bổ sung các cột mở rộng an toàn (IF NOT EXISTS)
    # Bổ sung cột pham_vi_truy_cap cho tai_lieu
    op.add_column('tai_lieu', sa.Column('pham_vi_truy_cap', sa.String(50), server_default='CONG_KHAI', nullable=False))
    
    # Bổ sung cột doi_tuong cho phien_hoi_thoai
    op.add_column('phien_hoi_thoai', sa.Column('doi_tuong', sa.String(50), server_default='KHAC', nullable=False))

    # Bổ sung cột doi_tuong_nguoi_dung cho tin_nhan
    op.add_column('tin_nhan', sa.Column('doi_tuong_nguoi_dung', sa.String(50), nullable=True))


def downgrade() -> None:
    op.drop_column('tin_nhan', 'doi_tuong_nguoi_dung')
    op.drop_column('phien_hoi_thoai', 'doi_tuong')
    op.drop_column('tai_lieu', 'pham_vi_truy_cap')
    op.drop_table('tai_lieu_chu_de')
    op.drop_table('tai_lieu_doi_tuong')
    op.drop_table('chu_de_tai_lieu')
    op.drop_table('doi_tuong_nguoi_dung')
