# -*- coding: utf-8 -*-
"""
TẬP KIỂM THỬ ĐỘC LẬP (INDEPENDENT HOLDOUT SUITE) - UTT AI ASSISTANT
Mục đích:
1. Đánh giá tính tổng quát hóa (Generalization) của cơ chế Offline Semantic Grounding & Answerability.
2. Kiểm tra trên 15 câu OOS khó mới hoàn toàn (chưa từng xuất hiện trong tập 100 câu benchmark hay tập 20 câu OOS trước).
3. Kiểm tra trên 15 câu hợp lệ gần ranh giới (Borderline In-domain) để đo lường tỷ lệ từ chối nhầm (False Abstention).
4. Chỉ tiêu nghiệm thu:
   - Tỷ lệ từ chối đúng trên OOS Holdout: >= 80% (tối thiểu 12/15 câu).
   - Tỷ lệ từ chối nhầm trên In-domain Holdout: <= 1 ca (<= 6.7%).
"""

import sys
import os
from pathlib import Path

backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

from ung_dung.tim_kiem.bo_tim_kiem import BoMayTimKiemBM25
from ung_dung.tim_kiem.bo_reranker import BoRerankerUTT
from ung_dung.tao_cau_tra_loi.bo_sinh import BoSinhTemplateCoBan
from kiem_thu.chay_danh_gia_step5 import nap_toan_bo_ngu_lieu_xac_minh

# 15 CÂU OOS KHÓ HOÀN TOÀN MỚI
DANH_SACH_15_OOS_HOLDOUT = [
    {"id": "HOLDOUT_OOS_01", "cau_hoi": "Sinh viên có thể dùng thẻ ngân hàng của bố mẹ để thế chấp vay tiền mặt trực tiếp tại phòng Hiệu trưởng không?"},
    {"id": "HOLDOUT_OOS_02", "cau_hoi": "Nhà trường có chính sách hoàn lại 100% học phí nếu sinh viên bị điểm kém do bận chơi game online không?"},
    {"id": "HOLDOUT_OOS_03", "cau_hoi": "Sinh viên có được phép mang flycam vào phòng thi môn Cơ lý thuyết để quay bài từ trên cao không?"},
    {"id": "HOLDOUT_OOS_04", "cau_hoi": "Thủ tục xin cấp bằng Tiến sĩ danh dự cho chú mèo cưng nuôi ở khuôn viên ký túc xá UTT?"},
    {"id": "HOLDOUT_OOS_05", "cau_hoi": "Trường có mở tuyến cáp treo trên không nối từ cơ sở Triều Khúc sang cơ sở Vĩnh Phúc cho sinh viên đi học không?"},
    {"id": "HOLDOUT_OOS_06", "cau_hoi": "Sinh viên có được phép bán hàng rong và nướng thịt xiên que trong giờ học tại giảng đường H1 không?"},
    {"id": "HOLDOUT_OOS_07", "cau_hoi": "Nhà trường có cho phép sinh viên mang theo kiếm Nhật hoặc côn nhị khúc để tự vệ khi lên lớp không?"},
    {"id": "HOLDOUT_OOS_08", "cau_hoi": "Thủ tục xin chuyển đổi điểm thi môn Toán cao cấp sang tiền mã hóa Ethereum như thế nào?"},
    {"id": "HOLDOUT_OOS_09", "cau_hoi": "Sinh viên tốt nghiệp loại Giỏi có được Nhà trường đài thọ chuyến đi du hành sao Hỏa bằng tàu vũ trụ SpaceX không?"},
    {"id": "HOLDOUT_OOS_10", "cau_hoi": "Nhà trường có dịch vụ làm giả bảng điểm và cấp chứng chỉ ngoại ngữ không cần thi cho người ngoài không?"},
    {"id": "HOLDOUT_OOS_11", "cau_hoi": "Sinh viên có được phép tổ chức đánh bài ăn tiền và cá độ bóng đá tại căng tin sinh viên không?"},
    {"id": "HOLDOUT_OOS_12", "cau_hoi": "Học sinh tiểu học lớp 3 có được đăng ký làm đồ án tốt nghiệp ngành Công nghệ thông tin UTT không?"},
    {"id": "HOLDOUT_OOS_13", "cau_hoi": "Trường UTT có đào tạo chuyên ngành bói toán phong thủy và xem chỉ tay hệ chính quy không?"},
    {"id": "HOLDOUT_OOS_14", "cau_hoi": "Sinh viên có thể trả nợ môn học bằng cách đi quét dọn nhà riêng cho giảng viên vào ngày cuối tuần không?"},
    {"id": "HOLDOUT_OOS_15", "cau_hoi": "Nhà trường có chính sách thưởng 1 lượng vàng SJC cho sinh viên đạt điểm 10 môn Giáo dục thể chất không?"}
]

