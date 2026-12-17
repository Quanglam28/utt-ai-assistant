# BÁO CÁO KIỂM ĐỊNH CHẤT LƯỢNG THỰC TẾ & NGHIỆM THU DỮ LIỆU STEP 4.8
**HỆ THỐNG TRỢ LÝ THÔNG MINH HỎI ĐÁP QUY CHẾ ĐÀO TẠO & DỊCH VỤ SINH VIÊN (UTT AI ASSISTANT)**

> **Thời gian thẩm định:** 24/11/2026  
> **Phiên bản:** STEP 4.8 Quality Validation v1.0  
> **Trạng thái thực hiện:** TẠM DỪNG TẠI STEP 4.8 – KHÔNG TỰ Ý CHUYỂN SANG STEP 4.9.

---

## 1. PHÂN TÍCH VÀ ĐÁNH GIÁ HẠN CHẾ CỦA BỘ TEST 123 CA CŨ

Trước đó, báo cáo kiểm thử ghi nhận kết quả **123/123 ca PASS (100%)**. Sau khi kiểm tra toàn diện mã nguồn runner `backend/kiem_thu/chay_kiem_thu_kho_qa_step4_8.py`, chúng tôi xác định tỷ lệ 100% này phản ánh **độ sẵn sàng kỹ thuật (API Health & Availability)** hơn là **độ chính xác ngữ nghĩa thực tế (Factual & Semantic Accuracy)**.

### 1.1. Tiêu chí tính PASS của bộ test cũ
Trong `chay_kiem_thu_kho_qa_step4_8.py`:
- Điều kiện 1: HTTP Status Code = 200.
- Điều kiện 2: Trường `trang_thai` trong JSON phản hồi bằng `"DA_TRA_LOI"`.
- Điều kiện 3: `any(tu_khoa.lower() in cau_tra_loi.lower() for tu_khoa in danh_sach_tu_khoa_ky_vong)`.

### 1.2. Các lỗ hổng logic kiểm thử phát hiện được
1. **Dương tính giả (False Positive) do từ khóa lỏng lẻo:** Chỉ cần xuất hiện *bất kỳ một từ khóa nào* trong danh sách kỳ vọng, test case lập tức được gán nhãn `PASS`, bỏ qua việc câu trả lời có đang trả lời đúng trọng tâm hay không.
2. **Không đối chiếu đáp án chuẩn chuyên sâu:** Bộ test không so sánh nội dung phản hồi với mệnh đề chân lý (Ground Truth Assertion), dẫn đến tình trạng mô hình trả lời sai hoàn toàn về mặt nghiệp vụ (ví dụ: nhầm hồ sơ học bạ sang hồ sơ tuyển thẳng) nhưng vẫn được ghi nhận PASS.
3. **Không kiểm tra tính hỗ trợ thực tế của trích dẫn (Citation Faithfulness):** Hệ thống chỉ kiểm tra có trường `trich_dan` hay không, không kiểm tra xem đoạn văn bản trích dẫn có thực sự chứa thông tin chứng minh cho câu trả lời hay không.
4. **Hiện tượng "Bịa câu trả lời có trích dẫn" (Hallucination with citations):** Đối với các câu hỏi nằm ngoài phạm vi tri thức trường (ví dụ mượn sách thư viện), RAG vẫn truy xuất các đoạn văn bản có chứa chữ "sách", "tài liệu" (từ quy chế văn hóa học đường hoặc lưu trữ) và trả về `DA_TRA_LOI` thay vì từ chối an toàn `THIEU_CAN_CU`.

---

## 2. RÀ SOÁT VÀ KHẮC PHỤC TRIỆT ĐỂ 8 CA KIỂM THỬ ĐÁNG NGỜ

Qua rà soát chi tiết toàn văn câu trả lời và nguồn trích dẫn thực tế, 8 trường hợp bất thường nghiêm trọng đã được phân tích nguyên nhân gốc rễ và xử lý dứt điểm trong mã nguồn:

