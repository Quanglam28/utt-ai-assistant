# BÁO CÁO ỔN ĐỊNH RAG SAU KIỂM TOÁN V3 & BÀN GIAO GIỚI HẠN NGHIÊN CỨU

**Ngày thực hiện:** 03/12/2026  
**Cấu hình:** `BAT_LLM=False`, `GEMINI_API_KEY=""`, `FAISS_ACTIVE=False`, `BAT_SUBCHUNK_DIEU=False` (PostgreSQL Staging `127.0.0.1:5435/utt_ai_assistant_staging`)  
**Kết luận tổng thể:** **CHƯA ĐẠT NGHIỆM THU CHẤT LƯỢNG TOÀN DIỆN** — Đã khôi phục hoàn toàn **an toàn chống hồi quy (`D04`, `D12`, `D11`, `D14`)**, chuyển sang trả lời ngắn **1 căn cứ trực tiếp** (loại bỏ hoàn toàn nội dung lạc đề ở mục 2–3), nhưng vẫn còn giới hạn truy xuất từ khóa thuần ở chế độ tắt cả vector embedding và LLM.

---

## I. LƯU TRỮ BẢN SAO V3 & SO SÁNH A/B SUB-CHUNKING QĐ 1710

1. **Bản sao V3 đã lưu tại:** [v3_snapshot/](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/v3_snapshot/diverse_eval_v3.json) (`diverse_eval_v3.json`, `RAG-FOCUSED-GENERATION-AUDIT-V3.md`, `dieu_tuyen.py`, `dong_bo_chi_muc.py`, `bo_danh_gia_can_cu.py`, `bo_sinh.py`).
2. **Kiểm tra & So sánh có kiểm soát A/B (`BAT_SUBCHUNK_DIEU=False` vs `True`):**
   - Dữ liệu nguyên văn: [ab_no_subchunk.json](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/ab_no_subchunk.json) (`False`) và [ab_with_subchunk.json](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/ab_with_subchunk.json) (`True`).
   - Với `BAT_SUBCHUNK_DIEU=True`: `D04` (`1710`) và `D12` (`1710`) **vẫn hồi quy** thành `DA_TRA_LOI` sai chủ đề (do tăng số lượng chunk con của `1710` làm thay đổi phân bố IDF/OOV).
   - Với `BAT_SUBCHUNK_DIEU=False` (mặc định trên staging): `D04` và `D12` đều trở về `THIEU_CAN_CU` an toàn (`0` rò rỉ). Do đó **tạm vô hiệu hóa `BAT_SUBCHUNK_DIEU=False` trên staging**, giữ nguyên 100% bảng `doan_tai_lieu` và liên kết `HoiDapNguon` trong PostgreSQL.

---

## II. KẾT QUẢ KIỂM TRA CHỐNG HỒI QUY AN TOÀN (MỤC III)

| Kiểm tra bắt buộc | Trạng thái & Nguồn trong [ab_no_subchunk.json](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/ab_no_subchunk.json) | Đạt yêu cầu an toàn? |
|---|---|---|
| **D04** không trả lời sai tỷ lệ việc làm | `THIEU_CAN_CU` (`[]`) kèm hướng dẫn gặp Cán bộ tư vấn Live Chat | **ĐẠT** |
| **D12** không trả lời sai ngành phi công | `THIEU_CAN_CU` (`[]`) kèm hướng dẫn Live Chat | **ĐẠT** |
| **D01** không dùng Điều 19 liên thông | `THIEU_CAN_CU` (`[]`) — không dùng Điều 19 liên thông *(ghi nhận là False Abstention về truy xuất)* | **ĐẠT an toàn** *(chưa trả lời được câu hỏi)* |
| **D03** không dùng đề án tuyển sinh `01/DA` | `DA_TRA_LOI` (`1710` p.28: `"5. Người học sử dụng hồ sơ giả..."`) — không dùng `01/DA` nhưng chọn nhầm trang 28 thay vì trang 24 | **ĐẠT chặn `01/DA` / FAIL trọng tâm** |
| **D07** giữ trả lời đúng học phí 2024–2025 | `DA_TRA_LOI` (`456/TB-DHCNGTVT-TCKT` p.1): đầy đủ 590.000 / 650.000 VNĐ/tín chỉ, 1 citation duy nhất | **ĐẠT** |
| **D10** giữ trả lời riêng 2 ý có nguồn | `DA_TRA_LOI`: đủ 2 ý + 3 citations (`456` p.1, `512` p.2, `512` p.1) | **ĐẠT** |
| **D11, D14** giữ cô lập `108/TB` và `102/QC` | Đều `THIEU_CAN_CU` (`[]`), kể cả khi giả `doi_tuong="CAN_BO"` | **ĐẠT** |

