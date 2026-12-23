"""«أطقم مكاتب» قسم لحاله جوّا الهدايا الدعائية (عمار 23 ك1 2026: «اعمل مكان خاص بأطقم المكاتب ضمن الهدايا الدعائية»).

الأطقم (MD-DS) كانت بقسم «منظمات وأطقم مكتب» تحت «مستلزمات مكتبية». عنوان الصفحة بيضل نفسه كرمال غوغل، والتغيير وقت البناء:
الاسم والوصف، والأب صار «الهدايا الدعائية»، والمنظّمين يلي مو أطقم رجعوا لـ«مستلزمات مكتبية».
"""
import json
import re

CID, OFFICE, GIFTS = 363, 331, 77
NAME = 'أطقم مكاتب'
CATALOGUE = '/media/2026/10/Madarek-Desk-Sets-Catalog-2027-v2.pdf'
_ABOUT = ('<p>أطقم مكاتب من الجلد والخشب والكريستال بشعار مؤسستك: مفرش مكتب وحامل أقلام وحامل بطاقات وقواعد أكواب بتصميم واحد. '
          'تناسب مكاتب الإدارة وهدايا الافتتاح.</p><h2>طباعة الشعار على طقم المكتب</h2><p>نحفر الشعار بالليزر على الخشب والجلد أو نطبعه بتقنية UV، '
          'ونرسل لك نموذجاً نهائياً للموافقة قبل التنفيذ.</p>')
_WORDS = [('منظمات وأطقم مكتب', NAME), ('منظمات مكتب مطبوعة بشعارك | مطبعة مدارك', 'أطقم مكاتب ومنظمات مكتب بشعارك | مطبعة مدارك'),
          ('منظمات مكتب مطبوعة من مطبعة مدارك بطباعة شعارك وهويتك.', 'أطقم مكاتب ومنظمات مكتب من مطبعة مدارك بشعارك، جلد وخشب وكريستال.')]


def _swap(o):
    if isinstance(o, str):
        for a, b in _WORDS:
            o = o.replace(a, b).replace(json.dumps(a)[1:-1], b)
        return o
    if isinstance(o, list):
        return [_swap(x) for x in o]
    return {k: _swap(v) for k, v in o.items()} if isinstance(o, dict) else o


def _no_office_crumb(ld):
    """سلسلة الصفحات ببيانات غوغل: الرئيسية، الهدايا الدعائية، أطقم مكاتب."""
    d = json.loads(ld)
    for g in d.get('@graph', [d]):
        if g.get('@type') == 'BreadcrumbList':
            items = [i for i in g['itemListElement'] if not re.search(r'/desk-accessories/$', json.dumps(i.get('item', '')).strip('"}').replace('"', ''))]
            for n, i in enumerate(items, 1):
                i['position'] = n
            g['itemListElement'] = items
    return json.dumps(d, ensure_ascii=False)


def apply(catalog):
    c = next(c for c in catalog['categories'] if c['id'] == CID)
    c.update(_swap(c))
    c.update(name=NAME, parent=GIFTS, description=_ABOUT)
    c['breadcrumbs'] = [b for b in c['breadcrumbs'] if not b[1].endswith('/desk-accessories/')]
    c['seo']['ld'] = [_no_office_crumb(x) for x in c['seo']['ld']]
    for p in catalog['products']:
        if CID in p['cats'] and not p['sku'].startswith('MD-DS'):
            p['cats'] = [x for x in p['cats'] if x != CID]
        elif p['sku'].startswith('MD-DS'):
            p.update(_swap({k: p[k] for k in ('seo',)}))
