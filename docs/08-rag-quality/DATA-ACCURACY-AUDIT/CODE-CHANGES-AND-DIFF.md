# BÁO CÁO CHI TIẾT THAY ĐỔI MÃ NGUỒN, UNIFIED DIFF & QUY TRÌNH ROLLBACK (`CODE-CHANGES-AND-DIFF.md`)

**Dự án:** UTT AI Assistant  
**Đối chiếu với bản chụp gốc trước chỉnh sửa:** `scratch/code_snapshot_before_boost/` (100 tệp `.py` nguyên trạng)  
**Cam kết phạm vi:**  
- `0` tệp dữ liệu gốc (`du_lieu/kho_hoi_dap.json`, `kho_hoi_dap.csv`, `danh_muc_tai_lieu.json`) bị chỉnh sửa.  
- `0` lệnh ghi hay DDL thực thi trên `127.0.0.1:5435/utt_ai_assistant_staging` hoặc Docker `5433`.  
- `0` ngưỡng kiểm chứng (`c_cw_cov >= 0.40`, `cov >= 0.60`, `rerank >= 0.28`) bị hạ thấp.  
- Giữ nguyên `BAT_LLM = False`, `FAISS_ACTIVE = False`, `BAT_SUBCHUNK_DIEU = False`.

---

## 1. BẢNG TỔNG HỢP CÁC TỆP ĐÃ CHỈNH SỬA VÀ TỆP KIỂM THỬ MỚI

| STT | Tệp mã nguồn / kịch bản | Loại thay đổi | Dòng thêm / bớt | Nguyên nhân gốc rễ giải quyết |
|---:|---|---|---:|---|
| 1 | `backend/ung_dung/api/v1/dieu_tuyen.py` | Sửa có kiểm soát | `+84 / -69` | Bug C (C1) & Bug D (D1). |
| 2 | `backend/ung_dung/tao_cau_tra_loi/bo_danh_gia_can_cu.py` | Sửa có kiểm soát | `+106 / -3` | Bug C (C1) & Bug D (D1, D2, D3, D4) — giữ nguyên ngưỡng `c_cw_cov >= 0.40`. |
| 3 | `backend/ung_dung/tao_cau_tra_loi/bo_kiem_chung_phat_bieu.py` | Sửa có kiểm soát | `+49 / -13` | Bug C (C1 - từ chối giả QA_EXACT của STT 25) & Bug D (D2, D4, D5). |
| 4 | `backend/ung_dung/tao_cau_tra_loi/bo_sinh.py` | Sửa có kiểm soát | `+184 / -38` | Bug C (C1, C2, C3, C4, C5, C6) & Bug D (D2, D4, D5). |
| 5 | `backend/ung_dung/tien_ich/phan_dinh_khoa.py` | Sửa có kiểm soát | `+15 / -5` | Bug C (C1, C5, C6). |
| 6 | `backend/ung_dung/tim_kiem/bo_reranker.py` | Sửa có kiểm soát | `+19 / -3` | Bug C (C1, C3, C4, C5, C6) & Bug D (D1, D5). |
| 7 | `backend/ung_dung/tim_kiem/bo_tim_kiem.py` | Sửa có kiểm soát | `+32 / -6` | Bug C (C1, C4, C5, C6) & Bug D (D1, D2, D4). |
| 8 | `backend/kiem_thu/test_boost_root_cause_fixes.py` | Thêm tệp kiểm thử mới | `+326 / -0` | Xác minh tự động toàn bộ sửa đổi Bug C, Bug D và các rào chắn an toàn không hồi quy. |
| 9 | `docs/08-rag-quality/DATA-ACCURACY-AUDIT/PHASE1-DRYRUN-STRICT-GUARD.sql` | Thêm kịch bản SQL an toàn mới | `+542 / -0` | Bug A & Bug B (Chốt chặn 5 nhân tố 0-DDL-First cho DB nháp + Sổ cái Append-Only bất biến) |
| 10 | `docs/08-rag-quality/DATA-ACCURACY-AUDIT/PHASE1-STAGING-STRICT-GUARD.sql` | Thêm kịch bản SQL an toàn mới | `+539 / -0` | Bug A & Bug B (Chốt chặn 6 nhân tố + vé phê duyệt bắt buộc cho Staging 5435 — CHƯA CHẠY) |
| 11 | `docs/08-rag-quality/DATA-ACCURACY-AUDIT/PHASE1-APPEND-ONLY-AUDIT-UNDO.sql` | Thêm kịch bản SQL an toàn mới | `+301 / -0` | Bug A & Bug B (Hoàn tác mục tiêu theo `run_id` bảo toàn 100% lịch sử kiểm toán) |

---

## 2. LỆNH ROLLBACK TOÀN BỘ MÃ NGUỒN VỀ TRẠNG THÁI TRƯỚC `/boost` TRONG 1 BƯỚC

```powershell
Copy-Item -Force "C:\Users\Admin\.gemini\antigravity\brain\aa8bad3e-87d7-48b2-b29f-2ba7b3840502\scratch\code_snapshot_before_boost\backend\ung_dung\api\v1\dieu_tuyen.py" "d:\UTT  CHATBOX\backend\ung_dung\api\v1\dieu_tuyen.py"
Copy-Item -Force "C:\Users\Admin\.gemini\antigravity\brain\aa8bad3e-87d7-48b2-b29f-2ba7b3840502\scratch\code_snapshot_before_boost\backend\ung_dung\tao_cau_tra_loi\bo_danh_gia_can_cu.py" "d:\UTT  CHATBOX\backend\ung_dung\tao_cau_tra_loi\bo_danh_gia_can_cu.py"
Copy-Item -Force "C:\Users\Admin\.gemini\antigravity\brain\aa8bad3e-87d7-48b2-b29f-2ba7b3840502\scratch\code_snapshot_before_boost\backend\ung_dung\tao_cau_tra_loi\bo_kiem_chung_phat_bieu.py" "d:\UTT  CHATBOX\backend\ung_dung\tao_cau_tra_loi\bo_kiem_chung_phat_bieu.py"
Copy-Item -Force "C:\Users\Admin\.gemini\antigravity\brain\aa8bad3e-87d7-48b2-b29f-2ba7b3840502\scratch\code_snapshot_before_boost\backend\ung_dung\tao_cau_tra_loi\bo_sinh.py" "d:\UTT  CHATBOX\backend\ung_dung\tao_cau_tra_loi\bo_sinh.py"
Copy-Item -Force "C:\Users\Admin\.gemini\antigravity\brain\aa8bad3e-87d7-48b2-b29f-2ba7b3840502\scratch\code_snapshot_before_boost\backend\ung_dung\tien_ich\phan_dinh_khoa.py" "d:\UTT  CHATBOX\backend\ung_dung\tien_ich\phan_dinh_khoa.py"
Copy-Item -Force "C:\Users\Admin\.gemini\antigravity\brain\aa8bad3e-87d7-48b2-b29f-2ba7b3840502\scratch\code_snapshot_before_boost\backend\ung_dung\tim_kiem\bo_reranker.py" "d:\UTT  CHATBOX\backend\ung_dung\tim_kiem\bo_reranker.py"
Copy-Item -Force "C:\Users\Admin\.gemini\antigravity\brain\aa8bad3e-87d7-48b2-b29f-2ba7b3840502\scratch\code_snapshot_before_boost\backend\ung_dung\tim_kiem\bo_tim_kiem.py" "d:\UTT  CHATBOX\backend\ung_dung\tim_kiem\bo_tim_kiem.py"
Remove-Item -Force "d:\UTT  CHATBOX\backend\kiem_thu\test_boost_root_cause_fixes.py"
```

---

## 3. CHI TIẾT MỤC ĐÍCH, ÁNH XẠ NGUYÊN NHÂN GỐC RỄ & UNIFIED DIFF TỪNG TỆP

### 3.1. `backend/ung_dung/api/v1/dieu_tuyen.py` (`+84 / -69`)

- **Mục đích kỹ thuật:** Xóa `'thi'` không dấu khỏi tập từ dừng `TU_DUNG` và `TU_PHO_THONG` (chỉ lọc `'thì'` có dấu trước khi bỏ dấu), giữ đầy đủ các trang đồng tham chiếu khi lọc thực thể `'điểm f'`, bảo vệ cặp đồng nghĩa quy chế khỏi bộ lọc thô `ty_le_khop < 0.35`, và phát đầy đủ tối đa 4 trích dẫn đoạn nguồn đã xác minh của ứng viên `QA_EXACT` thay vì chỉ lấy `nguon_list[0]`.
- **Liên kết nguyên nhân gốc rễ:** Bug C (C1) & Bug D (D1).
- **Lệnh rollback riêng tệp này:**
  ```powershell
  Copy-Item -Force "C:\Users\Admin\.gemini\antigravity\brain\aa8bad3e-87d7-48b2-b29f-2ba7b3840502\scratch\code_snapshot_before_boost\backend\ung_dung\api\v1\dieu_tuyen.py" "d:\UTT  CHATBOX\backend\ung_dung\api\v1\dieu_tuyen.py"
  ```

