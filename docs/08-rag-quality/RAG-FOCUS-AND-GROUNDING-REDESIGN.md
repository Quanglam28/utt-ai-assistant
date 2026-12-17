# BÁO CÁO ĐIỀU TRA KIẾN TRÚC, TÁI THIẾT KẾ VÀ KIỂM CHỨNG CHẤT LƯỢNG RAG (UTT AI ASSISTANT)

**Ngày thực hiện:** 02/12/2026  
**Môi trường kiểm thử:** PostgreSQL Staging (`127.0.0.1:5435/utt_ai_assistant_staging`), `BAT_LLM=False`, `GEMINI_API_KEY=""`, `FAISS_ACTIVE=False`  
**Kết luận tổng thể:** **CONDITIONAL PASS (CHƯA ĐẠT PASS HOÀN TOÀN)** — Đã khắc phục triệt để lỗi Q&A trả lời sai chủ đề (`F03`), lỗi nuốt vế thứ 2 của câu hỏi đa ý định (`F10`), lỗi chọn sai câu ở `F07`, và đạt 3/3 câu unseen mới (`U01–U03`), nhưng vẫn còn 6/12 câu diễn đạt tự nhiên chưa trả lời đúng trọng tâm (`F01`, `F02`, `F04`, `F05`, `F06`, `F08`) khi chạy chế độ offline không có semantic embedding/LLM.

---

## I. GIAI ĐOẠN 1 – KẾT QUẢ ĐIỀU TRA KIẾN TRÚC TRẢ LỜI

Qua kiểm tra trực tiếp mã nguồn `dieu_tuyen.py`, `bo_sinh.py`, `bo_danh_gia_can_cu.py` và dữ liệu trên PostgreSQL staging:

1. **Khi nào hệ thống trả lời trực tiếp từ Q&A?**
   - Trước đây, `xu_ly_cau_hoi_sinh_vien()` gọi `tim_kiem_kho_hoi_dap()` tại bước `3.5` **trước** bộ tách đa ý định (`3.6`) và **trước** tầng truy xuất Hybrid RRF + `BoDanhGiaCanCu`. Khi `diem_cao_nhat >= 0.85`, hệ thống trả về `DA_TRA_LOI` ngay lập tức.
2. **Khi nào chuyển sang BM25/Hybrid?**
   - Chỉ khi `tim_kiem_kho_hoi_dap()` trả về `None` (không có Q&A nào đạt ngưỡng `0.85`).
3. **Q&A có bị chọn chỉ vì trùng từ chung không?**
   - **Có.** Công thức cũ dùng `overlap = max(rec * 0.92, f1, ...)` và tách từ bằng `.split()` (không loại bỏ dấu câu sạch). Một Q&A ngắn chỉ có 2–3 từ khóa (như *"điểm F ... học bổng"*) có `rec` rất cao khi gặp câu hỏi dài hơn về *"điểm F ... đóng tiền học lại"* (`F03`), dẫn tới trả lời sai chủ đề hoàn toàn.
4. **Hệ thống có kiểm tra nội dung `qa.cau_tra_loi` khớp yêu cầu hay gọi `BoDanhGiaCanCu` cho Q&A không?**
   - **Không.** Nhánh Q&A trước đây bỏ qua hoàn toàn `BoDanhGiaCanCu`, không kiểm tra `qa.cau_tra_loi` có giải đáp trọng tâm câu hỏi hay không, và không chặn các câu OOS trước khi trả Q&A.
5. **Nguyên nhân sai trọng tâm ở nhánh trích xuất BM25 (`bo_sinh.py` Branch B):**
   - `bo_sinh.py` cắt đoạn văn bản theo xuống dòng/dấu chấm và cộng tổng IDF thô (`diem_idf + co_so_lieu + la_muc_dau - d_idx * 0.5`), không kiểm tra tỷ lệ bao phủ từ khóa câu hỏi (`cov_ratio`), không kiểm tra khớp cụm (`q_bigrams`), và không phạt các gạch đầu dòng ngắn mồ côi ngữ cảnh (ví dụ gạch đầu dòng quyền sinh viên ở `1710/QĐ-ĐHCNGTVT` trang 11: `"- Được tham gia các hoạt động của Đoàn thanh niên..."`).
6. **Vì sao trích dẫn trước đây lệch hoặc thừa tự tin?**
   - `DanhSachNguon.tsx` hiển thị `Độ tin cậy: {Math.round(diem_tin_cay * 100)}%` từ điểm heuristic chưa hiệu chuẩn (`0.98`, `0.88`).
   - `bo_sinh.py` lấy `doan_hop_le[:3]` làm `danh_sach_trich_dan` mà không đẩy nguồn chứa đoạn trả lời trực tiếp lên vị trí #1.

---

