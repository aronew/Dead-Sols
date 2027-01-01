#!/usr/bin/env node
'use strict';
// Lays the maps of the areas behind the city (docs/run.md): two places and then the platform with the train, door on door. Each of the two comes first as often as second, and each
// as it is drawn and turned round: eight maps for an area. Every one is walked through before it is written (maps.js).
//   node tools/plan/areas.js            writes game/district/areas.json. Then the ways for the test player: node tools/plan/way.js game/district/areas.json
//   node tools/plan/areas.js harbour    only the maps of this area anew, the others stay as they are in the file
const fs = require('fs'), path = require('path'), P = require('./plan2d.js'), { prove } = require('./maps.js');
const FILE = path.join(P.GAME, 'district/areas.json');
const FIRST = 201, EDGE = 6, BEHIND = 32;      // the number of the first map, so many rows free over and under what the picture shows, and so many columns behind the train
/** The areas in the order of the run, the two places of each, and the one in which its strongest enemy lives first. */
const AREAS = { oldtown: ['oldtown', 'bathhouse'], village: ['village', 'rainbridge'], harbour: ['harbour', 'stacks'], towers: ['towers', 'atrium'] };
/** Where the case with a weapon stands in the second place of each: column and row of the room as it is drawn. What its own file says ("find") counts more. */
const FINDS = { bathhouse: [75.8, 25], rainbridge: [43.5, 16], stacks: [7.5, 31], atrium: [55.2, 26] };
/** How far into a place she begins when it comes first, if 4 is not right. */
const BEGIN = { 'village~': 3 };
const PLATFORM = { name: 'platform', role: 'train', find: [21.75, 13, 0, 2.3], birds: [[8.3, 13, 5], [14.8, 13, 4]], big: true };

/** One map: these places one behind the other, and the platform. */
function laid(id, area, names) {
  const R = [...names, 'platform'].map(P.room), links = []; let x = EDGE, y = 0;
  const rooms = R.map((r, i) => {
    if (i) { y += R[i - 1].doors[1][1] - r.doors[0][1]; links.push([i - 1, 1, i, 0, 'road', 1]); }
    const at = { x, y }; x += r.w;
    if (r.name === 'platform') return { ...PLATFORM, ...at, step: i };
    const own = r.name.replace('~', ''), find = r.find ? [...r.find] : FINDS[own] && [r.name === own ? FINDS[own][0] : +(r.w - FINDS[own][0]).toFixed(2), FINDS[own][1]];
    return { name: r.name, ...at, role: 'road', step: i, ...(i ? {} : { begin: BEGIN[r.name] ?? 4, open: true }), ...(find ? { find } : {}) };
  });
  const up = EDGE - Math.min(...rooms.map((r, i) => r.y + R[i].ct)); for (const r of rooms) r.y += up;
  const last = rooms[rooms.length - 1];
  return { id, area, wide: last.x + R[R.length - 1].w + BEHIND, high: Math.ceil(Math.max(...rooms.map((r, i) => r.y + Math.max(R[i].h, R[i].cb)))) + EDGE, rooms: rooms.map(({ name, x, y, ...more }) => ({ name, x, y, ...more })), links };
}

/** All maps of an area: the one place first, then the other, each both ways round. */
const maps = (area, id) => { const [a, b] = AREAS[area], both = n => [n, n + '~']; return [[a, b], [b, a]].flatMap(([p, q]) => both(p).flatMap(v => both(q).map(w => laid(id++, area, [v, w])))); };

const only = process.argv[2]; if (only && !AREAS[only]) { console.log(`there is no area ${only}: ${Object.keys(AREAS).join(', ')}`); process.exit(2); }
const had = fs.existsSync(FILE) ? JSON.parse(fs.readFileSync(FILE)).maps : [], all = []; let wrong = 0;
Object.keys(AREAS).forEach((area, n) => {
  const old = had.filter(m => m.area === area), list = maps(area, FIRST + n * 8);
  if (only && area !== only && old.length === list.length) { all.push(...old); return; }
  for (const m of list) {
    const r = prove(m, {}, false); wrong += r.wrong.length; all.push(m);
    console.log(`${m.id}  ${m.rooms.slice(0, -1).map(q => q.name).join(', ').padEnd(22)} ${r.wrong.length ? 'WRONG: ' + r.wrong.join('; ') : 'good'}, ${r.secs?.toFixed(1)} seconds, ${r.spots} spots${r.low ? `, ${r.low} more with the slide` : ''}`);
  }
});
if (wrong) { console.log('nothing is written'); process.exit(1); }
fs.writeFileSync(FILE, `{"maps": [\n${all.map(m => JSON.stringify(m)).join(',\n')}\n]}\n`);
console.log(`${all.length} maps in ${path.relative(process.cwd(), FILE)}`);
