"""
Kiểm thử tích hợp đa worker thực tế (2 tiến trình Uvicorn + PostgreSQL 16 LISTEN/NOTIFY).
Kiểm tra:
1. Cả 2 worker đều báo cáo MULTI_WORKER_PG_ACTIVE.
2. Cấu trúc PK/FK/UNIQUE constraint trên PostgreSQL 16 staging.
3. Bảo mật WebSocket: chặn ?token= trên URL, chặn Origin lạ, AUTH frame, hết hạn JWT, không tin role client gửi.
4. Giao tiếp WebSocket xuyên worker (Sinh viên ở Worker 1 <-> Cán bộ ở Worker 2 qua LISTEN/NOTIFY).
5. Tiếp nhận phiên đồng thời giữa Worker 1 và Worker 2 (1 thành công 200, 1 bị 409 Conflict).
6. Chống spam phân tán xuyên worker (tổng 10 tin/10s giữa cả 2 worker, tin thứ 11 bị 429).
"""

import asyncio
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import httpx
import psycopg
import websockets

THU_MUC_BACKEND = Path(__file__).resolve().parents[1]
if str(THU_MUC_BACKEND) not in sys.path:
    sys.path.insert(0, str(THU_MUC_BACKEND))

from ung_dung.tien_ich.bao_mat import tao_token_truy_cap

W1_HTTP = "http://127.0.0.1:8001"
W2_HTTP = "http://127.0.0.1:8002"
W1_WS = "ws://127.0.0.1:8001"
W2_WS = "ws://127.0.0.1:8002"
PG_DSN = "postgresql://utt_ung_dung@127.0.0.1:5435/utt_ai_assistant_staging"


def kiem_tra_schema_postgres():
    with psycopg.connect(PG_DSN) as conn:
        fks = conn.execute(
            """
            SELECT count(*) FROM information_schema.table_constraints
            WHERE table_schema='public'
              AND constraint_type='FOREIGN KEY'
              AND table_name IN ('phien_ho_tro_truc_tiep','tin_nhan_ho_tro','ticket_ho_tro','trang_thai_can_bo')
            """
        ).fetchone()[0]
        pks = conn.execute(
            """
            SELECT count(*) FROM information_schema.table_constraints
            WHERE table_schema='public'
              AND constraint_type='PRIMARY KEY'
              AND table_name IN ('phien_ho_tro_truc_tiep','tin_nhan_ho_tro','ticket_ho_tro','trang_thai_can_bo')
            """
        ).fetchone()[0]
        uq = conn.execute(
            """
            SELECT count(*) FROM information_schema.table_constraints
            WHERE table_schema='public'
              AND constraint_type='UNIQUE'
              AND constraint_name='uq_livechat_client_msg'
            """
        ).fetchone()[0]
    assert pks == 4, f"Kỳ vọng 4 PK, thực tế {pks}"
    assert fks >= 6, f"Kỳ vọng >= 6 FK, thực tế {fks}"
    assert uq == 1, f"Kỳ vọng 1 UNIQUE constraint uq_livechat_client_msg, thực tế {uq}"
    print(f"[PASS] Schema PostgreSQL 16: PK={pks}, FK={fks}, uq_livechat_client_msg={uq}")


