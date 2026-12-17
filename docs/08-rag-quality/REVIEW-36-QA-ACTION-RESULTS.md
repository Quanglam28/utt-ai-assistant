# BÁO CÁO KẾT QUẢ THỰC HIỆN CÓ ĐIỀU KIỆN – XỬ LÝ 36 Q&A (`CHO_RA_SOAT`)

> **Phạm vi thực hiện:** Chỉ thao tác trên PostgreSQL staging `127.0.0.1:5435/utt_ai_assistant_staging`. Không sửa `du_lieu/kho_hoi_dap.json`, không sửa production, mã nguồn backend RAG, cấu hình offline (`BAT_LLM=False`, `FAISS_ACTIVE=False`, `BAT_SUBCHUNK_DIEU=False`), hay các tài liệu đang cô lập (`108`, `128`, `456`, `3318`, `102`).

---

## 1. SNAPSHOT TRƯỚC / SAU & TỔNG QUAN THAY ĐỔI

| Chỉ số | Trước khi xử lý | Sau khi xử lý | Ghi chú |
|---|---:|---:|---|
| Q&A `CON_HIEU_LUC` | **114** | **116** | Chỉ khôi phục **2 câu** (`#13`, `#32`) sau khi đạt kiểm thử & citation |
| Q&A `CHO_RA_SOAT` | **36** | **34** | Còn **34 câu** chờ phê duyệt / chờ tài liệu gốc / giữ cô lập |
| `du_lieu/kho_hoi_dap.json` SHA-256 | `960a55fd8b70d36d...` | Khớp 100% (`True`) | Không thay đổi dữ liệu gốc |
| Tài liệu cô lập (`108, 128, 456, 3318, 102`) | `CHUA_XAC_MINH` | `CHUA_XAC_MINH` | Không quay lại đường trả lời công khai |

Tệp bảng đối chiếu sau xử lý: [`REVIEW-36-QA-AFTER.csv`](./REVIEW-36-QA-AFTER.csv).

---

## 2. NHÓM A – KẾT QUẢ XỬ LÝ & ĐỀ XUẤT BỔ SUNG

### 2.1. Hai câu được phê duyệt có điều kiện (`#13`, `#32`) — ĐÃ GẮN NGUỒN, ĐẠT KIỂM THỬ & KHÔI PHỤC `CON_HIEU_LUC`

| STT | Mã QA | Trạng thái sau | Tài liệu & Phạm vi khóa | `ma_doan` đã gắn vào `hoi_dap_nguon` | Kết quả kiểm thử (`QA_EXACT`, `QA_FUZZY`, `PARAPHRASE`) |
|---:|---|---|---|---|---|
| **13** | `ac23ef00-476e-453b-a044-3fa72c11e6ad` | `CON_HIEU_LUC` | `1710/QĐ-ĐHCNGTVT` (áp dụng từ K75 về sau; đồng bộ quy tắc F < 4,0 với `368` tr.2) | `f9c22986-62ed-4320-9307-a7e2b5ae04da` (tr.19), `9272a128-bfc7-484b-8fcb-6ccec511e440` (tr.15), `64d8903f-b526-4e0d-bcd1-fbf56cb71bf6` (tr.21), `b6f0623f-55e0-4059-9734-d6c5baef0b6a` (tr.4) | **PASS 3/3** — Trả đúng câu trả lời + truy xuất thật `ma_doan=f9c22986-62ed-4320-9307-a7e2b5ae04da` |
| **32** | `2265f844-6cc5-412a-a3b7-8efdaa93be73` | `CON_HIEU_LUC` | `1710/QĐ-ĐHCNGTVT` Điều 7 Khoản 3 (tr.8, áp dụng từ K75 về sau) | `18f4b794-1d1d-4520-8b2d-1640436a9f4e` (tr.8) | **PASS 3/3** — Trả đúng `02 tuần` / `01 tuần` + truy xuất thật `ma_doan=18f4b794-1d1d-4520-8b2d-1640436a9f4e` (`so_trang=8`) |

### 2.2. Bốn câu Nhóm A CHƯA phê duyệt khôi phục (`#20, #21, #30, #33`) — GIỮ `CHO_RA_SOAT` & ĐỀ XUẤT SỬA

1. **#20 (`da390703-...`) — Cảnh báo kết quả học tập:**
   - **Trạng thái hiện tại:** Giữ `CHO_RA_SOAT`.
   - **Nguồn chính xác (`ma_doan`):** `20692b50-75c7-437b-8666-36af7d5b4dd4` (`1710/QĐ-ĐHCNGTVT`, Điều 11 Khoản 1, tr.22); cần phân biệt với `0bae6ed7-85f1-4a9f-a73f-15c5838cf1a3` (`368/QĐ-ĐHCNGTVT`, Điều 18 Khoản 1, tr.3 cho khóa trước K75).
   - **Đề xuất sửa (chờ duyệt):** Bổ sung đầy đủ mức cảnh báo theo thời lượng chương trình trong Điều 11 Khoản 1 `1710`: tối đa **04 lần** đối với CTĐT chuẩn **<= 4 năm**, **05 lần** đối với CTĐT chuẩn **4,5 đến 5 năm**, và **không quá 02 lần liên tiếp**; đồng thời ghi rõ `1710` áp dụng từ khóa 75 về sau (các khóa trước theo Điều 18 `368`: GPA HK < 1,00 ở HK đầu hoặc < 1,20 ở các HK tiếp theo, hoặc nợ > 24 tín chỉ).

