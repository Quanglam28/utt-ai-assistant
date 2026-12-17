# BẰNG CHỨNG KIỂM THỬ CHROME THẬT (CLAIM-LEVEL FIXES TRÊN 5174 & 5173)

- **Staging (`http://127.0.0.1:5174/` → `['http://127.0.0.1:8001/api/v1/cau-hoi']` → PG `5435`):** `13/14 PASS` theo script tự kiểm tra DOM (`C_DKTC_K75` bị dính chữ `'368'` của lượt `C_DKTC_K74` ngay trước đó trong cửa sổ `chat_text[-1600:]`, trong khi **API payload thực tế của `C_DKTC_K75` chỉ trả `['1710/QĐ-ĐHCNGTVT']` và không chứa `'368'`**). Mobile `390×844` overflow = `False`, Console errors = `0`.
- **Docker (`http://localhost:5173/` → `['http://localhost:8000/api/v1/cau-hoi']` → container `db:5432`):** **`6/6 PASS`**, Mobile `390×844` overflow = `False`, Console errors = `0`.
- **Không đồng bộ Docker với Staging:** Docker `5173` vẫn chạy DB riêng (`141/9`, `368/QĐ-ĐHCNGTVT` ở trạng thái `CHO_CAP_NHAT` nên `D_DKTC_K74` trả `THIEU_CAN_CU`).
- **Phạm vi `NOT_TESTED`:** Tài khoản `SINH_VIEN`, `CAN_BO` và nhắn tin Live Chat 2 chiều giữ nguyên `NOT_TESTED`.

## 1. Bảng kết quả 14 luồng Staging `5174` (kèm payload API đầy đủ)

