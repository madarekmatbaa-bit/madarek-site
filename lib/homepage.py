"""Home page: less writing on screen, with every word still in the page (Ammar 14 Nov 2026: «قلل الكتابة بدون ما تاثر على ال seo»).

Long text and the details under each point go into <details>: the heading stays visible and the paragraph opens on a tap.
Nothing is removed from the HTML, so search engines read the same text as before. Google's spam policies name accordions
and tabs as fine: https://developers.google.com/search/docs/essentials/spam-policies#hidden-text-and-links

The steps are written open (`open data-wide`): site.js closes them on phones and keeps them open on
wide screens, so a browser without scripts shows all the text.
"""
import re


def _must(n, what):
    if not n:
        raise SystemExit(f'home: {what} changed, so its folded form has no place')


def fold_seo(html):
    """The long text at the end of the page: three headings, each opens its text."""
    html, n = re.subn(r'<div class="mdk-seo-col"><h3>(.*?)</h3><p>(.*?)</p></div>',
                      r'<details class="mdk-seo-col"><summary><h3>\1</h3></summary><p>\2</p></details>', html, flags=re.S)
    _must(n == 3, 'the long text section')
    html, n = re.subn(r'<div class="mdk-seo-more">.*?</div>', '', html, count=1, flags=re.S)
    _must(n, 'the «read more» button')
    html, n = re.subn(r'(<section class="mdk mdk-sec mdk-seo) is-folded"', r'\1"', html, count=1)
    _must(n, 'the long text section tag')
    return html


def fold_about(html):
    """نص القسم تحت منتجاته (عمار 23 ك1 2026: «اختصر الأشياء اللي ما لها داعي وحافظ على الـSEO»): أول فقرة ظاهرة، وكل عنوان بيفتح نصه."""
    parts = re.split(r'(?=<h2[ >])', html)
    folded = [re.sub(r'^(<h2.*?</h2>)(.*)$', r'<details class="m-fold"><summary>\1</summary>\2</details>', p.rstrip(), flags=re.S) for p in parts[1:]]
    # الظاهر جملتين، والباقي بأول قسم مطوي (عمار 24 ك1 2026: «بدي نختصر الكتابات»)
    m = re.match(r'(\s*(?:<div[^>]*>\s*)*<p>)((?:(?!</p>).)*?\.(?:\s(?:(?!</p>)[^.])*\.)?) ((?:(?!</p>).)+)(</p>.*)$', parts[0], flags=re.S)
    if m and folded:
        parts[0] = m[1] + m[2] + m[4]
        folded[0] = folded[0].replace('</summary>', f'</summary><p>{m[3]}</p>', 1)
    return parts[0] + ''.join(folded)


def fold_product(html):
    """وصف المنتج: أول قسم ظاهر، والباقي كل عنوان بينفتح لحاله."""
    parts = re.split(r'(?=<h2[ >])', html)
    shown = 1 if parts[0].strip() else 2
    return ''.join(parts[:shown]) + ''.join(
        re.sub(r'^(<h2.*?</h2>)(.*)$', r'<details class="m-fold"><summary>\1</summary>\2</details>', p.rstrip(), flags=re.S) for p in parts[shown:])


def fold_steps(html):
    """The five steps: number and name stay, the line under each opens on a tap."""
    html, n = re.subn(r'<div class="mdk-step">(<span aria-hidden="true" class="n"></span><h3>.*?</h3>)<p>(.*?)</p></div>',
                      r'<details class="mdk-step" open data-wide><summary>\1</summary><p>\2</p></details>', html, flags=re.S)
    _must(n == 5, 'the steps')
    return html
