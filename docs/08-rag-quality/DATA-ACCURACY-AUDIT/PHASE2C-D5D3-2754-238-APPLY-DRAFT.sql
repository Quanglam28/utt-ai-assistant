-- ============================================================================
-- PHASE2C-D5D3-2754-238-APPLY-DRAFT.sql (DRAFT FOR ISOLATED 5438 VERIFICATION)
-- Ingests official 2754/QĐ-ĐHCNGTVT (16/04/2024, 11 clean BM25 chunks, 0 2677)
-- and 238/2025/NĐ-CP (03/09/2025, 12 PROOFREAD_100PCT_VISUAL_SCAN key chunks),
-- updates ONLY 4 Group A Q&As to answer_final, deletes their 4 old 512 links,
-- and inserts 32 priority-ordered 2754/238 links (net 180 -> 208).
-- QA4_SCOPE_SHA256      : fa346b7168311c1df10cec841b8e12ed56073cc29b50a8778782a7fa06652778
-- PAIRS32_SHA256        : e7fd6c36b64954b74f1cf4286afa09908428a922a03c84d282efdb11751cc82b
-- DEL_LINKS32_SHA256    : c0dc8cdb8da71ca04cdfdaa796075ddeb77ef0084eadc0682861bc00899bce6d
-- OLD_512_LINKS4_SHA256 : fc9ed9831095806660999059cf28065632ec33d1f71d3fb7cf063c477e8ba0a4
-- ============================================================================

BEGIN;

DO $$
DECLARE
    v_approval_id    UUID := NULLIF(trim(coalesce(current_setting('utt.approval_id', true), '')), '')::uuid;
    v_script_sha256  TEXT := lower(trim(coalesce(current_setting('utt.runner_verified_script_sha256', true), '')));
    v_run_id         UUID := gen_random_uuid();
    v_tl_2754        CONSTANT UUID := '1abe8b3b-0119-5bca-8d18-34ab6ba9e0d9';
    v_pb_2754        CONSTANT UUID := '8702788c-42cb-59d4-a4d0-6a01d68608cc';
    v_tep_2754       CONSTANT UUID := '1fe3131b-8387-59db-9dc4-53bb217e801f';
    v_sha_2754       CONSTANT TEXT := '52f61b17eb1702efc471479dfa58706bf611661389d716bf528268af7bbb44de';
    v_bytes_2754     CONSTANT BIGINT := 1788500;
    v_tl_238         CONSTANT UUID := '9ef286c1-0636-51e6-8ca3-f5ff11c9be2e';
    v_pb_238         CONSTANT UUID := '79113b3f-0193-5680-998f-343ae8af22c3';
    v_tep_238        CONSTANT UUID := '5bbcfbba-1ee4-5d08-8445-742110e28ed4';
    v_sha_238        CONSTANT TEXT := 'b9bb871fa524482a1f61d48ba953c0ae5f776326df34292298cf7ce0d2bf5c46';
    v_bytes_238      CONSTANT BIGINT := 1625263;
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
        RAISE EXCEPTION 'ABORT_D5D3_MISSING_RUNNER_BINDING';
    END IF;

    SELECT COUNT(*),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CON_HIEU_LUC'),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CHO_RA_SOAT')
      INTO v_qa_tot, v_qa_act, v_qa_hold
      FROM public.kho_hoi_dap;
    SELECT COUNT(*) INTO v_pre_links FROM public.hoi_dap_nguon;
    SELECT COUNT(*) INTO v_pre_tep FROM public.tep_tai_lieu;
    SELECT COUNT(*) INTO v_pre_tl FROM public.tai_lieu;

    IF v_qa_tot <> 150 OR v_qa_act <> 125 OR v_qa_hold <> 25 OR v_pre_links <> 180 OR v_pre_tep <> 2 OR v_pre_tl <> 30 THEN
        RAISE EXCEPTION 'ABORT_D5D3_PRECONDITION_BASELINE: tot=% act=% hold=% lnks=% tep=% tl=%',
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
           v_pre_links, 4, 32, v_pre_links - 4 + 32
      FROM audit_ops.approved_releases r
     WHERE r.approval_id = v_approval_id;

    -- Snapshot before-images (4 Group A Q&As + 4 old 512 links)
    INSERT INTO audit_ops.audit_before_image_qa_v2 (
        run_id, ma_qa, cau_hoi, cau_tra_loi, dieu_khoan, so_trang,
        trang_thai_xac_minh, trang_thai_hieu_luc, pham_vi_truy_cap, la_thu_nghiem, thoi_gian_cap_nhat
    )
    SELECT v_run_id, q.ma_qa, q.cau_hoi, q.cau_tra_loi, q.dieu_khoan, q.so_trang,
           q.trang_thai_xac_minh, q.trang_thai_hieu_luc, q.pham_vi_truy_cap, q.la_thu_nghiem, q.thoi_gian_cap_nhat
      FROM public.kho_hoi_dap q
     WHERE q.ma_qa = ANY (ARRAY['0075b5f1-8805-4135-bf91-a815185d060f'::uuid, '1d0f9096-5811-4cf0-8512-84677b17b405'::uuid, '3a260751-0691-4ad7-ac56-071326596a3c'::uuid, 'cc86bb2f-d66d-48c5-b533-c6d4b9dd1a7a'::uuid]);

    INSERT INTO audit_ops.audit_before_image_links (
        run_id, ma_lien_ket, qa_id, tai_lieu_id, phien_ban_id, doan_id, so_hieu_van_ban, ten_van_ban
    )
    SELECT v_run_id, h.ma_lien_ket, h.qa_id, h.tai_lieu_id, h.phien_ban_id, h.doan_id, h.so_hieu_van_ban, h.ten_van_ban
      FROM public.hoi_dap_nguon h
     WHERE h.ma_lien_ket = ANY (ARRAY['47a7270d-7fa3-4d3b-ad29-c40dda5d544f'::uuid, '4abfe8af-04c1-4264-a35e-b9aadaf9de7d'::uuid, '6d524316-d3c2-4154-a2d5-ff0bba304329'::uuid, '89370055-1a3a-4537-90d5-71cf5284bad7'::uuid]);

    -- 1. Ingest 2754/QĐ-ĐHCNGTVT & 238/2025/NĐ-CP metadata, versions, pages, chunks, maps, PDF files
    INSERT INTO public.tai_lieu (
        ma_tai_lieu, tieu_de, so_hieu, don_vi_ban_hanh, pham_vi_ap_dung, url_nguon,
        ngay_thu_thap, la_thu_nghiem, pham_vi_truy_cap, da_xoa, nguoi_tao_id
    ) VALUES
        (v_tl_2754, $td2754$Quy định hướng dẫn thực hiện chính sách miễn, giảm học phí và Hỗ trợ chi phí học tập đối với sinh viên Trường Đại học Công nghệ GTVT$td2754$, '2754/QĐ-ĐHCNGTVT', $dv2754$Trường Đại học Công nghệ GTVT$dv2754$, $pv2754$Áp dụng đối với sinh viên Trường Đại học Công nghệ GTVT (ban hành ngày 16/04/2024; phần MGHP thay thế bởi NĐ 238/2025/NĐ-CP từ 03/09/2025)$pv2754$, 'https://utt.edu.vn/uploads/images/site/files/2024/QD_2754_2024_UTT_Mien_giam_hoc_phi.pdf', DATE '2026-12-17', FALSE, 'CONG_KHAI', FALSE, NULL),
        (v_tl_238, $td238$Nghị định quy định về chính sách học phí, miễn, giảm, hỗ trợ học phí, hỗ trợ chi phí học tập và giá dịch vụ trong lĩnh vực giáo dục, đào tạo$td238$, '238/2025/NĐ-CP', $dv238$Chính phủ$dv238$, $pv238$Áp dụng đối với cơ sở giáo dục và người học thuộc hệ thống giáo dục quốc dân từ ngày 03/09/2025 (thay thế NĐ 81/2021/NĐ-CP và NĐ 97/2023/NĐ-CP)$pv238$, 'https://vanban.chinhphu.vn/?pageid=27160&docid=214974', DATE '2026-12-17', FALSE, 'CONG_KHAI', FALSE, NULL);

    INSERT INTO public.phien_ban_tai_lieu (
        ma_phien_ban, tai_lieu_id, nhan_phien_ban, ngay_ban_hanh, ngay_hieu_luc, ngay_het_hieu_luc,
        trang_thai_hieu_luc, trang_thai_xu_ly, nguoi_xac_minh, phien_ban_thay_the_id, ghi_chu
    ) VALUES
        (v_pb_2754, v_tl_2754, '2024.1', DATE '2024-04-16', DATE '2024-04-16', NULL, 'DA_XAC_MINH_HIEU_LUC', 'HOAN_TAT', 'he_thong_staging', NULL, 'Ban hành ngày 16/04/2024; 11 chunk BM25 sạch đã lọc vỏ 2677.'),
        (v_pb_238, v_tl_238, '2025.1', DATE '2025-09-03', DATE '2025-09-03', NULL, 'DA_XAC_MINH_HIEU_LUC', 'HOAN_TAT', 'he_thong_staging', NULL, 'Hiệu lực từ 03/09/2025; 12 chunk trọng yếu PROOFREAD_100PCT_VISUAL_SCAN.');

    INSERT INTO public.trang_tai_lieu (ma_trang, phien_ban_id, so_trang, van_ban_tho, canh_bao_scan) VALUES
        ('217eea0e-5115-50a5-b869-2ddc6072ca61'::uuid, '8702788c-42cb-59d4-a4d0-6a01d68608cc'::uuid, 1, $p2754_1$BỘ GIAO THÔNG VẬN TẢI
TRƯỜNG ĐẠI HỌC CÔNG NGHỆ GTVT
Số: 2754/QĐ-ĐHCNGTVT
CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM
Độc lập – Tự do – Hạnh phúc
Hà Nội, ngày 16 tháng 4 năm 2024
QUYẾT ĐỊNH
Về việc ban hành Quy định hướng dẫn thực hiện chính sách miễn, giảm học phí
và Hỗ trợ chi phí học tập đối với sinh viên Trường Đại học Công nghệ GTVT
HIỆU TRƯỞNG
TRƯỜNG ĐẠI HỌC CÔNG NGHỆ GTVT
Căn cứ Nghị quyết số 26/NQ-HĐT ngày 31 tháng 12 năm 2021 của Hội đồng
trường Trường Đại học Công nghệ GTVT về việc ban hành Quy chế tổ chức và hoạt
động của Trường Đại học Công nghệ Giao thông vận tải;
Căn cứ Nghị định 81/2021/NĐ-CP ngày 27 tháng 8 năm 2021 của Chính phủ quy
định về cơ chế thu, quản lý học phí đối với cơ sở giáo dục thuộc hệ thống giáo dục quốc
dân và chính sách miễn, giảm học phí, hỗ trợ chi phí học tập; giá dịch vụ trong lĩnh vực
giáo dục, đào tạo;
Căn cứ Nghị định 97/2023/NĐ-CP ngày 31 tháng 12 năm 2023 của Chính phủ
về việc sửa đổi, bổ sung một số điều của nghị định số 81/2021/NĐ-CP ngày 27 tháng 8
năm 2021 của chính phủ quy định về cơ chế thu, quản lý học phí đối với cơ sở giáo dục
thuộc hệ thống giáo dục quốc dân và chính sách miễn, giảm học phí, hỗ trợ chi phí học
tập; giá dịch vụ trong lĩnh vực giáo dục, đào tạo;
Căn cứ Thông tư liên tịch số 42/2013/TTLT-BGDĐT-BTC ngày 31 tháng 12 năm
2013 Quy định chính sách về giáo dục đối với người khuyết tật;
Căn cứ Quyết định số 66/2013/QĐ-TTg của Thủ tướng Chính phủ ngày 11 tháng
11 năm 2013 Quy định chính sách hỗ trợ chi phí học tập đối với sinh viên là người dân
tộc thiểu số học tại các cơ sở giáo dục đại học và Thông tư liên tịch số 35/2014/TTLT-BGDĐT-BTC Hướng dẫn thực hiện Quyết định số 66/2013/QĐ-TTg ngày 11 tháng 11
năm 2013 của Thủ tướng Chính phủ Quy định chính sách hỗ trợ chi phí học tập đối với
sinh viên là người dân tộc thiểu số học tại các cơ sở giáo dục đại học.
Theo đề nghị của Trưởng phòng Đào tạo,
QUYẾT ĐỊNH:
Điều 1. Ban hành Quy định hướng dẫn thực hiện chính sách miễn, giảm học phí
và hỗ trợ chi phí học tập đối với sinh viên Trường Đại học Công nghệ Giao thông vận
tải.
Điều 2. Quy định này được thực hiện từ học kỳ I năm học 2024 - 2025. Các Quy
định trước đây trái với Quy định này đều bị bãi bỏ.
Điều 3. Giám đốc các Cơ sở đào tạo, Trưởng phòng Đào tạo, Trưởng các phòng
chức năng, Trưởng các Khoa, Viện, Bộ môn, giảng viên và sinh viên trong toàn trường
căn cứ Quyết định thi hành./.
Nơi nhận:
- Như Điều 3;
- Hiệu trưởng (để báo cáo);
- Các Phó hiệu trưởng (để p/h chỉ đạo);
- Lưu VT, ĐT.
KT. HIỆU TRƯỞNG
PHÓ HIỆU TRƯỞNG
TS. Nguyễn Văn Lâm$p2754_1$, FALSE),
        ('80a4c131-38a8-5572-b91a-e318a9cfe41b'::uuid, '8702788c-42cb-59d4-a4d0-6a01d68608cc'::uuid, 2, $p2754_2$BỘ GIAO THÔNG VẬN TẢI
TRƯỜNG ĐẠI HỌC CÔNG NGHỆ GTVT
CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM
Độc lập – Tự do – Hạnh phúc
QUY ĐỊNH
HƯỚNG DẪN THỰC HIỆN CHÍNH SÁCH MIỄN, GIẢM HỌC PHÍ
VÀ HỖ TRỢ CHI PHÍ HỌC TẬP ĐỐI VỚI SINH VIÊN
TRƯỜNG ĐẠI HỌC CÔNG NGHỆ GTVT
(Ban hành kèm theo Quyết định số 2754/QĐ-ĐHCNGTVT ngày 16 tháng 4 năm 2024
của Hiệu trưởng Trường Đại học Công nghệ GTVT)
CHƯƠNG I
QUY ĐỊNH CHUNG
Điều 1. Phạm vi điều chỉnh
Quy định này quy định về công tác miễn, giảm học phí, hỗ trợ chi phí học
tập; mức miễn, giảm học phí, hỗ trợ chi phí học tập; quy trình thủ tục thực hiện
miễn giảm học phí, hỗ trợ chi phí học tập cho sinh viên đại học hệ chính quy.
Điều 2. Đối tượng áp dụng
- Quy định miễn giảm học phí và Quy định hỗ trợ chi phí học tập cho sinh
viên là người khuyết tật thuộc hộ nghèo hoặc cận nghèo áp dụng đối với tất cả
sinh viên hệ đại học chính quy đang học tập tại Trường Đại học Công nghệ
GTVT.
- Quy định hỗ trợ chi phí học tập áp dụng cho sinh viên là người dân tộc
thuộc hộ nghèo hoặc cận nghèo; không áp dụng đối với sinh viên: cử tuyển, các
đối tượng chính sách được xét tuyển, đào tạo theo địa chỉ, đào tạo liên thông và
văn bằng hai.
- Chính sách học bổng và hỗ trợ phương tiện, đồ dùng học tập áp dụng cho
sinh viên là người khuyết tật thuộc hộ nghèo, hộ cận nghèo.

CHƯƠNG II
CÁC ĐỐI TƯỢNG ĐƯỢC MIỄN, GIẢM HỌC PHÍ
Điều 3. Đối tượng được miễn học phí
1. Người có công với cách mạng và thân nhân người có công với cách
mạng. Cụ thể:
- Sinh viên là con của người hoạt động CM trước ngày 01/01/1945; con của
người hoạt động CM từ ngày 01/01/1945 đến ngày khởi nghĩa tháng 8/1945
- Sinh viên là con của Anh hùng LLVTND; con của AHLĐ trong thời kỳ
kháng chiến
- Sinh viên là con của liệt sỹ
- Sinh viên là con thương binh
- Sinh viên là con bệnh binh
- Sinh viên là con của người được hưởng chính sách như thương binh
- Sinh viên là con của người hoạt động kháng chiến bị nhiễm chất độc hóa
học
- Sinh viên là con của Người hoạt động cách mạng, kháng chiến, bảo vệ Tổ
quốc, làm nghĩa vụ quốc tế bị địch bắt tù, đày; Người hoạt động kháng chiến giải
phóng dân tộc, bảo vệ Tổ quốc, làm nghĩa vụ quốc tế; Người có công giúp đỡ
cách mạng.
2. Sinh viên mồ côi không có nguồn nuôi dưỡng, tuổi không quá 22 (theo
quy định tại khoản 1 Điều 5 Nghị định 20/2021/NĐ-CP ngày 15/3/2021 về chính
sách trợ giúp xã hội đối với đối tượng bảo trợ xã hội).
3. Sinh viên khuyết tật.
4. Sinh viên là người dân tộc thiểu số thuộc hộ nghèo hoặc hộ cận nghèo.
5. Sinh viên là người dân tộc thiểu số rất ít người (La Hủ, La Ha, Pà Thẻn,
Lự, Ngái, Chứt, Lô Lô, Mảng, Cống, Cờ Lao, Bố Y, Si La, Pu Péo, Rơ Măm,
BRâu, Ơ Đu) có hộ khẩu thường trú tại vùng có điều kiện kinh tế – xã hội khó
khăn hoặc vùng đặc biệt khó khăn.$p2754_2$, FALSE),
        ('b65d9f8e-015c-5cf8-a21f-57e3aff16b8d'::uuid, '8702788c-42cb-59d4-a4d0-6a01d68608cc'::uuid, 3, $p2754_3$Điều 4. Đối tượng được giảm 70% học phí
Sinh viên là người dân tộc thiểu số ở thôn/bản đặc biệt khó khăn, xã khu
vực III vùng dân tộc và miền núi, xã đặc biệt khó khăn vùng bãi ngang ven biển
hải đảo. Theo danh mục các văn bản quy định, cụ thể:
- Quyết định 131/QĐ-TTg ngày 25 tháng 01 năm 2017 của Thủ tướng Chính phủ
về việc phê duyệt danh sách xã đặc biệt khó khăn vùng bãi ngang ven biển và hải
đảo giai đoạn 2016 – 2020.
- Quyết định số 861/QĐ-TTg ngày 04 tháng 6 năm 2021 của Thủ tướng Chính
phủ về phê duyệt danh sách các xã khu vực III, khu vực II, khu vực I thuộc vùng
đồng bào dân tộc thiểu số và miền núi giai đoạn 2021 – 2025.
- Các quyết định khác của cơ quan có thẩm quyền sửa đổi, bổ sung hoặc quy định
mới về phê duyệt danh sách các xã đặc biệt khó khăn vùng bãi ngang ven biển và
hải đảo, thôn đặc biệt khó khăn, xã khu vực III vùng dân tộc thiểu số và miền núi
(nếu có).

Điều 5. Đối tượng được giảm 50% học phí
Sinh viên là con cán bộ, công chức, viên chức, công nhân mà cha hoặc mẹ
bị tai nạn lao động hoặc mắc bệnh nghề nghiệp được hưởng trợ cấp thường
xuyên.

CHƯƠNG III
ĐỐI TƯỢNG ĐƯỢC HỖ TRỢ CHI PHÍ HỌC TẬP
Điều 6. Sinh viên là người dân tộc thiểu số thuộc hộ nghèo và hộ cận nghèo.
Chuẩn hộ nghèo và cận nghèo được thực hiện theo quy định của Thủ tướng Chính
phủ phê duyệt theo từng thời kỳ.

CHƯƠNG IV
ĐỐI TƯỢNG ĐƯỢC HƯỞNG CHÍNH SÁCH HỌC BỔNG VÀ HỖ TRỢ
PHƯƠNG TIỆN, ĐỒ DÙNG HỌC TẬP
Điều 7. Sinh viên bị tàn tật, khuyết tật thuộc diện hộ nghèo hoặc hộ cận nghèo
theo quy định của Thủ tướng Chính phủ.$p2754_3$, FALSE),
        ('268e6773-a1ad-5fb6-a67d-641475a2fe24'::uuid, '8702788c-42cb-59d4-a4d0-6a01d68608cc'::uuid, 4, $p2754_4$CHƯƠNG V
TRÌNH TỰ, THỦ TỤC, HỒ SƠ MIỄN, GIẢM HỌC PHÍ
VÀ HỖ TRỢ CHI PHÍ HỌC TẬP
Điều 8. Trình tự, thủ tục và hồ sơ
1. Trình tự, thủ tục hồ sơ:
- Đơn xin miễn, giảm học phí (mẫu 01) hoặc đơn đề nghị hỗ trợ chi phí học
tập (mẫu 02 hoặc mẫu 03);
- Tùy theo từng đối tượng thuộc diện miễn, giảm học phí, hỗ trợ chi phí
học tập kèm theo đơn là bản sao chứng thực các loại giấy tờ sau:
+ Giấy khai sinh và giấy xác nhận đối tượng theo quy định tại Khoản 1
Điều 3 do cơ quan quản lý đối tượng người có công xác nhận;
+ Giấy xác nhận khuyết tật do UBND cấp xã cấp hoặc Quyết định về việc
trợ cấp xã hội của Chủ tịch UBND cấp huyện và giấy tờ chứng minh là hộ nghèo
hoặc hộ cận nghèo do UBND cấp xã cấp hoặc xác nhận đối với đối tượng được
quy định tại Khoản 2 Điều 3 và Điều 6;
+ Giấy khai sinh và Giấy chứng nhận hộ nghèo hoặc hộ cận nghèo do Ủy
ban nhân dân cấp xã cấp cho đối tượng được quy định tại Khoản 3 Điều 3 và
Điều 7;
+ Giấy khai sinh và sổ hộ khẩu thường trú hoặc giấy đăng ký tạm trú đối
với đối tượng được quy định tại khoản 4 Điều 3 và Điều 4;
+ Sổ hưởng trợ cấp hàng tháng của cha hoặc mẹ bị tai nạn lao động hoặc
mắc bệnh nghề nghiệp do tổ chức bảo hiểm xã hội cấp do tai nạn lao động đối với
đối tượng được quy định tại Điều 5.
2. Thời gian và địa điểm sinh viên nộp hồ sơ xét miễn, giảm học phí
a) Thời gian
- Đối với học kỳ I: Sinh viên nộp hồ sơ xét miễn, giảm học phí trong thời
gian từ đầu năm học đến hết tháng 10.
- Đối với học kỳ II: Sinh viên nộp hồ sơ xét miễn, giảm học phí trong thời
gian từ đầu tháng 02 đến hết tháng 3.
Nhà trường không chịu trách nhiệm hoàn trả học phí cho những sinh viên
không nộp hồ sơ theo đúng thời gian quy định.
b) Địa điểm:
Sinh viên nộp hồ sơ đề nghị miễn, giảm học phí tại Văn phòng Một cửa các
Cơ sở đào tạo sinh viên đang học tập.
[Ghi chú hiệu đính bản gốc — KHÔNG thay đổi văn bản pháp lý: Tại Điều 8 Khoản 1 bản PDF gốc trang 4 có lỗi in lệch số khoản dẫn chiếu: (i) mục giấy xác nhận khuyết tật in 'Khoản 2 Điều 3 và Điều 6' (đối tượng khuyết tật thực tế ở Khoản 3 Điều 3, sinh viên khuyết tật hộ nghèo/cận nghèo ở Điều 7); (ii) mục giấy chứng nhận hộ nghèo/cận nghèo in 'Khoản 3 Điều 3 và Điều 7' (đối tượng dân tộc thiểu số hộ nghèo/cận nghèo thực tế ở Khoản 4 Điều 3, hỗ trợ chi phí học tập ở Điều 6); (iii) mục sổ hộ khẩu/tạm trú in 'khoản 4 Điều 3 và Điều 4' (đối tượng dân tộc thiểu số rất ít người thực tế ở Khoản 5 Điều 3).]

