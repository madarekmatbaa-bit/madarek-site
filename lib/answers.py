"""أجوبة جاهزة لمحركات البحث والذكاء (عمار 19 ك1 2026: «بدي ظبط هدول» عن SEO وAEO وGEO).

- FAQPage: كل قسم أسئلة بالصفحة (h3 سؤال وبعده p جواب) بينكتب JSON-LD من نفس النص الظاهر، بعد تشيل الأسعار وتترجم الصفحة،
  فالجواب بالبيانات هو نفسه يلي بيشوفه الزبون وبلغة الصفحة.
- llms.txt: ملخص الشركة وأهم الصفحات لأدوات الذكاء (ChatGPT وClaude وPerplexity)، من عناوين الصفحات نفسها.
"""
import html as H
import json
import os
import re

# عنوان قسم الأسئلة بلغات الموقع
MARK = re.compile(r'أسئلة|Questions|FAQ|Soru', re.I)
SECTION = re.compile(r'<section\b[^>]*>(.*?)</section>', re.S)
PAIR = re.compile(r'<h3\b[^>]*>(.*?)</h3>\s*<p\b[^>]*>(.*?)</p>', re.S)
TAG = re.compile(r'<[^>]+>')
LANG = re.compile(r'<html[^>]*\blang="([a-zA-Z-]+)"')
CANON = re.compile(r'<link[^>]*href="([^"]+)"[^>]*rel="canonical"|<link[^>]*rel="canonical"[^>]*href="([^"]+)"')


def text(s):
    return re.sub(r'\s+', ' ', H.unescape(TAG.sub('', s))).strip()


def pairs(html):
    out = []
    for sec in SECTION.findall(html):
        head = re.search(r'<h2\b[^>]*>(.*?)</h2>', sec, re.S)
        eyebrow = re.search(r'class="mdk-eyebrow"[^>]*>(.*?)<', sec, re.S)
        if not (head and MARK.search(text(head.group(1)))) and not (eyebrow and MARK.search(eyebrow.group(1))):
            continue
        for q, a in PAIR.findall(sec):
            q, a = text(q), text(a)
            if q and a and (q.endswith('؟') or q.endswith('?')):
                out.append((q, a))
    return out


def faq_ld(html):
    qa = pairs(html)
    if len(qa) < 2:
        return None
    lang = LANG.search(html)
    canon = CANON.search(html)
    url = (canon.group(1) or canon.group(2)) if canon else None
    d = {'@context': 'https://schema.org', '@type': 'FAQPage',
         'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in qa]}
    if url:
        d['@id'] = url + '#faq'
        d['url'] = url
    if lang:
        d['inLanguage'] = lang.group(1)
    return d


def add_faq(html):
    if '"FAQPage"' in html or '</head>' not in html:
        return html, False
    d = faq_ld(html)
    if not d:
        return html, False
    tag = '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False).replace('</', '<\\/') + '</script>'
    return html.replace('</head>', tag + '</head>', 1), True


def add_faq_dist(out_dir):
    """بيمرق على كل صفحات dist. بيرجّع (صفحات انضافلها، مجموع الأسئلة)."""
    pages = questions = 0
    for root, _, files in os.walk(out_dir):
        for f in files:
            if not f.endswith('.html'):
                continue
            p = os.path.join(root, f)
            with open(p, encoding='utf-8') as fh:
                html = fh.read()
            if 'noindex' in html[:html.find('</head>')]:
                continue
            new, done = add_faq(html)
            if done:
                with open(p, 'w', encoding='utf-8') as fh:
                    fh.write(new)
                pages += 1
                questions += len(pairs(html))
    return pages, questions


# ---------------------------------------------------------------- llms.txt

INTRO = """# مطبعة مدارك (Madarek Matbaa)

> مطبعة مدارك شركة طباعة وهدايا دعائية تأسست عام 2020. تطبع الهدايا الدعائية وهدايا الشركات بشعار الجهة، والمطبوعات التجارية (كروت، بروشورات، دفاتر وأجندات، أكياس ورقية، ستيكرات)، والأعلام والرول أب، والملابس والتيشيرتات، وعلب الهدايا، ودروع التكريم. تنتج في مراكزها في سوريا (ريف دمشق) وتركيا (إسطنبول) وليبيا والصين، وتشحن إلى سوريا وليبيا والعراق ودول الخليج.

Madarek Matbaa is a printing house for promotional products and corporate gifts with the client's logo, commercial printing, flags, apparel, gift boxes and award plaques. Founded 2020. Production centres in Syria (Damascus countryside), Turkey (Istanbul), Libya and China; ships to Syria, Libya, Iraq and the Gulf states. More than 1,200 products with product codes on the website.

## Facts

- الموقع: https://www.madarekmatbaa.com (عربي، وEnglish على /en/، وTürkçe على /tr/)
- مكتب سوريا: المنطقة الحرة، كفرسوسة، دمشق. واتساب المبيعات سوريا: +963 980 243 748
- مكتب تركيا: Davutpaşa Cad. Kazım Dinçol San. Sit. No: 81/73، Zeytinburnu، İstanbul
- ليبيا والعراق والخليج: واتساب +90 551 005 90 96
- البريد: sales@madarekmatbaa.com
- مدة التنفيذ: من 7 إلى 10 أيام بعد اعتماد التصميم، ومن 20 إلى 25 يوماً للطلبيات الكبيرة. الدفع: 50% للبدء والباقي عند التجهيز.
- عرض السعر: عبر واتساب، مع نموذج تصميم للموافقة قبل التنفيذ.
"""

SECTIONS = [
    ('Markets and cities', lambda p: p.startswith('/markets/') and p.count('/') <= 4),
    ('Printing services by city', lambda p: p.startswith('/markets/') and p.count('/') > 4),
    ('Guides', lambda p: p.startswith('/print-tips/')),
    ('Company', lambda p: p in ('/about-us/', '/contact-us/', '/shipping/', '/return-policy/', '/terms/', '/privacy-policy/', '/global/')),
    ('Product categories', lambda p: p.startswith('/product-category/')),
]
TITLE = re.compile(r'<title>(.*?)</title>', re.S)
DESC = re.compile(r'<meta content="([^"]*)" name="description"')


def build_llms(out_dir, site, sitemaps=('page-sitemap.xml', 'product_cat-sitemap.xml')):
    from urllib.parse import unquote, urlparse
    urls = []
    for sm in sitemaps:
        p = os.path.join(out_dir, sm)
        if os.path.exists(p):
            urls += re.findall(r'<loc>([^<]+)</loc>', open(p, encoding='utf-8').read())
    rows = {name: [] for name, _ in SECTIONS}
    for u in urls:
        path = unquote(urlparse(u).path)
        f = os.path.join(out_dir, path.strip('/'), 'index.html')
        if not os.path.exists(f):
            continue
        html = open(f, encoding='utf-8').read(20000)
        t = TITLE.search(html)
        d = DESC.search(html)
        if not t:
            continue
        line = f'- [{text(t.group(1))}]({u})' + (f': {H.unescape(d.group(1))}' if d else '')
        for name, ok in SECTIONS:
            if ok(path):
                rows[name].append(line)
                break
    body = INTRO + ''.join(f'\n## {name}\n\n' + '\n'.join(r) + '\n' for name, r in rows.items() if r)
    with open(os.path.join(out_dir, 'llms.txt'), 'w', encoding='utf-8') as fh:
        fh.write(body)
    return sum(len(r) for r in rows.values())