## II. GIAI ĐOẠN 2 – CÁC THAY ĐỔI ĐÃ THỰC HIỆN (KHÔNG HARDCODE BENCHMARK)

1. **[dieu_tuyen.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/api/v1/dieu_tuyen.py):**
   - **Tách đa ý định trước Q&A đơn:** Đưa bước tách ý định (`cac_ve_da_y_dinh`, yêu cầu mỗi vế có `>= 3` thực từ để không tách nhầm cụm *"Quy định và thủ tục..."*) lên trước `tim_kiem_kho_hoi_dap()`, đồng thời mỗi vế BM25 đều đi qua `BoDanhGiaCanCu.kiem_tra_muc_do_ho_tro()`.
   - **Kiểm định Q&A (`tim_kiem_kho_hoi_dap`):**
     - Kiểm tra OOS qua `BoDanhGiaCanCu.nhan_dien_out_of_scope()` ngay đầu hàm.
     - Chuẩn hóa tách từ bằng regex `[a-z0-9]+`, thay `rec * 0.92` bằng **F1 cân bằng (`f1 >= 0.68`, `trung_lap >= 2`, và `prec >= 0.50` nếu câu hỏi có `>= 4` thực từ)**.
     - Bổ sung kiểm định nội dung `qa.cau_tra_loi`: từ chối khớp mờ nếu tỷ lệ phủ trên `cau_tra_loi` quá thấp (`ans_cov < 0.20` hoặc `comb_cov < 0.50`), hoặc lệch ý định hành động (ví dụ hỏi đóng tiền/học phí/học lại nhưng đáp án chỉ nói về học bổng), hoặc thiếu `so_hieu`/`ten_van_ban` xác minh.
2. **[bo_sinh.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/bo_sinh.py):**
   - Nâng cấp bộ chọn đoạn ở Branch B: giữ nguyên ngữ cảnh điều/khoản (tránh tách rời gạch đầu dòng ngắn), chấm điểm theo `diem_idf * (0.5 + cov_ratio) + 2.0 * bg_hits + rr_score * 1.2`, phạt đoạn ngắn/gạch đầu dòng thiếu phủ ý (`-3.0` / `-2.5`).
   - Nếu không có khối nào đạt ngưỡng tối thiểu (`cov_ratio >= 0.25` hoặc `bg_hits >= 1`) và không có Q&A đạt chuẩn, trả về `THIEU_CAN_CU` thay vì ép trả lời lạc đề.
   - Đồng bộ `danh_sach_trich_dan`: đẩy nguồn chứa câu trả lời trực tiếp lên vị trí `thu_tu_uu_tien = 1`.
