// Renders thumbnails and cover pictures from video/thumbnails.json with templates/pop.html, in the look of the series.
//   video/out/thumbs/<id>/<variant>.png   (YouTube film: 1280x720, under 2 MB; Shorts or reels: 1080x1920)
// Usage: [THUMBS=drafts.json] node templates/render-thumb.js [id ...] [--sheet]   (no id: all). --sheet also writes sheet.png, all variants
// side by side, to choose from on a phone. Needs Playwright (Chromium) and sjs-donut-factory (templates/game.js).
// Thumbnails stay in video/out/ (not in git) until Steffen approves one; browser screenshots carry no EXIF data.
//
// Buffer cannot upload a custom YouTube thumbnail (it only picks a frame of the video, thumbnailOffset). An approved
// thumbnail is uploaded in YouTube Studio; see video/README.md, section «Thumbnails».
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const game = require('./game.js');
const { gameScenes } = require('./game-scenes.js');

const root = path.resolve(__dirname, '..');
// THUMBS=<file> renders drafts kept outside the public repository; git holds only approved variants
const data = JSON.parse(fs.readFileSync(process.env.THUMBS || path.join(root, 'video', 'thumbnails.json'), 'utf8'));
const args = process.argv.slice(2);
const only = args.filter((a) => !a.startsWith('--'));
const MAX_BYTES = 2 * 1024 * 1024; // YouTube's limit for a custom thumbnail

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1280, height: 1920 }, deviceScaleFactor: 1 });
  const errors = [];
  page.on('pageerror', (e) => errors.push(e.message));
  await page.goto('file://' + path.join(__dirname, 'pop.html'));
  await page.addStyleTag({ content: game.fontsCss() });
  await page.evaluate(() => Promise.all(['400 40px "Luckiest Guy"', '700 40px Nunito', '800 40px Nunito', '900 40px Nunito'].map((f) => document.fonts.load(f))));
  await page.evaluate(([P, S]) => { window.P = P; window.S = S; }, [game.portraits(), (await gameScenes(browser, null, { figures: false })).scenes]);
  const el = await page.$('#root');
  for (const t of data.thumbnails) {
    if (only.length && !only.includes(t.id)) continue;
    const [w, h] = t.size || [1280, 720];
    const dir = path.join(root, 'video', 'out', 'thumbs', t.id);
    fs.rmSync(dir, { recursive: true, force: true });
    fs.mkdirSync(dir, { recursive: true });
    const files = [];
    for (const v of t.variants) {
      // one still shot: the elements of the reel renderer, without animation
      await page.evaluate(([shot, w, h]) => {
        window.loadReel([Object.assign({ dur: 1000 }, shot)]);
        const r = document.getElementById('root');
        r.style.width = w + 'px'; r.style.setProperty('--H', h + 'px');
        window.reelFrame(0);
        return document.fonts.ready;
      }, [{ bg: v.bg, rays: v.rays, speed: v.speed, els: v.els }, w, h]);
      const file = path.join(dir, v.id + '.png');
      await el.screenshot({ path: file });
      let size = fs.statSync(file).size;
      if (size > MAX_BYTES) { // fall back to JPEG, still without EXIF
        fs.unlinkSync(file);
        const jpg = file.replace(/\.png$/, '.jpg');
        await el.screenshot({ path: jpg, type: 'jpeg', quality: 90 });
        size = fs.statSync(jpg).size;
        files.push(jpg);
      } else files.push(file);
      console.log(t.id, v.id, w + 'x' + h, (size / 1024).toFixed(0) + ' KB');
    }
    if (args.includes('--sheet')) await sheet(browser, files, path.join(dir, 'sheet.png'), t.variants.map((v) => v.id));
  }
  if (errors.length) console.error('page errors:', errors);
  await browser.close();
})();

// all variants of one video, labelled, as they look small in a feed
async function sheet(browser, files, out, labels) {
  const p = await browser.newPage({ viewport: { width: 1000, height: 400 }, deviceScaleFactor: 1 });
  const items = files.map((f, i) => '<figure><img src="data:image/' + (f.endsWith('.png') ? 'png' : 'jpeg') + ';base64,' + fs.readFileSync(f).toString('base64') + '"><figcaption>' + labels[i] + '</figcaption></figure>').join('');
  await p.setContent('<style>body{margin:0;padding:20px;background:#0f0f0f;color:#fff;font:700 22px Arial;display:flex;flex-wrap:wrap;gap:24px;width:960px}' +
    'figure{margin:0;width:456px}img{width:456px;border-radius:12px;display:block}figcaption{margin-top:8px}</style>' + items);
  await p.waitForLoadState('load');
  await p.screenshot({ path: out, fullPage: true });
  await p.close();
}
