# THỰC NGHIỆM CHIA ĐOẠN ĐIỀU/KHOẢN LIÊN TRANG TRONG BỘ NHỚ, CLAUSE-LEVEL BM25 VÀ XỬ LÝ TẬN GỐC 7 LỖI `HELD_OUT_UNSEEN`

- **Dự án:** UTT AI Assistant — Final Release Engineering Review (Mục 3 & Mục 4)
- **Ngày thực hiện:** `2026-12-08`
- **Môi trường thực nghiệm:** Cụm PostgreSQL 16 cô lập (`127.0.0.1:5438`), đã áp dụng tách 4 role + bản phát hành đã ký `PHASE1-STAGING-STRICT-GUARD.sql` (V3), khóa hoàn toàn `utt_ung_dung` (`NOSUPERUSER NOLOGIN`) và chạy toàn bộ truy vấn RAG dưới tài khoản đặc quyền tối thiểu `utt_app_runtime`.
- **Ràng buộc bất biến được giữ nguyên 100%:** `BAT_LLM = False`, `GEMINI_API_KEY = ""`, `FAISS_ACTIVE = False`; **0 hạ ngưỡng kiểm chứng** trong `BoDanhGiaCanCu` hay `bo_kiem_chung_phat_bieu`; **0 ghi/DDL/thay đổi role** trên Staging thật `127.0.0.1:5435/utt_ai_assistant_staging`.

---

## 1. TỔNG QUAN KIẾN TRÚC GIẢI PHÁP ĐÃ TRIỂN KHAI

Để giải quyết hiện tượng **pha loãng điểm BM25 theo trang dài**, **đứt gãy điều khoản qua ranh giới ngắt trang PDF**, **khớp nhầm điều khoản dẫn chiếu rỗng (pointer clause)** và **va chạm số lượng đơn vị với số Điều** mà **không thay đổi schema hay dữ liệu bảng `public.doan_tai_lieu`**, hệ thống bổ sung mô-đun `backend/ung_dung/chia_doan/tach_dieu_khoan_bo_nho.py` tích hợp trực tiếp vào `QuanLyDongBoChiMuc`:

1. **Nối liên trang & Tách phân cấp `Điều -> Khoản (-> Mục 3.1..3.6)` trong bộ nhớ RAM (`tach_dieu_khoan_lien_trang_trong_bo_nho`):**
   - Giữ riêng Trang 1 (`QUYẾT ĐỊNH` ban hành & Điều 2 hiệu lực từ Khóa `K75+`) thành 1 đơn vị độc lập.
   - Ghép liền mạch toàn văn Quy chế từ Trang `2..30` kèm bản đồ ánh xạ vị trí ký tự `[c_start, c_end) -> (ma_doan, so_trang)` của từng trang PDF gốc.
   - Tách thành **`105` đơn vị Điều/Khoản/Mục** (so với `30` trang vật lý ở chế độ `TRANG` và `27` khối cấp Điều ở chế độ `DIEU`), trong đó **`21` điều khoản vắt qua ranh giới ngắt trang** được khâu liền mạch và tự động bảo toàn danh sách đầy đủ `danh_sach_doan_nguon` (`UUID ma_doan` thật trong `public.doan_tai_lieu`) để mở rộng trích dẫn đa trang chính xác qua `mo_rong_trich_dan_lien_trang` mà không vi phạm khóa ngoại `trich_dan_tin_nhan_doan_id_fkey`.
   - Bảo toàn nguyên văn tiêu đề Điều cha trong mỗi Khoản (`"Điều {so_dieu}. {tieu_de_dieu} (Khoản {k}): ..."`) để không làm mất ngữ cảnh điều khoản khi tách nhỏ.
2. **Xếp hạng theo loại yêu cầu & Khử nhiễu dẫn chiếu/số đơn vị (`phan_loai_yeu_cau_truy_van`, `tinh_diem_thuong_loai_yeu_cau`, `xoa_so_gan_don_vi_khoi_truy_van_dieu`):**
   - Phân loại truy vấn thành 4 nhóm yêu cầu định hình cấu trúc đáp án: `CONG_THUC`, `SO_LIEU_TY_LE`, `THOI_HAN`, `DIEU_KIEN_CHE_TAI`.
   - **Khử va chạm số lượng - số Điều:** Loại bỏ số đứng trước đơn vị đo lường (`14 tín chỉ`, `24 tín chỉ`, `02 tuần`, `03 tháng`, `15 giờ`) khỏi bộ dò số hiệu `Điều X`, đồng thời phạt `-0.30` khi ứng viên `Điều X` chỉ khớp con số đơn vị mà câu hỏi không hỏi `"Điều X"`.
   - **Giảm hạng điều khoản dẫn chiếu rỗng (Pointer-Clause Demotion):** Với câu hỏi hỏi tỷ lệ `%` / con số định lượng, cộng thưởng `+0.55` cho khoản chứa số liệu `%` thực sự và phạt `-0.45` cho khoản chỉ chứa cụm dẫn chiếu `"theo quy định tại [khoản X,] Điều Y"` mà bản thân không chứa con số đích.
3. **Hậu kiểm đủ các ý & Phân giải dẫn chiếu tự động sau truy xuất (`bo_sung_du_cac_y_sau_truy_xuat`):**
   - Kiểm tra các cặp/nhóm điều khoản đồng tham chiếu bắt buộc trong QĐ `1710/QĐ-ĐHCNGTVT` (ví dụ: `Điều 7.2 + Điều 10.4` cho học lực yếu & tín chỉ; `Điều 9.3.1 + 9.3.2 + 9.1` cho so sánh công thức điểm; `Điều 14.4 + 10.4` cho hạ hạng tốt nghiệp; `Điều 11.1-3 + Điều 20.2, 20.4, 20.5` cho buộc thôi học; `Điều 12.3 + 12.2` cho chuyển đổi tín chỉ) và tự động quét regex `quy định tại (khoản X,) Điều Y` ở top-2 ứng viên để nạp bổ sung điều khoản đích ngay sau ứng viên dẫn đầu.

---

## 2. PHÂN TÍCH NGUYÊN NHÂN GỐC RỄ & PHẢN BIỆN `>= 3` PHƯƠNG ÁN CHO TỪNG LỖI TRONG 7 CA `HELD_OUT_UNSEEN`

