"""Từ backend chạy python -B -X utf8 kiem_thu/test_xet_tuyen_thu.py."""

# ruff: noqa: E402
import io
import json
import os
import re
import runpy
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest

if __name__ == "__main__":
    # Tái sử dụng bộ khởi tạo DB và chốt cổng D8, không sửa harness Đợt 3.
    from chay_d8_doc_lap import main

    with TemporaryDirectory(prefix="utt_xet_tuyen_") as tmp:
        home = Path(tmp).resolve()
        assert not home.is_relative_to(Path(__file__).resolve().parents[2])
        os.environ.update(
            BAT_XET_TUYEN_THU="True",
            THU_MUC_MINH_CHUNG_TUYEN_SINH=str(home / "anh"),
            PYTEST_ADDOPTS=f'--basetemp="{home.as_posix()}/pytest" -s -v -k test_xet_tuyen_thu kiem_thu/test_xet_tuyen_thu.py',
        )
        sys.exit(main())

if not os.getenv("D8_TEST_HOME") or os.getenv("BAT_XET_TUYEN_THU") != "True":
    pytest.skip("Chỉ chạy bằng harness xét tuyển cô lập", allow_module_level=True)

from PIL import Image, ImageDraw, ImageFont
from fastapi import HTTPException
from sqlalchemy import text
from kiem_thu.test_vong_doi_tai_lieu_d8 import OLD, auth
from ung_dung.cau_hinh.cai_dat import lay_cau_hinh
from ung_dung.vong_doi_tai_lieu import ocr
from ung_dung.xet_tuyen_thu import (
    kho_luu_tru as store,
    nghiep_vu as nv,
    ocr_bang_diem as scan,
)

pytest_plugins = ("kiem_thu.test_vong_doi_tai_lieu_d8",)
BASE = "/api/v1/tuyen-sinh/xet-tuyen-thu/"
STAFF = "/api/v1/can-bo/ho-so-tuyen-sinh"
SUBMIT = "/api/v1/tuyen-sinh/ho-so"
PROFILE = dict(
    phuong_thuc="THPT", to_hop_mon="A01", bang_diem={"TOAN": 8, "LY": 7.5, "ANH": 8.5}
)
FORM = dict(
    PROFILE,
    ho_ten="Thí Sinh Kiểm Thử",
    so_dien_thoai="0900000000",
    email="test@example.test",
    dong_y_lien_he=True,
)


@pytest.fixture(scope="module", autouse=True)
def migration(cluster):
    directory = Path(__file__).resolve().parents[1] / "di_chuyen_du_lieu"
    with cluster.connect().execution_options(isolation_level="AUTOCOMMIT") as db:
        for direction in ("up", "up", "down", "down", "up"):
            db.exec_driver_sql(
                (directory / f"xet_tuyen_thu_{direction}.sql").read_text("utf8"),
                execution_options={"no_parameters": True},
            )
            for table in ("ho_so_tuyen_sinh", "lich_su_ho_so_tuyen_sinh"):
                assert bool(
                    db.scalar(text("SELECT to_regclass(:t)"), {"t": "public." + table})
                ) == (direction == "up")


@pytest.fixture(autouse=True)
def isolate(tmp_path, monkeypatch):
    monkeypatch.setattr(
        lay_cau_hinh(), "THU_MUC_MINH_CHUNG_TUYEN_SINH", str(tmp_path / "evidence")
    )
    import httpx

    monkeypatch.setattr(
        httpx.HTTPTransport,
        "handle_request",
        lambda *a: pytest.fail("Không cho gọi HTTP ngoài"),
    )


def test_disabled(monkeypatch):
    from fastapi.testclient import TestClient

    endpoints = [
        ("GET", BASE + "cau-hinh"),
        ("POST", BASE + "cham-thu"),
        ("POST", BASE + "ocr-bang-diem"),
        ("POST", SUBMIT),
        ("GET", SUBMIT + "/tra-cuu?ma_ho_so=HS-UTT-2026-ABCD"),
        ("GET", STAFF),
        ("GET", STAFF + "/1"),
        ("PATCH", STAFF + "/1"),
        ("GET", STAFF + "/1/minh-chung"),
    ]
    monkeypatch.setattr(lay_cau_hinh(), "BAT_XET_TUYEN_THU", False)
    # Khởi tạo lại router, không nạp thêm một bản Torch trong tiến trình con.
    app = runpy.run_path(
        str(Path(__file__).resolve().parents[1] / "ung_dung/chinh.py")
    )["ung_dung"]
    c = TestClient(app)
    for method, url in endpoints:
        assert c.request(method, url).status_code == 404


