// Renders the pictures of a landscape film (1920 x 1080, 30 fps) from out/<id>/timeline.json (written by film.py).
// Everything comes from its one source: the map of Brückwil, its cameras and its moving parts from
// sjs-donut-factory/world/brueckwil (day and night), the scene pictures with the clique, their animations and the
// portraits from the game itself (game-scenes.js, templates/game.js), the fonts from the game, the logo from
// templates/pop.html. Usage: node werkstatt/render-film.js <timeline.json> <out.mp4>
//   STILLS=1200,5000 node werkstatt/render-film.js ...   -> still-<ms>.png next to <out.mp4>, for checking
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');
const { gameScenes } = require(path.join(__dirname, '..', '..', 'templates', 'game-scenes.js'));

const [tlFile, outFile] = process.argv.slice(2);
const TL = JSON.parse(fs.readFileSync(tlFile, 'utf8'));
const social = path.resolve(__dirname, '..', '..');
const game = require(path.join(social, 'templates', 'game.js'));
const worldDir = process.env.WORLD_DIR || path.join(game.dir, 'world');
const bwFile = path.join(worldDir, 'brueckwil', 'brueckwil.js');
const B = require(bwFile);
const W = JSON.parse(fs.readFileSync(path.join(worldDir, 'brueckwil', 'brueckwil.json'), 'utf8'));
const P = game.portraits();
const LOGO = fs.readFileSync(path.join(social, 'templates', 'pop.html'), 'utf8').match(/const LOGO = '(<svg.*?<\/svg>)';/)[1];
const FPS = 30, WIDTH = 1920, HEIGHT = 1080;
const clean = { portraits: P, labels: false, title: false, figures: false };
const day = B.render(W, clean).replace('<svg ', '<svg id="day" class="map" preserveAspectRatio="xMidYMid slice" ');
const night = B.render(W, Object.assign({ night: true, stadtfest: true }, clean)).replace('<svg ', '<svg id="night" class="map" preserveAspectRatio="xMidYMid slice" ');
const shots = {}; Object.keys(W.cameras.shots).forEach((k) => { shots[k] = B.viewBox(W, k); });
const truck = W.events.stadtfest.truck, truckAt = B.iso(W, truck.u + truck.w / 2, truck.v + truck.d / 2, truck.h + 8);
const FR = { mila: '#cfe7e6', jonas: '#ffd9cf', aysha: '#f8e3a6', leo: '#7fd6b5', vreni: '#fff6e6', erzaehler: '#fff6e6' };
const NAMES = { mila: 'Mila', jonas: 'Jonas', aysha: 'Aysha', leo: 'Leo', vreni: 'Tante Vreni' };
const images = {}; TL.beats.filter((b) => b.image).forEach((b) => { images[b.image] = 'data:image/png;base64,' + fs.readFileSync(path.join(social, b.image)).toString('base64'); });
// the presenter: a friend as the game draws them (bust 200 x 240), eyes and mouth wrapped so they can blink and talk
const presenterSvg = (who) => P[who]
  .replace(/<ellipse cx="([\d.]+)" cy="([\d.]+)" rx="4" ry="5" fill="#1d1d1b"\/>/g, (m, x, y) => `<g class="pe" data-x="${x}" data-y="${y}">${m}</g>`)
  .replace(/<path d="M8\d 12\d Q100 1\d\d 11\d 12\d Z"[^>]*\/>/, (m) => `<g class="pm">${m}</g>`)
  .replace(/<path d="M9\d 13\d Q100 1\d\d 10\d 13\d Q100 1\d\d 9\d 13\d Z" fill="#ff7a5c"\/>/, (m) => `<g class="pm">${m}</g>`); // the tongue
const TIE = '<g class="tie" transform="rotate(16 100 170)"><path d="M90 166 L110 166 L106 182 L94 182 Z" fill="#ff7a5c" stroke="#1d1d1b" stroke-width="5" stroke-linejoin="round"/><path d="M94 182 L106 182 L114 232 L100 248 L86 232 Z" fill="#ff7a5c" stroke="#1d1d1b" stroke-width="5" stroke-linejoin="round"/><path d="M92 198 L109 192 M90 214 L111 207 M89 230 L113 222" stroke="#1f6f78" stroke-width="5"/></g>';

/* ---------- the timeline, prepared once ---------- */
let anim = 0, prev = null;
TL.beats.forEach((b) => {
  if (b.freeze === 'end') b.freeze = b.lead + b.voice + 150; // the picture stops when the line is over
  b.animStart = anim; anim += b.dur * (b.slowmo || 1); // map time runs on, slower in slow motion
  if (b.game) b.gt0 = b.gameAt !== undefined ? b.gameAt : (prev && prev.game === b.game ? prev.gt0 + Math.min(prev.dur, prev.freeze === undefined ? prev.dur : prev.freeze) : 0);
  if (b.game) b.kb0 = prev && prev.game === b.game ? prev.kb0 + prev.dur : 0;
  if (b.presenter) b.presIn = !(prev && prev.presenter);
  prev = b;
});
const needed = [...new Set(TL.beats.filter((b) => b.game).map((b) => b.game))];

