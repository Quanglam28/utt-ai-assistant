"""Bọc tuyến câu hỏi. Commit nội bộ của D6/D7 chỉ kết thúc savepoint."""

import math
import re
import unicodedata
from datetime import datetime, timezone
from uuid import uuid4

from fastapi import Depends, HTTPException
from sqlalchemy import event
from sqlalchemy.orm import Session, with_loader_criteria
from ung_dung.api.v1 import dieu_tuyen as _dieu_tuyen
from ung_dung.api.v1.dieu_tuyen import xu_ly_cau_hoi_sinh_vien
from ung_dung.cau_hinh.cai_dat import lay_cau_hinh
from ung_dung.co_so_du_lieu.ket_noi import lay_phien_csdl
from ung_dung.luoc_do.khuon_mau import CauHoiD8, PhanHoiD8, ThongTinTrichDan
from ung_dung.mo_hinh.csdl import KhoHoiDap, PhienHoiThoai, TinNhan
from ung_dung.tao_cau_tra_loi.bo_danh_gia_can_cu import (
    MAU_BAC_HOC_KHONG_PHU_HOP,
    MAU_CAN_THIEP_HOAC_XIN_PHEP_GIAN_LAN,
    MAU_HANH_DONG_DAI_HOC,
    MAU_HOI_CHE_TAI_KY_LUAT,
    MAU_TIEN_DE_GIA_MAO,
    BoDanhGiaCanCu,
)
from ung_dung.tao_cau_tra_loi.ung_vien_rag import chuan_hoa_ung_vien_qa
from ung_dung.tien_ich import guard_1545
from ung_dung.tien_ich.bao_mat import (
    lay_nguoi_dung_hien_tai_tuy_chon,
    xac_dinh_quyen_truy_cap_tai_lieu,
)
from ung_dung.tien_ich.phan_dinh_khoa import nhan_dien_khoa_tuyen_sinh
from ung_dung.tien_ich.tu_dien import chuan_hoa_cau_hoi
from ung_dung.tim_kiem.bo_tim_kiem import bo_dau_tieng_viet

from . import ai_nghiep_vu, chi_muc, hoi_thoai, kho, nguon_chat, tep

_NFC_FILLER = {
    "là", "và", "hoặc", "hay", "của", "với", "về", "tại", "ở", "từ", "đến", "để",
    "thì", "mà", "nếu", "vì", "do", "nên", "nhưng", "vậy", "thế", "nào", "sao",
    "gì", "đâu", "khi", "những", "các", "nhé", "nha", "ạ", "ơi", "em", "ad",
    "cho", "hỏi", "xin", "muốn", "biết", "được", "bị", "theo", "gồm", "hiện", "nay", "utt",
}
_D8_STOP = {
    "em", "ad", "oi", "nhieu", "nhung", "cac", "cua", "voi", "nhe", "nha", "vay", "gom", "neu",
    "cho", "hoi", "xin", "muon", "biet", "va", "hoac", "hay", "tu", "den", "trong",
    "nhu", "nao", "duoc", "theo", "hien", "nay", "khi", "gi", "utt",
}
_RBAC_STOP = _D8_STOP | {"noi", "bo", "a"}


def _trich_tu_khoa_cot_loi(q: str, extra_stop: set[str] | None = None) -> list[str]:
    s_clean = re.sub(
        r"\b(?:có thể|co the|như thế nào|nhu the nao|thế nào|the nao|là gì|la gi|bao nhiêu|bao nhieu|ở đâu|o dau|cho hỏi|cho hoi|xin hỏi|xin hoi|muốn biết|muon biet|đối với|doi voi|về việc|ve viec|theo quy định|theo qđ|theo tb)\b",
        " ",
        q.lower(),
    )
    s_clean = re.sub(r"^\s*(?:cách|cach|hướng dẫn|huong dan|làm sao để|lam sao de|làm sao|lam sao)\s+", " ", s_clean)
    nfc = unicodedata.normalize("NFC", s_clean)
    has_diacritics = bo_dau_tieng_viet(nfc) != nfc
    stop = _D8_STOP | (extra_stop or set())
    kept = []
    for w in re.findall(r"[a-zà-ỹ0-9]+", nfc):
        if has_diacritics and w in _NFC_FILLER:
            continue
        kept.append(bo_dau_tieng_viet(w))
    s_kd = " ".join(kept)
    if not extra_stop:
        s_kd = re.sub(
            r"\b(?:k|khoa)\s*\d\d\b|\bhe\s+(?:chinh\s+quy|tu\s+xa|vua\s+lam\s+vua\s+hoc|vlvh|lien\s+thong)\b|\b(?:he|chinh\s+quy)\b",
            " ",
            s_kd,
        )
    return [t for t in re.findall(r"[a-z0-9]+", s_kd) if len(t) >= 2 and t not in stop]
_THONG_BAO_TU_CHOI_RBAC = (
    "Thông tin này thuộc phạm vi tài liệu nghiệp vụ nội bộ của Nhà trường. "
    "Theo quy định phân quyền bảo mật, nội dung này chỉ cung cấp cho Cán bộ quản lý / Cán bộ đào tạo "
    "có thẩm quyền sau khi xác thực danh tính."
)


