"""
Router API & WebSocket cho tính năng Live Chat Cán bộ Tư vấn UTT.
- Tuân thủ RBAC (QUAN_TRI_VIEN, CAN_BO_DAO_TAO, khách/sinh viên qua X-LiveChat-Token).
- Tiếp nhận phiên nguyên tử (atomic conditional UPDATE rowcount == 1) chống 2 cán bộ nhận trùng.
- Chống XSS, chống spam, chống nhân đôi tin nhắn qua client_msg_id, khóa gửi khi phiên đã đóng.
"""

from datetime import datetime, timedelta, timezone
from typing import List, Optional, Dict, Any
from uuid import UUID, uuid4
import asyncio
import json
import os

from fastapi import APIRouter, Depends, HTTPException, Header, Query, WebSocket, WebSocketDisconnect, status
from sqlalchemy import update, or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ung_dung.cau_hinh.cai_dat import lay_cau_hinh
from ung_dung.co_so_du_lieu.ket_noi import lay_phien_csdl, PhienLamViecCSDL
from ung_dung.live_chat.trung_tam_ws import trung_tam_ws
from ung_dung.luoc_do.khuon_mau import (
    YeuCauTaoPhienLiveChat,
    YeuCauGuiTinNhanLiveChat,
    TinNhanLiveChatDto,
    PhienLiveChatDto,
    TicketHoTroDto,
    YeuCauCapNhatTicket,
    YeuCauHeartbeatCanBo,
    PhanHoiTongQuanLiveChat,
)
from ung_dung.mo_hinh.csdl import (
    PhienHoTroTrucTiep,
    TinNhanHoTro,
    TicketHoTro,
    TrangThaiCanBo,
    NguoiDung,
)
from ung_dung.tien_ich.bao_mat import (
    tao_session_token_live_chat,
    bam_session_token,
    xac_minh_session_token,
    lam_sach_van_ban_live_chat,
    lay_nguoi_dung_hien_tai_tuy_chon,
    kiem_tra_quyen_quan_tri,
    lay_can_bo_tu_jwt_token,
)

live_chat_router = APIRouter(prefix="/api/v1/live-chat", tags=["Live Chat Cán bộ"])
cai_dat = lay_cau_hinh()

_NGUON_WS_MAC_DINH = {
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:8000",
    "http://127.0.0.1:8000",
    "http://localhost:4173",
    "http://127.0.0.1:4173",
}


def _kiem_tra_origin_ws(ws: WebSocket) -> bool:
    """Kiểm tra Origin header khi bắt tay WebSocket (chặn kết nối từ tên miền lạ)."""
    origin = ws.headers.get("origin")
    if origin is None:
        return True
    extra = {
        o.strip()
        for o in os.getenv("WS_ALLOWED_ORIGINS", "").split(",")
        if o.strip()
    }
    return origin in (_NGUON_WS_MAC_DINH | extra)


def _kiem_tra_chong_spam_phan_tan(db: Session, ma_phien: UUID, nguoi_gui_loai: str) -> bool:
    """
    Chống spam phân tán đa worker:
    1. Kiểm tra nhanh sliding-window trong tiến trình.
    2. Kiểm tra số tin nhắn trong 10 giây gần nhất trên CSDL dùng chung giữa mọi worker.
    """
    if not trung_tam_ws.chong_spam.kiem_tra_hop_le(f"{ma_phien}:{nguoi_gui_loai}"):
        return False
    moc = datetime.now(timezone.utc) - timedelta(seconds=10)
    so_tin_gan_day = (
        db.query(TinNhanHoTro)
        .filter(
            TinNhanHoTro.phien_ho_tro_id == ma_phien,
            TinNhanHoTro.nguoi_gui_loai == nguoi_gui_loai,
            TinNhanHoTro.thoi_gian_gui >= moc,
        )
        .count()
    )
    return so_tin_gan_day < trung_tam_ws.chong_spam.gioi_han_tin


def _dem_can_bo_online(db: Session) -> int:
    moc = datetime.now(timezone.utc) - timedelta(seconds=90)
    return (
        db.query(TrangThaiCanBo)
        .filter(TrangThaiCanBo.dang_truc_tuyen == True, TrangThaiCanBo.lan_cuoi_hoat_dong >= moc)
        .count()
    )


def _chuyen_phien_dto(phien: PhienHoTroTrucTiep) -> PhienLiveChatDto:
    ten_cb = phien.can_bo_phu_trach.ho_va_ten if phien.can_bo_phu_trach else None
    return PhienLiveChatDto(
        ma_phien_ho_tro=phien.ma_phien_ho_tro,
        ma_hien_thi=phien.ma_hien_thi,
        ten_nguoi_yeu_cau=phien.ten_nguoi_yeu_cau,
        doi_tuong=phien.doi_tuong,
        chu_de_ho_tro=phien.chu_de_ho_tro,
        trang_thai=phien.trang_thai,
        can_bo_phu_trach_id=phien.can_bo_phu_trach_id,
        ten_can_bo_phu_trach=ten_cb,
        nguoi_dong_phien=phien.nguoi_dong_phien,
        thoi_gian_tao=phien.thoi_gian_tao,
        thoi_gian_tiep_nhan=phien.thoi_gian_tiep_nhan,
        thoi_gian_ket_thuc=phien.thoi_gian_ket_thuc,
        thoi_gian_cap_nhat=phien.thoi_gian_cap_nhat,
    )


