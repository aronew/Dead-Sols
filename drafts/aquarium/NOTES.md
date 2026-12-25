# Aquarium: notes of the builder (24 Dec, 21:25, draft finished)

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

## Last checks, with the last build
- 41,271 triangles, 26,382 lines, 1.00 MB; turned 42,062, 26,544, 1.02 MB. 14 own palette rows.
- ways: 194 of 194 both ways, stuck 0, no way back from 0. wild 24: all good.
- skips: no turn can be skipped on the way up; only the high rock (x 58) can. Turned: terrace and foot cannot be skipped, the rest can, because the drop and the long way both work.
- film: normal 42.4 s, life 93; turned 34.2 s, life 100; no script errors.
- show.sh: 15 pictures each for day, night, dusk, noon; whole, whole_night, map.

## Decided
- The game puts its own gate wall with a running figure and an arrow at both doors, so terrace and plaza have no sign of their own for "out".
- Arrows are parts of their own with when=1 / when=2 and never `reads`; texts are `reads=1`.
- The lamp in the empty tank and the diver sign are there only in the turned room.
- Parts whose edges lie directly behind the painted ends of the tank have line=0; the few lines that are wanted are drawn with wire.
- Grating: walked over on the way up, dropped through (key down) on the way down.

## Open (if the owner chooses this place)
- The big fish does not turn round, it drifts to and fro. A turn would need game code.
- Few players will find the drop through the grating by themselves.
- Cove and rocks are quiet and rather grey at night; teal signs are calm rather than loud.
- Empty tank: from outside one sees rings, posts and one piece of glass; that it was a tank is clear only on its sand.
- Not tried: browser, phone, a person who plays.
