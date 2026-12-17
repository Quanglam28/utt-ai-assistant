"""
Script nâng cấp schema CSDL PostgreSQL phục vụ STEP 4.6 - Cá nhân hóa AI RAG.
Tuân thủ nghiêm ngặt:
- Không xóa bảng hiện tại
- Không xóa dữ liệu cũ
- Không xóa Docker Volume
- Sử dụng SQL idempotent (IF NOT EXISTS) kết hợp Seed dữ liệu chuẩn 7 nhóm đối tượng & 8 chủ đề.
"""

from sqlalchemy import text
from ung_dung.co_so_du_lieu.ket_noi import dong_co_csdl


DANH_SACH_DOI_TUONG = [
    ("HOC_SINH_THPT", "Học sinh THPT", "Học sinh trung học phổ thông tìm hiểu về trường, ngành học và định hướng tương lai", 1),
    ("THI_SINH", "Thí sinh", "Thí sinh chuẩn bị hoặc đang xét tuyển, quan tâm chỉ tiêu, điểm chuẩn và thủ tục nhập học", 2),
    ("SINH_VIEN", "Sinh viên UTT", "Sinh viên đang theo học tại trường UTT, quan tâm quy chế, học phần, học phí, tốt nghiệp", 3),
    ("PHU_HUYNH", "Phụ huynh", "Phụ huynh học sinh/sinh viên quan tâm học phí, môi trường đào tạo, ký túc xá và hỗ trợ", 4),
    ("GIANG_VIEN", "Giảng viên", "Giảng viên nhà trường tra cứu quy chế đào tạo, khảo thí, nghiên cứu khoa học", 5),
    ("CAN_BO", "Cán bộ nhà trường", "Cán bộ, viên chức quản lý tra cứu văn bản hành chính, quy trình học vụ và chính sách", 6),
    ("KHAC", "Khách / Đối tượng khác", "Người quan tâm chung, đối tác hoặc người dùng vãng lai", 7),
]

DANH_SACH_CHU_DE = [
    ("GIOI_THIEU", "Giới thiệu chung & Cơ sở đào tạo", "Tổng quan lịch sử, cơ cấu tổ chức, các cơ sở đào tạo và liên hệ", 1),
    ("TUYEN_SINH", "Tuyển sinh & Điểm chuẩn", "Phương thức xét tuyển, tổ hợp môn, chỉ tiêu, điểm chuẩn và hồ sơ", 2),
    ("DAO_TAO", "Chương trình & Ngành đào tạo", "Danh mục ngành, chuẩn đầu ra, chương trình khung cử nhân và kỹ sư", 3),
    ("QUY_CHE", "Quy chế đào tạo & Học vụ", "Đăng ký học phần, tín chỉ, GPA/CPA, thi, phúc khảo, cảnh báo học tập, tốt nghiệp", 4),
    ("HOC_PHI_HOC_BONG", "Học phí & Học bổng", "Định mức học phí, miễn giảm học phí, học bổng khuyến khích và tài trợ", 5),
    ("CONG_TAC_SINH_VIEN", "Công tác sinh viên & Ký túc xá", "Ký túc xá, điểm rèn luyện, bảo lưu, câu lạc bộ và chế độ chính sách", 6),
    ("NGHIEN_CUU_KHOA_HOC", "Nghiên cứu khoa học & Hợp tác", "Đề tài nghiên cứu, hội thảo khoa học, sở hữu trí tuệ và hợp tác quốc tế", 7),
    ("QUAN_LY_HANH_CHINH", "Văn bản quản lý & Quy trình", "Quy trình hành chính một cửa, thủ tục học vụ và văn bản quản trị", 8),
]


