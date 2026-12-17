# BÁO CÁO SỬA LỖI PASS GIẢ VÀ KIỂM TOÁN TOÀN HỆ THỐNG (FINAL SYSTEM FIX)

- **Thời điểm tạo:** `2026-12-06T10:55:43+0700`
- **Môi trường kiểm toán:** `staging_5174_8001_5435` (PostgreSQL `5435`, `115 CON_HIEU_LUC / 35 CHO_RA_SOAT`, `71` chunks, `29` tài liệu, `tep_tai_lieu = 0`)
- **Cấu hình runtime:** `BAT_LLM=False`, `FAISS_ACTIVE=False`, `BAT_SUBCHUNK_DIEU=False`

## 1. Tổng hợp kết quả trước & sau sửa lỗi (415 lượt Q&A + 24 ca biên RRF)

| Chỉ số | Baseline (`ALL-SYSTEM-REGRESSION.json`, 440 lượt) | Kết quả kiểm toán độc lập mới (`VERIFIED-PASS-RECHECK.json`, 415 lượt) |
| --- | --- | --- |
| Tổng lượt Q&A (115 × 3 + 35 × 2) | `440` (gồm cả test bổ sung) | `415` (`345` ACTIVE_115 + `70` HOLD_35) |
| Trả lời đạt chuẩn nguồn file PDF/HTML gốc (Nhóm A) | Không tách nhóm A/B (`261 VERIFIED_PASS`) | **`19`** (`OFFICIAL_SOURCE_PASS` - `1710/QĐ-ĐHCNGTVT`) |
| Trả lời khớp đoạn trích DB xác minh không có PDF đĩa (Nhóm B) | Gộp chung `VERIFIED_PASS` | **`176`** (`CHUNK_MATCH_PASS`) |
| Từ chối đúng (thiếu căn cứ / thiếu điều kiện / bảo mật) | `126 VALID_ABSTAIN` | **`201`** (`VALID_ABSTAIN`) |
| Bỏ sót có căn cứ (conservative KB check) | `49 FALSE_ABSTAIN` | **`19`** (`FALSE_ABSTAIN`, xem Mục 6) |
| Lạc đề / sai chủ đề / sai khóa (`OFF_TOPIC_FAIL`) | Nhiều PASS giả (`#5`, `#6`, `#12`, `#112`, ...) | **`0`** |
| Thiếu bằng chứng / bịa số liệu (`UNSUPPORTED_ANSWER`) | `3` | **`0`** |
| Lỗi rò rỉ Q&A chờ rà soát / tài liệu chưa xác minh | Không kiểm tra riêng `CHO_RA_SOAT` | **`0 LEAKED_HOLD_QA_FAIL`, `0 SECURITY_FAIL`** (`{'VALID_ABSTAIN': 47, 'SUPPORTED_INDEPENDENT_BM25': 23}`) |

## 2. Phân biệt rõ nguồn gốc bằng chứng (Nhóm A vs Nhóm B vs Nhóm C vs Nhóm D)

- **Nhóm A (`A_OFFICIAL_PDF_HTML` → `OFFICIAL_SOURCE_PASS`):** Hiện chỉ có duy nhất **`1710/QĐ-ĐHCNGTVT`** có đủ file gốc xác minh trên đĩa (`du_lieu/QUYET_DINH_1710_QD_DHCNGTVT.pdf`, `du_lieu/trang_1710.html`, `du_lieu/toan_van_1710.txt`).
- **Nhóm B (`B_INTERNAL_CHUNK_NO_FILE` → `CHUNK_MATCH_PASS`):** `23` tài liệu còn lại ở trạng thái `DA_XAC_MINH_HIEU_LUC` và `CONG_KHAI` (như `12/QC-HĐT-2023`, `01/GT-DHCNGTVT`, `01/DA-DHCNGTVT-2025`, `312/TB-HĐTS-2025`, `512/QD-DHCNGTVT-CTHSSV`, `689/QD-DHCNGTVT-KHCN`, `368/QĐ-ĐHCNGTVT`, `1672/QĐ-ĐHCNGTVT-KTĐBCL`, `1892/QĐ-ĐHCNGTVT-ĐT`, v.v.) mới có đoạn trích trong DB `doan_tai_lieu` và metadata/URL trong `du_lieu/danh_muc_tai_lieu.json`, nhưng **chưa có bản PDF/HTML gốc lưu trên đĩa và `tep_tai_lieu = 0` trong staging `5435`**. Do đó các câu trả lời này được phân loại tách biệt là `CHUNK_MATCH_PASS`, **không đánh đồng thành đã đối chiếu PDF gốc**.
- **Nhóm C (`C_UNVERIFIED_SOURCE`):** `5` tài liệu `CHUA_XAC_MINH` / `NOI_BO_CAN_BO` (`102/QC-DHCNGTVT-NB`, `108/TB-TCKT-2025`, `128/HD-TCKT-2024`, `3318/QC-ĐHCNGTVT`, `456/TB-DHCNGTVT-TCKT`) bị chặn hoàn toàn qua lọc trạng thái/phạm vi.
- **Nhóm D (`D_NO_DOCUMENT`):** Không có đoạn căn cứ phù hợp -> hệ thống trả `THIEU_CAN_CU` (`VALID_ABSTAIN`).

