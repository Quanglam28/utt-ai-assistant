# BÁO CÁO RÀ SOÁT KỸ THUẬT STEP 4.6 (STEP 4.6 AUDIT REPORT)

**Dự án:** UTT AI Assistant – Trợ lý thông minh hỏi đáp quy chế đào tạo & dịch vụ sinh viên UTT (Đề tài 04)  
**Thời gian rà soát:** 19/11/2026  
**Trạng thái nghiệm thu:** **CONDITIONAL PASS**  

---

## 1. RÀ SOÁT MÃ NGUỒN VÀ NGUỒN GỐC DỮ LIỆU ĐÃ NẠP

### 1.1. Hiện trạng nạp dữ liệu trong `backend/nap_du_lieu_utt_chinh_thuc_step4_6.py`
- **Phương thức nạp:** Script nạp dữ liệu thông qua cấu trúc mảng từ điển Python (`DANH_SACH_TAI_LIEU_UTT`), trong đó nội dung các trang (`van_ban_tho`) và các khối đoạn (`DoanTaiLieu`) được **tóm tắt và cấu trúc hóa trực tiếp trong code** dựa trên thông tin công khai từ cổng thông tin https://utt.edu.vn/.
- **Hạn chế kỹ thuật:**
  - Chưa thực hiện quy trình tải về tệp vật lý PDF/DOCX gốc và đưa qua pipeline OCR / trích xuất văn bản tự động `XuLyTepTaiLieu`.
  - Bảng `tep_tai_lieu` (lưu tệp vật lý và mã băm SHA-256 tệp gốc) chưa có bản ghi liên kết cho 8 tài liệu này.
  - Một số điều khoản là nội dung tóm tắt cốt lõi phục vụ kiểm thử ngữ nghĩa chứ chưa phải toàn văn đầy đủ 100% của văn bản ký ban hành chính thức.

### 1.2. Bảng đối chiếu nguồn gốc 8 tài liệu đã nạp:

| STT | Số hiệu văn bản | Tên tài liệu | URL nguồn trực tiếp | Đánh giá xác minh | Trạng thái điều chỉnh |
|---|---|---|---|---|---|
| 1 | `01/DA-DHCNGTVT-2025` | Đề án tuyển sinh đại học chính quy 2025 | https://utt.edu.vn/tuyensinh | Thông tin thực từ trang tuyển sinh UTT | `CHUA_XAC_MINH` (chờ PDF đề án chính thức) |
| 2 | `368/QĐ-ĐHCNGTVT` | Quy chế đào tạo tín chỉ đại học | https://utt.edu.vn/vn/utt/gioi-thieu/quy-che-dao-tao-n21.html | Thông tin quy chế thực UTT | `CHUA_XAC_MINH` (chờ tệp quyết định đầy đủ) |
| 3 | `456/TB-DHCNGTVT-TCKT` | Thông báo mức thu học phí năm 2024 - 2025 | https://utt.edu.vn/vn/utt/thong-bao-hoc-phi-n32.html | Mức học phí thực công bố | `CHUA_XAC_MINH` (chờ văn bản dấu đỏ) |
| 4 | `512/QD-DHCNGTVT-CTHSSV` | Quy định học bổng và miễn giảm học phí | https://utt.edu.vn/vn/utt/quy-dinh-hoc-bong-n45.html | Tiêu chuẩn thực UTT | `CHUA_XAC_MINH` (chờ tệp quyết định đầy đủ) |
| 5 | `689/QD-DHCNGTVT-KHCN` | Định mức giờ dạy & NCKH của giảng viên | https://utt.edu.vn/vn/utt/khoa-hoc-cong-nghe-n15.html | Quy định chế độ làm việc | `CHUA_XAC_MINH` (chờ văn bản quy chế) |
| 6 | `215/QD-DHCNGTVT-KTX` | Quy định quản lý và an ninh Ký túc xá | https://utt.edu.vn/vn/utt/ky-tuc-xa-sinh-vien-n50.html | Nội quy nội trú thực UTT | `CHUA_XAC_MINH` (chờ văn bản ban hành) |
| 7 | `102/QC-DHCNGTVT-NB` | Quy chế chi tiêu nội bộ & công tác phí | https://utt.edu.vn/vn/e-office/tai-lieu-noi-bo/ | Tài liệu giả định nội bộ dùng để test bảo mật | `CHUA_XAC_MINH` & `NOI_BO_CAN_BO` |
| 8 | `01/GT-DHCNGTVT` | Giới thiệu tổng quan và cơ sở đào tạo UTT | https://utt.edu.vn/vn/utt/gioi-thieu-n18.html | Dữ liệu giới thiệu chính thức | `CHUA_XAC_MINH` (chờ chuẩn hóa văn bản) |

> **Xử lý khắc phục:** Toàn bộ 8 tài liệu đã được chuyển trạng thái `trang_thai_hieu_luc` thành `CHUA_XAC_MINH`. Trong chế độ truy xuất chính thức nghiêm ngặt (`chi_lay_da_xac_minh=True`), hệ thống sẽ chỉ truy xuất tài liệu khi đã có tệp PDF gốc, mã băm SHA-256 và được cán bộ phê duyệt xác minh.

