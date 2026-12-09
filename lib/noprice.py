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
        # الجولة التانية (عمار 9 ك1: «الاسعار لساتها على الموقع»): مبالغ مكتوبة بالحروف بالمقالات، وجمل بتوعد بسعر ظاهر.
        (r'اختر المواصفات واعرف السعر', 'اختر المواصفات واطلب عرض سعر'),
        (r'منتج بأسعار واضحة، وشحن', 'منتج، وشحن'),
        (r'أسعار واضحة لكل منتج في ', 'كود لكل منتج في '),
        (r'، وكود تطلب به', ' تطلب به'),
        (r'نعرض لكل منتج سعراً(?: واضحاً)?(?: بالدولار)? وكوداً', 'نعرض لكل منتج كوداً'),
        (r'تجد في المتجر سعراً وكوداً لكل منتج', 'تجد في المتجر كوداً لكل منتج'),
        (r'لا، الأسعار في المتجر بالدولار ولا تشمل الشحن والضريبة\. لذلك نحسبها', 'نحسب الشحن والضريبة'),
        (r'الأسعار في المتجر بالدولار ولا تشمل الشحن\. لذلك نحسب', 'نحسب'),
        (r'الأسعار في المتجر لا تشمل الشحن، لذلك نحسبه ونوضحه', 'نحسب الشحن ونوضحه'),
        (r'الأسعار في المتجر لا تشمل الشحن\. لذلك نحسب', 'نحسب'),
        (r'ولكل منتج( فيها)? سعر وكود واضحان', r'ولكل منتج\1 كود واضح'),
        (r'بأسعار واضحة وأكواد سهلة الطلب', 'بأكواد سهلة الطلب'),
        (r' بأسعار واضحة', ''),
        (r'الصور والأسعار المعروضة على الموقع للتوضيح', 'الصور المعروضة على الموقع للتوضيح'),
        (r'المواصفات والأسعار ومتى تطلبها', 'المواصفات ومتى تطلبها'),
        (r'المواصفات والأسعار \|', 'المواصفات |'),
        (r'والتشطيب والسعر', 'والتشطيب'),
        (r'والنوع والسعر', 'والنوع'),
        (r'\(بوكسات\): الخامات والأسعار', '(بوكسات): الخامات والمقاسات'),
        (r'الخامات والمقاسات والأسعار', 'الخامات والمقاسات'),
        (r'وطرق الشعار والأسعار', 'وطرق الشعار'),
        (r'الخامات والنصوص والأسعار', 'الخامات والنصوص'),
        (r'السعات والأنواع والأسعار', 'السعات والأنواع'),
        (r'وأنواع الورق والأسعار', 'وأنواع الورق'),
        (r'بالشعار: الأسعار \|', 'بالشعار |'),
        (r'أفكار وأسعار حسب الميزانية', 'أفكار حسب الميزانية'),
        (r'أفكار وأسعار وتجهيز الجناح', 'أفكار وتجهيز الجناح'),
        (r'، وسعر النسخة حسب الكمية\.', '.'),
        (r'، والأسعار ومدة التنفيذ', '، ومدة التنفيذ'),
        (r'، وسعر الألف كرت من مطبعة مدارك', ' من مطبعة مدارك'),
        (r'، والأسعار، وما نحتاجه', '، وما نحتاجه'),
        (r'، مع الأسعار ومتى تطلب', '، ومتى تطلب'),
        (r'هدايا توزيع بأقل من دولار', 'هدايا توزيع اقتصادية'),
        (r'مع المقاسات والأسعار', 'مع المقاسات'),
        (r'، والأسعار من مطبعة مدارك', ' من مطبعة مدارك'),
        (r'سعر النسخة = (?:سعر )?الغلاف \+ الإضافات (?:التي تختارها|المختارة)\. الأسعار بالدولار،? ولا تشمل الشحن ولا التصميم\.\s?', ''),
        (r'سعر النسخة حسب الكمية', 'الغلاف والإضافات'),
        (r'ويظهر سعر الطلبية كاملة', 'وتطلب عرض السعر'),
        (r'ويظهر السعر مباشرة', 'وتطلب عرض السعر'),
        (r'الأسعار للقطعة دون طباعة الشعار، ولا تشمل الضريبة والشحن\.\s?', ''),
        (r'الأسعار للعلبة فارغة ودون طباعة الشعار، ولا تشمل الضريبة والشحن\.\s?', ''),
        (r'الأسعار للقطعة دون طباعة الشعار\.\s?', ''),
        (r'أسعار المطبوعات تشمل الطباعة حسب المواصفات، ولا تشمل التصميم والضريبة والشحن\.\s?', ''),
        (r'، مع الأسعار المعروضة على صفحة', '، وكل الخيارات على صفحة'),
        (r'، مع الأسعار المعروضة في موقعنا اليوم\. الأسعار بالدولار، وطباعة', '. طباعة'),
        (r'يشرح القطع والأسعار وطريقة الطلب', 'يشرح القطع وطريقة الطلب'),
        (r'القطع المتوفرة وأسعارها', 'القطع المتوفرة'),
        (r'خامات العلب وأسعارها', 'خامات العلب'),
        (r'السعر للقطعة دون الشعار، ويتغيّر حسب', 'السعر يتغيّر حسب'),
        (r'أقل من دولارين للقطعة', 'هدايا التوزيع الاقتصادية'),
        (r'من 4 إلى 12 دولاراً للطقم: باقات رأس السنة', 'باقات رأس السنة'),
        (r'من 8 إلى 27 دولاراً: هدية يستعملها كل يوم', 'هدية يستعملها كل يوم'),
        (r'السعر للطقم الواحد عند طلب 100 طقم وأكثر:', 'محتوى كل باقة:'),
        (r'التفاصيل والأسعار في', 'التفاصيل في'),
        (r'كل الأنواع مع أسعارها في قسم', 'كل الأنواع في قسم'),
        (r'جدول الكميات والأسعار', 'جدول الكميات'),
        (r'سعر الطقم الواحد للكمية 100 طقم وأكثر، دون طباعة الشعار والشحن\.', 'للكمية 100 طقم وأكثر.'),
        (r'السعر للباقة كاملة شامل التصميم\.', 'الباقة تشمل التصميم.'),
        (r'السعر للقطعة دون طباعة الشعار\. نسعّر', 'نسعّر'),
        (r'لذلك جمعنا جدول الأسعار الكامل أعلى الصفحة بجانب السعر\. باختصار، تتوفر الكميات من 1 حتى 1 قطعة، بينما يتغير السعر حسب الخيار والكمية\.', 'يتغير السعر حسب الخيار والكمية، ويصلك في عرض السعر.'),
        (r'الخيارات والأسعار', 'الخيارات'),
    ],
    'en': [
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
        (r'Clear prices, WhatsApp quotes', 'WhatsApp quotes'),
        (r'USD prices, quotes on WhatsApp', 'Quotes on WhatsApp'),
        (r'Clear USD prices and minimum quantities', 'Minimum quantities'),
        (r'\s?Clear USD prices\.', ''),
        (r'\s?USD prices\.', ''),
        (r'\s?The price appears instantly\.', ''),
        (r'Price per piece without logo printing\.\s?', ''),
        (r'Price per set for 100 sets or more, excluding logo printing and shipping\.', 'For 100 sets or more.'),
        (r'Price for the full bundle, including design\.', 'The bundle includes design.'),
        (r'The full price table is at the top of the page\.\s?', ''),
        (r'Quantities range from 1 to 1 pieces, and price varies with option and quantity\.', 'Price varies with option and quantity and comes in the quote.'),
        (r'has a clear price and code', 'has a code'),
        (r'Each has a clear price and an order code', 'Each has an order code'),
        (r'Choose the specifications and see the price', 'Choose the specifications and request a quote'),
        (r'Clear prices for every product in the', 'A code for every product in the'),
        (r'Every product shows a (?:clear )?(?:USD )?price and a code', 'Every product has a code'),
        (r'the shop shows a price and a code for every product', 'the shop shows a code for every product'),
        (r'Store prices are in USD and do not include shipping or tax, so we calculate them and show them', 'We calculate shipping and tax and show them'),
        (r'Shop prices are in USD and exclude shipping\.\s?', ''),
        (r'Shop prices exclude shipping, so we calculate it and show it', 'We calculate shipping and show it'),
        (r'Shop prices exclude shipping\.\s?', ''),
        (r'with clear prices and order codes', 'with order codes'),
        (r' at clear prices', ''),
        (r'Images and prices on the website are for illustration', 'Images on the website are for illustration'),
        (r'Listed prices start from the lowest quantity and vary', 'Prices vary'),
        (r' for an instant price\.', ', then request a quote.'),
        (r'See the quantity and price table on', 'See the quantity table on'),
        (r'Prices are in USD and exclude shipping and design\.\s?', ''),
        (r'See the options and prices table below', 'See the options table below'),
        (r'Prices are for the whole quantity, including printing and cutting, excluding shipping\.\s?', ''),
        (r'Prices in the table are[^.<]*\.\s?', ''),
        (r'Options and [Pp]rices', 'Options'),
    ],
    'tr': [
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
        (r'dolar fiyatlar, WhatsApp üzerinden teklif', 'WhatsApp üzerinden teklif'),
        (r'Adet fiyatı logo baskısız geçerlidir\.\s?', ''),
        (r'seçenek ve fiyat tablosuna bakın', 'seçenek tablosuna bakın'),
        (r'; fiyat anında görünür\.', '.'),
        (r'100 set ve üzeri için set başına fiyat; logo baskısı ve kargo hariç\.', '100 set ve üzeri için.'),
        (r'Paketin tamamı için fiyat; tasarım dahil\.', 'Pakete tasarım dahildir.'),
        (r'Tam fiyat tablosu sayfanın üstünde, fiyatın yanındadır\.\s?', ''),
        (r'1 ile 1 adet arası miktarlar mevcuttur; fiyat seçeneğe', 'Fiyat seçeneğe'),
        (r'her ürünün net bir fiyatı ve kodu vardır', 'her ürünün bir kodu vardır'),
        (r'Her ürünün net fiyatı ve sipariş kodu var', 'Her ürünün sipariş kodu var'),
        (r'Özellikleri seçin, fiyatı öğrenin', 'Özellikleri seçin, teklif isteyin'),
        (r'net fiyatlı, kodla sipariş edilen', 'kodla sipariş edilen'),
        (r'Gösterilen fiyat sunulan en düşük adetten başlar; adede', 'Fiyat adede'),
        (r'Her ürün için net fiyat ve ürün kodu', 'Her ürün için ürün kodu'),
        (r'Sitedeki görseller ve fiyatlar bilgi amaçlıdır', 'Sitedeki görseller bilgi amaçlıdır'),
        (r'Fiyatlar adedin tamamı içindir; baskı ve kesim dahil, kargo hariçtir\.\s?', ''),
        (r'Tablodaki fiyatlar,[^.<]*\.\s?', ''),
        (r'Adet ve fiyat tablosu', 'Adet tablosu'),
        (r'; fiyat ve seçenek kodu anında görünür', '; seçenek kodu anında görünür'),
        (r'Fiyatlar ABD doları cinsindendir; kargo ve tasarım dahil değildir\.\s?', ''),
        (r'her ürün için net fiyat ve sipariş verebileceğiniz bir kod', 'her ürün için sipariş verebileceğiniz bir kod'),
        (r'her ürünün (?:net )?dolar fiyatı ve kodu (görünür|var)', r'her ürünün kodu \1'),
        (r'Hayır, mağaza fiyatları dolardır; kargo ve vergi hariçtir\.', 'Hayır.'),
        (r'Mağaza fiyatları dolardır, kargo hariç\.\s?', ''),
        (r'her ürünün bir fiyatı ve kodu vardır', 'her ürünün bir kodu vardır'),
        (r'her ürünün fiyatı ve kodu var', 'her ürünün kodu var'),
        (r'net fiyatla sunuyoruz', 'sunuyoruz'),
        (r"Şam'da net fiyatlarla geniş", "Şam'da geniş"),
        (r'Seçenekler ve [fF]iyatlar', 'Seçenekler'),
    ],
}
PHRASES = {k: [(re.compile(a), b) for a, b in v] for k, v in PHRASES.items()}


