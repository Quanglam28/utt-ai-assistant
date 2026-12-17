# BÁO CÁO KIỂM TOÁN FRONTEND UX, CITATION, LIVE CHAT & PHÂN QUYỀN (STAGING)

**Ngày thực hiện:** 03/12/2026  
**Backend đối chiếu:** `http://127.0.0.1:8000` (`SAFE OFFLINE RAG STAGING – SECURITY HARDENED BASELINE`, PostgreSQL `127.0.0.1:5435`, `BAT_LLM=False`, `FAISS_ACTIVE=False`, `production_ready=false`)  
**Frontend:** `http://localhost:5173/` (React `18.3.1`, TypeScript `5.6.2`, Vite `6.0.1`, TailwindCSS `3.4.16`)

---

## 1. KIẾN TRÚC FRONTEND HIỆN TẠI

- **Entry & Định tuyến ([UngDung.tsx](file:///d:/UTT%20%20CHATBOX/frontend/src/UngDung.tsx)):** Điều tuyến theo `window.location.pathname`:
  - `/` → [TrangChu.tsx](file:///d:/UTT%20%20CHATBOX/frontend/src/trang/TrangChu.tsx) (trang chủ cổng thông tin UTT + widget chatbot nổi + tab xem kho văn bản [QuanLyTaiLieu.tsx](file:///d:/UTT%20%20CHATBOX/frontend/src/trang/QuanLyTaiLieu.tsx)).
  - `/can-bo` → [BangDieuKhienCanBo.tsx](file:///d:/UTT%20%20CHATBOX/frontend/src/trang/BangDieuKhienCanBo.tsx) (đăng nhập JWT, điều hành Live Chat, Ticket, Tổng quan & tab Tài liệu).
- **Thành phần Chatbot ([src/thanh_phan/tro_ly_ao/](file:///d:/UTT%20%20CHATBOX/frontend/src/thanh_phan/tro_ly_ao)):**
  - [HopThoaiTroLyAo.tsx](file:///d:/UTT%20%20CHATBOX/frontend/src/thanh_phan/tro_ly_ao/HopThoaiTroLyAo.tsx): khung cửa sổ nổi/phóng to, chuyển đổi `BieuMauChaoMung` ↔ `ManHinhTroChuyen`.
  - [DauHopThoai.tsx](file:///d:/UTT%20%20CHATBOX/frontend/src/thanh_phan/tro_ly_ao/DauHopThoai.tsx): header cam `#F56600`, nút Làm mới, Phóng to/Thu nhỏ, Đóng.
  - [ManHinhTroChuyen.tsx](file:///d:/UTT%20%20CHATBOX/frontend/src/thanh_phan/tro_ly_ao/ManHinhTroChuyen.tsx): luồng hỏi đáp AI (`/api/v1/cau-hoi`), hiển thị `THIEU_CAN_CU`, và chuyển tiếp Live Chat (WebSocket `/api/v1/live-chat/ws/phien/{id}` + polling dự phòng 8s).
  - [DanhSachNguon.tsx](file:///d:/UTT%20%20CHATBOX/frontend/src/thanh_phan/tro_ly_ao/DanhSachNguon.tsx): hiển thị từng nguồn trích dẫn (`ThongTinTrichDanDto`).
- **API Client & JWT ([dich_vu_api.ts](file:///d:/UTT%20%20CHATBOX/frontend/src/dich_vu/dich_vu_api.ts)):** Axios client gọi `/api/v1/*`, lưu JWT cán bộ tại `localStorage['utt_can_bo_auth_v1']` và phiên Live Chat khách tại `localStorage['utt_live_chat_session_v1']`.

---

## 2. DANH SÁCH LỖI PHÁT HIỆN KHI KIỂM TOÁN MÃ NGUỒN

1. **`ManHinhTroChuyen.tsx` gửi `bao_gom_thu_nghiem = true`:** Mọi câu hỏi AI đều truyền `true` thay vì `false`.
2. **Thiếu JWT interceptor trong `dich_vu_api.ts`:** Các API tài liệu (`layDanhSachTaiLieu`, `xemTruocTaiLieu`, `capNhatHieuLuc`, `taiLenTaiLieu`, `suaMetadataTaiLieu`) không gắn `Authorization: Bearer <token>`, khiến cán bộ/kiểm duyệt đăng nhập tại `/can-bo` bị Backend RBAC từ chối `403`/`401` khi mở tab Tài liệu. Ngoài ra Axios chưa có `timeout`.
3. **`QuanLyTaiLieu.tsx` hiển thị form nạp/sửa/xác minh cho cả Guest:** Giao diện mở từ chân trang trang chủ vẫn hiện biểu mẫu tải lên và nút sửa/xác minh cho khách chưa đăng nhập; banner ở `TrangChu.tsx` còn ghi thông tin cũ chưa có RBAC.
4. **Hiển thị Markdown thô & thiếu nút Live Chat trong `THIEU_CAN_CU` (`ManHinhTroChuyen.tsx`):** Nội dung AI dùng `<p className="whitespace-pre-line">` nên hiện nguyên ký tự `**`; thẻ `THIEU_CAN_CU` chưa có nút nối nhanh sang Live Chat; gửi tin Live Chat chưa khóa chống double-click; nút Làm mới ở `HopThoaiTroLyAo.tsx` chưa reset hội thoại.
5. **`DanhSachNguon.tsx`:** Cắt trích đoạn cố định `line-clamp-3` không có nút mở rộng đọc đầy đủ và hiển thị nhãn `"Phiên bản:"` trống khi `nhan_phien_ban` null.

---

## 3. LỖI ĐÃ SỬA & TỆP MÃ NGUỒN THAY ĐỔI

1. **[dich_vu_api.ts](file:///d:/UTT%20%20CHATBOX/frontend/src/dich_vu/dich_vu_api.ts):** Đặt `timeout: 25000`, thêm request interceptor tự đính kèm `Authorization: Bearer` từ `utt_can_bo_auth_v1` (khi chưa có header auth/LiveChat) và response interceptor tự xóa auth hỏng khi gặp `401`.
2. **[ManHinhTroChuyen.tsx](file:///d:/UTT%20%20CHATBOX/frontend/src/thanh_phan/tro_ly_ao/ManHinhTroChuyen.tsx):** Sửa `bao_gom_thu_nghiem: false`, dùng `ReactMarkdown` hiển thị câu trả lời AI gọn sạch, thêm nút **"Liên hệ Cán bộ tư vấn (Live Chat)"** ngay trong thẻ `THIEU_CAN_CU`, tách cảnh báo `LOI_DICH_VU` (timeout/mất kết nối), thêm khóa `dang_gui_live_chat` chống gửi trùng, cho phép `select-text` trên nội dung tin nhắn.
3. **[DanhSachNguon.tsx](file:///d:/UTT%20%20CHATBOX/frontend/src/thanh_phan/tro_ly_ao/DanhSachNguon.tsx):** Giữ hiển thị riêng từng trích dẫn theo `ma_trich_dan`, chỉ hiện phiên bản khi có dữ liệu, bổ sung nút **"Xem đầy đủ trích đoạn / Thu gọn trích đoạn"**.
4. **[HopThoaiTroLyAo.tsx](file:///d:/UTT%20%20CHATBOX/frontend/src/thanh_phan/tro_ly_ao/HopThoaiTroLyAo.tsx):** Gắn `key={khoa_lam_moi}` để nút Làm mới trên header reset sạch hội thoại AI.
5. **[QuanLyTaiLieu.tsx](file:///d:/UTT%20%20CHATBOX/frontend/src/trang/QuanLyTaiLieu.tsx) & [TrangChu.tsx](file:///d:/UTT%20%20CHATBOX/frontend/src/trang/TrangChu.tsx):** Ẩn form tải lên, nút sửa và nút thẩm định đối với Guest/Sinh viên; xử lý thông báo lỗi `403`/`401` rõ ràng; cập nhật banner mô tả đúng trạng thái `DENY-BY-DEFAULT` kèm liên kết `/can-bo`.

---

## 4. KẾT QUẢ BUILD & KIỂM THỬ THỰC TẾ

- **Build Frontend (`npm run build` / `tsc && vite build`):** **PASS** (`0` lỗi TypeScript, build xong trong `5.34s`).
- **Vite Dev Server (`http://localhost:5173/`):** **PASS** (`HTTP 200`, `1016 bytes`).
- **Tích hợp `D10` với Backend Staging (`bao_gom_thu_nghiem: false`):** **PASS** — `co_trang_thai = DA_TRA_LOI`, trả đúng **2 trích dẫn riêng biệt**: `('512/QD-DHCNGTVT-CTHSSV', Trang 2)` (Điều 8) và `('512/QD-DHCNGTVT-CTHSSV', Trang 1)` (Điều 4); không trích `456`.
- **Kiểm thử Live Chat E2E (`kiem_thu/kiem_thu_live_chat_e2e.py`):** **6/6 PASS** (`1.312s`, bao gồm tạo phiên, RBAC 403, heartbeat/tiep-nhan 409, WebSocket 2 chiều, XSS/idempotency/spam, Ticket).
- **Kiểm thử ma trận JWT/RBAC Backend ([security_matrix_results.json](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/security_matrix_results.json)) & 21 câu ([final_security_eval_results.json](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/final_security_eval_results.json)):** **PASS** — Guest/Sinh viên/Cán bộ thiếu scope/JWT hết hạn/giả mạo nhận `403` trên `108, 3318, 456, 128, 102`, không lộ metadata trong `/tai-lieu` (`tong_so=24`), học phí & thanh toán trả `THIEU_CAN_CU` (`[]`).

---

## 5. KẾT QUẢ THỬ NGHIỆM TRÌNH DUYỆT & HẠN CHẾ CÒN TỒN TẠI

- **Hạn chế kiểm thử trình duyệt thật trong phiên này:** Công cụ `chrome_devtools` không kết nối được Chrome (`DevToolsActivePort` ENOENT), nên **chưa thực hiện được thao tác click trực tiếp và chụp ảnh màn hình thực tế trên desktop/mobile trong phiên này**. Theo nguyên tắc trung thực, các mục responsive/layout mobile và thao tác UI trên trình duyệt thật được ghi nhận là **chưa kiểm chứng bằng mắt trên Chrome trong phiên này** (cần mở Chrome remote debugging hoặc kiểm tra tay nhanh theo `FRONTEND-DEMO-CHECKLIST.md`).
- **Hạn chế chức năng nền tảng:** Hệ thống đang chạy `SAFE OFFLINE RAG STAGING` (`production_ready = false`, chưa có PDF gốc học phí 4731/456 và hướng dẫn thanh toán 128/108).

---

## 6. KẾT LUẬN ĐỦ ĐIỀU KIỆN DEMO TRÊN STAGING HAY CHƯA

- **Kết luận:** **ĐỦ ĐIỀU KIỆN DEMO CÓ KIỂM SOÁT TRÊN STAGING** sau khi người vận hành rà lại 1 lượt trên trình duyệt Chrome theo [FRONTEND-DEMO-CHECKLIST.md](file:///d:/UTT%20%20CHATBOX/docs/09-frontend-quality/FRONTEND-DEMO-CHECKLIST.md) (để xác nhận hiển thị thực tế do `chrome_devtools` chưa kết nối được trong phiên). **KHÔNG triển khai production.**