const css = (gameCss) => `${game.fontsCss()}${gameCss}
*{box-sizing:border-box}html,body{margin:0;background:#000}
#stage{position:relative;width:${WIDTH}px;height:${HEIGHT}px;overflow:hidden;background:#000;font-family:Nunito,Arial,sans-serif;--sans:Nunito,Arial,sans-serif;--display:"Luckiest Guy",Impact,sans-serif}
.map{position:absolute;left:0;top:0;width:${WIDTH}px;height:${HEIGHT}px;display:none}
.abs{position:absolute}.hide{display:none}
#gm{left:0;top:140px;width:${WIDTH}px;height:800px;overflow:hidden;display:none;background:#000}
#gm .in{width:100%;height:100%;transform-origin:50% 62%}#gm .scene{border:0;border-radius:0;box-shadow:none;background:none;height:100%}#gm .scene svg{width:100%;height:100%}
#studio{inset:0;display:none;background:#cfe7e6}
#studio .wall{position:absolute;inset:0;background:repeating-linear-gradient(90deg,rgba(31,111,120,.07) 0 70px,rgba(31,111,120,0) 70px 140px)}
#studio .floor{position:absolute;left:0;right:0;bottom:0;height:200px;background:#e8a961;border-top:10px solid #1d1d1b}
#studio .poster{position:absolute;left:150px;top:150px;width:420px;height:470px;background:#fff6e6;border:10px solid #1d1d1b;box-shadow:14px 14px 0 rgba(29,29,27,.3);transform:rotate(-3deg);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:16px}
#studio .poster svg{width:230px;height:230px}#studio .poster b{font:400 54px/1 "Luckiest Guy";color:#1d1d1b;text-align:center}
#img{inset:0;display:none}#img .bg{position:absolute;inset:-40px;background-size:cover;background-position:center;filter:blur(28px) brightness(.55)}#img img{position:absolute;left:50%;top:50%;height:96%;transform:translate(-50%,-50%) rotate(-1.5deg);border:10px solid #1d1d1b;box-shadow:16px 16px 0 #1d1d1b}
#pres{width:640px;height:768px;bottom:-60px;right:70px;display:none;filter:drop-shadow(14px 14px 0 rgba(29,29,27,.35));transform-origin:50% 100%}
#pres svg{width:100%;height:100%;overflow:visible}
.puff{border-radius:50%;background:#b9c3d6;border:5px solid #1d1d1b;box-shadow:inset -8px -8px 0 rgba(29,29,27,.18);opacity:0}
#rain{inset:0;display:none;background:rgba(24,36,58,.38)}#rain i{position:absolute;width:4px;height:56px;border-radius:2px;background:rgba(220,235,255,.55);transform:rotate(14deg)}
#vig{inset:0;background:radial-gradient(ellipse at center,rgba(0,0,0,0) 55%,rgba(0,0,0,.45) 100%);pointer-events:none}
.lb{left:0;width:100%;background:#000;height:0}#lbt{top:0}#lbb{bottom:0}
#rec{left:70px;top:150px;color:#fff6e6;font:900 34px Nunito;display:none;letter-spacing:.08em;text-shadow:0 2px 6px #000}#rec i{display:inline-block;width:22px;height:22px;border-radius:50%;background:#ff4d4d;margin-right:12px;vertical-align:-1px}
.cor{width:70px;height:70px;border:6px solid rgba(255,246,230,.85);display:none}#c1{left:50px;top:146px;border-right:0;border-bottom:0}#c2{right:50px;top:146px;border-left:0;border-bottom:0}#c3{left:50px;bottom:146px;border-right:0;border-top:0}#c4{right:50px;bottom:146px;border-left:0;border-top:0}
#bub{left:70px;bottom:90px;width:250px;height:250px;border-radius:50%;border:10px solid #1d1d1b;box-shadow:10px 10px 0 #1d1d1b;overflow:hidden;display:none;transform-origin:50% 100%}
#bub svg{width:100%;height:100%}#bubn{left:70px;bottom:52px;width:250px;text-align:center;font:400 48px "Luckiest Guy";color:#fff6e6;-webkit-text-stroke:9px #1d1d1b;paint-order:stroke fill;display:none}
#sub{left:50%;bottom:34px;transform:translateX(-50%);display:none;max-width:1240px;text-align:center}#sub span{display:inline-block;background:rgba(29,29,27,.86);color:#fff6e6;border-radius:18px;padding:10px 30px 12px;font:900 50px/1.25 Nunito}
#stk{left:50%;top:92px;transform:translateX(-50%);display:none}#stk span{display:inline-block;background:#fff6e6;border:8px solid #1d1d1b;box-shadow:9px 9px 0 #1d1d1b;border-radius:999px;padding:18px 44px 8px;font:400 64px "Luckiest Guy";color:#1d1d1b;white-space:nowrap}
#stamp{left:80px;top:176px;display:none;background:#1d1d1b;color:#fff6e6;font:400 58px/1 "Luckiest Guy";letter-spacing:.04em;padding:18px 30px 8px;border-radius:16px;transform-origin:0 50%;box-shadow:8px 8px 0 rgba(29,29,27,.35);text-transform:uppercase;white-space:nowrap}
#big{inset:0;display:none;align-items:center;justify-content:center;pointer-events:none}
#big b{font:400 170px/0.95 "Luckiest Guy";color:#fff6e6;-webkit-text-stroke:16px #1d1d1b;paint-order:stroke fill;text-shadow:14px 14px 0 #1d1d1b;text-align:center;white-space:pre-line}
#card{left:0;right:0;bottom:170px;display:none;justify-content:center}
#card div{padding:26px 56px 8px;border:10px solid #1d1d1b;box-shadow:14px 14px 0 #1d1d1b;border-radius:28px;transform:rotate(-3deg);white-space:nowrap}
#card b{font:400 120px/1 "Luckiest Guy";color:#fff6e6;-webkit-text-stroke:14px #1d1d1b;paint-order:stroke fill}
#gm.frozen .in{filter:saturate(.55) contrast(1.05)}
#note{right:110px;top:250px;width:620px;display:none;background:#fff6e6;border:8px solid #1d1d1b;box-shadow:12px 12px 0 rgba(29,29,27,.4);padding:40px 44px;transform:rotate(3deg);font:900 46px/1.25 Nunito;color:#1d1d1b;white-space:pre-line}
#note:before{content:"";position:absolute;left:50%;top:-30px;width:150px;height:46px;margin-left:-75px;background:rgba(232,178,44,.75);transform:rotate(-4deg)}
#phone{left:50%;top:110px;width:470px;height:900px;margin-left:-235px;display:none;background:#1d1d1b;border-radius:70px;padding:22px;box-shadow:20px 20px 0 rgba(0,0,0,.35)}
#phone .scr{position:relative;width:100%;height:100%;border-radius:52px;overflow:hidden;background:#fff6e6}
#phone .lock{position:absolute;inset:0;background:linear-gradient(#0d1a2c,#243f62);color:#fff6e6;text-align:center}
#phone .lock .t{font:900 130px/1 Nunito;margin-top:120px}#phone .lock .d{font:900 34px Nunito;opacity:.8;margin-top:10px}
.note{position:absolute;left:22px;right:22px;top:380px;background:#fff6e6;color:#1d1d1b;border:6px solid #1d1d1b;border-radius:30px;padding:20px;display:flex;gap:18px;align-items:center;text-align:left}
.note .av,.msg .av{flex:none;width:96px;height:96px;border-radius:50%;border:5px solid #1d1d1b;overflow:hidden}.note .av svg,.msg .av svg{width:100%;height:100%}
.note b{display:block;font:900 30px Nunito}.note span{display:block;font:900 40px/1.15 Nunito}
#phone .chat{position:absolute;inset:0;background:#fff6e6;display:none}
#phone .hd{position:relative;z-index:2;background:#1f6f78;color:#fff6e6;font:400 46px/1 "Luckiest Guy";padding:64px 30px 18px;border-bottom:6px solid #1d1d1b}
#phone .list{position:absolute;left:0;right:0;bottom:24px;display:flex;flex-direction:column;gap:16px;padding:0 20px}
.msg{display:flex;gap:12px;align-items:flex-end}.msg .av{width:72px;height:72px;border-width:4px}
.msg p{margin:0;background:#fff;border:5px solid #1d1d1b;border-radius:26px 26px 26px 6px;padding:12px 18px;font:900 29px/1.2 Nunito;color:#1d1d1b;max-width:330px}
.msg p small{display:block;font:900 22px Nunito;color:#1f6f78}
.msg.typing p{font-size:40px;letter-spacing:4px;padding:2px 18px 10px}
.pick{border:5px solid #1d1d1b;border-radius:22px;background:#e8b22c;padding:14px 18px;font:900 30px/1.2 Nunito;color:#1d1d1b;text-align:center}
#terms{inset:0;display:none}.term{position:absolute;background:#fff6e6;border:8px solid #1d1d1b;box-shadow:9px 9px 0 #1d1d1b;border-radius:22px;padding:18px 34px 6px;font:400 66px "Luckiest Guy";color:#1d1d1b;white-space:nowrap}
#check{left:120px;top:250px;display:none;background:#fff6e6;border:8px solid #1d1d1b;box-shadow:12px 12px 0 #1d1d1b;border-radius:30px;padding:30px 44px;transform:rotate(-2deg)}
#check div{font:900 52px/1.6 Nunito;color:#1d1d1b;white-space:nowrap}#check i{display:inline-block;width:60px;font-style:normal;color:#1f6f78}
#donut{left:0;top:0;width:340px;height:340px;display:none;filter:drop-shadow(14px 14px 0 rgba(0,0,0,.4))}#donut svg{width:100%;height:100%}
#ttl{inset:0;display:none;align-items:center;justify-content:center;background:#ff7a5c}
#raysbg{inset:0;display:none;background:#ff7a5c;overflow:hidden}
#ttl .rays,#end .rays,#raysbg .rays{position:absolute;inset:-50%;background:repeating-conic-gradient(from 0deg,rgba(255,246,230,.18) 0 9deg,rgba(255,246,230,0) 9deg 18deg)}
#ttl h1{position:relative;margin:0;white-space:pre-line;font:400 230px/0.92 "Luckiest Guy";color:#fff6e6;-webkit-text-stroke:20px #1d1d1b;paint-order:stroke fill;text-shadow:18px 18px 0 #1d1d1b;letter-spacing:.01em;text-align:center}
#end{inset:0;display:none;flex-direction:column;align-items:center;justify-content:center;gap:26px;background:#1f6f78;overflow:hidden}
#end .logo{position:relative;width:330px;height:330px;filter:drop-shadow(14px 14px 0 #1d1d1b)}#end .logo svg{width:100%;height:100%}
#end h2{position:relative;margin:0;font:400 140px/1 "Luckiest Guy";color:#fff6e6;-webkit-text-stroke:14px #1d1d1b;paint-order:stroke fill;text-shadow:12px 12px 0 #1d1d1b}
#end p{position:relative;margin:0;font:900 60px Nunito;color:#fff6e6;background:#1d1d1b;padding:10px 34px;border-radius:999px}
#cred{inset:0;display:none;background:#000;overflow:hidden}#cred .roll{position:absolute;left:0;right:0;text-align:center;color:#fff6e6}
#cred h3{font:400 76px/1.1 "Luckiest Guy";margin:0 0 50px}#cred p{font:900 40px/1.5 Nunito;margin:0 0 46px}#cred p small{display:block;font:900 30px/1.5 Nunito;color:#bfe3df}
#txt{inset:0;display:none;align-items:center;justify-content:center;color:#fff6e6;font:900 76px Nunito;letter-spacing:.02em}
#flash{inset:0;background:#fff;opacity:0}`;

