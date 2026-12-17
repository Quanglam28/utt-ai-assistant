"""
Script tự động sinh 4 tài liệu giả lập phục vụ kiểm thử STEP 4 UTT AI Assistant.
Cam kết:
1. Ghi rõ "DỮ LIỆU GIẢ LẬP – CHỈ DÙNG KIỂM THỬ" trong từng tài liệu.
2. Không sử dụng tên UTT làm đơn vị ban hành (dùng ASTU - Trường Đại học Công nghệ Giả lập Á Châu).
3. Lưu tách biệt trong du_lieu/thu_nghiem/.
4. Có ít nhất một cặp tài liệu khác phiên bản (ASTU_QC_2023 v1.0 và ASTU_QC_2024 v2.0)
   và một cặp tài liệu mâu thuẫn thời hạn nộp học phí.
"""

import os
from docx import Document

THU_MUC_THU_NGHIEM = os.path.dirname(os.path.abspath(__file__))


def tao_pdf_chuan(duong_dan_tep: str, danh_sach_trang: list[str]):
    """Tạo tệp PDF chuẩn PDF-1.4 nhiều trang thuần Python với bảng xref chuẩn xác 100%."""
    num_pages = len(danh_sach_trang)
    font_id = 3 + 2 * num_pages
    page_ids = [3 + i for i in range(num_pages)]
    stream_ids = [3 + num_pages + i for i in range(num_pages)]
    
    body = []
    body.append(b"%PDF-1.4\n")
    offsets = {}
    
    def write_obj(oid, content_bytes):
        offsets[oid] = sum(len(b) for b in body)
        body.append(f"{oid} 0 obj\n".encode("latin1") + content_bytes + b"\nendobj\n")
    
    # 1: Catalog
    write_obj(1, b"<< /Type /Catalog /Pages 2 0 R >>")
    # 2: Pages
    kids_str = " ".join(f"{pid} 0 R" for pid in page_ids)
    write_obj(2, f"<< /Type /Pages /Kids [{kids_str}] /Count {num_pages} >>".encode("latin1"))
    
    # Page objects
    for i, pid in enumerate(page_ids):
        sid = stream_ids[i]
        write_obj(
            pid,
            f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 {font_id} 0 R >> >> /Contents {sid} 0 R >>".encode("latin1")
        )
        
    # Content Streams
    for i, sid in enumerate(stream_ids):
        lines = danh_sach_trang[i].strip().split("\n")
        ops = ["BT", "/F1 11 Tf", "50 780 Td", "14 TL"]
        first = True
        for line in lines:
            safe = line.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
            safe_ascii = safe.encode("ascii", "replace").decode("ascii")
            if first:
                ops.append(f"({safe_ascii}) Tj")
                first = False
            else:
                ops.append(f"T* ({safe_ascii}) Tj")
        ops.append("ET")
        stream_data = "\n".join(ops).encode("latin1")
        write_obj(sid, f"<< /Length {len(stream_data)} >>\nstream\n".encode("latin1") + stream_data + b"\nendstream")
        
    # Font Object
    write_obj(font_id, b"<< /Type /Font /Subtype /Type1 /Name /F1 /BaseFont /Helvetica >>")
    
    xref_pos = sum(len(b) for b in body)
    total_objs = font_id + 1
    xref_lines = [f"xref\n0 {total_objs}\n0000000000 65535 f \n"]
    for oid in range(1, total_objs):
        off = offsets[oid]
        xref_lines.append(f"{off:010d} 00000 n \n")
    trailer = f"trailer\n<< /Size {total_objs} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n"
    
    full_pdf = b"".join(body) + "".join(xref_lines).encode("latin1") + trailer.encode("latin1")
    os.makedirs(os.path.dirname(duong_dan_tep), exist_ok=True)
    with open(duong_dan_tep, "wb") as f:
        f.write(full_pdf)


