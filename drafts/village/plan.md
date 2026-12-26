# village_01, the final plan: the river remembers

This is the plan the builder works from. It replaces `SW/villagea/plan.md`, `SW/villageb/plan.md` and the first version (`plan_v1.md`).
Numbers: x from the left, z heights over the boardwalk, y depth into the picture, all in cells. Grid row = 26 - height. 96 wide, 37 rows. In the turned room x' = 96 - x. **The water stands at z -1.8**; the mirror of a thing at z stands at -3.6 - z.
**What it looks like:** `SW/out/village/story.png`, 12 pictures in the order of the way and the whole place with the way (one by one in `SW/out/village/story/01.png` to `13.png`). The other way round has a sheet of its own, `SW/out/village/story_turned.png` (`14` to `16`, map `17`).
Files here: `plan.py` (makes the ground), `make_area.py` (makes the colours), `sim.js`, `sim_trace.js` (leaps), `checks_skips.txt`, `story/` (the painter). **`story/place.py` holds the whole scene as numbers**, one function for each part; where this text is short, read it there. `SW/out/village/map.png` is the ground with the way.
**Camera, measured in the game:** 16 cells before y 0, eye 3.38 over her feet, her feet at 76 % of the height, the picture 23.1 x 13. She sees 9.9 cells up and only 3.1 down. A thing at depth y is drawn 16/(16+y) as large. Pictures 9, 15 and 16 of the sheets are drawn wider than the game shows, so that a whole leap or climb is seen; all others have the game's size, 2, 10 and 11 with another cut.

## 1. The idea
The village is dark and empty, as if everybody had left a minute ago. The black water still shows the evening before: lit windows, people with lanterns, a tower of light that does not stand there any more.
Nobody says so. One sees it first at the boat in the opening picture: above the water it is empty, in the water its man stands at his pole. Then under the houses. Then from the edge of a broken floor, 19 cells over the river: far out lies an island with a bare stone base, and in the water under it hangs a slender pale tower, lit on all its seven storeys. She leaps down towards it, and walks over stepping stones through the middle of the river. Above the water she is alone. In the water she walks among people.
What it was (nobody tells it, but everything fits it): the evening of the lantern walk. Everybody went over the stones to the tower.
What one tells a friend: "The tower is only in the water. And at the end the man in the boat lifts his hat to you, but only in the water."

**Where the forms come from** (the stilt houses of an old river town): the backs of the houses stand on a bank wall of stone, their fronts hang over the river on many thin, tall, crooked fir trunks of unequal length; the houses stand wall to wall in unbroken rows with roofs at jumping heights; a double row of square stepping stones lies across the river; washers kneel at the edge; covered boats; indigo cloth; a gate tower of red sandstone. No house, name or sign is taken over from the real town.

## 2. The opening: the night reference, thing by thing
The camera stands still until she is at x 9.6 and shows x 0 to 23.1. She starts at x 4.9, standing, her sash in the wind. Picture 1 of the sheet is painted with these numbers; its mean brightness is 60, the reference's 61 (0 to 255). **Keep it that dark.**