CHƯƠNG IV [Ghi chú hiệu đính bản gốc: in nhầm số chương, đúng thứ tự là CHƯƠNG VI]
TỔ CHỨC THỰC HIỆN
Điều 9. Tổ chức thực hiện
1. Sinh viên thuộc diện được miễn, giảm học phí phải nộp đầy đủ, đúng
hạn hồ sơ theo quy định để được Nhà trường xét duyệt hưởng chế độ miễn, giảm
học phí.
2. Việc xét miễn, giảm học phí và hỗ trợ chi phí học tập cho sinh viên được
tiến hành theo học kỳ. Sinh viên thuộc diện miễn, giảm học phí chỉ làm 01 bộ hồ
sơ nộp lần đầu cho cả khóa học. Riêng đối với sinh viên thuộc diện hộ nghèo, hộ
cận nghèo thì vào đầu năm hành chính phải nộp bổ sung giấy chứng nhận hộ
nghèo, hộ cận nghèo để làm căn cứ xem xét miễn, giảm học phí cho các kỳ học
thuộc năm đó.
3. Sinh viên thuộc diện được miễn, giảm học phí mà cùng một lúc học ở
nhiều trường và đã được xét hưởng chế độ miễn, giảm học phí ở trường khác thì
sẽ không được xét hưởng chế độ miễn, giảm học phí tại Trường ĐH Công nghệ
GTVT.
4. Sinh viên diện miễn, giảm học phí tạm dừng học tập, khi xin học trở lại
phải làm đơn xin tiếp tục hưởng chế độ miễn, giảm học phí (đơn theo mẫu chung
và ghi rõ diện tạm dừng, nay xin học trở lại).
5. Kinh phí cấp bù tiền miễn giảm học phí do Nhà nước cấp. Nhà trường
thực hiện chi trả tiền miễn, giảm học phí khi có kinh phí cấp bù của Nhà nước.
Lịch trả lại học phí cho sinh viên được thông báo tại Website của Nhà trường.$p2754_4$, FALSE),
        ('1381516f-2cfd-5143-a127-08197871275f'::uuid, '8702788c-42cb-59d4-a4d0-6a01d68608cc'::uuid, 5, $p2754_5$Điều 10. Trách nhiệm thi hành.
1. Các khoa, viện chuyên ngành và GVCN có trách nhiệm triển khai quy
định tới sinh viên. Đôn đốc sinh viên hoàn thành các thủ tục cần thiết theo hướng
dẫn của Quy định này.
Sinh viên nộp hồ sơ xét duyệt miễn, giảm, hỗ trợ chi phí theo đúng hạn quy
định.
2. Phòng Đào tạo
- Tháng 6 hàng năm Phòng Đào tạo tổng hợp số lượng người học thực tế
thuộc diện được miễn, giảm học phí, hỗ trợ chi phí học tập gửi Phòng Tài chính
kế toán xây dựng dự toán cấp bù kinh phí.
- Hướng dẫn thực hiện quy định miễn giảm học phí và hỗ trợ chi phí học
tập;
- Tiếp nhận, kiểm tra hồ sơ và lập danh sách từng loại đối tượng;
- Chủ trì việc xét hồ sơ miễn, giảm học phí và trình Hiệu trưởng danh sách
sinh viên được miễn, giảm học phí từng học kỳ.
3. Phòng Tài chính - Kế toán:
Phối hợp với phòng Đào tạo lập dự toán kinh phí miễn giảm học phí hàng
năm, thực hiện nhận kinh phí cấp bù học phí và chủ trì việc chi trả tiền miễn,
giảm học phí cho sinh viên.$p2754_5$, FALSE),
        ('8a7130bc-ff94-54b3-9e27-5837443cb929'::uuid, '8702788c-42cb-59d4-a4d0-6a01d68608cc'::uuid, 6, $p2754_6$Điều 11. Hiệu lực thi hành
Quy định này có hiệu lực kể từ học kỳ I năm học 2024 - 2025. Các văn bản
trước đây trái với Quy định này đều bị bãi bỏ.
Trong quá trình thực hiện nếu có vướng mắc phát sinh cần điều chỉnh, các
đơn vị kịp thời phản ánh về phòng Đào tạo để tổng hợp báo cáo Hiệu trưởng xem
xét, sửa đổi, bổ sung cho phù hợp.
KT. HIỆU TRƯỞNG
PHÓ HIỆU TRƯỞNG
TS. Nguyễn Văn Lâm$p2754_6$, FALSE),
        ('863f6a98-0312-5baf-93b9-0a4c7d3fb66e'::uuid, '79113b3f-0193-5680-998f-343ae8af22c3'::uuid, 1, $p238_1$CHÍNH PHỦ
CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM
Độc lập - Tự do - Hạnh phúc

Số: 238/2025/NĐ-CP
Hà Nội, ngày 03 tháng 9 năm 2025

NGHỊ ĐỊNH
Quy định về chính sách học phí, miễn, giảm, hỗ trợ học phí, hỗ trợ chi phí học tập và giá dịch vụ trong lĩnh vực giáo dục, đào tạo

Căn cứ Luật Tổ chức Chính phủ số 63/2025/QH15;
Căn cứ Luật Tổ chức chính quyền địa phương số 72/2025/QH15;
Căn cứ Luật Giáo dục số 43/2019/QH15;
Căn cứ Luật Giáo dục nghề nghiệp số 74/2014/QH13;
Căn cứ Luật Giáo dục đại học số 08/2012/QH13 được sửa đổi, bổ sung bởi Luật số 34/2018/QH14;
Căn cứ Luật Ngân sách nhà nước số 89/2025/QH15;
Căn cứ Luật Giá số 16/2023/QH15;
Căn cứ Nghị quyết số 217/2025/QH15 của Quốc hội về miễn, hỗ trợ học phí đối với trẻ em mầm non, học sinh phổ thông, người học chương trình giáo dục phổ thông trong cơ sở giáo dục thuộc hệ thống giáo dục quốc dân;
Theo đề nghị của Bộ trưởng Bộ Giáo dục và Đào tạo;
Chính phủ ban hành Nghị định quy định về chính sách học phí, miễn, giảm, hỗ trợ học phí, hỗ trợ chi phí học tập và giá dịch vụ trong lĩnh vực giáo dục, đào tạo.$p238_1$, FALSE),
        ('010ee7c5-1605-5ee1-93de-aa529d1c4078'::uuid, '79113b3f-0193-5680-998f-343ae8af22c3'::uuid, 14, $p238_14$Điều 15. Đối tượng được miễn học phí

1. Trẻ em mầm non, học sinh phổ thông, người học chương trình giáo dục phổ thông (học viên theo học chương trình giáo dục thường xuyên cấp trung học cơ sở và học viên theo học chương trình giáo dục thường xuyên cấp trung học phổ thông) trong cơ sở giáo dục công lập thuộc hệ thống giáo dục quốc dân.

2. Các đối tượng theo quy định tại Pháp lệnh Ưu đãi người có công với cách mạng nếu đang theo học tại các cơ sở giáo dục thuộc hệ thống giáo dục quốc dân.

3. Học sinh, sinh viên trong các cơ sở giáo dục nghề nghiệp và giáo dục đại học là người khuyết tật.

4. Người học từ 16 tuổi đến 22 tuổi đang học giáo dục đại học văn bằng thứ nhất thuộc đối tượng hưởng trợ cấp xã hội hàng tháng theo quy định tại khoản 1 và khoản 2 Điều 5 Nghị định số 20/2021/NĐ-CP ngày 15 tháng 3 năm 2021 của Chính phủ về chính sách trợ giúp xã hội đối với đối tượng bảo trợ xã hội. Người học các trình độ trung cấp, cao đẳng mồ côi cả cha lẫn mẹ, không nơi nương tựa theo quy định của Luật Giáo dục nghề nghiệp.

5. Học sinh, sinh viên hệ cử tuyển (kể cả học sinh cử tuyển học nghề nội trú với thời gian đào tạo từ 3 tháng trở lên) theo quy định của Chính phủ về chế độ cử tuyển vào các cơ sở giáo dục đại học và giáo dục nghề nghiệp thuộc hệ thống giáo dục quốc dân.

6. Học sinh trường dự bị đại học, khoa dự bị đại học.

7. Học sinh, sinh viên học tại các cơ sở giáo dục nghề nghiệp và giáo dục đại học là người dân tộc thiểu số có cha hoặc mẹ hoặc cả cha và mẹ hoặc ông, bà (trong trường hợp ở với ông, bà) thuộc hộ nghèo hoặc hộ cận nghèo theo quy định của Thủ tướng Chính phủ.

8. Sinh viên học chuyên ngành Mác-Lênin và Tư tưởng Hồ Chí Minh.

9. Học viên sau đại học trình độ thạc sĩ, tiến sĩ, chuyên khoa cấp I, chuyên khoa cấp II, bác sĩ nội trú chuyên khoa chuyên ngành tâm thần, giải phẫu bệnh, pháp y, pháp y tâm thần, truyền nhiễm và hồi sức cấp cứu tại cơ sở giáo dục công lập thuộc khối ngành sức khỏe.

10. Học sinh, sinh viên người dân tộc thiểu số rất ít người theo quy định của Chính phủ về quy định chính sách đối với trẻ mẫu giáo, học sinh, sinh viên dân tộc thiểu số rất ít người ở vùng có điều kiện kinh tế - xã hội khó khăn hoặc đặc biệt khó khăn theo quy định hiện hành của cơ quan có thẩm quyền.

11. Người học thuộc đối tượng của các chương trình, đề án được miễn học phí theo quy định của Chính phủ, Thủ tướng Chính phủ.$p238_14$, FALSE),
        ('c03ae1ef-c38a-5ea2-84e2-f5bf8c1389dc'::uuid, '79113b3f-0193-5680-998f-343ae8af22c3'::uuid, 15, $p238_15$Điều 15. Đối tượng được miễn học phí (tiếp theo)

12. Người tốt nghiệp trung học cơ sở học tiếp lên trình độ trung cấp.

13. Người học các trình độ trung cấp, cao đẳng, đối với các ngành, nghề khó tuyển sinh nhưng xã hội có nhu cầu theo danh mục do Bộ Giáo dục và Đào tạo quy định.

14. Người học các ngành, nghề chuyên môn đặc thù đáp ứng yêu cầu phát triển kinh tế - xã hội, quốc phòng, an ninh theo quy định của Luật Giáo dục nghề nghiệp. Các ngành, nghề chuyên môn đặc thù do Chính phủ, Thủ tướng Chính phủ quy định.

Điều 16. Đối tượng được giảm học phí và hỗ trợ học phí

1. Các đối tượng được giảm 70% học phí gồm:

a) Học sinh, sinh viên học các ngành nghệ thuật truyền thống và đặc thù trong các cơ sở giáo dục nghề nghiệp, cơ sở giáo dục đại học công lập, tư thục có đào tạo về văn hóa - nghệ thuật bao gồm: nhạc công kịch hát dân tộc, nhạc công truyền thống Huế, đờn ca tài tử Nam Bộ, diễn viên sân khấu kịch hát, nghệ thuật biểu diễn dân ca, nghệ thuật ca trù, nghệ thuật bài chòi, biểu diễn nhạc cụ truyền thống.

b) Học sinh, sinh viên học các chuyên ngành nhã nhạc cung đình, chèo, tuồng, cải lương, múa, xiếc; một số nghề học nặng nhọc, độc hại, nguy hiểm đối với giáo dục nghề nghiệp theo danh mục các nghề học nặng nhọc, độc hại, nguy hiểm do cơ quan quản lý nhà nước về giáo dục nghề nghiệp ở trung ương quy định.

c) Học sinh, sinh viên trong các cơ sở giáo dục nghề nghiệp, cơ sở giáo dục đại học là người dân tộc thiểu số (ngoài đối tượng dân tộc thiểu số rất ít người) mà bản thân và cha hoặc mẹ có nơi thường trú tại thôn/bản đặc biệt khó khăn, xã khu vực III vùng đồng bào dân tộc thiểu số và miền núi, xã đặc biệt khó khăn vùng bãi ngang, ven biển và hải đảo theo quy định của cơ quan có thẩm quyền.

2. Các đối tượng được giảm 50% học phí gồm: học sinh, sinh viên trong các cơ sở giáo dục nghề nghiệp, cơ sở giáo dục đại học có cha hoặc mẹ bị tai nạn lao động hoặc mắc bệnh nghề nghiệp được hưởng trợ cấp thường xuyên.

3. Đối tượng được hỗ trợ học phí gồm:

a) Trẻ em mầm non, học sinh phổ thông, người học chương trình giáo dục phổ thông (học viên theo học chương trình giáo dục thường xuyên cấp trung học cơ sở và học viên theo học chương trình giáo dục thường xuyên cấp trung học phổ thông) trong cơ sở giáo dục dân lập, tư thục thuộc hệ thống giáo dục quốc dân.

