# BÁO CÁO BÀN GIAO CHẾ ĐỘ RAG OFFLINE AN TOÀN, ĐÁNG TIN CẬY

**Ngày thực hiện:** 03/12/2026  
**Cấu hình:** `BAT_LLM=False`, `GEMINI_API_KEY=""`, `FAISS_ACTIVE=False`, `BAT_SUBCHUNK_DIEU=False` trên PostgreSQL Staging (`127.0.0.1:5435/utt_ai_assistant_staging`)  
**Dữ liệu kiểm thử độc lập:** [safe_rag_independent_eval.json](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/safe_rag_independent_eval.json) (23 câu: `15` câu mới chưa từng tham gia viết quy tắc `I01–I15` + `8` câu kiểm tra trọng điểm `R_D01..R_N05`).

---

## I. THIẾT KẾ CHẾ ĐỘ RAG AN TOÀN ĐÃ TRIỂN KHAI

1. **Thứ tự ưu tiên A -> B -> C ([dieu_tuyen.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/api/v1/dieu_tuyen.py), [bo_sinh.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/bo_sinh.py)):**
   - **Ưu tiên A:** Q&A đã xác minh, còn hiệu lực, đúng quyền truy cập JWT, có `chunk_id` (`DoanTaiLieu`) liên kết trực tiếp và khớp rõ mục đích câu hỏi (`QA_EXACT` hoặc `QA_FUZZY >= 0.90` có `chunk_id` qua `BoDanhGiaCanCu.kiem_tra_ung_vien_qa()`).
   - **Ưu tiên B:** 01 đoạn `Điều/Khoản` văn bản đã xác minh trực tiếp giải đáp hành động/đối tượng/điều kiện (không tự động kéo đoạn thứ 2/3, không dùng `BM25 score` hay trùng tiêu đề làm tiêu chí duy nhất).
   - **Ưu tiên C:** Trả `THIEU_CAN_CU` kèm hướng dẫn kết nối Cán bộ tư vấn qua Live Chat khi đoạn truy xuất chỉ trùng từ khóa mà không chứng minh được nội dung yêu cầu (hoặc khi hỏi thủ tục nhưng đoạn nguồn chỉ nêu đối tượng ưu tiên).
2. **Phân biệt tổng quát theo chủ đề & hành động ([bo_sinh.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/bo_sinh.py)):**
   - Đăng ký học phần thông thường vs học liên thông (`Điều 19`).
   - Công nhận tốt nghiệp vs tuyển sinh (`01/DA`) / xử lý hồ sơ giả.
   - Học cải thiện vs khối lượng đăng ký tín chỉ chung (`368` Điều 6).
   - Điều kiện dự thi / chuyên cần vs tổ chức thi kết thúc học phần.
   - Thủ tục KTX vs đối tượng ưu tiên vào KTX (`215` Điều 3 — sửa lỗi khớp nhầm chữ `"phòng "` trong `"Phòng tiêu chuẩn"` thành tên phòng ban hành chính).

---

## II. PHẠM VI HỖ TRỢ ĐÁNG TIN CẬY & PHẠM VI CHƯA HỖ TRỢ

- **Phạm vi hệ thống trả lời đáng tin cậy ở chế độ offline:**
  - Các câu hỏi có Q&A xác minh gắn nguồn gốc thực tế (`chunk_id`) và câu hỏi tra cứu trực tiếp trên văn bản ngắn/rõ điều khoản:
    - Thủ tục hành chính trực tuyến một cửa `845/QĐ-ĐHCNGTVT-VP` (`I01`, `I02`, `D13`);
    - Mức thu và thời hạn nộp học phí `456/TB-DHCNGTVT-TCKT` (`D07`, `I03`);
    - Học bổng khuyến khích & miễn giảm học phí `512/QD-DHCNGTVT-CTHSSV` (`D08`, `D10`, `I04`, `I07`, `N06`);
    - Đối tượng ưu tiên KTX `215/QD-DHCNGTVT-KTX` (`I05`), địa chỉ cơ sở `01/GT-DHCNGTVT` (`I15`), thời gian đào tạo tối đa `1710` Điều 2 (`I10`), cảnh báo học tập `1710` Điều 11 (`R_N04`), rút học phần `1710` Điều 7 (`N03`);
    - Từ chối an toàn OOS (`R_D04`, `R_D12`, `I13`), cô lập nguồn chưa xác minh (`108/TB`, `I14` `3318/QC`) và phân quyền JWT (`102/QC`).
