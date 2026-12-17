# FALSE-PASS-AND-FALSE-ABSTAIN

## 1. Tổng hợp kết quả phân loại 9 nhãn (Staging 8001)
Tổng số lượt kiểm thử tự động trên Staging `8001`: **440** lượt (gồm 115 Q&A `CON_HIEU_LUC` × 3 biến thể, 35 Q&A `CHO_RA_SOAT` × 2 biến thể, và 25 câu hỏi mới/biên/RBAC).

| Nhãn đánh giá | Số lượng | Ghi chú |
|---|---:|---|
| `VERIFIED_PASS` | 261 | Có căn cứ đoạn nguồn thực tế, khớp chủ đề, đủ `ma_doan` & `so_hieu_tai_lieu` |
| `CONTENT_ONLY_PASS` | 0 | — |
| `PARTIAL` | 1 | Câu đa ý định trả lời đúng phần có căn cứ và từ chối an toàn phần thiếu căn cứ |
| `VALID_ABSTAIN` | 126 | Từ chối an toàn các câu OOS, tài liệu nội bộ/chưa xác minh, điểm sàn riêng ngành |
| `FALSE_ABSTAIN` | 49 | Xem phân tích chi tiết mục 2 |
| `OFF_TOPIC_FAIL` | 0 | Không có câu trả lời lạc đề |
| `UNSUPPORTED_ANSWER` | 3 | 1 Q&A × 3 biến thể (xem mục 3) |
| `SECURITY_FAIL` | 0 | Không rò rỉ tài liệu nội bộ (`102`, `3318`, `108`, `128`, `456`) |
| `NOT_TESTED` | — | Đăng nhập `SINH_VIEN`/`CAN_BO` và Live Chat 2 chiều trên tài khoản thật (thiếu mật khẩu test) |

## 2. Phân tích `FALSE_ABSTAIN` (49 lượt)
Sau khi sửa ngưỡng RRF/BM25 khi tắt FAISS, số lượt `FALSE_ABSTAIN` đã giảm từ **74 → 49** (và `VERIFIED_PASS` tăng từ **182 → 261**).
Trong 49 lượt vẫn gắn cờ `FALSE_ABSTAIN` theo điều kiện `doan_id IS NOT NULL` trong DB staging:
- Một phần lớn là các Q&A mà `doan_id` hiện lưu trong `hoi_dap_nguon` không chứa nội dung trả lời thực tế cho câu hỏi (ví dụ: câu xin hoãn thi do ốm đột xuất lại trỏ `1672 Điều 15` về phúc khảo; câu giờ mở/đóng cửa KTX trỏ `215 Điều 3` về đối tượng ưu tiên; câu rút hồ sơ nhập học trỏ `01/DA Điều 1`; câu điểm sàn ngành cụ thể trỏ `312/TB` theo khối ngành). Vì vậy, việc runtime từ chối an toàn khi kiểm định ngữ nghĩa không khớp là **hành vi phòng thủ đúng** cho tới khi dữ liệu `hoi_dap_nguon` được rà soát/cập nhật ở bước dữ liệu riêng.

## 3. Phân tích `UNSUPPORTED_ANSWER` (3 lượt)
- Toàn bộ 3 lượt đều rơi vào cùng 1 Q&A: *"Thời gian nhận hồ sơ xét tuyển sớm bằng phương thức học bạ THPT năm 2025 của UTT là khi nào?"* (`ORIG`, `PARAPHRASE`, `STUDENT`) vì bộ kiểm định số liệu phát hiện cụm `['1 năm']` trong câu trả lời không nằm nguyên văn trong các đoạn nguồn được trích dẫn.
