"""صفحة لكل صنف بالمتجر ما كان إلو صفحة: بضاعة مخزن الشام (data/market_extra.json) والخدمات (marketstore.SERVICES).

عمار 24 ك1 2026: «لمّا عم اضغط على منتج عم ياخدني على الواتساب، هو لازم يطلع لي تفاصيل عن المنتج»، واعتمد خطة الموقع.
كل صنف بيصير منتج بنفس شكل منتجات content/catalog.json وقت البناء بس، فبياخد صفحته وSEO والبحث والترجمة من نفس الطريق.
عليه `site_only`: ملف البوابة (portal-feed) ما بيشوفه، لأنو البوابة عندها هالأصناف بأكوادها.
ألوان الموديل الواحد (grp بـ codes_2027.json) صفحة وحدة، وكل لون بصورته.
"""
import json
import os
import re
import urllib.parse as up

import marketstore

SITE = 'https://www.madarekmatbaa.com'
CAT = {'penp': 80, 'penm': 224, 'note': 296, 'vip': 302, 'key': 276, 'watch': 312, 'bag': 333, 'elec': 330, 'mug': 309, 'flags': 346, 'textile': 79, 'awards': 304}
COLOUR = {'K': 'أسود', 'W': 'أبيض', 'R': 'أحمر', 'B': 'أزرق', 'N': 'كحلي', 'G': 'أخضر', 'Y': 'أصفر', 'O': 'برتقالي', 'P': 'زهري', 'V': 'بنفسجي',
          'A': 'رمادي', 'C': 'بني', 'S': 'فضي', 'D': 'ذهبي', 'T': 'شفاف', 'M': 'ملوّن', 'L': 'سماوي', 'Q': 'تركوازي', 'E': 'بيج'}
HEX = {'K': '#1b1b1b', 'W': '#ffffff', 'R': '#d2232a', 'B': '#1f5fc4', 'N': '#15264f', 'G': '#0b7a3b', 'Y': '#f2c81e', 'O': '#f07f1d', 'P': '#e88fb0',
       'V': '#6d3f97', 'A': '#8b9096', 'C': '#7a4b2a', 'S': '#c3c7cc', 'D': '#D1B22B', 'L': '#58b9e6', 'Q': '#22a7a0', 'E': '#d9c7a4'}
# طباعة الشعار حسب نوع الصنف
PRINT = {'penp': 'نطبع شعارك على جسم القلم أو المشبك.', 'penm': 'نحفر شعارك بالليزر على المعدن أو نطبعه بتقنية UV.',
         'note': 'نطبع شعارك على الغلاف أو نحفره حسب خامته.', 'vip': 'نضيف شعارك على العلبة ومحتوياتها.', 'key': 'نحفر شعارك بالليزر أو نطبعه على وجه الميدالية.',
         'flags': 'نجهّز العلم المناسب للسارية بشعارك أو بعلم الدولة.',
         'awards': 'نكتب على الدرع شعارك واسم المكرَّم ونص الإهداء. الكتابة في الصورة نموذج.'}
MADE = {'penp': 'بلاستيك', 'penm': 'معدن'}
SERVICE = {
    'فلكس مطبوع لكل المقاسات': 'لافتات فلكس مطبوعة بألوان كاملة للواجهات والطرق والفعاليات، بالمقاس الذي تحتاجه.',
    'فينيل لاصق للواجهات والسيارات': 'فينيل لاصق مطبوع ومقصوص لواجهات المحلات والزجاج والسيارات.',
    'فلكس عاكس': 'فلكس يعكس الضوء ليلاً، للوحات الطرق والمواقع التي تحتاج وضوحاً في العتمة.',
    'كانفاس مشدود على إطار': 'صورتك أو تصميمك مطبوع على قماش كانفاس ومشدود على إطار، جاهز للتعليق.',
    'طباعة UV على الخشب والأكريليك والمعدن': 'طباعة مباشرة بتقنية UV على الخشب والأكريليك والمعدن، بألوان كاملة.',
    'لوحات محلات وواجهات': 'لوحات للمحلات والمكاتب والشركات، من التصميم إلى التنفيذ.',
    'ستاندات عرض وبانرات': 'ستاندات وبانرات للمعارض والفعاليات ونقاط البيع.',
    'فيست عاكس بشعاركم': 'فيست عاكس لفرق العمل والسلامة، مطبوع بشعار مؤسستك.',
    'بترية مطرّزة': 'بترية بشعار مؤسستك مطرّزاً على القماش.',
}