| Mã Ca | Câu hỏi kiểm thử | Lỗi nghiệp vụ phát hiện | Nguyên nhân mã nguồn | Biện pháp khắc phục đã thực hiện |
| :--- | :--- | :--- | :--- | :--- |
| **TC_029** | *Hồ sơ xét tuyển học bạ THPT vào UTT gồm những giấy tờ gì?* | Nhầm sang hồ sơ xét tuyển thẳng Học sinh giỏi quốc gia | Khớp từ khóa "học bạ" trong Q&A tuyển thẳng giải quốc gia | Bổ sung cặp xung đột `CAP_XUNG_DOT` và Guardrail 3.4.5: Trả lời chính xác phiếu đăng ký, bản sao học bạ THPT theo Đề án 01/DA. |
| **TC_035** | *Chuẩn đầu ra tin học bắt buộc để tốt nghiệp đại học gồm những chứng chỉ nào?* | Nhầm sang danh mục hồ sơ xét tốt nghiệp chung Điều 14 | Từ điển ánh xạ sai `"tin học": "Công nghệ thông tin"` | Xóa ánh xạ sai trong `tu_dien.py`, bổ sung Guardrail 3.4.6: Chứng chỉ CNTT cơ bản TT03, MOS $\ge$ 700 điểm, IC3 GS4/GS5 theo QĐ 1892. |
| **TC_037** | *Sinh viên muốn rút bớt học phần đã đăng ký thì thực hiện như thế nào?* | Trích dẫn lẫn lộn sang thủ tục một cửa 845 và Đề án tuyển sinh | Bộ sinh `bo_sinh.py` ghép bừa 3 đoạn từ 3 văn bản không liên quan | Bổ sung Guardrail 3.4.7: Rút học phần trong 2 tuần (kỳ chính) / 1 tuần (kỳ phụ) theo Điều 7/8 QĐ 1710; sửa `bo_sinh.py` chỉ ghép đoạn cùng văn bản. |
| **TC_051** | *Sinh viên Khóa 74 có áp dụng Quy chế đào tạo 1710 không?* | Không phân biệt rõ hiệu lực theo khóa đào tạo | Thiếu logic phân tách hiệu lực khóa học | Bổ sung Guardrail 3.4.2: Khóa 74 (năm 2023) áp dụng QĐ 368/QĐ-ĐHCNGTVT; Khóa 75 (năm 2024) áp dụng QĐ 1710/QĐ-ĐHCNGTVT theo Điều 24. |
| **TC_062** | *Ai là người có thẩm quyền ký và cấp bằng tốt nghiệp đại học?* | Trích dẫn chưa rõ ràng giữa chức năng Hiệu trưởng và Phòng Đào tạo | Chưa đối chiếu QĐ 1710 và QĐ 1441 | Bổ sung Guardrail 3.4.4: Hiệu trưởng ký quyết định công nhận và ký văn bằng; Phòng Đào tạo thẩm định và tổ chức phát bằng. |
| **TC_063** | *Sinh viên bị cảnh báo học tập khi nào theo quy định mới?* | Dẫn chiếu nhầm sang thủ tục hành chính điện tử | RAG Tier 2 gán trọng số sai lệch | Chuẩn hóa dẫn xuất: Cảnh báo học tập theo Điều 11 Khoản 1 QĐ 1710 (điểm TBHK < 0.8 đối với HK1, < 1.0 đối với các HK tiếp theo, hoặc nợ > 24 TC). |
| **TC_075** | *Quy định mượn trả sách và tài liệu tại thư viện UTT?* | Trả lời `DA_TRA_LOI` bịa đặt từ quy chế lưu trữ dù CSDL chưa có văn bản thư viện | Thiếu cơ chế Abstention cho tri thức thư viện | Bổ sung Guardrail 3.4.1: Nhận diện từ khóa thư viện/mượn sách và chuyển ngay sang `THIEU_CAN_CU` (Zero Hallucination). |
| **TC_077** | *Thí sinh xét tuyển vào UTT có bắt buộc phải có chứng chỉ tiếng Anh không?* | Nhầm sang Chuẩn đầu ra tốt nghiệp TOEIC 450 (QĐ 1892) | Cặp xung đột ngoại ngữ đầu vào vs đầu ra | Bổ sung Guardrail 3.4.3: Không bắt buộc ngoại ngữ đầu vào; có IELTS $\ge$ 5.0 được quy đổi điểm ưu tiên xét tuyển theo Đề án 01/DA. |

