// node nolift.js : the same room with single lifts taken away, both ways round: which lift does the way need, and which is only a second way?
const W = require('./tools/ways.js'), fs = require('fs'), d0 = JSON.parse(fs.readFileSync('game/rooms/harbourb_01.json'));
const other = { '>': '<', '<': '>', ')': '(', '(': ')' };
for (const turned of [0, 1]) for (const keep of [[0, 1], [1], [0], []]) {
  const d = JSON.parse(JSON.stringify(d0)); let l = keep.map(i => d.lifts[i]); const w = d.grid[0].length;
  if (turned) { d.grid = d.grid.map(r => [...r].reverse().map(c => other[c] || c).join('')); [d.left, d.right] = [d.right, d.left]; l = l.map(([a, b, t, f]) => [w - b, w - a, t, f]); }
  const s = W.slanted(d.grid), wall = (foot, xs) => xs.forEach(x => { for (let y = 0; y < s.h; y++) s.cells[y][x] = y >= foot - 4 && y < foot ? 0 : 1; });
  wall(d.left, [0, 1]); wall(d.right, [s.w - 1, s.w - 2]);
  const r = { ...s, name: 'x', left: d.left, right: d.right, tall: true, lifts: l }, { seen } = W.explore(r, [[2, d.left]], W.riding(r));
  console.log(turned ? 'turned' : 'normal', 'lifts kept:', keep.map(i => 'AB'[i]).join('') || 'none', '->', [...seen.values()].some(([x, y]) => x >= r.w - 2 && y === d.right) ? 'door reached' : 'door NOT reached', seen.size);
}