# مطبوعات إسطنبول (marketstore.PAPER_IST): القسم، والوصف، والمواصفات
PAPER = {
    'فلاير إعلاني': (343, 'ورقة إعلانية بوجه أو وجهين للتوزيع في المعارض والمحلات ومع الطلبيات.', [('المقاسات', 'A5 وA4 أو مقاس خاص'), ('الطباعة', 'وجه واحد أو وجهان')]),
    'بطاقات دعوة': (367, 'بطاقات دعوة للافتتاحات والمؤتمرات وحفلات التكريم، بهوية مؤسستك.', [('المقاس', 'حسب التصميم'), ('الإضافات', 'ظرف مطبوع عند الطلب')]),
    'بوستر': (343, 'بوستر بألوان كاملة للإعلان عن منتج أو فعالية داخل المحل والمكتب والمعرض.', [('المقاسات', 'A3 وA2 وA1 أو مقاس خاص')]),
    'مغناطيس دعائي': (343, 'مغناطيس يحمل شعارك ورقمك، يبقى على الثلاجة أو اللوح المعدني.', [('الشكل', 'مستطيل أو مقصوص حسب التصميم')]),
    'تقويم حائط': (343, 'تقويم حائط لسنة 2027 بصورك وهوية مؤسستك، هدية تبقى أمام عميلك طوال السنة.', [('السنة', '2027'), ('التجليد', 'سلك مع علّاقة')]),
    'تقويم مكتبي': (343, 'تقويم مكتبي لسنة 2027 بقاعدة كرتونية، يحمل شعارك على مكتب عميلك طوال السنة.', [('السنة', '2027'), ('التجليد', 'سلك مع قاعدة')]),
}


# أكياس الكرتون (عمار 24 ك1 2026: «نزلها كخيارات، مقاساتها، مواصفاتها، أوزانها، البروز اللي عليها، إنه في إلها ساتانة… أكثر شي عم تنباع بليبيا»).
# كل خيار من طلبية حقيقية. المقاس: عرض × ارتفاع × عمق. (الخيار، رقم المختار من الأول، القيم)
BAG_FORM = [
    ('المقاس بالسنتيمتر', 1, ['25×16×8', '30×20×9', '24×30×10', '31×25×12', '35×25×8', '37×24×8', '37×24×10', '45×32×12', 'يتسع لورق A4', 'مقاس خاص']),
    ('الورق', 0, ['كرتون 250 غ', 'كرافت']),
    ('المسكة', 0, ['حبال ساتان', 'حبل عادي']),
    ('التشطيب', 0, ['بروز', 'ورنيش بقعي (سبوت UV)', 'بدون']),
    ('الفتحة الوسطية', 0, ['بدون فتحة', 'مع فتحة', 'فتحة مع شريطة ساتان']),
    ('الكمية', 1, ['500', '1,000', '2,000', '3,000', '5,000']),
]
BAG_DESC = 'أكياس كرتون لمحلات الأزياء والعطور والهدايا، بشعارك البارز وحبال الساتان، بالمقاس واللون الذي تختاره.'
BAG_SPECS = [('المقاس', 'عرض × ارتفاع × عمق'), ('اللون', 'أي لون حسب التصميم'), ('التلزيق', 'داخلي')]
BAG_PICS = [('cord', 'كيسان من الكرتون بحبل عادي بلون الهوية'), ('gold', 'كيس كرتون كحلي بحبال ساتان ذهبية، وكيس أصغر بحبل عادي'), ('kraft', 'كيس كرافت وكيس أبيض بمسكة مثبتة من الداخل')]
BAG_HTML = ('<h2>التصميم والطباعة</h2><p>أرسل شعارك وألوانك، ويجهّز فريقنا التصميم على مقاس الكيس. البروز يرفع الشعار عن سطح الكرتون، والورنيش البقعي يعطيه لمعة على خلفية مطفية. '
            'نطبع أيضاً نسخاً خاصة بالمواسم، مثل رمضان والأعياد.</p>')


