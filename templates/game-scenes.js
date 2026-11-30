// The game's scene pictures, drawn by the game itself (sjs-donut-factory/modules/donut-clique/app.html), with the
// friends in them and without the player's own figure. Nothing is copied: the game is loaded in a browser page, its
// sceneHtml() is called, and the figures marked data-who="me" are taken out. Also returns the game's CSS for the
// scenes (the rules of .scene and .sc-*, the variables and every @keyframes), so the pictures move as in the game.
//   const { scenes, css } = await gameScenes(browser, ['market', 'garage', 'k1'])   (films: with the friends)
//   const { scenes } = await gameScenes(browser, null, { figures: false })        (posts: every scene, no figures)
const fs = require('fs');
const path = require('path');
const game = require(path.join(__dirname, 'game.js'));

function sceneCss(app) {
  const css = app.slice(app.indexOf('<style>') + 7, app.indexOf('</style>')), keep = [];
  for (let i = 0; i < css.length;) {
    const open = css.indexOf('{', i); if (open < 0) break;
    const pre = css.slice(i, open).trim(); let depth = 1, j = open + 1;
    while (j < css.length && depth) { if (css[j] === '{') depth++; else if (css[j] === '}') depth--; j++; }
    if (pre.startsWith('@keyframes') || (!pre.startsWith('@') && /\.scene|\.sc-|:root/.test(pre))) keep.push(css.slice(i, j).trim());
    i = j;
  }
  return keep.join('\n');
}

async function gameScenes(browser, keys, opts = {}) { // opts.figures: false leaves out the friends too (posts draw their own)
  const file = path.join(game.dir, 'modules', 'donut-clique', 'app.html'), app = fs.readFileSync(file, 'utf8');
  const hook = '\tfunction sceneHtml( key ) {';
  if (app.split(hook).length !== 2) throw new Error('sceneHtml() not found in app.html');
  const tmp = path.join(require('os').tmpdir(), 'film-scenes-' + process.pid + '.html'); // outside the game's folder
  const page0 = app.replace(hook, '\twindow.__sceneHtml = function ( k ) { return sceneHtml( k ); }; window.__sceneKeys = function () { return Object.keys( SCENE ); };\n' + hook)
    .replace('<head>', '<head><base href="file://' + path.dirname(file) + '/">')
    .replace('<script>', '<script src="engine.js"></script><script src="market.js"></script><script>'); // the rules, as WordPress loads them
  fs.writeFileSync(tmp, page0);
  const page = await browser.newPage(), errors = [];
  page.on('pageerror', (e) => errors.push(e.message));
  try {
    await page.goto('file://' + tmp);
    await page.waitForFunction(() => typeof window.__sceneHtml === 'function', null, { timeout: 15000 }).catch(() => { throw new Error('game did not start: ' + errors.join('; ')); });
    const scenes = await page.evaluate(([list, figures]) => {
      const out = {};
      (list || window.__sceneKeys()).forEach((k) => {
        const box = document.createElement('div'); box.innerHTML = window.__sceneHtml(k);
        box.querySelectorAll(figures === false ? '[data-who]' : '[data-who="me"]').forEach((g) => { // the player's figure and the group that places it
          let n = g; while (n.parentNode && n.parentNode.tagName && n.parentNode.tagName.toLowerCase() === 'g' && n.parentNode.childElementCount === 1) n = n.parentNode;
          (n.closest('svg[overflow]') || n).remove();
        });
        out[k] = box.innerHTML;
      });
      return out;
    }, [keys, opts.figures]);
    return { scenes, css: sceneCss(app) };
  } finally { await page.close(); fs.unlinkSync(tmp); }
}
module.exports = { gameScenes };
