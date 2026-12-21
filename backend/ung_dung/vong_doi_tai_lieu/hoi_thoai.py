"""Trợ giúp điều phối hội thoại D8: làm rõ câu rộng, nối ngữ cảnh, hậu kiểm dấu và tiêu đề."""

import re
import unicodedata

from ung_dung.tien_ich.tu_dien import chuan_hoa_cau_hoi
from ung_dung.tim_kiem.bo_tim_kiem import bo_dau_tieng_viet

from . import kho

TIEN_TO_NHANH_34B_HOC_PHI = "Mình có thể hỗ trợ tra cứu học phí UTT."

THONG_BAO_CHUA_CO_CAN_CU_TRUC_TIEP = (
    "Hiện tại kho văn bản xác minh của Nhà trường chưa có thông tin trực tiếp giải đáp nội dung bạn hỏi. "
    "Bạn vui lòng bấm **Liên hệ Cán bộ tư vấn (Live Chat)** bên dưới hoặc liên hệ phòng ban chức năng "
    "để được hỗ trợ chính xác nhé."
)

TIEU_DE_TUYEN_SINH_D6 = "Thông tin tuyển sinh và điều kiện xét tuyển chính thức của UTT:"
TIEU_DE_TRUNG_TINH_D6 = "Căn cứ theo quy định và văn bản chính thức hiện hành của UTT:"

_RE_PHRASE_DEM_RONG = re.compile(
    r"\b(?:"
    r"cho\s+(?:em|minh|toi)\s+hoi|cho\s+hoi|xin\s+hoi|hoi\s+ve|"
    r"thong\s+tin\s+ve|thong\s+tin|tu\s+van\s+ve|tu\s+van|"
    r"chinh\s+sach|che\s+do|quy\s+dinh|"
    r"dai\s+hoc|sinh\s+vien|nha\s+truong|truong|utt|dhcngtvt|"
    r"ad|admin|oi|em|minh|toi|ban|ve|cua|cho|voi|giup|xem|biet|muon|la|gi|nao|a|nhe|nha"
    r")\b",
    re.I,
)

_TU_DUNG_CO_DAU = {
    "là",
    "và",
    "của",
    "có",
    "được",
    "trong",
    "các",
    "những",
    "cho",
    "thì",
    "với",
    "ở",
    "tại",
    "về",
    "không",
    "theo",
    "này",
    "đó",
    "vào",
    "từ",
    "đến",
    "mỗi",
    "hay",
    "hoặc",
    "khi",
    "nếu",
    "gì",
    "nào",
    "sao",
    "ai",
    "đâu",
    "em",
    "tôi",
    "mình",
    "bạn",
    "thầy",
    "cô",
    "xin",
    "chào",
    "hỏi",
    "muốn",
    "biết",
    "ạ",
    "nhé",
    "nha",
    "ơi",
    "ad",
    "như",
    "thế",
    "thể",
    "làm",
    "phải",
    "cần",
    "nên",
    "bị",
    "đã",
    "đang",
    "sẽ",
    "bao",
    "nhiêu",
    "mấy",
    "ra",
    "cách",
    "việc",
    "hướng",
    "dẫn",
    "quy",
    "định",
    "chế",
    "độ",
    "văn",
    "bản",
    "sinh",
    "viên",
    "trường",
    "utt",
    "đại",
    "học",
    "giúp",
    "xem",
    "với",
    "để",
    "của",
    "nhà",
    "thông",
    "tin",
}

_RE_SO_HIEU_CU_THE = re.compile(
    r"\b(?:dieu\s*\d+|khoan\s*\d+|muc\s*\d+|k\d{2}|khoa\s*\d{2}|"
    r"202[0-9]|238|2754|4030|6500|6868|1545|1710|368|1892|102|3318|108|128|312|01/da)\b",
    re.I,
)

_TU_KHOA_BAO_MAT_NOI_BO = (
    "102",
    "102/qc",
    "chi tieu noi bo",
    "cong tac phi",
    "thu nhap tang them",
    "tieu chuan tiep khach",
    "3318",
    "3318/qc",
    "ket qua lao dong",
    "lao dong hang thang",
)

