# BÁO CÁO NGHIỆM THU TINH CHỈNH GIAO DIỆN STEP 4.5 – KHỚP 100% ẢNH MẪU CHUẨN

> **Dự án:** UTT AI Assistant – Trợ lý thông minh hỏi đáp quy chế đào tạo & dịch vụ sinh viên UTT (Đề tài 04)  
> **Nhiệm vụ:** STEP 4.5 – Sửa giao diện UTT AI Assistant khớp chính xác Ảnh mẫu chuẩn (Viewport 1648 × 928, browser zoom 100%)  
> **Thời điểm nghiệm thu:** 16/11/2026  
> **Trạng thái:** HOÀN THÀNH TOÀN DIỆN (Đạt chuẩn trực quan & bảo toàn 100% chức năng RAG Backend)

---

## 1. TỔNG QUAN NGUYÊN NHÂN VÀ GIẢI PHÁP ĐÃ TRIỂN KHAI

Trước khi sửa, website hiển thị tại `localhost:5173` (Ảnh 1) gặp các vấn đề trực quan so với Ảnh mẫu chuẩn (Ảnh 2):
1. **Topbar bị chen ngang:** Xuất hiện nút cam `[Quản lý tài liệu (STEP 4)]` nằm lệch sang bên trái, phá vỡ cấu trúc 4 liên kết chuẩn của Topbar UTT.
2. **Hero Banner bị ngắt dòng sai:** Tiêu đề bị rớt thành 4 dòng (`ĐẠI HỌC` / `CÔNG NGHỆ GIAO` / `THÔNG` / `VẬN TẢI (UTT)`) do chiều rộng tối đa (`max-w-xl`) bị hẹp.
3. **Thanh 5 lĩnh vực bị trùng lặp:** Ảnh nền cũ chụp dính một phần thanh nổi khiến xuất hiện hiện tượng bóng mờ và lặp chi tiết.
4. **Chatbot bị đóng mặc định:** Chatbot hiển thị dưới dạng nút tròn nhỏ ở góc phải dưới thay vì mở sẵn trực tiếp trên góc phải của Hero Banner như thiết kế trong Ảnh mẫu.
5. **Độ tương phản và viền nền:** Ba khối thẻ phía dưới chưa đồng bộ tông nền trắng sáng và khoảng cách đệm.

---

## 2. BẢNG ĐỐI CHIẾU CHI TIẾT TỪNG THÀNH PHẦN VỚI ẢNH MẪU CHUẨN (ẢNH 2)

| Khu vực / Thành phần | Hiện trạng cũ (Ảnh 1) | Chuẩn Ảnh mẫu (Ảnh 2) | Đã triển khai & Khắc phục | Đánh giá |
| :--- | :--- | :--- | :--- | :---: |
| **Topbar (36px, nền `#E8560D`)** | Chứa nút `[Quản lý tài liệu (STEP 4)]` làm lệch khoảng cách các mục | Chỉ gồm 4 link trái (*Lịch tuần, Sơ đồ website, E-Office, Giảng viên/Viên chức*) và 2 cờ phải (*VN, Anh*) | Đã gỡ hoàn toàn nút STEP 4 khỏi Topbar; Topbar thuần khiết đúng 4 link + 2 cờ | **ĐẠT 100%** |
| **Header (94px, nền `#FFFFFF`)** | Logo nhỏ, menu sát bên phải, có nguy cơ bị chatbot che khuất | Logo UTT lớn `h-[82px]`, menu 8 mục cân đối, nút tìm kiếm tròn cam | Chuẩn hóa logo lớn, menu 8 mục (*Giới thiệu, Tin tức, Tuyển sinh, Đào tạo, Nghiên cứu, Hợp tác, Sinh viên, Thư viện*) + nút tìm kiếm tròn | **ĐẠT 100%** |
| **Hero Banner (448px, `#0B254E`)** | Nền bị dính UI cũ, mờ khi co giãn; tiêu đề bị bẻ thành 4 dòng | Nửa trái xanh navy gradient vát chéo, nửa phải ảnh tòa nhà UTT sạch; tiêu đề đúng 3 dòng | Tạo ảnh nền sạch 100% `banner_utt_navy.jpg`; đặt `max-w-[620px]` và `whitespace-nowrap` cố định đúng 3 dòng Bold Italic | **ĐẠT 100%** |
| **Thanh 5 Lĩnh vực nổi** | Bị bóng mờ và lặp chi tiết do ảnh nền dính thanh cũ | Nổi gần đáy banner, nền trắng, bo góc 16px, icon cam chuyên biệt | Tách lớp hoàn toàn: 1 thanh duy nhất dựng bằng React/CSS thật (`ThanhLinhVuc.tsx`), 3 chấm slider dots nằm ngay trên | **ĐẠT 100%** |
| **Chatbot Nổi (Desktop)** | Bị thu nhỏ thành nút tròn ở góc phải dưới màn hình | Mặc định MỞ SẴN trên banner: `top: 152px`, `right: 26px`, `w: 400px`, `h: 385px` | Thiết lập `mac_dinh_mo={true}`, header gradient cam, chấm xanh `● Đang hoạt động`, 5 nút gợi ý dạng pill 2 cột, ô nhập bo tròn + nút gửi cam | **ĐẠT 100%** |
| **3 Thẻ nội dung phía dưới** | Nền tối hoặc viền đen, khoảng cách chưa chuẩn | Nền trắng `#FFFFFF`, bo góc mềm 14px, viền mỏng, bóng nhẹ, cách banner ~28px | Chuẩn hóa 3 khối: *Tin tức - Sự kiện*, *Thông báo* (3 ô ngày cam), *Tuyển sinh 2026* đúng phong cách UTT | **ĐẠT 100%** |
| **Khu vực Quản trị STEP 4** | Nằm lẫn trong Topbar người dùng | Tách biệt dành cho cán bộ quản trị, không làm hỏng giao diện sinh viên | Đưa vào Footer thông qua nút *"Quản lý tài liệu & Thẩm định quy chế"* và hỗ trợ điều hướng tab mượt mà | **ĐẠT 100%** |

