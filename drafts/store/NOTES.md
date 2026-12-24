# store: notes of the scenery builder (short, kept up to date)

## Files
- Ground: `plan.py` -> `game/rooms/store_01.json` (run `REPO=$PWD python3 plan.py`). Plan and reasons: `PLAN.md`. Spots for pictures: `way.txt`.
- Scenery: `part1.py` (ground, walls, carriage, roofs), `part3.py` (things, signs, lamps, neighbours), `part2.py` (lift, all calls). `ONE=1 bash make.sh 5` glues them into `art/blender/store.py` and builds the normal room; `ONE= bash make.sh 5` builds both ways round. Never edit store.py itself.
- Colours: `colours.json` through `bin/colours.sh store`.

## State, 24 Dec 21:12 UTC
- Ground mended after the level designer (findings 1, 4, 5, 7, 8), unchanged since. Scenery complete along the whole way.
- New since 20:45: torn belly of the carriage (x 37.4 to 40.2) with amber light on the fallen slab and a hanging bench; own colours for signs, arrows and benches (`store_sign`, `store_line`, `store_seat`); hall lamps no longer behind signs; halo behind the bird of the fountain in the air, not on the glass.
- Last build 21:04, both ways round: normal 59,745 triangles, 43,610 lines, 1.49 MB; turned 60,132 / 43,737 / 1.50 MB.
- ways and skips on this build: good (pics/checks.txt). show.sh ran at 21:11.
- Learned: in a part with floor=1, upright faces higher than 0.6 are drawn over the pale rim of the floor when they lie behind it. Put such faces into a part of their own with floor=2.

## Open
- Look at the final pictures in out/store, mend what is broken. Then wild, film, report.