_TU_KHOA_XU_LY_NO_HOC_PHI = (
    "xu ly",
    "vi pham",
    "ky luat",
    "dinh chi",
    "buoc thoi hoc",
    "cam thi",
    "canh bao",
    "no hoc phi",
    "khong dong hoc phi",
    "cham dong hoc phi",
    "chua dong hoc phi",
    "tre han dong",
)

_TU_KHOA_THANH_TOAN = (
    "cach thanh toan",
    "thanh toan hoc phi",
    "thanh toan tien hoc",
    "thanh toan phi",
    "cong thanh toan",
    "huong dan thanh toan",
    "kenh thanh toan",
    "phuong thuc thanh toan",
    "hinh thuc thanh toan",
    "chuyen khoan",
    "nop tien",
    "dong tien",
    "nop hoc phi",
    "dong hoc phi",
    "cong dong tien",
    "dang nhap cong sinh vien",
    "cach dong hoc phi",
    "cach nop hoc phi",
    "huong dan nop hoc phi",
    "huong dan dong hoc phi",
    "chuyen tien hoc phi",
    "so tai khoan",
    "tai khoan ngan hang",
)

_TU_KHOA_DOI_TUONG_MGHP_HEP = (
    "thuong binh",
    "benh binh",
    "liet si",
    "nguoi co cong",
    "ho ngheo",
    "can ngheo",
    "mo coi",
    "khuyet tat",
    "tan tat",
    "dan toc",
    "vung kho khan",
    "bai ngang",
    "tai nan lao dong",
    "benh nghe nghiep",
    "con can bo",
    "than nhan",
    "ho so",
    "thu tuc",
    "thoi han",
    "don xin",
    "mau 01",
    "70%",
    "50%",
    "100%",
    "giam 70",
    "giam 50",
    "mien 100",
)

_CUM_NOI_PHU_THUOC = (
    "cach thanh toan",
    "thanh toan",
    "thoi han nop",
    "han nop",
    "thoi han",
    "dieu kien xet",
    "dieu kien",
    "tieu chuan",
    "muc thu",
    "muc huong",
    "muc hoc bong",
    "bao nhieu",
    "ho so",
    "thu tuc",
    "quy trinh",
    "doi tuong",
    "mien giam",
    "ngoai ngu",
    "tieng anh",
    "cntt",
    "tin hoc",
    "cong nghe thong tin",
    "chuyen khoan",
    "nop tien",
    "dong tien",
)

_CHU_DE_DOC_LAP = (
    "hoc phi",
    "hoc bong",
    "chuan dau ra",
    "tuyen sinh",
    "xet tuyen",
    "dao tao tu xa",
    "ky tuc xa",
    "ktx",
    "thu vien",
    "gui xe",
    "cang tin",
    "tet",
    "nghi tet",
    "thien thach",
    "vu tru",
    "bao luu",
    "nghi hoc tam thoi",
    "rut hoc phan",
    "canh bao hoc tap",
    "buoc thoi hoc",
    "diem f",
    "hoc lai",
    "cai thien diem",
    "hoan thi",
    "van bang 2",
    "song bang",
    "diem ren luyen",
    "tot nghiep",
    "102",
    "3318",
)


def _nfc_lower(text: str | None) -> str:
    return unicodedata.normalize("NFC", (text or "").strip()).lower()


def _kd(text: str | None) -> str:
    return " ".join(re.findall(r"[a-z0-9/%]+", bo_dau_tieng_viet(_nfc_lower(text))))


def _core_words_kd(text: str | None) -> list[str]:
    stripped = _RE_PHRASE_DEM_RONG.sub(" ", _kd(text))
    return re.findall(r"[a-z0-9]+", stripped)


def _public_d8_docs(index, allowed) -> list[dict]:
    if not index:
        return []
    replaced = {d["cu"] for d in index.docs.values() if d["loai"] != kho.PART}
    return [
        d
        for d in index.docs.values()
        if d["id"] not in replaced and d["pham_vi_truy_cap"] in allowed
    ]


def _d8_docs_matching(db, index, allowed, keywords: tuple[str, ...], exclude: tuple[str, ...] = ()) -> list[dict]:
    matched = []
    for doc in _public_d8_docs(index, allowed):
        title_kd = _kd(f"{doc.get('tieu_de', '')} {doc.get('chu_de', '')}")
        if any(ex in title_kd for ex in exclude) and not any(k in title_kd for k in keywords):
            continue
        if any(k in title_kd for k in keywords):
            matched.append(doc)
            continue
        if db is not None:
            chunk = kho.rows(
                db,
                "SELECT noi_dung FROM d8.doan WHERE phien_ban_id=:v ORDER BY thu_tu LIMIT 8",
                v=doc["id"],
            ).all()
            body_kd = _kd(" ".join(r["noi_dung"] for r in chunk))
            if any(k in body_kd for k in keywords) and not (
                exclude and all(ex in body_kd for ex in exclude)
            ):
                matched.append(doc)
    return matched


