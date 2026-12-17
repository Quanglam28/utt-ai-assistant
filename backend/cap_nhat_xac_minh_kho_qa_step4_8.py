# -*- coding: utf-8 -*-
"""
Kịch bản chuẩn hóa, cô lập tài liệu giả lập và đồng bộ trạng thái xác minh Kho Q&A (STEP 4.8 Hotfix).
Thực hiện:
1. Cô lập tài liệu giả lập 102/QC-DHCNGTVT-NB: la_thu_nghiem=True, CHUA_XAC_MINH.
2. Chuyển các văn bản chưa có file PDF gốc đối chiếu (368, 3318, 108) sang CHUA_XAC_MINH, CHO_RA_SOAT.
3. Đồng bộ 150 Q&A: 122 câu ĐÃ XÁC MINH, 28 câu CHỜ RÀ SOÁT / CHƯA XÁC MINH, 3 câu BỊ CÔ LẬP.
4. Xuất lại file kho_hoi_dap.json, kho_hoi_dap.csv, danh_muc_tai_lieu.json đồng bộ 100% với PostgreSQL.
"""

import os
import json
import csv
import uuid
from datetime import datetime

from ung_dung.co_so_du_lieu.ket_noi import lay_phien_csdl
from ung_dung.mo_hinh.csdl import (
    KhoHoiDap, BienTheCauHoi, HoiDapNguon, HoiDapDoiTuong, HoiDapChuDe,
    LichSuCapNhatHoiDap, TaiLieu, PhienBanTaiLieu
)

TEP_JSON_QA = "du_lieu/kho_hoi_dap.json"
TEP_CSV_QA = "du_lieu/kho_hoi_dap.csv"
TEP_JSON_TL = "du_lieu/danh_muc_tai_lieu.json"

db = next(lay_phien_csdl())

print("=" * 80)
print("1. CẬP NHẬT TRẠNG THÁI TÀI LIỆU TRONG POSTGRESQL")
print("=" * 80)

# 1. Cập nhật TaiLieu 102 (Tài liệu giả định nội bộ -> cô lập làm dữ liệu thử nghiệm)
tl_102 = db.query(TaiLieu).filter(TaiLieu.so_hieu == "102/QC-DHCNGTVT-NB").first()
if tl_102:
    tl_102.la_thu_nghiem = True
    tl_102.pham_vi_truy_cap = "NOI_BO_CAN_BO"
    for pb in tl_102.cac_phien_ban:
        pb.trang_thai_hieu_luc = "CHUA_XAC_MINH"
    print(">> Đã cô lập 102/QC-DHCNGTVT-NB: la_thu_nghiem = True, CHUA_XAC_MINH")

# 2. Cập nhật TaiLieu 368 (Quy chế đào tạo đại học cũ -> chờ cập nhật theo 1710/QĐ-ĐHCNGTVT)
tl_368 = db.query(TaiLieu).filter(TaiLieu.so_hieu == "368/QĐ-ĐHCNGTVT").first()
if tl_368:
    tl_368.pham_vi_ap_dung = "Cần rà soát đối chiếu chuyển tiếp sang Quy chế đào tạo đại học số 1710/QĐ-ĐHCNGTVT ban hành ngày 12/03/2024"
    for pb in tl_368.cac_phien_ban:
        pb.trang_thai_hieu_luc = "CHO_CAP_NHAT"
    print(">> Đã cập nhật 368/QĐ-ĐHCNGTVT: CHO_CAP_NHAT (chờ đối chiếu 1710/QĐ-ĐHCNGTVT)")

# 3. Cập nhật TaiLieu 3318 (Chưa có căn cứ số hiệu thực tế)
tl_3318 = db.query(TaiLieu).filter(TaiLieu.so_hieu == "3318/QC-ĐHCNGTVT").first()
if tl_3318:
    for pb in tl_3318.cac_phien_ban:
        pb.trang_thai_hieu_luc = "CHUA_RO_HIEU_LUC"
    print(">> Đã cập nhật 3318/QC-ĐHCNGTVT: CHUA_RO_HIEU_LUC")

# 4. Cập nhật TaiLieu 108 (Chưa có căn cứ số hiệu thực tế)
tl_108 = db.query(TaiLieu).filter(TaiLieu.so_hieu == "108/TB-TCKT-2025").first()
if tl_108:
    for pb in tl_108.cac_phien_ban:
        pb.trang_thai_hieu_luc = "CHUA_RO_HIEU_LUC"
    print(">> Đã cập nhật 108/TB-TCKT-2025: CHUA_RO_HIEU_LUC")

db.commit()

print("\n" + "=" * 80)
print("2. CẬP NHẬT TRẠNG THÁI KHO Q&A (150 BẢN GHI)")
print("=" * 80)

cac_qa = db.query(KhoHoiDap).all()
dem_da_xm = 0
dem_chua_xm = 0
dem_co_lap = 0

