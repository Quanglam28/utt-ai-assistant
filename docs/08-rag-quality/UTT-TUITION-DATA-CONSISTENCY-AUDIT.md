# BÁO CÁO KIỂM TOÁN VÀ CHUẨN HÓA DỮ LIỆU HỌC PHÍ THEO KHỐI NGÀNH (UTT AI ASSISTANT)

**Ngày thực hiện:** 03/12/2026  
**Cấu hình:** `BAT_LLM=False`, `GEMINI_API_KEY=""`, `FAISS_ACTIVE=False`, `BAT_SUBCHUNK_DIEU=False` trên PostgreSQL Staging (`127.0.0.1:5435/utt_ai_assistant_staging`)  
**Phạm vi:** Kiểm toán dữ liệu học phí trên văn bản `456/TB-DHCNGTVT-TCKT`, 150 Q&A gốc ([kho_hoi_dap.json](file:///d:/UTT%20%20CHATBOX/du_lieu/kho_hoi_dap.json)), bảng `kho_hoi_dap` / `doan_tai_lieu` và cơ chế trả lời RAG. **Chưa sửa 150 Q&A JSON gốc; chờ người dùng nghiệm thu.**

---

## 1. KẾT QUẢ KIỂM TRA VĂN BẢN GỐC `456/TB-DHCNGTVT-TCKT`

- **Hiện trạng lưu trữ tệp gốc:** Qua quét toàn bộ thư mục dự án, **không có tệp PDF gốc** của `456/TB-DHCNGTVT-TCKT` trên ổ đĩa (`TepTaiLieu` trong CSDL trống; chỉ có tệp PDF gốc của `1710/QĐ-ĐHCNGTVT` và các tệp kiểm thử). Dữ liệu `456/TB-DHCNGTVT-TCKT` trong PostgreSQL được nạp ở dạng văn bản chuẩn hóa.
- **Metadata trong PostgreSQL staging:**
  - `TaiLieu`: `ma_tai_lieu = 50d38b18-3627-413d-8a5f-76801f957ed7`, `so_hieu = 456/TB-DHCNGTVT-TCKT`, `don_vi_ban_hanh = Phòng Tài chính - Kế toán Trường Đại học Công nghệ GTVT`.
  - `PhienBanTaiLieu`: `nhan_phien_ban = 2024.1`, `trang_thai_hieu_luc = DA_XAC_MINH_HIEU_LUC`, `ngay_ban_hanh = 2024-08-20`.
- **Nội dung nguyên văn lưu tại `DoanTaiLieu` (`p.1`):**
  - **Mục 1 (`a236adab-5cb2-48fa-98b3-59da87c24132`) — Mức thu học phí theo tín chỉ năm học 2024 - 2025:**
    1. Khối ngành Khoa học xã hội, Kinh tế, Quản trị kinh doanh, Logistics, Kế toán: **`590.000 VNĐ / tín chỉ`**.
    2. Khối ngành Kỹ thuật, Công nghệ kỹ thuật, Công nghệ thông tin, Cơ khí ô tô, Xây dựng công trình: **`650.000 VNĐ / tín chỉ`**.
    3. Chương trình đào tạo chất lượng cao, định hướng ứng dụng tiên tiến: **Mức thu theo phê duyệt đề án (tương đương `1.2 đến 1.5 lần` mức học phí đại trà)**.
  - **Mục 2 (`4564cda2-a801-400e-9220-1d56c20ab3f8`) — Thời hạn nộp học phí:**
    - Học kỳ I: trước ngày `30/10` hàng năm; Học kỳ II: trước ngày `31/03` hàng năm; Học kỳ phụ hè: nộp ngay khi đăng ký học phần thành công.
- **Lưu ý phạm vi:** Văn bản `456` chỉ ghi **năm học 2024 - 2025**, không quy định mức thu cho năm học 2025–2026 hay 2026–2027, và không phân tách riêng theo khóa tuyển sinh.

---

## 2. BẢNG ĐỐI CHIẾU TỔNG HỢP CÁC MỨC HỌC PHÍ

| Số tiền | Khối ngành | Năm học | Chương trình | Văn bản nguồn | Trang/Mục | Kết luận |
|---|---|---|---|---|---|---|
| **650.000 VNĐ/tín chỉ** | Kỹ thuật, CNKT, CNTT, Cơ khí ô tô, Xây dựng công trình | 2024–2025 | Đại trà | `456/TB-DHCNGTVT-TCKT` *(bản text trong CSDL, chưa có PDF gốc)* | Trang 1, Mục 1 (Khoản 2) | **MATCH (theo văn bản text 2024–2025 trong CSDL)** |
| **590.000 VNĐ/tín chỉ** | KHXH, Kinh tế, QTKD, Logistics, Kế toán | 2024–2025 | Đại trà | `456/TB-DHCNGTVT-TCKT` *(bản text trong CSDL, chưa có PDF gốc)* | Trang 1, Mục 1 (Khoản 1) | **MATCH (theo văn bản text 2024–2025 trong CSDL)** |
| **1.2 – 1.5 lần mức đại trà** | Các ngành triển khai CLC | 2024–2025 | Chất lượng cao, định hướng ứng dụng tiên tiến | `456/TB-DHCNGTVT-TCKT` | Trang 1, Mục 1 (Khoản 3) | **MATCH (theo văn bản text 2024–2025 trong CSDL)** |
| **565.000 VNĐ/tín chỉ** | Kinh tế *(theo thông tin người dùng nêu)* | Chưa rõ | Chưa rõ | **Không có trong CSDL / JSON / PDF** | Không có | **NO_DIRECT_EVIDENCE (CHƯA XÁC MINH)** |
| **425.000 VNĐ/tín chỉ** | CNTT, Kỹ thuật ô tô, Xây dựng công trình GT | Không ghi năm trong Q&A | Đại trà *(Q&A tự ghi "lý thuyết và thực hành")* | Q&A `52e88eae-cb07-44dd-ab6b-c6aa5923b504` gắn `456/TB-DHCNGTVT-TCKT` | Ghi `Mục 1` | **MISMATCH** — Mâu thuẫn trực tiếp với `650.000 VNĐ/TC` trong `456` Mục 1 |
| **385.000 VNĐ/tín chỉ** | KHXH, Kinh tế, QTKD, Tài chính ngân hàng | 2024–2025 *(ghi trong Q&A)* | Đại trà | Q&A `8dd52f0f-0d10-46e7-b19d-c36c986192b6` gắn `456/TB-DHCNGTVT-TCKT` | Ghi `Mục 1` | **MISMATCH** — Mâu thuẫn trực tiếp với `590.000 VNĐ/TC` trong `456` Mục 1 cùng năm học 2024–2025 |
| **55–65 triệu VNĐ/toàn khóa** | Kinh tế (55–58tr), Kỹ thuật (60–65tr) | Không ghi năm | Đại trà (4 năm, 130–145 TC) | Q&A `c95c5f71-0390-480a-968e-5a93d926f7ff` gắn `456/TB-DHCNGTVT-TCKT` | Ghi `Mục 1` | **MISMATCH / NO_DIRECT_EVIDENCE** — Bội số khớp `385k/425k`, không khớp `590k/650k` và `456` không ghi tổng toàn khóa |
| **13.5–17 triệu VNĐ/năm** | Tân sinh viên bình quân | 2024–2025 | Đại trà | Q&A `910bff3c-34c9-4dda-8a29-cbe5eabd788c` gắn `456/TB-DHCNGTVT-TCKT` | Ghi `Mục 1` | **NO_DIRECT_EVIDENCE** — `456` Mục 1 không nêu mức bình quân năm |

---

## 3. KIỂM TOÁN CHI TIẾT KHO 150 Q&A & HÀNH ĐỘNG CÔ LẬP TRÊN STAGING

1. **Các Q&A học phí khớp/không mâu thuẫn (`MATCH` / `CONTEXT_DIFFERENT`):**
   - `1d0f9096-5811-4cf0-8512-84677b17b405` (miễn giảm con thương binh, `512` Điều 8): **MATCH**.
   - `3a260751-0691-4ad7-ac56-071326596a3c` (hồ sơ miễn giảm, `512` Điều 8): **CONTEXT_DIFFERENT / NO_DIRECT_EVIDENCE** (chunk `512` Điều 8 không nêu hạn 30 ngày).
   - `2f6e796f-918e-411b-ba71-4583171146e4`, `a0586f87-e0c2-4f51-9230-a6e6a64784e3` (cú pháp & STK `128/HD-TCKT-2024`): Lưu ý STK trong Q&A (`1460201018989` / `22010000888999`) cũng khác với STK trong chunk `128/HD` (`1400 206 038 522`) — cần đối chiếu thêm nếu kiểm toán `128/HD`.
   - `26e69174-...`, `46b3653c-...` (`2104/QC` học phí bồi dưỡng/NCS cán bộ giảng viên): **CONTEXT_DIFFERENT** (chế độ cán bộ).
2. **5 Q&A `456/TB-DHCNGTVT-TCKT` bị cô lập tạm thời trên PostgreSQL staging (`CON_HIEU_LUC -> CHO_RA_SOAT`):**
   - Snapshot hoàn tác đã lưu tại [tuition_qa_staging_snapshot.json](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/tuition_qa_staging_snapshot.json).
   - `du_lieu/kho_hoi_dap.json` (150 Q&A gốc) **được giữ nguyên 100%**, không chỉnh sửa.
   - Danh sách 5 ID đã chuyển `CHO_RA_SOAT` trên staging:
     1. `8dd52f0f-0d10-46e7-b19d-c36c986192b6` (`385.000 VNĐ/tín chỉ` — **MISMATCH**)
     2. `52e88eae-cb07-44dd-ab6b-c6aa5923b504` (`425.000 VNĐ/tín chỉ` — **MISMATCH**, nguyên nhân gây lỗi `I12`)
     3. `c95c5f71-0390-480a-968e-5a93d926f7ff` (`55–65 triệu toàn khóa` — **MISMATCH / NO_DIRECT_EVIDENCE**)
     4. `910bff3c-34c9-4dda-8a29-cbe5eabd788c` (`13.5–17 triệu/năm` — **NO_DIRECT_EVIDENCE**)
     5. `0050c98c-0337-45d4-a838-f0bfc090ad26` (`30/03/2025` và `15/07` — **MISMATCH** với chunk `456` Mục 2 ghi `31/03 hàng năm` và `ngay khi đăng ký học phần thành công`).

---

## 4. KIỂM TRA CƠ CHẾ TRẢ LỜI RAG & KẾT QUẢ 8 CÂU KIỂM THỬ (BAO GỒM `I12` TRƯỚC/SAU)

Dữ liệu nguyên văn sau khi cô lập 5 Q&A mâu thuẫn: [tuition_8_queries_eval.json](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/tuition_8_queries_eval.json).

1. **Đối chiếu `I12` TRƯỚC vs SAU:**
   - **TRƯỚC ([safe_rag_independent_eval.json](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/safe_rag_independent_eval.json)):** `I12` dùng Q&A `52e88eae-...` trả lời **`425.000 VNĐ/tín chỉ`** trong khi trích dẫn `456/TB-DHCNGTVT-TCKT` (chunk `a236adab-...` ghi `650.000 VNĐ/tín chỉ`) -> **SAI LỆCH DỮ LIỆU & TRÍCH DẪN**.
   - **SAU (`I12_AFTER`):** Trả lời đúng **`650.000 VNĐ / tín chỉ`** cho khối Kỹ thuật/CNTT/Ô tô/Xây dựng, **`590.000 VNĐ / tín chỉ`** cho khối Kinh tế/KHXH, **`1.2–1.5 lần`** cho CLC theo đúng `456/TB-DHCNGTVT-TCKT` Mục 1 (2024–2025), kèm chuẩn đầu ra TOEIC `1892/QĐ-ĐHCNGTVT-ĐT`.
2. **Kết quả `T1–T7`:**
   - `T1` (Kỹ thuật), `T2` (Kinh tế), `T3` (CNTT 2024–2025), `T4` (Logistics 2024–2025), `T5` (CLC vs đại trà): Đều trả lời đầy đủ bảng `456` Mục 1 (`năm học 2024 - 2025`) với 3 mức rõ ràng theo từng khối ngành/chương trình, trích dẫn duy nhất `456/TB-DHCNGTVT-TCKT` Trang 1 (không trộn mức, không bịa mức khác).
   - `T6` (`Học phí UTT năm học 2026–2027 là bao nhiêu?`): Trả **`THIEU_CAN_CU`** (`[]`), không lấy mức 2024–2025 trả lời thay cho 2026–2027.
   - `T7` (`Vì sao có các mức 425.000, 565.000, 590.000 và 650.000 VNĐ/tín chỉ?`): Chatbot trích đúng `456` Mục 1 (`590.000` và `650.000`), không tự suy diễn về `425.000` hay `565.000` (giải trình nguồn gốc được ghi tại Mục 2 của báo cáo kiểm toán này).

---

## 5. KẾT LUẬN & ĐỀ XUẤT CHỜ NGHIỆM THU

1. **Sai lệch đã xác nhận:** Các mức `385.000`, `425.000` (và `55–65 triệu toàn khóa`) trong `kho_hoi_dap.json` mâu thuẫn trực tiếp với văn bản `456/TB-DHCNGTVT-TCKT` (`590.000` và `650.000 VNĐ/tín chỉ` năm học 2024–2025) đang lưu trong PostgreSQL; đã được cô lập an toàn trên staging (`CHO_RA_SOAT`).
2. **Thiếu nguồn cần bổ sung trước khi sửa dữ liệu gốc:**
   - Chưa có tệp PDF gốc của `456/TB-DHCNGTVT-TCKT` để đối chiếu bản scan/ký số.
   - Chưa có bất kỳ văn bản nào trong kho chứng minh mức **`565.000 VNĐ/tín chỉ`** (khối Kinh tế) do người dùng nêu — cần người dùng cung cấp văn bản gốc (ví dụ thông báo năm học khác hoặc đính chính `456`) trước khi cập nhật dữ liệu gốc.
   - Chưa có thông báo học phí cho năm học **2025–2026** và **2026–2027**.