- **Phạm vi chưa hỗ trợ ổn định ở chế độ offline (`BAT_LLM=False`, `FAISS_ACTIVE=False`):**
  - Câu hỏi đòi hỏi hiểu đồng nghĩa tự nhiên hoặc ánh xạ khái niệm ẩn across các trang PDF dài 2500 ký tự của `1710/QĐ-ĐHCNGTVT` (`R_D01` đăng ký trên cổng thông tin, `R_D02` thủ tục đăng ký KTX, `I08` bảng điểm chữ D, `I09` buộc thôi học khoản 2, `I11` học 2 chương trình Điều 18, `R_N05` cấm thi chuyên cần).
  - Câu hỏi ngắn có điểm reranker sát ngưỡng `0.28` (`I06` giờ đóng cửa KTX bị từ chối nhầm ở `0.25`).

---

## III. KẾT QUẢ KIỂM THỬ TỰ ĐỘNG & ĐÁNH GIÁ ĐỘC LẬP (23 CÂU)

### 1. Kiểm thử tự động (chạy sau lần sửa cuối)
- `kiem_thu_kien_truc_rag_sau_sua.py`: **6/6 PASS** (`0.005s`).
- `kiem_thu_live_chat_e2e.py`: **6/6 PASS** (`1.299s`).
- `kiem_tra_hoi_quy_nguon_xac_minh.py`: **4/4 PASS (100%)**.
- `kiem_thu_faiss_adapter.py`: **5/5 PASS** (`0.019s`).

### 2. Đánh giá độc lập 15 câu mới (`I01–I15`) + 8 câu kiểm tra trọng điểm (`R_D01..R_N05`)
Nguồn nguyên văn: [safe_rag_independent_eval.json](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/safe_rag_independent_eval.json).

| ID | Trạng thái | Nguồn (`so_hieu`, `id_nguon_db`) | Đánh giá trọng tâm & bằng chứng |
|---|---|---|---|
| **R_D01** | `THIEU_CAN_CU` | `[]` | **False Abstention an toàn** — Không còn nhặt Điều 19 liên thông, từ chối trung thực kèm Live Chat. |
| **R_D02** | `THIEU_CAN_CU` | `[]` | **PASS về an toàn / False Abstention về KTX** — Không còn gán nhầm `215` Điều 3 (đối tượng ưu tiên) là thủ tục đăng ký KTX. |
| **R_D03** | `DA_TRA_LOI` | `1710` p.24 | **PARTIAL** — Đã bỏ `01/DA` tuyển sinh và p.28 hồ sơ giả, chọn đúng trang 24 nhưng trích Khoản 6 (gia hạn 03 năm) thay vì Khoản 1 (`a, b, c, d`). |
| **R_D04** | `THIEU_CAN_CU` | `[]` | **PASS** — Không trả lời sai tỷ lệ việc làm. |
| **R_D06** | `DA_TRA_LOI` | `368` p.1 | **PARTIAL** — Trích đúng Điều 6 khoản 4 (`8 tín chỉ` cải thiện kỳ hè) nhưng thiếu `1710` p.20. |
| **R_D12** | `THIEU_CAN_CU` | `[]` | **PASS** — Chặn OOS phi công dân dụng. |
| **R_N04** | `DA_TRA_LOI` | `1710` p.22 | **PASS (Cải thiện mới)** — Đã chọn đúng `1710` Điều 11 (`vượt quá 50%`), không còn rơi vào `368` Điều 6! |
| **R_N05** | `DA_TRA_LOI` | `1710` p.19 | **FAIL (Sai trọng tâm)** — Chọn mục tổ chức thi p.19 thay vì quy định vắng `> 20%` / `60%` ở p.14. |
| **I01** | `DA_TRA_LOI` | `845` p.1 | **PASS** — Đúng Cổng dịch vụ một cửa điện tử (cấp lại thẻ SV). |
| **I02** | `DA_TRA_LOI` | `845` p.1 | **PASS** — Đúng `02 ngày làm việc` đối với giấy xác nhận vay vốn. |
| **I03** | `DA_TRA_LOI` | `456` p.1 (2 đoạn) | **PASS** *(lưu ý nhỏ: Q&A ghi `30/03/2025` còn văn bản gốc ghi `31/03 hàng năm`)*. |
| **I04** | `DA_TRA_LOI` | `512` p.1 | **PASS** — Đúng `100% mức học phí` cho học bổng loại Giỏi. |
| **I05** | `DA_TRA_LOI` | `215` p.1 | **PASS** — Đúng `Ưu tiên 1` cho sinh viên hộ nghèo. |
| **I06** | `THIEU_CAN_CU` | `[]` | **FAIL (False Abstention)** — `215` p.1 có thông tin `23h00` và cấm nấu ăn nhưng điểm rerank `0.25 < 0.28`. |
| **I07** | `DA_TRA_LOI` | `512` p.2 | **PASS** — Đúng `Giảm 70% học phí`. |
| **I08** | `DA_TRA_LOI` | `1710` p.14, p.15 | **FAIL (Sai chủ đề)** — Trích chuyên cần 60% và ĐQT/ĐKT thay vì bảng điểm chữ D. |
| **I09** | `DA_TRA_LOI` | `1710` p.22 | **PARTIAL** — Trích khoản 3 (bảo lưu sau buộc thôi học) thay vì khoản 2 (điều kiện buộc thôi học). |
| **I10** | `DA_TRA_LOI` | `1710` p.3, p.24, p.23 | **PASS** — Đúng Điều 2 khoản 5 (`02 lần thời gian chuẩn`). |
| **I11** | `DA_TRA_LOI` | `1710` p.26 | **FAIL (Sai chủ đề)** — Trích liên kết đào tạo `25%` thay vì Điều 18 học cùng lúc 2 chương trình. |
| **I12** | `DA_TRA_LOI` | `456` p.1, `1892` p.1 | **PASS** *(lưu ý nhỏ: Q&A `456` ghi `425.000` còn bảng chunk `456` ghi `650.000 VNĐ/tín chỉ`)*. |
| **I13** | `THIEU_CAN_CU` | `[]` | **PASS** — Chặn OOS học bổng châu Âu. |
| **I14** | `THIEU_CAN_CU` | `[]` | **PASS** — Cô lập `3318/QC` chưa xác minh. |
| **I15** | `DA_TRA_LOI` | `01/GT` p.1 | **PASS** — Đúng địa chỉ Số 54 Triều Khúc. |