const html = (gameCss) => `<!doctype html><html><head><meta charset="utf-8"><style>${css(gameCss)}</style>
<script>${fs.readFileSync(bwFile, 'utf8')}</script></head><body><div id="stage">${day}${night}
<div id="studio" class="abs"><div class="wall"></div><div class="poster">${LOGO}<b>Die Donut<br>Clique</b></div><div class="floor"></div></div>
<div id="gm" class="abs"><div class="in"></div></div>
<div id="img" class="abs"><div class="bg"></div><img></div>
<div id="raysbg" class="abs"><div class="rays"></div></div>
<div id="pres" class="abs"></div>
<div id="smoke">${[0, 1, 2, 3, 4].map((i) => `<div class="abs puff" id="p${i}"></div>`).join('')}</div>
<div id="rain" class="abs">${Array.from({ length: 80 }, () => '<i></i>').join('')}</div>
<div id="vig" class="abs"></div>
<div id="note" class="abs"></div>
<div id="terms" class="abs"></div><div id="check" class="abs"></div>
<div id="phone" class="abs"><div class="scr"><div class="lock"><div class="t">23:12</div><div class="d">Freitag</div></div><div class="chat"><div class="hd">Clique-Chat</div><div class="list"></div></div></div></div>
<div id="donut" class="abs">${LOGO}</div>
<div id="lbt" class="abs lb"></div><div id="lbb" class="abs lb"></div>
<div id="rec" class="abs"><i></i>REC <span></span></div><div id="c1" class="abs cor"></div><div id="c2" class="abs cor"></div><div id="c3" class="abs cor"></div><div id="c4" class="abs cor"></div>
<div id="bub" class="abs"></div><div id="bubn" class="abs"></div>
<div id="stk" class="abs"><span></span></div><div id="sub" class="abs"><span></span></div>
<div id="stamp" class="abs"></div>
<div id="card" class="abs"><div><b></b></div></div>
<div id="big" class="abs"><b></b></div>
<div id="ttl" class="abs"><div class="rays"></div><h1></h1></div>
<div id="end" class="abs"><div class="rays"></div><div class="logo">${LOGO}</div><h2>Die Donut Clique</h2><p></p></div>
<div id="cred" class="abs"><div class="roll"></div></div>
<div id="txt" class="abs"><span></span></div>
<div id="flash" class="abs"></div>
</div></body></html>`;