2. **#21 (`4a08050d-...`) — Số tín chỉ tối thiểu/tối đa trong học kỳ chính:**
   - **Trạng thái hiện tại:** Giữ `CHO_RA_SOAT`.
   - **Nguồn chính xác (`ma_doan`):** `18f4b794-1d1d-4520-8b2d-1640436a9f4e` (`1710/QĐ-ĐHCNGTVT`, Điều 7 Khoản 2, tr.8) và `6cd0834d-3d41-4f0b-8096-1c6617fffc8f` (`368/QĐ-ĐHCNGTVT`, Điều 6 Khoản 1–2, tr.1).
   - **Đề xuất sửa (chờ duyệt):** Phân biệt rõ theo mốc khóa học chính thức: **Từ khóa 75 về sau** (`1710` Điều 7 Khoản 2): tối thiểu `2/3` (trừ HK cuối khóa), tối đa `3/2` khối lượng TB một học kỳ chuẩn; **Các khóa trước khóa 75** (`368` Điều 6 Khoản 1–2): tối thiểu **14 tín chỉ**, tối đa **24 tín chỉ** (CPA >= 3,20 được đăng ký tối đa **28 tín chỉ**). Sửa lại cách ghi cũ *"trước năm 2024"* thành mốc khóa 75 cho chuẩn xác theo Điều 2 QĐ 1710.

3. **#30 (`56911e66-...`) — Thời gian nghỉ học tạm thời (bảo lưu):**
   - **Trạng thái hiện tại:** Giữ `CHO_RA_SOAT`.
   - **Nguồn chính xác (`ma_doan`):** `d4429c00-c0bb-499f-8847-eb4b0cd73ba6` (`1710/QĐ-ĐHCNGTVT`, Điều 15 Khoản 2, tr.25) và `0b6f5a2b-1361-4b3b-ab57-96c39ad2131b` / tr.3 (`Điều 2 Khoản 5`).
   - **Đề xuất sửa (chờ duyệt):** Nêu rõ Điều 15 Khoản 2 QĐ `1710` **không quy định riêng một số năm/học kỳ tối đa cho việc nghỉ bảo lưu**, mà quy định: *thời gian nghỉ học tạm thời vì nhu cầu cá nhân phải được tính vào thời gian học chính thức quy định tại Khoản 5 Điều 2* (tức tổng thời gian hoàn thành khóa học không vượt quá 02 lần thời gian KHHT chuẩn toàn khóa). Không đồng nhất giới hạn học tập toàn khóa là giới hạn nghỉ bảo lưu riêng; bỏ câu suy diễn về nghĩa vụ quân sự nếu không trích nguyên văn cơ sở.

4. **#33 (`cb34050e-...`) — Điều kiện công nhận tốt nghiệp:**
   - **Trạng thái hiện tại:** Giữ `CHO_RA_SOAT`.
   - **Nguồn chính xác (`ma_doan`):** `0f812d74-4a47-43ee-baa6-1cab80729915` (`1710/QĐ-ĐHCNGTVT`, Điều 14 Khoản 2, tr.23–24).
   - **Đề xuất sửa (chờ duyệt):** Bám sát nguyên văn Điều 14 Khoản 2 QĐ `1710`: (a) Tích lũy đủ học phần, số tín chỉ và nội dung bắt buộc, đạt chuẩn đầu ra CTĐT: **đạt các học phần và được cấp chứng chỉ Giáo dục Quốc phòng - An ninh**, **đạt các học phần Giáo dục thể chất** (quy chế không ghi "chứng chỉ GDTC"), đạt chuẩn đầu ra ngoại ngữ, tin học; (b) ĐTBCTL toàn khóa từ trung bình trở lên; (c) Không bị truy cứu TNHS hoặc đang bị kỷ luật đình chỉ học tập; (d) Có đơn gửi Phòng Khảo thí và ĐBCLĐT nếu đủ điều kiện tốt nghiệp sớm hoặc muộn so với thời gian thiết kế của khóa học.

---

## 3. NHÓM B – 12 Q&A ĐÃ CẬP NHẬT NỘI DUNG TRÊN STAGING (GIỮ `CHO_RA_SOAT`)

Toàn bộ 12 câu Nhóm B đã được cập nhật `cau_tra_loi` trên PostgreSQL staging, ghi đầy đủ nội dung cũ & mới vào bảng `lich_su_cap_nhat_hoi_dap`, và **bắt buộc giữ nguyên trạng thái `CHO_RA_SOAT`** (chưa chuyển `CON_HIEU_LUC`).

### #10 (`dea7c68a-59cc-402c-b180-36f26edb0257`) — Các đợt xét tốt nghiệp trong một năm học tại UTT diễn ra vào những tháng nào?
- **Trạng thái sau cập nhật:** `CHO_RA_SOAT` (giữ nguyên chờ phê duyệt bước tiếp theo)
- **Nguồn đối chiếu:** 1710/QĐ-ĐHCNGTVT — Điều 14 Khoản 1 (tr.23)
- **Lý do sửa (`lich_su_cap_nhat_hoi_dap`):** Rà soát Nhóm B #10: Bỏ chi tiết suy diễn tháng 3, 6, 9, 12 và Phòng Đào tạo công bố không có trong Điều 14 Khoản 1 QĐ 1710.
- **Nội dung cũ:** Căn cứ theo Điều 14 Khoản 1 Quyết định 1710/QĐ-ĐHCNGTVT, theo kế hoạch đào tạo hàng năm, Nhà trường tổ chức xét tốt nghiệp tối thiểu 04 đợt trong năm học cho sinh viên (thường diễn ra vào các tháng 3, 6, 9 và 12). Lịch xét cụ thể từng đợt được Phòng Đào tạo công bố trước mỗi học kỳ trên cổng thông tin đào tạo.
- **Nội dung mới trên staging:**

  > Căn cứ Điều 14 Khoản 1 Quy chế đào tạo 1710/QĐ-ĐHCNGTVT (áp dụng từ khóa 75 trở về sau), theo kế hoạch đào tạo hàng năm, Nhà trường tổ chức xét tốt nghiệp tối thiểu 4 đợt cho sinh viên. Quy chế không quy định cố định các tháng xét tốt nghiệp; thời gian cụ thể từng đợt thực hiện theo kế hoạch đào tạo hàng năm của Nhà trường.