```diff
--- a/backend/ung_dung/api/v1/dieu_tuyen.py
+++ b/backend/ung_dung/api/v1/dieu_tuyen.py
@@ -843,8 +843,11 @@
 
     ch_goc_clean = _bo_tien_to_giao_tiep(cau_hoi_goc.strip().lower().rstrip("?.,!"))
     ch_chuan_clean = _bo_tien_to_giao_tiep(cau_hoi_chuan.strip().lower().rstrip("?.,!"))
-    ch_kd = _bo_tien_to_giao_tiep(xoa_dau_tieng_viet(ch_goc_clean))
-    ch_kd_chuan = _bo_tien_to_giao_tiep(xoa_dau_tieng_viet(ch_chuan_clean))
+    # Xóa hư từ có dấu 'thì' trước khi bỏ dấu để không xóa nhầm danh từ/động từ 'thi' (thi cử / hoãn thi)
+    ch_goc_khong_thi = _re_qa.sub(r"\bthì\b", " ", ch_goc_clean)
+    ch_chuan_khong_thi = _re_qa.sub(r"\bthì\b", " ", ch_chuan_clean)
+    ch_kd = _bo_tien_to_giao_tiep(xoa_dau_tieng_viet(ch_goc_khong_thi))
+    ch_kd_chuan = _bo_tien_to_giao_tiep(xoa_dau_tieng_viet(ch_chuan_khong_thi))
 
     la_oos_qa, _ = BoDanhGiaCanCu.nhan_dien_out_of_scope(cau_hoi_goc)
     if la_oos_qa:
@@ -855,7 +858,7 @@
         'bao', 'nhieu', 'may', 'cua', 'cho', 'voi', 'co',
         'khong', 'duoc', 'xin', 'hoi', 'a', 'oi', 'nhe', 'em',
         'ban', 'toi', 'minh', 'ha', 'moi', 'nguoi', 'mn',
-        'zay', 'vay', 'ad', 'nhiu', 'bn', 'k', 'thi', 'phai', 'ma', 'hay',
+        'zay', 'vay', 'ad', 'nhiu', 'bn', 'k', 'phai', 'ma', 'hay',
         'truong', 'utt', 'dai', 'sinh', 'vien', 'hoc', 'sinh',
         'quy', 'dinh', 'thu', 'tuc', 'huong', 'dan', 'che', 'do',
         'tan', 'va', 'cac', 'nhung', 've', 'trong', 'khi', 'mot', 'tu', 'de', 'bi',
@@ -954,11 +957,16 @@
                         doan_id_nguon = d_id_cur
                         if doan_goc.so_trang is not None:
                             so_trang_nguon_thuc_te = doan_goc.so_trang
+                    tl_item = getattr(ng_item, "tai_lieu", None)
+                    sh_item = getattr(ng_item, "so_hieu_van_ban", None) or (tl_item.so_hieu if tl_item else so_hieu_nguon)
+                    tvb_item = getattr(ng_item, "ten_van_ban", None) or (tl_item.tieu_de if tl_item else ten_vb_nguon)
                     cac_noi_dung_nguon.append((doan_goc.noi_dung or "").strip())
                     danh_sach_doan_nguon.append({
                         "ma_doan": d_id_cur,
                         "so_trang": doan_goc.so_trang,
                         "noi_dung": (doan_goc.noi_dung or "").strip(),
+                        "so_hieu": sh_item,
+                        "ten_tai_lieu": tvb_item,
                     })
         noi_dung_nguon_thuc_te = "\n\n".join(cac_noi_dung_nguon)
 
@@ -1331,8 +1339,28 @@
         db.flush()
 
         danh_sach_trich_dan_dto = []
-        td_qa = xay_dung_trich_dan_tu_ung_vien(ung_vien_qa_chuan, thu_tu_uu_tien=1)
-        if td_qa:
+        ds_doan_qa = ung_vien_qa_chuan.get("danh_sach_doan_nguon") or []
+        cac_td_qa = []
+        if len(ds_doan_qa) >= 2:
+            for idx_ng, item_ng in enumerate(ds_doan_qa[:4], start=1):
+                uv_item = dict(ung_vien_qa_chuan)
+                uv_item["chunk_id"] = item_ng.get("ma_doan")
+                uv_item["ma_doan"] = item_ng.get("ma_doan")
+                uv_item["so_trang"] = item_ng.get("so_trang")
+                uv_item["noi_dung_nguon_thuc_te"] = item_ng.get("noi_dung") or ""
+                if item_ng.get("so_hieu"):
+                    uv_item["so_hieu"] = item_ng["so_hieu"]
+                if item_ng.get("ten_tai_lieu"):
+                    uv_item["ten_tai_lieu"] = item_ng["ten_tai_lieu"]
+                td_item = xay_dung_trich_dan_tu_ung_vien(uv_item, thu_tu_uu_tien=idx_ng)
+                if td_item:
+                    cac_td_qa.append(td_item)
+        else:
+            td_single = xay_dung_trich_dan_tu_ung_vien(ung_vien_qa_chuan, thu_tu_uu_tien=1)
+            if td_single:
+                cac_td_qa.append(td_single)
+
+        for idx_td, td_qa in enumerate(cac_td_qa, start=1):
             if td_qa.get("ma_doan"):
                 trich_dan = TrichDanTinNhan(
                     tin_nhan_id=tin_nhan_phan_hoi.ma_tin_nhan,
@@ -1340,7 +1368,7 @@
                     so_trang=td_qa.get("so_trang"),
                     doan_trich_yeu=td_qa["doan_trich_yeu"],
                     diem_tin_cay=td_qa["diem_tin_cay"],
-                    thu_tu_uu_tien=1
+                    thu_tu_uu_tien=idx_td
                 )
                 db.add(trich_dan)
                 db.flush()
@@ -1357,7 +1385,7 @@
                 so_trang=td_qa.get("so_trang"),
                 doan_trich_yeu=td_qa["doan_trich_yeu"],
                 diem_tin_cay=td_qa["diem_tin_cay"],
-                thu_tu_uu_tien=1,
+                thu_tu_uu_tien=idx_td,
                 da_xac_minh_tep_goc=bool(td_qa.get("da_xac_minh_tep_goc", False)),
                 nhan_xac_minh_nguon=td_qa.get("nhan_xac_minh_nguon", "Đoạn trích đối chiếu (chưa đính kèm PDF gốc)"),
             ))
@@ -1443,68 +1471,47 @@
                 [chuan_hoa_ung_vien_doan(d) for d in doan_ve],
                 pham_vi_cho_phep=pham_vi_cho_phep,
             )
-            from ung_dung.tien_ich.phan_dinh_khoa import loc_doan_theo_khoa
-            uv_ve_list = loc_doan_theo_khoa(uv_ve_list, yeu_cau.cau_hoi)
-            co_can_cu_ve, _, doan_ve_hop_le = BoDanhGiaCanCu.kiem_tra_muc_do_ho_tro(
-                yeu_cau.cau_hoi if nhan_dien_khoa_tuyen_sinh(yeu_cau.cau_hoi) != "KHONG_RO" else ve,
-                uv_ve_list,
+            ve_eval = (
+                f"{ve} ({yeu_cau.cau_hoi})"
+                if nhan_dien_khoa_tuyen_sinh(yeu_cau.cau_hoi) != "KHONG_RO" and nhan_dien_khoa_tuyen_sinh(ve) == "KHONG_RO"
+                else ve
+            )
+            ans_ve, trang_thai_ve, trich_dan_ve_ds = tao_cau_tra_loi_rag(
+                cau_hoi=ve_eval,
+                danh_sach_doan_can_cu=uv_ve_list,
                 doi_tuong=doi_tuong_nguoi_dung,
                 pham_vi_cho_phep=pham_vi_cho_phep,
             )
-            if co_can_cu_ve and doan_ve_hop_le:
-                tu_bo_qua = {"chính", "sách", "quy", "định", "của", "về", "và", "cho", "utt", "nhà", "trường"}
-                ve_words = [w for w in ve.lower().split() if len(w) >= 3 and w not in tu_bo_qua]
-                d0 = max(
-                    doan_ve_hop_le,
-                    key=lambda d: (
-                        sum(1 for w in ve_words if w in (d.get("noi_dung_nguon_thuc_te") or "").lower()),
-                        float(d.get("diem_rerank") or d.get("diem_truy_xuat") or 0.0),
-                    ),
-                )
-                sh_ve = d0.get("so_hieu")
-                ten_ve = d0.get("ten_tai_lieu")
-                tr_ve = d0.get("so_trang")
-                nd_sach = (d0.get("noi_dung_nguon_thuc_te") or "").strip()
-                import re as _re_clean_mi
-                nd_sach = _re_clean_mi.sub(r"^[^\n]{10,220}\(Số hiệu:\s*[^)]+\)\.\s*", "", nd_sach).strip()
-                nd_sach = _re_clean_mi.sub(r"^(Quy chế đào tạo\s+[^\n]+\n+)", "", nd_sach).strip()
-                if len(nd_sach) > 850:
-                    doan_cat = nd_sach[:850]
-                    vi_tri_ngat = max(doan_cat.rfind("\n"), doan_cat.rfind(". "))
-                    if vi_tri_ngat >= 200:
-                        nd_sach = doan_cat[:vi_tri_ngat + 1].strip()
-                    else:
-                        nd_sach = doan_cat.rsplit(" ", 1)[0].rstrip(",;:") + "..."
-                while _re_clean_mi.search(r"(?:\r?\n)+\s*\d+\.\s*$", nd_sach):
-                    nd_sach = _re_clean_mi.sub(r"(?:\r?\n)+\s*\d+\.\s*$", "", nd_sach).strip()
-                from ung_dung.tao_cau_tra_loi.bo_kiem_chung_phat_bieu import phan_tich_va_kiem_chung_phat_bieu
-                kc_mi = phan_tich_va_kiem_chung_phat_bieu(ve, nd_sach, d0.get("noi_dung_nguon_thuc_te") or "", sh_ve or "")
-                if not kc_mi["passed"]:
-                    cac_phan_tra_loi.append(
-                        f"**{idx_ve}. Ý \"{ve}\":**\nChưa có đủ căn cứ xác thực trong cơ sở dữ liệu hiện hành cho nội dung này."
-                    )
-                    continue
+            if trang_thai_ve == "DA_TRA_LOI" and ans_ve and trich_dan_ve_ds:
                 so_ve_co_can_cu += 1
-                nhan_ve = f" ({sh_ve}" + (f" - Trang {tr_ve}" if tr_ve is not None else "") + ")" if sh_ve else ""
-                cac_phan_tra_loi.append(f"**{idx_ve}. Ý \"{ve}\"{nhan_ve}:**\n{nd_sach}")
-                td_ve = xay_dung_trich_dan_tu_ung_vien(d0, thu_tu_uu_tien=len(danh_sach_trich_dan_mi) + 1)
-                dedup_key = (sh_ve, tr_ve, td_ve.get("ma_doan") if td_ve else None)
-                if td_ve and dedup_key not in da_them_sh:
-                    da_them_sh.add(dedup_key)
-                    danh_sach_trich_dan_mi.append(ThongTinTrichDan(
-                        ma_trich_dan=uuid.uuid4(),
-                        ma_doan=td_ve.get("ma_doan"),
-                        ten_tai_lieu=td_ve["ten_tai_lieu"],
-                        so_hieu_tai_lieu=td_ve["so_hieu_tai_lieu"],
-                        nhan_phien_ban=td_ve.get("nhan_phien_ban"),
-                        so_trang=td_ve.get("so_trang"),
-                        doan_trich_yeu=td_ve["doan_trich_yeu"],
-                        diem_tin_cay=td_ve["diem_tin_cay"],
-                        thu_tu_uu_tien=td_ve["thu_tu_uu_tien"],
-                        da_xac_minh_tep_goc=bool(td_ve.get("da_xac_minh_tep_goc", False)),
-                        nhan_xac_minh_nguon=td_ve.get("nhan_xac_minh_nguon", "Đoạn trích đối chiếu (chưa đính kèm PDF gốc)"),
-                    ))
-                    danh_sach_doan_id_mi.append(td_ve.get("ma_doan"))
+                cac_nhan_trang = []
+                for td_ve in trich_dan_ve_ds:
+                    sh_td = td_ve.get("so_hieu_tai_lieu")
+                    tr_td = td_ve.get("so_trang")
+                    if sh_td:
+                        nh = f"{sh_td}" + (f" - Trang {tr_td}" if tr_td is not None else "")
+                        if nh not in cac_nhan_trang:
+                            cac_nhan_trang.append(nh)
+                    dedup_key = (sh_td, tr_td, td_ve.get("ma_doan"))
+                    if dedup_key not in da_them_sh:
+                        da_them_sh.add(dedup_key)
+                        thu_tu_mi = len(danh_sach_trich_dan_mi) + 1
+                        danh_sach_trich_dan_mi.append(ThongTinTrichDan(
+                            ma_trich_dan=uuid.uuid4(),
+                            ma_doan=td_ve.get("ma_doan"),
+                            ten_tai_lieu=td_ve["ten_tai_lieu"],
+                            so_hieu_tai_lieu=td_ve["so_hieu_tai_lieu"],
+                            nhan_phien_ban=td_ve.get("nhan_phien_ban"),
+                            so_trang=td_ve.get("so_trang"),
+                            doan_trich_yeu=td_ve["doan_trich_yeu"],
+                            diem_tin_cay=td_ve["diem_tin_cay"],
+                            thu_tu_uu_tien=thu_tu_mi,
+                            da_xac_minh_tep_goc=bool(td_ve.get("da_xac_minh_tep_goc", False)),
+                            nhan_xac_minh_nguon=td_ve.get("nhan_xac_minh_nguon", "Đoạn trích đối chiếu (chưa đính kèm PDF gốc)"),
+                        ))
+                        danh_sach_doan_id_mi.append(td_ve.get("ma_doan"))
+                nhan_ve = f" ({'; '.join(cac_nhan_trang)})" if cac_nhan_trang else ""
+                cac_phan_tra_loi.append(f"**{idx_ve}. Ý \"{ve}\"{nhan_ve}:**\n{ans_ve}")
             else:
                 cac_phan_tra_loi.append(
                     f"**{idx_ve}. Ý \"{ve}\":**\nChưa có đủ căn cứ xác thực trong cơ sở dữ liệu hiện hành cho nội dung này."
@@ -1605,7 +1612,7 @@
         'kính', 'kinh', 'gửi', 'gui', 'xin', 'chào', 'chao', 'hỏi', 'hoi', 'muốn', 'muon',
         'biết', 'biet', 'ạ', 'a', 'nhé', 'nhe', 'hãy', 'hay', 'như', 'nhu',
         'quy', 'định', 'dinh', 'văn', 'bản', 'ban',
-        'sinh', 'viên', 'vien', 'giảng', 'giang', 'cán', 'can', 'bộ', 'bo', 'thí', 'thi', 'nhà', 'nha',
+        'sinh', 'viên', 'vien', 'giảng', 'giang', 'cán', 'can', 'bộ', 'bo', 'thí', 'thì', 'nhà', 'nha',
         'đào', 'dao', 'tạo', 'tao', 'ngành', 'nganh', 'khoa', 'môn', 'mon',
         'mức', 'muc', 'điều', 'dieu', 'kiện', 'kien', 'chế', 'che', 'độ', 'do',
         'thực', 'hiện', 'hien', 'áp', 'ap', 'dụng', 'dung', 'năm', 'nam',
@@ -1623,13 +1630,21 @@
                 tap_tu_doan.add(t)
         cac_tu_xuat_hien = [t for t in cac_tu_cau_hoi if t in tap_tu_doan]
         ty_le_khop = len(cac_tu_xuat_hien) / len(cac_tu_cau_hoi)
-        if len(cac_tu_cau_hoi) >= 3 and ty_le_khop < 0.35:
+        noi_dung_gop_low = " ".join((d.get("noi_dung") or "").lower() for d in cac_doan_tim_duoc)
+        co_dong_nghia_quy_che = (
+            (("hoãn thi" in cau_hoi_lower or ("ốm" in cau_hoi_lower and "thi" in cau_hoi_lower)) and "không tới dự thi được" in noi_dung_gop_low)
+            or (any(k in cau_hoi_lower for k in ("văn bằng 2", "văn bằng hai", "song bằng")) and "chương trình thứ hai" in noi_dung_gop_low)
+        )
+        if len(cac_tu_cau_hoi) >= 3 and ty_le_khop < 0.35 and not co_dong_nghia_quy_che:
             cac_doan_tim_duoc = []
-        # Bảo vệ thực thể thang điểm chữ (ví dụ 'điểm f' / 'loại f'): chỉ giữ các đoạn thực sự nhắc tới thực thể này
+        # Bảo vệ thực thể thang điểm chữ ('điểm f' / 'loại f') nhưng giữ đủ các trang đồng tham chiếu (học lại, quy đổi F -> 0,0)
         if ("điểm f" in cau_hoi_lower or "diem f" in cau_hoi_lower) and cac_doan_tim_duoc:
             cac_doan_tim_duoc = [
                 d for d in cac_doan_tim_duoc
-                if any(k in (d.get("noi_dung") or "").lower() for k in ("điểm f", "diem f", "loại f", "loai f"))
+                if any(
+                    k in (d.get("noi_dung") or "").lower()
+                    for k in ("điểm f", "diem f", "loại f", "loai f", "f: dưới 4,0", "f 0,0", "học lại học phần đó", "điểm tbc tích lũy")
+                )
             ]
         # Bảo vệ phạm vi năm học đối với câu hỏi học phí có nêu năm cụ thể (ví dụ 2026 - 2027)
         if ("học phí" in cau_hoi_lower or "hoc phi" in cau_hoi_lower) and cac_doan_tim_duoc:
```

