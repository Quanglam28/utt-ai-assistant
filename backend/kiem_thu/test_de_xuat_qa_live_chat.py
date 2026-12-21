"""Chỉ chạy qua chay_d7_doc_lap.py. Không kết nối cơ sở dữ liệu có sẵn."""
import hashlib
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

if not os.getenv("D7_TEST_HOME"):
    pytest.skip("D7 dùng cụm PostgreSQL riêng", allow_module_level=True)

from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session

from ung_dung.chinh import ung_dung as app
from ung_dung.api.v1 import de_xuat_qa as api
from ung_dung.co_so_du_lieu.ket_noi import CoSoOrm, dong_co_csdl as engine
from ung_dung.mo_hinh import csdl as m
from ung_dung.tien_ich.bao_mat import tao_token_truy_cap
from ung_dung.live_chat import kho_de_xuat as store

BASE = "/api/v1/de-xuat-qa"
ASK = "/api/v1/cau-hoi"
Q = "Xin cấp lại thẻ sinh viên ở đâu?"
A = "Đến quầy hỗ trợ sinh viên."
ROOM = "Sinh viên K75 mượn phòng tự học buổi tối ở đâu"
SCOPE = {"khoa": "K75", "he": "TAT_CA"}
CHECK = dict(phien_ban=1, da_xoa_pii=True, da_kiem_tra_can_cu=True, da_chon_pham_vi_han_dung=True)


@pytest.fixture(scope="module", autouse=True)
def cluster():
    url = engine.url
    assert url.host == "127.0.0.1" and url.database == "utt_d7_test" and url.port > 10000
    assert not url.query
    admin = create_engine(url.set(username="postgres"))
    with admin.connect() as c:
        assert Path(c.scalar(text("SHOW data_directory"))).resolve() == Path(os.environ["D7_TEST_HOME"]).resolve()
    CoSoOrm.metadata.create_all(admin)
    with admin.connect().execution_options(isolation_level="AUTOCOMMIT") as c:
        c.exec_driver_sql("GRANT SELECT ON ALL TABLES IN SCHEMA public TO utt_app_runtime")
        c.exec_driver_sql("""GRANT INSERT, UPDATE ON phien_ho_tro_truc_tiep, tin_nhan_ho_tro,
                            tin_nhan, phien_hoi_thoai TO utt_app_runtime""")
        for action in ["up", "down", "up"]:
            file = Path(__file__).resolve().parents[1] / "di_chuyen_du_lieu" / f"d7_{action}.sql"
            c.exec_driver_sql(file.read_text(encoding="utf8"))
            assert c.scalar(text("SELECT to_regclass('public.de_xuat_hoi_dap') IS NOT NULL")) == (action == "up")
    with Session(admin) as db:
        for name, role in [("author", "QUAN_TRI_VIEN"), ("staff", "CAN_BO"), ("review", "KIEM_DUYET_QA")]:
            db.add(m.NguoiDung(ten_dang_nhap=name, ho_va_ten=name, email=name+"@example.test",
                               mat_khau_ma_hoa="!", vai_tro=[m.VaiTroNguoiDung(vai_tro=m.VaiTro(ten_vai_tro=role))]))
        db.commit()
    yield admin
    engine.dispose()
    admin.dispose()


def auth(name):
    # Cố tình khai quyền cao trong token. DB phải quyết định quyền thực tế.
    token = tao_token_truy_cap({"sub": name, "danh_sach_vai_tro": ["QUAN_TRI_VIEN"]})
    return {"Authorization": "Bearer " + token}


@pytest.fixture()
def client():
    with engine.connect() as conn:
        txn = conn.begin()
        def session():
            with Session(bind=conn, join_transaction_mode="create_savepoint") as db:
                yield db
        app.dependency_overrides[api.lay_phien_csdl] = session
        try:
            http = TestClient(app)
            http.conn = conn
            yield http
            http.close()
        finally:
            app.dependency_overrides.pop(api.lay_phien_csdl)
            txn.rollback()


