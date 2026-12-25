# theatre: notes for the second and last pass

Started 24 Dec 2026, 21:05 UTC. Read this first when the work was cut off. The ground plan is in PLAN.md, the list of things to do came from the coordinator (below, in short).

## Third pass (25 Dec 2026, last build 06:46 UTC): the two gaps show how wide they are
Order: rule o of the brief, after a first-time player missed both jumps once. One build, `pics/ed/e6.py` (applied, never run it again; the state before it: `pics/theatre_before_e6.py`, `pics/plan_before_e6.py`, `pics/theatre_01_before_e6.json`).
- **Roof hole x 45-49** (was 44-49), turned x' 29-33. The left edge moved, not the right one: with 44-48 the long drop of the turned room is caught by the far edge of the catwalk (drop.js).
- **Catwalk gap x 41-45**, both ends level at height 11 and solid. The drooping tip is gone from the grid and from the picture.
- All four edges carry the same mark (`brink`): bars round the corner, yellow line on the floor, striped post. The flat top ends exactly at the edge of the grid, only the sloping rim (0.12) lies beyond.
- Beyond the roof hole: the work lamp on three legs (it hung in the hole before) and FINALE with its arrow (normal room only). Beyond the catwalk gap: a caged bulb on the post (normal room only; the turned way leads down).
- Seen through the hole, nothing lies at the height of the floor: the painted sky goes higher, the bar of the moon and the gilded rail end before it.
- Lift: boards up to 62.28, plate from 62.34, one line from front to back. She is carried from x 62.0 on (her middle).
- Boat: yard and sail lashed upright to the mast.
- `pics/ed/look.py SCRIPT.py PREFIX "x,row,dir[,~];..."` draws a preview in 3 seconds without Blender and without a build (flat day colours, no shadows, no van).
Checked after the build: ways both ways round (178 of 180 places, only the chimney top is never reached), skips, jump.js, both jumps in the game. Pictures: `pics/ha` `pics/hb` (day, normal and turned), `pics/hn` `pics/hm` (night).
**Older numbers below give way to these.**

## State (25 Dec 2026, 05:53 UTC): finished
All eleven points are built. Last build 25 Dec 05:46 UTC, both ways round, newer than every source: theatre 42,366 triangles, theatre_flip 42,621, 1.03 MB each. `ways.sh` after it: both ways round door reached, 177 of 179 places, stuck 0 (only the chimney top is never reached, on purpose).

| | item | state |
|---|---|---|
| 1 | frame for the stage: gilded rail, scalloped red valance, gold posts | seen (c/03, ct/02). Broken off at the roof hole, only a dark core runs on |
| 2 | gap in the catwalk 4 cells, sail furled | seen (c/03) and measured before (jump.js: a plain running jump gets across from 2.5 cells before the edge to 0.5 behind it) |
| 3 | way back: the hole in the roof is the way, boards point down there, way.txt line 2 follows it | seen (ct/00 to ct/04, cu/00 to cu/03) |
| 4 | end: awning with posts before the gate, torn moon bill and lamp on a wall of its own | seen both ways round (cv/03, t/00) |
| 5 | rope room: winch on legs with a drum, air shaft, board FINALE | seen (cv/00, cv/01) |
| 6 | ceiling under the eaves: one slope, three rafters | seen (c/02, cv/00) |
| 7 | red stripe only on the street; gutter, joist ends, rivets | seen (cu/02, c/02, c/03, cv/00) |
| 8 | clear noon: stage colours keep the rainy-day values, one patch of sun | seen (cn/00, cn/01) |
| 9 | night on the roof: light under OPERA, reflection, short skylight beam | seen (cx/00, night/00) |
| 10 | audience: six silhouettes in two groups | seen by day, noon, sunset and night (c/00, cn/00, cs/00, cx/01) |
| 11 | small things: no 3 on a crate, rock deck, lamp arms at OPERA, dormers, lift plate | seen (c/01, c/00, cx/00, cv/02, c/01) |

Change sets: `pics/ed/e1.py` to `e5.py` are applied, never run them again.

### Mended in the last build (e5.py)
Letter U from the area's parts.py. Dark strips on the pale stage edge beside the rock. Stray lines at the lift and where the hanging end joins the catwalk (that piece is one part now, floor=2). The 3 of ACT 3 touched its frame. Audience grey at noon (now the row `under_drip`, dark at noon as well). Parapet, railing and gable of the roof poked into the wing behind ACT 3. The reflection of OPERA looked like bricks.

## Where the state before this pass is kept
`pics/theatre_pass1.py`, `pics/plan_pass1.py`, `pics/PLAN_pass1.md`, `pics/way_pass1.txt`, `pics/rows_pass1.json`, pictures `pics/out_pass1/`.

## Decisions
- Gap of the catwalk: the right edge moved from x 46 to 45, the hanging tip stayed (x 41). So the roof hole (44-49) lies over open air from 44 to 45 only: who lets go at the edge lands on the catwalk, who keeps running falls past it to the stage.
- The moon hangs at x 42.9 (was 44), in the middle of the new gap.
- Turned room: the drop through the hole is the way. The only boards there are two of one kind, a big arrow down (at the hole and at the broken catwalk edge). ACT 3 and FINALE do not exist in the turned room.
- The gilded rail stops with ragged ends at the hole, otherwise it looked like a step from the roof.
- A part that is not a floor and stands at -1.5 < y < 0 is drawn over all floors, and so are the lines of every floor=1 part there. So dark undersides stay lower than the pale edge, and pits have no lines.

## Numbers in PLAN.md, drops.txt, checks.txt and pics/map*.png that are older than this pass
Gap of the catwalk x 41-45 (not 41-46). Moon at x 42.9 (not 44). Boards: ACT 3 at x 59.45, FINALE at x 17.55 instead of the painted arrows; turned: a board with an arrow down at the hole (x 47.5) and at the broken edge (x 44.2). Audience, frame, eaves, awning: only described here.

## Not run in this pass
skips.sh, wild.sh, show.sh, and no look at a fight. The sheets in SW/out/theatre are still those of the first pass.

## Open points
- Turned room: the board at the broken edge covers a small part of the moon. At x' 40.5 the brick pier hides the upper corner of the O of OUT, at x' 46.5 the board is free (cu/00).
- The hat of the tall man covers half a footlight from some spots.
- Small dark ticks on the pale edge of the catwalk come from the beams below it; they look like joints of the plates.
- At sunset the audience is dark brown on brown: one still reads it by the bright rim, but it stands out less than at the other hours (cs/00). The forenoon was not looked at.
- The end of the left curtain's cord shows as a few short strokes beside the gold post (cu/01, from the dressing room). Seen after the last build, not mended.
- Street sign with the three neon characters: mended by the coordinator (parts.py from area, build of 05:57).
theatre: second pass of 25 Dec, last build 05:57 with the mended sign (parts.py from area)