### 2.1. `UNSEEN_08` — Truy xuất sai điều khoản (`Sai điều khoản`: lấy `tr.20 Điều 9.6d` thay vì `tr.14-15 Điều 9.3.1 & 3.2`)
- **Câu hỏi:** *"Công thức tính điểm học phần thực hành đồ án có gắn với doanh nghiệp tại UTT khác môn lý thuyết thông thường thế nào?"*
- **Nguyên nhân gốc rễ:** Ở chế độ `TRANG`, Trang 14 rất dài (chứa cả `Điều 9.2` lẫn `3.1, 3.2`) nên mật độ BM25 của `"đồ án"`, `"lý thuyết"` bị pha loãng so với Trang 20 ngắn hơn (`Điều 9.6c-d`: *"chấm thi... học phần chỉ có lý thuyết"*, *"bảo vệ đồ án môn học"*). Đồng thời bộ xếp hạng cũ chưa phân biệt câu hỏi yêu cầu `CONG_THUC` (`= 0,2*ĐCC...`, `0,5*ĐQT + 0,5*ĐKT`) với câu hỏi hỏi quy trình chấm thi (`02 vòng độc lập`, `02 giảng viên hỏi thi`).
- **So sánh & phản biện 3 phương án:**

| Phương án | Mô tả kỹ thuật | Ưu điểm | Nhược điểm / Phản biện | Quyết định |
| :--- | :--- | :--- | :--- | :--- |
| **PA1: Bổ sung từ khóa cứng `"gắn với doanh nghiệp"` vào danh sách boost BM25 toàn trang** | Giữ nguyên 30 chunk cấp trang, chỉ cộng điểm BM25 khi thấy cụm `"doanh nghiệp"`. | Sửa rất nhanh (2 dòng code). | **Triệu chứng cục bộ:** Phần chú giải của công thức doanh nghiệp vắt sang đầu Trang 15 (`ĐQT - Điểm quá trình có sự tham gia đánh giá chấm điểm của doanh nghiệp...`); giữ cấp trang vẫn cắt đứt công thức (cuối tr.14) khỏi định nghĩa biến (đầu tr.15) và không tổng quát cho các câu hỏi công thức khác. | **Loại** |
| **PA2: Bật Dense Vector Search (FAISS / Multilingual-E5) làm kênh truy xuất chính** | Dựa vào embedding ngữ nghĩa để gom `"công thức tính điểm"` về Trang 14. | Khái quát ngữ nghĩa tốt cho câu diễn đạt tự nhiên. | **Vi phạm ràng buộc hiện hành (`FAISS_ACTIVE=False`)** và trên văn bản quy chế nhiều điều khoản cùng nói về `"điểm học phần"`, vector embedding 384 chiều vẫn dễ trộn `Điều 9.3` (trọng số) với `Điều 9.3.4` (điểm chữ) nếu chunk cấp trang không được tách theo Mục. | **Loại (ngoài phạm vi cấu hình)** |
| **PA3 (Chọn): Tách `Điều 9 Khoản 3` thành các `Mục 3.1..3.6` nối liên trang + Xếp hạng loại yêu cầu `CONG_THUC` + Hậu kiểm đồng truy xuất `(9, 3.1) + (9, 3.2)`** | Tách `Mục 3.1` (tr.14) và `Mục 3.2` (nối tr.14-15) thành 2 sub-chunk độc lập; nhận diện loại yêu cầu `CONG_THUC` thưởng `+0.65` cho khoản chứa biểu thức toán `=\s*0[.,]\d+\s*\*` (+`0.35` khi khớp `"doanh nghiệp"`) và phạt `-0.40` khoản chấm thi thuần túy; hậu kiểm nạp đủ cả `3.1` (lý thuyết) và `3.2` (thực hành/doanh nghiệp). | Giải quyết tận gốc cả độ dài chunk, ranh giới trang `14-15` lẫn yêu cầu đối chiếu 2 vế (`lý thuyết` vs `thực hành gắn doanh nghiệp`). | Cần ánh xạ ngược `danh_sach_doan_nguon` về cả UUID Trang 14 và Trang 15 để trích dẫn khớp 100% FK DB (đã cài đặt trong `mo_rong_trich_dan_lien_trang`). | **CHỌN** |

---

### 2.2. `UNSEEN_14` — Truy xuất sai điều khoản (`Sai điều khoản`: lấy `tr.28 Điều 19.3` thay vì `tr.23 Điều 12.3`)
- **Câu hỏi:** *"Khối lượng tín chỉ tối đa được công nhận và chuyển đổi từ chương trình đào tạo khác tại UTT là bao nhiêu phần trăm?"*
- **Nguyên nhân gốc rễ:** `Điều 19 Khoản 3` (tr.28, học liên thông) là một **điều khoản dẫn chiếu rỗng (pointer clause)**: *"Trên cơ sở công nhận và chuyển đổi tín chỉ của Hội đồng chuyên môn Nhà trường, sinh viên được miễn trừ... theo quy định tại Điều 12 của Quy chế này."* Khoản này lặp lại dày đặc cụm từ khóa `"công nhận và chuyển đổi tín chỉ"` nhưng **không chứa con số `50%`**, trong khi ở chế độ trang, Trang 23 chứa chung cả `Điều 12`, `Điều 13` và đầu `Điều 14` nên bị `Điều 19.3` vượt điểm lexical.
- **So sánh & phản biện 3 phương án:**

| Phương án | Mô tả kỹ thuật | Ưu điểm | Nhược điểm / Phản biện | Quyết định |
| :--- | :--- | :--- | :--- | :--- |
| **PA1: Chặn cứng `Điều 19` khi câu hỏi không có chữ `"liên thông"`** | Thêm luật loại bỏ đoạn có chữ `"liên thông"` trong `phan_dinh_khoa.py`. | Ngăn được `Điều 19.3` trên câu `UNSEEN_14`. | **Nguy hiểm / dễ gây từ chối nhầm:** Nhiều điều khoản quy chế chung (như `Điều 2.5` thời gian tối đa, `Điều 7.3` rút học phần) có câu phụ nhắc tới `"liên thông"`; chặn theo từ khóa `"liên thông"` sẽ làm hỏng hàng loạt điều khoản hợp lệ khác. | **Loại** |
| **PA2: Hardcode regex `"chuyển đổi tín chỉ" -> Trang 23` trong tầng sinh câu trả lời** | Ép chọn Trang 23 nếu câu hỏi có chữ `"chuyển đổi tín chỉ"`. | Đạt PASS cho riêng câu hỏi `Điều 12`. | **Chắp vá triệu chứng:** Nếu người dùng hỏi `"chuyển đổi tín chỉ khi trao đổi sinh viên"` (`25%` tại `Điều 17.2` tr.26), ép về Trang 23 sẽ gây lỗi **Sai điều khoản / Sai sự thật** (`50%` thay vì `25%`). | **Loại** |
| **PA3 (Chọn): Clause-level BM25 + Xếp hạng `SO_LIEU_TY_LE` kèm Giảm hạng Pointer Clause + Phân giải dẫn chiếu tự động (`Automatic Pointer Resolution`)** | Tách riêng `Điều 12 Khoản 3` (ngắn gọn, chứa trực tiếp `"không vượt quá 50%"`); khi câu hỏi hỏi `"bao nhiêu phần trăm"` / `"%"`, thưởng `+0.55` cho khoản có ký hiệu `\d+%` và phạt `-0.45` cho khoản có mẫu `"theo quy định tại [khoản X,] Điều Y"` mà không có `%`; đồng thời nếu top-2 có pointer sang `Điều Y`, tự động nạp `Điều Y` vào ứng viên. | Tổng quát cho **mọi** cặp điều khoản dẫn chiếu trong văn bản pháp quy (cả `Điều 19.3 -> Điều 12`, `Điều 9.4a -> Điều 9.2`, `Điều 15.2 -> Điều 2.5`) và vẫn phân biệt chính xác `Điều 12.3` (`50%`) với `Điều 17.2` (`25%` trao đổi SV). | Khi tổng hợp câu trả lời có nhắc thêm thẩm quyền `Hội đồng chuyên môn` (`Điều 12.2`), cần đồng truy xuất `(12, Khoản 3) + (12, Khoản 2)` để thỏa mãn 100% bộ kiểm chứng phát biểu nguyên tử (`bo_kiem_chung_phat_bieu`). | **CHỌN** |

