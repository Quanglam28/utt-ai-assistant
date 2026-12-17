# -*- coding: utf-8 -*-
from ung_dung.quan_ly_phien_ban.dong_bo_chi_muc import lay_quan_ly_dong_bo
from ung_dung.co_so_du_lieu.ket_noi import lay_phien_csdl

db = next(lay_phien_csdl())
quan_ly = lay_quan_ly_dong_bo()

test_questions = [
    "Nội quy ra vào cơ quan của UTT được quy định trong quyết định số hiệu bao nhiêu?",
    "Quyết định thành lập Khoa Công nghệ thông tin của UTT mang số hiệu bao nhiêu?",
    "Quy định hoạt động Khoa học và Công nghệ UTT ban hành theo quyết định số hiệu nào?",
    "Quy chế đào tạo đại học chính thức hiện hành của UTT được ban hành theo quyết định nào?"
]

for q in test_questions:
    res = quan_ly.tim_kiem(cau_hoi=q, top_k=3, chi_lay_da_xac_minh=True, db=db)
    print("=== CAU HOI:", q)
    for r in res[:2]:
        sh = r.get("so_hieu")
        td = r.get("tieu_de")
        d = r.get("diem_so")
        print(f"   SoHieu: {sh} | TieuDe: {td} | Diem: {d}")
