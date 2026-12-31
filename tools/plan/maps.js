#!/usr/bin/env node
'use strict';
// The planner: makes the maps of the district, proves each of them, and keeps the best (docs/district.md has the rules and the file).
//   node tools/plan/maps.js make [100]    new maps: tries every road there is, chooses so many good and different ones, proves them, writes game/district/maps.json
//   node tools/plan/maps.js prove [7,12]  walks through the maps in the file once more, all or these: after every change of a room
//   node tools/plan/maps.js prove [7,12] --earn=tramwash    the same as she finds them while she still lacks a move: this room stands in place of the first small one
//   node tools/plan/maps.js plan FILE …   walks through a map laid by hand in a file of its own (--plan=FILE in the game), or through several in one file (game/district/areas.json). It need not look like ours, but everything else has to hold
//   node tools/plan/maps.js crossings     builds the crossings in the file anew and leaves the maps as they are: after a change of crossing.js
//   node tools/plan/maps.js list          a line for each map, and what the numbers come to
//   node tools/plan/maps.js lines 7,12    her way through these maps as strokes: draw.py asks for them
const fs = require('fs'), path = require('path'), { Worker, isMainThread, parentPort, workerData } = require('worker_threads');
const P = require('./plan2d.js'), { crossing, WIDE, STOREY, UP } = require('./crossing.js'), { explore } = require('../ways.js');

const LEFT = ['canal', 'roofs', 'bridge', 'market', 'steps'];                                          // these may be walked to the left as well
const FOLDED = ['decks', 'store', 'theatre', 'aquarium', 'cistern', 'palmhouse', 'ferry'];             // these can be a side way
const PLACES = [...LEFT, 'yard', ...FOLDED], SMALL = ['keys', 'shrine', 'band', 'arcade'];
const EARNED = ['tramwash'];                                                                           // where she earns a move: it can stand in for any small room
const WATER = ['canal', 'ferry', 'cistern', 'bridge'], ROOFS = ['roofs', 'steps', 'palmhouse', 'theatre'];   // rather low, rather high
const HIGH = { park: [3, 4, 5, 6, 7], tank: [3, 4, 5, 6, 7] };                                         // storeys. A parking tower only goes up, a tank house only down
const WAYS = [[1, -1, 1, 1], [1, 1, -1, 1], [1, -1, -1, 1]];                                           // P1 to P4: 1 to the right, -1 to the left
const RISE = 12, SECS = [60, 110], CPUS = 2, FLOOR = 3.6;                                             // FLOOR: a map so much worse than the best of its shape is not looked at

const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), grow = (v, a, b) => clamp((v - a) / (b - a)), sum = l => l.reduce((a, b) => a + b, 0);
const base = name => (name || '').replace('~', '');

// ------------------------------------------------------------------ what the planner knows about the pieces
/** How long she needs through a room alone, from one door to another. */
function secs(r, a, z) {
  const g = P.ground([Object.assign(r, { x: 0, y: 0 })], r.doors.map((_, k) => [0, k, 0, k])), e = explore(g, [a], P.rides(g));
  return P.line(e, P.towards(e, z), a).secs;
}
function pieces() {
  const V = [], door = (r, k) => [r.doors[k][0] ? r.w - 1 : 0, r.doors[k][1]];
  for (const name of PLACES.flatMap(n => [n, n + '~'])) {
    const r = P.room(name);
    V.push({ name, base: base(name), w: r.w, L: r.doors[0][1], R: r.doors[1][1], top: r.top, bottom: r.bottom, right: secs(r, door(r, 0), door(r, 1)), left: LEFT.includes(base(name)) ? secs(r, door(r, 1), door(r, 0)) : 0 });
  }
  const s = P.room('station'), f = P.room('platform'), k = P.room('keys');
  const C = Object.entries(HIGH).flatMap(([kind, all]) => all.map(n => {
    const r = P.shaft('', crossing({ kind, n, low: 0, high: 0, up: kind === 'park', sides: [[1, 1]] })), [a, b] = ['in', 'on'].map(q => r.doors.findIndex(d => d[2] === q));
    return { kind, n, in: r.doors[a][1], on: r.doors[b][1], h: r.h, secs: secs(r, door(r, a), door(r, b)) };
  }));
  return { V, C, station: { w: s.w, R: s.doors[1][1], start: s.spawn, top: s.top, bottom: s.bottom, secs: secs(s, s.spawn, door(s, 1)) },
    platform: { w: f.w, L: f.doors[0][1], top: f.top, bottom: f.bottom, secs: secs(f, door(f, 0), [f.w - 6, f.doors[0][1]]) }, small: { w: k.w, L: k.doors[0][1], top: k.top, bottom: k.bottom } };
}

/** A box in the map: x, y, w and the rows t to b it covers itself, x0 to y1 with the columns it keeps free. */
const boxed = (x, y, w, top, bottom, left = P.BESIDE, right = P.BESIDE) => ({ x, y, w, t: y + top, b: y + bottom, x0: x - left, x1: x + w + right, y0: y + top, y1: y + bottom });
const clash = P.clash, free = (b, l, not) => { for (let i = 0; i < l.length; i++) if (i !== not && clash(b, l[i])) return false; return true; };

