"""Chạy từ backend bằng python -B -X utf8 kiem_thu/chay_d8_doc_lap.py --ocr."""

# ruff: noqa: E402 -- chỉ nạp app sau khi kiểm tra môi trường test
import os
import subprocess
import sys
from io import BytesIO
from pathlib import Path

import pytest

if not os.getenv("D8_TEST_HOME") or os.getenv("BAT_OCR_PDF_SCAN") != "True":
    pytest.skip("Chỉ dùng cụm tạm D8 --ocr", allow_module_level=True)

from fastapi.testclient import TestClient
from PIL import Image, ImageDraw, ImageFont
from pypdf import PdfReader, PdfWriter
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError
from sqlalchemy.orm import Session
from ung_dung.vong_doi_tai_lieu import ocr, tep, xu_ly_ocr as service
from kiem_thu.test_vong_doi_tai_lieu_d8 import (
    BASE,
    app,
    ask,
    auth,
    pdf,
    post,
    preview,
    publish,
    upload,
)

pytest_plugins = ("kiem_thu.test_vong_doi_tai_lieu_d8",)

RAW = (
    "Số: 171O/QĐ-UTT\nHọc phí 12.500.000 đồng ngày 01/09/2026 cho K75 và K76, 3 tín chỉ, 8,5 điểm."
)
FIXED = "Số: 1710/QĐ-UTT\nSinh viên đăng ký mượn máy ảnh tại thư viện tầng bốn cho K76."
CODE = "1710/QĐ-UTT"
TEXT = "Thong bao ve viec ap dung quy dinh cua truong cho nam hoc moi."


def scan(hybrid=False, count=1):
    image = Image.new("RGB", (900, 220), "white")
    draw = ImageDraw.Draw(image)
    try:
        font = ImageFont.truetype("arial.ttf", 46)
    except OSError:
        font = ImageFont.load_default(size=46)
    draw.text((28, 35), "THÔNG BÁO K76", fill="black", font=font)
    draw.text((28, 110), "Học phí 2026", fill="black", font=font)
    raw = BytesIO()
    image.save(raw, format="PDF", resolution=150)
    out = PdfWriter()
    if hybrid:
        out.append(PdfReader(BytesIO(pdf(TEXT))))
    for _ in range(count):
        out.append(PdfReader(BytesIO(raw.getvalue())))
    file = BytesIO()
    out.write(file)
    return file.getvalue()


@pytest.fixture(scope="module", autouse=True)
def migration(cluster):
    directory = Path(__file__).resolve().parents[1] / "di_chuyen_du_lieu"
    with cluster.connect().execution_options(isolation_level="AUTOCOMMIT") as c:
        rights = text("""SELECT table_name,privilege_type FROM information_schema.table_privileges
            WHERE grantee='utt_app_runtime' AND table_schema='public' ORDER BY 1,2""")
        before = c.execute(rights).all()
        for name in ("up", "down", "up"):
            c.exec_driver_sql(
                (directory / f"d8_ocr_{name}.sql").read_text("utf8"),
                execution_options={"no_parameters": True},
            )
            assert c.scalar(text("SELECT to_regclass('d8.tac_vu_ocr') IS NOT NULL")) == (
                name == "up"
            )
            assert c.execute(rights).all() == before


class Stub:
    la_dich_vu_ngoai = False

    def __init__(self):
        self.calls = 0

    def read(self, png, timeout):
        assert png.startswith(b"\x89PNG") and timeout > 0
        self.calls += 1
        return ocr.Result(RAW, 81, ((1, 95), (2, 46)))


@pytest.fixture
def stub(client, monkeypatch):
    engine = Stub()
    monkeypatch.setattr(ocr, "engine", engine)
    # Tác vụ nền dùng cùng giao dịch ngoài với các route trong bài kiểm thử.
    monkeypatch.setattr(
        service,
        "PhienLamViecCSDL",
        lambda: Session(bind=client.conn, join_transaction_mode="create_savepoint"),
    )
    return engine


