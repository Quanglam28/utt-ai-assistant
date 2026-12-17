# ĐỐI SOÁT NGUỒN CHÍNH THỨC & XUNG ĐỘT THỜI HẠN NỘP HỒ SƠ TẠI STT 30

**Khóa đối soát duy nhất (`ma_qa`):** `3a260751-0691-4ad7-ac56-071326596a3c`  
**STT trong `kho_hoi_dap.json`:** `30`  
**Câu hỏi gốc (giữ nguyên):** *Hồ sơ và thời gian nộp hồ sơ xin miễn giảm học phí cho sinh viên UTT như thế nào?*  
**Trạng thái hiện tại trên Staging `5435`:** `CON_HIEU_LUC` (đang bị chặn an toàn ở tầng runtime trả `THIEU_CAN_CU` do bản ghi cũ dẫn `512/QD-DHCNGTVT-CTHSSV` chưa xác minh)  
**Kết luận cổng phê duyệt:** **`NEEDS_SOURCE_RECHECK` — KHÓA CẬP NHẬT (`CHƯA CHỌN THÁNG 10 HAY THÁNG 11 LÀM HẠN CUỐI DUY NHẤT`)**

---

## 1. HIỆN TRẠNG NỘI DUNG LƯU TRONG JSON & POSTGRESQL STAGING `5435`

- **Nội dung đang lưu (`DB_ANS == JSON_ANS`):**
  > *"Hồ sơ gồm: Đơn xin miễn giảm học phí (theo mẫu) và Bản sao công chứng giấy tờ minh chứng diện chính sách (thẻ thương binh, giấy chứng nhận hộ nghèo...). Sinh viên nộp về Phòng Công tác HSSV trong vòng 30 ngày kể từ ngày bắt đầu học kỳ mới."*
- **Các điểm sai lệch đã xác nhận của bản cũ:**
  1. Sai nơi tiếp nhận: ghi *"Phòng Công tác HSSV"* thay vì **Văn phòng Tiếp công dân và người học (Văn phòng Một cửa)** trực thuộc Phòng Đào tạo.
  2. Sai thời hạn: tự đưa con số *"trong vòng 30 ngày kể từ ngày bắt đầu học kỳ mới"* không tồn tại trong văn bản hiện hành của UTT.
  3. Gắn số hiệu tham chiếu cũ `512/QD-DHCNGTVT-CTHSSV` không phải văn bản quy định miễn, giảm học phí hiện hành.

---

## 2. ĐỐI CHIẾU NGUYÊN VĂN HAI QUYẾT ĐỊNH CHÍNH THỨC KÝ CÙNG NGÀY `16/04/2024`

Khi kiểm tra trực tiếp các tệp PDF chính thức tải từ Cổng thông tin UTT (`https://utt.edu.vn/vn/daotao/quy-dinh-quy-che/cac-van-ban-quy-dinh-ve-sinh-vien-a16489.html`), phát hiện **hai Quyết định chính thức được ký trong cùng một ngày `16/04/2024` bởi cùng một người ký (`KT. Hiệu trưởng - Phó Hiệu trưởng TS. Nguyễn Văn Lâm`) và cùng theo đề nghị của `Trưởng phòng Đào tạo`**, nhưng ghi **hai khung thời gian nhận hồ sơ miễn, giảm học phí khác nhau**:

| Tiêu chí đối chiếu | Văn bản 1: Quyết định `2754/QĐ-ĐHCNGTVT` | Văn bản 2: Quyết định `2678/QĐ-ĐHCNGTVT` |
|---|---|---|
| **Tệp PDF gốc đối chiếu** | `n399_item_3_att_4.pdf` (9 trang) | `n399_item_3_att_3.pdf` (9 trang) |
| **Tên văn bản** | Quyết định ban hành Quy định hướng dẫn thực hiện chính sách miễn, giảm học phí và Hỗ trợ chi phí học tập đối với sinh viên Trường ĐH Công nghệ GTVT | Quyết định ban hành Quy chế tổ chức hoạt động của văn phòng “Tiếp công dân và người học” Trường ĐH Công nghệ GTVT |
| **Ngày ký & Người ký** | `16/04/2024` — KT. Hiệu trưởng, Phó Hiệu trưởng TS. Nguyễn Văn Lâm | `16/04/2024` — KT. Hiệu trưởng, Phó Hiệu trưởng TS. Nguyễn Văn Lâm |
| **Đơn vị trình ký** | Theo đề nghị của Trưởng phòng Đào tạo (Trang 1) | Theo đề nghị của Trưởng phòng Đào tạo (Trang 1) |
| **Thời điểm bắt đầu hiệu lực** | **Từ Học kỳ I năm học 2024 – 2025** (Điều 2 QĐ Trang 1 & Điều 11 Quy định Trang 6: *"Các văn bản trước đây trái với Quy định này đều bị bãi bỏ"*) | **Kể từ ngày ký `16/04/2024`** (Điều 2 QĐ Trang 1: *"Các văn bản trước đây trái với Quyết định này đều bị bãi bỏ"*) |
| **Đối tượng & Phạm vi điều chỉnh** | Văn bản chuyên ngành trực tiếp điều chỉnh chế độ, hồ sơ, thủ tục miễn giảm học phí và hỗ trợ chi phí học tập đối với **sinh viên đại học hệ chính quy** (Điều 1, Điều 2 Trang 2) | Văn bản quy định cơ chế một cửa và danh mục 23 quy trình giải quyết thủ tục hành chính đối với người học tại Văn phòng Tiếp công dân và người học (Trang 2 – 8) |
| **Nơi nộp hồ sơ** | *"Văn phòng Một cửa các Cơ sở đào tạo sinh viên đang học tập"* (Điều 8 Khoản 2b Trang 4); Phòng Đào tạo chủ trì xét hồ sơ (Điều 10 Khoản 2 Trang 5) | *"Văn phòng Tiếp công dân và người học"* trực thuộc Phòng Đào tạo → chuyển Phòng Đào tạo giải quyết → nhận tiền tại Phòng TCKT (Phụ lục TT 6 Trang 5) |
| **Biểu mẫu hồ sơ** | **Mẫu 01** (Đơn đề nghị miễn, giảm học phí — Trang 7), **Mẫu 02** (Đơn đề nghị hỗ trợ chi phí học tập diện DTTS hộ nghèo/cận nghèo — Trang 8), **Mẫu 03** (Đơn đề nghị hỗ trợ chi phí học tập diện khuyết tật khó khăn kinh tế — Trang 9) kèm bản sao chứng thực giấy tờ minh chứng; nộp 01 bộ lần đầu cho cả khóa học, riêng hộ nghèo/cận nghèo nộp bổ sung giấy chứng nhận đầu năm hành chính (Điều 8.1 Trang 4 & Điều 9.2 Trang 5) | Ghi tóm tắt: *"- Thẻ sinh viên; - Hồ sơ theo quy định"* (Phụ lục TT 6 Trang 5) |
| **Thời gian nhận hồ sơ HK I** | ***"Từ đầu năm học đến hết tháng 10."*** (Điều 8 Khoản 2a Trang 4) | ***"Đối với HK I từ tháng 9 đến hết tháng 11"*** (Phụ lục TT 6 Trang 5) |
| **Thời gian nhận hồ sơ HK II** | ***"Từ đầu tháng 02 đến hết tháng 3."*** (Điều 8 Khoản 2a Trang 4) | ***"HK2 từ tháng 12 đến hết tháng 3"*** (Phụ lục TT 6 Trang 5) |
| **Chế tài / Thời hạn xử lý** | *"Nhà trường không chịu trách nhiệm hoàn trả học phí cho những sinh viên không nộp hồ sơ theo đúng thời gian quy định."* (Điều 8 Khoản 2a Trang 4) | *"Giải quyết trong 10 ngày khi kết thúc thời gian nhận hồ sơ"* (Phụ lục TT 6 Trang 5) |

---

## 3. TRÍCH DẪN NGUYÊN VĂN TỪNG ĐOẠN GỐC ĐỂ PHỤC VỤ XÁC MINH

### 3.1. Nguyên văn Điều 8 Khoản 2 Quyết định `2754/QĐ-ĐHCNGTVT` (Trang 4 PDF)

> *"2. Thời gian và địa điểm sinh viên nộp hồ sơ xét miễn, giảm học phí*  
> *a) Thời gian*  
> *- Đối với học kỳ I: Sinh viên nộp hồ sơ xét miễn, giảm học phí trong thời gian từ đầu năm học đến hết tháng 10.*  
> *- Đối với học kỳ II: Sinh viên nộp hồ sơ xét miễn, giảm học phí trong thời gian từ đầu tháng 02 đến hết tháng 3.*  
> *Nhà trường không chịu trách nhiệm hoàn trả học phí cho những sinh viên không nộp hồ sơ theo đúng thời gian quy định.*  
> *b) Địa điểm:*  
> *Sinh viên nộp hồ sơ đề nghị miễn, giảm học phí tại Văn phòng Một cửa các Cơ sở đào tạo sinh viên đang học tập."*

### 3.2. Nguyên văn Phụ lục Mục 6 Quyết định `2678/QĐ-ĐHCNGTVT` (Trang 5 PDF)

