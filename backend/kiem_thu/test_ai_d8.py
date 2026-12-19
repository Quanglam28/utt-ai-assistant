"""D8-AI trên PostgreSQL tạm và HTTP giả lập, không dùng key hay dịch vụ thật."""

# ruff: noqa: E402
import json
import os
import subprocess
import sys
from pathlib import Path

import httpx
import pytest

if not os.getenv("D8_TEST_HOME") or os.getenv("BAT_D8_AI") != "True":
    pytest.skip("Chỉ chạy bằng chay_d8_doc_lap.py --ai", allow_module_level=True)

from sqlalchemy import text
from sqlalchemy.exc import DBAPIError
from ung_dung.cau_hinh.cai_dat import lay_cau_hinh
from ung_dung.vong_doi_tai_lieu import (
    ai_adapter as ai,
    ai_nghiep_vu as service,
    goi_y,
    kho,
)
from kiem_thu.test_vong_doi_tai_lieu_d8 import (
    BASE,
    OLD,
    A,
    auth,
    post,
    pdf,
    preview,
    publish,
    submit,
    upload,
    proposal,
)

pytest_plugins = ("kiem_thu.test_vong_doi_tai_lieu_d8",)
cfg = lay_cau_hinh()
AI = "/ai/phan-tich-qa"
STATUS = BASE + "/ai/trang-thai"
KEY = "synthetic-for-d8-tests"
EMAIL = "student@example.test"


@pytest.fixture(scope="module", autouse=True)
def migration(cluster):
    directory = Path(__file__).resolve().parents[1] / "di_chuyen_du_lieu"
    with cluster.connect().execution_options(isolation_level="AUTOCOMMIT") as db:
        rights = text("""SELECT table_name,privilege_type FROM information_schema.table_privileges
            WHERE grantee='utt_app_runtime' AND table_schema='public' ORDER BY 1,2""")
        before = db.execute(rights).all()
        for name in ("d8_ocr_up", "d8_ai_up", "d8_ai_down", "d8_ai_up"):
            db.exec_driver_sql(
                (directory / f"{name}.sql").read_text("utf8"),
                execution_options={"no_parameters": True},
            )
            assert db.scalar(
                text("""SELECT count(*) FROM information_schema.columns
                WHERE table_schema='d8' AND table_name='tac_dong_qa' AND column_name='nhan_ai'""")
            ) == int(name == "d8_ai_up")
            assert db.execute(rights).all() == before


class Fake:
    def __init__(self):
        self.requests = []
        self.data = []
        self.errors = []
        self.invalid = False

    def respond(self, request):
        self.requests.append(request)
        body = json.loads(request.content)
        gemini = "contents" in body
        if self.errors:
            value = self.errors.pop(0)
            if value == "timeout":
                raise httpx.ReadTimeout("mock")
            if isinstance(value, int):
                return httpx.Response(value)
            result = value
        else:
            prompt = (
                body["contents"][0]["parts"][0]["text"]
                if gemini
                else body["messages"][0]["content"]
            )
            data = json.loads(prompt.split("\n")[-1])
            self.data.append(data)
            if isinstance(data, dict):
                result = json.dumps(
                    {"thu_tu": list(reversed(range(len(data["ung_vien"]))))}
                )
            else:
                result = json.dumps(
                    {
                        "ket_qua": [
                            dict(
                                stt=i,
                                nhan_ai=service.LABELS[2 - i % 3],
                                ly_do_ai="Đối chiếu Điều 12",
                                so_trang_doi_chieu_ai=item["doan_moi"][0]["trang"],
                                trich_dan_doan_moi_ai="Bịa"
                                if self.invalid
                                else item["doan_moi"][0]["text"][:35],
                                do_tin_cay_ai=92,
                            )
                            for i, item in enumerate(data)
                        ]
                    }
                )
        if gemini:
            return httpx.Response(
                200, json={"candidates": [{"content": {"parts": [{"text": result}]}}]}
            )
        return httpx.Response(200, json={"choices": [{"message": {"content": result}}]})