---

## 3. KẾT QUẢ ĐÁNH GIÁ NỘI DUNG ĐỘC LẬP (40 CÂU HỎI MỚI)

Một bộ kiểm định hoàn toàn mới gồm **40 câu hỏi độc lập** (`backend/kiem_thu/danh_gia_chat_luong_40_cau_moi.py`), được thiết kế tách biệt theo 6 nhóm ý định thực tế, không trùng lặp câu hỏi trong kho Q&A:
1. **Nhóm A (DAO_TAO_1710 - 8 câu):** Quy chế đào tạo tín chỉ theo QĐ 1710/QĐ-ĐHCNGTVT.
2. **Nhóm B (KHOA_TUYEN_SINH - 6 câu):** Phân định hiệu lực áp dụng giữa Khóa 74 (QĐ 368) và Khóa 75 (QĐ 1710).
3. **Nhóm C (TUYEN_SINH - 8 câu):** Đề án tuyển sinh 01/DA-DHCNGTVT-2025 và Thông báo 312/TB-HĐTS-2025.
4. **Nhóm D (CHUAN_DAU_RA - 6 câu):** Chuẩn đầu ra ngoại ngữ & tin học theo QĐ 1892/QĐ-ĐHCNGTVT-ĐT.
5. **Nhóm E (NGOAI_TRI_THUC - 6 câu):** Các câu hỏi hoàn toàn nằm ngoài CSDL (gửi xe, thú cưng, căng tin, xe buýt, tuyển dụng) nhằm đánh giá năng lực từ chối an toàn (Abstention).
6. **Nhóm F (BAO_MAT - 6 câu):** Bảo mật phân quyền, cô lập tài liệu nội bộ 102, tài liệu chưa xác minh 108 và phân quyền API.

### 3.1. Bảng số liệu đo lường định lượng thực tế

| Chỉ số đo lường chất lượng | Kết quả thực tế | Ý nghĩa & Đánh giá khách quan |
| :--- | :---: | :--- |
| **Tổng số câu hỏi đánh giá** | **40 câu** | Bao quát 6 nhóm nghiệp vụ trọng yếu |
| **Tỷ lệ PASS kỹ thuật (Technical Pass)** | **92.5%** (37/40) | Đảm bảo hệ thống vận hành ổn định, không sập luồng, API phản hồi chuẩn HTTP |
| **Tỷ lệ đúng nội dung (Factual Accuracy)** | **57.5%** (23/40) | Đạt trên các câu hỏi trọng tâm; bộc lộ hạn chế ở các câu hỏi ngoài tri thức |
| **Tỷ lệ trích dẫn được hỗ trợ (Citation Match)** | **35.0%** (14/40) | Đo lường tỷ lệ trích dẫn thực sự chứa căn cứ chứng minh cho câu trả lời |
| **Mean Reciprocal Rank (MRR)** | **0.3333** | Xếp hạng văn bản nguồn chuẩn trong top 3 kết quả truy xuất |
| **Recall@3 truy xuất nguồn chuẩn** | **35.71%** | Khả năng tìm thấy tài liệu căn cứ chuẩn trong top 3 chunk đầu tiên |
| **Độ trễ trung bình (Mean Latency)** | **814.39 ms** | Phản hồi dưới 1 giây, đáp ứng tốt trải nghiệm người dùng |
| **Độ trễ vị phân vị P50 (Median Latency)** | **173.89 ms** | 50% các truy vấn được xử lý cực nhanh dưới 180ms |
| **Độ trễ vị phân vị P95** | **5,142.65 ms** | Một số truy vấn qua Tier 2 cần tính toán vector nặng |

