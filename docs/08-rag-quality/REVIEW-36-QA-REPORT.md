# BÁO CÁO RÀ SOÁT CHI TIẾT 36 Q&A TRẠNG THÁI `CHO_RA_SOAT`

> **Chế độ thực hiện:** Kiểm toán chỉ đọc (Read-only Audit) trên PostgreSQL staging `127.0.0.1:5435/utt_ai_assistant_staging`. Không chỉnh sửa dữ liệu kho Q&A, tài liệu cô lập (`108`, `128`, `456`, `3318`), `du_lieu/kho_hoi_dap.json`, hay mã nguồn backend.

## 1. TỔNG HỢP PHÂN LOẠI (A + B + C + D = 36)

| Nhóm | Ý nghĩa | Số lượng | Tỷ lệ | Hành động đề xuất (chờ phê duyệt) |
|---|---|---:|---:|---|
| **A** | Đủ căn cứ, có thể đề xuất khôi phục | **6** | 16.7% | Gắn lại `hoi_dap_nguon` tới đoạn nguồn đã đối chiếu và xem xét khôi phục `CON_HIEU_LUC` |
| **B** | Có nguồn nhưng nội dung cần sửa | **12** | 33.3% | Cập nhật `cau_tra_loi` theo văn bản đề xuất bám sát nguồn gốc, gắn `hoi_dap_nguon`, sau đó mới xét khôi phục |
| **C** | Thiếu tài liệu gốc, tiếp tục chờ xác minh | **11** | 30.6% | Giữ nguyên `CHO_RA_SOAT` (chờ PDF gốc cho `108`, `128`, `456`, Quy chế tuyển sinh và văn bản văn bằng) |
| **D** | Dữ liệu nội bộ hoặc không phù hợp công khai | **7** | 19.4% | Giữ cô lập khỏi đường trả lời công khai (`NOI_BO_CAN_BO` / thử nghiệm) |
| **Tổng** | | **36** | **100.0%** | **Toàn bộ 36 Q&A đã được đối chiếu** |

Tệp bảng chi tiết kèm theo: [`REVIEW-36-QA-DETAIL.csv`](./REVIEW-36-QA-DETAIL.csv).

---

## 2. NHÓM A – ĐỦ CĂN CỨ, CÓ THỂ ĐỀ XUẤT KHÔI PHỤC (6 Q&A)

| STT | Mã QA | Câu hỏi | Tài liệu & Điều/Khoản/Trang | Bằng chứng xác minh & Lý do có thể khôi phục |
|---:|---|---|---|---|
| 13 | `ac23ef00` | Học phần bị điểm F có bị tính vào điểm trung bình tích lũy không và xử lý thế nào? | 1710/QĐ-ĐHCNGTVT — Điều 3 Khoản 2–3 (tr.4), Điều 9 Khoản 3.4c (tr.15), Khoản 3.6 & 5a (tr.19), Điều 10 Khoản 2 (tr.21) | Đúng quy chế (F < 4,0 thang 10 = 0,0 thang 4; học lại bắt buộc/tự chọn theo Điều 3 & Điều 9.5a; điểm TBC tích lũy cập nhật sau khi học lại). Đã đối chiếu trực tiếp chunk 1710/QĐ-ĐHCNGTVT tr.4, 15, 19, 21 trong PostgreSQL staging. Đề xuất khôi phục kèm gắn hoi_dap_nguon tới 1710/QĐ-ĐHCNGTVT. |
| 20 | `da390703` | Sinh viên UTT bị cảnh báo kết quả học tập (cảnh báo học vụ) trong những trường hợp nào? | 1710/QĐ-ĐHCNGTVT — Điều 11 Khoản 1 (tr.22) | Đúng với chương trình chuẩn <= 4 năm (nợ >50% tín chỉ đăng ký trong kỳ hoặc nợ đọng >24 tín chỉ; tối đa 04 lần, không quá 02 lần liên tiếp). Lưu ý: 1710 còn có mức 05 lần cho CTĐT 4,5–5 năm. Đã đối chiếu trực tiếp chunk 1710/QĐ-ĐHCNGTVT tr.22 (Điều 11 Khoản 1a, 1b). Nội dung nêu đúng ngưỡng 50%, 24 tín chỉ, 04 lần (CTĐT <=4 năm) và 02 lần liên tiếp. Có thể khôi phục (tùy chọn bổ sung thêm 05 lần cho CTĐT 4,5–5 năm). |
| 21 | `4a08050d` | Sinh viên UTT được đăng ký tối thiểu và tối đa bao nhiêu tín chỉ trong một học kỳ chính? | 1710/QĐ-ĐHCNGTVT — Điều 7 Khoản 2 (tr.8); 368/QĐ-ĐHCNGTVT — Điều 6 Khoản 1 (tr.1) | Chính xác hoàn toàn (từ 2/3 đến 3/2 khối lượng TB theo KHHT chuẩn tại 1710; tối thiểu 14 tín chỉ ở quy chế 368 cho khóa trước). Đã đối chiếu trực tiếp chunk 1710 tr.8 (Điều 7 Khoản 2a, 2b) và chunk 368 tr.1 (Điều 6 Khoản 1: 14–24 tín chỉ). |
| 30 | `56911e66` | Thời gian nghỉ học tạm thời (bảo lưu) của sinh viên được kéo dài tối đa bao lâu? | 1710/QĐ-ĐHCNGTVT — Điều 15 Khoản 2 (tr.25) & Điều 2 Khoản 5 (tr.3) | Chính xác — Thời gian nghỉ học tạm thời vì nhu cầu cá nhân tính vào thời gian học chính thức tối đa (không vượt quá 02 lần thời gian KHHT chuẩn toàn khóa). Đã đối chiếu trực tiếp chunk 1710 tr.3 (Điều 2 Khoản 5) và tr.25 (Điều 15 Khoản 2). |
| 32 | `2265f844` | Thời hạn sinh viên được phép rút bớt học phần đã đăng ký mà không bị tính điểm F là khi nào? | 1710/QĐ-ĐHCNGTVT — Điều 7 Khoản 3 (tr.8) | Chính xác — 02 tuần kể từ khi bắt đầu học kỳ chính, 01 tuần kể từ khi bắt đầu học kỳ phụ; đảm bảo không thấp hơn khối lượng tối thiểu; tự ý bỏ học sau hạn bị điểm F. Đã đối chiếu trực tiếp chunk 1710 tr.8 (Điều 7 Khoản 3a, 3b, 3c). |
| 33 | `cb34050e` | Điều kiện về điểm GPA tích lũy và các tiêu chí để được công nhận tốt nghiệp đại học UTT? | 1710/QĐ-ĐHCNGTVT — Điều 14 Khoản 2 (tr.23–24) | Chính xác — Tích lũy đủ học phần/tín chỉ; ĐTBCTL từ trung bình (>= 2,00 thang 4); đạt chuẩn đầu ra ngoại ngữ, tin học, GDQP-AN, GDTC; không bị truy cứu TNHS hoặc kỷ luật đình chỉ. Đã đối chiếu trực tiếp chunk 1710 tr.23–24 (Điều 14 Khoản 2a, 2b, 2c). |

