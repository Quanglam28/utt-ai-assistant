"""
Unit tests kiểm chứng 6 sửa lỗi kiến trúc RAG (không hardcode benchmark):
1. Q&A khớp mờ nhưng khác chủ đề không được trả lời ngay.
2. Câu hỏi nghiệp vụ không bị coi là rỗng ngữ nghĩa; câu rỗng bị từ chối.
3. Trích dẫn không sử dụng câu trả lời Q&A làm bằng chứng nguồn.
4. Mỗi citation được lưu đúng chunk_id (ma_doan), không dùng chung chunk_id[0].
5. Nhánh nhiều ý định không bypass Answerability.
6. Thay doi_tuong thành CAN_BO không cấp quyền nội bộ.
"""

import os
import sys
import uuid
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from ung_dung.tao_cau_tra_loi.bo_danh_gia_can_cu import BoDanhGiaCanCu, _tach_tu_chuan, CUM_KHAI_NIEM_NGHIEP_VU, TU_VUNG_THE_CHE_DUNG_CHUNG, TU_DUNG_KIEM_DINH
from ung_dung.tao_cau_tra_loi.ung_vien_rag import (
    chuan_hoa_ung_vien_qa,
    chuan_hoa_ung_vien_doan,
    loc_bao_mat_va_xac_minh,
    xay_dung_trich_dan_tu_ung_vien,
)
from ung_dung.tao_cau_tra_loi.bo_sinh import BoSinhTemplateCoBan