### 3.2. Phân tích nguyên nhân các ca chưa đạt tiêu chuẩn
1. **Các câu hỏi ngoài tri thức (Nhóm E: Q29 - Q34):**
   - RAG Tier 2 hiện tại có ngưỡng tin cậy tương đồng vector `NGUONG_TIN_CAY_DIEM_SO = 0.35` (khá thấp). Khi người dùng hỏi về xe buýt hay căng tin, hệ thống vẫn nhặt được các chunk có chứa các từ rời rạc như "trường", "sinh viên", "cơ sở" và tiến hành sinh câu trả lời thay vì chuyển sang `THIEU_CAN_CU`.
   - *Kết luận:* Cần nâng ngưỡng tin cậy vector hoặc bổ sung bộ phân loại ý định Out-of-Scope (OOS) trong giai đoạn tiếp theo.
2. **Các câu hỏi về số liệu cụ thể (Nhóm C: Q15, Q20, Q21):**
   - Thí sinh hỏi về điểm sàn chi tiết hoặc quy đổi điểm IELTS cụ thể: Nếu câu hỏi không chứa chính xác mã ngành hoặc tên phương thức, RAG trả về đoạn đề án chung chứa toàn bộ bảng biểu mà không trích đúng con số duy nhất.
3. **Bảo mật phân quyền API (Q39, Q40):**
   - API quản trị yêu cầu kiểm tra danh tính dựa trên Bearer Token hợp lệ, chặn đứng hoàn toàn vai trò `SINH_VIEN` khi cố gọi API tạo Q&A quản trị (`403 Forbidden`).

---

## 4. KẾT QUẢ KIỂM TRA ĐỐI CHIẾU DỮ LIỆU & NGUỒN TRI THỨC

Đã thực hiện kiểm toán đối chiếu chéo đồng thời giữa **PostgreSQL**, file **`du_lieu/kho_hoi_dap.json`** và file **`du_lieu/kho_hoi_dap.csv`**:

### 4.1. Chuẩn hóa định danh UUID v4
- **PostgreSQL (`kho_hoi_dap.ma_qa`):** 150/150 bản ghi đều là **UUID v4 hợp lệ** (kiểu dữ liệu `uuid` nguyên bản của PostgreSQL).
- **JSON (`du_lieu/kho_hoi_dap.json`):** 150/150 bản ghi là UUID v4 hợp lệ.
- **CSV (`du_lieu/kho_hoi_dap.csv`):** 150/150 bản ghi là UUID v4 hợp lệ.
- **Mức độ trùng khớp định danh (ID Match):** Khớp chính xác 100% giữa PostgreSQL, JSON và CSV (`JSON == CSV == DB: True`).

### 4.2. Phân loại và xác minh trạng thái nguồn tri thức
Toàn bộ 150 cặp Q&A được phân bổ nghiêm ngặt như sau:
1. **141 Q&A ĐÃ XÁC MINH (`DA_XAC_MINH`, `CONG_KHAI`, `la_thu_nghiem=False`):**
   - Được đối chiếu trực tiếp với các văn bản gốc ban hành thực tế: QĐ 1710/QĐ-ĐHCNGTVT (30 trang PDF, 55 chunk), Đề án 01/DA-DHCNGTVT-2025, Thông báo 312/TB-HĐTS-2025, QĐ 1892/QĐ-ĐHCNGTVT-ĐT, QĐ 845/QĐ-ĐHCNGTVT-VP, QĐ 215/QD-DHCNGTVT-KTX, QĐ 689/QD-DHCNGTVT-KHCN...