def state(c, path):
    r = c.get(BASE + path + "/ocr/tien-do", headers=auth("author"))
    assert r.status_code == 200, r.text
    return r.json()


def run(c, path, code=202):
    return post(c, path + "/ocr/chay", {}, code=code)


def patch(c, path, page=1, code=200, **data):
    r = c.patch(BASE + path + f"/ocr/trang/{page}", headers=auth("author"), json=data)
    assert r.status_code == code, r.text
    return r.json()


def test_rights(client):
    for table in ("lich_su_thao_tac", "dot_phat_hanh", "tac_vu_ocr", "doan"):
        assert not client.conn.scalar(text(f"SELECT has_table_privilege('d8.{table}','DELETE')"))
    assert not client.conn.scalar(
        text("SELECT has_column_privilege('d8.trang','van_ban_tho','UPDATE')")
    )
    assert client.conn.scalar(
        text("SELECT has_column_privilege('d8.trang','van_ban_hieu_dinh','UPDATE')")
    )


def test_flag_off():
    env = dict(os.environ, BAT_OCR_PDF_SCAN="False")
    subprocess.run(
        [
            sys.executable,
            "-B",
            "-c",
            "from fastapi.testclient import TestClient; from ung_dung.chinh import ung_dung as app; "
            "assert not any('/ocr/' in r.path for r in app.routes); "
            "assert TestClient(app).get('/api/v1/d8/tai-lieu/ocr/trang-thai').status_code==404",
        ],
        check=True,
        env=env,
    )


def test_hybrid(client, stub):
    path = upload(client, scan(True), CODE)
    a, b = state(client, path)["trang"]
    assert (a["nguon_trich_xuat"], a["trang_thai_ocr"]) == ("TEXT_PDF", "KHONG_CAN")
    assert b["trang_thai_ocr"] == "CHO_OCR" and stub.calls == 0
    assert run(client, path)["so_trang"] == [2]
    result = state(client, path)
    assert result["tac_vu"]["so_trang_xong"] == 1 and stub.calls == 1
    assert result["trang"][1]["trang_thai_ocr"] == "CAN_SOAT" and not result["lech_so_hieu"]
    patch(client, path, code=409, da_soat=True)
    patch(client, path, 2, van_ban_hieu_dinh=FIXED, da_soat=True)
    assert client.conn.scalar(text("SELECT van_ban_tho FROM d8.trang WHERE so_trang=1")) == TEXT
    assert client.conn.scalar(text("SELECT noi_dung FROM d8.doan WHERE so_trang=1")) == TEXT
    run(client, path, 409)
    post(client, path + "/gui-duyet", dict(phien_ban=2))
    view = preview(client, path)
    post(
        client,
        path + "/duyet-phat-hanh",
        dict(phien_ban=view["phien_ban"], preview_hash=view["preview_hash"]),
        "review",
    )
    hits = client.post(
        BASE + "/kiem-tra-pdf",
        headers=auth("author"),
        files={
            "tep": ("new.pdf", pdf("Muon may anh thu vien tang bon nam nay"), "application/pdf")
        },
    )
    assert hits.json()["goi_y"][0]["id"] == path[1:]


def test_access(client, stub, monkeypatch):
    path = upload(client, scan(), CODE, pham_vi_truy_cap="NOI_BO_CAN_BO")
    url = BASE + path + "/ocr"
    for target in (url + "/trang/1/anh", url + "/tien-do", BASE + "/ocr/trang-thai"):
        assert client.get(target, headers=auth("guest")).status_code == 403
    post(client, path + "/ocr/chay", {}, "guest", 403)
    post(client, path + "/ocr/chay", {}, "review", 403)
    assert client.get(url + "/trang/0/anh", headers=auth("author")).status_code == 404
    img = client.get(url + "/trang/1/anh", headers=auth("author"))
    assert img.status_code == 200 and img.content.startswith(b"\x89PNG")
    stub.la_dich_vu_ngoai = True
    run(client, path, 403)
    monkeypatch.setattr(ocr.cfg, "DONG_BANG_KHO_TRI_THUC", True)
    run(client, path, 503)
    patch(client, path, code=503, da_soat=True)
    assert stub.calls == 0


