# Palm house: notes of the scenery builder

(kept short; brought up to date after every larger step. The plan of the place itself is PLAN.md.)

## Files that are mine
- `plan.py` -> `game/rooms/palmhouse_01.json` (`REPO=$PWD python3 plan.py`)
- `art/blender/palmhouse.py`: the whole scenery. `colours.json` -> `../bin/colours.sh palmhouse < colours.json` (11 own rows)
- `way.txt` (line 1 normal, line 2 turned), `fall.js` (jump and fall tests), `stat.py`, `stat2.py`, `tools/count.py` (what costs how many triangles)
- pictures: `pics/`

## Done
- Grid after the level designer: tree makes turn 2 (fork x 16-19, standing limb x 15), hall x 12-15 open to the dome, gallery hole x 46-51, lower gap x 41-46,
  walk 46-54, root in two hops, 12 spots moved, kiosk away, waterfall x 46-49 y 8, water at -0.8. ways.sh and skips.sh were good with it.
- Scenery complete once along the whole way: fig, bough, crown, deck, walk, gallery, dome with hole, rocks, fall, pond, wreck in the pond, planks, red cloth, leap sign,
  beds, palms, plant case with orchids, cradle, lamps, signs, way-out signs, park, street on the hill with flower shop.
- Seen: day normal and turned, night normal, dusk turned.

## Decided
- Crown, palms, big leaves, orchids and long roof bars are "wheels that never turn" (`STILL`): they are not stored a second time for the mirror, but are
  still seen in the water. Saves about 20 000 triangles. In such parts no see-through colour may be used (it would be drawn solid).
- See-through colours (8 digits) are drawn SOLID in the pond's mirror, in their own colour. A colour whose last two digits are 00 takes the colour of the
  nearest hour at which it can be seen (so night orange came up in the pond by day). Therefore `palmhouse_glow` has 01 by day and the green of the glass.
- 13 own colour rows (14 allowed); `palmhouse_red` (signs, cloth, orchids) is lit by lamps at night.
- Backs of round things are not built (`finish`).
- Red arrows only where the way turns (rocks, fork) and one on the gallery; lit running figure over both ways out.

## Done after the pause (24 Dec, evening)
- ways.sh both rooms good, fall.js good (all jumps, the hole both ways).
- Built: flush threshold, door leaves with panes, taller lamp behind the door, panelled east wall with brackets, courses on the hill wall, rock steps whose
  pale rim is not cut any more, orchids on the fig (the red petals fall from them), fans of light on the ribs at night, own rows glow, halo, ray, birds on the plant case.
- Last single build: 74 288 triangles, 39 043 lines, 2.03 MB. Night pictures pics/f3 looked at: good.

## Done later the same evening
- Rims of the rock steps clean; pond without yellow streaks by day; signs with lit letters; greens with dusk colours of their own; broken panes in dark ink.
- Leap tried in the real game (players/palmhouse_leap2): runs off the edge, lands on the stone in the pond, camera follows well.
- film.sh: the test player gets through with enemies, normal 37 s, turned 26 s.
- PLAN.md rewritten to what stands there.
- Full build: normal 74 540 triangles, 39 058 lines, 2.03 MB; turned 75 509, 38 975, 2.05 MB.

## Last checks (21:22, on the build that stands in the copy now)
- ways.sh: both rooms "door reached, 150 of 150 places reached, stuck 0, no way back from 0".
- skips.sh: walls at x 20 (rows 2-21), 44, 48, 50, 56, 60: everybody comes past. Turned x 22, 28, 44: everybody comes past; x 30 rows 10-17 can be passed (that is the leap).
- wild.sh 24 3: all good. film.sh with enemies: normal 37 s, turned 26 s.
- show.sh: night 16 of 16, day 10 of 16, dusk 13 of 16, noon 13 of 16 (tours were cut at 150 s on the busy machine; tour.sh now has 480 s), whole, map. All looked at.

