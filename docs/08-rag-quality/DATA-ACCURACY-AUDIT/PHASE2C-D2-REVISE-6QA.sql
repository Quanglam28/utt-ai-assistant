-- ============================================================================
-- PHASE2C_D2_REVISE_6QA_DRAFT.sql
-- Draft transactional script (requires PHASE2C_D2_DBA_GATE + signed release)
-- Target 6 Q&As: STT 52, 71, 73, 74, 109, 138 (CHO_RA_SOAT stays CHO_RA_SOAT)
-- Target links : +18 hoi_dap_nguon rows pointing to 1710/QĐ-ĐHCNGTVT
-- Expected QA6_SHA256    : 4a703eaf45ff4ee82995c8c9ddbb6b16b7ff8bf240136cf2ac8fae929a05f62b
-- Expected PAIRS18_SHA256: 60e927e22898d01704f8007941869925b9fd76cb2d73f010cbec986bc0742780
-- Note: Uses RAISE EXCEPTION (NOT plpgsql ASSERT) so checks hold even if check_asserts=off.
-- ============================================================================

BEGIN;

DO $$
DECLARE
    v_approval_id       UUID := NULLIF(trim(coalesce(current_setting('utt.approval_id', true), '')), '')::uuid;
    v_script_sha256     TEXT := lower(trim(coalesce(current_setting('utt.runner_verified_script_sha256', true), '')));
    v_run_id            UUID := gen_random_uuid();
    v_tl_1710           CONSTANT UUID := '437e269e-8acc-4cca-8973-aa1cdb9bf4d9';
    v_pb_1710           CONSTANT UUID := '0bfb5194-97e0-4e31-84d3-1deef5e75253';
    v_blocked_stt91     CONSTANT UUID := '07185dd2-2d22-4869-91a7-ac3b06b21355';
    v_pre_total         INT;
    v_pre_active        INT;
    v_pre_hold          INT;
    v_pre_links         INT;
    v_upd_cnt           INT;
    v_ins_cnt           INT;
    v_post_total        INT;
    v_post_active       INT;
    v_post_hold         INT;
    v_post_links        INT;
    v_target_cnt        INT;
    v_dup_cnt           INT;
    v_bad_chunk_cnt     INT;
    v_stt91_status      TEXT;
    v_stt91_links       INT;