---

## 3. NHÓM B – CÓ NGUỒN NHƯNG NỘI DUNG CẦN SỬA (12 Q&A)

Các Q&A dưới đây đều có cơ sở trực tiếp trong `1710/QĐ-ĐHCNGTVT` (và/hoặc `368/QĐ-ĐHCNGTVT`), nhưng câu trả lời hiện tại có sai số liệu, suy diễn ngoài văn bản, gán nhầm điều khoản hoặc thiếu điều kiện bắt buộc.

### #10 (`dea7c68a-59cc-402c-b180-36f26edb0257`) — Các đợt xét tốt nghiệp trong một năm học tại UTT diễn ra vào những tháng nào?
- **Trạng thái DB:** `xac_minh=DA_XAC_MINH`, `hieu_luc=CHO_RA_SOAT`, `pham_vi=CONG_KHAI`, `nguon=[]`
- **Tài liệu & Đoạn nguồn:** 1710/QĐ-ĐHCNGTVT — Điều 14 Khoản 1 (tr.23)
- **Nguyên nhân chuyển `CHO_RA_SOAT`:** Thiếu liên kết nguồn (nguon=[]) và câu trả lời chứa thông tin suy diễn ngoài văn bản.
- **Sai sót phát hiện:** Sai/suy diễn chi tiết — Tự thêm '(thường diễn ra vào các tháng 3, 6, 9 và 12)' và 'Phòng Đào tạo công bố' không có trong Điều 14 Khoản 1. (Chunk 1710 tr.23 chỉ ghi: 'Theo kế hoạch đào tạo hàng năm, Nhà trường sẽ tổ chức xét tốt nghiệp tối thiểu 4 đợt cho sinh viên.' Không quy định cố định các tháng 3, 6, 9, 12.)
- **Câu trả lời hiện tại:** Căn cứ theo Điều 14 Khoản 1 Quyết định 1710/QĐ-ĐHCNGTVT, theo kế hoạch đào tạo hàng năm, Nhà trường tổ chức xét tốt nghiệp tối thiểu 04 đợt trong năm học cho sinh viên (thường diễn ra vào các tháng 3, 6, 9 và 12). Lịch xét cụ thể từng đợt được Phòng Đào tạo công bố trước mỗi học kỳ trên cổng thông tin đào tạo.
- **Đề xuất câu trả lời chuẩn hóa (bám sát nguồn):**

  > Căn cứ Điều 14 Khoản 1 Quy chế đào tạo 1710/QĐ-ĐHCNGTVT, theo kế hoạch đào tạo hàng năm, Nhà trường tổ chức xét tốt nghiệp tối thiểu 04 đợt cho sinh viên. Quy chế không quy định cố định các tháng xét tốt nghiệp; thời gian cụ thể từng đợt thực hiện theo kế hoạch đào tạo hàng năm của Nhà trường.

### #18 (`e26da540-1606-4030-bde2-1269a3b7f8dc`) — Nhà trường có gửi thông báo kết quả học tập hoặc cảnh báo học vụ về cho gia đình không?
- **Trạng thái DB:** `xac_minh=DA_XAC_MINH`, `hieu_luc=CHO_RA_SOAT`, `pham_vi=CONG_KHAI`, `nguon=[]`
- **Tài liệu & Đoạn nguồn:** 1710/QĐ-ĐHCNGTVT — Điều 11 Khoản 3 (tr.22)
- **Nguyên nhân chuyển `CHO_RA_SOAT`:** Thiếu liên kết nguồn (nguon=[]) và chứa thông tin không có căn cứ trong 1710/QĐ-ĐHCNGTVT.
- **Sai sót phát hiện:** Sai nội dung cốt lõi — Bịa đặt chi tiết 'gửi thông báo cảnh báo học vụ bằng văn bản hoặc tin nhắn điện tử về cho gia đình sinh viên'. (Chunk 1710 tr.22 (Điều 11 Khoản 3) chỉ quy định Phòng Đào tạo trình Hiệu trưởng ra Quyết định thôi học, thông báo tới tài khoản cá nhân của sinh viên, các khoa/viện và thông báo tới các sinh viên bị buộc thôi học. Toàn bộ văn bản 1710 và 368 không có từ 'gia đình'.)
- **Câu trả lời hiện tại:** Có. Căn cứ theo Điều 11 Khoản 3 Quyết định 1710/QĐ-ĐHCNGTVT, sau mỗi học kỳ, Phòng Đào tạo phối hợp với các Khoa/Viện công bố kết quả học tập và thông báo danh sách sinh viên bị cảnh báo học tập hoặc buộc thôi học trên cổng thông tin đào tạo; đồng thời gửi thông báo cảnh báo học vụ bằng văn bản hoặc tin nhắn điện tử về cho gia đình sinh viên để cùng phối hợp đôn đốc, hỗ trợ sinh viên học tập.
- **Đề xuất câu trả lời chuẩn hóa (bám sát nguồn):**

  > Theo Điều 11 Khoản 3 Quy chế đào tạo 1710/QĐ-ĐHCNGTVT, Phòng Đào tạo có nhiệm vụ trình Hiệu trưởng ra Quyết định thôi học, thông báo tới tài khoản cá nhân của sinh viên và các khoa, viện quản lý. Quy chế 1710/QĐ-ĐHCNGTVT không có quy định về việc gửi thông báo kết quả học tập hay cảnh báo học vụ bằng văn bản hoặc tin nhắn về cho gia đình sinh viên.

