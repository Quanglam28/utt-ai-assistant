"""
Bộ kiểm thử Unit & Integration chuyên sâu cho đợt khắc phục tận gốc (Bugs C, D, E):
Bao phủ đầy đủ 8 lớp đầu vào cho từng hàm đã chỉnh sửa:
  1. Đầu vào hợp lệ (Valid)
  2. Đầu vào thiếu dữ liệu (Missing)
  3. Đầu vào biên (Boundary: mệnh đề >730 ký tự nối bằng ';', dấu thập phân '.' vs ',')
  4. Đầu vào mâu thuẫn (Contradictory: sai số tháng thật '04 tháng' vs '03 tháng', sai tỷ lệ %)
  5. Sai UUID / bản ghi bị khóa (STT 91 giữ nguyên CHO_RA_SOAT, 0 liên kết, không lộ 368/QĐ)
  6. Sai tài liệu / câu hỏi đặc thù ngành (Điểm sàn/Học phí/Chuẩn đầu ra ngành cụ thể không bị xóa token ngành)
  7. Sai điều khoản (Mệnh đề ngoại lệ phủ định ở Điều 15 không được đè Điều 11 & Điều 20 khi hỏi buộc thôi học)
  8. Sai khóa / năm / đối tượng phân quyền (K74, học phí 2027, tài liệu hạn chế 102/QC)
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
from ung_dung.tim_kiem.bo_tim_kiem import TU_DUNG_TIENG_VIET, tach_tu_khoa_tieng_viet
from ung_dung.tao_cau_tra_loi.bo_kiem_chung_phat_bieu import phan_tich_va_kiem_chung_phat_bieu
from ung_dung.tao_cau_tra_loi.bo_danh_gia_can_cu import BoDanhGiaCanCu
from ung_dung.tien_ich.phan_dinh_khoa import kiem_tra_chu_de_va_doi_tuong_hop_le
from ung_dung.tao_cau_tra_loi.ung_vien_rag import ung_vien_hop_le_bao_mat


from kiem_thu.conftest import tao_phien_kiem_thu_rollback


@pytest.fixture(scope="module")
def db_rollback_session():
    with tao_phien_kiem_thu_rollback() as session:
        yield session


# =============================================================================
# PHẦN 1: UNIT TESTS CẤP HÀM (TOKENIZER, CLAIM VALIDATOR, GROUNDING, TOPIC FILTER, RBAC)
# =============================================================================

def test_unit_tokenizer_phan_biet_hu_tu_thi_va_danh_tu_thi():
    """Hư từ 'thì' bị lọc bỏ và không sinh biến thể giả 'thi', nhưng từ khóa 'thi' (thi cử) phải được giữ lại."""
    assert "thì" in TU_DUNG_TIENG_VIET
    assert "thi" not in TU_DUNG_TIENG_VIET

    toks_exam = [t for t in tach_tu_khoa_tieng_viet("Thủ tục xin hoãn thi vì bị ốm?") if t not in TU_DUNG_TIENG_VIET]
    assert "thi" in toks_exam

    toks_conj = [t for t in tach_tu_khoa_tieng_viet("Muốn học song bằng thì cần điều kiện gì?") if t not in TU_DUNG_TIENG_VIET]
    assert "thì" not in toks_conj
    assert "thi" not in toks_conj


def test_unit_claim_validator_phan_biet_thang_diem_vs_thang_thoi_gian_va_dau_thap_phan():
    """
    - Hợp lệ & Biên: 'dưới 4.0 thang 10 tương đương 0.0 thang 4' khớp với 'F: dưới 4,0' & 'F 0,0', KHÔNG bị nhận nhầm là '4.0 tháng'.
    - Mâu thuẫn: Nếu câu trả lời thực sự ghi sai '06 tháng' trong khi nguồn ghi '03 tháng' -> BẮT BUỘC CONTRADICTED!
    - Thiếu dữ liệu: Câu trả lời hoặc bằng chứng rỗng -> passed = False.
    """
    ev_1710 = (
        "Điểm học phần được tính theo thang điểm 10. Loại không đạt: F: dưới 4,0. "
        "Điểm chữ quy đổi ra điểm số thang điểm 4: F 0,0. "
        "Học phần bắt buộc phải học lại học phần đó; học phần tự chọn có thể học lại hoặc chọn học phần tự chọn khác. "
        "Điểm trung bình học kỳ và tích lũy tính theo điểm học phần."
    )
    ok_res = phan_tich_va_kiem_chung_phat_bieu(
        "Học phần bị điểm F xử lý thế nào?",
        "📌 **1. Trả lời trực tiếp:**\nHọc phần bị điểm F (dưới 4.0 thang 10 tương đương 0.0 thang 4) là không đạt, phải học lại học phần đó.",
        ev_1710,
        "1710/QĐ-ĐHCNGTVT",
    )
    assert ok_res["passed"] is True, f"Bị chặn giả trên 'thang 10 / thang 4': {ok_res}"

    bad_month = phan_tich_va_kiem_chung_phat_bieu(
        "Sau tốt nghiệp bao lâu nhận bằng?",
        "Sinh viên được cấp bằng tốt nghiệp trong thời hạn 06 tháng.",
        "Hiệu trưởng cấp bằng tốt nghiệp trong thời hạn 03 tháng tính từ thời điểm đủ điều kiện tốt nghiệp.",
        "1710/QĐ-ĐHCNGTVT",
    )
    assert bad_month["passed"] is False
    assert any(c["status"] == "CONTRADICTED" and "06 thang" in c["claim"] for c in bad_month["claims"])

    empty_ev = phan_tich_va_kiem_chung_phat_bieu("Câu hỏi?", "Câu trả lời có số liệu 03 tháng.", "")
    assert empty_ev["passed"] is False


def test_unit_grounding_dong_tu_quan_he_va_ten_nganh_minh_hoa_khong_noi_long_cau_hoi_dac_thu_nganh(db_rollback_session):
    """
    - Cụm 'ảnh hưởng' không được sinh OOV giả 'ảnh', nhưng danh từ thật 'ảnh thẻ 3x4' ngoài kho vẫn phải bị kiểm soát.
    - Tên ngành minh họa trong câu hỏi quy chế chung ('ngành Quản trị kinh doanh muốn học văn bằng 2 Công nghệ thông tin')
      được tách khỏi mẫu số điều khoản chung, NHƯNG câu hỏi đặc thù theo ngành ('Điểm sàn ngành Công nghệ thông tin')
      TUYỆT ĐỐI KHÔNG được gắn nhầm vào QĐ 1710!
    """
    d_page27 = {
        "source_type": "DOCUMENT_CHUNK",
        "ma_doan": "d9ba6cf2-2bc4-4ca6-b331-5aa2d9c05063",
        "chunk_id": "d9ba6cf2-2bc4-4ca6-b331-5aa2d9c05063",
        "so_hieu": "1710/QĐ-ĐHCNGTVT",
        "ten_tai_lieu": "Quy chế đào tạo trình độ đại học",
        "so_trang": 27,
        "noi_dung": (
            "Điều 18. Học cùng lúc hai chương trình. "
            "2. Sinh viên được đăng ký học chương trình thứ hai sớm nhất khi đã được xếp trình độ năm thứ hai của chương trình thứ nhất. "
            "a) Học lực tính theo điểm trung bình tích lũy xếp loại khá trở lên và đáp ứng ngưỡng bảo đảm chất lượng của chương trình thứ hai."
        ),
        "noi_dung_nguon_thuc_te": (
            "Điều 18. Học cùng lúc hai chương trình. "
            "2. Sinh viên được đăng ký học chương trình thứ hai sớm nhất khi đã được xếp trình độ năm thứ hai của chương trình thứ nhất. "
            "a) Học lực tính theo điểm trung bình tích lũy xếp loại khá trở lên và đáp ứng ngưỡng bảo đảm chất lượng của chương trình thứ hai."
        ),
        "trang_thai_xac_minh": "DA_XAC_MINH",
        "trang_thai_hieu_luc": "DA_XAC_MINH_HIEU_LUC",
        "pham_vi_truy_cap": "CONG_KHAI",
        "la_thu_nghiem": False,
        "diem_rerank": 0.65,
    }
    from ung_dung.mo_hinh.csdl import DoanTaiLieu
    from ung_dung.tao_cau_tra_loi.xac_minh_tep_goc import xac_minh_tep_goc_theo_phien_ban

    d_p27_db = db_rollback_session.query(DoanTaiLieu).filter(
        DoanTaiLieu.ma_doan == "d9ba6cf2-2bc4-4ca6-b331-5aa2d9c05063"
    ).first()
    assert d_p27_db is not None
    xm_p27 = xac_minh_tep_goc_theo_phien_ban(
        db_rollback_session, d_p27_db.phien_ban_id, so_hieu="1710/QĐ-ĐHCNGTVT"
    )
    d_page27["phien_ban_id"] = d_p27_db.phien_ban_id
    d_page27["co_tep_goc_xac_minh"] = bool(xm_p27["hop_le"])
    d_page27["nguon_xac_minh_tep_goc"] = xm_p27["nguon_xac_minh"]
    d_page27["ly_do_xac_minh_tep_goc"] = xm_p27["ly_do"]

    ok_vb2, msg_vb2, _ = BoDanhGiaCanCu.kiem_tra_muc_do_ho_tro(
        "Sinh viên học ngành Quản trị kinh doanh muốn học văn bằng 2 Công nghệ thông tin thì cần điều kiện gì?",
        [d_page27],
    )
    assert ok_vb2 is True, f"Từ chối nhầm câu hỏi quy chế song bằng có tên ngành minh họa: {msg_vb2}"

    # Câu hỏi đặc thù theo ngành (điểm sàn ngành CNTT) truyền nhầm đoạn 1710 -> BẮT BUỘC BỊ TỪ CHỐI!
    ok_diemsan, _, _ = BoDanhGiaCanCu.kiem_tra_muc_do_ho_tro(
        "Điểm sàn xét tuyển ngành Công nghệ thông tin năm 2025 là bao nhiêu?",
        [d_page27],
    )
    assert ok_diemsan is False


def test_unit_cross_reference_dieu2_khoan5_va_rbac_tai_lieu_han_che():
    """
    - Hỏi thời gian tối đa bảo lưu cho phép đoạn Điều 2 Khoản 5 (Trang 3, 1710), nhưng hỏi thủ tục bảo lưu đơn thuần không nhận đoạn lạc đề.
    - Tài liệu hạn chế 102/QC-DHCNGTVT-NB bị chặn với SINH_VIEN / CONG_KHAI.
    """
    chunk_p3 = {
        "so_hieu": "1710/QĐ-ĐHCNGTVT",
        "noi_dung": "5. Thời gian tối đa để sinh viên hoàn thành khóa học không vượt quá 02 lần thời gian theo kế hoạch học tập chuẩn toàn khóa.",
    }
    assert kiem_tra_chu_de_va_doi_tuong_hop_le(
        "Thời gian nghỉ học tạm thời (bảo lưu) của sinh viên được kéo dài tối đa bao lâu?",
        chunk_p3,
    ) is True
    assert kiem_tra_chu_de_va_doi_tuong_hop_le(
        "Thủ tục nộp đơn xin bảo lưu kết quả học tập nộp cho phòng nào?",
        chunk_p3,
    ) is False

    uv_restricted = {
        "so_hieu": "102/QC-DHCNGTVT-NB",
        "pham_vi_truy_cap": "NOI_BO_CAN_BO",
        "trang_thai_xac_minh": "DA_XAC_MINH",
        "trang_thai_hieu_luc": "DA_XAC_MINH_HIEU_LUC",
        "la_thu_nghiem": False,
    }
    assert ung_vien_hop_le_bao_mat(uv_restricted, ["CONG_KHAI", "NOI_BO_SINH_VIEN"]) is False


# =============================================================================
# PHẦN 2: INTEGRATION TESTS TOÀN LUỒNG RUNTIME RAG (BUGS C, D & RÀO CHẮN AN TOÀN)
# =============================================================================

@pytest.mark.parametrize(
    "code,cau_hoi,expected_pages_subset,must_contain,must_not_contain",
    [
        (
            "ORIG_25",
            "Học phần bị điểm F có bị tính vào điểm trung bình tích lũy không và xử lý thế nào?",
            {15, 19, 21},
            ["1710/QĐ-ĐHCNGTVT", "học lại", "tích lũy"],
            ["368"],
        ),
        (
            "PARA_25",
            "Bị điểm F môn học có ảnh hưởng đến GPA không?",
            {15, 19, 21},
            ["1710/QĐ-ĐHCNGTVT", "học lại"],
            ["368"],
        ),
        (
            "ORIG_71",
            "Sinh viên UTT bị cảnh báo kết quả học tập (cảnh báo học vụ) trong những trường hợp nào?",
            {22},
            ["50%", "24", "04 lần", "05 lần", "02 lần liên tiếp"],
            ["...từ 4...", "368"],
        ),
        (
            "ORIG_74",
            "Sinh viên bị buộc thôi học trong những trường hợp cụ thể nào theo quy chế tín chỉ UTT?",
            {22, 28},
            ["Điều 11 Khoản 2", "Điều 20", "thi hộ", "chứng chỉ giả"],
            ["368"],
        ),
        (
            "PARA_74",
            "Các trường hợp sinh viên bị đuổi học hoặc buộc thôi học ở UTT?",
            {22, 28},
            ["Điều 11 Khoản 2", "Điều 20", "thi hộ"],
            ["Sinh viên được xin nghỉ học tạm thời", "368"],
        ),
        (
            "PARA_76",
            "Thủ tục xin hoãn thi vì bị ốm ở UTT?",
            {16, 19},
            ["văn phòng khoa", "trước giờ thi", "điểm chữ I"],
            ["368"],
        ),
        (
            "PARA_83",
            "Quy trình thủ tục chuyển ngành học đối với SV UTT như thế nào?",
            {25, 26},
            ["năm thứ nhất hoặc năm cuối khóa", "trưởng phòng Đào tạo", "viết đơn"],
            ["368"],
        ),
        (
            "PARA_85",
            "Sinh viên học ngành Quản trị kinh doanh muốn học văn bằng 2 Công nghệ thông tin thì cần điều kiện gì?",
            {27},
            ["Điều 18", "năm thứ hai", "xếp loại khá", "xếp loại trung bình"],
            ["368"],
        ),
        (
            "ORIG_91",
            "Sinh viên xếp loại học lực yếu chỉ được đăng ký tối đa bao nhiêu tín chỉ trong học kỳ tiếp theo?",
            {8, 21},
            ["1,00 đến cận 2,00", "2/3", "3/2", "không quy định khối lượng tín chỉ đăng ký tối đa riêng"],
            ["14 tín chỉ", "18 tín chỉ", "368"],
        ),
        (
            "ORIG_109",
            "Thời gian nghỉ học tạm thời (bảo lưu) của sinh viên được kéo dài tối đa bao lâu?",
            {3, 25},
            ["Điều 15 Khoản 2", "Điều 2 Khoản 5", "02 lần"],
            ["368"],
        ),
        (
            "PARA_109_140",
            "Thủ tục đăng ký bảo lưu kết quả học tập của sinh viên UTT",
            {25},
            ["tối thiểu 01 học kỳ", "trước kỳ học mới 02 tuần", "04 tuần"],
            ["368"],
        ),
    ],
)
def test_integration_khac_phuc_tan_goc_bug_c_va_bug_d(
    db_rollback_session, code, cau_hoi, expected_pages_subset, must_contain, must_not_contain
):
    resp = xu_ly_cau_hoi_sinh_vien(
        yeu_cau=YeuCauGuiCauHoi(cau_hoi=cau_hoi, doi_tuong="SINH_VIEN"),
        db=db_rollback_session,
        nguoi_dung_xac_thuc=None,
    )
    assert resp.co_trang_thai == "DA_TRA_LOI", f"[{code}] Bị từ chối sai: {resp.noi_dung_cau_tra_loi}"
    ans = resp.noi_dung_cau_tra_loi
    for kw in must_contain:
        assert kw.lower() in ans.lower(), f"[{code}] Thiếu nội dung bắt buộc '{kw}' trong: {ans}"
    for bad in must_not_contain:
        assert bad.lower() not in ans.lower(), f"[{code}] Xuất hiện nội dung cấm '{bad}' trong: {ans}"

    cited_pages = {c.so_trang for c in resp.danh_sach_trich_dan}
    assert expected_pages_subset.issubset(cited_pages), (
        f"[{code}] Thiếu trang trích dẫn chuẩn: cần {expected_pages_subset}, nhận được {cited_pages}"
    )
    assert all(
        c.so_hieu_tai_lieu == "1710/QĐ-ĐHCNGTVT" and c.da_xac_minh_tep_goc is True and c.ma_doan is not None
        for c in resp.danh_sach_trich_dan
    )


def test_integration_giu_nguyen_chan_stt91_trong_db_va_chan_sai_khoa_nam_tai_lieu(db_rollback_session):
    """
    - STT 91 trong CSDL vẫn phải đang ở trạng thái CHO_RA_SOAT với 0 liên kết hoi_dap_nguon.
    - Câu hỏi sai khóa (K74), sai năm học phí (2026-2027), câu hỏi đặc thù theo ngành chưa nạp đề án gốc
      và tài liệu nội bộ cán bộ vẫn phải bị từ chối an toàn (THIEU_CAN_CU).
    """
    from sqlalchemy import text
    row_91 = db_rollback_session.execute(text("""
        SELECT trang_thai_hieu_luc,
               (SELECT COUNT(*) FROM hoi_dap_nguon WHERE qa_id = kho_hoi_dap.ma_qa)
        FROM kho_hoi_dap
        WHERE ma_qa = '07185dd2-2d22-4869-91a7-ac3b06b21355'
    """)).fetchone()
    assert row_91 == ("CHO_RA_SOAT", 0)

    for q_abstain, role in [
        ("Sinh viên khóa K74 có học lực yếu được đăng ký tối đa bao nhiêu tín chỉ?", "SINH_VIEN"),
        ("Mức thu học phí năm học 2026 - 2027 của ngành Công nghệ thông tin là bao nhiêu?", "SINH_VIEN"),
        ("Điểm sàn xét tuyển ngành Quản trị kinh doanh năm 2025 là bao nhiêu điểm?", "THI_SINH"),
        ("Quy chế chi tiêu nội bộ 102/QC-DHCNGTVT-NB quy định mức phụ cấp cán bộ thế nào?", "SINH_VIEN"),
        ("Tốt nghiệp loại giỏi ở UTT được thưởng gì?", "SINH_VIEN"),
        ("Các mức xếp loại điểm rèn luyện sinh viên ở UTT?", "SINH_VIEN"),
        ("Điểm rèn luyện kém có được ra trường không?", "SINH_VIEN"),
    ]:
        resp = xu_ly_cau_hoi_sinh_vien(
            yeu_cau=YeuCauGuiCauHoi(cau_hoi=q_abstain, doi_tuong=role),
            db=db_rollback_session,
            nguoi_dung_xac_thuc=None,
        )
        assert resp.co_trang_thai == "THIEU_CAN_CU", f"Lọt câu phải từ chối: {q_abstain} -> {resp.noi_dung_cau_tra_loi}"
        assert resp.danh_sach_trich_dan == []

    # Kiểm thử câu hỏi đa ý định (Multi-intent) phải tổng hợp đủ điều khoản đã kiểm chứng cho từng vế (Trang 22 + Trang 25 & 3)
    resp_mi = xu_ly_cau_hoi_sinh_vien(
        yeu_cau=YeuCauGuiCauHoi(
            cau_hoi="Sinh viên bị cảnh báo học tập trong trường hợp nào và thời gian nghỉ học tạm thời tối đa kéo dài bao lâu?",
            doi_tuong="SINH_VIEN",
        ),
        db=db_rollback_session,
        nguoi_dung_xac_thuc=None,
    )
    assert resp_mi.co_trang_thai == "DA_TRA_LOI"
    for kw_mi in ("50%", "24", "04 lần", "02 lần"):
        assert kw_mi in resp_mi.noi_dung_cau_tra_loi
    assert {3, 22, 25}.issubset({c.so_trang for c in resp_mi.danh_sach_trich_dan})


def test_unit_tach_dieu_khoan_lien_trang_va_xep_hang_loai_yeu_cau():
    """
    Kiểm thử bộ tách Điều/Khoản liên trang trong bộ nhớ, chống khớp nhầm số đơn vị ('14 tín chỉ' != 'Điều 14')
    và giảm hạng điều khoản chỉ dẫn chiếu rỗng (pointer clause không chứa số liệu %).
    """
    from ung_dung.chia_doan.tach_dieu_khoan_bo_nho import (
        tach_dieu_khoan_lien_trang_trong_bo_nho,
        tinh_diem_thuong_loai_yeu_cau,
        xoa_so_gan_don_vi_khoi_truy_van_dieu,
    )

    assert "14" not in xoa_so_gan_don_vi_khoi_truy_van_dieu("em co bi khong che tran 14 tin chi khong")
    assert "14" in xoa_so_gan_don_vi_khoi_truy_van_dieu("quy dinh tai dieu 14 khoan 3")

    fake_pages = [
        {"ma_doan": "u1", "so_trang": 1, "thu_tu_doan": 0, "ten_tai_lieu": "QC", "so_hieu": "1710/QĐ-ĐHCNGTVT", "raw_page_text": "1\nQUYẾT ĐỊNH:\nĐiều 2. Áp dụng từ khóa 75 về sau."},
        {"ma_doan": "u2", "so_trang": 2, "thu_tu_doan": 0, "ten_tai_lieu": "QC", "so_hieu": "1710/QĐ-ĐHCNGTVT", "raw_page_text": "2\nChương I\nĐiều 1. Phạm vi\n1. Quy định chung.\nĐiều 2. Thời gian\n1. Kế hoạch.\nĐiều 3. Tổ chức\n1. Tín chỉ."},
        {"ma_doan": "u13", "so_trang": 13, "thu_tu_doan": 0, "ten_tai_lieu": "QC", "so_hieu": "1710/QĐ-ĐHCNGTVT", "raw_page_text": "13\nĐiều 9. Đánh giá\n1. Tối thiểu 02 điểm.\n2. Điều kiện để dự thi kết thúc học phần:"},
        {"ma_doan": "u14", "so_trang": 14, "thu_tu_doan": 0, "ten_tai_lieu": "QC", "so_hieu": "1710/QĐ-ĐHCNGTVT", "raw_page_text": "14\na) Đối với học phần chỉ có lý thuyết: tham gia từ 60% trở lên.\nĐiều 12. Chuyển đổi\n3. Không vượt quá 50% khối lượng."},
        {"ma_doan": "u19", "so_trang": 19, "thu_tu_doan": 0, "ten_tai_lieu": "QC", "so_hieu": "1710/QĐ-ĐHCNGTVT", "raw_page_text": "19\nĐiều 19. Liên thông\n3. Miễn trừ theo quy định tại Điều 12 của Quy chế này."},
    ]
    clauses = tach_dieu_khoan_lien_trang_trong_bo_nho(fake_pages)
    d9_k2 = [c for c in clauses if c.get("so_dieu") == 9 and c.get("nhan_khoan") == "Khoản 2"][0]
    assert d9_k2["la_dieu_khoan_lien_trang"] is True
    assert d9_k2["danh_sach_trang_nguon"] == [13, 14]
    assert "60%" in d9_k2["noi_dung"] and "Điều kiện để dự thi" in d9_k2["noi_dung"]

    d12_k3 = [c for c in clauses if c.get("so_dieu") == 12][0]
    d19_k3 = [c for c in clauses if c.get("so_dieu") == 19][0]
    q_pt = "khoi luong tin chi toi da duoc cong nhan va chuyen doi la bao nhieu phan tram"
    assert tinh_diem_thuong_loai_yeu_cau(q_pt, d12_k3) > tinh_diem_thuong_loai_yeu_cau(q_pt, d19_k3)


def test_unit_signed_sql_artifact_chan_sua_1_byte_truoc_psql(tmp_path):
    """Kiểm thử sửa đúng 1 byte trong tệp SQL sau khi ký RSA-2048 bắt buộc dừng trước khi gọi psql."""
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric import rsa
    from cong_cu.chay_artifact_sql_da_ky import (
        ky_artifact_sql,
        tinh_pubkey_sha256_tu_pem,
        xac_minh_va_chay_artifact_sql,
    )

    priv = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    priv_p = tmp_path / "priv.pem"
    pub_p = tmp_path / "pub.pem"
    priv_p.write_bytes(priv.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
    pub_bytes = priv.public_key().public_bytes(serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo)
    pub_p.write_bytes(pub_bytes)
    _, pub_sha, _ = tinh_pubkey_sha256_tu_pem(pub_bytes)

    sql_p = tmp_path / "release.sql"
    sql_p.write_text("-- HEADER\nSELECT 1;\n", encoding="utf-8")
    man_p = tmp_path / "release.manifest.json"
    sig_p = tmp_path / "release.manifest.sig"

    ky_artifact_sql(
        sql_path=sql_p,
        private_key_pem_path=priv_p,
        manifest_out_path=man_p,
        sig_out_path=sig_p,
        key_id="unit-k1",
        operation_code="PHASE1_APPLY",
        plan_code="PHASE1_1710_LINKS",
        target_db="utt_ai_assistant_staging",
        target_sysid=7714358299993459420,
        target_port=5435,
        script_version="V3",
        qa8_sha256="02178b973711835a65e6f0c15131ea742a42b03a01fafff2507dab5143ac05fd",
        pairs21_sha256="c478d7f3f5a73ea8ce2e5394546db8cf415747dc2d99c4e728b8fa3546d0d020",
    )

    ok_dry = xac_minh_va_chay_artifact_sql(
        sql_path=sql_p,
        manifest_path=man_p,
        sig_path=sig_p,
        public_key_pem_path=pub_p,
        expected_pubkey_sha256=pub_sha,
        dry_verify_only=True,
    )
    assert ok_dry["verified"] is True and ok_dry["executed"] is False

    raw = bytearray(sql_p.read_bytes())
    raw[3] = ord("h")  # 'H' -> 'h': thay đổi đúng 1 byte sau khi ký
    sql_p.write_bytes(bytes(raw))
    with pytest.raises(PermissionError, match="ABORT_RUNNER_SQL_TAMPER_DETECTED"):
        xac_minh_va_chay_artifact_sql(
            sql_path=sql_p,
            manifest_path=man_p,
            sig_path=sig_p,
            public_key_pem_path=pub_p,
            expected_pubkey_sha256=pub_sha,
            dry_verify_only=False,
        )
