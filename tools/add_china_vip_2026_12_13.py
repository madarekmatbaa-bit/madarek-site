#!/usr/bin/env python3
"""The «special collection 2027» models from the China stock (Ammar, 13 Dec 2026).

«وارفع الصور على الموقع… صور دفاتر تكون بدون قلم، الأقلام قسم والدفاتر قسم… وقيم عدد الصفحات ما ضروري تحطها ضمن المواصفات».

Sixteen new models with the catalogue codes (MDV-…) and the catalogue's own cards: notebooks without pens, pens and
notebooks each in its own category. No prices anywhere (the site carries none) and no page counts.
The cards and texts come from the catalogue thread's package (vip-catalog/v3/web: site/*.jpg, products.json).
MDV codes do not start with «MD-», so the portal feed lists them with sync = false and the portal leaves its
stock items (MDST…) alone.

Held back: MDV-P01 (the pen's gold ring reads «الجمهورية العربية السورية» in the picture; waiting for Ammar).

    python3 tools/add_china_vip_2026_12_13.py [PACKAGE_DIR]
"""
import json
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import add_gift_boxes_2026_11_07 as gb  # noqa: E402  slug_path, TAB
import add_products_2026_10_31 as ap  # noqa: E402  seo_for, base_entry, ORDER_STEPS, SHIP …

ROOT = ap.ROOT
SITE = ap.SITE
UP = '/wp-content/uploads/2026/12/'
MEDIA = os.path.join(ROOT, 'media') + UP
PACK = sys.argv[1] if len(sys.argv) > 1 else '/mnt/project-files/vip-catalog/v3/web'
HOLD = {'MDV-P01'}
PID0 = 39060
HOME = ['الرئيسية', '/']
PROMO = ['الهدايا الدعائية', '/product-category/promotional-ar/']
PENS = ['الأقلام', '/product-category/promotional-ar/pens/']
ELEC = ['إلكترونيات دعائية', '/product-category/promotional-ar/electronics/']
# the catalogue's category (last name) -> category ids (leaf first) and breadcrumbs
CATS = {
    'دفاتر وأجندات': ([296], [HOME, ['دفاتر وأجندات', '/product-category/notebooks/']]),
    'أطقم الهدايا': ([332, 77], [HOME, PROMO, ['أطقم الهدايا', '/product-category/promotional-ar/gift-sets/']]),
    'أقلام معدنية': ([224, 329, 77], [HOME, PROMO, PENS, ['أقلام معدنية', '/product-category/promotional-ar/pens/metal-kalem/']]),
    'أقلام رصاص وتمييز': ([350, 329, 77], [HOME, PROMO, PENS, ['أقلام رصاص وتمييز', '/product-category/promotional-ar/pens/pencils-highlighters/']]),
    'شواحن وكابلات': ([352, 330, 77], [HOME, PROMO, ELEC, ['شواحن وكابلات', '/product-category/promotional-ar/electronics/chargers-cables/']]),
    'ذاكرة USB': ([308, 330, 77], [HOME, PROMO, ELEC, ['ذاكرة USB', '/product-category/promotional-ar/electronics/fla/']]),
    'إكسسوارات الهواتف': ([335, 77], [HOME, PROMO, ['إكسسوارات الهواتف', '/product-category/promotional-ar/phone-accessories/']]),
}
LOGO = 'نضع شعاركم على المنتج بالحفر بالليزر أو بالطباعة حسب الخامة، ونرسل نموذج التصميم للموافقة قبل التنفيذ.'
USES = {
    'N': 'لهدايا الشركات والمؤسسات والجهات الرسمية، وللمؤتمرات والاجتماعات.',
    'G': 'لهدايا كبار الضيوف والوفود، ولتكريم الموظفين والشركاء.',
    'P': 'لهدايا الشركات والمؤتمرات والمعارض.',
    'E': 'لهدايا الشركات والمعارض والحملات الدعائية.',
}


def colours(items):
    out = []
    for it in items:
        for c in it['option'].replace(' · ', '،').split('،'):
            c = c.strip()
            if c and c not in ('جاف', 'سائل') and c not in out:
                out.append(c)
    return out


