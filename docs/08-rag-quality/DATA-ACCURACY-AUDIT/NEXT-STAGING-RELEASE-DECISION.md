# QUYẾT ĐỊNH PHÁT HÀNH STAGING TIẾP THEO & CỔNG PHÊ DUYỆT LÀM SẠCH DỮ LIỆU

**Dự án:** UTT AI Assistant  
**Môi trường kiểm thử thực tế:** PostgreSQL Staging `127.0.0.1:5435/utt_ai_assistant_staging` · FastAPI `http://127.0.0.1:8001` (`BAT_LLM=False`, `FAISS_ACTIVE=False`, `BAT_SUBCHUNK_DIEU=False`) · Vite Frontend `http://127.0.0.1:5174`  
**Quyết định đề xuất:** **`READY_FOR_CONTROLLED_PHASED_APPROVAL` (Sẵn sàng phê duyệt theo từng pha có kiểm soát — CHƯA GHI DỮ LIỆU)**

---

## 1. XÁC NHẬN TUÂN THỦ TUYỆT ĐỐI RÀNG BUỘC KHÔNG TỰ Ý SỬA DỮ LIỆU

Trạng thái CSDL Staging `5435` và toàn bộ tệp dữ liệu gốc trên đĩa được giữ nguyên 100% trước và sau toàn bộ quá trình kiểm toán, khôi phục truy xuất và chạy hồi quy 310 lượt hỏi:

| Hạng mục đối chiếu | Giá trị thực tế sau kiểm thử | Trạng thái bảo toàn |
|---|---|---|
| `kho_hoi_dap` (`127.0.0.1:5435`) | `150` bản ghi (`115 CON_HIEU_LUC` / `35 CHO_RA_SOAT`) | Nguyên vẹn (`0` lệnh `INSERT/UPDATE/DELETE`) |
| `hoi_dap_nguon` (`127.0.0.1:5435`) | `136` dòng liên kết | Nguyên vẹn (`0` lệnh `INSERT/UPDATE/DELETE`) |
| `tai_lieu` / `phien_ban_tai_lieu` / `doan_tai_lieu` / `tep_tai_lieu` | `29` / `29` / `71` / `0` | Nguyên vẹn (`0` lệnh `INSERT/UPDATE/DELETE`) |
| `du_lieu/kho_hoi_dap.json` | `232,751 bytes` (`22/11/2026 10:45:08 PM`) | Không chỉnh sửa |
| `du_lieu/kho_hoi_dap.csv` & `danh_muc_tai_lieu.json` | `156,644 bytes` & `36,944 bytes` | Không chỉnh sửa |
| Chế độ vận hành Backend `8001` | `BAT_LLM=False`, `FAISS_ACTIVE=False` | Không dùng LLM sinh tự do, không bật FAISS |

---

## 2. GIẢI QUYẾT OVER-ABSTAIN TRÊN 115 CÂU `CON_HIEU_LUC` & KHÔI PHỤC TRẢ LỜI TỪ NGUỒN GỐC

Chi tiết từng câu được lập tại `ACTIVE-115-ABSTAIN-ROOT-CAUSE.csv`.

### 2.1. Phân loại nguyên nhân gốc rễ của 115 câu `CON_HIEU_LUC`

