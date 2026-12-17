# BÁO CÁO ĐỐI CHIẾU HỌC PHÍ VỚI WEBSITE CHÍNH THỨC & KIỂM TRA AN TOÀN THANH TOÁN

**Ngày thực hiện:** 03/12/2026  
**Cấu hình:** `BAT_LLM=False`, `GEMINI_API_KEY=""`, `FAISS_ACTIVE=False`, `BAT_SUBCHUNK_DIEU=False` trên PostgreSQL Staging (`127.0.0.1:5435/utt_ai_assistant_staging`)  
**Trạng thái:** Đã cô lập thông tin thanh toán chưa xác minh (`128/HD-TCKT-2024`) và giữ nguyên cô lập 5 Q&A học phí mâu thuẫn (`CHO_RA_SOAT`); **chưa tự nạp văn bản mới hoặc sửa 150 Q&A gốc**, dừng chờ nghiệm thu.

---

## A. ĐỐI CHIẾU NGUỒN HỌC PHÍ CÔNG KHAI (`utt.edu.vn`) VỚI POSTGRESQL & Q&A

| Nguồn | Ngày ban hành / Phạm vi | Mức học phí ghi nhận | Trạng thái lưu trữ & Mức độ xác minh |
|---|---|---|---|
| **Thông báo tuyển sinh ĐHCQ 2024** (`a15494.html`, `utt.edu.vn`) | Tuyển sinh 2024 (năm học 2024–2025), chương trình chuẩn | **470.000 VNĐ/tín chỉ** (theo NĐ 97/2023/NĐ-CP) | Công khai trên `utt.edu.vn`; **chưa có trong PostgreSQL staging**. |
| **Thông báo thu học phí HK1 2024–2025** (`a15766.html`, dẫn chiếu **`4731/TB-ĐHCNGTVT`** ngày `25/06/2024`) | HK1 năm học 2024–2025 (hạn nộp `01/08–18/09/2024`) | Văn bản gốc quy định mức thu 2024–2025 đính kèm `4731/TB-ĐHCNGTVT` (bản PDF đính kèm chưa tải vào kho) | Công khai trên `utt.edu.vn`; **chưa có bản PDF `4731/TB-ĐHCNGTVT` trong PostgreSQL staging**. |
| **Bản text `456/TB-DHCNGTVT-TCKT` trong staging** | Năm học 2024–2025 (`ngay_ban_hanh = 2024-08-20` trong DB) | Kinh tế/KHXH/Logistics: **590.000đ/TC**; Kỹ thuật/CNTT/Ô tô/Xây dựng: **650.000đ/TC**; CLC: **1.2–1.5x** | Chỉ có **bản text trong PostgreSQL staging**, **không có tệp PDF gốc** và không tìm thấy số hiệu `456/TB-DHCNGTVT-TCKT` trên `utt.edu.vn`. Cần đối chiếu xem `456` có phải văn bản nội bộ/đính chính sau `4731` hay dữ liệu nạp tổng hợp. |
| **Thông báo mức thu học phí 2026–2027** (`a17279.html`, ngày `21/07/2026`) | Năm học **2026–2027** (áp dụng cho các khóa tương ứng, ví dụ Khóa 74 trở về trước) | Kinh doanh/Quản lý: **590.000đ/TC**; CNTT/CNKT/Môi trường/Vận tải: **650.000đ/TC** | Công khai trên `utt.edu.vn`; **chưa nạp vào PostgreSQL staging** (không suy diễn mức 2024–2025 cho 2026–2027). |
| **Mức `565.000đ/TC`** *(người dùng cung cấp cho khối Kinh tế)* | Chưa rõ năm học/khóa/chương trình | **565.000 VNĐ/tín chỉ** | **CHƯA XÁC MINH** (không tự kết luận sai; chưa có nguồn trong kho hay kết quả đối chiếu website). |
| **Q&A trong `kho_hoi_dap.json` (`8dd52f0f`, `52e88eae`)** | Gắn `456/TB-DHCNGTVT-TCKT` | Kinh tế **385.000đ/TC**, Kỹ thuật **425.000đ/TC** | **MISMATCH** với chunk `456` (`590k`/`650k`) và không khớp `470k` (`a15494.html`). Tiếp tục cô lập ở trạng thái `CHO_RA_SOAT` trên staging. |

**Kết luận về hiệu lực & thứ tự văn bản:** `4731/TB-ĐHCNGTVT` (`25/06/2024`) ban hành trước `456/TB-DHCNGTVT-TCKT` (`20/08/2024` theo metadata DB), nhưng do kho dự án thiếu cả hai tệp PDF gốc nên chưa đủ căn cứ pháp lý để kết luận `456` thay thế/điều chỉnh `4731` hay là dữ liệu text biên tập không đồng bộ. Thông báo năm học `2026–2027` (`a17279.html`, `21/07/2026`) có số tiền `590.000đ` và `650.000đ` cho khóa cũ (`K74` trở về trước) nhưng thuộc năm học khác hoàn toàn, không dùng thay cho `2024–2025`.

