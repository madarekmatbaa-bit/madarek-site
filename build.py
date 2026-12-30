#!/usr/bin/env python3
"""Build the static madarekmatbaa.com into dist/.

    python3 build.py            # full build
    python3 build.py --no-media # skip copying /media (faster while editing)

Inputs: content/catalog.json, content/pages-raw.json, content/nav.json (from tools/snapshot.py),
data/order_menu.json (default product order), data/base/*.xml (dates of the last change, for the sitemaps).
Same addresses and SEO heads the site has had from the start.
"""
import hashlib
import html as H
import json
import os
import re
import shutil
import sys
import urllib.parse as up
from datetime import datetime, timezone

from bs4 import BeautifulSoup
from jinja2 import Environment, FileSystemLoader, select_autoescape
from markupsafe import Markup

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, 'dist')
CACHE = os.path.join(ROOT, 'cache')
MEDIA = ROOT  # the picture addresses start with /media/, and so do the files here
SITE = 'https://www.madarekmatbaa.com'
PER_PAGE = 12
# رقم واحد بالأماكن العامة: المبيعات وخدمة العملاء (عمار 23 ك1 2026: «الأماكن عامة خلاص احفظ بس رقم البوكيمون، رقم المبيعات»).
# السلة لسا على رقم كل سوق (store.js) لحد ما يقرر عمار إذا الرقم الواحد لكل الموقع.
WA_SALES, PHONE_SALES = '905074886377', '+90 507 488 63 77'
OLD_NUMBERS = [('905510059096', '+90 551 005 90 96'), ('963980243748', '+963 980 243 748'), ('905071146377', '+90 507 114 63 77'), ('905516498048', '+90 551 649 80 48')]


# رقم واحد لكل معلومة بكل الموقع (خطة عمار 24 ك1 2026: «اعتمد الخطة كلها»): أكثر من 400 منتج، وأربعة مراكز تنفيذ (تركيا وسوريا وليبيا والصين)
FACTS = [('>+600<', '>+400<'), ('أكثر من 600', 'أكثر من 400'), ('أكثر من 200 منتج', 'أكثر من 400 منتج'), ('شبكة تنفيذ في ثلاث دول', 'شبكة تنفيذ في أربع دول'),
         ('شبكة تنفيذ وفروع في ثلاث دول', 'شبكة تنفيذ في أربع دول'), ('<small>مكتب مبيعات</small><h3>ليبيا</h3>', '<small>مركز وفرع</small><h3>ليبيا</h3>'),
         ('<b>3</b><span>مراكز تنفيذ', '<b>4</b><span>مراكز تنفيذ'), ('المكتب ومركز الإنتاج', 'مركز الإنتاج في دوما'),
         ('عميل مؤسسي', 'جهة تعاملت معنا')]


def one_number(raw):
    for _wa, _ph in OLD_NUMBERS:
        raw = raw.replace('wa.me/' + _wa, 'wa.me/' + WA_SALES).replace('phone=' + _wa, 'phone=' + WA_SALES).replace(_ph, PHONE_SALES).replace('+' + _wa, '+' + WA_SALES)
    for _old, _new in FACTS:
        raw = raw.replace(_old, _new)
    return raw
NO_MEDIA = '--no-media' in sys.argv

sys.path.insert(0, os.path.join(ROOT, 'lib'))
import images  # noqa: E402
import i18n  # noqa: E402
import ranking  # noqa: E402
import localpages  # noqa: E402
import marketstore  # noqa: E402
import stock  # noqa: E402
import homepage  # noqa: E402
import globalpage  # noqa: E402
import answers  # noqa: E402
import background  # noqa: E402
import catalogs  # noqa: E402
import desksets  # noqa: E402
import hidden  # noqa: E402
import newcodes  # noqa: E402
import pdpcopy  # noqa: E402
import shorttext  # noqa: E402

images.setup(MEDIA, CACHE)
background.setup(ROOT)


def J(path):
    return json.load(open(os.path.join(ROOT, path), encoding='utf-8'))


def names_fixed(t):
    """أغلاط بأسماء المنتجات: كلمة مكررة، وقياس دفتر مكتوب سم وهو مم."""
    return t.replace('شاحن لاسلكي شحن لاسلكي', 'شاحن لاسلكي').replace('144×212 سم', '144×212 مم').replace('142×210 سم', '142×210 مم')


catalog = json.loads(names_fixed(background.apply(one_number(open(os.path.join(ROOT, 'content/catalog.json'), encoding='utf-8').read()))))
# Ilpen models taken off (Ammar, 23 Dec 2026: he marked the photo list, «هدول بس يلي بدي ياهن من ايلبان», then «وقهم من الموقع»).
# The products stay in content/catalog.json: a code removed from data/products_off.json is back on the site.
OFF_CODES = set(J('data/products_off.json')['codes'])
off_products = [p for p in catalog['products'] if p.get('sku') in OFF_CODES]
catalog['products'] = [p for p in catalog['products'] if p.get('sku') not in OFF_CODES]
if len(off_products) != len(OFF_CODES):
    raise SystemExit(f'products_off.json: {len(OFF_CODES)} codes, {len(off_products)} found in the catalogue')
_off_pics = {os.path.basename(i['src']) for p in off_products for i in p['images']}
for _c in catalog['categories']:
    # a category whose cover (or share picture) was a product taken off shows one of its products that stay
    _seen = set(re.findall(r'[^/\\"\s]+\.(?:jpg|png|webp)', json.dumps([_c.get('image'), _c.get('seo')]))) & _off_pics
    _p = next((p for p in catalog['products'] if _seen and _c['id'] in p['cats'] and p['images']), None)
    if _p:
        _new = _p['images'][0]
        if os.path.basename(_c.get('image') or '') in _seen:
            _c['image'], _c['image_alt'] = _new['src'], _new['alt']
        _seo = json.dumps(_c['seo'])
        for _f in _seen:
            _seo = _seo.replace(_f, os.path.basename(_new['src']))
        _c['seo'] = json.loads(_seo)
SOURCE_FIX = [
    # the return policy page still had a placeholder text and a mail without a link (seen 31 Oct 2026);
    # main number and mail from the brand kit
    ('<li>📱 أو عبر واتساب: [رقمك هنا]</li>',
     '<li>📱 أو عبر واتساب: <a href="https://wa.me/905074886377" dir="ltr">+90 507 488 63 77</a></li>'),
    ('<a>support@madarekmatbaa.com</a>', '<a href="mailto:info@madarekmatbaa.com" dir="ltr">info@madarekmatbaa.com</a>'),
]
_raw = open(os.path.join(ROOT, 'content/pages-raw.json'), encoding='utf-8').read()
for _a, _b in SOURCE_FIX:
    _raw = _raw.replace(json.dumps(_a, ensure_ascii=False)[1:-1], json.dumps(_b, ensure_ascii=False)[1:-1])
pages_raw = json.loads(background.apply(one_number(_raw)))
_short = set()
catalog, pages_raw = shorttext.apply(catalog, _short), shorttext.apply(pages_raw, _short)
shorttext.check(_short)
nav = J('content/nav.json')
order = {pid: i for i, pid in enumerate(J('data/order_menu.json'))}
icons = J('assets/icons.json')

SOCIAL = [
    {'icon': 'facebook', 'label': 'فيسبوك', 'url': 'https://www.facebook.com/madarek.matbaa'},
    {'icon': 'x', 'label': 'إكس', 'url': 'https://twitter.com/MadarekMatbaa'},
    {'icon': 'instagram', 'label': 'إنستغرام', 'url': 'https://www.instagram.com/madarek.matbaa/'},
    {'icon': 'youtube', 'label': 'يوتيوب', 'url': 'https://www.youtube.com/@madarekmatbaa'},
    {'icon': 'pinterest', 'label': 'بنترست', 'url': 'https://tr.pinterest.com/madarekmatbaa/'},
    {'icon': 'linkedin', 'label': 'لينكدإن', 'url': 'https://www.linkedin.com/in/madarekmatbaa/'},
    {'icon': 'whatsapp', 'label': 'واتساب', 'url': 'https://wa.me/' + WA_SALES},
    {'icon': 'tiktok', 'label': 'تيك توك', 'url': 'https://www.tiktok.com/@madarek.matbaa'},
]

# ---------------------------------------------------------------- helpers
ABS = re.compile(r'https?://(?:www\.)?madarekmatbaa\.com(?=[/"\'\s<)]|$)')


def relink(html):
    """Make links inside page bodies root-relative so the preview host works too.
    (SEO tags and JSON-LD keep the absolute production URLs.)"""
    if not html:
        return html
    out, pos = [], 0
    for m in re.finditer(r'<script[^>]*type=["\']application/ld\+json["\'][^>]*>.*?</script>', html, re.S):
        out.append(ABS.sub('', html[pos:m.start()]))
        out.append(m.group(0))
        pos = m.end()
    out.append(ABS.sub('', html[pos:]))
    s = ''.join(out)
    for old, new in LINK_FIX:
        s = s.replace(f'href="{old}', f'href="{new}')
    # a link to a product or a category that was taken off opens the category it belonged to
    s = re.sub(r'href="(/[^"?#]+)"', lambda m: f'href="{_off_dec.get(up.unquote(m.group(1)), m.group(1))}"', s)
    return s.replace('href=""', 'href="/"')


# old category paths still written inside descriptions
LINK_FIX = [('/product-category/offset-ar/notebooks/', '/product-category/notebooks/'),
            ('/product-category/offset-ar/stationery/', '/product-category/stationery/')]


# Prices are off the public pages (Ammar 9 Dec 2026: «شيل الأسعار من الموقع», chose «الموقع كله»): the customer asks for a
# quote and sales takes the price from the portal. The portal feed and the ad catalogue feeds keep their numbers.
SHOW_PRICES = False

# Libya catalogue 2027 is off the site for now (Ammar 12 Dec 2026: hidden until he has looked at it, then it is
# published again). True brings back the section, the download button, the PDF and the photos. See lib/hidden.py.
SHOW_LIBYA_CATALOGUE = False


def money(x):
    return ('<span class="amount"><bdi><span class="cur">$</span>'
            f'{x:,.2f}</bdi></span>')


def price_html(pr, variable):
    if not SHOW_PRICES:
        return ''
    if pr.get('price') is None and pr.get('min') is None:
        return ''
    if variable and pr.get('min') is not None and pr.get('max') is not None and pr['min'] != pr['max']:
        return (f'{money(pr["min"])} <span aria-hidden="true">–</span> {money(pr["max"])}'
                f'<span class="screen-reader-text">نطاق السعر: من ${pr["min"]:,.2f} إلى ${pr["max"]:,.2f}</span>')
    if pr.get('on_sale') and pr.get('regular') and pr.get('price') and pr['regular'] > pr['price']:
        return f'<del aria-hidden="true">{money(pr["regular"])}</del> <ins>{money(pr["price"])}</ins>'
    v = pr.get('price') if pr.get('price') is not None else pr.get('min')
    return money(v)


def money_short(x):
    """$684 / $7.19 / $11,580 (Poppins renders the digits)."""
    s = f'{x:,.0f}' if abs(x - round(x)) < 0.005 else f'{x:,.2f}'
    return f'<bdi>${s}</bdi>'


def price_short(p):
    if not SHOW_PRICES:
        return ''
    pr = p['price']
    if p['type'] == 'variable' and pr.get('min') is not None and pr.get('max') is not None and pr['min'] != pr['max']:
        return f'<span class="m-from">من</span> {money_short(pr["min"])}'
    if pr.get('on_sale') and pr.get('regular') and pr.get('price') is not None and pr['regular'] > pr['price']:
        return f'{money_short(pr["price"])} <del>{money_short(pr["regular"])}</del>'
    v = pr.get('price') if pr.get('price') is not None else pr.get('min')
    return money_short(v) if v is not None else ''


def price_big(p):
    if not SHOW_PRICES:
        return ''
    pr = p['price']
    if p['type'] == 'variable' and pr.get('min') is not None and pr.get('max') is not None and pr['min'] != pr['max']:
        return f'<span class="m-from">يبدأ من</span> <b>{money_short(pr["min"])}</b>'
    if pr.get('on_sale') and pr.get('regular') and pr.get('price') is not None and pr['regular'] > pr['price']:
        return f'<b>{money_short(pr["price"])}</b> <del>{money_short(pr["regular"])}</del>'
    v = pr.get('price') if pr.get('price') is not None else pr.get('min')
    return f'<b>{money_short(v)}</b>' if v is not None else ''


def ar_count(n, one='منتج واحد', two='منتجان', few='منتجات', many='منتجاً', other='منتج'):
    """Arabic plural for product counts (0, 1, 2, 3-10, 11-99, 100+)."""
    if n == 0:
        return 'لا منتجات'
    if n == 1:
        return one
    if n == 2:
        return two
    m = n % 100
    if 3 <= m <= 10:
        return f'{n} {few}'
    if 11 <= m <= 99:
        return f'{n} {many}'
    return f'{n} {other}'


def low_price(p):
    pr = p['price']
    return pr['min'] if p['type'] == 'variable' and pr.get('min') is not None else pr.get('price')


def file_for(path):
    """URL path (percent-encoded, trailing slash) -> dist file."""
    rel = up.unquote(path).strip('/')
    return os.path.join(OUT, rel, 'index.html') if rel else os.path.join(OUT, 'index.html')


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)


def plural_results(n):
    m = n % 100
    return 'نتائج' if 3 <= m <= 10 else 'نتيجة'


def count_text(total, page, per=PER_PAGE):
    shown = min(page * per, total) - (page - 1) * per
    if total <= per:
        return ar_count(total)
    if page == 1:
        return f'عرض {shown} من {ar_count(total)}'
    a = (page - 1) * per + 1
    return f'عرض {a}-{a + shown - 1} من {ar_count(total)}'


def seo_paged(seo, base_path, page, pages):
    """Heads for /page/N/: same title/description, canonical to itself, prev/next."""
    tags = []
    for t in seo['tags']:
        if re.search(r'rel="(canonical|prev|next)"', t):
            continue
        tags.append(t)
    url = SITE + base_path + (f'page/{page}/' if page > 1 else '')
    tags.append(f'<link href="{url}" rel="canonical"/>')
    if page > 1:
        prev = SITE + base_path + (f'page/{page - 1}/' if page > 2 else '')
        tags.append(f'<link href="{prev}" rel="prev"/>')
    if page < pages:
        tags.append(f'<link href="{SITE}{base_path}page/{page + 1}/" rel="next"/>')
    return {'title': seo['title'], 'tags': tags, 'ld': seo['ld'] if page == 1 else []}


