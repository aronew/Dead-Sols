# Dead Sols

A 2D action roguevania that should play like Dead Cells and look like a crisp anime film: one thin ink line, flat colour, hard shadows. World, characters and art are original. The title is a working title.

![The hero cuts down an archer high above a canal at dusk](web/cover.jpg)

You start in a rainy station and run on through the city: a tall yard between apartment blocks, wooden rooftops, a market street under the railway, a stone bridge past a waterfall, a street of stairs up a hillside, a canal that mirrors the whole city. Every room is built by hand. Which rooms come, in which order, which way round and who waits in them is new in every run. There are no ladders and no loading screens between rooms.

One hero, six kinds of enemy, and they slowly get stronger. The day goes by while you play: the sun comes up behind the city, clouds draw together, it rains, the sun goes down and one window after another lights up. A whole day takes about ten minutes.

- **[docs/path.md](docs/path.md)**: how the game gets made, and in what order
- **[docs/rooms.md](docs/rooms.md)**: how rooms become a level, and how to add one
- **[docs/look.md](docs/look.md)**: the rules that keep the art looking like one hand drew it
- **[docs/concepts/weapons](docs/concepts/weapons/README.md)**: eight new weapons on paper, to choose from

## Play

Install [Godot 4.7](https://godotengine.org), open `game/project.godot` and press F5.

| | Keys | Gamepad |
|---|---|---|
| Run | A D or arrows | Left stick |
| Jump, twice | Space, W, Up or Z | A |
| Drop through a platform | S + Space | Down + A |
| Strike (hold to keep swinging) | J, X or left mouse | X |
| Roll through a blow | K, Shift, C or right mouse | B |
| Long leap | Roll, then jump | B, then A |
| Cut straight through | Roll at the last moment, then strike | B, then X |
| Slam, in the air | S + J | Down + X |
| Drink | F or Q | LB |
| Restart | R | Back |
| Sound, flash frames | M, N | |

Roll at the last moment and time slows down. Strike while the enemy is marked, and the hero cuts straight through it.

## Change something

| To change | Do this |
|---|---|
| How the hero moves and hits | The numbers at the top of `game/src/hero.gd`, then run the feel test |
| Which rooms can come in a run | `ROOMS` at the top of `game/src/run.gd` |
| Where enemies can stand in a room, and where the pigeons sit | `spots` and `birds` in its file in `game/rooms` |
| How many enemies there are, and how fast they get stronger | `foes` in `game/src/run.gd` |
| How an enemy fights | Its own small file in `game/src`, for example `riot.gd` |
| How a room looks | Open its file in `art/source`, for example `market.blend`, add or change models, then `bash art/place.sh market` |
| The colours of an hour, in all rooms | `game/art/station/palette.json`, then `python3 art/hours.py station` |
| A drawing, by hand | `python3 art/krita/krita_step.py open hero idle`, paint in Krita, save, then the same with `send` |
| A pose or a whole move | See [docs/path.md](docs/path.md#a-new-move) |
| A sound | `python3 tools/make_sounds.py hit1` |

**Your own models** go into the collection MINE of a room's Blender file. Give them ordinary Blender materials with a Base Color: the game draws their shadows and ink lines by itself. The file explains itself in its Scripting tab. A room's floors and walls are the `grid` in `game/rooms`; the models only show them.

The art tools need [Blender 5.3](https://www.blender.org) or newer, [Krita 5](https://krita.org) for painting, and Python 3 with these packages:

```bash
python3 -m pip install numpy opencv-python OpenEXR shapely mapbox-earcut scipy soundfile
```

The `.sh` scripts need a Unix shell; on Windows, use Git Bash. They look for Blender in the usual places on Linux, Mac and Windows, but have only been run on Linux so far.

## Test

```bash
godot --headless --path game --fixed-fps 60 res://tests/feel.tscn
```

The feel test measures speed, jumps, dodges, swings and every enemy's timing, and fails if a change drifts away from the tuning. If you change the feel on purpose, change the target in `game/tests/feel.gd` as well.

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
godot --path game -- --bot
```

A bot plays the game by itself. `--bot=tour` shows every move, `--bot=duel` answers every blow with the cut, `--bot=clumsy` misses half the warnings, `--bot=run` runs from room to room. `--hour=18` starts at six in the evening, `--weather=1` keeps it raining, `--seed=7` always plans the same run, and `--rooms=yard,market~` plays only these rooms, the market the other way round.

## Build for the browser

```bash
web/build.sh
```

The result is `game/export/page`, a folder any web host can serve. Windows and Linux builds are set up in Godot under Project, Export; the Windows build has never been started.

## Folders

| | |
|---|---|
| `game/` | The Godot project: code, rooms, finished art and sound |
| `art/source/` | Blender files to open and edit |
| `art/blender/` | The scripts that first built those files, and that render and export them |
| `art/ink/` | Cuts the shadows and finds the lines of a place; packs the drawings of a character |
| `art/redraw/` | Lays rough poses out for drawing, and puts the finished drawings back on the animation |
| `art/paintover/` | Every finished drawing, one picture per pose |
| `art/chunks/` | Where each enemy is cut into pieces |
| `art/krita/` | Opens those drawings in Krita and brings them back |
| `tools/` | The script that makes every sound and the music, and the one that walks through every room |
| `web/` | The browser page |

Godot and the font Saira Condensed keep their own licences, in `web/` and `game/fonts/`.
