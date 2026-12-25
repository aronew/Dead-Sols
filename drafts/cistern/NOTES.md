# cistern: notes of the scenery builder

Brought up to date after every larger step. PLAN.md is the plan of the place, this file says where the work stands.

## How to build
`pics/part1.py` + `pics/part2.py` are the source. `pics/b.sh` puts them together as `art/blender/cistern.py` and builds (`ONE= pics/b.sh` both ways round).
`pics/colours.py` works out my palette rows: `python3 pics/colours.py > pics/rows.json && bash ../bin/colours.sh cistern < pics/rows.json`.
`pics/t.sh OUT HOUR WEATHER [1|2|"x,row,dir;..."]` takes pictures along the way (2: the turned room).

## Done
- Ground mended (hoist 27-30, threshold 31-51 at -13, scaffold 55-61). ways and skips run after that: fine.
- All masses, landmark (beam, island, tree), light day and night, signs both ways round, red rail, gatehouse, pipe, hoist, hall, pump room, quay, street, houses.
- Test player runs through both ways round (32 s and 34 s).

## Decided
- The shaft is a real half circle 14.5 deep, not the shallow ellipse of the plan: from the rim one sees down to the arches at the water.
- The ramp was made for lorries: it goes on round the whole wall and breaks off on the left at -7.
- The middle piece of the wall has no windows. It carries a gauge (bar per cell, red one every fourth) and the big figures 1, 2, 3.
- Patches one can see through are drawn solid in the mirror of the water. So near water they are cut into strips (`clear`), and lamp light on walls is paint.

- The water string: the game lets strings longer than 6.9 cells fade out. So there are two: one from the roof at x 25, and one from a rain pipe on the pillar at x 25.7 that is broken off at -8. That one lands in the basin.
- No birds on the ring behind x 24: birds only sit on floors that are walked on. The flock at the landing place does that work.
- Generator and two work lamps stand between the two big pillars (x 51-55), a step behind the way: without them the hall has no warm light.

## Done on 24 Dec, after 20:44 (pics/e8.py to e10.py)
- Leap, landing in the basin, ride up and getting off at -7 played by hand in the real game: works. With the key held she flies past the hoist and lands on the slipway at x 32.
- Left wall of the shaft comes to the front (was a black hole with a ring across it). Pillar heads with a collar (the light on them had teeth). Scaffold on brackets (no posts before her). Light in the cabin of the hoist and under its lamps. Day on the first pillar, lamps glow a little by day too.
- Stain, green and leaves have night colours of their own: at dusk the tree was beige and the stain violet.
- PLAN.md tells the place as it is built. way.txt is true.

## Last build: 21:06, both ways round
normal 73970 triangles, 31258 lines, 1.39 MB; turned 73207 triangles, 31309 lines, 1.37 MB. 14 palette rows of my own.

## Last checks, after that build
- ways: both ways round door reached, 123 of 186 places, stuck 0, no way back from 0. Never reached: only the shaft roof.
- skips: everybody comes past x 11, 44, 62, 70 (turned 5, 13, 22, 40, 50, 72). x 28 and x 36 can be left out: that is the leap.
- wild: 24 scenes in 2 rooms, all good.
- test player with the final lift code (21:40): normal, day: through in 32 s, life 91. Turned, night: through in 34 s, life 94. No script errors.
- pictures in out/cistern: night, dusk, noon, whole, map by show.sh. The day set in full size by pics/day_full.sh, because tour.sh stopped after 150 seconds then.

## Ready, but not in the build yet
`pics/e11.py`: the arrows of the signs run over their frames (on the lit OUT at the hoist even past the plate), and the U of OUT has a wedge in its left leg. The U comes from the kit: in `parts.py`, LATIN "U" has the point (.08, .30) twice. e11 mends both in my own file. Tried on a side copy (it fits and compiles) and drawn flat, not seen in the game. To use it: `python3 pics/e11.py`, then `ONE= T=3 pics/b.sh`.

## Open
- What the first-time player stumbles over (a walk through this copy began at about 21:24: do not build meanwhile).
- Weak: the left wall in the basin is a large plain field, most at noon. The front of the threshold (x 31-51) is a plain grey field in the lower third of two pictures. The thick dark wall x 43-45 is a black band in the pictures of ramp and pipe. From the rim one does not see the water.