def co_tai_lieu_d8_muc_thu_hoc_phi(db, index, allowed) -> list[dict]:
    return _d8_docs_matching(
        db,
        index,
        allowed,
        keywords=(
            "muc thu hoc phi",
            "bieu phi",
            "don gia tin chi",
            "thu hoc phi",
            "thanh toan hoc phi",
            "huong dan nop hoc phi",
            "chuyen khoan hoc phi",
        ),
        exclude=("mien giam hoc phi",),
    )


def co_tai_lieu_d8_huong_dan_thanh_toan(db, index, allowed) -> bool:
    return bool(
        _d8_docs_matching(
            db,
            index,
            allowed,
            keywords=(
                "huong dan thanh toan",
                "thanh toan hoc phi",
                "cong thanh toan",
                "huong dan nop hoc phi",
                "huong dan dong hoc phi",
                "chuyen khoan hoc phi",
                "so tai khoan",
            ),
        )
    )


def co_tai_lieu_d8_tuyen_sinh(db, index, allowed) -> list[dict]:
    return _d8_docs_matching(
        db,
        index,
        allowed,
        keywords=("tuyen sinh", "diem chuan", "chi tieu tuyen sinh", "de an tuyen sinh"),
    )


def _xac_dinh_chu_de_neo(text: str | None) -> str | None:
    kd = _kd(text)
    if not kd:
        return None
    if any(k in kd for k in ("mien giam hoc phi", "mien, giam hoc phi", "238/2025", "2754")):
        return "miễn giảm học phí"
    if "hoc phi" in kd:
        return "học phí"
    if any(k in kd for k in ("hoc bong", "4030")):
        return "học bổng"
    if any(k in kd for k in ("chuan dau ra", "6500", "6868")):
        return "chuẩn đầu ra"
    if any(k in kd for k in ("dao tao tu xa", "1545")):
        return "đào tạo từ xa"
    if any(k in kd for k in ("tuyen sinh", "xet tuyen")):
        return "tuyển sinh"
    return None


def _la_cau_noi_phu_thuoc(cau_hoi: str) -> bool:
    kd = _kd(cau_hoi)
    if not kd or _RE_SO_HIEU_CU_THE.search(kd):
        return False
    if any(k in kd for k in _CHU_DE_DOC_LAP):
        return False
    words = re.findall(r"[a-z0-9]+", kd)
    if len(words) > 5:
        return False
    return any(p in kd for p in _CUM_NOI_PHU_THUOC)


