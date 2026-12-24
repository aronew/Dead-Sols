#!/usr/bin/env node
'use strict';
// Walks through whole markets, joined as the game joins them: from the carriage she comes in to the one that takes her on, with the hero of tools/ways.js.
// From every place she can get to there has to be a way to the train, and to every chest there has to be one as well.
//   node tools/district/prove.js              all plans in game/districts/market.json (about a second and a half for each, four at a time)
//   node tools/district/prove.js 0-200        these
//   node tools/district/prove.js 5,17 folder  these, and writes down the next step from every place, for the test player: --bot=run --ways=folder --plan=17
//   node tools/district/prove.js --sieve=22   all, and leaves out of the file whatever is wrong, and every plan in which one fall costs more than 22 s of
//                                             running. It also writes down on how many lifts the quickest way takes her, and how long she is below at a time:
//                                             the game begins with a market that has a lift and does not keep her in the cellars for long
const fs = require('fs'), path = require('path'), { Worker, isMainThread, parentPort } = require('worker_threads');
const { join, walk } = require('./check.js'), { DOORS, HIGH } = require('./kit.js'), { slanted } = require('../ways.js');
const FILE = path.join(__dirname, '../../game/districts/market.json');

/** The market of a plan, as TallLevel builds it. */
function market(book, n) {
  const plan = book.plans[n], rooms = plan.rooms.map(id => ({ ...book.rooms[id] }));
  const doors = [[0, 0, 0], ...plan.doors.map(q => [...q].map(Number)), [0, 0, 0]].map(q => { const out = q.map(s => Math.min(s, 2)); out.from = q.map(s => s === 2 ? 1 : s === 3 ? -1 : 0); return out; });
  const r = join(rooms, doors), put = (x, y) => { r.grid[y] = r.grid[y].slice(0, x) + '#' + r.grid[y].slice(x + 1); };
  const a = rooms[0], z = rooms[rooms.length - 1], za = r.at[rooms.length - 1], long = z.train[3];             // the two carriages have a roof and an end
  for (let x = 1; x < a.train[0]; x++) put(x, a.train[1] - 5);
  for (let x = 0; x < long; x++) put(za + z.train[0] + x, z.train[1] - 5);
  for (let y = z.train[1] - 5; y < z.train[1]; y++) put(za + z.train[0] + long, y);
  Object.assign(r, slanted(r.grid), { tall: true });
  const below = (x, y) => { let i = rooms.length - 1; while (r.at[i] > x) i--; return rooms[i].zone[y - 1]?.[x - r.at[i]] === 'b'; };
  return { r, plan, below, begin: [Math.floor(a.spawn[0]), a.spawn[1]], goal: [za + z.train[0] + 5, z.train[1]], chests: plan.chests.map(([i, k]) => [r.at[i] + rooms[i].chests[k][0], rooms[i].chests[k][1]]) };
}

/** Walks through it. Returns what is wrong, how long the quickest way is, and the next step from everywhere. */
function prove(book, n) {
  const m = market(book, n), e = walk(m.r, [m.begin]), goal = e.key(...m.goal), wrong = [];
  if (!e.seen.has(goal)) return { n, wrong: ['she cannot get to the train'] };
  const cost = new Map([[goal, 0]]), next = new Map(), rings = [[goal]];
  for (let c = 0; c < rings.length; c++) for (const k of rings[c] || []) { if (cost.get(k) !== c) continue; for (const [from, how, ticks] of e.into.get(k) || []) { const q = e.key(...from), v = c + ticks + (how.length > 1 && typeof how[0] === 'number' ? 14 : 0); if (cost.has(q) && cost.get(q) <= v) continue; cost.set(q, v); next.set(q, how); (rings[v] = rings[v] || []).push(q); } }
  const stuck = [...e.seen].filter(([k]) => !cost.has(k)).map(([, p]) => p); if (stuck.length) wrong.push(`no way to the train from ${stuck.length} places, such as ${stuck.slice(0, 4).map(p => p.join()).join(' ')}`);
  m.chests.forEach(p => { if (!e.seen.has(e.key(...p))) wrong.push(`she cannot get to the chest at ${p.join()}`); });
  const { time, by } = e.quick(m.begin, goal), way = []; for (let k = goal; k !== undefined; k = by.get(k)?.[0]) way.unshift(k);
  let rides = 0; for (const k of way) if (by.get(k)?.[1][0] === 'lift') rides++;
  let most = 0, back = 0; for (const k of way) { const x = k % m.r.w; most = Math.max(most, x); back = Math.max(back, most - x); }        // how far she has to go back
  if (back < 12) wrong.push(`she only has to turn back ${back} columns`);
  let cellar = 0, stay = 0, out = 1; for (let i = 0; i + 1 < way.length; i++) { const t = (time.get(way[i + 1]) - time.get(way[i])) / 60; if (m.below(way[i] % m.r.w, Math.floor(way[i] / m.r.w))) { stay += t; out = 0; cellar = Math.max(cellar, stay); } else if ((out += t) >= 1) stay = 0; }   // how long she stays below at a time
  // ---- what one wrong step costs: from every place on the quickest way, wherever she may fall to, four rows or more: how much longer is the way from there?
  let fall = 0, at = ''; const place = k => `${k % m.r.w},${Math.floor(k / m.r.w)}`;
  for (const k of way) for (const [d, how, ticks] of e.on.get(k) || []) { if (how[0] === 'lift' || Math.floor(d / m.r.w) < Math.floor(k / m.r.w) + 4 || !cost.has(d)) continue; const v = (ticks + cost.get(d) - cost.get(k)) / 60; if (v > fall) { fall = v; at = `${place(k)} to ${place(d)}`; } }
  return { n, wrong, secs: time.get(goal) / 60, back, rides, cellar, fall, at, places: e.seen.size, next: Object.fromEntries([...next].map(([k, how]) => [`${k % m.r.w},${Math.floor(k / m.r.w)}`, how])) };
}

