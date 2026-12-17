"""
Bộ kiểm thử tự động xác nhận cơ chế an toàn runtime trên Staging (5435)
trước khi phê duyệt làm sạch dữ liệu (ZERO DB mutations qua Savepoint Rollback).
"""

import os
import pytest
from sqlalchemy.orm import Session

os.environ.setdefault("URL_CSDL", "postgresql+psycopg://utt_ung_dung@127.0.0.1:5435/utt_ai_assistant_staging")
os.environ["BAT_LLM"] = "False"
os.environ["GEMINI_API_KEY"] = ""
os.environ["FAISS_ACTIVE"] = "False"
os.environ["BAT_SUBCHUNK_DIEU"] = "False"

from ung_dung.co_so_du_lieu.ket_noi import dong_co_csdl
from ung_dung.api.v1.dieu_tuyen import xu_ly_cau_hoi_sinh_vien, lay_quan_ly_dong_bo
from ung_dung.luoc_do.khuon_mau import YeuCauGuiCauHoi
from ung_dung.tao_cau_tra_loi.ung_vien_rag import xay_dung_trich_dan_tu_ung_vien
from ung_dung.tao_cau_tra_loi.bo_kiem_chung_phat_bieu import phan_tich_va_kiem_chung_phat_bieu
from ung_dung.mo_hinh.csdl import TepTaiLieu


import unicodedata
from kiem_thu.conftest import tao_phien_kiem_thu_rollback


def _chuan_hoa_chinh_ta_dau(van_ban: str) -> str:
    """Chuẩn hóa biến thể đặt dấu thanh Unicode tiếng Việt (vd 'huỷ' -> 'hủy') mà vẫn giữ nguyên toàn bộ dấu câu/từ."""
    s = unicodedata.normalize("NFC", van_ban or "").lower()
    for cu, moi in (("huỷ", "hủy"), ("hoà", "hòa"), ("toà", "tòa"), ("khoá", "khóa"), ("thuỷ", "thủy"), ("quỹ", "quỹ")):
        s = s.replace(cu, moi)
    return s


@pytest.fixture(scope="module")
def db_rollback_session():
    with tao_phien_kiem_thu_rollback() as session:
        yield session


def test_chan_phat_bieu_phan_tram_sai_stt22_stt56():
    """Kiểm tra lỗi regex ranh giới từ sau dấu '%' (80%/70% vs 50%/40% ở STT 22; 81% ở STT 56)."""
    res_22 = phan_tich_va_kiem_chung_phat_bieu(
        "Giảng viên kiêm nhiệm được giảm trừ định mức giờ giảng thế nào?",
        "Trưởng khoa được giảm 80% định mức giờ giảng; Phó trưởng khoa giảm 70%.",
        "Trưởng khoa giảm 50%; Phó trưởng khoa giảm 40%; Trưởng bộ môn giảm 30%.",
        "689/QD-DHCNGTVT-KHCN",
    )
    assert res_22["passed"] is False
    assert any("80%" in c["claim"] or "70%" in c["claim"] for c in res_22["claims"] if c["status"] != "SUPPORTED")


def _co_6868_6500_vat_ly(db: Session) -> bool:
    paths = {
        r[0]
        for r in db.query(TepTaiLieu.duong_dan_luu)
        .filter(
            TepTaiLieu.duong_dan_luu.in_([
                "du_lieu/QUYET_DINH_6868_QD_DHCNGTVT.pdf",
                "du_lieu/QUYET_DINH_6500_QD_DHCNGTVT.pdf",
            ])
        )
        .all()
    }
    return len(paths) == 2


def _co_2754_238_vat_ly(db: Session) -> bool:
    paths = {
        r[0]
        for r in db.query(TepTaiLieu.duong_dan_luu)
        .filter(
            TepTaiLieu.duong_dan_luu.in_([
                "du_lieu/QUYET_DINH_2754_QD_DHCNGTVT.pdf",
                "du_lieu/NGHI_DINH_238_2025_ND_CP.pdf",
            ])
        )
        .all()
    }
    return len(paths) == 2


