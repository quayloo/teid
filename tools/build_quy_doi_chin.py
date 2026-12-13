#!/usr/bin/env python3
"""Quy đổi món VPF (định lượng nguyên liệu SỐNG) sang giá trị trên 100 g món CHÍN.

Nguyên tắc: năng lượng và chất dinh dưỡng của cả suất giữ nguyên (số của Viện);
chỉ khối lượng thay đổi. Khối lượng chín = Σ (g sống × hệ số sản lượng y).
y lấy theo tỷ số chất được bảo toàn khi nấu (đạm với thịt/cá/trứng/đậu, bột đường
với gạo/mỳ/khoai) giữa cặp thực phẩm sống – chín trong USDA FoodData Central (SR Legacy),
hoặc cặp sống – chín của chính Viện Dinh dưỡng (gạo → cơm/xôi, đậu phụ → đậu phụ rán).
Dầu, mỡ, gia vị, sản phẩm ăn ngay, rau quả: y = 1.
Món có nguyên liệu tính cả xương/vỏ, món nước không ghi lượng nước, bột làm vỏ/áo,
nguyên liệu khô hoặc chưa có hệ số: không quy đổi (giữ nhập theo suất).
"""
import json, re, sys, unicodedata
ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'

def N(s): return unicodedata.normalize('NFC', s).lower().strip()

# (khóa, y, nguồn)
Y = {
 'gao_te':   (346/180.1, 'Viện: gạo tẻ xát máy 346 kcal/100 g sống → cơm tẻ 180,1 kcal/100 g chín'),
 'gao_nep':  (350/230.0, 'Viện: gạo nếp 350 kcal/100 g sống → xôi trắng 230 kcal/100 g chín'),
 'lon_nac_kho': (21.4/28.6, 'USDA 168230/168231: thăn lợn nạc sống/om, tỷ số đạm'),
 'lon_nac_ran': (22.4/30.5, 'USDA 168315/168294: thăn lợn nạc sống/rán chảo, tỷ số đạm'),
 'lon_mo_kho':  (272.6/389.1, 'USDA 167853/167854: sườn lợn nạc mỡ sống/om, tỷ số năng lượng (thịt mỡ chảy mỡ khi nấu)'),
 'lon_mo_ran':  (272.6/361.7, 'USDA 167853/169178: sườn lợn nạc mỡ sống/quay, tỷ số năng lượng (thịt mỡ chảy mỡ khi nấu)'),
 'chan_gio':    (239.7/265.6, 'USDA 168222/168223: đùi lợn nạc mỡ sống/quay, tỷ số năng lượng (thịt mỡ chảy mỡ khi nấu)'),
 'bo_kho':   (21.8/32.4, 'USDA 171206/171203: thịt bò vai sống/om, tỷ số đạm'),
 'bo_ran':   (23.6/31.6, 'USDA 173997/171808: thịt bò đùi nạc sống/nướng, tỷ số đạm'),
 'ga_ran':   (21.4/30.6, 'USDA 171052/171053: thịt gà sống/rán, tỷ số đạm'),
 'ga_kho':   (21.4/27.3, 'USDA 171052/171451: thịt gà sống/hầm, tỷ số đạm'),
 'vit':      (18.3/23.5, 'USDA 172410/172411: thịt vịt sống/quay, tỷ số đạm'),
 'ca':       (20.1/26.2, 'USDA 175176/175177: cá rô phi sống/chín khô, tỷ số đạm'),
 'tom':      (20.1/24.0, 'USDA 175179/175180: tôm sống/chín, tỷ số đạm'),
 'muc':      (15.6/17.9, 'USDA 174223/171982: mực sống/rán, tỷ số đạm'),
 'trung_ran': (12.6/13.6, 'USDA 171287/173423: trứng gà sống/rán, tỷ số đạm'),
 'gan':      (21.4/26.0, 'USDA 167862/167863: gan lợn sống/om, tỷ số đạm'),
 'tim':      (17.3/23.6, 'USDA 168267/168268: tim lợn sống/om, tỷ số đạm'),
 'long':     (16.8/21.4, 'USDA 167867/168323: dạ dày lợn sống/ninh, tỷ số đạm (dùng chung cho lòng, tai, lưỡi, cật)'),
 'dau_phu_ran': ((139/1.665-7)/80, 'Viện: Đậu phụ rán 166,5 kcal/100 g chín so với định lượng VPF-000124 (80 g đậu + 7 g dầu = 139 kcal)'),
 'mi_kho':   (71.3/25.2, 'USDA 169755/169762: mỳ trứng khô/luộc, tỷ số bột đường'),
 'spaghetti':(74.7/30.9, 'USDA 168927/168928: mỳ Ý khô/luộc, tỷ số bột đường'),
 'do_xanh':  (23.9/7.02, 'USDA 174256/174257: đậu xanh hạt khô/luộc, tỷ số đạm'),
 'dau_trang':(23.4/9.73, 'USDA 175202/175203: đậu trắng hạt khô/luộc, tỷ số đạm'),
 'nam_kho':  (75.4/14.4, 'USDA 168436/168437: nấm hương khô/nấu, tỷ số bột đường (dùng cho mộc nhĩ, nấm hương khô)'),
 'khoai_luoc': (17.5/20.0, 'USDA 170026/170438: khoai tây sống/luộc, tỷ số bột đường (dùng cho khoai, sắn, củ luộc)'),
 'nhuyen_the': (11.9/23.8, 'USDA 174216/174217: vẹm xanh sống/chín (luộc, hấp), tỷ số đạm (dùng chung cho thịt hến, trai, ốc, ngao, sò đã bóc vỏ)'),
 'one':      (1.0, 'Không đổi khối lượng: dầu, mỡ, gia vị, sản phẩm ăn ngay, rau, quả, nước dùng'),
}

