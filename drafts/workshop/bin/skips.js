const fs = require('fs'), path = require('path'); const [root, name, ...spots] = process.argv.slice(2);
const W = require(path.join(root, 'tools/ways.js')), d = JSON.parse(fs.readFileSync(path.join(root, 'game/rooms', name.replace('~', '') + '_01.json')));
const other = { '>': '<', '<': '>', ')': '(', '(': ')' }, wide = d.grid[0].length;
if (name.endsWith('~')) { d.grid = d.grid.map(r => [...r].reverse().map(c => other[c] || c).join('')); [d.left, d.right] = [d.right, d.left]; d.lifts = (d.lifts || []).map(([a, b, t, f]) => [wide - b, wide - a, t, f]); }
function room(x, y0, y1) {
  const grid = d.grid.map(r => [...r]); for (let y = y0; y <= y1; y++) if (x >= 0 && grid[y]) grid[y][x] = '#';
  const s = W.slanted(grid.map(r => r.join(''))), wall = (foot, xs) => xs.forEach(x => { for (let y = 0; y < s.h; y++) s.cells[y][x] = y >= foot - 4 && y < foot ? 0 : 1; });
  wall(d.left, [0, 1]); wall(d.right, [s.w - 1, s.w - 2]);
  return { ...s, name, left: d.left, right: d.right, tall: !!d.folded, lifts: d.lifts || [] };
}
const reach = r => { const more = W.riding ? W.riding(r) : undefined, { seen } = W.explore(r, [[2, d.left]], more); return [[...seen.values()].some(([x, y]) => x >= r.w - 2 && y === d.right), seen.size]; };
let [ok, n] = reach(room(-1, 0, 0)); console.log(`${name}: without a wall the door is ${ok ? 'reached' : 'NOT REACHED'} (${n} places)`);
for (const s of spots) { const [x, a, b] = s.split(',').map(Number); [ok, n] = reach(room(x, a, b)); console.log(`wall at x ${x}, rows ${a} to ${b}: door ${ok ? 'still reached: there is a way past this spot' : 'not reached, so everybody comes past here'} (${n} places)`); }
