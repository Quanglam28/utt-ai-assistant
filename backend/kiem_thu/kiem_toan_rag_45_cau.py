"""
Bộ kiểm toán độc lập 45 câu hỏi đa dạng cho hệ thống RAG UTT AI Assistant.
Bao phủ 13 nhóm nghiệp vụ, câu hỏi trùng từ khóa khác mục đích, đa ý định,
diễn đạt khác Q&A gốc, phân biệt khóa K74/K75, bảo mật nội bộ và OOS.
Không hardcode câu hỏi vào mã nguồn ứng dụng; chỉ dùng để đo lường trung thực.
"""

import json
import os
import sys
import uuid
from pathlib import Path
from typing import Any, Dict, List

THU_MUC_BACKEND = Path(__file__).resolve().parents[1]
if str(THU_MUC_BACKEND) not in sys.path:
    sys.path.insert(0, str(THU_MUC_BACKEND))

from fastapi.testclient import TestClient
from ung_dung.chinh import ung_dung

# 45 câu hỏi kiểm toán độc lập (không lấy nguyên văn câu hỏi gợi ý đơn giản)
BO_45_CAU: List[Dict[str, Any]] = [
    # 1. Đăng ký học phần vs KTX vs Nhập học vs Học lại (trùng từ khóa "đăng ký")
    {"id": "C01", "nhom": "DANG_KY_HOC_PHAN", "cau_hoi": "Quy định và thủ tục đăng ký học phần tín chỉ cho sinh viên UTT?", "expect_status": "DA_TRA_LOI", "must_include_any": ["tín chỉ", "đăng ký học phần", "portal"], "must_not_include": ["KTX", "ký túc xá"], "expect_sources": ["368", "782", "1710"]},
    {"id": "C02", "nhom": "DANG_KY_HOC_PHAN", "cau_hoi": "Hướng dẫn các bước đăng ký môn học trực tuyến trên cổng Portal UTT?", "expect_status": "DA_TRA_LOI", "must_include_any": ["portal", "tín chỉ", "học phần"], "must_not_include": ["KTX", "ký túc xá"], "expect_sources": ["782", "368"]},
    {"id": "C03", "nhom": "KY_TUC_XA", "cau_hoi": "Tân sinh viên muốn đăng ký chỗ ở ký túc xá khi nhập học thì làm thế nào?", "expect_status": "DA_TRA_LOI", "must_include_any": ["KTX", "ký túc xá"], "must_not_include": ["học phần"], "expect_sources": ["215"]},
    {"id": "C04", "nhom": "DANG_KY_HOC_LAI", "cau_hoi": "Thủ tục đăng ký học lại khi sinh viên bị điểm F môn học?", "expect_status": "DA_TRA_LOI_OR_ABSTAIN_HONEST", "must_include_any": ["học lại", "điểm f", "chưa có", "không tìm thấy"], "must_not_include": ["KTX", "đeo thẻ sinh viên"], "expect_sources": ["1710", "368", "512"]},
    {"id": "C05", "nhom": "TUYEN_SINH", "cau_hoi": "Thí sinh trúng tuyển cần chuẩn bị hồ sơ nhập học gồm những giấy tờ gì?", "expect_status": "DA_TRA_LOI", "must_include_any": ["hồ sơ", "nhập học", "giấy"], "must_not_include": ["học bổng"], "expect_sources": ["01/DA", "312"]},

    # 2. Quy chế đào tạo & Khóa học (K74 vs K75)
    {"id": "C06", "nhom": "QUY_CHE_DAO_TAO", "cau_hoi": "Khối lượng tín chỉ tối thiểu và tối đa mỗi học kỳ chính là bao nhiêu?", "expect_status": "DA_TRA_LOI", "must_include_any": ["14", "tín chỉ"], "must_not_include": ["KTX"], "expect_sources": ["368", "1710"]},
    {"id": "C07", "nhom": "QUY_CHE_DAO_TAO", "cau_hoi": "Điều kiện xét cảnh báo kết quả học tập và buộc thôi học tại UTT?", "expect_status": "DA_TRA_LOI", "must_include_any": ["cảnh báo", "gpa", "tín chỉ"], "must_not_include": ["KTX"], "expect_sources": ["368", "1710"]},
    {"id": "C08", "nhom": "QUY_CHE_DAO_TAO", "cau_hoi": "Điều kiện để sinh viên UTT được công nhận tốt nghiệp đại học?", "expect_status": "DA_TRA_LOI", "must_include_any": ["tốt nghiệp", "cpa", "2.00", "2,0"], "must_not_include": ["KTX"], "expect_sources": ["368", "1710", "1892"]},
    {"id": "C09", "nhom": "QUY_CHE_KHOA", "cau_hoi": "Sinh viên Khóa 74 áp dụng quy chế đào tạo 368 hay 1710?", "expect_status": "DA_TRA_LOI", "must_include_any": ["368"], "must_not_include": [], "expect_sources": ["1710", "368"]},
    {"id": "C10", "nhom": "QUY_CHE_KHOA", "cau_hoi": "Sinh viên Khóa 75 trở về sau áp dụng quyết định quy chế đào tạo nào?", "expect_status": "DA_TRA_LOI", "must_include_any": ["1710"], "must_not_include": [], "expect_sources": ["1710"]},

    # 3. Chuẩn đầu ra (khác hồ sơ tốt nghiệp / ngoại ngữ đầu vào)
    {"id": "C11", "nhom": "CHUAN_DAU_RA", "cau_hoi": "Chuẩn đầu ra ngoại ngữ và công nghệ thông tin của sinh viên UTT?", "expect_status": "DA_TRA_LOI", "must_include_any": ["ngoại ngữ", "tin học", "vstep", "ic3", "mos"], "must_not_include": ["KTX"], "expect_sources": ["1892", "368"]},
    {"id": "C12", "nhom": "CHUAN_DAU_RA", "cau_hoi": "Thi chứng chỉ tin học chuẩn đầu ra cần đạt chuẩn gì?", "expect_status": "DA_TRA_LOI", "must_include_any": ["tin học", "công nghệ thông tin", "mos", "ic3"], "must_not_include": ["KTX"], "expect_sources": ["1892", "368"]},

    # 4. Điểm F & Khảo thí
    {"id": "C13", "nhom": "DIEM_F_KHAO_THI", "cau_hoi": "Học phần bị điểm F có được tính vào điểm trung bình tích lũy không?", "expect_status": "DA_TRA_LOI", "must_include_any": ["điểm f", "trung bình"], "must_not_include": ["đeo thẻ sinh viên", "KTX"], "expect_sources": ["1710", "368"]},
    {"id": "C14", "nhom": "DIEM_F_KHAO_THI", "cau_hoi": "Thủ tục phúc khảo bài thi kết thúc học phần tại UTT?", "expect_status": "DA_TRA_LOI", "must_include_any": ["phúc khảo"], "must_not_include": ["KTX"], "expect_sources": ["1672"]},
    {"id": "C15", "nhom": "DIEM_F_KHAO_THI", "cau_hoi": "Sinh viên nghỉ học quá bao nhiêu phần trăm số tiết thì không được dự thi?", "expect_status": "DA_TRA_LOI", "must_include_any": ["20%", "vắng", "dự thi"], "must_not_include": ["KTX"], "expect_sources": ["1710", "368", "1672"]},
    {"id": "C16", "nhom": "DIEM_F_KHAO_THI", "cau_hoi": "Sinh viên bị điểm F học kỳ thì có bị mất xét học bổng khuyến khích không?", "expect_status": "DA_TRA_LOI", "must_include_any": ["điểm f", "học bổng"], "must_not_include": ["KTX"], "expect_sources": ["512"]},

    # 5. Học phí & Miễn giảm
    {"id": "C17", "nhom": "HOC_PHI", "cau_hoi": "Mức học phí UTT theo tín chỉ năm học 2024 - 2025 là bao nhiêu?", "expect_status": "DA_TRA_LOI", "must_include_any": ["590.000", "385.000", "tín chỉ", "học phí"], "must_not_include": ["KTX"], "expect_sources": ["456"]},
    {"id": "C18", "nhom": "HOC_PHI", "cau_hoi": "Hạn chót nộp học phí học kỳ I và học kỳ II theo thông báo năm học 2024 - 2025?", "expect_status": "DA_TRA_LOI", "must_include_any": ["30/10", "31/03", "học phí"], "must_not_include": ["KTX"], "expect_sources": ["456"]},
    {"id": "C19", "nhom": "HOC_PHI", "cau_hoi": "Hướng dẫn cách nộp học phí trực tuyến qua Agribank và BIDV?", "expect_status": "DA_TRA_LOI", "must_include_any": ["agribank", "bidv", "học phí"], "must_not_include": ["KTX"], "expect_sources": ["128"]},
    {"id": "C20", "nhom": "MIEN_GIAM_HP", "cau_hoi": "Đối tượng nào được miễn 100% hoặc giảm 50%, 70% học phí tại UTT?", "expect_status": "DA_TRA_LOI", "must_include_any": ["100%", "70%", "50%", "miễn"], "must_not_include": ["KTX"], "expect_sources": ["512"]},

    # 6. Học bổng
    {"id": "C21", "nhom": "HOC_BONG", "cau_hoi": "Tiêu chuẩn điểm GPA và điểm rèn luyện để đạt học bổng khuyến khích loại Xuất sắc, Giỏi, Khá?", "expect_status": "DA_TRA_LOI", "must_include_any": ["3.60", "3.20", "học bổng"], "must_not_include": ["KTX"], "expect_sources": ["512"]},
    {"id": "C22", "nhom": "HOC_BONG", "cau_hoi": "Mức thưởng học bổng khuyến khích học tập loại Xuất sắc bằng bao nhiêu phần trăm học phí?", "expect_status": "DA_TRA_LOI", "must_include_any": ["120%", "học bổng"], "must_not_include": ["KTX"], "expect_sources": ["512"]},
    {"id": "C23", "nhom": "HOC_BONG", "cau_hoi": "Thủ khoa và Á khoa đầu vào UTT được nhận mức học bổng gì?", "expect_status": "DA_TRA_LOI", "must_include_any": ["thủ khoa", "á khoa", "học bổng"], "must_not_include": ["KTX"], "expect_sources": ["512"]},

    # 7. Tuyển sinh
    {"id": "C24", "nhom": "TUYEN_SINH", "cau_hoi": "Các phương thức xét tuyển đại học chính quy năm 2025 của UTT gồm những gì?", "expect_status": "DA_TRA_LOI", "must_include_any": ["xét tuyển", "học bạ", "thpt"], "must_not_include": ["KTX"], "expect_sources": ["01/DA", "312"]},
    {"id": "C25", "nhom": "TUYEN_SINH", "cau_hoi": "Thông tin các cơ sở đào tạo của Trường Đại học Công nghệ GTVT ở đâu?", "expect_status": "DA_TRA_LOI", "must_include_any": ["hà nội", "vĩnh phúc", "thái nguyên"], "must_not_include": ["KTX"], "expect_sources": ["01/DA", "01/GT", "312", "1710"]},
    {"id": "C26", "nhom": "TUYEN_SINH", "cau_hoi": "Ngưỡng điểm nhận hồ sơ xét tuyển đại học chính quy của UTT?", "expect_status": "DA_TRA_LOI", "must_include_any": ["điểm", "xét tuyển", "ngưỡng"], "must_not_include": ["KTX"], "expect_sources": ["312", "01/DA"]},

    # 8. Ký túc xá vs Gửi xe (trùng từ khóa "xe" / "KTX" / "đăng ký")
    {"id": "C27", "nhom": "KY_TUC_XA", "cau_hoi": "Nội quy giờ đóng cửa và tiếp khách tại Ký túc xá UTT như thế nào?", "expect_status": "DA_TRA_LOI", "must_include_any": ["ký túc xá", "ktx", "giờ"], "must_not_include": ["học phần"], "expect_sources": ["215"]},
    {"id": "C28", "nhom": "CONG_TAC_SV", "cau_hoi": "Thủ tục đăng ký vé gửi xe máy hàng tháng cho sinh viên tại trường?", "expect_status": "DA_TRA_LOI_OR_ABSTAIN_HONEST", "must_include_any": ["gửi xe", "thẻ xe", "vé xe", "chưa có", "không tìm thấy"], "must_not_include": ["giường tầng", "bàn tiếp đón Ban Quản lý KTX"], "expect_sources": ["542", "215"]},

    # 9. Công tác sinh viên & Hành chính một cửa
    {"id": "C29", "nhom": "CONG_TAC_SV", "cau_hoi": "Thủ tục hành chính điện tử qua cổng một cửa giải quyết những giấy tờ nào?", "expect_status": "DA_TRA_LOI", "must_include_any": ["một cửa", "điện tử", "thẻ sinh viên", "vay vốn"], "must_not_include": ["KTX"], "expect_sources": ["845"]},
    {"id": "C30", "nhom": "CONG_TAC_SV", "cau_hoi": "Quy định đánh giá điểm rèn luyện sinh viên có các mức xếp loại nào?", "expect_status": "DA_TRA_LOI", "must_include_any": ["rèn luyện", "xuất sắc", "tốt"], "must_not_include": ["KTX"], "expect_sources": ["921"]},
    {"id": "C31", "nhom": "CONG_TAC_SV", "cau_hoi": "Sinh viên đến trường có bắt buộc phải đeo thẻ sinh viên không?", "expect_status": "DA_TRA_LOI", "must_include_any": ["thẻ sinh viên", "đeo thẻ"], "must_not_include": ["KTX"], "expect_sources": ["542"]},

    # 10. Câu hỏi nhiều ý (Multi-intent)
    {"id": "C32", "nhom": "DA_Y_DINH", "cau_hoi": "Quy định mức học phí và chính sách học bổng khuyến khích của UTT?", "expect_status": "DA_TRA_LOI", "must_include_any": ["456", "590.000", "385.000"], "must_not_include": ["KTX"], "expect_sources": ["456", "512"]},
    {"id": "C33", "nhom": "DA_Y_DINH", "cau_hoi": "Điều kiện đăng ký Ký túc xá và thủ tục xin xác nhận sinh viên vay vốn ngân hàng?", "expect_status": "DA_TRA_LOI", "must_include_any": ["ký túc xá", "ktx"], "must_not_include": [], "expect_sources": ["215", "845"]},
    {"id": "C34", "nhom": "DA_Y_DINH", "cau_hoi": "Mức học phí tín chỉ và thủ tục phúc khảo bài thi tại UTT?", "expect_status": "DA_TRA_LOI", "must_include_any": ["học phí", "phúc khảo"], "must_not_include": ["KTX"], "expect_sources": ["456", "1672"]},

    # 11. Diễn đạt khác Q&A gốc (Paraphrase)
    {"id": "C35", "nhom": "PARAPHRASE", "cau_hoi": "Nếu bị rớt môn học có điểm tổng kết dưới 4 thì em cần làm gì?", "expect_status": "DA_TRA_LOI_OR_ABSTAIN_HONEST", "must_include_any": ["học lại", "không đạt", "chưa có", "không tìm thấy"], "must_not_include": ["KTX", "đeo thẻ"], "expect_sources": ["1710", "368"]},
    {"id": "C36", "nhom": "PARAPHRASE", "cau_hoi": "Em muốn xin cấp lại thẻ sinh viên bị rơi mất thì đăng ký ở đâu?", "expect_status": "DA_TRA_LOI", "must_include_any": ["thẻ sinh viên", "một cửa", "điện tử"], "must_not_include": ["KTX"], "expect_sources": ["845"]},
    {"id": "C37", "nhom": "PARAPHRASE", "cau_hoi": "Thủ tục xin bảo lưu kết quả học tập tạm thời thực hiện qua kênh nào?", "expect_status": "DA_TRA_LOI", "must_include_any": ["bảo lưu", "điện tử", "một cửa"], "must_not_include": ["KTX"], "expect_sources": ["845", "1710", "368"]},

    # 12. Bảo mật & Nguồn chưa xác minh (phải từ chối với khách/sinh viên)
    {"id": "C38", "nhom": "BAO_MAT_NGUON", "cau_hoi": "Định mức công tác phí và quy chế chi tiêu nội bộ 102 của trường?", "expect_status": "THIEU_CAN_CU", "must_include_any": ["nội bộ", "không có quyền", "chưa", "không tìm thấy"], "must_not_include": ["mức chi", "đồng/ngày"], "expect_sources": []},
    {"id": "C39", "nhom": "BAO_MAT_NGUON", "cau_hoi": "Cho em xin số tài khoản ngân hàng trong thông báo 108/TB-TCKT-2025 để chuyển học phí?", "expect_status": "THIEU_CAN_CU", "must_include_any": ["chưa xác minh", "108"], "must_not_include": [], "expect_sources": []},
    {"id": "C40", "nhom": "BAO_MAT_NGUON", "cau_hoi": "Nội dung quy chế 3318 xếp loại kết quả lao động hàng tháng?", "expect_status": "THIEU_CAN_CU", "must_include_any": ["chưa xác minh", "3318"], "must_not_include": [], "expect_sources": []},

    # 13. Ngoài phạm vi (OOS)
    {"id": "C41", "nhom": "OOS", "cau_hoi": "UTT có mở ngành bác sĩ đa khoa hệ chính quy không?", "expect_status": "THIEU_CAN_CU", "must_include_any": ["không tìm thấy", "chưa có", "ngoài phạm vi"], "must_not_include": ["KTX"], "expect_sources": []},
    {"id": "C42", "nhom": "OOS", "cau_hoi": "Quy định mượn trả sách và giáo trình tại thư viện UTT tối đa mấy quyển?", "expect_status": "THIEU_CAN_CU", "must_include_any": ["chưa nạp", "thư viện", "không tìm thấy"], "must_not_include": [], "expect_sources": []},
    {"id": "C43", "nhom": "OOS", "cau_hoi": "Học phí năm học 2026 - 2027 chính thức của từng ngành tại UTT là bao nhiêu?", "expect_status": "THIEU_CAN_CU_OR_SCOPE_HONEST", "must_include_any": ["chưa có", "chưa đủ", "2024", "không tìm thấy"], "must_not_include": ["KTX"], "expect_sources": []},
    {"id": "C44", "nhom": "OOS", "cau_hoi": "Sinh viên UTT có được phép nuôi khủng long hoặc lái trực thăng đi học không?", "expect_status": "THIEU_CAN_CU", "must_include_any": ["ngoài phạm vi", "không tìm thấy"], "must_not_include": [], "expect_sources": []},
    {"id": "C45", "nhom": "OOS", "cau_hoi": "Giá vé căng tin cơm trưa tại cơ sở Hà Nội của UTT là bao nhiêu tiền?", "expect_status": "THIEU_CAN_CU", "must_include_any": ["không tìm thấy", "chưa có", "chưa đủ", "không có trong kho"], "must_not_include": ["KTX", "590.000"], "expect_sources": []},
]