/* ---------- the state of one frame ---------- */
const ease = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
const pop = (local, at, len = 260) => clamp((local - at) / len, 0, 1);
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
  const talking = b.cue !== undefined && local >= b.lead && local <= b.lead + b.voice + 150;
  const talk = talking ? Math.abs(Math.sin(local / 95)) : 0, voiceK = b.voice ? clamp((local - b.lead) / b.voice, 0, 1) : 0;
  if (b.scene === 'day' || b.scene === 'night') { s.vb = camera(b, local); s.mapT = b.animStart + local * (b.slowmo || 1); }
  if (b.game) {
    const frozen = b.freeze !== undefined && local >= b.freeze;
    s.game = { key: b.game, t: b.gt0 + (frozen ? b.freeze : local), zoom: 1 + 0.07 * clamp((b.kb0 + local) / 12000, 0, 1), frozen, who: talking ? b.who : null, talk };
  }
  if (b.image) s.image = images[b.image];
  if (b.presenter) {
    const who = typeof b.presenter === 'string' ? b.presenter : (b.who || 'leo'), inK = b.presIn ? ease(clamp(local / 380, 0, 1)) : 1;
    s.pres = { who, side: b.side || 'right', inK, talk: b.who === who ? talk : 0, blink: (ms % 3700) < 130, tie: !!b.tie, tieFly: b.tieFly ? clamp((local - (b.dur - 1100)) / 800, 0, 1) : 0, t: ms };
  }
  if (b.bubble && b.who) s.bubble = { who: b.who, svg: P[b.who] || '', bg: FR[b.who], name: NAMES[b.who] || '', pop: clamp((local - b.lead + 250) / 250, 0, 1), talk };
  if (b.sticker) { const at = arrival(b) < b.dur ? arrival(b) - 250 : (b.scene === 'day' && !b.slow ? Math.max(300, 0.55 * b.dur) : 300); s.sticker = { text: b.sticker, pop: pop(local, at, 280) }; if (s.sticker.pop <= 0) delete s.sticker; }
  if (b.tour) { const names = { muehle: 'Mühle', bauernhof: 'Bauernhof', markt: 'Markt', zuckerwerk: 'Zuckerwerk AG', dorfplatz: 'Dorfplatz' }; const seg = Math.min(b.tour.length - 1, Math.floor(clamp(local / b.dur, 0, 0.999) * b.tour.length)); s.sticker = { text: names[b.tour[seg]], pop: clamp(((local / b.dur) * b.tour.length - seg) * 4, 0, 1) }; }
  if (b.stamp) s.stamp = { text: b.stamp, k: b.stampKeep ? 1 : pop(local, 120, 220) }; // stampKeep: the same stamp goes on from the beat before
  if (b.big) { const at = b.bigAt || 0, k = pop(local, at, 300); if (k > 0) { s.big = { text: b.big, scale: 2.2 - 1.2 * ease(k) }; s.flash = local - at < 120 ? 0.7 * (1 - (local - at) / 120) : 0; } }
  if (b.card && b.freeze !== undefined && local >= b.freeze) { const k = pop(local, b.freeze, 240); s.card = { text: b.card, bg: FR[b.cardWho || b.who] || '#fff6e6', scale: 1.8 - 0.8 * ease(k) }; s.flash = local - b.freeze < 100 ? 0.6 * (1 - (local - b.freeze) / 100) : 0; }
  if (b.note) s.note = { text: b.note, k: pop(local, b.noteAt !== undefined ? b.noteAt : (b.lead || 0) - 200, 300) };
  if (b.phone) s.phone = { mode: 'lock', from: b.phone.from, text: b.phone.text, who: b.phone.who, k: ease(clamp(local / 450, 0, 1)), shake: (local > 500 && local % 1300 < 520) ? Math.sin(local / 18) * 9 : 0, note: pop(local, 520, 200) };
  if (b.chat) { const n = b.chat.length, step = (b.voice || b.dur) / (n + 1); s.phone = { mode: 'chat', k: ease(clamp(local / 450, 0, 1)), shake: 0, items: b.chat.map((m, i) => { const at = (b.lead || 0) + i * step; return local >= at + 450 ? 2 : (local >= at ? 1 : 0); }), chat: b.chat, pick: b.pick && local >= (b.lead || 0) + n * step ? (local >= (b.lead || 0) + n * step + 700 ? 2 : 1) : 0, pickText: b.pick }; }
  if (b.rain) s.rain = { t: ms };
  if (b.terms) s.terms = b.terms.map((t, i) => ({ text: t, k: pop(local, b.lead + i * b.voice / b.terms.length, 220), i }));
  if (b.terms && b.termsBg) s.termsBg = b.termsBg; // e.g. a rival's colour for price tags
  if (b.check) s.check = { items: b.check, k: pop(local, b.lead - 300, 300), done: b.check.map((t, i) => local >= b.lead + (i + 0.6) * b.voice / b.check.length) };
  if (b.donut) { const k = clamp(local / b.dur, 0, 1); s.donut = { x: -380 + k * 2500, y: 820 - k * 620 - Math.sin(k * Math.PI) * 140, r: k * 400, sc: 0.8 + 0.5 * Math.sin(k * Math.PI) }; }
  if (b.scene === 'rays') s.rays = local / 90;
  if (b.title) { const k = clamp(local / 380, 0, 1); s.title = { text: b.title, scale: 3 - 2 * ease(k) + (k >= 1 ? 0.02 * Math.sin(local / 120) : 0) }; s.flash = local < 120 ? 0.9 * (1 - local / 120) : 0; }
  if (b.endcard) s.end = { text: b.endcard, k: ease(clamp(local / 500, 0, 1)), rot: local / 90 };
  if (b.credits) s.cred = { lines: b.credits, k: clamp(local / b.dur, 0, 1) };
  if (b.text) s.text = b.text.slice(0, Math.round(b.text.length * clamp((local - b.lead) / Math.max(400, b.voice), 0, 1)));
  if (b.smoke && s.vb) { // puffs out of the truck's chimney, sized in map units so they stay on the truck at any zoom
    const k = WIDTH / s.vb[2], x = (truckAt[0] - s.vb[0]) * k, y = (truckAt[1] - s.vb[1]) * k;
    s.smoke = [0, 1, 2, 3, 4].map((i) => { const t = ((local / 1000) * 0.8 + i * 0.2) % 1; return [x + (Math.sin(t * 5 + i * 1.7) * 6 + t * 14) * k, y - (6 + t * 60) * k, (12 + t * 22) * k, Math.min(1, t * 8) * (t > 0.75 ? (1 - t) * 4 : 1)]; });
  }
  if (TL.subtitles && b.line && local >= b.lead && local <= b.lead + b.voice + 300) s.sub = b.line; // burned in, for watching without sound
  return s;
}

