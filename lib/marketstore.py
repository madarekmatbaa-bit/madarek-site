"""متجر الأسواق بصفحة «المنتجات» (عمار 23 ك1 2026).

كل سوق بيشوف منتجات المراكز يلي بتخدمه: سوريا والعراق دمشق وإسطنبول، ليبيا مركز ليبيا وإسطنبول،
تركيا إسطنبول، والدولي كل المراكز. أول زيارة السوق من بلد الزائر (/cc)، والاختيار بينحفظ بالمتصفح.
على كل منتج كوده الجديد بالمركز (tools/codes_2027.py) وعلامة المركز ومدته، والأسعار مو شاملة الشحن.

بيكتب data/store.json (المتصفح بيرسم منه)، وبيرجّع قسم الـ HTML يلي بينحط فوق قائمة المنتجات.
المنتجات يلي ما إلها صفحة بالموقع (مركز ليبيا ومخزن الشام) من data/market_extra.json، وزرها واتساب.
"""
import json, os, re

import catalogs
import desksets

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SECS = [('offers', 'عروض', 'باقات وأطقم جاهزة'),
        ('gifts', 'هدايا دعائية', 'أقلام ودفاتر وإلكترونيات وأطقم VIP بشعاركم'),
        ('flags', 'أعلام ومراسم', 'أعلام مكتبية ومقام وسواري تشريفات وقواعدها'),
        ('signs', 'لوحات وطباعة ديجيتال', 'فلكس، فينيل، فلكس عاكس، كانفاس، طباعة UV'),
        ('paper', 'مطبوعات ورقية', 'كروت وبروشورات وترويسات ودفاتر نماذج'),
        ('textile', 'منسوجات دعائية', 'تيشرتات وفيستات وقبعات مطرّزة ومطبوعة'),
        ('awards', 'دروع وتكريم', 'دروع خشب وكريستال ومعدن وميداليات تكريم'),
        ('food', 'مطاعم ومقاهي', 'منيو ومفارش وأكياس وأكواب ومحارم بشعاركم')]
SUBS = [('vip', 'علب وأطقم VIP'), ('desk', 'أطقم مكاتب'), ('penm', 'أقلام معدن'), ('penp', 'أقلام بلاستيك'), ('penset', 'أقلام فاخرة وأطقم'),
        ('note', 'دفاتر وأجندات'), ('elec', 'إلكترونيات'), ('key', 'ميداليات'), ('mug', 'أكواب وترامس'), ('watch', 'ساعات'),
        ('bag', 'حقائب'), ('office', 'مستلزمات مكتب'), ('misc', 'منوّعات')]
# قسم إلو أسواق معيّنة بس (store.js allowed): بالقائمة الجانبية ما بيطلع بغيرها
SEC_MARKETS = {'signs': 'sy intl'}
# أقسام «قريباً» (متل SOON بـ store.js): المطاعم، والدروع لحد ما تجي منتجاتها وصورها (عمار 24 ك1 2026)
# الدروع مفتوحة لسوق سوريا بس (soon بـ store.js): درع «إكليل» من مخزن دمشق (عمار 25 ك1 2026). الكلمة يلي بتنكتب وقت البناء لباقي الأسواق
SOON_SECS = ('food', 'awards')
# أكياس الكرتون يلي بتنباع لليبيا (عمار 24 ك1 2026): المقاسات والمواصفات من طلبيات ت1 لـ ك1، وصفحتها بـ stock.BAG
BAG = ('9041', 'أكياس كرتون فاخرة', '/media/2027/01/bag-satin.jpg')
# خدمات بتنعمل بدمشق وما إلها منتج بالموقع لسا (صور قسم اللوحات بـ SERVICE_PICS، والباقي لسا ما وصلت). الأكواب والمحارم من تركيا (عمار 23 ك1).
SERVICES = [('signs', 'فلكس مطبوع لكل المقاسات', 'SY'), ('signs', 'فينيل لاصق للواجهات والسيارات', 'SY'), ('signs', 'فلكس عاكس', 'SY'),
            ('signs', 'كانفاس مشدود على إطار', 'SY'), ('signs', 'طباعة UV على الخشب والأكريليك والمعدن', 'SY'),
            ('signs', 'لوحات محلات وواجهات', 'SY'), ('signs', 'ستاندات عرض وبانرات', 'SY'),
            ('food', 'منيو مطاعم ومقاهي', 'SY'), ('food', 'قواعد أكواب ورقية مطبوعة', 'SY'), ('food', 'أكواب ورقية مطبوعة', 'TR'),
            ('food', 'محارم ناشفة بشعاركم', 'TR'), ('food', 'محارم مبللة بشعاركم', 'TR'),
            ('textile', 'فيست عاكس بشعاركم', 'SY'), ('textile', 'بترية مطرّزة', 'SY')]