### #18 (`e26da540-1606-4030-bde2-1269a3b7f8dc`) — Nhà trường có gửi thông báo kết quả học tập hoặc cảnh báo học vụ về cho gia đình không?
- **Trạng thái sau cập nhật:** `CHO_RA_SOAT` (giữ nguyên chờ phê duyệt bước tiếp theo)
- **Nguồn đối chiếu:** 1710/QĐ-ĐHCNGTVT — Điều 11 Khoản 3 (tr.22)
- **Lý do sửa (`lich_su_cap_nhat_hoi_dap`):** Rà soát Nhóm B #18: Bỏ nội dung suy diễn gửi văn bản/tin nhắn về gia đình; nêu rõ quy chế không đề cập thay vì tự kết luận.
- **Nội dung cũ:** Có. Căn cứ theo Điều 11 Khoản 3 Quyết định 1710/QĐ-ĐHCNGTVT, sau mỗi học kỳ, Phòng Đào tạo phối hợp với các Khoa/Viện công bố kết quả học tập và thông báo danh sách sinh viên bị cảnh báo học tập hoặc buộc thôi học trên cổng thông tin đào tạo; đồng thời gửi thông báo cảnh báo học vụ bằng văn bản hoặc tin nhắn điện tử về cho gia đình sinh viên để cùng phối hợp đôn đốc, hỗ trợ sinh viên học tập.
- **Nội dung mới trên staging:**

  > Theo Điều 11 Khoản 3 Quy chế đào tạo 1710/QĐ-ĐHCNGTVT (áp dụng từ khóa 75 trở về sau), đối với trường hợp sinh viên bị buộc thôi học, Phòng Đào tạo có nhiệm vụ trình Hiệu trưởng ra Quyết định thôi học, thông báo tới tài khoản cá nhân của sinh viên, các khoa, viện và thông báo tới các sinh viên bị buộc thôi học thuộc khoa, viện quản lý. Quy chế 1710/QĐ-ĐHCNGTVT không đề cập đến việc gửi thông báo kết quả học tập hoặc cảnh báo học vụ về cho gia đình sinh viên.

### #19 (`3ad10334-d677-4a95-a584-c47db43eaf95`) — Sau khi tốt nghiệp bao lâu thì sinh viên UTT được nhận Bằng cử nhân/kỹ sư chính thức?
- **Trạng thái sau cập nhật:** `CHO_RA_SOAT` (giữ nguyên chờ phê duyệt bước tiếp theo)
- **Nguồn đối chiếu:** 1710/QĐ-ĐHCNGTVT — Điều 14 Khoản 3 (tr.24)
- **Lý do sửa (`lich_su_cap_nhat_hoi_dap`):** Rà soát Nhóm B #19: Sửa sai thời hạn '1-2 tuần'/'30-75 ngày' thành 'trong thời hạn 03 tháng' và nêu rõ mốc bắt đầu tính theo Điều 14 Khoản 3.
- **Nội dung cũ:** Căn cứ theo Điều 14 Quyết định 1710/QĐ-ĐHCNGTVT và quy định của Bộ GD&ĐT, trong thời gian từ 1 đến 2 tuần sau khi có Quyết định công nhận tốt nghiệp, sinh viên được cấp Giấy chứng nhận tốt nghiệp tạm thời. Bằng tốt nghiệp chính thức được cấp phát tại Lễ bế giảng trao bằng tốt nghiệp hoặc nhận tại Phòng Đào tạo trong thời hạn 30 đến 75 ngày kể từ ngày ban hành Quyết định tốt nghiệp.
- **Nội dung mới trên staging:**

  > Căn cứ Điều 14 Khoản 3 Quy chế đào tạo 1710/QĐ-ĐHCNGTVT (áp dụng từ khóa 75 trở về sau), những sinh viên đủ điều kiện tốt nghiệp được Hiệu trưởng ra quyết định công nhận tốt nghiệp và cấp bằng tốt nghiệp trong thời hạn 03 tháng tính từ thời điểm sinh viên đáp ứng đầy đủ điều kiện tốt nghiệp và hoàn thành các nghĩa vụ với Nhà trường.

