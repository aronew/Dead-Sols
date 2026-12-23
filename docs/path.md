# The path

**In one line:** build places in Blender and let the game ink them live, pose characters in Blender and draw over the poses, and put all the care into timing in Godot.

Films like Akira look the way they do because every frame is a decision: one line, flat colour, a hard shadow, and drawings held exactly as long as they need. Dead Cells plays the way it does because of tight timing, forgiving input and blows you can feel. Neither needs a fancy engine. Both need a pipeline that makes changing your mind cheap.

## How each thing is made

| | Made in | Then |
|---|---|---|
| Places | Blender: plain models with flat colours | The game draws them live as inked 3D: exact shadows, one thin line, four hours of the day |
| Hero and enemies | Blender: a rough figure on a skeleton, posed for every drawing | Each pose is drawn over once, cleaned up by a script, and played as a 2D drawing |
| Swings, hits, water, dust | Drawn by code in Godot, in the same flat style | |
| Feel | Godot, in steps of 1/60 second | Checked by a test after every change |

Three things make it hold together:

- **3D gives consistency.** A turned head, a sword's reach, the depth of a street: all exact, in every drawing and from every camera position.
- **Drawing gives life.** Rough 3D figures look stiff. The finished drawings do not, but they stand exactly where the 3D pose stands, so nothing about the timing or the reach changes.
- **Code gives the snap.** Freezing for a few steps on a hit, a camera that jumps in, time that slows: none of this needs a drawing.

## A new place

1. Model it in Blender. Boxes and pipes go a long way: detail belongs in things, not in textures.
2. Give every material a flat colour. `bash art/place.sh <name>` cuts the shadows, finds the lines and brings it into the game.
3. Write the floors and walls as a small grid in `game/rooms`.
4. Describe the other hours in a few words each in its `palette.json`.

`art/blender/station.py` shows how the station was built. `art/source/station.blend` is the file to open and change.

## A new move

1. **Pose it.** Add a clip to `art/blender/clips_hero.py`: a few key poses, and how long each is held. `REBUILD=1 bash art/render.sh hero <clip>`, then `python3 art/ink/pack.py hero`. The move plays at once, with the rough figure. **Get the timing right now.** Nothing after this step changes it.
2. **Lay it out.** Name the clip in a sheet in `art/redraw/hero.json`, then `python3 art/redraw/layout.py hero <sheet>`: ten poses on one large picture.
3. **Draw it.** Over that layout, by hand, by an illustrator, or by an image model. Ours were made with an image model on Higgsfield, at 4K. It gets two pictures: the layout, and the character's model sheet. `python3 art/redraw/prompt.py hero <sheet>` writes the words for it. A sheet cost 3.25 credits.
4. **Put it back.** `python3 art/redraw/fit.py hero <sheet> finished.png` cuts the drawings out, lines them up with the poses and cleans the colours. Then `pack.py` again.
5. **Fix what bothers you** in Krita, drawing by drawing: `python3 art/krita/krita_step.py open hero <clip>`, paint, save, then the same with `send`.

A new enemy is the same, plus one model sheet and a small file of behaviour in `game/src`. Expect five or six sheets for walking, two attacks, getting hurt and falling.

## Build order

Each step ends with something you can play. Do not start the next one until the "done when" is true.

1. **One place that feels right.** *This is where we are.* Done when you play it for fun and do not want to change the movement.
2. **An area.** Ten to twenty rooms made from the parts of the station, joined into a new map every run by a seeded generator. Done when three runs in a row feel different.
3. **More to fight with.** Three or four weapons, each with its own rhythm. Done when you have a favourite.
4. **A boss.** One big fight, with more drawings than anything else in the game. Done when you lose and go straight back in.
5. **The run.** Choices between rooms, things you keep after death, a reason to go again.
6. **The next area**, in a different picture: the town in the sky, the red bridge, the laboratory. Only now, when the tools have been proven on the first.

## What the pipeline cannot do for you

- **Faces, hands and bosses.** Look at every drawing at full size. The ones people stare at deserve a person with a pen.
- **Taste.** The rules in [look.md](look.md) keep things consistent. They do not make them interesting.
- **Knowing whether it is fun.** A test can say that the jump is 2.33 cells high. Only players can say that it feels good.

If the game goes on sale: Steam asks you to declare pictures made with AI.
