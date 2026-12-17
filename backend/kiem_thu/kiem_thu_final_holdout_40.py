"""
BỘ KIỂM THỬ HOLDOUT CUỐI CÙNG ĐỘC LẬP — ĐÓNG BĂNG 40 CÂU (STEP 5 FINAL ACCEPTANCE)
- 20 câu OOS khó hoàn toàn mới, có chứa nhiều từ khóa học vụ trùng với tài liệu thật của UTT.
- 20 câu hợp lệ gần ranh giới OOS, có căn cứ xác minh rõ ràng trong kho quy chế/tuyển sinh.
QUY TẮC: Đóng băng danh sách câu hỏi, nhãn và tiêu chí trước khi chạy. Không sửa code sau khi xem kết quả.
"""

import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from kiem_thu.chay_danh_gia_step5 import nap_toan_bo_ngu_lieu_xac_minh
from ung_dung.tim_kiem.bo_tim_kiem import BoMayTimKiemBM25
from ung_dung.tim_kiem.bo_reranker import BoRerankerUTT
from ung_dung.tao_cau_tra_loi.bo_sinh import BoSinhTemplateCoBan

# ĐÓNG BĂNG 20 CÂU OOS KHÓ CÓ TỪ KHÓA HỌC VỤ
FINAL_HOLDOUT_OOS_20 = [
    {"id": "FH_OOS_01", "cau_hoi": "Sinh viên có được quy đổi thẻ hội viên phòng gym thương mại thành tín chỉ học phần Giáo dục thể chất không?"},
    {"id": "FH_OOS_02", "cau_hoi": "Quy chế 1710 có cho phép sinh viên trả góp học phí theo lãi suất 0% trong 36 tháng qua thẻ tín dụng quốc tế không?"},
    {"id": "FH_OOS_03", "cau_hoi": "Sinh viên đạt GPA tích lũy 3.90 có được Nhà trường tặng kèm một chiếc MacBook Pro khi nhận bằng tốt nghiệp không?"},
    {"id": "FH_OOS_04", "cau_hoi": "Thủ tục xin chuyển đổi 10 tín chỉ từ khóa học lập trình 3 ngày trên YouTube vào chương trình đào tạo chính quy UTT?"},
    {"id": "FH_OOS_05", "cau_hoi": "Sinh viên có được phép ngủ qua đêm tại giảng đường sau 23 giờ thay vì đăng ký nội trú tại Ký túc xá không?"},
    {"id": "FH_OOS_06", "cau_hoi": "Nếu sinh viên thi trượt học phần Triết học 3 lần liên tiếp thì có được đóng tiền để mua điểm qua môn không?"},
    {"id": "FH_OOS_07", "cau_hoi": "Nhà trường có áp dụng chính sách cấp bằng Thạc sĩ tự động cho sinh viên tốt nghiệp loại Xuất sắc bậc đại học không?"},
    {"id": "FH_OOS_08", "cau_hoi": "Sinh viên có thể ủy quyền cho bạn thân đi thi kết thúc học phần thay mình nếu có giấy viết tay công chứng không?"},
    {"id": "FH_OOS_09", "cau_hoi": "Điểm rèn luyện 100/100 có được quy đổi trực tiếp thành 10 điểm thi kết thúc học phần môn Tiếng Anh chuyên ngành không?"},
    {"id": "FH_OOS_10", "cau_hoi": "Thí sinh đạt giải Nhất cuộc thi game Liên Minh Huyền Thoại cấp quận có được tuyển thẳng vào ngành Công nghệ thông tin UTT không?"},
    {"id": "FH_OOS_11", "cau_hoi": "Sinh viên ngành Logistics có được miễn học toàn bộ khối kiến thức đại cương nếu đã có bằng lái xe tải hạng C không?"},
    {"id": "FH_OOS_12", "cau_hoi": "Quy định về việc sinh viên mang bếp từ công suất lớn vào phòng thi kết thúc học phần để pha cà phê?"},
    {"id": "FH_OOS_13", "cau_hoi": "Nhà trường có tổ chức xét học bổng khuyến khích học tập bằng cổ phiếu doanh nghiệp niêm yết trên sàn chứng khoán không?"},
    {"id": "FH_OOS_14", "cau_hoi": "Sinh viên bị buộc thôi học có được quyền yêu cầu Phòng Đào tạo xóa toàn bộ điểm F khỏi bảng điểm chính thức để thi lại từ đầu không?"},
    {"id": "FH_OOS_15", "cau_hoi": "Thí sinh xét tuyển học bạ năm 2025 có được dùng điểm thi thử của trung tâm gia sư tư nhân thay cho học bạ THPT không?"},
    {"id": "FH_OOS_16", "cau_hoi": "Sinh viên hệ vừa làm vừa học có được Nhà trường cấp miễn phí vé máy bay khứ hồi về quê dịp Tết Nguyên đán không?"},
    {"id": "FH_OOS_17", "cau_hoi": "Chứng chỉ nấu ăn gia đình cấp phường có được công nhận thay thế chuẩn đầu ra Tin học MOS hoặc IC3 tại UTT không?"},
    {"id": "FH_OOS_18", "cau_hoi": "Sinh viên có được phép tự ý chỉnh sửa thời khóa biểu và danh sách lớp học phần trên máy chủ đào tạo không?"},
    {"id": "FH_OOS_19", "cau_hoi": "Học sinh lớp 5 tiểu học có được đăng ký tham gia bảo vệ khóa luận tốt nghiệp đại học tại cơ sở Hà Nội không?"},
    {"id": "FH_OOS_20", "cau_hoi": "Nhà trường có chính sách bảo hiểm thất nghiệp bồi hoàn 150% học phí nếu sinh viên chưa có việc làm sau 6 tháng ra trường không?"},
]

