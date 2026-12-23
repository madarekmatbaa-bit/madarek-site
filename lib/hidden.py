"""Things taken off the public site for now, kept in the repository so they come back by flipping one flag.

Libya catalogue 2027 (Ammar 12 Dec 2026: take the Libya catalogue and its photos off the site, hidden until he has
looked at them, then publish): the section on the Libya market page, the download button in the catalogues block,
the PDF and the model photos. The source (content/pages-raw.json, media/) is untouched.
"""
import glob, os, re, shutil

LY_BLOCK = re.compile(r'<!--LY-CATALOG-->.*?<!--/LY-CATALOG-->', re.S)
LY_CSS = re.compile(r'/\*ly\*/.*?/\*/ly\*/', re.S)
LY_BTN = re.compile(r'<a\b[^>]*href="[^"]*Madarek-Libya-Catalog-2027\.pdf"[^>]*>.*?</a>', re.S)
LY_FILES = ['media/2026/12/Madarek-Libya-Catalog-2027.pdf', 'media/2026/12/ly',
            'media/2026/12/ly-posts']
LY_STOCK = ['media/2026/12/store/md-ly-*.jpg', 'media/2027/01/store/md-ly-*.jpg']
LY_MARKS = ('Madarek-Libya-Catalog-2027', 'uploads/2026/12/ly/', 'uploads/2026/12/ly-posts/', 'ly-catalog')


def hide_libya_pages(out):
    """Strip the catalogue from every built page. Returns (pages changed, pages that still mention it)."""
    changed = left = 0
    for root, _, files in os.walk(out):
        for f in files:
            if not f.endswith(('.html', '.xml', '.json', '.txt')):
                continue
            p = os.path.join(root, f)
            h = open(p, encoding='utf-8').read()
            if not any(m in h for m in LY_MARKS) and '/*ly*/' not in h:
                continue
            new = LY_BTN.sub('', LY_CSS.sub('', LY_BLOCK.sub('', h)))
            if new != h:
                open(p, 'w', encoding='utf-8').write(new)
                changed += 1
            if any(m in new for m in LY_MARKS):
                left += 1
    return changed, left


def drop_libya_files(out):
    """Remove the PDF and the photos from the built site (after the media copy). Returns how many paths went."""
    n = 0
    for rel in LY_FILES:
        p = os.path.join(out, rel)
        if os.path.isdir(p):
            shutil.rmtree(p)
            n += 1
        elif os.path.exists(p):
            os.remove(p)
            n += 1
    return n


OLD_PDFS = ['media/2026/10/Madarek-Catalog-2026.pdf', 'media/2026/10/Madarek-Company-Profile-2026.pdf',
            'media/2026/10/Madarek-Agenda-2027-Brochure.pdf', 'media/2026/12/Madarek-Libya-Catalog-2027.pdf']


def drop_old_pdfs(out):
    """الكتالوجات القديمة بتضل بالمستودع وما بتطلع مع الموقع (عمار 23 ك1 2026). روابطها بتتحوّل للمنتجات (build_redirects)."""
    n = 0
    for rel in OLD_PDFS:
        p = os.path.join(out, rel)
        if os.path.exists(p):
            os.remove(p)
            n += 1
    return n


def drop_libya_stock(out):
    """Photos of the Libya centre goods while they are held back (marketstore.LIBYA_STOCK_SOON). Returns how many files went."""
    files = [f for p in LY_STOCK for f in glob.glob(os.path.join(out, p))]
    for f in files:
        os.remove(f)
    return len(files)
