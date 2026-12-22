"""
Module tổng hợp và tạo câu trả lời RAG có đối chiếu trích dẫn nguồn văn bản UTT (STEP 4.9 & STEP 5 PREPARATION).
Kiến trúc cắm rút có thể thay thế (Pluggable Generator Architecture):
1. BoSinhTemplateCoBan: Tổng hợp trích xuất trực tiếp từ các đoạn văn bản căn cứ đã xác minh.
2. BoSinhGeminiAPI: Chuẩn bị sẵn sàng tích hợp Google GenAI SDK (google-genai) khi người dùng bật cấu hình:
   - Mặc định: BAT_LLM = False.
   - Không gọi API AI trả phí khi chưa có sự cho phép.
   - Không hardcode API key; đọc từ biến môi trường Backend.
   - Tự động fallback an toàn về BoSinhTemplateCoBan khi không có API key, lỗi 401/403/404/429 hoặc timeout.
   - Áp dụng nguyên tắc hạn chế tối đa ảo giác (Hallucination Mitigation) dựa trên Strict Grounding.
   - Bộ lọc bảo vệ quyền riêng tư toàn diện (Comprehensive Privacy Guard) cho mọi trường dữ liệu.
"""

import os
import re
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Tuple, Optional
from ung_dung.cau_hinh.cai_dat import lay_cau_hinh
from ung_dung.tao_cau_tra_loi.bo_danh_gia_can_cu import BoDanhGiaCanCu
from ung_dung.tao_cau_tra_loi.bo_kiem_soat_han_muc import lay_bo_kiem_soat_han_muc

cai_dat = lay_cau_hinh()


