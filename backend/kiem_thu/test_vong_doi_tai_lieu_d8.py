"""PostgreSQL 16 và PDF tổng hợp. Chỉ chạy bằng chay_d8_doc_lap.py."""
# ruff: noqa: E402 -- chặn nạp ứng dụng trước khi xác định cụm D8 dùng một lần.

import json
import os
from datetime import timedelta
from io import BytesIO
from pathlib import Path
from uuid import uuid4

import pytest

if not os.getenv("D8_TEST_HOME"):
    pytest.skip("D8 cần cụm dùng một lần", allow_module_level=True)

from fastapi.testclient import TestClient
from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject
from sqlalchemy import create_engine, text
from sqlalchemy.exc import DBAPIError
from sqlalchemy.orm import Session
from ung_dung.api.v1 import vong_doi_tai_lieu as api
from ung_dung.chinh import ung_dung as app
from ung_dung.co_so_du_lieu.ket_noi import CoSoOrm, lay_phien_csdl
from ung_dung.co_so_du_lieu.ket_noi import dong_co_csdl as engine
from ung_dung.mo_hinh import csdl as m
from ung_dung.tao_cau_tra_loi.bo_danh_gia_can_cu import BoDanhGiaCanCu
from ung_dung.tien_ich.bao_mat import tao_token_truy_cap
from ung_dung.vong_doi_tai_lieu import chi_muc, dieu_phoi, goi_y, kho, tep
from ung_dung.quan_ly_phien_ban.dong_bo_chi_muc import lay_quan_ly_dong_bo

BASE = "/api/v1/d8/tai-lieu"
ASK = "/api/v1/cau-hoi"
OLD, CHUNK = uuid4(), uuid4()
Q = "Mượn phòng tự học buổi tối ở đâu?"
A = "Dieu 12. Muon phong tu hoc buoi toi tai nha A qua cong dang ky dien tu."
B = A.replace("nha A", "nha B")
DAY = kho.today()


def pdf(body):
    writer = PdfWriter()
    page = writer.add_blank_page(width=700, height=500)
    font = DictionaryObject(
        {
            NameObject("/Type"): NameObject("/Font"),
            NameObject("/Subtype"): NameObject("/Type1"),
            NameObject("/BaseFont"): NameObject("/Helvetica"),
        }
    )
    page[NameObject("/Resources")] = DictionaryObject(
        {NameObject("/Font"): DictionaryObject({NameObject("/F1"): font})}
    )
    stream = DecodedStreamObject()
    stream.set_data(f"BT /F1 11 Tf 20 400 Td ({body}) Tj ET".encode())
    page[NameObject("/Contents")] = writer._add_object(stream)
    out = BytesIO()
    writer.write(out)
    return out.getvalue()


