// Renders cards/final.html to cards/final.png (1920x1080). Needs Playwright (Chromium).
//   node render_card.js
const { chromium } = require('playwright');
const path = require('path');

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  await page.goto('file://' + path.join(__dirname, 'cards', 'final.html'));
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(300);
  await page.screenshot({ path: path.join(__dirname, 'cards', 'final.png') });
  await browser.close();
  console.log('wrote cards/final.png');
})().catch(e => { console.error(e); process.exit(1); });