COOK = re.compile(r'luộc|hấp|kho|rim|om|nướng|quay|rang|rán|chiên|xào|sốt')
READY = re.compile(r'hộp|khô|bò húc|xúc xích|giò|chả lợn|pate|lạp xưởng|nem chua|sống')
FRY = re.compile(r'rán|chiên|xào|rang|nướng|quay|bít tết|ốp|lúc lắc|xiên')
WATER_DISH = re.compile(r'^(canh|cháo|chè|súp|lẩu|tào phớ)|nước$| nước\b|nấu đông|tần|om sấu')
WATER_ING = re.compile(r'^nước (dùng|canh|luộc|dừa)')
EXCL_ING = [
 (re.compile(r'cả xương|nguyên con|cả con|cả vỏ|cả bắp|ăn cả con|285 g cả vỏ|cả hạt'), 'tính cả xương/vỏ'),
 (re.compile(r'^bột(?! (canh|nêm|ngọt))|bột chiên|bánh đa nem|vỏ (bánh|nem)'), 'có bột/vỏ bánh, khối lượng chín không xác định'),
 (re.compile(r'miến|hủ tiếu|tôm khô|mực khô|hạt sen khô|long nhãn|trân châu|cốm|đỗ đen|đậu đen|ý dĩ|hạt sen'), 'nguyên liệu khô chưa có hệ số'),
 (re.compile(r'^dồi(?!.*chín)'), 'dồi chưa có hệ số'),
 (re.compile(r'phồng tôm'), 'bánh phồng tôm nở và ngấm dầu khi chiên, chưa có hệ số'),
 (re.compile(r'^(?!thịt |nước )((.*\s)?ốc\b|.*hến|.*trai|.*ngao|sò|ò huyết)|nhộng'), 'nhuyễn thể còn vỏ/côn trùng chưa có hệ số'),
 (re.compile(r'khoai tây chiên'), 'khoai chiên chưa có hệ số'),
]

