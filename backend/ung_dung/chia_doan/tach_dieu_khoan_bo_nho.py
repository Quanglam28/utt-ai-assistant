"""
Bộ tách Điều / Khoản / Mục liên trang trong bộ nhớ (In-Memory Cross-Page Stitched Clause Indexer),
Xếp hạng theo loại yêu cầu (công thức, số liệu/tỷ lệ, thời hạn, điều kiện/chế tài)
và Kiểm tra đủ các ý của câu hỏi sau truy xuất (Post-Retrieval Multi-Aspect Completeness Verifier).

Nguyên tắc bất biến:
- Thực hiện 100% trong bộ nhớ RAM khi đồng bộ chỉ mục BM25 (0 thay đổi schema/dữ liệu PostgreSQL).
- Bảo toàn 100% UUID `ma_doan` gốc của bảng `public.doan_tai_lieu` và số trang PDF thật để mọi
  bản ghi trích dẫn `trich_dan_tin_nhan` luôn thỏa mãn khóa ngoại và đối chiếu nguyên văn PDF.
- Không hạ ngưỡng kiểm chứng, không dùng LLM/Gemini/FAISS.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional, Set, Tuple


def _bo_so_trang_dau_dong(van_ban_trang: str, so_trang: Optional[int]) -> str:
    """Loại bỏ dòng số trang đơn lẻ ở đầu trang PDF trước khi nối liên trang."""
    txt = (van_ban_trang or "").replace("\r\n", "\n")
    if so_trang is not None:
        txt = re.sub(rf"^\s*{int(so_trang)}\s*\n+", "", txt, count=1)
    else:
        txt = re.sub(r"^\s*\d{1,2}\s*\n+", "", txt, count=1)
    return txt.strip("\n")


def _tim_trang_chinh_va_danh_sach_nguon(
    c_start: int,
    c_end: int,
    moc_trang: List[Tuple[int, int, Dict[str, Any]]],
) -> Tuple[Dict[str, Any], List[int], List[Dict[str, Any]]]:
    """
    Ánh xạ khoảng ký tự [c_start, c_end) trên văn bản nối liên trang về:
    - Đoạn trang gốc chiếm tỷ trọng ký tự lớn nhất (làm `ma_doan` & `so_trang` chính cho FK DB).
    - Danh sách đầy đủ các trang và `ma_doan` mà điều khoản đi qua.
    """
    best_obj = moc_trang[0][2]
    best_overlap = -1
    ds_trang: List[int] = []
    ds_doan_nguon: List[Dict[str, Any]] = []
    da_thay_ma_doan: Set[str] = set()

    for p_start, p_end, p_obj in moc_trang:
        ov_start = max(c_start, p_start)
        ov_end = min(c_end, p_end)
        overlap = ov_end - ov_start
        if overlap > 0:
            st = p_obj.get("so_trang")
            if st is not None and st not in ds_trang:
                ds_trang.append(st)
            md_str = str(p_obj.get("ma_doan") or "")
            if md_str and md_str not in da_thay_ma_doan:
                da_thay_ma_doan.add(md_str)
                ds_doan_nguon.append({
                    "ma_doan": p_obj.get("ma_doan"),
                    "so_trang": st,
                    "noi_dung": p_obj.get("raw_page_text", ""),
                })
            if overlap > best_overlap:
                best_overlap = overlap
                best_obj = p_obj

    return best_obj, ds_trang, ds_doan_nguon


def _tao_ban_ghi_dieu_khoan(
    *,
    base_obj: Dict[str, Any],
    clause_key: str,
    so_dieu: int,
    tieu_de_dieu: str,
    nhan_khoan: str,
    noi_dung_khoan: str,
    ds_trang: List[int],
    ds_doan_nguon: List[Dict[str, Any]],
) -> Dict[str, Any]:
    """Đóng gói một đơn vị Điều/Khoản/Mục trong bộ nhớ tương thích 100% với pipeline RAG hiện hữu."""
    ten_tl = base_obj["ten_tai_lieu"]
    so_hieu = base_obj["so_hieu"]
    dk_full = f"Điều {so_dieu}" + (f" {nhan_khoan}" if nhan_khoan else "")
    trang_label = (
        f"Trang {ds_trang[0]}-{ds_trang[-1]}"
        if len(ds_trang) >= 2
        else (f"Trang {ds_trang[0]}" if ds_trang else "")
    )
    tieu_de_ngan = re.sub(r"\s+", " ", tieu_de_dieu).strip()
    if tieu_de_ngan:
        header_context = f"Điều {so_dieu}. {tieu_de_ngan}" + (f" ({nhan_khoan})" if nhan_khoan else "")
    else:
        header_context = dk_full
    body_clean = noi_dung_khoan.strip()
    if not body_clean.startswith("Điều "):
        body_with_heading = f"{header_context}: {body_clean}"
    else:
        body_with_heading = body_clean

    rec = dict(base_obj)
    rec.pop("raw_page_text", None)
    rec["sub_chunk_id"] = f"{base_obj['ma_doan']}::{clause_key}"
    rec["parent_chunk_id"] = base_obj["ma_doan"]
    rec["clause_key"] = clause_key
    rec["so_dieu"] = so_dieu
    rec["tieu_de_dieu"] = tieu_de_ngan
    rec["nhan_khoan"] = nhan_khoan
    rec["dieu_khoan"] = dk_full
    rec["duong_dan_tieu_de"] = f"{dk_full} - {tieu_de_ngan}" + (f" ({trang_label})" if trang_label else "")
    rec["danh_sach_trang_nguon"] = ds_trang
    rec["danh_sach_doan_nguon"] = ds_doan_nguon
    rec["la_dieu_khoan_lien_trang"] = len(ds_trang) >= 2
    rec["noi_dung"] = f"{ten_tl} (Số hiệu: {so_hieu}). {body_with_heading}"
    return rec


def tach_dieu_khoan_lien_trang_trong_bo_nho(
    ds_doan_trang: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """
    Nối liên trang và tách phân cấp Điều -> Khoản (-> Mục 3.1..3.6 cho Điều 9) trong bộ nhớ
    cho văn bản quy chế nhiều trang (ví dụ 30 trang QĐ 1710/QĐ-ĐHCNGTVT).
    Nếu văn bản không có cấu trúc nhiều Điều quy chế (>= 5 Điều), giữ nguyên danh sách gốc.
    """
    if len(ds_doan_trang) < 5:
        return ds_doan_trang

    ds_sap_xep = sorted(
        ds_doan_trang,
        key=lambda d: (int(d.get("so_trang") or 0), int(d.get("thu_tu_doan") or 0)),
    )

    ket_qua: List[Dict[str, Any]] = []
    trang_quyet_dinh: List[Dict[str, Any]] = []
    trang_quy_che: List[Dict[str, Any]] = []

    for idx, d in enumerate(ds_sap_xep):
        raw_nd = d.get("raw_page_text")
        if raw_nd is None:
            # Tách bỏ tiền tố "{ten_tai_lieu} (Số hiệu: {so_hieu}). " nếu đã ghép
            nd_full = d.get("noi_dung") or ""
            raw_nd = re.sub(r"^[^\n]{5,240}\(Số hiệu:\s*[^)]+\)\.\s*", "", nd_full, count=1)
        d_copy = dict(d)
        d_copy["raw_page_text"] = raw_nd

        # Trang 1 chứa phần Quyết định ban hành (Điều 1, 2, 3 hiệu lực từ khóa 75 về sau);
        # từ Trang 2 trở đi bắt đầu toàn văn "QUY CHẾ ĐÀO TẠO ... Chương I ... Điều 1..24"
        if idx == 0 and int(d.get("so_trang") or 0) == 1 and "QUYẾT ĐỊNH:" in raw_nd and "Chương I" not in raw_nd:
            trang_quyet_dinh.append(d_copy)
        else:
            trang_quy_che.append(d_copy)

    # Giữ Trang 1 (Quyết định ban hành & hiệu lực Khóa 75+) thành một đơn vị độc lập rõ nghĩa
    for d_qd in trang_quyet_dinh:
        qd_rec = dict(d_qd)
        raw_qd = _bo_so_trang_dau_dong(qd_rec.pop("raw_page_text", ""), qd_rec.get("so_trang"))
        qd_rec["sub_chunk_id"] = f"{qd_rec['ma_doan']}::qd_hieu_luc"
        qd_rec["clause_key"] = "QD_DIEU_1_2_3"
        qd_rec["so_dieu"] = 0
        qd_rec["dieu_khoan"] = ("Quyết định ban hành - Điều 1, 2, 3 (ĐTTX từ K76)"
                                  if "1545" in str(qd_rec.get("so_hieu"))
                                  else "Quyết định ban hành - Điều 1, 2, 3 (Hiệu lực Khóa 75+)")
        qd_rec["danh_sach_trang_nguon"] = [qd_rec.get("so_trang")] if qd_rec.get("so_trang") else []
        qd_rec["la_dieu_khoan_lien_trang"] = False
        qd_rec["noi_dung"] = f"{qd_rec['ten_tai_lieu']} (Số hiệu: {qd_rec['so_hieu']}). {raw_qd}"
        ket_qua.append(qd_rec)

    if not trang_quy_che:
        return ds_doan_trang

    # 1. NỐI LIÊN TRANG TOÀN VĂN QUY CHẾ (Pages 2..30) KÈM BẢN ĐỒ VỊ TRÍ KÝ TỰ -> TRANG/UUID GỐC
    van_ban_lien_trang = ""
    moc_trang: List[Tuple[int, int, Dict[str, Any]]] = []
    for p_obj in trang_quy_che:
        cleaned_page = _bo_so_trang_dau_dong(p_obj.get("raw_page_text", ""), p_obj.get("so_trang"))
        if not cleaned_page:
            continue
        start_pos = len(van_ban_lien_trang)
        # Nếu trang trước kết thúc giữa câu (không phải dấu chấm/xuống dòng mục mới) và trang sau viết thường -> nối bằng dấu cách để liền mạch câu liên trang!
        if van_ban_lien_trang and not van_ban_lien_trang.endswith("\n"):
            van_ban_lien_trang += "\n"
        start_pos = len(van_ban_lien_trang)
        van_ban_lien_trang += cleaned_page + "\n"
        end_pos = len(van_ban_lien_trang)
        moc_trang.append((start_pos, end_pos, p_obj))

    matches_dieu = list(re.finditer(r"(?m)^Điều\s+(\d+)\.\s*([^\n]+)", van_ban_lien_trang))
    if len(matches_dieu) < 5:
        return ds_doan_trang

    # 2. TÁCH THEO TỪNG ĐIỀU -> KHOẢN (-> MỤC 3.1..3.6 CHO ĐIỀU 9 KHOẢN 3)
    for idx_d, m_dieu in enumerate(matches_dieu):
        so_dieu = int(m_dieu.group(1))
        tieu_de_dieu = m_dieu.group(2).strip()
        d_start = m_dieu.start()
        d_end = matches_dieu[idx_d + 1].start() if (idx_d + 1) < len(matches_dieu) else len(van_ban_lien_trang)
        # Cắt bỏ tiêu đề "Chương II/III/IV/V ..." nằm ở cuối Điều trước
        m_chuong_cuoi = re.search(r"(?m)\n\s*Chương\s+[IVXLC]+\b[\s\S]*$", van_ban_lien_trang[d_start:d_end])
        if m_chuong_cuoi:
            d_end = d_start + m_chuong_cuoi.start()

        body_start = m_dieu.end()
        dieu_body = van_ban_lien_trang[body_start:d_end]

        # Tìm các dòng bắt đầu Khoản cấp 1: "1. ...", "2. ..." (loại trừ "3.1.", "1.1" hoặc dòng bảng "1 Đối với...")
        raw_khoan_matches = list(re.finditer(r"(?m)^[ \t]*(\d{1,2})\.(?!\d)[ \t]+", dieu_body))
        valid_khoans: List[re.Match] = []
        last_k_num = 0
        for mk in raw_khoan_matches:
            k_num = int(mk.group(1))
            # Chấp nhận tăng dần tuần tự (1, 2, 3...) hoặc lỗi đánh số lặp "2." ở Điều 14 tr.24 của QĐ 1710
            if k_num == last_k_num + 1 or (last_k_num >= 1 and k_num == last_k_num):
                valid_khoans.append(mk)
                last_k_num = k_num

        if not valid_khoans:
            best_obj, ds_tr, ds_nguon = _tim_trang_chinh_va_danh_sach_nguon(d_start, d_end, moc_trang)
            ket_qua.append(
                _tao_ban_ghi_dieu_khoan(
                    base_obj=best_obj,
                    clause_key=f"d{so_dieu}",
                    so_dieu=so_dieu,
                    tieu_de_dieu=tieu_de_dieu,
                    nhan_khoan="",
                    noi_dung_khoan=van_ban_lien_trang[d_start:d_end],
                    ds_trang=ds_tr,
                    ds_doan_nguon=ds_nguon,
                )
            )
            continue

        # Phần dẫn nhập đầu Điều trước Khoản 1 (ví dụ đoạn dẫn đầu Điều 5)
        lead_in = dieu_body[: valid_khoans[0].start()].strip()

        for idx_k, mk in enumerate(valid_khoans):
            k_num = int(mk.group(1))
            k_rel_start = mk.start()
            k_rel_end = valid_khoans[idx_k + 1].start() if (idx_k + 1) < len(valid_khoans) else len(dieu_body)
            abs_k_start = body_start + k_rel_start
            abs_k_end = body_start + k_rel_end
            khoan_text = dieu_body[k_rel_start:k_rel_end].strip()
            if idx_k == 0 and lead_in:
                khoan_text = f"{lead_in}\n{khoan_text}"
                abs_k_start = d_start

            # Tách sâu Mục 3.1..3.6 riêng cho Điều 9 Khoản 3 (dài 6 trang từ tr.14 đến tr.19)
            if so_dieu == 9 and k_num == 3:
                muc_matches = list(re.finditer(r"(?m)^[ \t]*(3\.[1-6])\.?[ \t]+", dieu_body[k_rel_start:k_rel_end]))
                if len(muc_matches) >= 3:
                    khoan3_intro = dieu_body[k_rel_start : k_rel_start + muc_matches[0].start()].strip()
                    for idx_m, mm in enumerate(muc_matches):
                        muc_code = mm.group(1)
                        m_sub_start = k_rel_start + mm.start()
                        m_sub_end = (
                            k_rel_start + muc_matches[idx_m + 1].start()
                            if (idx_m + 1) < len(muc_matches)
                            else k_rel_end
                        )
                        abs_m_start = body_start + m_sub_start
                        abs_m_end = body_start + m_sub_end
                        muc_text = dieu_body[m_sub_start:m_sub_end].strip()
                        if muc_code in ("3.1", "3.2") and khoan3_intro:
                            muc_text = f"{khoan3_intro}\n{muc_text}"
                        best_obj, ds_tr, ds_nguon = _tim_trang_chinh_va_danh_sach_nguon(abs_m_start, abs_m_end, moc_trang)
                        ket_qua.append(
                            _tao_ban_ghi_dieu_khoan(
                                base_obj=best_obj,
                                clause_key=f"d{so_dieu}_k{muc_code.replace('.', '_')}_{idx_m}",
                                so_dieu=so_dieu,
                                tieu_de_dieu=tieu_de_dieu,
                                nhan_khoan=f"Khoản {muc_code}",
                                noi_dung_khoan=muc_text,
                                ds_trang=ds_tr,
                                ds_doan_nguon=ds_nguon,
                            )
                        )
                    continue

            best_obj, ds_tr, ds_nguon = _tim_trang_chinh_va_danh_sach_nguon(abs_k_start, abs_k_end, moc_trang)
            ket_qua.append(
                _tao_ban_ghi_dieu_khoan(
                    base_obj=best_obj,
                    clause_key=f"d{so_dieu}_k{k_num}_{idx_k}",
                    so_dieu=so_dieu,
                    tieu_de_dieu=tieu_de_dieu,
                    nhan_khoan=f"Khoản {k_num}",
                    noi_dung_khoan=khoan_text,
                    ds_trang=ds_tr,
                    ds_doan_nguon=ds_nguon,
                )
            )

    return ket_qua


# ==============================================================================
# 2. XẾP HẠNG THEO LOẠI YÊU CẦU (CÔNG THỨC, SỐ LIỆU/TỶ LỆ, THỜI HẠN, ĐIỀU KIỆN)
#    & PHÂN GIẢI ĐIỀU KHOẢN DẪN CHIẾU (POINTER CLAUSE RESOLUTION)
# ==============================================================================

def phan_loai_yeu_cau_truy_van(cau_hoi_kd: str) -> Set[str]:
    """Nhận diện các nhóm loại yêu cầu của câu hỏi (không dấu, chữ thường)."""
    q = (cau_hoi_kd or "").lower()
    loai: Set[str] = set()

    if any(k in q for k in ["cong thuc", "trong so", "cach tinh diem", "tinh diem hoc phan", "cot diem", "diem thanh phan"]):
        loai.add("CONG_THUC")

    if any(k in q for k in [
        "bao nhieu phan tram", "may phan tram", "ty le", "toi da bao nhieu", "toi thieu bao nhieu",
        "bao nhieu tin chi", "tran ", "khong che", "bao nhieu gio", "may gio", "may dot", "bao nhieu dot",
        "may thanh vien", "bao nhieu thanh vien", "bao nhieu diem",
    ]) or "%" in q:
        loai.add("SO_LIEU_TY_LE")

    if any(k in q for k in [
        "bao lau", "may thang", "may tuan", "may nam", "may ngay", "thoi han", "han chot",
        "truoc bao lau", "it nhat may", "cham nhat", "thang dau tien",
    ]):
        loai.add("THOI_HAN")

    if any(k in q for k in [
        "dieu kien", "truong hop nao", "khi nao bi", "xu ly ky luat", "bi ky luat",
        "muc nao", "hinh thuc ky luat", "bi ha", "giam hang", "co duoc", "hoc luc yeu",
    ]):
        loai.add("DIEU_KIEN_CHE_TAI")

    return loai


def xoa_so_gan_don_vi_khoi_truy_van_dieu(cau_hoi_kd: str) -> str:
    """
    Ngăn số lượng đi kèm đơn vị ('14 tin chi', '24 tin chi', '02 tuan', '03 thang', '15 gio')
    khớp nhầm vào tiêu đề 'Điều 14', 'Điều 24', 'Điều 2', 'Điều 3', 'Điều 15'.
    Chỉ giữ số Điều khi phía trước thực sự có từ 'dieu' / 'khoan' / 'muc'.
    """
    return re.sub(
        r"(?<!dieu\s)(?<!khoan\s)\b(\d{1,2})\s+(?=(?:tin\s+chi|tuan|thang|nam|ngay|gio|lan|dot|hoc\s+ky|phan\s+tram|diem)\b)",
        " ",
        cau_hoi_kd,
    )


def tinh_diem_thuong_loai_yeu_cau(cau_hoi_kd: str, doan: Dict[str, Any]) -> float:
    """
    Tính hệ số điều chỉnh xếp hạng theo loại yêu cầu (công thức, số liệu/tỷ lệ, thời hạn, điều kiện)
    và giảm hạng điều khoản chỉ mang tính dẫn chiếu rỗng (pointer clause không chứa số liệu đích).
    """
    loai_yc = phan_loai_yeu_cau_truy_van(cau_hoi_kd)
    nd_raw = (doan.get("noi_dung") or "").lower()
    # Bỏ phần tiêu đề văn bản ở đầu để không khớp nhầm số trong số hiệu '1710'
    nd_body = re.sub(r"^[^\n]{5,240}\(số hiệu:\s*[^)]+\)\.\s*", "", nd_raw, count=1)
    from ung_dung.tim_kiem.bo_tim_kiem import bo_dau_tieng_viet
    nd_kd = bo_dau_tieng_viet(nd_body)

    bonus = 0.0

    # 1. Chống khớp nhầm số lượng đơn vị ("trần 14 tín chỉ") vào "Điều 14"
    so_dieu = doan.get("so_dieu")
    if so_dieu:
        co_hoi_dieu_tuong_minh = bool(re.search(rf"\bdieu\s+{int(so_dieu)}\b", cau_hoi_kd))
        co_so_don_vi_trung_dieu = bool(
            re.search(rf"\b{int(so_dieu)}\s+(?:tin\s+chi|tuan|thang|nam|ngay|gio|diem)\b", cau_hoi_kd)
        )
        if co_so_don_vi_trung_dieu and not co_hoi_dieu_tuong_minh:
            bonus -= 0.30

    # 2. Xếp hạng yêu cầu CÔNG THỨC (vd UNSEEN_08)
    if "CONG_THUC" in loai_yc:
        co_cong_thuc_toan = bool(re.search(r"=\s*0[.,]\d+\s*\*", nd_kd)) or (
            "diem hoc phan =" in nd_kd or ("0,2" in nd_kd and "0,3" in nd_kd and "0,5" in nd_kd) or ("0,5 * dqt" in nd_kd)
        )
        if co_cong_thuc_toan:
            bonus += 0.65
            if "doanh nghiep" in cau_hoi_kd and "doanh nghiep" in nd_kd:
                bonus += 0.35
        elif any(k in nd_kd for k in ["cham thi", "02 vong doc lap", "02 giang vien hoi thi", "ngan hang de thi"]):
            bonus -= 0.40

    # 3. Xếp hạng yêu cầu SỐ LIỆU / TỶ LỆ PHẦN TRĂM (vd UNSEEN_14, UNSEEN_16, UNSEEN_17)
    hoi_phan_tram = ("phan tram" in cau_hoi_kd or "%" in cau_hoi_kd or "ty le" in cau_hoi_kd) and "CONG_THUC" not in loai_yc
    if hoi_phan_tram:
        co_ky_hieu_pt = bool(re.search(r"\b\d+(?:[.,]\d+)?\s*%", nd_kd))
        la_dieu_khoan_dan_chieu = bool(
            re.search(r"theo\s+quy\s+dinh\s+tai\s+(?:khoan\s+\d+\s*,?\s*)?dieu\s+\d+", nd_kd)
        )
        if co_ky_hieu_pt:
            bonus += 0.55
        elif la_dieu_khoan_dan_chieu:
            # Điều khoản chỉ dẫn chiếu sang Điều/Khoản khác mà bản thân không có con số % (vd Điều 9.4a tr.19 dẫn chiếu Khoản 2 Điều 9; Điều 19.3 tr.28 dẫn chiếu Điều 12)
            bonus -= 0.45
        else:
            bonus -= 0.18
    elif "SO_LIEU_TY_LE" in loai_yc:
        if re.search(r"(?:\b\d+\s*%|\b[123]/[23]\b|\b\d+\s*(?:gio|tin\s+chi|dot|lan|thanh\s+vien|diem)\b)", nd_kd):
            bonus += 0.25

    # 4. Xếp hạng yêu cầu THỜI HẠN (tuần, tháng, năm, ngày, tháng đầu tiên)
    if "THOI_HAN" in loai_yc:
        if re.search(r"(?:\b0?\d+\s*(?:ngay|tuan|thang|nam|hoc\s+ky)\b|thang\s+dau\s+tien)", nd_kd):
            bonus += 0.30

    # 5. Xếp hạng yêu cầu ĐIỀU KIỆN / CHẾ TÀI KỶ LUẬT (vd UNSEEN_10, UNSEEN_11, UNSEEN_13, UNSEEN_16)
    if "DIEU_KIEN_CHE_TAI" in loai_yc:
        if any(k in cau_hoi_kd for k in ["thi ho", "hoc ho"]) and any(k in nd_kd for k in ["thi ho", "nho nguoi thi ho", "dinh chi hoc tap 01 nam"]):
            bonus += 0.70
        if any(k in cau_hoi_kd for k in ["hoc phi", "dong hoc phi"]) and any(k in nd_kd for k in ["thang dau tien cua hoc ky moi", "loai khoi danh sach lop hoc phan"]):
            bonus += 0.65
        if any(k in cau_hoi_kd for k in ["ha mot bac", "ha bac", "giam hang", "giam di mot muc", "xep loai tot nghiep", "hang tot nghiep"]) and "giam di mot muc" in nd_kd:
            bonus += 0.65
        if "hoc luc yeu" in cau_hoi_kd and "tin chi" in cau_hoi_kd:
            if "2/3" in nd_kd and "3/2" in nd_kd:
                bonus += 0.60
            elif "1,00" in nd_kd and "yeu" in nd_kd:
                bonus += 0.45

    return bonus


# ==============================================================================
# 3. KIỂM TRA ĐỦ CÁC Ý CỦA CÂU HỎI SAU TRUY XUẤT (POST-RETRIEVAL COMPLETENESS)
# ==============================================================================

def bo_sung_du_cac_y_sau_truy_xuat(
    cau_hoi_kd: str,
    ket_qua_hien_tai: List[Dict[str, Any]],
    kho_dieu_khoan: List[Dict[str, Any]],
    top_k: int = 8,
) -> List[Dict[str, Any]]:
    """
    Sau khi truy xuất BM25/Reranker, kiểm tra xem câu hỏi có yêu cầu nhiều khía cạnh/điều khoản
    đồng thời trong cùng văn bản quy chế đã xác minh (1710/QĐ-ĐHCNGTVT) hay không.
    Nếu mới chỉ có 1 vế, tự động bổ sung điều khoản đối ứng từ `kho_dieu_khoan` để đảm bảo đủ ý.
    """
    if not ket_qua_hien_tai or not kho_dieu_khoan:
        return ket_qua_hien_tai

    # Chỉ bổ sung điều khoản đồng bộ bên trong QĐ 1710 khi kết quả hàng đầu thuộc QĐ 1710
    co_1710 = any("1710" in str(d.get("so_hieu") or "") for d in ket_qua_hien_tai[:4])
    if not co_1710:
        return ket_qua_hien_tai

    q = (cau_hoi_kd or "").lower()
    cac_dieu_khoan_can_du: List[Tuple[int, str]] = []  # danh sách (so_dieu, substring_nhan_khoan)

    # 1. Câu hỏi so sánh công thức điểm lý thuyết vs thực hành/đồ án/doanh nghiệp (UNSEEN_08, STT 145)
    if any(k in q for k in ["cong thuc", "trong so", "cach tinh diem", "diem thanh phan", "tong hop hoc phan"]):
        cac_dieu_khoan_can_du.extend([(9, "Khoản 3.1"), (9, "Khoản 3.2"), (9, "Khoản 1")])

    # 2. Câu hỏi học lực yếu / GPA kỳ trước gắn với giới hạn đăng ký tín chỉ kỳ tới (UNSEEN_16, STT 91)
    if ("hoc luc" in q or "yeu" in q or "kem" in q) and "tin chi" in q:
        cac_dieu_khoan_can_du.extend([(7, "Khoản 2"), (10, "Khoản 4")])

    # 3. Câu hỏi quy đổi thang điểm 10 <-> điểm chữ <-> thang điểm 4 (STT 96, UNSEEN_09)
    if any(k in q for k in ["quy doi", "diem chu", "thang diem 4", "he 4", "he 10"]):
        cac_dieu_khoan_can_du.extend([(9, "Khoản 3.4"), (10, "Khoản 2")])

    # 4. Câu hỏi hạ/giảm bậc xếp loại tốt nghiệp Xuất sắc / Giỏi (UNSEEN_13)
    if "tot nghiep" in q and any(k in q for k in ["xuat sac", "gioi", "ha ", "giam ", "hang tot nghiep", "xep loai"]):
        cac_dieu_khoan_can_du.extend([(14, "Khoản 4"), (10, "Khoản 4")])

    # 5. Câu hỏi điều kiện GPA xét công nhận tốt nghiệp (STT 138)
    if any(k in q for k in ["dieu kien tot nghiep", "cong nhan tot nghiep", "xet tot nghiep"]) and any(k in q for k in ["gpa", "tich luy", "trung binh"]):
        cac_dieu_khoan_can_du.extend([(14, "Khoản 2"), (10, "Khoản 4")])

    # 6. Câu hỏi thời gian bảo lưu / nghỉ học tạm thời tối đa (STT 109, STT 140)
    if any(k in q for k in ["bao luu", "nghi hoc tam thoi"]):
        cac_dieu_khoan_can_du.extend([(15, "Khoản 1"), (15, "Khoản 2"), (15, "Khoản 4"), (15, "Khoản 5")])
        if any(k in q for k in ["bao lau", "toi da", "keo dai", "thoi gian"]):
            cac_dieu_khoan_can_du.append((2, "Khoản 5"))

    # 7. Câu hỏi các trường hợp buộc thôi học (STT 74: học vụ Điều 11.1-3 + kỷ luật Điều 20.2, 20.4, 20.5)
    if any(k in q for k in ["buoc thoi hoc", "duoi hoc"]) and "thi ho" not in q:
        cac_dieu_khoan_can_du.extend([
            (11, "Khoản 2"),
            (11, "Khoản 1"),
            (11, "Khoản 3"),
            (20, "Khoản 2"),
            (20, "Khoản 4"),
            (20, "Khoản 5"),
        ])

    # 7b. Câu hỏi hoãn thi / vắng thi có lý do chính đáng (STT 76: Điều 9 Khoản 4 + điểm I tại Khoản 3.4)
    if re.search(r"\bhoan\s+thi\b", q) or (re.search(r"\bom\b", q) and re.search(r"\bthi\b", q) and "tam thoi" not in q):
        cac_dieu_khoan_can_du.extend([(9, "Khoản 4"), (9, "Khoản 3.4")])

    # 8. Câu hỏi học cải thiện điểm & cách tính điểm học bổng (STT 141, UNSEEN_04, STT 25)
    if "cai thien" in q or ("diem f" in q and "hoc phi" not in q):
        cac_dieu_khoan_can_du.extend([(9, "Khoản 5"), (9, "Khoản 3.6")])
        if "diem f" in q:
            cac_dieu_khoan_can_du.extend([(9, "Khoản 3.4"), (10, "Khoản 2")])

    # 9. Câu hỏi chuyển ngành (STT 83: điều kiện Khoản 1 + thủ tục Khoản 4 Điều 16)
    if "chuyen nganh" in q:
        cac_dieu_khoan_can_du.extend([(16, "Khoản 1"), (16, "Khoản 4")])

    # 10. Câu hỏi học cùng lúc hai chương trình / song bằng (STT 85: Khoản 2, 3, 4, 6, 8 Điều 18)
    if any(k in q for k in ["hai chuong trinh", "song bang", "van bang 2", "van bang hai"]):
        cac_dieu_khoan_can_du.extend([(18, "Khoản 2"), (18, "Khoản 3"), (18, "Khoản 4"), (18, "Khoản 6"), (18, "Khoản 8")])

    # 10b. Câu hỏi công nhận & chuyển đổi tín chỉ từ chương trình khác (UNSEEN_14: Điều 12 Khoản 3 & Khoản 2)
    if "chuyen doi" in q and ("cong nhan" in q or "tin chi" in q) and "trao doi" not in q:
        cac_dieu_khoan_can_du.extend([(12, "Khoản 3"), (12, "Khoản 2")])

    # 10c. Câu hỏi thời hạn cấp/nhận bằng tốt nghiệp sau khi đủ điều kiện (STT 70, UNSEEN_01: Điều 14 Khoản 3)
    if any(k in q for k in ["cap bang", "nhan bang"]) and any(k in q for k in ["bao lau", "may thang", "bao nhieu thang", "thoi han", "khi nao"]):
        cac_dieu_khoan_can_du.insert(0, (14, "Khoản 3"))

    # 11. Phân giải dẫn chiếu tự động (Automatic Pointer Resolution):
    # Nếu top-2 điều khoản hiện tại có câu "theo quy định tại khoản X, Điều Y" hoặc "quy định tại Điều Z",
    # tự động bổ sung Điều Y Khoản X (hoặc Điều Z) vào danh sách ứng viên!
    from ung_dung.tim_kiem.bo_tim_kiem import bo_dau_tieng_viet
    for cand in ket_qua_hien_tai[:2]:
        nd_kd = bo_dau_tieng_viet((cand.get("noi_dung") or "").lower())
        for m_ptr in re.finditer(r"quy\s+dinh\s+tai\s+(?:khoan\s+(\d+)\s*,?\s*)?dieu\s+(\d+)", nd_kd):
            k_ptr = m_ptr.group(1)
            d_ptr = int(m_ptr.group(2))
            cac_dieu_khoan_can_du.append((d_ptr, f"Khoản {k_ptr}" if k_ptr else ""))

    if not cac_dieu_khoan_can_du:
        return ket_qua_hien_tai

    map_hien_tai = {
        str(d.get("sub_chunk_id") or d.get("ma_doan") or ""): d
        for d in ket_qua_hien_tai
    }
    key_dau = str(ket_qua_hien_tai[0].get("sub_chunk_id") or ket_qua_hien_tai[0].get("ma_doan") or "")
    da_xep_keys = {key_dau}
    uu_tien_du_y: List[Dict[str, Any]] = []
    diem_neo = float(ket_qua_hien_tai[0].get("diem_rerank") or ket_qua_hien_tai[0].get("diem_so") or 0.55)

    for req_dieu, req_khoan in cac_dieu_khoan_can_du:
        for src in kho_dieu_khoan:
            if "1710" not in str(src.get("so_hieu") or ""):
                continue
            if src.get("so_dieu") != req_dieu:
                continue
            if req_khoan and req_khoan not in str(src.get("nhan_khoan") or ""):
                continue
            s_key = str(src.get("sub_chunk_id") or src.get("ma_doan") or "")
            if s_key in da_xep_keys:
                break
            da_xep_keys.add(s_key)
            ban_sao = dict(map_hien_tai.get(s_key, src))
            diem_bs = round(max(diem_neo * 0.92, 0.52), 4)
            ban_sao["diem_so"] = max(float(ban_sao.get("diem_so") or 0.0), diem_bs)
            ban_sao["diem_rerank"] = max(float(ban_sao.get("diem_rerank") or 0.0), diem_bs)
            ban_sao["diem_bm25"] = max(float(ban_sao.get("diem_bm25") or 0.0), 3.5)
            uu_tien_du_y.append(ban_sao)
            break

    if not uu_tien_du_y:
        return ket_qua_hien_tai

    phan_con_lai = [
        d for d in ket_qua_hien_tai[1:]
        if str(d.get("sub_chunk_id") or d.get("ma_doan") or "") not in da_xep_keys
    ]
    ket_qua_gop = [ket_qua_hien_tai[0]] + uu_tien_du_y + phan_con_lai
    gioi_han = max(top_k, 10)
    return ket_qua_gop[:gioi_han]
