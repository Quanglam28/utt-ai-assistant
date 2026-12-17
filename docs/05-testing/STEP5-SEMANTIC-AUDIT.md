# BÁO CÁO KIỂM TOÁN NGỮ NGHĨA & CĂN CỨ PHÁP LÝ STEP 5

**Ngày cập nhật:** 29/11/2026  
**Phạm vi kiểm toán:** `backend/kiem_thu/kiem_toan_ngu_nghia_20_cau.py`, `toan_van_1710.txt`, `nap_du_lieu_chinh_thuc_step4_7.py`, `kho_hoi_dap.json`  
**Trạng thái:** **ĐẠT NGƯỠNG NGHIỆM THU NỘI DUNG (BAT_LLM=False)**

---

## 1. KẾT QUẢ KIỂM TOÁN 20 CÂU TRỌNG ĐIỂM

Chạy trực tiếp `python backend/kiem_thu/kiem_toan_ngu_nghia_20_cau.py` trên kết quả `docs/05-testing/ket_qua_kiem_thu_step5.json`:

- **SEMANTIC_PASS (Đạt ngữ nghĩa thực tế):** **18 / 20 (90.0%)**
- **PASS_GIA (Pass máy móc nhưng chưa đạt kiểm toán ngữ nghĩa sâu):** **2 / 20** (`Q16`, `Q50`)
- **FAIL:** **0 / 20**

---

## 2. ĐỐI CHIẾU CĂN CỨ PHÁP LÝ CÁC CA TRỌNG TÂM

| Mã câu | Trọng tâm | Căn cứ văn bản gốc đã xác minh | Kết quả hiện tại |
|---|---|---|---|
| **Q02** | Giới hạn tín chỉ học kỳ phụ hè | QĐ 1710 Điều 6.2 & Điều 7.2–7.3 (2/3–3/2 chỉ áp dụng học kỳ chính; rút môn kỳ phụ trong 01 tuần không hoàn phí); QĐ 368 Điều 6.4 (tối đa 8 tín chỉ kỳ hè cho khóa cũ). | `SEMANTIC_PASS` |
| **Q03** | Trọng số điểm đánh giá học phần | QĐ 1710 Điều 9.1 & 9.3: tối thiểu 02 điểm thành phần (`< 2 TC` có thể 01 điểm); LT/LT+TH `0,2*ĐCC + 0,3*ĐQT + 0,5*ĐKT`; TH/TN/ĐA/KLTN `0,3*ĐQT + 0,7*ĐKT` (gắn DN `0,5/0,5`); GDQP-AN/GDTC đánh giá đạt `P >= 5,0`; đạt học phần cần `ĐKT >= 2,0`. | `SEMANTIC_PASS` |
| **Q13** | Cách hoàn thành học phần bị điểm F | QĐ 1710 Điều 9.5 & Điều 10: bắt buộc học lại học phần đó (hoặc tương đương/thay thế), điểm F (0,0) tính vào ĐTB học kỳ, điểm đạt mới thay thế vào ĐTB tích lũy. | `SEMANTIC_PASS` |
| **Q20** | Nghỉ học quá 20% số tiết & quyền dự thi | QĐ 1710 Điều 9.2 & 3.4d: học phần chỉ lý thuyết yêu cầu tối thiểu `60%` thời gian (trừ khi đề cương chi tiết đặt mức cao hơn); học phần thực hành/thí nghiệm/thực tập phải tham dự **đầy đủ thời gian** nên nghỉ quá 20% **không được dự thi** và nhận điểm `0` thi kết thúc. | `SEMANTIC_PASS` |
| **Q21 & Q08** | Xếp hạng tốt nghiệp & điều kiện hạ hạng | QĐ 1710 Điều 10.4 & Điều 14.4: Xuất sắc `3,60–4,00`, Giỏi `3,20–cận 3,60`; hạ 1 mức nếu tín chỉ học lại `> 5%` hoặc bị kỷ luật từ mức **cảnh cáo trở lên** (không hạ ở mức khiển trách). | `SEMANTIC_PASS` |
| **Q38** | So sánh cảnh báo học tập QĐ 368 vs QĐ 1710 | QĐ 1710 Điều 11 (`> 50%` TC không đạt trong kỳ hoặc `> 24` TC nợ đọng; tối đa 4–5 lần và không quá 2 lần liên tiếp) vs QĐ 368 Điều 18 (GPA HK `< 1.00` kỳ đầu / `< 1.20` kỳ sau hoặc `> 24` TC nợ đọng; 2 lần liên tiếp buộc thôi học). Ghi chú rõ kho lưu trích lục Điều 18 của QĐ 368. | `SEMANTIC_PASS` |
| **Q78** | Học phí con em giảng viên cơ hữu | Chuyển `THIEU_CAN_CU` an toàn với thông báo chuẩn: trong kho tri thức công khai hiện hành **chưa có văn bản quy định** riêng cho con em/thân nhân giảng viên; không khẳng định tuyệt đối Nhà trường không có chính sách nội bộ. | `SEMANTIC_PASS` |

---

## 3. HAI CA `PASS_GIA` ĐƯỢC GHI NHẬN TRUNG THỰC

1. **`Q16` (Thời gian đào tạo tối đa hệ đại học 4 năm):** Câu trả lời trích xuất từ văn bản đáp ứng điều kiện từ khóa cơ bản nhưng chưa làm rõ đầy đủ trường hợp ngoại lệ được gia hạn/không tính vào thời gian tối đa theo quy định chi tiết tại `kiem_toan_ngu_nghia_20_cau.py`.
2. **`Q50` (Phương thức xét tuyển học bạ THPT):** Câu trả lời từ trích xuất tổng quát còn khái quát, chưa liệt kê đủ công thức/ngưỡng điểm xét tuyển học bạ theo từng tổ hợp môn trong Đề án `01/DA-DHCNGTVT-2025`.