def reword(html, lang):
    for rx, to in PHRASES[lang]:
        html = rx.sub(to, html)
    return html

# Download files that print prices (Ammar 9 Dec 2026: «الاسعار لساتها على الموقع»): the desk-sets catalogue and the agenda
# brochure. Their links leave the pages and the files are not published until a version without prices is made.
PRICED_FILES = ['Madarek-Desk-Sets-Catalog-2027-v2.pdf', 'Madarek-Agenda-2027-Brochure.pdf']
PRICED_LINK = re.compile(r'<a\b[^<>]*href="[^"]*(?:' + '|'.join(re.escape(f) for f in PRICED_FILES) + r')"[^<>]*>.*?</a>', re.S)


def drop_files(out):
    """Remove the priced download files from the output. Returns how many were removed."""
    n = 0
    for base, _, files in os.walk(os.path.join(out, 'wp-content')):
        for f in files:
            if f in PRICED_FILES:
                os.remove(os.path.join(base, f))
                n += 1
    return n


def strip_dist(out):
    changed = left = 0
    for base, _, files in os.walk(out):
        if os.sep + 'wp-content' in base:
            continue
        for f in files:
            if not f.endswith('.html'):
                continue
            p = os.path.join(base, f)
            s = open(p, encoding='utf-8').read()
            rel = os.path.relpath(p, out).split(os.sep)[0]
            n = strip_html(s)
            if PRICED_LINK.search(n):
                n = _tidy(PRICED_LINK.sub('', n))
            w = reword(n, rel if rel in ('en', 'tr') else 'ar')
            n = _tidy(w) if w != n else n
            if n != s:
                open(p, 'w', encoding='utf-8').write(n)
                changed += 1
            if PRICE.search(n):
                left += 1
    return changed, left
