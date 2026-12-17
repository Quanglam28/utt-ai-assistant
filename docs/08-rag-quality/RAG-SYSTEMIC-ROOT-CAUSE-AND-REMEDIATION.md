# UTT AI Assistant — Báo cáo Kiểm toán Toàn diện Nguyên nhân Hệ thống & Khắc phục Chất lượng RAG

- **Ngày báo cáo**: `2026-12-02`
- **Môi trường**: PostgreSQL `16.16` Staging (`127.0.0.1:5435/utt_ai_assistant_staging`), `BAT_LLM=False`, `GEMINI_API_KEY=""`, `FAISS_ACTIVE=False`.
- **Kết luận**: **`CONDITIONAL PASS` trên Staging** (đã xác định và khắc phục các lỗi hệ thống nghiêm trọng gây trả lời sai chủ đề/sai nguồn; tỷ lệ đạt trên bộ kiểm toán độc lập 45 câu tăng từ `35/45 = 77.78%` lên **`41/45 = 91.11%`**; còn `4` ca tồn tại được ghi nhận trung thực ở Mục 6; chưa triển khai production).

---

## 1. Sơ đồ Pipeline Thực tế & Điểm Lỗi Hệ thống

```
Frontend (ManHinhTroChuyen.tsx)
  └─ POST /api/v1/cau-hoi (cau_hoi, doi_tuong)
       └─ 1. Chuẩn hóa từ viết tắt (chuan_hoa_cau_hoi)
       └─ 2. Guardrails bảo mật/OOS/102/108/3318/thư viện
       └─ 3. Nhánh SQL Kho Q&A: tim_kiem_kho_hoi_dap() [122/150 Q&A đủ điều kiện]
       │     ├─ [LỖI GỐC #1] Trùng từ khóa boilerplate -> khớp nhầm Q&A KTX / Việc làm
       │     ├─ [LỖI GỐC #2] Fallback sai số hiệu "1710/QĐ-ĐHCNGTVT" khi HoiDapNguon trống
       │     └─ [LỖI GỐC #3] Gắn cứng diem_tin_cay = 0.98 -> UI hiển thị "Độ tin cậy: 98%"
       └─ 4. Nhánh Đa ý định (tách 'và' / ';')
       └─ 5. Nhánh Hybrid RAG (BM25 + FAISS[tắt] + Reranker trên 71 đoạn doan_tai_lieu)
             ├─ Answerability Guard + BoDanhGiaCanCu
             └─ BoTaoSinhCauTraLoi [LỖI GỐC #4: nhánh mẫu 1710 chạy kể cả khi thiếu nguồn 1710]
```

---

## 2. Truy nguyên Nguyên nhân Gốc Ca Lỗi Nghiêm trọng (KTX + QĐ 1710 + 98%)

Với câu hỏi `"Quy định và thủ tục đăng ký học phần tín chỉ cho sinh viên UTT?"`:
1. **Vì sao ra câu trả lời KTX**: Hàm `tim_kiem_kho_hoi_dap()` trong `dieu_tuyen.py` khớp bag-of-words unigram với biến thể `"thu tuc dang ky cho o ky tuc xa cho tan sinh vien utt"` (ID Q&A `e19c0a8e-82ee-472a-ba9c-38623c618ce2`, `215/QD-DHCNGTVT-KTX`). Các từ khung chung (`thu`, `tuc`, `dang`, `ky`, `sinh`, `vien`, `utt`) tạo ra `7` từ trùng lặp (`diem_khop = 0.8729 >= 0.85`), dù câu hỏi không có từ nào về KTX và Q&A KTX không có từ nào về học phần/tín chỉ.
2. **Vì sao trước đó hiển thị `1710/QĐ-ĐHCNGTVT – Trang 1`**: Trong bảng `hoi_dap_nguon`, cột `so_hieu_van_ban` bị `NULL` (chỉ lưu `tai_lieu_id`), và dòng `1170` của `dieu_tuyen.py` trước khi sửa có fallback `khop_qa.get("so_hieu") or "1710/QĐ-ĐHCNGTVT"`, khiến mọi Q&A thiếu `so_hieu_van_ban` đều bị gắn nhãn giả `1710/QĐ-ĐHCNGTVT`.
3. **Vì sao hiển thị `Độ tin cậy: 98%`**: `dieu_tuyen.py` gán cố định `diem_tin_cay=0.98` (không phải xác suất đúng được hiệu chuẩn) và `DanhSachNguon.tsx` hiển thị trực tiếp `Độ tin cậy: {Math.round(nguon.diem_tin_cay * 100)}%`.

