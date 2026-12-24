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

## Open
1. day pictures of the changes (x 9, 17.6, 42, 54), one turned picture at dusk
2. signs and orchids are dim at night: an own red row that lamps light up
3. PLAN.md still tells of the old ground: rewrite
4. real-game test of the leap (play.sh), film.sh once
5. full build both ways, ways, skips (both rooms), wild 24 3, show.sh palmhouse, look at the five sheets
6. report (SubagentHandback)