| Nhóm nguyên nhân gốc rễ (`nguyen_nhan_goc_re`) | Số câu `/ 115` | Giải thích thực chất |
|---|---:|---|
| `CHUA_CO_TAI_LIEU_GOC` | **41** | Cả trong PostgreSQL `5435` lẫn kho tệp PDF/HTML trên đĩa chưa có văn bản gốc của UTT chứng minh nội dung (chỉ có đoạn tóm tắt tự tạo hoặc hoàn toàn chưa có nguồn). Từ chối là bắt buộc để không bịa/đoán. |
| `CO_TAI_LIEU_CHINH_THUC_CHUA_NHAP_DB` | **40** | Đã thu thập được tệp PDF/HTML chính thức của UTT trên đĩa (`512/QĐ`, `4030/QĐ`, `2754/QĐ`, `2678/QĐ`, `2679/QĐ`, `2104/QĐ`, `1545/QĐ`, `a16089.html`, `a17279.html`...), nhưng PostgreSQL `5435` mới chỉ nhập duy nhất PDF gốc `1710/QĐ-ĐHCNGTVT` (30 đoạn). |
| `CAU_TRA_LOI_SAI_TU_CHOI_DUNG` | **26** | Đáp án JSON/Staging sai số liệu quy chế, sai điểm sàn/điểm chuẩn hoặc đã hết hiệu lực (`368/QĐ`, điểm sàn 2024 vs 2025, trọng số điểm, mức học bổng...). Chặn từ chối hiện tại là đúng đắn trước khi sửa nội dung và nạp văn bản gốc. |
| `THIEU_DIEU_KIEN_KHOA_NAM_DOI_TUONG` | **5** | Câu hỏi/đáp án gộp chung nhiều khóa hoặc nhiều hệ (`K73–K74` theo `4648/QĐ` khác `K75+` theo `1710/QĐ`, hoặc hệ từ xa theo `1545/QĐ`). |
| `DA_TRA_LOI_CO_NGUON_GOC_1710` | **2** | `STT 25` (điểm F & học lại) và `STT 112` (rút học phần & học phí học kỳ phụ) vốn đã có căn cứ trong 30 đoạn PDF `1710/QĐ-ĐHCNGTVT`. |
| `CO_DOAN_HOP_LE_BI_BO_SOT_DO_TRUY_XUAT` | **1** | `STT 76` (thủ tục hoãn thi do ốm/nằm viện — `CON_HIEU_LUC`) bị bỏ sót do bất đối xứng từ khóa `"hoãn thi"` vs `"không tới dự thi được"` tại Điều 9 Khoản 4 Điểm c–d Trang 19 PDF `1710/QĐ-ĐHCNGTVT` và tách từ qua ký tự xuống dòng `\n` của PDF — **đã khôi phục trả lời thành công bằng sửa mã nguồn runtime**. |

> **Ngoài nhóm `115 CON_HIEU_LUC`:** Trong nhóm `35 CHO_RA_SOAT` có **16 câu** thuộc phạm vi `1710/QĐ-ĐHCNGTVT` (`STT 13, 70, 71, 73, 74, 80, 83, 85, 88, 91, 96, 109, 138, 140, 141, 145`). Trước đợt sửa này mới trả lời được 6 câu; sau khi khôi phục runtime (không hạ ngưỡng an toàn, không chạm DB), **cả 16/16 câu này đều trả lời chính xác trực tiếp từ các đoạn PDF gốc `1710/QĐ-ĐHCNGTVT`**, nâng tổng số câu trả lời có nguồn gốc xác thực ngay trên DB hiện tại từ **`8/150` lên `19/150` (`100%` số câu có nguồn PDF gốc trong DB hiện hành)**.

### 2.2. Lộ trình khôi phục trả lời bằng nguồn chính thức đã xác minh (Không hạ ngưỡng)

1. **Đã trả lời ngay trên CSDL hiện tại (`19 / 150` câu = `3 CON_HIEU_LUC` + `16 CHO_RA_SOAT`):** Toàn bộ 19 câu thuộc phạm vi `1710/QĐ-ĐHCNGTVT` (`STT 13, 25, 70, 71, 73, 74, 76, 80, 83, 85, 88, 91, 96, 109, 112, 138, 140, 141, 145`).
2. **Khôi phục thêm ngay khi được phê duyệt nạp các văn bản chính thức đã có sẵn trên đĩa (`+66 / 150` câu = `+63 CON_HIEU_LUC` + `+3 CHO_RA_SOAT`):**
   - Trong `115 CON_HIEU_LUC`: khôi phục thêm **63 câu** (`61` câu khôi phục toàn phần + `1` câu khôi phục phần học vụ `STT 3` + `1` câu `STT 30` ngay sau khi chốt thời hạn tiếp nhận MGHP giữa `2754/QĐ` và `2678/QĐ`), đưa tỷ lệ trả lời có nguồn gốc thực của tập `CON_HIEU_LUC` từ `3/115` lên **`66/115` (`57.4%`)**, còn **`49/115` câu** tiếp tục từ chối an toàn cho tới khi Phòng Đào tạo / CTSV cung cấp văn bản gốc còn thiếu.
   - Trong `35 CHO_RA_SOAT`: khôi phục thêm **3 câu** học phí `2025–2026` (`STT 121, 122, 123` từ `a17279.html` + `4030/QĐ-ĐHCNGTVT`).
   - **Tổng cộng toàn kho 150 Q&A:** nâng từ `19/150` lên **`85/150` câu trả lời có văn bản gốc xác thực** mà không dùng bất kỳ đoạn tóm tắt tự tạo nào.

---

## 3. TỔNG HỢP CỔNG DUYỆT LẠI 55 ĐÁP ÁN THAY THẾ (`VERIFIED-55-APPROVAL-GATE.csv`)