# ---------------------------------------------------------------- assets
def strip_js_notes(js):
    """Working notes stay in the source and are not sent to visitors: // comments that fill a line, and /* */ blocks that
    stand on their own lines. A comment after code on the same line stays, since cutting those safely needs a parser.
    (The CSS is minified, so its notes never shipped; the scripts did, with who asked for what and when.)
    It works line by line, so it stops the build on a template literal (a line inside one could start like a comment),
    and it keeps /*! blocks, the form licence notices take."""
    if '`' in js:
        raise SystemExit('strip_js_notes: a template literal in a shipped script; teach the stripper to skip it first')
    js = re.sub(r'^[ \t]*/\*(?!!)(?:(?!\*/).)*\*/[ \t]*\n', '', js, flags=re.S | re.M)
    return re.sub(r'^[ \t]*//[^\n]*\n', '', js, flags=re.M)


def build_assets():
    css_order = ['base.css', 'content.css', 'm.css', 'home.css', 'i18n.css', 'dark.css', 'y2027.css', 'store.css']
    css = '\n'.join(open(os.path.join(ROOT, 'assets/css', f), encoding='utf-8').read() for f in css_order)
    css = minify_css(css)
    js = '\n'.join(open(os.path.join(ROOT, 'assets/js', f), encoding='utf-8').read() for f in ('site.js', 'store.js'))
    assert '/*CART_Q*/{}' in js
    assert '/*CAT27*/{}' in js
    js = js.replace('/*CAT27*/{}', json.dumps(catalogs.BY_MARKET, separators=(',', ':')))
    js = js.replace('/*CART_Q*/{}', json.dumps(cart_qty(), separators=(',', ':')))
    if marketstore.LIBYA_STOCK_SOON:
        assert '/*LY_SOON*/false' in js
        js = js.replace('/*LY_SOON*/false', 'true')
    js = strip_js_notes(js)
    names = {}
    for name, body in (('site.css', css), ('site.js', js)):
        h = hashlib.sha1(body.encode()).hexdigest()[:10]
        stem, ext = name.rsplit('.', 1)
        out = f'{stem}.{h}.{ext}'
        write(os.path.join(OUT, 'assets', out), body)
        names[name] = '/assets/' + out
    shutil.copytree(os.path.join(ROOT, 'assets/fonts'), os.path.join(OUT, 'assets/fonts'), dirs_exist_ok=True)
    shutil.copytree(os.path.join(ROOT, 'assets/brand'), os.path.join(OUT, 'assets/brand'), dirs_exist_ok=True)
    return names


def minify_css(css):
    css = re.sub(r'/\*.*?\*/', '', css, flags=re.S)
    css = re.sub(r'\s+', ' ', css)
    css = re.sub(r'\s*([{};,>])\s*', r'\1', css)
    css = re.sub(r';}', '}', css)
    return css.strip()


# ---------------------------------------------------------------- catalog model
desksets.apply(catalog)
# صفحة لكل صنف مخزن وخدمة (lib/stock.py)
catalog['products'] += stock.products(ROOT, catalog['categories'], catalog['products'])
cats = {c['id']: c for c in catalog['categories']}
kids = {}
for c in catalog['categories']:
    kids.setdefault(c['parent'], []).append(c['id'])


def descendants(cid):
    out = {cid}
    for k in kids.get(cid, []):
        out |= descendants(k)
    return out


# listings show what is most likely to sell first, kinds mixed (Ammar, 30 Oct 2026; lib/ranking.py,
# data/sales_rank.json); data/order_menu.json only breaks ties inside a kind
products = ranking.order(sorted(catalog['products'], key=lambda p: order.get(p['id'], 10 ** 6)), catalog['categories'])
# الأكواد القديمة بالأسماء والأوصاف وSEO بتصير أكواد 2027 (lib/newcodes.py). ملف البوابة بيضل على القديم
newcodes.setup(catalog['products'] + off_products)
for _p in catalog['products']:
    _p.update(newcodes.product(_p))
    pdpcopy.apply(_p, marketstore.bare)
for _c in catalog['categories']:
    _c.update(newcodes.category(_c))
pages_raw = newcodes.swap(pages_raw)
# الملف التعريفي 2027 بصفحة «من نحن»، تحت كلمة المدير التنفيذي
_about = json.dumps(pages_raw, ensure_ascii=False)
_sig = 'عمار بويضاني — المدير التنفيذي</p>'
assert _about.count(_sig) == 1
pages_raw = json.loads(_about.replace(_sig, _sig + json.dumps(f'<p style="margin-top:18px"><a class="m-btn m-btn-line" href="{catalogs.PROFILE}" target="_blank" rel="noopener">الملف التعريفي 2027 (PDF)</a></p>', ensure_ascii=False)[1:-1]))
by_path = {p['path']: p for p in products}
cat_by_path = {c['path']: c for c in catalog['categories']}
cat_products = {}
for c in catalog['categories']:
    ds = descendants(c['id'])
    # pinned products (data/sales_rank.json) open each category page together, in their order
    cat_products[c['id']] = ranking.pin_block([p for p in products if set(p['cats']) & ds])
cat_count = {cid: len(v) for cid, v in cat_products.items()}



def catlinks(p):
    return [{'name': cats[c]['name'], 'path': cats[c]['path']} for c in p['cats'] if c in cats]


def primary_cat(p):
    # deepest category the product sits in
    best = None
    for c in p['cats']:
        if c not in cats:
            continue
        depth = 0
        x = cats[c]
        while x['parent']:
            depth += 1
            x = cats[x['parent']]
        if best is None or depth > best[0]:
            best = (depth, c)
    return best[1] if best else None


def live_cat_path(p):
    """The deepest category of a product that still has products in it (where a product taken off is sent)."""
    c = primary_cat(p)
    while c and not cat_count.get(c, 0):
        c = cats[c]['parent']
    return cats[c]['path'] if c else '/shop/'


off_to = {p['path']: live_cat_path(p) for p in off_products}
# categories left with no product: their address goes to the parent
for _c in catalog['categories']:
    if not cat_count.get(_c['id'], 0) and any(_c['id'] in p['cats'] for p in off_products):
        _up = _c['parent']
        while _up and not cat_count.get(_up, 0):
            _up = cats[_up]['parent']
        off_to[_c['path']] = cats[_up]['path'] if _up else '/shop/'
off_to.update(stock.moved(products))
_off_dec = {up.unquote(k): v for k, v in off_to.items()}


def drop_off_nav(items):
    """The menus without the categories that were left empty."""
    return [dict(i, children=drop_off_nav(i.get('children', []))) for i in items if i['path'] not in off_to]


nav['cat_nav'] = drop_off_nav(nav['cat_nav'])


# الأقسام التمانية المتفق عليها (عمار 23 ك1 2026: «ترتب أصنافها على الأصناف اللي نحنا اتفقناها») بكل مكان برّا المتجر: القائمة، الموبايل، التذييل،
# مربعات الرئيسية، وشريط صفحات الأقسام. الأسماء والترتيب من marketstore.SECS وSUBS. كل بند رابطه صفحة القسم (SEO)، والكبسة بالموقع العربي
# بتفتح المتجر على هالقسم (store.js، data-sec). «لوحات» و«مطاعم» ما إلهم صفحة قسم: بالعربي بس (ar_only).
SEC_NOTE = {k: d for k, _, d in marketstore.SECS}


def nav_label(it):
    return it.get('label') or cat_by_path[it['path']]['name']


def nav_products(it):
    ids = set()
    c = cat_by_path.get(it['path'])
    if c:
        ids |= {p['id'] for p in cat_products.get(c['id'], [])}
    for k in it.get('children', []):
        ids |= nav_products(k)
    return ids


for _it in nav['cat_nav']:
    # صفحة القسم فيها كل يلي بأقسامه الفرعية (الدفاتر وأطقم المكاتب وعلب الهدايا أبوهم بالكتالوج غير الهدايا الدعائية)،
    # حتى عدد «الكل» يطابق عدد القسم بالشريط فوقه
    _c, _ids = cat_by_path.get(_it['path']), nav_products(_it)
    if _c and len(_ids) > cat_count.get(_c['id'], 0):
        cat_products[_c['id']] = ranking.pin_block([p for p in products if p['id'] in _ids])
        cat_count[_c['id']] = len(_ids)
# قسم الورقيات بيبلّش بالأكياس وبعدها المطبوعات، والصناديق بآخره (عمار 24 ك1 2026: «خلي المطبوعات الورقية والأكياس ظاهرة بالأول»)
_paper = lambda p: 2 if re.match('صندوق|علبة|حقيبة', p['name']) else 0 if re.match('أكياس|الأكياس', p['name']) else 1
for _cid in (75, 328):
    cat_products[_cid].sort(key=_paper)


def name_nav(items):
    # القوائم بالقالب بتقرا الاسم من هون
    for it in items:
        it['name'] = nav_label(it)
        name_nav(it.get('children', []))


name_nav(nav['cat_nav'])
for _it in nav['cat_nav']:
    _it.update(mkts=marketstore.SEC_MARKETS.get(_it.get('sec')), soon=_it.get('sec') in marketstore.SOON_SECS)
    if _it['soon']:   # بلا أقسام فرعية بالقائمة. الرابط بيضل على صفحة القسم (الدروع أولى بجوجل)، وstore.js بتفتح بطاقة «قريباً»
        _it['children'] = []
    for _c in _it.get('children', []):   # مطبوعات المطاعم صارت بقسمها «قريباً»، فما بتطلع تحت الورقيات بالقائمة الجانبية
        _c['off_menu'] = _c['path'].endswith('/paper-restaurant/')
if [i.get('sec') for i in nav['cat_nav']] != [k for k, _, _ in marketstore.SECS]:
    raise SystemExit('nav.json: الأقسام التمانية مو بترتيب marketstore.SECS')


def thumb_of(src):
    return images.variant(src, 430, 430) if src else ''


def discount(p):
    if not SHOW_PRICES:
        return 0
    pr = p['price']
    best = 0
    if p['type'] == 'variable':
        for v in p['variations']:
            if v.get('regular') and v.get('price') is not None and v['regular'] > v['price']:
                best = max(best, (v['regular'] - v['price']) / v['regular'])
    elif pr.get('on_sale') and pr.get('regular') and pr.get('price') is not None and pr['regular'] > pr['price']:
        best = (pr['regular'] - pr['price']) / pr['regular']
    return round(best * 100) if best >= 0.01 else 0


def org_of(p):
    """مركز التنفيذ على كل بطاقة (عمار 24 ك1 2026: «ما محطوت وين مركز التنفيذ هون»): (المراكز|القسم|بالمخزن، والنص بلا جافاسكربت).
    store.js بيحط العلم والمدة حسب السوق، بنفس جمل صفحة «المنتجات»."""
    c = marketstore.product_codes(p.get('sku'))
    if c:
        cs, sec, stock_ = c['centres'], c['sec'], c['stock']
    elif p.get('service'):
        cs, sec, stock_ = p['service'].split(','), p['sec'], 0
    else:
        return None
    t = 'جاهز في مخزن دمشق' if stock_ else 'من مركز إسطنبول' if 'TR' in cs else 'يُنفّذ في دمشق'
    return dict(w=f"{','.join(cs)}|{sec}|{stock_}", t=t)


def card_model(p):
    imgs = p['images']
    code27 = marketstore.product_codes(p.get('sku'))
    return {
        'id': p['id'], 'name': p['name'], 'path': p['path'],
        'thumb': thumb_of(imgs[0]['src']) if imgs else '',
        'thumb2': thumb_of(imgs[1]['src']) if len(imgs) > 1 else '',
        'alt': (imgs[0]['alt'] or p['name']) if imgs else p['name'],
        'catlinks': catlinks(p), 'price_html': price_html(p['price'], p['type'] == 'variable'),
        'price_short': price_short(p), 'badge': discount(p),
        'catname': cats[primary_cat(p)]['name'] if primary_cat(p) else '', 'org': org_of(p),
        # أكواد المنتج وحرف أول لون: functions/_middleware.js بيعرف فيهن وين يحط تعديل البوابة (edge/portal.js)
        'k': ' '.join(code27['codes']) if code27 else '', 'l': (code27['cols'] or [''])[0] if code27 else '',
    }


cards = {p['id']: card_model(p) for p in products}


def search_index():
    """Shared JSON for load-more, sorting and search (one fetch, cached by the browser)."""
    rows = []
    for p in products:
        cm = cards[p['id']]
        rows.append({
            'i': p['id'], 'n': p['name'], 'u': p['path'], 't': cm['thumb'], 't2': cm['thumb2'], 'a': cm['alt'],
            'c': p['cats'], 'p': low_price(p) if SHOW_PRICES else None, 'd': p.get('date') or '', 's': p.get('sku') or '',
            'h': cm['price_short'], 'b': cm['badge'], 'cn': cm['catname'], 'w': cm['org']['w'] if cm['org'] else '',
            'k': cm['k'], 'l': cm['l'],
        })
    cl = {c['id']: [c['name'], c['path']] for c in catalog['categories']}
    tree = {c['id']: sorted(descendants(c['id'])) for c in catalog['categories']}
    return {'p': rows, 'c': cl, 'd': tree}


# ---------------------------------------------------------------- templates
env = Environment(loader=FileSystemLoader(os.path.join(ROOT, 'templates')), autoescape=select_autoescape(['html']),
                  trim_blocks=False, lstrip_blocks=False)


PHOSPHOR = J('assets/phosphor.json')


def ico(name, cls=''):
    from markupsafe import Markup
    return Markup(f'<svg class="ico{(" " + cls) if cls else ""}" viewBox="0 0 256 256" fill="currentColor" aria-hidden="true" focusable="false">{PHOSPHOR[name]}</svg>')


env.globals['ico'] = ico
env.globals['show_prices'] = SHOW_PRICES
catalogs.check(ROOT)
env.globals['cat27'] = catalogs

# صورة كل قسم: صور منتجاتنا الحقيقية مرتّبة على ورق مدارك (نماذجها اعتمدها عمار 24 ك1 2026). اللوحات من تصميمنا لحد ما تجي صور شغل حقيقي،
# و«مطاعم» و«دروع» بطاقة «قريباً» بلا صورة
SEC_PIC = {s: f'/media/2027/02/sec-{s}.jpg' for s in ('offers', 'gifts', 'flags', 'signs', 'paper', 'textile')}


def sec_pic(sec):
    return SEC_PIC.get(sec, '')


CONTACTS = [{'market': 'المبيعات وخدمة العملاء', 'person': 'المبيعات وخدمة العملاء', 'phone': PHONE_SALES, 'wa': WA_SALES}]


