# Aquarium: notes of the builder (keep up to date)

## How to go on
- Ground: `plan.py` (writes game/rooms/aquarium_01.json). Scenery: `art/blender/aquarium.py`. Colours: `python3 colours.py | bash ../bin/colours.sh aquarium` (14 rows, all used).
- Build: `bash ../bin/build.sh aquarium` (ONE=1 only the normal room). Pictures: `./t.sh OUT 13 1 "x,row,dir;..."` or `./t.sh OUT 18.9 1 n` (turned room), into pics/.
- `edit.py FILE` replaces whole functions in aquarium.py by those in FILE. e1.py to e6.py are patches that are in already.
- PLAN.md is the plan as built. way.txt: 15 spots each way.

## Done
- Grid: all points of the level designer (grating, crown on the tunnel, long rock, arched footbridge, cage on the pump deck, no filter housing, cove wet).
- All masses, tank with two big fish, shoals, rays, weeds, tunnel, lift, skeleton, submarine, cove, empty tank, footbridge, terrace, street, neon, signs both ways, lamps.
- 24 Dec, 21:00 (after the break): stray ink lines in the water gone, pale band and rocks go round the corners of the tank, three enamel lamps with light over the bridge, pale line round all signs, exit plate over the doors put right, contact shadows in the cove, slivers at both ends of the tunnel closed. Final lift code is in, the cabin looks right below and above.

## Decided
- The game puts its own gate wall with a running figure and an arrow at both doors, so terrace and plaza have no sign of their own for "out".
- Arrows are parts of their own with when=1 / when=2 and never `reads`; texts are `reads=1`.
- The lamp in the empty tank and the diver sign are there only in the turned room.
- Parts whose edges lie directly behind the painted ends of the tank have line=0; the few lines that are wanted are drawn with wire.

## Open
- last checks (ways, skips, wild, film) with the last build, show.sh, look once more, report
