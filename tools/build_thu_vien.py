#!/usr/bin/env python3
"""Xếp nhóm thể loại cho thư viện Thêm món → data/thu-vien-nhom.json.

- Nhóm "Đóng gói": sản phẩm đóng gói, chế biến sẵn (mì gói, đồ hộp, sữa, bánh kẹo, bia rượu, giò chả…).
- Thực phẩm sống cần cân trước khi nấu (thịt, cá tươi, gạo, đậu hạt khô, rau tươi để nấu, gia vị, dầu mỡ)
  vào danh sách "song": hiện với nhãn "100 g sống". Quả và rau thường ăn sống không tính là sống.
- Các mục còn lại xếp theo thể loại món bằng từ khoá trên tên; không khớp thì theo nhóm gốc của Viện.
Cách dùng: python3 tools/build_thu_vien.py [thư mục repo]
"""
import json, re, sys, unicodedata
ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
N = lambda s: re.sub(r'\s+', ' ', unicodedata.normalize('NFC', s).lower().strip())
L = lambda f: json.load(open(f'{ROOT}/data/{f}'))

NHOM = ['Cơm, xôi, cháo', 'Bún, phở, mì, miến', 'Thịt, trứng', 'Cá, hải sản', 'Rau, canh, đậu phụ',
        'Bánh', 'Chè, đồ ngọt', 'Quả, hạt', 'Đồ uống', 'Gia vị, nước chấm', 'Đóng gói']

GOI = re.compile(r'^(giò|chả lụa|chả quế|xúc xích|lạp xưởng|lạp sườn|pate|patê|ba tê|ruốc|jambon|dăm bông|nem chua'
                 r'|sữa chua|phó mát|phô mai|sữa đặc|sữa bột|sữa hộp|sữa, bò|sữa bò tươi|sữa dê|sữa tươi tiệt trùng|váng sữa'
                 r'|bánh quy|bánh bích|bánh kem xốp|bánh quế|bánh sô cô la|bánh thỏi|bánh chocopie|bánh gấu|bánh ngũ cốc|bánh con cá|bánh trứng nhện|bánh sữa'
                 r'|kẹo|mứt|bim bim|socola|sô cô la|thạch poke|kem que'
                 r'|bia|rượu|cô nhắc|cốc tain|coca|pepsi|nước tăng lực|nước ngọt|nước khoáng|trà neste|trà túi lọc|cà phê sữa hòa tan|nước giải khát'
                 r'|mỳ ăn liền|mì ăn liền)'
                 r'|hộp\b|đóng hộp|(?<=\S) nước đường|vfresh|th true|vinamilk|chocopie|ritz|merino|custas|milo|yakult|ba vì|\((gói|ly|tô|vắt) \d')