def test_empty(client):
    info = client.get(BASE + "cau-hinh").json()
    assert info["nhom_nganh"] == info["nam_diem_chuan"] == []
    assert info["so_nganh"] == 0 and info["chua_co_diem_chuan_rieng"]
    assert info["to_hop_mon"]["A01"] == ["TOAN", "LY", "ANH"]
    result = client.post(BASE + "cham-thu", json=PROFILE).json()
    assert (
        result["goi_y"] == []
        and result["muc"] == "THAM_KHAO"
        and result["chua_co_diem_chuan_rieng"]
    )


@pytest.mark.parametrize(
    "point,priority",
    [(0, 2.75), (7.49, 2.75), (7.5, 2.75), (8, 2.2), (9.5, 0.55), (10, 0)],
)
def test_priority(client, point, priority):
    body = dict(
        PROFILE,
        bang_diem=dict.fromkeys(PROFILE["bang_diem"], point),
        khu_vuc_uu_tien="KV1",
        doi_tuong_uu_tien="UT1",
    )
    r = client.post(BASE + "cham-thu", json=body)
    assert r.status_code == 200
    assert r.json()["diem_uu_tien"] == priority and r.json()[
        "tong_diem"
    ] == pytest.approx(3 * point + priority)


def test_transcript(client):
    r = client.post(
        BASE + "cham-thu",
        json=dict(
            PROFILE,
            phuong_thuc="HOC_BA",
            bang_diem={"TOAN": [7, 8, 9], "LY": 7.5, "ANH": 8.5},
        ),
    )
    assert r.json()["diem_goc"] == 24


@pytest.mark.parametrize(
    "method,raw,converted",
    [
        ("HSA", 105, 25),
        ("TSA", 55.5, 24),
        ("HSA", 40, None),
        ("TSA", 100, 30),
        ("XET_KET_HOP", 27, None),
    ],
)
def test_exams(client, method, raw, converted):
    r = client.post(
        BASE + "cham-thu", json=dict(phuong_thuc=method, bang_diem={method: raw})
    )
    assert r.json()["tong_diem"] == raw and r.json()["diem_quy_doi_thpt"] == converted
    assert r.json()["chua_co_diem_chuan_rieng"]
    assert (
        client.post(
            BASE + "cham-thu",
            json=dict(phuong_thuc=method, bang_diem={method: nv.THANG[method] + 1}),
        ).status_code
        == 422
    )


@pytest.mark.parametrize(
    "bad",
    [
        {"ho_ten": " "},
        {"so_dien_thoai": "123"},
        {"email": "x@"},
        {"dong_y_lien_he": False},
        {"dong_y_lien_he": 1},
        {"bang_diem": {"LY": 8, "TOAN": 11, "ANH": 0}},
        {"bang_diem": {"LY": -1, "TOAN": 8, "ANH": 8}},
        {"bang_diem": {"LY": 8.123, "TOAN": 8, "ANH": 8}},
        {"bang_diem": {"LY": True, "TOAN": 8, "ANH": 8}},
        {"to_hop_mon": "A00"},
        {"phuong_thuc": "XYZ"},
        {"ma_tep_tam": "../outside"},
        {"tong_diem": 30},
        {"trang_thai": "DA_TU_VAN"},
        {"khu_vuc_uu_tien": "KV0"},
    ],
)
def test_reject(client, bad):
    assert client.post(SUBMIT, json=FORM | bad).status_code == 422


