#!/usr/bin/env node
// Can every hand-built room be crossed? This moves a hero with exactly the numbers of game/src/hero.gd and body.gd through each room,
// also through its mirrored version, and looks for ways from every place she can stand on.
//   node tools/ways.js              all rooms
//   node tools/ways.js yard roofs~  only these
// It fails if a door cannot be reached, or if there is a place that she can get into and not out of.
// The ways it finds go to game/tests/ways/, where the bot reads them: that is how it finds through a room.
const fs = require('fs'), path = require('path');
const ROOT = path.join(__dirname, '..');
const T = { FRICTION: 0.547723, GRAVITY: 0.016678, DRAG: 0.948683, RUN: 0.0743, RAMP: 0.078, RAMP_START: 0.35, JUMP: 0.274, JUMP_HOLD: 0.018, HOLD: 6, AIR_JUMP: 0.34 };
const HALF = 0.34, TALL = 1.85, WALL = 2, DOOR = 4;

function read(name) {
  const d = JSON.parse(fs.readFileSync(path.join(ROOT, 'game/rooms', name.replace('~', '') + '_01.json')));
  if (name.endsWith('~')) { d.grid = d.grid.map(r => [...r].reverse().join('')); [d.left, d.right] = [d.right, d.left]; }
  const w = d.grid[0].length, h = d.grid.length, cells = d.grid.map(r => [...r].map(c => c === '#' ? 1 : c === '=' ? 2 : 0));
  const wall = (foot, xs) => xs.forEach(x => { for (let y = 0; y < h; y++) cells[y][x] = y >= foot - DOOR && y < foot ? 0 : 1; });
  if (d.left >= 0 && !d.spawn) wall(d.left, [0, 1]);
  if (d.right >= 0) wall(d.right, [w - 1, w - 2]);
  return { name, w, h, left: d.left, right: d.right, start: d.spawn, cells };
}