def cls(ing, dish):
    n = N(ing); d = N(dish); fry = bool(FRY.search(d))
    if n.startswith('bột gạo rang'): return 'one', None   # thính: đã rang, ăn ngay
    if re.match(r'thịt (ốc|hến|trai|ngao|sò)', n): return 'nhuyen_the', None
    for rx, why in EXCL_ING:
        if rx.search(n): return None, why
    if re.search(r'chín|luộc$|rán$|hộp|xá xíu|giò|chả|pate|xúc xích|lạp xưởng|ruốc|nem chua|dồi lợn chín', n):
        if not re.search(r'^thịt|^dồi lợn$|^tiết', n) or 'chín' in n: return 'one', None
    if WATER_ING.search(n) or n.startswith('bánh'): return 'one', None
    if re.search(r'^(mắm|sữa|nước mắm|xì dầu|tương|dầu hào|sốt)', n): return 'one', None
    if re.search(r'gạo tẻ', n): return 'gao_te', None
    if re.search(r'gạo nếp', n): return 'gao_nep', None
    if re.search(r'spaghetti', n): return 'spaghetti', None
    if re.search(r'^m[ỳì] (khô|trứng)$|^m[ỳì]$', n): return 'mi_kho', None
    if re.search(r'^(đỗ|đậu) xanh$', n): return 'do_xanh', None
    if re.search(r'^đậu trắng', n): return 'dau_trang', None
    if re.search(r'^(nấm hương|mộc nhĩ)( khô)?$', n): return 'nam_kho', None
    if re.search(r'^(dầu|mỡ|bơ)', n) and 'bơ sáp' not in n and 'bơ vỏ' not in n: return 'one', None
    if re.search(r'^đậu phụ', n):
        if 'rán' in n: return 'one', None
        return ('dau_phu_ran' if re.search(r'rán|chiên', d) else 'one'), None
    if re.search(r'trứng', n): return ('trung_ran' if fry else 'one'), None
    if re.search(r'^gan', n): return 'gan', None
    if re.search(r'^tim', n): return 'tim', None
    if re.search(r'bầu dục|cật|dạ dày|lòng|tai lợn|lưỡi|đuôi lợn|bì lợn|mề|óc|dồi|tiết', n): return 'long', None
    if re.search(r'chân giò', n): return 'chan_gio', None
    if re.search(r'ba chỉ|sườn|sấn|thịt lợn mỡ|thịt mỡ|chả mỡ', n) and 'mông' not in n:
        return ('lon_mo_ran' if fry else 'lon_mo_kho'), None
    if re.search(r'thịt (lợn|heo|nạc)|nạc vai|thăn|mông|thịt nạc', n) and not re.search(r'bò|bê|trâu|dê', n):
        return ('lon_nac_ran' if fry else 'lon_nac_kho'), None
    if re.search(r'\bbò\b|\bbê\b|trâu|\bdê\b', n): return ('bo_ran' if fry else 'bo_kho'), None
    if re.search(r'\bgà\b|ếch', n): return ('ga_ran' if fry else 'ga_kho'), None
    if re.search(r'vịt|ngan|chim', n): return 'vit', None
    if re.search(r'^cá\b|trạch|lươn', n) and 'cà' not in n: return 'ca', None
    if re.search(r'tôm|cua|ghẹ|tép', n): return 'tom', None
    if re.search(r'^mực', n): return 'muc', None
    if re.search(r'^(khoai|sắn|củ từ|củ đậu|su hào|cà rốt|củ cải)', n) and re.search(r'luộc', d): return 'khoai_luoc' if n.startswith(('khoai','sắn','củ từ')) else 'one', None
    if re.search(r'^(khoai|sắn)', n): return None, 'khoai/sắn chế biến khác luộc chưa có hệ số'
    return 'one', None   # rau, quả, gia vị, nước chấm, sản phẩm ăn ngay

# Món VPF không quy đổi được bằng hệ số nhưng chính Viện có số đo trên món chín cùng loại (khác tên):
# dùng giá trị 100 g chín của món tham chiếu. Món cùng tên đã tự gộp trong app nên không cần ghi ở đây.
# Chỉ giữ cặp có khối lượng chín suy ra (kcal suất ÷ kcal/100 g tham chiếu) hợp lý so với định lượng sống;
# đã loại Nước cam vắt, Vịt rang, Tôm lăn bột, Nem rán, Cánh gà tẩm bột, Cá tẩm bột, Thịt vịt luộc, Ốc nhồi hấp.
REF = {
 'VPF-000438': 'mc-cha-muc-chien',    # Chả mực → Chả mực chiên
 'VPF-000348': 'mc-xoi-khuc',         # Xôi bánh khúc → Xôi khúc
 'VPF-000293': 'vf-15010',            # Bánh cuốn thịt → Bánh cuốn nóng nhân thịt
 'VPF-000266': 'mc-my-van-than',      # Mỳ vằn thắn, sủi cảo → Mỳ vằn thắn
 'VPF-000114': 'mc-ca-ro-phi-dong-ran',    # Cá rô phi rán → Cá rô phi đồng rán
 'VPF-000110': 'vf-8051014',          # Tôm nướng → Tôm biển, nướng
 'VPF-000104': 'mc-thit-chim-nuong',  # Chim câu nướng → Thịt chim nướng
 'VPF-000083': 'vf-8044002',          # Ốc vặn luộc → Ốc vặn, luộc
 'VPF-000050': 'vf-15057',            # Gà tần thuốc bắc → Gà tần
 'VPF-000106': 'vd-HAP-211097',       # Sò huyết nướng mỡ hành → Sò huyết nướng (Hải Phòng, có khối lượng chín)
}

def refs(root):
    R = {}
    for o in json.load(open(f'{root}/data/vdd-mon-chin.json'))['items']:
        R[o['id']] = (o['n'], o['k'], o.get('p'), o.get('f'), o.get('cb'), None, 'Viện Dinh dưỡng · món chín')
    for o in json.load(open(f'{root}/data/vdd-thuc-pham.json'))['items']:
        R['vf-'+o['c']] = (o['n'], o.get('k'), o.get('p'), o.get('f'), o.get('cb'), o.get('na'), 'Viện Dinh dưỡng · bảng thành phần thực phẩm')
    for o in json.load(open(f'{root}/data/vdd-mon-an.json'))['items']:
        if o.get('wt') and not o['c'].startswith('VPF-'):
            f = 100/o['wt']; r = lambda v: None if v is None else round(v*f, 1)
            R['vd-'+o['c']] = (o['n'], r(o['k']), r(o.get('p')), r(o.get('f')), r(o.get('cb')), r(o.get('na')), 'Viện Dinh dưỡng · món '+o['c'])
    return R

