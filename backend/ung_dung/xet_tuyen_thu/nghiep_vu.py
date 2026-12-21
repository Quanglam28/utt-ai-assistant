"""Tính thử theo thang gốc. Chỉ so sánh với ngưỡng cùng phương thức, tổ hợp và thang điểm."""

import json
import re
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP
from typing import Literal
from zoneinfo import ZoneInfo

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator
from sqlalchemy import text

NGUON = {
    "phuong_thuc": "https://utt.edu.vn/vn/tuyensinh/tuyen-sinh/dai-hoc-chinh-quy/toan-canh-tuyen-sinh-truong-dai-hoc-cong-nghe-gtvt-nam-2026-ma-tuyen-sinh-gta-a16933.html",
    "uu_tien": "https://xaydungchinhsach.chinhphu.vn/chinh-sach-uu-tien-trong-tuyen-sinh-dai-hoc-119260227153842885.htm",
    "quy_doi": "https://utt.edu.vn/vn/tuyensinh/tuyen-sinh/dai-hoc-chinh-quy/bang-quy-doi-tuong-duong-diem-trung-tuyen-giua-cac-phuong-thuc-xet-tuyen-dai-hoc-chinh-quy-nam-2026-a17264.html",
}
NHAC = "Đây là hồ sơ xét tuyển thử để cán bộ UTT rà soát và tư vấn, không thay thế đăng ký nguyện vọng chính thức trên Cổng của Bộ GD&ĐT."
MON = {
    "TOAN": "Toán",
    "LY": "Vật lý",
    "HOA": "Hóa học",
    "VAN": "Ngữ văn",
    "ANH": "Tiếng Anh",
    "SINH": "Sinh học",
    "SU": "Lịch sử",
    "DIA": "Địa lý",
    "TIN": "Tin học",
    "GDKTPL": "Giáo dục kinh tế và pháp luật",
    "CNCN": "Công nghệ công nghiệp",
}
TO_HOP = {
    "A00": ["TOAN", "LY", "HOA"],
    "A01": ["TOAN", "LY", "ANH"],
    "D01": ["TOAN", "VAN", "ANH"],
    "D07": ["TOAN", "HOA", "ANH"],
    "C00": ["VAN", "SU", "DIA"],
    "C01": ["TOAN", "LY", "VAN"],
    "C02": ["TOAN", "HOA", "VAN"],
    "C03": ["TOAN", "VAN", "SU"],
    "C04": ["TOAN", "VAN", "DIA"],
    "X01": ["TOAN", "VAN", "GDKTPL"],
    "X02": ["TOAN", "TIN", "VAN"],
    "X03": ["TOAN", "CNCN", "VAN"],
    "X25": ["TOAN", "GDKTPL", "ANH"],
    "X26": ["TOAN", "TIN", "ANH"],
    "X27": ["TOAN", "CNCN", "ANH"],
}
TEN_PT = {
    "THPT": "Thi tốt nghiệp THPT",
    "HOC_BA": "Học bạ THPT (trung bình cả năm lớp 10, 11, 12)",
    "TSA": "Đánh giá tư duy",
    "HSA": "Đánh giá năng lực ĐHQG Hà Nội",
    "SPT": "Đánh giá năng lực ĐH Sư phạm Hà Nội",
    "XET_KET_HOP": "Điểm tổng hợp đã quy về thang 30, chỉ để tư vấn",
}
THANG = {"THPT": 30, "HOC_BA": 30, "TSA": 100, "HSA": 150, "SPT": 30, "XET_KET_HOP": 30}
KV = {
    "KV1": Decimal("0.75"),
    "KV2-NT": Decimal("0.50"),
    "KV2": Decimal("0.25"),
    "KV3": Decimal(0),
}
DT = {"UT1": 2, "UT2": 1, "KHONG": 0}
# Các mốc công bố 2026 cho GTA và GTP, không phải điểm chuẩn ngành.
MOC = {
    "THPT": (15, 18, 21, 23, 25, 30),
    "TSA": (38, 41, 48, 53, 58, 100),
    "HSA": (50, 63, 78, 91, 105, 150),
    "SPT": (9, 12, 15, 17, 19, 30),
    "HOC_BA": (19, Decimal("21.5"), Decimal("24.5"), 26, Decimal("27.5"), 30),
}
PhuongThuc = Literal["THPT", "HOC_BA", "HSA", "TSA", "SPT", "XET_KET_HOP"]
TrangThai = Literal[
    "MOI_GUI", "DANG_RA_SOAT", "DU_DIEU_KIEN_SO_BO", "CAN_BO_SUNG", "DA_TU_VAN"
]


