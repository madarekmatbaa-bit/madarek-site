// بلد الزائر لاختيار السوق أول مرة (عمار 23 ك1 2026). Cloudflare بيعرفه من الطلب نفسه، وما منحفظ شي.
export function onRequest(context) {
  const cc = (context.request.cf && context.request.cf.country) || '';
  return new Response(JSON.stringify({ cc }), { headers: { 'content-type': 'application/json', 'cache-control': 'private, no-store', 'x-robots-tag': 'noindex' } });
}
