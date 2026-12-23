"""صور المنتجات يلي بمتجر الأسواق وما إلها صفحة بالموقع: كتالوج مركز ليبيا وبضاعة مخزن الشام.

    python3 tools/store_media.py <مجلد صور ليبيا out/> <stop.json> <mdst.json> <مجلد صور سوريا الناقصة>

صور ليبيا هي النسخة بلا الخطين وبتعريقة مدارك (خيط صور ليبيا 23 ك1). مخزن الشام من صور البوابة،
وبطاقات الاسم الفاضية (26) ما بتنحط، إلا يلي إلها صورة حقيقية جديدة. بيكتب media/2026/12/store/ وdata/market_extra.json.

من 23 ك1 2026 الصور المعروضة هي نسختها على الخلفية الموحّدة بـ media/2027/01/store/ (tools/background/)، وdata/market_extra.json بيأشّر عليها.
إذا انعاد تشغيل هالملف بيرجّع المسارات للقديم: لازم بعدها التركيب والمسار الجديد.
"""
import json, os, re, sys, urllib.request
from io import BytesIO
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UP = 'media/2026/12/store'
BLANK = {'MDST%02d' % i for i in [*range(59, 65), *range(66, 78), 79, 83, 84, 85, 86, 88, 89, 90]}
PORTAL = 'https://portal.madarekmatbaa.net/media/products/%s.webp'


def save(im, name):
    im = im.convert('RGB')
    im.thumbnail((430, 430), Image.LANCZOS)
    im.save(os.path.join(ROOT, UP, name), quality=82, optimize=True, progressive=True)
    return '/' + UP + '/' + name


def main(ly_dir, stop_path, mdst_path, sy_dir):
    os.makedirs(os.path.join(ROOT, UP), exist_ok=True)
    codes = json.load(open(os.path.join(ROOT, 'data/codes_2027.json')))
    stop = set(json.load(open(stop_path)))
    out = []
    for f in sorted(os.listdir(ly_dir)):
        m = re.fullmatch(r'(MD-LY-\d{3})\.jpg', f)
        if not m or m.group(1) in stop:
            continue
        code = m.group(1)
        vs = sorted(k for k in codes if k.startswith(code + '-V'))
        if not vs:
            continue
        out.append(dict(old=code, key=vs[0], colours=len(vs), img=save(Image.open(os.path.join(ly_dir, f)), code.lower() + '.jpg')))
    fresh = {f[:-4] for f in os.listdir(sy_dir) if f.endswith('.jpg')}
    for code, name, f in json.load(open(mdst_path)):
        if code not in codes:
            continue
        if code in fresh:
            im = Image.open(os.path.join(sy_dir, code + '.jpg'))
        elif f and code not in BLANK:
            im = Image.open(BytesIO(urllib.request.urlopen(PORTAL % f, timeout=30).read()))
        else:
            continue
        # الصور مكتوب عليها الكود القديم تحت عالشمال: منقصّ الشريط حتى ما يطلع كودين
        w, h = im.size
        im = im.crop((int(w * .1), 0, w, int(h * .9)))
        out.append(dict(old=code, key=code, colours=1, img=save(im, code.lower() + '.jpg')))
    json.dump(out, open(os.path.join(ROOT, 'data/market_extra.json'), 'w'), ensure_ascii=False, indent=0)
    print(len(out), 'items')


if __name__ == '__main__':
    main(*sys.argv[1:5])
