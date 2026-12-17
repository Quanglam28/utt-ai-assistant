# FINAL RAG QUALITY GATE – KHÓA BASELINE DEMO TRÊN STAGING

> **Kết luận tổng thể:** **`DEMO-READY ON STAGING`**  
> **Môi trường khóa:** PostgreSQL staging `127.0.0.1:5435/utt_ai_assistant_staging`, `BAT_LLM=False`, `GEMINI_API_KEY=""`, `FAISS_ACTIVE=False`, `BAT_SUBCHUNK_DIEU=False`. Không thay đổi production, không bật Gemini/FAISS, không tự khôi phục thêm Q&A.

---

## 1. TỔNG HỢP KẾT QUẢ QUALITY GATE (`PASS` / `FAIL` / `SAFE_ABSTAIN`)

| Hạng mục | Trạng thái | Chi tiết kiểm chứng |
|---|---|---|
| Bộ hồi quy đa điều kiện (`INTENT-REGRESSION-RESULTS.json`) | **29/30 PASS, 1 SAFE_ABSTAIN** | 7/7 khóa K74/K75/không nêu khóa PASS; 9/10 `#13/#32` PASS; 13/13 học phí–học bổng, `D10`, `T5/P5/P6`, Nhóm C/D, câu ngoài benchmark & Live Chat PASS |
| `Q13_K74` (*"Sinh viên K74 bị điểm F..."*) | **`FAIL` (completeness) / `SAFE_ABSTAIN`** | Đối chiếu `368/QĐ-ĐHCNGTVT` tr.2 chỉ có `"Loại F (dưới 4.0): 0.0 (Không đạt, bắt buộc phải học lại học phần)"`, **không nêu** quy tắc tính GPA tích lũy trước khi học lại. Hệ thống trả `THIEU_CAN_CU` (không dùng `1710`, không suy đoán). Giữ nguyên kết quả `FAIL` theo tiêu chí đầy đủ và ghi nhận `SAFE_ABSTAIN`. |
| Kiểm tra Truncation (*"Quy định mức học phí và chính sách học bổng khuyến khích của UTT?"*) | **PASS (Đã sửa lỗi cắt chữ)** | Đã sửa `nd_sach[:550]` ở `dieu_tuyen.py` sang ngắt câu/dòng gọn ở 850 ký tự; phản hồi hiển thị trọn vẹn cả 4 mục của Điều 4 QĐ `512/QD-DHCNGTVT-CTHSSV` (tới *"tích lũy tối thiểu 14 tín chỉ."*) và phần mức học phí báo chưa đủ căn cứ. |
| Xác minh Citation `#13` (`f9c22986-62ed-4320-9307-a7e2b5ae04da`) | **PASS** | Đã đối chiếu trực tiếp PostgreSQL, số trang in và nội dung Điều/Khoản (xem Mục 2). |
| Kiểm thử Chrome thật (Playwright `channel="chrome"`) | **PASS** | 5/5 luồng UI (`HOC_PHI_HOC_BONG`, `D10`, `K74`, `K75`, `Q13_K74`) + mở Live Chat `opened: True` (xem Mục 3). |
| Cập nhật Slide Canva (`116 / 34`, `77,3% / 22,7%`) | **PASS** | Đã cập nhật biểu đồ & số liệu `UTT_AI_ASSISTANT_DATA_METHOD_PREMIUM.pptx` (18 slides) và `PRESENTATION-SPEAKER-NOTES.md`, giữ nguyên phần hạn chế, không tuyên bố 100%. |

---

## 2. XÁC MINH SỐ TRANG & CITATION `#13` (`f9c22986-62ed-4320-9307-a7e2b5ae04da`)

- **Trong `doan_tai_lieu`:** `ma_doan = f9c22986-62ed-4320-9307-a7e2b5ae04da` có `so_trang = 19`, `duong_dan_tieu_de = "Quy chế đào tạo 1710/QĐ-ĐHCNGTVT > Trang 19"`, số trang in trên PDF là **`19`**, chứa **Điều 9 Khoản 3.6** (tính điểm TBC tích lũy theo điểm cao nhất) và **Điều 9 Khoản 5a** (học lại bắt buộc/tự chọn).
- **Trong `kho_hoi_dap`:** Q&A `#13` (`ac23ef00-476e-453b-a044-3fa72c11e6ad`) lưu `dieu_khoan = "Điều 9, Điều 10"`, `so_trang = 15` (là trang định nghĩa `F: dưới 4,0` tại Điều 9 Khoản 3.4c).
- **Giải thích & Khắc phục chênh lệch trang 15 vs trang 19:** Hàm truy xuất Q&A trong `dieu_tuyen.py` (dòng 932) trước đây ưu tiên `qa_tot_nhat.so_trang` (`15`) và chỉ lấy `doan_goc.so_trang` (`19`) khi trường này `None`. **Đã sửa tối thiểu tại `dieu_tuyen.py` dòng 937** để luôn lấy `so_trang_nguon_thuc_te = doan_goc.so_trang` khi có `doan_goc`. Sau khi sửa: `Q13_EXACT`, `Q13_FUZZY`, `Q13_K75` và giao diện Chrome thật đều xuất đúng **`so_trang = 19`** khớp 100% với `ma_doan = f9c22986-62ed-4320-9307-a7e2b5ae04da`; `Q13_K74` giữ `THIEU_CAN_CU`. Cả 4 đoạn liên kết trong `hoi_dap_nguon` (`f9c22986` tr.19, `9272a128` tr.15, `64d8903f` tr.21, `b6f0623f` tr.4) đều thuộc `1710/QĐ-ĐHCNGTVT` và hỗ trợ trực tiếp nội dung câu trả lời về điểm F.