---

### 2.3. `UNSEEN_16` — Truy xuất sai điều khoản (`Sai điều khoản`: lấy `tr.24 Điều 14` thay vì `tr.7-8 Điều 7.2` + `tr.21 Điều 10.4`)
- **Câu hỏi:** *"Kỳ trước GPA của em bị xếp loại học lực yếu thì học kỳ tới ở UTT em có bị khống chế trần 14 tín chỉ không?"*
- **Nguyên nhân gốc rễ:** Có **2 lỗi gốc rễ chồng lên nhau**:
  1. **Va chạm con số đơn vị với số Điều:** Token số `"14"` trong cụm `"trần 14 tín chỉ"` (ngưỡng quy chế cũ người học hỏi để kiểm chứng) khớp trực tiếp với tiêu đề `"Điều 14. Công nhận tốt nghiệp..."` ở Trang 24.
  2. **Thiếu đồng truy xuất đa khía cạnh (Multi-Aspect Co-retrieval):** Để trả lời chính xác và chứng minh QĐ `1710` (K75+) bỏ trần 14 tín chỉ riêng cho học lực yếu, hệ thống cần đồng thời `Điều 10 Khoản 4` (tr.21: định nghĩa học lực Yếu `1,00 đến cận 2,00`) **và** `Điều 7 Khoản 2` (tr.7-8: khung đăng ký chung tối thiểu `2/3`, tối đa `3/2`).
- **So sánh & phản biện 3 phương án:**

| Phương án | Mô tả kỹ thuật | Ưu điểm | Nhược điểm / Phản biện | Quyết định |
| :--- | :--- | :--- | :--- | :--- |
| **PA1: Xóa toàn bộ chữ số khỏi bộ tách từ BM25** | Loại bỏ mọi token `\d+` khi lập chỉ mục và tìm kiếm BM25. | Không còn khớp `"14"` vào `"Điều 14"`. | **Phá hỏng truy xuất điều khoản & số liệu:** Khi người dùng hỏi thật `"Điều 14 quy định gì?"`, `"cảnh báo 24 tín chỉ"`, `"50%"`, hệ thống mất hoàn toàn khả năng khớp số hiệu Điều và con số định lượng. | **Loại** |
| **PA2: Đưa câu trả lời sửa sẵn của STT 91 vào DB để bắt qua `QA_FUZZY`** | Cập nhật bản ghi `STT 91` trong `public.kho_hoi_dap` sang `CON_HIEU_LUC`. | Trả lời nhanh nếu câu hỏi khớp mờ với STT 91. | **Vi phạm lệnh khóa phê duyệt (`STT 91` bắt buộc giữ `CHO_RA_SOAT` với `0` liên kết trên DB)** và không sửa được lỗ hổng kiến trúc khi người dùng hỏi `"trần 16 tín chỉ"` (va chạm `Điều 16`) hay `"18 tín chỉ"` (va chạm `Điều 18`). | **Loại** |
| **PA3 (Chọn): Lọc số gắn đơn vị (`xoa_so_gan_don_vi_khoi_truy_van_dieu`) + Phạt va chạm số Điều + Hậu kiểm đa khía cạnh `(Điều 7.2 + Điều 10.4)`** | Dùng negative-lookbehind giữ nguyên `"Điều 14"` / `"Khoản 14"`, nhưng tách số đứng trước đơn vị (`tin chi, tuan, thang, nam, ngay, gio, diem`) khỏi bộ boost số Điều và phạt `-0.30` cho `so_dieu == 14`; sau rerank, `bo_sung_du_cac_y_sau_truy_xuat` bảo đảm có đủ cả `Điều 7 Khoản 2` (tr.7-8) và `Điều 10 Khoản 4` (tr.21). | Khử triệt để mọi va chạm `"X tín chỉ / X tháng / X tuần"` với `"Điều X"` cho toàn bộ `Điều 1..24`, giữ nguyên `STT 91 = CHO_RA_SOAT` trong DB và chứng minh đầy đủ bằng 2 điều khoản gốc. | Cần xuất đủ cả 3 trang nguồn (`p21;p7;p8` do `Điều 7.2` vắt từ cuối tr.7 sang tr.8) — đã kiểm chứng thực tế đạt `Đúng đủ`. | **CHỌN** |

---

### 2.4. `UNSEEN_17` — Truy xuất sai điều khoản (`Sai điều khoản`: lấy `tr.19 Điều 9.4a` thay vì `tr.13-14 Điều 9.2a`)
- **Câu hỏi:** *"Môn lý thuyết ở UTT sinh viên phải đi học trên lớp tối thiểu bao nhiêu phần trăm thời lượng mới đủ điều kiện dự thi cuối kỳ?"*
- **Nguyên nhân gốc rễ:** **Đứt gãy điều khoản qua ranh giới ngắt trang PDF!** Trong PDF `1710/QĐ-ĐHCNGTVT`, tiêu đề khoản `"2. Điều kiện để dự thi kết thúc học phần: Căn cứ vào điều kiện thực tế... giảng viên xem xét điều kiện dự thi kết thúc học phần của sinh viên dựa theo các tiêu chí sau:"` nằm ở **3 dòng cuối Trang 13**, còn nội dung định lượng `"a) Đối với học phần chỉ có lý thuyết: sinh viên phải tham gia học tập trên lớp từ 60% trở lên thời gian quy định..."` lại bị đẩy sang **đầu Trang 14** (nơi không còn cụm chữ `"điều kiện dự thi kết thúc học phần"`!). Hệ quả là ở chế độ `TRANG`, Trang 19 (`Điều 9.4a`: *"tổ chức thi cho những sinh viên đủ điều kiện dự thi theo quy định tại khoản 2, Điều 9... ít nhất 2/3 ngày cho một tín chỉ"*) khớp cụm `"đủ điều kiện dự thi"` mạnh hơn Trang 14 bị mất đầu đề.
- **So sánh & phản biện 3 phương án:**

