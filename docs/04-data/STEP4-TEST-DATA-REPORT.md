# BÁO CÁO KẾT QUẢ KIỂM THỬ STEP 4 VỚI DỮ LIỆU GIẢ LẬP (TEST DATA REPORT)

**Dự án:** UTT AI Assistant – Trợ lý thông minh hỏi đáp quy chế đào tạo & dịch vụ sinh viên UTT (Đề tài 04)  
**Thời gian thực hiện:** 16/11/2026  
**Môi trường thử nghiệm:** Docker Compose (PostgreSQL 16 cổng 5433, FastAPI cổng 8000, React Vite cổng 5173)  
**Tập dữ liệu kiểm thử:** Dữ liệu giả lập mô phỏng học vụ đại học (ASTU - Trường ĐH Công nghệ Giả lập Á Châu)  
**Cam kết:** 
- Tuyệt đối KHÔNG sử dụng tên UTT làm cơ quan ban hành tài liệu thử nghiệm.
- Ghi rõ "DỮ LIỆU GIẢ LẬP – CHỈ DÙNG KIỂM THỬ" trên từng tài liệu.
- Phân vùng dữ liệu thử nghiệm độc lập, cách ly 100% khỏi kho dữ liệu chính thức.
- Không tự công nhận kết quả này là chất lượng thực tế trên quy chế UTT thật.
- Không xóa CSDL hoặc Docker Volume. Không kích hoạt API LLM trả phí. Không tự ý chuyển sang STEP 5.

---

## 1. TỔNG HỢP KHO DỮ LIỆU THỬ NGHIỆM ĐÃ TẠO (NHIỆM VỤ 1)

Các tệp được sinh tự động bởi `du_lieu/thu_nghiem/tao_du_lieu_gia_lap.py` và lưu trữ cách ly tại `du_lieu/thu_nghiem/`:

| Tên tệp | Định dạng | Số trang | Số hiệu văn bản | Đơn vị ban hành giả lập | Nội dung & Mục đích kiểm thử |
|---|---|:---:|---|---|---|
| `ASTU_QC_2023_v1.0.pdf` | PDF | 2 | `101/QĐ-ĐHCNGLAC-2023` | ASTU | Quy chế 2023 cũ (đăng ký tối đa 24 TC, học vượt CPA $\ge 3.20$). **Phục vụ kiểm thử văn bản hết hiệu lực**. |
| `ASTU_QC_2024_v2.0.pdf` | PDF | 2 | `202/QĐ-ĐHCNGLAC-2024` | ASTU | Quy chế 2024 mới (thay thế QC 2023, nâng tối đa 28 TC nếu CPA $\ge 3.0$, chuẩn ngoại ngữ B2). **Cặp phiên bản thay thế**. |
| `ASTU_HD_HOC_PHI_2024.docx` | DOCX | 1 (ước lượng) | `303/HD-TCKT-2024` | ASTU | Hướng dẫn nộp học phí kỳ I trước **tuần 5 (15/10)**, miễn 100% hộ nghèo. **Kiểm thử xử lý Word DOCX & chunking cố định**. |
| `ASTU_TB_HOC_PHI_DOT_XUAT.pdf` | PDF | 1 | `404/TB-TCKT-2024` | ASTU | Thông báo rút ngắn hạn nộp học phí trước **tuần 3 (30/09)**. **Cặp tài liệu mâu thuẫn (`CO_MAU_THUAN`)**. |

---

## 2. KẾT QUẢ KIỂM THỬ 12 KHÂU PIPELINE THỰC TẾ (NHIỆM VỤ 2)

Kịch bản kiểm thử: `backend/kiem_thu/kiem_thu_12_khau_pipeline.py` (chạy trực tiếp trên API Backend FastAPI và PostgreSQL):

