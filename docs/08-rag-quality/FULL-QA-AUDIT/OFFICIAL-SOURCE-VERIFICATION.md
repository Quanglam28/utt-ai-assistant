# XÁC MINH TÀI LIỆU GỐC CHÍNH THỨC (OFFICIAL SOURCE VERIFICATION)

> **Thời điểm kiểm tra:** `2026-12-04 21:36:21+07:00`  
> **Nguyên tắc:** Không tạo PDF giả, không tự chuyển trạng thái `DA_XAC_MINH` trong DB, phân biệt rõ tài liệu có PDF thật với tài liệu chỉ có metadata/tóm tắt.

## 1. KẾT QUẢ XÁC MINH TỆP GỐC & NGUỒN CHÍNH THỨC `utt.edu.vn`

- **Tài liệu có PDF gốc xác minh trên đĩa:** Duy nhất **`1710/QĐ-ĐHCNGTVT`** (`du_lieu/QUYET_DINH_1710_QD_DHCNGTVT.pdf`, SHA-256: `afdfa86d31047621e7c4ed654deae5c5bba9fd3ab621507ea926917d33b4acde`).
- **Tài liệu ưu tiên kiểm tra trên `utt.edu.vn` (`search_web` + kiểm tra URL):**
  - **`1457/QĐ-ĐHCNGTVT` (23/8/2011) & `1441/QĐ-ĐHCNGTVT` (23/8/2011):** Được xác nhận tồn tại trên `utt.edu.vn` là Quyết định thành lập Khoa CNTT và Phòng Đào tạo, nhưng tệp PDF đầy đủ chưa có trong `tep_tai_lieu` / `du_lieu/` (`NOT_AVAILABLE`).
  - **`312/TB-HĐTS-2025` & `01/DA-DHCNGTVT-2025`:** Trên `utt.edu.vn` và `chinhphu.vn`, ngưỡng ĐBCL đầu vào (điểm sàn) 2025 công bố chính thức là **>= 16.00 điểm** (PT2 THPT, riêng Luật >= 18.00) và **>= 18.00 điểm** (PT3 học bạ), **khác** với số liệu `15.00` và `18.00–21.00` trong bản tóm tắt staging; PDF gốc chưa được nạp (`NOT_AVAILABLE`).
  - **`512/QD-DHCNGTVT-CTHSSV`:** Không tìm thấy quyết định học bổng số hiệu `512` trên `utt.edu.vn` (`512` trên web trường là Phòng 512 Nhà H1); PDF gốc **`NOT_AVAILABLE`**.
  - **`215/QD-DHCNGTVT-KTX`, `368/QĐ-ĐHCNGTVT`, `1672`, `1892`, `782`, `845`, v.v.:** Chỉ có metadata + 1–4 đoạn tóm tắt trong `doan_tai_lieu`; PDF gốc **`NOT_AVAILABLE`**.

## 2. BẢNG TỔNG HỢP TÀI LIỆU ƯU TIÊN

| Số hiệu | QA hiệu lực phụ thuộc | Đoạn DB | Kết quả URL | PDF cục bộ | Phân loại thực tế |
|---|---:|---:|---|---|---|
| `01/DA-DHCNGTVT-2025` | 23 | 4 | `UNREACHABLE_OR_TIMEOUT` | `NOT_AVAILABLE` | **METADATA_AND_SUMMARY_ONLY** |
| `01/GT-DHCNGTVT` | 13 | 3 | `UNREACHABLE_OR_TIMEOUT` | `NOT_AVAILABLE` | **METADATA_AND_SUMMARY_ONLY** |
| `512/QD-DHCNGTVT-CTHSSV` | 11 | 2 | `UNREACHABLE_OR_TIMEOUT` | `NOT_AVAILABLE` | **METADATA_AND_SUMMARY_ONLY** |
| `215/QD-DHCNGTVT-KTX` | 7 | 1 | `UNREACHABLE_OR_TIMEOUT` | `NOT_AVAILABLE` | **METADATA_AND_SUMMARY_ONLY** |
| `1672/QĐ-ĐHCNGTVT-KTĐBCL` | 6 | 1 | `UNREACHABLE_OR_TIMEOUT` | `NOT_AVAILABLE` | **METADATA_AND_SUMMARY_ONLY** |
| `312/TB-HĐTS-2025` | 5 | 1 | `UNREACHABLE_OR_TIMEOUT` | `NOT_AVAILABLE` | **METADATA_AND_SUMMARY_ONLY** |
| `689/QD-DHCNGTVT-KHCN` | 5 | 2 | `UNREACHABLE_OR_TIMEOUT` | `NOT_AVAILABLE` | **METADATA_AND_SUMMARY_ONLY** |
| `845/QĐ-ĐHCNGTVT-VP` | 5 | 1 | `UNREACHABLE_OR_TIMEOUT` | `NOT_AVAILABLE` | **METADATA_AND_SUMMARY_ONLY** |
| `3789/QĐ-ĐHCNGTVT` | 4 | 1 | `UNREACHABLE_OR_TIMEOUT` | `NOT_AVAILABLE` | **METADATA_AND_SUMMARY_ONLY** |
| `4027/QĐ-ĐHCNGTVT` | 4 | 1 | `UNREACHABLE_OR_TIMEOUT` | `NOT_AVAILABLE` | **METADATA_AND_SUMMARY_ONLY** |
| `782/HD-ĐT-2024` | 4 | 1 | `UNREACHABLE_OR_TIMEOUT` | `NOT_AVAILABLE` | **METADATA_AND_SUMMARY_ONLY** |
| `1453/QĐ-ĐHCNGTVT` | 3 | 1 | `UNREACHABLE_OR_TIMEOUT` | `NOT_AVAILABLE` | **METADATA_AND_SUMMARY_ONLY** |
| `1892/QĐ-ĐHCNGTVT-ĐT` | 3 | 2 | `UNREACHABLE_OR_TIMEOUT` | `NOT_AVAILABLE` | **METADATA_AND_SUMMARY_ONLY** |
| `2104/QC-ĐHCNGTVT-TCCB` | 3 | 1 | `UNREACHABLE_OR_TIMEOUT` | `NOT_AVAILABLE` | **METADATA_AND_SUMMARY_ONLY** |
| `3827/QĐ-ĐHCNGTVT` | 3 | 1 | `UNREACHABLE_OR_TIMEOUT` | `NOT_AVAILABLE` | **METADATA_AND_SUMMARY_ONLY** |