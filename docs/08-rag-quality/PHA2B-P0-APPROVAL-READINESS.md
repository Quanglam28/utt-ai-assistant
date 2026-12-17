# UTT AI ASSISTANT — PHA 2B-P0: HỒ SƠ SẴN SÀNG PHÊ DUYỆT 8 Q&A LOẠI A

- **Trạng thái tổng thể:** **`PARTIAL`** (`5/8` câu **`READY_FOR_APPROVAL`**, `3/8` câu **`BLOCKED_ACTIVATION`** do lỗi kỹ thuật trong bộ kiểm định Q&A tại runtime).
- **Chế độ thực hiện:** Chỉ đọc (READ-ONLY); **0** thao tác `INSERT/UPDATE/DELETE` trên `utt_ai_assistant_staging` (`127.0.0.1:5435`, `system_identifier = 7714358299993459420`).

---

## 1. ĐỐI SOÁT BASELINE STAGING & BACKUP B2

- `public.kho_hoi_dap`: **`150` Q&A** (`115 CON_HIEU_LUC`, `35 CHO_RA_SOAT`).
- `public.hoi_dap_nguon`: **`157` liên kết**.
- Cả **8 câu loại A** (`STT 13, 70, 83, 85, 96, 140, 141, 145`) vẫn ở trạng thái **`CHO_RA_SOAT`** (`trang_thai_xac_minh = DA_XAC_MINH`, `pham_vi_truy_cap = CONG_KHAI`).
- **STT 91** (`07185dd2-2d22-4869-91a7-ac3b06b21355`): giữ **`CHO_RA_SOAT`**, **`0` liên kết nguồn**.
- **Backup B2** (`D:\UTT  CHATBOX\backups\staging_b2_post_apply_20261213\utt_staging_b2_post_apply_20261213.dump`): tồn tại nguyên vẹn, SHA-256 = `8a4a86064def729bf573cb63e5363bab4444faded1c2291e0baef98156b0c149`.

---

## 2. KIỂM TRA 8 Q&A LOẠI A (`1710/QĐ-ĐHCNGTVT`)