### #22 (`df6b864a-39ba-4df5-8ac2-fced15d42e00`) — Sinh viên bị buộc thôi học trong những trường hợp cụ thể nào theo quy chế tín chỉ UTT?
- **Trạng thái sau cập nhật:** `CHO_RA_SOAT` (giữ nguyên chờ phê duyệt bước tiếp theo)
- **Nguồn đối chiếu:** 1710/QĐ-ĐHCNGTVT — Điều 11 Khoản 2 (tr.22)
- **Lý do sửa (`lich_su_cap_nhat_hoi_dap`):** Rà soát Nhóm B #22: Sửa trích dẫn Điều 11 Khoản 2 (chỉ có điểm a, b; kỷ luật thuộc Điều 20) và bổ sung mức quá 05 lần với CTĐT 4,5–5 năm.
- **Nội dung cũ:** Căn cứ theo Điều 11 Khoản 2 Quyết định 1710/QĐ-ĐHCNGTVT, sinh viên bị buộc thôi học nếu thuộc một trong các trường hợp: a) Có số lần cảnh báo kết quả học tập vượt quá giới hạn (quá 04 lần hoặc quá 02 lần liên tiếp); b) Vượt quá thời gian tối đa được phép học tập theo quy định tại Khoản 5 Điều 2 (vượt quá 2 lần thời gian theo kế hoạch chuẩn toàn khóa); c) Bị kỷ luật ở mức buộc thôi học theo quy chế công tác sinh viên.
- **Nội dung mới trên staging:**

  > Căn cứ Điều 11 Khoản 2 Quy chế đào tạo 1710/QĐ-ĐHCNGTVT (áp dụng từ khóa 75 trở về sau), sinh viên bị buộc thôi học nếu rơi vào một trong các trường hợp: a) Có số lần cảnh báo kết quả học tập vượt quá giới hạn theo Điều 11 Khoản 1 (quá 04 lần đối với chương trình đào tạo có kế hoạch học tập chuẩn toàn khóa từ 4 năm trở xuống, quá 05 lần đối với chương trình từ 4,5 năm đến 5 năm, hoặc quá 02 lần liên tiếp); b) Vượt quá thời gian tối đa được phép học tại Trường theo Khoản 5 Điều 2 (vượt quá 02 lần thời gian theo kế hoạch học tập chuẩn toàn khóa, có giảm trừ tương ứng với khối lượng được miễn trừ đối với sinh viên liên thông). Ngoài ra, các trường hợp vi phạm kỷ luật dẫn đến buộc thôi học được quy định riêng tại Điều 20 của Quy chế.

### #23 (`ee49ba6a-302a-4636-97a9-1e5dac2de55e`) — Sinh viên cần nộp những giấy tờ gì để hoàn thiện hồ sơ xét tốt nghiệp ra trường?
- **Trạng thái sau cập nhật:** `CHO_RA_SOAT` (giữ nguyên chờ phê duyệt bước tiếp theo)
- **Nguồn đối chiếu:** 1710/QĐ-ĐHCNGTVT — Điều 14 Khoản 2 (tr.23–24)
- **Lý do sửa (`lich_su_cap_nhat_hoi_dap`):** Rà soát Nhóm B #23: Phân biệt điều kiện xét tốt nghiệp với yêu cầu nộp đơn xét sớm/muộn, bỏ checklist giấy tờ suy diễn (MOS, IC3, xác nhận TCKT).
- **Nội dung cũ:** Căn cứ theo Điều 14 Quyết định 1710/QĐ-ĐHCNGTVT, sinh viên chuẩn bị hồ sơ xét tốt nghiệp gồm: Đơn đề nghị xét tốt nghiệp (nếu xét trước hạn hoặc đợt bổ sung), chứng chỉ chuẩn đầu ra Ngoại ngữ (TOEIC, IELTS...), chứng chỉ Chuẩn đầu ra Tin học (MOS, IC3, CNTT cơ bản), chứng chỉ GDQP-AN, chứng chỉ GDTC, giấy xác nhận hoàn thành học phí từ Phòng TCKT và kiểm tra thông tin cá nhân trên cổng đào tạo.
- **Nội dung mới trên staging:**

  > Quy chế đào tạo 1710/QĐ-ĐHCNGTVT (Điều 14 Khoản 2, trang 23–24) quy định các điều kiện công nhận tốt nghiệp (tích lũy đủ học phần và số tín chỉ, ĐTBCTL toàn khóa từ trung bình trở lên, đạt chuẩn đầu ra ngoại ngữ và tin học, đạt các học phần và được cấp chứng chỉ GDQP-AN, đạt các học phần GDTC, không bị truy cứu trách nhiệm hình sự hoặc kỷ luật đình chỉ học tập) chứ không liệt kê một danh mục hồ sơ giấy tờ chung cho mọi sinh viên. Riêng trường hợp đủ điều kiện tốt nghiệp sớm hoặc muộn so với thời gian thiết kế của khóa học, sinh viên phải có đơn gửi Phòng Khảo thí và Đảm bảo chất lượng đào tạo đề nghị được xét tốt nghiệp (Điều 14 Khoản 2 Điểm d).

