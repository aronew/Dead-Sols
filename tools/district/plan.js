#!/usr/bin/env node
'use strict';
// The planner of a district. It takes the tall rooms, puts four of them between the train she comes with and the one she leaves with, and decides which
// doors between them are open, where a shutter leads back, and where the treasure stands. It keeps a plan only if it is an adventure and nothing can trap her:
//   - she has to turn back at least once and go on at another height
//   - a shutter only opens from the side she reaches later, so it always leads back to where she has been
//   - from every place she can get to, there is a way to the train
//   node tools/district/plan.js [how many plans]     writes game/districts/market.json
//   node tools/district/plan.js --rooms              only its rooms anew: for a change that leaves the ground as it is. The plans stay, and stay proven
const fs = require('fs'), path = require('path'), { Worker, isMainThread, parentPort } = require('worker_threads');
const { drawn, DOORS } = require('./kit.js'), { study, load, names } = require('./check.js'), ends = require('./ends.js');
const HALLS = 4, OUT = path.join(__dirname, '../../game/districts/market.json');
const HUES = { stalls: 'a', lifthouse: 'b', flats: 'c', court: 'd', baths: 'e', scaffold: 'f' };

/** What the planner has to know about one version of a room, one way round. */
function facts(name, i, flip) {
  const room = load(name), m = drawn(room, room.versions[i], flip), s = study(m);
  if (s.wrong.length) return { id: `${name}-${i}${flip ? '~' : ''}`, wrong: s.wrong };
  const door = s.ports.map(p => s.e.key(...p));
  const chests = m.chests.map(([x, y], n) => { const at = s.e.key(x, y), go = s.e.quick([x, y]); return { n, y, to: s.ports.map(p => s.e.quick(p, at).time.get(at) ?? null), from: door.map(k => go.time.get(k) ?? null) }; });
  return { id: `${name}-${i}${flip ? '~' : ''}`, name, i, flip, reach: s.reach, pockets: s.pockets, chests, birds: perches(s, m) };
}

/** Where birds may sit: outside, on a floor five columns wide or more, away from everybody who waits there. */
function perches(s, m) {
  const out = [];
  for (let y = 5; y < m.h; y++) for (let x = 3; x < m.w - 3; x++) {
    let n = 0;
    while (x + n < m.w - 3 && s.r.cells[y][x + n] === 1 && m.zone[y - 1][x + n] !== 'i' && m.zone[y - 1][x + n] !== 'b' && [1, 2, 3].every(k => !s.r.cells[y - k][x + n]) && !s.r.slants[x + n].length) n++;
    if (n >= 5) { const at = x + n / 2; if (!m.spots.some(e => Math.abs(e.x - at) < 6 && Math.abs(e.y - y) < 3)) out.push([Math.round(at * 10) / 10, y, Math.min(5, 2 + Math.floor(n / 4))]); }
    x += n;
  }
  return out.filter((p, i) => i % Math.ceil(out.length / 4) === 0);
}

const rand = seed => { let a = seed >>> 0; return () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; };

// ------------------------------------------------------------------ one plan, seen from its doors
// a place: hall * 6 + side * 3 + height, right behind that door inside the hall
const SHUT = 0, OPEN = 1, FROM_RIGHT = 2, FROM_LEFT = 3;
function links(p) {
  const on = Array.from({ length: HALLS * 6 }, () => []), there = i => { const h = Math.floor(i / 6), side = Math.floor(i % 6 / 3), l = i % 3; return p.doors[h + side][l] !== SHUT; };
  for (let h = 0; h < HALLS; h++) for (let a = 0; a < 6; a++) if (there(h * 6 + a)) for (let b = 0; b < 6; b++) if (a !== b && there(h * 6 + b) && p.halls[h].reach[a][b] !== null) on[h * 6 + a].push([h * 6 + b, p.halls[h].reach[a][b]]);
  for (let j = 1; j < HALLS; j++) for (let l = 0; l < 3; l++) {
    const a = (j - 1) * 6 + 3 + l, b = j * 6 + l, s = p.doors[j][l];
    if (s === OPEN || s === FROM_LEFT) on[a].push([b, s === OPEN ? 24 : 40]);
    if (s === OPEN || s === FROM_RIGHT) on[b].push([a, s === OPEN ? 24 : 40]);
  }
  return { on, there };
}
function times(on, s) { const d = Array(on.length).fill(Infinity), by = Array(on.length).fill(-1), todo = new Set([s]); d[s] = 0; while (todo.size) { let k = -1; for (const q of todo) if (k < 0 || d[q] < d[k]) k = q; todo.delete(k); for (const [n, t] of on[k]) if (d[k] + t < d[n]) { d[n] = d[k] + t; by[n] = k; todo.add(n); } } return { d, by }; }
const back = on => { const out = on.map(() => []); on.forEach((l, a) => l.forEach(([b, t]) => out[b].push([a, t]))); return out; };