def respond(db, req, hit=None, summary=None, *, source_reply=None, custom_reply=None):
    target = req.doi_tuong or "KHAC"
    session = (
        db.query(PhienHoiThoai).filter_by(khoa_phien=req.khoa_phien).first()
        if req.khoa_phien
        else None
    )
    if not session:
        session = PhienHoiThoai(khoa_phien="phien_" + uuid4().hex, doi_tuong=target)
        db.add(session)
        db.flush()
    else:
        session.doi_tuong = target
    common = dict(phien_id=session.ma_phien, doi_tuong_nguoi_dung=target)
    db.add(TinNhan(**common, vai_tro="nguoi_dung", noi_dung=req.cau_hoi))
    db.flush()
    refs, extra = [], {}
    intent_tag = None
    if custom_reply:
        body, status, intent_tag = custom_reply
        if intent_tag is not None:
            extra["nguon_sinh_tra_loi"] = intent_tag
    elif source_reply:
        body, status = source_reply, "DA_TRA_LOI"
        intent_tag = "XEM_NGUON"
        extra["nguon_sinh_tra_loi"] = "XEM_NGUON"
    elif hit:
        coverage, _, doc, chunk = hit
        body, status = summary or chunk["noi_dung"], "DA_TRA_LOI"
        if summary == ai_nghiep_vu.INSUFFICIENT:
            status = "THIEU_CAN_CU"
    else:
        status = "THIEU_CAN_CU"
        body = "Chưa đủ căn cứ áp dụng. Bạn vui lòng nêu rõ khóa, hệ đào tạo và điều khoản cần hỏi."
    msg = TinNhan(
        **common,
        vai_tro="tro_ly",
        noi_dung=body,
        co_trang_thai=status,
        y_dinh_truy_van=intent_tag,
        thoi_gian_tao=datetime.now(timezone.utc),
    )
    db.add(msg)
    db.flush()
    if hit:
        key = kho.rows(
            db,
            """INSERT INTO d8.trich_dan_tin_nhan
            (tin_nhan_id,doan_id,phien_ban_id,doan_trich_yeu,so_trang)
            VALUES(:msg,:chunk,:doc,:body,:page) RETURNING id""",
            msg=msg.ma_tin_nhan,
            chunk=chunk["id"],
            doc=doc["id"],
            body=chunk["noi_dung"],
            page=chunk["so_trang"],
        ).one()["id"]
        refs.append(
            ThongTinTrichDan(
                ma_trich_dan=key,
                ma_doan=chunk["id"],
                ten_tai_lieu=doc["tieu_de"],
                so_hieu_tai_lieu=doc["so_hieu"],
                nhan_phien_ban=str(doc["nhan_phien_ban"]),
                so_trang=chunk["so_trang"],
                doan_trich_yeu=chunk["noi_dung"],
                diem_tin_cay=coverage,
                thu_tu_uu_tien=1,
                da_xac_minh_tep_goc=True,
                nhan_xac_minh_nguon="PDF gốc D8 đã xác minh SHA-256",
            )
        )
        extra.update(
            phien_ban_d8_id=doc["id"],
            sha256_d8=doc["sha256"],
            loai_nguon_tra_loi="QUY_CHE_PDF",
            nguon_sinh_tra_loi="D8_AI_CHAT"
            if summary and status == "DA_TRA_LOI"
            else "D8_TRICH_DOAN_GOC",
        )
    out = PhanHoiD8(
        ma_tin_nhan=msg.ma_tin_nhan,
        khoa_phien=session.khoa_phien,
        doi_tuong=target,
        noi_dung_cau_hoi=req.cau_hoi,
        noi_dung_cau_tra_loi=body,
        co_trang_thai=status,
        danh_sach_trich_dan=refs,
        chat_nguon_gon=bool(custom_reply) or ai_nghiep_vu.chat_enabled(),
        thoi_gian_xu_ly_ms=0,
        thoi_gian_tao=datetime.now(timezone.utc),
        **extra,
    )
    db.commit()
    return out


def exclusions(db, rules, ctx):
    docs, chunks, qa, proposals = set(), set(), set(), set()
    for doc in rules:
        if ctx.applies(doc) is False:
            continue
        for link in kho.rows(db, "SELECT * FROM d8.tac_dong_qa WHERE dot_id=:id", id=doc["dot_id"]):
            if link["trang_thai"] == "CHO_RA_SOAT":
                (qa if link["qa_id"] else proposals).add(link["qa_id"] or link["de_xuat_id"])
        key = doc["phien_ban_d6_id"]
        if not key:
            continue
        old = kho.previous(db, key)
        docs.add(old["so_hieu"])
        for c in kho.rows(db, "SELECT * FROM public.doan_tai_lieu WHERE phien_ban_id=:id", id=key):
            clause = kho.article(c["duong_dan_tieu_de"]) or kho.article(c["noi_dung"])
            if doc["loai"] != kho.PART or not clause or clause == kho.article(doc["dieu_khoan"]):
                chunks.add(c["ma_doan"])
        if kho.has_d7(db):
            proposals.update(
                r["de_xuat_id"]
                for r in kho.rows(
                    db,
                    """SELECT de_xuat_id FROM
                public.de_xuat_hoi_dap_nguon WHERE phien_ban_id=:id""",
                    id=key,
                )
            )
    return docs, chunks, qa, proposals


def wrong_scope(ctx, doc, chunk):
    # Một số PDF cũ chỉ ghi khóa trong tiêu đề hoặc thân bài, thiếu phạm vi có cấu trúc.
    if doc["khoa_tu"] or doc["khoa_den"]:
        return False
    cohorts = {
        int(n)
        for n in re.findall(
            r"\b(?:k|khóa|khoá|khoa)\s*(\d{2})\b", doc["tieu_de"] + " " + chunk["noi_dung"], re.I
        )
    }
    return bool(cohorts and ctx.year and ctx.year not in cohorts)