@pytest.fixture(scope="module", autouse=True)
def cluster():
    url = engine.url
    assert url.database == "utt_d7_test_d8" and url.host == "127.0.0.1" and url.port > 10000
    assert not url.query and url.port not in (55464, 55465)
    admin = create_engine(url.set(username="postgres"))
    with admin.connect() as c:
        assert (
            Path(c.scalar(text("SHOW data_directory"))).resolve()
            == Path(os.environ["D8_TEST_HOME"]).resolve()
        )
    CoSoOrm.metadata.create_all(admin)
    with admin.connect().execution_options(isolation_level="AUTOCOMMIT") as c:
        c.exec_driver_sql("GRANT SELECT ON ALL TABLES IN SCHEMA public TO utt_app_runtime")
        c.exec_driver_sql("""GRANT INSERT,UPDATE ON public.phien_hoi_thoai,public.tin_nhan,
            public.phien_ho_tro_truc_tiep,public.tin_nhan_ho_tro,public.trich_dan_tin_nhan TO utt_app_runtime""")
        for name in ("d8_up", "d8_down", "d7_up", "d8_up", "d8_down", "d8_up"):
            sql = Path(__file__).resolve().parents[1] / "di_chuyen_du_lieu" / (name + ".sql")
            c.exec_driver_sql(sql.read_text(encoding="utf8"), execution_options={"no_parameters": True})
            if name.startswith("d8"):
                assert c.scalar(text("SELECT count(*) FROM pg_tables WHERE schemaname='d8'")) == (
                    14 if name == "d8_up" else 0
                )
    with Session(admin) as db:
        for name, role in [
            ("author", "CAN_BO_DAO_TAO"),
            ("boss", "QUAN_TRI_VIEN"),
            ("review", "KIEM_DUYET_TAI_LIEU"),
            ("guest", "SINH_VIEN"),
        ]:
            db.add(
                m.NguoiDung(
                    ten_dang_nhap=name,
                    ho_va_ten=name,
                    email=name + "@example.test",
                    mat_khau_ma_hoa="!",
                    vai_tro=[m.VaiTroNguoiDung(vai_tro=m.VaiTro(ten_vai_tro=role))],
                )
            )
        t = m.TaiLieu(tieu_de="Old", so_hieu="OLD", don_vi_ban_hanh="UTT")
        p = m.PhienBanTaiLieu(
            ma_phien_ban=OLD,
            tai_lieu=t,
            nhan_phien_ban="1",
            ngay_ban_hanh=DAY,
            trang_thai_hieu_luc="DA_XAC_MINH_HIEU_LUC",
            trang_thai_xu_ly="HOAN_TAT",
        )
        c = m.DoanTaiLieu(
            ma_doan=CHUNK,
            phien_ban=p,
            thu_tu_doan=1,
            noi_dung="Điều 12. Bản cũ",
            so_trang=1,
            so_luong_token=4,
        )
        db.add_all([t, p, c])
        db.flush()
        for i in range(3):
            qa = m.KhoHoiDap(cau_hoi=f"Old {i}", cau_tra_loi="Old answer")
            db.add(
                m.HoiDapNguon(
                    hoi_dap=qa,
                    tai_lieu_id=t.ma_tai_lieu,
                    phien_ban_id=OLD if i == 1 else None,
                    doan_id=CHUNK if i == 2 else None,
                )
            )
        session = m.PhienHoiThoai(khoa_phien="old", doi_tuong="SINH_VIEN")
        msg = m.TinNhan(phien_hoi_thoai=session, vai_tro="tro_ly", noi_dung="Old answer")
        db.add(m.TrichDanTinNhan(tin_nhan=msg, doan_id=CHUNK, doan_trich_yeu="history", diem_tin_cay=1))
        db.commit()
    yield admin
    admin.dispose()
    engine.dispose()


def auth(name):
    return {"Authorization": "Bearer " + tao_token_truy_cap({"sub": name})}


@pytest.fixture
def client(monkeypatch, tmp_path):
    monkeypatch.setattr(tep, "ROOT", tmp_path)
    with engine.connect() as conn:
        txn = conn.begin()

        def session():
            with Session(bind=conn, join_transaction_mode="create_savepoint") as db:
                yield db

        app.dependency_overrides[lay_phien_csdl] = session
        http = TestClient(app)
        http.conn = conn
        try:
            yield http
        finally:
            http.close()
            app.dependency_overrides.clear()
            txn.rollback()


def post(c, path, data, who="author", code=200):
    r = c.post(BASE + path, json=data, headers=auth(who))
    assert r.status_code == code, (
        f"POST {path} HTTP {r.status_code} phien_ban={data.get('phien_ban')} "
        f"preview_hash={data.get('preview_hash', '')[:8]} payload={r.text[:400]}"
    )
    return r.json()


def upload(
    c,
    body=A,
    number="NEW",
    kind=kho.NEW,
    old=None,
    who="author",
    code=201,
    filename="demo.pdf",
    **scope,
):
    data = (
        dict(
            so_hieu=number,
            loai=kind,
            phien_ban_cu_id=str(old) if old else None,
            tieu_de="Phong hoc",
            don_vi_ban_hanh="UTT",
            ngay_ban_hanh=str(DAY),
            ngay_hieu_luc=str(DAY),
        )
        | scope
    )
    r = c.post(
        BASE + "/tai-len",
        headers=auth(who),
        data={"thong_tin": json.dumps(data)},
        files={"tep": (filename, body if isinstance(body, bytes) else pdf(body), "application/pdf")},
    )
    assert r.status_code == code, f"Upload {kind} old={old} HTTP {r.status_code} {r.text[:400]}"
    return "/" + r.json()["id"] if code == 201 else r.json()


def preview(c, path):
    return post(c, path + "/xem-tac-dong", {}, "review")


def submit(c, path, who="author"):
    post(c, path + "/gui-duyet", dict(phien_ban=1), who)
    v = preview(c, path)
    return dict(phien_ban=v["phien_ban"], preview_hash=v["preview_hash"])


def publish(c, path):
    return post(c, path + "/duyet-phat-hanh", submit(c, path), "review")


def undo(c, d, code=200, who="boss"):
    return post(
        c,
        "/phat-hanh/" + d["dot_id"] + "/hoan-tac",
        dict(phien_ban=d["phien_ban"], ly_do="Đăng nhầm"),
        who,
        code,
    )