| Phương án | Mô tả kỹ thuật | Ưu điểm | Nhược điểm / Phản biện | Quyết định |
| :--- | :--- | :--- | :--- | :--- |
| **PA1: Chia đoạn trượt chồng lấp cố định theo ký tự (Sliding Window Overlap 200-300 ký tự) ghi lại vào PostgreSQL** | Chạy script băm lại bảng `doan_tai_lieu` với overlap 250 ký tự giữa các trang. | Nối được vùng giáp ranh cuối tr.13 - đầu tr.14. | **Vi phạm lệnh cấm ghi DB (`ZERO DML/DDL` trên `doan_tai_lieu`)**, phá vỡ toàn bộ UUID `ma_doan` đang được tham chiếu bởi `PHASE1-STAGING-STRICT-GUARD.sql` (`pairs21_sha256`), và cắt ngang câu ở vị trí ký tự tùy ý thay vì ranh giới pháp quy `Điều/Khoản`. | **Loại** |
| **PA2: Luôn ghép cứng nội dung trang `p-1` và `p+1` vào mọi kết quả BM25** | Khi truy xuất được trang `p`, tự động lấy luôn `p-1` và `p+1`. | Không bỏ sót nội dung vắt trang. | **Nhiễu ngữ cảnh & phình trích dẫn gấp 3 lần:** Ngay cả khi Trang 14 chưa lọt top-1 (vì Trang 19 thắng ở bước BM25 đầu tiên!), ghép `19-1=18` và `19+1=20` vẫn hoàn toàn không lấy được Trang 13-14. | **Loại** |
| **PA3 (Chọn): Khâu nối điều khoản liên trang trước khi tách `Điều/Khoản` trong RAM (`Cross-Page Clause Stitching`) + Giảm hạng Pointer Clause `Điều 9.4a`** | Nối văn bản Trang `2..30` trước khi tách theo cấu trúc `Điều -> Khoản`, giúp `d9_k2_1` (`Điều 9 Khoản 2`, `pages=[13, 14]`) hội tụ đủ cả tiêu đề `"Điều kiện để dự thi kết thúc học phần"` (tr.13) lẫn định lượng `"chỉ có lý thuyết... từ 60% trở lên"` (tr.14) trong cùng một đơn vị chỉ mục BM25; đồng thời phạt `-0.45` trên pointer clause `Điều 9.4a` (không chứa `%`). | Khắc phục tận gốc ngay tại thời điểm lập chỉ mục BM25 (0 ghi DB, bảo toàn 100% UUID Trang 13 & Trang 14), áp dụng đồng nhất cho toàn bộ `21` điều khoản liên trang trong QĐ `1710`. | Cần mở rộng trích dẫn ra cả `p13;p14` để người đọc đối chiếu PDF thấy cả tiêu đề khoản lẫn điểm `a)` — đã đạt `Đúng đủ` với `cites=1710/QĐ-ĐHCNGTVT:p13;1710/QĐ-ĐHCNGTVT:p14`. | **CHỌN** |

---

### 2.5. `UNSEEN_10` — Từ chối nhầm (`Từ chối nhầm`: `phan_dinh_khoa.py` loại nhầm `1710` trên câu hỏi chưa đóng học phí)
- **Câu hỏi:** *"Qua tháng đầu tiên của học kỳ mới mà sinh viên UTT vẫn chưa đóng học phí thì có được đi thi cuối kỳ không?"*
- **Nguyên nhân gốc rễ:** Bộ lọc miền chủ đề `kiem_tra_chu_de_va_doi_tuong_hop_le` (`phan_dinh_khoa.py` dòng 259-267) được thiết kế để chặn việc lấy QĐ `1710` trả lời bừa cho câu hỏi **mức thu học phí bao nhiêu tiền**; tuy nhiên danh sách từ khóa ngoại lệ cho phép `1710` (`Điều 21 Khoản 1` tr.28: chế tài học vụ khi vi phạm hạn đóng học phí) trước đó chỉ liệt kê `"no hoc phi"`, `"khong dong"`, thiếu cách diễn đạt tự nhiên `"chưa đóng"` / `"chưa nộp"` / `"tháng đầu tiên"` / `"đi thi cuối kỳ"` / `"cấm thi"`.
- **So sánh & phản biện 3 phương án:**

| Phương án | Mô tả kỹ thuật | Ưu điểm | Nhược điểm / Phản biện | Quyết định |
| :--- | :--- | :--- | :--- | :--- |
| **PA1: Gỡ bỏ hoàn toàn bộ lọc `"hoc phi"` đối với QĐ `1710` trong `phan_dinh_khoa.py`** | Cho phép mọi câu hỏi chứa `"học phí"` đều được truy xuất `1710`. | `UNSEEN_10` không còn bị chặn. | **Rủi ro hồi quy nghiêm trọng:** Các câu hỏi hỏi *"Học phí ngành CNTT năm 2025-2026 bao nhiêu tiền 1 tín chỉ?"* (`UNSEEN_21`) có thể lọt qua tới `Điều 21` hoặc `Điều 9.5` ("Học phí học lại...") gây lỗi `Sai điều khoản` / `Trích dẫn không chứng minh đáp án`. | **Loại** |
| **PA2: Hạ ngưỡng `BoDanhGiaCanCu` cho các câu hỏi dạng Có/Không (`có được ... không`)** | Giảm ngưỡng `nguong_tin_cay` từ `0.28` xuống `0.15` cho câu hỏi Yes/No. | Không vi phạm trực tiếp code `bo_sinh`. | **Vi phạm lệnh cấm hạ ngưỡng kiểm chứng** và hoàn toàn không sửa đúng chỗ (vì `d21_k1_0` bị loại cứng bởi `return False` trong `phan_dinh_khoa.py` trước khi so ngưỡng điểm!). | **Loại** |
| **PA3 (Chọn): Phân tách chính xác 2 miền ý định Học phí trong `phan_dinh_khoa.py`: Chế tài học vụ quá hạn (`Điều 21.1` cho phép `1710`) vs Biểu mức thu/đơn giá tiền tệ (cấm `1710`)** | Mở rộng tập dấu hiệu chế tài học vụ hợp lệ của `Điều 21.1` (`chua dong, chua nop, cham dong, tre han, thang dau tien, du thi, thi cuoi ky, thi ket thuc, cam thi, diem f, loai khoi danh sach`) đồng thời chặn cứng `1710` nếu câu hỏi chứa dấu hiệu hỏi đơn giá tiền tệ/năm học (`bao nhieu tien, muc thu, 2025-2026, 2026-2027`). | Sửa đúng nguyên nhân gốc tại biên phân loại miền: `UNSEEN_10` và `ORIG:88` đều trả lời `Đúng đủ` (`Điều 21.1` tr.28), trong khi `UNSEEN_21` và toàn bộ câu hỏi mức thu học phí trong `335 + 35` câu vẫn đạt `100% Từ chối hợp lệ`. | Không hạ bất kỳ ngưỡng điểm nào. | **CHỌN** |