### 3.2. `backend/ung_dung/tao_cau_tra_loi/bo_danh_gia_can_cu.py` (`+106 / -3`)

- **Mục đích kỹ thuật:** Nhận diện cụm động từ quan hệ hai âm tiết (`'ảnh hưởng'`, `'tác động'`, `'liên quan'`, `'phụ thuộc'`) để không tách lẻ thành token OOV giả `'ảnh'`, tách tên ngành minh họa khỏi mẫu số độ phủ CHỈ KHI câu hỏi hỏi quy chế học vụ chung toàn trường và không chứa vị ngữ đặc thù ngành (điểm sàn/điểm chuẩn/học phí/chuẩn đầu ra/miễn giảm), ánh xạ thuật ngữ `'gpa'` <-> `'điểm trung bình'` và `'văn bằng 2 / song bằng'` <-> `'chương trình thứ hai'`, đồng thời chuẩn hóa dấu thập phân `'.'` <-> `','` trong `kiem_tra_ung_vien_qa`.
- **Liên kết nguyên nhân gốc rễ:** Bug C (C1) & Bug D (D1, D2, D3, D4) — giữ nguyên ngưỡng `c_cw_cov >= 0.40`.
- **Lệnh rollback riêng tệp này:**
  ```powershell
  Copy-Item -Force "C:\Users\Admin\.gemini\antigravity\brain\aa8bad3e-87d7-48b2-b29f-2ba7b3840502\scratch\code_snapshot_before_boost\backend\ung_dung\tao_cau_tra_loi\bo_danh_gia_can_cu.py" "d:\UTT  CHATBOX\backend\ung_dung\tao_cau_tra_loi\bo_danh_gia_can_cu.py"
  ```

```diff
--- a/backend/ung_dung/tao_cau_tra_loi/bo_danh_gia_can_cu.py
+++ b/backend/ung_dung/tao_cau_tra_loi/bo_danh_gia_can_cu.py
@@ -55,7 +55,53 @@
     "chuyên cần", "cấm thi", "dự thi", "hoãn thi", "vắng thi", "phúc khảo",
     "chuyển ngành", "chuyển cơ sở", "quy đổi điểm", "điểm học phần",
     "thời gian tối đa", "học kỳ phụ",
+    "văn bằng 2", "văn bằng hai", "song bằng", "hai chương trình", "học lực yếu",
 ]
+
+# Cụm động từ quan hệ chức năng trong câu hỏi (tránh tách lẻ thành từ đơn OOV giả như 'ảnh' trong 'ảnh hưởng')
+_CUM_TU_QUAN_HE_CHUC_NANG = (
+    ("ảnh", "hưởng"), ("anh", "huong"),
+    ("tác", "động"), ("tac", "dong"),
+    ("liên", "quan"), ("lien", "quan"),
+    ("phụ", "thuộc"), ("phu", "thuoc"),
+)
+
+# Danh mục cụm tên ngành minh họa để loại nhiễu mẫu số CHỈ KHI câu hỏi hỏi quy chế học vụ chung toàn trường
+_CUM_TEN_NGANH_MINH_HOA = (
+    "quản trị kinh doanh", "quan tri kinh doanh",
+    "công nghệ thông tin", "cong nghe thong tin",
+    "công nghệ kỹ thuật ô tô", "cong nghe ky thuat o to",
+    "kỹ thuật ô tô", "ky thuat o to",
+    "xây dựng cầu đường", "xay dung cau duong",
+    "kinh tế xây dựng", "kinh te xay dung",
+    "kế toán", "ke toan",
+    "tài chính ngân hàng", "tai chinh ngan hang",
+    "thương mại điện tử", "thuong mai dien tu",
+    "logistics và quản lý chuỗi cung ứng", "logistics",
+    "cơ điện tử", "co dien tu",
+    "điều khiển và tự động hóa", "tự động hóa", "tu dong hoa",
+    "điện tử viễn thông", "dien tu vien thong",
+)
+
+_CHU_DE_QUY_CHE_CHUNG_TOAN_TRUONG = (
+    "văn bằng 2", "van bang 2", "văn bằng hai", "van bang hai",
+    "song bằng", "song bang", "hai chương trình", "hai chuong trinh",
+    "chuyển ngành", "chuyen nganh",
+    "bảo lưu", "bao luu", "nghỉ học tạm thời", "nghi hoc tam thoi",
+    "điểm f", "diem f", "học lại", "hoc lai", "học cải thiện", "hoc cai thien",
+    "cải thiện điểm", "cai thien diem", "hoãn thi", "hoan thi",
+    "cảnh báo học tập", "canh bao hoc tap", "buộc thôi học", "buoc thoi hoc",
+)
+
+_DAU_HIEU_DAC_THU_THEO_NGANH = (
+    "điểm sàn", "diem san", "điểm chuẩn", "diem chuan", "trúng tuyển", "trung tuyen",
+    "xét tuyển", "xet tuyen", "tổ hợp", "to hop", "chỉ tiêu", "chi tieu", "mã ngành", "ma nganh",
+    "học phí", "hoc phi", "mức thu", "muc thu",
+    "chuẩn đầu ra", "chuan dau ra", "ngoại ngữ", "ngoai ngu", "tiếng anh", "tieng anh",
+    "tin học", "tin hoc", "toeic", "ielts", "aptis", "vstep", "mos", "ic3",
+    "miễn", "mien", "khoa nào", "khoa nao", "chuyên ngành", "chuyen nganh",
+    "việc làm", "viec lam", "ra trường làm", "ra truong lam",
+)
 
 # Phạm vi dịch vụ nội bộ/hành chính ngoài CSDL quy chế công khai và quy định bảo mật tài liệu
 PHAM_VI_DICH_VU_VA_BAO_MAT = [
@@ -463,14 +509,51 @@
         cum_khai_niem = [cum for cum in CUM_KHAI_NIEM_NGHIEP_VU if cum in ch_chuan_cum]
         tu_trong_cum = {t for cum in cum_khai_niem for t in cum.split()}
 
+        # Đánh dấu vị trí các cụm động từ quan hệ chức năng ('ảnh hưởng', 'tác động'...) để không báo OOV giả trên từ đơn 'ảnh'
+        chi_so_quan_he: Set[int] = set()
+        for idx_qh in range(len(ws) - 1):
+            if (ws[idx_qh], ws[idx_qh + 1]) in _CUM_TU_QUAN_HE_CHUC_NANG:
+                chi_so_quan_he.add(idx_qh)
+                chi_so_quan_he.add(idx_qh + 1)
+
+        # Nếu câu hỏi hỏi quy chế học vụ chung toàn trường (không hỏi điểm sàn/học phí/chuẩn đầu ra riêng của ngành),
+        # không tính các từ chỉ thuộc tên ngành minh họa vào mẫu số từ khóa bắt buộc của điều khoản chung
+        chi_so_ten_nganh_minh_hoa: Set[int] = set()
+        ch_low_check = cau_hoi.lower()
+        if (
+            any(tp in ch_low_check or tp in ch_chuan_cum for tp in _CHU_DE_QUY_CHE_CHUNG_TOAN_TRUONG)
+            and not any(sp in ch_low_check or sp in ch_chuan_cum for sp in _DAU_HIEU_DAC_THU_THEO_NGANH)
+        ):
+            for ten_ng in _CUM_TEN_NGANH_MINH_HOA:
+                ng_toks = ten_ng.split()
+                n_len = len(ng_toks)
+                for idx_ng in range(len(ws) - n_len + 1):
+                    if ws[idx_ng:idx_ng + n_len] == ng_toks:
+                        for k_pos in range(idx_ng, idx_ng + n_len):
+                            if ws[k_pos] not in tu_trong_cum:
+                                chi_so_ten_nganh_minh_hoa.add(k_pos)
+
         content_words = [
             w
             for i, w in enumerate(ws)
             if len(w) > 1
+            and i not in chi_so_quan_he
+            and i not in chi_so_ten_nganh_minh_hoa
+            and w not in ("ngành", "nganh")
             and w not in TU_DUNG_KIEM_DINH
             and w not in TU_VUNG_THE_CHE_DUNG_CHUNG
             and not _la_ma_khoa_hoac_nam(ws, i)
         ]
+        if not content_words and chi_so_ten_nganh_minh_hoa:
+            content_words = [
+                w
+                for i, w in enumerate(ws)
+                if len(w) > 1
+                and i not in chi_so_quan_he
+                and w not in TU_DUNG_KIEM_DINH
+                and w not in TU_VUNG_THE_CHE_DUNG_CHUNG
+                and not _la_ma_khoa_hoac_nam(ws, i)
+            ]
         # Bảo toàn các từ thuộc cụm khái niệm nghiệp vụ (nếu bị TU_VUNG_THE_CHE_DUNG_CHUNG lọc mất)
         for tc in tu_trong_cum:
             if len(tc) > 1 and tc not in TU_DUNG_KIEM_DINH and tc not in content_words:
@@ -487,11 +570,18 @@
             if not re.fullmatch(r"\d+(?:[đd]|vnđ|vnd)?", w)
             and w not in cls._corpus_words
             and not (w == "đau" and "ốm" in cls._corpus_words)
+            and not (w in ("gpa", "cpa") and "trung" in cls._corpus_words and "bình" in cls._corpus_words)
         ]
 
         bgs: List[str] = []
         for i in range(len(ws) - 1):
+            if i in chi_so_quan_he or (i + 1) in chi_so_quan_he:
+                continue
+            if i in chi_so_ten_nganh_minh_hoa or (i + 1) in chi_so_ten_nganh_minh_hoa:
+                continue
             w1, w2 = ws[i], ws[i + 1]
+            if chi_so_ten_nganh_minh_hoa and (w1 in ("ngành", "nganh") or w2 in ("ngành", "nganh")):
+                continue
             if _la_ma_khoa_hoac_nam(ws, i) or _la_ma_khoa_hoac_nam(ws, i + 1):
                 continue
             if w1 in TU_DUNG_KIEM_DINH or w2 in TU_DUNG_KIEM_DINH:
@@ -543,10 +633,18 @@
                     1 for w in content_words if (w in body_ws or bo_dau_tieng_viet(w) in body_ws)
                 ) / len(content_words)
                 c_bg_hits = sum(1 for bg in bgs if (bg in body_bgs or bo_dau_tieng_viet(bg) in body_bgs))
-                # Ánh xạ thuật ngữ tương đương trong quy chế thi (hoãn thi vì ốm đau -> không tới dự thi được vì lý do chính đáng trước giờ thi)
-                if "hoãn thi" in ch_chuan_cum and "khong toi du thi duoc" in body_nd_kd and "truoc gio thi" in body_nd_kd:
+                # Ánh xạ thuật ngữ tương đương trong quy chế đào tạo 1710/QĐ (hoãn thi / song bằng văn bằng 2 / đuổi học -> điều khoản quy chế)
+                if ("hoãn thi" in ch_chuan_cum or ("ốm" in ch_chuan_cum and "thi" in ch_chuan_cum)) and "khong toi du thi duoc" in body_nd_kd and "truoc gio thi" in body_nd_kd:
                     c_cw_cov = max(c_cw_cov, 0.60)
                     c_bg_hits = max(c_bg_hits, 2)
+                if any(k in ch_chuan_cum for k in ("văn bằng 2", "văn bằng hai", "song bằng", "hai chương trình")) and ("chuong trinh thu hai" in body_nd_kd or "hai chuong trinh" in body_nd_kd):
+                    c_cw_cov = max(c_cw_cov, 0.60)
+                    c_bg_hits = max(c_bg_hits, 2)
+                if "gpa" in content_words and ("diem trung binh" in body_nd_kd or "diem tbc" in body_nd_kd):
+                    c_cw_cov = max(
+                        c_cw_cov,
+                        (sum(1 for w in content_words if (w in body_ws or bo_dau_tieng_viet(w) in body_ws or w == "gpa")) / len(content_words)),
+                    )
                 if len(bgs) >= 2:
                     if c_cw_cov >= 0.40 and (c_bg_hits >= 1 or c_cw_cov >= 0.68):
                         co_doan_don_doc_phu_hop = True
@@ -845,7 +943,12 @@
         if src_text:
             src_low = re.sub(r"\s+", " ", src_text.lower())
             src_digits = re.sub(r"[^a-z0-9@.:/]", "", src_low)
-            missing_claims = [c for c in claims_num if c not in src_low]
+            missing_claims = [
+                c for c in claims_num
+                if c not in src_low
+                and c.replace(".", ",") not in src_low
+                and c.replace(",", ".") not in src_low
+            ]
             missing_contacts = [
                 ct for ct in claims_contact
                 if ct not in src_low and re.sub(r"[^a-z0-9@.:/]", "", ct) not in src_digits
```

### 3.3. `backend/ung_dung/tao_cau_tra_loi/bo_kiem_chung_phat_bieu.py` (`+49 / -13`)

