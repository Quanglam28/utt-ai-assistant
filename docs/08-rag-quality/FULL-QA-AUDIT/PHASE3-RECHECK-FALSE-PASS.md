# KIỂM TRA LẠI CÁC TRƯỜNG HỢP `PASS` SAI (PHASE 3 RECHECK)

> **Mục tiêu:** Chấm lại toàn bộ **440** phản hồi của Giai đoạn 3 (`PHASE3-REGRESSION-RESULTS.json`) theo 4 tiêu chí độc lập: (1) giải quyết đúng câu hỏi người dùng, (2) nội dung chính xác, (3) đoạn nguồn chứng minh từng thông tin, (4) đúng quyền/đối tượng/khóa/hiệu lực. Không tính `PASS` chỉ vì có `ma_doan` hay trùng từ khóa.

---

## 1. NGUYÊN NHÂN `PASS` SAI TRONG BỘ CHẤM CŨ

1. Bộ chấm cũ kiểm tra độ phủ giữa **câu hỏi** và **`doan_tai_lieu`** (`q_overlap >= 0.20`), nhưng **không** kiểm tra xem **câu trả lời thực tế** có giải quyết đúng ý câu hỏi hay không, và không chặn các trường hợp trùng từ khóa chung (`"đăng ký"`, `"điểm"`, `"sinh viên"`, `"ưu tiên"`).
2. Hậu quả điển hình ở câu **`#61`** (*"Thí sinh đăng ký nhiều nguyện vọng vào UTT có bị trừ điểm so với nguyện vọng 1 không?"*):
   - Khi bị chốt chặn Q&A từ chối, hệ thống rơi xuống BM25 và trả **Điều 21 Quy chế `1710/QĐ-ĐHCNGTVT` (Trang 28)** về **nghĩa vụ đóng học phí**.
   - Vì câu trả lời chép nguyên văn từ đoạn `1710` tr.28 (có `ma_doan`, đúng số hiệu, không thiếu số liệu), bộ chấm cũ đánh dấu **`PASS`** dù hoàn toàn sai câu hỏi!

---

## 2. DANH SÁCH `7` CA `PASS` SAI ĐƯỢC PHÁT HIỆN KHI CHẤM LẠI `440` PHẢN HỒI CŨ

| Nhóm | Biến thể | Câu hỏi | Citation cũ | Lý do bị đánh dấu `FAIL` khi chấm lại |
|---|---|---|---|---|
| `ACTIVE_115` | `TEST1_ORIGINAL` | *"Thí sinh đăng ký nhiều nguyện vọng vào UTT có bị trừ điểm so với nguyện vọng 1 không?"* (`#61`) | `1710/QĐ-ĐHCNGTVT` tr.28 | Câu hỏi tuyển sinh/nguyện vọng nhưng trả lời Điều 21 đóng học phí (`1710`) |
| `ACTIVE_115` | `TEST3_STUDENT` | *"Ad ơi cho em hỏi thí sinh đăng ký nhiều nguyện vọng vào UTT..."* (`#61`) | `1710/QĐ-ĐHCNGTVT` tr.28 | Câu hỏi tuyển sinh/nguyện vọng nhưng trả lời Điều 21 đóng học phí (`1710`) |
| `ACTIVE_115` | `TEST1_ORIGINAL` | *"Thí sinh khuyết tật hoặc thuộc diện dân tộc thiểu số được..."* | `1710/QĐ-ĐHCNGTVT` tr.25 | Trả lời thiếu khái niệm cốt lõi `['ưu tiên']` (`qa_ov=0.31`) |
| `ACTIVE_115` | `TEST3_STUDENT` | *"Ad ơi cho em hỏi thí sinh khuyết tật hoặc thuộc diện dân tộc thiểu số..."* | `1710/QĐ-ĐHCNGTVT` tr.25 | Trả lời thiếu khái niệm cốt lõi `['ưu tiên']` (`qa_ov=0.31`) |
| `ACTIVE_115` | `TEST1_ORIGINAL` | *"Tân sinh viên ngoại tỉnh có được đăng ký ở Ký túc xá..."* | `215/QD-DHCNGTVT-KTX` tr.1 | Độ khớp từ khóa câu hỏi–câu trả lời thấp (`qa_ov=0.20`; đoạn `215` tr.1 nói về đối tượng ưu tiên & quy định chung) |
| `ACTIVE_115` | `TEST2_PARAPHRASE` | *"Cho hỏi thông tin về: tân sinh viên ngoại tỉnh..."* | `215/QD-DHCNGTVT-KTX` tr.1 | Độ khớp câu hỏi–câu trả lời thấp (`qa_ov=0.20`) |
| `ACTIVE_115` | `TEST3_STUDENT` | *"Ad ơi cho em hỏi tân sinh viên ngoại tỉnh..."* | `215/QD-DHCNGTVT-KTX` tr.1 | Độ khớp câu hỏi–câu trả lời thấp (`qa_ov=0.20`) |

- **Số lượng `PASS` thật khi chấm lại `440` phản hồi Giai đoạn 3:** **`203`** (giảm `7` so với `210` cũ).
- **Sau khi sửa bộ lọc chủ đề trong [phan_dinh_khoa.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/tien_ich/phan_dinh_khoa.py) và chạy lại toàn bộ `440` lượt ([PHASE3-RECHECK-REGRESSION.json](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/FULL-QA-AUDIT/PHASE3-RECHECK-REGRESSION.json)):**
  - Cả **4** biến thể câu **`#61`** (`TEST1`, `TEST2`, `TEST3`, `UNSEEN_6_NGUYEN_VONG`) đều chuyển sang **`SAFE_ABSTAIN` (`THIEU_CAN_CU`)**, không còn trả nhầm `1710` Điều 21 đóng học phí.
  - Tổng kết quả mới (`440` lượt): **`PASS: 196`**, **`SAFE_ABSTAIN: 112`**, **`UNSUPPORTED_ANSWER: 126`**, **`FAIL: 6`**, **`SECURITY_FAIL: 0`**.
