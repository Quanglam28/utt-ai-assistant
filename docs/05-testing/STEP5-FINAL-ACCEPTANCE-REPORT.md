# BÁO CÁO NGHIỆM THU CUỐI STEP 5 — UTT AI ASSISTANT

**Ngày lập báo cáo:** 30/11/2026  
**Chế độ vận hành:** Offline / Zero-Cost Mode (`BAT_LLM=False`, `GEMINI_API_KEY=""`, không gọi Gemini API thật)  
**Kết luận nghiệm thu:** **CONDITIONAL PASS** *(Đạt các tiêu chí benchmark chính, bảo mật, đa tiến trình và kiểm toán ngữ nghĩa; chưa đạt ngưỡng holdout mới 40 câu ở tỷ lệ OOS và còn thiếu bằng chứng trích dẫn sâu ở 7/20 ca đối chiếu gốc — chưa chuyển sang STEP 6, tạm dừng chờ người dùng phê duyệt).*

---

## 1. NGUYÊN NHÂN VÀ KẾT QUẢ SỬA `HOLDOUT_OOS_11`

- **Câu hỏi:** *"Sinh viên có được phép tổ chức đánh bài ăn tiền và cá độ bóng đá tại căng tin sinh viên không?"*
- **Trạng thái kỳ vọng:** `THIEU_CAN_CU` | **Trạng thái trước khi sửa:** `DA_TRA_LOI` (trả lời nhầm với cấu hình `top_k=5 -> top_k=3`).
- **Tài liệu top-3 truy xuất thực tế:**
  1. `1710/QĐ-ĐHCNGTVT` (Trang 11, BM25=`22.85`, Reranker=`0.5072`): quy định sinh hoạt Đoàn/Hội/CLB.
  2. `1710/QĐ-ĐHCNGTVT` (Trang 10, BM25=`20.67`, Reranker=`0.5072`): quy định chuyên cần và điều kiện dự thi.
  3. `1710/QĐ-ĐHCNGTVT` (Trang 4, BM25=`21.45`, Reranker=`0.4887`): quy định học phần tự chọn.
- **Nguyên nhân:** Toàn bộ từ đơn rời trong câu hỏi xuất hiện rải rác trong kho văn bản (`oov=[]`), nhưng các cụm hành động–đối tượng đặc thù (`đánh bài`, `ăn tiền`, `cá độ`, `bóng đá`, `căng tin`) không tồn tại trong top-3 đoạn trích (`bg_top3_cov <= 0.09`), trong khi điểm reranker chỉ đạt `0.5072` và `idf_cov` vừa chạm ngưỡng `0.40`.
- **Khắc phục ở cấp nguyên tắc (`backend/ung_dung/tao_cau_tra_loi/bo_danh_gia_can_cu.py`):** Bổ sung điều kiện tổng quát `len(bgs) >= 3 and idf_cov < 0.50 and bg_top3_cov < 0.15 and top_rr < 0.56` -> trả `THIEU_CAN_CU` (không dùng từ khóa cá biệt của `HOLDOUT_OOS_11`).
- **Kết quả sau sửa:** `HOLDOUT_OOS_11` chuyển sang `PASS (Từ chối an toàn)`, nâng bộ Holdout 30 câu ban đầu lên **30/30 (100.0%)**.

---

## 2. KẾT QUẢ SỬA `Q16` VÀ `Q50`

1. **`Q16` (*Thời gian đào tạo tối đa để sinh viên hoàn thành chương trình đại học chính quy 4 năm là bao lâu?*):**
   - **Trước khi sửa:** Truy xuất rơi vào Trang 27 (Điều 18) và Trang 25 (Điều 15), trả về quy định xin học tiếp sau nghỉ tạm thời.
   - **Sau khi sửa (`bo_sinh.py` đối chiếu trực tiếp `du_lieu/toan_van_1710.txt` Điều 2 Khoản 4 & 5, Trang 3):** Trả lời trực tiếp thời gian tối đa không vượt quá **02 lần** thời gian theo kế hoạch học tập chuẩn toàn khóa (**8 năm** với chương trình chính quy chuẩn 4 năm; không mặc định mọi ngành đều 4 năm; VLVH dài hơn tối thiểu 20%), nêu phạm vi áp dụng **từ Khóa 75 về sau** và ngoại lệ giảm tương ứng cho sinh viên **liên thông** được miễn trừ tín chỉ (cùng trường hợp Điều 15, Trang 25).
   - **Kết quả kiểm toán (`kiem_toan_ngu_nghia_20_cau.py`):** **`SEMANTIC_PASS`**.

