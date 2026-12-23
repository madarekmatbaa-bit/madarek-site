/* السوق والمتجر (عمار 23 ك1 2026): أول زيارة السوق من بلد الزائر، والاختيار بينحفظ بالمتصفح.
   زر «السوق» بالراس بكل صفحة، والمتجر بصفحة «المنتجات» بيعرض منتجات مراكز السوق بس، بالكود الجديد ومدة كل مركز. */
(function () {
  'use strict';
  var d = document, KEY = 'mdk-market';
  if ((d.documentElement.lang || 'ar') !== 'ar') return;
  function $(id) { return d.getElementById(id); }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  var FLAG = {
    sy: '<svg viewBox="0 0 30 20" aria-hidden="true"><rect width="30" height="20" fill="#007a3d"/><rect y="6.67" width="30" height="6.67" fill="#fff"/><rect y="13.33" width="30" height="6.67" fill="#000"/><g fill="#ce1126"><circle cx="9" cy="10" r="1.6"/><circle cx="15" cy="10" r="1.6"/><circle cx="21" cy="10" r="1.6"/></g></svg>',
    iq: '<svg viewBox="0 0 30 20" aria-hidden="true"><rect width="30" height="20" fill="#ce1126"/><rect y="6.67" width="30" height="6.67" fill="#fff"/><rect y="13.33" width="30" height="6.67" fill="#000"/><rect x="9" y="9.2" width="12" height="1.6" rx=".8" fill="#007a3d"/></svg>',
    ly: '<svg viewBox="0 0 30 20" aria-hidden="true"><rect width="30" height="20" fill="#239e46"/><rect width="30" height="15" fill="#000"/><rect width="30" height="5" fill="#e70013"/><circle cx="14" cy="10" r="3" fill="#fff"/><circle cx="14.9" cy="10" r="2.4" fill="#000"/><circle cx="17.6" cy="10" r=".9" fill="#fff"/></svg>',
    tr: '<svg viewBox="0 0 30 20" aria-hidden="true"><rect width="30" height="20" fill="#e30a17"/><circle cx="11" cy="10" r="5" fill="#fff"/><circle cx="12.3" cy="10" r="4" fill="#e30a17"/><path d="M16.6 10l4.2-1.4-2.6 3.6V7.8l2.6 3.6z" fill="#fff"/></svg>',
    intl: '<svg viewBox="0 0 20 20" aria-hidden="true"><circle cx="10" cy="10" r="8.5" fill="none" stroke="currentColor" stroke-width="1.4"/><path d="M1.5 10h17M10 1.5c2.6 2.4 3.6 5.2 3.6 8.5S12.6 16.1 10 18.5M10 1.5C7.4 3.9 6.4 6.7 6.4 10s1 6.1 3.6 8.5" fill="none" stroke="currentColor" stroke-width="1.2"/></svg>'
  };
  var MK = {
    sy: { name: 'سوريا', h: 'منتجات سوق سوريا', lead: 'من مركز دمشق ومركز إسطنبول، وعلى كل منتج مكان تنفيذه ومدته.', show: ['SY', 'TR'], wa: '963980243748' },
    iq: { name: 'العراق', h: 'منتجات سوق العراق', lead: 'نجهّز طلبك في مركز دمشق أو مركز إسطنبول ونشحنه إلى العراق.', show: ['SY', 'TR'], wa: '905510059096' },
    ly: { name: 'ليبيا', h: 'منتجات سوق ليبيا', lead: 'بضاعة مركز ليبيا جاهزة في ليبيا، والباقي نشحنه من إسطنبول جوًا أو بحرًا.', show: ['LY', 'TR'], wa: '905510059096' },
    tr: { name: 'تركيا', h: 'منتجات سوق تركيا', lead: 'منتجات مركز إسطنبول.', show: ['TR'], wa: '905510059096' },
    intl: { name: 'الدولي', h: 'كل المنتجات', lead: 'منتجات كل مراكزنا: دمشق وإسطنبول وليبيا. نحدد لك المركز والمدة مع عرض السعر.', show: ['SY', 'TR', 'LY'], wa: '905510059096' }
  };
  var ORDER = ['sy', 'iq', 'ly', 'tr', 'intl'];
  var CC = { SY: 'sy', IQ: 'iq', LY: 'ly', TR: 'tr' };
  // إذا التخزين مسكّر منحفظ بكوكي للجلسة، حتى ما ترجع النافذة بكل صفحة
  function saved() { try { var v = localStorage.getItem(KEY); if (v) return v; } catch (e) {} var c = d.cookie.match(/(?:^|; )mdk-market=(\w+)/); return c ? c[1] : null; }
  function save(m) { try { localStorage.setItem(KEY, m); } catch (e) { d.cookie = 'mdk-market=' + m + '; path=/; SameSite=Lax'; } }
  var cur = MK[saved()] ? saved() : null;

  /* الزر بالراس والنافذة */
  var pop;
  function label() {
    var m = cur || 'intl';
    [].forEach.call(d.querySelectorAll('[data-market-label]'), function (el) { el.innerHTML = '<i class="mk-flag">' + FLAG[m] + '</i><span>' + MK[m].name + '</span>'; });
  }
  function choose(m, first) {
    var dlg = pop || (pop = build());
    dlg.querySelector('.mk-note').hidden = !first;
    [].forEach.call(dlg.querySelectorAll('[data-mk]'), function (b) { b.setAttribute('aria-pressed', b.getAttribute('data-mk') === (m || cur || 'intl') ? 'true' : 'false'); });
    if (dlg.showModal) dlg.showModal(); else dlg.setAttribute('open', '');
  }
  function build() {
    var dlg = d.createElement('dialog');
    dlg.className = 'mk-dlg';
    dlg.setAttribute('aria-label', 'اختر السوق');
    dlg.innerHTML = '<form method="dialog"><b class="mk-h">اختر السوق</b><p class="mk-note">لم نتعرّف على بلدك. اختر سوقك لترى منتجاته ومدد تنفيذها، أو ابقَ على الدولي لترى منتجات كل المراكز.</p><div class="mk-list">'
      + ORDER.map(function (k) { return '<button value="' + k + '" data-mk="' + k + '"><i class="mk-flag">' + FLAG[k] + '</i><span>' + MK[k].name + '</span></button>'; }).join('')
      + '</div></form>';
    dlg.addEventListener('close', function () {
      var v = dlg.returnValue;
      if (MK[v]) { cur = v; save(v); label(); render(true); }
      else if (!cur) { cur = 'intl'; save('intl'); label(); }
    });
    dlg.addEventListener('click', function (e) { if (e.target === dlg) dlg.close(); });
    d.body.appendChild(dlg);
    return dlg;
  }
  d.addEventListener('click', function (e) { var b = e.target.closest && e.target.closest('[data-market-open]'); if (b) { e.preventDefault(); choose(); } });

  /* المتجر */
  var box = $('mstore'), data = null, st = { sec: 'gifts', sub: 'all', org: 'all', q: '', shown: 48 };
  function centres(x) { return x.c.split(','); }
  function seen(x) { var s = MK[cur || 'intl'].show; return centres(x).some(function (c) { return s.indexOf(c) >= 0; }); }
  function main(x) {
    var s = MK[cur || 'intl'].show, cs = centres(x);
    for (var i = 0; i < s.length; i++) if (cs.indexOf(s[i]) >= 0) return s[i];
    return cs[0];
  }
  function code(x, c) { return x.k ? c + '-' + (c === 'SY' && x.y ? x.y : x.k) : ''; }
  function where(x) {
    var m = cur || 'intl', c = main(x);
    if (c === 'SY') return { cls: 'sy', t: m === 'iq' ? 'من دمشق · 2 إلى 3 أسابيع' : x.st ? 'جاهز في مخزن دمشق' : (x.sv ? 'خدمة في دمشق' : 'يُنفّذ في دمشق') };
    if (c === 'LY') return { cls: 'ly', t: 'جاهز في مركز ليبيا' };
    if (m === 'sy') return { cls: 'tr', t: 'من إسطنبول · 2 إلى 3 أسابيع' };
    if (m === 'iq') return { cls: 'tr', t: 'من إسطنبول · أسبوعان' };
    if (m === 'ly') return { cls: 'tr', t: 'من إسطنبول · جوي أو بحري' };
    return { cls: 'tr', t: 'من مركز إسطنبول' };
  }
  var DOT = { sy: '<i class="ms-dot"></i>', ly: '<i class="ms-dot is-ly"></i>', tr: '<i class="ms-flag">' + FLAG.tr + '</i>' };
  function local(x) { var c = main(x); return c === 'SY' || c === 'LY'; }
  function qOf() { return norm(st.q).replace(/^(sy|tr|ly|cn)-/, '').replace(/\/.*$/, ''); }
  function norm(s) { return String(s || '').toLowerCase().replace(/[أإآ]/g, 'ا').replace(/ة/g, 'ه').replace(/ى/g, 'ي').replace(/\s+/g, ' ').trim(); }
  function list() {
    var q = qOf();
    var a = data.p.filter(seen);
    if (q) a = a.filter(function (x) { return x._n.indexOf(q) >= 0 || (x.k && (x.k.indexOf(q) === 0 || (x.y && x.y.indexOf(q) === 0))) || (x.o && x.o.toLowerCase().indexOf(q) >= 0); });
    else {
      a = a.filter(function (x) { return x.s === st.sec; });
      if (st.sec === 'gifts' && st.sub !== 'all') a = a.filter(function (x) { return x.u === st.sub; });
    }
    if (st.org === 'a') a = a.filter(local);
    if (st.org === 'b') a = a.filter(function (x) { return !local(x); });
    return a.sort(function (x, y) { return (local(y) - local(x)) || ((y.t ? 1 : 0) - (x.t ? 1 : 0)) || (x.k > y.k ? 1 : -1); });
  }
  function wa(x) {
    var c = code(x, main(x));
    var msg = 'مرحباً مدارك، أريد عرض سعر — ' + MK[cur || 'intl'].name + '\n' + x.n + (c ? '\nكود المنتج: ' + c : '');
    return 'https://wa.me/' + MK[cur || 'intl'].wa + '?text=' + encodeURIComponent(msg);
  }
  function card(x) {
    var w = where(x), c = main(x), k = code(x, c);
    var media = x.t ? '<span class="ms-ph"><img src="' + esc(x.t) + '" alt="" width="430" height="430" loading="lazy" decoding="async"></span>'
      : '<span class="ms-ph ms-svc"><b>' + (x.sv ? 'خدمة في دمشق' : 'مدارك') + '</b><small>صورة الشغل بتنحط هون</small></span>';
    var href = x.h || wa(x), ext = x.h ? '' : ' target="_blank" rel="noopener"';
    return '<a class="ms-card" href="' + esc(href) + '"' + ext + '>' + media + '<span class="ms-body">'
      + (k ? '<bdi class="ms-code">' + esc(k) + '</bdi>' : '') + '<b class="ms-name">' + esc(x.n) + '</b>'
      + (x.cl && x.cl.length ? '<small class="ms-v">الألوان: <bdi>' + x.cl.map(function (l) { return '/' + esc(l); }).join(' ') + '</bdi></small>' : x.v > 1 ? '<small class="ms-v">' + x.v + ' ألوان</small>' : '')
      + '<span class="ms-org is-' + w.cls + '">' + DOT[w.cls] + '<span>' + esc(w.t) + '</span></span></span></a>';
  }
  function render(reset) {
    if (!box || !data) return;
    if (reset) { st.org = 'all'; st.shown = 48; }
    var m = MK[cur || 'intl'], q = qOf(), inMk = data.p.filter(seen);
    $('ms-h').textContent = m.h;
    $('ms-lead').textContent = m.lead;
    $('ms-ship').textContent = 'عرض السعر لا يشمل الشحن، وتُضاف كلفته على الفاتورة.' + ((cur || 'intl') === 'sy' ? ' ومن إسطنبول يتوفر شحن مستعجل خلال 10 أيام بكلفة أعلى.' : '');
    var secs = data.s.filter(function (s) { return inMk.some(function (x) { return x.s === s[0]; }); });
    if (!secs.some(function (s) { return s[0] === st.sec; })) st.sec = secs.length ? secs[0][0] : 'gifts';
    $('ms-secs').innerHTML = '<ul class="m-hs-list">' + secs.map(function (s) {
      var n = inMk.filter(function (x) { return x.s === s[0]; }).length;
      return '<li><a href="#" data-s="' + s[0] + '"' + (!q && st.sec === s[0] ? ' class="is-on" aria-current="true"' : '') + '>' + esc(s[1]) + '<small>' + n + '</small></a></li>';
    }).join('') + '</ul>';
    var subs = $('ms-subs');
    subs.hidden = !!q || st.sec !== 'gifts';
    subs.innerHTML = [['all', 'الكل']].concat(data.u).filter(function (u) { return u[0] === 'all' || inMk.some(function (x) { return x.s === 'gifts' && x.u === u[0]; }); })
      .map(function (u) { return '<button type="button" data-u="' + u[0] + '" aria-pressed="' + (st.sub === u[0]) + '">' + esc(u[1]) + '</button>'; }).join('');
    var opts = m.show.length > 1 && (cur || 'intl') !== 'intl' ? [['all', 'الكل'], ['a', m.show[0] === 'LY' ? 'من مركز ليبيا' : 'من دمشق'], ['b', 'من إسطنبول']] : [];
    $('ms-org').innerHTML = opts.map(function (o) { return '<button type="button" data-o="' + o[0] + '" aria-pressed="' + (st.org === o[0]) + '">' + o[1] + '</button>'; }).join('');
    var sec = data.s.filter(function (s) { return s[0] === st.sec; })[0], a = list();
    $('ms-count').textContent = q ? a.length + ' نتيجة لـ «' + q + '»' : (sec ? sec[2] + ' · ' : '') + a.length + ' منتج';
    $('ms-grid').innerHTML = a.length ? a.slice(0, st.shown).map(card).join('') : '<p class="ms-empty">ما في نتائج. جرّب رقم أو كلمة تانية.</p>';
    var more = $('ms-more');
    more.hidden = a.length <= st.shown;
    more.textContent = 'اعرض كمان (' + Math.max(0, a.length - st.shown) + ')';
  }
  function wire() {
    $('ms-secs').addEventListener('click', function (e) { var b = e.target.closest('[data-s]'); if (!b) return; e.preventDefault(); st.sec = b.getAttribute('data-s'); st.sub = 'all'; st.q = ''; $('ms-q').value = ''; st.shown = 48; render(); });
    $('ms-subs').addEventListener('click', function (e) { var b = e.target.closest('[data-u]'); if (!b) return; st.sub = b.getAttribute('data-u'); st.shown = 48; render(); });
    $('ms-org').addEventListener('click', function (e) { var b = e.target.closest('[data-o]'); if (!b) return; st.org = b.getAttribute('data-o'); st.shown = 48; render(); });
    $('ms-more').addEventListener('click', function () { st.shown += 48; render(); });
    var t; $('ms-q').addEventListener('input', function (e) { clearTimeout(t); t = setTimeout(function () { st.q = e.target.value; st.shown = 48; render(); }, 150); });
  }
  function start() {
    label();
    if (box) {
      fetch('/data/store.json').then(function (r) { return r.json(); }).then(function (j) {
        j.p.forEach(function (x) { x._n = norm(x.n); });
        data = j; box.hidden = false; d.documentElement.classList.add('has-store'); wire(); render();
      }).catch(function () {});
    }
    if (cur) return;
    fetch('/cc', { cache: 'no-store' }).then(function (r) { return r.ok ? r.json() : {}; }).catch(function () { return {}; }).then(function (j) {
      var m = CC[(j && j.cc) || ''];
      if (m) { cur = m; save(m); label(); render(true); }
      // البلد معروف بس ما إلو سوق (الخليج وأوروبا…): الدولي بلا نافذة. النافذة بس إذا ما عرفنا البلد
      else if (j && j.cc) { cur = 'intl'; save('intl'); label(); render(true); }
      else { label(); choose('intl', true); }
    });
  }
  if (d.readyState === 'loading') d.addEventListener('DOMContentLoaded', start); else start();
})();
