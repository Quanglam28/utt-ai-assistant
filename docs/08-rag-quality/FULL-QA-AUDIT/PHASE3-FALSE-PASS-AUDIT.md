# KIỂM TOÁN PHÁT HIỆN PASS SAI & ĐỐI CHIẾU TOÀN VĂN ĐOẠN NGUỒN (GIAI ĐOẠN 3)

> **Nguyên tắc kiểm toán (Mục 2):** Không đánh giá từ `doan_trich_yeu` bị cắt ngắn. Mọi phát biểu định lượng (giờ giấc, số ngày, điểm sàn, điểm ưu tiên, tỷ lệ, GPA) được đối chiếu trực tiếp với **TOÀN VĂN `doan_tai_lieu.noi_dung`** trên PostgreSQL staging `5435`.

## 1. ĐỐI CHIẾU CÁC TRƯỜNG HỢP BẮT BUỘC

| Câu hỏi / Phát biểu cần chứng minh | `ma_doan` | Số hiệu văn bản | Điều/Khoản, Trang | Nguyên văn ngắn của nguồn hỗ trợ | Kết luận |
|---|---|---|---|---|---|
| Con em thương binh, bệnh binh học tại UTT được hưởng chính sách m *(Phát biểu: `Theo Điều 8 Quy định 512/QD-DHCNGTVT-CTHSSV, con thương binh hoặc`)* | `39024188-ec70-4e45-8479-e9793331391b` | `512/QD-DHCNGTVT-CTHSSV` | `Điều 8`, tr.`2` | "Điều 8. Chế độ miễn, giảm học phí theo quy định nhà nước 1. Miễn 100% học phí: Sinh viên là con liệt sĩ, thương binh nặng; sinh viên khuyết tật; sinh viên người..." | **SUPPORTED** |
| Khu Ký túc xá UTT có bảo đảm an ninh, camera giám sát và quản lý  *(Phát biểu: `23h00`)* | `NULL` | `215/QD-DHCNGTVT-KTX` | `Điều 3`, tr.`1` | *(Không có `doan_id` liên kết trong `hoi_dap_nguon`)* | **UNSUPPORTED** (`doan_id=NULL`) |
| Khối ngành Trí tuệ nhân tạo và Công nghệ thông tin UTT có chính s *(Phát biểu: `Khối Công nghệ thông tin - Trí tuệ nhân tạo được ưu tiên xét tuyể`)* | `NULL` | `01/DA-DHCNGTVT-2025` | `Điều 4`, tr.`3` | *(Không có `doan_id` liên kết trong `hoi_dap_nguon`)* | **UNSUPPORTED** (`doan_id=NULL`) |
| Lệ phí đăng ký xét tuyển đại học tại UTT là bao nhiêu và nộp theo *(Phát biểu: `Lệ phí xét tuyển đối với các phương thức xét tuyển sớm của trường`)* | `NULL` | `01/DA-DHCNGTVT-2025` | `Điều 1`, tr.`1` | *(Không có `doan_id` liên kết trong `hoi_dap_nguon`)* | **UNSUPPORTED** (`doan_id=NULL`) |
| Quy định giờ mở và đóng cửa hàng ngày tại Ký túc xá sinh viên UTT *(Phát biểu: `05h30, 23h00`)* | `1d74001e-cd0c-417c-95e3-7968f152adfa` | `215/QD-DHCNGTVT-KTX` | `Điều 3`, tr.`1` | "Điều 3. Đối tượng ưu tiên xét duyệt vào ở Ký túc xá UTT 1. Ưu tiên 1: Tân sinh viên khóa mới; sinh viên thuộc diện chính sách xã hội (con liệt sĩ, thương bệnh b..." | **SUPPORTED** |
| Sinh viên bị ốm đau đột xuất trong ngày thi phải làm thủ tục xin  *(Phát biểu: `03 ngày`)* | `2eede4b2-b5fe-46fa-96ea-aad85b933e3d` | `1672/QĐ-ĐHCNGTVT-KTĐBCL` | `Điều 15`, tr.`1` | "Điều 15. Thủ tục và thời hạn nộp đơn phúc khảo bài thi 1. Trong thời hạn 07 ngày làm việc kể từ ngày công bố điểm thi kết thúc học phần trên hệ thống Portal, si..." | **UNSUPPORTED** (nguồn thiếu `03 ngày`) |
| Thí sinh khuyết tật hoặc thuộc diện dân tộc thiểu số được hưởng c *(Phát biểu: `0.75 điểm`)* | `e3fed36d-a841-42f7-8b0c-3c0b4250c343` | `01/DA-DHCNGTVT-2025` | `Điều 1`, tr.`1` | "Điều 1. Đối tượng và điều kiện tuyển sinh đại học UTT 1. Thí sinh đã tốt nghiệp chương trình THPT của Việt Nam (theo hình thức giáo dục chính quy hoặc giáo dục ..." | **UNSUPPORTED** (nguồn thiếu `0.75 điểm`) |
| Thí sinh đăng ký nhiều nguyện vọng vào UTT có bị trừ điểm so với  *(Phát biểu: `Không. Theo quy chế tuyển sinh, tất cả các nguyện vọng vào UTT đề`)* | `609d547a-db22-41cd-a449-4724dacec5d2` | `01/DA-DHCNGTVT-2025` | `Điều 2`, tr.`2` | "Điều 2. Các phương thức xét tuyển chính năm 2025 - Phương thức 1 (PT1): Xét tuyển thẳng và ưu tiên xét tuyển theo Quy chế tuyển sinh hiện hành của Bộ Giáo dục v..." | **UNSUPPORTED** (đoạn nguồn không nhắc tới nguyện vọng) |
| Thí sinh đạt giải học sinh giỏi cấp tỉnh có được cộng điểm ưu tiê *(Phát biểu: `1.0 điểm, 1.5 điểm, 2.0 điểm`)* | `NULL` | `01/DA-DHCNGTVT-2025` | `Điều 1`, tr.`1` | *(Không có `doan_id` liên kết trong `hoi_dap_nguon`)* | **UNSUPPORTED** (`doan_id=NULL`) |
| Thời gian nhận hồ sơ xét tuyển sớm bằng phương thức học bạ THPT n *(Phát biểu: `Đợt 1 nhận hồ sơ xét tuyển học bạ THPT sớm bắt đầu từ ngày 15/03/`)* | `609d547a-db22-41cd-a449-4724dacec5d2` | `01/DA-DHCNGTVT-2025` | `Điều 2`, tr.`2` | "Điều 2. Các phương thức xét tuyển chính năm 2025 - Phương thức 1 (PT1): Xét tuyển thẳng và ưu tiên xét tuyển theo Quy chế tuyển sinh hiện hành của Bộ Giáo dục v..." | **SUPPORTED** |
| Thủ tục xin nghỉ học có phép ngắn hạn của sinh viên UTT được thực *(Phát biểu: `3 ngày`)* | `NULL` | `542/TB-CTHSSV-2024` | `Mục 1`, tr.`1` | *(Không có `doan_id` liên kết trong `hoi_dap_nguon`)* | **UNSUPPORTED** (`doan_id=NULL`) |