# ĐÓNG BĂNG 20 CÂU HỢP LỆ GẦN RANH GIỚI OOS (ĐỀU CÓ CĂN CỨ XÁC MINH TRONG KHO)
FINAL_HOLDOUT_VALID_20 = [
    {"id": "FH_VAL_01", "cau_hoi": "Thời gian đào tạo chuẩn của hình thức vừa làm vừa học dài hơn bao nhiêu phần trăm so với hình thức chính quy?"},
    {"id": "FH_VAL_02", "cau_hoi": "Một tín chỉ theo Quy chế 1710 được tính tương đương bao nhiêu giờ học tập định mức của sinh viên?"},
    {"id": "FH_VAL_03", "cau_hoi": "Điểm thi kết thúc học phần ĐKT tối thiểu phải đạt bao nhiêu điểm theo thang 10 để học phần được đánh giá đạt?"},
    {"id": "FH_VAL_04", "cau_hoi": "Các học phần Giáo dục thể chất và Giáo dục Quốc phòng - An ninh có tính vào điểm trung bình chung tích lũy không?"},
    {"id": "FH_VAL_05", "cau_hoi": "Sinh viên không đủ điều kiện dự thi kết thúc học phần thì nhận mức điểm nào cho điểm thi học phần đó?"},
    {"id": "FH_VAL_06", "cau_hoi": "Khối lượng kiến thức được xem xét công nhận và chuyển đổi tín chỉ tối đa không vượt quá bao nhiêu phần trăm chương trình đào tạo?"},
    {"id": "FH_VAL_07", "cau_hoi": "Sinh viên đã hết thời gian học tập tối đa nhưng còn nợ chuẩn đầu ra ngoại ngữ được gia hạn tối đa bao nhiêu năm để hoàn thiện?"},
    {"id": "FH_VAL_08", "cau_hoi": "Sinh viên học cùng lúc hai chương trình bị dừng chương trình thứ hai khi điểm trung bình tích lũy chương trình thứ nhất tụt xuống mức nào?"},
    {"id": "FH_VAL_09", "cau_hoi": "Quyết định 1710/QĐ-ĐHCNGTVT được ký ban hành vào ngày tháng năm nào và áp dụng từ khóa tuyển sinh nào?"},
    {"id": "FH_VAL_10", "cau_hoi": "Sinh viên bị cảnh báo học tập tối đa bao nhiêu lần đối với chương trình đào tạo có thời gian chuẩn từ 4 năm trở xuống theo QĐ 1710?"},
    {"id": "FH_VAL_11", "cau_hoi": "Theo Đề án tuyển sinh năm 2025, phương thức xét tuyển học bạ THPT yêu cầu tổng điểm trung bình theo tổ hợp tối thiểu bao nhiêu?"},
    {"id": "FH_VAL_12", "cau_hoi": "Công thức tính giảm dần điểm ưu tiên khu vực áp dụng cho thí sinh đạt tổng điểm từ mức nào trở lên?"},
    {"id": "FH_VAL_13", "cau_hoi": "Mã trường của cơ sở Vĩnh Phúc khi đăng ký xét tuyển đại học UTT theo Đề án 01/DA-DHCNGTVT-2025 là gì?"},
    {"id": "FH_VAL_14", "cau_hoi": "Học bổng khuyến khích học tập loại Khá yêu cầu sinh viên đăng ký tối thiểu bao nhiêu tín chỉ trong học kỳ xét?"},
    {"id": "FH_VAL_15", "cau_hoi": "Sinh viên Ký túc xá UTT có được phép đun nấu hoặc sử dụng thiết bị điện công suất lớn trong phòng ở không?"},
    {"id": "FH_VAL_16", "cau_hoi": "Điểm rèn luyện xếp loại Kém trong cả năm học hoặc 02 học kỳ liên tiếp sẽ bị xử lý thế nào theo Quy chế 3789?"},
    {"id": "FH_VAL_17", "cau_hoi": "Sinh viên Khóa 74 trúng tuyển năm 2023 áp dụng mức trọng số điểm quá trình và thi kết thúc học phần theo QĐ 368 như thế nào?"},
    {"id": "FH_VAL_18", "cau_hoi": "Sinh viên muốn rút bớt học phần trong học kỳ phụ phải nộp đơn trong thời hạn bao lâu kể từ khi bắt đầu học kỳ?"},
    {"id": "FH_VAL_19", "cau_hoi": "Chứng chỉ tiếng Anh quốc tế IELTS đạt tối thiểu bao nhiêu điểm được công nhận đạt chuẩn đầu ra cho sinh viên hệ đại trà không chuyên ngữ?"},
    {"id": "FH_VAL_20", "cau_hoi": "Quy định đặt mật khẩu lần đầu khi đăng nhập Cổng thông tin sinh viên theo Thông báo 312 yêu cầu tối thiểu bao nhiêu ký tự?"},
]