### #19 (`3ad10334-d677-4a95-a584-c47db43eaf95`) — Sau khi tốt nghiệp bao lâu thì sinh viên UTT được nhận Bằng cử nhân/kỹ sư chính thức?
- **Trạng thái DB:** `xac_minh=DA_XAC_MINH`, `hieu_luc=CHO_RA_SOAT`, `pham_vi=CONG_KHAI`, `nguon=[]`
- **Tài liệu & Đoạn nguồn:** 1710/QĐ-ĐHCNGTVT — Điều 14 Khoản 3 (tr.24)
- **Nguyên nhân chuyển `CHO_RA_SOAT`:** Thiếu liên kết nguồn (nguon=[]) và sai số liệu thời hạn so với Điều 14 Khoản 3.
- **Sai sót phát hiện:** Sai thời hạn — Tự nêu '1 đến 2 tuần' / '30 đến 75 ngày', trái với quy chế ghi 'trong thời hạn 03 tháng'. (Chunk 1710 tr.24 (Điều 14 Khoản 3): 'Những sinh viên đủ điều kiện tốt nghiệp được Hiệu trưởng ra quyết định công nhận tốt nghiệp và cấp bằng tốt nghiệp trong thời hạn 03 tháng tính từ thời điểm sinh viên đáp ứng đầy đủ điều kiện tốt nghiệp và hoàn thành các nghĩa vụ với Nhà trường.')
- **Câu trả lời hiện tại:** Căn cứ theo Điều 14 Quyết định 1710/QĐ-ĐHCNGTVT và quy định của Bộ GD&ĐT, trong thời gian từ 1 đến 2 tuần sau khi có Quyết định công nhận tốt nghiệp, sinh viên được cấp Giấy chứng nhận tốt nghiệp tạm thời. Bằng tốt nghiệp chính thức được cấp phát tại Lễ bế giảng trao bằng tốt nghiệp hoặc nhận tại Phòng Đào tạo trong thời hạn 30 đến 75 ngày kể từ ngày ban hành Quyết định tốt nghiệp.
- **Đề xuất câu trả lời chuẩn hóa (bám sát nguồn):**

  > Căn cứ Điều 14 Khoản 3 Quy chế đào tạo 1710/QĐ-ĐHCNGTVT, sinh viên đủ điều kiện tốt nghiệp được Hiệu trưởng ra quyết định công nhận tốt nghiệp và cấp bằng tốt nghiệp trong thời hạn 03 tháng tính từ thời điểm sinh viên đáp ứng đầy đủ điều kiện tốt nghiệp và hoàn thành các nghĩa vụ với Nhà trường.

### #22 (`df6b864a-39ba-4df5-8ac2-fced15d42e00`) — Sinh viên bị buộc thôi học trong những trường hợp cụ thể nào theo quy chế tín chỉ UTT?
- **Trạng thái DB:** `xac_minh=DA_XAC_MINH`, `hieu_luc=CHO_RA_SOAT`, `pham_vi=CONG_KHAI`, `nguon=[]`
- **Tài liệu & Đoạn nguồn:** 1710/QĐ-ĐHCNGTVT — Điều 11 Khoản 2 (tr.22)
- **Nguyên nhân chuyển `CHO_RA_SOAT`:** Thiếu liên kết nguồn (nguon=[]) và gán nhầm điểm c) vào Điều 11 Khoản 2.
- **Sai sót phát hiện:** Sai trích dẫn điều khoản & thiếu mức 05 lần — Tự thêm điểm c) kỷ luật buộc thôi học vào Điều 11 Khoản 2 (thực tế Điều 11 Khoản 2 chỉ có a, b; kỷ luật nằm ở Điều 20) và thiếu giới hạn 05 lần với CTĐT 4,5–5 năm. (Chunk 1710 tr.22: Điều 11 Khoản 2 chỉ gồm: a) Có số lần cảnh báo kết quả học tập vượt quá giới hạn theo Khoản 1 (quá 04 lần với CTĐT <= 4 năm, quá 05 lần với CTĐT 4,5–5 năm, hoặc quá 02 lần liên tiếp); b) Vượt quá thời gian tối đa được phép học tại Trường (Khoản 5 Điều 2).)
- **Câu trả lời hiện tại:** Căn cứ theo Điều 11 Khoản 2 Quyết định 1710/QĐ-ĐHCNGTVT, sinh viên bị buộc thôi học nếu thuộc một trong các trường hợp: a) Có số lần cảnh báo kết quả học tập vượt quá giới hạn (quá 04 lần hoặc quá 02 lần liên tiếp); b) Vượt quá thời gian tối đa được phép học tập theo quy định tại Khoản 5 Điều 2 (vượt quá 2 lần thời gian theo kế hoạch chuẩn toàn khóa); c) Bị kỷ luật ở mức buộc thôi học theo quy chế công tác sinh viên.
- **Đề xuất câu trả lời chuẩn hóa (bám sát nguồn):**

  > Căn cứ Điều 11 Khoản 2 Quy chế đào tạo 1710/QĐ-ĐHCNGTVT, sinh viên bị buộc thôi học nếu rơi vào một trong các trường hợp: a) Có số lần cảnh báo kết quả học tập vượt quá giới hạn quy định tại Khoản 1 Điều 11 (quá 04 lần đối với CTĐT từ 4 năm trở xuống, quá 05 lần đối với CTĐT từ 4,5 đến 5 năm, hoặc quá 02 lần liên tiếp); b) Vượt quá thời gian tối đa được phép học tại Trường (quá 02 lần thời gian theo kế hoạch học tập chuẩn toàn khóa). Ngoài ra, các trường hợp vi phạm kỷ luật buộc thôi học được quy định riêng tại Điều 20 của Quy chế.

### #23 (`ee49ba6a-302a-4636-97a9-1e5dac2de55e`) — Sinh viên cần nộp những giấy tờ gì để hoàn thiện hồ sơ xét tốt nghiệp ra trường?
- **Trạng thái DB:** `xac_minh=DA_XAC_MINH`, `hieu_luc=CHO_RA_SOAT`, `pham_vi=CONG_KHAI`, `nguon=[]`
- **Tài liệu & Đoạn nguồn:** 1710/QĐ-ĐHCNGTVT — Điều 14 Khoản 2 (tr.23–24)
- **Nguyên nhân chuyển `CHO_RA_SOAT`:** Thiếu liên kết nguồn (nguon=[]) và chứa danh mục giấy tờ không có trong Điều 14.
- **Sai sót phát hiện:** Suy diễn thủ tục ngoài quy chế — Tự thêm 'chứng chỉ MOS, IC3, CNTT cơ bản', 'giấy xác nhận hoàn thành học phí từ Phòng TCKT', 'kiểm tra thông tin cá nhân trên cổng đào tạo'. (Chunk 1710 tr.24 (Điều 14 Khoản 2d) chỉ quy định: 'Có đơn gửi phòng Khảo thí và đảm bảo chất lượng đào tạo đề nghị được xét tốt nghiệp trong trường hợp đủ điều kiện tốt nghiệp sớm hoặc muộn so với thời gian thiết kế của khóa học', cùng các điều kiện đạt chứng chỉ GDQP-AN, học phần GDTC, chuẩn đầu ra ngoại ngữ, tin học và hoàn thành các nghĩa vụ với Nhà trường.)
- **Câu trả lời hiện tại:** Căn cứ theo Điều 14 Quyết định 1710/QĐ-ĐHCNGTVT, sinh viên chuẩn bị hồ sơ xét tốt nghiệp gồm: Đơn đề nghị xét tốt nghiệp (nếu xét trước hạn hoặc đợt bổ sung), chứng chỉ chuẩn đầu ra Ngoại ngữ (TOEIC, IELTS...), chứng chỉ Chuẩn đầu ra Tin học (MOS, IC3, CNTT cơ bản), chứng chỉ GDQP-AN, chứng chỉ GDTC, giấy xác nhận hoàn thành học phí từ Phòng TCKT và kiểm tra thông tin cá nhân trên cổng đào tạo.
- **Đề xuất câu trả lời chuẩn hóa (bám sát nguồn):**

  > Theo Điều 14 Khoản 2 và Khoản 3 Quy chế đào tạo 1710/QĐ-ĐHCNGTVT, để được xét công nhận tốt nghiệp, sinh viên cần đáp ứng đầy đủ các điều kiện (tích lũy đủ tín chỉ, ĐTBCTL từ trung bình trở lên, đạt chuẩn đầu ra ngoại ngữ, tin học, có chứng chỉ GDQP-AN và hoàn thành GDTC) và hoàn thành các nghĩa vụ với Nhà trường. Trường hợp đủ điều kiện tốt nghiệp sớm hoặc muộn so với thời gian thiết kế của khóa học, sinh viên phải có đơn gửi Phòng Khảo thí và Đảm bảo chất lượng đào tạo đề nghị được xét tốt nghiệp.

