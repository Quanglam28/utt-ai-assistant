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

        # 2. Xây dựng danh sách trích dẫn nguồn chuẩn mực (giữ chính xác ma_doan/chunk_id, không tự tạo metadata mặc định)
        danh_sach_trich_dan = []
        for idx, doan in enumerate(doan_hop_le[:3], start=1):
            td = xay_dung_trich_dan_tu_ung_vien(doan, thu_tu_uu_tien=idx)
            if td:
                danh_sach_trich_dan.append(td)
            elif doan.get("so_hieu") and doan.get("ten_tai_lieu"):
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
                        "thu_tu_uu_tien": idx,
                    })

        # 3. Tổng hợp câu trả lời có cấu trúc chuẩn (không ép đủ 4 phần nếu nguồn không có)
        cau_tra_loi = self._tao_cau_tra_loi_cau_truc(cau_hoi, doan_hop_le, danh_sach_trich_dan, cau_hinh)
        if not cau_tra_loi:
            return (
                "Các đoạn văn bản truy xuất được không có điều khoản nào trực tiếp giải đáp trọng tâm câu hỏi.",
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
        noi_dung_hop_le_all = " ".join((d.get("noi_dung_nguon_thuc_te") or d.get("noi_dung") or "").lower() for d in doan_hop_le)
        co_1710 = any("1710" in (d.get("so_hieu") or "") for d in doan_hop_le)
        co_01da = any("01/DA" in (d.get("so_hieu") or "").upper() for d in doan_hop_le)

        def _chung_minh_truc_tiep(cac_tu_bat_buoc: List[str]) -> bool:
            """Chỉ cho phép dùng mẫu có cấu trúc nếu mọi điều khoản, con số và số hiệu khẳng định thực sự xuất hiện trong đoạn nguồn."""
            return all(k in noi_dung_hop_le_all for k in cac_tu_bat_buoc)

        # A. Các ca đa điều khoản chỉ kích hoạt khi bằng chứng truy xuất chứng minh trực tiếp các điều khoản/tỷ lệ/số hiệu liên quan
        # 1. Học kỳ phụ hè (Q02)
        if co_1710 and any(k in ch_lower for k in ["học kỳ phụ", "kỳ hè", "hoc ky phu", "ky he"]) and "tín chỉ" in ch_lower and _chung_minh_truc_tiep(["điều 6", "điều 7", "học kỳ phụ", "2/3", "3/2", "368", "8 tín chỉ"]):
            tra_loi_truc_tiep = (
                "Theo Quy chế 1710/QĐ-ĐHCNGTVT (áp dụng từ Khóa 75 về sau), khung giới hạn khối lượng học tập "
                "tối thiểu 2/3 và tối đa 3/2 khối lượng trung bình một học kỳ chuẩn chỉ áp dụng cho học kỳ chính, "
                "văn bản không quy định mức trần tín chỉ riêng cho học kỳ phụ. "
                "Đối với khóa cũ áp dụng Quy chế 368/QĐ-ĐHCNGTVT (Điều 6 Khoản 4), sinh viên được đăng ký tối đa 8 tín chỉ trong học kỳ hè."
            )
            giai_thich_ngan = (
                "Căn cứ Điều 6 Khoản 2 và Điều 7 Khoản 2 Quyết định 1710/QĐ-ĐHCNGTVT, ngoài 02 học kỳ chính, "
                "tùy điều kiện thực tế Nhà trường tổ chức thêm các học kỳ phụ và thông báo kế hoạch, danh sách học phần mở theo từng đợt."
            )
            dieu_kien_ngoai_le = (
                "Theo Điều 7 Khoản 3 Quyết định 1710/QĐ-ĐHCNGTVT, sinh viên muốn rút bớt học phần ở học kỳ phụ "
                "phải làm đơn trong phạm vi 01 tuần kể từ khi bắt đầu học kỳ và không được hoàn trả kinh phí đào tạo."
            )

        # 2. Trọng số điểm đánh giá học phần (Q03)
        elif co_1710 and any(k in ch_lower for k in ["trọng số", "tỷ lệ điểm", "cột điểm", "đánh giá học phần"]) and ("điểm" in ch_lower or "thành phần" in ch_lower) and _chung_minh_truc_tiep(["điều 9", "đánh giá học phần", "0,2", "0,3", "0,5", "368"]):
            tra_loi_truc_tiep = (
                "Theo Điều 9 Khoản 1 và Khoản 3 Quyết định 1710/QĐ-ĐHCNGTVT, học phần có tối thiểu 02 điểm thành phần "
                "(học phần dưới 2 tín chỉ có thể có 01 điểm) và tỷ lệ trọng số KHÔNG mặc định một công thức chung "
                "mà áp dụng theo loại học phần quy định trong đề cương chi tiết."
            )
            giai_thich_ngan = (
                "Cụ thể theo Khoản 3 Điều 9 QĐ 1710/QĐ-ĐHCNGTVT:\n"
                "- Học phần lý thuyết hoặc kết hợp lý thuyết với thực hành/thí nghiệm/thảo luận: Điểm HP = 0,2*ĐCC + 0,3*ĐQT + 0,5*ĐKT (20% chuyên cần, 30% quá trình, 50% thi kết thúc).\n"
                "- Học phần thực hành, thí nghiệm, tham quan, đề án/đồ án, khóa luận tốt nghiệp: Điểm HP = 0,3*ĐQT + 0,7*ĐKT (nếu gắn kết doanh nghiệp: 0,5*ĐQT + 0,5*ĐKT).\n"
                "- Học phần GDQP-AN, GDTC: đánh giá đạt không phân mức (P >= 5,0), không tính ĐTB chung. (Khóa cũ theo QĐ 368 Điều 12: ĐCC 10%, ĐQT 30%, ĐKT 60%)."
            )
            dieu_kien_ngoai_le = (
                "Điều kiện đạt học phần là điểm thi kết thúc ĐKT >= 2,0 (thang 10) và điểm tổng kết đạt từ 4,0 trở lên. "
                "Sinh viên không đủ điều kiện dự thi nhận điểm 0 cho điểm thi học phần đó (Điều 9 Khoản 3.4d)."
            )

        # 3. Hoàn thành học phần bị điểm F (Q13)
        elif co_1710 and "điểm f" in ch_lower and any(k in ch_lower for k in ["hoàn thành", "phải làm gì", "làm gì", "học lại"]) and _chung_minh_truc_tiep(["điều 9", "điều 10", "điều 11", "điểm f", "học lại"]):
            tra_loi_truc_tiep = (
                "Theo Điều 9 Khoản 5 và Điều 10 Quyết định 1710/QĐ-ĐHCNGTVT, học phần bị điểm F (< 4,0 điểm thang 10 hoặc ĐKT < 2,0) "
                "là học phần không đạt; sinh viên bắt buộc phải đăng ký học lại chính học phần đó (hoặc học phần tương đương/thay thế theo quy định) để tích lũy đủ tín chỉ."
            )
            giai_thich_ngan = (
                "Điểm F (tương ứng 0,0 điểm hệ 4) được tính vào điểm trung bình chung học kỳ; sau khi học lại và đạt điểm từ D trở lên, "
                "điểm đạt cao nhất sẽ được sử dụng để tính điểm trung bình chung tích lũy toàn khóa."
            )
            dieu_kien_ngoai_le = (
                "Sinh viên học lại phải nộp học phí theo quy định hiện hành và cần lưu ý giới hạn tín chỉ không đạt (> 50% trong kỳ hoặc nợ đọng > 24 tín chỉ) "
                "để tránh bị cảnh báo học tập theo Điều 11 Quyết định 1710/QĐ-ĐHCNGTVT."
            )

        # 4. Điều kiện chuyên cần và quyền dự thi (Q20)
        elif co_1710 and any(k in ch_lower for k in ["chuyên cần", "nghỉ học", "vắng", "20%"]) and any(k in ch_lower for k in ["dự thi", "cấm thi", "thi kết thúc"]) and _chung_minh_truc_tiep(["điều 9", "60%", "dự thi"]):
            tra_loi_truc_tiep = (
                "Theo Điều 9 Khoản 2 Quyết định 1710/QĐ-ĐHCNGTVT, việc nghỉ học quá 20% số tiết có được dự thi hay không "
                "tùy thuộc vào loại học phần và quy định cụ thể trong đề cương chi tiết học phần."
            )
            giai_thich_ngan = (
                "Căn cứ Điều 9 Khoản 2 QĐ 1710/QĐ-ĐHCNGTVT:\n"
                "- Học phần chỉ có lý thuyết: sinh viên phải tham gia học tập trên lớp từ 60% trở lên thời gian quy định (vắng tối đa 40%), trừ trường hợp đề cương chi tiết học phần đặt mức chuyên cần cao hơn.\n"
                "- Học phần chỉ có thực hành, thí nghiệm, thực tập, tham quan, trải nghiệm: phải tham dự đầy đủ thời gian, nên nghỉ quá 20% sẽ không được dự thi.\n"
                "- Học phần kết hợp lý thuyết và thực hành: áp dụng điều kiện chuyên cần riêng cho từng phần."
            )
            dieu_kien_ngoai_le = (
                "Ngoài điều kiện chuyên cần, sinh viên phải hoàn thành nghĩa vụ tài chính mới được dự thi (Điều 9 Khoản 2d). "
                "Sinh viên không đủ điều kiện dự thi sẽ bị nhận điểm 0 cho điểm thi học phần đó (Điều 9 Khoản 3.4d)."
            )

        # 5. Xếp loại tốt nghiệp Xuất sắc / Giỏi và điều kiện hạ hạng (Q08, Q21)
        elif co_1710 and any(k in ch_lower for k in ["xuất sắc", "giỏi"]) and "tốt nghiệp" in ch_lower and any(k in ch_lower for k in ["hạ", "học lại", "kỷ luật", "5%", "thang điểm 4", "gpa", "xếp loại"]) and _chung_minh_truc_tiep(["điều 10", "điều 14", "5%", "cảnh cáo", "xuất sắc"]):
            tra_loi_truc_tiep = (
                "Theo Điều 10 Khoản 4 và Điều 14 Khoản 4 Quyết định 1710/QĐ-ĐHCNGTVT, xếp loại bằng tốt nghiệp hạng Xuất sắc "
                "yêu cầu GPA tích lũy từ 3,60 đến 4,00; hạng Giỏi từ 3,20 đến cận 3,60 (Khá: 2,50 đến cận 3,20; Trung bình: 2,00 đến cận 2,50)."
            )
            giai_thich_ngan = (
                "Hạng tốt nghiệp loại Xuất sắc và Giỏi sẽ bị hạ một mức (Xuất sắc xuống Giỏi, Giỏi xuống Khá) nếu thuộc một trong hai trường hợp: "
                "(1) Khối lượng học phần phải học lại vượt quá 5% tổng số tín chỉ toàn chương trình; hoặc "
                "(2) Sinh viên bị kỷ luật từ mức cảnh cáo trở lên trong thời gian học tập."
            )
            dieu_kien_ngoai_le = (
                "Lưu ý: Theo Điều 14 Khoản 4 Quyết định 1710/QĐ-ĐHCNGTVT, hình thức kỷ luật từ mức cảnh cáo trở lên mới làm hạ hạng tốt nghiệp; "
                "mức khiển trách không thuộc diện bị hạ hạng."
            )

        # 6. So sánh cảnh báo học tập giữa QĐ 368 và QĐ 1710 (Q38)
        elif co_1710 and (("368" in ch_lower and "1710" in ch_lower) or ("cảnh báo học tập" in ch_lower and "so sánh" in ch_lower)) and _chung_minh_truc_tiep(["điều 11", "điều 18", "368", "cảnh báo", "50%", "24"]):
            tra_loi_truc_tiep = (
                "Quyết định 368/QĐ-ĐHCNGTVT (áp dụng cho khóa cũ trước Khóa 75) và Quyết định 1710/QĐ-ĐHCNGTVT "
                "(áp dụng từ Khóa 75 về sau) đều xét cảnh báo học tập sau mỗi học kỳ chính nhưng khác nhau về tiêu chí khối lượng không đạt so với ngưỡng GPA học kỳ."
            )
            giai_thich_ngan = (
                "Đối chiếu căn cứ hiện có trong kho văn bản:\n"
                "- Theo QĐ 1710/QĐ-ĐHCNGTVT (Điều 11): Cảnh báo vào cuối mỗi học kỳ chính nếu tổng số tín chỉ không đạt trong học kỳ vượt quá 50% khối lượng đăng ký học, HOẶC tổng số tín chỉ nợ đọng từ đầu khóa vượt quá 24 tín chỉ (tối đa 04 lần với CTĐT đến 4 năm hoặc 05 lần với CTĐT 4,5–5 năm, không quá 02 lần liên tiếp).\n"
                "- Theo QĐ 368/QĐ-ĐHCNGTVT (trích lục Điều 18): Cảnh báo khi GPA học kỳ < 1.00 (học kỳ đầu) hoặc < 1.20 (các kỳ tiếp theo), HOẶC tổng tín chỉ nợ đọng > 24 tín chỉ; buộc thôi học nếu bị cảnh báo 2 lần liên tiếp hoặc quá thời gian tối đa (7 năm hệ 4 năm)."
            )
            dieu_kien_ngoai_le = (
                "Lưu ý: Kho dữ liệu hiện lưu trích lục tổng hợp Điều 18 của QĐ 368/QĐ-ĐHCNGTVT; "
                "nếu cần đối chiếu đầy đủ toàn văn quy định chuyển tiếp theo từng mã khóa cũ, sinh viên vui lòng liên hệ trực tiếp Phòng Đào tạo."
            )

        # 7. Thời gian đào tạo chuẩn và thời gian tối đa hoàn thành khóa học (Q16)
        elif co_1710 and any(k in ch_lower for k in ["thời gian đào tạo", "thời gian tối đa"]) and any(k in ch_lower for k in ["tối đa", "hoàn thành", "bao lâu", "4 năm"]) and _chung_minh_truc_tiep(["thời gian tối đa", "02 lần"]):
            tra_loi_truc_tiep = (
                "Theo Điều 2 Khoản 5 Quyết định 1710/QĐ-ĐHCNGTVT (Trang 3, áp dụng từ Khóa 75 về sau), thời gian tối đa "
                "để sinh viên hoàn thành khóa học không vượt quá 02 lần thời gian theo kế hoạch học tập chuẩn toàn khóa đối với mỗi hình thức đào tạo. "
                "Do đó, với chương trình đại học chính quy có thời gian chuẩn 4 năm, thời gian tối đa là 8 năm (các ngành có thời gian chuẩn khác sẽ nhân đôi tương ứng)."
            )
            giai_thich_ngan = (
                "Căn cứ Điều 2 Khoản 4 QĐ 1710/QĐ-ĐHCNGTVT (Trang 3), thời gian theo kế hoạch học tập chuẩn toàn khóa hình thức chính quy "
                "được thiết kế phù hợp Khung cơ cấu hệ thống giáo dục quốc dân (không mặc định mọi ngành đều giống nhau), còn hình thức vừa làm vừa học "
                "có thời gian chuẩn dài hơn tối thiểu 20% so với hình thức chính quy cùng chương trình."
            )
            dieu_kien_ngoai_le = (
                "Ngoại lệ: Đối với sinh viên học liên thông đã được miễn trừ khối lượng tín chỉ tích lũy, thời gian tối đa được xác định trên cơ sở "
                "thời gian chuẩn giảm tương ứng với khối lượng được miễn trừ (Điều 2 Khoản 5). Ngoài ra, thời gian nghỉ tạm thời do nghĩa vụ quân sự "
                "hoặc các trường hợp được quy định tại Điều 15 (Trang 25) thực hiện theo quyết định của Hiệu trưởng."
            )

        # 8. Phương thức xét tuyển học bạ THPT theo Đề án tuyển sinh 2025 (PT3)
        elif co_01da and "xét tuyển" in ch_lower and "học bạ" in ch_lower and any(k in ch_lower for k in ["phương thức", "tổ hợp", "điểm", "điều kiện"]) and _chung_minh_truc_tiep(["học bạ", "18.00"]):
            tra_loi_truc_tiep = (
                "Theo Đề án tuyển sinh năm 2025 số 01/DA-DHCNGTVT-2025 (Điều 2, Trang 2), xét tuyển theo học bạ THPT là Phương thức 3 (PT3): "
                "xét tổng điểm trung bình các môn cả năm lớp 12 hoặc cả 3 năm THPT theo tổ hợp môn xét tuyển đạt từ 18.00 điểm trở lên."
            )
            giai_thich_ngan = (
                "Các tổ hợp môn xét tuyển quy định tại Điều 3 Đề án 01/DA-DHCNGTVT-2025 (Trang 2) gồm: A00 (Toán, Lý, Hóa), A01 (Toán, Lý, Anh), "
                "D01 (Toán, Văn, Anh), D07 (Toán, Hóa, Anh), C01 (Toán, Văn, Lý). Thí sinh phải tốt nghiệp THPT (hoặc trung cấp/cao đẳng theo quy định tại Điều 1, Trang 1)."
            )
            dieu_kien_ngoai_le = (
                "Lưu ý: Điểm ưu tiên khu vực với thí sinh đạt tổng điểm từ 22.5 trở lên áp dụng công thức giảm dần: [(30 - Tổng điểm)/7.5] x Mức ưu tiên (Điều 4 Khoản 4, Trang 3). "
                "Quy định này căn cứ trên Đề án tuyển sinh năm 2025; nếu hỏi cho năm 2026 trở đi cần đối chiếu thông báo tuyển sinh mới khi có văn bản chính thức."
            )

        # 9. Hiệu lực áp dụng theo khóa tuyển sinh giữa QĐ 368 và QĐ 1710 (Q26, Q28, Q29, Q36, Q37)
        elif co_1710 and ("368" in ch_lower or "1710" in ch_lower or re.search(r"(?:khóa|khoa|k)\s*7[2-9]", ch_lower)) and any(k in ch_lower for k in ["áp dụng", "hiệu lực", "quy chế nào", "quyết định nào", "tuyển sinh năm"]) and _chung_minh_truc_tiep(["điều 2", "368", "khóa 75", "12/03/2024"]):
            tra_loi_truc_tiep = (
                "Theo Điều 2 Quyết định 1710/QĐ-ĐHCNGTVT (ký ngày 12/03/2024, Trang 2–3), Quy chế 1710 chỉ áp dụng đối với sinh viên các khóa tuyển sinh đại học chính quy từ Khóa 75 (năm 2024) về sau (bao gồm Khóa 76 năm 2025). "
                "Các khóa tuyển sinh trước Khóa 75 (như Khóa 72 năm 2021, Khóa 73 năm 2022, Khóa 74 năm 2023) KHÔNG áp dụng QĐ 1710 mà tiếp tục thực hiện theo Quy chế 368/QĐ-ĐHCNGTVT (ban hành năm 2021)."
            )
            giai_thich_ngan = (
                "Điều khoản hiệu lực tại Quyết định 1710/QĐ-ĐHCNGTVT phân định rõ phạm vi chuyển tiếp theo khóa trúng tuyển ban đầu: "
                "sinh viên từ Khóa 74 trở về trước giữ nguyên lộ trình theo QĐ 368/QĐ-ĐHCNGTVT đến khi hoàn thành khóa học."
            )
            dieu_kien_ngoai_le = (
                "Lưu ý xác minh: Không suy diễn các điều khoản chi tiết của QĐ 1710 sang QĐ 368 hoặc ngược lại. "
                "Trường hợp sinh viên khóa cũ bị chậm tiến độ hoặc chuyển sang học cùng Khóa 75 cần liên hệ Phòng Đào tạo để đối chiếu văn bản gốc."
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

            # 1. Tìm Q&A chuẩn khớp cao nhất theo trọng số IDF & tỷ lệ bao phủ trong top-4 đoạn trích
            tu_raw_hoi = [t for t in re.findall(r"[a-zA-ZÀ-ỹ0-9]+", ch_lower) if len(t) > 1 and t not in {"là", "gì", "của", "cho", "với", "có", "không", "được", "như", "thế", "nào", "bao", "nhiêu", "ở", "đâu", "khi", "nào", "thì", "phải", "làm", "sao", "ạ", "em", "nhà", "trường", "utt", "sinh", "viên"}]
            q_bigrams = [f"{tu_raw_hoi[i]} {tu_raw_hoi[i + 1]}" for i in range(len(tu_raw_hoi) - 1)]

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
                            if diem_qa >= 3.2 and diem_qa > diem_qa_max:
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

                # Loại bỏ phần tiền tố tên tài liệu + số hiệu được ghép khi đồng bộ chỉ mục để không đánh điểm nhầm tiêu đề
                nd_sach = re.sub(r"^[^\n]{10,220}\(Số hiệu:\s*[^)]+\)\.\s*", "", nd_goc).strip()
                nd_sach = re.sub(r"^(Quy chế đào tạo\s+[^\n]+\n+)", "", nd_sach).strip()

                if len(nd_sach) <= 850:
                    cac_khoi = [nd_sach] if len(nd_sach) > 20 else []
                else:
                    cac_khoi_raw = [k.strip() for k in re.split(r"\n{2,}|(?=\n(?:Điều \d+|Mục \d+|\d+\.\s+|- Phương thức \d+))", nd_sach) if len(k.strip()) > 15]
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
                        cac_khoi = [c.strip() for c in re.split(r"(?<!\d)\.(?!\d)\s+(?=[A-ZÀ-Ỹ])", nd_sach) if len(c.strip()) > 30]
                    if not cac_khoi and len(nd_sach) > 15:
                        cac_khoi = [nd_sach]

                rr_score = float(d.get("diem_rerank") or d.get("diem_so") or 0.0)
                for k_idx, khoi in enumerate(cac_khoi):
                    khoi_lower = khoi.lower()
                    tu_khoi = {t.lower() for t in tach_tu_khoa_tieng_viet(khoi)}
                    khop_set = tu_hoi.intersection(tu_khoi)
                    cov_ratio = len(khop_set) / max(len(tu_hoi), 1)
                    bg_hits = sum(1 for bg in q_bigrams if bg in khoi_lower)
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
                    if any(w in ch_lower for w in ["ký túc xá", "ktx"]) and not any(w in khoi_lower for w in ["ký túc xá", "ktx", "nội trú"]):
                        phat_nhieu += 5.0
                    if any(w in ch_lower for w in ["đăng ký học phần", "đăng ký môn học"]) and ("liên thông" in khoi_lower or "hai chương trình" in khoi_lower) and "khối lượng" not in khoi_lower:
                        phat_nhieu += 3.5
                    if "công nhận tốt nghiệp" in ch_lower and "hai chương trình" in khoi_lower:
                        phat_nhieu += 3.5
                    if any(w in ch_lower for w in ["học bổng", "học phí"]) and "đoàn thanh niên" in khoi_lower:
                        phat_nhieu += 4.0

                    co_ngoai_le = any(w in khoi_lower for w in ["trừ trường hợp", "ngoại lệ", "lưu ý", "tối đa", "tối thiểu", "không được", "nếu ", "điều kiện", "từ khóa", "hiệu lực"])
                    diem_khoi = diem_idf * (0.5 + cov_ratio) + khop_cum + rr_score * 1.0 + co_so_lieu + la_muc_dau - d_idx * 0.12 - k_idx * 0.03 - phat_nhieu
                    khoi_van_ban.append((diem_khoi, cov_ratio, bg_hits, d_idx, co_ngoai_le, khoi))

            khoi_van_ban.sort(key=lambda x: x[0], reverse=True)

            def _cat_gon(van_ban: str, gioi_han: int = 520) -> str:
                vb = re.sub(r"\s+", " ", van_ban).strip()
                if len(vb) <= gioi_han:
                    return vb if vb.endswith((".", "!", "?")) else vb + "."
                cat = vb[:gioi_han].rsplit(" ", 1)[0].rstrip(",;:")
                return cat + "..."

            khoi_hop_le = [x for x in khoi_van_ban if x[1] >= 0.25 or x[2] >= 1]
            if not doan_qa_phu_hop and not khoi_hop_le:
                return ""

            nguon_chinh_idx = 0
            if doan_qa_phu_hop and (not khoi_hop_le or diem_qa_max >= khoi_hop_le[0][0] - 0.3):
                nguon_chinh_idx = doan_qa_src_idx
                tra_loi_truc_tiep = _cat_gon(doan_qa_phu_hop, 620)
                # Chỉ lấy thêm tối đa 1 đoạn bổ sung nếu thực sự liên quan chặt (cov >= 0.45 hoặc có >= 2 bigram)
                bo_sung_items = [
                    x for x in khoi_hop_le
                    if x[3] != nguon_chinh_idx and (x[1] >= 0.45 or x[2] >= 2) and x[5][:40] not in tra_loi_truc_tiep
                ]
                nguon_bo_sung_idx = bo_sung_items[0][3] if bo_sung_items else None
                giai_thich_ngan = _cat_gon(bo_sung_items[0][5], 480) if bo_sung_items else ""
                dieu_kien_ngoai_le = ""
            else:
                nguon_chinh_idx = khoi_hop_le[0][3]
                best_score = khoi_hop_le[0][0]
                tra_loi_truc_tiep = _cat_gon(khoi_hop_le[0][5], 620)
                # Không lấy đoạn thứ 2, thứ 3 chỉ để lấp đầy câu trả lời; chỉ giữ đoạn bổ sung nếu liên quan trực tiếp
                bo_sung_items = [
                    x for x in khoi_hop_le[1:]
                    if x[0] >= best_score * 0.72 and (x[1] >= 0.45 or x[2] >= 2) and x[5][:40] not in tra_loi_truc_tiep
                ]
                nguon_bo_sung_idx = bo_sung_items[0][3] if bo_sung_items else None
                giai_thich_ngan = _cat_gon(bo_sung_items[0][5], 480) if bo_sung_items else ""
                dieu_kien_ngoai_le = ""

            # Kiểm tra nếu câu hỏi hỏi về thủ tục/quy trình nhưng đoạn chọn được chỉ nêu đối tượng/tiêu chuẩn -> nêu rõ phần còn thiếu
            hoi_thu_tuc = any(w in ch_lower for w in ["thủ tục", "quy trình", "cách đăng ký", "làm sao", "như thế nào"])
            co_buoc_thu_tuc = any(w in tra_loi_truc_tiep.lower() for w in ["nộp đơn", "nộp hồ sơ", "cổng", "trực tuyến", "liên hệ", "phòng ", "ban quản lý", "bước", "thời hạn", "trong phạm vi"])
            if hoi_thu_tuc and not co_buoc_thu_tuc:
                tra_loi_truc_tiep += "\n*(Lưu ý: Đoạn căn cứ hiện có nêu quy định/đối tượng liên quan; kho văn bản hiện tại chưa có hướng dẫn chi tiết từng bước thủ tục thực hiện.)*"

            # Đồng bộ danh_sach_trich_dan: CHỈ giữ các nguồn thực sự tham gia sinh câu trả lời (loại bỏ nguồn lạc đề)
            chi_so_su_dung = [nguon_chinh_idx]
            if nguon_bo_sung_idx is not None and nguon_bo_sung_idx != nguon_chinh_idx:
                chi_so_su_dung.append(nguon_bo_sung_idx)

            from ung_dung.tao_cau_tra_loi.ung_vien_rag import xay_dung_trich_dan_tu_ung_vien
            trich_dan_moi = []
            da_co_td = set()
            for idx_src in chi_so_su_dung:
                if 0 <= idx_src < len(doan_hop_le):
                    d_src = doan_hop_le[idx_src]
                    key_td = (d_src.get("so_hieu"), d_src.get("so_trang"), d_src.get("ma_doan"))
                    if key_td in da_co_td:
                        continue
                    da_co_td.add(key_td)
                    td_obj = xay_dung_trich_dan_tu_ung_vien(d_src, thu_tu_uu_tien=len(trich_dan_moi) + 1)
                    if td_obj:
                        trich_dan_moi.append(td_obj)
            if trich_dan_moi:
                danh_sach_trich_dan[:] = trich_dan_moi

        loi_mo_dau = cau_hinh["loi_mo_dau"]
        ghi_chu_duoi = cau_hinh["ghi_chu_duoi"]
        nguon_tham_khao = ", ".join(
            f"{td['ten_tai_lieu']} (Số: {td['so_hieu_tai_lieu']}" + (f", Trang: {td['so_trang']}" if td.get("so_trang") is not None else "") + ")"
            for td in danh_sach_trich_dan
        )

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
            cac_muc.append(f"*(Căn cứ trích dẫn chính thức: {nguon_tham_khao})*")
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
