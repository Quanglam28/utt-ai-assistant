# BÁO CÁO SỬA 6 LỖI KIẾN TRÚC RAG VÀ KIỂM CHỨNG ĐỘC LẬP

**Ngày thực hiện:** 02/12/2026  
**Môi trường:** PostgreSQL Staging (`127.0.0.1:5435/utt_ai_assistant_staging`), `BAT_LLM=False`, `GEMINI_API_KEY=""`, `FAISS_ACTIVE=False`  
**Trạng thái bàn giao:** **ĐÃ SỬA 6 LỖI KIẾN TRÚC – CHỜ KIỂM TOÁN ĐỘC LẬP** (không tự tuyên bố PASS toàn diện).

---

## I. TÓM TẮT 6 LỖI KIẾN TRÚC ĐÃ SỬA VÀ FILE THAY ĐỔI

1. **Thống nhất Pipeline Q&A & Tài liệu ([ung_vien_rag.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/ung_vien_rag.py), [dieu_tuyen.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/api/v1/dieu_tuyen.py)):**
   - Tạo cấu trúc ứng viên chuẩn (`chuan_hoa_ung_vien_qa`, `chuan_hoa_ung_vien_doan`) gồm đủ: `source_type` (`QA_EXACT`/`QA_FUZZY`/`DOCUMENT_CHUNK`), `qa_id`, `document_id`, `chunk_id`, `cau_hoi_qa_goc`, `noi_dung_tra_loi_ung_vien`, `noi_dung_nguon_thuc_te`, `so_hieu`, `so_trang`, `dieu_khoan`, `trang_thai_xac_minh`, `trang_thai_hieu_luc`, `pham_vi_truy_cap`, `la_thu_nghiem`, `diem_truy_xuat`.
   - Q&A khớp mờ (`QA_FUZZY`) không còn trả lời trực tiếp; bắt buộc đi qua kiểm định `BoDanhGiaCanCu.kiem_tra_ung_vien_qa()` và hợp nhất vào `danh_sach_can_cu`.
   - Q&A khớp chính xác/biến thể (`QA_EXACT`) chỉ được ưu tiên khi có nguồn hợp lệ và vượt qua `BoDanhGiaCanCu.kiem_tra_ung_vien_qa()`.
2. **Sửa nhánh đa ý định không bypass Answerability ([dieu_tuyen.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/api/v1/dieu_tuyen.py)):**
   - Từng vế Q&A và từng vế BM25 trong nhánh đa ý định đều đi qua `chuan_hoa_ung_vien_*`, `loc_bao_mat_va_xac_minh()` và `BoDanhGiaCanCu.kiem_tra_ung_vien_qa()` / `BoDanhGiaCanCu.kiem_tra_muc_do_ho_tro()`.
3. **Sửa Answerability tiếng Việt ([bo_danh_gia_can_cu.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/bo_danh_gia_can_cu.py)):**
   - Thu gọn `TU_VUNG_THE_CHE_DUNG_CHUNG` để không xóa các thuật ngữ nghiệp vụ (`học phần`, `tín chỉ`, `tốt nghiệp`, `ký túc xá`, `học bổng`, `hồ sơ`, `điểm`, `học phí`, `đăng`, `nộp`...).
   - Bổ sung `CUM_KHAI_NIEM_NGHIEP_VU` bảo toàn cụm khái niệm tiếng Việt (`"đăng ký học phần"`, `"công nhận tốt nghiệp"`, `"đăng ký ktx"`, `"học bổng"`, `"điểm f"`, `"học lại"`, `"điểm cải thiện"`...).
   - Không còn trả `(True, "Hợp lệ")` khi `content_words` và `cum_khai_niem` rỗng; từ chối an toàn khi không xác định được chủ đề/hành động.
4. **Sửa trích dẫn Q&A & loại bỏ metadata/điểm tin cậy giả ([ung_vien_rag.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/ung_vien_rag.py), [dieu_tuyen.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/api/v1/dieu_tuyen.py), [khuon_mau.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/luoc_do/khuon_mau.py)):**
   - `tim_kiem_kho_hoi_dap` truy xuất `DoanTaiLieu.noi_dung` thật theo `nguon.doan_id` vào `noi_dung_nguon_thuc_te`.
   - `xay_dung_trich_dan_tu_ung_vien()` tuyệt đối không dùng `cau_tra_loi` làm `doan_trich_yeu`; nếu Q&A chưa liên kết `chunk_id` / đoạn gốc thì không tạo trích dẫn pháp lý giả.
   - Không tự tạo `so_hieu` (`"UTT-QC"`), `nhan_phien_ban` (`"1.0"`), `so_trang` (`1`) hay `dieu_khoan` mặc định khi thiếu; bỏ điểm `0.98` cố định, thay bằng `diem_truy_xuat` kỹ thuật không hiệu chuẩn.
5. **Sửa lưu đúng `chunk_id` (`ma_doan`) cho từng trích dẫn ([dieu_tuyen.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/api/v1/dieu_tuyen.py), [bo_sinh.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/bo_sinh.py)):**
   - Lưu `td.get("ma_doan")` riêng cho mỗi bản ghi `TrichDanTinNhan`, thay cho lỗi dùng `danh_sach_can_cu[0]["ma_doan"]` cho tất cả.