def mo_rong_ngu_canh_phien(db, khoa_phien: str | None, cau_hoi: str) -> str:
    """Nối chủ đề neo từ 1-2 lượt gần nhất trong phiên cho câu hỏi nối ngắn."""
    if not khoa_phien or not _la_cau_noi_phu_thuoc(cau_hoi):
        return cau_hoi

    recent = kho.rows(
        db,
        """SELECT m.vai_tro, m.noi_dung
           FROM public.tin_nhan m
           JOIN public.phien_hoi_thoai s ON s.ma_phien = m.phien_id
           WHERE s.khoa_phien = :session
           ORDER BY m.thoi_gian_tao DESC, m.ma_tin_nhan DESC
           LIMIT 4""",
        session=khoa_phien,
    ).all()
    if not recent:
        return cau_hoi

    # Ghép theo từng lượt (user, assistant) từ mới nhất về cũ nhất:
    # trong cùng 1 lượt ưu tiên tin nhắn người dùng để tránh gợi ý phụ của bot làm lệch chủ đề,
    # nhưng lượt mới hơn vẫn ưu tiên hơn lượt cũ hơn (vd: "học phí" -> "miễn giảm" -> "mức hưởng").
    turns: list[tuple[str | None, str | None]] = []
    chronological = list(reversed(recent))
    idx = 0
    while idx < len(chronological):
        row = chronological[idx]
        if row["vai_tro"] == "nguoi_dung":
            bot_txt = (
                chronological[idx + 1]["noi_dung"]
                if idx + 1 < len(chronological) and chronological[idx + 1]["vai_tro"] == "tro_ly"
                else None
            )
            turns.append((row["noi_dung"], bot_txt))
            idx += 2 if bot_txt is not None else 1
        else:
            turns.append((None, row["noi_dung"]))
            idx += 1

    anchor = None
    for user_txt, bot_txt in reversed(turns):
        anchor = _xac_dinh_chu_de_neo(user_txt) or _xac_dinh_chu_de_neo(bot_txt)
        if anchor:
            break
    if not anchor:
        return cau_hoi

    q_clean = cau_hoi.strip().rstrip("?.!")
    kd = _kd(q_clean)

    if anchor == "học phí":
        if "mien giam" in kd:
            return "miễn giảm học phí"
        if any(k in kd for k in ("ho so", "thu tuc")):
            return "hồ sơ thủ tục miễn giảm học phí"
        if "doi tuong" in kd:
            return "đối tượng miễn giảm học phí"
        return f"{q_clean} học phí"

    if anchor == "miễn giảm học phí":
        if any(k in kd for k in ("ho so", "thu tuc")):
            return "hồ sơ thủ tục xin miễn giảm học phí"
        if "doi tuong" in kd:
            return "đối tượng được miễn giảm học phí theo Nghị định 238/2025 và Quyết định 2754"
        if any(k in kd for k in ("muc", "bao nhieu")):
            return "mức miễn giảm học phí theo Nghị định 238/2025 và Quyết định 2754"
        return f"{q_clean} miễn giảm học phí"

    if anchor == "học bổng":
        if any(k in kd for k in ("dieu kien", "tieu chuan")):
            return "điều kiện xét học bổng khuyến khích học tập"
        if any(k in kd for k in ("muc", "bao nhieu")):
            return "mức học bổng khuyến khích học tập"
        if any(k in kd for k in ("quy trinh", "thu tuc", "ho so")):
            return "phương thức xét cấp học bổng khuyến khích học tập QĐ 4030"
        return f"{q_clean} học bổng khuyến khích học tập"

    if anchor == "chuẩn đầu ra":
        if any(k in kd for k in ("ngoai ngu", "tieng anh")):
            return "chuẩn đầu ra ngoại ngữ theo QĐ 6500"
        if any(k in kd for k in ("cntt", "tin hoc", "cong nghe thong tin")):
            return "chuẩn đầu ra công nghệ thông tin theo QĐ 6868"
        return f"{q_clean} chuẩn đầu ra"

    if anchor == "đào tạo từ xa":
        return f"{q_clean} đào tạo từ xa"

    if anchor == "tuyển sinh":
        if any(k in kd for k in ("ho so", "thu tuc")):
            return "hồ sơ đăng ký xét tuyển đại học chính quy"
        return f"{q_clean} tuyển sinh"

    return cau_hoi


def la_hoi_mien_giam_hoc_phi_chung(cau_hoi: str) -> bool:
    """True khi hỏi về miễn giảm học phí mà không nhắc đối tượng hẹp như thương binh/bệnh binh."""
    kd = _kd(cau_hoi)
    has_mghp = "hoc phi" in kd and ("mien" in kd or "giam" in kd)
    if not has_mghp:
        return False
    return not any(k in kd for k in ("thuong binh", "benh binh", "liet si", "nguoi co cong"))


