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

## Open: second pass (do not build before the coordinator says so, a first-time player walks through the copy)
1. **The pale rim of the bough is hidden** at x 19-29 (out day/09, night/09): the round back of the great bough lies in front of the path's edge. Same cause as at the
   rocks: what is no floor and lies at y < 0 is drawn over the front strip of a floor. In `bough()`, let the back of "great bough" and "roots round the bough" stay
   0.5 below the path for y < 0.3, then the rim `palmhouse_bark_lip` shows along the whole way. Check with `tools/near.py`.
2. **Night, rock corner with the sign TOP** (night/05, 06) is dark and empty (coordinator): the lantern at x 62, h 10.6 gets a cone on the wall of the hill and the
   rock behind her, a pool on the terrace at 5, and its light on the edge of the step at 3 and of the walk.
3. At the fork a third of the picture is the bare inside of the west wall (dusk/08, night/10).
4. What the first-time player stumbles over.
