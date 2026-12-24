// where she comes down from every edge of the way, with her real movement. node leaps.js   (x of the turned room from its own left)
const fs = require('fs'), W = require('./tools/ways.js'), UP = 25;
const o = { '>': '<', '<': '>', ')': '(', '(': ')' };
function room(flip) { const d = JSON.parse(fs.readFileSync(__dirname + '/game/rooms/oldtowna_01.json')); if (flip) { d.grid = d.grid.map(r => [...r].reverse().map(c => o[c] || c).join('')); [d.left, d.right] = [d.right, d.left]; }
  const s = W.slanted(d.grid), wall = (foot, xs) => xs.forEach(x => { for (let y = 0; y < s.h; y++) s.cells[y][x] = y >= foot - 4 && y < foot ? 0 : 1; }); wall(d.left, [0, 1]); wall(d.right, [s.w - 1, s.w - 2]); return { ...s, tall: true, lifts: [], wide: d.grid[0].length }; }
const KEYS = {
  'runs off, key held': () => ({}),
  'runs off, lets go at the edge': () => ({ stop: 0 }),
  'runs off, lets go 0.25 s later': () => ({ stop: 15 }),
  'one held jump': () => ({ j: true }),
  'two jumps': () => ({ j: true, jj: 20 }),
};
function go(flip, name, x, h, dir, edge) {
  const r = room(flip); if (flip) { x = r.wide - x; edge = r.wide - edge; dir = -dir; }
  console.log(`${flip ? 'TURNED' : 'NORMAL'} ${name}, edge at x ${edge}${flip ? ` (x ${r.wide - edge} in the plan)` : ''}, height ${h}`);
  for (const [k, f] of Object.entries(KEYS)) {
    const how = f(), q = new W.Hero(r, x, UP - h); q.dir = dir; let off = -1, j = 0, t0 = 0, t = 0;
    for (; t < 500; t++) {
      const past = (q.x - edge) * dir, stop = how.stop !== undefined && off >= 0 && t >= off + how.stop, J = how.j && !j && q.grounded && past > -0.5, JJ = how.jj && j === 1 && t === t0 + how.jj;
      if (J) { j = 1; t0 = t; } if (JJ) j = 2;
      q.tick(stop ? 0 : dir, J || JJ, j > 0, false); if (off < 0 && !q.grounded && past > -0.8) off = t; if (off >= 0 && t > off + 3 && q.grounded && !q.pull) break;
    }
    console.log(`   ${k.padEnd(32)} comes down at x ${(flip ? r.wide - q.x : q.x).toFixed(1).padStart(5)} of the plan, height ${(UP - q.y).toFixed(1).padStart(5)}, after ${((t - off) / 60).toFixed(2)} s`);
  }
}
const G = JSON.parse(fs.readFileSync(__dirname + '/leaps.json')); for (const a of G) go(...a);