KW = [
 ('Rau, canh, đậu phụ', r'^(nước canh|nước dùng|nước hầm|nước xương|nước luộc|phần nước|canh)'),
 ('Gia vị, nước chấm', r'^(nước chấm|nước mắm|nước sốt|nước trộn|nước ướp|mắm|tương|sốt|xì dầu|magi|dầu|mỡ|muối|đường|mật ong|hạt tiêu|tiêu|ớt|chanh(?! leo)|quất, ớt|tỏi|gừng|riềng|sả|sa tế|mayonnaise|mù tạt|gia vị|bột canh|bột nêm|hạt nêm|mì chính|mỳ chính|giấm|mẻ|nước cốt|cary|ngũ vị|tỏi phi|hành phi)'),
 ('Đồ uống', r'^(nước|trà|cà phê|cafe|americano|cappuccino|latte|espresso|sinh tố|ca cao|cacao|sữa đậu nành|sữa ngô|sữa (bò|tươi)|đồ uống)'),
 ('Chè, đồ ngọt', r'^(chè|kem|caramen|tào phớ|thạch|sữa chua|bánh flan|chè)'),
 ('Bún, phở, mì, miến', r'^(bún|phở|mì|mỳ|miến|hủ tiếu|hủ tíu|bánh canh|bánh đa cua|bánh đa trộn|bánh đa \(?(đỏ|trắng)|cao lầu|lẩu|súp(?! lơ)|hoành thánh|vằn thắn|nui|spaghetti|bánh phở|bánh hỏi)'),
 ('Cơm, xôi, cháo', r'^(cơm|xôi|cháo|cốm|bỏng|ngô|bắp|khoai|sắn|củ (từ|dong|sắn|mỡ|ấu|cái|đậu)|yến mạch|sushi|kimbap)'),
 ('Bánh', r'^(bánh|pizza|burger|hamburger|quẩy|há cảo|sủi cảo|sủi dìn|xíu mại|bột chiên|giò cháo quẩy)'),
 ('Quả, hạt', r'^(quả|hoa quả|chuối|cam|quýt|quít|táo|xoài|dưa hấu|dưa lê|dưa bở|dưa gang|dưa hồng|nho|ổi|bưởi|đu đủ chín|thanh long|dứa|mít|nhãn|vải|chôm chôm|na\b|hồng|lê|mận|mơ|đào|sầu riêng|măng cụt|roi|gioi|vú sữa|dâu|kiwi|bơ (vỏ|quả)|cóc|sấu|me\b|lựu|chanh leo|mãng cầu|hồng xiêm|nhót|muỗm|dừa|cùi dừa|lạc|hạt|óc chó|hạnh nhân|điều|vừng|đậu phộng|macca|quất|mắc coọc|trứng gà, tươi|khế|bơ sáp|long nhãn|cam thảo)'),
 ('Cá, hải sản', r'(^|\s)(cá|tôm|cua|ghẹ|mực|ốc|ngao|hến|trai|sò|lươn|ếch|chạch|trạch|tép|bề bề|hải sản|sứa|hàu|nghêu|rạm|tu hài|ò huyết|bạch tuộc|chả cá)(\s|,|$)'),
 ('Thịt, trứng', r'(^|\s)(thịt|gà|vịt|ngan|ngỗng|bò|lợn|heo|bê|dê|chim|cút|giò|chả|nem|xúc xích|sườn|chân giò|lòng|tim|gan|cật|lưỡi|dạ dày|bầu dục|trứng|trâu|thỏ|nhộng|phá lấu|ba chỉ|ruốc|xiên|bít tết|dồi|tiết|óc|sụn|mề|lạp xưởng|bì|nội tạng|đuôi|tai)(\s|,|$)'),
 ('Rau, canh, đậu phụ', r'^(rau|canh|nộm|gỏi|salad|dưa|cà|su|bí|bầu|mướp|giá|đậu|đỗ|măng|nấm|mộc nhĩ|cải|bắp cải|súp lơ|củ cải|cà rốt|hành|tỏi|ớt|lá|ngó|mồng|muống|ngải|kim chi|dọc|hoa|kho quẹt|thìa là|thì là|hẹ|mùi|cần|kiệu|thân chuối|ngọn|tía tô|kinh giới|húng|diếp|xà lách|sà lách|đu đủ xanh|chuối xanh|củ|khổ qua|mướp đắng|rau)'),
]
# Rau, quả hay ăn sống: cân đúng lượng ăn nên vẫn hiện.
AN_SONG = re.compile(r'^(quả )?(dưa chuột|cà chua|xà lách|sà lách|rau diếp|diếp|rau húng|húng|rau mùi|mùi|tía tô|kinh giới|rau răm|diếp cá|giá|rau thơm|rau sống|kiệu|dưa góp|dưa cải|dưa chua|cà pháo|ớt)')

VF_NHOM = {'Rau, quả, củ dùng làm rau': 'Rau, canh, đậu phụ', 'Thịt và sản phẩm chế biến': 'Thịt, trứng',
           'Thủy sản và sản phẩm chế biến': 'Cá, hải sản', 'Quả chín': 'Quả, hạt', 'Trứng và sản phẩm chế biến': 'Thịt, trứng',
           'Hạt, quả giàu đạm, béo và sản phẩm chế biến': 'Quả, hạt', 'Khoai củ và sản phẩm chế biến': 'Cơm, xôi, cháo',
           'Ngũ cốc và sản phẩm chế biến': 'Cơm, xôi, cháo', 'Nước giải khát': 'Đồ uống', 'Đồ hộp': 'Đóng gói',
           'Sữa và sản phẩm chế biến': 'Đóng gói', 'Gia vị, nước chấm': 'Gia vị, nước chấm', 'Dầu, mỡ, bơ': 'Gia vị, nước chấm', 'Đồ ngọt (đường, bánh, mứt, kẹo)': 'Chè, đồ ngọt', 'Thức ăn truyền thống': 'Bánh'}
