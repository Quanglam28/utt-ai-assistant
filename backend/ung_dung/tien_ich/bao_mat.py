"""
Module xác thực và kiểm soát quyền truy cập dựa trên JWT Bearer Token (STEP 4.8 Hotfix).
Đảm bảo các nguyên tắc an ninh cốt lõi:
1. doi_tuong trên giao diện chỉ dùng cho cá nhân hóa cách hành văn / gợi ý, không cấp quyền.
2. Quyền truy cập bắt buộc phải lấy từ danh tính đã xác thực qua JWT.
3. Người dùng khách (không đăng nhập) tuyệt đối chỉ được truy cập tài liệu CONG_KHAI đã xác minh.
4. Mọi API quản trị (/api/v1/quan-tri/*) bắt buộc yêu cầu quyền quản trị hợp lệ (QUAN_TRI_VIEN / CAN_BO_DAO_TAO).
"""

from datetime import datetime, timedelta, timezone
from typing import Optional, Dict, Any
import bcrypt
from jose import jwt, JWTError
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from ung_dung.cau_hinh.cai_dat import lay_cau_hinh
from ung_dung.co_so_du_lieu.ket_noi import lay_phien_csdl
from ung_dung.mo_hinh.csdl import NguoiDung

cai_dat = lay_cau_hinh()
bao_mat_bearer = HTTPBearer(auto_error=False)


def ma_hoa_mat_khau(mat_khau: str) -> str:
    """Mã hóa mật khẩu sử dụng thư viện bcrypt chuẩn."""
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(mat_khau.encode("utf-8"), salt).decode("utf-8")


def kiem_tra_mat_khau(mat_khau_chua_ma_hoa: str, mat_khau_da_ma_hoa: str) -> bool:
    """Kiểm tra mật khẩu người dùng với chuỗi băm bcrypt."""
    try:
        return bcrypt.checkpw(
            mat_khau_chua_ma_hoa.encode("utf-8"),
            mat_khau_da_ma_hoa.encode("utf-8")
        )
    except Exception:
        return False


def tao_token_truy_cap(du_lieu: Dict[str, Any], thoi_han_phut: Optional[int] = None) -> str:
    """Tạo mã truy cập JWT có chứa thông tin vai trò và thời hạn hiệu lực."""
    to_encode = du_lieu.copy()
    if thoi_han_phut is None:
        thoi_han_phut = cai_dat.THOI_GIAN_HET_HAN_PHUT
    thoi_diem_het_han = datetime.now(timezone.utc) + timedelta(minutes=thoi_han_phut)
    to_encode.update({"exp": thoi_diem_het_han, "iat": datetime.now(timezone.utc)})
    return jwt.encode(to_encode, cai_dat.KHOA_BI_MAT_JWT, algorithm=cai_dat.THUAT_TOAN_JWT)


def giai_ma_token(token: str) -> Optional[Dict[str, Any]]:
    """Giải mã và xác minh tính toàn vẹn của token JWT."""
    try:
        payload = jwt.decode(token, cai_dat.KHOA_BI_MAT_JWT, algorithms=[cai_dat.THUAT_TOAN_JWT])
        return payload
    except JWTError:
        return None


def lay_nguoi_dung_hien_tai_tuy_chon(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bao_mat_bearer),
    db: Session = Depends(lay_phien_csdl)
) -> Optional[Dict[str, Any]]:
    """
    Trích xuất thông tin người dùng từ Bearer Token nếu có.
    Nếu không có token hoặc token không hợp lệ, trả về None (Người dùng khách - GUEST).
    """
    if not credentials or not credentials.credentials:
        return None

    payload = giai_ma_token(credentials.credentials)
    if not payload:
        return None

    ten_dang_nhap = payload.get("sub")
    if not ten_dang_nhap:
        return None

    nguoi_dung = db.query(NguoiDung).filter(
        NguoiDung.ten_dang_nhap == ten_dang_nhap,
        NguoiDung.dang_hoat_dong.is_(True)
    ).first()

    if not nguoi_dung:
        return None

    danh_sach_vai_tro = [vr.vai_tro.ten_vai_tro for vr in nguoi_dung.vai_tro if vr.vai_tro]
    scopes_raw = payload.get("scopes")
    scopes = [str(s) for s in scopes_raw] if isinstance(scopes_raw, list) else None
    return {
        "ma_nguoi_dung": str(nguoi_dung.ma_nguoi_dung),
        "ten_dang_nhap": nguoi_dung.ten_dang_nhap,
        "ho_va_ten": nguoi_dung.ho_va_ten,
        "email": nguoi_dung.email,
        "danh_sach_vai_tro": danh_sach_vai_tro,
        "scopes": scopes,
        "la_can_bo": any(r in ["CAN_BO", "CAN_BO_DAO_TAO", "QUAN_TRI_VIEN"] for r in danh_sach_vai_tro),
        "la_giang_vien": any(r in ["GIANG_VIEN", "QUAN_TRI_VIEN"] for r in danh_sach_vai_tro),
        "la_quan_tri": "QUAN_TRI_VIEN" in danh_sach_vai_tro
    }


