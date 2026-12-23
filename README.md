# Dead Sols

A 2D action roguevania that should play like Dead Cells and look like a crisp anime film: one thin ink line, flat colour, hard shadows. World, characters and art are original. The title is a working title.

![The hero cuts down an enemy at a rainy station](web/cover.jpg)

This is the first playable place, a station in the rain where every clock has stopped. One hero, six kinds of enemy, and a big clock that turns the whole place from rain to night, morning and noon. Every hour the enemies come back stronger.

- **[docs/path.md](docs/path.md)**: how the game gets made, and in what order
- **[docs/look.md](docs/look.md)**: the rules that keep the art looking like one hand drew it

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
| Set the clock forward | E | Y |
| Restart | R | Back |
| Sound, flash frames | M, N | |

Roll at the last moment and time slows down. Strike while the enemy is marked, and the hero cuts straight through it.

## Change something

| To change | Do this |
|---|---|
| How the hero moves and hits | The numbers at the top of `game/src/hero.gd`, then run the feel test |
| Which enemies stand where, and where the pigeons sit | `enemies` and `birds` in `game/rooms/station_01.json` |
| How an enemy fights | Its own small file in `game/src`, for example `riot.gd` |
| The station itself | Open `art/source/station.blend`, add or change models, then `bash art/place.sh station` |
| The colours of an hour | `game/art/station/palette.json`, then `python3 art/hours.py station` |
| A drawing, by hand | `python3 art/krita/krita_step.py open hero idle`, paint in Krita, save, then the same with `send` |
| A pose or a whole move | See [docs/path.md](docs/path.md#a-new-move) |
| A sound | `python3 tools/make_sounds.py hit1` |

**Your own models** go into the collection MINE of `station.blend`. Give them ordinary Blender materials with a Base Color: the game draws their shadows and ink lines by itself. The file explains itself in its Scripting tab. The room's floors and walls are the `grid` in `station_01.json`; the models only show them.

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
godot --path game -- --bot
```

A bot plays the game by itself. `--bot=tour` shows every move, `--bot=duel` answers every blow with the cut, `--bot=clumsy` misses half the warnings. `--hour=3` starts at a later hour.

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
| `art/krita/` | Opens those drawings in Krita and brings them back |
| `tools/` | The script that makes every sound and the music |
| `web/` | The browser page |

Godot and the font Saira Condensed keep their own licences, in `web/` and `game/fonts/`.
