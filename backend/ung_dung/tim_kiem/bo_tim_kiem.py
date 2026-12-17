"""
Module tìm kiếm truy xuất tài liệu nâng cao (STEP 4.9).
Tối ưu Hybrid Retrieval:
- Tokenization tiếng Việt bảo toàn thực thể số hiệu (1710/QĐ, 01/DA, 1892/QĐ...), điều khoản, khóa tuyển sinh.
- Chuẩn hóa từ viết tắt, từ đồng nghĩa.
- BM25 Okapi có phân định trọng số thực thể và miền tri thức.
- Kết hợp Reciprocal Rank Fusion (RRF).
"""

import re
import unicodedata
from typing import List, Dict, Any
from rank_bm25 import BM25Okapi

TU_DUNG_TIENG_VIET = {
    "la", "là", "và", "va", "của", "cua", "có", "co", "được", "duoc", "trong", "các", "cac",
    "những", "nhung", "cho", "thì", "với", "voi", "ở", "o", "tại", "tai", "về", "ve",
    "không", "khong", "theo", "này", "nay", "đó", "do", "vào", "vao",
    "từ", "tu", "đến", "den", "mỗi", "moi", "hay", "hoặc", "hoac", "khi", "nếu", "neu", "gì", "gi",
    "nào", "nao", "sao", "ai", "đâu", "dau",
    "em", "tôi", "toi", "mình", "minh", "bạn", "ban", "thầy", "thay", "cô", "co",
    "kính", "kinh", "gửi", "gui", "xin", "chào", "chao", "hỏi", "hoi", "muốn", "muon",
    "biết", "biet", "ạ", "a", "nhé", "nhe", "hãy", "hay", "như", "nhu", "thế", "the"
}

# Các từ có dấu khi bỏ dấu sẽ trùng chữ viết với thuật ngữ học vụ trọng tâm ('thì'/'thí' -> 'thi')
_KHONG_SINH_BIEN_THE_KHONG_DAU = {"thì", "thí"}


def bo_dau_tieng_viet(van_ban: str) -> str:
    """Loại bỏ dấu tiếng Việt để đối chiếu từ khóa không dấu."""
    s = unicodedata.normalize('NFD', van_ban)
    s = re.sub(r'[\u0300-\u036f]', '', s)
    s = s.replace('đ', 'd').replace('Đ', 'D')
    return unicodedata.normalize('NFC', s)


def tach_tu_khoa_tieng_viet(van_ban: str) -> List[str]:
    """
    Tách từ chuyên sâu cho tài liệu pháp lý và học vụ UTT:
    - Bảo toàn toàn vẹn số hiệu văn bản (1710/qd-dhcngtvt, 01/da...)
    - Bảo toàn điều khoản (dieu_7, khoan_1...)
    - Bảo toàn thực thể khóa học (k74, k75, khoa_74...)
    - Bảo toàn chuẩn chứng chỉ (toeic_450, mos_700, ic3_gs5...)
    - Sinh phiên bản có dấu và không dấu.
    """
    if not van_ban:
        return []

    vb_lower = van_ban.lower()
    vb_kd = bo_dau_tieng_viet(vb_lower)

    tokens = []

    # 1. Trích xuất số hiệu văn bản nguyên khối
    cac_so_hieu = re.findall(r'\b\d+/[a-zđa-z0-9\-_/]+\b', vb_kd)
    for sh in cac_so_hieu:
        sh_clean = sh.strip('/-')
        tokens.append(sh_clean)
        # Tách số gốc (ví dụ 1710 từ 1710/qd-dhcngtvt)
        so_goc = sh_clean.split('/')[0]
        if so_goc:
            tokens.append(f"so_{so_goc}")
            tokens.append(so_goc)

    # 2. Trích xuất điều khoản (Điều X, Khoản Y)
    cac_dieu = re.findall(r'\b(?:dieu|điều)\s*(\d+)\b', vb_kd)
    for d in cac_dieu:
        tokens.append(f"dieu_{d}")
        tokens.append(f"dieu{d}")

    cac_khoan = re.findall(r'\b(?:khoan|khoản)\s*(\d+)\b', vb_kd)
    for k in cac_khoan:
        tokens.append(f"khoan_{k}")

    # 3. Trích xuất khóa tuyển sinh (K73, K74, K75, Khóa 74, Khóa 75)
    cac_khoa = re.findall(r'\b(?:k|khoa|khóa)\s*(7\d)\b', vb_kd)
    for kh in cac_khoa:
        tokens.append(f"k{kh}")
        tokens.append(f"khoa_{kh}")

    # 4. Trích xuất chuẩn chứng chỉ ngoại ngữ / tin học
    if "toeic" in vb_kd:
        diem_toeic = re.findall(r'toeic\s*(\d{3})', vb_kd)
        for dt in diem_toeic:
            tokens.append(f"toeic_{dt}")
    if "ielts" in vb_kd:
        diem_ielts = re.findall(r'ielts\s*(\d(?:\.\d)?)', vb_kd)
        for di in diem_ielts:
            tokens.append(f"ielts_{di.replace('.', '_')}")
    if "mos" in vb_kd:
        tokens.append("chung_chi_mos")
        if "700" in vb_kd:
            tokens.append("mos_700")
    if "ic3" in vb_kd:
        tokens.append("chung_chi_ic3")
        if "gs4" in vb_kd:
            tokens.append("ic3_gs4")
        if "gs5" in vb_kd:
            tokens.append("ic3_gs5")
    if "vstep" in vb_kd:
        tokens.append("vstep_b1")
        tokens.append("vstep_bac_3")

    # 5. Phân tách từ tố đơn thông thường (chặn sinh đồng tự không dấu làm nhiễu từ khóa 'thi')
    tu_tho = re.findall(r'\w+', vb_lower)
    for t in tu_tho:
        tokens.append(t)
        if t not in _KHONG_SINH_BIEN_THE_KHONG_DAU:
            t_kd = bo_dau_tieng_viet(t)
            if t_kd != t:
                tokens.append(t_kd)

    return tokens