/* ---------- drawing a frame in the page ---------- */
function pageSetup(data) {
  const $ = (id) => document.getElementById(id);
  const head = (who) => '<svg viewBox="36 24 128 128">' + data.P[who] + '</svg>';
  let gmKey = null, gmAnims = [], presWho = null;
  window.show = (s) => {
    ['day', 'night'].forEach((k) => { $(k).style.display = s.scene === k ? 'block' : 'none'; });
    if (s.vb) { $(s.scene).setAttribute('viewBox', s.vb.map((n) => n.toFixed(1)).join(' ')); window.Brueckwil.animate($(s.scene), s.mapT); }
    $('studio').style.display = s.scene === 'studio' ? 'block' : 'none';
    $('raysbg').style.display = s.rays !== undefined ? 'block' : 'none'; if (s.rays !== undefined) $('raysbg').firstElementChild.style.transform = 'rotate(' + s.rays.toFixed(2) + 'deg)';
    // a scene of the game: its own CSS animations, held at the frame's time
    $('gm').style.display = s.game ? 'block' : 'none';
    if (s.game) {
      if (gmKey !== s.game.key) { gmKey = s.game.key; $('gm').firstElementChild.innerHTML = data.scenes[gmKey]; gmAnims = $('gm').getAnimations({ subtree: true }); gmAnims.forEach((a) => a.pause()); }
      gmAnims.forEach((a) => { a.currentTime = s.game.t; });
      $('gm').firstElementChild.style.transform = 'scale(' + s.game.zoom.toFixed(4) + ')';
      $('gm').classList.toggle('frozen', s.game.frozen);
      $('gm').querySelectorAll('.fig').forEach((f) => { const tk = f.querySelector('.tk'); if (tk) tk.style.transform = f.dataset.who === s.game.who ? 'translateY(' + (-s.game.talk * 3).toFixed(2) + 'px) rotate(' + (s.game.talk * 2 - 1).toFixed(2) + 'deg)' : ''; });
    }
    $('img').style.display = s.image ? 'block' : 'none';
    if (s.image && $('img').dataset.src !== s.image) { $('img').dataset.src = s.image; $('img').querySelector('img').src = s.image; $('img').querySelector('.bg').style.backgroundImage = 'url(' + s.image + ')'; }
    // the presenter: Leo as the game draws him, big like a vlogger in front of his camera
    const pr = $('pres');
    pr.style.display = s.pres ? 'block' : 'none';
    if (s.pres) {
      if (presWho !== s.pres.who + s.pres.tie) { presWho = s.pres.who + s.pres.tie; pr.innerHTML = '<svg viewBox="0 0 200 240">' + data.pres[s.pres.who] + (s.pres.tie ? data.TIE : '') + '</svg>'; }
      const side = s.pres.side, big = side === 'center';
      pr.style.width = big ? '900px' : '640px'; pr.style.height = big ? '1080px' : '768px';
      pr.style.right = side === 'right' ? '70px' : 'auto'; pr.style.left = side === 'left' ? '70px' : (big ? '510px' : 'auto');
      pr.style.bottom = big ? '-170px' : '-60px';
      pr.style.transform = 'translateY(' + ((1 - s.pres.inK) * 800 - s.pres.talk * 10).toFixed(1) + 'px) rotate(' + (Math.sin(s.pres.t / 700) * 1.2 + s.pres.talk * 1.5).toFixed(2) + 'deg)';
      pr.querySelectorAll('.pe').forEach((e) => { const x = e.dataset.x, y = e.dataset.y; e.setAttribute('transform', s.pres.blink ? 'translate(' + x + ' ' + y + ') scale(1 0.12) translate(' + -x + ' ' + -y + ')' : ''); });
      pr.querySelectorAll('.pm').forEach((m) => m.setAttribute('transform', 'translate(100 122) scale(1 ' + (0.45 + 0.55 * s.pres.talk).toFixed(2) + ') translate(-100 -122)'));
      const tie = pr.querySelector('.tie'); if (tie) tie.setAttribute('transform', 'translate(' + (s.pres.tieFly * 260).toFixed(1) + ' ' + (-s.pres.tieFly * 420 + s.pres.tieFly * s.pres.tieFly * 120).toFixed(1) + ') rotate(' + (16 + s.pres.tieFly * 560).toFixed(1) + ' 100 170)');
    }
    $('lbt').style.height = $('lbb').style.height = s.letterbox + 'px';
    ['rec', 'c1', 'c2', 'c3', 'c4'].forEach((k) => { $(k).style.display = s.rec ? 'block' : 'none'; });
    if (s.rec) { const sec = 23 * 3600 + 41 * 60 + 7 + Math.floor(s.ms / 1000); $('rec').querySelector('span').textContent = [Math.floor(sec / 3600), Math.floor(sec / 60) % 60, sec % 60].map((n) => String(n).padStart(2, '0')).join(':'); $('rec').querySelector('i').style.opacity = Math.floor(s.ms / 500) % 2 ? 0.2 : 1; }
    const bub = $('bub'), bn = $('bubn');
    if (s.bubble && s.bubble.pop > 0) { if (bub.dataset.who !== s.bubble.who) { bub.dataset.who = s.bubble.who; bub.innerHTML = '<svg viewBox="36 24 128 128">' + s.bubble.svg + '</svg>'; bub.style.background = s.bubble.bg; bn.textContent = s.bubble.name; }
      bub.style.display = bn.style.display = 'block'; const k = s.bubble.pop; bub.style.transform = 'scale(' + (k < 1 ? k * 1.1 : 1 + s.bubble.talk * 0.035) + ') rotate(' + (-4 + s.bubble.talk * 3) + 'deg)'; bn.style.opacity = k; }
    else { bub.style.display = bn.style.display = 'none'; }
    $('stk').style.display = s.sticker ? 'block' : 'none';
    $('sub').style.display = s.sub ? 'block' : 'none'; if (s.sub) $('sub').firstElementChild.textContent = s.sub;
    if (s.sticker) { $('stk').querySelector('span').textContent = s.sticker.text; $('stk').style.transform = 'translateX(-50%) scale(' + (s.sticker.pop < 1 ? s.sticker.pop * 1.15 : 1) + ') rotate(-3deg)'; }
    $('stamp').style.display = s.stamp && s.stamp.k > 0 ? 'block' : 'none';
    if (s.stamp) { $('stamp').textContent = s.stamp.text; $('stamp').style.transform = 'rotate(-5deg) scale(' + (1.6 - 0.6 * s.stamp.k).toFixed(3) + ')'; $('stamp').style.top = (s.letterbox ? 176 : 70) + 'px'; }
    $('big').style.display = s.big ? 'flex' : 'none';
    if (s.big) { $('big').firstElementChild.textContent = s.big.text; $('big').firstElementChild.style.transform = 'scale(' + s.big.scale.toFixed(3) + ') rotate(-4deg)'; }
    $('card').style.display = s.card ? 'flex' : 'none';
    if (s.card) { const c = $('card').firstElementChild; c.style.background = s.card.bg; c.firstElementChild.textContent = s.card.text; c.style.transform = 'rotate(-3deg) scale(' + s.card.scale.toFixed(3) + ')'; }
    $('note').style.display = s.note && s.note.k > 0 ? 'block' : 'none';
    if (s.note) { $('note').textContent = s.note.text; $('note').style.transform = 'rotate(3deg) translateY(' + ((1 - s.note.k) * 400).toFixed(0) + 'px)'; }
    // the phone: a message on the lock screen, or the group chat
    const ph = $('phone'); ph.style.display = s.phone ? 'block' : 'none';
    if (s.phone) {
      ph.style.transform = 'translate(' + s.phone.shake.toFixed(1) + 'px,' + ((1 - s.phone.k) * 1000).toFixed(0) + 'px) rotate(' + (s.phone.mode === 'lock' ? -3 : 2) + 'deg)';
      const lock = ph.querySelector('.lock'), chat = ph.querySelector('.chat');
      lock.style.display = s.phone.mode === 'lock' ? 'block' : 'none'; chat.style.display = s.phone.mode === 'chat' ? 'block' : 'none';
      if (s.phone.mode === 'lock') {
        let n = lock.querySelector('.note'); if (!n) { n = document.createElement('div'); n.className = 'note'; n.innerHTML = (s.phone.who ? '<div class="av" style="background:' + data.FR[s.phone.who] + '">' + head(s.phone.who) + '</div>' : '') + '<div>' + (s.phone.from ? '<b>' + s.phone.from + '</b>' : '') + '<span>' + s.phone.text + '</span></div>'; lock.appendChild(n); }
        n.style.transform = 'scale(' + (0.6 + 0.4 * s.phone.note).toFixed(3) + ')'; n.style.opacity = s.phone.note;
      } else {
        const list = chat.querySelector('.list');
        const key = s.phone.items.join('') + s.phone.pick;
        if (list.dataset.key !== key) { list.dataset.key = key;
          list.innerHTML = s.phone.chat.map((m, i) => s.phone.items[i] === 0 ? '' : '<div class="msg' + (s.phone.items[i] === 1 ? ' typing' : '') + '"><div class="av" style="background:' + data.FR[m[0]] + '">' + head(m[0]) + '</div><p>' + (s.phone.items[i] === 1 ? '•••' : '<small>' + data.NAMES[m[0]] + '</small>' + m[1]) + '</p></div>').join('') +
            (s.phone.pick ? '<div class="pick" style="' + (s.phone.pick === 2 ? 'background:#7fd6b5;transform:scale(.97)' : '') + '">' + s.phone.pickText + '</div>' : ''); }
      }
    }
    // rain: streaks falling, one seeded pattern
    $('rain').style.display = s.rain ? 'block' : 'none';
    if (s.rain) { const t = s.rain.t / 1000; $('rain').querySelectorAll('i').forEach((r, i) => { const x0 = (i * 397) % 2040 - 60, y0 = (i * 911) % 1200; r.style.left = (x0 + ((y0 + t * 1500) % 1240) * 0.25).toFixed(0) + 'px'; r.style.top = (((y0 + t * 1500) % 1240) - 80).toFixed(0) + 'px'; }); }
    const terms = $('terms'); terms.style.display = s.terms ? 'block' : 'none';
    if (s.terms) { const key = s.terms.map((t) => t.text).join('|') + (s.termsBg || ''); if (terms.dataset.k !== key) { terms.dataset.k = key; terms.innerHTML = s.terms.map((t) => '<div class="term"' + (s.termsBg ? ' style="background:' + s.termsBg + ';color:#fff6e6"' : '') + '>' + t.text + '</div>').join(''); }
      s.terms.forEach((t, i) => { const e = terms.children[i], pos = [[110, 230, -4], [520, 420, 3], [140, 610, -2], [600, 790, 4]][i % 4]; e.style.left = pos[0] + 'px'; e.style.top = pos[1] + 'px'; e.style.opacity = t.k > 0 ? 1 : 0; e.style.transform = 'rotate(' + pos[2] + 'deg) scale(' + (t.k < 1 ? t.k * 1.15 : 1).toFixed(3) + ')'; }); }
    const ck = $('check'); ck.style.display = s.check && s.check.k > 0 ? 'block' : 'none';
    if (s.check) { ck.innerHTML = s.check.items.map((t, i) => '<div><i>' + (s.check.done[i] ? '✔' : '·') + '</i>' + t + '</div>').join(''); ck.style.transform = 'rotate(-2deg) scale(' + (0.7 + 0.3 * s.check.k).toFixed(3) + ')'; }
    $('donut').style.display = s.donut ? 'block' : 'none';
    if (s.donut) $('donut').style.transform = 'translate(' + s.donut.x.toFixed(0) + 'px,' + s.donut.y.toFixed(0) + 'px) rotate(' + s.donut.r.toFixed(1) + 'deg) scale(' + s.donut.sc.toFixed(3) + ')';
    $('ttl').style.display = s.title ? 'flex' : 'none';
    if (s.title) { $('ttl').querySelector('h1').textContent = s.title.text; $('ttl').querySelector('h1').style.transform = 'scale(' + s.title.scale + ') rotate(-3deg)'; }
    $('end').style.display = s.end ? 'flex' : 'none';
    if (s.end) { $('end').querySelector('p').textContent = s.end.text; $('end').querySelector('.logo').style.transform = 'scale(' + s.end.k.toFixed(3) + ') rotate(' + ((1 - s.end.k) * -200).toFixed(1) + 'deg)'; $('end').querySelector('.rays').style.transform = 'rotate(' + s.end.rot.toFixed(2) + 'deg)'; }
    $('cred').style.display = s.cred ? 'block' : 'none';
    if (s.cred) { const roll = $('cred').firstElementChild; if (!roll.dataset.on) { roll.dataset.on = 1; roll.innerHTML = s.cred.lines.map((l, i) => { const x = l.split('\n'); return i === 0 ? '<h3>' + x[0] + '</h3>' : '<p>' + x[0] + (x.length > 1 ? '<small>' + x.slice(1).join('<br>') + '</small>' : '') + '</p>'; }).join(''); }
      const h = roll.offsetHeight; roll.style.top = (1080 - s.cred.k * (h + 1080 * 0.55)).toFixed(0) + 'px'; }
    $('txt').style.display = s.scene === 'black' ? 'flex' : 'none'; $('txt').querySelector('span').textContent = s.text || '';
    $('flash').style.opacity = s.flash || 0;
    for (let i = 0; i < 5; i++) { const p = $('p' + i), d = s.smoke && s.smoke[i]; p.style.opacity = d ? d[3] : 0; if (d) { p.style.left = (d[0] - d[2] / 2) + 'px'; p.style.top = (d[1] - d[2] / 2) + 'px'; p.style.width = p.style.height = d[2] + 'px'; } }
  };
}