def mega_model():
    out = []
    for it in nav['cat_nav']:
        c = cat_by_path.get(it['path'])

        def kids(items):
            return [{'name': k['name'], 'path': k['path'], 'sec': k.get('sec'), 'sub': k.get('sub'), 'children': kids(k.get('children', []))}
                    for k in items if cat_count.get(cat_by_path[k['path']]['id'], 0)]
        sec = it['sec']
        img = sec_pic(sec)
        soon = sec in marketstore.SOON_SECS
        children = kids(it.get('children', []))
        if not c:
            children = [{'name': n, 'path': it['path'], 'sec': sec, 'sub': None, 'children': []} for s, n, _ in marketstore.SERVICES if s == sec]
        out.append({'name': it['name'], 'path': it['path'], 'count': 'قريباً' if soon else (len(nav_products(it)) if c else ''), 'children': children,
                    'img': thumb_of(img) if img else '', 'blurb': SEC_NOTE[sec], 'sec': sec, 'ar_only': not c})
    return out


NAV_PAGES = [m for m in nav['menu'] if m['path'] not in ('/', '/shop/')]
MEGA = mega_model()


# The logo with «printing house» under it (Ammar 3 Nov: «نستخدم الشعار اللي محطوط تحته اوبريتنج هاوس، لانه نحن عم نعمل هلا علامه
# تجاريه ثانيه الحلول الرقميه»). The share picture got a new name so WhatsApp and Facebook fetch it again.
# من 30 ك1: «اختر ما يمثّلك» مكان جملة الخدمات (عمار: «عمم على… الموقع»)، والشعار الكامل بسطره الذهبي
SHARE_FIX = ('media/2026/10/madarek-share-2026.jpg', 'media/2027/02/madarek-share-2027.jpg')

LD_FIX = [('Madarek Mtabaa', 'Madarek Matbaa'), SHARE_FIX, tuple(x.replace('/', '\\/') for x in SHARE_FIX),
          ('"https://www.madarekmatbaa.com/?s={search_term_string}"', '"https://www.madarekmatbaa.com/search/?s={search_term_string}"')]


# who we are, for Google: offices, phones and markets as they are on the contact page (Ammar 10 Nov 2026: «قوي ال seo»)
ORG_FACTS = {
    'foundingDate': '2020',
    'telephone': '+' + WA_SALES,
    # عمار 23 ك1 2026: سلّموا مكتب دمشق. المصنع بدوما وبيخدم دمشق وريفها
    'address': [
        {'@type': 'PostalAddress', 'streetAddress': 'دوما', 'addressLocality': 'دوما', 'addressRegion': 'ريف دمشق', 'addressCountry': 'SY'},
        {'@type': 'PostalAddress', 'streetAddress': 'Davutpaşa Cad. Kazım Dinçol San. Sit. No: 81/73', 'addressLocality': 'Zeytinburnu', 'addressRegion': 'İstanbul',
         'addressCountry': 'TR'},
        {'@type': 'PostalAddress', 'streetAddress': 'بنايات الجامع العالي', 'addressLocality': 'مصراتة', 'addressCountry': 'LY'},
    ],
    'contactPoint': [
        {'@type': 'ContactPoint', 'contactType': 'sales', 'telephone': '+' + WA_SALES, 'areaServed': ['SY', 'LY', 'IQ', 'SA', 'AE', 'KW', 'QA', 'BH', 'OM'],
         'availableLanguage': ['ar', 'en', 'tr']},
    ],
    'areaServed': ['SY', 'LY', 'IQ', 'SA', 'AE', 'KW', 'QA', 'BH', 'OM'],
    'knowsAbout': ['هدايا دعائية', 'هدايا شركات', 'طباعة تجارية', 'طباعة أعلام', 'تغليف وعلب هدايا', 'دروع تكريم'],
}


def org_policy(raw):
    """The return policy on the Organization too (Google reads it for every product of the shop), and the facts above."""
    if '#organization' not in raw:
        return raw
    try:
        d = json.loads(raw)
    except ValueError:
        return raw
    nodes = d.get('@graph') if isinstance(d, dict) and isinstance(d.get('@graph'), list) else [d]
    for n in nodes:
        if isinstance(n, dict) and n.get('@type') == 'Organization' and str(n.get('@id', '')).endswith('#organization'):
            n.setdefault('hasMerchantReturnPolicy', RETURN_POLICY)
            for k, v in ORG_FACTS.items():
                n.setdefault(k, v)
    return json.dumps(d, ensure_ascii=False)


def one_trail(lds):
    """مسار واحد للصفحة بالبيانات (كان مرتين)، وبلغتها: «الرئيسية» بدل Home (خطة عمار 24 ك1 2026)."""
    docs = [json.loads(x) for x in lds]
    trails = [(g, n) for d in docs for g in [d.get('@graph') or [d]] for n in g if n.get('@type') == 'BreadcrumbList']
    if len(trails) > 1:   # التاني فيه القسم، والأول عليه رابط الصفحة: الأول بيضل بسطور التاني
        trails[0][1]['itemListElement'] = [{'@type': 'ListItem', 'position': i, 'name': x['item']['name'], 'item': x['item']['@id']} if isinstance(x.get('item'), dict) else x
                                           for i, x in enumerate(trails[1][1]['itemListElement'], 1)]
        extra = [n for _, n in trails[1:]]
        docs = [d for d in docs if not any(d is n for n in extra)]
        for d in docs:
            if d.get('@graph'):
                d['@graph'] = [n for n in d['@graph'] if not any(n is x for x in extra)]
        docs = [d for d in docs if d.get('@graph') != []]
    inside = [n for _, n in trails[:1]]
    for t in inside:
        first = (t.get('itemListElement') or [{}])[0]
        if first.get('name') == 'Home':
            first['name'] = 'الرئيسية'
    return [json.dumps(d, ensure_ascii=False) for d in docs]


def render(tpl, out_path, **ctx):
    if ctx.get('seo') and ctx['seo'].get('ld'):
        lds = []
        for x in ctx['seo']['ld']:
            for a, b in LD_FIX:
                x = x.replace(a, b)
            lds.append(org_policy(x))
        ctx['seo'] = dict(ctx['seo'], ld=one_trail(lds))
    if ctx.get('seo') and ctx['seo'].get('tags'):
        ctx['seo'] = dict(ctx['seo'], tags=[t.replace(*SHARE_FIX) for t in ctx['seo']['tags']])
        # /terms/ كانت بلا canonical
        if ctx.get('path') and indexable(ctx['seo']) and not any('rel="canonical"' in t for t in ctx['seo']['tags']):
            ctx['seo']['tags'].append(f'<link href="{SITE}{ctx["path"]}" rel="canonical"/>')
    base = dict(nav=nav, icons=icons, social=SOCIAL, asset=lambda n: ASSETS[n], tracking=True, body_class='',
                full=False, search_redirect=False, home=False, path='', active_menu='', mega=MEGA, nav_pages=NAV_PAGES,
                contacts=CONTACTS, total_products=len(products), services=services())
    base.update(ctx)
    html = env.get_template(tpl).render(**base)
    write(out_path, html)


def active_menu_for(path):
    if path == '/':
        return '/'
    for m in nav['menu']:
        if m['path'] != '/' and path.startswith(m['path']):
            return m['path']
    if path.startswith('/product'):
        return '/shop/'
    return ''


# ---------------------------------------------------------------- pages
def widget_to_html(kind, html):
    s = BeautifulSoup(html, 'html.parser')
    return str(s)


OFFERS_CAT = 380
GIFT_BOXES_CAT = 302


def home_products_tabs(raw, head=''):
    tabs = []
    for t in raw:
        cid = t['cat']
        plist = cat_products.get(cid, [])
        by_date = t['order'] == 'date'
        if by_date:
            plist = sorted(plist, key=lambda p: (p.get('date') or '', p['id']), reverse=True)
        tabs.append({'name': t['name'], 'cat': cats[cid], 'order': t['order'],
                     'items': [cards[p['id']] for p in plist[:8]]})
    # offers first on the home page (Ammar, 31 Oct: «نشر لها أماكن على الموقع»)
    if cat_products.get(OFFERS_CAT):
        tabs.insert(0, {'name': 'العروض', 'cat': cats[OFFERS_CAT], 'order': 'menu_order',
                        'items': [cards[p['id']] for p in cat_products[OFFERS_CAT][:8]]})
    # the gift boxes stay near the top of the home page (Ammar, 7 Nov: «خليها من المنتجات يلي بتطلع على الموقع
    # فوق»), after a first tab that shows one product of each kind (Ammar, 22 Dec)
    boxes = next((t for t in tabs if t['cat']['id'] == GIFT_BOXES_CAT), None)
    if boxes:
        tabs.remove(boxes)
        tabs.insert(0, boxes)
    tabs.insert(0, {'name': 'الكل', 'cat': {'id': 0, 'path': '/shop/'}, 'order': 'menu_order', 'all': 'كل المنتجات',
                    'items': [cards[p['id']] for p in products[:8]]})
    return env.get_template('partials/ptabs.html').render(tabs=tabs, head=head)


IMG_TAG = re.compile(r'<img\b[^>]*>', re.I)


def optimize_imgs(html, first_eager=False):
    """Big PNG/JPG artwork in the designed pages -> WebP at the size it is shown, with a srcset."""
    n = [0]

    def sub(m):
        tag = m.group(0)
        sm = re.search(r'\ssrc="(/media/[^"]+\.(?:png|jpe?g))"', tag, re.I)
        if not sm:
            return tag
        src = sm.group(1)
        if not os.path.exists(images._file(src)):
            src = re.sub(r'-\d+x\d+(\.\w+)$', r'\1', src)
            if not os.path.exists(images._file(src)):
                return tag
        big, small = images.fit(src, 1100), images.fit(src, 620)
        shown = re.search(r'\sdata-sizes="([^"]*)"', tag)  # a picture shown smaller than the usual half page says so
        t = re.sub(r'\s(src|srcset|sizes|width|height|data-sizes)="[^"]*"', '', tag)
        n[0] += 1
        eager = first_eager and n[0] == 1
        if eager:
            t = re.sub(r'\sloading="[^"]*"', '', t)
        sizes = shown.group(1) if shown else '(max-width: 900px) 92vw, 560px'
        srcset = ', '.join(f'{c["url"]} {c["w"]}w' for c in ([images.fit(src, 320)] if shown else []) + [small, big])
        attrs = (f' src="{big["url"]}" srcset="{srcset}" sizes="{sizes}" width="{big["w"]}" height="{big["h"]}"'
                 + (' fetchpriority="high"' if eager else ''))
        return t[:4] + attrs + t[4:]
    return IMG_TAG.sub(sub, html)


# the home page after the review of 7 Nov (Ammar: «راجع الموقع كله واقترح تصميم اجمل» ثم «عدل يلي اقترحته»):
# real photos of delivered orders right after the story, the figures with them, the categories in a bento grid,
# the steps as a timeline, delivery times in the markets band, and the SEO text at the very bottom.
WORKS = [  # بلا شغل الجهات الحكومية (عمار 7 ت2: «اشياء الحكومة لا تحطها على الموقع»)
    ('work-suneast', 'Sun East Co.', 'علبة جلدية: دفتر وقلم وميدالية'),
    ('work-acrylic-plaque', 'درع أكريليك', 'مقصوص بشكل الشعار على قاعدة سوداء'),
    ('work-uv-pens', 'أقلام معدنية', 'طباعة UV بشعار العميل'),
    ('work-wood-plaque', 'روضة سنودي', 'درع تكريم خشبي محفور بالليزر'),
]
HOME_STATS = [('2020', '', 'نعمل منذ'), ('900', '+', 'جهة تعاملت معنا'), ('4', '', 'مراكز تنفيذ'), ('4', '', 'أسواق نسلّم إليها')]
# نفس المدد يلي بصفحة المنتج (assets/js/store.js)
DELIVERY = [('سوريا', 'من أسبوع إلى 10 أيام', 'للمنتجات التي ننفّذها في دمشق'), ('العراق', 'نحو أسبوعين', 'من إسطنبول، ومن دمشق حتى 3 أسابيع'),
            ('ليبيا', 'من أسبوعين إلى 3 أسابيع', 'شحن من إسطنبول، والجوي عند الطلب'), ('الخليج', 'نحو 25 يوماً', 'شحن بعد التنفيذ، والعاجل جواً')]


def home_works_html():
    cards = ''.join(
        f'<figure class="mdk-work"><img alt="{who}: {what}" data-sizes="(max-width: 860px) 78vw, 360px" decoding="async" loading="lazy" src="/media/2026/11/{f}.jpg"/>'
        f'<figcaption><b><bdi>{who}</bdi></b><span>{what}</span></figcaption></figure>' for f, who, what in WORKS)
    stats = ''.join(f'<div class="mdk-fig"><b>{"<span data-count=%s>%s</span>" % (n, n) if label != "نعمل منذ" else n}{plus}</b><span>{label}</span></div>'
                    for n, plus, label in HOME_STATS)
    return ('<section class="mdk mdk-sec mdk-works"><div class="mdk-wrap">'
            '<div class="mdk-head"><div><h2 class="mdk-h2">من شغلنا</h2>'
            '<p class="mdk-lead">طلبيات سلّمناها.</p></div>'
            '<a class="mdk-link" href="/contact-us/">اطلب عرض سعر</a></div>'
            f'<div class="mdk-works-rail" data-hs><div class="mdk-works-list m-hs-list">{cards}</div>'
            f'<button type="button" class="m-hs-btn m-hs-prev" tabindex="-1" aria-hidden="true">{ico("caret-left")}</button>'
            f'<button type="button" class="m-hs-btn m-hs-next" tabindex="-1" aria-hidden="true">{ico("caret-left")}</button></div>'
            f'<div class="mdk-figs">{stats}</div></div></section>')


# The services people search by name, linked with those words from every page
# (Ammar 13 Nov 2026: «مطبعة عم تطلع، طباعة ما عم تطلع… متل طباعة كروت، طباعة هدايا دعائية»).
SERVICES = [('طباعة كروت شخصية', 'sku:KART-N'), ('طباعة بروشورات', 'sku:BRO'), ('طباعة هدايا دعائية', '/product-category/promotional-ar/'),
            ('طباعة أقلام دعائية', '/product-category/promotional-ar/pens/'), ('طباعة دفاتر وأجندات', '/product-category/notebooks/'),
            ('طباعة أكياس ورقية', '/product-category/offset-ar/paper-bags/'), ('طباعة ستيكرات', 'sku:ETK'),
            ('طباعة أعلام ورول أب', '/product-category/flag-ar/'), ('طباعة تيشيرتات وملابس', '/product-category/tekstil-ar/'),
            ('طباعة علب هدايا', '/product-category/packaging/gift-boxes/')]
_services = []