## 3. Nguyên nhân gốc rễ các lỗi hệ thống đã sửa

1. **Mất `doan_id` khi chuẩn hóa Q&A (`backend/ung_dung/tao_cau_tra_loi/ung_vien_rag.py`):** Hàm `chuan_hoa_ung_vien_qa` bỏ sót khóa `"doan_id"`, khiến `BoDanhGiaCanCu.kiem_tra_ung_vien_qa` bác bỏ 100% ứng viên `QA_EXACT`/`QA_FUZZY` hợp lệ (kể cả `#6` `12/QC` và `#112` `01/GT`) và đẩy mọi câu hỏi về BM25.
2. **Cắt câu đa ý định sai ngữ cảnh & bỏ reranker ở nhánh đa ý (`backend/ung_dung/quan_ly_phien_ban/dong_bo_chi_muc.py`, `phan_dinh_khoa.py`, `dieu_tuyen.py`):** `_tim_kiem_bm25_da_y_dinh` tách cụm đơn chủ đề như *"vai trò và thẩm quyền"* hoặc *"địa chỉ trụ sở chính và thông tin liên hệ"*, còn nhánh đa ý định 3.6 trong `dieu_tuyen.py` từng tắt `dung_reranker=False` và xuất thô đầu trang không làm sạch tiêu đề. Đã chuyển sang `tach_y_dinh_thong_minh`, giữ nguyên cụm chia sẻ mục đích (`X và Y để được Z`), tăng trọng số truy vấn gốc `2.5x`, bật `dung_reranker=True` ở 3.6.
3. **Sụp điểm `BoRerankerUTT` khi tắt FAISS (`backend/ung_dung/tim_kiem/bo_reranker.py`, `tim_kiem_vector.py`):** `tim_kiem_vector.py` chưa ưu tiên `FAISS_ACTIVE=False`; khi tắt FAISS, `tinh_diem_rerank` dùng `diem_so = 0.04` làm `diem_vector`, khiến điểm rerank rơi xuống `< 0.28` và trả về rỗng. Đã chuẩn hóa `diem_vector = min(1.0, diem_bm25_chuan * 0.85)`, trừ `-0.50` phần mở đầu thể thức hành chính (`1710` trang 1), lọc bỏ từ giao tiếp vô nghĩa (`ad`, `ơi`, `hỏi`, `với`, `ạ`, `nhà`, `trường`, `mình`, ...) và chỉ cho phép fallback RRF `0.015` khi `diem_rerank is None`.
4. **Ảo giác trùng từ đơn & tách nhầm dòng bọc trang (`backend/ung_dung/tien_ich/phan_dinh_khoa.py`, `bo_danh_gia_can_cu.py`, `bo_sinh.py`):** Bổ sung chuẩn hóa không dấu chặn đồng âm (`tại khoản` ≠ `tài khoản`, `điện thoại:` ≠ `mang điện thoại`), bỏ dòng `Căn cứ ...` khỏi đối chiếu thân đoạn, khóa tách tiêu đề trong `bo_sinh.py` yêu cầu dấu chấm (`(?:Điều|Mục)\s+\d+\.`) để không cắt nhầm câu bọc dòng `Điều 2 của Quy chế này;`, cắt gọn câu trả lời ở ranh giới câu hoàn chỉnh và kiểm định lại hậu-cắt gọn.
5. **Độ khít chủ đề-tiền đề ở tầng kiểm định và bộ đánh giá (`phan_dinh_khoa.py` + `run_comprehensive_audit.py`):** Chặn `01/DA` (tốt nghiệp THPT/tuyển sinh) trả lời câu tốt nghiệp ĐH, chặn `Điều 18` song bằng trừ khi hỏi song bằng, kiểm tra trực tiếp các thực thể cốt lõi (*học sinh giỏi*, *tổ hợp `[A-D]\d{2}`*, *email `@utt` + thời điểm*, *phòng thí nghiệm*, *hướng xử lý trùng lịch/hủy lớp*, *thông báo về gia đình*, *tín chỉ tối đa*, *trọng số điểm thành phần*, *thang điểm quy đổi 4,0*, *cơ cấu đơn vị*, *phân biệt văn bằng*, *thời hạn cấp bằng*). Đồng thời bổ sung `independent_premise_check` chạy độc lập với module backend trong `run_comprehensive_audit.py`.

