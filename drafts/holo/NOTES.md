# NOTES holo (light one can see through)

Working copy of the engineer for holograms. Nothing outside SW/holo is changed.

## State: paused at 21:21 on the coordinator's word
**The code is written from end to end, but nothing has been built or drawn with it yet.** No room with a figure exists in game/art, no picture was taken since the baseline.
- Python files compile, all json files load. art/ink/figures.py ran on six drawings (try_robe, try_crane, try_walker, kai, rain_moon, sea_city) and gave whole meshes: 800 to 8200 triangles each, under 0.3 s.
- figure.gd, place.gd, scenery.gd pass Godot's parser (--check-only). That check cannot go further, it does not know the autoloads Art and Sfx. They have never run.
- **The four new shader files and the changed wet.gdshader have never been compiled.** Expect mistakes there first.
- Reading the code again at the pause showed two mistakes in place.gd and figures.py, both fixed but not run: drawings without thin lines (bowl, arm) would have stopped the room from loading, and a typed array was filled in a way Godot may refuse. There may be more of this kind.
- My build of the test room was still waiting for a free slot when the pause came. I stopped it; it had written nothing.
- Baseline: originals in build/before (art, docs, src, tests, rooms, some game/art, md5.txt), 26 pictures of station and car park in pics/before (1280x720, the same to the pixel when taken twice). Untouched code rebuilt decks byte for byte: place.bin decks fea2392b..., decks_flip 5201b9d5... (mirror.png 8dcfa17b..., flip 5643af3e...). **Not yet repeated with the new code.**

## Files
New, to be taken over:
- art/ink/figures.py: reads art/source/holo/*.json, makes the meshes, the order of drawing (class Order), the picture glow.png.
- game/src/figure.gd (class Figure): one drawing in the game: bends, turning, poses, travelling, breathing.
- game/src/holo.gdshaderinc: the vertex stage all drawings share. holo.gdshader: light, and the thin lines of paint. holo_depth.gdshader: only how near a solid's faces are, drawn before them, so that its far side does not show. paint.gdshader: flat paint.
- the .uid files beside them.

Changed, to be taken over:
- art/blender/place_kit.py: goes= in part(); hologram(), figure(), _stand(), _way(); the text NOTES at its end.
- art/blender/place_export.py: objects with the property `figure` go into info["figures"] instead of being exported as faces.
- art/ink/place.py: only main() and mirror(). far_city() is untouched.
- game/src/place.gd: open() (order, turns, figures), look(), and new functions _drawings, _mirror_lights, _heaps, _still, behind, on_its_way. The palette line and the line `var far :=` are untouched.
- game/src/scenery.gd: the list in warm_up() and four lines in look(). prepare() and prepare_common() are untouched.
- game/src/wet.gdshader: light_* uniforms, shone(), behind() also says which lights a wall hides.

Only for tests, not to be taken over: game/art/station/palette.json and palette.bin (24 test rows at the end, made by tmp/rows.py from the original), art/blender/holo.py, game/rooms/holo_01.json, art/source/holo/try_*.json (stand-ins, made by tmp/standins.py), art/source/decks.blend and .blend1 (rebuilt with the untouched code), tmp, pics, build.
Not mine: game/tests/blind.gd was brought up to date from outside at 20:56.

Putting it together: every file I changed started from the version that SW/base still has (shared/files too, where it has that file). SW/area differs from base in place.py, place.gd and scenery.gd, in the lines I was told to leave alone. A trial merge has not been made.
Not changed by me, but different from SW/base: game/src/hero.gd, game/src/main.gd, game/tests/roomlifts.gd. This copy has a file .own, so the helpers do not bring it up to date. Do that before the last checks.
A copy that takes this over has to run `godot --headless --path game --import` once, or Godot does not find the class Figure.

## The contract as built
- `S.hologram(name, figure, x, y, z, high, colours, front=False, fog=0.0, reads=0, goes=None)`. As in DISTRICTS.md, plus goes. colours="coral" needs the rows coral_deep, _mid, _light, _line, _ring, _halo in the palette, or the build stops with a message. front=True needs y below 0.
- `S.figure(name, figure, x, y, z, high, rows, fog=0.0, reads=0, goes=None)`. rows only needs the tones the drawing has. No glow, no rings, no foot of shreds.
- `goes=[dx, dz, seconds, rest, start]` for all three; rest and start can be left out. Even speed. Light fades in and out within 1.4 s at both ends; parts and paint appear and vanish at once, so they have to begin and end unseen.
- Figure files as in DISTRICTS.md. Settled where that was open: `flat` of a ring is its own height as a share of the figure's height; below 0 one looks up at it, so its upper half is the near, bright one. A face of a solid may be {"at": [i, j, k], "tone": "deep"} and then keeps that tone (the real crane.json has such faces). Four bends at most.
- place.bin gets the parts still*, fig0_* … and the head keys figures, still, lights, order only when a place has figures. glow.png lies beside it.
- Order: every light has a rung of its own, from far to near, below -1. Lines and see-through patches of the room behind a light are drawn before it. While light is in the picture, the far city's lines and clouds go to -99. 16 rungs at most; a wet floor shows the six largest lights.
- Colours of a real district go into art/areas/AREA.json as rows with kind "clear".

## Test scene
Room `holo` (art/blender/holo.py, game/rooms/holo_01.json, 72 cells): wet deck, open water from x 42 to 60 and behind the deck, dark tower at depth 52, far towers. Light: robe (coral, x 2), crane (cyan, x 38), kai ring (amber, x 74), a ring in front of the hero (x 33), a small green crane that travels. Paint: shop sign, poster, somebody walking (goes), somebody standing. A ferry with goes.
Build, from this folder: `ONE=1 bash ../bin/build.sh holo` (without ONE=1 also turned round). Pictures: `bash tmp/shot.sh holo pics/NAME 23 1 "8,17,1;34,17,1;50,18,1"`, W=1920 H=1080 for full size, SHEET=1 for one sheet.
For decks never build.sh: `REBUILD=1 bash art/place.sh decks`. For the byte comparison put build/before/game_art/station/palette.json back first, and the test rows (python3 tmp/rows.py, python3 art/hours.py station) afterwards.

## To do, in this order
1. Build the room, get the shaders to compile, first pictures.
2. decks byte for byte, and station and decks pictures against pics/before.
3. The look against the owner's crops (pics/ref), at 23 1, 23 0, 18.9 1, 13 1, 12 0 in full size and as a film.
4. The real figures instead of the stand-ins. Finished so far: solids/crane, tiger/tiger, ten signs, six umbrella people. Woman and globe were not there yet.
5. Turned round, stark frames, hush, strips between rooms, six lights at once, browser (WebGL 2), the existing tests, trial merge with SW/area.
6. docs/rooms.md, "Light that stands in the air". Not begun.

## Known gaps
- S.figure paints rows with an alpha (steam) solid. They need a see-through way of their own.
- The tiger's rings in the owner's picture are broad bands; a ring has no thickness of its own yet. The finished tiger.json and crane.json bring no rings at all, somebody has to add them.
- The faint column of light with upright lines round the owner's crane is not made.
- How faint front=True is (0.34), the breathing, the net and the shreds are first guesses, never seen.
