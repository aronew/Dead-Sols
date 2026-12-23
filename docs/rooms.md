# Rooms

A level is made the way Dead Cells makes them: **people build the rooms, the game shuffles them.** Every room is designed and drawn by hand, so each one can look and play like the station. What is new in every run is which rooms come, in which order, which way round, and who waits in them.

## How a run is put together

`game/src/run.gd` holds all of it.

- The station always comes first.
- After it, every room comes once before any comes again, and never twice in a row.
- Each of them works both ways round. The yard is a climb in one run and a way down in the next.
- A room only says where somebody *can* stand, and who suits the spot. The run picks some of these spots, mixes the kinds, and lets only a few strike from afar.
- Every four rooms, life and flasks are full again. Clearing a room fills one flask.
- The same seed always plans the same run, so any run can be played again.

Rooms meet in the doorway of a thick wall, and the next two are always ready before you get there. That is why nothing has to load.

## Why there are no ladders

Climbing a ladder stops the two things this game is about, running and fighting. So every way up is made of stairs, slopes and jumps:

| | |
|---|---|
| Stairs and slopes | Up and down at full speed. Everything works on them: fighting, rolling, sliding pieces, running blood |
| A jump, held | 2.3 cells high, 5.7 far at full speed |
| With the second jump | 4.4 cells high |
| Solid ledges | The hero pulls herself up when she just misses the edge |
| Boards | Jump up through them, drop down through them with S and Space |

Two cells between two floors is an easy step. Three or four need the second jump. Five or six only work where the upper floor has a solid edge to pull up on.

## Add a room

1. **Draw it as text.** `game/rooms/yard_01.json` is a good one to copy. In its `grid`, `#` is solid, `=` is a board and `.` is air. `>` goes up to the right and `<` up to the left: `>>` is a stair, `>>>>` a gentle slope, and under them the ground is `#`. `)` and `(` are stairs made of boards. One sign is one cell, and the hero is 2.2 cells tall. `left` and `right` are the rows of the floor in its two doors, `ground` is the row that has height 0 in Blender.
2. **Check it.** `node tools/ways.js yard` moves the hero through it both ways round and says what cannot be reached.
3. **Play it.** `godot --path game -- --rooms=yard` runs only this room. Change the grid until the way through is fun. Everything after this step is work you do not want to do twice.
4. **Build it.** `art/blender/yard.py` shows how. One cell is one metre, the hero runs along y = 0, and floors stand exactly where the grid has them. Then `REBUILD=1 bash art/place.sh yard`. That also makes the version for the other way round.
5. **Look at it.** Take pictures of any spot in any light:

   ```bash
   godot --path game res://tests/look.tscn -- --rooms=yard --out=/tmp "--at=0,22;10,10" --hour=18.5 --weather=0
   ```

6. **Fill it.** Add about fifteen `spots` for enemies, and ten groups of `birds`.
7. **Let it into the run.** Add its name to `ROOMS` in `game/src/run.gd`, then run the test for the runs.

## Things worth knowing while you build

`art/blender/place_kit.py` is the building kit, `art/blender/parts.py` holds pieces that several rooms share: houses, lit rooms, tiled roofs, lanterns, neon signs, bushes.

- **The ground comes from the grid.** `S.floor(x0, x1)` reads it, `p.ground(line, ...)` builds floor, steps and slopes from it in one go, `p.below` the wall under them and `p.rail` a handrail that follows them. That way the drawing cannot differ from what you walk on.
- **The pale rim is a promise.** `slab` and `ground` give every floor one, and `boards` paints one on wood. Nothing else in front may have a pale edge.
- **The rain falls everywhere.** Say `S.dry(x0, x1, height, deep0, deep1)` for every roof. Below it the floor stays dry, and with `edge=` the water runs off its edge. Leave out what can be stood on: water runs off that by itself.
- **Open water** is one line, `S.pool(x0, x1, height, deep)`. The game draws the surface and everything mirrored in it. Build the banks a little deeper than the water, and end it before 75 cells: the far city begins at 82.
- **Things that move:** `turn=` makes a part go round like a wheel, `ride=` sends it there and back like a cable car.
- **Writing** goes into a part of its own with `reads=1`. Then it stays readable when the room is turned the other way round.
- **Nothing flat right under a floor.** The top of a hidden block shines through as a thin line. Leave it out with `skip="t"`.

## What makes a good one

- **One idea per room.** The yard goes up. The bridge is long and open. The market has a street and a way over its roofs. The street of stairs climbs a whole hillside. The canal goes down to the water and up again.
- **Never level for long.** After about fifteen cells the ground goes up or down.
- **Two ways through.** A fast one and one with more to fight.
- **No dead stops.** A runner should always see where to go next: lamps, signs and red things point the way.
- **Calm walls behind fights.** The busy parts belong between the fights and above them.