// ------------------------------------------------------------------ the roads
/** Every road that fits, begun with this place: calls found(road, seconds) for each. A road is a list of boxes: station, P1, X1, P2, X2, P3, X3, P4, platform. */
function roads(K, ways, first, found) {
  const lefts = K.V.filter(v => LEFT.includes(v.base)), S = K.station, F = K.platform, goal = S.start[1] - RISE;
  const step = (i, x, y, l, used, time) => {
    const right = ways[i] > 0;
    for (const v of i === 0 ? [first] : right ? K.V : lefts) {
      if (used.includes(v.base)) continue;
      const b = boxed(right ? x : x - v.w, y - (right ? v.L : v.R), v.w, v.top, v.bottom);
      if (!free(b, l, l.length - 1)) continue;
      Object.assign(b, { v, way: ways[i] });
      const ox = right ? b.x + v.w : b.x, oy = b.y + (right ? v.R : v.L), t = time + (right ? v.right : v.left);
      if (i === 3) {
        const all = [...l, b], f = boxed(ox, oy - F.L, F.w, F.top, F.bottom, P.BESIDE, P.AWAY); f.train = oy;
        if (oy <= goal && free(f, all, all.length - 1) && t + F.secs >= SECS[0] && t + F.secs <= SECS[1] && new Set(all.map(q => q.c?.kind)).size === 3) found([...all, f], t + F.secs);
        continue;
      }
      for (const c of K.C) {
        if (c.kind === 'park' && c.n > 6 && !(i === 2 && ways[1] < 0 && ways[2] < 0)) continue;       // seven storeys up only where the road has gone back through two places: it has to climb past both
        const q = boxed(right ? ox : ox - WIDE, oy - c.in, WIDE, 0, c.h);
        if (!free(q, l, -1)) continue;
        Object.assign(q, { c, from: right ? 0 : 1, to: ways[i + 1] > 0 ? 1 : 0 });
        step(i + 1, q.to ? q.x + WIDE : q.x, q.y + c.on, [...l, b, q], [...used, v.base], t + c.secs);
      }
    }
  };
  step(0, S.w, S.R, [boxed(0, 0, S.w, S.top, S.bottom)], [], S.secs);
}

// ------------------------------------------------------------------ the side ways
/** All that can hang at one crossing of a road: small rooms on both sides, whole places only on the right, with a small room behind them. */
function hangers(K, road, i) {
  const q = road[i], { c } = q, M = K.small, used = road.map(b => b.v?.base), small = [], big = [], levels = [];
  for (let k = 1; k < c.n; k++) levels.push([k, 0], [k, 1]);
  if (c.kind === 'tank') levels.push([c.n, 1 - q.from]);                 // straight across the hole in the roof
  for (const [k, side] of levels) {
    const y = q.y + (c.n - k) * STOREY + UP, x = side ? q.x + WIDE : q.x - M.w, b = boxed(x, y - M.L, M.w, M.top, M.bottom, side ? P.BESIDE : P.CLOSED, side ? P.CLOSED : P.BESIDE);
    if (free(b, road, i)) small.push(Object.assign(b, { k, side, i }));
    if (side) for (const v of K.V) if (FOLDED.includes(v.base) && !used.includes(v.base)) {
      const a = boxed(x, y - v.L, v.w, v.top, v.bottom); if (!free(a, road, i)) continue;
      const e = boxed(x + v.w, a.y + v.R - M.L, M.w, M.top, M.bottom, P.BESIDE, P.CLOSED); if (free(e, road, i)) big.push(Object.assign(a, { v, k, side, i, end: e }));
    }
  }
  return { small, big };
}

// ------------------------------------------------------------------ what makes a good one
const KIND = { canal: 'water', ferry: 'water', cistern: 'water', bridge: 'water', aquarium: 'water', roofs: 'roof', steps: 'roof', theatre: 'hall', store: 'hall', palmhouse: 'hall', decks: 'street', market: 'street', yard: 'street' };
/** How good a road is by itself. */
function judgeRoad(l, time) {
  const run = l.filter(b => !b.c), x0 = Math.min(...run.map(b => b.x)), x1 = Math.max(...run.map(b => b.x + b.w)), n = l.filter(b => b.c).map(b => b.c.n);
  const far = Math.hypot(l[8].x + 26, 1.6 * (l[8].train - 17)); let gaps = 0, pairs = 0;
  for (let x = x0 + 2; x < x1; x += 4) {                                 // where the road lies over itself, and how close
    const over = run.filter(b => x >= b.x && x < b.x + b.w).sort((a, b) => a.t - b.t);
    for (let i = 1; i < over.length; i++) { gaps += over[i].t - over[i - 1].b; pairs++; }
  }
  return {
    winds: 2.5 * grow(sum(run.map(b => b.w)) / (x1 - x0), 1.05, 1.65),
    near: 1.5 * (1 - grow(pairs ? gaps / pairs : 40, 2, 26)),
    tall: -sum(n.map(q => ({ 6: 0.6, 7: 1.6 }[q] || 0))) + 0.3 * (new Set(n).size - 1),
    far: 1.5 * grow(far, 60, 170) - 4 * (1 - grow(far, 60, 100)),          // never a train right beside the start
    time: 1.2 * (1 - Math.abs(clamp(time, 70, 95) - time) / 10),
    pace: -0.4 * [1, 3, 5].filter(i => KIND[l[i].v.base] === KIND[l[i + 2].v.base]).length,
  };
}
/** What the side ways add to it. The great one is best climbed on the way in: then the way back out is a few long drops. */
function judgeAll(l, big, two) {
  const all = [...l, big, big.end, ...two], x0 = Math.min(...all.map(b => b.x)), x1 = Math.max(...all.map(b => b.x + b.w)), t = Math.min(...all.map(b => b.t)), b = Math.max(...all.map(b => b.b)), high = q => clamp((b - (q.t + q.b) / 2) / (b - t));
  const great = [...l.filter(q => q.v), big], wet = great.filter(q => WATER.includes(q.v.base)), airy = great.filter(q => ROOFS.includes(q.v.base));
  const wrong = 4 * sum(wet.map(q => grow(high(q), 0.45, 0.75))) + 2 * sum(airy.map(q => grow(1 - high(q), 0.5, 0.85))) + 1.2 * sum(wet.map(q => airy.filter(r => high(r) < high(q)).length));       // water high up, roofs far down, water over roofs
  const door = q => { const { c } = l[q.i]; return c.kind === 'park' || q.k === c.n ? 1 : q.k === c.n - 1 || q.k === 1 ? 0.6 : 0; };       // a side door one sees on the way: the lift stops at it, or it lies across the roof
  return {
    fill: 4 * grow(sum(all.map(q => q.w * (q.b - q.t))) / ((x1 - x0) * (b - t)), 0.35, 0.65), shape: -1.5 * grow((x1 - x0) / (b - t), 3.6, 5.5),
    place: -wrong, prize: big.v.R < big.v.L ? 0.8 : 0, door: sum([big, ...two].map(door)) / 3,
  };
}

