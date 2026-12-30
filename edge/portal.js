// الموقع بياخد من متجر البوابة (عمار 25 ك1 2026: «التعديل يكون على البوابة مثلا، لحاله بيتعدل المتجر»).
// صفحات الموقع مبنية وثابتة. البوابة بتعطي بس يلي تغيّر من وقت الربط: الاسم والصورة والألوان والتوقيف، والمنتجات يلي انضافت من هونيك،
// وهالملف بيحطها فوق المتجر وصفحات الأقسام وصفحة المنتج. ما في سعر ولا كلفة ولا كمية. وإذا البوابة ما ردّت بيضل آخر شي وصل، أو الموقع متل ما انبنى.
// الاسم من البوابة عربي، فبيتغيّر بالعربي بس. الصورة واللون والتوقيف بالتلات لغات.
// الفحص: node --test edge/portal.test.mjs
const PORTAL = 'https://portal.madarekmatbaa.net';
const LAST = 'https://www.madarekmatbaa.com/__portal-store';
const FRESH = 60e3, STALE = 5 * 60e3, RETRY = 20e3;
const FILE = /^\/media\/portal\/([\w.-]+\.(?:webp|jpe?g|png))$/i;
// صور البوابة صار عليها «اختر ما يمثّلك» بنفس أسماء ملفاتها (30 ك1 2026)، والمتصفح بيحفظ الصورة شهر: الرقم بيخليه يجيب الجديدة
const V = '?v=2';
const pic = (u) => (FILE.test(u || '') ? u + V : '');
const COLOURS = {
  K: ['أسود', 'Black', 'Siyah', '#1b1b1b'], W: ['أبيض', 'White', 'Beyaz', '#ffffff'], R: ['أحمر', 'Red', 'Kırmızı', '#d2232a'], B: ['أزرق', 'Blue', 'Mavi', '#1f5fc4'],
  N: ['كحلي', 'Navy', 'Lacivert', '#15264f'], G: ['أخضر', 'Green', 'Yeşil', '#0b7a3b'], Y: ['أصفر', 'Yellow', 'Sarı', '#f2c81e'], O: ['برتقالي', 'Orange', 'Turuncu', '#f07f1d'],
  P: ['زهري', 'Pink', 'Pembe', '#e88fb0'], V: ['بنفسجي', 'Purple', 'Mor', '#6d3f97'], A: ['رمادي', 'Grey', 'Gri', '#8b9096'], C: ['بني', 'Brown', 'Kahverengi', '#7a4b2a'],
  S: ['فضي', 'Silver', 'Gümüş', '#c3c7cc'], D: ['ذهبي', 'Gold', 'Altın', '#D1B22B'], T: ['شفاف', 'Clear', 'Şeffaf', '#e9eef2'], M: ['ملوّن', 'Multicolour', 'Renkli', '#50C4C8'],
  L: ['سماوي', 'Sky blue', 'Açık mavi', '#58b9e6'], Q: ['تركوازي', 'Turquoise', 'Turkuaz', '#22a7a0'], E: ['بيج', 'Beige', 'Bej', '#d9c7a4'],
};
const LANGS = { ar: 0, en: 1, tr: 2 };

const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const plain = (s) => s.replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;|&#34;/g, '"').replace(/&#39;/g, "'").replace(/&amp;/g, '&');
const attr = (tag, name) => (tag.match(new RegExp(' ' + name + '="([^"]*)"')) || [])[1] || '';
const setAttr = (tag, name, v) => tag.replace(new RegExp(' ' + name + '="[^"]*"'), () => ' ' + name + '="' + esc(v) + '"');
const all = (s, a, b) => (a ? s.split(a).join(b) : s);

/** شو صار على منتج بأكواده كلها («SY-8505» و«TR-8029»). بيوقف بس إذا انوقف بكل مراكزه، واللون بينشال بس إذا انشال منها كلها. */
export function hitOf(codes, edits) {
  if (!codes.some((c) => edits[c])) return null;
  const left = codes.filter((c) => !(edits[c] && edits[c].off));
  const live = left.map((c) => edits[c] || {});
  const first = (k) => (live.find((e) => e[k]) || {})[k];
  const im = Object.assign({}, ...live.map((e) => e.im || {}).reverse());
  for (const k of Object.keys(im)) if (!(im[k] = pic(im[k]))) delete im[k];
    return {
    off: !left.length, left, n: first('n'), im, t: pic(first('t')),
    rm: (live[0] && live[0].rm || []).filter((l) => l && live.every((e) => (e.rm || []).includes(l))),
    ad: [...new Set(live.flatMap((e) => e.ad || []))].filter((l) => COLOURS[l.charAt(0)]),
  };
}
/** صورة البطاقة: صورة أول لون إذا تغيّرت، وإلا صورة البطاقة بالبوابة إذا تغيّرت. */
const thumb = (h, l) => (l && h.im[l]) || h.im[''] || h.t;