def test_overlap_and_limits(client, stub, monkeypatch):
    path = upload(client, scan(count=2), CODE)
    monkeypatch.setattr(ocr.cfg, "OCR_MAX_TRANG", 1)
    jobs = []
    worker = service.work
    monkeypatch.setattr(service, "work", lambda *args: jobs.append(args))
    assert run(client, path)["so_trang"] == [1]
    run(client, path, 409)
    assert state(client, path)["trang"][0]["trang_thai_ocr"] == "DANG_OCR"
    worker(*jobs.pop())
    assert run(client, path)["so_trang"] == [2]
    worker(*jobs.pop())
    assert stub.calls == 2


@pytest.mark.parametrize("failure", [TimeoutError, RuntimeError])
def test_retry(client, stub, monkeypatch, failure):
    path = upload(client, scan(), CODE)

    def fail(*args):
        raise failure("do-not-leak")

    with monkeypatch.context() as ctx:
        ctx.setattr(stub, "read", fail)
        run(client, path)
    result = state(client, path)
    assert result["trang"][0]["trang_thai_ocr"] == "LOI_OCR"
    assert result["tac_vu"]["so_trang_loi"] == 1 and "do-not-leak" not in str(result)
    assert client.conn.scalar(text("SELECT count(*) FROM public.doan_tai_lieu")) == 1
    run(client, path)
    assert state(client, path)["trang"][0]["trang_thai_ocr"] == "CAN_SOAT"


def test_electronic(client, stub):
    path = upload(client, TEXT)
    run(client, path, 409)
    assert publish(client, path)["dot_id"] and stub.calls == 0


def test_unprocessed_pages_and_expired_task(client, stub, monkeypatch):
    path = upload(client, scan(count=2), CODE)
    post(client, path + "/gui-duyet", dict(phien_ban=1))
    view = preview(client, path)
    refused = post(
        client,
        path + "/duyet-phat-hanh",
        dict(phien_ban=2, preview_hash=view["preview_hash"], da_ra_soat_scan=True),
        "review",
        409,
    )
    assert "1, 2" in refused["detail"]
    post(client, path + "/yeu-cau-sua", dict(phien_ban=2, ly_do="OCR"), "review")
    jobs = []
    worker = service.work
    monkeypatch.setattr(service, "work", lambda *args: jobs.append(args))
    run(client, path)
    # Mô phỏng hết hạn bằng đồng hồ của worker trong giao dịch test.
    with monkeypatch.context() as ctx:
        clock = iter([0, 10000])
        ctx.setattr(service, "monotonic", lambda: next(clock))
        worker(*jobs.pop())
    result = state(client, path)
    assert result["tac_vu"]["so_trang_loi"] == 2 and stub.calls == 0
    assert all(p["trang_thai_ocr"] == "LOI_OCR" for p in result["trang"])


def test_render_limit(client, stub, monkeypatch):
    path = upload(client, scan(), CODE)
    monkeypatch.setattr(ocr.cfg, "OCR_MAX_PIXELS", 100000)
    run(client, path)
    assert state(client, path)["trang"][0]["trang_thai_ocr"] == "LOI_OCR"
    assert stub.calls == 0


