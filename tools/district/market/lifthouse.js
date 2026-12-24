'use strict';
// The lift house: a tall warehouse with open lift shafts, between a loading yard and an alley where it rains.
// Street: in under the gatehouse, down the cart ramp and through under the loading dock, or up to the gantry, over the dock, along the gangway and out by the balcony window.
// Roofs: past the crane, through the lift hut or over it, along the terrace, over the saw-tooth roof. Below: down along the canal, or over it by the deck and the galleries.
// Up: the upper lift from the dock to the hut, the lower one from the quay to the hall. Or at a run beside it: gangway, balcony, pallet, perch, awning, roof. Down: the lifts, their shafts, or a fall into the yard or the alley.
// Half way up (rows 21 to 24) lies a storey without stairs: niche, hanging load, hoist platform, storage floor, hanging crate, perch, window to the alley. She gets there by stepping
// off the upper lift in mid-ride, or from the roofs. It stays 7 rows and more over all she can reach from the street, or there would be a way from the street to the roofs in D and B.
module.exports = {
  wide: 60,
  versions: [
    { ways: 'bs sb sr rs', upper: 1, lower: 1 },
    { ways: 'sb br rb rs', cut: 's', express: 1 },                 // one lift from the canal to the roofs: its walls cut the street in two. The yard ends in a pit that leads down to the lift
    { ways: 'sr rs', upper: 1 },
    { ways: 'bs sb rs', lower: 1 },
  ],
  draw(s, v) {
    const { upper, lower, express } = v;
    s.earth(34);
    // ---- the street: a cart ramp down into the yard, on under the dock, up into the hall, a step up to the alley
    s.ground([[0, 34], [6, 34], ...(express ? [[10, 36], [26, 36], [28, 37]] : [[15, 37], [28, 37]]), [32, 35], [50, 35], [52, 34], [60, 34]], { clear: 5 });
    s.front(6, 17, 16, 36).front(51, 17, 54, 33);
    // ---- the lift house: its two outer walls, the loading dock, the storage floor over it, and the hall
    s.air(17, 15, 50, 30).inside(17, 15, 24, 37).inside(25, 17, 50, 36).inside(37, 15, 42, 16);
    s.solid(17, 17, 17, 31).solid(50, 14, 50, 29);
    s.solid(16, 31, 27, 31).solid(17, 23, 36, 23);
    s.air(17, 26, 17, 30); if (!express) s.air(17, 18, 17, 22);        // doors to the yard, one over the other
    s.air(50, 17, 50, 21).air(50, 25, 50, 28);                     // windows to the alley, over the gate
    s.stairs(35, 35, 4, -1); s.boards(34, 43, 31).boards(46, 49, 29);             // from the hall up to the dock, the gangway, the balcony
    s.solid(35, 21, 36, 22).solid(40, 22, 43, 23).solid(46, 22, 50, 22);          // a crate in the storage, one on its hook, the perch at the window
    // ---- the roofs: a sunken terrace, the saw-tooth, a valley, and the lift hut with a catwalk
    s.solid(17, 15, 24, 16).solid(25, 16, 32, 17);
    s.ground([[33, 16], [39, 13], [43, 13]], { thick: 2 }).solid(42, 13, 42, 17);
    s.solid(43, 16, 45, 17).ground([[46, 16], [50, 14]], { thick: 2 });
    s.house(17, 24, 9, 15, { doors: [['l', 15], ['r', 15]] });
    s.boards(25, 32, 11);
    // ---- the gatehouse on the left and the neighbour on the right: she comes in under both
    s.solid(0, 15, 5, 28).inside(0, 29, 5, 33);
    s.solid(54, 15, 59, 16).solid(55, 17, 59, 28).inside(55, 29, 59, 33);
    // ---- the yard: the crane over it with a load on its hook, the hoist platform, or a plank up to the load, and the gantry in front of the dock
    s.solid(8, 13, 9, 13).boards(10, 16, 13).solid(8, 24, 10, 25).boards(express ? 13 : 14, 16, express ? 29 : 23);
    s.boards(9, 13, 32);
    // ---- below: a shore that slopes into the canal, a deck with a hatch over it, a slipway up to the barge, the quay, and two galleries over them
    s.below(0, 38, 59, 53);
    s.ground([[0, 47], [6, 47]], { clear: 5 }).air(6, 40, 27, 50).air(28, 38, 49, 50).air(50, 43, 53, 46);
    s.ground([[50, 49], [54, 47], [60, 47]], { clear: 4 }).air(54, 42, 59, 46);
    s.solid(9, 45, 23, 45).air(12, 45, 15, 45).boards(12, 15, 45);
    s.ground([[6, 47], [12, 50], [15, 50]], { thick: 3 }).ground([[22, 51], [26, 49], [38, 49]], { thick: 2 }).solid(26, 50, 37, 50).solid(35, 47, 37, 48).solid(41, 49, 49, 50);
    s.stairs(24, 45, 2, 1); s.boards(28, 33, 43).boards(38, 44, 45);
    s.wet(15, 21, 51).wet(38, 40, 51);
    // ---- the upper lift, and for whoever does not want to wait a pallet in the hall and an awning in the alley; the express in its place; or crates on whole floors
    if (upper) { s.air(19, 10, 22, 30); s.lift(19, 22, 15, 31); s.boards(41, 44, 26).boards(51, 53, 19); }
    if (express) {
      s.air(19, 10, 22, 44).below(19, 38, 22, 44); s.lift(19, 22, 15, 45);
      s.solid(17, 24, 18, 39).solid(23, 24, 23, 39).solid(24, 32, 27, 36).air(16, 31, 16, 31);             // walled in where it passes the street
      s.air(14, 36, 16, 39).below(14, 37, 16, 37);                                       // the pit: whoever falls into the yard walks on, drops down here and stands beside the lift
    }
    if (!upper && !express) s.solid(19, 14, 22, 16).solid(20, 21, 22, 22).solid(19, 29, 22, 30);
    // ---- the lower lift with a ledge in the side of its shaft, or the shaft filled up to a heap in the hall
    if (lower) { s.air(45, 30, 48, 48).below(45, 36, 48, 37).air(49, 38, 53, 41).solid(49, 42, 53, 42); s.lift(45, 48, 35, 49); }
    else if (express) s.solid(45, 33, 48, 37).solid(45, 38, 53, 40);
    else s.solid(45, 33, 48, 37).air(49, 38, 53, 41).solid(49, 42, 53, 42);
    // ---- treasure: in the storage; in the niche over the gate, or on the load of the crane and on the stub of the dock; on the ledge beside the lower shaft
    s.chest(30, 23);
    if (express) s.chest(8, 24).chest(24, 31); else s.air(2, 19, 5, 23).inside(2, 19, 5, 23).chest(4, 24);
    if (!express) s.chest(52, 42);
    // ---- who may wait here: under the dock, on it or on the gantry, in the hall, on the balcony, in the storage and on the crate; on the roofs; below
    s.spot(express ? 11 : 22, express ? 36 : 37, ['riot', 'tech'], -1);
    s.spot(37, 35, ['press', 'riot'], -1).spot(41, 35, ['tech', 'riot'], -1).spot(46, 29, ['archer', 'tech'], -1);
    if (express) s.spot(12, 32, ['archer', 'wire'], -1); else s.spot(26, 31, ['tech', 'riot'], -1);
    s.spot(29, 23, ['press', 'riot'], -1).spot(42, 22, ['archer', 'wire'], -1);
    s.spot(23, 9, ['archer', 'wire'], -1).spot(29, 16, ['press', 'riot', 'tech'], -1).spot(32, 16, ['tech', 'riot'], -1).spot(41, 13, ['archer', 'wire'], -1).spot(47, 7, 'drone');
    s.spot(express ? 13 : 18, 45, ['tech', 'riot'], -1).spot(20, 51, ['riot', 'tech'], -1).spot(30, 49, ['press', 'riot', 'tech'], -1).spot(38, 45, ['archer', 'wire'], -1).spot(36, 40, 'drone');
  },
};
