'use strict';
// Stalls: a sunken market lane between an old house on arches and a tea house, and over it a broken piece of highway.
// Street: under the arches, down into the lane, through the stalls or over their awnings, up the steps and through the tea house.
// Roofs: up a plank onto the highway, over the gap where it broke (thirty rows down to the lane), and down onto the tea house. Or in the dry, under it.
// Below: along the canal and under a bridge, or over it all from slab to slab.
// Up: the outside stairs to the balcony, through the old house and up its attic stairs; or by the skylight of the tea house. Down: a trapdoor in its floor, and the cellar stairs.
module.exports = {
  wide: 66,
  versions: [
    { ways: 'bs sb sr rs', up: 1, hatch: 1 },
    { ways: 'sr rs', up: 1 },
    { ways: 'bs sb rs', hatch: 1 },
  ],
  draw(s, v) {
    s.earth(34);
    // ---- the street: under the arches, two rows down into the lane, five up to the tea house, three down to the door on the right
    s.ground([[0, 34], [8, 34], [12, 36], [25, 36], [35, 31], [49, 31], [55, 34], [66, 34]], { clear: 8 });
    // ---- the old house on its arches: a room with a balcony door. Two flights turn in it and lead out through the roof, with a chest under them. Without them it is a dead end
    s.front(12, 17, 35, 35);
    s.solid(0, 15, 12, 28).inside(1, 17, 11, 26).air(1, 17, 11, 26);
    s.door(12, 27, 5); if (v.hatch) s.chest(2, 27);
    if (v.up) {
      s.air(1, 16, 11, 16).air(8, 15, 11, 15).inside(1, 16, 11, 16).inside(8, 15, 11, 15).boards(8, 11, 15);
      s.stairs(10, 27, 4, -1); s.solid(2, 23, 2, 23); s.stairs(3, 23, 4, 1); s.boards(11, 11, 19);
    }
    // ---- the tea house: ground floor, a gallery round the hall, an upper floor under the roof
    s.house(36, 58, 15, 31, { doors: [['l', 31], ['l', 25]] });
    s.solid(58, 17, 58, 28).inside(36, 29, 57, 33);
    if (v.hatch) s.solid(58, 18, 65, 27); else s.solid(58, 25, 65, 27).inside(58, 18, 63, 24).door(58, 25, 5).chest(61, 25);       // a store room at its back
    s.solid(37, 25, 43, 25).solid(51, 25, 57, 25).solid(45, 20, v.up ? 52 : 57, 20);
    s.boards(44, 50, 28).boards(38, 43, 22);
    if (!v.up) s.chest(55, 20);
    // ---- the roofs in the dry: over the lane from board to board, up over the raised attic of the tea house, down to the door
    s.solid(0, 15, 0, 15);
    s.boards(13, 16, 15).boards(20, 25, 17).boards(31, 35, 15);
    s.ground([[36, 15], [40, 15], [44, 13], [51, 13], [55, 15], [66, 15]], { thick: 2 });
    s.solid(59, 15, 65, 17);
    if (v.up) s.air(45, 13, 50, 15).inside(45, 14, 50, 15).boards(45, 50, 13).boards(47, 50, 17);  // the skylight
    // ---- the highway: a plank up to its fallen end, the gap, and the end that still stands. It sags towards the tea house
    s.front(18, 8, 21, 16).front(38, 7, 41, 14);             // what is left of its pillars
    s.stairs(6, 15, 2); s.boards(10, 11, 13);
    s.ground([[12, 9], [14, 9], [23, 6], [26, 6]], { thick: 2 });
    s.ground([[31, 6], [37, 6], [43, 4], [48, 4], [54, 7], [56, 7]], { thick: 2 });
    s.chest(46, 4);
    s.solid(57, 11, 59, 11);                                 // a slab that fell off it: the step up from the tea house
    // ---- the stalls: awnings to run over, the outside stairs up to the balcony, and over the lane into the tea house
    s.boards(15, 19, 33).boards(20, 25, 30);
    s.stairs(21, 30, 3, -1); s.boards(12, 15, 27);
    s.boards(20, 24, 24).boards(27, 30, 28).boards(31, 35, 25);
    // ---- the canal: a small basin, a landing, a deep one under a bridge. Over it slab, planks, bridge, and a shelf over the door
    s.below(0, 37, 65, 53);
    s.ground([[0, 47], [8, 47], [14, 50], [18, 50], [20, 49], [25, 49], [29, 51], [40, 51], [46, 48], [56, 48], [58, 47], [66, 47]], { thick: 3, clear: 7 });
    s.air(9, 38, 45, 45);
    s.wet(14, 17, 50).wet(29, 39, 51);
    s.solid(11, 44, 15, 44).boards(18, 23, 42).solid(30, 45, 42, 45);
    s.air(50, 38, 57, 44).boards(52, 57, 45); if (v.up) s.chest(55, 45);
    if (v.hatch) {                                           // the cellar stairs: from the shelf onto a ledge, up two flights, and out by a trapdoor in the tea house
      s.air(38, 31, 45, 38).boards(38, 45, 31).air(46, 32, 48, 42).air(49, 33, 50, 42).air(51, 34, 52, 42).air(53, 35, 54, 42).air(55, 36, 57, 43);
      s.below(38, 33, 50, 43).below(51, 34, 52, 43).below(53, 35, 54, 43).below(55, 36, 57, 43);
      s.solid(45, 43, 47, 43).stairs(48, 43, 3, 1);
      s.solid(54, 40, 57, 40).stairs(53, 40, 7, -1);
      s.boards(38, 39, 33);
    }
    // ---- who may wait here
    s.spot(17, 36, ['riot', 'tech', 'press'], -1).spot(23, 36, ['tech', 'riot'], -1).spot(23, 30, ['archer', 'wire'], -1).spot(46, 31, ['riot', 'press', 'tech'], -1).spot(40, 31, ['tech', 'riot'], -1);
    s.spot(54, 25, ['archer', 'wire'], -1).spot(50, 20, ['tech', 'riot'], -1).spot(28, 21, 'drone');
    s.spot(38, 15, ['riot', 'tech'], -1).spot(49, 13, ['press', 'riot', 'tech'], -1).spot(23, 17, ['archer', 'wire'], -1).spot(34, 6, ['tech', 'riot'], -1).spot(44, 4, ['archer', 'wire'], -1);
    s.spot(22, 49, ['tech', 'riot'], -1).spot(33, 51, ['press', 'riot', 'tech'], -1).spot(37, 51, ['tech', 'riot'], -1).spot(38, 45, ['archer', 'wire'], -1).spot(53, 45, ['wire', 'archer'], -1).spot(26, 43, 'drone');
  },
};