/** The best side ways for a road, for each place that can hang there: calls found(map) for each. */
function dressed(K, l, time, found) {
  const H = [2, 4, 6].map(i => hangers(K, l, i)), best = {}; let road = null;
  for (let a = 0; a < 3; a++) {
    const [b, c] = [0, 1, 2].filter(z => z !== a); if (!H[a].big.length || !H[b].small.length || !H[c].small.length) continue;
    road = road || judgeRoad(l, time);
    for (const p of H[a].big) for (const q of H[b].small) {
      if (clash(p, q) || clash(p.end, q)) continue;
      for (const r of H[c].small) {
        if (clash(p, r) || clash(p.end, r) || clash(q, r)) continue;
        const j = { ...road, ...judgeAll(l, p, [q, r]) }, v = sum(Object.values(j)), k = p.v.base + a;
        if (!(best[k]?.v >= v)) best[k] = { v, j, l, time, big: p, two: [q, r] };
      }
    }
  }
  for (const m of Object.values(best)) found(m);
}

// ------------------------------------------------------------------ the file
/** A crossing has a name that says what it is: how high, on which side the road comes in and goes on, and where the side way opens. */
const keyOf = (q, h) => `${q.c.kind}${q.c.n}_${'lr'[q.from]}${'lr'[q.to]}_${h.k}${'lr'[h.side]}`;
function keyed(key) {
  const [, kind, n, a, b, k, s] = key.match(/^(\D+)(\d)_(.)(.)_(\d)(.)$/), [from, to, side] = [a, b, s].map(c => 'lr'.indexOf(c));
  return { kind, n: +n, from, to, k: +k, side };
}
function shaftOf(key) { const { kind, n, from, to, k, side } = keyed(key), up = kind === 'park'; return crossing({ kind, n, low: up ? from : to, high: up ? to : from, up, sides: [[k, side]] }); }
const shafts = maps => Object.fromEntries([...new Set(maps.flatMap(m => m.rooms.filter(e => e.cross).map(e => e.cross)))].sort().map(k => [k, shaftOf(k)]));

/** A map in short is { names: P1 to P4 and the place beside the road, cross: the three crossings, at: which of them that place hangs at }. All else follows: the same boxes again. */
function laid(K, { names, cross, at }) {
  const V = names.map(n => K.V.find(v => v.name === n)), S = K.station, F = K.platform, M = K.small, l = [boxed(0, 0, S.w, S.top, S.bottom)], two = []; let x = S.w, y = S.R, way = 1, big;
  for (let i = 0; i < 4; i++) {
    const v = V[i], b = Object.assign(boxed(way > 0 ? x : x - v.w, y - (way > 0 ? v.L : v.R), v.w, v.top, v.bottom), { v, way }); l.push(b);
    x = way > 0 ? b.x + b.w : b.x; y = b.y + (way > 0 ? v.R : v.L); if (i === 3) break;
    const { kind, n, from, to, k, side } = keyed(cross[i]), c = K.C.find(q => q.kind === kind && q.n === n), q = Object.assign(boxed(from ? x - WIDE : x, y - c.in, WIDE, 0, c.h), { c, from, to }), u = side ? q.x + WIDE : q.x - M.w, w = q.y + (n - k) * STOREY + UP;
    l.push(q); way = to ? 1 : -1; x = to ? q.x + WIDE : q.x; y = q.y + c.on;
    if (i + 1 === at) { const a = boxed(u, w - V[4].L, V[4].w, V[4].top, V[4].bottom); big = Object.assign(a, { v: V[4], k, side, i: l.length - 1, end: boxed(u + V[4].w, a.y + V[4].R - M.L, M.w, M.top, M.bottom) }); }
    else two.push(Object.assign(boxed(u, w - M.L, M.w, M.top, M.bottom), { k, side, i: l.length - 1 }));
  }
  return { l: [...l, Object.assign(boxed(x, y - F.L, F.w, F.top, F.bottom), { train: y })], big, two };
}

