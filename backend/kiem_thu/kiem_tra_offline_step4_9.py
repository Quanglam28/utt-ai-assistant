"""
Kiểm tra hồi quy pipeline RAG STEP 4.9 trực tiếp trong Python (hoàn toàn offline, không phụ thuộc HTTP server).
"""

import sys
import os

duong_dan_goc = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if duong_dan_goc not in sys.path:
    sys.path.insert(0, duong_dan_goc)

from ung_dung.tao_cau_tra_loi.bo_sinh import tao_cau_tra_loi_rag
from ung_dung.tao_cau_tra_loi.bo_danh_gia_can_cu import BoDanhGiaCanCu
from ung_dung.tien_ich.tu_dien import chuan_hoa_cau_hoi


def kiem_tra_hoi_quy_offline():
    print(">> [BẮT ĐẦU] Kiểm thử hồi quy STEP 4.9 offline...")

    # 1. Kiểm tra chuẩn hóa viết tắt
    cau_hoi = "dkhp cho sv k74 tại utt như thế nào?"
    chuan = chuan_hoa_cau_hoi(cau_hoi)
    assert "đăng ký học phần" in chuan
    assert "sinh viên" in chuan
    assert "UTT" in chuan
    print(">> [PASS] Chuẩn hóa từ vựng & Entity-Aware Tokenization.")

    # 2. Kiểm tra bộ đánh giá Answerability & Out-of-Scope (BoDanhGiaCanCu)
    doan_mau = [
        {
            "doan_id": "c1",
            "so_hieu": "1710/QĐ-ĐHCNGTVT",
            "ten_tai_lieu": "Quy chế đào tạo",
            "noi_dung": "Sinh viên tích lũy đủ 120 tín chỉ và có GPA >= 2.0 được xét tốt nghiệp đại học.",
            "pham_vi_truy_cap": "CONG_KHAI",
            "trang_thai_xac_minh": "DA_XAC_MINH",
            "so_trang": 10,
            "diem_so": 0.85,
            "diem_rerank": 0.92
        }
    ]

    # Câu hỏi hợp lệ
    co_can_cu, ly_do, doan_hop_le = BoDanhGiaCanCu.kiem_tra_muc_do_ho_tro(
        "Điều kiện xét tốt nghiệp đại học tín chỉ là gì?",
        doan_mau
    )
    assert co_can_cu is True
    print(">> [PASS] Answerability chấp thuận câu hỏi có căn cứ xác minh.")

    # Câu hỏi ngoài lề (Out-of-Scope)
    co_can_cu_oos, ly_do_oos, _ = BoDanhGiaCanCu.kiem_tra_muc_do_ho_tro(
        "Trường có cho phép nuôi mèo trong ký túc xá không?",
        doan_mau
    )
    assert co_can_cu_oos is False
    print(">> [PASS] Answerability từ chối câu hỏi ngoài phạm vi tri thức.")

    # 3. Tạo câu trả lời RAG qua BoSinhTemplateCoBan (Offline)
    ans, status, trich_dan = tao_cau_tra_loi_rag(
        "Điều kiện xét tốt nghiệp đại học tín chỉ là gì?",
        doan_mau,
        doi_tuong="SINH_VIEN"
    )
    assert status == "DA_TRA_LOI"
    assert len(trich_dan) == 1
    assert "1710/QĐ-ĐHCNGTVT" in trich_dan[0]["so_hieu_tai_lieu"]
    print(">> [PASS] Tạo câu trả lời Template RAG và xây dựng trích dẫn nguồn chuẩn mực.")

    print(">> [HOÀN TẤT] 100% kiểm thử hồi quy STEP 4.9 offline THÀNH CÔNG!")


if __name__ == "__main__":
    kiem_tra_hoi_quy_offline()
