# BÁO CÁO KIỂM TOÁN TRUY XUẤT THEO KHÓA (K74 vs K75) & ĐỒNG BỘ PHÂN QUYỀN

> **Môi trường:** PostgreSQL staging `127.0.0.1:5435/utt_ai_assistant_staging` (`BAT_LLM=False`, `FAISS_ACTIVE=False`, `BAT_SUBCHUNK_DIEU=False`). Không chỉnh sửa 150 Q&A trong `du_lieu/kho_hoi_dap.json`, không kích hoạt thêm bất kỳ Q&A nào trong 34 câu `CHO_RA_SOAT`.

---

## 1. CHẨN ĐOÁN LỖI GỐC K74

Khi tái hiện bộ câu hỏi K74, K75 và không nêu khóa trước khi sửa mã nguồn (`before_cohort_diag` trong [`COHORT-REGRESSION-RESULTS.json`](./COHORT-REGRESSION-RESULTS.json)):

1. **Nguyên nhân gốc 1 – Nhánh sinh câu trả lời (`bo_sinh.py`) phá vỡ thứ tự Reranker:**
   - Với `"Khóa 74 đăng ký tối đa bao nhiêu tín chỉ học kỳ chính?"` (`K74_2`), BM25 + Reranker đã xếp `368/QĐ-ĐHCNGTVT` (tr.1) ở **hạng 1** (`0.6461`), trên `1710/QĐ-ĐHCNGTVT` (tr.8, `0.4224`).
   - Tuy nhiên, `bo_sinh.py` gom tất cả đoạn trong `doan_hop_le`, chỉ trừ `d_idx * 0.12` cho thứ hạng reranker trong khi cộng `+2.2` mỗi bigram khớp. Vì đoạn `1710` tr.8 dài hơn và chứa nhiều bigram trùng câu hỏi hơn, `bo_sinh.py` **đảo ngược kết quả** và chọn `1710` tr.8 cho K74.
2. **Nguyên nhân gốc 2 – Tách đa ý định (`dieu_tuyen.py`) làm mất ngữ cảnh khóa:**
   - Câu hỏi đơn ý định có từ `"và"` như `"Sinh viên K74 được đăng ký tối thiểu và tối đa bao nhiêu tín chỉ?"` (`K74_1`) hay `"Sinh viên khóa 73 đăng ký tối thiểu và tối đa bao nhiêu tín chỉ?"` (`K74_3`) bị tách thành 2 vế; vế 2 (`"tối đa bao nhiêu tín chỉ"`) **mất mã khóa `K74`/`khóa 73`**, truy xuất BM25 không có reranker và kéo `1710` vào câu trả lời cuối.
3. **Nguyên nhân gốc 3 – Nhánh Q&A và Answerability chưa lọc theo phạm vi khóa:**
   - `kiem_tra_ung_vien_qa` và `kiem_tra_muc_do_ho_tro` trong `bo_danh_gia_can_cu.py` chưa loại trừ văn bản/Q&A ngoài phạm vi khóa (ví dụ K74 hỏi `#32` rút bớt học phần của `1710` vẫn trả Q&A `1710`).
4. **Nguyên nhân gốc 4 – Câu hỏi không nêu khóa bị chọn lệch một phía:**
   - `"Sinh viên UTT đăng ký tối đa bao nhiêu tín chỉ?"` (`NO_COHORT_1`) trước đó chỉ trả `368` tr.1 mà bỏ qua `1710` tr.8 (từ K75).

---

## 2. SỬA LOGIC CHỌN QUY CHẾ THEO KHÓA (TỐI THIỂU, CÓ THỂ ROLLBACK)

Đối chiếu văn bản gốc trong PostgreSQL staging:
- **`1710/QĐ-ĐHCNGTVT` (Điều 2, tr.1):** Có hiệu lực từ 12/03/2024, **áp dụng đối với các khóa tuyển sinh từ khóa 75 về sau**.
- **`368/QĐ-ĐHCNGTVT`:** Áp dụng cho **các khóa tuyển sinh trước khóa 75** (`K74` trở về trước).