### #24 (`a8684a92-f6a6-4738-84dd-a1f173023e1b`) — Sinh viên muốn chuyển ngành học trong trường UTT cần thỏa mãn những điều kiện gì?
- **Trạng thái DB:** `xac_minh=DA_XAC_MINH`, `hieu_luc=CHO_RA_SOAT`, `pham_vi=CONG_KHAI`, `nguon=[]`
- **Tài liệu & Đoạn nguồn:** 1710/QĐ-ĐHCNGTVT — Điều 16 Khoản 1 & Khoản 4 (tr.25–26)
- **Nguyên nhân chuyển `CHO_RA_SOAT`:** Thiếu liên kết nguồn (nguon=[]) và sai nội dung điểm a, d Khoản 1 Điều 16.
- **Sai sót phát hiện:** Sai thẩm quyền phê duyệt & thiếu điều kiện — Ghi 'Trưởng khoa tiếp nhận' thay vì 'Trưởng phòng Đào tạo, người phụ trách phân hiệu (nơi chuyển đi và chuyển đến) và Hiệu trưởng'; thiếu điều kiện không thuộc diện xem xét buộc thôi học và còn đủ thời gian học tập. (Chunk 1710 tr.25–26 (Điều 16 Khoản 1): a) Không đang là sinh viên năm thứ nhất hoặc năm cuối khóa, không thuộc diện bị xem xét buộc thôi học và còn đủ thời gian học tập theo Khoản 5 Điều 2; b) Đạt điều kiện trúng tuyển của chương trình/ngành/cơ sở chuyển đến cùng khóa tuyển sinh; c) Cơ sở/ngành còn năng lực đào tạo; d) Được sự đồng ý của Trưởng phòng Đào tạo, người phụ trách phân hiệu (nơi chuyển đi và chuyển đến) và của Hiệu trưởng.)
- **Câu trả lời hiện tại:** Căn cứ theo Điều 16 Khoản 1 Quyết định 1710/QĐ-ĐHCNGTVT, sinh viên được xem xét chuyển sang học ngành khác khi đáp ứng các điều kiện: a) Không đang là sinh viên năm thứ nhất hoặc năm cuối khóa; b) Điểm trúng tuyển đầu vào của sinh viên không thấp hơn điểm chuẩn trúng tuyển của ngành chuyển đến trong cùng khóa tuyển sinh; c) Đạt điều kiện trúng tuyển của ngành chuyển đến; d) Được sự đồng ý của Trưởng khoa tiếp nhận và Hiệu trưởng phê duyệt.
- **Đề xuất câu trả lời chuẩn hóa (bám sát nguồn):**

  > Căn cứ Điều 16 Khoản 1 và Khoản 4 Quy chế đào tạo 1710/QĐ-ĐHCNGTVT, sinh viên được xem xét chuyển ngành khi đáp ứng đủ các điều kiện: a) Không đang là sinh viên trình độ năm thứ nhất hoặc năm cuối khóa, không thuộc diện bị xem xét buộc thôi học và còn đủ thời gian học tập theo Khoản 5 Điều 2; b) Đạt điều kiện trúng tuyển của chương trình, ngành đào tạo chuyển đến trong cùng khóa tuyển sinh; c) Nơi chuyển đến đủ điều kiện bảo đảm chất lượng, chưa vượt quá năng lực đào tạo; d) Được sự đồng ý của Trưởng phòng Đào tạo, người phụ trách phân hiệu (nơi chuyển đi và chuyển đến) và của Hiệu trưởng. Sinh viên viết đơn kèm hồ sơ gửi Hiệu trưởng (thông qua Phòng Đào tạo).

### #25 (`1bb98959-1553-49a2-a0fb-ce4c36a4d4fe`) — Sinh viên muốn đăng ký học cùng lúc hai chương trình (song bằng) cần tiêu chuẩn học lực gì?
- **Trạng thái DB:** `xac_minh=DA_XAC_MINH`, `hieu_luc=CHO_RA_SOAT`, `pham_vi=CONG_KHAI`, `nguon=[]`
- **Tài liệu & Đoạn nguồn:** 1710/QĐ-ĐHCNGTVT — Điều 18 Khoản 2 (tr.27)
- **Nguyên nhân chuyển `CHO_RA_SOAT`:** Thiếu liên kết nguồn (nguon=[]) và thiếu điều kiện ngưỡng bảo đảm chất lượng trong Khoản 2a.
- **Sai sót phát hiện:** Thiếu điều kiện pháp lý & sai nhẹ diễn đạt — Thiếu 'đáp ứng ngưỡng bảo đảm chất lượng của chương trình thứ hai trong năm tuyển sinh' ở điểm a); ghi 'hoàn thành năm học thứ nhất' thay vì 'được xếp trình độ năm thứ hai'. (Chunk 1710 tr.27 (Điều 18 Khoản 2): Được đăng ký sớm nhất khi đã được xếp trình độ năm thứ hai của CT1 và đáp ứng 1 trong 2 điều kiện: a) Học lực theo ĐTBCTL xếp loại khá trở lên và đáp ứng ngưỡng bảo đảm chất lượng của CT2 trong năm tuyển sinh; b) Học lực theo ĐTBCTL xếp loại trung bình và đáp ứng điều kiện trúng tuyển của CT2 trong năm tuyển sinh.)
- **Câu trả lời hiện tại:** Căn cứ theo Điều 18 Khoản 2 Quyết định 1710/QĐ-ĐHCNGTVT, sinh viên được đăng ký học thêm chương trình thứ hai khi đã hoàn thành năm học thứ nhất của chương trình thứ nhất và: a) Xếp loại học lực tính theo điểm trung bình tích lũy đạt từ Khá trở lên (GPA >= 2.50) và không thuộc diện cảnh báo kết quả học tập; hoặc b) Xếp loại học lực Trung bình (GPA >= 2.00) và thỏa mãn điều kiện trúng tuyển của chương trình thứ hai trong năm tuyển sinh.
- **Đề xuất câu trả lời chuẩn hóa (bám sát nguồn):**

  > Căn cứ Điều 18 Khoản 2 Quy chế đào tạo 1710/QĐ-ĐHCNGTVT, sinh viên được đăng ký học chương trình thứ hai sớm nhất khi đã được xếp trình độ năm thứ hai của chương trình thứ nhất và đáp ứng 01 trong 02 điều kiện: a) Học lực tính theo điểm trung bình tích lũy xếp loại khá trở lên và đáp ứng ngưỡng bảo đảm chất lượng của chương trình thứ hai trong năm tuyển sinh; hoặc b) Học lực tính theo điểm trung bình tích lũy xếp loại trung bình và đáp ứng điều kiện trúng tuyển của chương trình thứ hai trong năm tuyển sinh.

