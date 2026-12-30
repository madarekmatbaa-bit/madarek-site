// node --test edge/portal.test.mjs
import assert from 'node:assert/strict';
import { beforeEach, test } from 'node:test';
import { catalog, forget, kindOf, media, page, store, withPortal } from './portal.js';

const f = (n) => `/media/portal/${n}.webp`;
// بالصفحة الصورة بتطلع برقم نسختها
const v = (n) => f(n) + '?v=2';
const feedOf = (edits, added = []) => ({ v: 1, on: true, edits, added });
const card = (k, l, n) => `<article class="m-card" data-id="1" data-k="${k}" data-l="${l}"><a class="m-card-media" href="/product/${k}/"><img src="/old.webp" width="430" height="430" alt="${n}"><img class="m-card-alt" src="/old2.webp" alt=""></a><div class="m-card-body"><h3 class="m-card-title"><a href="/product/${k}/">${n} ${k}</a></h3></div></article>`;
const sw = (i, l, n) => `<button type="button" role="radio" aria-checked="${!i}" data-i="${i}" data-l="${l}" data-n="${n}"><i style="background:#000"></i><span>${n}</span></button>`;
const fig = (n) => `<figure><a href="/${n}.jpg" data-lb><img src="/${n}.webp" alt="قلم — ${n}"></a></figure>`;
const th = (i, n) => `<button type="button" data-i="${i}"${i ? '' : ' aria-current="true"'} aria-label="الصورة ${i + 1}"><img src="/${n}-s.webp" alt=""></button>`;
const pdp = (k = 'SY-1001', cols = [['W', 'أبيض'], ['K', 'أسود'], ['R', 'أحمر']]) => `<head><title>قلم SY-1001 | مدارك</title></head><div class="m-wrap m-pdp" data-id="1" data-k="${k}" data-c="${k.split(' ').map((c) => c.slice(0, 2)).join(',')}"><li aria-current="page">قلم</li>
<div class="m-g-track">${cols.length ? cols.map((c) => fig(c[0])).join('') : fig('one')}</div><span class="m-g-count"><bdi>1 / ${cols.length || 1}</bdi></span>${cols.length ? `<div class="m-g-thumbs">${cols.map((c, i) => th(i, c[0])).join('')}</div>` : ''}
<a class="m-buy-cat" href="/product-category/pens/">أقلام</a><h1>قلم</h1>${cols.length ? `<b id="pcol">أبيض</b><div class="m-sws" role="radiogroup" aria-label="اللون">${cols.map((c, i) => sw(i, ...c)).join('')}</div>` : ''}
<button type="button" class="m-cart-add" data-cart-add data-codes="${k.split(' ').join(',')}" data-n="قلم" data-t="/t.webp">أضف</button><a href="https://wa.me/1?text=${encodeURIComponent('سعر: قلم')}">x</a><dl><div><dt>الألوان</dt><dd>أبيض، أسود، أحمر</dd></div></dl>
<section class="m-related">${card('SY-1002', '', 'قلم')}</section></div>`;

test('المتجر: الاسم والصورة والألوان، والموقوف بينشال، والمضاف مرة وحدة', () => {
  const row = (k, y, c, cl) => ({ k, y, c, s: 'gifts', u: 'penm', n: 'قديم', t: '/old.webp', h: '/p/', o: '', v: cl.length, st: 1, cl });
  const raw = JSON.stringify({ p: [row('1001', null, 'SY', ['W', 'K']), row('8029', '8505', 'SY,TR', []), row('1003', null, 'TR', []), { k: '', c: 'SY', n: 'خدمة' }], s: [], u: [] });
  const add = (k, c) => ({ k, c, s: 'gifts', u: 'misc', n: 'مضاف', t: f('n'), v: 1, st: 0, cl: ['K'] });
  const out = JSON.parse(store(raw, feedOf({ 'SY-1001': { n: 'جديد', t: f('k'), im: { K: f('k') }, rm: ['W'], ad: ['B'] }, 'SY-8505': { off: 1 }, 'TR-1003': { off: 1 } }, [add('5555', 'TR'), add('1001', 'SY'), add('7000', 'LY')])));
  assert.deepEqual(out.p.map((r) => [r.k, r.c, r.n, r.t]), [['1001', 'SY', 'جديد', v('k')], ['8029', 'TR', 'قديم', '/old.webp'], ['', 'SY', 'خدمة', undefined], ['5555', 'TR', 'مضاف', v('n')]]);
  assert.deepEqual(out.p[0].cl, ['K', 'B']);
});