def ask(c, q=Q, **fields):
    r = c.post(ASK, json=dict(cau_hoi=q, doi_tuong="SINH_VIEN", **fields))
    assert r.status_code == 200, r.text
    return r.json()


def test_rights(client):
    for t in ("dot_phat_hanh", "lich_su_thao_tac"):
        for op in ("UPDATE", "DELETE", "TRUNCATE"):
            assert not client.conn.scalar(text(f"select has_table_privilege('d8.{t}','{op}')"))
        assert client.conn.scalar(text(f"select has_table_privilege('d8.{t}','INSERT')"))
    assert not client.conn.scalar(text("select has_table_privilege('public.tai_lieu','INSERT')"))


def test_new(client):
    before = repr(
        [
            (k, getattr(BoDanhGiaCanCu, k))
            for k in ("_corpus_words", "_corpus_bigrams", "_df_counts", "_total_docs")
        ]
    )
    path = upload(client)
    d = publish(client, path)
    assert d["trang_thai_hieu_luc"] == "DA_XAC_MINH_HIEU_LUC"
    answer = ask(client)
    assert (
        answer["phien_ban_d8_id"] == d["id"] and answer["danh_sach_trich_dan"][0]["da_xac_minh_tep_goc"]
    )
    assert client.conn.scalar(text("SELECT count(*) FROM d8.trich_dan_tin_nhan")) == 1
    assert client.conn.scalar(text("SELECT count(*) FROM public.trich_dan_tin_nhan")) == 1
    assert before == repr(
        [
            (k, getattr(BoDanhGiaCanCu, k))
            for k in ("_corpus_words", "_corpus_bigrams", "_df_counts", "_total_docs")
        ]
    )


def proposal(c):
    with Session(bind=c.conn, join_transaction_mode="create_savepoint", expire_on_commit=False) as db:
        uid = db.query(m.NguoiDung).filter_by(ten_dang_nhap="author").one().ma_nguoi_dung
        chat = m.PhienHoTroTrucTiep(
            ma_khach_truy_cap_hash="test", ma_hien_thi="test", can_bo_phu_trach_id=uid
        )
        q = m.TinNhanHoTro(nguoi_gui_loai="NGUOI_DUNG", ten_nguoi_gui="sv", noi_dung=Q)
        a = m.TinNhanHoTro(
            nguoi_gui_loai="CAN_BO", ten_nguoi_gui="cb", noi_dung="Phong C", nguoi_gui_id=uid
        )
        chat.tin_nhan_ho_tro = [q, a]
        db.add(chat)
        db.commit()
        key = db.scalar(
            text("""INSERT INTO de_xuat_hoi_dap(phien_ho_tro_id,tin_nhan_hoi_id,
            tin_nhan_tra_loi_id,nguoi_de_xuat_id,cau_hoi_chuan,cau_tra_loi_chuan,loai_kien_thuc,
            doi_tuong,pham_vi_ap_dung,ma_bam_noi_dung)
            VALUES(:p,:q,:a,:u,:question,'Phong C','QUY_CHE','SINH_VIEN','{"he":"TAT_CA","khoa":""}',repeat('a',64))
            RETURNING ma_de_xuat"""),
            dict(p=chat.ma_phien_ho_tro, q=q.ma_tin_nhan, a=a.ma_tin_nhan, u=uid, question=Q),
        )
        db.execute(
            text("""INSERT INTO de_xuat_hoi_dap_nguon(de_xuat_id,tai_lieu_id,phien_ban_id,doan_id,thu_tu_uu_tien)
          SELECT :id,tai_lieu_id,ma_phien_ban,:chunk,1 FROM phien_ban_tai_lieu WHERE ma_phien_ban=:old"""),
            dict(id=key, chunk=CHUNK, old=OLD),
        )
        db.commit()
        return key


def test_impact_and_stale(client):
    path = upload(client, kind=kho.FULL, old=OLD)
    body = submit(client, path)
    view = preview(client, path)
    assert view["so_lien_ket"] == len(view["qa_ids"]) == 3 and view["so_trich_dan"] == 1
    pid = proposal(client)
    post(client, path + "/duyet-phat-hanh", body, "boss", 409)
    view = preview(client, path)
    assert view["de_xuat_ids"] == [str(pid)]
    body.update(preview_hash=view["preview_hash"])
    client.conn.execute(text("UPDATE de_xuat_hoi_dap SET phien_ban=phien_ban+1"))
    post(client, path + "/duyet-phat-hanh", body, "boss", 409)
    body.update(preview_hash=preview(client, path)["preview_hash"])
    post(client, path + "/duyet-phat-hanh", body, "boss")
    post(client, path + "/duyet-phat-hanh", body, "boss", 409)
    assert client.conn.scalar(text("SELECT count(*) FROM d8.tac_dong_qa")) == 4
    assert (
        client.conn.scalar(text("SELECT trang_thai_hieu_luc FROM phien_ban_tai_lieu"))
        == "DA_XAC_MINH_HIEU_LUC"
    )
    old = next(x for x in client.get(BASE + "/", headers=auth("boss")).json() if x["kho"] == "D6")
    assert old["trang_thai_hieu_luc"] == "HET_HIEU_LUC" and old["phien_ban_thay_the_id"] == path[1:]


