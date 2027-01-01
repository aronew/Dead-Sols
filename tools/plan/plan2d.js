'use strict';
// A whole district as one ground. It reads the places and crossings of a map (game/district/maps.json), joins them exactly as the game does
// (game/src/level.gd, room.gd), says what lies in what, and finds every way in it with her real jumps (tools/ways.js).
// maps.js makes and proves maps with it, way.js writes ways for the test player, draw.py asks it for the lines it draws.
const fs = require('fs'), path = require('path'), { Hero, explore, riding, slanted, lowHoles, DOOR } = require('../ways.js');
const GAME = path.join(__dirname, '../../game'), FILE = process.env.FILE || path.join(GAME, 'district/maps.json');
const other = { '>': '<', '<': '>', ')': '(', '(': ')' };

/** A place as its file has it, or turned round (name~). doors: [side, row], first the left one. top, bottom: the rows it needs for itself, ground and picture. */
function room(name) {
  const d = JSON.parse(fs.readFileSync(path.join(GAME, 'rooms', name.replace('~', '') + '_01.json'))), w = d.grid[0].length, h = d.grid.length, turned = name.endsWith('~');
  if (turned) {
    d.grid = d.grid.map(r => [...r].reverse().map(c => other[c] || c).join('')); [d.left, d.right] = [d.right, d.left];
    d.lifts = (d.lifts || []).map(([a, b, ...c]) => [w - b, w - a, ...c]); if (d.find) d.find = [w - d.find[0], d.find[1]]; if (d.port) d.port = [w - d.port[0], d.port[1]];
    if (d.den) d.den.find = [w - d.den.find[0], d.den.find[1]];
  } else d.lifts = (d.lifts || []).filter((q, k) => !(d.lifts_off || []).includes(k));      // out of order in the place as it is drawn
  const low = lowHoles(d, turned);
  const ct = d.cam_top ?? -3, cb = d.cam_bottom ?? h;
  return { name, w, h, grid: d.grid, doors: [[0, d.left ?? -1], [1, d.right ?? -1]], lifts: d.lifts || [], spawn: d.spawn, find: d.find, port: d.port, low, den: low.length ? d.den : undefined, ct, cb, top: Math.min(0, ct), bottom: Math.max(h, cb) };
}
/** The same of a crossing, from what crossing.js returns. */
const shaft = (key, c) => ({ name: key, w: c.grid[0].length, h: c.grid.length, grid: c.grid, doors: c.doors, lifts: c.lifts, ct: c.cam_top, cb: c.cam_bottom, top: Math.min(0, c.cam_top), bottom: Math.max(c.grid.length, c.cam_bottom), crossing: true });

/** All rooms of a map where they lie. */
const lay = (map, crossings) => map.rooms.map(e => Object.assign(e.cross ? shaft(e.cross, crossings[e.cross]) : room(e.name), { x: e.x, y: e.y, role: e.role, big: e.big, open: e.open }, e.find && { find: e.find })).map((r, i) => (map.rooms[i].begin === undefined ? r : Object.assign(r, { spawn: [map.rooms[i].begin, r.doors[0][1]] })));

// ------------------------------------------------------------------ what lies in what
const BESIDE = 4, CLOSED = 6, AWAY = 30;      // free columns: beside every end, behind the closed end of a small room, behind the train
/** The box a room keeps free from everything it is not joined to. */
function box(r) {
  const end = side => r.role === 'train' && side ? AWAY : r.role === 'find' && !(r.doors[side][1] >= 0) ? CLOSED : BESIDE;
  return { x0: r.x - end(0), x1: r.x + r.w + end(1), y0: r.y + r.top, y1: r.y + r.bottom };
}
const clash = (a, b) => a.x0 < b.x1 && b.x0 < a.x1 && a.y0 < b.y1 && b.y0 < a.y1;

