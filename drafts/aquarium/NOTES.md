# Aquarium: notes of the builder (25 Dec, third pass: one build, one thing left over)

## How to go on
- Ground: `plan.py` (writes game/rooms/aquarium_01.json). Scenery: `art/blender/aquarium.py`. Colours: `python3 colours.py | bash ../bin/colours.sh aquarium` (14 rows, all used).
- Build: `bash ../bin/build.sh aquarium` (ONE=1 only the normal room; then the turned room is empty until a full build). Pictures: `./t.sh OUT 13 1 "x,row,dir;..."` or `./t.sh OUT 18.9 1 n` (turned room), into pics/.
- `edit.py FILE` replaces whole functions in aquarium.py by those in FILE.
- PLAN.md is the plan as built. way.txt: 15 spots each way.
- When the machine is busy, the day pictures (full size) run into the 150 seconds of tour.sh and some are missing: run `show.sh aquarium day` alone.

## Done
- Grid: all points of the level designer (grating, crown on the tunnel, two fish, long rock, arched footbridge, cage on the pump deck, no filter housing, fin, cove wet, sand lamp only in the turned room, tram and street, shorter skeleton).
- All of the scenery, signs both ways, lamps, enemies' spots, birds, dry floors.
- After the break: stray ink lines in the water gone, pale band and rocks go round the corners of the tank, three enamel lamps with light over the bridge, pale line in all signs, plate over the doors (turned room) put right, contact shadows in the cove, slivers at both ends of the tunnel closed.
- Final lift code is in; the cabin looks right below, above and in between.

## Second pass (25 Dec), after the first-time player
- Floor edge: `water_line()` draws a strip of painted water (rows aquarium_far and aquarium_mid) along the hall, tunnel, bridge, rocks and footbridge. `red_line()` is only left on the plaza (x 3-9) and on the terrace.
- `grating()`: two versions, when=1 hatch closed and weak light, when=2 hatch open, bright light under the bars, a halo and four beams that leave the picture at the top. Rain runs through it (two lines in `S.says["edges"]`). Diver sign: lit, radius 1.32, x 70.85. The lamp of the footbridge has no light in the turned room.
- Empty tank: two floodlights in the sand, a lid of bars behind the grating (y 2.1 to the ring) that one sees lit from below, stripes of sun on the sand by day, a broken glass rim at x 64-65 behind the line on which she runs.
- `turning_point()`: second arm on the cove lamp, light on the top rock, lit plate 2F left / EXIT right. Nothing stands before it, neither seen from the rock nor from the sand.
- Lift: the cabin has a radius of 1.90 (x 11.10 to 14.90), the shaft is x 11 to 15. The rails stay where they were.
- Signs: hall 2F goes on, then up. Arrows that turn a corner are thinner, and no arrow runs over the line inside its board any more.
- parts.py: the letter U from SW/area, nothing else. SW/area changed neon() (arms of the sign) after that, at 05:55 UTC; this copy has the older neon(), but the aquarium does not call it.
- Not changed: the grid, the spots, the birds, the colours.
- Pictures of this pass: pics/d1 to d5 (day), pics/n1 to n3 (night). The full sets in SW/out/aquarium are older than this pass.

## Last checks, with the last build of the second pass
- 46,921 triangles, 26,734 lines, 1.06 MB; turned 48,220, 27,050, 1.08 MB. ways: 194 of 194 both ways, stuck 0, no way back from 0.
- Lift with the first player's own keys: at x 15.003 she stands beside the cabin and nothing moves, half a step to the left (14.66) it takes her up.
- Turned: 1.2 s to the right, down and jump on the grating, she lands on the sand (row 22). skips, wild, film and show were not run again.

## Third pass (25 Dec): the hatch is a real hole
- Grid, row 11, x 65-69: `=...#`. Hole x 66 to 69. The cell at the bridge is boards on purpose: with a solid one she pulls herself up at it in 32 of 38 runs on the way back (`node pics/hole.js`). Side effect: down and jump goes through that one cell.
- `grating()` is new, the same both ways round. `cylinder()`: `heap()` is the height of the sand, a broken pane, `fish_plate()`, no bolts and no collar any more. Running man: on the pier over the doors.
- Birds: `node pics/trace.js > pics/trace.json; python3 pics/birds3.py` says which flock flies across which sign. Six from the low rock now sit on the balcony. Also moved, not ordered: the terrace flocks (flew across the diver sign and the hatch), the one by the turnstiles (new sign), the one that stood in the slope of the footbridge. 44 birds, before 47.
- `pics/peek/peek.py`: preview in seconds without a build. It does NOT know the drawing order of floor=1 and floor=2: that is how the fault below got through.
- Last build: 47,395 triangles, 27,624 lines, 1.09 MB; turned 48,430, 27,780, 1.11 MB. ways: 191 of 191 both ways, stuck 0. skips: with a wall in the tunnel, at the foot or on the bridge the door is not reached, so nobody gets up through the hole.
- LEFT OVER: from the bridge (x 61) the end face of the terrace slab is drawn over the far piece: only one of its four gold stripes is whole, and most of its pale front edge is gone. Lamp and brass beam of that edge are whole. Counted in pics/r1 and r2: three of four at the near edge (x 65.5) and on the way back (x' 8.0 and 10.6).
  Cause, read in art/ink/place.py line 100: `grating()` is floor=2, so all of it lies in the layer behind her. The terrace is floor=1, and its end face at x 70 is 1.0 high, so that face lies in the layer in front of her, over the grating. Idea, NOT tried: floor=2 for the part "terrace" too, then a full build and the same pictures.
- Pictures: normal room by day (pics/r1), turned room at night (pics/r2). The other two only in the preview.
- Not done: the two plays in the game (run on and fall; one held jump over the hole), wild, film, show.

## Checks of the first pass
- 41,271 triangles, 26,382 lines, 1.00 MB; turned 42,062, 26,544, 1.02 MB. 14 own palette rows.
- ways: 194 of 194 both ways, stuck 0, no way back from 0. wild 24: all good.
- skips: no turn can be skipped on the way up; only the high rock (x 58) can. Turned: terrace and foot cannot be skipped, the rest can, because the drop and the long way both work.
- film: normal 42.4 s, life 93; turned 34.2 s, life 100; no script errors.
- show.sh: 15 pictures each for day, night, dusk, noon; whole, whole_night, map.

## Decided
- The game puts its own gate wall with a running figure and an arrow at both doors, so terrace and plaza have no sign of their own for "out".
- Arrows are parts of their own with when=1 / when=2 and never `reads`; texts are `reads=1`.
- The diver sign is there only in the turned room. Hatch, beams and floodlights are there both ways.
- Parts whose edges lie directly behind the painted ends of the tank have line=0; the few lines that are wanted are drawn with wire.
- Hole in the lid: hopped over on the way up, fallen through on the way back.

## Open (if the owner chooses this place)
- The big fish does not turn round, it drifts to and fro. A turn would need game code.
- By day the light through the hole is faint against the bright sky.
- Whoever stops with one foot on the rim of the lift (x 15.0 to 15.3) still does not ride.
- Whether the drop is now found by somebody who has never seen the place: not tried again.
- Not tried: browser, phone, a person who plays.
