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

## Rooms that turn back

In most rooms the way leads from one side to the other. In the car park (`game/rooms/decks_01.json`) it goes to the far end, turns, comes back one floor higher, turns again, and leaves over the roof: floors lie over each other. What was learned from it:

- **The place itself turns the way round.** A ramp, a lift, a hole where the floor broke away. Everybody knows how a car park works, so nobody has to think about it. Floors that only hang in the air, one above the other, confuse.
- **One clear way, always on solid ground.** Whatever else can be stood on is a real thing: a van, a ticket booth, a car lift. It is a nice extra, never the way.
- **What turns has to be able to turn.** People who tried it asked at once how a car gets from the ramp to the next floor. So behind every bend one sees the lane go round and up, although she never needs it.
- **A landmark that is seen from every floor.** There the red tree in the shaft tells how high up you are.
- **The place shows the way in its own words:** arrows on the floor, big floor numbers, hanging signs, lamps where it goes on.
- **Up on foot, down in one leap.** The other way round, the shaft is a drop of sixteen cells past the tree.
- **A gap shows how wide it is.** The drawn floor ends where the floor that carries her ends, on both sides. No broken slab reaches further, and nothing behind the gap looks like floor. Both edges carry the same mark, the far one a lamp or a sign, and four cells are enough for one jump. Whoever tried a new place and fell, fell where a gap lied.
- **What looks open is open.** A lit hole that holds her like a floor is the worst surprise a place can have.
- **Light and signs tell one story.** Of two ways the brighter one is taken. Look at every sign together with the next one, in the room and in the turned room: two arrows that are right by themselves can lead round in a circle.
- **Shallow water looks shallow:** birds stand in it, steps go under and stay in sight.
- **Try it on somebody who has never seen it,** both ways round, and watch where they stop. They are right.

Write `"folded": true` into the file of such a room. Then a slope only matters to those who are near it, the picture stays inside the room at both ends, and on a long fall it is at the landing before she is.

### Lifts

A lift goes by itself between two floors. It comes when she is near, waits until she stands on it, and takes her along, twelve cells a second. She can step off on the way, drop through it, or jump into the shaft while it is still coming. Only she uses it: for everybody else the shaft is an edge like any other.

- **In the room's file:** `"lifts": [[25, 29, 8, 16]]` is a shaft from column 25 up to but not including 29, between the floors in row 8 and row 16. In the grid the shaft is `.` all the way, with solid ground at its foot and a solid floor beside it at the top. Such a room counts as `folded`.
- **In Blender:** `S.part("lift", lift=0)` is the cabin of the first lift in the list, `lift=1` of the second. Build it at the lower floor, in one part: a plate with a pale rim and a wall behind it, no walls at its sides. Shaft, rails and the ground below stand still, so they belong into other parts. The stripes at its edge are on the plate only and the floor beside it has none, or people stop one step short and wait for nothing.
- **Turned round** it works the same way. But nobody falls down its shaft: the lift is up before she gets there and takes her down. Whoever wants a long drop needs a hole of its own for it.
- **Test it:** `art/blender/lifttest.py` is a plain room with one, in no run. This does everything one can do with the lifts of a room, both ways round if you name both:

  ```bash
  godot --headless --path game --fixed-fps 60 res://tests/roomlifts.tscn -- --rooms=lifttest,lifttest~
  ```

## Add a room

1. **Draw it as text.** `game/rooms/yard_01.json` is a good one to copy. In its `grid`, `#` is solid, `=` is a board and `.` is air. `>` goes up to the right and `<` up to the left: `>>` is a stair, `>>>` a car ramp, `>>>>` a gentle slope, and under them the ground is `#`. `)` and `(` are stairs made of boards. One sign is one cell, and the hero is 2.2 cells tall. `left` and `right` are the rows of the floor in its two doors, `ground` is the row that has height 0 in Blender.
2. **Check it.** `node tools/ways.js yard` moves the hero through it both ways round and says what cannot be reached.
3. **Play it.** `godot --path game -- --rooms=yard` runs only this room. Change the grid until the way through is fun. Everything after this step is work you do not want to do twice.
4. **Build it.** `art/blender/yard.py` shows how. One cell is one metre, the hero runs along y = 0, and floors stand exactly where the grid has them. Then `REBUILD=1 bash art/place.sh yard`. That also makes the version for the other way round.
5. **Look at it.** Take pictures of any spot in any light:

   ```bash
   godot --path game res://tests/look.tscn -- --rooms=yard --out=/tmp "--at=0,22;10,10" --hour=18.5 --weather=0
   ```

   Or with her in it, as the player sees it, at one spot after the other. Each spot is x, row, and 1 or -1 for the way she looks. In a shaft the lift comes along, in any row of its way:

   ```bash
   godot --path game --fixed-fps 60 res://tests/tour.tscn -- --rooms=decks --only=none --still --hour=13 --weather=1 --out=/tmp "--spots=3,25,1;40,27,1;64,22,-1"
   ```

