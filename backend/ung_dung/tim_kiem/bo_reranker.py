"""
Module Tái xếp hạng (Cross-Encoder / Semantic-Lexical Reranker) cho UTT AI Assistant (STEP 4.9).
Tái chấm điểm các ứng viên hàng đầu từ Hybrid RRF (BM25 + FAISS) để:
- Tăng MRR và Recall@1, Recall@3.
- Loại trừ các đoạn văn bản có từ khóa trùng lặp nhưng nội dung lạc đề (False Positive).
- Đảm bảo trích dẫn thực sự hỗ trợ câu hỏi (Citation Faithfulness).
"""

import re
import numpy as np
from typing import List, Dict, Any, Optional
from ung_dung.tim_kiem.bo_tim_kiem import bo_dau_tieng_viet, tach_tu_khoa_tieng_viet
from ung_dung.tien_ich.phan_dinh_khoa import (
    nhan_dien_khoa_tuyen_sinh,
    nhan_dien_nam_hoc_chinh_sach,
    la_cau_hoi_chinh_sach_mien_giam_htcpht,
    doan_phu_hop_khoa,
    kiem_tra_chu_de_va_doi_tuong_hop_le,
    la_phan_mo_dau_hanh_chinh,
)

try:
    from sentence_transformers import SentenceTransformer, util
    CO_AI = True
except ImportError:
    CO_AI = False


