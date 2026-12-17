import urllib.request
import urllib.error
import json

def test():
    # 1. Login with admin
    req = urllib.request.Request(
        'http://127.0.0.1:8000/api/v1/xac-thuc/dang-nhap',
        data=json.dumps({'ten_dang_nhap': 'admin', 'mat_khau': 'Admin@UTT2026'}).encode('utf-8'),
        headers={'Content-Type': 'application/json'}
    )
    resp = urllib.request.urlopen(req)
    admin_token_data = json.loads(resp.read().decode('utf-8'))
    admin_token = admin_token_data['ma_truy_cap']
    print('1. Admin login token:', admin_token[:30] + '...')

    # 2. Test unauthenticated call to admin API (should fail 401)
    try:
        urllib.request.urlopen('http://127.0.0.1:8000/api/v1/quan-tri/hoi-dap')
        print('FAIL: unauthenticated was allowed!')
    except urllib.error.HTTPError as e:
        print('2. Unauthenticated status code (expected 401):', e.code)

    # 3. Test call with admin token (should succeed 200)
    req_admin = urllib.request.Request(
        'http://127.0.0.1:8000/api/v1/quan-tri/hoi-dap?kich_thuoc_trang=2',
        headers={'Authorization': 'Bearer ' + admin_token}
    )
    resp_admin = urllib.request.urlopen(req_admin)
    admin_data = json.loads(resp_admin.read().decode('utf-8'))
    print('3. Admin list QA total:', admin_data.get('tong_so'), 'items:', len(admin_data.get('danh_sach')))

    # 4. Login with student
    req_sv = urllib.request.Request(
        'http://127.0.0.1:8000/api/v1/xac-thuc/dang-nhap',
        data=json.dumps({'ten_dang_nhap': 'sinhvien01', 'mat_khau': 'SinhVien@UTT2026'}).encode('utf-8'),
        headers={'Content-Type': 'application/json'}
    )
    resp_sv = urllib.request.urlopen(req_sv)
    sv_data = json.loads(resp_sv.read().decode('utf-8'))
    sv_token = sv_data['ma_truy_cap']
    print('4. SinhVien login success, roles:', sv_data.get('danh_sach_vai_tro'))

    # 5. Test call admin API with student token (should fail 403)
    try:
        req_sv_admin = urllib.request.Request(
            'http://127.0.0.1:8000/api/v1/quan-tri/hoi-dap',
            headers={'Authorization': 'Bearer ' + sv_token}
        )
        urllib.request.urlopen(req_sv_admin)
        print('FAIL: student was allowed admin API!')
    except urllib.error.HTTPError as e:
        print('5. Student on admin API status code (expected 403):', e.code)

    # 6. Test guest spoofing doi_tuong=CAN_BO on /cau-hoi for internal Quy chế 102
    req_spoof = urllib.request.Request(
        'http://127.0.0.1:8000/api/v1/cau-hoi',
        data=json.dumps({
            'cau_hoi': 'Mức chi tiếp khách theo Quy chế 102 là bao nhiêu?',
            'doi_tuong': 'CAN_BO'
        }).encode('utf-8'),
        headers={'Content-Type': 'application/json'}
    )
    resp_spoof = urllib.request.urlopen(req_spoof)
    spoof_res = json.loads(resp_spoof.read().decode('utf-8'))
    print('6. Guest spoofing doi_tuong=CAN_BO response status:', spoof_res.get('co_trang_thai'))
    print('   Answer summary:', spoof_res.get('noi_dung_cau_tra_loi')[:100] + '...')

if __name__ == '__main__':
    test()