def _path(name):
    return '/product/' + up.quote(re.sub(r'[^\w]+', '-', name).strip('-').lower()).lower() + '/'


def _seo(name, path, desc, img, crumbs):
    url = SITE + path
    tags = ['<meta content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1" name="robots"/>',
            f'<meta content="{desc}" name="description"/>', f'<link href="{url}" rel="canonical"/>',
            '<meta content="ar_AR" property="og:locale"/>', '<meta content="article" property="og:type"/>',
            f'<meta content="{name} | مطبعة مدارك" property="og:title"/>', f'<meta content="{desc}" property="og:description"/>',
            f'<meta content="{url}" property="og:url"/>', '<meta content="مطبعة مدارك - Madarek Matbaa" property="og:site_name"/>',
            '<meta content="summary_large_image" name="twitter:card"/>']
    if img:
        tags.append(f'<meta content="{SITE}{img}" property="og:image"/>')
    page = {'@type': 'WebPage', '@id': url, 'url': url, 'name': f'{name} | مطبعة مدارك', 'description': desc, 'inLanguage': 'ar',
            'isPartOf': {'@id': SITE + '/#website'}, 'breadcrumb': {'@id': url + '#breadcrumb'}}
    if img:
        page['primaryImageOfPage'] = {'@type': 'ImageObject', 'url': SITE + img, 'contentUrl': SITE + img, 'caption': name}
    trail = [{'@type': 'ListItem', 'position': i, 'name': n, 'item': SITE + p} for i, (n, p) in enumerate(crumbs, 1)]
    trail.append({'@type': 'ListItem', 'position': len(trail) + 1, 'name': name})
    ld = {'@context': 'https://schema.org', '@graph': [page, {'@type': 'BreadcrumbList', '@id': url + '#breadcrumb', 'itemListElement': trail}]}
    return {'title': f'{name} | مطبعة مدارك', 'tags': tags, 'ld': [json.dumps(ld, ensure_ascii=False)]}


def _product(pid, name, sku, imgs, cat, cats, desc, html, specs, extra):
    path = _path(name)
    crumbs = [('الرئيسية', '/')]
    c = cats.get(cat)
    if c:
        crumbs += [tuple(b) for b in c['breadcrumbs'] if b[1] != '/'] + [(c['name'], c['path'])]
    short = f'<p>{desc}</p>' + ('<ul class="md-specs">' + ''.join(f'<li><strong>{a}:</strong> {b}</li>' for a, b in specs) + '</ul>' if specs else '')
    meta = f'{name} من مطبعة مدارك. {desc} اطلب عرض سعر، ونرسل لك نموذج التصميم قبل التنفيذ.'
    p = dict(id=pid, name=name, slug=path.split('/')[2], path=path, sku=sku, type='simple',
             price=dict(price=None, regular=None, sale=None, min=None, max=None, on_sale=False),
             images=[{'src': i, 'alt': a, 'name': a} for i, a in imgs], cats=[cat] if c else [], short=short, description=html, attributes=[], variations=[],
             date='2026-12-24T00:00:00', menu_order=0, seo=_seo(name, path, meta, imgs[0][0] if imgs else '', crumbs), breadcrumbs=crumbs, related=[],
             prev_next=None, form=None, tabs=[{'id': 'description', 'title': 'الوصف', 'html': html}], site_only=True)
    p.update(extra)
    return p


