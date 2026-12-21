"""Xử lý tra cứu mã hồ sơ HS-UTT và tư vấn tuyển sinh mềm trong Chatbox (0 quota Gemini)."""

import re
from datetime import datetime
from zoneinfo import ZoneInfo

from fastapi import HTTPException

from . import kho_luu_tru as store
from . import nghiep_vu as nv

_RE_MA_HO_SO = re.compile(r"\b(HS-UTT-\d{4}-[A-Z0-9]{4,8})\b", re.IGNORECASE)
_RE_DIEM = re.compile(
    r"\b(\d{1,3}(?:[.,]\d{1,2})?)\s*(?:/\s*(30|100|150))?\s*điểm\b"
    r"|\b(\d{1,3}(?:[.,]\d{1,2})?)\s*/\s*(30|100|150)\b",
    re.IGNORECASE,
)
_RE_PHUONG_THUC = [
    (re.compile(r"\bSPT\b|đánh giá năng lực\s*(?:đh\s*)?sư phạm|năng lực\s+spt", re.I), "Đánh giá năng lực SPT"),
    (re.compile(r"\bHSA\b|đánh giá năng lực\s*(?:đhqg|hà nội|hsa)", re.I), "Đánh giá năng lực HSA"),
    (re.compile(r"\bTSA\b|đánh giá tư duy", re.I), "Đánh giá tư duy TSA"),
    (re.compile(r"học bạ|hoc ba", re.I), "Xét học bạ THPT"),
    (re.compile(r"kết hợp|ket hop", re.I), "Xét tuyển kết hợp"),
    (re.compile(r"tốt nghiệp\s*thpt|thi\s*thpt|\bTHPT\b", re.I), "Thi tốt nghiệp THPT"),
]
_RE_NHOM_NGANH = re.compile(
    r"(?:nhóm\s+ngành|ngành)\s+([A-Za-zÀ-ỹ0-9 &/()-]{2,60}?)"
    r"(?=\s*(?:không\b|ko\b|ạ\b|nhé\b|nhỉ\b|tại\b|ở\b|của\b|utt\b|với\b|theo\b|\?|\.|,|!|$))",
    re.IGNORECASE,
)
_RE_TU_KHOA_TUYEN_SINH = re.compile(
    r"tư vấn.*(?:ngành|xét tuyển|nguyện vọng)|xét tuyển|trúng tuyển|khả năng đỗ|có đỗ|điểm chuẩn|chọn ngành",
    re.IGNORECASE,
)

_MO_TA_TRANG_THAI = {
    "MOI_GUI": "Hồ sơ đã được hệ thống ghi nhận và đang chờ cán bộ tuyển sinh tiếp nhận.",
    "DANG_RA_SOAT": "Cán bộ tuyển sinh UTT đang đối chiếu điểm và kiểm tra thông tin hồ sơ của bạn.",
    "DU_DIEU_KIEN_SO_BO": "Hồ sơ của bạn đã qua bước đối chiếu sơ bộ theo thông tin đã gửi.",
    "CAN_BO_SUNG": "Hồ sơ cần cập nhật hoặc bổ sung thêm thông tin theo ghi chú của cán bộ.",
    "DA_TU_VAN": "Cán bộ tuyển sinh đã hoàn tất rà soát và tư vấn cho hồ sơ này.",
}

_VN_TZ = ZoneInfo("Asia/Ho_Chi_Minh")


def _dinh_dang_gio(val) -> str:
    if isinstance(val, datetime):
        dt = val.astimezone(_VN_TZ) if val.tzinfo else val.replace(tzinfo=_VN_TZ)
        return dt.strftime("%d/%m/%Y %H:%M")
    return str(val or "")


def tim_ma_ho_so(cau_hoi: str | None) -> str | None:
    m = _RE_MA_HO_SO.search(cau_hoi or "")
    return m.group(1).upper() if m else None


def tra_loi_tra_cuu_ho_so(db, cau_hoi: str) -> str | None:
    code = tim_ma_ho_so(cau_hoi)
    if not code:
        return None
    try:
        info = store.lookup(db, code, None)
    except HTTPException as exc:
        if exc.status_code == 404:
            return (
                f"Hiện hệ thống chưa tìm thấy hồ sơ tuyển sinh mang mã **{code}**.\n\n"
                "Bạn vui lòng kiểm tra lại từng ký tự trong mã hồ sơ (lưu ý chữ hoa và số) "
                "hoặc bấm **Gặp cán bộ tư vấn** để được hỗ trợ trực tiếp nhé."
            )
        raise

    nhan = info["nhan_trang_thai"]
    mo_ta = _MO_TA_TRANG_THAI.get(info["trang_thai"], "")
    ten_pt = nv.TEN_PT.get(info["phuong_thuc"], info["phuong_thuc"])
    nganh = info.get("nhom_nganh_quan_tam") or "Chưa chọn cụ thể"

    lines = [
        f"Thông tin tiến trình hồ sơ **{info['ma_ho_so']}**:",
        "",
        f"- **Trạng thái hiện tại:** **{nhan}**" + (f" — {mo_ta}" if mo_ta else ""),
        f"- **Phương thức xét tuyển:** {ten_pt} ({info['phuong_thuc']})",
        f"- **Nhóm ngành quan tâm:** {nganh}",
    ]
    if info.get("ghi_chu_can_bo"):
        lines.append(f"- **Phản hồi từ cán bộ tuyển sinh:** {info['ghi_chu_can_bo']}")

    lich_su = info.get("lich_su") or []
    if lich_su:
        lines.append("")
        lines.append("**Tiến trình xử lý:**")
        for item in lich_su:
            thoi_gian = _dinh_dang_gio(item.get("thoi_gian"))
            cu = store.NHAN_TRANG_THAI.get(item.get("trang_thai_cu") or "", "")
            moi = store.NHAN_TRANG_THAI.get(item.get("trang_thai_moi") or "", item.get("trang_thai_moi") or "")
            buoc = f"{cu} → **{moi}**" if cu else f"**{moi}**"
            ghi_chu = f" ({item['ghi_chu']})" if item.get("ghi_chu") else ""
            lines.append(f"- {thoi_gian}: {buoc}{ghi_chu}")

    lines.append("")
    lines.append(
        "*Mẹo: Để xem chi tiết điểm đã nộp (đã che thông tin cá nhân), bạn hãy bấm nút **Tra cứu hồ sơ** "
        "và nhập kèm số điện thoại đã đăng ký.*"
    )
    return "\n".join(lines)


