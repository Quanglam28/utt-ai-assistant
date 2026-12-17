# BÁO CÁO KHẮC PHỤC LỖI ẢNH BANNER BỊ MỜ & VỠ HẠT (STEP 4.5)

> **Dự án:** UTT AI Assistant – Trợ lý thông minh hỏi đáp quy chế đào tạo & dịch vụ sinh viên UTT (Đề tài 04)  
> **Nhiệm vụ:** Khắc phục triệt để lỗi ảnh Hero Banner bị mờ, vỡ hạt, thiếu sắc nét trên desktop  
> **Thời điểm hoàn thành:** 17/11/2026  
> **Trạng thái:** HOÀN THÀNH TOÀN DIỆN (Độ phân giải 2560 × 600 px Ultra-HD, 0 mờ, 0 vỡ hạt)

---

## 1. NGUYÊN NHÂN GÂY MỜ VÀ VỠ HẠT TRƯỚC ĐÂY

Qua kiểm tra toàn diện mã nguồn Frontend và các tệp tài nguyên:

1. **Sử dụng ảnh crop từ screenshot giao diện:**
   - Trước đó, ảnh `banner_utt_navy.jpg` sử dụng tệp `toa_nha_thuan_tuy.jpg` (dung lượng chỉ **23.9 KB**) vốn được crop từ một ảnh chụp màn hình thu nhỏ có kích thước ~600px.
   - Khi đưa vào khung hình, ảnh chụp màn hình vốn đã bị nén JPEG và răng cưa tiếp tục bị kéo giãn lên kích thước lớn hơn, dẫn đến hiện tượng nhòe chi tiết và vỡ hạt nghiêm trọng.
2. **Kích thước canvas banner nhỏ hơn màn hình desktop:**
   - Kích thước canvas cũ chỉ được đặt ở **1648 × 448 px**.
   - Khi hiển thị trên các màn hình Full HD (1920 × 1080), 2K (2560 × 1440) hoặc màn hình laptop có tỉ lệ scale DPI 125% - 150%, trình duyệt buộc phải phóng đại (upscale) ảnh theo chiều ngang, khiến hình ảnh càng bị mờ nhạt.
3. **Cơ chế nén ảnh nhiều lần:**
   - Việc resize và nén liên tiếp làm suy hao các đường viền kiến trúc tòa nhà và làm biến dạng các mảng chuyển màu gradient.

---

## 2. CÁC BIỆN PHÁP ĐÃ THỰC HIỆN ĐỂ SỬA LỖI

### 2.1. Thay thế bằng ảnh gốc chất lượng cao từ Cổng TTĐT UTT
- **Loại bỏ hoàn toàn** các tệp ảnh screenshot cũ (`toa_nha_goc.jpg`, `toa_nha_thuan_tuy.jpg`).
- **Sử dụng ảnh gốc:** Tải trực tiếp ảnh chụp khuôn viên tòa nhà giảng đường chính thức của UTT (`giang-duong-utt.jpg`, dung lượng **220.5 KB**, độ phân giải gốc sắc nét) từ hệ thống lưu trữ media của nhà trường (`https://utt.edu.vn/uploads/file-manager/images/`).
- **Ảnh sinh viên và tin tức:** Sử dụng ảnh gốc `sinh-vien-utt.jpg` và các tệp ảnh hợp tác, hội nghị nguyên bản, không dùng ảnh thumbnail.

### 2.2. Nâng cấp chuẩn kích thước Banner lên Ultra-HD (2560 × 600 px)
- Toàn bộ 5 banner trong slider được tái tạo ở kích thước **2560 × 600 px** (chiều ngang vượt xa mốc chuẩn 1920px theo đúng yêu cầu).
- Áp dụng thuật toán tái mẫu cao cấp **LANCZOS** kết hợp bộ lọc làm nét cạnh viền **UnsharpMask** (`radius=1.5, percent=130, threshold=2`), giúp từng đường nét kiến trúc, ô cửa kính và tán cây đạt độ sắc cạnh tối đa.
- Xuất tệp với **JPEG Quality 98** và **Subsampling 0** (không nén kênh màu), loại bỏ hoàn toàn hiện tượng vỡ khối nén.

