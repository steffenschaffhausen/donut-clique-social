// The official map of Brückwil for the posts, drawn from sjs-donut-factory/world/brueckwil (the one source; no copy
// here). Clean: no labels, no title, no figures, so a post adds its own text and the clique.
//   const map = require('./world.js').map()   -> { svg, shots: { <shot>: [x, y, w, h] } }
const fs = require('fs');
const path = require('path');
const { dir } = require('./game.js');

function map(opts = {}) {
  const here = path.join(dir, 'world', 'brueckwil');
  const B = require(path.join(here, 'brueckwil.js'));
  const data = JSON.parse(fs.readFileSync(path.join(here, 'brueckwil.json'), 'utf8'));
  const svg = B.render(data, { night: !!opts.night, labels: false, title: false, figures: false });
  const shots = {};
  Object.keys(data.cameras.shots).forEach((k) => { shots[k] = B.viewBox(data, k); });
  return { svg, shots };
}

module.exports = { map };
