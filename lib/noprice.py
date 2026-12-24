"""Take the written prices out of the built pages (Ammar 9 Dec 2026: «شيل الأسعار من الموقع», «الموقع كله»).

Runs over dist/ after the three languages are written, so the translations are not touched: the price columns
leave the option tables, and a sentence that states a dollar amount leaves the text, the meta description and the
JSON-LD description. Feeds (xml, json) are not HTML and keep their numbers.
"""
import os, re
from bs4 import BeautifulSoup

PRICE = re.compile(r'\$\s?\d|\d\s?\$')
CELL = re.compile(r'^\s*(?:\$\s?[\d,]+(?:\.\d+)?|[\d,]+(?:\.\d+)?\s?\$|[-–—])?\s*$')
TABLE = re.compile(r'<table\b.*?</table>', re.S)
HARD = '<>"\n'
ENDS = '.؟!?'


INLINE = re.compile(r'</?(?:bdi|strong|b|em|i|span|small|u)(?:\s[^<>]*)?>')
OPENS = re.compile(r'<(/?)(bdi|strong|b|em|i|span|small|u)\b')


def _span(html, m, pos, through):
    """The sentence around one price: [a, b). With `through`, inline tags (<bdi>, <strong>...) do not end it."""
    a, labeled = m.start(), False
    while a > pos:
        ch = html[a - 1]
        if ch == '>' and through:
            lt = html.rfind('<', pos, a)
            if lt >= 0 and INLINE.fullmatch(html, lt, a):
                a = lt
                continue
            break
        if ch in HARD:
            break
        if ch == '·' and ':' in html[a:m.start()]:  # «رقم الخيار: X · سعر القطعة: $y»: only that part goes
            a -= 1
            while a > pos and html[a - 1] == ' ':
                a -= 1
            labeled = True
            break
        if ch in ENDS and not (ch == '.' and html[a:a + 1].isdigit()):
            break
        a -= 1
    b, n = m.end(), len(html)
    while b < n:
        ch = html[b]
        if ch == '<' and through:
            t = INLINE.match(html, b)
            if t:
                b = t.end()
                continue
            break
        if ch in HARD:
            break
        if ch == '·' and labeled:
            if html[a] == ' ':
                a += 1   # the separator that stays keeps its space
            break
        if ch in ENDS and not (ch == '.' and html[b + 1:b + 2].isdigit()):
            b += 1
            break
        b += 1
    return a, b


def _balanced(cut):
    depth = 0
    for t in OPENS.finditer(cut):
        depth += -1 if t.group(1) else 1
        if depth < 0:
            return False
    return depth == 0


def _sentences(html):
    """Drop each sentence that states a dollar amount, inside one text run or one attribute value. A price set in its
    own inline tag («يبدأ من <bdi>$5</bdi> للألف») takes its whole sentence with it, not only the figure."""
    out, pos = [], 0
    for m in PRICE.finditer(html):
        if m.start() < pos:
            continue
        a, b = _span(html, m, pos, True)
        if not _balanced(html[a:b]):
            a, b = _span(html, m, pos, False)
        out.append(html[pos:a])
        pos = b
    out.append(html[pos:])
    return ''.join(out)


def _table(m):
    src = m.group(0)
    if not PRICE.search(src):
        return src
    t = BeautifulSoup(src, 'html.parser')
    rows = t.find_all('tr')
    body = [r for r in rows if r.find('td')]
    width = max((len(r.find_all(['td', 'th'])) for r in rows), default=0)
    drop = []
    for i in range(width):
        cells = [r.find_all(['td', 'th'])[i] for r in body if len(r.find_all(['td', 'th'])) > i]
        texts = [c.get_text(' ', strip=True) for c in cells]
        if texts and all(PRICE.search(x) or CELL.match(x) for x in texts) and any(PRICE.search(x) for x in texts):
            drop.append(i)
    if not drop:
        return src
    if len(drop) >= width - 0 or width - len(drop) < 1:
        return ''
    for r in rows:
        cells = r.find_all(['td', 'th'])
        if len(cells) != width:
            continue  # a row with merged cells stays as it is
        for i in reversed(drop):
            cells[i].decompose()
    return str(t)