def _chuyen_ticket_dto(tk: TicketHoTro, bao_gom_noi_bo: bool = False) -> TicketHoTroDto:
    ten_cb = tk.can_bo_phu_trach.ho_va_ten if tk.can_bo_phu_trach else None
    return TicketHoTroDto(
        ma_ticket=tk.ma_ticket,
        ma_ticket_hien_thi=tk.ma_ticket_hien_thi,
        phien_ho_tro_id=tk.phien_ho_tro_id,
        tieu_de=tk.tieu_de,
        mo_ta=tk.mo_ta,
        trang_thai=tk.trang_thai,
        muc_do_uu_tien=tk.muc_do_uu_tien,
        can_bo_phu_trach_id=tk.can_bo_phu_trach_id,
        ten_can_bo_phu_trach=ten_cb,
        ghi_chu_noi_bo=tk.ghi_chu_noi_bo if bao_gom_noi_bo else None,
        thoi_gian_tao=tk.thoi_gian_tao,
        thoi_gian_cap_nhat=tk.thoi_gian_cap_nhat,
    )


def _kiem_tra_quyen_truy_cap_phien(
    phien: PhienHoTroTrucTiep,
    x_livechat_token: Optional[str],
    nguoi_dung: Optional[Dict[str, Any]],
) -> str:
    """Trả về 'CAN_BO' hoặc 'NGUOI_DUNG' nếu hợp lệ, ngược lại ném 403."""
    if nguoi_dung and (nguoi_dung.get("la_quan_tri") or nguoi_dung.get("la_can_bo")):
        if (
            phien.trang_thai == "DANG_TU_VAN"
            and phien.can_bo_phu_trach_id
            and str(phien.can_bo_phu_trach_id) != nguoi_dung["ma_nguoi_dung"]
            and not nguoi_dung.get("la_quan_tri")
        ):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Phiên này đang do cán bộ khác phụ trách.",
            )
        return "CAN_BO"

    if xac_minh_session_token(x_livechat_token, phien.ma_khach_truy_cap_hash):
        return "NGUOI_DUNG"

    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="Không có quyền truy cập phiên hỗ trợ này.",
    )


def _luu_tin_nhan_an_toan(
    db: Session,
    phien: PhienHoTroTrucTiep,
    nguoi_gui_loai: str,
    ten_nguoi_gui: str,
    noi_dung_tho: str,
    nguoi_gui_id: Optional[UUID] = None,
    client_msg_id: Optional[str] = None,
) -> TinNhanHoTro:
    noi_dung_sach = lam_sach_van_ban_live_chat(noi_dung_tho)
    if not noi_dung_sach:
        raise HTTPException(status_code=400, detail="Nội dung tin nhắn không được để trống.")

    if client_msg_id:
        ton_tai = (
            db.query(TinNhanHoTro)
            .filter(
                TinNhanHoTro.phien_ho_tro_id == phien.ma_phien_ho_tro,
                TinNhanHoTro.client_msg_id == client_msg_id,
            )
            .first()
        )
        if ton_tai:
            return ton_tai

    tin = TinNhanHoTro(
        ma_tin_nhan=uuid4(),
        phien_ho_tro_id=phien.ma_phien_ho_tro,
        client_msg_id=client_msg_id,
        nguoi_gui_loai=nguoi_gui_loai,
        nguoi_gui_id=nguoi_gui_id,
        ten_nguoi_gui=lam_sach_van_ban_live_chat(ten_nguoi_gui, 100) or "Người dùng",
        noi_dung=noi_dung_sach,
    )
    db.add(tin)
    try:
        db.commit()
        db.refresh(tin)
    except IntegrityError:
        db.rollback()
        if client_msg_id:
            ton_tai = (
                db.query(TinNhanHoTro)
                .filter(
                    TinNhanHoTro.phien_ho_tro_id == phien.ma_phien_ho_tro,
                    TinNhanHoTro.client_msg_id == client_msg_id,
                )
                .first()
            )
            if ton_tai:
                return ton_tai
        raise
    return tin


# -----------------------------------------------------------------------------
# 1. PUBLIC / SINH VIÊN
# -----------------------------------------------------------------------------

@live_chat_router.get("/trang-thai-can-bo")
def lay_trang_thai_can_bo(db: Session = Depends(lay_phien_csdl)):
    """Kiểm tra trung thực số cán bộ UTT đang trực tuyến."""
    so_online = _dem_can_bo_online(db)
    return {
        "so_can_bo_online": so_online,
        "co_can_bo_truc_tuyen": so_online > 0,
        "thong_bao": (
            f"Hiện có {so_online} cán bộ tư vấn UTT đang trực tuyến."
            if so_online > 0
            else "Hiện chưa có cán bộ tư vấn trực tuyến. Bạn có thể để lại yêu cầu hỗ trợ để cán bộ phản hồi."
        ),
        "trang_thai_da_worker": trung_tam_ws.trang_thai_da_worker(cai_dat.URL_CSDL),
    }