class Hero {
  constructor(room, x, y) { Object.assign(this, { r: room, x, y, vx: 0, vy: 0, grounded: true, wall: 0, drop: -99, ramp: 0, dir: 1, hold: 0, air: 1, pull: null }); }
  at(cx, cy) { const r = this.r; if (cx < 0 || cx >= r.w) return 1; if (cy >= r.h) return 1; if (cy < 0) return r.cells[0][cx] === 1 ? 1 : 0; return r.cells[cy][cx]; }
  stepX(d) {
    this.wall = 0;
    while (Math.abs(d) > 0.00001) {
      const s = Math.max(-0.4, Math.min(0.4, d)); d -= s;
      const nx = this.x + s, side = Math.sign(s), cx = Math.floor(nx + HALF * side);
      let hit = false;
      for (let cy = Math.floor(this.y - TALL + 0.02); cy <= Math.floor(this.y - 0.02); cy++) if (this.at(cx, cy) === 1) { hit = true; break; }
      if (hit) { this.x = side > 0 ? cx - HALF - 0.0005 : cx + 1 + HALF + 0.0005; this.wall = side; return; }
      this.x = nx;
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
      for (let cy = Math.ceil(from - 0.001); cy <= Math.floor(to); cy++) for (let cx = x0; cx <= x1; cx++) {
        const c = this.at(cx, cy);
        if (c === 1 || (c === 2 && cy > this.drop)) { this.y = cy; this.grounded = true; this.vy = 0; return; }
      }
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
    if (this.pull) { if (++this.pull.t >= this.pull.n) { this.x = this.pull.x; this.y = this.pull.y; this.grounded = true; this.vx = this.dir * 0.05; this.vy = 0; this.ramp = 0.6; this.air = 1; this.pull = null; } return; }
    if (jump) {
      if (this.grounded && down) { this.drop = Math.round(this.y); this.grounded = false; this.vy = 0.06; }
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
    const rise = this.y - top;
    if (rise > (this.grounded ? 1.05 : 1.75) || rise < 0.02) return;
    for (let k = 1; k < 3; k++) if (this.at(cx, top - k) === 1 || this.at(Math.floor(this.x), top - k) === 1) return;
    this.pull = { t: 0, n: rise < 1.1 ? 7 : 10, x: cx + (this.wall > 0 ? HALF + 0.06 : 1 - HALF - 0.06), y: top };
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
    const way = t < turn ? a : b;
    h.tick(through && t < 8 ? 0 : way, t === 0 || (again > 0 && t === again), t < 8 || (again > 0 && t >= again && t < again + 8), through && t === 0);
    if (t > 2 && h.grounded && !h.pull) return h;
  }
  return null;
}

function check(name) {
  const r = read(name), key = (x, y) => y * r.w + x;
  const stands = (x, y) => y > 0 && y < r.h && r.cells[y][x] !== 0 && new Hero(r, x + 0.5, y).free(x + 0.5, y - TALL);
  const begin = r.start ? [r.start[0], r.start[1]] : [2, r.left];
  const seen = new Map([[key(...begin), begin]]), into = new Map(), todo = [begin];
  const link = (from, to, how) => { const k = key(...to); if (!into.has(k)) into.set(k, []); into.get(k).push([from, how]); if (!seen.has(k)) { seen.set(k, to); todo.push(to); } };
  while (todo.length) {
    const p = todo.shift(), [x, y] = p;
    for (const d of [1, -1]) {                       // a step to the side, on the level or up a single stair
      const nx = x + d;
      if (nx < 0 || nx >= r.w) continue;
      if (stands(nx, y) && r.cells[y - 1][nx] !== 1) link(p, [nx, y], [d]);
      else if (r.cells[y - 1][nx] === 1 && stands(nx, y - 1) && r.cells[y - 2][x] !== 1 && r.cells[y - 3]?.[x] !== 1) link(p, [nx, y - 1], [d]);
      else if (r.cells[y - 1][nx] !== 1) {           // over the edge
        const h = new Hero(r, x + 0.5, y);
        for (let t = 0; t < 260; t++) { h.tick(d, false, false, false); if (t > 8 && h.grounded && !h.pull && h.y > y + 0.5) { if (stands(Math.floor(h.x), h.y)) link(p, [Math.floor(h.x), h.y], [d]); break; } }
      }
    }
    for (const t of TRIES) {
      if (t[4] && r.cells[y][x] !== 2) continue;
      const h = leap(r, x + 0.5, y, t);
      if (!h || h.y >= r.h) continue;
      const q = [Math.floor(h.x), Math.round(h.y)];
      if (q[0] < 0 || q[0] >= r.w || !stands(...q) || key(...q) === key(...p)) continue;
      link(p, q, t);
    }
  }
  const back = (goal) => {                          // from the goal backwards: how to get closer to it from everywhere
    const plan = new Map([[key(...goal), null]]); let ring = [goal];
    const cost = new Map([[key(...goal), 0]]);
    while (ring.length) {                           // cheap first: a step costs 1, a jump 6
      ring.sort((a, b) => cost.get(key(...a)) - cost.get(key(...b)));
      const q = ring.shift(), c = cost.get(key(...q));
      for (const [from, how] of into.get(key(...q)) || []) {
        const k = key(...from), n = c + (how.length === 1 ? 1 : 6);
        if (!cost.has(k) || n < cost.get(k)) { cost.set(k, n); plan.set(k, how); ring.push(from); }
      }
    }
    return { plan, cost };
  };
  const goal = [r.w - 1, r.right], ok = seen.has(key(...goal));
  const fore = ok ? back(goal) : null;
  const stuck = ok ? [...seen.values()].filter(p => !fore.plan.has(key(...p))) : [];
  const home = back(begin), oneWay = [...seen.values()].filter(p => !home.plan.has(key(...p))).length;
  let all = 0; for (let y = 1; y < r.h; y++) for (let x = 0; x < r.w; x++) if (r.cells[y][x] && r.cells[y - 1][x] !== 1 && stands(x, y)) all++;
  const missed = [];
  for (let y = 3; y < r.h; y++) for (let x = 2; x < r.w - 2; x++) if (r.cells[y][x] && r.cells[y - 1][x] !== 1 && stands(x, y) && !seen.has(key(x, y))) missed.push([x, y]);
  console.log(`${name.padEnd(9)} door ${ok ? 'reached' : 'NOT REACHED'}, ${seen.size} of ${all} places reached, stuck ${stuck.length}, no way back from ${oneWay}` +
    (stuck.length ? '  STUCK AT ' + JSON.stringify(stuck.slice(0, 8)) : '') + (missed.length ? `  never reached ${JSON.stringify(missed.slice(0, 10))}` : ''));
  if (ok) {
    const out = {}; for (const p of seen.values()) { const how = fore.plan.get(key(...p)); if (how) out[p.join(',')] = how; }
    fs.mkdirSync(path.join(ROOT, 'game/tests/ways'), { recursive: true });
    fs.writeFileSync(path.join(ROOT, 'game/tests/ways', name.replace('~', '_flip') + '.json'), JSON.stringify(out).replace(/\],/g, '],\n') + '\n');
  }
  return ok && !stuck.length;
}

const rooms = process.argv.slice(2).length ? process.argv.slice(2) :
  fs.readdirSync(path.join(ROOT, 'game/rooms')).map(f => f.replace('_01.json', '')).flatMap(n => n === 'station' ? [n] : [n, n + '~']);
process.exit(rooms.map(check).every(Boolean) ? 0 : 1);