def test_roles(client):
    upload(client, who="guest", code=403)
    path = upload(client, who="review")
    body = submit(client, path, "review")
    for who in ("author", "guest", "review"):
        post(client, path + "/duyet-phat-hanh", body, who, 403)
    assert client.get(BASE + path + "/nhat-ky", headers=auth("review")).status_code == 403
    d = post(client, path + "/duyet-phat-hanh", body, "boss")
    undo(client, d, 403, "review")
    history = client.get(BASE + path + "/nhat-ky", headers=auth("boss"))
    assert history.status_code == 200, history.text
    keys = [(row["tao_luc"], row["id"]) for row in history.json()]
    assert len(keys) > 1 and keys == sorted(keys)


def test_freeze(client, monkeypatch):
    path = upload(client)
    body = submit(client, path)
    monkeypatch.setattr(api.cfg, "DONG_BANG_KHO_TRI_THUC", True)
    upload(client, code=503)
    post(client, path + "/duyet-phat-hanh", body, "review", 503)
    post(
        client, "/phat-hanh/" + str(uuid4()) + "/hoan-tac", dict(phien_ban=1, ly_do="test"), "boss", 503
    )
    assert not client.conn.scalar(text("SELECT count(*) FROM d8.dot_phat_hanh"))


@pytest.mark.parametrize(
    "body,name",
    [(b"junk", "demo.pdf"), (b"%PDF-invalid", "demo.pdf"), (A, "../demo.pdf"), (A, "demo.docx")],
)
def test_bad_file(client, body, name):
    upload(client, body, filename=name, code=422)


def test_duplicate(client):
    upload(client, number="OLD", code=409)
    upload(client)
    upload(client, number="OTHER", code=409)
    upload(client, B, code=409)


def test_tampering(client):
    path = upload(client)
    body = submit(client, path)
    src = next((tep.ROOT / "d8/cach_ly").glob("*.pdf"))
    src.write_bytes(b"!" * src.stat().st_size)
    post(client, path + "/duyet-phat-hanh", body, "review", 409)


def test_scan(client):
    path = upload(client, "Muon phong tu hoc.")
    body = submit(client, path)
    assert preview(client, path)["trang_scan"] == [1]
    post(client, path + "/duyet-phat-hanh", body, "review", 422)
    post(client, path + "/duyet-phat-hanh", dict(body, da_ra_soat_scan=True), "review")


def test_partial(client):
    scope = dict(khoa_tu=76, he_dao_tao="CHINH_QUY", dieu_khoan="Điều 12")
    publish(client, upload(client, kind=kho.PART, old=OLD, **scope))
    assert ask(client, Q + " K76 hệ chính quy")["phien_ban_d8_id"]
    for suffix in ("", " K75 hệ chính quy", " K76", " K76 hệ từ xa", " K76 hệ chính quy Điều 13"):
        assert ask(client, Q + suffix)["co_trang_thai"] == "THIEU_CAN_CU"
    upload(client, B, "NEW2", kho.PART, OLD, code=409, **scope)


def test_correction_and_rollback(client):
    first = publish(client, upload(client))
    assert "nha A" in ask(client)["noi_dung_cau_tra_loi"]
    path = upload(client, B, kind=kho.FIX, old=first["id"])
    response = client.get(BASE + path + "/so-sanh", headers=auth("boss"))
    assert response.status_code == 200, f"{path} HTTP {response.status_code} {response.text[:400]}"
    diff = response.json()
    assert len(diff["trang"]) == len(diff["doan"]) == 1, f"{path} {diff}"
    second = publish(client, path)
    assert second["nhan_phien_ban"] == 2 and second["sha256"] != first["sha256"]
    assert "nha B" in ask(client)["noi_dung_cau_tra_loi"]
    undo(client, first, 409)
    undo(client, second)
    assert "nha A" in ask(client)["noi_dung_cau_tra_loi"]
    assert client.conn.scalar(text("SELECT count(*) FROM d8.dot_phat_hanh")) == 3
    assert client.conn.scalar(text("SELECT count(*) FROM d8.trich_dan_tin_nhan")) == 3
    assert len(list((tep.ROOT / "d8/da_phat_hanh").glob("*/document.pdf"))) == 2