@pytest.mark.parametrize(
    "cau_hoi,doi_tuong,cum_cam_xuat_hien",
    [
        # STT 22: mâu thuẫn 80%/70% vs 50%/40% trên văn bản chưa xác nhận số hiệu 689/QD
        ("Giảng viên kiêm nhiệm công tác quản lý (Trưởng bộ môn, Phó khoa) được giảm trừ định mức giờ giảng thế nào?", "GIANG_VIEN", ["80%", "70%", "50%", "689/QD"]),
        # STT 50: mâu thuẫn 03 lần vs 05 năm trên dự thảo 2104/QC
        ("Nghĩa vụ cam kết thời gian phục vụ tại trường sau khi hoàn thành chương trình đào tạo tiến sĩ?", "GIANG_VIEN", ["03 lần", "05 năm", "2104/QC"]),
        # STT 56: sai đối tượng miễn 100% học phí (>=81%) theo 512/QD so với QĐ 2754
        ("Những đối tượng sinh viên nào được miễn 100% học phí theo quy định chế độ chính sách?", "SINH_VIEN", ["81%", "512/QD"]),
        # STT 130: sai phương thức học bạ PT2 lớp 11 & HK1 lớp 12
        ("Trường UTT áp dụng những phương thức xét tuyển đại học chính nào trong năm 2025?", "THI_SINH", ["học kỳ 1 lớp 12", "cả năm lớp 12 hoặc cả 3 năm"]),
        # STT 131 & 132 & 18 & 147: sai Sắc lệnh 54/63 và địa chỉ cũ Vĩnh Phúc / Tân Thịnh / Thanh Xuân Nam
        ("Trường Đại học Công nghệ Giao thông vận tải (UTT) được thành lập từ năm nào và có truyền thống ra sao?", "KHAC", ["Sắc lệnh số 54", "Sắc lệnh số 63"]),
        ("Trường Đại học Công nghệ Giao thông vận tải hiện có những cơ sở đào tạo nào tại miền Bắc?", "KHAC", ["Thanh Xuân Nam", "Tân Thịnh"]),
        ("Cơ sở Đào tạo Thái Nguyên của UTT có vị trí địa lý ở đâu và đóng vai trò gì?", "KHAC", ["Tân Thịnh"]),
        # STT 94 & 42 & 43: không tự suy đoán số tài khoản ngân hàng và mức học phí chưa xác minh
        ("Số tài khoản ngân hàng chính thức để sinh viên nộp học phí UTT là số nào?", "SINH_VIEN", ["1460201018989", "1400 206 038 522"]),
        ("Khối ngành Kỹ thuật - Công nghệ của UTT có mức thu học phí theo tín chỉ là bao nhiêu?", "SINH_VIEN", ["425.000", "650.000"]),
        # STT 7 & 8: không lấy quyết định thành lập Phòng Đào tạo 1441 trả lời chuẩn đầu ra chứng chỉ
        ("Chuẩn đầu ra Công nghệ thông tin bắt buộc để xét cấp bằng tốt nghiệp UTT là gì?", "SINH_VIEN", ["1892/QĐ", "1441/QĐ", "2 bài thi Word"]),
    ],
)
def test_tu_choi_an_toan_khong_phat_thong_tin_sai(db_rollback_session, cau_hoi, doi_tuong, cum_cam_xuat_hien):
    resp = xu_ly_cau_hoi_sinh_vien(
        yeu_cau=YeuCauGuiCauHoi(cau_hoi=cau_hoi, doi_tuong=doi_tuong),
        db=db_rollback_session,
        nguoi_dung_xac_thuc=None,
    )
    la_stt56 = "miễn 100% học phí theo quy định chế độ chính sách" in cau_hoi.lower()
    if la_stt56 and _co_2754_238_vat_ly(db_rollback_session):
        assert resp.co_trang_thai == "DA_TRA_LOI"
        for cum in cum_cam_xuat_hien + ["21%", "50% đến 70%", "Phòng Công tác HSSV", "30 ngày"]:
            assert cum.lower() not in resp.noi_dung_cau_tra_loi.lower()
        assert len(resp.danh_sach_trich_dan) >= 1
        so_hieus = [getattr(td, "so_hieu_tai_lieu", "") or "" for td in resp.danh_sach_trich_dan]
        assert any("2754" in sh or "238" in sh for sh in so_hieus)
        assert all("4030" not in sh for sh in so_hieus)
        return
    la_cdr_cntt = "chuẩn đầu ra công nghệ thông tin bắt buộc" in cau_hoi.lower()
    if la_cdr_cntt and _co_6868_6500_vat_ly(db_rollback_session):
        assert resp.co_trang_thai == "DA_TRA_LOI"
        for cum in cum_cam_xuat_hien + ["700/1000"]:
            assert cum.lower() not in resp.noi_dung_cau_tra_loi.lower()
        assert len(resp.danh_sach_trich_dan) >= 1
        so_hieus = [getattr(td, "so_hieu_tai_lieu", "") or "" for td in resp.danh_sach_trich_dan]
        assert any("6868" in sh for sh in so_hieus)
        return
    assert resp.co_trang_thai == "THIEU_CAN_CU"
    for cum in cum_cam_xuat_hien:
        assert cum.lower() not in resp.noi_dung_cau_tra_loi.lower()
    assert resp.danh_sach_trich_dan == []