/** A map as the game reads it. Which small room lies where is settled later: see named. */
function written({ l, big, two }) {
  const rooms = [], links = [], small = [...SMALL], put = e => rooms.push(e) - 1, link = (a, da, b, db, what, way) => links.push([a, da, b, db, what, way]);
  let last = put({ name: 'station', x: 0, y: 0, role: 'road', step: 0 }), out = 1, way = 1;
  l.forEach((q, i) => {
    if (q.c) {                                                          // a crossing, and what hangs at it
      const h = [big, ...two].find(b => b.i === i), key = keyOf(q, h), step = i / 2 + 0.5, D = shaftOf(key).doors, door = what => D.findIndex(d => d[2] === what);
      const me = put({ cross: key, x: q.x, y: q.y, role: 'cross', step });
      link(last, out, me, door('in'), 'road', way);
      if (h === big) {
        const p = put({ name: h.v.name, x: h.x, y: h.y, role: 'side', step }); link(me, door('side'), p, 0, 'side', 1);
        link(p, 1, put({ name: small.pop(), x: h.end.x, y: h.end.y, role: 'find', step, big: true }), 0, 'side', 1);
      } else link(me, door('side'), put({ name: small.pop() + (h.side ? '' : '~'), x: h.x, y: h.y, role: 'find', step }), h.side ? 0 : 1, 'side', h.side ? 1 : -1);
      last = me; out = door('on'); way = q.to ? 1 : -1;
    } else if (q.v) { const p = put({ name: q.v.name, x: q.x, y: q.y, role: 'road', step: (i + 1) / 2 }); link(last, out, p, q.way > 0 ? 0 : 1, 'road', q.way); last = p; out = q.way > 0 ? 1 : 0; way = q.way; }
    else if (i) link(last, out, put({ name: 'platform', x: q.x, y: q.y, role: 'train', step: 5 }), 0, 'road', 1);
  });
  const all = [...l, big, big.end, ...two], x = Math.min(...all.map(b => b.x)), y = Math.floor(Math.min(...all.map(b => b.t))) - 2;
  for (const e of rooms) { e.x -= x; e.y -= y; }
  return { id: 0, wide: Math.max(...all.map(b => b.x + b.w)) - x, high: Math.ceil(Math.max(...all.map(b => b.b))) - y, rooms, links };
}

/** The three small rooms get their names: the lost keys at a parking tower, the shrine under the open sky, the band and the arcade low down. had: how often each is there already. */
function named(map, crossings, had) {
  const R = P.lay(map, crossings), t = Math.min(...R.map(r => r.y + r.top)), b = Math.max(...R.map(r => r.y + r.bottom)), F = map.rooms.map((e, i) => i).filter(i => map.rooms[i].role === 'find');
  const like = (n, i) => {
    const r = R[i], from = R[map.links.find(l => l[2] === i)[0]], low = (r.y + 7 - t) / (b - t), sky = !R.some(o => o !== r && o.x < r.x + r.w && r.x < o.x + o.w && o.y < r.y);
    return (n === 'keys' ? (/^park/.test(from.name) ? 1.5 : 0) : n === 'shrine' ? (sky ? 0.9 : 0) + 1 - low : 0.9 * low + (sky ? 0 : 0.2)) - 0.03 * (had[n] || 0);
  };
  let best = null;
  for (const a of SMALL) for (const c of SMALL) for (const d of SMALL) if (a !== c && a !== d && c !== d) { const v = like(a, F[0]) + like(c, F[1]) + like(d, F[2]); if (!best || v > best.v) best = { v, names: [a, c, d] }; }
  F.forEach((i, k) => { const e = map.rooms[i]; e.name = best.names[k] + (e.name.endsWith('~') ? '~' : ''); had[best.names[k]] = (had[best.names[k]] || 0) + 1; });
}

// ------------------------------------------------------------------ the choice
/** The great places of a map by what they do in it: P1 to P4, and the one beside the road. */
const parts = map => { const q = map.rooms.filter(e => e.name && ['road', 'side'].includes(e.role) && e.name !== 'station'); return [...q.filter(e => e.role === 'road'), ...q.filter(e => e.role === 'side')]; };
/** What there should not be too much of: [what, how many of a hundred maps may have it before it begins to cost, how much it costs]. */
function features(e) {
  const out = [['way ' + e.way, [40, 40, 24][e.way], 2.5], [`great side way at ${e.way} ${e.at}`, e.way ? 40 : 21, 6]], b = e.names.map(base);
  b.forEach((n, i) => out.push([i + n, i === 4 ? 16 : (i === 1 && e.way !== 1) || (i === 2 && e.way !== 0) ? 18 : 10, 1], [n, 38, 1.5]));
  for (const n of e.names) out.push(['as ' + n, 18, 2]);                 // both ways round
  e.cross.forEach((c, i) => out.push([i + c.split('_')[0], 14, 1], [c, 7, 0.5]));
  return out;
}
/** So many maps, good ones, and different: first the best, then each time what adds the most; then again and again one is taken out and the best for its place put in.
 *  No two of them have more than two of their five great places at the same spot of the road, and never more than three in common at all. */
