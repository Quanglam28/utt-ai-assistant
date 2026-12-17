# -*- coding: utf-8 -*-
import json
import urllib.request

DANH_SACH_10_CA = [
    {"id": "TC_031", "cau_hoi": "sinh vien duoc dang ky toi thieu bao nhieu tin chi mot hoc ky", "doi_tuong": "SINH_VIEN", "ky_vong": ["14", "2/3"]},
    {"id": "TC_032", "cau_hoi": "sinh vien hoc luc yeu duoc dang ky toi da bao nhieu tin chi", "doi_tuong": "SINH_VIEN", "ky_vong": ["14", "kế hoạch học tập chuẩn"]},
    {"id": "TC_035", "cau_hoi": "chuan dau ra tin hoc de xet tot nghiep utt gom nhung gi", "doi_tuong": "SINH_VIEN", "ky_vong": ["MOS", "IC3", "cơ bản"]},
    {"id": "TC_037", "cau_hoi": "quy dinh rut hoc phan sau khi da dang ky o utt the nao", "doi_tuong": "SINH_VIEN", "ky_vong": ["rút bớt", "rút học phần", "02 tuần"]},
    {"id": "TC_044", "cau_hoi": "thu tuc dang ky bao luu ket qua hoc tap cua sinh vien utt", "doi_tuong": "SINH_VIEN", "ky_vong": ["bảo lưu", "nghỉ học tạm thời"]},
    {"id": "TC_064", "cau_hoi": "Quy trình thủ tục chuyển ngành học đối với SV UTT như thế nào?", "doi_tuong": "SINH_VIEN", "ky_vong": ["chuyển ngành", "điều kiện"]},
    {"id": "TC_081", "cau_hoi": "Nội quy ra vào cơ quan của UTT được quy định trong quyết định số hiệu bao nhiêu?", "doi_tuong": "CAN_BO", "ky_vong": ["4027"]},
    {"id": "TC_084", "cau_hoi": "Quyết định thành lập Khoa Công nghệ thông tin của UTT mang số hiệu bao nhiêu?", "doi_tuong": "KHAC", "ky_vong": ["1457"]},
    {"id": "TC_093", "cau_hoi": "Quy định hoạt động Khoa học và Công nghệ UTT ban hành theo quyết định số hiệu nào?", "doi_tuong": "GIANG_VIEN", "ky_vong": ["3789"]},
    {"id": "TC_094", "cau_hoi": "Quy chế đào tạo đại học chính thức hiện hành của UTT được ban hành theo quyết định nào?", "doi_tuong": "SINH_VIEN", "ky_vong": ["1710"]}
]

url = "http://localhost:8000/api/v1/cau-hoi"

pass_count = 0
for tc in DANH_SACH_10_CA:
    payload = json.dumps({"cau_hoi": tc["cau_hoi"], "doi_tuong": tc["doi_tuong"]}).encode("utf-8")
    req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            ans = data.get("noi_dung_cau_tra_loi") or data.get("cau_tra_loi") or ""
            status = data.get("co_trang_thai", "")
            
            matched = any(kw.lower() in ans.lower() for kw in tc["ky_vong"])
            is_pass = (status == "DA_TRA_LOI" and matched)
            if is_pass:
                pass_count += 1
                res_str = "PASS"
            else:
                res_str = f"FAIL (status: {status}, matched: {matched})"
            print(f"[{res_str}] {tc['id']}: {tc['cau_hoi'][:50]}... | Ans: {ans[:90]}...")
    except Exception as e:
        print(f"[ERROR] {tc['id']}: {e}")

print(f"\nTotal: {pass_count}/{len(DANH_SACH_10_CA)} PASS")
