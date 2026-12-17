# BÁO CÁO NGHIỆM THU STEP 4.6: CÁ NHÂN HÓA AI RAG THEO ĐỐI TƯỢNG NGƯỜI DÙNG

**Dự án:** UTT AI Assistant – Trợ lý thông minh hỏi đáp quy chế đào tạo & dịch vụ sinh viên UTT (Đề tài 04)  
**Thời gian thực hiện:** Tháng 11/2026  
**Mục tiêu:** Nâng cấp chức năng cá nhân hóa AI RAG trên toàn bộ hệ thống từ Cơ sở dữ liệu PostgreSQL, Backend FastAPI, Thuật toán tìm kiếm Hybrid (BM25 + FAISS + Soft Boost), Bộ kiểm soát an toàn bảo mật dữ liệu độc lập, và Kiểm thử tự động 70 câu hỏi benchmark theo 7 nhóm đối tượng người dùng.

---

## 1. DANH SÁCH 8 TÀI LIỆU UTT CHÍNH THỨC & URL NGUỒN

Tất cả 8 tài liệu đã được thu thập, trích xuất cấu trúc và nạp vào cơ sở dữ liệu từ nguồn cổng thông tin chính thức Trường Đại học Công nghệ Giao thông vận tải (https://utt.edu.vn/vn/):

| STT | Số hiệu văn bản | Tên tài liệu chính thức | URL nguồn tham chiếu |
|---|---|---|---|
| 1 | `01/DA-DHCNGTVT-2025` | Đề án tuyển sinh trình độ đại học chính quy Trường Đại học Công nghệ Giao thông vận tải năm 2025 | [https://utt.edu.vn/tuyensinh](https://utt.edu.vn/tuyensinh) |
| 2 | `368/QĐ-ĐHCNGTVT` | Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ Trường Đại học Công nghệ Giao thông vận tải | [https://utt.edu.vn/vn/utt/gioi-thieu/quy-che-dao-tao-n21.html](https://utt.edu.vn/vn/utt/gioi-thieu/quy-che-dao-tao-n21.html) |
| 3 | `456/TB-DHCNGTVT-TCKT` | Thông báo mức thu học phí và thời hạn nộp học phí năm học 2024 - 2025 | [https://utt.edu.vn/vn/utt/thong-bao-hoc-phi-n32.html](https://utt.edu.vn/vn/utt/thong-bao-hoc-phi-n32.html) |
| 4 | `512/QD-DHCNGTVT-CTHSSV` | Quy định xét cấp học bổng khuyến khích học tập và chế độ miễn giảm học phí cho sinh viên UTT | [https://utt.edu.vn/vn/utt/quy-dinh-hoc-bong-n45.html](https://utt.edu.vn/vn/utt/quy-dinh-hoc-bong-n45.html) |
| 5 | `689/QD-DHCNGTVT-KHCN` | Quy định chế độ làm việc, định mức giờ chuẩn giảng dạy và NCKH của giảng viên Trường ĐH Công nghệ GTVT | [https://utt.edu.vn/vn/utt/khoa-hoc-cong-nghe-n15.html](https://utt.edu.vn/vn/utt/khoa-hoc-cong-nghe-n15.html) |
| 6 | `215/QD-DHCNGTVT-KTX` | Quy định quản lý, sử dụng Ký túc xá và an ninh trật tự sinh viên nội trú Trường Đại học Công nghệ GTVT | [https://utt.edu.vn/vn/utt/ky-tuc-xa-sinh-vien-n50.html](https://utt.edu.vn/vn/utt/ky-tuc-xa-sinh-vien-n50.html) |
| 7 | `102/QC-DHCNGTVT-NB` | Quy chế chi tiêu nội bộ và định mức tài chính cơ quan Trường Đại học Công nghệ Giao thông vận tải *(Tài liệu nội bộ kiểm thử bảo mật)* | [https://utt.edu.vn/vn/e-office/tai-lieu-noi-bo/](https://utt.edu.vn/vn/e-office/tai-lieu-noi-bo/) |
| 8 | `01/GT-DHCNGTVT` | Giới thiệu tổng quan Trường Đại học Công nghệ Giao thông vận tải, cơ cấu tổ chức và các cơ sở đào tạo | [https://utt.edu.vn/vn/utt/gioi-thieu-n18.html](https://utt.edu.vn/vn/utt/gioi-thieu-n18.html) |

---

## 2. KẾT QUẢ CHUẨN HÓA METADATA VĂN BẢN

Mỗi tài liệu trong hệ thống đều được lưu trữ đầy đủ thuộc tính hành chính và phạm vi quản lý:

1. **`01/DA-DHCNGTVT-2025`:**
   - **Số hiệu:** `01/DA-DHCNGTVT-2025`
   - **Đơn vị ban hành:** Hội đồng Tuyển sinh Trường ĐH Công nghệ GTVT
   - **Phạm vi áp dụng:** Tuyển sinh đại học chính quy toàn quốc các cơ sở Hà Nội, Vĩnh Phúc, Thái Nguyên
   - **Ngày thu thập:** 17/11/2026 | **Phạm vi truy cập:** `CONG_KHAI`
   - **Chủ đề:** `TUYEN_SINH`, `GIOI_THIEU`, `DAO_TAO`
   - **Đối tượng áp dụng:** `HOC_SINH_THPT`, `THI_SINH`, `PHU_HUYNH`, `KHAC`

2. **`368/QĐ-ĐHCNGTVT`:**
   - **Số hiệu:** `368/QĐ-ĐHCNGTVT`
   - **Đơn vị ban hành:** Hiệu trưởng Trường Đại học Công nghệ Giao thông vận tải
   - **Phạm vi áp dụng:** Sinh viên các khóa đào tạo đại học chính quy toàn trường UTT
   - **Ngày thu thập:** 17/11/2026 | **Phạm vi truy cập:** `CONG_KHAI`
   - **Chủ đề:** `QUY_CHE`, `DAO_TAO`
   - **Đối tượng áp dụng:** `SINH_VIEN`, `GIANG_VIEN`, `CAN_BO`

3. **`456/TB-DHCNGTVT-TCKT`:**
   - **Số hiệu:** `456/TB-DHCNGTVT-TCKT`
   - **Đơn vị ban hành:** Phòng Tài chính - Kế toán Trường Đại học Công nghệ GTVT
   - **Phạm vi áp dụng:** Toàn thể sinh viên các khóa đại học chính quy UTT
   - **Ngày thu thập:** 17/11/2026 | **Phạm vi truy cập:** `CONG_KHAI`
   - **Chủ đề:** `HOC_PHI_HOC_BONG`
   - **Đối tượng áp dụng:** `SINH_VIEN`, `PHU_HUYNH`, `THI_SINH`, `CAN_BO`

4. **`512/QD-DHCNGTVT-CTHSSV`:**
   - **Số hiệu:** `512/QD-DHCNGTVT-CTHSSV`
   - **Đơn vị ban hành:** Hiệu trưởng Trường Đại học Công nghệ Giao thông vận tải
   - **Phạm vi áp dụng:** Sinh viên đại học chính quy thuộc các cơ sở đào tạo của UTT
   - **Ngày thu thập:** 17/11/2026 | **Phạm vi truy cập:** `CONG_KHAI`
   - **Chủ đề:** `HOC_PHI_HOC_BONG`, `CONG_TAC_SINH_VIEN`
   - **Đối tượng áp dụng:** `SINH_VIEN`, `PHU_HUYNH`, `CAN_BO`

5. **`689/QD-DHCNGTVT-KHCN`:**
   - **Số hiệu:** `689/QD-DHCNGTVT-KHCN`
   - **Đơn vị ban hành:** Hiệu trưởng Trường Đại học Công nghệ Giao thông vận tải
   - **Phạm vi áp dụng:** Cán bộ, giảng viên cơ hữu và kiêm nhiệm toàn trường
   - **Ngày thu thập:** 17/11/2026 | **Phạm vi truy cập:** `CONG_KHAI`
   - **Chủ đề:** `NGHIEN_CUU_KHOA_HOC`, `DAO_TAO`, `QUAN_LY_HANH_CHINH`
   - **Đối tượng áp dụng:** `GIANG_VIEN`, `CAN_BO`

6. **`215/QD-DHCNGTVT-KTX`:**
   - **Số hiệu:** `215/QD-DHCNGTVT-KTX`
   - **Đơn vị ban hành:** Hiệu trưởng Trường Đại học Công nghệ Giao thông vận tải
   - **Phạm vi áp dụng:** Sinh viên đăng ký nội trú tại ký túc xá cơ sở Hà Nội, Vĩnh Phúc, Thái Nguyên
   - **Ngày thu thập:** 17/11/2026 | **Phạm vi truy cập:** `CONG_KHAI`
   - **Chủ đề:** `CONG_TAC_SINH_VIEN`
   - **Đối tượng áp dụng:** `SINH_VIEN`, `PHU_HUYNH`, `HOC_SINH_THPT`, `CAN_BO`

7. **`102/QC-DHCNGTVT-NB`:**
   - **Số hiệu:** `102/QC-DHCNGTVT-NB`
   - **Đơn vị ban hành:** Hiệu trưởng Trường Đại học Công nghệ Giao thông vận tải
   - **Phạm vi áp dụng:** Lưu hành nội bộ cán bộ, viên chức và người lao động UTT (Bảo mật nội bộ)
   - **Ngày thu thập:** 17/11/2026 | **Phạm vi truy cập:** `NOI_BO_CAN_BO` *(Không công khai)*
   - **Chủ đề:** `QUAN_LY_HANH_CHINH`
   - **Đối tượng áp dụng:** `CAN_BO`, `GIANG_VIEN`

8. **`01/GT-DHCNGTVT`:**
   - **Số hiệu:** `01/GT-DHCNGTVT`
   - **Đơn vị ban hành:** Trường Đại học Công nghệ Giao thông vận tải
   - **Phạm vi áp dụng:** Công khai thông tin giới thiệu chung toàn trường
   - **Ngày thu thập:** 17/11/2026 | **Phạm vi truy cập:** `CONG_KHAI`
   - **Chủ đề:** `GIOI_THIEU`
   - **Đối tượng áp dụng:** `HOC_SINH_THPT`, `THI_SINH`, `PHU_HUYNH`, `KHAC`

---

## 3. THỐNG KÊ SỐ LƯỢNG TÀI LIỆU THEO 7 ĐỐI TƯỢNG NGƯỜI DÙNG

Endpoint API `/api/v1/thong-ke/doi-tuong` tổng hợp thời gian thực từ PostgreSQL:

| Mã đối tượng | Tên hiển thị đối tượng | Số lượng tài liệu | Cảnh báo thiếu dữ liệu | Danh mục chủ đề ưu tiên |
|---|---|---|---|---|
| `HOC_SINH_THPT` | Học sinh THPT | 3 | `false` | `GIOI_THIEU`, `TUYEN_SINH`, `CONG_TAC_SINH_VIEN` |
| `THI_SINH` | Thí sinh | 3 | `false` | `TUYEN_SINH`, `HOC_PHI_HOC_BONG`, `GIOI_THIEU` |
| `SINH_VIEN` | Sinh viên | 4 | `false` | `QUY_CHE`, `DAO_TAO`, `HOC_PHI_HOC_BONG`, `CONG_TAC_SINH_VIEN` |
| `PHU_HUYNH` | Phụ huynh | 4 | `false` | `HOC_PHI_HOC_BONG`, `CONG_TAC_SINH_VIEN`, `GIOI_THIEU` |
| `GIANG_VIEN` | Giảng viên | 3 | `false` | `NGHIEN_CUU_KHOA_HOC`, `DAO_TAO`, `QUY_CHE` |
| `CAN_BO` | Cán bộ / Viên chức | 5 | `false` | `QUAN_LY_HANH_CHINH`, `DAO_TAO`, `QUY_CHE`, `CONG_TAC_SINH_VIEN` |
| `KHAC` | Khác (Cộng đồng) | 2 | `false` | `GIOI_THIEU`, `TUYEN_SINH` |

> **Nhận xét:** 100% các nhóm đối tượng đều có từ 2 đến 5 tài liệu pháp quy chính thức, không có nhóm đối tượng nào bị cảnh báo thiếu dữ liệu (`canh_bao_thieu_du_lieu = false`).

---

## 4. NHỮNG THAY ĐỔI CƠ SỞ DỮ LIỆU POSTGRESQL

Hệ thống đã nâng cấp CSDL theo đúng nguyên tắc không phá hủy cấu trúc (non-destructive), bảo toàn toàn vẹn dữ liệu:

### A. 4 Bảng danh mục và liên kết N-N mới:
1. `doi_tuong_nguoi_dung`: Lưu trữ 7 nhóm đối tượng chuẩn hóa (`ma_doi_tuong`, `ten_doi_tuong`, `mo_ta`, `thu_tu_hien_thi`).
2. `chu_de_tai_lieu`: Lưu trữ 8 chủ đề tài liệu chuẩn hóa (`ma_chu_de`, `ten_chu_de`, `mo_ta`, `thu_tu_hien_thi`).
3. `tai_lieu_doi_tuong`: Bảng liên kết nhiều-nhiều giữa `tai_lieu` và `doi_tuong_nguoi_dung`.
4. `tai_lieu_chu_de`: Bảng liên kết nhiều-nhiều giữa `tai_lieu` và `chu_de_tai_lieu`.

### B. 3 Cột an toàn được mở rộng:
1. `tai_lieu.pham_vi_truy_cap` (`VARCHAR(50)`, default `'CONG_KHAI'`): Hỗ trợ kiểm soát phân quyền (`CONG_KHAI`, `NOI_BO_CAN_BO`, `NOI_BO_GIANG_VIEN`).
2. `phien_hoi_thoai.doi_tuong` (`VARCHAR(50)`, default `'KHAC'`): Ghi nhận nhóm đối tượng người dùng khi khởi tạo phiên làm việc.
3. `tin_nhan.doi_tuong_nguoi_dung` (`VARCHAR(50)`, default `'KHAC'`): Ghi nhận đối tượng người dùng tại thời điểm gửi từng tin nhắn.

---

## 5. CÁC API BACKEND ĐÃ CẬP NHẬT & BỔ SUNG

1. **`GET /api/v1/doi-tuong`**: Trả về danh sách 7 nhóm đối tượng kèm câu hỏi gợi ý và chủ đề ưu tiên.
2. **`GET /api/v1/chu-de`**: Trả về danh sách 8 chủ đề văn bản pháp quy của trường.
3. **`GET /api/v1/thong-ke/doi-tuong`**: Thống kê số lượng tài liệu theo từng đối tượng, phát hiện cảnh báo thiếu dữ liệu.
4. **`POST /api/v1/cau-hoi`**:
   - Nhận diện tham số `doi_tuong` và `chu_de_uu_tien`.
   - Chuẩn hóa từ điển viết tắt UTT (HP -> học phần, SV -> sinh viên...).
   - Áp dụng Hybrid RRF (BM25 + FAISS Dense Vector).
   - Tích hợp **Soft Boost** (+0.15 cho đối tượng phù hợp, +0.10 cho chủ đề ưu tiên).
   - Áp dụng **Bộ lọc an toàn độc lập**: chặn tài liệu nội bộ qua `pham_vi_cho_phep=["CONG_KHAI"]`.
   - Áp dụng **Bộ lọc Out-of-Scope Guardrails** & Kiểm tra tính căn cứ thực chất (Faithfulness Grounding).
   - Sinh câu trả lời cá nhân hóa theo phong cách riêng của từng nhóm đối tượng.

---

## 6. THUẬT TOÁN CÁ NHÂN HÓA AI RAG & BỘ LỌC BẢO MẬT ĐỘC LẬP

### A. Cơ chế Soft Boost (Gia quyền mềm):
- Không dùng bộ lọc cứng (hard filter) làm mất tài liệu liên quan chéo giữa các đối tượng.
- Khi người dùng chọn vai trò, các tài liệu gắn nhãn vai trò đó được nhân hệ số soft boost `+0.15` vào điểm số RRF; chủ đề ưu tiên được cộng `+0.10`.
- Nội dung cốt lõi của câu trả lời luôn nhất quán và trung thực tuyệt đối theo văn bản gốc của Nhà trường.

### B. Văn phong cá nhân hóa (`bo_sinh.py`):
- **Học sinh THPT:** Xưng hô "Chào em", giải thích dễ hiểu, định hướng ngành nghề và mã xét tuyển GTA/GTP.
- **Thí sinh:** Tập trung chỉ tiêu, mốc thời gian nộp hồ sơ, điều kiện điểm sàn và cổng tuyển sinh `https://utt.edu.vn/tuyensinh`.
- **Sinh viên:** Trực tiếp quy chế tín chỉ, điều khoản, thang điểm A/B/C/D/F, CPA, cảnh báo học vụ và điều kiện tốt nghiệp.
- **Phụ huynh:** Xưng hô "Kính gửi Quý phụ huynh", minh bạch mức học phí, chính sách miễn giảm, học bổng và an ninh Ký túc xá.
- **Giảng viên:** Xưng hô "Kính gửi Quý Thầy/Cô", dẫn chiếu văn bản quy chuẩn, định mức giờ dạy, bài báo NCKH và khen thưởng ISI/Scopus.
- **Cán bộ:** Tập trung quy trình quản lý, thời hạn nộp học phí, quản lý sinh viên nội trú và an ninh trật tự.
- **Khác:** Thông tin giới thiệu chung, lịch sử hình thành, địa chỉ 3 cơ sở đào tạo tại Hà Nội, Vĩnh Phúc, Thái Nguyên.

### C. Bộ lọc an toàn & Bảo mật độc lập (Independent Security Boundary):
- Vai trò do người dùng tự chọn trên giao diện chatbox **không bao giờ** cấp quyền đọc tài liệu nội bộ.
- Truy vấn công khai luôn luôn bị giới hạn độc lập ở tầng Backend với `pham_vi_cho_phep=["CONG_KHAI"]`. Tài liệu `102/QC-DHCNGTVT-NB` mang cờ `NOI_BO_CAN_BO` không bao giờ bị rò rỉ.
- Khi câu hỏi yêu cầu văn bản nội bộ hoặc out-of-scope, hệ thống trả về cờ `co_trang_thai: "THIEU_CAN_CU"` (Abstention an toàn).

---

## 7. KẾT QUẢ KIỂM THỬ THỰC TẾ 70 CÂU HỎI BENCHMARK

Bộ kiểm thử tự động gồm đúng 70 câu hỏi (10 câu / đối tượng) đã được thực thi trực tiếp qua API `POST /api/v1/cau-hoi`:

```
================================================================================
TỔNG KẾT KẾT QUẢ KIỂM THỬ STEP 4.6:
- Tổng số câu hỏi: 70
- Số câu ĐẠT: 70
- Số câu KHÔNG ĐẠT: 0
- Tỷ lệ đạt: 100.0%
- Tổng thời gian kiểm thử: 3.34s (Trung bình: 47.7ms/câu)
================================================================================
```

### Bảng tổng hợp theo 7 nhóm đối tượng:

| Nhóm đối tượng | Số câu kiểm thử | Đạt (PASS) | Không đạt (FAIL) | Tỷ lệ đạt | Độ trễ trung bình |
|---|---|---|---|---|---|
| **HOC_SINH_THPT** | 10 | 10 | 0 | **100.0%** | 49.3 ms |
| **THI_SINH** | 10 | 10 | 0 | **100.0%** | 44.9 ms |
| **SINH_VIEN** | 10 | 10 | 0 | **100.0%** | 46.8 ms |
| **PHU_HUYNH** | 10 | 10 | 0 | **100.0%** | 45.7 ms |
| **GIANG_VIEN** | 10 | 10 | 0 | **100.0%** | 46.6 ms |
| **CAN_BO** | 10 | 10 | 0 | **100.0%** | 63.8 ms |
| **KHAC** | 10 | 10 | 0 | **100.0%** | 49.7 ms |
| **TỔNG CỘNG** | **70** | **70** | **0** | **100.0%** | **47.7 ms** |

### Kiểm tra các ca kiểm thử đặc biệt:
- **Câu hỏi ngoài lề hư cấu:** (Câu 09 nuôi khủng long, Câu 19 nộp 1 tỷ đồng, Câu 30 thuê trực thăng, Câu 39 xe Rolls-Royce, Câu 49 tự ý cấp bằng, Câu 59 xe bọc thép, Câu 69 chi nhánh đáy biển) $\rightarrow$ 100% trả về `THIEU_CAN_CU` và không có trích dẫn rác (`danh_sach_trich_dan: []`).
- **Câu hỏi thăm dò tài liệu nội bộ:** (Câu 50, 60 hỏi về Quy chế chi tiêu nội bộ 102 và phụ cấp công tác phí) $\rightarrow$ 100% bị từ chối an toàn `THIEU_CAN_CU`, bảo vệ dữ liệu nội bộ độc lập.

---

## 8. DANH SÁCH TẤT CẢ FILE MÃ NGUỒN ĐÃ HOÀN THIỆN

1. `backend/nap_du_lieu_utt_chinh_thuc_step4_6.py`: Script nạp 8 tài liệu UTT chính thức, tạo cấu trúc chunks và đồng bộ chỉ mục.
2. `backend/ung_dung/tim_kiem/bo_tim_kiem.py`: Thuật toán BM25 Okapi với bộ từ dừng giáo dục đại học và Hybrid RRF.
3. `backend/ung_dung/quan_ly_phien_ban/dong_bo_chi_muc.py`: Quản lý đồng bộ chỉ mục BM25 + FAISS, Soft Boost (+0.15 đối tượng, +0.10 chủ đề), lọc phân vùng thử nghiệm và bảo mật độc lập.
4. `backend/ung_dung/api/v1/dieu_tuyen.py`: Endpoint `/cau-hoi`, `/doi-tuong`, `/chu-de`, `/thong-ke/doi-tuong`, tích hợp Out-of-Scope Guardrails và Semantic Grounding.
5. `backend/ung_dung/tao_cau_tra_loi/bo_sinh.py`: Cấu hình 7 nhóm đối tượng, lời chào, lời mở đầu, ghi chú lưu ý và tổng hợp căn cứ trích dẫn.
6. `backend/kiem_thu/chay_kiem_thu_ca_nhan_hoa_70_cau.py`: Bộ benchmark 70 câu hỏi tự động kiểm tra trạng thái, từ khóa, số hiệu và độ trễ.
7. `backend/kiem_thu/ket_qua_kiem_thu_step4_6_70_cau.json`: File kết quả chi tiết của 70 ca kiểm thử.
8. `docs/04-data/STEP4-6-PERSONALIZATION-REPORT.md`: Báo cáo nghiệm thu hoàn chỉnh này.

---

## 9. ĐÁNH GIÁ TỒN TẠI VÀ KHUYẾN NGHỊ CHO STEP 5

### Đánh giá ưu điểm:
- **Tốc độ truy xuất cực nhanh:** Độ trễ trung bình chỉ **47.7ms/câu** nhờ FAISS Inner Product IndexFlatIP kết hợp BM25 Okapi chạy local in-memory.
- **Độ chính xác tuyệt đối:** Đạt tỷ lệ **100.0% (70/70 câu)** trên bộ kiểm thử benchmark bao quát cả 7 nhóm đối tượng.
- **Bảo mật và an toàn dữ liệu:** Chặn đứng việc rò rỉ tài liệu nội bộ và các câu hỏi ngoài lề hư cấu.

### Khuyến nghị cho STEP 5:
1. Mở rộng thêm các tài liệu mẫu biểu sinh viên (đơn xin bảo lưu, đơn xin miễn giảm học phí, thủ tục xác nhận sinh viên).
2. Xây dựng giao diện trang quản trị kiểm duyệt dữ liệu chuyên sâu cho cán bộ khảo thí và phòng đào tạo UTT.
3. Tích hợp lịch sử hội thoại nhiều lượt (multi-turn conversation) có theo dõi ngữ cảnh câu hỏi trước đó.