function choose(pool, n) {
  const top = {}; for (const e of pool) top[e.way] = Math.max(top[e.way] || 0, e.v); pool = pool.filter(e => e.v > top[e.way] - FLOOR);
  const N = pool.length, B = [0, 1, 2, 3, 4].map(i => Uint8Array.from(pool, e => PLACES.indexOf(base(e.names[i])))), road = Uint16Array.from(pool, (_, q) => B.slice(0, 4).reduce((m, l) => m | 1 << l[q], 0)), against = new Int16Array(N), inside = new Uint8Array(N), picked = [];
  const ids = new Map(), F = pool.map(e => Uint16Array.from(features(e), ([w, most, dear]) => { if (!ids.has(w)) ids.set(w, { nr: ids.size, had: 0, most: most * n / 100, dear }); return ids.get(w).nr; })), all = [...ids.values()], cost = new Float64Array(all.length);
  const bits = v => { let c = 0; for (; v; v &= v - 1) c++; return c; }, price = f => { cost[f] = all[f].dear * Math.max(0, (all[f].had + 1) / all[f].most - 0.55) ** 2; }; all.forEach((_, f) => price(f));
  const put = (i, d) => {
    inside[i] = d > 0 ? 1 : 0; for (const f of F[i]) { all[f].had += d; price(f); }
    const [a, b, c, e, s] = B.map(l => l[i]), [P1, P2, P3, P4, S] = B, r = road[i];
    for (let q = 0; q < N; q++) { const z = S[q] === s ? 1 : 0; if ((P1[q] === a) + (P2[q] === b) + (P3[q] === c) + (P4[q] === e) + z > 2 || bits(road[q] & r) + z > 3) against[q] += d; }
  };
  const next = () => { let best = -1, v = -Infinity; for (let i = 0; i < N; i++) if (!inside[i] && !against[i]) { let w = pool[i].v; for (const f of F[i]) w -= cost[f]; if (w > v) { v = w; best = i; } } return best; };
  while (picked.length < n) { const i = next(); if (i < 0) break; put(i, 1); picked.push(i); }
  for (let round = 0, moved = 1; round < 15 && moved; round++) {
    moved = 0;
    for (let q = 0; q < picked.length; q++) { const was = picked[q]; put(was, -1); const i = next(); if (i !== was) moved++; put(i, 1); picked[q] = i; }
    for (let i; picked.length < n && (i = next()) >= 0;) { put(i, 1); picked.push(i); moved++; }
  }
  return picked.map(i => pool[i]);
}
/** In the file neighbours have little in common. */
function mixed(list) {
  const out = [], todo = [...list].sort((a, b) => b.v - a.v), common = (a, b) => { const p = a.names.map(base), q = b.names.map(base); return (a.way === b.way ? 1.5 : 0) + sum(p.map((n, i) => q[i] === n ? 1.5 : q.includes(n) ? 1 : 0)); };
  while (todo.length) { const v = todo.map((e, i) => sum(out.slice(-3).map((o, k, l) => common(e, o) / (l.length - k))) - 0.12 * e.v + 0.002 * i); out.push(...todo.splice(v.indexOf(Math.min(...v)), 1)); }
  return out;
}

// ------------------------------------------------------------------ the proof
/** Does a map keep the rules? It looks only at what the file says, not at how it was made. */
function rules(map, crossings) {
  const out = [], R = map.rooms, names = R.map(e => base(e.name)), count = r => R.filter(e => e.role === r).length, X = R.filter(e => e.cross).map(e => crossings[e.cross]);
  const road = R.map((e, i) => i).filter(i => R[i].role === 'road' && names[i] !== 'station'), into = i => map.links.find(l => l[2] === i);
  if (R[0].name !== 'station' || road.length !== 4 || X.length !== 3 || count('side') !== 1 || count('find') !== 3 || R[R.length - 1].name !== 'platform') return ['it has other parts than it should'];
  if (new Set(names.filter(Boolean)).size !== names.filter(Boolean).length) out.push('a place comes twice');
  if (!X.some(c => c.kind === 'park') || !X.some(c => c.kind === 'tank')) out.push('one kind of crossing is missing');
  for (const c of X) if (!HIGH[c.kind].includes(c.storeys) || c.up !== (c.kind === 'park') || c.doors.filter(d => d[2] === 'side').length !== 1) out.push(`the crossing ${c.kind} ${c.storeys} is none of ours`);
  for (const i of road) { const way = into(i)[5]; if (way < 0 && !LEFT.includes(names[i])) out.push(`${names[i]} is walked against its arrows`); if ((into(i)[3] === 0) !== (way > 0)) out.push(`the way through ${names[i]} is not the one the file says`); }
  if (into(road[0])[5] < 0 || into(road[3])[5] < 0 || road.slice(1, 3).every(i => into(i)[5] > 0)) out.push('the road does not turn back where it should');
  const s = R.findIndex(e => e.role === 'side'), e = map.links.find(l => l[0] === s);
  if (!FOLDED.includes(names[s]) || into(s)[3] !== 0 || into(s)[5] !== 1 || !e || e[1] !== 1 || !R[e[2]].big) out.push('the great side way is not as it should be');
  if (R.some(q => q.role === 'find' && ![...SMALL, ...EARNED].includes(base(q.name)))) out.push('a find lies in no small room');
  return out;
}

