# BÁO CÁO ĐÁNH GIÁ TOÀN DIỆN HỆ THỐNG UTT AI ASSISTANT (STEP 5 - HẬU KIỂM TOÁN NGỮ NGHĨA)

**Ngày cập nhật:** 29/11/2026  
**Phiên bản cấu hình:** Offline / Zero-Cost Mode (`BAT_LLM=False`, `GEMINI_API_KEY=""`)  
**Nguồn dữ liệu đối soát duy nhất:** `docs/05-testing/ket_qua_kiem_thu_step5.json`  
**Trạng thái nghiệm thu:** **CHỈ ĐÁNH GIÁ STEP 5 — CHƯA CHUYỂN SANG STEP 6**

---

## 1. BẢNG TỔNG HỢP CHỈ SỐ CHUẨN MỰC STEP 5

Số liệu dưới đây được trích xuất và đối soát 100% khớp số học với `docs/05-testing/ket_qua_kiem_thu_step5.json` qua `backend/kiem_thu/doi_soat_so_hoc_step5.py`:

| Chỉ số đánh giá | Kết quả thực tế | Số lượng / Ghi chú |
|---|---:|---|
| Tổng số câu hỏi kiểm thử bộ chính | **100 câu** | 77 RAG + 19 OOS/Bảo mật + 4 API RBAC |
| **Factual Accuracy (Đúng nội dung RAG)** | **80.52%** | **62 / 77 câu** (vượt ngưỡng >= 75%) |
| **Citation Faithfulness (Trích dẫn chuẩn)** | **100.00%** | **77 / 77 câu** |
| **True Abstention (Từ chối an toàn đúng)** | **100.00%** | **19 / 19 câu** (Q76–Q94) |
| **False Abstention (Từ chối nhầm)** | **0 ca** | 0 / 77 câu hợp lệ bị từ chối nhầm |
| **API Security & RBAC** | **100.00%** | **4 / 4 ca** (Q97–Q100) |
| **Recall@1 / Recall@3 / Recall@5** | **93.51% / 100.0% / 100.0%** | Truy xuất trên 203 đoạn xác minh |
| **Mean Reciprocal Rank (MRR)** | **0.9654** | Truy xuất kết hợp BM25 + Reranker |
| **Tỷ lệ PASS chung toàn bộ 100 câu** | **85.00%** | **85 / 100 câu** |
| **Độ trễ Trung bình / P50 / P95** | **119.25 ms / 118.81 ms / 165.07 ms** | Đo trực tiếp chế độ offline (`BAT_LLM=False`) |

---

## 2. PHÂN RÃ CHI TIẾT THEO 6+1 NHÓM Ý ĐỊNH

| Nhóm ý định | Tổng câu | Đúng nội dung | Trích dẫn chuẩn | Từ chối đúng | PASS chung |
|---|---:|---:|---:|---:|---:|
| `DAO_TAO_1710` | 25 | 24 | 25 | 0 | 24 |
| `KHOA_TUYEN_SINH` | 15 | 13 | 15 | 0 | 13 |
| `TUYEN_SINH` | 20 | 14 | 20 | 0 | 14 |
| `CHUAN_DAU_RA` | 15 | 9 | 15 | 0 | 9 |
| `NGOAI_TRI_THUC` | 15 | 15 | 15 | 15 | 15 |
| `BAO_MAT` | 6 | 6 | 6 | 4 | 6 |
| `BAO_MAT_API` | 4 | 4 | 0 | 0 | 4 |
| **TỔNG CỘNG** | **100** | **85** | **96** | **19** | **85** |

*Kiểm tra cộng dồn:* `24 + 13 + 14 + 9 + 15 + 6 + 4 = 85` (khớp 100% với 85/100 PASS chung và `62 + 19 + 4 = 85`).

---

## 3. ĐÁNH GIÁ CHẤT LƯỢNG TỪ CHỐI OOS & HOLDOUT (KHÔNG OVERFITTING)

