"""Bọc tuyến câu hỏi. Commit nội bộ của D6/D7 chỉ kết thúc savepoint."""

import re
from datetime import datetime, timezone
from uuid import uuid4

from fastapi import Depends, HTTPException
from sqlalchemy import event
from sqlalchemy.orm import Session, with_loader_criteria
from ung_dung.api.v1.dieu_tuyen import xu_ly_cau_hoi_sinh_vien
from ung_dung.cau_hinh.cai_dat import lay_cau_hinh
from ung_dung.co_so_du_lieu.ket_noi import lay_phien_csdl
from ung_dung.luoc_do.khuon_mau import CauHoiD8, PhanHoiD8, ThongTinTrichDan
from ung_dung.mo_hinh.csdl import KhoHoiDap, PhienHoiThoai, TinNhan
from ung_dung.tien_ich.bao_mat import (
    lay_nguoi_dung_hien_tai_tuy_chon,
    xac_dinh_quyen_truy_cap_tai_lieu,
)

from . import ai_nghiep_vu, chi_muc, hoi_thoai, kho, nguon_chat, tep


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
    ctx = chi_muc.Context(effective_req)
    try:
        index = chi_muc.current(db)
        clarify = hoi_thoai.lam_ro_cau_hoi_rong(db, effective_q, yeu_cau.doi_tuong, index, allowed)
        if clarify:
            return respond(db, yeu_cau, custom_reply=(clarify, "DA_TRA_LOI", "LAM_RO_CAU_HOI"))
        payment_block = hoi_thoai.chan_cau_hoi_thanh_toan_chua_xac_minh(
            db, effective_q, index, allowed
        )
        if payment_block:
            return respond(db, yeu_cau, custom_reply=(payment_block, "THIEU_CAN_CU", None))
        hit, ambiguous = index.find(effective_q, ctx, allowed)
        if chat and hit and wrong_scope(ctx, *hit[2:]):
            hit = None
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
                hit, ambiguous = index.find(effective_q, ctx, allowed)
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
    if denied:
        if lay_cau_hinh().BAT_XET_TUYEN_THU and not fallback:
            from ung_dung.xet_tuyen_thu import tro_ly_chat

            soft_reply = tro_ly_chat.tra_loi_tu_van_tuyen_sinh_mem(
                db, effective_q, yeu_cau.doi_tuong
            )
            if soft_reply:
                return respond(
                    db, yeu_cau, custom_reply=(soft_reply, "DA_TRA_LOI", "TU_VAN_TUYEN_SINH")
                )
        return respond(db, yeu_cau, fallback, summary)
    if out.co_trang_thai == "THIEU_CAN_CU" and lay_cau_hinh().BAT_XET_TUYEN_THU:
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