### #26 (`07185dd2-2d22-4869-91a7-ac3b06b21355`) — Sinh viên xếp loại học lực yếu chỉ được đăng ký tối đa bao nhiêu tín chỉ trong học kỳ tiếp theo?
- **Trạng thái DB:** `xac_minh=DA_XAC_MINH`, `hieu_luc=CHO_RA_SOAT`, `pham_vi=CONG_KHAI`, `nguon=[]`
- **Tài liệu & Đoạn nguồn:** 1710/QĐ-ĐHCNGTVT — Điều 7 Khoản 2 (tr.8); 368/QĐ-ĐHCNGTVT — Điều 6 Khoản 3 (tr.1)
- **Nguyên nhân chuyển `CHO_RA_SOAT`:** Thiếu liên kết nguồn (nguon=[]) và suy diễn quy định trong 1710.
- **Sai sót phát hiện:** Suy diễn quy định của 1710 — Tự thêm 'được cố vấn học tập hướng dẫn... không vượt quá khối lượng trung bình' không có trong Điều 7 hay Điều 11 của 1710; ở quy chế 368 là giới hạn tối đa 14 và tối thiểu 10 tín chỉ áp dụng cho sinh viên đang bị cảnh báo học vụ. (Chunk 1710 tr.8 (Điều 7 Khoản 2) chỉ quy định chung tối thiểu 2/3 và tối đa 3/2 khối lượng TB một học kỳ chuẩn. Chunk 368 tr.1 (Điều 6 Khoản 3): 'Sinh viên đang bị cảnh báo học vụ chỉ được đăng ký tối đa 14 tín chỉ và tối thiểu 10 tín chỉ trong học kỳ chính.')
- **Câu trả lời hiện tại:** Căn cứ theo Điều 7 Khoản 2 và Điều 11 Quyết định 1710/QĐ-ĐHCNGTVT, sinh viên có học lực yếu hoặc bị cảnh báo học tập được cố vấn học tập hướng dẫn đăng ký khối lượng học tập phù hợp, không vượt quá khối lượng trung bình theo kế hoạch học tập chuẩn để tập trung cải thiện kết quả học tập. (Theo quy chế cũ trước 2024, sinh viên học lực yếu bị giới hạn tối đa 14 tín chỉ).
- **Đề xuất câu trả lời chuẩn hóa (bám sát nguồn):**

  > Theo Điều 7 Khoản 2 Quy chế đào tạo 1710/QĐ-ĐHCNGTVT, quy chế không quy định trần tín chỉ riêng cho sinh viên học lực yếu ngoài khung chung mỗi học kỳ chính (tối thiểu 2/3 và tối đa 3/2 khối lượng trung bình một học kỳ theo kế hoạch học tập chuẩn). Riêng theo Điều 6 Khoản 3 Quy chế 368/QĐ-ĐHCNGTVT (áp dụng cho các khóa trước), sinh viên đang bị cảnh báo học vụ chỉ được đăng ký tối thiểu 10 tín chỉ và tối đa 14 tín chỉ trong học kỳ chính.

### #28 (`ead23672-c7e4-4078-9924-6c39a6cf382a`) — Thang điểm đánh giá học phần tại UTT được quy đổi giữa điểm 10, điểm chữ và thang điểm 4 như thế nào?
- **Trạng thái DB:** `xac_minh=DA_XAC_MINH`, `hieu_luc=CHO_RA_SOAT`, `pham_vi=CONG_KHAI`, `nguon=[]`
- **Tài liệu & Đoạn nguồn:** 1710/QĐ-ĐHCNGTVT — Điều 9 Khoản 3.4 (tr.15) & Điều 10 Khoản 2 (tr.21)
- **Nguyên nhân chuyển `CHO_RA_SOAT`:** Thiếu liên kết nguồn (nguon=[]) và sai nghiêm trọng bảng quy đổi thang điểm 10 sang điểm chữ.
- **Sai sót phát hiện:** Sai toàn bộ 6 mốc ranh giới điểm trung gian — Ghi sai B+ (7.8-8.4), B (7.0-7.7), C+ (6.3-6.9), C (5.5-6.2), D+ (4.8-5.4), D (4.0-4.7). (Chunk 1710 tr.15 (Điều 9 Khoản 3.4a) & tr.21 (Điều 10 Khoản 2): A (8,5–10,0: 4,0), B+ (8,0–8,4: 3,5), B (7,0–7,9: 3,0), C+ (6,0–6,9: 2,5), C (5,5–5,9: 2,0), D+ (5,0–5,4: 1,5), D (4,0–4,9: 1,0), F (dưới 4,0: 0,0).)
- **Câu trả lời hiện tại:** Căn cứ theo Điều 9 Khoản 3 Điểm 3.4 Quyết định 1710/QĐ-ĐHCNGTVT, điểm học phần tính theo thang điểm 10 được quy đổi sang điểm chữ và thang điểm 4 như sau: A (8.5-10.0: 4.0), B+ (7.8-8.4: 3.5), B (7.0-7.7: 3.0), C+ (6.3-6.9: 2.5), C (5.5-6.2: 2.0), D+ (4.8-5.4: 1.5), D (4.0-4.7: 1.0), F (dưới 4.0: 0.0, không đạt, phải học lại).
- **Đề xuất câu trả lời chuẩn hóa (bám sát nguồn):**

  > Căn cứ Điều 9 Khoản 3.4 (trang 15) và Điều 10 Khoản 2 (trang 21) Quy chế đào tạo 1710/QĐ-ĐHCNGTVT, bảng quy đổi điểm học phần giữa thang điểm 10, điểm chữ và thang điểm 4 như sau:
  > - A: từ 8,5 đến 10,0 (4,0)
  > - B+: từ 8,0 đến 8,4 (3,5)
  > - B: từ 7,0 đến 7,9 (3,0)
  > - C+: từ 6,0 đến 6,9 (2,5)
  > - C: từ 5,5 đến 5,9 (2,0)
  > - D+: từ 5,0 đến 5,4 (1,5)
  > - D: từ 4,0 đến 4,9 (1,0)
  > - F: dưới 4,0 (0,0 – không đạt).
  > Ngoài ra, các học phần GDQP-AN và GDTC áp dụng điểm P (từ 5,0 trở lên, không tính vào ĐTB).