EMPTY = [(re.compile(r'<(bdi|strong|b|em|span|small)>\s*</\1>'), ''),
         (re.compile(r'<(p|li)(?:\s[^<>]*)?>\s*</\1>'), ''),
         (re.compile(r'<h3(?:\s[^<>]*)?>[^<]*</h3>\s*(?=<h[23][\s>])'), ''),   # a question whose whole answer was a price
         (re.compile(r' +([.،,])'), r'\1')]


def _tidy(html):
    """What a removed sentence leaves behind: empty inline tags, empty paragraphs, a question left without its answer."""
    for rx, to in EMPTY[:3]:
        html = rx.sub(to, html)
    return html


def strip_html(html):
    if not PRICE.search(html):
        return html
    html = TABLE.sub(_table, html)
    return _tidy(_sentences(html))



# Wording that promises a shown price (Ammar 9 Dec 2026: no prices on the site). Applied to the built pages by language,
# so the translation keys stay as they are. Order matters: the longer phrase first. An empty replacement drops the sentence.
PHRASES = {
    'ar': [
        # بعد اختصار الكتابات (24 ك1): نفس الوعود بلا كلمات الربط
        (r'(?:كذلك |علاوة على ذلك، )?يظهر السعر مباشرة عند اختيار [^.<]*\.\s?', ''),
        (r'<h3[^>]*>كيف نحدد الأسعار؟</h3>', '<h3>كيف تحصل على السعر؟</h3>'),
        (r'(?:في الواقع، )?يظهر لكل منتج سعر يبدأ من أقل كمية متاحة\. بينما تتغير الأسعار حسب الكمية وطريقة الطباعة وبلد التسليم\. لذلك نرسل', 'السعر حسب الكمية وطريقة الطباعة وبلد التسليم. أرسل طلبك ونرسل'),
        (r'سعرها مناسب للكميات الكبيرة', 'تناسب الكميات الكبيرة'),
        (r'، وبيطلع السعر مباشرة', '، ونرسل لكم عرض السعر'),
        (r'سعر النسخة = الغلاف \+ الإضافات المختارة\.\s?', ''),
        # جمل بتحكي عن سعر معروض وهو انشال (جولة 24 ك1)
        (r'السعر للقطعة دون طباعة الشعار\.\s?(?=نسعّر)', ''),
        (r'سعر الطقم الواحد للكمية 100 طقم وأكثر، دون طباعة الشعار والشحن', 'للكمية 100 طقم وأكثر'),
        (r'بهوية وحدة وبسعر واحد', 'بهوية واحدة'),
        (r'السعر للباقة كاملة[،]? شامل', 'الباقة تشمل'),
        (r'جدول الكميات والأسعار', 'الكميات المتاحة'),
        (r'الأسعار بالدولار للمنتج دون طباعة الشعار، ولا تشمل الضريبة والشحن\.\s?', ''),
        (r'الأسعار بالدولار(?: للقطعة،)? وتشمل الطباعة حسب المواصفات، ولا تشمل التصميم والضريبة والشحن\.\s?', ''),
        (r'اختر الخيار من القائمة لمعرفة سعره\.\s?', ''),
        (r'(?:كذلك|علاوة على ذلك،) يظهر السعر مباشرة عند اختيار [^.<]*\.\s?', ''),
        (r'السعر للكمية كاملة، دون الشحن\.\s?', ''),
        (r'الأرقام بالجدول هي سعر الكمية كاملة[^.<]*\.\s?', ''),
        (r'في الواقع، يظهر لكل منتج سعر يبدأ من أقل كمية متاحة\. بينما تتغير', 'تتغير'),
        (r' وجدول الأسعار الكامل', ''),
        (r'الأكواد والكميات والأسعار لكل خيار', 'الأكواد والكميات لكل خيار'),
        (r'كود كل خيار وسعره', 'كود كل خيار'),
        (r'لا، السعر المعروض للقطعة دون الشعار\. لذلك نسعّر', 'نسعّر'),
        (r'بأسعار واضحة وكود لكل منتج', 'وكود لكل منتج'),
        (r'ولكل منتج سعر واضح وكود', 'ولكل منتج كود'),
        (r'منتجات دعائية مطبوعة بأسعار واضحة', 'منتجات دعائية مطبوعة بشعارك'),
        (r'،? بأسعار واضحة وشحن', ' وشحن'),
        (r'أسعار واضحة لكل منتج، وعروض أسعار سريعة', 'عروض أسعار سريعة'),
        (r'\. أسعار واضحة وشحن إلى', '. شحن إلى'),
        (r'الخيارات والأسعار', 'الخيارات'),
        # what was still promising a price on the home, shop and city pages (22 Dec 2026)
        (r'(?<=منتج) بأسعار واضحة، وشحن', '، وشحن'),
        (r' بأسعار واضحة وأكواد سهلة الطلب', ' بأكواد سهلة الطلب'),
        (r' بأسعار واضحة(?=[.،])', ''),
        (r'أسعار واضحة لكل منتج في', 'كود لكل منتج في'),
        (r'، وكود تطلب به\.', '، تطلب به.'),
        (r'سعراً (?:واضحاً )?(?:بالدولار )?وكوداً', 'كوداً'),
        (r'ولكل منتج فيها سعر وكود واضحان', 'ولكل منتج فيها كود'),
        (r'ولكل منتج سعر وكود واضحان', 'ولكل منتج كود'),
        (r'لكل منتج في الموقع سعر وكود', 'لكل منتج في الموقع كود'),
        (r'لا، الأسعار في المتجر بالدولار ولا تشمل الشحن والضريبة\. لذلك نحسبها ونوضحها', 'نوضح الشحن والضريبة'),
        (r'الأسعار في المتجر (?:بالدولار )?(?:و)?لا تشمل الشحن[،.] لذلك نحسب(?:ه ونوضحه| الشحن إلى مصراتة ونوضحه| تكلفة الشحن إلى مدينتك ونوضحها)', 'نحسب الشحن إلى مدينتك ونوضحه'),
    ],
    'en': [
        # بعد اختصار الكتابات (24 ك1)
        (r'The price shows as soon as you choose [^.<]*\.\s?', ''),
        (r'How do we set prices\?', 'How do you get a price?'),
        (r'Each product shows a price starting from the smallest quantity\. Prices change with quantity, print method and delivery country\. So we send', 'The price depends on quantity, print method and delivery country. Send us your request and we send'),
        (r'affordably priced for large quantities', 'well suited to large quantities'),
        (r'and quantity for an instant price\.', 'and quantity, and we send you a quote.'),
        (r'Price per copy = cover \+ selected add-ons\.\s?', ''),
        (r' at clear prices(?=[.,])', ''),
        # جمل بتحكي عن سعر معروض وهو انشال (جولة 24 ك1)
        (r'Price per piece without logo printing\.\s?(?=We price)', ''),
        (r'Price per set for ([^.<]*? sets or more), excluding logo printing and shipping', 'For \\1'),
        (r'in one identity at one price', 'in one identity'),
        (r'Price for the full bundle, including', 'The bundle includes'),
        (r'the quantity and price table', 'the available quantities'),
        (r'(?:Prices are in USD|USD prices) per product without logo printing, excluding tax and shipping\.\s?', ''),
        (r'USD prices include printing as specified, excluding design, tax and shipping\.\s?', ''),
        (r'Prices are in USD per piece[^.<]*\.\s?', ''),
        (r'Select an option to see its price\.\s?', ''),
        (r'Choose (?:the size|specifications and quantity) at the top for an instant price\.\s?', ''),
        (r'Prices are for the full quantity, excluding shipping\.\s?', ''),
        (r'Table figures are USD prices[^.<]*\.\s?', ''),
        (r'Option codes and the full price table are in the Options and Prices tab', 'Option codes are in the Options tab'),
        (r'the codes, quantities and prices for each option', 'the codes and quantities for each option'),
        (r'the code and price of each option', 'the code of each option'),
        (r' at clear prices, with a code for each product', ', with a code for each product'),
        (r', each with a clear price and a code', ', each with a code'),
        (r'Printed Promotional Products at Clear Prices', 'Printed Promotional Products with Your Logo'),
        (r'Clear prices; shipping', 'Shipping'),
        (r'Clear USD prices and a code for every item', 'A code for every item'),
        (r'Options and [Pp]rices', 'Options'),
        (r'Each has a clear price and an order code', 'Each has an order code'),
        (r'Clear prices, WhatsApp quotes', 'WhatsApp quotes'),
        (r'Clear USD prices and minimum quantities', 'Minimum quantities'),
        (r'USD prices, quotes on WhatsApp', 'Quotes on WhatsApp'),
        (r' (?:Clear )?USD prices\.(?=["<])', ''),
        (r'Clear prices for every product in', 'A code for every product in'),
        (r', plus a code to quote when you order\.', ', to quote when you order.'),
        (r'(shows|has) a (?:clear )?(?:USD )?price and (a )?code', r'\1 a code'),
        (r'with clear prices and order codes', 'with order codes'),
        (r'(?:,| and) giving a wide range at clear prices', ', giving a wide range'),
        (r' at clear prices(?=[.,])', ''),
        (r'No\. Store prices are in USD and do not include shipping or tax, so we calculate them and show them', 'We calculate shipping and tax and show them'),
        (r'Shop prices (?:are in USD and )?exclude shipping(?:\. We|, so we) calculate', 'We calculate'),
    ],
    'tr': [
        # بعد اختصار الكتابات (24 ك1)
        (r'(?:Adedi seçtiğinizde fiyat hemen görünür|Üstte [^.<]*? seçince fiyat anında görünür)\.\s?', ''),
        (r'; fiyat anında görünür\.', '; teklifi size gönderelim.'),
        (r'Fiyatları nasıl belirliyoruz\?', 'Fiyat nasıl alınır?'),
        (r'Her üründe en küçük adetten başlayan bir fiyat görünür\. Fiyatlar adede, baskı yöntemine ve teslimat ülkesine göre değişir\. Bu yüzden', 'Fiyat adede, baskı yöntemine ve teslimat ülkesine göre değişir. Talebinizi gönderin,'),
        (r'Fiyatı büyük adetler için uygundur', 'Büyük adetler için uygundur'),
        (r'Adet fiyatı = kapak \+ seçilen ilaveler\.\s?', ''),
        (r' net fiyatlarla sunuyoruz', ' sunuyoruz'),
        # جمل بتحكي عن سعر معروض وهو انشال (جولة 24 ك1)
        (r'Adet fiyatı logo baskısız geçerlidir\.\s?(?=Baskı)', ''),
        (r'set ve üzeri için set başına fiyat; logo baskısı ve kargo hariç', 'set ve üzeri için geçerlidir'),
        (r'tek kimlikte ve tek fiyatla', 'tek kimlikte'),
        (r'Paketin tamamı için fiyat; tasarım dahil', 'Pakete tasarım dahildir'),
        (r'Paketin tamamı için fiyat; tasarım ve Libya'+chr(39)+r'ya kara yolu sevkiyatı dahil', "Pakete tasarım ve Libya'ya kara yolu sevkiyatı dahildir"),
        (r'Adet ve fiyat tablosu', 'Mevcut adetler'),
        (r'Fiyatlar logo baskısız, ürün başına (?:dolar cinsindendir|dolardır); vergi ve kargo hariç\.\s?', ''),
        (r'Fiyatlar dolar cinsindendir, özelliklere göre baskıyı kapsar; tasarım, vergi ve kargo hariç\.\s?', ''),
        (r'Fiyatlar adet başına dolar cinsindendir;[^.<]*\.\s?', ''),
        (r'Fiyat için listeden seçeneği seçin\.\s?', ''),
        (r'Üstte (?:boyutu|özellikleri ve adedi) seçince fiyat anında görünür\.\s?', ''),
        (r'Fiyat tüm adet içindir, kargo hariç\.\s?', ''),
        (r'Tablodaki rakamlar,[^.<]*\.\s?', ''),
        (r'Seçenek kodları ve tam fiyat tablosu sayfa altındaki «Seçenekler ve fiyatlar» sekmesindedir', 'Seçenek kodları sayfa altındaki «Seçenekler» sekmesindedir'),
        (r'her seçenek için kod, adet ve fiyat var', 'her seçenek için kod ve adet var'),
        (r'her seçeneğin kodunu ve fiyatını gösteriyoruz', 'her seçeneğin kodunu gösteriyoruz'),
        (r'; net fiyatlar ve her ürün için bir kod', '; her ürün için bir kod'),
        (r'her biri net fiyat ve koda sahiptir', 'her biri bir koda sahiptir'),
        (r'Net Fiyatlı Baskılı Promosyon Ürünleri', 'Logonuzla Baskılı Promosyon Ürünleri'),
        (r'Net fiyatlar; ', ''),
        (r'Net fiyatlar, bölgeye sevkiyat', 'Bölgeye sevkiyat'),
        (r'Net fiyatlar, ', ''),
        (r'Seçenekler ve [fF]iyatlar', 'Seçenekler'),
        (r'Her ürünün net fiyatı ve sipariş kodu var', 'Her ürünün sipariş kodu var'),
        (r'Her ürün için net fiyat ve ürün kodu', 'Her ürün için ürün kodu'),
        (r'net fiyatlı, kodla sipariş edilen', 'kodla sipariş edilen'),
        (r'her ürün için net fiyat ve sipariş verebileceğiniz bir kod', 'her ürün için sipariş verebileceğiniz bir kod'),
        (r'(ürünün) (?:net )?(?:dolar |bir )?fiyatı ve kodu', r'\1 kodu'),
        (r'(ürünün) net bir fiyatı ve kodu', r'\1 kodu'),
        (r' net fiyatla(?= sunuyoruz)', ''),
        (r'net fiyatlarla geniş', 'geniş'),
        (r'Hayır, mağaza fiyatları dolardır; kargo ve vergi hariç[^.<]*\.\s?', ''),
        (r'Mağaza fiyatları dolardır, kargo hariç\.\s?', ''),
    ],
}
PHRASES = {k: [(re.compile(a), b) for a, b in v] for k, v in PHRASES.items()}


def reword(html, lang):
    for rx, to in PHRASES[lang]:
        html = rx.sub(to, html)
    return html

def strip_dist(out):
    changed = left = 0
    for base, _, files in os.walk(out):
        if os.sep + 'media' in base:
            continue
        for f in files:
            if not f.endswith('.html'):
                continue
            p = os.path.join(base, f)
            s = open(p, encoding='utf-8').read()
            rel = os.path.relpath(p, out).split(os.sep)[0]
            n = strip_html(s)
            w = reword(n, rel if rel in ('en', 'tr') else 'ar')
            n = _tidy(w) if w != n else n
            if n != s:
                open(p, 'w', encoding='utf-8').write(n)
                changed += 1
            if PRICE.search(n):
                left += 1
    return changed, left
