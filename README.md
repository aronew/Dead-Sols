# Dead Sols

A 2D action roguevania that should play like Dead Cells and look like a crisp anime film: one thin ink line, flat colour, hard shadows. World, characters and art are original. The title is a working title.

![The hero cuts down an archer high above a canal at dusk](web/cover.jpg)

You start in a rainy station and run on through the city: a tall yard between apartment blocks, wooden rooftops, a market street under the railway, a stone bridge past a waterfall, a street of stairs up a hillside, a canal that mirrors the whole city, a car park whose ramps turn back twice on the way up to its roof. From there a train takes you on, past a bartender and a smith: to an old town at dusk with a tiger of light, a river village on stilts at night, a harbour with a giant hologram and white towers over the haze ([docs/look.md](docs/look.md#another-area)), and back into the city. Every place is built by hand. How they lie, which way round and who waits in them is new in every run. There are no ladders and no loading screens between rooms.

One hero, six swords, three guns, twenty-two kinds of enemy, and they slowly get stronger. What they leave behind buys weapons and makes them better, for this run. The day goes by while you play: the sun comes up behind the city, clouds draw together, it rains, the sun goes down and one window after another lights up. A whole day takes about ten minutes.

- **[docs/gdd.md](docs/gdd.md)**: the design document. What the game should be, what it has, what is agreed and what is still missing
- **[docs/path.md](docs/path.md)**: how the game gets made
- **[docs/rooms.md](docs/rooms.md)**: how rooms become a level, and how to add one
- **[docs/run.md](docs/run.md)**: one run as it is in the game now, and the plan for all that is still to come: bosses, sols, more districts
- **[docs/district.md](docs/district.md)**: how a district is laid out: places above and beside each other. One road winds through them to a train, side ways lead to a weapon to take, and teleporters save the way back
- **[docs/train.md](docs/train.md)**: the inside of the train between two districts, and the three who live there
- **[docs/gold.md](docs/gold.md)**: what enemies leave behind in such a district, what it buys, and what Kuri does for it on the train
- **[docs/sols.md](docs/sols.md)**: what they also lose, and what Momo builds for it that stays when she falls
- **[docs/saving.md](docs/saving.md)**: what stays when the game is shut, and how a run is left and gone on with
- **[docs/drinks.md](docs/drinks.md)**: what Nagi serves on the first three rides of a run, what it changes, and how a new drink is made
- **[docs/market.md](docs/market.md)**: a test level in plain blocks, with rooms three storeys tall. It stands beside the game
- **[docs/look.md](docs/look.md)**: the rules that keep the art looking like one hand drew it
- **[docs/concepts/weapons](docs/concepts/weapons/README.md)**: the drawings her weapons began as

## Play

Install [Godot 4.7](https://godotengine.org), open `game/project.godot` and press F5.

| | Keys | Gamepad |
|---|---|---|
| Run | A D or arrows | Left stick |
| Jump, twice | Space, W, Up or Z | A |
| Drop through a platform | S + Space | Down + A |
| Slide on her knees, while she runs, once she has earned it | S | Down |
| Strike (hold to keep swinging) | J, X or left mouse | X |
| Roll through a blow | K, Shift, C or right mouse | B |
| Long leap | Roll or slide, then jump | B or Down, then A |
| Cut straight through | Roll at the last moment, then strike | B, then X |
| Slam, in the air | S + J | Down + X |
| Shoot, or hold it | L or V | Right trigger |
| Buy, take a drink, upgrade, use a teleporter | E | Y |
| Heal, out of a flask | F or Q | LB |
| Restart | R | Back |
| Sound, flash frames | M, N | |

Roll at the last moment and time slows down. Strike while the enemy is marked, and the hero cuts straight through it.

On a phone there are buttons on the screen, a quick pull down on the stick while she runs is the slide, and one more button, Use, where there is something to buy or to use.

## Weapons

She carries one sword and one gun. The one she isn't using hangs on her back. She begins with katana and red SMG and finds the others in cases, at the ends of side ways and beside the trains. To try them all out, `godot --path game -- --rooms=...` plays rooms one behind the other, and there the number keys take any of them.

| | Weapon | How she fights with it |
|---|---|---|
| 1 | Katana | The first one. Quick, four cuts, no weakness |
| 2 | Giant sword | Slow and long. Goes through shields, and a swing she has started can't be knocked out of her |
| 3 | Twin blades | The fastest, and very short. Small cuts that keep bleeding; the last one slides her through the enemy |
| 4 | Long katana | The first cut out of the sheath hits hardest. Every cut leaves a line, and all of them open when the blade clicks back in |
| 5 | Whip sword | Hits far and on all sides, hooks light enemies and reels them in |
| 6 | Motor sword | Hold the button and it keeps sawing, even through a shield |
| 7 | Laser cannon | Hold to charge, let go to fire. One beam through everybody, up to five lamps strong |
| 8 | Red SMG | A tap is three shots, holding it empties the magazine. She fires while running, sliding, jumping and turning over |
| 9 | Double-barrel | Two shots up close that throw enemies back. In the air, the first one lifts her |

## Change something

| To change | Do this |
|---|---|
| How the hero moves | The numbers at the top of `game/src/hero.gd`, then run the feel test |
| How a weapon fights | Its own small file in `game/src/arms`, for example `whip.gd`, then run the weapon test |
| How a weapon looks | Its entry in `art/weapons/plates.json`. See [docs/path.md](docs/path.md#a-new-weapon) |
| Which districts come in a run, and in which order | `ROUTE` at the top of `game/src/run.gd`. See [docs/run.md](docs/run.md#the-run-as-it-is-in-the-game) |
| Where enemies can stand in a room, and where the pigeons sit | `spots` and `birds` in its file in `game/rooms` |
| How many enemies there are, and how fast they get stronger | `foes` in `game/src/run.gd` |
| How an enemy fights | Its own small file in `game/src`, for example `riot.gd` |
| How a room looks | Open its file in `art/source`, for example `market.blend`, add or change models, then `bash art/place.sh market` |
| How a district is laid out | The lists and rules at the top of `tools/plan/maps.js`. See [docs/district.md](docs/district.md) |
| What Momo builds, and what it costs | `LIST` in `game/src/shop.gd`. How many sols an enemy has: `WORTH` in `game/src/sols.gd` |
| What gold an enemy has on him, and what things cost | `WORTH` in `game/src/gold.gd`, `PRICE` in `game/src/road/road.gd` and in `game/src/forge.gd`. See [docs/gold.md](docs/gold.md) |
| The colours of an hour, in all rooms | `game/art/station/palette.json`, then `python3 art/hours.py station` |
| The light of another area | `art/areas/NAME.json`, then `python3 art/area.py NAME` (after new rows in the station's file: `python3 art/area.py NAME lent`). See [docs/look.md](docs/look.md#another-area) |
| A drawing, by hand | `python3 art/krita/krita_step.py open hero idle`, paint in Krita, save, then the same with `send` |
| A pose or a whole move | See [docs/path.md](docs/path.md#a-new-move) |
| A sound | `python3 tools/make_sounds.py hit1` |

**Your own models** go into the collection MINE of a room's Blender file. Give them ordinary Blender materials with a Base Color: the game draws their shadows and ink lines by itself. The file explains itself in its Scripting tab. A room's floors and walls are the `grid` in `game/rooms`; the models only show them.

The art tools need [Blender 5.3](https://www.blender.org) or newer, [Krita 5](https://krita.org) for painting, and Python 3 with these packages:

```bash
python3 -m pip install numpy opencv-python OpenEXR shapely mapbox-earcut scipy soundfile pillow
```

The `.sh` scripts need a Unix shell; on Windows, use Git Bash. They look for Blender in the usual places on Linux, Mac and Windows, but have only been run on Linux so far.

## Test

```bash
godot --headless --path game --fixed-fps 60 res://tests/feel.tscn
```

The feel test measures speed, jumps, dodges, swings and every enemy's timing, and fails if a change drifts away from the tuning. If you change the feel on purpose, change the target in `game/tests/feel.gd` as well.

```bash
godot --headless --path game --fixed-fps 60 res://tests/arms.tscn
```

The same for her weapons: how soon each one hits, how much a whole round does, and everything only that weapon can do.

```bash
godot --headless --path game --fixed-fps 60 res://tests/stairs.tscn
```

The same for stairs and slopes: running, jumping, rolling and fighting on them, for the hero and for everybody else.

```bash
node tools/ways.js
```

This moves the hero through every room, both ways round, with exactly the game's physics. It fails if a door cannot be reached or if there is a place to get stuck in.

```bash
godot --headless --path game res://tests/run.tscn
```

This plans 300 runs and checks each of them: no room twice in a row, every door on one level, nobody waiting right behind a door.

```bash
godot --headless --path game --fixed-fps 60 res://tests/wild.tscn -- --rooms=station,yard,yard~ --scenes=40 --foes
```

This presses keys at random from many places, with enemies around her, and fails if she gets stuck, sinks into the ground or falls out of the world.

```bash
godot --headless --path game --fixed-fps 60 res://tests/foes.tscn
godot --headless --path game --fixed-fps 60 res://tests/turns.tscn -- --fights=5
```

The first checks what the enemies share: blows that travel, marks on the floor, whose turn it is. The second lets groups of them fight her and counts their blows in ten seconds.

```bash
godot --headless --path game --fixed-fps 60 res://tests/apart.tscn -- --bot=play --who --only_maps=30,206
```

Whether one can tell them apart: the test player goes through these maps, and it counts in how many steps two of them stand in one spot, how often they step to and fro, and whether making room ever takes somebody off his floor. Without `--only_maps=` it takes ten maps, and `--part=1/2` is the first half of them.

```bash
godot --headless --path game --fixed-fps 60 res://tests/gold.tscn -- --map=30 --seed=32
godot --headless --path game --fixed-fps 60 res://tests/forge.tscn -- --map=30 --seed=32 --rooms=train --only=none
godot --headless --path game --fixed-fps 60 res://tests/train.tscn -- --map=30,13 --seed=4 --only=none
godot --headless --path game --fixed-fps 60 res://tests/people.tscn -- --rooms=train --only=none
godot --headless --path game --fixed-fps 60 res://tests/harder.tscn
godot --headless --path game --fixed-fps 60 res://tests/looks.tscn -- --map=30 --seed=32
godot --headless --path game --fixed-fps 60 res://tests/purse.tscn -- --map=30 --seed=32
godot --headless --path game --fixed-fps 60 res://tests/drinks.tscn
godot --headless --path game --fixed-fps 60 res://tests/later.tscn -- --route=station,oldtown,harbour --map=30,13 --seed=4 --only=none --ride=0
```

These are for a district: the gold and the cases, Kuri's trade on the train, the ride itself, the three who live there, that a weapon from Kuri hits harder in every way it has and has the light that belongs to it wherever it is seen, the books of a whole run, and Nagi's drinks: what stands on her tray, and what each of them does. The last one is for the page: what happens when she gets to an area that has not arrived yet, or never does.

```bash
godot --headless --path game --fixed-fps 60 res://tests/journey.tscn
```

The whole run, through all its areas and round again: whether every district is the one whose places were opened in the dark, whole and in its own colours, whether she keeps what is hers from train to train, and whether a new run begins in the city wherever she dies and whenever R is pressed. Four minutes; `-- --part=maps,days,starts,rounds,dies,again` takes only some of its parts.

```bash
godot --headless --path game --fixed-fps 60 res://tests/areas.tscn -- --in=village --bot=play
```

The test player through every map of an area, with everybody there: whether it reaches the train, in how many seconds, with how much gold and how much life it has lost. `--part=2/3` takes the second third of the maps, `--only_maps=209,213` only these, `--passes=3` walks each three times, and `--bot=clumsy` shows how a middling player fares.

```bash
godot --path game -- --rooms=... --bot
```

A bot plays the game by itself, from the station on through one room after another. The run as it is meant has another map of the city every time, and there the bot needs one whose ways it has: `--route=all --map=30 --bot=play`. `--bot=tour` shows every move, `--bot=duel` answers every blow with the cut, `--bot=clumsy` misses half the warnings, `--bot=run` runs from room to room. `--sword=whip --gun=laser` gives her these weapons, `--bot=arms` goes through every move of the sword and `--bot=guns` of the gun. `--bot=gunner` plays whole runs with the gun, `--bot=my/steps.json` plays the steps in a file, and `--near=1.3 --bare` films it from closer, without words. `--hour=18` starts at six in the evening, `--weather=1` keeps it raining, `--seed=7` always plans the same run, and `--rooms=yard,market~` plays only these rooms, the market the other way round. `--map=new` plays a district, a new one every run, and `--map=17` always this one. `--stops=harbour,harbour~/towers,towers~` plays the rooms of several districts, one district after the other, and `--stop=1` begins with the second. `--rooms=train` begins in the train that runs between them, and `--ride=0` leaves the ride out. `--drinks=pinwheel,hops` gives her two of Nagi's drinks from the start, `--serve=pinwheel,chaser,double` says what stands on the first tray, and `--bar=all` serves all fifteen. In a district (`--map=`) `--gold=900` gives her gold and `--plus=2` two weapons Kuri has already worked on, `--bot=run` goes straight to the train and `--bot=seek` takes every find on the way that it can pay.

## Build for the browser

```bash
web/build.sh
```

The result is `game/export/page`, a folder any web host can serve. The game begins as soon as the city and the train are there. What only one of the areas behind them needs comes while she plays (`oldtown.1.json` and so on), and `game/src/later.gd` opens it when she gets there. With `SPLIT=1 PACK=1` all of it travels in a few dozen files, zipped inside, the engine too: the game then begins after about 135 MB. `GAME=district web/build.sh` builds the test page of a district instead. The script turns the pictures into WebP, which carries the same pixels in half the size, so it needs Python with `pillow`. Windows and Linux builds are set up in Godot under Project, Export; the Windows build has never been started.

## Folders

| | |
|---|---|
| `game/` | The Godot project: code, rooms, finished art and sound |
| `art/source/` | Blender files to open and edit |
| `art/blender/` | The scripts that first built those files, and that render and export them |
| `art/ink/` | Cuts the shadows and finds the lines of a place; packs the drawings of a character |
| `art/redraw/` | Lays rough poses out for drawing, and puts the finished drawings back on the animation |
| `art/paintover/` | Every finished drawing, one picture per pose |
| `art/weapons/` | One clean picture of every weapon, and the scripts that lay it into the drawings of her |
| `art/chunks/` | Where each enemy is cut into pieces |
| `art/krita/` | Opens those drawings in Krita and brings them back |
| `tools/` | The script that makes every sound and the music, and the one that walks through every room |
| `web/` | The browser page |

Godot and the font Saira Condensed keep their own licences, in `web/` and `game/fonts/`.
