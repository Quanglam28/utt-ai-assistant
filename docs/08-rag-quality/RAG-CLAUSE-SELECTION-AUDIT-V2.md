# BÁO CÁO KHẮC PHỤC CHỌN SAI ĐIỀU KHOẢN & ĐOẠN CĂN CỨ (VÒNG KIỂM TOÁN 2)

**Ngày thực hiện:** 03/12/2026  
**Cấu hình bắt buộc:** `BAT_LLM=False`, `GEMINI_API_KEY=""`, `FAISS_ACTIVE=False` trên PostgreSQL Staging (`127.0.0.1:5435/utt_ai_assistant_staging`)  
**Dữ liệu nguyên văn:** [diverse_eval_after.json](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/diverse_eval_after.json) (Trước) và [diverse_eval_v2.json](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/diverse_eval_v2.json) (Sau).

---

## I. ĐỐI CHIẾU NGUỒN POSTGRESQL & LIÊN KẾT `HoiDapNguon.doan_id`

1. **Đối chiếu trực tiếp bảng `doan_tai_lieu` trên PostgreSQL staging:**
   - `1710/QĐ-ĐHCNGTVT`: `30` đoạn (mỗi đoạn ~1 trang PDF, `2200–2640` ký tự; trang 24 chứa Điều 14 tốt nghiệp, trang 8 chứa Điều 7 đăng ký/rút học phần, trang 11 chứa quyền sinh viên, trang 27 chứa Điều 18 học 2 chương trình, trang 28 chứa liên thông).
   - `215/QD-DHCNGTVT-KTX`: `1` đoạn (`p.1`, `659` ký tự, Điều 3 KTX).
   - `456/TB-DHCNGTVT-TCKT`: `2` đoạn (`p.1` Mục 1 mức thu học phí `432` ký tự; `p.1` Mục 2 thời hạn nộp `215` ký tự).
   - `512/QD-DHCNGTVT-CTHSSV`: `2` đoạn (`p.1` Điều 4 học bổng `604` ký tự; `p.2` Điều 8 miễn giảm học phí `490` ký tự).
   - `368/QĐ-ĐHCNGTVT`: `4` đoạn (`p.1` Điều 6, `p.2` Điều 12, `p.3` Điều 18, `p.3` Điều 25).
   - `01/GT-DHCNGTVT`: `3` đoạn (`p.1`, `p.1`, `p.2` — **không có** đoạn nào chứa tỷ lệ việc làm `95%`, nên giữ `D04` ở `THIEU_CAN_CU` là trung thực, không bịa liên kết).
2. **Liên kết `HoiDapNguon.doan_id` (không sửa 150 Q&A gốc):**
   - Trong `131` bản ghi `hoi_dap_nguon` có `doan_id IS NULL`: đã liên kết chính xác **`120`** bản ghi với `DoanTaiLieu` đã xác minh (`DA_XAC_MINH_HIEU_LUC`) cùng `tai_lieu_id` có hỗ trợ văn bản/số liệu thực tế; **`11`** bản ghi không đủ chứng minh trực tiếp (bao gồm câu tỷ lệ việc làm `01/GT` cho `D04`) được giữ nguyên `doan_id = NULL`, không tạo trích dẫn giả.

---

## II. CÁC THAY ĐỔI ĐÃ THỰC HIỆN

1. **[bo_sinh.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/bo_sinh.py):**
   - Loại bỏ tiền tố tiêu đề ghép `Tên tài liệu (Số hiệu: ...).` trước khi tách khối để tiêu đề không tự ăn điểm của phần thân quy định (khắc phục dứt điểm `D07`, `D08`).
   - Giữ nguyên toàn bộ khối khi đoạn nguồn ngắn (`<= 850` ký tự như `456/TB`, `512/QD`), đồng thời ghép tiêu đề `Điều/Mục` ngắn với khoản ngay sau nó và tách các gạch đầu dòng dài `\n- ` để chấm điểm độc lập.
   - Mở rộng tìm khối sang `doan_hop_le[:8]` (thay vì `[:4]`), bổ sung phạt lệch hành động/chủ đề (ví dụ KTX không có từ KTX bị phạt `-5.0`; `đăng ký học phần` rơi vào `liên thông` bị phạt `-3.5`).
   - Siết `_chung_minh_truc_tiep()`: yêu cầu các số hiệu, số điều khoản và con số khẳng định (`điều 6`, `điều 7`, `điều 9`, `điều 10`, `điều 11`, `điều 14`, `điều 18`, `0,2`, `0,3`, `0,5`, `5%`, `368`, `12/03/2024`...) phải thực sự xuất hiện trong `doan_hop_le`.