/* ── بيانات المتجر والبحث ── */

export function store(text, feed) {
  const j = JSON.parse(text), have = new Set();
  j.p = j.p.flatMap((r) => {
    if (!r.k) return [r];
    const codes = r.c.split(',').map((c) => c + '-' + ((c === 'SY' && r.y) || r.k));
    codes.forEach((c) => have.add(c));
    const h = hitOf(codes, feed.edits);
    if (!h) return [r];
    if (h.off) return [];
    const x = { ...r, c: h.left.map((c) => c.slice(0, 2)).join(',') };
    if (h.n) x.n = h.n;
    x.t = thumb(h, (r.cl || [])[0]) || r.t;
    if (r.cl && r.cl.length) {
      const cl = r.cl.filter((l) => !h.rm.includes(l)).concat(h.ad.filter((l) => !r.cl.includes(l)));
      if (cl.length) { x.cl = cl; x.v = cl.length; }
    }
    return [x];
  });
  for (const a of feed.added) {
    if (have.has(a.c + '-' + a.k) || a.c === 'LY' || !FILE.test(a.t)) continue;
    j.p.push({ k: a.k, y: null, c: a.c, s: a.s, u: a.u, n: a.n, t: pic(a.t), h: '', o: '', v: a.v, st: a.st, cl: a.cl });
  }
  return JSON.stringify(j);
}

export function catalog(text, feed, lang) {
  const j = JSON.parse(text);
  j.p = j.p.flatMap((r) => {
    const h = hitOf(String(r.k || '').split(' '), feed.edits);
    if (!h) return [r];
    if (h.off) return [];
    const x = { ...r, k: h.left.join(' ') }, t = thumb(h, r.l);
    if (h.n && lang === 'ar') x.n = x.a = h.n;
    if (t) { x.t = t; x.t2 = ''; }
    return [x];
  });
  return JSON.stringify(j);
}

/* ── الصفحات ── */

function card(html, edits, lang) {
  const open = html.slice(0, html.indexOf('>') + 1), h = hitOf(attr(open, 'data-k').split(' '), edits);
  if (!h) return html;
  if (h.off) return '';
  const t = thumb(h, attr(open, 'data-l'));
  if (h.n && lang === 'ar') html = html.replace(/(<h3 class="m-card-title"><a[^>]*>)[^<]*/, (m, a) => a + esc(h.n)).replace(/(<span class="m-noph"><b>)[^<]*/, (m, a) => a + esc(h.n));
  if (t) {
    html = html.replace(/<img class="m-card-alt"[^>]*>/, '');
    html = /<img /.test(html) ? html.replace(/<img [^>]*>/, (m) => setAttr(m, 'src', t))
      : html.replace(/<span class="m-noph">.*?<\/span>/s, () => '<img src="' + t + '" width="430" height="430" alt="" loading="lazy" decoding="async">');
  }
  return html;
}

const inside = (html, re) => { const m = html.match(re); return m ? m[1] : null; };
const TRACK = /<div class="m-g-track"[^>]*>([\s\S]*?)<\/div>/, THUMBS = /<div class="m-g-thumbs">([\s\S]*?)<\/div>/, SWS = /<div (?:aria-label="[^"]*" )?class="m-sws"[^>]*>([\s\S]*?)<\/div>/;

