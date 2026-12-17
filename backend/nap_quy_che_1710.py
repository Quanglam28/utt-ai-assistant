# -*- coding: utf-8 -*-
"""
Script nạp toàn văn và các đoạn văn bản (chunks) của Quyết định 1710/QĐ-ĐHCNGTVT
vào CSDL PostgreSQL và đồng bộ vào bộ chỉ mục BM25 + FAISS.
"""

import os
import re
import uuid
import pypdf
from datetime import date, datetime
from ung_dung.co_so_du_lieu.ket_noi import lay_phien_csdl
from ung_dung.mo_hinh.csdl import TaiLieu, PhienBanTaiLieu, DoanTaiLieu
from ung_dung.quan_ly_phien_ban.dong_bo_chi_muc import lay_quan_ly_dong_bo

FILE_PDF = "du_lieu/QUYET_DINH_1710_QD_DHCNGTVT.pdf"

def nap_tai_lieu_1710():
    db = next(lay_phien_csdl())
    
    # 1. Kiểm tra tài liệu 1710 đã có chưa
    tl = db.query(TaiLieu).filter(TaiLieu.so_hieu == "1710/QĐ-ĐHCNGTVT").first()
    if not tl:
        tl = TaiLieu(
            ma_tai_lieu=uuid.uuid4(),
            tieu_de="Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ",
            so_hieu="1710/QĐ-ĐHCNGTVT",
            don_vi_ban_hanh="Trường Đại học Công nghệ Giao thông vận tải",
            pham_vi_ap_dung="Áp dụng cho các khóa đào tạo đại học chính quy của UTT từ năm 2024",
            url_nguon="https://utt.edu.vn/vn/daotao/quy-dinh-quy-che/quy-che-dao-tao-trinh-do-dai-hoc-a15936.html",
            ngay_thu_thap=date.today(),
            la_thu_nghiem=False,
            pham_vi_truy_cap="CONG_KHAI"
        )
        db.add(tl)
        db.flush()
        print(f"Da tao TaiLieu: {tl.tieu_de} ({tl.so_hieu})")
    else:
        tl.pham_vi_ap_dung = "Áp dụng cho các khóa đào tạo đại học chính quy của UTT từ năm 2024"
        tl.url_nguon = "https://utt.edu.vn/vn/daotao/quy-dinh-quy-che/quy-che-dao-tao-trinh-do-dai-hoc-a15936.html"
        tl.la_thu_nghiem = False
        tl.pham_vi_truy_cap = "CONG_KHAI"
        db.flush()

    # 2. Tạo phiên bản
    pb = db.query(PhienBanTaiLieu).filter(
        PhienBanTaiLieu.tai_lieu_id == tl.ma_tai_lieu,
        PhienBanTaiLieu.nhan_phien_ban == "1710-2024"
    ).first()
    if not pb:
        pb = PhienBanTaiLieu(
            ma_phien_ban=uuid.uuid4(),
            tai_lieu_id=tl.ma_tai_lieu,
            nhan_phien_ban="1710-2024",
            ngay_ban_hanh=date(2024, 3, 12),
            ngay_hieu_luc=date(2024, 3, 12),
            trang_thai_hieu_luc="DA_XAC_MINH_HIEU_LUC",
            trang_thai_xu_ly="READY",
            ghi_chu="Văn bản gốc ban hành kèm Quyết định 1710/QĐ-ĐHCNGTVT ngày 12/03/2024"
        )
        db.add(pb)
        db.flush()
    else:
        pb.trang_thai_hieu_luc = "DA_XAC_MINH_HIEU_LUC"
        pb.trang_thai_xu_ly = "READY"
        db.flush()

    # 3. Trích xuất PDF và chia đoạn theo Điều
    reader = pypdf.PdfReader(FILE_PDF)
    pages_text = []
    for idx, page in enumerate(reader.pages, start=1):
        pages_text.append((idx, page.extract_text() or ""))

    full_content = ""
    page_map = {}
    for p_num, p_txt in pages_text:
        offset = len(full_content)
        full_content += p_txt + "\n\n"
        page_map[p_num] = (offset, len(full_content))

    pattern = re.compile(r"^(Điều\s+\d+[\.:\s]+[^\n]+)", re.MULTILINE)
    matches = list(pattern.finditer(full_content))
    print(f"Phat hien {len(matches)} vi tri bat dau Dieu trong toan van.")

    # Xóa các đoạn cũ của phiên bản này nếu có
    db.query(DoanTaiLieu).filter(DoanTaiLieu.phien_ban_id == pb.ma_phien_ban).delete()
    db.flush()

    doan_count = 0
    for i, m in enumerate(matches):
        dieu_header = m.group(1).strip()
        start_pos = m.start()
        end_pos = matches[i+1].start() if i+1 < len(matches) else len(full_content)
        dieu_content = full_content[start_pos:end_pos].strip()

        # Xác định số trang của điều này
        trang_dieu = 1
        for p_num, (p_start, p_end) in page_map.items():
            if p_start <= start_pos < p_end:
                trang_dieu = p_num
                break

        # Nếu nội dung quá dài (> 1200 ký tự), chia nhỏ thành các đoạn 600-800 ký tự
        chunk_size = 800
        paragraphs = [p.strip() for p in dieu_content.split("\n\n") if p.strip()]
        
        current_chunk = f"[{tl.so_hieu} - {dieu_header} - Trang {trang_dieu}]\n"
        for para in paragraphs:
            if len(current_chunk) + len(para) > chunk_size and len(current_chunk) > 200:
                so_tu = len(current_chunk.strip().split())
                doan = DoanTaiLieu(
                    ma_doan=uuid.uuid4(),
                    phien_ban_id=pb.ma_phien_ban,
                    thu_tu_doan=doan_count + 1,
                    so_trang=trang_dieu,
                    duong_dan_tieu_de=f"{tl.so_hieu} > {dieu_header[:100]}",
                    noi_dung=current_chunk.strip(),
                    so_luong_token=so_tu
                )
                db.add(doan)
                doan_count += 1
                current_chunk = f"[{tl.so_hieu} - {dieu_header} - Trang {trang_dieu} (tiếp theo)]\n" + para + "\n"
            else:
                current_chunk += para + "\n"

        if current_chunk.strip():
            so_tu = len(current_chunk.strip().split())
            doan = DoanTaiLieu(
                ma_doan=uuid.uuid4(),
                phien_ban_id=pb.ma_phien_ban,
                thu_tu_doan=doan_count + 1,
                so_trang=trang_dieu,
                duong_dan_tieu_de=f"{tl.so_hieu} > {dieu_header[:100]}",
                noi_dung=current_chunk.strip(),
                so_luong_token=so_tu
            )
            db.add(doan)
            doan_count += 1

    db.commit()
    print(f"SUCCESS: Da nap thanh cong {doan_count} doan tai lieu cho Quyết định 1710.")

    # 4. Đồng bộ vào bộ chỉ mục BM25 và FAISS
    quan_ly = lay_quan_ly_dong_bo()
    quan_ly.dong_bo_toan_bo(db, chi_lay_da_xac_minh=True)
    print("SUCCESS: Da dong bo lai bo chi muc RAG.")

if __name__ == "__main__":
    nap_tai_lieu_1710()