def chat(client, **changes):
    with Session(bind=client.conn, join_transaction_mode="create_savepoint", expire_on_commit=False) as db:
        author = db.query(m.NguoiDung).filter_by(ten_dang_nhap="author").one()
        chat = m.PhienHoTroTrucTiep(ma_khach_truy_cap_hash="x", ma_hien_thi="test",
                                    can_bo_phu_trach_id=author.ma_nguoi_dung)
        q = m.TinNhanHoTro(nguoi_gui_loai="NGUOI_DUNG", ten_nguoi_gui="sv", noi_dung=Q)
        a = m.TinNhanHoTro(nguoi_gui_loai="CAN_BO", ten_nguoi_gui="author", noi_dung=A,
                           nguoi_gui_id=author.ma_nguoi_dung)
        chat.tin_nhan_ho_tro = [q, a]
        db.add(chat)
        db.commit()
        return dict(phien_ho_tro_id=str(chat.ma_phien_ho_tro), tin_nhan_hoi_id=str(q.ma_tin_nhan),
                    tin_nhan_tra_loi_id=str(a.ma_tin_nhan), cau_hoi_chuan=Q, cau_tra_loi_chuan=A,
                    loai_kien_thuc="HUONG_DAN_NGHIEP_VU", doi_tuong="SINH_VIEN", pham_vi_ap_dung={},
                    ngay_het_han=(datetime.now(timezone.utc)+timedelta(days=5)).isoformat()) | changes


def submit(client, **changes):
    body = chat(client, **changes)
    r = client.post(BASE+"/tu-live-chat", json=body, headers=auth("author"))
    assert r.status_code == 201, r.text
    assert r.json()["trang_thai"] == "CHO_RA_SOAT"
    return BASE+"/"+r.json()["ma_de_xuat"], body


def approve(client, path, status=200, who="review", **changes):
    r = client.post(path+"/duyet-xuat-ban", headers=auth(who), json=CHECK | changes)
    assert r.status_code == status, r.text
    if status == 200:
        assert r.json()["trang_thai"] == "DA_XUAT_BAN"


def test_creation(client):
    path, data = submit(client)
    assert client.post(BASE+"/tu-live-chat", json=data, headers=auth("author")).status_code == 409
    data["tin_nhan_hoi_id"] = chat(client)["tin_nhan_hoi_id"]
    assert client.post(BASE+"/tu-live-chat", json=data, headers=auth("author")).status_code == 403
    assert client.get(path, headers=auth("staff")).status_code == 404
    assert client.get(BASE+"/thong-ke", headers=auth("review")).json()["cho_ra_soat"] == 1
    approve(client, path, 403, "staff")
    approve(client, path, 403, "author")
    approve(client, path)


def test_chat(client):
    path, _ = submit(client)
    approve(client, path)
    r = client.post(ASK, json=dict(cau_hoi=Q, doi_tuong="SINH_VIEN"))
    assert r.status_code == 200 and r.json()["loai_nguon_tra_loi"] == "CAN_BO_XAC_NHAN", r.text
    assert r.json()["noi_dung_cau_tra_loi"] == A and not r.json()["danh_sach_trich_dan"]
    assert r.json()["thong_tin_xac_nhan_can_bo"]["ten_nguoi_duyet"] == "review"
    assert client.conn.scalar(text("SELECT so_lan_su_dung FROM de_xuat_hoi_dap")) == 1
    assert client.conn.scalar(text("SELECT noi_dung FROM tin_nhan WHERE vai_tro='tro_ly'")) == A
    for i in range(2):
        if i:
            r = client.post(ASK, json=dict(cau_hoi=Q, doi_tuong="SINH_VIEN"))
        token = r.json()["thong_tin_xac_nhan_can_bo"]["ma_phan_hoi"]
        report = dict(ma_phan_hoi=token, khoa_phien=r.json()["khoa_phien"])
        assert client.post(path+"/bao-sai", json=report | {"khoa_phien": "fake"}).status_code == 403
        assert client.post(path+"/bao-sai", json=report).status_code == 200
        if not i:
            assert client.post(path+"/bao-sai", json=report).status_code == 409
    row = client.get(path, headers=auth("review")).json()
    assert row["trang_thai"] == "CHO_RA_SOAT" and row["so_lan_bao_sai"] == 2
    assert client.post(ASK, json=dict(cau_hoi=Q, doi_tuong="SINH_VIEN")).json()["co_trang_thai"] == "THIEU_CAN_CU"