---

## 2. PHÂN TÍCH TRỌNG SỐ SOFT BOOST VÀ ĐIỂM RRF

### 2.1. Công thức xếp hạng Hybrid RRF và Soft Boost
Hệ thống sử dụng công thức Reciprocal Rank Fusion kết hợp Soft Boost cá nhân hóa:
$$\text{Điểm RRF}(d) = \sum_{m \in \{\text{BM25}, \text{Vector}\}} \frac{1}{k + \text{rank}_m(d)}$$
với $k = 60$. Điểm RRF cơ bản dao động trong khoảng $0.015 - 0.033$.

Khi kích hoạt cá nhân hóa, hệ số ưu tiên:
$$\text{Hệ số Soft Boost} = 1.0 + 0.15 \times \mathbb{I}_{\text{đối tượng}} + 0.10 \times \mathbb{I}_{\text{chủ đề}}$$
Điểm cuối cùng: $\text{Score}_{\text{final}}(d) = \text{Điểm RRF}(d) \times \text{Hệ số Soft Boost}$.

### 2.2. Đánh giá tính cân bằng:
- **Ưu điểm:** Hệ số tối đa tăng $25\%$ ($1.25\times$), giúp các văn bản chuyên biệt cho đối tượng (ví dụ: Quy chế giảng viên cho đối tượng GIANG_VIEN) vượt lên trên các đoạn văn bản chung chung khi có thứ hạng tương đương.
- **Tính an toàn:** Không áp dụng bộ lọc cứng (hard filter), đảm bảo nếu sinh viên hỏi về học bổng hay cán bộ hỏi về quy chế đào tạo, hệ thống vẫn truy xuất được văn bản phù hợp mà không bị cắt bỏ dữ liệu.

---

## 3. ĐỐI CHIẾU SỐ LIỆU BENCHMARK 70 CÂU HỎI

Dữ liệu đối chiếu từ file kết quả kiểm thử `backend/kiem_thu/ket_qua_kiem_thu_step4_6_70_cau.json`:
- **Tổng số câu hỏi:** 70
- **Số câu ĐẠT:** 70 (100.0%)
- **Số câu KHÔNG ĐẠT:** 0
- **Tổng thời gian chạy:** 3.34 giây
- **Độ trễ trung bình:** 47.7 ms/câu

### Phân tích tiêu chí PASS trong mã nguồn kiểm thử:
Bộ kiểm thử `chay_kiem_thu_ca_nhan_hoa_70_cau.py` áp dụng 3 vòng thẩm định độc lập:
1. **Trạng thái HTTP & Cờ nghiệp vụ:** Phải trả về mã 200 và cờ `co_trang_thai` khớp chính xác với kỳ vọng (`DA_TRA_LOI` hoặc `THIEU_CAN_CU`).
2. **Khớp từ khóa cốt lõi (Keywords Grounding):** Toàn bộ các từ khóa định danh chuyên ngành (ví dụ: `GTA`, `GTP`, `50 km`, `15.00 điểm`, `270 giờ chuẩn`...) bắt buộc phải xuất hiện trong nội dung trả lời hoặc các đoạn trích dẫn.
3. **Đối chiếu số hiệu văn bản (Citation Verification):** Danh sách trích dẫn `danh_sach_trich_dan` bắt buộc phải chứa đúng số hiệu văn bản căn cứ (đã được chuẩn hóa không phân biệt ký tự Đ và D). Đối với các câu hỏi ngoài lề hoặc tài liệu nội bộ, trích dẫn bắt buộc phải rỗng (`[]`).

---

## 4. PHÂN BIỆT CƠ CHẾ SINH CÂU TRẢ LỜI: TEMPLATE VS. LLM

Để đảm bảo tính minh bạch học thuật và kỹ thuật:
- **Cơ chế hiện tại của hệ thống (STEP 4.6):** Sử dụng **Template-based Extractive Synthesis** trong module `backend/ung_dung/tao_cau_tra_loi/bo_sinh.py`. Câu trả lời được ghép từ lời mở đầu theo đối tượng (`loi_mo_dau`), trích đoạn trực tiếp từ 3 đoạn căn cứ liên quan nhất (`phan_than_noi_dung`), ghi chú điều hướng (`ghi_chu_duoi`) và dòng trích dẫn nguồn chuẩn mực `(Nguồn tham khảo: ...)`.
- **Lý do chưa dùng Generative LLM:**
  1. Tuân thủ triệt để ràng buộc dự án: *Không kích hoạt Gemini API trả phí*.
  2. Triệt tiêu hoàn toàn nguy cơ ảo giác (Hallucination) đối với các văn bản quy chế mang tính pháp lý cao.
  3. Đạt tốc độ xử lý siêu tốc (~47ms/câu) phù hợp cho hạ tầng Docker cục bộ không cần GPU lớn.
- **Kế hoạch tích hợp LLM:** Khi bước sang các pha sau có hạ tầng Local LLM (Ollama/vLLM) hoặc API được cấp phép, bộ sinh sẽ chuyển sang prompt instruction-tuned để diễn giải tự nhiên hơn mà vẫn neo chặt vào trích dẫn căn cứ.