def tao_tep_1_qc2023():
    """Tài liệu 1: Quy chế đào tạo ASTU năm 2023 (Phiên bản cũ v1.0)."""
    duong_dan = os.path.join(THU_MUC_THU_NGHIEM, "ASTU_QC_2023_v1.0.pdf")
    trang1 = """[DU LIEU GIA LAP - CHI DUNG KIEM THU STEP 4]
TRUONG DAI HOC CONG NGHE GIA LAP A CHAU (ASTU)
So: 101/QD-DHCNGLAC-2023
QUYET DINH
Ban hanh Quy che dao tao dai hoc he chinh quy theo he thong tin chi nam 2023

Dieu 1. Pham vi dieu chinh va doi tuong ap dung
Quy che nay ap dung doi voi sinh vien he chinh quy tai Truong Dai hoc Cong nghe Gia lap A Chau (ASTU).
Ap dung cho cac khoa tuyen sinh tu nam 2023 tro ve truoc.

Dieu 2. Dang ky khoi luong hoc tap
1. Sinh vien duoc phep dang ky toi da 24 tin chi cho moi hoc ky chinh.
2. Sinh vien co diem CPA tu 3.20 tro len duoc phep dang ky hoc vuot toi da 27 tin chi moi hoc ky.
3. Sinh vien bi canh bao hoc vuot qua so tin chi quy dinh se bi huy ket qua hoc phan vuot."""

    trang2 = """[DU LIEU GIA LAP - CHI DUNG KIEM THU STEP 4]
Dieu 3. Dieu kien xet tot nghiep
1. Sinh vien phai tich luy toi thieu 130 tin chi theo dung chuong trinh dao tao.
2. Diem trung binh tich luy CPA toan khoa dat tu 2.00 tro len.
3. Co chung chi ngoai ngu tuong duong trinh do B1 khung chau Au (CEFR).

Dieu 4. Hieu luc thi hanh
Quyet dinh nay co hieu luc tu ngay 01 thang 09 nam 2023.
[DU LIEU GIA LAP - CHI DUNG KIEM THU STEP 4]"""

    tao_pdf_chuan(duong_dan, [trang1, trang2])
    print(f"-> Da tao: {duong_dan}")


def tao_tep_2_qc2024():
    """Tài liệu 2: Quy chế đào tạo ASTU năm 2024 (Phiên bản mới v2.0 - Bãi bỏ bản 2023)."""
    duong_dan = os.path.join(THU_MUC_THU_NGHIEM, "ASTU_QC_2024_v2.0.pdf")
    trang1 = """[DU LIEU GIA LAP - CHI DUNG KIEM THU STEP 4]
TRUONG DAI HOC CONG NGHE GIA LAP A CHAU (ASTU)
So: 202/QD-DHCNGLAC-2024
QUYET DINH
Ban hanh Quy che dao tao dai hoc he chinh quy nam 2024 (Thay the Quy che 2023)

Dieu 1. Pham vi dieu chinh va thay the van ban cu
Quy che nay ap dung cho toan bo sinh vien he dai hoc chinh quy Truong Dai hoc Cong nghe Gia lap A Chau.
Quyet dinh nay thay the hoan toan Quyet dinh so 101/QD-DHCNGLAC-2023 ngay 15/08/2023.

Dieu 2. Dang ky khoi luong hoc tap moi
1. So tin chi dang ky tieu chuan toi da trong moi hoc ky chinh la 25 tin chi.
2. Sinh vien co diem trung binh tich luy CPA dat tu 3.00 tro len duoc phep dang ky toi da 28 tin chi moi ky.
3. Sinh vien co CPA duoi 2.00 chi duoc phep dang ky toi da 16 tin chi de cai thien diem."""

    trang2 = """[DU LIEU GIA LAP - CHI DUNG KIEM THU STEP 4]
Dieu 3. Chuan dau ra tot nghiep ngoai ngu moi
1. Sinh vien cac khoa tuyen sinh tu nam 2024 phai dat chuan dau ra ngoai ngu B2 (hoac IELTS 5.5 tro len).
2. Tich luy toi thieu 132 tin chi va diem CPA toan khoa dat tu 2.00 tro len.

Dieu 4. Hieu luc thi hanh
Quyet dinh co hieu luc thi hanh ke tu ngay 01 thang 09 nam 2024.
[DU LIEU GIA LAP - CHI DUNG KIEM THU STEP 4]"""

    tao_pdf_chuan(duong_dan, [trang1, trang2])
    print(f"-> Da tao: {duong_dan}")


