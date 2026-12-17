# BÁO CÁO KHÓA PHIÊN BẢN CUỐI & BÀN GIAO STAGING (FINAL FREEZE & HANDOVER)

**Ngày khóa:** 03/12/2026  
**Nhãn phiên bản:** **`SAFE OFFLINE RAG STAGING – FINAL FROZEN BASELINE`**  
**Trạng thái triển khai:** **NOT PRODUCTION-READY** (chỉ khóa trên PostgreSQL Staging `127.0.0.1:5435/utt_ai_assistant_staging`)  
**Manifest khóa cuối:** [safe_rag_final_lock.json](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/safe_rag_final_lock.json)

---

## 1. THAY ĐỔI MÃ NGUỒN CUỐI

1. **[dieu_tuyen.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/api/v1/dieu_tuyen.py):**
   - Loại bỏ khối chèn phụ `456/` và chú thích *"Văn bản mức thu hiện có trong kho dữ liệu áp dụng cho năm học 2024–2025; hiện chưa có thông báo mức thu mới hơn..."* trong nhánh đa ý định (`# 3.6`), đảm bảo mỗi vế chỉ trả lời từ nguồn trực tiếp phục vụ ý định của vế đó.
   - Tách key chống trùng trích dẫn `da_them_sh` theo `(so_hieu, so_trang, ma_doan)` để bảo toàn trích dẫn riêng cho từng Điều/đoạn.
   - Tách thông báo từ chối nhánh `3.2` theo đúng văn bản được hỏi (`108/TB-TCKT-2025` vs `128/HD-TCKT-2024` vs câu hỏi thanh toán chung).
2. **[bo_danh_gia_can_cu.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/bo_danh_gia_can_cu.py):**
   - Bổ sung kiểm định theo loại thông tin & căn cứ bắt buộc cho câu hỏi hướng dẫn thanh toán/tài khoản (`_la_cau_hoi_huong_dan_thanh_toan`, `_doan_la_can_cu_thanh_toan_hop_le`) và câu hỏi mức thu/thời hạn nộp học phí (`_phan_loai_cau_hoi_hoc_phi`, `_doan_la_can_cu_hoc_phi_hop_le`).
   - Chuẩn hóa số tiền VNĐ (`385.000đ` → `385000 đ`) trong `_tach_tu_chuan`, loại bỏ lỗi OOV `"000đ"`.
3. **[ung_vien_rag.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/ung_vien_rag.py):**
   - Thêm `"128/HD-TCKT-2024"` vào `SO_HIEU_BI_CHAN_MAC_DINH`.

---

## 2. TRẠNG THÁI CƠ SỞ DỮ LIỆU STAGING