@pytest.fixture(autouse=True)
def fake(monkeypatch, tmp_path):
    stub = Fake()
    monkeypatch.setattr(
        httpx.HTTPTransport,
        "handle_request",
        lambda self, request: stub.respond(request),
    )
    monkeypatch.setattr(cfg, "GEMINI_API_KEY", KEY)
    monkeypatch.setattr(cfg, "OLLAMA_BASE_URL", "http://localhost:11434")
    limiter = ai.lay_bo_kiem_soat_han_muc()
    monkeypatch.setattr(limiter, "duong_dan_tep_shared", str(tmp_path / "quota.json"))
    monkeypatch.setattr(limiter, "duong_dan_khoa", str(tmp_path / "quota.lock"))
    yield stub
    limiter.dat_lai_thong_ke()


def test_migration_and_grants(client):
    for field, allowed in (
        ("ly_do_ai", True),
        ("nhan_ai", True),
        ("trang_thai", False),
        ("dot_id", False),
    ):
        assert (
            client.conn.scalar(
                text(
                    f"SELECT has_column_privilege('d8.tac_dong_qa','{field}','UPDATE')"
                )
            )
            is allowed
        )
    assert not client.conn.scalar(
        text("SELECT has_table_privilege('d8.tac_dong_qa','DELETE')")
    )
    assert not client.conn.scalar(
        text("SELECT has_table_privilege('public.kho_hoi_dap','UPDATE')")
    )
    path = upload(client, kind=kho.FULL, old=OLD)
    post(client, path + AI, {})
    for invalid in ("nhan_ai='X'", "do_tin_cay_ai=101", "so_trang_doi_chieu_ai=0"):
        with pytest.raises(DBAPIError), client.conn.begin_nested():
            client.conn.execute(text("UPDATE d8.tac_dong_qa SET " + invalid))


def test_disabled(monkeypatch, client, fake):
    subprocess.run(
        [
            sys.executable,
            "-B",
            "-c",
            "from fastapi.testclient import TestClient; from ung_dung.chinh import ung_dung; "
            "c=TestClient(ung_dung); "
            f"assert c.get('{STATUS}').status_code==404; "
            f"assert c.post('{BASE}/{OLD}{AI}').status_code==404; "
            "assert not any('/ai/' in r.path for r in ung_dung.routes)",
        ],
        env=dict(os.environ, BAT_D8_AI="False"),
        check=True,
    )
    monkeypatch.setattr(cfg, "BAT_D8_AI", False)
    docs = seed(client)
    pages = [dict(so_trang=1, van_ban=QUERY)]
    ranked = goi_y.suggest(client.conn, pages, docs, lambda *_: pytest.fail("AI tắt"))
    assert ranked == goi_y.suggest(client.conn, pages, docs) and ranked
    assert "nguon_xep_hang" not in inspect_pdf(client)
    assert not fake.requests


QUERY = "Thay the 101/QD-UTT. Nghi hoc tam thoi cho sinh vien " + EMAIL


def seed(c):
    for i, title in enumerate(
        [
            "nghi hoc tam thoi",
            "bao luu ket qua hoc tap sinh vien",
            "nghi hoc tam thoi sinh vien",
            "nghi hoc tam thoi sinh vien noi bo",
        ]
    ):
        path = upload(
            c,
            number=f"{101 + i}/QD-UTT",
            body=A + f" so {i}",
            tieu_de=title,
            pham_vi_truy_cap="NOI_BO_CAN_BO" if i == 3 else "CONG_KHAI",
        )
        publish(c, path)
    return c.get(BASE + "/", headers=auth("author")).json()


def inspect_pdf(c, access="CONG_KHAI", content=None):
    r = c.post(
        BASE + "/kiem-tra-pdf",
        headers=auth("author"),
        files={"tep": ("demo.pdf", content or pdf(QUERY), "application/pdf")},
        data={"pham_vi_truy_cap": access} if access else {},
    )
    assert r.status_code == 200, r.text
    return r.json()


