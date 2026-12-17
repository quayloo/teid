#!/usr/bin/env python3
"""Món ăn vặt chưa có trong dữ liệu Viện Dinh dưỡng → data/thuc-pham-bo-sung.json (id av-*).

Mỗi món tính từ thành phần (khối lượng chín, ăn được) × giá trị /100 g:
- 'vf-<mã>' = Bảng thành phần thực phẩm Viện Dinh dưỡng (data/vdd-thuc-pham.json);
- 'us-<fdcId>' = USDA FoodData Central (SR Legacy), số đã tra ngày 17/12/2026, ghi trong USDA bên dưới.
Định lượng thành phần là GIẢ ĐỊNH của Claude theo cách làm phổ biến (ghi trong note từng món),
nên mọi món đều gắn "ước tính" trừ món chỉ có một thành phần lấy thẳng từ nguồn.
Chạy lại: python3 tools/build_an_vat.py && python3 tools/build_thu_vien.py
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
USDA = {  # kcal, P, F, C, Na mg per 100 g — fdc.nal.usda.gov, tra 17/12/2026
    '174249': ('Bạch tuộc, chín (luộc/hấp)', 164, 29.8, 2.08, 4.4, 460),
    '171119': ('Chân gà, luộc', 215, 19.4, 14.6, 0.2, 67),
    '170172': ('Nước cốt dừa', 230, 2.29, 23.8, 5.54, 15),
}

# id, tên, en, khẩu phần (nhãn, g) hoặc None, [(nguồn, g)], ghi chú, ước tính?
MON = [
    ('av-trung-cut-lon-luoc', 'Trứng cút lộn luộc', 'balut quail egg, hột vịt lộn cút',
     ('1 quả', 10), [('vf-9010', 100)],
     'Lấy theo trứng vịt lộn (Viện 9010); 1 quả ≈ 10 g như trứng cút Viện. Cân phần đã bóc vỏ.', True),
    ('av-trung-cut-lon-xao-me', 'Trứng cút lộn xào me', 'balut quail egg tamarind',
     ('1 đĩa', 141), [('vf-9010', 100), ('vf-4065', 15), ('vf-12014', 10), ('vf-6002', 5), ('vf-4103', 3),
                     ('vf-13017', 5), ('vf-4088', 3)],
     '1 đĩa: cút lộn 100 g, me 15 g, đường 10 g, dầu 5 g, tỏi, nước mắm, rau răm.', True),
    ('av-oc-len-xao-dua', 'Ốc len xào dừa', 'snail coconut milk',
     ('1 đĩa', 168), [('vf-8076003', 80), ('us-170172', 60), ('vf-6002', 5), ('vf-13024', 5), ('vf-4103', 3),
                     ('vf-12014', 5), ('vf-13017', 5), ('vf-4088', 5)],
     'Phần ăn được, không vỏ. 1 đĩa: thịt ốc len 80 g, nước cốt dừa 60 g, dầu 5 g, sả, tỏi, đường, nước mắm.', True),
    ('av-bach-tuoc-nuong', 'Bạch tuộc nướng (không sốt)', 'octopus grilled, bạch tuộc luộc, hấp',
     None, [('us-174249', 100)],
     'USDA FDC 174249, bạch tuộc chín không sốt (Viện chưa có).', False),
    ('av-goi-cuon-tom-thit', 'Gỏi cuốn tôm thịt', 'fresh spring roll, cuốn tôm thịt',
     ('1 cuốn', 85), [('vf-1010', 8), ('water', 8), ('vf-1020', 30), ('vf-8051002', 12), ('vf-7018002', 12),
                     ('vf-4090', 10), ('vf-4075', 5)],
     '1 cuốn: bánh đa nem 8 g, bún 30 g, tôm 12 g, thịt luộc 12 g, rau 15 g. Chưa gồm nước chấm.', True),
    ('av-bot-chien-trung', 'Bột chiên trứng', 'fried rice flour cake with egg',
     ('1 đĩa', 258), [('vf-1013', 150), ('vf-9012', 50), ('vf-6002', 15), ('vf-4038', 5), ('vf-13022', 8),
                     ('vf-4033', 30)],
     '1 đĩa: bánh bột gạo 150 g (theo bánh phở Viện), trứng 50 g, dầu 15 g, xì dầu, đu đủ ngâm 30 g.', True),
    ('av-chan-ga-sa-tac', 'Chân gà sả tắc', 'chicken feet lemongrass kumquat',
     None, [('us-171119', 85), ('vf-13024', 5), ('vf-5046', 3), ('vf-13039', 2), ('vf-12014', 3), ('vf-13017', 2)],
     'Chân gà luộc 85% (USDA 171119), sả, tắc, ớt, đường, nước mắm; đã ráo nước ngâm.', True),
    ('av-so-diep-nuong-mo-hanh', 'Sò điệp nướng mỡ hành', 'scallop grilled scallion oil',
     ('1 con', 22), [('vf-8080014', 15), ('vf-6002', 3), ('vf-4038', 2), ('vf-3017011', 2)],
     '1 con: thịt sò điệp 15 g (Viện 8080014), mỡ hành 5 g, lạc rang 2 g.', True),
]


def main():
    vf = {o['c']: o for o in json.load(open(ROOT / 'data/vdd-thuc-pham.json'))['items']}

    def val(src):
        if src == 'water':
            return (0, 0, 0, 0, 0)
        kind, code = src.split('-', 1)
        if kind == 'us':
            return USDA[code][1:]
        o = vf[code]
        return tuple(o.get(k) or 0 for k in ('k', 'p', 'f', 'cb', 'na'))

    path = ROOT / 'data/thuc-pham-bo-sung.json'
    d = json.load(open(path))
    d['items'] = [x for x in d['items'] if not x['id'].startswith('av-')]
    for mid, name, en, serv, rows, note, est in MON:
        W = sum(g for _, g in rows)
        tot = [sum(val(s)[i] * g / 100 for s, g in rows) for i in range(5)]
        per = [t / W * 100 for t in tot]
        x = {'id': mid, 'group': 'Món ăn vặt', 'name': name + (' (ước tính)' if est else ''), 'en': en,
             'kcal100': round(per[0], 1), 'p100': round(per[1], 1), 'f100': round(per[2], 1), 'c100': round(per[3], 1),
             'src': ('Claude ước tính từ thành phần, số liệu Viện Dinh dưỡng' + (' và USDA' if any(s.startswith('us') for s, _ in rows) else '')) if est
                    else 'USDA FoodData Central ' + rows[0][0][3:],
             'state': 'chín', 'note': note}
        if serv:
            x['serving'] = {'label': serv[0], 'g': serv[1]}
            assert abs(serv[1] - W) < 0.01 or len(rows) == 1, (mid, W)
        d['items'].append(x)
        print(f"{mid}: {W} g → {tot[0]:.0f} kcal; /100 g {per[0]:.1f} kcal P{per[1]:.1f} F{per[2]:.1f} C{per[3]:.1f}; "
              f"4P+9F+4C={4*per[1]+9*per[2]+4*per[3]:.1f}")
    d['meta']['note_an_vat'] = ('Món ăn vặt id av-*: tools/build_an_vat.py, tính từ thành phần (Viện Dinh dưỡng, USDA FDC tra 17/12/2026); '
                        'định lượng thành phần là giả định, tên món ghi "(ước tính)".')
    json.dump(d, open(path, 'w'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