def test_block_d6_history(client, monkeypatch):
    """Mô phỏng D6 tự commit cả tin nhắn và trích dẫn thật trong DB tạm."""
    from datetime import datetime

    from ung_dung.luoc_do.khuon_mau import PhanHoiCauTraLoi, ThongTinTrichDan

    def candidate(req, db, nguoi_dung_xac_thuc):
        session = m.PhienHoiThoai(khoa_phien=str(uuid4()), doi_tuong="SINH_VIEN")
        msg = m.TinNhan(phien_hoi_thoai=session, vai_tro="tro_ly", noi_dung="Bản cũ")
        link = m.TrichDanTinNhan(tin_nhan=msg, doan_id=CHUNK, doan_trich_yeu="old", diem_tin_cay=1)
        db.add(link)
        db.commit()
        ref = ThongTinTrichDan(
            ma_trich_dan=link.ma_trich_dan,
            ma_doan=CHUNK,
            ten_tai_lieu="Old",
            so_hieu_tai_lieu="OLD",
            doan_trich_yeu="old",
            diem_tin_cay=1,
            thu_tu_uu_tien=1,
        )
        return PhanHoiCauTraLoi(
            ma_tin_nhan=msg.ma_tin_nhan,
            khoa_phien=session.khoa_phien,
            noi_dung_cau_hoi=req.cau_hoi,
            noi_dung_cau_tra_loi="Bản cũ",
            co_trang_thai="DA_TRA_LOI",
            danh_sach_trich_dan=[ref],
            thoi_gian_xu_ly_ms=1,
            thoi_gian_tao=datetime.now(),
        )

    monkeypatch.setattr(dieu_phoi, "xu_ly_cau_hoi_sinh_vien", candidate)
    d = publish(client, upload(client, kind=kho.FULL, old=OLD))
    q = "Điều kiện áp dụng quy chế trước đây?"
    blocked = ask(client, q)
    assert blocked["co_trang_thai"] == "THIEU_CAN_CU" and not blocked["danh_sach_trich_dan"]
    assert client.conn.scalar(text("SELECT count(*) FROM trich_dan_tin_nhan")) == 1
    assert not client.conn.scalar(text("SELECT count(*) FROM tin_nhan WHERE noi_dung='Bản cũ'"))
    undo(client, d)
    assert ask(client, q)["noi_dung_cau_tra_loi"] == "Bản cũ"
    assert client.conn.scalar(text("SELECT count(*) FROM trich_dan_tin_nhan")) == 2


def test_d7_fallback(client):
    key = proposal(client)
    client.conn.execute(
        text("""DELETE FROM de_xuat_hoi_dap_nguon WHERE de_xuat_id=:id"""), dict(id=key)
    )
    client.conn.execute(
        text("""UPDATE de_xuat_hoi_dap SET trang_thai='DA_XUAT_BAN',
        loai_kien_thuc='HUONG_DAN_NGHIEP_VU',ngay_het_han=now()+interval '1 day',
        thoi_diem_xuat_ban=now(),nguoi_duyet_id=(SELECT ma_nguoi_dung FROM nguoi_dung WHERE ten_dang_nhap='boss'),
        cau_hoi_chuan='Xin cấp lại thẻ sinh viên ở đâu?' WHERE ma_de_xuat=:id"""),
        dict(id=key),
    )
    out = ask(client, "Xin cấp lại thẻ sinh viên ở đâu?")
    assert out["loai_nguon_tra_loi"] == "CAN_BO_XAC_NHAN", out
    assert out["noi_dung_cau_tra_loi"] == "Phong C"


def test_block_changed_file_after_release(client):
    publish(client, upload(client))
    next((tep.ROOT / "d8/da_phat_hanh").glob("*/document.pdf")).write_bytes(b"changed")
    assert ask(client)["co_trang_thai"] == "THIEU_CAN_CU"


def test_db_checks(client):
    path = upload(client)
    for sql in (
        "UPDATE d8.phien_ban SET nguoi_duyet_id=nguoi_tao_id,trang_thai='DA_PHAT_HANH',phien_ban=2",
        "INSERT INTO d8.quan_he_tai_lieu SELECT id,id,NULL FROM d8.phien_ban",
        "DELETE FROM d8.lich_su_thao_tac",
        "UPDATE d8.dot_phat_hanh SET ly_do='x'",
    ):
        with pytest.raises(DBAPIError), client.conn.begin_nested():
            client.conn.execute(text(sql))
    publish(client, path)
    with pytest.raises(DBAPIError), client.conn.begin_nested():
        client.conn.execute(text("UPDATE d8.phien_ban SET tieu_de='x',phien_ban=phien_ban+1"))