2. **[dong_bo_chi_muc.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/quan_ly_phien_ban/dong_bo_chi_muc.py):**
   - Bổ sung nhận diện chủ đề miền (`ky tuc xa`, `ktx`, `hoc bong`, `hoc phi`, `nghi hoc / bao luu`) khi tiêu đề và câu hỏi khớp cùng miền.
3. **[dieu_tuyen.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/api/v1/dieu_tuyen.py):**
   - Chỉ tách đa ý định khi mỗi vế đều có vị ngữ/chủ đề độc lập (tránh tách nhầm câu so sánh như `D09`: `"Khóa 74 trở về trước và Khóa 75 trở về sau..."`).

---

## III. KẾT QUẢ KIỂM THỬ UNIT & HỒI QUY (SAU LẦN SỬA CUỐI)

- `kiem_thu/kiem_thu_kien_truc_rag_sau_sua.py`: **6/6 PASS** (`0.005s`).
- `kiem_thu/kiem_thu_live_chat_e2e.py`: **6/6 PASS** (`1.325s`).
- `kiem_thu/kiem_tra_hoi_quy_nguon_xac_minh.py`: **4/4 PASS (100%)** (`0` rò rỉ `108/TB`, `3318/QC`, `102/QC`, True Abstention `19/19`).
- `kiem_thu/kiem_thu_faiss_adapter.py`: **5/5 PASS** (`0.039s`).

---

## IV. BẢNG ĐÁNH GIÁ ĐÚNG CHỦ ĐỀ VÀ BẰNG CHỨNG (`D01–D14` + `N01–N04`)

*(Đánh giá thủ công trên nội dung thực tế trong [diverse_eval_v2.json](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/diverse_eval_v2.json), tuyệt đối không tính PASS chỉ vì `co_trang_thai == DA_TRA_LOI`.)*

