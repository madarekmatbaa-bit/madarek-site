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


def _sentences(html):
    """Drop each sentence (inside one text run or one attribute value) that states a dollar amount."""
    out, pos = [], 0
    for m in PRICE.finditer(html):
        if m.start() < pos:
            continue
        a = m.start()
        while a > pos:
            ch = html[a - 1]
            if ch in HARD or ch == '·':
                break
            if ch in ENDS and not (ch == '.' and html[a:a + 1].isdigit()):
                break
            a -= 1
        if a > pos and html[a - 1] == '·':  # «رقم الخيار: X · سعر القطعة: $y»: the separator goes with it
            a -= 1
            while a > pos and html[a - 1] == ' ':
                a -= 1
        b, n = m.end(), len(html)
        while b < n:
            ch = html[b]
            if ch in HARD or ch == '·':
                break
            if ch in ENDS and not (ch == '.' and html[b + 1:b + 2].isdigit()):
                b += 1
                break
            b += 1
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
        if texts and all(CELL.match(x) for x in texts) and any(PRICE.search(x) or '$' in x for x in texts):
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


def strip_html(html):
    if not PRICE.search(html):
        return html
    html = TABLE.sub(_table, html)
    return _sentences(html)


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
            n = strip_html(s)
            if n != s:
                open(p, 'w', encoding='utf-8').write(n)
                changed += 1
            if PRICE.search(n):
                left += 1
    return changed, left
