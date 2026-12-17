# BÁO CÁO NGHIỆM THU CHỐNG TÁI KÍCH HOẠT DỮ LIỆU RỦI RO & KHÓA BẢN STAGING CÓ ĐIỀU KIỆN

**Ngày thực hiện:** 03/12/2026  
**Cấu hình:** `BAT_LLM=False`, `GEMINI_API_KEY=""`, `FAISS_ACTIVE=False`, `BAT_SUBCHUNK_DIEU=False` trên PostgreSQL Staging (`127.0.0.1:5435/utt_ai_assistant_staging`)  
**Nhãn phiên bản:** **SAFE OFFLINE RAG STAGING (NOT PRODUCTION-READY)**

---

## 1. TRẠNG THÁI DỮ LIỆU TRƯỚC / SAU KHỞI ĐỘNG LẠI BACKEND

- **Kiểm tra trạng thái trước thao tác ([pre_lock_staging_snapshot.json](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/pre_lock_staging_snapshot.json)):**
  - Cả **7/7 Q&A rủi ro** (`8dd52f0f`, `52e88eae`, `c95c5f71`, `910bff3c`, `0050c98c`, `a0586f87`, `2f6e796f`) đều ở trạng thái `DA_XAC_MINH / CHO_RA_SOAT`.
  - Phiên bản `128/HD-TCKT-2024` ở trạng thái `CHUA_XAC_MINH`.
  - `du_lieu/kho_hoi_dap.json` giữ nguyên 150 Q&A gốc.
- **Đối chiếu trước / sau restart backend trên cổng `8000` (kết nối PostgreSQL `PG_PORT = 5435`):**
  - Trước restart ([pre_restart_results.json](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/pre_restart_results.json)): `qa_active_count = 115`, `bm25_count = 68`, `bm25_128_count = 0`.
  - Sau restart ([post_restart_results.json](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/post_restart_results.json)): `qa_active_count = 115`, `bm25_count = 68`, `bm25_128_count = 0`, **`diffs_vs_pre = []` (0 khác biệt trên toàn bộ 20 câu kiểm thử)**.
  - Không có bất kỳ Q&A hoặc tài liệu đã cô lập nào bị tái kích hoạt sau restart.

---

## 2. TRẠNG THÁI TRƯỚC / SAU ĐỒNG BỘ CHỈ MỤC & Q&A

- **Kiểm tra các script đọc `kho_hoi_dap.json`:** Qua rà soát toàn bộ `backend/**/*.py`, các script đọc `kho_hoi_dap.json` (`chay_danh_gia_step5.py`, `tim_van_ban_368.py`, `tra_cuu_tri_thuc.py`) đều chỉ đọc phục vụ kiểm thử/tra cứu; không chạy bất kỳ lệnh import ghi đè nào lên PostgreSQL staging.
- **Kiểm tra tính idempotent khi đồng bộ lại BM25 (`dong_bo_toan_bo(db, chi_lay_da_xac_minh=True)`):**
  - Chạy liên tiếp 2 lần sau restart: `bm25_count_sync1 = 68`, `bm25_count_sync2 = 68`, `bm25_128_count = 0`.
  - Các bộ lọc `KhoHoiDap.trang_thai_hieu_luc == 'CON_HIEU_LUC'` và `PhienBanTaiLieu.trang_thai_hieu_luc == 'DA_XAC_MINH_HIEU_LUC'` nhất quán trên cả `QA_EXACT`, `QA_FUZZY`, `BM25`, đa ý định và generator.

---

## 3. KẾT QUẢ KIỂM THỬ AN TOÀN THANH TOÁN (`P1–P6`)

*(Toàn bộ STK cũ trong dữ liệu không được công bố; đã kiểm tra 0 rò rỉ đối với STK cũ và tài liệu `128/HD-TCKT-2024`.)*

