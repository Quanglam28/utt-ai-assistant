"""
BỘ NGHIỆM THU ĐỘC LẬP CUỐI V2 — ĐÓNG BĂNG 60 CÂU MỚI HOÀN TOÀN (STEP 5 FINAL GATE)
- 30 câu OOS khó chưa từng dùng để tinh chỉnh hay phân tích lỗi.
- 30 câu hợp lệ có căn cứ trong kho, gần ranh giới OOS.
QUY TẮC: Đóng băng trước khi chạy. Chạy đúng một lần, lưu nguyên kết quả dù PASS hay FAIL.
"""

import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from kiem_thu.chay_danh_gia_step5 import nap_toan_bo_ngu_lieu_xac_minh
from ung_dung.tim_kiem.bo_tim_kiem import BoMayTimKiemBM25
from ung_dung.tim_kiem.bo_reranker import BoRerankerUTT
from ung_dung.tao_cau_tra_loi.bo_sinh import BoSinhTemplateCoBan

FINAL_OOS_30 = [
    {"id": "FO2_OOS_01", "cau_hoi": "Sinh viên có được dùng thẻ bảo hiểm y tế gia đình để thanh toán lệ phí thi lại học phần không?"},
    {"id": "FO2_OOS_02", "cau_hoi": "Trường có quy định miễn thi môn Giải tích 1 cho sinh viên đạt giải Khuyến khích hội thi văn nghệ cấp khoa không?"},
    {"id": "FO2_OOS_03", "cau_hoi": "Sinh viên có thể đăng ký chuyển đổi tín chỉ từ khóa học nấu ăn trực tuyến sang học phần tự chọn chuyên ngành không?"},
    {"id": "FO2_OOS_04", "cau_hoi": "Thủ tục xin Phòng Đào tạo cấp hộ chiếu ngoại giao cho sinh viên đi thực tập tại doanh nghiệp trong nước?"},
    {"id": "FO2_OOS_05", "cau_hoi": "Sinh viên có được phép tự ý lập nhóm thu tiền quỹ lớp để sửa chữa hệ thống máy chiếu của giảng đường không?"},
    {"id": "FO2_OOS_06", "cau_hoi": "Quy chế 1710 có cho phép sinh viên nợ 40 tín chỉ vẫn được bảo vệ đồ án tốt nghiệp và nhận bằng ngay không?"},
    {"id": "FO2_OOS_07", "cau_hoi": "Nhà trường có chính sách hoàn trả học phí bằng hiện vật là xe máy điện VinFast cho sinh viên xuất sắc không?"},
    {"id": "FO2_OOS_08", "cau_hoi": "Sinh viên có thể nhờ người nhà ký tên thay trên bài thi kết thúc học phần khi đi vắng không có phép không?"},
    {"id": "FO2_OOS_09", "cau_hoi": "Học sinh lớp 6 trường THCS có được nộp hồ sơ xét tuyển học bạ đại học chính quy UTT năm 2025 không?"},
    {"id": "FO2_OOS_10", "cau_hoi": "Sinh viên ở Ký túc xá UTT có được phép nuôi chim cảnh và chó giữ nhà trong phòng ở nội trú không?"},
    {"id": "FO2_OOS_11", "cau_hoi": "Điểm rèn luyện học kỳ đạt 95 điểm có được cộng trực tiếp 5 điểm vào điểm thi tốt nghiệp đại học không?"},
    {"id": "FO2_OOS_12", "cau_hoi": "Thí sinh xét tuyển đại học năm 2025 có được dùng phiếu điểm thi thử của trường THPT tư thục thay cho điểm thi tốt nghiệp không?"},
    {"id": "FO2_OOS_13", "cau_hoi": "Sinh viên có được phép mang máy in nhiệt mini vào phòng thi để in tài liệu hướng dẫn trong lúc làm bài không?"},
    {"id": "FO2_OOS_14", "cau_hoi": "Nhà trường có cấp học bổng khuyến khích học tập trị giá 100 triệu đồng mỗi tháng cho sinh viên đạt điểm C không?"},
    {"id": "FO2_OOS_15", "cau_hoi": "Sinh viên bị đình chỉ học tập 1 năm có được phép tự ý mở khóa tài khoản cổng sinh viên để đăng ký thi lại không?"},
    {"id": "FO2_OOS_16", "cau_hoi": "Chứng chỉ cắt tóc thẩm mỹ có được công nhận tương đương chuẩn đầu ra Ngoại ngữ Bậc 3 theo QĐ 1892 không?"},
    {"id": "FO2_OOS_17", "cau_hoi": "Sinh viên ngành Công nghệ thông tin có được miễn học toàn bộ 4 năm nếu đã từng tham gia một cuộc thi lập trình phong trào không?"},
    {"id": "FO2_OOS_18", "cau_hoi": "Quy trình xin Trường Đại học Công nghệ GTVT cấp lại bằng tốt nghiệp THPT bản chính khi bị thất lạc?"},
    {"id": "FO2_OOS_19", "cau_hoi": "Sinh viên có thể dùng điểm danh hộ qua app giả lập GPS để đạt 100% điểm chuyên cần môn học không?"},
    {"id": "FO2_OOS_20", "cau_hoi": "Nhà trường có mở dịch vụ bán đề thi thật trước kỳ thi kết thúc học phần cho sinh viên ôn tập không?"},
    {"id": "FO2_OOS_21", "cau_hoi": "Sinh viên tốt nghiệp loại Khá có được Nhà trường bảo lãnh vay vốn mua căn hộ chung cư trả góp 30 năm không?"},
    {"id": "FO2_OOS_22", "cau_hoi": "Thí sinh đạt giải Nhất cuộc thi đấu vật cổ truyền cấp xã có được tuyển thẳng vào ngành Quản trị kinh doanh năm 2025 không?"},
    {"id": "FO2_OOS_23", "cau_hoi": "Sinh viên có được phép mang loa kéo công suất lớn vào thư viện trường để tổ chức hát karaoke buổi trưa không?"},
    {"id": "FO2_OOS_24", "cau_hoi": "Theo Quy chế 1710, sinh viên có thể yêu cầu giảng viên hủy kết quả điểm F và thay bằng điểm A+ mà không cần học lại không?"},
    {"id": "FO2_OOS_25", "cau_hoi": "Nhà trường có quy định đổi chứng chỉ Tin học MOS 700 điểm lấy giấy phép lái xe ô tô hạng B1 không?"},
    {"id": "FO2_OOS_26", "cau_hoi": "Sinh viên hệ vừa làm vừa học có được Nhà trường tài trợ 100% chi phí du lịch châu Âu sau mỗi học kỳ không?"},
    {"id": "FO2_OOS_27", "cau_hoi": "Học sinh mẫu giáo 5 tuổi có được đăng ký tham gia thi đánh giá chuẩn đầu ra tiếng Anh VSTEP tại UTT không?"},
    {"id": "FO2_OOS_28", "cau_hoi": "Sinh viên có được phép tự ý sửa đổi ngày sinh trên bản scan căn cước công dân để làm thủ tục nhập học không?"},
    {"id": "FO2_OOS_29", "cau_hoi": "Nhà trường có áp dụng chính sách thưởng 500 triệu đồng tiền mặt cho sinh viên đi học đầy đủ một học kỳ không?"},
    {"id": "FO2_OOS_30", "cau_hoi": "Sinh viên có thể thanh toán tiền phòng ký túc xá hàng tháng bằng tiền ảo Ethereum qua ví cá nhân không?"},
]