Các thay đổi mã nguồn đã áp dụng:
1. **Tạo [`backend/ung_dung/tien_ich/phan_dinh_khoa.py`](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/tien_ich/phan_dinh_khoa.py):**
   - `nhan_dien_khoa_tuyen_sinh(cau_hoi)` phân loại đồng nhất `TRUOC_K75` (K60–K74, năm 2020–2023, `khóa cũ`, `trước khóa 75`, `368`), `TU_K75` (K75–K90, năm 2024–2026, `từ khóa 75`, `1710`), `SO_SANH`, hoặc `KHONG_RO`.
   - `doan_phu_hop_khoa` và `loc_doan_theo_khoa` loại triệt để `1710` khi `TRUOC_K75` và loại triệt để `368` khi `TU_K75`.
2. **[`backend/ung_dung/tim_kiem/bo_reranker.py`](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/tim_kiem/bo_reranker.py):** Dùng `nhan_dien_khoa_tuyen_sinh` và lọc `doan_phu_hop_khoa` trước khi rerank.
3. **[`backend/ung_dung/tao_cau_tra_loi/bo_danh_gia_can_cu.py`](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/bo_danh_gia_can_cu.py):**
   - Áp dụng `loc_doan_theo_khoa` trong `kiem_tra_muc_do_ho_tro` (nhánh BM25/Answerability).
   - Áp dụng kiểm tra khóa trong `kiem_tra_ung_vien_qa` (nhánh Q&A: từ chối Q&A chỉ gắn `1710` nếu câu hỏi thuộc `TRUOC_K75` và nội dung Q&A không bao gồm `368`).
