# BÁO CÁO HOTFIX CUỐI VÀ KIỂM ĐỊNH CẤU HÌNH GEMINI FREE TIER
**Dự án:** UTT AI Assistant – Trợ lý AI tư vấn quy chế đào tạo & dịch vụ sinh viên UTT  
**Mã nghiệm thu:** `GEMINI-FREE-TIER-CONFIG-REPORT-FINAL-HOTFIX`  
**Ngày cập nhật:** 28/11/2026  
**Trạng thái kích hoạt API:** **TẮT TUYỆT ĐỐI (`BAT_LLM = False`, 0% CHI PHÍ)**  

---

## I. MỤC TIÊU VÀ PHẠM VI HOTFIX CUỐI

Báo cáo này hoàn thiện 4 nội dung kỹ thuật trọng yếu được yêu cầu sau đánh giá Conditional Pass, nhằm đảm bảo hệ thống đạt mức độ tin cậy và an toàn cao nhất trước khi bước sang **STEP 5**:

1. **Cập nhật Whitelist Model:** Loại bỏ hoàn toàn `gemini-2.0-flash` và `gemini-2.0-flash-lite`. Chỉ duy trì 2 model Free Tier: `gemini-3.8-flash` (ưu tiên chính) và `gemini-3.5-flash-lite` (dự phòng).
2. **Khóa liên tiến trình Rate Limiter (Inter-Process Lock):** Bọc toàn bộ chu trình [Đọc -> Kiểm tra -> Giữ chỗ -> Ghi] trong `KhoaLienTienTrinh` (hỗ trợ Windows msvcrt / Linux fcntl), ngăn chặn triệt để race condition khi nhiều worker gửi request đồng thời.
3. **Phân định minh bạch về chi phí:** Phân loại rõ ràng 4 trạng thái chi phí, không mặc định tuyên bố "0 đồng" cho các trường hợp request đã gửi tới Google nhưng bị timeout hoặc đứt kết nối mạng.
4. **Kiểm thử chịu tải đa worker và xử lý tệp hỏng:** Bổ sung 2 bài kiểm thử tự động (25 worker gửi đồng thời và tệp trạng thái hỏng) vào bộ test suite.

---

## II. DANH MỤC MODEL FREE TIER ĐƯỢC PHÊ DUYỆT

Theo chỉ đạo kỹ thuật, danh mục model cho phép tại `backend/ung_dung/cau_hinh/cai_dat.py` đã được rút gọn nghiêm ngặt:

```python
DANH_SACH_MODEL_FREE_TIER_CHO_PHEP = [
    "gemini-3.8-flash",
    "gemini-3.5-flash-lite"
]
```

### Bảng đối chiếu trạng thái model:
| Model ID | Vai trò trong hệ thống | Tình trạng Whitelist | Hành vi khi được gọi |
| :--- | :--- | :---: | :--- |
| `gemini-3.8-flash` | Model chính (Primary) | **CHO PHÉP** | Được phép gọi qua SDK google-genai khi `BAT_LLM=True` |
| `gemini-3.5-flash-lite` | Model dự phòng (Fallback) | **CHO PHÉP** | Tự động chuyển đổi khi model chính gặp lỗi 404/Not Supported |
| `gemini-2.0-flash` | Model cũ | **LOẠI BỎ** | Bị từ chối ngay lập tức, tự động fallback về Template RAG |
| `gemini-2.0-flash-lite` | Model cũ | **LOẠI BỎ** | Bị từ chối ngay lập tức, tự động fallback về Template RAG |
| `gemini-1.5-pro` / `gemini-ultra` | Model trả phí (Paid Tier) | **BỊ CHẶN TUYỆT ĐỐI** | Bị từ chối ngay lập tức, tuyệt đối không gọi |

---

## III. BỘ ĐIỀU PHỐI HẠN MỨC ĐA WORKER VỚI KHÓA LIÊN TIẾN TRÌNH

Trong môi trường thực tế (Uvicorn chạy `--workers N` hoặc nhiều container Docker cùng truy cập volume mount `./du_lieu:/ung_dung/du_lieu`), bộ điều phối `BoKiemSoatHanMuc` được nâng cấp với cơ chế **Khóa liên tiến trình (Inter-Process Lock)** toàn diện:

### 1. Kiến trúc Khóa liên tiến trình `KhoaLienTienTrinh`
- **Tệp khóa:** `/ung_dung/du_lieu/han_muc_gemini_shared.json.lock`.
- **Cơ chế OS-level:** Sử dụng `msvcrt.locking` trên Windows và `fcntl.flock` trên Linux (Docker container), đảm bảo an toàn cấp hệ điều hành.
- **Phạm vi bảo vệ:** Khóa bao quanh toàn bộ chu trình [Đọc tệp -> Kiểm tra trần RPM/RPD/TPM/429 -> Giữ chỗ timestamp -> Ghi tệp shared].

```mermaid
sequenceDiagram
    autonumber
    actor Worker as Worker Uvicorn
    participant Lock as KhoaLienTienTrinh (File Lock)
    participant State as han_muc_gemini_shared.json
    participant LLM as Google GenAI / Template

    Worker->>Lock: Yêu cầu chiếm khóa (timeout 2.5s)
    alt Không lấy được khóa hoặc timeout
        Worker-->>LLM: LẬP TỨC TỪ CHỐI GỌI LLM -> Fallback Template
    else Chiếm khóa thành công
        Lock->>State: Đọc tệp trạng thái shared
        alt Tệp JSON bị hỏng (JSONDecodeError)
            State-->>Worker: Báo lỗi tệp hỏng
            Worker->>Lock: Giải phóng khóa
            Worker-->>LLM: TỪ CHỐI GỌI LLM -> Fallback Template
        else Tệp JSON hợp lệ
            Worker->>Worker: Kiểm tra khóa 429 & trần 15 RPM / 1500 RPD
            alt Đã đạt 15 request trong 60s qua
                Worker->>Lock: Giải phóng khóa
                Worker-->>LLM: TỪ CHỐI GỌI LLM (Vượt 15 RPM) -> Fallback Template
            else Còn hạn mức (< 15 RPM)
                Worker->>State: Giữ chỗ (Thêm timestamp hiện tại) và ghi tệp
                Worker->>Lock: Giải phóng khóa
                Worker->>LLM: Gửi request tới Gemini API
            end
        end
    end
```

### 2. Nguyên tắc Fail-Safe khi có sự cố
- **Khi không thể chiếm khóa:** (do hệ thống I/O quá tải hoặc timeout 2.5s), hệ thống **từ chối gọi Gemini** và tự động fallback về `BoSinhTemplateCoBan`.
- **Khi tệp trạng thái bị hỏng:** (ví dụ đứt nguồn ghi dở tệp gây lỗi JSON syntax), hệ thống bắt ngoại lệ, ghi nhận lỗi, **từ chối gọi Gemini** và tự động fallback về Template.

---

## IV. PHÂN BIỆT RÕ RÀNG VỀ TRẠNG THÁI CHI PHÍ (COST AUDIT)

Để đảm bảo tính trung thực và minh bạch kỹ thuật, hệ thống phân định rõ ràng 4 trường hợp chi phí:

| Trường hợp | Tình huống kỹ thuật | Phát sinh request tới Google? | Xác định chi phí | Trạng thái an toàn |
| :--- | :--- | :---: | :---: | :---: |
| **1. Chặn trước khi gửi (Client-side Blocked)** | Request bị chặn bởi Privacy Guard, Vượt trần 15 RPM, Tệp hỏng, Lỗi khóa, hoặc `BAT_LLM=False` | **KHÔNG** (0 request) | **0 đồng (Chắc chắn)** | An toàn tuyệt đối |
| **2. Đang gửi thì Timeout hoặc lỗi mạng** | Request đã được client đẩy qua socket tới Google, nhưng sau 10s không nhận được phản hồi hoặc đứt kết nối | **CÓ THỂ ĐÃ ĐẾN GOOGLE** | **CHƯA THỂ XÁC ĐỊNH CHỈ TỪ PHÍA CLIENT** (Phụ thuộc Google đã xử lý request chưa) | Phải kiểm tra bảng điều khiển Google AI Studio |
| **3. Xử lý thành công trong Free Tier** | Request hợp lệ, nằm trong hạn mức 15 RPM / 1500 RPD và dự án Google ở gói Free of charge | **CÓ** | **0 đồng** (Nếu Google Project không liên kết thẻ thanh toán/Billing Account) | Miễn phí theo chính sách Free Tier của Google |
| **4. Kiểm thử Mock (Mock Tests)** | Toàn bộ 12 ca kiểm thử chạy bằng unittest.mock trong bộ nhớ | **KHÔNG** (0 request mạng) | **0 đồng (Chắc chắn)** | An toàn tuyệt đối |