def test_revise(client):
    path = upload(client)
    submit(client, path)
    post(client, path + "/yeu-cau-sua", dict(phien_ban=2, ly_do="Kiểm tra"), "review")
    patch = dict(phien_ban=3, tieu_de="Tiêu đề mới", don_vi_ban_hanh="UTT", ngay_hieu_luc=str(DAY))
    assert client.patch(BASE + path, headers=auth("author"), json=patch).status_code == 200
    assert client.patch(BASE + path, headers=auth("author"), json=patch).status_code == 409
    post(client, path + "/gui-duyet", dict(phien_ban=4))
    post(client, path + "/tu-choi", dict(phien_ban=5, ly_do="Phạm vi"), "boss")


def test_failed_index(client, monkeypatch):
    path = upload(client)
    body = submit(client, path)

    def fail(*_):
        raise api.HTTPException(409, "Không nạp được chỉ mục")

    monkeypatch.setattr(chi_muc, "Index", fail)
    post(client, path + "/duyet-phat-hanh", body, "review", 409)
    assert not client.conn.scalar(text("SELECT count(*) FROM d8.dot_phat_hanh"))
    assert not list((tep.ROOT / "d8/da_phat_hanh").glob("*/document.pdf"))
    assert len(list((tep.ROOT / "d8/cach_ly").glob("*.pdf"))) == 1


def test_d6_correction(client):
    path = upload(client, number="OLD", kind=kho.FIX, old=OLD)
    d = publish(client, path)
    context = f"phien_ban_id={d['id']} dot_id={d['dot_id']}"
    assert d["nhan_phien_ban"] == 2, context
    versions = client.get(BASE + path + "/phien-ban", headers=auth("boss"))
    assert versions.status_code == 200 and len(versions.json()) == 2, (
        f"{context} HTTP {versions.status_code} {versions.text[:400]}"
    )
    assert ask(client)["sha256_d8"] == d["sha256"], context
    undo(client, d)
    assert not ask(client)["phien_ban_d8_id"], context


def test_d6_correction_preview_hash_timezone(client):
    path = upload(client, number="OLD", kind=kho.FIX, old=OLD)
    client.conn.execute(text("SET LOCAL TIME ZONE 'UTC'"))
    body = submit(client, path)
    expected = body["preview_hash"]
    # Kiểm tra hai chiều trước khi phát hành làm thay đổi dữ liệu nghiệp vụ.
    for zone in ("Asia/Ho_Chi_Minh", "UTC"):
        client.conn.execute(text("SELECT set_config('TimeZone', :zone, true)"), {"zone": zone})
        actual = preview(client, path)["preview_hash"]
        assert actual == expected, f"{path} {zone} preview_hash={actual[:8]} UTC={expected[:8]}"

    client.conn.execute(text("SET LOCAL TIME ZONE 'Asia/Ho_Chi_Minh'"))
    doc = post(client, path + "/duyet-phat-hanh", body, "review", 200)
    assert doc["dot_id"] and doc["nhan_phien_ban"] == 2, f"{path} preview_hash={expected[:8]}"


def test_private_and_scope(client):
    publish(client, upload(client, pham_vi_truy_cap="NOI_BO_CAN_BO"))
    assert not ask(client)["phien_ban_d8_id"]
    out = client.post(ASK, headers=auth("boss"), json=dict(cau_hoi=Q))
    assert out.json()["phien_ban_d8_id"]


def test_no_cycle(client):
    a = upload(client)
    b = upload(client, B, "SECOND")
    stmt = text("INSERT INTO d8.quan_he_tai_lieu VALUES (:child,:parent,NULL)")
    client.conn.execute(stmt, dict(child=a[1:], parent=b[1:]))
    with pytest.raises(DBAPIError), client.conn.begin_nested():
        client.conn.execute(stmt, dict(child=b[1:], parent=a[1:]))


def test_future(client, monkeypatch):
    first = publish(client, upload(client))
    future = DAY + timedelta(days=2)
    new = publish(client, upload(client, B, "OTHER", kho.FULL, first["id"], ngay_hieu_luc=str(future)))
    assert new["trang_thai_hieu_luc"] == "CHO_NGAY_HIEU_LUC"
    assert "nha A" in ask(client)["noi_dung_cau_tra_loi"]
    monkeypatch.setattr(chi_muc, "today", lambda: future)
    assert "nha B" in ask(client)["noi_dung_cau_tra_loi"]


