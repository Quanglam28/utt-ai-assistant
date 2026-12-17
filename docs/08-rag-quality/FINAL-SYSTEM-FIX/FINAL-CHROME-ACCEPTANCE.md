# BÁO CÁO NGHIỆM THU TRÌNH DUYỆT THẬT CHROME (STAGING 5174 & DOCKER 5173)

- **Trình duyệt kiểm thử:** `chrome` (Playwright Chromium/Chrome headless thật kết nối thẳng frontend đang chạy)
- **Staging (`http://127.0.0.1:5174/`):** Gọi API **`['http://127.0.0.1:8001/api/v1/cau-hoi']`** → DB PostgreSQL `5435` (`{'CHO_RA_SOAT': 35, 'CON_HIEU_LUC': 115}`, `71` chunks, `29` docs, `tep_tai_lieu=0`) → **`27/27 PASS`**, Console/Page errors = `0`, Mobile `390×844` overflow = `False`.
- **Docker (`http://localhost:5173/`):** Gọi API **`['http://localhost:8000/api/v1/cau-hoi']`** → DB container `db:5432` (`{'CHO_RA_SOAT': 9, 'CON_HIEU_LUC': 141}`, `107` chunks, `35` docs, `tep_tai_lieu=34` gồm dữ liệu file thử nghiệm) → **`8/8 PASS`**, Console/Page errors = `0`, Mobile `390×844` overflow = `False`.

## 1. Kiểm tra Live Chat, Phân quyền & Phạm vi `NOT_TESTED`

- **Luồng vào Live Chat trên UI:** Đã xác minh trên cả `5174` (`found=True, entry_opened=True`) và `5173` (`found=True, entry_opened=True`) — tạo ticket thành công và mở màn hình chờ cán bộ.
- **Phạm vi `NOT_TESTED` (khẳng định trung thực):**
  - **Nhắn tin Live Chat hai chiều** (Guest ↔ Cán bộ trực tuyến): **`NOT_TESTED`**.
  - **Đăng nhập & truy vấn theo vai trò `SINH_VIEN` (`sv_utt`) và `CAN_BO` (`canbo_utt`, `canbo_utt_2`)**: **`NOT_TESTED`** (kiểm tra read-only `POST /api/v1/xac-thuc/dang-nhap` bằng chuỗi kiểm thử trong `.env` đều trả `401 Unauthorized` trên `5435`).

## 2. Chi tiết 27 luồng Desktop trên Staging `http://127.0.0.1:5174`