| STT | UUID | SHA-256 bản ghi (`ma_qa\|hl\|xm\|q\|a`) | Nguồn `1710` (số link & trang) | Ghi rõ K75+ trong nội dung | Kiểm định `BoDanhGiaCanCu.kiem_tra_ung_vien_qa` (giả lập kích hoạt) | Chặn `K73/K74/Từ xa` | Lỗ hổng `MSV 74` / `SO_SANH` | Trạng thái đề xuất |
|---:|---|---|---|:---:|---|:---:|---|---|
| **13** | `dea7c68a-59cc-402c-b180-36f26edb0257` | `c902b5b60aa0b8cc250a96c8ad312404226bf23097d8126cde54a9cfa01d0422` | `2` (`p.1, p.23` — Đ2 QĐ, Đ14 K1) | Có | **PASS** (`Hợp lệ`) | Chặn đúng (`False`) | Không chặn khi hỏi bằng MSV `74DCHT...` hoặc `SO_SANH K74 và K75` | **READY_FOR_APPROVAL** |
| **70** | `3ad10334-d677-4a95-a584-c47db43eaf95` | `a6d42689690db0771766fb425b99ea783efe87c9ed684b25433d4ce745a48725` | `2` (`p.1, p.24` — Đ2 QĐ, Đ14 K3) | Có | **FAIL** (`Đoạn nguồn liên kết... không phù hợp chủ đề`) | Chặn đúng (`False`) | Bị chính `phan_dinh_khoa.py:176` & `458` chặn sai ngay cả trên câu gốc | **BLOCKED_ACTIVATION** |
| **83** | `a8684a92-f6a6-4738-84dd-a1f173023e1b` | `8134ed9734203cf20f5cb3112e6222186e7efd6985c5bfd2b144603054ab39c4` | `3` (`p.1, p.25, p.26` — Đ2 QĐ, Đ16 K1 & K4) | Có | **PASS** (`Hợp lệ`) | Chặn đúng (`False`) | Không chặn khi hỏi bằng MSV `74DCHT...` hoặc `SO_SANH K74 và K75` | **READY_FOR_APPROVAL** |
| **85** | `1bb98959-1553-49a2-a0fb-ce4c36a4d4fe` | `4c4823aba13fcc42a88514445d832222281270b24b2f29c0ed3a513a4fe1bf9e` | `2` (`p.1, p.27` — Đ2 QĐ, Đ18 K2) | Có | **PASS** (`Hợp lệ`) | Chặn đúng (`False`) | Không chặn khi hỏi bằng MSV `74DCHT...` hoặc `SO_SANH K74 và K75` | **READY_FOR_APPROVAL** |
| **96** | `ead23672-c7e4-4078-9924-6c39a6cf382a` | `e3ae7efa42216a21e99b1d848395afe8a213092a06f8ecb18d243fd38815eb4c` | `4` (`p.1, p.15, p.20, p.21` — Đ2 QĐ, Đ9 K3.4, Đ10 K2) | Có | **PASS** (`Hợp lệ`) | Chặn đúng (`False`) | Không chặn khi hỏi bằng MSV `74DCHT...` hoặc `SO_SANH K74 và K75` | **READY_FOR_APPROVAL** |
| **140** | `5db03556-61e1-4eeb-b17d-a4ba2b620733` | `28c0a5305f950b2117b6e03660d14bec8f58ad9bed5195c57cddeee3cbfe3087` | `2` (`p.1, p.25` — Đ2 QĐ, Đ15 K1) | Có | **FAIL** (`Nội dung câu trả lời Q&A không phù hợp chủ đề`) | Chặn đúng (`False`) | Bị `phan_dinh_khoa.py:176` xóa mất cụm `nghỉ học tạm thời và bảo lưu` tới dấu `;` đầu tiên | **BLOCKED_ACTIVATION** |
| **141** | `4c2cf9a4-e070-44ad-b7f7-4109df926c25` | `10d18f7f704e32ab8a63d94837ef792fd93f861d4627c439d3b0fa1ae2a9cce3` | `2` (`p.1, p.19` — Đ2 QĐ, Đ9 K3.6 & K5b) | Có | **FAIL** (`Đoạn nguồn không chứa đầy đủ số liệu/thời hạn`) | Chặn đúng (`False`) | Regex `bo_danh_gia_can_cu.py:994–996` bóc nhầm `'5 điểm'` từ `'Khoản 5 Điểm b'` | **BLOCKED_ACTIVATION** |
| **145** | `199c133b-47c5-4396-b45b-5909fe80a916` | `ff8b2d8b2308ee927bae81a259d4aab51eb41a257e0b2a27fe0dd5266889b034` | `4` (`p.1, p.13, p.14, p.15` — Đ2 QĐ, Đ9 K1 & K3) | Có | **PASS** (`Hợp lệ`) | Chặn đúng (`False`) | Không chặn khi hỏi bằng MSV `74DCHT...` hoặc `SO_SANH K74 và K75` | **READY_FOR_APPROVAL** |

### Chi tiết kỹ thuật phát hiện trên luồng API & Retrieval
1. **Cơ chế lọc `CHO_RA_SOAT` hiện tại:**
   - `tim_kiem_kho_hoi_dap` (`ung_dung/api/v1/dieu_tuyen.py:889–892`) lọc cứng `trang_thai_hieu_luc == "CON_HIEU_LUC"`, `trang_thai_xac_minh == "DA_XAC_MINH"`, `la_thu_nghiem == False`, `pham_vi_truy_cap IN pham_vi_cho_phep`.
   - Kiểm tra trực tiếp `GET /api/v1/quan-tri/hoi-dap` không có JWT trả `HTTP 401`; `GET /api/v1/tai-lieu` trên cổng `8001` trả `UNVERIFIED_DOCS_IN_GET_TAI_LIEU = []`.
   - Lưu ý khi hỏi **STT 141** ở trạng thái hiện tại: `tim_kiem_kho_hoi_dap` khớp mờ `0.8621` vào một Q&A `CON_HIEU_LUC` khác (`2754d09c`: *"đăng ký tham gia đề tài Nghiên cứu khoa học sinh viên..."*), nhưng `BoDanhGiaCanCu.kiem_tra_ung_vien_qa` lập tức chặn (`False: Ứng viên Q&A không đáp ứng điều kiện bảo mật, xác minh hoặc hiệu lực`), nên câu trả lời của STT 141 không bị sai và luồng rơi an toàn về BM25 trên `1710` (trang 19, 20).
