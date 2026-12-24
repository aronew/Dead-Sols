'use strict';
// Baths: one big high hall with pools, and a skylight that has come down: through the gallery, into the great pool.
// The shaft of rain, columns 34 to 38, is open from the lantern on the roof down to the pool, and by the drain in the pool to the tank under it: one slam goes through all of it.
// Street: up into the changing room, down into two pools, up the stairs, through the boiler house. High: the cubicles, the broken gallery, a leap through the rain, the pipes.
// Up: from the gallery into the laundry, and with the hoist out onto the roof. Down: the steps under the stairs of the hall, over the big boiler. Or the drain, up and down.
module.exports = {
  wide: 70,
  versions: [
    { ways: 'rs bs sb', cellar: 1 },
    { ways: 'bs sb sr rs', cellar: 1, hoist: 1 },
    { ways: 'sr rs', hoist: 1 },
  ],
  draw(s, v) {
    s.earth(33);
    // ---- below: a tank under two vaults and under the great pool, then the stokers' pit
    s.below(0, 35, 69, 53);
    s.air(11, 35, 14, 35).air(9, 36, 15, 36).air(8, 37, 16, 37).air(7, 38, 17, 39);
    s.air(21, 36, 27, 36).air(20, 37, 29, 37).air(19, 38, 31, 39).air(33, 39, 44, 39);
    s.air(7, 40, 44, 46).air(45, 43, 59, 46).air(60, 36, 63, 46);
    // down into the first basin, over a sill into the second, over another into the pit, and over the small boiler to the door on the right
    s.ground([[0, 47], [7, 47], [13, 50], [21, 50], [25, 48], [27, 48], [31, 50], [42, 50]], { thick: 4, clear: 5 });
    s.ground([[42, 50], [48, 47], [49, 47], [53, 49], [61, 49]], { thick: 4, clear: 4 });
    s.ground([[64, 47], [70, 47]], { thick: 4, clear: 5 });
    s.solid(61, 45, 63, 48);
    s.wet(13, 20, 50).wet(31, 41, 50);
    // the pipes over all that, a grating between the first two, and between the last two a leap through the falling water
    s.solid(11, 44, 18, 44).boards(21, 28, 42).solid(31, 45, 33, 45).solid(39, 43, 42, 43);

    // ---- the street: up to the changing room, down into the upper pool and the great pool. On the right the floor of the boiler house, and the yard
    s.ground([[0, 34], [7, 34], [11, 32], [14, 32], [18, 34], [26, 34], [32, 37], [45, 37]], { clear: 6, thick: 2 });
    s.air(45, 28, 52, 36);
    s.ground([[53, 33], [59, 33], [61, 34], [70, 34]], { clear: 5 });
    s.wet(18, 25, 34).wet(32, 44, 37);
    // ---- the big boiler hangs under the stairs of the hall
    s.solid(53, 43, 58, 43);
    if (v.cellar) {
      // wooden stairs up, and under them steps down onto the boiler. A drain in the pool: a piece of its grating hangs down, so she can climb up through it. The last pipe comes out of the boiler
      s.air(53, 36, 59, 40).ground([[45, 37], [53, 41], [60, 41]], { thick: 2, clear: 4 }).stairs(45, 37, 4, 1);
      s.air(34, 37, 38, 38).boards(34, 38, 37).boards(37, 38, 41);
      s.solid(43, 43, 46, 43).chest(43, 43);
    } else {
      // a solid flight, no drain, and of the way down only the landing is left
      s.steps(45, 37, 4, 1);
      s.air(57, 37, 59, 40).chest(57, 41);
    }

    // ---- the left wing: porch and changing room, over them the laundry, and a hatch between the two
    s.front(0, 26, 6, 33).inside(7, 26, 14, 33).inside(1, 17, 9, 25).inside(10, 18, 14, 25);
    s.solid(0, 15, 6, 16).solid(0, 17, 0, 24).solid(0, 25, 14, 25).solid(7, 26, 7, 28).solid(14, 26, 14, 26);
    s.solid(12, 18, 14, 19);
    s.air(3, 25, 5, 25).boards(3, 5, 25);
    if (v.hoist) s.lift(7, 11, 15, 25).front(7, 15, 11, 24);                 // its shaft is open to the rain
    else {                                                                   // a whole roof, and under it lockers and a shelf
      s.ground([[6, 15], [12, 18], [13, 18]], { thick: 2 });
      s.solid(8, 23, 9, 24).solid(1, 21, 4, 21).chest(2, 21);
    }

    // ---- the hall: dry right up to the tiles, but not in the shaft
    for (const [x0, x1, y] of [[14, 53, 14], [19, 53, 13], [22, 49, 12], [25, 47, 11], [28, 45, 10]]) s.inside(x0, y, x1, 34);
    s.inside(28, 35, 52, 36).front(32, 8, 40, 9).front(33, 10, 39, 36);
    s.solid(14, 12, 14, 13).solid(53, 17, 53, 20).solid(53, 25, 53, 27);
    // its roof: tiles up to the ridge, a chimney, the frame of the skylight, and over that the lantern
    s.ground([[13, 12], [16, 12], [28, 8], [32, 8]], { thick: 2 });
    s.ground([[41, 8], [46, 8], [52, 11], [55, 11]], { thick: 2 });
    s.solid(28, 6, 29, 7);
    s.boards(32, 33, 8).boards(39, 40, 8).boards(35, 38, 4).chest(36, 4);
    // under the roof: the glaziers' walk, a leap through the rain, and their scaffold up to the frame
    s.boards(15, 20, 18).stairs(21, 18, 2, 1);
    s.boards(25, 31, 16).solid(32, 16, 33, 16);
    s.solid(40, 18, 41, 18).boards(42, 48, 18).stairs(49, 18, 1, 1, 3);
    s.boards(52, 52, 17);
    s.boards(42, 45, 14).boards(39, 40, 10);
    // the gallery: its left end hangs down broken into the rain, the right one goes on through a hole in the wall
    s.boards(15, 24, 25).stairs(30, 28, 3, -1);
    s.boards(31, 33, 28);
    s.solid(40, 26, 41, 26).boards(42, 50, 26).solid(51, 26, 52, 26).steps(51, 26, 1, 1);
    // the cubicles along the upper pool, and the frame of the skylight: it hangs slanting from the gallery down to the pool, a way up at a run
    s.boards(21, 28, 30);
    s.boards(38, 40, 34).stairs(41, 34, 4, 1); s.boards(49, 51, 30);

    // ---- the right wing: the boiler house, its roof, and a chimney she can drop through
    s.inside(56, 17, 67, 32).inside(54, 20, 60, 33).front(61, 29, 69, 33).inside(59, 12, 61, 19);
    s.solid(54, 17, 57, 19).solid(56, 15, 57, 16).solid(62, 15, 69, 16);
    s.solid(58, 12, 58, 21).solid(62, 12, 62, 21).boards(59, 61, 12);
    // the pipes: one across the floor, planks from the hole in the wall down to the big one over the yard, which has a piece broken out of it, and with the hoist one under the roof
    s.solid(57, 31, 58, 32);
    s.stairs(59, 28, 3, -1);
    s.solid(60, 28, 63, 29);
    if (v.hoist) s.solid(67, 28, 67, 28).solid(65, 23, 67, 24).chest(65, 23);

    // ---- who may wait here
    s.spot(23, 34, ['riot', 'tech', 'press'], -1).spot(26, 30, ['archer', 'wire'], 1).spot(28, 21, 'drone');
    s.spot(41, 37, ['press', 'riot', 'tech'], -1).spot(44, 37, ['tech', 'riot'], -1).spot(50, 30, ['archer'], -1).spot(55, 33, ['wire', 'archer'], -1);
    s.spot(29, 16, ['tech', 'riot'], -1).spot(44, 18, ['press', 'riot', 'tech'], -1).spot(54, 17, ['archer', 'wire'], -1).spot(43, 8, ['archer', 'wire'], -1).spot(21, 5, 'drone');
    s.spot(16, 50, ['riot', 'tech', 'press'], -1).spot(19, 50, ['tech', 'riot'], -1).spot(25, 42, ['archer', 'wire'], -1);
    s.spot(41, 50, ['tech', 'riot'], -1).spot(55, 49, ['press', 'riot', 'tech'], -1).spot(13, 44, ['tech', 'riot'], 1);
  },
};
