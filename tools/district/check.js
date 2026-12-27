#!/usr/bin/env node
// Can a tall room be played? This sends the hero of tools/ways.js, who moves exactly like the one in the game, through every version of it.
//   node tools/district/check.js                      all rooms of the market
//   node tools/district/check.js flats                only this one
//   node tools/district/check.js flats --png=folder   and draws every version as a picture
// It says how long she needs from each door to each other one, and complains about whatever breaks a rule. Exit code 1: something has to be mended.
const fs = require('fs'), path = require('path'), { spawnSync } = require('child_process');
const { explore, slanted, Hero, STEP, TALL } = require('../ways.js');
const { drawn, HIGH, DOORS, WALL, DOOR, APRON, ROOFS, AIR } = require('./kit.js');
const NAMES = ['below', 'street', 'roofs'], SHORT = 'bsr';
const RIDE = far => Math.round(30 + 5 * far + 24);        // ticks a lift needs: it waits, goes, and slows down
const ROOM = { riot: 5, press: 7, archer: 3, wire: 4, tech: 5, spare: 5, runner: 12 };      // how much level floor everybody wants

/** Rooms side by side. doors[i] is what is open on the joint left of room i: for every height 0 shut, 1 open, 2 a shutter (from: 1 opens from the right).
 *  Without doors everything is open, and one room stands alone. */
function join(rooms, doors) {
  const rows = Array.from({ length: HIGH }, () => []), zone = Array.from({ length: HIGH }, () => []), out = { rooms, at: [], h: HIGH, lifts: [], shutters: [], chests: [], spots: [], water: [] };
  let w = 0;
  rooms.forEach((m, i) => {
    out.at.push(w);
    for (let y = 0; y < HIGH; y++) { rows[y].push(...m.grid[y]); zone[y].push(...m.zone[y]); }
    for (const [a, b, ...c] of m.lifts) out.lifts.push([a + w, b + w, ...c]);
    for (const [a, b, c] of m.water) out.water.push([a + w, b + w, c]);
    for (const [x, y] of m.chests) out.chests.push([x + w, y, i]);
    for (const e of m.spots) out.spots.push({ ...e, x: e.x + w, room: i });
    w += m.w;
  });
  out.w = w;
  /** The wall on a joint, over columns x0 to x1, with its ways through. */
  const wall = (x0, x1, state) => {
    for (let x = x0; x <= x1; x++) for (let y = 0; y < HIGH; y++) {
      const l = DOORS.findIndex(d => y >= d - DOOR && y < d);
      rows[y][x] = (y < ROOFS && state[2] === 1) || (l >= 0 && state[l] === 1) ? '.' : '#';
    }
    state.forEach((s, l) => { if (s === 2) out.shutters.push({ x0, x1, y: DOORS[l], l, from: state.from[l] }); });
  };
  const all = [1, 1, 1];
  wall(0, WALL - 1, doors ? doors[0] : all);
  for (let i = 1; i < rooms.length; i++) wall(out.at[i] - WALL, out.at[i] + WALL - 1, doors[i]);
  wall(w - WALL, w - 1, doors ? doors[rooms.length] : all);
  out.grid = rows.map(r => r.join('')); out.zone = zone.map(r => r.join(''));
  Object.assign(out, slanted(out.grid), { tall: true });
  return out;
}

/** What only a tall room has: lifts and shutters. */
function others(r) {
  return (x, y) => {
    const out = [];
    for (const [x0, x1, top, foot] of r.lifts) {
      if ((y !== top && y !== foot) || x < x0 - 1 || x > x1 + 1) continue;
      for (let to = top; to <= foot; to++) if (to !== y) for (const nx of [x0 - 1, x1 + 1]) out.push([[nx, to], ['lift', x0, x1, to, nx > x1 ? 1 : -1], RIDE(Math.abs(to - y))]);
    }
    for (const g of r.shutters || []) { const near = g.from > 0 ? g.x1 + 1 : g.x0 - 1, far = g.from > 0 ? g.x0 - 1 : g.x1 + 1; if (y === g.y && x === near) out.push([[far, y], ['shutter', g.x0, g.x1], 40]); }
    return out;
  };
}

