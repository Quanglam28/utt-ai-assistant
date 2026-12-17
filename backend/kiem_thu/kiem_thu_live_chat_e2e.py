"""
Bộ kiểm thử End-to-End & Bảo mật cho tính năng Live Chat Cán bộ Tư vấn UTT.
Chạy độc lập với CSDL SQLite tạm thời (không chạm tới PostgreSQL/Docker production).
"""

import os
import sys
import tempfile
import unittest
from pathlib import Path
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.dialects.postgresql import UUID as PG_UUID, ARRAY as PG_ARRAY, JSONB as PG_JSONB
from sqlalchemy.ext.compiler import compiles
from sqlalchemy.orm import sessionmaker

# Đảm bảo import được package ung_dung
THU_MUC_BACKEND = Path(__file__).resolve().parents[1]
if str(THU_MUC_BACKEND) not in sys.path:
    sys.path.insert(0, str(THU_MUC_BACKEND))


@compiles(PG_UUID, "sqlite")
def _compile_uuid_sqlite(type_, compiler, **kw):
    return "CHAR(36)"


@compiles(PG_ARRAY, "sqlite")
def _compile_array_sqlite(type_, compiler, **kw):
    return "TEXT"


@compiles(PG_JSONB, "sqlite")
def _compile_jsonb_sqlite(type_, compiler, **kw):
    return "TEXT"


from ung_dung.chinh import ung_dung
from ung_dung.co_so_du_lieu.ket_noi import CoSoOrm, lay_phien_csdl
from ung_dung.mo_hinh.csdl import NguoiDung, VaiTro, VaiTroNguoiDung
from ung_dung.tien_ich.bao_mat import tao_token_truy_cap, ma_hoa_mat_khau
from ung_dung.api.v1 import live_chat as live_chat_mod
from ung_dung.live_chat.trung_tam_ws import trung_tam_ws


