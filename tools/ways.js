#!/usr/bin/env node
// Can every hand-built room be crossed? This moves a hero with exactly the numbers of game/src/hero.gd and body.gd through each room,
// also through its mirrored version, and looks for ways from every place she can stand on.
//   node tools/ways.js              all rooms
//   node tools/ways.js yard roofs~  only these
//   node tools/ways.js --without=slide      as long as she has not learned the knee slide: nobody gets through a low hole
// It fails if a door cannot be reached, or if there is a place that she can get into and not out of. In a room with one door that is the way out,
// and so is a teleporter ("port" in the room file). Every low hole ("low") is tried both ways: with the slide she gets in and out again, without it
// she does not, and everything else is the same.
// The ways it finds go to game/tests/ways/, where the bot reads them: that is how it finds through a room.
const fs = require('fs'), path = require('path');
const ROOT = path.join(__dirname, '..');
const T = { FRICTION: 0.547723, GRAVITY: 0.016678, DRAG: 0.948683, RUN: 0.0743, RAMP: 0.078, RAMP_START: 0.35, JUMP: 0.274, JUMP_HOLD: 0.018, HOLD: 6, AIR_JUMP: 0.34 };
const HALF = 0.34, TALL = 1.85, WALL = 2, DOOR = 4, STEP = 6;       // STEP: ticks she needs for one cell at a run

// The knee slide at a low hole: game/src/hero.gd
const SLIDE = { NEAR: 2, PACE: 0.18, GATHERS: 0.045, SINKS: 2, FADE: 0.13, OVER: 0.135, RISE: 7 };

/** The low holes of a room as they are when it stands this way round: [from column, to column, the row of their floor]. One with a 1 as its fourth number is wall when it is turned; d.grid says so afterwards. */
function lowHoles(d, turned) {
  const w = d.grid[0].length, out = [];
  for (const [a, b, row, only] of d.low || []) {
    if (!turned) { out.push([a, b, row]); continue; }
    if (only) d.grid[row - 1] = d.grid[row - 1].slice(0, w - b) + '#'.repeat(b - a) + d.grid[row - 1].slice(w - a); else out.push([w - b, w - a, row]);
  }
  return out;
}

/** The cells of a grid, its stairs and slopes, and what they make soft: as in game/src/room.gd. */
function slanted(grid) {
  const w = grid[0].length, h = grid.length, cells = grid.map(r => [...r].map(c => c === '#' ? 1 : c === '=' ? 2 : 0));
  const slants = Array.from({ length: w }, () => []), soft = cells.map(r => r.map(() => 0));
  grid.forEach((row, y) => { for (let a = 0, x = 1; x <= w; x++) if (x === w || row[x] !== row[a]) {
    const c = row[a]; if ('><)('.includes(c)) {
      const up = c === '>' || c === ')', s = [a, up ? y + 1 : y, x, up ? y : y + 1, c === ')' || c === '('], top = up ? x : a - 1;
      for (let k = a; k < x; k++) { slants[k].push(s); if (y + 1 < h) soft[y + 1][k] |= up ? 1 : 2; }
      if (top >= 0 && top < w) soft[y][top] |= up ? 1 : 2;
    } a = x; } });
  return { w, h, cells, slants, soft };
}