/** Where she gets to from these places, and how fast. Returns what explore returns, and quick(place): the times from there to everywhere. */
function walk(r, begins) {
  const e = explore(r, begins, others(r)), on = new Map();
  for (const [k, list] of e.into) for (const [from, how, ticks] of list) { const f = e.key(...from); if (!on.has(f)) on.set(f, []); on.get(f).push([k, how, ticks]); }
  e.quick = (p, stop) => {
    const time = new Map([[e.key(...p), 0]]), by = new Map(), rings = [[e.key(...p)]];
    for (let c = 0; c < rings.length; c++) for (const k of rings[c] || []) {
      if (time.get(k) !== c) continue;
      if (k === stop) return { time, by };
      for (const [n, how, ticks] of on.get(k) || []) { const v = c + ticks; if (time.has(n) && time.get(n) <= v) continue; time.set(n, v); by.set(n, [k, how]); (rings[v] = rings[v] || []).push(n); }
    }
    return { time, by };
  };
  e.on = on;
  return e;
}

/** Everything the planner has to know about one version of a room, and everything that is wrong with it. */
function study(m) {
  const r = join([m]), { w } = r, wrong = [], doubt = [];
  const ports = [0, 1].flatMap(side => DOORS.map(y => [side ? w - 1 : 0, y]));        // left below, left street, left roofs, then the same on the right
  const portName = i => (i < 3 ? 'left ' : 'right ') + NAMES[i % 3];
  // ---- doors
  for (const [side, x0, x1] of [['left', 0, APRON - 1], ['right', w - APRON, w - 1]]) DOORS.forEach((y, l) => {
    for (let x = x0; x <= x1; x++) {
      if (m.grid[y][x] !== '#') { wrong.push(`the floor of the ${side} door ${NAMES[l]} has to be solid in row ${y} from column ${x0} to ${x1}, but not so at ${x}`); break; }
      if ([1, 2, 3, 4, 5].some(k => m.grid[y - k][x] !== '.')) { wrong.push(`behind the ${side} door ${NAMES[l]} five rows over the floor have to be free from column ${x0} to ${x1}, but not so at ${x}`); break; }
    }
  });
  // ---- stairs
  const seenSlant = new Set();
  r.slants.forEach(list => list.forEach(s => {
    const id = s.join(); if (seenSlant.has(id)) return; seenSlant.add(id);
    const up = s[1] > s[3], ends = [[up ? s[0] - 1 : s[2], Math.max(s[1], s[3])], [up ? s[2] : s[0] - 1, Math.min(s[1], s[3])]];
    ends.forEach(([x, y], i) => { const on = x >= 0 && x < w && (r.cells[y]?.[x] || r.slants[x].some(q => q !== s && (q[1] === y || q[3] === y))); if (!on) wrong.push(`the stairs at ${s[0]}-${s[2] - 1}, row ${Math.min(s[1], s[3])}, have no floor at their ${i ? 'top' : 'foot'} (${x},${y})`); });
  }));
  // ---- lifts
  for (const [x0, x1, top, foot] of m.lifts) {
    if (x1 - x0 < 3 || x1 - x0 > 7) wrong.push(`the lift at ${x0} should be 4 to 8 columns wide`);
    for (let y = top - 5; y < foot; y++) for (let x = x0; x <= x1; x++) if (m.grid[y]?.[x] !== '.') { wrong.push(`the shaft of the lift at ${x0} is not free at ${x},${y}`); y = foot; break; }
    for (let x = x0; x <= x1; x++) if (m.grid[foot][x] !== '#') { wrong.push(`under the lift at ${x0} the floor in row ${foot} has to be solid`); break; }
    for (const y of [top, foot]) if (![x0 - 1, x1 + 1].some(x => m.grid[y][x] === '#' && m.grid[y - 1][x] === '.')) wrong.push(`next to the lift at ${x0} there is no solid floor to step off in row ${y}`);
  }
  if (wrong.length) return { m, r, wrong, doubt, reach: null };
  // ---- walking
  const e = walk(r, ports), keys = ports.map(p => e.key(...p));
  const from = ports.map(p => e.quick(p)), reach = from.map(f => keys.map(k => f.time.get(k) ?? null));
  const back = keys.map(k => { const s = new Set([k]), todo = [k]; while (todo.length) for (const [p] of e.into.get(todo.pop()) || []) { const q = e.key(...p); if (!s.has(q)) { s.add(q); todo.push(q); } } return s; });      // who gets to this door
  const pockets = new Map();                  // for every place: from which doors one gets there, and to which doors one gets from there
  const traps = [];
  for (const [k, p] of e.seen) {
    const a = from.reduce((n, f, i) => n | (f.time.has(k) ? 1 << i : 0), 0), b = back.reduce((n, s, i) => n | (s.has(k) ? 1 << i : 0), 0);
    if (!b) traps.push(p);
    pockets.set(a + ':' + b, [a, b]);
  }
  if (traps.length) wrong.push(`she gets in and never out again at ${traps.slice(0, 6).map(p => p.join()).join(' ')}${traps.length > 6 ? ' ...' : ''}`);
  // ---- what this version connects
  const have = []; for (const [a, b] of [[0, 1], [1, 0], [1, 2], [2, 1], [0, 2], [2, 0]]) if ([a, a + 3].some(p => [b, b + 3].some(q => reach[p][q] !== null))) have.push(SHORT[a] + SHORT[b]);
  const want = (m.v.ways || '').split(' ').filter(Boolean);        // below to street and street to roofs also is below to roofs
  for (let k = 0; k < 2; k++) for (const p of [...want]) for (const q of [...want]) if (p[1] === q[0] && p[0] !== q[1] && !want.includes(p[0] + q[1])) want.push(p[0] + q[1]);
  if (m.v.ways === undefined) wrong.push(`the version does not say its ways; it has "${have.join(' ')}"`);
  else {
    const no = want.filter(q => !have.includes(q)), more = have.filter(q => !want.includes(q));
    if (no.length) wrong.push(`the version says "${m.v.ways}", but there is no way ${no.map(q => NAMES[SHORT.indexOf(q[0])] + ' to ' + NAMES[SHORT.indexOf(q[1])]).join(', ')}`);
    if (more.length) wrong.push(`the version says "${m.v.ways}", but there is also a way ${more.map(q => NAMES[SHORT.indexOf(q[0])] + ' to ' + NAMES[SHORT.indexOf(q[1])]).join(', ')}`);
  }
  DOORS.forEach((_, l) => {
    const whole = reach[l][l + 3] !== null && reach[l + 3][l] !== null, cut = (m.v.cut || '').includes(SHORT[l]);       // cut: 's' means that the street does not go through here, on purpose
    if (!whole && !cut) wrong.push(`${NAMES[l]}: she cannot cross the room ${reach[l][l + 3] === null ? 'from left to right' : 'from right to left'}`);
    if (whole && cut) wrong.push(`the version says that the way through ${NAMES[l]} is cut in two, but she gets through`);
    if (cut) for (const i of [l, l + 3]) if (reach[i].every((t, k) => k === i || t === null) && !m.chests.some(([x, y]) => from[i].time.has(e.key(x, y)))) wrong.push(`${portName(i)} is a dead end without a chest`);
  });
  // ---- level for too long: along the quickest way from door to door
  const tracks = DOORS.map((y, l) => { if (reach[l][l + 3] === null) return []; const { by } = from[l], out = []; for (let k = keys[l + 3]; ; k = by.get(k)[0]) { out.unshift([k % w, Math.floor(k / w), by.get(k)?.[1]]); if (k === keys[l]) return out; } });
  tracks.forEach((t, l) => {
    let a = 0; const flats = [];
    for (let i = 1; i <= t.length; i++) if (i === t.length || t[i][1] !== t[a][1] || t[i][2].length > 1 || t[i][2][0] === 'lift') { const n = Math.abs(t[i - 1][0] - t[a][0]) + 1; if (n > 16) flats.push(`${n} columns from ${Math.min(t[a][0], t[i - 1][0])} to ${Math.max(t[a][0], t[i - 1][0])} in row ${t[a][1]}`); a = i; }
    if (flats.length) doubt.push(`${NAMES[l]}: level for long: ${flats.join('; ')}`);
  });
  // ---- who and what stands in it
  const free = (x, y, n) => { for (let k = 1; k <= n; k++) if (r.cells[y - k]?.[x] === 1) return false; return true; };
  const wide = (x, y) => { let a = x, b = x; while (r.cells[y][a - 1] && free(a - 1, y, 2) && a > 0) a--; while (r.cells[y][b + 1] && free(b + 1, y, 2) && b < w - 1) b++; return b - a + 1; };
  const count = [0, 0, 0];
  for (const e of m.spots) {
    const l = e.y > 36 + 1 ? 0 : e.y > 20 ? 1 : 2; count[l]++;
    if (e.who.some(k => AIR.includes(k))) { if (!e.who.every(k => AIR.includes(k))) wrong.push(`the spot at ${e.x},${e.y}: some of them fly, the others do not`); if (r.cells[e.y][e.x] || !free(e.x, e.y, 2)) wrong.push(`the ${e.who[0]} at ${e.x},${e.y} has no air`); continue; }
    if (!r.cells[e.y][e.x] || r.cells[e.y - 1][e.x] === 1) { wrong.push(`the spot at ${e.x},${e.y} is not on a floor`); continue; }
    if (!free(e.x, e.y, 3)) wrong.push(`the spot at ${e.x},${e.y} needs three free rows over it`);
    for (const k of e.who) if (wide(e.x, e.y) < ROOM[k]) wrong.push(`the spot at ${e.x},${e.y}: a ${k} wants ${ROOM[k]} columns of level floor, there are ${wide(e.x, e.y)}`);
    if ((e.x < 9 || e.x > w - 10) && DOORS.some(d => Math.abs(d - e.y) < 4)) wrong.push(`the spot at ${e.x},${e.y} is right behind a door: at least 9 columns away`);
  }
  const chests = [];
  for (const [x, y] of m.chests) {
    if (!r.cells[y]?.[x] || !r.cells[y][x + 1] || !free(x, y, 3) || !free(x + 1, y, 3)) wrong.push(`the chest at ${x},${y} does not stand on a floor two columns wide with three free rows over it`);
    else if (!e.seen.has(e.key(x, y))) wrong.push(`nobody gets to the chest at ${x},${y}`);
    const off = Math.min(...tracks.flat().map(([a, b]) => Math.abs(a - x) + 1.5 * Math.abs(b - y))); chests.push(off);
    if (off < 4) doubt.push(`the chest at ${x},${y} lies on the way: a treasure should cost a detour`);
  }
  // ---- head room: she is 2.2 cells tall, and a passage with less than four rows feels like a crawl
  const low = [[], []];
  for (const [x, y] of e.seen.values()) if (!r.slants[x].length && r.cells[y][x] === 1) { if (!free(x, y, 3)) low[0].push([x, y]); else if (!free(x, y, 4)) low[1].push([x, y]); }
  if (low[0].length) wrong.push(`less than three free rows over the floor at ${low[0].slice(0, 5).map(p => p.join()).join(' ')}`);
  if (low[1].length > 3) doubt.push(`only three free rows over the floor at ${low[1].slice(0, 5).map(p => p.join()).join(' ')}: four or more are better`);
  // ---- floors nobody gets to
  const missed = [];
  for (let y = 4; y < HIGH - 1; y++) for (let x = WALL; x < w - WALL; x++) if (r.cells[y][x] && r.cells[y - 1][x] !== 1 && e.stands(x, y) && !e.seen.has(e.key(x, y)) && !r.slants[x].some(s => Math.min(s[1], s[3]) === y - 1 && !s[4])) missed.push([x, y]);
  if (missed.length) doubt.push(`floors nobody gets to: ${missed.length} cells, such as ${missed.slice(0, 5).map(p => p.join()).join(' ')}`);
  return { m, r, e, wrong, doubt, reach, have, pockets: [...pockets.values()], tracks, missed, traps, count, portName, ports };
}