def test_correction_inherits_scope(client):
    first = publish(
        client,
        upload(
            client, kind=kho.PART, old=OLD, khoa_tu=76, he_dao_tao="CHINH_QUY", dieu_khoan="Điều 12"
        ),
    )
    second = publish(client, upload(client, B, kind=kho.FIX, old=first["id"]))
    assert ask(client, khoa=76, he_dao_tao="CHINH_QUY")["phien_ban_d8_id"] == second["id"]
    assert ask(client, khoa=75, he_dao_tao="CHINH_QUY")["co_trang_thai"] == "THIEU_CAN_CU"
    assert ask(client)["co_trang_thai"] == "THIEU_CAN_CU"


def inspect_suggestions(client, body, who="author", code=200):
    response = client.post(
        BASE + "/kiem-tra-pdf",
        headers=auth(who),
        files={"tep": ("goi-y.pdf", pdf(body), "application/pdf")},
    )
    assert response.status_code == code, response.text
    return response.json().get("goi_y")


@pytest.mark.parametrize(
    "phrase,kind",
    [
        ("Thay the Quyet dinh so", kho.FULL),
        ("Sua doi, bo sung mot so dieu cua Quyet dinh so", kho.PART),
        ("Dinh chinh Quyet dinh so", kho.FIX),
        ("So:", kho.FIX),
    ],
)
def test_pdf_action(client, phrase, kind):
    old = publish(
        client, upload(client, number="1710/QĐ-ĐHCNGTVT", chu_de="DAO_TAO", doi_tuong="SINH_VIEN")
    )
    publish(client, upload(client, B, "238/2025/NĐ-CP"))
    prefix = "" if phrase == "So:" else "Can cu Nghi dinh 238/2025/ND-CP. "
    hits = inspect_suggestions(
        client, f"{prefix}{phrase} 1710/QD-DHCNGTVT. Van ban ap dung cho sinh vien."
    )
    first = hits[0]
    assert first["id"] == old["id"] and first["tinh_huong_goi_y"] == kind
    assert first["cach_khop"] == "SO_HIEU" and first["chu_de"] == "DAO_TAO"
    assert first["doi_tuong"] == "SINH_VIEN" and first["don_vi_ban_hanh"] == "UTT"
    assert first["nguon"] == "D8" and first["pham_vi_truy_cap"] == "CONG_KHAI"


def test_reference_across_pages():
    pages = [
        dict(so_trang=1, van_ban="Căn cứ Nghị định 238/2025/NĐ-CP."),
        dict(
            so_trang=2, van_ban="Bãi bỏ 11710/QĐ-ĐHCNGTVT. Sửa đổi, bổ sung một số điều của MAU-11/D8."
        ),
        dict(so_trang=3, van_ban="Thay thế Quyết định số 1710 / QĐ-\nĐHCNGTVT."),
    ]
    codes = ["238/2025/NĐ-CP", "MAU-11/D8", "1710/QĐ-ĐHCNGTVT", "710/QĐ-ĐHCNGTVT"]
    hits = goi_y.references(pages, {goi_y.fold(c): c for c in codes})
    assert len(hits) == 3
    assert hits["mau-11/d8"][1] == kho.PART
    assert hits["1710/qd-dhcngtvt"][3] == 3
    assert "thay thế" in hits["1710/qd-dhcngtvt"][2]


def test_passive_and_header():
    pages = [
        dict(so_trang=1, van_ban="Số MAU-10/D8. Bãi bỏ văn bản số: MAU-11/D8."),
        dict(so_trang=2, van_ban="Quyết định MAU-12/D8 được sửa đổi như sau."),
    ]
    codes = {f"mau-{i}/d8": f"MAU-{i}/D8" for i in range(10, 13)}
    hits = goi_y.references(pages, codes)
    assert [hits[k][1] for k in codes] == [kho.FIX, kho.FULL, kho.PART]


def test_top_five_prioritize_action(client):
    for i in range(6):
        publish(client, upload(client, f"{A} {i}", f"MAU-{i}/D8"))
    hits = inspect_suggestions(
        client, "Can cu MAU-0/D8, MAU-1/D8, MAU-2/D8, MAU-3/D8, MAU-4/D8. Thay the MAU-5/D8."
    )
    assert len(hits) == 5 and hits[0]["so_hieu"] == "MAU-5/D8"
    assert len({h["id"] for h in hits}) == 5


