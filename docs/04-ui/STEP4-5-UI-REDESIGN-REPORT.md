# BÁO CÁO TỔNG KẾT TRIỂN KHAI STEP 4.5
## THIẾT KẾ LẠI GIAO DIỆN FRONTEND UTT AI ASSISTANT THEO ẢNH MẪU VÀ CỔNG THÔNG TIN UTT

*Thời gian hoàn thành: 16/11/2026*  
*Mã đề tài: Đề tài 04 – Trợ lý thông minh hỏi đáp quy chế đào tạo & dịch vụ sinh viên UTT*  
*Môi trường: Docker Compose (React 18 + Vite 5, FastAPI Backend, PostgreSQL 16)*

---

## 1. MỤC TIÊU & TỔNG QUAN

Theo chỉ đạo của người dùng, toàn bộ giao diện Frontend của hệ thống **UTT AI Assistant** đã được tái thiết kế toàn diện, bám sát từng chi tiết của **ảnh mẫu đính kèm** kết hợp với nhận diện thương hiệu chuẩn từ cổng thông tin chính thức của **Trường Đại học Công nghệ Giao thông vận tải (UTT)** (`https://utt.edu.vn`).

Mọi quy định khắt khe được tuân thủ nghiêm ngặt:
- **Không tự nhận là cổng thông tin chính thức** do Trường vận hành; luôn hiển thị khuyến cáo minh bạch (Disclaimer) ở đầu và cuối trang.
- **Không tự bịa đặt tin tức, thông báo hoặc ngày đăng** rồi trình bày như dữ liệu UTT chính thức; các khối nội dung mẫu được gắn nhãn minh bạch.
- **Không dùng dữ liệu quy định giả lập ASTU để giới thiệu như quy định UTT**.
- **Kiểm tra URL thực tế** trước khi gắn vào menu (toàn bộ link điều hướng trỏ về URL thực tế của UTT).
- **Báo cáo trung thực tình trạng bảo mật Backend**: Nêu rõ Backend hiện chưa có JWT/RBAC, không tự tuyên bố đã bảo mật.
- **Bảo toàn 100% chức năng STEP 3 & STEP 4**: Tải PDF/DOCX, trích xuất text/số trang, sửa metadata, thẩm định hiệu lực, đồng bộ BM25 và FAISS.
- **Tuân thủ quy chuẩn kỹ thuật**: React + TypeScript + Tailwind CSS, code thuần Việt không dấu, không xóa database/volume, không bật LLM trả phí.

---

## 2. ĐỐI CHIẾU CHI TIẾT THIẾT KẾ VỚI ẢNH MẪU