/** What is wrong with where the rooms of a map lie. */
function badly(R, links) {
  const out = [], joined = new Set(links.map(([a, , b]) => a < b ? a + ',' + b : b + ',' + a)), at = (r, d) => [r.doors[d][0] ? r.x + r.w : r.x, r.y + r.doors[d][1]];
  for (const [a, da, b, db] of links) {
    const [x, y] = at(R[a], da), [u, v] = at(R[b], db);
    if (x !== u || y !== v || R[a].doors[da][0] === R[b].doors[db][0]) out.push(`${R[a].name} and ${R[b].name} do not meet: ${u - x} columns, ${v - y} rows apart`);
  }
  R.forEach((a, i) => { for (let k = 0; k < i; k++) if (!joined.has(k + ',' + i) && clash(box(a), box(R[k]))) out.push(`${R[k].name} and ${a.name} lie in each other`); });
  for (const r of R) if (r.x < 0 || r.y < 0 || r.y + r.ct < 2) out.push(`${r.name} lies too near the edge of the map`);
  return out;
}

// ------------------------------------------------------------------ the ground
/** One grid for all of it, as the game has it: a wall two cells thick at every end of a room where it has a door, with a way through where that door leads on;
 *  at the left end of a room that the map leaves open ("open") it is one cell. Above a room its top row goes on up to the ground of the room that lies over it; what belongs to nobody is solid. */
function ground(R, links) {
  const W = Math.max(...R.map(r => r.x + r.w)), H = Math.max(...R.map(r => r.y + r.h)), open = R.map(() => new Set());
  for (const [a, da, b, db] of links) { open[a].add(da); open[b].add(db); }
  R.forEach((r, i) => {
    r.cells = r.grid.map((row, y) => {
      const c = [...row];
      for (const side of [0, 1]) if (r.crossing || r.doors.some(d => d[0] === side && d[1] >= 0)) for (const x of side ? [r.w - 1, r.w - 2] : r.open ? [0] : [0, 1]) {
        c[x] = '#'; r.doors.forEach((d, k) => { if (d[0] === side && open[i].has(k) && y >= d[1] - DOOR && y < d[1]) c[x] = '.'; });
      }
      return c;
    });
  });
  const over = Array.from({ length: W }, (_, x) => R.map((r, i) => [r, i]).filter(([r]) => x >= r.x && x < r.x + r.w).sort((a, b) => a[0].y - b[0].y)), grid = [];
  const owner = (x, y) => over[x]?.find(([r]) => y < r.y + r.h)?.[1] ?? -1;
  for (let y = 0; y < H; y++) {
    let s = '';
    for (let x = 0; x < W; x++) { const i = owner(x, y), r = R[i]; s += !r ? '#' : y < r.y ? (r.cells[0][x - r.x] === '#' ? '#' : '.') : r.cells[y - r.y][x - r.x]; }
    grid.push(s);
  }
  const lifts = R.flatMap(r => r.lifts.map(([a, b, ...rows]) => [a + r.x, b + r.x, ...rows.map(y => y + r.y)]));
  const low = R.flatMap(r => (r.low || []).map(([a, b, row]) => [a + r.x, b + r.x, row + r.y]));
  return Object.assign(slanted(grid), { grid, tall: true, lifts, shafts: lifts, low, owner });
}

// ------------------------------------------------------------------ the ways
/** The lifts, as ways.js has them. A platform that passes a floor on its way stops there for a moment, and that takes time. */
const rides = g => { const all = riding(g); return (x, y) => all(x, y).map(([to, how, ticks]) => [to, how, ticks + 50 * g.lifts.filter(l => l[0] === how[1]).reduce((n, l) => n + l.slice(4).filter(s => s > Math.min(y, how[3]) && s < Math.max(y, how[3])).length, 0)]); };

/** Everything she can get to in a map, and how. begin: where she starts, train: inside the carriage, finds: [x, y, big] of every case. dens: the same of those behind a
 *  low hole, which only somebody with the knee slide gets to. slide: does she have it? */