test('صورة من عنوان غير صور البوابة ما بتنحط', () => {
  const raw = JSON.stringify({ p: [{ k: '1', c: 'TR', n: 'a', t: '/old.webp', cl: [] }] });
  assert.equal(JSON.parse(store(raw, feedOf({ 'TR-1': { t: 'https://x.y/a.webp', im: { '': '"><script>' } } }))).p[0].t, '/old.webp');
});

test('البحث: الاسم بالعربي بس', () => {
  const raw = JSON.stringify({ p: [{ i: 1, k: 'SY-1 TR-1', l: '', n: 'old', a: 'old', t: '/o', t2: '/o2' }], c: {}, d: {} });
  const feed = feedOf({ 'TR-1': { n: 'جديد', t: f('a') } });
  assert.equal(JSON.parse(catalog(raw, feed, 'en')).p[0].n, 'old');
  assert.deepEqual(JSON.parse(catalog(raw, feed, 'ar')).p[0], { i: 1, k: 'SY-1 TR-1', l: '', n: 'جديد', a: 'جديد', t: v('a'), t2: '' });
});

test('صفحة المنتج: الاسم بكل مكان، والمنتجات يلي جنبه ما بينلمس اسمها', () => {
  const { text } = page(pdp(), feedOf({ 'SY-1001': { n: 'قلم "ثلث" <b>' } }), 'ar');
  assert.match(text, /<h1>قلم &quot;ثلث&quot; &lt;b&gt;<\/h1>/);
  assert.match(text, /<title>قلم &quot;ثلث&quot;/);
  assert.match(text, /data-n="قلم &quot;ثلث&quot; &lt;b&gt;"/);
  assert.ok(text.includes(encodeURIComponent('سعر: قلم "ثلث" <b>')));
  assert.ok(text.includes(card('SY-1002', '', 'قلم')));
  assert.equal(page(pdp(), feedOf({ 'SY-1001': { n: 'جديد' } }), 'en').text, pdp());
});