### #24 (`a8684a92-f6a6-4738-84dd-a1f173023e1b`) — Sinh viên muốn chuyển ngành học trong trường UTT cần thỏa mãn những điều kiện gì?
- **Trạng thái sau cập nhật:** `CHO_RA_SOAT` (giữ nguyên chờ phê duyệt bước tiếp theo)
- **Nguồn đối chiếu:** 1710/QĐ-ĐHCNGTVT — Điều 16 Khoản 1 & Khoản 4 (tr.25–26)
- **Lý do sửa (`lich_su_cap_nhat_hoi_dap`):** Rà soát Nhóm B #24: Sửa thẩm quyền đồng ý (Trưởng phòng Đào tạo, người phụ trách phân hiệu, Hiệu trưởng) và bổ sung điều kiện tại điểm a, c Điều 16 Khoản 1.
- **Nội dung cũ:** Căn cứ theo Điều 16 Khoản 1 Quyết định 1710/QĐ-ĐHCNGTVT, sinh viên được xem xét chuyển sang học ngành khác khi đáp ứng các điều kiện: a) Không đang là sinh viên năm thứ nhất hoặc năm cuối khóa; b) Điểm trúng tuyển đầu vào của sinh viên không thấp hơn điểm chuẩn trúng tuyển của ngành chuyển đến trong cùng khóa tuyển sinh; c) Đạt điều kiện trúng tuyển của ngành chuyển đến; d) Được sự đồng ý của Trưởng khoa tiếp nhận và Hiệu trưởng phê duyệt.
- **Nội dung mới trên staging:**

  > Căn cứ Điều 16 Khoản 1 và Khoản 4 Quy chế đào tạo 1710/QĐ-ĐHCNGTVT (áp dụng từ khóa 75 trở về sau), sinh viên được xem xét chuyển sang học một chương trình, ngành đào tạo hoặc cơ sở khác của Trường khi đáp ứng đủ các điều kiện: a) Không đang là sinh viên trình độ năm thứ nhất hoặc năm cuối khóa, không thuộc diện bị xem xét buộc thôi học và còn đủ thời gian học tập theo Khoản 5 Điều 2; b) Đạt điều kiện trúng tuyển của chương trình, ngành đào tạo, cơ sở đào tạo hoặc Phân hiệu cần chuyển đến trong cùng khóa tuyển sinh; c) Nơi chuyển đến có đủ điều kiện bảo đảm chất lượng, chưa vượt quá năng lực đào tạo theo quy định hiện hành của Bộ GD-ĐT; d) Được sự đồng ý của Trưởng phòng Đào tạo, người phụ trách phân hiệu (nơi chuyển đi và chuyển đến) và của Hiệu trưởng. Sinh viên có nguyện vọng phải viết đơn kèm hồ sơ (nếu có) gửi Hiệu trưởng (thông qua Phòng Đào tạo).

### #25 (`1bb98959-1553-49a2-a0fb-ce4c36a4d4fe`) — Sinh viên muốn đăng ký học cùng lúc hai chương trình (song bằng) cần tiêu chuẩn học lực gì?
- **Trạng thái sau cập nhật:** `CHO_RA_SOAT` (giữ nguyên chờ phê duyệt bước tiếp theo)
- **Nguồn đối chiếu:** 1710/QĐ-ĐHCNGTVT — Điều 18 Khoản 2 (tr.27)
- **Lý do sửa (`lich_su_cap_nhat_hoi_dap`):** Rà soát Nhóm B #25: Sửa đúng mốc 'được xếp trình độ năm thứ hai' và bổ sung điều kiện ngưỡng bảo đảm chất lượng của CT2 tại Điều 18 Khoản 2a.
- **Nội dung cũ:** Căn cứ theo Điều 18 Khoản 2 Quyết định 1710/QĐ-ĐHCNGTVT, sinh viên được đăng ký học thêm chương trình thứ hai khi đã hoàn thành năm học thứ nhất của chương trình thứ nhất và: a) Xếp loại học lực tính theo điểm trung bình tích lũy đạt từ Khá trở lên (GPA >= 2.50) và không thuộc diện cảnh báo kết quả học tập; hoặc b) Xếp loại học lực Trung bình (GPA >= 2.00) và thỏa mãn điều kiện trúng tuyển của chương trình thứ hai trong năm tuyển sinh.
- **Nội dung mới trên staging:**

  > Căn cứ Điều 18 Khoản 2 Quy chế đào tạo 1710/QĐ-ĐHCNGTVT (áp dụng từ khóa 75 trở về sau), sinh viên được đăng ký học chương trình thứ hai sớm nhất khi đã được xếp trình độ năm thứ hai của chương trình thứ nhất và tại thời điểm đăng ký đáp ứng 01 trong 02 điều kiện: a) Học lực tính theo điểm trung bình tích lũy xếp loại khá trở lên và đáp ứng ngưỡng bảo đảm chất lượng của chương trình thứ hai trong năm tuyển sinh; hoặc b) Học lực tính theo điểm trung bình tích lũy xếp loại trung bình và đáp ứng điều kiện trúng tuyển của chương trình thứ hai trong năm tuyển sinh.

### #26 (`07185dd2-2d22-4869-91a7-ac3b06b21355`) — Sinh viên xếp loại học lực yếu chỉ được đăng ký tối đa bao nhiêu tín chỉ trong học kỳ tiếp theo?
- **Trạng thái sau cập nhật:** `CHO_RA_SOAT` (giữ nguyên chờ phê duyệt bước tiếp theo)
- **Nguồn đối chiếu:** 1710/QĐ-ĐHCNGTVT — Điều 7 Khoản 2 (tr.8); 368/QĐ-ĐHCNGTVT — Điều 6 Khoản 3 (tr.1)
- **Lý do sửa (`lich_su_cap_nhat_hoi_dap`):** Rà soát Nhóm B #26: Phân biệt rõ học lực yếu, cảnh báo học vụ và quy chế theo khóa 1710 (K75+) vs 368 (khóa trước K75).
- **Nội dung cũ:** Căn cứ theo Điều 7 Khoản 2 và Điều 11 Quyết định 1710/QĐ-ĐHCNGTVT, sinh viên có học lực yếu hoặc bị cảnh báo học tập được cố vấn học tập hướng dẫn đăng ký khối lượng học tập phù hợp, không vượt quá khối lượng trung bình theo kế hoạch học tập chuẩn để tập trung cải thiện kết quả học tập. (Theo quy chế cũ trước 2024, sinh viên học lực yếu bị giới hạn tối đa 14 tín chỉ).
- **Nội dung mới trên staging:**

  > Cần phân biệt theo khóa tuyển sinh và tình trạng học vụ: (1) Theo Điều 7 Khoản 2 Quy chế đào tạo 1710/QĐ-ĐHCNGTVT (áp dụng từ khóa 75 trở về sau), quy chế không quy định trần tín chỉ riêng cho sinh viên xếp loại học lực yếu (Điều 10 Khoản 4: ĐTB từ 1,00 đến cận 2,00) hay bị cảnh báo học tập; khối lượng đăng ký chung mỗi học kỳ chính tối thiểu không ít hơn 2/3 (trừ học kỳ cuối khóa) và tối đa không vượt quá 3/2 khối lượng trung bình một học kỳ theo kế hoạch học tập chuẩn. (2) Theo Điều 6 Khoản 3 Quy chế 368/QĐ-ĐHCNGTVT (áp dụng cho các khóa trước khóa 75), giới hạn tối thiểu 10 tín chỉ và tối đa 14 tín chỉ trong học kỳ chính được áp dụng đối với sinh viên đang bị cảnh báo học vụ (không quy định chung cho mọi trường hợp học lực yếu chưa bị cảnh báo).