# صفحات نزلت 24 ك1 وبعدها انضمّت ألوان الموديل بصفحة وحدة وأخدت اسمها: الاسم القديم ← رقم الصفحة هلق
MERGED = {
    'قلم بلاستيك أبيض بمشبك ملوّن SY-1021': '1021',
    'قلم بلاستيك SY-1027': '1021',
    'قلم معدن SY-1143': '1143',
    'قلم معدن SY-1144': '1143',
    'قلم معدن SY-1152': '1152',
    'قلم معدن SY-1155': '1152',
    'قلم معدن SY-1153': '1153',
    'قلم معدن SY-1154': '1153',
    'قلم معدن SY-1148': '1148',
    'قلم معدن SY-1149': '1148',
    'قلم معدن SY-1137': '1139',
    'قلم معدن SY-1157': '1141',
    'قلم بلاستيك ملوّن بمشبك أبيض SY-1020': '1020',
    'قلم بلاستيك أبيض برأس معدني وخط ملوّن SY-1021': '1021',
    'قلم بلاستيك أبيض بمشبك ملوّن SY-1022': '1022',
    'قلم بلاستيك أبيض بقبضة ملوّنة SY-1025': '1025',
    'قلم معدن SY-1138': '1138',
    'قلم معدن SY-1139': '1139',
    'قلم معدن SY-1140': '1141',
    'قلم معدن SY-1141': '1141',
    'قلم معدن SY-1142': '1142',
    'قلم معدن بغطاء أسود لامع SY-1143': '1143',
    'قلم معدن SY-1145': '1145',
    'قلم معدن SY-1146': '1139',
    'قلم معدن SY-1147': '1139',
    'قلم معدن أسود برأس ملوّن للشاشة SY-1148': '1148',
    'قلم معدن SY-1150': '1150',
    'قلم معدن SY-1151': '1151',
    'قلم معدن بجسم ذهبي SY-1152': '1152',
    'قلم معدن رفيع برأس للشاشة SY-1153': '1153',
    'دفتر SY-2018': '2018',
    'دفتر SY-2019': '2018',
    'دفتر SY-2020': '2020',
    'دفتر SY-2021': '2020',
    'دفتر SY-2022': '2022',
    'دفتر SY-2023': '2023',
    'دفتر SY-2024': '2024',
    'دفتر SY-2025': '2020',
    'علبة هدايا فنية SY-4060': '4060',
    'ميدالية SY-5032': '5032',
    'ميدالية SY-5033': '5033',
    'ميدالية SY-5034': '5034',
    'ميدالية SY-5035': '5035',
    'ميدالية SY-5036': '5034',
    'ميدالية SY-5037': '5037',
    'ميدالية SY-5038': '5038',
    'ميدالية SY-5039': '5039',
    'ميدالية SY-5040': '5032',
}


def moved(products):
    by = {p['name'].rsplit('-', 1)[-1]: p['path'] for p in products if p.get('site_only')}
    return {_path(a): by[n] for a, n in MERGED.items()}


