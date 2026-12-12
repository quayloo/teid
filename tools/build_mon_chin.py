"""Lập thư viện "món chín /100 g" từ số đo của Viện Dinh dưỡng và danh sách thực phẩm tính theo khối lượng sống.

Chạy:  python tools/build_mon_chin.py
Đọc:   data/vdd-mon-an.json, data/vdd-thuc-pham.json, data/ghep-thanh-phan.json, data/thuc-pham-bo-sung.json
Ghi:   data/vdd-mon-chin.json  (món đã nấu, kcal/100 g chín lấy từ dòng thành phần có kcal của Viện)
       data/thuc-pham-song.json (mã thực phẩm Viện tính theo khối lượng sống/khô, cần nấu chín mới ăn)

Nguyên tắc: người dùng cân đồ ăn đã nấu chín, nên mục nhập theo gram phải là gram chín.
- Món chín: mỗi tên dòng thành phần (món HAN/HAP/SFF, khối lượng đã nấu) có kcal của Viện.
  kcal/100 g = trung vị các lần xuất hiện. Bỏ dòng Viện ghi theo khối lượng sống/khô (kcal ≈ thực phẩm sống, hoặc tên trong SONG_TEN). Bỏ tên có biên độ lệch > 5% và > 5 kcal/100 g (đưa vào báo cáo).
  Đạm/béo/bột đường: chia năng lượng theo tỷ lệ của thực phẩm ghép (ghep-thanh-phan.json); chưa ghép thì theo món Viện cùng tên, rồi thực phẩm Viện cùng tên; không có thì để trống.
- Thực phẩm sống: nhóm thịt, thủy sản, ngũ cốc, khoai củ, hạt đậu có tên tươi/sống/khô/bột... cần nấu.
"""
import json, os, re, statistics, unicodedata

D = os.path.join(os.path.dirname(__file__), '..', 'data')
rd = lambda n: json.load(open(os.path.join(D, n), encoding='utf-8'))
nfc = lambda s: unicodedata.normalize('NFC', s).strip()
key = lambda s: nfc(s).lower()

dishes = rd('vdd-mon-an.json')['items']
foods = rd('vdd-thuc-pham.json')['items']
gh = rd('ghep-thanh-phan.json')
extra = rd('thuc-pham-bo-sung.json')['items']

# Nguồn tỷ lệ đạm/béo/bột đường theo id
ref = {}
for o in foods: ref['vf-' + o['c']] = (o.get('p'), o.get('f'), o.get('cb'))
for o in gh.get('foods', []): ref[o['id']] = (o.get('p'), o.get('f'), o.get('cb'))
for o in dishes: ref['vd-' + o['c']] = (o.get('p'), o.get('f'), o.get('cb'))
for o in extra: ref[o['id']] = (o.get('p100'), o.get('f100'), o.get('c100'))


def split(k, rid):
    t = ref.get(rid)
    if not t or all(v in (None, '') for v in t): return None
    p, f, c = [float(v or 0) for v in t]
    e = 4 * p + 9 * f + 4 * c
    if e <= 0: return None
    r = lambda z: round(z, 1)
    return r(k * 4 * p / e / 4), r(k * 9 * f / e / 9), r(k * 4 * c / e / 4)


# Thực phẩm Viện đã có bản nấu chín (mã 7 chữ số) — tránh trùng
cooked_vf = {o['c']: o for o in foods if len(o['c']) == 7}

NEED = {'Thịt và sản phẩm chế biến', 'Thủy sản và sản phẩm chế biến', 'Ngũ cốc và sản phẩm chế biến',
        'Khoai củ và sản phẩm chế biến', 'Hạt, quả giàu đạm, béo và sản phẩm chế biến'}
COOK = re.compile(r'luộc|rán|chiên|hấp|nướng|chín|xào|rang|hầm|quay|kho\b|nấu|chần|áp chảo|hộp|ninh', re.I)


def is_raw(o):
    n, g = o['n'], o['g']
    if g not in NEED or COOK.search(n): return False
    if g in ('Thịt và sản phẩm chế biến', 'Thủy sản và sản phẩm chế biến'):
        if n.startswith('Bánh phồng tôm'): return True
        return bool(re.search(r'tươi|sống|\braw\b', n, re.I)) and 'khô' not in n
    if g == 'Ngũ cốc và sản phẩm chế biến':
        return bool(re.match(r'Gạo|Kê|Ngô|Bột|Mỳ sợi|Mỳ ăn liền|Sợi mỳ|Bánh đa', n))
    if g == 'Khoai củ và sản phẩm chế biến':
        return bool(re.search(r'tươi|khô|^Bột|^Miến|^Trân châu', n))
    return bool(re.search(r'^Đậu .*hạt,? khô|^Hạt dẻ|^Hạt mít|^Lạc hạt|^Bột|^Sữa bột|^Đậu phụ chúc', n))