# صور قسم اللوحات (عمار 25 ك1 2026: «قسم الفليكس كله اعمل له صور احترافيه وانشرها»): نماذج تصميم بشعارنا، مو تصوير شغل منفّذ. الأولى صورة البطاقة.
SERVICE_PICS = {
    'فلكس مطبوع لكل المقاسات': [('signs-flex-banner', 'لافتة فلكس مطبوعة ومشدودة على إطار'), ('signs-flex-lightbox', 'فلكس مضيء على لوحة محل ليلاً')],
    'فينيل لاصق للواجهات والسيارات': [('signs-vinyl-van', 'فينيل مطبوع على سيارة توصيل'), ('signs-vinyl-glass', 'فينيل مقصوص على زجاج واجهة')],
    'فلكس عاكس': [('signs-flex-reflective', 'لوحة طريق من الفلكس العاكس')],
    'كانفاس مشدود على إطار': [('signs-canvas-frame', 'لوحة كانفاس مشدودة على إطار خشب')],
    'طباعة UV على الخشب والأكريليك والمعدن': [('signs-uv-plates', 'لوحات أبواب بطباعة UV على الخشب والأكريليك والمعدن')],
    'لوحات محلات وواجهات': [('signs-shop-sign', 'لوحة محل مطبوعة فوق الواجهة'), ('signs-flex-lightbox', 'لوحة محل مضيئة ليلاً')],
    'ستاندات عرض وبانرات': [('signs-display-stands', 'جدار عرض وستاند وطاولة ترويجية بشعار الشركة')],
}


def service_pics(name):
    return [(f'/media/2027/01/{f}.jpg', alt) for f, alt in SERVICE_PICS.get(name, [])]


# مطبوعات منعملها بإسطنبول (أكوادها بالبوابة) وما إلها صفحة منتج بالموقع: بتطلع بكل الأسواق يلي ورقياتها من إسطنبول (عمار 24 ك1).
PAPER_IST = [('8027', 'فلاير إعلاني', 'flyer-2'), ('8031', 'بطاقات دعوة', 'invitation-2'), ('8033', 'بوستر', 'poster'), ('8063', 'مغناطيس دعائي', 'magnet'),
             ('8034', 'تقويم حائط', 'wall-calendar'), ('8035', 'تقويم مكتبي', 'desk-calendar')]

# عروض من مخزن الشام (عمار 24 ك1 2026: «إذا بدك عروض من سوريا»، واعتمد التلاتة): كل قطع الطقم موجودة بالمخزن، بلا أسعار. بتطلع بسوريا والدولي.
# (الرقم، الاسم، الصورة، الوصف، [(كود صفحة القطعة، شو هي)]). الأرقام بعد آخر رقم من التسعينات بـ codes_2027.json، وstock.products بيفحصها.
OFFERS_SY = [
    ('9038', 'طقم ترحيب: دفتر أخضر وقلم معدن', 'welcome', 'هدية أول يوم عمل، ولضيوف الدورات والمؤتمرات.',
     [('MDV-N03', 'دفتر أخضر بقفل معدني'), ('MDV-P04', 'قلم معدن أخضر')]),
    ('9039', 'طقم إدارة: دفتر وقلم رولر وشاحن لاسلكي', 'office', 'ثلاث قطع سوداء لمكتب المدير وللشركاء.',
     [('MDV-N02', 'دفتر أسود بحزام'), ('MDV-P05', 'قلم رولر أسود، ويتوفر بالأخضر'), ('MDV-E01', 'شاحن لاسلكي مضيء')]),
    ('9040', 'طقم عمل: دفتر وقلم وفلاشة 32 غيغا', 'work', 'لفريق المبيعات والاجتماعات وتسليم الملفات.',
     [('MDV-N01', 'دفتر أسود A5 بقفل فضي'), ('MDV-P02', 'قلم أسود بمشبك ذهبي'), ('MDV-E02', 'فلاشة Type-C بسعة 32 غيغا')])]