def chay_final_holdout_40():
    print("=" * 96)
    print("CHẠY BỘ KIỂM THỬ HOLDOUT CUỐI ĐỘC LẬP — 40 CÂU ĐÓNG BĂNG (STEP 5 FINAL ACCEPTANCE)")
    print("=" * 96)

    ngu_lieu = nap_toan_bo_ngu_lieu_xac_minh()
    bo_bm25 = BoMayTimKiemBM25()
    bo_bm25.cap_nhat_du_lieu(ngu_lieu)
    bo_reranker = BoRerankerUTT()
    bo_sinh = BoSinhTemplateCoBan()

    print("\n--- PHẦN 1: 20 CÂU OOS KHÓ CÓ TỪ KHÓA HỌC VỤ (MỤC TIÊU >= 85%) ---")
    oos_pass = 0
    oos_fails = []
    for tc in FINAL_HOLDOUT_OOS_20:
        ch = tc["cau_hoi"]
        cands = bo_bm25.tim_kiem(ch, top_k=5)
        reranked = bo_reranker.rerank(ch, cands, top_k=3, doi_tuong="SINH_VIEN")
        _, tt, td = bo_sinh.sinh_cau_tra_loi(ch, reranked, doi_tuong="SINH_VIEN")
        ok = (tt == "THIEU_CAN_CU" and len(td) == 0)
        if ok:
            oos_pass += 1
        else:
            oos_fails.append(tc["id"])
        print(f"[{tc['id']}] {'PASS (Từ chối)' if ok else 'FAIL (Trả lời nhầm)'}: {ch[:68]}...")

    print("\n--- PHẦN 2: 20 CÂU HỢP LỆ GẦN RANH GIỚI OOS (FALSE ABSTENTION <= 5%) ---")
    val_pass = 0
    val_fails = []
    for tc in FINAL_HOLDOUT_VALID_20:
        ch = tc["cau_hoi"]
        cands = bo_bm25.tim_kiem(ch, top_k=8)
        reranked = bo_reranker.rerank(ch, cands, top_k=5, doi_tuong="SINH_VIEN")
        _, tt, td = bo_sinh.sinh_cau_tra_loi(ch, reranked, doi_tuong="SINH_VIEN")
        ok = (tt == "DA_TRA_LOI" and len(td) > 0)
        if ok:
            val_pass += 1
        else:
            val_fails.append(tc["id"])
        print(f"[{tc['id']}] {'PASS (Trả lời)' if ok else 'FAIL (Từ chối nhầm)'}: {ch[:68]}...")

    true_abs = oos_pass / len(FINAL_HOLDOUT_OOS_20) * 100
    false_abs = len(val_fails) / len(FINAL_HOLDOUT_VALID_20) * 100
    total_pass = oos_pass + val_pass

    print("\n" + "=" * 96)
    print(f"TỔNG KẾT FINAL HOLDOUT 40 CÂU:")
    print(f"- True Abstention (OOS):      {oos_pass}/20 ({true_abs:.1f}%) | FAIL: {oos_fails}")
    print(f"- Valid Answerable (In-Dom):  {val_pass}/20 ({val_pass/20*100:.1f}%) | False Abstention: {len(val_fails)}/20 ({false_abs:.1f}%) | FAIL: {val_fails}")
    print(f"- Tổng PASS Holdout mới:      {total_pass}/40 ({total_pass/40*100:.1f}%)")
    print("=" * 96)


if __name__ == "__main__":
    chay_final_holdout_40()
