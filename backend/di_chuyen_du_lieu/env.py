"""
Cấu hình Alembic môi trường di chuyển dữ liệu (Migrations).
"""

from logging.config import fileConfig
from sqlalchemy import engine_from_config
from sqlalchemy import pool
from alembic import context

from ung_dung.co_so_du_lieu.ket_noi import CoSoOrm
from ung_dung.cau_hinh.cai_dat import lay_cau_hinh
# Import tất cả các model để Alembic nhận diện được metadata
from ung_dung.mo_hinh.csdl import *

config = context.config
cai_dat = lay_cau_hinh()

# Ghi đè URL CSDL từ biến môi trường
config.set_main_option("sqlalchemy.url", cai_dat.URL_CSDL)

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = CoSoOrm.metadata


def run_migrations_offline() -> None:
    """Chạy migration ở chế độ offline."""
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Chạy migration ở chế độ online kết nối CSDL thực tế."""
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection, target_metadata=target_metadata
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