/** صور المنتج وألوانه: بترجّع الصفحة وصورة أول لون (أو صورة البطاقة) إذا تغيّرت. */
function gallery(html, h, lang) {
  const name = inside(html, /<h1>([^<]*)<\/h1>/) || '';
  const figure = (src) => '<figure><a href="' + src + '" data-lb><img src="' + src + '" width="700" height="700" alt="' + name + '" loading="lazy" decoding="async"></a></figure>';
  const swap = (f, src) => f.replace(/<a [^>]*>/, (m) => setAttr(m, 'href', src)).replace(/<img [^>]*>/, (m) => setAttr(m, 'src', src));
  let figs = (inside(html, TRACK) || '').match(/<figure>[\s\S]*?<\/figure>/g) || [];
  let thumbs = (inside(html, THUMBS) || '').match(/<button[\s\S]*?<\/button>/g) || [];
  const sws = ((inside(html, SWS) || '').match(/<button[\s\S]*?<\/button>/g) || []).map((b) => ({ b, l: attr(b, 'data-l'), i: +attr(b, 'data-i') }));
  const before = sws.length;

  for (const s of sws) if (h.im[s.l] && figs[s.i]) { figs[s.i] = swap(figs[s.i], h.im[s.l]); if (thumbs[s.i]) thumbs[s.i] = swap(thumbs[s.i], h.im[s.l]); }
  if (!before) {
    const src = thumb(h, '');
    if (src && figs.length) { figs[0] = swap(figs[0], src); if (thumbs[0]) thumbs[0] = swap(thumbs[0], src); }
    else if (src) { figs = [figure(src)]; html = html.replace(/<div class="m-noph">[\s\S]*?<\/div>/, '').replace(/(<div class="m-g-track") hidden(?:="")?/, '$1'); }
  }
  // لون انشال: زره وصورته مع بعض، والباقي بيرجع يترقّم
  let keep = sws.filter((s) => !h.rm.includes(s.l));
  if (!keep.length) keep = sws;
  const gone = new Set(sws.filter((s) => !keep.includes(s) && !keep.some((k) => k.i === s.i)).map((s) => s.i));
  if (gone.size && gone.size < figs.length) {
    const at = figs.map((_, i) => i).filter((i) => !gone.has(i));
    figs = at.map((i) => figs[i]);
    thumbs = thumbs.length ? at.map((i) => thumbs[i]) : [];
    keep.forEach((s) => (s.i = at.indexOf(s.i)));
  }
  if (thumbs.length) for (const l of h.ad) {
    if (!h.im[l] || keep.some((s) => s.l === l) || !keep.length) continue;
    const c = COLOURS[l.charAt(0)], i = figs.length;
    figs.push(figure(h.im[l]));
    thumbs.push(swap(thumbs[0], h.im[l]).replace(/ aria-current="true"/, ''));
    keep.push({ l, i, b: '<button type="button" role="radio" aria-checked="false" data-i="' + i + '" data-l="' + l + '" data-n="' + c[LANGS[lang]] + '"><i style="background:' + c[3] + '"></i><span>' + c[LANGS[lang]] + '</span></button>' });
  }
  const put = (re, list) => { html = html.replace(re, (m, body) => m.slice(0, m.indexOf('>') + 1) + list.join('') + '</div>'); };
  put(TRACK, figs);
  if (thumbs.length) put(THUMBS, thumbs.map((t, i) => setAttr(t, 'data-i', i).replace(/ aria-current="true"/, '').replace(/( aria-label="[^"\d]*)\d+/, (m, a) => a + (i + 1)).replace('<button', i ? '<button' : '<button aria-current="true"')));
  html = html.replace(/(<span class="m-g-count"><bdi>)[^<]*/, (m, a) => a + '1 / ' + figs.length);
  if (before) {
    put(SWS, keep.map((s, i) => setAttr(setAttr(s.b, 'data-i', s.i), 'aria-checked', i ? 'false' : 'true')));
    const names = keep.map((s) => attr(s.b, 'data-n'));
    html = html.replace(/(<b id="pcol">)[^<]*/, (m, a) => a + names[0]);
    if (h.rm.length || h.ad.length) html = html.replace(/(<dt>(?:الألوان|Colou?rs|Renkler)<\/dt><dd>)[^<]*/, (m, a) => a + names.join(lang === 'ar' ? '، ' : ', '));
  }
  return [html, thumb(h, keep.length ? keep[0].l : '')];
}

function product(html, h, lang) {
  const oldName = inside(html, /<h1>([^<]*)<\/h1>/) || '';
  if (h.n && lang === 'ar' && oldName) {
    const at = html.indexOf('<section class="m-related"'), cut = at < 0 ? html.length : at;
    html = all(all(html.slice(0, cut), oldName, esc(h.n)), encodeURIComponent(plain(oldName)), encodeURIComponent(h.n)) + html.slice(cut);
  }
  let main = '';
  if (h.t || h.rm.length || h.ad.length || Object.keys(h.im).length) [html, main] = gallery(html, h, lang);
  // السلة بتاخد صورة المنتج وأكواد المراكز يلي ضلّت
  html = html.replace(/<button[^>]*data-cart-add[^>]*>/, (m) => { m = setAttr(m, 'data-codes', h.left.join(',')); return main ? setAttr(m, 'data-t', main) : m; });
  return html.replace(/<div class="m-wrap m-pdp"[^>]*>/, (m) => setAttr(m, 'data-c', h.left.map((c) => c.slice(0, 2)).join(',')));
}

/** { text } للصفحة بعد التعديل، أو { to } إذا المنتج انوقف: زبون رابطه قديم بيروح على قسمه. */
export function page(html, feed, lang) {
  const open = (html.match(/<div class="m-wrap m-pdp"[^>]*>/) || [])[0];
  const h = open && hitOf(attr(open, 'data-k').split(' '), feed.edits);
  if (h && h.off) return { to: attr((html.match(/<a class="m-buy-cat"[^>]*>/) || [''])[0], 'href') || (lang === 'ar' ? '/shop/' : '/' + lang + '/') };
  if (h) html = product(html, h, lang);
  return { text: html.replace(/<article class="m-card"[\s\S]*?<\/article>/g, (a) => card(a, feed.edits, lang)) };
}