if (!isMainThread) { const book = JSON.parse(fs.readFileSync(FILE)); parentPort.on('message', ({ n, to }) => { const q = prove(book, n); if (to && q.next) fs.writeFileSync(path.join(to, n + '.json'), JSON.stringify(q.next)); delete q.next; parentPort.postMessage(q); }); }
else if (require.main === module) {
  const sieve = +(process.argv.find(a => a.startsWith('--sieve=')) || '=0').split('=')[1], book = JSON.parse(fs.readFileSync(FILE)), [which, to] = process.argv.slice(2).filter(a => !a.startsWith('--')), list = [], out = [], t0 = Date.now();
  if (!which) for (let n = 0; n < book.plans.length; n++) list.push(n); else for (const q of which.split(',')) { const [a, b] = q.split('-').map(Number); for (let n = a; n <= (b ?? a); n++) list.push(n); }
  if (!list.length || list.some(n => !book.plans[n])) { console.error(`which plans? For example 0-7 or 5,17; the last one is ${book.plans.length - 1}`); process.exit(1); }
  if (to) fs.mkdirSync(to, { recursive: true });
  const all = list.length; let bad = 0;
  Promise.all([0, 1, 2, 3].map(() => new Promise((done, no) => { const w = new Worker(__filename), next = () => { if (list.length) w.postMessage({ n: list.shift(), to }); else { w.terminate(); done(); } }; w.on('message', q => { out.push(q); if (q.wrong.length) { bad++; if (bad < 40) console.log(`plan ${q.n} ${book.plans[q.n].rooms.join(' ')} ${book.plans[q.n].doors.join(' ')}: ${q.wrong.join('; ')}`); } next(); }); w.on('error', no); next(); }))).then(() => {
    const good = out.filter(q => q.secs).map(q => q.secs).sort((a, b) => a - b), back = out.filter(q => q.back !== undefined).map(q => q.back).sort((a, b) => a - b), at = (a, k) => a[Math.floor(k * (a.length - 1))]?.toFixed(0);
    console.log(`${all - bad} of ${all} markets are good. Plain running to the train: ${at(good, 0)} to ${at(good, 1)} s, usually ${at(good, 0.5)}. She goes back ${at(back, 0)} to ${at(back, 1)} columns, usually ${at(back, 0.5)}. ${((Date.now() - t0) / 1000).toFixed(0)} s`);
    const falls = out.filter(q => q.fall !== undefined).sort((a, b) => a.fall - b.fall), worst = falls[falls.length - 1]; console.log(`The worst fall on that way costs ${at(falls.map(q => q.fall), 0)} to ${at(falls.map(q => q.fall), 1)} s of running, usually ${at(falls.map(q => q.fall), 0.5)}${worst ? `; the longest in plan ${worst.n}, from ${worst.at}` : ''}`);
    if (sieve && !which) {
      const good = new Map(out.filter(q => !q.wrong.length && q.fall <= sieve).map(q => [q.n, q])); book.plans = book.plans.map((p, n) => ({ ...p, rides: good.get(n)?.rides, cellar: +good.get(n)?.cellar.toFixed(1) })).filter(p => p.rides !== undefined); fs.writeFileSync(FILE, JSON.stringify(book));
      console.log(`${good.size} plans are left: nothing is wrong with them, and no fall costs more than ${sieve} s. In ${book.plans.filter(p => p.rides).length} of them the quickest way takes a lift. She is below for ${at(out.map(q => q.cellar).sort((a, b) => a - b), 0)} to ${at(out.map(q => q.cellar).sort((a, b) => a - b), 1)} s at a time`);
    }
    process.exit(bad && !(sieve && !which) ? 1 : 0);
  });
}
module.exports = { market, prove };
