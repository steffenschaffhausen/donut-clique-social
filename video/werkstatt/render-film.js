// Renders the pictures of a landscape film (1920 x 1080, 30 fps) from out/<id>/timeline.json (written by film.py).
// The map of Brückwil and its cameras come from sjs-donut-factory/world/brueckwil (day and night), the portraits and the
// fonts from the game (templates/game.js). Usage: node werkstatt/render-film.js <timeline.json> <out.mp4>
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');

const [tlFile, outFile] = process.argv.slice(2);
const TL = JSON.parse(fs.readFileSync(tlFile, 'utf8'));
const social = path.resolve(__dirname, '..', '..');
const game = require(path.join(social, 'templates', 'game.js'));
const worldDir = process.env.WORLD_DIR || path.join(game.dir, 'world');
const B = require(path.join(worldDir, 'brueckwil', 'brueckwil.js'));
const W = JSON.parse(fs.readFileSync(path.join(worldDir, 'brueckwil', 'brueckwil.json'), 'utf8'));
const P = game.portraits();
const FPS = 30, WIDTH = 1920, HEIGHT = 1080;
const clean = { portraits: P, labels: false, title: false, figures: false };
const day = B.render(W, clean).replace('<svg ', '<svg id="day" class="map" preserveAspectRatio="xMidYMid slice" ');
const night = B.render(W, Object.assign({ night: true, stadtfest: true }, clean)).replace('<svg ', '<svg id="night" class="map" preserveAspectRatio="xMidYMid slice" ');
const shots = {}; Object.keys(W.cameras.shots).forEach((k) => { shots[k] = B.viewBox(W, k); });
const truck = W.events.stadtfest.truck, truckAt = B.iso(W, truck.u + truck.w / 2, truck.v + truck.d / 2, truck.h + 8);
const FR = { mila: '#cfe7e6', jonas: '#ffd9cf', aysha: '#f8e3a6', leo: '#7fd6b5', vreni: '#fff6e6', erzaehler: '#fff6e6' };
const NAMES = { mila: 'Mila', jonas: 'Jonas', aysha: 'Aysha', leo: 'Leo', vreni: 'Tante Vreni' };
const images = {}; TL.beats.filter((b) => b.image).forEach((b) => { images[b.image] = 'data:image/png;base64,' + fs.readFileSync(path.join(social, b.image)).toString('base64'); });