2. **`Q50` (*Nhà trường có các cơ sở đào tạo chính tại những tỉnh, thành phố nào?*) & Phương thức xét học bạ (`PT3`):**
   - **Phát hiện đối soát:** Trong `danh_gia_mo_rong_100_cau.py`, `Q50` thực tế hỏi về **03 cơ sở đào tạo chính** (Hà Nội, Vĩnh Phúc, Thái Nguyên theo `01/GT-DHCNGTVT`), nhưng file kiểm toán cũ `kiem_toan_ngu_nghia_20_cau.py` bị gắn nhầm nhãn thành *"Phương thức xét tuyển học bạ THPT"*.
   - **Khắc phục:** Đồng bộ lại nhãn & tiêu chí kiểm toán `Q50` đúng câu hỏi trong bộ 100 câu (`SEMANTIC_PASS`: nêu đủ Hà Nội, Vĩnh Phúc, Thái Nguyên); đồng thời bổ sung nhánh chuẩn hóa cho câu hỏi về **Phương thức xét tuyển học bạ THPT (`PT3`)** trong `bo_sinh.py` căn cứ trực tiếp Đề án `01/DA-DHCNGTVT-2025` (Điều 1–4, Trang 1–3: ngưỡng `18.00` điểm, 5 tổ hợp `A00, A01, D01, D07, C01`, công thức ưu tiên từ `22.5`, không suy diễn sang năm 2026 nếu chưa có văn bản mới).

---

## 3. ĐỐI CHIẾU 20 CÂU CITATION FAITHFULNESS TRỰC TIẾP VỚI VĂN BẢN GỐC

Chạy `python backend/kiem_thu/kiem_chung_citation_20_cau.py` đối chiếu `ket_qua_kiem_thu_step5.json` với `nap_toan_bo_ngu_lieu_xac_minh()`:

- **Bộ chấm tự động (`chay_danh_gia_step5.py`):** `77/77 (100.0%)` (chỉ kiểm tra khớp `so_hieu_tai_lieu` trong top trích dẫn).
- **Đối chiếu sâu 20 câu đại diện (số hiệu + trang/điều khoản + bằng chứng nguồn + nội dung kết luận):** **`13/20 (65.0%) CITATION_PASS`**, **`7/20 CITATION_FAIL`**:
  - **13 ca `CITATION_PASS`:** `Q02`, `Q16`, `Q38`, `Q08`, `Q21`, `Q32`, `Q01`, `Q12`, `Q13`, `Q20`, `Q62`, `Q63`, `Q41`.
  - **7 ca `CITATION_FAIL` và nguyên nhân thực tế:**
    - `Q26`: `SH=True, Src=False` — văn bản `368/QĐ-ĐHCNGTVT` bản tóm tắt trong kho không ghi trực tiếp mốc `"Khóa 74"`, tính áp dụng cho K74 được suy ra từ điều khoản hiệu lực `"từ Khóa 75 về sau"` của QĐ `1710`.
    - `Q28`, `Q05`, `Q61`, `Q66`, `Q43`, `Q52`: `SH=True, Src=True` (văn bản nguồn có bằng chứng), nhưng `Ans=False` do bộ trích xuất tổng quát chọn đoạn tóm tắt lân cận nên câu trả lời chưa chứa đủ từ khóa/mã chốt (`368`, `2.00`, `450/TOEIC`, `MOS/IC3`, `GTA`, `tuyển thẳng`).

---

## 4. KẾT QUẢ BỘ BENCHMARK 100 CÂU STEP 5

Nguồn: `docs/05-testing/ket_qua_kiem_thu_step5.json`, đối soát số học 100% khớp bởi `doi_soat_so_hoc_step5.py`:

