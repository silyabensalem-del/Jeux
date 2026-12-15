// Usage :
//   node export.js [fps] [sortie.mp4]        → vidéo (sans son)
//   node export.js x x --stills              → images de contrôle (STILLS=1.5,6,...)
//   node export.js --cues                    → repères de la bande-son (CUES_OUT=fichier.json)
// Variable FORMAT=1x1 (défaut) ou 4x5
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');
(async () => {
  const FORMAT = process.env.FORMAT || '1x1';
  const HC = FORMAT === '4x5' ? 1350 : 1080;
  const fps = +(process.argv[2]) || 30;
  const out = process.argv[3] || 'SRT-EDLC-sur-la-route-des-territoires.mp4';
  const browser = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const page = await browser.newPage({ viewport: { width: 1080, height: HC } });
  page.on('pageerror', e => console.error('[err]', e.message));
  await page.addInitScript(f => { window.__export = true; window.__format = f; }, FORMAT);
  await page.goto('file://' + path.resolve(__dirname, 'index.html'));
  await page.evaluate(() => window.ready);
  const dur = await page.evaluate(() => window.DURATION);
  if (process.argv.includes('--cues')) {
    fs.writeFileSync(process.env.CUES_OUT || 'cues.json', JSON.stringify(await page.evaluate(() => window.CUES)));
    await browser.close(); return;
  }
  const grab = t => page.evaluate(t => { render(t); return document.getElementById('c').toDataURL('image/png').split(',')[1]; }, t);
  if (process.argv.includes('--stills')) {
    const dir = process.env.STILLS_DIR || '/tmp/claude-0/s/465380811779/scratchpad';
    const times = process.env.STILLS ? process.env.STILLS.split(',').map(Number) : [1.5, 6, 12, 20, 30, dur - 2];
    for (const t of times) fs.writeFileSync(`${dir}/still-${t.toFixed(1)}.png`, Buffer.from(await grab(t), 'base64'));
    console.log('duration', dur); await browser.close(); return;
  }
  const ff = spawn('ffmpeg', ['-y', '-f', 'image2pipe', '-framerate', String(fps), '-i', '-',
    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '17', '-preset', 'slow', '-profile:v', 'high',
    '-movflags', '+faststart', out], { stdio: ['pipe', 'ignore', 'inherit'] });
  const n = Math.ceil(dur * fps);
  for (let i = 0; i < n; i++) {
    const buf = Buffer.from(await grab(i / fps), 'base64');
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end();
  await new Promise(r => ff.on('close', r));
  await browser.close();
  console.log('OK', out, FORMAT, dur.toFixed(1) + 's', n, 'frames');
})();
