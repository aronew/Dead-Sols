# NOTES oldtowna (planning copy for the first place of the old town)
## Done
- Read BRIEF, DISTRICTS, rooms.md, look.md, lift.gd, ways.js, the water code (place.gd, scenery.gd), plans of theatre and store. Looked at oldtown.png in pieces, at station and car park.
- Two sketches: A the dead railway (taken), B the bath house (`sketch_b.py`).
- Three rounds on A: round 1 deck 14, arm 17; round 2 more room under the track; round 3 arm 20, canal longer, stop block, tighter bend of the railway, larger and lower tiger, pillar moved out of the tiger's face, no enemies in yard and on the quay.
- `plan.py` writes `game/rooms/oldtowna_01.json`. `check.sh` -> `checks.txt`: both ways round door reached, 169 of 169, stuck 0; all 16 walls stop her, the 3 side ways are open.
- `plan.md` complete, `way.txt`, pictures in `SW/out/oldtowna/` (map, map_turned, opening, views, views_turned).
## Decided
- Railway over the noodle stand = the track she later runs on. It bends into her plane between x 16.7 and 26.5.
- Broken bridge: gap 7, arm 5 higher. Normal room 9 % get over with two jumps, turned room 100 % with one (`gap.js`).
- The top of a high lift must not lie on the main way of the normal room: it needs about 100 ticks to come up, she is there after 55.
- Tiger 10 % larger and 1.8 lower than where.py says: paws on the tower in the gap, and nearly whole from the roofs.
- Surprise: the tiger is a cat in front of an old projector, same figure, so the same movement.
## Open
- The real mirror with a hologram, the gate on the left over the opening, lift of 23 cells, enemies, everything painted. See chapter 14 of plan.md.