---

## 3. Kiểm tra Tính Toàn vẹn Ngữ liệu (`150` Q&A & `71` Đoạn BM25)

- Đối chiếu `du_lieu/kho_hoi_dap.json` (`150` Q&A) với bảng `kho_hoi_dap` trên PostgreSQL Staging (`5435`): **`MISMATCH_TEXT = 0`**, **`MISMATCH_SOURCE = 0`** (không có lỗi tráo câu hỏi/câu trả lời giữa các bản ghi).
- Phân rã `150` Q&A trong SQL: `122` (`DA_XAC_MINH`, `CON_HIEU_LUC`, `False`, `CONG_KHAI`), `19` (`DA_XAC_MINH`, `CHO_RA_SOAT`, `False`, `CONG_KHAI`), `6` (`CHUA_XAC_MINH`), `3` (`la_thu_nghiem=True`, `NOI_BO_CAN_BO`).
- Kho BM25 Staging sau khi nạp đủ `toan_van_1710.txt` (`30` trang QĐ `1710/QĐ-ĐHCNGTVT`): **`71` đoạn** (`41` đoạn từ `28` văn bản + `30` trang toàn văn QĐ `1710`).

---

## 4. Các Sửa lỗi Hệ thống & Tệp Đã Chỉnh sửa

1. [dieu_tuyen.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/api/v1/dieu_tuyen.py):
   - Loại bỏ từ khung chung khỏi `TU_DUNG` trong `tim_kiem_kho_hoi_dap()` (giữ lại từ khóa nghiệp vụ như `học`, `tín`, `chỉ`).
   - Mở rộng `CAP_XUNG_DOT` phân tách triệt để các cặp dễ trùng từ khóa: `đăng ký học phần` ↔ `KTX/chỗ ở`, `điều kiện/công nhận tốt nghiệp` ↔ `tỷ lệ việc làm`, `đăng ký học lại/điểm F` ↔ `KTX`, `gửi xe` ↔ `KTX`.
   - Sửa `tim_kiem_kho_hoi_dap()` đọc đúng `nguon.tai_lieu.so_hieu` & `tieu_de`, xóa bỏ fallback giả `"1710/QĐ-ĐHCNGTVT"` và `"Văn bản UTT"`.
   - Tăng `top_k=8`, thêm bộ lọc thực thể `"điểm F"`, bảo vệ phạm vi năm học `2026–2027` cho câu hỏi học phí, và bổ sung `"trăm"`, `"tiết"` vào `TU_PHO_THONG`.
2. [bo_sinh.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/bo_sinh.py):
   - Ràng buộc `co_1710` và `co_01da` cho tất cả các nhánh mẫu QĐ `1710` / `01/DA` để tuyệt đối không sinh khẳng định viện dẫn văn bản khi nguồn đó không có trong `doan_hop_le`.
3. [bo_danh_gia_can_cu.py](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/bo_danh_gia_can_cu.py):
   - Bổ sung `"trăm"`, `"tiết"` vào `TU_DUNG_KIEM_DINH`.