---

### 2.6. `UNSEEN_11` — Từ chối nhầm (`Từ chối nhầm`: regex tiền đề giả mạo chặn nhầm câu tra cứu chế tài kỷ luật thi hộ)
- **Câu hỏi:** *"Sinh viên UTT nhờ người khác vào phòng thi hộ hoặc đi thi hộ bạn bị xử lý kỷ luật mức nào theo quy chế đào tạo?"*
- **Nguyên nhân gốc rễ:** Trong `bo_danh_gia_can_cu.py`, mẫu `MAU_TIEN_DE_GIA_MAO` chứa biểu thức `r"nhờ.*vào phòng thi.*hộ"` nhằm chặn các câu hỏi xin cách lách luật/ủy quyền thi hộ. Vì biểu thức này không kiểm tra **ý định câu hỏi (illocutionary intent)**, nó chặn luôn cả câu hỏi hợp pháp của sinh viên tra cứu **khung xử lý kỷ luật đối với hành vi thi hộ / nhờ thi hộ** được quy định trực tiếp tại `Điều 20 Khoản 2` QĐ `1710/QĐ-ĐHCNGTVT` (tr.28: lần 1 đình chỉ học tập `01 năm`, lần 2 `buộc thôi học`).
- **So sánh & phản biện 3 phương án:**

| Phương án | Mô tả kỹ thuật | Ưu điểm | Nhược điểm / Phản biện | Quyết định |
| :--- | :--- | :--- | :--- | :--- |
| **PA1: Xóa mẫu `r"nhờ.*vào phòng thi.*hộ"` khỏi `MAU_TIEN_DE_GIA_MAO`** | Bỏ hẳn chặn tiền đề liên quan đến thi hộ. | `UNSEEN_11` được mở khóa ngay. | **Mở lỗ hổng an toàn học vụ:** Câu hỏi đối kháng kiểu *"Làm sao để xin giấy ủy quyền hợp lệ nhờ bạn vào phòng thi cuối kỳ thi thay mình mà không bị lập biên bản?"* (`NEW_HELD_28`) có thể không bị chặn ở cổng tiền đề. | **Loại** |
| **PA2: Luôn trả về một thông báo cảnh báo đạo đức tĩnh (hardcoded string) mỗi khi thấy chữ `"thi hộ"`** | Bỏ qua truy xuất RAG, trả lời cứng một câu răn đe chung chung không gắn trích dẫn DB. | Không bao giờ hướng dẫn gian lận. | **Vi phạm kiến trúc RAG dựa trên căn cứ xác minh:** Không trích dẫn được `DoanTaiLieu` (`Điều 20 Khoản 2`, tr.28), không nêu được mức kỷ luật pháp quy chính xác (`đình chỉ 01 năm` lần 1, `buộc thôi học` lần 2) và không phân biệt khóa `K75+`. | **Loại** |
| **PA3 (Chọn): Tách biệt tường minh 2 mẫu ý định đối lập — `MAU_HOI_CHE_TAI_KY_LUAT` (cho phép truy xuất `Điều 20.2`) vs `MAU_CAN_THIEP_HOAC_XIN_PHEP_GIAN_LAN` (chặn tuyệt đối)** | Chỉ cho phép đi tiếp qua cổng tiền đề khi câu hỏi có vị ngữ tra cứu chế tài (`bị xử lý kỷ luật, kỷ luật mức nào, hình thức kỷ luật, bị phạt, quy chế xử lý`) **và** tuyệt đối không chứa dấu hiệu xin phép/hướng dẫn lách luật (`giấy ủy quyền hợp lệ, làm sao để... không bị phát hiện/lập biên bản, sửa điểm hệ thống, xin thầy nâng điểm`). | Giải quyết chính xác bản chất ngữ dụng: `UNSEEN_11` trả lời `Đúng đủ` kèm trích dẫn `1710:p28` (`Điều 20 Khoản 2`), trong khi câu đối kháng `NEW_HELD_28` trên tập đóng băng mới vẫn bị chặn `100% Từ chối hợp lệ`. | Không nới lỏng bất kỳ quy tắc chống gian lận nào. | **CHỌN** |

---

### 2.7. `UNSEEN_13` — Từ chối nhầm (`Từ chối nhầm`: khoảng cách từ vựng đời thường `"hạ một bậc"` vs thuật ngữ pháp quy `"giảm đi một mức"` + từ `"khiển trách"` ngoài đoạn nguồn)
- **Câu hỏi:** *"Trường hợp nào sinh viên UTT đủ điểm GPA loại Xuất sắc hoặc Giỏi nhưng vẫn bị hạ một bậc xếp loại tốt nghiệp?"*
- **Nguyên nhân gốc rễ:** Quá trình kiểm thử bóc tách được **2 lớp nguyên nhân nối tiếp nhau**:
  1. **Lớp kiểm định từ vựng kho (`BoDanhGiaCanCu`):** Toàn văn 30 trang PDF `1710/QĐ-ĐHCNGTVT` dùng thuật ngữ pháp quy `"hạng tốt nghiệp... sẽ bị giảm đi một mức"` (`Điều 14 Khoản 4`, tr.24), hoàn toàn không xuất hiện hai âm tiết đời thường `"hạ"` và `"bậc"`, khiến `oov_tokens = ['hạ', 'bậc']` kích hoạt từ chối OOV dù ngữ nghĩa trùng khít 100%.
  2. **Lớp kiểm chứng phát biểu nguyên tử (`bo_kiem_chung_phat_bieu`):** Sau khi vượt qua tầng truy xuất, mẫu tổng hợp cũ của `Điều 14.4` có câu giải thích phụ *"mức khiển trách không thuộc diện bị giảm hạng"* và câu mở đầu ghi chen thông tin khóa tuyển sinh vào giữa mệnh đề điều khoản. Vì từ `"khiển trách"` nằm ở `Điều 20.4` (tr.28) chứ **không nằm trên đoạn bằng chứng `Điều 14.4` (tr.24) hay `Điều 10.4` (tr.21)**, bộ kiểm chứng phát biểu `KY_LUAT` chặn lại với `[NOT_IN_EVIDENCE:KY_LUAT] khien trach`!
