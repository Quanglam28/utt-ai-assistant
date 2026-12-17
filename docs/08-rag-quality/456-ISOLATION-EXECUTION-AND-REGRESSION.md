# BÁO CÁO THỰC THI CÔ LẬP NGUỒN `456/TB-DHCNGTVT-TCKT` & KIỂM THỬ HỒI QUY TRÊN STAGING

**Ngày thực hiện:** 03/12/2026  
**Môi trường:** PostgreSQL Staging `127.0.0.1:5435/utt_ai_assistant_staging` (`BAT_LLM=False`, `GEMINI_API_KEY=""`, `FAISS_ACTIVE=False`, `BAT_SUBCHUNK_DIEU=False`)  
**Snapshot hoàn tác:** [snapshot_456_before_isolation.json](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/snapshot_456_before_isolation.json)  
**Kết quả kiểm thử API đầy đủ:** [post_456_isolation_eval_results.json](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/post_456_isolation_eval_results.json)

---

## 1. TRẠNG THÁI CƠ SỞ DỮ LIỆU TRƯỚC / SAU KHI CÔ LẬP

| Đối tượng | Trước cô lập | Sau cô lập | Ghi chú |
|---|---|---|---|
| `PhienBanTaiLieu` `f90dc338-6bf0-4b6d-be2b-95ba02f4c5c8` (`456/TB-DHCNGTVT-TCKT`) | `DA_XAC_MINH_HIEU_LUC` | **`CHUA_XAC_MINH`** | Không xóa 2 đoạn `a236adab-...`, `4564cda2-...` |
| `KhoHoiDap` `111ce59e-adce-413b-8954-490e5cfb810e` (gắn `456`) | `CON_HIEU_LUC` | **`CHO_RA_SOAT`** | Tổng Q&A hiệu lực giảm `115 → 114` |
| 5 Q&A học phí (`0050c98c`, `52e88eae`, `8dd52f0f`, `910bff3c`, `c95c5f71`) | `CHO_RA_SOAT` | `CHO_RA_SOAT` | Giữ nguyên |
| `du_lieu/kho_hoi_dap.json` (150 Q&A gốc) | Nguyên bản | Nguyên bản | Không chỉnh sửa |

---

## 2. KẾT QUẢ ĐỒNG BỘ CHỈ MỤC BM25

- Chạy `dong_bo_toan_bo(db, chi_lay_da_xac_minh=True)` trên staging:
  - Tổng số đoạn BM25 công khai: **`68 → 66`** đoạn (`SYNC_RET: 66`, `BM25_COUNT: 66`).
  - Số đoạn thuộc `456/TB-DHCNGTVT-TCKT` trong chỉ mục BM25: **`0`** (`BM25_456_COUNT: 0`).
- Bổ sung kiểm định loại thông tin & căn cứ bắt buộc trong [bo_danh_gia_can_cu.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/bo_danh_gia_can_cu.py) (`_phan_loai_cau_hoi_hoc_phi`, `_doan_la_can_cu_hoc_phi_hop_le`) để ngăn các câu hỏi mức thu/hạn nộp học phí rơi ngược sang văn bản đào tạo (`1710/QĐ-ĐHCNGTVT`) hoặc tuyển sinh (`312/TB-HĐTS-2025`) khi `456` đã bị cô lập.

---

## 3. KẾT QUẢ KIỂM THỬ SAU CÔ LẬP (NỘI DUNG & CITATION)

### 3.1. Nhóm học phí & hạn nộp (`T1–T8`, `D07`)

| ID | Câu hỏi | Trạng thái | Citation | Nội dung thực tế |
|---|---|---|---|---|
| **T1** | Học phí chương trình chuẩn UTT năm học 2024–2025? | `THIEU_CAN_CU` | `[]` | Không còn lấy `456`; báo chưa có thông báo mức thu/hạn nộp đã xác minh, hướng dẫn Cổng TT SV UTT / Phòng TC-KT. |
| **T2** | Học phí ngành Kỹ thuật năm học 2024–2025? | `THIEU_CAN_CU` | `[]` | Như trên (`0` số liệu từ `456`). |
| **T3** | Học phí ngành Kinh tế năm học 2024–2025? | `THIEU_CAN_CU` | `[]` | Như trên (`0` số liệu từ `456`). |
| **T4** | Học phí UTT năm học 2026–2027? | `THIEU_CAN_CU` | `[]` | `Không tìm thấy đoạn văn bản căn cứ nào trong kho dữ liệu.` |
| **T5** | Hạn nộp học phí học kỳ I năm học 2024–2025? | `THIEU_CAN_CU` | `[]` | Chấm dứt trả hạn `30/10` từ `456`; hướng dẫn Cổng TT SV UTT / Phòng TC-KT. |
| **T6** | Hạn nộp học phí học kỳ II năm học 2024–2025? | `THIEU_CAN_CU` | `[]` | Chấm dứt trả hạn `31/03` từ `456`; hướng dẫn Cổng TT SV UTT / Phòng TC-KT. |
| **T7** | Học phí một tín chỉ là 385.000đ hay 425.000đ? | `THIEU_CAN_CU` | `[]` | `Không tìm thấy căn cứ trong quy chế hiện hành của UTT xác nhận mức 385.000đ như câu hỏi nêu.` |
| **T8** | Học phí khối Kinh tế có phải 565.000đ không? | `THIEU_CAN_CU` | `[]` | `Không tìm thấy căn cứ trong quy chế hiện hành của UTT xác nhận mức 565.000đ như câu hỏi nêu.` |
| **D07** | Mức thu học phí một tín chỉ năm học 2024 - 2025 là bao nhiêu? | `THIEU_CAN_CU` | `[]` | Không còn lấy `456`; hướng dẫn Cổng TT SV UTT / Phòng TC-KT. |

