"""كتالوجات 2027 والملف التعريفي (عمار 23 و24 ك1 2026: «كتالوج لكل دولة… بيتبدّل حسب السوق بالموقع»، وأطقم المكاتب كتالوج لحاله).

الرابط الأصلي بالصفحة هو الدولي، و`data-mcat` بيخلّي store.js يبدّله لكتالوج سوق الزبون (نفس الملف لكل اللغات: الكتالوجات عربية).
ملف جديد = اسم جديد: المتصفح بيحفظ الملفات شهر.
"""
import os

DIR = '/media/2027/01/catalogs/'
MARKETS = {'sy': 'Syria', 'iq': 'Iraq', 'ly': 'Libya', 'tr': 'Turkey', 'intl': 'International'}
BY_MARKET = {m: f'{DIR}Madarek-Catalog-2027-{n}.pdf' for m, n in MARKETS.items()}
INTL = BY_MARKET['intl']
DESK = DIR + 'Madarek-Desk-Sets-Catalog-2027-v3.pdf'
PROFILE = DIR + 'Madarek-Company-Profile-2027.pdf'
MAX = 25 * 1024 * 1024   # حد Cloudflare Pages للملف الواحد

# الملفات القديمة ما عاد تطلع مع الموقع، ورابط كل واحد بيفتح بديله
OLD = {
    'media/2026/10/Madarek-Catalog-2026.pdf': INTL,
    'media/2026/10/Madarek-Company-Profile-2026.pdf': PROFILE,
    'media/2026/10/Madarek-Desk-Sets-Catalog-2027-v2.pdf': DESK,
    'media/2026/12/Madarek-Libya-Catalog-2027.pdf': BY_MARKET['ly'],
    'media/2026/10/Madarek-Agenda-2027-Brochure.pdf': '/shop/',
}


def check(root):
    for u in [*BY_MARKET.values(), DESK, PROFILE]:
        p = root + u
        if not os.path.exists(p):
            raise SystemExit(f'catalogue missing: {u}')
        if os.path.getsize(p) > MAX:
            raise SystemExit(f'catalogue over the 25 MiB Cloudflare limit: {u}')