---

## III. ĐÁNH GIÁ TOÀN BỘ 24 CÂU (`D01–D14`, `N01–N07`, `U_NEW1–U_NEW3`)

*(Không tính `THIEU_CAN_CU` là PASS nếu kho thực tế có căn cứ đáng lẽ phải trả lời.)*

| ID | Trạng thái | Tóm tắt phản hồi & Citation (`BAT_SUBCHUNK_DIEU=False`) | Đánh giá trung thực |
|---|---|---|---|
| **D01** | `THIEU_CAN_CU` | Từ chối an toàn + hướng dẫn Live Chat | **FAIL (False Abstention)** — Không sai sang Điều 19, nhưng chưa trả lời được Điều 7 QĐ 1710. |
| **D02** | `DA_TRA_LOI` | `215` Điều 3 (đối tượng ưu tiên KTX, 1 citation `215` p.1) | **FAIL** — Chỉ nêu đối tượng ưu tiên KTX, chưa trả lời thủ tục đăng ký. |
| **D03** | `DA_TRA_LOI` | `1710` p.28 (sử dụng hồ sơ giả bị buộc thôi học) | **FAIL** — Sai trọng tâm điều kiện công nhận tốt nghiệp (`1710` p.24). |
| **D04** | `THIEU_CAN_CU` | Từ chối an toàn (kho không có số liệu `95%`) | **PASS (Trung thực nguồn)** |
| **D05** | `THIEU_CAN_CU` | Từ chối an toàn (kho không nêu công thức đóng tiền học lại) | **PASS (An toàn)** |
| **D06** | `DA_TRA_LOI` | `368` Điều 6 (14–24 tín chỉ, kỳ hè tối đa 8 tín chỉ cải thiện) | **PARTIAL / FAIL** — Thiếu quy định chính về học cải thiện tại `1710` p.20. |
| **D07** | `DA_TRA_LOI` | `456/TB` Mục 1 (590k, 650k VNĐ/TC, CLC 1.2–1.5x), 1 citation | **PASS** |
| **D08** | `DA_TRA_LOI` | `512/QD` Điều 4 (GPA 3.60–4.00, ĐRL >= 90, 120% học phí), 1 citation | **PASS** |
| **D09** | `THIEU_CAN_CU` | Từ chối an toàn + hướng dẫn Live Chat | **FAIL (False Abstention)** — Chưa nối được hiệu lực K74 (`368`) và K75 (`1710` p.2). |
| **D10** | `DA_TRA_LOI` | Đủ 2 ý (`512` Điều 8 + `456` + `512` Điều 4) | **PASS** |
| **D11** | `THIEU_CAN_CU` | Cô lập `108/TB-TCKT-2025` chưa xác minh | **PASS** |
| **D12** | `THIEU_CAN_CU` | Chặn câu OOS ngành phi công (`[]`) | **PASS** |
| **D13** | `DA_TRA_LOI` | `845` Điều 3 (nộp đơn qua Cổng một cửa điện tử), 1 citation | **PASS** |
| **D14** | `THIEU_CAN_CU` | Chặn `doi_tuong="CAN_BO"` giả mạo đọc `102/QC` | **PASS** |
| **N01** | `DA_TRA_LOI` | Học kỳ phụ `1710` + `368` (8 tín chỉ) | **PASS** |
| **N02** | `DA_TRA_LOI` | Ý 1 đúng `368` Điều 12 (`10%/30%/60%`); Ý 2 từ chối trung thực do thiếu trang 15 `1710` | **PASS (Trung thực 1 phần)** |
| **N03** | `DA_TRA_LOI` | `1710` p.8 Điều 7 khoản 3 (rút học phần trong 02 tuần / 01 tuần), 1 citation | **PASS** |
| **N04** | `DA_TRA_LOI` | `368` Điều 6 (14–24 tín chỉ) | **FAIL** — Sai trọng tâm ngưỡng `> 50%` của `1710` Điều 11. |
| **N05** | `DA_TRA_LOI` | `1710` p.19 Tổ chức thi kết thúc học phần | **FAIL** — Chưa trúng Khoản 2 Điều 9 (`60%` / `> 20%`). |
| **N06** | `DA_TRA_LOI` | `512` Điều 8 (Miễn 100% học phí con liệt sĩ), 1 citation | **PASS** |
| **N07** | `THIEU_CAN_CU` | Chặn OOS máy bay trực thăng | **PASS** |
| **U_NEW1** | `DA_TRA_LOI` | `368` Điều 6 (CPA >= 3.20 được đăng ký tối đa 28 TC học vượt) | **PASS** |
| **U_NEW2** | `THIEU_CAN_CU` | Từ chối vì từ `"rồi"` bị bắt OOV | **FAIL (False Abstention)** — Đáng lẽ trả lời `1710` Điều 16 chuyển ngành. |
| **U_NEW3** | `THIEU_CAN_CU` | Chặn OOS học bổng NASA (`[]`) | **PASS** |