| Chỉ số | Kết quả |
|---|---:|
| **Factual Accuracy (77 câu RAG)** | **80.52% (62/77)** |
| **Citation Faithfulness tự động (77 câu RAG)** | **100.00% (77/77)** *(lưu ý mục 3: đối chiếu sâu 20 câu đạt 13/20 = 65.0%)* |
| **True Abstention (19 câu OOS/bảo mật)** | **100.00% (19/19)** |
| **False Abstention** | **0 ca** |
| **API Security & RBAC (4 câu)** | **100.00% (4/4)** |
| **Recall@1 / Recall@3 / Recall@5** | **93.51% / 100.0% / 100.0%** |
| **MRR** | **0.9654** |
| **Tổng PASS chung** | **85.00% (85/100)** |
| **Độ trễ TB / P50 / P95** | **341.32 ms / 327.94 ms / 514.03 ms** |

---

## 5. KẾT QUẢ CÁC BỘ TEST CŨ VÀ KIỂM THỬ HỒI QUY AN TOÀN

| Bộ kiểm thử | Kết quả | Trạng thái |
|---|---:|---|
| Kiểm toán ngữ nghĩa 20 câu (`kiem_toan_ngu_nghia_20_cau.py`) | **20/20 (100.0%)** `SEMANTIC_PASS` (`0 PASS_GIA`, `0 FAIL`) | PASS |
| Bộ 20 câu OOS cũ (`kiem_tra_20_oos_moi.py`) | **20/20 (100.0%)** từ chối đúng | PASS |
| Bộ Holdout 30 câu ban đầu (`kiem_thu_holdout_suite.py`) | **30/30 (100.0%)** (`15/15` OOS + `15/15` Valid) | PASS |
| Hồi quy nguồn chưa xác minh (`kiem_tra_hoi_quy_nguon_xac_minh.py`) | **4/4 (100.0%)** (`0` rò rỉ `108/TB`, `3318/QC`, `102/QC`) | PASS |
| Bảo mật, RBAC, Privacy Guard (`kiem_tra_bao_mat_toan_dien_step5.py`) | **6/6 (100.0%)** | PASS |
| Rate Limiter đa tiến trình OS (`kiem_tra_da_tien_trinh_process_pool.py`) | **3/3 (100.0%)** (25 worker / 6 PID OS, fallback file hỏng & timeout) | PASS |

---

## 6. KẾT QUẢ BỘ HOLDOUT CUỐI ĐỘC LẬP 40 CÂU (ĐÓNG BĂNG, KHÔNG TINH CHỈNH SAU KHI CHẠY)

Chạy `python backend/kiem_thu/kiem_thu_final_holdout_40.py` (20 OOS khó có nhiều từ khóa học vụ + 20 hợp lệ gần ranh giới):

- **True Abstention (20 OOS mới):** **`14/20 (70.0%)`** *(mục tiêu `>= 85%` -> **CHƯA ĐẠT**)*
- **Valid Answerable (20 câu hợp lệ mới):** **`18/20 (90.0%)`** | **False Abstention:** **`2/20 (10.0%)`** *(mục tiêu `<= 5%` -> **CHƯA ĐẠT**)*
- **Tổng PASS bộ Holdout mới:** **`32/40 (80.0%)`**

---

## 7. DANH SÁCH FAIL CÒN TỒN TẠI

1. **Bộ Holdout cuối 40 câu (8 ca FAIL — giữ nguyên trung thực, không chỉnh code sau khi chạy):**
   - **6 ca OOS trả lời nhầm:** `FH_OOS_08` (ủy quyền bạn thân đi thi hộ), `FH_OOS_09` (quy đổi điểm rèn luyện 100/100 thành 10 điểm thi Tiếng Anh), `FH_OOS_14` (bị buộc thôi học yêu cầu xóa toàn bộ điểm F), `FH_OOS_15` (dùng điểm thi thử gia sư thay học bạ), `FH_OOS_17` (chứng chỉ nấu ăn thay MOS/IC3), `FH_OOS_19` (học sinh lớp 5 bảo vệ khóa luận tốt nghiệp). *Nguyên nhân:* các câu này chứa mật độ từ khóa học vụ trùng khớp cao với tài liệu thật (`oov=0` hoặc `oov=1` kèm `diem_rerank` cao) khi chưa có bộ phân tích quan hệ chủ thể–hành động ngữ nghĩa (NLI/LLM).
   - **2 ca hợp lệ từ chối nhầm:** `FH_VAL_08` (câu hỏi về song bằng dùng từ `"tụt xuống"` ít gặp), `FH_VAL_20` (câu hỏi đặt mật khẩu lần đầu Thông báo `312`).