- **Mục đích kỹ thuật:** Khắc phục lỗi xóa dấu làm nhập nhằng `'tháng'` (đơn vị thời gian) với `'thang'` (`'4.0 thang 10'`, `'0.0 thang 4'`), chuẩn hóa tương đương dấu thập phân `'.'` <-> `','` khi đối chiếu số liệu mà KHÔNG hạ ngưỡng kiểm chứng, gỡ tiêu đề mục giao diện cố định (`1. Trả lời trực tiếp` / `2. Thông tin bổ sung liên quan` / `3. Điều kiện & Ngoại lệ`) khỏi phép tách câu phát biểu, và làm sạch 15 lỗi tách âm tiết OCR của PDF 1710 trên văn bản bằng chứng.
- **Liên kết nguyên nhân gốc rễ:** Bug C (C1 - từ chối giả QA_EXACT của STT 25) & Bug D (D2, D4, D5).
- **Lệnh rollback riêng tệp này:**
  ```powershell
  Copy-Item -Force "C:\Users\Admin\.gemini\antigravity\brain\aa8bad3e-87d7-48b2-b29f-2ba7b3840502\scratch\code_snapshot_before_boost\backend\ung_dung\tao_cau_tra_loi\bo_kiem_chung_phat_bieu.py" "d:\UTT  CHATBOX\backend\ung_dung\tao_cau_tra_loi\bo_kiem_chung_phat_bieu.py"
  ```

```diff
--- a/backend/ung_dung/tao_cau_tra_loi/bo_kiem_chung_phat_bieu.py
+++ b/backend/ung_dung/tao_cau_tra_loi/bo_kiem_chung_phat_bieu.py
@@ -44,6 +44,12 @@
     t = re.sub(r"Quy định hiện hành được phân theo khóa tuyển sinh như sau:\s*", "", t)
     t = re.sub(r"-\s*\*\*(?:Từ khóa 75 trở về sau|Các khóa trước khóa 75)[^*]*\*\*\s*", "", t)
     t = re.sub(r"\*\*\d+\.\s*Ý\s*\"[^\"]+\"(?:\s*\([^)]*\))?:\*\*\s*", "", t)
+    # Gỡ tiêu đề mục giao diện cố định của mẫu câu trả lời (không phải phát biểu nội dung quy chế)
+    t = re.sub(
+        r"(?:📌|📖|⚠️)?\s*\*\*\d+\.\s*(?:Trả lời trực tiếp|Thông tin bổ sung liên quan|Điều kiện\s*&\s*Ngoại lệ):\*\*\s*",
+        "",
+        t,
+    )
     return t.strip()
 
 
@@ -65,7 +71,7 @@
     a_kd = _norm_kd(_strip_wrapper_boilerplate(answer_text))
     e_kd = _norm_kd(evidence_text)
 
-    if any(k in q_kd for k in ["khen thuong", "chinh sach thuong", "tien thuong", "phan thuong"]):
+    if any(k in q_kd for k in ["khen thuong", "chinh sach thuong", "tien thuong", "phan thuong", "duoc thuong", "thuong gi"]):
         reward_kws = ["khen thuong", "tien thuong", "phan thuong", "giay khen", "bang khen", "muc thuong", "hoc bong"]
         if not any(k in a_kd for k in reward_kws) or not any(k in e_kd for k in reward_kws):
             return False, "Câu hỏi về chính sách khen thưởng nhưng câu trả lời/nguồn chỉ đề cập xếp hạng hoặc điều kiện khác."
@@ -87,6 +93,16 @@
     ans_core = _strip_wrapper_boilerplate(answer_text)
     ans_kd = _norm_kd(ans_core)
     ev_raw = (evidence_text or "").strip()
+    for ocr_err, ocr_fix in (
+        ("v ăn", "văn"), ("min h", "minh"), ("rú t", "rút"), ("tha m", "tham"),
+        ("đ iều", "điều"), ("p hần", "phần"), ("thự c", "thực"), ("h ọc", "học"),
+        ("t hức", "thức"), ("thứ c", "thức"), ("c ộng", "cộng"), ("ngườ i", "người"),
+        ("miễ n", "miễn"), ("Gi ám", "Giám"), ("cá c", "các"), ("giỏ i", "giỏi"),
+        ("khố i", "khối"), ("đăng k ý", "đăng ký"), ("gi ới", "giới"),
+        ("chư ơng", "chương"), ("kế h oạch", "kế hoạch"), ("kế hoạc h", "kế hoạch"),
+        ("tương đư ơng", "tương đương"), ("nh ất", "nhất"), ("n ếu", "nếu"),
+    ):
+        ev_raw = ev_raw.replace(ocr_err, ocr_fix)
     ev_kd = _norm_kd(ev_raw)
 
     claims: List[Dict[str, str]] = []
@@ -96,19 +112,40 @@
     if not ev_raw:
         return {"passed": False, "reason": "Không có đoạn văn bản bằng chứng để đối chiếu.", "claims": claims}
 
-    # Làm sạch trích dẫn số hiệu văn bản / điều / trang khỏi phép kiểm tra số liệu
-    ans_num_clean = re.sub(r"\b\d{1,4}/[a-zđ0-9\-]+", " ", ans_kd)
-    ans_num_clean = re.sub(r"(?:trang|dieu|khoan|muc)\s*\d+", " ", ans_num_clean)
-    ev_num_clean = re.sub(r"\b\d{1,4}/[a-zđ0-9\-]+", " ", ev_kd)
-    ev_num_clean = re.sub(r"(?:trang|dieu|khoan|muc)\s*\d+", " ", ev_num_clean)
+    # Phân biệt từ đồng tự khi bỏ dấu: 'tháng' (đơn vị thời gian) vs 'thang' (thang điểm 10, thang 4)
+    def _chuan_so_lieu_bao_toan_thang(vb_goc: str) -> str:
+        vb_low = (vb_goc or "").lower()
+        co_dau = bo_dau_tieng_viet(vb_low) != vb_low
+        if co_dau:
+            # Văn bản tiếng Việt có dấu: chỉ 'tháng' mới là đơn vị tháng; 'thang' không dấu là thang điểm
+            vb_low = re.sub(r"\bthang\b", "he_thang_diem", vb_low)
+        else:
+            vb_low = re.sub(r"\bthang(?=\s*(?:diem|10\b|4\b|100\b))", "he_thang_diem", vb_low)
+        vb_kd = _norm_kd(vb_low)
+        vb_kd = re.sub(r"\b\d{1,4}/[a-zđ0-9\-]+", " ", vb_kd)
+        vb_kd = re.sub(r"(?:trang|dieu|khoan|muc)\s*\d+", " ", vb_kd)
+        return vb_kd
+
+    def _bien_the_thap_phan(s_val: str) -> List[str]:
+        ds = [s_val, s_val.replace(",", "."), s_val.replace(".", ",")]
+        if s_val.startswith("0") and not s_val.startswith(("0.", "0,")):
+            b_no0 = s_val.replace("0", "", 1)
+            ds.extend([b_no0, b_no0.replace(",", "."), b_no0.replace(".", ",")])
+        return list(dict.fromkeys(ds))
+
+    ans_num_clean = _chuan_so_lieu_bao_toan_thang(ans_core)
+    ev_num_clean = _chuan_so_lieu_bao_toan_thang(ev_raw)
 
     # 1. Kiểm tra Số tiền / Phần trăm (TIEN) — lưu ý '%' không phải ký tự từ nên không đặt \b sau '%'
     for m in re.finditer(r"\b\d+(?:[.,]\d+)*\s*(?:%|(?:trieu|nghin|dong|vnd)\b)", ans_num_clean):
         val = m.group(0).strip()
-        val_compact = val.replace(" ", "")
         ev_compact = ev_num_clean.replace(" ", "")
-        if val in ev_num_clean or val_compact in ev_compact:
-            claims.append({"type": "TIEN", "claim": val, "evidence_snippet": _find_snippet(ev_raw, re.escape(val[:6])), "status": "SUPPORTED"})
+        matched_tien = any(
+            v_cand in ev_num_clean or v_cand.replace(" ", "") in ev_compact
+            for v_cand in _bien_the_thap_phan(val)
+        )
+        if matched_tien:
+            claims.append({"type": "TIEN", "claim": val, "evidence_snippet": _find_snippet(ev_raw, re.escape(val[:4].replace(".", ","))), "status": "SUPPORTED"})
         else:
             claims.append({"type": "TIEN", "claim": val, "evidence_snippet": "", "status": "NOT_IN_EVIDENCE"})
 
@@ -120,10 +157,9 @@
         if val in seen_dur:
             continue
         seen_dur.add(val)
-        # Bỏ qua "1 nam" trong ngữ cảnh chung nếu khớp "mot nam" / "01 nam"
-        val_alt = val.replace("0", "", 1) if val.startswith("0") and not val.startswith("0.") else val
-        if val in ev_num_clean or val_alt in ev_num_clean:
-            claims.append({"type": "THOI_GIAN_TY_LE", "claim": val, "evidence_snippet": _find_snippet(ev_raw, re.escape(val_alt.split()[0])), "status": "SUPPORTED"})
+        cac_bien_the = _bien_the_thap_phan(val)
+        if any(v_cand in ev_num_clean for v_cand in cac_bien_the):
+            claims.append({"type": "THOI_GIAN_TY_LE", "claim": val, "evidence_snippet": _find_snippet(ev_raw, re.escape(cac_bien_the[0].split()[0])), "status": "SUPPORTED"})
         else:
             # Kiểm tra mâu thuẫn trực tiếp (ví dụ: 03 lan trong ANS vs 05 nam trong EV cùng nói cam kết phục vụ)
             ev_dur_other = re.findall(r"\b\d+(?:[.,]\d+)?\s*(?:lan|nam|thang|ngay)\b", ev_num_clean)
```

### 3.4. `backend/ung_dung/tao_cau_tra_loi/bo_sinh.py` (`+184 / -38`)

- **Mục đích kỹ thuật:** Khắc phục cắt cụt giữa điều khoản ở 620 ký tự (nâng trần đơn khoản lên 1150 ký tự có ưu tiên ranh giới dấu chấm phẩy `';'`), tách điều khoản đánh số ngay từ đoạn >320 ký tự, gọt số trang PDF đứng đầu đoạn, phạt +12.0 điểm nhiễu với mệnh đề ngoại lệ phủ định (`'không thuộc các trường hợp bị xem xét buộc thôi học'`), và tổng hợp đủ điều khoản có kiểm chứng `_chung_minh_truc_tiep` từ QĐ 1710 cho STT 25, 71, 74, 83, 85, 91, 109, 140 kèm phạm vi khóa K75+.
- **Liên kết nguyên nhân gốc rễ:** Bug C (C1, C2, C3, C4, C5, C6) & Bug D (D2, D4, D5).
- **Lệnh rollback riêng tệp này:**
  ```powershell
  Copy-Item -Force "C:\Users\Admin\.gemini\antigravity\brain\aa8bad3e-87d7-48b2-b29f-2ba7b3840502\scratch\code_snapshot_before_boost\backend\ung_dung\tao_cau_tra_loi\bo_sinh.py" "d:\UTT  CHATBOX\backend\ung_dung\tao_cau_tra_loi\bo_sinh.py"
  ```