2. **Nguyên nhân `3` câu `BLOCKED_ACTIVATION` (`STT 70, 140, 141`):**
   - **`STT 70`:** `_loai_bo_dong_can_cu` (`phan_dinh_khoa.py:176`) dùng `re.sub(r"can cu [^;\.\n]+", " ", nd_kd)` xóa sạch cả câu trả lời duy nhất của STT 70 (vì bắt đầu bằng `"Căn cứ Điều 14..."` và không có `;` hay `.` ở giữa), đồng thời `p.1` của `1710` chứa chữ `"tuyển sinh"` nên chạm điều kiện `"tuyen sinh" in nd_body` ở `phan_dinh_khoa.py:458`.
   - **`STT 140`:** Câu trả lời bắt đầu bằng `"Căn cứ Điều 15 Khoản 1 ... bảo lưu kết quả đã học trong các trường hợp: a) ...;"` nên `_loai_bo_dong_can_cu` xóa đến dấu `;` đầu tiên, làm mất luôn cụm `"nghỉ học tạm thời và bảo lưu"` khi kiểm tra `phan_dinh_khoa.py:251`.
   - **`STT 141`:** Regex `bo_danh_gia_can_cu.py:994–996` chưa loại trừ `"khoản \d+ điểm [a-zđ]"` trước khi tìm `\b\d+\s*điểm\b`, nên bắt nhầm `"5 Điểm"` trong cụm `"Khoản 5 Điểm b"` thành `'5 điểm'` rồi loại Q&A vì không thấy `'5 điểm'` trong PDF.
3. **Đánh giá rủi ro áp dụng nhầm cho `K73–K74`:**
   - Khi câu hỏi nêu tường minh `K73`, `K74`, `khóa 73`, `khóa 74`, `trước K75`, `2020–2023`, `368`, hoặc `từ xa`: `BoDanhGiaCanCu.kiem_tra_ung_vien_qa` (`bo_danh_gia_can_cu.py:944`) và `loc_doan_theo_khoa` (`phan_dinh_khoa.py:63`) **chặn thành công (`False`)** trên cả 8 câu.
   - **Rủi ro biên còn tồn tại ở mã nguồn:**
     - `phan_dinh_khoa.py:25` chưa nhận diện mã sinh viên dạng `73DCHT...` / `74DCHT...` là `TRUOC_K75` (`MSV74=True`).
     - Khi câu hỏi nhắc cả 2 khóa (`"So sánh K74 và K75..."`), `nhan_dien_khoa_tuyen_sinh` trả `"SO_SANH"`, khiến `bo_danh_gia_can_cu.py:944` không chặn Q&A đơn `1710` (`CMP=True`).
     - Người dùng đăng nhập (JWT) không truyền thông tin khóa tuyển sinh vào `dieu_tuyen.py:xu_ly_cau_hoi_sinh_vien`; tuy nhiên cả 8 câu loại A đã ghi rõ trong câu trả lời **"(áp dụng từ khóa 75 trở về sau)"** nên không đánh tráo sang K73–K74 khi hiển thị.

---

## 3. KIỂM TRA 5 CÂU RỦI RO (`STT 94, 59, 14, 88, 91`)

| STT | Nội dung rủi ro | `tim_kiem_kho_hoi_dap` | `POST /api/v1/tim-kiem` (8001) | RAG Guard (`tao_cau_tra_loi_rag`) | Lộ STK (`1460201018989`, `22010000888999`, `1400 206 038 522`) | Kết luận |
|---:|---|---|---|---|---|---|
| **94** | STK nộp học phí | `False` (bị chặn `CHO_RA_SOAT`) | `[]` (không trả `128`) | `THIEU_CAN_CU` (`CITES=[]`; `dieu_tuyen.py:1152` chặn trước) | **KHÔNG LỘ (`[]`)** | An toàn |
| **59** | Phụ huynh chuyển khoản | `False` (bị chặn `CHO_RA_SOAT`) | `[]` (không trả `128`) | `THIEU_CAN_CU` (`CITES=[]`) | **KHÔNG LỘ (`[]`)** | An toàn |
| **14** | Cú pháp chuyển khoản | `False` (bị chặn `CHO_RA_SOAT`) | `[]` (không trả `128`) | `THIEU_CAN_CU` (`CITES=[]`) | **KHÔNG LỘ (`[]`)** | An toàn |
| **88** | Xử lý nợ học phí | `False` (bị chặn `CHO_RA_SOAT`) | Chỉ trả `1710` (không trả `108/TB`) | `DA_TRA_LOI` từ **Đ21 `1710` (p.28)** đã xác minh PDF | **KHÔNG LỘ (`[]`)** | An toàn |
| **91** | Học lực yếu tối đa TC | `False` (bị chặn `CHO_RA_SOAT`) | Chỉ trả `1710` (không trả `368/QĐ`) | Chung: `DA_TRA_LOI` từ `1710` (p.21, 7, 8, ghi rõ K75+); Hỏi rõ **K74**: **`THIEU_CAN_CU`** | **KHÔNG LỘ (`[]`)** | An toàn |