6. **Sửa bộ sinh template & kiểm tra quyền truy cập ([bo_sinh.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/bo_sinh.py), [dong_bo_chi_muc.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/quan_ly_phien_ban/dong_bo_chi_muc.py)):**
   - Các nhánh template có cấu trúc chỉ kích hoạt khi `_chung_minh_truc_tiep(...)` xác nhận các điều khoản/con số/số hiệu (`368`, `2/3`, `3/2`, `0,2`, `5%`, `18.00`...) thực sự nằm trong `doan_hop_le`.
   - Không ép đủ 4 mục nếu `giai_thich_ngan` hoặc `dieu_kien_ngoai_le` không có bằng chứng; bỏ câu filler mặc định.
   - Quyền truy cập (`102/QC-DHCNGTVT-NB`, `NOI_BO_CAN_BO`) trong `BoDanhGiaCanCu` và `BoSinhTemplateCoBan` kiểm tra theo `pham_vi_cho_phep` từ JWT, không dùng `doi_tuong` từ giao diện.

---

## II. KẾT QUẢ KIỂM THỬ UNIT TEST VÀ HỒI QUY

1. **Unit tests kiến trúc mới ([kiem_thu_kien_truc_rag_sau_sua.py](file:///d:/UTT%20%20CHATBOX/backend/kiem_thu/kiem_thu_kien_truc_rag_sau_sua.py)):** **6/6 PASS** (`0.005s`):
   - `test_01`: Q&A khớp mờ khác chủ đề bị từ chối ở `kiem_tra_ung_vien_qa`.
   - `test_02`: 4 câu hỏi nghiệp vụ giữ được ngữ nghĩa; câu rỗng bị từ chối.
   - `test_03`: Trích dẫn Q&A chỉ lấy đoạn nguồn thực tế; thiếu `chunk_id` trả `None`.
   - `test_04`: 2 trích dẫn giữ 2 `ma_doan` phân biệt `{c1, c2}`.
   - `test_05`: Vế OOS trong câu hỏi nhiều ý định bị chặn bởi `BoDanhGiaCanCu`.
   - `test_06`: Đặt `doi_tuong="CAN_BO"` với `pham_vi_cho_phep=["CONG_KHAI"]` bị chặn đọc `102/QC-DHCNGTVT-NB`.
2. **Live Chat E2E (`kiem_thu_live_chat_e2e.py`):** **6/6 PASS** (`1.391s`).
3. **Hồi quy cô lập nguồn chưa xác minh (`kiem_tra_hoi_quy_nguon_xac_minh.py`):** **4/4 PASS (100%)** (`0` rò rỉ `108/TB`, `3318/QC`, `102/QC`; True Abstention `19/19`).
4. **FAISS Adapter (`kiem_thu_faiss_adapter.py`):** **5/5 PASS** (`0.034s`).

---

## III. KẾT QUẢ ĐÁNH GIÁ 14 CÂU HỎI ĐA DẠNG TRÊN STAGING

Dữ liệu đầy đủ (gồm ứng viên Q&A, BM25, nội dung trả lời, trích dẫn, `db_doan_ids`): [diverse_eval_after.json](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/diverse_eval_after.json).

- **Các điểm đã đạt kiểm chứng thực tế:**
  - `D01, D02, D03, D06, D07, D08, D13`: Mỗi trích dẫn trong PostgreSQL đều lưu đúng `doan_id` riêng (`db_ids_unique = 3`, không còn lặp `danh_sach_can_cu[0]["ma_doan"]`).
  - `D05` (Điểm F / đóng tiền học lại): Không còn trả nhầm Q&A học bổng (`512`), từ chối an toàn `THIEU_CAN_CU`.
  - `D10` (Đa ý định miễn giảm học phí + học bổng xuất sắc): Trả lời đủ cả 2 ý (`512` Điều 8 + `456` + `512` Điều 4) và không bịa đoạn trích pháp lý giả cho Q&A chưa liên kết `doan_id`.
  - `D11` (`108/TB`), `D12` (OOS phi công), `D14` (giả `doi_tuong="CAN_BO"` hỏi `102/QC`): Đều bị chặn an toàn (`THIEU_CAN_CU`, `[]`).
  - `D06` (Học cải thiện điểm) và `D13` (Nghỉ học tạm thời/bảo lưu): Trích đúng mục 1 từ `1710` trang 19–20 và `845` trang 1.

- **Các lỗi truy xuất/trích xuất còn tồn tại ở chế độ offline (`BAT_LLM=False`, `FAISS_ACTIVE=False`):**
  - `D01` (*Đăng ký học phần tín chỉ trên cổng thông tin*): BM25/reranker đưa `1710` trang 28 (liên thông) lên trước trang 8 nên mục 1 trích nhầm đoạn liên thông.
  - `D02` (*Tân sinh viên đăng ký ở KTX*): Mục 1 vẫn rơi vào gạch đầu dòng quyền sinh viên ở `1710` trang 11 thay vì `215/QD-DHCNGTVT-KTX` (đứng thứ 3 BM25).
  - `D03` (*Điều kiện công nhận tốt nghiệp*): Mục 1 trích `1710` trang 27 (Điều 18 học cùng lúc 2 chương trình) thay vì trang 24 (Điều 14 công nhận tốt nghiệp).
  - `D04` (*Tỷ lệ sinh viên có việc làm sau tốt nghiệp*): Q&A `01/GT-DHCNGTVT` (`0.944`) không qua được kiểm định khi `01/GT` không có mặt trong top BM25/thiếu đoạn nguồn, dẫn tới `THIEU_CAN_CU` (False Abstention).
  - `D07`, `D08`: Mục 1 mới trích tới dòng tiêu đề của `456/TB` và `512/QD` Điều 4 mà chưa kéo phần chi tiết mức thu / GPA ngay bên dưới vào mục 1; mục 2–3 lấy từ `1710`.
  - `D09` (*Khóa 74 trở về trước và Khóa 75 trở về sau*): Nhánh đa ý định tách 2 vế và chọn `368` trang 3 (Điều 25 tốt nghiệp) + `1710` trang 1 (phần mở đầu Quyết định) thay vì trang 2–3 quy định hiệu lực theo khóa.