def nam_hien_tai():
    return datetime.now(ZoneInfo("Asia/Ho_Chi_Minh")).year


def tron(x):
    return x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def quy_doi(pt, diem):
    if pt == "THPT":
        return diem
    if pt not in MOC or diem < MOC[pt][0]:
        return None
    for i, d in enumerate(MOC[pt][1:]):
        c = MOC[pt][i]
        if diem <= d:
            a, b = MOC["THPT"][i : i + 2]
            return tron(a + (diem - c) * (b - a) / (d - c))
    return None


class ChamThu(BaseModel):
    model_config = ConfigDict(
        extra="forbid", str_strip_whitespace=True, allow_inf_nan=False
    )
    phuong_thuc: PhuongThuc
    to_hop_mon: str | None = None
    bang_diem: dict[str, Decimal | list[Decimal]] = Field(min_length=1, max_length=3)
    khu_vuc_uu_tien: Literal["KV1", "KV2-NT", "KV2", "KV3"] = "KV3"
    doi_tuong_uu_tien: Literal["UT1", "UT2", "KHONG"] = "KHONG"
    nhom_nganh_quan_tam: str | None = Field(None, min_length=1, max_length=150)
    nam_diem_chuan: int | None = Field(None, ge=2000)

    @model_validator(mode="after")
    def hop_le(self):
        if self.nam_diem_chuan and self.nam_diem_chuan > nam_hien_tai():
            raise ValueError("Năm điểm chuẩn không hợp lệ.")
        pt = self.phuong_thuc
        if pt in ("THPT", "HOC_BA", "SPT"):
            if self.to_hop_mon not in TO_HOP or set(self.bang_diem) != set(
                TO_HOP[self.to_hop_mon]
            ):
                raise ValueError("Cần đúng ba môn theo tổ hợp đã chọn.")
            limit = 10
        else:
            if self.to_hop_mon or set(self.bang_diem) != {pt}:
                raise ValueError("Chỉ nhập điểm tổng theo mã phương thức.")
            limit = THANG[pt]
        for value in self.bang_diem.values():
            if isinstance(value, list) and (pt != "HOC_BA" or len(value) != 3):
                raise ValueError(
                    "Học bạ cần điểm trung bình hoặc ba điểm cả năm lớp 10, 11, 12."
                )
            for x in value if isinstance(value, list) else [value]:
                if (
                    not x.is_finite()
                    or not 0 <= x <= limit
                    or x.as_tuple().exponent < -2
                ):
                    raise ValueError(
                        f"Điểm phải từ 0 đến {limit}, tối đa hai chữ số thập phân."
                    )
        return self