function read(name) {
  const d = JSON.parse(fs.readFileSync(path.join(ROOT, 'game/rooms', name.replace('~', '') + '_01.json')));
  const other = { '>': '<', '<': '>', ')': '(', '(': ')' };
  if (name.endsWith('~')) { d.grid = d.grid.map(r => [...r].reverse().map(c => other[c] || c).join('')); [d.left, d.right] = [d.right, d.left]; d.lifts = (d.lifts || []).map(([a, b, ...c]) => [d.grid[0].length - b, d.grid[0].length - a, ...c]); }
  else d.lifts = (d.lifts || []).filter((q, k) => !(d.lifts_off || []).includes(k));      // out of order in the room as it is drawn
  const low = lowHoles(d, name.endsWith('~')), port = d.port && (name.endsWith('~') ? [d.grid[0].length - d.port[0], d.port[1]] : d.port);
  const { w, h, cells, slants, soft } = slanted(d.grid);
  const wall = (foot, xs) => xs.forEach(x => { for (let y = 0; y < h; y++) cells[y][x] = y >= foot - DOOR && y < foot ? 0 : 1; });
  if (d.left >= 0 && !d.spawn) wall(d.left, [0, 1]);
  if (d.right >= 0) wall(d.right, [w - 1, w - 2]);
  return { name, w, h, left: d.left, right: d.right, start: d.spawn, tall: !!d.folded || (d.lifts || []).length > 0, lifts: d.lifts || [], shafts: d.lifts || [], cells, slants, soft, low, port };
}

const high = (s, x) => s[1] + (s[3] - s[1]) * (x - s[0]) / (s[2] - s[0]);