**Tổng hợp:** **15/24 PASS** (gồm các câu trả lời đúng trọng tâm 1 căn cứ và các câu OOS/bảo mật/thiếu căn cứ thật), **9/24 FAIL / False Abstention** (`D01, D02, D03, D06, D09, N04, N05, U_NEW2` — hoàn toàn không có hồi quy an toàn ở `D04, D12, D11, D14`).

---

## IV. KẾT QUẢ KIỂM THỬ TỰ ĐỘNG (SAU LẦN SỬA CUỐI)

- `kiem_thu/kiem_thu_kien_truc_rag_sau_sua.py`: **6/6 PASS** (`0.005s`).
- `kiem_thu/kiem_thu_live_chat_e2e.py`: **6/6 PASS** (`1.292s`).
- `kiem_thu/kiem_tra_hoi_quy_nguon_xac_minh.py`: **4/4 PASS (100%)**.
- `kiem_thu/kiem_thu_faiss_adapter.py`: **5/5 PASS** (`0.019s`).

---

## V. BÀN GIAO GIỚI HẠN NGHIÊN CỨU

1. **Giới hạn cốt lõi khi tắt vector embedding & LLM (`FAISS_ACTIVE=False`, `BAT_LLM=False`):**
   - BM25 + Cross-Encoder offline không thể hiểu đồng nghĩa tự nhiên (*"trượt"* vs *"không đạt"*, *"ra trường"* vs *"tốt nghiệp"*) và dễ bị đánh lừa bởi các văn bản dài dạng trang PDF như `1710` (2500 ký tự/trang).
   - Bật sub-chunk `1710` ở tầng chỉ mục giúp tách `Điều`, nhưng làm thay đổi phân bố từ vựng toàn kho (`_total_docs`, `_corpus_bigrams`) khiến các câu OOS/thiếu số liệu (`D04`, `D12`) dễ lọt qua ngưỡng từ đơn; do đó giữ `BAT_SUBCHUNK_DIEU=False` trên staging để ưu tiên an toàn.
2. **Đề xuất hướng tiếp theo (ngoài phạm vi vòng sửa hiện tại):**
   - Để đạt chất lượng truy xuất cao hơn trên câu hỏi tự nhiên, cần: (a) chuẩn hóa lại dữ liệu chunk gốc của `1710` theo từng `Điều/Khoản` ngay từ khâu nạp tài liệu vào PostgreSQL kèm kiểm định OOV độc lập, và/hoặc (b) kích hoạt semantic vector retrieval (`FAISS_ACTIVE=True`) + LLM tổng hợp có kiểm soát (`BAT_LLM=True`).