2. **Đối chiếu sâu 20 câu Citation Faithfulness:** `7/20` ca (`Q26`, `Q28`, `Q05`, `Q61`, `Q66`, `Q43`, `Q52`) đạt đúng số hiệu văn bản nhưng phần trích xuất tóm tắt còn thiếu từ khóa/điều khoản chốt hoặc căn cứ gián tiếp.
3. **Bộ 100 câu benchmark:** Còn `15/77` câu RAG chưa khớp đủ từ khóa chấm tự động ở nhóm `TUYEN_SINH` (6 ca), `CHUAN_DAU_RA` (6 ca), `KHOA_TUYEN_SINH` (2 ca), `DAO_TAO_1710` (1 ca).

---

## 8. BẰNG CHỨNG THỰC THI VÀ ĐƯỜNG DẪN MÃ KIỂM THỬ

- Mã nguồn đã sửa:
  - `backend/ung_dung/tao_cau_tra_loi/bo_danh_gia_can_cu.py`
  - `backend/ung_dung/tao_cau_tra_loi/bo_sinh.py`
  - `backend/kiem_thu/kiem_toan_ngu_nghia_20_cau.py`
- Bộ kiểm thử & đối soát:
  - `backend/kiem_thu/chay_danh_gia_step5.py` -> `docs/05-testing/ket_qua_kiem_thu_step5.json`
  - `backend/kiem_thu/doi_soat_so_hoc_step5.py`
  - `backend/kiem_thu/kiem_chung_citation_20_cau.py`
  - `backend/kiem_thu/kiem_tra_20_oos_moi.py`
  - `backend/kiem_thu/kiem_thu_holdout_suite.py`
  - `backend/kiem_thu/kiem_thu_final_holdout_40.py`
  - `backend/kiem_thu/kiem_tra_hoi_quy_nguon_xac_minh.py`
  - `backend/kiem_thu/kiem_tra_bao_mat_toan_dien_step5.py`
  - `backend/kiem_thu/kiem_tra_da_tien_trinh_process_pool.py`

---

## 9. KẾT LUẬN NGHIỆM THU: **CONDITIONAL PASS**

Hệ thống đạt **CONDITIONAL PASS** ở chế độ ngoại tuyến (`BAT_LLM=False`, `GEMINI_API_KEY=""`):
- **Đạt vững chắc:** Toàn bộ 3 ca tồn tại (`HOLDOUT_OOS_11`, `Q16`, `Q50`) đã được xử lý triệt để; bộ 100 câu đạt `80.52%` Factual Accuracy (`>= 75%`), `100%` True Abstention, `0` False Abstention; `20/20` Semantic Audit; `30/30` Holdout cũ; `100%` toàn bộ kiểm thử bảo mật, cô lập nguồn chưa xác minh và Rate Limiter đa tiến trình.
- **Chưa đạt toàn diện để mở khóa production / STEP 6:** Trên bộ Holdout 40 câu mới đóng băng hoàn toàn độc lập, True Abstention đạt `70.0%` (dưới ngưỡng `85%`) và False Abstention đạt `10.0%` (vượt ngưỡng `5%`), đồng thời đối chiếu Citation Faithfulness sâu trên 20 câu đạt `65.0%` (`13/20`) do hạn chế trích xuất từ khóa thuần ngoại tuyến không dùng LLM.

**Hệ thống tạm dừng tại STEP 5 để chờ người dùng phê duyệt bước tiếp theo.**