b) Học viên sau đại học trình độ thạc sĩ, tiến sĩ, chuyên khoa cấp I, chuyên khoa cấp II, bác sĩ nội trú chuyên khoa chuyên ngành tâm thần, giải phẫu bệnh, pháp y, pháp y tâm thần, truyền nhiễm và hồi sức cấp cứu tại cơ sở giáo dục tư thục thuộc khối ngành sức khỏe.$p238_15$, FALSE),
        ('28111af6-e016-58cd-80d3-2f0406ef3fcf'::uuid, '79113b3f-0193-5680-998f-343ae8af22c3'::uuid, 16, $p238_16$Điều 17. Đối tượng được hỗ trợ chi phí học tập

1. Trẻ em mầm non, học sinh phổ thông, học viên học tại cơ sở giáo dục thường xuyên theo chương trình giáo dục phổ thông mồ côi cả cha lẫn mẹ.

2. Trẻ em mầm non, học sinh phổ thông, học viên học tại cơ sở giáo dục thường xuyên theo chương trình giáo dục phổ thông là người khuyết tật.

3. Trẻ em mầm non, học sinh phổ thông, học viên học tại cơ sở giáo dục thường xuyên theo chương trình giáo dục phổ thông có cha hoặc mẹ hoặc cả cha và mẹ hoặc ông bà (trong trường hợp ở với ông bà) thuộc diện hộ nghèo theo quy định của Thủ tướng Chính phủ.

4. Trẻ em học mầm non, học sinh phổ thông, học viên học tại cơ sở giáo dục thường xuyên theo chương trình giáo dục phổ thông mà bản thân và cha hoặc mẹ hoặc người giám hộ (trong trường hợp ở với người giám hộ) có nơi thường trú và đang học tại cơ sở giáo dục ở thôn/bản đặc biệt khó khăn, xã khu vực III vùng đồng bào dân tộc thiểu số và miền núi, xã đặc biệt khó khăn vùng bãi ngang, ven biển và hải đảo theo quy định của cơ quan có thẩm quyền hoặc học tại cơ sở giáo dục trên địa bàn khác theo quy định của địa phương trong trường hợp trên địa bàn thôn/bản đặc biệt khó khăn, xã khu vực III vùng đồng bào dân tộc thiểu số và miền núi, xã đặc biệt khó khăn vùng bãi ngang, ven biển và hải đảo không có cơ sở giáo dục.

Điều 18. Hồ sơ thủ tục, trình tự thực hiện miễn, giảm học phí, hỗ trợ học phí và hỗ trợ chi phí học tập

1. Hồ sơ thủ tục, trình tự thực hiện miễn học phí trong cơ sở giáo dục mầm non công lập, cơ sở giáo dục phổ thông công lập, cơ sở giáo dục công lập thực hiện chương trình giáo dục phổ thông.

Trẻ em mầm non, học sinh phổ thông, người học chương trình giáo dục phổ thông trong cơ sở giáo dục không phải nộp đơn đề nghị miễn, hỗ trợ học phí. Trong vòng 10 ngày làm việc kể từ ngày khai giảng năm học, Hiệu trưởng nhà trường có trách nhiệm lập và phê duyệt danh sách người học được miễn học phí.

2. Hồ sơ thủ tục, trình tự thực hiện hỗ trợ học phí trong cơ sở giáo dục mầm non dân lập, tư thục, cơ sở giáo dục phổ thông tư thục, cơ sở giáo dục thực hiện chương trình giáo dục phổ thông tư thục, cơ sở giáo dục mầm non, giáo dục phổ thông trong các trường đại học, cao đẳng, viện nghiên cứu.

Trẻ em mầm non, học sinh phổ thông, người học chương trình giáo dục phổ thông trong cơ sở giáo dục không phải nộp đơn đề nghị miễn, hỗ trợ học phí. Trong vòng 10 ngày làm việc kể từ ngày khai giảng năm học, Hiệu trưởng nhà trường có trách nhiệm lập danh sách người học được hỗ trợ học phí, kèm mức hỗ trợ học phí do Hội đồng nhân dân tỉnh, thành phố trực thuộc trung ương ban hành gửi Ủy ban nhân dân xã, phường, đặc khu trực thuộc cấp tỉnh hoặc Sở Giáo dục và Đào tạo (theo phân cấp quản lý nhà nước về giáo dục, đào tạo) thẩm định, phê duyệt.$p238_16$, FALSE),
        ('ae15a757-0edd-56bd-b7ad-5a39296612e4'::uuid, '79113b3f-0193-5680-998f-343ae8af22c3'::uuid, 17, $p238_17$Điều 18. Hồ sơ thủ tục, trình tự thực hiện miễn, giảm học phí, hỗ trợ học phí và hỗ trợ chi phí học tập (tiếp theo)

3. Hồ sơ thủ tục, trình tự thực hiện miễn, giảm học phí trong cơ sở giáo dục nghề nghiệp và giáo dục đại học công lập.

Trong vòng 45 ngày làm việc kể từ ngày nhập học, người học thuộc đối tượng được miễn, giảm học phí nộp đơn theo mẫu tại Phụ lục III Nghị định này, kèm theo bản sao chứng thực hoặc bản sao kèm bản chính để đối chiếu hoặc bản sao từ sổ gốc giấy tờ trong các trường hợp sau: Giấy xác nhận của cơ quan quản lý đối với người có công áp dụng đối với đối tượng quy định tại khoản 2 Điều 15 Nghị định này; Giấy xác nhận khuyết tật áp dụng đối với đối tượng quy định tại khoản 3 Điều 15 Nghị định này; Quyết định về việc trợ cấp xã hội hoặc Giấy xác nhận mồ côi cả cha lẫn mẹ do Ủy ban nhân dân xã, phường, đặc khu trực thuộc cấp tỉnh áp dụng đối với đối tượng quy định tại khoản 3, khoản 4 Điều 15 Nghị định này; Giấy xác nhận hộ nghèo hoặc hộ cận nghèo do Ủy ban nhân dân xã, phường, đặc khu trực thuộc cấp tỉnh cấp áp dụng đối với đối tượng quy định tại khoản 7 Điều 15 Nghị định này; Bằng tốt nghiệp trung học cơ sở hoặc giấy xác nhận tốt nghiệp tạm thời hoặc xác nhận học bạ việc hoàn thành chương trình trung học cơ sở của hiệu trưởng áp dụng đối với đối tượng quy định tại khoản 12 Điều 15 Nghị định này; Quyết định hưởng trợ cấp hàng tháng của cha hoặc mẹ bị tai nạn lao động hoặc mắc bệnh nghề nghiệp do cơ quan bảo hiểm xã hội cấp áp dụng đối với đối tượng quy định tại khoản 2 Điều 16 Nghị định này và gửi cơ sở giáo dục theo một trong các hình thức gồm nộp trực tiếp hoặc qua bưu điện hoặc qua cổng dịch vụ công quốc gia (trường hợp người học nộp hồ sơ sau thời hạn quy định nêu trên thì được xem xét hưởng chính sách kể từ thời điểm nộp hồ sơ cho đơn vị tiếp nhận hồ sơ theo quy định).

Trong vòng 10 ngày làm việc kể từ khi kết thúc thời hạn nộp hồ sơ đề nghị miễn, giảm học phí, Thủ trưởng cơ sở giáo dục nghề nghiệp và giáo dục đại học có trách nhiệm xét duyệt hồ sơ và phê duyệt danh sách người học được miễn, giảm học phí.$p238_17$, FALSE),
        ('6cbec0f3-185c-58c6-9c42-8d03b2ca23c3'::uuid, '79113b3f-0193-5680-998f-343ae8af22c3'::uuid, 19, $p238_19$Điều 18. Hồ sơ thủ tục, trình tự thực hiện miễn, giảm học phí, hỗ trợ học phí và hỗ trợ chi phí học tập (tiếp theo)

7. Người học thuộc diện miễn, giảm học phí và hỗ trợ chi phí học tập chỉ phải làm 01 bộ hồ sơ nộp lần đầu cho cả thời gian học tập. Riêng đối với người học thuộc diện hộ nghèo, hộ cận nghèo thì vào mỗi đầu học kỳ phải nộp bổ sung giấy xác nhận hộ nghèo, hộ cận nghèo để làm căn cứ xem xét miễn, giảm học phí và hỗ trợ chi phí học tập cho kỳ học tiếp theo.$p238_19$, FALSE),
        ('146d2f81-bc82-599f-8d29-40430e8cc6f0'::uuid, '79113b3f-0193-5680-998f-343ae8af22c3'::uuid, 21, $p238_21$Điều 19. Cơ chế miễn, giảm học phí, hỗ trợ học phí và hỗ trợ chi phí học tập (tiếp theo)

4. Trường hợp có sự trùng lặp về đối tượng hưởng chính sách miễn, giảm, hỗ trợ học phí và hỗ trợ chi phí học tập quy định tại Nghị định này với các văn bản quy phạm pháp luật khác đang thực hiện có mức hỗ trợ cao hơn thì được hưởng theo mức hỗ trợ cao hơn quy định tại văn bản pháp luật khác.

5. Không áp dụng miễn, giảm, hỗ trợ học phí đối với trường hợp đang hưởng lương hoặc sinh hoạt phí khi đi học, các trường hợp học cao học, nghiên cứu sinh (trừ đối tượng quy định tại khoản 9, khoản 11 Điều 15 và điểm b khoản 3 Điều 16 Nghị định này).

6. Không áp dụng chế độ miễn, giảm, hỗ trợ học phí đối với người học trong trường hợp đã hưởng chế độ này tại một cơ sở giáo dục nghề nghiệp hoặc cơ sở giáo dục đại học, nay tiếp tục học thêm ở một cơ sở giáo dục nghề nghiệp và giáo dục đại học khác cùng cấp học và trình độ đào tạo. Nếu người học thuộc đối tượng được miễn, giảm học phí đồng thời học ở nhiều cơ sở giáo dục hoặc nhiều khoa, nhiều ngành trong cùng một cơ sở giáo dục thì chỉ được hưởng một chế độ miễn, giảm học phí.

7. Không áp dụng chế độ miễn, giảm, hỗ trợ học phí đối với người học theo hình thức giáo dục thường xuyên các chương trình giáo dục đáp ứng yêu cầu của người học, cập nhật kiến thức, kỹ năng, chuyển giao công nghệ, đào tạo, bồi dưỡng nâng cao năng lực nghề nghiệp hoặc đào tạo, bồi dưỡng ngắn hạn; trừ trường hợp người học chương trình giáo dục thường xuyên để cấp văn bằng của hệ thống giáo dục quốc dân.

8. Không áp dụng chế độ miễn, giảm, hỗ trợ học phí và hỗ trợ chi phí học tập trong thời gian người học bị kỷ luật ngừng học hoặc buộc thôi học, bảo lưu, học lưu ban, học lại, học bổ sung. Trường hợp người học phải dừng học; học lại, bảo lưu, lưu ban (không quá một lần) do ốm đau, tai nạn hoặc dừng học vì lý do bất khả kháng không do kỷ luật hoặc tự thôi học thì thủ trưởng cơ sở giáo dục xem xét cho tiếp tục học tập theo quy định và tiếp tục được hưởng chính sách hỗ trợ quy định tại Nghị định này.

9. Kinh phí cấp bù miễn, giảm, hỗ trợ học phí, hỗ trợ chi phí học tập, hỗ trợ học phí được cấp theo thời gian học thực tế nhưng không quá 9 tháng/năm học đối với trẻ em mầm non, học sinh phổ thông, học viên tại cơ sở giáo dục thường xuyên theo chương trình giáo dục phổ thông và theo thời gian học thực tế nhưng không quá 10 tháng/năm học đối với học sinh, sinh viên học tại các cơ sở giáo dục nghề nghiệp, giáo dục đại học và thực hiện chi trả cho người học 2 lần trong năm vào đầu các học kỳ của năm học.

10. Nhà nước cấp trực tiếp tiền hỗ trợ chi phí học tập cho các đối tượng quy định tại Điều 17 Nghị định này với mức 150.000 đồng/học sinh/tháng để mua sách, vở và các đồ dùng học tập khác. Thời gian được hưởng theo thời gian học thực tế và không quá 9 tháng/năm học và thực hiện chi trả 2 lần trong năm vào đầu các học kỳ của năm học.$p238_21$, FALSE),
        ('18d0d497-ad4f-51d3-b9a5-fbe5c39c973d'::uuid, '79113b3f-0193-5680-998f-343ae8af22c3'::uuid, 22, $p238_22$Điều 19. Cơ chế miễn, giảm học phí, hỗ trợ học phí và hỗ trợ chi phí học tập (tiếp theo)

11. Trường hợp cha mẹ (hoặc người giám hộ) của trẻ em mầm non, học sinh phổ thông, học viên học tại cơ sở giáo dục thường xuyên theo chương trình giáo dục phổ thông, học sinh, sinh viên học tại các cơ sở giáo dục nghề nghiệp, giáo dục đại học đã nộp hồ sơ đúng theo quy định tại Nghị định này chưa nhận được tiền cấp bù miễn, giảm, hỗ trợ học phí và hỗ trợ chi phí học tập theo thời hạn quy định thì được truy lĩnh hoặc giảm trừ trong lần chi trả tiếp theo.$p238_22$, FALSE),
        ('759e5afc-a03f-5c6d-aa56-e80097f82ee3'::uuid, '79113b3f-0193-5680-998f-343ae8af22c3'::uuid, 28, $p238_28$Chương VI
ĐIỀU KHOẢN THI HÀNH

Điều 28. Tổ chức thực hiện

1. Bộ trưởng Bộ Giáo dục và Đào tạo theo thẩm quyền chủ trì, phối hợp với các bộ, ngành liên quan hướng dẫn tổ chức thực hiện Nghị định này.

2. Căn cứ chính sách phát triển kinh tế - xã hội và các chỉ số lạm phát, tốc độ tăng trưởng kinh tế hằng năm, Hội đồng nhân dân tỉnh, thành phố trực thuộc trung ương, cơ sở giáo dục nghề nghiệp và cơ sở giáo dục đại học công lập quyết định điều chỉnh mức học phí hằng năm nhưng không vượt quá mức trần học phí quy định tại Nghị định này tương ứng với từng cấp học, khối ngành, chương trình, trình độ đào tạo, năm học và mức độ tự chủ tài chính.

Cơ chế thu, quản lý học phí đối với các cơ sở giáo dục thuộc hệ thống giáo dục quốc dân và chính sách miễn, giảm, hỗ trợ học phí, hỗ trợ chi phí học tập; nguyên tắc xác định giá dịch vụ trong lĩnh vực giáo dục, đào tạo thực hiện theo quy định tại Nghị định này.

3. Trường hợp cơ quan giải quyết thủ tục hành chính khai thác dữ liệu điện tử đã có trong Cơ sở dữ liệu quốc gia về dân cư, các cơ sở dữ liệu chuyên ngành khác và cơ sở dữ liệu có đầy đủ thông tin, hồ sơ theo yêu cầu của Nghị định này thì cha, mẹ, người giám hộ, người học không phải nộp các giấy tờ có liên quan để hưởng chính sách miễn, giảm học phí, hỗ trợ học phí và hỗ trợ chi phí học tập.

4. Học sinh, sinh viên, học viên cao học, nghiên cứu sinh học một trong các chuyên ngành Lao, Phong, Tâm thần, Giám định pháp Y, Pháp y tâm thần và Giải phẫu bệnh tại các cơ sở đào tạo nhân lực y tế công lập theo chỉ tiêu đặt hàng của Nhà nước theo quy định tại khoản 14 Điều 15 Nghị định số 81/2021/NĐ-CP ngày 27 tháng 8 năm 2021 của Chính phủ quy định về cơ chế thu, quản lý học phí đối với cơ sở giáo dục thuộc hệ thống giáo dục quốc dân và chính sách miễn, giảm học phí, hỗ trợ chi phí học tập; giá dịch vụ trong lĩnh vực giáo dục, đào tạo được tiếp tục hưởng chính sách miễn học phí cho đến khi tốt nghiệp theo quy định.

Điều 29. Hiệu lực thi hành

1. Nghị định này có hiệu lực kể từ ngày ký ban hành và thay thế Nghị định số 81/2021/NĐ-CP ngày 27 tháng 8 năm 2021 của Chính phủ quy định về cơ chế thu, quản lý học phí đối với cơ sở giáo dục thuộc hệ thống giáo dục quốc dân và chính sách miễn, giảm học phí, hỗ trợ chi phí học tập; giá dịch vụ trong lĩnh vực giáo dục, đào tạo và Nghị định số 97/2023/NĐ-CP ngày 31 tháng 12 năm 2023 của Chính phủ sửa đổi, bổ sung một số điều của Nghị định số 81/2021/NĐ-CP của Chính phủ quy định về cơ chế thu, quản lý học phí đối với cơ sở giáo dục thuộc hệ thống giáo dục quốc dân và chính sách miễn, giảm học phí, hỗ trợ chi phí học tập; giá dịch vụ trong lĩnh vực giáo dục, đào tạo.

2. Các Bộ trưởng, Thủ trưởng cơ quan ngang bộ, Thủ trưởng cơ quan thuộc Chính phủ, Chủ tịch Ủy ban nhân dân tỉnh, thành phố trực thuộc trung ương, các tổ chức, cá nhân có liên quan chịu trách nhiệm thi hành Nghị định này.

TM. CHÍNH PHỦ
KT. THỦ TƯỚNG
PHÓ THỦ TƯỚNG
Lê Thành Long$p238_28$, FALSE);

    INSERT INTO public.doan_tai_lieu (ma_doan, phien_ban_id, trang_id, thu_tu_doan, noi_dung, so_trang, duong_dan_tieu_de, so_luong_token, faiss_id) VALUES
        ('29ededb3-c936-50e9-9f9e-0155a27b87e9'::uuid, '8702788c-42cb-59d4-a4d0-6a01d68608cc'::uuid, '217eea0e-5115-50a5-b869-2ddc6072ca61'::uuid, 1, $c2754_1$BỘ GIAO THÔNG VẬN TẢI
TRƯỜNG ĐẠI HỌC CÔNG NGHỆ GTVT
Số: 2754/QĐ-ĐHCNGTVT
CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM
Độc lập – Tự do – Hạnh phúc
Hà Nội, ngày 16 tháng 4 năm 2024
QUYẾT ĐỊNH
Về việc ban hành Quy định hướng dẫn thực hiện chính sách miễn, giảm học phí
và Hỗ trợ chi phí học tập đối với sinh viên Trường Đại học Công nghệ GTVT
HIỆU TRƯỞNG
TRƯỜNG ĐẠI HỌC CÔNG NGHỆ GTVT
Căn cứ Nghị quyết số 26/NQ-HĐT ngày 31 tháng 12 năm 2021 của Hội đồng
trường Trường Đại học Công nghệ GTVT về việc ban hành Quy chế tổ chức và hoạt
động của Trường Đại học Công nghệ Giao thông vận tải;
Căn cứ Nghị định 81/2021/NĐ-CP ngày 27 tháng 8 năm 2021 của Chính phủ quy
định về cơ chế thu, quản lý học phí đối với cơ sở giáo dục thuộc hệ thống giáo dục quốc
dân và chính sách miễn, giảm học phí, hỗ trợ chi phí học tập; giá dịch vụ trong lĩnh vực
giáo dục, đào tạo;
Căn cứ Nghị định 97/2023/NĐ-CP ngày 31 tháng 12 năm 2023 của Chính phủ
về việc sửa đổi, bổ sung một số điều của nghị định số 81/2021/NĐ-CP ngày 27 tháng 8
năm 2021 của chính phủ quy định về cơ chế thu, quản lý học phí đối với cơ sở giáo dục
thuộc hệ thống giáo dục quốc dân và chính sách miễn, giảm học phí, hỗ trợ chi phí học
tập; giá dịch vụ trong lĩnh vực giáo dục, đào tạo;
Căn cứ Thông tư liên tịch số 42/2013/TTLT-BGDĐT-BTC ngày 31 tháng 12 năm
2013 Quy định chính sách về giáo dục đối với người khuyết tật;
Căn cứ Quyết định số 66/2013/QĐ-TTg của Thủ tướng Chính phủ ngày 11 tháng
11 năm 2013 Quy định chính sách hỗ trợ chi phí học tập đối với sinh viên là người dân
tộc thiểu số học tại các cơ sở giáo dục đại học và Thông tư liên tịch số 35/2014/TTLT-BGDĐT-BTC Hướng dẫn thực hiện Quyết định số 66/2013/QĐ-TTg ngày 11 tháng 11
năm 2013 của Thủ tướng Chính phủ Quy định chính sách hỗ trợ chi phí học tập đối với
sinh viên là người dân tộc thiểu số học tại các cơ sở giáo dục đại học.
Theo đề nghị của Trưởng phòng Đào tạo,
QUYẾT ĐỊNH:
Điều 1. Ban hành Quy định hướng dẫn thực hiện chính sách miễn, giảm học phí
và hỗ trợ chi phí học tập đối với sinh viên Trường Đại học Công nghệ Giao thông vận
tải.
Điều 2. Quy định này được thực hiện từ học kỳ I năm học 2024 - 2025. Các Quy
định trước đây trái với Quy định này đều bị bãi bỏ.
Điều 3. Giám đốc các Cơ sở đào tạo, Trưởng phòng Đào tạo, Trưởng các phòng
chức năng, Trưởng các Khoa, Viện, Bộ môn, giảng viên và sinh viên trong toàn trường
căn cứ Quyết định thi hành./.
Nơi nhận:
- Như Điều 3;
- Hiệu trưởng (để báo cáo);
- Các Phó hiệu trưởng (để p/h chỉ đạo);
- Lưu VT, ĐT.
KT. HIỆU TRƯỞNG
PHÓ HIỆU TRƯỞNG
TS. Nguyễn Văn Lâm$c2754_1$, 1, $dd2754_1$2754/QĐ-ĐHCNGTVT > Quyết định ban hành (Trang 1)$dd2754_1$, 543, NULL),
        ('92da696f-6e78-584d-9a89-fa44fdb63817'::uuid, '8702788c-42cb-59d4-a4d0-6a01d68608cc'::uuid, '80a4c131-38a8-5572-b91a-e318a9cfe41b'::uuid, 2, $c2754_2$BỘ GIAO THÔNG VẬN TẢI
TRƯỜNG ĐẠI HỌC CÔNG NGHỆ GTVT
CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM
Độc lập – Tự do – Hạnh phúc
QUY ĐỊNH
HƯỚNG DẪN THỰC HIỆN CHÍNH SÁCH MIỄN, GIẢM HỌC PHÍ
VÀ HỖ TRỢ CHI PHÍ HỌC TẬP ĐỐI VỚI SINH VIÊN
TRƯỜNG ĐẠI HỌC CÔNG NGHỆ GTVT
(Ban hành kèm theo Quyết định số 2754/QĐ-ĐHCNGTVT ngày 16 tháng 4 năm 2024
của Hiệu trưởng Trường Đại học Công nghệ GTVT)
CHƯƠNG I
QUY ĐỊNH CHUNG
Điều 1. Phạm vi điều chỉnh
Quy định này quy định về công tác miễn, giảm học phí, hỗ trợ chi phí học
tập; mức miễn, giảm học phí, hỗ trợ chi phí học tập; quy trình thủ tục thực hiện
miễn giảm học phí, hỗ trợ chi phí học tập cho sinh viên đại học hệ chính quy.
Điều 2. Đối tượng áp dụng
- Quy định miễn giảm học phí và Quy định hỗ trợ chi phí học tập cho sinh
viên là người khuyết tật thuộc hộ nghèo hoặc cận nghèo áp dụng đối với tất cả
sinh viên hệ đại học chính quy đang học tập tại Trường Đại học Công nghệ
GTVT.
- Quy định hỗ trợ chi phí học tập áp dụng cho sinh viên là người dân tộc
thuộc hộ nghèo hoặc cận nghèo; không áp dụng đối với sinh viên: cử tuyển, các
đối tượng chính sách được xét tuyển, đào tạo theo địa chỉ, đào tạo liên thông và
văn bằng hai.
- Chính sách học bổng và hỗ trợ phương tiện, đồ dùng học tập áp dụng cho
sinh viên là người khuyết tật thuộc hộ nghèo, hộ cận nghèo.$c2754_2$, 2, $dd2754_2$2754/QĐ-ĐHCNGTVT > Chương I > Điều 1–2 (Trang 2)$dd2754_2$, 284, NULL),
        ('2f64d866-9ddb-59e0-8338-c3ae08fe22e7'::uuid, '8702788c-42cb-59d4-a4d0-6a01d68608cc'::uuid, '80a4c131-38a8-5572-b91a-e318a9cfe41b'::uuid, 3, $c2754_3$CHƯƠNG II
CÁC ĐỐI TƯỢNG ĐƯỢC MIỄN, GIẢM HỌC PHÍ
Điều 3. Đối tượng được miễn học phí
1. Người có công với cách mạng và thân nhân người có công với cách
mạng. Cụ thể:
- Sinh viên là con của người hoạt động CM trước ngày 01/01/1945; con của
người hoạt động CM từ ngày 01/01/1945 đến ngày khởi nghĩa tháng 8/1945
- Sinh viên là con của Anh hùng LLVTND; con của AHLĐ trong thời kỳ
kháng chiến
- Sinh viên là con của liệt sỹ
- Sinh viên là con thương binh
- Sinh viên là con bệnh binh
- Sinh viên là con của người được hưởng chính sách như thương binh
- Sinh viên là con của người hoạt động kháng chiến bị nhiễm chất độc hóa
học
- Sinh viên là con của Người hoạt động cách mạng, kháng chiến, bảo vệ Tổ
quốc, làm nghĩa vụ quốc tế bị địch bắt tù, đày; Người hoạt động kháng chiến giải
phóng dân tộc, bảo vệ Tổ quốc, làm nghĩa vụ quốc tế; Người có công giúp đỡ
cách mạng.
2. Sinh viên mồ côi không có nguồn nuôi dưỡng, tuổi không quá 22 (theo
quy định tại khoản 1 Điều 5 Nghị định 20/2021/NĐ-CP ngày 15/3/2021 về chính
sách trợ giúp xã hội đối với đối tượng bảo trợ xã hội).
3. Sinh viên khuyết tật.
4. Sinh viên là người dân tộc thiểu số thuộc hộ nghèo hoặc hộ cận nghèo.
5. Sinh viên là người dân tộc thiểu số rất ít người (La Hủ, La Ha, Pà Thẻn,
Lự, Ngái, Chứt, Lô Lô, Mảng, Cống, Cờ Lao, Bố Y, Si La, Pu Péo, Rơ Măm,
BRâu, Ơ Đu) có hộ khẩu thường trú tại vùng có điều kiện kinh tế – xã hội khó
khăn hoặc vùng đặc biệt khó khăn.$c2754_3$, 2, $dd2754_3$2754/QĐ-ĐHCNGTVT > Chương II > Điều 3 (Trang 2–3)$dd2754_3$, 310, NULL),
        ('60443534-37f6-5aaf-86d5-d9e1e59cb835'::uuid, '8702788c-42cb-59d4-a4d0-6a01d68608cc'::uuid, 'b65d9f8e-015c-5cf8-a21f-57e3aff16b8d'::uuid, 4, $c2754_4$Điều 4. Đối tượng được giảm 70% học phí
Sinh viên là người dân tộc thiểu số ở thôn/bản đặc biệt khó khăn, xã khu
vực III vùng dân tộc và miền núi, xã đặc biệt khó khăn vùng bãi ngang ven biển
hải đảo. Theo danh mục các văn bản quy định, cụ thể:
- Quyết định 131/QĐ-TTg ngày 25 tháng 01 năm 2017 của Thủ tướng Chính phủ
về việc phê duyệt danh sách xã đặc biệt khó khăn vùng bãi ngang ven biển và hải
đảo giai đoạn 2016 – 2020.
- Quyết định số 861/QĐ-TTg ngày 04 tháng 6 năm 2021 của Thủ tướng Chính
phủ về phê duyệt danh sách các xã khu vực III, khu vực II, khu vực I thuộc vùng
đồng bào dân tộc thiểu số và miền núi giai đoạn 2021 – 2025.
- Các quyết định khác của cơ quan có thẩm quyền sửa đổi, bổ sung hoặc quy định
mới về phê duyệt danh sách các xã đặc biệt khó khăn vùng bãi ngang ven biển và
hải đảo, thôn đặc biệt khó khăn, xã khu vực III vùng dân tộc thiểu số và miền núi
(nếu có).$c2754_4$, 3, $dd2754_4$2754/QĐ-ĐHCNGTVT > Chương II > Điều 4 (Trang 3)$dd2754_4$, 199, NULL),
        ('44f49911-54e0-5817-afac-716f5cd69f8a'::uuid, '8702788c-42cb-59d4-a4d0-6a01d68608cc'::uuid, 'b65d9f8e-015c-5cf8-a21f-57e3aff16b8d'::uuid, 5, $c2754_5$Điều 5. Đối tượng được giảm 50% học phí
Sinh viên là con cán bộ, công chức, viên chức, công nhân mà cha hoặc mẹ
bị tai nạn lao động hoặc mắc bệnh nghề nghiệp được hưởng trợ cấp thường
xuyên.$c2754_5$, 3, $dd2754_5$2754/QĐ-ĐHCNGTVT > Chương II > Điều 5 (Trang 3)$dd2754_5$, 41, NULL),
        ('4611f1d7-e04e-56ae-8d03-202e71c42254'::uuid, '8702788c-42cb-59d4-a4d0-6a01d68608cc'::uuid, 'b65d9f8e-015c-5cf8-a21f-57e3aff16b8d'::uuid, 6, $c2754_6$CHƯƠNG III
ĐỐI TƯỢNG ĐƯỢC HỖ TRỢ CHI PHÍ HỌC TẬP
Điều 6. Sinh viên là người dân tộc thiểu số thuộc hộ nghèo và hộ cận nghèo.
Chuẩn hộ nghèo và cận nghèo được thực hiện theo quy định của Thủ tướng Chính
phủ phê duyệt theo từng thời kỳ.$c2754_6$, 3, $dd2754_6$2754/QĐ-ĐHCNGTVT > Chương III > Điều 6 (Trang 3)$dd2754_6$, 51, NULL),
        ('33b646f6-f9cf-5e46-be07-948cb6c02940'::uuid, '8702788c-42cb-59d4-a4d0-6a01d68608cc'::uuid, 'b65d9f8e-015c-5cf8-a21f-57e3aff16b8d'::uuid, 7, $c2754_7$CHƯƠNG IV
ĐỐI TƯỢNG ĐƯỢC HƯỞNG CHÍNH SÁCH HỌC BỔNG VÀ HỖ TRỢ
PHƯƠNG TIỆN, ĐỒ DÙNG HỌC TẬP
Điều 7. Sinh viên bị tàn tật, khuyết tật thuộc diện hộ nghèo hoặc hộ cận nghèo
theo quy định của Thủ tướng Chính phủ.$c2754_7$, 3, $dd2754_7$2754/QĐ-ĐHCNGTVT > Chương IV > Điều 7 (Trang 3)$dd2754_7$, 44, NULL),
        ('38b3c5b6-3cac-5e2f-93d4-45550311b785'::uuid, '8702788c-42cb-59d4-a4d0-6a01d68608cc'::uuid, '268e6773-a1ad-5fb6-a67d-641475a2fe24'::uuid, 8, $c2754_8$CHƯƠNG V
TRÌNH TỰ, THỦ TỤC, HỒ SƠ MIỄN, GIẢM HỌC PHÍ
VÀ HỖ TRỢ CHI PHÍ HỌC TẬP
Điều 8. Trình tự, thủ tục và hồ sơ
1. Trình tự, thủ tục hồ sơ:
- Đơn xin miễn, giảm học phí (mẫu 01) hoặc đơn đề nghị hỗ trợ chi phí học
tập (mẫu 02 hoặc mẫu 03);
- Tùy theo từng đối tượng thuộc diện miễn, giảm học phí, hỗ trợ chi phí
học tập kèm theo đơn là bản sao chứng thực các loại giấy tờ sau:
+ Giấy khai sinh và giấy xác nhận đối tượng theo quy định tại Khoản 1
Điều 3 do cơ quan quản lý đối tượng người có công xác nhận;
+ Giấy xác nhận khuyết tật do UBND cấp xã cấp hoặc Quyết định về việc
trợ cấp xã hội của Chủ tịch UBND cấp huyện và giấy tờ chứng minh là hộ nghèo
hoặc hộ cận nghèo do UBND cấp xã cấp hoặc xác nhận đối với đối tượng được
quy định tại Khoản 2 Điều 3 và Điều 6;
+ Giấy khai sinh và Giấy chứng nhận hộ nghèo hoặc hộ cận nghèo do Ủy
ban nhân dân cấp xã cấp cho đối tượng được quy định tại Khoản 3 Điều 3 và
Điều 7;
+ Giấy khai sinh và sổ hộ khẩu thường trú hoặc giấy đăng ký tạm trú đối
với đối tượng được quy định tại khoản 4 Điều 3 và Điều 4;
+ Sổ hưởng trợ cấp hàng tháng của cha hoặc mẹ bị tai nạn lao động hoặc
mắc bệnh nghề nghiệp do tổ chức bảo hiểm xã hội cấp do tai nạn lao động đối với
đối tượng được quy định tại Điều 5.
2. Thời gian và địa điểm sinh viên nộp hồ sơ xét miễn, giảm học phí
a) Thời gian
- Đối với học kỳ I: Sinh viên nộp hồ sơ xét miễn, giảm học phí trong thời
gian từ đầu năm học đến hết tháng 10.
- Đối với học kỳ II: Sinh viên nộp hồ sơ xét miễn, giảm học phí trong thời
gian từ đầu tháng 02 đến hết tháng 3.
Nhà trường không chịu trách nhiệm hoàn trả học phí cho những sinh viên
không nộp hồ sơ theo đúng thời gian quy định.
b) Địa điểm:
Sinh viên nộp hồ sơ đề nghị miễn, giảm học phí tại Văn phòng Một cửa các
Cơ sở đào tạo sinh viên đang học tập.
[Ghi chú hiệu đính bản gốc — KHÔNG thay đổi văn bản pháp lý: Tại Điều 8 Khoản 1 bản PDF gốc trang 4 có lỗi in lệch số khoản dẫn chiếu: (i) mục giấy xác nhận khuyết tật in 'Khoản 2 Điều 3 và Điều 6' (đối tượng khuyết tật thực tế ở Khoản 3 Điều 3, sinh viên khuyết tật hộ nghèo/cận nghèo ở Điều 7); (ii) mục giấy chứng nhận hộ nghèo/cận nghèo in 'Khoản 3 Điều 3 và Điều 7' (đối tượng dân tộc thiểu số hộ nghèo/cận nghèo thực tế ở Khoản 4 Điều 3, hỗ trợ chi phí học tập ở Điều 6); (iii) mục sổ hộ khẩu/tạm trú in 'khoản 4 Điều 3 và Điều 4' (đối tượng dân tộc thiểu số rất ít người thực tế ở Khoản 5 Điều 3).]$c2754_8$, 4, $dd2754_8$2754/QĐ-ĐHCNGTVT > Chương V > Điều 8 (Trang 4)$dd2754_8$, 557, NULL),
        ('63263277-3c73-53cb-8816-5c342d9d706d'::uuid, '8702788c-42cb-59d4-a4d0-6a01d68608cc'::uuid, '268e6773-a1ad-5fb6-a67d-641475a2fe24'::uuid, 9, $c2754_9$CHƯƠNG IV [Ghi chú hiệu đính bản gốc: in nhầm số chương, đúng thứ tự là CHƯƠNG VI]
TỔ CHỨC THỰC HIỆN
Điều 9. Tổ chức thực hiện
1. Sinh viên thuộc diện được miễn, giảm học phí phải nộp đầy đủ, đúng
hạn hồ sơ theo quy định để được Nhà trường xét duyệt hưởng chế độ miễn, giảm
học phí.
2. Việc xét miễn, giảm học phí và hỗ trợ chi phí học tập cho sinh viên được
tiến hành theo học kỳ. Sinh viên thuộc diện miễn, giảm học phí chỉ làm 01 bộ hồ
sơ nộp lần đầu cho cả khóa học. Riêng đối với sinh viên thuộc diện hộ nghèo, hộ
cận nghèo thì vào đầu năm hành chính phải nộp bổ sung giấy chứng nhận hộ
nghèo, hộ cận nghèo để làm căn cứ xem xét miễn, giảm học phí cho các kỳ học
thuộc năm đó.
3. Sinh viên thuộc diện được miễn, giảm học phí mà cùng một lúc học ở
nhiều trường và đã được xét hưởng chế độ miễn, giảm học phí ở trường khác thì
sẽ không được xét hưởng chế độ miễn, giảm học phí tại Trường ĐH Công nghệ
GTVT.
4. Sinh viên diện miễn, giảm học phí tạm dừng học tập, khi xin học trở lại
phải làm đơn xin tiếp tục hưởng chế độ miễn, giảm học phí (đơn theo mẫu chung
và ghi rõ diện tạm dừng, nay xin học trở lại).
5. Kinh phí cấp bù tiền miễn giảm học phí do Nhà nước cấp. Nhà trường
thực hiện chi trả tiền miễn, giảm học phí khi có kinh phí cấp bù của Nhà nước.
Lịch trả lại học phí cho sinh viên được thông báo tại Website của Nhà trường.$c2754_9$, 4, $dd2754_9$2754/QĐ-ĐHCNGTVT > Chương VI [in nhầm IV] > Điều 9 (Trang 4–5)$dd2754_9$, 298, NULL),
        ('8d733264-e7f3-5ae4-9681-8069da1c9114'::uuid, '8702788c-42cb-59d4-a4d0-6a01d68608cc'::uuid, '1381516f-2cfd-5143-a127-08197871275f'::uuid, 10, $c2754_10$Điều 10. Trách nhiệm thi hành.
1. Các khoa, viện chuyên ngành và GVCN có trách nhiệm triển khai quy
định tới sinh viên. Đôn đốc sinh viên hoàn thành các thủ tục cần thiết theo hướng
dẫn của Quy định này.
Sinh viên nộp hồ sơ xét duyệt miễn, giảm, hỗ trợ chi phí theo đúng hạn quy
định.
2. Phòng Đào tạo
- Tháng 6 hàng năm Phòng Đào tạo tổng hợp số lượng người học thực tế
thuộc diện được miễn, giảm học phí, hỗ trợ chi phí học tập gửi Phòng Tài chính
kế toán xây dựng dự toán cấp bù kinh phí.
- Hướng dẫn thực hiện quy định miễn giảm học phí và hỗ trợ chi phí học
tập;
- Tiếp nhận, kiểm tra hồ sơ và lập danh sách từng loại đối tượng;
- Chủ trì việc xét hồ sơ miễn, giảm học phí và trình Hiệu trưởng danh sách
sinh viên được miễn, giảm học phí từng học kỳ.
3. Phòng Tài chính - Kế toán:
Phối hợp với phòng Đào tạo lập dự toán kinh phí miễn giảm học phí hàng
năm, thực hiện nhận kinh phí cấp bù học phí và chủ trì việc chi trả tiền miễn,
giảm học phí cho sinh viên.$c2754_10$, 5, $dd2754_10$2754/QĐ-ĐHCNGTVT > Chương VI [in nhầm IV] > Điều 10 (Trang 5)$dd2754_10$, 214, NULL),
        ('ce2484c9-ad71-5c8e-8c21-af33a92345e2'::uuid, '8702788c-42cb-59d4-a4d0-6a01d68608cc'::uuid, '8a7130bc-ff94-54b3-9e27-5837443cb929'::uuid, 11, $c2754_11$Điều 11. Hiệu lực thi hành
Quy định này có hiệu lực kể từ học kỳ I năm học 2024 - 2025. Các văn bản
trước đây trái với Quy định này đều bị bãi bỏ.
Trong quá trình thực hiện nếu có vướng mắc phát sinh cần điều chỉnh, các
đơn vị kịp thời phản ánh về phòng Đào tạo để tổng hợp báo cáo Hiệu trưởng xem
xét, sửa đổi, bổ sung cho phù hợp.
KT. HIỆU TRƯỞNG
PHÓ HIỆU TRƯỞNG
TS. Nguyễn Văn Lâm$c2754_11$, 6, $dd2754_11$2754/QĐ-ĐHCNGTVT > Chương VI [in nhầm IV] > Điều 11 (Trang 6)$dd2754_11$, 87, NULL),
        ('20c47256-2f09-5712-b8a4-66cd3ee97f53'::uuid, '79113b3f-0193-5680-998f-343ae8af22c3'::uuid, '863f6a98-0312-5baf-93b9-0a4c7d3fb66e'::uuid, 1, $c238_1$CHÍNH PHỦ
CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM
Độc lập - Tự do - Hạnh phúc

Số: 238/2025/NĐ-CP
Hà Nội, ngày 03 tháng 9 năm 2025

NGHỊ ĐỊNH
Quy định về chính sách học phí, miễn, giảm, hỗ trợ học phí, hỗ trợ chi phí học tập và giá dịch vụ trong lĩnh vực giáo dục, đào tạo

Căn cứ Luật Tổ chức Chính phủ số 63/2025/QH15;
Căn cứ Luật Tổ chức chính quyền địa phương số 72/2025/QH15;
Căn cứ Luật Giáo dục số 43/2019/QH15;
Căn cứ Luật Giáo dục nghề nghiệp số 74/2014/QH13;
Căn cứ Luật Giáo dục đại học số 08/2012/QH13 được sửa đổi, bổ sung bởi Luật số 34/2018/QH14;
Căn cứ Luật Ngân sách nhà nước số 89/2025/QH15;
Căn cứ Luật Giá số 16/2023/QH15;
Căn cứ Nghị quyết số 217/2025/QH15 của Quốc hội về miễn, hỗ trợ học phí đối với trẻ em mầm non, học sinh phổ thông, người học chương trình giáo dục phổ thông trong cơ sở giáo dục thuộc hệ thống giáo dục quốc dân;
Theo đề nghị của Bộ trưởng Bộ Giáo dục và Đào tạo;
Chính phủ ban hành Nghị định quy định về chính sách học phí, miễn, giảm, hỗ trợ học phí, hỗ trợ chi phí học tập và giá dịch vụ trong lĩnh vực giáo dục, đào tạo.$c238_1$, 1, $dd238_1$238/2025/NĐ-CP > Phần mở đầu (Trang 1)$dd238_1$, 222, NULL),
        ('335e8f3e-bf81-5ae6-9af0-e660a69c9e44'::uuid, '79113b3f-0193-5680-998f-343ae8af22c3'::uuid, '010ee7c5-1605-5ee1-93de-aa529d1c4078'::uuid, 2, $c238_2$Điều 15. Đối tượng được miễn học phí

1. Trẻ em mầm non, học sinh phổ thông, người học chương trình giáo dục phổ thông (học viên theo học chương trình giáo dục thường xuyên cấp trung học cơ sở và học viên theo học chương trình giáo dục thường xuyên cấp trung học phổ thông) trong cơ sở giáo dục công lập thuộc hệ thống giáo dục quốc dân.

2. Các đối tượng theo quy định tại Pháp lệnh Ưu đãi người có công với cách mạng nếu đang theo học tại các cơ sở giáo dục thuộc hệ thống giáo dục quốc dân.

3. Học sinh, sinh viên trong các cơ sở giáo dục nghề nghiệp và giáo dục đại học là người khuyết tật.

4. Người học từ 16 tuổi đến 22 tuổi đang học giáo dục đại học văn bằng thứ nhất thuộc đối tượng hưởng trợ cấp xã hội hàng tháng theo quy định tại khoản 1 và khoản 2 Điều 5 Nghị định số 20/2021/NĐ-CP ngày 15 tháng 3 năm 2021 của Chính phủ về chính sách trợ giúp xã hội đối với đối tượng bảo trợ xã hội. Người học các trình độ trung cấp, cao đẳng mồ côi cả cha lẫn mẹ, không nơi nương tựa theo quy định của Luật Giáo dục nghề nghiệp.

5. Học sinh, sinh viên hệ cử tuyển (kể cả học sinh cử tuyển học nghề nội trú với thời gian đào tạo từ 3 tháng trở lên) theo quy định của Chính phủ về chế độ cử tuyển vào các cơ sở giáo dục đại học và giáo dục nghề nghiệp thuộc hệ thống giáo dục quốc dân.

6. Học sinh trường dự bị đại học, khoa dự bị đại học.

7. Học sinh, sinh viên học tại các cơ sở giáo dục nghề nghiệp và giáo dục đại học là người dân tộc thiểu số có cha hoặc mẹ hoặc cả cha và mẹ hoặc ông, bà (trong trường hợp ở với ông, bà) thuộc hộ nghèo hoặc hộ cận nghèo theo quy định của Thủ tướng Chính phủ.

8. Sinh viên học chuyên ngành Mác-Lênin và Tư tưởng Hồ Chí Minh.

9. Học viên sau đại học trình độ thạc sĩ, tiến sĩ, chuyên khoa cấp I, chuyên khoa cấp II, bác sĩ nội trú chuyên khoa chuyên ngành tâm thần, giải phẫu bệnh, pháp y, pháp y tâm thần, truyền nhiễm và hồi sức cấp cứu tại cơ sở giáo dục công lập thuộc khối ngành sức khỏe.

10. Học sinh, sinh viên người dân tộc thiểu số rất ít người theo quy định của Chính phủ về quy định chính sách đối với trẻ mẫu giáo, học sinh, sinh viên dân tộc thiểu số rất ít người ở vùng có điều kiện kinh tế - xã hội khó khăn hoặc đặc biệt khó khăn theo quy định hiện hành của cơ quan có thẩm quyền.

11. Người học thuộc đối tượng của các chương trình, đề án được miễn học phí theo quy định của Chính phủ, Thủ tướng Chính phủ.$c238_2$, 14, $dd238_2$238/2025/NĐ-CP > Điều 15 > Khoản 1–11 (Trang 14)$dd238_2$, 519, NULL),
        ('67da4603-0888-55d3-b244-6fbd34042b68'::uuid, '79113b3f-0193-5680-998f-343ae8af22c3'::uuid, 'c03ae1ef-c38a-5ea2-84e2-f5bf8c1389dc'::uuid, 3, $c238_3$Điều 15. Đối tượng được miễn học phí (tiếp theo)

12. Người tốt nghiệp trung học cơ sở học tiếp lên trình độ trung cấp.

13. Người học các trình độ trung cấp, cao đẳng, đối với các ngành, nghề khó tuyển sinh nhưng xã hội có nhu cầu theo danh mục do Bộ Giáo dục và Đào tạo quy định.

14. Người học các ngành, nghề chuyên môn đặc thù đáp ứng yêu cầu phát triển kinh tế - xã hội, quốc phòng, an ninh theo quy định của Luật Giáo dục nghề nghiệp. Các ngành, nghề chuyên môn đặc thù do Chính phủ, Thủ tướng Chính phủ quy định.$c238_3$, 15, $dd238_3$238/2025/NĐ-CP > Điều 15 > Khoản 12–14 (Trang 15)$dd238_3$, 111, NULL),
        ('66de549d-ab0b-504b-9b90-ee7df75f3927'::uuid, '79113b3f-0193-5680-998f-343ae8af22c3'::uuid, 'c03ae1ef-c38a-5ea2-84e2-f5bf8c1389dc'::uuid, 4, $c238_4$Điều 16. Đối tượng được giảm học phí và hỗ trợ học phí

1. Các đối tượng được giảm 70% học phí gồm:

a) Học sinh, sinh viên học các ngành nghệ thuật truyền thống và đặc thù trong các cơ sở giáo dục nghề nghiệp, cơ sở giáo dục đại học công lập, tư thục có đào tạo về văn hóa - nghệ thuật bao gồm: nhạc công kịch hát dân tộc, nhạc công truyền thống Huế, đờn ca tài tử Nam Bộ, diễn viên sân khấu kịch hát, nghệ thuật biểu diễn dân ca, nghệ thuật ca trù, nghệ thuật bài chòi, biểu diễn nhạc cụ truyền thống.