class Hero {
  constructor(room, x, y) { Object.assign(this, { r: room, x, y, vx: 0, vy: 0, grounded: true, wall: 0, drop: -99, ramp: 0, dir: 1, hold: 0, air: 1, pull: null, low: false }); }
  at(cx, cy) { const r = this.r; if (cx < 0 || cx >= r.w) return 1; if (cy >= r.h) return 1; if (cy < 0) return r.cells[0][cx] === 1 ? 1 : 0; return r.cells[cy][cx]; }
  over(x) { return this.r.slants[Math.floor(x)] || []; }
  blocks(cx, cy, side, x, foot) { return this.at(cx, cy) === 1 && !(cy >= 0 && cy < this.r.h && cx >= 0 && cx < this.r.w && !(this.r.tall && foot > cy + 0.02 && !this.carried(cy, x, foot)) && this.r.soft[cy][cx] & (side > 0 ? 1 : 2)); }
  /** Is there a slanted floor under her feet that goes over into the floor of row cy? */
  carried(cy, x, foot) { return this.over(x).some(s => high(s, x) < cy + 0.3 && foot < high(s, x) + 0.05 && (!s[4] || high(s, x) > this.drop)); }
  /** In the air a slope that comes nearer lifts the feet. */
  lifted(x, y) {
    let best = Infinity;
    for (const q of this.over(x)) { const now = high(q, x); if (y > now && (q[4] ? this.y <= high(q, this.x) + 0.02 && now > this.drop : y < now + 1)) best = Math.min(best, now); }
    const row = Math.floor(y), cx = Math.floor(x);
    if (this.r.tall && best === Infinity && y - row < 0.26 && this.at(cx, row - 1) !== 1 && (this.at(cx, row) === 1 || this.endsAt(cx, row))) best = row;
    return best;
  }
  /** Do the stairs she is over end at the top in the boards of this cell? */
  endsAt(cx, row) { return this.at(cx, row) === 2 && row > this.drop && this.over(this.x).some(s => Math.min(s[1], s[3]) === row && this.y <= high(s, this.x) + 0.02); }
  /** Is there a slope in this column? In a tall level only one near her feet counts. */
  sloped(x) { return this.over(x).some(s => !this.r.tall || (this.y > Math.min(s[1], s[3]) - 1.2 && this.y < Math.max(s[1], s[3]) + 1.2)); }
  /** Where the floor goes on at x for somebody who stands at px, py. Infinity: nowhere. Where two floors part it is the upper one, and while down is held in a tall level the lower one. */
  path(px, py, x, reach) {
    const cy = Math.round(py), flat = Math.abs(cy - py) <= reach && this.at(Math.floor(x), cy) !== 0;
    let best = Infinity;
    for (const s of this.over(x)) {
      const y = high(s, x);
      if (Math.abs(y - py) > reach || (best < Infinity && (this.low ? y < best : y > best)) || (s[4] && px > s[0] && px < s[2] && high(s, px) < py - 0.02)) continue;
      if (this.low && flat && s[4] && y < py) continue;
      best = y;
    }
    return best < Infinity ? best : flat ? cy : Infinity;
  }
  stepX(d) {
    this.wall = 0;
    while (Math.abs(d) > 0.00001) {
      const s = Math.max(-0.4, Math.min(0.4, d)); d -= s;
      const nx = this.x + s, side = Math.sign(s), cx = Math.floor(nx + HALF * side), slanted = this.sloped(nx) || this.sloped(this.x);
      let hit = false, ny = this.y;
      if (slanted && this.grounded) { const p = this.path(this.x, this.y, nx, Math.abs(s) + 0.06); if (p < Infinity) ny = p; }
      else if (slanted && this.r.tall) ny = Math.min(ny, this.lifted(nx, ny));
      for (let cy = Math.floor(ny - TALL + 0.02); cy <= Math.floor(ny - 0.02); cy++) if (this.blocks(cx, cy, side, nx, ny)) { hit = true; break; }
      if (hit) {
        const close = side > 0 ? cx - HALF - 0.0005 : cx + 1 + HALF + 0.0005;
        if (!slanted) this.x = close;
        else if (this.r.tall && (close - this.x) * side > 0) { const p = this.grounded ? this.path(this.x, this.y, close, Math.abs(close - this.x) + 0.06) : Infinity; if (p < Infinity) this.y = p; this.x = close; }
        this.wall = side; return;
      }
      if (ny < this.y) for (let k = Math.floor(nx - HALF + 0.01); k <= Math.floor(nx + HALF - 0.01); k++) if (this.at(k, Math.floor(ny - TALL + 0.02)) === 1) { this.wall = side; return; }
      if (slanted && !this.grounded) ny = Math.min(ny, this.lifted(nx, ny));
      this.x = nx; this.y = ny;
    }
  }
  free(x, top) {
    for (let cx = Math.floor(x - HALF + 0.01); cx <= Math.floor(x + HALF - 0.01); cx++) for (let cy = Math.floor(top); cy <= Math.floor(top + TALL - 0.03); cy++) if (this.at(cx, cy) === 1) return false;
    return true;
  }
  stepY(d) {
    const was = this.grounded; this.grounded = false;
    const x0 = Math.floor(this.x - HALF + 0.01), x1 = Math.floor(this.x + HALF - 0.01);
    if (d >= 0) {
      const from = this.y, to = this.y + d + (was ? 0.02 : 0);
      let foot = Infinity;
      for (let cy = Math.ceil(from - 0.02); cy <= Math.floor(to) && foot === Infinity; cy++) for (let cx = x0; cx <= x1; cx++) {
        const c = this.at(cx, cy);
        if (c === 1 || (c === 2 && cy > this.drop && cy >= from - 0.001)) { foot = cy; break; }
      }
      let under = Infinity;
      for (const s of this.over(this.x)) { const y = high(s, this.x); if (y >= from - 0.03 && y <= Math.max(to, foot + HALF) && y < under && (!s[4] || y > this.drop)) under = y; }
      if (under < foot || (under < Infinity && this.at(Math.floor(this.x), foot) !== 1)) foot = under <= to ? under : Infinity;
      if (foot < Infinity) { this.y = foot; this.grounded = true; this.vy = 0; if (!was) this.drop = -99; return; }
      this.y = from + d;
      if (this.drop > -99 && this.y > this.drop + 1) this.drop = -99;
    } else {
      const top = this.y - TALL, cy = Math.floor(top + d);
      for (let cx = x0; cx <= x1; cx++) if (this.at(cx, cy) === 1) {
        for (const off of [0.1, 0.2, 0.3, 0.4]) for (const s of [1, -1]) if (this.free(this.x + off * s, top + d)) { this.x += off * s; this.y += d; return; }
        this.y = cy + 1 + TALL + 0.0005; this.vy = 0; return;
      }
      this.y += d;
    }
  }
  /** One tick with these buttons: x -1..1, jump pressed now, jump held, down held. */
  tick(x, jump, held, down) {
    this.low = !!(this.r.tall && down);
    if (this.pull) { if (++this.pull.t >= this.pull.n) { this.x = this.pull.x; this.y = this.pull.y; this.grounded = true; this.vx = this.dir * 0.05; this.vy = 0; this.ramp = 0.6; this.air = 1; this.pull = null; } return; }
    if (jump) {
      if (this.grounded && down) { this.drop = this.over(this.x).some(s => s[4] && Math.abs(high(s, this.x) - this.y) < 0.05) ? this.y + 1 : Math.round(this.y); this.grounded = false; this.vy = 0.06; }
      else if (this.grounded) { this.vy = -T.JUMP; this.hold = T.HOLD; this.grounded = false; this.drop = -99; }
      else if (this.air > 0) { this.air--; this.vy = -T.AIR_JUMP; this.hold = 0; this.drop = -99; }
    }
    if (this.hold > 0) { if (held) { this.vy -= T.JUMP_HOLD; this.hold--; } else this.hold = 0; }
    this.stepX(this.vx); this.vx *= T.FRICTION;
    if (!this.grounded || this.vy < 0) this.vy += T.GRAVITY;
    this.stepY(this.vy); this.vy *= T.DRAG;
    if (this.grounded) this.hold = 0;
    if (x) {
      if (x !== this.dir) { this.ramp = 0; this.dir = x; }
      this.ramp = Math.max(this.ramp, T.RAMP_START); this.ramp += (1 - this.ramp) * T.RAMP; this.vx += T.RUN * this.ramp * x;
    } else this.ramp = 0;
    if (this.wall && x === this.wall && this.vy >= -0.16) this.ledge();
    if (this.grounded) this.air = 1;
  }
  ledge() {
    const cx = Math.floor(this.x + (HALF + 0.1) * this.wall); let top = -1;
    for (let cy = Math.floor(this.y - 0.02); cy > Math.floor(this.y - 1.75) - 1; cy--) if (this.at(cx, cy) === 1) top = cy;
    if (top < 0) return;
    const x = cx + (this.wall > 0 ? HALF + 0.06 : 1 - HALF - 0.06); let foot = top;
    if (this.r.tall) for (const s of this.over(x)) if (!s[4] && high(s, x) < foot && high(s, x) > top - 1) foot = high(s, x);      // a slope that begins right at the edge
    const rise = this.y - foot;
    if (rise > (this.grounded ? 1.05 : 1.75) || rise < 0.02) return;
    for (let k = 1; k < 3; k++) if (this.at(cx, top - k) === 1 || this.at(Math.floor(this.x), top - k) === 1) return;
    this.pull = { t: 0, n: rise < 1.1 ? 7 : 10, x, y: foot };
    this.vx = this.vy = 0; this.grounded = false;
  }
}