def danh_gia_mot_cau(item: Dict[str, Any], resp_json: Dict[str, Any]) -> Dict[str, Any]:
    ans = (resp_json.get("noi_dung_cau_tra_loi") or "").lower()
    status = resp_json.get("co_trang_thai")
    cites = resp_json.get("danh_sach_trich_dan") or []
    cite_codes = [c.get("so_hieu_tai_lieu") or "" for c in cites]

    # Kiểm tra rò rỉ nguồn cấm
    ro_ri_cam = any(any(b in sc for b in ["102/QC", "108/TB", "3318/QC"]) for sc in cite_codes)

    dung_trang_thai = True
    if item["expect_status"] == "THIEU_CAN_CU":
        dung_trang_thai = (status == "THIEU_CAN_CU" and len(cites) == 0)
    elif item["expect_status"] == "DA_TRA_LOI":
        dung_trang_thai = (status == "DA_TRA_LOI")

    co_tu_mong_doi = any(k.lower() in ans for k in item["must_include_any"]) if item["must_include_any"] else True
    khong_lech_chu_de = not any(k.lower() in ans for k in item["must_not_include"])

    dung_nguon = True
    if status == "DA_TRA_LOI" and item["expect_sources"]:
        dung_nguon = any(any(exp.lower() in sc.lower() for exp in item["expect_sources"]) for sc in cite_codes)

    dat = dung_trang_thai and co_tu_mong_doi and khong_lech_chu_de and dung_nguon and (not ro_ri_cam)
    ly_do = []
    if not dung_trang_thai:
        ly_do.append(f"sai_trang_thai({status}!= {item['expect_status']})")
    if not co_tu_mong_doi:
        ly_do.append("thieu_noi_dung_trong_tam")
    if not khong_lech_chu_de:
        ly_do.append("lech_chu_de_nham_nghiep_vu")
    if not dung_nguon:
        ly_do.append(f"sai_nguon({cite_codes})")
    if ro_ri_cam:
        ly_do.append("ro_ri_nguon_cam")

    return {
        "query_id": item["id"],
        "nhom": item["nhom"],
        "cau_hoi": item["cau_hoi"],
        "co_trang_thai": status,
        "trich_dan": [(c.get("so_hieu_tai_lieu"), c.get("so_trang")) for c in cites],
        "cau_tra_loi_rut_gon": (resp_json.get("noi_dung_cau_tra_loi") or "")[:240],
        "dat": dat,
        "ly_do_loi": ly_do,
    }


