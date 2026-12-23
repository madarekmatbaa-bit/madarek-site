"""Two bundles held pieces taken off the site (Ilpen, Ammar 23 Dec 2026): the nearest pieces that stay replace them.

MD-OF-0002: key ring 0871 -> 0886. MD-OF-0003: pen 0389 -> 0388, key ring 0854 -> 0863. Prices did not change.
Run once from the repository root; it is safe to run again.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import add_products_2026_10_31 as A
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

SWAPS = {
    'MD-OF-0002': [('MD-TR-1-0871', 'MD-TR-1-0886', 'ميدالية مفاتيح معدن', 'ميدالية مفاتيح معدن')],
    'MD-OF-0003': [('MD-TR-1-0389', 'MD-TR-1-0388', 'قلم حبر جاف معدن', 'قلم حبر جاف معدن'),
                   ('MD-TR-1-0854', 'MD-TR-1-0863', 'ميدالية مفاتيح معدن', 'ميدالية مفاتيح معدن')],
}
PARTS = {'MD-OF-0002': ('0682', '0360', '0886'), 'MD-OF-0003': ('0679', '0388', '0863')}


def smooth(item):
    """A clean edge: the cut follows the shape, not every noisy pixel of it."""
    big = Image.new('RGBA', (item.width + 80, item.height + 80), (0, 0, 0, 0))      # room for the shadow
    big.paste(item, (40, 40))
    m = big.split()[3].point(lambda v: 255 if v > 128 else 0).filter(ImageFilter.GaussianBlur(3))
    big.putalpha(m.point(lambda v: max(0, min(255, int((v - 140) * 4)))))
    return big


def biggest(item):
    """One piece when the picture shows the same product twice."""
    a = np.asarray(item).copy()
    lab, n = ndimage.label(a[..., 3] > 128)
    if n > 1:
        big = 1 + int(np.argmax(ndimage.sum(lab > 0, lab, range(1, n + 1))))
        a[..., 3] = np.where(ndimage.binary_dilation(lab == big, iterations=2), a[..., 3], 0)
    out = Image.fromarray(a)
    return out.crop(out.getbbox())


def picture(code):
    c = Image.fromarray(A.FRAME).convert('RGBA')
    book, pen, ring = [A.cutout(f'{A.MEDIA}md-tr-1-{p}.jpg') for p in PARTS[code]]
    A.place(c, smooth(book), (30, 110, 540, 760))
    A.place(c, smooth(pen), (510, 90, 890, 500))
    A.place(c, smooth(biggest(ring)), (560, 490, 860, 800))
    A.label(c, code)
    return A.save(c, code.lower() + '-2.jpg')      # /media is cached for a month: a new picture needs a new name


def main():
    A.MEDIA = os.path.join(A.ROOT, 'media/2026/10/')      # the pictures moved since that script was written
    A.FRAME = A.frame()
    path = os.path.join(A.ROOT, 'content/catalog.json')
    raw = open(path, encoding='utf-8').read()
    data = json.loads(raw)
    assert json.dumps(data) == raw      # the file keeps its form, so the diff is these two products only
    products = data['products']
    products = products if isinstance(products, list) else list(products.values())
    by = {p['sku']: p for p in products}
    for code, swaps in SWAPS.items():
        p = by[code]
        s = json.dumps(p, ensure_ascii=False)
        for old, new, was, name in swaps:
            s = s.replace(f"{by[old]['path']}\\\">{was}</a>", f"{by[new]['path']}\\\">{name}</a>")
            assert by[old]['path'] not in s and by[new]['path'] in s, (code, old)
        picture(code)
        s = s.replace(f'{code.lower()}.jpg', f'{code.lower()}-2.jpg')
        p.clear()
        p.update(json.loads(s))
    open(path, 'w', encoding='utf-8').write(json.dumps(data))


if __name__ == '__main__':
    main()