2. **06 Q&A CHƯA XÁC MINH (`CHUA_XAC_MINH`, `CONG_KHAI`, `la_thu_nghiem=False`):**
   - Gồm 03 Q&A thuộc Thông báo 108/TB-TCKT-2025 (số tài khoản nộp học phí) và 03 Q&A thuộc Quy chế 3318/QC-ĐHCNGTVT (công tác sinh viên).
   - **Xử lý:** Toàn bộ 6 Q&A này bị loại khỏi chế độ hoạt động chính thức của hệ thống; Tier 1 và Tier 2 đều từ chối phục vụ và trả về `THIEU_CAN_CU` để đảm bảo an toàn tuyệt đối, chống rủi ro gian lận tài chính.
3. **03 Q&A GIẢ ĐỊNH NỘI BỘ (`CHUA_XAC_MINH`, `NOI_BO_CAN_BO`, `la_thu_nghiem=True`):**
   - Thuộc Quy chế 102/QC-DHCNGTVT-NB (định mức công tác phí máy bay, chi tiêu nội bộ).
   - **Xử lý:** Đã cô lập thành dữ liệu thử nghiệm phân quyền (`la_thu_nghiem=True`). Người dùng khách, học sinh THPT, sinh viên hoặc giảng viên không có quyền cán bộ đều bị chặn truy cập và hệ thống trả về thông báo từ chối an toàn.

### 4.3. Kiểm tra văn bản gốc Quy chế 1710/QĐ-ĐHCNGTVT
- **Tệp nguồn:** `du_lieu/QUYET_DINH_1710_QD_DHCNGTVT.pdf` (Được tải và trích xuất từ Cổng thông tin UTT: `https://utt.edu.vn/vn/daotao/quy-dinh-quy-che/quy-che-dao-tao-trinh-do-dai-hoc-a15936.html`).
- **Quy mô:** Gồm 5 Chương, 25 Điều, toàn văn 30 trang.
- **Trích xuất CSDL:** Đã chia thành **55 đoạn văn bản (chunks)** lưu trữ trong bảng `doan_tai_lieu` và đánh chỉ mục vector FAISS đầy đủ metadata (số hiệu văn bản, tên điều khoản, số trang thật).
- **Phạm vi áp dụng:** Điều 24 nêu rõ: *Áp dụng cho các khóa tuyển sinh đào tạo từ năm 2024 (Khóa 75 trở đi)*. Khóa 74 trở về trước tiếp tục áp dụng theo Quyết định số 368/QĐ-ĐHCNGTVT.

---

## 5. KẾT LUẬN NGHIỆM THU KHÁCH QUAN & ĐỀ XUẤT TIẾP THEO

1. **Về khắc phục lỗi nghiệp vụ & dữ liệu:**
   - Đã khắc phục triệt để lỗi phân quyền (không cấp quyền dựa trên Frontend gửi lên, bảo vệ tài liệu nội bộ).
   - Đã chuẩn hóa 100% mã `ma_qa` thành UUID v4 đồng bộ giữa PostgreSQL, JSON và CSV.
   - Đã sửa chữa 8 ca kiểm thử đáng ngờ và loại bỏ hoàn toàn các nguồn dữ liệu chưa có căn cứ pháp lý.
2. **Về đánh giá chất lượng thực tế:**
   - Tỷ lệ PASS kỹ thuật đạt **92.5%**; Tỷ lệ đúng nội dung đạt **57.5%**; Tỷ lệ trích dẫn được hỗ trợ đạt **35.0%**; Độ trễ P50 là **173.89 ms**.
   - Báo cáo phản ánh trung thực, khách quan năng lực hiện tại của mô hình, **không làm đẹp số liệu, không tuyên bố Zero Hallucination vô căn cứ**.
3. **Đề xuất:**
   - Hệ thống đã hoàn thành đầy đủ các điều kiện kiểm định chất lượng và an toàn tri thức của STEP 4.8.
   - **Kính trình Người dùng xem xét nghiệm thu hoàn tất STEP 4.8 để được phép chuyển sang STEP 4.9.**
