#!/usr/bin/env node
'use strict';
// Writes the ways of one map for the test player: from every spot she can get to, the next step towards a goal.
//   node tools/plan/way.js 17
//     game/tests/ways/map_17.json       to the train
//     game/tests/ways/map_17_1.json     to the first find along the road, _2 to the second, _3 to the third
//     game/tests/ways/map_17_tour.json  the tour of all finds: [[file, column, row, big], …], the last one is the train
// A way is {"column,row": step}. The steps are those of tools/ways.js: [d] a step or a fall to this side; [a, b, turn, again, through] a jump, first to the side a, from tick
// turn on to b, the second jump in tick again, through the boards; ["lift", x0, x1, row, side] on the lift between these columns to this row, and off it on this side.
const fs = require('fs'), path = require('path'), P = require('./plan2d.js'), WAYS = path.join(P.GAME, 'tests/ways');

function ways(id) {
  const book = JSON.parse(fs.readFileSync(P.FILE)), map = book.maps.find(m => m.id === id); if (!map) throw new Error(`there is no map ${id}`);
  const { e, g, begin, train, finds } = P.walk(map, book.crossings), out = {}, tour = []; let at = begin;
  const goal = (name, [x, y, big]) => {
    const t = P.towards(e, [x, y], g), way = {}; for (const [k, [how]] of t.next) way[e.seen.get(k).join()] = how;
    if (!t.cost.has(e.key(...at))) throw new Error(`map ${id}: no way from ${at} to ${x},${y}`);
    out[name] = way; tour.push([name, x, y, !!big]); at = [x, y];
  };
  finds.forEach((f, i) => goal(`map_${id}_${i + 1}`, f)); goal(`map_${id}`, train);
  out[`map_${id}_tour`] = tour;
  return out;
}

module.exports = { ways };
if (require.main === module) {
  if (process.argv.length < 3) { console.log('which map? node tools/plan/way.js 17'); process.exit(2); }
  fs.mkdirSync(WAYS, { recursive: true });
  for (const id of process.argv[2].split(',')) for (const [name, way] of Object.entries(ways(+id))) {
    const file = path.join(WAYS, name + '.json'); fs.writeFileSync(file, JSON.stringify(way).replace(/\],/g, '],\n') + '\n');
    console.log(file, Array.isArray(way) ? `${way.length} goals` : `${Object.keys(way).length} spots`);
  }
}