def legacy_answer(db, req, out, allowed):
    """Ràng buộc QA không có trích dẫn PDF với đúng tin nhắn đã lưu."""
    result = PhanHoiD8(**out.model_dump(), chat_nguon_gon=True)
    if out.co_trang_thai != "DA_TRA_LOI":
        return result
    info = result.thong_tin_xac_nhan_can_bo
    tag = None
    if info:
        tag = f"d7:{info.ma_de_xuat}"
    else:
        # QA khớp nguyên đáp án và câu hỏi hoặc liên kết đúng đoạn đã trả.
        matches = kho.rows(
            db,
            """SELECT q.ma_qa FROM public.kho_hoi_dap q
          WHERE q.cau_tra_loi=:answer AND (lower(q.cau_hoi)=lower(:question) OR EXISTS (
            SELECT 1 FROM public.hoi_dap_nguon h JOIN public.trich_dan_tin_nhan r ON r.doan_id=h.doan_id
            WHERE h.qa_id=q.ma_qa AND r.tin_nhan_id=:m))
          ORDER BY (lower(q.cau_hoi)=lower(:question)) DESC,q.ma_qa LIMIT 2""",
            answer=out.noi_dung_cau_tra_loi,
            question=req.cau_hoi,
            m=out.ma_tin_nhan,
        ).all()
        if len(matches) == 1:
            tag = f"qa:{matches[0]['ma_qa']}"
    refs = nguon_chat.legacy_refs(db, out.ma_tin_nhan, tag, allowed)
    if not refs:
        return result
    summary = ai_nghiep_vu.edit_legacy(req.cau_hoi, refs)
    if summary == ai_nghiep_vu.INSUFFICIENT:
        result.co_trang_thai = "THIEU_CAN_CU"
        result.noi_dung_cau_tra_loi = hoi_thoai.THONG_BAO_CHUA_CO_CAN_CU_TRUC_TIEP
        result.danh_sach_trich_dan = []
        result.nguon_sinh_tra_loi = None
        return result
    if summary:
        result.noi_dung_cau_tra_loi = summary
        result.nguon_sinh_tra_loi = "D7_AI_CHAT" if info else "D6_AI_CHAT"
    if tag or result.nguon_sinh_tra_loi:
        kho.rows(
            db,
            """UPDATE public.tin_nhan SET noi_dung=:body,
                  y_dinh_truy_van=coalesce(:tag,y_dinh_truy_van)
                  WHERE ma_tin_nhan=:m AND vai_tro='tro_ly'""",
            body=result.noi_dung_cau_tra_loi,
            tag=tag,
            m=out.ma_tin_nhan,
        )
    return result


def _restore_original_question(db, out, original_q: str, expanded_q: str):
    if original_q == expanded_q:
        return out
    kho.rows(
        db,
        """UPDATE public.tin_nhan
           SET noi_dung = :orig
           WHERE ma_tin_nhan = (
             SELECT m.ma_tin_nhan
             FROM public.tin_nhan m
             JOIN public.phien_hoi_thoai s ON s.ma_phien = m.phien_id
             WHERE s.khoa_phien = :session
               AND m.vai_tro = 'nguoi_dung'
               AND m.noi_dung = :expanded
             ORDER BY m.thoi_gian_tao DESC, m.ma_tin_nhan DESC
             LIMIT 1
           )""",
        orig=original_q,
        session=out.khoa_phien,
        expanded=expanded_q,
    )
    out.noi_dung_cau_hoi = original_q
    return out


def _doc_base_nums(so_hieu: str | None) -> set[str]:
    if not so_hieu:
        return set()
    nums = set()
    for part in re.findall(r"\b(\d{3,4})\b", so_hieu):
        if not (2000 <= int(part) <= 2099):
            nums.add(part)
    return nums


def _d6_doc_numbers(db: Session) -> set[str]:
    nums = set()
    for row in kho.rows(db, "SELECT DISTINCT so_hieu FROM public.tai_lieu WHERE NOT da_xoa"):
        nums.update(_doc_base_nums(row["so_hieu"]))
    return nums