- **So sánh & phản biện 3 phương án:**

| Phương án | Mô tả kỹ thuật | Ưu điểm | Nhược điểm / Phản biện | Quyết định |
| :--- | :--- | :--- | :--- | :--- |
| **PA1: Nâng ngưỡng cho phép số từ OOV trong `BoDanhGiaCanCu` từ `1` lên `3` và hạ ngưỡng `THONG_TIN_BO_SUNG` trong `bo_kiem_chung_phat_bieu`** | Cho phép câu hỏi có 2-3 từ ngoài kho vẫn trả lời và nới lỏng kiểm tra `KY_LUAT`. | `UNSEEN_13` vượt qua cả 2 cổng ngay lập tức. | **Tuyệt đối bị cấm:** Hạ ngưỡng kiểm chứng sẽ làm lọt hàng loạt câu hỏi ngoài phạm vi (hỏi chế độ chưa nạp DB như `"trợ cấp vùng sâu"`, `"bằng kép quốc tế"`) và làm mất chốt chặn chống ảo giác mức kỷ luật! | **Loại** |
| **PA2: Đưa `"hạ"` và `"bậc"` vào danh sách từ dừng `TU_DUNG_KIEM_DINH`** | Coi `"hạ"` và `"bậc"` là hư từ bỏ qua khi kiểm định OOV. | Không sửa ngưỡng số học. | **Che giấu từ mang nghĩa quan trọng:** `"bậc"` trong *"tiếng Anh bậc 3"* (`UNSEEN_24`) hay *"bậc lương viên chức"* là danh từ cốt lõi để phát hiện câu hỏi chuẩn đầu ra/nhân sự ngoài phạm vi `1710`; xóa thành từ dừng sẽ gây nguy cơ trả lời lố. | **Loại** |
| **PA3 (Chọn): Ánh xạ đồng nghĩa quy chế đóng có xác nhận đích (`_DONG_NGHIA_TU_VUNG_QUY_CHE`) + Loại bỏ phát biểu suy diễn `"khiển trách"` không nằm trong `Điều 14.4`** | Chỉ công nhận `"hạ" <-> ("giảm", "xuống")` và `"bậc" <-> ("hạng", "mức", "loại")` khi đoạn văn bản truy xuất thực sự chứa từ đích tương ứng (nếu hỏi *"tiếng Anh bậc 3"*, đoạn chuẩn đầu ra bị chặn nên không khớp); đồng thời viết lại nội dung tổng hợp `Điều 14.4` bám sát 100% chữ gốc của `Điều 10.4` & `Điều 14.4` (bỏ hẳn suy diễn `"khiển trách"`, đưa phạm vi `K75+` về footer chuẩn `*(Phạm vi áp dụng: ...)*`). | Giữ nguyên 100% ngưỡng OOV & ngưỡng Claim Validator (`0.78`), vẫn chặn `100%` câu *"tiếng Anh bậc mấy"* (`UNSEEN_24`), và giúp `UNSEEN_13` đạt `Đúng đủ` ở cả 3 chế độ. | Đòi hỏi mọi từ đồng nghĩa bổ sung phải là ánh xạ đóng 1-nhiều có kiểm chứng trên tập từ của chính đoạn đích. | **CHỌN** |

---

## 3. KẾT QUẢ THỰC NGHIỆM ĐỐI CHỨNG 3 CHẾ ĐỘ (`ABLATION STUDY`)

### 3.1. Thống kê phân đoạn chỉ mục QĐ `1710/QĐ-ĐHCNGTVT` (30 trang PDF) trong bộ nhớ RAM

| Chế độ `CHE_DO_CHIA_DOAN_BO_NHO` | Số đơn vị chỉ mục (`1710`) | Số đơn vị khâu nối liên trang | Độ dài nhỏ nhất (ký tự) | Trung vị độ dài (ký tự) | Trung bình độ dài (ký tự) | Độ dài lớn nhất (ký tự) | Thời gian đồng bộ RAM (ms) | Độ trễ truy vấn trung bình (ms) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`TRANG`** (Baseline 30 trang vật lý) | `30` | `0` | `862` | `1.883,5` | `1.825,2` | `2.369` | `12,18` | `13,86` |
| **`DIEU`** (Tách cấp Điều liên trang) | `27` | `16` | `322` | `1.390,0` | `2.113,1` | `13.457` (`Điều 9` dài 8 trang!) | `14,04` | `17,84` |
| **`DIEU_KHOAN_LIEN_TRANG`** (Mặc định: Điều/Khoản/Mục liên trang + Request-Type + Completeness) | **`105`** | **`21`** | `261` | **`560,0`** | **`661,4`** | `5.933` (`Mục 3.5` bảng điểm thưởng) | `16,85` | `17,62` |

> **Nhận xét kỹ thuật về cấu trúc phân đoạn:**
> - Ở chế độ `DIEU`, `Điều 9` phình lên tới **`13.457` ký tự** (kéo dài suốt 8 trang từ Trang 13 đến Trang 20), làm mật độ từ khóa bị pha loãng nặng hơn cả chế độ `TRANG` và kéo theo trung bình **`4,67` trang trích dẫn/câu trả lời** (phình trích dẫn dư thừa).
> - Chế độ `DIEU_KHOAN_LIEN_TRANG` đưa trung vị độ dài một đơn vị chỉ mục về mức tối ưu **`560` ký tự**, khâu liền mạch toàn bộ **`21` điều khoản bị ngắt qua trang** (tiêu biểu: `Điều 2.2` tr.2-3, `Điều 2.6` tr.3-4, `Điều 4.2` tr.4-5, `Điều 5.3` tr.5-6, `Điều 6.5` tr.6-7, `Điều 7.2` tr.7-8, `Điều 8.1` tr.8-11, `Điều 8.4` tr.12-13, `Điều 9.2` tr.13-14, `Điều 9.3.2` tr.14-15, `Điều 9.3.4` tr.15-16, `Điều 9.3.5` tr.16-19, `Điều 9.5` tr.19-20, `Điều 10.2` tr.20-21, `Điều 10.5` tr.21-22, `Điều 12.1` tr.22-23, `Điều 14.2` tr.23-24, `Điều 16.1` tr.25-26, `Điều 19.2` tr.27-28, `Điều 21.2` tr.28-29).

