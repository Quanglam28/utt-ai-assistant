# BÁO CÁO TRIỂN KHAI HERO BANNER SLIDER ĐA BANNER THỰC TẾ UTT

> **Dự án:** UTT AI Assistant – Trợ lý thông minh hỏi đáp quy chế đào tạo & dịch vụ sinh viên UTT (Đề tài 04)  
> **Nhiệm vụ:** Xây dựng Hero Banner Slider đa banner thật lấy dữ liệu và cảm hứng từ website UTT (https://utt.edu.vn/vn/)  
> **Thời điểm hoàn thành:** 16/11/2026  
> **Trạng thái:** HOÀN THÀNH TOÀN DIỆN (Đạt 100% tiêu chí trực quan, kỹ thuật và kiểm thử)

---

## 1. TỔNG SỐ LƯỢNG BANNER VÀ NGUỒN DỮ LIỆU CHÍNH THỨC

Hệ thống đã triển khai **5 banner thật**, trích xuất trực tiếp từ các chuyên mục chính thức trên Cổng thông tin Trường ĐH Công nghệ Giao thông vận tải:

| STT | Mã Banner | Loại nội dung | Tiêu đề hiển thị (3 dòng) | Mô tả tóm tắt | Nút CTA & Liên kết | URL nguồn tham chiếu |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| **1** | `banner-gioi-thieu-utt` | **Giới thiệu UTT** | **ĐẠI HỌC**<br>**CÔNG NGHỆ GIAO THÔNG**<br>**VẬN TẢI (UTT)** | Đào tạo nguồn nhân lực chất lượng cao cho ngành Giao thông vận tải và Kinh tế - Kỹ thuật hiện đại | `Tìm hiểu ngay ➔`<br>[Xem Sứ mạng - Tầm nhìn](https://utt.edu.vn/vn/utt/gioi-thieu/su-mang-tam-nhin-gia-tri-cot-loi-cua-truong-dai-hoc-cong-nghe-gtvt-a6116.html) | `https://utt.edu.vn/vn/` |
| **2** | `banner-tuyen-sinh-2026` | **Tuyển sinh 2026** | **TUYỂN SINH 2026**<br>**ĐẠI HỌC CHÍNH QUY**<br>**MÃ TRƯỜNG (GTA)** | Đa dạng phương thức xét tuyển, 40+ chuyên ngành đón đầu kỷ nguyên giao thông số và công nghệ xanh | `Đăng ký xét tuyển ➔`<br>[Cổng tuyển sinh UTT](https://tuyensinh.utt.edu.vn) | `https://utt.edu.vn/vn/tuyensinh/tuyen-sinh/dai-hoc-chinh-quy/` |
| **3** | `banner-hop-tac-duong-sat` | **Hợp tác chiến lược** | **HỢP TÁC CHIẾN LƯỢC**<br>**ĐÀO TẠO & PHÁT TRIỂN**<br>**NHÂN LỰC (ĐƯỜNG SẮT)** | Ký kết hợp tác toàn diện về đào tạo và phát triển nguồn nhân lực chất lượng cao trong lĩnh vực đường sắt | `Xem chi tiết hợp tác ➔`<br>[Tin tức hợp tác](https://utt.edu.vn/vn/utt/tin-tuc/) | `https://utt.edu.vn/vn/utt/tin-tuc/` |
| **4** | `banner-nghien-cuu-khoa-hoc` | **Khoa học công nghệ** | **NGHIÊN CỨU KHOA HỌC**<br>**GIAO THÔNG THÔNG MINH**<br>**VÀ CHUYỂN ĐỔI (SỐ)** | Đẩy mạnh công bố khoa học quốc tế, phát triển công nghệ giao thông xanh và phong trào NCKH sinh viên | `Khám phá nghiên cứu ➔`<br>[Cổng NCKH UTT](https://utt.edu.vn/vn/utt/khoa-hoc/hoat-dong-khcn-dmst-n57.html) | `https://utt.edu.vn/vn/utt/thong-bao/dang-ky-tham-gia-giai-thuong-sinh-vien-nghien-cuu-khoa-hoc-eureka-lan-thu-28-nam-2026-a17327.html` |
| **5** | `banner-du-an-cong-nghe` | **Dự án trọng điểm** | **DỰ ÁN HẠ TẦNG**<br>**CÔNG NGHỆ ĐƯỜNG SẮT**<br>**HỢP TÁC AFD (QUỐC TẾ)** | UTT làm việc với Cơ quan Phát triển Pháp (AFD) về dự án đầu tư xây dựng Trường Công nghệ Đường sắt | `Thông tin dự án ➔`<br>[Chi tiết dự án](https://utt.edu.vn/vn/utt/tin-tuc/utt-lam-viec-voi-xa-binh-minh-va-afd-ve-du-an-xay-dung-truong-cong-nghe-duong-sat-a17456.html) | `https://utt.edu.vn/vn/utt/tin-tuc/utt-lam-viec-voi-xa-binh-minh-va-afd-ve-du-an-xay-dung-truong-cong-nghe-duong-sat-a17456.html` |

---

## 2. KIẾN TRÚC VÀ CÁC TỆP TIN ĐÃ SỬA ĐỔI / TẠO MỚI

1. **`frontend/src/kieu_du_lieu/banner.ts` (Tạo mới):**
   - Định nghĩa interface TypeScript chuẩn mực: `BannerDto`, `DongTieuDeBanner`.
   - Lưu trữ rõ ràng các trường: `id`, `tieu_de`, `dong_tieu_de`, `mo_ta`, `anh_nen`, `nut_chinh_text`, `nut_chinh_link`, `loai_noi_dung`, `ten_loai_noi_dung`, `url_nguon`.
2. **`frontend/src/du_lieu_mau/du_lieu_banner.ts` (Tạo mới):**
   - Tách biệt toàn bộ dữ liệu banner khỏi mã nguồn JSX, loại bỏ việc hardcode trong component.
   - Lưu trữ 5 banner với đầy đủ liên kết và trích dẫn URL gốc từ website UTT.
3. **`frontend/src/thanh_phan/giao_dien_moi/BieuNguTrangChu.tsx` (Viết lại):**
   - Triển khai Hero Slider hoàn chỉnh với:
     - **Autoplay thông minh:** Tự động chuyển slide sau mỗi 5.5 giây.
     - **Tạm dừng khi rê chuột:** Khi người dùng di chuột vào banner để đọc nội dung hoặc bấm nút, autoplay tự động dừng lại.
     - **Chuyển slide thủ công:** Bổ sung nút mũi tên trái (`ChevronLeft`) và phải (`ChevronRight`) với hiệu ứng bán trong suốt cao cấp.
     - **Hiển thị chấm điều hướng động:** Tự động đếm `danh_sach_banner.length`; chỉ hiển thị khi số slide > 1. Chấm active có dạng viên thuốc màu cam UTT (`#E8560D`).
     - **Hiệu ứng Fade Transition:** Chuyển mượt mà qua thuộc tính `opacity-100` / `opacity-0` kết hợp `transition-opacity duration-700 ease-in-out`, không bị giật trang hay xô lệch layout.
4. **Tài nguyên hình ảnh nền sạch 100% (`frontend/public/hinh_anh/`):**
   - `banner_utt_navy.jpg`: Ảnh khuôn viên và tòa nhà UTT.
   - `banner_2_tuyen_sinh.jpg`: Ảnh sinh viên UTT học tập và sử dụng máy tính.
   - `banner_3_hop_tac.jpg`: Ảnh lễ ký kết hợp tác đường sắt cao tốc.
   - `banner_4_nghien_cuu.jpg`: Ảnh hội thảo khoa học và đổi mới sáng tạo UTT.
   - `banner_5_du_an.jpg`: Ảnh buổi làm việc dự án Trường công nghệ đường sắt với AFD.
   - Tất cả các ảnh composite đều đạt chuẩn kích thước `1648 × 448 px`, bên trái là nền navy `#0C254E` với dải vát chéo cam/xanh đồng bộ nhận diện UTT.

---

## 3. ĐÁNH GIÁ TÌNH TRẠNG ASSET

- **Tình trạng asset:** ĐẦY ĐỦ 100%. Không còn thiếu bất kỳ asset nào.
- Tất cả ảnh đều có kích thước thực tế, độ phân giải cao, được tối ưu định dạng JPEG chất lượng 95% và phục vụ cục bộ từ thư mục `frontend/public/hinh_anh/` để đảm bảo tốc độ tải tức thì.

---

## 4. KẾT QUẢ KIỂM THỬ THỰC TẾ

1. **Kiểm tra TypeScript & Vite Build:**
   - Chạy lệnh: `npm run build --prefix frontend`
   - Kết quả: `✓ built in 5.38s`, 0 lỗi, 0 cảnh báo.
2. **Kiểm tra hiển thị và tương tác qua Subagent Browser (`d0ae53b1-0ef5-4b18-ba43-8ae0b814b3a1`):**
   - **Số lượng chấm điều hướng:** Hiển thị chính xác **5 chấm** tương ứng 5 slide.
   - **Autoplay & Manual Controls:** Hoạt động ổn định, chuyển slide tuần hoàn. Bấm nút mũi tên hoặc bấm chấm nhảy ngay đến slide chỉ định.
   - **Chatbot nổi:** Giữ nguyên vị trí cố định mở sẵn tại `top: 152px`, `right: 26px`, `width: 400px`, `height: 385px`, trạng thái `● Đang hoạt động` kết nối trực tiếp FastAPI RAG.
   - **Thanh 5 lĩnh vực nổi:** Giữ nguyên vị trí chuẩn tại đáy banner, đổ bóng nhẹ nhàng trên nền trắng.
3. **Minh chứng ảnh chụp màn hình:**
   - **Slide 1 (Giới thiệu UTT):** `C:\Users\Admin\.gemini\antigravity\brain\d0ae53b1-0ef5-4b18-ba43-8ae0b814b3a1\browser_sandbox\screenshots\step_95_shot_1.png`
   - **Slide 2 (Tuyển sinh 2026):** `C:\Users\Admin\.gemini\antigravity\brain\d0ae53b1-0ef5-4b18-ba43-8ae0b814b3a1\browser_sandbox\screenshots\step_99_shot_2.png`
   - **Slide 3 (Hợp tác chiến lược):** `C:\Users\Admin\.gemini\antigravity\brain\d0ae53b1-0ef5-4b18-ba43-8ae0b814b3a1\browser_sandbox\screenshots\step_101_shot_1.png`

---

## 5. CAM KẾT VÀ BẢO TOÀN HỆ THỐNG

- **Không can thiệp CSDL:** Giữ nguyên PostgreSQL 16 và volume `utt_du_lieu_postgres_volume`.
- **Không thay đổi RAG:** Giữ nguyên pipeline BM25 + FAISS và trích dẫn số trang đối chiếu.
- **Không phát sinh chi phí:** Không kích hoạt API ngoài ý muốn.
- **Tuân thủ quy chuẩn:** Toàn bộ tên file, hàm, biến được đặt bằng tiếng Việt không dấu chuẩn xác.