class HoSo(ChamThu):
    phien_chat_id: str | None = Field(None, max_length=128, pattern=r"^[a-zA-Z0-9_-]+$")
    ho_ten: str = Field(min_length=2, max_length=150)
    so_dien_thoai: str = Field(max_length=30)
    email: str | None = Field(None, max_length=150)
    dong_y_lien_he: bool = Field(strict=True)
    ma_tep_tam: str | None = Field(None, pattern=r"^[a-f0-9]{32}$")

    @field_validator("ho_ten")
    @classmethod
    def ten(cls, v):
        if sum(c.isalpha() for c in v) < 2 or any(
            not c.isalpha() and c not in " .'-’" for c in v
        ):
            raise ValueError("Họ tên không hợp lệ.")
        return " ".join(v.split())

    @field_validator("so_dien_thoai")
    @classmethod
    def sdt(cls, v):
        v = re.sub(r"[ .-]", "", v)
        if not re.fullmatch(r"(?:0|\+84)(?:[35789]\d{8}|2\d{9})", v, re.ASCII):
            raise ValueError("Số điện thoại Việt Nam không hợp lệ.")
        return v

    @field_validator("email")
    @classmethod
    def mail(cls, v):
        if v is not None and not re.fullmatch(
            r"[\w.+-]+@(?:[a-zA-Z0-9-]+\.)+[a-zA-Z]{2,}", v
        ):
            raise ValueError("Email không hợp lệ.")
        return v

    @field_validator("dong_y_lien_he")
    @classmethod
    def dong_y(cls, v):
        if not v:
            raise ValueError("Cần đồng ý liên hệ trước khi gửi hồ sơ.")
        return v


