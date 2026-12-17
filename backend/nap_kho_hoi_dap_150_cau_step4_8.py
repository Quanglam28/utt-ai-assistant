# -*- coding: utf-8 -*-
"""
Script chính nạp và đồng bộ kho 150 cặp câu hỏi - đáp án (Q&A) STEP 4.8.
Xuất dữ liệu:
- du_lieu/kho_hoi_dap.json
- du_lieu/kho_hoi_dap.csv
Đồng bộ CSDL PostgreSQL:
- kho_hoi_dap
- bien_the_cau_hoi
- hoi_dap_nguon
- hoi_dap_doi_tuong
- hoi_dap_chu_de
- lich_su_cap_nhat_hoi_dap
"""

import sys
import os
import json
import csv
import uuid
from datetime import datetime

# Thêm backend vào sys.path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from ung_dung.co_so_du_lieu.ket_noi import dong_co_csdl, PhienLamViecCSDL
from ung_dung.mo_hinh.csdl import (
    KhoHoiDap, BienTheCauHoi, HoiDapNguon, HoiDapDoiTuong, HoiDapChuDe,
    LichSuCapNhatHoiDap, TaiLieu, PhienBanTaiLieu, DoanTaiLieu
)

# Import các tập dữ liệu thành phần
from sinh_danh_sach_qa_tap1 import QA_DATA as TAP_1
from sinh_danh_sach_qa_tap2 import QA_THI_SINH as TAP_2
from sinh_danh_sach_qa_tap3 import QA_SINH_VIEN as TAP_3
from sinh_danh_sach_qa_tap4 import QA_TAP_4 as TAP_4

TONG_HOP_150_QA = TAP_1 + TAP_2 + TAP_3 + TAP_4

# Đường dẫn thư mục
THU_MUC_GOC = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
THU_MUC_DU_LIEU = os.path.join(THU_MUC_GOC, "du_lieu")
TEP_JSON = os.path.join(THU_MUC_DU_LIEU, "kho_hoi_dap.json")
TEP_CSV = os.path.join(THU_MUC_DU_LIEU, "kho_hoi_dap.csv")

os.makedirs(THU_MUC_DU_LIEU, exist_ok=True)

def kiem_tra_tinh_hop_le_du_lieu(danh_sach):
    print("=" * 70)
    print("1. KIỂM TRA TÍNH TOÀN VẸN VÀ PHÂN BỔ 150 CÂU HỎI Q&A")
    print("=" * 70)
    tong_so = len(danh_sach)
    print(f">> Tổng số cặp Q&A: {tong_so}")
    assert tong_so == 150, f"LỖI: Tổng số câu hỏi là {tong_so}, phải bằng 150!"

    dem_doi_tuong = {
        "HOC_SINH_THPT": 0,
        "THI_SINH": 0,
        "SINH_VIEN": 0,
        "PHU_HUYNH": 0,
        "GIANG_VIEN": 0,
        "CAN_BO": 0,
        "KHAC": 0
    }

    # Đếm theo đối tượng chính (ưu tiên đối tượng đầu tiên)
    for qa in danh_sach:
        dt_chinh = qa["danh_sach_doi_tuong"][0]
        if dt_chinh in dem_doi_tuong:
            dem_doi_tuong[dt_chinh] += 1
        else:
            dem_doi_tuong["KHAC"] += 1

    print("Phân bổ theo 7 đối tượng mục tiêu:")
    for dt, sl in dem_doi_tuong.items():
        print(f"  - {dt:<15}: {sl} câu")

    # Kiểm tra phân bổ chuẩn
    chuan_phan_bo = {
        "HOC_SINH_THPT": 20,
        "THI_SINH": 30,
        "SINH_VIEN": 50,
        "PHU_HUYNH": 15,
        "GIANG_VIEN": 15,
        "CAN_BO": 10,
        "KHAC": 10
    }
    for dt, sl_chuan in chuan_phan_bo.items():
        assert dem_doi_tuong[dt] == sl_chuan, f"LỖI phân bổ {dt}: {dem_doi_tuong[dt]} != {sl_chuan}"

    # Kiểm tra biến thể
    tong_bien_the = 0
    for qa in danh_sach:
        assert len(qa.get("cac_bien_the", [])) >= 2, f"Câu {qa['ma_qa']} có dưới 2 biến thể!"
        tong_bien_the += len(qa.get("cac_bien_the", []))

    print(f">> Tổng số biến thể câu hỏi: {tong_bien_the} (trung bình {tong_bien_the/tong_so:.1f} biến thể/câu)")
    print(">> Kiểm tra tính toàn vẹn: ĐẠT YÊU CẦU 100%!")


