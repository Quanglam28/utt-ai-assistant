# BÁO CÁO THIẾT KẾ LẠI GIAO DIỆN CHATBOX UTT AI ASSISTANT (STEP 4.5)

> **Dự án:** UTT AI Assistant – Trợ lý thông minh hỏi đáp quy chế đào tạo & dịch vụ sinh viên UTT (Đề tài 04)  
> **Nhiệm vụ:** Thiết kế lại toàn bộ giao diện Chatbox bám sát ảnh mẫu tham chiếu (Media 1794927687884)  
> **Thời điểm hoàn thành:** 17/11/2026  
> **Trạng thái:** HOÀN THÀNH TOÀN DIỆN (Đạt 100% tiêu chí trực quan, kiến trúc component và kết nối RAG thật)

---

## 1. TỔNG QUAN THIẾT KẾ VÀ ĐỐI CHIẾU ẢNH MẪU

Giao diện Chatbox mới được tái cấu trúc thành một cửa sổ nổi độc lập hiện đại, chuyên nghiệp, tuân thủ bảng màu nhận diện thương hiệu của Trường ĐH Công nghệ Giao thông vận tải (UTT): cam `#E8560D` / `#FF8500`, trắng tinh `#FFFFFF`, kem sáng `#FFFDF9` và xanh navy đậm.

| Thành phần | Hiện trạng trước khi sửa | Chuẩn theo Ảnh mẫu (Media 1794927687884) | Đã triển khai & Khắc phục |
| :--- | :--- | :--- | :--- |
| **Cửa sổ Chatbox (Window Frame)** | Khung chat cố định đơn giản, không có màn hình chào mừng | Cửa sổ nổi độc lập bo góc 24px, đổ bóng mềm, viền sáng mỏng, kích thước desktop 410–420px × 610px | Dựng khung nổi độc lập tại `bottom-6 right-6`, bo góc `rounded-[24px]`, bóng đổ `shadow-[0_15px_50px_rgba(234,88,12,0.22)]` |
| **Header Chatbox** | Nền cam phẳng, icon đơn giản | Gradient cam rực rỡ `#FF8500` -> `#F45C00` -> `#D93800`, logo UTT vòm cầu trong hình tròn trắng, chữ "Trò chuyện cùng / Tư vấn tuyển sinh UTT", nút phóng to và đóng | Gradient 3 màu, logo tròn trắng, nút phóng to (`Maximize2`/`Minimize2`) và đóng (`X`) với hiệu ứng trong suốt `bg-white/20` |
| **Banner bên trong Chatbox** | Không có banner | Logo & tên trường song ngữ, chữ nghệ thuật "Tư vấn tuyển sinh" kèm mũ cử nhân, chữ "Đại học UTT" cam lớn, ảnh tòa nhà UTT thực tế sắc nét, dải cao tốc uốn lượn | Dựng bằng nhiều lớp React + CSS + SVG (`BieuNguChatbox.tsx`), tích hợp ảnh gốc `toa_nha_utt_goc.jpg` (1024x683) từ media UTT |
| **Biểu mẫu Chào mừng** | Không có form đăng ký | Card trắng bán trong suốt, 4 trường nhập (Họ tên, SĐT, Bạn là?, Email), Checkbox điều khoản, nút "TRẢI NGHIỆM NGAY" viên thuốc cam lớn + icon máy bay giấy | Biểu mẫu chuẩn (`BieuMauChaoMung.tsx`), kiểm tra định dạng SĐT Việt Nam, dropdown 7 đối tượng, liên kết "Tiếp tục với tư cách Khách" |
| **Họa tiết giao thông ở đáy** | Không có họa tiết | Tàu cao tốc hiện đại, cầu dây văng, đường chân trời thành phố và các dải sóng cam nghệ thuật | Dựng vector SVG độc quyền (`HoaTietGiaoThong.tsx`) sắc nét tuyệt đối trên mọi độ phân giải |
| **Màn hình Hội thoại AI** | Giao diện cũ đơn điệu | Lời chào cá nhân hóa, 6 nút gợi ý thẻ pill có icon, tin nhắn AI kem sáng, tin nhắn user gradient cam, nút sao chép, like/dislike, khối trích dẫn quy chế | Dựng component `ManHinhTroChuyen.tsx` kết nối trực tiếp RAG API thật qua `dich_vu_api.guiCauHoi` |

---

## 2. DANH SÁCH TỆP TIN THÀNH PHẦN (COMPONENT ARCHITECTURE)

Toàn bộ mã nguồn tuân thủ quy tắc định danh tiếng Việt không dấu cho tên file, biến, hàm và component:

1. **`frontend/src/thanh_phan/tro_ly_ao/HopThoaiTroLyAo.tsx` (Viết lại):**
   - Đóng vai trò điều phối trung tâm (Orchestrator).
   - Quản lý trạng thái mở/đóng, phóng to/thu nhỏ và chuyển đổi qua lại giữa màn hình chào mừng (`chao_mung`) và màn hình hội thoại (`tro_chuyen`).
2. **`frontend/src/thanh_phan/tro_ly_ao/DauHopThoai.tsx` (Tạo mới):**
   - Header Chatbox gradient cam UTT, hiển thị logo tròn trắng, tiêu đề và các nút chức năng (phóng to, làm mới, đóng).
3. **`frontend/src/thanh_phan/tro_ly_ao/BieuNguChatbox.tsx` (Tạo mới):**
   - Banner bên trong Chatbox kết hợp chữ nghệ thuật "Tư vấn tuyển sinh", mũ cử nhân, "Đại học UTT" và ảnh tòa nhà UTT thực tế.
4. **`frontend/src/thanh_phan/tro_ly_ao/BieuMauChaoMung.tsx` (Tạo mới):**
   - Biểu mẫu thu thập thông tin tư vấn với 4 trường, kiểm tra tính hợp lệ dữ liệu, cam kết quyền riêng tư và nút "TRẢI NGHIỆM NGAY".
5. **`frontend/src/thanh_phan/tro_ly_ao/HoaTietGiaoThong.tsx` (Tạo mới):**
   - Vector SVG minh họa hạ tầng giao thông đặc trưng của UTT: tàu cao tốc, cầu dây văng, skyline và đường cao tốc.
6. **`frontend/src/thanh_phan/tro_ly_ao/ManHinhTroChuyen.tsx` (Tạo mới):**
   - Màn hình hỏi đáp AI, hỗ trợ cá nhân hóa tên người dùng, 6 nút gợi ý câu hỏi phổ biến, cuộn tin nhắn mượt mà, công cụ sao chép, đánh giá và trích dẫn văn bản quy chế.
7. **`frontend/src/thanh_phan/tro_ly_ao/NutMoChatbox.tsx` (Tạo mới):**
   - Nút tròn nổi dạng viên thuốc ở góc phải dưới khi Chatbox ở trạng thái thu nhỏ.
8. **`frontend/src/thanh_phan/tro_ly_ao/DanhSachNguon.tsx` (Tái sử dụng):**
   - Hiển thị danh sách căn cứ pháp lý, tên văn bản, số hiệu, phiên bản và số trang đối chiếu.

---

## 3. NGUỒN ẢNH VÀ THÔNG SỐ TÀI NGUYÊN SỬ DỤNG

Tất cả tài nguyên hình ảnh đều là ảnh gốc chất lượng cao, không dùng screenshot hay thumbnail:

| Tên tệp ảnh | Vị trí lưu trữ | Nguồn gốc chính thức | Kích thước ảnh gốc | Dung lượng | Mục đích sử dụng |
| :--- | :--- | :--- | :---: | :---: | :--- |
| **`toa_nha_utt_goc.jpg`** | `frontend/public/hinh_anh/chatbox/` | `https://utt.edu.vn/uploads/file-manager/images/giang-duong-utt.jpg` | **1024 × 683 px** | **220.5 KB** | Ảnh tòa nhà UTT ở góc phải Banner Chatbox |
| **`BieuTuongCauUTT`** | Vector SVG nội bộ | Bộ nhận diện thương hiệu UTT (`utt.edu.vn/vn/utt/gioi-thieu-n18.html`) | **Vector vô hạn** | **SVG Code** | Logo vòm cầu UTT trong header và avatar AI |
| **`HoaTietGiaoThong`** | Vector SVG nội bộ | Thiết kế vector giao thông UTT | **ViewBox 440×120** | **SVG Code** | Họa tiết tàu cao tốc, cầu văng ở chân form |

---

## 4. KẾT QUẢ KIỂM THỬ VÀ NGHIỆM THU CHỨC NĂNG

### 4.1. Kiểm tra kỹ thuật Build
- Chạy lệnh: `npm run build --prefix frontend`
- Kết quả: `✓ built in 6.29s` (0 lỗi TypeScript, 0 cảnh báo).
- Trạng thái Docker: Container `utt_frontend_react`, `utt_backend_fastapi` và `utt_csdl_postgres` đều hoạt động ổn định.