rows = {}
for x in dishes:
    if x['c'].startswith('VPF'): continue
    for r in x['tp']:
        if len(r) < 4 or not r[1] or r[2] != 'g': continue
        n = nfc(r[0])
        if re.search(r'\bsống\b', n, re.I) and key(n) != 'rau sống': continue
        rows.setdefault(key(n), []).append((n, x['c'], x['n'], r[1], r[3]))

items, lech, trung, songrow = [], [], [], []
# Mã thực phẩm sống/khô cần nấu (tính trước để loại dòng món mà Viện ghi theo khối lượng sống)
SONG_TEN = re.compile(r'^(Bột (chiên|làm|năng|mỳ|ngô|đao)|Mộc nhĩ|Nấm hương chần|Hạt sen$|Chè đậu (xanh|đen)$|Ốc (bươu|nhồi)|Ngô tươi xào|Lạc đồ|Trân châu)', re.I)
for k, v in sorted(rows.items()):
    per = [a[4] / a[3] * 100 for a in v]
    med = statistics.median(per)
    spread = (max(per) - min(per)) / med if med else 0
    name = max(set(a[0] for a in v), key=lambda s: sum(1 for a in v if a[0] == s))
    src = sorted(set(a[1] for a in v))
    if max(per) - min(per) > max(0.05 * med, 5):
        lech.append({'n': name, 'min': round(min(per), 1), 'max': round(max(per), 1), 'src': src})
        continue
    m = gh['map'].get(k)
    rid = m[0] if isinstance(m, list) else m
    if rid and rid.startswith('vf-') and rid[3:] in cooked_vf and abs(cooked_vf[rid[3:]]['k'] - med) <= 0.03 * med:
        trung.append({'n': name, 'k': round(med, 1), 'vf': cooked_vf[rid[3:]]['n']})
        continue
    ex = next((o for o in extra if o['id'] == rid), None)
    if ex and abs(ex['kcal100'] - med) <= 0.03 * med:
        trung.append({'n': name, 'k': round(med, 1), 'vf': ex['name']})
        continue
    fv = next((o for o in foods if rid and rid == 'vf-' + o['c']), None)
    if name != 'Lạc rang' and (SONG_TEN.search(name) or (fv and is_raw(fv) and abs(fv['k'] - med) <= 0.05 * fv['k'])):
        songrow.append({'n': name, 'k': round(med, 1), 'ref': (fv or {}).get('n', ''), 'refk': (fv or {}).get('k'), 'src': src})
        continue
    kk = round(med, 1)
    mac = split(kk, rid) if rid else None
    if not mac and not rid:
        # Chưa ghép thực phẩm: lấy tỷ lệ đạm/béo/bột đường của chính món Viện có cùng tên (hoặc món nguồn chỉ gồm dòng này).
        for d in [x for x in dishes if key(x['n']) == k] + [x for x in dishes if x['c'] in src and len(x['tp']) == 1]:
            mac = split(kk, 'vd-' + d['c'])
            if mac: rid = 'vd-' + d['c']; break
        if not mac:
            fv2 = next((o for o in foods if key(o['n']) == k), None)
            if fv2:
                mac = split(kk, 'vf-' + fv2['c'])
                if mac: rid = 'vf-' + fv2['c']
    items.append({'id': 'mc-' + re.sub(r'[^a-z0-9]+', '-', unicodedata.normalize('NFD', k.replace('đ', 'd')).encode('ascii', 'ignore').decode()).strip('-'),
                  'n': name, 'k': kk, 'p': mac[0] if mac else None, 'f': mac[1] if mac else None, 'cb': mac[2] if mac else None,
                  'ref': rid, 'src': src})

# trùng id slug
seen = {}
for o in items:
    if o['id'] in seen:
        seen[o['id']] += 1; o['id'] += '-' + str(seen[o['id']])
    else: seen[o['id']] = 1

json.dump({'meta': {'note': 'Món đã nấu, kcal/100 g chín theo dòng thành phần có kcal trong CSDL món ăn Viện Dinh dưỡng (trung vị). Đạm/béo/bột đường chia theo tỷ lệ thực phẩm ghép (ref).',
                    'lech': lech, 'trung': trung, 'song': songrow}, 'items': items},
          open(os.path.join(D, 'vdd-mon-chin.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

raw = [o['c'] for o in foods if is_raw(o)]
json.dump({'meta': {'note': 'Mã thực phẩm Viện tính theo khối lượng sống/khô, cần nấu chín mới ăn: không hiện khi thêm món vào nhật ký (vẫn dùng làm thành phần).'},
           'codes': raw}, open(os.path.join(D, 'thuc-pham-song.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('món chín', len(items), '· dòng tính theo sống', len(songrow), '· lệch', len(lech), '· trùng thực phẩm chín', len(trung), '· thực phẩm sống', len(raw))
