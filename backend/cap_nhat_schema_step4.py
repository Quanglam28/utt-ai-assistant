"""
Cập nhật các cột mở rộng cho bảng CSDL PostgreSQL phục vụ STEP 4.
An toàn 100%, không mất dữ liệu, không xóa bảng.
"""

from sqlalchemy import text
from ung_dung.co_so_du_lieu.ket_noi import dong_co_csdl

def cap_nhat_schema():
    cau_lenh_sql = [
        "ALTER TABLE tai_lieu ADD COLUMN IF NOT EXISTS la_thu_nghiem BOOLEAN DEFAULT FALSE;",
        "ALTER TABLE tai_lieu ADD COLUMN IF NOT EXISTS url_nguon VARCHAR(500);",
        "ALTER TABLE tai_lieu ADD COLUMN IF NOT EXISTS ngay_thu_thap DATE;",
        "ALTER TABLE phien_ban_tai_lieu ADD COLUMN IF NOT EXISTS nguoi_xac_minh VARCHAR(100);"
    ]
    with dong_co_csdl.connect() as ket_noi:
        for sql in cau_lenh_sql:
            ket_noi.execute(text(sql))
            print(f">> Executed: {sql}")
        ket_noi.commit()
    print(">> [HOAN TAT] Da cap nhat cac cot metadata mo rong vao CSDL PostgreSQL.")

if __name__ == "__main__":
    cap_nhat_schema()
