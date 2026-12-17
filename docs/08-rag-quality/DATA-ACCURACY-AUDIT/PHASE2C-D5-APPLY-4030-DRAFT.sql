-- ============================================================================
-- PHASE2C-D5-APPLY-4030-DRAFT.sql (DRAFT FOR ISOLATED 5438 VERIFICATION)
-- Ingests official 4030/QĐ-ĐHCNGTVT (06/06/2024, 6 pages, 1654160 bytes),
-- updates ONLY 4 HBKKHT Q&As from 512 to grounded 4030 citations, and replaces
-- their 4 old 512 links with 12 grounded 4030 page links (net 175 -> 183).
-- Keeps 7 other 512 Q&As, 1710, STT 52, STT 91, and chat history untouched.
-- QA4_SCOPE_SHA256 : 09a4f8be993275bc0f6280eff68e3d11107639158d34615a54346c03802dcc20
-- PAIRS12_SHA256   : 3b187c5bc39ad2f1924029110c43499a030c9952625bbbebc6347ffe124be4d3
-- ============================================================================

BEGIN;

DO $$
DECLARE
    v_approval_id    UUID := NULLIF(trim(coalesce(current_setting('utt.approval_id', true), '')), '')::uuid;
    v_script_sha256  TEXT := lower(trim(coalesce(current_setting('utt.runner_verified_script_sha256', true), '')));
    v_run_id         UUID := gen_random_uuid();
    v_tl_4030        CONSTANT UUID := '76b2cd94-37c7-5fbd-8b98-7d9a3619bead';
    v_pb_4030        CONSTANT UUID := '340f30ed-0ea0-5c22-a27f-0b11d4063191';
    v_tep_4030       CONSTANT UUID := '3b61c417-aa74-5a68-b311-34a903e44d34';
    v_sha_4030       CONSTANT TEXT := 'b226d05c74ae4df10888d4fe1a9e3d031e52afd86babee74e8dc1700b1b9856a';
    v_bytes_4030     CONSTANT BIGINT := 1654160;
    v_old_512_tl     CONSTANT UUID := 'f4346f0f-fa42-4e6b-bdfd-f65ba0ab36fe';
    v_qa_tot         INT;
    v_qa_act         INT;
    v_qa_hold        INT;
    v_pre_links      INT;
    v_pre_tep        INT;
    v_pre_tl         INT;
    v_del_old_cnt    INT;
    v_upd_qa_cnt     INT;
    v_ins_lk_cnt     INT;
    v_ins_tep_cnt    INT;