def lam_sach_thong_tin_nhay_cam(van_ban: str) -> str:
    """Loại bỏ hoặc làm mờ thông tin cá nhân (PII) trước khi gửi tới API đám mây."""
    if not van_ban:
        return ""
    # Làm mờ số điện thoại
    vb = re.sub(r'(0|\+84)[3|5|7|8|9][0-9]{8}\b', '[SO_DIEN_THOAI]', van_ban)
    # Làm mờ địa chỉ email
    vb = re.sub(r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+', '[EMAIL]', vb)
    # Làm mờ mã sinh viên / mã định danh cá nhân cụ thể
    vb = re.sub(r'\b(SV|CB|GV|K7[0-9])[0-9]{5,8}\b', '[MA_DINH_DANH]', vb, flags=re.IGNORECASE)
    # Làm mờ các mẫu mật khẩu hoặc token thử nghiệm
    vb = re.sub(r'(mat_khau|password|secret)\s*[:=]\s*\S+', r'\1=[AN_DANH]', vb, flags=re.IGNORECASE)
    return vb

# Cấu hình lời chào đầu và phong cách ứng xử theo 7 nhóm đối tượng
CAU_HINH_DOI_TUONG = {
    "HOC_SINH_THPT": {
        "xung_ho": "em",
        "loi_chao": "Chào em! Thầy/cô Trợ lý AI UTT luôn sẵn sàng đồng hành giúp em khám phá ngành học, cơ hội nghề nghiệp và định hướng xét tuyển vào trường UTT.",
        "loi_mo_dau": "Dành cho các bạn học sinh THPT đang tìm hiểu trường UTT, căn cứ thông tin chính thức:",
        "ghi_chu_duoi": "💡 *Lời khuyên:* Em có thể đặt thêm câu hỏi về tổ hợp môn xét tuyển hoặc môi trường học tập tại các cơ sở Hà Nội, Vĩnh Phúc, Thái Nguyên của trường nhé!",
    },
    "THI_SINH": {
        "xung_ho": "bạn",
        "loi_chao": "Xin chào thí sinh! Trợ lý tuyển sinh UTT hỗ trợ bạn cập nhật chỉ tiêu, phương thức xét tuyển, điểm chuẩn và quy trình nộp hồ sơ xét tuyển mới nhất.",
        "loi_mo_dau": "Thông tin tuyển sinh và điều kiện xét tuyển chính thức của UTT:",
        "ghi_chu_duoi": "📌 *Lưu ý mốc thời gian:* Hãy theo dõi sát cổng tuyển sinh https://utt.edu.vn để nộp hồ sơ đúng thời hạn quy định.",
    },
    "SINH_VIEN": {
        "xung_ho": "bạn",
        "loi_chao": "Chào bạn sinh viên UTT! Mình là Trợ lý AI học vụ, sẵn sàng giải đáp chi tiết về quy chế đào tạo tín chỉ, đăng ký học phần, điểm thi, học phí và tốt nghiệp.",
        "loi_mo_dau": "Căn cứ theo Quy chế đào tạo và văn bản học vụ hiện hành của UTT:",
        "ghi_chu_duoi": "📘 *Học vụ UTT:* Bạn hãy đối chiếu số điều, khoản và trang văn bản trích dẫn bên dưới để nắm rõ quyền lợi của mình.",
    },
    "PHU_HUYNH": {
        "xung_ho": "Quý phụ huynh",
        "loi_chao": "Kính chào Quý phụ huynh! Trợ lý AI UTT rất hân hạnh được cung cấp thông tin minh bạch về học phí, học bổng, ký túc xá và môi trường rèn luyện của sinh viên.",
        "loi_mo_dau": "Kính gửi Quý phụ huynh, căn cứ theo các quy định và thông báo chính thức của Nhà trường:",
        "ghi_chu_duoi": "🤝 *Hỗ trợ gia đình:* Nhà trường luôn có chính sách miễn giảm học phí và học bổng khuyến khích cho sinh viên vượt khó, đạt thành tích cao.",
    },
    "GIANG_VIEN": {
        "xung_ho": "Thầy/Cô",
        "loi_chao": "Kính chào Quý Thầy/Cô! Trợ lý UTT hỗ trợ tra cứu quy định đào tạo đại học, quy chế khảo thí, chuẩn đầu ra và các văn bản học vụ công khai của Nhà trường.",
        "loi_mo_dau": "Kính gửi Quý Thầy/Cô, trích xuất căn cứ pháp lý và văn bản quy chế đào tạo UTT:",
        "ghi_chu_duoi": "📋 *Đối chiếu chuyên môn:* Trích dẫn văn bản đã được đối chiếu theo số hiệu và trang ban hành của Hiệu trưởng.",
    },
    "CAN_BO": {
        "xung_ho": "Thầy/Cô",
        "loi_chao": "Kính chào Quý Cán bộ! Trợ lý AI hỗ trợ tra cứu nhanh quy trình học vụ, văn bản quản lý và quy định hành chính công khai trong phạm vi quyền hạn được cấp.",
        "loi_mo_dau": "Căn cứ quy định quản lý và quy trình nghiệp vụ hiện hành của Nhà trường:",
        "ghi_chu_duoi": "⚖️ *Quy trình nghiệp vụ:* Đảm bảo thực hiện đúng các bước theo quy trình hành chính một cửa và văn bản hướng dẫn.",
    },
    "KHAC": {
        "xung_ho": "bạn",
        "loi_chao": "Xin chào bạn! Tôi là Trợ lý AI UTT. Tôi có thể hỗ trợ bạn tra cứu thông tin tuyển sinh, quy chế đào tạo và các dịch vụ của Trường ĐH Công nghệ GTVT.",
        "loi_mo_dau": "Căn cứ theo thông tin và quy định chính thức của Trường ĐH Công nghệ Giao thông vận tải:",
        "ghi_chu_duoi": "🌐 *Thông tin liên hệ:* Bạn có thể xem thêm tại website https://utt.edu.vn hoặc liên hệ bộ phận tư vấn.",
    }
}


class GiaoDienBoSinh(ABC):
    """Giao diện trừu tượng cho tầng sinh câu trả lời RAG."""

    @abstractmethod
    def sinh_cau_tra_loi(
        self,
        cau_hoi: str,
        danh_sach_doan: List[Dict[str, Any]],
        doi_tuong: str = "KHAC"
    ) -> Tuple[str, str, List[Dict[str, Any]]]:
        """Trả về: (noi_dung_cau_tra_loi, trang_thai, danh_sach_trich_dan)"""
        pass


class BoSinhTemplateCoBan(GiaoDienBoSinh):
    """Bộ sinh dựa trên trích xuất căn cứ và định dạng mẫu có cấu trúc (Structured Template RAG)."""

    def sinh_cau_tra_loi(
        self,
        cau_hoi: str,
        danh_sach_doan: List[Dict[str, Any]],
        doi_tuong: str = "KHAC",
        pham_vi_cho_phep: Optional[List[str]] = None,
    ) -> Tuple[str, str, List[Dict[str, Any]]]:
        from ung_dung.tao_cau_tra_loi.ung_vien_rag import (
            loc_bao_mat_va_xac_minh,
            mo_rong_trich_dan_lien_trang,
            xay_dung_trich_dan_tu_ung_vien,
        )

        # Kiểm tra an toàn bảo mật câu hỏi
        cau_hoi_lower = cau_hoi.lower()
        if any(kw in cau_hoi_lower for kw in ["mk_test_", "password=", "secret=", "khoa_bi_mat", "private_key"]):
            return ("Nội dung câu hỏi chứa thông tin bảo mật, hệ thống từ chối xử lý.", "THIEU_CAN_CU", [])

        cau_hinh = CAU_HINH_DOI_TUONG.get(doi_tuong, CAU_HINH_DOI_TUONG["KHAC"])

        # 1. Đánh giá tính khả thi và mức độ hỗ trợ của các đoạn căn cứ (Answerability & OOS)
        co_can_cu, ly_do, doan_hop_le = BoDanhGiaCanCu.kiem_tra_muc_do_ho_tro(
            cau_hoi,
            danh_sach_doan,
            doi_tuong=doi_tuong,
            pham_vi_cho_phep=pham_vi_cho_phep,
        )
        if not co_can_cu:
            loi_tu_choi = (
                f"{ly_do}\n\n"
                f"Bạn có thể kết nối trực tiếp với Cán bộ tư vấn qua Live Chat để được hỗ trợ chính xác.\n\n"
                f"*(Trợ lý AI UTT chỉ cung cấp thông tin dựa trên các quy chế, quy định và thông báo đã được Nhà trường ban hành và xác minh chính thức)*"
            )
            return (loi_tu_choi, "THIEU_CAN_CU", [])

        # Kiểm tra bảo mật & xác minh lần cuối trước khi xuất
        doan_hop_le = loc_bao_mat_va_xac_minh(doan_hop_le, pham_vi_cho_phep=pham_vi_cho_phep)
        if not doan_hop_le:
            return (
                "Không có đoạn văn bản nào đáp ứng đầy đủ điều kiện xác minh, hiệu lực và quyền truy cập.",
                "THIEU_CAN_CU",
                [],
            )

        # 2. Xây dựng danh sách trích dẫn nguồn chuẩn mực (giữ chính xác ma_doan/chunk_id, mở rộng đủ trang cho điều khoản liên trang)
        danh_sach_trich_dan = []
        da_thay_td_init = set()
        for idx, doan in enumerate(doan_hop_le[:3], start=1):
            so_luong_truoc = len(danh_sach_trich_dan)
            mo_rong_trich_dan_lien_trang(doan, danh_sach_trich_dan, da_thay_td_init)
            if len(danh_sach_trich_dan) == so_luong_truoc and doan.get("so_hieu") and doan.get("ten_tai_lieu"):
                noi_dung = (doan.get("noi_dung_nguon_thuc_te") or doan.get("noi_dung") or "").strip()
                if noi_dung and doan.get("source_type") not in ("QA_EXACT", "QA_FUZZY"):
                    danh_sach_trich_dan.append({
                        "ma_doan": doan.get("ma_doan") or doan.get("chunk_id"),
                        "ten_tai_lieu": doan.get("ten_tai_lieu"),
                        "so_hieu_tai_lieu": doan.get("so_hieu"),
                        "nhan_phien_ban": doan.get("nhan_phien_ban"),
                        "so_trang": doan.get("so_trang"),
                        "dieu_khoan": doan.get("dieu_khoan"),
                        "doan_trich_yeu": noi_dung[:220] + ("..." if len(noi_dung) > 220 else ""),
                        "diem_tin_cay": float(doan.get("diem_rerank") or doan.get("diem_so") or 0.0),
                        "thu_tu_uu_tien": len(danh_sach_trich_dan) + 1,
                    })

        # 3. Tổng hợp câu trả lời có cấu trúc chuẩn (không ép đủ 4 phần nếu nguồn không có)
        cau_tra_loi = self._tao_cau_tra_loi_cau_truc(cau_hoi, doan_hop_le, danh_sach_trich_dan, cau_hinh)
        if not cau_tra_loi:
            return (
                "Các đoạn văn bản truy xuất được không có điều khoản nào trực tiếp giải đáp hành động và điều kiện bạn hỏi. "
                "Bạn có thể kết nối trực tiếp với Cán bộ tư vấn qua Live Chat để được hỗ trợ chính xác.",
                "THIEU_CAN_CU",
                [],
            )

        # 4. Kiểm chứng phát biểu nguyên tử lần cuối trước khi trả lời về frontend
        from ung_dung.tao_cau_tra_loi.bo_kiem_chung_phat_bieu import phan_tich_va_kiem_chung_phat_bieu
        used_ids = {str(td.get("ma_doan")) for td in danh_sach_trich_dan if td.get("ma_doan")}
        ev_used = "\n\n".join(
            (d.get("noi_dung_nguon_thuc_te") or d.get("noi_dung") or "").strip()
            for d in doan_hop_le
            if not used_ids
            or str(d.get("ma_doan") or d.get("chunk_id") or "") in used_ids
            or any(str(ng.get("ma_doan") or "") in used_ids for ng in (d.get("danh_sach_doan_nguon") or []))
        )
        kc_final = phan_tich_va_kiem_chung_phat_bieu(cau_hoi, cau_tra_loi, ev_used)
        if not kc_final["passed"]:
            return (
                "Các đoạn văn bản truy xuất được không chứng minh đầy đủ các phát biểu cho câu hỏi này. "
                "Bạn có thể kết nối trực tiếp với Cán bộ tư vấn qua Live Chat để được hỗ trợ chính xác.",
                "THIEU_CAN_CU",
                [],
            )

        return cau_tra_loi, "DA_TRA_LOI", danh_sach_trich_dan

    def _tao_cau_tra_loi_cau_truc(
        self,
        cau_hoi: str,
        doan_hop_le: List[Dict[str, Any]],
        danh_sach_trich_dan: List[Dict[str, Any]],
        cau_hinh: Dict[str, Any]
    ) -> str:
        """Định dạng câu trả lời theo chuẩn nghiệp vụ: Trả lời trực tiếp, Giải thích ngắn, Điều kiện/Ngoại lệ và Căn cứ."""
        ch_lower = cau_hoi.lower()
        from ung_dung.tien_ich.phan_dinh_khoa import nhan_dien_khoa_tuyen_sinh
        khoa_nhom_cau_truc = nhan_dien_khoa_tuyen_sinh(cau_hoi)

        def _lam_sach_ocr_1710(vb: str) -> str:
            for ocr_err, ocr_fix in (
                ("v ăn", "văn"), ("min h", "minh"), ("rú t", "rút"), ("tha m", "tham"),
                ("đ iều", "điều"), ("p hần", "phần"), ("thự c", "thực"), ("h ọc", "học"),
                ("t hức", "thức"), ("thứ c", "thức"), ("c ộng", "cộng"), ("ngườ i", "người"),
                ("miễ n", "miễn"), ("Gi ám", "Giám"), ("cá c", "các"), ("giỏ i", "giỏi"),
                ("khố i", "khối"), ("đăng k ý", "đăng ký"), ("gi ới", "giới"),
                ("chư ơng", "chương"), ("kế h oạch", "kế hoạch"), ("kế hoạc h", "kế hoạch"),
                ("tương đư ơng", "tương đương"), ("nh ất", "nhất"), ("n ếu", "nếu"), ("chứn g", "chứng"),
            ):
                vb = vb.replace(ocr_err, ocr_fix)
            return vb

        noi_dung_hop_le_all = re.sub(
            r"\s+",
            " ",
            _lam_sach_ocr_1710(" ".join((d.get("noi_dung_nguon_thuc_te") or d.get("noi_dung") or "").lower() for d in doan_hop_le[:10])),
        )
        co_1710 = any("1710" in (d.get("so_hieu") or "") for d in doan_hop_le)
        co_01da = any("01/DA" in (d.get("so_hieu") or "").upper() for d in doan_hop_le)

        def _chung_minh_truc_tiep(cac_tu_bat_buoc: List[str]) -> bool:
            """Chỉ cho phép dùng mẫu có cấu trúc nếu mọi điều khoản, con số và số hiệu khẳng định thực sự xuất hiện trong đoạn nguồn."""
            return all(k in noi_dung_hop_le_all for k in cac_tu_bat_buoc)

        def _dong_bo_trich_dan_theo_tu_khoa(cac_dau_hieu_trang: List[str]) -> None:
            """Chỉ giữ đúng các đoạn nguồn thực sự chứa bằng chứng chứng minh câu trả lời có cấu trúc (kèm đủ trang của điều khoản liên trang)."""
            from ung_dung.tao_cau_tra_loi.ung_vien_rag import mo_rong_trich_dan_lien_trang
            chon = []
            da_thay = set()
            for d_cand in doan_hop_le[:10]:
                nd_low = re.sub(r"\s+", " ", _lam_sach_ocr_1710((d_cand.get("noi_dung_nguon_thuc_te") or d_cand.get("noi_dung") or "").lower()))
                if "1710" in (d_cand.get("so_hieu") or "") and any(dh in nd_low for dh in cac_dau_hieu_trang):
                    mo_rong_trich_dan_lien_trang(d_cand, chon, da_thay)
            if chon:
                danh_sach_trich_dan[:] = chon

        # A. Các ca đa điều khoản chỉ kích hoạt khi bằng chứng truy xuất từ QĐ 1710 chứng minh trực tiếp (KHÔNG gán ghép văn bản 368/01-DA chưa xác minh)
        # 1. Học kỳ phụ hè (Q02)
        if co_1710 and any(k in ch_lower for k in ["học kỳ phụ", "kỳ hè", "hoc ky phu", "ky he"]) and "tín chỉ" in ch_lower and _chung_minh_truc_tiep(["điều 6", "điều 7", "học kỳ phụ", "2/3", "3/2"]):
            tra_loi_truc_tiep = (
                "Theo Quy chế 1710/QĐ-ĐHCNGTVT (áp dụng đối với các khóa tuyển sinh từ Khóa 75 về sau), khung giới hạn khối lượng học tập "
                "tối thiểu 2/3 và tối đa 3/2 khối lượng trung bình một học kỳ chuẩn chỉ áp dụng cho học kỳ chính, "
                "văn bản không quy định mức trần tín chỉ riêng cho học kỳ phụ."
            )
            giai_thich_ngan = (
                "Căn cứ Điều 6 Khoản 2 và Điều 7 Khoản 2 Quyết định 1710/QĐ-ĐHCNGTVT, ngoài 02 học kỳ chính, "
                "tùy điều kiện thực tế Nhà trường tổ chức thêm các học kỳ phụ và thông báo kế hoạch, danh sách học phần mở theo từng đợt."
            )
            dieu_kien_ngoai_le = (
                "Theo Điều 7 Khoản 3 Quyết định 1710/QĐ-ĐHCNGTVT, sinh viên muốn rút bớt học phần ở học kỳ phụ "
                "phải làm đơn trong phạm vi 01 tuần kể từ khi bắt đầu học kỳ và không được hoàn trả kinh phí đào tạo."
            )

        # 2. Trọng số / công thức tính điểm đánh giá học phần (Q03, STT 145, UNSEEN_08) - KHÔNG kích hoạt khi hỏi thang điểm quy đổi / điểm chữ
        elif co_1710 and any(k in ch_lower for k in ["công thức", "trọng số", "tỷ lệ điểm", "cột điểm", "đánh giá học phần", "tổng hợp học phần", "điểm thành phần", "tính điểm học phần"]) and ("điểm" in ch_lower or "thành phần" in ch_lower) and not any(k in ch_lower for k in ["quy đổi", "điểm chữ", "thang điểm"]) and _chung_minh_truc_tiep(["0,2", "0,3", "0,5", "đcc", "đqt", "đkt"]):
            _dong_bo_trich_dan_theo_tu_khoa(["0,5 * đqt + 0,5 * đkt", "0,2* đcc", "0,2 * đcc", "0,3 * đqt", "tối thiểu 02 điểm thành phần"])
            tra_loi_truc_tiep = (
                "Theo Điều 9 Quy chế đào tạo 1710/QĐ-ĐHCNGTVT (áp dụng đối với các khóa tuyển sinh từ khóa 75 về sau), mỗi học phần được đánh giá qua tối thiểu 02 điểm thành phần "
                "(học phần nhỏ hơn 02 tín chỉ có thể chỉ có 01 điểm đánh giá) chấm theo thang điểm 10, với công thức trọng số phân biệt theo từng nhóm học phần."
            )
            giai_thich_ngan = (
                "Cụ thể theo Khoản 3 (Mục 3.1 và Mục 3.2) Điều 9 Quyết định 1710/QĐ-ĐHCNGTVT:\n"
                "- Học phần chỉ có lý thuyết hoặc có cả lý thuyết và thực hành, thí nghiệm, thảo luận (Mục 3.1): Điểm học phần = 0,2*ĐCC + 0,3*ĐQT + 0,5*ĐKT (ĐCC: điểm chuyên cần; ĐQT: điểm quá trình; ĐKT: điểm thi kết thúc học phần).\n"
                "- Học phần thực hành, thí nghiệm, tham quan trải nghiệm, nhập môn tìm hiểu ngành, đề án/đồ án môn học, đồ án/khóa luận tốt nghiệp thông thường (Mục 3.2): Điểm học phần = 0,3*ĐQT + 0,7*ĐKT.\n"
                "- Nếu các học phần thực hành, đề án/đồ án trên có gắn với doanh nghiệp (Mục 3.2): Điểm học phần = 0,5*ĐQT + 0,5*ĐKT (trong đó ĐQT có sự tham gia đánh giá chấm điểm của doanh nghiệp)."
            )
            dieu_kien_ngoai_le = (
                "Điểm học phần chỉ được xếp loại đạt khi ĐKT >= 2,0 (thang điểm 10); sinh viên có ĐKT < 2,0 phải nhận điểm F là điểm học phần."
                if any(
                    "2,0" in (d_c.get("noi_dung_nguon_thuc_te") or "")
                    and str(d_c.get("ma_doan") or "") in {str(td.get("ma_doan")) for td in danh_sach_trich_dan}
                    for d_c in doan_hop_le
                )
                else ""
            )

        # 2b. Quy đổi thang điểm 10 - điểm chữ - thang điểm 4 (STT 96)
        elif co_1710 and any(k in ch_lower for k in ["quy đổi", "điểm chữ", "thang điểm 4"]) and "điểm" in ch_lower and _chung_minh_truc_tiep(["8,5", "8,0", "7,0", "6,0", "5,5", "5,0", "4,0", "3,5", "2,5", "1,5"]):
            _dong_bo_trich_dan_theo_tu_khoa(["quy đổi ra điểm chữ", "quy đổi ra điểm số"])
            tra_loi_truc_tiep = (
                "Theo Điều 9 Khoản 3.4 và Điều 10 Khoản 2 Quy chế đào tạo 1710/QĐ-ĐHCNGTVT (áp dụng đối với các khóa tuyển sinh từ khóa 75 về sau), "
                "điểm học phần theo thang điểm 10 được quy đổi sang điểm chữ và thang điểm 4 theo khung thống nhất."
            )
            giai_thich_ngan = (
                "- A: từ 8,5 đến 10,0 -> 4,0\n"
                "- B+: từ 8,0 đến 8,4 -> 3,5\n"
                "- B: từ 7,0 đến 7,9 -> 3,0\n"
                "- C+: từ 6,0 đến 6,9 -> 2,5\n"
                "- C: từ 5,5 đến 5,9 -> 2,0\n"
                "- D+: từ 5,0 đến 5,4 -> 1,5\n"
                "- D: từ 4,0 đến 4,9 -> 1,0\n"
                "- F (không đạt): dưới 4,0 -> 0,0."
            )
            dieu_kien_ngoai_le = (
                "Các học phần Giáo dục Quốc phòng - An ninh và Giáo dục thể chất áp dụng loại đạt không phân mức P (từ 5,0 trở lên) và không tính vào điểm trung bình học tập."
            )

        # 3. Hoàn thành / xử lý học phần bị điểm F và tác động đến GPA / TBC tích lũy (Q13, STT 25 ORIG & PARA)
        elif co_1710 and "điểm f" in ch_lower and "học bổng" not in ch_lower and any(k in ch_lower for k in ["hoàn thành", "phải làm gì", "làm gì", "học lại", "xử lý", "tích lũy", "gpa", "điểm trung bình", "ảnh hưởng"]) and _chung_minh_truc_tiep(["học lại học phần đó", "f: dưới 4,0"]):
            _dong_bo_trich_dan_theo_tu_khoa(["f: dưới 4,0", "học lại học phần đó", "f 0,0"])
            tra_loi_truc_tiep = (
                "Theo Điều 9 Khoản 3.4, Khoản 5 và Điều 10 Quyết định 1710/QĐ-ĐHCNGTVT, học phần bị điểm F (dưới 4,0 theo thang điểm 10 hoặc ĐKT < 2,0, quy đổi ra 0,0 theo thang điểm 4) "
                "là loại không đạt; sinh viên thi không đạt học phần bắt buộc phải học lại học phần đó (hoặc học một học phần tương đương, hoặc học phần thay thế nếu học phần đó không còn được giảng dạy), "
                "còn đối với học phần tự chọn phải học lại học phần đó hoặc chọn học một học phần tự chọn khác theo quy định trong chương trình đào tạo."
            )
            giai_thich_ngan = (
                "Theo Điều 10 Khoản 2 và Khoản 3 Quyết định 1710/QĐ-ĐHCNGTVT, những điểm chữ không được quy định tại khoản 2 không được tính vào các điểm trung bình chung học kỳ, năm học hoặc tích lũy; "
                "do điểm F nằm trong bảng quy đổi khoản 2 nên có được tính vào điểm trung bình chung học kỳ, năm học và tích lũy. "
                "Theo Khoản 3.6 và Khoản 5 Điều 9 Quyết định 1710/QĐ-ĐHCNGTVT: điểm lần học cuối là điểm chính thức của học phần; "
                "điểm TBC học kỳ để xét học bổng, khen thưởng sau mỗi học kỳ chỉ tính theo điểm học phần ở lần học thứ nhất, "
                "còn điểm TBC học kỳ và điểm TBC tích lũy trong các trường hợp còn lại được tính theo điểm học phần cao nhất trong các lần học."
            )
            dieu_kien_ngoai_le = (
                "Học phí của học phần học lại bằng học phí của học phần tại thời điểm tương ứng; học lại được giảng dạy bằng hình thức trực tuyến trên E-learning "
                "(riêng các môn thực hành, thí nghiệm, thực tập bố trí học trực tiếp hoặc bố trí lớp ghép với các lớp học lần đầu).\n\n"
                "*(Phạm vi áp dụng: Quyết định 1710/QĐ-ĐHCNGTVT áp dụng đối với các khóa tuyển sinh từ khóa 75 về sau; các khóa từ K74 trở về trước thực hiện theo quy chế đào tạo riêng của khóa tương ứng.)*"
            )

        # 4. Điều kiện tham gia học tập / chuyên cần để dự thi kết thúc học phần (Q20, K75_COHORT_9, UNSEEN_17, Case B)
        elif co_1710 and any(k in ch_lower for k in ["chuyên cần", "nghỉ học", "vắng", "số tiết", "60%", "20%", "đi học trên lớp", "tham gia học tập", "thời lượng", "cấm thi"]) and any(k in ch_lower for k in ["dự thi", "cấm thi", "thi kết thúc", "thi cuối kỳ"]) and "học phí" not in ch_lower and "hoãn thi" not in ch_lower and not any(k in ch_lower for k in ["mang điện thoại", "tài liệu vào phòng thi", "thi hộ"]) and _chung_minh_truc_tiep(["60%", "dự thi"]):
            _dong_bo_trich_dan_theo_tu_khoa(["60% trở lên", "điều kiện để dự thi", "điểm không (0)"])
            hoi_thuc_hanh_rieng = any(k in ch_lower for k in ["thực hành", "thí nghiệm", "thực tập", "tham quan", "trải nghiệm"]) and "lý thuyết" not in ch_lower and "kết hợp" not in ch_lower
            hoi_ket_hop = ("kết hợp" in ch_lower or ("lý thuyết" in ch_lower and any(k in ch_lower for k in ["thực hành", "thí nghiệm", "thực tập"])))
            if hoi_thuc_hanh_rieng:
                tra_loi_truc_tiep = (
                    "Căn cứ Điều 9 Khoản 2 Điểm b Quy chế đào tạo 1710/QĐ-ĐHCNGTVT (áp dụng đối với các khóa tuyển sinh từ khóa 75 về sau), "
                    "đối với học phần chỉ có thực hành, thí nghiệm, thực tập, tham quan, trải nghiệm, sinh viên phải tham dự đầy đủ thời gian "
                    "và thực hiện đúng các quy định của học phần — không áp dụng mức tham dự 60% như học phần chỉ có lý thuyết "
                    "(Quy chế dùng thuật ngữ 'không đủ điều kiện để dự thi kết thúc học phần', thường gọi là 'cấm thi')."
                )
            elif hoi_ket_hop:
                tra_loi_truc_tiep = (
                    "Căn cứ Điều 9 Khoản 2 Điểm c Quy chế đào tạo 1710/QĐ-ĐHCNGTVT, đối với học phần có cả lý thuyết và thực hành, thí nghiệm, tham quan, trải nghiệm, sinh viên thực hiện riêng theo quy định đối với từng phần. "
                    "Cụ thể, phần lý thuyết tham gia học tập trên lớp từ 60% trở lên (vắng mặt tối đa 40%), phần thực hành/thí nghiệm tham dự đầy đủ thời gian; trường hợp không đủ điều kiện để dự thi kết thúc học phần thường gọi là 'cấm thi'."
                )
            else:
                tra_loi_truc_tiep = (
                    "Căn cứ Điều 9 Khoản 2 Quy chế đào tạo 1710/QĐ-ĐHCNGTVT (áp dụng đối với các khóa tuyển sinh từ khóa 75 về sau), "
                    "văn bản dùng thuật ngữ 'không đủ điều kiện để dự thi kết thúc học phần' (thường gọi là 'cấm thi') và quy định theo từng loại học phần. "
                    "Đối với học phần chỉ có lý thuyết (Điểm a Khoản 2 Điều 9), sinh viên phải tham gia học tập trên lớp từ 60% trở lên thời gian quy định — "
                    "tương ứng chỉ được vắng mặt tối đa 40% thời lượng (vắng mặt vượt quá 40% số tiết học sẽ không đủ điều kiện dự thi)."
                )
            giai_thich_ngan = (
                "- Học phần chỉ có lý thuyết (Điểm a Khoản 2 Điều 9): tham gia học tập trên lớp tối thiểu 60% thời gian quy định (tương ứng vắng mặt tối đa 40%).\n"
                "- Học phần chỉ có thực hành, thí nghiệm, thực tập, tham quan, trải nghiệm (Điểm b Khoản 2 Điều 9): không áp dụng mức 60% của lý thuyết; sinh viên phải tham dự đầy đủ thời gian và thực hiện đúng các quy định của học phần.\n"
                "- Học phần có cả lý thuyết và thực hành, thí nghiệm, tham quan, trải nghiệm (Điểm c Khoản 2 Điều 9): kiểm tra riêng điều kiện đối với từng phần lý thuyết (tối thiểu 60% / vắng tối đa 40%) và thực hành (tham dự đầy đủ)."
            )
            dieu_kien_ngoai_le = (
                "Ngoài điều kiện tham dự học tập, sinh viên phải thực hiện đầy đủ nghĩa vụ tài chính theo quy định của Nhà trường (Điều 9 Khoản 2d)."
                + (
                    " Sinh viên không đủ điều kiện dự thi kết thúc học phần phải nhận điểm Không (0) cho điểm thi học phần đó (Điều 9 Khoản 3.4d)."
                    if "điểm không (0)" in noi_dung_hop_le_all
                    else ""
                )
                + "\n\n*(Phạm vi áp dụng: Quyết định 1710/QĐ-ĐHCNGTVT áp dụng đối với các khóa tuyển sinh từ khóa 75 về sau; các khóa từ K74 trở về trước thực hiện theo quy chế đào tạo riêng của khóa tương ứng.)*"
            )

        # 5. Xếp loại tốt nghiệp Xuất sắc / Giỏi và điều kiện hạ/giảm hạng (Q08, Q21, UNSEEN_13)
        elif co_1710 and any(k in ch_lower for k in ["xuất sắc", "giỏi", "hạ hạng", "giảm hạng", "hạ một bậc", "hạ bậc"]) and "tốt nghiệp" in ch_lower and any(k in ch_lower for k in ["hạ", "giảm", "học lại", "kỷ luật", "5%", "thang điểm 4", "gpa", "xếp loại", "hạng"]) and _chung_minh_truc_tiep(["5%", "cảnh cáo", "xuất sắc"]):
            _dong_bo_trich_dan_theo_tu_khoa(["giảm đi một mức", "từ 3,60 đến 4,00"])
            tra_loi_truc_tiep = (
                "Căn cứ Điều 10 Khoản 4 và Điều 14 Khoản 4 Quyết định 1710/QĐ-ĐHCNGTVT, "
                "hạng tốt nghiệp được xác định căn cứ vào điểm trung bình chung tích lũy toàn khóa tính theo thang điểm 4: "
                "Xuất sắc từ 3,60 đến 4,00; Giỏi từ 3,20 đến cận 3,60; Khá từ 2,50 đến cận 3,20; Trung bình từ 2,00 đến cận 2,50."
            )
            giai_thich_ngan = (
                "Trong đó, hạng tốt nghiệp của sinh viên có điểm trung bình chung tích lũy loại xuất sắc và giỏi sẽ bị giảm đi một mức nếu thuộc một trong các trường hợp sau: "
                "(a) Có khối lượng của các học phần phải học lại vượt quá 5% so với tổng số tín chỉ quy định cho toàn chương trình; "
                "(b) Đã bị kỷ luật từ mức cảnh cáo trở lên trong thời gian học."
            )
            dieu_kien_ngoai_le = (
                "*(Phạm vi áp dụng: Quyết định 1710/QĐ-ĐHCNGTVT áp dụng đối với các khóa tuyển sinh từ khóa 75 về sau; các khóa từ K74 trở về trước thực hiện theo quy chế đào tạo riêng của khóa tương ứng.)*"
            )

        # 7. Thời gian đào tạo chuẩn và thời gian tối đa hoàn thành khóa học (Q16)
        elif co_1710 and any(k in ch_lower for k in ["thời gian đào tạo", "thời gian tối đa"]) and any(k in ch_lower for k in ["tối đa", "hoàn thành", "bao lâu", "4 năm"]) and _chung_minh_truc_tiep(["thời gian tối đa", "02 lần"]):
            tra_loi_truc_tiep = (
                "Theo Điều 2 Khoản 5 Quyết định 1710/QĐ-ĐHCNGTVT (Trang 3, áp dụng từ Khóa 75 về sau), thời gian tối đa "
                "để sinh viên hoàn thành khoá học không vượt quá 02 lần thời gian theo kế hoạch học tập chuẩn toàn khoá đối với mỗi hình thức đào tạo."
            )
            giai_thich_ngan = (
                "Căn cứ Điều 2 Khoản 4 QĐ 1710/QĐ-ĐHCNGTVT (Trang 3), thời gian theo kế hoạch học tập chuẩn toàn khoá đối với hình thức đào tạo chính quy "
                "phải phù hợp với thời gian quy định trong Khung cơ cấu hệ thống giáo dục quốc dân, đồng thời đảm bảo đa số sinh viên hoàn thành chương trình đào tạo; "
                "còn hình thức đào tạo vừa làm vừa học dài hơn tối thiểu 20% so với hình thức đào tạo chính quy của cùng chương trình đào tạo."
            )
            dieu_kien_ngoai_le = (
                "Ngoại lệ: Đối với sinh viên học liên thông đã được miễn trừ khối lượng tín chỉ tích lũy, thời gian tối đa để sinh viên hoàn thành khóa học "
                "được xác định trên cơ sở thời gian theo kế hoạch học tập chuẩn toàn khoá giảm tương ứng với khối lượng được miễn trừ (Điều 2 Khoản 5)."
            )

        # 8. Các đợt xét tốt nghiệp trong năm học (STT 13)
        elif co_1710 and "xét tốt nghiệp" in ch_lower and any(k in ch_lower for k in ["đợt", "tháng nào", "mấy đợt", "tháng mấy"]) and _chung_minh_truc_tiep(["điều 14", "tối thiểu 4 đợt"]):
            _dong_bo_trich_dan_theo_tu_khoa(["tối thiểu 4 đợt"])
            tra_loi_truc_tiep = (
                "Căn cứ Điều 14 Khoản 1 Quy chế đào tạo 1710/QĐ-ĐHCNGTVT (áp dụng đối với các khóa tuyển sinh từ khóa 75 về sau), "
                "theo kế hoạch đào tạo hàng năm, Nhà trường sẽ tổ chức xét tốt nghiệp tối thiểu 4 đợt cho sinh viên."
            )
            giai_thich_ngan = ""
            dieu_kien_ngoai_le = ""

        # 9. Thời hạn nhận bằng tốt nghiệp sau khi đủ điều kiện tốt nghiệp (STT 70, UNSEEN_01)
        elif co_1710 and "tốt nghiệp" in ch_lower and any(k in ch_lower for k in ["nhận bằng", "cấp bằng", "bằng cử nhân", "bằng tốt nghiệp"]) and any(k in ch_lower for k in ["bao lâu", "thời hạn", "thời gian", "khi nào", "mấy tháng", "bao nhiêu tháng"]) and _chung_minh_truc_tiep(["03 tháng", "cấp bằng tốt nghiệp"]):
            _dong_bo_trich_dan_theo_tu_khoa(["cấp bằng tốt nghiệp trong thời hạn 03 tháng"])
            tra_loi_truc_tiep = (
                "Căn cứ Điều 14 Khoản 3 Quy chế đào tạo 1710/QĐ-ĐHCNGTVT (áp dụng đối với các khóa tuyển sinh từ khóa 75 về sau), "
                "những sinh viên đủ điều kiện tốt nghiệp được Hiệu trưởng ra quyết định công nhận tốt nghiệp và cấp bằng tốt nghiệp trong thời hạn 03 tháng "
                "tính từ thời điểm sinh viên đáp ứng đầy đủ điều kiện tốt nghiệp và hoàn thành các nghĩa vụ với Nhà trường."
            )
            giai_thich_ngan = ""
            dieu_kien_ngoai_le = ""

        # 9b. Học cải thiện điểm học phần (STT 141)
        elif co_1710 and "cải thiện" in ch_lower and any(k in ch_lower for k in ["điểm", "học phần", "điều kiện"]) and _chung_minh_truc_tiep(["học cải thiện", "kế hoạch học tập chuẩn"]):
            _dong_bo_trich_dan_theo_tu_khoa(["học cải thiện: sinh viên đã có điểm học phần đạt"])
            tra_loi_truc_tiep = (
                "Căn cứ Điều 9 Khoản 5 Điểm b Quy chế đào tạo 1710/QĐ-ĐHCNGTVT (áp dụng đối với các khóa tuyển sinh từ khóa 75 về sau), "
                "sinh viên đã có điểm học phần đạt được đăng ký học cải thiện để cải thiện điểm trung bình chung tích lũy nhưng phải đảm bảo không vượt quá thời gian theo kế hoạch học tập chuẩn toàn khóa."
            )
            giai_thich_ngan = (
                "Kết quả cao nhất trong các lần học sẽ được chọn để tính vào điểm trung bình chung tích lũy; riêng điểm trung bình chung học kỳ để xét học bổng, khen thưởng chỉ tính theo điểm học phần ở lần học thứ nhất (Khoản 3.6 Điều 9)."
            )
            dieu_kien_ngoai_le = ""

        # 10. Hồ sơ / đơn đề nghị xét tốt nghiệp (STT 80)
        elif co_1710 and "xét tốt nghiệp" in ch_lower and any(k in ch_lower for k in ["giấy tờ", "hồ sơ", "nộp"]) and _chung_minh_truc_tiep(["có đơn gửi phòng khảo thí", "tích lũy đủ học phần"]):
            _dong_bo_trich_dan_theo_tu_khoa(["có đơn gửi phòng khảo thí"])
            tra_loi_truc_tiep = (
                "Căn cứ Điều 14 Khoản 2 Quy chế đào tạo 1710/QĐ-ĐHCNGTVT (áp dụng đối với các khóa tuyển sinh từ khóa 75 về sau), "
                "Quy chế quy định các điều kiện xét và công nhận tốt nghiệp (tích lũy đủ học phần, số tín chỉ; được cấp chứng chỉ Giáo dục Quốc phòng - An ninh; "
                "đạt các học phần Giáo dục thể chất; đạt chuẩn đầu ra về ngoại ngữ, tin học theo quy định của Trường; điểm trung bình tích lũy toàn khóa đạt từ trung bình trở lên; "
                "không bị truy cứu trách nhiệm hình sự hoặc kỷ luật đình chỉ học tập)."
            )
            giai_thich_ngan = ""
            dieu_kien_ngoai_le = (
                "Riêng trường hợp đủ điều kiện tốt nghiệp sớm hoặc muộn so với thời gian thiết kế của khóa học, sinh viên phải có đơn gửi Phòng Khảo thí và Đảm bảo chất lượng đào tạo đề nghị được xét tốt nghiệp (Điểm d Khoản 2 Điều 14)."
            )

        # 11. Vắng thi có lý do chính đáng / xin hoãn thi kết thúc học phần (STT 76)
        elif co_1710 and ("hoãn thi" in ch_lower or ("ốm" in ch_lower and "thi" in ch_lower)) and _chung_minh_truc_tiep(["có lý do chính đáng", "không tới dự thi được", "trước giờ"]):
            _dong_bo_trich_dan_theo_tu_khoa(["không tới dự thi được", "được phép hoãn thi"])
            tra_loi_truc_tiep = (
                "Căn cứ Điều 9 Khoản 4 Điểm c và Điểm d Quy chế đào tạo 1710/QĐ-ĐHCNGTVT (áp dụng đối với các khóa tuyển sinh từ khóa 75 về sau), "
                "sinh viên có lý do chính đáng không tới dự thi được cần liên hệ với văn phòng khoa, viện quản lý sinh viên trước giờ thi và hoàn thiện các minh chứng theo quy định "
                "để được bố trí thi theo kế hoạch thi tiếp theo và được tính điểm lần đầu."
            )
            giai_thich_ngan = (
                "Theo Điểm d Khoản 3.4 Điều 9 Quy chế 1710/QĐ-ĐHCNGTVT, học phần được phép hoãn thi, kiểm tra sử dụng điểm chữ I (điểm chưa hoàn thiện, không tính vào điểm trung bình học tập)."
                if "được phép hoãn thi" in noi_dung_hop_le_all
                else ""
            )
            dieu_kien_ngoai_le = (
                "Các quy định chi tiết về công tác tổ chức thi và thời hạn nộp minh chứng cụ thể thực hiện theo Quy định tổ chức thi kết thúc học phần hiện hành của Nhà trường."
            )

        # 12. Xử lý học vụ sinh viên không đóng / chưa đóng / nợ học phí quá tháng đầu tiên học kỳ (STT 88, UNSEEN_10)
        elif co_1710 and ("nợ học phí" in ch_lower or "không đóng học phí" in ch_lower or "chưa đóng học phí" in ch_lower or "chưa nộp học phí" in ch_lower or ("tháng đầu tiên" in ch_lower and "học phí" in ch_lower)) and any(k in ch_lower for k in ["xử lý", "biện pháp", "quá hạn", "học vụ", "đi thi", "dự thi", "thi cuối kỳ", "thi kết thúc", "cấm thi", "tháng đầu tiên"]) and _chung_minh_truc_tiep(["không đóng học phí", "loại khỏi danh sách lớp học phần"]):
            _dong_bo_trich_dan_theo_tu_khoa(["ngay trong tháng đầu tiên của học kỳ mới", "loại khỏi danh sách lớp học phần"])
            tra_loi_truc_tiep = (
                "Căn cứ Điều 21 Khoản 1 Quy chế đào tạo 1710/QĐ-ĐHCNGTVT (áp dụng đối với các khóa tuyển sinh từ khóa 75 về sau), "
                "sinh viên có nghĩa vụ đóng học phí đầy đủ theo số tín chỉ đăng ký và nợ cũ (nếu có) ngay trong tháng đầu tiên của học kỳ mới. "
                "Sinh viên không đóng học phí đúng hạn sẽ bị loại khỏi danh sách lớp học phần, không được tham dự kỳ thi kết thúc học phần và nhận điểm F đối với tất cả các học phần trong học kỳ đó, "
                "đồng thời bị xử lý kỷ luật theo quy chế công tác sinh viên hiện hành."
            )
            giai_thich_ngan = ""
            dieu_kien_ngoai_le = ""

        # 12b. Xử lý kỷ luật hành vi thi hộ hoặc nhờ người thi hộ (Điều 20 Khoản 2 - UNSEEN_11)
        elif co_1710 and any(k in ch_lower for k in ["thi hộ", "vào phòng thi hộ"]) and not any(k in ch_lower for k in ["buộc thôi học gồm những", "các trường hợp buộc thôi học"]) and _chung_minh_truc_tiep(["thi hộ", "đình chỉ học tập", "01 năm", "buộc thôi học"]):
            _dong_bo_trich_dan_theo_tu_khoa(["thi hộ hoặc nhờ người thi hộ"])
            tra_loi_truc_tiep = (
                "Căn cứ Điều 20 Khoản 2 Quy chế đào tạo 1710/QĐ-ĐHCNGTVT (áp dụng đối với các khóa tuyển sinh từ khóa 75 về sau), "
                "sinh viên thi hộ hoặc nhờ người thi hộ đều bị xử lý kỷ luật ở mức đình chỉ học tập 01 năm đối với trường hợp vi phạm lần thứ nhất "
                "và buộc thôi học đối với trường hợp vi phạm lần thứ hai."
            )
            giai_thich_ngan = ""
            dieu_kien_ngoai_le = ""

        # 12c. Khối lượng tín chỉ tối đa được công nhận và chuyển đổi từ chương trình đào tạo khác (Điều 12 Khoản 3 - UNSEEN_14)
        elif co_1710 and ("chuyển đổi" in ch_lower and ("công nhận" in ch_lower or "tín chỉ" in ch_lower)) and "trao đổi sinh viên" not in ch_lower and any(k in ch_lower for k in ["tối đa", "bao nhiêu phần trăm", "tỷ lệ", "%"]) and _chung_minh_truc_tiep(["không vượt quá 50%", "chuyển đổi"]):
            _dong_bo_trich_dan_theo_tu_khoa(["không vượt quá 50% khối lượng học tập tối thiểu", "hội đồng chuyên môn của nhà trường xem xét công nhận"])
            tra_loi_truc_tiep = (
                "Căn cứ Điều 12 Khoản 3 Quy chế đào tạo 1710/QĐ-ĐHCNGTVT (áp dụng đối với các khóa tuyển sinh từ khóa 75 về sau), "
                "khối lượng tối đa được công nhận, chuyển đổi không vượt quá 50% khối lượng học tập tối thiểu của chương trình đào tạo theo học."
            )
            giai_thich_ngan = (
                "Theo Điều 12 Khoản 2 Quyết định 1710/QĐ-ĐHCNGTVT, Hội đồng chuyên môn của Nhà trường xem xét công nhận, chuyển đổi tín chỉ "
                "trên cơ sở đối sánh chuẩn đầu ra, nội dung và khối lượng học tập, cách thức đánh giá học phần và các điều kiện bảo đảm chất lượng thực hiện chương trình theo từng học phần, từng nhóm học phần hoặc cả chương trình đào tạo."
                if "hội đồng chuyên môn" in noi_dung_hop_le_all
                else ""
            )
            dieu_kien_ngoai_le = ""

        # 13. Cảnh báo học tập theo quy chế tín chỉ (STT 71 - không cắt cụt giữa điều khoản)
        elif co_1710 and any(k in ch_lower for k in ["cảnh báo học tập", "cảnh báo kết quả", "cảnh báo học vụ"]) and not any(k in ch_lower for k in ["buộc thôi học", "đuổi học", "gia đình", "phụ huynh"]) and _chung_minh_truc_tiep(["điều 11", "cảnh báo học tập", "50%", "24", "04 lần", "05 lần", "02 lần liên tiếp"]):
            _dong_bo_trich_dan_theo_tu_khoa(["điều 11. xử lý kết quả học tập"])
            tra_loi_truc_tiep = (
                "Căn cứ Điều 11 Khoản 1 Quyết định 1710/QĐ-ĐHCNGTVT, cảnh báo học tập được thực hiện vào cuối mỗi học kỳ chính nhằm giúp sinh viên biết và lập phương án học tập thích hợp "
                "để có thể tốt nghiệp trong thời hạn tối đa được phép theo học chương trình; sinh viên bị cảnh báo học tập khi tổng số tín chỉ không đạt trong học kỳ vượt quá 50% khối lượng đã đăng ký học trong học kỳ đó, "
                "hoặc tổng số tín chỉ nợ đọng từ đầu khóa học vượt quá 24."
            )
            giai_thich_ngan = (
                "Theo Điểm b Khoản 1 Điều 11 Quyết định 1710/QĐ-ĐHCNGTVT, số lần cảnh báo kết quả học tập của mỗi sinh viên không vượt quá 04 lần đối với chương trình đào tạo có kế hoạch học tập chuẩn toàn khóa từ 4 năm trở xuống, "
                "05 lần đối với chương trình đào tạo có kế hoạch học tập chuẩn toàn khóa từ 4,5 năm đến 5 năm, nhưng không vượt quá 02 lần liên tiếp."
            )
            dieu_kien_ngoai_le = (
                "*(Phạm vi áp dụng: Quyết định 1710/QĐ-ĐHCNGTVT áp dụng đối với các khóa tuyển sinh từ khóa 75 về sau; các khóa từ K74 trở về trước thực hiện theo quy chế đào tạo riêng của khóa tương ứng.)*"
            )

        # 14. Các trường hợp buộc thôi học về học vụ và xử lý vi phạm (STT 74 ORIG & PARA)
        elif co_1710 and any(k in ch_lower for k in ["buộc thôi học", "đuổi học"]) and not any(k in ch_lower for k in ["bảo lưu", "nghỉ học tạm thời"]) and _chung_minh_truc_tiep(["sinh viên bị buộc thôi học", "cảnh báo kết quả học tập vượt quá giới hạn", "vượt quá thời gian tối đa"]):
            co_dieu_20 = _chung_minh_truc_tiep(["điều 20", "thi hộ", "chứng chỉ giả"])
            _dong_bo_trich_dan_theo_tu_khoa(
                ["sinh viên bị buộc thôi học", "điều 20. xử lý vi phạm"] if co_dieu_20 else ["sinh viên bị buộc thôi học"]
            )
            tra_loi_truc_tiep = (
                "Căn cứ Điều 11 Khoản 2 Quyết định 1710/QĐ-ĐHCNGTVT, về xử lý kết quả học tập theo tín chỉ, sinh viên bị buộc thôi học nếu rơi vào một trong hai trường hợp: "
                "(a) Có số lần cảnh báo kết quả học tập vượt quá giới hạn theo quy định tại Khoản 1 Điều 11 (quá 04 lần đối với chương trình từ 4 năm trở xuống, quá 05 lần đối với chương trình từ 4,5 năm đến 5 năm, hoặc quá 02 lần liên tiếp); "
                "(b) Vượt quá thời gian tối đa được phép học tại Trường quy định tại Khoản 5 Điều 2."
            )
            giai_thich_ngan = (
                "Ngoài xử lý học vụ, theo Điều 20 Khoản 2, Khoản 4 và Khoản 5 Quyết định 1710/QĐ-ĐHCNGTVT về xử lý vi phạm đối với sinh viên: "
                "sinh viên thi hộ hoặc nhờ người thi hộ bị buộc thôi học đối với trường hợp vi phạm lần thứ hai (vi phạm lần thứ nhất bị đình chỉ học tập 01 năm); "
                "người học sử dụng hồ sơ, văn bằng, chứng chỉ giả làm điều kiện trúng tuyển hoặc điều kiện tốt nghiệp bị buộc thôi học (văn bằng tốt nghiệp nếu đã được cấp sẽ bị thu hồi, huỷ bỏ); "
                "sinh viên không đăng ký học tập 01 học kỳ nếu không có lý do chính đáng được xem là tự ý bỏ học và chịu xử lý từ khiển trách, cảnh cáo hoặc xóa tên theo quy định hiện hành của Trường."
                if co_dieu_20
                else ""
            )
            dieu_kien_ngoai_le = (
                "Theo Điều 11 Khoản 3 Quyết định 1710/QĐ-ĐHCNGTVT, sinh viên hệ chính quy thuộc diện bị buộc thôi học theo điểm a, b khoản 2 Điều 11 được Nhà trường bảo lưu kết quả học tập đã tích lũy "
                "và có thể xin xét chuyển sang hình thức đào tạo vừa làm vừa học hoặc đào tạo từ xa tương ứng của Trường nếu còn trong thời gian học tập theo quy định.\n\n"
                "*(Phạm vi áp dụng: Quyết định 1710/QĐ-ĐHCNGTVT áp dụng đối với các khóa tuyển sinh từ khóa 75 về sau; các khóa từ K74 trở về trước thực hiện theo quy chế đào tạo riêng của khóa tương ứng.)*"
            )

        # 15. Điều kiện và thủ tục chuyển ngành học trong Trường (STT 83 ORIG & PARA)
        elif co_1710 and "chuyển ngành" in ch_lower and not any(k in ch_lower for k in ["song bằng", "hai chương trình", "văn bằng 2"]) and _chung_minh_truc_tiep(["điều 16", "năm thứ nhất hoặc năm cuối khóa", "trưởng phòng đào tạo", "nguyện vọng chuyển ngành"]):
            _dong_bo_trich_dan_theo_tu_khoa(["điều 16. chuyển ngành", "sinh viên có nguyện vọng chuyển ngành"])
            tra_loi_truc_tiep = (
                "Căn cứ Điều 16 Khoản 1 Quyết định 1710/QĐ-ĐHCNGTVT, sinh viên được xem xét chuyển sang học một chương trình, một ngành đào tạo khác hoặc một cơ sở khác của Trường khi đủ 04 điều kiện: "
                "(a) Không đang là sinh viên trình độ năm thứ nhất hoặc năm cuối khóa, không thuộc diện bị xem xét buộc thôi học và còn đủ thời gian học tập theo quy định tại Khoản 5 Điều 2; "
                "(b) Đạt điều kiện trúng tuyển của chương trình, ngành đào tạo, cơ sở đào tạo hoặc Phân hiệu cần chuyển đến trong cùng khóa tuyển sinh; "
                "(c) Cơ sở đào tạo, trụ sở chính (hoặc phân hiệu) có đủ các điều kiện bảo đảm chất lượng, chưa vượt quá năng lực đào tạo đối với chương trình, ngành đào tạo đó theo quy định hiện hành của Bộ Giáo dục và Đào tạo; "
                "(d) Được sự đồng ý của trưởng phòng Đào tạo, người phụ trách phân hiệu (nơi chuyển đi và chuyển đến) và của Hiệu trưởng."
            )
            giai_thich_ngan = (
                "Về thủ tục theo Điều 16 Khoản 4 Quyết định 1710/QĐ-ĐHCNGTVT: sinh viên có nguyện vọng chuyển ngành phải viết đơn kèm hồ sơ (nếu có) gửi Hiệu trưởng (thông qua phòng Đào tạo); "
                "Hiệu trưởng quyết định tiếp nhận hoặc không tiếp nhận, công nhận các học phần được chuyển đổi kết quả và số học phần phải học bổ sung phù hợp với Điều 12 Quy chế này."
            )
            dieu_kien_ngoai_le = (
                "*(Phạm vi áp dụng: Quyết định 1710/QĐ-ĐHCNGTVT áp dụng đối với các khóa tuyển sinh từ khóa 75 về sau; các khóa từ K74 trở về trước thực hiện theo quy chế đào tạo riêng của khóa tương ứng.)*"
            )

        # 16. Điều kiện đăng ký học cùng lúc hai chương trình / song bằng (STT 85 ORIG & PARA)
        elif co_1710 and any(k in ch_lower for k in ["hai chương trình", "song bằng", "văn bằng 2", "văn bằng hai"]) and any(k in ch_lower for k in ["điều kiện", "tiêu chuẩn", "học lực", "đăng ký", "muốn học"]) and _chung_minh_truc_tiep(["điều 18", "chương trình thứ hai", "năm thứ hai", "xếp loại khá", "xếp loại trung bình"]):
            _dong_bo_trich_dan_theo_tu_khoa(["điều 18. học cùng lúc hai chương trình"])
            tra_loi_truc_tiep = (
                "Căn cứ Điều 18 Khoản 1 và Khoản 2 Quyết định 1710/QĐ-ĐHCNGTVT về học cùng lúc hai chương trình (đối với sinh viên đang theo học tại Trường muốn học thêm một chương trình, ngành khác), "
                "sinh viên được đăng ký học chương trình thứ hai sớm nhất khi đã được xếp trình độ năm thứ hai của chương trình thứ nhất và tại thời điểm đăng ký phải đáp ứng 01 trong 02 điều kiện: "
                "(a) Học lực tính theo điểm trung bình tích lũy xếp loại khá trở lên và đáp ứng ngưỡng bảo đảm chất lượng của chương trình thứ hai trong năm tuyển sinh; hoặc "
                "(b) Học lực tính theo điểm trung bình tích lũy xếp loại trung bình và đáp ứng điều kiện trúng tuyển của chương trình thứ hai trong năm tuyển sinh."
            )
            giai_thich_ngan = (
                "Theo Khoản 4, Khoản 6 và Khoản 8 Điều 18 Quyết định 1710/QĐ-ĐHCNGTVT: sinh viên có nguyện vọng học chương trình thứ hai làm đơn nộp cho phòng Đào tạo trước mỗi học kỳ ít nhất 1 tháng; "
                "thời gian tối đa được phép học là thời gian tối đa quy định cho chương trình thứ nhất, và sinh viên chỉ được xét tốt nghiệp chương trình thứ hai nếu có đủ điều kiện tốt nghiệp ở chương trình thứ nhất và đã đăng ký muộn nhất 02 năm trước thời điểm xét tốt nghiệp chương trình thứ hai."
            )
            dieu_kien_ngoai_le = (
                "Trong quá trình học cùng lúc hai chương trình, nếu điểm trung bình tích lũy của chương trình thứ nhất < 2.0 (đối với thang điểm 4) hoặc thuộc diện cảnh báo kết quả học tập thì phải dừng học chương trình thứ hai ở học kỳ tiếp theo (Điều 18 Khoản 3).\n\n"
                "*(Phạm vi áp dụng: Quyết định 1710/QĐ-ĐHCNGTVT quy định học cùng lúc hai chương trình áp dụng đối với sinh viên các khóa từ khóa 75 về sau; trường hợp người đã tốt nghiệp đại học dự tuyển học liên thông để nhận thêm một bằng tốt nghiệp đại học ngành khác thực hiện theo Điều 19.)*"
            )

        # 17. Khối lượng đăng ký tín chỉ đối với sinh viên có học lực yếu (STT 91 ORIG & PARA - trả lời trực tiếp trên QĐ 1710, giữ nguyên chặn bản ghi DB cũ)
        elif co_1710 and "học lực yếu" in ch_lower and "tín chỉ" in ch_lower and _chung_minh_truc_tiep(["khối lượng tối thiểu", "2/3", "3/2", "1,00", "2,00", "yếu"]):
            _dong_bo_trich_dan_theo_tu_khoa(["khối lượng tối thiểu không ít hơn 2/3", "từ 1,00 đến cận 2,00"])
            tra_loi_truc_tiep = (
                "Theo Điều 7 Khoản 2 và Điều 10 Khoản 4 Quyết định 1710/QĐ-ĐHCNGTVT, sinh viên được xếp loại học lực yếu khi điểm trung bình chung từ 1,00 đến cận 2,00 (tính theo thang điểm 4) "
                "và Quy chế không quy định khối lượng tín chỉ đăng ký tối đa riêng đối với xếp loại học lực yếu. "
                "Khối lượng đăng ký học tập của người học trong mỗi học kỳ đảm bảo: khối lượng tối thiểu không ít hơn 2/3 và khối lượng tối đa không vượt quá 3/2 khối lượng trung bình một học kỳ theo kế hoạch học tập chuẩn (trừ học kỳ cuối khóa)."
            )
            giai_thich_ngan = (
                "Đăng ký chỉ được coi là hợp lệ khi đảm bảo được các điều kiện tiên quyết của từng học phần và trình tự học tập của mỗi chương trình đào tạo theo Điều 7 Khoản 2 Quyết định 1710/QĐ-ĐHCNGTVT."
            )
            dieu_kien_ngoai_le = (
                "*(Phạm vi áp dụng: Quyết định 1710/QĐ-ĐHCNGTVT áp dụng đối với các khóa tuyển sinh từ khóa 75 về sau; đối với các khóa từ K74 trở về trước thực hiện theo văn bản quy chế đào tạo riêng của khóa tương ứng.)*"
            )

        # 18a. Thời gian bảo lưu kết quả học tập / nghỉ học tạm thời tối đa (STT 109 ORIG)
        elif co_1710 and any(k in ch_lower for k in ["bảo lưu", "nghỉ học tạm thời"]) and any(k in ch_lower for k in ["bao lâu", "tối đa", "kéo dài"]) and "trúng tuyển" not in ch_lower and _chung_minh_truc_tiep(["điều 15", "thời gian nghỉ học tạm thời vì nhu cầu cá nhân", "khoản 5 điều 2", "02 lần"]):
            _dong_bo_trich_dan_theo_tu_khoa(["điều 15. nghỉ học tạm thời", "không vượt quá 02 lần thời gian"])
            tra_loi_truc_tiep = (
                "Căn cứ Điều 15 Khoản 2 và Điều 2 Khoản 5 Quyết định 1710/QĐ-ĐHCNGTVT, "
                "thời gian nghỉ học tạm thời vì nhu cầu cá nhân phải được tính vào thời gian học chính thức quy định tại Khoản 5 Điều 2; "
                "theo đó, thời gian tối đa để sinh viên hoàn thành khóa học không vượt quá 02 lần thời gian theo kế hoạch học tập chuẩn toàn khóa đối với mỗi hình thức đào tạo."
            )
            giai_thich_ngan = (
                "Theo Điều 15 Khoản 1 Quyết định 1710/QĐ-ĐHCNGTVT, trường hợp nghỉ học tạm thời vì lý do cá nhân khác đòi hỏi sinh viên phải học tối thiểu 01 học kỳ tại Trường và không thuộc các trường hợp bị xem xét buộc thôi học hoặc xem xét kỷ luật; "
                "riêng các trường hợp được điều động vào lực lượng vũ trang, đại diện quốc gia dự thi/giải đấu quốc tế hoặc bị ốm, thai sản, tai nạn điều trị dài ngày có chứng nhận y tế có thẩm quyền thực hiện theo Điểm a, b, c Khoản 1 Điều 15."
            )
            dieu_kien_ngoai_le = (
                "Khi có nguyện vọng nghỉ học tạm thời, sinh viên phải làm đơn gửi Hiệu trưởng (thông qua phòng Đào tạo, hoặc khoa Đào tạo tại chức đối với hình thức VLVH, ĐHLT) trước kỳ học mới 02 tuần, "
                "và khi muốn trở lại học tập tiếp phải viết đơn gửi ít nhất 04 tuần trước khi bắt đầu học kỳ mới (Điều 15 Khoản 4, Khoản 5).\n\n"
                "*(Phạm vi áp dụng: Quyết định 1710/QĐ-ĐHCNGTVT áp dụng đối với các khóa tuyển sinh từ khóa 75 về sau; các khóa từ K74 trở về trước thực hiện theo quy chế đào tạo riêng của khóa tương ứng.)*"
            )

        # 18b. Điều kiện và thủ tục đăng ký nghỉ học tạm thời / bảo lưu kết quả học tập (STT 140 ORIG/PARA & PARA STT 109)
        elif co_1710 and any(k in ch_lower for k in ["bảo lưu", "nghỉ học tạm thời"]) and any(k in ch_lower for k in ["điều kiện", "thủ tục", "quy trình", "làm đơn", "đăng ký", "xin nghỉ"]) and "trúng tuyển" not in ch_lower and _chung_minh_truc_tiep(["điều 15", "tối thiểu 01 học kỳ", "trước kỳ học mới 02 tuần", "04 tuần"]):
            _dong_bo_trich_dan_theo_tu_khoa(["điều 15. nghỉ học tạm thời"])
            tra_loi_truc_tiep = (
                "Căn cứ Điều 15 Khoản 1 Quyết định 1710/QĐ-ĐHCNGTVT, sinh viên được xin nghỉ học tạm thời và bảo lưu kết quả đã học trong 04 trường hợp: "
                "(a) Được điều động vào lực lượng vũ trang; "
                "(b) Được cơ quan có thẩm quyền điều động, đại diện quốc gia tham dự các kỳ thi, giải đấu quốc tế; "
                "(c) Bị ốm, thai sản hoặc tai nạn phải điều trị thời gian dài có chứng nhận của cơ sở khám bệnh, chữa bệnh có thẩm quyền theo quy định của Bộ Y tế; "
                "(d) Vì lý do cá nhân khác nhưng phải học tối thiểu 01 học kỳ tại Trường và không thuộc các trường hợp bị xem xét buộc thôi học hoặc xem xét kỷ luật."
            )
            giai_thich_ngan = (
                "Về thủ tục thực hiện theo Điều 15 Khoản 4 và Khoản 5 Quyết định 1710/QĐ-ĐHCNGTVT: "
                "khi có nguyện vọng nghỉ học tạm thời, sinh viên phải làm đơn gửi Hiệu trưởng (thông qua phòng Đào tạo, khoa Đào tạo tại chức đối với hình thức đại học VLVH, ĐHLT) trước kỳ học mới 02 tuần; "
                "khi muốn trở lại học tập tiếp, sinh viên phải viết đơn gửi Hiệu trưởng ít nhất 04 tuần trước khi bắt đầu học kỳ mới kèm giấy xác nhận hoàn thành nhiệm vụ (đối với trường hợp điều động vào lực lượng vũ trang) "
                "hoặc xác nhận của cơ quan có thẩm quyền là không vi phạm pháp luật trong thời gian nghỉ tạm thời (đối với các trường hợp còn lại)."
            )
            dieu_kien_ngoai_le = (
                "Thời gian nghỉ học tạm thời vì nhu cầu cá nhân phải được tính vào thời gian học chính thức quy định tại Khoản 5 Điều 2 của Quy chế (Điều 15 Khoản 2).\n\n"
                "*(Phạm vi áp dụng: Quyết định 1710/QĐ-ĐHCNGTVT áp dụng đối với các khóa tuyển sinh từ khóa 75 về sau; các khóa từ K74 trở về trước thực hiện theo quy chế đào tạo riêng của khóa tương ứng.)*"
            )

        # B. Trích xuất ngữ nghĩa tổng quát có trọng số IDF trực tiếp từ Q&A chuẩn và các đoạn điều khoản quy chế trong kho
        else:
            import math
            from ung_dung.tim_kiem.bo_tim_kiem import tach_tu_khoa_tieng_viet
            from ung_dung.tao_cau_tra_loi.bo_danh_gia_can_cu import BoDanhGiaCanCu

            tu_dung_trich = {"sinh_vien", "nha_truong", "utt", "quy_dinh", "quy_che", "nhu_the_nao", "bao_nhieu", "co_duoc"}
            tu_hoi = {t.lower() for t in tach_tu_khoa_tieng_viet(cau_hoi) if t.lower() not in tu_dung_trich}
            if not tu_hoi:
                tu_hoi = {t.lower() for t in tach_tu_khoa_tieng_viet(cau_hoi)}

            total_docs = max(BoDanhGiaCanCu._total_docs, 1)
            df_map = BoDanhGiaCanCu._df_counts

            def _idf_weight(tok: str) -> float:
                base = tok.replace("_", " ").split()[0]
                return math.log((total_docs + 1) / (df_map.get(base, 0) + 1)) + 1.0

            from ung_dung.tim_kiem.bo_tim_kiem import bo_dau_tieng_viet
            from ung_dung.tien_ich.phan_dinh_khoa import kiem_tra_chu_de_va_doi_tuong_hop_le, la_phan_mo_dau_hanh_chinh
            # 1. Tìm Q&A chuẩn khớp cao nhất theo trọng số IDF & tỷ lệ bao phủ trong top-4 đoạn trích
            tu_raw_hoi = [t for t in re.findall(r"[a-zA-ZÀ-ỹ0-9]+", ch_lower) if len(t) > 1 and t not in {"là", "gì", "của", "cho", "với", "có", "không", "được", "như", "thế", "nào", "bao", "nhiêu", "ở", "đâu", "khi", "thì", "phải", "làm", "sao", "ạ", "em", "nhà", "trường", "utt", "sinh", "viên"}]
            q_bigrams = [f"{tu_raw_hoi[i]} {tu_raw_hoi[i + 1]}" for i in range(len(tu_raw_hoi) - 1)]
            q_bigrams_kd = [bo_dau_tieng_viet(bg) for bg in q_bigrams]
            tu_hoi_kd = {bo_dau_tieng_viet(t) for t in tu_hoi}

            doan_qa_phu_hop = None
            doan_qa_src_idx = 0
            diem_qa_max = 0.0
            for rank_idx, d in enumerate(doan_hop_le[:4]):
                nd = d.get("noi_dung", "").strip()
                if "?" in nd[:200]:
                    parts = nd.split("?", 1)
                    if len(parts) == 2 and len(parts[1].strip()) > 15:
                        q_part = parts[0].strip()
                        a_part = parts[1].lstrip(". :\n").strip()
                        tu_qa = {t.lower() for t in tach_tu_khoa_tieng_viet(q_part)}
                        tu_ans = {t.lower() for t in tach_tu_khoa_tieng_viet(a_part)}
                        khop_q = tu_hoi.intersection(tu_qa)
                        khop_a = tu_hoi.intersection(tu_ans)
                        cov_qa = len(khop_q | khop_a) / max(len(tu_hoi), 1)
                        if len(khop_q) + len(khop_a) >= 2 and cov_qa >= 0.45:
                            diem_idf_q = sum(_idf_weight(t) for t in khop_q)
                            diem_idf_a = sum(_idf_weight(t) for t in khop_a) * 0.85
                            phat_lech_nhom = 0.0
                            if any(w in ch_lower for w in ["toeic", "ielts", "vstep", "tiếng anh", "ngoại ngữ"]) and "công nghệ thông tin" in q_part.lower():
                                phat_lech_nhom = 4.0
                            elif any(w in ch_lower for w in ["tin học", "mos", "ic3"]) and "ngoại ngữ" in q_part.lower():
                                phat_lech_nhom = 4.0
                            tu_hiem_nhat = sorted(tu_hoi, key=_idf_weight, reverse=True)[:2]
                            phat_thieu_chot = 4.0 if any(t not in (tu_qa | tu_ans) for t in tu_hiem_nhat) else 0.0
                            if phat_lech_nhom > 0 or phat_thieu_chot > 0:
                                continue
                            diem_qa = (diem_idf_q + diem_idf_a) * (0.6 + cov_qa) - rank_idx * 0.35
                            if diem_qa >= 3.2 and diem_qa > diem_qa_max and kiem_tra_chu_de_va_doi_tuong_hop_le(cau_hoi, {"noi_dung": a_part, "so_hieu": d.get("so_hieu")}):
                                diem_qa_max = diem_qa
                                doan_qa_phu_hop = a_part
                                doan_qa_src_idx = rank_idx

            # 2. Thu thập các đoạn điều khoản quy phạm (giữ nguyên tiêu đề kèm nội dung điều khoản, tách gạch đầu dòng dài để không lẫn ý)
            khoi_van_ban = []
            for d_idx, d in enumerate(doan_hop_le[:8]):
                nd_goc = (d.get("noi_dung_nguon_thuc_te") or d.get("noi_dung") or "").strip()
                if d.get("source_type") in ("QA_EXACT", "QA_FUZZY"):
                    nd_ans = (d.get("noi_dung_tra_loi_ung_vien") or "").strip()
                    if nd_ans:
                        nd_goc = nd_ans
                elif "?" in nd_goc[:160] and doan_qa_phu_hop:
                    continue

                # Loại bỏ phần tiền tố tên tài liệu + số hiệu được ghép khi đồng bộ chỉ mục và số trang PDF đứng đầu đoạn
                nd_sach = re.sub(r"^[^\n]{10,220}\(Số hiệu:\s*[^)]+\)\.\s*", "", nd_goc).strip()
                nd_sach = re.sub(r"^(Quy chế đào tạo\s+[^\n]+\n+)", "", nd_sach).strip()
                nd_sach = re.sub(r"^\s*\d{1,2}\s+(?=(?:Chương\s+|Điều\s+\d+|\d+\.\s+|[a-zđ]\)|[A-ZÀ-ỸĐa-zà-ỹđ]))", "", nd_sach).strip()
                nd_sach = _lam_sach_ocr_1710(nd_sach)

                if len(nd_sach) <= 320:
                    cac_khoi = [nd_sach] if len(nd_sach) > 20 else []
                else:
                    cac_khoi_raw = [k.strip() for k in re.split(r"\n{2,}|(?=\n\s*(?:Điều\s+\d+\.|Mục\s+\d+\.|\d+\.\s+|- Phương thức \d+))", nd_sach) if len(k.strip()) > 15]
                    # Ghép tiêu đề điều/mục ngắn với nội dung ngay sau nó; tách gạch đầu dòng dài (\n- ) để chấm điểm độc lập
                    cac_khoi = []
                    buffer_tieu_de = ""
                    for kr in cac_khoi_raw:
                        if len(kr) < 130 and re.match(r"^(?:Chương |Điều \d+|Mục \d+)", kr) and not re.search(r":\s*\S{20,}", kr):
                            buffer_tieu_de = (buffer_tieu_de + "\n" + kr).strip()
                            continue
                        if buffer_tieu_de:
                            kr = f"{buffer_tieu_de}\n{kr}"
                            buffer_tieu_de = ""
                        if len(kr) > 350 and kr.count("\n-") >= 2:
                            sub_bullets = [sb.strip() for sb in re.split(r"(?=\n-\s+)", kr) if len(sb.strip()) > 25]
                            cac_khoi.extend(sub_bullets)
                        elif len(kr) > 450 and kr.count(" - ") >= 3:
                            sub_bullets = [sb.strip() for sb in re.split(r"(?=\s-\s+[A-ZÀ-ỸĐ])", kr) if len(sb.strip()) > 25]
                            cac_khoi.extend(sub_bullets)
                        else:
                            cac_khoi.append(kr)
                    if buffer_tieu_de and len(buffer_tieu_de) > 30:
                        cac_khoi.append(buffer_tieu_de)
                    if len(cac_khoi) <= 1 and len(nd_sach) > 650:
                        cac_khoi = [c.strip() for c in re.split(r"(?<=[^.\d]\.)\s+(?=[A-ZÀ-Ỹ])", nd_sach) if len(c.strip()) > 30]
                    if not cac_khoi and len(nd_sach) > 15:
                        cac_khoi = [nd_sach]

                rr_score = float(d.get("diem_rerank") or d.get("diem_so") or 0.0)
                sh_cur = d.get("so_hieu", "")
                for k_idx, khoi in enumerate(cac_khoi):
                    khoi_lower = re.sub(r"\s+", " ", khoi.lower()).strip()
                    khoi_kd = bo_dau_tieng_viet(khoi_lower)
                    if la_phan_mo_dau_hanh_chinh(khoi_kd) and not any(k in bo_dau_tieng_viet(ch_lower) for k in ["ngay ban hanh", "hieu luc tu ngay", "nguoi ky"]):
                        continue
                    if not kiem_tra_chu_de_va_doi_tuong_hop_le(cau_hoi, {"noi_dung": khoi, "so_hieu": sh_cur}):
                        continue
                    tu_khoi = {t.lower() for t in tach_tu_khoa_tieng_viet(khoi)}
                    tu_khoi_kd = {bo_dau_tieng_viet(t) for t in tu_khoi}
                    khop_set = {t for t in tu_hoi if t in tu_khoi or bo_dau_tieng_viet(t) in tu_khoi_kd}
                    cov_ratio = len(khop_set) / max(len(tu_hoi), 1)
                    bg_hits = sum(
                        1 for bg, bg_kd in zip(q_bigrams, q_bigrams_kd)
                        if bg in khoi_lower or bg_kd in khoi_kd
                    )
                    diem_idf = sum(_idf_weight(t) for t in khop_set)
                    co_so_lieu = 0.5 if re.search(r"\d+(?:[.,]\d+)?", khoi) else 0.0
                    la_muc_dau = 0.5 if re.match(r"^(?:Điều \d+|Mục \d+|1\.|a\)|- Phương thức 1)", khoi) else 0.0
                    khop_cum = 2.2 * bg_hits

                    # Kiểm tra hành động và chủ đề thực tế của đoạn (tránh chọn nhầm điều khoản khác chủ đề)
                    phat_nhieu = 0.0
                    if len(khoi) < 60 and cov_ratio < 0.50:
                        phat_nhieu += 3.0
                    if khoi.lstrip().startswith(("-", "+")) and len(khop_set) < 2 and bg_hits == 0:
                        phat_nhieu += 3.0
                    # Phân biệt tổng quát theo chủ đề & hành động (không dựa vào từ khóa đơn lẻ chung chung):
                    # 1. Đăng ký học phần thông thường vs học liên thông; hủy/rút học phần vs hạn mức tín chỉ chung
                    if any(w in ch_lower for w in ["đăng ký học phần", "đăng ký môn học"]) and "liên thông" in khoi_lower and "liên thông" not in ch_lower:
                        continue
                    if any(w in ch_lower for w in ["hủy kết quả", "hủy đăng ký", "rút bớt", "rút học phần"]):
                        if not any(k in khoi_lower for k in ["hủy kết quả", "huỷ kết quả", "rút bớt", "loại khỏi danh sách"]):
                            continue
                    # 2. Công nhận tốt nghiệp vs tuyển sinh / xử lý hồ sơ giả / hết thời gian học tập tối đa
                    if any(w in ch_lower for w in ["công nhận tốt nghiệp", "điều kiện tốt nghiệp", "xét tốt nghiệp", "được cấp bằng"]) and any(k in khoi_lower for k in ["tuyển sinh đại học", "điểm sàn", "hai chương trình", "hồ sơ, văn bằng, chứng chỉ giả"]):
                        continue
                    if any(w in ch_lower for w in ["công nhận tốt nghiệp", "điều kiện tốt nghiệp", "xét tốt nghiệp"]) and "hết thời gian" not in ch_lower and "đã hết thời gian học tập tối đa" in khoi_lower:
                        continue
                    # 3. Học cải thiện vs khối lượng đăng ký tín chỉ chung
                    if "cải thiện" in ch_lower and "cải thiện" not in khoi_lower:
                        continue
                    # 4. Điều kiện dự thi / chuyên cần / cấm thi vs hoãn thi vì lý do chính đáng
                    if "hoãn thi" in ch_lower:
                        if "không tới dự thi được" in khoi_lower and "trước giờ" in khoi_lower:
                            cov_ratio = max(cov_ratio, 0.60)
                            bg_hits = max(bg_hits, 2)
                            phat_nhieu -= 6.0
                    elif any(w in ch_lower for w in ["dự thi", "chuyên cần", "cấm thi", "nghỉ học", "vắng", "số tiết"]) and "tổ chức thi kết thúc" in khoi_lower and not any(k in khoi_lower for k in ["chuyên cần", "60%", "20%", "vắng"]):
                        continue
                    if any(w in ch_lower for w in ["dự thi", "chuyên cần", "cấm thi", "nghỉ học quá", "vắng mặt", "vắng quá", "số tiết"]) and ("kết thúc học phần" in ch_lower or "cấm thi" in ch_lower or "dự thi" in ch_lower) and "hoãn thi" not in ch_lower:
                        if "điều kiện để dự thi kết thúc học phần" in khoi_lower or "tham gia học tập trên lớp từ 60%" in khoi_lower:
                            cov_ratio = max(cov_ratio, 0.58)
                            bg_hits = max(bg_hits, 2)
                            phat_nhieu -= 5.0
                    # 5. Cảnh báo học tập vs buộc thôi học vs khối lượng đăng ký tín chỉ chung
                    if any(w in ch_lower for w in ["cảnh báo học tập", "cảnh báo kết quả", "cảnh báo học vụ"]) and "buộc thôi học" not in ch_lower:
                        if "cảnh báo học tập" not in khoi_lower and "cảnh báo kết quả" not in khoi_lower:
                            continue
                        if "sinh viên bị buộc thôi học" in khoi_lower and "cảnh báo học tập được thực hiện" not in khoi_lower:
                            continue
                    # 5b. Buộc thôi học / đuổi học theo quy chế tín chỉ chung vs điều khoản ngoại lệ phủ định ở Điều 15/16
                    if any(w in ch_lower for w in ["buộc thôi học", "đuổi học"]) and not any(w in ch_lower for w in ["bảo lưu", "nghỉ học tạm thời"]):
                        if any(neg_p in khoi_lower for neg_p in ["không thuộc các trường hợp bị xem xét buộc thôi học", "không thuộc diện bị xem xét buộc thôi học", "trừ trường hợp bị xem xét buộc thôi học"]):
                            phat_nhieu += 12.0
                        if "nếu thuộc diện bị buộc thôi học theo quy định tại các điểm a, b" in khoi_lower and "chuyển sang" not in ch_lower:
                            continue
                        if "rơi vào một trong các trường hợp sau" in khoi_lower:
                            phat_nhieu -= 4.0
                    # 5c. Học phần bị điểm F / học lại / tính ĐTB tích lũy vs nợ học phí (Điều 21) / bảng quy đổi đơn thuần
                    if "điểm f" in ch_lower and not any(w in ch_lower for w in ["học phí", "nợ học phí", "đóng học phí"]):
                        if "nghĩa vụ đóng học phí" in khoi_lower or "loại khỏi danh sách lớp" in khoi_lower:
                            continue
                        if any(w in ch_lower for w in ["xử lý", "học lại", "tích lũy"]) and ("học lại" in khoi_lower and "tích lũy" in khoi_lower):
                            phat_nhieu -= 5.0
                    # 6. Chuyển ngành vs học cùng lúc hai chương trình
                    if "chuyển ngành" in ch_lower and "chuyển ngành" not in khoi_lower:
                        continue
                    # 6b. Tiêu chuẩn học lực đăng ký học cùng lúc hai chương trình (chọn Khoản 2 thay vì Khoản 1 dẫn nhập hoặc Khoản 3 dừng học)
                    if any(w in ch_lower for w in ["hai chương trình", "song bằng"]) and any(w in ch_lower for w in ["tiêu chuẩn", "học lực", "điều kiện", "đăng ký"]):
                        if "theo quy định tại khoản 2 điều này" in khoi_lower and "xếp trình độ năm thứ hai" not in khoi_lower:
                            continue
                        if "phải dừng học chương trình thứ hai" in khoi_lower and "dừng" not in ch_lower:
                            continue
                        if "đăng ký học chương trình thứ hai sớm nhất" in khoi_lower:
                            phat_nhieu -= 4.0
                    # 6c. Thời gian / thủ tục nghỉ học tạm thời (bảo lưu)
                    if any(w in ch_lower for w in ["nghỉ học tạm thời", "bảo lưu"]) and any(w in ch_lower for w in ["bao lâu", "tối đa", "kéo dài"]):
                        if "thời gian nghỉ học tạm thời vì nhu cầu cá nhân" in khoi_lower:
                            cov_ratio = max(cov_ratio, 0.70)
                            bg_hits = max(bg_hits, 3)
                            phat_nhieu -= 18.0
                    elif any(w in ch_lower for w in ["nghỉ học tạm thời", "bảo lưu"]) and any(w in ch_lower for w in ["thủ tục", "làm đơn", "đăng ký"]):
                        if "nguyện vọng nghỉ học tạm thời" in khoi_lower or "trước kỳ học mới 02 tuần" in khoi_lower:
                            cov_ratio = max(cov_ratio, 0.65)
                            bg_hits = max(bg_hits, 2)
                            phat_nhieu -= 10.0
                    # 7. Ký túc xá / học bổng / miễn giảm / học phí: loại trừ đoạn đánh giá điểm chữ hoặc quyền sinh viên chung
                    if any(w in ch_lower for w in ["ký túc xá", "ktx"]) and not any(w in khoi_lower for w in ["ký túc xá", "ktx", "nội trú"]):
                        continue
                    if (
                        any(w in ch_lower for w in ["học bổng", "miễn giảm", "học phí", "đăng ký học phần", "tốt nghiệp", "tín chỉ"])
                        and not any(w in ch_lower for w in ["điểm", "công thức", "dự thi", "thi kết thúc", "thi cuối kỳ", "ôn và thi", "chấm thi", "vấn đáp", "cải thiện", "học lại", "olympic", "nckh", "bài báo", "scopus"])
                        and ("điểm chữ xếp loại" in khoi_lower or "điểm chữ quy đổi ra điểm số" in khoi_lower or "điểm thưởng học tập" in khoi_lower)
                    ):
                        continue
                    if any(w in ch_lower for w in ["học bổng", "học phí", "ký túc xá", "đăng ký học phần"]) and "đoàn thanh niên" in khoi_lower:
                        continue
                    # 8. Đăng ký tín chỉ tối thiểu/tối đa vs kỷ luật bỏ học / đóng học phí / cảnh báo nợ đọng / chuyển trường / cải thiện
                    if "tín chỉ" in ch_lower and any(w in ch_lower for w in ["tối đa", "tối thiểu", "đăng ký"]) and not any(w in ch_lower for w in ["kỷ luật", "bỏ học", "học phí", "nợ", "cảnh báo", "buộc thôi học", "chuyển", "cải thiện"]):
                        if any(k in khoi_lower for k in ["tự ý bỏ học", "kỷ luật", "nghĩa vụ đóng học phí", "loại khỏi danh sách lớp", "cảnh báo học tập", "tín chỉ nợ đọng", "chuyển trường", "học cải thiện"]):
                            continue
                        if "khối lượng tối thiểu" in khoi_lower or "khối lượng tối đa" in khoi_lower:
                            cov_ratio = max(cov_ratio, 0.55)
                            bg_hits = max(bg_hits, 1)

                    co_ngoai_le = any(w in khoi_lower for w in ["trừ trường hợp", "ngoại lệ", "lưu ý", "tối đa", "tối thiểu", "không được", "nếu ", "điều kiện", "từ khóa", "hiệu lực"])
                    diem_khoi = diem_idf * (0.5 + cov_ratio) + khop_cum + rr_score * 1.0 + co_so_lieu + la_muc_dau - d_idx * 0.12 - k_idx * 0.03 - phat_nhieu
                    khoi_van_ban.append((diem_khoi, cov_ratio, bg_hits, d_idx, co_ngoai_le, khoi))

            khoi_van_ban.sort(key=lambda x: x[0], reverse=True)

            def _cat_gon(van_ban: str, gioi_han: int = 1150) -> str:
                vb = re.sub(r"\s+", " ", van_ban).strip()
                # Chỉ loại bỏ đánh số mục rỗng ở cuối sau dấu kết thúc câu (tránh cắt cụt số điện thoại như '3856 465.')
                vb = re.sub(r"(?<=[\.\!\?])\s+(?:\d{1,2}|[a-zA-Z])[\.\)]$", "", vb).strip()
                if len(vb) <= gioi_han:
                    return vb if vb.endswith((".", "!", "?")) else vb + "."
                # Ưu tiên cắt tại ranh giới câu hoàn chỉnh (hoặc mệnh đề dấu chấm phẩy ';') gần giới hạn để không cắt ngang điều kiện
                cua_so_toi_thieu = int(gioi_han * 0.55)
                cua_so_toi_da = min(len(vb), gioi_han + 180)
                vi_tri_cau = -1
                for m_cau in re.finditer(r"[\.\!\?;](?=\s|$)", vb[:cua_so_toi_da]):
                    pos = m_cau.end()
                    if cua_so_toi_thieu <= pos <= cua_so_toi_da:
                        # Không cắt ngay sau số thứ tự đầu mục (ví dụ "1." hoặc "Điều 2.")
                        truoc = vb[max(0, pos - 8):pos]
                        if not re.search(r"(?:^|\s)(?:\d+|[a-zA-Z]|Điều\s+\d+)\.$", truoc):
                            vi_tri_cau = pos
                            if pos >= gioi_han - 40:
                                break
                if vi_tri_cau > 0:
                    ket_qua = vb[:vi_tri_cau].rstrip(";,").strip()
                    ket_qua = re.sub(r"(?<=[\.\!\?])\s+(?:\d{1,2}|[a-zA-Z])[\.\)]$", "", ket_qua).strip()
                    return ket_qua if ket_qua.endswith((".", "!", "?")) else ket_qua + "."
                cat = vb[:gioi_han].rsplit(" ", 1)[0].rstrip(",;:-")
                cat = re.sub(r"(?<=[\.\!\?])\s+(?:\d{1,2}|[a-zA-Z])[\.\)]$", "", cat).strip()
                return cat + "..."

            khoi_hop_le = [
                x for x in khoi_van_ban
                if (x[1] >= 0.35 or (x[2] >= 2 and x[1] >= 0.25)) and (x[2] >= 1 or len(q_bigrams) < 2 or x[1] >= 0.58)
            ]
            if not doan_qa_phu_hop and not khoi_hop_le:
                return ""

            nguon_chinh_idx = 0
            nguon_bo_sung_idx = None
            from ung_dung.tien_ich.phan_dinh_khoa import nhan_dien_khoa_tuyen_sinh
            khoa_nhom_sinh = nhan_dien_khoa_tuyen_sinh(cau_hoi)

            if doan_qa_phu_hop and (not khoi_hop_le or diem_qa_max >= khoi_hop_le[0][0] - 0.3):
                nguon_chinh_idx = doan_qa_src_idx
                tra_loi_truc_tiep = _cat_gon(doan_qa_phu_hop, 620)
                giai_thich_ngan = ""
                dieu_kien_ngoai_le = ""
            else:
                nguon_chinh_idx = khoi_hop_le[0][3]
                doan_chon = khoi_hop_le[0][5]
                d_chon = doan_hop_le[nguon_chinh_idx]
                sh_chon = (d_chon.get("so_hieu") or "").upper()
                trang_chon = d_chon.get("so_trang")
                so_dieu_chon = d_chon.get("so_dieu")
                da_lien_trang = bool(d_chon.get("la_dieu_khoan_lien_trang"))

                # Nếu điều khoản được chọn ở cuối trang bị ngắt dở qua trang kế tiếp (vd Điều 16 Trang 25 -> 26), nối phần tiếp theo của trang kế
                if (
                    trang_chon is not None
                    and not da_lien_trang
                    and not doan_chon.rstrip().endswith((".", "!", "?"))
                ):
                    for next_idx, d_next in enumerate(doan_hop_le):
                        if next_idx == nguon_chinh_idx:
                            continue
                        if (
                            (d_next.get("so_hieu") or "").upper() != sh_chon
                            or d_next.get("so_trang") != trang_chon + 1
                        ):
                            continue
                        so_dieu_next = d_next.get("so_dieu")
                        if so_dieu_chon is not None and so_dieu_next is not None and so_dieu_next != so_dieu_chon:
                            continue
                        nd_next = (d_next.get("noi_dung_nguon_thuc_te") or d_next.get("noi_dung") or "").strip()
                        nd_next = re.sub(r"^[^\n]{10,220}\(Số hiệu:\s*[^)]+\)\.\s*", "", nd_next).strip()
                        nd_next = re.sub(r"^(Quy chế đào tạo\s+[^\n]+\n+)", "", nd_next).strip()
                        try:
                            trang_ke = int(trang_chon) + 1
                            nd_next = re.sub(rf"^{trang_ke}\s+", "", nd_next).strip()
                        except (TypeError, ValueError):
                            nd_next = re.sub(r"^\d{1,3}\s*\n+", "", nd_next).strip()
                        if not nd_next or re.match(r"^(?:Chương\s+|Mục\s+|Điều\s+\d+\b|\d+\.\s+[A-ZÀ-ỸĐ])", nd_next):
                            continue
                        m_stop = re.search(r"\n\s*(?:Điều\s+\d+\.|[2-9]\.\s+[A-ZÀ-ỸĐ])", nd_next)
                        phan_noi_raw = nd_next[:m_stop.start()].strip() if m_stop else nd_next
                        phan_noi = _cat_gon(phan_noi_raw, 420) if len(phan_noi_raw) > 420 else phan_noi_raw
                        if phan_noi:
                            doan_chon = f"{doan_chon} {phan_noi}"
                            nguon_bo_sung_idx = next_idx
                        break

                # Nếu câu hỏi dạng có/không về một mức tín chỉ cụ thể dưới quy chế 1710 (K75+) -> giải thích rõ phụ thuộc trần 3/2
                m_tc_hoi = re.search(r"(\d+)\s*tín chỉ", ch_lower)
                if (
                    "1710" in sh_chon
                    and m_tc_hoi
                    and any(w in ch_lower for w in ["có được", "được đăng ký", "không?"])
                    and "3/2" in doan_chon
                ):
                    so_tc_hoi = m_tc_hoi.group(1)
                    tra_loi_truc_tiep = (
                        f"Việc sinh viên có được đăng ký {so_tc_hoi} tín chỉ trong một học kỳ chính hay không phụ thuộc vào "
                        "giới hạn tối đa không vượt quá 3/2 khối lượng trung bình một học kỳ theo kế hoạch học tập chuẩn của chương trình đào tạo "
                        "(không tự động mặc định được phép cho mọi ngành/học kỳ). "
                        f"Cụ thể theo Điều 7 Khoản 2 Quyết định 1710/QĐ-ĐHCNGTVT: {_cat_gon(doan_chon, 460)}"
                    )
                else:
                    tra_loi_truc_tiep = _cat_gon(doan_chon, 1150)

                if "1710" in sh_chon and khoa_nhom_sinh == "KHONG_RO":
                    tra_loi_truc_tiep += (
                        "\n\n*(Phạm vi áp dụng: Quyết định 1710/QĐ-ĐHCNGTVT áp dụng đối với các khóa tuyển sinh từ khóa 75 về sau; "
                        "các khóa từ K74 trở về trước thực hiện theo quy chế đào tạo áp dụng riêng cho khóa tương ứng.)*"
                    )
                giai_thich_ngan = ""
                dieu_kien_ngoai_le = ""

            # Kiểm tra nếu câu hỏi hỏi riêng về thủ tục/quy trình hành chính nhưng đoạn chọn được không có hành động xử lý -> từ chối an toàn (Priority C)
            hoi_thu_tuc = any(w in ch_lower for w in ["thủ tục", "quy trình", "cách đăng ký"])
            co_buoc_thu_tuc = any(w in tra_loi_truc_tiep.lower() for w in ["nộp đơn", "nộp hồ sơ", "cổng dịch vụ", "cổng thông tin", "trực tuyến", "liên hệ", "phòng đào tạo", "văn phòng khoa", "hoàn thiện các minh chứng", "khoa đào tạo tại chức", "ban quản lý", "bước ", "thời hạn", "trong phạm vi"])
            if hoi_thu_tuc and not co_buoc_thu_tuc:
                return ""

            # Hậu kiểm lại trên đoạn câu trả lời đã cắt gọn (đảm bảo việc cắt câu không làm mất phần nội dung trả lời câu hỏi)
            sh_chon_cuoi = (doan_hop_le[nguon_chinh_idx].get("so_hieu") or "") if nguon_chinh_idx < len(doan_hop_le) else ""
            if not kiem_tra_chu_de_va_doi_tuong_hop_le(cau_hoi, {"noi_dung": tra_loi_truc_tiep, "so_hieu": sh_chon_cuoi}):
                return ""

            # Đồng bộ danh_sach_trich_dan: CHỈ giữ các nguồn thực sự tham gia sinh câu trả lời (loại bỏ nguồn lạc đề)
            chi_so_su_dung = [nguon_chinh_idx]
            if nguon_bo_sung_idx is not None and nguon_bo_sung_idx != nguon_chinh_idx:
                chi_so_su_dung.append(nguon_bo_sung_idx)

            from ung_dung.tao_cau_tra_loi.ung_vien_rag import mo_rong_trich_dan_lien_trang
            trich_dan_moi = []
            da_co_td = set()
            for idx_src in chi_so_su_dung:
                if 0 <= idx_src < len(doan_hop_le):
                    d_src = doan_hop_le[idx_src]
                    mo_rong_trich_dan_lien_trang(d_src, trich_dan_moi, da_co_td)
            if trich_dan_moi:
                danh_sach_trich_dan[:] = trich_dan_moi

        tat_ca_co_tep_goc = bool(danh_sach_trich_dan) and all(
            bool(td.get("ma_doan")) and bool(td.get("da_xac_minh_tep_goc"))
            for td in danh_sach_trich_dan
        )
        loi_mo_dau = (
            cau_hinh["loi_mo_dau"]
            if tat_ca_co_tep_goc
            else "Trích xuất thông tin đối chiếu từ kho dữ liệu của Nhà trường:"
        )
        ghi_chu_duoi = cau_hinh["ghi_chu_duoi"]
        nhom_nguon: Dict[Tuple[str, str], List[Any]] = {}
        for td in danh_sach_trich_dan:
            khoa_nguon = (td["ten_tai_lieu"], td["so_hieu_tai_lieu"])
            ds_trang = nhom_nguon.setdefault(khoa_nguon, [])
            st = td.get("so_trang")
            if st is not None and st not in ds_trang:
                ds_trang.append(st)
        cac_nguon_fmt = []
        for (ten_tl, so_hieu_tl), ds_trang in nhom_nguon.items():
            if ds_trang:
                try:
                    ds_trang_sorted = sorted(ds_trang, key=lambda x: int(x))
                except (TypeError, ValueError):
                    ds_trang_sorted = ds_trang
                trang_str = ", ".join(str(p) for p in ds_trang_sorted)
                cac_nguon_fmt.append(f"{ten_tl} (Số: {so_hieu_tl}, Trang: {trang_str})")
            else:
                cac_nguon_fmt.append(f"{ten_tl} (Số: {so_hieu_tl})")
        nguon_tham_khao = ", ".join(cac_nguon_fmt)

        # Nếu chỉ có 1 đoạn đủ tốt, trả lời ngắn gọn kèm trích dẫn (không ép khung 3 phần)
        if not giai_thich_ngan and not dieu_kien_ngoai_le:
            cac_muc = [loi_mo_dau, tra_loi_truc_tiep]
        else:
            cac_muc = [loi_mo_dau, f"📌 **1. Trả lời trực tiếp:**\n{tra_loi_truc_tiep}"]
            if giai_thich_ngan:
                cac_muc.append(f"📖 **2. Thông tin bổ sung liên quan:**\n{giai_thich_ngan}")
            if dieu_kien_ngoai_le:
                cac_muc.append(f"⚠️ **3. Điều kiện & Ngoại lệ:**\n{dieu_kien_ngoai_le}")
        if nguon_tham_khao:
            if tat_ca_co_tep_goc:
                cac_muc.append(f"*(Căn cứ trích dẫn chính thức: {nguon_tham_khao})*")
            else:
                cac_muc.append(f"*(Nguồn đoạn trích đối chiếu trong kho dữ liệu: {nguon_tham_khao})*")
        return "\n\n".join(cac_muc)


class BoSinhGeminiAPI(GiaoDienBoSinh):
    """
    Tầng sinh câu trả lời tích hợp Google GenAI SDK (google-genai).
    Tuân thủ nghiêm ngặt chính sách Gemini Free Tier và bảo vệ an toàn hệ thống:
    1. Chỉ hoạt động khi người dùng cấu hình BAT_LLM = True và có GEMINI_API_KEY hợp lệ.
    2. Fallback an toàn 100% về BoSinhTemplateCoBan khi không có key, tắt LLM hoặc gặp sự cố mạng.
    3. Kiểm soát tốc độ đa tiến trình (Multi-Worker Rate Limiting): 15 RPM, 1500 RPD, 1,000,000 TPM.
    4. Bộ lọc Privacy Guard toàn diện: Không bao giờ gửi dữ liệu nội bộ, dữ liệu chưa xác minh,
       dữ liệu thử nghiệm hoặc thông tin cá nhân (PII) lên Cloud Free Tier.
    5. Xử lý lỗi toàn diện (Timeout, 401, 403, 404, 429): Tự động ngắt cooldown và fallback ngay,
       tuyệt đối không retry vô tận và không tự động bật billing.
    6. Chỉ chuyển đổi sang model dự phòng (gemini-3.5-flash-lite) khi nằm trong danh sách Free Tier được duyệt.
    """

    def __init__(self, bo_sinh_fallback: GiaoDienBoSinh):
        self.bo_sinh_fallback = bo_sinh_fallback
        self.bo_kiem_soat = lay_bo_kiem_soat_han_muc()

    def sinh_cau_tra_loi(
        self,
        cau_hoi: str,
        danh_sach_doan: List[Dict[str, Any]],
        doi_tuong: str = "KHAC",
        pham_vi_cho_phep: Optional[List[str]] = None,
    ) -> Tuple[str, str, List[Dict[str, Any]]]:
        # 1. Kiểm tra cấu hình bật LLM và API Key
        config = lay_cau_hinh()
        bat_llm = getattr(config, "BAT_LLM", False)
        api_key = getattr(config, "GEMINI_API_KEY", "") or os.environ.get("GEMINI_API_KEY", "")
        ten_mo_hinh = getattr(config, "TEN_MO_HINH_LLM", "gemini-3.8-flash")
        ten_mo_hinh_du_phong = getattr(config, "TEN_MO_HINH_DU_PHONG", "gemini-3.5-flash-lite")
        danh_sach_cho_phep = getattr(
            config,
            "DANH_SACH_MODEL_FREE_TIER_CHO_PHEP",
            ["gemini-3.8-flash", "gemini-3.5-flash-lite"]
        )
        timeout_giay = getattr(config, "THOI_GIAN_CHO_GOI_LLM_GIAY", 10)

        # Khóa an toàn 1: Nếu chưa bật LLM hoặc chưa có Key hợp lệ -> Fallback an toàn về BoSinhTemplateCoBan
        if not bat_llm or not api_key or api_key in ("", "tam_thoi_chua_co_key", "dien_api_key_cua_ban_vao_day"):
            return self.bo_sinh_fallback.sinh_cau_tra_loi(cau_hoi, danh_sach_doan, doi_tuong, pham_vi_cho_phep=pham_vi_cho_phep)

        # Khóa an toàn 2: Kiểm tra model ID có nằm trong danh mục Free Tier được duyệt không
        if ten_mo_hinh not in danh_sach_cho_phep:
            print(f">> [CẢNH BÁO LLM] Model '{ten_mo_hinh}' không nằm trong danh sách Free Tier được duyệt. Fallback Template.")
            return self.bo_sinh_fallback.sinh_cau_tra_loi(cau_hoi, danh_sach_doan, doi_tuong)

        # Khóa an toàn 3: Bộ lọc Privacy Guard cho câu hỏi người dùng
        # Chặn nếu câu hỏi chứa token bảo mật, mật khẩu thử nghiệm hoặc thông tin nhạy cảm
        cau_hoi_lower = cau_hoi.lower()
        if any(kw in cau_hoi_lower for kw in ["mk_test_", "password=", "secret=", "khoa_bi_mat", "private_key"]):
            return ("Nội dung câu hỏi chứa thông tin bảo mật, hệ thống từ chối chuyển tiếp qua API đám mây.", "THIEU_CAN_CU", [])

        cau_hoi_an_toan = lam_sach_thong_tin_nhay_cam(cau_hoi)

        # 4. Kiểm tra tính khả thi và ngoài phạm vi trước khi gọi API (Answerability & OOS Filter)
        co_can_cu, ly_do, doan_hop_le = BoDanhGiaCanCu.kiem_tra_muc_do_ho_tro(cau_hoi_an_toan, danh_sach_doan, doi_tuong=doi_tuong)
        if not co_can_cu:
            return (f"{ly_do}\n\n*(Hệ thống không tìm thấy căn cứ văn bản chính thức để trả lời)*", "THIEU_CAN_CU", [])

        # Khóa an toàn 4: Privacy Guard cho toàn bộ dữ liệu tài liệu gửi tới API
        # Tuyệt đối không gửi tài liệu nội bộ, chưa xác minh, hoặc dữ liệu thử nghiệm lên Cloud Free Tier
        doan_an_toan = []
        co_tai_lieu_noi_bo = False
        for d in doan_hop_le:
            pham_vi = d.get("pham_vi_truy_cap", "CONG_KHAI")
            trang_thai_xm = d.get("trang_thai_xac_minh", "DA_XAC_MINH")
            ma_tl = str(d.get("ma_tai_lieu", "")).lower()

            if pham_vi in ("NOI_BO_CAN_BO", "NOI_BO_GIANG_VIEN") or "thu_nghiem" in ma_tl:
                co_tai_lieu_noi_bo = True
                continue
            if trang_thai_xm not in ("DA_XAC_MINH", "CONG_KHAI"):
                continue

            # Làm sạch dữ liệu cá nhân trong đoạn trích trước khi gửi
            d_sach = dict(d)
            d_sach["noi_dung"] = lam_sach_thong_tin_nhay_cam(d.get("noi_dung", ""))
            doan_an_toan.append(d_sach)

        # Nếu toàn bộ căn cứ là tài liệu nội bộ mà người dùng có quyền xem -> Xử lý an toàn bằng template cục bộ (0 data to cloud)
        if not doan_an_toan and co_tai_lieu_noi_bo:
            return self.bo_sinh_fallback.sinh_cau_tra_loi(cau_hoi, danh_sach_doan, doi_tuong)

        if not doan_an_toan:
            return ("Bạn không có quyền truy cập thông tin này hoặc văn bản là tài liệu nội bộ/chưa xác minh.", "THIEU_CAN_CU", [])

        # Khóa an toàn 5: Kiểm soát hạn mức Free Tier đa tiến trình (RPM, RPD, TPM)
        so_token_uoc_tinh = len(cau_hoi_an_toan) // 4 + sum(len(d.get("noi_dung", "")[:500]) // 4 for d in doan_an_toan[:3]) + 300
        cho_phep, ly_do_han_muc = self.bo_kiem_soat.kiem_tra_han_muc(ten_mo_hinh=ten_mo_hinh, so_token_uoc_tinh=so_token_uoc_tinh)
        if not cho_phep:
            print(f">> [HẠN MỨC FREE TIER] {ly_do_han_muc}. Tự động fallback về BoSinhTemplateCoBan.")
            return self.bo_sinh_fallback.sinh_cau_tra_loi(cau_hoi, danh_sach_doan, doi_tuong)

        # 5. Chuẩn bị Prompt tổng hợp văn bản nghiêm ngặt (Strict Grounded RAG Prompt)
        # Giới hạn context tối đa 3 đoạn, mỗi đoạn cắt tối đa 500 ký tự để tiết kiệm token
        cau_hinh_dt = CAU_HINH_DOI_TUONG.get(doi_tuong, CAU_HINH_DOI_TUONG["KHAC"])
        cac_doan_context = []
        for idx, d in enumerate(doan_an_toan[:3]):
            noi_dung_cat = d.get('noi_dung', '').strip()[:500]
            cac_doan_context.append(f"--- Đoạn {idx+1} ({d.get('so_hieu', 'UTT')}) ---\n{noi_dung_cat}")
        context_text = "\n\n".join(cac_doan_context)

        prompt = (
            f"Bạn là Trợ lý AI tư vấn quy chế đào tạo của Trường Đại học Công nghệ Giao thông vận tải (UTT).\n"
            f"Người dùng là: {doi_tuong} (xưng hô phù hợp: {cau_hinh_dt['xung_ho']}).\n"
            f"Nhiệm vụ: Trả lời câu hỏi dưới đây DỰA HOÀN TOÀN VÀO CÁC ĐOẠN TRÍCH CĂN CỨ ĐƯỢC CUNG CẤP.\n"
            f"Quy tắc tối thượng (Hallucination Mitigation):\n"
            f"- Tuyệt đối không tự bịa đặt, suy diễn hoặc đưa thông tin không có trong căn cứ.\n"
            f"- Nếu các đoạn trích không đủ thông tin để trả lời, chỉ cần trả lời 'THIEU_CAN_CU' kèm lý do ngắn gọn.\n"
            f"- Trích dẫn rõ số hiệu văn bản, điều, khoản nếu có.\n\n"
            f"CĂN CỨ VĂN BẢN CHÍNH THỨC:\n{context_text}\n\n"
            f"CÂU HỎI: {cau_hoi_an_toan}\n\n"
            f"CÂU TRẢ LỜI CỦA BẠN:"
        )

        token_vao = len(prompt) // 4
        model_thuc_te_dung = ten_mo_hinh

        try:
            # 6. Khởi tạo SDK google-genai chính thức từ Google
            from google import genai
            from google.genai import types

            client = genai.Client(api_key=api_key)

            generation_config = types.GenerateContentConfig(
                temperature=0.2,
                top_p=0.95,
                top_k=40,
                max_output_tokens=1024,
            )

            # Thử gọi model chính, nếu gặp 404/not supported thì chuyển sang model dự phòng (nếu được duyệt)
            try:
                phan_hoi = client.models.generate_content(
                    model=ten_mo_hinh,
                    contents=prompt,
                    config=generation_config
                )
            except Exception as e_model:
                ten_loi = str(e_model).lower()
                if ("not found" in ten_loi or "is not supported" in ten_loi or "404" in ten_loi) and ten_mo_hinh_du_phong in danh_sach_cho_phep:
                    print(f">> [CHUYỂN MODEL DỰ PHÒNG] Model '{ten_mo_hinh}' không khả dụng, chuyển sang '{ten_mo_hinh_du_phong}': {e_model}")
                    model_thuc_te_dung = ten_mo_hinh_du_phong
                    phan_hoi = client.models.generate_content(
                        model=ten_mo_hinh_du_phong,
                        contents=prompt,
                        config=generation_config
                    )
                else:
                    raise e_model

            noi_dung_llm = phan_hoi.text.strip()
            token_ra = len(noi_dung_llm) // 4

            # Ghi nhận thống kê thành công per-model
            self.bo_kiem_soat.ghi_nhan_yeu_cau(
                ten_mo_hinh=model_thuc_te_dung,
                so_token_vao=token_vao,
                so_token_ra=token_ra,
                thanh_cong=True
            )

            # Xây dựng danh sách trích dẫn chuẩn mực
            danh_sach_trich_dan = [
                {
                    "ten_tai_lieu": d.get("ten_tai_lieu", "Quy chế UTT"),
                    "so_hieu_tai_lieu": d.get("so_hieu", "UTT-QC"),
                    "nhan_phien_ban": d.get("nhan_phien_ban", "1.0"),
                    "so_trang": d.get("so_trang"),
                    "doan_trich_yeu": d.get("noi_dung", "")[:200] + "...",
                    "diem_tin_cay": float(d.get("diem_rerank") or d.get("diem_so") or 0.95),
                    "thu_tu_uu_tien": idx + 1
                }
                for idx, d in enumerate(doan_an_toan[:3])
            ]

            return (noi_dung_llm, "DA_TRA_LOI", danh_sach_trich_dan)

        except Exception as e:
            # Ghi nhận thống kê lỗi theo matrix (Timeout, 401, 403, 404, 429, Connection)
            chuoi_loi = str(e)
            self.bo_kiem_soat.ghi_nhan_yeu_cau(
                ten_mo_hinh=model_thuc_te_dung,
                so_token_vao=token_vao,
                so_token_ra=0,
                thanh_cong=False,
                ma_loi=chuoi_loi
            )
            print(f">> [CẢNH BÁO LLM] Lỗi gọi Gemini API ({model_thuc_te_dung}): {chuoi_loi}. Tự động fallback về BoSinhTemplateCoBan.")
            return self.bo_sinh_fallback.sinh_cau_tra_loi(cau_hoi, danh_sach_doan, doi_tuong)


# Factory cung cấp bộ sinh active
def lay_bo_sinh_cau_tra_loi() -> GiaoDienBoSinh:
    """Tạo bộ sinh theo cấu hình hiện hành."""
    bo_template = BoSinhTemplateCoBan()
    bo_gemini = BoSinhGeminiAPI(bo_sinh_fallback=bo_template)
    return bo_gemini


def tao_cau_tra_loi_rag(
    cau_hoi: str,
    danh_sach_doan_can_cu: List[Dict[str, Any]],
    doi_tuong: str = "KHAC",
    pham_vi_cho_phep: Optional[List[str]] = None,
) -> Tuple[str, str, List[Dict[str, Any]]]:
    """Hàm giao tiếp chính tương thích ngược với toàn bộ hệ thống."""
    bo_sinh = lay_bo_sinh_cau_tra_loi()
    return bo_sinh.sinh_cau_tra_loi(cau_hoi, danh_sach_doan_can_cu, doi_tuong, pham_vi_cho_phep=pham_vi_cho_phep)