def test_bm25_active_only_and_d6_unchanged(client):
    import pickle

    def snapshot():
        manager = lay_quan_ly_dong_bo()
        return pickle.dumps(
            (
                manager.bo_bm25,
                getattr(manager, "bm25_1545", None),
                BoDanhGiaCanCu._corpus_words,
                BoDanhGiaCanCu._corpus_bigrams,
                BoDanhGiaCanCu._df_counts,
                BoDanhGiaCanCu._total_docs,
            )
        )

    a = publish(client, upload(client, number="MAU-01/D8"))
    b = publish(client, upload(client, B, "MAU-02/D8", kho.FULL, a["id"]))
    c = publish(client, upload(client, A + " extra", "MAU-03/D8"))
    undo(client, c)
    publish(
        client, upload(client, A + " future", "MAU-04/D8", ngay_hieu_luc=str(DAY + timedelta(days=1)))
    )
    upload(client, A + " draft", "MAU-05/D8")
    before = snapshot()
    hits = inspect_suggestions(client, "Thong bao muon phong tu hoc buoi toi nam hoc moi.")
    assert [h["id"] for h in hits] == [b["id"]]
    assert hits[0]["cach_khop"] == "BM25" and hits[0]["diem_phu_hop"] > 0
    assert inspect_suggestions(client, "Thay the MAU-01/D8. Bai bo MAU-03/D8.") == []
    assert snapshot() == before


def test_active_search_and_staff_only(client):
    inspect_suggestions(client, A, "guest", 403)
    old = inspect_suggestions(client, "Thay the Quyet dinh so OLD. Noi dung moi.")[0]
    assert old["nguon"] == "D6" and old["id"] == str(OLD)
    d = publish(
        client,
        upload(
            client,
            number="MAU-10/D8",
            tieu_de="Miễn giảm học phí",
            chu_de="HOC_PHI",
            doi_tuong="SINH_VIEN",
        ),
    )

    def search(q, topic):
        return client.get(
            BASE + "/",
            headers=auth("author"),
            params=dict(q=q, chi_dang_hieu_luc=True, doi_tuong="SINH_VIEN", chu_de=topic),
        ).json()

    assert [r["id"] for r in search("mien giam", "HOC_PHI")] == [d["id"]]
    assert len(search("mau-10", "HOC_PHI")) == 1
    assert not search("mau-10", "DAO_TAO")


def test_top_five(client):
    for i in range(6):
        publish(client, upload(client, A + str(i), f"MAU-{i}/D8"))
    hits = inspect_suggestions(client, "Thay the MAU-5/D8. Thong bao muon phong tu hoc.")
    assert len(hits) == 5 and hits[0]["so_hieu"] == "MAU-5/D8"


def test_inherited_access(client):
    d = publish(client, upload(client, doi_tuong="SINH_VIEN", pham_vi_truy_cap="NOI_BO_CAN_BO"))
    upload(client, B, "NEXT", kho.FULL, d["id"], doi_tuong="SINH_VIEN", code=409)
    upload(client, B, "NEXT", kho.FULL, d["id"], pham_vi_truy_cap="NOI_BO_CAN_BO", code=409)
    publish(
        client,
        upload(
            client,
            B,
            "NEXT",
            kho.FULL,
            d["id"],
            doi_tuong="SINH_VIEN",
            pham_vi_truy_cap="NOI_BO_CAN_BO",
        ),
    )
    assert not ask(client)["phien_ban_d8_id"]


def test_competing_approvals(tmp_path, monkeypatch):
    """Mỗi yêu cầu sử dụng giao dịch PostgreSQL riêng, có commit thật trên cụm tạm."""
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier

    monkeypatch.setattr(tep, "ROOT", tmp_path)
    c = TestClient(app)
    path = upload(c, number="CONCURRENT")
    body = submit(c, path)
    barrier = Barrier(2)

    def approve(who):
        http = TestClient(app)
        try:
            barrier.wait(timeout=8)
            return http.post(BASE + path + "/duyet-phat-hanh", json=body, headers=auth(who))
        finally:
            http.close()

    with ThreadPoolExecutor(max_workers=2) as pool:
        responses = list(pool.map(approve, ["boss", "review"]))
    assert sorted(r.status_code for r in responses) == [200, 409]
    d = next(r.json() for r in responses if r.status_code == 200)
    with engine.connect() as conn:
        assert (
            conn.scalar(
                text("SELECT count(*) FROM d8.dot_phat_hanh WHERE phien_ban_id=:id"), {"id": d["id"]}
            )
            == 1
        )
    undo(c, d)
    c.close()