def services():
    if not _services:
        by = {p['sku']: p['path'] for p in products if p.get('sku')}
        for label, to in SERVICES:
            if to.startswith('sku:') and to[4:] not in by:
                raise SystemExit(f'SERVICES: no product with the code {to[4:]}')
            _services.append(dict(label=label, path=by[to[4:]] if to.startswith('sku:') else to))
    return _services


# The eight sections as plain photo tiles: a real product, the name and the count. Ammar 22 Dec 2026 turned down the 3D pieces and then the
# shelf of books («هن ما لازم يكونوا كتب… اذا بتبسطهم اكتر احسن»). The same tiles stand on the home page and at the top of /shop/.
def sections_html(head=''):
    rows = []
    for it in nav['cat_nav']:
        sec, c = it['sec'], cat_by_path.get(it['path'])
        row = {'name': it['name'], 'path': it['path'], 'sec': sec, 'ar_only': not c, 'soon': sec in marketstore.SOON_SECS, 'pic': None,
               'count': ar_count(len(nav_products(it))) if c else ('قريباً' if sec in marketstore.SOON_SECS else 'خدمات طباعة في دمشق')}
        if SEC_PIC.get(sec):
            src = sec_pic(sec)
            if not os.path.exists(images._file(src)):
                raise SystemExit(f'the photo of the section {sec} is missing: {src}')
            row.update(pic=True, big=images.fit(src, 1000), small=images.fit(src, 620))
        rows.append(row)
    return env.get_template('partials/sections.html').render(rows=rows, head=head)


# إعلان هدايا رمضان. أول رمضان 1448 بالحساب 8 شباط 2027 (الرؤية ممكن تفرق يوم)، والإعلان بيختفي لحاله بعد العيد
RAMADAN = ('2027-02-08', '2027-03-10')


def home_ramadan():
    gifts = next(it['path'] for it in nav['cat_nav'] if it['sec'] == 'gifts')
    return env.get_template('partials/ramadan.html').render(start=RAMADAN[0], until=RAMADAN[1], gifts=gifts)


def home_cats(html):
    """The heading of the old category cards stays; the cards give their place to the photo tiles."""
    s = BeautifulSoup(html, 'html.parser')
    return sections_html(str(s.select_one('.mdk-head')))


# The home page as one premium piece (Ammar 14 Nov 2026: «طورها كلها بشكل تصير احترافية حتى فكرة العلبة اذا بدك غيره اعمل
# دراسة وبدي شغلة فخمه كتير تشبه الشركات الضخمة متل ابل وسامسونج»). The study is in the project docs
# (the home page study of 14 Nov 2026). What it settled:
#   - the box stays as the opening, on a dark stage, without the outline lettering behind it, and shorter;
#   - products come right after it, then the agenda, the ready products, the catalogues, our work, how we work,
#     where we deliver, the team and the contacts;
#   - the look is in assets/css/home.css. Words, headings and links are the same as before.
# «أكثر من مطبعة» (why) انشال من الرئيسية (خطة عمار 24 ك1 2026: الرئيسية أقصر وبلا تكرار): نقاطه الأربعة نفسها بـ«المراحل» و«ننتج حيث الأفضل»
HOME_ORDER = ['story', 'cats', 'ramadan', 'ptabs', 'works', 'process', 'markets', 'team', 'cta', 'seo']
HOME_KEYS = [('story', 'class="mdk-story"'), ('cats', 'class="mdk-cats"'),
             ('ptabs', 'class="mdk mdk-ptabs"'), ('why', 'mdk-why2'), ('process', 'mdk-process'), ('markets', 'class="mdk mdk-sec mdk-markets"'),
             ('team', 'mdk-team'), ('seo', 'class="mdk-seo'), ('cta', 'class="mdk-cta-band"')]


# The opening film on phones and upright tablets (Ammar 14 Nov: «داخل ببعضها»): the text sits on top and the scene under it. The script measures
# the text and the bottom bar, then sizes and places the scene in what is left, so the two cannot meet on any screen. The numbers 250, 545, 300
# and 240 are the scene's reach above and below its centre, measured from the rendered film with the box of tools/home_box_2026_11_14.py
# (the closed box reaches 250 up and 295 down). The media query is the same one home.css uses.
STORY_EDITS = [
    ('else { base = Math.min(w / 1500, h / 860); offX = -w * .14; }',
     # side by side: on narrow screens, and in English and Turkish (their text starts at the column's edge nearest the scene),
     # the scene is smaller and stands further from the text
     "else { var tight = (w < 1280 ? 1 : 0) + (document.documentElement.dir === 'ltr' ? 1 : 0); "
     "base = Math.min(w / 1380, h / 800) * [1, .84, .72][tight]; offX = -w * [.15, .2, .23][tight]; "
     # up to 1024 px wide the bottom bar is on screen in this layout too (a tablet on its side). The lowest the scene goes
     # is the bag coming in, about 415 px under the scene's origin (56% down the screen) at size 1: it must end above the bar
     # (the bar is built by the deferred script: until it exists its place is taken as 72 px from the bottom, where the
     # CSS puts it, so the scene does not change size a second after it is first drawn. Whether the bar will show is asked
     # the way the CSS asks it, by the window's width: the section's own width leaves out a desktop scrollbar)
     "var lbs = document.querySelector('.mdk-lbar'), bt = lbs ? (getComputedStyle(lbs).display !== 'none' ? lbs.getBoundingClientRect().top - (window.innerHeight - h) : 0) : (window.matchMedia('(max-width:1024px)').matches ? h - 72 : 0); "
     "if (bt) base = Math.min(base, (bt - 6 - .56 * h) / 415); }"),
    # Stacked (phones and upright tablets): each part of the film is sized and placed from what it measures on this screen,
    # between the bottom of that part's text and the bottom bar (Ammar 14 Nov, from his phone: «فايت ببعضه»). One size and
    # one place for the whole film left the scene small under a wide empty band, and let the bag and, in Turkish, the
    # opening box reach under the bar. FZ and FO hold the size and the place for: the opening screen, the open box, the
    # pieces laid out, the closed box, the box standing over the bag, the box in the bag. POSE lists the moments measured
    # for each (1 + q after the film's own end). Floor shadows and the lid are not measured: the lid is away in the
    # middle parts, closed it adds a few px that the spare 6 px cover, and in the first second it is still settling.
    ('var mobile = false, base = 1, offX = 0;',
     '''var mobile = false, base = 1, offX = 0, FZ = [1, 1, 1, 1, 1, 1], FO = [0, 0, 0, 0, 0, 0], meas = 0, mZ = 1, mO = 0, fitKey = '';
  var POSE = [[0], [.3], [.7], [.96], [1.32, 1.4, 1.45, 1.5, 1.56], [1.84, 2]], PARTS = [];
  [box, bag].forEach(function (g) { [].forEach.call(g.children, function (e) { if (e !== boxSh && e !== bagSh) { e._own = g; PARTS.push(e); } }); });
  Object.keys(ITEMS).forEach(function (k) { ITEMS[k].el._own = ITEMS[k].el; PARTS.push(ITEMS[k].el); });
  cup._own = cup; PARTS.push(cup);
  function span(v) {
    render(v > 1 ? PE + (v - 1) * (1 - PE) : v * PE, true);
    var s0 = world.parentNode.getBoundingClientRect(), mid = s0.left + s0.width / 2, t = 1e9, b = -1e9, hw = 1;
    PARTS.forEach(function (e) {
      if (e._own._visibility === 'hidden' || e._own._opacity === '0.000') return;
      var r = e.getBoundingClientRect(); if (r.width < 2 || r.right < s0.left + 4 || r.left > s0.right - 4) return;   // off the screen
      t = Math.min(t, r.top - s0.top); b = Math.max(b, r.bottom - s0.top); hw = Math.max(hw, mid - r.left, r.right - mid);
    });
    return [t, b, hw];
  }
  function fit(w, L, cpT) {
    var TH = [chs[0].offsetHeight + 6, Math.max(chs[1].offsetHeight, chs[2].offsetHeight), chs[3].offsetHeight, chs[4].offsetHeight, chs[4].offsetHeight, chs[4].offsetHeight];
    var key = [w, L, cpT, base].concat(TH).join();
    if (key === fitKey) return;   // the page is laid out again when the fonts and the pictures are in: mostly nothing has moved
    fitKey = key; meas = 1;
    POSE.forEach(function (ps, k) {
      var T = cpT + TH[k] + 18, z = 1, o = (T + L) / 2;
      for (var pass = 0; pass < 2; pass++) {
        mZ = z; mO = o; var t = 1e9, b = -1e9, hw = 1, z0 = z;
        ps.forEach(function (v) { var s = span(v); t = Math.min(t, s[0]); b = Math.max(b, s[1]); hw = Math.max(hw, s[2]); });
        var U = (o - t) / z + 6, D = (b - o) / z + 6;
        // down to .45: a small scene clear of the text and the bar reads better than a larger one under either
        z = clamp(Math.min((L - T) / (U + D), k < 4 ? (w / 2 - 8) * z / hw : 9), .45, k === 0 ? 1.12 : k === 2 ? 1.1 : 1.3);   // the bag slides in from the side, so its width is not a limit
        o = T + U * z + Math.max(0, L - T - (U + D) * z) / 2;
        if (Math.abs(z / z0 - 1) < .08) break;   // a second look only when the size moved enough for the perspective to matter
      }
      FZ[k] = z; FO[k] = o;
    });
    meas = 0;
  }'''),
    ('mobile = w < 768;', "mobile = window.matchMedia('(max-width:767px),(max-width:1024px) and (orientation:portrait)').matches;"),
    ('if (mobile) { base = Math.min(w / 860, h / 1300); offX = 0; }',
     """if (mobile) {
      root.classList.toggle('ms-short', h < 640);
      root.classList.toggle('ms-low', h >= 640 && h < 740);
      var cpT = root.querySelector('.ms-copy').offsetTop, lb = document.querySelector('.mdk-lbar');
      var L = h - (lb ? window.innerHeight - lb.getBoundingClientRect().top + 12 : 84), bh = cpT + chs[0].offsetHeight + 24;
      base = clamp((L - bh) / 545, w / 1500, w / 860); offX = 0;
      fit(w, L, cpT);
      root.style.setProperty('--ms-oy', ((FO[1] + 30 * base) / h * 100).toFixed(1) + '%');
    }"""),
    # stacked: the size and the place move from one part's fit to the next as the film goes (while measuring, the one being tried).
    # The move away from the opening screen starts at .03, once the opening text has gone: the next part often sits higher,
    # and moving earlier brought the box up into the fading text (Turkish, 320 px wide)
    ("css(world, 'transform', 'translate(' + offX.toFixed(1) + 'px,' + cy.toFixed(1) + 'px) scale('",
     "if (mobile) { var zz = mZ, oy = mO; if (!meas) { var W = [ease(clamp((p - .03) / .09, 0, 1)), ease(clamp((p - .45) / .11, 0, 1)), ease(clamp((p - .76) / .1, 0, 1)), "
     "ease(clamp(q / .3, 0, 1)), ease(clamp((q - .56) / .28, 0, 1))]; zz = FZ[0]; oy = FO[0]; "
     "for (var wi = 0; wi < 5; wi++) { zz += (FZ[wi + 1] - FZ[wi]) * W[wi]; oy += (FO[wi + 1] - FO[wi]) * W[wi]; } } cs *= zz; cy = cy * zz + oy; }\n"
     "    css(world, 'transform', 'translate(' + offX.toFixed(1) + 'px,' + cy.toFixed(1) + 'px) scale('"),
    # measuring places the pieces only: the text, the dark stage and the hint keep the state of the real frame
    ('    // copy chapters\n', '    if (meas) return;\n    // copy chapters\n'),
    # stacked: the opening text leaves before the lid lifts, and the last chapter waits until the lid is back
    ('var CH = [[-1, 0, .08, .12], [.12, .15, .28, .31], [.32, .35, .48, .51], [.54, .57, .74, .77], [.8, .84, 2, 2]];',
     'var CH = [[-1, 0, .08, .12], [.12, .15, .28, .31], [.32, .35, .48, .51], [.54, .57, .74, .77], [.8, .84, 2, 2]];\n'
     '  var CHM = [[-1, 0, .008, .034], [.12, .15, .28, .31], [.32, .35, .48, .51], [.54, .57, .74, .77], [.9, .94, 2, 2]];'),
    ('var w = CH[i], o;', 'var w = (mobile ? CHM : CH)[i], o;'),
    # stacked: the opening text leaves upward. Every chapter drifts 24 px down as it fades, and under the opening text is
    # the box: on the smallest phone in Turkish the fading buttons came down onto the lid as it began to lift
    ("css(c, 'transform', 'translateY(' + ((1 - o) * 24).toFixed(1) + 'px)');",
     "css(c, 'transform', 'translateY(' + ((1 - o) * (mobile && i === 0 ? -14 : 24)).toFixed(1) + 'px)');"),
    # stacked: the name tags over the laid-out pieces come out about 5 px tall on a phone, too small to read, and the
    # chapter's own text already gives the paper weights. They stay for the side-by-side film
    ("var labO = p < LAB[0] || p > LAB[3] ? 0 : p < LAB[1] ? (p - LAB[0]) / (LAB[1] - LAB[0]) : p > LAB[2] ? 1 - (p - LAB[2]) / (LAB[3] - LAB[2]) : 1;",
     "var labO = mobile || p < LAB[0] || p > LAB[3] ? 0 : p < LAB[1] ? (p - LAB[0]) / (LAB[1] - LAB[0]) : p > LAB[2] ? 1 - (p - LAB[2]) / (LAB[3] - LAB[2]) : 1;"),
    # text sizes settle once the font is in and the bottom bar exists, so the scene is placed again then
    ("window.addEventListener('load', function () { cache(); onScroll(); });",
     "window.addEventListener('load', function () { layout(); cache(); onScroll(); render(cur, true); });\n"
     "  if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { layout(); render(cur, true); });"),
]


def home_story(html):
    """The opening film on its dark stage: no outline lettering, the box a little larger, and its own layout on phones."""
    html, n = re.subn(r'<div aria-hidden="true" class="ms-giant">.*?</div>\s*', '', html, count=1, flags=re.S)
    if not n:
        raise SystemExit('home: the opening film changed, so its staging has no place')
    for old, new in STORY_EDITS:
        if html.count(old) != 1:
            raise SystemExit('home: the opening film changed, so its staging has no place: ' + old[:70])
        html = html.replace(old, new, 1)
    # the film's working notes stay here (after the edits above, which find their place by some of those notes)
    html, n = re.subn(r'(<script>)(.*?)(</script>)', lambda m: m.group(1) + strip_js_notes(m.group(2)) + m.group(3), html, count=1, flags=re.S)
    if not n:
        raise SystemExit('home: the opening film has no script')
    # the 2027 edition says so on its first screen (Ammar 22 Dec: «تضيف انه تحديث جديد 2027»)
    kick = '<span class="ms-kick">مطبعة مدارك، منذ 2020</span>'
    if kick not in html:
        raise SystemExit('home: the line over the opening title moved, so the 2027 mark has no place')
    html = html.replace(kick, '<span class="ms-kick"><b class="y27">جديد 2027</b><span>مطبعة مدارك، منذ 2020</span></span>', 1)
    # «350 غ» stays on one line (the translation memory reads any white space as one space, so the key is the same)
    return re.sub(r'(?<=\d) (?=غ[ ،.])', '\u00a0', html)


