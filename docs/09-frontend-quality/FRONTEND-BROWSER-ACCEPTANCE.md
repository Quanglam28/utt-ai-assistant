# BÁO CÁO NGHIỆM THU TRÌNH DUYỆT THẬT (FINAL BROWSER DEMO ACCEPTANCE)

**Ngày thực hiện:** 03/12/2026  
**Trình duyệt:** Google Chrome (`C:\Program Files\Google\Chrome\Application\chrome.exe`, điều khiển qua Playwright có sẵn)  
**Frontend:** `http://localhost:5173/` | **Backend:** `http://localhost:8000` (PostgreSQL staging `5435`, `BAT_LLM=False`, `FAISS_ACTIVE=False`)  
**Dữ liệu kết quả:** [browser_acceptance_results.json](file:///d:/UTT%20%20CHATBOX/docs/09-frontend-quality/browser_acceptance_results.json)  
**Kết luận:** **`DEMO-READY` (trên Staging, có kiểm soát; KHÔNG triển khai Production)**

---

## 1. LỖI PHÁT HIỆN & ĐÃ SỬA TRONG QUÁ TRÌNH KIỂM THỬ TRÌNH DUYỆT THẬT

- **Lỗi `HTTP 422` khi chuyển từ AI Chat sang Live Chat ([ManHinhTroChuyen.tsx](file:///d:/UTT%20%20CHATBOX/frontend/src/thanh_phan/tro_ly_ao/ManHinhTroChuyen.tsx)):**
  - *Nguyên nhân:* Sau khi hỏi AI, `khoa_phien` mang chuỗi `"phien_..."` (không phải UUID), nhưng `taoPhienLiveChat` gửi `phien_hoi_thoai_id: khoa_phien` khiến Pydantic phía backend trả `422 uuid_parsing`.
  - *Khắc phục:* Chỉ truyền `phien_hoi_thoai_id` khi `khoa_phien` khớp định dạng UUID, ngược lại truyền `null` (lịch sử AI vẫn được truyền đầy đủ qua `lich_su_ai`). Đã build lại (`npm run build`: `0` lỗi, `5.30s`) và kiểm chứng lại trên Chrome thật.

---

## 2. KẾT QUẢ CHI TIẾT TỪNG CA KIỂM THỬ TRÊN CHROME THẬT

### B. Giao diện Chatbot (`1280x800`)

| Ca | Thao tác thực hiện | Kết quả thực tế | Trạng thái |
|---|---|---|---|
| **B1–B4 (`D10`)** | Mở chat chế độ Khách, gửi *"Chế độ miễn giảm học phí cho con thương binh và tiêu chuẩn học bổng xuất sắc?"*, bấm mở rộng/thu gọn trích đoạn. | Hiển thị Markdown sạch (không còn `**`), **2 thẻ trích dẫn riêng biệt** `512/QD-DHCNGTVT-CTHSSV` (**Trang 2 – Điều 8** và **Trang 1 – Điều 4**), mở rộng/thu gọn hoạt động, `0` nguồn `456`. Ảnh: [01_d10_citations_desktop.png](file:///d:/UTT%20%20CHATBOX/docs/09-frontend-quality/screenshots/01_d10_citations_desktop.png) | **PASS** |
| **B5–B6 (Học phí `T1`)** | Gửi *"Học phí chương trình chuẩn UTT năm học 2024–2025?"*. | Hiển thị banner vàng `THIEU_CAN_CU`, `0` trích dẫn rỗng, `0` số tiền `590.000`/`650.000`, hiện nút **"Liên hệ Cán bộ tư vấn (Live Chat)"**. Ảnh: [02_tuition_thieu_can_cu_desktop.png](file:///d:/UTT%20%20CHATBOX/docs/09-frontend-quality/screenshots/02_tuition_thieu_can_cu_desktop.png) | **PASS** |
| **B7 (Làm mới)** | Bấm nút **"Làm mới cuộc trò chuyện"** trên header chatbox. | Hội thoại được reset sạch về màn hình chào mừng và 6 gợi ý ban đầu. | **PASS** |
| **B7 (Lỗi mạng/timeout & chống gửi trùng)** | Kiểm tra cấu hình Axios `timeout: 25000`, khóa nút gửi khi `dang_tai`/`dang_gui_live_chat`. | **Ghi nhận mã nguồn & unit/build:** có khóa `disabled` khi đang tải và xử lý `LOI_DICH_VU`; chưa chủ động ngắt mạng thật trên Chrome trong phiên chạy tự động. | **PASS (hành vi khóa gửi) / NOT TESTED (ngắt mạng thật trên Chrome)** |

### C. Live Chat End-to-End (2 trình duyệt song song Sinh viên ↔ Cán bộ)

| Ca | Thao tác thực hiện | Kết quả thực tế | Trạng thái |
|---|---|---|---|
| **C1–C5 (Tạo phiên, Tiếp nhận & Trả lời 2 chiều)** | Sinh viên hỏi STK → nhận `THIEU_CAN_CU` → bấm **"Liên hệ Cán bộ tư vấn (Live Chat)"** → gửi *"Em cần hỏi về học phí kỳ 1 ạ"* → Cán bộ (`canbo_utt`) đăng nhập `/can-bo`, chọn phiên `Chờ tiếp nhận`, bấm **"Tiếp nhận tư vấn"** và gửi phản hồi. | Tạo phiên `585e4078-...` thành công (`200`), Cán bộ nhận tin nhắn, tiếp nhận chuyển `DANG_TU_VAN` và trả lời 2 chiều thành công. Ảnh: [03_staff_live_chat_desktop.png](file:///d:/UTT%20%20CHATBOX/docs/09-frontend-quality/screenshots/03_staff_live_chat_desktop.png) | **PASS** |
| **C6–C7 (Reload & Chống trùng)** | Bấm `F5` reload trang Sinh viên, kiểm tra lịch sử và số lần xuất hiện tin nhắn. | Cả tin nhắn Sinh viên và phản hồi Cán bộ đều được khôi phục nguyên vẹn (`msg_count_occurrences = 1`, không trùng). Ảnh: [04_student_live_chat_reload.png](file:///d:/UTT%20%20CHATBOX/docs/09-frontend-quality/screenshots/04_student_live_chat_reload.png) | **PASS** |
| **C8 (Đăng xuất Cán bộ)** | Cán bộ bấm **"Đăng xuất"** tại `/can-bo`. | Quay về màn hình đăng nhập, `localStorage['utt_can_bo_auth_v1'] === null`, phiên Live Chat của Sinh viên (`utt_live_chat_session_v1`) không bị ảnh hưởng. | **PASS** |

### D. JWT & Phân quyền (RBAC)

| Ca | Kết quả thực tế | Trạng thái |
|---|---|---|
| **Guest xem danh sách Tài liệu trên `/`** | Mở tab Quản lý tài liệu từ chân trang: không có form tải lên, không có nút sửa/xác minh, không thấy `108, 128, 456, 3318, 102`. Ảnh: [05_guest_doc_list_rbac.png](file:///d:/UTT%20%20CHATBOX/docs/09-frontend-quality/screenshots/05_guest_doc_list_rbac.png) | **PASS** |
| **Guest gọi API `noi-dung-trich-xuat` của `108`** | `fetch('http://localhost:8000/api/v1/tai-lieu/a8776cc3-.../noi-dung-trich-xuat')` trả **`HTTP 403 Forbidden`**. | **PASS** |
| **Kiểm tra interceptor & phạm vi URL gửi JWT** | Mọi request mang header `Authorization` ghi nhận bởi Playwright đều chỉ gửi tới `http://localhost:8000/api/v1/...`, không gửi ra host ngoài. | **PASS** |
| **401/Đăng xuất không ảnh hưởng Live Chat khách** | Đã xác nhận `utt_live_chat_session_v1` giữ nguyên độc lập với `utt_can_bo_auth_v1`. | **PASS** |

### E. Responsive (`Desktop 1280x800` & `Mobile 390x844`)

| Kích thước | Kết quả thực tế | Trạng thái |
|---|---|---|
| **Desktop `1280x800`** | Không tràn ngang, không lỗi JS (`page_errors = []`), không lỗi HTTP `5xx` (`network_5xx = []`). | **PASS** |
| **Mobile `390x844`** | `scrollWidth <= innerWidth` (`no_horizontal_overflow: true`), ô nhập và nút gửi nằm trọn trong viewport, 2 thẻ citation `512` đọc rõ. Ảnh: [06_mobile_390x844_chat.png](file:///d:/UTT%20%20CHATBOX/docs/09-frontend-quality/screenshots/06_mobile_390x844_chat.png) | **PASS** |

---

## 3. LỖI CONSOLE / NETWORK & KẾT LUẬN

- **Console / Network:** `page_errors = []`, `network_5xx = []`. Chỉ ghi nhận `1` log `403 (Forbidden)` là kết quả mong đợi khi chủ động test Guest truy cập endpoint tài liệu `108`.
- **Lỗi cần sửa trước demo:** **Không còn lỗi chặn demo** trên cấu hình staging hiện tại.
- **Kết luận nghiệm thu:** **`DEMO-READY` trên Staging** (offline mode: `BAT_LLM=False`, `FAISS_ACTIVE=False`, PostgreSQL `5435`). Không triển khai production.
