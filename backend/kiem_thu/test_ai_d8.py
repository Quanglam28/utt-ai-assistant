"""D8-AI trên PostgreSQL tạm và HTTP giả lập, không dùng key hay dịch vụ thật."""

# ruff: noqa: E402
import json
import os
import re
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
    dieu_phoi,
    nguon_chat,
    tep,
    goi_y,
    kho,
)
from kiem_thu.test_vong_doi_tai_lieu_d8 import (
    ASK,
    CHUNK,
    BASE,
    OLD,
    A,
    Q,
    ask,
    auth,
    post,
    pdf,
    preview,
    publish,
    submit,
    undo,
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
            if value == "network":
                raise httpx.ConnectError("mock")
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
    monkeypatch.setattr(cfg, "BAT_D8_AI_CHAT_TAI_LIEU", False)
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
    assert (
        fake.requests[0].extensions["timeout"]["read"]
        <= cfg.D8_AI_TIMEOUT_RERANK_GIAY
        == 12
    )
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
        len(fake.requests) == 1
        and fake.requests[0].extensions["timeout"]["read"]
        <= cfg.D8_AI_TIMEOUT_QA_GIAY
        == 22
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
    monkeypatch.setattr(cfg, "D8_AI_MODEL", "gemini-3.8-flash")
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


CHAT = "BAT_D8_AI_CHAT_TAI_LIEU"
ANSWER = "Mượn phòng tự học buổi tối tại nhà A qua cổng đăng ký điện tử."
VALID = json.dumps(dict(du_can_cu=True, cac_y=[ANSWER]))


def chat_data(fake):
    (request,) = fake.requests
    prompt = json.loads(request.content)["contents"][0]["parts"][0]["text"]
    return json.loads(prompt.splitlines()[-1])


def test_chat_public(client, fake, monkeypatch):
    doc = publish(client, upload(client))
    original = ask(client)
    assert not fake.requests and not getattr(cfg, CHAT)
    assert original["nguon_sinh_tra_loi"] == "D8_TRICH_DOAN_GOC"
    assert original["noi_dung_cau_tra_loi"] == A
    monkeypatch.setattr(cfg, CHAT, True)
    fake.errors = [VALID]
    result = ask(client)
    assert result["nguon_sinh_tra_loi"] == "D8_AI_CHAT"
    assert result["noi_dung_cau_tra_loi"] == ANSWER + "\n\nNguồn: Phong hoc (NEW)."
    assert result["sha256_d8"] == original["sha256_d8"] == doc["sha256"]
    assert result["phien_ban_d8_id"] == doc["id"]
    (ref,) = result["danh_sach_trich_dan"]
    (before,) = original["danh_sach_trich_dan"]
    assert ref == dict(before, ma_trich_dan=ref["ma_trich_dan"])
    assert ref["doan_trich_yeu"] == A and ref["so_trang"] == 1
    assert client.conn.execute(
        text("""SELECT t.noi_dung, d.doan_trich_yeu, d.so_trang
        FROM public.tin_nhan t JOIN d8.trich_dan_tin_nhan d ON d.tin_nhan_id=t.ma_tin_nhan
        WHERE d.id=:id"""),
        {"id": ref["ma_trich_dan"]},
    ).one() == (result["noi_dung_cau_tra_loi"], A, 1)
    assert chat_data(fake) == dict(
        cau_hoi=Q,
        doan_trich=[dict(so_hieu="NEW", tieu_de="Phong hoc", so_trang=1, noi_dung=A)],
    )
    assert "gemini-3.5-flash-lite:generateContent" in fake.requests[0].url.path
    assert (
        fake.requests[0].extensions["timeout"]["read"]
        <= cfg.D8_AI_TIMEOUT_CHAT_GIAY
        == 12
    )


def test_chat_guards(client, fake, monkeypatch):
    publish(client, upload(client))
    monkeypatch.setattr(cfg, CHAT, True)
    for flag in (
        "BAT_D8_AI",
        "BAT_QUAN_LY_VONG_DOI_TAI_LIEU",
        "D8_AI_CHI_GOI_FREE_TIER",
    ):
        with monkeypatch.context() as m:
            m.setattr(cfg, flag, False)
            assert ask(client)["noi_dung_cau_tra_loi"] == A
    assert not ask(client, "Thiên thạch ngoài vũ trụ?")["nguon_sinh_tra_loi"]
    assert not fake.requests


def test_chat_private(client, fake, monkeypatch):
    publish(client, upload(client, pham_vi_truy_cap="NOI_BO_CAN_BO"))
    monkeypatch.setattr(cfg, CHAT, True)
    assert not ask(client)["phien_ban_d8_id"]
    result = client.post(ASK, headers=auth("boss"), json=dict(cau_hoi=Q)).json()
    assert result["nguon_sinh_tra_loi"] == "D8_TRICH_DOAN_GOC"
    assert result["noi_dung_cau_tra_loi"] == A and not fake.requests


def test_chat_mask_and_mixed_sources(client, fake, monkeypatch):
    doc = publish(client, upload(client))
    source = kho.version(client.conn, doc["id"])
    chunk = dict(phien_ban_id=source["id"], so_trang=1, noi_dung=A)
    private = dict(source, pham_vi_truy_cap="NOI_BO")
    monkeypatch.setattr(cfg, CHAT, True)
    chat = service.tong_hop_tra_loi_chat_tu_tai_lieu
    assert chat(Q, [(source, chunk), (private, chunk)]) is None and not fake.requests
    pii = [EMAIL, "+84 912 345 678", "72DCTT12345", "CCCD: 012 345 678 901"]
    fake.errors = [json.dumps(dict(du_can_cu=False, cac_y=[]))]
    assert "chưa đủ" in chat(Q + " " + " / ".join(pii), [(source, chunk)])
    assert chat_data(fake)["cau_hoi"] == Q + " " + " / ".join(["[ẨN]"] * 4)


@pytest.mark.parametrize(
    "failure",
    [
        "timeout",
        "network",
        429,
        "no_key",
        "",
        "{bad",
        '{"du_can_cu":true,"cac_y":[]}',
        json.dumps(dict(du_can_cu=True, cac_y=["Phí 500.000 đồng."])),
        json.dumps(dict(du_can_cu=True, cac_y=[ANSWER], so_trang=99)),
    ],
)
def test_chat_fallback(client, fake, monkeypatch, failure):
    publish(client, upload(client))
    monkeypatch.setattr(cfg, CHAT, True)
    if failure == "no_key":
        monkeypatch.setattr(cfg, "GEMINI_API_KEY", "")
    else:
        fake.errors = [failure]
    result = ask(client)
    assert result["nguon_sinh_tra_loi"] == "D8_TRICH_DOAN_GOC"
    assert (
        result["noi_dung_cau_tra_loi"]
        == result["danh_sach_trich_dan"][0]["doan_trich_yeu"]
        == A
    )
    assert len(fake.requests) == int(failure != "no_key")


def test_chat_revoked_during_request(client, fake, monkeypatch):
    doc = publish(client, upload(client))
    monkeypatch.setattr(cfg, CHAT, True)
    respond = fake.respond

    def revoke(request):
        undo(client, doc)
        return respond(request)

    monkeypatch.setattr(fake, "respond", revoke)
    fake.errors = [VALID]
    result = ask(client)
    assert not result["phien_ban_d8_id"] and result["noi_dung_cau_tra_loi"] != ANSWER
    assert len(fake.requests) == 1


def follow(client, result, q="xem nguồn"):
    reply = ask(client, q, khoa_phien=result["khoa_phien"])
    assert reply["nguon_sinh_tra_loi"] == "XEM_NGUON"
    return reply["noi_dung_cau_tra_loi"]


def document_url(client, key):
    doc = kho.version(client.conn, key)
    return f"{nguon_chat.ROOT}/tai-lieu/{doc['tai_lieu_id']}/phien-ban/{key}"


def test_source_d8(client, fake, monkeypatch):
    path = upload(client)
    url = document_url(client, path[1:])
    assert client.get(url).status_code == 404
    monkeypatch.setattr(cfg, CHAT, True)
    assert client.get(url).status_code == 404
    doc = publish(client, path)
    fake.errors = [VALID]
    result = ask(client)
    for q in (
        "tôi muốn xem nguồn",
        "CHO TÔI XIN NGUỒN!",
        "xem van ban goc",
        "link nguồn đâu",
        "dẫn chứng",
    ):
        reply = follow(client, result, q)
        assert url + "#page=1" in reply and "**Trang 1**" in reply
    assert ask(client, "nguồn ở đâu")["noi_dung_cau_tra_loi"] == nguon_chat.NO_SOURCE
    assert follow(client, dict(khoa_phien="phien_sai")) == nguon_chat.NO_SOURCE
    response = client.get(url)
    assert response.status_code == 200 and response.content.startswith(b"%PDF")
    assert response.headers["content-disposition"].startswith("inline")
    with monkeypatch.context() as m:
        m.setattr(cfg, CHAT, False)
        assert client.get(url).status_code == 404
    undo(client, doc)
    assert client.get(url).status_code == 404
    assert url not in follow(client, result)
    assert len(fake.requests) == 1


def test_source_html(client, fake, monkeypatch):
    doc = publish(client, upload(client, body=A + " <script>alert</script>"))
    url = document_url(client, doc["id"])
    monkeypatch.setattr(cfg, CHAT, True)
    fake.errors = [VALID]
    result = ask(client)
    tep.verify(kho.version(client.conn, doc["id"])).unlink()
    assert "#page-1" in follow(client, result)
    response = client.get(url)
    assert response.status_code == 200 and 'id="page-1"' in response.text
    assert "&lt;script&gt;" in response.text and "<script>" not in response.text
    assert "default-src 'none'" in response.headers["content-security-policy"]


def test_source_internal(client, fake, monkeypatch):
    doc = publish(client, upload(client, pham_vi_truy_cap="NOI_BO_CAN_BO"))
    monkeypatch.setattr(cfg, CHAT, True)
    assert client.get(document_url(client, doc["id"])).status_code == 404
    result = client.post(ASK, headers=auth("boss"), json=dict(cau_hoi=Q)).json()
    body = client.post(
        ASK,
        headers=auth("boss"),
        json=dict(cau_hoi="xin link nguồn", khoa_phien=result["khoa_phien"]),
    ).json()["noi_dung_cau_tra_loi"]
    assert "Phong hoc" in body and "nội bộ" in body and "](" not in body
    assert "Phong hoc" not in follow(client, result)
    assert not fake.requests


def mock_d6(monkeypatch):
    def answer(req, db, nguoi_dung_xac_thuc):
        from ung_dung.mo_hinh.csdl import PhienHoiThoai, TinNhan, TrichDanTinNhan
        from ung_dung.luoc_do.khuon_mau import PhanHoiCauTraLoi, ThongTinTrichDan
        from datetime import datetime, timezone

        session = PhienHoiThoai(khoa_phien="phien_thu_d6")
        msg = TinNhan(
            phien_hoi_thoai=session,
            vai_tro="tro_ly",
            noi_dung="Bản cũ",
            co_trang_thai="DA_TRA_LOI",
        )
        ref = TrichDanTinNhan(
            tin_nhan=msg,
            doan_id=CHUNK,
            doan_trich_yeu="Bản cũ",
            diem_tin_cay=1,
            so_trang=1,
        )
        db.add(ref)
        db.commit()
        return PhanHoiCauTraLoi(
            ma_tin_nhan=msg.ma_tin_nhan,
            khoa_phien=session.khoa_phien,
            noi_dung_cau_hoi=req.cau_hoi,
            noi_dung_cau_tra_loi=msg.noi_dung,
            co_trang_thai="DA_TRA_LOI",
            danh_sach_trich_dan=[
                ThongTinTrichDan(
                    ma_trich_dan=ref.ma_trich_dan,
                    ma_doan=CHUNK,
                    ten_tai_lieu="Old",
                    so_hieu_tai_lieu="OLD",
                    so_trang=1,
                    doan_trich_yeu="Bản cũ",
                    diem_tin_cay=1,
                    thu_tu_uu_tien=1,
                )
            ],
            thoi_gian_xu_ly_ms=1,
            thoi_gian_tao=datetime.now(timezone.utc),
        )

    monkeypatch.setattr(dieu_phoi, "xu_ly_cau_hoi_sinh_vien", answer)


@pytest.mark.parametrize("reason", ["khoa", "insufficient", "timeout", "invented"])
def test_legacy_sources(client, fake, monkeypatch, reason):
    publish(client, upload(client, tieu_de="Phong hoc K76"))
    mock_d6(monkeypatch)
    monkeypatch.setattr(cfg, CHAT, True)
    fake.errors = [json.dumps(dict(du_can_cu=True, cac_y=["Bản cũ"]))]
    if reason == "insufficient":
        fake.errors.insert(0, json.dumps(dict(du_can_cu=False, cac_y=[])))
    elif reason == "timeout":
        fake.errors = ["timeout"]
    elif reason == "invented":
        fake.errors = [json.dumps(dict(du_can_cu=True, cac_y=["Phí 500 đồng."]))]
    result = ask(client, Q if reason == "insufficient" else Q + " K74")
    if reason in ("timeout", "invented"):
        assert result["noi_dung_cau_tra_loi"] == "Bản cũ"
    else:
        assert result["nguon_sinh_tra_loi"] == "D6_AI_CHAT"
        assert "Nguồn: Old (OLD)." in result["noi_dung_cau_tra_loi"]
    link = follow(client, result)
    url = f"{nguon_chat.ROOT}/can-cu/d6/{OLD}"
    assert url in link and "Bản cũ" in client.get(url).text
    assert len(fake.requests) == 1 + int(reason == "insufficient")


def test_chat_d7(client, monkeypatch, fake):
    key = proposal(client)
    monkeypatch.setattr(cfg, CHAT, True)
    url = f"{nguon_chat.ROOT}/can-cu/d7/{key}"
    assert client.get(url).status_code == 404
    client.conn.execute(
        text("""DELETE FROM de_xuat_hoi_dap_nguon WHERE de_xuat_id=:k"""), dict(k=key)
    )
    client.conn.execute(
        text("""UPDATE de_xuat_hoi_dap SET trang_thai='DA_XUAT_BAN',
     nguoi_duyet_id=(SELECT ma_nguoi_dung FROM nguoi_dung WHERE ten_dang_nhap='boss'),
     thoi_diem_xuat_ban=now(),ngay_het_han=now()+interval '1 day',loai_kien_thuc='HUONG_DAN_NGHIEP_VU'
     WHERE ma_de_xuat=:k"""),
        dict(k=key),
    )
    fake.errors = [json.dumps(dict(du_can_cu=True, cac_y=["Phòng C"]))]
    result = ask(client)
    assert result["nguon_sinh_tra_loi"] == "D7_AI_CHAT", result
    assert "Nguồn:" in result["noi_dung_cau_tra_loi"]
    assert url in follow(client, result)
    assert "Phong C" in client.get(url).text and len(fake.requests) == 1
    client.conn.execute(
        text("UPDATE de_xuat_hoi_dap SET trang_thai='DA_THU_HOI' WHERE ma_de_xuat=:k"),
        dict(k=key),
    )
    assert client.get(url).status_code == 404 and url not in follow(client, result)


def test_markdown_and_links():
    body = service.chat_markdown(
        [
            "Học phí là 2.450.000 đồng.",
            "Hạn đăng ký ngày 25/12/2026.",
            "Lưu ý chỉ áp dụng K76.",
        ],
        "Thông báo",
    )
    assert "**2.450.000 đồng**" in body and "- **Hạn đăng ký:** **25/12/2026**" in body
    assert "*Lưu ý chỉ áp dụng K76.*" in body and body.endswith("Nguồn: Thông báo.")
    assert not nguon_chat.asks_source("Nguồn học bổng có những loại nào?")
    for url in (
        "javascript:alert(1)",
        "data:text/html,x",
        "//example.com",
        "/admin",
        "https://user@utt.edu.vn",
    ):
        assert not nguon_chat.web_url(url)
    assert nguon_chat.web_url("https://utt.edu.vn/x") == "https://utt.edu.vn/x"
    assert not re.search(r"(?<!\\)\]\(", nguon_chat.plain("x](javascript:test)"))