def test_review_publish_and_cite(client, stub):
    data = scan()
    inspection = client.post(
        BASE + "/kiem-tra-pdf",
        headers=auth("author"),
        files={"tep": ("scan.pdf", data, "application/pdf")},
    )
    assert (
        inspection.status_code == 200 and inspection.json()["tong_so_doan"] == 0 and stub.calls == 0
    )
    path = upload(client, data, CODE)
    run(client, path)
    result = state(client, path)
    page = result["trang"][0]
    assert result["lech_so_hieu"] and page["diem_tin_cay_ocr"] == 81
    assert {a["nhan"] for a in page["canh_bao_thuc_the"]} >= {
        "SO_HIEU",
        "SO_TIEN",
        "NGAY_THANG",
        "MA_KHOA",
        "DIEM_TIN_CHI",
        "TIN_CAY_THAP",
    }
    assert {a["gia_tri"] for a in page["canh_bao_thuc_the"] if a["nhan"] == "MA_KHOA"} == {
        "K75",
        "K76",
    }
    post(client, path + "/gui-duyet", dict(phien_ban=1))
    stale = preview(client, path)

    def approve(view, h, code):
        return post(
            client,
            path + "/duyet-phat-hanh",
            dict(phien_ban=view["phien_ban"], preview_hash=h, da_ra_soat_scan=True),
            "review",
            code,
        )

    assert "1" in approve(stale, stale["preview_hash"], 409)["detail"]
    post(client, path + "/yeu-cau-sua", dict(phien_ban=2, ly_do="OCR"), "review")
    before = preview(client, path)
    updated = patch(client, path, van_ban_hieu_dinh=FIXED)
    assert (
        not updated["lech_so_hieu"]
        and updated["trang"][0]["van_ban_ocr_tho"] == page["van_ban_ocr_tho"]
    )
    assert before["preview_hash"] != preview(client, path)["preview_hash"]
    with pytest.raises(DBAPIError), client.conn.begin_nested():
        client.conn.execute(text("UPDATE d8.trang SET van_ban_ocr_tho='bad'"))
    reviewed = patch(client, path, da_soat=True)
    assert reviewed["trang"][0]["nguoi_soat_ocr_id"] and reviewed["trang"][0]["thoi_gian_soat_ocr"]
    assert (
        client.conn.scalar(
            text("SELECT count(*) FROM d8.lich_su_thao_tac WHERE hanh_dong='SOAT_OCR'")
        )
        == 1
    )
    post(client, path + "/gui-duyet", dict(phien_ban=reviewed["phien_ban"]))
    view = preview(client, path)
    approve(view, stale["preview_hash"], 409)
    doc = approve(view, view["preview_hash"], 200)
    assert doc["sha256"] == inspection.json()["sha256"]
    patch(client, path, code=409, van_ban_hieu_dinh="bad")
    answer = ask(client, "Mượn máy ảnh thư viện tầng bốn ở đâu?")
    assert answer["phien_ban_d8_id"] == doc["id"] and "máy ảnh" in answer["noi_dung_cau_tra_loi"]
    assert answer["danh_sach_trich_dan"][0]["so_trang"] == 1
    suggestions = client.post(
        BASE + "/kiem-tra-pdf",
        headers=auth("author"),
        files={
            "tep": ("new.pdf", pdf("Muon may anh thu vien tang bon nam nay"), "application/pdf")
        },
    ).json()["goi_y"]
    assert suggestions[0]["id"] == doc["id"]


def test_real_engine(monkeypatch, tmp_path):
    monkeypatch.setattr(tep, "ROOT", tmp_path)
    c = TestClient(app)
    try:
        status = c.get(BASE + "/ocr/trang-thai", headers=auth("author"))
        assert status.status_code == 200
        if not status.json()["tesseract_san_sang"]:
            pytest.skip("Thiếu Tesseract cục bộ hoặc gói vie, PyMuPDF, Pillow.")
        path = upload(c, scan(), "REAL-OCR")
        run(c, path)
        result = state(c, path)
        page = result["trang"][0]
        assert page["trang_thai_ocr"] == "CAN_SOAT", result
        assert "2026" in page["van_ban_ocr_tho"] and page["diem_tin_cay_ocr"] > 0
    finally:
        c.close()