@live_chat_router.post("/phien", status_code=status.HTTP_201_CREATED)
async def tao_phien_ho_tro(
    yeu_cau: YeuCauTaoPhienLiveChat,
    db: Session = Depends(lay_phien_csdl),
):
    """Tạo phiên yêu cầu gặp cán bộ tư vấn + Ticket tương ứng, trả về session_token bí mật."""
    session_token = tao_session_token_live_chat()
    ma_phien = uuid4()
    ma_hien_thi = f"#UTT-{str(ma_phien).split('-')[0].upper()[:6]}"
    ten_sach = lam_sach_van_ban_live_chat(yeu_cau.ten_nguoi_yeu_cau or "Sinh viên / Khách", 100)
    chu_de_sach = lam_sach_van_ban_live_chat(yeu_cau.chu_de_ho_tro or "Yêu cầu tư vấn trực tiếp", 255)

    phien = PhienHoTroTrucTiep(
        ma_phien_ho_tro=ma_phien,
        phien_hoi_thoai_id=yeu_cau.phien_hoi_thoai_id,
        ma_khach_truy_cap_hash=bam_session_token(session_token),
        ma_hien_thi=ma_hien_thi,
        ten_nguoi_yeu_cau=ten_sach,
        doi_tuong=yeu_cau.doi_tuong or "KHAC",
        chu_de_ho_tro=chu_de_sach,
        trang_thai="CHO_TIEP_NHAN",
    )
    db.add(phien)
    db.flush()

    so_online = _dem_can_bo_online(db)
    ma_ticket_hien_thi = f"TK-{datetime.now(timezone.utc).strftime('%Y%m%d')}-{str(ma_phien).split('-')[0].upper()[:4]}"
    ticket = TicketHoTro(
        ma_ticket=uuid4(),
        ma_ticket_hien_thi=ma_ticket_hien_thi,
        phien_ho_tro_id=ma_phien,
        tieu_de=chu_de_sach,
        mo_ta=f"Yêu cầu hỗ trợ từ {ten_sach} (Đối tượng: {phien.doi_tuong}).",
        trang_thai="MOI",
        muc_do_uu_tien="TRUNG_BINH",
    )
    db.add(ticket)

    # Lưu ngữ cảnh hội thoại AI trước đó (nếu có) để cán bộ nắm bắt nhanh
    for tin_ai in yeu_cau.lich_su_ai[-6:]:
        loai = "TRO_LY_AI" if tin_ai.vai_tro == "tro_ly" else "NGUOI_DUNG"
        ten_g = "UTT AI Assistant" if loai == "TRO_LY_AI" else ten_sach
        db.add(
            TinNhanHoTro(
                ma_tin_nhan=uuid4(),
                phien_ho_tro_id=ma_phien,
                nguoi_gui_loai=loai,
                ten_nguoi_gui=ten_g,
                noi_dung=lam_sach_van_ban_live_chat(tin_ai.noi_dung, 2000),
            )
        )

    thong_bao_ht = (
        f"Đã tạo yêu cầu hỗ trợ {ma_hien_thi} (Ticket {ma_ticket_hien_thi}). Đang chờ cán bộ tư vấn UTT tiếp nhận."
        if so_online > 0
        else f"Hiện chưa có cán bộ tư vấn trực tuyến. Yêu cầu của bạn đã được ghi nhận ({ma_ticket_hien_thi}); bạn có thể để lại nội dung cần hỗ trợ."
    )
    db.add(
        TinNhanHoTro(
            ma_tin_nhan=uuid4(),
            phien_ho_tro_id=ma_phien,
            nguoi_gui_loai="HE_THONG",
            ten_nguoi_gui="Hệ thống UTT",
            noi_dung=thong_bao_ht,
        )
    )
    db.commit()
    db.refresh(phien)
    db.refresh(ticket)

    await trung_tam_ws.phat_su_kien(
        {
            "loai_su_kien": "PHIEN_MOI",
            "ma_phien_ho_tro": str(phien.ma_phien_ho_tro),
            "phien": _chuyen_phien_dto(phien).model_dump(mode="json"),
        },
        cai_dat.URL_CSDL,
    )

    return {
        "phien": _chuyen_phien_dto(phien),
        "session_token": session_token,
        "ticket": _chuyen_ticket_dto(ticket, bao_gom_noi_bo=False),
        "co_can_bo_truc_tuyen": so_online > 0,
        "so_can_bo_online": so_online,
    }


