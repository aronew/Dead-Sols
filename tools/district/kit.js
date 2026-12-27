'use strict';
// The drawing kit for tall rooms. A tall room has three heights: below, the street, the roofs. On each side it has a door at each of them,
// always in the same rows, so any room fits next to any other, also the other way round. What lies between the doors is drawn by hand.
//
// A room is a file such as market/flats.js:  module.exports = { wide: 64, versions: [{ up: 1 }, {}], draw(s, v) { ... } }
// s is a Sheet (below), v is one of the versions: what is open and what is shut this time.
// Columns count from 0 at the left, rows from 0 at the top. A floor "in row 34" is something whose top is 34 cells down: she stands on it.
const HIGH = 54, ROOFS = 15, STREET = 34, BELOW = 47;
const DOORS = [BELOW, STREET, ROOFS];            // the rows of the floors in the doors. Height 0 is below, 1 the street, 2 the roofs
const WALL = 2, DOOR = 4, APRON = 6;             // the wall on a joint is WALL cells thick on each side; APRON cells stay level behind it
const KINDS = ['riot', 'press', 'archer', 'wire', 'tech', 'drone', 'orb', 'spare', 'runner', 'bailiff', 'thug', 'after', 'cantor', 'ronin', 'duelist', 'rack', 'marshal', 'clerk', 'porter', 'widow', 'ferryman', 'keeper'];
const AIR = ['drone', 'orb', 'cantor'];                    // those who fly

class Sheet {
  constructor(name, wide) {
    Object.assign(this, { name, w: wide, h: HIGH, lifts: [], spots: [], chests: [], water: [], colour: '' });
    this.g = Array.from({ length: HIGH }, () => Array(wide).fill('.'));
    this.z = Array.from({ length: HIGH }, () => Array(wide).fill('o'));
  }