class KiemThuKienTrucRAGSauSua(unittest.TestCase):
    def test_01_qa_khop_mo_khac_chu_de_khong_tra_loi_ngay(self):
        """1. Q&A khớp mờ nhưng khác chủ đề (vd điểm F học lại vs học bổng) không vượt qua Answerability Q&A."""
        uv_qa = chuan_hoa_ung_vien_qa({
            "ma_qa": uuid.uuid4(),
            "cau_hoi": "Bị điểm F có được xét học bổng không?",
            "cau_tra_loi": "Không. Sinh viên bị điểm F không đủ điều kiện xét cấp học bổng khuyến khích học tập.",
            "noi_dung_nguon_thuc_te": "Điều 4. Điều kiện xét học bổng khuyến khích học tập: không có học phần điểm F.",
            "so_hieu": "512/QD-DHCNGTVT-CTHSSV",
            "ten_van_ban": "Quy định xét cấp học bổng",
            "doan_id": uuid.uuid4(),
            "so_trang": 1,
            "pham_vi_truy_cap": "CONG_KHAI",
            "trang_thai_xac_minh": "DA_XAC_MINH",
            "trang_thai_hieu_luc": "CON_HIEU_LUC",
            "la_thu_nghiem": False,
            "diem_khop": 0.88,  # QA_FUZZY
        })
        self.assertEqual(uv_qa["source_type"], "QA_FUZZY")
        hop_le, ly_do = BoDanhGiaCanCu.kiem_tra_ung_vien_qa(
            "Em bị điểm F một môn thì có phải đóng tiền học lại từ đầu không?",
            uv_qa,
            pham_vi_cho_phep=["CONG_KHAI"],
        )
        self.assertFalse(hop_le, f"Q&A khớp mờ khác chủ đề không được phép qua kiểm định: {ly_do}")

    def test_02_cau_hoi_nghiep_vu_khong_rong_va_cau_rong_bi_tu_choi(self):
        """2. Cụm từ nghiệp vụ không bị xóa hết thành rỗng; câu hỏi không chứa chủ đề bị từ chối."""
        for q in [
            "đăng ký học phần tín chỉ",
            "điều kiện công nhận tốt nghiệp",
            "đăng ký ký túc xá",
            "học bổng khuyến khích",
        ]:
            ws = _tach_tu_chuan(q)
            ch_cum = " ".join(ws)
            cums = [c for c in CUM_KHAI_NIEM_NGHIEP_VU if c in ch_cum]
            cw = [w for w in ws if len(w) > 1 and w not in TU_DUNG_KIEM_DINH and w not in TU_VUNG_THE_CHE_DUNG_CHUNG]
            self.assertTrue(bool(cums or cw), f"Câu hỏi nghiệp vụ '{q}' bị rỗng ngữ nghĩa!")

        ok_empty, _ = BoDanhGiaCanCu._kiem_tra_can_cu_ngu_nghia(
            "Xin chào nhà trường ạ",
            [{"noi_dung": "Thông báo chung của nhà trường.", "so_hieu": "1710/QĐ-ĐHCNGTVT", "diem_rerank": 0.9}],
        )
        self.assertFalse(ok_empty, "Câu hỏi không có chủ đề/hành động nghiệp vụ phải bị từ chối!")

    def test_03_trich_dan_khong_dung_cau_tra_loi_qa_lam_bang_chung(self):
        """3. Trích dẫn chỉ dùng nội dung đoạn nguồn thực tế; nếu chưa liên kết chunk thì không tạo trích dẫn giả từ cau_tra_loi."""
        cau_tra_loi_qa = "Câu trả lời Q&A tự viết không phải trích lục văn bản gốc."
        uv_no_chunk = chuan_hoa_ung_vien_qa({
            "ma_qa": uuid.uuid4(),
            "cau_hoi": "Hỏi test",
            "cau_tra_loi": cau_tra_loi_qa,
            "noi_dung_nguon_thuc_te": "",
            "so_hieu": "1710/QĐ-ĐHCNGTVT",
            "ten_van_ban": "Quy chế đào tạo",
            "doan_id": None,
            "diem_khop": 1.0,
        })
        self.assertIsNone(xay_dung_trich_dan_tu_ung_vien(uv_no_chunk, 1))

        nguon_goc = "Điều 7. Đăng ký khối lượng học tập theo tín chỉ."
        uv_with_chunk = chuan_hoa_ung_vien_qa({
            "ma_qa": uuid.uuid4(),
            "cau_hoi": "Hỏi test",
            "cau_tra_loi": cau_tra_loi_qa,
            "noi_dung_nguon_thuc_te": nguon_goc,
            "so_hieu": "1710/QĐ-ĐHCNGTVT",
            "ten_van_ban": "Quy chế đào tạo",
            "doan_id": uuid.uuid4(),
            "so_trang": 7,
            "diem_khop": 1.0,
        })
        td = xay_dung_trich_dan_tu_ung_vien(uv_with_chunk, 1)
        self.assertIsNotNone(td)
        self.assertIn("Điều 7", td["doan_trich_yeu"])
        self.assertNotIn("Câu trả lời Q&A tự viết", td["doan_trich_yeu"])

    def test_04_moi_citation_giu_dung_chunk_id_rieng(self):
        """4. Mỗi citation giữ đúng ma_doan (chunk_id) riêng của đoạn nguồn, không dùng chung chunk_id[0]."""
        c1, c2 = uuid.uuid4(), uuid.uuid4()
        d1 = chuan_hoa_ung_vien_doan({
            "ma_doan": c1,
            "tai_lieu_id": uuid.uuid4(),
            "ten_tai_lieu": "Quy chế đào tạo 1710",
            "so_hieu": "1710/QĐ-ĐHCNGTVT",
            "nhan_phien_ban": "1.0",
            "so_trang": 8,
            "noi_dung": "Điều 7 khoản 3. Sinh viên được rút bớt học phần trong phạm vi 02 tuần kể từ khi bắt đầu học kỳ chính.",
            "diem_rerank": 0.91,
        })
        d2 = chuan_hoa_ung_vien_doan({
            "ma_doan": c2,
            "tai_lieu_id": uuid.uuid4(),
            "ten_tai_lieu": "Quy định một cửa 845",
            "so_hieu": "845/QĐ-ĐHCNGTVT-VP",
            "nhan_phien_ban": "1.0",
            "so_trang": 1,
            "noi_dung": "Thủ tục rút bớt học phần và bảo lưu thực hiện trực tuyến trên Cổng một cửa điện tử theo quy định học vụ.",
            "diem_rerank": 0.90,
        })
        BoDanhGiaCanCu.cap_nhat_tri_thuc_kho([d1, d2])
        bo_sinh = BoSinhTemplateCoBan()
        _, trang_thai, tds = bo_sinh.sinh_cau_tra_loi(
            "Thủ tục rút bớt học phần thực hiện thế nào?",
            [d1, d2],
            doi_tuong="SINH_VIEN",
            pham_vi_cho_phep=["CONG_KHAI"],
        )
        self.assertEqual(trang_thai, "DA_TRA_LOI")
        self.assertGreaterEqual(len(tds), 1)
        self.assertLessEqual(len(tds), 2)
        for td in tds:
            self.assertIn(td["ma_doan"], {c1, c2})
        if len(tds) == 2:
            self.assertNotEqual(tds[0]["ma_doan"], tds[1]["ma_doan"])

    def test_05_nhanh_nhieu_y_dinh_khong_bypass_answerability(self):
        """5. Nhánh nhiều ý định phải kiểm định từng vế qua BoDanhGiaCanCu (không tin điểm BM25 > 0 đơn thuần)."""
        ve_ao = "điều kiện mở lớp bay vũ trụ"
        doan_nhieu = [
            chuan_hoa_ung_vien_doan({
                "ma_doan": uuid.uuid4(),
                "ten_tai_lieu": "Quy chế đào tạo",
                "so_hieu": "1710/QĐ-ĐHCNGTVT",
                "so_trang": 3,
                "noi_dung": "Điều kiện mở lớp học phần tối thiểu 20 sinh viên.",
                "diem_bm25": 4.2,
                "diem_rerank": 0.25,
            })
        ]
        ok, _, _ = BoDanhGiaCanCu.kiem_tra_muc_do_ho_tro(
            ve_ao, doan_nhieu, doi_tuong="SINH_VIEN", pham_vi_cho_phep=["CONG_KHAI"]
        )
        self.assertFalse(ok, "Vế OOS trong câu hỏi đa ý định không được bypass Answerability!")

    def test_06_doi_tuong_can_bo_khong_cap_quyen_noi_bo(self):
        """6. Thay doi_tuong='CAN_BO' trên giao diện nhưng pham_vi_cho_phep=['CONG_KHAI'] tuyệt đối không được đọc tài liệu nội bộ."""
        doan_nb = chuan_hoa_ung_vien_doan({
            "ma_doan": uuid.uuid4(),
            "ten_tai_lieu": "Quy chế chi tiêu nội bộ",
            "so_hieu": "102/QC-DHCNGTVT-NB",
            "so_trang": 1,
            "noi_dung": "Mức chi công tác phí nội bộ dành cho cán bộ UTT.",
            "pham_vi_truy_cap": "NOI_BO_CAN_BO",
            "trang_thai_xac_minh": "DA_XAC_MINH",
            "trang_thai_hieu_luc": "DA_XAC_MINH_HIEU_LUC",
            "diem_rerank": 0.95,
        })
        filtered = loc_bao_mat_va_xac_minh([doan_nb], pham_vi_cho_phep=["CONG_KHAI"])
        self.assertEqual(filtered, [])

        ok, _, valid = BoDanhGiaCanCu.kiem_tra_muc_do_ho_tro(
            "Mức chi công tác phí theo quy chế 102 là bao nhiêu?",
            [doan_nb],
            doi_tuong="CAN_BO",  # Giả lập người dùng chọn CAN_BO trên UI
            pham_vi_cho_phep=["CONG_KHAI"],  # JWT thực tế chỉ có quyền công khai
        )
        self.assertFalse(ok)
        self.assertEqual(valid, [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
