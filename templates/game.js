// What the post and video renderers take from the game itself, so there is no second copy here:
// the clique's portraits (PORTRAIT in modules/donut-clique/app.html) and the fonts (assets/fonts).
// The game is the private repository sjs-donut-factory, checked out next to this one, or wherever GAME_DIR points.
const fs = require('fs');
const path = require('path');

const candidates = [process.env.GAME_DIR, path.resolve(__dirname, '..', '..', 'sjs-donut-factory')];
const dir = candidates.find((d) => d && fs.existsSync(path.join(d, 'modules', 'donut-clique', 'app.html')));
if (!dir) throw new Error('sjs-donut-factory not found: check it out next to donut-clique-social or set GAME_DIR');

function portraits() {
  const app = fs.readFileSync(path.join(dir, 'modules', 'donut-clique', 'app.html'), 'utf8');
  const m = app.match(/var PORTRAIT = (\{.*?\});\n/);
  if (!m) throw new Error('PORTRAIT not found in app.html');
  return JSON.parse(m[1]);
}

// the @font-face rules for the game's assets/fonts; the renderers add them to pop.html
function fontsCss() {
  const f = (name) => 'file://' + path.join(dir, 'assets', 'fonts', name + '.woff2');
  return '@font-face{font-family:"Luckiest Guy";src:url(' + f('luckiest-guy-latin-400-normal') + ') format("woff2")}' +
    [700, 800, 900].map((w) => '@font-face{font-family:Nunito;font-weight:' + w + ';src:url(' + f('nunito-latin-' + w + '-normal') + ') format("woff2")}').join('');
}

module.exports = { dir, portraits, fontsCss };