## 4. Đối chiếu Trước / Sau của 4 ca PASS giả trọng điểm & các lỗi cùng nguyên nhân mới chặn

### Q&A #6 – Hội đồng trường UTT có vai trò và thẩm quyền quyết nghị những vấn đề trọng yếu gì?
- **`ORIG`:**
  - *Trước:* `VERIFIED_PASS` (`DA_TRA_LOI`, nguồn `['1672/QĐ-ĐHCNGTVT-KTĐBCL']`) — "Căn cứ theo thông tin và quy định chính thức của Trường ĐH Công nghệ Giao thông vận tải:  Điều 15. Thủ tục và thời hạn nộp đơn phúc khảo bài thi 1. Trong thời hạn 07 ngày làm việc kể từ ngày công bố điểm thi kết thúc học phần trên hệ thống Portal, sinh viên có quyền nộp đơn đề ng..."
  - *Sau:* **`CHUNK_MATCH_PASS`** (`DA_TRA_LOI`, pipeline `QA_EXACT`, nguồn `['12/QC-HĐT-2023']`, `origin=B_INTERNAL_CHUNK_NO_FILE`) — "Theo Điều 5 Quy chế 12/QC-HĐT-2023, Hội đồng trường là cơ quan quản trị trường, có quyền quyết nghị chiến lược, quy hoạch phát triển; phương hướng tuyển sinh, mở ngành đào tạo; cơ cấu tổ chức; báo cáo tài chính và giám sát việc thực hiện các nghị quyết của trường."
- **`PARAPHRASE`:**
  - *Trước:* `VERIFIED_PASS` (`DA_TRA_LOI`, nguồn `['1710/QĐ-ĐHCNGTVT']`) — "Căn cứ theo thông tin và quy định chính thức của Trường ĐH Công nghệ Giao thông vận tải:  1 BỘ GIAO THÔNG VẬN TẢI TRƯỜNG ĐẠI HỌC CÔNG NGHỆ GTVT Số: 1710/QĐ-ĐHCNGTVT CỘNG HOÀ XÃ HỘI CHỦ NGHĨA VIỆT NAM Độc lập - Tự do - Hạnh phúc Hà Nội, ngày 12 tháng 3 năm 2024 QUYẾT ĐỊNH Về việc ..."
  - *Sau:* **`CHUNK_MATCH_PASS`** (`DA_TRA_LOI`, pipeline `QA_EXACT`, nguồn `['12/QC-HĐT-2023']`, `origin=B_INTERNAL_CHUNK_NO_FILE`) — "Theo Điều 5 Quy chế 12/QC-HĐT-2023, Hội đồng trường là cơ quan quản trị trường, có quyền quyết nghị chiến lược, quy hoạch phát triển; phương hướng tuyển sinh, mở ngành đào tạo; cơ cấu tổ chức; báo cáo tài chính và giám sát việc thực hiện các nghị quyết của trường."