### #34 (`5db03556-61e1-4eeb-b17d-a4ba2b620733`) — Điều kiện để sinh viên được xin nghỉ học tạm thời (bảo lưu kết quả học tập) tại UTT là gì?
- **Trạng thái DB:** `xac_minh=DA_XAC_MINH`, `hieu_luc=CHO_RA_SOAT`, `pham_vi=CONG_KHAI`, `nguon=[]`
- **Tài liệu & Đoạn nguồn:** 1710/QĐ-ĐHCNGTVT — Điều 15 Khoản 1 (tr.25)
- **Nguyên nhân chuyển `CHO_RA_SOAT`:** Thiếu liên kết nguồn (nguon=[]) và chứa điều kiện bịa đặt không có trong Điều 15.
- **Sai sót phát hiện:** Sai điều kiện — Tự thêm 'đạt điểm GPA >= 2.00' vào mục d) nghỉ vì nhu cầu cá nhân (không có trong quy chế). (Chunk 1710 tr.25 (Điều 15 Khoản 1d): 'Vì lý do cá nhân khác nhưng phải học tối thiểu 01 học kỳ tại Trường và không thuộc các trường hợp bị xem xét buộc thôi học hoặc xem xét kỷ luật.' Không có yêu cầu GPA >= 2.00.)
- **Câu trả lời hiện tại:** Căn cứ theo Điều 15 Khoản 1 Quyết định 1710/QĐ-ĐHCNGTVT, sinh viên được xin nghỉ học tạm thời và bảo lưu kết quả trong các trường hợp: a) Được điều động vào lực lượng vũ trang; b) Được điều động đại diện quốc gia tham dự các hoạt động quốc tế; c) Bị ốm, thai sản hoặc tai nạn có chỉ định nghỉ của cơ sở y tế; d) Nghỉ vì nhu cầu cá nhân (phải học ít nhất 01 học kỳ tại trường, đạt điểm GPA >= 2.00 và không thuộc diện bị buộc thôi học hoặc xem xét kỷ luật).
- **Đề xuất câu trả lời chuẩn hóa (bám sát nguồn):**

  > Căn cứ Điều 15 Khoản 1 Quy chế đào tạo 1710/QĐ-ĐHCNGTVT, sinh viên được xin nghỉ học tạm thời và bảo lưu kết quả đã học trong các trường hợp: a) Được điều động vào lực lượng vũ trang; b) Được cơ quan có thẩm quyền điều động, đại diện quốc gia tham dự các kỳ thi, giải đấu quốc tế; c) Bị ốm, thai sản hoặc tai nạn phải điều trị thời gian dài có chứng nhận của cơ sở khám bệnh, chữa bệnh có thẩm quyền theo quy định của Bộ Y tế; d) Vì lý do cá nhân khác nhưng phải học tối thiểu 01 học kỳ tại Trường và không thuộc các trường hợp bị xem xét buộc thôi học hoặc xem xét kỷ luật.

### #35 (`4c2cf9a4-e070-44ad-b7f7-4109df926c25`) — Điều kiện để sinh viên được đăng ký học cải thiện điểm học phần tại UTT là gì?
- **Trạng thái DB:** `xac_minh=DA_XAC_MINH`, `hieu_luc=CHO_RA_SOAT`, `pham_vi=CONG_KHAI`, `nguon=[]`
- **Tài liệu & Đoạn nguồn:** 1710/QĐ-ĐHCNGTVT — Điều 9 Khoản 5b (tr.19)
- **Nguyên nhân chuyển `CHO_RA_SOAT`:** Thiếu liên kết nguồn (nguon=[]) và nhầm lẫn giữa thời gian kế hoạch chuẩn với thời gian tối đa (gấp 2 lần).
- **Sai sót phát hiện:** Sai giới hạn thời gian — Ghi nhầm 'thời gian học tập tối đa toàn khóa' thay vì 'thời gian theo kế hoạch học tập chuẩn toàn khoá'. (Chunk 1710 tr.19 (Điều 9 Khoản 5b): 'sinh viên đã có điểm học phần đạt, được đăng ký học cải thiện để cải thiện điểm TBC tích lũy nhưng phải đảm bảo không vượt quá thời gian theo kế hoạch học tập chuẩn toàn khoá. Kết quả cao nhất trong các lần học sẽ được chọn để tính vào điểm TBC tích luỹ.')
- **Câu trả lời hiện tại:** Căn cứ theo Điều 9 Khoản 5 Điểm b Quyết định 1710/QĐ-ĐHCNGTVT, sinh viên đã có điểm học phần đạt (điểm D trở lên) được phép đăng ký học cải thiện điểm để nâng cao điểm trung bình chung tích lũy. Khi học cải thiện, kết quả cao nhất trong các lần học sẽ được chọn để tính điểm tích lũy chính thức. Việc học cải thiện phải bảo đảm không vượt quá thời gian học tập tối đa toàn khóa.
- **Đề xuất câu trả lời chuẩn hóa (bám sát nguồn):**

  > Căn cứ Điều 9 Khoản 5 Điểm b Quy chế đào tạo 1710/QĐ-ĐHCNGTVT, sinh viên đã có điểm học phần đạt được đăng ký học cải thiện để cải thiện điểm trung bình chung tích lũy nhưng phải đảm bảo không vượt quá thời gian theo kế hoạch học tập chuẩn toàn khóa. Kết quả cao nhất trong các lần học sẽ được chọn để tính vào điểm trung bình chung tích lũy.

