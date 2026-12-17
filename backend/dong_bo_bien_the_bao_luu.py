# -*- coding: utf-8 -*-
import json
import csv
import uuid
from ung_dung.co_so_du_lieu.ket_noi import lay_phien_csdl
from ung_dung.mo_hinh.csdl import KhoHoiDap, BienTheCauHoi

def dong_bo():
    db = next(lay_phien_csdl())
    qa = db.query(KhoHoiDap).filter(KhoHoiDap.cau_hoi.like('Điều kiện để sinh viên được xin nghỉ học tạm thời%')).first()
    if not qa:
        print("Khong tim thay QA!")
        return

    cac_bien_the_moi = [
        "Thủ tục đăng ký bảo lưu kết quả học tập của sinh viên UTT",
        "thu tuc dang ky bao luu ket qua hoc tap cua sinh vien utt",
        "Thủ tục xin bảo lưu kết quả học tập tại UTT",
        "Quy trình xin nghỉ học tạm thời và bảo lưu kết quả học tập"
    ]
    for bt in cac_bien_the_moi:
        ton_tai = db.query(BienTheCauHoi).filter(
            BienTheCauHoi.qa_id == qa.ma_qa,
            BienTheCauHoi.cau_hoi_bien_the == bt
        ).first()
        if not ton_tai:
            db.add(BienTheCauHoi(ma_bien_the=uuid.uuid4(), qa_id=qa.ma_qa, cau_hoi_bien_the=bt))
    db.commit()
    print("SUCCESS: Da them bien the vao CSDL PostgreSQL cho QA:", qa.ma_qa)

    # Dong bo file JSON
    with open("du_lieu/kho_hoi_dap.json", "r", encoding="utf-8") as f:
        data = json.load(f)

    for item in data.get("danh_sach_qa", []):
        if str(item["ma_qa"]) == str(qa.ma_qa):
            for bt in cac_bien_the_moi:
                if bt not in item["cac_bien_the"]:
                    item["cac_bien_the"].append(bt)

    with open("du_lieu/kho_hoi_dap.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print("SUCCESS: Da cap nhat du_lieu/kho_hoi_dap.json")

    # Dong bo file CSV
    with open("du_lieu/kho_hoi_dap.csv", "w", encoding="utf-8-sig", newline="") as f:
        truong_csv = [
            "stt", "ma_qa", "cau_hoi", "cau_tra_loi", "dieu_khoan", "so_trang",
            "so_hieu_van_ban", "ten_van_ban", "url_nguon", "cac_bien_the",
            "doi_tuong", "chu_de", "pham_vi_truy_cap", "trang_thai_xac_minh",
            "trang_thai_hieu_luc", "la_du_lieu_thu_nghiem"
        ]
        writer = csv.DictWriter(f, fieldnames=truong_csv, quoting=csv.QUOTE_ALL)
        writer.writeheader()
        for row in data["danh_sach_qa"]:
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
    print("SUCCESS: Da cap nhat du_lieu/kho_hoi_dap.csv")

if __name__ == "__main__":
    dong_bo()