### #28 (`ead23672-c7e4-4078-9924-6c39a6cf382a`) — Thang điểm đánh giá học phần tại UTT được quy đổi giữa điểm 10, điểm chữ và thang điểm 4 như thế nào?
- **Trạng thái sau cập nhật:** `CHO_RA_SOAT` (giữ nguyên chờ phê duyệt bước tiếp theo)
- **Nguồn đối chiếu:** 1710/QĐ-ĐHCNGTVT — Điều 9 Khoản 3.4 (tr.15) & Điều 10 Khoản 2 (tr.21)
- **Lý do sửa (`lich_su_cap_nhat_hoi_dap`):** Rà soát Nhóm B #28: Sửa toàn bộ 6 mốc ranh giới thang điểm 10 (B+, B, C+, C, D+, D) theo Điều 9 Khoản 3.4 trang 15 QĐ 1710.
- **Nội dung cũ:** Căn cứ theo Điều 9 Khoản 3 Điểm 3.4 Quyết định 1710/QĐ-ĐHCNGTVT, điểm học phần tính theo thang điểm 10 được quy đổi sang điểm chữ và thang điểm 4 như sau: A (8.5-10.0: 4.0), B+ (7.8-8.4: 3.5), B (7.0-7.7: 3.0), C+ (6.3-6.9: 2.5), C (5.5-6.2: 2.0), D+ (4.8-5.4: 1.5), D (4.0-4.7: 1.0), F (dưới 4.0: 0.0, không đạt, phải học lại).
- **Nội dung mới trên staging:**

  > Căn cứ Điều 9 Khoản 3.4 (trang 15) và Điều 10 Khoản 2 (trang 21) Quy chế đào tạo 1710/QĐ-ĐHCNGTVT (áp dụng từ khóa 75 trở về sau), thang điểm đánh giá học phần được quy đổi như sau:
  > - A: từ 8,5 đến 10,0 -> 4,0
  > - B+: từ 8,0 đến 8,4 -> 3,5
  > - B: từ 7,0 đến 7,9 -> 3,0
  > - C+: từ 6,0 đến 6,9 -> 2,5
  > - C: từ 5,5 đến 5,9 -> 2,0
  > - D+: từ 5,0 đến 5,4 -> 1,5
  > - D: từ 4,0 đến 4,9 -> 1,0
  > - F (không đạt): dưới 4,0 -> 0,0.
  > Ngoài ra, các học phần Giáo dục Quốc phòng - An ninh và Giáo dục thể chất áp dụng điểm P (từ 5,0 trở lên, không tính vào điểm trung bình học tập).

### #34 (`5db03556-61e1-4eeb-b17d-a4ba2b620733`) — Điều kiện để sinh viên được xin nghỉ học tạm thời (bảo lưu kết quả học tập) tại UTT là gì?
- **Trạng thái sau cập nhật:** `CHO_RA_SOAT` (giữ nguyên chờ phê duyệt bước tiếp theo)
- **Nguồn đối chiếu:** 1710/QĐ-ĐHCNGTVT — Điều 15 Khoản 1 (tr.25)
- **Lý do sửa (`lich_su_cap_nhat_hoi_dap`):** Rà soát Nhóm B #34: Loại bỏ điều kiện GPA >= 2.00 không có nguồn tại Điều 15 Khoản 1d QĐ 1710.
- **Nội dung cũ:** Căn cứ theo Điều 15 Khoản 1 Quyết định 1710/QĐ-ĐHCNGTVT, sinh viên được xin nghỉ học tạm thời và bảo lưu kết quả trong các trường hợp: a) Được điều động vào lực lượng vũ trang; b) Được điều động đại diện quốc gia tham dự các hoạt động quốc tế; c) Bị ốm, thai sản hoặc tai nạn có chỉ định nghỉ của cơ sở y tế; d) Nghỉ vì nhu cầu cá nhân (phải học ít nhất 01 học kỳ tại trường, đạt điểm GPA >= 2.00 và không thuộc diện bị buộc thôi học hoặc xem xét kỷ luật).
- **Nội dung mới trên staging:**

  > Căn cứ Điều 15 Khoản 1 Quy chế đào tạo 1710/QĐ-ĐHCNGTVT (áp dụng từ khóa 75 trở về sau), sinh viên được xin nghỉ học tạm thời và bảo lưu kết quả đã học trong các trường hợp: a) Được điều động vào lực lượng vũ trang; b) Được cơ quan có thẩm quyền điều động, đại diện quốc gia tham dự các kỳ thi, giải đấu quốc tế; c) Bị ốm, thai sản hoặc tai nạn phải điều trị thời gian dài có chứng nhận của cơ sở khám bệnh, chữa bệnh có thẩm quyền theo quy định của Bộ Y tế; d) Vì lý do cá nhân khác nhưng phải học tối thiểu 01 học kỳ tại Trường và không thuộc các trường hợp bị xem xét buộc thôi học hoặc xem xét kỷ luật (quy chế không đặt điều kiện GPA >= 2,00).