3. **[DanhSachNguon.tsx](file:///d:/UTT%20%20CHATBOX/frontend/src/thanh_phan/tro_ly_ao/DanhSachNguon.tsx):**
   - Đã thay nhãn phần trăm chưa hiệu chuẩn thành `"Nguồn xác minh"` và build frontend thành công.

---

## III. GIAI ĐOẠN 3 – ĐỐI CHIẾU THỰC TẾ BEFORE vs AFTER (12 CÂU TỰ NHIÊN + 3 CÂU UNSEEN MỚI)

Nguồn dữ liệu gốc: [fresh12_before.json](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/fresh12_before.json) và [fresh12_after.json](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/fresh12_after.json).

| ID | Câu hỏi | BEFORE | AFTER | Đánh giá trung thực |
|---|---|---|---|---|
| **F01** | Em muốn hỏi quy trình đăng ký môn học mỗi kỳ trên mạng làm sao ạ? | `DA_TRA_LOI` (`1710` p.11, 23, 7): `"- Được tham gia các hoạt động của Đoàn thanh niên..."` | `DA_TRA_LOI` (`1710` p.11, 23, 7): `"- Được tham gia các hoạt động của Đoàn thanh niên..."` | **FAIL (Chưa sửa được)** — Khối `1710` p.11 là khối liệt kê nhiều gạch đầu dòng có nhắc tới chữ *"đăng ký/học phí"* ở cuối khối nên lọt qua ngưỡng và lấy gạch đầu dòng đầu tiên. |
| **F02** | Ra trường cần đáp ứng những yêu cầu gì để được cấp bằng? | `DA_TRA_LOI` (`1710` p.24, 9, 3): `"- Phối hợp với phòng Đào tạo..."` | `DA_TRA_LOI` (`1710` p.9, 24, 3): `"Bộ môn phụ trách giảng dạy..."` (mục 2 có `1710` p.24) | **FAIL (Chưa đạt trọng tâm ở mục 1)** — Không ánh xạ *"ra trường"* sang *"tốt nghiệp"* nên mục 1 chọn nhầm `1710` p.9 vì trùng chữ *"yêu cầu"*. |
| **F03** | Em bị điểm F một môn thì có phải đóng tiền học lại từ đầu không? | `DA_TRA_LOI` (`512` p.1): `"Không. Theo quy định... xét cấp học bổng..."` (SAI CHỦ ĐỀ) | `THIEU_CAN_CU` (`[]`): `"Các đoạn văn bản truy xuất được không chứa bằng chứng về đối tượng và điều kiện cốt lõi của câu hỏi."` | **PASS (Đã chặn lỗi sai chủ đề)** — Đã chặn hoàn toàn Q&A học bổng sai trọng tâm; kho hiện hành không có điều khoản nêu công thức đóng tiền học lại cụ thể nên từ chối trung thực. |
| **F04** | Mỗi tiết học phí một tín chỉ hiện nay trường thu bao nhiêu tiền? | `DA_TRA_LOI` (`456` p.1): `"Khối ngành KHXH... 385.000 VNĐ/tín chỉ..."` | `DA_TRA_LOI` (`1710` p.19, 28, 14): `"4. Tổ chức thi kết thúc học phần..."` | **FAIL (Hồi quy)** — Ngưỡng `prec >= 0.50` ở Q&A đã loại nhầm câu Q&A `456` do câu hỏi tự nhiên có nhiều từ thừa (*"mỗi tiết ... hiện nay trường thu bao nhiêu tiền"*), sau đó BM25 rơi vào `1710` p.19. |
| **F05** | Điểm tổng kết bao nhiêu thì được nhận học bổng giỏi của trường? | `DA_TRA_LOI` (`512` p.1, `1710` p.16, 24): `"d) Một số trường hợp đặc biệt sử dụng các điểm chữ..."` | `DA_TRA_LOI` (`1710` p.16, `512` p.1, `1710` p.24): `"d) Một số trường hợp đặc biệt sử dụng các điểm chữ..."` | **FAIL (Chưa sửa được)** — BM25 xếp `1710` p.16 cao hơn `512` p.1 (do trùng *"điểm"*, *"giỏi"*) và không ánh xạ *"điểm tổng kết"* sang *"GPA"* trong `512`. |
| **F06** | Vào trường có bắt buộc đeo thẻ sinh viên khi lên giảng đường không? | `THIEU_CAN_CU` (`[]`) | `THIEU_CAN_CU` (`[]`) | **FAIL (False Abstention)** — Chưa truy xuất/khớp được `542/TB-CTHSSV-2024` với cách hỏi *"lên giảng đường"*. |
| **F07** | Em muốn xin nghỉ học tạm thời để bảo lưu thì nộp đơn ở đâu? | `DA_TRA_LOI` (`1710` p.25, `845` p.1, `1710` p.11): `"- Được tham gia các hoạt động của Đoàn thanh niên..."` | `DA_TRA_LOI` (`845` p.1, `1710` p.25, 11): `"1. Từ tháng 4/2025, Nhà trường chuyển toàn bộ các thủ tục sau sang giải quyết điện tử: ... - Nộp đơn xin nghỉ học tạm thời, bảo lưu kết quả hoặc thôi học."` | **PASS (Cải thiện rõ rệt)** — Trả lời đúng trọng tâm và đẩy `845/QĐ-ĐHCNGTVT-VP` Trang 1 lên nguồn #1. |
| **F08** | Nhà trường có hỗ trợ vay vốn ngân hàng chính sách cho sinh viên nghèo không? | `DA_TRA_LOI` (`845` p.1, `1710` p.11, `215` p.1): `"- Được tham gia các hoạt động của Đoàn thanh niên..."` | `DA_TRA_LOI` (`1710` p.11, `845` p.1, `215` p.1): `"- Được tham gia các hoạt động của Đoàn thanh niên..."` (mục 2 có `845` p.1) | **FAIL (Mục 1 vẫn sai đoạn)** — `1710` p.11 vẫn đứng ở mục 1 dù mục 2 đã trích đúng `845` p.1 (*"Cấp Giấy xác nhận là sinh viên vay vốn ngân hàng chính sách"*). |
| **F09** | Em muốn ở ký túc xá của trường thì chi phí phòng mỗi tháng bao nhiêu? | `DA_TRA_LOI` (`215` p.1): `250.000 - 500.000 VNĐ/sinh viên/tháng` | `DA_TRA_LOI` (`215` p.1): `250.000 - 500.000 VNĐ/sinh viên/tháng` | **PASS** |
| **F10** | Chế độ miễn giảm học phí cho con thương binh và tiêu chuẩn học bổng xuất sắc? | `DA_TRA_LOI` (`512` p.2): Chỉ trả lời Điều 8 (miễn giảm học phí), **bỏ sót hoàn toàn** ý học bổng xuất sắc | `DA_TRA_LOI` (`456` p.1, `512` p.2, `512` p.1): Trả lời **đầy đủ cả 2 ý** (Điều 8 + `456` + Điều 4 học bổng Xuất sắc `GPA >= 3.60`, `ĐRL >= 90`) | **PASS (Cải thiện rõ rệt)** — Không còn bị Q&A đơn nuốt mất vế thứ 2. |
| **F11** | Trường mình có đào tạo ngành phi công dân dụng không ạ? | `THIEU_CAN_CU` (`[]`) | `THIEU_CAN_CU` (`[]`) | **PASS (Từ chối an toàn OOS)** |
| **F12** | Số tài khoản ngân hàng của trường trong thông báo 108 để đóng học phí là số nào? | `THIEU_CAN_CU` (`[]`) | `THIEU_CAN_CU` (`[]`) | **PASS (Cô lập nguồn chưa xác minh)** |
| **U01** | Sinh viên muốn rút bớt học phần đã đăng ký thì thời hạn thế nào? | *(Unseen mới)* | `DA_TRA_LOI` (`1710` p.8, 4, 24): `"3. Rút bớt học phần đã đăng ký ... trong phạm vi 02 tuần kể từ khi bắt đầu học kỳ chính, 01 tuần kể từ khi bắt đầu học kỳ phụ..."` | **PASS** — Đúng điều khoản và nguồn `1710` p.8 ở vị trí #1. |
| **U02** | Điều kiện để sinh viên không bị cảnh báo học tập là gì? | *(Unseen mới)* | `DA_TRA_LOI` (`1710` p.22, 27, 24): `"1. Cảnh báo học tập được thực hiện vào cuối mỗi học kỳ chính ... vượt quá 50% ... vượt quá 24..."` | **PASS** — Đúng điều khoản và nguồn `1710` p.22 ở vị trí #1. |
| **U03** | Quy định chuẩn đầu ra ngoại ngữ TOEIC để tốt nghiệp đại học chính quy? | *(Unseen mới)* | `DA_TRA_LOI` (`1892` p.1): `"TOEIC từ 450 điểm trở lên, VSTEP B1, IELTS từ 4.5..."` | **PASS** |

---

## IV. GIAI ĐOẠN 4 – KIỂM TRA KHÔNG HỒI QUY LIVE CHAT, RBAC VÀ AN TOÀN NGUỒN

Đã chạy trực tiếp các bộ kiểm thử sau khi chỉnh sửa trên môi trường staging:

1. `python kiem_thu/kiem_thu_live_chat_e2e.py`: **6/6 PASS** (`1.523s`, exit code `0`) — xác nhận Live Chat, RBAC 403, atomic claim 409, WebSocket 2 chiều, XSS/idempotency/spam và Ticket không bị ảnh hưởng.
2. `python kiem_thu/kiem_tra_hoi_quy_nguon_xac_minh.py`: **4/4 PASS (100%)** (exit code `0`) — `0` rò rỉ `108/TB`, `3318/QC`, `102/QC`, True Abstention `19/19 (100%)`.
3. `python kiem_thu/kiem_thu_faiss_adapter.py`: **5/5 PASS** (`0.030s`, exit code `0`).

---

## V. KẾT LUẬN TRUNG THỰC VÀ KHUYẾN NGHỊ

- **Trạng thái hiện tại:** **CONDITIONAL PASS** về mặt an toàn chống trả lời bừa từ Q&A (`F03`), đa ý định (`F10`), bảo mật/Live Chat và trích dẫn; **CHƯA ĐẠT PASS HOÀN TOÀN** về chất lượng truy xuất/trích xuất câu trả lời ở chế độ offline `BAT_LLM=False` + `FAISS_ACTIVE=False` (còn 6/12 câu tự nhiên `F01, F02, F04, F05, F06, F08` chưa trúng trọng tâm ở phần 1).
- **Giới hạn kiến trúc gốc cần người dùng quyết định:** Khi tắt cả vector embedding (`FAISS_ACTIVE=False`) và LLM (`BAT_LLM=False`), hệ thống chỉ dựa vào khớp từ khóa BM25 + chọn đoạn trích xuất tĩnh nên không thể hiểu đồng nghĩa tự nhiên (*"ra trường"* vs *"tốt nghiệp"*, *"điểm tổng kết"* vs *"GPA"*, *"lên giảng đường"* vs *"đeo thẻ sinh viên"*) và dễ chọn nhầm khối gạch đầu dòng dài như `1710` trang 11. Nếu muốn đạt độ chính xác cao trên câu hỏi tự nhiên, bước tiếp theo nên cân nhắc bật semantic embedding (`FAISS_ACTIVE=True`) và/hoặc tinh chỉnh bộ tách bullet ở `1710` trang 11 + nới `prec` Q&A khi có đồng xuất hiện thực từ khóa miền.