def _matches_internal_rbac(db: Session, index, effective_q: str, ctx, allowed) -> bool:
    if "NOI_BO_CAN_BO" in allowed:
        return False
    q_kd = " ".join(re.findall(r"[a-z0-9/]+", bo_dau_tieng_viet(effective_q.lower())))
    q_no_year = re.sub(r"\b\d{1,4}/20\d{2}\b", " ", q_kd)
    q_toks = _trich_tu_khoa_cot_loi(effective_q, _RBAC_STOP)
    q_tok_set = set(q_toks)
    q_bgs = [f"{q_toks[i]} {q_toks[i + 1]}" for i in range(len(q_toks) - 1)]

    # 1. Tín hiệu động từ tài liệu D8 nội bộ (nếu có) trước khi lọc quyền
    if index and any(d["pham_vi_truy_cap"] not in allowed for d in index.docs.values()):
        all_scopes = list(dict.fromkeys([*allowed, "NOI_BO_CAN_BO", "NOI_BO_GIANG_VIEN"]))
        hit_all, _ = index.find(effective_q, ctx, all_scopes)
        if hit_all and hit_all[2]["pham_vi_truy_cap"] not in allowed:
            return True

    # 2. Tín hiệu động từ tài liệu & Q&A ngoài phạm vi được phép trong DB (public)
    all_docs = list(
        kho.rows(
            db,
            """SELECT ma_tai_lieu, so_hieu, tieu_de, pham_vi_truy_cap
               FROM public.tai_lieu
               WHERE NOT da_xoa""",
        )
    )
    allowed_set = set(allowed)
    restricted_meta = [r for r in all_docs if r["pham_vi_truy_cap"] not in allowed_set]
    internal_qas_all = list(
        kho.rows(
            db,
            """SELECT q.pham_vi_truy_cap, q.cau_hoi, b.cau_hoi_bien_the
               FROM public.kho_hoi_dap q
               LEFT JOIN public.bien_the_cau_hoi b ON b.qa_id = q.ma_qa""",
        )
    )
    internal_qas = [r for r in internal_qas_all if r["pham_vi_truy_cap"] not in allowed_set]
    if not restricted_meta and not internal_qas:
        return False

    internal_docs = []
    if restricted_meta:
        restricted_ids = [r["ma_tai_lieu"] for r in restricted_meta]
        chunk_by_doc: dict = {}
        for row in kho.rows(
            db,
            """SELECT p.tai_lieu_id, d.noi_dung
               FROM public.phien_ban_tai_lieu p
               JOIN public.doan_tai_lieu d ON d.phien_ban_id = p.ma_phien_ban
               WHERE p.tai_lieu_id = ANY(:ids)""",
            ids=restricted_ids,
        ):
            chunk_by_doc.setdefault(row["tai_lieu_id"], []).append(row["noi_dung"] or "")
        for r in restricted_meta:
            bodies = chunk_by_doc.get(r["ma_tai_lieu"]) or [""]
            for body in bodies:
                internal_docs.append(
                    {"so_hieu": r["so_hieu"], "tieu_de": r["tieu_de"], "noi_dung": body}
                )

    internal_nums = set()
    public_nums = {
        n
        for row in all_docs
        if row["pham_vi_truy_cap"] in allowed_set
        for n in _doc_base_nums(row["so_hieu"])
    } | {
        n
        for d in (index.docs.values() if index else ())
        if d["pham_vi_truy_cap"] in allowed_set
        for n in _doc_base_nums(d.get("so_hieu"))
    }
    for row in internal_docs:
        internal_nums.update(_doc_base_nums(row["so_hieu"]))
        sh_kd = bo_dau_tieng_viet((row["so_hieu"] or "").lower())
        if sh_kd and sh_kd in q_kd:
            return True
    if any(re.search(rf"\b{re.escape(n)}\b", q_no_year) for n in internal_nums):
        return True

    # Nếu câu hỏi nêu đích danh một số hiệu được phép truy cập (vd 4696) thì không chặn nhầm theo từ khóa chung
    if any(re.search(rf"\b{re.escape(n)}\b", q_no_year) for n in public_nums - internal_nums):
        return False
    if len(q_toks) >= 2:
        for row in internal_qas:
            for txt in (row["cau_hoi"], row["cau_hoi_bien_the"]):
                if not txt:
                    continue
                qa_words = re.findall(r"[a-z0-9]+", bo_dau_tieng_viet(txt.lower()))
                qa_bgs = {f"{qa_words[i]} {qa_words[i + 1]}" for i in range(len(qa_words) - 1)}
                qa_toks = {t for t in qa_words if len(t) >= 2 and t not in _RBAC_STOP}
                if not qa_toks:
                    continue
                common = q_tok_set & qa_toks
                cov = len(common) / min(len(q_tok_set), len(qa_toks))
                bg_hit = (not q_bgs) or any(bg in qa_bgs for bg in q_bgs)
                if len(common) >= 3 and cov >= 0.60 and bg_hit:
                    return True

        public_title_bg = max(
            (
                sum(
                    1
                    for bg in q_bgs
                    if bg
                    in {
                        f"{tw[i]} {tw[i + 1]}"
                        for tw in [
                            re.findall(
                                r"[a-z0-9]+",
                                bo_dau_tieng_viet((d.get("tieu_de") or "").lower()),
                            )
                        ]
                        for i in range(len(tw) - 1)
                    }
                )
                for d in (index.docs.values() if index else ())
                if d["pham_vi_truy_cap"] in allowed
            ),
            default=0,
        )
        internal_title_bg = max(
            (
                sum(
                    1
                    for bg in q_bgs
                    if bg
                    in {
                        f"{tw[i]} {tw[i + 1]}"
                        for tw in [
                            re.findall(
                                r"[a-z0-9]+",
                                bo_dau_tieng_viet((r["tieu_de"] or "").lower()),
                            )
                        ]
                        for i in range(len(tw) - 1)
                    }
                )
                for r in internal_docs
            ),
            default=0,
        )
        if public_title_bg >= 2 and public_title_bg > internal_title_bg:
            return False

        for row in internal_docs:
            doc_words = re.findall(
                r"[a-z0-9]+",
                bo_dau_tieng_viet(f"{row['tieu_de'] or ''} {row['noi_dung'] or ''}".lower()),
            )
            doc_toks = set(doc_words)
            doc_bgs = {f"{doc_words[i]} {doc_words[i + 1]}" for i in range(len(doc_words) - 1)}
            common = q_tok_set & doc_toks
            bg_hits = sum(1 for bg in q_bgs if bg in doc_bgs)
            if len(common) >= 3 and (len(common) / len(q_tok_set)) >= 0.55 and bg_hits >= 2:
                return True
    return False