BEGIN
    IF v_approval_id IS NULL OR length(v_script_sha256) <> 64 THEN
        RAISE EXCEPTION 'ABORT_MISSING_RUNNER_SESSION_BINDING';
    END IF;

    SELECT COUNT(*),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CON_HIEU_LUC'),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CHO_RA_SOAT')
      INTO v_pre_total, v_pre_active, v_pre_hold
      FROM public.kho_hoi_dap;
    SELECT COUNT(*) INTO v_pre_links FROM public.hoi_dap_nguon;

    IF v_pre_total <> 150 OR v_pre_active <> 123 OR v_pre_hold <> 27 THEN
        RAISE EXCEPTION 'ABORT_PRECONDITION_QA_COUNTS: got % (% / %)', v_pre_total, v_pre_active, v_pre_hold;
    END IF;
    IF v_pre_links <> 157 THEN
        RAISE EXCEPTION 'ABORT_PRECONDITION_LINKS_COUNT: expected 157, got %', v_pre_links;
    END IF;

    SELECT trang_thai_hieu_luc INTO v_stt91_status FROM public.kho_hoi_dap WHERE ma_qa = v_blocked_stt91;
    SELECT COUNT(*) INTO v_stt91_links FROM public.hoi_dap_nguon WHERE qa_id = v_blocked_stt91;
    IF v_stt91_status IS DISTINCT FROM 'CHO_RA_SOAT' OR v_stt91_links <> 0 THEN
        RAISE EXCEPTION 'ABORT_PRECONDITION_STT91: status=%, links=%', v_stt91_status, v_stt91_links;
    END IF;

    CREATE TEMP TABLE _p2c_qa_revisions (
        stt INT,
        ma_qa UUID,
        cau_tra_loi_moi TEXT,
        dieu_khoan_moi VARCHAR,
        so_trang_moi INT
    ) ON COMMIT DROP;

    INSERT INTO _p2c_qa_revisions VALUES
        (52, 'e26da540-1606-4030-bde2-1269a3b7f8dc'::uuid, 'Theo Điều 11 Khoản 3 Quy chế đào tạo 1710/QĐ-ĐHCNGTVT (áp dụng từ khóa 75 về sau), đối với sinh viên thuộc diện bị buộc thôi học, Phòng Đào tạo có nhiệm vụ trình Hiệu trưởng ra Quyết định thôi học, thông báo tới tài khoản cá nhân của sinh viên, các khoa, viện và có trách nhiệm thông báo tới các sinh viên bị buộc thôi học thuộc khoa, viện quản lý. Trong phạm vi Điều 11 Khoản 3 Quy chế 1710/QĐ-ĐHCNGTVT không quy định việc gửi thông báo kết quả học tập hoặc cảnh báo học vụ về cho gia đình sinh viên.', 'Điều 11', 22),
        (71, 'da390703-e30a-4f03-a85f-61ee3f3f0e56'::uuid, 'Căn cứ Điều 11 Khoản 1 Quy chế đào tạo 1710/QĐ-ĐHCNGTVT (áp dụng đối với các khóa tuyển sinh từ khóa 75 về sau), việc cảnh báo học tập được thực hiện vào cuối mỗi học kỳ chính nếu sinh viên thuộc một trong các điều kiện sau: a) Tổng số tín chỉ không đạt trong học kỳ vượt quá 50% khối lượng đã đăng ký học trong học kỳ đó, hoặc tổng số tín chỉ nợ đọng từ đầu khóa học vượt quá 24; b) Số lần cảnh báo kết quả học tập của mỗi sinh viên không vượt quá 04 lần đối với chương trình đào tạo có kế hoạch học tập chuẩn toàn khóa từ 4 năm trở xuống, không vượt quá 05 lần đối với chương trình đào tạo có kế hoạch học tập chuẩn toàn khóa từ 4,5 năm đến 5 năm, nhưng không vượt quá 02 lần liên tiếp.', 'Điều 11', 22),
        (73, '4a08050d-1edc-492d-8bbe-1d68c5d3681e'::uuid, 'Căn cứ Điều 7 Khoản 2 Quy chế đào tạo 1710/QĐ-ĐHCNGTVT (áp dụng đối với các khóa tuyển sinh từ khóa 75 về sau), khối lượng đăng ký học tập của sinh viên trong mỗi học kỳ phải đảm bảo: a) Khối lượng tối thiểu không ít hơn 2/3 khối lượng trung bình một học kỳ theo kế hoạch học tập chuẩn (trừ học kỳ cuối khóa); b) Khối lượng tối đa không vượt quá 3/2 khối lượng trung bình một học kỳ theo kế hoạch học tập chuẩn; c) Sinh viên chính quy muốn xét, cấp học bổng khuyến khích học tập phải đảm bảo số tín chỉ tối thiểu theo quy định của Trường.', 'Điều 7', 8),
        (74, 'df6b864a-39ba-4df5-8ac2-fced15d42e00'::uuid, 'Căn cứ Quy chế đào tạo 1710/QĐ-ĐHCNGTVT (áp dụng từ khóa 75 về sau), sinh viên bị buộc thôi học trong các trường hợp sau: 1) Theo Điều 11 Khoản 2: a) Có số lần cảnh báo kết quả học tập vượt quá giới hạn quy định tại Điều 11 Khoản 1 (quá 04 lần với chương trình có kế hoạch học tập chuẩn toàn khóa từ 4 năm trở xuống, quá 05 lần với chương trình từ 4,5 năm đến 5 năm, hoặc quá 02 lần liên tiếp); b) Vượt quá thời gian tối đa được phép học tại Trường theo Điều 2 Khoản 5 (02 lần thời gian theo kế hoạch học tập chuẩn toàn khóa, có giảm trừ tương ứng khối lượng được miễn trừ đối với sinh viên học liên thông). Lưu ý theo Điều 11 Khoản 3, sinh viên đại học chính quy bị buộc thôi học theo hai điểm trên được bảo lưu kết quả đã tích lũy và có thể xin xét chuyển sang hình thức vừa làm vừa học hoặc đào tạo từ xa tương ứng nếu còn thời gian theo quy định. 2) Theo Điều 20: a) Thi hộ hoặc nhờ người thi hộ vi phạm lần thứ hai (Điều 20 Khoản 2); b) Sử dụng hồ sơ, văn bằng, chứng chỉ giả làm điều kiện trúng tuyển hoặc điều kiện tốt nghiệp, đồng thời văn bằng tốt nghiệp nếu đã được cấp sẽ bị thu hồi, huỷ bỏ (Điều 20 Khoản 5).', 'Điều 2, Điều 11, Điều 20', 22),
        (109, '56911e66-c82c-4e42-9308-f658fb9f4c3c'::uuid, 'Căn cứ Điều 15 Khoản 2 và Điều 2 Khoản 5 Quy chế đào tạo 1710/QĐ-ĐHCNGTVT (áp dụng từ khóa 75 về sau), Quy chế không quy định một số năm cố định riêng cho thời gian nghỉ học tạm thời; riêng thời gian nghỉ học tạm thời vì nhu cầu cá nhân phải được tính vào thời gian học chính thức tối đa tại Trường là không vượt quá 02 lần thời gian theo kế hoạch học tập chuẩn toàn khóa đối với mỗi hình thức đào tạo (giảm tương ứng với khối lượng được miễn trừ đối với sinh viên liên thông). Lưu ý phân biệt với thời hạn nộp đơn thủ tục tại Điều 15 Khoản 4 và Khoản 5: sinh viên nộp đơn xin nghỉ học tạm thời trước kỳ học mới 02 tuần, và khi muốn trở lại học tập tiếp phải viết đơn gửi ít nhất 04 tuần trước khi bắt đầu học kỳ mới (kèm giấy xác nhận hoàn thành nhiệm vụ nếu được điều động vào lực lượng vũ trang hoặc xác nhận không vi phạm pháp luật đối với các trường hợp còn lại).', 'Điều 15, Điều 2', 25),
        (138, 'cb34050e-4659-49e7-b5fc-a5bd04d6d1ec'::uuid, 'Căn cứ Điều 14, Điều 10 Khoản 4 và Điều 9 Khoản 3.4b Quy chế đào tạo 1710/QĐ-ĐHCNGTVT (áp dụng từ khóa 75 về sau), sinh viên được xét và công nhận tốt nghiệp khi có đủ các điều kiện sau: a) Tích lũy đủ học phần, số tín chỉ và hoàn thành các nội dung bắt buộc theo yêu cầu của chương trình đào tạo, đạt chuẩn đầu ra của chương trình đào tạo: đạt các học phần và được cấp Chứng chỉ Giáo dục Quốc phòng - An ninh; đạt các học phần Giáo dục thể chất (được xác nhận hoàn thành chương trình Giáo dục thể chất, không cấp chứng chỉ riêng); đạt chuẩn đầu ra về ngoại ngữ, tin học theo quy định của Trường; b) Điểm trung bình tích lũy của toàn khóa học đạt từ trung bình trở lên, tức từ 2,00 trở lên theo thang điểm 4 tại Điều 10 Khoản 4; c) Tại thời điểm xét tốt nghiệp không bị truy cứu trách nhiệm hình sự hoặc không đang trong thời gian bị kỷ luật ở mức đình chỉ học tập; d) Có đơn gửi Phòng Khảo thí và đảm bảo chất lượng đào tạo đề nghị xét tốt nghiệp nếu đủ điều kiện tốt nghiệp sớm hoặc muộn so với thời gian thiết kế của khóa học.', 'Điều 14, Điều 10, Điều 9', 24);

    CREATE TEMP TABLE _p2c_new_links (
        qa_id UUID,
        tai_lieu_id UUID,
        phien_ban_id UUID,
        doan_id UUID,
        so_hieu_van_ban VARCHAR,
        ten_van_ban VARCHAR
    ) ON COMMIT DROP;

    INSERT INTO _p2c_new_links VALUES
        ('e26da540-1606-4030-bde2-1269a3b7f8dc'::uuid, '437e269e-8acc-4cca-8973-aa1cdb9bf4d9'::uuid, '0bfb5194-97e0-4e31-84d3-1deef5e75253'::uuid, '0b6f5a2b-1361-4b3b-ab57-96c39ad2131b'::uuid, '1710/QĐ-ĐHCNGTVT', 'Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ Trường Đại học Công nghệ GTVT'),
        ('e26da540-1606-4030-bde2-1269a3b7f8dc'::uuid, '437e269e-8acc-4cca-8973-aa1cdb9bf4d9'::uuid, '0bfb5194-97e0-4e31-84d3-1deef5e75253'::uuid, '20692b50-75c7-437b-8666-36af7d5b4dd4'::uuid, '1710/QĐ-ĐHCNGTVT', 'Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ Trường Đại học Công nghệ GTVT'),
        ('da390703-e30a-4f03-a85f-61ee3f3f0e56'::uuid, '437e269e-8acc-4cca-8973-aa1cdb9bf4d9'::uuid, '0bfb5194-97e0-4e31-84d3-1deef5e75253'::uuid, '0b6f5a2b-1361-4b3b-ab57-96c39ad2131b'::uuid, '1710/QĐ-ĐHCNGTVT', 'Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ Trường Đại học Công nghệ GTVT'),
        ('da390703-e30a-4f03-a85f-61ee3f3f0e56'::uuid, '437e269e-8acc-4cca-8973-aa1cdb9bf4d9'::uuid, '0bfb5194-97e0-4e31-84d3-1deef5e75253'::uuid, '20692b50-75c7-437b-8666-36af7d5b4dd4'::uuid, '1710/QĐ-ĐHCNGTVT', 'Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ Trường Đại học Công nghệ GTVT'),
        ('4a08050d-1edc-492d-8bbe-1d68c5d3681e'::uuid, '437e269e-8acc-4cca-8973-aa1cdb9bf4d9'::uuid, '0bfb5194-97e0-4e31-84d3-1deef5e75253'::uuid, '0b6f5a2b-1361-4b3b-ab57-96c39ad2131b'::uuid, '1710/QĐ-ĐHCNGTVT', 'Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ Trường Đại học Công nghệ GTVT'),
        ('4a08050d-1edc-492d-8bbe-1d68c5d3681e'::uuid, '437e269e-8acc-4cca-8973-aa1cdb9bf4d9'::uuid, '0bfb5194-97e0-4e31-84d3-1deef5e75253'::uuid, '18f4b794-1d1d-4520-8b2d-1640436a9f4e'::uuid, '1710/QĐ-ĐHCNGTVT', 'Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ Trường Đại học Công nghệ GTVT'),
        ('df6b864a-39ba-4df5-8ac2-fced15d42e00'::uuid, '437e269e-8acc-4cca-8973-aa1cdb9bf4d9'::uuid, '0bfb5194-97e0-4e31-84d3-1deef5e75253'::uuid, '0b6f5a2b-1361-4b3b-ab57-96c39ad2131b'::uuid, '1710/QĐ-ĐHCNGTVT', 'Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ Trường Đại học Công nghệ GTVT'),
        ('df6b864a-39ba-4df5-8ac2-fced15d42e00'::uuid, '437e269e-8acc-4cca-8973-aa1cdb9bf4d9'::uuid, '0bfb5194-97e0-4e31-84d3-1deef5e75253'::uuid, '6444cadc-c5a7-4a3a-adb6-796d342c41e3'::uuid, '1710/QĐ-ĐHCNGTVT', 'Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ Trường Đại học Công nghệ GTVT'),
        ('df6b864a-39ba-4df5-8ac2-fced15d42e00'::uuid, '437e269e-8acc-4cca-8973-aa1cdb9bf4d9'::uuid, '0bfb5194-97e0-4e31-84d3-1deef5e75253'::uuid, '20692b50-75c7-437b-8666-36af7d5b4dd4'::uuid, '1710/QĐ-ĐHCNGTVT', 'Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ Trường Đại học Công nghệ GTVT'),
        ('df6b864a-39ba-4df5-8ac2-fced15d42e00'::uuid, '437e269e-8acc-4cca-8973-aa1cdb9bf4d9'::uuid, '0bfb5194-97e0-4e31-84d3-1deef5e75253'::uuid, 'aba1fad6-037b-47a7-804c-740b39aeacfd'::uuid, '1710/QĐ-ĐHCNGTVT', 'Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ Trường Đại học Công nghệ GTVT'),
        ('56911e66-c82c-4e42-9308-f658fb9f4c3c'::uuid, '437e269e-8acc-4cca-8973-aa1cdb9bf4d9'::uuid, '0bfb5194-97e0-4e31-84d3-1deef5e75253'::uuid, '0b6f5a2b-1361-4b3b-ab57-96c39ad2131b'::uuid, '1710/QĐ-ĐHCNGTVT', 'Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ Trường Đại học Công nghệ GTVT'),
        ('56911e66-c82c-4e42-9308-f658fb9f4c3c'::uuid, '437e269e-8acc-4cca-8973-aa1cdb9bf4d9'::uuid, '0bfb5194-97e0-4e31-84d3-1deef5e75253'::uuid, '6444cadc-c5a7-4a3a-adb6-796d342c41e3'::uuid, '1710/QĐ-ĐHCNGTVT', 'Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ Trường Đại học Công nghệ GTVT'),
        ('56911e66-c82c-4e42-9308-f658fb9f4c3c'::uuid, '437e269e-8acc-4cca-8973-aa1cdb9bf4d9'::uuid, '0bfb5194-97e0-4e31-84d3-1deef5e75253'::uuid, 'd4429c00-c0bb-499f-8847-eb4b0cd73ba6'::uuid, '1710/QĐ-ĐHCNGTVT', 'Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ Trường Đại học Công nghệ GTVT'),
        ('cb34050e-4659-49e7-b5fc-a5bd04d6d1ec'::uuid, '437e269e-8acc-4cca-8973-aa1cdb9bf4d9'::uuid, '0bfb5194-97e0-4e31-84d3-1deef5e75253'::uuid, '0b6f5a2b-1361-4b3b-ab57-96c39ad2131b'::uuid, '1710/QĐ-ĐHCNGTVT', 'Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ Trường Đại học Công nghệ GTVT'),
        ('cb34050e-4659-49e7-b5fc-a5bd04d6d1ec'::uuid, '437e269e-8acc-4cca-8973-aa1cdb9bf4d9'::uuid, '0bfb5194-97e0-4e31-84d3-1deef5e75253'::uuid, '9272a128-bfc7-484b-8fcb-6ccec511e440'::uuid, '1710/QĐ-ĐHCNGTVT', 'Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ Trường Đại học Công nghệ GTVT'),
        ('cb34050e-4659-49e7-b5fc-a5bd04d6d1ec'::uuid, '437e269e-8acc-4cca-8973-aa1cdb9bf4d9'::uuid, '0bfb5194-97e0-4e31-84d3-1deef5e75253'::uuid, '64d8903f-b526-4e0d-bcd1-fbf56cb71bf6'::uuid, '1710/QĐ-ĐHCNGTVT', 'Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ Trường Đại học Công nghệ GTVT'),
        ('cb34050e-4659-49e7-b5fc-a5bd04d6d1ec'::uuid, '437e269e-8acc-4cca-8973-aa1cdb9bf4d9'::uuid, '0bfb5194-97e0-4e31-84d3-1deef5e75253'::uuid, 'f8f33fb0-2100-4e93-b6c4-40a997e0e7c1'::uuid, '1710/QĐ-ĐHCNGTVT', 'Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ Trường Đại học Công nghệ GTVT'),
        ('cb34050e-4659-49e7-b5fc-a5bd04d6d1ec'::uuid, '437e269e-8acc-4cca-8973-aa1cdb9bf4d9'::uuid, '0bfb5194-97e0-4e31-84d3-1deef5e75253'::uuid, '0f812d74-4a47-43ee-baa6-1cab80729915'::uuid, '1710/QĐ-ĐHCNGTVT', 'Quy chế đào tạo trình độ đại học theo hệ thống tín chỉ Trường Đại học Công nghệ GTVT');

    SELECT COUNT(*) INTO v_target_cnt
      FROM public.kho_hoi_dap q
      JOIN _p2c_qa_revisions t ON t.ma_qa = q.ma_qa
     WHERE q.trang_thai_hieu_luc = 'CHO_RA_SOAT'
       AND q.trang_thai_xac_minh = 'DA_XAC_MINH'
       AND q.la_thu_nghiem = FALSE;
    IF v_target_cnt <> 6 THEN
        RAISE EXCEPTION 'ABORT_PRECONDITION_TARGET_6QA: matched %/6', v_target_cnt;
    END IF;

    SELECT COUNT(*) INTO v_dup_cnt
      FROM _p2c_new_links n
      JOIN public.hoi_dap_nguon h ON h.qa_id = n.qa_id AND h.phien_ban_id = n.phien_ban_id AND h.doan_id = n.doan_id;
    IF v_dup_cnt <> 0 THEN
        RAISE EXCEPTION 'ABORT_DUPLICATE_LINKS_DETECTED: %', v_dup_cnt;
    END IF;

    SELECT COUNT(*) INTO v_bad_chunk_cnt
      FROM _p2c_new_links n
      LEFT JOIN public.doan_tai_lieu d ON d.ma_doan = n.doan_id AND d.phien_ban_id = v_pb_1710
     WHERE d.ma_doan IS NULL;
    IF v_bad_chunk_cnt <> 0 THEN
        RAISE EXCEPTION 'ABORT_INVALID_1710_CHUNK: %', v_bad_chunk_cnt;
    END IF;

    -- Consume approval & create audit header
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
           v_pre_links, 0, 18, v_pre_links + 18
      FROM audit_ops.approved_releases r
     WHERE r.approval_id = v_approval_id;

    INSERT INTO audit_ops.audit_before_image_qa_v2 (
        run_id, ma_qa, cau_hoi, cau_tra_loi, dieu_khoan, so_trang,
        trang_thai_xac_minh, trang_thai_hieu_luc, pham_vi_truy_cap, la_thu_nghiem, thoi_gian_cap_nhat
    )
    SELECT v_run_id, q.ma_qa, q.cau_hoi, q.cau_tra_loi, q.dieu_khoan, q.so_trang,
           q.trang_thai_xac_minh, q.trang_thai_hieu_luc, q.pham_vi_truy_cap, q.la_thu_nghiem, q.thoi_gian_cap_nhat
      FROM public.kho_hoi_dap q
      JOIN _p2c_qa_revisions t ON t.ma_qa = q.ma_qa;

    -- 1. Update ONLY 6 target CHO_RA_SOAT Q&As (status remains CHO_RA_SOAT)
    UPDATE public.kho_hoi_dap q
       SET cau_tra_loi = t.cau_tra_loi_moi,
           dieu_khoan = t.dieu_khoan_moi,
           so_trang = t.so_trang_moi,
           thoi_gian_cap_nhat = clock_timestamp()
      FROM _p2c_qa_revisions t
     WHERE q.ma_qa = t.ma_qa
       AND q.trang_thai_hieu_luc = 'CHO_RA_SOAT';
    GET DIAGNOSTICS v_upd_cnt = ROW_COUNT;
    IF v_upd_cnt <> 6 THEN
        RAISE EXCEPTION 'ABORT_UPDATE_ROWCOUNT_MISMATCH: expected 6, got %', v_upd_cnt;
    END IF;

    -- 2. Insert 18 verified 1710 links & log created link IDs
    WITH ins AS (
        INSERT INTO public.hoi_dap_nguon (
            ma_lien_ket, qa_id, tai_lieu_id, phien_ban_id, doan_id, so_hieu_van_ban, ten_van_ban
        )
        SELECT gen_random_uuid(), n.qa_id, n.tai_lieu_id, n.phien_ban_id, n.doan_id, n.so_hieu_van_ban, n.ten_van_ban
          FROM _p2c_new_links n
        RETURNING ma_lien_ket, qa_id, tai_lieu_id, phien_ban_id, doan_id, so_hieu_van_ban, ten_van_ban
    )
    INSERT INTO audit_ops.audit_created_links (
        run_id, ma_lien_ket, qa_id, tai_lieu_id, phien_ban_id, doan_id, so_hieu_van_ban, ten_van_ban
    )
    SELECT v_run_id, ma_lien_ket, qa_id, tai_lieu_id, phien_ban_id, doan_id, so_hieu_van_ban, ten_van_ban
      FROM ins;
    GET DIAGNOSTICS v_ins_cnt = ROW_COUNT;
    IF v_ins_cnt <> 18 THEN
        RAISE EXCEPTION 'ABORT_INSERT_LINK_ROWCOUNT_MISMATCH: expected 18, got %', v_ins_cnt;
    END IF;

    SELECT COUNT(*),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CON_HIEU_LUC'),
           COUNT(*) FILTER (WHERE trang_thai_hieu_luc = 'CHO_RA_SOAT')
      INTO v_post_total, v_post_active, v_post_hold
      FROM public.kho_hoi_dap;
    SELECT COUNT(*) INTO v_post_links FROM public.hoi_dap_nguon;

    IF v_post_total <> 150 OR v_post_active <> 123 OR v_post_hold <> 27 OR v_post_links <> 175 THEN
        RAISE EXCEPTION 'ABORT_POSTCONDITION_COUNTS: qa=150?(%) act=123?(%) hold=27?(%) links=175?(%)',
            v_post_total, v_post_active, v_post_hold, v_post_links;
    END IF;

    INSERT INTO audit_ops.audit_events (
        run_id, approval_id, event_type, actor_user, affected_rows, total_links_after, note
    )
    VALUES (
        v_run_id, v_approval_id, 'APPLY', session_user, 24, v_post_links,
        'PHASE2C_D2 revise 6 CHO_RA_SOAT Q&As + insert 18 verified 1710 links'
    );
END $$;

COMMIT;