class BoMayTimKiemBM25:
    """Bộ tìm kiếm từ khóa chuẩn BM25 Okapi cho tiếng Việt có nhận biết thực thể UTT."""

    def __init__(self):
        self.danh_sach_doan: List[Dict[str, Any]] = []
        self.bm25: BM25Okapi = None

    def cap_nhat_du_lieu(self, danh_sach_doan: List[Dict[str, Any]]):
        """Nạp tập ngữ liệu các đoạn văn bản vào BM25."""
        self.danh_sach_doan = danh_sach_doan
        if not danh_sach_doan:
            self.bm25 = None
            return

        tap_van_ban = [tach_tu_khoa_tieng_viet(doan["noi_dung"]) for doan in danh_sach_doan]
        self.bm25 = BM25Okapi(tap_van_ban)

        from ung_dung.tao_cau_tra_loi.bo_danh_gia_can_cu import BoDanhGiaCanCu
        BoDanhGiaCanCu.cap_nhat_tri_thuc_kho(danh_sach_doan)

    def tim_kiem(self, cau_hoi: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """Truy xuất top-K đoạn văn bản phù hợp nhất với câu hỏi."""
        if not self.bm25 or not self.danh_sach_doan:
            return []

        from ung_dung.chia_doan.tach_dieu_khoan_bo_nho import (
            tinh_diem_thuong_loai_yeu_cau,
            xoa_so_gan_don_vi_khoi_truy_van_dieu,
        )
        cau_hoi_kd_goc = bo_dau_tieng_viet(cau_hoi.lower())
        cau_hoi_sach_dieu = xoa_so_gan_don_vi_khoi_truy_van_dieu(cau_hoi_kd_goc)
        tu_khoa = tach_tu_khoa_tieng_viet(cau_hoi)
        # Loại bỏ token số nguyên gắn đơn vị ('14' trong '14 tín chỉ') khỏi BM25 query để không khớp nhầm 'Điều 14'
        so_don_vi_loai = set(re.findall(r"\b\d{1,2}\b", cau_hoi_kd_goc)) - set(re.findall(r"\b\d{1,2}\b", cau_hoi_sach_dieu))
        if so_don_vi_loai:
            tu_khoa = [t for t in tu_khoa if t not in so_don_vi_loai]
        # Mở rộng từ đồng nghĩa học vụ chuẩn (không dấu + có dấu) để truy xuất đúng điều khoản quy chế 1710
        if any(k in cau_hoi_kd_goc for k in ["chua dong hoc phi", "chua nop hoc phi", "cham dong hoc phi", "tre han hoc phi"]):
            tu_khoa.extend(["khong", "không", "dong", "đóng", "loai", "loại", "danh", "sach", "sách"])
        if "thi cuoi ky" in cau_hoi_kd_goc:
            tu_khoa.extend(["ket", "kết", "thuc", "thúc", "hoc", "học", "phan", "phần"])
        if any(k in cau_hoi_kd_goc for k in ["ha mot bac", "ha bac", "ha hang", "ha muc", "giam hang"]) and "tot nghiep" in cau_hoi_kd_goc:
            tu_khoa.extend(["giam", "giảm", "muc", "mức", "hang", "hạng"])
        if "cong thuc" in cau_hoi_kd_goc and "diem" in cau_hoi_kd_goc:
            tu_khoa.extend(["trong", "trọng", "so", "số", "dqt", "đqt", "dkt", "đkt"])
        if any(k in cau_hoi_kd_goc for k in ["khong che", "tran "]) and "tin chi" in cau_hoi_kd_goc:
            tu_khoa.extend(["khoi", "khối", "luong", "lượng", "toi", "tối", "da", "đa"])
        if not tu_khoa:
            return []

        # Lọc từ dừng để đối chiếu nghĩa thực chất
        tu_khoa_y_nghia = [t for t in tu_khoa if t not in TU_DUNG_TIENG_VIET]
        if not tu_khoa_y_nghia:
            tu_khoa_y_nghia = tu_khoa

        diem_bm25_raw = self.bm25.get_scores(tu_khoa_y_nghia)
        tap_tu_y_nghia = set(tu_khoa_y_nghia)

        from ung_dung.tien_ich.phan_dinh_khoa import (
            la_cau_hoi_chinh_sach_mien_giam_htcpht,
            nhan_dien_nam_hoc_chinh_sach,
        )

        # Phát hiện thực thể đặc biệt trong câu hỏi để boost chính xác (G11: tách rõ miền 4030 vs 2754/238, dọn sạch hardcode cũ)
        cau_hoi_kd = bo_dau_tieng_viet(cau_hoi.lower())
        cac_so_hieu_hoi = re.findall(r'\b\d{3,4}\b', cau_hoi_kd)
        la_hoi_k74 = any(k in cau_hoi_kd for k in ["74", "73", "72", "2023", "2022", "2021", "368"])
        la_hoi_k75 = any(k in cau_hoi_kd for k in ["75", "76", "2024", "1710"]) or ("2025" in cau_hoi_kd and not any(k in cau_hoi_kd for k in ["72", "73", "74", "2021", "2022", "2023"]))
        la_hoi_so_sanh_368_1710 = "368" in cau_hoi_kd and "1710" in cau_hoi_kd
        la_hoi_tuyen_sinh = any(k in cau_hoi_kd for k in ["xet tuyen", "tuyen sinh", "hoc ba", "diem san", "nguyen vong", "01/da", "312", "uu tien", "giai nhat", "tuyen thang", "dau vao"])
        la_hoi_chuan_dau_ra = any(k in cau_hoi_kd for k in [
            "chuan dau ra", "ngoai ngu", "tin hoc", "toeic", "ielts", "aptis", "vstep", "mos", "ic3", "tieng anh", "1892", "6868", "6500", "thong tu 03"
        ]) and not la_hoi_tuyen_sinh
        la_hoi_chinh_sach_mghp = la_cau_hoi_chinh_sach_mien_giam_htcpht(cau_hoi) or any(k in cau_hoi_kd for k in ["2754", "238/2025", "nghi dinh 238"])
        nam_chinh_sach = nhan_dien_nam_hoc_chinh_sach(cau_hoi) if la_hoi_chinh_sach_mghp else "KHONG_RO"
        la_hoi_hoc_bong_kkht = any(k in cau_hoi_kd for k in ["hoc bong", "khuyen khich", "hbkkht", "4030"]) and not (
            la_hoi_chinh_sach_mghp and not any(k in cau_hoi_kd for k in ["khuyen khich", "hbkkht", "4030", "loai kha", "loai gioi", "loai xuat sac"])
        )
        la_hoi_tu_xa = any(k in cau_hoi_kd for k in ["tu xa", "e-learning", "1545"])
        la_hoi_dao_tao = any(k in cau_hoi_kd for k in ["quy che dao tao", "rut hoc phan", "canh bao", "thoi hoc", "tin chi", "1710", "368", "tot nghiep", "song bang"])

        cac_ung_vien = []
        for chi_so, doan in enumerate(self.danh_sach_doan):
            noi_dung_kd = bo_dau_tieng_viet(doan["noi_dung"].lower())
            so_hieu_doan = doan.get("so_hieu", "")
            tu_trong_doan = set(tach_tu_khoa_tieng_viet(doan["noi_dung"]))
            so_tu_khop = len(tap_tu_y_nghia.intersection(tu_trong_doan))

            if so_tu_khop > 0:
                diem_co_ban = (so_tu_khop * 8.0) + max(0.0, float(diem_bm25_raw[chi_so]))

                # 1. Thưởng khớp số hiệu văn bản (Entity Boost)
                for sh in cac_so_hieu_hoi:
                    if sh in so_hieu_doan:
                        diem_co_ban += 60.0

                # 2. Phân định miền Tuyển sinh vs Đào tạo vs Chuẩn đầu ra vs HBKKHT (4030) vs MGHP/HTCPHT (2754/238) vs Từ xa
                if la_hoi_so_sanh_368_1710:
                    if "1710" in so_hieu_doan or "368" in so_hieu_doan:
                        diem_co_ban += 50.0
                elif la_hoi_chuan_dau_ra and any(s in so_hieu_doan for s in ("1892", "6868", "6500")):
                    diem_co_ban += 80.0
                elif la_hoi_tuyen_sinh and ("01/DA" in so_hieu_doan or "312/TB" in so_hieu_doan):
                    diem_co_ban += 60.0
                elif la_hoi_chinh_sach_mghp and ("2754" in so_hieu_doan or "238" in so_hieu_doan):
                    diem_co_ban += 75.0
                    if nam_chinh_sach == "TU_2025_2027" and "238" in so_hieu_doan:
                        diem_co_ban += 25.0
                    elif nam_chinh_sach == "NAM_2024_2025" and "2754" in so_hieu_doan:
                        diem_co_ban += 20.0
                    if any(k in cau_hoi_kd for k in ["ho so", "giay to", "thu tuc", "thoi gian nop", "thoi han nop", "45 ngay"]):
                        if "giao duc dai hoc cong lap" in noi_dung_kd or "dieu 8. trinh tu, thu tuc va ho so" in noi_dung_kd:
                            diem_co_ban += 45.0
                elif la_hoi_hoc_bong_kkht and "4030" in so_hieu_doan:
                    diem_co_ban += 80.0
                elif la_hoi_tu_xa and "1545" in so_hieu_doan:
                    diem_co_ban += 80.0
                elif la_hoi_k74 and "368" in so_hieu_doan:
                    diem_co_ban += 80.0
                elif la_hoi_k75 and "1710" in so_hieu_doan:
                    diem_co_ban += 40.0
                elif la_hoi_dao_tao and ("1710" in so_hieu_doan or "368" in so_hieu_doan):
                    diem_co_ban += 15.0

                # Giảm nhiễu khi hỏi chuẩn đầu ra hoặc khóa 74 mà tài liệu là 1710 (trừ câu hỏi so sánh)
                if not la_hoi_so_sanh_368_1710:
                    if la_hoi_chuan_dau_ra and "1710" in so_hieu_doan:
                        diem_co_ban -= 40.0
                    if la_hoi_k74 and "1710" in so_hieu_doan and not la_hoi_k75:
                        diem_co_ban -= 50.0

                # 3. Khớp cụm khái niệm quy chế đào tạo trên nội dung đoạn (giúp truy xuất đủ các trang chứa bảng quy đổi, trọng số, hoãn thi, đợt xét TN, học phí quá hạn)
                if any(k in cau_hoi_kd for k in ["quy doi", "diem chu", "thang diem 4"]):
                    if "quy doi ra diem chu" in noi_dung_kd or "quy doi ra diem so" in noi_dung_kd:
                        diem_co_ban += 45.0
                if any(k in cau_hoi_kd for k in ["trong so", "diem thanh phan", "tong hop hoc phan", "cong thuc"]):
                    if "0,2*" in noi_dung_kd or "0,2 *" in noi_dung_kd or "0,5 * dqt" in noi_dung_kd or "diem chuyen can" in noi_dung_kd or "dkt < 2,0" in noi_dung_kd:
                        diem_co_ban += 45.0
                if "dot" in cau_hoi_kd and "tot nghiep" in cau_hoi_kd:
                    if "xet tot nghiep toi thieu 4 dot" in noi_dung_kd:
                        diem_co_ban += 50.0
                if any(k in cau_hoi_kd for k in ["nhan bang", "cap bang"]) and ("tot nghiep" in cau_hoi_kd or any(k in cau_hoi_kd for k in ["bao lau", "may thang", "bao nhieu thang", "thoi han"])):
                    if "cap bang tot nghiep trong thoi han 03 thang" in noi_dung_kd:
                        diem_co_ban += 65.0
                if "xet tot nghiep" in cau_hoi_kd and any(k in cau_hoi_kd for k in ["giay to", "ho so", "nop", "don"]):
                    if "co don gui phong khao thi" in noi_dung_kd or "tich luy du hoc phan" in noi_dung_kd:
                        diem_co_ban += 55.0
                if re.search(r"\bhoan\s+thi\b", cau_hoi_kd) or (any(k in cau_hoi_kd for k in ["om ", "bi om", "benh", "tai nan", "ly do chinh dang"]) and re.search(r"\bthi\b", cau_hoi_kd)):
                    if "khong toi du thi duoc" in noi_dung_kd or "duoc phep hoan thi" in noi_dung_kd:
                        diem_co_ban += 55.0
                if any(k in cau_hoi_kd for k in ["no hoc phi", "khong dong hoc phi", "chua dong hoc phi", "chua nop hoc phi", "thang dau tien"]) and "hoc phi" in cau_hoi_kd:
                    if "khong dong hoc phi se bi loai khoi danh sach" in noi_dung_kd or "ngay trong thang dau tien cua hoc ky moi" in noi_dung_kd:
                        diem_co_ban += 55.0
                if any(k in cau_hoi_kd for k in ["thi ho", "nho nguoi khac vao phong thi", "di thi ho"]):
                    if "sinh vien thi ho hoac nho nguoi thi ho" in noi_dung_kd:
                        diem_co_ban += 60.0
                if ("cong nhan" in cau_hoi_kd and "chuyen doi" in cau_hoi_kd) and any(k in cau_hoi_kd for k in ["tin chi", "phan tram", "toi da"]):
                    if "khong vuot qua 50% khoi luong hoc tap toi thieu" in noi_dung_kd:
                        diem_co_ban += 55.0
                if (
                    any(k in cau_hoi_kd for k in ["di hoc tren lop", "tham gia hoc tap tren lop", "chuyen can", "vang mat", "vang qua", "nghi hoc qua", "so tiet", "thoi luong", "cam thi"])
                    and any(k in cau_hoi_kd for k in ["du thi", "cam thi", "thi cuoi ky", "thi ket thuc", "phan tram", "bao nhieu"])
                    and "hoc phi" not in cau_hoi_kd
                    and "hoan thi" not in cau_hoi_kd
                ):
                    if "tham gia hoc tap tren lop tu 60% tro len" in noi_dung_kd or "dieu kien de du thi ket thuc hoc phan" in noi_dung_kd:
                        diem_co_ban += 60.0
                if "diem f" in cau_hoi_kd and "hoc bong" not in cau_hoi_kd:
                    if any(k in noi_dung_kd for k in ["nhan diem f", "f: duoi 4,0", "hoc lai hoc phan do", "diem tbc tich luy", "f 0,0"]):
                        diem_co_ban += 45.0
                if any(k in cau_hoi_kd for k in ["buoc thoi hoc", "duoi hoc"]):
                    if any(k in noi_dung_kd for k in ["sinh vien bi buoc thoi hoc", "dieu 20. xu ly vi pham", "nho nguoi thi ho", "chung chi gia"]):
                        diem_co_ban += 50.0
                    elif "khong thuoc cac truong hop bi xem xet buoc thoi hoc" in noi_dung_kd and not any(k in cau_hoi_kd for k in ["bao luu", "tam thoi"]):
                        diem_co_ban -= 30.0
                if any(k in cau_hoi_kd for k in ["bao luu", "nghi hoc tam thoi"]):
                    if "dieu 15" in noi_dung_kd or "truoc ky hoc moi 02 tuan" in noi_dung_kd or "nghi hoc tam thoi" in noi_dung_kd:
                        diem_co_ban += 45.0
                    if any(k in cau_hoi_kd for k in ["bao lau", "toi da", "keo dai", "thoi han", "thoi gian"]) and "thoi gian toi da de sinh vien hoan thanh" in noi_dung_kd:
                        diem_co_ban += 50.0
                if "chuyen nganh" in cau_hoi_kd:
                    if "dieu 16" in noi_dung_kd or "sinh vien co nguyen vong chuyen nganh" in noi_dung_kd:
                        diem_co_ban += 45.0
                if "hoc luc yeu" in cau_hoi_kd and "tin chi" in cau_hoi_kd:
                    if "khoi luong toi thieu" in noi_dung_kd or "tu 1,00 den can 2,00" in noi_dung_kd:
                        diem_co_ban += 55.0
                if any(k in cau_hoi_kd for k in ["van bang 2", "van bang hai", "song bang", "hai chuong trinh"]):
                    if "dieu 18" in noi_dung_kd or "chuong trinh thu hai" in noi_dung_kd:
                        diem_co_ban += 50.0

                # 4. Xếp hạng theo loại yêu cầu (công thức, số liệu/tỷ lệ, thời hạn, điều kiện & giảm hạng pointer clause)
                diem_co_ban += tinh_diem_thuong_loai_yeu_cau(cau_hoi_kd, doan) * 60.0

                cac_ung_vien.append({
                    "chi_so": chi_so,
                    "so_tu_khop": so_tu_khop,
                    "diem_bm25": float(diem_bm25_raw[chi_so]),
                    "diem_tong_hop": diem_co_ban,
                    "doan": doan
                })

        cac_ung_vien.sort(key=lambda x: x["diem_tong_hop"], reverse=True)

        ket_qua = []
        for item in cac_ung_vien[:top_k]:
            muc = dict(item["doan"])
            muc["diem_bm25"] = item["diem_bm25"]
            muc["so_tu_khop"] = item["so_tu_khop"]
            muc["diem_tong_hop_bm25"] = item["diem_tong_hop"]
            ket_qua.append(muc)

        return ket_qua


def hop_nhat_xep_hang_rrf(
    danh_sach_bm25: List[Dict[str, Any]],
    danh_sach_vector: List[Dict[str, Any]],
    k_hang_so: int = 60,
    top_k: int = 5
) -> List[Dict[str, Any]]:
    """
    Thuật toán Reciprocal Rank Fusion (RRF) kết hợp kết quả từ BM25 và Vector Search.
    Có gia quyền theo độ tin cậy từ khóa BM25 để tránh đoạn vector nhiễu lấn át.
    """
    diem_rrf = {}
    du_lieu_doan = {}

    for thu_hang, doan in enumerate(danh_sach_bm25):
        ma_doan = str(doan.get("sub_chunk_id") or doan.get("ma_doan", f"bm25_{thu_hang}"))
        du_lieu_doan[ma_doan] = dict(doan)
        diem_bm = float(doan.get("diem_bm25", 0.0) or 0.0)
        he_so_bm25 = 1.0 + min(4.0, diem_bm * 0.5)
        diem_rrf[ma_doan] = diem_rrf.get(ma_doan, 0.0) + (1.0 / (k_hang_so + thu_hang + 1)) * he_so_bm25

    for thu_hang, doan in enumerate(danh_sach_vector):
        ma_doan = str(doan.get("sub_chunk_id") or doan.get("ma_doan", f"vec_{thu_hang}"))
        if ma_doan in du_lieu_doan:
            du_lieu_doan[ma_doan]["diem_vector"] = doan.get("diem_vector")
        else:
            du_lieu_doan[ma_doan] = dict(doan)
        diem_rrf[ma_doan] = diem_rrf.get(ma_doan, 0.0) + (1.0 / (k_hang_so + thu_hang + 1))

    cac_ma_sap_xep = sorted(diem_rrf.keys(), key=lambda x: diem_rrf[x], reverse=True)[:top_k]

    ket_qua_cuoi = []
    for ma in cac_ma_sap_xep:
        muc = dict(du_lieu_doan[ma])
        muc["diem_rrf"] = diem_rrf[ma]
        ket_qua_cuoi.append(muc)

    return ket_qua_cuoi