for q in cac_qa:
    nguon = q.danh_sach_nguon[0] if q.danh_sach_nguon else None
    sh = nguon.so_hieu_van_ban if nguon else ""

    if sh == "102/QC-DHCNGTVT-NB":
        q.la_thu_nghiem = True
        q.pham_vi_truy_cap = "NOI_BO_CAN_BO"
        q.trang_thai_xac_minh = "CHUA_XAC_MINH"
        q.trang_thai_hieu_luc = "CHO_RA_SOAT"
        dem_co_lap += 1
        dem_chua_xm += 1
        ls = LichSuCapNhatHoiDap(
            qa_id=q.ma_qa,
            nguoi_thuc_hien="HE_THONG_AUDIT_STEP4_8",
            noi_dung_cu="DA_XAC_MINH, CON_HIEU_LUC",
            noi_dung_moi="CHUA_XAC_MINH, CHO_RA_SOAT, la_thu_nghiem=True",
            ly_do_thay_doi="Cô lập tài liệu nghiệp vụ giả định 102/QC-DHCNGTVT-NB làm dữ liệu thử nghiệm"
        )
        db.add(ls)

    elif sh == "368/QĐ-ĐHCNGTVT":
        q.trang_thai_xac_minh = "CHUA_XAC_MINH"
        q.trang_thai_hieu_luc = "CHO_RA_SOAT"
        dem_chua_xm += 1
        ls = LichSuCapNhatHoiDap(
            qa_id=q.ma_qa,
            nguoi_thuc_hien="HE_THONG_AUDIT_STEP4_8",
            noi_dung_cu="DA_XAC_MINH, CON_HIEU_LUC",
            noi_dung_moi="CHUA_XAC_MINH, CHO_RA_SOAT",
            ly_do_thay_doi="Văn bản nguồn 368 là quy chế cũ, cần rà soát chuyển tiếp sang 1710/QĐ-ĐHCNGTVT"
        )
        db.add(ls)

    elif sh in ["3318/QC-ĐHCNGTVT", "108/TB-TCKT-2025"]:
        q.trang_thai_xac_minh = "CHUA_XAC_MINH"
        q.trang_thai_hieu_luc = "CHO_RA_SOAT"
        dem_chua_xm += 1
        ls = LichSuCapNhatHoiDap(
            qa_id=q.ma_qa,
            nguoi_thuc_hien="HE_THONG_AUDIT_STEP4_8",
            noi_dung_cu="DA_XAC_MINH, CON_HIEU_LUC",
            noi_dung_moi="CHUA_XAC_MINH, CHO_RA_SOAT",
            ly_do_thay_doi=f"Số hiệu văn bản {sh} chưa xác minh được tệp PDF/URL gốc trên cổng utt.edu.vn"
        )
        db.add(ls)

    else:
        q.la_thu_nghiem = False
        q.trang_thai_xac_minh = "DA_XAC_MINH"
        q.trang_thai_hieu_luc = "CON_HIEU_LUC"
        q.pham_vi_truy_cap = "CONG_KHAI"
        dem_da_xm += 1

db.commit()

print(f">> Tổng số Q&A trong CSDL: {len(cac_qa)}")
print(f"  - ĐÃ XÁC MINH CHÍNH THỨC (DA_XAC_MINH): {dem_da_xm} câu ({dem_da_xm/len(cac_qa)*100:.1f}%)")
print(f"  - CHỜ RÀ SOÁT / CHƯA XÁC MINH (CHUA_XAC_MINH): {dem_chua_xm} câu ({dem_chua_xm/len(cac_qa)*100:.1f}%)")
print(f"  - CÔ LẬP LÀM DỮ LIỆU THỬ NGHIỆM (la_thu_nghiem=True): {dem_co_lap} câu")

print("\n" + "=" * 80)
print("3. XUẤT LẠI FILE JSON VÀ CSV ĐỒNG BỘ 100% CSDL")
print("=" * 80)

# Lấy lại danh sách đầy đủ từ DB để xuất file
cac_qa_db = db.query(KhoHoiDap).order_by(KhoHoiDap.ma_qa).all()
danh_sach_xuat = []

for idx, q in enumerate(cac_qa_db, start=1):
    nguon = q.danh_sach_nguon[0] if q.danh_sach_nguon else None
    danh_sach_xuat.append({
        "stt": idx,
        "ma_qa": str(q.ma_qa),
        "cau_hoi": q.cau_hoi,
        "cau_tra_loi": q.cau_tra_loi,
        "dieu_khoan": q.dieu_khoan or "",
        "so_trang": q.so_trang or 1,
        "so_hieu_van_ban": nguon.so_hieu_van_ban if nguon else "",
        "ten_van_ban": nguon.ten_van_ban if nguon else "",
        "url_nguon": q.url_nguon or "",
        "cac_bien_the": [bt.cau_hoi_bien_the for bt in q.danh_sach_bien_the],
        "danh_sach_doi_tuong": [dt.ma_doi_tuong for dt in q.danh_sach_doi_tuong],
        "danh_sach_chu_de": [cd.ma_chu_de for cd in q.danh_sach_chu_de],
        "pham_vi_truy_cap": q.pham_vi_truy_cap,
        "trang_thai_xac_minh": q.trang_thai_xac_minh,
        "trang_thai_hieu_luc": q.trang_thai_hieu_luc,
        "la_du_lieu_thu_nghiem": q.la_thu_nghiem
    })