def test_reupload_internal(client, fake):
    seed(client)
    content = pdf(QUERY)
    upload(client, body=content, pham_vi_truy_cap="NOI_BO_CAN_BO")
    result = inspect_pdf(client, content=content)
    assert result["ghi_chu_ai"] == service.BLOCK and not fake.requests


def test_eight_public_candidates(fake):
    docs = [
        dict(
            id=i,
            so_hieu=str(i),
            tieu_de=f"Tiêu đề {i}",
            pham_vi_truy_cap="NOI_BO" if i == 0 else "CONG_KHAI",
        )
        for i in range(12)
    ]
    rank = service.make_rerank(docs, "CONG_KHAI", {})
    scores = rank(QUERY, {i: 12 - i for i in range(12)})
    assert len(fake.data[0]["ung_vien"]) == 8 and "Tiêu đề 0" not in str(fake.data)
    assert sorted(scores, key=scores.get, reverse=True) == [
        0,
        8,
        7,
        6,
        5,
        4,
        3,
        2,
        1,
        9,
        10,
        11,
    ]


def test_rerank(client, fake):
    docs = seed(client)
    path = upload(
        client,
        number="105/QD",
        body=A + " moi",
        kind=kho.FULL,
        old=next(d["id"] for d in docs if d["so_hieu"] == "104/QD-UTT"),
        pham_vi_truy_cap="NOI_BO_CAN_BO",
    )
    publish(client, path)
    baseline = inspect_pdf(client, None)
    assert not fake.requests and baseline["nguon_xep_hang"] == "BM25_FALLBACK"
    result = inspect_pdf(client)
    assert result["nguon_xep_hang"] == "AI_RERANK"
    assert [r["so_hieu"] for r in result["goi_y"]] == [
        "101/QD-UTT",
        "102/QD-UTT",
        "103/QD-UTT",
    ]
    assert result["goi_y"][0]["cach_khop"] == "SO_HIEU"
    assert EMAIL not in str(fake.data)
    assert len(fake.data[0]["ung_vien"]) == 2
    assert fake.requests[0].extensions["timeout"]["read"] <= 6
    assert KEY not in str(fake.requests[0].url)
    assert fake.requests[0].headers["x-goog-api-key"] == KEY


@pytest.mark.parametrize(
    "failure", ["timeout", 429, "{bad", '{"thu_tu":[0,0]}', "no_key"]
)
def test_fallback(client, monkeypatch, fake, failure):
    seed(client)
    baseline = inspect_pdf(client, "NOI_BO_CAN_BO")
    assert not fake.requests
    if failure == "no_key":
        monkeypatch.setattr(cfg, "GEMINI_API_KEY", "tam_thoi_chua_co_key")
    else:
        fake.errors = [failure]
    result = inspect_pdf(client)
    assert result["goi_y"] == baseline["goi_y"]
    assert result["nguon_xep_hang"] == "BM25_FALLBACK" and result["ghi_chu_ai"]
    assert len(fake.requests) == int(failure != "no_key")


