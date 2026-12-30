"""بدّل الجملة يلي على خلفية صور المنتجات (عمار 30 ك1 2026: «عمم على كل المنشورات والموقع… اختر ما يمثّلك»، بدل #أدرك_الفرق).

    python3 tools/background/motto.py <back-old-900.png> <مجلد الصور> [--write]

بيقارن مربع الجملة بكل صورة مع القالب القديم، وبيحط مكانه نفس المربع من القالب الجديد (back-900.png وback-1000.png).
المنتج ما بينلمس: صورة فيها شي غير الجملة بهالمربع بتطلع «بدها عين» وما بتتغيّر. الحفظ بنفس جودة الملف الأصلي.
"""
import glob
import os
import sys

import numpy as np
from PIL import Image, ImageFilter, JpegImagePlugin

HERE = os.path.dirname(os.path.abspath(__file__))
BOX = (42, 40, 192, 118)   # مربع الجملة بمقاس 1000


def backs(path900):
    old = {900: path900, 1000: path900.replace('900', '1000')}
    return ({s: Image.open(p).convert('RGB') for s, p in old.items()},
            {s: Image.open(os.path.join(HERE, f'back-{s}.png')).convert('RGB') for s in (900, 1000)})


def at(imgs, size):
    return imgs[size] if size in imgs else imgs[1000].resize((size, size), Image.LANCZOS)


def box(size, step=16):
    """المربع على حدود بلوكات JPEG، حتى باقي الصورة ما يتأثر."""
    x0, y0, x1, y1 = (v * size / 1000 for v in BOX)
    return tuple(int(v) for v in (x0 // step * step, y0 // step * step, -(-x1 // step) * step, -(-y1 // step) * step))


def main(old900, root, write):
    old, new = backs(old900)
    done, none, look = [], [], []
    for f in sorted(glob.glob(os.path.join(root, '**', '*.jpg'), recursive=True)):
        im = Image.open(f)
        if im.width != im.height or im.width < 200:
            continue
        s, b = im.width, box(im.width)
        a, t = im.convert('RGB').crop(b), at(old, s).crop(b)
        # تشويش JPEG حوالين الحروف بيروح بالتنعيم، وأي شي تاني بيضل
        soft = lambda x: np.asarray(x.filter(ImageFilter.GaussianBlur(s / 300))).astype(float)
        d = float(np.abs(soft(a) - soft(t)).max())
        if d > 60:
            none.append((f, round(d)))
            continue
        if d > (40 if s < 600 else 16):   # الصور الصغيرة مضغوطة أكتر
            look.append((f, round(d)))
            continue
        done.append(f)
        if write:
            keep = dict(qtables=im.quantization, subsampling=JpegImagePlugin.get_sampling(im), optimize=True,
                        progressive=bool(im.info.get('progressive')))
            out = im.convert('RGB')
            out.paste(at(new, s).crop(b), b[:2])
            out.save(f, 'JPEG', **keep)
    print('changed' if write else 'would change', len(done))
    print('no tag', len(none), none[:40])
    print('look', len(look), look[:60])


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], '--write' in sys.argv)
