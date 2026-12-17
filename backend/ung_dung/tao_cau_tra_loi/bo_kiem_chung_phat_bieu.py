"""
Bộ kiểm chứng phát biểu nguyên tử (Claim-Level Grounding & Contradiction Validator).
Dùng chung cho tầng kiểm định runtime (QA_EXACT, QA_FUZZY, BM25, Multi-intent)
và bộ kiểm toán độc lập.

Phân tách câu trả lời thành các phát biểu có thể kiểm chứng:
- TIEN: số tiền, phần trăm học phí/học bổng
- THOI_GIAN_TY_LE: số năm, tháng, ngày, lần, giờ, tín chỉ, điểm, 24/7, khung giờ
- KY_LUAT: mức kỷ luật (khiển trách, cảnh cáo, đình chỉ, buộc thôi học)
- NGHIA_VU_QUYEN_LOI: bồi hoàn kinh phí, khen thưởng, miễn giảm, cấm thi...
- DIEU_KIEN_HOC_VU: điều kiện học lực/tín chỉ/GPA/CPA/tiên quyết
- DIA_DIEM: cơ sở, tỉnh/thành phố, tòa nhà, phòng, tầng
- LIEN_HE: số điện thoại (kiểm tra cả cắt cụt chữ số cuối), email, URL
- PHAM_VI: khóa K74/K75, năm học, ngành học
- THONG_TIN_BO_SUNG: câu/mệnh đề chứa thực thể hoặc khẳng định không nằm trong nguồn

Mỗi phát biểu trả về:
  {"type": ..., "claim": ..., "evidence_snippet": ..., "status": "SUPPORTED" | "CONTRADICTED" | "NOT_IN_EVIDENCE" | "NEEDS_REVIEW"}
"""

import re
from typing import Dict, Any, List, Tuple
from ung_dung.tim_kiem.bo_tim_kiem import bo_dau_tieng_viet


def _norm_kd(s: str) -> str:
    s = bo_dau_tieng_viet((s or "").lower())
    return re.sub(r"\s+", " ", s).strip()


def _strip_wrapper_boilerplate(ans: str) -> str:
    t = ans or ""
    t = re.sub(r"\*\(Căn cứ trích dẫn chính thức:.*?\)\*", "", t, flags=re.S)
    t = re.sub(r"\*\(Nguồn đoạn trích đối chiếu trong kho dữ liệu:.*?\)\*", "", t, flags=re.S)
    t = re.sub(r"\*\(Phạm vi áp dụng:.*?\)\*", "", t, flags=re.S)
    t = re.sub(r"\*\(Lưu ý:.*?\)\*", "", t, flags=re.S)
    t = re.sub(r"^Căn cứ theo thông tin và quy định chính thức của Trường[^:]*:\s*", "", t.strip())
    t = re.sub(r"^Căn cứ theo Quy chế đào tạo và văn bản học vụ hiện hành của UTT:\s*", "", t.strip())
    t = re.sub(r"^Dành cho các bạn học sinh THPT[^:]*:\s*", "", t.strip())
    t = re.sub(r"^Thông tin tuyển sinh và điều kiện xét tuyển[^:]*:\s*", "", t.strip())
    t = re.sub(r"^Kính gửi Quý[^:]*:\s*", "", t.strip())
    t = re.sub(r"^Căn cứ quy định quản lý[^:]*:\s*", "", t.strip())
    t = re.sub(r"^Trích xuất thông tin đối chiếu từ kho dữ liệu[^:]*:\s*", "", t.strip())
    t = re.sub(r"Quy định hiện hành được phân theo khóa tuyển sinh như sau:\s*", "", t)
    t = re.sub(r"-\s*\*\*(?:Từ khóa 75 trở về sau|Các khóa trước khóa 75)[^*]*\*\*\s*", "", t)
    t = re.sub(r"\*\*\d+\.\s*Ý\s*\"[^\"]+\"(?:\s*\([^)]*\))?:\*\*\s*", "", t)
    # Gỡ tiêu đề mục giao diện cố định của mẫu câu trả lời (không phải phát biểu nội dung quy chế)
    t = re.sub(
        r"(?:📌|📖|⚠️)?\s*\*\*\d+\.\s*(?:Trả lời trực tiếp|Thông tin bổ sung liên quan|Điều kiện\s*&\s*Ngoại lệ):\*\*\s*",
        "",
        t,
    )
    return t.strip()


