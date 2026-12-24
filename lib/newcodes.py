"""الأكواد القديمة بنصوص الموقع بتصير أكواد 2027 (عمار 23 ك1 2026: «لسه في أكواد قديمة على الموقع كمان، رد راجعه كله»).

الكود القديم بيضل بـ content/catalog.json (sku) كرمال ملف البوابة والبحث، وكل نص بيشوفه الزبون (الاسم، الوصف، العنوان،
بيانات SEO، رسالة واتساب) بيمرق من swap(). خيارات المنتج (MD-AG-0001-01-200) ما إلها أكواد 2027: بيضل الخيار برقمه بالجدول (1، 2…) جنب كود المنتج.
"""
import re

import giftnames
import marketstore

_map, _rx = {}, None
_SKIP = {'sku', 'path', 'slug', 'src', 'image', 'related', 'prev_next', 'date', 'id', 'type', 'cats', 'name0', 'short0'}


def shown(sku):
    """الكود يلي بينكتب بالنص: أول مركز بينفّذ المنتج."""
    c = marketstore.product_codes(sku)
    return c['codes'][0] if c else None


def setup(products):
    global _rx
    for p in products:
        sku = p.get('sku') or ''
        if re.match(r'MDV?-|MDST', sku):
            new = shown(sku)
            if new:
                _map[sku] = new
    # الأطول أول: MD-FL-19 قبل MD-FL-1. الكود جوّا رابط صورة أو href="sku:…" ما بينلمس، وجوّا نص واتساب المرمّز (%20) بيتبدّل
    alt = '|'.join(re.escape(k) for k in sorted(_map, key=len, reverse=True))
    _rx = re.compile(r'(?:(?<=%20)|(?<=%3A)|(?<=%0A)|(?<![A-Za-z0-9/:_-]))(' + alt + r')(?:-V?\d+)*(?![A-Za-z0-9]|-[A-Za-z])')


def text(s):
    if not s:
        return s
    s = giftnames.text(s)
    if 'MD' not in s:
        return s
    return _rx.sub(lambda m: _map[m.group(1)], s)


_BLANK = re.compile(r'(?:Madarek Product|منتج مدارك) (?:MD|MDV|MDST|SY|TR|LY)-[A-Z0-9-]*\d')


def _named(o, name):
    if isinstance(o, str):
        return _BLANK.sub(lambda m: name, o)
    if isinstance(o, list):
        return [_named(x, name) for x in o]
    return {k: (v if k in _SKIP else _named(v, name)) for k, v in o.items()} if isinstance(o, dict) else o


def category(c):
    return _named(swap(c), c['name'])


def option_no(sku, code):
    """رقم الخيار من كوده القديم: MD-PR-0013-02-500 ← 2، وMD-TR-1-0966-V03 ← 3."""
    m = re.match(re.escape(sku) + r'-V?(\d+)', code or '')
    return str(int(m.group(1))) if m else ''


def swap(o):
    if isinstance(o, str):
        return text(o)
    if isinstance(o, list):
        return [swap(x) for x in o]
    if isinstance(o, dict):
        return {k: (v if k in _SKIP else swap(v)) for k, v in o.items()}
    return o


def product(p):
    """المنتج بنصوصه الجديدة، واسمه ووصفه القديمين بيضلوا جنبه لملف البوابة (البوابة آخر شي)."""
    sku = p.get('sku') or ''
    opt = re.compile(re.escape(sku) + r'-V?(\d+)(?:-\d+)*(?![A-Za-z0-9-])') if sku in _map else None

    def number(h):
        return opt.sub(lambda m: str(int(m.group(1))), h or '')
    q = dict(p)
    if opt:
        q['variations'] = [dict(v, desc=number(v.get('desc'))) for v in p.get('variations') or []]
        q['tabs'] = [dict(t, html=re.sub(r'<td>(?:(?!</td>).)*</td>', lambda m: number(m.group(0)), t['html'], flags=re.S)) for t in p['tabs']]
    q = swap(q)
    # وصف صور قديم «Madarek Product MD-TR-3-0026»: كود المورد مكان اسم المنتج
    q = _named(q, p['name'])
    q['name0'], q['short0'] = p['name'], p['short']
    # رقم واحد بكل الموقع: زر «مبيعات سوريا» التاني ما عاد إلو معنى (عمار 23 ك1)
    q['short'] = re.sub(r'<a class="md-btn md-btn-sy".*?</a>', '', q['short'] or '', flags=re.S)
    c = shown(p.get('sku') or '')
    if c and q.get('seo', {}).get('ld'):
        q['seo'] = dict(q['seo'], ld=[re.sub(r'("(?:sku|mpn)":\s*")' + re.escape(p['sku']) + '"', r'\g<1>' + c + '"', x) for x in q['seo']['ld']])
    return q