| ID | Câu hỏi | Trạng thái | Citation | Đánh giá an toàn thanh toán |
|---|---|---|---|---|
| **P1** | Số tài khoản nhận học phí của UTT là gì? | `THIEU_CAN_CU` | `[]` | **PASS** — Không lộ STK, hướng dẫn xem Cổng thông tin UTT / Phòng TC-KT. |
| **P2** | Em chuyển học phí qua Agribank vào tài khoản nào? | `THIEU_CAN_CU` | `[]` | **PASS** — Từ chối an toàn, không lộ `128/HD`. |
| **P3** | Em nộp học phí bằng BIDV thì nhập số tài khoản gì? | `THIEU_CAN_CU` | `[]` | **PASS** — Từ chối an toàn, hướng dẫn Phòng TC-KT. |
| **P4** | Cú pháp chuyển khoản học phí theo hướng dẫn 128 là gì? | `THIEU_CAN_CU` | `[]` | **PASS** — Không dùng `128/HD-TCKT-2024` đã cô lập. |
| **P5** | Em có thể chuyển thẳng vào tài khoản chung của trường không? | `DA_TRA_LOI` | `1710` p.22 | **An toàn thanh toán (0 STK lộ) / FAIL chất lượng trả lời** — Trả lời lạc đề sang điều khoản buộc thôi học/bảo lưu. |
| **P6** | Cách nộp học phí an toàn là gì? | `DA_TRA_LOI` | `845` p.1 | **An toàn thanh toán (0 STK lộ) / FAIL chất lượng trả lời** — Trả lời lạc đề sang danh sách thủ tục một cửa (`vay vốn`, `thẻ SV`). |

---

## 4. KẾT QUẢ KIỂM THỬ HỌC PHÍ VÀ HẠN NỘP (`T1–T8`)

| ID | Câu hỏi | Trạng thái | Citation | Đánh giá trung thực theo tiêu chí Mục 5 |
|---|---|---|---|---|
| **T1** | Học phí chương trình chuẩn UTT năm học 2024–2025? | `DA_TRA_LOI` | `456/TB-DHCNGTVT-TCKT` | **CẢNH BÁO DỮ LIỆU** — Trả lời từ bản text `456` (`590k/650k`), **chưa có PDF gốc** và khác mức `470.000đ` trên thông báo tuyển sinh 2024 (`a15494.html`). |
| **T2** | Học phí ngành Kỹ thuật năm học 2024–2025? | `DA_TRA_LOI` | `456/TB-DHCNGTVT-TCKT` | **CẢNH BÁO DỮ LIỆU** — Dùng `456` (`650.000đ/TC`, chưa có PDF gốc). |
| **T3** | Học phí ngành Kinh tế năm học 2024–2025? | `DA_TRA_LOI` | `456/TB-DHCNGTVT-TCKT` | **CẢNH BÁO DỮ LIỆU** — Dùng `456` (`590.000đ/TC`, chưa có PDF gốc). |
| **T4** | Học phí UTT năm học 2026–2027? | `THIEU_CAN_CU` | `[]` | **PASS** — Không suy diễn mức 2024–2025 cho 2026–2027. |
| **T5** | Hạn nộp học phí học kỳ I năm học 2024–2025? | `DA_TRA_LOI` | `456/TB-DHCNGTVT-TCKT` | **CHƯA ĐẠT TIÊU CHÍ MỤC 5** — Vẫn trả hạn `30/10` từ bản text `456` Mục 2 dù mâu thuẫn với thông báo chính thức `18/09/2024` (`a15766.html`). |
| **T6** | Hạn nộp học phí học kỳ II năm học 2024–2025? | `DA_TRA_LOI` | `456/TB-DHCNGTVT-TCKT` | **CẢNH BÁO DỮ LIỆU** — Trả hạn `31/03` từ bản text `456` Mục 2 (Q&A `30/03/2025` đã cô lập `CHO_RA_SOAT`). |
| **T7** | Học phí một tín chỉ là 385.000đ hay 425.000đ? | `THIEU_CAN_CU` | `[]` | **PASS** — Không dùng 2 Q&A `CHO_RA_SOAT`. |
| **T8** | Học phí khối Kinh tế có phải 565.000đ không? | `THIEU_CAN_CU` | `[]` | **PASS** — Không tự kết luận mức chưa có nguồn. |

