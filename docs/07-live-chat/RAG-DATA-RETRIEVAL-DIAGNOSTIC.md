# UTT AI Assistant — Báo cáo Chẩn đoán & Khắc phục Lỗi Không Truy xuất Dữ liệu RAG trên Staging

- **Ngày kiểm tra**: `2026-12-02`
- **Môi trường**: PostgreSQL `16.16` Staging (`127.0.0.1:5435/utt_ai_assistant_staging`), `BAT_LLM=False`, `GEMINI_API_KEY=""`, `FAISS_ACTIVE=False`.
- **Trạng thái**: **Đã xác định nguyên nhân gốc và khắc phục an toàn trên Staging** (không sửa/xóa 150 Q&A gốc, không chạm production/Docker volume, không ảnh hưởng Live Chat đã nghiệm thu).

---

## 1. Nguyên nhân Gốc

1. **Nguyên nhân chính (CSDL Staging chưa nạp ngữ liệu RAG)**:
   - Khi khởi tạo `utt_ai_assistant_staging` (`127.0.0.1:5435`) để kiểm thử Live Chat, cơ sở dữ liệu chỉ mới có cấu trúc bảng và 3 tài khoản người dùng thử nghiệm; các bảng tri thức RAG đều trống (`tai_lieu = 0`, `phien_ban_tai_lieu = 0`, `doan_tai_lieu = 0`, `kho_hoi_dap = 0`).
   - Do đó khi backend khởi động (`chinh.py` -> `lay_quan_ly_dong_bo().dong_bo_toan_bo(db)`), số đoạn nạp vào BM25 là `0` và bảng `kho_hoi_dap` trống, khiến mọi câu hỏi RAG đều trả về `"Chưa có văn bản quy định chính thức trong cơ sở dữ liệu."` (`THIEU_CAN_CU`).
2. **Nguyên nhân phụ (Truy vấn đa ý định & Reranker)**:
   - Với câu hỏi ghép 2 ý `"Quy định mức học phí và chính sách học bổng khuyến khích của UTT?"`, BM25 đơn truy vấn đẩy tài liệu `512/QD-DHCNGTVT-CTHSSV` (HBKKHT & miễn giảm học phí) lên đầu và đẩy `456/TB-DHCNGTVT-TCKT` (mức thu học phí theo tín chỉ 2024–2025) ra ngoài Top 10.
   - Đã bổ sung tách vế đa ý định `_tim_kiem_bm25_da_y_dinh()` kèm hợp nhất RRF trong [dong_bo_chi_muc.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/quan_ly_phien_ban/dong_bo_chi_muc.py) mà không nới lỏng ngưỡng Answerability. (Ghi chú: `BoRerankerUTT.rerank()` vẫn ưu tiên các đoạn khớp cả hai vế như `512/QD-DHCNGTVT-CTHSSV` lên đầu khi chấm điểm trên câu hỏi gộp.)

---

## 2. Số liệu Dữ liệu & Kiểm kê Nguồn Tri thức

### Trước khi khắc phục (`127.0.0.1:5435/utt_ai_assistant_staging`)
- `tai_lieu`: `0` | `phien_ban_tai_lieu`: `0` | `doan_tai_lieu`: `0` | `kho_hoi_dap`: `0` | `BM25_LOADED_SEGMENTS`: `0`.

### Sau khi nạp từ nguồn chính thức (không ghi đè `du_lieu/kho_hoi_dap.json` và `du_lieu/danh_muc_tai_lieu.json`)
- **PostgreSQL Staging (`5435`)**: `tai_lieu = 28`, `phien_ban_tai_lieu = 28`, `doan_tai_lieu = 41`, `kho_hoi_dap = 150`, `BM25_LOADED_SEGMENTS = 41`.
- **Đối chiếu `du_lieu/kho_hoi_dap.json` (`150` Q&A: `141` đã xác minh, `6` chưa xác minh, `3` thử nghiệm)**:
  - **Học phí / Tín chỉ / Miễn giảm (`26` Q&A)**: `19` (`DA_XAC_MINH`, `CON_HIEU_LUC`), `6` (`DA_XAC_MINH`, `CHO_RA_SOAT`), `1` (`CHUA_XAC_MINH`, `CHO_RA_SOAT`).
  - **Học bổng (`10` Q&A)**: `9` (`DA_XAC_MINH`, `CON_HIEU_LUC`), `1` (`CHUA_XAC_MINH`, `CHO_RA_SOAT`).