@live_chat_router.get("/phien/{ma_phien}")
def lay_chi_tiet_phien(
    ma_phien: UUID,
    x_livechat_token: Optional[str] = Header(None, alias="X-LiveChat-Token"),
    nguoi_dung: Optional[Dict[str, Any]] = Depends(lay_nguoi_dung_hien_tai_tuy_chon),
    db: Session = Depends(lay_phien_csdl),
):
    """Lấy thông tin phiên và toàn bộ lịch sử tin nhắn (kiểm tra quyền chặt chẽ)."""
    phien = db.query(PhienHoTroTrucTiep).filter(PhienHoTroTrucTiep.ma_phien_ho_tro == ma_phien).first()
    if not phien:
        raise HTTPException(status_code=404, detail="Không tìm thấy phiên hỗ trợ.")

    vai_tro_goi = _kiem_tra_quyen_truy_cap_phien(phien, x_livechat_token, nguoi_dung)
    tin_nhans = (
        db.query(TinNhanHoTro)
        .filter(TinNhanHoTro.phien_ho_tro_id == ma_phien)
        .order_by(TinNhanHoTro.thoi_gian_gui.asc())
        .all()
    )
    ticket = db.query(TicketHoTro).filter(TicketHoTro.phien_ho_tro_id == ma_phien).first()
    return {
        "phien": _chuyen_phien_dto(phien),
        "tin_nhan": [TinNhanLiveChatDto.model_validate(t) for t in tin_nhans],
        "ticket": _chuyen_ticket_dto(ticket, bao_gom_noi_bo=(vai_tro_goi == "CAN_BO")) if ticket else None,
    }


@live_chat_router.post("/phien/{ma_phien}/tin-nhan")
async def gui_tin_nhan_live_chat(
    ma_phien: UUID,
    yeu_cau: YeuCauGuiTinNhanLiveChat,
    x_livechat_token: Optional[str] = Header(None, alias="X-LiveChat-Token"),
    nguoi_dung: Optional[Dict[str, Any]] = Depends(lay_nguoi_dung_hien_tai_tuy_chon),
    db: Session = Depends(lay_phien_csdl),
):
    """Gửi tin nhắn vào phiên Live Chat (chống spam, chống nhân đôi, khóa nếu đã kết thúc)."""
    phien = db.query(PhienHoTroTrucTiep).filter(PhienHoTroTrucTiep.ma_phien_ho_tro == ma_phien).first()
    if not phien:
        raise HTTPException(status_code=404, detail="Không tìm thấy phiên hỗ trợ.")

    vai_tro_goi = _kiem_tra_quyen_truy_cap_phien(phien, x_livechat_token, nguoi_dung)
    if phien.trang_thai in ("DA_KET_THUC", "DA_HUY"):
        raise HTTPException(status_code=400, detail="Phiên hỗ trợ đã kết thúc, không thể gửi thêm tin nhắn.")

    if not _kiem_tra_chong_spam_phan_tan(db, ma_phien, vai_tro_goi):
        raise HTTPException(status_code=429, detail="Bạn gửi tin nhắn quá nhanh. Vui lòng đợi vài giây.")

    ten_gui = nguoi_dung["ho_va_ten"] if (vai_tro_goi == "CAN_BO" and nguoi_dung) else (phien.ten_nguoi_yeu_cau or "Người dùng")
    nguoi_gui_id = UUID(nguoi_dung["ma_nguoi_dung"]) if (vai_tro_goi == "CAN_BO" and nguoi_dung) else None

    tin = _luu_tin_nhan_an_toan(
        db=db,
        phien=phien,
        nguoi_gui_loai=vai_tro_goi,
        ten_nguoi_gui=ten_gui,
        noi_dung_tho=yeu_cau.noi_dung,
        nguoi_gui_id=nguoi_gui_id,
        client_msg_id=yeu_cau.client_msg_id,
    )
    dto = TinNhanLiveChatDto.model_validate(tin)

    await trung_tam_ws.phat_su_kien(
        {
            "loai_su_kien": "TIN_NHAN_MOI",
            "ma_phien_ho_tro": str(ma_phien),
            "tin_nhan": dto.model_dump(mode="json"),
        },
        cai_dat.URL_CSDL,
    )
    return dto


@live_chat_router.post("/phien/{ma_phien}/dong")
async def dong_phien_ho_tro(
    ma_phien: UUID,
    x_livechat_token: Optional[str] = Header(None, alias="X-LiveChat-Token"),
    nguoi_dung: Optional[Dict[str, Any]] = Depends(lay_nguoi_dung_hien_tai_tuy_chon),
    db: Session = Depends(lay_phien_csdl),
):
    """Đóng phiên tư vấn (người dùng hoặc cán bộ có quyền) và thông báo realtime cho cả hai bên."""
    phien = db.query(PhienHoTroTrucTiep).filter(PhienHoTroTrucTiep.ma_phien_ho_tro == ma_phien).first()
    if not phien:
        raise HTTPException(status_code=404, detail="Không tìm thấy phiên hỗ trợ.")

    vai_tro_goi = _kiem_tra_quyen_truy_cap_phien(phien, x_livechat_token, nguoi_dung)
    if phien.trang_thai in ("DA_KET_THUC", "DA_HUY"):
        return {"phien": _chuyen_phien_dto(phien), "thong_bao": "Phiên đã được đóng trước đó."}

    phien.trang_thai = "DA_KET_THUC"
    phien.nguoi_dong_phien = vai_tro_goi
    phien.thoi_gian_ket_thuc = datetime.now(timezone.utc)
    db.commit()
    db.refresh(phien)

    thong_bao_dong = (
        "Cán bộ tư vấn đã kết thúc phiên hỗ trợ."
        if vai_tro_goi == "CAN_BO"
        else "Người dùng đã kết thúc cuộc trò chuyện."
    )
    tin_ht = _luu_tin_nhan_an_toan(
        db=db,
        phien=phien,
        nguoi_gui_loai="HE_THONG",
        ten_nguoi_gui="Hệ thống UTT",
        noi_dung_tho=thong_bao_dong,
    )

    await trung_tam_ws.phat_su_kien(
        {
            "loai_su_kien": "DONG_PHIEN",
            "ma_phien_ho_tro": str(ma_phien),
            "phien": _chuyen_phien_dto(phien).model_dump(mode="json"),
            "tin_nhan": TinNhanLiveChatDto.model_validate(tin_ht).model_dump(mode="json"),
        },
        cai_dat.URL_CSDL,
    )
    return {"phien": _chuyen_phien_dto(phien), "thong_bao": thong_bao_dong}


