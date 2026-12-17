"""G15. Dedicated, fail-closed route for the K76 distance-learning regulation."""
import hashlib
import json
import re
import unicodedata
import uuid

from ung_dung.tao_cau_tra_loi.xac_minh_tep_goc import xac_minh_tep_goc_theo_phien_ban

DOC = "8b7dccf5-5681-4ea7-9f60-f1342eea260a"
OLD = "2f3e8047-ea3e-46f8-86ef-998a93d9d1d0"
SUMMARY = "0e113717-2b9f-451f-a316-dd115be41d8d"
QA = "be49ddae-1f5d-41cf-a817-ecaf1f50b302"
NUMBER = "1545/QĐ-ĐHCNGTVT"
VERSION = "2025.03.12"
PATH = "du_lieu/QUYET_DINH_1545_QD_DHCNGTVT.pdf"
PDF_SHA = "67836d384c2ba8fc1f767cc0459ae5dffaa2e83af9b769ae0bfaae807ccbd174"
ROWS_SHA = "5bcee61e5118824160f06360203031eb2959b4d76a1f8bd4d5c7c092970a39c9"
ANSWER_SHA = "9ff90ab148b875f6c023c88c1fa7a6527722d31a5377732ada5e30f0aaf0d995"
GENERAL = ("QD", "D4-4", "D13-1", "D28-5")


def uid(ref):
    return str(uuid.uuid5(uuid.UUID(DOC), VERSION + "/" + ref))


PB = uid("version")


def physical(info):
    return all(info.get(k) == v for k, v in dict(
        hop_le=True, nguon_xac_minh="DB_PHYSICAL", phien_ban_id=PB,
        ma_tep=uid("file"), duong_dan_luu=PATH, ma_bam_sha256=PDF_SHA,
        kich_thuoc_bytes=486944, so_hieu=NUMBER,
    ).items())


def verify_rows(rows, info):
    if len(rows) != 100 or not physical(info):
        return False
    data = []
    for r in rows:
        if (str(r["tai_lieu_id"]) != DOC or str(r["phien_ban_id"]) != PB
                or r["nhan_phien_ban"] != VERSION or r["so_hieu"] != NUMBER
                or r["trang_thai_hieu_luc"] != "DA_XAC_MINH_HIEU_LUC"
                or r["pham_vi_truy_cap"] != "CONG_KHAI" or r["la_thu_nghiem"]
                or r["trang_thai_xac_minh"] != "DA_XAC_MINH"):
            return False
        data.append([str(r["ma_doan"]), r["thu_tu_doan"], r["so_trang"],
                     r["raw_page_text"], r["duong_dan_tieu_de"]])
    raw = json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode()
    return hashlib.sha256(raw).hexdigest() == ROWS_SHA


def norm(text):
    text = unicodedata.normalize("NFD", text.lower().replace("đ", "d"))
    return " ".join(re.findall("[a-z0-9]+", "".join(c for c in text if not unicodedata.combining(c))))


def route(question):
    """None delegates to the base index, () refuses, a tuple selects approved evidence."""
    from ung_dung.tien_ich.phan_dinh_khoa import phan_loai_pham_vi_tu_xa
    s = norm(question)
    if not re.search(r"\b(dttx|tu xa|1545)\b", s):
        return None
    if phan_loai_pham_vi_tu_xa(question) == "CHUYEN_SANG_TU_XA" and "1545" not in s:
        return None
    if not re.search(r"\b(dttx|(?:he|dao tao|hoc|chuong trinh) tu xa)\b", s) and not (
            "1545" in s and re.search(r"\b(quy che|qd|quyet dinh|dieu)\b", s)):
        return ()
    if re.search(r"\b(nganh|tuyen sinh|xet tuyen|trung tuyen|dang ky du tuyen|chi tieu|diem chuan|hoc phi|hoc bong|mien giam|chuan dau ra|ielts|chinh quy|so sanh|1710|368|4030|2754|238|6868|6500|diem thuong|khoan e|sua loi)\b", s):
        return ()
    cohorts = [int(x) for x in re.findall(r"\b(?:k(?:hoa)?\s*|msv\s*|ma (?:sv|sinh vien)\s*|(?=\d{2}[a-z]{1,8}\d))([1-9]\d)(?=\b|[a-z]{1,8}\d)", s)]
    if any(x < 76 for x in cohorts) or re.search(r"\b(truoc|den) (?:k|khoa )?76\b", s):
        return ()
    if re.search(r"\b(buoc thoi hoc|qua han|tot nghiep|bao luu|thi online|thi truc tuyen|tien hoc|hoc bong|dieu kien nhap hoc|du dieu kien|thoi khoa bieu)\b", s):
        return ()
    intents = [
        ("D5-5", r"thoi gian.*toi da|toi da.*(?:bao lau|nam)|\bhan toi da"),
        ("D12-2", r"dang ky.*(?:hoc phan|tin chi)|tin chi.*dang ky"),
        ("D18-1", r"canh bao"),
        ("D16-2", r"(?:ly thuyet|thuc hanh|thi nghiem|ket hop).*(?:du thi|cam thi|tham du|vang|di thi)|(?:du thi|cam thi|tham du|vang|di thi).*(?:ly thuyet|thuc hanh|thi nghiem|ket hop)"),
    ]
    found = [ref for ref, pattern in intents if re.search(pattern, s)]
    if found:
        return ("QD", found[0]) if cohorts and len(found) == 1 else ()
    if re.search(r"\b(thi|diem|vang|dang ky|tin chi|hoc phan|thoi gian|nghi hoc|bao nhieu|thoi han|thu tuc|ho so|lich|phan tram|dieu \d+|khoan|ngay nao)\b", s):
        return ()
    if re.search(r"quy che|quyet dinh|phuong thuc|dai hoc tu xa|chuong trinh.*tu xa|co (?:he )?(?:dao tao tu xa|dttx)|^dttx$", s):
        return GENERAL
    return ()


