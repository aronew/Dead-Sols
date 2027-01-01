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

**Roofs of tiles** in such a room fall away to the front. Seen from below everybody up there would be drawn at the front edge of the floor and hang in the air. `"ridge": [[24, 50, 9, 18]]` (from column, to column, from row, to row) says where that is so: there they stand on the middle of the roof.

### A gate of its own

`"own_gate": 1` for the left end, 2 for the right one, 3 for both: the thick wall of the city does not stand on that joint, the place closes itself. It is seen as far as 2.25 cells beyond its last column, measured on the plane 1.5 before her. So let a post or a corner stand there, its front on that plane, its end just inside the cut, 98.2 in a room 96 wide: then it closes the place for every eye. Give `None` for that end to `S.doors()`. Pigeons keep away from such a joint by themselves. In a district, at a crossing, the field does nothing.

### The gate of an area

`AREA_gate` is a place like `gate_on`: column 0 is the joint, height 0 the floor. The two places end there on the plane 1.5 before her, and the gate has to hide that cut from every eye. So its back wall lies 1.3 behind her, shut all the way and 2.72 wide to either side, and over the passage, from 4 cells up, stands a front 1.8 before her. Nothing may reach further to the side than that: the next place may have a counter with a cook there. The shadow of the city's wall is painted on the floors of the places themselves, so a gate of other measures would leave it behind. `art/blender/area_gate.py` has what all four share. Only use the rows of the station and those the area was made with.

### Lifts

A lift goes by itself between two floors. It comes when she is near, waits until she stands on it, and takes her along, twelve cells a second. She can step off on the way, drop through it, or jump into the shaft while it is still coming. Only she uses it: for everybody else the shaft is an edge like any other. But no blow carries anybody over this one while he stands on his feet, he stops there as at a wall. Who gets into the shaft all the same, in the air, dies at the bottom and counts, or she would look for him for ever.

- **In the room's file:** `"lifts": [[25, 29, 8, 16]]` is a shaft from column 25 up to but not including 29, between the floors in row 8 and row 16. In the grid the shaft is `.` all the way, with solid ground at its foot and a solid floor beside it at the top. Such a room counts as `folded`. With more rows behind the four, `[8, 14, 11, 29, 23]`, it also stops for a moment at each of these floors on its way.
- **Out of order:** a lift that is the way up in the turned room can be a way back nobody needs in the room as it is drawn. `"lifts_off": [0]` makes the first lift of the list stand still at its foot there. Let the drawing say so: a gate shut across it, a dark call box (`when=1`).
- **In Blender:** `S.part("lift", lift=0)` is the cabin of the first lift in the list, `lift=1` of the second. Build it at the lower floor, in one part: a plate with a pale rim and a wall behind it, no walls at its sides. Shaft, rails and the ground below stand still, so they belong into other parts. The stripes at its edge are on the plate only and the floor beside it has none, or people stop one step short and wait for nothing.
- **Turned round** it works the same way. But nobody falls down its shaft: the lift is up before she gets there and takes her down. Whoever wants a long drop needs a hole of its own for it.
- **Test it:** `art/blender/lifttest.py` is a plain room with one, in no run. This does everything one can do with the lifts of a room, both ways round if you name both:

  ```bash
  godot --headless --path game --fixed-fps 60 res://tests/roomlifts.tscn -- --rooms=lifttest,lifttest~
  ```

  With `--edges` it only pushes enemies at the shafts and drops some of them in: a quarter of a minute for a room.

### A hidden room

A place can hide a small room of its own, behind a wall with a hole in it. A white bird shows where: it sits among the pigeons nearby, and when they burst it turns against their way and flies into the hole. **The rule for ever: this bird always means a hidden room.** Never use it for anything else, and never hide a room behind a wall without it.

```json
"secret": {"box": [63, 69, 15, 19], "mouth": [63, 18.0], "perch": [61.2, 19], "find": [66.8, 19], "nest": [68.62, 16.7], "lookout": [52.6, 9]}
```