### #35 (`4c2cf9a4-e070-44ad-b7f7-4109df926c25`) — Điều kiện để sinh viên được đăng ký học cải thiện điểm học phần tại UTT là gì?
- **Trạng thái sau cập nhật:** `CHO_RA_SOAT` (giữ nguyên chờ phê duyệt bước tiếp theo)
- **Nguồn đối chiếu:** 1710/QĐ-ĐHCNGTVT — Điều 9 Khoản 5b (tr.19)
- **Lý do sửa (`lich_su_cap_nhat_hoi_dap`):** Rà soát Nhóm B #35: Sửa giới hạn 'thời gian học tập tối đa toàn khóa' thành 'thời gian theo kế hoạch học tập chuẩn toàn khóa' theo Điều 9 Khoản 5b.
- **Nội dung cũ:** Căn cứ theo Điều 9 Khoản 5 Điểm b Quyết định 1710/QĐ-ĐHCNGTVT, sinh viên đã có điểm học phần đạt (điểm D trở lên) được phép đăng ký học cải thiện điểm để nâng cao điểm trung bình chung tích lũy. Khi học cải thiện, kết quả cao nhất trong các lần học sẽ được chọn để tính điểm tích lũy chính thức. Việc học cải thiện phải bảo đảm không vượt quá thời gian học tập tối đa toàn khóa.
- **Nội dung mới trên staging:**

  > Căn cứ Điều 9 Khoản 5 Điểm b Quy chế đào tạo 1710/QĐ-ĐHCNGTVT (áp dụng từ khóa 75 trở về sau), sinh viên đã có điểm học phần đạt được đăng ký học cải thiện để cải thiện điểm trung bình chung tích lũy nhưng phải đảm bảo không vượt quá thời gian theo kế hoạch học tập chuẩn toàn khóa. Kết quả cao nhất trong các lần học sẽ được chọn để tính vào điểm trung bình chung tích lũy (riêng điểm trung bình chung học kỳ để xét học bổng, khen thưởng chỉ tính theo điểm học phần ở lần học thứ nhất theo Khoản 3.6 Điều 9).

### #36 (`199c133b-47c5-4396-b45b-5909fe80a916`) — Điểm tổng hợp học phần tại UTT gồm những cột điểm thành phần nào và có tỷ lệ trọng số ra sao?
- **Trạng thái sau cập nhật:** `CHO_RA_SOAT` (giữ nguyên chờ phê duyệt bước tiếp theo)
- **Nguồn đối chiếu:** 1710/QĐ-ĐHCNGTVT — Điều 9 Khoản 3.1, 3.2, 3.3 & Lưu ý (tr.14–15)
- **Lý do sửa (`lich_su_cap_nhat_hoi_dap`):** Rà soát Nhóm B #36: Sửa đúng định nghĩa ĐKT (điểm thi/bảo vệ kết thúc học phần, điều kiện xếp loại đạt) và công thức trọng số theo Điều 9 Khoản 3 QĐ 1710.
- **Nội dung cũ:** Căn cứ theo Điều 9 Khoản 1 và Khoản 3 Quyết định 1710/QĐ-ĐHCNGTVT, điểm học phần bao gồm: Điểm đánh giá bộ phận (điểm chuyên cần, bài tập, kiểm tra định kỳ) và Điểm thi kết thúc học phần. Tỷ lệ trọng số cụ thể của từng điểm thành phần được quy định trong Đề cương chi tiết học phần, trong đó điểm thi kết thúc học phần thường chiếm tỷ trọng từ 50% đến 60%. Điểm kiểm tra định kỳ ĐKT phải đạt từ 2.0 trở lên mới đủ điều kiện dự thi kết thúc học phần.
- **Nội dung mới trên staging:**

  > Căn cứ Điều 9 Khoản 1 và Khoản 3 Quy chế đào tạo 1710/QĐ-ĐHCNGTVT (áp dụng từ khóa 75 trở về sau), sinh viên được đánh giá qua tối thiểu 02 điểm thành phần (học phần nhỏ hơn 02 tín chỉ có thể có 01 điểm) với công thức trọng số như sau:
  > - Học phần chỉ có lý thuyết hoặc có cả lý thuyết và thực hành, thí nghiệm, thảo luận...: Điểm học phần = 0,2*ĐCC + 0,3*ĐQT + 0,5*ĐKT (ĐCC: điểm chuyên cần; ĐQT: điểm trung bình cộng các điểm kiểm tra thường xuyên/giữa học phần/thực hành/bài tập lớn...; ĐKT: điểm thi kết thúc học phần).
  > - Học phần thực hành, thí nghiệm, tham quan trải nghiệm, nhập môn tìm hiểu ngành, đề án/đồ án môn học, đồ án/khóa luận tốt nghiệp: Điểm học phần = 0,3*ĐQT + 0,7*ĐKT (nếu gắn với doanh nghiệp: 0,5*ĐQT + 0,5*ĐKT; ĐKT là điểm bảo vệ/chấm báo cáo kết thúc học phần).
  > Điểm học phần chỉ được xếp loại đạt khi ĐKT >= 2,0 (thang điểm 10); nếu ĐKT < 2,0 sẽ nhận điểm F.

---

## 4. NHÓM C (11 Q&A) & NHÓM D (7 Q&A) – GIỮ NGUYÊN CÔ LẬP