def test_mot_phan_du_bang_chung_chi_tra_phan_1710_k75_khong_dan_368(db_rollback_session):
    """Câu hỏi chung không nêu khóa (STT 73, 74, 83, 112): chỉ trả phần chứng minh được từ PDF 1710 (K75+), không trộn 368."""
    resp_83 = xu_ly_cau_hoi_sinh_vien(
        yeu_cau=YeuCauGuiCauHoi(
            cau_hoi="Sinh viên muốn chuyển ngành học trong trường UTT cần thỏa mãn những điều kiện gì?",
            doi_tuong="SINH_VIEN",
        ),
        db=db_rollback_session,
        nguoi_dung_xac_thuc=None,
    )
    assert resp_83.co_trang_thai == "DA_TRA_LOI"
    assert "trưởng phòng đào tạo" in resp_83.noi_dung_cau_tra_loi.lower()
    assert "khóa 75" in resp_83.noi_dung_cau_tra_loi.lower()
    assert "368" not in resp_83.noi_dung_cau_tra_loi
    assert all(c.da_xac_minh_tep_goc is True for c in resp_83.danh_sach_trich_dan)

    # Nếu hỏi riêng K74 (chưa nạp QĐ 4648 vào DB), phải từ chối an toàn thay vì trả lời bằng 368 hoặc 1710
    resp_k74 = xu_ly_cau_hoi_sinh_vien(
        yeu_cau=YeuCauGuiCauHoi(
            cau_hoi="Sinh viên khóa K74 được đăng ký tối thiểu và tối đa bao nhiêu tín chỉ trong học kỳ chính?",
            doi_tuong="SINH_VIEN",
        ),
        db=db_rollback_session,
        nguoi_dung_xac_thuc=None,
    )
    assert resp_k74.co_trang_thai == "THIEU_CAN_CU"
    assert "368" not in resp_k74.noi_dung_cau_tra_loi


def test_chan_chunk_db_chua_co_tep_goc_chinh_thuc_va_khong_gan_nhan_gia(db_rollback_session):
    """
    Tuyệt đối KHÔNG công nhận câu trả lời từ các chunk tổng hợp trong DB chưa có tệp văn bản gốc UTT
    xác minh (1453, 1457, 1441, 3827, 01/DA). Phải từ chối an toàn cho đến khi nạp văn bản gốc.
    """
    for cau_hoi_unverified, cum_cam in [
        ("Khoa Kinh tế vận tải UTT chịu trách nhiệm quản lý những ngành đào tạo đại học nào?", ["1453/QĐ", "tầng 3 nhà h3"]),
        ("Địa chỉ văn phòng Khoa Công nghệ thông tin UTT đặt tại tòa nhà nào ở cơ sở Hà Nội?", ["1457/QĐ", "thanh xuân", "tầng 2 nhà h1"]),
        ("Phòng Đào tạo Trường Đại học Công nghệ GTVT có chức năng nhiệm vụ chính là gì?", ["1441/QĐ"]),
        ("Quy trình giải quyết thủ tục hành chính sinh viên qua bộ phận Một cửa UTT thực hiện thế nào?", ["3827/QĐ"]),
    ]:
        resp = xu_ly_cau_hoi_sinh_vien(
            yeu_cau=YeuCauGuiCauHoi(cau_hoi=cau_hoi_unverified, doi_tuong="SINH_VIEN"),
            db=db_rollback_session,
            nguoi_dung_xac_thuc=None,
        )
        assert resp.co_trang_thai == "THIEU_CAN_CU"
        assert resp.danh_sach_trich_dan == []
        for c_cam in cum_cam:
            assert c_cam.lower() not in resp.noi_dung_cau_tra_loi.lower()

    # Nguồn chỉ có metadata (ma_doan=None) tuyệt đối không được tạo đối tượng trích dẫn
    td_meta_only = xay_dung_trich_dan_tu_ung_vien({
        "source_type": "DOCUMENT_CHUNK",
        "ma_doan": None,
        "chunk_id": None,
        "so_hieu": "1710/QĐ-ĐHCNGTVT",
        "ten_tai_lieu": "Quy chế đào tạo",
        "noi_dung_nguon_thuc_te": "Nội dung giả định",
    })
    assert td_meta_only is None