# -----------------------------------------------------------------------------
# 2. QUẢN TRỊ & CÁN BỘ TƯ VẤN (JWT + RBAC)
# -----------------------------------------------------------------------------

@live_chat_router.post("/can-bo/heartbeat")
def cap_nhat_trang_thai_can_bo(
    yeu_cau: YeuCauHeartbeatCanBo,
    nguoi_dung: Dict[str, Any] = Depends(kiem_tra_quyen_quan_tri),
    db: Session = Depends(lay_phien_csdl),
):
    """Cập nhật trạng thái trực tuyến thực tế của cán bộ."""
    cb_id = UUID(nguoi_dung["ma_nguoi_dung"])
    trang_thai = db.query(TrangThaiCanBo).filter(TrangThaiCanBo.can_bo_id == cb_id).first()
    if not trang_thai:
        trang_thai = TrangThaiCanBo(
            can_bo_id=cb_id,
            dang_truc_tuyen=yeu_cau.dang_truc_tuyen,
            lan_cuoi_hoat_dong=datetime.now(timezone.utc),
        )
        db.add(trang_thai)
    else:
        trang_thai.dang_truc_tuyen = yeu_cau.dang_truc_tuyen
        trang_thai.lan_cuoi_hoat_dong = datetime.now(timezone.utc)
    db.commit()
    return {"dang_truc_tuyen": trang_thai.dang_truc_tuyen, "can_bo_online": _dem_can_bo_online(db)}


@live_chat_router.get("/quan-tri/tong-quan", response_model=PhanHoiTongQuanLiveChat)
def lay_tong_quan_live_chat(
    nguoi_dung: Dict[str, Any] = Depends(kiem_tra_quyen_quan_tri),
    db: Session = Depends(lay_phien_csdl),
):
    return PhanHoiTongQuanLiveChat(
        cho_tiep_nhan=db.query(PhienHoTroTrucTiep).filter(PhienHoTroTrucTiep.trang_thai == "CHO_TIEP_NHAN").count(),
        dang_tu_van=db.query(PhienHoTroTrucTiep).filter(PhienHoTroTrucTiep.trang_thai == "DANG_TU_VAN").count(),
        da_ket_thuc=db.query(PhienHoTroTrucTiep).filter(PhienHoTroTrucTiep.trang_thai == "DA_KET_THUC").count(),
        ticket_chua_giai_quyet=db.query(TicketHoTro).filter(TicketHoTro.trang_thai.in_(["MOI", "DANG_XU_LY"])).count(),
        can_bo_online=_dem_can_bo_online(db),
    )


@live_chat_router.get("/quan-tri/phien", response_model=List[PhienLiveChatDto])
def liet_ke_phien_ho_tro(
    trang_thai: Optional[str] = Query(None),
    nguoi_dung: Dict[str, Any] = Depends(kiem_tra_quyen_quan_tri),
    db: Session = Depends(lay_phien_csdl),
):
    """Liệt kê hàng chờ / đang tư vấn / đã kết thúc theo phạm vi RBAC."""
    q = db.query(PhienHoTroTrucTiep)
    if trang_thai:
        q = q.filter(PhienHoTroTrucTiep.trang_thai == trang_thai)
    if not nguoi_dung.get("la_quan_tri"):
        # Cán bộ thường chỉ thấy hàng chờ hoặc phiên do chính mình phụ trách
        cb_id = UUID(nguoi_dung["ma_nguoi_dung"])
        q = q.filter(or_(PhienHoTroTrucTiep.trang_thai == "CHO_TIEP_NHAN", PhienHoTroTrucTiep.can_bo_phu_trach_id == cb_id))
    danh_sach = q.order_by(PhienHoTroTrucTiep.thoi_gian_tao.desc()).limit(100).all()
    return [_chuyen_phien_dto(p) for p in danh_sach]


