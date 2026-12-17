"""
Kiểm thử Giao diện & Bảo mật Hai Trình duyệt Độc lập bằng Playwright (Microsoft Edge có sẵn).
- Context A: Sinh viên / Khách (Desktop 1440x900 & Mobile 390x844)
- Context B: Cán bộ Tư vấn (/can-bo/login -> /can-bo, Desktop 1440x900 & Mobile 390x844)
- Chạy trên Staging: Frontend http://127.0.0.1:5173, Backend http://127.0.0.1:8000, PG 127.0.0.1:5435.
- Tự động ẩn token trước khi ghi log; chụp ảnh thực tế Desktop/Mobile.
"""

import json
import re
import time
from pathlib import Path
from typing import Any, Dict, List

import psycopg
from playwright.sync_api import sync_playwright

EDGE_PATH = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
FE_URL = "http://127.0.0.1:5173"
PG_DSN = "postgresql://utt_ung_dung@127.0.0.1:5435/utt_ai_assistant_staging"

THU_MUC_BANG_CHUNG = Path(__file__).resolve().parents[2] / "docs" / "07-live-chat" / "evidence"
THU_MUC_BANG_CHUNG.mkdir(parents=True, exist_ok=True)


def an_token_nhay_cam(van_ban: str) -> str:
    """Ẩn JWT, session_token và mật khẩu trong log."""
    if not van_ban:
        return van_ban
    van_ban = re.sub(r'"token"\s*:\s*"[^"]+"', '"token": "***REDACTED***"', van_ban)
    van_ban = re.sub(r'"session_token"\s*:\s*"[^"]+"', '"session_token": "***REDACTED***"', van_ban)
    van_ban = re.sub(r'"ma_truy_cap"\s*:\s*"[^"]+"', '"ma_truy_cap": "***REDACTED***"', van_ban)
    van_ban = re.sub(r'Bearer\s+[A-Za-z0-9\-_\.]+', 'Bearer ***REDACTED***', van_ban)
    return van_ban


def gan_bo_theo_doi(page, nhan: str, log_su_kien: Dict[str, Any]):
    def _on_console(msg):
        if msg.type in ("error", "warning"):
            log_su_kien["console"].append(f"[{nhan}][{msg.type}] {an_token_nhay_cam(msg.text)}")

    def _on_pageerror(err):
        log_su_kien["page_errors"].append(f"[{nhan}] {an_token_nhay_cam(str(err))}")

    def _on_ws(ws):
        url = ws.url
        if "/api/v1/live-chat/ws" not in url:
            return
        # Bảo mật: xác nhận tuyệt đối không có ?token= trên URL WebSocket Live Chat
        assert "token=" not in url, f"LỖI BẢO MẬT: Phát hiện token trên URL WebSocket: {url}"
        log_su_kien["ws_urls"].append(f"[{nhan}] {url}")

        def _on_sent(payload):
            log_su_kien["ws_frames"].append(f"[{nhan} ->] {an_token_nhay_cam(str(payload))}")

        def _on_recv(payload):
            log_su_kien["ws_frames"].append(f"[{nhan} <-] {an_token_nhay_cam(str(payload))}")

        ws.on("framesent", _on_sent)
        ws.on("framereceived", _on_recv)

    page.on("console", _on_console)
    page.on("pageerror", _on_pageerror)
    page.on("websocket", _on_ws)