b) Học sinh, sinh viên học các chuyên ngành nhã nhạc cung đình, chèo, tuồng, cải lương, múa, xiếc; một số nghề học nặng nhọc, độc hại, nguy hiểm đối với giáo dục nghề nghiệp theo danh mục các nghề học nặng nhọc, độc hại, nguy hiểm do cơ quan quản lý nhà nước về giáo dục nghề nghiệp ở trung ương quy định.

c) Học sinh, sinh viên trong các cơ sở giáo dục nghề nghiệp, cơ sở giáo dục đại học là người dân tộc thiểu số (ngoài đối tượng dân tộc thiểu số rất ít người) mà bản thân và cha hoặc mẹ có nơi thường trú tại thôn/bản đặc biệt khó khăn, xã khu vực III vùng đồng bào dân tộc thiểu số và miền núi, xã đặc biệt khó khăn vùng bãi ngang, ven biển và hải đảo theo quy định của cơ quan có thẩm quyền.

2. Các đối tượng được giảm 50% học phí gồm: học sinh, sinh viên trong các cơ sở giáo dục nghề nghiệp, cơ sở giáo dục đại học có cha hoặc mẹ bị tai nạn lao động hoặc mắc bệnh nghề nghiệp được hưởng trợ cấp thường xuyên.

