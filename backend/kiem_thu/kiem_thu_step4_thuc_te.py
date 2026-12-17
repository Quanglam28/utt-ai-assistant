"""
Kịch bản kiểm thử tích hợp thực tế cho STEP 4 - UTT AI Assistant.
Kiểm tra luồng tải lên, trích xuất số trang, lưu trữ PostgreSQL,
lập chỉ mục BM25/FAISS và cơ chế lọc hiệu lực qua API HTTP thực tế.
"""

import os
import sys
import json
import time
import requests

BASE_URL = "http://localhost:8000/api/v1"

def tao_tep_pdf_thu_nghiem(duong_dan_tep: str, ma_dinh_danh: str = ""):
    """Tạo tệp PDF thử nghiệm chuẩn 2 trang không cần thư viện ngoài."""
    header_info = f"(TAI LIEU THU NGHIEM {ma_dinh_danh} - KHONG PHAI VAN BAN CHINH THUC) Tj"
    noi_dung_pdf = f"""%PDF-1.4
1 0 obj
<< /Type /Catalog /Pages 2 0 R >>
endobj
2 0 obj
<< /Type /Pages /Kids [3 0 R 4 0 R] /Count 2 >>
endobj
3 0 obj
<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 7 0 R >> >> /Contents 5 0 R >>
endobj
4 0 obj
<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 7 0 R >> >> /Contents 6 0 R >>
endobj
5 0 obj
<< /Length 260 >>
stream
BT
/F1 14 Tf
50 720 Td
{header_info}
0 -30 Td
(Dieu 1. Pham vi dieu chinh thu nghiem va ap dung he thong.) Tj
0 -25 Td
(Khoan 1. Sinh vien duoc phep tham gia khao sat he thong.) Tj
0 -25 Td
(Khoan 2. Moi thong tin deu co trich dan nguon xac thuc.) Tj
ET
endstream
endobj
6 0 obj
<< /Length 240 >>
stream
BT
/F1 14 Tf
50 720 Td
(Dieu 2. Quy trinh dang ky hoc phan va rut hoc phan.) Tj
0 -30 Td
(Sinh vien rut hoc phan truc tuyen trong 2 tuan dau.) Tj
0 -25 Td
(Hoc phi se duoc hoan tra theo ty le quy dinh nha truong.) Tj
ET
endstream
endobj
7 0 obj
<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>
endobj
xref
0 8
0000000000 65535 f 
0000000009 00000 n 
0000000058 00000 n 
0000000120 00000 n 
0000000234 00000 n 
0000000348 00000 n 
0000000660 00000 n 
0000000952 00000 n 
trailer
<< /Size 8 /Root 1 0 R >>
startxref
1025
%%EOF
""".encode("utf-8")
    os.makedirs(os.path.dirname(duong_dan_tep), exist_ok=True)
    with open(duong_dan_tep, "wb") as f:
        f.write(noi_dung_pdf)
    print(f">> [1/7] Da tao tep PDF thu nghiem tai: {duong_dan_tep}")


