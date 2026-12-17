# QUYẾT ĐỊNH PHÁT HÀNH CUỐI CÙNG (FINAL RELEASE DECISION)

## 1. Kết luận chính thức

**TRẠNG THÁI ĐỀ XUẤT:** **`PASS CÓ ĐIỀU KIỆN — CHỈ ĐẠT MỨC GUEST RAG TRÊN MÔI TRƯỜNG STAGING (CHƯA ĐẠT DEMO-READY TOÀN PHẦN / PRODUCTION UNCONDITIONAL)`**

Logic suy luận, truy xuất BM25/RRF và kiểm định căn cứ đã khắc phục triệt để các lỗi PASS giả (`#5`, `#6`, `#12`, `#112` và toàn bộ lỗi lạc đề/nhầm khóa K74–K75/thiếu tiền đề được phát hiện trong `415` lượt kiểm toán + `24` ca biên RRF + `27/27` ca Chrome `5174` + `8/8` ca Chrome `5173`). Tuy nhiên, hệ thống **chưa đủ điều kiện công bố DEMO-READY toàn diện vô điều kiện** vì các giới hạn về kho tài liệu gốc PDF, dữ liệu `doan_id` chưa gán và phạm vi xác thực người dùng chưa thể kiểm chứng.

## 2. Bảng bằng chứng xác nhận tính trung thực & tuân thủ ràng buộc

| Hạng mục kiểm tra | Trạng thái xác minh | Số liệu / Bằng chứng thực tế |
| --- | --- | --- |
| Kiểm toán độc lập 150 Q&A (`415` lượt API `8001`) | ĐẠT (`0 OFF_TOPIC_FAIL`) | `OFFICIAL_SOURCE_PASS=19`, `CHUNK_MATCH_PASS=176`, `VALID_ABSTAIN=201`, `FALSE_ABSTAIN=19` (bảo thủ) |
| Ma trận an toàn RRF `0.015` (`24` ca biên) | ĐẠT | `correct_source_rate=1.0`, `wrong_source_rate=0.0`, `off_topic_rate=0.0`, `valid_abstain_rate=1.0`, `false_abstain_rate=0.0` |
| Tách ly 35 Q&A `CHO_RA_SOAT` (`70` lượt) | ĐẠT | `47 VALID_ABSTAIN`, `23 SUPPORTED_INDEPENDENT_BM25`, `0 LEAKED_HOLD_QA_FAIL`, `0 OFF_TOPIC_FAIL` |
| Bảo vệ 5 tài liệu chưa xác minh (`102`, `108`, `128`, `3318`, `456`) | ĐẠT | `0 SECURITY_FAIL` across `415 + 24` API calls & Chrome |
| Trình duyệt Chrome thật (`5174` & `5173`) | ĐẠT (Guest RAG) | Staging `5174`: `27/27 PASS`; Docker `5173`: `8/8 PASS`; Mobile `390×844` overflow `False`; Console errors `0` |
| Đóng băng dữ liệu Staging PG `5435` | XÁC NHẬN KHÔNG THAY ĐỔI | `115 CON_HIEU_LUC` (`57` có `doan_id`, `58` `NULL`), `35 CHO_RA_SOAT` (`9` có `doan_id`, `26` `NULL`) |
| Cấu hình LLM / FAISS / Subchunk | GIỮ NGUYÊN TẮT | `BAT_LLM=False`, `GEMINI_API_KEY=""`, `FAISS_ACTIVE=False`, `BAT_SUBCHUNK_DIEU=False` |

## 3. Các khoảng trống còn tồn tại & phạm vi `NOT_TESTED` (lý do chưa duyệt phát hành vô điều kiện)

1. **Nguồn gốc file PDF/HTML thật trên đĩa (`A` vs `B`):** Chỉ duy nhất `1710/QĐ-ĐHCNGTVT` có bản PDF/HTML đối chiếu trên đĩa (`19/415` lượt `OFFICIAL_SOURCE_PASS`). `23` văn bản còn lại (`176/415` lượt `CHUNK_MATCH_PASS`) mới dựa trên đoạn nội dung nạp trong DB và `danh_muc_tai_lieu.json`, `tep_tai_lieu = 0` trên `5435`.
2. **Dữ liệu liên kết `doan_id` chưa hoàn thiện trong DB (theo lệnh đóng băng):** Còn `58/115` Q&A `CON_HIEU_LUC` có `doan_id = NULL`, và `24` lượt có `doan_id` trỏ sai văn bản/đoạn nội dung không chứng minh được câu hỏi (`#1`, `#28`, `#54`, `#61`, `#92`, `#93`, `#102`, `#106`), cộng thêm `#35` (trỏ sang `215` KTX thay vì `01/DA`).
3. **Các khoảng trống tri thức thực tế (hệ thống từ chối an toàn thay vì bịa):** Mức thu/thời hạn học phí (`108`, `128`, `456`), tài khoản ngân hàng nộp học phí, điểm sàn riêng từng ngành hẹp nếu văn bản chỉ ghi theo khối ngành, quy chế nội bộ `102`/`3318`, thời hạn nộp bảng điểm giảng viên (`#95`), giờ chuẩn hướng dẫn đồ án (`#73`), quy định HSG cấp tỉnh (`#22`), lịch cấp email `@utt.edu.vn` (`#74`), xử lý trùng lịch/hủy lớp (`#101`), danh sách phòng thí nghiệm CNTT (`#86`), các đợt xét tốt nghiệp theo tháng (`#145`), và quy định phân biệt hình thức đào tạo trên văn bằng (`#120`) chưa có đoạn nguồn xác minh trực tiếp trong `5435`.
4. **Phạm vi `NOT_TESTED`:** Đăng nhập `SINH_VIEN`, đăng nhập `CAN_BO` (cụ thể các văn bản `NOI_BO_CAN_BO` như `102/QC`, `3318/QC`), và nhắn tin **Live Chat 2 chiều** giữa Guest và Cán bộ.
5. **Chênh lệch giữa Staging (`5435`) và Docker (`5433`):** `115/35` so với `141/9`; `368/QĐ-ĐHCNGTVT` hiệu lực ở `5435` nhưng `CHO_CAP_NHAT` ở Docker `5433`; Docker `tep_tai_lieu = 34` chứa các tệp kiểm thử (`TEST_DOC_*`, `ASTU_*`). Chưa đồng bộ dữ liệu staging lên production/Docker theo nguyên tắc đóng băng DB.

## 4. Điều kiện tiên quyết để mở khóa bước tiếp theo (sau phê duyệt dữ liệu của người phụ trách)

1. Thu thập và lưu trữ PDF/HTML gốc lên đĩa/bảng `tep_tai_lieu` cho `23` văn bản nhóm B và xác minh (hoặc loại bỏ) `5` văn bản nhóm C (`456`, `108`, `128`, `102`, `3318`).
2. Phê duyệt và thực thi gắn lại `doan_id` chính xác cho các Q&A `CON_HIEU_LUC` đang `NULL` (`58` câu) hoặc trỏ sai nguồn (`#1`, `#28`, `#35`, `#54`, `#61`, `#92`, `#93`, `#102`, `#106`), đồng thời rà soát `35 CHO_RA_SOAT`.
3. Cung cấp tài khoản kiểm thử hợp lệ cho `SINH_VIEN` và `CAN_BO` để kiểm thử RBAC và Live Chat 2 chiều end-to-end trước khi đồng bộ vào Docker/Production.
