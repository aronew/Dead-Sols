'use strict';
// The two ends of a district. On the left she steps out of the train she came with, on the right the next one waits: on the street,
// on the roofs, or, on the right, below as well.
const { Sheet, HIGH, DOORS, DOOR } = require('./kit.js');

const LONG = 13;                                  // how much of a carriage is seen on the left, and all of it on the right
const MORE = 6;                                   // so much goes on behind the last column of the picture: from the side one sees deep into it

/** The room she begins in, on one of the heights. */
function start(l) {
  const y = DOORS[l], w = 21, s = new Sheet('start', w);
  s.outside(0, 0, w - 1, HIGH - 1).earth(y);
  s.solid(0, 0, 0, HIGH - 1);
  return { ...as(s, w), hue: 'c', spawn: [6.5, y], train: [LONG, y, -1, LONG - 1] };
}

/** The room of the train that takes her on. */
function end(l) {
  const y = DOORS[l], w = 28 + MORE, s = new Sheet('end', w);
  s.outside(0, 0, w - 1, HIGH - 1).earth(y);
  if (l === 0) { s.earth(0).air(0, y - 9, w - 1, y - 1).below(0, y - 10, w - 1, HIGH - 1); }
  return { ...as(s, w), hue: 'c', train: [w - MORE - LONG - 2, y, 1, LONG], more: MORE };
}

const as = (s, w) => ({ w, h: HIGH, grid: s.g.map(r => r.join('')), zone: s.z.map(r => r.join('')), lifts: [], spots: [], chests: [], water: [] });
module.exports = { start, end, LONG, DOOR };