def kiem_thu_step4():
    print("=" * 70)
    print("BAT DAU KIEM THU THUC TE GIAI DOAN DAU STEP 4 - UTT AI ASSISTANT")
    print("=" * 70)

    # 1. Kiểm tra kết nối dịch vụ
    print("\n>> [Kiem tra 1] Kiem tra API va ket noi co so du lieu PostgreSQL...")
    r_health = requests.get(f"{BASE_URL}/kiem-tra")
    assert r_health.status_code == 200, f"API kiem-tra that bai: {r_health.text}"
    print(f"   PASS: Backend API san sang (HTTP 200) - Phien ban: {r_health.json()['phien_ban']}")

    r_db = requests.get(f"{BASE_URL}/kiem-tra/co-so-du-lieu")
    assert r_db.status_code == 200, f"API kiem-tra CSDL that bai: {r_db.text}"
    assert r_db.json()["ket_noi_csdl"] is True, "Ket noi CSDL PostgreSQL that bai"
    print(f"   PASS: Ket noi PostgreSQL thanh cong toi may chu: {r_db.json()['may_chu_csdl']}")

    # 2. Tạo tệp PDF thử nghiệm gắn nhãn rõ ràng
    ts = int(time.time())
    tep_thu_nghiem = os.path.abspath(os.path.join(
        os.path.dirname(__file__), "..", "..", "du_lieu", "tai_lieu_da_xu_ly", "thu_nghiem", f"TEST_DOC_QUY_CHE_THU_NGHIEM_{ts}.pdf"
    ))
    tao_tep_pdf_thu_nghiem(tep_thu_nghiem, ma_dinh_danh=str(ts))

    # 3. Nạp tệp PDF qua API multipart
    print("\n>> [Kiem tra 2] Tai tep PDF thu nghiem len Backend qua API /tai-lieu/tai-len...")
    so_hieu_test = f"TEST-QC-{ts}"
    with open(tep_thu_nghiem, "rb") as f_upload:
        payload = {
            "tieu_de": f"Quy dinh thu nghiem he thong tro ly ao UTT (Ban mau {ts})",
            "so_hieu": so_hieu_test,
            "don_vi_ban_hanh": "Ban Kiem thu He thong UTT",
            "nhan_phien_ban": "1.0-TEST",
            "ngay_ban_hanh": "2026-11-16",
            "chien_luoc_chunking": "THEO_DIEU_KHOAN"
        }
        files = {"tep": (f"TEST_DOC_{ts}.pdf", f_upload, "application/pdf")}
        r_upload = requests.post(f"{BASE_URL}/tai-lieu/tai-len", data=payload, files=files)

    assert r_upload.status_code == 201, f"Upload that bai ({r_upload.status_code}): {r_upload.text}"
    kq_upload = r_upload.json()
    ma_phien_ban = kq_upload["ma_phien_ban"]
    print(f"   PASS: Nap tep thanh cong!")
    print(f"   - Ma tai lieu: {kq_upload['ma_tai_lieu']}")
    print(f"   - Ma phien ban: {ma_phien_ban}")
    print(f"   - Tong so trang trich xuat: {kq_upload['tong_so_trang']} (Yeu cau: 2 trang)")
    print(f"   - Tong so doan bam: {kq_upload['tong_so_doan']}")
    print(f"   - Trang thai hieu luc ban dau: {kq_upload['trang_thai_hieu_luc']} (Yeu cau: CHUA_XAC_MINH)")
    assert kq_upload["tong_so_trang"] == 2, "So trang trich xuat khong dung"
    assert kq_upload["trang_thai_hieu_luc"] == "CHUA_XAC_MINH", "Trang thai mac dinh phai la CHUA_XAC_MINH"

    # 4. Kiểm tra chống trùng lặp mã băm SHA-256
    print("\n>> [Kiem tra 3] Kiem tra co che chong trung lap ma bam SHA-256...")
    with open(tep_thu_nghiem, "rb") as f_upload_lap:
        payload_lap = {
            "tieu_de": "Quy dinh thu nghiem trung lap",
            "so_hieu": f"TEST-TRUNG-{int(time.time())}",
            "don_vi_ban_hanh": "Ban Kiem thu",
            "nhan_phien_ban": "1.0",
            "ngay_ban_hanh": "2026-11-16",
            "chien_luoc_chunking": "THEO_DIEU_KHOAN"
        }
        files_lap = {"tep": ("TEST_DOC_QUY_CHE_THU_NGHIEM.pdf", f_upload_lap, "application/pdf")}
        r_upload_lap = requests.post(f"{BASE_URL}/tai-lieu/tai-len", data=payload_lap, files=files_lap)

    assert r_upload_lap.status_code == 400, f"He thong khong bat duoc trung lap SHA-256: {r_upload_lap.status_code}"
    print(f"   PASS: Tu choi tep trung lap ma bam SHA-256 (HTTP 400): {r_upload_lap.json()['detail']}")

    # 5. Kiểm tra tìm kiếm và cơ chế lọc hiệu lực
    print("\n>> [Kiem tra 4] Kiem tra tim kiem truy xuat BM25 / FAISS va co che loc hieu luc...")
    # Khi tài liệu đang ở trạng thái CHUA_XAC_MINH:
    # a. Tìm kiếm với chi_lay_da_xac_minh = True -> Phải trả về rỗng
    payload_tim_xac_minh = {
        "tu_khoa": "rut hoc phan",
        "phuong_thuc": "BM25",
        "so_luong_ket_qua": 5,
        "chi_lay_da_xac_minh": True
    }
    r_tim_1 = requests.post(f"{BASE_URL}/tim-kiem", json=payload_tim_xac_minh)
    assert r_tim_1.status_code == 200
    assert len(r_tim_1.json()) == 0, "Tai lieu CHUA_XAC_MINH bi lot vao ket qua khi chi_lay_da_xac_minh=True"
    print("   PASS: Loc thanh cong: Tai lieu CHUA_XAC_MINH khong xuat hien khi tim kiem nghiem ngat.")

    # b. Tìm kiếm với chi_lay_da_xac_minh = False -> Phải tìm thấy
    payload_tim_tat_ca = {
        "tu_khoa": "rut hoc phan",
        "phuong_thuc": "BM25",
        "so_luong_ket_qua": 5,
        "chi_lay_da_xac_minh": False
    }
    r_tim_2 = requests.post(f"{BASE_URL}/tim-kiem", json=payload_tim_tat_ca)
    assert r_tim_2.status_code == 200
    ket_qua_tim = r_tim_2.json()
    assert len(ket_qua_tim) > 0, "Khong tim thay doan van ban phu hop bang BM25"
    print(f"   PASS: Tim thay {len(ket_qua_tim)} doan bang BM25 (So trang doan: {ket_qua_tim[0].get('so_trang')})")
    assert ket_qua_tim[0].get("so_trang") == 2, "So trang trich dan khong dung voi trang 2 goc"

    # 6. Kiểm tra thẩm định hiệu lực chuyển sang DA_XAC_MINH_HIEU_LUC
    print("\n>> [Kiem tra 5] Tham dinh phap ly: Cap nhat sang DA_XAC_MINH_HIEU_LUC...")
    r_hieu_luc = requests.patch(
        f"{BASE_URL}/tai-lieu/phien-ban/{ma_phien_ban}/hieu-luc",
        params={"trang_thai_moi": "DA_XAC_MINH_HIEU_LUC"}
    )
    assert r_hieu_luc.status_code == 200
    print(f"   PASS: Cap nhat thanh cong sang DA_XAC_MINH_HIEU_LUC")

    # Kiểm tra lại tìm kiếm nghiêm ngặt lúc này phải tìm thấy:
    r_tim_3 = requests.post(f"{BASE_URL}/tim-kiem", json=payload_tim_xac_minh)
    assert r_tim_3.status_code == 200
    assert len(r_tim_3.json()) > 0, "Khong tim thay doan sau khi da xac minh hieu luc"
    print(f"   PASS: Sau khi xac minh, tim kiem nghiem ngat tra ve ket qua chinh xac!")

    # 7. Kiểm tra loại bỏ khi HET_HIEU_LUC
    print("\n>> [Kiem tra 6] Loai bo khoi chi muc khi van ban chuyen sang HET_HIEU_LUC...")
    r_het_hl = requests.patch(
        f"{BASE_URL}/tai-lieu/phien-ban/{ma_phien_ban}/hieu-luc",
        params={"trang_thai_moi": "HET_HIEU_LUC"}
    )
    assert r_het_hl.status_code == 200

    r_tim_4 = requests.post(f"{BASE_URL}/tim-kiem", json=payload_tim_tat_ca)
    assert r_tim_4.status_code == 200
    # Đảm bảo các đoạn của văn bản HET_HIEU_LUC không còn xuất hiện
    cac_so_hieu_con_lai = [m["so_hieu"] for m in r_tim_4.json()]
    assert so_hieu_test not in cac_so_hieu_con_lai, "Van ban HET_HIEU_LUC van con ton tai trong chi muc"
    print("   PASS: Loai bo 100% cac doan cua van ban HET_HIEU_LUC khoi chi muc tim kiem!")

    print("\n" + "=" * 70)
    print("TAT CA CAC KICH BAN KIEM THU STEP 4 TREN CONTAINER DA DAT: 100% PASS!")
    print("=" * 70)


if __name__ == "__main__":
    try:
        kiem_thu_step4()
    except Exception as e:
        print(f"\n[THAT BAI] Loi kiem thu: {e}")
        sys.exit(1)