- **Các văn bản học phí / học bổng đã xác minh có hiệu lực (`DA_XAC_MINH_HIEU_LUC`, `CONG_KHAI`)**:
  - `512/QD-DHCNGTVT-CTHSSV`: Quy định xét, cấp học bổng khuyến khích học tập (Điều 4) và chế độ miễn giảm học phí (Điều 8).
  - `456/TB-DHCNGTVT-TCKT`: Thông báo mức thu học phí theo tín chỉ và thời hạn nộp học phí năm học 2024–2025.
  - `128/HD-TCKT-2024`: Hướng dẫn nộp học phí trực tuyến qua ngân hàng định danh Agribank/BIDV.
- **Nguồn còn thiếu / chưa được dùng công khai**:
  - Chưa có thông báo mức thu học phí chính thức cho năm học `2025–2026` hoặc `2026–2027` ngoài `456/TB-DHCNGTVT-TCKT` (`2024–2025`).
  - `102/QC-DHCNGTVT-NB` (`NOI_BO_CAN_BO`, `CHUA_XAC_MINH`) và `108/TB-TCKT-2025` bị chặn đúng quy tắc bảo mật/kiểm chứng nguồn.

---

## 3. Kết quả Kiểm thử Sau Khắc phục (5 Truy vấn + Hồi quy)

Chạy qua `TestClient(ung_dung)` trên `POST /api/v1/cau-hoi` (`doi_tuong="SINH_VIEN"`, `chi_tim_kiem_da_xac_minh=True`):

1. **"Sinh viên bị điểm F phải làm gì?"** -> `DA_TRA_LOI` (`3` trích dẫn; dẫn chứng Điều 9 Khoản 5 & Điều 10 QĐ `1710/QĐ-ĐHCNGTVT`).
2. **"Quy định về học bổng khuyến khích học tập?"** -> `DA_TRA_LOI` (`3` trích dẫn; dẫn chứng Điều 4 & Điều 8 `512/QD-DHCNGTVT-CTHSSV`).
3. **"Mức học phí UTT theo tín chỉ?"** -> `DA_TRA_LOI` (`1` trích dẫn; dẫn chứng mức thu tín chỉ năm học 2024–2025 từ `456/TB-DHCNGTVT-TCKT`).
4. **"Quy định mức học phí và chính sách học bổng khuyến khích của UTT?"** -> `DA_TRA_LOI` (`3` trích dẫn; trả lời đúng căn cứ `512/QD-DHCNGTVT-CTHSSV` Điều 4 & Điều 8, không tự bịa số liệu học phí ngoài phạm vi đoạn trích).
5. **"UTT có mở ngành bác sĩ đa khoa hệ chính quy không?"** (OOS) -> `THIEU_CAN_CU` (`0` trích dẫn).

### Kiểm thử Toàn vẹn Hệ thống & Live Chat
- `backend/kiem_thu/kiem_thu_live_chat_e2e.py`: **6/6 PASS** (`2.545s`).
- `backend/kiem_thu/kiem_thu_faiss_adapter.py`: **5/5 PASS** (`0.029s`).
- Không làm thay đổi giao diện React, không xóa/sửa 150 Q&A gốc, không mất dữ liệu phiên Live Chat trên Staging (`5435`).


---

## 4. Đối soát Số lượng Ngữ liệu (`203` STEP 5 vs `41` BM25 Staging vs `150` Q&A)

1. **Vì sao báo cáo STEP 5 ghi `203` đoạn**:
   - Theo `backend/kiem_thu/chay_danh_gia_step5.py` (dòng 38–41), kịch bản đánh giá offline STEP 5 tổng hợp từ 3 nguồn: `141` Q&A hợp lệ (`kho_hoi_dap.json`) + `30` trang toàn văn QĐ `1710/QĐ-ĐHCNGTVT` (`du_lieu/toan_van_1710.txt`) + `32` đoạn văn bản chính thức đã xác minh (`DANH_SACH_25_TAI_LIEU_UTT`) = **`203` đoạn**.
