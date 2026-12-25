// One crossing alone as a map, for pictures and tests:  node tools/plan/one.js '{"kind":"park","n":4,"low":0,"high":0,"up":true,"sides":[[2,1]]}' > plan.json
// Every door leads to a short empty floor of its own. The crossing begins at column 40.
const { crossing, STOREY, WIDE } = require('./crossing.js');
const a = JSON.parse(process.argv[2]), r = crossing(a), X = 40, Y = 6, L = 26;
const stub = (side, row, spawn) => ({ place: '', folded: true, cam_top: -6, cam_bottom: 8, ground: 5, spots: [], ...(spawn ? { spawn: [side ? 6 : L - 6, 5] } : {}),
  doors: [[1 - side, 5]], grid: [...Array(5).fill('.'.repeat(L)), '#'.repeat(L)] });
const rooms = [], links = [], crossings = { A: r };
const first = r.doors.findIndex(d => d[2] === 'in');
[first, ...r.doors.keys()].filter((d, i) => i === 0 || d !== first).forEach((d, i) => {
  const [side, row, what] = r.doors[d];
  crossings['stub' + i] = stub(side, row, i === 0);
  rooms.push({ cross: 'stub' + i, x: side ? X + WIDE : X - L, y: Y + row - 5, role: 'road', step: i });
});
rooms.push({ cross: 'A', x: X, y: Y, role: 'cross', step: 0.5 });
[first, ...r.doors.keys()].filter((d, i) => i === 0 || d !== first).forEach((d, i) => {
  const [side, , what] = r.doors[d];
  links.push([rooms.length - 1, d, i, 0, what === 'side' ? 'side' : 'road', (what === 'in') === (side === 1) ? -1 : 1]);
});
process.stdout.write(JSON.stringify({ id: 0, wide: X + WIDE + L, high: Y + r.grid.length, crossings, rooms, links }));
