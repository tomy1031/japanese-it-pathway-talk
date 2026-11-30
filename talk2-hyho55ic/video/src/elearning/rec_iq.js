const { launch, record, sleep, tap, mark } = require('./lib/rec');
const OUT = process.argv[2];
const BASE = 'http://127.0.0.1:5173';
const log = m => console.log(new Date().toISOString().slice(14, 23), m);
// a point on the pink machine's touch screen (canvas px, 1200x900) -> 3D -> screen px
const MACHINE = [3.2, 0, -7.6], TILT = 0.18;
const onScreen = (cx, cy) => {
  const xl = (cx / 1200 - 0.5) * 0.56, yl = (0.5 - cy / 900) * 0.42;
  return [MACHINE[0] + xl, 1.235 + yl * Math.cos(TILT), MACHINE[2] + 0.345 - yl * Math.sin(TILT)];
};
async function ring(page, x, y) {
  await page.evaluate(([x, y]) => {
    const d = document.createElement('div');
    d.style.cssText = `position:fixed;left:${x - 28}px;top:${y - 28}px;width:56px;height:56px;border-radius:50%;background:rgba(255,77,109,.28);border:3px solid rgba(255,77,109,.9);z-index:2147483647;pointer-events:none;transform:scale(.4);transition:transform .45s ease-out,opacity .6s ease-out .25s`;
    document.body.appendChild(d); requestAnimationFrame(() => { d.style.transform = 'scale(1.25)'; d.style.opacity = '0'; }); setTimeout(() => d.remove(), 1200);
  }, [x, y]);
}
async function tap3d(page, p, hold = 350) {
  const s = await page.evaluate(p => window.__quest.project(...p), p);
  if (!s) throw new Error('cannot project');
  await ring(page, s.x, s.y); await sleep(hold); await page.mouse.click(s.x, s.y);
}
(async () => {
  const { browser, page } = await launch(1.25);
  page.setDefaultTimeout(10000);
  await page.goto(BASE + '/'); await sleep(1200);
  await page.getByTestId('title-settings').click();
  await page.getByTestId('settings-name').fill('ソク ピセット');
  await page.getByTestId('settings-nickname').fill('ソク');
  const cadt = page.getByTestId('settings-school-CADT');
  if (await cadt.count()) await cadt.click(); else await page.getByTestId('settings-school-AUPP').click();
  await page.getByTestId('settings-cohort-2').click(); await sleep(600);
  await page.goto(BASE + '/stage/stage1?from=s06-ticket');
  await page.waitForFunction(() => window.__quest && window.__quest.play().line, null, { timeout: 30000 });
  await sleep(1200);
  const state = () => page.evaluate(() => { const s = window.__quest.play(); return { line: s.line && s.line.text, wait: s.waitingFor, focus: s.focus, tip: s.tip, dream: !!s.dream }; });
  const next = async () => { await tap(page, page.getByRole('button', { name: /つぎへ/ }).first()); };
  const r = record(OUT);
  await sleep(2000); await mark(page); await sleep(1200);
  log('lines'); await sleep(1200); await next(); await sleep(2200); await next(); await sleep(1500);
  for (let i = 0; i < 10 && (await state()).wait !== 'click:pass-machine'; i++) { const s = await state(); if (s.line) await next(); await sleep(700); }
  log('machine'); await tap3d(page, [3.2, 1.0, -7.25]);
  for (let i = 0; i < 20 && (await state()).wait !== 'ticket:purchased'; i++) await sleep(500);
  await sleep(1800);
  log('buttons');
  const seq = [[324, 379], [324, 379], [324, 379], [600, 289], [600, 563], [600, 431], [232, 421], [600, 620], [600, 379], [960, 805], [600, 590]];
  for (const [cx, cy] of seq) { await tap3d(page, onScreen(cx, cy), 300); await sleep(1050); }
  log('wait purchased');
  for (let i = 0; i < 20 && (await state()).wait === 'ticket:purchased'; i++) await sleep(400);
  await sleep(2500);
  for (let i = 0; i < 3; i++) { const s = await state(); log(JSON.stringify(s).slice(0, 120)); if (s.line) { await next(); await sleep(2600); } else await sleep(1500); }
  await sleep(1500);
  await r.stop(); await browser.close();
})().catch(async e => { console.error(e.message); process.exit(1); });
