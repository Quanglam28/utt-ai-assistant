import sys, os, re
sys.path.insert(0, os.path.abspath("backend"))
from ung_dung.tim_kiem.bo_tim_kiem import bo_dau_tieng_viet

TIEN_TO_BO_QUA = [
    "sinh viên có thể", "sinh viên có được", "sinh viên có", "sinh viên",
    "nhà trường có", "trường utt có", "trường có", "utt có", "quy định về việc",
    "quy trình", "thủ tục", "cho em hỏi", "thầy cô cho em hỏi", "em muốn hỏi",
    "làm thế nào để", "như thế nào", "bao nhiêu", "có được không", "có không",
    "được không", "không ạ", "không", "qua cổng đào tạo", "trên hệ thống portal"
]

TU_THE_CHE_CHUNG = {
    "sinh vien", "nha truong", "truong utt", "dai hoc", "hoc phan", "mon hoc",
    "quy che", "quy dinh", "thong bao", "dieu", "khoan", "nam hoc", "hoc ky",
    "dao tao", "giao duc", "utt", "truong", "sinh", "vien"
}

def trich_xuat_thuc_the_nong_cot(cau_hoi: str):
    q_lower = cau_hoi.lower()
    q_kd = bo_dau_tieng_viet(q_lower)
    
    # Bỏ các tiền tố / hậu tố nghi vấn chung
    q_clean = q_lower
    for tt in TIEN_TO_BO_QUA:
        q_clean = q_clean.replace(tt, " ")
    
    # Tách các cụm từ có nghĩa (bỏ dấu chấm câu)
    cum_tu_raw = re.findall(r'[\w\d\-_]+', q_clean)
    cum_kd = [bo_dau_tieng_viet(w) for w in cum_tu_raw if len(w) > 1]
    
    # Sinh 2-grams và 3-grams
    ngrams = []
    for i in range(len(cum_kd)):
        if i + 1 < len(cum_kd):
            bg = f"{cum_kd[i]} {cum_kd[i+1]}"
            if bg not in TU_THE_CHE_CHUNG and cum_kd[i] not in ["la", "va", "cua", "cho", "voi", "bang"]:
                ngrams.append(bg)
        if i + 2 < len(cum_kd):
            tg = f"{cum_kd[i]} {cum_kd[i+1]} {cum_kd[i+2]}"
            ngrams.append(tg)
            
    # Các từ đơn độc lạ (không thuộc từ điển thông thường)
    tu_la = [w for w in cum_kd if len(w) > 2 and w not in TU_THE_CHE_CHUNG and w not in [
        "dong", "tien", "chuyen", "diem", "thi", "nop", "cap", "bang", "giay", "to", "ho", "so"
    ]]
    
    return ngrams, tu_la

from kiem_thu.kiem_tra_20_oos_moi import DANH_SACH_20_OOS_MOI

for tc in DANH_SACH_20_OOS_MOI:
    ng, tl = trich_xuat_thuc_the_nong_cot(tc["cau_hoi"])
    print(f"\n[{tc['id']}] {tc['cau_hoi'][:50]}...")
    print(f"  N-grams: {ng[:4]}")
    print(f"  Từ lạ: {tl[:6]}")