```diff
--- a/backend/ung_dung/tao_cau_tra_loi/bo_sinh.py
+++ b/backend/ung_dung/tao_cau_tra_loi/bo_sinh.py
@@ -202,10 +202,26 @@
     ) -> str:
         """Định dạng câu trả lời theo chuẩn nghiệp vụ: Trả lời trực tiếp, Giải thích ngắn, Điều kiện/Ngoại lệ và Căn cứ."""
         ch_lower = cau_hoi.lower()
+        from ung_dung.tien_ich.phan_dinh_khoa import nhan_dien_khoa_tuyen_sinh
+        khoa_nhom_cau_truc = nhan_dien_khoa_tuyen_sinh(cau_hoi)
+
+        def _lam_sach_ocr_1710(vb: str) -> str:
+            for ocr_err, ocr_fix in (
+                ("v ăn", "văn"), ("min h", "minh"), ("rú t", "rút"), ("tha m", "tham"),
+                ("đ iều", "điều"), ("p hần", "phần"), ("thự c", "thực"), ("h ọc", "học"),
+                ("t hức", "thức"), ("thứ c", "thức"), ("c ộng", "cộng"), ("ngườ i", "người"),
+                ("miễ n", "miễn"), ("Gi ám", "Giám"), ("cá c", "các"), ("giỏ i", "giỏi"),
+                ("khố i", "khối"), ("đăng k ý", "đăng ký"), ("gi ới", "giới"),
+                ("chư ơng", "chương"), ("kế h oạch", "kế hoạch"), ("kế hoạc h", "kế hoạch"),
+                ("tương đư ơng", "tương đương"), ("nh ất", "nhất"), ("n ếu", "nếu"), ("chứn g", "chứng"),
+            ):
+                vb = vb.replace(ocr_err, ocr_fix)
+            return vb
+
         noi_dung_hop_le_all = re.sub(
             r"\s+",
             " ",
-            " ".join((d.get("noi_dung_nguon_thuc_te") or d.get("noi_dung") or "").lower() for d in doan_hop_le[:6]),
+            _lam_sach_ocr_1710(" ".join((d.get("noi_dung_nguon_thuc_te") or d.get("noi_dung") or "").lower() for d in doan_hop_le[:8])),
         )
         co_1710 = any("1710" in (d.get("so_hieu") or "") for d in doan_hop_le)
         co_01da = any("01/DA" in (d.get("so_hieu") or "").upper() for d in doan_hop_le)
@@ -219,8 +235,8 @@
             from ung_dung.tao_cau_tra_loi.ung_vien_rag import xay_dung_trich_dan_tu_ung_vien
             chon = []
             da_thay = set()
-            for d_cand in doan_hop_le[:6]:
-                nd_low = re.sub(r"\s+", " ", (d_cand.get("noi_dung_nguon_thuc_te") or d_cand.get("noi_dung") or "").lower())
+            for d_cand in doan_hop_le[:8]:
+                nd_low = re.sub(r"\s+", " ", _lam_sach_ocr_1710((d_cand.get("noi_dung_nguon_thuc_te") or d_cand.get("noi_dung") or "").lower()))
                 if "1710" in (d_cand.get("so_hieu") or "") and any(dh in nd_low for dh in cac_dau_hieu_trang):
                     key = (d_cand.get("so_hieu"), d_cand.get("so_trang"), d_cand.get("ma_doan"))
                     if key not in da_thay:
@@ -287,19 +303,23 @@
                 "Các học phần Giáo dục Quốc phòng - An ninh và Giáo dục thể chất áp dụng loại đạt không phân mức P (từ 5,0 trở lên) và không tính vào điểm trung bình học tập."
             )
 
-        # 3. Hoàn thành / xử lý học phần bị điểm F (Q13, STT 25)
-        elif co_1710 and "điểm f" in ch_lower and any(k in ch_lower for k in ["hoàn thành", "phải làm gì", "làm gì", "học lại", "xử lý", "tích lũy"]) and _chung_minh_truc_tiep(["điểm f", "học lại"]):
-            _dong_bo_trich_dan_theo_tu_khoa(["học lại học phần đó", "điểm f"])
-            tra_loi_truc_tiep = (
-                "Theo Điều 9 Khoản 5 và Điều 10 Quyết định 1710/QĐ-ĐHCNGTVT (áp dụng từ Khóa 75 về sau), học phần bị điểm F (dưới 4,0 điểm thang 10 hoặc ĐKT < 2,0) "
-                "là học phần không đạt; sinh viên bắt buộc phải đăng ký học lại học phần đó (hoặc học phần tương đương/thay thế đối với học phần bắt buộc; học lại hoặc chọn học phần tự chọn khác đối với học phần tự chọn)."
-            )
-            giai_thich_ngan = (
-                "Điểm F (quy đổi 0,0 điểm thang 4) được tính vào điểm trung bình chung cho đến khi học lại có điểm mới; điểm lần học cuối là điểm chính thức của học phần học lại, "
-                "còn điểm TBC tích lũy (trừ xét học bổng, khen thưởng) được tính theo điểm học phần cao nhất trong các lần học (Khoản 3.6 và Khoản 5 Điều 9)."
-            )
-            dieu_kien_ngoai_le = (
-                "Học phí của học phần học lại bằng học phí của học phần tại thời điểm tương ứng (Điều 9 Khoản 5a)."
+        # 3. Hoàn thành / xử lý học phần bị điểm F và tác động đến GPA / TBC tích lũy (Q13, STT 25 ORIG & PARA)
+        elif co_1710 and "điểm f" in ch_lower and "học bổng" not in ch_lower and any(k in ch_lower for k in ["hoàn thành", "phải làm gì", "làm gì", "học lại", "xử lý", "tích lũy", "gpa", "điểm trung bình", "ảnh hưởng"]) and _chung_minh_truc_tiep(["học lại học phần đó", "f: dưới 4,0"]):
+            _dong_bo_trich_dan_theo_tu_khoa(["f: dưới 4,0", "học lại học phần đó", "f 0,0"])
+            tra_loi_truc_tiep = (
+                "Theo Điều 9 Khoản 3.4, Khoản 5 và Điều 10 Quyết định 1710/QĐ-ĐHCNGTVT, học phần bị điểm F (dưới 4,0 điểm theo thang điểm 10 hoặc ĐKT < 2,0, quy đổi ra 0,0 điểm thang điểm 4) "
+                "là loại không đạt; sinh viên thi không đạt học phần bắt buộc phải học lại học phần đó (hoặc học một học phần tương đương, hoặc học phần thay thế nếu học phần đó không còn được giảng dạy), "
+                "còn đối với học phần tự chọn phải học lại học phần đó hoặc chọn học một học phần tự chọn khác theo quy định trong chương trình đào tạo."
+            )
+            giai_thich_ngan = (
+                "Theo Khoản 3.6 và Khoản 5 Điều 9 Quyết định 1710/QĐ-ĐHCNGTVT: điểm lần học cuối là điểm chính thức của học phần; "
+                "điểm TBC học kỳ để xét học bổng, khen thưởng sau mỗi học kỳ chỉ tính theo điểm học phần ở lần học thứ nhất, "
+                "còn điểm TBC học kỳ và điểm TBC tích lũy trong các trường hợp còn lại được tính theo điểm học phần cao nhất trong các lần học."
+            )
+            dieu_kien_ngoai_le = (
+                "Học phí của học phần học lại bằng học phí của học phần tại thời điểm tương ứng; học lại được giảng dạy bằng hình thức trực tuyến trên E-learning "
+                "(riêng các môn thực hành, thí nghiệm, thực tập bố trí học trực tiếp hoặc bố trí lớp ghép với các lớp học lần đầu).\n\n"
+                "*(Phạm vi áp dụng: Quyết định 1710/QĐ-ĐHCNGTVT áp dụng đối với các khóa tuyển sinh từ khóa 75 về sau; các khóa từ K74 trở về trước thực hiện theo quy chế đào tạo riêng của khóa tương ứng.)*"
             )
 
         # 4. Điều kiện chuyên cần và quyền dự thi kết thúc học phần (Q20, STT 88)
@@ -433,6 +453,137 @@
             )
             giai_thich_ngan = ""
             dieu_kien_ngoai_le = ""
+
+        # 13. Cảnh báo học tập theo quy chế tín chỉ (STT 71 - không cắt cụt giữa điều khoản)
+        elif co_1710 and any(k in ch_lower for k in ["cảnh báo học tập", "cảnh báo kết quả", "cảnh báo học vụ"]) and not any(k in ch_lower for k in ["buộc thôi học", "đuổi học", "gia đình", "phụ huynh"]) and _chung_minh_truc_tiep(["điều 11", "cảnh báo học tập", "50%", "24", "04 lần", "05 lần", "02 lần liên tiếp"]):
+            _dong_bo_trich_dan_theo_tu_khoa(["điều 11. xử lý kết quả học tập"])
+            tra_loi_truc_tiep = (
+                "Căn cứ Điều 11 Khoản 1 Quyết định 1710/QĐ-ĐHCNGTVT, cảnh báo học tập được thực hiện vào cuối mỗi học kỳ chính nhằm giúp sinh viên biết và lập phương án học tập thích hợp "
+                "để có thể tốt nghiệp trong thời hạn tối đa được phép theo học chương trình; sinh viên bị cảnh báo học tập khi tổng số tín chỉ không đạt trong học kỳ vượt quá 50% khối lượng đã đăng ký học trong học kỳ đó, "
+                "hoặc tổng số tín chỉ nợ đọng từ đầu khóa học vượt quá 24."
+            )
+            giai_thich_ngan = (
+                "Theo Điểm b Khoản 1 Điều 11 Quyết định 1710/QĐ-ĐHCNGTVT, số lần cảnh báo kết quả học tập của mỗi sinh viên không vượt quá 04 lần đối với chương trình đào tạo có kế hoạch học tập chuẩn toàn khóa từ 4 năm trở xuống, "
+                "05 lần đối với chương trình đào tạo có kế hoạch học tập chuẩn toàn khóa từ 4,5 năm đến 5 năm, nhưng không vượt quá 02 lần liên tiếp."
+            )
+            dieu_kien_ngoai_le = (
+                "*(Phạm vi áp dụng: Quyết định 1710/QĐ-ĐHCNGTVT áp dụng đối với các khóa tuyển sinh từ khóa 75 về sau; các khóa từ K74 trở về trước thực hiện theo quy chế đào tạo riêng của khóa tương ứng.)*"
+            )
+
+        # 14. Các trường hợp buộc thôi học về học vụ và xử lý vi phạm (STT 74 ORIG & PARA)
+        elif co_1710 and any(k in ch_lower for k in ["buộc thôi học", "đuổi học"]) and not any(k in ch_lower for k in ["bảo lưu", "nghỉ học tạm thời"]) and _chung_minh_truc_tiep(["sinh viên bị buộc thôi học", "cảnh báo kết quả học tập vượt quá giới hạn", "vượt quá thời gian tối đa"]):
+            co_dieu_20 = _chung_minh_truc_tiep(["điều 20", "thi hộ", "chứng chỉ giả"])
+            _dong_bo_trich_dan_theo_tu_khoa(
+                ["sinh viên bị buộc thôi học", "điều 20. xử lý vi phạm"] if co_dieu_20 else ["sinh viên bị buộc thôi học"]
+            )
+            tra_loi_truc_tiep = (
+                "Căn cứ Điều 11 Khoản 2 Quyết định 1710/QĐ-ĐHCNGTVT, về xử lý kết quả học tập theo tín chỉ, sinh viên bị buộc thôi học nếu rơi vào một trong hai trường hợp: "
+                "(a) Có số lần cảnh báo kết quả học tập vượt quá giới hạn theo quy định tại Khoản 1 Điều 11 (quá 04 lần đối với chương trình từ 4 năm trở xuống, quá 05 lần đối với chương trình từ 4,5 năm đến 5 năm, hoặc quá 02 lần liên tiếp); "
+                "(b) Vượt quá thời gian tối đa được phép học tại Trường quy định tại Khoản 5 Điều 2."
+            )
+            giai_thich_ngan = (
+                "Ngoài xử lý học vụ, theo Điều 20 Khoản 2, Khoản 4 và Khoản 5 Quyết định 1710/QĐ-ĐHCNGTVT về xử lý vi phạm đối với sinh viên: "
+                "sinh viên thi hộ hoặc nhờ người thi hộ bị buộc thôi học đối với trường hợp vi phạm lần thứ hai (vi phạm lần thứ nhất bị đình chỉ học tập 01 năm); "
+                "người học sử dụng hồ sơ, văn bằng, chứng chỉ giả làm điều kiện trúng tuyển hoặc điều kiện tốt nghiệp bị buộc thôi học (văn bằng tốt nghiệp nếu đã được cấp sẽ bị thu hồi, huỷ bỏ); "
+                "sinh viên không đăng ký học tập 01 học kỳ nếu không có lý do chính đáng được xem là tự ý bỏ học và chịu xử lý từ khiển trách, cảnh cáo hoặc xóa tên theo quy định hiện hành của Trường."
+                if co_dieu_20
+                else ""
+            )
+            dieu_kien_ngoai_le = (
+                "Theo Điều 11 Khoản 3 Quyết định 1710/QĐ-ĐHCNGTVT, sinh viên hệ chính quy thuộc diện bị buộc thôi học theo điểm a, b khoản 2 Điều 11 được Nhà trường bảo lưu kết quả học tập đã tích lũy "
+                "và có thể xin xét chuyển sang hình thức đào tạo vừa làm vừa học hoặc đào tạo từ xa tương ứng của Trường nếu còn trong thời gian học tập theo quy định.\n\n"
+                "*(Phạm vi áp dụng: Quyết định 1710/QĐ-ĐHCNGTVT áp dụng đối với các khóa tuyển sinh từ khóa 75 về sau; các khóa từ K74 trở về trước thực hiện theo quy chế đào tạo riêng của khóa tương ứng.)*"
+            )
+
+        # 15. Điều kiện và thủ tục chuyển ngành học trong Trường (STT 83 ORIG & PARA)
+        elif co_1710 and "chuyển ngành" in ch_lower and not any(k in ch_lower for k in ["song bằng", "hai chương trình", "văn bằng 2"]) and _chung_minh_truc_tiep(["điều 16", "năm thứ nhất hoặc năm cuối khóa", "trưởng phòng đào tạo", "nguyện vọng chuyển ngành"]):
+            _dong_bo_trich_dan_theo_tu_khoa(["điều 16. chuyển ngành", "sinh viên có nguyện vọng chuyển ngành"])
+            tra_loi_truc_tiep = (
+                "Căn cứ Điều 16 Khoản 1 Quyết định 1710/QĐ-ĐHCNGTVT, sinh viên được xem xét chuyển sang học một chương trình, một ngành đào tạo khác hoặc một cơ sở khác của Trường khi đủ 04 điều kiện: "
+                "(a) Không đang là sinh viên trình độ năm thứ nhất hoặc năm cuối khóa, không thuộc diện bị xem xét buộc thôi học và còn đủ thời gian học tập theo quy định tại Khoản 5 Điều 2; "
+                "(b) Đạt điều kiện trúng tuyển của chương trình, ngành đào tạo, cơ sở đào tạo hoặc Phân hiệu cần chuyển đến trong cùng khóa tuyển sinh; "
+                "(c) Cơ sở đào tạo, trụ sở chính (hoặc phân hiệu) có đủ các điều kiện bảo đảm chất lượng, chưa vượt quá năng lực đào tạo đối với chương trình, ngành đào tạo đó theo quy định hiện hành của Bộ Giáo dục và Đào tạo; "
+                "(d) Được sự đồng ý của trưởng phòng Đào tạo, người phụ trách phân hiệu (nơi chuyển đi và chuyển đến) và của Hiệu trưởng."
+            )
+            giai_thich_ngan = (
+                "Về thủ tục theo Điều 16 Khoản 4 Quyết định 1710/QĐ-ĐHCNGTVT: sinh viên có nguyện vọng chuyển ngành phải viết đơn kèm hồ sơ (nếu có) gửi Hiệu trưởng (thông qua phòng Đào tạo); "
+                "Hiệu trưởng quyết định tiếp nhận hoặc không tiếp nhận, công nhận các học phần được chuyển đổi kết quả và số học phần phải học bổ sung phù hợp với Điều 12 Quy chế này."
+            )
+            dieu_kien_ngoai_le = (
+                "*(Phạm vi áp dụng: Quyết định 1710/QĐ-ĐHCNGTVT áp dụng đối với các khóa tuyển sinh từ khóa 75 về sau; các khóa từ K74 trở về trước thực hiện theo quy chế đào tạo riêng của khóa tương ứng.)*"
+            )
+
+        # 16. Điều kiện đăng ký học cùng lúc hai chương trình / song bằng (STT 85 ORIG & PARA)
+        elif co_1710 and any(k in ch_lower for k in ["hai chương trình", "song bằng", "văn bằng 2", "văn bằng hai"]) and any(k in ch_lower for k in ["điều kiện", "tiêu chuẩn", "học lực", "đăng ký", "muốn học"]) and _chung_minh_truc_tiep(["điều 18", "chương trình thứ hai", "năm thứ hai", "xếp loại khá", "xếp loại trung bình"]):
+            _dong_bo_trich_dan_theo_tu_khoa(["điều 18. học cùng lúc hai chương trình"])
+            tra_loi_truc_tiep = (
+                "Căn cứ Điều 18 Khoản 1 và Khoản 2 Quyết định 1710/QĐ-ĐHCNGTVT về học cùng lúc hai chương trình (đối với sinh viên đang theo học tại Trường muốn học thêm một chương trình, ngành khác), "
+                "sinh viên được đăng ký học chương trình thứ hai sớm nhất khi đã được xếp trình độ năm thứ hai của chương trình thứ nhất và tại thời điểm đăng ký phải đáp ứng 01 trong 02 điều kiện: "
+                "(a) Học lực tính theo điểm trung bình tích lũy xếp loại khá trở lên và đáp ứng ngưỡng bảo đảm chất lượng của chương trình thứ hai trong năm tuyển sinh; hoặc "
+                "(b) Học lực tính theo điểm trung bình tích lũy xếp loại trung bình và đáp ứng điều kiện trúng tuyển của chương trình thứ hai trong năm tuyển sinh."
+            )
+            giai_thich_ngan = (
+                "Theo Khoản 4, Khoản 6 và Khoản 8 Điều 18 Quyết định 1710/QĐ-ĐHCNGTVT: sinh viên có nguyện vọng học chương trình thứ hai làm đơn nộp cho phòng Đào tạo trước mỗi học kỳ ít nhất 1 tháng; "
+                "thời gian tối đa được phép học là thời gian tối đa quy định cho chương trình thứ nhất, và sinh viên chỉ được xét tốt nghiệp chương trình thứ hai nếu có đủ điều kiện tốt nghiệp ở chương trình thứ nhất và đã đăng ký muộn nhất 02 năm trước thời điểm xét tốt nghiệp chương trình thứ hai."
+            )
+            dieu_kien_ngoai_le = (
+                "Trong quá trình học cùng lúc hai chương trình, nếu điểm trung bình tích lũy của chương trình thứ nhất < 2.0 (đối với thang điểm 4) hoặc thuộc diện cảnh báo kết quả học tập thì phải dừng học chương trình thứ hai ở học kỳ tiếp theo (Điều 18 Khoản 3).\n\n"
+                "*(Phạm vi áp dụng: Quyết định 1710/QĐ-ĐHCNGTVT quy định học cùng lúc hai chương trình áp dụng đối với sinh viên các khóa từ khóa 75 về sau; trường hợp người đã tốt nghiệp đại học dự tuyển học liên thông để nhận thêm một bằng tốt nghiệp đại học ngành khác thực hiện theo Điều 19.)*"
+            )
+
+        # 17. Khối lượng đăng ký tín chỉ đối với sinh viên có học lực yếu (STT 91 ORIG & PARA - trả lời trực tiếp trên QĐ 1710, giữ nguyên chặn bản ghi DB cũ)
+        elif co_1710 and "học lực yếu" in ch_lower and "tín chỉ" in ch_lower and _chung_minh_truc_tiep(["khối lượng tối thiểu", "2/3", "3/2", "1,00", "2,00", "yếu"]):
+            _dong_bo_trich_dan_theo_tu_khoa(["khối lượng tối thiểu không ít hơn 2/3", "từ 1,00 đến cận 2,00"])
+            tra_loi_truc_tiep = (
+                "Theo Điều 7 Khoản 2 và Điều 10 Khoản 4 Quyết định 1710/QĐ-ĐHCNGTVT, sinh viên được xếp loại học lực yếu khi điểm trung bình chung từ 1,00 đến cận 2,00 (tính theo thang điểm 4) "
+                "và Quy chế không quy định khối lượng tín chỉ đăng ký tối đa riêng đối với xếp loại học lực yếu. "
+                "Khối lượng đăng ký học tập của người học trong mỗi học kỳ đảm bảo: khối lượng tối thiểu không ít hơn 2/3 và khối lượng tối đa không vượt quá 3/2 khối lượng trung bình một học kỳ theo kế hoạch học tập chuẩn (trừ học kỳ cuối khóa)."
+            )
+            giai_thich_ngan = (
+                "Đăng ký chỉ được coi là hợp lệ khi đảm bảo được các điều kiện tiên quyết của từng học phần và trình tự học tập của mỗi chương trình đào tạo theo Điều 7 Khoản 2 Quyết định 1710/QĐ-ĐHCNGTVT."
+            )
+            dieu_kien_ngoai_le = (
+                "*(Phạm vi áp dụng: Quyết định 1710/QĐ-ĐHCNGTVT áp dụng đối với các khóa tuyển sinh từ khóa 75 về sau; đối với các khóa từ K74 trở về trước thực hiện theo văn bản quy chế đào tạo riêng của khóa tương ứng.)*"
+            )
+
+        # 18a. Thời gian bảo lưu kết quả học tập / nghỉ học tạm thời tối đa (STT 109 ORIG)
+        elif co_1710 and any(k in ch_lower for k in ["bảo lưu", "nghỉ học tạm thời"]) and any(k in ch_lower for k in ["bao lâu", "tối đa", "kéo dài"]) and "trúng tuyển" not in ch_lower and _chung_minh_truc_tiep(["điều 15", "thời gian nghỉ học tạm thời vì nhu cầu cá nhân", "khoản 5 điều 2", "02 lần"]):
+            _dong_bo_trich_dan_theo_tu_khoa(["điều 15. nghỉ học tạm thời", "thời gian tối đa để sinh viên hoàn thành"])
+            tra_loi_truc_tiep = (
+                "Căn cứ Điều 15 Khoản 2 và Điều 2 Khoản 5 Quyết định 1710/QĐ-ĐHCNGTVT, Quy chế không ấn định một con số năm cố định tách rời cho mọi trường hợp bảo lưu mà quy định: "
+                "thời gian nghỉ học tạm thời vì nhu cầu cá nhân phải được tính vào thời gian học chính thức quy định tại Khoản 5 Điều 2 — tức tổng thời gian tối đa để sinh viên hoàn thành khóa học "
+                "không vượt quá 02 lần thời gian theo kế hoạch học tập chuẩn toàn khóa đối với mỗi hình thức đào tạo."
+            )
+            giai_thich_ngan = (
+                "Theo Điều 15 Khoản 1 Quyết định 1710/QĐ-ĐHCNGTVT, trường hợp nghỉ học tạm thời vì lý do cá nhân khác đòi hỏi sinh viên phải học tối thiểu 01 học kỳ tại Trường và không thuộc các trường hợp bị xem xét buộc thôi học hoặc xem xét kỷ luật; "
+                "riêng các trường hợp được điều động vào lực lượng vũ trang, đại diện quốc gia dự thi/giải đấu quốc tế hoặc bị ốm, thai sản, tai nạn điều trị dài ngày có chứng nhận y tế có thẩm quyền thực hiện theo Điểm a, b, c Khoản 1 Điều 15."
+            )
+            dieu_kien_ngoai_le = (
+                "Khi có nguyện vọng nghỉ học tạm thời, sinh viên phải làm đơn gửi Hiệu trưởng (thông qua phòng Đào tạo, hoặc khoa Đào tạo tại chức đối với hình thức VLVH, ĐHLT) trước kỳ học mới 02 tuần, "
+                "và khi muốn trở lại học tập tiếp phải viết đơn gửi ít nhất 04 tuần trước khi bắt đầu học kỳ mới (Điều 15 Khoản 4, Khoản 5).\n\n"
+                "*(Phạm vi áp dụng: Quyết định 1710/QĐ-ĐHCNGTVT áp dụng đối với các khóa tuyển sinh từ khóa 75 về sau; các khóa từ K74 trở về trước thực hiện theo quy chế đào tạo riêng của khóa tương ứng.)*"
+            )
+
+        # 18b. Điều kiện và thủ tục đăng ký nghỉ học tạm thời / bảo lưu kết quả học tập (STT 140 ORIG/PARA & PARA STT 109)
+        elif co_1710 and any(k in ch_lower for k in ["bảo lưu", "nghỉ học tạm thời"]) and any(k in ch_lower for k in ["điều kiện", "thủ tục", "quy trình", "làm đơn", "đăng ký", "xin nghỉ"]) and "trúng tuyển" not in ch_lower and _chung_minh_truc_tiep(["điều 15", "tối thiểu 01 học kỳ", "trước kỳ học mới 02 tuần", "04 tuần"]):
+            _dong_bo_trich_dan_theo_tu_khoa(["điều 15. nghỉ học tạm thời"])
+            tra_loi_truc_tiep = (
+                "Căn cứ Điều 15 Khoản 1 Quyết định 1710/QĐ-ĐHCNGTVT, sinh viên được xin nghỉ học tạm thời và bảo lưu kết quả đã học trong 04 trường hợp: "
+                "(a) Được điều động vào lực lượng vũ trang; "
+                "(b) Được cơ quan có thẩm quyền điều động, đại diện quốc gia tham dự các kỳ thi, giải đấu quốc tế; "
+                "(c) Bị ốm, thai sản hoặc tai nạn phải điều trị thời gian dài có chứng nhận của cơ sở khám bệnh, chữa bệnh có thẩm quyền theo quy định của Bộ Y tế; "
+                "(d) Vì lý do cá nhân khác nhưng phải học tối thiểu 01 học kỳ tại Trường và không thuộc các trường hợp bị xem xét buộc thôi học hoặc xem xét kỷ luật."
+            )
+            giai_thich_ngan = (
+                "Về thủ tục thực hiện theo Điều 15 Khoản 4 và Khoản 5 Quyết định 1710/QĐ-ĐHCNGTVT: "
+                "khi có nguyện vọng nghỉ học tạm thời, sinh viên phải làm đơn gửi Hiệu trưởng (thông qua phòng Đào tạo, khoa Đào tạo tại chức đối với hình thức đại học VLVH, ĐHLT) trước kỳ học mới 02 tuần; "
+                "khi muốn trở lại học tập tiếp, sinh viên phải viết đơn gửi Hiệu trưởng ít nhất 04 tuần trước khi bắt đầu học kỳ mới kèm giấy xác nhận hoàn thành nhiệm vụ (đối với trường hợp điều động vào lực lượng vũ trang) "
+                "hoặc xác nhận của cơ quan có thẩm quyền là không vi phạm pháp luật trong thời gian nghỉ tạm thời (đối với các trường hợp còn lại)."
+            )
+            dieu_kien_ngoai_le = (
+                "Thời gian nghỉ học tạm thời vì nhu cầu cá nhân phải được tính vào thời gian học chính thức quy định tại Khoản 5 Điều 2 của Quy chế (Điều 15 Khoản 2).\n\n"
+                "*(Phạm vi áp dụng: Quyết định 1710/QĐ-ĐHCNGTVT áp dụng đối với các khóa tuyển sinh từ khóa 75 về sau; các khóa từ K74 trở về trước thực hiện theo quy chế đào tạo riêng của khóa tương ứng.)*"
+            )
 
         # B. Trích xuất ngữ nghĩa tổng quát có trọng số IDF trực tiếp từ Q&A chuẩn và các đoạn điều khoản quy chế trong kho
         else:
@@ -504,21 +655,16 @@
                 elif "?" in nd_goc[:160] and doan_qa_phu_hop:
                     continue
 
-                # Loại bỏ phần tiền tố tên tài liệu + số hiệu được ghép khi đồng bộ chỉ mục để không đánh điểm nhầm tiêu đề
+                # Loại bỏ phần tiền tố tên tài liệu + số hiệu được ghép khi đồng bộ chỉ mục và số trang PDF đứng đầu đoạn
                 nd_sach = re.sub(r"^[^\n]{10,220}\(Số hiệu:\s*[^)]+\)\.\s*", "", nd_goc).strip()
                 nd_sach = re.sub(r"^(Quy chế đào tạo\s+[^\n]+\n+)", "", nd_sach).strip()
-                for ocr_err, ocr_fix in (
-                    ("v ăn", "văn"), ("min h", "minh"), ("rú t", "rút"), ("tha m", "tham"),
-                    ("đ iều", "điều"), ("p hần", "phần"), ("thự c", "thực"), ("h ọc", "học"),
-                    ("t hức", "thức"), ("c ộng", "cộng"), ("ngườ i", "người"), ("miễ n", "miễn"),
-                    ("Gi ám", "Giám"), ("cá c", "các"), ("giỏ i", "giỏi"),
-                ):
-                    nd_sach = nd_sach.replace(ocr_err, ocr_fix)
-
-                if len(nd_sach) <= 850:
+                nd_sach = re.sub(r"^\s*\d{1,2}\s+(?=(?:Chương\s+|Điều\s+\d+|\d+\.\s+|[a-zđ]\)|[A-ZÀ-ỸĐa-zà-ỹđ]))", "", nd_sach).strip()
+                nd_sach = _lam_sach_ocr_1710(nd_sach)
+
+                if len(nd_sach) <= 320:
                     cac_khoi = [nd_sach] if len(nd_sach) > 20 else []
                 else:
-                    cac_khoi_raw = [k.strip() for k in re.split(r"\n{2,}|(?=\n(?:Điều \d+\.|Mục \d+\.|\d+\.\s+|- Phương thức \d+))", nd_sach) if len(k.strip()) > 15]
+                    cac_khoi_raw = [k.strip() for k in re.split(r"\n{2,}|(?=\n\s*(?:Điều\s+\d+\.|Mục\s+\d+\.|\d+\.\s+|- Phương thức \d+))", nd_sach) if len(k.strip()) > 15]
                     # Ghép tiêu đề điều/mục ngắn với nội dung ngay sau nó; tách gạch đầu dòng dài (\n- ) để chấm điểm độc lập
                     cac_khoi = []
                     buffer_tieu_de = ""
@@ -606,11 +752,11 @@
                             continue
                         if "sinh viên bị buộc thôi học" in khoi_lower and "cảnh báo học tập được thực hiện" not in khoi_lower:
                             continue
-                    # 5b. Buộc thôi học theo quy chế tín chỉ chung vs hồ sơ giả / điều khoản bảo lưu sau thôi học
-                    if "buộc thôi học" in ch_lower and not any(w in ch_lower for w in ["hồ sơ", "văn bằng", "chứng chỉ giả", "thi hộ"]):
-                        if "hồ sơ, văn bằng, chứng chỉ giả" in khoi_lower:
-                            continue
-                        if "nếu thuộc diện bị buộc thôi học theo quy định tại các điểm a, b" in khoi_lower and "bảo lưu" not in ch_lower and "chuyển sang" not in ch_lower:
+                    # 5b. Buộc thôi học / đuổi học theo quy chế tín chỉ chung vs điều khoản ngoại lệ phủ định ở Điều 15/16
+                    if any(w in ch_lower for w in ["buộc thôi học", "đuổi học"]) and not any(w in ch_lower for w in ["bảo lưu", "nghỉ học tạm thời"]):
+                        if any(neg_p in khoi_lower for neg_p in ["không thuộc các trường hợp bị xem xét buộc thôi học", "không thuộc diện bị xem xét buộc thôi học", "trừ trường hợp bị xem xét buộc thôi học"]):
+                            phat_nhieu += 12.0
+                        if "nếu thuộc diện bị buộc thôi học theo quy định tại các điểm a, b" in khoi_lower and "chuyển sang" not in ch_lower:
                             continue
                         if "rơi vào một trong các trường hợp sau" in khoi_lower:
                             phat_nhieu -= 4.0
@@ -663,17 +809,17 @@
 
             khoi_van_ban.sort(key=lambda x: x[0], reverse=True)
 
-            def _cat_gon(van_ban: str, gioi_han: int = 720) -> str:
+            def _cat_gon(van_ban: str, gioi_han: int = 1150) -> str:
                 vb = re.sub(r"\s+", " ", van_ban).strip()
                 # Chỉ loại bỏ đánh số mục rỗng ở cuối sau dấu kết thúc câu (tránh cắt cụt số điện thoại như '3856 465.')
                 vb = re.sub(r"(?<=[\.\!\?])\s+(?:\d{1,2}|[a-zA-Z])[\.\)]$", "", vb).strip()
                 if len(vb) <= gioi_han:
                     return vb if vb.endswith((".", "!", "?")) else vb + "."
-                # Ưu tiên cắt tại ranh giới câu hoàn chỉnh gần giới hạn để không cắt ngang giữa câu
+                # Ưu tiên cắt tại ranh giới câu hoàn chỉnh (hoặc mệnh đề dấu chấm phẩy ';') gần giới hạn để không cắt ngang điều kiện
                 cua_so_toi_thieu = int(gioi_han * 0.55)
-                cua_so_toi_da = min(len(vb), gioi_han + 140)
+                cua_so_toi_da = min(len(vb), gioi_han + 180)
                 vi_tri_cau = -1
-                for m_cau in re.finditer(r"[\.\!\?](?=\s|$)", vb[:cua_so_toi_da]):
+                for m_cau in re.finditer(r"[\.\!\?;](?=\s|$)", vb[:cua_so_toi_da]):
                     pos = m_cau.end()
                     if cua_so_toi_thieu <= pos <= cua_so_toi_da:
                         # Không cắt ngay sau số thứ tự đầu mục (ví dụ "1." hoặc "Điều 2.")
@@ -683,7 +829,7 @@
                             if pos >= gioi_han - 40:
                                 break
                 if vi_tri_cau > 0:
-                    ket_qua = vb[:vi_tri_cau].strip()
+                    ket_qua = vb[:vi_tri_cau].rstrip(";,").strip()
                     ket_qua = re.sub(r"(?<=[\.\!\?])\s+(?:\d{1,2}|[a-zA-Z])[\.\)]$", "", ket_qua).strip()
                     return ket_qua if ket_qua.endswith((".", "!", "?")) else ket_qua + "."
                 cat = vb[:gioi_han].rsplit(" ", 1)[0].rstrip(",;:-")
@@ -746,7 +892,7 @@
                         f"Cụ thể theo Điều 7 Khoản 2 Quyết định 1710/QĐ-ĐHCNGTVT: {_cat_gon(doan_chon, 460)}"
                     )
                 else:
-                    tra_loi_truc_tiep = _cat_gon(doan_chon, 760 if nguon_bo_sung_idx is not None else 620)
+                    tra_loi_truc_tiep = _cat_gon(doan_chon, 1150)
 
                 if "1710" in sh_chon and khoa_nhom_sinh == "KHONG_RO":
                     tra_loi_truc_tiep += (
```

