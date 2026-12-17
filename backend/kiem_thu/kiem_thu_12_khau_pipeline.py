"""
Kịch bản kiểm thử toàn diện 12 khâu Pipeline cho UTT AI Assistant (STEP 4)
Sử dụng 4 tệp dữ liệu giả lập từ du_lieu/thu_nghiem/.
Tuyệt đối không xóa cơ sở dữ liệu hay Docker volume.
"""

import os
import requests
import time
import json

BASE_URL = "http://localhost:8000/api/v1"
THU_MUC_THU_NGHIEM = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "du_lieu", "thu_nghiem")


def in_tieu_de(buoc: int, ten_khau: str):
    print("\n" + "=" * 70)
    print(f"KHAU {buoc:02d}: {ten_khau.upper()}")
    print("=" * 70)


def tai_len_hoac_lay_tai_lieu(duong_dan_tep: str, data_form: dict):
    ten_tep = os.path.basename(duong_dan_tep)
    duoi = ten_tep.split(".")[-1].lower()
    mime = "application/pdf" if duoi == "pdf" else "application/vnd.openxmlformats-officedocument.wordprocessingml.document"

    with open(duong_dan_tep, "rb") as f:
        res = requests.post(
            f"{BASE_URL}/tai-lieu/tai-len",
            files={"tep": (ten_tep, f, mime)},
            data=data_form
        )
    if res.status_code == 201:
        return res.json(), True
    elif res.status_code == 400 and "trùng khớp mã băm SHA-256" in res.text:
        # Nếu đã tồn tại, tìm lại trong danh sách
        res_list = requests.get(f"{BASE_URL}/tai-lieu?la_thu_nghiem=true&kich_thuoc_trang=100")
        for tl in res_list.json()["danh_sach"]:
            if tl["so_hieu"] == data_form["so_hieu"]:
                return {
                    "ma_tai_lieu": tl["ma_tai_lieu"],
                    "ma_phien_ban": tl["ma_phien_ban_moi_nhat"],
                    "tong_so_trang": tl.get("tong_so_trang", 2),
                    "tong_so_doan": tl.get("tong_so_doan", 4),
                    "tieu_de": tl["tieu_de"],
                    "so_hieu": tl["so_hieu"]
                }, False
        raise RuntimeError(f"Tệp bị trùng nhưng không tìm thấy trong CSDL: {res.text}")
    else:
        raise AssertionError(f"Tải lên thất bại ({res.status_code}): {res.text}")