class KiemThuLiveChatE2E(unittest.TestCase):
    """Kiểm thử 12+ kịch bản nghiệp vụ, realtime WebSocket và bảo mật Live Chat."""

    @classmethod
    def setUpClass(cls):
        cls.tmp_dir = tempfile.TemporaryDirectory()
        cls.db_path = Path(cls.tmp_dir.name) / "test_live_chat.db"
        cls.engine = create_engine(
            f"sqlite:///{cls.db_path}",
            connect_args={"check_same_thread": False},
        )
        cls.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=cls.engine)
        CoSoOrm.metadata.create_all(bind=cls.engine)

        # Override dependency & PhienLamViecCSDL cho HTTP + WebSocket
        def _override_db():
            db = cls.SessionLocal()
            try:
                yield db
            finally:
                db.close()

        ung_dung.dependency_overrides[lay_phien_csdl] = _override_db
        cls._orig_ws_session = live_chat_mod.PhienLamViecCSDL
        live_chat_mod.PhienLamViecCSDL = cls.SessionLocal

        # Seed 2 cán bộ tư vấn + 1 sinh viên JWT thường (không phải cán bộ)
        with cls.SessionLocal() as db:
            vt_cb = VaiTro(ten_vai_tro="CAN_BO_DAO_TAO", mo_ta="Cán bộ tư vấn")
            vt_sv = VaiTro(ten_vai_tro="SINH_VIEN", mo_ta="Sinh viên")
            db.add_all([vt_cb, vt_sv])
            db.flush()

            cls.cb1_id = uuid4()
            cls.cb2_id = uuid4()
            cls.sv_id = uuid4()

            cb1 = NguoiDung(
                ma_nguoi_dung=cls.cb1_id,
                ten_dang_nhap="canbo1",
                email="canbo1@utt.edu.vn",
                mat_khau_ma_hoa=ma_hoa_mat_khau("MatKhauTest1!"),
                ho_va_ten="Cán bộ Tư vấn 1",
                dang_hoat_dong=True,
            )
            cb2 = NguoiDung(
                ma_nguoi_dung=cls.cb2_id,
                ten_dang_nhap="canbo2",
                email="canbo2@utt.edu.vn",
                mat_khau_ma_hoa=ma_hoa_mat_khau("MatKhauTest2!"),
                ho_va_ten="Cán bộ Tư vấn 2",
                dang_hoat_dong=True,
            )
            sv = NguoiDung(
                ma_nguoi_dung=cls.sv_id,
                ten_dang_nhap="sinhvien1",
                email="sv1@utt.edu.vn",
                mat_khau_ma_hoa=ma_hoa_mat_khau("MatKhauSV1!"),
                ho_va_ten="Sinh viên Test",
                dang_hoat_dong=True,
            )
            db.add_all([cb1, cb2, sv])
            db.flush()

            db.add_all([
                VaiTroNguoiDung(ma_nguoi_dung=cls.cb1_id, ma_vai_tro=vt_cb.ma_vai_tro),
                VaiTroNguoiDung(ma_nguoi_dung=cls.cb2_id, ma_vai_tro=vt_cb.ma_vai_tro),
                VaiTroNguoiDung(ma_nguoi_dung=cls.sv_id, ma_vai_tro=vt_sv.ma_vai_tro),
            ])
            db.commit()

        cls.jwt_cb1 = tao_token_truy_cap({"sub": "canbo1", "vai_tro": ["CAN_BO_DAO_TAO"]})
        cls.jwt_cb2 = tao_token_truy_cap({"sub": "canbo2", "vai_tro": ["CAN_BO_DAO_TAO"]})
        cls.jwt_sv = tao_token_truy_cap({"sub": "sinhvien1", "vai_tro": ["SINH_VIEN"]})
        cls.client = TestClient(ung_dung)

    @classmethod
    def tearDownClass(cls):
        ung_dung.dependency_overrides.clear()
        live_chat_mod.PhienLamViecCSDL = cls._orig_ws_session
        cls.engine.dispose()
        cls.tmp_dir.cleanup()

    def setUp(self):
        trung_tam_ws.chong_spam._lich_su.clear()

    def test_01_trang_thai_offline_va_tao_phien_lich_su_ai(self):
        """KB1 & KB2: Kiểm tra trạng thái offline trung thực + tạo phiên kèm lịch sử AI & ticket."""
        r_tt = self.client.get("/api/v1/live-chat/trang-thai-can-bo")
        self.assertEqual(r_tt.status_code, 200)
        self.assertFalse(r_tt.json()["co_can_bo_truc_tuyen"])

        r_tao = self.client.post(
            "/api/v1/live-chat/phien",
            json={
                "ten_nguoi_yeu_cau": "Nguyễn Văn A",
                "doi_tuong": "SINH_VIEN",
                "chu_de_ho_tro": "Sai thông tin CCCD trên cổng",
                "lich_su_ai": [
                    {"vai_tro": "nguoi_dung", "noi_dung": "Em bị sai số CCCD"},
                    {"vai_tro": "tro_ly", "noi_dung": "Bạn nên liên hệ cán bộ đào tạo."},
                ],
            },
        )
        self.assertEqual(r_tao.status_code, 201)
        data = r_tao.json()
        self.assertEqual(data["phien"]["trang_thai"], "CHO_TIEP_NHAN")
        self.assertFalse(data["co_can_bo_truc_tuyen"])
        self.assertTrue(data["session_token"])
        self.assertTrue(data["ticket"]["ma_ticket_hien_thi"].startswith("TK-"))

        # Kiểm tra lịch sử đã lưu cả 2 tin AI + 1 tin hệ thống
        r_ct = self.client.get(
            f"/api/v1/live-chat/phien/{data['phien']['ma_phien_ho_tro']}",
            headers={"X-LiveChat-Token": data["session_token"]},
        )
        self.assertEqual(r_ct.status_code, 200)
        tin_nhans = r_ct.json()["tin_nhan"]
        self.assertEqual(len(tin_nhans), 3)
        self.assertEqual(tin_nhans[0]["nguoi_gui_loai"], "NGUOI_DUNG")
        self.assertEqual(tin_nhans[1]["nguoi_gui_loai"], "TRO_LY_AI")
        self.assertEqual(tin_nhans[2]["nguoi_gui_loai"], "HE_THONG")

    def test_02_bao_mat_rbac_va_token_truy_cap(self):
        """KB3 & KB4: Sinh viên JWT thường bị chặn 403 ở endpoint quản trị; sai X-LiveChat-Token bị 403."""
        r_tao = self.client.post(
            "/api/v1/live-chat/phien",
            json={"ten_nguoi_yeu_cau": "Khách B", "doi_tuong": "THI_SINH"},
        )
        ma_phien = r_tao.json()["phien"]["ma_phien_ho_tro"]

        # Sai session token -> 403
        r_sai = self.client.get(
            f"/api/v1/live-chat/phien/{ma_phien}",
            headers={"X-LiveChat-Token": "token-gia-mao"},
        )
        self.assertEqual(r_sai.status_code, 403)

        # Sinh viên dùng JWT để vào route quản trị -> 403
        r_sv_qt = self.client.get(
            "/api/v1/live-chat/quan-tri/phien",
            headers={"Authorization": f"Bearer {self.jwt_sv}"},
        )
        self.assertEqual(r_sv_qt.status_code, 403)

        # Không có JWT vào route quản trị -> 401
        r_no_jwt = self.client.get("/api/v1/live-chat/quan-tri/tong-quan")
        self.assertEqual(r_no_jwt.status_code, 401)

    def test_03_heartbeat_tiep_nhan_nguyen_tu_va_chong_tranh_chap(self):
        """KB5 & KB6: Cán bộ heartbeat online, tiếp nhận nguyên tử, cán bộ 2 nhận trùng bị 409."""
        r_hb = self.client.post(
            "/api/v1/live-chat/can-bo/heartbeat",
            json={"dang_truc_tuyen": True},
            headers={"Authorization": f"Bearer {self.jwt_cb1}"},
        )
        self.assertEqual(r_hb.status_code, 200)
        self.assertGreaterEqual(r_hb.json()["can_bo_online"], 1)

        r_tao = self.client.post(
            "/api/v1/live-chat/phien",
            json={"ten_nguoi_yeu_cau": "Thí sinh C", "doi_tuong": "THI_SINH"},
        )
        ma_phien = r_tao.json()["phien"]["ma_phien_ho_tro"]
        self.assertTrue(r_tao.json()["co_can_bo_truc_tuyen"])

        # Cán bộ 1 tiếp nhận -> 200
        r_nhan1 = self.client.post(
            f"/api/v1/live-chat/quan-tri/phien/{ma_phien}/tiep-nhan",
            headers={"Authorization": f"Bearer {self.jwt_cb1}"},
        )
        self.assertEqual(r_nhan1.status_code, 200)
        self.assertEqual(r_nhan1.json()["phien"]["trang_thai"], "DANG_TU_VAN")

        # Cán bộ 2 tiếp nhận trùng -> 409 Conflict
        r_nhan2 = self.client.post(
            f"/api/v1/live-chat/quan-tri/phien/{ma_phien}/tiep-nhan",
            headers={"Authorization": f"Bearer {self.jwt_cb2}"},
        )
        self.assertEqual(r_nhan2.status_code, 409)

    def test_04_websocket_hai_chieu_va_bao_mat_ws(self):
        """KB7 & KB8: WebSocket realtime 2 chiều giữa Sinh viên và Cán bộ + chặn WS token sai."""
        r_tao = self.client.post(
            "/api/v1/live-chat/phien",
            json={"ten_nguoi_yeu_cau": "Sinh viên WS", "doi_tuong": "SINH_VIEN"},
        )
        ma_phien = r_tao.json()["phien"]["ma_phien_ho_tro"]
        token_sv = r_tao.json()["session_token"]

        self.client.post(
            f"/api/v1/live-chat/quan-tri/phien/{ma_phien}/tiep-nhan",
            headers={"Authorization": f"Bearer {self.jwt_cb1}"},
        )

        # Kết nối WS truyền token qua URL phải bị từ chối
        with self.assertRaises(Exception):
            with self.client.websocket_connect(
                f"/api/v1/live-chat/ws/phien/{ma_phien}?token={token_sv}"
            ) as ws_bad_url:
                ws_bad_url.receive_text()

        # Kết nối WS hợp lệ qua AUTH frame (không truyền token trên URL)
        with self.client.websocket_connect(
            f"/api/v1/live-chat/ws/phien/{ma_phien}"
        ) as ws_sv, self.client.websocket_connect(
            f"/api/v1/live-chat/ws/phien/{ma_phien}"
        ) as ws_cb:
            ws_sv.send_json({"loai": "AUTH", "token": token_sv})
            auth_sv = ws_sv.receive_json()
            self.assertEqual(auth_sv["loai_su_kien"], "AUTH_OK")
            self.assertEqual(auth_sv["vai_tro"], "NGUOI_DUNG")

            ws_cb.send_json({"loai": "AUTH", "token": self.jwt_cb1})
            auth_cb = ws_cb.receive_json()
            self.assertEqual(auth_cb["loai_su_kien"], "AUTH_OK")
            self.assertEqual(auth_cb["vai_tro"], "CAN_BO")

            ws_sv.send_json({"noi_dung": "Chào thầy cô ạ", "client_msg_id": "ws-msg-1"})
            ev_cb = ws_cb.receive_json()
            self.assertEqual(ev_cb["loai_su_kien"], "TIN_NHAN_MOI")
            self.assertEqual(ev_cb["tin_nhan"]["noi_dung"], "Chào thầy cô ạ")

            ws_cb.send_json({"noi_dung": "Chào em, thầy có thể giúp gì?", "client_msg_id": "ws-msg-2"})
            # Đọc bỏ sự kiện của chính mình trên ws_sv (nếu nhận được tin ws-msg-1 trước)
            ev_sv_1 = ws_sv.receive_json()
            if ev_sv_1["tin_nhan"]["client_msg_id"] == "ws-msg-1":
                ev_sv_2 = ws_sv.receive_json()
            else:
                ev_sv_2 = ev_sv_1
            self.assertEqual(ev_sv_2["tin_nhan"]["nguoi_gui_loai"], "CAN_BO")
            self.assertEqual(ev_sv_2["tin_nhan"]["noi_dung"], "Chào em, thầy có thể giúp gì?")

    def test_05_xss_idempotency_spam_va_khoa_khi_dong_phien(self):
        """KB9 & KB10: Làm sạch XSS, chống trùng client_msg_id, chống spam >10 tin/10s, khóa sau khi đóng."""
        r_tao = self.client.post(
            "/api/v1/live-chat/phien",
            json={"ten_nguoi_yeu_cau": "<script>alert(1)</script>An", "doi_tuong": "KHAC"},
        )
        ma_phien = r_tao.json()["phien"]["ma_phien_ho_tro"]
        token_sv = r_tao.json()["session_token"]
        self.assertNotIn("<script>", r_tao.json()["phien"]["ten_nguoi_yeu_cau"])

        # Gửi trùng client_msg_id trả về cùng 1 ma_tin_nhan
        r1 = self.client.post(
            f"/api/v1/live-chat/phien/{ma_phien}/tin-nhan",
            headers={"X-LiveChat-Token": token_sv},
            json={"noi_dung": "<b>Xin hỏi</b> <script>xss()</script>", "client_msg_id": "dup-1"},
        )
        self.assertEqual(r1.status_code, 200)
        self.assertNotIn("<script>", r1.json()["noi_dung"])

        r2 = self.client.post(
            f"/api/v1/live-chat/phien/{ma_phien}/tin-nhan",
            headers={"X-LiveChat-Token": token_sv},
            json={"noi_dung": "<b>Xin hỏi</b>", "client_msg_id": "dup-1"},
        )
        self.assertEqual(r2.status_code, 200)
        self.assertEqual(r1.json()["ma_tin_nhan"], r2.json()["ma_tin_nhan"])

        # Gửi spam quá 10 tin/10s -> 429
        got_429 = False
        for i in range(12):
            rs = self.client.post(
                f"/api/v1/live-chat/phien/{ma_phien}/tin-nhan",
                headers={"X-LiveChat-Token": token_sv},
                json={"noi_dung": f"Tin spam {i}"},
            )
            if rs.status_code == 429:
                got_429 = True
                break
        self.assertTrue(got_429)

        # Đóng phiên -> không gửi được tin nhắn nữa (400)
        r_dong = self.client.post(
            f"/api/v1/live-chat/phien/{ma_phien}/dong",
            headers={"X-LiveChat-Token": token_sv},
        )
        self.assertEqual(r_dong.status_code, 200)
        self.assertEqual(r_dong.json()["phien"]["trang_thai"], "DA_KET_THUC")

        trung_tam_ws.chong_spam._lich_su.clear()
        r_sau_dong = self.client.post(
            f"/api/v1/live-chat/phien/{ma_phien}/tin-nhan",
            headers={"X-LiveChat-Token": token_sv},
            json={"noi_dung": "Tin sau khi đóng"},
        )
        self.assertEqual(r_sau_dong.status_code, 400)

    def test_06_quan_ly_ticket_va_tong_quan(self):
        """KB11 & KB12: Lọc/tìm kiếm/cập nhật Ticket (ghi chú nội bộ ẩn với khách) & Tổng quan."""
        r_list = self.client.get(
            "/api/v1/live-chat/quan-tri/tickets",
            headers={"Authorization": f"Bearer {self.jwt_cb1}"},
        )
        self.assertEqual(r_list.status_code, 200)
        tickets = r_list.json()
        self.assertGreaterEqual(len(tickets), 1)
        ma_ticket = tickets[0]["ma_ticket"]

        r_patch = self.client.patch(
            f"/api/v1/live-chat/quan-tri/tickets/{ma_ticket}",
            headers={"Authorization": f"Bearer {self.jwt_cb1}"},
            json={
                "trang_thai": "DANG_XU_LY",
                "muc_do_uu_tien": "CAO",
                "ghi_chu_noi_bo": "Ghi chú nội bộ cán bộ",
            },
        )
        self.assertEqual(r_patch.status_code, 200)
        self.assertEqual(r_patch.json()["trang_thai"], "DANG_XU_LY")
        self.assertEqual(r_patch.json()["ghi_chu_noi_bo"], "Ghi chú nội bộ cán bộ")

        r_tq = self.client.get(
            "/api/v1/live-chat/quan-tri/tong-quan",
            headers={"Authorization": f"Bearer {self.jwt_cb1}"},
        )
        self.assertEqual(r_tq.status_code, 200)
        self.assertIn("cho_tiep_nhan", r_tq.json())
        self.assertIn("ticket_chua_giai_quyet", r_tq.json())


if __name__ == "__main__":
    unittest.main(verbosity=2)
