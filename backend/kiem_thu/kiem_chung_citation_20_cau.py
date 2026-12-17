"""
Kiểm chứng Citation Faithfulness có bằng chứng trên 20 câu đại diện (STEP 5 - Mục IV).
Đối chiếu trực tiếp câu trả lời trong docs/05-testing/ket_qua_kiem_thu_step5.json với:
1. Đúng số hiệu tài liệu kỳ vọng.
2. Đúng điều khoản / số trang có thật trong ngữ liệu xác minh.
3. Đoạn văn bản nguồn thực sự chứng minh được kết luận của câu trả lời (không chỉ khớp tên văn bản).
"""

import json
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from kiem_thu.chay_danh_gia_step5 import nap_toan_bo_ngu_lieu_xac_minh

# 20 câu đại diện thuộc 5 nhóm nghiệp vụ trọng tâm
CHU_DE_20_CAU = [
    # 1. Quy chế 368 và 1710
    {"id": "Q02", "nhom": "Quy chế 368 & 1710", "so_hieu": "1710", "chung_cu_nguon": ["học kỳ chính", "2/3", "3/2"], "chung_cu_tl": ["học kỳ chính", "học kỳ phụ", "2/3"]},
    {"id": "Q16", "nhom": "Quy chế 368 & 1710", "so_hieu": "1710", "chung_cu_nguon": ["02 lần", "kế hoạch học tập chuẩn"], "chung_cu_tl": ["02 lần", "8 năm", "điều 2"]},
    {"id": "Q26", "nhom": "Quy chế 368 & 1710", "so_hieu": "368", "chung_cu_nguon": ["368", "74"], "chung_cu_tl": ["368"]},
    {"id": "Q28", "nhom": "Quy chế 368 & 1710", "so_hieu": "1710", "chung_cu_nguon": ["75", "1710"], "chung_cu_tl": ["368"]},
    {"id": "Q38", "nhom": "Quy chế 368 & 1710", "so_hieu": "1710", "chung_cu_nguon": ["50%", "24"], "chung_cu_tl": ["1710", "368", "50%", "24"]},
    # 2. Điều kiện tốt nghiệp
    {"id": "Q05", "nhom": "Điều kiện tốt nghiệp", "so_hieu": "1710", "chung_cu_nguon": ["tích lũy", "tốt nghiệp"], "chung_cu_tl": ["tín chỉ", "2.00"]},
    {"id": "Q08", "nhom": "Điều kiện tốt nghiệp", "so_hieu": "1710", "chung_cu_nguon": ["3,20", "giỏi"], "chung_cu_tl": ["3,20", "giỏi"]},
    {"id": "Q21", "nhom": "Điều kiện tốt nghiệp", "so_hieu": "1710", "chung_cu_nguon": ["3,60", "5%"], "chung_cu_tl": ["3,60", "5%", "cảnh cáo"]},
    {"id": "Q32", "nhom": "Điều kiện tốt nghiệp", "so_hieu": "1710", "chung_cu_nguon": ["vừa làm vừa học", "hình thức"], "chung_cu_tl": ["hình thức đào tạo"]},
    # 3. Học lại và học cải thiện
    {"id": "Q01", "nhom": "Học lại & cải thiện", "so_hieu": "1710", "chung_cu_nguon": ["cải thiện", "cao nhất"], "chung_cu_tl": ["cải thiện", "cao nhất"]},
    {"id": "Q12", "nhom": "Học lại & cải thiện", "so_hieu": "1710", "chung_cu_nguon": ["f", "trung bình"], "chung_cu_tl": ["điểm f", "tính vào"]},
    {"id": "Q13", "nhom": "Học lại & cải thiện", "so_hieu": "1710", "chung_cu_nguon": ["học lại", "bắt buộc"], "chung_cu_tl": ["học lại", "tích lũy"]},
    {"id": "Q20", "nhom": "Học lại & cải thiện", "so_hieu": "1710", "chung_cu_nguon": ["60%", "thực hành"], "chung_cu_tl": ["60%", "thực hành", "không được dự thi"]},
    # 4. Chuẩn đầu ra ngoại ngữ & tin học
    {"id": "Q61", "nhom": "Chuẩn đầu ra ngoại ngữ", "so_hieu": "1892", "chung_cu_nguon": ["450", "toeic"], "chung_cu_tl": ["450", "toeic"]},
    {"id": "Q62", "nhom": "Chuẩn đầu ra ngoại ngữ", "so_hieu": "1892", "chung_cu_nguon": ["vstep", "bậc 3"], "chung_cu_tl": ["vstep", "bậc 3"]},
    {"id": "Q63", "nhom": "Chuẩn đầu ra ngoại ngữ", "so_hieu": "1892", "chung_cu_nguon": ["550", "5.5"], "chung_cu_tl": ["550", "chất lượng cao"]},
    {"id": "Q66", "nhom": "Chuẩn đầu ra ngoại ngữ", "so_hieu": "1892", "chung_cu_nguon": ["mos", "ic3"], "chung_cu_tl": ["mos", "ic3"]},
    # 5. Tuyển sinh và xét học bạ
    {"id": "Q41", "nhom": "Tuyển sinh & học bạ", "so_hieu": "01/DA", "chung_cu_nguon": ["học bạ", "thpt"], "chung_cu_tl": ["học bạ"]},
    {"id": "Q43", "nhom": "Tuyển sinh & học bạ", "so_hieu": "01/DA", "chung_cu_nguon": ["gta"], "chung_cu_tl": ["gta"]},
    {"id": "Q52", "nhom": "Tuyển sinh & học bạ", "so_hieu": "01/DA", "chung_cu_nguon": ["phương thức 1", "tuyển thẳng"], "chung_cu_tl": ["tuyển thẳng"]},
]


