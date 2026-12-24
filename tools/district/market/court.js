'use strict';
// Court: a deep well between a tall old house and a wash house, open from the sky down to the canal. A leap from the beam of the hoist, and she falls 42 rows into the water.
// The well has three lanes: stone ledges on the left, nothing at all in the middle, and on the right wooden galleries, one above the other, that a slam breaks through.
// Roofs: through the attic, over the well to the terrace, through the stair hut; or over the ridge, from the tip of the hoist to the pergola, and over the hut.
// Street: down into the hall, up a stone bridge that has broken in the middle, through the wash house; or by the first floor and from gallery to gallery.
// Below: a flooded cellar, the canal, the washing floor; or along the stone shelf and over the landing stage.
// Up from the canal: a flight in the wash cellar, back along a ledge into the well, and with a leap over the shaft to the broken bridge.
// Up from the street: from the first floor up the great flight, over the whole well into the loft, and back up the next flight to the terrace.
module.exports = {
  wide: 58,
  versions: [
    { ways: 'rs sb', vault: 1, landing: 1 },      // the well is open, and nothing leads up
    { ways: 'rs sb bs', cellar: 1 },              // the wash cellar is open too: a way back from the canal to the street
    { ways: 'sr rs', square: 1, landing: 1 },     // the well is paved over at the street, and the great flight hangs in it
  ],
  draw(s, v) {
    const room = (...box) => s.air(...box).inside(...box), dark = (...box) => s.air(...box).below(...box), yard = (...box) => s.air(...box).front(...box);
    // ---- the two houses and the ground under them are one block. Everything else is cut out of it, first of all the well
    s.earth(15);
    yard(20, 10, 37, v.square ? 35 : 49);

    // ---- the tall house. The attic opens on a ledge in the well. The roof over it climbs to the ridge and runs out over the well: the beam of a hoist, the place to leap from
    s.inside(8, 12, 19, 16).inside(11, 11, 19, 11).inside(14, 9, 19, 10);
    s.ground([[6, 15], [8, 16], [18, 16], [20, 17], [24, 17]], { thick: 1, clear: 4 });
    s.ground([[7, 11], [8, 11], [14, 9], [17, 9], [20, 8], [26, 8]], { thick: 1 });
    s.air(14, 9, 16, 9).boards(14, 16, 9);                                              // a window in the roof: she breaks through it into the attic
    room(15, 18, 19, 21); s.solid(20, 22, v.square ? 25 : 22, 22).chest(16, 22);        // a room whose only door is a ledge in the well: she sees it as she falls past
    room(6, 23, 18, 29); room(19, 25, 19, 29);                                          // the first floor. From its door a step leads up to a gallery
    if (!v.square) s.ground([[18, 30], [20, 29]], { thick: 1 }).boards(20, 24, 29);
    if (v.landing) { room(2, 21, 9, 25); s.chest(2, 26); }                              // what is left of the stairs in it: the landing over the door
    room(0, 29, 7, 33); room(6, 31, 19, 35);                                            // the hall on the street
    room(12, 30, 15, 30); s.boards(12, 15, 30);                                         // and a hatch between the two

    // ---- the wash house: a roof terrace with a pergola, a hut over the stairs, a loft, a high hall on the street
    s.air(38, 15, 41, 15).boards(31, 37, 16).boards(31, 38, 12);
    room(42, 15, 49, 16); s.inside(42, 10, 47, 14).solid(42, 9, 47, 9);                 // the hut: over the head of the stairs she leaps in on boards, or she runs over its roof
    s.boards(44, 49, 14).solid(51, 11, 51, 11).boards(48, 50, 11).stairs(51, 15, 1, -1);  // a small roof over its door is the step up to the big one
    room(38, 17, 55, 20); room(50, 16, 55, 16); room(44, 21, 55, 21);                   // the loft and its flight up to the terrace
    s.ground([[38, 21], [44, 21], [46, 22], [56, 22]], { thick: 1 }); s.stairs(53, 22, 6, -1);
    if (!v.square) s.boards(31, 35, 22).stairs(36, 22, 1, 1);                           // its gallery catches whoever leaps too short on the roofs
    room(39, 24, 47, 31); room(38, 25, 38, 31); room(48, 28, 57, 33);                   // the hall, its gallery, and a drying rack
    s.boards(32, 39, 29).boards(43, 46, 29);
    if (v.cellar) { room(48, 23, 55, 26); s.chest(52, 27); }                            // a room over the door

    // ---- the street
    s.ground([[0, 34], [6, 34], [10, 36], [19, 36]], { thick: 2 });
    s.ground([[38, 32], [48, 32], [52, 34], [58, 34]], { thick: 1 });
    if (v.square) {                                                                     // a small square, the awning of its stalls, and the great flight from the door of the first floor
      s.ground([[19, 36], [20, 36], [24, 34], [34, 34], [38, 32]], { thick: 3 });
      s.boards(24, 31, 31).stairs(20, 30, 9, 1);
    } else {                                                                            // half a stone bridge, a gap, and planks on the other side
      s.ground([[19, 36], [25, 33], [26, 33]], { thick: 2 });
      s.boards(31, 33, 34).stairs(34, 34, 2, 1);
    }

    // ---- below: a flooded cellar with a stone shelf, the canal, and up a long slope the washing floor with its landing stage. In B it lies low and is under water
    dark(0, 42, 5, 46); dark(2, 38, 19, 48); dark(38, 39, 55, 47); dark(56, 42, 57, 46);
    if (v.square) dark(20, 38, 37, 49);
    s.ground([[0, 47], [6, 47], [10, 49], [18, 49], [20, 48], [23, 48]], { thick: 3 });
    s.ground(v.cellar ? [[23, 50], [34, 50], [38, 48], [47, 48], [49, 47], [58, 47]] : [[23, 50], [30, 50], [40, 45], [48, 45], [52, 47], [58, 47]], { thick: 3 });
    s.wet(10, 17, 49).wet(23, v.cellar ? 33 : 29, 50); if (v.cellar) s.wet(38, 46, 48);
    s.solid(11, 43, 13, 43).boards(14, 17, 43).solid(18, 43, 23, 43).boards(v.cellar ? 32 : 31, v.cellar ? 41 : 37, v.cellar ? 45 : 44);
    if (v.cellar) {                                                                     // the wash cellar is open up to the street: its flight, the ledge, the gallery in the well
      dark(39, 33, 47, 40); dark(38, 33, 38, 36); dark(45, 35, 55, 40);
      s.boards(50, 53, 41).stairs(42, 45, 4, 1); s.solid(38, 37, 44, 37).boards(31, 37, 37);
      dark(2, 37, 6, 40); s.solid(2, 41, 6, 41).chest(3, 41);                           // and a shelf over the door on the other side
    }
    if (v.vault) { dark(38, 33, 45, 36); s.boards(34, 37, 37).chest(44, 37); }          // a vault under the hall: down through the planks of the bridge
    if (v.square) { dark(38, 36, 55, 40); s.solid(48, 40, 55, 40).chest(53, 40); }      // a shelf over the door

    // ---- who may wait here
    s.spot(16, 16, ['press', 'riot', 'tech'], -1).spot(23, 8, ['archer', 'wire'], -1);
    s.spot(38, 16, ['riot', 'tech'], -1).spot(45, 9, ['archer', 'wire'], -1);
    s.spot(19, 22, ['tech', 'wire', 'archer'], 1).spot(47, 22, ['riot', 'tech'], -1);
    s.spot(12, 36, ['riot', 'press', 'tech'], -1).spot(15, 30, ['wire', 'tech'], -1).spot(42, 32, ['riot', 'press', 'tech'], -1);
    if (v.square) s.spot(27, 34, ['tech', 'riot'], -1).spot(32, 34, ['press', 'riot', 'tech'], -1);
    else s.spot(37, 29, ['wire', 'archer'], -1).spot(46, 32, ['tech', 'riot'], -1);
    s.spot(12, 49, ['riot', 'tech'], -1).spot(v.cellar ? 38 : 34, v.cellar ? 45 : 44, ['tech', 'riot'], -1).spot(21, 43, ['archer', 'wire'], 1);
    s.spot(v.cellar ? 41 : 42, v.cellar ? 48 : 45, ['riot', 'press', 'tech'], -1).spot(v.cellar ? 45 : 46, v.cellar ? 48 : 45, ['tech', 'riot'], -1).spot(35, 41, 'drone');
  },
};