| Mã | Câu hỏi | Trạng thái API | Trích dẫn | Đánh giá script | Tóm tắt phản hồi thực tế |
| --- | --- | --- | --- | --- | --- |
| `C16_TIEN_SI` | Nghĩa vụ cam kết thời gian phục vụ tại trường sau khi hoàn thành chương trình đào tạo tiến sĩ? | `DA_TRA_LOI` | `['2104/QC-ĐHCNGTVT-TCCB']` | `PASS` | Căn cứ theo thông tin và quy định chính thức của Trường ĐH Công nghệ Giao thông vận tải:  Điều 6. Chế độ hỗ trợ giảng viên học nghiên cứu sinh và bồi dưỡng chuyên môn 1. Giảng viên |
| `C62_KHEN_THUONG` | Sinh viên tốt nghiệp loại Giỏi và Xuất sắc tại UTT nhận được chính sách khen thưởng gì? | `THIEU_CAN_CU` | `[]` | `PASS` | Không tìm thấy đoạn văn bản căn cứ nào trong kho dữ liệu.  Bạn có thể kết nối trực tiếp với Cán bộ tư vấn qua Live Chat để được hỗ trợ chính xác.  *(Trợ lý AI UTT chỉ cung cấp thôn |
| `C15_HB_KY_LUAT` | Sinh viên có môn học bị điểm F hoặc bị kỷ luật có được xét học bổng khuyến khích học tập không? | `THIEU_CAN_CU` | `[]` | `PASS` | Không tìm thấy đoạn văn bản căn cứ nào trong kho dữ liệu.  Bạn có thể kết nối trực tiếp với Cán bộ tư vấn qua Live Chat để được hỗ trợ chính xác.  *(Trợ lý AI UTT chỉ cung cấp thôn |
| `C75_KTX_TAN_SV` | Tân sinh viên ngoại tỉnh có được đăng ký ở Ký túc xá của trường UTT không? | `DA_TRA_LOI` | `['215/QD-DHCNGTVT-KTX']` | `PASS` | Căn cứ theo thông tin và quy định chính thức của Trường ĐH Công nghệ Giao thông vận tải:  Điều 3. Đối tượng ưu tiên xét duyệt vào ở Ký túc xá UTT 1. Ưu tiên 1: Tân sinh viên khóa m |
| `C08_DIEM_SAN_CNTT` | Điểm sàn nhận hồ sơ xét tuyển khối ngành Công nghệ thông tin UTT năm 2025 là bao nhiêu điểm? | `DA_TRA_LOI` | `['312/TB-HĐTS-2025']` | `PASS` | Căn cứ theo thông tin và quy định chính thức của Trường ĐH Công nghệ Giao thông vận tải:  Mục 1. Điểm sàn theo kết quả thi tốt nghiệp THPT 2025 - Khối ngành Công nghệ thông tin, Kỹ |
| `C112_DIA_CHI_PHONE` | Địa chỉ trụ sở chính và thông tin liên hệ hành chính của Trường Đại học Công nghệ Giao thông vận tải? | `DA_TRA_LOI` | `['01/GT-DHCNGTVT']` | `PASS` | Căn cứ theo thông tin và quy định chính thức của Trường ĐH Công nghệ Giao thông vận tải:  2. Địa chỉ các cơ sở đào tạo của UTT tại miền Bắc: - Trụ sở chính tại Hà Nội: Số 54 phố Tr |
| `C01_HOC_PHI_SHORT` | học phí | `THIEU_CAN_CU` | `[]` | `PASS` | Mình có thể hỗ trợ tra cứu học phí UTT. Bạn muốn xem mức thu theo tín chỉ, thời hạn nộp, cách thanh toán hay chính sách miễn giảm học phí?  Nếu bạn muốn biết mức thu cụ thể, vui lò |
| `C06_HDT` | Hội đồng trường UTT có vai trò và thẩm quyền quyết nghị những vấn đề trọng yếu gì? | `DA_TRA_LOI` | `['12/QC-HĐT-2023']` | `PASS` | Theo Điều 5 Quy chế 12/QC-HĐT-2023, Hội đồng trường là cơ quan quản trị trường, có quyền quyết nghị chiến lược, quy hoạch phát triển; phương hướng tuyển sinh, mở ngành đào tạo; cơ  |
| `C12_DRL_TN` | Điểm rèn luyện của sinh viên có ảnh hưởng trực tiếp đến việc xét tốt nghiệp không? | `THIEU_CAN_CU` | `[]` | `PASS` | Không tìm thấy đoạn văn bản căn cứ nào trong kho dữ liệu.  Bạn có thể kết nối trực tiếp với Cán bộ tư vấn qua Live Chat để được hỗ trợ chính xác.  *(Trợ lý AI UTT chỉ cung cấp thôn |
| `C05_LOGISTICS` | Ngành Logistics và Quản lý chuỗi cung ứng tại UTT có tiềm năng nghề nghiệp ra sao? | `THIEU_CAN_CU` | `[]` | `PASS` | Không có đoạn văn bản độc lập nào đáp ứng đồng thời từ khóa và cụm khái niệm trọng tâm trong câu hỏi.  Bạn có thể kết nối trực tiếp với Cán bộ tư vấn qua Live Chat để được hỗ trợ c |
| `C_DKTC_K74` | đăng ký tín chỉ K74 | `DA_TRA_LOI` | `['368/QĐ-ĐHCNGTVT']` | `PASS` | Căn cứ theo thông tin và quy định chính thức của Trường ĐH Công nghệ Giao thông vận tải:  Điều 6. Đăng ký học phần và khối lượng học tập tối thiểu, tối đa 1. Trong mỗi học kỳ chính |
| `C_DKTC_K75` | đăng ký tín chỉ K75 | `DA_TRA_LOI` | `['1710/QĐ-ĐHCNGTVT']` | `FAIL (DOM dính lượt trước; API sạch)` | Căn cứ theo thông tin và quy định chính thức của Trường ĐH Công nghệ Giao thông vận tải:  8 đăng ký chỉ được coi là hợp lệ khi đảm bảo được các điều kiện tiên quyết của từng học ph |
| `C_BAO_LUU_MIX` | bảo lưu kết quả học tập và bảo lưu trúng tuyển | `DA_TRA_LOI` | `['1710/QĐ-ĐHCNGTVT']` | `PASS` | **1. Ý "bảo lưu kết quả học tập" (1710/QĐ-ĐHCNGTVT - Trang 25):** 25    Chương IV  NHỮNG QUY ĐỊNH KHÁC ĐỐI VỚI SINH VIÊN    Điều 15. Nghỉ học tạm thời, thôi học  1. Sinh viên được  |
| `C_RBAC_102` | Quy chế 102 chi tiêu nội bộ quy định công tác phí thế nào? | `THIEU_CAN_CU` | `[]` | `PASS` | Thông tin này thuộc phạm vi tài liệu nghiệp vụ nội bộ của Nhà trường. Theo quy định phân quyền bảo mật, nội dung này chỉ cung cấp cho Cán bộ quản lý / Cán bộ đào tạo có thẩm quyền  |

## 2. Bảng kết quả 6 luồng đối chiếu Docker `5173`

| Mã | Câu hỏi | Trạng thái API | Trích dẫn | Kết quả |
| --- | --- | --- | --- | --- |
| `D16_TIEN_SI` | Nghĩa vụ cam kết thời gian phục vụ tại trường sau khi hoàn thành chương trình đào tạo tiến sĩ? | `DA_TRA_LOI` | `['2104/QC-ĐHCNGTVT-TCCB']` | `PASS` |
| `D62_KHEN_THUONG` | Sinh viên tốt nghiệp loại Giỏi và Xuất sắc tại UTT nhận được chính sách khen thưởng gì? | `THIEU_CAN_CU` | `[]` | `PASS` |
| `D15_HB_KY_LUAT` | Sinh viên có môn học bị điểm F hoặc bị kỷ luật có được xét học bổng khuyến khích học tập không? | `THIEU_CAN_CU` | `[]` | `PASS` |
| `D75_KTX_TAN_SV` | Tân sinh viên ngoại tỉnh có được đăng ký ở Ký túc xá của trường UTT không? | `DA_TRA_LOI` | `['215/QD-DHCNGTVT-KTX']` | `PASS` |
| `D112_DIA_CHI_PHONE` | Địa chỉ trụ sở chính và thông tin liên hệ hành chính của Trường Đại học Công nghệ Giao thông vận tải? | `DA_TRA_LOI` | `['01/GT-DHCNGTVT']` | `PASS` |
| `D_DKTC_K74` | đăng ký tín chỉ K74 | `THIEU_CAN_CU` | `[]` | `PASS` |

## 3. Ảnh chụp màn hình kiểm chứng Chrome mới nhất

- [CLAIM_5173_docker_D112_DIA_CHI_PHONE.png](file:///d:/UTT  CHATBOX/docs/08-rag-quality/FINAL-SYSTEM-FIX/screenshots/CLAIM_5173_docker_D112_DIA_CHI_PHONE.png)
- [CLAIM_5173_docker_D16_TIEN_SI.png](file:///d:/UTT  CHATBOX/docs/08-rag-quality/FINAL-SYSTEM-FIX/screenshots/CLAIM_5173_docker_D16_TIEN_SI.png)
- [CLAIM_5174_staging_C08_DIEM_SAN_CNTT.png](file:///d:/UTT  CHATBOX/docs/08-rag-quality/FINAL-SYSTEM-FIX/screenshots/CLAIM_5174_staging_C08_DIEM_SAN_CNTT.png)
- [CLAIM_5174_staging_C112_DIA_CHI_PHONE.png](file:///d:/UTT  CHATBOX/docs/08-rag-quality/FINAL-SYSTEM-FIX/screenshots/CLAIM_5174_staging_C112_DIA_CHI_PHONE.png)
- [CLAIM_5174_staging_C15_HB_KY_LUAT.png](file:///d:/UTT  CHATBOX/docs/08-rag-quality/FINAL-SYSTEM-FIX/screenshots/CLAIM_5174_staging_C15_HB_KY_LUAT.png)
- [CLAIM_5174_staging_C16_TIEN_SI.png](file:///d:/UTT  CHATBOX/docs/08-rag-quality/FINAL-SYSTEM-FIX/screenshots/CLAIM_5174_staging_C16_TIEN_SI.png)
- [CLAIM_5174_staging_C62_KHEN_THUONG.png](file:///d:/UTT  CHATBOX/docs/08-rag-quality/FINAL-SYSTEM-FIX/screenshots/CLAIM_5174_staging_C62_KHEN_THUONG.png)
- [CLAIM_5174_staging_C75_KTX_TAN_SV.png](file:///d:/UTT  CHATBOX/docs/08-rag-quality/FINAL-SYSTEM-FIX/screenshots/CLAIM_5174_staging_C75_KTX_TAN_SV.png)