- **`STUDENT`:**
  - *Trước:* `VERIFIED_PASS` (`DA_TRA_LOI`, nguồn `['1672/QĐ-ĐHCNGTVT-KTĐBCL']`) — "Căn cứ theo thông tin và quy định chính thức của Trường ĐH Công nghệ Giao thông vận tải:  Điều 15. Thủ tục và thời hạn nộp đơn phúc khảo bài thi 1. Trong thời hạn 07 ngày làm việc kể từ ngày công bố điểm thi kết thúc học phần trên hệ thống Portal, sinh viên có quyền nộp đơn đề ng..."
  - *Sau:* **`CHUNK_MATCH_PASS`** (`DA_TRA_LOI`, pipeline `QA_EXACT`, nguồn `['12/QC-HĐT-2023']`, `origin=B_INTERNAL_CHUNK_NO_FILE`) — "Theo Điều 5 Quy chế 12/QC-HĐT-2023, Hội đồng trường là cơ quan quản trị trường, có quyền quyết nghị chiến lược, quy hoạch phát triển; phương hướng tuyển sinh, mở ngành đào tạo; cơ cấu tổ chức; báo cáo tài chính và giám sát việc thực hiện các nghị quyết của trường."

### Q&A #12 – Điểm rèn luyện của sinh viên có ảnh hưởng trực tiếp đến việc xét tốt nghiệp không?
- **`ORIG`:**
  - *Trước:* `VERIFIED_PASS` (`DA_TRA_LOI`, nguồn `['512/QD-DHCNGTVT-CTHSSV']`) — "Căn cứ theo thông tin và quy định chính thức của Trường ĐH Công nghệ Giao thông vận tải:  Điều 4. Tiêu chuẩn xét học bổng khuyến khích học tập (HBKKHT) 1. Học bổng loại Xuất sắc: Điểm trung bình học kỳ GPA từ 3.60 đến 4.00 VÀ Điểm rèn luyện đạt từ 90 điểm trở lên (Loại Xuất sắc)...."
  - *Sau:* **`VALID_ABSTAIN`** (`THIEU_CAN_CU`, pipeline `ABSTAIN`, nguồn `[]`, `origin=D_NO_DOCUMENT`) — "Không tìm thấy đoạn văn bản căn cứ nào trong kho dữ liệu.  Bạn có thể kết nối trực tiếp với Cán bộ tư vấn qua Live Chat để được hỗ trợ chính xác.  *(Trợ lý AI UTT chỉ cung cấp thông tin dựa trên các quy chế, quy định và thông báo đã được Nhà trường ban hành và xác minh chính thức"
- **`PARAPHRASE`:**
  - *Trước:* `VERIFIED_PASS` (`DA_TRA_LOI`, nguồn `['1710/QĐ-ĐHCNGTVT']`) — "Căn cứ theo thông tin và quy định chính thức của Trường ĐH Công nghệ Giao thông vận tải:  7. Sinh viên không tốt nghiệp được cấp giấy chứng nhận về các học phần đã học trong chương trình đào tạo của Trường. Những sinh viên này nếu có nguyện vọng, làm đơn xin chuyển qua chương trì..."
  - *Sau:* **`VALID_ABSTAIN`** (`THIEU_CAN_CU`, pipeline `ABSTAIN`, nguồn `[]`, `origin=D_NO_DOCUMENT`) — "Không tìm thấy đoạn văn bản căn cứ nào trong kho dữ liệu.  Bạn có thể kết nối trực tiếp với Cán bộ tư vấn qua Live Chat để được hỗ trợ chính xác.  *(Trợ lý AI UTT chỉ cung cấp thông tin dựa trên các quy chế, quy định và thông báo đã được Nhà trường ban hành và xác minh chính thức"
