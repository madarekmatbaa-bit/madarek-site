"""صورة منتج جديدة على الخلفية الموحّدة.

    pip install rembg pymatting opencv-python-headless
    python3 tools/background/place.py <صورة المنتج> <اسم الملف بلا jpg>

بيقصّ المنتج وبيحطه على back-1000.png بظل خفيف، وبيكتبه بـ media/2027/01/. المنتج ما بينرسم من جديد: بكسلاته هي نفسها.
الأبيض عالأبيض والزجاج بدهن عين: افتح الصورة بعد التركيب، وإذا القصّ أكل شي عطيه قصّة باليد (صورة رمادية، الأبيض منتج) بالخيار الثالث.
الصور الـ711 يلي انعملت 23 ك1 2026 (سكربتاتها وقصّاتها) بملفات المشروع: site-markets-2027/background/.
"""
import os
import sys

import cv2
import numpy as np
from PIL import Image
from pymatting import estimate_foreground_ml

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', '..', 'media', '2027', '01')
SIZE = 1000
BOX = (730, 600)        # أكبر مساحة للمنتج: تحت الشعار وفوق الخطوط
CENTER = .52


def cutout(im):
    from rembg import new_session, remove
    return remove(im, session=new_session('isnet-general-use'), only_mask=True)


def shadow(alpha):
    """ظل تلامس تحت المنتج، وظل أوسع وراه."""
    small = cv2.resize(alpha, (SIZE // 4, SIZE // 4), interpolation=cv2.INTER_AREA)
    wide = cv2.GaussianBlur(np.roll(small, 7, 0), (0, 0), 8)
    near = cv2.GaussianBlur(np.roll(small, 2, 0), (0, 0), 2.2)
    return cv2.resize(np.clip(.17 * wide + .14 * near, 0, 1), (SIZE, SIZE), interpolation=cv2.INTER_LINEAR)


def place(im, mask):
    rgb = np.asarray(im.convert('RGB')).astype(np.float32)
    alpha = np.asarray(mask.convert('L').resize(im.size)).astype(np.float32) / 255
    alpha = np.clip((alpha - .06) / .88, 0, 1)
    ys, xs = np.where(alpha > .3)
    if not len(ys):
        raise SystemExit('القصّ ما لقى منتج بالصورة: عطيه قصّة باليد.')
    cut = (slice(max(ys.min() - 3, 0), ys.max() + 4), slice(max(xs.min() - 3, 0), xs.max() + 4))
    rgb, alpha = rgb[cut], alpha[cut]
    # لون الحافة بلا لون الخلفية القديمة
    front = estimate_foreground_ml((rgb / 255).astype(np.float64), alpha.astype(np.float64)).astype(np.float32) * 255
    h, w = alpha.shape
    scale = min(BOX[0] / w, BOX[1] / h, 1.25)
    size = (round(w * scale), round(h * scale))
    how = cv2.INTER_AREA if scale < 1 else cv2.INTER_CUBIC
    x, y = (SIZE - size[0]) // 2, int(SIZE * CENTER - size[1] / 2)
    where = (slice(y, y + size[1]), slice(x, x + size[0]))
    a = np.zeros((SIZE, SIZE), np.float32)
    p = np.zeros((SIZE, SIZE, 3), np.float32)
    a[where] = np.clip(cv2.resize(alpha, size, interpolation=how), 0, 1)
    p[where] = cv2.resize(front * alpha[..., None], size, interpolation=how)
    back = np.asarray(Image.open(os.path.join(HERE, 'back-1000.png')).convert('RGB')).astype(np.float32)
    back = back * (1 - shadow(a)[..., None] * np.array([1, .94, .84], np.float32))
    return Image.fromarray((p.clip(0, 255) + (1 - a)[..., None] * back).clip(0, 255).astype(np.uint8))


if __name__ == '__main__':
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    photo = Image.open(sys.argv[1]).convert('RGB')
    out = os.path.join(OUT, sys.argv[2] + '.jpg')
    place(photo, Image.open(sys.argv[3]) if len(sys.argv) > 3 else cutout(photo)).save(out, quality=88, optimize=True, progressive=True)
    print(out)