const html = `<!doctype html><html><head><meta charset="utf-8"><style>${game.fontsCss()}
*{box-sizing:border-box}html,body{margin:0;background:#000}
#stage{position:relative;width:${WIDTH}px;height:${HEIGHT}px;overflow:hidden;background:#000;font-family:Nunito,Arial,sans-serif}
.map{position:absolute;left:0;top:0;width:${WIDTH}px;height:${HEIGHT}px;display:none}
.abs{position:absolute}
#img{inset:0;display:none}#img .bg{position:absolute;inset:-40px;background-size:cover;background-position:center;filter:blur(28px) brightness(.55)}#img img{position:absolute;left:50%;top:50%;height:96%;transform:translate(-50%,-50%) rotate(-1.5deg);border:10px solid #1d1d1b;box-shadow:16px 16px 0 #1d1d1b}
#vig{inset:0;background:radial-gradient(ellipse at center,rgba(0,0,0,0) 55%,rgba(0,0,0,.45) 100%);pointer-events:none}
.lb{left:0;width:100%;background:#000;height:0}#lbt{top:0}#lbb{bottom:0}
#rec{left:70px;top:150px;color:#fff6e6;font:900 34px Nunito;display:none;letter-spacing:.08em;text-shadow:0 2px 6px #000}#rec i{display:inline-block;width:22px;height:22px;border-radius:50%;background:#ff4d4d;margin-right:12px;vertical-align:-1px}
.cor{width:70px;height:70px;border:6px solid rgba(255,246,230,.85);display:none}#c1{left:50px;top:146px;border-right:0;border-bottom:0}#c2{right:50px;top:146px;border-left:0;border-bottom:0}#c3{left:50px;bottom:146px;border-right:0;border-top:0}#c4{right:50px;bottom:146px;border-left:0;border-top:0}
#bub{left:70px;bottom:90px;width:250px;height:250px;border-radius:50%;border:10px solid #1d1d1b;box-shadow:10px 10px 0 #1d1d1b;overflow:hidden;display:none;transform-origin:50% 100%}
#bub svg{width:100%;height:100%}#bubn{left:70px;bottom:52px;width:250px;text-align:center;font:400 48px "Luckiest Guy";color:#fff6e6;-webkit-text-stroke:9px #1d1d1b;paint-order:stroke fill;display:none}
#stk{left:50%;top:92px;transform:translateX(-50%);display:none}#stk span{display:inline-block;background:#fff6e6;border:8px solid #1d1d1b;box-shadow:9px 9px 0 #1d1d1b;border-radius:999px;padding:18px 44px 8px;font:400 64px "Luckiest Guy";color:#1d1d1b;white-space:nowrap}
#ttl{inset:0;display:none;align-items:center;justify-content:center;background:#ff7a5c}
#ttl .rays{position:absolute;inset:-50%;background:repeating-conic-gradient(from 0deg,rgba(255,246,230,.18) 0 9deg,rgba(255,246,230,0) 9deg 18deg)}
#ttl h1{position:relative;margin:0;white-space:pre-line;font:400 230px/0.92 "Luckiest Guy";color:#fff6e6;-webkit-text-stroke:20px #1d1d1b;paint-order:stroke fill;text-shadow:18px 18px 0 #1d1d1b;letter-spacing:.01em;text-align:center}
#txt{inset:0;display:none;align-items:center;justify-content:center;color:#fff6e6;font:900 76px Nunito;letter-spacing:.02em}
#flash{inset:0;background:#fff;opacity:0}
.puff{border-radius:50%;background:#b9c3d6;border:5px solid #1d1d1b;box-shadow:inset -8px -8px 0 rgba(29,29,27,.18);opacity:0}
</style></head><body><div id="stage">${day}${night}
<div id="img" class="abs"><div class="bg"></div><img></div>
<div id="smoke">${[0, 1, 2, 3, 4].map((i) => `<div class="abs puff" id="p${i}"></div>`).join('')}</div>
<div id="vig" class="abs"></div>
<div id="lbt" class="abs lb"></div><div id="lbb" class="abs lb"></div>
<div id="rec" class="abs"><i></i>REC <span></span></div><div id="c1" class="abs cor"></div><div id="c2" class="abs cor"></div><div id="c3" class="abs cor"></div><div id="c4" class="abs cor"></div>
<div id="bub" class="abs"></div><div id="bubn" class="abs"></div>
<div id="stk" class="abs"><span></span></div>
<div id="ttl" class="abs"><div class="rays"></div><h1></h1></div>
<div id="txt" class="abs"><span></span></div>
<div id="flash" class="abs"></div>
</div></body></html>`;

