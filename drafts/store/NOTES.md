# store: notes of the scenery builder (short, kept up to date)

## Files
- Ground: `plan.py` -> `game/rooms/store_01.json` (run `REPO=$PWD python3 plan.py`). Plan and reasons: `PLAN.md`. Spots for pictures: `way.txt`.
- Scenery: `part1.py` (ground, walls, carriage, roofs), `part3.py` (things, signs, lamps, neighbours, crane), `part2.py` (lift, all calls). `ONE=1 bash make.sh 5` glues them into `art/blender/store.py` and builds the normal room; `ONE= bash make.sh 5` builds both ways round. Never edit store.py itself.
- Colours: `colours.json` through `bin/colours.sh store`. 14 own rows, that is the limit.
- The letter U in `art/blender/parts.py` is the one from the copy `area` (25 Dec). Nothing else in that file is changed.

## State, 25 Dec 06:50 UTC
- After the first-time player: the gap between toy floor and train is x 49-53, 4 cells (was 49-54). The gallery came in, not the landing: a longer landing would catch her in the big leap of the turned room. The drawn floor ends where she can stand, at both gaps, in both rooms (at most 0.06 past it; thin bars at most 0.3). Red take-off stripes, normal room only: on both edges of the lower gap; at the upper gap on the plates, where she takes off, as before. At night the ones on the wet plates are faint.
- Turned room: OUT over the lit down-arrow; stripes, bulbs over the hole, flood lamp and board (RF) on the plates are only in the normal room. 1F bends right and down.
- The last cell of the basin (x 57-58) was dry in the room file and gave dust: now it is wet like the rest.
- Last build 25 Dec 06:44, both ways round: normal 60,452 triangles, 44,354 lines, 1.49 MB; turned 59,475 / 43,134 / 1.47 MB. ways on it: both ways round good, 204 of 204 places. Jumps tried in the game (player store_try_day, runs 7-11, going left): held and double from the edge, held 1 and 1.4 cells too early, double 1.8 cells too early: all land. skips ran on the first build of the day, same ground: as before. Not run on it: film, wild, show.

## Before that
- Ground unchanged from 24 Dec 20:00 (the level designer's findings) until 25 Dec 06:00.
- 24 Dec, after 20:45: torn belly of the carriage (x 37.4 to 40.2) with amber light on the fallen slab and a hanging bench; own colours for signs, arrows and benches; crane of the rescue crew in the mist behind the roof (x 30 to 53); many small line faults mended.
- 25 Dec: the store has a floor edge of its own (`house_edge`): pale rim, thin brass line, small mint tiles on a dark band, a few missing. Hall, well, fallen slab, basin, perfumes, lift, gallery, stub, terrace. Red stripe only on the platform and the carriage. The plates of the crew: one yellow line.
- 25 Dec: the first beam under the platform starts behind the sign (it hid RF and 1F from above). The fallen slab sticks out 0.14 over the edge, so no line runs through it. Big letters without lines across the strokes, round ring at the PA.
- skips, wild (24 scenes) and the test player (through in 57.7 s) ran on the build of 24 Dec 21:27, with the old gap of 5 cells: good. In the turned room five of the seven skips are open on purpose (lift, leap, over the parapet).
- `way.txt`: spots on the plates moved (44,14 and turned 29.5,14), so that she no longer stands before the sign.

## Open
- The splash in the fountain is small (two blades about 0.6 high, 10 frames). It comes from `level.wet()` and `fx.land()/splash()` in the game's code. `S.pool` does not change it: it cuts away everything below the water height in the whole place and draws one water plane from x -90 to 210, also in front of her. A bigger splash needs the code, for example a list of deep places in the room file that `fx.land()/splash()` read.
- The pictures in `out/store` are from 24 Dec 21:40, before the new edge and the new gap. Run `show.sh store` once (8 minutes).
- `film.sh` and `wild.sh` have not run since the gap is 4 cells.
- No rain falls on the small notch in the broken end of the platform, because dry roofs are rectangles.
- Seen only at four times the size: a short double line at both ends of the fallen slab (take `ends="ab"` out of fallen_slab again), two tiny notches in the ring of the PA.
- The new edge was looked at on a rainy day and at night, not at noon and not at dusk.

## Learned
- In front of her (y < 0) what lies up to 0.5 below a floor shows through it, except in a part with floor=2; under a WET floor (deck, water, hall_floor…) even that does not help, and lines up to y 0.1 show too. So beams under a wet floor are flat there and sit at the foot of the girder (`plates()`). `pics/through.py` lists such places without a build.
- Dry checks without a build: `pics/dry.py` (in Blender), then `pics/over.py` (what is drawn past the edges she can stand on), `pics/loose.py` (things left standing where floor is gone), `pics/through.py`.
- A broken edge must lean back along the line of sight from the take-off, else its far half looks like more floor (`STUB_END`, `GAL_END`, `LINE_END`, `BED_END` in part1.py).
- An edge between two painted faces (hazard, brass, mint…) has no ink line.
- In a part with floor=1, upright faces higher than 0.6 are drawn over the pale rim of the floor when they lie behind it. Put them into a part of their own with floor=2.
- Outlines less than about 0.1 behind a surface show through it.
- Taking away `p.chips` moves all other wear, because it throws the same dice: use `dice_as_before` instead.
