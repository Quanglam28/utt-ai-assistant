# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, 'backend')
from nap_du_lieu_chinh_thuc_step4_7 import DANH_SACH_25_TAI_LIEU_UTT

for doc in DANH_SACH_25_TAI_LIEU_UTT:
    if '368' in doc.get('so_hieu', ''):
        print(f"Số hiệu: {doc.get('so_hieu')} | Tiêu đề: {doc.get('tieu_de')}")
        for p in doc.get('cac_trang', []):
            print(f"--- Trang {p.get('so_trang')} ---")
            print(p.get('noi_dung'))