@live_chat_router.post("/quan-tri/phien/{ma_phien}/tiep-nhan")
async def tiep_nhan_phien(
    ma_phien: UUID,
    nguoi_dung: Dict[str, Any] = Depends(kiem_tra_quyen_quan_tri),
    db: Session = Depends(lay_phien_csdl),
):
    """Tiếp nhận phiên nguyên tử (atomic conditional UPDATE) — ngăn 2 cán bộ cùng nhận 1 phiên."""
    cb_id = UUID(nguoi_dung["ma_nguoi_dung"])
    hien_tai = datetime.now(timezone.utc)
    stmt = (
        update(PhienHoTroTrucTiep)
        .where(
            PhienHoTroTrucTiep.ma_phien_ho_tro == ma_phien,
            PhienHoTroTrucTiep.trang_thai == "CHO_TIEP_NHAN",
        )
        .values(
            trang_thai="DANG_TU_VAN",
            can_bo_phu_trach_id=cb_id,
            thoi_gian_tiep_nhan=hien_tai,
            thoi_gian_cap_nhat=hien_tai,
        )
    )
    res = db.execute(stmt)
    if res.rowcount != 1:
        db.rollback()
        ton_tai = db.query(PhienHoTroTrucTiep).filter(PhienHoTroTrucTiep.ma_phien_ho_tro == ma_phien).first()
        if not ton_tai:
            raise HTTPException(status_code=404, detail="Không tìm thấy phiên hỗ trợ.")
        raise HTTPException(status_code=409, detail="Phiên hỗ trợ đã được cán bộ khác tiếp nhận hoặc đã đóng.")

    # Đồng bộ Ticket sang DANG_XU_LY
    ticket = db.query(TicketHoTro).filter(TicketHoTro.phien_ho_tro_id == ma_phien).first()
    if ticket and ticket.trang_thai == "MOI":
        ticket.trang_thai = "DANG_XU_LY"
        ticket.can_bo_phu_trach_id = cb_id
    db.commit()

    phien = db.query(PhienHoTroTrucTiep).filter(PhienHoTroTrucTiep.ma_phien_ho_tro == ma_phien).first()
    tin_ht = _luu_tin_nhan_an_toan(
        db=db,
        phien=phien,
        nguoi_gui_loai="HE_THONG",
        ten_nguoi_gui="Hệ thống UTT",
        noi_dung_tho=f"Cán bộ tư vấn {nguoi_dung['ho_va_ten']} đã tiếp nhận phiên hỗ trợ.",
    )
    await trung_tam_ws.phat_su_kien(
        {
            "loai_su_kien": "TIEP_NHAN_PHIEN",
            "ma_phien_ho_tro": str(ma_phien),
            "phien": _chuyen_phien_dto(phien).model_dump(mode="json"),
            "tin_nhan": TinNhanLiveChatDto.model_validate(tin_ht).model_dump(mode="json"),
        },
        cai_dat.URL_CSDL,
    )
    return {"phien": _chuyen_phien_dto(phien), "thong_bao": "Tiếp nhận phiên thành công."}


@live_chat_router.get("/quan-tri/tickets", response_model=List[TicketHoTroDto])
def liet_ke_tickets(
    trang_thai: Optional[str] = Query(None),
    tu_khoa: Optional[str] = Query(None),
    nguoi_dung: Dict[str, Any] = Depends(kiem_tra_quyen_quan_tri),
    db: Session = Depends(lay_phien_csdl),
):
    q = db.query(TicketHoTro)
    if trang_thai:
        q = q.filter(TicketHoTro.trang_thai == trang_thai)
    if tu_khoa:
        tk = f"%{tu_khoa.strip()}%"
        q = q.filter(or_(TicketHoTro.ma_ticket_hien_thi.ilike(tk), TicketHoTro.tieu_de.ilike(tk)))
    if not nguoi_dung.get("la_quan_tri"):
        cb_id = UUID(nguoi_dung["ma_nguoi_dung"])
        q = q.filter(or_(TicketHoTro.can_bo_phu_trach_id == None, TicketHoTro.can_bo_phu_trach_id == cb_id))
    tickets = q.order_by(TicketHoTro.thoi_gian_tao.desc()).limit(100).all()
    return [_chuyen_ticket_dto(t, bao_gom_noi_bo=True) for t in tickets]