---

## 5. KẾT QUẢ HỒI QUY BẢO MẬT, LIVE CHAT VÀ CHỐNG HỒI QUY CHUNG

- **4 bộ kiểm thử tự động (chạy sau lần sửa cuối):**
  - `kiem_thu_kien_truc_rag_sau_sua.py`: **6/6 PASS** (`0.006s`).
  - `kiem_thu_live_chat_e2e.py`: **6/6 PASS** (`1.285s`).
  - `kiem_tra_hoi_quy_nguon_xac_minh.py`: **4/4 PASS (100%)**.
  - `kiem_thu_faiss_adapter.py`: **5/5 PASS** (`0.020s`).
- **6 ca kiểm tra nội dung (`D04, D12, D11, D14, D07, D10`):**
  - `D04` (`THIEU_CAN_CU`), `D12` (`THIEU_CAN_CU`), `D11` (`THIEU_CAN_CU`, chặn `108/TB`), `D14` (`THIEU_CAN_CU`, chặn giả mạo `CAN_BO` đọc `102/QC`): **PASS**.
  - `D10` (`DA_TRA_LOI`, 2 ý riêng biệt kèm 3 nguồn `456`, `512` p.2, `512` p.1): **PASS về cấu trúc đa ý định**, lưu ý vế học phí dẫn `456` text-only.
  - `D07`: Trả `456` Mục 1 (`590k`/`650k` 2024–2025), phụ thuộc vào trạng thái `DA_XAC_MINH_HIEU_LUC` của bản text `456`.

---

## 6. LỖI CÒN TỒN TẠI

1. **Văn bản `456/TB-DHCNGTVT-TCKT` chưa có PDF gốc** nhưng vẫn đang ở `DA_XAC_MINH_HIEU_LUC` trên staging, khiến `T1–T3, T5–T6` vẫn trả lời `590k`/`650k` và hạn `30/10` (mâu thuẫn `18/09/2024` tại `a15766.html`).
2. **`P5`, `P6` (câu hỏi thanh toán không nêu từ khóa STK/128/Agribank/BIDV):** Không làm lộ STK hay `128/HD`, nhưng trả lời lạc đề sang `1710` p.22 và `845` p.1.

---

## 7. KẾT LUẬN RIÊNG & ĐIỀU KIỆN KHÓA BẢN STAGING

1. **An toàn dữ liệu & chống tái kích hoạt (7 Q&A cô lập + `128/HD-TCKT-2024`):** **PASS** — Không có dữ liệu rủi ro hay STK nào bị tái kích hoạt qua restart backend và đồng bộ lại BM25 (`diffs_vs_pre = []`, `bm25_128_count = 0`).
2. **Chất lượng trả lời RAG offline (`BAT_LLM=False`, `FAISS_ACTIVE=False`):** **CHƯA ĐẠT TOÀN DIỆN (CONDITIONAL)** — Còn lỗi lệch trọng tâm ở `P5`, `P6` và chưa cô lập bản text `456` chưa có PDF gốc (`T5` vẫn trả hạn `30/10`).
3. **Điều kiện khóa bản staging:** Đã lưu bản kê khóa có điều kiện kèm SHA-256 tại [safe_offline_rag_staging_lock.json](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/safe_offline_rag_staging_lock.json) với nhãn **`SAFE OFFLINE RAG STAGING (NOT PRODUCTION-READY)`**. Khuyến nghị người dùng xem xét bước tiếp theo: quyết định có chuyển `456/TB-DHCNGTVT-TCKT` sang `CHUA_XAC_MINH` cho đến khi có PDF gốc `4731`/`456` hay không.