3. Đối tượng được hỗ trợ học phí gồm:

a) Trẻ em mầm non, học sinh phổ thông, người học chương trình giáo dục phổ thông (học viên theo học chương trình giáo dục thường xuyên cấp trung học cơ sở và học viên theo học chương trình giáo dục thường xuyên cấp trung học phổ thông) trong cơ sở giáo dục dân lập, tư thục thuộc hệ thống giáo dục quốc dân.

b) Học viên sau đại học trình độ thạc sĩ, tiến sĩ, chuyên khoa cấp I, chuyên khoa cấp II, bác sĩ nội trú chuyên khoa chuyên ngành tâm thần, giải phẫu bệnh, pháp y, pháp y tâm thần, truyền nhiễm và hồi sức cấp cứu tại cơ sở giáo dục tư thục thuộc khối ngành sức khỏe.$c238_4$, 15, $dd238_4$238/2025/NĐ-CP > Điều 16 (Trang 15)$dd238_4$, 441, NULL),
        ('87257cee-d111-5f24-b394-3bc2a79f658e'::uuid, '79113b3f-0193-5680-998f-343ae8af22c3'::uuid, '28111af6-e016-58cd-80d3-2f0406ef3fcf'::uuid, 5, $c238_5$Điều 17. Đối tượng được hỗ trợ chi phí học tập

1. Trẻ em mầm non, học sinh phổ thông, học viên học tại cơ sở giáo dục thường xuyên theo chương trình giáo dục phổ thông mồ côi cả cha lẫn mẹ.

2. Trẻ em mầm non, học sinh phổ thông, học viên học tại cơ sở giáo dục thường xuyên theo chương trình giáo dục phổ thông là người khuyết tật.

3. Trẻ em mầm non, học sinh phổ thông, học viên học tại cơ sở giáo dục thường xuyên theo chương trình giáo dục phổ thông có cha hoặc mẹ hoặc cả cha và mẹ hoặc ông bà (trong trường hợp ở với ông bà) thuộc diện hộ nghèo theo quy định của Thủ tướng Chính phủ.

4. Trẻ em học mầm non, học sinh phổ thông, học viên học tại cơ sở giáo dục thường xuyên theo chương trình giáo dục phổ thông mà bản thân và cha hoặc mẹ hoặc người giám hộ (trong trường hợp ở với người giám hộ) có nơi thường trú và đang học tại cơ sở giáo dục ở thôn/bản đặc biệt khó khăn, xã khu vực III vùng đồng bào dân tộc thiểu số và miền núi, xã đặc biệt khó khăn vùng bãi ngang, ven biển và hải đảo theo quy định của cơ quan có thẩm quyền hoặc học tại cơ sở giáo dục trên địa bàn khác theo quy định của địa phương trong trường hợp trên địa bàn thôn/bản đặc biệt khó khăn, xã khu vực III vùng đồng bào dân tộc thiểu số và miền núi, xã đặc biệt khó khăn vùng bãi ngang, ven biển và hải đảo không có cơ sở giáo dục.$c238_5$, 16, $dd238_5$238/2025/NĐ-CP > Điều 17 (Trang 16)$dd238_5$, 291, NULL),
        ('f6b48567-d8ab-56dd-b634-4ea952e3db86'::uuid, '79113b3f-0193-5680-998f-343ae8af22c3'::uuid, '28111af6-e016-58cd-80d3-2f0406ef3fcf'::uuid, 6, $c238_6$Điều 18. Hồ sơ thủ tục, trình tự thực hiện miễn, giảm học phí, hỗ trợ học phí và hỗ trợ chi phí học tập

1. Hồ sơ thủ tục, trình tự thực hiện miễn học phí trong cơ sở giáo dục mầm non công lập, cơ sở giáo dục phổ thông công lập, cơ sở giáo dục công lập thực hiện chương trình giáo dục phổ thông.

Trẻ em mầm non, học sinh phổ thông, người học chương trình giáo dục phổ thông trong cơ sở giáo dục không phải nộp đơn đề nghị miễn, hỗ trợ học phí. Trong vòng 10 ngày làm việc kể từ ngày khai giảng năm học, Hiệu trưởng nhà trường có trách nhiệm lập và phê duyệt danh sách người học được miễn học phí.

2. Hồ sơ thủ tục, trình tự thực hiện hỗ trợ học phí trong cơ sở giáo dục mầm non dân lập, tư thục, cơ sở giáo dục phổ thông tư thục, cơ sở giáo dục thực hiện chương trình giáo dục phổ thông tư thục, cơ sở giáo dục mầm non, giáo dục phổ thông trong các trường đại học, cao đẳng, viện nghiên cứu.

Trẻ em mầm non, học sinh phổ thông, người học chương trình giáo dục phổ thông trong cơ sở giáo dục không phải nộp đơn đề nghị miễn, hỗ trợ học phí. Trong vòng 10 ngày làm việc kể từ ngày khai giảng năm học, Hiệu trưởng nhà trường có trách nhiệm lập danh sách người học được hỗ trợ học phí, kèm mức hỗ trợ học phí do Hội đồng nhân dân tỉnh, thành phố trực thuộc trung ương ban hành gửi Ủy ban nhân dân xã, phường, đặc khu trực thuộc cấp tỉnh hoặc Sở Giáo dục và Đào tạo (theo phân cấp quản lý nhà nước về giáo dục, đào tạo) thẩm định, phê duyệt.$c238_6$, 16, $dd238_6$238/2025/NĐ-CP > Điều 18 > Khoản 1–2 (Trang 16–17)$dd238_6$, 316, NULL),
        ('e1a4f9a8-c05c-55fe-9308-3d98eba29e10'::uuid, '79113b3f-0193-5680-998f-343ae8af22c3'::uuid, 'ae15a757-0edd-56bd-b7ad-5a39296612e4'::uuid, 7, $c238_7$Điều 18. Hồ sơ thủ tục, trình tự thực hiện miễn, giảm học phí, hỗ trợ học phí và hỗ trợ chi phí học tập (tiếp theo)

3. Hồ sơ thủ tục, trình tự thực hiện miễn, giảm học phí trong cơ sở giáo dục nghề nghiệp và giáo dục đại học công lập.

Trong vòng 45 ngày làm việc kể từ ngày nhập học, người học thuộc đối tượng được miễn, giảm học phí nộp đơn theo mẫu tại Phụ lục III Nghị định này, kèm theo bản sao chứng thực hoặc bản sao kèm bản chính để đối chiếu hoặc bản sao từ sổ gốc giấy tờ trong các trường hợp sau: Giấy xác nhận của cơ quan quản lý đối với người có công áp dụng đối với đối tượng quy định tại khoản 2 Điều 15 Nghị định này; Giấy xác nhận khuyết tật áp dụng đối với đối tượng quy định tại khoản 3 Điều 15 Nghị định này; Quyết định về việc trợ cấp xã hội hoặc Giấy xác nhận mồ côi cả cha lẫn mẹ do Ủy ban nhân dân xã, phường, đặc khu trực thuộc cấp tỉnh áp dụng đối với đối tượng quy định tại khoản 3, khoản 4 Điều 15 Nghị định này; Giấy xác nhận hộ nghèo hoặc hộ cận nghèo do Ủy ban nhân dân xã, phường, đặc khu trực thuộc cấp tỉnh cấp áp dụng đối với đối tượng quy định tại khoản 7 Điều 15 Nghị định này; Bằng tốt nghiệp trung học cơ sở hoặc giấy xác nhận tốt nghiệp tạm thời hoặc xác nhận học bạ việc hoàn thành chương trình trung học cơ sở của hiệu trưởng áp dụng đối với đối tượng quy định tại khoản 12 Điều 15 Nghị định này; Quyết định hưởng trợ cấp hàng tháng của cha hoặc mẹ bị tai nạn lao động hoặc mắc bệnh nghề nghiệp do cơ quan bảo hiểm xã hội cấp áp dụng đối với đối tượng quy định tại khoản 2 Điều 16 Nghị định này và gửi cơ sở giáo dục theo một trong các hình thức gồm nộp trực tiếp hoặc qua bưu điện hoặc qua cổng dịch vụ công quốc gia (trường hợp người học nộp hồ sơ sau thời hạn quy định nêu trên thì được xem xét hưởng chính sách kể từ thời điểm nộp hồ sơ cho đơn vị tiếp nhận hồ sơ theo quy định).

Trong vòng 10 ngày làm việc kể từ khi kết thúc thời hạn nộp hồ sơ đề nghị miễn, giảm học phí, Thủ trưởng cơ sở giáo dục nghề nghiệp và giáo dục đại học có trách nhiệm xét duyệt hồ sơ và phê duyệt danh sách người học được miễn, giảm học phí.$c238_7$, 17, $dd238_7$238/2025/NĐ-CP > Điều 18 > Khoản 3 (Trang 17)$dd238_7$, 465, NULL),
        ('002ece01-5421-592d-bf34-e23f069641cd'::uuid, '79113b3f-0193-5680-998f-343ae8af22c3'::uuid, '6cbec0f3-185c-58c6-9c42-8d03b2ca23c3'::uuid, 8, $c238_8$Điều 18. Hồ sơ thủ tục, trình tự thực hiện miễn, giảm học phí, hỗ trợ học phí và hỗ trợ chi phí học tập (tiếp theo)

7. Người học thuộc diện miễn, giảm học phí và hỗ trợ chi phí học tập chỉ phải làm 01 bộ hồ sơ nộp lần đầu cho cả thời gian học tập. Riêng đối với người học thuộc diện hộ nghèo, hộ cận nghèo thì vào mỗi đầu học kỳ phải nộp bổ sung giấy xác nhận hộ nghèo, hộ cận nghèo để làm căn cứ xem xét miễn, giảm học phí và hỗ trợ chi phí học tập cho kỳ học tiếp theo.$c238_8$, 19, $dd238_8$238/2025/NĐ-CP > Điều 18 > Khoản 7 (Trang 19)$dd238_8$, 111, NULL),
        ('46793e9f-019d-5277-89ae-48c4038fe74a'::uuid, '79113b3f-0193-5680-998f-343ae8af22c3'::uuid, '146d2f81-bc82-599f-8d29-40430e8cc6f0'::uuid, 9, $c238_9$Điều 19. Cơ chế miễn, giảm học phí, hỗ trợ học phí và hỗ trợ chi phí học tập (tiếp theo)

4. Trường hợp có sự trùng lặp về đối tượng hưởng chính sách miễn, giảm, hỗ trợ học phí và hỗ trợ chi phí học tập quy định tại Nghị định này với các văn bản quy phạm pháp luật khác đang thực hiện có mức hỗ trợ cao hơn thì được hưởng theo mức hỗ trợ cao hơn quy định tại văn bản pháp luật khác.

5. Không áp dụng miễn, giảm, hỗ trợ học phí đối với trường hợp đang hưởng lương hoặc sinh hoạt phí khi đi học, các trường hợp học cao học, nghiên cứu sinh (trừ đối tượng quy định tại khoản 9, khoản 11 Điều 15 và điểm b khoản 3 Điều 16 Nghị định này).

6. Không áp dụng chế độ miễn, giảm, hỗ trợ học phí đối với người học trong trường hợp đã hưởng chế độ này tại một cơ sở giáo dục nghề nghiệp hoặc cơ sở giáo dục đại học, nay tiếp tục học thêm ở một cơ sở giáo dục nghề nghiệp và giáo dục đại học khác cùng cấp học và trình độ đào tạo. Nếu người học thuộc đối tượng được miễn, giảm học phí đồng thời học ở nhiều cơ sở giáo dục hoặc nhiều khoa, nhiều ngành trong cùng một cơ sở giáo dục thì chỉ được hưởng một chế độ miễn, giảm học phí.

7. Không áp dụng chế độ miễn, giảm, hỗ trợ học phí đối với người học theo hình thức giáo dục thường xuyên các chương trình giáo dục đáp ứng yêu cầu của người học, cập nhật kiến thức, kỹ năng, chuyển giao công nghệ, đào tạo, bồi dưỡng nâng cao năng lực nghề nghiệp hoặc đào tạo, bồi dưỡng ngắn hạn; trừ trường hợp người học chương trình giáo dục thường xuyên để cấp văn bằng của hệ thống giáo dục quốc dân.

8. Không áp dụng chế độ miễn, giảm, hỗ trợ học phí và hỗ trợ chi phí học tập trong thời gian người học bị kỷ luật ngừng học hoặc buộc thôi học, bảo lưu, học lưu ban, học lại, học bổ sung. Trường hợp người học phải dừng học; học lại, bảo lưu, lưu ban (không quá một lần) do ốm đau, tai nạn hoặc dừng học vì lý do bất khả kháng không do kỷ luật hoặc tự thôi học thì thủ trưởng cơ sở giáo dục xem xét cho tiếp tục học tập theo quy định và tiếp tục được hưởng chính sách hỗ trợ quy định tại Nghị định này.

9. Kinh phí cấp bù miễn, giảm, hỗ trợ học phí, hỗ trợ chi phí học tập, hỗ trợ học phí được cấp theo thời gian học thực tế nhưng không quá 9 tháng/năm học đối với trẻ em mầm non, học sinh phổ thông, học viên tại cơ sở giáo dục thường xuyên theo chương trình giáo dục phổ thông và theo thời gian học thực tế nhưng không quá 10 tháng/năm học đối với học sinh, sinh viên học tại các cơ sở giáo dục nghề nghiệp, giáo dục đại học và thực hiện chi trả cho người học 2 lần trong năm vào đầu các học kỳ của năm học.

10. Nhà nước cấp trực tiếp tiền hỗ trợ chi phí học tập cho các đối tượng quy định tại Điều 17 Nghị định này với mức 150.000 đồng/học sinh/tháng để mua sách, vở và các đồ dùng học tập khác. Thời gian được hưởng theo thời gian học thực tế và không quá 9 tháng/năm học và thực hiện chi trả 2 lần trong năm vào đầu các học kỳ của năm học.$c238_9$, 21, $dd238_9$238/2025/NĐ-CP > Điều 19 > Khoản 4–10 (Trang 21)$dd238_9$, 637, NULL),
        ('da6781f9-53e8-5b4e-a1ed-f1b06e9fa271'::uuid, '79113b3f-0193-5680-998f-343ae8af22c3'::uuid, '18d0d497-ad4f-51d3-b9a5-fbe5c39c973d'::uuid, 10, $c238_10$Điều 19. Cơ chế miễn, giảm học phí, hỗ trợ học phí và hỗ trợ chi phí học tập (tiếp theo)

11. Trường hợp cha mẹ (hoặc người giám hộ) của trẻ em mầm non, học sinh phổ thông, học viên học tại cơ sở giáo dục thường xuyên theo chương trình giáo dục phổ thông, học sinh, sinh viên học tại các cơ sở giáo dục nghề nghiệp, giáo dục đại học đã nộp hồ sơ đúng theo quy định tại Nghị định này chưa nhận được tiền cấp bù miễn, giảm, hỗ trợ học phí và hỗ trợ chi phí học tập theo thời hạn quy định thì được truy lĩnh hoặc giảm trừ trong lần chi trả tiếp theo.$c238_10$, 22, $dd238_10$238/2025/NĐ-CP > Điều 19 > Khoản 11 (Trang 22)$dd238_10$, 122, NULL),
        ('0dc82763-e618-513e-b71a-d7eeb7bf3a5f'::uuid, '79113b3f-0193-5680-998f-343ae8af22c3'::uuid, '759e5afc-a03f-5c6d-aa56-e80097f82ee3'::uuid, 11, $c238_11$Chương VI
ĐIỀU KHOẢN THI HÀNH

Điều 28. Tổ chức thực hiện

1. Bộ trưởng Bộ Giáo dục và Đào tạo theo thẩm quyền chủ trì, phối hợp với các bộ, ngành liên quan hướng dẫn tổ chức thực hiện Nghị định này.

2. Căn cứ chính sách phát triển kinh tế - xã hội và các chỉ số lạm phát, tốc độ tăng trưởng kinh tế hằng năm, Hội đồng nhân dân tỉnh, thành phố trực thuộc trung ương, cơ sở giáo dục nghề nghiệp và cơ sở giáo dục đại học công lập quyết định điều chỉnh mức học phí hằng năm nhưng không vượt quá mức trần học phí quy định tại Nghị định này tương ứng với từng cấp học, khối ngành, chương trình, trình độ đào tạo, năm học và mức độ tự chủ tài chính.

Cơ chế thu, quản lý học phí đối với các cơ sở giáo dục thuộc hệ thống giáo dục quốc dân và chính sách miễn, giảm, hỗ trợ học phí, hỗ trợ chi phí học tập; nguyên tắc xác định giá dịch vụ trong lĩnh vực giáo dục, đào tạo thực hiện theo quy định tại Nghị định này.

3. Trường hợp cơ quan giải quyết thủ tục hành chính khai thác dữ liệu điện tử đã có trong Cơ sở dữ liệu quốc gia về dân cư, các cơ sở dữ liệu chuyên ngành khác và cơ sở dữ liệu có đầy đủ thông tin, hồ sơ theo yêu cầu của Nghị định này thì cha, mẹ, người giám hộ, người học không phải nộp các giấy tờ có liên quan để hưởng chính sách miễn, giảm học phí, hỗ trợ học phí và hỗ trợ chi phí học tập.

4. Học sinh, sinh viên, học viên cao học, nghiên cứu sinh học một trong các chuyên ngành Lao, Phong, Tâm thần, Giám định pháp Y, Pháp y tâm thần và Giải phẫu bệnh tại các cơ sở đào tạo nhân lực y tế công lập theo chỉ tiêu đặt hàng của Nhà nước theo quy định tại khoản 14 Điều 15 Nghị định số 81/2021/NĐ-CP ngày 27 tháng 8 năm 2021 của Chính phủ quy định về cơ chế thu, quản lý học phí đối với cơ sở giáo dục thuộc hệ thống giáo dục quốc dân và chính sách miễn, giảm học phí, hỗ trợ chi phí học tập; giá dịch vụ trong lĩnh vực giáo dục, đào tạo được tiếp tục hưởng chính sách miễn học phí cho đến khi tốt nghiệp theo quy định.$c238_11$, 28, $dd238_11$238/2025/NĐ-CP > Chương VI > Điều 28 (Trang 28)$dd238_11$, 430, NULL),
        ('40419ff8-aae4-55e5-b514-14469a167470'::uuid, '79113b3f-0193-5680-998f-343ae8af22c3'::uuid, '759e5afc-a03f-5c6d-aa56-e80097f82ee3'::uuid, 12, $c238_12$Điều 29. Hiệu lực thi hành

1. Nghị định này có hiệu lực kể từ ngày ký ban hành và thay thế Nghị định số 81/2021/NĐ-CP ngày 27 tháng 8 năm 2021 của Chính phủ quy định về cơ chế thu, quản lý học phí đối với cơ sở giáo dục thuộc hệ thống giáo dục quốc dân và chính sách miễn, giảm học phí, hỗ trợ chi phí học tập; giá dịch vụ trong lĩnh vực giáo dục, đào tạo và Nghị định số 97/2023/NĐ-CP ngày 31 tháng 12 năm 2023 của Chính phủ sửa đổi, bổ sung một số điều của Nghị định số 81/2021/NĐ-CP của Chính phủ quy định về cơ chế thu, quản lý học phí đối với cơ sở giáo dục thuộc hệ thống giáo dục quốc dân và chính sách miễn, giảm học phí, hỗ trợ chi phí học tập; giá dịch vụ trong lĩnh vực giáo dục, đào tạo.

2. Các Bộ trưởng, Thủ trưởng cơ quan ngang bộ, Thủ trưởng cơ quan thuộc Chính phủ, Chủ tịch Ủy ban nhân dân tỉnh, thành phố trực thuộc trung ương, các tổ chức, cá nhân có liên quan chịu trách nhiệm thi hành Nghị định này.

TM. CHÍNH PHỦ
KT. THỦ TƯỚNG
PHÓ THỦ TƯỚNG
Lê Thành Long$c238_12$, 28, $dd238_12$238/2025/NĐ-CP > Chương VI > Điều 29 (Trang 28–29)$dd238_12$, 214, NULL);

    INSERT INTO public.tai_lieu_chu_de (ma_tai_lieu, ma_chu_de) VALUES
        (v_tl_2754, 'HOC_PHI_HOC_BONG'),
        (v_tl_238, 'HOC_PHI_HOC_BONG');

    INSERT INTO public.tai_lieu_doi_tuong (ma_tai_lieu, ma_doi_tuong) VALUES
        (v_tl_2754, 'SINH_VIEN'),
        (v_tl_238, 'SINH_VIEN');

    INSERT INTO audit_ops.audit_d5_created_doc_objects (run_id, object_table, object_id) VALUES
        (v_run_id, 'tai_lieu', '1abe8b3b-0119-5bca-8d18-34ab6ba9e0d9'),
        (v_run_id, 'phien_ban_tai_lieu', '8702788c-42cb-59d4-a4d0-6a01d68608cc'),
        (v_run_id, 'trang_tai_lieu', '217eea0e-5115-50a5-b869-2ddc6072ca61'),
        (v_run_id, 'trang_tai_lieu', '80a4c131-38a8-5572-b91a-e318a9cfe41b'),
        (v_run_id, 'trang_tai_lieu', 'b65d9f8e-015c-5cf8-a21f-57e3aff16b8d'),
        (v_run_id, 'trang_tai_lieu', '268e6773-a1ad-5fb6-a67d-641475a2fe24'),
        (v_run_id, 'trang_tai_lieu', '1381516f-2cfd-5143-a127-08197871275f'),
        (v_run_id, 'trang_tai_lieu', '8a7130bc-ff94-54b3-9e27-5837443cb929'),
        (v_run_id, 'doan_tai_lieu', '29ededb3-c936-50e9-9f9e-0155a27b87e9'),
        (v_run_id, 'doan_tai_lieu', '92da696f-6e78-584d-9a89-fa44fdb63817'),
        (v_run_id, 'doan_tai_lieu', '2f64d866-9ddb-59e0-8338-c3ae08fe22e7'),
        (v_run_id, 'doan_tai_lieu', '60443534-37f6-5aaf-86d5-d9e1e59cb835'),
        (v_run_id, 'doan_tai_lieu', '44f49911-54e0-5817-afac-716f5cd69f8a'),
        (v_run_id, 'doan_tai_lieu', '4611f1d7-e04e-56ae-8d03-202e71c42254'),
        (v_run_id, 'doan_tai_lieu', '33b646f6-f9cf-5e46-be07-948cb6c02940'),
        (v_run_id, 'doan_tai_lieu', '38b3c5b6-3cac-5e2f-93d4-45550311b785'),
        (v_run_id, 'doan_tai_lieu', '63263277-3c73-53cb-8816-5c342d9d706d'),
        (v_run_id, 'doan_tai_lieu', '8d733264-e7f3-5ae4-9681-8069da1c9114'),
        (v_run_id, 'doan_tai_lieu', 'ce2484c9-ad71-5c8e-8c21-af33a92345e2'),
        (v_run_id, 'tai_lieu_chu_de', '1abe8b3b-0119-5bca-8d18-34ab6ba9e0d9:HOC_PHI_HOC_BONG'),
        (v_run_id, 'tai_lieu_doi_tuong', '1abe8b3b-0119-5bca-8d18-34ab6ba9e0d9:SINH_VIEN'),
        (v_run_id, 'tai_lieu', '9ef286c1-0636-51e6-8ca3-f5ff11c9be2e'),
        (v_run_id, 'phien_ban_tai_lieu', '79113b3f-0193-5680-998f-343ae8af22c3'),
        (v_run_id, 'trang_tai_lieu', '863f6a98-0312-5baf-93b9-0a4c7d3fb66e'),
        (v_run_id, 'trang_tai_lieu', '010ee7c5-1605-5ee1-93de-aa529d1c4078'),
        (v_run_id, 'trang_tai_lieu', 'c03ae1ef-c38a-5ea2-84e2-f5bf8c1389dc'),
        (v_run_id, 'trang_tai_lieu', '28111af6-e016-58cd-80d3-2f0406ef3fcf'),
        (v_run_id, 'trang_tai_lieu', 'ae15a757-0edd-56bd-b7ad-5a39296612e4'),
        (v_run_id, 'trang_tai_lieu', '6cbec0f3-185c-58c6-9c42-8d03b2ca23c3'),
        (v_run_id, 'trang_tai_lieu', '146d2f81-bc82-599f-8d29-40430e8cc6f0'),
        (v_run_id, 'trang_tai_lieu', '18d0d497-ad4f-51d3-b9a5-fbe5c39c973d'),
        (v_run_id, 'trang_tai_lieu', '759e5afc-a03f-5c6d-aa56-e80097f82ee3'),
        (v_run_id, 'doan_tai_lieu', '20c47256-2f09-5712-b8a4-66cd3ee97f53'),
        (v_run_id, 'doan_tai_lieu', '335e8f3e-bf81-5ae6-9af0-e660a69c9e44'),
        (v_run_id, 'doan_tai_lieu', '67da4603-0888-55d3-b244-6fbd34042b68'),
        (v_run_id, 'doan_tai_lieu', '66de549d-ab0b-504b-9b90-ee7df75f3927'),
        (v_run_id, 'doan_tai_lieu', '87257cee-d111-5f24-b394-3bc2a79f658e'),
        (v_run_id, 'doan_tai_lieu', 'f6b48567-d8ab-56dd-b634-4ea952e3db86'),
        (v_run_id, 'doan_tai_lieu', 'e1a4f9a8-c05c-55fe-9308-3d98eba29e10'),
        (v_run_id, 'doan_tai_lieu', '002ece01-5421-592d-bf34-e23f069641cd'),
        (v_run_id, 'doan_tai_lieu', '46793e9f-019d-5277-89ae-48c4038fe74a'),
        (v_run_id, 'doan_tai_lieu', 'da6781f9-53e8-5b4e-a1ed-f1b06e9fa271'),
        (v_run_id, 'doan_tai_lieu', '0dc82763-e618-513e-b71a-d7eeb7bf3a5f'),
        (v_run_id, 'doan_tai_lieu', '40419ff8-aae4-55e5-b514-14469a167470'),
        (v_run_id, 'tai_lieu_chu_de', '9ef286c1-0636-51e6-8ca3-f5ff11c9be2e:HOC_PHI_HOC_BONG'),
        (v_run_id, 'tai_lieu_doi_tuong', '9ef286c1-0636-51e6-8ca3-f5ff11c9be2e:SINH_VIEN');

    INSERT INTO public.tep_tai_lieu (
        ma_tep, phien_ban_id, ten_tep_goc, loai_tep, duong_dan_luu, kich_thuoc_bytes, ma_bam_sha256
    ) VALUES
        (v_tep_2754, v_pb_2754, 'QD_2754_2024_UTT_Mien_giam_hoc_phi.pdf', 'pdf', 'du_lieu/QUYET_DINH_2754_QD_DHCNGTVT.pdf', v_bytes_2754, v_sha_2754),
        (v_tep_238, v_pb_238, 'ND_238_2025_ND_CP.signed.pdf', 'pdf', 'du_lieu/NGHI_DINH_238_2025_ND_CP.pdf', v_bytes_238, v_sha_238);
    GET DIAGNOSTICS v_ins_tep_cnt = ROW_COUNT;
    IF v_ins_tep_cnt <> 2 THEN
        RAISE EXCEPTION 'ABORT_D5D3_INSERT_TEP_COUNT: %', v_ins_tep_cnt;
    END IF;

    INSERT INTO audit_ops.audit_created_files (
        run_id, ma_tep, phien_ban_id, ma_bam_sha256, kich_thuoc_bytes, duong_dan_luu
    ) VALUES
        (v_run_id, v_tep_2754, v_pb_2754, v_sha_2754, v_bytes_2754, 'du_lieu/QUYET_DINH_2754_QD_DHCNGTVT.pdf'),
        (v_run_id, v_tep_238, v_pb_238, v_sha_238, v_bytes_238, 'du_lieu/NGHI_DINH_238_2025_ND_CP.pdf');

    -- 2. Delete the 4 old 512 links of the 4 Group A Q&As ONLY
    DELETE FROM public.hoi_dap_nguon
     WHERE ma_lien_ket = ANY (ARRAY['47a7270d-7fa3-4d3b-ad29-c40dda5d544f'::uuid, '4abfe8af-04c1-4264-a35e-b9aadaf9de7d'::uuid, '6d524316-d3c2-4154-a2d5-ff0bba304329'::uuid, '89370055-1a3a-4537-90d5-71cf5284bad7'::uuid])
       AND tai_lieu_id = v_old_512_tl;
    GET DIAGNOSTICS v_del_old_cnt = ROW_COUNT;
    IF v_del_old_cnt <> 4 THEN
        RAISE EXCEPTION 'ABORT_D5D3_DELETE_OLD_512_COUNT: expected 4, got %', v_del_old_cnt;
    END IF;

    -- 3. Update the 4 Group A Q&As with exact answer_final (keeping CON_HIEU_LUC)
    CREATE TEMP TABLE _d5d3_qa_updates (
        ma_qa UUID,
        cau_tra_loi_moi TEXT,
        dieu_khoan_moi VARCHAR,
        so_trang_moi INT
    ) ON COMMIT DROP;

    INSERT INTO _d5d3_qa_updates VALUES
        ('0075b5f1-8805-4135-bf91-a815185d060f'::uuid, $qa_1$Chính sách miễn học phí (miễn toàn bộ mức học phí phải đóng) đối với sinh viên hệ đại học chính quy tại Trường Đại học Công nghệ GTVT áp dụng theo văn bản từng giai đoạn.
Từ học kỳ I năm học 2024 - 2025: thực hiện theo Điều 3 Quy định ban hành kèm Quyết định 2754/QĐ-ĐHCNGTVT (căn cứ Nghị định 81/2021/NĐ-CP và Nghị định 97/2023/NĐ-CP).
Từ ngày 03 tháng 9 năm 2025: thực hiện theo Điều 15 Nghị định 238/2025/NĐ-CP (thay thế Nghị định 81/2021/NĐ-CP và Nghị định 97/2023/NĐ-CP).
Các nhóm đối tượng sinh viên được miễn học phí gồm:
1. Người có công với cách mạng và thân nhân người có công với cách mạng theo Pháp lệnh Ưu đãi người có công với cách mạng (theo Điều 3 Khoản 1 QĐ 2754 gồm: con liệt sĩ; con thương binh; con bệnh binh; con của người được hưởng chính sách như thương binh; con của người hoạt động cách mạng trước ngày 01/01/1945 hoặc từ ngày 01/01/1945 đến ngày khởi nghĩa tháng 8/1945; con của Anh hùng LLVTND, Anh hùng Lao động trong thời kỳ kháng chiến; con của người hoạt động kháng chiến bị nhiễm chất độc hóa học; và các diện tại Khoản 1 Điều 3 QĐ 2754). Quy định không chia tỷ lệ suy giảm khả năng lao động đối với con thương binh, bệnh binh.
2. Sinh viên là người khuyết tật (áp dụng chung cho sinh viên khuyết tật theo Khoản 3 Điều 3 QĐ 2754 và Khoản 3 Điều 15 NĐ 238/2025/NĐ-CP).
3. Sinh viên là người dân tộc thiểu số thuộc hộ nghèo hoặc hộ cận nghèo (từ ngày 03 tháng 9 năm 2025 theo Khoản 7 Điều 15 NĐ 238/2025/NĐ-CP: có cha hoặc mẹ hoặc cả cha và mẹ hoặc ông, bà trong trường hợp ở với ông, bà thuộc hộ nghèo hoặc hộ cận nghèo theo quy định của Thủ tướng Chính phủ).
4. Sinh viên là người dân tộc thiểu số rất ít người (La Hủ, La Ha, Pà Thẻn, Lự, Ngái, Chứt, Lô Lô, Mảng, Cống, Cờ Lao, Bố Y, Si La, Pu Péo, Rơ Măm, BRâu, Ơ Đu) ở vùng có điều kiện kinh tế - xã hội khó khăn hoặc đặc biệt khó khăn.
5. Sinh viên bảo trợ xã hội từ 16 tuổi đến 22 tuổi hưởng trợ cấp xã hội hàng tháng: theo Khoản 2 Điều 3 QĐ 2754 là sinh viên mồ côi không có nguồn nuôi dưỡng theo Khoản 1 Điều 5 Nghị định 20/2021/NĐ-CP; từ ngày 03 tháng 9 năm 2025 theo Khoản 4 Điều 15 NĐ 238/2025/NĐ-CP áp dụng cho người học từ 16 tuổi đến 22 tuổi đang học giáo dục đại học văn bằng thứ nhất thuộc Khoản 1 và Khoản 2 Điều 5 Nghị định 20/2021/NĐ-CP.
6. Các nhóm khác theo Điều 15 NĐ 238/2025/NĐ-CP: sinh viên hệ cử tuyển; sinh viên học chuyên ngành Mác-Lênin và Tư tưởng Hồ Chí Minh; người học thuộc chương trình, đề án được miễn học phí theo quy định của Chính phủ, Thủ tướng Chính phủ.
Theo Khoản 8 và Khoản 9 Điều 19 NĐ 238/2025/NĐ-CP: không áp dụng miễn học phí trong thời gian bị kỷ luật ngừng học hoặc buộc thôi học, bảo lưu, học lưu ban, học lại, học bổ sung (trừ trường hợp dừng học, học lại, bảo lưu, lưu ban không quá một lần do ốm đau, tai nạn hoặc lý do bất khả kháng không do kỷ luật hoặc tự thôi học). Kinh phí cấp bù được cấp theo thời gian học thực tế nhưng không quá 10 tháng/năm học và chi trả 2 lần trong năm vào đầu các học kỳ của năm học.$qa_1$, $dk_1$Điều 3 QĐ 2754; Điều 15 NĐ 238/2025$dk_1$, 2),
        ('1d0f9096-5811-4cf0-8512-84677b17b405'::uuid, $qa_2$Sinh viên hệ đại học chính quy là con thương binh, con bệnh binh hoặc con của người được hưởng chính sách như thương binh tại Trường Đại học Công nghệ GTVT thuộc đối tượng được miễn học phí.
Quy định không phân chia tỷ lệ suy giảm khả năng lao động và không áp dụng mức giảm học phí thấp hơn đối với diện này.
Từ học kỳ I năm học 2024 - 2025: thực hiện theo Khoản 1 Điều 3 Quy định ban hành kèm Quyết định 2754/QĐ-ĐHCNGTVT (căn cứ Nghị định 81/2021/NĐ-CP và Nghị định 97/2023/NĐ-CP).
Từ ngày 03 tháng 9 năm 2025: thực hiện theo Khoản 2 Điều 15 Nghị định 238/2025/NĐ-CP đối với các đối tượng theo Pháp lệnh Ưu đãi người có công với cách mạng (thay thế Nghị định 81/2021/NĐ-CP và Nghị định 97/2023/NĐ-CP).
Theo Khoản 3 Điều 9 Quy định ban hành kèm QĐ 2754/QĐ-ĐHCNGTVT và Khoản 6 Điều 19 NĐ 238/2025/NĐ-CP: nếu sinh viên đồng thời học ở nhiều cơ sở giáo dục hoặc nhiều khoa, nhiều ngành trong cùng một cơ sở giáo dục thì chỉ được hưởng một chế độ miễn, giảm học phí.
Theo Khoản 8 và Khoản 9 Điều 19 NĐ 238/2025/NĐ-CP: không áp dụng miễn học phí trong thời gian bị kỷ luật ngừng học hoặc buộc thôi học, bảo lưu, học lưu ban, học lại, học bổ sung (trừ trường hợp do ốm đau, tai nạn hoặc lý do bất khả kháng không quá một lần); kinh phí cấp bù được cấp theo thời gian học thực tế nhưng không quá 10 tháng/năm học.$qa_2$, $dk_2$Điều 3 QĐ 2754; Điều 15 NĐ 238/2025$dk_2$, 2),
        ('3a260751-0691-4ad7-ac56-071326596a3c'::uuid, $qa_3$Hồ sơ, trình tự và thời hạn nộp hồ sơ miễn, giảm học phí tại Trường Đại học Công nghệ GTVT thực hiện như sau:
1. Thành phần hồ sơ: Đơn đề nghị miễn, giảm học phí (từ học kỳ I năm học 2024 - 2025 theo mẫu 01 QĐ 2754/QĐ-ĐHCNGTVT; từ ngày 03 tháng 9 năm 2025 theo mẫu tại Phụ lục III Nghị định 238/2025/NĐ-CP) kèm theo bản sao chứng thực (hoặc bản sao kèm bản chính để đối chiếu, bản sao từ sổ gốc theo NĐ 238/2025/NĐ-CP) giấy tờ chứng minh đối tượng tương ứng.
Cụ thể gồm: giấy xác nhận của cơ quan quản lý đối với người có công; giấy xác nhận khuyết tật; quyết định về việc trợ cấp xã hội hoặc giấy xác nhận mồ côi cả cha lẫn mẹ; giấy xác nhận hộ nghèo hoặc hộ cận nghèo; quyết định hoặc sổ hưởng trợ cấp hàng tháng của cha hoặc mẹ bị tai nạn lao động hoặc mắc bệnh nghề nghiệp.
Sinh viên chỉ làm 01 bộ hồ sơ nộp lần đầu cho cả khóa học (cả thời gian học tập). Riêng diện hộ nghèo, hộ cận nghèo phải nộp bổ sung giấy xác nhận hộ nghèo, hộ cận nghèo (theo Khoản 2 Điều 9 QĐ 2754 là vào đầu năm hành chính; từ ngày 03 tháng 9 năm 2025 theo Khoản 7 Điều 18 NĐ 238/2025/NĐ-CP là vào mỗi đầu học kỳ).
Theo Khoản 3 Điều 28 NĐ 238/2025/NĐ-CP: trường hợp cơ quan giải quyết thủ tục hành chính khai thác dữ liệu điện tử đã có trong Cơ sở dữ liệu quốc gia về dân cư và các cơ sở dữ liệu chuyên ngành có đầy đủ thông tin, hồ sơ thì người học không phải nộp các giấy tờ có liên quan.
2. Thời hạn và hình thức nộp từ ngày 03 tháng 9 năm 2025: Theo Khoản 3 Điều 18 NĐ 238/2025/NĐ-CP, trong vòng 45 ngày làm việc kể từ ngày nhập học, người học gửi hồ sơ theo một trong các hình thức: nộp trực tiếp, qua bưu điện hoặc qua cổng dịch vụ công quốc gia.
Trường hợp nộp hồ sơ sau thời hạn quy định nêu trên thì được xem xét hưởng chính sách kể từ thời điểm nộp hồ sơ cho đơn vị tiếp nhận hồ sơ theo quy định.
3. Thời hạn và địa điểm theo QĐ 2754/QĐ-ĐHCNGTVT (từ học kỳ I năm học 2024 - 2025): Theo Khoản 2 Điều 8 QĐ 2754, học kỳ I nộp từ đầu năm học đến hết tháng 10; học kỳ II nộp từ đầu tháng 02 đến hết tháng 3 tại Văn phòng Một cửa các Cơ sở đào tạo.
4. Lưu ý: Hệ thống chưa có đủ căn cứ về lịch tiếp nhận cụ thể của từng học kỳ; sinh viên theo dõi thông báo tiếp nhận hồ sơ tại Website của Nhà trường.$qa_3$, $dk_3$Điều 18 NĐ 238/2025; Điều 8–9 QĐ 2754$dk_3$, 17),
        ('cc86bb2f-d66d-48c5-b533-c6d4b9dd1a7a'::uuid, $qa_4$Đối với sinh viên thuộc hộ nghèo, hộ cận nghèo tại Trường Đại học Công nghệ GTVT, chính sách áp dụng theo từng nhóm đối tượng cụ thể.
1. Miễn học phí và hỗ trợ chi phí học tập đối với sinh viên là người dân tộc thiểu số: Sinh viên hệ đại học chính quy là người dân tộc thiểu số thuộc hộ nghèo hoặc hộ cận nghèo theo quy định của Thủ tướng Chính phủ được miễn học phí (Khoản 4 Điều 3 QĐ 2754/QĐ-ĐHCNGTVT; từ ngày 03 tháng 9 năm 2025 theo Khoản 7 Điều 15 Nghị định 238/2025/NĐ-CP: có cha hoặc mẹ hoặc cả cha và mẹ hoặc ông, bà trong trường hợp ở với ông, bà thuộc hộ nghèo hoặc hộ cận nghèo).
Nhóm đối tượng này cũng được hỗ trợ chi phí học tập theo Quyết định 66/2013/QĐ-TTg và Thông tư liên tịch 35/2014/TTLT-BGDĐT-BTC (Điều 2 và Điều 6 QĐ 2754/QĐ-ĐHCNGTVT).
Quy định hỗ trợ chi phí học tập không áp dụng đối với sinh viên: cử tuyển, các đối tượng chính sách được xét tuyển, đào tạo theo địa chỉ, đào tạo liên thông và văn bằng hai.
Lưu ý: Điều 17 Nghị định 238/2025/NĐ-CP chỉ quy định hỗ trợ chi phí học tập đối với trẻ em mầm non, học sinh phổ thông, học viên cơ sở giáo dục thường xuyên theo chương trình giáo dục phổ thông.
2. Học bổng và hỗ trợ phương tiện, đồ dùng học tập đối với sinh viên khuyết tật: Sinh viên bị tàn tật, khuyết tật thuộc diện hộ nghèo hoặc hộ cận nghèo theo quy định của Thủ tướng Chính phủ, ngoài diện miễn học phí, được hưởng chính sách học bổng và hỗ trợ phương tiện, đồ dùng học tập theo Thông tư liên tịch 42/2013/TTLT-BGDĐT-BTC (Điều 2 và Điều 7 QĐ 2754/QĐ-ĐHCNGTVT).
3. Học bổng tài trợ của doanh nghiệp: Hệ thống chưa có đủ căn cứ trong các văn bản quy định đã xác minh (QĐ 2754/QĐ-ĐHCNGTVT, NĐ 238/2025/NĐ-CP) về chính sách ưu tiên hoặc mức cấp học bổng tài trợ của doanh nghiệp đối với sinh viên hộ nghèo, hộ cận nghèo.$qa_4$, $dk_4$Điều 6–7 QĐ 2754; Điều 15, 17 NĐ 238/2025$dk_4$, 3);

    UPDATE public.kho_hoi_dap q
       SET cau_tra_loi = u.cau_tra_loi_moi,
           dieu_khoan = u.dieu_khoan_moi,
           so_trang = u.so_trang_moi,
           thoi_gian_cap_nhat = clock_timestamp()
      FROM _d5d3_qa_updates u
     WHERE q.ma_qa = u.ma_qa;
    GET DIAGNOSTICS v_upd_qa_cnt = ROW_COUNT;
    IF v_upd_qa_cnt <> 4 THEN
        RAISE EXCEPTION 'ABORT_D5D3_UPDATE_QA_COUNT: expected 4, got %', v_upd_qa_cnt;
    END IF;

    -- 4. Insert 32 priority-ordered 2754/238 links (top 4 per UUID cover both 2754 & 238; all include ND238-C00)
    CREATE TEMP TABLE _d5d3_new_links (
        ma_lien_ket UUID,
        qa_id UUID,
        tai_lieu_id UUID,
        phien_ban_id UUID,
        doan_id UUID,
        so_hieu_van_ban VARCHAR,
        ten_van_ban VARCHAR
    ) ON COMMIT DROP;

    INSERT INTO _d5d3_new_links VALUES
        ('37cfdf9a-31a3-554d-bf14-2cde0ffb7b08'::uuid, '0075b5f1-8805-4135-bf91-a815185d060f'::uuid, '1abe8b3b-0119-5bca-8d18-34ab6ba9e0d9'::uuid, '8702788c-42cb-59d4-a4d0-6a01d68608cc'::uuid, '2f64d866-9ddb-59e0-8338-c3ae08fe22e7'::uuid, '2754/QĐ-ĐHCNGTVT', $td_1$Quy định hướng dẫn thực hiện chính sách miễn, giảm học phí và Hỗ trợ chi phí học tập đối với sinh viên Trường Đại học Công nghệ GTVT$td_1$),
        ('d267c8e1-5b31-5bf0-a905-4212686ac3b4'::uuid, '0075b5f1-8805-4135-bf91-a815185d060f'::uuid, '9ef286c1-0636-51e6-8ca3-f5ff11c9be2e'::uuid, '79113b3f-0193-5680-998f-343ae8af22c3'::uuid, '335e8f3e-bf81-5ae6-9af0-e660a69c9e44'::uuid, '238/2025/NĐ-CP', $td_2$Nghị định quy định về chính sách học phí, miễn, giảm, hỗ trợ học phí, hỗ trợ chi phí học tập và giá dịch vụ trong lĩnh vực giáo dục, đào tạo$td_2$),
        ('18e22cd5-4206-50af-a78d-abc9072024a3'::uuid, '0075b5f1-8805-4135-bf91-a815185d060f'::uuid, '9ef286c1-0636-51e6-8ca3-f5ff11c9be2e'::uuid, '79113b3f-0193-5680-998f-343ae8af22c3'::uuid, '46793e9f-019d-5277-89ae-48c4038fe74a'::uuid, '238/2025/NĐ-CP', $td_3$Nghị định quy định về chính sách học phí, miễn, giảm, hỗ trợ học phí, hỗ trợ chi phí học tập và giá dịch vụ trong lĩnh vực giáo dục, đào tạo$td_3$),
        ('fe0ef5a6-dbba-548d-a730-9c10159c939f'::uuid, '0075b5f1-8805-4135-bf91-a815185d060f'::uuid, '1abe8b3b-0119-5bca-8d18-34ab6ba9e0d9'::uuid, '8702788c-42cb-59d4-a4d0-6a01d68608cc'::uuid, '29ededb3-c936-50e9-9f9e-0155a27b87e9'::uuid, '2754/QĐ-ĐHCNGTVT', $td_4$Quy định hướng dẫn thực hiện chính sách miễn, giảm học phí và Hỗ trợ chi phí học tập đối với sinh viên Trường Đại học Công nghệ GTVT$td_4$),
        ('b79882be-16fd-59ba-b916-51dee17596fa'::uuid, '0075b5f1-8805-4135-bf91-a815185d060f'::uuid, '9ef286c1-0636-51e6-8ca3-f5ff11c9be2e'::uuid, '79113b3f-0193-5680-998f-343ae8af22c3'::uuid, '20c47256-2f09-5712-b8a4-66cd3ee97f53'::uuid, '238/2025/NĐ-CP', $td_5$Nghị định quy định về chính sách học phí, miễn, giảm, hỗ trợ học phí, hỗ trợ chi phí học tập và giá dịch vụ trong lĩnh vực giáo dục, đào tạo$td_5$),
        ('7fa59cdf-9b9e-5d81-b49e-c775d98b1168'::uuid, '0075b5f1-8805-4135-bf91-a815185d060f'::uuid, '9ef286c1-0636-51e6-8ca3-f5ff11c9be2e'::uuid, '79113b3f-0193-5680-998f-343ae8af22c3'::uuid, '40419ff8-aae4-55e5-b514-14469a167470'::uuid, '238/2025/NĐ-CP', $td_6$Nghị định quy định về chính sách học phí, miễn, giảm, hỗ trợ học phí, hỗ trợ chi phí học tập và giá dịch vụ trong lĩnh vực giáo dục, đào tạo$td_6$),
        ('210376ad-87cd-57fe-bcf5-c414b81bc008'::uuid, '0075b5f1-8805-4135-bf91-a815185d060f'::uuid, '1abe8b3b-0119-5bca-8d18-34ab6ba9e0d9'::uuid, '8702788c-42cb-59d4-a4d0-6a01d68608cc'::uuid, '92da696f-6e78-584d-9a89-fa44fdb63817'::uuid, '2754/QĐ-ĐHCNGTVT', $td_7$Quy định hướng dẫn thực hiện chính sách miễn, giảm học phí và Hỗ trợ chi phí học tập đối với sinh viên Trường Đại học Công nghệ GTVT$td_7$),
        ('b6e08b58-5789-5de9-be3f-317fe178f70a'::uuid, '1d0f9096-5811-4cf0-8512-84677b17b405'::uuid, '1abe8b3b-0119-5bca-8d18-34ab6ba9e0d9'::uuid, '8702788c-42cb-59d4-a4d0-6a01d68608cc'::uuid, '2f64d866-9ddb-59e0-8338-c3ae08fe22e7'::uuid, '2754/QĐ-ĐHCNGTVT', $td_8$Quy định hướng dẫn thực hiện chính sách miễn, giảm học phí và Hỗ trợ chi phí học tập đối với sinh viên Trường Đại học Công nghệ GTVT$td_8$),
        ('4d14367c-f913-514b-839c-cb093f936faf'::uuid, '1d0f9096-5811-4cf0-8512-84677b17b405'::uuid, '9ef286c1-0636-51e6-8ca3-f5ff11c9be2e'::uuid, '79113b3f-0193-5680-998f-343ae8af22c3'::uuid, '335e8f3e-bf81-5ae6-9af0-e660a69c9e44'::uuid, '238/2025/NĐ-CP', $td_9$Nghị định quy định về chính sách học phí, miễn, giảm, hỗ trợ học phí, hỗ trợ chi phí học tập và giá dịch vụ trong lĩnh vực giáo dục, đào tạo$td_9$),
        ('e1516686-b138-51a0-95ac-085677f8841e'::uuid, '1d0f9096-5811-4cf0-8512-84677b17b405'::uuid, '9ef286c1-0636-51e6-8ca3-f5ff11c9be2e'::uuid, '79113b3f-0193-5680-998f-343ae8af22c3'::uuid, '46793e9f-019d-5277-89ae-48c4038fe74a'::uuid, '238/2025/NĐ-CP', $td_10$Nghị định quy định về chính sách học phí, miễn, giảm, hỗ trợ học phí, hỗ trợ chi phí học tập và giá dịch vụ trong lĩnh vực giáo dục, đào tạo$td_10$),
        ('5fceeee3-9601-5479-afe2-e5567cd4047e'::uuid, '1d0f9096-5811-4cf0-8512-84677b17b405'::uuid, '1abe8b3b-0119-5bca-8d18-34ab6ba9e0d9'::uuid, '8702788c-42cb-59d4-a4d0-6a01d68608cc'::uuid, '63263277-3c73-53cb-8816-5c342d9d706d'::uuid, '2754/QĐ-ĐHCNGTVT', $td_11$Quy định hướng dẫn thực hiện chính sách miễn, giảm học phí và Hỗ trợ chi phí học tập đối với sinh viên Trường Đại học Công nghệ GTVT$td_11$),
        ('edf0a39b-6e77-56ef-9a6d-4cec79af3a7a'::uuid, '1d0f9096-5811-4cf0-8512-84677b17b405'::uuid, '9ef286c1-0636-51e6-8ca3-f5ff11c9be2e'::uuid, '79113b3f-0193-5680-998f-343ae8af22c3'::uuid, '20c47256-2f09-5712-b8a4-66cd3ee97f53'::uuid, '238/2025/NĐ-CP', $td_12$Nghị định quy định về chính sách học phí, miễn, giảm, hỗ trợ học phí, hỗ trợ chi phí học tập và giá dịch vụ trong lĩnh vực giáo dục, đào tạo$td_12$),
        ('3342b3c5-7706-5329-bcb0-9d7d4bec8e69'::uuid, '1d0f9096-5811-4cf0-8512-84677b17b405'::uuid, '9ef286c1-0636-51e6-8ca3-f5ff11c9be2e'::uuid, '79113b3f-0193-5680-998f-343ae8af22c3'::uuid, '40419ff8-aae4-55e5-b514-14469a167470'::uuid, '238/2025/NĐ-CP', $td_13$Nghị định quy định về chính sách học phí, miễn, giảm, hỗ trợ học phí, hỗ trợ chi phí học tập và giá dịch vụ trong lĩnh vực giáo dục, đào tạo$td_13$),
        ('17d140a0-64b7-5e11-bbd5-5c6e34dd18eb'::uuid, '1d0f9096-5811-4cf0-8512-84677b17b405'::uuid, '1abe8b3b-0119-5bca-8d18-34ab6ba9e0d9'::uuid, '8702788c-42cb-59d4-a4d0-6a01d68608cc'::uuid, '29ededb3-c936-50e9-9f9e-0155a27b87e9'::uuid, '2754/QĐ-ĐHCNGTVT', $td_14$Quy định hướng dẫn thực hiện chính sách miễn, giảm học phí và Hỗ trợ chi phí học tập đối với sinh viên Trường Đại học Công nghệ GTVT$td_14$),
        ('88583f85-43db-5bd5-9058-8b448da3c64a'::uuid, '1d0f9096-5811-4cf0-8512-84677b17b405'::uuid, '1abe8b3b-0119-5bca-8d18-34ab6ba9e0d9'::uuid, '8702788c-42cb-59d4-a4d0-6a01d68608cc'::uuid, '92da696f-6e78-584d-9a89-fa44fdb63817'::uuid, '2754/QĐ-ĐHCNGTVT', $td_15$Quy định hướng dẫn thực hiện chính sách miễn, giảm học phí và Hỗ trợ chi phí học tập đối với sinh viên Trường Đại học Công nghệ GTVT$td_15$),
        ('06a51133-e4c9-5936-8f6e-6b482249f71f'::uuid, '3a260751-0691-4ad7-ac56-071326596a3c'::uuid, '9ef286c1-0636-51e6-8ca3-f5ff11c9be2e'::uuid, '79113b3f-0193-5680-998f-343ae8af22c3'::uuid, 'e1a4f9a8-c05c-55fe-9308-3d98eba29e10'::uuid, '238/2025/NĐ-CP', $td_16$Nghị định quy định về chính sách học phí, miễn, giảm, hỗ trợ học phí, hỗ trợ chi phí học tập và giá dịch vụ trong lĩnh vực giáo dục, đào tạo$td_16$),
        ('4ebb91bd-9a09-517d-95d3-e7f0f3f2b2d6'::uuid, '3a260751-0691-4ad7-ac56-071326596a3c'::uuid, '9ef286c1-0636-51e6-8ca3-f5ff11c9be2e'::uuid, '79113b3f-0193-5680-998f-343ae8af22c3'::uuid, '002ece01-5421-592d-bf34-e23f069641cd'::uuid, '238/2025/NĐ-CP', $td_17$Nghị định quy định về chính sách học phí, miễn, giảm, hỗ trợ học phí, hỗ trợ chi phí học tập và giá dịch vụ trong lĩnh vực giáo dục, đào tạo$td_17$),
        ('94820000-860e-577c-9c99-0383d13a8684'::uuid, '3a260751-0691-4ad7-ac56-071326596a3c'::uuid, '1abe8b3b-0119-5bca-8d18-34ab6ba9e0d9'::uuid, '8702788c-42cb-59d4-a4d0-6a01d68608cc'::uuid, '38b3c5b6-3cac-5e2f-93d4-45550311b785'::uuid, '2754/QĐ-ĐHCNGTVT', $td_18$Quy định hướng dẫn thực hiện chính sách miễn, giảm học phí và Hỗ trợ chi phí học tập đối với sinh viên Trường Đại học Công nghệ GTVT$td_18$),
        ('8c4ed164-6e90-55f7-9592-1f5e0cc6c4c8'::uuid, '3a260751-0691-4ad7-ac56-071326596a3c'::uuid, '1abe8b3b-0119-5bca-8d18-34ab6ba9e0d9'::uuid, '8702788c-42cb-59d4-a4d0-6a01d68608cc'::uuid, '63263277-3c73-53cb-8816-5c342d9d706d'::uuid, '2754/QĐ-ĐHCNGTVT', $td_19$Quy định hướng dẫn thực hiện chính sách miễn, giảm học phí và Hỗ trợ chi phí học tập đối với sinh viên Trường Đại học Công nghệ GTVT$td_19$),
        ('a3973585-ed91-5aff-85b3-7db8e62b75c1'::uuid, '3a260751-0691-4ad7-ac56-071326596a3c'::uuid, '9ef286c1-0636-51e6-8ca3-f5ff11c9be2e'::uuid, '79113b3f-0193-5680-998f-343ae8af22c3'::uuid, '20c47256-2f09-5712-b8a4-66cd3ee97f53'::uuid, '238/2025/NĐ-CP', $td_20$Nghị định quy định về chính sách học phí, miễn, giảm, hỗ trợ học phí, hỗ trợ chi phí học tập và giá dịch vụ trong lĩnh vực giáo dục, đào tạo$td_20$),
        ('cab401c5-1eba-5c4e-ae79-2533891ffdf9'::uuid, '3a260751-0691-4ad7-ac56-071326596a3c'::uuid, '9ef286c1-0636-51e6-8ca3-f5ff11c9be2e'::uuid, '79113b3f-0193-5680-998f-343ae8af22c3'::uuid, '0dc82763-e618-513e-b71a-d7eeb7bf3a5f'::uuid, '238/2025/NĐ-CP', $td_21$Nghị định quy định về chính sách học phí, miễn, giảm, hỗ trợ học phí, hỗ trợ chi phí học tập và giá dịch vụ trong lĩnh vực giáo dục, đào tạo$td_21$),
        ('574e0fd3-d017-5bcf-b541-100998a3be74'::uuid, '3a260751-0691-4ad7-ac56-071326596a3c'::uuid, '9ef286c1-0636-51e6-8ca3-f5ff11c9be2e'::uuid, '79113b3f-0193-5680-998f-343ae8af22c3'::uuid, '40419ff8-aae4-55e5-b514-14469a167470'::uuid, '238/2025/NĐ-CP', $td_22$Nghị định quy định về chính sách học phí, miễn, giảm, hỗ trợ học phí, hỗ trợ chi phí học tập và giá dịch vụ trong lĩnh vực giáo dục, đào tạo$td_22$),
        ('5fbbc2f8-8486-579a-8d43-b1a9fdbc564b'::uuid, '3a260751-0691-4ad7-ac56-071326596a3c'::uuid, '1abe8b3b-0119-5bca-8d18-34ab6ba9e0d9'::uuid, '8702788c-42cb-59d4-a4d0-6a01d68608cc'::uuid, '29ededb3-c936-50e9-9f9e-0155a27b87e9'::uuid, '2754/QĐ-ĐHCNGTVT', $td_23$Quy định hướng dẫn thực hiện chính sách miễn, giảm học phí và Hỗ trợ chi phí học tập đối với sinh viên Trường Đại học Công nghệ GTVT$td_23$),
        ('8e682d6a-bbf1-5bd5-90d2-1ac372a4010d'::uuid, 'cc86bb2f-d66d-48c5-b533-c6d4b9dd1a7a'::uuid, '1abe8b3b-0119-5bca-8d18-34ab6ba9e0d9'::uuid, '8702788c-42cb-59d4-a4d0-6a01d68608cc'::uuid, '4611f1d7-e04e-56ae-8d03-202e71c42254'::uuid, '2754/QĐ-ĐHCNGTVT', $td_24$Quy định hướng dẫn thực hiện chính sách miễn, giảm học phí và Hỗ trợ chi phí học tập đối với sinh viên Trường Đại học Công nghệ GTVT$td_24$),
        ('f3c949d8-ae7a-5e93-9681-0cc11262198a'::uuid, 'cc86bb2f-d66d-48c5-b533-c6d4b9dd1a7a'::uuid, '1abe8b3b-0119-5bca-8d18-34ab6ba9e0d9'::uuid, '8702788c-42cb-59d4-a4d0-6a01d68608cc'::uuid, '33b646f6-f9cf-5e46-be07-948cb6c02940'::uuid, '2754/QĐ-ĐHCNGTVT', $td_25$Quy định hướng dẫn thực hiện chính sách miễn, giảm học phí và Hỗ trợ chi phí học tập đối với sinh viên Trường Đại học Công nghệ GTVT$td_25$),
        ('1b451a5a-a0a7-597b-a6ec-91b2fcedb5cf'::uuid, 'cc86bb2f-d66d-48c5-b533-c6d4b9dd1a7a'::uuid, '9ef286c1-0636-51e6-8ca3-f5ff11c9be2e'::uuid, '79113b3f-0193-5680-998f-343ae8af22c3'::uuid, '335e8f3e-bf81-5ae6-9af0-e660a69c9e44'::uuid, '238/2025/NĐ-CP', $td_26$Nghị định quy định về chính sách học phí, miễn, giảm, hỗ trợ học phí, hỗ trợ chi phí học tập và giá dịch vụ trong lĩnh vực giáo dục, đào tạo$td_26$),
        ('1c2d66cd-d09a-5acf-973a-521bfd646148'::uuid, 'cc86bb2f-d66d-48c5-b533-c6d4b9dd1a7a'::uuid, '9ef286c1-0636-51e6-8ca3-f5ff11c9be2e'::uuid, '79113b3f-0193-5680-998f-343ae8af22c3'::uuid, '87257cee-d111-5f24-b394-3bc2a79f658e'::uuid, '238/2025/NĐ-CP', $td_27$Nghị định quy định về chính sách học phí, miễn, giảm, hỗ trợ học phí, hỗ trợ chi phí học tập và giá dịch vụ trong lĩnh vực giáo dục, đào tạo$td_27$),
        ('fec2fb81-c550-532b-abc6-e0177799131b'::uuid, 'cc86bb2f-d66d-48c5-b533-c6d4b9dd1a7a'::uuid, '9ef286c1-0636-51e6-8ca3-f5ff11c9be2e'::uuid, '79113b3f-0193-5680-998f-343ae8af22c3'::uuid, '20c47256-2f09-5712-b8a4-66cd3ee97f53'::uuid, '238/2025/NĐ-CP', $td_28$Nghị định quy định về chính sách học phí, miễn, giảm, hỗ trợ học phí, hỗ trợ chi phí học tập và giá dịch vụ trong lĩnh vực giáo dục, đào tạo$td_28$),
        ('0d51d0a8-b378-54ce-a65a-9eabb815990f'::uuid, 'cc86bb2f-d66d-48c5-b533-c6d4b9dd1a7a'::uuid, '9ef286c1-0636-51e6-8ca3-f5ff11c9be2e'::uuid, '79113b3f-0193-5680-998f-343ae8af22c3'::uuid, '40419ff8-aae4-55e5-b514-14469a167470'::uuid, '238/2025/NĐ-CP', $td_29$Nghị định quy định về chính sách học phí, miễn, giảm, hỗ trợ học phí, hỗ trợ chi phí học tập và giá dịch vụ trong lĩnh vực giáo dục, đào tạo$td_29$),
        ('9b744660-4ee2-5b27-afea-60e5cd11afdb'::uuid, 'cc86bb2f-d66d-48c5-b533-c6d4b9dd1a7a'::uuid, '1abe8b3b-0119-5bca-8d18-34ab6ba9e0d9'::uuid, '8702788c-42cb-59d4-a4d0-6a01d68608cc'::uuid, '29ededb3-c936-50e9-9f9e-0155a27b87e9'::uuid, '2754/QĐ-ĐHCNGTVT', $td_30$Quy định hướng dẫn thực hiện chính sách miễn, giảm học phí và Hỗ trợ chi phí học tập đối với sinh viên Trường Đại học Công nghệ GTVT$td_30$),
        ('a0b7f912-2d56-5664-b13e-fb77fb5b4e40'::uuid, 'cc86bb2f-d66d-48c5-b533-c6d4b9dd1a7a'::uuid, '1abe8b3b-0119-5bca-8d18-34ab6ba9e0d9'::uuid, '8702788c-42cb-59d4-a4d0-6a01d68608cc'::uuid, '92da696f-6e78-584d-9a89-fa44fdb63817'::uuid, '2754/QĐ-ĐHCNGTVT', $td_31$Quy định hướng dẫn thực hiện chính sách miễn, giảm học phí và Hỗ trợ chi phí học tập đối với sinh viên Trường Đại học Công nghệ GTVT$td_31$),
        ('e90f94a6-bdd1-510e-ab5e-7fb028623193'::uuid, 'cc86bb2f-d66d-48c5-b533-c6d4b9dd1a7a'::uuid, '1abe8b3b-0119-5bca-8d18-34ab6ba9e0d9'::uuid, '8702788c-42cb-59d4-a4d0-6a01d68608cc'::uuid, '2f64d866-9ddb-59e0-8338-c3ae08fe22e7'::uuid, '2754/QĐ-ĐHCNGTVT', $td_32$Quy định hướng dẫn thực hiện chính sách miễn, giảm học phí và Hỗ trợ chi phí học tập đối với sinh viên Trường Đại học Công nghệ GTVT$td_32$);

    WITH ins AS (
        INSERT INTO public.hoi_dap_nguon (
            ma_lien_ket, qa_id, tai_lieu_id, phien_ban_id, doan_id, so_hieu_van_ban, ten_van_ban
        )
        SELECT ma_lien_ket, qa_id, tai_lieu_id, phien_ban_id, doan_id, so_hieu_van_ban, ten_van_ban
          FROM _d5d3_new_links
        RETURNING ma_lien_ket, qa_id, tai_lieu_id, phien_ban_id, doan_id, so_hieu_van_ban, ten_van_ban
    )
    INSERT INTO audit_ops.audit_created_links (
        run_id, ma_lien_ket, qa_id, tai_lieu_id, phien_ban_id, doan_id, so_hieu_van_ban, ten_van_ban
    )
    SELECT v_run_id, ma_lien_ket, qa_id, tai_lieu_id, phien_ban_id, doan_id, so_hieu_van_ban, ten_van_ban
      FROM ins;
    GET DIAGNOSTICS v_ins_lk_cnt = ROW_COUNT;
    IF v_ins_lk_cnt <> 32 THEN
        RAISE EXCEPTION 'ABORT_D5D3_INSERT_LINKS_COUNT: expected 32, got %', v_ins_lk_cnt;
    END IF;

    INSERT INTO audit_ops.audit_events (
        run_id, approval_id, event_type, actor_user, affected_rows, total_links_after, note
    ) VALUES (
        v_run_id, v_approval_id, 'APPLY', session_user, 88, v_pre_links - 4 + 32,
        'PHASE2C_D5D3_2754_238_APPLY: +2 docs (2754, 238/2025) +46 doc objs +2 pdfs +32 links -4 old_512 +4 Group A Q&A updates'
    );
END $$;

COMMIT;