def tra_loi_lam_ro_hoc_phi(db, index, allowed) -> str:
    d8_tuition = co_tai_lieu_d8_muc_thu_hoc_phi(db, index, allowed)
    if d8_tuition:
        docs_list = ", ".join(f"**{d['tieu_de']} ({d['so_hieu']})**" for d in d8_tuition[:3])
        return (
            "Mình có thể hỗ trợ tra cứu học phí UTT theo các văn bản xác minh hiện có trong hệ thống:\n\n"
            f"- **Thông tin thu học phí đã phát hành:** {docs_list}.\n"
            "- **Chính sách miễn, giảm học phí và hỗ trợ chi phí học tập:** theo **Nghị định 238/2025/NĐ-CP** "
            "và **Quyết định 2754/QĐ-ĐHCNGTVT**.\n\n"
            "Bạn vui lòng nêu rõ khóa/hệ đào tạo hoặc nội dung cụ thể muốn tra cứu nhé."
        )
    return (
        "Hiện tại, hệ thống đã có đầy đủ văn bản xác minh về **chính sách miễn, giảm học phí và hỗ trợ chi phí học tập** "
        "(theo **Nghị định 238/2025/NĐ-CP** và **Quyết định 2754/QĐ-ĐHCNGTVT**). Bạn có thể hỏi cụ thể về "
        "*đối tượng được miễn/giảm*, *hồ sơ* hoặc *quy trình thực hiện*.\n\n"
        "Riêng **mức thu học phí theo tín chỉ**, **thời hạn nộp** và **hướng dẫn thanh toán/chuyển khoản**, "
        "hiện chưa có bản gốc xác minh trong kho dữ liệu. Bạn vui lòng xem trực tiếp trên **Cổng thông tin sinh viên UTT**, "
        "liên hệ **Phòng Tài chính – Kế toán**, hoặc bấm **Liên hệ Cán bộ tư vấn (Live Chat)** bên dưới để được hỗ trợ chính xác nhé."
    )


def la_phan_hoi_nhanh_34b_hoc_phi(noi_dung: str | None) -> bool:
    return (noi_dung or "").strip().startswith(TIEN_TO_NHANH_34B_HOC_PHI)