6. **Fill it.** Add about fifteen `spots` for enemies, and ten groups of `birds`. `leaves` lets a few leaves come down from a tree: its x, the row of its crown, how wide it is, and how many at a time.
7. **Press everything.** This one presses keys at random all over the room, with enemies around her, and tells where she gets stuck or into the ground:

   ```bash
   godot --headless --path game --fixed-fps 60 res://tests/wild.tscn -- --rooms=yard,yard~ --scenes=40 --foes
   ```

8. **Try it with others.** `GAME=decks web/build.sh` builds a page of its own that begins with the new room. `web/decks.json` says which rooms come first: with `...` at the end of the list, the run goes on as always after them.
9. **Let it into the run.** Add its name to `ROOMS` in `game/src/run.gd`, then run the test for the runs.

## Things worth knowing while you build

`art/blender/place_kit.py` is the building kit, `art/blender/parts.py` holds pieces that several rooms share: houses, lit rooms, tiled roofs, lanterns, neon signs, bushes.

- **The ground comes from the grid.** `S.floor(x0, x1)` reads it, `p.ground(line, ...)` builds floor, steps and slopes from it in one go, `p.below` the wall under them and `p.rail` a handrail that follows them. That way the drawing cannot differ from what you walk on.
- **The pale rim is a promise.** `slab` and `ground` give every floor one, and `boards` paints one on wood. Nothing else in front may have a pale edge. With `rim=` a floor keeps it only along its front, and its sides get that other colour: a pale line that runs into the picture looks like a ramp.
- **The rain falls everywhere.** Say `S.dry(x0, x1, height, deep0, deep1)` for every roof. Below it the floor stays dry, and with `edge=` the water runs off its edge. Leave out what can be stood on: water runs off that by itself. `S.spout(p, x, y, z)` puts a short pipe into the edge of a floor, and the water runs off in a string there, and only drops fall from the other edges.
- **Open water** is one line, `S.pool(x0, x1, height, deep)`. The game draws the surface and everything mirrored in it. Build the banks a little deeper than the water, and end it before 75 cells: the far city begins at 82.
- **Things that move:** `turn=` makes a part go round like a wheel, `ride=` sends it there and back like a cable car. `lift=` makes it follow a lift of the room.
- **Writing** goes into a part of its own with `reads=1`. Then it stays readable when the room is turned the other way round. `when=1` shows a part only in the normal room and `when=2` only in the turned one, for signs that have to say something else there.
- **Light one can see through**, such as the pool under a lamp, is a row in the palette with eight digits in its colour, `#ffcf6a40`. It lies over what is there, and it can be clear by day and glow at night.
- **Cars** come from `art/blender/cars.py`: from the side to stand on, from the front for the rows behind.
- **Nothing flat right under a floor.** The top of a hidden block shines through as a thin line. Leave it out with `skip="t"`.

## What makes a good one

- **One idea per room.** The yard goes up. The bridge is long and open. The market has a street and a way over its roofs. The street of stairs climbs a whole hillside. The canal goes down to the water and up again. The car park turns back twice, and the way down is a leap.
- **Never level for long.** After about fifteen cells the ground goes up or down.
- **Two ways through.** A fast one and one with more to fight.
- **No dead stops.** A runner should always see where to go next: lamps, signs and red things point the way.
- **Calm walls behind fights.** The busy parts belong between the fights and above them.
