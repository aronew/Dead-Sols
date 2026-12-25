# cistern: notes of the scenery builder

Brought up to date after every larger step. PLAN.md is the plan of the place, this file says where the work stands.

## How to build
`pics/part1.py` + `pics/part2.py` are the source (`pics/e1.py` to `e15.py` are edits that are all in there: do not run them again). `pics/b.sh` puts them together as `art/blender/cistern.py` and builds (`ONE= pics/b.sh` both ways round).
`pics/colours.py` works out my palette rows: `python3 pics/colours.py > pics/rows.json && bash ../bin/colours.sh cistern < pics/rows.json`.
`pics/t.sh OUT HOUR WEATHER [1|2|"x,row,dir;..."]` takes pictures along the way (2: the turned room).
`pics/rough.py SOURCE.py OUT.png "x,floor height,dir[,~];..." [columns]` draws a quick preview from the game's camera without a build (`NIGHT=1`, `LIFT=8` or `0`).

## Done
- Ground mended (hoist 27-30, threshold 31-51 at -13, scaffold 55-61). ways and skips run after that: fine.
- All masses, landmark (beam, island, tree), light day and night, signs both ways round, red rail, gatehouse, pipe, hoist, hall, pump room, quay, street, houses.
- Test player runs through both ways round (32 s and 34 s).

## Decided
- The shaft is a real half circle 14.5 deep, not the shallow ellipse of the plan: from the rim one sees down to the arches at the water.
- The ramp was made for lorries: it went on round the whole wall and broke off on the left at -7. Since 25 Dec its first bend is gone too (see below).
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

## Done on 25 Dec, second pass (pics/e11.py to e14.py; the state before it is in pics/before2)
What the first-time player stumbled over. The ground did not change.
- Turned room, turning point at the pipe: a lit "1" with an arrow up and right on the wall over the pipe, a lamp at the cut end of the ramp (since the third pass on a post), its light on the roof of the pipe. The second "1, left" near the blank wall is gone.
- The curved landing is gone. The ramp ends in a clean cut at x 38. What is left of the old lorry ramp hangs far behind, broken at both ends.
- The hole: the sign on her side is lit and shows a falling figure over waves instead of "3, down" (normal room only). The figures 1, 2, 3 on the wall are larger and dark, the 1 stands beside her level. For that the light shaft is a little thinner by day (`cistern_beam`).
- Signs: arrows stay inside their frames, U and 3 mended. `parts.py` is a copy of the shared one (letter U, `neon` with arms that end at the side of the sign).
- Hall: the scaffold's deck is dark, has no pale edge and a grey rail; birds and warm light are down on the way.
- Red stripes are left only at the hole, at street level.
- Fronts in the water: stain line and algae, on threshold and pump room also a course of tiles with a few missing.
- The pump wheel already turned (9 degrees a second); seen in two pictures.

## Done on 25 Dec, third pass (pics/e15.py; the state before it is in pics/before3)
Four small things after a new player had walked both ways. The ground did not change.
- The hole, normal room: "2, right" on the far side is lit like the others, the leap sign is smaller (scale 0.86). Both cover about the same area now.
- The ramp's cut end: a lit "3" with an arrow down (normal room only) on the arm of a lamp post. The lamp box that looked like a step is gone.
- The hoist: yellow and black strips only on the platform, its floor is brown planks, a dark joint between it and the gallery. This replaces the stripes on the lower gallery from the second pass.
- Signs: 15 are now 11 (normal 7 to 6, turned 8 to 5). Out: "OUT" at the rim, "3, left" under the ramp, both in the arch, "1" at the pumps. Instead a third lamp in the arch. One flock of birds came down from the shaft roof to the rim (`plan.py`, only `birds` differs in the room file).

## Last build: 25 Dec 06:38, both ways round
normal 76342 triangles, 30680 lines, 1.37 MB; turned 74838 triangles, 30635 lines, 1.35 MB. 14 palette rows of my own.

## Last checks
After that build:
- ways: both ways round door reached, 123 of 186 places, stuck 0, no way back from 0. Never reached: only the shaft roof.
- skips: everybody comes past x 11, 44, 62, 70 (turned 5, 13, 22, 40, 50, 72). x 28 and x 36 can be left out: that is the leap.
- played by keys, normal, day: one short step from the gallery onto the strip (x 29.66), the hoist takes her down. No script errors.
- turned, night: that step ended at x 53.95, just before the platform (it begins at 54), and the hoist stayed. The ride up is not played again on this build.
- pictures of this build: out/cistern day, night (normal room, 8 spots from the rim to the hoist), turned_day, turned_night (8 spots from the quay to the rim).
Not of this build:
- out/cistern/old_24dec: the full sets of 24 Dec (day, night, dusk, noon, whole). `bash ../bin/show.sh cistern` makes them new. map.png and map_leap.png are still true, because the ground is the same.
- wild (24 scenes, all good) and the test player (normal 32 s, turned 34 s): 24 Dec.

## Open
- Nobody new has walked through it since the third pass.
- Turned room, on top of the hoist: "1, left", "1, up and right" and, at the lower edge of the picture, "1, up" of the stop below are in view at once.
- Normal room, on the pipe and on the lower gallery: "3, down" at the ramp and "3, down" on the hoist are in view at once.
- The 1 on the wall is pale from x 17.5, most by day, because it stands behind the light shaft there. At the edge (x 20.3) it is dark and clear, day and night.
- Weak: the left wall in the basin is a large plain field, most at noon. The thick dark wall x 43-45 is a black band in the pictures of ramp and pipe. From the rim one does not see the water.