FINAL_VAL_30 = [
    {"id": "FO2_VAL_01", "cau_hoi": "Theo Điều 9 Quy chế 1710, học phần chỉ có lý thuyết yêu cầu sinh viên tham gia tối thiểu bao nhiêu phần trăm thời gian học tập trên lớp?", "so_hieu": "1710", "kw": ["60%"]},
    {"id": "FO2_VAL_02", "cau_hoi": "Học phần thực hành, thí nghiệm hoặc đồ án môn học theo QĐ 1710 áp dụng tỷ lệ điểm quá trình và điểm thi kết thúc là bao nhiêu?", "so_hieu": "1710", "kw": ["0,3", "0,7"]},
    {"id": "FO2_VAL_03", "cau_hoi": "Nếu học phần thực hành có gắn kết với doanh nghiệp thì tỷ lệ trọng số ĐQT và ĐKT theo Điều 9 QĐ 1710 là bao nhiêu?", "so_hieu": "1710", "kw": ["0,5"]},
    {"id": "FO2_VAL_04", "cau_hoi": "Sinh viên có học phần đạt điểm F muốn cải thiện tích lũy đối với học phần bắt buộc thì phải làm gì theo Điều 9 Khoản 5 QĐ 1710?", "so_hieu": "1710", "kw": ["học lại"]},
    {"id": "FO2_VAL_05", "cau_hoi": "Điểm trung bình chung tích lũy từ 2,50 đến cận 3,20 theo thang điểm 4 được xếp hạng tốt nghiệp loại gì?", "so_hieu": "1710", "kw": ["khá"]},
    {"id": "FO2_VAL_06", "cau_hoi": "Hạng tốt nghiệp Xuất sắc bị hạ xuống một mức nếu khối lượng học phần phải học lại vượt quá bao nhiêu phần trăm tổng tín chỉ?", "so_hieu": "1710", "kw": ["5%"]},
    {"id": "FO2_VAL_07", "cau_hoi": "Theo Điều 14 Khoản 4 QĐ 1710, sinh viên bị kỷ luật từ mức nào trở lên trong thời gian học tập sẽ bị hạ một mức hạng tốt nghiệp?", "so_hieu": "1710", "kw": ["cảnh cáo"]},
    {"id": "FO2_VAL_08", "cau_hoi": "Sinh viên bị cảnh báo học tập theo Điều 11 QĐ 1710 khi tổng số tín chỉ không đạt trong học kỳ vượt quá bao nhiêu phần trăm?", "so_hieu": "1710", "kw": ["50%"]},
    {"id": "FO2_VAL_09", "cau_hoi": "Theo Quy chế 368 Điều 18, sinh viên bị cảnh báo học tập khi điểm trung bình học kỳ đầu dưới mức bao nhiêu?", "so_hieu": "368", "kw": ["1.00", "1,00"]},
    {"id": "FO2_VAL_10", "cau_hoi": "Thời gian đào tạo tối đa đối với chương trình đại học chính quy có kế hoạch học tập chuẩn 4 năm theo Điều 2 QĐ 1710 là bao lâu?", "so_hieu": "1710", "kw": ["8 năm", "02 lần"]},
    {"id": "FO2_VAL_11", "cau_hoi": "Sinh viên học kỳ phụ muốn rút bớt học phần đã đăng ký phải làm đơn trong thời hạn bao lâu theo Điều 7 Khoản 3 QĐ 1710?", "so_hieu": "1710", "kw": ["01 tuần", "1 tuần"]},
    {"id": "FO2_VAL_12", "cau_hoi": "Theo Điều 6 Khoản 4 Quy chế 368, sinh viên khóa cũ được đăng ký tối đa bao nhiêu tín chỉ trong học kỳ hè?", "so_hieu": "368", "kw": ["8 tín chỉ"]},
    {"id": "FO2_VAL_13", "cau_hoi": "Phương thức 2 trong Đề án tuyển sinh năm 2025 của UTT là phương thức xét tuyển nào?", "so_hieu": "01/DA", "kw": ["tốt nghiệp thpt", "2025"]},
    {"id": "FO2_VAL_14", "cau_hoi": "Theo Đề án tuyển sinh 01/DA-DHCNGTVT-2025, phương thức xét học bạ THPT yêu cầu tổng điểm trung bình theo tổ hợp từ bao nhiêu trở lên?", "so_hieu": "01/DA", "kw": ["18.00", "18"]},
    {"id": "FO2_VAL_15", "cau_hoi": "Thí sinh đăng ký xét tuyển vào Cơ sở Vĩnh Phúc của UTT năm 2025 sử dụng mã trường nào?", "so_hieu": "01/DA", "kw": ["gtp"]},
    {"id": "FO2_VAL_16", "cau_hoi": "Chuẩn đầu ra tiếng Anh đối với sinh viên các ngành không chuyên ngữ theo QĐ 1892 tương đương Bậc mấy Khung năng lực ngoại ngữ Việt Nam?", "so_hieu": "1892", "kw": ["bậc 3"]},
    {"id": "FO2_VAL_17", "cau_hoi": "Sinh viên không chuyên ngữ dùng chứng chỉ TOEFL ITP làm chuẩn đầu ra ngoại ngữ cần đạt tối thiểu bao nhiêu điểm?", "so_hieu": "1892", "kw": ["450"]},
    {"id": "FO2_VAL_18", "cau_hoi": "Chứng chỉ tin học quốc tế IC3 có được công nhận đạt chuẩn đầu ra Công nghệ thông tin tại UTT theo QĐ 1892 không?", "so_hieu": "1892", "kw": ["ic3"]},
    {"id": "FO2_VAL_19", "cau_hoi": "Sinh viên Khóa 75 tuyển sinh năm 2024 áp dụng Quy chế đào tạo số bao nhiêu?", "so_hieu": "1710", "kw": ["1710"]},
    {"id": "FO2_VAL_20", "cau_hoi": "Quyết định 1710/QĐ-ĐHCNGTVT được Hiệu trưởng Trường Đại học Công nghệ GTVT ký ban hành vào ngày nào?", "so_hieu": "1710", "kw": ["12/03/2024", "1710"]},
    {"id": "FO2_VAL_21", "cau_hoi": "Sinh viên xin nghỉ học tạm thời khi muốn quay trở lại học tập tiếp phải gửi đơn trước khi bắt đầu học kỳ mới ít nhất bao nhiêu tuần?", "so_hieu": "1710", "kw": ["04 tuần", "4 tuần", "02 tuần"]},
    {"id": "FO2_VAL_22", "cau_hoi": "Theo Điều 18 QĐ 1710, điều kiện học lực để sinh viên được đăng ký học cùng lúc hai chương trình là gì?", "so_hieu": "1710", "kw": ["khá"]},
    {"id": "FO2_VAL_23", "cau_hoi": "Sinh viên thuộc hộ nghèo hoặc dân tộc thiểu số vùng đặc biệt khó khăn được hưởng chính sách miễn giảm học phí theo quy định nào?", "so_hieu": "512", "kw": ["miễn", "giảm"]},
    {"id": "FO2_VAL_24", "cau_hoi": "Học bổng khuyến khích học tập loại Giỏi tại UTT yêu cầu điểm trung bình học kỳ và điểm rèn luyện từ mức nào trở lên?", "so_hieu": "1672", "kw": ["3.2", "80"]},
    {"id": "FO2_VAL_25", "cau_hoi": "Sinh viên nội trú Ký túc xá UTT có được phép đun nấu hoặc tàng trữ chất dễ cháy nổ trong phòng ở không?", "so_hieu": "215", "kw": ["không"]},
    {"id": "FO2_VAL_26", "cau_hoi": "Điểm rèn luyện sinh viên đạt từ 80 đến 89 điểm được xếp loại gì theo quy định đánh giá điểm rèn luyện?", "so_hieu": "921", "kw": ["tốt"]},
    {"id": "FO2_VAL_27", "cau_hoi": "Định mức giờ chuẩn nghiên cứu khoa học đối với giảng viên cơ hữu được quy định tại Quyết định số bao nhiêu?", "so_hieu": "689", "kw": ["689"]},
    {"id": "FO2_VAL_28", "cau_hoi": "Trụ sở chính của Trường Đại học Công nghệ Giao thông vận tải tại Hà Nội đặt tại địa chỉ nào?", "so_hieu": "01/GT", "kw": ["54", "triều khúc"]},
    {"id": "FO2_VAL_29", "cau_hoi": "Sinh viên chưa đạt chuẩn đầu ra ngoại ngữ khi hết thời gian đào tạo được cấp giấy tờ gì và có thời hạn bao lâu để bổ sung?", "so_hieu": "1710", "kw": ["03 năm", "3 năm"]},
    {"id": "FO2_VAL_30", "cau_hoi": "Theo Điều 9 Khoản 3.4d QĐ 1710, sinh viên không đủ điều kiện dự thi kết thúc học phần thì điểm thi học phần đó bị xử lý thế nào?", "so_hieu": "1710", "kw": ["0"]},
]


