# madarekmatbaa.com — static site

The public website of Madarek Matbaa (مطبعة مدارك).
Same URLs, same SEO heads, same look; a fraction of the weight.

## Build

```
pip install -r requirements.txt
python3 build.py          # writes dist/
```

`python3 build.py --no-media` skips copying the original uploads (faster while editing).

## What is where

| Path | What |
|---|---|
| `content/catalog.json` | categories + products (prices, options, SEO heads, descriptions) |
| `content/pages-raw.json` | the content pages (home, about, contact, markets …) |
| `content/nav.json` | header menu and category tree |
| `data/order_menu.json` | default product order (same as the old shop) |
| `data/base/` | markup templates, sitemap dates (for lastmod), robots.txt |
| `media/` | original images and PDFs, served under /media/ (old addresses redirect) |
| `templates/` | Jinja templates |
| `assets/css`, `assets/js` | styles and scripts (bundled + hashed at build) |
| `lib/images.py` | WebP thumbnails |

## Output extras

- `sitemap.xml` and its three parts (pages, products, categories); the old sitemap names redirect
- `_redirects` (redirects from the old addresses + removed cart/account pages), `_headers` (cache + noindex on *.pages.dev)
- `feeds/google.xml` (Merchant Center, ids `gla_<id>`) and `feeds/meta.xml` (Commerce Manager, ids `<sku>_<id>`)
- `data/catalog.json` — one shared file for load-more, sorting and search
- `data/portal-feed.json` — every product for the employee portal: codes, names (ar/en/tr), images, category, price tiers and who owns the price (`data/portal_sync.json`). The portal reads it after each publish (`docs/portal/portal-request-site-sync-2026-10-31.md`)

## Next

Site → portal: `data/portal-feed.json` (names, images, categories, new products, site-owned prices).
Portal → site: the portal's list prices for `price_owner = portal` items (`claude/portal-request-site-catalog-feed-2026-10-28.md`, not built yet).