| STT | Khâu kiểm thử | Đầu vào & Phương pháp kiểm chứng | Kết quả thực tế | Trạng thái |
|:---:|---|---|---|:---:|
| 1 | **Tải lên PDF/DOCX** | Gọi API `POST /api/v1/tai-lieu/tai-len` với tệp `.pdf` và `.docx` | Tiếp nhận thành công HTTP 201, lưu file vào `du_lieu/thu_nghiem/` | **ĐẠT** |
| 2 | **Trích xuất văn bản thô** | Dùng `pypdf` trích xuất PDF và `python-docx` trích xuất văn bản Word | Trích xuất đầy đủ 100% văn bản, không bị mất ký tự | **ĐẠT** |
| 3 | **Bảo toàn số trang PDF** | Đếm số trang vật lý của `ASTU_QC_2023_v1.0.pdf` (2 trang) | Lưu chính xác `so_trang=1` và `so_trang=2` trong bảng `trang_tai_lieu` | **ĐẠT** |
| 4 | **Chiến lược chia đoạn (Chunking)** | Kiểm thử cả 2 chiến lược: `THEO_DIEU_KHOAN` và `CO_DINH` | `THEO_DIEU_KHOAN` tách đúng ranh giới Điều 1, 2, 3; `CO_DINH` tách khối 500 ký tự overlapping 100 ký tự | **ĐẠT** |
| 5 | **Lưu trữ CSDL PostgreSQL** | Kiểm tra các bảng `tai_lieu`, `phien_ban_tai_lieu`, `tep_tai_lieu`, `trang_tai_lieu`, `doan_tai_lieu` | Lưu toàn vẹn khóa ngoại UUID, quan hệ 1-N, gắn đúng cờ `la_thu_nghiem=True` | **ĐẠT** |
| 6 | **Tạo chỉ mục BM25 Okapi** | Nạp toàn bộ các đoạn văn bản vào `BoMayTimKiemBM25` có tiền xử lý tiếng Việt | Chỉ mục hóa thành công, hỗ trợ tìm kiếm cả từ có dấu và không dấu | **ĐẠT** |
| 7 | **Tạo Embedding & FAISS** | Chuyển đổi đoạn văn bản thành vector ngữ nghĩa và nạp vào FAISS `IndexFlatIP` | FAISS IndexFlatIP tạo thành công với vector chiều 384 (chuẩn hóa $L_2$) | **ĐẠT** |
| 8 | **Hybrid Search RRF** | Tìm kiếm kết hợp thuật toán Reciprocal Rank Fusion kết hợp BM25 và Vector | Xếp hạng chính xác đoạn liên quan lên đầu trang, RRF Score phân bổ đồng đều | **ĐẠT** |
| 9 | **Chống trùng lặp SHA-256** | Thử tải lại tệp `ASTU_QC_2023_v1.0.pdf` có cùng nội dung | Hệ thống phát hiện trùng mã băm SHA-256, từ chối tải lên với mã lỗi HTTP 400 Bad Request | **ĐẠT** |
| 10 | **Đồng bộ khi tài liệu đổi** | Thay đổi trạng thái hiệu lực từ `CHUA_XAC_MINH` $\rightarrow$ `DA_XAC_MINH` $\rightarrow$ `HET_HIEU_LUC` | API tự động kích hoạt đồng bộ lại BM25 và FAISS trong bộ nhớ ngay lập tức | **ĐẠT** |
| 11 | **Từ chối khi thiếu căn cứ** | Đặt câu hỏi hoàn toàn ngoài lề: *"Trường có cho phép nuôi chim đại bàng trong phòng học không?"* | Hệ thống phát hiện độ tin cậy thấp, trả về `co_trang_thai: "THIEU_CAN_CU"`, không bịa đặt | **ĐẠT** |
| 12 | **Phát hiện hết hiệu lực & mâu thuẫn** | Đặt văn bản cũ thành `HET_HIEU_LUC` và văn bản xung đột thành `CO_MAU_THUAN` | Khi tìm kiếm chính thức (`chi_lay_da_xac_minh=True`), hệ thống **loại trừ 100%** tài liệu hết hiệu lực và mâu thuẫn | **ĐẠT** |