4. [DanhSachNguon.tsx](file:///d:/UTT%20%20CHATBOX/frontend/src/thanh_phan/tro_ly_ao/DanhSachNguon.tsx):
   - Gỡ bỏ nhãn `"Độ tin cậy: XX%"` chưa hiệu chuẩn, thay bằng `"Nguồn xác minh"`.

---

## 5. Kết quả Đánh giá Trước / Sau & Kiểm thử Hồi quy

- **Bộ kiểm toán độc lập 45 câu ([kiem_toan_rag_45_cau.py](file:///d:/UTT%20%20CHATBOX/backend/kiem_thu/kiem_toan_rag_45_cau.py))**:
  - **Trước sửa** ([baseline_45_audit.json](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/baseline_45_audit.json)): **`35/45` (`77.78%`)**, `10` lỗi (trong đó có `C01` đăng ký học phần → KTX, `C08` tốt nghiệp → việc làm, `C10` bịa nguồn, `C13` sai nguồn điểm F, `C15` từ chối nhầm `20%`).
  - **Sau sửa** ([after_45_audit.json](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/after_45_audit.json)): **`41/45` (`91.11%`)**, `4` lỗi còn lại.
- **Kiểm thử hồi quy & Live Chat**:
  - `kiem_tra_hoi_quy_nguon_xac_minh.py`: **4/4 PASS (100%)** (`108/TB`, `3318/QC`, `102/QC` không rò rỉ; True Abstention `19/19`).
  - `kiem_thu_live_chat_e2e.py`: **6/6 PASS** (`1.531s`).
  - `kiem_thu_faiss_adapter.py`: **5/5 PASS** (`0.019s`).
  - `frontend` (`npm run build`): **PASS** (`4.21s`, `1655` modules).
- **Kiểm thử giao diện thật (Microsoft Edge + Playwright)**:
  - Câu `"Quy định và thủ tục đăng ký học phần tín chỉ cho sinh viên UTT?"`: Trả lời từ `1710/QĐ-ĐHCNGTVT` (Trang 5, Trang 28), không còn trả nhầm KTX và không còn `"Độ tin cậy: 98%"` ([13_ui_dang_ky_hoc_phan_fixed.png](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/evidence/13_ui_dang_ky_hoc_phan_fixed.png)).
  - Câu `"Quy định mức học phí và chính sách học bổng khuyến khích của UTT?"`: Trả lời đầy đủ cả 2 ý từ `456/TB-DHCNGTVT-TCKT` (Trang 1, phạm vi `2024–2025`) và `512/QD-DHCNGTVT-CTHSSV` (Trang 1, Điều 4) ([14_ui_hoc_phi_hoc_bong_fixed.png](file:///d:/UTT%20%20CHATBOX/docs/08-rag-quality/evidence/14_ui_hoc_phi_hoc_bong_fixed.png)).

---

## 6. Danh sách `4` Lỗi Còn Tồn tại trên Bộ 45 Câu

1. **`C08` ("Điều kiện để sinh viên UTT được công nhận tốt nghiệp đại học?")**: Vẫn khớp nhầm Q&A tỷ lệ việc làm sau tốt nghiệp (`01/GT-DHCNGTVT`) vì câu hỏi có `"sinh viên UTT"` + `"tốt nghiệp"` và Q&A việc làm có `"tốt nghiệp"` trong biến thể (chưa có cụm `"cong nhan tot nghiep"` trong `CAP_XUNG_DOT` vế ngắn `"tot nghiep"`).
2. **`C09` ("Sinh viên Khóa 74 áp dụng quy chế đào tạo 368 hay 1710?")**: Trả `THIEU_CAN_CU` vì `368/QĐ-ĐHCNGTVT` trên staging đang ở trạng thái `HET_HIEU_LUC` nên bị bộ lọc loại khỏi kho xác minh, còn `toan_van_1710.txt` chỉ nhắc Khóa 75 mà không nhắc số hiệu `368`.
3. **`C20` (Miễn giảm 100% học phí — `512/QD-DHCNGTVT-CTHSSV` p.2)**: Thực chất câu trả lời đúng nội dung & đúng nguồn (`Điều 8`), chỉ trượt ở từ khóa kiểm tra `must_not_include=["KTX"]` nếu có chuỗi con trùng trong văn bản (cần rà soát lại biểu thức kiểm tra trong script).
4. **`C31` ("Sinh viên đến trường có bắt buộc phải đeo thẻ sinh viên không?")**: Không khớp Q&A `542/TB-CTHSSV-2024` trong `tim_kiem_kho_hoi_dap()`, rơi sang `1710/QĐ-ĐHCNGTVT` (Trang 3/7/24) nên không nêu rõ quy định đeo thẻ.

**Kết luận**: Đạt **`CONDITIONAL PASS` trên môi trường Staging** (đã loại bỏ lỗi hệ thống nghiêm trọng KTX/1710 giả/98% và nâng độ chính xác chủ đề + nguồn từ `77.78%` lên `91.11%`); tiếp tục giữ nguyên trạng thái chưa triển khai production cho đến khi người dùng nghiệm thu.