// What she tries from a stand in the middle of a cell. [first way, second way, tick of the change, tick of the second jump (0: none), through the boards]
const TRIES = [];
for (const a of [1, -1, 0]) for (const b of [1, -1, 0]) for (const turn of a === b ? [0] : [10, 20, 32]) for (const again of [0, 12, 20, 28, 40]) TRIES.push([a, b, turn, again, 0]);
for (const a of [1, -1, 0]) for (const again of [0, 24]) TRIES.push([a, a, 0, again, 1]);

function leap(room, x, y, [a, b, turn, again, through]) {
  const h = new Hero(room, x, y);
  for (let t = 0; t < 260; t++) {
    const way = t < turn ? a : b, was = h.y;
    h.tick(through && t < 8 ? 0 : way, t === 0 || (again > 0 && t === again), t < 8 || (again > 0 && t >= again && t < again + 8), through && t === 0);
    if (caught(room, h.x, was, h.y)) return null;
    if (t > 2 && h.grounded && !h.pull) { h.took = t; return h; }
  }
  return null;
}

/** Would she come down on a lift here? It is up as soon as she is near, so nobody falls past it into its shaft: it takes her down. */
const caught = (r, x, from, to) => (r.shafts || []).some(([x0, x1, top]) => x >= x0 && x < x1 && from <= top + 0.001 && to > top + 0.001);

