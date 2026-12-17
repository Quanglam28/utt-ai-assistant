# -*- coding: utf-8 -*-
"""
Script chuẩn hóa metadata header cho toàn bộ các đoạn văn bản trong bảng doan_tai_lieu:
Mỗi đoạn văn bản bắt buộc phải có thông tin:
[Số hiệu: {so_hieu} - Tên văn bản: {tieu_de} - Trang: {so_trang}]
ở đầu nội dung.
Giúp BM25 và Vector FAISS luôn định danh chính xác số hiệu văn bản và tiêu đề văn bản khi truy vấn.
"""

from ung_dung.co_so_du_lieu.ket_noi import lay_phien_csdl
from ung_dung.mo_hinh.csdl import TaiLieu, PhienBanTaiLieu, DoanTaiLieu
from ung_dung.quan_ly_phien_ban.dong_bo_chi_muc import lay_quan_ly_dong_bo

def chuan_hoa_headers():
    db = next(lay_phien_csdl())
    doans = db.query(DoanTaiLieu).all()
    print(f"Tổng số đoạn trong CSDL: {len(doans)}")

    cap_nhat_count = 0
    for d in doans:
        pb = d.phien_ban
        if not pb:
            continue
        tl = pb.tai_lieu
        if not tl:
            continue

        header_prefix = f"[{tl.so_hieu} - {tl.tieu_de} - Trang {d.so_trang or 1}]\n"
        
        # Nếu chưa có header tiền tố chứa số hiệu
        if tl.so_hieu not in d.noi_dung[:150]:
            d.noi_dung = header_prefix + d.noi_dung
            d.so_luong_token = len(d.noi_dung.split())
            cap_nhat_count += 1

    db.commit()
    print(f"SUCCESS: Đã chuẩn hóa header cho {cap_nhat_count} đoạn tài liệu.")

    # Đồng bộ lại toàn bộ BM25 & FAISS
    quan_ly = lay_quan_ly_dong_bo()
    quan_ly.dong_bo_toan_bo(db, chi_lay_da_xac_minh=True)
    print("SUCCESS: Đã đồng bộ lại toàn bộ BM25 & FAISS.")

if __name__ == "__main__":
    chuan_hoa_headers()
