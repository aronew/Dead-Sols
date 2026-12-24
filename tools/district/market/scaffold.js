'use strict';
// Scaffold: the building site. An old house has lost its front, the new one opposite has none yet, and the gap between them is full of planks and beams.
// A crane reaches over it. Its load has dropped off the hook and gone straight down through everything: columns 28 to 32 are free from the jib to the ground.
// Up: a flight of planks, a leap over the gap, through the great room of the new house, a flight and a leap back, a ramp into the old house, a last flight
// to the hook. Whoever jumps well cuts the corners. Down: wherever she likes, best of all from the tip of the crane, through hook and hole.
module.exports = {
  wide: 56,
  versions: [
    { ways: 'sr rs sb', top: 1, load: 'cellar' },     // the load has gone through the street as well: a hole, and no way back up
    { ways: 'sr rs', top: 1, load: 'street' },        // the load is stuck in the hole and closes it
    { ways: 'rs bs sb' },                             // the street has gone down with it, a slope of rubble. So has the upper half of the scaffold
  ],
  draw(s, v) {
    s.earth(34);
    // ---- dug out below: the cellar of the old house, the hall under the street, the cellar of the new house
    s.below(0, 36, 55, 53).outside(14, 0, 41, 36).front(33, 20, 41, 36).front(38, 16, 41, 19);
    s.air(0, 42, 5, 46).air(6, 37, 13, 46).air(14, 34, 41, 49).air(42, 36, 53, 49).air(54, 42, 55, 46);
    if (v.load) {
      // ---- the street has sunk into a pit with a hole in it. Under it the hall, half under water, with walkways over it
      s.ground([[0, 34], [14, 34], [20, 37], [28, 37]]).ground([[33, 37], [34, 37], [42, 33]]);
      s.ground([[0, 47], [6, 47], [12, 44], [18, 44], [26, 48], [28, 48], [32, 50], [44, 50], [50, 47], [56, 47]], { thick: 7 }).wet(33, 43, 50);
      s.boards(22, 27, 45).boards(34, 42, 46);
      if (v.load === 'cellar') {                                                    // light and rain fall through the hole onto the load. Under its lid is a chest: one slam from the jib goes that far
        s.solid(28, 47, 32, 50).air(29, 47, 31, 50).boards(29, 31, 47).chest(29, 51).outside(28, 37, 32, 50);
      }
      else s.solid(28, 35, 32, 40).boards(28, 32, 46);
    } else {
      // ---- the pit is open to the cellars: a hop down onto a flight of planks, then the slope of rubble. Between them a gap: whoever runs on drops into the passage to the left
      s.ground([[0, 34], [14, 34], [20, 37], [26, 37]]).solid(22, 37, 25, 40);
      s.ground([[36, 43], [37, 43], [45, 47], [56, 47]], { thick: 9 }).boards(26, 26, 39).boards(33, 33, 42).stairs(32, 42, 3, -1);
      s.ground([[0, 47], [6, 47], [12, 44], [17, 44], [23, 47], [29, 47], [33, 45], [36, 45]], { thick: 7 });
      for (let x = 14; x < 42; x++) for (let y = 34; s.g[y][x] === '.'; y++) s.zone(x, y, x, y, x < 33 ? 'o' : 'f');      // the rain gets in
    }
    // ---- the old house: a ground floor, a hall with a chest at the back, and an upper floor under the roof
    s.inside(0, 15, 13, 33).solid(0, 28, 13, 28).chest(3, 28);
    s.ground([[0, 15], [6, 15], [10, 13], [14, 13]], { thick: 1 }).solid(0, 15, 9, 15);
    if (v.top) s.solid(0, 16, 6, 21).solid(7, 21, 13, 21); else s.solid(0, 16, 13, 21).solid(10, 14, 13, 15);
    // ---- the new house: a cellar with a chest, a ground floor, a great room with a girder across. The stair down from it breaks off in the air
    s.inside(42, 16, 55, 33).solid(42, 34, 55, 35).ground([[42, 33], [44, 33], [46, 34]], { thick: 2 });
    if (v.load !== 'cellar') s.solid(44, 41, 53, 41).chest(50, 41);
    s.ground([[42, 28], [47, 28], [49, 29], [50, 29]], { thick: 1 }).solid(46, 22, 53, 22);
    s.ground([[38, 16], [48, 16], [50, 15], [56, 15]], { thick: 2 });
    // ---- the scaffold, lower half: planks over the pit, a flight up to the gap, the deck on its other side, and a plank to the hall
    s.boards(16, 27, 33).stairs(18, 33, 4);
    s.solid(26, 29, 27, 29).boards(33, 37, 33);
    s.solid(33, 30, 34, 30).boards(35, 37, 30).boards(14, 16, 28); s.stairs(38, 30, 2, 1);
    // ---- the scaffold, upper half: a flight out of the great room, the ramp beyond the gap, a flight out of the old house
    if (v.top) {
      s.solid(33, 24, 34, 24).stairs(42, 28, 4, -1);
      s.boards(26, 28, 23).boards(14, 15, 21).stairs(25, 23, 2, -1, 5);
      s.boards(19, 24, 18).stairs(13, 21, 3);
    }
    // ---- the roofs: planks, and the hook with its cradle
    s.boards(14, 21, 15).boards(15, 21, 9);
    s.boards(28, 32, 14).solid(27, 14, 27, 14).solid(33, 14, 33, 14);
    // ---- the crane: its foot, which she runs through, a plank up to its deck, the mast, and the jib with a chest at the tip
    s.inside(43, 11, 47, 15).solid(38, 10, 47, 10).boards(48, 49, 12);
    s.solid(43, 7, 44, 9).boards(41, 42, 7).boards(27, 34, 5).stairs(40, 7, 2, -1, 3);
    s.solid(26, 5, 26, 5).chest(27, 5);
    // ---- who may wait here
    s.spot(11, 13, ['archer', 'wire'], 1).spot(43, 16, ['riot', 'tech'], -1).spot(46, 16, ['press', 'riot', 'tech'], -1).spot(40, 10, ['archer'], -1).spot(24, 6, 'drone');
    s.spot(9, 28, ['wire', 'tech'], 1).spot(35, 30, ['riot', 'tech'], -1).spot(46, 34, ['riot', 'tech'], -1).spot(48, 22, ['archer'], -1);
    s.spot(22, 37, v.load ? ['riot', 'press', 'tech'] : ['riot', 'tech'], -1);
    if (v.load) s.spot(25, 37, ['tech', 'riot'], -1);
    if (v.top) s.spot(9, 21, ['riot', 'press', 'tech'], 1).spot(22, 18, ['archer', 'wire', 'tech'], -1);
    s.spot(14, 44, ['archer', 'wire', 'tech'], 1); if (v.load !== 'cellar') s.spot(48, 41, ['wire', 'tech'], -1);
    if (v.load) s.spot(37, 50, ['riot', 'press', 'tech'], -1).spot(41, 50, ['tech', 'riot'], -1).spot(38, 42, 'drone');
    else s.spot(25, 47, ['riot', 'tech'], -1).spot(46, 47, ['riot', 'press', 'tech'], -1).spot(38, 40, 'drone');
  },
};
