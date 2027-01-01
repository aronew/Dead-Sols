# A district

One district is a map: finished places lie beside, above and below each other, and one road winds up, down and back through them to a train. Between the places stand **crossings**, narrow shafts with doors at different heights. At every crossing one way is the road, and one leads aside to a dead end with something to find.

The city is laid out like this in every run ([run.md](run.md#the-run-as-it-is-in-the-game)). `godot --path game -- --map=new` plays nothing but such districts of the city, one after the other.

The maps are not made while the game runs. A planner tries all there are, proves that she can walk each one with her real jumps, and keeps the hundred best in one file. The game takes one of them for every run.

## The rules of a map

- **The road:** station, P1, X1, P2, X2, P3, X3, P4, platform. P1 to P4 are places, X1 to X3 crossings. Station and P1 are joined directly, and so are P4 and the platform.
- **Which way round:** places with arrows painted in them are only walked to the right: car park, yard, store, theatre, aquarium, storm drain, palm house, car ferry. Canal, rooftops, bridge, market and street of stairs may also be walked to the left. `name~` is a place turned round, and both versions are used.
- **It turns back:** P2 or P3 or both are walked to the left, P1 and P4 to the right.
- **Up is `park`,** a tower with a lift. **Down is `tank`,** the block of flats with the hole through every floor. Every map has two towers and one block of flats. The two towers are never the same building: one is a parking tower, the other a store for festival floats.
- **Three side ways,** one at each crossing. One is a whole folded place with the big find in a small room behind it. The other two are small rooms: keys, shrine, band, arcade, three different ones in a map.
- **Nobody walks back.** Every dead end has a teleporter at its very end, past the find. Every crossing has one beside the door that leads aside, and there is one before the train. From each she chooses on the map which of the others she wants to go to. See [below](#the-teleporters).
- **No place comes twice** in a map, no rings, never more than two ways on.
- **The train is up:** at least 12 rows higher than the start.
- **Nothing lies in anything else.** What the camera shows of one place never overlaps what it shows of another. Free columns: 4 beside every end, 6 behind the closed end of a small room, 30 behind the train.
- **Length:** 60 to 110 seconds at a plain run.

Three shapes of road come out of these rules. Anything else fits with a handful of places only, and ends right above the start:

| Crossings | P1 to P4 go | She turns back at | The great side way hangs at |
|---|---|---|---|
| up, up, down | right, left, right, right | X1 and X2 | X1 or X3 |
| down, up, up | right, right, left, right | X2 and X3 | X2 |
| up, down, up | right, left, left, right | X1 and X3 | X1 |

## How the planner chooses

It tries every road that fits (about 370,000), hangs every side way at it that has room, and gives points. Good is: the road lies over itself and close to itself, the picture is well filled, water lies low and roofs lie high, the train is far from the start, a side door can be seen from the road, the great side way climbs on the way in. Bad is: a tower of six storeys, more so of seven, two places of the same sort in a row, a very flat map.

Then it takes the best, and each time the one that adds the most: every place, version, crossing and shape has a price that rises the more often it is there already. Two maps never have more than two of their five great places at the same spot, and never more than three in common.

All of this stands in `judgeRoad`, `judgeAll`, `features` and `choose` in `tools/plan/maps.js`.

## The proof

The whole map becomes one ground, joined exactly as the game joins it, and her real jumps (`tools/ways.js`) go through it from the start. A map is only written when

- she gets to the train and to every find,
- from every spot she can get to she can still get to the train,
- she comes from one place to another only through a door that both of them have,
- it keeps every rule above.

One map takes one to three seconds.

## Commands

| | |
|---|---|
| `node tools/plan/maps.js make 100` | makes new maps and writes the file, two to five minutes. The same rooms always give the same maps |
| `node tools/plan/maps.js prove` | proves all maps in the file again; `prove 7,12` only these |
| `node tools/plan/maps.js crossings` | builds the crossings in the file anew, the maps stay |
| `node tools/plan/maps.js list` | a line for each map, and how often everything comes |
| `python3 tools/plan/draw.py 17 out.png` | draws a map; `1,2,3 out.png` draws a sheet of several |
| `node tools/plan/way.js 17` | writes the ways of a map for the test player |
| `node tools/plan/way.js 17 --earn=tramwash` | the same as long as the knee slide is not hers. In the run as it is meant the test player needs these too |
| `node tools/plan/maps.js prove 4 --earn=tramwash` | the same map as long as the knee slide is not hers |
| `node tools/plan/maps.js plan FILE` | proves a map that was laid by hand, like `game/district/short.json`, or several in one file, like those of the other areas in `game/district/areas.json` |
| `node tools/plan/areas.js` | lays the maps of the other areas: the two places of each in both orders, each of them both ways round, and the platform behind them. Proves them and writes the file. `node tools/plan/areas.js harbour` only those of this one |
| `godot --path game -- --map=17` | plays this map; `--map=new` another one in every run, `--map=4,13,30` one of these |
| `godot --path game -- --plan=res://district/last_stop.json,res://district/short.json,res://district/short_2.json --map=4,13` | every run begins with these maps laid by hand, one after the other with a train between them, and those of `--map` come after the last of them (without `--map` they come round again). `last_stop.json` is only the platform with the train, and that is no district: the first one comes after it |
| `godot --path game -- --map=4 --earn=slide` | she begins without the knee slide: the first small room is the tram wash until it is hers |

`FILE=other.json` in front of a command takes another file than `game/district/maps.json`.

## After a change

- **A room has other ground, doors, lifts or camera limits:** `prove`. If every map is still good, only the ways of the test player have to be written again. If not, `make`.
- **`crossing.js` has changed:** `crossings`, then `prove`.
- **A new place:** add it to the lists at the head of `maps.js` (may it be walked to the left, can it be a side way, is it water or roof, what sort is it), then `make`.
- **After a `make` with other rooms or rules** a number means another map. Write the ways for the test player again, and run the test `sight` below.

## The file

`game/district/maps.json`, no spaces:

```
{"crossings": {"park4_rr_1l": {…}, …},
 "maps": [{"id": 1, "wide": 286, "high": 118, "rooms": [
    {"name": "station", "x": 0, "y": 96, "role": "road", "step": 0},
    {"cross": "park4_rr_1l", "x": 44, "y": 23, "role": "cross", "step": 2.5},
    {"name": "store~", "x": 174, "y": 72, "role": "side", "step": 1.5},
    {"name": "band", "x": 254, "y": 90, "role": "find", "step": 1.5, "big": true}, …],
  "links": [[2, 2, 5, 1, "road", -1], …]}, …]}
```

- **crossings:** each one that is used, as `crossing.js` returns it. Its key says what it is: a parking tower of 4 storeys, the road comes in on the right and goes on on the right, the side way opens on storey 1 to the left.
- **x, y:** where the top left cell of a room lies in the map.
- **role:** `road`, `cross`, `side` (the great place beside the road), `find` (a small room; `big`: with the big find), `train`.
- **step:** how many places of the road lie before it. A crossing, and what hangs at it, has the step of the place before it plus one half. The game reads from it how strong the enemies are.
- **begin:** only in a map laid by hand, in its first room: how far into it she begins. Without it she stands at the left end.
- **open:** also only there: the first room has no wall of the city at its left end. It begins as it was painted, and she can go back until she is one cell from the edge of the picture. Her shots, blood and splinters fly on from there, out of the picture. All maps of the areas have it.
- **find, birds:** also only there: what the file of the room says about its cases and its pigeons, said again for this map. The last platform of an area has both, `"find": [21.75, 13, 0, 2.3]`: two cases between the bench and the train, 2.3 to the left and to the right of that column, and no pigeons before them.
- **links:** `[room, door, room, door, "road" or "side", way]`. For a place door 0 is the left one and door 1 the right one, for a crossing it is the number in its `doors`. way: 1 if this joint is walked to the right on the way to the train or to the find, -1 to the left.

The ways for the test player lie in `game/tests/ways`: `map_17.json` leads to the train from everywhere, `map_17_1.json`, `_2` and `_3` lead to the finds in the order of the road, and `map_17_tour.json` lists these goals. A way is `{"column,row": next step}`, with the steps of `tools/ways.js`.

## The crossings

`tools/plan/crossing.js` builds them: 22 wide, storeys of 6 cells, 3 to 7 of them. A parking tower of 7 only stands at X3 of the third shape, where the road has to climb past two places. The game stacks the pictures from pieces. The origin of a piece is the left joint and the floor of its storey, and it draws from one cell under that floor to five cells over it. The foot also draws the ground below, the top the sky above.

| Piece | What it is |
|---|---|
| `park_foot` | ground, the road comes in on one side, racks with cars on the other |
| `park_a`, `park_b`, `park_c` | racks with cars on both sides |
| `park_side`, `park_both` | a gallery to a door on one side, or on both |
| `park_top` | the road goes on, a last car stands on its rack |
| `park_lift` | the platform. It stops at every gallery for a good second, and as long as she is walking on it, it waits |
| `park_on` | the lit sign with the train and an arrow up, hanging from a beam across the shaft at every storey with a door that leads aside. Whoever comes out of a side way sees where the road goes on |
| `fest_…` | the same nine pieces once more, for the store with the festival floats: the same ground, racks, galleries, platform and sign in another building |
| `tank_top` | a flat roof with the hole in it |
| `tank_a` to `tank_d` | a storey of cut-open flats. One piece of furniture at the edge of the hole is a step for the way back up |
| `tank_on` | the same sign with an arrow down, on the wall of the staircase. The hoarding on the roof has its own |
| `tank_foot` | the wreck of the water tank, and the way out |

Beside the door that leads aside a crossing keeps six columns free for its teleporter: `PORT` in `crossing.js` is how far its middle stands from the wall, and `"port"` of a crossing is where that is. The furniture on that storey of a block of flats therefore always stands on the other side.

`maps.json` only knows `park`. Which of the two towers of a map is the store for floats goes by the number of the map (`Run._wears`), so that it comes first in one half of them and second in the other. `crossing.js` draws a single tower as the store when it is asked with `"look": "fest"`.

## The walls between the places

Between two rooms stands a wall, 4.5 cells thick, with a gate through it at every door (`art/blender/pier.py`). There are three gates: `gate_on` for the road, `gate_side` for a way that leads aside, `gate_wall` where there is no door. Each comes in three materials, so that one can tell the buildings apart: concrete at the parking tower and between two places, brick (`_b`) at the block of flats, plaster (`_c`) at the store for floats (`FACES` in `level.gd`).

The other areas have a gate of their own, `AREA_gate` ([look.md](look.md#another-area)). It stands between their two places and between the last one and the platform. The way always goes on to the right there, so one gate does for both.

Over a gate of the road hangs a sign with a train and an arrow. **Over a gate that leads aside hangs a round lit sign with a picture of what is behind it,** a palm leaf for the palm house, a key for the room with the keys: `hint_NAME`, one for every place that can hang at a crossing. `Level._gates` puts all of them in.

## What there is to find

At the end of every side way stands a case, and in the great one two. A case opens by itself when she comes near, and a weapon she does not carry floats over it, with its name and what it does. **She takes it with E, Y on a gamepad, or Use on a phone, and leaves her own in its place.** So nothing is ever lost, and nobody has to take anything. Beside a case these keys never fire her gun, and the button on the phone never does. A tap on the case or on its words takes it too. The two cases of the great find hold a sword and a gun, and the second springs open right after the first, so that whoever runs in has seen both before she is past them.

The number keys for other weapons are off in a district, or there would be nothing to find.

**A weapon out of a case costs gold,** and where two stand side by side she gets only one of them. On the train Kuri makes the sword and the gun she carries stronger. All of that stands in [gold.md](gold.md).

It is all in `game/src/road/road.gd`. A room with a find says where: `"find": [17.3, 10]`, the column and the row of the floor. A third number lifts the words over the weapon by so much, where the ceiling is low. A fourth says how far each of two cases stands from that column, where there is less room than usual. The cases are pieces like any other, `art/blender/case.py` and `case_open.py`.

## The tram wash, and low holes

With `--earn=slide` she begins without her knee slide. **As long as it is not hers the first small room of the road is the tram wash.** A Sweep Runner guards it, and when he falls the round sign over the low shutter comes on: the slide is hers, for good (in the run as it is meant: [saving.md](saving.md)), and the way to the teleporter leads under that shutter. In the next district the small room is there again that the map has at this place. It is the only small room in which anybody waits for her.

**The Rooftops have a low hole,** where they stand as they are drawn: under a shutter of the arcade it goes into the workshop of a lantern maker, and there stands one more case. Whoever comes by without the slide sees the dark sign, and the map remembers it for her. What a low hole needs in the file of a room stands in [docs/rooms.md](rooms.md#low-holes).

## The teleporters

Whoever takes a side way comes back with something, but does not walk back through places she has just been to. **At the very end of every dead end stands a teleporter, past the find.** At every crossing stands one too, beside the door that leads aside, and one on the platform before the train. So there are seven of them in a map, and she is never more than two places away from one.

**Every one of them opens the map, and she chooses where to go:** to any other she has been near before. In a dead end the way back is chosen already, the one at the crossing where that way began. The key pressed twice brings her straight there. Only if she has been further along the road before is that way back not what she wants: then it offers the same as at a crossing, see below.

**This is a rule for every district,** also for those that are laid out in another way: a dead end, or anything that takes more than about ten seconds to walk back through, ends in a teleporter, and from every teleporter she can choose any other she has found.

- One sleeps until she comes near for the first time. Then its two halves spring apart, and it is awake for the rest of the district. In a dead end the case before it opens first. At a crossing it wakes as soon as she comes in, even on the other side of the shaft: whoever comes in there sees both sides at once, the teleporter and the sign of the side way too (`Level.kept_in`).
- **E, Y on a gamepad, or Use on a phone,** the same key as for a case. It counts once she stands in it or walks through slowly: whoever runs past is not asked anything. Beside one the key never fires her gun. Where a case stands close by, the key is for whichever of the two she is nearer to.
- As long as she has not found a second one, the words over it say so, and shake their head when she presses the key.
- On the map W, A, S and D, or the stick of a gamepad or of the page on a phone, go to the next one in that direction, rather on the same line than nearer on another. E, J or A goes there, K or B stays. A mouse and a finger can take one directly, or the round picture beside it, or the train for the one that stands before it, and beside the map they stay. Time stands still as long as the map is open.
- What it offers first, at a crossing or before the train, is the nearest one with a side way she has not followed to its end, or else the one that is furthest along the road. There the key pressed twice by mistake sends her nowhere: it has to come a quarter of a second after the map has opened, and a finger half a second.
- The map leaves, she steps into the middle, it slams shut round her, and at the other one it springs open again. That takes about a second. Nobody can hurt her on the way, nor for a moment after it.

It is all in `game/src/road/ports.gd`. A room says where one stands: `"port": [23, 10]`, its middle and the row of the floor. It needs 3.4 free columns and is 3.8 high, and a wall beside it stands at least 2 from its middle, for its halves swing further than they come to rest. It is made of six pieces, `art/blender/capsule.py`: what stands still, asleep (`capsule`) and awake (`capsule_on`), and the left and the right half of its shell, once as they stand behind her and once as they stand before her (`_front`). They are built shut, and the game moves them.

## The train

The platform is the last room of a map, and the train on it is a piece, `carriage`. Its floor belongs to the room. `"train": [27.2, 50]` are the columns in which she counts as aboard, all of the open carriage. After a moment in there the doors shut and the train pulls away with her (`game/src/train.gd`). Once the doors are shut nobody can hurt her. The picture closes, and opens again inside the moving train.

**The ride** (`game/src/ride.gd`, the room `train_01`) is what lies between two districts: she walks through the coaches, past Nagi, Kuri and Momo, and gets off through the red door at the far end. What it is like in there stands in [train.md](train.md). It works wherever a room has a `train`, also without a map: see `--stops=` in [look.md](look.md#another-area).

- **It rolls on as long as she likes.** It still gathers speed when the picture opens. Nothing pushes her, and nothing in there has to be done.
- **Who only runs is through in eight seconds.** Before the last coach it brakes: what hangs leans forward, a lit platform slides in behind the red door, and the two halves of the door go apart. It is open when she gets there. Nobody has to press anything: in the doorway she runs out by herself. If she turns round, the train stands there with its door open.
- **She is the same when she gets off:** gold, weapons and their marks, and what she has drunk ([drinks.md](drinks.md)). Life she could still have won back is gone once she is on board. Life and flasks are only filled at the station of the next district. The key for a new run works everywhere in it.
- **It is no district.** `run.legs` goes up once per train, when she has got off. How many districts lie behind her says `run.behind()`: as many, less every map laid by hand that is nothing but a platform (`last_stop.json`). Every map laid by hand has an `id` of its own that no map of `maps.json` has (`short.json` 0, `short_2.json` 102): the test player finds its ways by it, and `node tools/plan/way.js FILE` makes them. There is no small map, no teleporter and no enemy, and no dice are thrown: with the same seed the same map follows.
- **Where it stands is worked out when the brakes take hold:** never so that a mast of the line outside is in front of the door (`MASTS` in `ride.gd`).

`--rooms=train` begins in it, with `--map=30` as part of a run, and `--ride=0` leaves it out: then the train leads straight into the next district. How such a room is built stands in [rooms.md](rooms.md), under "A room that rides".

The next district begins at its station: another map, stronger enemies, life and flasks full. She keeps what she carries.

When she dies, a run begins again in a new district, with the katana and the red SMG.

Places are only opened while the picture is dark, one in every tick (`_opens_next` in `main.gd`): the inside of the train after the doors have shut, and the next district after the ride, after a death and after the key for a new run. Each of them takes a moment, and while she still ran about the picture would stand still for it. The drawings of the three who live on the train are read bit by bit while she is on the platform (`Ride.comes`), and put away when she has got off. While she rides, what every district has again (its station and the pieces its places are put together from) stays open, unseen: so the next one is there as fast as without the train.

## The small map

`game/src/road/small_map.gd` draws the corner of the picture like the plan of a railway: a line for every place she has been in, from door to door, and it grows while she walks. A short pale end is a way she has not taken. The train is on it from the start, so she always knows where the road leads. A short district is drawn a little larger, so that its line does not end up under the train. A small upright mark is a teleporter that is awake, and at a dead end a gold square stands in its place as long as something is left to take there.

When she uses a teleporter, the same map comes to the middle of the picture, large. A red dot with the tag YOU is where she stands, and the one she would go to has a gold ring. Three pale dashes are the beginning of a way she has not taken. There it also shows the round pictures that hang over the doors (`game/art/signs`, cut out of pictures of `hint_NAME`): at the end of every side way, and on the line of a great place beside the road. A gold square on such a picture is a weapon she has left there. The round sign of a low hole stands on the line of its place once she has seen it: dark as long as she cannot get in, lit when she can, gone when she has taken what lies behind it. In the corner a small gold square stands for it once it is lit. `SmallMap.arrange` finds the spots for the pictures and the tag, all together, so that none lies on another, on a teleporter, on the train or on a line.

## How strong they are

They get stronger every four places. The `step` of a room says how far along the road it is, and every district she has behind her adds some more: in the run eight for the city and two for each of the other areas (`WEIGHS` and `LIGHT` in `game/src/run.gd`), with `--map` alone five. In the small rooms and the crossings nobody waits for her, but for the tram wash.

## Tests

```bash
godot --headless --path game --fixed-fps 60 res://tests/road.tscn -- --map=new --seed=3 --rides=30
```

This one takes every find, goes with every teleporter, back from the dead ends and over the map, rides thirty trains, dies in between, and checks what she carries, what lies in the cases and what the small map shows.

```bash
godot --headless --path game --fixed-fps 60 res://tests/train.tscn -- --map=30,13 --seed=4 --only=none --wild=10
godot --headless --path game --fixed-fps 60 res://tests/train.tscn -- --stops=harbour,platform/towers,platform --only=none
```

The ride: how long somebody takes who only runs, a minute of standing about, turning round after the brakes, nine ways to come to the red door, jumps that end anywhere in it, the key for a new run in every part of it, and what she has before and after. `--wild=10` rides ten more times with random keys.

```bash
godot --headless --path game --fixed-fps 60 res://tests/plan.tscn -- --map=new
```

Opens the large map of all hundred districts at every stage of finding, in two windows with keys and on three phones: nothing lies over anything else or under a button of the page, no word under its stick, a tap finds what is drawn there, and from every teleporter the four directions lead to every other. It also looks whether every piece of the crossings has its picture, for a missing one is simply not drawn. A minute and a half, `--windows=0,2` does only the first and the third of the five. With `--all` she stands in every teleporter in turn.

```bash
godot --headless --path game --fixed-fps 60 res://tests/sight.tscn -- --map=new --maps=1-100
```

Looks at the picture from every spot of every map she can stand on: no rain under a roof, no wall between two places that ends within the picture, a sign over every gate that leads aside. Two to four minutes for all hundred.

```bash
node tools/plan/way.js 17
godot --headless --path game --fixed-fps 60 --quit-after 14000 -- --map=17 --bot=run --only=none --trace
```

The test player goes straight to the train, through it and on into the next district. `--bot=seek` takes every find on the way and comes back with the teleporters, `--bot=play` does that too and fights.

```bash
godot --headless --path game --fixed-fps 60 res://tests/wild.tscn -- --map=17 --seed=3 --scenes=40 --foes
```

Presses keys at random all over a map, with enemies around her. In every fourth scene she begins in a teleporter.

```bash
godot --path game --fixed-fps 60 res://tests/tour.tscn -- --map=17 --only=none --still --hour=13 --weather=1 --out=/tmp "--spots=100.5,93,1;120.5,90,-1"
```

Pictures of any spots in a map, as the player sees them. Each is x, row, and 1 or -1 for the way she looks.

```bash
godot --path game --fixed-fps 60 res://tests/blind.tscn -- --map=17 --only=none --still --hour=13 --weather=1 --state=/tmp/a.json --out=/tmp/a "--do=right 2; right+jump 0.6; take 0.2"
```

For somebody who has never seen the map and has to find the way by looking only: plays a few steps from where she stood last, and shows what the player saw.

## The page

```bash
GAME=district web/build.sh
```

What the page says and shows in place of the usual is in `web/district.json`. Only what the maps name goes along: the places, each the way round it stands there, the crossings and the small rooms.

`GAME=holes web/build.sh` makes the page with the tram wash and the workshop under the Rooftops, `web/holes.json`: a short map first, `game/district/short.json`, then only maps in which the Rooftops stand as they are drawn and a small room comes before them. In the short map the door of the tram wash lies on the floor she lands on when she falls through the block of flats, so nobody can miss it.