## Second pass (25 Dec, two builds)
- Bough: everything of limb and roots that lay over the path is pushed under it (`under()`), the pale rim shows from x 19 to 31. No red patches any more, iron straps and moss.
- Rock corner at night: a light on every step of the climb (3, 5, end of the walk at 7), cone of the lantern on rock and hill wall. By day only the lanterns are seen, not the shapes of light.
- West wall: cast palm leaves in its panels, climber, basket of ferns, a lamp behind them at night. All behind her (y .7 and more); from the plant case she can jump past the lowest leaves, they never cover her.
- Edge of the floors: cast iron and moss instead of the red stripe (`edge()`, `moss()`), also on the piece in the pond; the band on the warm wall is green now. The street keeps the red.
- Letter U: line copied from the kit (`area/art/blender/parts.py`), own override gone. Nothing else in parts.py was touched.
- Build: normal 78 169 triangles, 41 823 lines, 2.15 MB; turned 78 450, 41 736, 2.15 MB. **Only about 1 500 triangles are left.**
- ways.sh: both rooms door reached, 150 of 150 places, stuck 0, no way back from 0. The ground was not changed. Not run again: skips, wild, film.
- Pictures: `out/palmhouse/second_day`, `second_night`, `second_dusk` and `second_turned` (the last two are the turned room). The sets day, night, dusk, noon, whole there still show the first draft.
- Learned: ink is drawn .75 % of the distance nearer (about .13 cells). Flat things that overlap need .17 or more between them, else the lines of the one behind show through.
- `tools/dry.py` runs the scenery without saving and says what stands where. The first draft is in `pics/palmhouse_first_draft.py`.

## Third pass (25 Dec 06:45, one build)
- Turned room: the way is told downwards only. No OUT on the rocks and in the fork; lamps of tree deck, bough, fork and far gallery are out (`lit=1` in `globe()`, list `lanterns`); chain and round red plate before the bough and the far gallery (`shut()`, not solid); lit green box "down to the water" at the first edge and at the end of the walk (`down()`); lamp with cone over the water (`lamp_over_the_water()`); OUT at the quay (`way_out_at_the_quay()`). The cloth at the hole is green there.
- Both rooms: `shallow()` (steps of the quay under water, rings, white heron), pigeons in the pond, lamp on the quay, `thicket()` before the pale wall behind the lower gap.
- Normal room: `bars()` at both edges of both gaps, a lamp at the far edge of the upper one, nothing reaches more than .3 into a gap.
- The cradle is gone **with its board in the room file** (x 33-38, row 19), else there would be a floor nobody sees. Its pigeons are in the pond now, its enemy spot (archer, wire) is a drone at x 37.5, row 20.5. `fern_basket()` hangs higher and behind.
- New palette row `palmhouse_drowned` (the 14th, none left).
- `line=0, lift=0` on a part (this room has no lift): light one can see through that stands still and is mirrored as light, used for the cone over the water.
- `tools/draft.py` + `tools/see.py`: picture from the game's camera in seconds, without a build. `tools/budget.py` guesses the triangles, but came out up to 1 200 too low.
- Build: normal 79 799 triangles, 42 567 lines, 2.18 MB; turned **80 712**, 43 332, 2.22 MB.
- ways.sh: both rooms door reached, 145 of 145 places, stuck 0, no way back from 0. skips.sh: normal x 20, 44, 48, 50, 56, 60 and turned x 22, 26, 28 (wall from row 1), 31, 44: everybody comes past; turned x 30 rows 10-17 can be passed (the leap).
- Pictures from the game: `out/palmhouse/third_turned_night`, `third_turned_day`, six spots each. Not done: played run, wild, film, pictures of the normal room, dusk, noon (normal room and dusk only seen in `see.py`).

## Open
1. **Turned room is 712 triangles over the 80 000.** Proposal, not built: `when=1` on the four parts of `fern_basket()` (about 660 to 900 less; in the turned room it is only seen at the edge of one picture).
2. The red plates of `shut()` hang about .1 too low, the floor cuts their lower edge: `z = c.z - .54` to `- .40`.
3. At both torn ends of the gallery a small dark dash shows on the pale rim when one looks along the floor: a stub at y -.35 is drawn over it. `floor=1` on the part "torn ends of the gallery", or leave that stub out.
4. In the fork the left half of the pale edge of the boards lies in the shadow of the upright limb.
