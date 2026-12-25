// Where do ALL jumps from a spot end, not only the good ones? Every take-off, every moment of the second jump, key held or let go. node sweep.js
const fs = require('fs'), W = require('./tools/ways.js'), UP = 25, o = { '>': '<', '<': '>', ')': '(', '(': ')' };
function room(flip) { const d = JSON.parse(fs.readFileSync(__dirname + '/game/rooms/oldtown_01.json')); if (flip) { d.grid = d.grid.map(r => [...r].reverse().map(c => o[c] || c).join('')); [d.left, d.right] = [d.right, d.left]; }
  const s = W.slanted(d.grid), wall = (foot, xs) => xs.forEach(x => { for (let y = 0; y < s.h; y++) s.cells[y][x] = y >= foot - 4 && y < foot ? 0 : 1; }); wall(d.left, [0, 1]); wall(d.right, [s.w - 1, s.w - 2]); return { ...s, tall: true, lifts: [], wide: d.grid[0].length }; }
// flip, name, from x (plan), height, way (plan), take-off between a and b (plan), groups [name, x0, x1, height0, height1]
function sweep(flip, name, x, h, way, a, b, groups) {
  const r = room(flip), P = v => flip ? r.wide - v : v, dir = flip ? -way : way, n = {}; let all = 0;
  for (const kind of ['one', 'two']) for (let e = 0; e <= 12; e++) for (let jj = 6; jj <= (kind === 'two' ? 44 : 6); jj += 2) for (const stop of [999, 12, 24]) {
    const q = new W.Hero(r, P(x), UP - h), off = P(a) + (P(b) - P(a)) * e / 12; q.dir = dir; let j = 0, t0 = 0, x1 = 0, h1 = 0;
    for (let t = 0; t < 600; t++) { const J = !j && q.grounded && (q.x - off) * dir >= 0, JJ = kind === 'two' && j === 1 && t === t0 + jj; if (J) { j = 1; t0 = t; } if (JJ) j = 2; q.tick(j && t > t0 + stop ? 0 : dir, J || JJ, j > 0, false); if (j && t > t0 + 3 && q.grounded && !q.pull) break; }
    x1 = P(q.x); h1 = UP - q.y; const g = groups.find(([, u, v, lo, hi]) => x1 >= u && x1 < v && h1 >= lo && h1 <= hi) || ['somewhere else: x ' + x1.toFixed(0) + ' height ' + h1.toFixed(0)];
    const k = kind + (stop < 99 ? ', key let go' : ', key held'); n[k] = n[k] || {}; n[k][g[0]] = (n[k][g[0]] || 0) + 1;
  }
  console.log((flip ? 'TURNED ' : 'NORMAL ') + name); for (const k in n) { const s = Object.values(n[k]).reduce((u, v) => u + v); console.log('   ' + k.padEnd(18) + Object.entries(n[k]).sort((u, v) => v[1] - u[1]).map(([g, v]) => `${g} ${(100 * v / s).toFixed(0)} %`).join('; ')); }
}
sweep(0, 'off the broken bridge', 52, 15, 1, 56.5, 59.2, [['ON THE ARM', 62, 85, 17, 19], ['canal', 57, 76, -6, -4.9], ['slipway', 76, 80, -5, -3], ['quay', 80, 91, -3.1, -2.9], ['stays on the bridge', 40, 60, 14, 16]]);
sweep(0, 'from the chimney up to the left', 28.6, 12, -1, 28.4, 27.3, [['BACK ON THE STREET', 0, 26, -1, 1], ['on the buffer stop', 21, 22, 16, 18], ['by the cat', 21, 27.5, 14, 16], ['chimney or attic again', 26, 33, 8, 13]]);
sweep(0, 'from the attic up through the hole, to the right', 27.6, 12, 1, 27.8, 29, [['track', 30.6, 45, 14, 17], ['chimney, attic, tin roof', 26, 38, 7, 13]]);
sweep(0, 'by the cat, back over the hole', 23, 15, 1, 24.5, 27.2, [['track', 30.6, 45, 14, 17], ['chimney, attic, tin roof', 26, 38, 7, 13], ['by the cat', 21, 27.5, 14, 16]]);
sweep(0, 'up the freight: from the crates to the container', 49.4, 2, 1, 49.8, 51.6, [['container', 52, 55, 3.9, 4.1], ['gangway', 45, 52, 4, 7.1], ['crates', 48, 52, 1.9, 2.1], ['yard', 44, 49, -1, 1]]);
sweep(0, 'up the freight: yard to the crates', 47.4, 0, 1, 47.6, 48.6, [['container', 52, 55, 3.9, 4.1], ['gangway', 45, 52, 4, 7.1], ['crates', 48, 52, 1.9, 2.1], ['yard', 44, 49, -1, 1]]);
sweep(1, 'from the arm over the broken bridge', 78, 18, -1, 70.5, 67.8, [['bridge', 40, 60, 14, 16.1], ['canal', 57, 76, -6, -4.5], ['arm', 67, 82, 17, 19]]);
sweep(1, 'over the hole towards the cat', 37, 15, -1, 33.5, 30.8, [['on the buffer stop', 21, 22, 16, 18], ['by the cat', 21, 27.5, 14, 16], ['chimney, attic, tin roof', 26, 38, 7, 13], ['STREET', 0, 26, -1, 1], ['track', 30, 42, 14, 16]]);
sweep(1, 'the long leap', 21.6, 17, -1, 21.5, 20.9, [['street right of the gap', 14, 22, -1, 1], ['street before the shutter', 6.5, 14, -1, 1], ['street before the noodle stand', 2.3, 6.5, -1, 1], ['in the door', 0, 2.3, -1, 1]]);