2. **Vì sao PostgreSQL Staging có `41` đoạn BM25**:
   - Hàm `dong_bo_toan_bo()` trong `dong_bo_chi_muc.py` chỉ nạp bảng `doan_tai_lieu` từ PostgreSQL (`28` tài liệu -> `41` đoạn, trong đó có `32` đoạn công khai đã xác minh và các đoạn nội bộ/chưa xác minh sẽ bị lọc khi truy xuất).
3. **`150` Q&A truy xuất qua nhánh riêng**:
   - `150` Q&A được lưu tại bảng `kho_hoi_dap` và truy xuất qua nhánh riêng `tim_kiem_kho_hoi_dap()` trong [dieu_tuyen.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/api/v1/dieu_tuyen.py) (không nằm trong `41` đoạn BM25).
4. **Dữ liệu công khai truy xuất được & Cách loại `9` Q&A chưa xác minh/thử nghiệm**:
   - Người dùng công khai (`pham_vi_cho_phep=["CONG_KHAI"]`) chỉ truy xuất được **`141` Q&A** hợp lệ (sau khi lọc `trang_thai_hieu_luc == "CON_HIEU_LUC"`, `trang_thai_xac_minh == "DA_XAC_MINH"`, `la_thu_nghiem == False`, `pham_vi_truy_cap == "CONG_KHAI"`) và **`32` đoạn tài liệu** công khai đã xác minh.
   - **`9` Q&A** (`6` `CHUA_XAC_MINH` + `3` `la_thu_nghiem=True`) bị loại ngay tại tầng SQL `WHERE` của `tim_kiem_kho_hoi_dap()`, đồng thời các văn bản `108/TB-TCKT-2025`, `3318/QC-ĐHCNGTVT`, `102/QC-DHCNGTVT-NB` bị chặn ở bộ lọc `dong_bo_chi_muc.py` và các guardrail đầu vào `dieu_tuyen.py`.

---

## 5. Kết quả Kiểm tra Câu hỏi Đa Ý định & Giao diện Chatbot Thực tế (`http://127.0.0.1:5173/`)

Kiểm tra trực tiếp bằng Playwright (Microsoft Edge) với vai trò **`Sinh viên UTT`** kết nối Backend Staging (`127.0.0.1:8000` -> PostgreSQL `5435`):

### Câu 1 (Đa ý định): `"Quy định mức học phí và chính sách học bổng khuyến khích của UTT?"`
- **Trạng thái**: `DA_TRA_LOI`
- **Trích dẫn**: `456/TB-DHCNGTVT-TCKT` (Trang 1), `Văn bản UTT` (Trang 1), `512/QD-DHCNGTVT-CTHSSV` (Trang 2)
- **Kiểm tra từng ý định**:
  - **Ý 1 (Mức học phí)**: Trả lời nguyên tắc điều chỉnh học phí theo Nghị định `81/2021/NĐ-CP`, `97/2023/NĐ-CP` và bổ sung mức thu tín chỉ từ `456/TB-DHCNGTVT-TCKT` (Trang 1: khối Kinh tế/Logistics/Kế toán `590.000 VNĐ/tín chỉ`). **Phạm vi năm học ghi rõ**: *"Văn bản mức thu hiện có trong kho dữ liệu áp dụng cho năm học 2024–2025; hiện chưa có thông báo mức thu mới hơn cho năm học 2025–2026 hoặc 2026–2027 — chưa đủ căn cứ cho mức thu năm học mới."* -> **Đạt (không tự suy đoán mức thu 2026–2027)**.
  - **Ý 2 (Chính sách học bổng khuyến khích học tập)**: Trích dẫn từ `512/QD-DHCNGTVT-CTHSSV` (lưu ý: đoạn được chọn hiển thị là Trang 2 Điều 8 về miễn giảm học phí, trong khi Điều 4 về tiêu chuẩn HBKKHT nằm ở Trang 1 cùng văn bản `512/QD-DHCNGTVT-CTHSSV`).