| thing | x | z | depth y | note |
|---|---|---|---|---|
| **Boardwalk**, thick planks | -5.5 to 13.75 and 15.1 to 18.7 | top 0, front 0.34 high | -1.3 to 0.68 | her feet stand in the middle of the planks, not on the front edge; no pale line at the back |
| the lower plank between them | 13.6 to 15.2 | -0.14 | -1.1 to 0.68 | only drawn lower, she runs over it |
| front posts with moss at the water | -3.2, -0.9, 1.75, 4.8, 9.05, 12.3, 13.35, 15.65, 18.15 | -1.8 to -0.3 | -1.05 | 0.6 wide, slanted braces |
| back posts, dark stone wall under the walk | -3.4 to 17.9; wall to x 9.3 | -1.8 to -0.6 | 0.6; 0.7 | nearly black |
| **Left house**: stone wall | -1.3 to 1.2 | -0.2 to 5.7 | 1.8 | grey blocks, moss in the joints |
| ivy: big, small, at the foot | -1.2 to 0.2 / 1.1 to 2.0 | 3.1 to 5.1 / -0.2 to 2.1 | 1.7 | leaves one by one, three tones |
| plank wall with the door; the door | 0.9 to 4.6; 1.4 to 3.0 | -0.3 to 6.0; 0 to 4.4 | 2.4 | the door of the room (left) |
| big post, long slanted brace, brace right | 4.7 to 5.2; 1.7 to 3.6; 5.1 to 6.3 | to 6.1; 4.5 to 6.6; 4.4 to 6.0 | 1.9; 1.0; 2.2 | |
| upper floor, hangs out over the walk | -0.3 to 5.3 | beam 6.5 to 7.1, railing to 9.2, corner post to 10.1 | 0.5 | side railing runs back to y 6.4 |
| roof corner, turned up | 6.5 to 9.6 | 9.1 to 10.5 | 1.5 | pale round tiles, dark underside with rafters |
| **lantern 1** | 7.4 to 8.2 | 7.4 to 9.1 | 1.3 | dull red, 0.42 lit, tassel |
| **the boat**, empty | -0.6 to 6.3 | -1.8 to 1.0 | 26 | 6.9 long, roof on posts, cabin of planks. Its man: chapter 5 |
| arched bridge | 1 to 13.6 | 0.35 to 1.9, piers at x 4.6 and 9.6 | 38 | 60 % in the mist |
| houses in the mist, left bank | -9.5 to 6 | 0.6 to 11 | 37 to 47 | five, on poles, 57 to 76 % mist; two dull red lanterns |
| houses in the mist, right bank | 6 to 32 | 0.8 to 10 | 34 to 57 | six, 54 to 84 % mist; one lantern |
| near wooded hill | -24 to 94 | top 34.5 at x 46 | 64 | crowns along its edge, some catch the moon on their upper rim; three further hills at y 60, 74, 90 |
| **House A** | corner 13.55, turned -35 degrees, 4.3 wide | floor 4.15, eaves 7.55, ridge 10.5 | 12.8 | bamboo blind, one dark window, railing, crooked poles; **lantern 2** at its left corner, 1.3 high |
| **House B** | corner 19.6, turned -41, 4.2 wide | floor 3.1, eaves 9.9, ridge 12.9 | 12.9 | cracked white plaster from 6.5 up, small roof at 5.9 to 6.85, glazed gallery below |
| **the one lit window** | in house B, u 3.25 to 3.7 | 4.7 to 5.6 | 12.5 | 2 x 2 panes. The ONLY lit window of the village over the water |
| **House C** | corner 24.0, turned -38, 6.6 wide | floor 4.15, eaves 8.7, ridge 12.0 | 11.2 | long window, railing; maize under the eaves; **lantern 3**, 1.6 high |
| poles behind them, dark | 14.4 to 23.4 | -1.8 to 4 | 17 | the river shines through between them |
| **four worn stone steps** | 18, 19, 20, 21 | 0.5, 1, 1.5, 2 | -1.45 to 3.2 | one ramp for her feet, drawn as steps |
| bank wall under and behind them | 18.9 to 24.6; 21.6 to 27 | -1.8 to 0; to 3.9 | -1.46; 5.2 | moss, three small bushes |
| mist | all | -2.6 to 4.6; a high thin one to 15 | 29, 36, 36.5; 58 | it lies ON the river behind the boat, none before the near water |
| sky | | | | dark blue, long flat clouds. No moon in this picture: it stands at x 95 |

What is not in the reference picture and may not get in: the white wall begins at x 24.55, the cloths at x 25.4. From x 9.6 on the camera moves and both come in from the right.

**Roofs, everywhere the same:** one kind of dark blue-grey tile, laid in rows that run with the slope, one row overlapping the next, pale round ends at the eaves, a pale ridge with turned-up ends. Seen from below every roof shows a dark underside with rafters, never tiles and never a black hole.

## 3. The way and every stretch as a picture
About 150 cells of running. The test player that fights nobody needs 25 s, in the turned room 16 s, there with fights 22 s.
The moon: **x 95, y 84, z 30.5, radius 6.0**, pale, faint marks, a soft ring. It stands so far away that it hangs on the right in every picture from the gallery on, always over the end of the way, low enough that the road's picture holds it twice: over the hill and in the water.

**A. The boardwalk, x 0 to 18, height 0. Outside. No enemy.** Chapter 2. *Look at:* the red lantern, then the boat, and what stands under it. *Light:* blue night, three dull lanterns, one window.