/** Is this plan an adventure? Returns what it is like, or null. */
function judge(p) {
  const { on, there } = links(p), from = p.start, goal = (HALLS - 1) * 6 + 3 + p.end;
  const { d, by } = times(on, from); if (d[goal] === Infinity || d[goal] < 32 * 60) return null;
  const { d: b } = times(back(on), goal), in_ = i => d[i] < Infinity;
  for (let i = 0; i < d.length; i++) if (in_(i) && b[i] === Infinity) return null;
  for (let h = 0; h < HALLS; h++) for (const [a, c] of p.halls[h].pockets) {                        // and from all places between the doors
    let gets = false, leads = false;
    for (let k = 0; k < 6; k++) { const i = h * 6 + k; if (!there(i)) continue; if (a >> k & 1 && in_(i)) gets = true; if (c >> k & 1 && b[i] < Infinity) leads = true; }
    if (gets && !leads) return null;
  }
  // ---- the quickest way, and how often it turns back
  const way = [goal]; while (way[0] !== from) way.unshift(by[way[0]]);
  let left = 0; const heights = new Set();
  for (let i = 0; i < way.length; i++) { heights.add(way[i] % 3); if (i && Math.floor(way[i] / 6) < Math.floor(way[i - 1] / 6)) left++; }
  if (left < 1 || left > 2 || heights.size < 2) return null;
  const secs = d[goal] / 60; if (secs < 32 || secs > 85) return null;
  // ---- all three heights are part of it
  if ([0, 1, 2].some(l => { let n = 0; for (let i = 0; i < d.length; i++) if (i % 3 === l && in_(i)) n++; return n < 2; })) return null;
  let none = 0; for (let i = 0; i < d.length; i++) if (there(i) && !in_(i)) none++; if (none > 1) return null;
  // ---- shutters: whoever opens one has been on its other side before
  const plain = links({ ...p, doors: p.doors.map(r => r.map(s => s > OPEN ? SHUT : s)) }), before = times(plain.on, from).d;
  for (let j = 1; j < HALLS; j++) for (let l = 0; l < 3; l++) { const s = p.doors[j][l]; if (s <= OPEN) continue; const a = (j - 1) * 6 + 3 + l, c = j * 6 + l, [near, far] = s === FROM_LEFT ? [a, c] : [c, a];
    if (!(before[far] < Infinity) && !reaches(p, from, far, before)) return null; if (!(d[near] > d[far] + 420)) return null; }
  return { way, secs, left, heights: heights.size, d, b, there };
}
/** The far side of a shutter has a place behind a door that is shut without it: is it near a way she takes anyway? */
function reaches(p, from, far, before) { const h = Math.floor(far / 6), k = far % 6; for (let a = 0; a < 6; a++) if (before[h * 6 + a] < Infinity && p.halls[h].reach[a][k] !== null) return true; return false; }

function draw(r, all, start, end) {
  const pick = a => a[Math.floor(r() * a.length)], order = Object.keys(all); for (let i = order.length - 1; i > 0; i--) { const k = Math.floor(r() * (i + 1)); [order[i], order[k]] = [order[k], order[i]]; }
  const halls = order.slice(0, HALLS).map(n => pick(all[n]));
  const doors = [[0, 0, 0]]; doors[0][start] = OPEN;
  for (let j = 1; j < HALLS; j++) doors.push([0, 1, 2].map(() => r() < 0.5 ? OPEN : SHUT));
  doors.push([0, 0, 0]); doors[HALLS][end] = OPEN;
  return { halls, doors, start, end };
}

/** Puts shutters into walls that keep apart two places she gets to one long after the other: whoever opens one stands where she has been before. */
function shortcuts(p, r) {
  const { d } = times(links(p).on, p.start), can = [];
  for (let j = 1; j < HALLS; j++) for (let l = 0; l < 3; l++) {
    if (p.doors[j][l] !== SHUT) continue;
    const at = (h, side) => { let t = Infinity; for (let a = 0; a < 6; a++) { const q = p.halls[h].reach[a][side * 3 + l]; if (q !== null && d[h * 6 + a] + q < t) t = d[h * 6 + a] + q; } return t; };     // a door that is shut can be walked up to
    const a = at(j - 1, 1), b = at(j, 0);
    if (a < Infinity && b < Infinity && Math.abs(a - b) > 480) can.push([j, l, b > a ? FROM_RIGHT : FROM_LEFT]);
  }
  if (!can.length) return null;
  for (let i = can.length - 1; i > 0; i--) { const k = Math.floor(r() * (i + 1)); [can[i], can[k]] = [can[k], can[i]]; }
  const doors = p.doors.map(q => q.slice()); can.slice(0, 1 + Math.floor(r() * 3)).forEach(([j, l, s]) => { doors[j][l] = s; });
  return { ...p, doors };
}