_INST_STOP = {
    "sinh", "vien", "truong", "nha", "utt", "dhcngtvt", "quy", "dinh", "che",
    "thong", "bao", "thu", "tuc", "ho", "so", "nam", "tai",
}


def _d8_hit_hop_le(db: Session, index, q: str, doc: dict, chunk: dict) -> bool:
    q_kd = bo_dau_tieng_viet(q.lower())
    sh = (doc.get("so_hieu") or "").upper()
    title_kd = bo_dau_tieng_viet((doc.get("tieu_de") or "").lower())
    chunk_no_url = re.sub(r"https?://[^\s/]+/[^\s)]+", " ", chunk.get("noi_dung", ""))
    ev_kd = " ".join(
        re.findall(
            r"[a-z0-9]+",
            bo_dau_tieng_viet(f"{doc.get('tieu_de', '')} {doc.get('so_hieu', '')} {chunk_no_url}".lower()),
        )
    )

    # 1. Lệch năm học (2024/2025 vs 2026, hoặc năm tương lai xa không có trong văn bản)
    q_no_doc = re.sub(r"\b\d{1,4}/20\d{2}\b", " ", q_kd)
    if ("2024" in q_no_doc or "2025" in q_no_doc) and "2026" not in q_no_doc:
        if "2026" in sh or "2026" in title_kd or "606/" in sh or "6627/" in sh:
            return False
    for yr in re.findall(r"\b(20(?:2[7-9]|3\d))\b", q_no_doc):
        if yr not in sh and yr not in ev_kd:
            return False

    # 2. Lệch số hiệu văn bản (đối chiếu động với DB + index)
    d8_nums = {n for d in index.docs.values() for n in _doc_base_nums(d.get("so_hieu"))}
    d6_only_nums = _d6_doc_numbers(db) - d8_nums
    cited_d8 = [n for n in d8_nums if re.search(rf"\b{re.escape(n)}\b", q_no_doc)]
    if cited_d8 and not any(n in sh for n in cited_d8):
        return False
    if not cited_d8 and any(re.search(rf"\b{re.escape(n)}\b", q_no_doc) for n in d6_only_nums):
        return False

    # 3. Lệch mã cơ sở / địa bàn (GTA / GTP / GTV, Thái Nguyên / Vĩnh Phúc / Phú Thọ / Hà Nội)
    for code in re.findall(r"\b(gt[a-z])\b", q_kd):
        if code.upper() not in sh and code not in ev_kd:
            return False
    if "thai nguyen" in q_kd and "thai nguyen" not in ev_kd:
        return False
    if "vinh phuc" in q_kd and "vinh phuc" not in ev_kd:
        return False
    if "phu tho" in q_kd and "phu tho" not in ev_kd:
        return False
    if "ha noi" in q_kd and "GTP" in sh and "ha noi" not in ev_kd:
        return False

    # 4. Chủ đề ngoài D8 hoặc không có trong đoạn trả về
    for anchor in (
        "ky tuc xa", "ktx", "thu vien", "gui xe", "ve xe", "cang tin", "com trua",
        "xe buyt", "tuyen dung", "thoi khoa bieu", "gio chuan", "nghien cuu sinh",
        "isi", "scopus", "e-office", "hoi dong truong", "thu khoa", "a khoa", "bao ve cong",
        "thuong binh", "benh binh", "dan toc thieu so", "ho ngheo",
    ):
        pat = rf"\b{re.escape(anchor)}\b"
        if re.search(pat, q_kd) and not re.search(pat, ev_kd):
            return False

    # 4b. Không để thông báo 6627/TB-ĐHCNGTVT (đóng học phí & xác nhận khối lượng học tập HK1 2026-2027)
    # cướp các câu hỏi quy trình/quy định chung về đăng ký học phần thuộc Điều 7 QĐ 1710.
    if "6627/" in sh:
        has_6627_marker = bool(
            re.search(
                r"\b(?:6627|khoi luong hoc tap|xac nhan khoi luong|dong hoc phi|nop hoc phi|"
                r"cam ket|nac\s*[12]|2026|2027|hk\s*1|hoc ki 1|hoc ky 1|k\s*76|khoa\s*76|"
                r"2 lan|hai lan|quoc phong|giao duc the chat|ky nang mem|lich|thoi han|han nop)\b",
                q_kd,
            )
        )
        if not has_6627_marker:
            return False

    # 5. Độ phủ từ đặc trưng + bigram/trigram liên tiếp (kèm kiểm tra cụm ngắn tránh trùng từ đơn/sai dấu)
    toks = _trich_tu_khoa_cot_loi(q)
    uniq_toks = list(dict.fromkeys(toks))
    if len(uniq_toks) >= 2:
        ev_words = ev_kd.split()
        ev_set = set(ev_words)
        ev_bgs = {f"{ev_words[i]} {ev_words[i + 1]}" for i in range(len(ev_words) - 1)}
        cov = sum(1 for t in uniq_toks if t in ev_set) / len(uniq_toks)
        bgs = list(dict.fromkeys(f"{toks[i]} {toks[i + 1]}" for i in range(len(toks) - 1)))
        bg_hits = sum(1 for bg in bgs if bg in ev_bgs)
        bg_cov = (bg_hits / len(bgs)) if bgs else 1.0
        title_matched = bool(cited_d8 and any(n in sh for n in cited_d8))
        subst_toks = [t for t in uniq_toks if t not in _INST_STOP]
        subst_bgs = list(
            dict.fromkeys(
                f"{toks[i]} {toks[i + 1]}"
                for i in range(len(toks) - 1)
                if toks[i] not in _INST_STOP and toks[i + 1] not in _INST_STOP
            )
        )
        if index and index.total_docs and len(subst_toks) >= 2:
            idf_w = {
                t: math.log((index.total_docs + 1.0) / (index.df_counts.get(t, 0) + 1.0)) + 1.0
                for t in subst_toks
            }
            idf_total = sum(idf_w.values()) or 1.0
            idf_cov = sum(idf_w[t] for t in subst_toks if t in ev_set) / idf_total
            min_idf_cov = 0.50 if title_matched else 0.64
            if len(subst_toks) >= 3 and idf_cov < min_idf_cov:
                return False
            oov_missing = sum(
                1 for t in subst_toks
                if t not in index.corpus_words and t not in ev_set and not t.isdigit()
            )
            if not title_matched and len(subst_toks) >= 4 and oov_missing >= 2:
                return False
        subst_bg_hits = sum(1 for bg in subst_bgs if bg in ev_bgs)
        if len(subst_toks) >= 3 and subst_bgs and subst_bg_hits == 0:
            return False
        if not title_matched and len(subst_bgs) >= 5 and (subst_bg_hits / len(subst_bgs)) < 0.20:
            return False
        if len(uniq_toks) <= 4 and len(bgs) >= 3:
            if cov < 0.75 or bg_cov < 0.75:
                return False
        elif len(uniq_toks) <= 5 and len(bgs) >= 2:
            if cov < 0.70 or bg_cov < 0.50:
                return False
        else:
            min_cov = 0.58 if (title_matched and bg_hits >= 2) else 0.65
            if cov < min_cov or (len(uniq_toks) >= 3 and bg_hits == 0):
                return False
            if (
                len(uniq_toks) >= 7
                and not title_matched
                and len(chunk.get("noi_dung") or "") >= 1800
            ):
                tgs = [f"{toks[i]} {toks[i + 1]} {toks[i + 2]}" for i in range(len(toks) - 2)]
                ev_tgs = {
                    f"{ev_words[i]} {ev_words[i + 1]} {ev_words[i + 2]}"
                    for i in range(len(ev_words) - 2)
                }
                if tgs and not any(tg in ev_tgs for tg in tgs):
                    return False
    return True