BEGIN
    IF v_approval_id IS NULL OR length(v_script_sha256) <> 64 THEN
        RAISE EXCEPTION 'ABORT_D5_MISSING_RUNNER_BINDING';
    END IF;

    SELECT COUNT(*),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CON_HIEU_LUC'),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CHO_RA_SOAT')
      INTO v_qa_tot, v_qa_act, v_qa_hold
      FROM public.kho_hoi_dap;
    SELECT COUNT(*) INTO v_pre_links FROM public.hoi_dap_nguon;
    SELECT COUNT(*) INTO v_pre_tep FROM public.tep_tai_lieu;
    SELECT COUNT(*) INTO v_pre_tl FROM public.tai_lieu;

    IF v_qa_tot <> 150 OR v_qa_act <> 128 OR v_qa_hold <> 22 OR v_pre_links <> 175 OR v_pre_tep <> 1 OR v_pre_tl <> 29 THEN
        RAISE EXCEPTION 'ABORT_D5_PRECONDITION_BASELINE: tot=% act=% hold=% lnks=% tep=% tl=%',
            v_qa_tot, v_qa_act, v_qa_hold, v_pre_links, v_pre_tep, v_pre_tl;
    END IF;

    -- Consume approval & create run header
    INSERT INTO audit_ops.consumed_approvals (
        approval_id, key_id, operation_code, plan_code, target_run_id,
        script_version, script_sha256, manifest_sha256, signature_sha256, issued_at_epoch, expires_at_epoch
    )
    SELECT r.approval_id, r.key_id, r.operation_code, r.plan_code, v_run_id,
           r.script_version, v_script_sha256, r.manifest_sha256, r.signature_sha256, r.issued_at_epoch, r.expires_at_epoch
      FROM audit_ops.approved_releases r
     WHERE r.approval_id = v_approval_id;

    INSERT INTO audit_ops.audit_runs (
        run_id, plan_code, execution_mode, target_database, system_identifier, server_port,
        approval_id, approver_key_id, manifest_sha256, signature_sha256,
        pre_total_links, pre_target_qa_links, inserted_count, post_total_links
    )
    SELECT v_run_id, r.plan_code, r.operation_code, r.target_database, r.system_identifier, r.server_port,
           r.approval_id, r.key_id, r.manifest_sha256, r.signature_sha256,
           v_pre_links, 4, 12, v_pre_links - 4 + 12
      FROM audit_ops.approved_releases r
     WHERE r.approval_id = v_approval_id;

    -- Snapshot before-images (4 Q&As + 4 old 512 links)
    INSERT INTO audit_ops.audit_before_image_qa_v2 (
        run_id, ma_qa, cau_hoi, cau_tra_loi, dieu_khoan, so_trang,
        trang_thai_xac_minh, trang_thai_hieu_luc, pham_vi_truy_cap, la_thu_nghiem, thoi_gian_cap_nhat
    )
    SELECT v_run_id, q.ma_qa, q.cau_hoi, q.cau_tra_loi, q.dieu_khoan, q.so_trang,
           q.trang_thai_xac_minh, q.trang_thai_hieu_luc, q.pham_vi_truy_cap, q.la_thu_nghiem, q.thoi_gian_cap_nhat
      FROM public.kho_hoi_dap q
     WHERE q.ma_qa = ANY (ARRAY[
         '22ab2d84-71df-4be4-ba03-455f87f957c3'::uuid,
         'baec2afa-4ffd-43ce-92ed-3cf0b61618ac'::uuid,
         'e00f0bf3-70aa-4128-bb77-7592742da8cc'::uuid,
         'ef22787d-14cc-49ea-9fce-505134dd2e91'::uuid
     ]);

    INSERT INTO audit_ops.audit_before_image_links (
        run_id, ma_lien_ket, qa_id, tai_lieu_id, phien_ban_id, doan_id, so_hieu_van_ban, ten_van_ban
    )
    SELECT v_run_id, h.ma_lien_ket, h.qa_id, h.tai_lieu_id, h.phien_ban_id, h.doan_id, h.so_hieu_van_ban, h.ten_van_ban
      FROM public.hoi_dap_nguon h
     WHERE h.ma_lien_ket = ANY (ARRAY['60ce98ea-21af-4d3b-8ae7-70d9905a6dad'::uuid, '58b70c5a-eb7d-4183-9de9-6d0a754aeacb'::uuid, 'df8a6c94-f38e-4ff1-bfd7-f1429261f1d3'::uuid, '8554ee0f-dbfe-4fb5-bc82-89a50677e2eb'::uuid]);

    -- 1. Ingest official 4030/QĐ-ĐHCNGTVT metadata, version, 6 pages, 6 chunks, topic, audience, PDF file
    INSERT INTO public.tai_lieu (
        ma_tai_lieu, tieu_de, so_hieu, don_vi_ban_hanh, pham_vi_ap_dung, url_nguon,
        ngay_thu_thap, la_thu_nghiem, pham_vi_truy_cap, da_xoa, nguoi_tao_id
    ) VALUES (
        v_tl_4030, $td$Quy định xét, cấp học bổng khuyến khích học tập đối với sinh viên hệ chính quy Trường Đại học Công nghệ GTVT$td$, '4030/QĐ-ĐHCNGTVT', $dv$Trường Đại học Công nghệ GTVT$dv$,
        $pv$Áp dụng đối với sinh viên hệ chính quy tập trung Trường Đại học Công nghệ GTVT kể từ học kỳ I năm học 2024 - 2025$pv$, 'https://www.utt.edu.vn/vn/daotao/attachment/download?file=NzUwZWYtMDIuLWgtLS1jLWItLS1uZy1ra2h0LnBkZg==', DATE '2026-12-14', FALSE, 'CONG_KHAI', FALSE, NULL
    );

    INSERT INTO public.phien_ban_tai_lieu (
        ma_phien_ban, tai_lieu_id, nhan_phien_ban, ngay_ban_hanh, ngay_hieu_luc, ngay_het_hieu_luc,
        trang_thai_hieu_luc, trang_thai_xu_ly, nguoi_xac_minh, phien_ban_thay_the_id, ghi_chu
    ) VALUES (
        v_pb_4030, v_tl_4030, '2024.1', DATE '2024-06-06', DATE '2024-06-06', NULL,
        'DA_XAC_MINH_HIEU_LUC', 'HOAN_TAT', 'he_thong_staging', NULL,
        'Hiệu lực kể từ học kỳ I năm học 2024 - 2025 theo Điều 2 QĐ 4030/QĐ-ĐHCNGTVT ngày 06/06/2024.'
    );

    INSERT INTO public.trang_tai_lieu (ma_trang, phien_ban_id, so_trang, van_ban_tho, canh_bao_scan) VALUES
        ('73475b06-087d-5432-9d85-877642372be4'::uuid, '340f30ed-0ea0-5c22-a27f-0b11d4063191'::uuid, 1, $p4030_1$BỘ GIAO THÔNG VẬN TẢI
TRƯỜNG ĐẠI HỌC CÔNG NGHỆ GTVT
CỘNG HOÀ XÃ HỘI CHỦ NGHĨA VIỆT NAM
Độc lập - Tự do - Hạnh phúc
Số: 4030/QĐ- ĐHCNGTVT Hà Nội, ngày 06 tháng 6 năm 2024
QUYẾT ĐỊNH
Về việc ban hành Quy định xét, cấp học bổng khuyến khích học tập
đối với sinh viên hệ chính quy Trường Đại học Công nghệ GTVT
HIỆU TRƯỞNG
TRƯỜNG ĐẠI HỌC CÔNG NGHỆ GTVT
Căn cứ Nghị quyết số 26/NQ-HĐT ngày 31 tháng 12 năm 2021 của Hội
đồng trường Trường Đại học Công nghệ GTVT về việc ban hành Quy chế tổ
chức và hoạt động của Trường Đại học Công nghệ Giao thông vận tải;
Căn cứ Quyết định số 44/2007/QĐ - BGD&ĐT ngày 15/8/2007 của Bộ
trưởng Bộ Giáo dục và Đào tạo về học bổng khuyến khích học tập đối với học
sinh, sinh viên trong các trường chuyên, trường năng khiếu, các cơ sở giáo dục
đại học và trung cấp chuyên nghiệp thuộc hệ thống giáo dục quốc dân;
Căn cứ Thông tư số 31/2013/TT - BGDĐT ngày 01/8/2013 của Bộ trưởng
Bộ Giáo dục và Đào tạo hướng dẫn sửa đổi, bổ sung Khoản 3 Điều 2 Quyết
định số 44/2007/QĐ – BGD&ĐT ngày 15/8/2007 của Bộ trưởng Bộ Giáo dục và
Đào tạo về HBKKHT đối với học sinh, sinh viên trong các trường chuyên,
trường năng khiếu, các cơ sở giáo dục đại học và trung cấp chuyên nghiệp
thuộc hệ thống giáo dục quốc dân;
Căn cứ Nghị định 84/2020/NĐ -CP ngày 17 tháng 7 năm 2020 của Chính
phủ về việc Quy định chi tiết một số điều của Luật giáo dục;
Theo đề nghị của Trưởng phòng Đào tạo,
QUYẾT ĐỊNH:
Điều 1. Ban hành Quy định xét, cấp học bổng khuyến khích học tập đối
với sinh viên hệ chính quy Trường Đại học Công nghệ Giao thông vận tải.
Điều 2. Quyết định này có hiệu lực kể từ học kỳ I năm học 2024 - 2025.
Các văn bản trước đây trái với Quyết định này đều bị bãi bỏ.$p4030_1$, FALSE),
        ('81dddbb8-c4c2-5964-a9f0-28090c0cf72f'::uuid, '340f30ed-0ea0-5c22-a27f-0b11d4063191'::uuid, 2, $p4030_2$Điều 3. Giám đốc c ác cơ s ở đào tạo, Giám đốc c ác Trung tâm, Trưởng
phòng Đào tạo, Trưở ng các Phòng chứ c năng, c ác Khoa, Viện, Bô ̣ môn và các
đơn vị có liên quan chịu trách nhiệm thi hành Quyết định này./.
Nơi nhận:
- Như Điều 3;
- Hiệu trưởng (để báo cáo);
- Các Phó Hiệu trưởng (để p/h chỉ đạo);
- Đăng website: utt.edu.vn;
- Lưu VT, ĐT.
KT. HIỆU TRƯỞNG
PHÓ HIỆU TRƯỞNG
TS. Nguyễn Văn Lâm$p4030_2$, FALSE),
        ('c52c1172-e8a6-5bc5-b9a5-de52c4a66f8b'::uuid, '340f30ed-0ea0-5c22-a27f-0b11d4063191'::uuid, 3, $p4030_3$BỘ GIAO THÔNG VẬN TẢI
TRƯỜNG ĐẠI HỌC CÔNG NGHỆ GTVT
CỘNG HOÀ XÃ HỘI CHỦ NGHĨA VIỆT NAM
Độc lập - Tự do - Hạnh phúc
QUY ĐỊNH
XÉT, CẤP HỌC BỔNG KHUYẾN KHÍCH HỌC TẬP ĐỐI VỚI SINH VIÊN
HỆ CHÍNH QUY TRƯỜNG ĐẠI HỌC CÔNG NGHỆ GTVT
(Ban hành kèm theo Quyết định số: 4030/QĐ- ĐHCNGTVT ngày 06 tháng 6 năm 2024
của Hiệu Trưởng trường Đại học Công nghệ GTVT)
Điều 1. Đối tượng được xét, cấp học bổng khuyến khích học tập
Quy định này áp dụng đối với sinh viên đang học hệ chính quy tập trung
tại Trường Đại học Công nghệ GTVT. Sinh viên thuộc diện hưởng học bổng
chính sách, diện trợ cấp xã hội, diện chính sách ưu đãi theo quy định hiện hành
nếu đạt kết quả học tập, rèn luyện vào diện được xét, cấp học bổng theo Quy
định này thì vẫn được xét, cấp học bổng khuyến khích học tập (HBKKHT) như
những sinh viên khác.
Đối với sinh viên hệ liên thông chính qui: Nhằm khuyến khích học tập đối
với sinh viên hệ đào tạo liên thông, hằng năm Nhà trường trích một phần quỹ
học bổng khuyến khích học tập cho những sinh viên đạt điểm trung bình chung
học tập (TBCHT) đạt từ 3,60 trở lên, có điểm rèn luyện loại xuất sắc, không vi
phạm kỷ luật trong học kỳ xét học bổng.
Điều 2. Tiêu chuẩn và mức xét, cấp học bổng khuyến khích học tập
Sinh viên đủ điều kiện được xét, cấp HBKKHT khi đạt được các điều
kiện sau đây:
a) Có điểm trung bình chung học tập (TBCHT) đạt loại Khá trở lên;
b) Có điểm TBCHT của học kỳ xét học bổng tính theo kết quả đánh giá
học phần ở lần thi thứ nhất và đạt từ D+ trở lên;
c) Số tín chỉ đăng ký trong kỳ xét tối thiểu 15 tín chỉ trở lên;
d) Có điểm rèn luyện từ loại khá trở lên; Kết quả rèn luyện được xác định
theo “Quy chế đánh giá điểm rèn luyện” hiện hành;
e) Không vi phạm kỷ luật từ khiển trách trở lên trong học kỳ xét
HBKKHT.$p4030_3$, FALSE),
        ('ee87fc85-56b6-5355-af70-1ec7b8f4792d'::uuid, '340f30ed-0ea0-5c22-a27f-0b11d4063191'::uuid, 4, $p4030_4$Xếp loại học bổng, tiêu chuẩn xét và mức cấp HBKKHT được cụ thể theo
bảng sau:
Xếp loại
học bổng
Tiêu chuẩn xét
Mức cấp HBKKHT Điểm
TBCHT
Điểm rèn
luyện
1. Học bổng
loại Khá
Đạt từ 2,50
đến 3,19
Đạt loại khá
trở lên
Bằng 100% mức học phí tín chỉ đối với
hệ đào tạo sinh viên đang theo học
nhân với số tín chỉ tính học bổng của
học kỳ.
2. Học bổng
loại Giỏi
Đạt từ 3,20
đến 3,59
Đạt loại tốt
trở lên
Mức học bổng bằng 110% mức học
bổng loại Khá.
3. HB loại
Xuất sắc
Đạt từ 3,60
đến 4,00
Đạt loại Xuất
sắc
Mức học bổng bằng 120% mức học
bổng loại Khá.
HBKKHT được cấp theo từng học kỳ, mỗi học kỳ tương đương 5 tháng
và cấp 10 tháng trong một năm học.
Điều 3. Phương thức xét, cấp HBKKHT
Nhà trường xét HBKKHT theo thứ tự điểm TBCHT (thang điểm 4) từ cao
xuống thấp cho đến hết chỉ tiêu cho từng ngành học, khóa học.
Trong trường hợp điểm TBCHT (thang điểm 4) bằng nhau dẫn đến vượt
chỉ tiêu sẽ xét theo tiêu chí phụ theo thứ tự ưu tiên sau:
a. Sinh viên có số tín chỉ trong học kỳ nhiều hơn;
b. Sinh viên có điểm TBCHT theo thang điểm 10 cao hơn;
c. Sinh viên có điểm rèn luyện tốt hơn.
Trườ ng hợp các thứ tự ưu tiên đều bằng nhau t rình Hiệu trưở ng căn c ứ
thực tế xác định số lượng được cấp HBKKHT.
Điều 4. Quỹ học bổng khuyến khích học tập
Quỹ học bổng khuyến khích học tập được trích từ nguồn thu học phí theo
Quy định hiện hành. Vào đầu năm học, căn cứ vào số lượng sinh viên, học phí
đào tạo, Hiệu trưởng sẽ quyết định phân bổ quỹ học bổng cho từng khóa, ngành,
chương trình đào tạo.
Điều 5. Trách nhiệm thi hành
1. Giáo viên chủ nhiệm:$p4030_4$, FALSE),
        ('975edac0-8960-5646-ae63-20b51101014b'::uuid, '340f30ed-0ea0-5c22-a27f-0b11d4063191'::uuid, 5, $p4030_5$Trong thời gian tối đa 01 tuần kể từ khi bắt đầu học kỳ mới, GVCN nhập
kết quả điểm rèn luyện của sinh viên trong học kỳ xét HBKKHT trên phần mềm
quản lý đào tạo của Nhà trường để làm điều kiện xét HBKKHT cho sinh viên.
2. Phòng Khảo thí và Đảm bảo chất lượng đào tạo:
Trước khi thi kết thúc học phần, yêu cầu giảng viên nhập điểm thành phần
môn học. Đồng thời trong thời gian tối đa 02 tuần kể từ khi kết thúc thi hết học
phần phải nhập điểm thi và chịu trách nhiệm về điểm thi học phần của sinh viên
trên phần mềm quản lý đào tạo.
3. Phòng Đào tạo:
- Căn cứ vào điểm TBCHT và điểm rèn luyện của sinh viên trên hệ thống
quản lý đào tạo, lập danh sách sinh viên đủ điều kiện xét HBKKHT theo tiêu
chuẩn quy định hiện hành và tổng hợp danh sách sinh viên được cấp HBKKHT
trình Hội đồng và Hiệu trưởng phê duyệt.
- Trong thời gian tối đa 03 tuần kể từ khi bắt đầu học kỳ mới, danh sách
sinh viên được cấp HBKKHT được công bố công khai trên bảng tin và trên
website của Nhà trường.
- Sau khi hết hạn nhận phản hồi của sinh viên, chậm nhất sau 03 ngày làm
việc phòng Đào tạo phải trình Hiệu trưởng ký Quyết định cấp HBKKHT cho
sinh viên.
4. Phòng Tài chính - Kế toán:
- Căn cứ quỹ HBKKHT, đầu năm học phối hợp với Đào tạo phân bổ quỹ
HBKKHT về từng Khoa, Viện cho từng ngành học.
- Căn cứ vào quyết định cấp HBKKHT thực hiện việc chi trả học bổng
cho sinh viên theo quy định hiện hành.
- Việc chi trả học bổng cho sinh viên được trả vào tài khoản ngân hàng
của sinh viên chậm nhất 01 tuần sau khi có Quyết định phê duyệt của Hiệu
trưởng.
5. Đối với sinh viên:
- Mọi ý kiến thắc mắc về danh sách được cấp HBKKHT cần phản ánh kịp
thời về Phòng Đào tạo trong thời gian không quá 01 tuần sau khi Nhà trường
công bố danh sách sinh viên được cấp HBKKHT.$p4030_5$, FALSE),
        ('d9919b59-7f18-5385-8694-e3e0a1ace58f'::uuid, '340f30ed-0ea0-5c22-a27f-0b11d4063191'::uuid, 6, $p4030_6$- Những sinh viên đã được cấp HBKKHT mà bị tố giác đã gian lận trong
thi, kiểm tra, trong kê khai đánh giá kết quả rèn luyện để được cấp HBKKHT thì
sẽ bị thu hồi HBKKHT trong học kỳ được cấp.
Điều 6. Hiệu lực thi hành
Quy định này có hiệu lực kể từ học kỳ I năm học 2024 - 2025. Các văn
bản trước đây trái với Quy định này đều bị bãi bỏ.
Trong quá trình thực hiện nếu có vướng mắc phát sinh cần điều chỉnh, các
đơn vị kịp thời phản ánh về phòng Đào tạo để tổng hợp báo cáo Hiệu trưởng
xem xét, sửa đổi, bổ sung cho phù hợp.. KT. HIỆU TRƯỞNG
PHÓ HIỆU TRƯỞNG
TS. Nguyễn Văn Lâm$p4030_6$, FALSE);

    INSERT INTO public.doan_tai_lieu (
        ma_doan, phien_ban_id, trang_id, thu_tu_doan, noi_dung, so_trang, duong_dan_tieu_de, so_luong_token, faiss_id
    ) VALUES
        ('c9e525ae-dd24-5428-8d8e-897b1eca8fc3'::uuid, '340f30ed-0ea0-5c22-a27f-0b11d4063191'::uuid, '73475b06-087d-5432-9d85-877642372be4'::uuid, 1, $p4030_1$BỘ GIAO THÔNG VẬN TẢI
TRƯỜNG ĐẠI HỌC CÔNG NGHỆ GTVT
CỘNG HOÀ XÃ HỘI CHỦ NGHĨA VIỆT NAM
Độc lập - Tự do - Hạnh phúc
Số: 4030/QĐ- ĐHCNGTVT Hà Nội, ngày 06 tháng 6 năm 2024
QUYẾT ĐỊNH
Về việc ban hành Quy định xét, cấp học bổng khuyến khích học tập
đối với sinh viên hệ chính quy Trường Đại học Công nghệ GTVT
HIỆU TRƯỞNG
TRƯỜNG ĐẠI HỌC CÔNG NGHỆ GTVT
Căn cứ Nghị quyết số 26/NQ-HĐT ngày 31 tháng 12 năm 2021 của Hội
đồng trường Trường Đại học Công nghệ GTVT về việc ban hành Quy chế tổ
chức và hoạt động của Trường Đại học Công nghệ Giao thông vận tải;
Căn cứ Quyết định số 44/2007/QĐ - BGD&ĐT ngày 15/8/2007 của Bộ
trưởng Bộ Giáo dục và Đào tạo về học bổng khuyến khích học tập đối với học
sinh, sinh viên trong các trường chuyên, trường năng khiếu, các cơ sở giáo dục
đại học và trung cấp chuyên nghiệp thuộc hệ thống giáo dục quốc dân;
Căn cứ Thông tư số 31/2013/TT - BGDĐT ngày 01/8/2013 của Bộ trưởng
Bộ Giáo dục và Đào tạo hướng dẫn sửa đổi, bổ sung Khoản 3 Điều 2 Quyết
định số 44/2007/QĐ – BGD&ĐT ngày 15/8/2007 của Bộ trưởng Bộ Giáo dục và
Đào tạo về HBKKHT đối với học sinh, sinh viên trong các trường chuyên,
trường năng khiếu, các cơ sở giáo dục đại học và trung cấp chuyên nghiệp
thuộc hệ thống giáo dục quốc dân;
Căn cứ Nghị định 84/2020/NĐ -CP ngày 17 tháng 7 năm 2020 của Chính
phủ về việc Quy định chi tiết một số điều của Luật giáo dục;
Theo đề nghị của Trưởng phòng Đào tạo,
QUYẾT ĐỊNH:
Điều 1. Ban hành Quy định xét, cấp học bổng khuyến khích học tập đối
với sinh viên hệ chính quy Trường Đại học Công nghệ Giao thông vận tải.
Điều 2. Quyết định này có hiệu lực kể từ học kỳ I năm học 2024 - 2025.
Các văn bản trước đây trái với Quyết định này đều bị bãi bỏ.$p4030_1$, 1, 'Quy định xét, cấp HBKKHT 4030/QĐ-ĐHCNGTVT > Trang 1', 356, NULL),
        ('8cc8f8d8-8cee-5a40-9caa-33c6a781d5a1'::uuid, '340f30ed-0ea0-5c22-a27f-0b11d4063191'::uuid, '81dddbb8-c4c2-5964-a9f0-28090c0cf72f'::uuid, 2, $p4030_2$Điều 3. Giám đốc c ác cơ s ở đào tạo, Giám đốc c ác Trung tâm, Trưởng
phòng Đào tạo, Trưở ng các Phòng chứ c năng, c ác Khoa, Viện, Bô ̣ môn và các
đơn vị có liên quan chịu trách nhiệm thi hành Quyết định này./.
Nơi nhận:
- Như Điều 3;
- Hiệu trưởng (để báo cáo);
- Các Phó Hiệu trưởng (để p/h chỉ đạo);
- Đăng website: utt.edu.vn;
- Lưu VT, ĐT.
KT. HIỆU TRƯỞNG
PHÓ HIỆU TRƯỞNG
TS. Nguyễn Văn Lâm$p4030_2$, 2, 'Quy định xét, cấp HBKKHT 4030/QĐ-ĐHCNGTVT > Trang 2', 89, NULL),
        ('f690d9e4-978e-56a9-918d-434fb9052b2c'::uuid, '340f30ed-0ea0-5c22-a27f-0b11d4063191'::uuid, 'c52c1172-e8a6-5bc5-b9a5-de52c4a66f8b'::uuid, 3, $p4030_3$BỘ GIAO THÔNG VẬN TẢI
TRƯỜNG ĐẠI HỌC CÔNG NGHỆ GTVT
CỘNG HOÀ XÃ HỘI CHỦ NGHĨA VIỆT NAM
Độc lập - Tự do - Hạnh phúc
QUY ĐỊNH
XÉT, CẤP HỌC BỔNG KHUYẾN KHÍCH HỌC TẬP ĐỐI VỚI SINH VIÊN
HỆ CHÍNH QUY TRƯỜNG ĐẠI HỌC CÔNG NGHỆ GTVT
(Ban hành kèm theo Quyết định số: 4030/QĐ- ĐHCNGTVT ngày 06 tháng 6 năm 2024
của Hiệu Trưởng trường Đại học Công nghệ GTVT)
Điều 1. Đối tượng được xét, cấp học bổng khuyến khích học tập
Quy định này áp dụng đối với sinh viên đang học hệ chính quy tập trung
tại Trường Đại học Công nghệ GTVT. Sinh viên thuộc diện hưởng học bổng
chính sách, diện trợ cấp xã hội, diện chính sách ưu đãi theo quy định hiện hành
nếu đạt kết quả học tập, rèn luyện vào diện được xét, cấp học bổng theo Quy
định này thì vẫn được xét, cấp học bổng khuyến khích học tập (HBKKHT) như
những sinh viên khác.
Đối với sinh viên hệ liên thông chính qui: Nhằm khuyến khích học tập đối
với sinh viên hệ đào tạo liên thông, hằng năm Nhà trường trích một phần quỹ
học bổng khuyến khích học tập cho những sinh viên đạt điểm trung bình chung
học tập (TBCHT) đạt từ 3,60 trở lên, có điểm rèn luyện loại xuất sắc, không vi
phạm kỷ luật trong học kỳ xét học bổng.
Điều 2. Tiêu chuẩn và mức xét, cấp học bổng khuyến khích học tập
Sinh viên đủ điều kiện được xét, cấp HBKKHT khi đạt được các điều
kiện sau đây:
a) Có điểm trung bình chung học tập (TBCHT) đạt loại Khá trở lên;
b) Có điểm TBCHT của học kỳ xét học bổng tính theo kết quả đánh giá
học phần ở lần thi thứ nhất và đạt từ D+ trở lên;
c) Số tín chỉ đăng ký trong kỳ xét tối thiểu 15 tín chỉ trở lên;
d) Có điểm rèn luyện từ loại khá trở lên; Kết quả rèn luyện được xác định
theo “Quy chế đánh giá điểm rèn luyện” hiện hành;
e) Không vi phạm kỷ luật từ khiển trách trở lên trong học kỳ xét
HBKKHT.$p4030_3$, 3, 'Quy định xét, cấp HBKKHT 4030/QĐ-ĐHCNGTVT > Trang 3', 375, NULL),
        ('abc27de6-0bc9-5791-8179-4ce784dd953a'::uuid, '340f30ed-0ea0-5c22-a27f-0b11d4063191'::uuid, 'ee87fc85-56b6-5355-af70-1ec7b8f4792d'::uuid, 4, $p4030_4$Xếp loại học bổng, tiêu chuẩn xét và mức cấp HBKKHT được cụ thể theo
bảng sau:
Xếp loại
học bổng
Tiêu chuẩn xét
Mức cấp HBKKHT Điểm
TBCHT
Điểm rèn
luyện
1. Học bổng
loại Khá
Đạt từ 2,50
đến 3,19
Đạt loại khá
trở lên
Bằng 100% mức học phí tín chỉ đối với
hệ đào tạo sinh viên đang theo học
nhân với số tín chỉ tính học bổng của
học kỳ.
2. Học bổng
loại Giỏi
Đạt từ 3,20
đến 3,59
Đạt loại tốt
trở lên
Mức học bổng bằng 110% mức học
bổng loại Khá.
3. HB loại
Xuất sắc
Đạt từ 3,60
đến 4,00
Đạt loại Xuất
sắc
Mức học bổng bằng 120% mức học
bổng loại Khá.
HBKKHT được cấp theo từng học kỳ, mỗi học kỳ tương đương 5 tháng
và cấp 10 tháng trong một năm học.
Điều 3. Phương thức xét, cấp HBKKHT
Nhà trường xét HBKKHT theo thứ tự điểm TBCHT (thang điểm 4) từ cao
xuống thấp cho đến hết chỉ tiêu cho từng ngành học, khóa học.
Trong trường hợp điểm TBCHT (thang điểm 4) bằng nhau dẫn đến vượt
chỉ tiêu sẽ xét theo tiêu chí phụ theo thứ tự ưu tiên sau:
a. Sinh viên có số tín chỉ trong học kỳ nhiều hơn;
b. Sinh viên có điểm TBCHT theo thang điểm 10 cao hơn;
c. Sinh viên có điểm rèn luyện tốt hơn.
Trườ ng hợp các thứ tự ưu tiên đều bằng nhau t rình Hiệu trưở ng căn c ứ
thực tế xác định số lượng được cấp HBKKHT.
Điều 4. Quỹ học bổng khuyến khích học tập
Quỹ học bổng khuyến khích học tập được trích từ nguồn thu học phí theo
Quy định hiện hành. Vào đầu năm học, căn cứ vào số lượng sinh viên, học phí
đào tạo, Hiệu trưởng sẽ quyết định phân bổ quỹ học bổng cho từng khóa, ngành,
chương trình đào tạo.
Điều 5. Trách nhiệm thi hành
1. Giáo viên chủ nhiệm:$p4030_4$, 4, 'Quy định xét, cấp HBKKHT 4030/QĐ-ĐHCNGTVT > Trang 4', 340, NULL),
        ('0da0dae6-b3c0-545a-b96e-de4897501054'::uuid, '340f30ed-0ea0-5c22-a27f-0b11d4063191'::uuid, '975edac0-8960-5646-ae63-20b51101014b'::uuid, 5, $p4030_5$Trong thời gian tối đa 01 tuần kể từ khi bắt đầu học kỳ mới, GVCN nhập
kết quả điểm rèn luyện của sinh viên trong học kỳ xét HBKKHT trên phần mềm
quản lý đào tạo của Nhà trường để làm điều kiện xét HBKKHT cho sinh viên.
2. Phòng Khảo thí và Đảm bảo chất lượng đào tạo:
Trước khi thi kết thúc học phần, yêu cầu giảng viên nhập điểm thành phần
môn học. Đồng thời trong thời gian tối đa 02 tuần kể từ khi kết thúc thi hết học
phần phải nhập điểm thi và chịu trách nhiệm về điểm thi học phần của sinh viên
trên phần mềm quản lý đào tạo.
3. Phòng Đào tạo:
- Căn cứ vào điểm TBCHT và điểm rèn luyện của sinh viên trên hệ thống
quản lý đào tạo, lập danh sách sinh viên đủ điều kiện xét HBKKHT theo tiêu
chuẩn quy định hiện hành và tổng hợp danh sách sinh viên được cấp HBKKHT
trình Hội đồng và Hiệu trưởng phê duyệt.
- Trong thời gian tối đa 03 tuần kể từ khi bắt đầu học kỳ mới, danh sách
sinh viên được cấp HBKKHT được công bố công khai trên bảng tin và trên
website của Nhà trường.
- Sau khi hết hạn nhận phản hồi của sinh viên, chậm nhất sau 03 ngày làm
việc phòng Đào tạo phải trình Hiệu trưởng ký Quyết định cấp HBKKHT cho
sinh viên.
4. Phòng Tài chính - Kế toán:
- Căn cứ quỹ HBKKHT, đầu năm học phối hợp với Đào tạo phân bổ quỹ
HBKKHT về từng Khoa, Viện cho từng ngành học.
- Căn cứ vào quyết định cấp HBKKHT thực hiện việc chi trả học bổng
cho sinh viên theo quy định hiện hành.
- Việc chi trả học bổng cho sinh viên được trả vào tài khoản ngân hàng
của sinh viên chậm nhất 01 tuần sau khi có Quyết định phê duyệt của Hiệu
trưởng.
5. Đối với sinh viên:
- Mọi ý kiến thắc mắc về danh sách được cấp HBKKHT cần phản ánh kịp
thời về Phòng Đào tạo trong thời gian không quá 01 tuần sau khi Nhà trường
công bố danh sách sinh viên được cấp HBKKHT.$p4030_5$, 5, 'Quy định xét, cấp HBKKHT 4030/QĐ-ĐHCNGTVT > Trang 5', 381, NULL),
        ('b4e3e378-c41b-5ba4-9ceb-9c1f30af738b'::uuid, '340f30ed-0ea0-5c22-a27f-0b11d4063191'::uuid, 'd9919b59-7f18-5385-8694-e3e0a1ace58f'::uuid, 6, $p4030_6$- Những sinh viên đã được cấp HBKKHT mà bị tố giác đã gian lận trong
thi, kiểm tra, trong kê khai đánh giá kết quả rèn luyện để được cấp HBKKHT thì
sẽ bị thu hồi HBKKHT trong học kỳ được cấp.
Điều 6. Hiệu lực thi hành
Quy định này có hiệu lực kể từ học kỳ I năm học 2024 - 2025. Các văn
bản trước đây trái với Quy định này đều bị bãi bỏ.
Trong quá trình thực hiện nếu có vướng mắc phát sinh cần điều chỉnh, các
đơn vị kịp thời phản ánh về phòng Đào tạo để tổng hợp báo cáo Hiệu trưởng
xem xét, sửa đổi, bổ sung cho phù hợp.. KT. HIỆU TRƯỞNG
PHÓ HIỆU TRƯỞNG
TS. Nguyễn Văn Lâm$p4030_6$, 6, 'Quy định xét, cấp HBKKHT 4030/QĐ-ĐHCNGTVT > Trang 6', 130, NULL);

    INSERT INTO public.tai_lieu_chu_de (ma_tai_lieu, ma_chu_de) VALUES (v_tl_4030, 'HOC_PHI_HOC_BONG');
    INSERT INTO public.tai_lieu_doi_tuong (ma_tai_lieu, ma_doi_tuong) VALUES (v_tl_4030, 'SINH_VIEN');

    INSERT INTO audit_ops.audit_d5_created_doc_objects (run_id, object_table, object_id) VALUES
        (v_run_id, 'tai_lieu', '76b2cd94-37c7-5fbd-8b98-7d9a3619bead'),
        (v_run_id, 'phien_ban_tai_lieu', '340f30ed-0ea0-5c22-a27f-0b11d4063191'),
        (v_run_id, 'trang_tai_lieu', '73475b06-087d-5432-9d85-877642372be4'),
        (v_run_id, 'trang_tai_lieu', '81dddbb8-c4c2-5964-a9f0-28090c0cf72f'),
        (v_run_id, 'trang_tai_lieu', 'c52c1172-e8a6-5bc5-b9a5-de52c4a66f8b'),
        (v_run_id, 'trang_tai_lieu', 'ee87fc85-56b6-5355-af70-1ec7b8f4792d'),
        (v_run_id, 'trang_tai_lieu', '975edac0-8960-5646-ae63-20b51101014b'),
        (v_run_id, 'trang_tai_lieu', 'd9919b59-7f18-5385-8694-e3e0a1ace58f'),
        (v_run_id, 'doan_tai_lieu', 'c9e525ae-dd24-5428-8d8e-897b1eca8fc3'),
        (v_run_id, 'doan_tai_lieu', '8cc8f8d8-8cee-5a40-9caa-33c6a781d5a1'),
        (v_run_id, 'doan_tai_lieu', 'f690d9e4-978e-56a9-918d-434fb9052b2c'),
        (v_run_id, 'doan_tai_lieu', 'abc27de6-0bc9-5791-8179-4ce784dd953a'),
        (v_run_id, 'doan_tai_lieu', '0da0dae6-b3c0-545a-b96e-de4897501054'),
        (v_run_id, 'doan_tai_lieu', 'b4e3e378-c41b-5ba4-9ceb-9c1f30af738b'),
        (v_run_id, 'tai_lieu_chu_de', '76b2cd94-37c7-5fbd-8b98-7d9a3619bead:HOC_PHI_HOC_BONG'),
        (v_run_id, 'tai_lieu_doi_tuong', '76b2cd94-37c7-5fbd-8b98-7d9a3619bead:SINH_VIEN');

    INSERT INTO public.tep_tai_lieu (
        ma_tep, phien_ban_id, ten_tep_goc, loai_tep, duong_dan_luu, kich_thuoc_bytes, ma_bam_sha256
    ) VALUES (
        v_tep_4030, v_pb_4030, 'QD_4030_2024_UTT_Hoc_bong_KKHT.pdf', 'pdf', 'du_lieu/QUYET_DINH_4030_QD_DHCNGTVT.pdf', v_bytes_4030, v_sha_4030
    );
    GET DIAGNOSTICS v_ins_tep_cnt = ROW_COUNT;
    IF v_ins_tep_cnt <> 1 THEN
        RAISE EXCEPTION 'ABORT_D5_INSERT_TEP_COUNT: %', v_ins_tep_cnt;
    END IF;

    INSERT INTO audit_ops.audit_created_files (
        run_id, ma_tep, phien_ban_id, ma_bam_sha256, kich_thuoc_bytes, duong_dan_luu
    ) VALUES (
        v_run_id, v_tep_4030, v_pb_4030, v_sha_4030, v_bytes_4030, 'du_lieu/QUYET_DINH_4030_QD_DHCNGTVT.pdf'
    );

    -- 2. Delete the 4 old 512 links of the 4 target HBKKHT Q&As ONLY
    DELETE FROM public.hoi_dap_nguon
     WHERE ma_lien_ket = ANY (ARRAY['60ce98ea-21af-4d3b-8ae7-70d9905a6dad'::uuid, '58b70c5a-eb7d-4183-9de9-6d0a754aeacb'::uuid, 'df8a6c94-f38e-4ff1-bfd7-f1429261f1d3'::uuid, '8554ee0f-dbfe-4fb5-bc82-89a50677e2eb'::uuid])
       AND tai_lieu_id = v_old_512_tl;
    GET DIAGNOSTICS v_del_old_cnt = ROW_COUNT;
    IF v_del_old_cnt <> 4 THEN
        RAISE EXCEPTION 'ABORT_D5_DELETE_OLD_512_COUNT: expected 4, got %', v_del_old_cnt;
    END IF;

    -- 3. Update the 4 HBKKHT Q&As with exact 4030/QĐ-ĐHCNGTVT Điều 2 answers
    CREATE TEMP TABLE _d5_qa_updates (
        ma_qa UUID,
        cau_tra_loi_moi TEXT,
        dieu_khoan_moi VARCHAR,
        so_trang_moi INT
    ) ON COMMIT DROP;

    INSERT INTO _d5_qa_updates VALUES
        ('22ab2d84-71df-4be4-ba03-455f87f957c3'::uuid, $qa_1$Không. Theo Điều 2 Quy định xét, cấp học bổng khuyến khích học tập ban hành kèm Quyết định 4030/QĐ-ĐHCNGTVT (áp dụng đối với sinh viên hệ chính quy tập trung từ học kỳ I năm học 2024 - 2025), sinh viên đủ điều kiện xét học bổng phải có điểm TBCHT của học kỳ xét tính theo kết quả đánh giá học phần ở lần thi thứ nhất đạt từ D+ trở lên và không vi phạm kỷ luật từ khiển trách trở lên trong học kỳ xét HBKKHT (đồng thời đạt TBCHT từ loại Khá trở lên, đăng ký tối thiểu 15 tín chỉ và có điểm rèn luyện từ loại khá trở lên). Do đó, sinh viên có học phần bị điểm F hoặc bị kỷ luật từ khiển trách trở lên sẽ không đủ điều kiện xét cấp HBKKHT.$qa_1$, 'Điều 2', 3),
        ('baec2afa-4ffd-43ce-92ed-3cf0b61618ac'::uuid, $qa_2$Theo Điều 2 Quy định xét, cấp học bổng khuyến khích học tập ban hành kèm Quyết định 4030/QĐ-ĐHCNGTVT (hiệu lực từ học kỳ I năm học 2024 - 2025, áp dụng cho sinh viên hệ chính quy tập trung), tiêu chuẩn đạt học bổng loại Khá gồm: điểm TBCHT đạt từ 2,50 đến 3,19 (thang điểm 4) và điểm rèn luyện đạt loại khá trở lên; đồng thời kết quả đánh giá học phần ở lần thi thứ nhất đạt từ D+ trở lên, số tín chỉ đăng ký trong kỳ xét tối thiểu 15 tín chỉ trở lên và không vi phạm kỷ luật từ khiển trách trở lên trong học kỳ xét HBKKHT.$qa_2$, 'Điều 2', 4),
        ('e00f0bf3-70aa-4128-bb77-7592742da8cc'::uuid, $qa_3$Theo Điều 2 Quy định xét, cấp học bổng khuyến khích học tập ban hành kèm Quyết định 4030/QĐ-ĐHCNGTVT (hiệu lực từ học kỳ I năm học 2024 - 2025, áp dụng cho sinh viên hệ chính quy tập trung), tiêu chuẩn đạt học bổng loại Xuất sắc gồm: điểm TBCHT đạt từ 3,60 đến 4,00 (thang điểm 4) và điểm rèn luyện đạt loại Xuất sắc; đồng thời kết quả đánh giá học phần ở lần thi thứ nhất đạt từ D+ trở lên, số tín chỉ đăng ký trong kỳ xét tối thiểu 15 tín chỉ trở lên và không vi phạm kỷ luật từ khiển trách trở lên trong học kỳ xét HBKKHT.$qa_3$, 'Điều 2', 4),
        ('ef22787d-14cc-49ea-9fce-505134dd2e91'::uuid, $qa_4$Theo Điều 2 Quy định xét, cấp học bổng khuyến khích học tập ban hành kèm Quyết định 4030/QĐ-ĐHCNGTVT (hiệu lực từ học kỳ I năm học 2024 - 2025, áp dụng cho sinh viên hệ chính quy tập trung), tiêu chuẩn đạt học bổng loại Giỏi gồm: điểm TBCHT đạt từ 3,20 đến 3,59 (thang điểm 4) và điểm rèn luyện đạt loại tốt trở lên; đồng thời kết quả đánh giá học phần ở lần thi thứ nhất đạt từ D+ trở lên, số tín chỉ đăng ký trong kỳ xét tối thiểu 15 tín chỉ trở lên và không vi phạm kỷ luật từ khiển trách trở lên trong học kỳ xét HBKKHT.$qa_4$, 'Điều 2', 4);

    UPDATE public.kho_hoi_dap q
       SET cau_tra_loi = u.cau_tra_loi_moi,
           dieu_khoan = u.dieu_khoan_moi,
           so_trang = u.so_trang_moi,
           thoi_gian_cap_nhat = clock_timestamp()
      FROM _d5_qa_updates u
     WHERE q.ma_qa = u.ma_qa;
    GET DIAGNOSTICS v_upd_qa_cnt = ROW_COUNT;
    IF v_upd_qa_cnt <> 4 THEN
        RAISE EXCEPTION 'ABORT_D5_UPDATE_QA_COUNT: expected 4, got %', v_upd_qa_cnt;
    END IF;

    -- 4. Insert 12 grounded 4030 page links and log created link IDs
    CREATE TEMP TABLE _d5_new_links (
        ma_lien_ket UUID,
        qa_id UUID,
        tai_lieu_id UUID,
        phien_ban_id UUID,
        doan_id UUID,
        so_hieu_van_ban VARCHAR,
        ten_van_ban VARCHAR
    ) ON COMMIT DROP;

    INSERT INTO _d5_new_links VALUES
        ('ecf30ade-2325-593f-bca0-d4ef82bdcc64'::uuid, '22ab2d84-71df-4be4-ba03-455f87f957c3'::uuid, '76b2cd94-37c7-5fbd-8b98-7d9a3619bead'::uuid, '340f30ed-0ea0-5c22-a27f-0b11d4063191'::uuid, 'f690d9e4-978e-56a9-918d-434fb9052b2c'::uuid, '4030/QĐ-ĐHCNGTVT', $td$Quy định xét, cấp học bổng khuyến khích học tập đối với sinh viên hệ chính quy Trường Đại học Công nghệ GTVT$td$),
        ('d2e49582-cf80-53df-8741-74d7176cd53b'::uuid, '22ab2d84-71df-4be4-ba03-455f87f957c3'::uuid, '76b2cd94-37c7-5fbd-8b98-7d9a3619bead'::uuid, '340f30ed-0ea0-5c22-a27f-0b11d4063191'::uuid, 'abc27de6-0bc9-5791-8179-4ce784dd953a'::uuid, '4030/QĐ-ĐHCNGTVT', $td$Quy định xét, cấp học bổng khuyến khích học tập đối với sinh viên hệ chính quy Trường Đại học Công nghệ GTVT$td$),
        ('60852d05-4647-5342-8956-445a1656b9bc'::uuid, '22ab2d84-71df-4be4-ba03-455f87f957c3'::uuid, '76b2cd94-37c7-5fbd-8b98-7d9a3619bead'::uuid, '340f30ed-0ea0-5c22-a27f-0b11d4063191'::uuid, 'b4e3e378-c41b-5ba4-9ceb-9c1f30af738b'::uuid, '4030/QĐ-ĐHCNGTVT', $td$Quy định xét, cấp học bổng khuyến khích học tập đối với sinh viên hệ chính quy Trường Đại học Công nghệ GTVT$td$),
        ('364b8d8c-6d36-5e3c-ba09-9609d918b2c7'::uuid, 'baec2afa-4ffd-43ce-92ed-3cf0b61618ac'::uuid, '76b2cd94-37c7-5fbd-8b98-7d9a3619bead'::uuid, '340f30ed-0ea0-5c22-a27f-0b11d4063191'::uuid, 'abc27de6-0bc9-5791-8179-4ce784dd953a'::uuid, '4030/QĐ-ĐHCNGTVT', $td$Quy định xét, cấp học bổng khuyến khích học tập đối với sinh viên hệ chính quy Trường Đại học Công nghệ GTVT$td$),
        ('e2d8cbd1-9924-555b-a166-f580769fa828'::uuid, 'baec2afa-4ffd-43ce-92ed-3cf0b61618ac'::uuid, '76b2cd94-37c7-5fbd-8b98-7d9a3619bead'::uuid, '340f30ed-0ea0-5c22-a27f-0b11d4063191'::uuid, 'f690d9e4-978e-56a9-918d-434fb9052b2c'::uuid, '4030/QĐ-ĐHCNGTVT', $td$Quy định xét, cấp học bổng khuyến khích học tập đối với sinh viên hệ chính quy Trường Đại học Công nghệ GTVT$td$),
        ('27ae98b6-f56f-526f-916d-2f5a64a54fe0'::uuid, 'baec2afa-4ffd-43ce-92ed-3cf0b61618ac'::uuid, '76b2cd94-37c7-5fbd-8b98-7d9a3619bead'::uuid, '340f30ed-0ea0-5c22-a27f-0b11d4063191'::uuid, 'b4e3e378-c41b-5ba4-9ceb-9c1f30af738b'::uuid, '4030/QĐ-ĐHCNGTVT', $td$Quy định xét, cấp học bổng khuyến khích học tập đối với sinh viên hệ chính quy Trường Đại học Công nghệ GTVT$td$),
        ('f3705f86-a3fa-5a57-a908-ec257c56fae8'::uuid, 'e00f0bf3-70aa-4128-bb77-7592742da8cc'::uuid, '76b2cd94-37c7-5fbd-8b98-7d9a3619bead'::uuid, '340f30ed-0ea0-5c22-a27f-0b11d4063191'::uuid, 'abc27de6-0bc9-5791-8179-4ce784dd953a'::uuid, '4030/QĐ-ĐHCNGTVT', $td$Quy định xét, cấp học bổng khuyến khích học tập đối với sinh viên hệ chính quy Trường Đại học Công nghệ GTVT$td$),
        ('7bc20502-c8a6-5544-a4e7-e35959455423'::uuid, 'e00f0bf3-70aa-4128-bb77-7592742da8cc'::uuid, '76b2cd94-37c7-5fbd-8b98-7d9a3619bead'::uuid, '340f30ed-0ea0-5c22-a27f-0b11d4063191'::uuid, 'f690d9e4-978e-56a9-918d-434fb9052b2c'::uuid, '4030/QĐ-ĐHCNGTVT', $td$Quy định xét, cấp học bổng khuyến khích học tập đối với sinh viên hệ chính quy Trường Đại học Công nghệ GTVT$td$),
        ('b8796c56-8687-5432-8dd0-2945f7ad30ae'::uuid, 'e00f0bf3-70aa-4128-bb77-7592742da8cc'::uuid, '76b2cd94-37c7-5fbd-8b98-7d9a3619bead'::uuid, '340f30ed-0ea0-5c22-a27f-0b11d4063191'::uuid, 'b4e3e378-c41b-5ba4-9ceb-9c1f30af738b'::uuid, '4030/QĐ-ĐHCNGTVT', $td$Quy định xét, cấp học bổng khuyến khích học tập đối với sinh viên hệ chính quy Trường Đại học Công nghệ GTVT$td$),
        ('62a6c953-82a9-5ebc-b780-a3b405171e3b'::uuid, 'ef22787d-14cc-49ea-9fce-505134dd2e91'::uuid, '76b2cd94-37c7-5fbd-8b98-7d9a3619bead'::uuid, '340f30ed-0ea0-5c22-a27f-0b11d4063191'::uuid, 'abc27de6-0bc9-5791-8179-4ce784dd953a'::uuid, '4030/QĐ-ĐHCNGTVT', $td$Quy định xét, cấp học bổng khuyến khích học tập đối với sinh viên hệ chính quy Trường Đại học Công nghệ GTVT$td$),
        ('cde8a436-28d4-51a5-8ceb-0c405f17fd19'::uuid, 'ef22787d-14cc-49ea-9fce-505134dd2e91'::uuid, '76b2cd94-37c7-5fbd-8b98-7d9a3619bead'::uuid, '340f30ed-0ea0-5c22-a27f-0b11d4063191'::uuid, 'f690d9e4-978e-56a9-918d-434fb9052b2c'::uuid, '4030/QĐ-ĐHCNGTVT', $td$Quy định xét, cấp học bổng khuyến khích học tập đối với sinh viên hệ chính quy Trường Đại học Công nghệ GTVT$td$),
        ('15117418-585e-58fb-8dd0-22c31631d703'::uuid, 'ef22787d-14cc-49ea-9fce-505134dd2e91'::uuid, '76b2cd94-37c7-5fbd-8b98-7d9a3619bead'::uuid, '340f30ed-0ea0-5c22-a27f-0b11d4063191'::uuid, 'b4e3e378-c41b-5ba4-9ceb-9c1f30af738b'::uuid, '4030/QĐ-ĐHCNGTVT', $td$Quy định xét, cấp học bổng khuyến khích học tập đối với sinh viên hệ chính quy Trường Đại học Công nghệ GTVT$td$);

    WITH ins AS (
        INSERT INTO public.hoi_dap_nguon (
            ma_lien_ket, qa_id, tai_lieu_id, phien_ban_id, doan_id, so_hieu_van_ban, ten_van_ban
        )
        SELECT ma_lien_ket, qa_id, tai_lieu_id, phien_ban_id, doan_id, so_hieu_van_ban, ten_van_ban
          FROM _d5_new_links
        RETURNING ma_lien_ket, qa_id, tai_lieu_id, phien_ban_id, doan_id, so_hieu_van_ban, ten_van_ban
    )
    INSERT INTO audit_ops.audit_created_links (
        run_id, ma_lien_ket, qa_id, tai_lieu_id, phien_ban_id, doan_id, so_hieu_van_ban, ten_van_ban
    )
    SELECT v_run_id, ma_lien_ket, qa_id, tai_lieu_id, phien_ban_id, doan_id, so_hieu_van_ban, ten_van_ban
      FROM ins;
    GET DIAGNOSTICS v_ins_lk_cnt = ROW_COUNT;
    IF v_ins_lk_cnt <> 12 THEN
        RAISE EXCEPTION 'ABORT_D5_INSERT_LINKS_COUNT: expected 12, got %', v_ins_lk_cnt;
    END IF;

    INSERT INTO audit_ops.audit_events (
        run_id, approval_id, event_type, actor_user, affected_rows, total_links_after, note
    ) VALUES (
        v_run_id, v_approval_id, 'APPLY', session_user, 37, v_pre_links - 4 + 12,
        'PHASE2C_D5_4030_APPLY: +1 doc +1 ver +6 pages +6 chunks +2 maps +1 tep +12 links -4 old_512 +4 Q&A updates'
    );
END $$;

COMMIT;