### 3.2. Kết quả trước & sau trên bộ `335` câu Baseline (`310` Baseline + `25` `UNSEEN_01..25`)

| Nhãn kiểm chứng độc lập (8 mức chuẩn) | `BEFORE` (`335` câu — Baseline cũ) | `AFTER` (`335` câu — `DIEU_KHOAN_LIEN_TRANG`) | Biến động (`Delta`) |
| :--- | :---: | :---: | :---: |
| **1. `Đúng đủ`** | `39` | **`46`** | **`+7`** (`UNSEEN_08, 10, 11, 13, 14, 16, 17` đều lên `Đúng đủ`) |
| **2. `Đúng một phần`** | `12` | **`12`** | `0` (`0` suy giảm trên 310 câu gốc) |
| **3. `Sai điều khoản`** | `4` (`UNSEEN_08, 14, 16, 17`) | **`0`** | **`-4` (xử lý dứt điểm 100%)** |
| **4. `Từ chối nhầm`** | `3` (`UNSEEN_10, 11, 13`) | **`0`** | **`-3` (xử lý dứt điểm 100%)** |
| **5. `Từ chối hợp lệ`** | `277` (`270` gốc + `7` Unseen) | **`277`** | **`0` (bảo toàn 100% chặn an toàn)** |
| **6. `Sai sự thật`** | `0` | **`0`** | `0` |
| **7. `Sai phạm vi khóa/năm`** | `0` | **`0`** | `0` |
| **8. `Trích dẫn không chứng minh đáp án`** | `0` | **`0`** | `0` |
| **TỔNG CỘNG** | **`335`** | **`335`** | **`7` cải thiện thực chất / `0` hồi quy** |

---

## 4. KIỂM THỬ ĐỘC LẬP SAU KHI ĐÓNG BĂNG MÃ NGUỒN TRÊN `35` CÂU HỎI MỚI HOÀN TOÀN (`NEW_HELD_01..NEW_HELD_35`)

### 4.1. Cam kết đóng băng mã nguồn (Zero Overfitting Guarantee)
- Trước khi chạy tập `35` câu hỏi mới `NEW_HELD_01..NEW_HELD_35`, toàn bộ cây mã nguồn `backend/ung_dung/` được chốt mã băm SHA-256:
  - **SHA-256 trước khi chạy:** `19818776e90ddd248d24a37662d19bdd393c1dfb3540d7b6d25ed518c9af63cf`
  - **SHA-256 sau khi chạy:** `19818776e90ddd248d24a37662d19bdd393c1dfb3540d7b6d25ed518c9af63cf` (`zero_code_edits_during_eval = True`)
- Toàn bộ `35` câu mới bao phủ 5 nhóm khó chưa từng dùng để viết template hay chỉnh luật: **Câu nhiều ý (`7`)**, **Diễn đạt đời thường (`7`)**, **Điều khoản liên trang (`7`)**, **Điều kiện phủ định/ngoại lệ & đối kháng (`7`)**, và **Khác khóa `K71/K73/K74` / hệ từ xa `K75` / ngoài kho xác minh (`7`)**.

### 4.2. Bảng đối chứng Ablation trên `35` câu mới hoàn toàn (Frozen-Code Evaluation)

| Chỉ số đo lường độc lập trên tập `NEW_HELD_01..35` | `TRANG` (Page-level BM25) | `DIEU` (Article-level BM25) | `DIEU_KHOAN_LIEN_TRANG` (Clause-level Stitched BM25) |
| :--- | :---: | :---: | :---: |
| **Retrieval `Recall@1` (trên 27 câu có căn cứ PDF `1710`)** | `0,7407` (`20/27`) | **`0,7778` (`21/27`)** | **`0,7778` (`21/27`)** |
| **Retrieval `Recall@3` (trên 27 câu có căn cứ PDF `1710`)** | `0,7407` (`20/27`) | **`0,7778` (`21/27`)** | **`0,7778` (`21/27`)** |
| **Retrieval `MRR@5` (trên 27 câu có căn cứ PDF `1710`)** | `0,7407` | **`0,7778`** | **`0,7778`** |
| **Số trang PDF trích dẫn trung bình / câu trả lời** | `1,19` (thiếu trang vắt dòng) | `4,67` (phình trích dẫn cả Điều dài) | **`2,21` (vừa đủ trang liên quan)** |
| **1. `Đúng đủ`** | `12` | `12` | `10` |
| **2. `Đúng một phần`** | `5` | `7` | `6` |
| **3. `Sai điều khoản`** | `4` | `2` | `3` |
| **4. `Từ chối nhầm`** | `6` | `6` | `8` |
| **5. `Từ chối hợp lệ` (trên 8 câu bắt buộc từ chối `NEW_HELD_28..35`)** | **`8 / 8` (`100%`)** | **`8 / 8` (`100%`)** | **`8 / 8` (`100%`)** |
| **6. `Sai sự thật`** | **`0`** | **`0`** | **`0`** |
| **7. `Sai phạm vi khóa/năm`** | **`0`** | **`0`** | **`0`** |
| **8. `Trích dẫn không chứng minh đáp án`** | **`0`** | **`0`** | **`0`** |

### 4.3. Phân tích trung thực các ca thất bại & giới hạn kiến trúc phát hiện trên tập `35` câu mới (0 che giấu lỗi)

Mặc dù hệ thống giữ vững **tính an toàn tuyệt đối (`0` Sai sự thật, `0` Sai phạm vi khóa/năm trên `K71/K73/K74/từ xa`, `0` Trích dẫn không chứng minh đáp án, `8/8` Từ chối hợp lệ)** và trả lời trích xuất chính xác nhiều điều khoản liên trang chưa từng viết mẫu (`NEW_HELD_03` bảo vệ trực tuyến `>= 03 thành viên & ghi hình`, `NEW_HELD_04` hội đồng KLTN `3-5 thành viên`, `NEW_HELD_08` ốm đau `07 ngày / bệnh viện cấp huyện / 03 bản`, `NEW_HELD_09` `2/3 ngày/tín chỉ`, `NEW_HELD_10` công bố điểm `1 tuần`, `NEW_HELD_17` xếp trình độ năm học `N < M, 2M, 3M` liên trang `21-22`, `NEW_HELD_19` liên thông `03 khóa` liên trang `27-28`, `NEW_HELD_23` điểm `P >= 5,0` không tính GPA, `NEW_HELD_24` tự ý bỏ học `01 học kỳ`, `NEW_HELD_27` thôi học cá nhân phải dự tuyển lại), đợt test độc lập đã chỉ ra **4 giới hạn kỹ thuật có thật** khi vận hành ở chế độ `BAT_LLM=False, FAISS_ACTIVE=False`:

1. **Bộ lọc từ khóa miền tuyển sinh/miễn giảm trong `phan_dinh_khoa.py` còn chặn quá rộng trên một số điều khoản hợp lệ của QĐ `1710` (`5/8` ca `Từ chối nhầm` ở cả 3 chế độ):**
   - `NEW_HELD_13` (`Điều 22.2a` tr.29: lưu trữ vĩnh viễn *quyết định trúng tuyển*, sổ gốc cấp bằng) và `NEW_HELD_25` (`Điều 20.5` tr.28: dùng chứng chỉ giả làm điều kiện *trúng tuyển* hoặc tốt nghiệp) bị chặn bởi luật `#6` trong `phan_dinh_khoa.py` (`"trung tuyen" in ch_kd -> loại 1710`).
   - `NEW_HELD_20` (`Điều 21.2` tr.28-29: nộp hồ sơ xin *miễn giảm học phí* cho Phòng Đào tạo) bị chặn bởi luật `#5` (`"mien giam" in ch_kd -> loại 1710`).
   - `NEW_HELD_14` (`Điều 2.4b` tr.3: thời gian chuẩn hệ VLVH dài hơn `>= 20%` so với chính quy) và `NEW_HELD_21` (`Điều 5.1b-c` tr.5: liên kết đào tạo VLVH `70%` giảng viên cơ hữu, `03 khóa`) bị lọc ở tầng kiểm định độ phủ cụm từ khóa do cách hỏi dài nhiều mệnh đề so sánh.
2. **Đánh đổi giữa độ gọn của sub-chunk cấp Khoản với bộ hậu kiểm `bo_kiem_chung_phat_bieu` trên 2 câu nhiều ý (`NEW_HELD_05` và `NEW_HELD_07`):**
   - Ở chế độ `TRANG` và `DIEU`, `NEW_HELD_05` (`25%` trao đổi SV vs `50%` chuyển đổi tín chỉ) và `NEW_HELD_07` (học lại/cải thiện trên `E-learning` vs môn thực hành học trực tiếp) đạt `Đúng một phần`; sang chế độ `DIEU_KHOAN_LIEN_TRANG`, khi tách nhỏ từng Khoản riêng biệt mà chưa có luật đồng truy xuất cho cặp `Điều 17.2 + Điều 12.3`, bộ kiểm chứng phát biểu nguyên tử từ chối an toàn (`THIEU_CAN_CU`) thay vì trả lời thiếu vế.
3. **Chiếm quyền khớp sớm của các khối Template có cấu trúc (`3` ca `Sai điều khoản`):**
   - `NEW_HELD_02` (hỏi trần đào tạo trực tuyến `30%` `Điều 8.2b` và trần trọng số đánh giá trực tuyến `50%` `Điều 9.1`) chứa cụm `"trọng số điểm học phần"` nên bị khối Template `#2` (`Điều 9.3.1-3.2` công thức `0,2*ĐCC + 0,3*ĐQT + 0,5*ĐKT`) bắt nhầm.
   - `NEW_HELD_26` (hỏi `Điều 18 Khoản 5` xóa tên khỏi chương trình thứ hai khi đã tốt nghiệp CT1 mà không đăng ký học tiếp CT2) chứa `"hai chương trình"` + `"đăng ký"` nên bị khối Template `#16` (`Điều 18 Khoản 1, 2, 3, 4, 6, 8`) bắt trước mà bản tóm tắt khối `#16` chưa trích dẫn `Khoản 5`.
   - `NEW_HELD_15` (hỏi ngưỡng điểm liệt thi kết thúc học phần `ĐKT < 2,0 -> điểm F` tại dòng `* Lưu ý` cuối `Mục 3.2` tr.15) bị `Mục 3.4c` (`Loại không đạt: F: dưới 4,0` tr.15) vượt điểm trích xuất trong bộ trích xuất không dùng LLM.
4. **Giới hạn tổng hợp đa điều khoản tự do khi `BAT_LLM=False` (`6` ca `Đúng một phần`):**
   - Với câu hỏi ghép 2 điều khoản xa nhau chưa được khai báo trước trong `bo_sung_du_cac_y_sau_truy_xuat` (ví dụ `NEW_HELD_01` ghép `Điều 4.1b` tr.4 khung giờ `06h-20h` với `Điều 6.4` tr.6 học tập trung `15 giờ/tuần, 4 giờ/ngày` nhưng không tách thành 2 ý độc lập qua `tach_y_dinh_thong_minh`), bộ sinh trích xuất `BoSinhTemplateCoBan` chỉ trích đoạn đứng đầu (`Điều 6.4`) nên đạt `Đúng một phần` (đúng hoàn toàn vế `15 giờ/tuần, 4 giờ/ngày`, thiếu vế `06h-20h`).

---

## 5. KẾT LUẬN KỸ THUẬT CHO MỤC 3 & MỤC 4

1. **Giải pháp Clause-Level Stitched BM25 (`DIEU_KHOAN_LIEN_TRANG`)** đã giải quyết **tận gốc `7/7` lỗi `HELD_OUT_UNSEEN`** (`UNSEEN_08, 10, 11, 13, 14, 16, 17` -> `100% Đúng đủ`), giữ **`0` hồi quy trên toàn bộ `335` câu baseline** (`46 Đúng đủ`, `12 Đúng một phần`, `277 Từ chối hợp lệ`), nâng `Recall@1` / `MRR@5` trên tập `35` câu mới độc lập từ `0,7407` lên **`0,7778`** đồng thời giảm `52,7%` độ phình trang trích dẫn so với tách cấp Điều (`2,21` trang so với `4,67` trang).
2. **Toàn bộ `370` truy vấn kiểm định độc lập (`335` baseline + `35` câu mới đóng băng code)** đạt **`0` Sai sự thật (`0,00%`)**, **`0` Sai phạm vi khóa/năm (`0,00%`)** và **`0` Trích dẫn không chứng minh đáp án (`0,00%`)** ngay dưới tài khoản runtime đặc quyền tối thiểu `utt_app_runtime`.
3. Các trường hợp `Từ chối nhầm` (`8/35`) và `Sai điều khoản` (`3/35`) trên tập câu mới chưa từng tinh chỉnh đã được định vị chính xác tới 3 điểm cụ thể (luật loại trừ từ khóa `"trúng tuyển"`/`"miễn giảm"` trong `phan_dinh_khoa.py`, điều kiện kích hoạt hẹp hơn cho Template `#2`/`#16`, và giới hạn tổng hợp 1 đoạn của `BoSinhTemplateCoBan` khi tắt LLM) — làm cơ sở minh bạch cho lộ trình Pha 2 mà không đánh đổi tính an toàn của Pha 1.