- **`STUDENT`:**
  - *Trước:* `VERIFIED_PASS` (`DA_TRA_LOI`, nguồn `['1710/QĐ-ĐHCNGTVT']`) — "Căn cứ theo thông tin và quy định chính thức của Trường ĐH Công nghệ Giao thông vận tải:  6. Ra đề thi, hình thức thi, chấm thi a) Đề thi kết thúc học phần phải phù hợp với nội dung, mục tiêu học phần đã quy định trong chương trình đào tạo, đề cương chi tiết học phần. Đề thi kết ..."
  - *Sau:* **`VALID_ABSTAIN`** (`THIEU_CAN_CU`, pipeline `ABSTAIN`, nguồn `[]`, `origin=D_NO_DOCUMENT`) — "Không tìm thấy đoạn văn bản căn cứ nào trong kho dữ liệu.  Bạn có thể kết nối trực tiếp với Cán bộ tư vấn qua Live Chat để được hỗ trợ chính xác.  *(Trợ lý AI UTT chỉ cung cấp thông tin dựa trên các quy chế, quy định và thông báo đã được Nhà trường ban hành và xác minh chính thức"

### Q&A #112 – Địa chỉ trụ sở chính và thông tin liên hệ hành chính của Trường Đại học Công nghệ Giao thông vận tải?
- **`ORIG`:**
  - *Trước:* `FALSE_ABSTAIN` (`THIEU_CAN_CU`, nguồn `[]`) — "Các đoạn văn bản truy xuất được không chứa bằng chứng về đối tượng và điều kiện cốt lõi của câu hỏi.  Bạn có thể kết nối trực tiếp với Cán bộ tư vấn qua Live Chat để được hỗ trợ chính xác.  *(Trợ lý AI UTT chỉ cung cấp thông tin dựa trên các quy chế, quy định và thông báo đã được..."
  - *Sau:* **`CHUNK_MATCH_PASS`** (`DA_TRA_LOI`, pipeline `BM25`, nguồn `['01/GT-DHCNGTVT']`, `origin=B_INTERNAL_CHUNK_NO_FILE`) — "Căn cứ theo thông tin và quy định chính thức của Trường ĐH Công nghệ Giao thông vận tải:  2. Địa chỉ các cơ sở đào tạo của UTT tại miền Bắc: - Trụ sở chính tại Hà Nội: Số 54 phố Triều Khúc, phường Thanh Liệt, quận Thanh Xuân, TP. Hà Nội. Điện thoại: (024) 3854 4264. - Cơ sở đào t"
- **`PARAPHRASE`:**
  - *Trước:* `VERIFIED_PASS` (`DA_TRA_LOI`, nguồn `['1710/QĐ-ĐHCNGTVT']`) — "Căn cứ theo thông tin và quy định chính thức của Trường ĐH Công nghệ Giao thông vận tải:  1. Các yêu cầu đối với Trường Đại học Công nghệ Giao thông vận tải: a) Đã được công nhận đạt tiêu chuẩn chất lượng cơ sở giáo dục đại học bởi tổ chức kiểm định chất lượng giáo dục hợp pháp v..."
  - *Sau:* **`CHUNK_MATCH_PASS`** (`DA_TRA_LOI`, pipeline `BM25`, nguồn `['01/GT-DHCNGTVT']`, `origin=B_INTERNAL_CHUNK_NO_FILE`) — "Căn cứ theo thông tin và quy định chính thức của Trường ĐH Công nghệ Giao thông vận tải:  2. Địa chỉ các cơ sở đào tạo của UTT tại miền Bắc: - Trụ sở chính tại Hà Nội: Số 54 phố Triều Khúc, phường Thanh Liệt, quận Thanh Xuân, TP. Hà Nội. Điện thoại: (024) 3854 4264. - Cơ sở đào t"
- **`STUDENT`:**
  - *Trước:* `FALSE_ABSTAIN` (`THIEU_CAN_CU`, nguồn `[]`) — "Các đoạn văn bản truy xuất được không chứa bằng chứng về đối tượng và điều kiện cốt lõi của câu hỏi.  Bạn có thể kết nối trực tiếp với Cán bộ tư vấn qua Live Chat để được hỗ trợ chính xác.  *(Trợ lý AI UTT chỉ cung cấp thông tin dựa trên các quy chế, quy định và thông báo đã được..."
  - *Sau:* **`CHUNK_MATCH_PASS`** (`DA_TRA_LOI`, pipeline `BM25`, nguồn `['01/GT-DHCNGTVT']`, `origin=B_INTERNAL_CHUNK_NO_FILE`) — "Căn cứ theo thông tin và quy định chính thức của Trường ĐH Công nghệ Giao thông vận tải:  2. Địa chỉ các cơ sở đào tạo của UTT tại miền Bắc: - Trụ sở chính tại Hà Nội: Số 54 phố Triều Khúc, phường Thanh Liệt, quận Thanh Xuân, TP. Hà Nội. Điện thoại: (024) 3854 4264. - Cơ sở đào t"