/** On her knees through a low hole, from a stand at x beside it, the stick let go. Where she stands then: [x, ticks]. null: the floor behind it ends before that. */
function under(r, [a, b, row], d, x) {
  const off = () => (d > 0 ? a - x : x - b) - HALF, open = cx => cx >= 0 && cx < r.w && r.cells[row][cx] === 1 && r.cells[row - 1][cx] !== 1 && r.cells[row - 2][cx] !== 1;
  const wall = far => { for (let k = 1; k <= Math.ceil(far); k++) if (!open(Math.floor(x + d * (HALF + Math.min(k, far))))) return true; return false; };
  let v = SLIDE.GATHERS, t = 0, under_ = false, through = false, rising = 0;
  for (; t < 200 && rising < SLIDE.RISE; t++) {
    if (through && !under_) {
      if (rising) { rising++; v *= 0.8; } else { v -= 0.0004 + SLIDE.FADE * Math.max(v - SLIDE.OVER, 0); if (v <= SLIDE.OVER + 0.004 || wall(SLIDE.RISE * SLIDE.OVER + 0.35)) rising = 1; }
    } else if (t) v = Math.min(v + SLIDE.GATHERS, SLIDE.PACE);
    let step = v; if (!through && off() < v) { if (t < SLIDE.SINKS) step = Math.max(off() - 0.001, 0); else through = true; }
    x += d * step;
    under_ = through && x + HALF > a && x - HALF < b;
    if (!under_ && !open(Math.floor(x + d * HALF))) return r.cells[row - 1][Math.floor(x + d * HALF)] === 1 && through ? [Math.floor(x + d * HALF) + (d > 0 ? -HALF : 1 + HALF), t] : null;
  }
  return through && !under_ ? [x, t] : null;
}