class CapNhat(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    trang_thai: TrangThai
    ghi_chu_can_bo: str | None = Field(None, max_length=4000)


class Nganh(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    ma_nganh: str = Field(min_length=1, max_length=32)
    ten_nganh: str = Field(min_length=1, max_length=255)
    nhom_nganh: str = Field(min_length=1, max_length=150)
    nam: int = Field(ge=2000)
    phuong_thuc: PhuongThuc
    to_hop_mon: str | None = None
    diem_chuan: Decimal = Field(ge=0, le=150, decimal_places=2, allow_inf_nan=False)
    thang_diem: int


def danh_muc(db):
    """D6: metadata diem_chuan_utt. D7/D8: JSON {"diem_chuan_utt":[...]}.
    Chỉ dùng dữ liệu có cấu trúc từ bản công khai đã xác minh, không đoán số từ văn xuôi.
    """
    records = list(
        db.execute(
            text("""
      SELECT t.so_hieu,t.tieu_de,p.ma_phien_ban,p.nhan_phien_ban,m.gia_tri_sieu_du_lieu AS data,
             'D6' AS kho,NULL::int AS trang
      FROM public.sieu_du_lieu_tai_lieu m JOIN public.phien_ban_tai_lieu p ON p.ma_phien_ban=m.phien_ban_id
      JOIN public.tai_lieu t ON t.ma_tai_lieu=p.tai_lieu_id
      WHERE m.khoa_sieu_du_lieu='diem_chuan_utt' AND NOT t.da_xoa AND NOT t.la_thu_nghiem
       AND t.pham_vi_truy_cap='CONG_KHAI' AND p.trang_thai_hieu_luc='DA_XAC_MINH_HIEU_LUC'
       AND p.trang_thai_xu_ly='HOAN_TAT' AND p.phien_ban_thay_the_id IS NULL
       AND (p.ngay_hieu_luc IS NULL OR p.ngay_hieu_luc<=CURRENT_DATE)
       AND (p.ngay_het_hieu_luc IS NULL OR p.ngay_het_hieu_luc>=CURRENT_DATE)
       ORDER BY t.so_hieu,p.nhan_phien_ban""")
        ).mappings()
    )
    has_d8 = db.scalar(text("SELECT to_regclass('d8.trang')"))
    if has_d8:
        from ung_dung.vong_doi_tai_lieu import kho

        docs = kho.active(kho.released(db), kho.today())
        replaced = {d["cu"] for d in docs if d["cu"]}
        if replaced:
            records = [r for r in records if r["ma_phien_ban"] not in replaced]
        ids = [
            d["id"]
            for d in docs
            if d["id"] not in replaced
            and d["trang_thai"] == "DA_PHAT_HANH"
            and d["pham_vi_truy_cap"] == "CONG_KHAI"
        ]
        if ids:
            records.extend(
                db.execute(
                    text("""SELECT t.so_hieu,p.tieu_de,p.nhan_phien_ban,
              g.van_ban_tho AS data,'D8' AS kho,g.so_trang AS trang
              FROM d8.trang g JOIN d8.phien_ban p ON p.id=g.phien_ban_id JOIN d8.tai_lieu t ON t.id=p.tai_lieu_id
              WHERE g.phien_ban_id=ANY(:ids) AND g.van_ban_tho LIKE :marker ORDER BY t.so_hieu,g.so_trang"""),
                    {"ids": ids, "marker": "%diem_chuan_utt%"},
                ).mappings()
            )
    if db.scalar(text("SELECT to_regclass('public.de_xuat_hoi_dap')")):
        from ung_dung.live_chat.kho_de_xuat import sources_ok

        for row in db.execute(
            text("""
          SELECT d.ma_de_xuat,d.loai_kien_thuc,d.pham_vi_ap_dung,d.cau_hoi_chuan,
                 d.cau_hoi_chuan AS tieu_de,d.cau_tra_loi_chuan AS data,d.phien_ban AS nhan_phien_ban,
                 d.ma_de_xuat::text AS so_hieu,'D7' AS kho,NULL::int AS trang
          FROM public.de_xuat_hoi_dap d JOIN public.nguoi_dung u ON u.ma_nguoi_dung=d.nguoi_duyet_id
          WHERE d.trang_thai='DA_XUAT_BAN' AND d.loai_kien_thuc='QUY_CHE' AND u.dang_hoat_dong
           AND d.thoi_diem_xuat_ban<=now() AND (d.ngay_het_han IS NULL OR d.ngay_het_han>now())
           AND d.doi_tuong IN ('TAT_CA','THI_SINH','HOC_SINH_THPT','SINH_VIEN')
           AND d.cau_tra_loi_chuan LIKE :marker"""),
            {"marker": "%diem_chuan_utt%"},
        ).mappings():
            if has_d8 and db.scalar(
                text("""SELECT 1 FROM d8.tac_dong_qa a WHERE a.de_xuat_id=:k
                AND a.trang_thai='CHO_RA_SOAT' AND a.dot_id IS NOT NULL
                AND NOT EXISTS (SELECT 1 FROM d8.dot_phat_hanh y WHERE y.hoan_tac_id=a.dot_id)"""),
                {"k": row["ma_de_xuat"]},
            ):
                continue
            if sources_ok(db, row):
                records.append(row)
    catalog = {}
    for r in records:
        if re.search(
            r"\[DEV\]|Sao Mai|An Bình|thử nghiệm|minh họa|\bmẫu\b|\bMAU\b",
            r["so_hieu"] + " " + r["tieu_de"] + " " + r["data"],
            re.I,
        ):
            continue
        try:
            data = json.loads(r["data"])
            if isinstance(data, dict):
                data = data["diem_chuan_utt"]
            if not isinstance(data, list):
                continue
            for item in data:
                try:
                    line = Nganh.model_validate(item)
                except ValueError:
                    continue
                if (
                    line.nam > nam_hien_tai()
                    or line.thang_diem != THANG[line.phuong_thuc]
                    or line.diem_chuan > line.thang_diem
                ):
                    continue
                if line.to_hop_mon and line.to_hop_mon not in TO_HOP:
                    continue
                key = (line.ma_nganh, line.nam, line.phuong_thuc, line.to_hop_mon)
                row = dict(
                    line.model_dump(),
                    nguon={
                        k: r[k]
                        for k in (
                            "kho",
                            "so_hieu",
                            "tieu_de",
                            "nhan_phien_ban",
                            "trang",
                        )
                    },
                )
                if key in catalog and (
                    not catalog[key] or catalog[key]["diem_chuan"] != line.diem_chuan
                ):
                    catalog[key] = None
                else:
                    catalog[key] = row
        except (ValueError, KeyError, TypeError, RecursionError):
            continue
    return [row for row in catalog.values() if row]


def cau_hinh(catalog):
    return dict(
        nam_quy_che=2026,
        nguon_quy_che=NGUON,
        mon_hoc=MON,
        to_hop_mon=TO_HOP,
        phuong_thuc=[
            dict(
                ma=k,
                ten=v,
                thang_diem=THANG[k],
                chi_tu_van=k == "XET_KET_HOP",
                chua_co_diem_chuan_rieng=not any(
                    r["phuong_thuc"] == k for r in catalog
                ),
            )
            for k, v in TEN_PT.items()
        ],
        xet_thang="Xét tuyển thẳng theo quy chế, cần cán bộ đối chiếu hồ sơ.",
        khu_vuc_uu_tien={k: float(v) for k, v in KV.items()},
        doi_tuong_uu_tien=DT,
        nhom_nganh=sorted({r["nhom_nganh"] for r in catalog}),
        nam_diem_chuan=sorted({r["nam"] for r in catalog}, reverse=True),
        so_nganh=len({r["ma_nganh"] for r in catalog}),
        chua_co_diem_chuan_rieng=not catalog,
        luu_y="Tổ hợp áp dụng tùy ngành. Chưa tính điểm cộng, chứng chỉ hoặc điều kiện bổ sung. "
        + NHAC,
    )


def cham(data, catalog):
    pt = data.phuong_thuc
    scale = THANG[pt]
    raw = tron(
        sum(sum(x) / 3 if isinstance(x, list) else x for x in data.bang_diem.values())
    )
    base = raw * 30 / scale
    priority = KV[data.khu_vuc_uu_tien] + DT[data.doi_tuong_uu_tien]
    if base >= Decimal("22.5"):
        priority = priority * (30 - base) / Decimal("7.5")
    bonus = tron(priority * scale / 30)
    total = raw + bonus
    candidates = [
        r
        for r in catalog
        if r["phuong_thuc"] == pt and r["to_hop_mon"] in (None, data.to_hop_mon)
    ]
    year = data.nam_diem_chuan or max((r["nam"] for r in candidates), default=None)
    group = (data.nhom_nganh_quan_tam or "").casefold()
    suggestions = {}
    for r in candidates:
        if r["nam"] != year:
            continue
        code = r["ma_nganh"]
        if code in suggestions and not r["to_hop_mon"]:
            continue
        diff = total - r["diem_chuan"]
        level = (
            "KHA_NANG_CAO" if diff >= 1 else "CAN_NHAC" if diff >= -1 else "THAM_KHAO"
        )
        suggestions[code] = dict(
            r, chenh_lech=float(diff), diem_chuan=float(r["diem_chuan"]), muc=level
        )
    ordered = sorted(
        suggestions.values(),
        key=lambda r: (
            r["nhom_nganh"].casefold() != group,
            -r["chenh_lech"],
            r["ma_nganh"],
        ),
    )
    converted = quy_doi(pt, total)
    return dict(
        phuong_thuc=pt,
        diem_goc=float(raw),
        thang_diem=scale,
        diem_uu_tien=float(bonus),
        tong_diem=float(total),
        diem_quy_doi_thpt=float(converted) if converted is not None else None,
        nguon_quy_doi=NGUON["quy_doi"]
        if pt != "THPT" and converted is not None
        else None,
        chua_co_diem_chuan_rieng=not ordered,
        nam_diem_chuan=year if ordered else None,
        goi_y=ordered,
        muc=ordered[0]["muc"] if ordered else "THAM_KHAO",
        luu_y=(
            "Chưa có điểm chuẩn riêng phù hợp. Vui lòng gửi cán bộ tuyển sinh đối chiếu. "
            if not ordered
            else ""
        )
        + (
            "Ngoài bảng quy đổi UTT 2026, không ngoại suy. "
            if converted is None
            else ""
        )
        + "Điểm ưu tiên và tổng điểm tính trên thang gốc. "
        + NHAC,
    )