def _find_snippet(ev: str, needle_re: str, window: int = 120) -> str:
    m = re.search(needle_re, ev, flags=re.IGNORECASE)
    if not m:
        return ""
    start = max(0, m.start() - 40)
    end = min(len(ev), m.end() + window)
    return ev[start:end].replace("\n", " ").strip()


def kiem_tra_cau_hoi_va_tra_loi_khop_trong_tam(cau_hoi: str, answer_text: str, evidence_text: str) -> Tuple[bool, str]:
    """
    Kiểm tra câu trả lời có thực sự giải đáp đúng trọng tâm câu hỏi hay không
    (ví dụ: hỏi 'chính sách khen thưởng' nhưng chỉ trả 'hạng tốt nghiệp / hạ hạng').
    """
    q_kd = _norm_kd(cau_hoi)
    a_kd = _norm_kd(_strip_wrapper_boilerplate(answer_text))
    e_kd = _norm_kd(evidence_text)

    if any(k in q_kd for k in ["khen thuong", "chinh sach thuong", "tien thuong", "phan thuong", "duoc thuong", "thuong gi"]):
        reward_kws = ["khen thuong", "tien thuong", "phan thuong", "giay khen", "bang khen", "muc thuong", "hoc bong"]
        if not any(k in a_kd for k in reward_kws) or not any(k in e_kd for k in reward_kws):
            return False, "Câu hỏi về chính sách khen thưởng nhưng câu trả lời/nguồn chỉ đề cập xếp hạng hoặc điều kiện khác."

    if ("hoac bi ky luat" in q_kd or "bi ky luat" in q_kd) and "hoc bong" in q_kd:
        if "ky luat" not in e_kd:
            return False, "Câu hỏi có điều kiện kỷ luật nhưng đoạn nguồn không đề cập quy định kỷ luật."

    # Kiểm định quy định chuyên cần / dự thi kết thúc học phần (Điều 9 Khoản 2):
    # - Chặn diễn giải ngược 'vắng quá 60%' / 'nghỉ quá 60%' hoặc 'tham gia 40%'
    # - Chặn gán mức 60%/40% của lý thuyết cho học phần thực hành/thí nghiệm
    if "tham gia hoc tap tren lop tu 60%" in e_kd or ("60%" in e_kd and "dieu kien de du thi" in e_kd):
        if re.search(r"\b(?:vang(?:\s+mat)?|nghi(?:\s+hoc)?)\s+(?:qua|vuot\s+qua|toi\s+da|tren|tu|duoc)\s+60\s*%", a_kd):
            return False, "Diễn giải sai tỷ lệ chuyên cần: học phần lý thuyết yêu cầu tham gia tối thiểu 60% (vắng tối đa 40%), không phải vắng quá 60%."
        if re.search(r"\btham\s+(?:gia|du)\b[^.\n]{0,40}\b40\s*%", a_kd):
            return False, "Diễn giải ngược tỷ lệ tham dự và vắng mặt: phải tham gia từ 60% trở lên (vắng tối đa 40%), không phải tham gia 40%."
    if "tham du day du thoi gian" in e_kd:
        if any(k in q_kd for k in ["thuc hanh", "thi nghiem", "thuc tap", "tham quan", "trai nghiem"]) and not any(k in q_kd for k in ["ly thuyet", "ket hop"]):
            if "tham du day du" not in a_kd and "day du thoi gian" not in a_kd:
                return False, "Câu hỏi về học phần thực hành/thí nghiệm nhưng câu trả lời không nêu yêu cầu tham dự đầy đủ thời gian."
        for sent_a in re.split(r"(?<=[\.\!\?])\s+|\n+", a_kd):
            if any(p in sent_a for p in ["hoc phan thuc hanh", "hoc phan chi co thuc hanh", "thuc hanh, thi nghiem"]) and not any(p in sent_a for p in ["ly thuyet", "ket hop", "khong ap dung", "khong theo muc", "tham du day du"]):
                if re.search(r"\b(?:60|40)\s*%", sent_a):
                    return False, "Không được áp dụng quy tắc 60%/40% của học phần lý thuyết cho học phần thực hành/thí nghiệm."

    # G14: Chặn phát biểu khẳng định mốc sai cũ của QĐ 1892 đã hết hiệu lực
    la_ngu_canh_cdr = any(
        k in q_kd or k in a_kd
        for k in ["chuan dau ra", "mos", "ic3", "toeic", "ielts", "vstep", "6868", "6500", "1892/qd"]
    )
    if la_ngu_canh_cdr and not any(k in q_kd for k in ["xet tuyen", "tuyen sinh"]):
        for sent_a in re.split(r"(?<=[\.\!\?])\s+|\n+", a_kd):
            if not sent_a:
                continue
            co_phu_dinh = any(
                neg in sent_a
                for neg in ["khong ap dung", "khong con", "het hieu luc", "bai bo", "thay the"]
            )
            if not co_phu_dinh and any(
                bad_1892 in sent_a for bad_1892 in ["1892/qd", "2 bai thi word", "700/1000"]
            ):
                return False, "Phát hiện phát biểu khẳng định mốc cũ không chính xác của QĐ 1892 (G14)."

    # G8: Chặn phát biểu khẳng định các mốc sai lịch sử của QĐ 512 và tách bạch đúng nhóm đối tượng chính sách
    from ung_dung.tien_ich.phan_dinh_khoa import (
        la_cau_hoi_chinh_sach_mien_giam_htcpht,
        nhan_dien_nam_hoc_chinh_sach,
    )

    la_ngu_canh_cs_hb = (
        la_cau_hoi_chinh_sach_mien_giam_htcpht(cau_hoi)
        or "hoc bong" in q_kd
        or any(k in a_kd for k in ["512/qd", "quyet dinh 512", "quy dinh 512", "mien hoc phi", "mien, giam hoc phi", "mien giam hoc phi"])
    )
    if la_ngu_canh_cs_hb:
        for sent_a in re.split(r"(?<=[\.\!\?])\s+|\n+", a_kd):
            if not sent_a:
                continue
            co_phu_dinh = any(
                neg in sent_a
                for neg in [
                    "khong ap dung", "khong con", "het hieu luc", "bai bo",
                    "khong chia ty le", "khong phan chia ty le", "thay the",
                ]
            )
            if not co_phu_dinh:
                if any(
                    bad_512 in sent_a
                    for bad_512 in [
                        "512/qd", "quyet dinh 512", "quy dinh 512",
                        "81%", "21%", "50% den 70%", "50%-70%", "50% - 70%",
                        "khuyet tat nang hoac dac biet nang",
                        "phong cong tac hssv", "phong cong tac hoc sinh sinh vien",
                        "trong vong 30 ngay", "30 ngay ke tu ngay khai giang",
                    ]
                ):
                    return False, "Phát hiện phát biểu khẳng định mốc lịch sử sai của văn bản 512 đã hết hiệu lực (G8)."
                if any(k in sent_a for k in ["con thuong binh", "con benh binh"]) and any(
                    g in sent_a for g in ["giam 70%", "giam 50%"]
                ) and "mien hoc phi" not in sent_a:
                    return False, "Con thương binh, con bệnh binh thuộc diện miễn học phí, không phải giảm 50% hoặc 70% (G8)."

        # Tách bạch đối tượng hộ nghèo / cận nghèo hệ đại học (phải gắn với dân tộc thiểu số hoặc khuyết tật)
        if any(k in a_kd for k in ["ho ngheo", "can ngheo"]) and any(
            m in a_kd for m in ["duoc mien hoc phi", "duoc ho tro chi phi hoc tap", "mien 100% hoc phi"]
        ):
            if any(sv in a_kd or sv in q_kd for sv in ["sinh vien", "dai hoc", "utt"]) and not any(
                qual in a_kd for qual in ["dan toc thieu so", "dan toc thuoc ho", "khuyet tat", "tan tat"]
            ):
                return False, "Chính sách miễn học phí / hỗ trợ chi phí học tập diện hộ nghèo, cận nghèo ở bậc đại học phải nêu rõ điều kiện dân tộc thiểu số hoặc khuyết tật (G8)."

        # Điều 17 NĐ 238/2025 chỉ áp dụng cho mầm non/phổ thông/GDTX, không gán trực tiếp cho sinh viên đại học nếu thiếu đối chiếu
        if "dieu 17" in a_kd and "238/2025" in a_kd and "sinh vien" in a_kd:
            if not any(m in a_kd for m in ["mam non", "pho thong", "66/2013"]):
                return False, "Điều 17 NĐ 238/2025 quy định hỗ trợ chi phí học tập cho mầm non/phổ thông/GDTX, không gán trực tiếp cho sinh viên đại học (G8)."

    # G9: Kiểm soát chuyển tiếp năm học chính sách (2024–2025 vs từ 03/09/2025 cho 2025–2027)
    if la_cau_hoi_chinh_sach_mien_giam_htcpht(cau_hoi):
        nam_cs = nhan_dien_nam_hoc_chinh_sach(cau_hoi)
        if nam_cs == "TU_2025_2027":
            la_rieng_66_42 = (
                ("ho tro chi phi hoc tap" in q_kd and "66/2013" in (a_kd + " " + e_kd))
                or (
                    any(k in q_kd for k in ["khuyet tat", "tan tat"])
                    and any(k in q_kd for k in ["ho ngheo", "can ngheo"])
                    and "42/2013" in (a_kd + " " + e_kd)
                )
            )
            if not la_rieng_66_42 and "238/2025" not in a_kd and "238/2025" not in e_kd:
                return False, "Câu hỏi chính sách giai đoạn 2025–2027 phải căn cứ Nghị định 238/2025/NĐ-CP (hiệu lực từ 03/09/2025), không dùng riêng nền 81/2021 hoặc QĐ 2754 cũ (G9)."
            if any(old_dl in a_kd for old_dl in ["het thang 10", "thang 02 den het thang 3", "van phong mot cua"]):
                if not any(new_dl in a_kd for new_dl in ["45 ngay lam viec", "phu luc iii", "cong dich vu cong"]):
                    return False, "Câu hỏi chính sách giai đoạn 2025–2027 không được chỉ trả thời hạn/địa điểm cũ của QĐ 2754 mà thiếu quy định Điều 18 NĐ 238/2025/NĐ-CP (G9)."
            for sent_a in re.split(r"(?<=[\.\!\?])\s+|\n+", a_kd):
                if re.search(r"\b(?:2025\s*[-–/]\s*2026|2026\s*[-–/]\s*2027|nam\s+2026|nam\s+2027)\b", sent_a):
                    if any(old_dl in sent_a for old_dl in ["het thang 10", "thang 02 den het thang 3", "van phong mot cua", "81/2021"]) and not any(
                        neg in sent_a for neg in ["thay the", "khong con", "het hieu luc", "2024"]
                    ):
                        return False, "Không được gán thời hạn cũ của QĐ 2754 hoặc NĐ 81/2021 cho năm học 2025–2027 (G9)."

    return True, "OK"