def tao_tep_3_hoc_phi_docx():
    """Tài liệu 3: Hướng dẫn nộp học phí ASTU 2024 (.docx)."""
    duong_dan = os.path.join(THU_MUC_THU_NGHIEM, "ASTU_HD_HOC_PHI_2024.docx")
    doc = Document()
    doc.add_heading("[DU LIEU GIA LAP - CHI DUNG KIEM THU STEP 4]", level=2)
    doc.add_heading("TRUONG DAI HOC CONG NGHE GIA LAP A CHAU (ASTU)", level=1)
    doc.add_paragraph("So: 303/HD-TCKT-2024 | Ngay ban hanh: 05/09/2024")
    doc.add_heading("HUONG DAN NOP HOC PHI VA CHE DO MIEN GIAM HOC KY I NAM HOC 2024-2025", level=1)
    
    doc.add_heading("Dieu 1. Thoi han va phuong thuc nop hoc phi", level=2)
    doc.add_paragraph(
        "Sinh vien phai hoan thanh dong hoc phi hoc ky I truoc tuan thu 5 cua hoc ky "
        "(han chot ngay 15 thang 10 nam 2024). Sau thoi han tren, sinh vien chua nop hoc phi se bi cam thi ket thuc hoc phan."
    )
    
    doc.add_heading("Dieu 2. Chinh sach mien giam hoc phi", level=2)
    doc.add_paragraph(
        "1. Mien 100% hoc phi doi voi sinh vien thuoc dien ho ngheo co xac nhan cua chinh quyen dia phuong.\n"
        "2. Giam 50% hoc phi doi voi sinh vien thuoc dien ho can ngheo.\n"
        "3. Ho so mien giam nop tai Phong Tai chinh Ke toan truoc ngay 25 thang 09 nam 2024."
    )
    doc.add_paragraph("[DU LIEU GIA LAP - CHI DUNG KIEM THU STEP 4]")
    doc.save(duong_dan)
    print(f"-> Da tao: {duong_dan}")


def tao_tep_4_mau_thuan_pdf():
    """Tài liệu 4: Thông báo nộp học phí khẩn cấp (Mâu thuẫn hạn nộp với Hướng dẫn 303)."""
    duong_dan = os.path.join(THU_MUC_THU_NGHIEM, "ASTU_TB_HOC_PHI_DOT_XUAT.pdf")
    trang1 = """[DU LIEU GIA LAP - CHI DUNG KIEM THU STEP 4]
TRUONG DAI HOC CONG NGHE GIA LAP A CHAU (ASTU)
So: 404/TB-TCKT-2024 | Ngay ban hanh: 12/09/2024
THONG BAO
Ve viec dieu chinh rut ngan han nop hoc phi dot 1 nam hoc 2024-2025

Dieu 1. Dieu chinh thoi han nop hoc phi khan cap
Do yeu cau kiem toan quyet toan tai chinh dot xuat, Nha truong thong bao:
Han chot nop hoc phi hoc ky I duoc rut ngan truoc tuan thu 3 (han chot ngay 30 thang 09 nam 2024).
Quy dinh nay mau thuan truc tiep voi thoi han tuan thu 5 (15 thang 10) tai Huong dan 303/HD-TCKT-2024.
Cac don vi lien quan ghi nhan su mau thuan de cho Hoi dong truong giai quyet.
[DU LIEU GIA LAP - CHI DUNG KIEM THU STEP 4]"""

    tao_pdf_chuan(duong_dan, [trang1])
    print(f"-> Da tao: {duong_dan}")


if __name__ == "__main__":
    print("=== DANG KHOI TAO BO DU LIEU THU NGHIEM GIA LAP ASTU ===")
    tao_tep_1_qc2023()
    tao_tep_2_qc2024()
    tao_tep_3_hoc_phi_docx()
    tao_tep_4_mau_thuan_pdf()
    print("=== HOAN TAT KHOI TAO 4 TAI LIEU GIA LAP ===")