function walk(map, crossings, slide = true) {
  const R = lay(map, crossings), g = Object.assign(ground(R, map.links), { slide }), s = R[0], z = R[R.length - 1];
  const begin = [s.x + s.spawn[0], s.y + s.spawn[1]], train = [z.x + z.w - 6, z.y + z.doors[0][1]];
  const finds = R.filter((r, i) => r.role === 'find' || map.rooms[i].find).map(r => [r.x + Math.floor(r.find[0]), r.y + r.find[1], !!r.big]);
  const dens = R.filter(r => r.den).map(r => [r.x + Math.floor(r.den.find[0]), r.y + r.den.find[1]]);
  return { map, R, g, begin, train, finds, dens, e: explore(g, [begin], rides(g)) };
}

/** Does a leap come down in the same place when she stands a little to the side? The test player takes a surer one where there is any. */
function sure(g, e, from, [a, b, turn, again, through], to) {
  return [-0.07, 0.07].every(off => {
    const h = new Hero(g, from[0] + 0.5 + off, e.foot(...from));
    for (let t = 0; t < 260; t++) {
      const was = h.y; h.tick(through && t < 8 ? 0 : t < turn ? a : b, t === 0 || (again > 0 && t === again), t < 8 || (again > 0 && t >= again && t < again + 8), through && t === 0);
      if (g.lifts.some(([x0, x1, top]) => h.x >= x0 && h.x < x1 && was <= top + 0.001 && h.y > top + 0.001)) return false;
      if (t > 2 && h.grounded && !h.pull) return Math.abs(h.x - to[0] - 0.5) < 1.6 && Math.abs(h.y - to[1]) < 1.1;
    }
    return false;
  });
}
const leaps = how => how.length === 5 && how[0] !== 'lift';
/** From everywhere to one place: how long it takes (ticks), and the next step. A leap counts a little more than the time it needs, a high one a good deal more: only where
 *  it helps, and never past a lift that is there for it. With the ground given, a leap that only just comes down where it should counts much more: for the test player. */
function towards(e, goal, ground) {
  const g = e.key(...goal), cost = new Map([[g, 0]]), next = new Map(), rings = [[g]];
  for (let c = 0; c < rings.length; c++) for (const k of rings[c] || []) if (cost.get(k) === c) for (const [from, how, ticks] of e.into.get(k) || []) {
    const q = e.key(...from), to = e.seen.get(k); let v = c + ticks + (leaps(how) ? 14 + 20 * Math.max(0, from[1] - to[1] - 3) : 0);
    if (cost.get(q) <= v) continue;
    if (ground && leaps(how) && !sure(ground, e, from, how, to)) { v += 180; if (cost.get(q) <= v) continue; }
    cost.set(q, v); next.set(q, [how, k, ticks]); (rings[v] = rings[v] || []).push(q);
  }
  return { cost, next };
}
/** The way from one place to the goal of towards, as places, and how many seconds it takes at a plain run. */
function line(e, t, from) {
  const out = [from]; let k = e.key(...from), ticks = 0;
  while (t.next.has(k)) { const [, to, n] = t.next.get(k); ticks += n; k = to; out.push(e.seen.get(k)); }
  return { line: out, secs: ticks / 60 };
}
/** The same way as a stroke to draw: a ride goes straight up the shaft, a fall straight down past the edge, a jump in a small hop. */
function stroke(e, t, from) {
  const out = [[...from]]; let k = e.key(...from);
  while (t.next.has(k)) {
    const [how, to] = t.next.get(k), [x, y] = e.seen.get(k), [u, v] = e.seen.get(to);
    if (how[0] === 'lift') { const mid = (how[1] + how[2] - 1) / 2; out.push([mid, y], [mid, v]); }
    else if (how.length === 1 && v > y + 1) out.push([u, y]);
    else if (how.length > 1) out.push(v > y + 5 ? [u, y - 1] : [(x + u) / 2, Math.min(y, v) - 1.6]);
    out.push([u, v]); k = to;
  }
  return out;
}

module.exports = { FILE, GAME, room, shaft, lay, box, clash, badly, ground, rides, walk, towards, line, stroke, BESIDE, CLOSED, AWAY };