def test_preview_and_publish(client, fake):
    path = upload(client, kind=kho.FULL, old=OLD)
    body = submit(client, path)
    before = preview(client, path)
    assert before["tac_dong_qa_ai"] == []
    result = post(client, path + AI, {}, "review")
    assert result["thong_ke"] == dict.fromkeys(service.LABELS, 1)
    assert [r["nhan_ai"] for r in result["tac_dong_qa_ai"]] == list(service.LABELS)
    assert (
        len(fake.requests) == 1 and fake.requests[0].extensions["timeout"]["read"] <= 18
    )
    assert any("Bản cũ" in r["nguon_cu"] for r in fake.data[0])
    after = preview(client, path)
    assert after["preview_hash"] == before["preview_hash"] == result["preview_hash"]
    assert after["tac_dong_qa_ai"] == result["tac_dong_qa_ai"]
    assert client.conn.scalar(text("SELECT count(*) FROM d8.dot_phat_hanh")) == 0
    assert (
        client.conn.scalar(
            text("""SELECT count(*) FROM d8.lich_su_thao_tac
      WHERE hanh_dong='PHAN_TICH_QA_AI' AND chi_tiet LIKE 'gemini%3 QA'""")
        )
        == 1
    )
    post(client, path + "/duyet-phat-hanh", body, "boss")
    post(client, path + AI, {}, code=409)
    assert (
        client.conn.scalar(
            text("SELECT count(*) FROM d8.tac_dong_qa WHERE dot_id IS NOT NULL")
        )
        == 3
    )
    assert not client.conn.scalar(
        text("SELECT count(*) FROM d8.tac_dong_qa WHERE trang_thai<>'CHO_RA_SOAT'")
    )
    assert preview(client, path)["tac_dong_qa_ai"] == result["tac_dong_qa_ai"]


def test_d7_repeat_and_stale(client, fake):
    proposal(client)
    path = upload(client, kind=kho.FULL, old=OLD)
    for _ in range(2):
        assert len(post(client, path + AI, {}, "boss")["tac_dong_qa_ai"]) == 4
    assert client.conn.scalar(text("SELECT count(*) FROM d8.tac_dong_qa")) == 4
    client.conn.execute(text("UPDATE de_xuat_hoi_dap SET phien_ban=phien_ban+1"))
    assert not preview(client, path)["tac_dong_qa_ai"]
    fake.invalid = True
    post(client, path + AI, {}, code=502)
    assert not preview(client, path)["tac_dong_qa_ai"]


def test_change_during_http(client, monkeypatch, fake):
    proposal(client)
    path = upload(client, kind=kho.FULL, old=OLD)
    respond = fake.respond

    def change(request):
        client.conn.execute(text("UPDATE de_xuat_hoi_dap SET phien_ban=phien_ban+1"))
        return respond(request)

    monkeypatch.setattr(fake, "respond", change)
    post(client, path + AI, {}, code=409)
    assert not preview(client, path)["tac_dong_qa_ai"]
    assert not client.conn.scalar(
        text(
            "SELECT count(*) FROM d8.lich_su_thao_tac WHERE hanh_dong='PHAN_TICH_QA_AI'"
        )
    )


def test_secondary_source(cluster):
    # Giao dịch admin chỉ trong cụm tạm, tự hoàn tác khi đóng kết nối.
    with cluster.connect() as db:
        key = db.scalar(text("SELECT ma_qa FROM public.kho_hoi_dap LIMIT 1"))
        assert service.sources(db, [key], False)[key]["safe"]
        db.execute(
            text("""WITH t AS (
            INSERT INTO public.tai_lieu(ma_tai_lieu,so_hieu,tieu_de,don_vi_ban_hanh,
              pham_vi_truy_cap,la_thu_nghiem,da_xoa)
            VALUES(gen_random_uuid(),'INT','Nội bộ','UTT','NOI_BO_CAN_BO',false,false)
            RETURNING ma_tai_lieu)
            INSERT INTO public.hoi_dap_nguon(ma_lien_ket,qa_id,tai_lieu_id)
            SELECT gen_random_uuid(),:id,ma_tai_lieu FROM t"""),
            {"id": key},
        )
        assert not service.sources(db, [key], False)[key]["safe"]