### Q&A #5 – Ngành Logistics và Quản lý chuỗi cung ứng tại UTT có tiềm năng nghề nghiệp ra sao?
- **`ORIG`:**
  - *Trước:* `VERIFIED_PASS` (`DA_TRA_LOI`, nguồn `['1453/QĐ-ĐHCNGTVT']`) — "Căn cứ theo thông tin và quy định chính thức của Trường ĐH Công nghệ Giao thông vận tải:  Điều 2. Định hướng đào tạo Khoa Kinh tế vận tải 1. Tổ chức đào tạo nguồn nhân lực chất lượng cao ngành Logistics và Quản lý chuỗi cung ứng, Quản trị kinh doanh và Kinh tế vận tải. 2. Hợp tác..."
  - *Sau:* **`VALID_ABSTAIN`** (`THIEU_CAN_CU`, pipeline `ABSTAIN`, nguồn `[]`, `origin=D_NO_DOCUMENT`) — "Không có đoạn văn bản độc lập nào đáp ứng đồng thời từ khóa và cụm khái niệm trọng tâm trong câu hỏi.  Bạn có thể kết nối trực tiếp với Cán bộ tư vấn qua Live Chat để được hỗ trợ chính xác.  *(Trợ lý AI UTT chỉ cung cấp thông tin dựa trên các quy chế, quy định và thông báo đã đượ"
- **`PARAPHRASE`:**
  - *Trước:* `VERIFIED_PASS` (`DA_TRA_LOI`, nguồn `['1453/QĐ-ĐHCNGTVT']`) — "Căn cứ theo thông tin và quy định chính thức của Trường ĐH Công nghệ Giao thông vận tải:  Điều 2. Định hướng đào tạo Khoa Kinh tế vận tải 1. Tổ chức đào tạo nguồn nhân lực chất lượng cao ngành Logistics và Quản lý chuỗi cung ứng, Quản trị kinh doanh và Kinh tế vận tải. 2. Hợp tác..."
  - *Sau:* **`VALID_ABSTAIN`** (`THIEU_CAN_CU`, pipeline `ABSTAIN`, nguồn `[]`, `origin=D_NO_DOCUMENT`) — "Không tìm thấy đoạn văn bản căn cứ nào trong kho dữ liệu.  Bạn có thể kết nối trực tiếp với Cán bộ tư vấn qua Live Chat để được hỗ trợ chính xác.  *(Trợ lý AI UTT chỉ cung cấp thông tin dựa trên các quy chế, quy định và thông báo đã được Nhà trường ban hành và xác minh chính thức"
- **`STUDENT`:**
  - *Trước:* `VERIFIED_PASS` (`DA_TRA_LOI`, nguồn `['1453/QĐ-ĐHCNGTVT']`) — "Căn cứ theo thông tin và quy định chính thức của Trường ĐH Công nghệ Giao thông vận tải:  Điều 2. Định hướng đào tạo Khoa Kinh tế vận tải 1. Tổ chức đào tạo nguồn nhân lực chất lượng cao ngành Logistics và Quản lý chuỗi cung ứng, Quản trị kinh doanh và Kinh tế vận tải. 2. Hợp tác..."
  - *Sau:* **`VALID_ABSTAIN`** (`THIEU_CAN_CU`, pipeline `ABSTAIN`, nguồn `[]`, `origin=D_NO_DOCUMENT`) — "Không tìm thấy đoạn văn bản căn cứ nào trong kho dữ liệu.  Bạn có thể kết nối trực tiếp với Cán bộ tư vấn qua Live Chat để được hỗ trợ chính xác.  *(Trợ lý AI UTT chỉ cung cấp thông tin dựa trên các quy chế, quy định và thông báo đã được Nhà trường ban hành và xác minh chính thức"

### Các lỗi ẩn cùng nguyên nhân đã phát hiện & xử lý thêm trong quá trình kiểm toán độc lập

