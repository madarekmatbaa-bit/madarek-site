"""الخلفية الموحّدة لصور المنتجات (عمار 23 ك1 2026: «وحد خلفية المنتجات اللي على الموقع كلها، خليها نفس الخلفية»).

الصور الجديدة بـ media/2027/01/ بنفس أسماء الأصلية، والأصلية بتضل مكانها: الروابط القديمة بتضل شغّالة، ومنها بينعاد التركيب.
هون بس بيتبدّل المسار وقت البناء، فالمحتوى بـ content/ ما بيتغيّر. صورة ما إلها نسخة جديدة بتضل على مسارها.
التركيب نفسه بـ tools/background/.
"""
import os
import re

UP = 'media/2027/01'
# الشرطة بتجي كمان «\\/» بنصوص JSON يلي جوّا المحتوى
_OLD = re.compile(r'(\\*/)media\\*/2026\\*/1[0-2]\\*/([A-Za-z0-9_-]+?)((?:-\d+x\d+)?\.jpg)')
# رسمات قديمة كانت تطلع لما الزبون يختار كمية أو نوع: مكانها صورة المنتج نفسه
SAME_AS = {
    'old-brochure': 'bro-mockup', 'old-business-cards': 'kart-n-mockup', 'old-envelopes': 'zarf-mockup',
    'old-letterhead': 'ant-mockup', 'old-memo-pad': 'dfb-t-mockup', 'old-note-cube': 'bp-01-mockup',
    'old-paper-bags': 'kcn-mockup', 'old-pocket-folder': 'dosya-mockup', 'old-spiral-notebook': 'dfb-mockup',
    'old-stickers': 'etk-mockup',
}
_have = set()


def setup(root):
    d = os.path.join(root, UP)
    _have.update(f[:-4] for f in (os.listdir(d) if os.path.isdir(d) else []) if f.endswith('.jpg'))
    return len(_have)


def _new(m):
    name = SAME_AS.get(m[2], m[2])
    return f'/{UP}/{name}{m[3]}'.replace('/', m[1]) if name in _have else m[0]


def apply(text):
    return _OLD.sub(_new, text)
