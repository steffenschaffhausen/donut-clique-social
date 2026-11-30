// Renders the shots of a Short with templates/pop.html: a silent MP4 (1080x1920, 30 fps) and a cover.
// Usage: node werkstatt/render-short.js <shots.json> <out.mp4> <cover.png>   (needs Playwright with Chromium, ffmpeg)
// Browser screenshots carry no EXIF data.
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');

const [shotsFile, outFile, coverFile] = process.argv.slice(2);
const tpl = path.resolve(__dirname, '..', '..', 'templates');
const game = require(path.join(tpl, 'game.js')); // portraits and fonts come from the game
const { gameScenes } = require(path.join(tpl, 'game-scenes.js')); // the scene pictures, drawn by the game itself
const { shots, cover } = JSON.parse(fs.readFileSync(shotsFile, 'utf8'));
const FPS = 30;

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  const errors = [];
  page.on('pageerror', (e) => errors.push(e.message));
  await page.goto('file://' + path.join(tpl, 'pop.html'));
  await page.addStyleTag({ content: game.fontsCss() });
  await page.evaluate(() => Promise.all(['400 40px "Luckiest Guy"', '700 40px Nunito', '800 40px Nunito', '900 40px Nunito'].map((f) => document.fonts.load(f))));
  await page.evaluate(([P, S]) => { window.P = P; window.S = S; }, [
    game.portraits(),
    (await gameScenes(browser, null, { figures: false })).scenes, // the post renderer adds the figures
  ]);
  const el = await page.$('#root');
  const frames = fs.mkdtempSync(path.join(path.dirname(outFile), 'frames-'));
  await page.evaluate((s) => window.loadReel(s), shots);
  const ms = await page.evaluate(() => window.reelDuration());
  const n = Math.round((ms / 1000) * FPS);
  for (let f = 0; f < n; f++) {
    await page.evaluate((t) => window.reelFrame(t), (f * 1000) / FPS);
    await el.screenshot({ path: path.join(frames, String(f).padStart(4, '0') + '.jpg'), type: 'jpeg', quality: 92 });
  }
  await page.evaluate((t) => window.reelFrame(t), cover);
  await el.screenshot({ path: coverFile });
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', String(FPS), '-i', path.join(frames, '%04d.jpg'),
    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-preset', 'medium', '-movflags', '+faststart', outFile]);
  fs.rmSync(frames, { recursive: true, force: true });
  if (errors.length) { console.error('page errors:', errors); process.exit(1); }
  console.log('video', (ms / 1000).toFixed(1) + ' s,', n, 'frames');
  await browser.close();
})();