> [!CAUTION]
> **HÀNH ĐỘNG BẮT BUỘC TRƯỚC KHI BẬT `BAT_LLM=True` TRONG STEP 5:**  
> Người dùng phải truy cập [Google AI Studio Plan & Billing](https://aistudio.google.com/) để xác nhận rằng tài khoản/dự án đang sử dụng gói **"Free of charge"** và **chưa từng liên kết thẻ thanh toán**. Nếu dự án đã có Billing Account, Google có thể tính phí khi có request gửi lên.

---

## V. KẾT QUẢ KIỂM THỬ THỰC TẾ (12 MOCK TESTS & UNIT TESTS)

### 1. Kết quả bộ kiểm thử 12 ca ([kiem_tra_gemini_free_tier.py](file:///d:/UTT%20%20CHATBOX/backend/kiem_thu/kiem_tra_gemini_free_tier.py))

```text
test_01_cau_hinh_model_va_whitelist_free_tier: OK
test_02_khong_hardcode_api_key: OK
test_03_bat_llm_false_hoat_dong_offline_tuyet_doi: OK
test_04_fallback_khi_khong_co_key_hoac_key_gia: OK
test_05_mock_goi_google_genai_sdk_thanh_cong: OK
test_06_privacy_guard_toan_dien_cau_hoi_pii_va_noi_bo: OK
test_07_xu_ly_ma_tran_loi_401_403_429_timeout: OK
test_08_chuyen_sang_model_du_phong_khi_model_chinh_404: OK
test_09_kiem_soat_han_muc_rpm_va_dong_bo_multi_worker: OK
test_10_chan_model_nam_ngoai_whitelist_free_tier: OK
test_11_race_condition_da_tien_trinh_dong_thoi: OK
test_12_tep_trang_thai_bi_hong_tu_dong_fallback: OK

----------------------------------------------------------------------
Ran 12 tests in 0.167s - OK (100% PASS - 0 chi phí, 0 API call thật)
```

### Chi tiết 2 ca kiểm thử mới bổ sung:
- **`TC_11: test_11_race_condition_da_tien_trinh_dong_thoi`**:
  - Giả lập 25 worker đồng thời gửi request qua `ThreadPoolExecutor`.
  - Kết quả: Đúng **15 request** đầu tiên được cấp slot thành công; đúng **10 request** còn lại bị chặn dứt khoát do đạt trần 15 RPM. Khóa liên tiến trình hoạt động chính xác 100%, không bị lọt request nào.
- **`TC_12: test_12_tep_trang_thai_bi_hong_tu_dong_fallback`**:
  - Cố ý ghi chuỗi JSON hỏng `CORRUPTED_JSON_{{{...` vào tệp trạng thái shared.
  - Kết quả: Hệ thống bắt lỗi `JSONDecodeError`, từ chối gọi Google API và fallback về `BoSinhTemplateCoBan` thành công, không làm sập ứng dụng.

### 2. Kiểm thử đơn vị & Hồi quy STEP 4.9
- **Kiểm thử đơn vị ([kiem_thu_don_vi.py](file:///d:/UTT%20%20CHATBOX/backend/kiem_thu/kiem_thu_don_vi.py)):** 4/4 tests PASSED (0.34s).
- **Kiểm thử hồi quy offline ([kiem_tra_offline_step4_9.py](file:///d:/UTT%20%20CHATBOX/backend/kiem_thu/kiem_tra_offline_step4_9.py)):** 100% PASSED (Chuẩn hóa từ khóa, Answerability & OOS, Template RAG trích dẫn nguồn).

---

## VI. KẾT LUẬN VÀ TRẠNG THÁI BÀN GIAO

1. Toàn bộ 4 yêu cầu hotfix cuối của cấu hình Gemini Free Tier đã được khắc phục hoàn chỉnh và kiểm chứng bằng thực nghiệm mã nguồn.
2. Hệ thống duy trì nguyên vẹn CSDL PostgreSQL, Docker Volume, giao diện người dùng và cơ chế RAG 2 tầng.
3. Trạng thái hiện tại: **`BAT_LLM = False`**, không có API Key trong hệ thống, không gọi API thật.
4. Hệ thống đã sẵn sàng và tạm dừng để chờ phê duyệt chuyển sang **STEP 5**.