---

## B. KIỂM TRA AN TOÀN SỐ TÀI KHOẢN NGÂN HÀNG (`128/HD-TCKT-2024`)

1. **Sai lệch nghiêm trọng đã phát hiện:**
   - **Q&A `a0586f87-e0c2-4f51-9230-a6e6a64784e3`** (`128/HD-TCKT-2024`): ghi **Agribank Chi nhánh Hà Tây – STK `1460201018989`** và **BIDV Chi nhánh Quang Trung – STK `22010000888999`**.
   - **Đoạn chunk `eb483e58-a5e2-4d79-b79f-62183e95202f`** (`128/HD-TCKT-2024` trong `doan_tai_lieu`): ghi **STK `1400 206 038 522`** tại Agribank hoặc BIDV chi nhánh Hà Tây; cú pháp `[MaSV]_[HoTen]_[Nop hoc phi HK]`.
   - **Q&A `2f6e796f-918e-411b-ba71-4583171146e4`** (`128/HD-TCKT-2024`): ghi cú pháp `[Mã sinh viên] - [Họ và tên] - [Nộp học phí HK... năm học...]`.
   - **Thông tin công khai trên `utt.edu.vn`:** UTT hướng dẫn thu học phí qua **tài khoản định danh theo Mã sinh viên** (`V100118 + MSV` tại Agribank, `V5UTTHP + MSV` tại BIDV CN Sở giao dịch 1, hoặc mã QR trên `daotao.utt.edu.vn`), cảnh báo không chuyển vào tài khoản ngoài cấu trúc thu hộ chính thống.
   - **Không có tệp PDF gốc** cho `128/HD-TCKT-2024` trong hệ thống.
2. **Rủi ro thanh toán & hành động cô lập trên staging:**
   - Rủi ro chuyển nhầm/gian lận tài khoản rất cao nếu chatbot xuất số tài khoản chưa xác minh (`1460201018989`, `22010000888999`, `1400 206 038 522`).
   - Đã lưu snapshot hoàn tác tại [bank_128_staging_snapshot.json](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/bank_128_staging_snapshot.json) và chuyển trên PostgreSQL staging:
     - 2 Q&A `a0586f87-...`, `2f6e796f-...` -> `CHO_RA_SOAT`.
     - Phiên bản `128/HD-TCKT-2024` (`PhienBanTaiLieu`) -> `CHUA_XAC_MINH`.
   - **Kiểm thử sau cô lập:** Cả 3 câu hỏi về STK và cú pháp chuyển khoản ngân hàng đều trả về **`THIEU_CAN_CU`** (`LEAKED_STK: False`, `CITATIONS: []`), không làm lộ bất kỳ STK nào chưa xác minh.
   - **Kiểm thử tự động đi kèm:** `kiem_thu_kien_truc_rag_sau_sua.py` (**6/6 PASS**), `kiem_thu_live_chat_e2e.py` (**6/6 PASS**), `kiem_tra_hoi_quy_nguon_xac_minh.py` (**4/4 PASS**).

---

## C. TÌNH TRẠNG TRI THỨC & ĐỀ XUẤT NẠP VĂN BẢN MỚI (CHỜ PHÊ DUYỆT)

- **Hiện trạng staging:**
  - Giữ nguyên cô lập **5 Q&A học phí** (`tuition_qa_staging_snapshot.json` -> `CHO_RA_SOAT`) và **2 Q&A + 1 phiên bản `128/HD-TCKT-2024`** (`bank_128_staging_snapshot.json`).
  - Giữ nguyên `150` Q&A trong `du_lieu/kho_hoi_dap.json`.
  - Kho staging **chưa có** thông báo học phí năm học `2026–2027` (`a17279.html`), **chưa có** PDF gốc `4731/TB-ĐHCNGTVT` và **chưa có** hướng dẫn tài khoản định danh `V100118+MSV` / `V5UTTHP+MSV`.
- **Đề xuất nạp văn bản mới (chỉ thực hiện khi người dùng phê duyệt và cung cấp/xác nhận tệp PDF gốc):**
  1. Nạp bản PDF gốc chính thức của `4731/TB-ĐHCNGTVT` (năm học `2024–2025`) và đối chiếu/thay thế bản text `456/TB-DHCNGTVT-TCKT` nếu không có bản gốc.
  2. Nạp Thông báo mức thu học phí năm học `2026–2027` (`a17279.html`, `21/07/2026`) thành tài liệu riêng có phạm vi rõ theo khóa (`Khóa 74 trở về trước` vs khóa mới).
  3. Nạp hướng dẫn thanh toán tài khoản định danh chính thức từ `utt.edu.vn` / Phòng Tài chính – Kế toán thay cho `128/HD-TCKT-2024` chưa xác minh.
  4. Chỉ khôi phục hoặc cập nhật các Q&A ở trạng thái `CHO_RA_SOAT` sau khi có văn bản gốc xác minh đúng phạm vi.