def lam_ro_cau_hoi_rong(
    db,
    cau_hoi: str,
    doi_tuong: str | None,
    index,
    allowed,
) -> str | None:
    """Trả về câu làm rõ tự nhiên, trung thực với DB cho câu hỏi 1-3 từ quá rộng (0 quota Gemini)."""
    cau_hoi_chuan = chuan_hoa_cau_hoi(cau_hoi)
    kd = _kd(cau_hoi_chuan)
    if not kd or _RE_SO_HIEU_CU_THE.search(kd):
        return None
    if any(k in kd for k in _TU_KHOA_BAO_MAT_NOI_BO):
        return None

    core = _core_words_kd(cau_hoi_chuan)
    if not core or len(core) > 4:
        return None
    core_phrase = " ".join(core)

    # 1. "học phí" (câu hỏi rộng chung)
    if core_phrase == "hoc phi":
        return tra_loi_lam_ro_hoc_phi(db, index, allowed)

    # 2. "chuẩn đầu ra" (câu hỏi rộng chung)
    if core_phrase == "chuan dau ra":
        return (
            "Bạn muốn tra cứu loại **chuẩn đầu ra** nào tại UTT? Hiện hệ thống đã có văn bản xác minh cho cả hai nhóm:\n\n"
            "- **Chuẩn đầu ra Ngoại ngữ** (theo **Quyết định 6500/QĐ-ĐHCNGTVT**): bậc ngoại ngữ yêu cầu, chứng chỉ được công nhận/miễn.\n"
            "- **Chuẩn đầu ra Công nghệ thông tin** (theo **Quyết định 6868/QĐ-ĐHCNGTVT**): tiêu chuẩn đạt và các trường hợp được công nhận tương đương.\n\n"
            "Bạn hãy nhắn rõ **ngoại ngữ** hoặc **CNTT** để mình tra cứu đúng điều khoản nhé."
        )

    # 3. "học bổng" (câu hỏi rộng chung)
    if core_phrase == "hoc bong":
        return (
            "Hiện hệ thống có quy định chính thức về **Học bổng khuyến khích học tập đối với sinh viên hệ chính quy** "
            "(theo **Quyết định 4030/QĐ-ĐHCNGTVT**).\n\n"
            "Bạn muốn xem chi tiết nội dung nào?\n"
            "- **Điều kiện xét** (điểm trung bình học tập, điểm rèn luyện, tín chỉ đăng ký)\n"
            "- **Mức học bổng** (các mức Khá, Giỏi, Xuất sắc)\n"
            "- **Quy trình xét, cấp học bổng**\n\n"
            "Bạn chỉ cần nhắn ngắn gọn như *\"điều kiện xét\"* hoặc *\"mức học bổng\"* để mình tra cứu ngay nhé."
        )

    # 4. "tuyển sinh" (câu hỏi rộng chung, đặc biệt cho HOC_SINH_THPT / THI_SINH)
    if core_phrase == "tuyen sinh":
        d8_ts = co_tai_lieu_d8_tuyen_sinh(db, index, allowed)
        if d8_ts:
            docs_list = ", ".join(f"**{d['tieu_de']} ({d['so_hieu']})**" for d in d8_ts[:3])
            return (
                "Mình có thể hỗ trợ bạn tra cứu thông tin tuyển sinh UTT:\n\n"
                f"- **Văn bản tuyển sinh mới phát hành:** {docs_list}.\n"
                "- **Xét tuyển thử:** Tính điểm ưu tiên và gửi hồ sơ để cán bộ tuyển sinh tư vấn nguyện vọng.\n"
                "- **Tra cứu hồ sơ:** Nhắn mã hồ sơ dạng **`HS-UTT-...`** ngay tại khung chat.\n"
                "- **Live Chat:** Bấm nút bên dưới để trao đổi trực tiếp với cán bộ tuyển sinh."
            )
        loai_chao = (
            "Chào bạn! Để được hỗ trợ sát nhất về **tuyển sinh đại học tại UTT**, bạn có thể chọn:"
            if doi_tuong in ("HOC_SINH_THPT", "THI_SINH")
            else "Để tra cứu và nhận tư vấn về **tuyển sinh đại học tại UTT**, bạn có thể sử dụng các kênh sau:"
        )
        return (
            f"{loai_chao}\n\n"
            "- **Xét tuyển thử:** Nhập điểm (hoặc tải ảnh bảng điểm) để tính điểm ưu tiên và gửi hồ sơ nhận tư vấn.\n"
            "- **Tra cứu hồ sơ:** Nhắn trực tiếp mã hồ sơ dạng **`HS-UTT-...`** để xem tiến trình xử lý.\n"
            "- **Live Chat cán bộ tư vấn:** Bấm nút bên dưới để hỏi trực tiếp về chỉ tiêu và điểm chuẩn mới nhất "
            "(hiện dữ liệu chỉ tiêu/điểm chuẩn riêng chưa có bản PDF xác minh trong kho tra cứu tự động).\n\n"
            "Ngoài ra, bạn có thể hỏi ngay các quy định chính thức đã xác minh như **miễn, giảm học phí**, "
            "**học bổng khuyến khích học tập** hoặc **chuẩn đầu ra**."
        )

    # 5. "miễn giảm học phí" chung (S06) — không để QA hẹp con thương binh chiếm trả lời duy nhất
    if core_phrase in ("mien giam hoc phi", "mien hoc phi", "giam hoc phi") and not any(
        k in kd for k in _TU_KHOA_DOI_TUONG_MGHP_HEP
    ):
        return (
            "Chính sách **miễn, giảm học phí và hỗ trợ chi phí học tập** đối với sinh viên UTT hiện thực hiện theo "
            "**Nghị định 238/2025/NĐ-CP** và **Quyết định 2754/QĐ-ĐHCNGTVT**, gồm các nhóm chính:\n\n"
            "- **Miễn 100% học phí:** Người có công với cách mạng và thân nhân (như con thương binh, bệnh binh, liệt sĩ...), "
            "sinh viên khuyết tật, sinh viên mồ côi cả cha lẫn mẹ không nơi nương tựa, sinh viên dân tộc thiểu số thuộc hộ nghèo/cận nghèo "
            "hoặc dân tộc thiểu số rất ít người ở vùng khó khăn (theo quy định từng điều khoản).\n"
            "- **Giảm 70% học phí:** Sinh viên dân tộc thiểu số ở thôn/bản đặc biệt khó khăn, xã khu vực III vùng dân tộc và miền núi, "
            "xã đặc biệt khó khăn vùng bãi ngang ven biển và hải đảo.\n"
            "- **Giảm 50% học phí:** Sinh viên là con cán bộ, công chức, viên chức, công nhân mà cha hoặc mẹ bị tai nạn lao động "
            "hoặc mắc bệnh nghề nghiệp được hưởng trợ cấp thường xuyên.\n"
            "- **Hỗ trợ chi phí học tập:** Sinh viên dân tộc thiểu số thuộc hộ nghèo hoặc hộ cận nghèo.\n\n"
            "Bạn đang quan tâm cụ thể đến **nhóm đối tượng nào** (ví dụ: *con thương binh/bệnh binh*, *hộ nghèo/cận nghèo*, *khuyết tật*...) "
            "hay **hồ sơ, thủ tục nộp miễn giảm học phí** để mình tra đúng điều khoản chi tiết nhé?"
        )

    return None