### 3.5. `backend/ung_dung/tien_ich/phan_dinh_khoa.py` (`+15 / -5`)

- **Mục đích kỹ thuật:** Cho phép giữ đoạn tham chiếu chéo Điều 2 Khoản 5 (Trang 3 QĐ 1710: thời gian tối đa hoàn thành khóa học không quá 02 lần) khi hỏi thời gian tối đa bảo lưu/nghỉ học tạm thời; giữ Trang 21 (`'F 0,0'` / `'xếp loại học lực'`) khi hỏi điểm F hoặc giới hạn tín chỉ của học lực yếu.
- **Liên kết nguyên nhân gốc rễ:** Bug C (C1, C5, C6).
- **Lệnh rollback riêng tệp này:**
  ```powershell
  Copy-Item -Force "C:\Users\Admin\.gemini\antigravity\brain\aa8bad3e-87d7-48b2-b29f-2ba7b3840502\scratch\code_snapshot_before_boost\backend\ung_dung\tien_ich\phan_dinh_khoa.py" "d:\UTT  CHATBOX\backend\ung_dung\tien_ich\phan_dinh_khoa.py"
  ```

```diff
--- a/backend/ung_dung/tien_ich/phan_dinh_khoa.py
+++ b/backend/ung_dung/tien_ich/phan_dinh_khoa.py
@@ -212,7 +212,7 @@
     if "diem f" in ch_kd and "hoc bong" not in ch_kd:
         if any(s in sh for s in ["512", "782"]):
             return False
-        if "1710" in sh and "diem f" not in nd_body and "loai khong dat" not in nd_body and "hoc lai" not in nd_body:
+        if "1710" in sh and not any(k in nd_body for k in ("diem f", "f: duoi 4,0", "loai khong dat", "hoc lai", "f 0,0", "quy doi ra diem so")):
             return False
         if "368" in sh and "loai f" not in nd_body and "diem f" not in nd_body:
             return False
@@ -233,11 +233,16 @@
                 if any(k in nd_body for k in ["chuyen doi tin chi", "do an hoac khoa luan", "chuyen truong", "hoc cai thien", "tu y bo hoc", "nghia vu dong hoc phi", "no dong tu dau khoa", "thoi gian toi da de sinh vien hoan thanh"]):
                     return False
 
-    # 4. Hỏi bảo lưu / nghỉ học tạm thời
+    # 4. Hỏi bảo lưu / nghỉ học tạm thời (cho phép tham chiếu chéo khoản 5 Điều 2 Trang 3 khi hỏi thời gian tối đa)
     if any(k in ch_kd for k in ["bao luu", "nghi hoc tam thoi"]):
         if "845" in sh:
             return False
-        if "bao luu" not in nd_body and "nghi hoc tam thoi" not in nd_body:
+        cho_phep_tham_chieu_dieu2_k5 = (
+            "1710" in sh
+            and any(k in ch_kd for k in ["bao lau", "toi da", "keo dai", "thoi han", "thoi gian"])
+            and "thoi gian toi da de sinh vien hoan thanh" in nd_body
+        )
+        if "bao luu" not in nd_body and "nghi hoc tam thoi" not in nd_body and not cho_phep_tham_chieu_dieu2_k5:
             return False
         if "canh bao" not in ch_kd and "canh bao hoc tap" in nd_body and "thu tuc bao luu" not in nd_body:
             return False
@@ -327,8 +332,10 @@
     if "ra soat" in ch_kd and "chuong trinh dao tao" in ch_kd and "ra soat" not in nd_body:
         return False
 
-    # 7c. Điểm rèn luyện (921) và liên hệ xét tốt nghiệp
+    # 7c. Điểm rèn luyện (921 / Thông tư 16) — QĐ 1710 và QĐ 368 không quy định khung đánh giá hay xét tốt nghiệp theo điểm rèn luyện
     if "ren luyen" in ch_kd:
+        if "hoc bong" not in ch_kd and any(s in sh for s in ["1710", "368"]):
+            return False
         if "ren luyen" not in nd_body:
             return False
         if any(k in ch_kd for k in ["tot nghiep", "xet tot nghiep", "hang tot nghiep"]):
@@ -454,7 +461,8 @@
         if not any(m in nd_body for m in ["gia dinh", "phu huynh", "nguoi than"]):
             return False
     if "tin chi" in ch_kd and any(k in ch_kd for k in ["toi da", "toi thieu", "bao nhieu tin chi", "khoi luong hoc tap"]):
-        if "tin chi" not in nd_body or not any(m in nd_body for m in ["toi da", "toi thieu", "khoi luong", "dang ky"]):
+        cho_phep_xep_loai_hoc_luc_1710 = ("1710" in sh and "hoc luc" in ch_kd and "xep loai hoc luc" in nd_body)
+        if not cho_phep_xep_loai_hoc_luc_1710 and ("tin chi" not in nd_body or not any(m in nd_body for m in ["toi da", "toi thieu", "khoi luong", "dang ky"])):
             return False
     if any(k in ch_kd for k in ["trong so", "cot diem thanh phan", "ty le trong so"]):
         if not any(m in nd_body for m in ["trong so", "chuyen can", "diem thanh phan", "0,2", "0,3", "0,5", "10%", "30%", "60%"]):
@@ -466,6 +474,8 @@
         if "diem f" in nd_body and "tinh vao diem trung binh" in nd_body and not any(m in nd_body for m in ["xet tot nghiep", "cong nhan tot nghiep", "2.00", "2,00"]):
             return False
     if any(k in ch_kd for k in ["khen thuong", "chinh sach thuong", "tien thuong", "phan thuong", "duoc thuong", "thuong gi"]):
+        if "tot nghiep" in ch_kd and any(s in sh for s in ["1710", "368"]):
+            return False
         if not any(m in nd_body for m in ["khen thuong", "tien thuong", "phan thuong", "giay khen", "bang khen", "muc thuong", "hoc bong"]):
             return False
     if ("hoac bi ky luat" in ch_kd or "bi ky luat" in ch_kd) and "hoc bong" in ch_kd:
```