def test_policy(client, monkeypatch, fake):
    path = upload(client, kind=kho.FULL, old=OLD, pham_vi_truy_cap="NOI_BO_GIANG_VIEN")
    post(client, path + AI, {}, "guest", 403)
    assert client.get(STATUS, headers=auth("guest")).status_code == 403
    assert service.BLOCK in str(post(client, path + AI, {}, code=403))
    monkeypatch.setattr(cfg, "DONG_BANG_KHO_TRI_THUC", True)
    post(client, path + AI, {}, code=503)
    monkeypatch.setattr(cfg, "DONG_BANG_KHO_TRI_THUC", False)
    monkeypatch.setattr(cfg, "D8_AI_NHA_CUNG_CAP", "ollama")
    monkeypatch.setattr(cfg, "D8_AI_BASE_URL", "http://example.test:11434/v1")
    assert not ai.status()["san_sang"] and not fake.requests
    monkeypatch.setattr(cfg, "D8_AI_BASE_URL", "")
    post(client, path + AI, {})
    assert fake.requests[0].url.host == "127.0.0.1"
    assert "authorization" not in fake.requests[0].headers


def test_mask_and_limits(client, fake, monkeypatch):
    path = upload(client, body=A + " 0901234567 " + EMAIL, kind=kho.FULL, old=OLD)
    monkeypatch.setattr(cfg, "D8_AI_MAX_QA", 2)
    assert len(post(client, path + AI, {})["tac_dong_qa_ai"]) == 2
    assert len(post(client, path + AI + "?offset=2", {})["tac_dong_qa_ai"]) == 1
    assert len(preview(client, path)["tac_dong_qa_ai"]) == 3
    assert EMAIL not in str(fake.data) and "0901234567" not in str(fake.data)
    assert (
        service.clean("MSSV: 72DCTT12345 012345678901 +84 912 345 678", 100).count(
            "[ẨN]"
        )
        >= 2
    )


@pytest.mark.parametrize("name", ["gemini", "groq", "openrouter", "openai_compatible"])
def test_provider(client, monkeypatch, fake, name):
    monkeypatch.setattr(cfg, "D8_AI_NHA_CUNG_CAP", name)
    if name == "openai_compatible":
        monkeypatch.setattr(cfg, "D8_AI_BASE_URL", ai.BASES["groq"])
    attr = ("OPENAI" if name == "openai_compatible" else name.upper()) + "_API_KEY"
    monkeypatch.setattr(cfg, attr, "dien_api_key_cua_ban_vao_day")
    assert not ai.status()["san_sang"]
    monkeypatch.setattr(cfg, attr, KEY)
    r = client.get(STATUS, headers=auth("review"))
    assert r.status_code == 200 and KEY not in r.text and r.json()["da_co_key"]
    fake.errors = ["{}"]
    assert ai.provider().generate("mock", 6) == "{}"
    if name != "gemini":
        assert fake.requests[0].url.path.endswith("/chat/completions")
        assert fake.requests[0].headers["authorization"] == "Bearer " + KEY
    for field in ("D8_AI_MODEL_DU_PHONG", "D8_AI_MODEL"):
        monkeypatch.setattr(cfg, field, "paid-only")
        with pytest.raises(ai.AiError):
            ai.provider()
        monkeypatch.setattr(cfg, field, "")
    assert len(fake.requests) == 1


def test_cooldown(monkeypatch, fake):
    monkeypatch.setattr(cfg, "D8_AI_MODEL_DU_PHONG", "gemini-3.5-flash-lite")
    fake.errors = [429, "{}"]
    provider = ai.provider()
    assert (
        provider.generate("test", 6) == "{}"
        and provider.model_hien_tai == "gemini-3.5-flash-lite"
    )
    assert ai.status()["han_muc"]["trang_thai"] == "TAM_DUNG_429"
    with pytest.raises(ai.AiError):
        ai.provider().generate("test", 6)
    assert len(fake.requests) == 2


@pytest.mark.parametrize("name", ["rpm_toi_da", "rpd_toi_da", "tpm_toi_da"])
def test_quota(monkeypatch, fake, name):
    monkeypatch.setattr(ai.lay_bo_kiem_soat_han_muc(), name, 1)
    fake.errors = ["{}"]
    if name != "tpm_toi_da":
        ai.provider().generate("test", 6)
    with pytest.raises(ai.AiError) as exc:
        ai.provider().generate("test", 6)
    assert exc.value.status == 429 and len(fake.requests) == int(name != "tpm_toi_da")
