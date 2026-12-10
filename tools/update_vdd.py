"""Tải lại dữ liệu dinh dưỡng từ cổng tra cứu của Viện Dinh dưỡng Quốc gia.

Chạy:  python tools/update_vdd.py
Kết quả: ghi đè data/vdd-thuc-pham.json và data/vdd-mon-an.json.
Mỗi lần lấy 100 mục, nghỉ 0,7 giây giữa các lần để không làm nặng máy chủ.
Sau khi chạy, tăng VERSION trong sw.js để điện thoại tải bản dữ liệu mới.
"""
import json, time, datetime, urllib.request, urllib.parse, os

BASE = 'https://viendinhduong.vn'
ROOT = os.path.join(os.path.dirname(__file__), '..', 'data')
RG = {'VPF': 'Toàn quốc', 'SFF': 'Miền Bắc', 'HAN': 'Hà Nội', 'HAP': 'Hải Phòng'}


def get(path, **q):
    url = BASE + path + '?' + urllib.parse.urlencode(q)
    req = urllib.request.Request(url, headers={'Accept': 'application/json', 'User-Agent': 'teid-diary/1.0'})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def pages(path, **q):
    out, p = [], 1
    while True:
        j = get(path, page=p, pageSize=100, **q)
        out += j['data']
        total = j.get('total', 0)
        print(path, 'trang', p, len(out), '/', total)
        if not j['data'] or len(out) >= total:
            return out, total
        p += 1
        time.sleep(0.7)


def num(v):
    return round(v, 2) if isinstance(v, (int, float)) else None


def pick(lst, key, kname, vname):
    for n in lst:
        if n.get(kname) == key:
            return num(n.get(vname))


def flag(k, p, f, c, tol):
    if None in (k, p, f, c) or not k or k <= 40:
        return None
    return 1 if abs(4 * p + 9 * f + 4 * c - k) / k > tol else None


def clean(d):
    return {a: b for a, b in d.items() if b not in (None, '')}


def main():
    today = datetime.date.today().isoformat()
    foods, ft = pages('/api/fe/foodNatunal/getPageFoodData')
    dishes, dt = pages('/api/fe/tool/getPageFoodData', name='', energy=0)
    assert len(foods) == ft and len(dishes) == dt, 'Số mục tải về không khớp tổng số'
    fo = []
    for x in foods:
        n = x['nutrition']
        k, p, f, c = num(x.get('energy')), pick(n, 'protein', 'key', 'value'), pick(n, 'total-lipid-fat', 'key', 'value'), pick(n, 'carbohydrate-by-difference', 'key', 'value')
        fo.append(clean(dict(c=x['code'], n=x['name_vi'].strip(), en=(x.get('name_en') or '').strip(), g=x['category'], k=k, p=p, f=f, cb=c,
                             x=pick(n, 'fibre-total-dietary', 'key', 'value'), na=pick(n, 'na', 'key', 'value'), w=flag(k, p, f, c, 0.2))))
    di = []
    for x in dishes:
        n = x['nutritional_components']
        k, p, f, c = num(x.get('total_energy')), pick(n, 'chat-dam', 'key', 'amount'), pick(n, 'chat-beo', 'key', 'amount'), pick(n, 'chat-bot-duong', 'key', 'amount')
        di.append(clean(dict(c=x['code'], n=x['name_vi'].strip(), en=(x.get('name_en') or '').strip(), g=x['category_name'], r=RG.get(x['code'][:3], ''),
                             k=k, p=p, f=f, cb=c, na=pick(n, 'natri', 'key', 'amount'), ch=pick(n, 'cholesterol', 'key', 'amount'), w=flag(k, p, f, c, 0.15))))
    meta = dict(fetched=today, foods=len(fo), dishes=len(di),
                src_foods=BASE + '/vi/cong-cu-va-tien-ich/gia-tri-dinh-duong-thuc-pham',
                src_dishes=BASE + '/vi/cong-cu-va-tien-ich/gia-tri-dinh-duong-mon-an')
    for name, items in (('vdd-thuc-pham.json', fo), ('vdd-mon-an.json', di)):
        with open(os.path.join(ROOT, name), 'w', encoding='utf-8') as fh:
            json.dump({'meta': meta, 'items': items}, fh, ensure_ascii=False, separators=(',', ':'))
    print('Xong:', len(fo), 'thực phẩm,', len(di), 'món ăn')


if __name__ == '__main__':
    main()