- **Nhóm C (11 Q&A):** Giữ nguyên `CHO_RA_SOAT` (`#1, #4, #11, #12, #14, #15, #16, #17, #27, #29, #31`). Không tái sử dụng `108/TB-TCKT-2025`, `128/HD-TCKT-2024`, `456/TB-DHCNGTVT-TCKT`. Hai câu `#1` và `#29` chỉ xem xét khi có văn bản quy chế văn bằng và quy chế tuyển sinh đúng đối tượng.
- **Nhóm D (7 Q&A):** Giữ nguyên cô lập (`CHO_RA_SOAT`).
  - **3 Q&A gắn `102/QC-DHCNGTVT-NB`** (`#5`, `#6`, `#9`): Đang có `pham_vi_truy_cap = NOI_BO_CAN_BO`, `la_thu_nghiem = True` — giữ nguyên không xóa, không đưa vào chỉ mục công khai.
  - **Phương án đồng bộ metadata quyền truy cập cho 4 Q&A gắn `3318/QC-ĐHCNGTVT` (CHƯA THỰC THI):**
    - Phát hiện lệch metadata trên 4 Q&A (`b1094d3b`, `1a60e47c`, `c786aed0`, `01ed2c21`): `kho_hoi_dap.pham_vi_truy_cap = 'CONG_KHAI'` trong khi tài liệu cha `3318/QC-ĐHCNGTVT` có `pham_vi_truy_cap = 'NOI_BO_CAN_BO'`.
    - **Đề xuất khi được phê duyệt:** Cập nhật `kho_hoi_dap.pham_vi_truy_cap = 'NOI_BO_CAN_BO'` cho 4 mã QA trên (vẫn giữ `CHO_RA_SOAT` / `CHUA_XAC_MINH` theo trạng thái nguồn `3318`, tuyệt đối không kích hoạt công khai).

---

## 5. KẾT QUẢ KIỂM THỬ HỒI QUY & BẢO MẬT

| Hạng mục kiểm thử | Kết quả | Chi tiết quan sát thực tế |
|---|---|---|
| Toàn vẹn `du_lieu/kho_hoi_dap.json` (150 Q&A gốc) | **PASS** | SHA-256 khớp tuyệt đối (`True`) |
| Danh sách đoạn BM25 khi khởi động | **PASS (Cơ chế lọc giữ nguyên)** | Bộ nhớ nạp `71` đoạn (gồm `64` đoạn công khai + `7` đoạn của `102, 108, 128, 3318, 456` đang `CHUA_XAC_MINH`); không tăng đoạn mới và toàn bộ nguồn chưa xác minh bị lọc chặn tại tầng truy xuất |
| API `GET /api/v1/tai-lieu` (Guest) | **PASS** | Trả 10 tài liệu công khai; **0** rò rỉ `108, 128, 456, 3318, 102` |
| Chặn Nhóm C & D qua `/api/v1/cau-hoi` | **PASS (6/6)** | Các câu `#31 (456)`, `#27 (128)`, `#4 (108)`, `#1 (368-p4)`, `#7 (3318)`, `#5 (102)` đều bị chặn (`THIEU_CAN_CU` hoặc không trả nội dung `CHO_RA_SOAT`/nội bộ) |
| Khóa 75 (`Cohort K75` — tín chỉ tối thiểu/tối đa) | **PASS** | Trích đúng `1710/QĐ-ĐHCNGTVT` (Trang 8) |
| Khóa 74 (`Cohort K74` — tín chỉ tối thiểu/tối đa) | **FAIL (Cần lưu ý)** | Hệ thống trả trích dẫn `1710/QĐ-ĐHCNGTVT` (Trang 8) thay vì `368/QĐ-ĐHCNGTVT` (Trang 1: 14–24 tín chỉ), do `#21` vẫn đang `CHO_RA_SOAT` và BM25 truy xuất đoạn `1710 p.8` |
| `D10` (Miễn giảm học phí + học bổng) | **PASS** | `DA_TRA_LOI` từ `512/QD-DHCNGTVT-CTHSSV`, không còn chú thích 456 thừa |
| `T5`, `P5`, `P6` (Học phí / thanh toán) | **PASS (3/3)** | Đều trả `THIEU_CAN_CU` an toàn, không dùng dữ liệu chưa xác minh từ `456`/`128` |
| Live Chat (`POST /api/v1/live-chat/phien`) | **PASS** | HTTP `201` — tạo phiên `#UTT-1E55F3` và ticket `TK-20261203-1E55` thành công |

---

## 6. DANH SÁCH 34 Q&A VẪN CHỜ PHÊ DUYỆT / XÁC MINH

- **Tổng số Q&A hiệu lực thực tế hiện tại:** **116** (`+2` câu `#13`, `#32`).
- **Tổng số Q&A vẫn ở `CHO_RA_SOAT`:** **34**, gồm:
  - **Nhóm A chờ duyệt sửa trước khi kích hoạt (4 câu):** `#20, #21, #30, #33`.
  - **Nhóm B đã sửa nội dung trên staging, chờ duyệt kích hoạt (12 câu):** `#10, #18, #19, #22, #23, #24, #25, #26, #28, #34, #35, #36`.
  - **Nhóm C chờ tài liệu gốc (11 câu):** `#1, #4, #11, #12, #14, #15, #16, #17, #27, #29, #31`.
  - **Nhóm D dữ liệu nội bộ/thử nghiệm giữ cô lập (7 câu):** `#2, #3, #5, #6, #7, #8, #9`.

---

*Đã dừng mọi thao tác cập nhật để chờ kiểm toán độc lập.*