@pytest.mark.parametrize("value", ["72DCTT12345", "MSSV: 12345678", "090 123 4567",
                                   "a@utt.edu.vn", "001203456789"])
def test_pii(client, value):
    path, _ = submit(client, cau_tra_loi_chuan=A+" "+value)
    assert client.get(path, headers=auth("review")).json()["canh_bao_pii"]
    approve(client, path, 422)


@pytest.mark.parametrize("fields", [dict(ngay_het_han=None), dict(ngay_het_han="2020-01-01T00:00:00Z"),
                                    dict(loai_kien_thuc="QUY_CHE")])
def test_invalid_source_or_expiry(client, fields):
    path, _ = submit(client, **fields)
    approve(client, path, 422)


def test_freeze(client, monkeypatch):
    path, _ = submit(client)
    for flag in list(CHECK)[1:]:
        approve(client, path, 422, **{flag: False})
    monkeypatch.setattr(api.cfg, "DONG_BANG_KHO_TRI_THUC", True)
    approve(client, path, 503)
    for op in ["yeu-cau-sua", "tu-choi", "thu-hoi"]:
        assert client.post(path+"/"+op, headers=auth("review"), json=dict(phien_ban=1, ly_do="test")).status_code == 503


def test_expiry(client):
    path, _ = submit(client)
    approve(client, path)
    client.conn.execute(text("""UPDATE de_xuat_hoi_dap SET thoi_diem_xuat_ban=now()-interval '2 days',
                               ngay_het_han=now()-interval '1 hour'"""))
    assert client.post(ASK, json=dict(cau_hoi=Q, doi_tuong="SINH_VIEN")).json()["co_trang_thai"] == "THIEU_CAN_CU"
    assert client.get(path, headers=auth("review")).json()["trang_thai"] == "HET_HAN"
    log = client.get(path+"/lich-su", headers=auth("review")).json()
    assert [x["hanh_dong"] for x in log] == ["TU_DONG_HET_HAN", "DUYET_XUAT_BAN", "DE_XUAT"]


def test_replace_and_withdraw(client):
    old, _ = submit(client)
    approve(client, old)
    new, _ = submit(client)
    approve(client, new, 409)
    assert client.get(new, headers=auth("review")).json()["trung_lap"][0]["diem"] == 100
    approve(client, new, che_do="THAY_THE_DE_XUAT_CU", thay_the_id=old.split("/")[-1])
    assert client.get(old, headers=auth("review")).json()["trang_thai"] == "DA_THU_HOI"
    r = client.post(new+"/thu-hoi", headers=auth("review"), json=dict(phien_ban=2, ly_do="Đổi quy trình"))
    assert r.json()["trang_thai"] == "DA_THU_HOI"


def test_revise(client):
    path, body = submit(client)
    def post(op, who="review", **data):
        return client.post(path+"/"+op, json=data, headers=auth(who))
    assert post("yeu-cau-sua", phien_ban=1, ly_do="   ").status_code == 422
    assert post("yeu-cau-sua", phien_ban=1, ly_do="Cần sửa").status_code == 200
    change = {k:v for k,v in body.items() if k in store.NoiDung.model_fields}
    assert client.patch(path, headers=auth("author"), json=dict(change, phien_ban=2)).status_code == 200
    assert post("gui-lai", "author", phien_ban=3).status_code == 200
    approve(client, path, 409)
    assert post("tu-choi", phien_ban=4, ly_do="Trùng").status_code == 200
    assert client.post(BASE+"/tu-live-chat", headers=auth("author"), json=body).status_code == 201