def test_catalog_and_thresholds(cluster):
    # Mốc số học giả lập chỉ trong giao dịch tạm. Không phải điểm chuẩn UTT.
    with cluster.connect() as db:

        def insert(data):
            db.execute(
                text("""INSERT INTO public.sieu_du_lieu_tai_lieu
              (ma_sieu_du_lieu,phien_ban_id,khoa_sieu_du_lieu,gia_tri_sieu_du_lieu)
              VALUES(gen_random_uuid(),:id,'diem_chuan_utt',:data)"""),
                dict(id=OLD, data=json.dumps(data, ensure_ascii=False)),
            )

        data = [
            dict(
                ma_nganh=f"TEST{i}",
                ten_nganh=f"Ngành {i}",
                nhom_nganh=group,
                nam=2025,
                phuong_thuc="THPT",
                to_hop_mon="A01",
                diem_chuan=cut,
                thang_diem=30,
            )
            for i, (cut, group) in enumerate([(23, "A"), (25, "B"), (25.01, "C")])
        ]
        insert(data)
        insert([dict(data[0], ten_nganh="[DEV] Sao Mai", ma_nganh="INVALID")])
        catalog = nv.danh_muc(db)
        assert len(catalog) == 3
        result = nv.cham(nv.ChamThu(**PROFILE, nhom_nganh_quan_tam="C"), catalog)
        assert [s["muc"] for s in result["goi_y"]] == [
            "THAM_KHAO",
            "KHA_NANG_CAO",
            "CAN_NHAC",
        ]
        assert result["goi_y"][0]["chenh_lech"] == -1.01
        assert (
            result["nam_diem_chuan"] == 2025
            and result["goi_y"][0]["nguon"]["so_hieu"] == "OLD"
        )
        assert not nv.cham(
            nv.ChamThu(**(PROFILE | {"phuong_thuc": "HOC_BA"})), catalog
        )["goi_y"]
        db.execute(text("UPDATE public.tai_lieu SET pham_vi_truy_cap='NOI_BO_CAN_BO'"))
        assert not nv.danh_muc(db)


def picture(fmt="PNG"):
    image = Image.new("RGB", (1400, 650), "white")
    font = ImageFont.truetype("arial.ttf" if os.name == "nt" else "DejaVuSans.ttf", 58)
    ImageDraw.Draw(image).multiline_text(
        (96, 74),
        "Toán: 8,5\nVật lý: 7,5\nTiếng Anh: 9,0",
        font=font,
        fill="black",
        spacing=68,
    )
    out = io.BytesIO()
    image.save(out, fmt)
    return out.getvalue()


def upload(c, name="diem.png", data=None):
    return c.post(
        BASE + "ocr-bang-diem",
        data={"phuong_thuc": "HOC_BA", "to_hop_mon": "A01"},
        files={"tep": (name, picture() if data is None else data, "image/png")},
    )


def test_real_ocr(client):
    result = upload(client)
    assert result.status_code == 200
    scores = result.json()["diem_trich_xuat"]
    print("Tesseract vie, synthetic grades:", scores)
    assert (
        scores == {"TOAN": 8.5, "LY": 7.5, "ANH": 9}
        and "kiểm tra" in result.json()["canh_bao"]
    )


def test_parse():
    assert scan.extract(
        "HSA: 125\nTSA 99,5\nToán: 11\nSinh học -2\nLịch sử: 8.5\nGDKT&PL: 10\nHóa học: 7,5\nHóa học 8"
    ) == {"HSA": 125, "TSA": 99.5, "SU": 8.5, "GDKTPL": 10}


@pytest.mark.parametrize(
    "fmt,ext", [("PNG", "png"), ("JPEG", "jpg"), ("JPEG", "jpeg"), ("WEBP", "webp")]
)
def test_fallback(client, monkeypatch, fmt, ext):
    monkeypatch.setattr(ocr, "binary", lambda: None)
    r = upload(client, "diem." + ext, picture(fmt))
    assert (
        r.status_code == 200
        and r.json()["diem_trich_xuat"] == {}
        and "nhập" in r.json()["canh_bao"]
    )


def test_image_reject(client):
    assert upload(client, data=b"not an image").status_code == 400
    assert upload(client, "diem.jpg").status_code == 400
    assert upload(client, data=b"a" * (scan.LIMIT + 1)).status_code == 413
    with pytest.raises(HTTPException, match="404"):
        scan.read_image("../private.jpg", "image/jpeg")