/** Four or five chests: one in every hall if it can be, most of them off the way. */
function treasure(p, j, r) {
  const goal = j.d[(HALLS - 1) * 6 + 3 + p.end], list = [];
  p.halls.forEach((q, h) => q.chests.forEach(c => { let best = Infinity; for (let a = 0; a < 6; a++) for (let b = 0; b < 6; b++) if (c.to[a] !== null && c.from[b] !== null && j.there(h * 6 + a) && j.there(h * 6 + b)) best = Math.min(best, j.d[h * 6 + a] + c.to[a] + c.from[b] + j.b[h * 6 + b] - goal); if (best < Infinity) list.push({ h, n: c.n, more: best / 60, y: c.y, luck: r() }); }));
  if (list.length < 4) return null;
  const out = []; const take = c => { if (c && !out.includes(c)) out.push(c); };
  for (let h = 0; h < HALLS; h++) take(list.filter(c => c.h === h).sort((a, b) => (b.more > 1.5) - (a.more > 1.5) || a.luck - b.luck)[0]);
  take(list.filter(c => !out.includes(c) && c.more > 2.5).sort((a, b) => a.luck - b.luck)[0]);
  if (out.length < 4 || !out.some(c => c.more > 5)) return null;
  return out.sort((a, b) => a.h - b.h);
}

/** Draws plans with this beginning and this end until there are enough of them, or the time is up. */
function some({ all, start, end, seed, want, ms }) {
  const r = rand(seed), out = [], seen = new Set(), until = Date.now() + ms; let tries = 0;
  while (out.length < want && ((tries & 1023) || Date.now() < until)) {
    tries++;
    let p = draw(r, all, start, end); if (!judge(p)) continue;
    p = shortcuts(p, r); if (!p) continue;
    const j = judge(p); if (!j) continue;
    const id = p.halls.map(h => h.id) + '|' + p.doors.map(q => q.join('')); if (seen.has(id)) continue;
    const chests = treasure(p, j, r); if (!chests) continue;
    seen.add(id);
    out.push({ id, plan: { rooms: [`start-${p.start}`, ...p.halls.map(h => h.id), `end-${p.end}`], doors: p.doors.map(q => q.join('')), chests: chests.map(c => [c.h + 1, c.n]) }, secs: j.secs, left: j.left, heights: j.heights, gates: p.doors.flat().filter(q => q > OPEN).length,
      keys: [...p.halls.map((h, k) => `${h.name}@${k}`), ...p.halls.map(h => h.id), `left${j.left}`, p.halls.map(h => h.name).sort().join('+'), ...p.doors.slice(1, -1).map((q, k) => `${k}:${q.join('')}`)] });
  }
  return { out, tries };
}

/** Four of them work side by side. */
async function crew(jobs) {
  const out = []; await Promise.all([0, 1, 2, 3].map(() => new Promise((done, no) => { const w = new Worker(__filename), next = () => { if (jobs.length) w.postMessage(jobs.pop()); else { w.terminate(); done(); } }; w.on('message', q => { out.push(q); next(); }); w.on('error', no); next(); })));
  return out;
}

/** All versions of all rooms, both ways round, with what the planner has to know about them. */
async function survey(t0) {
  const jobs = [], all = {};
  for (const n of names()) load(n).versions.forEach((v, i) => { for (const f of [false, true]) jobs.push({ facts: [n, i, f] }); });
  for (const f of await crew(jobs)) if (f.wrong) console.log(`left out: ${f.id}: ${f.wrong[0]}`); else (all[f.name] = all[f.name] || []).push(f);
  for (const n in all) all[n].sort((a, b) => a.id < b.id ? -1 : 1);
  console.log(`${Object.values(all).flat().length} versions of ${Object.keys(all).length} rooms, ${((Date.now() - t0) / 1000).toFixed(0)} s`);
  return all;
}

/** The same as the game reads them. */
function written(all) {
  const rooms = {}; for (const l of [1, 2]) rooms[`start-${l}`] = ends.start(l); for (const l of [0, 1, 2]) rooms[`end-${l}`] = ends.end(l);
  for (const list of Object.values(all)) for (const f of list) { const room = load(f.name), m = drawn(room, room.versions[f.i], f.flip); rooms[f.id] = { hue: HUES[f.name] || 'a', w: m.w, h: m.h, grid: m.grid, zone: m.zone, lifts: m.lifts, spots: m.spots, chests: m.chests, water: m.water, birds: f.birds }; }
  return rooms;
}