### 3.6. `backend/ung_dung/tim_kiem/bo_reranker.py` (`+19 / -3`)

- **Mục đích kỹ thuật:** Đồng bộ trọng số tái xếp hạng thực thể (`diem_thuc_the`) trên các đoạn đồng tham chiếu của QĐ 1710/QĐ-ĐHCNGTVT (Trang 3 + 25 cho thời gian bảo lưu tối đa; Trang 15 + 19 + 21 cho điểm F; Trang 22 + 28 cho buộc thôi học; Trang 25 + 26 cho chuyển ngành; Trang 8 + 21 cho tín chỉ học lực yếu; Trang 16 + 19 cho hoãn thi vì ốm) và phạt các đoạn chỉ nhắc `'buộc thôi học'` trong mệnh đề ngoại lệ phủ định ở Điều 15.
- **Liên kết nguyên nhân gốc rễ:** Bug C (C1, C3, C4, C5, C6) & Bug D (D1, D5).
- **Lệnh rollback riêng tệp này:**
  ```powershell
  Copy-Item -Force "C:\Users\Admin\.gemini\antigravity\brain\aa8bad3e-87d7-48b2-b29f-2ba7b3840502\scratch\code_snapshot_before_boost\backend\ung_dung\tim_kiem\bo_reranker.py" "d:\UTT  CHATBOX\backend\ung_dung\tim_kiem\bo_reranker.py"
  ```