async def chay_kiem_thu_async():
    kiem_tra_schema_postgres()

    async with httpx.AsyncClient(timeout=10.0) as client:
        # 1. Kiểm tra cả 2 worker đều kích hoạt MULTI_WORKER_PG_ACTIVE
        for idx, base in enumerate([W1_HTTP, W2_HTTP], 1):
            r = await client.get(f"{base}/api/v1/live-chat/trang-thai-can-bo")
            assert r.status_code == 200
            dw = r.json()["trang_thai_da_worker"]
            assert dw["ho_tro_da_worker"] is True, f"Worker {idx} chưa bật đa worker: {dw}"
            assert dw["che_do"] == "MULTI_WORKER_PG_ACTIVE", f"Worker {idx} chế độ sai: {dw}"
        print("[PASS] Cả 2 worker đều báo cáo MULTI_WORKER_PG_ACTIVE qua PostgreSQL LISTEN/NOTIFY")

        # Đăng nhập 2 cán bộ thực tế từ PostgreSQL staging
        r_l1 = await client.post(f"{W1_HTTP}/api/v1/xac-thuc/dang-nhap", json={"ten_dang_nhap": "canbo_utt", "mat_khau": "CanBo@2026!"})
        r_l2 = await client.post(f"{W2_HTTP}/api/v1/xac-thuc/dang-nhap", json={"ten_dang_nhap": "canbo_utt_2", "mat_khau": "CanBo2@2026!"})
        r_sv = await client.post(f"{W1_HTTP}/api/v1/xac-thuc/dang-nhap", json={"ten_dang_nhap": "sv_utt", "mat_khau": "SinhVien@2026!"})
        assert r_l1.status_code == 200 and r_l2.status_code == 200 and r_sv.status_code == 200
        jwt_cb1 = r_l1.json()["ma_truy_cap"]
        jwt_cb2 = r_l2.json()["ma_truy_cap"]
        jwt_sv = r_sv.json()["ma_truy_cap"]

        # Tạo phiên ở Worker 1
        r_tao = await client.post(
            f"{W1_HTTP}/api/v1/live-chat/phien",
            json={"ten_nguoi_yeu_cau": "Nguyễn Minh Staging", "doi_tuong": "SINH_VIEN", "chu_de_ho_tro": "Test đa worker"},
        )
        assert r_tao.status_code == 201
        ma_phien = r_tao.json()["phien"]["ma_phien_ho_tro"]
        token_sv = r_tao.json()["session_token"]

        # 2. Kiểm tra bảo mật WS: chặn query-string token & Origin lạ & token hết hạn
        try:
            async with websockets.connect(f"{W1_WS}/api/v1/live-chat/ws/phien/{ma_phien}?token={token_sv}") as ws_q:
                await ws_q.recv()
            raise AssertionError("Phải chặn ?token= trong query string")
        except (websockets.exceptions.InvalidStatus, websockets.exceptions.ConnectionClosedError):
            pass

        try:
            async with websockets.connect(
                f"{W1_WS}/api/v1/live-chat/ws/phien/{ma_phien}",
                origin="https://evil.example.com",
            ) as ws_o:
                await ws_o.recv()
            raise AssertionError("Phải chặn Origin lạ")
        except (websockets.exceptions.InvalidStatus, websockets.exceptions.ConnectionClosedError):
            pass

        jwt_het_han = tao_token_truy_cap({"sub": "canbo_utt", "vai_tro": ["CAN_BO_DAO_TAO"]}, thoi_han_phut=-5)
        async with websockets.connect(f"{W2_WS}/api/v1/live-chat/ws/quan-tri", origin="http://localhost:5173") as ws_exp:
            await ws_exp.send(json.dumps({"loai": "AUTH", "token": jwt_het_han}))
            try:
                await ws_exp.recv()
                raise AssertionError("Phải từ chối JWT hết hạn")
            except websockets.exceptions.ConnectionClosedError as e:
                assert e.code == 4403

        # Sinh viên dùng JWT SINH_VIEN không thể vào /ws/quan-tri
        async with websockets.connect(f"{W2_WS}/api/v1/live-chat/ws/quan-tri", origin="http://localhost:5173") as ws_sv_qt:
            await ws_sv_qt.send(json.dumps({"loai": "AUTH", "token": jwt_sv}))
            try:
                await ws_sv_qt.recv()
                raise AssertionError("Phải từ chối JWT SINH_VIEN ở /ws/quan-tri")
            except websockets.exceptions.ConnectionClosedError as e:
                assert e.code == 4403
        print("[PASS] Bảo mật WS: chặn ?token=, chặn Origin lạ, từ chối JWT hết hạn & RBAC SINH_VIEN")

        # 3. Tiếp nhận phiên đồng thời giữa Worker 1 và Worker 2
        def _claim_sync(url: str, jwt: str) -> int:
            with httpx.Client(timeout=10.0) as c:
                return c.post(
                    f"{url}/api/v1/live-chat/quan-tri/phien/{ma_phien}/tiep-nhan",
                    headers={"Authorization": f"Bearer {jwt}"},
                ).status_code

        with ThreadPoolExecutor(max_workers=2) as pool:
            f1 = pool.submit(_claim_sync, W1_HTTP, jwt_cb1)
            f2 = pool.submit(_claim_sync, W2_HTTP, jwt_cb2)
            codes = sorted([f1.result(), f2.result()])
        assert codes == [200, 409], f"Kỳ vọng [200, 409], thực tế {codes}"
        # Xác định cán bộ thắng để kết nối WS
        r_ct = await client.get(f"{W1_HTTP}/api/v1/live-chat/phien/{ma_phien}", headers={"X-LiveChat-Token": token_sv})
        cb_thang_jwt = jwt_cb1 if r_ct.json()["phien"]["ten_can_bo_phu_trach"] == "Cán bộ Tư vấn UTT" else jwt_cb2
        print(f"[PASS] Tiếp nhận nguyên tử đồng thời giữa Worker 1 & Worker 2: {codes}")

        # 4. Giao tiếp WebSocket xuyên worker (Sinh viên -> Worker 1, Cán bộ -> Worker 2)
        async with websockets.connect(f"{W1_WS}/api/v1/live-chat/ws/phien/{ma_phien}", origin="http://localhost:5173") as ws_sv, \
                   websockets.connect(f"{W2_WS}/api/v1/live-chat/ws/phien/{ma_phien}", origin="http://localhost:5173") as ws_cb:
            await ws_sv.send(json.dumps({"loai": "AUTH", "token": token_sv, "role": "can_bo"}))  # cố tình giả mạo role
            auth_sv = json.loads(await ws_sv.recv())
            assert auth_sv["loai_su_kien"] == "AUTH_OK" and auth_sv["vai_tro"] == "NGUOI_DUNG", f"Không được tin role client gửi: {auth_sv}"

            await ws_cb.send(json.dumps({"loai": "AUTH", "token": cb_thang_jwt}))
            auth_cb = json.loads(await ws_cb.recv())
            assert auth_cb["loai_su_kien"] == "AUTH_OK" and auth_cb["vai_tro"] == "CAN_BO"

            # Sinh viên gửi qua WS Worker 1 -> Cán bộ nhận qua Worker 2 (NOTIFY)
            await ws_sv.send(json.dumps({"noi_dung": "Xin chào từ Worker 1", "client_msg_id": "mw-msg-1"}))
            ev_cb = json.loads(await asyncio.wait_for(ws_cb.recv(), timeout=5.0))
            assert ev_cb["loai_su_kien"] == "TIN_NHAN_MOI"
            assert ev_cb["tin_nhan"]["noi_dung"] == "Xin chào từ Worker 1"

            # Kiểm tra tin nhắn đã commit trong PostgreSQL ngay khi nhận
            with psycopg.connect(PG_DSN) as conn:
                cnt = conn.execute("SELECT count(*) FROM tin_nhan_ho_tro WHERE phien_ho_tro_id=%s AND client_msg_id='mw-msg-1'", (ma_phien,)).fetchone()[0]
                assert cnt == 1

            # Cán bộ gửi qua WS Worker 2 -> Sinh viên nhận qua Worker 1 (NOTIFY)
            await ws_cb.send(json.dumps({"noi_dung": "Chào em từ Worker 2", "client_msg_id": "mw-msg-2"}))
            while True:
                ev_sv = json.loads(await asyncio.wait_for(ws_sv.recv(), timeout=5.0))
                if ev_sv.get("tin_nhan", {}).get("client_msg_id") == "mw-msg-2":
                    break
            assert ev_sv["tin_nhan"]["nguoi_gui_loai"] == "CAN_BO"
        print("[PASS] Giao tiếp WebSocket 2 chiều xuyên Worker 1 <-> Worker 2 qua PostgreSQL LISTEN/NOTIFY")

        # 5. Chống spam phân tán xuyên worker: gửi 5 tin vào W1 + 4 tin vào W2 (cộng 1 tin WS ở trên = 10), tin thứ 11 vào W2 bị 429
        for i in range(5):
            r_ok = await client.post(f"{W1_HTTP}/api/v1/live-chat/phien/{ma_phien}/tin-nhan", headers={"X-LiveChat-Token": token_sv}, json={"noi_dung": f"W1 msg {i}"})
            assert r_ok.status_code == 200, f"Kỳ vọng 200 tại W1 #{i}, thực tế {r_ok.status_code}"
        for i in range(4):
            r_ok = await client.post(f"{W2_HTTP}/api/v1/live-chat/phien/{ma_phien}/tin-nhan", headers={"X-LiveChat-Token": token_sv}, json={"noi_dung": f"W2 msg {i}"})
            assert r_ok.status_code == 200, f"Kỳ vọng 200 tại W2 #{i}, thực tế {r_ok.status_code}"
        r_429 = await client.post(f"{W2_HTTP}/api/v1/live-chat/phien/{ma_phien}/tin-nhan", headers={"X-LiveChat-Token": token_sv}, json={"noi_dung": "Tin thứ 11 vượt giới hạn"})
        assert r_429.status_code == 429, f"Kỳ vọng 429 phân tán xuyên worker, thực tế {r_429.status_code}"
        print("[PASS] Chống spam phân tán xuyên Worker 1 + Worker 2 (tin thứ 11 bị chặn 429)")


if __name__ == "__main__":
    asyncio.run(chay_kiem_thu_async())