def test_guard_and_scope(client):
    for question in ["Học phí năm 2028?", "Học từ xa theo 1545?", "Placement test là gì?"]:
        row, _ = submit(client, cau_hoi_chuan=question)
        approve(client, row)
        r = client.post(ASK, json=dict(cau_hoi=question, doi_tuong="SINH_VIEN"))
        assert r.status_code == 200 and r.json()["loai_nguon_tra_loi"] != "CAN_BO_XAC_NHAN"
    row, _ = submit(client, pham_vi_ap_dung={"khoa":"K76","he":"CHINH_QUY"})
    approve(client, row)
    for target in ["SINH_VIEN", "THI_SINH"]:
        r = client.post(ASK, json=dict(cau_hoi=Q, doi_tuong=target))
        assert r.status_code == 200 and r.json()["loai_nguon_tra_loi"] is None


def test_privileges_and_off(client, monkeypatch):
    for table, perms in [("lich_su_duyet_hoi_dap", "UPDATE,DELETE"), ("kho_hoi_dap", "INSERT,UPDATE,DELETE")]:
        assert not client.conn.scalar(text("SELECT has_table_privilege(current_user,:t,:p)"), {"t":table,"p":perms})
    for flag in ("BAT_KIEM_DUYET_QA","BAT_DE_XUAT_QA_LIVE_CHAT","BAT_XUAT_BAN_QA_LIVE_CHAT"):
        monkeypatch.setattr(api.cfg, flag, False)
    result = object()
    assert store.answer(None, None, result) is result
    from sqlalchemy import event
    calls = []
    event.listen(client.conn, "before_cursor_execute", lambda c,cur,stmt,*args: calls.append(stmt))
    r = client.post(ASK, json=dict(cau_hoi=Q, doi_tuong="SINH_VIEN"))
    assert r.status_code == 200 and r.json()["co_trang_thai"] == "THIEU_CAN_CU"
    assert calls and not any("de_xuat_hoi_dap" in stmt or "lich_su_duyet" in stmt for stmt in calls)


def test_matching():
    row = dict(cau_hoi_chuan=Q, pham_vi_ap_dung={"khoa":"K76","he":"CHINH_QUY"})
    assert store.match(Q+" K76 hệ chính quy ạ", row)
    for suffix in ["", " K75 hệ chính quy", " K76", " K76 hệ chính quy và vừa làm vừa học",
                   " không K76 hệ chính quy"]:
        assert not store.match(Q+suffix, row)


@pytest.mark.parametrize("question", [
    "Sinh viên K75 có thể mượn phòng tự học buổi tối ở đâu",
    "Cho em hỏi, sinh viên k75 mượn phòng tự học buổi tối ở đâu với ạ?",
    "Buổi tối sinh viên K75 mượn phòng tự học ở đâu?",
    "Sinh viên K75 buổi tối mượn phòng tự học ở đâu?",
    "Thầy cô ơi, em muốn hỏi sinh viên K75 thì có thể mượn phòng tự học buổi tối ở đâu vậy ạ?",
    "Ad ơi, cho mình hỏi sinh viên K75 mượn phòng tự học buổi tối là ở đâu nhỉ?",
])
def test_room_variants(client, question):
    answer = "Đăng ký tại quầy hỗ trợ học tập."
    path, _ = submit(client, cau_hoi_chuan=ROOM, cau_tra_loi_chuan=answer, pham_vi_ap_dung=SCOPE)
    approve(client, path)
    response = client.post(ASK, json=dict(cau_hoi=question, doi_tuong="SINH_VIEN"))
    assert response.status_code == 200
    data = response.json()
    assert data["co_trang_thai"] == "DA_TRA_LOI" and data["loai_nguon_tra_loi"] == "CAN_BO_XAC_NHAN"
    assert data["noi_dung_cau_tra_loi"] == answer and not data["danh_sach_trich_dan"]
    assert client.conn.scalar(text("SELECT so_lan_su_dung FROM de_xuat_hoi_dap")) == 1