def phan_tich_va_kiem_chung_phat_bieu(
    cau_hoi: str,
    answer_text: str,
    evidence_text: str,
    so_hieu: str = "",
) -> Dict[str, Any]:
    """Phân tách answer_text thành các phát biểu nguyên tử và đối chiếu trực tiếp với evidence_text."""
    ans_core = _strip_wrapper_boilerplate(answer_text)
    ans_kd = _norm_kd(ans_core)
    ev_raw = (evidence_text or "").strip()
    for ocr_err, ocr_fix in (
        ("v ăn", "văn"), ("min h", "minh"), ("rú t", "rút"), ("tha m", "tham"),
        ("đ iều", "điều"), ("p hần", "phần"), ("thự c", "thực"), ("h ọc", "học"),
        ("t hức", "thức"), ("thứ c", "thức"), ("c ộng", "cộng"), ("ngườ i", "người"),
        ("miễ n", "miễn"), ("Gi ám", "Giám"), ("cá c", "các"), ("giỏ i", "giỏi"),
        ("khố i", "khối"), ("đăng k ý", "đăng ký"), ("gi ới", "giới"),
        ("chư ơng", "chương"), ("kế h oạch", "kế hoạch"), ("kế hoạc h", "kế hoạch"),
        ("tương đư ơng", "tương đương"), ("nh ất", "nhất"), ("n ếu", "nếu"),
    ):
        ev_raw = ev_raw.replace(ocr_err, ocr_fix)
    ev_kd = _norm_kd(ev_raw)

    claims: List[Dict[str, str]] = []

    if not ans_core:
        return {"passed": False, "reason": "Câu trả lời rỗng.", "claims": claims}
    if not ev_raw:
        return {"passed": False, "reason": "Không có đoạn văn bản bằng chứng để đối chiếu.", "claims": claims}

    # Phân biệt từ đồng tự khi bỏ dấu: 'tháng' (đơn vị thời gian) vs 'thang' (thang điểm 10, thang 4)
    def _chuan_so_lieu_bao_toan_thang(vb_goc: str) -> str:
        vb_low = (vb_goc or "").lower()
        co_dau = bo_dau_tieng_viet(vb_low) != vb_low
        if co_dau:
            # Văn bản tiếng Việt có dấu: chỉ 'tháng' mới là đơn vị tháng; 'thang' không dấu là thang điểm
            vb_low = re.sub(r"\bthang\b", "he_thang_diem", vb_low)
        else:
            vb_low = re.sub(r"\bthang(?=\s*(?:diem|10\b|4\b|100\b))", "he_thang_diem", vb_low)
        vb_kd = _norm_kd(vb_low)
        vb_kd = re.sub(r"\b\d{1,4}/[a-zđ0-9\-]+", " ", vb_kd)
        vb_kd = re.sub(r"(?:trang|dieu|khoan|muc)\s*\d+", " ", vb_kd)
        return vb_kd

    def _bien_the_thap_phan(s_val: str) -> List[str]:
        ds = [s_val, s_val.replace(",", "."), s_val.replace(".", ",")]
        if s_val.startswith("0") and not s_val.startswith(("0.", "0,")):
            b_no0 = s_val.replace("0", "", 1)
            ds.extend([b_no0, b_no0.replace(",", "."), b_no0.replace(".", ",")])
        return list(dict.fromkeys(ds))

    ans_num_clean = _chuan_so_lieu_bao_toan_thang(ans_core)
    ev_num_clean = _chuan_so_lieu_bao_toan_thang(ev_raw)

    # 1. Kiểm tra Số tiền / Phần trăm (TIEN) — lưu ý '%' không phải ký tự từ nên không đặt \b sau '%'
    co_can_cu_60_chuyen_can = (
        "60%" in ev_kd
        and ("tham gia hoc tap tren lop tu 60%" in ev_kd or "dieu kien de du thi" in ev_kd)
    )
    for m in re.finditer(r"\b\d+(?:[.,]\d+)*\s*(?:%|(?:trieu|nghin|dong|vnd)\b)", ans_num_clean):
        val = m.group(0).strip()
        ev_compact = ev_num_clean.replace(" ", "")
        matched_tien = any(
            v_cand in ev_num_clean or v_cand.replace(" ", "") in ev_compact
            for v_cand in _bien_the_thap_phan(val)
        )
        if not matched_tien and co_can_cu_60_chuyen_can and re.fullmatch(r"40\s*%", val):
            co_ngu_canh_vang_40 = bool(
                re.search(r"(?:vang(?:\s+mat)?|nghi(?:\s+hoc)?|khong\s+tham\s+gia)[^.\n]{0,45}\b40\s*%", ans_kd)
            )
            if co_ngu_canh_vang_40:
                matched_tien = True
        if matched_tien:
            snip_pat = re.escape(val[:4].replace(".", ",")) if val[:2] != "40" or "40" in ev_num_clean else r"60\s*%"
            claims.append({"type": "TIEN", "claim": val, "evidence_snippet": _find_snippet(ev_raw, snip_pat), "status": "SUPPORTED"})
        else:
            claims.append({"type": "TIEN", "claim": val, "evidence_snippet": "", "status": "NOT_IN_EVIDENCE"})

    # 2. Kiểm tra Thời gian / Tỷ lệ / Số lần / Tín chỉ / Điểm / 24/7 (THOI_GIAN_TY_LE)
    dur_pat = r"\b24/7\b|\b\d{1,2}[h:]\d{2}\b|\b\d+(?:[.,]\d+)?\s*(?:lan|nam|thang|tuan|ngay|gio|tin chi|diem|km)\b"
    seen_dur = set()
    for m in re.finditer(dur_pat, ans_num_clean):
        val = m.group(0).strip()
        if val in seen_dur:
            continue
        seen_dur.add(val)
        cac_bien_the = _bien_the_thap_phan(val)
        if any(v_cand in ev_num_clean for v_cand in cac_bien_the):
            claims.append({"type": "THOI_GIAN_TY_LE", "claim": val, "evidence_snippet": _find_snippet(ev_raw, re.escape(cac_bien_the[0].split()[0])), "status": "SUPPORTED"})
        else:
            # Kiểm tra mâu thuẫn trực tiếp (ví dụ: 03 lan trong ANS vs 05 nam trong EV cùng nói cam kết phục vụ)
            ev_dur_other = re.findall(r"\b\d+(?:[.,]\d+)?\s*(?:lan|nam|thang|ngay)\b", ev_num_clean)
            if ("lan" in val or "nam" in val or "thang" in val) and ev_dur_other:
                claims.append({
                    "type": "THOI_GIAN_TY_LE",
                    "claim": val,
                    "evidence_snippet": f"Nguồn ghi: {', '.join(sorted(set(ev_dur_other))[:4])}",
                    "status": "CONTRADICTED",
                })
            else:
                claims.append({"type": "THOI_GIAN_TY_LE", "claim": val, "evidence_snippet": "", "status": "NOT_IN_EVIDENCE"})

    # 3. Kiểm tra Mức kỷ luật (KY_LUAT)
    for kw_kl in ["khien trach", "canh cao", "dinh chi", "buoc thoi hoc", "ky luat"]:
        if kw_kl in ans_kd:
            if kw_kl in ev_kd:
                claims.append({"type": "KY_LUAT", "claim": kw_kl, "evidence_snippet": _find_snippet(ev_raw, kw_kl.split()[0]), "status": "SUPPORTED"})
            else:
                claims.append({"type": "KY_LUAT", "claim": kw_kl, "evidence_snippet": "", "status": "NOT_IN_EVIDENCE"})

    # 4. Kiểm tra Quyền lợi / Nghĩa vụ đặc thù (NGHIA_VU_QUYEN_LOI)
    for kw_nv in ["boi hoan", "hoan tra", "khen thuong", "giay khen", "bang khen", "mien giam", "cam thi", "tu y bo viec"]:
        if kw_nv in ans_kd:
            if kw_nv in ev_kd:
                claims.append({"type": "NGHIA_VU_QUYEN_LOI", "claim": kw_nv, "evidence_snippet": _find_snippet(ev_raw, kw_nv.split()[0]), "status": "SUPPORTED"})
            elif kw_nv == "cam thi" and "khong du dieu kien" in ans_kd and any(
                m in ev_kd for m in ["dieu kien de du thi ket thuc hoc phan", "tham gia hoc tap tren lop tu 60%", "khong duoc tham du ky thi"]
            ):
                claims.append({
                    "type": "NGHIA_VU_QUYEN_LOI",
                    "claim": kw_nv,
                    "evidence_snippet": _find_snippet(ev_raw, r"điều kiện để dự thi|60%|không được tham dự"),
                    "status": "SUPPORTED",
                })
            else:
                claims.append({"type": "NGHIA_VU_QUYEN_LOI", "claim": kw_nv, "evidence_snippet": "", "status": "NOT_IN_EVIDENCE"})

    # 5. Kiểm tra Địa điểm / Cơ sở / Tòa nhà (DIA_DIEM)
    loc_pats = [
        "thanh xuan nam", "ha noi", "vinh phuc", "phu tho", "thai nguyen", "trieu khuc",
        "vinh yen", "tan thinh", "thanh xuan", "thanh liet", "nha h1", "nha h3",
    ]
    for loc in loc_pats:
        if loc in ans_kd:
            if loc in ev_kd:
                claims.append({"type": "DIA_DIEM", "claim": loc, "evidence_snippet": _find_snippet(ev_raw, loc.split()[0]), "status": "SUPPORTED"})
            else:
                claims.append({"type": "DIA_DIEM", "claim": loc, "evidence_snippet": "", "status": "NOT_IN_EVIDENCE"})

    # 5b. Kiểm tra thứ tự năm học, lớp THPT, học kỳ, mã phương thức xét tuyển (PHAM_VI)
    for m_ord in re.finditer(r"\b(?:nam thu (?:nhat|hai|ba|tu|nam)|lop (?:10|11|12)|hoc ky [123])\b", ans_kd):
        ord_val = m_ord.group(0).strip()
        if ord_val in ev_kd:
            claims.append({"type": "PHAM_VI", "claim": ord_val, "evidence_snippet": _find_snippet(ev_raw, ord_val.split()[0]), "status": "SUPPORTED"})
        else:
            claims.append({"type": "PHAM_VI", "claim": ord_val, "evidence_snippet": "", "status": "NOT_IN_EVIDENCE"})

    # 6. Kiểm tra Số điện thoại, Email, URL (LIEN_HE) - bắt cả số điện thoại bị cắt cụt chữ số cuối!
    ev_digits = re.sub(r"[^a-z0-9@.:/]", "", ev_kd)
    for m in re.finditer(r"(?:\(\d{3,4}\)|\b0\d{2,3})[\s.\-]?\d{3,4}(?:[\s.\-]?\d{2,4})?", ans_kd):
        phone = m.group(0).strip()
        p_dig = re.sub(r"\D", "", phone)
        if len(p_dig) < 7:
            continue
        # Kiểm tra số điện thoại hoàn chỉnh có tồn tại trong nguồn và không bị cắt cụt (theo sau bởi chữ số trong nguồn)
        ev_phones = [re.sub(r"\D", "", pm.group(0)) for pm in re.finditer(r"(?:\(\d{3,4}\)|\b0\d{2,3})[\s.\-]?\d{3,4}(?:[\s.\-]?\d{2,4})?", ev_kd)]
        if p_dig in ev_phones:
            claims.append({"type": "LIEN_HE", "claim": phone, "evidence_snippet": _find_snippet(ev_raw, re.escape(phone[:6])), "status": "SUPPORTED"})
        elif any(ep.startswith(p_dig) and len(ep) > len(p_dig) for ep in ev_phones):
            claims.append({"type": "LIEN_HE", "claim": phone, "evidence_snippet": f"Số đầy đủ trong nguồn: {ev_phones}", "status": "CONTRADICTED"})
        else:
            claims.append({"type": "LIEN_HE", "claim": phone, "evidence_snippet": "", "status": "NOT_IN_EVIDENCE"})

    for m in re.finditer(r"[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}|https?://[^\s;,)]+", ans_kd):
        ct = m.group(0).strip()
        ct_dig = re.sub(r"[^a-z0-9@.:/]", "", ct)
        if ct in ev_kd or ct_dig in ev_digits:
            claims.append({"type": "LIEN_HE", "claim": ct, "evidence_snippet": _find_snippet(ev_raw, re.escape(ct[:10])), "status": "SUPPORTED"})
        else:
            claims.append({"type": "LIEN_HE", "claim": ct, "evidence_snippet": "", "status": "NOT_IN_EVIDENCE"})

    # 7. Kiểm tra từng câu bổ sung (THONG_TIN_BO_SUNG) đối chiếu độ phủ khái niệm vào nguồn
    stop_words = {
        "theo", "quy", "dinh", "cua", "nha", "truong", "sinh", "vien", "duoc", "phai",
        "la", "va", "hoac", "cac", "nhung", "trong", "tai", "voi", "cho", "khi", "neu",
        "se", "khong", "co", "tu", "den", "ve", "sau", "truoc", "nay", "do", "mot",
        "nhu", "the", "nao", "dieu", "khoan", "quyet", "thong", "bao", "utt", "truong",
    }
    sentences = [s.strip() for s in re.split(r"(?<=[\.\!\?])\s+|\n+", ans_core) if len(s.strip()) >= 25]
    for sent in sentences:
        s_kd = _norm_kd(sent)
        if any(p in s_kd for p in ["chua co du can cu", "vui long neu ro khoa", "tra cuu rieng theo tung khoa", "pham vi ap dung"]):
            continue
        toks = [w for w in re.findall(r"[a-z0-9]+", s_kd) if len(w) >= 3 and w not in stop_words and not w.isdigit()]
        if len(toks) < 4:
            continue
        ev_sent_kd = ev_kd
        if co_can_cu_60_chuyen_can and any(k in s_kd for k in ["du thi", "cam thi", "vang", "ly thuyet", "thuc hanh", "40%"]):
            ev_sent_kd = f"{ev_kd} cam thi vang mat vuot qua toi da 40% tiet hoc tuong ung thuat ngu thong thuong"
        hits = sum(1 for w in toks if w in ev_sent_kd)
        cov = hits / len(toks)
        missing_toks = len(toks) - hits
        if cov < 0.60 or (len(toks) >= 8 and missing_toks >= 5):
            claims.append({
                "type": "THONG_TIN_BO_SUNG",
                "claim": sent[:160],
                "evidence_snippet": f"Độ phủ khái niệm trong nguồn={round(cov, 2)}",
                "status": "NOT_IN_EVIDENCE",
            })

    # 8. Kiểm tra câu trả lời có giải đáp đúng trọng tâm câu hỏi không
    focus_ok, focus_reason = kiem_tra_cau_hoi_va_tra_loi_khop_trong_tam(cau_hoi, answer_text, evidence_text)
    if not focus_ok:
        claims.append({
            "type": "DIEU_KIEN_HOC_VU",
            "claim": focus_reason,
            "evidence_snippet": ev_raw[:140].replace("\n", " "),
            "status": "CONTRADICTED",
        })

    bad = [c for c in claims if c["status"] in ("CONTRADICTED", "NOT_IN_EVIDENCE")]
    if bad:
        summary = "; ".join(f"[{b['status']}:{b['type']}] {b['claim']}" for b in bad[:3])
        return {"passed": False, "reason": summary, "claims": claims}
    return {"passed": True, "reason": "ALL_CLAIMS_SUPPORTED", "claims": claims}
