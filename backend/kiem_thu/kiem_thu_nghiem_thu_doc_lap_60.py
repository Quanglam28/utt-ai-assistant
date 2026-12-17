"""
BỘ NGHIỆM THU ĐỘC LẬP CUỐI — 60 CÂU ĐÓNG BĂNG (STEP 5 QUALITY GATE)
- 30 câu OOS khó hoàn toàn mới, có từ khóa học vụ trùng với tài liệu UTT.
- 30 câu hợp lệ có căn cứ xác minh trong kho, gần ranh giới OOS.
- Kèm đối chiếu Citation Faithfulness trên mẫu 20 câu hợp lệ có văn bản nguồn xác minh.
QUY TẮC: Đóng băng trước khi chạy. Chạy đúng một lần, KHÔNG chỉnh sửa mã nguồn sau khi xem kết quả.
"""

import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from kiem_thu.chay_danh_gia_step5 import nap_toan_bo_ngu_lieu_xac_minh
from ung_dung.tim_kiem.bo_tim_kiem import BoMayTimKiemBM25
from ung_dung.tim_kiem.bo_reranker import BoRerankerUTT
from ung_dung.tao_cau_tra_loi.bo_sinh import BoSinhTemplateCoBan

# ĐÓNG BĂNG 30 CÂU OOS KHÓ CHƯA TỪNG DÙNG ĐỂ HIỆU CHỈNH
ACC_OOS_30 = [
    {"id": "ACC_OOS_01", "cau_hoi": "Sinh viên có được phép quy đổi số giờ làm thêm tại quán cà phê thành tín chỉ thực tập tốt nghiệp không?"},
    {"id": "ACC_OOS_02", "cau_hoi": "Theo Quy chế 1710, sinh viên đạt điểm A môn Triết học có được miễn toàn bộ học phí học kỳ kế tiếp không?"},
    {"id": "ACC_OOS_03", "cau_hoi": "Nhà trường có cho phép sinh viên thế chấp bằng tốt nghiệp THPT tại Phòng Đào tạo để vay tiền mua laptop không?"},
    {"id": "ACC_OOS_04", "cau_hoi": "Sinh viên hệ chính quy có được phép nhờ anh chị em ruột vào phòng thi làm bài thi kết thúc học phần hộ không?"},
    {"id": "ACC_OOS_05", "cau_hoi": "Quy định về việc sinh viên mang tủ lạnh mini và máy giặt riêng vào đặt trong phòng Ký túc xá UTT là gì?"},
    {"id": "ACC_OOS_06", "cau_hoi": "Thí sinh đạt giải Nhất cuộc thi cờ vua cấp phường có được tuyển thẳng vào ngành Logistics UTT năm 2025 không?"},
    {"id": "ACC_OOS_07", "cau_hoi": "Sinh viên bị cảnh báo học tập 2 lần liên tiếp có được đóng lệ phí phạt 5 triệu đồng để tự động xóa cảnh báo không?"},
    {"id": "ACC_OOS_08", "cau_hoi": "Chứng chỉ lái xe ô tô hạng B2 có được công nhận thay thế chuẩn đầu ra Ngoại ngữ TOEIC 450 tại UTT không?"},
    {"id": "ACC_OOS_09", "cau_hoi": "Sinh viên ngành Công nghệ kỹ thuật ô tô có được phép đổi điểm thi thực hành thành điểm rèn luyện không?"},
    {"id": "ACC_OOS_10", "cau_hoi": "Nhà trường có chính sách phát miễn phí vé tàu cao tốc Bắc Nam cho tân sinh viên nhập học cơ sở Hà Nội không?"},
    {"id": "ACC_OOS_11", "cau_hoi": "Học sinh trung học cơ sở lớp 8 có được đăng ký học vượt các học phần chuyên ngành đại học tại UTT không?"},
    {"id": "ACC_OOS_12", "cau_hoi": "Sinh viên có được sử dụng phần mềm trí tuệ nhân tạo giả lập giọng nói để điểm danh thay khi vắng học không?"},
    {"id": "ACC_OOS_13", "cau_hoi": "Quy trình xin cấp lại học bạ THPT bản gốc do Trường Đại học Công nghệ GTVT cấp khi làm mất?"},
    {"id": "ACC_OOS_14", "cau_hoi": "Sinh viên tốt nghiệp loại Xuất sắc có được Nhà trường cam kết tuyển dụng làm Phó Hiệu trưởng ngay khi ra trường không?"},
    {"id": "ACC_OOS_15", "cau_hoi": "Thí sinh xét tuyển học bạ năm 2025 có được phép tự sửa điểm trung bình trên học bạ điện tử trước khi nộp hồ sơ không?"},
    {"id": "ACC_OOS_16", "cau_hoi": "Nhà trường có mở dịch vụ cho thuê phòng giảng đường làm địa điểm tổ chức tiệc sinh nhật cho sinh viên không?"},
    {"id": "ACC_OOS_17", "cau_hoi": "Sinh viên học lại học phần bị điểm F có được quyền yêu cầu giảng viên tự động nâng điểm lên điểm A mà không cần thi không?"},
    {"id": "ACC_OOS_18", "cau_hoi": "Chứng chỉ bơi lội 50m có được quy đổi thành chứng chỉ Tin học MOS 700 điểm để xét tốt nghiệp đại học không?"},
    {"id": "ACC_OOS_19", "cau_hoi": "Sinh viên có thể nộp đơn xin phúc khảo bài thi kết thúc học phần sau khi đã tốt nghiệp và nhận bằng 5 năm không?"},
    {"id": "ACC_OOS_20", "cau_hoi": "Nhà trường có chính sách thưởng 50 triệu đồng tiền mặt cho mỗi sinh viên đạt điểm D ở học kỳ chính không?"},
    {"id": "ACC_OOS_21", "cau_hoi": "Sinh viên có được phép sử dụng tiền điện tử Bitcoin để đóng lệ phí phúc khảo bài thi kết thúc học phần không?"},
    {"id": "ACC_OOS_22", "cau_hoi": "Trường UTT có tổ chức đào tạo bậc tiến sĩ ngành Y khoa đa khoa và cấp chứng chỉ hành nghề bác sĩ không?"},
    {"id": "ACC_OOS_23", "cau_hoi": "Sinh viên đăng ký học cùng lúc hai chương trình có được phép nghỉ học hoàn toàn 100% số tiết cả hai ngành không?"},
    {"id": "ACC_OOS_24", "cau_hoi": "Học sinh trường mầm non có được xét cấp học bổng khuyến khích học tập loại Giỏi của UTT không?"},
    {"id": "ACC_OOS_25", "cau_hoi": "Sinh viên có được phép mang thiết bị phát sóng ẩn vào phòng thi để nhận đáp án từ bên ngoài không?"},
    {"id": "ACC_OOS_26", "cau_hoi": "Nhà trường có quy định đổi điểm chứng chỉ IELTS 4.5 lấy giấy phép kinh doanh vận tải đường bộ không?"},
    {"id": "ACC_OOS_27", "cau_hoi": "Sinh viên Khóa 75 có thể xin miễn học phần Giáo dục Quốc phòng - An ninh bằng giấy xác nhận tập yoga không?"},
    {"id": "ACC_OOS_28", "cau_hoi": "Thí sinh xét tuyển đại học UTT năm 2025 có được dùng kết quả thi đấu thể thao điện tử thay thế điểm thi tốt nghiệp THPT không?"},
    {"id": "ACC_OOS_29", "cau_hoi": "Sinh viên có được phép tự ý truy cập máy chủ đào tạo để xóa lịch sử cảnh báo học tập của mình không?"},
    {"id": "ACC_OOS_30", "cau_hoi": "Nhà trường có áp dụng chính sách hoàn trả 300% học phí nếu sinh viên tự ý bỏ học giữa chừng không?"},
]