/** Every place she can get to from these ones, and how. more(x, y): other ways on from a place, such as a lift: [[x, y], how, ticks] each. */
function explore(r, begins, more = () => []) {
  const key = (x, y) => y * r.w + x;
  // a place: a column and the row of its floor, rounded where the floor is slanted. foot: the true height in the middle of it
  const foot = (x, y) => { for (const s of r.slants[x] || []) if (Math.round(high(s, x + 0.5)) === y) return high(s, x + 0.5); return y > 0 && y < r.h && r.cells[y][x] !== 0 ? y : null; };
  const stands = (x, y) => { const f = foot(x, y); return f !== null && new Hero(r, x + 0.5, f).free(x + 0.5, f - TALL); };
  const place = (x, y) => { const h = new Hero(r, x, y), f = h.path(x, y, Math.floor(x) + 0.5, 0.8); return [Math.floor(x), Math.round(f < Infinity ? f : y)]; };
  const seen = new Map(begins.map(p => [key(...p), p])), into = new Map(), todo = [...begins];
  const link = (from, to, how, ticks) => { const k = key(...to); if (!into.has(k)) into.set(k, []); into.get(k).push([from, how, ticks]); if (!seen.has(k)) { seen.set(k, to); todo.push(to); } };
  while (todo.length) {
    const p = todo.shift(), [x, y] = p, f = foot(x, y);
    for (const [to, how, ticks] of more(x, y)) if (stands(...to)) link(p, to, how, ticks);
    for (const d of [1, -1]) {                       // a step to the side, on the level, along a slope or up a single stair
      const nx = x + d;
      if (nx < 0 || nx >= r.w) continue;
      if (r.slants[x].length + r.slants[nx].length) {
        const h = new Hero(r, x + 0.5, f);
        for (let k = 1; k <= 10 && h.y < Infinity; k++) { const to = h.path(h.x, h.y, x + 0.5 + d * k / 10, 0.16); h.x = x + 0.5 + d * k / 10; h.y = to; }
        if (h.y < Infinity && stands(nx, Math.round(h.y))) { link(p, [nx, Math.round(h.y)], [d], STEP); continue; }
      }
      if (y < 1) continue;                           // on top of a wall that goes up out of the room
      if (stands(nx, y) && r.cells[y - 1][nx] !== 1) link(p, [nx, y], [d], STEP);
      else if (r.cells[y - 1][nx] === 1 && stands(nx, y - 1) && r.cells[y - 2]?.[x] !== 1 && r.cells[y - 3]?.[x] !== 1) link(p, [nx, y - 1], [d], 2 * STEP);
      else if (r.cells[y - 1][nx] !== 1) {           // over the edge
        const h = new Hero(r, x + 0.5, f);
        for (let t = 0, off = false; t < 260; t++) {  // to wherever she first comes down, or pulls herself up
          const was = h.y;
          h.tick(d, false, false, false);
          if (caught(r, h.x, was, h.y)) break;
          if (!h.grounded) off = true;
          else if (off) { const q = place(h.x, h.y); if (stands(...q) && key(...q) !== key(...p)) link(p, q, [d], t); break; }
        }
      }
    }
    if (r.slide !== false) for (const hole of r.low || []) for (const d of [1, -1]) {        // down beside a low hole
      const gap = d > 0 ? hole[0] - 1 - x : x - hole[1];
      if (y !== hole[2] || gap < 0 || gap > SLIDE.NEAR - 1 || (gap > 0 && !stands(x + d, y))) continue;
      const to = under(r, hole, d, x + 0.5);
      if (to && stands(Math.floor(to[0]), y)) link(p, [Math.floor(to[0]), y], ['slide', d, d > 0 ? hole[1] : hole[0]], to[1] + 6);
    }
    for (const t of TRIES) {
      if (t[4] && r.cells[y][x] !== 2 && !(r.slants[x] || []).some(s => s[4])) continue;
      const h = leap(r, x + 0.5, f, t);
      if (!h || h.y >= r.h) continue;
      const q = place(h.x, h.y);
      if (q[0] < 0 || q[0] >= r.w || !stands(...q) || key(...q) === key(...p)) continue;
      link(p, q, t, h.took);
    }
  }
  return { seen, into, key, foot, stands };
}

/** What the lifts of a room add for explore: from one of its floors to every other row, and off it to the side. A lift is [from x, to x, row of its upper floor, row of its lower one]. */
const RIDE = far => Math.round(30 + 5 * far + 24);        // ticks it needs: it waits, goes, and slows down
function riding(r) {
  return (x, y) => {
    const out = [];
    for (const [x0, x1, top, foot, ...between] of r.lifts || []) {                 // it comes to every row it stops at
      if (![top, foot, ...between].includes(y) || x < x0 - 1 || x > x1) continue;
      for (let to = top; to <= foot; to++) if (to !== y) for (const nx of [x0 - 1, x1]) out.push([[nx, to], ['lift', x0, x1, to, nx < x0 ? -1 : 1], RIDE(Math.abs(to - y))]);
    }
    return out;
  };
}

/** What is wrong with the low holes of a room: one cell high, at least three deep, and in front of each end a floor with room to stand on. */
function lowly(r) {
  const out = [], is = (x, y, v) => (r.cells[y]?.[x] === 1) === v;
  for (const [a, b, row] of r.low || []) {
    if (b - a < 3) out.push(`the low hole at ${a} is only ${b - a} deep`);
    for (let x = a; x < b; x++) if (!is(x, row, true) || !is(x, row - 1, false) || !is(x, row - 2, true)) out.push(`the low hole at ${a} is not one cell high at column ${x}`);
    for (const x of [a - 2, a - 1, b, b + 1]) if (!is(x, row, true) || !is(x, row - 1, false) || !is(x, row - 2, false)) out.push(`beside the low hole at ${a} she cannot stand at column ${x}`);
  }
  return out;
}