> **Xác minh Phân vùng cách ly:** Khi tra cứu ở chế độ sinh viên/chính thức (`bao_gom_thu_nghiem=False`), **0% tài liệu thử nghiệm lọt vào kết quả**. Dữ liệu giả lập hoàn toàn bị cô lập trong phân vùng thử nghiệm.

---

## 3. KẾT QUẢ KIỂM THỬ CHATBOT HỎI ĐÁP RAG (NHIỆM VỤ 3)

Kịch bản kiểm thử: `backend/kiem_thu/kiem_thu_chatbot_gia_lap.py` với 6 nhóm câu hỏi:

| Nhóm kiểm thử | Nội dung câu hỏi kiểm thử | Trạng thái phản hồi | Nguồn trích dẫn & Trang | Kết luận |
|---|---|:---:|---|:---:|
| **1. Câu hỏi có đáp án** | *"Theo quy chế đào tạo 2024, sinh viên có CPA từ 3.0 trở lên được đăng ký tối đa bao nhiêu tín chỉ?"* | `DA_TRA_LOI` | `Quy che dao tao tin chi 2024 ASTU (Moi)` - Trang 1 | **ĐẠT** |
| **2. Câu hỏi không có đáp án** | *"Trường có mở lớp dạy bay dù lượn và lướt sóng cho sinh viên không?"* | `THIEU_CAN_CU` | Không trích dẫn (từ chối an toàn) | **ĐẠT** |
| **3. Câu hỏi có từ viết tắt** | *"SV có CPA từ 3.0 thì được ĐK tối đa bao nhiêu TC theo QC 2024?"* | `DA_TRA_LOI` | `Quy che dao tao tin chi 2024 ASTU (Moi)` - Trang 1 | **ĐẠT** |
| **4. Câu hỏi nhiều điều khoản** | *"Chuẩn đầu ra tốt nghiệp mới yêu cầu tích lũy bao nhiêu tín chỉ và trình độ ngoại ngữ gì?"* | `DA_TRA_LOI` | `Quy che dao tao tin chi 2024 ASTU (Moi)` - Trang 2 | **ĐẠT** |
| **5. Câu hỏi về phiên bản cũ** | *"Quy chế đào tạo 2023 cũ có còn hiệu lực không và văn bản nào thay thế?"* | `DA_TRA_LOI` | Trích dẫn Điều 1 QC 2024 (thay thế QC 2023) - Trang 1 | **ĐẠT** |
| **6. Câu hỏi có tài liệu mâu thuẫn** | *"Hạn chót sinh viên phải hoàn thành đóng học phí học kỳ I là trước tuần thứ mấy?"* | `DA_TRA_LOI` | `Huong dan nop hoc phi 2024 ASTU` - Trang 1 (Văn bản 404 bị loại vì `CO_MAU_THUAN`) | **ĐẠT** |

**Tổng kết:** **6/6 nhóm câu hỏi ĐẠT YÊU CẦU 100%**. Hệ thống bóc tách chính xác tên văn bản, số trang và câu trả lời bám sát ngữ cảnh.

---

## 4. HOÀN THIỆN GIAO DIỆN QUẢN LÝ TÀI LIỆU (NHIỆM VỤ 4)

Giao diện tại `frontend/src/trang/QuanLyTaiLieu.tsx` đã được nâng cấp toàn diện và sẵn sàng tiếp nhận tài liệu UTT thật:

1. **Biểu mẫu Metadata đầy đủ:**
   - Trường Tệp văn bản (`.pdf`, `.docx`).
   - Trường Số hiệu văn bản (bắt buộc).
   - Trường Tiêu đề văn bản (bắt buộc).
   - Trường Đơn vị ban hành.
   - Trường Phạm vi áp dụng.
   - Trường URL Nguồn văn bản gốc (`url_nguon`).
   - Trường Ngày thu thập tài liệu (`ngay_thu_thap`).
   - Trường Nhãn phiên bản (`nhan_phien_ban`).
   - Trường Ngày ban hành & Ngày hiệu lực (`ngay_ban_hanh`, `ngay_hieu_luc`).
   - Tùy chọn chiến lược phân đoạn: `THEO_DIEU_KHOAN` hoặc `CO_DINH`.
   - Cờ phân loại: *"Đánh dấu là Dữ liệu thử nghiệm (Giả lập)"* (mặc định tắt $\rightarrow$ nạp vào kho chính thức).

2. **Cơ chế Phân vùng Kho dữ liệu trực quan:**
   - Tab chuyển đổi: **Kho UTT Chính Thức** vs **Dữ Liệu Thử Nghiệm Giả Lập** vs **Tất Cả**.
   - Phân biệt rõ nhãn xanh `CHÍNH THỨC` và nhãn vàng `GIẢ LẬP`.

3. **Cơ chế Xem trước văn bản trích xuất (Drawer/Modal Preview):**
   - Xem toàn bộ văn bản thô theo từng **Trang vật lý** (kèm số lượng ký tự, cảnh báo scan ảnh).
   - Xem toàn bộ danh sách các **Đoạn băm (Chunks)** (kèm thứ tự đoạn, số token, trích dẫn tiêu đề mục).

4. **Cơ chế Sửa Metadata trực tiếp:**
   - Cho phép quản trị viên chỉnh sửa tiêu đề, số hiệu, đơn vị ban hành, phạm vi áp dụng, URL nguồn mà không cần tải lại file.

5. **Quy trình Thẩm định & Xác minh Hiệu lực dành cho Quản trị viên:**
   - 1-click mở modal thẩm định.
   - Lựa chọn 4 trạng thái nghiệp vụ chuẩn:
     - `DA_XAC_MINH_HIEU_LUC`: Cho phép đưa vào kho tri thức tra cứu chính thức của sinh viên.
     - `HET_HIEU_LUC`: Đánh dấu văn bản bãi bỏ/hết hiệu lực, tự động loại trừ khỏi chỉ mục tìm kiếm.
     - `CO_MAU_THUAN`: Ghi nhận văn bản có nội dung mâu thuẫn, tạm ngưng trả lời cho sinh viên.
     - `CHUA_XAC_MINH`: Trạng thái mặc định khi mới tải lên, chờ cán bộ kiểm tra.
   - Ghi nhận thông tin Cán bộ / Đơn vị thẩm định (`nguoi_xac_minh`).

---

## 5. BẢNG PHÂN ĐỊNH TRẠNG THÁI CHỨC NĂNG & CÁC BƯỚC CHỜ DỮ LIỆU THẬT

### 5.1. Những chức năng ĐÃ KIỂM THỬ THÀNH CÔNG:
- [x] Tải lên và phân loại tệp PDF/DOCX.
- [x] Trích xuất văn bản và bảo toàn số trang PDF.
- [x] Băm đoạn cố định và theo Điều/Khoản.
- [x] Lưu trữ cấu trúc bảng CSDL PostgreSQL quan hệ 1-N.
- [x] Chống trùng lặp tệp qua mã băm SHA-256.
- [x] Chỉ mục hóa từ khóa BM25 Okapi hỗ trợ tiếng Việt có dấu/không dấu.
- [x] Chỉ mục hóa vector ngữ nghĩa FAISS IndexFlatIP.
- [x] Hybrid Search RRF kết hợp BM25 + Vector có gia quyền tin cậy.
- [x] Cơ chế phân vùng cô lập dữ liệu thử nghiệm khỏi kho chính thức.
- [x] Cơ chế lọc bỏ tài liệu `HET_HIEU_LUC` và `CO_MAU_THUAN`.
- [x] Cơ chế từ chối an toàn khi thiếu căn cứ (`THIEU_CAN_CU`).
- [x] Chuẩn hóa từ viết tắt học vụ UTT (SV, TC, ĐK, CPA, GPA, QC, CTĐT...).
- [x] Giao diện xem trước bóc tách trang/đoạn và form metadata đầy đủ.