def test_expiration(client, monkeypatch):
    monkeypatch.setattr(ocr, "binary", lambda: None)
    token = upload(client).json()["ma_tep_tam"]
    for p in (scan.root() / "tam").iterdir():
        os.utime(p, (1, 1))
    assert client.post(SUBMIT, json=dict(FORM, ma_tep_tam=token)).status_code == 422
    assert not list((scan.root() / "tam").iterdir())
    monkeypatch.setattr(
        lay_cau_hinh(), "THU_MUC_MINH_CHUNG_TUYEN_SINH", str(scan.REPO / "backend")
    )
    assert upload(client).status_code == 503


def test_cleanup_and_manual_submission(client, monkeypatch):
    monkeypatch.setattr(ocr, "binary", lambda: None)
    upload(client)
    tmp = scan.root() / "tam"
    for path in tmp.iterdir():
        os.utime(path, (1, 1))
    scan.cleanup_expired()
    assert not list(tmp.iterdir())
    assert client.post(SUBMIT, json=FORM).status_code == 201
    staff = auth("boss")
    hs = client.get(STAFF, headers=staff).json()["danh_sach"][0]
    assert not hs["co_anh_minh_chung"]
    assert (
        client.get(
            STAFF + "/" + str(hs["id"]) + "/minh-chung", headers=staff
        ).status_code
        == 404
    )


def test_blank_image(client):
    output = io.BytesIO()
    Image.new("RGB", (500, 350), "white").save(output, "PNG")
    r = upload(client, data=output.getvalue())
    assert r.status_code == 200 and r.json()["diem_trich_xuat"] == {}


def test_closed_loop(client, monkeypatch):
    monkeypatch.setattr(ocr, "binary", lambda: None)
    token = upload(client).json()["ma_tep_tam"]
    data = dict(FORM, ma_tep_tam=token)
    r = client.post(SUBMIT, json=data)
    assert r.status_code == 201, r.text
    code = r.json()["ma_ho_so"]
    assert re.fullmatch(r"HS-UTT-\d{4}-[A-Z0-9]{4}", code)
    assert (
        r.json()["trang_thai"] == "MOI_GUI" and "không thay thế" in r.json()["loi_nhac"]
    )
    assert client.post(SUBMIT, json=data).status_code == 422
    staff = auth("author")
    assert (
        client.get(STAFF, headers={"Authorization": "Bearer invalid"}).status_code
        == 401
    )
    assert client.get(STAFF, headers=auth("guest")).status_code == 403
    assert client.get(STAFF, headers=auth("review")).status_code == 403
    params = dict(tu_khoa=code, phuong_thuc="THPT", trang_thai="MOI_GUI", kich_thuoc=1)
    result = client.get(STAFF, params=params, headers=staff).json()
    assert result["tong"] == result["thong_ke"]["MOI_GUI"] == 1
    assert not client.get(
        STAFF, params={"tu_khoa": "' OR 1=1 --"}, headers=staff
    ).json()["tong"]
    url = STAFF + "/" + str(result["danh_sach"][0]["id"])
    patch = {"trang_thai": "CAN_BO_SUNG", "ghi_chu_can_bo": "Đề nghị bổ sung học bạ."}
    for endpoint in (STAFF, url, url + "/minh-chung"):
        assert client.get(endpoint).status_code == 401
    assert client.patch(url, json=patch).status_code == 401
    first = client.get(url, headers=staff).json()
    assert first["bang_diem_json"] == PROFILE["bang_diem"]
    assert first["co_anh_minh_chung"] and len(first["lich_su"]) == 1
    assert first["tong_diem"] == 24 and "ten_tep_minh_chung" not in first
    image = client.get(url + "/minh-chung", headers=staff)
    assert image.status_code == 200 and image.headers["content-type"] == "image/png"
    assert Image.open(io.BytesIO(image.content)).size == (1400, 650)
    assert (
        client.patch(url, json={"trang_thai": "INVALID"}, headers=staff).status_code
        == 422
    )
    last = client.patch(url, json=patch, headers=staff).json()
    assert (
        last["can_bo_phu_trach"] == "author"
        and last["ghi_chu_can_bo"] == patch["ghi_chu_can_bo"]
    )
    assert (
        len(last["lich_su"]) == 2 and last["lich_su"][1]["trang_thai_cu"] == "MOI_GUI"
    )
    assert last["lich_su"][1]["trang_thai_moi"] == "CAN_BO_SUNG"
    assert not client.get(STAFF, params=params, headers=staff).json()["tong"]