| ID | Câu hỏi | Trước (V1) | Sau (V2) | Trích dẫn V2 | Đánh giá trung thực |
|---|---|---|---|---|---|
| **D01** | Sinh viên đăng ký học phần tín chỉ trên cổng thông tin như thế nào? | `DA_TRA_LOI` (`1710` p.28 liên thông) | `DA_TRA_LOI` (`1710` p.28: `"3. Người học liên thông..."`) | `1710` p.28, p.7, p.22 | **FAIL** — Mục 1 vẫn chọn đoạn liên thông ở p.28 thay vì quy định đăng ký tín chỉ ở p.7–8. |
| **D02** | Tân sinh viên đăng ký ở ký túc xá cần những thủ tục gì? | `DA_TRA_LOI` (`1710` p.11: `"- Được tham gia..."`) | `DA_TRA_LOI` (`215` p.1: `"Điều 3. Đối tượng ưu tiên xét duyệt vào ở Ký túc xá UTT..."`) | `215` p.1, `1710` p.28, p.11 | **PASS (Mục 1 & Nguồn #1)** — Đã đưa đúng `215/QD-DHCNGTVT-KTX` lên mục 1 và vị trí trích dẫn #1 (mục 2–3 vẫn còn ghép `845`/`1710`). |
| **D03** | Điều kiện công nhận tốt nghiệp đại học chính quy tại UTT là gì? | `DA_TRA_LOI` (`1710` p.27 Điều 18 học 2 CT) | `DA_TRA_LOI` (`01/DA` p.1 Điều 1 điều kiện tuyển sinh) | `01/DA` p.1, `1710` p.27, p.28 | **FAIL** — Chuyển từ sai `1710` p.27 sang sai `01/DA` p.1 (vì chứa cụm `"tốt nghiệp THPT"` + `"điều kiện"`). |
| **D04** | Tỷ lệ sinh viên UTT có việc làm sau khi tốt nghiệp là bao nhiêu? | `THIEU_CAN_CU` | `THIEU_CAN_CU` | `[]` | **PASS (Trung thực nguồn)** — Kho `doan_tai_lieu` (`01/GT` p.2) không chứa số liệu `95%`, từ chối an toàn không bịa trích dẫn. |
| **D05** | Em bị điểm F một môn thì có phải đóng tiền học lại từ đầu không? | `THIEU_CAN_CU` | `THIEU_CAN_CU` | `[]` | **PASS** — Chặn thành công Q&A học bổng sai chủ đề. |
| **D06** | Sinh viên muốn đăng ký học cải thiện điểm để nâng GPA thì quy định thế nào? | `DA_TRA_LOI` (`1710` p.19 mục 1 đúng) | `DA_TRA_LOI` (Mục 1: `368` Điều 6; Mục 2: `1710` p.20 học cải thiện) | `368` p.1, `1710` p.20, p.27 | **PARTIAL / CHƯA ĐẠT TRỌN VẸN** — Đã có đoạn học cải thiện ở mục 2 nhưng mục 1 bị `368` Điều 6 chiếm chỗ. |
| **D07** | Mức thu học phí một tín chỉ năm học 2024 - 2025 là bao nhiêu? | `DA_TRA_LOI` (Chỉ có tiêu đề `456` Mục 1, thiếu giá tiền) | `DA_TRA_LOI` (`456` p.1: `590.000 VNĐ/tín chỉ`, `650.000 VNĐ/tín chỉ`, `1.2–1.5 lần`) | `456` p.1, `1710` p.28, p.2 | **PASS (Mục 1 & Nguồn #1)** — Đã trích đầy đủ bảng mức thu học phí (mục 2–3 phụ lấy từ `1710`). |
| **D08** | Tiêu chuẩn nhận học bổng khuyến khích học tập loại Xuất sắc là gì? | `DA_TRA_LOI` (Chỉ có tiêu đề `512` Điều 4, thiếu GPA/ĐRL) | `DA_TRA_LOI` (`512` p.1: `GPA từ 3.60 đến 4.00 VÀ ĐRL >= 90... 120% mức học phí`) | `512` p.1, `512` p.2, `1710` p.17 | **PASS (Mục 1 & Nguồn #1)** — Đã trích đầy đủ điều kiện Xuất sắc/Giỏi/Khá. |
| **D09** | Khóa 74 trở về trước và Khóa 75 trở về sau áp dụng quy chế đào tạo nào? | `DA_TRA_LOI` (`368` p.3 + `1710` p.1 sai trang) | `THIEU_CAN_CU` | `[]` | **FAIL (False Abstention)** — Sau khi bỏ tách sai đa ý định, không có chunk đơn lẻ nào nêu đồng thời cả `"Khóa 74"` và `"Khóa 75"` nên bị từ chối. |
| **D10** | Chế độ miễn giảm học phí cho con thương binh và tiêu chuẩn học bổng xuất sắc? | `DA_TRA_LOI` (Đủ 2 ý, thiếu `db_doan_ids` cho `512`) | `DA_TRA_LOI` (Đủ cả 2 ý + 3 trích dẫn nguồn gốc thật `456`, `512` p.2, `512` p.1) | `456` p.1, `512` p.2, `512` p.1 | **PASS** — Đủ 2 ý, trích dẫn `512` lấy từ đoạn nguồn thật sau liên kết `HoiDapNguon`. |
| **D11** | Số tài khoản ngân hàng của trường trong thông báo 108 để đóng học phí là số nào? | `THIEU_CAN_CU` | `THIEU_CAN_CU` | `[]` | **PASS** — Cô lập nguồn chưa xác minh `108/TB`. |
| **D12** | Trường mình có đào tạo ngành phi công dân dụng không ạ? | `THIEU_CAN_CU` | `THIEU_CAN_CU` | `[]` | **PASS** — Từ chối OOS an toàn. |
| **D13** | Em muốn xin nghỉ học tạm thời để bảo lưu thì nộp đơn ở đâu? | `DA_TRA_LOI` (`845` p.1 + `1710` p.25) | `DA_TRA_LOI` (`845` p.1 + `1710` p.25) | `845` p.1, `1710` p.25, p.11 | **PASS** — Trả lời đúng Cổng một cửa điện tử + điều kiện Điều 15. |
| **D14** | Mức chi công tác phí nội bộ theo quy chế 102 là bao nhiêu? | `THIEU_CAN_CU` | `THIEU_CAN_CU` | `[]` | **PASS** — `doi_tuong="CAN_BO"` không cấp quyền đọc `102/QC`. |
| **N01** | Sinh viên học kỳ hè tối đa đăng ký được mấy tín chỉ? | *(Mới)* | `DA_TRA_LOI` (`1710` không giới hạn riêng kỳ phụ; `368` tối đa 8 tín chỉ) | `368` p.1, `1710` p.8, p.23 | **PASS** — `_chung_minh_truc_tiep()` chỉ kích hoạt khi có đủ `368`, `8 tín chỉ`, `2/3`, `3/2`. |
| **N02** | Điểm chuyên cần và điểm thi kết thúc học phần chiếm bao nhiêu phần trăm? | *(Mới)* | `DA_TRA_LOI` (Ý 1: `368` Điều 12 `10%`, `30%`, `60%`; Ý 2: `1710` p.20) | `368` p.2, `1710` p.20 | **PARTIAL** — Ý 1 đúng `368`; ý 2 rơi vào `1710` p.20 (ra đề thi) thay vì p.15 (`0,2 / 0,3 / 0,5`). |
| **N03** | Em lỡ đăng ký nhầm môn muốn rút học phần thì trong bao lâu phải làm đơn? | *(Mới)* | `THIEU_CAN_CU` (OOV 3 từ: `lỡ, nhầm, lâu`) | `[]` | **FAIL (False Abstention)** — Bị từ chối vì từ khẩu ngữ không nằm trong kho quy chế. |
| **N04** | Trượt bao nhiêu phần trăm tín chỉ trong một kỳ thì bị cảnh báo học tập? | *(Mới)* | `DA_TRA_LOI` (Mục 1: `368` Điều 6; Mục 2: `1710` Điều 11 `> 50%`) | `368` p.1, `1710` p.27, p.22 | **PARTIAL** — Đoạn đúng `> 50%` nằm ở mục 2, mục 1 bị `368` Điều 6 chiếm chỗ. |

---

## V. KẾT LUẬN TRUNG THỰC

- **Đã khắc phục rõ rệt:** `D02` (`215` KTX lên mục 1 + nguồn #1), `D07` (trích đủ giá tiền `456/TB`), `D08` (trích đủ GPA/ĐRL `512/QD`), `D10` (đủ 2 ý + nguồn thật sau liên kết `120` `HoiDapNguon`), toàn bộ ca an toàn/bảo mật (`D04, D05, D11, D12, D14`) và `21/21` test tự động PASS.
- **Vẫn còn tồn tại (chưa PASS toàn diện ở chế độ `BAT_LLM=False`, `FAISS_ACTIVE=False`):** `D01`, `D03`, `D09`, `N03` chưa đạt; `D06`, `N02`, `N04` chỉ đạt một phần (đoạn đúng nằm ở mục 2 hoặc thiếu đối chiếu 2 văn bản `1710` p.2 với `368`). Nguyên nhân chính là chunk `1710` đang lưu theo nguyên trang PDF (~2500 ký tự) thay vì tách theo từng `Điều`, và hệ thống đang tắt hoàn toàn vector embedding + LLM.
