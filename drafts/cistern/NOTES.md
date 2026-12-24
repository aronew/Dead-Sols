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

## Done on 24 Dec, after 20:44 (e8.py, e9.py)
- Leap, landing in the basin, ride up and getting off at -7 played by hand in the real game: works.
- Left wall of the shaft comes to the front (was a black hole with a ring across it). Pillar heads with a collar (light had teeth). Scaffold on brackets (no posts before her). Light in the cabin of the hoist and under its lamps. Day on the first pillar, lamps glow a little by day too.

## Open
- turned room at dusk, noon: look
- PLAN.md to the truth
- final pictures, ways, skips, wild