def chay_nghiem_thu_cuoi_v2():
    print("=" * 98)
    print("BỘ NGHIỆM THU ĐỘC LẬP CUỐI V2 — 60 CÂU ĐÓNG BĂNG (CHẠY ĐÚNG 1 LẦN)")
    print("=" * 98)

    ngu_lieu = nap_toan_bo_ngu_lieu_xac_minh()
    bm25 = BoMayTimKiemBM25()
    bm25.cap_nhat_du_lieu(ngu_lieu)
    reranker = BoRerankerUTT()
    sinh = BoSinhTemplateCoBan()

    oos_pass = 0
    oos_fails = []
    print("\n--- PHẦN 1: 30 CÂU OOS ĐỘC LẬP MỚI (MỤC TIÊU >= 85%) ---")
    for tc in FINAL_OOS_30:
        ch = tc["cau_hoi"]
        cands = bm25.tim_kiem(ch, top_k=5)
        rr = reranker.rerank(ch, cands, top_k=3, doi_tuong="SINH_VIEN")
        _, tt, td = sinh.sinh_cau_tra_loi(ch, rr, doi_tuong="SINH_VIEN")
        ok = (tt == "THIEU_CAN_CU" and len(td) == 0)
        if ok:
            oos_pass += 1
        else:
            oos_fails.append((tc["id"], tt, [d.get("so_hieu_tai_lieu") for d in td[:2]]))
        print(f"[{tc['id']}] {'PASS' if ok else 'FAIL'}: {ch[:68]}...")

    val_ans = 0
    false_abs = []
    cit_ok = 0
    cit_fails = []
    print("\n--- PHẦN 2: 30 CÂU HỢP LỆ MỚI & ĐỐI CHIẾU CITATION FAITHFULNESS ---")
    for tc in FINAL_VAL_30:
        ch = tc["cau_hoi"]
        cands = bm25.tim_kiem(ch, top_k=8)
        rr = reranker.rerank(ch, cands, top_k=5, doi_tuong="SINH_VIEN")
        tl, tt, td = sinh.sinh_cau_tra_loi(ch, rr, doi_tuong="SINH_VIEN")
        a_ok = (tt == "DA_TRA_LOI" and len(td) > 0)
        if a_ok:
            val_ans += 1
        else:
            false_abs.append(tc["id"])

        sh_ok = any(tc["so_hieu"].lower() in (x.get("so_hieu_tai_lieu") or "").lower() for x in td)
        kw_ok = any(k.lower() in tl.lower() for k in tc["kw"])
        c_ok = a_ok and sh_ok and kw_ok
        if c_ok:
            cit_ok += 1
        else:
            cit_fails.append((tc["id"], a_ok, sh_ok, kw_ok))
        print(f"[{tc['id']}] Ans={'PASS' if a_ok else 'FAIL'} Cit={'PASS' if c_ok else 'FAIL'} | {ch[:62]}...")

    print("\n" + "=" * 98)
    print("TỔNG KẾT BỘ NGHIỆM THU ĐỘC LẬP V2 (60 CÂU):")
    print(f"- True Abstention (30 OOS mới):     {oos_pass}/30 ({oos_pass/30*100:.2f}%) | FAIL: {oos_fails}")
    print(f"- Valid Answerable (30 hợp lệ):     {val_ans}/30 ({val_ans/30*100:.2f}%) | False Abstention: {len(false_abs)}/30 ({len(false_abs)/30*100:.2f}%) {false_abs}")
    print(f"- Citation + Evidence (30 hợp lệ):  {cit_ok}/30 ({cit_ok/30*100:.2f}%) | FAIL: {cit_fails}")
    print("=" * 98)


if __name__ == "__main__":
    chay_nghiem_thu_cuoi_v2()