Sau khi mở đọc trực tiếp từng trang PDF gốc (gồm cả PDF scan `4648/QĐ-ĐHCNGTVT` 36 trang cho khóa K73–K74, `4030/QĐ`, `2754/QĐ`, `2678/QĐ`, `2679/QĐ`, `4696/QĐ`, `2104/QĐ`, `1545/QĐ`, `a16089.html`, `a17279.html`), 55 đáp án đề xuất trước đây được phân loại nghiêm ngặt như sau:

| Trạng thái cổng duyệt (`trang_thai_duyet`) | Số câu `/ 55` | Danh sách `STT` & Xử lý chuẩn hóa |
|---|---:|---|
| `READY_FOR_APPROVAL` | **36** | `4, 6, 8, 9, 13, 14, 15, 16, 19, 27, 29, 32, 33, 39, 43, 50, 58, 63, 70, 71, 74, 76, 81, 83, 85, 88, 91, 96, 101, 109, 111, 114, 119, 129, 135, 140` — Khớp 100% con số, điều kiện, thời hạn, trang/điều/khoản và hiệu lực văn bản. |
| `NEEDS_ANSWER_REVISION` | **15** | Đã biên tập sẵn bản chuẩn hóa tại cột `dap_an_chuan_hoa_sau_duyet_lai`:<br>• **Phân tách rõ K75+ (`1710/QĐ`) vs K73–K74 (`4648/QĐ`):** `STT 25` (thi lại tối đa C+ ở K73–K74 vs học lại thẳng ở K75+), `STT 80` & `STT 138` (chứng chỉ GDTC K73–K74 vs xác nhận hoàn thành K75+), `STT 112` (học phí rút học phần), `STT 141` (trần cải thiện điểm trong hạn chuẩn), `STT 145` (công thức `0,1-0,3-0,6` của K73–K74 vs `0,2-0,3-0,5` của K75+).<br>• **Chính xác hóa chi tiết câu chữ văn bản gốc:** `STT 7` (tách rõ Điểm sàn `a16471` vs Điểm chuẩn `a16655`), `STT 12` (tổ hợp `C04` thay vì `D09/D14/D15` theo `a16089.html`), `STT 56` (thời hạn tối đa gấp 2 lần theo `1545/QĐ`), `STT 84` (tách thông báo điểm sàn `a16471`), `STT 121, 122, 123` (bỏ cụm ngoại lệ tự suy diễn `"trừ học kỳ cuối khóa"` không có trong Điều 2.1c `4030/QĐ`), `STT 132` (số hành chính Phú Thọ/Vĩnh Phúc `0211.386.7405`), **`STT 144` (giữ nguyên câu hỏi gốc `GIU_NGUYEN`, bổ sung phân biệt hệ chính quy K75+ theo `1710/QĐ` với hệ từ xa K76+ theo `1545/QĐ`)**. |
| `NEEDS_SOURCE_RECHECK` | **4** | • `STT 18`: Cần văn bản kế hoạch nhập học riêng cho danh mục giấy tờ bản sao/ảnh thẻ.<br>• `STT 30`: Xung đột thời hạn tiếp nhận MGHP giữa `2754/QĐ` Điều 8.2a (HK I hết tháng 10) và `2678/QĐ` Phụ lục Mục 6 ký cùng ngày `16/04/2024` (HK I tháng 9 đến hết tháng 11).<br>• `STT 36`: Chưa có văn bản gốc quy định chi tiết thang điểm rèn luyện 100 điểm.<br>• `STT 52`: Cần nạp đồng thời `4696/QĐ-ĐHCNGTVT` (Điều 6 quy định GVCN thông báo cảnh báo học tập về gia đình) cùng `1710/QĐ` và `2677/QĐ`. |
| `INSUFFICIENT_EVIDENCE` | **0** | Không có câu nào thiếu nguồn hoàn toàn trong nhóm 55 câu đã chọn lọc. |

---

## 4. KẾ HOẠCH GẮN `hoi_dap_nguon` CHO 12 CÂU `1710/QĐ-ĐHCNGTVT` (`COMPLETE-1710-SOURCE-LINK-PLAN.csv`)

Đối chiếu nguyên tử từng mệnh đề với `tai_lieu_id = 437e269e-8acc-4cca-8973-aa1cdb9bf4d9`, `phien_ban_id = 0bfb5194-97e0-4e31-84d3-1deef5e75253` trên PostgreSQL `5435`:

- **Sẵn sàng chạy Pha 1 ngay khi được duyệt (`8` câu = `21` dòng `(qa_id, doan_id)`):** `STT 13` (2 đoạn), `STT 70` (2 đoạn), `STT 83` (3 đoạn), `STT 85` (2 đoạn), `STT 96` (4 đoạn), `STT 140` (2 đoạn), `STT 141` (2 đoạn), `STT 145` (4 đoạn). **Giữ nguyên `CHO_RA_SOAT` (không kích hoạt tự động).**
- **Hoãn sang Pha 2 sau khi cập nhật đáp án / nạp thêm văn bản (`3` câu):** `STT 52`, `STT 74`, `STT 80`.
- **CHẶN CỨNG (`1` câu):** **`STT 91` (`07185dd2-2d22-4869-91a7-ac3b06b21355`)** — Tuyệt đối không gắn nguồn và không mở `CON_HIEU_LUC` khi mục (2) trong DB vẫn ghi sai `Quy chế 368 (10-14 tín chỉ)`.

Toàn bộ quy trình chụp `pg_dump`, bảng băm `SHA-256`, khôi phục thử trên CSDL nháp cô lập `utt_staging_restore_verify`, kịch bản SQL Idempotent và `Targeted Record-Level Undo SQL` (`< 50 ms`, không đụng chạm `tin_nhan` / `phien_hoi_thoai`) đã sẵn sàng tại `SAFE-DATABASE-ROLLBACK-REVISED.md`.

---

## 5. KẾT QUẢ KIỂM THỬ HỒI QUY 310 LƯỢT TRÊN STAGING (`8` CHỈ SỐ BẮT BUỘC)

### 5.1. Bảng 8 chỉ số kiểm thử hồi quy (`150 câu gốc + 150 câu diễn đạt tự nhiên + 10 ca RBAC/Khóa`)

> **Quy tắc chấm nghiêm ngặt:** Chỉ tính vào `Trả lời đúng có nguồn` khi câu trả lời trích dẫn đúng văn bản gốc chính thức của UTT (`da_xac_minh_tep_goc = true`) và khớp nội dung PDF gốc; mọi đoạn tóm tắt tự tạo chưa có văn bản gốc nếu lọt ra ngoài đều bị tính là lỗi `Nguồn chưa xác minh`.

| Bộ kiểm thử | Tổng số câu | 1. Trả lời đúng có nguồn | 2. Từ chối hợp lệ | 3. Từ chối nhầm | 4. Trả lời sai | 5. Sai khóa / năm / đối tượng | 6. Trích dẫn sai đoạn | 7. Trả lời dựa trên nguồn chưa xác minh | 8. Lộ dữ liệu hạn chế |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`ORIG_150` (150 câu gốc)** | 150 | **19** | **131** | **0** | **0** | **0** | **0** | **0** | **0** |
| **`PARA_150` (150 câu diễn đạt tự nhiên)** | 150 | **14** | **131** | **5** | **0** | **0** | **0** | **0** | **0** |
| **`RBAC_COHORT_10` (Phân quyền & Khóa K73–K76)** | 10 | **2** (`K75`, `K76`) | **8** (`Guest/SV/Spoof/K73/K74`) | **0** | **0** | **0** | **0** | **0** | **0** |

*Ghi chú 5 ca `Từ chối nhầm` ở `PARA_150` (`STT 25, 76, 85, 109, 140`):* Do câu hỏi diễn đạt ngắn hoặc chứa tên ngành cụ thể (`Quản trị kinh doanh`, `Công nghệ thông tin`) chưa nằm trong từ vựng PDF `1710/QĐ-ĐHCNGTVT` và các bản ghi Q&A tương ứng hiện chưa gắn `hoi_dap_nguon` / đang ở `CHO_RA_SOAT`; khi phê duyệt gắn `21` dòng `hoi_dap_nguon` ở Pha 1 và chuẩn hóa đáp án ở Pha 2, bộ khớp Q&A đã xác minh sẽ giải quyết triệt để mà không cần nới lỏng ngưỡng kiểm chứng đoạn nguồn.

### 5.2. Kiểm thử Unit/Integration, Live API `8001` & Giao diện Chrome thực tế `5174`

