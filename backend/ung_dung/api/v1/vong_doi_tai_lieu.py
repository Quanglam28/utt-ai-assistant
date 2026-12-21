"""API tài liệu D8. Bản nháp có số phiên bản, đợt phát hành là lịch sử bất biến."""

import hmac
from datetime import date
from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel, ConfigDict, Field, ValidationError
from sqlalchemy import text
from sqlalchemy.orm import Session
from ung_dung.cau_hinh.cai_dat import lay_cau_hinh
from ung_dung.co_so_du_lieu.ket_noi import lay_phien_csdl
from ung_dung.tien_ich.bao_mat import can_bo_d8, kiem_duyet_d8, quan_tri_d8
from ung_dung.vong_doi_tai_lieu import chi_muc, goi_y, kho, tep
from ung_dung.vong_doi_tai_lieu.kho import lock, require, rows, version

cfg = lay_cau_hinh()
DB = Annotated[Session, Depends(lay_phien_csdl)]
Staff = Annotated[dict, Depends(can_bo_d8)]
Reviewer = Annotated[dict, Depends(kiem_duyet_d8)]
Admin = Annotated[dict, Depends(quan_tri_d8)]


def freeze(request: Request):
    if cfg.DONG_BANG_KHO_TRI_THUC and request.method not in ("GET", "HEAD", "OPTIONS"):
        raise HTTPException(503, cfg.THONG_BAO_DONG_BANG_KHO_TRI_THUC)


router = APIRouter(
    prefix="/api/v1/d8/tai-lieu", tags=["Vòng đời tài liệu"], dependencies=[Depends(freeze)]
)