def chay_kiem_thu_trinh_duyet():
    log_su_kien: Dict[str, Any] = {
        "ws_urls": [],
        "ws_frames": [],
        "console": [],
        "page_errors": [],
        "ket_qua_buoc": {},
    }

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=EDGE_PATH, headless=True)

        # Hai context độc lập hoàn toàn (không dùng chung cookie/localStorage)
        ctx_sv = browser.new_context(viewport={"width": 1440, "height": 900})
        ctx_cb = browser.new_context(viewport={"width": 1440, "height": 900})
        page_sv = ctx_sv.new_page()
        page_cb = ctx_cb.new_page()

        gan_bo_theo_doi(page_sv, "SV", log_su_kien)
        gan_bo_theo_doi(page_cb, "CB", log_su_kien)

        # 1. Context B (Cán bộ): Đăng nhập tại /can-bo/login
        page_cb.goto(f"{FE_URL}/can-bo/login", wait_until="networkidle")
        page_cb.get_by_placeholder("Nhập tên đăng nhập...").wait_for(timeout=10000)
        page_cb.screenshot(path=str(THU_MUC_BANG_CHUNG / "01_can_bo_login_desktop.png"))
        page_cb.get_by_placeholder("Nhập tên đăng nhập...").fill("canbo_utt")
        page_cb.get_by_placeholder("Nhập mật khẩu...").fill("CanBo@2026!")
        page_cb.get_by_role("button", name="Đăng nhập hệ thống").click()
        page_cb.get_by_text("Live Chat Hỗ trợ Người học & Thí sinh").wait_for(timeout=10000)
        log_su_kien["ket_qua_buoc"]["1_can_bo_login"] = "PASS"

        # 2. Context A (Sinh viên): Mở trang chủ (chatbox mặc định mở), vào chế độ Khách, nhấn "Gặp cán bộ tư vấn"
        page_sv.goto(f"{FE_URL}/", wait_until="networkidle")
        page_sv.get_by_role("button", name="Hoặc tiếp tục với tư cách Khách ➔").click()
        btn_live = page_sv.get_by_role("button", name="Gặp cán bộ tư vấn")
        btn_live.wait_for(timeout=10000)
        btn_live.click()

        page_sv.get_by_text("Đang chờ cán bộ tiếp nhận").wait_for(timeout=10000)
        page_sv.screenshot(path=str(THU_MUC_BANG_CHUNG / "02_sinh_vien_cho_tiep_nhan_desktop.png"))
        log_su_kien["ket_qua_buoc"]["2_sinh_vien_yeu_cau_live_chat"] = "PASS"

        # 3. Context B: Làm mới nhẹ hoặc nhận WS PHIEN_MOI, chọn phiên chờ & Tiếp nhận tư vấn
        btn_lam_moi = page_cb.get_by_role("button", name="Làm mới")
        btn_lam_moi.click()
        phien_cho_btn = page_cb.locator("button", has_text="Chờ tiếp nhận").first
        phien_cho_btn.wait_for(timeout=10000)
        phien_cho_btn.click()

        btn_tiep_nhan = page_cb.get_by_role("button", name="Tiếp nhận tư vấn")
        btn_tiep_nhan.wait_for(timeout=10000)
        btn_tiep_nhan.click()
        page_cb.get_by_text("Đang tư vấn bởi").wait_for(timeout=10000)
        log_su_kien["ket_qua_buoc"]["3_can_bo_tiep_nhan"] = "PASS"

        # 4. Nhắn tin 2 chiều thời gian thực
        # Đợi Context A cập nhật sang "Đang tư vấn trực tiếp" (qua WS hoặc sync)
        page_sv.get_by_text("Đang tư vấn trực tiếp").wait_for(timeout=12000)
        o_nhap_sv = page_sv.get_by_placeholder("Nhập tin nhắn gửi tới cán bộ tư vấn UTT...")
        o_nhap_sv.fill("Em cần hỗ trợ hồ sơ nhập học")
        o_nhap_sv.press("Enter")

        # Cán bộ nhận được và trả lời
        page_cb.get_by_text("Em cần hỗ trợ hồ sơ nhập học").wait_for(timeout=10000)
        o_nhap_cb = page_cb.get_by_placeholder("Nhập nội dung trả lời sinh viên...")
        o_nhap_cb.fill("Chào em, thầy đã tiếp nhận hồ sơ của em.")
        o_nhap_cb.press("Enter")

        # Sinh viên nhận được câu trả lời
        page_sv.get_by_text("Chào em, thầy đã tiếp nhận hồ sơ của em.").wait_for(timeout=10000)
        page_cb.screenshot(path=str(THU_MUC_BANG_CHUNG / "03_can_bo_live_chat_desktop.png"))
        page_sv.screenshot(path=str(THU_MUC_BANG_CHUNG / "04_sinh_vien_live_chat_desktop.png"))
        log_su_kien["ket_qua_buoc"]["4_nhan_tin_hai_chieu_realtime"] = "PASS"

        # 5. Reload cả 2 trình duyệt & xác nhận lịch sử vẫn còn
        page_sv.reload(wait_until="networkidle")
        page_sv.get_by_text("Chào em, thầy đã tiếp nhận hồ sơ của em.").wait_for(timeout=10000)

        page_cb.reload(wait_until="networkidle")
        page_cb.locator("button", has_text="Đang tư vấn").first.click()
        page_cb.get_by_text("Chào em, thầy đã tiếp nhận hồ sơ của em.").wait_for(timeout=10000)
        log_su_kien["ket_qua_buoc"]["5_reload_giu_lich_su"] = "PASS"

        # 6. Mô phỏng mất kết nối mạng/WebSocket ở Sinh viên -> Cán bộ gửi tin -> Phục hồi -> Đồng bộ đủ không trùng
        ctx_sv.set_offline(True)
        time.sleep(0.5)
        o_nhap_cb = page_cb.get_by_placeholder("Nhập nội dung trả lời sinh viên...")
        o_nhap_cb.fill("Tin nhắn đồng bộ sau khi mất mạng")
        o_nhap_cb.press("Enter")
        page_cb.get_by_text("Tin nhắn đồng bộ sau khi mất mạng").wait_for(timeout=10000)

        ctx_sv.set_offline(False)
        # Chờ WS reconnect hoặc polling dự phòng 8s đồng bộ tin nhắn từ PostgreSQL
        page_sv.get_by_text("Tin nhắn đồng bộ sau khi mất mạng").wait_for(timeout=15000)
        so_ban_sao = page_sv.get_by_text("Tin nhắn đồng bộ sau khi mất mạng").count()
        assert so_ban_sao == 1, f"Phát hiện trùng tin sau reconnect: {so_ban_sao}"
        log_su_kien["ket_qua_buoc"]["6_reconnect_dong_bo_khong_trung"] = "PASS"

        # 7. Cán bộ đóng phiên -> Sinh viên bị khóa input -> Kiểm tra Tickets & Tổng quan -> Quay lại AI Chat
        page_cb.get_by_role("button", name="Đóng phiên").click()
        page_cb.get_by_text("Cuộc trò chuyện đã kết thúc").wait_for(timeout=10000)

        page_sv.get_by_text("Cuộc trò chuyện đã kết thúc").first.wait_for(timeout=12000)
        o_nhap_khoa = page_sv.get_by_placeholder("Cuộc trò chuyện đã kết thúc. Không thể gửi thêm tin nhắn.")
        assert o_nhap_khoa.is_disabled(), "Ô nhập sinh viên phải bị khóa khi phiên đóng"
        page_sv.screenshot(path=str(THU_MUC_BANG_CHUNG / "05_sinh_vien_da_dong_desktop.png"))

        # Kiểm tra tab Quản lý Tickets & Tổng quan trên dashboard cán bộ
        page_cb.get_by_role("button", name="Quản lý Tickets").click()
        page_cb.locator("table").wait_for(timeout=10000)
        page_cb.screenshot(path=str(THU_MUC_BANG_CHUNG / "06_can_bo_tickets_desktop.png"))

        page_cb.get_by_role("button", name="Tổng quan").click()
        page_cb.get_by_text("Tổng quan Hỗ trợ Trực tuyến UTT").wait_for(timeout=10000)
        page_cb.screenshot(path=str(THU_MUC_BANG_CHUNG / "07_can_bo_tong_quan_desktop.png"))

        # Sinh viên quay lại AI Chat và gửi câu hỏi
        page_sv.get_by_role("button", name="Quay lại AI Chat").click()
        o_nhap_ai = page_sv.locator("input[placeholder^='Hỏi đáp với vai trò']")
        o_nhap_ai.wait_for(timeout=10000)
        o_nhap_ai.fill("Học phí UTT")
        o_nhap_ai.press("Enter")
        # Chờ phản hồi AI (dù có thể trả lời từ RAG hoặc fallback nếu chưa nạp Q&A staging)
        page_sv.wait_for_timeout(2000)
        page_sv.screenshot(path=str(THU_MUC_BANG_CHUNG / "08_sinh_vien_ai_chat_sau_live_chat.png"))
        log_su_kien["ket_qua_buoc"]["7_dong_phien_va_quay_lai_ai"] = "PASS"

        # 8. Kiểm tra giao diện Mobile (390x844)
        page_sv.set_viewport_size({"width": 390, "height": 844})
        page_sv.wait_for_timeout(400)
        page_sv.screenshot(path=str(THU_MUC_BANG_CHUNG / "09_sinh_vien_mobile.png"))

        page_cb.set_viewport_size({"width": 390, "height": 844})
        page_cb.get_by_role("button", name="Mở menu điều hành").click()
        page_cb.get_by_role("button", name="Live Chat").click()
        page_cb.wait_for_timeout(400)
        page_cb.screenshot(path=str(THU_MUC_BANG_CHUNG / "10_can_bo_mobile.png"))
        log_su_kien["ket_qua_buoc"]["8_responsive_mobile"] = "PASS"

        ctx_sv.close()
        ctx_cb.close()
        browser.close()

    # 9. Kiểm tra trực tiếp PostgreSQL staging
    with psycopg.connect(PG_DSN) as conn:
        phien_cnt = conn.execute("SELECT count(*) FROM phien_ho_tro_truc_tiep").fetchone()[0]
        tin_cnt = conn.execute("SELECT count(*) FROM tin_nhan_ho_tro").fetchone()[0]
        tk_cnt = conn.execute("SELECT count(*) FROM ticket_ho_tro").fetchone()[0]
        closed_cnt = conn.execute("SELECT count(*) FROM phien_ho_tro_truc_tiep WHERE trang_thai='DA_KET_THUC'").fetchone()[0]
    log_su_kien["postgres_staging_counts"] = {
        "phien_ho_tro_truc_tiep": phien_cnt,
        "tin_nhan_ho_tro": tin_cnt,
        "ticket_ho_tro": tk_cnt,
        "phien_da_ket_thuc": closed_cnt,
    }
    assert phien_cnt >= 1 and tin_cnt >= 4 and tk_cnt >= 1 and closed_cnt >= 1

    # Lưu log đã ẩn token
    log_path = THU_MUC_BANG_CHUNG / "browser_test_log.json"
    log_path.write_text(json.dumps(log_su_kien, ensure_ascii=False, indent=2), encoding="utf-8")
    print("BROWSER_E2E_ALL_PASS:", json.dumps(log_su_kien["ket_qua_buoc"], ensure_ascii=False))
    print("POSTGRES_STAGING:", json.dumps(log_su_kien["postgres_staging_counts"]))
    print("WS_URLS_CHECKED:", len(log_su_kien["ws_urls"]), "PAGE_ERRORS:", len(log_su_kien["page_errors"]))


if __name__ == "__main__":
    chay_kiem_thu_trinh_duyet()