### 2.3. Tối ưu CSS và Thiết lập hiển thị
- Thẻ `<img>` duy trì:
  ```html
  className="w-full h-full object-cover object-left md:object-center"
  ```
- **Không sử dụng** bất kỳ CSS filter `blur` nào.
- **Không sử dụng** CSS `transform: scale()` gây suy giảm chất lượng hiển thị.
- Khi hiển thị ở màn hình 1920px, 1648px hay 1366px, trình duyệt thực hiện cơ chế **Downsampling (thu nhỏ ảnh chất lượng cao)** thay vì Upscaling, mang lại trải nghiệm hiển thị siêu nét trên mọi thiết bị.

---

## 3. DANH SÁCH FILE ẢNH ĐÃ THAY THẾ VÀ THÔNG SỐ KỸ THUẬT MỚI

| Tên tệp banner mới | Nguồn ảnh gốc sử dụng | Kích thước mới | Dung lượng mới | Đánh giá chất lượng trực quan |
| :--- | :--- | :---: | :---: | :---: |
| **`banner_utt_navy.jpg`** | `giang-duong-utt.jpg` (UTT Media) | **2560 × 600 px** | **1,267 KB** | **Cực kỳ sắc nét, trong trẻo, không vỡ hạt** |
| **`banner_2_tuyen_sinh.jpg`** | `sinh-vien-utt.jpg` (UTT Media) | **2560 × 600 px** | **503 KB** | **Rõ nét, màu sắc tươi sáng** |
| **`banner_3_hop_tac.jpg`** | `news_hop_tac.jpg` (UTT News) | **2560 × 600 px** | **670 KB** | **Sắc nét, hội trường lễ ký rõ chi tiết** |
| **`banner_4_nghien_cuu.jpg`** | `news_hoi_nghi.jpg` (UTT News) | **2560 × 600 px** | **451 KB** | **Rõ nét, hội thảo trang trọng** |
| **`banner_5_du_an.jpg`** | `news_du_an.jpg` (UTT News) | **2560 × 600 px** | **446 KB** | **Rõ nét, bố cục cân đối** |

---

## 4. KẾT QUẢ KIỂM THỬ THỰC TẾ

1. **Kiểm tra Build Frontend:**
   - Lệnh: `npm run build --prefix frontend`
   - Kết quả: `✓ built in 5.86s` (0 lỗi, 0 cảnh báo).
2. **Kiểm thử trực quan trên trình duyệt (Subagent Browser `d0ae53b1-0ef5-4b18-ba43-8ae0b814b3a1`):**
   - **Tọa độ & Hiển thị:** Viewport 1648 × 928 px desktop.
   - **Độ nét thực tế:** Ảnh tòa nhà UTT hiển thị rõ ràng từng ban công kính, tường gạch cam, tán cây và kết cấu kiến trúc; các đường vát chéo đồ họa chuẩn xác từng pixel.
   - **Bảo toàn giao diện:**
     - Topbar cam đúng 4 link + 2 cờ.
     - Header trắng và menu 8 mục cân đối.
     - Thanh 5 lĩnh vực nổi đặt ngay chân banner.
     - Cửa sổ Chatbot nổi mở sẵn ở góc phải trên (`top: 152px`, `right: 26px`, `w: 400px`, `h: 385px`).
3. **Ảnh chụp kiểm chứng:**
   - Đường dẫn ảnh chụp toàn cảnh: `C:\Users\Admin\.gemini\antigravity\brain\d0ae53b1-0ef5-4b18-ba43-8ae0b814b3a1\browser_sandbox\screenshots\step_107_shot_1.png`
   - File host verified: `final_step_109.png`.
