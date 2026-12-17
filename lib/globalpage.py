"""The English page of Madarek Matbaa, LLC (the US company) at /global/.

Ammar, 17 Dec 2026: he approved the text (markets, the paragraph about the printing house in Syria, the email
and the phone). The page goes into the «website» field of the company's bank application, so it stands alone:
English, left to right, Madarek identity (the logo here without the «printing house» line, Ammar's choice on
the card, so the bank does not mix the LLC with the printing house in Syria), and none of the printing house's header, menu, tracking or footer.
It is not translated, not in the menu and not in the sitemaps. The text changes only with Ammar's word.
"""
import os

PATH = '/global/'
TITLE = 'Madarek Matbaa, LLC | Custom printing and branded promotional products'
DESC = ('Madarek Matbaa, LLC supplies corporate gifts, notebooks, pens, flags, packaging and other branded items, '
        'made to order for companies and institutions in Türkiye, Libya, Iraq and the Gulf countries.')
EMAIL = 'madarek.matbaa@gmail.com'
PHONE = '+90 551 649 80 48'

CSS = """
@font-face{font-family:"MdkLatin";font-weight:400;font-display:swap;src:url(/assets/fonts/poppins-latin-regular.woff2) format("woff2")}
@font-face{font-family:"MdkLatin";font-weight:500;font-display:swap;src:url(/assets/fonts/poppins-latin-medium.woff2) format("woff2")}
@font-face{font-family:"MdkLatin";font-weight:600;font-display:swap;src:url(/assets/fonts/poppins-latin-semibold.woff2) format("woff2")}
@font-face{font-family:"MdkLatin";font-weight:700;font-display:swap;src:url(/assets/fonts/poppins-latin-bold.woff2) format("woff2")}
:root{--navy:#0D244C;--blue:#3263DB;--gold:#D1B22B;--cream:#EDEAE5;--paper:#FBFAF7;--text:#1F2A3D;--text-2:#4A5568;--line:#E4E0D9}
*,*::before,*::after{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;text-size-adjust:100%}
body{margin:0;font-family:"MdkLatin",system-ui,-apple-system,"Segoe UI",sans-serif;font-size:16px;line-height:1.7;color:var(--text);background:#fff;-webkit-font-smoothing:antialiased}
a{color:var(--navy);text-decoration:underline;text-decoration-color:var(--gold);text-decoration-thickness:2px;text-underline-offset:.3em}
a:hover{color:var(--blue)}
:focus-visible{outline:2px solid var(--blue);outline-offset:3px;border-radius:4px}
.g-wrap{max-width:980px;margin:0 auto;padding:0 clamp(20px,5vw,48px)}
.g-top{border-bottom:2px solid var(--gold)}
.g-top .g-wrap{display:flex;align-items:center;justify-content:space-between;gap:16px;padding-block:18px}
.g-top img{display:block;height:44px;width:auto}
.g-top span{font-size:13px;font-weight:500;color:var(--text-2);text-align:right}
.g-hero{background:var(--paper);border-bottom:1px solid var(--line)}
.g-hero .g-wrap{padding-block:clamp(44px,8vw,88px)}
.g-hero h1{margin:0;font-size:clamp(32px,6vw,54px);line-height:1.15;font-weight:700;color:var(--navy);letter-spacing:-.01em;text-wrap:balance}
.g-hero p{margin:18px 0 0;max-width:34em;font-size:clamp(17px,2.2vw,20px);line-height:1.6;color:var(--text-2);text-wrap:pretty}
.g-row{display:grid;grid-template-columns:220px 1fr;gap:8px 40px;padding-block:clamp(26px,4vw,38px);border-bottom:1px solid var(--line)}
.g-row:last-child{border-bottom:0}
.g-row h2{margin:0;font-size:15px;line-height:1.7;font-weight:600;color:var(--navy)}
.g-row h2::before{content:"";display:block;width:28px;height:2px;background:var(--gold);margin-bottom:12px}
.g-row p{margin:0 0 .8em;max-width:38em;text-wrap:pretty}
.g-row p:last-child,.g-row ul:last-child{margin-bottom:0}
.g-row ul{margin:0;padding:0;list-style:none;max-width:38em}
.g-row li{position:relative;padding-inline-start:20px;margin-bottom:.6em}
.g-row li::before{content:"";position:absolute;inset-inline-start:0;top:.72em;width:8px;height:2px;background:var(--blue)}
.g-note{color:var(--text-2)}
.g-facts{margin:0}
.g-facts div{display:grid;grid-template-columns:170px 1fr;gap:4px 16px;padding:6px 0}
.g-facts dt{color:var(--text-2)}
.g-facts dd{margin:0}
.g-foot{margin-top:clamp(20px,4vw,40px);background:var(--navy);color:#C9D3EA;font-size:14px}
.g-wave{display:block;width:100%;height:34px;background:#fff}
.g-foot .g-wrap{padding-block:26px 34px}
.g-foot p{margin:0}
.g-foot strong{color:#fff;font-weight:600}
@media (max-width:720px){
  .g-row{grid-template-columns:1fr}
  .g-facts div{grid-template-columns:1fr;gap:0;padding:8px 0}
  .g-top img{height:36px}
  .g-top span{display:none}
}
"""