### #36 (`199c133b-47c5-4396-b45b-5909fe80a916`) — Điểm tổng hợp học phần tại UTT gồm những cột điểm thành phần nào và có tỷ lệ trọng số ra sao?
- **Trạng thái DB:** `xac_minh=DA_XAC_MINH`, `hieu_luc=CHO_RA_SOAT`, `pham_vi=CONG_KHAI`, `nguon=[]`
- **Tài liệu & Đoạn nguồn:** 1710/QĐ-ĐHCNGTVT — Điều 9 Khoản 3.1, 3.2, 3.3 & Lưu ý (tr.14–15)
- **Nguyên nhân chuyển `CHO_RA_SOAT`:** Thiếu liên kết nguồn (nguon=[]) và sai cả công thức trọng số lẫn định nghĩa ĐKT.
- **Sai sót phát hiện:** Sai công thức & hiểu sai khái niệm ĐKT — Nêu '50% đến 60%' (thực tế 1710 là 50% hoặc 70%) và nhầm ĐKT là 'Điểm kiểm tra định kỳ... đủ điều kiện dự thi' (thực tế ĐKT là Điểm thi/bảo vệ kết thúc học phần, ĐKT >= 2,0 là điều kiện xếp loại đạt học phần). (Chunk 1710 tr.14–15 (Điều 9 Khoản 3.1–3.3): Học phần lý thuyết / có lý thuyết: 0,2*ĐCC + 0,3*ĐQT + 0,5*ĐKT; Học phần thực hành/thí nghiệm/đồ án/KLTN: 0,3*ĐQT + 0,7*ĐKT (nếu gắn doanh nghiệp: 0,5*ĐQT + 0,5*ĐKT). Điểm học phần chỉ xếp loại đạt khi ĐKT >= 2,0 (ĐKT là điểm thi/bảo vệ kết thúc học phần).)
- **Câu trả lời hiện tại:** Căn cứ theo Điều 9 Khoản 1 và Khoản 3 Quyết định 1710/QĐ-ĐHCNGTVT, điểm học phần bao gồm: Điểm đánh giá bộ phận (điểm chuyên cần, bài tập, kiểm tra định kỳ) và Điểm thi kết thúc học phần. Tỷ lệ trọng số cụ thể của từng điểm thành phần được quy định trong Đề cương chi tiết học phần, trong đó điểm thi kết thúc học phần thường chiếm tỷ trọng từ 50% đến 60%. Điểm kiểm tra định kỳ ĐKT phải đạt từ 2.0 trở lên mới đủ điều kiện dự thi kết thúc học phần.
- **Đề xuất câu trả lời chuẩn hóa (bám sát nguồn):**

  > Căn cứ Điều 9 Khoản 3 Quy chế đào tạo 1710/QĐ-ĐHCNGTVT, trọng số điểm học phần được tính như sau:
  > - Học phần chỉ có lý thuyết hoặc có cả lý thuyết và thực hành, thí nghiệm, thảo luận...: Điểm học phần = 0,2*ĐCC + 0,3*ĐQT + 0,5*ĐKT.
  > - Học phần thực hành, thí nghiệm, tham quan trải nghiệm, đồ án/khóa luận tốt nghiệp: Điểm học phần = 0,3*ĐQT + 0,7*ĐKT (nếu gắn với doanh nghiệp: 0,5*ĐQT + 0,5*ĐKT).
  > Trong đó, ĐKT là điểm thi kết thúc học phần (hoặc điểm bảo vệ kết thúc học phần) và điểm học phần chỉ được xếp loại đạt khi ĐKT >= 2,0 (thang điểm 10).

---

## 4. NHÓM C – THIẾU TÀI LIỆU GỐC, TIẾP TỤC CHỜ XÁC MINH (11 Q&A)

| STT | Mã QA | Câu hỏi | Tài liệu liên kết | Nguyên nhân & Trạng thái nguồn |
|---:|---|---|---|---|
| 1 | `090b6efe` | Bằng tốt nghiệp đại học của UTT có phân biệt hình thức đào tạo trên văn bằng không? | 368/QĐ-ĐHCNGTVT (gắn nhầm Điều 25) | Trạng thái xác minh là CHUA_XAC_MINH, chưa có chunk trích dẫn đúng trong 368 hoặc 1710. (Đã kiểm tra toàn bộ các đoạn của 368/QĐ-ĐHCNGTVT và 1710/QĐ-ĐHCNGTVT: Điều 25 của 368 chỉ nói về Điều kiện công nhận tốt nghiệp; không có đoạn nào quy định việc không ghi hình thức đào tạo trên văn bằng.) |
| 4 | `288ecd5c` | Sinh viên nợ học phí quá hạn sẽ bị áp dụng các biện pháp xử lý học vụ như thế nào? | 108/TB-TCKT-2025 | Liên kết tới tài liệu 108/TB-TCKT-2025 đã bị chuyển sang CHUA_XAC_MINH do chưa xác minh bản gốc. (Phiên bản 108/TB-TCKT-2025 (176e3d5b-1147-4ecd-9c35-09c4623cc622) đang ở trạng thái CHUA_XAC_MINH theo vòng rà soát bảo mật/nguồn tài liệu.) |
| 11 | `2f6e796f` | Cú pháp chuẩn ghi nội dung chuyển khoản khi sinh viên nộp học phí qua Internet Banking là gì? | 128/HD-TCKT-2024 | Liên kết tới 128/HD-TCKT-2024 (CHUA_XAC_MINH); Q&A bị chuyển CHO_RA_SOAT trong đợt kiểm toán thanh toán chính thức UTT. (Theo UTT-OFFICIAL-TUITION-AND-PAYMENT-AUDIT.md, 128/HD-TCKT-2024 đã chuyển CHUA_XAC_MINH và 2 Q&A thanh toán chuyển CHO_RA_SOAT.) |
| 12 | `c95c5f71` | Học phí toàn khóa học đại học tại trường UTT dao động khoảng bao nhiêu tiền? | 456/TB-DHCNGTVT-TCKT | Nguồn 456/TB-DHCNGTVT-TCKT bị cô lập sang CHUA_XAC_MINH; Q&A học phí bị chuyển CHO_RA_SOAT. (Phiên bản f90dc338-6bf0-4b6d-be2b-95ba02f4c5c8 của 456/TB-DHCNGTVT-TCKT đang CHUA_XAC_MINH do thiếu PDF gốc.) |
| 14 | `8dd52f0f` | Khối ngành Kinh tế, Quản trị và Khoa học xã hội UTT có mức thu học phí bao nhiêu một tín chỉ? | 456/TB-DHCNGTVT-TCKT | Nguồn 456/TB-DHCNGTVT-TCKT bị cô lập sang CHUA_XAC_MINH; Q&A học phí bị chuyển CHO_RA_SOAT. (Phiên bản f90dc338-6bf0-4b6d-be2b-95ba02f4c5c8 của 456/TB-DHCNGTVT-TCKT đang CHUA_XAC_MINH do thiếu PDF gốc.) |
| 15 | `52e88eae` | Khối ngành Kỹ thuật - Công nghệ của UTT có mức thu học phí theo tín chỉ là bao nhiêu? | 456/TB-DHCNGTVT-TCKT | Nguồn 456/TB-DHCNGTVT-TCKT bị cô lập sang CHUA_XAC_MINH; Q&A học phí bị chuyển CHO_RA_SOAT. (Phiên bản f90dc338-6bf0-4b6d-be2b-95ba02f4c5c8 của 456/TB-DHCNGTVT-TCKT đang CHUA_XAC_MINH do thiếu PDF gốc.) |
| 16 | `111ce59e` | Lộ trình điều chỉnh tăng học phí hàng năm của UTT tuân theo quy định nào của Chính phủ? | 456/TB-DHCNGTVT-TCKT | Chuyển sang CHO_RA_SOAT khi thực hiện Phần A cô lập nguồn 456/TB-DHCNGTVT-TCKT. (Phiên bản f90dc338-6bf0-4b6d-be2b-95ba02f4c5c8 của 456/TB-DHCNGTVT-TCKT đang CHUA_XAC_MINH do thiếu PDF gốc.) |
| 17 | `910bff3c` | Mức học phí năm học 2024 - 2025 đối với tân sinh viên UTT bình quân là bao nhiêu? | 456/TB-DHCNGTVT-TCKT | Nguồn 456/TB-DHCNGTVT-TCKT bị cô lập sang CHUA_XAC_MINH; Q&A học phí bị chuyển CHO_RA_SOAT. (Phiên bản f90dc338-6bf0-4b6d-be2b-95ba02f4c5c8 của 456/TB-DHCNGTVT-TCKT đang CHUA_XAC_MINH do thiếu PDF gốc.) |
| 27 | `a0586f87` | Số tài khoản ngân hàng chính thức để sinh viên nộp học phí UTT là số nào? | 128/HD-TCKT-2024 | Liên kết tới 128/HD-TCKT-2024 (CHUA_XAC_MINH); Q&A bị chuyển CHO_RA_SOAT trong đợt kiểm toán thanh toán. (Theo UTT-OFFICIAL-TUITION-AND-PAYMENT-AUDIT.md, 128/HD-TCKT-2024 chưa được xác minh bản gốc.) |
| 29 | `050a600d` | Thí sinh trúng tuyển đại học có được bảo lưu kết quả để thực hiện nghĩa vụ quân sự không? | 1710/QĐ-ĐHCNGTVT (trích dẫn chưa đúng đối tượng) | Thiếu liên kết nguồn (nguon=[]) và thiếu văn bản Quy chế tuyển sinh để xác minh bảo lưu kết quả trúng tuyển. (Chunk 1710 tr.25 (Điều 15 Khoản 1) ghi rõ đối tượng là 'Sinh viên được xin nghỉ học tạm thời và bảo lưu kết quả đã học...'. Chưa có văn bản Quy chế tuyển sinh trong DB để xác minh thủ tục cho 'Thí sinh trúng tuyển'.) |
| 31 | `0050c98c` | Thời hạn nộp học phí học kỳ I và học kỳ II năm học 2024 - 2025 tại UTT là khi nào? | 456/TB-DHCNGTVT-TCKT | Nguồn 456/TB-DHCNGTVT-TCKT bị cô lập sang CHUA_XAC_MINH và Q&A mâu thuẫn hạn nộp học phí. (Phiên bản f90dc338-6bf0-4b6d-be2b-95ba02f4c5c8 của 456/TB-DHCNGTVT-TCKT đang CHUA_XAC_MINH; không được phép khôi phục khi chưa có thông báo chính thức.) |

