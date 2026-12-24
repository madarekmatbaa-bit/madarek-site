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
# رسمات قديمة عليها مستطيل «LOGO» (أو بطاقة اسم): مكانها تصميم واقعي بشعارنا (عمار 24 ك1: «غيروا ليهم على تصميم جديد يكون واضح ومرتب وواقعي»)
DRAWN = {
    'md-tr-3-0045-b': 'ceremony-flag', 'md-tr-3-0004-b': 'feather-flags', 'md-tr-3-0008-b': 'teardrop-flags',
    'md-tr-3-0012-b': 'l-shape-flags', 'md-tr-3-0041-b': 'flag-bases', 'md-tr-3-0024-b': 'pole-flags',
    'md-tr-3-0035-b': 'wall-flagpole', 'md-tr-4-0065-b': 'car-flagpole', 'md-tr-3-0023-b': 'hanging-banners',
    'md-tr-3-0046-b': 'hand-flags', 'md-tr-3-0047-b': 'pennants', 'md-tr-3-0028': 'bunting-flags',
    'md-tr-4-0052-b': 'flag-base-27', 'md-tr-3-0029-b': 'barrier-posts', 'md-tr-3-0032': 'barrier-ropes',
    'md-tr-5-0050-b': 'table-numbers', 'md-tr-3-0026-b': 'roll-up-stand', 'md-tr-1-0210': 'metal-plates',
    'md-fl-01': 'desk-flags',
}
_have = set()


def setup(root):
    d = os.path.join(root, UP)
    _have.update(f[:-4] for f in (os.listdir(d) if os.path.isdir(d) else []) if f.endswith('.jpg'))
    return len(_have)


def _new(m):
    name = DRAWN.get(m[2]) or SAME_AS.get(m[2], m[2])
    return f'/{UP}/{name}{m[3]}'.replace('/', m[1]) if name in _have else m[0]


def apply(text):
    return _OLD.sub(_new, text)