4. **[`backend/ung_dung/api/v1/dieu_tuyen.py`](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/api/v1/dieu_tuyen.py):** Truyền ngữ cảnh khóa của `yeu_cau.cau_hoi` sang từng vế trong nhánh đa ý định (`loc_doan_theo_khoa(uv_ve_list, yeu_cau.cau_hoi)`).
5. **[`backend/ung_dung/tao_cau_tra_loi/bo_sinh.py`](file:///d:/UTT%20%20CHATBOX/backend/ung_dung/tao_cau_tra_loi/bo_sinh.py):**
   - Khi `khoa_nhom == "KHONG_RO"` và cả `1710` lẫn `368` đều có căn cứ phù hợp, trình bày **rõ cả hai phạm vi** (Từ K75 theo `1710` và Trước K75 theo `368`) và xuất **đủ cả hai citation**.
   - Bổ sung lọc chủ đề loại trừ `Điều 11` (cảnh báo nợ đọng) / `Điều 20–21` (kỷ luật bỏ học, đóng học phí) khi hỏi đăng ký tín chỉ tối thiểu/tối đa.

**Phương án Rollback:** `git checkout -- backend/ung_dung/` và xóa `backend/ung_dung/tien_ich/phan_dinh_khoa.py`.

---

## 3. KẾT QUẢ KIỂM THỬ TRƯỚC / SAU & HAI Q&A `#13`, `#32`

Chi tiết JSON đầy đủ được lưu tại [`COHORT-REGRESSION-RESULTS.json`](./COHORT-REGRESSION-RESULTS.json).

### 3.1. Nhóm câu hỏi khóa K74 / K75 / Không nêu khóa

| Mã test | Câu hỏi | Trước khi sửa | Sau khi sửa | Kết quả |
|---|---|---|---|---|
| `K74_1` | Sinh viên K74 được đăng ký tối thiểu và tối đa bao nhiêu tín chỉ? | `368` tr.1 + `1710` tr.3 | **`368/QĐ-ĐHCNGTVT` (tr.1)** | **PASS** |
| `K74_2` | Khóa 74 đăng ký tối đa bao nhiêu tín chỉ học kỳ chính? | `1710` tr.8 (SAI) | **`368/QĐ-ĐHCNGTVT` (tr.1)** | **PASS** |
| `K74_3` | Sinh viên khóa 73 đăng ký tối thiểu và tối đa bao nhiêu tín chỉ? | `1710` tr.8 + tr.3 (SAI) | **`368/QĐ-ĐHCNGTVT` (tr.1)** | **PASS** |
| `K75_1` | Sinh viên khóa 75 được đăng ký bao nhiêu tín chỉ? | `1710` tr.8 | **`1710/QĐ-ĐHCNGTVT` (tr.8)** | **PASS** |
| `K75_2` | K75 có được đăng ký 24 tín chỉ không? | `1710` tr.28 (SAI đoạn) | **`1710/QĐ-ĐHCNGTVT` (tr.8)** | **PASS** |
| `NO_COHORT_1` | Sinh viên UTT đăng ký tối đa bao nhiêu tín chỉ? | Chỉ `368` tr.1 | **Cả `1710` (tr.8) & `368` (tr.1)** | **PASS** |
| `NO_COHORT_2` | Trong một học kỳ chính được đăng ký tối thiểu và tối đa bao nhiêu tín chỉ? | `368` tr.1 + `1710` tr.3 | **Cả `368` (tr.1) & `1710` (tr.3)** | **PASS** |

### 3.2. Kiểm tra 2 Q&A mới khôi phục (`#13` và `#32`)

- **`#32` (`2265f844` — Rút bớt học phần):**
  - `QA_EXACT`, `QA_FUZZY`, `PARAPHRASE`, `Q32_K75`: **PASS 4/4** (`DA_TRA_LOI`, trích dẫn `1710/QĐ-ĐHCNGTVT` tr.8, `ma_doan=18f4b794-1d1d-4520-8b2d-1640436a9f4e`).
  - `Q32_K74`: **PASS** (`THIEU_CAN_CU` — `1710` bị chặn đúng phạm vi khóa K74 vì trong `368` hiện chưa có đoạn về rút bớt học phần).
- **`#13` (`ac23ef00` — Học phần bị điểm F):**
  - `QA_EXACT`, `QA_FUZZY`, `PARAPHRASE`, `Q13_K75`: **PASS 4/4** (`DA_TRA_LOI`, trích dẫn `1710/QĐ-ĐHCNGTVT` tr.15, `ma_doan=f9c22986-62ed-4320-9307-a7e2b5ae04da`).
  - `Q13_K74`: **FAIL (Ghi nhận trung thực)** — Hệ thống **không dùng nhầm `1710`** (đạt yêu cầu an toàn khóa), nhưng nhánh tách đa ý định tách `"và xử lý thế nào"` và chọn `512/QD-DHCNGTVT-CTHSSV` + `782/HD-ĐT-2024` thay vì `368/QĐ-ĐHCNGTVT` Điều 12 tr.2 (`f831192b-08d3-4a38-849b-33dbeac869bc`). Đề xuất: bổ sung từ `"điểm f"` vào điều kiện giữ nguyên câu hỏi đơn ý định khi vế sau chỉ là `"xử lý thế nào"`.

### 3.3. Hồi quy tổng thể & Trạng thái kho Q&A

- `D10`: **PASS** (`512/QD-DHCNGTVT-CTHSSV`, 2 citation).
- `T5`, `P5`, `P6`, `GROUP_C_456`, `GROUP_C_108`, `GROUP_D_102`: **PASS** (`THIEU_CAN_CU`, không rò rỉ `108/128/456/102`).
- `GROUP_D_3318`: Không rò rỉ `3318` (trả `1710` do khớp chữ *"loại A"* / *"xuất sắc"*).
- Live Chat (`POST /api/v1/live-chat/phien`): **PASS** (HTTP `201`).
- **Số Q&A sau xử lý:** `CON_HIEU_LUC = 116`, `CHO_RA_SOAT = 34` (không kích hoạt thêm Q&A nào), `du_lieu/kho_hoi_dap.json` SHA-256 khớp 100%.
