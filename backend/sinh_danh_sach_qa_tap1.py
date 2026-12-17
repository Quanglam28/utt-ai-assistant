# -*- coding: utf-8 -*-
"""
Module định nghĩa danh sách 150 cặp câu hỏi - câu trả lời chính thức UTT cho 7 nhóm đối tượng.
"""

QA_DATA = [
    # =========================================================================
    # NHÓM 1: HOC_SINH_THPT (20 CÂU: QA_001 -> QA_020)
    # =========================================================================
    {
        "ma_qa": "a1000001-0000-0000-0000-000000000001",
        "cau_hoi": "Trường Đại học Công nghệ Giao thông vận tải (UTT) được thành lập từ năm nào và có truyền thống ra sao?",
        "cau_tra_loi": "Trường Đại học Công nghệ Giao thông vận tải tiền thân là Trường Cao đẳng Công chính thành lập ngày 15/11/1945 theo Sắc lệnh số 63/SL của Chủ tịch Hồ Chí Minh. Trải qua hơn 75 năm xây dựng và phát triển, UTT là trường đại học công lập trực thuộc Bộ Giao thông vận tải, đào tạo đa ngành theo định hướng ứng dụng công nghệ cao trong lĩnh vực giao thông, kinh tế và kỹ thuật hiện đại.",
        "dieu_khoan": "Mục 1",
        "so_trang": 1,
        "so_hieu_van_ban": "01/GT-DHCNGTVT",
        "ten_van_ban": "Giới thiệu tổng quan Trường Đại học Công nghệ Giao thông vận tải",
        "url_nguon": "https://utt.edu.vn/vn/utt/gioi-thieu-n18.html",
        "cac_bien_the": [
            "Lịch sử hình thành và phát triển của trường UTT như thế nào?",
            "Trường UTT thành lập năm nào và thuộc bộ nào quản lý?",
            "lich su hinh thanh dai hoc cong nghe giao thong van tai utt"
        ],
        "danh_sach_doi_tuong": ["HOC_SINH_THPT", "KHAC"],
        "danh_sach_chu_de": ["GIOI_THIEU"],
        "pham_vi_truy_cap": "CONG_KHAI"
    },
    {
        "ma_qa": "a1000001-0000-0000-0000-000000000002",
        "cau_hoi": "Trường Đại học Công nghệ Giao thông vận tải hiện có những cơ sở đào tạo nào tại miền Bắc?",
        "cau_tra_loi": "Trường Đại học Công nghệ Giao thông vận tải hiện có 3 cơ sở đào tạo: 1) Trụ sở chính tại Hà Nội: Số 54 phố Triều Khúc, phường Thanh Xuân Nam, quận Thanh Xuân, TP. Hà Nội; 2) Cơ sở đào tạo Vĩnh Phúc: Phường Đồng Tâm, TP. Vĩnh Yên, tỉnh Vĩnh Phúc; 3) Cơ sở đào tạo Thái Nguyên: Phường Tân Thịnh, TP. Thái Nguyên, tỉnh Thái Nguyên.",
        "dieu_khoan": "Mục 2",
        "so_trang": 1,
        "so_hieu_van_ban": "01/GT-DHCNGTVT",
        "ten_van_ban": "Giới thiệu tổng quan Trường Đại học Công nghệ Giao thông vận tải",
        "url_nguon": "https://utt.edu.vn/vn/utt/gioi-thieu-n18.html",
        "cac_bien_the": [
            "Các cơ sở đào tạo của trường UTT ở đâu?",
            "Địa chỉ các cơ sở đào tạo UTT tại Hà Nội, Vĩnh Phúc, Thái Nguyên?",
            "truong utt co may co so va nam o dau"
        ],
        "danh_sach_doi_tuong": ["HOC_SINH_THPT", "THI_SINH", "KHAC"],
        "danh_sach_chu_de": ["GIOI_THIEU"],
        "pham_vi_truy_cap": "CONG_KHAI"
    },
    {
        "ma_qa": "a1000001-0000-0000-0000-000000000003",
        "cau_hoi": "Cơ sở vật chất, phòng học và môi trường học tập tại UTT có những điểm nổi bật gì?",
        "cau_tra_loi": "UTT sở hữu khuôn viên hiện đại với hệ thống giảng đường 100% lắp máy chiếu, điều hòa; phòng thí nghiệm chuyên sâu (phòng Lab AI & IoT, trung tâm mô phỏng lái xe ô tô, phòng thí nghiệm vật liệu đường bộ); trung tâm thư viện số kết nối cơ sở dữ liệu quốc tế; khu ký túc xá khang trang và sân vận động đa năng phục vụ rèn luyện thể chất.",
        "dieu_khoan": "Mục 3",
        "so_trang": 2,
        "so_hieu_van_ban": "01/GT-DHCNGTVT",
        "ten_van_ban": "Giới thiệu tổng quan Trường Đại học Công nghệ Giao thông vận tải",
        "url_nguon": "https://utt.edu.vn/vn/utt/gioi-thieu-n18.html",
        "cac_bien_the": [
            "Cơ sở vật chất của trường UTT có hiện đại không?",
            "Trường UTT có những phòng thí nghiệm và thư viện nào?",
            "moi truong hoc tap va phong thuc hanh cua utt the nao"
        ],
        "danh_sach_doi_tuong": ["HOC_SINH_THPT", "THI_SINH", "PHU_HUYNH"],
        "danh_sach_chu_de": ["GIOI_THIEU"],
        "pham_vi_truy_cap": "CONG_KHAI"
    },
    {
        "ma_qa": "a1000001-0000-0000-0000-000000000004",
        "cau_hoi": "Khoa Công nghệ thông tin của UTT đào tạo những chuyên ngành nào cho học sinh định hướng ngành IT?",
        "cau_tra_loi": "Khoa Công nghệ thông tin UTT đào tạo các chuyên ngành tiên tiến đáp ứng cách mạng công nghiệp 4.0 gồm: Công nghệ thông tin, Trí tuệ nhân tạo và Khoa học dữ liệu (AI & Data Science), Hệ thống thông tin, Mạng máy tính & An toàn thông tin, và Kỹ thuật phần mềm.",
        "dieu_khoan": "Điều 2",
        "so_trang": 1,
        "so_hieu_van_ban": "1457/QĐ-ĐHCNGTVT",
        "ten_van_ban": "Quyết định thành lập Khoa Công nghệ thông tin Trường Đại học Công nghệ GTVT",
        "url_nguon": "https://utt.edu.vn/vn/utt/co-cau-to-chuc/khoa-cong-nghe-thong-tin-n1457.html",
        "cac_bien_the": [
            "Ngành CNTT tại UTT gồm những chuyên ngành nào?",
            "Học sinh muốn học ngành IT ở UTT thì có những ngành gì?",
            "khoa cong nghe thong tin utt dao tao cac chuyen nganh gi"
        ],
        "danh_sach_doi_tuong": ["HOC_SINH_THPT", "THI_SINH"],
        "danh_sach_chu_de": ["DAO_TAO", "TUYEN_SINH"],
        "pham_vi_truy_cap": "CONG_KHAI"
    },
    {
        "ma_qa": "a1000001-0000-0000-0000-000000000005",
        "cau_hoi": "Khoa Kinh tế vận tải của UTT đào tạo các ngành nghề nào?",
        "cau_tra_loi": "Khoa Kinh tế vận tải UTT đào tạo các ngành: Logistics và Quản lý chuỗi cung ứng, Quản trị kinh doanh, Kinh tế vận tải (Khai thác vận tải đa phương thức), Tài chính - Ngân hàng, và Kế toán doanh nghiệp. Đây là khối ngành có nhu cầu nhân lực rất lớn trong kỷ nguyên kinh tế thương mại và dịch vụ cảng biển, đường sắt đô thị.",
        "dieu_khoan": "Điều 2",
        "so_trang": 1,
        "so_hieu_van_ban": "1453/QĐ-ĐHCNGTVT",
        "ten_van_ban": "Quyết định thành lập Khoa Kinh tế vận tải Trường Đại học Công nghệ GTVT",
        "url_nguon": "https://utt.edu.vn/vn/utt/co-cau-to-chuc/khoa-kinh-te-van-tai-n1453.html",
        "cac_bien_the": [
            "Khoa Kinh tế vận tải UTT gồm những ngành nào?",
            "UTT có đào tạo ngành Logistics và Quản trị kinh doanh không?",
            "cac nganh hoc thuoc khoa kinh te van tai utt"
        ],
        "danh_sach_doi_tuong": ["HOC_SINH_THPT", "THI_SINH"],
        "danh_sach_chu_de": ["DAO_TAO", "TUYEN_SINH"],
        "pham_vi_truy_cap": "CONG_KHAI"
    },
    {
        "ma_qa": "a1000001-0000-0000-0000-000000000006",
        "cau_hoi": "Cơ sở Đào tạo Thái Nguyên của UTT có chức năng đào tạo những khối ngành nào?",
        "cau_tra_loi": "Cơ sở Đào tạo Thái Nguyên của UTT thực hiện nhiệm vụ tổ chức giảng dạy, quản lý sinh viên các ngành kỹ thuật công nghệ trọng điểm như Công nghệ kỹ thuật xây dựng cầu đường, Công nghệ kỹ thuật ô tô, Công nghệ thông tin và Logistics phục vụ nhu cầu nhân lực khu vực trung du miền núi phía Bắc.",
        "dieu_khoan": "Điều 2",
        "so_trang": 1,
        "so_hieu_van_ban": "1439/QĐ-ĐHCNGTVT",
        "ten_van_ban": "Quyết định thành lập Cơ sở Đào tạo Thái Nguyên thuộc Trường ĐH Công nghệ GTVT",
        "url_nguon": "https://utt.edu.vn/vn/utt/co-cau-to-chuc/co-so-thai-nguyen-n1439.html",
        "cac_bien_the": [
            "Cơ sở UTT Thái Nguyên dạy những ngành gì?",
            "Sinh viên học tại UTT Thái Nguyên được học các chuyên ngành nào?",
            "chuc nang dao tao cua co so thai nguyen utt"
        ],
        "danh_sach_doi_tuong": ["HOC_SINH_THPT", "THI_SINH"],
        "danh_sach_chu_de": ["DAO_TAO", "GIOI_THIEU"],
        "pham_vi_truy_cap": "CONG_KHAI"
    },
    {
        "ma_qa": "a1000001-0000-0000-0000-000000000007",
        "cau_hoi": "Học sinh lớp 12 cần đáp ứng điều kiện gì để nộp hồ sơ xét tuyển vào UTT năm 2025?",
        "cau_tra_loi": "Theo Đề án tuyển sinh 2025, điều kiện dự tuyển vào UTT là: 1) Thí sinh đã tốt nghiệp THPT hoặc tương đương; 2) Có đủ sức khỏe để học tập theo quy định hiện hành; 3) Đạt ngưỡng đầu vào (điểm sàn) do Hội đồng tuyển sinh UTT công bố cho từng phương thức xét tuyển tương ứng.",
        "dieu_khoan": "Điều 1",
        "so_trang": 1,
        "so_hieu_van_ban": "01/DA-DHCNGTVT-2025",
        "ten_van_ban": "Đề án tuyển sinh trình độ đại học chính quy năm 2025 Trường ĐH Công nghệ GTVT",
        "url_nguon": "https://utt.edu.vn/tuyensinh",
        "cac_bien_the": [
            "Điều kiện để học sinh THPT xét tuyển vào UTT năm 2025 là gì?",
            "Học sinh lớp 12 cần những điều kiện gì để vào học UTT?",
            "dieu kien xet tuyen dai hoc utt nam 2025 cho hoc sinh 12"
        ],
        "danh_sach_doi_tuong": ["HOC_SINH_THPT", "THI_SINH"],
        "danh_sach_chu_de": ["TUYEN_SINH"],
        "pham_vi_truy_cap": "CONG_KHAI"
    },
    {
        "ma_qa": "a1000001-0000-0000-0000-000000000008",
        "cau_hoi": "Trường UTT áp dụng những phương thức xét tuyển đại học chính nào trong năm 2025?",
        "cau_tra_loi": "Năm 2025, UTT áp dụng 4 phương thức xét tuyển chính: 1) PT1: Xét tuyển thẳng và ưu tiên xét tuyển theo quy chế của Bộ GD&ĐT; 2) PT2: Xét tuyển học bạ THPT (dựa trên điểm tổng kết lớp 11 và học kỳ 1 lớp 12 hoặc cả năm lớp 12); 3) PT3: Xét tuyển dựa trên kết quả thi tốt nghiệp THPT năm 2025; 4) PT4: Xét tuyển theo kết quả thi Đánh giá năng lực của ĐHQGHN hoặc Đánh giá tư duy của ĐHBKHN.",
        "dieu_khoan": "Điều 2",
        "so_trang": 2,
        "so_hieu_van_ban": "01/DA-DHCNGTVT-2025",
        "ten_van_ban": "Đề án tuyển sinh trình độ đại học chính quy năm 2025 Trường ĐH Công nghệ GTVT",
        "url_nguon": "https://utt.edu.vn/tuyensinh",
        "cac_bien_the": [
            "Các phương thức tuyển sinh của UTT năm 2025 gồm những gì?",
            "Năm 2025 UTT có xét học bạ và điểm thi THPT không?",
            "cac phuong thuc xet tuyen cua truong utt nam 2025"
        ],
        "danh_sach_doi_tuong": ["HOC_SINH_THPT", "THI_SINH"],
        "danh_sach_chu_de": ["TUYEN_SINH"],
        "pham_vi_truy_cap": "CONG_KHAI"
    },
    {
        "ma_qa": "a1000001-0000-0000-0000-000000000009",
        "cau_hoi": "Các tổ hợp môn xét tuyển phổ biến của UTT gồm những tổ hợp nào?",
        "cau_tra_loi": "Các tổ hợp môn xét tuyển chính tại UTT bao gồm: A00 (Toán, Vật lý, Hóa học), A01 (Toán, Vật lý, Tiếng Anh), D01 (Toán, Ngữ văn, Tiếng Anh), D07 (Toán, Hóa học, Tiếng Anh), và C01 (Toán, Ngữ văn, Vật lý). Thí sinh có thể chọn tổ hợp có tổng điểm cao nhất trong nhóm xét tuyển của ngành.",
        "dieu_khoan": "Điều 3",
        "so_trang": 2,
        "so_hieu_van_ban": "01/DA-DHCNGTVT-2025",
        "ten_van_ban": "Đề án tuyển sinh trình độ đại học chính quy năm 2025 Trường ĐH Công nghệ GTVT",
        "url_nguon": "https://utt.edu.vn/tuyensinh",
        "cac_bien_the": [
            "Các khối thi vào trường Đại học Công nghệ GTVT?",
            "Tổ hợp môn xét tuyển vào UTT gồm những môn nào?",
            "to hop mon xet tuyen vao utt gom a00 a01 d01 hay gi"
        ],
        "danh_sach_doi_tuong": ["HOC_SINH_THPT", "THI_SINH"],
        "danh_sach_chu_de": ["TUYEN_SINH"],
        "pham_vi_truy_cap": "CONG_KHAI"
    },
    {
        "ma_qa": "a1000001-0000-0000-0000-000000000010",
        "cau_hoi": "Khối ngành Trí tuệ nhân tạo và Công nghệ thông tin UTT có chính sách ưu tiên xét tuyển gì?",
        "cau_tra_loi": "Khối Công nghệ thông tin - Trí tuệ nhân tạo được ưu tiên xét tuyển đối với thí sinh có chứng chỉ tiếng Anh quốc tế (IELTS từ 5.0 trở lên hoặc tương đương), thí sinh đạt giải học sinh giỏi cấp tỉnh môn Tin học, Toán học hoặc Vật lý, và thí sinh tốt nghiệp các lớp chuyên THPT trên toàn quốc.",
        "dieu_khoan": "Điều 4",
        "so_trang": 3,
        "so_hieu_van_ban": "01/DA-DHCNGTVT-2025",
        "ten_van_ban": "Đề án tuyển sinh trình độ đại học chính quy năm 2025 Trường ĐH Công nghệ GTVT",
        "url_nguon": "https://utt.edu.vn/tuyensinh",
        "cac_bien_the": [
            "Chính sách ưu tiên xét tuyển ngành AI và CNTT tại UTT?",
            "Có chứng chỉ IELTS hoặc giải học sinh giỏi vào ngành IT UTT có được ưu tiên không?",
            "chinh sach uu tien vao nganh cong nghe thong tin tri tue nhan tao utt"
        ],
        "danh_sach_doi_tuong": ["HOC_SINH_THPT", "THI_SINH"],
        "danh_sach_chu_de": ["TUYEN_SINH"],
        "pham_vi_truy_cap": "CONG_KHAI"
    },
    {
        "ma_qa": "a1000001-0000-0000-0000-000000000011",
        "cau_hoi": "Môi trường câu lạc bộ và hoạt động ngoại khóa dành cho sinh viên tại UTT có sôi nổi không?",
        "cau_tra_loi": "UTT có hơn 30 câu lạc bộ sinh viên hoạt động sôi nổi ở nhiều lĩnh vực: Câu lạc bộ học thuật và công nghệ (CLB Lập trình ITC, CLB Chế tạo xe ô tô tiết kiệm nhiên liệu Eco-Runners, CLB Robot), CLB Ngoại ngữ, CLB Tình nguyện, và các CLB văn nghệ - thể thao (Bóng đá, Bóng rổ, Guitar, Nghệ thuật UTT).",
        "dieu_khoan": "Mục 3",
        "so_trang": 2,
        "so_hieu_van_ban": "01/GT-DHCNGTVT",
        "ten_van_ban": "Giới thiệu tổng quan Trường Đại học Công nghệ Giao thông vận tải",
        "url_nguon": "https://utt.edu.vn/vn/utt/gioi-thieu-n18.html",
        "cac_bien_the": [
            "Các câu lạc bộ sinh viên tại trường UTT gồm những gì?",
            "Vào học UTT có những hoạt động ngoại khóa, tình nguyện nào?",
            "moi truong cau lac bo va hoat dong ngoai khoa tai utt the nao"
        ],
        "danh_sach_doi_tuong": ["HOC_SINH_THPT", "SINH_VIEN"],
        "danh_sach_chu_de": ["CONG_TAC_SINH_VIEN", "GIOI_THIEU"],
        "pham_vi_truy_cap": "CONG_KHAI"
    },
    {
        "ma_qa": "a1000001-0000-0000-0000-000000000012",
        "cau_hoi": "Học sinh THPT có thể tham gia Ngày hội trải nghiệm và Tư vấn tuyển sinh Open Day của UTT ở đâu?",
        "cau_tra_loi": "Hằng năm vào tháng 3 đến tháng 5, UTT tổ chức 'Ngày hội trải nghiệm UTT Open Day' tại Trụ sở chính (54 Triều Khúc, Thanh Xuân, Hà Nội) và Cơ sở Vĩnh Phúc. Học sinh THPT được tham quan xưởng chế tạo, phòng Lab AI, trải nghiệm lái xe mô phỏng và được các chuyên gia tư vấn chọn ngành nghề trực tiếp.",
        "dieu_khoan": "Mục 2",
        "so_trang": 1,
        "so_hieu_van_ban": "01/GT-DHCNGTVT",
        "ten_van_ban": "Giới thiệu tổng quan Trường Đại học Công nghệ Giao thông vận tải",
        "url_nguon": "https://utt.edu.vn/vn/utt/gioi-thieu-n18.html",
        "cac_bien_the": [
            "Ngày hội tư vấn tuyển sinh UTT Open Day tổ chức ở đâu?",
            "Học sinh có được đến tham quan trường UTT trước khi nộp hồ sơ không?",
            "ngay hoi open day trai nghiem cua utt to chuc o dau"
        ],
        "danh_sach_doi_tuong": ["HOC_SINH_THPT", "THI_SINH"],
        "danh_sach_chu_de": ["TUYEN_SINH", "GIOI_THIEU"],
        "pham_vi_truy_cap": "CONG_KHAI"
    },
    {
        "ma_qa": "a1000001-0000-0000-0000-000000000013",
        "cau_hoi": "Sinh viên UTT có quy định về trang phục và nếp sống văn minh học đường như thế nào?",
        "cau_tra_loi": "Theo Thông báo 542/TB-CTHSSV-2024, sinh viên khi đến trường phải mặc trang phục lịch sự, gọn gàng, đầu tóc văn minh; bắt buộc đeo thẻ sinh viên; không đi dép lê; không hút thuốc lá trong khuôn viên trường; tôn trọng giảng viên, cán bộ và giữ gìn cảnh quan sư phạm.",
        "dieu_khoan": "Mục 1",
        "so_trang": 1,
        "so_hieu_van_ban": "542/TB-CTHSSV-2024",
        "ten_van_ban": "Thông báo việc chấp hành nội quy, quy chế học tập và nếp sống văn hóa học đường",
        "url_nguon": "https://utt.edu.vn/vn/sinh-vien/thong-bao-van-hoa-hoc-duong-n542.html",
        "cac_bien_the": [
            "Quy định trang phục của sinh viên UTT khi đến trường?",
            "Đi học ở UTT có phải mặc đồng phục và đeo thẻ sinh viên không?",
            "quy dinh nep song van minh va trang phuc sinh vien utt"
        ],
        "danh_sach_doi_tuong": ["HOC_SINH_THPT", "SINH_VIEN"],
        "danh_sach_chu_de": ["CONG_TAC_SINH_VIEN"],
        "pham_vi_truy_cap": "CONG_KHAI"
    },
    {
        "ma_qa": "a1000001-0000-0000-0000-000000000014",
        "cau_hoi": "Trường UTT có những chương trình đào tạo chất lượng cao hoặc tăng cường tiếng Anh nào?",
        "cau_tra_loi": "UTT triển khai các chương trình chất lượng cao và định hướng quốc tế ở các ngành trọng điểm: Công nghệ kỹ thuật xây dựng cầu đường (hợp tác doanh nghiệp Nhật Bản), Công nghệ thông tin tăng cường tiếng Anh, và Logistics & Quản lý chuỗi cung ứng chuẩn quốc tế, giúp sinh viên có lợi thế cạnh tranh việc làm toàn cầu.",
        "dieu_khoan": "Điều 4",
        "so_trang": 3,
        "so_hieu_van_ban": "01/DA-DHCNGTVT-2025",
        "ten_van_ban": "Đề án tuyển sinh trình độ đại học chính quy năm 2025 Trường ĐH Công nghệ GTVT",
        "url_nguon": "https://utt.edu.vn/tuyensinh",
        "cac_bien_the": [
            "Chương trình chất lượng cao tại UTT gồm những ngành nào?",
            "UTT có lớp tăng cường tiếng Anh hoặc liên kết Nhật Bản không?",
            "cac chuong trinh dao tao chat luong cao tai dai hoc utt"
        ],
        "danh_sach_doi_tuong": ["HOC_SINH_THPT", "THI_SINH"],
        "danh_sach_chu_de": ["DAO_TAO", "TUYEN_SINH"],
        "pham_vi_truy_cap": "CONG_KHAI"
    },
    {
        "ma_qa": "a1000001-0000-0000-0000-000000000015",
        "cau_hoi": "Ngành Logistics và Quản lý chuỗi cung ứng tại UTT có tiềm năng nghề nghiệp ra sao?",
        "cau_tra_loi": "Logistics và Quản lý chuỗi cung ứng là ngành đào tạo mũi nhọn của UTT với mạng lưới kết nối hơn 100 doanh nghiệp giao vận, kho bãi và cảng biển lớn. Sinh viên được thực tập thực tế từ năm 3 và tỷ lệ có việc làm ngay sau khi tốt nghiệp đạt trên 96% với mức thu nhập khởi điểm cạnh tranh.",
        "dieu_khoan": "Điều 2",
        "so_trang": 1,
        "so_hieu_van_ban": "1453/QĐ-ĐHCNGTVT",
        "ten_van_ban": "Quyết định thành lập Khoa Kinh tế vận tải Trường Đại học Công nghệ GTVT",
        "url_nguon": "https://utt.edu.vn/vn/utt/co-cau-to-chuc/khoa-kinh-te-van-tai-n1453.html",
        "cac_bien_the": [
            "Học ngành Logistics ở UTT ra trường làm gì?",
            "Cơ hội việc làm của ngành Logistics UTT có cao không?",
            "tiem nang nghe nghiep nganh logistics va quan ly chuoi cung ung utt"
        ],
        "danh_sach_doi_tuong": ["HOC_SINH_THPT", "THI_SINH"],
        "danh_sach_chu_de": ["DAO_TAO", "TUYEN_SINH"],
        "pham_vi_truy_cap": "CONG_KHAI"
    },
    {
        "ma_qa": "a1000001-0000-0000-0000-000000000016",
        "cau_hoi": "Sinh viên ngành Công nghệ kỹ thuật ô tô UTT được thực hành tại những đâu?",
        "cau_tra_loi": "Sinh viên ngành Công nghệ kỹ thuật ô tô UTT được thực hành tại Trung tâm công nghệ thực hành ô tô hiện đại của trường với đầy đủ các trạm thử phanh, trạm kiểm định khí thải, động cơ phun xăng điện tử thế hệ mới, trạm chẩn đoán lỗi OBD-II và xưởng thực hành gầm, điện tử ô tô kết hợp với các hãng xe lớn.",
        "dieu_khoan": "Mục 3",
        "so_trang": 2,
        "so_hieu_van_ban": "01/GT-DHCNGTVT",
        "ten_van_ban": "Giới thiệu tổng quan Trường Đại học Công nghệ Giao thông vận tải",
        "url_nguon": "https://utt.edu.vn/vn/utt/gioi-thieu-n18.html",
        "cac_bien_the": [
            "Thực hành ngành Kỹ thuật ô tô tại UTT như thế nào?",
            "Xưởng thực hành ô tô UTT có những thiết bị gì?",
            "sinh vien nganh oto utt duoc hoc thuc hanh o dau"
        ],
        "danh_sach_doi_tuong": ["HOC_SINH_THPT", "THI_SINH"],
        "danh_sach_chu_de": ["DAO_TAO", "GIOI_THIEU"],
        "pham_vi_truy_cap": "CONG_KHAI"
    },
    {
        "ma_qa": "a1000001-0000-0000-0000-000000000017",
        "cau_hoi": "Tân sinh viên ngoại tỉnh có được đăng ký ở Ký túc xá của trường UTT không?",
        "cau_tra_loi": "Theo Điều 3 Quy định KTX 215/QD-DHCNGTVT-KTX, tân sinh viên khóa mới là đối tượng thuộc Ưu tiên 1 được xét duyệt vào ở KTX UTT. Nhà trường bố trí phòng ở đầy đủ tiện nghi, wifi, an ninh 24/7 tại cả cơ sở Hà Nội và Vĩnh Phúc cho tân sinh viên ở xa.",
        "dieu_khoan": "Điều 3",
        "so_trang": 1,
        "so_hieu_van_ban": "215/QD-DHCNGTVT-KTX",
        "ten_van_ban": "Quy định quản lý, sử dụng Ký túc xá và an ninh trật tự nội trú sinh viên UTT",
        "url_nguon": "https://utt.edu.vn/vn/utt/ky-tuc-xa-sinh-vien-n50.html",
        "cac_bien_the": [
            "Tân sinh viên năm nhất có được ở ký túc xá UTT không?",
            "Học sinh ngoại tỉnh đỗ UTT có được ưu tiên phòng KTX không?",
            "tan sinh vien o xa co duoc vao o ky tuc xa utt khong"
        ],
        "danh_sach_doi_tuong": ["HOC_SINH_THPT", "THI_SINH", "PHU_HUYNH"],
        "danh_sach_chu_de": ["CONG_TAC_SINH_VIEN"],
        "pham_vi_truy_cap": "CONG_KHAI"
    },
    {
        "ma_qa": "a1000001-0000-0000-0000-000000000018",
        "cau_hoi": "Học sinh THPT có thể tra cứu thông tin tuyển sinh chính thức của UTT ở địa chỉ trang web nào?",
        "cau_tra_loi": "Trang thông tin tuyển sinh chính thức của trường đặt tại địa chỉ: https://utt.edu.vn/tuyensinh hoặc cổng thông tin điện tử https://utt.edu.vn/vn/. Ngoài ra, học sinh có thể theo dõi Fanpage chính thức 'Trường Đại học Công nghệ Giao thông vận tải' để nhận giải đáp trực tiếp.",
        "dieu_khoan": "Điều 1",
        "so_trang": 1,
        "so_hieu_van_ban": "01/DA-DHCNGTVT-2025",
        "ten_van_ban": "Đề án tuyển sinh trình độ đại học chính quy năm 2025 Trường ĐH Công nghệ GTVT",
        "url_nguon": "https://utt.edu.vn/tuyensinh",
        "cac_bien_the": [
            "Trang web tuyển sinh chính thức của trường UTT là gì?",
            "Địa chỉ tra cứu thông tin xét tuyển UTT ở đâu?",
            "website tuyen sinh chinh thuc cua truong dai hoc cong nghe gtvt"
        ],
        "danh_sach_doi_tuong": ["HOC_SINH_THPT", "THI_SINH"],
        "danh_sach_chu_de": ["TUYEN_SINH"],
        "pham_vi_truy_cap": "CONG_KHAI"
    },
    {
        "ma_qa": "a1000001-0000-0000-0000-000000000019",
        "cau_hoi": "Trường UTT có chính sách học bổng đầu vào nào dành cho học sinh giỏi quốc gia, quốc tế?",
        "cau_tra_loi": "Theo Quy định 512/QD-DHCNGTVT-CTHSSV, thí sinh đạt giải Nhất, Nhì, Ba trong kỳ thi chọn học sinh giỏi quốc gia hoặc cuộc thi KHKT quốc tế khi nhập học UTT sẽ được cấp học bổng toàn phần 100% học phí năm học đầu tiên và ưu tiên xét chọn các chương trình học bổng doanh nghiệp.",
        "dieu_khoan": "Điều 4",
        "so_trang": 1,
        "so_hieu_van_ban": "512/QD-DHCNGTVT-CTHSSV",
        "ten_van_ban": "Quy định xét, cấp học bổng khuyến khích học tập và miễn giảm học phí cho người học",
        "url_nguon": "https://utt.edu.vn/vn/utt/quy-dinh-hoc-bong-n45.html",
        "cac_bien_the": [
            "Học bổng đầu vào UTT cho học sinh đạt giải quốc gia gồm những gì?",
            "Đạt giải quốc gia vào UTT có được miễn học phí không?",
            "chinh sach hoc bong dau vao cho hoc sinh gioi quoc gia tai utt"
        ],
        "danh_sach_doi_tuong": ["HOC_SINH_THPT", "THI_SINH"],
        "danh_sach_chu_de": ["HOC_PHI_HOC_BONG", "TUYEN_SINH"],
        "pham_vi_truy_cap": "CONG_KHAI"
    },
    {
        "ma_qa": "a1000001-0000-0000-0000-000000000020",
        "cau_hoi": "Học sinh THPT đăng ký xét tuyển học bạ trực tuyến vào UTT như thế nào?",
        "cau_tra_loi": "Học sinh truy cập cổng tuyển sinh trực tuyến của UTT tại https://utt.edu.vn/tuyensinh, chọn mục 'Đăng ký xét học bạ', điền đầy đủ thông tin cá nhân, chọn ngành xét tuyển, nhập điểm các môn theo học bạ và tải lên ảnh chụp học bạ THPT có xác nhận của trường để hệ thống tự động tính điểm.",
        "dieu_khoan": "Điều 2",
        "so_trang": 2,
        "so_hieu_van_ban": "01/DA-DHCNGTVT-2025",
        "ten_van_ban": "Đề án tuyển sinh trình độ đại học chính quy năm 2025 Trường ĐH Công nghệ GTVT",
        "url_nguon": "https://utt.edu.vn/tuyensinh",
        "cac_bien_the": [
            "Hướng dẫn nộp hồ sơ xét học bạ online vào UTT?",
            "Cách đăng ký xét tuyển học bạ trực tuyến trường UTT?",
            "cac buoc dang ky xet hoc ba thpt online vao utt"
        ],
        "danh_sach_doi_tuong": ["HOC_SINH_THPT", "THI_SINH"],
        "danh_sach_chu_de": ["TUYEN_SINH"],
        "pham_vi_truy_cap": "CONG_KHAI"
    }
]

print(f"Đã nạp {len(QA_DATA)} câu nhóm HOC_SINH_THPT.")