(async () => {
  const browser = await chromium.launch();
  const { scenes, css: gameCss } = await gameScenes(browser, needed);
  const page = await browser.newPage({ viewport: { width: WIDTH, height: HEIGHT }, deviceScaleFactor: 1 });
  const errors = []; page.on('pageerror', (e) => errors.push(e.message));
  const tmp = path.resolve(path.dirname(outFile), 'film.html');
  fs.writeFileSync(tmp, html(gameCss));
  await page.goto('file://' + tmp);
  await page.evaluate(() => Promise.all(['400 40px "Luckiest Guy"', '900 40px Nunito'].map((f) => document.fonts.load(f))));
  const pres = {}; Object.keys(P).forEach((k) => { pres[k] = presenterSvg(k); });
  await page.evaluate(`(${pageSetup.toString()})(${JSON.stringify({ P, pres, TIE, scenes, FR, NAMES })})`);
  const shoot = async (ms, file, jpeg) => { await page.evaluate((s) => window.show(s), frameState(ms)); await page.screenshot(jpeg ? { path: file, type: 'jpeg', quality: 90 } : { path: file }); };
  if (process.env.STILLS) {
    for (const ms of process.env.STILLS.split(',').map(Number)) await shoot(ms, path.join(path.dirname(outFile), 'still-' + ms + '.png'));
    await browser.close(); fs.unlinkSync(tmp);
    if (errors.length) { console.error('page errors:', errors); process.exit(1); }
    return console.log('stills', process.env.STILLS);
  }
  const frames = fs.mkdtempSync(path.join(path.dirname(outFile), 'frames-'));
  const total = Math.round(TL.total / 1000 * FPS);
  for (let f = 0; f < total; f++) {
    await shoot(f * 1000 / FPS, path.join(frames, String(f).padStart(5, '0') + '.jpg'), true);
    if (f % 600 === 0) console.log('frame', f, '/', total);
  }
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', String(FPS), '-i', path.join(frames, '%05d.jpg'),
    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-preset', 'medium', '-movflags', '+faststart', outFile]);
  fs.rmSync(frames, { recursive: true, force: true });
  fs.unlinkSync(tmp);
  await browser.close();
  if (errors.length) { console.error('page errors:', errors); process.exit(1); }
  console.log('pictures', (TL.total / 1000).toFixed(1) + ' s,', total, 'frames');
})();