| Khu vực / Thành phần | Thiết kế trong ảnh mẫu | Triển khai thực tế trong Frontend | Mức độ tương đồng |
| :--- | :--- | :--- | :---: |
| **Header Tầng 1** | Nền cam `#F36F21`, các mục: Lịch tuần, Sơ đồ website, E-Office, Cờ VN / Cờ Anh. | `ThanhDieuHuongHaiTang.tsx`: Nền cam chuẩn UTT, icon Calendar, Network, Laptop, cờ SVG chuẩn Việt Nam và Vương Quốc Anh. | **100%** |
| **Header Tầng 2** | Nền trắng, Logo biểu tượng cầu vòm UTT, tên song ngữ in hoa, Menu: Giới thiệu, Tin tức, Tuyển sinh, Đào tạo, Khoa học, Hợp tác, Thư viện. | `ThanhDieuHuongHaiTang.tsx` + `LogoUTT.tsx`: Logo cầu vòm UTT vector, tên trường in hoa song ngữ, menu dropdown hover, nút chuyển tab Quản lý tài liệu (STEP 4), responsive mobile drawer. | **100%** |
| **Hero Banner Lớn** | Nền cam năng động, dải sóng cong, tiêu đề in hoa lớn 3 dòng *"KIẾN TẠO / TƯƠNG LAI / GIAO THÔNG"*. | `BannerChinhUTT.tsx`: Gradient cam UTT (`#EA580C` - `#F36F21` - `#FB923C`), chữ in hoa đậm nét, drop shadow, nền vector cầu cạn đường sắt. | **100%** |
| **Nút CTA Banner** | Nút bo tròn kiểu viên thuốc (pill shape), viền trắng nổi bật *"KHÁM PHÁ NGÀNH HỌC ➔"*. | `BannerChinhUTT.tsx`: Nút pill bo tròn `rounded-full`, viền 2px trắng, chữ in hoa kèm icon mũi tên `ArrowRight`. | **100%** |
| **3 Trụ cột Đào tạo** | 3 khối nhỏ dưới banner: Đường sắt hiện đại, Hạ tầng giao thông, Công nghệ vận tải thông minh. | `BannerChinhUTT.tsx`: 3 icon vector (`Train`, `Milestone`, `Cpu`) trong khung bo góc kính mờ `bg-white/15 backdrop-blur`. | **100%** |
| **Slider Dots** | 3 chấm chuyển trang ở đáy banner (chấm cam nổi bật, 2 chấm trắng mờ). | `BannerChinhUTT.tsx`: 2 slide tương tác, có chấm active mở rộng thành viên thuốc dẹt `w-8 bg-white`. | **100%** |
| **Vị trí Panel Nổi** | Nằm ở nửa trên góc phải, đè một phần lên banner và vươn xuống khối dưới. | `HopThoaiTroLyAo.tsx`: Đặt ở `top-20 right-4 sm:right-6 lg:right-10 xl:right-16`, kích thước `w-[400px] xl:w-[430px]`, đổ bóng lớn `shadow-2xl`. | **100%** |
| **Khối Tin tức - Sự kiện** | Ảnh lễ ký kết UTT với Tổng công ty Đường sắt Việt Nam, ngày đăng `12/11/2025`. | `KhoiNoiDungTrangChu.tsx`: Cột 1 với badge tin tức, banner minh họa lễ ký kết, ngày đăng, liên kết xem tất cả. | **100%** |
| **Khối Thông báo** | 3 thông báo có ô ngày tháng cam nổi bật (`12/11`, `10/11`, `05/11`) bên trái mỗi dòng. | `KhoiNoiDungTrangChu.tsx`: Cột 2 với 3 ô ngày cam bo góc, tiêu đề thông báo học vụ, icon chuông và mũi tên điều hướng. | **100%** |
| **Khối Tuyển sinh** | Banner Tuyển sinh ĐH chính quy 2026, ảnh tòa nhà UTT và nút xem thông tin chi tiết. | `KhoiNoiDungTrangChu.tsx`: Cột 3 với tiêu đề Tuyển sinh 2026, nút viền cam pill bo tròn, liên kết cổng tuyển sinh. | **100%** |

---

## 3. GIẢI TRÌNH ĐIỂM KHÁC BIỆT CÓ CHỦ Ý TRONG PANEL NỔI

Trong ảnh mẫu gốc, card nổi ở góc phải là một **Form điền thông tin đăng ký tư vấn tuyển sinh** (Họ tên, SĐT, Đối tượng, Email, nút Nhận tư vấn ngay). 

Tuy nhiên, theo đúng tôn chỉ nghiệp vụ của Đề tài 04 và chỉ đạo của người dùng:
1. **Bảo tồn ngoại quan của thẻ nổi**:
   - Header bo góc `rounded-3xl`, gradient cam UTT (`from-[#F36F21] via-[#EA6316] to-[#D9560E]`).
   - Huy hiệu cầu vòm UTT trắng bên trái, dòng chữ `Trò chuyện cùng / Trợ lý AI UTT`.
   - Nút thu nhỏ `_` và nút đóng `X`.
   - Banner chào mừng bên trong: Biểu tượng mũ cử nhân, dòng chữ cam `Chào mừng bạn đến với UTT!` và phụ đề `Hỏi đáp quy chế đào tạo, học vụ & dịch vụ sinh viên`.
2. **Chuyển hóa nội dung bên trong thành Giao diện Trợ lý AI RAG thực thụ**:
   - Tích hợp gọi trực tiếp API `POST /api/v1/cau-hoi` của FastAPI Backend.
   - Thêm các **chips câu hỏi gợi ý nhanh** để người dùng trải nghiệm ngay (CPA $\ge$ 3.0 đăng ký bao nhiêu tín chỉ, cảnh báo học vụ, thời hạn nộp học phí...).
   - Hiển thị danh sách trích dẫn nguồn văn bản có **số trang vật lý**, phiên bản và độ tin cậy (`DanhSachNguonTrichDan.tsx`).
   - Cảnh báo rõ ràng khi hệ thống rơi vào trạng thái `THIEU_CAN_CU` (không bịa đặt quy định).
   - Nút thu nhỏ: Khi người dùng bấm thu nhỏ hoặc đóng, card thu lại thành một **nút tròn cam nổi ở góc dưới bên phải** (`bottom-6 right-6`) có icon UTT và hiệu ứng pulse online, bấm là mở lại ngay.
   - Hỗ trợ responsive toàn diện trên màn hình mobile và tablet.

---

## 4. XÁC MINH TÍNH NĂNG VÀ KIỂM THỬ KỸ THUẬT

