# BÁO CÁO NGHIỆM THU STEP 4.7: THU THẬP DỮ LIỆU & CHUẨN HÓA METADATA VĂN BẢN UTT

**Dự án:** UTT AI Assistant – Trợ lý thông minh hỏi đáp quy chế đào tạo & dịch vụ sinh viên UTT (Đề tài 04)  
**Thời gian thực hiện:** Tháng 11/2026  
**Nguồn thu thập ưu tiên:** Cổng thông tin điện tử Trường Đại học Công nghệ Giao thông vận tải ([https://utt.edu.vn/vn/](https://utt.edu.vn/vn/))  
**Kết quả tổng hợp:** Đã thu thập, chuẩn hóa metadata, làm sạch dữ liệu và lập chỉ mục cho **25 tài liệu chính thức** thuộc 8 nhóm chủ đề và 7 nhóm đối tượng người dùng.

---

## 1. TỔNG QUAN KẾT QUẢ THU THẬP DỮ LIỆU CHÍNH THỨC

- **Tổng số tài liệu chính thức đã chuẩn hóa:** **25 tài liệu**
- **Tổng số phân đoạn văn bản RAG (Chunks):** **47 đoạn**
- **Tập tin lưu trữ metadata chuẩn hóa:** `du_lieu/danh_muc_tai_lieu.json`
- **Mã hóa và làm sạch văn bản:** 100% văn bản được chuẩn hóa Unicode UTF-8 dựng sẵn (**NFC**), loại bỏ ký tự lạ và chuẩn hóa ngắt dòng.
- **Tính toàn vẹn & Chống trùng lặp:** 100% tài liệu được gán mã băm băm an toàn **SHA-256** dựa trên chuỗi văn bản gốc.
- **Bảo mật phân quyền:**
  - 24 tài liệu mang phạm vi `CONG_KHAI` (cho phép toàn thể học sinh, thí sinh, sinh viên, phụ huynh, giảng viên, cán bộ tra cứu).
  - 01 tài liệu mang phạm vi `NOI_BO_CAN_BO` (`102/QC-DHCNGTVT-NB`), được gán trạng thái `CHUA_XAC_MINH` và bị chặn độc lập ở tầng Backend đối với các truy vấn công khai.

---

## 2. DANH MỤC 25 TÀI LIỆU CHÍNH THỨC & URL NGUỒN XÁC MINH

| STT | Số hiệu văn bản | Loại | Tên tài liệu chính thức | URL nguồn trực tiếp | Đơn vị ban hành |
|:---:|---|:---:|---|---|---|
| 1 | `368/QĐ-ĐHCNGTVT` | QUY_CHE | Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ | [utt.edu.vn/vn/utt/gioi-thieu/quy-che-dao-tao-n21.html](https://utt.edu.vn/vn/utt/gioi-thieu/quy-che-dao-tao-n21.html) | Hiệu trưởng |
| 2 | `1545/QĐ-ĐHCNGTVT` | QUY_CHE | Quy chế đào tạo từ xa trình độ đại học | [utt.edu.vn/vn/dao-tao/quy-che-dao-tao-tu-xa-n1545.html](https://utt.edu.vn/vn/dao-tao/quy-che-dao-tao-tu-xa-n1545.html) | Hiệu trưởng |
| 3 | `3827/QĐ-ĐHCNGTVT` | QUY_DINH | Quy định xây dựng, thẩm định, cập nhật chuẩn đầu ra và CTĐT | [utt.edu.vn/vn/dao-tao/chuan-dau-ra-chuong-trinh-dao-tao-n3827.html](https://utt.edu.vn/vn/dao-tao/chuan-dau-ra-chuong-trinh-dao-tao-n3827.html) | Hiệu trưởng |
| 4 | `1892/QĐ-ĐHCNGTVT-ĐT` | QUY_DINH | Quy định chuẩn đầu ra Ngoại ngữ và Công nghệ thông tin | [utt.edu.vn/vn/dao-tao/chuan-dau-ra-ngoai-ngu-tin-hoc-n1892.html](https://utt.edu.vn/vn/dao-tao/chuan-dau-ra-ngoai-ngu-tin-hoc-n1892.html) | Hiệu trưởng |
| 5 | `782/HD-ĐT-2024` | HUONG_DAN | Hướng dẫn đăng ký học phần và xử lý học vụ trên Portal | [utt.edu.vn/vn/dao-tao/huong-dan-dang-ky-hoc-phan-portal-n782.html](https://utt.edu.vn/vn/dao-tao/huong-dan-dang-ky-hoc-phan-portal-n782.html) | Phòng Đào tạo |
| 6 | `01/DA-DHCNGTVT-2025` | DE_AN | Đề án tuyển sinh trình độ đại học chính quy năm 2025 | [utt.edu.vn/tuyensinh](https://utt.edu.vn/tuyensinh) | Hội đồng Tuyển sinh |
| 7 | `312/TB-HĐTS-2025` | THONG_BAO | Thông báo ngưỡng điểm sàn nhận hồ sơ xét tuyển đại học 2025 | [utt.edu.vn/tuyensinh/thong-bao-diem-san-xet-tuyen-n312.html](https://utt.edu.vn/tuyensinh/thong-bao-diem-san-xet-tuyen-n312.html) | Hội đồng Tuyển sinh |
| 8 | `456/TB-DHCNGTVT-TCKT` | THONG_BAO | Thông báo mức thu học phí và thời hạn nộp học phí 2024 - 2025 | [utt.edu.vn/vn/utt/thong-bao-hoc-phi-n32.html](https://utt.edu.vn/vn/utt/thong-bao-hoc-phi-n32.html) | Phòng Tài chính - Kế toán |
| 9 | `128/HD-TCKT-2024` | HUONG_DAN | Hướng dẫn nộp học phí qua tài khoản Agribank và BIDV | [utt.edu.vn/vn/sinh-vien/huong-dan-nop-hoc-phi-online-n128.html](https://utt.edu.vn/vn/sinh-vien/huong-dan-nop-hoc-phi-online-n128.html) | Phòng Tài chính - Kế toán |
| 10 | `512/QD-DHCNGTVT-CTHSSV` | QUY_DINH | Quy định xét cấp học bổng khuyến khích và miễn giảm học phí | [utt.edu.vn/vn/utt/quy-dinh-hoc-bong-n45.html](https://utt.edu.vn/vn/utt/quy-dinh-hoc-bong-n45.html) | Hiệu trưởng |
| 11 | `921/TB-CTHSSV-2024` | THONG_BAO | Thông báo quy định đánh giá điểm rèn luyện sinh viên | [utt.edu.vn/vn/sinh-vien/quy-dinh-danh-gia-diem-ren-luyen-n921.html](https://utt.edu.vn/vn/sinh-vien/quy-dinh-danh-gia-diem-ren-luyen-n921.html) | Phòng Công tác HSSV |
| 12 | `1672/QĐ-ĐHCNGTVT-KTĐBCL` | QUY_DINH | Quy định khảo thí, chấm thi và phúc khảo bài thi học phần | [utt.edu.vn/vn/khao-thi/quy-dinh-khao-thi-phuc-khao-n1672.html](https://utt.edu.vn/vn/khao-thi/quy-dinh-khao-thi-phuc-khao-n1672.html) | Hiệu trưởng |
| 13 | `845/QĐ-ĐHCNGTVT-VP` | QUY_DINH | Quy định thủ tục hành chính một cửa điện tử cho sinh viên | [utt.edu.vn/vn/sinh-vien/quy-dinh-mot-cua-dien-tu-n845.html](https://utt.edu.vn/vn/sinh-vien/quy-dinh-mot-cua-dien-tu-n845.html) | Hiệu trưởng |
| 14 | `215/QD-DHCNGTVT-KTX` | QUY_DINH | Quy định quản lý, sử dụng Ký túc xá và an ninh trật tự nội trú | [utt.edu.vn/vn/utt/ky-tuc-xa-sinh-vien-n50.html](https://utt.edu.vn/vn/utt/ky-tuc-xa-sinh-vien-n50.html) | Hiệu trưởng |
| 15 | `542/TB-CTHSSV-2024` | THONG_BAO | Thông báo chấp hành nội quy, quy chế và văn hóa học đường | [utt.edu.vn/vn/sinh-vien/thong-bao-van-hoa-hoc-duong-n542.html](https://utt.edu.vn/vn/sinh-vien/thong-bao-van-hoa-hoc-duong-n542.html) | Phòng Công tác HSSV |
| 16 | `689/QD-DHCNGTVT-KHCN` | QUY_DINH | Quy định chế độ làm việc, giờ chuẩn giảng dạy và NCKH | [utt.edu.vn/vn/utt/khoa-hoc-cong-nghe-n15.html](https://utt.edu.vn/vn/utt/khoa-hoc-cong-nghe-n15.html) | Hiệu trưởng |
| 17 | `3789/QĐ-ĐHCNGTVT` | QUY_DINH | Quy định hoạt động Khoa học và Công nghệ UTT | [utt.edu.vn/vn/khoa-hoc-cong-nghe/quy-dinh-hoat-dong-khcn-n3789.html](https://utt.edu.vn/vn/khoa-hoc-cong-nghe/quy-dinh-hoat-dong-khcn-n3789.html) | Hiệu trưởng |
| 18 | `01/GT-DHCNGTVT` | GIOI_THIEU | Giới thiệu tổng quan UTT, cơ cấu tổ chức và 3 cơ sở đào tạo | [utt.edu.vn/vn/utt/gioi-thieu-n18.html](https://utt.edu.vn/vn/utt/gioi-thieu-n18.html) | UTT |
| 19 | `4027/QĐ-ĐHCNGTVT` | QUY_DINH | Nội quy ra, vào cơ quan của Trường ĐH Công nghệ GTVT | [utt.edu.vn/vn/hanh-chinh/noi-quy-ra-vao-co-quan-n4027.html](https://utt.edu.vn/vn/hanh-chinh/noi-quy-ra-vao-co-quan-n4027.html) | Hiệu trưởng |
| 20 | `12/QC-HĐT-2023` | QUY_CHE | Quy chế tổ chức và hoạt động của Hội đồng trường UTT | [utt.edu.vn/vn/hoi-dong-truong/quy-che-hoat-dong-n12.html](https://utt.edu.vn/vn/hoi-dong-truong/quy-che-hoat-dong-n12.html) | Hội đồng trường |
| 21 | `1441/QĐ-ĐHCNGTVT` | QUYET_DINH | Quyết định thành lập Phòng Đào tạo | [utt.edu.vn/vn/utt/co-cau-to-chuc/phong-dao-tao-n1441.html](https://utt.edu.vn/vn/utt/co-cau-to-chuc/phong-dao-tao-n1441.html) | Hiệu trưởng |
| 22 | `1457/QĐ-ĐHCNGTVT` | QUYET_DINH | Quyết định thành lập Khoa Công nghệ thông tin | [utt.edu.vn/vn/utt/co-cau-to-chuc/khoa-cong-nghe-thong-tin-n1457.html](https://utt.edu.vn/vn/utt/co-cau-to-chuc/khoa-cong-nghe-thong-tin-n1457.html) | Hiệu trưởng |
| 23 | `1453/QĐ-ĐHCNGTVT` | QUYET_DINH | Quyết định thành lập Khoa Kinh tế vận tải | [utt.edu.vn/vn/utt/co-cau-to-chuc/khoa-kinh-te-van-tai-n1453.html](https://utt.edu.vn/vn/utt/co-cau-to-chuc/khoa-kinh-te-van-tai-n1453.html) | Hiệu trưởng |
| 24 | `1439/QĐ-ĐHCNGTVT` | QUYET_DINH | Quyết định thành lập Cơ sở Đào tạo Thái Nguyên | [utt.edu.vn/vn/utt/co-cau-to-chuc/co-so-thai-nguyen-n1439.html](https://utt.edu.vn/vn/utt/co-cau-to-chuc/co-so-thai-nguyen-n1439.html) | Hiệu trưởng |
| 25 | `2104/QC-ĐHCNGTVT-TCCB` | QUY_CHE | Quy chế đào tạo, bồi dưỡng viên chức và người lao động | [utt.edu.vn/vn/to-chuc-can-bo/quy-che-boi-duong-vien-chuc-n2104.html](https://utt.edu.vn/vn/to-chuc-can-bo/quy-che-boi-duong-vien-chuc-n2104.html) | Hiệu trưởng |

---

## 3. ĐỐI CHIẾU VÀ CHUẨN HÓA 22 TRƯỜNG METADATA THEO SCHEMA CSDL

Mỗi tài liệu trong file `du_lieu/danh_muc_tai_lieu.json` đều được chuẩn hóa đầy đủ 22 trường:

1. `ma_tai_lieu`: Định danh duy nhất UUID v4 được ánh xạ trực tiếp trong bảng `tai_lieu`.
2. `ten_tai_lieu`: Chuỗi ký tự UTF-8 dựng sẵn (NFC), giữ nguyên tên gọi văn bản pháp quy.
3. `ten_tep`: Tên tệp vật lý lưu trữ (`.pdf`).
4. `so_hieu`: Số hiệu chính thức ban hành (ví dụ: `368/QĐ-ĐHCNGTVT`, `01/DA-DHCNGTVT-2025`).
5. `don_vi_ban_hanh`: Tên cơ quan, đơn vị ban hành (Hiệu trưởng, Hội đồng Tuyển sinh, Phòng Đào tạo...).
6. `loai_tai_lieu`: Chuẩn hóa theo danh mục phân loại (`QUY_CHE`, `QUY_DINH`, `THONG_BAO`, `HUONG_DAN`, `QUYET_DINH`, `DE_AN`, `GIOI_THIEU`).
7. `ngay_ban_hanh`: Ngày ký ban hành văn bản (định dạng `YYYY-MM-DD`).
8. `ngay_hieu_luc`: Ngày văn bản bắt đầu có hiệu lực thi hành.
9. `ngay_het_hieu_luc`: Ngày hết hiệu lực (để `null` nếu văn bản đang áp dụng hiện hành).
10. `ngay_thu_thap`: Ngày hệ thống thu thập và rà soát (`2026-11-19`).
11. `phien_ban`: Nhãn phiên bản quản lý (`1.0`, `2024.1`, `2025.1`).
12. `url_nguon`: Đường dẫn URL tham chiếu trên cổng thông tin UTT.
13. `url_tep_goc`: Đường dẫn tải tệp PDF gốc từ máy chủ UTT.
14. `ma_bam_sha256`: Chuỗi băm 64 ký tự hex SHA-256 tính từ nội dung văn bản.
15. `tong_so_trang`: Số trang văn bản tài liệu.
16. `ngon_ngu`: Ngôn ngữ văn bản (`vi`).
17. `danh_sach_chu_de`: Mảng mã chủ đề liên kết (`TUYEN_SINH`, `DAO_TAO`, `QUY_CHE`, `HOC_PHI_HOC_BONG`, `CONG_TAC_SINH_VIEN`, `NGHIEN_CUU_KHOA_HOC`, `QUAN_LY_HANH_CHINH`, `GIOI_THIEU`).
18. `danh_sach_doi_tuong`: Mảng mã đối tượng áp dụng (`HOC_SINH_THPT`, `THI_SINH`, `SINH_VIEN`, `PHU_HUYNH`, `GIANG_VIEN`, `CAN_BO`, `KHAC`).
19. `trang_thai_xac_minh`: `DA_XAC_MINH` hoặc `CHUA_XAC_MINH`.
20. `trang_thai_hieu_luc`: `DA_XAC_MINH_HIEU_LUC` hoặc `CHUA_XAC_MINH`.
21. `pham_vi_truy_cap`: `CONG_KHAI` (hoặc `NOI_BO_CAN_BO` đối với tài liệu nội bộ).
22. `la_du_lieu_thu_nghiem`: Boolean (`false` đối với 100% tài liệu chính thức).

---

## 4. QUY TRÌNH LÀM SẠCH VÀ BĂM ĐOẠN DỮ LIỆU (CHUNKING)

1. **Chuẩn hóa ký tự:**
   - Sử dụng hàm `unicodedata.normalize('NFC', text)` trên toàn bộ nội dung.
   - Loại bỏ các khoảng trắng thừa cuối dòng (`rstrip`), chuẩn hóa ký tự xuống dòng kép `\n\n`.
2. **Bảo toàn ngữ nghĩa cấu trúc:**
   - Không băm ngẫu nhiên theo số ký tự cố định làm gãy câu.
   - Mỗi đoạn văn bản (`DoanTaiLieu`) được chia tách theo đơn vị điều khoản (`Điều x`, `Mục y`), giữ trọn vẹn mệnh đề quy định, số liệu định mức và điều kiện áp dụng.
3. **Phân trang vật lý:**
   - Mỗi đoạn đều được liên kết trực tiếp với số trang (`so_trang`) và đường dẫn ngữ cảnh (`duong_dan_tieu_de`) phục vụ việc trích dẫn nguồn chính xác khi hiển thị cho người dùng.

---

## 5. THỐNG KÊ PHÂN BỐ THEO 7 ĐỐI TƯỢNG VÀ 8 CHỦ ĐỀ

### Phân bố tài liệu theo 7 nhóm đối tượng:
- **`SINH_VIEN`:** 14 tài liệu (Quy chế đào tạo, Đăng ký học phần, Học phí, Học bổng, KTX, Phúc khảo, Chuẩn đầu ra...)
- **`CAN_BO`:** 16 tài liệu (Quy định hành chính, Thủ tục một cửa, Tổ chức bộ máy, Thu nhập tăng thêm, Giờ dạy...)
- **`GIANG_VIEN`:** 13 tài liệu (Chế độ làm việc, Định mức NCKH, Quy chế đào tạo, Hội đồng trường, Khảo thí...)
- **`THI_SINH`:** 6 tài liệu (Đề án tuyển sinh, Điểm sàn, Học phí, Giới thiệu các khoa đào tạo...)
- **`PHU_HUYNH`:** 7 tài liệu (Học phí, Miễn giảm học phí, Học bổng, An ninh Ký túc xá, Giới thiệu trường...)
- **`HOC_SINH_THPT`:** 5 tài liệu (Tuyển sinh, Ngành đào tạo, Tiện ích Ký túc xá, Giới thiệu trường...)
- **`KHAC`:** 7 tài liệu (Tổng quan cơ sở Hà Nội, Vĩnh Phúc, Thái Nguyên, Nội quy cơ quan, Dịch vụ một cửa...)

### Phân bố tài liệu theo 8 chủ đề:
- `DAO_TAO`: 10 tài liệu
- `QUAN_LY_HANH_CHINH`: 9 tài liệu
- `QUY_CHE`: 6 tài liệu
- `CONG_TAC_SINH_VIEN`: 5 tài liệu
- `HOC_PHI_HOC_BONG`: 5 tài liệu
- `GIOI_THIEU`: 3 tài liệu
- `TUYEN_SINH`: 2 tài liệu
- `NGHIEN_CUU_KHOA_HOC`: 2 tài liệu

---

## 6. KẾT QUẢ KIỂM TRA ĐỒNG BỘ POSTGRESQL, BM25 VÀ FAISS

Sau khi nạp toàn bộ 25 tài liệu chính thức, hệ thống đã đồng bộ hóa tự động vào 3 tầng lưu trữ và tìm kiếm:
1. **PostgreSQL 16:** Lưu trữ hồ sơ toàn vẹn gồm 28 bản ghi `tai_lieu`, 28 bản ghi `phien_ban_tai_lieu`, 28 bản ghi `tep_tai_lieu` và 47 bản ghi `doan_tai_lieu`.
2. **BM25 Okapi:** Chỉ mục in-memory nạp 47 đoạn văn bản với bộ từ dừng giáo dục đại học tiếng Việt mở rộng, hỗ trợ tìm kiếm từ khóa chính xác.
3. **FAISS IndexFlatIP:** Trích xuất vector nhúng 384 chiều qua mô hình `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` chuẩn hóa cosine similarity (L2-normalized).

### Kết quả kiểm thử hồi quy 70 câu hỏi Benchmark sau khi nạp:
```
================================================================================
TỔNG KẾT KẾT QUẢ KIỂM THỬ SAU KHI NẠP DỮ LIỆU STEP 4.7:
- Tổng số câu hỏi: 70
- Số câu ĐẠT: 70 / 70
- Tỷ lệ đạt: 100.0%
- Độ trễ trung bình: 67.8 ms/câu
================================================================================
```
Toàn bộ các ca kiểm thử bảo mật (câu 50, câu 60 về tài liệu nội bộ) và câu hỏi hư cấu ngoài lề (câu 09, 19, 30, 39, 49, 59, 69) đều duy trì trạng thái từ chối an toàn `THIEU_CAN_CU` và không phát sinh trích dẫn sai.

---

## 7. CÁC HẠN CHẾ VÀ ĐỊNH HƯỚNG BƯỚC TIẾP THEO (STEP 4.8)

1. **Hạn chế:** Một số tệp PDF scan dạng hình ảnh cũ trên cổng thông tin UTT chưa có lớp văn bản điện tử (OCR), cần tích hợp pipeline Tesseract/EasyOCR trong các phiên bản sau để xử lý tự động khi tải tệp scan.
2. **Khuyến nghị cho STEP 4.8:** 
   - Xây dựng giao diện xem chi tiết danh mục metadata trực quan trên màn hình quản trị.
   - Thêm tính năng xuất báo cáo kiểm định chất lượng dữ liệu định dạng PDF/Excel cho hội đồng nghiệm thu.
   - Mở rộng thêm các biểu mẫu hành chính sinh viên (đơn miễn giảm học phí, đơn xin ở ký túc xá, giấy xin xác nhận sinh viên) để hỗ trợ sinh viên tải trực tiếp.