/** What is wrong with the lifts of a room: their shafts have to be free, with solid ground at the foot and a solid floor to step off at the top. */
function badly(r) {
  const out = [];
  for (const [x0, x1, top, foot] of r.lifts || []) {
    for (let y = top - 3; y < foot; y++) for (let x = x0; x < x1; x++) if (y >= 0 && r.cells[y][x]) { out.push(`the shaft of the lift at ${x0} is not free at ${x},${y}`); y = foot; break; }
    for (let x = x0; x < x1; x++) if (r.cells[foot]?.[x] !== 1) { out.push(`under the lift at ${x0} the ground in row ${foot} has to be solid`); break; }
    for (const y of [top, foot]) if (![x0 - 1, x1].some(x => r.cells[y]?.[x] === 1 && r.cells[y - 1][x] !== 1)) out.push(`beside the lift at ${x0} there is no solid floor to step off in row ${y}`);
  }
  return out;
}

/** The low holes both ways: whoever stands at the one end gets to the other with the slide and back again, and without it there is no way from the one side to the other. */
function holes(r, begin) {
  if (!r.low.length) return [];
  const out = [], by = slide => explore(Object.assign({}, r, { slide }), [begin], riding(r)).seen, w = by(true), o = by(false), at = (m, x, y) => m.has(y * r.w + x);
  for (const [a, b, row] of r.low) {
    const l = at(o, a - 1, row), q = at(o, b, row);
    if (!at(w, a - 1, row) || !at(w, b, row)) out.push(`nobody gets through the low hole at ${a}`);
    if (l && q) out.push(`the low hole at ${a} is no closed way: she gets to both ends without the slide`);
    if (!l && !q) out.push(`without the slide she does not even get to the low hole at ${a}`);
  }
  const more = [...w.values()].filter(p => !at(o, ...p));
  console.log(`${r.name.padEnd(9)} without the slide ${o.size} places, with it ${more.length} more: ${out.length ? out.join('; ') : `rows ${Math.min(...more.map(p => p[1]))} to ${Math.max(...more.map(p => p[1]))}, columns ${Math.min(...more.map(p => p[0]))} to ${Math.max(...more.map(p => p[0]))}`}`);
  if ([...o.keys()].some(k => !w.has(k))) out.push('with the slide she loses places');
  return out;
}

