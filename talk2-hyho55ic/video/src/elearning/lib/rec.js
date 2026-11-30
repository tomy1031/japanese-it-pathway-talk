// Screen + sound recorder: headed Chromium on Xvfb :99, sound to the PulseAudio sink "rec", ffmpeg captures both.
const { chromium } = require('playwright');
const { spawn } = require('child_process');
process.env.DISPLAY = ':99';
process.env.XDG_RUNTIME_DIR = '/tmp/xdg-rt';

async function launch(scale = 1.25, W = 1920, H = 1080, extraArgs = []) {
  const fs = require('fs');
  const dir = fs.mkdtempSync('/tmp/rec-profile-');
  fs.mkdirSync(dir + '/Default', { recursive: true });
  fs.writeFileSync(dir + '/Default/Preferences', JSON.stringify({
    translate: { enabled: false }, translate_blocked_languages: ['ja', 'en'], intl: { accept_languages: 'ja,en' } }));
  const context = await chromium.launchPersistentContext(dir, {
    headless: false, viewport: null, locale: 'ja-JP',
    args: ['--window-position=0,0', `--window-size=${Math.round(W / scale)},${Math.round(H / scale)}`, `--force-device-scale-factor=${scale}`, '--kiosk',
      '--autoplay-policy=no-user-gesture-required', '--no-first-run', '--lang=ja', '--disable-features=Translate,TranslateUI,MediaRouter', '--disable-translate', '--disable-infobars', '--hide-scrollbars',
      '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', ...extraArgs],
  });
  const page = context.pages()[0] || await context.newPage();
  return { browser: context, context, page };
}

function record(out, W = 1920, H = 1080) {
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error',
    '-use_wallclock_as_timestamps', '1', '-thread_queue_size', '1024', '-f', 'x11grab', '-video_size', `${W}x${H}`, '-framerate', '30', '-draw_mouse', '0', '-i', ':99',
    '-use_wallclock_as_timestamps', '1', '-thread_queue_size', '1024', '-f', 'pulse', '-i', 'rec.monitor',
    '-copyts', '-start_at_zero', '-vsync', 'cfr', '-af', 'aresample=async=1',
    '-c:v', 'libx264', '-preset', 'ultrafast', '-crf', '16', '-pix_fmt', 'yuv420p', '-c:a', 'pcm_s16le', out],
    { stdio: ['pipe', 'inherit', 'inherit'], env: process.env });
  const t0 = Date.now();
  return {
    t0,
    stop: () => new Promise(res => { ff.on('close', res); ff.stdin.write('q'); }),
  };
}
const sleep = ms => new Promise(r => setTimeout(r, ms));
module.exports = { launch, record, sleep };

// A soft ring where the learner taps, so viewers see the action (the real cursor is not drawn).
async function tap(page, locator, { hold = 350 } = {}) {
  await locator.scrollIntoViewIfNeeded().catch(() => {});
  await new Promise(r => setTimeout(r, 250));
  const box = await locator.boundingBox();
  if (!box) throw new Error('nothing to tap');
  const x = box.x + box.width / 2, y = box.y + box.height / 2;
  await page.evaluate(([x, y]) => {
    const d = document.createElement('div');
    d.style.cssText = `position:fixed;left:${x - 28}px;top:${y - 28}px;width:56px;height:56px;border-radius:50%;` +
      'background:rgba(255,77,109,.28);border:3px solid rgba(255,77,109,.9);z-index:2147483647;pointer-events:none;' +
      'transform:scale(.4);opacity:1;transition:transform .45s ease-out,opacity .6s ease-out .25s';
    document.body.appendChild(d);
    requestAnimationFrame(() => { d.style.transform = 'scale(1.25)'; d.style.opacity = '0'; });
    setTimeout(() => d.remove(), 1200);
  }, [x, y]);
  await new Promise(r => setTimeout(r, hold));
  await page.mouse.click(x, y);
}
module.exports.tap = tap;

// Sync marker: a magenta flash and a 1 kHz beep at the same moment. fix.py finds both and lines up sound and picture.
async function mark(page) {
  await page.evaluate(() => new Promise(res => {
    const d = document.createElement('div');
    d.style.cssText = 'position:fixed;inset:0;background:#ff00ff;z-index:2147483647';
    const c = new (window.AudioContext || window.webkitAudioContext)();
    c.resume().then(() => {
      const o = c.createOscillator(); o.frequency.value = 1000; o.connect(c.destination);
      document.body.appendChild(d); o.start(); o.stop(c.currentTime + 0.25);
      setTimeout(() => { d.remove(); c.close(); res(); }, 250);
    });
  }));
}
module.exports.mark = mark;