/** The file with its rooms anew, unless the ground of one of them has changed: then its plans are worth nothing. */
async function again() {
  const old = JSON.parse(fs.readFileSync(OUT)), rooms = written(await survey(Date.now())), same = k => JSON.stringify([old.rooms[k].grid, old.rooms[k].lifts, old.rooms[k].chests, old.rooms[k].w]) === JSON.stringify([rooms[k].grid, rooms[k].lifts, rooms[k].chests, rooms[k].w]);
  const other = [...new Set([...Object.keys(old.rooms), ...Object.keys(rooms)])].filter(k => !old.rooms[k] || !rooms[k] || !same(k));
  if (other.length) { console.log(`The ground is not the same in ${other.join(', ')}: draw new plans, and prove them.`); process.exit(1); }
  const now = Object.keys(rooms).filter(k => JSON.stringify(old.rooms[k]) !== JSON.stringify(rooms[k]));
  fs.writeFileSync(OUT, JSON.stringify({ rooms, plans: old.plans }));
  console.log(now.length ? `written anew: ${now.join(', ')}` : 'nothing has changed');
}

async function main() {
  if (process.argv[2] === '--rooms') return again();
  const many = +process.argv[2] || 2000, t0 = Date.now(), all = await survey(t0);
  // ---- as many of them for every pair of ends
  const r = rand(20261224), pairs = [1, 2].flatMap(start => [0, 1, 2].map(end => [start, end])), chosen = [], pools = {}; let tries = 0, used = {};
  const drawnJobs = pairs.flatMap(([start, end]) => [0, 1].map(k => ({ some: { all, start, end, seed: 77 * start + 13 * end + 1009 * k + 5, want: many * 0.7, ms: 13000 } })));
  for (const q of await crew(drawnJobs)) { tries += q.tries; for (const c of q.out) { const id = c.plan.rooms[0] + c.plan.rooms.at(-1); (pools[id] = pools[id] || new Map()).set(c.id, c); } }
  // ---- the ones that make everything come up equally often
  for (const [id, map] of Object.entries(pools).sort()) {
    const pool = [...map.values()].sort((a, b) => a.id < b.id ? -1 : 1), n = Math.min(Math.ceil(many / pairs.length), pool.length); let left = n; used = {};
    console.log(`${id}: ${n} of ${pool.length}`);
    const cost = c => c.keys.reduce((q, k) => q + (used[k] || 0), 0);
    while (left) { let best = -1, low = Infinity; for (let k = 0; k < 160; k++) { const i = Math.floor(r() * pool.length); if (!pool[i]) continue; const c = cost(pool[i]); if (c < low) { low = c; best = i; } } if (best < 0) continue; const c = pool[best]; pool[best] = null; c.keys.forEach(k => { used[k] = (used[k] || 0) + 1; }); chosen.push(c); left--; }
  }
  used = {}; chosen.forEach(c => c.keys.forEach(k => { used[k] = (used[k] || 0) + 1; }));
  fs.mkdirSync(path.dirname(OUT), { recursive: true }); fs.writeFileSync(OUT, JSON.stringify({ rooms: written(all), plans: chosen.map(c => c.plan) }));
  const q = (f, k) => { const a = chosen.map(f).sort((x, y) => x - y); return a[Math.floor(k * (a.length - 1))].toFixed(0); };
  console.log(`${chosen.length} plans out of ${tries} drawn, ${((Date.now() - t0) / 1000).toFixed(0)} s. The quickest way takes ${q(c => c.secs, 0)} to ${q(c => c.secs, 1)} s of plain running, usually ${q(c => c.secs, 0.5)}. Turns back once: ${chosen.filter(c => c.left === 1).length}, twice: ${chosen.filter(c => c.left === 2).length}. Chests: ${q(c => c.plan.chests.length, 0)} to ${q(c => c.plan.chests.length, 1)}`);
  const show = t => Object.entries(used).filter(([k]) => t(k)).sort().map(([k, n]) => `${k} ${n}`).join('  ');
  console.log(show(k => k.includes('@'))); console.log(show(k => k.includes('-') && !k.includes('+'))); console.log(show(k => k.includes('+'))); console.log(`shortcuts: ${[1, 2, 3].map(n => `${n} in ${chosen.filter(c => c.gates === n).length}`).join(', ')}; file ${(fs.statSync(OUT).size / 1e6).toFixed(1)} MB`);
}
if (!isMainThread) parentPort.on('message', j => parentPort.postMessage(j.facts ? facts(...j.facts) : some(j.some)));
else if (require.main === module) main();
module.exports = { facts, judge, links, HALLS };