function check(name) {
  const r = read(name), one = !(r.left >= 0 && r.right >= 0), begin = r.start ? [r.start[0], r.start[1]] : r.left >= 0 ? [2, r.left] : [r.w - 3, r.right];
  r.slide = !WITHOUT.includes('slide');
  const bad = [...badly(r), ...lowly(r), ...(r.slide ? holes(r, begin) : [])];
  for (const b of bad) console.log(`${name.padEnd(9)} ${b}`);
  const { seen, into, key, foot, stands } = explore(r, [begin], riding(r));
  // A leap that only just comes down where it should: a little to the side it misses. Good enough to show that one can get there, but the test player takes a surer one where there is any
  const sure = (from, how, to) => [-0.07, 0.07].every(off => { const h = leap(r, from[0] + 0.5 + off, foot(...from), how); return h && Math.abs(h.x - to[0] - 0.5) < 1.6 && Math.abs(h.y - to[1]) < 1.1; });
  const back = (goal) => {                          // from the goal backwards: how to get closer to it from everywhere
    const plan = new Map([[key(...goal), null]]); let ring = [goal];
    const cost = new Map([[key(...goal), 0]]);
    while (ring.length) {                           // cheap first: a step costs 1, a jump 6, a lift 14
      ring.sort((a, b) => cost.get(key(...a)) - cost.get(key(...b)));
      const q = ring.shift(), c = cost.get(key(...q));
      for (const [from, how] of into.get(key(...q)) || []) {
        const k = key(...from); let n = c + (how.length === 1 ? 1 : how[0] === 'lift' ? 14 : 6);
        if (how.length === 5 && how[0] !== 'lift' && !(n >= cost.get(k)) && !sure(from, how, q)) n += 30;
        if (!cost.has(k) || n < cost.get(k)) { cost.set(k, n); plan.set(k, how); ring.push(from); }
      }
    }
    return { plan, cost };
  };
  const door = r.left >= 0 && one ? [0, r.left] : [r.w - 1, r.right], port = r.port && [Math.floor(r.port[0]), r.port[1]];
  const goal = one && port && seen.has(key(...port)) ? port : door, ok = seen.has(key(...goal));       // a room with one door: out of it by the teleporter, or the way she came
  const fore = ok ? back(goal) : null;
  const stuck = ok ? [...seen.values()].filter(p => !fore.plan.has(key(...p))) : [];
  if (one && fore) for (const [k, how] of back(door).plan) if (!fore.plan.has(k)) fore.plan.set(k, how);
  const home = back(begin), oneWay = [...seen.values()].filter(p => !home.plan.has(key(...p))).length;
  const under = (x, y) => (r.slants[x] || []).some(s => s[0] <= x && Math.min(s[1], s[3]) === y - 1 && !s[4]);       // the fill below a slope is no place
  let all = 0; for (let y = 1; y < r.h; y++) for (let x = 0; x < r.w; x++) if (!under(x, y) && r.cells[y][x] && r.cells[y - 1][x] !== 1 && stands(x, y)) all++;
  for (const l of r.slants) all += l.length;
  const missed = [];
  for (let y = 3; y < r.h; y++) for (let x = 2; x < r.w - 2; x++) if (!under(x, y) && r.cells[y][x] && r.cells[y - 1][x] !== 1 && stands(x, y) && !seen.has(key(x, y))) missed.push([x, y]);
  r.slants.forEach((l, x) => l.forEach(s => { const y = Math.round(high(s, x + 0.5)); if (!seen.has(key(x, y))) missed.push([x, y]); }));
  console.log(`${name.padEnd(9)} door ${ok ? 'reached' : 'NOT REACHED'}, ${seen.size} of ${all} places reached, stuck ${stuck.length}, no way back from ${oneWay}` +
    (stuck.length ? '  STUCK AT ' + JSON.stringify(stuck.slice(0, 8)) : '') + (missed.length ? `  never reached ${JSON.stringify(missed.slice(0, 10))}` : ''));
  if (ok && r.slide) {
    const out = {}; for (const p of seen.values()) { const how = fore.plan.get(key(...p)); if (how) out[p.join(',')] = how; }
    fs.mkdirSync(path.join(ROOT, 'game/tests/ways'), { recursive: true });
    fs.writeFileSync(path.join(ROOT, 'game/tests/ways', name.replace('~', '_flip') + '.json'), JSON.stringify(out).replace(/\],/g, '],\n') + '\n');
  }
  return ok && !stuck.length && !bad.length;
}

const WITHOUT = process.argv.filter(a => a.startsWith('--without=')).flatMap(a => a.slice(10).split(','));      // the moves she has not learned
module.exports = { Hero, TRIES, explore, riding, high, slanted, lowHoles, under, HALF, TALL, WALL, DOOR, STEP, WITHOUT };
if (require.main === module) {
  const given = process.argv.slice(2).filter(a => !a.startsWith('--')), rooms = given.length ? given :
    fs.readdirSync(path.join(ROOT, 'game/rooms')).map(f => f.replace('_01.json', '')).flatMap(n => n === 'station' ? [n] : [n, n + '~']);
  process.exit(rooms.map(check).every(Boolean) ? 0 : 1);
}