class Model(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class Scope(Model):
    tieu_de: str = Field(min_length=1, max_length=255)
    don_vi_ban_hanh: str = Field(min_length=1, max_length=150)
    ngay_hieu_luc: date
    khoa_tu: int | None = Field(None, ge=1, le=99)
    khoa_den: int | None = Field(None, ge=1, le=99)
    he_dao_tao: Literal["CHINH_QUY", "TU_XA", "VLVH", "LIEN_THONG", "TAT_CA"] = "TAT_CA"
    doi_tuong: str = Field("TAT_CA", pattern=r"^[A-Z_]{2,50}$")
    dieu_khoan: str | None = Field(None, max_length=150)


class Upload(Scope):
    so_hieu: str = Field(min_length=1, max_length=100)
    ngay_ban_hanh: date
    loai: Literal["THEM_MOI", "THAY_THE_TOAN_BO", "SUA_DOI_MOT_PHAN", "DINH_CHINH_PDF"]
    phien_ban_cu_id: UUID | None = None
    pham_vi_truy_cap: Literal["CONG_KHAI", "NOI_BO_CAN_BO", "NOI_BO_GIANG_VIEN"] = "CONG_KHAI"
    chu_de: str = Field("QUY_CHE", min_length=1, max_length=100)


class Version(Model):
    phien_ban: int = Field(ge=1)


class Edit(Version, Scope):
    pass


class Reason(Version):
    ly_do: str = Field(min_length=1, max_length=500)


class Publish(Version):
    preview_hash: str = Field(pattern="^[0-9a-f]{64}$")
    da_ra_soat_scan: bool = False


def actor(user):
    return UUID(str(user["ma_nguoi_dung"]))


def audit(db, key, user, action, reason=""):
    rows(
        db,
        """INSERT INTO d8.lich_su_thao_tac(phien_ban_id,nguoi_thuc_hien_id,hanh_dong,chi_tiet)
                VALUES(:v,:u,:a,:r)""",
        v=key,
        u=actor(user),
        a=action,
        r=reason,
    )


def result(db, key, user, action, reason=""):
    audit(db, key, user, action, reason)
    doc = version(db, key)
    db.commit()
    return doc


@router.post("/kiem-tra-pdf")
def inspect_pdf(
    db: DB,
    user: Staff,
    tep_pdf: UploadFile = File(alias="tep"),
    pham_vi_truy_cap: str | None = Form(None),
):
    # Chưa tạo phiên bản. Xóa tệp tạm khi kết thúc lần đọc thử.
    with tep.extract(tep_pdf, allow_scan=cfg.BAT_OCR_PDF_SCAN) as (_, sha, size, pages, chunks):
        docs = listing(db, user, chi_dang_hieu_luc=True)
        metadata = {}
        rerank = None
        if cfg.BAT_D8_AI and cfg.BAT_QUAN_LY_VONG_DOI_TAI_LIEU:
            from ung_dung.vong_doi_tai_lieu.ai_nghiep_vu import make_rerank, pdf_access

            rerank = make_rerank(docs, pdf_access(db, sha, pham_vi_truy_cap), metadata)
        return dict(
            sha256=sha,
            kich_thuoc_bytes=size,
            trang=pages,
            tong_so_doan=len(chunks),
            goi_y=goi_y.suggest(db, pages, docs, rerank=rerank),
            **metadata,
        )


@router.post("/tai-len", status_code=201)
def upload(
    db: DB,
    user: Staff,
    tep_pdf: UploadFile = File(alias="tep"),
    thong_tin: str = Form(description="JSON theo mẫu Upload"),
    sha256_da_xem: str | None = Form(None),
):
    try:
        body = Upload.model_validate_json(thong_tin)
    except ValidationError as exc:
        raise HTTPException(422, "Thông tin văn bản hoặc phạm vi không hợp lệ.") from exc
    data = body.model_dump()
    data.update(u=actor(user), cu=body.phien_ban_cu_id, goc=None, d6=None, d8=None)
    require((body.loai == kho.NEW) == (data["cu"] is None), "Cần chọn đúng bản đích.", 422)
    with tep.extract(tep_pdf, allow_scan=cfg.BAT_OCR_PDF_SCAN) as (path, sha, size, pages, chunks):
        require(sha256_da_xem is None or sha256_da_xem == sha, "Tệp đã đổi. Hãy kiểm tra lại PDF.")
        lock(db)
        require(
            not rows(
                db,
                """SELECT 1 FROM public.tep_tai_lieu WHERE ma_bam_sha256=:s
                      UNION ALL SELECT 1 FROM d8.tep WHERE sha256=:s""",
                s=sha,
            ).first(),
            "SHA-256 đã có trong kho.",
        )
        kho.check_target(db, data)
        existing = rows(
            db, "SELECT * FROM d8.tai_lieu WHERE upper(so_hieu)=upper(:n)", n=body.so_hieu
        ).first()
        base = rows(
            db,
            "SELECT ma_tai_lieu FROM public.tai_lieu WHERE upper(trim(so_hieu))=upper(:n)",
            n=body.so_hieu,
        ).first()
        if data["cu"]:
            old = kho.previous(db, data["cu"])
            data[old["kho"].lower()] = old["id"]
        if body.loai == kho.FIX:
            require(body.so_hieu.upper() == old["so_hieu"].upper(), "Đính chính phải giữ số hiệu.")
            if data["d6"]:
                data["goc"] = old["tai_lieu_id"]
                require(
                    not existing or existing["tai_lieu_goc_id"] == data["goc"], "Sai tài liệu đích."
                )
            else:
                require(existing and existing["id"] == old["tai_lieu_id"], "Sai số hiệu đích.")
        else:
            require(not existing and not base, "Số hiệu đã tồn tại. Hãy chọn đính chính.")
        data["t"] = (
            existing["id"]
            if existing
            else rows(
                db,
                """INSERT INTO d8.tai_lieu
          (so_hieu,tai_lieu_goc_id,nguoi_tao_id) VALUES(:so_hieu,:goc,:u) RETURNING id""",
                **data,
            ).one()["id"]
        )
        data["v"] = rows(
            db,
            """INSERT INTO d8.phien_ban
            (tai_lieu_id,nhan_phien_ban,tieu_de,don_vi_ban_hanh,ngay_ban_hanh,ngay_hieu_luc,loai,nguoi_tao_id)
            SELECT :t,coalesce(max(nhan_phien_ban),:n)+1,:tieu_de,:don_vi_ban_hanh,:ngay_ban_hanh,
                :ngay_hieu_luc,:loai,:u FROM d8.phien_ban WHERE tai_lieu_id=:t RETURNING id""",
            n=int(bool(data["goc"])),
            **data,
        ).one()["id"]
        rows(
            db,
            """INSERT INTO d8.tep VALUES(:v,:name,:sha,:size,:path)""",
            v=data["v"],
            name=tep_pdf.filename,
            sha=sha,
            size=size,
            path=tep.location(sha),
        )
        if data["cu"]:
            rows(db, "INSERT INTO d8.quan_he_tai_lieu VALUES(:v,:d8,:d6)", **data)
        rows(db, "INSERT INTO d8.phan_loai VALUES(:v,:chu_de,:pham_vi_truy_cap)", **data)
        rows(
            db,
            """INSERT INTO d8.pham_vi_ap_dung VALUES
             (:v,:dieu_khoan,:khoa_tu,:khoa_den,:he_dao_tao,:doi_tuong)""",
            **data,
        )
        db.execute(
            text("""INSERT INTO d8.trang(phien_ban_id,so_trang,van_ban_tho,canh_bao_scan)
                   VALUES(:v,:so_trang,:van_ban,:canh_bao_scan)"""),
            [dict(p, v=data["v"]) for p in pages],
        )
        if chunks:
            db.execute(
                text("""INSERT INTO d8.doan(phien_ban_id,so_trang,thu_tu,noi_dung,dieu_khoan)
                       VALUES(:v,:so_trang,:thu_tu_doan,:noi_dung,:duong_dan_tieu_de)"""),
                [dict(c, v=data["v"]) for c in chunks],
            )
        scan = any(p["canh_bao_scan"] for p in pages)
        rows(
            db,
            "INSERT INTO d8.tac_vu_xu_ly VALUES(:v,:p,:c,:s)",
            v=data["v"],
            p=len(pages),
            c=len(chunks),
            s="CAN_KIEM_TRA_SCAN" if scan else "HOAN_TAT",
        )
        tep.quarantine(path, sha, size)
        return result(db, data["v"], user, "TAI_LEN")


def display(doc, rules, day):
    d = dict(doc)
    if d.get("kho") == "D6":
        if d["trang_thai_hieu_luc"] == "DA_XAC_MINH_HIEU_LUC":
            if d["ngay_het_hieu_luc"] and d["ngay_het_hieu_luc"] < day:
                d["trang_thai_hieu_luc"] = "HET_HIEU_LUC"
            elif d["ngay_hieu_luc"] and d["ngay_hieu_luc"] > day:
                d["trang_thai_hieu_luc"] = "CHO_NGAY_HIEU_LUC"
            elif d["la_thu_nghiem"] or d["trang_thai_xu_ly"] != "HOAN_TAT":
                d["trang_thai_hieu_luc"] = "CHUA_XAC_MINH"
        d["doi_tuong"] = next(iter(d["doi_tuong_d6"]), "TAT_CA")
        d["chu_de"] = next(iter(d["chu_de_d6"]), "QUY_CHE")
    if d.get("hoan_tac_id"):
        d["trang_thai_hieu_luc"] = "DA_THU_HOI"
    elif d.get("dot_id"):
        d["trang_thai_hieu_luc"] = (
            "CHO_NGAY_HIEU_LUC" if d["ngay_hieu_luc"] > day else "DA_XAC_MINH_HIEU_LUC"
        )
    for r in rules:
        if r["cu"] == d["id"]:
            if r["loai"] == kho.PART:
                d.setdefault("sua_doi", []).append(r["id"])
            else:
                d.update(trang_thai_hieu_luc="HET_HIEU_LUC", phien_ban_thay_the_id=r["id"])
    return d


@router.get("/")
def listing(
    db: DB,
    user: Staff,
    q: str = "",
    chi_dang_hieu_luc: bool = False,
    chu_de: str = "",
    doi_tuong: str = "",
):
    day = kho.today()
    rules = kho.active(kho.released(db), day)
    base = (
        """SELECT b.*,
        ARRAY(SELECT ma_doi_tuong FROM public.tai_lieu_doi_tuong WHERE ma_tai_lieu=b.tai_lieu_id ORDER BY 1) AS doi_tuong_d6,
        ARRAY(SELECT ma_chu_de FROM public.tai_lieu_chu_de WHERE ma_tai_lieu=b.tai_lieu_id ORDER BY 1) AS chu_de_d6
        FROM ("""
        + kho.BASE
        + ") b"
    )
    query = goi_y.fold(q)
    result = []
    for source, sql in (("D6", base), ("D8", kho.DOC)):
        for r in rows(db, sql):
            if query and query not in goi_y.fold(r["so_hieu"] + " " + r["tieu_de"]):
                continue
            d = display(dict(r, kho=source, cua_toi=r.get("nguoi_tao_id") == actor(user)), rules, day)
            if chi_dang_hieu_luc and d.get("trang_thai_hieu_luc") != "DA_XAC_MINH_HIEU_LUC":
                continue
            if chu_de and chu_de not in (d.get("chu_de_d6") or [d["chu_de"]]):
                continue
            if doi_tuong and doi_tuong not in (d.get("doi_tuong_d6") or [d["doi_tuong"]]):
                continue
            result.append(d)
    return result


@router.get("/phat-hanh/lich-su")
def releases(db: DB, user: Staff):
    return [
        dict(r)
        for r in rows(
            db,
            """SELECT d.*, u.ho_va_ten AS nguoi_thuc_hien
        FROM d8.dot_phat_hanh d JOIN public.nguoi_dung u ON u.ma_nguoi_dung=d.nguoi_thuc_hien_id
        ORDER BY d.stt DESC""",
        )
    ]


@router.get("/{key}")
def detail(key: UUID, db: DB, user: Staff):
    day = kho.today()
    return display(version(db, key), kho.active(kho.released(db), day), day)


@router.get("/{key}/phien-ban")
def versions(key: UUID, db: DB, user: Staff):
    docs = listing(db, user)
    number = next((r["so_hieu"] for r in docs if r["id"] == key), None)
    require(number, "Không tìm thấy văn bản.", 404)
    return [r for r in docs if r["so_hieu"].upper() == number.upper()]


@router.get("/{key}/pdf")
def pdf(key: UUID, db: DB, user: Staff):
    doc = version(db, key)
    return FileResponse(tep.verify(doc, bool(doc["dot_id"])), media_type="application/pdf")


@router.get("/{key}/trich-xuat")
def extracted(key: UUID, db: DB, user: Staff):
    version(db, key)
    return kho.content(db, key)


@router.get("/{key}/so-sanh")
def compare(key: UUID, db: DB, user: Staff):
    d = version(db, key)
    require(d["cu"], "Không có phiên bản cũ.")
    old = kho.content(db, d["cu"], bool(d["phien_ban_d6_id"]))
    new = kho.content(db, key)
    diff = {}
    for kind, number, field in (("trang", "so_trang", "van_ban_tho"), ("doan", "thu_tu", "noi_dung")):
        a, b = [{r[number]: r.get("van_ban_hieu_dinh") or r[field] for r in doc[kind]} for doc in (old, new)]
        diff[kind] = [
            {number: i, "cu": a.get(i), "moi": b.get(i)}
            for i in sorted(a.keys() | b.keys())
            if a.get(i) != b.get(i)
        ]
    return diff


@router.get("/{key}/nhat-ky")
def history(key: UUID, db: DB, user: Admin):
    return [
        dict(r)
        for r in rows(
            db,
            """SELECT * FROM d8.lich_su_thao_tac
                 WHERE phien_ban_id=:v ORDER BY tao_luc, id""",
            v=key,
        )
    ]


def checked(db, key, body, user, review=False):
    lock(db)
    d = version(db, key)
    require((actor(user) != d["nguoi_tao_id"]) == review, "Sai người thao tác hoặc tự duyệt.", 403)
    expected = ("CHO_RA_SOAT",) if review else ("BAN_NHAP", "YEU_CAU_CHINH_SUA")
    require(d["phien_ban"] == body.phien_ban and d["trang_thai"] in expected, "Phiếu đã thay đổi.")
    return d


@router.patch("/{key}")
def edit(key: UUID, body: Edit, db: DB, user: Staff):
    doc = checked(db, key, body, user)
    data = body.model_dump()
    kho.check_target(db, doc | data)
    rows(
        db,
        """UPDATE d8.phien_ban SET tieu_de=:tieu_de,don_vi_ban_hanh=:don_vi_ban_hanh,
           ngay_hieu_luc=:ngay_hieu_luc,phien_ban=phien_ban+1 WHERE id=:v""",
        v=key,
        **data,
    )
    rows(
        db,
        """UPDATE d8.pham_vi_ap_dung SET dieu_khoan=:dieu_khoan,khoa_tu=:khoa_tu,
           khoa_den=:khoa_den,he_dao_tao=:he_dao_tao,doi_tuong=:doi_tuong WHERE phien_ban_id=:v""",
        v=key,
        **data,
    )
    return result(db, key, user, "SUA_NHAP")


def transition(key, body, db, user, status):
    checked(db, key, body, user, status != "CHO_RA_SOAT")
    if cfg.BAT_OCR_PDF_SCAN:
        from ung_dung.vong_doi_tai_lieu.xu_ly_ocr import ensure_idle

        ensure_idle(db, key)
    rows(db, "UPDATE d8.phien_ban SET trang_thai=:s,phien_ban=phien_ban+1 WHERE id=:v", s=status, v=key)
    return result(db, key, user, status, getattr(body, "ly_do", ""))


@router.post("/{key}/gui-duyet")
def submit(key: UUID, body: Version, db: DB, user: Staff):
    return transition(key, body, db, user, "CHO_RA_SOAT")


@router.post("/{key}/yeu-cau-sua")
def revise(key: UUID, body: Reason, db: DB, user: Reviewer):
    return transition(key, body, db, user, "YEU_CAU_CHINH_SUA")


@router.post("/{key}/tu-choi")
def reject(key: UUID, body: Reason, db: DB, user: Reviewer):
    return transition(key, body, db, user, "TU_CHOI")


@router.post("/{key}/xem-tac-dong")
def preview(key: UUID, db: DB, user: Staff):
    lock(db, shared=True)
    doc = version(db, key)
    data = kho.impact(db, doc)
    if cfg.BAT_D8_AI and cfg.BAT_QUAN_LY_VONG_DOI_TAI_LIEU:
        from ung_dung.vong_doi_tai_lieu.ai_nghiep_vu import saved

        data["tac_dong_qa_ai"] = saved(db, doc, data["preview_hash"])
    data["cau_hoi"] = (
        {
            str(r["ma_qa"]): r["cau_hoi"]
            for r in rows(
                db,
                "SELECT ma_qa,cau_hoi FROM public.kho_hoi_dap WHERE ma_qa = ANY(:ids)",
                ids=data["qa_ids"],
            )
        }
        if data["qa_ids"]
        else {}
    )
    if data["de_xuat_ids"] and kho.has_d7(db):
        data["cau_hoi"].update(
            {
                str(r["ma_de_xuat"]): r["cau_hoi_chuan"]
                for r in rows(
                    db,
                    """SELECT ma_de_xuat,cau_hoi_chuan FROM public.de_xuat_hoi_dap
                   WHERE ma_de_xuat = ANY(:ids)""",
                    ids=data["de_xuat_ids"],
                )
            }
        )
    return data


def release(db, doc, user, fingerprint, reason, undo=None):
    return rows(
        db,
        """INSERT INTO d8.dot_phat_hanh(phien_ban_id,dot_truoc_id,hoan_tac_id,
        nguoi_thuc_hien_id,preview_hash,ly_do)
        VALUES(:v,(SELECT id FROM d8.dot_phat_hanh ORDER BY stt DESC LIMIT 1),:undo,:u,:h,:r)
        RETURNING id""",
        v=doc["id"],
        undo=undo,
        u=actor(user),
        h=fingerprint,
        r=reason,
    ).one()["id"]


def activate(db, key, user, action, reason, event):
    audit(db, key, user, action, reason)
    doc = version(db, key)
    day = kho.today()
    docs = kho.released(db)
    # Kiểm thử cả bản chờ ngày hiệu lực trước khi commit.
    all_index = chi_muc.Index(db, docs)
    live = kho.active(docs, day)
    index = all_index if len(live) == len(docs) else chi_muc.Index(db, live)
    response = display(doc, live, day)
    db.commit()
    chi_muc.swap(live, index)
    return dict(response, dot_thuc_hien_id=event)


@router.post("/{key}/duyet-phat-hanh")
def publish(key: UUID, body: Publish, db: DB, user: Reviewer):
    doc = checked(db, key, body, user, True)
    if cfg.BAT_OCR_PDF_SCAN:
        from ung_dung.vong_doi_tai_lieu.xu_ly_ocr import pending

        pages = pending(db, key)
        require(not pages, "Các trang chưa soát OCR: " + ", ".join(map(str, pages)))
    kho.check_target(db, doc)
    impact = kho.impact(db, doc)
    require(
        hmac.compare_digest(impact["preview_hash"], body.preview_hash),
        "Tác động đã thay đổi. Vui lòng xem lại.",
    )
    if not cfg.BAT_OCR_PDF_SCAN:
        require(not impact["trang_scan"] or body.da_ra_soat_scan, "Cần xác nhận các trang scan.", 422)
    with tep.promote(doc):
        return publish_verified(db, key, user, body, doc, impact)


def publish_verified(db, key, user, body, doc, impact):
    rows(
        db,
        "UPDATE d8.tep SET duong_dan_luu=:path WHERE phien_ban_id=:v",
        path=tep.location(doc["sha256"], True),
        v=key,
    )
    rows(
        db,
        """UPDATE d8.phien_ban SET nguoi_duyet_id=:u, trang_thai='DA_PHAT_HANH',
         phien_ban=phien_ban+1 WHERE id=:v""",
        u=actor(user),
        v=key,
    )
    reason = "Đã rà soát trang scan" if impact["trang_scan"] else "Duyệt phát hành"
    event = release(db, doc, user, body.preview_hash, reason)
    for group, field in (("qa_ids", "qa_id"), ("de_xuat_ids", "de_xuat_id")):
        for link in impact[group]:
            rows(db, f"INSERT INTO d8.tac_dong_qa(dot_id,{field}) VALUES(:x,:id)", x=event, id=link)
    return activate(db, key, user, "PHAT_HANH", reason, event)


@router.post("/phat-hanh/{event}/hoan-tac")
def rollback(event: UUID, body: Reason, db: DB, user: Admin):
    lock(db)
    docs = kho.released(db)
    doc = next((d for d in docs if d["dot_id"] == event), None)
    require(doc and doc["phien_ban"] == body.phien_ban, "Đợt không còn hoạt động hoặc sai phiên bản.")
    require(not any(d["cu"] == doc["id"] for d in docs), "Còn đợt phát hành phụ thuộc.")
    if doc["phien_ban_d6_id"]:
        from ung_dung.tao_cau_tra_loi.xac_minh_tep_goc import (
            xac_minh_tep_goc_theo_phien_ban,
        )

        old = kho.previous(db, doc["cu"])
        if old["sha256"]:
            check = xac_minh_tep_goc_theo_phien_ban(
                db, doc["cu"], so_hieu=old["so_hieu"], che_do="DB_ONLY"
            )
            require(check["hop_le"], "Tệp gốc D6 không còn hợp lệ.")
    undo = release(db, doc, user, kho.digest(doc), body.ly_do, event)
    return activate(db, doc["id"], user, "HOAN_TAC", body.ly_do, undo)