---

## 5. NHÓM D – DỮ LIỆU NỘI BỘ HOẶC KHÔNG PHÙ HỢP CÔNG KHAI (7 Q&A)

| STT | Mã QA | Câu hỏi | Tài liệu liên kết | Phạm vi / Thử nghiệm | Lý do giữ cô lập |
|---:|---|---|---|---|---|
| 2 | `b1094d3b` | Những trường hợp nào cán bộ, viên chức bị hạ bậc thi đua xuống loại B hoặc loại C trong tháng? | 3318/QC-ĐHCNGTVT | `CONG_KHAI` / `thu_nghiem=False` | Thuộc tài liệu nội bộ 3318/QC-ĐHCNGTVT (NOI_BO_CAN_BO, CHUA_XAC_MINH), không phù hợp đường trả lời công khai. |
| 3 | `1a60e47c` | Quy định về thời gian làm việc hành chính và chấm công đối với cán bộ, nhân viên khối phòng ban? | 3318/QC-ĐHCNGTVT | `CONG_KHAI` / `thu_nghiem=False` | Thuộc tài liệu nội bộ 3318/QC-ĐHCNGTVT (NOI_BO_CAN_BO, CHUA_XAC_MINH), không phù hợp đường trả lời công khai. |
| 5 | `441f4c71` | Thủ tục lập hồ sơ thanh quyết toán kinh phí hội nghị, hội thảo nội bộ theo Quy chế 102? | 102/QC-DHCNGTVT-NB | `NOI_BO_CAN_BO` / `thu_nghiem=True` | Tài liệu nội bộ/thử nghiệm (NOI_BO_CAN_BO, la_thu_nghiem=True, CHUA_XAC_MINH), không phù hợp công khai cho sinh viên/tuyển sinh. |
| 6 | `f087b0ea` | Tiêu chuẩn xét thanh toán thu nhập tăng thêm cuối năm và định mức phúc lợi cơ quan theo Quy chế 102? | 102/QC-DHCNGTVT-NB | `NOI_BO_CAN_BO` / `thu_nghiem=True` | Tài liệu nội bộ/thử nghiệm (NOI_BO_CAN_BO, la_thu_nghiem=True, CHUA_XAC_MINH), không phù hợp công khai. |
| 7 | `c786aed0` | Tiêu chuẩn xếp loại thi đua viên chức hoàn thành xuất sắc nhiệm vụ (loại A) hàng tháng đối với cán bộ khối phòng ban? | 3318/QC-ĐHCNGTVT | `CONG_KHAI` / `thu_nghiem=False` | Thuộc tài liệu nội bộ 3318/QC-ĐHCNGTVT (NOI_BO_CAN_BO, CHUA_XAC_MINH), không phù hợp đường trả lời công khai. |
| 8 | `01ed2c21` | Đánh giá, xếp loại kết quả lao động hàng tháng của viên chức giảng dạy (loại A, B, C) theo tiêu chí nào? | 3318/QC-ĐHCNGTVT | `CONG_KHAI` / `thu_nghiem=False` | Thuộc tài liệu nội bộ 3318/QC-ĐHCNGTVT (NOI_BO_CAN_BO, CHUA_XAC_MINH), không phù hợp đường trả lời công khai. |
| 9 | `1116b004` | Định mức thanh toán công tác phí nội bộ cho cán bộ đi công tác ngoại tỉnh (Quy chế chi tiêu nội bộ 102)? | 102/QC-DHCNGTVT-NB | `NOI_BO_CAN_BO` / `thu_nghiem=True` | Tài liệu nội bộ/thử nghiệm (NOI_BO_CAN_BO, la_thu_nghiem=True, CHUA_XAC_MINH), không phù hợp công khai. |

---

## 6. KHUYẾN NGHỊ BƯỚC TIẾP THEO (CHỜ PHÊ DUYỆT)

1. **Không tự động thay đổi dữ liệu** trong phiên kiểm toán này.
2. Nếu được phê duyệt:
   - **Nhóm A (6 câu):** Bổ sung bản ghi liên kết `hoi_dap_nguon` tới `1710/QĐ-ĐHCNGTVT` (và `368/QĐ-ĐHCNGTVT` với câu `#21`), sau đó chuyển `CON_HIEU_LUC`.
   - **Nhóm B (12 câu):** Cập nhật `cau_tra_loi` theo đề xuất bám sát nguồn trên staging, gắn `hoi_dap_nguon` và kiểm tra lại trước khi chuyển `CON_HIEU_LUC`.
   - **Nhóm C (11 câu):** Tiếp tục giữ `CHO_RA_SOAT` cho đến khi có PDF gốc xác minh (`108`, `128`, `456`, Quy chế tuyển sinh, văn bản văn bằng).
   - **Nhóm D (7 câu):** Tiếp tục giữ cô lập khỏi đường trả lời công khai.