def _key(sku, codes):
    if sku in codes:
        return sku, 1
    vs = sorted(k for k in codes if k.startswith(sku + '-V'))
    return (vs[0], len(vs)) if vs else (None, 0)


def _cols(model, codes):
    """حروف ألوان الموديل (lib/colours.py): SY-1023/R."""
    g = (codes.get(model) or {}).get('grp')
    if g:
        return [o['col'] for k, o in sorted(codes.items()) if o.get('grp') == g and o.get('col') and not o.get('same')]
    return [codes[k]['col'] for k in sorted(codes) if k.startswith(model + '-V') and codes[k].get('col')]


def _olds(model, codes):
    """الأكواد القديمة للمجموعة، للبحث بس (ما بتطلع عالبطاقة)."""
    g = (codes.get(model) or {}).get('grp')
    return ' '.join(k for k, o in sorted(codes.items()) if o.get('grp') == g) if g else model


# بضاعة مركز ليبيا محجوبة لحد ما ياخد عمار موافقة صاحبها (عمار 23 ك1 2026: «بس خلّيها منشورة بس اعمل عليها حجب وحُط قريبًا»).
# هالسطر وحده بيرجّعها: False وبناء جديد. بالحجب أصنافها ما بتنكتب بـ store.json، وصورها ما بتطلع مع الموقع (lib/hidden.py)،
# والمتجر بيكتب «قريباً» مكانها بسوق ليبيا والدولي.
LIBYA_STOCK_SOON = True


# نفس الصورة ونفس الاسم والمقاس تماماً: بيطلع واحد منهن بالمتجر، وصفحات الباقي بتضل شغالة (خطة عمار 24 ك1 2026)
TWINS = {'5310', '5311', '5312', '5313', '5314', '3028', '8079'}
# صورتهن اسم مكتوب، ناطرين صور حقيقية من عمار
NO_PHOTO = {'7129', '7130', '4079', '4081', '5210'}

# مكانه بالمتجر بعد رقم تاني، جنب يلي بيشبهه (عمار 24 ك1 عن قلم «زجل»). الترتيب العادي حسب الرقم
AFTER = {'1138': '1129'}


def store_rows(products, thumb_of):
    codes = json.load(open(os.path.join(ROOT, 'data/codes_2027.json')))
    extra = json.load(open(os.path.join(ROOT, 'data/market_extra.json')))
    rows, seen = [], set()
    for p in products:
        k, n = _key(p.get('sku') or '', codes)
        if not k:
            continue
        o = codes[k]
        if o['n'] in seen:
            continue
        seen.add(o['n'])
        if p.get('colours'):
            n = len(p['colours'])
        img = p['images'][0]['src'] if p['images'] else ''
        rows.append(dict(k=o['n'], y=o.get('sy'), c=','.join(o['c']), s=o['s'], u='desk' if p['sku'].startswith('MD-DS') else o['u'] or '', n=p['name'], t=thumb_of(img) if img else '',
                         h=p['path'], o=_olds(p['sku'], codes), v=n, st=o.get('st', 0), cl=_cols(p['sku'], codes)))
    for x in extra:
        o = codes[x['key']]
        if o.get('same') or LIBYA_STOCK_SOON and o['c'] == ['LY']:
            continue
        if o['n'] in seen:
            continue
        seen.add(o['n'])
        rows.append(dict(k=o['n'], y=o.get('sy'), c=','.join(o['c']), s=o['s'], u=o['u'] or '', n=o['name'], t=x['img'], h='',
                         o=_olds(x['old'], codes), v=x['colours'], st=o.get('st', 0), cl=_cols(x['old'], codes)))
    pages = {p['name']: p['path'] for p in products if p.get('service') or p.get('ist') or p.get('offer_sy')}
    rows[:0] = [dict(k=n, y=None, c='SY', s='offers', u='', n=name, t=thumb_of(f'/media/2027/01/offer-{img}.jpg'), h=pages[name], o='', v=0, st=1, cl=[])
                for n, name, img, _, _ in OFFERS_SY]
    n, name, img = BAG
    rows.append(dict(k=n, y=None, c='SY,TR', s='paper', u='', n=name, t=thumb_of(img), h=pages[name], o='', v=0, st=0, cl=[]))
    for s, name, c in SERVICES:
        pics = service_pics(name)
        rows.append(dict(k='', y=None, c=c, s=s, u='', n=name, t=thumb_of(pics[0][0]) if pics else '', h=pages.get(name, ''), o='', v=0, st=0, sv=1))
    for n, name, img in PAPER_IST:
        f = f'/media/2027/01/paper-{img}.jpg'
        rows.append(dict(k=n, y=None, c='TR', s='paper', u='', n=name, t=thumb_of(f) if os.path.exists(ROOT + f) else '', h=pages.get(name, ''), o='', v=0, st=0))
    for r in rows:
        r['n'] = bare(r['n'])
        if r['k'] in AFTER and r['c'] == 'SY':
            r['r'] = AFTER[r['k']] + '~'
    rows = [r for r in rows if r['k'] not in TWINS]
    # يلي صورته كتابة بس بيطلع بآخر قسمه لحد ما تجي صورته
    rows.sort(key=lambda r: r['k'] in NO_PHOTO)
    return rows


