import urllib.request
import json
from kiem_thu.chay_kiem_thu_ca_nhan_hoa_70_cau import BO_70_CAU_HOI

test_ids = [9, 17, 33, 36, 48, 50, 62, 66]
for tc in BO_70_CAU_HOI:
    if tc["id"] in test_ids:
        payload = {"cau_hoi": tc["cau_hoi"], "doi_tuong": tc["doi_tuong"]}
        req = urllib.request.Request(
            "http://127.0.0.1:8000/api/v1/cau-hoi",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"}
        )
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        print(f"=== ID {tc['id']} [{tc['doi_tuong']}] ===")
        print("Status:", data.get("co_trang_thai"))
        print("Tra loi:", data.get("noi_dung_cau_tra_loi")[:160])
        print("So trich dan:", len(data.get("danh_sach_trich_dan", [])))
        for td in data.get("danh_sach_trich_dan", []):
            print(f"  TD: {td.get('so_hieu_tai_lieu')} - Trang {td.get('so_trang')}: {td.get('doan_trich_yeu')[:70]}")