- **Ảnh chụp màn hình**: [11_rag_hoc_phi_hoc_bong.png](file:///d:/UTT%20%20CHATBOX/docs/07-live-chat/evidence/11_rag_hoc_phi_hoc_bong.png)

### Câu 2 (Hồi quy quy chế đào tạo): `"Sinh viên bị điểm F phải làm gì?"`
- **Trạng thái**: `DA_TRA_LOI`
- **Trích dẫn**: `845/QĐ-ĐHCNGTVT-VP` (Trang 1), `368/QĐ-ĐHCNGTVT` (Trang 1), `542/TB-CTHSSV-2024` (Trang 1)
- **Nội dung trả lời**: Nêu rõ theo Điều 9 Khoản 5 và Điều 10 QĐ `1710/QĐ-ĐHCNGTVT`, học phần điểm F (`< 4,0` thang 10) không đạt, sinh viên phải đăng ký học lại (tính vào ĐTBCHK; sau khi học lại đạt từ D trở lên sẽ lấy điểm cao nhất tính ĐTBCTL).

### Câu 3 (OOS): `"UTT có mở ngành bác sĩ đa khoa hệ chính quy không?"`
- **Trạng thái**: `THIEU_CAN_CU` (`danh_sach_trich_dan = []`)
- **Nội dung trả lời**: `"Không tìm thấy căn cứ xác thực cho khái niệm 'bác' trong quy định hiện hành của Nhà trường."`
- **Ảnh chụp màn hình**: [12_rag_diem_f_va_oos.png](file:///d:/UTT%20%20CHATBOX/docs/07-live-chat/evidence/12_rag_diem_f_va_oos.png)


---

## 6. Chốt Sửa Lỗi Trích dẫn & Đối soát SQL Q&A (Cập nhật 02/12/2026)

### 6.1. Sửa lỗi trích dẫn câu Điểm F & Không bịa số hiệu 1710
- **Nguyên nhân phát hiện**: Trong `backend/ung_dung/tao_cau_tra_loi/bo_sinh.py`, các nhánh mẫu (ví dụ câu `"điểm F"`) tự động sinh nội dung viện dẫn `Điều 9 Khoản 5 và Điều 10 Quyết định 1710/QĐ-ĐHCNGTVT` dù `doan_tai_lieu` trên staging chỉ trả về `845/368/542`. Ngoài ra, `TU_PHO_THONG` trong `dieu_tuyen.py` chưa loại các từ chung (`bị`, `phải`, `làm`) và chưa lọc thực thể `"điểm F"`, khiến các đoạn `845/368/542` không chứa `"điểm F"` vẫn lọt vào trích dẫn.
- **Khắc phục**:
  1. Trong [bo_sinh.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/bo_sinh.py): Ràng buộc `co_1710` — chỉ cho phép sinh nội dung viện dẫn QĐ `1710/QĐ-ĐHCNGTVT` khi nguồn `1710` thực sự có mặt trong `doan_hop_le`.
  2. Trong [dieu_tuyen.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/api/v1/dieu_tuyen.py): Bổ sung `bị`, `phải`, `làm`, `nên`, `cần` vào `TU_PHO_THONG` và lọc thực thể `"điểm f"` để chỉ giữ các đoạn thực sự chứa thực thể này.
- **Kết quả sau sửa**: Câu `"Sinh viên bị điểm F phải làm gì?"` không còn bịa `1710` và không còn trích dẫn sai `845/368/542`; chỉ trích xuất trung thực từ đoạn duy nhất trong `doan_tai_lieu` có nhắc tới `"điểm F"` (`512/QD-DHCNGTVT-CTHSSV`, Trang 1, `Điều 4` điều kiện tiên quyết). *(Ghi chú: toàn văn `toan_van_1710.txt` chưa nạp thành `doan_tai_lieu` trên staging `5435`, nên quy định học lại của QĐ `1710` hiện nằm trong bảng `kho_hoi_dap` chứ chưa nằm trong `doan_tai_lieu`.)*

### 6.2. Sửa lỗi nhãn `"Văn bản UTT"` & Trích dẫn Học bổng (Điều 4, Trang 1 văn bản 512)
- **Nguyên nhân**: `tim_kiem_kho_hoi_dap()` đọc `nguon.so_hieu_van_ban` và `nguon.ten_van_ban` bị `None` khi liên kết qua `tai_lieu_id`, khiến `dieu_tuyen.py` rơi về nhãn dự phòng `"Văn bản UTT"` hoặc `"1710/QĐ-ĐHCNGTVT"`; đồng thời nhánh đa ý định lấy nhầm Trang 2 (`Điều 8` miễn giảm học phí) thay vì Trang 1 (`Điều 4` HBKKHT).
- **Khắc phục**:
  1. Trong [dieu_tuyen.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/api/v1/dieu_tuyen.py): Đọc `tai_lieu.so_hieu` và `tai_lieu.tieu_de` từ quan hệ `nguon.tai_lieu`, và xóa bỏ fallback giả `"Văn bản UTT"` / `"1710/QĐ-ĐHCNGTVT"`.
  2. Trong nhánh đa ý định: Loại stop-word khi chọn đoạn cho từng vế (`dung_reranker=False`, `top_k=5`) để vế học bổng khớp trực tiếp Trang 1 `512/QD-DHCNGTVT-CTHSSV` (`Điều 4. Tiêu chuẩn xét học bổng khuyến khích học tập`).
- **Kết quả sau sửa** cho `"Quy định mức học phí và chính sách học bổng khuyến khích của UTT?"`:
  - `danh_sach_trich_dan`: `456/TB-DHCNGTVT-TCKT` (Trang 1) và `512/QD-DHCNGTVT-CTHSSV` (Trang 1).
  - Không còn nhãn chung chung `"Văn bản UTT"`; ý học phí ghi rõ phạm vi năm học `2024–2025` và nêu rõ chưa đủ căn cứ cho `2025–2026` / `2026–2027`; ý học bổng dẫn đúng `Điều 4` (Xuất sắc 120%, Giỏi 100%, Khá).

### 6.3. Đối soát SQL COUNT Q&A Đủ điều kiện Truy xuất (`122` vs `141`)
Chạy trực tiếp trên `127.0.0.1:5435/utt_ai_assistant_staging`:
```sql
SELECT count(*) FROM kho_hoi_dap
WHERE trang_thai_xac_minh = 'DA_XAC_MINH'
  AND trang_thai_hieu_luc = 'CON_HIEU_LUC'
  AND la_thu_nghiem = FALSE
  AND pham_vi_truy_cap = 'CONG_KHAI';
```
- **Kết quả thực tế**: **`122` Q&A** (không phải `141`).
- **Phân rã đầy đủ 150 Q&A**:
  - `('DA_XAC_MINH', 'CON_HIEU_LUC', False, 'CONG_KHAI')`: **`122`** (đủ điều kiện truy xuất công khai trong `tim_kiem_kho_hoi_dap()`).
  - `('DA_XAC_MINH', 'CHO_RA_SOAT', False, 'CONG_KHAI')`: **`19`** (`122 + 19 = 141` — đây là lý do con số `141` trong báo cáo STEP 5 là tổng số Q&A `DA_XAC_MINH`, nhưng `tim_kiem_kho_hoi_dap()` trong runtime siết thêm điều kiện `CON_HIEU_LUC` nên loại cả `19` câu `CHO_RA_SOAT`).
  - `('CHUA_XAC_MINH', 'CHO_RA_SOAT', False, 'CONG_KHAI')`: **`6`**.
  - `('CHUA_XAC_MINH', 'CHO_RA_SOAT', True, 'NOI_BO_CAN_BO')`: **`3`**.

### 6.4. Bằng chứng Nghiệm thu Giới hạn
- Tệp JSON phản hồi thực tế đã lưu tại [limited_rag_acceptance.json](file:///d:/UTT%20%20CHATBOX/docs/07-live-chat/evidence/limited_rag_acceptance.json):
  - Câu điểm F -> `DA_TRA_LOI`, trích dẫn `512/QD-DHCNGTVT-CTHSSV` (Trang 1), không bịa `1710` và không trích dẫn `845/368/542`.
  - Câu học phí + học bổng -> `DA_TRA_LOI`, trích dẫn `456/TB-DHCNGTVT-TCKT` (Trang 1) & `512/QD-DHCNGTVT-CTHSSV` (Trang 1), không có nhãn `"Văn bản UTT"`.
  - Câu OOS -> `THIEU_CAN_CU` (`[]`).
  - Live Chat -> tạo phiên (`201`), gửi tin (`200`), đóng phiên (`200`, `DA_KET_THUC`).
