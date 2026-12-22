# Dead Sols

A 2D action roguevania that should play like Dead Cells and look as clean as Nine Sols. World, characters and art are original. The title is a working title.

![Noon turning to dusk at the great dial](web/cover.jpg)

This is the first room: one hero, two kinds of enemy, and a great dial that repaints the whole room from noon to dusk, night and dawn. Each turn of the dial brings the enemies back stronger.

- **[docs/path.md](docs/path.md)**: how the game gets made, and in what order
- **[docs/look.md](docs/look.md)**: the rules that keep the art looking like one hand drew it

## Play

Install [Godot 4.7](https://godotengine.org), open `game/project.godot` and press F5.

| | Keys | Gamepad |
|---|---|---|
| Run | A D or arrows | Left stick |
| Jump, twice | Space or Z | A |
| Strike (hold to keep swinging) | J, X or left mouse | X |
| Dodge through a blow | K, Shift, C or right mouse | B |
| Slam, in the air | S + J | Down + X |
| Drink | F or Q | LB |
| Turn the dial | E | Y |
| Restart, sound on or off | R, M | |

Dodge at the last moment and time slows down, and your next hit does double damage.

## Change something

The art tools need [Blender 5.3](https://www.blender.org) or newer, [Krita 5](https://krita.org) and Python 3 with `python3 -m pip install numpy opencv-python OpenEXR`. The `.sh` scripts need a Unix shell; on Windows, use Git Bash. They look for Blender in the usual places on Linux, Mac and Windows, but have only been run on Linux so far.

| To change | Do this |
|---|---|
| How the hero moves | The numbers at the top of `game/src/hero.gd`, then run the feel test |
| A pose, a swing, a costume | `art/source/hero.blend` in Blender. Then `art/render.sh hero` and `python3 art/ink/pack.py hero` |
| A drawing, by hand | `python3 art/krita/krita_step.py open hero idle`, paint in Krita, save, then the same with `send` |
| What stands in the room | Add your own models to `art/source/noon_grave_near.blend` (or `far`, `mid`, `play`, `front`). Then `LAYERS=near art/paint.sh noon_grave` |
| The shape of the room | The `grid` in `game/rooms/noon_grave_01.json`. Then `art/paint.sh noon_grave` builds the stone to fit |
| The colours of an hour | `game/art/hours.json`. Nothing to render |

Any model with an ordinary Blender material is drawn in the game's style: flat colour, shadow tone and ink lines are made for you. Every Blender file explains itself in its Scripting tab. `DRAFT=1` in front of `art/paint.sh` gives a quick, rough version.

Krita can open a clip once it has been rendered on your computer: `art/render.sh hero idle`.

```bash
godot --headless --path game res://tests/feel.tscn
```

That is the feel test: 28 measurements of speed, jump height, dodge timing and damage. It fails if a change drifts away from the tuning. If you change the feel on purpose, change the target in `game/tests/feel.gd` as well.

## Build for the browser

```bash
web/build.sh
```

The result is `game/export/page`, a folder any web host can serve. Windows and Linux builds are set up in Godot under Project, Export. The Linux build has been run; the Windows build has been made but never started.

## Folders

| | |
|---|---|
| `game/` | The Godot project: code, rooms, finished art and sound |
| `art/source/` | Blender files to open and edit |
| `art/blender/` | The scripts that first built those files, and that build the rooms |
| `art/ink/` | Turns the renders into flat colour and ink lines, and packs them for the game |
| `art/krita/`, `art/paintover/` | The hand-drawn step, and what has been painted so far |
| `tools/` | The script that makes every sound and the music |
| `web/` | The browser page |

Godot and the two fonts (Marcellus SC, Josefin Sans) keep their own licences, in `web/` and `game/fonts/`.