> *"TT 6 | THU HỒ SƠ MGHP; HỖ TRỢ CHI PHÍ HỌC TẬP | Biểu mẫu; giấy tờ kèm theo: - Thẻ sinh viên; - Hồ sơ theo quy định (Thời gian nhận hồ sơ: đối với HK I từ tháng 9 đến hết tháng 11; HK2 từ tháng 12 đến hết tháng 3) | Tóm tắt quy trình: Sinh viên nộp hồ sơ theo mẫu tại Văn phòng → Phòng Đào tạo giải quyết → sinh viên nhận tiền trực tiếp tại phòng Tài chính Kế toán... | Thời gian giải quyết: Giải quyết trong 10 ngày khi kết thúc thời gian nhận hồ sơ."*

### 3.3. Ghi nhận thêm điểm sai số dẫn chiếu nội bộ ngay trong Điều 8 Khoản 1 QĐ `2754/QĐ-ĐHCNGTVT` (Trang 4 PDF)

Ngoài mâu thuẫn mốc tháng giữa `2754/QĐ` và `2678/QĐ`, tại Điều 8 Khoản 1 Trang 4 PDF `2754/QĐ` còn có sự lệch số thứ tự khoản khi dẫn chiếu ngược lên Điều 3 (Khoản 2 Điều 3 là *sinh viên mồ côi không quá 22 tuổi*, Khoản 3 Điều 3 là *sinh viên khuyết tật*, Khoản 4 Điều 3 là *DTTS hộ nghèo/cận nghèo*, nhưng dòng giấy tờ khuyết tật tại Trang 4 lại in *"Khoản 2 Điều 3"* và dòng giấy chứng nhận hộ nghèo lại in *"Khoản 3 Điều 3"*). Do đó, khi biên soạn đáp án chuẩn, chỉ nên diễn đạt nguyên tắc *"bản sao chứng thực giấy tờ chứng minh tương ứng với từng nhóm đối tượng theo Điều 8 Quyết định 2754/QĐ-ĐHCNGTVT"* thay vì chép máy móc số khoản dẫn chiếu bị in lệch.

---

## 4. PHÂN TÍCH PHÁP LÝ – NGHIỆP VỤ & LÝ DO GIỮ CHẶN `NEEDS_SOURCE_RECHECK`

1. **Tại sao không được tự chọn tháng 10 hoặc tháng 11 ở tầng kỹ thuật:**
   - Nếu chatbot tự chọn **tháng 11** (theo `2678/QĐ`) làm hạn cuối duy nhất, sinh viên nộp vào tháng 11 có nguy cơ bị từ chối căn cứ chế tài tại Điều 8 Khoản 2a `2754/QĐ` (*"đến hết tháng 10... Nhà trường không chịu trách nhiệm hoàn trả học phí cho những sinh viên không nộp hồ sơ theo đúng thời gian quy định"* — nhất là khi `2754/QĐ` có số quyết định lớn hơn và thời điểm bắt đầu hiệu lực muộn hơn là `HK I 2024–2025`).
   - Ngược lại, nếu khóa tân sinh viên nhập học muộn vào cuối tháng 9 / tháng 10 mà Văn phòng Một cửa thực tế áp dụng lịch kéo dài đến hết tháng 11 theo `2678/QĐ` (hoặc theo thông báo riêng từng học kỳ), việc khẳng định cứng một mốc duy nhất khi chưa có ý kiến của Phòng Đào tạo là thiếu căn cứ vận hành thực tế.
2. **Quyết định xử lý bắt buộc trước khi ghi DB:**
   - Giữ nguyên `ma_qa = 3a260751-0691-4ad7-ac56-071326596a3c` (`STT 30`) ở nhóm **`NEEDS_SOURCE_RECHECK`** trong `CORRECTED-55-UUID-APPROVAL.csv` với cờ khóa `KHOA_NEEDS_SOURCE_RECHECK_CHUA_CHON_THANG_10_HAY_THANG_11`.
   - Runtime hiện tại tiếp tục từ chối an toàn (`THIEU_CAN_CU`), không trả lời sai mốc *"30 ngày"* hay *"Phòng Công tác HSSV"*.
   - **Điều kiện mở khóa duy nhất:** Có xác nhận nghiệp vụ chính thức từ Phòng Đào tạo / Văn phòng Tiếp công dân và người học (hoặc Thông báo thu hồ sơ MGHP năm học hiện hành) xác định rõ: (a) áp dụng thống nhất hạn cuối Điều 8.2a `2754/QĐ-ĐHCNGTVT` (HK I hết tháng 10; HK II tháng 02 – hết tháng 03), hay (b) áp dụng khung tiếp nhận Một cửa tại Phụ lục Mục 6 `2678/QĐ-ĐHCNGTVT` (HK I tháng 9 – hết tháng 11; HK II tháng 12 – hết tháng 03), hay (c) tách theo đối tượng khóa cũ (`2754/QĐ`) và khóa mới nhập học / lịch thông báo từng kỳ.