@live_chat_router.patch("/quan-tri/tickets/{ma_ticket}", response_model=TicketHoTroDto)
def cap_nhat_ticket(
    ma_ticket: UUID,
    yeu_cau: YeuCauCapNhatTicket,
    nguoi_dung: Dict[str, Any] = Depends(kiem_tra_quyen_quan_tri),
    db: Session = Depends(lay_phien_csdl),
):
    ticket = db.query(TicketHoTro).filter(TicketHoTro.ma_ticket == ma_ticket).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Không tìm thấy ticket.")

    cb_id = UUID(nguoi_dung["ma_nguoi_dung"])
    if not nguoi_dung.get("la_quan_tri"):
        if ticket.can_bo_phu_trach_id and ticket.can_bo_phu_trach_id != cb_id:
            raise HTTPException(status_code=403, detail="Không có quyền chỉnh sửa ticket của cán bộ khác.")
        if yeu_cau.can_bo_phu_trach_id and yeu_cau.can_bo_phu_trach_id != cb_id:
            raise HTTPException(status_code=403, detail="Chỉ quản trị viên mới có quyền phân công cho cán bộ khác.")

    if yeu_cau.trang_thai:
        if yeu_cau.trang_thai not in ("MOI", "DANG_XU_LY", "DA_GIAI_QUYET", "DA_DONG"):
            raise HTTPException(status_code=400, detail="Trạng thái ticket không hợp lệ.")
        ticket.trang_thai = yeu_cau.trang_thai
    if yeu_cau.muc_do_uu_tien:
        if yeu_cau.muc_do_uu_tien not in ("THAP", "TRUNG_BINH", "CAO"):
            raise HTTPException(status_code=400, detail="Mức độ ưu tiên không hợp lệ.")
        ticket.muc_do_uu_tien = yeu_cau.muc_do_uu_tien
    if yeu_cau.can_bo_phu_trach_id:
        cb_dich = db.query(NguoiDung).filter(NguoiDung.ma_nguoi_dung == yeu_cau.can_bo_phu_trach_id).first()
        if not cb_dich:
            raise HTTPException(status_code=404, detail="Không tìm thấy cán bộ được phân công.")
        ticket.can_bo_phu_trach_id = yeu_cau.can_bo_phu_trach_id
    if yeu_cau.ghi_chu_noi_bo is not None:
        ticket.ghi_chu_noi_bo = lam_sach_van_ban_live_chat(yeu_cau.ghi_chu_noi_bo, 2000)

    db.commit()
    db.refresh(ticket)
    return _chuyen_ticket_dto(ticket, bao_gom_noi_bo=True)


# -----------------------------------------------------------------------------
# 3. WEBSOCKET REALTIME (SINH VIÊN & CÁN BỘ)
# -----------------------------------------------------------------------------

@live_chat_router.websocket("/ws/phien/{ma_phien}")
async def websocket_phien_live_chat(
    ws: WebSocket,
    ma_phien: UUID,
):
    """
    WebSocket hai chiều cho một phiên Live Chat:
    - Kiểm tra Origin header khi handshake.
    - Từ chối truyền token qua query string để không lộ token trong access log.
    - Xác thực qua khung tin nhắn đầu tiên {"loai": "AUTH", "token": "..."}.
    - Tự suy luận vai trò CAN_BO / NGUOI_DUNG từ token phía server (không tin role client gửi).
    """
    if not _kiem_tra_origin_ws(ws):
        await ws.close(code=4403)
        return
    if ws.query_params.get("token"):
        await ws.close(code=4401)
        return

    await ws.accept()
    try:
        raw_auth = await asyncio.wait_for(ws.receive_text(), timeout=5.0)
        auth_msg = json.loads(raw_auth)
    except Exception:
        await ws.close(code=4401)
        return

    if not isinstance(auth_msg, dict) or auth_msg.get("loai") != "AUTH":
        await ws.close(code=4401)
        return

    token = auth_msg.get("token")
    if not isinstance(token, str) or not token.strip():
        await ws.close(code=4401)
        return

    with PhienLamViecCSDL() as db:
        phien = db.query(PhienHoTroTrucTiep).filter(PhienHoTroTrucTiep.ma_phien_ho_tro == ma_phien).first()
        if not phien:
            await ws.close(code=4404)
            return

        can_bo = lay_can_bo_tu_jwt_token(token, db)
        if can_bo:
            if (
                phien.trang_thai == "DANG_TU_VAN"
                and phien.can_bo_phu_trach_id
                and str(phien.can_bo_phu_trach_id) != can_bo["ma_nguoi_dung"]
                and not can_bo.get("la_quan_tri")
            ):
                await ws.close(code=4403)
                return
            vai_tro_ket_noi = "CAN_BO"
        elif xac_minh_session_token(token, phien.ma_khach_truy_cap_hash):
            vai_tro_ket_noi = "NGUOI_DUNG"
        else:
            await ws.close(code=4403)
            return

    trung_tam_ws.ket_noi_phien[str(ma_phien)].add(ws)
    await ws.send_text(json.dumps({"loai_su_kien": "AUTH_OK", "vai_tro": vai_tro_ket_noi}))
    try:
        while True:
            raw = await ws.receive_text()
            try:
                du_lieu = json.loads(raw)
            except json.JSONDecodeError:
                await ws.send_text(json.dumps({"loai_su_kien": "LOI", "thong_bao": "Định dạng JSON không hợp lệ."}))
                continue

            if du_lieu.get("loai") == "PING":
                await ws.send_text(json.dumps({"loai_su_kien": "PONG"}))
                continue

            noi_dung = (du_lieu.get("noi_dung") or "").strip()
            client_msg_id = du_lieu.get("client_msg_id")
            if not noi_dung:
                continue

            with PhienLamViecCSDL() as db:
                # Xác thực lại quyền & hạn dùng token đối với cán bộ khi gửi tin
                if vai_tro_ket_noi == "CAN_BO":
                    can_bo_moi = lay_can_bo_tu_jwt_token(token, db)
                    if not can_bo_moi:
                        await ws.send_text(json.dumps({"loai_su_kien": "LOI", "thong_bao": "Phiên đăng nhập cán bộ đã hết hạn hoặc bị thu hồi."}))
                        await ws.close(code=4401)
                        break
                    can_bo = can_bo_moi

                phien_db = db.query(PhienHoTroTrucTiep).filter(PhienHoTroTrucTiep.ma_phien_ho_tro == ma_phien).first()
                if not phien_db or phien_db.trang_thai in ("DA_KET_THUC", "DA_HUY"):
                    await ws.send_text(json.dumps({"loai_su_kien": "LOI", "thong_bao": "Phiên đã kết thúc, không thể gửi thêm tin nhắn."}))
                    continue

                if not _kiem_tra_chong_spam_phan_tan(db, ma_phien, vai_tro_ket_noi):
                    await ws.send_text(json.dumps({"loai_su_kien": "LOI", "thong_bao": "Gửi tin quá nhanh, vui lòng chậm lại."}))
                    continue

                ten_gui = can_bo["ho_va_ten"] if (vai_tro_ket_noi == "CAN_BO" and can_bo) else (phien_db.ten_nguoi_yeu_cau or "Người dùng")
                nguoi_gui_id = UUID(can_bo["ma_nguoi_dung"]) if (vai_tro_ket_noi == "CAN_BO" and can_bo) else None
                tin = _luu_tin_nhan_an_toan(
                    db=db,
                    phien=phien_db,
                    nguoi_gui_loai=vai_tro_ket_noi,
                    ten_nguoi_gui=ten_gui,
                    noi_dung_tho=noi_dung,
                    nguoi_gui_id=nguoi_gui_id,
                    client_msg_id=client_msg_id,
                )
                dto = TinNhanLiveChatDto.model_validate(tin)

            await trung_tam_ws.phat_su_kien(
                {
                    "loai_su_kien": "TIN_NHAN_MOI",
                    "ma_phien_ho_tro": str(ma_phien),
                    "tin_nhan": dto.model_dump(mode="json"),
                },
                cai_dat.URL_CSDL,
            )
    except WebSocketDisconnect:
        trung_tam_ws.huy_dang_ky_phien(str(ma_phien), ws)
    finally:
        trung_tam_ws.huy_dang_ky_phien(str(ma_phien), ws)


