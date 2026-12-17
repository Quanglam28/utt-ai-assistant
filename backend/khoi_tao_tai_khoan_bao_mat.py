# -*- coding: utf-8 -*-
"""
Khởi tạo danh mục vai trò và tài khoản người dùng mẫu phục vụ xác thực phân quyền STEP 4.8.
"""

from ung_dung.co_so_du_lieu.ket_noi import lay_phien_csdl
from ung_dung.mo_hinh.csdl import NguoiDung, VaiTro, VaiTroNguoiDung
from ung_dung.tien_ich.bao_mat import ma_hoa_mat_khau

db = next(lay_phien_csdl())

# 1. Khởi tạo danh mục vai trò
CAC_VAI_TRO = [
    {"ma": 1, "ten": "QUAN_TRI_VIEN", "mo_ta": "Quản trị viên toàn quyền hệ thống"},
    {"ma": 2, "ten": "CAN_BO_DAO_TAO", "mo_ta": "Cán bộ quản lý học vụ & quy chế"},
    {"ma": 3, "ten": "GIANG_VIEN", "mo_ta": "Giảng viên trường UTT"},
    {"ma": 4, "ten": "SINH_VIEN", "mo_ta": "Sinh viên đang theo học tại UTT"},
]

for vt in CAC_VAI_TRO:
    obj = db.query(VaiTro).filter(VaiTro.ten_vai_tro == vt["ten"]).first()
    if not obj:
        obj = VaiTro(ma_vai_tro=vt["ma"], ten_vai_tro=vt["ten"], mo_ta=vt["mo_ta"])
        db.add(obj)
db.commit()

# 2. Khởi tạo các tài khoản người dùng chuẩn
CAC_TAI_KHOAN = [
    {
        "ten_dang_nhap": "admin",
        "email": "admin@utt.edu.vn",
        "mat_khau": "Admin@UTT2026",
        "ho_va_ten": "Quản trị viên UTT",
        "vai_tro_ten": "QUAN_TRI_VIEN"
    },
    {
        "ten_dang_nhap": "canbo_daotao",
        "email": "canbo.daotao@utt.edu.vn",
        "mat_khau": "CanBo@UTT2026",
        "ho_va_ten": "Nguyễn Văn Cán Bộ",
        "vai_tro_ten": "CAN_BO_DAO_TAO"
    },
    {
        "ten_dang_nhap": "giangvien01",
        "email": "giangvien@utt.edu.vn",
        "mat_khau": "GiangVien@UTT2026",
        "ho_va_ten": "Trần Thị Giảng Viên",
        "vai_tro_ten": "GIANG_VIEN"
    },
    {
        "ten_dang_nhap": "sinhvien01",
        "email": "sinhvien@utt.edu.vn",
        "mat_khau": "SinhVien@UTT2026",
        "ho_va_ten": "Lê Văn Sinh Viên",
        "vai_tro_ten": "SINH_VIEN"
    }
]

for tk in CAC_TAI_KHOAN:
    nd = db.query(NguoiDung).filter(NguoiDung.ten_dang_nhap == tk["ten_dang_nhap"]).first()
    if not nd:
        nd = NguoiDung(
            ten_dang_nhap=tk["ten_dang_nhap"],
            email=tk["email"],
            mat_khau_ma_hoa=ma_hoa_mat_khau(tk["mat_khau"]),
            ho_va_ten=tk["ho_va_ten"],
            dang_hoat_dong=True
        )
        db.add(nd)
        db.flush()

        vt_obj = db.query(VaiTro).filter(VaiTro.ten_vai_tro == tk["vai_tro_ten"]).first()
        if vt_obj:
            vt_nd = VaiTroNguoiDung(ma_nguoi_dung=nd.ma_nguoi_dung, ma_vai_tro=vt_obj.ma_vai_tro)
            db.add(vt_nd)

db.commit()
print(">> Đã khởi tạo thành công 4 tài khoản và vai trò phân quyền chuẩn!")