@pytest.mark.parametrize("question", [
    ROOM.replace("K75", "K76"), ROOM.replace("K75", ""), ROOM.replace("K75", "K75 và K76"),
    "Cho em hỏi sinh viên K75 xin giấy vay vốn ở đâu?",
    ROOM.replace("mượn", "trả"), ROOM.replace("buổi tối", "buổi sáng"),
    ROOM.replace("mượn", "không thể mượn"), ROOM.replace("phòng", "phòng 203"),
    ROOM.replace("K75", "K75 hệ chính quy"),
])
def test_room_rejects_wrong_scope_or_intent(client, question):
    path, _ = submit(client, cau_hoi_chuan=ROOM, pham_vi_ap_dung=SCOPE)
    approve(client, path)
    data = client.post(ASK, json=dict(cau_hoi=question, doi_tuong="SINH_VIEN")).json()
    assert data["co_trang_thai"] == "THIEU_CAN_CU" and not data["thong_tin_xac_nhan_can_bo"]
    assert client.conn.scalar(text("SELECT so_lan_su_dung FROM de_xuat_hoi_dap")) == 0


def test_ambiguous_room_answers(client):
    for question, answer in [(ROOM, "Quầy A"), ("Buổi tối sinh viên K75 mượn phòng tự học ở đâu?", "Quầy B")]:
        path, _ = submit(client, cau_hoi_chuan=question, cau_tra_loi_chuan=answer, pham_vi_ap_dung=SCOPE)
        approve(client, path)
    data = client.post(ASK, json=dict(cau_hoi=ROOM, doi_tuong="SINH_VIEN")).json()
    assert data["co_trang_thai"] == "THIEU_CAN_CU" and data["loai_nguon_tra_loi"] is None
    assert client.conn.scalar(text("SELECT sum(so_lan_su_dung) FROM de_xuat_hoi_dap")) == 0


def test_conversational_phrases_keep_conditions():
    row = dict(cau_hoi_chuan="Sinh viên K75 mượn phòng 203 sau 18 giờ", pham_vi_ap_dung=SCOPE)
    assert store.match("Xin hỏi, sinh viên K75 có thể mượn phòng 203 sau 18 giờ được không ạ?", row)
    for change in ["phòng 203 trước 18 giờ", "phòng 18 sau 203 giờ", "phòng 203 sau 19 giờ"]:
        assert not store.match("Sinh viên K75 mượn " + change, row)


def test_verified_file(client, cluster, tmp_path, monkeypatch):
    from ung_dung.tao_cau_tra_loi import xac_minh_tep_goc as verifier
    monkeypatch.setattr(verifier, "THU_MUC_DU_LIEU_MAC_DINH", tmp_path)
    pdf = tmp_path / "test.pdf"
    content = b"%PDF-1.4\n% test fixture\n%%EOF"
    pdf.write_bytes(content)
    with Session(cluster) as db:
        doc = m.TaiLieu(so_hieu="D7-TEST", tieu_de="Test", don_vi_ban_hanh="Test")
        pb = m.PhienBanTaiLieu(tai_lieu=doc, nhan_phien_ban="v1", ngay_ban_hanh=datetime.now().date(),
                                trang_thai_hieu_luc="DA_XAC_MINH_HIEU_LUC", trang_thai_xu_ly="HOAN_TAT")
        pb.tep_tin = m.TepTaiLieu(ten_tep_goc=pdf.name, loai_tep="pdf", duong_dan_luu="du_lieu/test.pdf",
                                    kich_thuoc_bytes=len(content), ma_bam_sha256=hashlib.sha256(content).hexdigest())
        pb.cac_doan = [m.DoanTaiLieu(thu_tu_doan=1, noi_dung="Nội dung thử", so_trang=1)]
        db.add(doc)
        db.commit()
    matches = client.get(BASE+"/tim-nguon?q=D7-TEST", headers=auth("review")).json()
    path, _ = submit(client, loai_kien_thuc="QUY_CHE", doan_ids=[matches[0]["doan_id"]], ngay_het_han=None)
    pdf.write_bytes(content.replace(b"test", b"edit"))
    approve(client, path, 422)
    pdf.write_bytes(content)
    approve(client, path)
    def ask():
        return client.post(ASK, json=dict(cau_hoi=Q, doi_tuong="SINH_VIEN")).json()
    assert ask()["loai_nguon_tra_loi"] == "CAN_BO_XAC_NHAN"
    pdf.write_bytes(content.replace(b"test", b"edit"))
    assert ask()["co_trang_thai"] == "THIEU_CAN_CU"
    assert client.conn.scalar(text("SELECT count(*) FROM trich_dan_tin_nhan")) == 0