**A2. Steps, bank, lane, washing stones, x 18 to 41, height 0, 2, -1, -2. Outside, then below.** Over the bank the white fire wall of the next house stands on an arch (round, middle x 27.5, radius 2.25; its underside for her is z 6). The paved boat lane goes down through it to the water.
- *Near:* paved slabs, side of the lane of rough stone, moss below. The stage of planks (x 30-34) with an upturned, freshly tarred boat on trestles (x 30.55-34.45, top z 1). Then the **washing stones** (x 34-41): a close double row of square stones, worn round, tops a finger over the water, like those of the road; each step makes rings.
- *Middle:* the undercroft. At its back a **bank wall of old dark stone** (x 26 to 38.4, y 8.4, up to z 6, stepping down to x 40.7): the houses' backs stand on it. In front of it only **thin crooked fir trunks**: eight at y 2.1 (x 30.7, 31.9, 34, 35.6, 37.6, 38.6, 40.4, 45.75; 0.24 to 0.30 thick, each with a bend, unequal footings of 0 to 0.55, three mended with rope), five darker ones at y 4.8. Dark floor boards with joists over her at z 6. Nothing stands in front of her. *Far:* right of the bank wall the river, the wheel, the houses in the mist.
- *Look at:* the underside of the floor. Light moves on it, golden, in nets, although nothing up here burns: **it comes from the water**, where the lamps of that evening hang under the same beams (x 32.4, 35.4, 38.6, 41.8) and two women in indigo head cloths rinse patterned blue cloth.
- *Light:* warm from below, blue from the river side. **The first fight stands in shallow water**: a blow on the washing stones throws a sheet of drops, and the water shows the same fight upside down. Spots x 32.4 on the boat, x 35.6 in the water, a drone.

**A3. Mill landing, x 41 to 50, height -1. FIRST TURN.** The way ends at the stone foot of the mill with a **barred water gate** (x 50.6-52.9, arch to z 2.7): five upright, three level bars.
- **The gate is dim.** Behind the bars it is dark, only on the water inside lies a low golden glow (additive, as `village_below`). In the mirror the vault is full of light. One cannot get in, and nothing may invite one to try.
- **The light lies on the hoist:** warm on its platform, its ropes and the post beside it. A white arrow, painted on a board of its own (x 44.4-45.5, z 0.75-2.95, y 1.28), points up. The board stands clear of the platform, so she never hides it.
- *Hoist:* a platform of planks x 46 to 50 that hangs from **four ropes in one ring** 4.3 over it, one rope from there to the drum (x 48, z 11, on a beam between two posts x 46.15 and 49.75). **No bar at the height of her head.** It takes her up 8 cells.
- *Middle:* **the water wheel, whole**: middle x 43.1, z 2.5, y 7.2, radius 4.7, two rims, **ten thin spokes**, 24 buckets, drips, the moon on its upper rim. Blue-grey, one third in the mist, thinner than everything before it. It turns slowly, one turn in 40 s, and a rope runs from its axle to the drum: the river lifts her.

**B. Gallery and house of the masks, x 46 to 30, height 7, to the left. Under a roof, open to the river.**
- *Near:* a deck of planks on a thick beam (z 6 to 7), no railing before her. *Middle:* behind the gallery a railing. Then an open workshop (x 30-39, back wall y 3.5): two shelves with **twelve places, eleven masks and one empty nail** with a pale spot (lower row, fourth). The eleven are all different: long, round, square, heart, gourd and drop faces; real holes for eyes; grin, tusks, horns, antlers, beards; brown, dark red, green, blue, grey, bone. The twelfth lies on the bench, small and half finished: a long pale face with a crack. It is the one that is missing. A knife, shavings.
- *Look at:* the empty nail. *Light:* two lanterns at x 39.2 and 45.4, z 11.7, the masks catch it. Two fights (x 41.5, 35.4), calm dark planks behind both.

**B2. The white wall, x 30 to 24, height 9, 11, 14. SECOND TURN. Outside. No enemy.** The stepped, tiled top of the fire wall goes up like three big stairs to the left; its end is a turned-up horn at 15. Behind it hang five **strips of indigo cloth** from a frame of bamboo (x 25.6 to 33.3, y 2.6, from z 20.7 down to 9.4, 8.6, 8 and, before the ridge, twice to 12.4), white pattern of waves and small hats.
- *Look at:* **the shadow behind the cloths**: a man with a wide hat and a pole on his shoulder walks past from right to left, slowly, once, when she steps on the second step (x 28). There is nobody there. He makes no sound.
- From the top a jump back to the right, 4 across, 2 up, onto the ridge at 16. The cloth poles frame it.
- *Light:* the moon comes over the roof for the first time.

**C. The roofs, x 30 to 50, height 16 to 13. Outside.** Ridge, a long slope of tiles down, the flat gallery roof. Hood of the smoke hole with boards on it (x 42-45, z 15).
- *Middle:* nothing. *Far:* the whole valley: hill behind hill, the unbroken rows of the far bank (chapter 5), the moon. *Look at:* **a fight before the moon**, and the dark open house on the right.
- Archer on the hood (x 43.5), riot on the roof (x 45.6), one more on the slope's foot, two drones. Seven pigeons on the ridge.

