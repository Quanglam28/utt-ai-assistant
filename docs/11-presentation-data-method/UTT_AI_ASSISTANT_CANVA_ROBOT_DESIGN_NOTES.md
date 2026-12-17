# GHI CHÚ THIẾT KẾ BỘ SLIDE CANVA PREMIUM – UTT AI ASSISTANT (ROBOT XANH NGỌC)

> **Tệp đầu ra chính:** [`UTT_AI_ASSISTANT_CANVA_ROBOT_PREMIUM_FINAL.pptx`](./UTT_AI_ASSISTANT_CANVA_ROBOT_PREMIUM_FINAL.pptx) (18 slides, 16:9 `13.333" × 7.5"`, chỉnh sửa trực tiếp trên PowerPoint & Canva)  
> **Ảnh tổng quan 18 slide:** [`UTT_AI_ASSISTANT_CANVA_ROBOT_PREVIEW.png`](./UTT_AI_ASSISTANT_CANVA_ROBOT_PREVIEW.png)

---

## 1. BẢNG MÀU – FUTURISTIC AI LIGHT CYAN PREMIUM

Loại bỏ màu cam chủ đạo cũ, chuyển toàn bộ hệ thống màu theo ảnh mẫu Robot AI xanh ngọc:

| Vai trò | Tên màu | Mã Hex | Ứng dụng chính |
|---|---|---|---|
| Nền sáng chính | Trắng ngọc trai | `#F7FCFD` | Nền trang nội dung & vùng đọc chữ tương phản cao |
| Nền chuyển / thẻ nhấn | Xanh cyan nhạt | `#D9F6F7` | Nền slide bìa, kết luận, pill tiêu đề phần |
| Điểm nhấn công nghệ | Xanh ngọc | `#49C8D0` | Thanh nhấn trên cùng, đường viền thẻ, mũi tên luồng |
| Màu chủ đạo thương hiệu | Xanh teal đậm | `#168D9B` | Tiêu đề phụ, KPI chính, biểu đồ, thẻ cải tiến |
| Chữ tiêu đề & nền code | Xanh navy | `#123A52` | Toàn bộ tiêu đề trang, văn bản chính, terminal tái lập |
| Chữ phụ & chú thích | Xám xanh | `#5B7888` | Subtitle, mô tả phụ, footer (`12 pt`) |

*Màu ngữ nghĩa phụ trợ (chỉ dùng cho badge `PASS` / `SAFE_ABSTAIN` / `CHUA_XAC_MINH`):* Emerald `#0E7C56` trên `#E6F7F1`, Amber `#9A5B0A` trên `#FDF5E6`, Rose `#B83227` trên `#FDECEB`.

---

## 2. FONT CHỮ & TYPOGRAPHY

- **Font sử dụng trong tệp PowerPoint:** `Segoe UI` (cài đặt sẵn trên Windows, hiển thị tiếng Việt sắc nét không lỗi dấu khi mở bằng PowerPoint lẫn khi import lên Canva; có thể đổi hàng loạt sang `Be Vietnam Pro` / `Montserrat` trên Canva chỉ với 1 lần chọn *"Change all"*).
- **Phân cấp cỡ chữ:**
  - Tiêu đề trang bìa: `44 pt` Bold; Tiêu đề nội dung: `28 pt` Bold.
  - Tiêu đề nhóm / thẻ: `15.5–18 pt` Bold.
  - Nội dung & bảng: `13.5–16 pt`.
  - Chú thích & footer: `12 pt` (không dùng chữ dưới `12 pt`).

---

## 3. SỬ DỤNG ROBOT AI & THAY ĐỔI BỐ CỤC 18 SLIDE

- **Xử lý ảnh robot mẫu:** Cắt riêng nhân vật Robot AI trắng-bạc/xanh ngọc bên phải ảnh gốc kèm xử lý alpha làm mềm viền (`robot_hero_clean.png`), **không sử dụng ảnh nền gốc chứa các ô minh họa** để tránh chữ đè lên hình.
- **Vị trí sử dụng Robot:**
  - **Slide 1 (Trang bìa):** Hero Robot lớn ở 1/3 bên phải trên nền neural/mạch điện mảnh; tiêu đề `UTT AI ASSISTANT` và 4 KPI pills nổi bật bên trái.
  - **Slide 18 (Kết luận):** Hero Robot bên phải đồng hành cùng 4 thẻ tổng kết thành tựu bên trái (`DEMO-READY ON STAGING`).
  - **Slide 2–17 (Nội dung):** Không lặp lại robot lớn; tối đa diện tích cho sơ đồ 4 tầng (S2), glass cards (S3), KPI + Donut chart native (S4), flowchart 4 bước (S5), pipeline làm sạch (S6), cây quyết định RBAC (S7), bảng chia tập & ví dụ đánh giá (S8–S9), BM25 vs Pipeline 6 tầng vs so sánh 2 cột (S10–S12), thẻ cấu hình (S13), bảng PASS/FAIL (S14), khung giao diện Chrome demo (S15), thẻ hạn chế trung thực (S16) và terminal tái lập (S17).

---

## 4. CÁCH NHẬP VÀO CANVA ĐỂ CHỈNH SỬA

1. Truy cập Canva → chọn **Create a design** (hoặc **Upload**) → kéo thả tệp `UTT_AI_ASSISTANT_CANVA_ROBOT_PREMIUM_FINAL.pptx`.
2. Canva giữ nguyên kích thước `16:9` (`1920×1080`), toàn bộ hộp chữ, thẻ bo góc, bảng, biểu đồ Donut (Slide 4) và speaker notes ở dạng đối tượng chỉnh sửa được.
3. Nếu muốn đổi font đồng bộ theo bộ brand Canva: chọn bất kỳ text box nào → đổi font sang **Montserrat** (tiêu đề) hoặc **Be Vietnam Pro** (nội dung) → bấm **Change all** ở thanh dưới cùng.

---

## 5. CÁC SỐ LIỆU ĐÃ XÁC MINH & ĐỒNG BỘ

- **Kho Q&A Staging (`127.0.0.1:5435`):** `150` Q&A gốc trong `du_lieu/kho_hoi_dap.json` (`SHA-256: 960a55fd...`), trong đó **`116` Q&A `CON_HIEU_LUC` (`77,3%`)** và **`34` Q&A `CHO_RA_SOAT` (`22,7%`)**.
- **Chỉ mục BM25:** **`64` đoạn công khai đã xác minh** (`71` đoạn nạp bộ nhớ kiểm duyệt, `7` đoạn nguồn `102, 108, 128, 3318, 456` bị lọc chặn hoàn toàn ở mọi API công khai).
- **Phạm vi khóa tuyển sinh:** `1710/QĐ-ĐHCNGTVT` áp dụng từ **khóa K75**; `368/QĐ-ĐHCNGTVT` áp dụng cho **các khóa trước K75**.
- **Kết quả hồi quy đa điều kiện:** **`29/30` PASS (`96,7%`)** và **`1` ca `Q13_K74` `FAIL` (completeness) / `SAFE_ABSTAIN`** (`368` tr.2 không nêu quy tắc GPA tích lũy trước học lại). Không tuyên bố 100%, không khẳng định đã triển khai production.
- **Chất lượng kiểm tra hình ảnh:** Đã render toàn bộ 18 slide ở độ phân giải `1920×1080` bằng PowerPoint COM, sửa lỗi font fallback & căn chỉnh lại lề hộp chữ Slide 1, 10, 18 trước khi bàn giao.