def xac_dinh_quyen_truy_cap_tai_lieu(nguoi_dung: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Quy tắc server-side dùng chung xác định phạm vi tài liệu và quyền kiểm duyệt từ JWT + CSDL.
    - Deny-by-default: Guest / token hết hạn / token thiếu scope chỉ được xem CONG_KHAI đã xác minh.
    - Không tin doi_tuong, role hoặc scopes do client tự gửi ngoài JWT đã ký.
    """
    if not nguoi_dung:
        return {"pham_vi_cho_phep": ["CONG_KHAI"], "co_quyen_kiem_duyet": False}

    roles = set(nguoi_dung.get("danh_sach_vai_tro") or [])
    scopes = nguoi_dung.get("scopes")  # None nếu token cũ không gắn claim scopes

    pham_vi = ["CONG_KHAI"]
    co_quyen_noi_bo_cb = bool(nguoi_dung.get("la_can_bo") or nguoi_dung.get("la_quan_tri"))
    co_quyen_noi_bo_gv = bool(nguoi_dung.get("la_giang_vien") or co_quyen_noi_bo_cb)
    co_quyen_kiem_duyet = bool(
        "QUAN_TRI_VIEN" in roles or "CAN_BO_DAO_TAO" in roles or "KIEM_DUYET_TAI_LIEU" in roles
    )

    # Nếu JWT có khai báo claim scopes tường minh -> bắt buộc kiểm tra scope thực tế
    if scopes is not None:
        scope_set = set(scopes)
        co_quyen_noi_bo_cb = co_quyen_noi_bo_cb and (
            "tai_lieu:noi_bo_can_bo" in scope_set or "NOI_BO_CAN_BO" in scope_set
        )
        co_quyen_noi_bo_gv = co_quyen_noi_bo_gv and (
            "tai_lieu:noi_bo_giang_vien" in scope_set
            or "NOI_BO_GIANG_VIEN" in scope_set
            or co_quyen_noi_bo_cb
        )
        co_quyen_kiem_duyet = co_quyen_kiem_duyet and (
            "tai_lieu:kiem_duyet" in scope_set or "KIEM_DUYET_TAI_LIEU" in scope_set
        )

    if co_quyen_noi_bo_cb:
        pham_vi.append("NOI_BO_CAN_BO")
    if co_quyen_noi_bo_gv:
        pham_vi.append("NOI_BO_GIANG_VIEN")

    return {
        "pham_vi_cho_phep": pham_vi,
        "co_quyen_kiem_duyet": co_quyen_kiem_duyet,
    }


def tai_lieu_hop_le_cho_nguoi_dung(
    tai_lieu: Any,
    phien_ban: Any,
    quyen: Dict[str, Any],
) -> bool:
    """Kiểm tra deny-by-default cho 1 tài liệu & phiên bản cụ thể."""
    if not tai_lieu or getattr(tai_lieu, "da_xoa", False):
        return False
    if getattr(tai_lieu, "la_thu_nghiem", False) and not quyen.get("co_quyen_kiem_duyet", False):
        return False
    pham_vi = getattr(tai_lieu, "pham_vi_truy_cap", None) or "CONG_KHAI"
    if pham_vi not in (quyen.get("pham_vi_cho_phep") or ["CONG_KHAI"]):
        return False
    if not quyen.get("co_quyen_kiem_duyet", False):
        if not phien_ban or getattr(phien_ban, "trang_thai_hieu_luc", None) != "DA_XAC_MINH_HIEU_LUC":
            return False
    return True


def lay_nguoi_dung_xac_thuc(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bao_mat_bearer),
    db: Session = Depends(lay_phien_csdl)
) -> Dict[str, Any]:
    """
    Bắt buộc phải có token hợp lệ.
    Ném lỗi 401 Unauthorized nếu không có hoặc token sai/hết hạn.
    """
    nguoi_dung = lay_nguoi_dung_hien_tai_tuy_chon(credentials, db)
    if not nguoi_dung:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Yêu cầu xác thực tài khoản hợp lệ (Authorization: Bearer <token>).",
            headers={"WWW-Authenticate": "Bearer"}
        )
    return nguoi_dung


def kiem_tra_quyen_quan_tri(
    nguoi_dung: Dict[str, Any] = Depends(lay_nguoi_dung_xac_thuc)
) -> Dict[str, Any]:
    """
    Bắt buộc người dùng phải có vai trò quản trị (QUAN_TRI_VIEN hoặc CAN_BO_DAO_TAO).
    Ném lỗi 403 Forbidden nếu không đủ quyền hạn.
    """
    if not (nguoi_dung.get("la_quan_tri") or nguoi_dung.get("la_can_bo")):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Tài khoản không có quyền thực hiện thao tác quản trị này."
        )
    return nguoi_dung


def quyen_tai_lieu_d8(*roles: str):
    def kiem_tra(user=Depends(lay_nguoi_dung_xac_thuc)):
        if not set(roles).intersection(user["danh_sach_vai_tro"]):
            raise HTTPException(403, "Không có quyền thực hiện thao tác tài liệu D8.")
        return user
    return kiem_tra


can_bo_d8 = quyen_tai_lieu_d8("CAN_BO_DAO_TAO", "KIEM_DUYET_TAI_LIEU", "QUAN_TRI_VIEN")
kiem_duyet_d8 = quyen_tai_lieu_d8("KIEM_DUYET_TAI_LIEU", "QUAN_TRI_VIEN")
quan_tri_d8 = quyen_tai_lieu_d8("QUAN_TRI_VIEN")


def co_quyen_kiem_duyet_qa(user: dict) -> bool:
    return bool({"QUAN_TRI_VIEN", "KIEM_DUYET_QA"}.intersection(user["danh_sach_vai_tro"]))


def kiem_tra_quyen_kiem_duyet_qa(
    user: dict = Depends(lay_nguoi_dung_xac_thuc),
) -> dict:
    if not co_quyen_kiem_duyet_qa(user):
        raise HTTPException(403, "Cần quyền kiểm duyệt QA.")
    return user


def tao_session_token_live_chat() -> str:
    """Sinh token phiên khách ngẫu nhiên không thể đoán (256-bit)."""
    import secrets
    return secrets.token_urlsafe(32)


def bam_session_token(token: str) -> str:
    """Băm SHA-256 token phiên khách trước khi lưu xuống CSDL (không lưu raw token)."""
    import hashlib
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def xac_minh_session_token(token_gui_len: Optional[str], ma_bam_csdl: str) -> bool:
    """So sánh hằng thời gian chống timing attack cho token phiên Live Chat."""
    import hmac
    if not token_gui_len or not ma_bam_csdl:
        return False
    return hmac.compare_digest(bam_session_token(token_gui_len), ma_bam_csdl)


def lam_sach_van_ban_live_chat(noi_dung: str, gioi_han: int = 2000) -> str:
    """Chống XSS và giới hạn độ dài nội dung Live Chat trước khi lưu & phát."""
    import html
    import re
    vb = (noi_dung or "").strip()
    vb = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", vb)
    vb = html.escape(vb, quote=True)
    return vb[:gioi_han]


def lay_can_bo_tu_jwt_token(token: Optional[str], db: Session) -> Optional[Dict[str, Any]]:
    """Xác thực JWT từ query param hoặc header cho WebSocket cán bộ/quản trị."""
    if not token:
        return None
    payload = giai_ma_token(token)
    if not payload:
        return None
    ten_dang_nhap = payload.get("sub")
    if not ten_dang_nhap:
        return None
    nguoi_dung = db.query(NguoiDung).filter(
        NguoiDung.ten_dang_nhap == ten_dang_nhap,
        NguoiDung.dang_hoat_dong.is_(True)
    ).first()
    if not nguoi_dung:
        return None
    danh_sach_vai_tro = [vr.vai_tro.ten_vai_tro for vr in nguoi_dung.vai_tro if vr.vai_tro]
    la_can_bo = any(r in ["CAN_BO", "CAN_BO_DAO_TAO", "QUAN_TRI_VIEN"] for r in danh_sach_vai_tro)
    if not la_can_bo:
        return None
    return {
        "ma_nguoi_dung": str(nguoi_dung.ma_nguoi_dung),
        "ten_dang_nhap": nguoi_dung.ten_dang_nhap,
        "ho_va_ten": nguoi_dung.ho_va_ten,
        "danh_sach_vai_tro": danh_sach_vai_tro,
        "la_quan_tri": "QUAN_TRI_VIEN" in danh_sach_vai_tro,
        "la_can_bo": True,
    }