/* ---------- the state of one frame ---------- */
const ease = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
function between(a, b, t) { // centre moves, width changes evenly on a log scale
  const ca = [a[0] + a[2] / 2, a[1] + a[3] / 2], cb = [b[0] + b[2] / 2, b[1] + b[3] / 2];
  const w = Math.exp(Math.log(a[2]) + (Math.log(b[2]) - Math.log(a[2])) * t), h = w * 9 / 16;
  return [ca[0] + (cb[0] - ca[0]) * t - w / 2, ca[1] + (cb[1] - ca[1]) * t - h / 2, w, h];
}
// By day the camera first arrives at the place (so a sticker names what is in the picture), then drifts closer while the
// line is spoken; by night, on a tour and on 'slow' beats it moves over the whole beat.
const arrival = (b) => (b.scene === 'day' && !b.tour && !b.slow && b.cam[0] !== b.cam[1] ? Math.min(b.dur, clamp((b.lead || 0) + 700, 1600, 2600)) : b.dur);
function camera(b, local) {
  const list = b.tour ? [b.cam[0]].concat(b.tour) : b.cam, arrive = arrival(b);
  const t = clamp(local / arrive, 0, 1), seg = (list.length - 1) * t, i = Math.min(list.length - 2, Math.floor(seg));
  const k = b.slow ? seg - i : ease(seg - i);
  let vb = between(shots[list[i]], shots[list[i + 1]], k);
  if (arrive < b.dur && local > arrive) { const z = 1 + 0.06 * (local - arrive) / (b.dur - arrive), w = vb[2] / z, h = vb[3] / z; vb = [vb[0] + (vb[2] - w) / 2, vb[1] + (vb[3] - h) / 2, w, h]; }
  if (b.shake) { const s = b.shake * vb[2] / 1920 * 6, tt = (b.start + local) / 1000; vb = [vb[0] + s * (Math.sin(tt * 13.1) + 0.6 * Math.sin(tt * 27.3)), vb[1] + s * (Math.cos(tt * 11.7) + 0.5 * Math.sin(tt * 31.9)), vb[2], vb[3]]; }
  return vb;
}
function frameState(ms) {
  const b = TL.beats.find((x) => ms >= x.start && ms < x.start + x.dur) || TL.beats[TL.beats.length - 1];
  const local = ms - b.start, s = { scene: b.scene, letterbox: b.letterbox ? 132 : 0, rec: !!b.rec, ms };
  if (b.scene === 'day' || b.scene === 'night') s.vb = camera(b, local);
  if (b.image) s.image = images[b.image];
  const talking = b.cue !== undefined && local >= b.lead && local <= b.lead + b.voice + 250;
  if (b.bubble && b.who) s.bubble = { who: b.who, svg: P[b.who] || '', bg: FR[b.who], name: NAMES[b.who] || '', pop: clamp((local - b.lead + 250) / 250, 0, 1), talk: talking ? Math.abs(Math.sin(local / 90)) : 0 };
  if (b.sticker) { const at = arrival(b) < b.dur ? arrival(b) - 250 : (b.scene === 'day' && !b.slow ? Math.max(300, 0.55 * b.dur) : 300); s.sticker = { text: b.sticker, pop: clamp((local - at) / 280, 0, 1) }; if (s.sticker.pop <= 0) delete s.sticker; }
  if (b.tour) { const names = { muehle: 'Mühle', bauernhof: 'Bauernhof', markt: 'Markt', zuckerwerk: 'Zuckerwerk AG', dorfplatz: 'Dorfplatz' }; const seg = Math.min(b.tour.length - 1, Math.floor(clamp(local / b.dur, 0, 0.999) * b.tour.length)); s.sticker = { text: names[b.tour[seg]], pop: clamp(((local / b.dur) * b.tour.length - seg) * 4, 0, 1) }; }
  if (b.title) { const k = clamp(local / 380, 0, 1); s.title = { text: b.title, scale: 3 - 2 * ease(k) + (k >= 1 ? 0.02 * Math.sin(local / 120) : 0) }; s.flash = local < 120 ? 0.9 * (1 - local / 120) : 0; }
  if (b.text) s.text = b.text.slice(0, Math.round(b.text.length * clamp((local - b.lead) / Math.max(400, b.voice), 0, 1)));
  if (b.smoke && s.vb) { // puffs out of the truck's chimney, sized in map units so they stay on the truck at any zoom
    const k = WIDTH / s.vb[2], x = (truckAt[0] - s.vb[0]) * k, y = (truckAt[1] - s.vb[1]) * k;
    s.smoke = [0, 1, 2, 3, 4].map((i) => { const t = ((local / 1000) * 0.8 + i * 0.2) % 1; return [x + (Math.sin(t * 5 + i * 1.7) * 6 + t * 14) * k, y - (6 + t * 60) * k, (12 + t * 22) * k, Math.min(1, t * 8) * (t > 0.75 ? (1 - t) * 4 : 1)]; });
  }
  return s;
}

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: WIDTH, height: HEIGHT }, deviceScaleFactor: 1 });
  const errors = []; page.on('pageerror', (e) => errors.push(e.message));
  const tmp = path.resolve(path.dirname(outFile), 'film.html');
  fs.writeFileSync(tmp, html);
  await page.goto('file://' + tmp);
  await page.evaluate(() => Promise.all(['400 40px "Luckiest Guy"', '900 40px Nunito'].map((f) => document.fonts.load(f))));
  await page.evaluate(() => {
    const $ = (id) => document.getElementById(id);
    window.show = (s) => {
      ['day', 'night'].forEach((k) => { $(k).style.display = s.scene === k ? 'block' : 'none'; });
      if (s.vb) $(s.scene).setAttribute('viewBox', s.vb.map((n) => n.toFixed(1)).join(' '));
      $('img').style.display = s.image ? 'block' : 'none';
      if (s.image && $('img').dataset.src !== s.image) { $('img').dataset.src = s.image; $('img').querySelector('img').src = s.image; $('img').querySelector('.bg').style.backgroundImage = 'url(' + s.image + ')'; }
      $('lbt').style.height = $('lbb').style.height = s.letterbox + 'px';
      ['rec', 'c1', 'c2', 'c3', 'c4'].forEach((k) => { $(k).style.display = s.rec ? 'block' : 'none'; });
      if (s.rec) { const sec = 23 * 3600 + 41 * 60 + 7 + Math.floor(s.ms / 1000); $('rec').querySelector('span').textContent = [Math.floor(sec / 3600), Math.floor(sec / 60) % 60, sec % 60].map((n) => String(n).padStart(2, '0')).join(':'); $('rec').querySelector('i').style.opacity = Math.floor(s.ms / 500) % 2 ? 0.2 : 1; }
      const bub = $('bub'), bn = $('bubn');
      if (s.bubble && s.bubble.pop > 0) { if (bub.dataset.who !== s.bubble.who) { bub.dataset.who = s.bubble.who; bub.innerHTML = '<svg viewBox="36 24 128 128">' + s.bubble.svg + '</svg>'; bub.style.background = s.bubble.bg; bn.textContent = s.bubble.name; }
        bub.style.display = bn.style.display = 'block'; const k = s.bubble.pop; bub.style.transform = 'scale(' + (k < 1 ? k * 1.1 : 1 + s.bubble.talk * 0.035) + ') rotate(' + (-4 + s.bubble.talk * 3) + 'deg)'; bn.style.opacity = k; }
      else { bub.style.display = bn.style.display = 'none'; }
      $('stk').style.display = s.sticker ? 'block' : 'none';
      if (s.sticker) { $('stk').querySelector('span').textContent = s.sticker.text; $('stk').style.transform = 'translateX(-50%) scale(' + (s.sticker.pop < 1 ? s.sticker.pop * 1.15 : 1) + ') rotate(-3deg)'; }
      $('ttl').style.display = s.title ? 'flex' : 'none';
      if (s.title) { $('ttl').querySelector('h1').textContent = s.title.text; $('ttl').querySelector('h1').style.transform = 'scale(' + s.title.scale + ') rotate(-3deg)'; }
      $('txt').style.display = s.scene === 'black' ? 'flex' : 'none'; $('txt').querySelector('span').textContent = s.text || '';
      $('flash').style.opacity = s.flash || 0;
      for (let i = 0; i < 5; i++) { const p = $('p' + i), d = s.smoke && s.smoke[i]; p.style.opacity = d ? d[3] : 0; if (d) { p.style.left = (d[0] - d[2] / 2) + 'px'; p.style.top = (d[1] - d[2] / 2) + 'px'; p.style.width = p.style.height = d[2] + 'px'; } }
    };
  });
  if (process.env.STILLS) { // STILLS=1200,5000,... -> single pictures at these milliseconds, for checking
    for (const ms of process.env.STILLS.split(',').map(Number)) {
      await page.evaluate((s) => window.show(s), frameState(ms));
      await page.screenshot({ path: path.join(path.dirname(outFile), 'still-' + ms + '.png') });
    }
    await browser.close();
    fs.unlinkSync(tmp);
    if (errors.length) { console.error('page errors:', errors); process.exit(1); }
    return console.log('stills', process.env.STILLS);
  }
  const frames = fs.mkdtempSync(path.join(path.dirname(outFile), 'frames-'));
  const total = Math.round(TL.total / 1000 * FPS);
  for (let f = 0; f < total; f++) {
    await page.evaluate((s) => window.show(s), frameState(f * 1000 / FPS));
    await page.screenshot({ path: path.join(frames, String(f).padStart(5, '0') + '.jpg'), type: 'jpeg', quality: 90 });
    if (f % 300 === 0) console.log('frame', f, '/', total);
  }
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', String(FPS), '-i', path.join(frames, '%05d.jpg'),
    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-preset', 'medium', '-movflags', '+faststart', outFile]);
  fs.rmSync(frames, { recursive: true, force: true });
  fs.unlinkSync(tmp);
  if (errors.length) { console.error('page errors:', errors); process.exit(1); }
  await browser.close();
  console.log('pictures', (TL.total / 1000).toFixed(1) + ' s,', total, 'frames');
})();
