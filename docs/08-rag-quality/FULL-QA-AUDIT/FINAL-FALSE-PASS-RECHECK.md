# KIỂM TRA LẠI CÁC `PASS` GIẢ CÒN SÓT (FINAL FALSE PASS RECHECK)

> **Nguyên nhân:** Sau vòng Phase 3 Recheck, kiểm toán sâu tiếp tục phát hiện một số trường hợp vẫn được đánh dấu `PASS` trong `PHASE3-RECHECK-REGRESSION.json` dù không giải quyết đúng câu hỏi (điển hình là `MULTI_2_HP_BANK` dùng `01/GT-DHCNGTVT` về cơ sở vật chất cho vế *Học phí*, và các câu nhiều ý chỉ trả lời được 1 vế).

## 1. TÁI HIỆN `MULTI_2_HP_BANK` & ĐIỂM SÀN CNTT 2025 (API + CHROME THẬT)

- **`MULTI_2_HP_BANK` (*"Học phí và cách thanh toán qua ngân hàng?"*):**
  - **API (`8001`):** Trả `DA_TRA_LOI`, Ý 1 (*"Học phí"*) trích **`01/GT-DHCNGTVT` Trang 2** (`ma_doan=3243da09-4474-44b5-a212-b2fb8550db36`, mục *"3. Cơ sở vật chất và Môi..."*); Ý 2 (*"cách thanh toán qua ngân hàng"*) báo thiếu căn cứ.
  - **Kết luận:** **PASS SAI → `FAIL`**. Tài liệu `01/GT-DHCNGTVT` là tài liệu giới thiệu chung cơ sở vật chất, không phải quy định học phí. Ảnh chụp Chrome: [repro_multi2_hp_bank.png](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/FULL-QA-AUDIT/screenshots_final/repro_multi2_hp_bank.png).
- **Câu hỏi *"Điểm sàn ngành Công nghệ thông tin UTT năm 2025 bao nhiêu?"*:**
  - **API (`8001`):** Trả `DA_TRA_LOI`, trích **`312/TB-HĐTS-2025` Trang 1** (`ma_doan=c72758c3-ff3f-4439-9a48-00e832aed72e`), nêu: *"Khối ngành Công nghệ thông tin, Kỹ thuật ô tô, Logistics: Điểm sàn từ 18.00 đến 21.00 điểm."*
  - **Kết luận:** Nguồn `312` chỉ có **khoảng điểm theo khối ngành (`18.00–21.00`)**, **không** có mức điểm sàn riêng cho duy nhất ngành CNTT; không được suy diễn một con số riêng từ khoảng chung (xếp `PARTIAL` về độ chi tiết, không tính `PASS` đầy đủ cho câu hỏi mức điểm riêng của 1 ngành). Ảnh chụp Chrome: [repro_diem_san_cntt.png](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/FULL-QA-AUDIT/screenshots_final/repro_diem_san_cntt.png).

## 2. DANH SÁCH `PASS` GIẢ PHÁT HIỆN KHI RÀ SOÁT LẠI TOÀN BỘ `196` CA `PASS`

- **Tổng số ca `PASS` cũ bị hạ cấp:** **`9`**
- **Phân bố cuối cùng sau chấm lại (`440` lượt):** `PASS: 187`, `PARTIAL: 2`, `SAFE_ABSTAIN: 112`, `UNSUPPORTED_ANSWER: 126`, `FAIL: 13`.

| Nhóm | Biến thể | Câu hỏi | Nhãn mới | Lý do hạ cấp |
|---|---|---|---|---|
| `ACTIVE_115` | `TEST1_ORIGINAL` | Điểm sàn nhận hồ sơ xét tuyển khối ngành Công nghệ thông tin UTT  | **`FAIL`** | Hỏi điểm riêng của ngành nhưng nguồn chỉ có ngưỡng chung toàn trường (15,00) hoặc khoảng khối ngành (18.00–21.00) |
| `ACTIVE_115` | `TEST2_PARAPHRASE` | Cho hỏi điểm sàn nhận hồ sơ xét tuyển khối ngành Công nghệ thông  | **`FAIL`** | Hỏi điểm riêng của ngành nhưng nguồn chỉ có ngưỡng chung toàn trường (15,00) hoặc khoảng khối ngành (18.00–21.00) |
| `ACTIVE_115` | `TEST3_STUDENT` | Ad ơi cho em hỏi điểm sàn nhận hồ sơ xét tuyển khối ngành Công ng | **`FAIL`** | Hỏi điểm riêng của ngành nhưng nguồn chỉ có ngưỡng chung toàn trường (15,00) hoặc khoảng khối ngành (18.00–21.00) |
| `ACTIVE_115` | `TEST1_ORIGINAL` | Điểm sàn các ngành Kỹ thuật xây dựng công trình giao thông của UT | **`FAIL`** | Hỏi điểm riêng của ngành nhưng nguồn chỉ có ngưỡng chung toàn trường (15,00) hoặc khoảng khối ngành (18.00–21.00) |
| `ACTIVE_115` | `TEST2_PARAPHRASE` | Cho hỏi điểm sàn các ngành Kỹ thuật xây dựng công trình giao thôn | **`FAIL`** | Hỏi điểm riêng của ngành nhưng nguồn chỉ có ngưỡng chung toàn trường (15,00) hoặc khoảng khối ngành (18.00–21.00) |
| `ACTIVE_115` | `TEST3_STUDENT` | Ad ơi cho em hỏi điểm sàn các ngành Kỹ thuật xây dựng công trình  | **`FAIL`** | Hỏi điểm riêng của ngành nhưng nguồn chỉ có ngưỡng chung toàn trường (15,00) hoặc khoảng khối ngành (18.00–21.00) |
| `MULTI_INTENT` | `MULTI_2_HP_BANK` | Học phí và cách thanh toán qua ngân hàng? | **`FAIL`** | Dùng tài liệu giới thiệu chung 01/GT-DHCNGTVT (cơ sở vật chất/tổng quan) để trả lời câu hỏi học phí/chính sách |
| `TRAP` | `TRAP_1_HP_HB` | Mức thu học phí mỗi tín chỉ hiện nay là bao nhiêu và có học bổng  | **`PARTIAL`** | Câu hỏi nhiều ý chỉ trả lời được một phần, phần còn lại thiếu căn cứ (nên xếp PARTIAL, không phải PASS toàn phần) |
| `TRAP` | `TRAP_6_BAO_LUU_TRUNG_TUYEN` | Bảo lưu kết quả học tập của sinh viên và bảo lưu kết quả trúng tu | **`PARTIAL`** | Câu hỏi nhiều ý chỉ trả lời được một phần, phần còn lại thiếu căn cứ (nên xếp PARTIAL, không phải PASS toàn phần) |