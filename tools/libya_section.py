"""Libya market page: the «كتالوج ليبيا 2027» section (Ammar 9 Dec 2026: «وعلى الموقع بقسم سوق ليبيا», no prices,
«حط جنبه تسليم في ليبيا مباشرة»). Arabic only (data-only="ar"): the grid is dropped from the English and Turkish pages.

    python3 tools/libya_section.py <folder with ربط-الصور-بكودنا.csv and صور/>

Copies each model photo to media/wp-content/uploads/2026/12/ly/<code>.jpg (430px) and rewrites the section between the
LY-CATALOG markers in content/pages-raw.json. Re-running replaces the section. Only our code and name are shown:
nothing from the supplier (name, code, logo).
"""
import csv, html, json, os, re, sys, urllib.parse
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE_ID = 41076
UP = 'wp-content/uploads/2026/12/ly'
PDF = '/wp-content/uploads/2026/12/Madarek-Libya-Catalog-2027.pdf'
START, END = '<!--LY-CATALOG-->', '<!--/LY-CATALOG-->'
WA = 'https://wa.me/905510059096?text='

CSS = ('.mdk-g .ly-head{display:flex;flex-wrap:wrap;align-items:center;gap:12px 16px;margin-bottom:10px}'
       '.mdk-g .ly-head .mdk-h2{margin:0}'
       '.mdk-g .ly-badge{display:inline-flex;align-items:center;background:#e9f0ff;color:#1740c8;border-radius:999px;padding:6px 14px;font-size:14px;font-weight:700}'
       '.mdk-g .ly-chips{display:flex;flex-wrap:wrap;gap:8px;margin:18px 0 8px}'
       '.mdk-g .ly-chips a{border:1px solid var(--lx-dcd8d1);border-radius:999px;padding:6px 14px;font-size:14px;color:var(--heading);text-decoration:none;background:#fff}'
       '.mdk-g .ly-cat{margin:34px 0 14px;font-size:20px;font-weight:700;color:var(--heading);scroll-margin-top:96px}'
       '.mdk-g .ly-grid{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:14px}'
       '.mdk-g .ly-item{display:flex;flex-direction:column;background:#fff;border:1px solid var(--lx-e6e1d8);border-radius:14px;overflow:hidden;text-decoration:none;color:inherit}'
       '.mdk-g .ly-item img{width:100%;height:auto;aspect-ratio:1/1;object-fit:cover;display:block;background:#f4f4f2}'
       '.mdk-g .ly-item b{font-size:14px;font-weight:600;line-height:1.5;color:var(--heading);padding:10px 12px 2px}'
       '.mdk-g .ly-item small{font-size:12px;color:#1740c8;padding:0 12px 12px;font-weight:600}'
       '.mdk-g .ly-dl{display:inline-flex;align-items:center;gap:8px;background:#0e1f4d;color:#fff;border-radius:10px;padding:11px 18px;font-weight:700;text-decoration:none;font-size:15px}'
       '@media(max-width:1000px){.mdk-g .ly-grid{grid-template-columns:repeat(3,minmax(0,1fr))}}'
       '@media(max-width:600px){.mdk-g .ly-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}.mdk-g .ly-item b{font-size:13px}}')


def main(src):
    rows = list(csv.DictReader(open(os.path.join(src, 'ربط-الصور-بكودنا.csv'), encoding='utf-8-sig')))
    out_dir = os.path.join(ROOT, 'media', UP)
    os.makedirs(out_dir, exist_ok=True)
    cats = {}
    for r in rows:
        code = r['كودنا'].strip()
        if not re.fullmatch(r'MD-LY-\d{3}', code):
            raise SystemExit(f'bad code: {code}')
        im = Image.open(os.path.join(src, 'صور', code + '.jpg')).convert('RGB')
        im.thumbnail((430, 430), Image.LANCZOS)
        im.save(os.path.join(out_dir, code + '.jpg'), quality=82, optimize=True, progressive=True)
        cats.setdefault(r['القسم'].strip(), []).append((code, r['الصنف'].strip()))
    e = html.escape
    parts = [START, '<section class="mdk g-sec g-alt" data-only="ar" id="ly-catalog"><div class="mdk-wrap">',
             '<div class="ly-head"><h2 class="mdk-h2">كتالوج ليبيا 2027</h2><span class="ly-badge">تسليم في ليبيا مباشرة</span></div>',
             f'<p class="g-lead">{len(rows)} موديلاً من الهدايا الدعائية والدروع، تُسلَّم داخل ليبيا خلال أسبوع من اعتماد التصميم. '
             'أرسل لنا كود المنتج والكمية ليصلك عرض السعر.</p>',
             f'<p><a class="ly-dl" download="" href="{PDF}" rel="noopener" target="_blank">حمّل كتالوج ليبيا 2027 (PDF)</a></p>',
             '<nav class="ly-chips" aria-label="أقسام كتالوج ليبيا">'
             + ''.join(f'<a href="#ly-c{i}">{e(c)}</a>' for i, c in enumerate(cats, 1)) + '</nav>']
    for i, (c, items) in enumerate(cats.items(), 1):
        parts.append(f'<h3 class="ly-cat" id="ly-c{i}">{e(c)}</h3><div class="ly-grid">')
        for code, name in items:
            msg = urllib.parse.quote(f'مرحباً مدارك، أريد عرض سعر — ليبيا\n{name}\nكود المنتج: {code}', safe='')
            parts.append(f'<a class="ly-item" href="{WA}{msg}" rel="noopener" target="_blank">'
                         f'<img alt="{e(name)}" decoding="async" height="430" loading="lazy" src="/{UP}/{code}.jpg" width="430"/>'
                         f'<b>{e(name)}</b><small><bdi>{code}</bdi></small></a>')
        parts.append('</div>')
    parts += ['</div></section>', END]
    block = ''.join(parts)

    path = os.path.join(ROOT, 'content/pages-raw.json')
    pages = json.load(open(path, encoding='utf-8'))
    page = next(p for p in pages if p.get('id') == PAGE_ID)
    h = page['parts'][0][1]
    h = re.sub(re.escape(START) + '.*?' + re.escape(END), '', h, flags=re.S)
    h = re.sub(r'/\*ly\*/.*?/\*/ly\*/', '', h, flags=re.S)
    cta = h.rfind('<section class="mdk" style="padding:0 0 96px')
    if cta < 0 or '</style>' not in h:
        raise SystemExit('Libya page layout changed: the closing band or the style block was not found')
    h = h[:cta] + block + h[cta:]
    h = h.replace('</style>', '/*ly*/' + CSS + '/*/ly*/</style>', 1)
    page['parts'][0][1] = h
    json.dump(pages, open(path, 'w', encoding='utf-8'), ensure_ascii=False)
    print(f'{len(rows)} models in {len(cats)} sections')


if __name__ == '__main__':
    main(sys.argv[1])