**C2. The supper room, x 50 to 59, height 17. Inside. No enemy, quiet.** Two steps of the mill's white wall lead up to it (15, 17).
- *Middle:* back wall y 4.4, big lattice window with moonlight on the floor, a shelf with five jars, a sheet of paper with a hat painted on it. A table laid for five (x 51-56.4, y 1.5 to 3), stools, five bowls. **One bowl still steams.**
- Over it the roof (x 49.3 to 56.7, ridge z 24.9, eaves 22.1), its **right side torn off**: the tile rows end unevenly, four bare rafters and a broken ridge pole stand out to x 59.7, one tile hangs. The left end has its gable.
- *Look at:* the steam. Then: behind the table there is no wall any more. The floor boards end in the air at x 59, one hangs down. Six pigeons sit on the last boards (x 57.4) and fly out over the river when she comes: they show the leap.
- At x 56 the game's view goes 6 further down (`peek`): the bare island in the mist and, under it in the water, the foot of the tower.

**D1. THE LEAP, x 59, from 17 to -2.** 19 cells, 1.3 s. Past the open storeys of the fallen half (paper on the walls, windows, a robe on its peg, a cupboard), over its roof that lies in the river. The tower comes up out of the lower edge of the picture storey by storey while she falls. **One sees where she will land**: the pale stones lie right across the picture.
- Stepping off she lands on the fallen roof (x 59.7) and runs down it. Running x 72.1, one jump 74.9 (this is the line in picture 9), two jumps 77.7 to 80.5: all of it stones.

