const { launch, record, sleep, tap, mark } = require('./lib/rec');
const { seedAsakai } = require('./lib/seed');
const which = process.argv[2], OUT = process.argv[3];
const BASE = 'http://127.0.0.1:3311';
const CAM = ['--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream', `--use-file-for-fake-video-capture=${__dirname}/camera.y4m`];
(async () => {
  const portrait = which === 'kuuki';
  const [W, H, scale] = portrait ? [720, 1280, 1.5] : [1920, 1080, which === 'manga' ? 1.5 : 1.6];
  const { browser, context, page } = await launch(scale, W, H, which === 'asakai' ? CAM : []);
  await context.grantPermissions(['camera', 'microphone'], { origin: BASE }).catch(() => {});
  const open = async url => {
    await page.goto(BASE + url); await page.waitForLoadState('networkidle'); await sleep(800);
    const anyway = page.getByText('それでも 見る').first();
    if (await anyway.isVisible().catch(() => false)) { await anyway.click(); await sleep(1300); }
  };
  if (which === 'asakai') await seedAsakai(page, BASE);
  const url = { matsui: '/kaisha/meeting-kaisha_matsui', asakai: '/asakai/meeting-asakai_kantan', manga: '/manga/renraku_manga', kuuki: '/kuuki/link' }[which];
  await open(url);
  const r = record(OUT, W, H);
  await sleep(2200); await mark(page); await sleep(1500);
  if (which === 'matsui') {
    await tap(page, page.getByRole('button', { name: /はじめる/ }).first());
    await sleep(8000);
    await tap(page, page.getByRole('button', { name: /つぎへ/ }).first());
    await sleep(6500);
  } else if (which === 'asakai') {
    const log = m => console.log(new Date().toISOString().slice(14, 23), m);
    page.setDefaultTimeout(8000);
    log('join'); await tap(page, page.getByRole('button', { name: /さんかする/ }).first());
    await sleep(3200);
    log('scroll memo'); await page.mouse.move(960, 600); await page.mouse.wheel(0, 380); await sleep(2600);
    log('close memo'); await tap(page, page.locator('button:visible', { hasText: /^\s*とじる\s*$/ }).last()).catch(e => log('close failed ' + e.message.slice(0, 80)));
    await sleep(400); await page.evaluate(() => window.scrollTo({ top: 0, behavior: 'smooth' }));
    log('listen'); await sleep(24000);                       // Hendy opens the meeting and gives his report (voices)
    log('stop');
  } else if (which === 'manga') {
    const toImage = () => page.evaluate(() => {
      const im = [...document.querySelectorAll('main img, img')].filter(i => i.naturalWidth > 600 && i.offsetParent).sort((a, b) => b.width * b.height - a.width * a.height)[0];
      if (im) window.scrollTo({ top: im.getBoundingClientRect().top + window.scrollY - 24, behavior: 'smooth' });
    });
    await toImage(); await sleep(2600);
    for (let i = 0; i < 5; i++) {
      await page.evaluate(() => { const b = [...document.querySelectorAll('button')].find(x => /つぎ →/.test(x.textContent)); if (b) b.click(); });
      await sleep(500); await toImage(); await sleep(2600);
    }
  } else if (which === 'kuuki') {
    await tap(page, page.getByRole('button', { name: /ひらく/ }).first());
    await sleep(2500);
    const fr = page.frames().find(f => f.url().includes('kuuki-yomi'));
    const ftap = async loc => { const b = await loc.boundingBox(); await tap(page, loc); return b; };
    await ftap(fr.locator('button', { hasText: 'はじめる' }).first()); await sleep(1800);
    const ok = fr.locator('button', { hasText: 'わかりました' }).first();
    if (await ok.isVisible().catch(() => false)) { await ftap(ok); await sleep(1500); }
    await ftap(fr.locator('.st-chip[data-id="1-5"]')); await sleep(3200);       // intro card
    await ftap(fr.locator('.intro').first()); await sleep(300);
    await fr.evaluate(() => KY.ui.play.run.simulate(KY.stage('1-5').test.great));
    await sleep(21000);                                                          // play + verdict + card
  }
  await r.stop();
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