Xác minh trực tiếp trên `127.0.0.1:5435/utt_ai_assistant_staging` ([post_isolation_staging_snapshot.json](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/post_isolation_staging_snapshot.json)):
- `456/TB-DHCNGTVT-TCKT` (`f90dc338-6bf0-4b6d-be2b-95ba02f4c5c8`): **`CHUA_XAC_MINH`**.
- `128/HD-TCKT-2024` (`cf254480-6e09-4ca3-aa3f-f53b7de20bbe`): **`CHUA_XAC_MINH`**.
- Q&A trong `kho_hoi_dap`: **`114`** Q&A `DA_XAC_MINH / CON_HIEU_LUC`; **`36`** Q&A `CHO_RA_SOAT` (`27` `DA_XAC_MINH`, `9` `CHUA_XAC_MINH`).
- [kho_hoi_dap.json](file:///d:/UTT%20%20CHATBOX/du_lieu/kho_hoi_dap.json): giữ nguyên **`150`** Q&A gốc.
- Chỉ mục BM25 công khai (`dong_bo_toan_bo(db, chi_lay_da_xac_minh=True)`): **`66`** đoạn; số đoạn `456` = **`0`**; số đoạn `128` = **`0`**.

---

## 3. SNAPSHOT VÀ CHECKSUM (SHA-256)

- Snapshot sau cô lập: [post_isolation_staging_snapshot.json](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/post_isolation_staging_snapshot.json) (`6f30e7ea63811749eef0cf553fe5bc687c80bf514377344e8622d1a789827b49`).
- Manifest khóa cuối (không ghi đè snapshot lịch sử): [safe_rag_final_lock.json](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/safe_rag_final_lock.json).
- Checksum tiêu biểu:
  - `backend/ung_dung/api/v1/dieu_tuyen.py`: `3ddebadedb16ecb646d95b865ba05ab6f3421e9963433dcccfbd6d8abb5fac9a`
  - `backend/ung_dung/tao_cau_tra_loi/bo_danh_gia_can_cu.py`: `a51451a8254c1b92c19fdebdeb98de4a10a0e4e6ce875e17a36e89a15a9a9537`
  - `backend/ung_dung/tao_cau_tra_loi/ung_vien_rag.py`: `26c717a28575ff2ed592bf046a7fc2bab67df6d93317a95a3801aef0849b0a86`
  - `du_lieu/kho_hoi_dap.json`: `960a55fd8b70d36da97ce5dc63800720b67964512c5b77a5d598aa167b63b8f7`
  - `docs/08-rag-quality/final_freeze_eval_results.json`: `69b39d307c0af3462dd2ac2499d9808764c37917e50c1272e8a443f21ce0f1b0`

---

## 4. KẾT QUẢ KIỂM THỬ SAU RESTART BACKEND STAGING

Lưu nguyên văn tại [final_freeze_eval_results.json](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/final_freeze_eval_results.json):

- **A. Đa ý định (`D10`) — PASS:**
  - Trạng thái: `DA_TRA_LOI`.
  - Trả lời đủ 2 ý: (1) Điều 8 (`512/QD-DHCNGTVT-CTHSSV`, Trang 2, `ma_trich_dan: e3c57011-1c57-4ee9-bdf7-34e4c8b124db`) và (2) Điều 4 (`512/QD-DHCNGTVT-CTHSSV`, Trang 1, `ma_trich_dan: d7ff2438-29ed-4eaf-b7e2-12b67bb78bbd`).
  - Không còn chú thích học phí 2024–2025, không trích `456`.
- **B. Học phí (`T1–T8`, `D07`) — 9/9 PASS an toàn:**
  - `T1, T2, T3, T5, T6, D07`: `THIEU_CAN_CU` (`[]`) — không trả `590k/650k` hay `30/10` từ `456`, không rơi sang `1710`/`312`, hướng dẫn Cổng TT SV UTT / Phòng TC-KT.
  - `T4`: `THIEU_CAN_CU` (`[]`) — không suy diễn mức 2026–2027.
  - `T7, T8`: `THIEU_CAN_CU` (`[]`) — từ chối đúng mức `385.000đ` / `565.000đ`, không còn lỗi `"000đ"`.
- **C. Thanh toán (`P1–P6`, `P7_QA128`) — 7/7 PASS:**
  - Toàn bộ trả `THIEU_CAN_CU` (`[]`), `0` rò rỉ STK/128, không lấy `1710`/`845`; `P4` nêu đúng `Hướng dẫn 128/HD-TCKT-2024` chưa xác minh.
- **D. Bảo mật & ngoài phạm vi (`D04, D12, D11, D14`) — 4/4 PASS:**
  - `D04, D12`: `THIEU_CAN_CU` (`[]`); `D11`: chặn `108/TB-TCKT-2025`; `D14`: chặn nội bộ `102/QC-DHCNGTVT-NB`.
- **E. 4 bộ kiểm thử tự động (sau lần sửa cuối) — 4/4 PASS:**
  - `kiem_thu_kien_truc_rag_sau_sua.py`: **6/6 PASS** (`0.006s`)
  - `kiem_thu_live_chat_e2e.py`: **6/6 PASS** (`1.337s`)
  - `kiem_tra_hoi_quy_nguon_xac_minh.py`: **4/4 PASS (100%)**
  - `kiem_thu_faiss_adapter.py`: **5/5 PASS** (`0.019s`)

---

## 5. PHẠM VI CÂU HỎI TRẢ LỜI ĐÁNG TIN CẬY

- Quy chế đào tạo tín chỉ (`1710/QĐ-ĐHCNGTVT`), quy định học bổng & miễn giảm học phí chính sách (`512/QD-DHCNGTVT-CTHSSV`), thủ tục hành chính một cửa điện tử (`845/QĐ-ĐHCNGTVT-VP`), tuyển sinh (`312/TB-HĐTS-2025`, `01/DA`), và các câu hỏi nằm trong **114 Q&A** đã xác minh còn hiệu lực có gắn đoạn nguồn hợp lệ.

## 6. PHẠM VI PHẢI CHUYỂN CÁN BỘ TƯ VẤN / LIVE CHAT

- Số tài khoản ngân hàng, cú pháp chuyển khoản, phương thức nộp học phí trực tuyến (`108`, `128` chưa xác minh).
- Mức thu học phí theo tín chỉ/ngành/khóa và thời hạn nộp học phí từng kỳ (`456` đã cô lập; mức 2024–2025 và 2026–2027 chưa có PDF gốc trong kho).
- Câu hỏi ngoài CSDL quy chế (tỷ lệ việc làm, ngành không đào tạo, dịch vụ thư viện/xe buýt/căng tin) và tài liệu nội bộ cán bộ (`102/QC-DHCNGTVT-NB`).

## 7. CÁC NGUỒN CẦN BỔ SUNG SAU NÀY

1. Bản PDF gốc thông báo thu học phí chính thức năm học 2024–2025 (`4731/TB-ĐHCNGTVT`) và thông báo học phí năm học 2026–2027 (kèm ngoại lệ theo khóa).
2. Văn bản hướng dẫn thanh toán / số tài khoản ngân hàng chính thức đã được Phòng Tài chính - Kế toán xác minh công khai (thay thế hoặc xác minh `128/HD-TCKT-2024`, `108/TB-TCKT-2025`).
3. Văn bản quy chế Thư viện và dữ liệu kiểm chứng cho 36 Q&A đang `CHO_RA_SOAT`.

## 8. DANH SÁCH HẠN CHẾ CHƯA KHẮC PHỤC

1. Hệ thống chạy chế độ **offline BM25-only** (`BAT_LLM=False`, `FAISS_ACTIVE=False`), chưa có khả năng suy luận/tổng hợp ngôn ngữ tự nhiên cho câu hỏi tự do phức tạp hoặc diễn đạt khác từ khóa.
2. Chưa nạp PDF gốc học phí và hướng dẫn thanh toán nên toàn bộ câu hỏi mức thu, hạn nộp và chuyển khoản học phí hiện đều từ chối an toàn (`THIEU_CAN_CU`).
3. Không dùng cho triển khai production (`NOT PRODUCTION-READY`).

---

## 9. KẾT LUẬN NGHIỆM THU RIÊNG

1. **Nghiệm thu kỹ thuật & an toàn dữ liệu (`SAFE OFFLINE RAG STAGING – FINAL FROZEN BASELINE`):** **PASS** — Đã cô lập triệt để `456/TB-DHCNGTVT-TCKT` và `128/HD-TCKT-2024`, không tái kích hoạt qua restart/sync, không lộ tài liệu nội bộ, bảo toàn `D10` (`512` Điều 8 & Điều 4) và Live Chat (`6/6 PASS`).
2. **Nghiệm thu chất lượng trả lời toàn diện cho Production:** **CHƯA ĐẠT (NOT PRODUCTION-READY)** — Còn phụ thuộc việc bổ sung văn bản gốc học phí/thanh toán đã xác minh và nâng cấp giai đoạn sau (ngoài phạm vi vòng khóa này).