def chan_cau_hoi_thanh_toan_chua_xac_minh(db, cau_hoi: str, index, allowed) -> str | None:
    """Chặn sớm câu hỏi cách thanh toán/chuyển khoản/đăng nhập cổng đóng tiền khi chưa có văn bản hướng dẫn xác minh."""
    kd = _kd(chuan_hoa_cau_hoi(cau_hoi))
    if not kd:
        return None
    if any(k in kd for k in _TU_KHOA_BAO_MAT_NOI_BO):
        return None
    if any(k in kd for k in _TU_KHOA_XU_LY_NO_HOC_PHI):
        return None

    la_cau_thanh_toan = (
        any(k in kd for k in _TU_KHOA_THANH_TOAN)
        or (
            ("cong sinh vien" in kd or "portal" in kd or "dang nhap" in kd)
            and any(k in kd for k in ("dong tien", "nop tien", "hoc phi", "thanh toan"))
        )
        or (
            "ngan hang" in kd
            and any(k in kd for k in ("hoc phi", "nop", "dong", "thanh toan", "chuyen"))
        )
    )
    if not la_cau_thanh_toan:
        return None
    if co_tai_lieu_d8_huong_dan_thanh_toan(db, index, allowed):
        return None

    return (
        "Hiện tại kho văn bản xác minh của hệ thống chưa có văn bản hướng dẫn chính thức về "
        "**kênh thanh toán, số tài khoản chuyển khoản hoặc cách đăng nhập Cổng sinh viên để đóng học phí**.\n\n"
        "Để tránh sai sót khi nộp tiền, bạn vui lòng xem hướng dẫn trực tiếp trên **Cổng thông tin sinh viên UTT**, "
        "liên hệ **Phòng Tài chính – Kế toán**, hoặc bấm **Liên hệ Cán bộ tư vấn (Live Chat)** bên dưới để được hỗ trợ chính xác nhé."
    )


def lay_qa_hep_can_loai_tru(db, cau_hoi: str) -> set:
    """Loại trừ QA hẹp (con thương binh/bệnh binh) khi người dùng hỏi miễn giảm học phí nói chung."""
    if not la_hoi_mien_giam_hoc_phi_chung(cau_hoi):
        return set()
    rows = kho.rows(
        db,
        """SELECT ma_qa FROM public.kho_hoi_dap
           WHERE trang_thai_hieu_luc='CON_HIEU_LUC'
             AND trang_thai_xac_minh='DA_XAC_MINH'
             AND (lower(cau_hoi) LIKE '%thương binh%' OR lower(cau_hoi) LIKE '%bệnh binh%')""",
    ).all()
    return {r["ma_qa"] for r in rows}


def _co_dau_tieng_viet(word: str) -> bool:
    return bo_dau_tieng_viet(word) != word


def _khop_tu_co_dau(word: str, evidence_nfc: str) -> bool:
    return bool(re.search(rf"(?<!\w){re.escape(word)}(?!\w)", evidence_nfc))


def _cac_bien_the_chinh_ta(word: str) -> list[str]:
    pairs = (
        ("kì", "kỳ"),
        ("kí", "ký"),
        ("lí", "lý"),
        ("mĩ", "mỹ"),
        ("hoà", "hòa"),
        ("hoá", "hóa"),
        ("khoá", "khóa"),
        ("thoả", "thỏa"),
        ("toà", "tòa"),
        ("uỷ", "ủy"),
    )
    variants = [word]
    for a, b in pairs:
        if a in word:
            variants.append(word.replace(a, b))
        if b in word:
            variants.append(word.replace(b, a))
    return variants