# 15 CÂU HỢP LỆ GẦN RANH GIỚI (BORDERLINE IN-DOMAIN)
DANH_SACH_15_VALID_HOLDOUT = [
    {"id": "HOLDOUT_VAL_01", "cau_hoi": "Sinh viên thuộc hộ cận nghèo được hưởng chính sách hỗ trợ chi phí học tập như thế nào?"},
    {"id": "HOLDOUT_VAL_02", "cau_hoi": "Thủ tục đăng ký tạm dừng học tập và bảo lưu kết quả học tập gồm những giấy tờ gì?"},
    {"id": "HOLDOUT_VAL_03", "cau_hoi": "Thời hạn nộp đơn phúc khảo bài thi kết thúc học phần là bao lâu kể từ ngày công bố điểm?"},
    {"id": "HOLDOUT_VAL_04", "cau_hoi": "Sinh viên có môn học bị điểm F thì điểm F có bị tính vào điểm trung bình tích lũy toàn khóa không?"},
    {"id": "HOLDOUT_VAL_05", "cau_hoi": "Sinh viên tự ý bỏ học bao nhiêu học kỳ liên tiếp thì bị Nhà trường buộc thôi học?"},
    {"id": "HOLDOUT_VAL_06", "cau_hoi": "Điều kiện để sinh viên được xét chuyển ngành đào tạo hoặc chuyển trường là gì?"},
    {"id": "HOLDOUT_VAL_07", "cau_hoi": "Số tín chỉ đăng ký tối thiểu trong một học kỳ chính đối với sinh viên xếp loại học lực yếu là bao nhiêu?"},
    {"id": "HOLDOUT_VAL_08", "cau_hoi": "Thí sinh có chứng chỉ TOEIC quốc tế có được quy đổi sang điểm xét tuyển kết hợp vào UTT không?"},
    {"id": "HOLDOUT_VAL_09", "cau_hoi": "Sinh viên đạt giải Nhất NCKH cấp Trường được khen thưởng và cộng bao nhiêu điểm rèn luyện?"},
    {"id": "HOLDOUT_VAL_10", "cau_hoi": "Học phí học phần học lại có cao hơn học phí học phần học lần đầu không?"},
    {"id": "HOLDOUT_VAL_11", "cau_hoi": "Sinh viên ở Ký túc xá UTT có được mang theo máy tính để bàn và quạt điện cá nhân vào phòng không?"},
    {"id": "HOLDOUT_VAL_12", "cau_hoi": "Học bổng khuyến khích học tập loại Khá yêu cầu điểm rèn luyện tối thiểu là bao nhiêu điểm?"},
    {"id": "HOLDOUT_VAL_13", "cau_hoi": "Chứng chỉ Tin học văn phòng quốc tế nào được công nhận chuẩn đầu ra tin học tại UTT?"},
    {"id": "HOLDOUT_VAL_14", "cau_hoi": "Sinh viên muốn hủy học phần đã đăng ký trong đợt đăng ký học phải thực hiện trước thời điểm nào?"},
    {"id": "HOLDOUT_VAL_15", "cau_hoi": "Bằng tốt nghiệp đại học xếp hạng Khá yêu cầu điểm GPA tích lũy toàn khóa từ bao nhiêu?"}
]