def test_rollback(client, monkeypatch):
    monkeypatch.setattr(ocr, "binary", lambda: None)
    token = upload(client).json()["ma_tep_tam"]
    with monkeypatch.context() as m:

        def fail(*args):
            raise OSError("mock")

        m.setattr(store, "history", fail)
        assert client.post(SUBMIT, json=dict(FORM, ma_tep_tam=token)).status_code == 503
    assert client.post(SUBMIT, json=dict(FORM, ma_tep_tam=token)).status_code == 201
    assert client.get(STAFF, headers=auth("boss")).json()["tong"] == 1


def test_public_lookup_and_pii_masking(client, monkeypatch):
    monkeypatch.setattr(ocr, "binary", lambda: None)
    token = upload(client).json()["ma_tep_tam"]
    payload = dict(
        FORM,
        ho_ten="Nguyễn Văn An",
        so_dien_thoai="0912345678",
        email="an.private@example.test",
        nhom_nganh_quan_tam="Công nghệ thông tin",
        ma_tep_tam=token,
    )
    created = client.post(SUBMIT, json=payload)
    assert created.status_code == 201
    code = created.json()["ma_ho_so"]

    staff = auth("author")
    hs_id = client.get(STAFF, params={"tu_khoa": code}, headers=staff).json()["danh_sach"][0]["id"]
    note = "Đã tiếp nhận hồ sơ, đang đối chiếu bảng quy đổi."
    assert (
        client.patch(
            f"{STAFF}/{hs_id}",
            json={"trang_thai": "DANG_RA_SOAT", "ghi_chu_can_bo": note},
            headers=staff,
        ).status_code
        == 200
    )

    # 1. Tra cứu chỉ với mã hồ sơ (viết thường + khoảng trắng) -> che toàn bộ PII
    r_no_phone = client.get(SUBMIT + "/tra-cuu", params={"ma_ho_so": f"  {code.lower()}  "})
    assert r_no_phone.status_code == 200
    body = r_no_phone.json()
    assert body["ma_ho_so"] == code
    assert body["trang_thai"] == "DANG_RA_SOAT"
    assert body["nhan_trang_thai"] == "Đang rà soát"
    assert body["ghi_chu_can_bo"] == note
    assert body["da_xac_thuc_sdt"] is False
    assert len(body["lich_su"]) == 2
    for forbidden in ("email", "so_dien_thoai", "ho_ten", "ho_ten_che", "tong_diem", "ten_tep_minh_chung", "can_bo_phu_trach"):
        assert forbidden not in body
    for item in body["lich_su"]:
        assert "nguoi_thuc_hien" not in item
    raw = json.dumps(body, ensure_ascii=False)
    for secret in ("0912345678", "an.private@example.test", "Nguyễn Văn An", "author"):
        assert secret not in raw

    # 2. Sai SĐT -> vẫn không trả điểm hay tên
    r_wrong = client.get(SUBMIT + "/tra-cuu", params={"ma_ho_so": code, "so_dien_thoai": "0988888888"})
    assert r_wrong.status_code == 200 and r_wrong.json()["da_xac_thuc_sdt"] is False
    assert "tong_diem" not in r_wrong.json()

    # 3. Đúng SĐT (chuẩn hóa +84 / khoảng trắng / gạch ngang) -> trả điểm + họ tên che, vẫn chặn email/SĐT gốc
    r_ok = client.get(SUBMIT + "/tra-cuu", params={"ma_ho_so": code, "so_dien_thoai": "+84 912-345-678"})
    assert r_ok.status_code == 200
    ok_body = r_ok.json()
    assert ok_body["da_xac_thuc_sdt"] is True
    assert ok_body["ho_ten_che"] == "Nguyễn *** An"
    assert ok_body["tong_diem"] == 24
    assert ok_body["to_hop_mon"] == "A01"
    assert ok_body["co_anh_minh_chung"] is True
    assert "email" not in ok_body and "so_dien_thoai" not in ok_body

    # 4. Mã không tồn tại -> 404
    assert client.get(SUBMIT + "/tra-cuu", params={"ma_ho_so": "HS-UTT-2026-ZZZZ"}).status_code == 404