WAVE = ('<svg class="g-wave" viewBox="0 0 2100 60" preserveAspectRatio="none" aria-hidden="true">'
        '<path d="M0 60 L0 38 C 380 18, 760 14, 1120 32 S 1780 56, 2100 28 L2100 60 Z" fill="#0D244C"/>'
        '<path d="M0 26 C 300 6, 640 2, 1000 20 S 1700 48, 2100 14" fill="none" stroke="#D1B22B" stroke-width="2.5"/>'
        '<path d="M0 32 C 340 12, 700 8, 1060 26 S 1740 52, 2100 21" fill="none" stroke="#3263DB" stroke-width="1.5"/>'
        '</svg>')

BODY = f"""
<header class="g-top"><div class="g-wrap">
  <img src="/assets/brand/madarek-logo-en-navy-plain.svg" width="364" height="48" alt="Madarek">
  <span>Delaware, USA · Istanbul, Türkiye</span>
</div></header>
<main>
<section class="g-hero"><div class="g-wrap">
  <h1>Madarek Matbaa, LLC</h1>
  <p>Custom printing and branded promotional products for businesses and institutions.</p>
</div></section>
<div class="g-wrap">
  <section class="g-row"><h2>What we do</h2><div>
    <p>We supply corporate gifts, notebooks, pens, flags, packaging and other branded items, made to order with the client's logo and design.</p>
  </div></section>
  <section class="g-row"><h2>How we work</h2><div><ul>
    <li>Orders are managed from our office in Istanbul, Türkiye.</li>
    <li>Production is carried out by partner manufacturers in Türkiye and China, and shipped directly to the client.</li>
    <li>Clients pay by card (Stripe) or by bank transfer in USD.</li>
  </ul></div></section>
  <section class="g-row"><h2>Who we serve</h2><div>
    <p>Companies and institutions in Türkiye, Libya, Iraq and the Gulf countries.</p>
    <p class="g-note">Madarek Matbaa, LLC does not sell to, ship to, or receive payments from customers in Syria or any other sanctioned jurisdiction.</p>
  </div></section>
  <section class="g-row"><h2>Company</h2><div>
    <p>Madarek Matbaa, LLC is a limited liability company registered in Delaware, USA (formed November 2026), owned and managed by Ammar Boydani.</p>
    <dl class="g-facts">
      <div><dt>Registered address</dt><dd>131 Continental Drive, Suite 305, Newark, DE 19713, USA</dd></div>
      <div><dt>Operating office</dt><dd>Istanbul, Türkiye</dd></div>
    </dl>
  </div></section>
  <section class="g-row"><h2>Related business</h2><div>
    <p>The founder also owns Madarek Printing House, a separate business operating in Syria. The two are separate legal entities with separate accounts; Madarek Matbaa, LLC handles only business outside Syria.</p>
  </div></section>
  <section class="g-row"><h2>Contact</h2><div>
    <dl class="g-facts">
      <div><dt>Email</dt><dd><a href="mailto:{EMAIL}">{EMAIL}</a></dd></div>
      <div><dt>Phone / WhatsApp</dt><dd><a href="tel:{PHONE.replace(' ', '')}">{PHONE}</a></dd></div>
    </dl>
  </div></section>
</div>
</main>
<footer class="g-foot">{WAVE}<div class="g-wrap">
  <p><strong>Madarek Matbaa, LLC</strong> · 131 Continental Drive, Suite 305, Newark, DE 19713, USA</p>
</div></footer>
"""


def html(site):
    url = site + PATH
    return f"""<!doctype html>
<html lang="en" dir="ltr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{TITLE}</title>
<meta name="description" content="{DESC}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:title" content="Madarek Matbaa, LLC">
<meta property="og:description" content="{DESC}">
<meta property="og:url" content="{url}">
<meta name="theme-color" content="#ffffff">
<link rel="icon" href="/wp-content/uploads/2026/06/cropped-icon-01-scaled-1-32x32.png" sizes="32x32">
<link rel="icon" href="/wp-content/uploads/2026/06/cropped-icon-01-scaled-1-192x192.png" sizes="192x192">
<link rel="apple-touch-icon" href="/wp-content/uploads/2026/06/cropped-icon-01-scaled-1-180x180.png">
<style>{CSS.strip()}</style>
</head>
<body>{BODY.strip()}
</body>
</html>
"""


def build(out, site):
    dst = os.path.join(out, PATH.strip('/'), 'index.html')
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with open(dst, 'w', encoding='utf-8') as f:
        f.write(html(site))
    return PATH