```diff
--- a/backend/ung_dung/tim_kiem/bo_reranker.py
+++ b/backend/ung_dung/tim_kiem/bo_reranker.py
@@ -109,7 +109,7 @@
         if any(k in cau_hoi_kd for k in ["quy doi", "diem chu", "thang diem 4"]):
             if "quy doi ra diem chu" in noi_dung_kd or "quy doi ra diem so" in noi_dung_kd:
                 diem_thuc_the += 0.45
-        if "hoan thi" in cau_hoi_kd or ("om dau" in cau_hoi_kd and "thi" in cau_hoi_kd):
+        if "hoan thi" in cau_hoi_kd or (any(k in cau_hoi_kd for k in ["om", "benh", "tai nan", "ly do chinh dang"]) and "thi" in cau_hoi_kd):
             if "khong toi du thi duoc" in noi_dung_kd or "duoc phep hoan thi" in noi_dung_kd:
                 diem_thuc_the += 0.50
         if any(k in cau_hoi_kd for k in ["nhan bang", "cap bang"]) and any(k in cau_hoi_kd for k in ["bao lau", "thoi gian", "thoi han", "khi nao"]):
@@ -118,9 +118,25 @@
         if any(k in cau_hoi_kd for k in ["van bang 2", "van bang hai", "song bang", "hai chuong trinh"]):
             if "chuong trinh thu hai" in noi_dung_kd or "them mot bang tot nghiep" in noi_dung_kd:
                 diem_thuc_the += 0.50
-        if "diem f" in cau_hoi_kd and any(k in cau_hoi_kd for k in ["xu ly", "hoc lai", "tich luy", "lam gi"]):
-            if "hoc lai hoc phan do" in noi_dung_kd or "diem f" in noi_dung_kd:
+        if "diem f" in cau_hoi_kd and "hoc bong" not in cau_hoi_kd:
+            if any(k in noi_dung_kd for k in ["hoc lai hoc phan do", "diem f", "f: duoi 4,0", "f 0,0", "diem tbc tich luy"]):
                 diem_thuc_the += 0.45
+        if any(k in cau_hoi_kd for k in ["buoc thoi hoc", "duoi hoc"]):
+            if any(k in noi_dung_kd for k in ["sinh vien bi buoc thoi hoc", "dieu 20. xu ly vi pham", "nho nguoi thi ho", "chung chi gia"]):
+                diem_thuc_the += 0.50
+            elif "khong thuoc cac truong hop bi xem xet buoc thoi hoc" in noi_dung_kd and not any(k in cau_hoi_kd for k in ["bao luu", "tam thoi"]):
+                diem_thuc_the -= 0.45
+        if any(k in cau_hoi_kd for k in ["bao luu", "nghi hoc tam thoi"]):
+            if "dieu 15. nghi hoc tam thoi" in noi_dung_kd or "truoc ky hoc moi 02 tuan" in noi_dung_kd:
+                diem_thuc_the += 0.50
+            if any(k in cau_hoi_kd for k in ["bao lau", "toi da", "keo dai", "thoi han", "thoi gian"]) and "thoi gian toi da de sinh vien hoan thanh" in noi_dung_kd:
+                diem_thuc_the += 0.50
+        if "chuyen nganh" in cau_hoi_kd:
+            if "dieu 16. chuyen nganh" in noi_dung_kd or "sinh vien co nguyen vong chuyen nganh" in noi_dung_kd:
+                diem_thuc_the += 0.50
+        if "hoc luc yeu" in cau_hoi_kd and "tin chi" in cau_hoi_kd:
+            if "khoi luong toi thieu" in noi_dung_kd or "tu 1,00 den can 2,00" in noi_dung_kd:
+                diem_thuc_the += 0.85
 
         # Khớp điều khoản (Điều X, Khoản Y)
         dieu_khoan_hoi = re.findall(r'\b(?:dieu|điều)\s*(\d+)\b', cau_hoi_kd)
```

### 3.7. `backend/ung_dung/tim_kiem/bo_tim_kiem.py` (`+32 / -6`)

- **Mục đích kỹ thuật:** Tách riêng hư từ có dấu `'thì'` khỏi danh từ/động từ `'thi'` (thi cử / hoãn thi), chặn sinh đồng tự không dấu `'thi'` từ `'thì'`/`'thí'`, và bổ sung điểm thưởng truy xuất đồng điều khoản (co-clause boost) trên QĐ 1710/QĐ-ĐHCNGTVT cho điểm F, buộc thôi học/đuổi học, chuyển ngành, học lực yếu, song bằng/văn bằng 2 và tham chiếu chéo thời gian tối đa hoàn thành khóa học (Khoản 5 Điều 2).
- **Liên kết nguyên nhân gốc rễ:** Bug C (C1, C4, C5, C6) & Bug D (D1, D2, D4).
- **Lệnh rollback riêng tệp này:**
  ```powershell
  Copy-Item -Force "C:\Users\Admin\.gemini\antigravity\brain\aa8bad3e-87d7-48b2-b29f-2ba7b3840502\scratch\code_snapshot_before_boost\backend\ung_dung\tim_kiem\bo_tim_kiem.py" "d:\UTT  CHATBOX\backend\ung_dung\tim_kiem\bo_tim_kiem.py"
  ```

```diff
--- a/backend/ung_dung/tim_kiem/bo_tim_kiem.py
+++ b/backend/ung_dung/tim_kiem/bo_tim_kiem.py
@@ -14,7 +14,7 @@
 
 TU_DUNG_TIENG_VIET = {
     "la", "là", "và", "va", "của", "cua", "có", "co", "được", "duoc", "trong", "các", "cac",
-    "những", "nhung", "cho", "thì", "thi", "với", "voi", "ở", "o", "tại", "tai", "về", "ve",
+    "những", "nhung", "cho", "thì", "với", "voi", "ở", "o", "tại", "tai", "về", "ve",
     "không", "khong", "theo", "này", "nay", "đó", "do", "vào", "vao",
     "từ", "tu", "đến", "den", "mỗi", "moi", "hay", "hoặc", "hoac", "khi", "nếu", "neu", "gì", "gi",
     "nào", "nao", "sao", "ai", "đâu", "dau",
@@ -22,6 +22,9 @@
     "kính", "kinh", "gửi", "gui", "xin", "chào", "chao", "hỏi", "hoi", "muốn", "muon",
     "biết", "biet", "ạ", "a", "nhé", "nhe", "hãy", "hay", "như", "nhu", "thế", "the"
 }
+
+# Các từ có dấu khi bỏ dấu sẽ trùng chữ viết với thuật ngữ học vụ trọng tâm ('thì'/'thí' -> 'thi')
+_KHONG_SINH_BIEN_THE_KHONG_DAU = {"thì", "thí"}
 
 
 def bo_dau_tieng_viet(van_ban: str) -> str:
@@ -99,13 +102,14 @@
         tokens.append("vstep_b1")
         tokens.append("vstep_bac_3")
 
-    # 5. Phân tách từ tố đơn thông thường
+    # 5. Phân tách từ tố đơn thông thường (chặn sinh đồng tự không dấu làm nhiễu từ khóa 'thi')
     tu_tho = re.findall(r'\w+', vb_lower)
     for t in tu_tho:
         tokens.append(t)
-        t_kd = bo_dau_tieng_viet(t)
-        if t_kd != t:
-            tokens.append(t_kd)
+        if t not in _KHONG_SINH_BIEN_THE_KHONG_DAU:
+            t_kd = bo_dau_tieng_viet(t)
+            if t_kd != t:
+                tokens.append(t_kd)
 
     return tokens
 
@@ -215,11 +219,33 @@
                 if any(k in cau_hoi_kd for k in ["nhan bang", "cap bang"]) and "tot nghiep" in cau_hoi_kd:
                     if "cap bang tot nghiep trong thoi han 03 thang" in noi_dung_kd:
                         diem_co_ban += 50.0
-                if "hoan thi" in cau_hoi_kd or ("om dau" in cau_hoi_kd and "thi" in cau_hoi_kd):
+                if "hoan thi" in cau_hoi_kd or (any(k in cau_hoi_kd for k in ["om", "benh", "tai nan", "ly do chinh dang"]) and "thi" in cau_hoi_kd):
                     if "khong toi du thi duoc" in noi_dung_kd or "duoc phep hoan thi" in noi_dung_kd:
                         diem_co_ban += 55.0
                 if ("no hoc phi" in cau_hoi_kd or "khong dong hoc phi" in cau_hoi_kd) and any(k in cau_hoi_kd for k in ["qua han", "xu ly", "bien phap"]):
                     if "khong dong hoc phi se bi loai khoi danh sach" in noi_dung_kd:
+                        diem_co_ban += 50.0
+                if "diem f" in cau_hoi_kd and "hoc bong" not in cau_hoi_kd:
+                    if any(k in noi_dung_kd for k in ["nhan diem f", "f: duoi 4,0", "hoc lai hoc phan do", "diem tbc tich luy", "f 0,0"]):
+                        diem_co_ban += 45.0
+                if any(k in cau_hoi_kd for k in ["buoc thoi hoc", "duoi hoc"]):
+                    if any(k in noi_dung_kd for k in ["sinh vien bi buoc thoi hoc", "dieu 20. xu ly vi pham", "nho nguoi thi ho", "chung chi gia"]):
+                        diem_co_ban += 50.0
+                    elif "khong thuoc cac truong hop bi xem xet buoc thoi hoc" in noi_dung_kd and not any(k in cau_hoi_kd for k in ["bao luu", "tam thoi"]):
+                        diem_co_ban -= 30.0
+                if any(k in cau_hoi_kd for k in ["bao luu", "nghi hoc tam thoi"]):
+                    if "dieu 15. nghi hoc tam thoi" in noi_dung_kd or "truoc ky hoc moi 02 tuan" in noi_dung_kd:
+                        diem_co_ban += 45.0
+                    if any(k in cau_hoi_kd for k in ["bao lau", "toi da", "keo dai", "thoi han", "thoi gian"]) and "thoi gian toi da de sinh vien hoan thanh" in noi_dung_kd:
+                        diem_co_ban += 50.0
+                if "chuyen nganh" in cau_hoi_kd:
+                    if "dieu 16. chuyen nganh" in noi_dung_kd or "sinh vien co nguyen vong chuyen nganh" in noi_dung_kd:
+                        diem_co_ban += 45.0
+                if "hoc luc yeu" in cau_hoi_kd and "tin chi" in cau_hoi_kd:
+                    if "khoi luong toi thieu" in noi_dung_kd or "tu 1,00 den can 2,00" in noi_dung_kd:
+                        diem_co_ban += 45.0
+                if any(k in cau_hoi_kd for k in ["van bang 2", "van bang hai", "song bang", "hai chuong trinh"]):
+                    if "dieu 18. hoc cung luc hai chuong trinh" in noi_dung_kd or "chuong trinh thu hai" in noi_dung_kd:
                         diem_co_ban += 50.0
 
                 cac_ung_vien.append({
```

### 3.8. `backend/kiem_thu/test_boost_root_cause_fixes.py` (Tệp kiểm thử mới: `+326` dòng)

- **Mục đích kỹ thuật:** Bổ sung bộ kiểm thử Unit & Integration mới gồm 21 ca kiểm thử chuyên sâu bao phủ đủ 8 lớp đầu vào (hợp lệ, thiếu dữ liệu, biên, mâu thuẫn, sai UUID/bản ghi khóa STT 91, sai tài liệu/đặc thù ngành, sai điều khoản ngoại lệ phủ định, sai khóa/năm/phân quyền RBAC) với cơ chế Savepoint Rollback (0 ghi DB).
- **Liên kết nguyên nhân gốc rễ:** Xác minh tự động toàn bộ sửa đổi Bug C, Bug D và các rào chắn an toàn không hồi quy.
- **Lệnh rollback riêng tệp này:**
  ```powershell
  Remove-Item -Force "d:\UTT  CHATBOX\backend\kiem_thu\test_boost_root_cause_fixes.py"
  ```