  // ------------------------------------------------------------ the simplest strokes. All corners are included
  _in(x, y, what) { if (!Number.isInteger(x) || !Number.isInteger(y) || x < 0 || x >= this.w || y < 0 || y >= HIGH) throw Error(`${this.name}: ${what} at ${x},${y} is off the sheet (${this.w} x ${HIGH})`); }
  _box(x0, y0, x1, y1, what) { this._in(x0, y0, what); this._in(x1, y1, what); if (x1 < x0 || y1 < y0) throw Error(`${this.name}: ${what} ${x0},${y0} to ${x1},${y1} runs backwards`); }
  put(x0, y0, x1, y1, c) { this._box(x0, y0, x1, y1, `"${c}"`); for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) this.g[y][x] = c; return this; }
  solid(x0, y0, x1, y1) { return this.put(x0, y0, x1, y1, '#'); }
  air(x0, y0, x1, y1) { return this.put(x0, y0, x1, y1, '.'); }
  /** Boards: she jumps up through them, drops through them with down and jump, and her slam breaks them. Solid cells stay solid. */
  boards(x0, x1, y) { this._box(x0, y, x1, y, 'boards'); for (let x = x0; x <= x1; x++) if (this.g[y][x] === '.') this.g[y][x] = '='; return this; }
  /** Everything from this row down is solid, from edge to edge. */
  earth(y) { return this.solid(0, y, this.w - 1, HIGH - 1); }

  // ------------------------------------------------------------ what is where. 'o' under the open sky, 'f' outside as well, but a house front stands
  //                                                              behind it instead of the sky, 'i' inside a house, 'b' below ground. Rain falls in o and f
  zone(x0, y0, x1, y1, c) { this._box(x0, y0, x1, y1, 'a zone'); for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) this.z[y][x] = c; return this; }
  outside(x0, y0, x1, y1) { return this.zone(x0, y0, x1, y1, 'o'); }
  front(x0, y0, x1, y1) { return this.zone(x0, y0, x1, y1, 'f'); }
  inside(x0, y0, x1, y1) { return this.zone(x0, y0, x1, y1, 'i'); }
  below(x0, y0, x1, y1) { return this.zone(x0, y0, x1, y1, 'b'); }

  // ------------------------------------------------------------ ground, stairs
  /** A floor that goes up and down. points: [[column, row], ...] from left to right; the floor ends just before the last column.
   *  Between two points in one row it is level. Between two rows it is a stair or a slope: 2 columns for each row are a stair, 4 a gentle slope.
   *  thick: how many solid cells it has under it. clear: how many rows over it are cleared first, for a passage dug into the ground. */
  ground(points, { thick = 3, clear = 0 } = {}) {
    for (let i = 1; i < points.length; i++) {
      const [x0, y0] = points[i - 1], [x1, y1] = points[i], n = Math.abs(y1 - y0), run = n ? (x1 - x0) / n : 0, deep = y => Math.min(HIGH - 1, y);
      if (x1 <= x0) throw Error(`${this.name}: ground runs backwards from ${x0},${y0} to ${x1},${y1}`);
      if (!n) { if (clear) this.air(x0, y0 - clear, x1 - 1, y0 - 1); this.solid(x0, y0, x1 - 1, deep(y0 + thick - 1)); continue; }
      if (!Number.isInteger(run) || run < 2) throw Error(`${this.name}: ground from ${x0},${y0} to ${x1},${y1}: ${n} rows need ${2 * n}, ${3 * n} or ${4 * n} ... columns, not ${x1 - x0}`);
      for (let k = 0; k < n; k++) {
        const a = x0 + k * run, b = a + run - 1, row = y1 < y0 ? y0 - 1 - k : y0 + k;
        if (clear) this.air(a, row + 1 - clear, b, row);
        this.put(a, row, b, row, y1 < y0 ? '>' : '<'); this.solid(a, row + 1, b, deep(row + thick));
      }
    }
    return this;
  }
  /** A flight of stairs made of boards, with nothing under it: from the floor in row y, whose foot is at column x, n rows up.
   *  way 1 goes up to the right, -1 up to the left. run: columns for each row. She can drop through it, and walk under its high end.
   *  Whoever runs into its low end goes up. Returns the first free column at its top; put a floor there, in row y - n. */
  stairs(x, y, n, way = 1, run = 2) {
    for (let k = 0; k < n; k++) for (let i = 0; i < run; i++) { const cx = x + way * (k * run + i), cy = y - 1 - k; this._in(cx, cy, 'stairs'); this.g[cy][cx] = way > 0 ? ')' : '('; }
    return x + way * n * run;
  }
  /** The same as a solid flight, filled down to the floor it stands on. */
  steps(x, y, n, way = 1, run = 2) {
    for (let k = 0; k < n; k++) for (let i = 0; i < run; i++) { const cx = x + way * (k * run + i), cy = y - 1 - k; this._in(cx, cy, 'steps'); this.g[cy][cx] = way > 0 ? '>' : '<'; if (k) this.solid(cx, cy + 1, cx, y - 1); }
    return x + way * n * run;
  }

  // ------------------------------------------------------------ houses
  /** A hollow house: roof in row top, outer walls one cell thick down to row foot (the floor it stands on), everything in it is inside.
   *  floors: rows of floors in it. doors: [['l' or 'r', row of the floor, height (5)], ...]. roof: how thick the roof is. */
  house(x0, x1, top, foot, { floors = [], doors = [], roof = 1 } = {}) {
    this._box(x0, top, x1, foot, 'a house'); this.inside(x0, top, x1, foot - 1); this.air(x0, top, x1, foot - 1);
    this.solid(x0, top, x1, top + roof - 1); this.solid(x0, top, x0, foot - 1); this.solid(x1, top, x1, foot - 1);
    for (const y of floors) this.solid(x0, y, x1, y);
    for (const [side, y, tall = 5] of doors) this.door(side === 'l' ? x0 : x1, y, tall);
    return this;
  }
  /** Opens a wall one or more cells thick above the floor in row y. */
  door(x0, y, tall = 5, thick = 1) { return this.air(x0, y - tall, x0 + thick - 1, y - 1); }

  // ------------------------------------------------------------ things
  /** A lift that goes by itself between two floors, in rows top and foot, columns x0 to x1. It comes when she is near one of them, and leaves when
   *  she has stepped on it. Its shaft has to be free, and there have to be floors to step off next to both ends. */
  lift(x0, x1, top, foot) { this._box(x0, top, x1, foot, 'a lift'); this.lifts.push([x0, x1, top, foot]); return this; }
  /** Somebody may wait here. who: the kinds that suit the place. y: the row of the floor; for one who flies (AIR), where it hangs in the air. */
  spot(x, y, who, dir = 0) { this._in(x, y, 'a spot'); who = [].concat(who); for (const k of who) if (!KINDS.includes(k)) throw Error(`${this.name}: nobody is called ${k}`); this.spots.push({ x, y, who, ...(dir ? { dir } : {}) }); return this; }
  /** A chest may stand here, on the floor in row y. It is two cells wide: x is its left one. */
  chest(x, y) { this._in(x, y, 'a chest'); this._in(x + 1, y, 'a chest'); this.chests.push([x, y]); return this; }
  /** The floor in row y is under water a hand deep, from column x0 to x1. */
  wet(x0, x1, y) { this._box(x0, y, x1, y, 'water'); this.water.push([x0, x1, y]); return this; }
}

const other = { '>': '<', '<': '>', ')': '(', '(': ')' };
/** One version of a room, drawn, as the game reads it. flip: the other way round. */
function drawn(room, v, flip = false) {
  const s = new Sheet(room.name, room.wide); room.draw(s, v);
  const w = s.w, back = f => f.map(r => r.slice().reverse().map(c => other[c] || c)), turn = flip ? back : f => f;
  const m = { name: room.name, v, flip, w, h: HIGH, grid: turn(s.g).map(r => r.join('')), zone: turn(s.z).map(r => r.join('')), lifts: s.lifts, spots: s.spots, chests: s.chests, water: s.water };
  if (flip) {
    const two = ([a, b, ...c]) => [w - 1 - b, w - 1 - a, ...c];
    m.lifts = m.lifts.map(two); m.water = m.water.map(two); m.chests = m.chests.map(([x, y]) => [w - 2 - x, y]);
    m.spots = m.spots.map(e => ({ ...e, x: w - 1 - e.x, ...(e.dir ? { dir: -e.dir } : {}) }));
  }
  return m;
}
module.exports = { Sheet, drawn, HIGH, ROOFS, STREET, BELOW, DOORS, WALL, DOOR, APRON, KINDS, AIR };