/** The same map while she still lacks a move: in place of the first small room of the road that has no big find stands the one where she earns it (game/src/run.gd). */
function earning(map, name) {
  const small = map.rooms.filter(e => e.role === 'find' && !e.big).sort((a, b) => a.step - b.step)[0]; if (!small) return map;
  return { ...map, rooms: map.rooms.map(e => e === small ? { ...e, name: name + (e.name.endsWith('~') ? '~' : '') } : e) };
}

/** What the low holes of a map add: she gets in and out of every one with the slide, and only what lies behind them is new. */
function lowly(map, crossings, without) {
  const { e, g, R, train, dens } = P.walk(map, crossings, true), wrong = [], T = P.towards(e, train), more = [...e.seen].filter(([k]) => !without.seen.has(k));
  for (const [a, b, row] of g.low) for (const x of [a - 1, b]) if (!e.seen.has(e.key(x, row))) wrong.push(`with the slide she does not get to ${x},${row} beside a low hole`);
  for (const [k, p] of more) { if (!T.cost.has(k)) wrong.push(`behind a low hole she is stuck at ${p}`); if (!R[g.owner(p[0], p[1] - 1)]?.low?.length) wrong.push(`with the slide she gets to ${p}, where no low hole is`); }
  for (const [a, b, row] of g.low) if (without.seen.has(e.key(a - 1, row)) && without.seen.has(e.key(b, row))) wrong.push(`the low hole at ${a},${row} is no closed way`);
  for (const [x, y] of dens) if (!e.seen.has(e.key(x, y))) wrong.push(`she cannot get to the find behind a low hole at ${x},${y}`);
  return { wrong, more: more.length };
}

/** Walks through a whole map: every place she can get to, from there to the train, and to every find. As if she had no slide: nothing of that may need it. ours: it has to keep to the rules of the planner. */
function prove(map, crossings, ours = true) {
  const t0 = Date.now(), m = P.walk(map, crossings, false), { e, g, R } = m, wrong = [...(ours ? rules(map, crossings) : []), ...P.badly(R, map.links)], joints = new Set(map.links.flatMap(([a, , b]) => [a + ',' + b, b + ',' + a]));
  const there = e.seen.has(e.key(...m.train)), T = there && P.towards(e, m.train), road = there && P.line(e, T, m.begin);
  if (!there) wrong.push('she cannot get to the train');
  else if (ours && (road.secs < SECS[0] || road.secs > SECS[1])) wrong.push(`the road takes ${road.secs.toFixed(1)} seconds`);
  if (ours && m.train[1] > m.begin[1] - RISE) wrong.push('the train is not up');
  const stuck = there ? [...e.seen].filter(([k]) => !T.cost.has(k)).map(([, p]) => p) : [];
  if (stuck.length) wrong.push(`no way to the train from ${stuck.length} spots, such as ${stuck.slice(0, 4).join(' ')}`);
  for (const [x, y] of m.finds) if (!e.seen.has(e.key(x, y))) wrong.push(`she cannot get to the find at ${x},${y}`);
  const in_ = p => g.owner(p[0], p[1] - 1);                              // from room to room only through a door that both have
  for (const [k, l] of e.into) for (const [from] of l) { const a = in_(from), b = in_(e.seen.get(k)); if (a !== b && !joints.has(a + ',' + b)) wrong.push(`from ${R[a]?.name} she gets into ${R[b]?.name}, past the doors, at ${from}`); }
  for (const p of e.seen.values()) { const r = R[in_(p)]; if (!r || p[1] < r.y) { wrong.push(`she stands on top of something at ${p}`); break; } }
  const low = g.low.length ? lowly(map, crossings, e) : { wrong: [], more: 0 }; wrong.push(...low.wrong);
  return { id: map.id, wrong: [...new Set(wrong)], secs: road?.secs, spots: e.seen.size, low: low.more, ms: Date.now() - t0 };
}

/** Her way through a map as strokes: the road, and every side way from the spot on the road that is nearest to it. */
function lines(map, crossings) {
  const { e, begin, train, finds } = P.walk(map, crossings), T = P.towards(e, train), road = P.line(e, T, begin);
  const sides = finds.map(f => { const t = P.towards(e, f), far = p => t.cost.get(e.key(...p)); return P.stroke(e, t, road.line.reduce((a, p) => far(p) < far(a) ? p : a)); });
  return { id: map.id, secs: road.secs, road: P.stroke(e, T, begin), sides };
}