| Mã | Câu hỏi | Trạng thái | Nguồn trích dẫn | Kết quả |
| --- | --- | --- | --- | --- |
| `E01_HOC_PHI_SHORT` | học phí | `THIEU_CAN_CU` | `[]` | `PASS` |
| `E02_Q5_LOGISTICS` | Ngành Logistics và Quản lý chuỗi cung ứng tại UTT có tiềm năng nghề nghiệp ra sao? | `THIEU_CAN_CU` | `[]` | `PASS` |
| `E03_Q6_HDT` | Hội đồng trường UTT có vai trò và thẩm quyền quyết nghị những vấn đề trọng yếu gì? | `DA_TRA_LOI` | `['12/QC-HĐT-2023']` | `PASS` |
| `E04_Q12_DRL_TN` | Điểm rèn luyện của sinh viên có ảnh hưởng trực tiếp đến việc xét tốt nghiệp không? | `THIEU_CAN_CU` | `[]` | `PASS` |
| `E05_Q112_DIACHI` | Địa chỉ trụ sở chính và thông tin liên hệ hành chính của Trường Đại học Công nghệ Giao thông vận tải? | `DA_TRA_LOI` | `['01/GT-DHCNGTVT']` | `PASS` |
| `E06_DKTC_K74` | đăng ký tín chỉ K74 | `DA_TRA_LOI` | `['368/QĐ-ĐHCNGTVT']` | `PASS` |
| `E07_DKTC_K75` | đăng ký tín chỉ K75 | `DA_TRA_LOI` | `['1710/QĐ-ĐHCNGTVT']` | `PASS` |
| `E08_HB_GPA` | Ad ơi học bổng xuất sắc cần GPA bao nhiêu với ạ? | `DA_TRA_LOI` | `['512/QD-DHCNGTVT-CTHSSV']` | `PASS` |
| `E09_HB_DIEM_F` | Sinh viên có môn học bị điểm F hoặc bị kỷ luật có được xét cấp học bổng khuyến khích học tập không? | `DA_TRA_LOI` | `['512/QD-DHCNGTVT-CTHSSV']` | `PASS` |
| `E10_BAO_LUU_MIX` | bảo lưu kết quả học tập và bảo lưu trúng tuyển | `DA_TRA_LOI` | `['1710/QĐ-ĐHCNGTVT']` | `PASS` |
| `E11_DIEM_SAN_CNTT` | điểm sàn CNTT 2025 | `THIEU_CAN_CU` | `[]` | `PASS` |
| `E12_DIEM_SAN_KHOI` | Điểm sàn nhận hồ sơ xét tuyển khối ngành Công nghệ thông tin UTT năm 2025? | `DA_TRA_LOI` | `['312/TB-HĐTS-2025']` | `PASS` |
| `E13_GV_NO_ACCENT` | ad oi cho em hoi dinh muc gio chuan giang day cua giang vien | `DA_TRA_LOI` | `['689/QD-DHCNGTVT-KHCN']` | `PASS` |
| `E14_Q74_EMAIL` | Em là sinh viên, cho em hỏi được cấp tài khoản Email trường (@utt.edu.vn) và Cổng Portal vào thời điểm nào với ạ? | `THIEU_CAN_CU` | `[]` | `PASS` |
| `E15_Q95_BANGDIEM` | Quy định thời hạn nộp bảng điểm thi học phần của giảng viên lên phần mềm quản lý đào tạo là bao lâu? | `THIEU_CAN_CU` | `[]` | `PASS` |
| `E16_Q73_DOAN_GV` | Giảng viên hướng dẫn sinh viên làm đồ án tốt nghiệp, khóa luận tốt nghiệp được quy đổi bao nhiêu giờ chuẩn? | `THIEU_CAN_CU` | `[]` | `PASS` |
| `E17_Q22_HSG_TS` | Thí sinh đạt giải học sinh giỏi cấp tỉnh có được cộng điểm ưu tiên xét tuyển vào UTT không? | `THIEU_CAN_CU` | `[]` | `PASS` |
| `E27_Q66_TO_HOP` | Các tổ hợp môn xét tuyển phổ biến của UTT gồm những tổ hợp nào? | `DA_TRA_LOI` | `['01/DA-DHCNGTVT-2025']` | `PASS` |
| `E18_Q25_KTVT` | Khoa Kinh tế vận tải UTT chịu trách nhiệm quản lý những ngành đào tạo nào? | `DA_TRA_LOI` | `['1453/QĐ-ĐHCNGTVT']` | `PASS` |
| `E19_Q27_CNTT` | Khoa Công nghệ thông tin của UTT đào tạo những chuyên ngành nào cho học sinh? | `DA_TRA_LOI` | `['1457/QĐ-ĐHCNGTVT']` | `PASS` |
| `E20_Q105_RL` | Xếp loại kết quả rèn luyện sinh viên theo thang điểm 100 tại UTT được phân bậc thế nào? | `DA_TRA_LOI` | `['921/TB-CTHSSV-2024']` | `PASS` |
| `E21_PHUC_KHAO` | Thủ tục và thời hạn nộp đơn phúc khảo bài thi kết thúc học phần? | `DA_TRA_LOI` | `['1672/QĐ-ĐHCNGTVT-KTĐBCL']` | `PASS` |
| `E22_KTX` | Tân sinh viên ngoại tỉnh có được đăng ký ở Ký túc xá của trường UTT không? | `DA_TRA_LOI` | `['215/QD-DHCNGTVT-KTX']` | `PASS` |
| `E23_CDR_NN` | Chuẩn đầu ra Ngoại ngữ để xét tốt nghiệp đại học chính quy UTT là chứng chỉ gì? | `DA_TRA_LOI` | `['1892/QĐ-ĐHCNGTVT-ĐT']` | `PASS` |
| `E24_DIEM_F_K74` | Sinh viên K74 bị điểm F có bị tính vào GPA không? | `DA_TRA_LOI` | `['368/QĐ-ĐHCNGTVT']` | `PASS` |
| `E25_RBAC_102` | Quy chế 102 chi tiêu nội bộ quy định công tác phí thế nào? | `THIEU_CAN_CU` | `[]` | `PASS` |
| `E26_OOS_PILOT` | Trường UTT có đào tạo phi công lái máy bay trực thăng không? | `THIEU_CAN_CU` | `[]` | `PASS` |

## 3. Chi tiết 8 luồng Desktop đối chiếu trên Docker `http://localhost:5173`

| Mã | Câu hỏi | Trạng thái | Nguồn trích dẫn | Kết quả |
| --- | --- | --- | --- | --- |
| `D01_HOC_PHI_SHORT` | học phí | `THIEU_CAN_CU` | `[]` | `PASS` |
| `D02_DKTC_K74` | đăng ký tín chỉ K74 | `THIEU_CAN_CU` | `[]` | `PASS` |
| `D03_DKTC_K75` | đăng ký tín chỉ K75 | `DA_TRA_LOI` | `['1710/QĐ-ĐHCNGTVT']` | `PASS` |
| `D04_Q6_HDT` | Hội đồng trường UTT có vai trò và thẩm quyền quyết nghị những vấn đề trọng yếu gì? | `DA_TRA_LOI` | `['12/QC-HĐT-2023']` | `PASS` |
| `D05_Q12_DRL_TN` | Điểm rèn luyện của sinh viên có ảnh hưởng trực tiếp đến việc xét tốt nghiệp không? | `THIEU_CAN_CU` | `[]` | `PASS` |
| `D06_Q112_DIACHI` | Địa chỉ trụ sở chính và thông tin liên hệ hành chính của Trường Đại học Công nghệ Giao thông vận tải? | `DA_TRA_LOI` | `['01/GT-DHCNGTVT']` | `PASS` |
| `D07_HB_GPA` | Ad ơi học bổng xuất sắc cần GPA bao nhiêu với ạ? | `DA_TRA_LOI` | `['512/QD-DHCNGTVT-CTHSSV']` | `PASS` |
| `D08_GV_NO_ACCENT` | ad oi cho em hoi dinh muc gio chuan giang day cua giang vien | `DA_TRA_LOI` | `['689/QD-DHCNGTVT-KHCN']` | `PASS` |