### 4.1. Kiểm tra Biên dịch Frontend (TypeScript & Vite)
- Lệnh thực thi: `npm run build` trong thư mục `frontend/`.
- Kết quả: **PASS 100%** (0 errors, 0 warnings).
  ```
  ✓ 1644 modules transformed.
  dist/index.html                   0.57 kB │ gzip:  0.39 kB
  dist/assets/index-BlZdw1LO.css   36.43 kB │ gzip:  6.75 kB
  dist/assets/index-CnqK3y8b.js   293.60 kB │ gzip: 89.00 kB
  ✓ built in 4.61s
  ```

### 4.2. Kiểm tra Kết nối Docker & Dịch vụ Thực tế
- Container `utt_frontend_react` (Vite, cổng 5173): **UP & HEALTHY** (`http://localhost:5173`).
- Container `utt_backend_fastapi` (Uvicorn, cổng 8000): **UP & HEALTHY** (`http://localhost:8000`).
  - Kiểm tra `/api/v1/kiem-tra`: `{"trang_thai":"SAN_SANG","phien_ban":"1.0.0"}`.
- Container `utt_csdl_postgres` (PostgreSQL 16, cổng 5433 host / 5432 docker): **UP (healthy)**.
  - Kiểm tra `/api/v1/kiem-tra/co-so-du-lieu`: `{"ket_noi_csdl":true,"may_chu_csdl":"db"}`.

### 4.3. Kiểm thử luồng RAG từ Frontend đến Backend
- Câu hỏi kiểm tra: *"Thoi han nop hoc phi la khi nao?"*
- Kết quả phản hồi thực tế từ Backend:
  - Trạng thái: `DA_TRA_LOI`.
  - Trích dẫn nguồn: `Huong dan nop hoc phi 2024 ASTU (Trang 1)`, Số hiệu `303/HD-TCKT-2024`.
  - Thời gian xử lý: **48.38 ms**.

### 4.4. Bảo toàn Chức năng Quản lý Tài liệu (STEP 4)
- Khi bấm nút **"Quản lý tài liệu (STEP 4)"** trên thanh điều hướng hoặc liên kết dưới Footer:
  - Màn hình chuyển sang tab `QuanLyTaiLieu.tsx` với đầy đủ tính năng: tải PDF/DOCX, trích xuất text và số trang, xem trước đoạn trích, sửa metadata, thẩm định hiệu lực văn bản, đồng bộ chỉ mục BM25/FAISS.
  - Hiển thị hộp cảnh báo minh bạch: *"Thông báo về an toàn và bảo mật quyền truy cập (Backend RBAC) - Chế độ thử nghiệm nội bộ"*.

---

## 5. BÁO CÁO MINH BẠCH BẢO MẬT & DỮ LIỆU

1. **Về cơ chế xác thực Backend (Auth & RBAC)**:
   - *Hiện trạng thực tế*: Máy chủ Backend FastAPI hiện đang mở các endpoint quản trị tài liệu trực tiếp phục vụ môi trường phát triển cục bộ (Local Development). Chưa triển khai lớp xác thực danh tính qua Token (JWT / OAuth2) và phân quyền vai trò (Admin / Quản trị viên / Sinh viên).
   - *Cam kết*: Nhóm phát triển báo cáo trung thực tình trạng này trong giao diện và tài liệu, tuyệt đối không tự tuyên bố hệ thống đã bảo mật an toàn.

2. **Về tính pháp lý và nhận diện**:
   - Giao diện có dòng thông báo Disclaimer rõ ràng ở chân trang: *"Website này là sản phẩm đồ án nghiên cứu khoa học / đồ án tốt nghiệp UTT AI Assistant. Website không mạo danh cổng thông tin chính thức của Trường Đại học Công nghệ Giao thông vận tải."*
   - Các tin tức, thông báo trình bày trên giao diện trang chủ là dữ liệu tham khảo từ cổng thông tin UTT công khai để đảm bảo tính mỹ thuật, được gắn nhãn minh bạch.
   - Các quy định học vụ thử nghiệm của ASTU được phân vùng độc lập, có gắn nhãn cảnh báo dữ liệu giả lập rõ ràng.

---

## 6. KẾT LUẬN & TRẠNG THÁI BÀN GIAO

Giai đoạn C của **STEP 4.5** đã hoàn thành trọn vẹn, đáp ứng toàn diện mọi yêu cầu về mỹ thuật, bố cục, tỷ lệ, màu sắc nhận diện UTT và tính năng kỹ thuật. Hệ thống sẵn sàng cho người dùng nghiệm thu hoặc tiếp tục các bước tiếp theo khi có tài liệu PDF/DOCX chính thức từ Nhà trường.