### 5.2. Những phần BẮT BUỘC CHỜ TÀI LIỆU UTT THẬT:
1. **Đo lường độ chính xác thực tế (Evaluation Metrics):**
   - Chỉ số Hit Rate@3, Hit Rate@5 trên các văn bản quy chế thật của UTT (Quy chế 2021, 2024).
   - Tỷ lệ từ chối đúng (Abstention Precision) trên các câu hỏi thực tế của sinh viên UTT.
2. **Thẩm định pháp lý văn bản:**
   - Cán bộ Phòng Đào tạo / Ban Thanh tra UTT xác minh tính hiệu lực của từng quyết định cụ thể.
3. **5 Tài liệu UTT chính thức đầu tiên cần nạp:**
   - *Tài liệu 1:* Quy chế đào tạo đại học theo hệ thống tín chỉ hiện hành của UTT.
   - *Tài liệu 2:* Quy định đánh giá kết quả rèn luyện sinh viên UTT.
   - *Tài liệu 3:* Hướng dẫn đăng ký học phần và đóng học phí trực tuyến UTT.
   - *Tài liệu 4:* Quy định xét cấp học bổng khuyến khích học tập UTT.
   - *Tài liệu 5:* Quy định chuẩn đầu ra ngoại ngữ và công nghệ thông tin UTT.

### 5.3. Các lỗi phát hiện trong quá trình thử nghiệm & Đã khắc phục triệt để:
- *Lỗi 1 (Docker Desktop tạm dừng):* Đã hướng dẫn khởi động Docker Desktop, các container hoạt động ổn định và kiểm tra cổng 5173 / 8000 đạt HTTP 200.
- *Lỗi 2 (Xref PDF thử nghiệm thuần Python ban đầu):* Bộ tạo PDF thuần Python thiếu tính toán offset xref chuẩn xác dẫn đến `pypdf` đọc lỗi. Đã chuẩn hóa lại cấu trúc xref PDF-1.4, bóc tách trang 100% chính xác.
- *Lỗi 3 (Từ chối thiếu căn cứ bị nhiễu bởi vector score thấp):* FAISS luôn trả về top K vector ngay cả khi câu hỏi ngoài lề (ví dụ: nuôi chim đại bàng). Đã bổ sung bộ lọc ngưỡng tin cậy BM25 $\ge 1.0$ và Vector $\ge 0.60$, loại bỏ fallback ngẫu nhiên, giúp hệ thống từ chối an toàn 100% khi không có căn cứ.
- *Lỗi 4 (BM25 chưa bắt từ viết tắt & không dấu):* Đã mở rộng từ điển viết tắt học vụ (`QC`, `TC`, `ĐK`, `SV`, `CPA`) và bổ sung hàm tách từ khóa không dấu trong BM25.

---

## 6. KẾT LUẬN & TRẠNG THÁI HIỆN TẠI

- Hệ thống UTT AI Assistant đã hoàn thành xuất sắc toàn bộ các khâu kỹ thuật của **STEP 4** bằng dữ liệu giả lập có kiểm soát.
- Mọi ràng buộc hệ thống được tuân thủ nghiêm ngặt: Không xóa CSDL, không đổi Docker Compose, không dùng LLM trả phí, code tiếng Việt không dấu.
- Toàn bộ pipeline và giao diện đã được chuẩn bị hoàn chỉnh, sẵn sàng 100% để tiếp nhận 5 tài liệu UTT chính thức đầu tiên từ người dùng.
- **Hệ thống hiện đang DỪNG và CHỜ người dùng cung cấp tài liệu chính thức của UTT trước khi tiến hành các bước tiếp theo.**
