// A crossing between places: a shaft 22 cells wide with places to its left and right at different heights. It is built of storeys, six cells
// each, that the game stacks as they are needed (docs/district.md says what each piece looks like).
//   park   a parking tower: cars left and right, and a platform in the middle that takes her up. As look 'fest' it is a store for festival floats
//   tank   a block of flats whose water tank has fallen through every floor: one leap takes her down
const STOREY = 6, WIDE = 22, UP = 11, DOWN = 6, WALL = 2, DOOR = 4;
const BAY = [[2, 7], [14, 19]], SHAFT = [8, 13], PORT = 5;          // PORT: how far from the wall the middle of the teleporter is

/** kind; n: how many storeys lie between its lower and its upper road door; low, high: on which side these are, 0 left, 1 right;
 *  up: the road goes up; sides: ways beside the road, [storey, side]; look: whose pieces it is drawn with. Returns a room as the game reads it. */
function crossing({ kind, n, low, high, up, sides = [], look = kind }) {
  const top = n * STOREY + UP, h = top + DOWN, g = Array.from({ length: h }, () => Array(WIDE).fill('.'));
  const row = z => top - z;                                              // the row whose top lies at the height z
  const fill = (x0, x1, z0, z1, c = '#') => { for (let z = z0; z < z1; z++) for (let x = x0; x <= x1; x++) if (row(z + 1) >= 0) g[row(z + 1)][x] = c; };
  const mirror = side => (x0, x1, z0, z1, c) => side ? fill(WIDE - 1 - x1, WIDE - 1 - x0, z0, z1, c) : fill(x0, x1, z0, z1, c);     // written for the left
  const opens = (k, side) => (k === 0 && side === low) || (k === n && side === high) || sides.some(s => s[0] === k && s[1] === side);
  // in a block of flats the furniture stands on the left (0) and on the right (1) by turns, and never before a door that leads aside: there is the teleporter
  const aside = sides.find(s => s[0] > 0 && s[0] < n), left = aside && (aside[0] + low) % 2 === aside[1] ? 1 - low : low, stands = k => (k + left) % 2;
  fill(0, WIDE - 1, -DOWN, 0);
  for (const x0 of [0, WIDE - WALL]) fill(x0, x0 + WALL - 1, 0, top);
  const pieces = [], doors = [], pre = look + '_';
  const put = (name, k, turned) => pieces.push([pre + name + (turned ? '_flip' : ''), row(k * STOREY)]);
  if (kind === 'park') {
    for (let k = 0; k < n; k++) for (const s of [0, 1]) {
      const z = k * STOREY;
      if (opens(k, s)) fill(...BAY[s], z + STOREY - 1, z + STOREY); else fill(...BAY[s], z, z + STOREY);
    }
    mirror(high)(...BAY[1], n * STOREY, n * STOREY + 3);                 // a last car stands on the rack opposite the upper door
    put('foot', 0, low === 1);
    for (let k = 1; k < n; k++) {
      const s = [0, 1].filter(q => opens(k, q));
      if (s.length === 2) put('both', k, false); else if (s.length === 1) put('side', k, s[0] === 1); else put('abc'[(k - 1) % 3], k, k % 2 === 0);
    }
    put('top', n, high === 1);
  } else {
    for (let k = 0; k < n; k++) for (const s of [0, 1]) fill(...BAY[s], k * STOREY + STOREY - 1, k * STOREY + STOREY);
    mirror(1 - low)(2, 10, 0, 3);                                        // the tank lies on the side that leads nowhere, and reaches into the shaft
    mirror(1 - low)(2, 7, 3, STOREY - 1);                                // between it and the floor over it lies rubble: that would be a hole too low for her
    for (let k = 1; k < n; k++) {                                        // furniture at the edge, on every other side: steps for the way back up. In the kitchen (a) there is room before it, for whoever climbs up from the tank
      const x = k % 4 === 1 ? 5 : 6;
      mirror(stands(k))(x, x + 1, k * STOREY, k * STOREY + 2);
    }
    put('foot', 0, low === 0);
    for (let k = 1; k < n; k++) put('abcd'[(k - 1) % 4], k, stands(k) === 1);
    put('top', n, high === 1);
  }
  for (let k = 0; k <= n; k++) for (const s of [0, 1]) if (opens(k, s)) {
    fill(...(s ? [WIDE - WALL, WIDE - 1] : [0, WALL - 1]), k * STOREY, k * STOREY + DOOR, '.');
    const road = (k === 0 && s === low) || (k === n && s === high);
    doors.push([s, row(k * STOREY), road ? (k === (up ? n : 0) ? 'on' : 'in') : 'side']);
  }
  // the platform stops at every gallery on its way. [from column, to column, upper row, lower row, rows between them]
  const lifts = kind === 'park' ? [[SHAFT[0], SHAFT[1] + 1, row(n * STOREY), row(0), ...sides.filter(s => s[0] > 0 && s[0] < n).map(s => row(s[0] * STOREY))]] : [];
  if (lifts.length) pieces.push([pre + 'lift', row(0), 0, 0]);           // [name, row, column, the lift it goes with]
  // between the lower and the upper door a lit sign tells whoever comes back from a side way where the road goes on (park_on.py)
  for (const [k] of sides) if (k > 0 && k < n) put('on', k, low === 1);
  // the teleporter: before the first door that leads aside, on the same floor. [column, row]
  const port = sides.length ? [sides[0][1] ? WIDE - PORT : PORT, row(sides[0][0] * STOREY)] : undefined;
  // it rains into the shaft and onto the top floor: [from column, to column, row, from how deep, to how deep]
  const roofs = [[0, SHAFT[0], row(n * STOREY), -8, 12], [SHAFT[1] + 1, WIDE, row(n * STOREY), -8, 12]];
  // whoever comes to the edge of a deep hole sees more of what lies below: [from column, to column, row, so many rows]. Only right at the edge:
  // before that the picture shows the whole floor, with the door on the other side and the sign over it
  const near = high ? [SHAFT[0], SHAFT[1] + 3] : [SHAFT[0] - 2, SHAFT[1] + 1];
  const peek = kind === 'tank' ? [[...near, row(n * STOREY), 4]] : [];
  return { name: kind, crossing: true, folded: true, kind, up, storeys: n, ground: top, doors, lifts, pieces, port, roofs, peek, cam_top: 0, cam_bottom: top + 4, spots: [], grid: g.map(r => r.join('')) };
}

module.exports = { crossing, STOREY, WIDE, UP, DOWN };
if (require.main === module) {
  const a = JSON.parse(process.argv[2] || '{"kind":"park","n":4,"low":0,"high":0,"up":true,"sides":[[2,1]]}'), r = crossing(a);
  r.grid.forEach((q, y) => console.log(String(r.ground - y).padStart(4), q, r.doors.filter(d => d[1] === y + 1).map(d => (d[0] ? 'right ' : 'left ') + d[2]).join(', ')));
  console.log(r.pieces.map(p => p.join('@')).join('  '), JSON.stringify(r.lifts));
}