---

## 3. KẾT QUẢ KIỂM THỬ GIAO DIỆN CHROME THẬT (`http://127.0.0.1:5173/`)

Thực hiện qua Playwright (`browser: chrome`, kết quả lưu tại `browser_quality_gate_results.json`):
1. **Học phí + Học bổng:** Hiển thị đúng 2 ý (ý mức học phí báo chưa đủ căn cứ; ý học bổng từ `512/QD-DHCNGTVT-CTHSSV` Trang 1), **không cắt chữ**, chỉ có **1 citation** thuộc `512`.
2. **`D10`:** Hiển thị đủ 2 ý (miễn giảm con thương binh & học bổng xuất sắc) kèm **2 citation** thuộc `512/QD-DHCNGTVT-CTHSSV`.
3. **`K74` / `K75`:** `K74` trích `368/QĐ-ĐHCNGTVT` Trang 1; `K75` trích `1710/QĐ-ĐHCNGTVT` Trang 8.
4. **`Q13_K74`:** Từ chối an toàn (`"Chưa có căn cứ xác minh chính thức trong cơ sở dữ liệu."`), không dùng `1710`, hiển thị nút `"Liên hệ Cán bộ tư vấn (Live Chat)"`.
5. **Mở Live Chat:**
   - Khi câu hỏi từ chối hoàn toàn (`Q13_K74`), nút `"Liên hệ Cán bộ tư vấn (Live Chat)"` hiển thị ngay dưới tin nhắn và bấm mở được khung Live Chat (`live_chat_opened: True`).
   - Ghi nhận thực tế giao diện: với câu đa ý định chỉ thiếu căn cứ một phần (`HOC_PHI_HOC_BONG`, `co_trang_thai = DA_TRA_LOI`), nút Live Chat inline trong bong bóng tin nhắn không tự hiện (chỉ hiện nút Live Chat chung trên giao diện, `live_chat_btns = 1`), người dùng vẫn mở được Live Chat qua nút chung.

---

## 4. CÁC TỆP ĐÃ THAY ĐỔI & MÃ HASH KHÓA BASELINE (SHA-256)

| Thành phần | Trạng thái | SHA-256 |
|---|---|---|
| [`du_lieu/kho_hoi_dap.json`](file:///d:/UTT%20%20CHATBOX/du_lieu/kho_hoi_dap.json) | Không đổi (150 Q&A gốc) | `960a55fd8b70d36da97ce5dc63800720b67964512c5b77a5d598aa167b63b8f7` |
| [`backend/ung_dung/tien_ich/phan_dinh_khoa.py`](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/tien_ich/phan_dinh_khoa.py) | Thêm mới (phân định khóa & chủ đề) | `4f3992b0b9557b1ca11e9c890599106d6fee05e3acfa3b73727d247fea785ceb` |
| [`backend/ung_dung/api/v1/dieu_tuyen.py`](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/api/v1/dieu_tuyen.py) | Đã sửa (tách ý, lọc F, chống cắt chữ, khớp `so_trang` theo `ma_doan`) | `951361bb5eed0b25620a8ec6f450338c7ac0906c765f886c45f4a830e37c4c00` |
| [`backend/ung_dung/tao_cau_tra_loi/bo_danh_gia_can_cu.py`](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/bo_danh_gia_can_cu.py) | Đã sửa (học phí 512, khóa & chủ đề) | `b165d8b2efb8921a6147fe6d3c381040ce960df4b3bc077b6216f0b53706527e` |
| [`backend/ung_dung/tim_kiem/bo_reranker.py`](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/tim_kiem/bo_reranker.py) | Đã sửa (khớp khóa & khối lượng 1710) | `d9e34400c1929bf869400730c54b394704667ab91d9e7c01a183a9ed1882ac03` |
| [`backend/ung_dung/tao_cau_tra_loi/bo_sinh.py`](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/bo_sinh.py) | Đã sửa (2 phạm vi khi thiếu khóa, 3/2) | `973a656ef0a3cff580d2d1768b0f7a431daa408bc94e7e81254a6a2bcadf16dd` |
| [`docs/11-presentation-data-method/UTT_AI_ASSISTANT_DATA_METHOD_PREMIUM.pptx`](file:///d:/UTT%20%20CHATBOX/docs/11-presentation-data-method/UTT_AI_ASSISTANT_DATA_METHOD_PREMIUM.pptx) | Đã cập nhật (116/34, 77,3%/22,7%) | `e490415ddfa531a92090f68b09a75b4fd060c62fa8430a9e863169bf786d591a` |

- **Snapshot CSDL staging:** `CON_HIEU_LUC = 116`, `CHO_RA_SOAT = 34`, 4 Q&A `3318` ở `NOI_BO_CAN_BO`, các nguồn `102, 108, 128, 3318, 456` ở `CHUA_XAC_MINH`.

---

## 5. KẾT LUẬN

**`DEMO-READY ON STAGING`** — Hệ thống đạt đầy đủ tiêu chí an toàn dữ liệu, phân quyền RBAC, tách ý định nguyên tử, chọn đúng quy chế theo khóa `K74`/`K75`, không cắt chữ ở phản hồi đa ý định, và vận hành ổn định trên trình duyệt Chrome thật với cấu hình offline staging.
