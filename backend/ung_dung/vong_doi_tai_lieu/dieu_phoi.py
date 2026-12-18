"""Bọc tuyến câu hỏi. Commit nội bộ của D6/D7 chỉ kết thúc savepoint."""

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

from . import chi_muc, kho, tep


def respond(db, req, hit=None):
    target = req.doi_tuong or "KHAC"
    session = (
        db.query(PhienHoiThoai).filter_by(khoa_phien=req.khoa_phien).first() if req.khoa_phien else None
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
    if hit:
        coverage, _, doc, chunk = hit
        body, status = chunk["noi_dung"], "DA_TRA_LOI"
    else:
        status = "THIEU_CAN_CU"
        body = "Chưa đủ căn cứ áp dụng. Bạn vui lòng nêu rõ khóa, hệ đào tạo và điều khoản cần hỏi."
    msg = TinNhan(**common, vai_tro="tro_ly", noi_dung=body, co_trang_thai=status)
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
            body=body,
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
                doan_trich_yeu=body,
                diem_tin_cay=coverage,
                thu_tu_uu_tien=1,
                da_xac_minh_tep_goc=True,
                nhan_xac_minh_nguon="PDF gốc D8 đã xác minh SHA-256",
            )
        )
        extra.update(
            phien_ban_d8_id=doc["id"], sha256_d8=doc["sha256"], loai_nguon_tra_loi="QUY_CHE_PDF"
        )
    out = PhanHoiD8(
        ma_tin_nhan=msg.ma_tin_nhan,
        khoa_phien=session.khoa_phien,
        doi_tuong=target,
        noi_dung_cau_hoi=req.cau_hoi,
        noi_dung_cau_tra_loi=body,
        co_trang_thai=status,
        danh_sach_trich_dan=refs,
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


def question(
    yeu_cau: CauHoiD8,
    db: Session = Depends(lay_phien_csdl),
    user: dict | None = Depends(lay_nguoi_dung_hien_tai_tuy_chon),
):
    kho.lock(db, shared=True)
    ctx = chi_muc.Context(yeu_cau)
    try:
        index = chi_muc.current(db)
        allowed = xac_dinh_quyen_truy_cap_tai_lieu(user)["pham_vi_cho_phep"]
        hit, ambiguous = index.find(yeu_cau.cau_hoi, ctx, allowed)
        if hit:
            tep.verify(hit[2])
    except (HTTPException, OSError):
        return respond(db, yeu_cau)
    if hit or ambiguous:
        return respond(db, yeu_cau, hit)

    docs, chunks, qa, proposals = exclusions(db, index.docs.values(), ctx)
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

            out = xu_ly_cau_hoi_sinh_vien(yeu_cau, db=inner, nguoi_dung_xac_thuc=user)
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

                out = answer(inner, yeu_cau, out)
                info = getattr(out, "thong_tin_xac_nhan_can_bo", None)
                denied = bool(info and info.ma_de_xuat in proposals)
        if denied:
            tentative.rollback()
    if denied:
        return respond(db, yeu_cau)
    db.commit()
    return out