def hau_kiem_khop_co_dau(db, cau_hoi: str, out) -> bool:
    """Hậu kiểm có dấu & bigram cho câu ngắn 1-2 cụm nội dung để chặn lỗi không dấu (thanh↔thành, toán↔toàn)."""
    if out.co_trang_thai != "DA_TRA_LOI" or not out.danh_sach_trich_dan:
        return True
    q_nfc = _nfc_lower(cau_hoi)
    all_words = re.findall(r"[a-zA-ZÀ-ỹ0-9]+", q_nfc)
    if not all_words or len(all_words) > 6:
        return True
    # Chỉ áp dụng khi câu hỏi thực sự có dấu tiếng Việt.
    if not any(_co_dau_tieng_viet(w) for w in all_words):
        return True

    content_words = [w for w in all_words if w not in _TU_DUNG_CO_DAU and len(w) >= 2]
    accented_content = [w for w in content_words if _co_dau_tieng_viet(w)]
    if not content_words or len(content_words) > 3 or not accented_content:
        return True

    parts = [out.noi_dung_cau_tra_loi or ""]
    chunk_ids = [ref.ma_doan for ref in out.danh_sach_trich_dan if ref.ma_doan]
    for ref in out.danh_sach_trich_dan:
        parts.append(ref.ten_tai_lieu or "")
        parts.append(ref.doan_trich_yeu or "")
    if chunk_ids:
        for row in kho.rows(
            db,
            "SELECT noi_dung FROM public.doan_tai_lieu WHERE ma_doan = ANY(:ids)",
            ids=chunk_ids,
        ):
            parts.append(row["noi_dung"] or "")
    evidence_nfc = _nfc_lower(" ".join(parts))

    # Nếu câu ngắn dùng viết tắt/đồng nghĩa chuẩn của D6 (vd: "đuổi học", "đkhp", "thi cuối kỳ", "kì thi"),
    # đối chiếu theo bản đã chuẩn hóa cùng từ điển của D6 để không chặn nhầm kết quả hợp lệ.
    q_exp_nfc = _nfc_lower(chuan_hoa_cau_hoi(cau_hoi))
    if q_exp_nfc != q_nfc:
        exp_words = [
            w
            for w in re.findall(r"[a-zA-ZÀ-ỹ0-9]+", q_exp_nfc)
            if w not in _TU_DUNG_CO_DAU and len(w) >= 2 and _co_dau_tieng_viet(w)
        ]
        if exp_words and all(
            any(_khop_tu_co_dau(v, evidence_nfc) for v in _cac_bien_the_chinh_ta(w))
            for w in exp_words
        ):
            return True

    # Mở rộng một số từ viết tắt phổ biến trước khi kiểm tra từ có dấu.
    alias = {
        "cntt": "công nghệ thông tin",
        "mghp": "miễn giảm học phí",
        "hbkkht": "học bổng khuyến khích học tập",
    }
    for w in accented_content:
        target = alias.get(w, w)
        if not any(_khop_tu_co_dau(v, evidence_nfc) for v in _cac_bien_the_chinh_ta(target)):
            return False

    # Với cụm 2 từ liên tiếp trong câu ngắn (vd: "thanh toán"), bắt buộc khớp nguyên cụm có dấu.
    if len(content_words) == 2:
        bigram = f"{content_words[0]} {content_words[1]}"
        if bigram in q_nfc and not any(
            _khop_tu_co_dau(v, evidence_nfc) for v in _cac_bien_the_chinh_ta(bigram)
        ):
            return False

    return True


def _la_trich_dan_tuyen_sinh(ref) -> bool:
    info = _kd(f"{ref.so_hieu_tai_lieu or ''} {ref.ten_tai_lieu or ''}")
    return any(
        k in info
        for k in ("tuyen sinh", "xet tuyen", "hdts", "01/da", "312/tb", "diem chuan", "chi tieu")
    )


def chuan_hoa_tieu_de_fallback_thi_sinh(db, out):
    """Bỏ tiêu đề tuyển sinh sai chủ đề khi vai trò THI_SINH fallback sang tài liệu quy chế khác."""
    if out.co_trang_thai != "DA_TRA_LOI" or not out.danh_sach_trich_dan:
        return out
    body = out.noi_dung_cau_tra_loi or ""
    if not body.startswith(TIEU_DE_TUYEN_SINH_D6):
        return out
    if any(_la_trich_dan_tuyen_sinh(ref) for ref in out.danh_sach_trich_dan):
        return out
    updated = TIEU_DE_TRUNG_TINH_D6 + body[len(TIEU_DE_TUYEN_SINH_D6) :]
    out.noi_dung_cau_tra_loi = updated
    kho.rows(
        db,
        "UPDATE public.tin_nhan SET noi_dung=:body WHERE ma_tin_nhan=:m AND vai_tro='tro_ly'",
        body=updated,
        m=out.ma_tin_nhan,
    )
    return out