const HOME = path.join(__dirname, 'market');
const load = name => ({ name, ...require(path.join(HOME, name + '.js')) });
const names = () => fs.readdirSync(HOME).filter(f => f.endsWith('.js')).map(f => f.slice(0, -3));

module.exports = { join, walk, study, load, names, others, NAMES, SHORT, RIDE };
if (require.main === module) {
  const args = process.argv.slice(2), png = args.find(a => a.startsWith('--png='))?.slice(6), which = args.filter(a => !a.startsWith('--')), list = which.length ? which : names();
  let bad = 0; const sheets = [];
  for (const name of list) {
    const room = load(name);
    room.versions.forEach((v, i) => {
      const s = study(drawn(room, v)), turned = s.reach && !s.wrong.length ? study(drawn(room, v, true)) : null;
      if (turned) { if (turned.wrong.length) s.wrong.push(...turned.wrong.map(q => 'the other way round: ' + q)); else if (turned.have.join() !== s.have.join()) s.wrong.push(`the other way round it has other ways: ${turned.have.join(' ')}`); }
      const t = q => q === null ? '   -' : (q / 60).toFixed(1).padStart(4);
      console.log(`\n${name} version ${i}  ${JSON.stringify(v)}  ${s.wrong.length ? 'HAS TO BE MENDED' : 'good'}`);
      if (s.reach) {
        console.log('  seconds of plain running   to left: below street roofs   to right: below street roofs');
        s.reach.forEach((row, a) => console.log(`  from ${s.portName(a).padEnd(20)}          ${row.slice(0, 3).map(t).join('   ')}             ${row.slice(3).map(t).join('   ')}`));
        console.log(`  ways: ${s.have.join(' ') || 'none'}   enemies can stand: below ${s.count[0]}, street ${s.count[1]}, roofs ${s.count[2]}   chests: ${s.m.chests.length}   lifts: ${s.m.lifts.length}   air ${Math.round(100 * s.r.cells.flat().filter(c => c !== 1).length / s.r.w / HIGH)}%`);
      }
      for (const q of s.wrong) console.log('  WRONG  ' + q);
      for (const q of s.doubt) console.log('  look   ' + q);
      if (s.wrong.length) bad++;
      if (png) sheets.push({ title: `${name} version ${i}  ${v.ways ?? ''}`, file: path.join(png, `${name}-${i}.png`), w: s.r.w, h: HIGH, grid: s.r.grid, zone: s.r.zone, lifts: s.m.lifts, spots: s.m.spots, chests: s.m.chests, water: s.m.water, tracks: (s.tracks || []).map(t => t.map(p => p.slice(0, 2))), missed: s.missed || [], traps: s.traps || [] });
    });
  }
  if (png) { fs.mkdirSync(png, { recursive: true }); const o = spawnSync('python3', [path.join(__dirname, 'preview.py')], { input: JSON.stringify(sheets), encoding: 'utf8' }); process.stdout.write(o.stdout + o.stderr); }
  process.exit(bad ? 1 : 0);
}