test('صفحة المنتج: صورة لون، ولون انشال، ولون انضاف', () => {
  const { text } = page(pdp(), feedOf({ 'SY-1001': { im: { K: f('k2'), G: f('g') }, rm: ['W'], ad: ['G'] } }), 'ar');
  assert.deepEqual([...text.matchAll(/data-i="(\d)" data-l="(\w)"/g)].map((m) => m[1] + m[2]), ['0K', '1R', '2G']);
  assert.deepEqual([...text.matchAll(/<figure><a href="([^"]*)"/g)].map((m) => m[1]), [v('k2'), '/R.jpg', v('g')]);
  assert.deepEqual([...text.matchAll(/aria-label="الصورة (\d)"/g)].map((m) => m[1]), ['1', '2', '3']);
  assert.match(text, /<b id="pcol">أسود/);
  assert.match(text, /aria-checked="true" data-i="0" data-l="K"/);
  assert.match(text, /1 \/ 3</);
  assert.match(text, /<dd>أسود، أحمر، أخضر</);
  assert.match(text, new RegExp(`data-t="${v('k2').replace('?', '\\?')}"`));
});

test('صفحة بلا ألوان بتاخد صورة البطاقة', () => {
  const { text } = page(pdp('TR-1001', []), feedOf({ 'TR-1001': { t: f('x'), im: { K: f('x') } } }), 'ar');
  assert.match(text, new RegExp(`<figure><a href="${v('x').replace('?', '\\?')}" data-lb><img src="${v('x').replace('?', '\\?')}"`));
});

test('الموقوف: صفحته بتروح على قسمه وبطاقته بتنشال، ومركز واحد من تنين بيوقف لحاله', () => {
  assert.deepEqual(page(pdp(), feedOf({ 'SY-1001': { off: 1 } }), 'ar'), { to: '/product-category/pens/' });
  assert.ok(!page(pdp(), feedOf({ 'SY-1002': { off: 1 } }), 'ar').text.includes('m-card'));
  const { text } = page(pdp('SY-1001 TR-1001'), feedOf({ 'SY-1001': { off: 1 } }), 'ar');
  assert.match(text, /data-c="TR"/);
  assert.match(text, /data-codes="TR-1001"/);
});

test('بطاقة: الاسم والصورة، وبالإنكليزي الصورة بس', () => {
  const feed = feedOf({ 'SY-1002': { n: 'جديد', t: f('c') } });
  const ar = page(card('SY-1002', '', 'قلم'), feed, 'ar').text, en = page(card('SY-1002', '', 'Pen'), feed, 'en').text;
  assert.match(ar, /m-card-title"><a[^>]*>جديد<\/a>/);
  assert.match(en, />Pen SY-1002</);
  for (const h of [ar, en]) { assert.match(h, new RegExp(`<img src="${v('c').replace('?', '\\?')}"`)); assert.ok(!h.includes('m-card-alt')); }
});

/* ── الطلب ── */
let calls, feed, down;
const ctx = (path, headers = {}, body = pdp()) => ({
  request: new Request('https://www.madarekmatbaa.com' + path, { headers }), waitUntil() {},
  async next(req) { const h = (req || this.request).headers; return h.get('if-none-match') === '"e1"' ? new Response(null, { status: 304 }) : new Response(body, { headers: { etag: '"e1"', 'content-type': 'text/html' } }); },
});
beforeEach(() => {
  forget(); calls = 0; down = false; feed = feedOf({ 'SY-1001': { n: 'جديد' } });
  const kept = new Map();
  globalThis.caches = { default: { match: async (k) => kept.get(k)?.clone(), put: async (k, v) => void kept.set(k, v) } };
  globalThis.fetch = async () => { calls++; if (down) throw new Error('down'); return Response.json(feed); };
});

test('الصفحة بتتعدّل، ونسخة المتصفح القديمة ما بترجع 304 قبل ما تاخد التعديل', async () => {
  const a = await withPortal(ctx('/product/x/', { 'if-none-match': '"e1"' }));
  assert.equal(a.status, 200);
  assert.match(await a.text(), /<h1>جديد/);
  assert.equal((await withPortal(ctx('/product/x/', { 'if-none-match': a.headers.get('etag') }))).status, 304);
  assert.equal(calls, 1);
});

test('البوابة واقفة: الموقع متل ما انبنى، أو على آخر نسخة وصلت', async () => {
  down = true;
  assert.equal(await (await withPortal(ctx('/product/x/'))).text(), pdp());
  forget(); down = false;
  await withPortal(ctx('/product/x/'));
  forget(); down = true;
  assert.match(await (await withPortal(ctx('/product/x/'))).text(), /<h1>جديد/);
});

test('الربط موقوف، أو جواب غريب، أو صفحة خربانة: الموقع متل ما هو', async () => {
  feed = { v: 1, on: false, edits: {}, added: [] };
  assert.equal(await (await withPortal(ctx('/product/x/'))).text(), pdp());
  forget(); feed = { error: 'x' };
  assert.equal(await (await withPortal(ctx('/product/x/'))).text(), pdp());
  forget(); globalThis.caches.default.match = async () => undefined; feed = feedOf({ 'SY-1001': { n: 'جديد' } });
  assert.equal(await (await withPortal(ctx('/data/store.json', {}, 'not json'))).text(), 'not json');
});

test('`raw=1` للبوابة: القائمة متل ما انبنت، والموقوف بيحوّل على قسمه', async () => {
  const body = JSON.stringify({ p: [{ k: '1001', c: 'SY', n: 'قديم', t: '', cl: [] }] });
  assert.equal(await (await withPortal(ctx('/data/store.json?raw=1', {}, body))).text(), body);
  assert.match(await (await withPortal(ctx('/data/store.json', {}, body))).text(), /جديد/);
  forget(); globalThis.caches.default.match = async () => undefined; feed = feedOf({ 'SY-1001': { off: 1 } });
  const r = await withPortal(ctx('/product/x/'));
  assert.deepEqual([r.status, r.headers.get('location')], [302, '/product-category/pens/']);
});

test('صور البوابة: اسم صورة بس، ولازم يكون الجواب صورة', async () => {
  globalThis.fetch = async (u) => { calls++; return new Response('x', { headers: { 'content-type': u.endsWith('.webp?v=2') ? 'image/webp' : 'text/html' } }); };
  assert.equal((await media('/media/portal/a-1.webp')).status, 200);
  assert.equal((await media('/media/portal/../../api/x.webp')).status, 404);
  assert.equal((await media('/media/portal/a.svg')).status, 404);
  assert.equal(calls, 1);
  assert.equal((await media('/media/portal/a.png')).status, 404);
  assert.deepEqual(['/', '/en/x/', '/data/store.json', '/en/data/catalog.json', '/assets/a.js', '/sitemap.xml'].map(kindOf), ['page', 'page', 'store', 'catalog', '', '']);
});