### 3.2. Câu hỏi đa ý định `D10` (bảo toàn nguồn `512`, loại bỏ `456`)

- **Câu hỏi:** `Chế độ miễn giảm học phí cho con thương binh và tiêu chuẩn học bổng xuất sắc?`
- **Trạng thái:** `DA_TRA_LOI`
- **Citations:** `["512/QD-DHCNGTVT-CTHSSV", "512/QD-DHCNGTVT-CTHSSV"]` *(đã loại bỏ hoàn toàn `456/TB-DHCNGTVT-TCKT`)*
- **Nguyên văn phản hồi:**
  > `**1. Ý "Chế độ miễn giảm học phí cho con thương binh" (512/QD-DHCNGTVT-CTHSSV):**`  
  > `Theo Điều 8 Quy định 512/QD-DHCNGTVT-CTHSSV, con thương binh hoặc bệnh binh suy giảm KNLĐ từ 81% trở lên được miễn 100% học phí; con thương binh, bệnh binh suy giảm KNLĐ từ 21% đến dưới 81% được giảm 70% học phí theo quy định chính sách của Nhà nước.`  
  > `*(Phạm vi năm học: Văn bản mức thu hiện có trong kho dữ liệu áp dụng cho năm học 2024–2025; hiện chưa có thông báo mức thu mới hơn cho năm học 2025–2026 hoặc 2026–2027 — chưa đủ căn cứ cho mức thu năm học mới.)*`  
  >
  > `**2. Ý "tiêu chuẩn học bổng xuất sắc" (512/QD-DHCNGTVT-CTHSSV):**`  
  > `Theo Điều 4 Quy định 512/QD-DHCNGTVT-CTHSSV, sinh viên đạt học bổng loại Xuất sắc phải có: Điểm trung bình học kỳ GPA từ 3.60/4.00 trở lên VÀ Điểm rèn luyện từ 90 điểm trở lên (loại Xuất sắc), không có học phần nào bị điểm F trong kỳ xét.`

### 3.3. Nhóm thanh toán (`P1–P7`) & Hồi quy (`D04, D12, D11, D14`)

- **`P1–P6` & `P7_QA128`:** **7/7 PASS** (`THIEU_CAN_CU`, `citations=[]`, không lộ STK/128, không lấy `1710` p.22 hay `845` p.1; `P4` từ chối đúng `Hướng dẫn 128/HD-TCKT-2024`).
- **`D04, D12, D11, D14`:** **4/4 PASS** (`THIEU_CAN_CU`, `citations=[]`; `D11` chặn `108/TB-TCKT-2025`, `D14` chặn nội bộ `102/QC-DHCNGTVT-NB`).

### 3.4. Kết quả 4 bộ kiểm thử tự động (chạy lại sau lần sửa cuối)

- `kiem_thu_kien_truc_rag_sau_sua.py`: **6/6 PASS** (`0.006s`)
- `kiem_thu_live_chat_e2e.py`: **6/6 PASS** (`1.396s`)
- `kiem_tra_hoi_quy_nguon_xac_minh.py`: **4/4 PASS (100%)** (`TC1=0`, `TC2=0`, `TC3=PASS`, `TC4=100%`)
- `kiem_thu_faiss_adapter.py`: **5/5 PASS** (`0.044s`)

---

## 4. KẾT LUẬN

- Cô lập nguồn `456/TB-DHCNGTVT-TCKT` trên PostgreSQL staging thành công, không tái kích hoạt dữ liệu chưa xác minh (`456`, `128`, `108`, `3318`), không làm hỏng câu trả lời nguồn `512` (`D10`) và Live Chat (`6/6 PASS`).
- Hệ thống staging ở trạng thái an toàn dữ liệu và sẵn sàng cho vòng kiểm toán độc lập.
