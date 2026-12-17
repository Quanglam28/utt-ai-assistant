"""
Kịch bản kiểm thử độc lập Rate Limiter đa tiến trình OS thực thụ (ProcessPoolExecutor).
Yêu cầu kiểm định:
1. Chạy đa tiến trình độc lập (OS Processes với PID khác nhau, không chia sẻ bộ nhớ Python).
2. Kiểm tra tính toàn vẹn của Khóa liên tiến trình (KhoaLienTienTrinh) khi nhiều tiến trình cạnh tranh ghi.
3. Kiểm tra độ chính xác của hạn mức 15 RPM: 25 tiến trình đồng thời chỉ được cấp đúng 15 slot.
4. Kiểm tra khả năng tự phục hồi và fallback khi tệp trạng thái JSON bị hỏng (corrupted JSON).
"""

import os
import sys
import time
import json
from concurrent.futures import ProcessPoolExecutor, as_completed

# Thêm thư mục backend vào sys.path
duong_dan_backend = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if duong_dan_backend not in sys.path:
    sys.path.insert(0, duong_dan_backend)

from ung_dung.tao_cau_tra_loi.bo_kiem_soat_han_muc import BoKiemSoatHanMuc, KhoaLienTienTrinh


def worker_yeu_cau_slot(worker_id: int):
    """Hàm chạy trong từng tiến trình OS riêng biệt."""
    pid = os.getpid()
    bo_dem = BoKiemSoatHanMuc()
    hop_le, ly_do = bo_dem.kiem_tra_han_muc(ten_mo_hinh="gemini-3.8-flash", so_token_uoc_tinh=200)
    return {
        "worker_id": worker_id,
        "pid": pid,
        "hop_le": hop_le,
        "ly_do": ly_do
    }


def chay_kiem_thu_rate_limiter_process_pool():
    print("=" * 85)
    print("BẮT ĐẦU KIỂM THỬ RATE LIMITER ĐA TIẾN TRÌNH OS (ProcessPoolExecutor)")
    print(f"Tiến trình cha PID: {os.getpid()}")
    print("=" * 85)

    bo_dem = BoKiemSoatHanMuc()
    duong_dan_shared = bo_dem.duong_dan_tep_shared
    duong_dan_lock = bo_dem.duong_dan_khoa

    # Dọn dẹp tệp trạng thái trước khi test
    for f in [duong_dan_shared, duong_dan_lock]:
        if os.path.exists(f):
            try:
                os.remove(f)
            except Exception:
                pass

    # TEST CASE 1: 25 Tiến trình OS đồng thời cạnh tranh 15 RPM slot
    print("\n--- TEST CASE 1: 25 TIẾN TRÌNH ĐỒNG THỜI CẠNH TRANH 15 RPM SLOT ---")
    so_worker = 25
    ket_qua = []
    
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=8) as executor:
        futures = [executor.submit(worker_yeu_cau_slot, i) for i in range(so_worker)]
        for fut in as_completed(futures):
            ket_qua.append(fut.result())
    t1 = time.time()

    pids = set(r["pid"] for r in ket_qua)
    so_hop_le = sum(1 for r in ket_qua if r["hop_le"])
    so_tu_choi = sum(1 for r in ket_qua if not r["hop_le"])

    print(f">> Tổng số worker hoàn thành: {len(ket_qua)}")
    print(f">> Số PID OS thực tế được huy động: {len(pids)} (Danh sách PID: {sorted(list(pids))})")
    print(f">> Số request được cấp slot (HỢP_LỆ): {so_hop_le} / {so_worker}")
    print(f">> Số request bị chặn do vượt 15 RPM: {so_tu_choi} / {so_worker}")
    print(f">> Thời gian hoàn tất cạnh tranh: {round((t1 - t0) * 1000, 2)} ms")

    # Kiểm tra tính toàn vẹn của tệp JSON sau 25 tiến trình cạnh tranh
    with open(duong_dan_shared, "r", encoding="utf-8") as f:
        du_lieu_shared = json.load(f)
    so_record_1m = len(du_lieu_shared.get("requests_1m", []))
    print(f">> Số bản ghi trong tệp shared JSON: {so_record_1m}")

    tc1_pass = (so_hop_le == 15 and so_tu_choi == 10 and so_record_1m == 15 and len(pids) > 1)
    print(f">> KẾT QUẢ TEST CASE 1: {'PASS' if tc1_pass else 'FAIL'}")

    # TEST CASE 2: Xử lý tệp JSON bị hỏng (Corrupted JSON) -> Phải tự động fallback an toàn
    print("\n--- TEST CASE 2: XỬ LÝ TỆP DỮ LIỆU BỊ HỎNG (FALLBACK AN TOÀN) ---")
    with open(duong_dan_shared, "w", encoding="utf-8") as f:
        f.write("{CORRUPTED_JSON_DATA:::!!! NOT VALID JSON")

    hop_le_fail, ly_do_fail = bo_dem.kiem_tra_han_muc(ten_mo_hinh="gemini-3.8-flash")
    print(f">> Khi tệp hỏng: hop_le = {hop_le_fail}, ly_do = '{ly_do_fail}'")
    tc2_pass = (hop_le_fail is False and "fallback Template" in ly_do_fail)
    print(f">> KẾT QUẢ TEST CASE 2: {'PASS' if tc2_pass else 'FAIL'}")

    # TEST CASE 3: Khóa liên tiến trình timeout fallback an toàn
    print("\n--- TEST CASE 3: GIỮ KHÓA LIÊN TIẾN TRÌNH & XÁC NHẬN TIMEOUT FALLBACK ---")
    # Xóa tệp hỏng và tạo tệp hợp lệ
    with open(duong_dan_shared, "w", encoding="utf-8") as f:
        json.dump({"requests_1m": [], "tokens_1m": [], "requests_1d": []}, f)

    # Chiếm khóa trước bằng tiến trình cha
    with KhoaLienTienTrinh(duong_dan_lock, timeout_giay=0.5):
        # Lúc này khóa đang bị chiếm, gọi từ ngoài hoặc worker con với timeout ngắn
        try:
            with KhoaLienTienTrinh(duong_dan_lock, timeout_giay=0.2):
                khoa_bi_chiem_sai = True
        except TimeoutError:
            khoa_bi_chiem_sai = False

    tc3_pass = (khoa_bi_chiem_sai is False)
    print(f">> Khóa ngăn chặn xung đột thành công (TimeoutError nảy sinh đúng): {not khoa_bi_chiem_sai}")
    print(f">> KẾT QUẢ TEST CASE 3: {'PASS' if tc3_pass else 'FAIL'}")

    print("\n" + "=" * 85)
    tong_pass = sum([tc1_pass, tc2_pass, tc3_pass])
    print(f"TỔNG KẾT KIỂM THỬ RATE LIMITER ĐA TIẾN TRÌNH: {tong_pass}/3 PASS")
    print("=" * 85)

    # Dọn dẹp
    for f in [duong_dan_shared, duong_dan_lock]:
        if os.path.exists(f):
            try:
                os.remove(f)
            except Exception:
                pass

    return tc1_pass and tc2_pass and tc3_pass


if __name__ == "__main__":
    thanh_cong = chay_kiem_thu_rate_limiter_process_pool()
    sys.exit(0 if thanh_cong else 1)