@live_chat_router.websocket("/ws/quan-tri")
async def websocket_quan_tri_live_chat(ws: WebSocket):
    """WebSocket thông báo hàng chờ & tin nhắn mới cho cán bộ tư vấn (AUTH frame JWT, kiểm tra Origin)."""
    if not _kiem_tra_origin_ws(ws):
        await ws.close(code=4403)
        return
    if ws.query_params.get("token"):
        await ws.close(code=4401)
        return

    await ws.accept()
    try:
        raw_auth = await asyncio.wait_for(ws.receive_text(), timeout=5.0)
        auth_msg = json.loads(raw_auth)
    except Exception:
        await ws.close(code=4401)
        return

    token = auth_msg.get("token") if isinstance(auth_msg, dict) and auth_msg.get("loai") == "AUTH" else None
    if not isinstance(token, str) or not token.strip():
        await ws.close(code=4401)
        return

    with PhienLamViecCSDL() as db:
        can_bo = lay_can_bo_tu_jwt_token(token, db)
        if not can_bo:
            await ws.close(code=4403)
            return
        cb_id = UUID(can_bo["ma_nguoi_dung"])
        tt = db.query(TrangThaiCanBo).filter(TrangThaiCanBo.can_bo_id == cb_id).first()
        if not tt:
            db.add(TrangThaiCanBo(can_bo_id=cb_id, dang_truc_tuyen=True, lan_cuoi_hoat_dong=datetime.now(timezone.utc)))
        else:
            tt.dang_truc_tuyen = True
            tt.lan_cuoi_hoat_dong = datetime.now(timezone.utc)
        db.commit()

    trung_tam_ws.ket_noi_quan_tri.add(ws)
    await ws.send_text(json.dumps({"loai_su_kien": "AUTH_OK", "vai_tro": "CAN_BO"}))
    try:
        while True:
            raw = await ws.receive_text()
            if raw == "PING":
                with PhienLamViecCSDL() as db:
                    if not lay_can_bo_tu_jwt_token(token, db):
                        await ws.close(code=4401)
                        break
                    tt = db.query(TrangThaiCanBo).filter(TrangThaiCanBo.can_bo_id == cb_id).first()
                    if tt:
                        tt.dang_truc_tuyen = True
                        tt.lan_cuoi_hoat_dong = datetime.now(timezone.utc)
                        db.commit()
                await ws.send_text(json.dumps({"loai_su_kien": "PONG"}))
    except WebSocketDisconnect:
        pass
    finally:
        trung_tam_ws.huy_dang_ky_quan_tri(ws)
        with PhienLamViecCSDL() as db:
            tt = db.query(TrangThaiCanBo).filter(TrangThaiCanBo.can_bo_id == cb_id).first()
            if tt:
                tt.dang_truc_tuyen = False
                db.commit()