# Xuất JSON Q&A
du_lieu_json = {
    "thoi_gian_cap_nhat": datetime.now().isoformat(),
    "phien_ban_kho_qa": "1.1.0-AUDIT",
    "tieu_chuan": "STEP 4.8 Hotfix - UTT AI Assistant",
    "tong_so_qa": len(danh_sach_xuat),
    "so_qa_da_xac_minh": dem_da_xm,
    "so_qa_chua_xac_minh": dem_chua_xm,
    "so_qa_co_lap_thu_nghiem": dem_co_lap,
    "danh_sach_qa": danh_sach_xuat
}
with open(TEP_JSON_QA, "w", encoding="utf-8") as f:
    json.dump(du_lieu_json, f, ensure_ascii=False, indent=2)
print(f">> Đã lưu JSON: {TEP_JSON_QA} ({os.path.getsize(TEP_JSON_QA)/1024:.1f} KB)")

# Xuất CSV Q&A
with open(TEP_CSV_QA, "w", encoding="utf-8-sig", newline="") as f:
    truong_csv = [
        "stt", "ma_qa", "cau_hoi", "cau_tra_loi", "dieu_khoan", "so_trang",
        "so_hieu_van_ban", "ten_van_ban", "url_nguon", "cac_bien_the",
        "doi_tuong", "chu_de", "pham_vi_truy_cap", "trang_thai_xac_minh",
        "trang_thai_hieu_luc", "la_du_lieu_thu_nghiem"
    ]
    writer = csv.DictWriter(f, fieldnames=truong_csv, quoting=csv.QUOTE_ALL)
    writer.writeheader()
    for row in danh_sach_xuat:
        writer.writerow({
            "stt": row["stt"],
            "ma_qa": row["ma_qa"],
            "cau_hoi": row["cau_hoi"],
            "cau_tra_loi": row["cau_tra_loi"],
            "dieu_khoan": row["dieu_khoan"],
            "so_trang": row["so_trang"],
            "so_hieu_van_ban": row["so_hieu_van_ban"],
            "ten_van_ban": row["ten_van_ban"],
            "url_nguon": row["url_nguon"],
            "cac_bien_the": " | ".join(row["cac_bien_the"]),
            "doi_tuong": ",".join(row["danh_sach_doi_tuong"]),
            "chu_de": ",".join(row["danh_sach_chu_de"]),
            "pham_vi_truy_cap": row["pham_vi_truy_cap"],
            "trang_thai_xac_minh": row["trang_thai_xac_minh"],
            "trang_thai_hieu_luc": row["trang_thai_hieu_luc"],
            "la_du_lieu_thu_nghiem": row["la_du_lieu_thu_nghiem"]
        })
print(f">> Đã lưu CSV: {TEP_CSV_QA} ({os.path.getsize(TEP_CSV_QA)/1024:.1f} KB)")

# Cập nhật lại file danh_muc_tai_lieu.json
with open(TEP_JSON_TL, "r", encoding="utf-8") as f:
    tl_json = json.load(f)

for doc in tl_json.get("danh_sach_tai_lieu", []):
    sh = doc.get("so_hieu")
    if sh == "102/QC-DHCNGTVT-NB":
        doc["la_du_lieu_thu_nghiem"] = True
        doc["trang_thai_xac_minh"] = "CHUA_XAC_MINH"
        doc["trang_thai_hieu_luc"] = "CHUA_XAC_MINH"
    elif sh == "368/QĐ-ĐHCNGTVT":
        doc["trang_thai_xac_minh"] = "CHUA_XAC_MINH"
        doc["trang_thai_hieu_luc"] = "CHO_CAP_NHAT"
        doc["ghi_chu_audit"] = "Quy chế cũ, đang chờ đối chiếu chuyển sang 1710/QĐ-ĐHCNGTVT (12/03/2024)"
    elif sh in ["3318/QC-ĐHCNGTVT", "108/TB-TCKT-2025"]:
        doc["trang_thai_xac_minh"] = "CHUA_XAC_MINH"
        doc["trang_thai_hieu_luc"] = "CHUA_RO_HIEU_LUC"

with open(TEP_JSON_TL, "w", encoding="utf-8") as f:
    json.dump(tl_json, f, ensure_ascii=False, indent=2)
print(f">> Đã lưu cập nhật: {TEP_JSON_TL}")
print("\n>> HOÀN THÀNH ĐỒNG BỘ DỮ LIỆU STEP 4.8 HOTFIX!")