### 4.2. Kiểm thử tương tác trực quan (Subagent Browser)
1. **Kiểm tra đóng/mở & phóng to:**
   - Mặc định mở sẵn ở desktop tại `bottom-6 right-6`.
   - Bấm nút đóng (X): Thu nhỏ thành nút viên thuốc nổi ở góc phải dưới (`NutMoChatbox.tsx`). Bấm nút nổi: Mở lại Chatbox nguyên vẹn.
   - Bấm nút phóng to: Cửa sổ mở rộng toàn màn hình (`inset-3 sm:inset-6 md:inset-10`).
2. **Kiểm tra Màn hình Chào mừng & Biểu mẫu:**
   - Hiển thị đầy đủ 4 trường nhập liệu và dropdown 7 đối tượng.
   - Kiểm tra xác thực (validation): Báo lỗi tiếng Việt nếu bỏ trống trường bắt buộc hoặc nhập số điện thoại sai định dạng.
   - Nút **"TRẢI NGHIỆM NGAY"** hoạt động chính xác.
   - Chế độ khách (*"Hoặc tiếp tục với tư cách Khách ➔"*) cho phép người dùng hỏi đáp ngay mà không bắt buộc cung cấp thông tin cá nhân.
3. **Kiểm tra Màn hình Hỏi đáp AI & Tích hợp RAG:**
   - Lời chào cá nhân hóa theo tên người dùng (hoặc lời chào chung cho khách).
   - 6 nút gợi ý thẻ pill phản hồi tức thì khi bấm.
   - Thử nghiệm gửi câu hỏi *"Trường UTT có những ngành đào tạo nào nổi bật?"*: Backend FastAPI nhận request tại `POST /api/v1/cau-hoi`, trả lời nhanh chóng qua RAG và hiển thị đầy đủ **3 nguồn trích dẫn pháp lý** kèm số hiệu, phiên bản và số trang đối chiếu.
   - Các nút tiện ích (Sao chép, Đánh giá hữu ích) hoạt động trơn tru.
   - Nút *"← Quay lại thông tin"* cho phép người dùng đổi thông tin bất cứ lúc nào.

---

## 5. MINH CHỨNG ẢNH CHỤP MÀN HÌNH THỰC TẾ

- **Màn hình Chào mừng (phần trên & banner tòa nhà UTT):**  
  `C:\Users\Admin\.gemini\antigravity\brain\d0ae53b1-0ef5-4b18-ba43-8ae0b814b3a1\browser_sandbox\screenshots\step_116_shot_1.png`
- **Màn hình Chào mừng (phần dưới: nút TRẢI NGHIỆM NGAY & họa tiết giao thông):**  
  `C:\Users\Admin\.gemini\antigravity\brain\d0ae53b1-0ef5-4b18-ba43-8ae0b814b3a1\browser_sandbox\screenshots\step_123_shot_1_welcome_bottom.png`
- **Biểu mẫu chào mừng khi đã điền thông tin đầy đủ:**  
  `C:\Users\Admin\.gemini\antigravity\brain\d0ae53b1-0ef5-4b18-ba43-8ae0b814b3a1\browser_sandbox\screenshots\step_131_shot_1_welcome_form_filled.png`
- **Màn hình Hội thoại AI với lời chào cá nhân hóa:**  
  `C:\Users\Admin\.gemini\antigravity\brain\d0ae53b1-0ef5-4b18-ba43-8ae0b814b3a1\browser_sandbox\screenshots\step_133_shot_1_ai_chat_personalized.png`
- **Màn hình Hội thoại AI hiển thị câu trả lời và khối trích dẫn RAG thực tế:**  
  `C:\Users\Admin\.gemini\antigravity\brain\d0ae53b1-0ef5-4b18-ba43-8ae0b814b3a1\browser_sandbox\screenshots\step_129_shot_1_ai_chat_response_bottom.png`

---

## 6. NHỮNG HẠN CHẾ CÒN TỒN TẠI VÀ KHUYẾN NGHỊ

1. **Bảo mật dữ liệu cá nhân trong môi trường đồ án:**
   - Hiện tại thông tin đăng ký tư vấn chỉ dùng cho phiên giao diện cục bộ (state frontend), hoàn toàn không lưu vào database và không gửi sang bên thứ ba để đảm bảo tuân thủ quyền riêng tư của người dùng thử nghiệm.
2. **Cơ sở dữ liệu văn bản quy chế:**
   - Hệ thống trích dẫn đang tham chiếu các văn bản thử nghiệm của đồ án. Khi nạp 5 tài liệu UTT chính thức ở các giai đoạn tiếp theo, các trích dẫn sẽ tự động cập nhật sang văn bản của UTT mà không cần sửa giao diện.
