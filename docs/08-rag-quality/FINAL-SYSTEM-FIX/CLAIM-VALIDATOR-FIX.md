# BÁO CÁO SỬA BỘ KIỂM CHỨNG PHÁT BIỂU NGUYÊN TỬ (CLAIM-LEVEL VALIDATOR & RUNTIME GUARD)

- **Thời điểm tạo:** `2026-12-06T13:14:21+0700`
- **Môi trường:** `staging_5174_8001_5435` (`BAT_LLM=False`, `FAISS_ACTIVE=False`, `BAT_SUBCHUNK_DIEU=False`)
- **Snapshot rollback:** `C:\Users\Admin\.gemini\antigravity\brain\aa8bad3e-87d7-48b2-b29f-2ba7b3840502\scratch\backup_before_claim_fix\`

## 1. Module & cơ chế kiểm chứng phát biểu nguyên tử (`bo_kiem_chung_phat_bieu.py`)

Đã xây dựng `d:\UTT  CHATBOX\backend\ung_dung\tao_cau_tra_loi\bo_kiem_chung_phat_bieu.py` dùng chung cho **runtime** (`BoDanhGiaCanCu.kiem_tra_ung_vien_qa`, `BoSinhTemplateCoBan.sinh_cau_tra_loi`, nhánh đa ý định 3.6 trong `dieu_tuyen.py`) và **bộ kiểm toán độc lập** (`run_claim_level_audit.py`).

Mỗi câu trả lời được tách thành các phát biểu theo 9 nhóm (`TIEN`, `THOI_GIAN_TY_LE`, `KY_LUAT`, `NGHIA_VU_QUYEN_LOI`, `DIEU_KIEN_HOC_VU`, `DIA_DIEM`, `LIEN_HE`, `PHAM_VI`, `THONG_TIN_BO_SUNG`) và gán nhãn `SUPPORTED` / `CONTRADICTED` / `NOT_IN_EVIDENCE`:
- **Sửa lỗi regex cắt cụt số điện thoại (`bo_sinh.py` `_cat_gon`):** Sửa `r"(?:\s+(?:\d+|[a-zA-Z])[\.\)])+$"` thành `r"(?<=[\.\!\?])\s+(?:\d{1,2}|[a-zA-Z])[\.\)]$"` để không cắt ` 465.` ở cuối `(0208) 3856 465.` trong `#112`.
- **Chặn câu trả lời lưu sẵn trái nguồn hoặc tự thêm chi tiết (`bo_danh_gia_can_cu.py`):** Khi `QA_EXACT`/`QA_FUZZY` có phát biểu `CONTRADICTED` hoặc `NOT_IN_EVIDENCE`, hệ thống từ chối câu trả lời lưu sẵn và chuyển về BM25 trực tiếp trên đoạn văn bản xác minh (hoặc `THIEU_CAN_CU`).
- **Hậu kiểm runtime trước khi trả frontend (`bo_sinh.py` & `dieu_tuyen.py`):** Mọi câu trả lời BM25 hoặc đa ý định phải vượt qua `phan_tich_va_kiem_chung_phat_bieu` trước khi gửi về UI.

## 2. Kết quả tái hiện 6 trường hợp có bằng chứng (Trước sửa -> Sau sửa)

### Q&A #16 – Nghĩa vụ phục vụ sau đào tạo tiến sĩ (`2104/QC-ĐHCNGTVT-TCCB`)
- **Trước sửa (`VERIFIED-PASS-RECHECK.json`):** `CHUNK_MATCH_PASS` (`QA_EXACT`) — "Theo Điều 6 Quy chế 2104/QC-ĐHCNGTVT-TCCB, viên chức được cử đi đào tạo tiến sĩ bằng kinh phí của Nhà trường phải có cam kết phục vụ tại trường tối thiểu gấp 03 lần thời gian đào tạo. Trường hợp tự ý bỏ việc hoặc chuyển công tác trước thời hạn cam kết phải bồi"
- **Sau sửa (`FINAL-415-RETEST.json`):** **`CHUNK_MATCH_PASS`** (`BM25`, `DA_TRA_LOI`) — "Căn cứ theo thông tin và quy định chính thức của Trường ĐH Công nghệ Giao thông vận tải:  Điều 6. Chế độ hỗ trợ giảng viên học nghiên cứu sinh và bồi dưỡng chuyên môn 1. Giảng viên được cử đi học tiến sĩ trong nước hoặc nước ngoài được Nhà trường hỗ trợ 100% h"