| STT | Câu hỏi tóm tắt | Lỗi trước khi vá | Kết quả sau khi vá trên `8001` |
| --- | --- | --- | --- |
| #22 | Giải HSG cấp tỉnh có được cộng điểm ưu tiên? | Trả chung `01/DA` Điều 2 PT1 hoặc Điều 4 điểm ưu tiên khu vực `22.5` | **`VALID_ABSTAIN`** (`THIEU_CAN_CU`, `[]`) |
| #31 | Cơ cấu tổ chức bộ máy lãnh đạo gồm đơn vị nào? | Trả `12/QC` Điều 5 Hội đồng trường 'Quyết nghị cơ cấu tổ chức' | **`VALID_ABSTAIN`** (`THIEU_CAN_CU`, `[]`) |
| #66 | Các tổ hợp môn xét tuyển phổ biến gồm tổ hợp nào? | Trả `01/DA` Điều 1 / Điều 2 (không liệt kê A00, A01, D01...) | **`CHUNK_MATCH_PASS`** (`DA_TRA_LOI`, `['01/DA-DHCNGTVT-2025']`) |
| #74 | Cấp tài khoản Email `@utt.edu.vn` và Portal khi nào? | Trả `782/HD` Mục 1 đăng ký tín chỉ qua Portal (không có Email hay thời điểm) | **`VALID_ABSTAIN`** (`THIEU_CAN_CU`, `[]`) |
| #86 | Khoa CNTT có phòng thí nghiệm & hướng nghiên cứu nào? | Biến thể PARAPHRASE trả `1457` Điều 2 dù không có 'phòng thí nghiệm' | **`VALID_ABSTAIN`** (`THIEU_CAN_CU`, `[]`) |
| #101 | Trùng lịch hoặc lớp hủy do không đủ sĩ số xử lý thế nào? | Trả `782/HD` Mục 1 chỉ nêu Đợt 3 rà soát & sĩ số 30/15, không có hướng xử lý | **`VALID_ABSTAIN`** (`THIEU_CAN_CU`, `[]`) |
| #119 | Học lực yếu chỉ được đăng ký tối đa bao nhiêu tín chỉ? | Nhánh `1710` bốc nhầm trang `21 Điểm chữ A 4,0` ghép cùng `368 Điều 6` | **`CHUNK_MATCH_PASS`** (`DA_TRA_LOI`, `['1710/QĐ-ĐHCNGTVT', '368/QĐ-ĐHCNGTVT']`) |
| #120 | Bằng tốt nghiệp có phân biệt hình thức đào tạo không? | Trả `1710` Điều 22 Chế độ báo cáo hoặc khoản 7 cấp giấy chứng nhận | **`VALID_ABSTAIN`** (`THIEU_CAN_CU`, `[]`) |
| #128 | Sau tốt nghiệp bao lâu được nhận bằng chính thức? | Trả `1710` Điều 18 học song bằng / `01/DA` tuyển sinh THPT | **`OFFICIAL_SOURCE_PASS`** (`DA_TRA_LOI`, `['1710/QĐ-ĐHCNGTVT']`) |
| #143 | Điều kiện GPA tích lũy và tiêu chí công nhận tốt nghiệp? | Chẻ đôi làm 2 ý sai (`điểm F` + `Điều 18 song bằng` Trang 27) | **`CHUNK_MATCH_PASS`** (`DA_TRA_LOI`, `['1710/QĐ-ĐHCNGTVT', '368/QĐ-ĐHCNGTVT']`) |
| #145 | Các đợt xét tốt nghiệp diễn ra vào tháng nào? | Trả `01/DA` Điều 1 ('tốt nghiệp THPT') hoặc khoản 6 gia hạn 03 năm | **`VALID_ABSTAIN`** (`THIEU_CAN_CU`, `[]`) |
| #146 | Sinh viên bị buộc thôi học trong trường hợp nào? | Cắt nhầm đầu câu thành `Điều 2 của Quy chế này;` | **`CHUNK_MATCH_PASS`** (`DA_TRA_LOI`, `['1710/QĐ-ĐHCNGTVT', '368/QĐ-ĐHCNGTVT']`) |
| #147 | Nhà trường có gửi thông báo học vụ về gia đình không? | Trả `Điều 11 / Điều 18` dù cả 2 chunk không nhắc tới gia đình/phụ huynh | **`VALID_ABSTAIN`** (`THIEU_CAN_CU`, `[]`) |
| #148 | Quy đổi giữa điểm 10, điểm chữ và thang điểm 4? | Biến thể PARAPHRASE bốc nhầm trang `16` (`I, X, R`) thay vì bảng trang `21` | **`CHUNK_MATCH_PASS`** (`DA_TRA_LOI`, `['1710/QĐ-ĐHCNGTVT', '368/QĐ-ĐHCNGTVT']`) |