| | |
|---|---|
| `box` | The inside: from column, to column, from row, to row (its floor). In the grid it is `.`, open to the side on which she comes in. It ends where something in the picture stops her: a wall she cannot be cut off by, sacks, a shelf |
| `mouth` | The point in the leaves at which the bird vanishes, on the edge of the box |
| `perch` | Where it sits first and where it calls: on the floor outside, a step or two before the mouth. Put a group of `birds` around it |
| `find` | Where the case with a weapon stands |
| `nest` | Optional: where it stays when it is inside, a ledge, a beam or a basket. Without it that is 1.9 columns behind the find and 2.3 rows over its floor. Its long feathers hang down 1.7 rows from there |
| `lookout` | Optional, only for the turned room: where it sits first there, if she would not see the perch on her way. From there it flies down to the perch before her eyes. Give it in the columns of the room as it is drawn, with a group of `birds` around it |

- **What it does** (`game/src/secret.gd`, the bird itself is `game/src/white_bird.gd`): it flies in when she comes running and the hole is in the picture, and the picture keeps the hole in sight until it is gone. If she stays out, it comes back after four seconds, sits on its perch and calls, later on less often. When she is close it looks at her and slips in. If something has frightened the pigeons away before she came, it goes without them, or calls. `HEARD`, `CLOSE`, `LATER` and the others at the head of that file say when.
- **Nothing else is white there.** The pigeons of such a room are grey and dark by themselves. Other birds, cloths and signs beside the way to the hole are for you to see to.
- **The hole is dark at every hour,** and the bird gets dark as it goes in. Build a box behind it with `cover=1` in a colour whose *shade* is dark, and see to it that no sun falls in, in the room as it is drawn and turned round: `hill_before_the_room` in `art/blender/palmhouse.py` does that with a part that only throws a shadow (`draw=0`). Look at it at noon and at sunset, when light surfaces are at their brightest.
- **For her the box is open, for everybody else it is wall.** Enemies do not walk in, do not see her in there and do not hit her, as long as she keeps still. If she strikes or shoots one of them from in there, they know where she is: they see her and come in. Once she is out and nobody is left in there it is closed to them again. Her own shots go into the closed hole and one does not see where they end. What she throws and what splashes goes through.
- **What one finds:** a case with a weapon, and one flask filled if she has used one, once in a run. The case opens when she has had a look round and stands at it (`LOOKS`, `HIDDEN` and `TOUCH` in `game/src/road/cases.gd`).
- **In Blender:** build the whole inside, and give its parts `sun=0`. All that hides it from the front is `S.part(…, cover=1)`: the wall over it and the leaves over the hole. While she is inside, such a part is drawn away in strokes that begin at the hole, about 16 ticks long, with its lines, its shadow and its mirror image, and it is drawn back a moment after she has left. It has to stand still: no `turn`, `ride`, `lift`, `goes` or `only`. Several of them go as one.
- **Leaves shake** when the bird goes through them: every colour of a cover whose name in the palette has "leaf" in it moves, the wall does not.
- **Walk in on foot:** the hole is at least 3 rows high, and the floor runs on level. Look whether she really passes the perch, in the room as it is drawn and turned round. If not, move the perch or give a `lookout`.
- **Test it:**

  ```bash
  godot --headless --path game --fixed-fps 60 res://tests/secret.tscn -- --rooms=palmhouse,palmhouse~,yard --only=none
  ```

### Low holes

Some ways are one cell high: only somebody on her knees gets through. **They are always shown by the round sign over them,** a figure that slides the way the hole leads. Dark: she cannot do that yet. Lit: she can. Every low edge has yellow and black or red stripes on it, new ones or what is left of them. Behind such a hole can lie a den, a small room of its own.

```json
"low": [[10, 13, 22, 1]],
"den": {"box": [3, 10, 17, 22], "find": [6.95, 22, 0.95]},
"signs": [["slide", 11.4, 17.7, 1]]
```

| | |
|---|---|
| `low` | From column, to column (not included), the row of the floor. In the grid these cells are open, one high, at least three deep, with solid ground over them and room to stand for two columns at each end. A fourth number 1: the hole is only there when the room stands as it is drawn, turned round it is solid ground. `node tools/ways.js NAME` checks all of it, with the slide and without |
| `den` | A room behind such a hole: its inside as in `secret`, and where its case stands. A third number in `find` lifts the case onto something. No bird, the sign shows the way. If the hole is not there in a turned room, neither are den and sign |
| `signs` | Which move, column, row. A fourth value: 1 = the sign only hangs there when the room stands as it is drawn, `"flip"` = the figure looks the other way. The pictures are the pieces `slide_on` and `slide_off`, the game hangs them there |