/* ── الطلب ── */

export function kindOf(path) {
  if (path === '/data/store.json') return 'store';
  if (/^\/(?:en\/|tr\/)?data\/catalog\.json$/.test(path)) return 'catalog';
  return /\/$|\.html$/.test(path) ? 'page' : '';
}
const langOf = (path) => (/^\/(en|tr)\//.exec(path) || [])[1] || 'ar';

let mem = { at: 0, feed: null }, loading = null;
async function load(cache) {
  const r = await fetch(PORTAL + '/api/public/site-store', { signal: AbortSignal.timeout(2500), headers: { accept: 'application/json' } });
  const feed = r.ok ? await r.json() : null;
  if (!feed || feed.v !== 1 || typeof feed.edits !== 'object' || !Array.isArray(feed.added)) throw new Error('feed');
  mem = { at: Date.now(), feed };
  await cache.put(LAST, new Response(JSON.stringify(feed), { headers: { 'content-type': 'application/json', 'cache-control': 'public, max-age=2592000', 'x-at': String(mem.at) } }));
}
/** آخر نسخة: لحد دقيقة متل ما هي، ولحد خمس دقايق بتطلع هي والجديدة بتنجاب وراها، وبعدها بيستنى البوابة. */
async function feedNow(context) {
  const now = Date.now(), cache = caches.default;
  if (now - mem.at < FRESH) return mem.feed;
  const hit = await cache.match(LAST);
  if (hit && +hit.headers.get('x-at') > mem.at) mem = { at: +hit.headers.get('x-at'), feed: await hit.json() };
  if (now - mem.at < FRESH) return mem.feed;
  loading = loading || load(cache).catch(() => { mem.at = Date.now() - FRESH + RETRY; }).finally(() => { loading = null; });
  if (mem.feed && now - mem.at < STALE) context.waitUntil(loading);
  else await loading;
  return mem.feed;
}
export function forget() { mem = { at: 0, feed: null }; loading = null; }

const sum = (s) => { let h = 5381; for (let i = 0; i < s.length; i++) h = (h * 33) ^ s.charCodeAt(i); return (h >>> 0).toString(36); };

export async function withPortal(context) {
  const { request } = context, url = new URL(request.url), kind = request.method === 'GET' ? kindOf(url.pathname) : '';
  if (!kind || url.searchParams.has('raw')) return context.next();
  let feed = null;
  try { feed = await feedNow(context); } catch (e) { /* الموقع متل ما انبنى */ }
  if (!feed || !feed.on || !(Object.keys(feed.edits).length || feed.added.length)) return context.next();
  // نسخة المتصفح بتتقارن مع الصفحة ومع تعديلات البوابة سوا، غير هيك بيرجعله 304 على صفحة قديمة
  const headers = new Headers(request.headers), seen = headers.get('if-none-match') || '';
  headers.delete('if-none-match'); headers.delete('if-modified-since');
  const res = await context.next(new Request(request, { headers }));
  if (res.status !== 200) return res;
  const spare = res.clone();
  try {
    const lang = langOf(url.pathname), text = await res.text();
    const out = kind === 'store' ? { text: store(text, feed) } : kind === 'catalog' ? { text: catalog(text, feed, lang) } : page(text, feed, lang);
    if (out.to) return new Response(null, { status: 302, headers: { location: out.to, 'cache-control': 'no-store' } });
    const h = new Headers(res.headers), tag = 'W/"' + (h.get('etag') || '').replace(/^W\/|"/g, '') + '-' + sum(JSON.stringify(feed)) + '"';
    h.delete('content-length'); h.delete('last-modified'); h.set('etag', tag);
    if (kind !== 'page') h.set('cache-control', 'public, max-age=60');
    if (seen.split(/\s*,\s*/).some((t) => t === tag)) return new Response(null, { status: 304, headers: h });
    return new Response(out.text, { status: 200, headers: h });
  } catch (e) {
    return spare;
  }
}

/** صورة من البوابة على عنوان الموقع. الاسم ما بيتكرر على صورتين، فبتنحفظ شهر. */
export async function media(path) {
  const m = FILE.exec(path);
  const r = m && (await fetch(PORTAL + '/media/products/' + m[1] + V, { cf: { cacheEverything: true }, signal: AbortSignal.timeout(10e3) }).catch(() => null));
  if (!r || !r.ok || !/^image\//.test(r.headers.get('content-type') || '')) return new Response('Not found', { status: 404, headers: { 'cache-control': 'no-store' } });
  return new Response(r.body, { headers: { 'content-type': r.headers.get('content-type'), 'cache-control': 'public, max-age=2592000', 'x-content-type-options': 'nosniff' } });
}