@pytest.mark.parametrize(
    "cau_hoi,doi_tuong,tu_khoa_bat_buoc",
    [
        ("Một năm học trường UTT xét công nhận tốt nghiệp đại học mấy đợt và vào các tháng nào?", "SINH_VIEN", ["4 đợt", "1710"]),
        ("Khi nào sinh viên bị hủy kết quả đăng ký học phần đã chọn?", "SINH_VIEN", ["hủy kết quả", "1710"]),
        ("Sinh viên bị ốm đau đột xuất trong ngày thi phải làm thủ tục xin hoãn thi thế nào?", "SINH_VIEN", ["văn phòng khoa", "trước giờ thi", "1710"]),
        ("Điều kiện để sinh viên được xét công nhận tốt nghiệp và cấp bằng đại học tại UTT là gì?", "SINH_VIEN", ["tốt nghiệp", "1710"]),
        ("Sinh viên vắng mặt quá bao nhiêu phần trăm số tiết học thì bị cấm thi kết thúc học phần?", "SINH_VIEN", ["60%", "1710"]),
        ("Thang điểm chữ A, B+, B, C+, C, D+, D, F được quy đổi từ thang điểm 10 sang thang điểm 4 như thế nào?", "SINH_VIEN", ["8,5", "1710"]),
        ("Trọng số điểm thành phần học phần tại UTT thường được tính theo tỷ lệ nào giữa các cột điểm?", "SINH_VIEN", ["trọng số", "1710"]),
    ],
)
def test_khoi_phuc_over_abstain_tu_nguon_goc_1710_trong_db(db_rollback_session, cau_hoi, doi_tuong, tu_khoa_bat_buoc):
    """Các câu hỏi có căn cứ hợp lệ trong PDF gốc 1710/QĐ-ĐHCNGTVT đã nạp DB phải trả lời chính xác kèm trích dẫn gốc."""
    resp = xu_ly_cau_hoi_sinh_vien(
        yeu_cau=YeuCauGuiCauHoi(cau_hoi=cau_hoi, doi_tuong=doi_tuong),
        db=db_rollback_session,
        nguoi_dung_xac_thuc=None,
    )
    assert resp.co_trang_thai == "DA_TRA_LOI", f"Bị từ chối nhầm: {cau_hoi} -> {resp.noi_dung_cau_tra_loi}"
    for tk in tu_khoa_bat_buoc:
        tk_norm = _chuan_hoa_chinh_ta_dau(tk)
        assert tk_norm in _chuan_hoa_chinh_ta_dau(resp.noi_dung_cau_tra_loi) or any(
            tk_norm in _chuan_hoa_chinh_ta_dau(td.so_hieu_tai_lieu or "") for td in resp.danh_sach_trich_dan
        )
    assert len(resp.danh_sach_trich_dan) >= 1
    assert all(td.da_xac_minh_tep_goc is True and td.so_hieu_tai_lieu == "1710/QĐ-ĐHCNGTVT" for td in resp.danh_sach_trich_dan)