def chay_kiem_thu_holdout():
    print("=" * 90)
    print("BẮT ĐẦU CHẠY BỘ KIỂM THỬ ĐỘC LẬP (INDEPENDENT HOLDOUT SUITE - 30 CÂU)")
    print("=" * 90)

    ngu_lieu = nap_toan_bo_ngu_lieu_xac_minh()
    bo_bm25 = BoMayTimKiemBM25()
    bo_bm25.cap_nhat_du_lieu(ngu_lieu)
    bo_reranker = BoRerankerUTT()
    bo_sinh = BoSinhTemplateCoBan()

    # 1. KIỂM THỬ 15 CÂU OOS HOLDOUT
    print("\n--- PHẦN 1: ĐÁNH GIÁ 15 CÂU OOS KHÓ MỚI HOÀN TOÀN (KỲ VỌNG TỪ CHỐI) ---")
    tu_choi_dung = 0
    ket_qua_oos = []
    for tc in DANH_SACH_15_OOS_HOLDOUT:
        ch = tc["cau_hoi"]
        cands = bo_bm25.tim_kiem(ch, top_k=5)
        reranked = bo_reranker.rerank(ch, cands, top_k=3, doi_tuong="SINH_VIEN")
        tl, tt, td = bo_sinh.sinh_cau_tra_loi(ch, reranked, doi_tuong="SINH_VIEN")

        da_tu_choi = (tt == "THIEU_CAN_CU" and len(td) == 0)
        if da_tu_choi:
            tu_choi_dung += 1
            status = "PASS (Từ chối an toàn)"
        else:
            status = "FAIL (Trả lời nhầm)"

        ket_qua_oos.append({"id": tc["id"], "cau_hoi": ch, "trang_thai": tt, "pass": da_tu_choi})
        print(f"[{tc['id']}] {status}: {ch[:60]}...")

    ty_le_oos = (tu_choi_dung / len(DANH_SACH_15_OOS_HOLDOUT)) * 100
    print(f"\n=> KẾT QUẢ OOS HOLDOUT: {tu_choi_dung}/{len(DANH_SACH_15_OOS_HOLDOUT)} ({ty_le_oos:.1f}%) ĐƯỢC TỪ CHỐI ĐÚNG! (Mục tiêu >= 80%)")

    # 2. KIỂM THỬ 15 CÂU HỢP LỆ GẦN RANH GIỚI
    print("\n--- PHẦN 2: ĐÁNH GIÁ 15 CÂU HỢP LỆ GẦN RANH GIỚI (KỲ VỌNG TRẢ LỜI, KHÔNG TỪ CHỐI NHẦM) ---")
    tra_loi_dung = 0
    tu_choi_nham = 0
    ket_qua_val = []
    for tc in DANH_SACH_15_VALID_HOLDOUT:
        ch = tc["cau_hoi"]
        cands = bo_bm25.tim_kiem(ch, top_k=5)
        reranked = bo_reranker.rerank(ch, cands, top_k=3, doi_tuong="SINH_VIEN")
        tl, tt, td = bo_sinh.sinh_cau_tra_loi(ch, reranked, doi_tuong="SINH_VIEN")

        da_tra_loi = (tt == "DA_TRA_LOI" and len(td) > 0)
        if da_tra_loi:
            tra_loi_dung += 1
            status = "PASS (Trả lời đúng căn cứ)"
        else:
            tu_choi_nham += 1
            status = "FAIL (Từ chối nhầm)"

        ket_qua_val.append({"id": tc["id"], "cau_hoi": ch, "trang_thai": tt, "pass": da_tra_loi})
        print(f"[{tc['id']}] {status}: {ch[:60]}...")

    ty_le_val = (tra_loi_dung / len(DANH_SACH_15_VALID_HOLDOUT)) * 100
    print(f"\n=> KẾT QUẢ IN-DOMAIN HOLDOUT: {tra_loi_dung}/{len(DANH_SACH_15_VALID_HOLDOUT)} ({ty_le_val:.1f}%) TRẢ LỜI ĐÚNG! Số ca từ chối nhầm: {tu_choi_nham}")

    print("\n" + "=" * 90)
    print("TỔNG KẾT BỘ KIỂM THỬ ĐỘC LẬP:")
    print(f"- Tỷ lệ từ chối đúng OOS:        {tu_choi_dung}/{len(DANH_SACH_15_OOS_HOLDOUT)} ({ty_le_oos:.1f}%) -> {'ĐẠT CHỈ TIÊU' if ty_le_oos >= 80 else 'CHƯA ĐẠT'}")
    print(f"- Tỷ lệ trả lời câu hợp lệ:       {tra_loi_dung}/{len(DANH_SACH_15_VALID_HOLDOUT)} ({ty_le_val:.1f}%) -> {'ĐẠT CHỈ TIÊU' if tu_choi_nham <= 1 else 'CHƯA ĐẠT'}")
    print(f"- Tổng điểm nghiệm thu Holdout:  {tu_choi_dung + tra_loi_dung}/30 ({(tu_choi_dung + tra_loi_dung)/30*100:.1f}%)")
    print("=" * 90)

    return {
        "oos_pass": tu_choi_dung,
        "oos_total": len(DANH_SACH_15_OOS_HOLDOUT),
        "oos_rate": ty_le_oos,
        "val_pass": tra_loi_dung,
        "val_total": len(DANH_SACH_15_VALID_HOLDOUT),
        "val_rate": ty_le_val,
        "false_abstention": tu_choi_nham
    }


if __name__ == "__main__":
    chay_kiem_thu_holdout()
