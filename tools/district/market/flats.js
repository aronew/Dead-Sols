'use strict';
// Flats: a narrow old block with one stairwell, a zigzag of board stairs from the cellar up to the attic.
// Its floors lie half a storey apart, left of the stairs in rows 36 30 24, right of them in 33 27 21: whoever runs straight on over a landing comes out higher.
// Street: in at the front door, over the porter's counter, up into the back hall, out into the yard; or over the balconies, the flats and the washing lines.
// Roofs: over a footbridge through the attic, or over the tiles. Below: a low cellar and a flooded coal vault, or the upper cellar and a long slide.
// Down: by the stairs, with one slam through all of them, from balcony to balcony in front, from line to line behind, or in one fall between the houses.
module.exports = {
  wide: 64,
  versions: [
    { ways: 'sr rs bs sb', top: 1, cellar: 1 },
    { ways: 'sr rs', top: 1 },
    { ways: 'bs sb rs', cellar: 1 },
    { ways: 'rs' },
  ],
  draw(s, v) {
    s.earth(34);
    s.front(0, 16, 14, 35).front(40, 17, 63, 35);
    // ---- the block stands on the street: two rows down into the hall, three up to the back hall, three down into the yard, two up to the door
    s.house(15, 39, 9, 36);
    s.ground([[0, 34], [6, 34], [10, 36], [24, 36]], { clear: 5 });
    s.ground([[30, 33], [40, 33], [46, 36], [54, 36], [58, 34], [64, 34]], { clear: 5, thick: 2 });
    s.solid(18, 34, 18, 35);                                                      // the porter's counter
    // the flats on the left with their balconies, then those on the right. Over every way to the stairs hangs the end of a wall
    s.solid(11, 30, 23, 30).solid(23, 31, 23, 31);
    s.solid(12, 24, 23, 24).solid(23, 25, 23, 25);
    s.solid(30, 27, 39, 27).solid(30, 28, 30, 28);
    s.air(31, 27, 38, 27).boards(31, 38, 27);                                     // half its floor is planks over the back hall: a fight there has two floors
    s.ground([[30, 21], [34, 21], [36, 22], [40, 22]], { thick: 1 }).solid(30, 22, 30, 22);
    // the attic: a landing with a balcony, and the floor on the other side of the stairs
    s.solid(11, 15, 17, 15);
    s.ground([[28, 14], [35, 14], [37, 13], [40, 13]], { thick: 1 }).solid(30, 15, 30, 16);
    // doors to the balconies in front and to the lines behind
    s.solid(15, 31, 15, 31).solid(39, 28, 39, 28);
    for (const y of [36, 30, 24, 15]) s.door(15, y, 4);
    for (const y of [33, 27, 22, 13]) s.door(39, y, 4);
    // ---- the stairwell
    if (v.cellar) { s.air(24, 33, 29, 41); s.stairs(24, 36, 3); s.stairs(29, 39, 3, -1); }
    else { s.air(24, 38, 29, 41).air(26, 37, 29, 37).air(28, 36, 29, 36); s.ground([[24, 36], [30, 33]], { thick: 2 }); }       // walled up
    s.stairs(29, 33, 3, -1); s.stairs(24, 30, 3); s.stairs(29, 27, 3, -1);
    if (v.top) {
      s.stairs(24, 24, 3); s.stairs(29, 21, 6, -1);                               // the last flight is twice as long
      s.boards(16, 19, 21).boards(20, 22, 19);                                    // a bed and a shelf: whoever jumps is up sooner
      s.stairs(18, 15, 2); s.boards(22, 25, 13); s.stairs(27, 14, 1, -1);         // the footbridge over the stairs
    } else {
      s.ground([[16, 24], [18, 23], [21, 23], [23, 24]], { thick: 1 });           // what is left of the two upper flights
      s.stairs(18, 15, 1); s.boards(20, 20, 14).boards(26, 27, 14);
    }
    // ---- the roof: a canopy, the tiles, a chimney. Right under them is a crawl space: up from the footbridge, or down through the skylight
    s.inside(17, 8, 36, 8).inside(19, 7, 34, 7).inside(21, 6, 32, 6).inside(23, 5, 30, 5).air(16, 9, 38, 9);
    s.ground([[15, 8], [17, 8], [25, 4], [29, 4], [37, 8], [41, 8]], { thick: 1 });
    s.solid(11, 10, 14, 10).solid(33, 4, 34, 9);
    s.air(27, 4, 28, 4).boards(27, 28, 4);
    s.boards(24, 32, 9);
    // ---- the house over the way: two balconies, and behind the lower one a flat. When the stairs are down it is shut, and the top flat has its chest
    s.solid(0, 15, 6, 28);
    s.boards(7, 8, 18).solid(7, 27, 8, 27);
    if (v.top) s.air(2, 22, 6, 26).inside(2, 22, 5, 26).chest(2, 27);
    else s.chest(36, 22);
    // ---- the yard: the house behind it, two lines over all of it, washing lines from wall to wall, and a coal shed
    s.solid(58, 15, 63, 28).solid(55, 15, 57, 15);
    s.air(58, 16, 61, 20).inside(58, 16, 61, 20).chest(60, 21);                   // a lit window over the end of the washing line
    s.stairs(54, 15, 7, -1);                                                      // up to the tiles at a run
    s.boards(40, 42, 13); s.stairs(48, 16, 3, -1); s.boards(49, 50, 16); s.stairs(51, 16, 1, 1, 4);
    s.stairs(43, 23, 1, -1, 4); s.boards(44, 46, 23);
    s.boards(49, 50, 25); s.stairs(51, 25, 1, 1, 5); s.boards(56, 57, 24);
    s.stairs(44, 28, 1, -1, 5); s.boards(45, 46, 28);
    s.inside(49, 31, 54, 35).solid(49, 30, 49, 31).solid(54, 30, 54, 31).boards(50, 53, 30);
    // ---- below: the low cellar with the upper one over it, the vault, and from the upper cellar a slide down to the door on the right
    s.below(0, 37, 63, 53).below(24, 36, 45, 36).below(30, 34, 39, 35).below(40, 35, 43, 35);
    s.ground([[0, 47], [6, 47], [10, 49], [16, 49], [18, 48], [24, 48], [30, 51], [44, 51], [48, 49], [52, 49], [56, 47], [64, 47]], { clear: 5 });
    s.wet(30, 43, 51);
    s.air(6, 38, 9, 46).air(10, 37, 23, 41).solid(15, 37, 15, 37);
    s.air(24, 42, 29, 47).air(30, 34, 38, 38).air(30, 40, 38, 50).air(39, 46, 39, 50);
    s.air(40, 35, 41, 37).air(42, 36, 43, 37).air(44, 37, 45, 37).air(40, 38, 57, 46);
    s.door(39, 39, 4);
    s.stairs(24, 42, 3); s.stairs(55, 47, 8, -1);
    s.boards(28, 38, 45);                                                         // a pipe
    s.solid(13, 47, 13, 48).solid(17, 40, 17, 41);                                // low walls
    s.chest(12, 42);                                                              // behind the low wall at the end of the upper cellar
    if (v.cellar) s.air(50, 36, 52, 37).boards(50, 52, 36).below(50, 36, 52, 37); // the hatch in the shed, over the slide
    // ---- who may wait here
    s.spot(14, 36, ['riot', 'tech', 'press']).spot(34, 33, ['press', 'riot', 'tech']).spot(19, 30, ['archer', 'wire']).spot(35, 27, ['tech', 'riot']);
    s.spot(51, 36, ['riot', 'press', 'tech']).spot(52, 30, ['archer', 'wire']);
    if (v.top) s.spot(20, 24, ['tech', 'riot']); else s.spot(38, 22, ['archer', 'wire'], -1);
    s.spot(31, 14, ['press', 'riot', 'tech']).spot(39, 13, ['tech', 'riot']).spot(26, 4, ['archer', 'wire']).spot(48, 8, 'drone');
    s.spot(20, 48, ['riot', 'tech']).spot(34, 51, ['press', 'riot', 'tech']).spot(41, 51, ['tech', 'riot']).spot(20, 42, ['archer', 'wire']).spot(34, 39, ['tech', 'wire']).spot(46, 46, 'drone');
  },
};