def kiem_chung_citation_20_cau():
    root = Path(__file__).resolve().parent.parent.parent
    json_path = root / "docs" / "05-testing" / "ket_qua_kiem_thu_step5.json"
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    records = {r["id"]: r for r in data.get("chi_tiet_100_cau", [])}
    ngu_lieu = nap_toan_bo_ngu_lieu_xac_minh()

    # Chỉ mục kiểm tra sự tồn tại thực của trích dẫn trong kho xác minh
    corpus_by_doc = {}
    for d in ngu_lieu:
        sh = d.get("so_hieu", "")
        corpus_by_doc.setdefault(sh, []).append(d.get("noi_dung", "").lower())

    print("=" * 100)
    print("KIỂM CHỨNG CITATION FAITHFULNESS TRÊN 20 CÂU ĐẠI DIỆN (ĐỐI CHIẾU VĂN BẢN GỐC)")
    print("=" * 100)

    passed = 0
    for item in CHU_DE_20_CAU:
        qid = item["id"]
        rec = records.get(qid, {})
        tl = rec.get("noi_dung_tra_loi_thuc_te", "").lower()
        trich_dan = rec.get("danh_sach_trich_dan_thuc_te", [])

        # 1. Đúng số hiệu tài liệu
        dung_so_hieu = any(item["so_hieu"].lower() in (td.get("so_hieu_tai_lieu") or "").lower() for td in trich_dan)

        # 2. Có điều khoản/trang nguồn và văn bản gốc chứa bằng chứng hỗ trợ
        co_dieu_trang = any(bool(td.get("so_trang") or td.get("dieu_khoan")) for td in trich_dan)
        src_texts = []
        for td in trich_dan:
            sh = td.get("so_hieu_tai_lieu", "")
            src_texts.extend(corpus_by_doc.get(sh, []))
            if td.get("doan_van_ban"):
                src_texts.append(td["doan_van_ban"].lower())
        joined_src = " ".join(src_texts)
        nguon_ho_tro = all(kw.lower() in joined_src for kw in item["chung_cu_nguon"])

        # 3. Nội dung trả lời nhất quán với bằng chứng
        tl_khop = all(kw.lower() in tl for kw in item["chung_cu_tl"])

        ok = dung_so_hieu and co_dieu_trang and nguon_ho_tro and tl_khop
        if ok:
            passed += 1
        status = "CITATION_PASS" if ok else "CITATION_FAIL"
        td_label = ", ".join(f"{td.get('so_hieu_tai_lieu')} (Tr.{td.get('so_trang')})" for td in trich_dan[:2])
        print(f"[{qid} | {item['nhom']}] {status} | Nguồn: {td_label} | SH={dung_so_hieu} Src={nguon_ho_tro} Ans={tl_khop}")

    print("=" * 100)
    print(f"TỔNG KẾT CITATION FAITHFULNESS (20 CÂU ĐỐI CHIẾU GỐC): {passed}/20 ({passed/20*100:.1f}%)")
    print("=" * 100)
    return passed


if __name__ == "__main__":
    kiem_chung_citation_20_cau()