---

## 3. DANH SÁCH TỆP TIN ĐÃ ĐIỀU CHỈNH

1. **`frontend/src/thanh_phan/giao_dien_moi/ThanhDieuHuongTren.tsx`**:
   - Loại bỏ hoàn toàn nút STEP 4.
   - Giữ nguyên 4 liên kết chính thức và 2 biểu tượng cờ song ngữ.
2. **`frontend/src/thanh_phan/giao_dien_moi/DauTrangUTT.tsx`**:
   - Tinh chỉnh logo UTT đạt chiều cao `h-[82px]`, sắc nét và cân đối.
   - Phân bố menu 8 mục với khoảng cách `gap-4 xl:gap-6` tránh chồng lấn với chatbot.
3. **`frontend/src/thanh_phan/giao_dien_moi/BieuNguTrangChu.tsx`**:
   - Sử dụng ảnh nền sạch `banner_utt_navy.jpg` (1648 × 448px).
   - Khắc phục tiêu đề ngắt dòng chính xác 3 dòng:
     - Dòng 1: `ĐẠI HỌC`
     - Dòng 2: `CÔNG NGHỆ GIAO THÔNG`
     - Dòng 3: `VẬN TẢI (UTT)` (với `(UTT)` màu `#F36F21`).
   - Tích hợp 3 chấm slider dots và thanh 5 lĩnh vực nổi.
4. **`frontend/src/thanh_phan/tro_ly_ao/HopThoaiTroLyAo.tsx`**:
   - Mặc định mở sẵn (`mac_dinh_mo = true`).
   - Tọa độ cố định chuẩn: `top: 152px`, `right: 26px`, `width: 400px`, `height: 385px` ở trạng thái ban đầu và tự mở rộng khi hội thoại dài.
   - Tích hợp kiểm tra trạng thái Backend thực tế qua API `GET /api/v1/trang-thai`.
   - 5 nút gợi ý dạng pill 2 cột gửi trực tiếp câu hỏi vào pipeline RAG.
5. **`frontend/src/trang/TrangChu.tsx`**:
   - Lắp ráp bố cục tổng thể không xung đột props TypeScript.
   - Hỗ trợ chuyển đổi liền mạch giữa giao diện Cổng thông tin và Tab Quản lý tài liệu STEP 4.
6. **`frontend/src/thanh_phan/giao_dien_moi/ChanTrang.tsx`**:
   - Bổ sung liên kết truy cập trang Quản lý tài liệu (STEP 4) tại chân trang, kèm khuyến cáo bản quyền đồ án rõ ràng.

---

## 4. XÁC MINH KIỂM THỬ THỰC TẾ

- **Lệnh build TypeScript & Vite:** `npm run build` hoàn thành thành công trong `4.80s` không có bất kỳ cảnh báo hoặc lỗi cú pháp nào.
- **Docker Services:**
  - `utt_frontend_react`: UP tại `http://localhost:5173`.
  - `utt_backend_fastapi`: UP tại `http://localhost:8000`.
  - `utt_csdl_postgres`: UP & Healthy tại cổng nội bộ 5432 / host 5433.
- **Minh chứng kiểm tra giao diện bằng Subagent Browser (`d0ae53b1-0ef5-4b18-ba43-8ae0b814b3a1`):**
  - **Ảnh chụp màn hình thực tế:** `final_step_89.png` (lưu tại `browser_evidence/d0ae53b1-0ef5-4b18-ba43-8ae0b814b3a1/final_step_89.png`).
  - **Kiểm tra DOM thực tế:**
    - Topbar chỉ có 4 link + 2 cờ.
    - Banner hiển thị 3 dòng chuẩn xác.
    - Chatbot hiển thị mở sẵn ở tọa độ `top: 152px`, `right: 26px`, `width: 400px`.
    - Trạng thái `● Đang hoạt động` màu xanh lá cây đồng bộ với Backend FastAPI.
    - 3 thẻ nội dung phía dưới hiển thị đầy đủ tin tức, thông báo và tuyển sinh.

---

## 5. CAM KẾT AN TOÀN HỆ THỐNG VÀ DỮ LIỆU

1. **Bảo toàn 100% chức năng STEP 3 & 4:**
   - Pipeline RAG Hybrid (BM25 + FAISS) hoạt động ổn định.
   - Hệ thống trích dẫn nguồn văn bản và số trang vật lý chính xác.
   - Cơ chế phát hiện và cảnh báo `THIEU_CAN_CU` khi câu hỏi vượt quá dữ liệu tri thức.
2. **An toàn CSDL:** Không xóa volume Docker `utt_du_lieu_postgres_volume`, giữ nguyên cấu trúc bảng và chỉ mục.
3. **Chi phí & Quy định:** Không kích hoạt API LLM trả phí ngoài ý muốn; mã nguồn đặt tên hàm/biến tuân thủ tiếng Việt không dấu chuẩn mực.
