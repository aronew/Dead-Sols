# The path

**In one line:** build places in Blender and let the game ink them live, pose characters in Blender and draw over the poses, and put all the care into timing in Godot.

Films like Akira look the way they do because every frame is a decision: one line, flat colour, a hard shadow, and drawings held exactly as long as they need. Dead Cells plays the way it does because of tight timing, forgiving input and blows you can feel. Neither needs a fancy engine. Both need a pipeline that makes changing your mind cheap.

## How each thing is made

| | Made in | Then |
|---|---|---|
| Places | Blender: plain models with flat colours | The game draws them live as inked 3D: exact shadows, one thin line, every time of the day |
| Hero and enemies | Blender: a rough figure on a skeleton, posed for every drawing | Each pose is drawn over once, cleaned up by a script, and played as a 2D drawing |
| Her weapons | One clean picture of each, traced from the approved drawing | A script lays it into every drawing of her, turned the way the pose holds it |
| Swings, hits, dust, blood, oil, rain | Drawn by code in Godot, in the same flat style | |
| The pieces a body bursts into | Cut out of the finished drawings, each with a painted cut face | They fly, roll down stairs, and lie where they stop |
| Open water | The game looks at the world a second time, from below the water | The picture is torn into strokes, the way a background painter paints a reflection |
| Feel | Godot, in steps of 1/60 second | Checked by a test after every change |

Three things make it hold together:

- **3D gives consistency.** A turned head, a sword's reach, the depth of a street: all exact, in every drawing and from every camera position.
- **Drawing gives life.** Rough 3D figures look stiff. The finished drawings do not, but they stand exactly where the 3D pose stands, so nothing about the timing or the reach changes.
- **Code gives the snap.** Freezing for a few steps on a hit, a camera that jumps in, time that slows: none of this needs a drawing.

## A new room

[docs/rooms.md](rooms.md) goes through it step by step. In short: draw the floors as a small grid, play it with nothing but the grid until the way through is fun, and only then build it in Blender.

A new **area** also needs its own colours: a `palette.json` with the first hour painted by hand and a few words for each of the others.

## A new move

1. **Pose it.** Add a clip to `art/blender/clips_hero.py`: a few key poses, and how long each is held. `REBUILD=1 bash art/render.sh hero <clip>`, then `python3 art/ink/pack.py hero`. The move plays at once, with the rough figure. **Get the timing right now.** Nothing after this step changes it.
2. **Lay it out.** Name the clip in a sheet in `art/redraw/hero.json`, then `python3 art/redraw/layout.py hero <sheet>`: ten poses on one large picture.
3. **Draw it.** Over that layout, by hand, by an illustrator, or by an image model. Ours were made with an image model on Higgsfield, at 4K. It gets two pictures: the layout, and the character's model sheet. `python3 art/redraw/prompt.py hero <sheet>` writes the words for it. A sheet cost 3.25 credits.
4. **Put it back.** `python3 art/redraw/fit.py hero <sheet> finished.png` cuts the drawings out, lines them up with the poses and cleans the colours. Then `pack.py` again.
5. **Fix what bothers you** in Krita, drawing by drawing: `python3 art/krita/krita_step.py open hero <clip>`, paint, save, then the same with `send`.

A move that is nearly one she has needs no new sheet. On her knees under a low edge she is the slide once more, bent lower: `python3 art/weapons/low.py` cuts the finished bodies along their own lines and lays them on the new pose, for all nine sets. The same goes for the red SMG while she hangs in the air on her own fire: `python3 art/weapons/hang.py` turns her arm downwards on the finished bodies, in three steps, and `arm.py` lays the gun in.

A new enemy is the same, plus one model sheet and a small file of behaviour in `game/src`. Expect five or six sheets for walking, two attacks and getting hurt.

It also needs its pieces. `art/chunks/<name>.json` says which drawing each piece is cut out of and where it was severed, `python3 art/ink/chunks.py <name> --look pieces.png` cuts them, paints the cut faces and shows them all on one sheet. Flesh bleeds, metal loses oil.

An enemy of a single district also stands in `FOES` in `game/src/art.gd`. Then its drawings are fetched only when a room on the way needs them, and `web/build.sh` leaves them out of pages where it cannot appear. Until they exist, it is a plain box.

What enemies share, so that no file has to do it again:

- **Whose turn it is.** Only one of them strikes at a time, and she can always roll again before the next blow. `may_strike` and `takes_turn` in `game/src/main.gd`; `wind` in `game/src/walker.gd` asks by itself. Whoever walks up to her stops behind the one who stands there already (`crowded` in the same file), and only whose turn it is goes past him.
- **A blow that travels with the body:** `carried` in `game/src/walker.gd`, and `clear_run`, which says beforehand how far it will get.
- **Marks on the floor:** `game/src/marks.gd`. A dark shadow means something falls here, a red strip means something runs along here.

## A new weapon

Her body is drawn without the weapon: she closes her fists on a short plain rod. The weapon comes in afterwards, always from the same picture. So it is exactly the same in every drawing, and it can be changed, turned or made longer without drawing her again.

1. **Design it.** Show her with it, and what the hits look like, before anything is animated. The eight we have began in [docs/concepts/weapons](concepts/weapons/README.md).
2. **Make its picture.** Add an entry to `art/weapons/plates.json`, then `python3 art/weapons/plates.py whip`. Plain long shapes are redrawn exactly in `traced.py` and `guns.py`; everything else is cut out of the approved drawing.
3. **Pose it.** `art/blender/hero_whip.py` puts it into her hands, `art/blender/clips_hero_whip.py` holds the moves. Whatever isn't in there she does like with the katana. Render with `REBUILD=1 bash art/render.sh hero_whip`.
4. **Make it fight.** One file in `game/src/arms`: when each hit lands, how far it reaches, how far it carries her, what flies. Everything special goes in there too. Add its name to `SWORDS` or `GUNS` in `arm.gd`, and to `Edge.WEARS` which of the three lights it gets when it is made stronger ([gold.md](gold.md)). `godot --path game -- --bot=arms --sword=whip` plays every move, with the rough figure at first. **Get it right now.**
5. **Draw her.** The same as steps 2 to 4 of a new move, with `art/redraw/hero_whip.json`. A weapon took four to six sheets, 13 to 20 credits.
6. **Lay the weapon in.** `python3 art/weapons/arm.py hero_whip`, then `python3 art/ink/pack.py hero_whip`. `python3 art/weapons/loose.py` makes its picture for the card and for her back.
7. **Test it.** Add what it should do to `game/tests/arms.gd`.

## What comes next

What is built, agreed and still missing stands in the [design document](gdd.md#what-is-still-missing). Each step ends with something one can play, on a page of its own first.

## What the pipeline cannot do for you

- **Faces, hands and bosses.** Look at every drawing at full size. The ones people stare at deserve a person with a pen.
- **Taste.** The rules in [look.md](look.md) keep things consistent. They do not make them interesting.
- **Knowing whether it is fun.** A test can say that the jump is 2.33 cells high. Only players can say that it feels good.

If the game goes on sale: Steam asks you to declare pictures made with AI.