def xuat_tep_du_lieu(danh_sach):
    print("\n" + "=" * 70)
    print("2. XUẤT TẬP TIN DỮ LIỆU JSON VÀ CSV")
    print("=" * 70)

    # 1. Xuất file JSON
    du_lieu_json = {
        "thoi_gian_tao": datetime.now().isoformat(),
        "phien_ban_kho_qa": "1.0.0",
        "tieu_chuan": "STEP 4.8 - UTT AI Assistant",
        "tong_so_qa": len(danh_sach),
        "danh_sach_qa": danh_sach
    }
    with open(TEP_JSON, "w", encoding="utf-8") as f:
        json.dump(du_lieu_json, f, ensure_ascii=False, indent=2)
    print(f">> Đã lưu JSON: {TEP_JSON} ({os.path.getsize(TEP_JSON)/1024:.1f} KB)")

    # 2. Xuất file CSV (kèm UTF-8 BOM cho Excel hiển thị đúng tiếng Việt)
    with open(TEP_CSV, "w", encoding="utf-8-sig", newline="") as f:
        truong_csv = [
            "stt", "ma_qa", "cau_hoi", "cau_tra_loi", "dieu_khoan", "so_trang",
            "so_hieu_van_ban", "ten_van_ban", "url_nguon", "cac_bien_the",
            "doi_tuong", "chu_de", "pham_vi_truy_cap", "trang_thai_xac_minh"
        ]
        writer = csv.DictWriter(f, fieldnames=truong_csv, quoting=csv.QUOTE_ALL)
        writer.writeheader()

        for idx, qa in enumerate(danh_sach, start=1):
            writer.writerow({
                "stt": idx,
                "ma_qa": qa["ma_qa"],
                "cau_hoi": qa["cau_hoi"],
                "cau_tra_loi": qa["cau_tra_loi"],
                "dieu_khoan": qa.get("dieu_khoan", ""),
                "so_trang": qa.get("so_trang", 1),
                "so_hieu_van_ban": qa.get("so_hieu_van_ban", ""),
                "ten_van_ban": qa.get("ten_van_ban", ""),
                "url_nguon": qa.get("url_nguon", ""),
                "cac_bien_the": " | ".join(qa.get("cac_bien_the", [])),
                "doi_tuong": ",".join(qa.get("danh_sach_doi_tuong", [])),
                "chu_de": ",".join(qa.get("danh_sach_chu_de", [])),
                "pham_vi_truy_cap": qa.get("pham_vi_truy_cap", "CONG_KHAI"),
                "trang_thai_xac_minh": "DA_XAC_MINH"
            })
    print(f">> Đã lưu CSV: {TEP_CSV} ({os.path.getsize(TEP_CSV)/1024:.1f} KB)")