def picture(src, name):
    os.makedirs(MEDIA, exist_ok=True)
    shutil.copyfile(os.path.join(PACK, src), MEDIA + name)
    ap.SIZES[SITE + UP + name] = 900
    return SITE + UP + name


def entry(i, m):
    code, name = m['code'], m['titleAr']
    ap.DATE = f'2026-12-13T08:{40 - i:02d}:00'      # the catalogue's order: notebooks, sets, pens, electronics
    cats, crumbs = CATS[m['category'][-1]]
    path = gb.slug_path(name, code)
    imgs = [picture(s, os.path.basename(s).lower()) for s in m['images']]
    e = ap.base_entry(PID0 + i, code, name, path, cats, crumbs, imgs, name)
    e['date'] = ap.DATE
    e['price'] = {'price': None, 'regular': None, 'sale': None, 'min': None, 'max': None, 'on_sale': False}
    what = m['summaryAr']
    cols = colours(m['items'])
    inks = [it['option'].split(' · ')[0] for it in m['items'] if it['option'].split(' · ')[0] in ('جاف', 'سائل')]
    rows = []
    if cols:
        rows.append(('الألوان', '، '.join(cols)))
    if inks:
        rows.append(('نوع الحبر', '، '.join(inks)))
    rows += [('الشعار', 'حفر بالليزر أو طباعة حسب الخامة'), ('المجموعة', 'المجموعة الخاصة 2027')]
    e['short'] = f'<p>{what}</p>\n<p>{LOGO} اطلب عرض سعر عبر واتساب.</p>'
    col_line = f'<p>الألوان المتوفرة: {"، ".join(cols)}.</p>\n' if len(cols) > 1 else ''
    desc = (f'<p><strong>{name}</strong> من <a href="/">مطبعة مدارك</a>، من المجموعة الخاصة 2027، {USES[code[4]]}</p>\n'
            f'<figure class="md-fig"><img src="{imgs[0]}" alt="{ap.esc(name)}" width="300" height="300" loading="lazy"></figure>\n'
            f'<h2>مواصفات {name}</h2>\n<p>{what}</p>\n{col_line}'
            f'<h2>الشعار والتخصيص</h2>\n<p>{LOGO}</p>\n'
            f'<h2>كيف تطلب {name}؟</h2>\n' + ap.ORDER_STEPS.format(code=code) + '\n' + ap.SHIP)
    e['description'] = desc
    e['tabs'] = [{'id': 'tab-description', 'title': 'الوصف', 'cls': gb.TAB + 'description', 'html': desc},
                 {'id': 'tab-additional_information', 'title': 'معلومات إضافية', 'cls': gb.TAB + 'additional_information',
                  'html': ap.attr_table(rows)}]
    md = f'{name} من مطبعة مدارك بشعاركم: {what.split(".")[0].split("،")[0]}. اطلب عرض سعر عبر واتساب.'
    e['seo'] = ap.seo_for(name, path, md, imgs[0], crumbs, sku=code)
    return e


def main():
    models = [m for m in json.load(open(os.path.join(PACK, 'products.json'), encoding='utf-8'))['site'] if m['code'] not in HOLD]
    path = os.path.join(ROOT, 'content/catalog.json')
    cat = json.load(open(path, encoding='utf-8'))
    by = {p['sku']: p for p in cat['products']}
    d = json.loads(by['MD-TR-1-0951']['seo']['ld'][0])
    ap.WEBSITE = next(n for n in d['@graph'] if n['@type'] == 'WebSite')
    ap.ORG = next(n for n in d['@graph'] if n['@type'] == 'Organization')
    new = [entry(i, m) for i, m in enumerate(models)]
    skus = {e['sku'] for e in new}
    cat['products'] = [p for p in cat['products'] if p['sku'] not in skus] + new
    for c in cat['categories']:
        c['count'] = sum(1 for p in cat['products'] if c['id'] in p['cats'])
    json.dump(cat, open(path, 'w', encoding='utf-8'), ensure_ascii=False)
    print(f'{len(new)} products written:', ', '.join(e['sku'] for e in new))


if __name__ == '__main__':
    sys.exit(main())
