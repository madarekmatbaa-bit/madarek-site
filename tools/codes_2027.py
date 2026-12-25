"""الكود الجديد للمنتجات (عمار 23 ك1 2026: «اعتمد»): حرفين مركز التنفيذ ورقم من 4 خانات.

    SY-1023  بيتنفّذ بمركز دمشق      TR-1023  نفس المنتج من إسطنبول      LY-1023  مركز ليبيا
    أول خانة القسم: 1 أقلام، 2 دفاتر وأجندات، 3 إلكترونيات، 4 علب وأطقم VIP،
    5 أكواب وميداليات وحقائب وساعات ومنوّعات، 6 أعلام ومراسم، 7 دروع وتكريم، 8 مطبوعات ورقية ولوحات،
    9 منسوجات ومطاعم ومقاهي وعروض. اللون حرف بعد سلاش (SY-1023/R، lib/colours.py).
    الرقم نفسه بكل المراكز، إلا المطبوعات الورقية بدمشق: إلها أرقام لحالها من 8501
    (عمار: «بمركز دمشق كلشي ورقيات اكواد غير تبعات تركيا لانو التنفيذ دمشق»).

    python3 tools/codes_2027.py <codes.json من البوابة> <items.json تصنيف الموقع> <stop.json>

بيكتب data/codes_2027.json: لكل كود قديم (موديل أو لون) رقمه والمراكز يلي بتنفّذه وقسمه.
الأكواد القديمة ما بتنمسح: بتضل «كود المورد» وبينبحث فيها.
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GROUP = {'penm': 1, 'penp': 1, 'penset': 1, 'note': 2, 'elec': 3, 'vip': 4, 'mug': 5, 'key': 5, 'bag': 5, 'watch': 5, 'office': 5, 'misc': 5}
SUB_OFFICE = ('MD-TR-1-0086-V01', 'MD-TR-1-0091-V01', 'MD-TR-1-0768-V01', 'MD-TR-1-0770-V01', 'MD-TR-1-0775-V01', 'MD-TR-1-0781-V01')
SEC_GROUP = {'flags': 6, 'awards': 7, 'paper': 8, 'signs': 8, 'textile': 9, 'food': 9, 'offers': 9}
# أكواد كتالوج VIP بالموقع = قطعتها بمخزن الشام (vip-catalog.md)
MDV = {'MDV-N01': 'MDST108', 'MDV-N02': 'MDST106', 'MDV-N03': 'MDST110', 'MDV-G02': 'MDST111', 'MDV-G03': 'MDST112',
       'MDV-P01': 'MDST95', 'MDV-P02': 'MDST102', 'MDV-P03': 'MDST97', 'MDV-P04': 'MDST96', 'MDV-P05': 'MDST99',
       'MDV-P06': 'MDST98', 'MDV-P07': 'MDST103', 'MDV-P08': 'MDST101', 'MDV-E01': 'MDST92', 'MDV-E02': 'MDST94', 'MDV-E03': 'MDST93'}
base = lambda c: re.sub(r'-V\d+$', '', c)


# موديلات مخزن الشام نفسها بألوان غير (من الصور، 23 ك1): كود واحد واللون حرف بعد السلاش (عمار 23 ك1:
# «كل منتج له كود واحد واللون بيتفرق بعد المنتج»). يلي مو أكيد إنو نفس الموديل بقائمة tools/codes_2027_unsure.md.
MDST_GROUPS = [
    # كان فيها قلمين غير بعض (عمار 24 ك1: «في أقلام مخربطة ببعضها»): براس معدني ومشبك أبيض جوّاه خط ملوّن، وبلا راس معدني ومشبكه كله ملوّن
    ('قلم بلاستيك أبيض برأس معدني وخط ملوّن', [('MDST02', 'R'), ('MDST05', 'V'), ('MDST09', 'G'), ('MDST11', 'O')]),
    ('قلم بلاستيك أبيض بمشبك ملوّن', [('MDST04', 'K'), ('MDST06', 'G'), ('MDST10', 'B')]),
    ('قلم بلاستيك ملوّن بمشبك أبيض', [('MDST01', 'G'), ('MDST12', 'N'), ('MDST13', 'R'), ('MDST14', 'L'), ('MDST17', 'O')]),
    ('قلم بلاستيك أبيض بقبضة ملوّنة', [('MDST07', 'R'), ('MDST08', 'B'), ('MDST15', 'A'), ('MDST16', 'K')]),
    # نفس الموديل بلونين، كان كل لون بصفحة (من نفس بلاغ عمار)
    ('قلم معدن بغطاء أسود لامع', [('MDST22', 'D'), ('MDST23', 'S')]),
    ('قلم معدن بجسم ذهبي', [('MDST31', 'N'), ('MDST34', 'K')]),
    ('قلم معدن رفيع برأس للشاشة', [('MDST32', 'B'), ('MDST33', 'K')]),
    ('قلم معدن أسود برأس ملوّن للشاشة', [('MDST27', 'A'), ('MDST28', 'B')]),
    # نفس القلم بألوان تانية (عمار 24 ك1 على القائمة بالصور: «هدول الأقلام مكررين بس بألوان تانية، إجماليهم كلهم بنفس البند
    # لازم يكونوا»). أقلام الصين (MDV) بتضل لحالها حتى لو الشكل قريب: «تبع تركيا شي وتبع اللي جاي من الصين شي»، ومخزنها غير.
    ('قلم معدن بغطاء', [('MDST18', 'N'), ('MDST25', 'K'), ('MDST26', 'A')]),
    ('قلم معدن بحلقتين فضيتين', [('MDST20', 'K'), ('MDST19', 'W')]),
    ('دفتر بغلاف مضلّع', [('MDST35', 'K'), ('MDST36', 'N')]),
    ('دفتر بحلقة قلم', [('MDST37', 'G'), ('MDST38', 'B'), ('MDST42', 'A')]),
    ('ميدالية معدنية دائرية', [('MDST49', 'S'), ('MDST58', 'K')]),
    ('ميدالية بشريط وقطعة معدنية', [('MDST51', 'K'), ('MDST53', 'B')]),
]
# اسم خاص لكل هدية بمخزن دمشق (عمار 24 ك1: «وعطي اسم لكل منتج بسوريا من الهدايا الدعائية»)، والنوع جنب الاسم كرمال البحث
# النوع والمادة أول وبعدهم الاسم (عمار 24 ك1: «اكتب قلم بلاستيك بعدين الاسم، قلم معدن بعدين الاسم»)
NAMES = {
    '1020': 'قلم بلاستيك «حنين» ملوّن بمشبك أبيض',
    '1021': 'قلم بلاستيك «شجن» برأس معدني وخط ملوّن',
    '1022': 'قلم بلاستيك «وجد» أبيض بمشبك ملوّن',
    '1025': 'قلم بلاستيك «نجوى» بقبضة ملوّنة',
    '1138': 'قلم معدن «زجل» بمشبك ذهبي',
    '1139': 'قلم معدن «ارتجال» سائل أو جاف',
    '1141': 'قلم معدن «رواية» بحلقتين فضيتين',
    '1142': 'قلم معدن «حكاية» الكحلي بغطاء',
    '1143': 'قلم معدن «مأثور» بغطاء أسود لامع',
    '1145': 'قلم معدن «سَمَر» الأسود بغطاء',
    '1148': 'قلم معدن «ملحمة» برأس ملوّن للشاشة',
    '1150': 'قلم معدن «سرد» الكحلي بمشبك أسود',
    '1151': 'قلم معدن «شهرزاد» الأزرق برأس للشاشة',
    '1152': 'قلم معدن «مقامة» بجسم ذهبي',
    '1153': 'قلم معدن «لبيد» الرفيع برأس للشاشة',
    '2018': 'دفتر جلد صناعي «قلمون» بغلاف مضلّع',
    '2020': 'دفتر جلد صناعي «أوراس» بحلقة قلم',
    '2022': 'دفتر جلد صناعي «طوروس» بقفل معدني',
    '2023': 'دفتر كرتون «رضوى» بمؤشرات ملوّنة',
    '2024': 'دفتر جلد صناعي «ذروة» بسلك جانبي',
    '4060': 'علبة هدايا كرتون «أبّهة»',
    '5032': 'ميدالية معدن «عقيق» الدائرية',
    '5033': 'ميدالية معدن «فيروز» المستطيلة',
    '5034': 'ميدالية معدن «لؤلؤ» بشريط',
    '5035': 'ميدالية جلد «مرجان» الزرقاء',
    '5037': 'ميدالية جلد «زبرجد» العسلية',
    '5038': 'ميدالية جلد «لازورد» الكحلية',
    '5039': 'ميدالية معدن «عنبر» السوداء المستطيلة',
    # عمار 25 ك1 2026: «وغير اسمه يعني بدال البان اخترع اسم انت عربي» (إيلبن اسم المورّد)
    '7128': 'درع «إكليل» الدائري بعلبة',
}
# نفس الصورة بالضبط على كودين: صفحة وحدة، والكود التاني بيضل بالبحث
MDST_SAME = {'MDST119': 'MDST26', 'MDST87': 'MDST20'}


# المطبوعات الورقية بالمركزين (عمار 24 ك1: «المطبوعات الورقية هي اللي بليبيا، حط المنتجات التركية كمان خليها تظهر»): صفحة المطبوعة
# بالموقع ورقمها بإسطنبول من نفس الشغلة بالبوابة (MD-TR-2 وMD-TR-6)، ورقم دمشق بيضل متل ما هو. لسوريا من دمشق ولباقي الأسواق
# من إسطنبول (store.js). الأكياس وفرشة السيارة مطبوعات ورقية بصفحاتهم، مو «مطاعم ومقاهي».
PAPER_TR = {'KART-N': '8061', 'BRO': '8029', 'ETK': '8051', 'ANT': '8068', 'DOSYA': '8064', 'ZARF': '8055', 'DFB': '8043', 'DFB-T': '8046',
            'BP-01': '9023', 'KCN': '9017', 'MD-PR-0001': '8039', 'MD-PR-0002': '8040', 'MD-PR-0004': '8041', 'MD-PR-0005': '8069',
            'MD-PR-0006': '8067', 'MD-PR-0007': '8070', 'MD-PR-0008': '8032', 'MD-PR-0009': '8066', 'MD-PR-0011': '8060',
            'MD-PR-0012': '8047', 'MD-PR-0013': '9021', 'MD-PR-0014': '8056', 'MD-PR-0015': '9018'}


def paper_centres(out):
    for k, n in PAPER_TR.items():
        o = out[k]
        if o['c'] == ['SY']:
            o.update(n=n, sy=o['n'], c=['SY', 'TR'], s='paper')


def group_of(s, u):
    return SEC_GROUP.get(s) or GROUP.get(u, 5)


LY_PRICES = '/mnt/project-files/madarek-claude/ملفات-المشروع/claude/murammem/libya-catalog/أسعار ليبيا - المنارة ×1.7 - داخلي.xlsx'


def ly_colours():
    """ألوان كتالوج ليبيا بترتيب تنويعاتها (MD-LY-001-V01 أول سطر للموديل)."""
    import openpyxl
    rows = list(openpyxl.load_workbook(LY_PRICES, read_only=True).worksheets[0].iter_rows(values_only=True))[1:]
    by = {}
    for r in rows:
        by.setdefault(r[1], []).append(r[4] or '')
    return by


def main(codes_path, items_path, stop_path):
    portal = json.load(open(codes_path))
    items = {x['c']: x for x in json.load(open(items_path))}
    stop = set(json.load(open(stop_path)))
    catalog = json.load(open(os.path.join(ROOT, 'content/catalog.json')))['products']
    out = {}
    used = {}
    for x in portal:
        num = x['new'].split('-')[0]
        cs = {c.split('-')[0]: c.split('-')[1] for c in x['codes'].split(' / ')}
        out[x['old']] = dict(n=num, v=int(x['new'].split('-')[1]) if '-' in x['new'] else 0, c=sorted(cs), sy=cs.get('SY') if cs.get('SY') != num else None,
                             s=x['s'], u=x['u'], name=x['name'])
        used.setdefault(int(num[0]), set()).add(int(num))
    nxt = {g: max(v) + 1 for g, v in used.items()}
    sy_paper = max([int(o['sy']) for o in out.values() if o['sy']] + [8500]) + 1
    known = set(out) | {base(k) for k in out}
    for p in sorted(catalog, key=lambda p: [int(t) if t.isdigit() else t for t in re.split(r'(\d+)', p.get('sku') or '')]):
        sku = p.get('sku') or ''
        if not sku or sku in known or sku in stop or base(sku) in stop or sku in MDV:
            continue
        it = items.get(sku)
        if not it:
            continue
        g = group_of(it['s'], it['u'])
        cs = (['SY'] if it.get('dm') else []) + (['TR'] if it.get('ist') or not it.get('dm') else [])
        num = nxt.setdefault(g, g * 1000 + 1)
        nxt[g] += 1
        o = dict(n=str(num), v=0, c=cs, sy=None, s=it['s'], u=it['u'], name=p['name'])
        if g == 8 and 'SY' in cs and 'TR' in cs:
            o['sy'] = str(sy_paper); sy_paper += 1
        elif g == 8 and cs == ['SY']:
            o['n'] = str(sy_paper); sy_paper += 1; nxt[g] -= 1
        out[sku] = o
    sys.path.insert(0, os.path.join(ROOT, 'lib'))
    from colours import letters
    if os.path.exists(LY_PRICES):
        for model, cols in ly_colours().items():
            for i, l in enumerate(letters(cols), 1):
                k = '%s-V%02d' % (model, i)
                if k in out and l:
                    out[k]['col'] = l
                    out[k]['colour'] = cols[i - 1]
    for k, o in out.items():
        if k.startswith('MDST') or (items.get(k) or {}).get('dm') == 'ST':
            o['st'] = 1
    for name, members in MDST_GROUPS:
        here = [m for m in members if m[0] in out]
        if not here:
            continue
        head = out[here[0][0]]
        for k, l in members:
            if k in out:
                out[k].update(n=head['n'], sy=head['sy'], name=name, col=l, grp=here[0][0])
    for k, m in MDST_SAME.items():
        if k in out and m in out:
            out[m].setdefault('grp', m)
            out[k] = dict(out[m], same=m)
    for k, o in out.items():
        if k.startswith('MDST') and o['n'] in NAMES:
            o['name'] = NAMES[o['n']]
    # الأعلام كلها من إسطنبول، إلا يلي بمخزن دمشق، وبالهدايا الدعائية دمشق بس لبضاعة المخزن والباقي من إسطنبول (عمار 23 ك1:
    # «المنتجات اللي بدمشق هي فقط منتجات المخزن اللي في دمشق هي بالهدايا الدعائيه فقط»)
    for k, o in out.items():
        if (o['n'].startswith('6') or o['s'] == 'gifts') and not o.get('st') and o['c'] != ['LY']:
            o['c'] = ['TR']
            o['sy'] = None
    # صناديق الهدايا شغلنا بدمشق (عمار 24 ك1: «الصناديق هي الجلدية والحقيبة والمزاييق والكذا، كله شغل سوريا هذا»)، وكيس «الإهداء» معهن («اي»)
    for i in range(1, 10):
        if 'MD-GB-%04d' % i in out:
            out['MD-GB-%04d' % i].update(c=['SY'], sy=None)
    # العروض: الباقة من المركز يلي فيه قطعها (عمار 24 ك1: «العروض اللي المنتجات موجودة بتركيا هي بتركيا»). كل باقات الهدايا الحالية
    # قطعها من إسطنبول، وباقتين المطبوعات متل الورقيات: لسوريا من دمشق ولباقي الأسواق من إسطنبول. عرض من سوريا بس إذا كل قطعه
    # من مخزن الشام، وبعد موافقة عمار عليه.
    for k in ('MD-OF-0001', 'MD-OF-0002', 'MD-OF-0003', 'MD-OF-0004'):
        if k in out:
            out[k]['c'] = ['TR']
    for k in ('MD-OF-0005', 'MD-OF-0006'):
        if k in out:
            out[k]['c'] = ['SY', 'TR']
    paper_centres(out)
    for k, st in MDV.items():
        if st in out:
            out[k] = dict(out[st], same=st)
    # منتجات إلها صفحة وعم تنعمل: بالمطبوعات، مو مع «مطاعم ومقاهي قريباً» (خطة عمار 24 ك1 2026)
    for k in ('KCN', 'MD-PR-0003', 'MD-PR-0010', 'MD-PR-0011', 'MD-PR-0015'):
        if k in out:
            out[k]['s'] = 'paper'
    # حمّالات الأقلام وقاعدة الماوس مع مستلزمات المكتب، مو مع الأقلام والأكواب
    for k in SUB_OFFICE:
        if k in out:
            out[k]['u'] = 'office'
    json.dump(out, open(os.path.join(ROOT, 'data/codes_2027.json'), 'w'), ensure_ascii=False, separators=(',', ':'), sort_keys=True)
    print(len(out), 'codes')


def code_of(o, centre):
    """الكود الكامل بمركز: SY-1023/R (حرف اللون من lib/colours.py)."""
    n = o['sy'] if centre == 'SY' and o.get('sy') else o['n']
    return f'{centre}-{n}' + (f'/{o["col"]}' if o.get('col') else '')


if __name__ == '__main__':
    main(*sys.argv[1:4])