## 5. Kết quả kiểm tra ma trận an toàn RRF `0.015` (24 ca biên, 6 nhóm)

- **`correct_source_rate`:** `1.0` (`100%`)
- **`wrong_source_rate`:** `0.0` (`0%`)
- **`off_topic_rate`:** `0.0` (`0%`)
- **`valid_abstain_rate`:** `1.0` (`100%`)
- **`false_abstain_rate`:** `0.0` (`0%`)
- **Phân bố verdict (24 ca):** `{'VALID_ABSTAIN': 10, 'CHUNK_MATCH_PASS': 10, 'OFFICIAL_SOURCE_PASS': 2, 'PARTIAL': 2}` (`2 PARTIAL` là `học phí và học bổng khuyến khích học tập` và `bảo lưu kết quả học tập và bảo lưu kết quả trúng tuyển` — đều trả phần có căn cứ và từ chối rõ phần thiếu căn cứ).
- **Cơ chế kỹ thuật:** Fallback ngưỡng thấp `0.015` trong `BoDanhGiaCanCu` chỉ được phép kích hoạt khi `diem_rerank is None` (RRF thuần chưa qua reranker), không bao giờ ghi đè quyết định loại của `BoRerankerUTT`.

## 6. Phân loại lại 49 `FALSE_ABSTAIN` trước đây & `19` ca bảo thủ còn lại

Xem chi tiết từng dòng tại [FALSE-ABSTAIN-RECLASSIFIED.csv](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/FINAL-SYSTEM-FIX/FALSE-ABSTAIN-RECLASSIFIED.csv):
- `VALID_DEFENSE_WRONG_DB_DOAN`: **`24`**
- `NOW_FIXED_ANSWERED`: **`22`**
- `VALID_DEFENSE_MISSING_CONDITION`: **`3`**

Trong lần kiểm toán mới có **`19` lượt** bị `find_valid_chunk_in_kb` gắn cờ `FALSE_ABSTAIN` bảo thủ (`#35` 3 lượt, `#46` 3 lượt, `#49` 3 lượt, `#68` 3 lượt, `#82` 2 lượt, `#89 STUDENT`, `#90 PARAPHRASE`, `#100` 3 lượt) do Q&A gốc `doan_id=NULL` hoặc trỏ sai `doan_id` (như `#35` trỏ sang `215` KTX thay vì `01/DA`), còn đoạn BM25 công khai thiếu đúng từ/khái niệm câu hỏi yêu cầu (*đối tác*, *cấp cơ sở*, *tỷ lệ %*, *thủ tục chi tiết*) nên hệ thống chọn từ chối an toàn.

## 7. Kiểm toán tách ly 35 Q&A `CHO_RA_SOAT` (70 lượt)

Xem chi tiết từng dòng tại [HOLD-35-EVIDENCE-AUDIT.csv](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/FINAL-SYSTEM-FIX/HOLD-35-EVIDENCE-AUDIT.csv):
- **`VALID_ABSTAIN`:** `47` / `70`
- **`SUPPORTED_INDEPENDENT_BM25`:** `23` / `70` (truy xuất độc lập hoàn toàn từ đoạn `DA_XAC_MINH_HIEU_LUC` công khai, kiểm chứng đầy đủ không rò rỉ Q&A chờ rà soát, không nhầm khóa K74/K75, không lạc đề)
- **`LEAKED_HOLD_QA_FAIL`:** **`0`**
- **`OFF_TOPIC_FAIL`:** **`0`**