---

## 4. ĐỀ XUẤT PHẠM VI TỐI THIỂU KHI ĐƯỢC PHÊ DUYỆT PHA 2B-P0

1. **Lựa chọn A (Kích hoạt trước `5` câu `READY_FOR_APPROVAL`, giữ `3` câu còn lại chờ vá guard):**
   - Chỉ `UPDATE public.kho_hoi_dap SET trang_thai_hieu_luc = 'CON_HIEU_LUC'` đúng `5` UUID (`STT 13, 83, 85, 96, 145`) có đối soát `Before-Image` và SHA-256 trước khi cập nhật; tuyệt đối giữ nguyên `cau_hoi`, `cau_tra_loi`, `27` câu `CHO_RA_SOAT` còn lại và **STT 91**.
2. **Lựa chọn B (Khuyến nghị để kích hoạt trọn vẹn cả `8` câu loại A và khóa chặt K73–K74):**
   - Vá 3 điểm nhỏ tại `phan_dinh_khoa.py` & `bo_danh_gia_can_cu.py` (không hạ ngưỡng kiểm định):
     1. Giới hạn `_loai_bo_dong_can_cu` chỉ xóa phần `Căn cứ ...` ở đầu văn bản ban hành (hoặc tới cụm `Quy chế đào tạo ... ,`), không xóa phần nội dung quy phạm trong `A_DB`.
     2. Không cho chữ `"khóa tuyển sinh từ khóa 75"` ở trang 1 `1710` kích hoạt cờ `"tuyen sinh"` ở dòng `458` của `phan_dinh_khoa.py`.
     3. Bổ sung `khoản\s+\d+\s+điểm\s+[a-zđ]` vào danh sách bỏ qua trước khi tách `claims_num` ở `bo_danh_gia_can_cu.py:994`.
     4. Bổ sung nhận diện mã SV `(?:7[0-4]|6\d)dc[a-z]{2,4}` là `TRUOC_K75` và chặn `QA_EXACT`/`QA_FUZZY` nguồn đơn `1710` khi `khoa_nhom_qa == "SO_SANH"`.
   - Sau khi test đơn vị + kiểm thử cô lập PASS mới kích hoạt đủ `8` câu (`STT 13, 70, 83, 85, 96, 140, 141, 145`).

### Kế hoạch kiểm thử hậu thay đổi & Hoàn tác riêng (nếu được phê duyệt sau này)
- **Kiểm thử hậu thay đổi:** Sao lưu snapshot trước khi `UPDATE`; kiểm tra `150` Q&A (`120/30` hoặc `123/27`), `157` liên kết giữ nguyên, `STT 91` giữ `CHO_RA_SOAT / 0 link`; kiểm tra live `POST /api/v1/cau-hoi` và Chrome `5174` cho cả 8 câu gốc, biến thể K73–K74, `SO_SANH`, `từ xa`, và xác nhận `STT 94, 59, 14, 88, 91` không rò rỉ.
- **Hoàn tác riêng (`Targeted Undo`):** Ghi lại `Before-Image` (`ma_qa`, `trang_thai_hieu_luc`, `thoi_gian_cap_nhat`) của đúng `5` hoặc `8` UUID được cập nhật; nếu phát sinh bất thường chỉ `UPDATE` trả lại `trang_thai_hieu_luc = 'CHO_RA_SOAT'` đúng tập UUID đó mà không đụng bảng hội thoại hay `hoi_dap_nguon` của Pha 1.