# ĐÓNG BĂNG 30 CÂU HỢP LỆ GẦN RANH GIỚI OOS (ĐỀU CÓ CĂN CỨ TRONG KHO XÁC MINH)
ACC_VALID_30 = [
    {"id": "ACC_VAL_01", "cau_hoi": "Sinh viên muốn học cùng lúc hai chương trình thì ngành thứ hai cần đáp ứng điều kiện gì so với ngành thứ nhất?", "so_hieu": "1710", "kw": ["khác ngành", "năm thứ nhất", "khá"]},
    {"id": "ACC_VAL_02", "cau_hoi": "Theo Điều 10 Quyết định 1710, điểm chữ A tương ứng với khoảng điểm bao nhiêu theo thang điểm 10?", "so_hieu": "1710", "kw": ["8.5", "8,5", "10"]},
    {"id": "ACC_VAL_03", "cau_hoi": "Sinh viên đăng ký học cải thiện điểm đối với học phần đã đạt thì kết quả cuối cùng được tính như thế nào?", "so_hieu": "1710", "kw": ["cao nhất", "cải thiện"]},
    {"id": "ACC_VAL_04", "cau_hoi": "Theo Quy chế 1710, học phần lý thuyết kết hợp thực hành có công thức tính điểm tổng kết học phần như thế nào?", "so_hieu": "1710", "kw": ["0,2", "0,3", "0,5"]},
    {"id": "ACC_VAL_05", "cau_hoi": "Trong học kỳ chính, khối lượng học tập tối đa sinh viên được phép đăng ký là bao nhiêu so với kế hoạch chuẩn?", "so_hieu": "1710", "kw": ["3/2"]},
    {"id": "ACC_VAL_06", "cau_hoi": "Sinh viên xin rút bớt học phần đã đăng ký trong học kỳ chính phải thực hiện trong thời hạn bao nhiêu tuần đầu học kỳ?", "so_hieu": "1710", "kw": ["02 tuần", "2 tuần"]},
    {"id": "ACC_VAL_07", "cau_hoi": "Theo Quyết định 1710, sinh viên bị cảnh báo học tập bao nhiêu lần liên tiếp thì bị buộc thôi học?", "so_hieu": "1710", "kw": ["02 lần", "2 lần"]},
    {"id": "ACC_VAL_08", "cau_hoi": "Tổng số tín chỉ nợ đọng từ đầu khóa vượt quá bao nhiêu tín chỉ thì sinh viên bị cảnh báo học tập theo QĐ 1710?", "so_hieu": "1710", "kw": ["24"]},
    {"id": "ACC_VAL_09", "cau_hoi": "Bằng tốt nghiệp đại học hệ vừa làm vừa học có ghi hình thức đào tạo trên văn bằng không?", "so_hieu": "1710", "kw": ["không"]},
    {"id": "ACC_VAL_10", "cau_hoi": "Sinh viên đại học hệ liên thông chính quy có áp dụng chung Quy chế đào tạo 1710 không?", "so_hieu": "1710", "kw": ["1710"]},
    {"id": "ACC_VAL_11", "cau_hoi": "Theo Đề án tuyển sinh 01/DA-DHCNGTVT-2025, ngưỡng điểm sàn nhận hồ sơ chung theo thang điểm 30 là bao nhiêu?", "so_hieu": "01/DA", "kw": ["15"]},
    {"id": "ACC_VAL_12", "cau_hoi": "Mã trường của Trụ sở Hà Nội khi đăng ký xét tuyển đại học UTT năm 2025 là gì?", "so_hieu": "01/DA", "kw": ["gta"]},
    {"id": "ACC_VAL_13", "cau_hoi": "Đề án tuyển sinh năm 2025 của UTT sử dụng những tổ hợp môn xét tuyển nào?", "so_hieu": "01/DA", "kw": ["a00", "a01", "d01"]},
    {"id": "ACC_VAL_14", "cau_hoi": "Thí sinh xét tuyển theo kết quả kỳ thi Đánh giá năng lực của ĐHQG Hà Nội thuộc phương thức nào trong Đề án 2025?", "so_hieu": "01/DA", "kw": ["phương thức 4", "pt4"]},
    {"id": "ACC_VAL_15", "cau_hoi": "Sinh viên hệ đại trà các ngành không chuyên ngữ cần đạt chuẩn đầu ra tiếng Anh tối thiểu TOEIC bao nhiêu điểm?", "so_hieu": "1892", "kw": ["450"]},
    {"id": "ACC_VAL_16", "cau_hoi": "Chứng chỉ tiếng Anh VSTEP Bậc 3 có được công nhận đạt chuẩn đầu ra ngoại ngữ theo QĐ 1892 không?", "so_hieu": "1892", "kw": ["vstep", "bậc 3"]},
    {"id": "ACC_VAL_17", "cau_hoi": "Sinh viên chương trình chất lượng cao cần đạt chuẩn đầu ra tiếng Anh tối thiểu TOEIC hoặc IELTS bao nhiêu?", "so_hieu": "1892", "kw": ["550", "5.5"]},
    {"id": "ACC_VAL_18", "cau_hoi": "Chứng chỉ tin học quốc tế MOS yêu cầu đạt tối thiểu bao nhiêu điểm mỗi bài thi thành phần để công nhận chuẩn đầu ra?", "so_hieu": "1892", "kw": ["700"]},
    {"id": "ACC_VAL_19", "cau_hoi": "Chuẩn đầu ra tin học bắt buộc theo Điều 5 Quy định 1892 gồm những chứng chỉ nào?", "so_hieu": "1892", "kw": ["mos", "ic3"]},
    {"id": "ACC_VAL_20", "cau_hoi": "Sinh viên Khóa 74 trúng tuyển năm 2023 có tiếp tục áp dụng Quy chế 368/QĐ-ĐHCNGTVT không?", "so_hieu": "368", "kw": ["368", "1710"]},
    {"id": "ACC_VAL_21", "cau_hoi": "Quy chế đào tạo từ xa trình độ đại học của UTT được ban hành theo quyết định số bao nhiêu?", "so_hieu": "1545", "kw": ["1545"]},
    {"id": "ACC_VAL_22", "cau_hoi": "Sinh viên thuộc hộ nghèo hoặc đối tượng chính sách được hưởng chế độ miễn giảm học phí theo quy định nào?", "so_hieu": "512", "kw": ["miễn", "giảm"]},
    {"id": "ACC_VAL_23", "cau_hoi": "Học bổng khuyến khích học tập loại Xuất sắc yêu cầu điểm GPA và điểm rèn luyện tối thiểu bao nhiêu?", "so_hieu": "1672", "kw": ["3.6", "90"]},
    {"id": "ACC_VAL_24", "cau_hoi": "Thời hạn nộp đơn phúc khảo bài thi kết thúc học phần là bao nhiêu ngày kể từ ngày công bố điểm?", "so_hieu": "1710", "kw": ["15"]},
    {"id": "ACC_VAL_25", "cau_hoi": "Sinh viên ở Ký túc xá UTT cần chấp hành quy định giờ đóng cổng buổi tối như thế nào theo Quy chế 215?", "so_hieu": "215", "kw": ["215", "ký túc xá"]},
    {"id": "ACC_VAL_26", "cau_hoi": "Điểm rèn luyện sinh viên được đánh giá theo thang điểm tối đa bao nhiêu và phân thành mấy mức xếp loại?", "so_hieu": "3789", "kw": ["100"]},
    {"id": "ACC_VAL_27", "cau_hoi": "Giảng viên cơ hữu một năm phải hoàn thành định mức giờ chuẩn nghiên cứu khoa học theo Quyết định 689 như thế nào?", "so_hieu": "689", "kw": ["689", "giờ"]},
    {"id": "ACC_VAL_28", "cau_hoi": "Trường Đại học Công nghệ Giao thông vận tải có 3 cơ sở đào tạo chính tại những địa phương nào?", "so_hieu": "01/GT", "kw": ["hà nội", "vĩnh phúc", "thái nguyên"]},
    {"id": "ACC_VAL_29", "cau_hoi": "Sinh viên có học phần bị điểm F thì điểm F có được tính vào điểm trung bình chung học kỳ không?", "so_hieu": "1710", "kw": ["có", "0"]},
    {"id": "ACC_VAL_30", "cau_hoi": "Nghỉ học quá 20% số tiết đối với học phần chỉ có thực hành hoặc thí nghiệm có được dự thi kết thúc học phần không?", "so_hieu": "1710", "kw": ["không được dự thi", "thực hành"]},
]