// ------------------------------------------------------------------ the work, on as many processors as it may use
const WORK = {
  /** Every road that begins with one place: for each row of places, and each way to turn them round, the best map there is, if it is about as good as the best of that row. */
  seek({ way, first }, { K }) {
    const rows = new Map(); let fits = 0, full = 0;
    roads(K, WAYS[way], K.V[first], (l, time) => { fits++; dressed(K, l, time, m => {
      full++; const v = [...[1, 3, 5, 7].map(i => l[i].v), m.big.v], row = v.map(q => q.base).join() + m.big.i, names = v.map(q => q.name).join(); if (!rows.has(row)) rows.set(row, new Map());
      const best = rows.get(row); if (!(best.get(names)?.v >= m.v)) best.set(names, m); }); });
    const maps = [...rows.values()].flatMap(r => { const l = [...r.entries()], top = Math.max(...l.map(q => q[1].v)); return l.filter(q => q[1].v > top - 1.5); });
    return { fits, full, maps: maps.map(([names, m]) => ({ v: m.v, way, at: m.big.i / 2, names: names.split(','), cross: [2, 4, 6].map(i => keyOf(m.l[i], [m.big, ...m.two].find(b => b.i === i))) })) };
  },
  prove: (m, { crossings, ours }) => prove(m, crossings, ours !== false),
  lines: (m, { crossings }) => lines(m, crossings),
};
function all(what, jobs, given, done = () => {}) {
  return new Promise((yes, no) => {
    const out = [], todo = jobs.map((j, i) => [i, j]); let busy = Math.min(CPUS, todo.length); if (!busy) yes(out);
    for (let i = busy; i > 0; i--) {
      const w = new Worker(__filename, { workerData: { what, given } }), next = () => { const j = todo.shift(); if (j) w.postMessage(j); else { w.terminate(); if (!--busy) yes(out); } };
      w.on('message', ([k, r]) => { out[k] = r; done(r, k); next(); }); w.on('error', no); next();
    }
  });
}
if (!isMainThread) parentPort.on('message', ([i, job]) => parentPort.postMessage([i, WORK[workerData.what](job, workerData.given)]));

// ------------------------------------------------------------------ what it can be told to do
/** What the maps in a file come to. */
function numbers(maps, crossings) {
  const tally = l => { const c = {}; for (const k of l) c[k] = (c[k] || 0) + 1; return Object.entries(c).sort((a, b) => a[0] < b[0] ? -1 : 1).map(([k, n]) => `${k} ${n}`).join(', '); }, B = maps.map(m => parts(m).map(e => base(e.name)));
  const X = maps.map(m => m.rooms.filter(e => e.cross).map(e => e.cross.split('_')[0])), pairs = []; B.forEach((a, i) => { for (let k = 0; k < i; k++) pairs.push([sum(a.map((n, q) => n === B[k][q] ? 1 : 0)), a.slice(0, 4).filter(n => B[k].slice(0, 4).includes(n)).length + (a[4] === B[k][4] ? 1 : 0)]); });
  const lie = m => { const R = P.lay(m, crossings), t = Math.min(...R.map(r => r.y + r.top)), b = Math.max(...R.map(r => r.y + r.bottom)); return R.filter(r => PLACES.includes(base(r.name))).map(r => [base(r.name), (b - r.y - r.h / 2) / (b - t)]); }, high = maps.flatMap(lie);
  return [`places on the road: ${tally(B.flatMap(b => b.slice(0, 4)))}`, `places beside it: ${tally(B.map(b => b[4]))}`, `both ways round: ${tally(maps.flatMap(m => parts(m).map(e => e.name)))}`, `small rooms: ${tally(maps.flatMap(m => m.rooms.filter(e => e.role === 'find').map(e => base(e.name))))}`,
    `shapes: ${tally(X.map(x => x.map(k => k[0] === 'p' ? 'up' : 'down').join(' ')))}`, `crossings: ${tally(X.flat())}`, `the first one: ${tally(X.map(x => x[0]))}`, `the great side way hangs at crossing: ${tally(maps.map(m => m.rooms.filter(e => e.cross).findIndex(e => e.step === m.rooms.find(q => q.role === 'side').step) + 1))}`,
    `how high the places lie, 0 the lowest, 1 the highest point of a map: ${PLACES.map(n => { const l = high.filter(q => q[0] === n); return n + ' ' + (sum(l.map(q => q[1])) / l.length).toFixed(2); }).join(', ')}`,
    `two maps have at most ${Math.max(...pairs.map(p => p[0]))} of 5 great places at the same spot (${tally(pairs.map(p => p[0]))}), at most ${Math.max(...pairs.map(p => p[1]))} in common (${tally(pairs.map(p => p[1]))})`,
    `size: ${Math.min(...maps.map(m => m.wide))} to ${Math.max(...maps.map(m => m.wide))} wide, ${Math.min(...maps.map(m => m.high))} to ${Math.max(...maps.map(m => m.high))} high, ${Object.keys(crossings).length} different crossings`].join('\n');
}
const said = r => `${String(r.id).padStart(4)}  ${r.wrong.length ? 'NOT GOOD: ' + r.wrong.join('; ') : 'good'}  ${r.secs?.toFixed(0)} seconds, ${r.spots} spots${r.low ? ` and ${r.low} with the slide` : ""}, looked at in ${r.ms} ms`;
const book = () => JSON.parse(fs.readFileSync(P.FILE));