class BoRerankerUTT:
    """
    Bộ tái xếp hạng đa tiêu chí (Multi-Criteria Reranker) kết hợp:
    1. Dense Semantic Alignment (Cross-matching vector)
    2. Exact Entity & Document Number Match (Khớp số hiệu 1710, 01/DA, 1892...)
    3. Predicate & Condition Coverage (Độ phủ vị ngữ và điều kiện câu hỏi)
    4. Domain & Cohort Alignment (Khóa 74 vs 75, Tuyển sinh vs Đào tạo)
    """

    def __init__(self, bo_vector=None):
        self.bo_vector = bo_vector

    def tinh_diem_rerank(
        self,
        cau_hoi: str,
        doan: Dict[str, Any],
        max_bm25: float = 0.0,
    ) -> float:
        """Tính điểm phù hợp chi tiết giữa câu hỏi và đoạn văn bản."""
        cau_hoi_lower = cau_hoi.lower()
        cau_hoi_kd = bo_dau_tieng_viet(cau_hoi_lower)

        noi_dung = doan.get("noi_dung", "")
        # Tách bỏ tiêu đề/số hiệu ghép ở đầu đoạn để chấm điểm trên nội dung thực
        noi_dung_body = re.sub(r"^[^\n]{10,220}\(Số hiệu:\s*[^)]+\)\.\s*", "", noi_dung).strip()
        noi_dung_lower = noi_dung_body.lower()
        noi_dung_kd = bo_dau_tieng_viet(noi_dung_lower)
        so_hieu = doan.get("so_hieu", "")

        # 1. Điểm Dense Semantic Alignment (hoặc chuẩn hóa BM25 khi tắt FAISS)
        diem_vector = float(doan.get("diem_vector") or 0.0)
        if diem_vector <= 0.0 and self.bo_vector and getattr(self.bo_vector, "mo_hinh", None) and getattr(self.bo_vector, "faiss_active", False):
            try:
                emb_q = self.bo_vector.mo_hinh.encode([cau_hoi], convert_to_numpy=True)
                emb_p = self.bo_vector.mo_hinh.encode([noi_dung_body[:350]], convert_to_numpy=True)
                diem_vector = float(np.dot(emb_q[0], emb_p[0]) / (np.linalg.norm(emb_q[0]) * np.linalg.norm(emb_p[0]) + 1e-9))
            except Exception:
                diem_vector = 0.0
        if diem_vector <= 0.0:
            bm25_val = float(doan.get("diem_bm25") or 0.0)
            if max_bm25 > 0.0 and bm25_val > 0.0:
                diem_vector = 0.35 + 0.50 * min(1.0, bm25_val / max_bm25)
            else:
                diem_so_raw = float(doan.get("diem_so") or 0.0)
                diem_vector = diem_so_raw if diem_so_raw >= 0.35 else 0.30
        diem_vector = max(0.0, min(1.0, diem_vector))

        # 2. Điểm Lexical + Bigram Coverage trên phần thân đoạn văn bản
        _tu_giao_tiep = {"cho", "hoi", "hỏi", "voi", "với", "nhe", "nhé", "nha", "xin", "chao", "chào", "thong", "thông", "tin", "utt", "truong", "trường", "nguoi", "người", "vua", "vừa"}
        tu_hoi = [
            t for t in tach_tu_khoa_tieng_viet(cau_hoi)
            if len(t) > 2 and t not in _tu_giao_tiep and bo_dau_tieng_viet(t) not in _tu_giao_tiep
        ]
        tu_doan = set(tach_tu_khoa_tieng_viet(noi_dung_body))
        tu_doan_kd = {bo_dau_tieng_viet(t) for t in tu_doan}
        if tu_hoi:
            ty_le_phu = sum(1 for t in tu_hoi if t in tu_doan or bo_dau_tieng_viet(t) in tu_doan_kd) / len(tu_hoi)
            ws_q_kd = [bo_dau_tieng_viet(t) for t in tu_hoi]
            q_bgs = [f"{ws_q_kd[i]} {ws_q_kd[i + 1]}" for i in range(len(ws_q_kd) - 1)]
            bg_cov = (sum(1 for bg in q_bgs if bg in noi_dung_kd) / len(q_bgs)) if q_bgs else 0.0
            ty_le_phu = 0.65 * ty_le_phu + 0.35 * bg_cov
        else:
            ty_le_phu = 0.5

        # 3. Điểm khớp thực thể số hiệu và tên văn bản (Entity Match)
        diem_thuc_the = 0.0
        cac_so = re.findall(r'\b\d{3,4}\b', cau_hoi_kd)
        for s in cac_so:
            if s in so_hieu or s in noi_dung_kd:
                diem_thuc_the += 0.35

        # Khớp chủ đề đăng ký tín chỉ tối thiểu/tối đa (1710 Điều 7 dùng thuật ngữ 'khối lượng tối thiểu/tối đa')
        if "tin chi" in cau_hoi_kd and any(k in cau_hoi_kd for k in ["dang ky", "toi thieu", "toi da"]):
            if "khoi luong toi thieu" in noi_dung_kd or "khoi luong toi da" in noi_dung_kd or "dieu 6. dang ky hoc phan" in noi_dung_kd:
                diem_thuc_the += 0.50
            elif any(k in noi_dung_kd for k in ["chuyen truong", "chuyen nganh", "hoc cai thien", "cong nhan ket qua"]):
                diem_thuc_the -= 0.40

        # Khớp điều khoản trọng số điểm thành phần, quy đổi điểm, hoãn thi / vắng thi có lý do chính đáng
        if any(k in cau_hoi_kd for k in ["trong so", "diem thanh phan", "tong hop hoc phan"]):
            if "0,2*" in noi_dung_kd or "0,2 *" in noi_dung_kd or "dkt < 2,0" in noi_dung_kd:
                diem_thuc_the += 0.45
        if any(k in cau_hoi_kd for k in ["quy doi", "diem chu", "thang diem 4"]):
            if "quy doi ra diem chu" in noi_dung_kd or "quy doi ra diem so" in noi_dung_kd:
                diem_thuc_the += 0.45
        if re.search(r"\bhoan\s+thi\b", cau_hoi_kd) or (any(k in cau_hoi_kd for k in ["om ", "bi om", "benh", "tai nan", "ly do chinh dang"]) and re.search(r"\bthi\b", cau_hoi_kd)):
            if "khong toi du thi duoc" in noi_dung_kd or "duoc phep hoan thi" in noi_dung_kd:
                diem_thuc_the += 0.50
        if any(k in cau_hoi_kd for k in ["nhan bang", "cap bang"]) and any(k in cau_hoi_kd for k in ["bao lau", "thoi gian", "thoi han", "khi nao", "may thang", "bao nhieu thang"]):
            if "trong thoi han 03 thang" in noi_dung_kd:
                diem_thuc_the += 0.65
            elif "xet va cong nhan tot nghiep khi co du" in noi_dung_kd and "03 thang" not in noi_dung_kd:
                diem_thuc_the -= 0.20
        if "xet tot nghiep" in cau_hoi_kd and any(k in cau_hoi_kd for k in ["giay to", "ho so", "nop", "don"]):
            if "co don gui phong khao thi" in noi_dung_kd or "tich luy du hoc phan" in noi_dung_kd:
                diem_thuc_the += 0.55
        if any(k in cau_hoi_kd for k in ["no hoc phi", "khong dong hoc phi", "chua dong hoc phi", "chua nop hoc phi", "thang dau tien"]) and "hoc phi" in cau_hoi_kd:
            if "khong dong hoc phi se bi loai khoi danh sach" in noi_dung_kd or "ngay trong thang dau tien cua hoc ky moi" in noi_dung_kd:
                diem_thuc_the += 0.60
        if any(k in cau_hoi_kd for k in ["van bang 2", "van bang hai", "song bang", "hai chuong trinh"]):
            if "chuong trinh thu hai" in noi_dung_kd or "them mot bang tot nghiep" in noi_dung_kd:
                diem_thuc_the += 0.50
        if "diem f" in cau_hoi_kd and "hoc bong" not in cau_hoi_kd:
            if any(k in noi_dung_kd for k in ["hoc lai hoc phan do", "diem f", "f: duoi 4,0", "f 0,0", "diem tbc tich luy"]):
                diem_thuc_the += 0.45
        if any(k in cau_hoi_kd for k in ["buoc thoi hoc", "duoi hoc"]):
            if any(k in noi_dung_kd for k in ["sinh vien bi buoc thoi hoc", "dieu 20. xu ly vi pham", "nho nguoi thi ho", "chung chi gia"]):
                diem_thuc_the += 0.50
            elif "khong thuoc cac truong hop bi xem xet buoc thoi hoc" in noi_dung_kd and not any(k in cau_hoi_kd for k in ["bao luu", "tam thoi"]):
                diem_thuc_the -= 0.45
        if any(k in cau_hoi_kd for k in ["bao luu", "nghi hoc tam thoi"]):
            if "dieu 15. nghi hoc tam thoi" in noi_dung_kd or "truoc ky hoc moi 02 tuan" in noi_dung_kd:
                diem_thuc_the += 0.50
            if any(k in cau_hoi_kd for k in ["bao lau", "toi da", "keo dai", "thoi han", "thoi gian"]) and "thoi gian toi da de sinh vien hoan thanh" in noi_dung_kd:
                diem_thuc_the += 0.50
        if "chuyen nganh" in cau_hoi_kd:
            if "dieu 16. chuyen nganh" in noi_dung_kd or "sinh vien co nguyen vong chuyen nganh" in noi_dung_kd:
                diem_thuc_the += 0.50
        if "hoc luc yeu" in cau_hoi_kd and "tin chi" in cau_hoi_kd:
            if "khoi luong toi thieu" in noi_dung_kd or "tu 1,00 den can 2,00" in noi_dung_kd:
                diem_thuc_the += 0.85
        if (
            any(k in cau_hoi_kd for k in ["di hoc tren lop", "tham gia hoc tap tren lop", "chuyen can", "vang mat", "vang qua", "nghi hoc qua", "so tiet", "thoi luong", "cam thi"])
            and any(k in cau_hoi_kd for k in ["du thi", "cam thi", "thi cuoi ky", "thi ket thuc", "phan tram", "bao nhieu"])
            and "hoc phi" not in cau_hoi_kd
            and "hoan thi" not in cau_hoi_kd
        ):
            if "tham gia hoc tap tren lop tu 60% tro len" in noi_dung_kd or "dieu kien de du thi ket thuc hoc phan" in noi_dung_kd:
                diem_thuc_the += 0.60
            elif "to chuc thi ket thuc" in noi_dung_kd and "60%" not in noi_dung_kd:
                diem_thuc_the -= 0.20

        # Khớp điều khoản (Điều X, Khoản Y) & loại yêu cầu (công thức, số liệu/tỷ lệ, thời hạn, điều kiện)
        from ung_dung.chia_doan.tach_dieu_khoan_bo_nho import tinh_diem_thuong_loai_yeu_cau
        diem_thuc_the += tinh_diem_thuong_loai_yeu_cau(cau_hoi_kd, doan)
        dieu_khoan_hoi = re.findall(r'\b(?:dieu|điều)\s*(\d+)\b', cau_hoi_kd)
        for d in dieu_khoan_hoi:
            if f"điều {d}" in noi_dung_lower or f"dieu {d}" in noi_dung_kd:
                diem_thuc_the += 0.25

        # 4. Phân định miền và khóa tuyển sinh (Domain & Cohort Fit)
        diem_mien = 0.0
        # Tuyển sinh
        la_hoi_ts = any(k in cau_hoi_kd for k in ["xet tuyen", "tuyen sinh", "hoc ba", "diem san", "nguyen vong", "thi thpt", "phuong thuc", "uu tien", "giai nhat", "tuyen thang", "dau vao"])
        la_doan_ts = "01/DA" in so_hieu or "312/TB" in so_hieu or "tuyển sinh" in noi_dung_lower
        if la_hoi_ts and la_doan_ts:
            diem_mien += 0.35
        elif la_hoi_ts and not la_doan_ts and ("1710" in so_hieu or "368" in so_hieu):
            diem_mien -= 0.25

        # Chuẩn đầu ra ngoại ngữ / tin học (QĐ 6500 / 6868 / 1892)
        la_hoi_cdr = any(k in cau_hoi_kd for k in ["chuan dau ra", "ngoai ngu", "tin hoc", "toeic", "ielts", "aptis", "vstep", "mos", "ic3", "tieng anh", "1892", "6868", "6500", "thong tu 03"]) and not la_hoi_ts
        la_doan_cdr = any(s in so_hieu for s in ("1892", "6868", "6500"))
        if la_hoi_cdr and la_doan_cdr:
            diem_mien += 0.60
        elif la_hoi_cdr and not la_doan_cdr and ("1710" in so_hieu or "368" in so_hieu):
            diem_mien -= 0.50

        # Khóa tuyển sinh: TRUOC_K75 (368) vs TU_K75 (1710)
        khoa_nhom = nhan_dien_khoa_tuyen_sinh(cau_hoi)
        if khoa_nhom == "SO_SANH":
            if "1710" in so_hieu or "368" in so_hieu:
                diem_mien += 0.40
        elif khoa_nhom == "TRUOC_K75":
            if "368" in so_hieu:
                diem_mien += 0.50
            elif "1710" in so_hieu:
                diem_mien -= 0.50
        elif khoa_nhom == "TU_K75":
            if "1710" in so_hieu:
                diem_mien += 0.40
            elif "368" in so_hieu:
                diem_mien -= 0.50

        # Học bổng khuyến khích học tập (QĐ 4030) vs Miễn, giảm học phí & HTCPHT (QĐ 2754, NĐ 238/2025) — G11
        la_hoi_cs_mghp = la_cau_hoi_chinh_sach_mien_giam_htcpht(cau_hoi) or any(k in cau_hoi_kd for k in ["2754", "238/2025", "nghi dinh 238"])
        la_hoi_hb = any(k in cau_hoi_kd for k in ["hoc bong", "khuyen khich", "hbkkht", "4030"]) and not (
            la_hoi_cs_mghp and not any(k in cau_hoi_kd for k in ["khuyen khich", "hbkkht", "4030", "loai kha", "loai gioi", "loai xuat sac"])
        )
        la_hb_trong_1710 = "1710" in so_hieu and any(
            k in cau_hoi_kd for k in ["cai thien", "hoc lai", "lan hoc thu nhat", "tin chi toi thieu", "olympic", "nckh"]
        )
        if la_hoi_cs_mghp:
            if "2754" in so_hieu or "238" in so_hieu:
                diem_mien += 0.50
                nam_cs_rr = nhan_dien_nam_hoc_chinh_sach(cau_hoi)
                if nam_cs_rr == "TU_2025_2027" and "238" in so_hieu:
                    diem_mien += 0.15
                elif nam_cs_rr == "NAM_2024_2025" and "2754" in so_hieu:
                    diem_mien += 0.15
                if any(k in cau_hoi_kd for k in ["ho so", "giay to", "thu tuc", "thoi gian nop", "thoi han nop", "45 ngay"]):
                    if "giao duc dai hoc cong lap" in noi_dung_kd or "dieu 8. trinh tu, thu tuc va ho so" in noi_dung_kd:
                        diem_thuc_the += 0.50
            else:
                diem_mien -= 0.30
        elif la_hoi_hb and "4030" in so_hieu:
            diem_mien += 0.50
        elif la_hoi_hb and "4030" not in so_hieu and not la_hb_trong_1710:
            diem_mien -= 0.30

        # Đào tạo từ xa (QĐ 1545)
        la_hoi_tx = any(k in cau_hoi_kd for k in ["tu xa", "e-learning", "1545"])
        if la_hoi_tx and "1545" in so_hieu:
            diem_mien += 0.50
        elif la_hoi_tx and not ("1545" in so_hieu):
            diem_mien -= 0.30

        # Các miền chuyên biệt bổ sung (Hội đồng trường, Cơ sở/Liên hệ, Rèn luyện, Khảo thí, Một cửa, Khoa, CBGV)
        if any(k in cau_hoi_kd for k in ["hoi dong truong", "co cau to chuc", "bo may lanh dao"]):
            diem_mien += 0.50 if "12/QC" in so_hieu else -0.30
        if any(k in cau_hoi_kd for k in ["dia chi", "tru so", "co so dao tao", "doi tac doanh nghiep", "cong tiep nhan"]):
            if "thai nguyen" in cau_hoi_kd and "1439" in so_hieu:
                diem_mien += 0.50
            elif "01/GT" in so_hieu:
                diem_mien += 0.50
            else:
                diem_mien -= 0.25
        if "ren luyen" in cau_hoi_kd and "hoc bong" not in cau_hoi_kd:
            if "921" in so_hieu or "3789" in so_hieu:
                diem_mien += 0.45
            elif any(s in so_hieu for s in ["1710", "4030", "2754", "238"]):
                diem_mien -= 0.30
        if any(k in cau_hoi_kd for k in ["phuc khao", "mang dien thoai", "bang diem", "coi thi", "cham thi"]):
            diem_mien += 0.45 if "1672" in so_hieu else 0.0
        if any(k in cau_hoi_kd for k in ["mot cua", "giay chung nhan sinh vien", "tam hoan nvqs"]):
            diem_mien += 0.45 if "845" in so_hieu else 0.0
        if any(k in cau_hoi_kd for k in ["gio chuan", "dinh muc gio"]):
            diem_mien += 0.45 if "689" in so_hieu else -0.25
        if any(k in cau_hoi_kd for k in ["boi duong", "chuc danh nghe nghiep", "cam ket phuc vu"]):
            diem_mien += 0.45 if "2104" in so_hieu else -0.25
        if la_phan_mo_dau_hanh_chinh(noi_dung_kd):
            diem_mien -= 0.50

        # Tổng hợp điểm Rerank chuẩn hóa trong [0.0, 1.0]
        diem_tong = (0.35 * diem_vector) + (0.25 * ty_le_phu) + (0.15 * min(1.0, diem_thuc_the)) + (0.25 * diem_mien)
        return round(float(max(0.0, min(1.0, diem_tong))), 4)

    def rerank(
        self,
        cau_hoi: str,
        danh_sach_ung_vien: List[Dict[str, Any]],
        top_k: int = 5,
        nguong_tin_cay: float = 0.28,
        doi_tuong: str = "CONG_KHAI"
    ) -> List[Dict[str, Any]]:
        """
        Tái xếp hạng danh sách ứng viên và lọc bỏ các đoạn có điểm dưới ngưỡng tin cậy.
        Chỉ nhận các ứng viên hợp lệ đã qua kiểm tra phân quyền và trạng thái hiệu lực.
        Tuyệt đối loại trừ tài liệu CHUA_XAC_MINH, la_thu_nghiem=True hoặc đang CHO_RA_SOAT.
        """
        if not danh_sach_ung_vien:
            return []

        # Lọc an toàn nguồn dữ liệu & phạm vi khóa trước khi rerank
        khoa_nhom = nhan_dien_khoa_tuyen_sinh(cau_hoi)
        ung_vien_hop_le = []
        for d in danh_sach_ung_vien:
            if d.get("la_thu_nghiem", False):
                continue
            if d.get("trang_thai_xac_minh") in ["CHUA_XAC_MINH", "CHO_XAC_MINH"]:
                continue
            if d.get("trang_thai_hieu_luc") in ["HET_HIEU_LUC", "CHO_RA_SOAT"]:
                continue
            so_hieu = d.get("so_hieu", "")
            if not doan_phu_hop_khoa(so_hieu, khoa_nhom):
                continue
            from ung_dung.tao_cau_tra_loi.ung_vien_rag import SO_HIEU_BI_CHAN_MAC_DINH, MA_DOAN_BI_CHAN_MAC_DINH
            if so_hieu in SO_HIEU_BI_CHAN_MAC_DINH or str(d.get("ma_doan") or "") in MA_DOAN_BI_CHAN_MAC_DINH:
                continue
            if so_hieu == "102/QC-DHCNGTVT-NB" and doi_tuong not in ["CAN_BO", "QUAN_TRI"]:
                continue
            if not kiem_tra_chu_de_va_doi_tuong_hop_le(cau_hoi, d):
                continue
            ung_vien_hop_le.append(d)

        if not ung_vien_hop_le:
            return []

        max_bm25 = max((float(d.get("diem_bm25") or 0.0) for d in ung_vien_hop_le), default=0.0)
        ket_qua_rerank = []
        for d in ung_vien_hop_le:
            diem = self.tinh_diem_rerank(cau_hoi, d, max_bm25=max_bm25)
            muc = dict(d)
            muc["diem_rerank"] = diem
            muc["diem_so"] = diem  # Cập nhật điểm chính thành điểm reranker
            ket_qua_rerank.append(muc)

        # Sắp xếp theo điểm reranker giảm dần
        ket_qua_rerank.sort(key=lambda x: x["diem_rerank"], reverse=True)

        # Lọc theo ngưỡng tin cậy
        ket_qua_loc = [k for k in ket_qua_rerank if k["diem_rerank"] >= nguong_tin_cay]
        return ket_qua_loc[:top_k]