def test_chat_lookup_and_soft_admission_advising(client, monkeypatch):
    monkeypatch.setattr(ocr, "binary", lambda: None)
    created = client.post(
        SUBMIT,
        json=dict(
            FORM,
            ho_ten="Trần Minh Khôi",
            so_dien_thoai="0933333333",
            email="khoi@example.test",
            nhom_nganh_quan_tam="Công nghệ thông tin",
        ),
    )
    assert created.status_code == 201
    code = created.json()["ma_ho_so"]
    staff = auth("author")
    hs_id = client.get(STAFF, params={"tu_khoa": code}, headers=staff).json()["danh_sach"][0]["id"]
    client.patch(
        f"{STAFF}/{hs_id}",
        json={"trang_thai": "DANG_RA_SOAT", "ghi_chu_can_bo": "Cán bộ đang kiểm tra nguyện vọng CNTT."},
        headers=staff,
    )

    # 1. Nhắn trực tiếp mã hồ sơ thật vào khung chat (0 HTTP/Gemini)
    r_hit = client.post(
        "/api/v1/cau-hoi",
        json={"cau_hoi": f"Kiểm tra giúp em hồ sơ {code.lower()}", "doi_tuong": "HOC_SINH_THPT"},
    )
    assert r_hit.status_code == 200
    j_hit = r_hit.json()
    assert j_hit["co_trang_thai"] == "DA_TRA_LOI"
    assert j_hit["nguon_sinh_tra_loi"] == "TRA_CUU_HO_SO"
    ans = j_hit["noi_dung_cau_tra_loi"]
    assert code in ans and "Đang rà soát" in ans and "Cán bộ đang kiểm tra nguyện vọng CNTT." in ans
    for pii in ("0933333333", "khoi@example.test", "Trần Minh Khôi", "author"):
        assert pii not in ans

    # 2. Nhắn mã hồ sơ không tồn tại
    r_miss = client.post(
        "/api/v1/cau-hoi",
        json={"cau_hoi": "Tra cứu HS-UTT-2026-9999 giúp mình", "doi_tuong": "THI_SINH"},
    )
    assert r_miss.status_code == 200
    j_miss = r_miss.json()
    assert j_miss["co_trang_thai"] == "DA_TRA_LOI"
    assert j_miss["nguon_sinh_tra_loi"] == "TRA_CUU_HO_SO"
    assert "HS-UTT-2026-9999" in j_miss["noi_dung_cau_tra_loi"]

    # 3. Nhắn câu tư vấn điểm SPT/CNTT khi chưa có điểm chuẩn riêng
    r_adv = client.post(
        "/api/v1/cau-hoi",
        json={
            "cau_hoi": "Với 26,0/30 điểm theo phương thức Đánh giá năng lực SPT, UTT có thể tư vấn giúp tôi về nhóm ngành Công nghệ thông tin không?",
            "doi_tuong": "HOC_SINH_THPT",
        },
    )
    assert r_adv.status_code == 200
    j_adv = r_adv.json()
    assert j_adv["co_trang_thai"] == "DA_TRA_LOI"
    assert j_adv["nguon_sinh_tra_loi"] == "TU_VAN_TUYEN_SINH"
    adv_text = j_adv["noi_dung_cau_tra_loi"]
    assert "26,0/30" in adv_text and "SPT" in adv_text and "Công nghệ thông tin" in adv_text
    assert "Không tìm thấy đoạn văn bản căn cứ nào" not in adv_text
    assert "chưa cập nhật bảng điểm chuẩn chính thức" in adv_text.lower()

    # 4. Câu hỏi quy chế không liên quan tuyển sinh vẫn giữ THIEU_CAN_CU như cũ
    r_other = client.post(
        "/api/v1/cau-hoi",
        json={"cau_hoi": "Lịch thi cuối kỳ môn Vũ trụ học năm 2099 là ngày nào?", "doi_tuong": "SINH_VIEN"},
    )
    assert r_other.status_code == 200
    assert r_other.json()["co_trang_thai"] == "THIEU_CAN_CU"
    assert r_other.json().get("nguon_sinh_tra_loi") != "TU_VAN_TUYEN_SINH"