VD_NHOM = {'Burger, pizza': 'Bánh', 'Bánh đa, bún, phở': 'Bún, phở, mì, miến', 'Chè, caramen, kem': 'Chè, đồ ngọt',
           'Các loại bánh': 'Bánh', 'Các loại trái cây': 'Quả, hạt', 'Các món bánh, kẹo': 'Bánh', 'Các món chế biến sẵn': 'Đóng gói',
           'Các món khoai củ và hạt': 'Cơm, xôi, cháo', 'Các món đồ uống': 'Đồ uống', 'Cơm các loại': 'Cơm, xôi, cháo',
           'Cơm, cháo, xôi': 'Cơm, xôi, cháo', 'Giải khát': 'Đồ uống', 'Ngao, ốc': 'Cá, hải sản', 'Món canh': 'Rau, canh, đậu phụ',
           'Chè, các loại giải khát': 'Chè, đồ ngọt', 'Các món xôi, chè': 'Chè, đồ ngọt', 'Các món trứng, sữa và chế phẩm': 'Thịt, trứng',
           'Món xào': 'Rau, canh, đậu phụ', 'Các món dầu mỡ và gia vị': 'Rau, canh, đậu phụ',
           'Bánh canh, bánh đa, bún, cháo, súp, hoành thánh, hủ tiếu, miến, mỳ, phở, lẩu': 'Bún, phở, mì, miến',
           'Bún, cơm, xôi, cháo': 'Cơm, xôi, cháo', 'Các món khác': 'Thịt, trứng'}
COOK = re.compile(r'luộc|chần|hấp|nướng|rang|chiên|rán|xào|kho|om|hầm|chín|quay|nấu|tần|rim|sốt|muối|chua|ngâm|đồ\b')

def the_loai(name, goc=None, bang=None):
    s = N(name)
    if GOI.search(s): return 'Đóng gói'
    for g, rx in KW:
        if re.search(rx, s): return g
    return (bang or {}).get(goc) or 'Thịt, trứng'

def vf_an(o, song):
    """Thực phẩm Viện cần cân sống trước khi nấu → ẩn."""
    s, g = N(o['n']), o['g']
    if GOI.search(s) or g == 'Đồ hộp': return False
    if o['c'] in song: return True
    if g in ('Gia vị, nước chấm', 'Dầu, mỡ, bơ'): return True
    if g == 'Đồ ngọt (đường, bánh, mứt, kẹo)' and re.match(r'(đường|mật ong|mạch nha|bột ca cao)', s): return True
    if g in ('Quả chín', 'Thức ăn truyền thống', 'Nước giải khát', 'Sữa và sản phẩm chế biến', 'Đồ ngọt (đường, bánh, mứt, kẹo)'): return False
    if COOK.search(s) or AN_SONG.search(s): return False
    if g in ('Thịt và sản phẩm chế biến', 'Thủy sản và sản phẩm chế biến', 'Trứng và sản phẩm chế biến', 'Rau, quả, củ dùng làm rau'): return True
    if re.search(r'tươi|sống|khô|^bột', s) and g != 'Hạt, quả giàu đạm, béo và sản phẩm chế biến': return True
    if g == 'Hạt, quả giàu đạm, béo và sản phẩm chế biến' and re.search(r'hạt, khô|sống|^bột|tươi', s) and not re.match(r'(cùi dừa|quả)', s): return True
    return False

def main():
    vf = L('vdd-thuc-pham.json')['items']; vd = L('vdd-mon-an.json')['items']; mc = L('vdd-mon-chin.json')['items']
    qd = L('vdd-quy-doi-chin.json')['items']; bs = L('thuc-pham-bo-sung.json')['items']; song = set(L('thuc-pham-song.json')['codes'])
    vdg = {o['c']: o['g'] for o in vd}
    out = {}
    for o in vd: out['vd-'+o['c']] = the_loai(o['n'], o['g'], VD_NHOM)
    for o in mc: out[o['id']] = the_loai(o['n'], vdg.get(o['src'][0]), VD_NHOM)
    for o in qd: out[o['id']] = the_loai(o['n'], vdg.get(o['c']), VD_NHOM)
    raw = []
    for o in vf:
        out['vf-'+o['c']] = the_loai(o['n'], o['g'], VF_NHOM)
        if vf_an(o, song): raw.append('vf-'+o['c'])
    for o in bs: out[o['id']] = 'Đóng gói' if o.get('portion') else the_loai(o['name'])
    json.dump({'meta': {'nhom': NHOM, 'note': 'Nhóm thể loại cho thư viện Thêm món; "song" = thực phẩm tính theo khối lượng sống (cân trước khi nấu). Sinh bởi tools/build_thu_vien.py.'},
               'nhom': out, 'song': raw}, open(f'{ROOT}/data/thu-vien-nhom.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    from collections import Counter
    print(Counter(out.values()), len(raw), 'sống')

main()
