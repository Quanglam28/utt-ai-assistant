# BÁO CÁO KIỂM ĐỊNH CHẤT LƯỢNG BỘ SLIDE (PRESENTATION QA REPORT)

**Ngày hoàn thành:** 03/12/2026  
**Số lượng slide:** **18 slides** (tỷ lệ `16:9`, font Unicode `Arial`, tương thích chỉnh sửa trực tiếp trên Canva & PowerPoint).

---

## 1. NGUỒN DỮ LIỆU ĐỐI CHIẾU TỪNG SLIDE

| Slide | Chủ đề | Nguồn dữ liệu thực tế trong Repository |
|---|---|---|
| **Slide 1** | Cover | Thông tin đề tài UTT AI Assistant & cấu hình `safe_rag_security_lock.json` |
| **Slide 2** | Tổng quan giải pháp | `backend/ung_dung/api/v1/dieu_tuyen.py`, `frontend/src/thanh_phan/tro_ly_ao/` |
| **Slide 3** | Nguồn dữ liệu | `du_lieu/kho_hoi_dap.json` & PostgreSQL `tai_lieu`, `doan_tai_lieu` |
| **Slide 4** | Thống kê dữ liệu (Biểu đồ Donut native) | `safe_rag_security_lock.json` (`150` Q&A gốc, `114` hiệu lực, `36` chờ rà soát, `64` đoạn BM25) & `security_matrix_results.json` (`24`/`29` tài liệu) |
| **Slide 5** | Kiểm tra nguồn & Điều kiện sử dụng | `SOURCE-CONSISTENCY-AUDIT-108-3318.md`, `FINAL-DOCUMENT-API-SECURITY-AUDIT.md` |
| **Slide 6** | Tiền xử lý & Làm sạch | `bo_tim_kiem.py` (`tach_tu_khoa_tieng_viet`), `bo_danh_gia_can_cu.py` (`_tach_tu_chuan`), `ung_vien_rag.py` |
| **Slide 7** | Gán nhãn & Cây quyết định | `LABELING-GUIDELINE.md`, `ung_vien_rag.py` (`ung_vien_hop_le_bao_mat`) |
| **Slide 8** | Tổ chức tập kiểm thử | `cau_hoi_danh_gia.py` (`25`), `final_security_eval_results.json` (`21`), `security_matrix_results.json`, `browser_acceptance_results.json` |
| **Slide 9** | Mẫu kiểm tra thực tế (`D10, T1, P4, D14`) | `final_security_eval_results.json` |
| **Slide 10** | Baseline BM25 Okapi | `bo_tim_kiem.py` (`BM25Okapi`) |
| **Slide 11** | Kiến trúc phương pháp đề xuất | Thứ tự luồng thực tế trong `dieu_tuyen.py` (`POST /api/v1/cau-hoi`) |
| **Slide 12** | Hướng cải tiến so với Baseline | `bo_danh_gia_can_cu.py`, `bo_reranker.py`, `bao_mat.py`, `dieu_tuyen.py` |
| **Slide 13** | Thực nghiệm & Cấu hình | `safe_rag_security_lock.json` (SHA-256 12 tệp, `BAT_LLM=False`, `FAISS_ACTIVE=False`) |
| **Slide 14** | Bảng kết quả thực nghiệm | `final_security_eval_results.json`, `security_matrix_results.json`, `kiem_thu_*.py`, `browser_acceptance_results.json` |
| **Slide 15** | Case Study 1 (`D10` + ảnh Chrome thật) | `final_security_eval_results.json` & `01_d10_citations_desktop.png` |
| **Slide 16** | Case Study 2 (Giới hạn đa ý định hỗn hợp) | Error analysis trung thực trên câu ghép học phí + học bổng |
| **Slide 17** | Tái lập thực nghiệm | `REPRODUCIBILITY.md`, các snapshot JSON & 4 script kiểm thử |
| **Slide 18** | Tổng kết hai giai đoạn | Tổng hợp Chuẩn bị dữ liệu & Xây dựng phương pháp |

---

## 2. KIỂM TRA BIỂU ĐỒ, BỐ CỤC & THÔNG TIN CHƯA ĐỦ BẰNG CHỨNG

- **Biểu đồ đã đối chiếu:** Biểu đồ Donut trên Slide 4 (`114` Còn hiệu lực / `36` Chờ rà soát, tổng `150`) khớp `safe_rag_security_lock.json` và `post_isolation_staging_snapshot.json`; tách biệt rõ `64` đoạn BM25.
- **Kết quả kiểm tra bố cục trên ảnh kết xuất PowerPoint (`previews/contact_sheet.png` & `Slide15.png`):**
  - Đã phát hiện ở lượt render đầu ảnh chụp `01_d10_citations_desktop.png` trên Slide 15 bị tràn nhẹ mép phải khung chứa; đã chỉnh lại `width=5.18"` và render lại `Slide15.png`, PDF và `contact_sheet.png` — hiện toàn bộ 18 slide đều cân đối, không tràn chữ, không cắt tiêu đề, khoảng trắng thoáng, bảng rõ ràng.
- **Thông tin chưa có / ghi nhận trung thực:**
  - Chưa có tệp PDF gốc cho `456`, `128`, `108`, `3318`.
  - Chưa chạy cùng một tập benchmark trên cả Baseline BM25 thuần và bản cải tiến (Slide 14 ghi rõ `"Chưa đo trên cùng bộ"` cho cột Baseline, không vẽ biểu đồ tăng % giả).
  - Mục ngắt mạng thật trên Chrome ở kiểm thử frontend được ghi nhận `NOT TESTED`.
  - Hệ thống ở trạng thái **`NOT PRODUCTION-READY`**.

---

## 3. DANH SÁCH TỆP ĐÃ TẠO TRONG `docs/11-presentation-data-method/`

1. `UTT_AI_ASSISTANT_DATA_METHOD_PREMIUM.pptx` (18 slides native, chỉnh sửa được trong Canva)
2. `UTT_AI_ASSISTANT_DATA_METHOD_PREVIEW.pdf`
3. `previews/Slide1.png` … `Slide18.png` và `previews/contact_sheet.png`
4. `DATASET-DESCRIPTION.md`
5. `LABELING-GUIDELINE.md`
6. `DATASET-SPLIT-AND-EVALUATION.md`
7. `EXPERIMENT-RESULTS.md`
8. `REPRODUCIBILITY.md`
9. `PRESENTATION-SPEAKER-NOTES.md`
10. `PRESENTATION-QA-REPORT.md`

---

## 4. HƯỚNG DẪN NHẬP FILE `.PPTX` VÀO CANVA ĐỂ CHỈNH SỬA

1. Truy cập **Canva** → chọn **Tạo thiết kế (Create a design)** → **Nhập tệp (Import file)** (hoặc kéo thả trực tiếp tệp `UTT_AI_ASSISTANT_DATA_METHOD_PREMIUM.pptx`).
2. Sau khi Canva mở bản trình chiếu, toàn bộ **khung thẻ, hộp văn bản, mũi tên, bảng và biểu đồ Donut trên Slide 4** đều là đối tượng vector/native rời, có thể đổi chữ, đổi màu hoặc điền tên sinh viên / giảng viên trên Slide 1 trực tiếp.
3. Nếu muốn đổi font đồng bộ theo bộ nhận diện Canva (ví dụ `Be Vietnam Pro`), chọn một hộp chữ → đổi font → bấm **"Thay đổi tất cả (Change all)"** ở thanh dưới cùng.
