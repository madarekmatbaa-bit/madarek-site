// بيرسم قالب الخلفية الموحّدة (template.html) بلا منتج، بمقاس 900 و1000: node tools/background/render.js
const path = require('path');
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  for (const size of [900, 1000]) {
    const p = await b.newPage({ viewport: { width: 1000, height: 1000 }, deviceScaleFactor: size / 1000 });
    await p.goto('file://' + path.join(__dirname, 'template.html'));
    await p.evaluate(() => document.fonts.ready);
    await p.waitForTimeout(300);
    await p.screenshot({ path: path.join(__dirname, 'back-' + size + '.png') });
  }
  await b.close();
})();