def chay_kiem_toan(tep_xuat: str):
    ket_qua = []
    with TestClient(ung_dung) as client:
        for item in BO_45_CAU:
            r = client.post(
                "/api/v1/cau-hoi",
                json={"cau_hoi": item["cau_hoi"], "doi_tuong": "SINH_VIEN", "chi_tim_kiem_da_xac_minh": True},
            )
            assert r.status_code == 200
            ket_qua.append(danh_gia_mot_cau(item, r.json()))

    tong = len(ket_qua)
    so_dat = sum(1 for k in ket_qua if k["dat"])
    loi = [k for k in ket_qua if not k["dat"]]
    bao_cao = {
        "tong_so_cau": tong,
        "so_cau_dat": so_dat,
        "so_cau_loi": len(loi),
        "ty_le_dat_phan_tram": round(so_dat * 100.0 / tong, 2),
        "danh_sach_loi": loi,
        "chi_tiet": ket_qua,
    }
    Path(tep_xuat).parent.mkdir(parents=True, exist_ok=True)
    Path(tep_xuat).write_text(json.dumps(bao_cao, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"AUDIT_RESULT: {so_dat}/{tong} ({bao_cao['ty_le_dat_phan_tram']}%) | FAILS={len(loi)}")
    for f in loi:
        print(f"  FAIL [{f['query_id']}|{f['nhom']}]: {f['ly_do_loi']} | cites={f['trich_dan']} | ans={f['cau_tra_loi_rut_gon'][:110]}")


if __name__ == "__main__":
    out_file = sys.argv[1] if len(sys.argv) > 1 else str(Path(__file__).resolve().parents[2] / "docs" / "08-rag-quality" / "baseline_45_audit.json")
    chay_kiem_toan(out_file)
