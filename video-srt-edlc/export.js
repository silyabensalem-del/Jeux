// Usage : node export.js [fps] [sortie.mp4] [--stills]
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const path = require('path');
(async () => {
  const fps = +(process.argv[2] || 30);
  const out = process.argv[3] || 'SRT-EDLC-sur-la-route-des-territoires.mp4';
  const stills = process.argv.includes('--stills');
  const browser = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const page = await browser.newPage({ viewport: { width: 1080, height: 1080 } });
  page.on('console', m => console.log('[page]', m.text()));
  page.on('pageerror', e => console.error('[err]', e.message));
  await page.addInitScript(() => { window.__export = true; });
  await page.goto('file://' + path.resolve(__dirname, 'index.html'));
  await page.evaluate(() => window.ready);
  const dur = await page.evaluate(() => window.DURATION);
  const grab = t => page.evaluate(t => { render(t); return document.getElementById('c').toDataURL('image/png').split(',')[1]; }, t);
  if (stills) {
    const fs = require('fs');
    for (const t of (process.env.STILLS ? process.env.STILLS.split(",").map(Number) : [1.5, 6, 12, 20, 30, 40, dur - 2])) fs.writeFileSync(`/tmp/claude-0/s/465380811779/scratchpad/still-${t.toFixed(1)}.png`, Buffer.from(await grab(t), 'base64'));
    console.log('duration', dur); await browser.close(); return;
  }
  const ff = spawn('ffmpeg', ['-y', '-f', 'image2pipe', '-framerate', String(fps), '-i', '-',
    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-preset', 'slow', '-movflags', '+faststart', out], { stdio: ['pipe', 'ignore', 'inherit'] });
  const n = Math.ceil(dur * fps);
  for (let i = 0; i <= n; i++) {
    const buf = Buffer.from(await grab(i / fps), 'base64');
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end();
  await new Promise(r => ff.on('close', r));
  await browser.close();
  console.log('OK', out, dur.toFixed(1) + 's', n + 1, 'frames');
})();