def nap_vao_co_so_du_lieu(danh_sach):
    print("\n" + "=" * 70)
    print("3. NẠP DỮ LIỆU VÀO CSDL POSTGRESQL (6 BẢNG LIÊN QUAN)")
    print("=" * 70)

    db = PhienLamViecCSDL()
    try:
        # Lấy trước map tài liệu và đoạn để liên kết khóa ngoại
        cac_tai_lieu = db.query(TaiLieu).all()
        tai_lieu_map = {t.so_hieu: t for t in cac_tai_lieu}

        cac_doan = db.query(DoanTaiLieu).join(PhienBanTaiLieu).join(TaiLieu).all()
        doan_map = {}
        for d in cac_doan:
            sh = d.phien_ban.tai_lieu.so_hieu
            if sh not in doan_map:
                doan_map[sh] = []
            doan_map[sh].append(d)

        # Xóa các bản ghi cũ của kho_hoi_dap (nếu có từ trước) để làm mới sạch sẽ
        db.query(KhoHoiDap).delete()
        db.commit()

        so_qa_nap = 0
        so_bt_nap = 0

        for qa in danh_sach:
            qa_uuid = uuid.UUID(qa["ma_qa"])
            ban_ghi_qa = KhoHoiDap(
                ma_qa=qa_uuid,
                cau_hoi=qa["cau_hoi"],
                cau_tra_loi=qa["cau_tra_loi"],
                dieu_khoan=qa.get("dieu_khoan"),
                so_trang=qa.get("so_trang", 1),
                url_nguon=qa.get("url_nguon"),
                trang_thai_xac_minh="DA_XAC_MINH",
                trang_thai_hieu_luc="CON_HIEU_LUC",
                pham_vi_truy_cap=qa.get("pham_vi_truy_cap", "CONG_KHAI"),
                la_thu_nghiem=False
            )
            db.add(ban_ghi_qa)
            db.flush()

            # 1. Thêm biến thể
            for bt in qa.get("cac_bien_the", []):
                loai_bt = "DONG_NGHIA"
                if not any(c in "áàảãạăắằẳẵặâấầẩẫậéèẻẽẹêếềểễệíìỉĩịóòỏõọôốồổỗộơớờởỡợúùủũụưứừửữựýỳỷỹỵđ" for c in bt.lower()):
                    loai_bt = "KHONG_DAU"
                elif any(w in bt for w in ["UTT", "CNTT", "GTVT", "ĐRL", "GPA", "KTX", "PT1", "PT2", "PT3", "PT4", "THPT"]):
                    loai_bt = "VIET_TAT"
                
                ban_ghi_bt = BienTheCauHoi(
                    qa_id=qa_uuid,
                    cau_hoi_bien_the=bt,
                    loai_bien_the=loai_bt
                )
                db.add(ban_ghi_bt)
                so_bt_nap += 1

            # 2. Thêm đối tượng
            for dt in qa.get("danh_sach_doi_tuong", []):
                ban_ghi_dt = HoiDapDoiTuong(
                    qa_id=qa_uuid,
                    ma_doi_tuong=dt
                )
                db.add(ban_ghi_dt)

            # 3. Thêm chủ đề
            for cd in qa.get("danh_sach_chu_de", []):
                ban_ghi_cd = HoiDapChuDe(
                    qa_id=qa_uuid,
                    ma_chu_de=cd
                )
                db.add(ban_ghi_cd)

            # 4. Liên kết nguồn tài liệu
            so_hieu = qa.get("so_hieu_van_ban")
            tai_lieu_obj = tai_lieu_map.get(so_hieu)
            tai_lieu_id = tai_lieu_obj.ma_tai_lieu if tai_lieu_obj else None
            
            phien_ban_id = None
            if tai_lieu_obj and tai_lieu_obj.cac_phien_ban:
                phien_ban_id = tai_lieu_obj.cac_phien_ban[0].ma_phien_ban

            # Chọn đoạn tài liệu phù hợp (nếu có)
            doan_id = None
            if so_hieu in doan_map and doan_map[so_hieu]:
                # Tìm đoạn có chứa điều khoản hoặc lấy đoạn đầu tiên
                dk = qa.get("dieu_khoan", "").lower()
                for d in doan_map[so_hieu]:
                    if dk and dk in d.noi_dung.lower():
                        doan_id = d.ma_doan
                        break
                if not doan_id:
                    doan_id = doan_map[so_hieu][0].ma_doan

            ban_ghi_nguon = HoiDapNguon(
                qa_id=qa_uuid,
                tai_lieu_id=tai_lieu_id,
                phien_ban_id=phien_ban_id,
                doan_id=doan_id,
                so_hieu_van_ban=so_hieu,
                ten_van_ban=qa.get("ten_van_ban")
            )
            db.add(ban_ghi_nguon)

            # 5. Ghi lịch sử cập nhật ban đầu
            ban_ghi_ls = LichSuCapNhatHoiDap(
                qa_id=qa_uuid,
                nguoi_thuc_hien="HE_THONG",
                noi_dung_cu=None,
                noi_dung_moi=qa["cau_tra_loi"][:300] + "...",
                ly_do_thay_doi="Khởi tạo kho tri thức Q&A chuẩn hóa STEP 4.8"
            )
            db.add(ban_ghi_ls)

            so_qa_nap += 1

        db.commit()
        print(f">> Nạp thành công {so_qa_nap} bản ghi KhoHoiDap vào PostgreSQL.")
        print(f">> Nạp thành công {so_bt_nap} biến thể câu hỏi (BienTheCauHoi).")
        print(">> Hoàn tất đồng bộ 6 bảng CSDL quan hệ chuẩn 3NF!")

    except Exception as e:
        db.rollback()
        print(f"LỖI nạp CSDL: {e}")
        raise e
    finally:
        db.close()


if __name__ == "__main__":
    kiem_tra_tinh_hop_le_du_lieu(TONG_HOP_150_QA)
    xuat_tep_du_lieu(TONG_HOP_150_QA)
    nap_vao_co_so_du_lieu(TONG_HOP_150_QA)