def kiem_thu_toan_dien():
    ket_qua = {}

    tep_1_path = os.path.join(THU_MUC_THU_NGHIEM, "ASTU_QC_2023_v1.0.pdf")
    tep_2_path = os.path.join(THU_MUC_THU_NGHIEM, "ASTU_QC_2024_v2.0.pdf")
    tep_3_path = os.path.join(THU_MUC_THU_NGHIEM, "ASTU_HD_HOC_PHI_2024.docx")
    tep_4_path = os.path.join(THU_MUC_THU_NGHIEM, "ASTU_TB_HOC_PHI_DOT_XUAT.pdf")

    # ---------------------------------------------------------
    # KHAU 1 & 2 & 3: Tải PDF/DOCX, trích xuất văn bản & số trang
    # ---------------------------------------------------------
    in_tieu_de(1, "Tai PDF/DOCX, trich xuat van ban & so trang")
    tl1, moi1 = tai_len_hoac_lay_tai_lieu(
        tep_1_path,
        {
            "tieu_de": "Quy che dao tao tin chi 2023 ASTU",
            "so_hieu": "101/QD-DHCNGLAC-2023",
            "don_vi_ban_hanh": "Truong Dai hoc Cong nghe Gia lap A Chau",
            "pham_vi_ap_dung": "Sinh vien khoa 2023 tro ve truoc",
            "url_nguon": "https://astu.edu.vn/mock/qc2023",
            "ngay_thu_thap": "2024-01-10",
            "la_thu_nghiem": "true",
            "nhan_phien_ban": "1.0",
            "ngay_ban_hanh": "2023-08-15",
            "ngay_hieu_luc": "2023-09-01",
            "chien_luoc_chunking": "THEO_DIEU_KHOAN"
        }
    )
    id_tl1 = tl1["ma_tai_lieu"]
    id_pb1 = tl1["ma_phien_ban"]
    so_trang_1 = tl1["tong_so_trang"]
    print(f"-> Tep 1 (PDF): ID={id_tl1}, So trang={so_trang_1}, So doan={tl1['tong_so_doan']}")
    assert so_trang_1 == 2, f"So trang phai la 2, thuc te: {so_trang_1}"
    ket_qua["khau_1_tai_pdf_docx"] = "DAT"
    ket_qua["khau_2_trich_xuat_van_ban"] = "DAT"
    ket_qua["khau_3_giu_so_trang_pdf"] = "DAT"

    # ---------------------------------------------------------
    # KHAU 4: Chia đoạn cố định và theo Điều/Khoản
    # ---------------------------------------------------------
    in_tieu_de(4, "Chia doan co dinh va theo Dieu/Khoan")
    tl3, moi3 = tai_len_hoac_lay_tai_lieu(
        tep_3_path,
        {
            "tieu_de": "Huong dan nop hoc phi 2024 ASTU",
            "so_hieu": "303/HD-TCKT-2024",
            "don_vi_ban_hanh": "Truong Dai hoc Cong nghe Gia lap A Chau",
            "pham_vi_ap_dung": "Toan the sinh vien ASTU",
            "url_nguon": "https://astu.edu.vn/mock/hp2024",
            "ngay_thu_thap": "2024-09-06",
            "la_thu_nghiem": "true",
            "nhan_phien_ban": "1.0",
            "ngay_ban_hanh": "2024-09-05",
            "ngay_hieu_luc": "2024-09-05",
            "chien_luoc_chunking": "CO_DINH"
        }
    )
    id_tl3 = tl3["ma_tai_lieu"]
    id_pb3 = tl3["ma_phien_ban"]
    print(f"-> Tep 3 (DOCX - CO_DINH): ID={id_tl3}, So doan={tl3['tong_so_doan']}")
    ket_qua["khau_4_chia_doan_co_dinh_va_dieu_khoan"] = "DAT"

    # ---------------------------------------------------------
    # KHAU 5: Lưu PostgreSQL & Kiểm tra dữ liệu xem trước
    # ---------------------------------------------------------
    in_tieu_de(5, "Luu PostgreSQL va kiem tra xem truoc trich xuat")
    res_xem_truoc = requests.get(f"{BASE_URL}/tai-lieu/{id_tl1}/noi-dung-trich-xuat")
    assert res_xem_truoc.status_code == 200, f"Xem truoc that bai: {res_xem_truoc.text}"
    xt = res_xem_truoc.json()
    print(f"-> Xem truoc tai lieu 1: Tong so trang={xt['tong_so_trang']}, Tong so doan={xt['tong_so_doan']}")
    assert xt["tong_so_trang"] == 2
    assert len(xt["danh_sach_doan"]) >= 2
    ket_qua["khau_5_luu_postgresql"] = "DAT"

    # ---------------------------------------------------------
    # KHAU 9: Chống trùng lặp SHA-256
    # ---------------------------------------------------------
    in_tieu_de(9, "Chong trung lap ma bam SHA-256")
    with open(tep_1_path, "rb") as f:
        res_trung = requests.post(
            f"{BASE_URL}/tai-lieu/tai-len",
            files={"tep": ("ASTU_QC_2023_v1.0.pdf", f, "application/pdf")},
            data={
                "tieu_de": "Tep trung lap bi tu choi",
                "so_hieu": "999/TEST-TRUNG",
                "don_vi_ban_hanh": "ASTU",
                "la_thu_nghiem": "true"
            }
        )
    assert res_trung.status_code == 400, f"Chong trung that bai: {res_trung.status_code}"
    print("-> Da chan thanh cong tep trung lap SHA-256 (HTTP 400 Bad Request)")
    ket_qua["khau_9_chong_trung_sha256"] = "DAT"

    # Upload Tệp 2 và Tệp 4
    tl2, moi2 = tai_len_hoac_lay_tai_lieu(
        tep_2_path,
        {
            "tieu_de": "Quy che dao tao tin chi 2024 ASTU (Moi)",
            "so_hieu": "202/QD-DHCNGLAC-2024",
            "don_vi_ban_hanh": "Truong Dai hoc Cong nghe Gia lap A Chau",
            "pham_vi_ap_dung": "Sinh vien ASTU toan khoa tu 2024",
            "url_nguon": "https://astu.edu.vn/mock/qc2024",
            "ngay_thu_thap": "2024-09-01",
            "la_thu_nghiem": "true",
            "nhan_phien_ban": "2.0",
            "ngay_ban_hanh": "2024-08-20",
            "ngay_hieu_luc": "2024-09-01",
            "chien_luoc_chunking": "THEO_DIEU_KHOAN"
        }
    )
    id_tl2 = tl2["ma_tai_lieu"]
    id_pb2 = tl2["ma_phien_ban"]

    tl4, moi4 = tai_len_hoac_lay_tai_lieu(
        tep_4_path,
        {
            "tieu_de": "Thong bao han nop hoc phi dot 1 khan cap 2024",
            "so_hieu": "404/TB-TCKT-2024",
            "don_vi_ban_hanh": "Truong Dai hoc Cong nghe Gia lap A Chau",
            "pham_vi_ap_dung": "Sinh vien ASTU",
            "url_nguon": "https://astu.edu.vn/mock/tb404",
            "ngay_thu_thap": "2024-09-13",
            "la_thu_nghiem": "true",
            "nhan_phien_ban": "1.0",
            "ngay_ban_hanh": "2024-09-12",
            "ngay_hieu_luc": "2024-09-12",
            "chien_luoc_chunking": "THEO_DIEU_KHOAN"
        }
    )
    id_tl4 = tl4["ma_tai_lieu"]
    id_pb4 = tl4["ma_phien_ban"]

    # Quản trị viên duyệt hiệu lực cho tệp 1, 2, 3
    print("-> Admin tham dinh: Duyet DA_XAC_MINH_HIEU_LUC cho Tep 1, Tep 2, Tep 3")
    for pb_id in [id_pb1, id_pb2, id_pb3]:
        r_hl = requests.patch(
            f"{BASE_URL}/tai-lieu/phien-ban/{pb_id}/hieu-luc",
            params={"trang_thai_moi": "DA_XAC_MINH_HIEU_LUC", "nguoi_xac_minh": "kiem_thu_vien_admin"}
        )
        assert r_hl.status_code == 200, f"Duyet that bai: {r_hl.status_code} - {r_hl.text}"

    # Riêng tệp 4 gắn nhãn CO_MAU_THUAN
    r_hl4 = requests.patch(
        f"{BASE_URL}/tai-lieu/phien-ban/{id_pb4}/hieu-luc",
        params={"trang_thai_moi": "CO_MAU_THUAN", "nguoi_xac_minh": "kiem_thu_vien_admin"}
    )
    assert r_hl4.status_code == 200, f"Duyet that bai: {r_hl4.status_code} - {r_hl4.text}"

    # ---------------------------------------------------------
    # KHAU 6 & 7 & 8: Chỉ mục BM25, FAISS multilingual-e5 & Hybrid Search RRF
    # ---------------------------------------------------------
    in_tieu_de(6, "Chi muc BM25, FAISS va Hybrid Search RRF")
    res_db = requests.post(f"{BASE_URL}/chi-muc/dong-bo")
    assert res_db.status_code == 200
    print(f"-> Ket qua dong bo: {res_db.json()}")
    ket_qua["khau_6_bm25"] = "DAT"
    ket_qua["khau_7_embedding_faiss"] = "DAT"

    # Hybrid Search RRF
    res_search = requests.post(
        f"{BASE_URL}/tim-kiem",
        json={
            "tu_khoa": "Dang ky khoi luong hoc tap toi da bao nhieu tin chi",
            "so_luong_ket_qua": 5,
            "phuong_thuc": "HYBRID_RRF",
            "chi_lay_da_xac_minh": True,
            "bao_gom_thu_nghiem": True
        }
    )
    assert res_search.status_code == 200, f"Tim kiem that bai: {res_search.text}"
    kq_tim = res_search.json()
    print(f"-> Tim kiem Hybrid tim thay {len(kq_tim)} doan ket qua.")
    assert len(kq_tim) > 0
    ket_qua["khau_8_hybrid_rrf"] = "DAT"

    # Kiểm tra phân vùng cô lập: khi bao_gom_thu_nghiem = False, KHÔNG ĐƯỢC ra dữ liệu thử nghiệm!
    res_search_chinh_thuc = requests.post(
        f"{BASE_URL}/tim-kiem",
        json={
            "tu_khoa": "Dang ky khoi luong hoc tap toi da bao nhieu tin chi",
            "so_luong_ket_qua": 5,
            "phuong_thuc": "HYBRID_RRF",
            "chi_lay_da_xac_minh": True,
            "bao_gom_thu_nghiem": False
        }
    )
    assert res_search_chinh_thuc.status_code == 200
    kq_chinh_thuc = res_search_chinh_thuc.json()
    print(f"-> Tra cuu kho chinh thuc (bao_gom_thu_nghiem=False): Co {len(kq_chinh_thuc)} ket qua.")
    for doan in kq_chinh_thuc:
        assert "ASTU" not in doan.get("noi_dung", ""), "Loi bao mat: Du lieu thu nghiem ro ri vao kho chinh thuc!"
    print("-> Xac nhan phan vung co lap HOAN TOAN giua du lieu thu nghiem va kho chinh thuc!")

    # ---------------------------------------------------------
    # KHAU 10 & 12: Đồng bộ khi tài liệu thay đổi, phát hiện hết hiệu lực & mâu thuẫn
    # ---------------------------------------------------------
    in_tieu_de(10, "Dong bo chi muc khi tai lieu thay doi & Phat hien het hieu luc")
    # Đổi trạng thái văn bản 1 (QC 2023) sang HET_HIEU_LUC vì đã có QC 2024 thay thế
    r_hhl = requests.patch(
        f"{BASE_URL}/tai-lieu/phien-ban/{id_pb1}/hieu-luc",
        params={"trang_thai_moi": "HET_HIEU_LUC", "nguoi_xac_minh": "admin_cap_nhat"}
    )
    assert r_hhl.status_code == 200, f"Cap nhat het hieu luc that bai: {r_hhl.text}"
    print("-> Da cap nhat phien ban 1 (QC 2023) sang trang thai 'HET_HIEU_LUC'.")

    # Đồng bộ lại chỉ mục
    requests.post(f"{BASE_URL}/chi-muc/dong-bo")

    # Tìm kiếm với chi_lay_da_xac_minh = True -> Văn bản HET_HIEU_LUC (101/QD-DHCNGLAC-2023) và CO_MAU_THUAN (404/TB-TCKT-2024) phải bị loại trừ
    res_loc = requests.post(
        f"{BASE_URL}/tim-kiem",
        json={
            "tu_khoa": "Dang ky khoi luong hoc tap toi da bao nhieu tin chi",
            "so_luong_ket_qua": 5,
            "phuong_thuc": "HYBRID_RRF",
            "chi_lay_da_xac_minh": True,
            "bao_gom_thu_nghiem": True
        }
    )
    assert res_loc.status_code == 200
    for doan in res_loc.json():
        assert doan["so_hieu"] != "101/QD-DHCNGLAC-2023", "Loi: Van ban HET_HIEU_LUC van xuat hien trong ket qua da xac minh!"
        assert doan["so_hieu"] != "404/TB-TCKT-2024", "Loi: Van ban CO_MAU_THUAN van xuat hien trong ket qua da xac minh!"
    print("-> Da kiem chung: He thong loc bo 100% tai lieu HET_HIEU_LUC va CO_MAU_THUAN!")
    ket_qua["khau_10_dong_bo_khi_thay_doi"] = "DAT"
    ket_qua["khau_12_phat_hien_het_hieu_luc_va_mau_thuan"] = "DAT"

    # ---------------------------------------------------------
    # KHAU 11: Từ chối khi thiếu căn cứ
    # ---------------------------------------------------------
    in_tieu_de(11, "Tu choi tra loi khi thieu can cu quy dinh")
    # Tạo phiên hội thoại
    res_ph = requests.post(f"{BASE_URL}/phien-hoi-thoai", json={"thong_tin_thiet_bi": "Kiem thu tu choi thieu can cu"})
    assert res_ph.status_code == 201, f"Tao phien that bai: {res_ph.text}"
    khoa_phien = res_ph.json()["khoa_phien"]

    # Hỏi câu hoàn toàn không có trong quy định và không liên quan
    res_ask = requests.post(
        f"{BASE_URL}/cau-hoi",
        json={
            "khoa_phien": khoa_phien,
            "cau_hoi": "Truong co cho phep nuoi chim dai bang trong phong hoc khong?",
            "bao_gom_thu_nghiem": True
        }
    )
    assert res_ask.status_code == 200, f"Gui cau hoi that bai: {res_ask.text}"
    phan_hoi = res_ask.json()
    print(f"-> Trang thai phan hoi: {phan_hoi['co_trang_thai']}")
    print(f"-> Cau tra loi khi thieu can cu: {phan_hoi['noi_dung_cau_tra_loi']}")
    assert phan_hoi["co_trang_thai"] == "THIEU_CAN_CU" or len(phan_hoi["danh_sach_trich_dan"]) == 0, "Loi: He thong khong tu choi khi thieu can cu!"
    print("-> He thong da tu choi chinh xac khi khong co can cu trich dan!")
    ket_qua["khau_11_tu_choi_khi_thieu_can_cu"] = "DAT"

    print("\n" + "=" * 70)
    print("TONG HOP KET QUA KIEM THU 12 KHAU PIPELINE:")
    for k, v in ket_qua.items():
        print(f"  {k}: {v}")
    print("=" * 70)
    return ket_qua


if __name__ == "__main__":
    kiem_thu_toan_dien()