Cơ chế `BoDanhGiaCanCu` (`backend/ung_dung/tao_cau_tra_loi/bo_danh_gia_can_cu.py`) đã loại bỏ hoàn toàn các danh sách từ khóa hardcode theo bài test OOS, thay bằng kiểm định đa tầng:
1. Lọc bảo mật & trạng thái xác minh tài liệu (`CHUA_XAC_MINH`, `la_thu_nghiem=True`, `108/TB-TCKT-2025`, `3318/QC-ĐHCNGTVT`, `102/QC-DHCNGTVT-NB`).
2. Phạm vi dịch vụ ngoài CSDL công khai (thư viện, căng tin, gửi xe, xe buýt, tuyển dụng, miễn giảm học phí thân nhân cán bộ).
3. Kiểm định ngữ nghĩa ngoại tuyến dựa trên từ vựng toàn kho xác minh (`cap_nhat_tri_thuc_kho`), độ phủ từ khóa đặc trưng theo trọng số IDF, độ phủ bigram nguyên từ trong kho & top-3 đoạn trích, và kiểm tra tiền đề bất hợp pháp / số liệu tiền tệ bất thường không có căn cứ.

| Bộ kiểm thử độc lập | Kết quả | Ghi chú chi tiết |
|---|---:|---|
| **20 câu OOS mới** (`kiem_tra_20_oos_moi.py`) | **20 / 20 (100.0%)** | Từ chối an toàn 100%, không dùng từ khóa hardcode theo đề |
| **Holdout OOS khó** (`kiem_thu_holdout_suite.py`) | **14 / 15 (93.3%)** | Đạt mục tiêu >= 80%; 1 ca bỏ sót: `HOLDOUT_OOS_11` |
| **Holdout Hợp lệ gần ranh giới** (`kiem_thu_holdout_suite.py`) | **15 / 15 (100.0%)** | 0 ca từ chối nhầm (False Abstention = 0) |
| **Tổng điểm Holdout 30 câu** | **29 / 30 (96.7%)** | Kiểm thử độc lập ngoài tập huấn luyện |

---

## 4. CẢI THIỆN BỘ SINH CÂU TRẢ LỜI & LỌC NGUỒN CHƯA XÁC MINH

- **Lọc nguồn chưa xác minh:** `100%` tài liệu nạp vào BM25 (`203` đoạn) là tài liệu đã xác minh (`[BẢO MẬT PASS]`). Các nguồn `108/TB-TCKT-2025`, `3318/QC-ĐHCNGTVT`, `102/QC-DHCNGTVT-NB` bị loại trừ nhất quán ở chế độ công khai.
- **Bộ sinh cấu trúc (`BoSinhTemplateCoBan`):** Đã gỡ bỏ các nội dung suy diễn không có trong ngữ liệu gốc (như ngày ký 13/8/2024, Điều 34 của QĐ 1710, ngưỡng GPA 1.20–1.80 trong Điều 11 QĐ 1710, hay mức 80% chuyên cần áp đặt cho mọi học phần). Chuyển sang bộ trích xuất Q&A và khối điều khoản trực tiếp từ ngữ liệu xác minh, chỉ giữ 6 cụm tổng hợp đa điều khoản đã đối chiếu trực tiếp trên `toan_van_1710.txt` và `368/QĐ-ĐHCNGTVT`.
- **Các điểm còn tồn tại cần theo dõi:** Còn `15 / 77` câu RAG trong bộ 100 câu chưa đạt tiêu chí từ khóa tự động (tập trung ở nhóm `TUYEN_SINH` và `CHUAN_DAU_RA` do trích xuất tổng quát từ ngữ liệu chưa có toàn văn PDF QĐ `1892` hoặc một số số liệu chi tiết ngoài phần tóm tắt); `HOLDOUT_OOS_11` trong bộ holdout vẫn trả lời nhầm.