def alias(x, why):
    rn, k, p, f, cb, na, src = REFS[REF[x['c']]]
    return {'id': 'qd-'+x['c'], 'n': x['n'], 'c': x['c'], 'k': k, 'p': p, 'f': f, 'cb': cb, 'na': na,
            'suatSong': x['wt'], 'suatChin': round(x['k']/k*100) if k else None, 'kSuat': x['k'],
            'ref': REF[x['c']], 'refN': rn, 'refSrc': src, 'lyDo': why}

def main():
    dishes = json.load(open(f'{ROOT}/data/vdd-mon-an.json'))['items']
    mc = {N(x['n']): x for x in json.load(open(f'{ROOT}/data/vdd-mon-chin.json'))['items']}
    out, skip, dup, san, thia = [], [], [], [], []
    global REFS; REFS = refs(ROOT)
    for x in dishes:
        if not x['c'].startswith('VPF-'): continue
        tp = x.get('tp') or []
        if not tp or not x.get('k'): skip.append((x, 'không có thành phần')); continue
        d = N(x['n'])
        if any(re.match(r'thìa(?! là)', N(r[0])) for r in tp):
            thia.append(x['c']); continue   # định lượng theo thìa: tổng gam không phải khối lượng một suất
        if len(tp) == 1 and (not COOK.search(d) or READY.search(d)):
            san.append(x['c']); continue   # một nguyên liệu, không qua nấu hoặc sản phẩm ăn ngay
        has_water = any(WATER_ING.search(N(r[0])) for r in tp)
        if WATER_DISH.search(d) and not has_water:
            if x['c'] in REF: out.append(alias(x, 'món nước, không ghi lượng nước')); continue
            skip.append((x, 'món nước, không ghi lượng nước')); continue
        rows, why = [], None
        for r in tp:
            if r[2] not in ('g', 'ml'): why = 'đơn vị khác g/ml'; break
            k, w = cls(r[0], x['n'])
            if k is None: why = f'{r[0]}: {w}'; break
            rows.append([r[0], r[1], k, round(r[1]*Y[k][0], 1)])
        if why:
            if x['c'] in REF: out.append(alias(x, why)); continue
            skip.append((x, why)); continue
        if all(r[2] == 'one' for r in rows):
            san.append(x['c']); continue   # mọi nguyên liệu y = 1: khối lượng sống = khối lượng chín
        cw = sum(r[3] for r in rows)
        f = 100 / cw
        it = {'id': 'qd-' + x['c'], 'n': x['n'], 'c': x['c'], 'k': round(x['k']*f, 1),
              'p': None if x.get('p') is None else round(x['p']*f, 1),
              'f': None if x.get('f') is None else round(x['f']*f, 1),
              'cb': None if x.get('cb') is None else round(x['cb']*f, 1),
              'na': None if x.get('na') is None else round(x['na']*f),
              'suatSong': x['wt'], 'suatChin': round(cw), 'kSuat': x['k'],
              'rows': rows}
        m = mc.get(d)
        if m:   # đã có món chín cùng tên từ số liệu chín của Viện: giữ món đó, không thêm bản quy đổi
            it['vien'] = m['k']; it['vienId'] = m['id']; dup.append(it); continue
        out.append(it)
    used = sorted({r[2] for it in out for r in it.get('rows', [])})
    meta = {'chinSan': san, 'theoThia': thia,
            'note': 'Quy đổi món VPF (định lượng sống) sang 100 g món chín. Năng lượng cả suất giữ nguyên số của Viện; khối lượng chín = Σ g sống × hệ số.',
            'heSo': {k: {'y': round(Y[k][0], 3), 'nguon': Y[k][1]} for k in used}}
    json.dump({'meta': meta, 'items': out}, open(f'{ROOT}/data/vdd-quy-doi-chin.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    json.dump([[s['c'], s['n'], w] for s, w in skip], open('/tmp/qd/skip.json', 'w'), ensure_ascii=False)
    json.dump(dup, open('/tmp/qd/dup.json', 'w'), ensure_ascii=False)
    print(len(san), 'món nhập theo gam được (khối lượng không đổi);', len(dup), 'trùng tên món chín Viện (không thêm);', len(out), 'quy đổi;', len(skip), 'không quy đổi')

main()