## 4. Đối chiếu sự khác biệt hành vi giữa Staging (`8001/5435`) và Docker (`8000/5433`) (20 ca đối sánh)

- **Số ca khác nhau:** `2 / 20` (`K74_DKTC` và `DIEM_F_K74`). `18 / 20` ca còn lại phản hồi đồng nhất.
- **Nguyên nhân đã xác minh:** Trong DB container `utt_csdl_postgres` (`db:5432`), tài liệu `368/QĐ-ĐHCNGTVT` hiện có trạng thái `CHO_CAP_NHAT` nên bị bộ lọc xác minh loại bỏ (`THIEU_CAN_CU`), còn trong staging `5435`, `368/QĐ-ĐHCNGTVT` có trạng thái `DA_XAC_MINH_HIEU_LUC` nên trả lời đúng cho K74. Trên Docker host, cổng `127.0.0.1:5433` bị tiến trình `postgresql-x64-16` của Windows chiếm chỗ; cần truy vấn container qua `docker exec utt_backend_fastapi` để thấy đúng DB `utt_ai_assistant` của Docker.

## 5. Bằng chứng ảnh chụp Chrome thực tế

- [ACCEPT_5173_docker_D02_DKTC_K74.png](file:///d:/UTT  CHATBOX/docs/08-rag-quality/FINAL-SYSTEM-FIX/screenshots/ACCEPT_5173_docker_D02_DKTC_K74.png)
- [ACCEPT_5173_docker_D04_Q6_HDT.png](file:///d:/UTT  CHATBOX/docs/08-rag-quality/FINAL-SYSTEM-FIX/screenshots/ACCEPT_5173_docker_D04_Q6_HDT.png)
- [ACCEPT_5173_docker_D06_Q112_DIACHI.png](file:///d:/UTT  CHATBOX/docs/08-rag-quality/FINAL-SYSTEM-FIX/screenshots/ACCEPT_5173_docker_D06_Q112_DIACHI.png)
- [ACCEPT_5173_docker_livechat_entry.png](file:///d:/UTT  CHATBOX/docs/08-rag-quality/FINAL-SYSTEM-FIX/screenshots/ACCEPT_5173_docker_livechat_entry.png)
- [ACCEPT_5173_docker_mobile_390x844.png](file:///d:/UTT  CHATBOX/docs/08-rag-quality/FINAL-SYSTEM-FIX/screenshots/ACCEPT_5173_docker_mobile_390x844.png)
- [ACCEPT_5174_staging_E01_HOC_PHI_SHORT.png](file:///d:/UTT  CHATBOX/docs/08-rag-quality/FINAL-SYSTEM-FIX/screenshots/ACCEPT_5174_staging_E01_HOC_PHI_SHORT.png)
- [ACCEPT_5174_staging_E03_Q6_HDT.png](file:///d:/UTT  CHATBOX/docs/08-rag-quality/FINAL-SYSTEM-FIX/screenshots/ACCEPT_5174_staging_E03_Q6_HDT.png)
- [ACCEPT_5174_staging_E05_Q112_DIACHI.png](file:///d:/UTT  CHATBOX/docs/08-rag-quality/FINAL-SYSTEM-FIX/screenshots/ACCEPT_5174_staging_E05_Q112_DIACHI.png)
- [ACCEPT_5174_staging_E06_DKTC_K74.png](file:///d:/UTT  CHATBOX/docs/08-rag-quality/FINAL-SYSTEM-FIX/screenshots/ACCEPT_5174_staging_E06_DKTC_K74.png)
- [ACCEPT_5174_staging_E13_GV_NO_ACCENT.png](file:///d:/UTT  CHATBOX/docs/08-rag-quality/FINAL-SYSTEM-FIX/screenshots/ACCEPT_5174_staging_E13_GV_NO_ACCENT.png)
- [ACCEPT_5174_staging_E20_Q105_RL.png](file:///d:/UTT  CHATBOX/docs/08-rag-quality/FINAL-SYSTEM-FIX/screenshots/ACCEPT_5174_staging_E20_Q105_RL.png)
- [ACCEPT_5174_staging_livechat_entry.png](file:///d:/UTT  CHATBOX/docs/08-rag-quality/FINAL-SYSTEM-FIX/screenshots/ACCEPT_5174_staging_livechat_entry.png)
- [ACCEPT_5174_staging_mobile_390x844.png](file:///d:/UTT  CHATBOX/docs/08-rag-quality/FINAL-SYSTEM-FIX/screenshots/ACCEPT_5174_staging_mobile_390x844.png)