def home_redesign(parts):
    found = {}
    for p in parts:
        key = next((k for k, mark in HOME_KEYS if mark in p), None)
        if not key or key in found:
            raise SystemExit('home: a part of the page has no place in the new order: ' + p[:120].replace('\n', ' '))
        found[key] = p
    found['works'] = home_works_html()
    found['ramadan'] = home_ramadan()
    missing = [k for k in HOME_ORDER if k not in found]
    if missing:
        raise SystemExit(f'home: parts missing from the page: {missing}')
    found['story'] = home_story(found['story'])
    rows = ''.join(f'<div class="mdk-dlv"><b>{c}</b><span>{t}</span><small>{n}</small></div>' for c, t, n in DELIVERY)
    found['markets'] = re.sub(r'<div class="mdk-chips">.*?</div>',
                              f'<div class="mdk-delivery"><p class="mdk-dlv-h">مدة التسليم بعد اعتماد التصميم</p><div class="mdk-dlv-grid">{rows}</div></div>',
                              found['markets'], count=1, flags=re.S)
    found['cats'] = home_cats(found['cats'])
    found['cta'] = found['cta'].replace('<section class="mdk" style="padding:0 0 96px;background:#fff">', '<section class="mdk mdk-cta">', 1)
    found['seo'] = found['seo'].replace(' style="padding-top:0;background:#fff"', '', 1)
    # less writing on screen, every word still in the page (lib/homepage.py)
    found['process'], found['seo'] = homepage.fold_steps(found['process']), homepage.fold_seo(found['seo'])
    # الزر تحت المنتجات بيكفي عن رابط تاني لنفس الصفحة فوقها
    found['ptabs'] = found['ptabs'].replace('<a class="mdk-link" href="/shop/">كل المنتجات</a>', '', 1)
    for k, mark in (('cats', 'class="sc'), ('cta', 'class="mdk mdk-cta"')):
        if mark not in found[k]:
            raise SystemExit(f'home: the {k} section changed its opening tag')
    links = ''.join(f'<a href="{x["path"]}">{x["label"]}</a>' for x in services())
    found['seo'], n = re.subn(r'(<nav[^>]*class="mdk-seo-mk")', f'<nav aria-label="خدمات الطباعة" class="mdk-seo-mk"><b>خدمات الطباعة:</b>{links}</nav>\\1', found['seo'], count=1)
    if not n:
        raise SystemExit('home: the markets row moved, so the printing-services row has no place')
    return [found[k] for k in HOME_ORDER]


# ---------------------------------------------------------------- guide articles (under /print-tips/)
# Ammar 10 Nov 2026: asked for articles so the site shows for what people search. Arabic only for now.
ARTICLES_BASE = '/print-tips/'
AR_MONTHS = ['كانون الثاني (يناير)', 'شباط (فبراير)', 'آذار (مارس)', 'نيسان (أبريل)', 'أيار (مايو)', 'حزيران (يونيو)', 'تموز (يوليو)', 'آب (أغسطس)',
             'أيلول (سبتمبر)', 'تشرين الأول (أكتوبر)', 'تشرين الثاني (نوفمبر)', 'كانون الأول (ديسمبر)']
SHARE_IMG = 'https://www.madarekmatbaa.com/media/2027/02/madarek-share-2027.jpg'


def load_articles():
    """Each article becomes a page: same templates, sitemap and redirects as the rest."""
    f = os.path.join(ROOT, 'content/articles.json')
    arts = json.loads(background.apply(one_number(open(f, encoding='utf-8').read()))) if os.path.exists(f) else []
    arts = newcodes.swap(arts)
    by_sku = {p['sku']: p['path'] for p in products if p.get('sku')}
    by_sku.update({p['sku']: off_to[p['path']] for p in off_products})   # a product taken off: the link opens its category

    def sku_link(m):
        if m.group(1) not in by_sku:
            raise SystemExit(f'article links to a product that is not on the site: {m.group(1)}')
        return f'href="{by_sku[m.group(1)]}"'
    made = []
    for a in arts:
        path = f"{ARTICLES_BASE}{a['slug']}/"
        url = SITE + path
        y, mth, d = a['updated'].split('-')
        others = ''.join(f'<li><a href="{ARTICLES_BASE}{o["slug"]}/">{H.escape(o["title"])}</a></li>' for o in arts if o['slug'] != a['slug'])
        body = (f'<p class="art-meta"><a href="{ARTICLES_BASE}">نصائح الطباعة</a><span>آخر تحديث: {int(d)} {AR_MONTHS[int(mth) - 1]} {y}</span></p>'
                + (f'<p class="art-pic"><img src="{a["image"]}" alt="{H.escape(a["title"], quote=True)}" decoding="async"/></p>' if a.get('image') else '')
                + re.sub(r'href="sku:([^"]+)"', sku_link, a['body']) + localpages.article_cities(a['slug'])
                + '<div class="art-cta"><p>عندك طلبية؟ أرسل لنا المنتج والكمية وبلد التسليم، ونرسل لك عرض السعر ونموذج التصميم.</p>'
                  '<a class="m-btn" href="https://wa.me/' + WA_SALES + '" target="_blank" rel="noopener">اطلب عرض سعر على واتساب</a></div>'
                + (f'<h2>اقرأ أيضاً</h2><ul class="art-more">{others}</ul>' if others else ''))
        desc = H.escape(a['description'], quote=True)
        title = H.escape(a['seo_title'], quote=True)
        tags = ['<meta content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1" name="robots"/>',
                f'<meta content="{desc}" name="description"/>', '<meta content="ar_AR" property="og:locale"/>', '<meta content="article" property="og:type"/>',
                f'<meta content="{title}" property="og:title"/>', f'<meta content="{desc}" property="og:description"/>', f'<meta content="{url}" property="og:url"/>',
                '<meta content="مطبعة مدارك - Madarek Matbaa" property="og:site_name"/>',
                f'<meta content="{a["published"]}T08:00:00+00:00" property="article:published_time"/>',
                f'<meta content="{a["updated"]}T08:00:00+00:00" property="article:modified_time"/>',
                f'<meta content="{SHARE_IMG}" property="og:image"/>', '<meta content="1200" property="og:image:width"/>',
                '<meta content="630" property="og:image:height"/>', '<meta content="summary_large_image" name="twitter:card"/>',
                '<meta content="@MadarekMatbaa" name="twitter:site"/>', f'<link href="{url}" rel="canonical"/>']
        org = {'@id': SITE + '/#organization'}
        ld = {'@context': 'https://schema.org', '@graph': [
            {'@type': 'Article', '@id': url + '#article', 'headline': a['title'], 'description': a['description'], 'inLanguage': 'ar',
             'datePublished': a['published'] + 'T08:00:00+00:00', 'dateModified': a['updated'] + 'T08:00:00+00:00', 'mainEntityOfPage': url,
             'image': SITE + a['image'] if a.get('image') else SHARE_IMG, 'author': org, 'publisher': org},
            {'@type': 'BreadcrumbList', '@id': url + '#breadcrumb', 'itemListElement': [
                {'@type': 'ListItem', 'position': 1, 'name': 'الرئيسية', 'item': SITE + '/'},
                {'@type': 'ListItem', 'position': 2, 'name': 'نصائح الطباعة', 'item': SITE + ARTICLES_BASE},
                {'@type': 'ListItem', 'position': 3, 'name': a['title']}]},
            {'@type': 'Organization', '@id': SITE + '/#organization', 'name': 'مطبعة مدارك - Madarek Matbaa', 'url': SITE + '/'}]}
        made.append({'id': 0, 'slug': a['slug'], 'path': path, 'parent': 0, 'title': a['title'], 'template': '', 'ar_only': True,
                     'seo': {'title': a['seo_title'], 'tags': tags, 'ld': [json.dumps(ld, ensure_ascii=False)]}, 'parts': [['content', body]]})
    return made


def articles_hub():
    """The list of articles at the end of the tips page."""
    arts = [p for p in pages_raw if p.get('ar_only') and p['path'].startswith(ARTICLES_BASE)]
    if not arts:
        return ''
    desc = {p['path']: next((t.split('content="')[1].split('"')[0] for t in p['seo']['tags'] if 'name="description"' in t), '') for p in arts}
    cards = ''.join(f'<a class="art-card" href="{p["path"]}"><b>{H.escape(p["title"])}</b><span>{desc[p["path"]]}</span></a>' for p in arts)
    return f'<section class="art-hub"><div class="m-wrap"><h2>مقالات ودلائل</h2><div class="art-grid">{cards}</div></div></section>'


def build_pages():
    out = []
    for pg in pages_raw:
        path = pg['path']
        if path == '/shop/':
            continue
        parts = []
        designed = False
        for x in pg['parts']:
            if x[0] == 'html':
                parts.append(localpages.city_section(path, x[1]))
                designed = designed or 'mdk' in x[1]
            elif x[0] == 'content':
                parts.append(x[1])
            elif x[0] == 'widget':
                if x[1] == 'product-tabs':
                    head = parts.pop() if parts and 'mdk-head' in parts[-1] and len(parts[-1]) < 600 else ''
                    parts.append(home_products_tabs(x[2], head))
                elif x[1] == 'title':
                    continue  # becomes the page h1 below
                elif x[1] == 'image':
                    s = BeautifulSoup(x[2], 'html.parser')
                    img = s.find('img')
                    if img:
                        for k in ('srcset', 'sizes', 'class'):
                            img.attrs.pop(k, None)
                        img.attrs.pop('loading', None)  # the page's first picture: no lazy loading (LCP)
                        parts.insert(0, f'<figure class="doc-fig">{img}</figure>')
                else:
                    parts.append(widget_to_html(x[1], x[2]))
        if path == '/':
            parts = home_redesign(parts)
        if path == ARTICLES_BASE:
            parts.append(articles_hub())
        body = optimize_imgs(relink('\n'.join(parts)), first_eager=(path != '/'))
        h1 = pg['title'].replace('​', '').strip()
        common = dict(seo=pg['seo'], path=path, active_menu=active_menu_for(path), body=body,
                      search_redirect=(path == '/'))
        if designed:
            render('page.html', file_for(path), full=True, body_class='page home' if path == '/' else 'page', home=(path == '/'), **common)
        else:
            render('doc.html', file_for(path), h1=h1, body_class='page page-doc', **common)
        out.append(path)
    return out


# ---------------------------------------------------------------- shop + categories
def search_cat_options():
    out = []

    def walk(items, depth):
        for it in items:
            c = cat_by_path.get(it['path'])
            if c:
                out.append({'id': c['id'], 'label': ('— ' * depth) + it['name']})
            walk(it.get('children', []), depth + 1)
    walk(nav['cat_nav'], 0)
    return out


SEARCH_CATS = None


def nav_item_count(item):
    c = cat_by_path.get(item['path'])
    return cat_count.get(c['id'], 0) if c else 0


def nav_chain(path, items=None):
    """طريق الصفحة بشجرة الأقسام المتفق عليها: [هدايا دعائية، دفاتر وأجندات]."""
    for it in (items if items is not None else nav['cat_nav']):
        if it['path'] == path:
            return [it]
        r = nav_chain(path, it.get('children', []))
        if r:
            return [it] + r
    return []


def current_chain(current):
    # صفحة مو بالشجرة (الأقلام، علب أقلام…): أقرب قسم فوقها
    x = current
    while x:
        r = nav_chain(x['path'])
        if r:
            return r
        x = cats.get(x['parent']) if x['parent'] else None
    return []


_live = set()


def live_images():
    if not _live:
        _live.update(up.urlsplit(i['src']).path for p in products for i in p['images'])
    return _live


def top_cats(current):
    chain = {i['path'] for i in current_chain(current)}
    out = []
    for it in nav['cat_nav']:
        c = cat_by_path.get(it['path'])
        out.append({'name': it['name'], 'path': it['path'], 'sec': it['sec'], 'ar_only': not c, 'count': len(nav_products(it)) if c else ('قريباً' if it['sec'] in marketstore.SOON_SECS else ''),
                    'current': bool(current and it['path'] == current['path']),
                    'ancestor': bool(current and it['path'] in chain and it['path'] != current['path'])})
    return out


def sub_rows(current):
    """The rows of sub-sections over a category's products."""
    if not current:
        return []
    chain = current_chain(current)
    extra = next((x for x in nav['cat_extra'] if x['path'] == current['path']), None)
    if extra:
        chain = chain + [extra]
    on = {i['path'] for i in chain} | {current['path']}
    rows = []
    for it in chain:
        kids_nav = [k for k in it.get('children', []) if cat_by_path.get(k['path']) and cat_count.get(cat_by_path[k['path']]['id'], 0)]
        c = cat_by_path.get(it['path'])
        if not kids_nav or not c:
            continue
        name = it.get('name') or c['name']
        chips = [{'name': 'الكل', 'path': c['path'], 'count': cat_count.get(c['id'], 0), 'on': c['id'] == current['id'],
                  'current': c['id'] == current['id'], 'img': ''}]
        for k in kids_nav:
            kc = cat_by_path[k['path']]
            # صورة قسم من منتج انشال (كان بلا صورة حقيقية): مكانها أول منتج بالقسم
            img = kc.get('image') or ''
            if up.urlsplit(img).path not in live_images() and cat_products.get(kc['id']):
                f0 = cat_products[kc['id']][0]
                img = f0['images'][0]['src'] if f0['images'] else ''
            chips.append({'name': k.get('label') or k.get('name') or kc['name'], 'path': kc['path'], 'count': cat_count[kc['id']], 'on': kc['path'] in on,
                          'current': kc['id'] == current['id'], 'img': images.variant(img, 80, 80) if img else ''})
        rows.append({'name': name, 'chips': chips})
    for r in rows[1:]:
        for k in r['chips']:
            k['img'] = ''
    return rows