- **Pytest an toàn dữ liệu & runtime (`backend/kiem_thu/test_an_toan_du_lieu_runtime_staging.py`):** **`20 / 20 passed`** (`15.38s`).
- **Kiểm tra kiểu tĩnh Frontend (`npx tsc --noEmit`):** **`0` lỗi (`TSC_EXIT=0`)**.
- **Giao diện Google Chrome thực tế trên `http://127.0.0.1:5174` kết nối `http://127.0.0.1:8001` (`UI assertions PASSED 100%`):**
  1. `screenshots/5174_01_recovered_stt76_hoan_thi_1710.png` — Câu hỏi hoãn thi (`STT 76` vừa khôi phục) hiển thị đầy đủ căn cứ Điều 9 Khoản 4 Điểm c–d `1710/QĐ-ĐHCNGTVT` (Trang 19 & Trang 16) kèm huy hiệu xanh `Nguồn văn bản gốc`.
  2. `screenshots/5174_02_recovered_stt96_thang_diem_1710.png` — Câu hỏi quy đổi thang điểm 10 sang điểm chữ & hệ 4 (`STT 96`) hiển thị chính xác khung `B+ (8,0–8,4 -> 3,5)`, `C+ (6,0–6,9 -> 2,5)`, `D+ (5,0–5,4 -> 1,5)` kèm trích dẫn `1710/QĐ-ĐHCNGTVT` (Trang 15 & Trang 21) và huy hiệu `Nguồn văn bản gốc`.
  3. `screenshots/5174_03_safe_refuse_wrong_diem_san.png` — Câu hỏi điểm sàn 2025 (đáp án cũ trong DB sai) được từ chối an toàn, không hiển thị số liệu sai hay nguồn giả.
  4. `screenshots/5174_04_safe_refuse_rbac_102.png` — Câu hỏi định mức giờ giảng nội bộ của giảng viên khi truy cập với vai trò Sinh viên bị chặn đúng phân quyền, `0` lộ trích dẫn nội bộ.

---

## 6. CÁC HẠNG MỤC TRÌNH PHÊ DUYỆT THEO TỪNG BƯỚC (CHỜ LỆNH CỦA USER)

Hệ thống mã nguồn bảo vệ an toàn và khôi phục truy xuất đã hoàn tất trên Staging (`0` trả lời sai, `0` nguồn chưa xác minh, `0` lộ RBAC, `19/19` câu thuộc `1710/QĐ-ĐHCNGTVT` trả lời đúng). Để tiến hành làm sạch dữ liệu trên PostgreSQL `5435`, đề nghị bạn xem xét phê duyệt theo thứ tự an toàn sau:

1. **Quyết định Phê duyệt Pha 1 (Rủi ro thấp nhất — Chỉ thêm liên kết nguồn, không mở câu hỏi ẩn):**
   - Cho phép chạy quy trình Snapshot + Khôi phục thử trên `utt_staging_restore_verify` + kịch bản SQL gắn **`21` dòng `hoi_dap_nguon`** cho **8 câu `1710/QĐ-ĐHCNGTVT` đã sạch nội dung** (`STT 13, 70, 83, 85, 96, 140, 141, 145`), giữ nguyên `CHO_RA_SOAT` và chặn cứng `STT 91`.
2. **Quyết định Phê duyệt Pha 2 (Cập nhật nội dung đáp án đã thẩm định):**
   - Xác nhận danh sách **36 câu `READY_FOR_APPROVAL`** + **15 câu đã hiệu chỉnh chuẩn hóa (`dap_an_chuan_hoa_sau_duyet_lai`, trong đó `STT 144` giữ nguyên câu hỏi gốc)** tại `VERIFIED-55-APPROVAL-GATE.csv`.
   - Chốt phương án xử lý 2 xung đột văn bản gốc ở nhóm `NEEDS_SOURCE_RECHECK`: thời hạn tiếp nhận MGHP tại `STT 30` (`2754/QĐ` hết tháng 10 vs `2678/QĐ` hết tháng 11) và việc nạp bổ sung `4696/QĐ` cho `STT 52`.
3. **Quyết định Phê duyệt Pha 3 (Nhập các tệp PDF/HTML chính thức đã có trên đĩa vào PostgreSQL `5435`):**
   - Cho phép nhập và băm trang/điều các văn bản gốc đã tải (`4648/QĐ`, `512/QĐ`, `4030/QĐ`, `2754/QĐ`, `2678/QĐ`, `2679/QĐ`, `4696/QĐ`, `2104/QĐ`, `1545/QĐ`, `a16089.html`, `a17279.html`...) để khôi phục thêm **66 câu trả lời có nguồn gốc xác thực** (nâng tổng số câu trả lời từ `19/150` lên **`85/150`**).