def thuc_thi_nang_cap_csdl():
    print(">> [BẮT ĐẦU] Nâng cấp CSDL phục vụ chức năng Cá nhân hóa AI RAG (STEP 4.6)...")

    cau_lenh_tao_bang = [
        # 1. Bảng danh mục đối tượng người dùng
        """
        CREATE TABLE IF NOT EXISTS doi_tuong_nguoi_dung (
            ma_doi_tuong VARCHAR(50) PRIMARY KEY,
            ten_doi_tuong VARCHAR(100) NOT NULL,
            mo_ta TEXT,
            thu_tu_hien_thi INTEGER DEFAULT 0 NOT NULL,
            thoi_gian_tao TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
        );
        """,
        # 2. Bảng danh mục chủ đề tài liệu
        """
        CREATE TABLE IF NOT EXISTS chu_de_tai_lieu (
            ma_chu_de VARCHAR(50) PRIMARY KEY,
            ten_chu_de VARCHAR(100) NOT NULL,
            mo_ta TEXT,
            thu_tu_hien_thi INTEGER DEFAULT 0 NOT NULL,
            thoi_gian_tao TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
        );
        """,
        # 3. Bảng liên kết nhiều-nhiều tai_lieu_doi_tuong
        """
        CREATE TABLE IF NOT EXISTS tai_lieu_doi_tuong (
            ma_tai_lieu UUID REFERENCES tai_lieu(ma_tai_lieu) ON DELETE CASCADE,
            ma_doi_tuong VARCHAR(50) REFERENCES doi_tuong_nguoi_dung(ma_doi_tuong) ON DELETE CASCADE,
            thoi_gian_tao TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
            PRIMARY KEY (ma_tai_lieu, ma_doi_tuong)
        );
        """,
        # 4. Bảng liên kết nhiều-nhiều tai_lieu_chu_de
        """
        CREATE TABLE IF NOT EXISTS tai_lieu_chu_de (
            ma_tai_lieu UUID REFERENCES tai_lieu(ma_tai_lieu) ON DELETE CASCADE,
            ma_chu_de VARCHAR(50) REFERENCES chu_de_tai_lieu(ma_chu_de) ON DELETE CASCADE,
            thoi_gian_tao TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
            PRIMARY KEY (ma_tai_lieu, ma_chu_de)
        );
        """,
        # 5. Các cột mở rộng an toàn
        "ALTER TABLE tai_lieu ADD COLUMN IF NOT EXISTS pham_vi_truy_cap VARCHAR(50) DEFAULT 'CONG_KHAI';",
        "ALTER TABLE phien_hoi_thoai ADD COLUMN IF NOT EXISTS doi_tuong VARCHAR(50) DEFAULT 'KHAC';",
        "ALTER TABLE tin_nhan ADD COLUMN IF NOT EXISTS doi_tuong_nguoi_dung VARCHAR(50);"
    ]

    with dong_co_csdl.connect() as ket_noi:
        # Tạo bảng và cột
        for sql in cau_lenh_tao_bang:
            ket_noi.execute(text(sql))
        ket_noi.commit()
        print(">> Đã hoàn thành cấu trúc bảng & cột mở rộng.")

        # Seed dữ liệu 7 nhóm đối tượng
        for ma, ten, mo_ta, thu_tu in DANH_SACH_DOI_TUONG:
            ket_noi.execute(
                text("""
                INSERT INTO doi_tuong_nguoi_dung (ma_doi_tuong, ten_doi_tuong, mo_ta, thu_tu_hien_thi)
                VALUES (:ma, :ten, :mo_ta, :thu_tu)
                ON CONFLICT (ma_doi_tuong) DO UPDATE
                SET ten_doi_tuong = EXCLUDED.ten_doi_tuong,
                    mo_ta = EXCLUDED.mo_ta,
                    thu_tu_hien_thi = EXCLUDED.thu_tu_hien_thi;
                """),
                {"ma": ma, "ten": ten, "mo_ta": mo_ta, "thu_tu": thu_tu}
            )
        ket_noi.commit()
        print(">> Đã seed/cập nhật 7 nhóm đối tượng người dùng.")

        # Seed dữ liệu 8 nhóm chủ đề
        for ma, ten, mo_ta, thu_tu in DANH_SACH_CHU_DE:
            ket_noi.execute(
                text("""
                INSERT INTO chu_de_tai_lieu (ma_chu_de, ten_chu_de, mo_ta, thu_tu_hien_thi)
                VALUES (:ma, :ten, :mo_ta, :thu_tu)
                ON CONFLICT (ma_chu_de) DO UPDATE
                SET ten_chu_de = EXCLUDED.ten_chu_de,
                    mo_ta = EXCLUDED.mo_ta,
                    thu_tu_hien_thi = EXCLUDED.thu_tu_hien_thi;
                """),
                {"ma": ma, "ten": ten, "mo_ta": mo_ta, "thu_tu": thu_tu}
            )
        ket_noi.commit()
        print(">> Đã seed/cập nhật 8 nhóm chủ đề tài liệu.")

        # Gán nhãn chủ đề và đối tượng mặc định cho các tài liệu hiện có trong CSDL
        # Tài liệu quy chế đào tạo tín chỉ -> QUY_CHE & DAO_TAO -> SINH_VIEN, GIANG_VIEN, CAN_BO, THI_SINH
        ket_noi.execute(text("""
            INSERT INTO tai_lieu_doi_tuong (ma_tai_lieu, ma_doi_tuong)
            SELECT tl.ma_tai_lieu, dt.ma_doi_tuong
            FROM tai_lieu tl
            CROSS JOIN (VALUES ('SINH_VIEN'), ('GIANG_VIEN'), ('CAN_BO'), ('THI_SINH'), ('HOC_SINH_THPT'), ('PHU_HUYNH'), ('KHAC')) AS dt(ma_doi_tuong)
            WHERE tl.tieu_de ILIKE '%dao tao%' OR tl.tieu_de ILIKE '%quy dinh%'
            ON CONFLICT DO NOTHING;
        """))

        ket_noi.execute(text("""
            INSERT INTO tai_lieu_chu_de (ma_tai_lieu, ma_chu_de)
            SELECT tl.ma_tai_lieu, 'QUY_CHE'
            FROM tai_lieu tl
            WHERE tl.tieu_de ILIKE '%dao tao%' OR tl.tieu_de ILIKE '%quy dinh%'
            ON CONFLICT DO NOTHING;
        """))

        # Tài liệu học phí -> HOC_PHI_HOC_BONG -> SINH_VIEN, PHU_HUYNH, THI_SINH
        ket_noi.execute(text("""
            INSERT INTO tai_lieu_doi_tuong (ma_tai_lieu, ma_doi_tuong)
            SELECT tl.ma_tai_lieu, dt.ma_doi_tuong
            FROM tai_lieu tl
            CROSS JOIN (VALUES ('SINH_VIEN'), ('PHU_HUYNH'), ('THI_SINH')) AS dt(ma_doi_tuong)
            WHERE tl.tieu_de ILIKE '%hoc phi%'
            ON CONFLICT DO NOTHING;
        """))

        ket_noi.execute(text("""
            INSERT INTO tai_lieu_chu_de (ma_tai_lieu, ma_chu_de)
            SELECT tl.ma_tai_lieu, 'HOC_PHI_HOC_BONG'
            FROM tai_lieu tl
            WHERE tl.tieu_de ILIKE '%hoc phi%'
            ON CONFLICT DO NOTHING;
        """))

        ket_noi.commit()
        print(">> Đã phân loại đối tượng và chủ đề mặc định cho các tài liệu hiện có.")

    print(">> [HOÀN TẤT] Nâng cấp CSDL thành công 100% không mất dữ liệu.")


if __name__ == "__main__":
    thuc_thi_nang_cap_csdl()