### Q&A #62 – Chính sách khen thưởng sinh viên tốt nghiệp Giỏi/Xuất sắc (`1710/QĐ-ĐHCNGTVT`)
- **Trước sửa (`VERIFIED-PASS-RECHECK.json`):** `OFFICIAL_SOURCE_PASS` (`BM25`) — "Căn cứ theo thông tin và quy định chính thức của Trường ĐH Công nghệ Giao thông vận tải:  4. Hạng tốt nghiệp được xác định căn cứ vào điểm trung bình chung tích lũy toàn khoá được quy định tại khoản 4 Điều 1 0 của Quy chế này, trong đó, hạng tốt nghiệp của sin"
- **Sau sửa (`FINAL-415-RETEST.json`):** **`VALID_ABSTAIN`** (`ABSTAIN`, `THIEU_CAN_CU`) — "Không tìm thấy đoạn văn bản căn cứ nào trong kho dữ liệu.  Bạn có thể kết nối trực tiếp với Cán bộ tư vấn qua Live Chat để được hỗ trợ chính xác.  *(Trợ lý AI UTT chỉ cung cấp thông tin dựa trên các quy chế, quy định và thông báo đã được Nhà trường ban hành và"

### Q&A #15 – Điểm F hoặc bị kỷ luật khi xét học bổng (`512/QD-DHCNGTVT-CTHSSV`)
- **Trước sửa (`VERIFIED-PASS-RECHECK.json`):** `CHUNK_MATCH_PASS` (`QA_EXACT`) — "Không. Theo quy định của Nhà trường, sinh viên có bất kỳ học phần nào bị điểm F trong học kỳ xét hoặc bị kỷ luật từ mức Khiển trách trở lên sẽ không được đưa vào danh sách xét cấp học bổng khuyến khích học tập kỳ đó."
- **Sau sửa (`FINAL-415-RETEST.json`):** **`VALID_ABSTAIN`** (`ABSTAIN`, `THIEU_CAN_CU`) — "Không tìm thấy đoạn văn bản căn cứ nào trong kho dữ liệu.  Bạn có thể kết nối trực tiếp với Cán bộ tư vấn qua Live Chat để được hỗ trợ chính xác.  *(Trợ lý AI UTT chỉ cung cấp thông tin dựa trên các quy chế, quy định và thông báo đã được Nhà trường ban hành và"

### Q&A #75 – Tân sinh viên ngoại tỉnh đăng ký KTX (`215/QD-DHCNGTVT-KTX`)
- **Trước sửa (`VERIFIED-PASS-RECHECK.json`):** `CHUNK_MATCH_PASS` (`QA_EXACT`) — "Theo Điều 3 Quy định KTX 215/QD-DHCNGTVT-KTX, tân sinh viên khóa mới là đối tượng thuộc Ưu tiên 1 được xét duyệt vào ở KTX UTT. Nhà trường bố trí phòng ở đầy đủ tiện nghi, wifi, an ninh 24/7 tại cả cơ sở Hà Nội và Vĩnh Phúc cho tân sinh viên ở xa."
- **Sau sửa (`FINAL-415-RETEST.json`):** **`CHUNK_MATCH_PASS`** (`BM25`, `DA_TRA_LOI`) — "Căn cứ theo thông tin và quy định chính thức của Trường ĐH Công nghệ Giao thông vận tải:  Điều 3. Đối tượng ưu tiên xét duyệt vào ở Ký túc xá UTT 1. Ưu tiên 1: Tân sinh viên khóa mới; sinh viên thuộc diện chính sách xã hội (con liệt sĩ, thương bệnh binh, hộ ng"

