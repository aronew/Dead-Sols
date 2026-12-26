# A district

One district is a map: finished places lie beside, above and below each other, and one road winds up, down and back through them to a train. Between the places stand **crossings**, narrow shafts with doors at different heights. At every crossing one way is the road, and one leads aside to a dead end with something to find.

It is a test page beside the normal game, to find out how a district should be laid out. `godot --path game -- --map=new` plays it. The normal run has nothing of it.

The maps are not made while the game runs. A planner tries all there are, proves that she can walk each one with her real jumps, and keeps the hundred best in one file. The game takes one of them for every run.

## The rules of a map

- **The road:** station, P1, X1, P2, X2, P3, X3, P4, platform. P1 to P4 are places, X1 to X3 crossings. Station and P1 are joined directly, and so are P4 and the platform.
- **Which way round:** places with arrows painted in them are only walked to the right: car park, yard, store, theatre, aquarium, storm drain, palm house, car ferry. Canal, rooftops, bridge, market and street of stairs may also be walked to the left. `name~` is a place turned round, and both versions are used.
- **It turns back:** P2 or P3 or both are walked to the left, P1 and P4 to the right.
- **Up is `park`,** a tower with a lift. **Down is `tank`,** the block of flats with the hole through every floor. Every map has two towers and one block of flats. The two towers are never the same building: one is a parking tower, the other a store for festival floats.
- **Three side ways,** one at each crossing. One is a whole folded place with the big find in a small room behind it. The other two are small rooms: keys, shrine, band, arcade, three different ones in a map.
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
| `godot --path game -- --map=17` | plays this map; `--map=new` another one in every run |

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
| `fest_…` | the same eight pieces once more, for the store with the festival floats: the same ground, racks, galleries and platform in another building |
| `tank_top` | a flat roof with the hole in it |
| `tank_a` to `tank_d` | a storey of cut-open flats. One piece of furniture at the edge of the hole is a step for the way back up |
| `tank_foot` | the wreck of the water tank, and the way out |

`maps.json` only knows `park`. Which of the two towers of a map is the store for floats goes by the number of the map (`Run._wears`), so that it comes first in one half of them and second in the other. `crossing.js` draws a single tower as the store when it is asked with `"look": "fest"`.

## The walls between the places

Between two rooms stands a wall, 4.5 cells thick, with a gate through it at every door (`art/blender/pier.py`). There are three gates: `gate_on` for the road, `gate_side` for a way that leads aside, `gate_wall` where there is no door. Each comes in three materials, so that one can tell the buildings apart: concrete at the parking tower and between two places, brick (`_b`) at the block of flats, plaster (`_c`) at the store for floats (`FACES` in `level.gd`).

Over a gate of the road hangs a sign with a train and an arrow. **Over a gate that leads aside hangs a round lit sign with a picture of what is behind it,** a palm leaf for the palm house, a key for the room with the keys: `hint_NAME`, one for every place that can hang at a crossing. `Level._gates` puts all of them in.

## What there is to find

At the end of every side way stands a case, and in the great one two. A case opens by itself when she comes near, and a weapon she does not carry floats over it, with its name and what it does. **She takes it with E, Y on a gamepad, or Take on a phone, and leaves her own in its place.** So nothing is ever lost, and nobody has to take anything. Beside a case these keys never fire her gun, and the button on the phone never does. The two cases of the great find hold a sword and a gun.

The number keys for other weapons are off in a district, or there would be nothing to find.

It is all in `game/src/road/road.gd`. A room with a find says where: `"find": [20, 10]`, the column and the row of the floor. The cases are pieces like any other, `art/blender/case.py` and `case_open.py`.

## The train

The platform is the last room of a map, and the train on it is a piece, `carriage`. Its floor belongs to the room. `"train": [27.2, 50]` are the columns in which she counts as aboard, all of the open carriage. After a moment in there the doors shut, the train pulls away with her, and the next district begins at its station: another map, stronger enemies, life and flasks full. She keeps what she carries. Once the doors are shut nobody can hurt her.

When she dies, a run begins again in a new district, with the katana and the red SMG.

The places of the next district are opened while the picture is dark, one in every tick (`Road.opens_next`), after a ride, after a death and after the key for a new run. Each of them takes a moment, and while she still ran about on the platform the picture would stand still for it.

## The small map

`game/src/road/small_map.gd` draws the corner of the picture like the plan of a railway: a line for every place she has been in, from door to door, and it grows while she walks. A short pale end is a way she has not taken, a gold square a case she has not taken anything from. The train is on it from the start, so she always knows where the road leads.

## How strong they are

In the normal run they get stronger every four rooms. In a district the `step` of a room says how far along the road it is, and every train she has taken adds five. In the small rooms and the crossings nobody waits for her.

## Tests

```bash
godot --headless --path game --fixed-fps 60 res://tests/road.tscn -- --map=new --seed=3 --rides=30
```

This one takes every find of thirty districts in a row, rides the trains between them, dies in between, and checks what she carries, what lies in the cases and what the small map shows.

```bash
godot --headless --path game --fixed-fps 60 res://tests/sight.tscn -- --map=new --maps=1-100
```

Looks at the picture from every spot of every map she can stand on: no rain under a roof, no wall between two places that ends within the picture, a sign over every gate that leads aside. Two to four minutes for all hundred.

```bash
node tools/plan/way.js 17
godot --headless --path game --fixed-fps 60 --quit-after 14000 -- --map=17 --bot=run --only=none --trace
```

The test player goes straight to the train. `--bot=seek` takes every find on the way, `--bot=play` does that too and fights.

```bash
godot --headless --path game --fixed-fps 60 res://tests/wild.tscn -- --map=17 --seed=3 --scenes=40 --foes
```

Presses keys at random all over a map, with enemies around her.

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
