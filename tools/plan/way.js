#!/usr/bin/env node
'use strict';
// Writes the ways of one map for the test player: from every spot she can get to, the next step towards a goal.
//   node tools/plan/way.js 17
//     game/tests/ways/map_17.json       to the train
//     game/tests/ways/map_17_1.json     to the first find along the road, _2 to the second, _3 to the third
//     game/tests/ways/map_17_den.json   to the find behind a low hole, if the map has one: only somebody with the knee slide gets there
//     game/tests/ways/map_17_tour.json  the tour of all finds: [[file, column, row, big], …], the last one is the train
//   node tools/plan/way.js 17 --earn=tramwash     the same map as long as a move is still to be earned: map_17e.json and so on
//   node tools/plan/way.js game/district/short.json      a map laid by hand in a file of its own, named by the "id" in it. With several in the file: each of them
// A way is {"column,row": step}. The steps are those of tools/ways.js: [d] a step or a fall to this side; [a, b, turn, again, through] a jump, first to the side a, from tick
// turn on to b, the second jump in tick again, through the boards; ["lift", x0, x1, row, side] on the lift between these columns to this row, and off it on this side;
// ["slide", d, column] down on her knees and through a low hole to this side, out of it at that column.
const fs = require('fs'), path = require('path'), P = require('./plan2d.js'), WAYS = path.join(P.GAME, 'tests/ways');

function ways(which, earn) {
  const book = JSON.parse(fs.readFileSync(P.FILE)), own = typeof which === 'object' ? which : /\.json$/.test(which) && JSON.parse(fs.readFileSync(which)); let map = own || book.maps.find(m => m.id === +which); if (!map) throw new Error(`there is no map ${which}`);
  const id = (map.id || 0) + (earn ? 'e' : ''); if (earn) map = require('./maps.js').earning(map, earn);
  const { e, g, begin, train, finds, dens } = P.walk(map, map.crossings || book.crossings), out = {}, tour = []; let at = begin;
  const goal = (name, [x, y, big]) => {
    const t = P.towards(e, [x, y], g), way = {}; for (const [k, [how]] of t.next) way[e.seen.get(k).join()] = how;
    if (!t.cost.has(e.key(...at))) throw new Error(`map ${id}: no way from ${at} to ${x},${y}`);
    out[name] = way; tour.push([name, x, y, !!big]); at = [x, y];
  };
  finds.forEach((f, i) => goal(`map_${id}_${i + 1}`, f)); if (dens.length) goal(`map_${id}_den`, dens[0]); goal(`map_${id}`, train);
  out[`map_${id}_tour`] = tour;
  return out;
}

module.exports = { ways };
if (require.main === module) {
  if (process.argv.length < 3) { console.log('which map? node tools/plan/way.js 17'); process.exit(2); }
  fs.mkdirSync(WAYS, { recursive: true });
  const earn = process.argv.filter(a => a.startsWith('--earn=')).map(a => a.slice(7))[0];
  const all = process.argv[2].split(',').flatMap(id => (/\.json$/.test(id) && JSON.parse(fs.readFileSync(id)).maps) || id);      // a file with several maps in it: all of them
  for (const id of all) for (const [name, way] of Object.entries(ways(id, earn))) {
    const file = path.join(WAYS, name + '.json'); fs.writeFileSync(file, JSON.stringify(way).replace(/\],/g, '],\n') + '\n');
    console.log(file, Array.isArray(way) ? `${way.length} goals` : `${Object.keys(way).length} spots`);
  }
}