### Q&A #8 – Điểm sàn CNTT 2025 (`312/TB-HĐTS-2025` vs web UTT `a16360.html`)
- **Trước sửa (`VERIFIED-PASS-RECHECK.json`):** `CHUNK_MATCH_PASS` (`BM25`) — "Căn cứ theo thông tin và quy định chính thức của Trường ĐH Công nghệ Giao thông vận tải:  Mục 1. Điểm sàn theo kết quả thi tốt nghiệp THPT 2025 - Khối ngành Công nghệ thông tin, Kỹ thuật ô tô, Logistics: Điểm sàn từ 18.00 đến 21.00 điểm. - Khối ngành Kỹ thuật "
- **Sau sửa (`FINAL-415-RETEST.json`):** **`CHUNK_MATCH_PASS`** (`BM25`, `DA_TRA_LOI`) — "Căn cứ theo thông tin và quy định chính thức của Trường ĐH Công nghệ Giao thông vận tải:  Mục 1. Điểm sàn theo kết quả thi tốt nghiệp THPT 2025 - Khối ngành Công nghệ thông tin, Kỹ thuật ô tô, Logistics: Điểm sàn từ 18.00 đến 21.00 điểm. - Khối ngành Kỹ thuật "
- **Lưu ý xuất xứ #8:** Đáp án khớp đoạn DB `312/TB-HĐTS-2025` (`CHUNK_MATCH_PASS`, Nhóm B không có PDF gốc trên đĩa), nhưng **mâu thuẫn với thông báo công khai ngày 21/07/2025 trên `utt.edu.vn` (`a16360.html`)**. Chi tiết tại [SOURCE-CONTRADICTIONS.md](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/FINAL-SYSTEM-FIX/SOURCE-CONTRADICTIONS.md).

### Q&A #112 – Địa chỉ trụ sở chính & số điện thoại (`01/GT-DHCNGTVT`)
- **Trước sửa (`VERIFIED-PASS-RECHECK.json`):** `CHUNK_MATCH_PASS` (`BM25`) — "Căn cứ theo thông tin và quy định chính thức của Trường ĐH Công nghệ Giao thông vận tải:  2. Địa chỉ các cơ sở đào tạo của UTT tại miền Bắc: - Trụ sở chính tại Hà Nội: Số 54 phố Triều Khúc, phường Thanh Liệt, quận Thanh Xuân, TP. Hà Nội. Điện thoại: (024) 3854"
- **Sau sửa (`FINAL-415-RETEST.json`):** **`CHUNK_MATCH_PASS`** (`BM25`, `DA_TRA_LOI`) — "Căn cứ theo thông tin và quy định chính thức của Trường ĐH Công nghệ Giao thông vận tải:  2. Địa chỉ các cơ sở đào tạo của UTT tại miền Bắc: - Trụ sở chính tại Hà Nội: Số 54 phố Triều Khúc, phường Thanh Liệt, quận Thanh Xuân, TP. Hà Nội. Điện thoại: (024) 3854"

## 3. Lỗi phát biểu phát hiện hồi cứu trên toàn bộ 415 lượt (`CLAIM-LEVEL-FAILURES.csv`)

- **Tổng số phát biểu `CONTRADICTED` / `NOT_IN_EVIDENCE` phát hiện hồi cứu trong `VERIFIED-PASS-RECHECK.json`:** **`63`** (thuộc `#4, #9, #15, #16, #39, #59, #62, #63, #75, #80, #104, #107, #112`).
- **Số lỗi phát biểu còn sót trên lượt trả lời ở `FINAL-415-RETEST.json`:** **`0`**.
- **Số PASS bị hạ cấp khi bật bộ kiểm chứng chặt:** **`8`** (`#15` × 3 → `VALID_ABSTAIN`, `#62` × 3 → `VALID_ABSTAIN`, `#4` ORIG & STUDENT → `FALSE_ABSTAIN`).
- **Chi tiết từng dòng:** [CLAIM-LEVEL-FAILURES.csv](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/FINAL-SYSTEM-FIX/CLAIM-LEVEL-FAILURES.csv).
