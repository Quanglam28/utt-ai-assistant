"""
Trung tâm WebSocket Live Chat hỗ trợ đa tiến trình (PostgreSQL LISTEN/NOTIFY + fallback cục bộ).
- Quản lý kết nối theo từng phiên hỗ trợ (phien_id) và kênh điều hành cán bộ (quan_tri).
- Chống spam trượt cửa sổ (sliding window rate limit) theo khóa phiên/người dùng.
"""

import asyncio
import json
import threading
import time
from collections import defaultdict, deque
from typing import Dict, Set, Any, Deque, Optional
from fastapi import WebSocket


class BoChongSpamLiveChat:
    """Giới hạn tần suất gửi tin nhắn thời gian thực (mặc định tối đa 10 tin / 10 giây)."""

    def __init__(self, gioi_han_tin: int = 10, cua_so_giay: float = 10.0):
        self.gioi_han_tin = gioi_han_tin
        self.cua_so_giay = cua_so_giay
        self._lich_su: Dict[str, Deque[float]] = defaultdict(deque)

    def kiem_tra_hop_le(self, khoa: str) -> bool:
        hien_tai = time.monotonic()
        dq = self._lich_su[khoa]
        while dq and (hien_tai - dq[0]) > self.cua_so_giay:
            dq.popleft()
        if len(dq) >= self.gioi_han_tin:
            return False
        dq.append(hien_tai)
        return True


class TrungTamWebSocketLiveChat:
    """Điều phối sự kiện WebSocket theo phiên & toàn cục, hỗ trợ multi-worker qua PostgreSQL NOTIFY."""

    KENH_PG = "utt_live_chat_events"

    def __init__(self):
        self.ket_noi_phien: Dict[str, Set[WebSocket]] = defaultdict(set)
        self.ket_noi_quan_tri: Set[WebSocket] = set()
        self.chong_spam = BoChongSpamLiveChat()
        self._pg_listener_task: Any = None
        self._dung_listener = False
        self.pg_listener_san_sang: bool = False
        self.pg_listener_loi: Optional[str] = None

    def trang_thai_da_worker(self, db_url: str = "") -> Dict[str, Any]:
        """Báo cáo trung thực trạng thái điều phối đa worker qua PostgreSQL LISTEN/NOTIFY."""
        la_pg = db_url.startswith("postgresql")
        ho_tro = la_pg and self.pg_listener_san_sang
        if ho_tro:
            che_do = "MULTI_WORKER_PG_ACTIVE"
        elif la_pg:
            che_do = "DEGRADED_SINGLE_WORKER"
        else:
            che_do = "LOCAL_MEMORY"
        return {
            "ho_tro_da_worker": ho_tro,
            "che_do": che_do,
            "pg_listener_san_sang": self.pg_listener_san_sang,
            "loi_listener": self.pg_listener_loi,
        }

    async def dang_ky_phien(self, ma_phien: str, ws: WebSocket):
        await ws.accept()
        self.ket_noi_phien[ma_phien].add(ws)

    def huy_dang_ky_phien(self, ma_phien: str, ws: WebSocket):
        if ma_phien in self.ket_noi_phien:
            self.ket_noi_phien[ma_phien].discard(ws)
            if not self.ket_noi_phien[ma_phien]:
                self.ket_noi_phien.pop(ma_phien, None)

    async def dang_ky_quan_tri(self, ws: WebSocket):
        await ws.accept()
        self.ket_noi_quan_tri.add(ws)

    def huy_dang_ky_quan_tri(self, ws: WebSocket):
        self.ket_noi_quan_tri.discard(ws)

    async def phat_cuc_bo(self, su_kien: Dict[str, Any]):
        """Phát sự kiện JSON tới các WebSocket đang kết nối trong worker hiện tại."""
        ma_phien = su_kien.get("ma_phien_ho_tro")
        thong_diep = json.dumps(su_kien, ensure_ascii=False, default=str)

        if ma_phien and ma_phien in self.ket_noi_phien:
            chep = list(self.ket_noi_phien[ma_phien])
            for ws in chep:
                try:
                    await ws.send_text(thong_diep)
                except Exception:
                    self.huy_dang_ky_phien(ma_phien, ws)

        if su_kien.get("thong_bao_quan_tri", True) and self.ket_noi_quan_tri:
            chep_qt = list(self.ket_noi_quan_tri)
            for ws in chep_qt:
                try:
                    await ws.send_text(thong_diep)
                except Exception:
                    self.huy_dang_ky_quan_tri(ws)

    async def phat_su_kien(self, su_kien: Dict[str, Any], db_url: str = ""):
        """
        Phát sự kiện tới tất cả worker:
        - Nếu dùng PostgreSQL và listener đang sẵn sàng (payload <= 7500 bytes): dùng NOTIFY.
        - Nếu listener mất kết nối / SQLite: báo trạng thái suy giảm và phát cục bộ.
        """
        payload = json.dumps(su_kien, ensure_ascii=False, default=str)
        if db_url.startswith("postgresql") and len(payload.encode("utf-8")) <= 7500 and self.pg_listener_san_sang:
            try:
                import psycopg
                conn_str = db_url.replace("postgresql+psycopg://", "postgresql://")
                with psycopg.connect(conn_str, autocommit=True) as conn:
                    conn.execute("SELECT pg_notify(%s, %s)", (self.KENH_PG, payload))
                return
            except Exception as exc:
                self.pg_listener_san_sang = False
                self.pg_listener_loi = type(exc).__name__
        await self.phat_cuc_bo(su_kien)

    async def khoi_dong_pg_listener(self, db_url: str):
        """Khởi động luồng nền lắng nghe PostgreSQL LISTEN (tương thích mọi event loop Windows/Linux)."""
        if not db_url.startswith("postgresql") or self._pg_listener_task is not None:
            return
        self._dung_listener = False
        loop = asyncio.get_running_loop()
        conn_str = db_url.replace("postgresql+psycopg://", "postgresql://")

        def _vong_lap_thread():
            import psycopg
            while not self._dung_listener:
                try:
                    with psycopg.connect(conn_str, autocommit=True) as conn:
                        conn.execute(f"LISTEN {self.KENH_PG}")
                        self.pg_listener_san_sang = True
                        self.pg_listener_loi = None
                        while not self._dung_listener:
                            for notify in conn.notifies(timeout=1.5):
                                if self._dung_listener:
                                    break
                                try:
                                    data = json.loads(notify.payload)
                                    asyncio.run_coroutine_threadsafe(self.phat_cuc_bo(data), loop)
                                except Exception:
                                    pass
                except Exception as exc:
                    self.pg_listener_san_sang = False
                    self.pg_listener_loi = type(exc).__name__
                    time.sleep(1.5)
            self.pg_listener_san_sang = False

        t = threading.Thread(target=_vong_lap_thread, name="pg-livechat-listener", daemon=True)
        t.start()
        self._pg_listener_task = t

    async def dung_pg_listener(self):
        self._dung_listener = True
        self.pg_listener_san_sang = False
        self._pg_listener_task = None


trung_tam_ws = TrungTamWebSocketLiveChat()