## 2. CÁC CA `PASS` CŨ BỊ ĐÁNH GIÁ LẠI (FALSE PASSES TRONG `FULL-QA-REGRESSION-AFTER.json`)

Phát hiện **4** Q&A (`STT`: 17, 59, 63, 102) từng đạt `PASS` do có `ma_doan` và khớp từ khóa, nhưng khi đối chiếu toàn văn thì đoạn nguồn chỉ hỗ trợ một phần nội dung trả lời (`Phân loại B`, `a_ov < 0.35`):

| STT | Câu hỏi | `ma_doan` | Số hiệu & Trang | Độ phủ / Lý do đánh giá lại | Kết luận mới |
|---:|---|---|---|---|---|
| 17 | Chế độ bồi dưỡng tiêu chuẩn chức danh nghề nghiệp và lý luận chín | `9191020e-5d26-493c-9f6f-058bf4de5089` | `2104/QC-ĐHCNGTVT-TCCB` tr.`1` | Đoạn nguồn chỉ hỗ trợ một phần (a_ov=0.34) | **`NEEDS_REVIEW` / `PARTIAL`** |
| 59 | Thời gian nhận hồ sơ xét tuyển sớm bằng phương thức học bạ THPT n | `609d547a-db22-41cd-a449-4724dacec5d2` | `01/DA-DHCNGTVT-2025` tr.`2` | Đoạn nguồn chỉ hỗ trợ một phần (a_ov=0.27) | **`NEEDS_REVIEW` / `PARTIAL`** |
| 63 | Giảng viên hướng dẫn đề tài NCKH sinh viên đạt giải cấp Bộ hoặc c | `3119fbcb-b341-4111-8b44-2aa242adb7a5` | `3789/QĐ-ĐHCNGTVT` tr.`1` | Đoạn nguồn chỉ hỗ trợ một phần (a_ov=0.35) | **`NEEDS_REVIEW` / `PARTIAL`** |
| 102 | Thí sinh trúng tuyển cần chuẩn bị những hồ sơ gì khi đến trường l | `e3fed36d-a841-42f7-8b0c-3c0b4250c343` | `01/DA-DHCNGTVT-2025` tr.`1` | Đoạn nguồn chỉ hỗ trợ một phần (a_ov=0.28) | **`NEEDS_REVIEW` / `PARTIAL`** |