def write_store(out_dir, products, thumb_of):
    rows = store_rows(products, thumb_of)
    data = dict(p=rows, s=SECS, u=SUBS)
    os.makedirs(os.path.join(out_dir, 'data'), exist_ok=True)
    with open(os.path.join(out_dir, 'data/store.json'), 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, separators=(',', ':'))
    return len(rows)


def section_html():
    """الهيكل بس: store.js بيعبّيه. بلا JS بتضل قائمة المنتجات العادية تحته."""
    return ('<section class="ms" id="mstore" data-only="ar" aria-label="المتجر حسب السوق" hidden>'
            '<nav class="m-rail ms-secs" id="ms-secs" aria-label="الأقسام" data-hs></nav>'
            '<div class="ms-subs" id="ms-subs" hidden></div>'
            '<div class="ms-tools"><label class="ms-q"><span class="sr-only">بحث بالرقم أو الاسم</span>'
            '<input id="ms-q" type="search" placeholder="ابحث بالرقم أو الاسم: 1021، قلم، علم…" autocomplete="off"></label>'
            '<div class="ms-fl" id="ms-org" role="group" aria-label="المركز"></div></div>'
            '<div class="ms-count" id="ms-count" role="status"></div>'
            f'<a class="ms-cat" id="ms-cat" href="{desksets.CATALOGUE}" target="_blank" rel="noopener" hidden>كتالوج أطقم المكاتب (PDF)</a>'
            '<div class="ms-grid" id="ms-grid"></div>'
            '<div class="ms-more"><button type="button" class="m-btn m-btn-line" id="ms-more" hidden></button></div>'
            f'<p class="ms-more"><a class="ms-cat" href="{catalogs.INTL}" data-mcat target="_blank" rel="noopener">كتالوج المنتجات 2027 (PDF)</a></p>'
            '</section>')


CODE_END = re.compile(r'\s*\b(?:(?:MD|MDV|MDST)-?[A-Z0-9-]+|(?:SY|TR|LY|CN)-\d{4})\s*$')


def bare(name):
    """اسم المنتج بلا كوده: الكود إلو مكان واحد بالصفحة."""
    return re.sub(r'\s*—$', '', CODE_END.sub('', name).strip()) or name


_CODES = None


def product_codes(sku):
    """الكود الجديد للمنتج بكل مركز بينفّذه، متل «SY-1023 · TR-1023»، وحروف ألوانه."""
    global _CODES
    if _CODES is None:
        _CODES = json.load(open(os.path.join(ROOT, 'data/codes_2027.json')))
    k, _ = _key(sku or '', _CODES)
    if not k:
        n = (sku or '')[3:]   # مطبوعات إسطنبول وعروض مخزن الشام ما إلها كود قديم
        if any(sku == f'SY-{x[0]}' for x in OFFERS_SY):
            return dict(codes=[sku], cols=[], centres=['SY'], sec='offers', stock=1)
        if n == BAG[0]:
            return dict(codes=[f'SY-{n}', f'TR-{n}'], cols=[], centres=['SY', 'TR'], sec='paper', stock=0)
        return dict(codes=[sku], cols=[], centres=['TR'], sec='paper', stock=0) if (sku or '')[:3] == 'TR-' and any(x[0] == n for x in PAPER_IST) else None
    o = _CODES[k]
    codes = [f'{c}-{o["sy"] if c == "SY" and o.get("sy") else o["n"]}' for c in o['c']]
    return dict(codes=codes, cols=_cols(sku, _CODES), centres=o['c'], sec=o['s'], stock=1 if o.get('st') else 0)