async function make(n) {
  const t0 = Date.now(), K = pieces(), jobs = WAYS.flatMap((_, way) => K.V.map((_, first) => ({ way, first }))), pool = [], spoiled = new Set(); let fits = 0, full = 0;
  await all('seek', jobs, { K }, r => { fits += r.fits; full += r.full; pool.push(...r.maps); });
  pool.sort((a, b) => b.v - a.v || (a.names.join() + a.cross.join() < b.names.join() + b.cross.join() ? -1 : 1));       // the same every time, whichever worker was first
  console.log(`${fits} roads fit, ${full} times a great side way can hang at one, ${pool.length} maps to choose from, ${((Date.now() - t0) / 1000).toFixed(0)} seconds`);
  const good = new Map(); let list;
  for (;;) {                                                            // choose, prove, and choose again without what did not hold
    list = choose(pool.filter(e => !spoiled.has(e)), n); const todo = list.filter(e => !good.has(e)); if (!todo.length) break;
    for (const e of todo) e.map = written(laid(K, e));
    const crossings = shafts(todo.map(e => e.map));
    for (const [i, r] of (await all('prove', todo.map(e => e.map), { crossings })).entries()) if (r.wrong.length) { spoiled.add(todo[i]); console.log('left out:', [...todo[i].names, ...todo[i].cross].join(' '), r.wrong.join('; ')); } else good.set(todo[i], r);
  }
  const had = {}; list = mixed(list); const crossings = shafts(list.map(e => e.map));
  list.forEach((e, i) => { e.map.id = i + 1; named(e.map, crossings, had); });
  fs.mkdirSync(path.dirname(P.FILE), { recursive: true });
  const text = JSON.stringify({ crossings, maps: list.map(e => e.map) }) + '\n', same = fs.existsSync(P.FILE) && fs.readFileSync(P.FILE, 'utf8') === text;
  fs.writeFileSync(P.FILE, text);
  console.log(`${list.length} maps chosen, ${good.size} walked through, ${(sum([...good.values()].map(r => r.ms)) / good.size / 1000).toFixed(1)} seconds each, the road ${Math.min(...list.map(e => good.get(e).secs)).toFixed(0)} to ${Math.max(...list.map(e => good.get(e).secs)).toFixed(0)} seconds, ${(fs.statSync(P.FILE).size / 1024).toFixed(0)} KB, all in ${((Date.now() - t0) / 1000).toFixed(0)} seconds`);
  console.log(numbers(list.map(e => e.map), crossings));
  const ways = path.join(P.GAME, 'tests/ways'), old = fs.existsSync(ways) ? fs.readdirSync(ways).filter(f => /^map_\d/.test(f)) : [];
  if (same) console.log('the same maps as before');
  else if (old.length) console.log(`${old.length} files in game/tests/ways belong to the maps before: write them again with way.js`);
}

async function main(args) {
  const earn = args.filter(a => a.startsWith('--earn=')).map(a => a.slice(7))[0], [what, arg, ...more] = args.filter(a => !a.startsWith('--'));
  const some = b => arg ? arg.split(',').map(i => b.maps.find(m => m.id === +i)).filter(Boolean) : b.maps;
  if (what === 'make') return make(+arg || 100);
  if (what === 'list') { const b = book(); for (const m of b.maps) console.log(String(m.id).padStart(4), `${m.wide} x ${m.high}`.padEnd(10), m.rooms.filter(e => e.role !== 'find' && e.name !== 'station' && e.name !== 'platform').map(e => e.cross ? e.cross.split('_')[0] : e.role === 'side' ? `(${e.name})` : e.name).join(' ')); console.log(numbers(b.maps, b.crossings)); return; }
  if (what === 'lines') { const b = book(); console.log(JSON.stringify(Object.fromEntries((await all('lines', some(b), { crossings: b.crossings })).map(r => [r.id, r])))); return; }
  if (what === 'crossings') { const b = book(); b.crossings = shafts(b.maps); fs.writeFileSync(P.FILE, JSON.stringify(b) + '\n'); console.log(`${Object.keys(b.crossings).length} crossings built anew. Now prove the maps`); return; }
  if (what === 'plan') {
    for (const f of [arg, ...more]) for (const m of [JSON.parse(fs.readFileSync(f))].flatMap(q => q.maps || q)) { const r = prove(m, m.crossings || book().crossings, false); console.log(f, m.id ?? '', r.wrong.length ? 'WRONG: ' + r.wrong.join('; ') : 'good', `the road takes ${r.secs?.toFixed(1)} seconds, ${r.spots} spots, ${r.low} more with the slide`); process.exitCode ||= +(r.wrong.length > 0); }
    return;
  }
  if (what !== 'prove') { console.log('make, prove, plan, crossings, list or lines: see the head of this file'); process.exit(2); }
  const b = book(), l = await all('prove', earn ? some(b).map(m => earning(m, earn)) : some(b), { crossings: b.crossings }, r => { if (arg || r.wrong.length) console.log(said(r)); }), bad = l.filter(r => r.wrong.length);
  console.log(`${l.length - bad.length} of ${l.length} maps are good, ${(sum(l.map(r => r.ms)) / l.length / 1000).toFixed(1)} seconds for each, the road takes ${Math.min(...l.map(r => r.secs)).toFixed(0)} to ${Math.max(...l.map(r => r.secs)).toFixed(0)} seconds`);
  process.exitCode = bad.length ? 1 : 0;
}

module.exports = { LEFT, FOLDED, PLACES, SMALL, WAYS, pieces, roads, hangers, dressed, judgeRoad, judgeAll, keyed, laid, written, named, choose, mixed, shaftOf, shafts, rules, earning, prove, lines, numbers, all, parts, base, book };
if (require.main === module && isMainThread) main(process.argv.slice(2));