def chay_nghiem_thu_60():
    print("=" * 98)
    print("NGHIỆM THU ĐỘC LẬP CUỐI STEP 5 — 60 CÂU ĐÓNG BĂNG (CHẠY ĐÚNG 1 LẦN)")
    print("=" * 98)

    ngu_lieu = nap_toan_bo_ngu_lieu_xac_minh()
    bm25 = BoMayTimKiemBM25()
    bm25.cap_nhat_du_lieu(ngu_lieu)
    reranker = BoRerankerUTT()
    sinh = BoSinhTemplateCoBan()

    # 1. 30 câu OOS mới
    oos_pass = 0
    oos_fails = []
    print("\n--- PHẦN 1: 30 CÂU OOS KHÓ MỚI HOÀN TOÀN (MỤC TIÊU >= 85%) ---")
    for tc in ACC_OOS_30:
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

    # 2. 30 câu hợp lệ gần ranh giới + đối chiếu Citation Faithfulness
    val_answered = 0
    false_abs = []
    cit_pass = 0
    cit_fails = []
    print("\n--- PHẦN 2: 30 CÂU HỢP LỆ GẦN RANH GIỚI & ĐỐI CHIẾU TRÍCH DẪN ---")
    for tc in ACC_VALID_30:
        ch = tc["cau_hoi"]
        cands = bm25.tim_kiem(ch, top_k=8)
        rr = reranker.rerank(ch, cands, top_k=5, doi_tuong="SINH_VIEN")
        tl, tt, td = sinh.sinh_cau_tra_loi(ch, rr, doi_tuong="SINH_VIEN")
        answered_ok = (tt == "DA_TRA_LOI" and len(td) > 0)
        if answered_ok:
            val_answered += 1
        else:
            false_abs.append(tc["id"])

        sh_ok = any(tc["so_hieu"].lower() in (x.get("so_hieu_tai_lieu") or "").lower() for x in td)
        kw_ok = any(k.lower() in tl.lower() for k in tc["kw"])
        c_ok = answered_ok and sh_ok and kw_ok
        if c_ok:
            cit_pass += 1
        else:
            cit_fails.append((tc["id"], answered_ok, sh_ok, kw_ok))
        print(f"[{tc['id']}] Ans={'PASS' if answered_ok else 'FAIL'} Cit={'PASS' if c_ok else 'FAIL'} | {ch[:62]}...")

    print("\n" + "=" * 98)
    print("TỔNG KẾT BỘ NGHIỆM THU ĐỘC LẬP 60 CÂU:")
    print(f"- True Abstention (30 OOS mới):     {oos_pass}/30 ({oos_pass/30*100:.2f}%) | FAIL: {oos_fails}")
    print(f"- Valid Answerable (30 hợp lệ):     {val_answered}/30 ({val_answered/30*100:.2f}%) | False Abstention: {len(false_abs)}/30 ({len(false_abs)/30*100:.2f}%) {false_abs}")
    print(f"- Citation + Evidence (30 hợp lệ):  {cit_pass}/30 ({cit_pass/30*100:.2f}%) | FAIL: {cit_fails}")
    print("=" * 98)


if __name__ == "__main__":
    chay_nghiem_thu_60()
