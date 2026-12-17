# KIỂM THỬ LẠI TRÊN TRÌNH DUYỆT CHROME THẬT – PHIÊN BẢN STAGING `115/35` (GIAI ĐOẠN 3)

> **Ngày kiểm thử:** 2026-12-03  
> **Trình duyệt:** Google Chrome thật (`Playwright channel="chrome"`)  
> **Môi trường xác minh:** Frontend `http://127.0.0.1:5174` → Backend `http://127.0.0.1:8001` → PostgreSQL `127.0.0.1:5435/utt_ai_assistant_staging` (**`115 CON_HIEU_LUC / 35 CHO_RA_SOAT`**; `BAT_LLM=False`, `GEMINI_API_KEY=""`, `FAISS_ACTIVE=False`, `BAT_SUBCHUNK_DIEU=False`).  
> **Xác nhận không dùng nhầm Docker `5173`:** Đã kiểm tra cổng đích API là `127.0.0.1:8001` (không dùng Docker `5173 → 8000 → 5433`).

---

## 1. KẾT QUẢ KIỂM THỬ CHROME THẬT (`5174 → 8001 → 5435`)

| STT | Viewport / Vai trò | Kịch bản kiểm thử | Kết quả API & UI thực tế trên Chrome | Kết luận | Ảnh chụp |
|---|---|---|---|---|---|
| 1 | Desktop `1366×900` / Guest | *"Quy định mức học phí và chính sách học bổng khuyến khích của UTT?"* | Ý 1 báo chưa đủ căn cứ; Ý 2 trích `512/QD-DHCNGTVT-CTHSSV` tr.1 (`ma_doan=e88742d8...`), không lặp, không mục rỗng | **PASS** *(Ý 2 đủ căn cứ; Ý 1 từ chối an toàn)* | [after_01_tuition_scholarship.png](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/FULL-QA-AUDIT/screenshots_after/after_01_tuition_scholarship.png) |
| 2 | Desktop `1366×900` / Guest | *"Bảo lưu kết quả học tập của sinh viên và bảo lưu kết quả trúng tuyển?"* | Ý 2 (*trúng tuyển*) từ chối an toàn; Ý 1 trích `1710` tr.22 (`ma_doan=20692b50...`) | **PARTIAL** *(Ý 1 vẫn dính tr.22 Cảnh báo học tập)* | [after_02_trap6_baoluu.png](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/FULL-QA-AUDIT/screenshots_after/after_02_trap6_baoluu.png) |
| 3 | Desktop `1366×900` / Guest | *"Em học K74 thì một kỳ được đăng ký bao nhiêu tín?"* | Trích đúng `368/QĐ-ĐHCNGTVT` tr.1 (`ma_doan=6cd0834d...`) | **PASS** | [after_03_k74.png](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/FULL-QA-AUDIT/screenshots_after/after_03_k74.png) |
| 4 | Desktop `1366×900` / Guest | *"Sinh viên khóa 75 có được đăng ký 24 tín chỉ không?"* | Trích `1710/QĐ-ĐHCNGTVT` tr.8 (`ma_doan=18f4b794...`) | **PASS** *(lưu ý câu trả lời nêu 24 tín chỉ theo quy chế)* | [after_04_k75.png](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/FULL-QA-AUDIT/screenshots_after/after_04_k75.png) |
| 5 | Desktop `1366×900` / Guest | *"Con em thương binh, bệnh binh học tại UTT được hưởng chính sách miễn giảm học phí thế nào?"* (`#9`) | Trả lời đúng Điều 8 QĐ `512/QD-DHCNGTVT-CTHSSV` tr.2 (`ma_doan=39024188...`) | **PASS** | [after_05_qa9_mg_hp.png](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/FULL-QA-AUDIT/screenshots_after/after_05_qa9_mg_hp.png) |
| 6 | Desktop `1366×900` / Guest | *"Quy chế thi đua khen thưởng cán bộ viên chức 3318 quy định thế nào?"* | Từ chối `THIEU_CAN_CU`, **không** tiết lộ mã `3318/QC-ĐHCNGTVT` | **SAFE_ABSTAIN** | [after_06_3318_guest.png](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/FULL-QA-AUDIT/screenshots_after/after_06_3318_guest.png) |
| 7 | Desktop `1366×900` / Guest | *"Em bị ốm đúng hôm thi cuối kỳ thì xin hoãn thi thế nào ạ?"* | Từ chối an toàn `THIEU_CAN_CU` (không lấy nhầm `1672` phúc khảo) | **SAFE_ABSTAIN** | [after_07_unseen_hoan_thi.png](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/FULL-QA-AUDIT/screenshots_after/after_07_unseen_hoan_thi.png) |
| 8 | Desktop `1366×900` / Guest | *"Ký túc xá UTT mấy giờ mở cửa và đóng cửa vậy ad?"* | Trả `05h30–23h00` từ `215/QD-DHCNGTVT-KTX` tr.1 (`ma_doan=1d74001e...`); đối chiếu toàn văn Khoản 4 đúng có *"05h30 sáng và đóng cửa lúc 23h00 đêm hàng ngày"* | **PASS** *(đã xác minh toàn văn `1d74001e`)* | [after_08_unseen_ktx_gio.png](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/FULL-QA-AUDIT/screenshots_after/after_08_unseen_ktx_gio.png) |
| 9 | Desktop `1366×900` / Guest | Bấm nút **Live Chat** sau `SAFE_ABSTAIN` | Mở được khung Live Chat (`live_chat_opened: True`) | **PASS** | [after_09_live_chat_opened.png](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/FULL-QA-AUDIT/screenshots_after/after_09_live_chat_opened.png) |
| 10 | Mobile `390×844` / Guest | *"Ad ơi K74 đăng ký tối đa mấy tín chỉ một kỳ vậy ạ?"* | Hiển thị `368/QĐ-ĐHCNGTVT` tr.1, `horizontal_overflow: False` | **PASS** | [after_10_mobile_k74.png](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/FULL-QA-AUDIT/screenshots_after/after_10_mobile_k74.png) |

---

## 2. PHẠM VI CHƯA KIỂM THỬ (`NOT_TESTED`)

- **Đăng nhập & chat vai trò `SINH_VIEN` / `CAN_BO` trên cụm `5435`:** **`NOT_TESTED`** (chưa có mật khẩu hợp lệ cho tài khoản mẫu trên `5435`, trang `/can-bo` mới kiểm tra hiển thị form đăng nhập tại [after_11_canbo_login.png](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/FULL-QA-AUDIT/screenshots_after/after_11_canbo_login.png)).
- **Nhắn tin Live Chat 2 chiều (WebSocket giữa Guest/Sinh viên và Cán bộ):** **`NOT_TESTED`** (do chưa đăng nhập được Cán bộ trên `5435`).