def _trich_thong_tin_tu_van(cau_hoi: str) -> tuple[str | None, str | None, str | None]:
    text = (cau_hoi or "").strip()
    diem = None
    m_diem = _RE_DIEM.search(text)
    if m_diem:
        val = m_diem.group(1) or m_diem.group(3)
        thang = m_diem.group(2) or m_diem.group(4)
        diem = f"{val}/{thang} điểm" if thang else f"{val} điểm"

    phuong_thuc = None
    for pat, label in _RE_PHUONG_THUC:
        if pat.search(text):
            phuong_thuc = label
            break

    nhom_nganh = None
    m_ng = _RE_NHOM_NGANH.search(text)
    if m_ng:
        cand = m_ng.group(1).strip(" .,:;?-")
        if cand and cand.lower() not in ("phù hợp", "nào", "gì", "này"):
            nhom_nganh = cand

    return diem, phuong_thuc, nhom_nganh


def la_cau_hoi_tu_van_tuyen_sinh(cau_hoi: str, doi_tuong: str | None = None) -> bool:
    text = (cau_hoi or "").strip()
    if not text:
        return False
    diem, phuong_thuc, nhom_nganh = _trich_thong_tin_tu_van(text)
    co_tu_khoa = bool(_RE_TU_KHOA_TUYEN_SINH.search(text))
    if diem and (phuong_thuc or nhom_nganh or co_tu_khoa):
        return True
    if co_tu_khoa and (phuong_thuc or nhom_nganh):
        return True
    if doi_tuong in ("HOC_SINH_THPT", "THI_SINH") and co_tu_khoa:
        return True
    return False


def tra_loi_tu_van_tuyen_sinh_mem(
    db, cau_hoi: str, doi_tuong: str | None = None
) -> str | None:
    if not la_cau_hoi_tu_van_tuyen_sinh(cau_hoi, doi_tuong):
        return None
    diem, phuong_thuc, nhom_nganh = _trich_thong_tin_tu_van(cau_hoi)

    chi_tiet = []
    if diem:
        chi_tiet.append(f"mức **{diem}**")
    if phuong_thuc:
        chi_tiet.append(f"theo phương thức **{phuong_thuc}**")
    if nhom_nganh:
        chi_tiet.append(f"cho nhóm ngành **{nhom_nganh}**")

    mo_dau = (
        f"Cảm ơn bạn đã chia sẻ thông tin dự kiến ({', '.join(chi_tiet)})."
        if chi_tiet
        else "Cảm ơn bạn đã quan tâm đến các phương thức xét tuyển và chọn ngành tại UTT."
    )

    return (
        f"{mo_dau}\n\n"
        "Hiện tại, hệ thống chưa cập nhật bảng điểm chuẩn chính thức riêng cho phương thức này nên trợ lý "
        "chưa thể khẳng định chắc chắn khả năng trúng tuyển. Để được tư vấn sát nhất, bạn có thể chọn một trong các hướng sau:\n\n"
        "1. **Gửi hồ sơ Xét tuyển thử** (hoặc nhắn trực tiếp mã **HS-UTT-...** vào khung chat để theo dõi tiến trình) "
        "để cán bộ tuyển sinh UTT đối chiếu bảng quy đổi và tư vấn thứ tự nguyện vọng.\n"
        "2. **Kết nối Live Chat** ngay nút bên dưới để trao đổi trực tiếp với cán bộ tuyển sinh.\n"
        "3. **Tra cứu thêm quy định chính thức đã có sẵn** trong hệ thống như chuẩn đầu ra CNTT (QĐ 6868/QĐ-ĐHCNGTVT), "
        "học bổng khuyến khích học tập (QĐ 4030/QĐ-ĐHCNGTVT), hoặc chính sách miễn giảm học phí "
        "(NĐ 238/2025/NĐ-CP và QĐ 2754/QĐ-ĐHCNGTVT)."
    )