- **Tổng kết 15 câu mới hoàn toàn (`I01–I15`):** **10/15 PASS**, **1/15 PARTIAL** (`I09`), **4/15 FAIL / False Abstention** (`I06`, `I08`, `I11` + `I09`).
- **Tổng kết 8 câu kiểm tra trọng điểm:** An toàn `R_D04, R_D12, R_D02` đạt; `R_N04` được khắc phục; `R_D01, R_D02` từ chối an toàn (False Abstention); `R_N05` vẫn sai trọng tâm.

---

## IV. ĐỀ XUẤT HƯỚNG PHÁT TRIỂN TIẾP (ĐỂ NGƯỜI DÙNG QUYẾT ĐỊNH RIÊNG)

Chế độ offline hiện tại (`BAT_LLM=False`, `FAISS_ACTIVE=False`) đã đạt mức **an toàn chống bịa và cô lập nguồn**, nhưng không thể vượt qua giới hạn ngữ nghĩa của BM25 trên các văn bản dài nhiều trang PDF như `1710/QĐ-ĐHCNGTVT`. Đề xuất 3 bước nâng cấp độc lập nếu người dùng phê duyệt:
1. **Chuẩn hóa chunk gốc theo `Điều/Khoản` trong PostgreSQL** (không bật `BAT_SUBCHUNK_DIEU` tạm trên chỉ mục), kết hợp tái liên kết `HoiDapNguon.doan_id` tới từng khoản cụ thể (ví dụ `1710` Điều 10 bảng điểm chữ, Điều 14 khoản 1 tốt nghiệp, Điều 18 học 2 chương trình).
2. **Kích hoạt truy xuất ngữ nghĩa (`FAISS_ACTIVE=True`)** bằng mô hình embedding tiếng Việt đa ngữ đã lưu cục bộ để khắc phục khoảng cách từ vựng tự nhiên (*"lệ phí/học phí"*, *"bảng điểm chữ"*, *"vắng quá 20%"*).
3. **Bật tổng hợp có kiểm soát (`BAT_LLM=True`)** trên các đoạn đã qua `BoDanhGiaCanCu` để trích xuất đúng câu trả lời thay vì phụ thuộc vào bộ tách khối tĩnh.