**D2. The drowned road, x 67 to 86, height -2. Outside. No enemy, quiet.** **A close double row of square stepping stones** (x 65.4 to 87, about 1.28 wide each; front row y -0.60 to 0.62, back row y -2.35 to -1.05 in the painter's own frame, see `stones()`), tops 0.08 over the water, dark joints, some moss. For her feet the floor is level all the way. One grey marker stone where the row begins (x 67.3, y 2.5). Rings at every step.
- **The camera sinks here** (`peek` 1.6 rows on x 66 to 87): her feet stand higher in the picture and the lower half is all water. This is the one huge picture of the place, number 10, as wide as the sheet: hills, moon, dark houses and the empty island above; the lit rows, the tower, the moon and the people below.
- *Middle:* nothing. *Far:* the island (x 77, y 47) with its stone base, five steps, four foot stones of pillars that are gone. Nobody on it.
- *Look at:* the water. The tower hangs free in the middle. **People with lanterns stand and walk in the water left of it, on the back row right beside her, none before it; the boatman stands alone on the right.**

**D3. The boat, the ramp, the red gate, x 80 to 96, height -2 to 0. No enemy.** The covered boat of the first picture lies beside the stones (x 82.3-88.5, y 4.6). Empty. In the water its man lifts his straw hat to her.
- Ramp x 86-90. **The gate tower of red sandstone, x 91 to 98: a high, round, open arch** (middle x 93.3, half width 1.95, springing at z 2.45, top z 4.5), wedge stones around it, a plain tablet with a carved lantern over it, a wooden gallery with a roof on top. No door leaf, no bars: that is the difference to the water gate.
- **Behind the arch a warm lane goes on**: five steps up between two wooden houses, a lit door, a lit window, three lamps (x 96.6 to 108, y 6 to 11.5). Two lanterns outside (x 90.15 and 97; z 5; 1.35 and 1.45 high): **the first that really burn, 1.0**. Their light lies on the stone and on her.
- *Look at:* the light.

## 4. Everything she can stand on, and what real thing it is
| x | height | what | held by |
|---|---|---|---|
| 0-18 | 0 | boardwalk of planks | posts in the river |
| 18-24 | 0 to 2 | worn stone steps, bank | the bank |
| 24-30 | 2 to -1 | paved boat lane | the bank |
| 30-34 | -1 | plank stage | short posts |
| 31-34 boards | 1 | upturned boat | two trestles |
| 34-41 | -2 | washing stones, tops just over the water | river bed |
| 41-50 | -1 | landing of the mill, planks, at x 46-50 stone | posts, mill foot |
| 46-50 | -1 to 7 | sack hoist | one rope to the drum z 11, four ropes from a ring |
| 30-46, 1 thick | 7 | gallery and floor of the mask house, y -1.3 to 3.6 | thick beam on eight crooked poles; at the back the stone bank |
| 28-30, 26-28, 24-26 | 9, 11, 14 | tiled top of the white fire wall, y -1.0 to 1.2 | the wall; it stands on the arch over the lane: its middle x 27.5, radius 2.25, foot from x 24.55; stone brackets carry the part that sticks out |
| 24-25 | 15 | the turned-up end of its top | the wall |
| 30-33 | 16 | ridge of the mask house | the house |
| 33-39 | 16 to 13 | its long tiled roof | rafters, posts x 30.2 and 39.2 |
| 39-50 | 13 | roof of the gallery | posts x 39.2, 42.6 and the hoist's post x 46.15 |
| 42-45 boards | 15 | small roof of the smoke hood | its four posts |
| 48-50 | 15 | stepped top of the mill's white wall | the mill |
| 50-59 | 17 | floor of the supper room; from 54 on boards | the mill, floor beams that stick out |
| 53-57 | 5 to 3 | **lowest floor of the fallen half, sunk at its outer end** | stone foot x 53-57 |
| 55-59 boards | 8 | **first open floor; the hole is at the wall, x 53-55** | post x 58.5 with a brace |
| 53-57 boards | 14 to 12 | **second open floor, sagging outwards; the hole is at its outer end, x 57-59** | mill wall, the same post |
| 57-67 | 3 to -2 | the fallen roof, slid into the river | the foot, broken rafters |
| 67-86 | -2 | stepping stones across the river | river bed |
| 86-96 | -2 to 0 | stone ramp, paving of the gate | ground |

Solid and not to stand on: mill wall x 50-53 from the bottom to 16; roof of the supper room x 50-57, z 22-24; gate tower x 92-96 from 5 up. Nothing else gets a pale edge: not the marker stone, the bench, the table, the boat 2, the railings.

## 5. What only the water shows, and how it is built
**How the game draws water:** `S.pool(x0, x1, height, deep)` in `art/blender/place_kit.py` marks open water. `art/ink/place.py` (loop at line 398) puts a second copy of all large surfaces above it into a mesh called `pool`; `game/src/place.gd` (line 237) shows that mesh only on the layer `DEEP`. A second camera in `game/src/scenery.gd`, as far under the water as the first is over it, sees only `DEEP`; `water.gdshader` lays its picture on the surface, torn into strokes. Characters come from the sheet `stage`, upside down.
So the mirror already has its own copy of the world. **Nothing has to be drawn upside down.** A thing that is only in the water stands upright at its true place, and only the second camera sees it.

**The small change (about ten lines, by the lead, not by the builder):**
1. `place_kit.py`: `S.part(..., only="")`, `S.figure(..., only="")`, `S.hologram(..., only="")`; values `"water"` and `"air"`; kept as a property of the object, as `when` is. `place_export.py` line 81: hand it on.
2. `art/ink/place.py`, loop at 398: `only="air"`: not into `deep`. `only="water"`: into `deep` whatever its size, into no other mesh, no shadow (`cast=0`), and its edge is no shore. **People and tower need their dark outline in the mirror too**: without it they fall apart into patches (this was the main fault of the first sheet). If lines cannot go into `deep`, give these parts a dark rim of their own as a flat tone, 0.05 wide.
3. `game/src/figure.gd`, `_init`: `layers = DEEP` for `"water"`, `SEEN` for `"air"`, both as today.
If the lead does not want that: a figure with its height turned round (z' = -3.6 - z) under the water, drawn over the surface. Worse: no strokes, no hiding behind posts, wrong when the camera rises.

**A dark window that is lit in the water** = two panes in the same place, a dark one `only="air"`, a lit one `only="water"`.

| only in the water | where | how large | drawn as |
|---|---|---|---|
| **Man of the boat**, pose 1: stands at the left end, looks out | x 0.3, y 25.35, z -1.62 | 1.92 high, hat 1.15 wide | figure `boatman`: indigo coat, red sash, short grey beard, wide straw hat, whole outline. Pole x -0.5, z to 1.7. Lamp x 1.75. **Nothing before him, no person or post near, the water under his hat clear** |
| **Man of the boat**, pose 2: lifts the hat | x 83.1, y 4.45, z -1.1, turned to her | 2.15 high | figure `boatman_hat`, 5 pictures: starts when she passes x 78, stays with the hat up until she is gone. Pole x 84, lamp x 84.6 |
| two washers | x 33.0 and 42.2; y -1.35; z -1 | 1.6 high, kneeling at the edge | figure `washer`: indigo head cloth, brown-grey coat, blue cloth with a white pattern, a small lamp beside her, 4 pictures. **No red** |
| lamps under the floor | x 32.4, 35.4, 38.6, 41.8, y 3.4, z 5.6 | 1.15 | four lanterns; their light on the underside of the floor is drawn in the air as well (`village_below`, `_below_b`, additive) |
| people at the landing | x 31.0 (lamp in hand), 44.2 (lamp on a stick), 45.4 (child); y -1.2; z -1 | 1.7, child 1.2 | the same figures as on the road |
| water gate: vault full of light | x 50.6-52.75, y -0.86 | to z 2.4 | two lit planes |
| **all windows of the far bank** | left x 27 to 69 (y 53.5, a second, higher row at y 58.5), right x 91 to 150 (y 50.5 and 56) | | **unbroken rows, house at house, 4 to 7.6 wide, floors 1.4 to 3.3 over the water on many thin poles, roofs at jumping heights with turned-up ends, one in three white.** 48 to 64 % mist. Dark in the air; in the water every window lit and one or two red lamps each |
| **the tower** | x 77, y 46, z 1 to 20.8, tip to about 23 | half width 3.0 below, each storey 7.8 % narrower | part `tower`: **seven slim storeys**, pale plaster in three planes (`#f1dcae`, sides darker), one arched door of light and two small arched windows each, thin dark roofs with pale turned-up edges, a lamp at each corner, a thin golden tip. Rows `village_then_*` |
| people with lanterns | x 62.6, 64.6, 65.5 (child), 68, 69.2, 71.4 (hat), 72.5 (child), 74.6; y -0.3 to 0.3; z -1.72 | 1.66 to 1.78, children 1.12 to 1.18 | figures `walker_stick`, `walker_hand`, `walker_child` with 8 pictures of a slow walk, three coats. They walk 0.4 cells a second to the right, fade out at x 75 and in again at x 62: **the tower stays free** |

**Calmer water here.** With the game's strokes as they are, people and tower are torn too much. In the pictures: sideways shift 0.10 (near) to 0.20 (far) of the wave, smooth, with only 1 stroke in 28 that breaks out; upward shift 0.004; lights are pulled down by at most 0.30; deep colour `#0b1e2b`, darker near the eye. Proposal: a number `calm` in the head of the place (1 = as today) that `sway()`, the pull and the breaking out are multiplied with; here about 0.3. The exact lines stand in `story/ink.py`, `water` part.
**Weather 0 in this room.** Rain rings break the mirror. Puddles from the last rain on walk, bank and roofs are welcome.

## 6. People, birds, water, the hoist
- Living: nobody. Above the water no person at all, only the shadow on the cloths.
- **The shadow:** figure `shadow_walker` (one flat tone, `village_shade`), 3.1 high, feet at z 11, y 2.45 just before the cloths, only where cloth is; goes from x 30.2 to 25.8 in 7 s, once, when she first passes x 28.5 on the wall. In the turned room the other way, when she stands on the ridge.
- Birds: x 13 walk 4; 23 bank 3; 38 stones 4; 44 landing 3; 31.5 mask house 4; 27 wall 3; 32 ridge 7; 40 roof 5; **57.4 supper 6**; 76 road 7; 61 fallen roof 5; 87 ramp 3.
- Water: open from x -90 to 210 at -1.8. Rings at her feet on x 34-41 and 67-86. Drips from the wheel (`S.spout` two, small).
- The wheel turns, `turn` about x 43.1, z 2.5. The drum turns only while the hoist moves, the right way for up and for down.
- Sound, if there is any: water, wood that creaks, the wheel. Nothing sudden.

## 7. Signs and arrows
Few, painted, all by people who worked here. No writing one has to read, no real name.
| where | normal room | turned room |
|---|---|---|
| post at the steps, x 17.6 (not on the sheet) | small painted hat, points right | points to the door |
| board beside the hoist, x 44.4-45.5, z 0.75-2.95 | white arrow up | the same: there the hoist is only a side way |
| mask house, left post x 30.3 (not on the sheet) | three small white triangles, going up to the left | none |
| supper room | nothing: birds, moon and hanging board say it | the boards over the hole stay whole, lamp 4 hangs under them |
| open storeys, lamps at (x 55.4, z 7.35), (53.95, 11.6), (58.05, 15.3), (55.6, 16.5), y 0.9 | hang there, out (0.1) | **lit 1.0: one in every hole she has to find** (two parts, `when=1` and `when=2`) |
| rope from the horn (24.05, z 15) down to a pole at the boardwalk (12.7, z 2.1), y 1.5 | nothing | **ten lanterns, lit**, `when=2`. Her long fall goes just over it |
| gate, tablet over the arch | carved lantern | same |

## 8. The turned room
Second sheet, pictures 14 to 16 and its own map.
| | x' | x | height | what |
|---|---|---|---|---|
| 1 | 0-10 | 96-86 | 0 to -2 | out of the red gate. **The whole tower stands in the water before her, in her first picture**, and in the air there is nothing. She starts with the riddle. The camera sinks here too |
| 2 | 10-29 | 86-67 | -2 | the stones. People in the water behind the tower. The big boat is not there (`when=1`). No enemy |
| 3 | 29-39 | 67-57 | -2 to 3 | up the fallen roof, without a step onto the sunk floor |
| 4 | 39-43 | 57-53 | 5, 8, 12 to 14, 17 | **zigzag, three hops**: up the sunk floor to the wall, through the hole at the wall onto 8; outwards, through the hole at the outer end onto the sagging floor; up it, back towards the wall, through the boards into the supper room. In every hole hangs a lit lamp |
| 5 | 37-46 | 59-50 | 17 | supper room, from the other side: first the hole in the wall, then the table |
| 6 | 46-66 | 50-30 | 15, 13, up to 16 | roofs, against the slope. The fights are here |
| 7 | 66-72 | 30-24 | 14, 15 | one jump down onto the top of the white wall; its horn is the springboard. View goes 6 further down there |
| 8 | 72 to 83 | 24 to 13 | 15 to 0 | **the second leap**, 1.1 s, along the ten lanterns into the reference picture. Stepping off x 23.4 (bank), running 13.3, one jump 11.2 |
| 9 | 83-96 | 13-0 | 0 | boardwalk, the boat, the man in the water, the door |

Mask house, gallery, hoist, washing stones: a side way. Down from the roofs over the wall's steps, or from the bank through the arch.
`peek` in the room file is not turned round by the game (main.gd, near line 733), so the file holds the entries for the turned room in its own columns: x 70-72.5 (horn, 6) and x 9-30 (road, 1.6).

## 9. Enemies
11 spots, chosen by the game as always: boat 32.4 (z 1) archer or wire; stones 35.6 tech or riot; drone 38.5 (z 3); landing 42.4 press, riot or tech; gallery 41.5 riot or tech; mask house 35.4 press, tech or riot; drone 38 (z 20); roof 41 tech or riot; hood 43.5 archer or wire; roof 45.6 press or riot; drone 46 (z 18).
None: first picture, bank, white wall, supper room, whole second half from x 50 on, both ways round. That half belongs to the water.

## 10. Colours
`art/areas/village.json`, hours "Still night" (the one that counts, 21.0 to 1.0, weather 0) and "Misty day". Measured in the two reference pictures. Tried on the canal: `pics/canal2.png`.
Own rows: `village_moss`, `_wet`, `_indigo`, `_indigo_mark`, `_sandstone`, `_red`, `_straw`, `_maize`, `_moon`, `_moon_mark`, `_moonlight`; `village_mist_a` to `_f`; `village_shade`; `village_below`, `_below_b`; and `village_then_*` (lit, hot, wall, wall_b, roof, roof_b, red, wood, coat, coat_b, dark, skin, hat) for everything that only the water shows.
**The file still has the lighter values of the first sheet.** The painter's colours are now darker; take these from `story/place.py` when the area is built: hills far to near `#37526c`, `#2b4559`, `#1b3343`, `#223e50`; mist on the river `#5a7691`, `#6885a0`, before the bridge `#56728e`, `#5f7c98`; deep water `#0b1e2b`; wheel `#3d4452`, `#5a6474`; tower wall `#f1dcae`, `#cfae80`; sandstone `#94493b`, ring `#b9705a`.
Brightness to aim at (mean, 0 to 255, reference picture 61): opening 60, under the houses 64 to 67, rooms and roofs 69 to 71, road 73, gate 85.
Rule: **over the water everything is blue, grey and dark brown, lanterns 0.42 lit. What is golden is in the water.** The only exceptions: one window in the first picture, the low glow behind the water gate and on the hoist, the two lanterns and the lane at the red gate; in the turned room the lamps that show the way.

## 11. For the builder
Order: 1 river, hills, moon, far rows, mist, first picture; lay it beside the reference's. 2 `only="water"` with the first boat: if this does not work, stop and tell the lead. 3 lane, wall, undercroft with bank wall and poles. 4 wheel and hoist. 5 gallery, masks. 6 cloths, shadow. 7 roofs. 8 supper room, open storeys, fallen roof. 9 stones, island, tower, people. 10 boat 2, gate, lane behind it. 11 turned room: lamps, rope. 12 moss, drips, wear.
Depths to keep: far rows y 50 to 59, houses of the opening 34 to 57, hills 60 to 90, island 47, bank wall 8.4, wheel 7.2, back wall of the mask house 3.5, cloths 2.6, floors y -1.4 to at most 3.6. The **boardwalk ends at y 0.68**: deeper planks swallow her legs in this camera.
Figures to draw: `boatman`, `boatman_hat`, `washer`, `walker_stick`, `walker_hand`, `walker_child`, `shadow_walker`, twelve `mask`s (eleven on the wall, one on the bench; `MASK` in `place.py`: outline, two colours, eyes, brows, nose, mouth, extra), `cloth` (five strips). Outlines of all of them stand in `story/place.py` and `story/things.py`. All our own designs.
`dry` boxes are in the room file: undercroft, gallery and mask house, supper room, gate passage.

## 12. What must not go wrong
1. **The first picture.** Beside the reference's, thing by thing, before anything else.
2. **Nothing may explain it.** No sign, no text, no sound at the boat. The caption of the sheet is for the reader only.
3. **The man must be readable in the water**, both times: coat, sash, hat, a closed outline; nothing before him between x -1 and 2 (first) or 82 and 85 (second).
4. **The tower is never in the air**, not in the turned room, not at any hour, not in a flash. By day the water shows it too, paler.
5. The tower stays free: no post, no reed, no person, no marker stone from x 75 to 81 on the stones.
6. **From the supper room one must want to jump.** Birds, hanging board, moon, the lit foot of the tower. If somebody new stands there longer than ten seconds, make the lowest lit storey brighter.
7. The mill's wall is solid to the bottom. If somebody can get from the landing to the drowned road, the whole upper half is lost (`skips.sh village` at x 49).
8. White wall and arch carry each other: the arch needs both springers and the brackets, or the wall seems to float.
9. **Two gates, two meanings.** Water gate: bars, dim, light beside it on the hoist. Red gate: open arch, bright lane behind. If a new player walks against the bars more than once, take more light away there.
10. No stairs beyond the four stone steps of the reference picture. The wall's top is three big blocks, not a staircase.
11. Spooky means quiet here: nobody jumps out, nothing bleeds, no bones, no altar, no prayer.
12. The far bank stays dark in the air. A single lit window there kills the idea.
13. The poles stay thin, crooked and many. Thick straight posts make a harbour of it.

## 13. Checked and not checked
**Checked after the last change of the ground:** `ways.sh village` and `village~`: door reached, 158 of 165 places, stuck 0, no way back from 0 (the seven others are the top of the supper room's roof, on purpose). `skips.sh`, whole-height walls at x 27, 31, 32, 38, 40, 42, 45, 49, 75, 88 and turned x' 8, 20, 35, 39, 41, 50, 60, 72, 86: door not reached, as it should be. Harmless exceptions in `checks_skips.txt` (the lane's upper edge; the lowest floor of the open storeys can be jumped over; in the turned climb a double jump can leave out one of the two open floors). Real game without pictures: normal room run through in 25 s; turned room 16 s, with three fights 22 s: the test player finds the new zigzag at once. Logs in `SW/out/village/tests/v3/`.
Checked before that and not touched since: the hoist carries her up and she walks off to the left (`tests/lift.txt`), `wild.sh village 8`.
**A flaw of the test player, not of the ground:** the fighting player (`--bot`) reaches the hoist in the middle of a fight, has no plan for getting off, and runs against the wall beside it for ever (x 49.7, z 7). A person walks left. `bot.gd` would need: on a lift that has arrived, with no way known, turn round at a wall.
**Not checked:** anything built. `only="water"` was read in the code, not tried. **The sinking camera:** `peek` only counts while she stands on the ground (main.gd line 731), so on the stones every jump would lift the picture by 1.6 and drop it again; if that is seen, let `peek` hold for the length of a jump there, or take 1.0. Whether the calm water can be had from the shader. How much the mirror of this many far houses costs on a phone. The leap from the supper room with a new player. The shadow behind the cloths in motion.

## 14. What of the sheets has to be kept
First sheet: 1 (all of it), 2 and 11 (the man), 3 (fight and its mirror in the shallow water), 4 (light on the hoist, not on the bars), 5 (empty nail), 6 (shadow), 7 (fight before the moon), 8 (steam, end of the floor), 9 (tower comes up while she falls, the stones where she lands), **10 (she alone above, people below; the picture of the place)**, 12 (open arch, first real light). Second sheet: 14 (tower in her first picture), 15 (a lamp in every hole), 16 (lanterns down into the reference picture).

## 15. The district
Generator type: **tight cells**. Houses stand wall to wall on the bank, with lanes between them, water under them and roofs over them; ways are short and turn often.
In the run: **act 2, the other choice beside the bamboo forest**. This is the river that comes down from the waterfall of boss 2, and after the pale towers it is dark and quiet.
Further places: 1 the covered bridge with its row of empty stalls: in the water the crowd goes the other way. 2 Seven wheels at the weir: a climb over turning wheels, the river slides over the edge like glass. 3 The stage on the water: empty benches above, a full house in the water, and an actor who wears the missing mask. 4 The dyers' yards: long blue cloths as walls, shadows behind them, vats, drying frames over the roofs. 5 The boat builders' slips under the town wall: hulls on trestles, a gate for boats, paper lamps that are only in the water.
