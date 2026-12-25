/* السوق والمتجر (عمار 23 ك1 2026): أول زيارة السوق من بلد الزائر، والاختيار بينحفظ بالمتصفح.
   زر «السوق» بالراس بكل صفحة، والمتجر بصفحة «المنتجات» بيعرض منتجات مراكز السوق بس، بالكود الجديد ومدة كل مركز. */
(function () {
  'use strict';
  var d = document, KEY = 'mdk-market';
  /* الإنكليزي والتركي (خطة عمار 24 ك1): نفس السوق والسلة وصفحة المنتج. المتجر المرتّب بالأقسام (#mstore) بالعربي بس */
  var LANG = (d.documentElement.lang || 'ar').slice(0, 2), SHOP = { ar: '/shop/', en: '/en/shop/', tr: '/tr/urunler/' }[LANG] || '/shop/';
  var WORDS = {
    'سوريا': ['Syria', 'Suriye'], 'العراق': ['Iraq', 'Irak'], 'ليبيا': ['Libya', 'Libya'], 'تركيا': ['Türkiye', 'Türkiye'], 'الدولي': ['International', 'Uluslararası'],
    'دمشق': ['Damascus', 'Şam'], 'إسطنبول': ['Istanbul', 'İstanbul'], 'الصين': ['China', 'Çin'],
    'السوق': ['Market', 'Pazar'], 'اختر السوق': ['Choose your market', 'Pazarınızı seçin'], 'السلة': ['Basket', 'Sepet'], 'الكمية': ['Quantity', 'Adet'], 'اللون': ['Colour', 'Renk'],
    'لم نتعرّف على بلدك. اختر سوقك لترى منتجاته ومدد تنفيذها، أو ابقَ على الدولي لترى منتجات كل المراكز.': ['We could not detect your country. Choose your market to see delivery times, or stay on International.', 'Ülkenizi belirleyemedik. Teslim sürelerini görmek için pazarınızı seçin veya Uluslararası’nda kalın.'],
    'مرحباً مدارك، أريد عرض سعر لهذه المنتجات': ['Hello Madarek, I would like a quote for these products', 'Merhaba Madarek, bu ürünler için teklif istiyorum'],
    'مرحباً مدارك، أريد عرض سعر': ['Hello Madarek, I would like a quote', 'Merhaba Madarek, teklif istiyorum'],
    'مرحباً مدارك، أريد أن أسأل عن هذا المنتج': ['Hello Madarek, I have a question about this product', 'Merhaba Madarek, bu ürün hakkında bilgi almak istiyorum'],
    'ملاحظات': ['Notes', 'Notlar'], 'كود المنتج': ['Product code', 'Ürün kodu'],
    'لم تضف منتجات بعد. أضفها من صفحة المنتجات، أو اطلب عرض سعر مباشرة.': ['Your basket is empty. Add products from their pages, or request a quote directly.', 'Sepetiniz boş. Ürün sayfalarından ekleyin veya doğrudan teklif isteyin.'],
    'اطلب عرض سعر مباشرة': ['Request a quote directly', 'Doğrudan teklif isteyin'], 'تصفّح المنتجات': ['Browse products', 'Ürünlere göz atın'],
    'احذف': ['Remove', 'Sil'], 'ملاحظات (الألوان، الشعار، الموعد)': ['Notes (colours, logo, deadline)', 'Notlar (renk, logo, termin)'],
    'يصل طلبك إلى مبيعات سوق {m} عبر واتساب، ويرسل لك المندوب عرض السعر.': ['Your request goes to our {m} sales team on WhatsApp, and they send you the quote.', 'Talebiniz WhatsApp üzerinden {m} satış ekibimize ulaşır; teklifi size gönderirler.'],
    'أرسل طلب عرض السعر': ['Send the quote request', 'Teklif talebini gönder'], 'إفراغ السلة': ['Empty the basket', 'Sepeti boşalt'], 'طلب عرض السعر': ['Quote request', 'Teklif talebi'], 'إغلاق': ['Close', 'Kapat'],
    'أُضيف إلى السلة': ['Added to the basket', 'Sepete eklendi'], 'السلة وطلب عرض السعر': ['Basket and quote request', 'Sepet ve teklif talebi'],
    'تُحسب المدة من يوم اعتماد التصميم.': ['Counted from the day you approve the design.', 'Süre, tasarımı onayladığınız günden itibaren hesaplanır.'],
    'اسأل عن توفره في {m}': ['Ask about availability in {m}', '{m} için stok durumunu sorun'], 'نؤكد لك التنفيذ والمدة في عرض السعر.': ['We confirm production and timing in the quote.', 'Üretimi ve süreyi teklifte teyit ederiz.'],
    'جاهز في مخزن دمشق': ['In stock in Damascus', 'Şam deposunda stokta'], 'من دمشق: من أسبوعين إلى 3 أسابيع': ['From Damascus: two to 3 weeks', 'Şam’dan: iki ile 3 hafta arası'],
    'يصل إلى العراق من أسبوعين إلى 3 أسابيع بعد اعتماد التصميم.': ['Reaches Iraq two to 3 weeks after you approve the design.', 'Tasarım onayından iki ile 3 hafta sonra Irak’a ulaşır.'],
    'التنفيذ في دمشق: من أسبوع إلى 10 أيام': ['Made in Damascus: one week to 10 days', 'Şam’da üretim: bir hafta ile 10 gün arası'],
    'الطباعة والتجهيز من أسبوع إلى 10 أيام بعد اعتماد التصميم.': ['Printing and packing take one week to 10 days after you approve the design.', 'Baskı ve hazırlık, tasarım onayından sonra bir hafta ile 10 gün sürer.'],
    'جاهز في مركز ليبيا': ['In stock in Libya', 'Libya merkezinde stokta'], 'نطبع شعارك بعد اعتماد التصميم.': ['We print your logo after you approve the design.', 'Logonuzu tasarım onayından sonra basarız.'],
    'من إسطنبول: خلال أسبوعين': ['From Istanbul: within two weeks', 'İstanbul’dan: iki hafta içinde'], 'من إسطنبول: من أسبوعين إلى 3 أسابيع': ['From Istanbul: two to 3 weeks', 'İstanbul’dan: iki ile 3 hafta arası'],
    'من مركز دمشق': ['From our Damascus centre', 'Şam merkezimizden'], 'من دمشق · من أسبوعين إلى 3 أسابيع': ['From Damascus · two to 3 weeks', 'Şam’dan · iki ile 3 hafta'],
    'يُنفّذ في دمشق · أسبوع إلى 10 أيام': ['Made in Damascus · one week to 10 days', 'Şam’da üretim · bir hafta ile 10 gün'],
    'من إسطنبول · 2 إلى 3 أسابيع': ['From Istanbul · 2 to 3 weeks', 'İstanbul’dan · 2 ile 3 hafta'], 'من إسطنبول · أسبوعان': ['From Istanbul · two weeks', 'İstanbul’dan · iki hafta'],
    'من إسطنبول · من أسبوعين إلى 3 أسابيع': ['From Istanbul · 2 to 3 weeks', 'İstanbul’dan · 2 ile 3 hafta'],
    'من مركز إسطنبول': ['From our Istanbul centre', 'İstanbul merkezimizden'], 'نؤكد لك المدة في عرض السعر.': ['We confirm the timing in the quote.', 'Süreyi teklifte teyit ederiz.'],
    'يتوفر شحن جوي عند الطلب.': ['Air freight is available on request.', 'Talep üzerine havayolu kargo mümkündür.'],
    'مستعجل؟ يتوفر شحن أسرع خلال 10 أيام بكلفة إضافية.': ['In a hurry? Faster shipping within 10 days is available at extra cost.', 'Aceleniz mi var? Ek ücretle 10 gün içinde hızlı sevkiyat mümkündür.']
  };
  function T(s, m) { var w = LANG !== 'ar' && WORDS[s] && WORDS[s][LANG === 'tr' ? 1 : 0] || s; return m ? w.replace('{m}', m) : w; }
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
    ly: { name: 'ليبيا', h: 'منتجات سوق ليبيا', lead: 'بضاعة مركز ليبيا جاهزة في ليبيا، والباقي من إسطنبول خلال أسبوعين إلى 3 أسابيع، ويتوفر شحن جوي عند الطلب.', show: ['LY', 'TR'], wa: '905510059096' },
    tr: { name: 'تركيا', h: 'منتجات سوق تركيا', lead: 'منتجات مركز إسطنبول.', show: ['TR'], wa: '905510059096' },
    intl: { name: 'الدولي', h: 'كل المنتجات', lead: 'منتجات كل مراكزنا: دمشق وإسطنبول وليبيا. نحدد لك المركز والمدة مع عرض السعر.', show: ['SY', 'TR', 'LY'], wa: '905510059096' }
  };
  // بضاعة مركز ليبيا «قريباً» (عمار 23 ك1): القيمة من marketstore.LIBYA_STOCK_SOON وقت البناء
  var LY_SOON = /*LY_SOON*/false;
  var ORDER = ['sy', 'iq', 'ly', 'tr', 'intl'];
  var CC = { SY: 'sy', IQ: 'iq', LY: 'ly', TR: 'tr' };
  // إذا التخزين مسكّر منحفظ بكوكي للجلسة، حتى ما ترجع النافذة بكل صفحة
  function saved() { try { var v = localStorage.getItem(KEY); if (v) return v; } catch (e) {} var c = d.cookie.match(/(?:^|; )mdk-market=(\w+)/); return c ? c[1] : null; }
  function save(m) { try { localStorage.setItem(KEY, m); } catch (e) { d.cookie = 'mdk-market=' + m + '; path=/; SameSite=Lax'; } }
  var cur = MK[saved()] ? saved() : null;


  /* السلة (عمار 23 ك1: «بالموقع سلة… يحط انه ارسالها لمندوب المبيعات حسب السوق تبعه»، و«فوق مكان اطلب عرض سعر خليها تكون السلة»):
     الزبون بيضيف المنتجات بكمياتها، والطلب بيروح واتساب لرقم سوقه، ورقم المبيعات بيحوّله للمندوب حسب البلد (البوابة) */
  var CKEY = 'mdk-cart', BASKET = '<svg class="ico" viewBox="0 0 24 24" aria-hidden="true" width="20" height="20"><path d="M3 9h18l-1.6 9.2a2 2 0 0 1-2 1.8H6.6a2 2 0 0 1-2-1.8L3 9Z M8 9l2.5-5M16 9l-2.5-5" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  var cart = [];
  try { cart = JSON.parse(localStorage.getItem(CKEY) || '[]') || []; } catch (e) { cart = []; }
  // يلي ضاف صنف من مركز ليبيا قبل الحجب: بينشال من سلته
  if (LY_SOON && cart.some(isLy)) { cart = cart.filter(function (x) { return !isLy(x); }); try { localStorage.setItem(CKEY, JSON.stringify(cart)); } catch (e) {} }
  function isLy(x) { return String(x && x.c || '').indexOf('LY-') === 0; }
  function keep() { try { localStorage.setItem(CKEY, JSON.stringify(cart)); } catch (e) {} badge(); }
  function badge() {
    var n = cart.length;
    [].forEach.call(d.querySelectorAll('[data-cart-open]'), function (el) {
      var b = el.querySelector('.ct-n');
      if (!b) { b = d.createElement('i'); b.className = 'ct-n'; el.appendChild(b); }
      b.textContent = n ? String(n) : ''; b.hidden = !n;
    });
  }
  function pickCode(codes) {
    var cs = String(codes || '').split(',').filter(Boolean), m = cur || 'intl', want = { sy: ['SY', 'TR'], iq: ['TR', 'SY'], ly: ['LY', 'TR'], tr: ['TR'], intl: /^SY-[89]/.test(cs[0] || '') ? ['TR'] : [] }[m];
    for (var i = 0; i < want.length; i++) for (var j = 0; j < cs.length; j++) if (cs[j].indexOf(want[i] + '-') === 0) return cs[j];
    return cs[0] || '';
  }
  // كمية السلة حسب المنتج (build.cart_qty): المطبوعات من أقل كمية إلها، والباقي 100
  var CART_Q = /*CART_Q*/{};
  function baseQ(c) { return CART_Q[(String(c || '').split('/')[0].split('-')[1])] || 100; }
  function minQ(c) { var q = baseQ(c); return q > 100 ? q : 1; }
  function addItem(it) {
    if (!it.q) it.q = baseQ(it.c);
    for (var i = 0; i < cart.length; i++) if (cart[i].c === it.c && cart[i].n === it.n && (cart[i].o || '') === (it.o || '')) { cart[i].q = (cart[i].q || 0) + it.q; keep(); return; }
    cart.push({ c: it.c, n: it.n, o: it.o || '', t: it.t || '', q: it.q }); keep();
  }
  var cdlg;
  function sendHref() {
    var m = MK[cur || 'intl'], note = cdlg && cdlg.querySelector('.ct-note') ? cdlg.querySelector('.ct-note').value.trim() : '';
    var lines = cart.map(function (x, i) { return (i + 1) + '. ' + (x.c ? x.c + ' · ' : '') + x.n + (x.o ? ' · ' + x.o : '') + ' · ' + T('الكمية') + ': ' + x.q; });
    var msg = T('مرحباً مدارك، أريد عرض سعر لهذه المنتجات') + ' — ' + T('السوق') + ': ' + T(m.name) + '\n' + lines.join('\n') + (note ? '\n' + T('ملاحظات') + ': ' + note : '');
    return 'https://wa.me/' + m.wa + '?text=' + encodeURIComponent(msg);
  }
  function direct() {
    var m = MK[cur || 'intl'];
    return 'https://wa.me/' + m.wa + '?text=' + encodeURIComponent(T('مرحباً مدارك، أريد عرض سعر') + ' — ' + T('السوق') + ': ' + T(m.name));
  }
  function drawCart() {
    var m = MK[cur || 'intl'], body = cdlg.querySelector('.ct-body');
    if (!cart.length) {
      body.innerHTML = '<p class="ct-empty">' + T('لم تضف منتجات بعد. أضفها من صفحة المنتجات، أو اطلب عرض سعر مباشرة.') + '</p>'
        + '<div class="ct-acts"><a class="m-btn m-btn-primary" href="' + esc(direct()) + '" target="_blank" rel="noopener">' + T('اطلب عرض سعر مباشرة') + '</a><a class="ct-link" href="' + SHOP + '">' + T('تصفّح المنتجات') + '</a></div>';
      return;
    }
    body.innerHTML = '<ul class="ct-list">' + cart.map(function (x, i) {
      return '<li><span class="ct-ph">' + (x.t ? '<img src="' + esc(x.t) + '" alt="" width="64" height="64" loading="lazy">' : '') + '</span>'
        + '<span class="ct-txt">' + (x.c ? '<bdi class="ms-code">' + esc(x.c) + '</bdi>' : '') + '<b>' + esc(x.n) + '</b>' + (x.o ? '<small>' + esc(x.o) + '</small>' : '') + '</span>'
        + '<label class="ct-q"><span>' + T('الكمية') + '</span><input type="number" min="' + minQ(x.c) + '" step="1" inputmode="numeric" value="' + esc(x.q) + '" data-q="' + i + '"></label>'
        + '<button type="button" class="ct-x" data-x="' + i + '" aria-label="' + T('احذف') + ' ' + esc(x.n) + '">×</button></li>';
    }).join('') + '</ul>'
      + '<label class="ct-nl"><span>' + T('ملاحظات (الألوان، الشعار، الموعد)') + '</span><textarea class="ct-note" rows="2"></textarea></label>'
      + '<p class="ct-to">' + esc(T('يصل طلبك إلى مبيعات سوق {m} عبر واتساب، ويرسل لك المندوب عرض السعر.', T(m.name))) + '</p>'
      + '<div class="ct-acts"><a class="m-btn m-btn-primary ct-send" href="' + esc(sendHref()) + '" target="_blank" rel="noopener">' + T('أرسل طلب عرض السعر') + '</a><button type="button" class="ct-link" data-clear>' + T('إفراغ السلة') + '</button></div>';
  }
  function openCart() {
    if (!cdlg) {
      cdlg = d.createElement('dialog'); cdlg.className = 'mk-dlg ct-dlg'; cdlg.setAttribute('aria-label', T('طلب عرض السعر'));
      cdlg.innerHTML = '<div class="ct-head"><b class="mk-h">' + T('طلب عرض السعر') + '</b><button type="button" class="ct-close" aria-label="' + T('إغلاق') + '">×</button></div><div class="ct-body"></div>';
      d.body.appendChild(cdlg);
      cdlg.addEventListener('click', function (e) {
        if (e.target === cdlg || e.target.closest('.ct-close')) { cdlg.close(); return; }
        var x = e.target.closest('[data-x]'); if (x) { cart.splice(+x.getAttribute('data-x'), 1); keep(); drawCart(); return; }
        if (e.target.closest('[data-clear]')) { cart = []; keep(); drawCart(); return; }
        var sd = e.target.closest('.ct-send'); if (sd) sd.href = sendHref();
      });
      // الأقل من كمية المنتج بترجع لأقل كمية بعد ما يخلص الكتابة
      cdlg.addEventListener('change', function (e) {
        var q = e.target.getAttribute && e.target.getAttribute('data-q');
        if (q != null && cart[+q].q < minQ(cart[+q].c)) { e.target.value = cart[+q].q = minQ(cart[+q].c); keep(); }
      });
      cdlg.addEventListener('input', function (e) {
        var q = e.target.getAttribute && e.target.getAttribute('data-q');
        if (q != null) { var v = Math.max(1, parseInt(e.target.value, 10) || 1); cart[+q].q = v; keep(); }
        var sd = cdlg.querySelector('.ct-send'); if (sd) sd.href = sendHref();
      });
    }
    drawCart();
    if (cdlg.showModal) cdlg.showModal(); else cdlg.setAttribute('open', '');
  }
  function toast(t) {
    var el = d.createElement('div'); el.className = 'ct-toast'; el.setAttribute('role', 'status'); el.textContent = t; d.body.appendChild(el);
    setTimeout(function () { el.remove(); }, 2200);
  }
  d.addEventListener('click', function (e) {
    if (!e.target.closest) return;
    var o = e.target.closest('[data-cart-open]'); if (o) { e.preventDefault(); openCart(); return; }
    var a = e.target.closest('[data-cart-add]');
    if (a) {
      e.preventDefault();
      var it = { c: pickCode(a.getAttribute('data-codes')), n: a.getAttribute('data-n'), t: a.getAttribute('data-t') };
      if (pdp && pdp.contains(a)) { var ch = chosen(); it.o = ch.o; it.q = ch.q; if (ch.l && it.c) it.c += '/' + ch.l; if (ch.t) it.t = ch.t; }
      addItem(it);
      toast(T('أُضيف إلى السلة'));
    }
  });

  /* روابط الأقسام بالقوائم والرئيسية: الرابط نفسه صفحة القسم (SEO وبلا JS)، والكبسة بتفتح المتجر على هالقسم بسوق الزبون */
  function secHref(v) { var p = v.split('/'); return '/shop/?sec=' + p[0] + (p[1] ? '&sub=' + p[1] : ''); }
  d.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[data-sec]');
    if (a && LANG === 'ar') a.href = secHref(a.getAttribute('data-sec'));
  }, true);
  /* صفحة المنتج (خطة عمار 24 ك1): الكود والمدة ومركز التنفيذ حسب سوق الزبون، واللون والكمية بيروحوا مع السلة والسؤال */
  var pdp = d.querySelector('.m-pdp'), NAMES = { SY: 'دمشق', TR: 'إسطنبول', LY: 'ليبيا', CN: 'الصين' };
  function chosen() {
    var out = { q: 0, o: '', l: '', t: '' }, opts = [], sw = pdp.querySelector('.m-sws [aria-checked=true]'), qi = $('pq');
    if (sw) {
      out.l = sw.getAttribute('data-l'); opts.push(T('اللون') + ': ' + sw.getAttribute('data-n'));
      var th = pdp.querySelector('.m-g-thumbs button[data-i="' + sw.getAttribute('data-i') + '"] img'); if (th) out.t = th.getAttribute('src');
    }
    [].forEach.call(pdp.querySelectorAll('.m-opts-form .m-opt-row'), function (r) {
      var on = r.querySelector('.mdk-opt.is-on'), lb = r.querySelector('p').textContent.trim();
      if (!on) return;
      var v = on.textContent.trim();
      if (/كمية|العدد|quantity|qty|adet|miktar/i.test(lb)) { out.q = parseInt(v.replace(/[^0-9]/g, ''), 10) || 0; if (!/^[0-9,. ]+$/.test(v)) opts.push(lb + ': ' + v); }
      else opts.push(lb + ': ' + v);
    });
    if (qi) out.q = Math.max(+qi.min || 1, parseInt(qi.value, 10) || 1);
    if (!out.q) out.q = 1;
    out.o = opts.join(LANG === 'ar' ? '، ' : ', ');
    return out;
  }
  function askHref() {
    var m = MK[cur || 'intl'], b = pdp.querySelector('[data-cart-add]'), ch = chosen(), c = pickCode(b.getAttribute('data-codes'));
    if (c && ch.l) c += '/' + ch.l;
    return 'https://wa.me/' + m.wa + '?text=' + encodeURIComponent(T('مرحباً مدارك، أريد أن أسأل عن هذا المنتج') + ' — ' + T('السوق') + ': ' + T(m.name) + '\n' + b.getAttribute('data-n') + (c ? '\n' + T('كود المنتج') + ': ' + c : '')
      + (ch.o ? '\n' + ch.o : '') + (ch.q > 1 ? '\n' + T('الكمية') + ': ' + ch.q : '') + '\n' + location.origin + location.pathname);
  }
  function perMarket() {
    if (!pdp) return;
    var m = cur || 'intl', cs = (pdp.getAttribute('data-c') || '').split(',').filter(Boolean), x = { c: cs.join(','), s: pdp.getAttribute('data-s'), st: +pdp.getAttribute('data-st') };
    var btn = pdp.querySelector('[data-cart-add]'), code = $('pcode'), sw = pdp.querySelector('.m-sws [aria-checked=true]'), av = $('pavail');
    if (code && btn) code.textContent = pickCode(btn.getAttribute('data-codes')) + (sw && sw.getAttribute('data-l') ? '/' + sw.getAttribute('data-l') : '');
    if (!av || !cs.length || (m === 'intl' && allowed(x).length !== 1)) return;   // الدولي بيضل على سطر الصفحة: كل المراكز ومددها
    var a = allowed(x), b, s = 'تُحسب المدة من يوم اعتماد التصميم.';
    if (!a.length) { b = T('اسأل عن توفره في {m}', T(MK[m].name)); s = 'نؤكد لك التنفيذ والمدة في عرض السعر.'; }
    else if (a[0] === 'SY' && m === 'iq') { b = x.st ? 'جاهز في مخزن دمشق' : 'من دمشق: من أسبوعين إلى 3 أسابيع'; if (x.st) s = 'يصل إلى العراق من أسبوعين إلى 3 أسابيع بعد اعتماد التصميم.'; }
    else if (a[0] === 'SY') { b = x.st ? 'جاهز في مخزن دمشق' : 'التنفيذ في دمشق: من أسبوع إلى 10 أيام'; if (x.st) s = 'الطباعة والتجهيز من أسبوع إلى 10 أيام بعد اعتماد التصميم.'; }
    else if (a[0] === 'LY') { b = 'جاهز في مركز ليبيا'; s = 'نطبع شعارك بعد اعتماد التصميم.'; }
    else if (m === 'iq') b = 'من إسطنبول: خلال أسبوعين';
    else if (m === 'intl') b = 'من إسطنبول: من أسبوعين إلى 3 أسابيع';
    else if (m === 'tr') { b = 'من مركز إسطنبول'; s = 'نؤكد لك المدة في عرض السعر.'; }
    else { b = 'من إسطنبول: من أسبوعين إلى 3 أسابيع'; if (m === 'ly') s = 'يتوفر شحن جوي عند الطلب.'; else if (m === 'sy') s = 'مستعجل؟ يتوفر شحن أسرع خلال 10 أيام بكلفة إضافية.'; }
    av.querySelector('b').textContent = T(b); av.querySelector('small').textContent = T(s);
    if ($('pcentre') && a.length) $('pcentre').textContent = T(NAMES[a[0]]);
  }
  function wirePdp() {
    if (!pdp) return;
    pdp.addEventListener('click', function (e) {
      var c = e.target.closest('.m-sws button'), n = e.target.closest('.m-qtys [data-q]'), k = e.target.closest('#quote');
      if (c) {
        [].forEach.call(pdp.querySelectorAll('.m-sws button'), function (b) { b.setAttribute('aria-checked', b === c ? 'true' : 'false'); });
        $('pcol').textContent = c.getAttribute('data-n');
        var th = pdp.querySelector('.m-g-thumbs button[data-i="' + c.getAttribute('data-i') + '"]'); if (th) th.click();
        perMarket();
      }
      if (n) { $('pq').value = n.getAttribute('data-q'); mark(); }
      if (k) k.href = askHref();
    });
    function mark() { [].forEach.call(pdp.querySelectorAll('.m-qtys [data-q]'), function (b) { b.classList.toggle('is-on', b.getAttribute('data-q') === $('pq').value); }); }
    if ($('pq')) { $('pq').addEventListener('input', mark); $('pq').addEventListener('change', function () { if (+this.value < +this.min) { this.value = this.min; mark(); } }); }
  }

  /* الزر بالراس والنافذة */
  var pop;
  function label() {
    var m = cur || 'intl';
    [].forEach.call(d.querySelectorAll('[data-market-label]'), function (el) { el.innerHTML = '<i class="mk-flag">' + FLAG[m].replace('<svg ', '<svg preserveAspectRatio="xMidYMid slice" ') + '</i><span class="mk-sr">' + T('السوق') + ': ' + T(MK[m].name) + '</span>'; el.parentNode.title = T('السوق') + ': ' + T(MK[m].name); });
    awards(); perMarket(); tiles(); ramadan(); orgs(); catalogue();
  }
  // «دروع وتكريم»: كلمة «قريباً» المكتوبة وقت البناء (القوائم ومربع القسم) بتنشال بسوق سوريا وبترجع بغيره
  function awards() {
    var open = !soonSec('awards');
    [].forEach.call(d.querySelectorAll('a[data-sec="awards"]'), function (a) {
      var small = a.querySelector('small'), pic = a.querySelector('.sc-pic'), was = a._soon;
      if (small) small.hidden = open;
      if (!pic || LANG !== 'ar' || open === !!was) return;
      if (open) {
        a._soon = { pic: pic.innerHTML, n: a.querySelector('.sc-c').textContent };
        pic.innerHTML = '<img src="/media/2027/01/store/mdst113.jpg" width="1000" height="1000" alt="" loading="lazy" decoding="async">';
      } else {
        pic.innerHTML = was.pic; a.querySelector('.sc-c').textContent = was.n; a._soon = null;
      }
      a.classList.toggle('is-soon', !open);
      a.parentNode.hidden = false;
    });
  }
  // رابط الكتالوج بيفتح كتالوج سوق الزبون (القائمة من lib/catalogs.py وقت البناء)
  var CAT27 = /*CAT27*/{};
  function catalogue() {
    var u = CAT27[cur || 'intl'];
    if (u) [].forEach.call(d.querySelectorAll('[data-mcat]'), function (a) { a.setAttribute('href', u); });
  }
  // إعلان رمضان: صناديق الصورة الأصلية وكيسها شغل دمشق وما بينباعوا بتركيا ولا بليبيا، فبهالسوقين بتطلع صورة طقم من إسطنبول (24 ك1)
  var RMD_TR = ['tr', 'ly'];
  function ramadan() {
    var i = d.querySelector('.rmd-p img'), tr = RMD_TR.indexOf(cur) >= 0, was, now;
    if (!i) return;
    was = i.getAttribute('srcset'); now = was.replace(/ramadan-gifts(-tr)?(-640)?\.webp/g, 'ramadan-gifts' + (tr ? '-tr' : '') + '$2.webp');
    if (now !== was) { i.alt = tr ? 'طقم هدايا: دفتر وقلم وميدالية ومطرة' : 'علب هدايا وكيس هدايا'; i.setAttribute('srcset', now); i.src = now.split(' ')[0]; }
  }
  // العدد تحت مربعات الأقسام (الرئيسية): منتجات سوق الزبون نفسها يلي بيلاقيها جوّا القسم، مو كل المراكز مع بعض (24 ك1)
  var counts = null;
  function tiles() {
    var a = LANG === 'ar' && !box ? [].slice.call(d.querySelectorAll('.sc-t[data-sec]:not(.is-soon)')) : [];
    if (!a.length) return;
    if (!counts) {
      if (counts === null) { counts = false; near(a[0], function () { fetch('/data/store.json').then(function (r) { return r.json(); }).then(function (j) { counts = j.p; tiles(); }).catch(function () {}); }); }
      return;
    }
    a.forEach(function (t) {
      var sec = t.getAttribute('data-sec'), n = counts.filter(function (x) { return x.s === sec && seen(x); }).length;
      t.parentNode.hidden = !n;
      if (n && sec !== 'signs') t.querySelector('.sc-c').textContent = plural(n);
    });
  }
  function plural(n) { var m = n % 100; return n === 1 ? 'منتج واحد' : n === 2 ? 'منتجان' : n + (m >= 3 && m <= 10 ? ' منتجات' : m >= 11 ? ' منتجاً' : ' منتج'); }
  function near(el, fn) {
    if (!window.IntersectionObserver) return fn();
    var o = new IntersectionObserver(function (e) { if (e.some(function (x) { return x.isIntersecting; })) { o.disconnect(); fn(); } }, { rootMargin: '900px 0px' });
    o.observe(el);
  }
  function choose(m, first) {
    var dlg = pop || (pop = build());
    dlg.querySelector('.mk-note').hidden = !first;
    [].forEach.call(dlg.querySelectorAll('[data-mk]'), function (b) { b.setAttribute('aria-pressed', b.getAttribute('data-mk') === (m || cur || 'intl') ? 'true' : 'false'); });
    if (dlg.showModal) dlg.showModal(); else dlg.setAttribute('open', '');
    var on = dlg.querySelector('[data-mk][aria-pressed=true]'); if (on) on.focus();   /* بلاها أول سوق بيبيّن كأنه المختار */
  }
  function build() {
    var dlg = d.createElement('dialog');
    dlg.className = 'mk-dlg';
    dlg.setAttribute('aria-label', T('اختر السوق'));
    dlg.innerHTML = '<form method="dialog"><b class="mk-h">' + T('اختر السوق') + '</b><p class="mk-note">' + T('لم نتعرّف على بلدك. اختر سوقك لترى منتجاته ومدد تنفيذها، أو ابقَ على الدولي لترى منتجات كل المراكز.') + '</p><div class="mk-list">'
      + ORDER.map(function (k) { return '<button value="' + k + '" data-mk="' + k + '"><i class="mk-flag">' + FLAG[k] + '</i><span>' + T(MK[k].name) + '</span></button>'; }).join('')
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
  var box = $('mstore'), data = null, st = { sec: 'all', sub: 'all', org: 'all', q: '', shown: 48 };
  function centres(x) { return x.c.split(','); }
  // الأقسام حسب السوق (عمار 23 ك1): اللوحات والكانفاس بسوريا بس (ما في تنفيذ برّا)، الورقيات بسوريا من دمشق وبباقي الأسواق
  // من إسطنبول، الأعلام من إسطنبول (وبسوريا كمان يلي بمخزن دمشق)، والمنسوجات والمطاعم «قريباً» بكل الأسواق.
  // «قريباً» كمان الدروع (عمار 24 ك1: «ما فيها منتجات كثير وما لها صور أصلا»)، إلا بسوريا: درع «إكليل» من مخزن دمشق بصورته (عمار 25 ك1)
  function soonSec(s) { return s === 'food' || s === 'awards' && cur !== 'sy'; }
  function allowed(x) {
    var m = cur || 'intl', s = MK[m].show, cs = centres(x);
    if (soonSec(x.s)) return [];
    if (x.s === 'awards') s = ['SY'];
    // الورقيات والملابس وباقات المطبوعات لغير سوريا من إسطنبول، والدولي معهن (عمار 24 ك1)
    if (m === 'intl' && cs.indexOf('TR') >= 0 && (x.s === 'paper' || x.s === 'textile' || x.s === 'offers')) return ['TR'];
    if (m !== 'intl') {
      if (x.s === 'signs' && m !== 'sy') return [];
      // عروض مخزن دمشق لسوق سوريا بس (عمار 24 ك1)
      if (x.s === 'offers' && m !== 'sy' && cs.join() === 'SY') return [];
      // الملابس (عمار 23 ك1): بسوريا مركز دمشق بس، وبالأسواق يلي بتخدمها إسطنبول إسطنبول بس
      // وباقات المطبوعات بالعروض متلها (كودها بالمركزين)، وباقات الهدايا من إسطنبول لأنو قطعها هونيك (عمار 24 ك1)
      if (x.s === 'paper' || x.s === 'textile' || (x.s === 'offers' && cs.length > 1)) s = m === 'sy' ? ['SY'] : ['TR'];
      if (x.s === 'flags' && m !== 'sy') s = ['TR'];
    }
    return s.filter(function (c) { return cs.indexOf(c) >= 0; });
  }
  function seen(x) { return allowed(x).length > 0; }
  function main(x) {
    var a = allowed(x);
    return a.length ? a[0] : centres(x)[0];
  }
  function code(x, c) { return x.k ? c + '-' + (c === 'SY' && x.y ? x.y : x.k) : ''; }
  function where(x) {
    var m = cur || 'intl', c = main(x);
    if (c === 'SY') return { cls: 'sy', t: x.st ? 'جاهز في مخزن دمشق' : (m === 'iq' ? 'من دمشق · من أسبوعين إلى 3 أسابيع' : 'يُنفّذ في دمشق · أسبوع إلى 10 أيام') };
    if (c === 'LY') return { cls: 'ly', t: 'جاهز في مركز ليبيا' };
    if (m === 'sy') return { cls: 'tr', t: 'من إسطنبول · 2 إلى 3 أسابيع' };
    if (m === 'iq') return { cls: 'tr', t: 'من إسطنبول · أسبوعان' };
    if (m === 'ly') return { cls: 'tr', t: 'من إسطنبول · من أسبوعين إلى 3 أسابيع' };
    return { cls: 'tr', t: 'من مركز إسطنبول' };
  }
  var DOT = { sy: '<i class="ms-flag">' + FLAG.sy + '</i>', ly: '<i class="ms-flag">' + FLAG.ly + '</i>', tr: '<i class="ms-flag">' + FLAG.tr + '</i>' };
  /* المركز والمدة على بطاقات باقي الموقع (الرئيسية، الأقسام، المنتجات ذات الصلة، البحث)، ومنتج مو لهالسوق بيقول مركزه بس */
  function org(w) {
    var p = w.split('|'), x = { c: p[0], s: p[1], st: +p[2] }, o = where(x);
    if (!seen(x)) o = main(x) === 'SY' ? { cls: 'sy', t: 'من مركز دمشق' } : { cls: 'tr', t: 'من مركز إسطنبول' };
    return DOT[o.cls] + '<span>' + esc(T(o.t)) + '</span>';
  }
  window.mdkOrg = org;
  function orgs() { [].forEach.call(d.querySelectorAll('.m-card-org[data-w]'), function (el) { el.innerHTML = org(el.getAttribute('data-w')); }); }
  function local(x) { var c = main(x); return c === 'SY' || c === 'LY'; }
  function qOf() { return norm(st.q).replace(/^(sy|tr|ly|cn)-/, '').replace(/\/.*$/, ''); }
  /* الأكثر مبيعاً بكل سوق أول شي (عمار 24 ك1: «أول ما يفتح خلي الأشياء الأكثر مبيعا بالسوق تطلع فوق، مو يطلع القلم البلاستيك»).
     الترتيب من تقرير مبيعات المنتجات حسب النوع: كل نوع إله وزن، والأنواع بتطلع مخلوطة والأقوى أكتر. العراق والدولي على ترتيب سوريا */
  var TOP = {
    sy: { vip: 6, note: 6, penset: 2, penm: 2, elec: 2, bag: 1.4, key: 1, mug: 1, office: 0.8, desk: 0.6, misc: 0.5, watch: 0.3, penp: 0.1 },
    ly: { vip: 8, penset: 2, penm: 2, key: 1.6, note: 1.5, office: 1.4, misc: 0.8, bag: 0.6, elec: 0.6, mug: 0.6, desk: 0.6, watch: 0.3, penp: 0.1 },
    tr: { note: 6, bag: 4, penm: 2, penset: 1.5, office: 1, vip: 1, mug: 1, elec: 0.6, key: 0.6, desk: 0.6, misc: 0.4, watch: 0.3, penp: 0.1 }
  };
  // باقي الأقسام: أول كلمة بتطابق اسم المنتج بتحدد مكانه
  var TOPW = {
    flags: [/طقم علم مقام/, /مقام|تشريفات|^سارية$/, /مكتبي/],
    paper: [/^أكياس كرتون/, /أكياس/, /كرت شخصي/, /بروشور/, /ظرف|أظرف|ظروف/, /فولدر|ملفات/, /دفتر|دفاتر/, /استيكر/],
    signs: [/كانفاس/, /^فلكس/, /رول أب/, /فينيل/]
  };
  function top() { return TOP[cur] || TOP.sy; }
  function word(x) { var w = TOPW[x.s] || [], i = 0; while (i < w.length && !w[i].test(x.n)) i++; return i; }
  function best(a) {
    var w = top(), n = {};
    a.forEach(function (x, i) {
      // بضاعة الصين الجديدة أول شي (عمار 24 ك1: «خليها فوق مشان تنباع أسرع»)
      var g = (local(x) ? 0 : 1e4) - (/^MDV/.test(x.o) ? 1e3 : 0), u = x.u === 'vip' && /^جراب/.test(x.n) ? 'misc' : x.u, k = g + u;   // جراب القلم مو علبة هدايا
      n[k] = (n[k] || 0) + 1;
      x._o = g + (x.s === 'gifts' ? n[k] / (w[u] || 0.2) : word(x)); x._i = i;
    });
    return a.sort(function (x, y) { return x._o - y._o || x._i - y._i; });
  }
  /* «الكل» أول ما يفتح المتجر (عمار 24 ك1): بسوريا بضاعة الصين والأعلام بينها، وبليبيا الأكياس والورقيات أول شي */
  var LEAD = { ly: ['paper'] };
  var MIX = { sy: ['gifts', 'gifts', 'gifts', 'flags'], tr: ['gifts', 'gifts', 'paper', 'flags'] };
  function mix(a) {
    var by = {}, out = [], pat = MIX[cur] || MIX.sy, i = 0;
    a.forEach(function (x) { (by[x.s] = by[x.s] || []).push(x); });
    Object.keys(by).forEach(function (s) { by[s] = best(by[s]); });
    (LEAD[cur] || []).forEach(function (s) { out = out.concat(by[s] || []); delete by[s]; });
    var left = function () { return pat.some(function (s) { return by[s] && by[s].length; }); };
    while (left()) { var s = pat[i++ % pat.length]; if (by[s] && by[s].length) out.push(by[s].shift()); }
    data.s.forEach(function (s) { out = out.concat(by[s[0]] || []); });
    return out;
  }
  function norm(s) { return String(s || '').toLowerCase().replace(/[أإآ]/g, 'ا').replace(/ة/g, 'ه').replace(/ى/g, 'ي').replace(/\s+/g, ' ').trim(); }
  function list() {
    var q = qOf();
    var a = data.p.filter(seen);
    if (q) a = a.filter(function (x) { return x._n.indexOf(q) >= 0 || (x.k && (x.k.indexOf(q) === 0 || (x.y && x.y.indexOf(q) === 0))) || (x.o && x.o.toLowerCase().indexOf(q) >= 0); });
    else {
      if (st.sec !== 'all') a = a.filter(function (x) { return x.s === st.sec; });
      if (st.sec === 'gifts' && st.sub !== 'all') a = a.filter(function (x) { return x.u === st.sub; });
    }
    if (st.org === 'a') a = a.filter(local);
    if (st.org === 'b') a = a.filter(function (x) { return !local(x); });
    a.sort(function (x, y) { return (local(y) - local(x)) || (st.sec === 'offers' ? (y.st || 0) - (x.st || 0) : 0) || ((y.t ? 1 : 0) - (x.t ? 1 : 0)) || ((x.r || x.k) > (y.r || y.k) ? 1 : -1); });
    return q || st.sec === 'offers' ? a : st.sec === 'all' ? mix(a) : best(a);
  }
  function wa(x) {
    var c = code(x, main(x));
    var msg = 'مرحباً مدارك، أريد عرض سعر — ' + MK[cur || 'intl'].name + '\n' + x.n + (c ? '\nكود المنتج: ' + c : '');
    return 'https://wa.me/' + MK[cur || 'intl'].wa + '?text=' + encodeURIComponent(msg);
  }
  var COL = { K: 'أسود', W: 'أبيض', R: 'أحمر', B: 'أزرق', N: 'كحلي', G: 'أخضر', Y: 'أصفر', O: 'برتقالي', P: 'زهري', V: 'بنفسجي', A: 'رمادي', C: 'بني', S: 'فضي', D: 'ذهبي', T: 'شفاف', M: 'ملوّن', L: 'سماوي', Q: 'تركوازي', E: 'بيج' };
  function card(x, i) {
    var w = where(x), c = main(x), k = code(x, c);
    var media = x.t ? '<span class="ms-ph"><img src="' + esc(x.t) + '" alt="" width="430" height="430"' + (i < 4 ? ' fetchpriority="high"' : ' loading="lazy"') + ' decoding="async"></span>'
      : '<span class="ms-ph ms-svc"><b>' + (x.sv ? 'خدمة في دمشق' : 'مدارك') + '</b><small>تُضاف صورة العمل قريباً</small></span>';
    return '<div class="ms-cell"><a class="ms-card" href="' + esc(x.h || wa(x)) + '">' + media + '<span class="ms-body">'
      + (k ? '<bdi class="ms-code">' + esc(k) + '</bdi>' : '') + '<b class="ms-name">' + esc(x.n) + '</b>'
      + (x.cl && x.cl.length ? '<small class="ms-v">' + (x.cl.length > 1 ? 'الألوان: ' : 'اللون: ') + x.cl.map(function (l) { return COL[String(l).charAt(0)] || ''; }).filter(function (n, i, a) { return n && a.indexOf(n) === i; }).join('، ') + '</small>' : x.v > 1 ? '<small class="ms-v">' + x.v + ' ألوان</small>' : '')
      + '<span class="ms-org is-' + w.cls + '">' + DOT[w.cls] + '<span>' + esc(w.t) + '</span></span></span></a>'
      + ('<button type="button" class="ms-add" data-cart-add data-codes="' + esc(k) + '" data-n="' + esc(x.n) + '" data-t="' + esc(x.t) + '">أضف للطلب</button>') + '</div>';
  }
  /* «قريباً» (عمار 23 ك1: «بدي لها تصميم مبتكر… بسيطة بس فيها حركة»): ورقة بعلامات القص، والكلمة بتنطبع عليها
     ورا مسطرة الحبر الذهبية متل الطباعة الحريرية، وبترجع كل كم ثانية. بلا حركة لمين مطفّيها بجهازه (store.css) */
  function soonHTML(title, note) {
    return '<div class="ms-soon" role="status"><i class="sn-c c1"></i><i class="sn-c c2"></i><i class="sn-c c3"></i><i class="sn-c c4"></i>'
      + '<svg class="sn-reg" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="6"/><path d="M12 1v22M1 12h22"/></svg>'
      + '<small>' + esc(title) + '</small>'
      + '<div class="sn-w"><b>قريباً</b><b class="sn-ink" aria-hidden="true">قريباً</b><i class="sn-bar"></i></div>'
      + '<span>' + esc(note) + '</span></div>';
  }
  function render(reset) {
    if (!box || !data) return;
    if (reset) { st.org = 'all'; st.shown = 48; }
    var m = MK[cur || 'intl'], q = qOf(), inMk = data.p.filter(seen);
    var secs = data.s.filter(function (s) { return soonSec(s[0]) || inMk.some(function (x) { return x.s === s[0]; }); });
    var lead = LEAD[cur] || [];
    if (lead.length) secs.sort(function (x, y) { return (lead.indexOf(y[0]) >= 0) - (lead.indexOf(x[0]) >= 0); });
    secs.unshift(['all', 'الكل']);
    if (!secs.some(function (s) { return s[0] === st.sec; })) st.sec = 'all';
    $('ms-secs').innerHTML = '<ul class="m-hs-list">' + secs.map(function (s) {
      var n = s[0] === 'all' ? inMk.length : inMk.filter(function (x) { return x.s === s[0]; }).length;
      return '<li><a href="#" data-s="' + s[0] + '"' + (!q && st.sec === s[0] ? ' class="is-on" aria-current="true"' : '') + '>' + esc(s[1]) + '<small>' + (soonSec(s[0]) ? 'قريباً' : n) + '</small></a></li>';
    }).join('') + '</ul>';
    var subs = $('ms-subs');
    subs.hidden = !!q || st.sec !== 'gifts';
    $('ms-org').hidden = !q && soonSec(st.sec);
    subs.innerHTML = [['all', 'الكل']].concat(data.u.slice().sort(function (x, y) { return top()[y[0]] - top()[x[0]]; })).filter(function (u) { return u[0] === 'all' || inMk.some(function (x) { return x.s === 'gifts' && x.u === u[0]; }); })
      .map(function (u) { return '<button type="button" data-u="' + u[0] + '" aria-pressed="' + (st.sub === u[0]) + '">' + esc(u[1]) + '</button>'; }).join('');
    var opts = m.show.length > 1 && (cur || 'intl') !== 'intl' ? [['all', 'الكل'], ['a', m.show[0] === 'LY' ? 'من مركز ليبيا' + (LY_SOON ? ' (قريباً)' : '') : 'من دمشق'], ['b', 'من إسطنبول']] : [];
    // المركز زر فلتر صغير جنب البحث (عمار 24 ك1: «احطها اشارة فلترة وحطها جنب البحث مشان اختصر سطر»)
    var on1 = opts.filter(function (o) { return o[0] === st.org && o[0] !== 'all'; })[0];
    $('ms-org').hidden = $('ms-org').hidden || !opts.length;
    $('ms-org').innerHTML = opts.length ? '<details' + (on1 ? ' class="is-on"' : '') + '><summary aria-label="المركز: ' + (on1 ? on1[1] : 'الكل') + '"><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path d="M4 7h16M7 12h10M10 17h4" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg></summary><div>'
      + opts.map(function (o) { return '<button type="button" data-o="' + o[0] + '" aria-pressed="' + (st.org === o[0]) + '">' + o[1] + '</button>'; }).join('') + '</div></details>' : '';
    var sec = data.s.filter(function (s) { return s[0] === st.sec; })[0], a = list();
    $('ms-count').textContent = q ? a.length + ' نتيجة لـ «' + q + '»' : a.length + ' منتج' + (on1 ? ' ' + on1[1] : '');
    var lySoon = LY_SOON && m.show.indexOf('LY') >= 0, note = $('ms-lysoon');
    if (lySoon && !note) {
      note = d.createElement('p'); note.id = note.className = 'ms-lysoon';
      note.innerHTML = DOT.ly + '<span>بضاعة مركز ليبيا: <b>قريباً</b></span>';
      $('ms-count').parentNode.insertBefore(note, $('ms-count'));
    }
    var soon = !q && soonSec(st.sec) || lySoon && st.org === 'a' && m.show[0] === 'LY';
    if (soon) $('ms-count').textContent = '';
    if (note) note.hidden = !lySoon || soon;
    $('ms-grid').innerHTML = soon ? soonHTML(soonSec(st.sec) && !(lySoon && st.org === 'a') ? sec[1] : 'بضاعة مركز ليبيا', soonSec(st.sec) ? sec[2] : 'كل المنتجات من إسطنبول متاحة الآن') : a.length ? a.slice(0, st.shown).map(card).join('') : '<p class="ms-empty">لا توجد نتائج. جرّب رقماً أو كلمة أخرى.</p>';
    $('ms-cat').hidden = !!q || st.sec !== 'gifts' || st.sub !== 'desk';
    remember();
    var more = $('ms-more');
    more.hidden = a.length <= st.shown;
    more.textContent = 'عرض المزيد (' + Math.max(0, a.length - st.shown) + ')';
    // القسم المختار بيضل ظاهر بالشريط (بلاغ عمار 23 ك1: «قريباً» طلعت وما في قسم معلّم فوق)
    var rail = $('ms-secs').querySelector('ul'), on = rail && rail.querySelector('.is-on');
    if (on) { var rb = rail.getBoundingClientRect(), ob = on.getBoundingClientRect(); if (ob.left < rb.left || ob.right > rb.right) rail.scrollLeft += (ob.left + ob.width / 2) - (rb.left + rb.width / 2); }
  }
  /* الرجوع من صفحة المنتج بيرجّع لنفس القسم والبحث والمكان (خطة عمار 24 ك1): الحالة بالرابط، والمكان بذاكرة التبويب */
  function remember() {
    var p = new URLSearchParams();
    if (st.sec !== 'all') p.set('sec', st.sec);
    if (st.sub !== 'all') p.set('sub', st.sub);
    if (st.org !== 'all') p.set('from', st.org);
    if (st.q) p.set('q', st.q);
    if (st.shown > 48) p.set('n', st.shown);
    var u = p.toString();
    try { history.replaceState(history.state, '', location.pathname + (u ? '?' + u : '')); } catch (e) {}
  }
  function recall() {
    var p = new URLSearchParams(location.search), s = p.get('sec'), u = p.get('sub'), o = p.get('from'), n = parseInt(p.get('n'), 10), y = 0;
    if (s && data.s.some(function (x) { return x[0] === s; })) st.sec = s;
    if (u && st.sec === 'gifts' && data.u.some(function (x) { return x[0] === u; })) st.sub = u;
    if (o === 'a' || o === 'b') st.org = o;
    if (p.get('q')) { st.q = p.get('q'); $('ms-q').value = st.q; }
    if (n > 48) st.shown = Math.min(n, 960);
    try { var m = JSON.parse(sessionStorage.getItem('mdk-shop') || 'null'); if (m && m.u === location.search) y = m.y; sessionStorage.removeItem('mdk-shop'); } catch (e) {}
    return { sec: s, y: y };
  }
  function wire() {
    $('ms-grid').addEventListener('click', function (e) { if (e.target.closest('.ms-card')) { try { sessionStorage.setItem('mdk-shop', JSON.stringify({ u: location.search, y: Math.round(window.scrollY) })); } catch (x) {} } });
    $('ms-secs').addEventListener('click', function (e) { var b = e.target.closest('[data-s]'); if (!b) return; e.preventDefault(); st.sec = b.getAttribute('data-s'); st.sub = 'all'; st.q = ''; $('ms-q').value = ''; st.shown = 48; render(); });
    $('ms-subs').addEventListener('click', function (e) { var b = e.target.closest('[data-u]'); if (!b) return; st.sub = b.getAttribute('data-u'); st.shown = 48; render(); });
    $('ms-org').addEventListener('click', function (e) { var b = e.target.closest('[data-o]'); if (!b) return; st.org = b.getAttribute('data-o'); st.shown = 48; render(); var s = $('ms-org').querySelector('summary'); if (s) s.focus(); });
    $('ms-more').addEventListener('click', function () { st.shown += 48; render(); });
    function shut(back) { var o = $('ms-org').querySelector('details[open]'); if (!o) return; o.open = false; if (back) o.querySelector('summary').focus(); }
    d.addEventListener('click', function (e) { if (!e.target.closest('#ms-org')) shut(); });
    d.addEventListener('keydown', function (e) { if (e.key === 'Escape') shut(true); });
    var t; $('ms-q').addEventListener('input', function (e) { clearTimeout(t); t = setTimeout(function () { st.q = e.target.value; st.shown = 48; render(); }, 150); });
  }
  function start() {
    wirePdp(); label(); badge();
    // زر الراس وزر الشريط تحت بالموبايل صاروا «السلة»
    [].forEach.call(d.querySelectorAll('.m-hdr-cta[data-cart-open], .mdk-lbar [data-cart-open]'), function (el) {
      var ic = el.querySelector('svg'), t = el.querySelector('span');
      if (ic) ic.outerHTML = BASKET;
      if (t) t.textContent = T('السلة');
      el.setAttribute('aria-label', T('السلة وطلب عرض السعر')); el.removeAttribute('target');
    });
    if (box) {
      fetch('/data/store.json').then(function (r) { return r.json(); }).then(function (j) {
        j.p.forEach(function (x) { x._n = norm(x.n); });
        data = j; box.hidden = false; d.documentElement.classList.add('has-store'); wire();
        var back = recall();
        render();
        if (back.y) { if ('scrollRestoration' in history) history.scrollRestoration = 'manual'; requestAnimationFrame(function () { window.scrollTo(0, back.y); }); }
        else if (back.sec) box.scrollIntoView({ block: 'start' });
      }).catch(function () { d.documentElement.classList.add('no-store'); });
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