def build_listing(base_path, h1, seo, crumbs, plist, current=None, about=''):
    total = len(plist)
    pages = max(1, -(-total // PER_PAGE))
    made = []
    for page in range(1, pages + 1):
        items = [cards[p['id']] for p in plist[(page - 1) * PER_PAGE: page * PER_PAGE]]
        url = base_path + (f'page/{page}/' if page > 1 else '')
        render('shop.html', file_for(url), seo=seo_paged(seo, base_path, page, pages),
               path=url, active_menu='/shop/', h1=h1, crumbs=crumbs, items=items, total=total, page=page, pages=pages,
               per_page=PER_PAGE, page_url=lambda n: base_path + (f'page/{n}/' if n > 1 else ''),
               count_text=count_text(total, page), topcats=top_cats(current), subrows=sub_rows(current),
               search_cats=SEARCH_CATS, cat_id=current['id'] if current else None,
               about=about if page == 1 else '', body_class='page-list' + (' is-shop' if not current else ''),
               sections=sections_html() if not current and page == 1 else '',
               catalogue=desksets.CATALOGUE if current and current['id'] == desksets.CID else '',
               market_catalogue=not current,
               store=marketstore.section_html() if not current and page == 1 else '')
        made.append(url)
    return made


def build_shop():
    global SEARCH_CATS
    SEARCH_CATS = search_cat_options()
    made = []
    shop = next(p for p in pages_raw if p['path'] == '/shop/')
    about = ''
    for x in shop['parts']:
        if x[0] == 'widget' and x[1] == 'about':
            about = homepage.fold_about(optimize_imgs(relink(widget_to_html(x[1], x[2]))))
    made += build_listing('/shop/', 'كل المنتجات', shop['seo'], [('الرئيسية', '/'), ('كل المنتجات', '/shop/')],
                          products, None, about)
    for c in catalog['categories']:
        if cat_count.get(c['id'], 0) == 0:
            continue  # empty categories are 301'd (data/redirects_gsc.json)
        crumbs = [(t, p) for t, p in c['breadcrumbs']] + [(c['name'], c['path'])]
        about = f'<div class="term-description">{homepage.fold_about(relink(c["description"]))}</div>' if c['description'].strip() else ''
        made += build_listing(c['path'], c['name'], c['seo'], crumbs, cat_products[c['id']], c, about)
    return made


# ---------------------------------------------------------------- products
def norm(s):
    return re.sub(r'[\s\-_]+', ' ', (s or '')).strip().lower()


def quote_lines(title, sel_rows, var, codes=None):
    lines = ['مرحباً مدارك، أريد عرض سعر:', title] + sel_rows
    if codes:
        lines.append('كود المنتج: ' + ' · '.join(codes))
    if var and var.get('o'):
        lines.append('رقم الخيار: ' + var['o'])
    if var and SHOW_PRICES and var.get('price') is not None:
        lines.append('السعر المعروض: $' + fmt_num(var['price']))
    return lines


def fmt_num(x):
    return ('%.2f' % x).rstrip('0').rstrip('.') if x != int(x) else str(int(x))


def wa(lines):
    return f'https://wa.me/{WA_SALES}?text=' + up.quote('\n'.join(lines), safe='')


def gallery_of(p):
    out = []
    for im in p['images']:
        src = im['src']
        main = images.fit(src, 700)
        th = images.fit(src, 244)
        out.append({'full': images.local_url(src), 'main': main['url'], 'w': main['w'], 'h': main['h'],
                    'thumb': th['url'], 'tw': th['w'], 'th': th['h'], 'alt': im['alt'] or p['name']})
    return out


def product_model(p, idx):
    if p.get('sku') in OFFSET_1000:   # ما إلها طباعة بكمية قليلة، فما منوعد بالديجيتال
        p = dict(p, tabs=[dict(t, html=t['html'].replace('نطبع بالأوفست أو الديجيتال حسب الكمية، ', 'نطبع بالأوفست، ')) for t in p['tabs']])
    variable = p['type'] == 'variable' and p['form']
    pc = primary_cat(p)
    siblings = cat_products.get(pc, products) if pc else products
    pos = next((i for i, x in enumerate(siblings) if x['id'] == p['id']), None)
    prev = siblings[pos - 1] if pos else None
    nxt = siblings[pos + 1] if pos is not None and pos + 1 < len(siblings) else None
    related = [cards[by_path[r]['id']] for r in p['related'] if r in by_path and by_path[r]['id'] != p['id']][:8]
    m = {
        'id': p['id'], 'name': p['name'], 'path': p['path'], 'sku': p['sku'], 'crumbs': p['breadcrumbs'], 'code27': marketstore.product_codes(p['sku']), 'cart_img': (thumb_of(p['images'][0]['src']) if p['images'] else ''),
        'price_html': price_html(p['price'], p['type'] == 'variable'), 'short': relink(p['short']),
        'price_big': price_big(p),
        'catlinks': catlinks(p), 'gallery': gallery_of(p), 'related': related,
        'prev': {'name': prev['name'], 'path': prev['path']} if prev else None,
        'next': {'name': nxt['name'], 'path': nxt['path']} if nxt else None,
        'back': cats[pc]['path'] if pc else '/shop/',
        'tabs': [dict(t, html=clean_specs(t['html'], {r['label'].rstrip(':') for r in p.get('form') or []}) if t['id'] == 'specs' else homepage.fold_product(pdpcopy.lean(relink(t['html']), p['short'])),
                      title={'معلومات إضافية': 'المواصفات'}.get(t['title'], t['title'])) for t in p['tabs']],
        'form': None, 'sel': None,
    }
    m['tabs'] = [t for t in m['tabs'] if t['html']]
    url = SITE + p['path']
    codes = (m['code27'] or {}).get('codes') or ([p['sku']] if p.get('sku') else [])
    if variable:
        rows = p['form']
        keys = [norm(r['name']) for r in rows]
        labels = [norm(r['label']) for r in rows]
        vs = []
        for v in p['variations']:
            a = {norm(k): val for k, val in v['attrs'].items()}
            vals = []
            for k, lb in zip(keys, labels):
                vals.append(a.get(k, a.get(lb, '')))
            vimg = ''
            if v.get('image') and p['images'] and images.local_url(v['image']) != images.local_url(p['images'][0]['src']):
                vimg = images.fit(v['image'], 700)['url']
            vs.append({'a': vals, 'p': v['price'], 'o': newcodes.option_no(p['sku'], v.get('sku')), 'd': v.get('desc') or '', 'img': vimg,
                       'pb': money_short(v['price']) if v['price'] is not None else ''})
        defaults = [r['default'] for r in rows]
        # open on the cheapest complete option, so the first price a buyer sees matches «from $x»
        full = [v for v in vs if v['p'] is not None and all(v['a'])]
        if full:
            # بلا أسعار: أول خيار بترتيب الصفحة (الطقم الكامل قبل قطعه)
            rank = lambda v: [next((i for i, o in enumerate(r['options']) if o[0] == x), 99) for r, x in zip(rows, v['a'])]
            cheapest = min(full, key=(lambda v: v['p']) if SHOW_PRICES else rank)
            valid = all(any(o[0] == x for o in r['options']) for r, x in zip(rows, cheapest['a']))
            if valid:
                defaults = list(cheapest['a'])
                rows = [dict(r, default=d) for r, d in zip(rows, defaults)]
        sel = None
        if all(defaults):
            for v in vs:
                if all(x == '' or x == d for x, d in zip(v['a'], defaults)):
                    sel = v
                    break
        if not SHOW_PRICES:
            for v in vs:
                v['p'], v['pb'] = None, ''
        m['form'] = rows
        m['sel'] = sel
        m['pv_json'] = json.dumps({'rows': [r['label'] for r in rows], 'v': vs, 'title': p['name'], 'url': url, 'code': ' · '.join(codes),
                                   'phone': WA_SALES}, ensure_ascii=False).replace('</', '<\\/')
        sel_rows = [f'{r["label"]}: {next(o[1] for o in r["options"] if o[0] == d)}' for r, d in zip(rows, defaults)] if sel else []
        lines = quote_lines(p['name'], sel_rows, {'price': sel['p'], 'o': sel['o']} if sel else None, codes)
        m['quote_ready'] = bool(sel)
    else:
        lines = quote_lines(p['name'], [], None, codes)
        m['quote_ready'] = True
    m['quote_href'] = wa(lines + [url])
    m.update(buy_box(p, m))
    return m


# سطور بصندوق الشراء صار إلها مكانها بالقالب (الكود، زر الطلب)، أو عن الأسعار يلي انشالت من الموقع
_SHORT_OFF = ('.md-code', '.md-quote', '.md-hint', '.md-ptable')


# الأوزان المؤكدة بس، بالغرام حسب رقم 2027 (عمار 24 ك1: «رفع أوزان كمان ومعلومات»). التقديرات ما بتطلع للزبون
WEIGHTS = J('data/weights.json')


# الأوفست أقل شي ألف (عمار 24 ك1 2026: «الاوفسيت محطوط خيارات لكميات قليلة والتنفيذ اقل شي الف»، و«إذا في إلهم أصلا… خليهم»).
# هدول ما إلهم كمية أقل عند أي مورد. باقي الورقيات كمياتها من خيارات المنتج نفسه، وهي كميات المورد.
OFFSET_1000 = {'KART-N', 'BRO', 'ETK', 'ANT', 'DOSYA', 'TR-8027', 'TR-8031', 'TR-8033', 'TR-8063', 'TR-8034', 'TR-8035'}
BUNDLES = {'MD-OF-0005', 'MD-OF-0006'}   # باقات المطبوعات: العدد عدد الباقات


def qty_row(p):
    """أزرار الكمية: (الأزرار، المختار أول، أقل كمية). المنتج يلي إلو كميات بخياراته ما بتطلعله هالأزرار."""
    if p.get('sku') in OFFSET_1000:
        return [1000, 2000, 3000, 5000], 1000, 1000
    if p.get('sku') in BUNDLES:
        return [1, 2, 3, 5], 1, 1
    return [50, 100, 250, 500], 100, 1


def cart_qty():
    """رقم المنتج ← الكمية يلي بتنزل بالسلة من بطاقة المتجر، وأقل كمية بالسلة (غير الـ 100 العادية)."""
    out = {}
    for p in products:
        q = qty_row(p)[1]
        for r in p.get('form') or []:
            if 'كمية' in r['label'] or 'العدد' in r['label']:
                q = min(int(re.sub(r'\D', '', o[1])) for o in r['options'])
        if q > 100 or p.get('sku') in BUNDLES:
            for c in (marketstore.product_codes(p.get('sku')) or {}).get('codes') or []:
                out[c.split('-')[1]] = q
    return out


def buy_box(p, m):
    """صندوق الشراء بصفحة المنتج (خطة عمار 24 ك1): الاسم بلا كود، المواصفات بجدول، والمدة حسب مركز التنفيذ."""
    s = BeautifulSoup(m['short'] or '', 'html.parser')
    for sel in _SHORT_OFF:
        for el in s.select(sel):
            el.decompose()
    specs = []
    for li in s.select('.md-specs li'):
        b = li.find('strong')
        if b:
            lab = b.get_text(' ', strip=True).rstrip(':')
            b.extract()
            specs.append((lab, li.get_text(' ', strip=True)))
            li.decompose()
    opts = {r['label'].rstrip(':') for r in (m['form'] or [])}   # إلها أزرار اختيار فوق
    specs = [x for x in specs if x[0] not in opts]
    for ul in s.select('.md-specs'):
        if not ul.find('li'):
            ul.decompose()
    cd = m['code27'] or {}
    centres = [p['service']] if p.get('service') else cd.get('centres') or []
    g = WEIGHTS.get(((cd.get('codes') or [''])[0].split('-') + [''])[1])
    if g and not any('وزن' in x[0] for x in specs):
        specs.append(('الوزن', f'{g / 1000:.1f} كغ' if g >= 1000 else f'{g} غرام'))
    qty = any('كمية' in r['label'] or 'العدد' in r['label'] for r in (m['form'] or []))
    return {'title': marketstore.bare(m['name']), 'short': str(s).strip(), 'specs': specs, 'centres': centres, 'colours': p.get('colours') or [],
            'sec': p.get('sec') or cd.get('sec') or '', 'stock': cd.get('stock', 0), 'has_qty': qty, 'qty': qty_row(p), 'service': bool(p.get('service')),
            'crumbs': [(marketstore.bare(c[0]), c[1]) for c in m['crumbs']]}


def clean_specs(html, asked=()):
    """Attribute table -> label + value chips. A row the buyer already picks from the option buttons (asked) is left out."""
    s = BeautifulSoup(html, 'html.parser')
    rows = []
    for tr in s.select('tr'):
        th, td = tr.find('th'), tr.find('td')
        if not th or not td:
            continue
        vals = [x.get_text(' ', strip=True) for x in td.select('.term')] or [v.strip() for v in td.get_text(' ', strip=True).split(',') if v.strip()]
        rows.append((th.get_text(' ', strip=True), vals))
    if not rows:
        return html
    rows = [r for r in rows if r[0].rstrip(':') not in asked]
    if not rows:
        return ''
    out = ['<dl class="m-specs">']
    for lab, vals in rows:
        out.append(f'<div><dt>{H.escape(lab)}</dt><dd>' + ''.join(f'<span>{H.escape(v)}</span>' for v in vals) + '</dd></div>')
    out.append('</dl>')
    return ''.join(out)


def fb_id(p):
    return f"{p['sku']}_{p['id']}" if p.get('sku') else f"wc_post_id_{p['id']}"


def product_seo(p):
    """The Product schema carried the whole short description glued together (buttons included);
    use the page's meta description instead."""
    lds = []
    page_desc = None
    for t in p['seo']['tags']:
        m = re.search(r'<meta content="([^"]*)" name="description"', t) or re.search(r'name="description" content="([^"]*)"', t)
        if m:
            page_desc = H.unescape(m.group(1))
    for raw in p['seo']['ld']:
        try:
            d = json.loads(raw)
        except ValueError:
            lds.append(raw)
            continue
        graph = d.get('@graph') if isinstance(d, dict) else None
        nodes = graph if isinstance(graph, list) else [d]
        for n in nodes:
            if isinstance(n, dict) and n.get('@type') == 'Product':
                if page_desc:
                    n['description'] = page_desc
                merchant_fields(n, p)
                if not SHOW_PRICES:
                    n.pop('offers', None)
        # a product on request has no price: Google counts a Product with no offers, review or rating as an error,
        # so its page goes without the Product block until it has a price
        if isinstance(graph, list):
            d['@graph'] = [n for n in graph if not (isinstance(n, dict) and n.get('@type') == 'Product' and not n.get('offers'))]
        elif isinstance(d, dict) and d.get('@type') == 'Product' and not d.get('offers'):
            continue
        lds.append(json.dumps(d, ensure_ascii=False))
    return dict(p['seo'], ld=lds)


# Google Search Console suggestions for product pages (31 Oct 2026, Ammar: «رتب المقترحات اللي هو اقترحها … كل ما حسنا نظهر اكثر»).
# Countries we deliver to (madarek-brand: «نسلّم في سوريا وليبيا والعراق والخليج»).
SHIP_TO = ['SY', 'LY', 'IQ', 'SA', 'AE', 'KW', 'QA', 'BH', 'OM']
# Production after the design is approved: 7 to 10 days, 20 to 25 for large orders (quote terms).
HANDLING_DAYS = (7, 25)
# Syria has its own execution centre (Ammar 31 Oct: «على سوريا في مركز تنفيذ مدة 10 ايام»): made and delivered there in 7 to 10 days
HANDLING_BY_COUNTRY = {'SY': (7, 10)}
# Door to door. Libya, from /shipping/: sea from Istanbul to Misrata, «نحو أسبوعين إلى ثلاثة».
# Iraq and the Gulf, Ammar 31 Oct: «العراق 10 ايام، الخليج 25 يوم»
# Syria, from the centre to the customer, Ammar 1 Nov: «من يوم لـ 3 أيام». Shipping cost stays per quote (Ammar 1 Nov: «بيضل حسب كل عرض»).
TRANSIT_DAYS = {'SY': (1, 3), 'LY': (14, 21), 'IQ': (10, 10), **{c: (25, 25) for c in ('SA', 'AE', 'KW', 'QA', 'BH', 'OM')}}
# /return-policy/: products with the customer's name or logo are not returnable (a print fault is reprinted).
# Shipping costs are quoted per order, so no shippingRate, except Syria: free delivery (Ammar 1 Nov: «توصيل مجاني داخل سوريا خليها»),
# also said on every product page.
# عمار 23 ك1 2026: كل شي غير شامل الشحن، وبيتحسب بعرض السعر
FREE_SHIPPING = set()
RETURN_POLICY = {'@type': 'MerchantReturnPolicy', 'applicableCountry': SHIP_TO,
                 'returnPolicyCategory': 'https://schema.org/MerchantReturnNotPermitted',
                 'merchantReturnLink': SITE + '/return-policy/'}


def _days(lo, hi):
    return {'@type': 'QuantitativeValue', 'minValue': lo, 'maxValue': hi, 'unitCode': 'DAY'}


SHIPPING_DETAILS = []
for _c in SHIP_TO:
    _t = {'@type': 'ShippingDeliveryTime', 'handlingTime': _days(*HANDLING_BY_COUNTRY.get(_c, HANDLING_DAYS))}
    if _c in TRANSIT_DAYS:
        _t['transitTime'] = _days(*TRANSIT_DAYS[_c])
    _d = {'@type': 'OfferShippingDetails', 'shippingDestination': {'@type': 'DefinedRegion', 'addressCountry': _c}, 'deliveryTime': _t}
    if _c in FREE_SHIPPING:
        _d['shippingRate'] = {'@type': 'MonetaryAmount', 'value': 0, 'currency': 'USD'}
    SHIPPING_DETAILS.append(_d)


def merchant_fields(n, p):
    """brand and mpn (our code: printed-to-order products have no GTIN), return policy, shipping, condition, and the
    old price as a strikethrough price. The first UnitPriceSpecification only repeated the price with an end
    date and no start date (the validFrom warning), so it goes."""
    n.setdefault('brand', {'@type': 'Brand', 'name': 'Madarek'})
    if p.get('sku'):
        n.setdefault('mpn', newcodes.shown(p['sku']) or p['sku'])
    offers = n.get('offers')
    for o in (offers if isinstance(offers, list) else [offers] if isinstance(offers, dict) else []):
        o.pop('priceSpecification', None)
        o['itemCondition'] = 'https://schema.org/NewCondition'
        o['hasMerchantReturnPolicy'] = RETURN_POLICY
        o['shippingDetails'] = SHIPPING_DETAILS
        pr = p['price']
        if o.get('@type') == 'Offer' and p['type'] != 'variable' and pr.get('on_sale') and pr.get('regular') and pr['regular'] > (pr.get('price') or 0):
            o['priceSpecification'] = [
                {'@type': 'UnitPriceSpecification', 'price': f"{pr['price']:.2f}", 'priceCurrency': 'USD'},
                {'@type': 'UnitPriceSpecification', 'priceType': 'https://schema.org/StrikethroughPrice',
                 'price': f"{pr['regular']:.2f}", 'priceCurrency': 'USD'}]


def build_products():
    made = []
    for i, p in enumerate(products):
        m = product_model(p, i)
        pc = primary_cat(p)
        track = {'id': p['id'], 'name': p['name'], 'value': (low_price(p) or 0) if SHOW_PRICES else 0, 'fb_id': fb_id(p),
                 'category': cats[pc]['name'] if pc else ''}
        render('product.html', file_for(p['path']), seo=product_seo(p), p=m, path=p['path'], active_menu='/shop/',
               body_class='page-product', track_product=track)
        made.append(p['path'])
    return made


# ---------------------------------------------------------------- sitemaps, robots, redirects, feeds
def live_lastmods():
    lm = {}
    for f in ('lastmod-pages.xml', 'lastmod-products.xml', 'lastmod-categories.xml'):
        p = os.path.join(ROOT, 'data/base', f)
        if os.path.exists(p):
            t = open(p, encoding='utf-8').read()
            for loc, mod in re.findall(r'<loc>([^<]+)</loc>\s*<lastmod>([^<]+)</lastmod>', t):
                lm[loc] = mod
    return lm


def indexable(seo):
    return not any('noindex' in t for t in seo['tags'] if 'name="robots"' in t)


def build_sitemaps(page_paths):
    lm = live_lastmods()
    now = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S+00:00')
    head = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
            'xmlns:image="http://www.google.com/schemas/sitemap-image/1.1" '
            'xsi:schemaLocation="http://www.sitemaps.org/schemas/sitemap/0.9 http://www.sitemaps.org/schemas/sitemap/0.9/sitemap.xsd '
            'http://www.google.com/schemas/sitemap-image/1.1 http://www.google.com/schemas/sitemap-image/1.1/sitemap-image.xsd" '
            'xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')

    def url_xml(loc, mod, imgs=()):
        x = f'\t<url>\n\t\t<loc>{loc}</loc>\n\t\t<lastmod>{mod}</lastmod>\n'
        for i in imgs:
            x += f'\t\t<image:image>\n\t\t\t<image:loc>{H.escape(i)}</image:loc>\n\t\t</image:image>\n'
        return x + '\t</url>\n'

    files = {}
    # pages (home first)
    pg = {p['path']: p for p in pages_raw}
    body = ''
    order_pages = ['/'] + [p for p in page_paths if p != '/'] + ['/shop/']
    for path in order_pages:
        p = pg.get(path)
        if not p or not indexable(p['seo']):
            continue
        loc = SITE + path
        body += url_xml(loc, lm.get(loc, now))
    files['sitemap-pages.xml'] = head + body + '</urlset>\n'
    body = ''
    for p in products:
        if not indexable(p['seo']):
            continue
        loc = SITE + p['path']
        imgs = [SITE + images.local_url(i['src']) for i in p['images']]
        body += url_xml(loc, lm.get(loc, now), imgs)
    files['sitemap-products.xml'] = head + body + '</urlset>\n'
    body = ''
    for c in catalog['categories']:
        if cat_count.get(c['id'], 0) == 0 or not indexable(c['seo']):
            continue
        loc = SITE + c['path']
        body += url_xml(loc, lm.get(loc, now))
    files['sitemap-categories.xml'] = head + body + '</urlset>\n'
    idx = '<?xml version="1.0" encoding="UTF-8"?>\n<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    for name, xml in files.items():
        mods = re.findall(r'<lastmod>([^<]+)</lastmod>', xml)
        idx += f'\t<sitemap>\n\t\t<loc>{SITE}/{name}</loc>\n\t\t<lastmod>{max(mods) if mods else now}</lastmod>\n\t</sitemap>\n'
        write(os.path.join(OUT, name), xml)
    write(os.path.join(OUT, 'sitemap.xml'), idx + '</sitemapindex>\n')
    return {k: v.count('<url>') for k, v in files.items()}


def build_robots():
    # «?add-to-cart=» انشال من هون (12 ت2 2026): functions/_middleware.js صار يحوّل هالعناوين 301، ولازم Google يقدر يشوف التحويل
    write(os.path.join(OUT, 'robots.txt'),
          'User-agent: *\nDisallow: /search/\nDisallow: /en/search/\nDisallow: /tr/arama/\n\nSitemap: ' + SITE + '/sitemap.xml\n')


def build_moved():
    """data/moved.json: address of a product taken off -> its category, in every language. functions/_middleware.js reads it
    only when a page is not found (_redirects is limited to 2,000 rules, and three languages need more than that)."""
    slugs = J('data/i18n/slugs.json')
    moved = {up.unquote(a): b for a, b in off_to.items()}
    for l in i18n.LANGS:
        sl = slugs.get(l, {})
        for a, b in off_to.items():
            if sl.get(a):
                moved[up.unquote(sl[a])] = sl.get(b) or i18n.LANGS[l]['root']
    write(os.path.join(OUT, 'data/moved.json'), json.dumps(moved, ensure_ascii=False, separators=(',', ':')))
    return len(moved)


def build_redirects():
    lines = []
    seen = set()
    for src, dst in J('data/redirects_old.json') + J('data/redirects_gsc.json'):
        dst = off_to.get(dst, dst)   # not a second hop through a product or a category that was taken off
        # match both the raw UTF-8 path and the percent-encoded form browsers send
        for s in (src, up.quote(up.unquote(src), safe='/').lower(), up.quote(up.unquote(src), safe='/')):
            if s in seen or ' ' in s:
                continue
            seen.add(s)
            lines.append(f'{s} {dst} 301')
    # addresses of the site before Oct 2026 that no longer exist: search engines and old links still ask for them
    # الكتالوجات القديمة انشالت (عمار 23 ك1 2026)، والرابط القديم بيفتح كتالوج 2027 مكانه
    for src, dst in [(f'/{x}', to) for x, to in catalogs.OLD.items()] + [('/cart/', '/shop/'), ('/checkout/', '/shop/'), ('/my-account/', '/'), ('/my-account/*', '/'),
                     ('/wishlist/', '/shop/'), ('/woodmart_slider/*', '/'), ('/wp-admin/*', '/'), ('/wp-login.php', '/'),
                     ('/feed/', '/'), ('/comments/feed/', '/'), 
                     ('/sitemap_index.xml', '/sitemap.xml'), ('/page-sitemap.xml', '/sitemap-pages.xml'), ('/product-sitemap.xml', '/sitemap-products.xml'),
                     ('/product_cat-sitemap.xml', '/sitemap-categories.xml'), ('/en-sitemap.xml', '/sitemap-en.xml'), ('/tr-sitemap.xml', '/sitemap-tr.xml'),
                     ('/wp-content/uploads/*', '/media/:splat'),
                     # صور كانون التاني 2027 انتقلت لمجلد جديد مع جملة «اختر ما يمثّلك» (30 ك1): الروابط المنشورة قبل بتضل شغّالة
                     ('/media/2027/01/*', '/media/2027/02/:splat'),
                     ('/wp-sitemap.xml', '/sitemap.xml'), ('/product_tag/*', '/shop/'), ('/category/*', '/'),
                     ('/mailpoet_page-sitemap.xml', '/sitemap.xml'), ('/woodmart_slider-sitemap.xml', '/sitemap.xml'),
                     ('/shop/page/1/', '/shop/'),
                     # old addresses Search Console still reports as 404 (9 Nov 2026)
                     ('/product-category/promotional-ar/def/*', '/product-category/notebooks/'), ('/product-tag/*', '/shop/'),
                     ('/tag/*', '/'), ('/product/:slug/feed/', '/product/:slug/'), ('/product-category/:a/feed/', '/product-category/:a/'),
                     ('/product-category/:a/:b/feed/', '/product-category/:a/:b/')]:
        lines.append(f'{src} {dst} 301')
    for c in catalog['categories']:  # /page/1/ is the listing itself
        if cat_count.get(c['id'], 0):
            lines.append(f"{c['path']}page/1/ {c['path']} 301")
    # Cloudflare Pages: every rule after the first * or :placeholder counts as dynamic, and only 100 dynamic rules are
    # read. With wildcards in the middle, everything past line ~625 was silently ignored (found 9 Nov 2026).
    # So: all fixed rules first, wildcard rules last.
    dyn = [l for l in lines if '*' in l.split(' ')[0] or '/:' in l.split(' ')[0]]
    lines = [l for l in lines if l not in dyn] + dyn
    if len(dyn) > 100 or len(lines) - len(dyn) > 2000:
        raise SystemExit(f'_redirects over the Cloudflare limits: {len(lines) - len(dyn)} fixed, {len(dyn)} wildcard')
    write(os.path.join(OUT, '_redirects'), '\n'.join(lines) + '\n')
    return len(lines)


def build_headers():
    write(os.path.join(OUT, '_headers'), """https://:project.pages.dev/*
  X-Robots-Tag: noindex

/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  Strict-Transport-Security: max-age=31536000
  X-Frame-Options: SAMEORIGIN
  Permissions-Policy: interest-cohort=()

/assets/*
  Cache-Control: public, max-age=31536000, immutable

/media/*
  Cache-Control: public, max-age=2592000

/data/*
  Cache-Control: public, max-age=600
""")


# ---------------------------------------------------------------- the portal reads the catalogue from here
# Ammar, 31 Oct 2026: «لما تعدل على الموقع يتعدل على البوابة». Every build publishes /data/portal-feed.json; the
# portal reads it every few minutes and updates its catalogue (names, pictures, categories, new products).
# Prices: the site's own price lists (MD-PR, MD-FL, MD-DS, MD-AG, MD-OF and the products made on the site) are
# «site»; the supplier lists kept in the portal (MD-TR-*) are «portal». Costs and suppliers are never here.
PORTAL_SYNC = J('data/portal_sync.json')


def _price_owner(sku):
    sku = sku or ''
    if sku in PORTAL_SYNC['site_priced_codes']:
        return 'site'
    return 'portal' if any(sku.startswith(x) for x in PORTAL_SYNC['portal_priced_prefixes']) else 'site'


def _portal_code(sku, simple):
    """site code -> portal code (the portal adds -V01 to single-model gifts)."""
    if simple and re.fullmatch(r'MD-TR-\d-\d{4}', sku or ''):
        return sku + '-V01'
    return sku


def _qty_of(label):
    m = re.search(r'\d[\d,]*', label or '')
    return int(m.group(0).replace(',', '')) if m else None


def _plain(html_):
    return re.sub(r'\s+', ' ', BeautifulSoup(html_ or '', 'html.parser').get_text(' ', strip=True)).strip()


def build_portal_feed():
    # the products taken off the site stay in the feed: the portal is changed last (Ammar, 23 Dec 2026), and a code
    # missing from the feed would be switched off there at the next sync
    mems = {l: i18n.Memory(ROOT, l) for l in i18n.LANGS}
    out = []
    every = dict(by_path, **{p['path']: p for p in off_products})
    for p in products + off_products:
        if p.get('site_only'):
            continue
        simple = p['type'] != 'variable'
        model = p['sku'] or ''
        cat = primary_cat(p)
        trail = []
        c = cats.get(cat) if cat else None
        while c:
            trail.insert(0, c['name'])
            c = cats.get(c['parent']) if c['parent'] else None
        items = []
        if simple:
            pr = p['price']
            items.append({'code': _portal_code(model, True), 'options': {}, 'tiers': [] if pr.get('price') is None else
                          [{'qty': 1, 'unit': pr['price'], 'total': pr['price'], 'regular': pr.get('regular') if pr.get('on_sale') else None}]})
        else:
            qkey = next((r['name'] for r in p['form'] if 'كمية' in r['label'] or 'العدد' in r['label']), None)
            groups = {}
            for v in p['variations']:
                attrs = {k: val for k, val in v['attrs'].items()}
                q = _qty_of(attrs.pop(qkey, '')) if qkey else None
                if qkey and q is None:
                    continue
                sku = v.get('sku') or ''
                code = re.sub(r'-\d+$', '', sku) if qkey and q is not None and re.search(r'-\d+$', sku) else sku
                # some old products give every variation the same SKU (KCN): the options keep them apart
                g = groups.setdefault((code, tuple(sorted(attrs.items()))), {'code': code, 'options': attrs, 'tiers': []})
                if v.get('price') is not None:
                    qq = q or 1
                    g['tiers'].append({'qty': qq, 'unit': round(v['price'] / qq, 6), 'total': v['price'], 'regular': None})
            for g in groups.values():
                g['tiers'].sort(key=lambda t: t['qty'])
                items.append(g)
        name0 = p.get('name0') or p['name']
        names = {'ar': name0}
        for l, m in mems.items():
            t = m.get(name0)
            if t and not i18n.has_ar(t):
                names[l] = t
        row = {
            'model': model, 'name': names, 'url': SITE + p['path'], 'category': trail,
            'images': [SITE + images.local_url(i['src']) for i in p['images']],
            'summary': _plain(p.get('short0') or p['short'])[:600], 'price_owner': _price_owner(model), 'on_request': all(not it['tiers'] for it in items),
            'items': items,
        }
        # the first products (KART-N, BRO…) have no MD code: the portal has its own items for them
        # (MD-TR-6-*), so they are listed for reference and the portal leaves them alone
        row['sync'] = model.startswith('MD-')
        if not row['sync'] and model in PORTAL_SYNC.get('legacy_hint', {}):
            row['portal_hint'] = PORTAL_SYNC['legacy_hint'][model]
        if model.startswith('MD-OF-'):
            row['bundle'] = []
            for li in BeautifulSoup(p.get('short0') or p['short'], 'html.parser').select('li'):
                a = li.find('a')
                linked = every.get(a['href']) if a and a.get('href') else None
                txt = _plain(str(li))
                m = re.match(r'([\d,]+)\s+(.*)', txt)
                piece = {'name': m.group(2) if m else txt, 'qty': int(m.group(1).replace(',', '')) if m else 1,
                         'code': _portal_code(linked['sku'], linked['type'] != 'variable') if linked and linked.get('sku') else None}
                if piece['code'] and PORTAL_SYNC.get('legacy_hint', {}).get(piece['code']):
                    piece['portal_hint'] = PORTAL_SYNC['legacy_hint'][piece['code']]
                row['bundle'].append(piece)
        row['rev'] = hashlib.sha1(json.dumps(row, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:12]
        out.append(row)
    feed = {'site': SITE, 'generated_at': datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
            'commit': os.environ.get('CF_PAGES_COMMIT_SHA', '')[:12], 'currency': 'USD',
            'count': len(out), 'products': out}
    write(os.path.join(OUT, 'data/portal-feed.json'), json.dumps(feed, ensure_ascii=False, separators=(',', ':')))
    return len(out)


def build_feeds():
    """Product feeds for Meta (Commerce Manager) and Google Merchant Center, RSS 2.0 with g: fields."""
    def item(p, gid, google):
        imgs = [SITE + images.local_url(i['src']) for i in p['images']]
        pc = primary_cat(p)
        desc = BeautifulSoup(p['short'] or p.get('description') or '', 'html.parser').get_text(' ', strip=True) or p['name']
        price = low_price(p)
        if price is None:
            return ''
        x = ['<item>', f'<g:id>{H.escape(gid)}</g:id>', f'<g:title>{H.escape(p["name"][:150])}</g:title>',
             f'<g:description>{H.escape(desc[:4900])}</g:description>', f'<g:link>{SITE}{p["path"]}</g:link>',
             f'<g:image_link>{H.escape(imgs[0]) if imgs else ""}</g:image_link>']
        for extra in imgs[1:10]:
            x.append(f'<g:additional_image_link>{H.escape(extra)}</g:additional_image_link>')
        x += ['<g:availability>in stock</g:availability>', '<g:condition>new</g:condition>',
              f'<g:price>{price:.2f} USD</g:price>', '<g:brand>Madarek</g:brand>',
              '<g:identifier_exists>no</g:identifier_exists>']
        if p.get('sku'):
            x.append(f'<g:mpn>{H.escape(p["sku"])}</g:mpn>')
        if pc:
            trail = []
            c = cats[pc]
            while c:
                trail.insert(0, c['name'])
                c = cats.get(c['parent']) if c['parent'] else None
            x.append(f'<g:product_type>{H.escape(" > ".join(trail))}</g:product_type>')
        if not google:
            x.append(f'<g:item_group_id>{p["id"]}</g:item_group_id>')
        x.append('</item>')
        return '\n'.join(x)

    for name, google in (('google', True), ('meta', False)):
        items = [item(p, f'gla_{p["id"]}' if google else fb_id(p), google) for p in products]
        xml = ('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:g="http://base.google.com/ns/1.0">\n<channel>\n'
               f'<title>مطبعة مدارك — المنتجات</title>\n<link>{SITE}/shop/</link>\n<description>Madarek product feed</description>\n'
               + '\n'.join(i for i in items if i) + '\n</channel>\n</rss>\n')
        write(os.path.join(OUT, 'feeds', f'{name}.xml'), xml)


# ---------------------------------------------------------------- translated sites (/en/, /tr/)
def i18n_items():
    """Everything that gets its own URL, parents first."""
    items = [{'path': '/', 'kind': 'home'}, {'path': '/shop/', 'kind': 'shop'}, {'path': '/search/', 'kind': 'search'}]
    page_paths = {p['path'] for p in pages_raw}
    for pg in sorted(pages_raw, key=lambda p: p['path'].count('/')):
        path = pg['path']
        if pg.get('ar_only') or path in ('/', '/shop/'):
            continue
        parts = path.strip('/').split('/')
        parent = '/' + '/'.join(parts[:-1]) + '/' if len(parts) > 1 else None
        items.append({'path': path, 'kind': 'page', 'name': pg['title'].replace('\u200b', '').strip(),
                      'parent': parent if parent in page_paths else None})
    depth = {}
    for c in catalog['categories']:
        d, x = 0, c
        while x['parent'] and x['parent'] in cats:
            d += 1
            x = cats[x['parent']]
        depth[c['id']] = d
    for c in sorted(catalog['categories'], key=lambda c: depth[c['id']]):
        if cat_count.get(c['id'], 0) == 0:
            continue
        parent = cats[c['parent']]['path'] if c['parent'] in cats else None
        items.append({'path': c['path'], 'kind': 'cat', 'name': c['name'], 'parent': parent})
    for p in products:
        items.append({'path': p['path'], 'kind': 'product', 'name': p['name'], 'sku': p.get('sku') or ''})
    return items


def build_i18n(ar_paths):
    langs = list(i18n.LANGS)
    mems = {l: i18n.Memory(ROOT, l) for l in langs}
    pm = i18n.PathMap(ROOT)
    items = i18n_items()
    for l in langs:
        pm.assign(l, items, mems)
    pm.save()
    stats = {}
    over = i18n.load_overrides(ROOT)
    trs = {l: i18n.Translator(l, mems[l], pm, over) for l in langs}
    done = {l: [] for l in langs}
    for ar in ar_paths:
        src = file_for(ar)
        if not os.path.exists(src):
            continue
        alts = {'ar': ar}
        for l in langs:
            lp = pm.lang_path(ar, l)
            if lp:
                alts[l] = lp
        html = open(src, encoding='utf-8').read()
        write(src, i18n.add_alternates(html, alts) if len(alts) > 1 else html)
        for l in langs:
            if l not in alts:
                continue
            # the articles and the city service pages are Arabic only for now, so their lists stay off the translated pages
            write(file_for(alts[l]), trs[l].page(re.sub(r'<section class="(?:art-hub|mdk g-sec loc-svc)">.*?</section>', '', html, flags=re.S), ar, alts))
            done[l].append((ar, alts[l]))
    for l in langs:
        tr = trs[l]
        html404 = open(os.path.join(OUT, '404.html'), encoding='utf-8').read()
        write(os.path.join(OUT, l, '404.html'), tr.page(html404, '/404', {}))
        build_i18n_index(l, tr, pm)
        build_i18n_sitemap(l, pm, done[l])
        stats[l] = {'pages': len(done[l]), 'missing': mems[l].save_missing(ROOT), 'bad_marks': len(mems[l].bad)}
    return stats


def build_i18n_index(lang, tr, pm):
    idx = search_index()
    rows = []
    for r in idx['p']:
        u = pm.lang_path(r['u'], lang)
        if not u:
            continue
        r = dict(r, u=u)
        for k in ('n', 'a', 'cn'):
            t = tr.text(r[k])
            r[k] = r[k] if t is None else t
        r['h'] = tr.html_fragment(r['h'])
        rows.append(r)
    cl = {}
    for cid, (name, path) in idx['c'].items():
        lp = pm.lang_path(path, lang)
        if lp:
            t = tr.text(name)
            cl[cid] = [t if t is not None else name, lp]
    write(os.path.join(OUT, lang, 'data/catalog.json'),
          json.dumps({'p': rows, 'c': cl, 'd': idx['d']}, ensure_ascii=False, separators=(',', ':')))


def build_i18n_sitemap(lang, pm, done):
    now = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S+00:00')
    noindex = {'/search/'}
    body = ''
    for ar, lp in done:
        if ar in noindex or re.search(r'/page/\d+/$', up.unquote(ar)):
            continue
        p = by_path.get(ar)
        imgs = [SITE + images.local_url(i['src']) for i in p['images']] if p else []
        body += f'\t<url>\n\t\t<loc>{SITE}{up.quote(lp, safe="/")}</loc>\n\t\t<lastmod>{now}</lastmod>\n'
        for i in imgs:
            body += f'\t\t<image:image>\n\t\t\t<image:loc>{H.escape(i)}</image:loc>\n\t\t</image:image>\n'
        body += '\t</url>\n'
    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
           'xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n' + body + '</urlset>\n')
    write(os.path.join(OUT, f'sitemap-{lang}.xml'), xml)
    idx_path = os.path.join(OUT, 'sitemap.xml')
    idx = open(idx_path, encoding='utf-8').read()
    idx = idx.replace('</sitemapindex>', f'\t<sitemap>\n\t\t<loc>{SITE}/sitemap-{lang}.xml</loc>\n\t\t<lastmod>{now}</lastmod>\n\t</sitemap>\n</sitemapindex>')
    write(idx_path, idx)


# ---------------------------------------------------------------- main
def main():
    global ASSETS
    if os.path.isdir(OUT):
        for name in os.listdir(OUT):
            if name == 'media' and NO_MEDIA:
                continue
            p = os.path.join(OUT, name)
            shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
    os.makedirs(OUT, exist_ok=True)
    ASSETS = build_assets()
    localpages.SHOW_PRICES = SHOW_PRICES
    localpages.setup(catalog, pages_raw, CONTACTS)
    pages_raw.extend(load_articles())
    pages_raw.extend(localpages.pages())
    made_pages = build_pages()
    made_shop = build_shop()
    made_products = build_products()
    render('search.html', os.path.join(OUT, 'search/index.html'),
           seo={'title': 'البحث | مطبعة مدارك', 'tags': ['<meta name="robots" content="noindex, follow">'], 'ld': []},
           path='/search/', body_class='search-page')
    render('404.html', os.path.join(OUT, '404.html'),
           seo={'title': 'الصفحة غير موجودة | مطبعة مدارك', 'tags': ['<meta name="robots" content="noindex, follow">'], 'ld': []},
           path='/404', body_class='error404')
    write(os.path.join(OUT, 'data/catalog.json'), json.dumps(search_index(), ensure_ascii=False, separators=(',', ':')))
    print('market store:', marketstore.write_store(OUT, products, thumb_of), 'items')
    sm = build_sitemaps(made_pages)
    langs = build_i18n(made_pages + made_shop + made_products + ['/search/'])
    if not SHOW_PRICES:
        import noprice
        print('prices stripped (pages changed, pages still with a price):', noprice.strip_dist(OUT))
    if not SHOW_LIBYA_CATALOGUE:
        print('Libya catalogue hidden (pages changed, pages still showing it):', hidden.hide_libya_pages(OUT))
    # the US company's own English page (Ammar, 17 Dec 2026): written last so nothing above rewrites it
    globalpage.build(OUT, SITE)
    build_moved()
    # أجوبة جاهزة لـ Google ولأدوات الذكاء (عمار 19 ك1 2026، SEO وAEO وGEO): بعد الترجمة، فالجواب نفس يلي على الصفحة
    nfaq = answers.add_faq_dist(OUT)
    nllms = answers.build_llms(OUT, SITE)
    build_robots()
    nred = build_redirects()
    build_headers()
    build_feeds()
    build_portal_feed()
    nimg = images.export(OUT, copy_media=not NO_MEDIA)
    if not SHOW_LIBYA_CATALOGUE:
        print('Libya catalogue files left out:', hidden.drop_libya_files(OUT))
    print('old catalogues left out:', hidden.drop_old_pdfs(OUT))
    if marketstore.LIBYA_STOCK_SOON:
        print('Libya centre photos left out:', hidden.drop_libya_stock(OUT))
    print(f'pages {len(made_pages)} · listing pages {len(made_shop)} · products {len(made_products)} · '
          f'sitemaps {sm} · redirects {nred} · images {nimg} · languages {langs} · faq (pages, questions) {nfaq} · llms.txt links {nllms}')


ASSETS = {}
if __name__ == '__main__':
    main()