def products(root, categories, listed):
    codes = json.load(open(os.path.join(root, 'data/codes_2027.json'), encoding='utf-8'))
    extra = json.load(open(os.path.join(root, 'data/market_extra.json'), encoding='utf-8'))
    cats = {c['id']: c for c in categories}
    models = {}
    for x in extra:
        o = codes[x['key']]
        if o.get('same') or marketstore.LIBYA_STOCK_SOON and o['c'] == ['LY']:
            continue
        models.setdefault(o['n'], []).append((x, o))
    out = []
    for n, items in models.items():
        x, o = items[0]
        u = o['u'] or o['s']
        base = o['name']
        code = marketstore.product_codes(x['old'])['codes'][0]
        name = f'{base} {code}'
        colours = [(i[1].get('col') or '', i[0]['img']) for i in items] if len(items) > 1 else []
        named = [COLOUR[c[0]] for c, _ in colours if c and c[0] in COLOUR]
        imgs = [(i[0]['img'], ' — '.join(x for x in (base, COLOUR.get((i[1].get('col') or ' ')[0], '')) if x)) for i in items]
        desc = f'{base} بشعار مؤسستك، من مخزن دمشق مباشرة.'
        specs = ([('الخامة', MADE[u])] if u in MADE else []) + ([('الألوان', '، '.join(named))] if named else [])
        html = (f'<h2>الطباعة والتخصيص</h2><p>{PRINT.get(u, "نضيف شعارك بالطريقة الأنسب للخامة.")} نرسل لك نموذج التصميم، ونبدأ التنفيذ بعد موافقتك.</p>')
        out.append(_product(900000 + int(n), name, x['old'], imgs, CAT.get(u), cats, desc, html, specs,
                            {'colours': [{'l': c, 'n': COLOUR.get(c[:1], c), 'x': HEX.get(c[:1], '#ccc'), 'i': i} for i, (c, _) in enumerate(colours)], 'kind': u}))
    for i, (sec, title, centre) in enumerate(marketstore.SERVICES):
        if sec == 'food':   # «مطاعم ومقاهي» قريباً
            continue
        html = ('<h2>كيف نبدأ؟</h2><p>أرسل المقاس والكمية ومكان التركيب أو التسليم، وصورة أو تصميماً إن وجد. نجهّز لك التصميم وعرض السعر، ونبدأ بعد موافقتك.</p>')
        out.append(_product(910000 + i, title, '', marketstore.service_pics(title), CAT.get(sec), cats, SERVICE[title], html, [], {'colours': [], 'kind': sec, 'service': centre, 'sec': sec}))
    for n, title, img in marketstore.PAPER_IST:
        cat, desc, specs = PAPER[title]
        html = ('<h2>الطباعة والتخصيص</h2><p>نطبعه في إسطنبول بالأوفست، بتصميمك أو بتصميم يجهّزه فريقنا. نرسل لك نموذجاً، ونبدأ التنفيذ بعد موافقتك.</p>'
                '<h2>ملف الطباعة</h2><p>ملف PDF أو AI بألوان CMYK ودقة 300 نقطة في البوصة، مع نزف 3 مم من كل جهة.</p>')
        out.append(_product(920000 + int(n), title, f'TR-{n}', [(f'/media/2027/01/paper-{img}.jpg', title)], cat, cats, desc, html, specs,
                            {'colours': [], 'kind': 'paper', 'ist': True}))
    n, title, img = marketstore.BAG
    bag = _product(920000 + int(n), title, f'TR-{n}', [(img, 'كيسان من الكرتون بحبال ساتان وشعار بارز')] + [(f'/media/2027/01/bag-{x}.jpg', a) for x, a in BAG_PICS], 328, cats, BAG_DESC, BAG_HTML,
                   BAG_SPECS, {'colours': [], 'kind': 'paper', 'ist': True})
    form = [dict(label=k, name=k, options=[(o, o) for o in v], default=v[i]) for k, i, v in BAG_FORM]
    var = lambda x='', **kw: dict(attrs={k: kw.get(k, '') for k, _, _ in BAG_FORM}, price=None, sku='', desc='', image=x)
    bag.update(type='variable', form=form, related=[p['path'] for p in listed if p['sku'] in ('MD-PR-0015', 'KCN')],
               variations=[var('/media/2027/01/bag-kraft.jpg', الورق='كرافت'), var('/media/2027/01/bag-cord.jpg', المسكة='حبل عادي'), var()])
    out.append(bag)
    page = {p['sku']: p['path'] for p in listed}
    taken = {x for o in codes.values() for x in (o['n'], o.get('sy'))}
    for n, title, img, desc, parts in marketstore.OFFERS_SY:
        if n in taken:
            raise SystemExit(f'offer code already used in codes_2027.json: {n}')
        rows = ''.join(f'<li><a href="{page[k]}">{t}</a></li>' for k, t in parts)
        html = (f'<h2>محتويات الطقم</h2><ul>{rows}</ul>'
                '<h2>الطباعة والتخصيص</h2><p>نضيف شعارك على كل قطعة بالطريقة الأنسب لخامتها. نرسل لك نموذج التصميم، ونبدأ التنفيذ بعد موافقتك.</p>')
        out.append(_product(930000 + int(n), title, f'SY-{n}', [(f'/media/2027/01/offer-{img}.jpg', title)], 380, cats, desc, html, [],
                            {'colours': [], 'kind': 'offers', 'offer_sy': True}))
    same = {}
    for p in out:
        same.setdefault(p['kind'], []).append(p['path'])
    for p in out:
        row = same[p['kind']]
        i = row.index(p['path'])
        p['related'] = (p['related'] + row[i + 1:] + row[:i])[:8]   # الأكياس بتبلّش بأخواتها
    return out