def safe_answer(answer):
    s = norm(answer)
    return not re.search(
        r"\b70\b.{0,45}(?:online|truc tuyen)|(?:online|truc tuyen).{0,45}\b70\b"
        r"|\b40\b.{0,60}\b60\b|\bthi\b.{0,35}(?:online|truc tuyen)|quan tri kinh doanh|xay dung cau duong", s)


def answer(db, manager, question, refs, acl):
    """Use only pinned excerpts. Never fall through to regular-training QA."""
    from ung_dung.mo_hinh.csdl import KhoHoiDap, HoiDapNguon
    from ung_dung.tao_cau_tra_loi.bo_danh_gia_can_cu import BoDanhGiaCanCu
    from ung_dung.tao_cau_tra_loi.ung_vien_rag import chuan_hoa_ung_vien_qa
    branch = getattr(manager, "bm25_1545", None)
    if not refs or refs != route(question) or "CONG_KHAI" not in acl or not branch:
        return None
    info = xac_minh_tep_goc_theo_phien_ban(db, PB, so_hieu=NUMBER)
    if not verify_rows(branch.danh_sach_doan, info):
        return None
    ranked = branch.tim_kiem(question, top_k=100)
    by_id = {str(r["ma_doan"]): r for r in ranked}
    # Deterministic article lookup also supplies the applicability clause on every route.
    for row in branch.danh_sach_doan:
        by_id.setdefault(str(row["ma_doan"]), row)
    items = [dict(by_id[uid(ref)], noi_dung=by_id[uid(ref)]["raw_page_text"]) for ref in refs]
    evidence = "\n\n".join(x["noi_dung"] for x in items)
    if refs == GENERAL:
        qa = db.get(KhoHoiDap, uuid.UUID(QA))
        if (not qa or qa.la_thu_nghiem or qa.pham_vi_truy_cap != "CONG_KHAI"
                or qa.trang_thai_hieu_luc != "CON_HIEU_LUC" or qa.trang_thai_xac_minh != "DA_XAC_MINH"
                or hashlib.sha256(qa.cau_tra_loi.encode()).hexdigest() != ANSWER_SHA):
            return None
        links = db.query(HoiDapNguon).filter_by(qa_id=qa.ma_qa).all()
        if len(links) != 4 or {(str(x.tai_lieu_id), str(x.phien_ban_id), str(x.doan_id)) for x in links} != {
                (DOC, PB, uid(ref)) for ref in GENERAL}:
            return None
        text = qa.cau_tra_loi
        candidate = chuan_hoa_ung_vien_qa(dict(
            items[0], ma_qa=QA, cau_hoi=qa.cau_hoi, cau_tra_loi=text,
            ten_van_ban=items[0]["ten_tai_lieu"], doan_id=uid("QD"), diem_khop=1,
            danh_sach_doan_nguon=items, noi_dung_nguon_thuc_te=evidence,
            trang_thai_hieu_luc=qa.trang_thai_hieu_luc))
        candidate["_g15_rows"] = (branch.danh_sach_doan, info)
        if not BoDanhGiaCanCu.kiem_tra_ung_vien_qa(question, candidate, acl)[0]:
            return None
    else:
        text = f"{NUMBER} (đào tạo từ xa từ K76 về sau) — {items[1]['dieu_khoan']}\n{items[1]['noi_dung']}"
    if not safe_answer(text):
        return None
    return text, items