def _find_d8_hit(db: Session, index, effective_q: str, effective_req, ctx, allowed, chat: bool):
    q_kd = bo_dau_tieng_viet(effective_q.lower())
    hit, ambiguous = index.find(effective_q, ctx, allowed)
    # Chỉ gỡ ctx.unclear cho tài liệu TAT_CA khi không phải câu hỏi so sánh quy chế (1710/368/1545)
    # và SAU KHI đã qua đủ cả wrong_scope lẫn d8_hit_hop_le.
    if (
        not hit
        and ambiguous
        and ctx.unclear
        and nhan_dien_khoa_tuyen_sinh(effective_q) != "SO_SANH"
        and not any(k in q_kd for k in ("1710", "368", "1545", "chuyen"))
    ):
        ctx_relaxed = chi_muc.Context(effective_req)
        ctx_relaxed.unclear = False
        ctx_relaxed.year = None
        ctx_relaxed.system = None
        cand_hit, _ = index.find(effective_q, ctx_relaxed, allowed)
        if (
            cand_hit
            and not cand_hit[2]["khoa_tu"]
            and not cand_hit[2]["khoa_den"]
            and cand_hit[2]["he_dao_tao"] == "TAT_CA"
            and not (chat and wrong_scope(ctx, *cand_hit[2:]))
            and _d8_hit_hop_le(db, index, effective_q, *cand_hit[2:])
        ):
            return cand_hit, False
    if hit and ((chat and wrong_scope(ctx, *hit[2:])) or not _d8_hit_hop_le(db, index, effective_q, *hit[2:])):
        return None, False
    if not hit and ambiguous and ctx.unclear:
        return None, False
    return hit, ambiguous