- **The wall before a den** is a cover like that of a hidden room. It goes away while she is still under the edge, so she comes out into a room that is there (`game/src/den.gd`).
- **Rain** stops for the picture while one looks in, and she hears it from far.
- **One press is enough.** Down, within two cells of the edge from standing and from further away on a run, and she goes through and comes up on the other side by herself. Nobody can hit her from the other side of the wall, no enemy fits under it, and no wheel of one either. What she presses under it counts as soon as she is out.
- **Without the move** she kneels down before it and looks what is in there: the first time by herself, later whenever she presses down. A blow ends it. The edge rattles and the dark sign over it shakes on its bar, also with enemies about, when it is no time to look.
- **On the map of a district** the round sign stands at its place once she has seen it, dark or lit, until she has taken what lies behind it ([docs/district.md](district.md#the-small-map)).
- **Under the edge** it has to be pale enough for her dark hair, and light from the other side has to fall on the floor. So one sees that the way goes on.

```bash
node tools/ways.js roofs
godot --headless --path game --fixed-fps 60 res://tests/low.tscn
```

The test takes two minutes; `--part=ins`, `late`, `ends`, `outs`, `foes`, `dies`, `keys`, `looks` or `arms` does one part of it.

### A room where she earns a move

```json
"earns": "slide",
"guard": {"x": 14.9, "row": 10, "who": "runner", "home": [2.3, 17]}
```

As long as the move is not hers, `who` stands there and never leaves the columns `home`. When he falls the move is hers at once. It gets quiet, the tubes of the sign flicker and catch, and it burns while she can already run on. The picture leans over until all of the sign is in it, and stays so as long as she stands there. Words over a case make room meanwhile. The words with its key stay until she has used it (`game/src/lesson.gd`). If she is not in the room it all waits for her. Once the move is hers this room does not come any more, in no later run either.

The first one is the **tram wash**, `tramwash_01.json`. In a district `game/src/run.gd` puts it in the place of the first small room of the road: so it has the size, the floor and the door of the small rooms, and `prove 4 --earn=tramwash` proves a map with it. Its brushes turn: `art/ink/wash_brush.py` draws them, six drawings that lead back into the first. They have rows of their own in the palette, `wash_roll`, `wash_roll_b` and `wash_ink`, so that no sun washes out their blue.

```bash
godot --path game -- --rooms=tramwash~,roofs --earn=slide
godot --headless --path game --fixed-fps 60 res://tests/lesson.tscn -- --rooms=tramwash,roofs --earn=slide
godot --headless --path game --fixed-fps 60 res://tests/guard.tscn
```

It has only one door. To play it, give it the way round in which that door leads on, first in `--rooms` as here. In `--stops` a list needs a way out at its end: let it end with a room that has a second door, or with `platform`.

## Rooms of a district

In a district ([docs/district.md](district.md)) places lie above each other too, joined by crossings. All the places work there as they are. These fields are for the rooms that are only made for it:

| | |
|---|---|
| `doors` | Every way out, when there are others than `left` and `right`: `[[0, 29, "in"], [1, 23, "side"], [0, 11, "on"]]`. First 0 for left or 1 for right, then the row of its floor |
| `crossing` | It is a shaft with doors at different heights. The picture stands still in its middle while she goes up or down |
| `pieces` | Pictures it is put together from: `[["park_foot", 29], ["park_lift", 29, 0, 0]]`. A piece's name, the row of its floor, the column it begins in, and the number of the lift it goes along with |
| `roofs` | Edges over the shaft that the rain runs off: `[0, 8, 11, -8, 12]` is from column, to column, row, from how deep, to how deep |
| `peek` | At the edge of a deep hole one sees more of what lies below: from column, to column, row, and how many rows. With a 1 behind them only in the room as it is drawn, not turned round. When she leaps from there, the picture stays down and does not come up again |
| `dry`, `bare` | `dry`: where there is a roof over the floor, so that no rain is heard or falls there: from column, to column, and if it matters from row, to row. `bare`: where the floor is drawn without water on it. Steps, blood and her knee slide throw up water only where a floor is neither. A room without `bare` takes `dry` for both |
| `find` | Where the case with a weapon stands: `[17.3, 10]`, its column and the row of its floor. In the great find two cases stand beside this spot |
| `port` | Where a teleporter stands: `[23, 10]`, its middle and the row of its floor. It needs 3.4 free columns, 2 on the side of a wall, and is 3.8 high. Every dead end has one at its very end, past the find ([docs/district.md](district.md#the-teleporters)) |
| `train` | The columns in which she counts as aboard: `[30, 48]`. Such a room is the last one of its district, and over the passage that leads to it hangs a sign with a train |

A small room has only one door, `left`, and its last three columns are solid. Everything has to look as good from the shaft beside it as from inside: one sees it from there first.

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

   A spot says where, and `who` suits it. Three more words help to introduce an enemy that only this place has: `"must": true` always fills the spot, `"alone": 13` keeps everybody else thirteen columns away (within seven rows above and below; `"rows": 4` makes that four), and `"turned": false` uses the spot only when the room is not turned round (`true`: only when it is). The first one she meets should be alone. `"guest": true` is for somebody who belongs to one who is met alone, and may stand near him all the same. Without `"stay"` whoever waits walks up and down his whole floor long before she comes: `"stay": 3` keeps him within three cells of the spot, so the picture you had in mind is still there when she arrives. `"keeps": [25, 37]` is a fence, in the columns of the room as it was drawn: he never leaves it, not on his own run and not by a blow. Use it beside a lift or a long drop.

   The Eave Widow hangs: write the row of the *floor*, and she looks for the ground above it by herself. It has to be solid, four to eight rows over the floor and at least three columns long, and there has to be room to step aside. She never drops over a lift, at an edge or within two columns of a door.
7. **Press everything.** This one presses keys at random all over the room, with enemies around her, and tells where she gets stuck or into the ground:

   ```bash
   godot --headless --path game --fixed-fps 60 res://tests/wild.tscn -- --rooms=yard,yard~ --scenes=40 --foes
   ```

8. **Try it with others.** `GAME=decks web/build.sh` builds a page of its own that begins with the new room. `web/decks.json` says which rooms come first: with `...` at the end of the list, the run goes on as always after them.
9. **Let it into the run.** Add its name to `ROOMS` in `game/src/run.gd`, then run the test for the runs.
10. **Let it into the district.** Add it to the lists at the head of `tools/plan/maps.js`, then make new maps: see [docs/district.md](district.md#after-a-change).

## Things worth knowing while you build

`art/blender/place_kit.py` is the building kit, `art/blender/parts.py` holds pieces that several rooms share: houses, lit rooms, tiled roofs, lanterns, neon signs, bushes.

- **The ground comes from the grid.** `S.floor(x0, x1)` reads it, `p.ground(line, ...)` builds floor, steps and slopes from it in one go, `p.below` the wall under them and `p.rail` a handrail that follows them. That way the drawing cannot differ from what you walk on.
- **The pale rim is a promise.** `slab` and `ground` give every floor one, and `boards` paints one on wood. Nothing else in front may have a pale edge. With `rim=` a floor keeps it only along its front, and its sides get that other colour: a pale line that runs into the picture looks like a ramp.
- **The rain falls everywhere.** Say `S.dry(x0, x1, height, deep0, deep1)` for every roof. Below it the floor stays dry, and with `edge=` the water runs off its edge. Leave out what can be stood on: water runs off that by itself. `S.spout(p, x, y, z)` puts a short pipe into the edge of a floor, and the water runs off in a string there, and only drops fall from the other edges. Where a room lies open below a floor in the rain, say `S.says["still"] = [[x0, x1, low, high]]`: nothing drips from the edges in that box.
- **Open water** is one line, `S.pool(x0, x1, height, deep)`. The game draws the surface and everything mirrored in it. Build the banks a little deeper than the water, and end it before 75 cells: the far city begins at 82.
- **Still water**: `S.pool(…, calm=0.3)`. An upright edge stays one gentle wave, and the water shows the ink lines, the small things and the mist too (the file gets smaller: nothing is stored twice). Without `calm`, or with 1, the water is as it always was.
- **A wet floor** shows what stands behind it, upside down and in strokes: `S.mirror(x0, x1, z0, z1, deep)` says what that is. A narrow floor only shows the feet of it. With `low=1.5` all of the picture is pressed together to that height, and the lit window of the tram lies in the floor before it. `S.says["soaked"] = 0.85` keeps the floor of a room wet in any weather.
- **What only the water shows**: `S.part(…, only="water")`, also for `S.figure`, `S.hologram`, `S.shine`, `S.mist`. Build it upright at its true place; above the water there is nothing, it throws no shadow. `only="air"` is the other way round: it stands there and the water does not know it.
- **Soft air** (`game/src/mist.gdshader`): `S.mist(depth, foot, top, row, much)` a drifting sheet of mist, `S.shine(x, y, z, r, row, much)` a glow, `S.clouds(depth, x0, x1, low, top, row, much)` long flat clouds (three rows of the palette). Things behind a sheet are drawn before it, their lines too. `S.veils(depth, …)` does the same for sheets one builds oneself.
- **Things that move:** `turn=` makes a part go round like a wheel, `ride=` sends it there and back like a cable car, `goes=` one way only, like a ferry. `lift=` makes it follow a lift of the room. `swing=` lets it hang and sway a little, like a strap or a lamp.
- **A room that rides** (the train): `"rides": {"speed", "long", "strips"}` in the room's file. The strips are places of their own, `long` cells each, and glide by behind it one after the other. `scenery.pace` is how fast, 0 to 1. Such a room is a level of its own.
- **Where it stops:** `"brakes": 50.5` is the column at which she makes it brake, and `"halt": ["train_halt", 60]` is one more place that takes the strips' place there, with its length: a platform behind the door. `game/src/ride.gd` works out where it comes to stand. The door is a true hole in the wall (`gate=` of `coach` in `art/blender/train.py`). Its two halves are pieces of the room (`train_door_left`, `train_door_right`), and `"slides"` says how far they go apart: as far as each of them is wide, so that nothing sticks out of the wall when she runs through. A leaf slides along behind the wall, at least 0.17 deeper than the wall's front: ink is drawn a little nearer to us than the thing it belongs to, and closer than that it shines through.
- **What hangs leans** when the pace changes: everything with `swing=` in such a room, by `Place.lean`.
- **Those who live there:** `"people": {"nagi": [23.0, 13]}` says where the feet of somebody are. `game/src/people.gd` draws them out of `game/art/NAME/`, and `people.play("nagi", ["greet", "offer"])` tells them what to do. What they do by themselves stands there as well: whom they greet and from how far away, what they do when nobody is there, what one hears of it, and the small name over their heads. `people.led = true` stops all of that. Somebody new needs a line in each of the lists at the top of that file, and a function `_NAME`. The test `people` walks past them, stops, waits and goes on. `"marks": {"door": {"from", "to"}}` in the room's file says where the door is. Who they are and how they behave stands in [train.md](train.md).
- **What hides a room behind it** gets `cover=1` and goes away while she is in there: see [A hidden room](#a-hidden-room).
- **A wall that floors run up to** gets `tuck=1`. Its ends then count as standing behind her, as every floor does. Without it the wall covers the last bit of the floor's edge.
- **The ends of a room** go on into the wall between two rooms. The game draws a place only as far as the outer side of that wall (`between` in `look.gdshaderinc`), so let floors and walls run on for two cells: what is too long is not seen, what is too short leaves a gap.
- **Writing** goes into a part of its own with `reads=1`. Then it stays readable when the room is turned the other way round. `when=1` shows a part only in the normal room and `when=2` only in the turned one, for signs that have to say something else there.
- **Light one can see through**, such as the pool under a lamp, is a row in the palette with eight digits in its colour, `#ffcf6a40`. It lies over what is there, and it can be clear by day and glow at night.
- **Cars** come from `art/blender/cars.py`: from the side to stand on, from the front for the rows behind.
- **Nothing flat right under a floor.** The top of a hidden block shines through as a thin line. Leave it out with `skip="t"`.

## Light that stands in the air

A woman of light as tall as the towers, a tiger on the roofs, a paper crane over a round house: drawings one can see the town through. The same kind of drawing in flat paint makes signs, posters and people.

```python
S.hologram("woman", "woman", 30.6, 46, -2.8, 30, "coral")
S.figure("sign", "rain_moon", 2.4, 43, 14, 12.5, {"deep": "frame", "mid": "wall", "light": "lamp", "line": "ink"}, reads=1)
```

That is: a name, the drawing (`art/source/holo/woman.json`), the x of its middle, how deep it stands in the picture, the height of its foot, how many cells high it is, and its colours. At the depth y everything is drawn 16 / (16 + y) as large, so this woman looks about 8 cells high. Everything else a drawing can do is in the heads of these two functions in `art/blender/place_kit.py`.

- **Its colours are rows of the palette.** "coral" stands for `coral_deep`, `coral_mid`, `coral_light`, `coral_line`, `coral_ring` and `coral_halo`, the glow around it, and `coral_dark` if something in it is darker than its folds, such as hair. Each has eight digits. The last two say how much of it one sees at that hour, and with `00` it is not there. In an area they go under `"rows"` in `art/areas/AREA.json`, with `"kind": "clear"`, **behind all the rows that are there**: places that are already built count their colours from the top.
- **By day it is tinted glass, at night it is a lamp.** Before a bright sky give it deeper colours and hardly any halo, before dark towers pale ones and more halo. A wall behind it that is darker than the light does more for it than any glow.
- **It lives by itself, and slowly.** Its rings glide, it breathes a little in brightness, and what its file calls `bends` sways. Two drawings from one file sway together, however large they are. `spin=0` lets a solid stand still, `angle=` turns it, and `seen_from=` turns it so that from that x one sees it as it was drawn.
- **Wet floors and open water show it**, a floor the six largest lights of the place, in broken strokes. Whatever solid stands before it hides it there too.
- **`front=True`** lets it pass in front of the hero, with y below 0 and so faint that one can still fight behind it.
- **When the room is turned round** all of it is mirrored. With `reads=1` it only changes its place: use it for everything with writing on it.
- **It throws no light.** For its colour on a wall or a railing, paint a mark in a clear row there.
- Up to sixteen lights fit into one place. A place without any comes out exactly as before.

`goes=[dx, dz, seconds, rest, start]` sends a drawing one way, and after a rest it sets out again: people who walk by, a crane that flies past. It works for `S.part` too, for a ferry or a train. Light comes and goes softly. Paint and parts are simply there and gone, so let them begin and end behind something.

A drawing is a JSON file. All its sizes are shares of its height, x from its middle and z from its foot:

| | |
|---|---|
| `kind` | `flat`, or `solid` for a body of flat faces: `points`, `faces`, `lines`, and `spin`, the seconds for one turn |
| `tones` | `deep`, `mid`, `light`, `line` and `dark`, each a list of shapes. A shape is its outline and its holes. Lines are narrow shapes; the game never lets them get thinner than a pixel |
| `bends` | up to four. From the point `at` on, all that lies in the direction `way` sways by `degrees` in `seconds`. Over the stretch `long` it goes from nothing to all of it, and `late` shifts the beat |
| `rings` | rings of light round it: `z`, `wide`, `flat` (how high the ring looks; below 0 one looks up at it), `tilt`, and `thick` for a broad band |
| `column` | the faint column of light it stands in: how wide, from which height, to which height |
| `foot`, `mist` | the lowest part, where it runs out in streaks, and how thick the glow hangs there |
| `net` | how wide the meshes of the fine net over it are. 0: none |
| `rim` | how much paler a round body gets towards its edge |
| `poses`, `beat` | several drawings instead of one, and how many of them a second: somebody who walks |

## What makes a good one

- **One idea per room.** The yard goes up. The bridge is long and open. The market has a street and a way over its roofs. The street of stairs climbs a whole hillside. The canal goes down to the water and up again. The car park turns back twice, and the way down is a leap.
- **Never level for long.** After about fifteen cells the ground goes up or down.
- **Two ways through.** A fast one and one with more to fight.
- **No dead stops.** A runner should always see where to go next: lamps, signs and red things point the way.
- **Calm walls behind fights.** The busy parts belong between the fights and above them.
