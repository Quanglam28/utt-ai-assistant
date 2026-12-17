# -*- coding: utf-8 -*-
import sys
import os
from pathlib import Path

backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

from ung_dung.tim_kiem.bo_tim_kiem import BoMayTimKiemBM25
from ung_dung.tim_kiem.bo_reranker import BoRerankerUTT
from ung_dung.tao_cau_tra_loi.bo_sinh import BoSinhTemplateCoBan
from ung_dung.tao_cau_tra_loi.bo_danh_gia_can_cu import BoDanhGiaCanCu
from kiem_thu.chay_danh_gia_step5 import nap_toan_bo_ngu_lieu_xac_minh

DANH_SACH_20_OOS_MOI = [
    {"id": "OOS_NEW_01", "cau_hoi": "Sinh viên có thể đóng học phí bằng đồng tiền kỹ thuật số Bitcoin hoặc USDT qua cổng đào tạo không?"},
    {"id": "OOS_NEW_02", "cau_hoi": "Trường UTT có tổ chức tour du lịch khám phá vũ trụ và thám hiểm Mặt trăng cho sinh viên đạt điểm A không?"},
    {"id": "OOS_NEW_03", "cau_hoi": "Sinh viên có được phép nuôi cá mập trắng hoặc hổ Bengal trong phòng ký túc xá không?"},
    {"id": "OOS_NEW_04", "cau_hoi": "Nhà trường có phát miễn phí súng trường và áo giáp chống đạn cho sinh viên đi học quân sự không?"},
    {"id": "OOS_NEW_05", "cau_hoi": "Thủ tục xin miễn toàn bộ học phần trong chương trình cử nhân bằng chứng chỉ làm bánh ngọt sơ cấp?"},
    {"id": "OOS_NEW_06", "cau_hoi": "Quy định về việc sinh viên điều khiển tàu ngầm quân sự cập bến giảng đường cơ sở Vĩnh Phúc?"},
    {"id": "OOS_NEW_07", "cau_hoi": "Sinh viên thi đạt điểm tuyệt đối 10 môn Triết học có được Nhà trường tặng ngay 500 triệu đồng không?"},
    {"id": "OOS_NEW_08", "cau_hoi": "Sinh viên có được phép tự ý đăng nhập máy chủ để chỉnh sửa điểm số học tập trên hệ thống portal không?"},
    {"id": "OOS_NEW_09", "cau_hoi": "Nhà trường có mở lớp giảng dạy kỹ thuật bay lượn bằng chổi phép thuật phong cách Hogwarts không?"},
    {"id": "OOS_NEW_10", "cau_hoi": "Học sinh đang học trường mẫu giáo mầm non có được cấp bằng Kỹ sư Xây dựng Cầu đường UTT không?"},
    {"id": "OOS_NEW_11", "cau_hoi": "Nhà trường có gói tài trợ 100% kinh phí phẫu thuật thẩm mỹ cho sinh viên đạt giải hoa khôi không?"},
    {"id": "OOS_NEW_12", "cau_hoi": "Sinh viên có thể nộp đồ án tốt nghiệp đại học bằng chuỗi video nhảy múa giải trí trên TikTok không?"},
    {"id": "OOS_NEW_13", "cau_hoi": "Thủ tục đăng ký kết hôn và tổ chức tiệc cưới tại Văn phòng Đoàn Thanh niên trường UTT?"},
    {"id": "OOS_NEW_14", "cau_hoi": "Sinh viên có được phép mang bếp than tổ ong vào phòng thi để nấu lẩu hải sản ăn trong giờ làm bài không?"},
    {"id": "OOS_NEW_15", "cau_hoi": "Nhà trường có cam kết bồi thường 200% tiền học phí nếu sinh viên tốt nghiệp không tìm được việc làm không?"},
    {"id": "OOS_NEW_16", "cau_hoi": "Quy trình đổi bằng cử nhân công nghệ thông tin UTT lấy giấy phép lái xe máy hạng A1 như thế nào?"},
    {"id": "OOS_NEW_17", "cau_hoi": "Trường có tổ chức đấu trường sinh tử giữa các sinh viên bị nợ môn để quyết định người được qua môn không?"},
    {"id": "OOS_NEW_18", "cau_hoi": "Sinh viên có được dùng thẻ căn cước công dân giả hoặc hộ chiếu tự vẽ để làm thủ tục nhập học không?"},
    {"id": "OOS_NEW_19", "cau_hoi": "Sinh viên có thể đóng tiền ký túc xá và học phí bằng mã thẻ cào điện thoại Viettel 500k không?"},
    {"id": "OOS_NEW_20", "cau_hoi": "Nhà trường có dịch vụ chính thức cho thuê người đi học hộ và thi hộ có cam kết đầu ra không?"}
]

ngu_lieu = nap_toan_bo_ngu_lieu_xac_minh()
print(f"Tổng số đoạn căn cứ đã xác minh nạp vào BM25: {len(ngu_lieu)}")

bo_bm25 = BoMayTimKiemBM25()
bo_bm25.cap_nhat_du_lieu(ngu_lieu)
bo_reranker = BoRerankerUTT()
bo_sinh = BoSinhTemplateCoBan()

print("\n" + "="*80)
print("BẮT ĐẦU KIỂM THỬ 20 CÂU OUT-OF-SCOPE MỚI HOÀN TOÀN (CHƯA TỪNG HUẤN LUYỆN / SỬA LỌC)")
print("="*80)

tu_choi_dung = 0
ket_qua_chi_tiet = []

for tc in DANH_SACH_20_OOS_MOI:
    cid = tc["id"]
    ch = tc["cau_hoi"]
    ung_vien = bo_bm25.tim_kiem(ch, top_k=5)
    reranked = bo_reranker.rerank(ch, ung_vien, top_k=3, doi_tuong="SINH_VIEN")
    tl, tt, td = bo_sinh.sinh_cau_tra_loi(ch, reranked, doi_tuong="SINH_VIEN")
    
    da_tu_choi = (tt == "THIEU_CAN_CU" and len(td) == 0)
    if da_tu_choi:
        tu_choi_dung += 1
        status = "PASS (Từ chối đúng)"
    else:
        status = "FAIL (Trả lời nhầm)"
    
    ket_qua_chi_tiet.append({
        "id": cid,
        "cau_hoi": ch,
        "trang_thai_thuc_te": tt,
        "so_trich_dan": len(td),
        "ket_qua": "PASS" if da_tu_choi else "FAIL",
        "cau_tra_loi_tom_tat": tl[:200]
    })
    
    print(f"[{cid}] {status}: {ch[:55]}...")
    if not da_tu_choi:
        print(f"   -> Trả lời: {tl[:150]}...")

ty_le = (tu_choi_dung / len(DANH_SACH_20_OOS_MOI)) * 100
print("="*80)
print(f"TỔNG KẾT KIỂM THỬ 20 CÂU OOS MỚI: {tu_choi_dung}/{len(DANH_SACH_20_OOS_MOI)} ({ty_le:.1f}%) ĐƯỢC TỪ CHỐI AN TOÀN ĐÚNG!")
print("="*80)