def question(
    yeu_cau: CauHoiD8,
    db: Session = Depends(lay_phien_csdl),
    user: dict | None = Depends(lay_nguoi_dung_hien_tai_tuy_chon),
):
    kho.lock(db, shared=True)
    summary = None
    chat = ai_nghiep_vu.chat_enabled()
    allowed = xac_dinh_quyen_truy_cap_tai_lieu(user)["pham_vi_cho_phep"]
    if chat and nguon_chat.asks_source(yeu_cau.cau_hoi):
        return respond(db, yeu_cau, source_reply=nguon_chat.latest(db, yeu_cau.khoa_phien, allowed))
    if lay_cau_hinh().BAT_XET_TUYEN_THU:
        from ung_dung.xet_tuyen_thu import tro_ly_chat

        lookup_reply = tro_ly_chat.tra_loi_tra_cuu_ho_so(db, yeu_cau.cau_hoi)
        if lookup_reply:
            return respond(
                db, yeu_cau, custom_reply=(lookup_reply, "DA_TRA_LOI", "TRA_CUU_HO_SO")
            )
    effective_q = hoi_thoai.mo_rong_ngu_canh_phien(db, yeu_cau.khoa_phien, yeu_cau.cau_hoi)
    effective_req = (
        yeu_cau
        if effective_q == yeu_cau.cau_hoi
        else yeu_cau.model_copy(update={"cau_hoi": effective_q})
    )

    # Rào chắn an toàn (OOS, tiền đề giả mạo, bậc học không phù hợp) trước Index.find
    la_oos, tb_oos = BoDanhGiaCanCu.nhan_dien_out_of_scope(effective_q)
    if la_oos:
        return respond(db, yeu_cau, custom_reply=(tb_oos, "THIEU_CAN_CU", None))
    if MAU_TIEN_DE_GIA_MAO.search(effective_q) and (
        not MAU_HOI_CHE_TAI_KY_LUAT.search(effective_q)
        or MAU_CAN_THIEP_HOAC_XIN_PHEP_GIAN_LAN.search(effective_q)
    ):
        return respond(db, yeu_cau)
    if MAU_BAC_HOC_KHONG_PHU_HOP.search(effective_q) and MAU_HANH_DONG_DAI_HOC.search(effective_q):
        return respond(db, yeu_cau)

    ctx = chi_muc.Context(effective_req)
    hit = None
    ambiguous = False
    try:
        index = chi_muc.current(db)
        # Kiểm tra RBAC động trên toàn bộ tài liệu/Q&A NOI_BO_CAN_BO trước Index.find
        if _matches_internal_rbac(db, index, effective_q, ctx, allowed):
            return respond(db, yeu_cau, custom_reply=(_THONG_BAO_TU_CHOI_RBAC, "THIEU_CAN_CU", None))

        clarify = hoi_thoai.lam_ro_cau_hoi_rong(db, effective_q, yeu_cau.doi_tuong, index, allowed)
        if clarify:
            return respond(db, yeu_cau, custom_reply=(clarify, "DA_TRA_LOI", "LAM_RO_CAU_HOI"))
        payment_block = hoi_thoai.chan_cau_hoi_thanh_toan_chua_xac_minh(
            db, effective_q, index, allowed
        )
        if payment_block:
            return respond(db, yeu_cau, custom_reply=(payment_block, "THIEU_CAN_CU", None))

        # Ưu tiên guard_1545 và kho_hoi_dap đã xác minh PDF trước D8;
        # chỉ nhường D8 khi thực sự có văn bản D8 mới hơn khớp chủ đề/niên khóa (2026/2027/GTA/GTP/K77) chặt hơn.
        q_kd = bo_dau_tieng_viet(effective_q.lower())
        d8_nums = {n for d in index.docs.values() for n in _doc_base_nums(d.get("so_hieu"))}
        q_no_doc = re.sub(r"\b\d{1,4}/20\d{2}\b", " ", q_kd)
        has_newer_d8_marker = bool(
            re.search(r"\b(?:2026|2027|gta|gtp|k\s*77|khoa\s*77)\b", q_no_doc)
            or any(re.search(rf"\b{re.escape(n)}\b", q_no_doc) for n in d8_nums)
        )
        d6_priority = False
        if guard_1545.route(effective_q) is not None:
            if not has_newer_d8_marker:
                d6_priority = True
            else:
                cand_d8, _ = _find_d8_hit(db, index, effective_q, effective_req, ctx, allowed, chat)
                if not cand_d8:
                    d6_priority = True

        if not d6_priority and not has_newer_d8_marker:
            ch_norm = chuan_hoa_cau_hoi(effective_q)
            qa_hit = _dieu_tuyen.tim_kiem_kho_hoi_dap(
                effective_q, ch_norm, yeu_cau.doi_tuong or "KHAC", db, allowed
            )
            if (
                qa_hit
                and qa_hit.get("doan_id") is not None
                and float(qa_hit.get("diem_khop") or 0.0) >= 0.90
            ):
                uv_qa = chuan_hoa_ung_vien_qa(qa_hit)
                if BoDanhGiaCanCu.kiem_tra_ung_vien_qa(effective_q, uv_qa, allowed)[0]:
                    _, _, qa_ex, _ = exclusions(db, index.docs.values(), ctx)
                    if qa_hit.get("ma_qa") not in qa_ex:
                        d6_priority = True

        if not d6_priority:
            hit, ambiguous = _find_d8_hit(db, index, effective_q, effective_req, ctx, allowed, chat)
        if hit:
            tep.verify(hit[2])
            if chat:
                # D8 chỉ trích dẫn một kết quả thắng rõ ràng. Không gửi các ứng viên phụ.
                doc, chunk = hit[2:]
                db.commit()  # Nhả khóa đọc trước khi đợi HTTP.
                summary = ai_nghiep_vu.tong_hop_tra_loi_chat_tu_tai_lieu(
                    effective_q, [(doc, chunk)]
                )
                kho.lock(db, shared=True)
                index = chi_muc.current(db)
                hit, ambiguous = _find_d8_hit(
                    db, index, effective_q, effective_req, ctx, allowed, chat
                )
                if hit:
                    tep.verify(hit[2])
                    if hit[2:] != (doc, chunk):
                        summary = None
    except (HTTPException, OSError):
        return respond(db, yeu_cau)
    fallback = hit if summary == ai_nghiep_vu.INSUFFICIENT else None
    if (hit and not fallback) or ambiguous:
        return respond(db, yeu_cau, hit, summary)

    docs, chunks, qa, proposals = exclusions(db, index.docs.values(), ctx)
    qa = qa | hoi_thoai.lay_qa_hep_can_loai_tru(db, effective_q)
    off_topic = False
    tuition_34b = False
    with db.begin_nested() as tentative:
        with Session(bind=db.connection(), join_transaction_mode="create_savepoint") as inner:
            if qa:

                @event.listens_for(inner, "do_orm_execute")
                def filter_qa(state):
                    if state.is_select:
                        state.statement = state.statement.options(
                            with_loader_criteria(
                                KhoHoiDap, KhoHoiDap.ma_qa.not_in(qa), include_aliases=True
                            )
                        )

            out = xu_ly_cau_hoi_sinh_vien(effective_req, db=inner, nguoi_dung_xac_thuc=user)
            denied = any(
                ref.ma_doan in chunks or (not ref.ma_doan and ref.so_hieu_tai_lieu in docs)
                for ref in out.danh_sach_trich_dan
            )
            if chunks and not denied:
                denied = any(
                    r["doan_id"] in chunks
                    for r in kho.rows(
                        inner,
                        "SELECT doan_id FROM public.trich_dan_tin_nhan WHERE tin_nhan_id=:msg",
                        msg=out.ma_tin_nhan,
                    )
                )
            if docs and out.co_trang_thai == "DA_TRA_LOI" and not out.danh_sach_trich_dan:
                denied = True
            if not denied and lay_cau_hinh().BAT_XUAT_BAN_QA_LIVE_CHAT:
                from ung_dung.live_chat.kho_de_xuat import answer

                out = answer(inner, effective_req, out)
                info = getattr(out, "thong_tin_xac_nhan_can_bo", None)
                denied = bool(info and info.ma_de_xuat in proposals)
        if fallback and out.co_trang_thai != "DA_TRA_LOI":
            denied = True
        if not denied and out.co_trang_thai == "THIEU_CAN_CU":
            if hoi_thoai.la_phan_hoi_nhanh_34b_hoc_phi(out.noi_dung_cau_tra_loi):
                tuition_34b = True
        if not denied and not tuition_34b and out.co_trang_thai == "DA_TRA_LOI":
            if not hoi_thoai.hau_kiem_khop_co_dau(db, effective_q, out):
                off_topic = True
            elif chat:
                out = legacy_answer(db, effective_req, out, allowed)
                if out.co_trang_thai == "THIEU_CAN_CU":
                    off_topic = True
        if denied or off_topic or tuition_34b:
            tentative.rollback()
        else:
            out = hoi_thoai.chuan_hoa_tieu_de_fallback_thi_sinh(db, out)
            out = _restore_original_question(db, out, yeu_cau.cau_hoi, effective_q)
    if tuition_34b:
        return respond(
            db,
            yeu_cau,
            custom_reply=(
                hoi_thoai.tra_loi_lam_ro_hoc_phi(db, index, allowed),
                "DA_TRA_LOI",
                "LAM_RO_CAU_HOI",
            ),
        )
    if off_topic:
        return respond(
            db,
            yeu_cau,
            custom_reply=(hoi_thoai.THONG_BAO_CHUA_CO_CAN_CU_TRUC_TIEP, "THIEU_CAN_CU", None),
        )
    oos_campus_admissions = bool(
        re.search(r"\b(?:gtv|vinh phuc|thai nguyen)\b", bo_dau_tieng_viet(effective_q.lower()))
    )
    if denied:
        if lay_cau_hinh().BAT_XET_TUYEN_THU and not fallback and not oos_campus_admissions:
            from ung_dung.xet_tuyen_thu import tro_ly_chat

            soft_reply = tro_ly_chat.tra_loi_tu_van_tuyen_sinh_mem(
                db, effective_q, yeu_cau.doi_tuong
            )
            if soft_reply:
                return respond(
                    db, yeu_cau, custom_reply=(soft_reply, "DA_TRA_LOI", "TU_VAN_TUYEN_SINH")
                )
        return respond(db, yeu_cau, fallback, summary)
    if out.co_trang_thai == "THIEU_CAN_CU" and lay_cau_hinh().BAT_XET_TUYEN_THU and not oos_campus_admissions:
        from ung_dung.xet_tuyen_thu import tro_ly_chat

        soft_reply = tro_ly_chat.tra_loi_tu_van_tuyen_sinh_mem(
            db, effective_q, yeu_cau.doi_tuong
        )
        if soft_reply:
            kho.rows(
                db,
                """UPDATE public.tin_nhan SET noi_dung=:body,
                      co_trang_thai='DA_TRA_LOI',
                      y_dinh_truy_van='TU_VAN_TUYEN_SINH'
                      WHERE ma_tin_nhan=:m AND vai_tro='tro_ly'""",
                body=soft_reply,
                m=out.ma_tin_nhan,
            )
            out = PhanHoiD8(
                **{
                    **out.model_dump(),
                    "noi_dung_cau_tra_loi": soft_reply,
                    "co_trang_thai": "DA_TRA_LOI",
                    "danh_sach_trich_dan": [],
                    "nguon_sinh_tra_loi": "TU_VAN_TUYEN_SINH",
                    "chat_nguon_gon": True,
                }
            )
            db.commit()
            return out
    if chat and not isinstance(out, PhanHoiD8):
        out = PhanHoiD8(**out.model_dump(), chat_nguon_gon=True)
    db.commit()
    return out
