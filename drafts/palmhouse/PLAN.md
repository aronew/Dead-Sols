# The palm house: plan for the builder

A giant old palm house of iron and glass stands in a park pond and leans against a hill; one fig tree has grown through the middle of it. You go in at its foot, climb rocks, a walk and the tree itself up to the dome, and leave through a broken pane onto the street on the hill.

Files: `plan.py` (makes the room file: `REPO=<this copy> python3 plan.py`), `way.txt`, `fall.js` (where the leap ends), `pics/map.png`. Heights below are cells over the park path; row = 24 - height. In Blender the same numbers.

## 1. The way (normal room)

| | Columns | Height | Station |
|---|---|---|---|
| 1 | 0-7 | 0 | Park path in the rain, puddles, kiosk, lamp posts |
| 2 | 7-11 | 0 to 1 | Stone ramp up to the plinth, open double door at x 11 |
| 3 | 11-21 | 1 | Entrance jungle. Calm, 10 cells to fight. Glass plant case |
| 4 | 21-23 | 2 | A root of the fig across the path: one hop |
| 5 | 23-29 | 1 | Among the roots. Calm. The trunk begins behind it |
| 6 | 29-37 | 1 to -1 | The path slopes down to the pond |
| 7 | 37-49 | -1 | Pond, ankle-deep, two stepping stones (0). Free water from 40 to 46: here the leap ends |
| 8 | 49-63 | 1, 3, 5 | Artificial rocks beside the waterfall, three steps of 2. Dark, wet, close. TURN 1 |
| 9 | 56-46 | 7 | Canopy walk to the left, steel, hung on rods |
| 10 | 46-41 | gap | Jump of 5 to the tree, over the pond |
| 11 | 41-31 | 7 | Ring deck round the trunk. The tree is the landmark, here she stands at it |
| 12 | 31-15 | 7 to 11 | The great bough: she runs up it to the left, 1:4 |
| 13 | 15-12 | 12 | Its stump, caught in an iron bracket at the broken west window. TURN 2 |
| 14 | 18-30 | 14 to 16 | Top gallery, rises like an arch along the ribs |
| 15 | 30-41 | 16 | Over the crown of the tree, under the dome. 11 cells to fight |
| 16 | 41-46 | gap | The missing piece of the gallery: jump of 5. Rain falls through the hole in the dome |
| 17 | 46-58 | 16 to 14 | The arch goes down to the east wall, a pane is broken out at x 58 |
| 18 | 58-63 | 14 | Iron footbridge over the glass lean-to roof, in the rain |
| 19 | 63-72 | 14 | The street on the hill, right door |

Turned round (x' = 72 - x): from the street through the pane onto the arch, and at x' 26-31 the hole. **Let go of the keys over it and she falls 17 cells, from 16 to the water at -1** (lands at x' 26.8 to 29.5). Keep running and she lands on the ring deck (x' 33.7, 9 cells down), from which the next hole goes on down. Jump over it and she takes the bough. All three ways join again at the pond.

Not like the car park: only one of the climbs is a man-made floor. Stones and rocks are hopped, the walk is a bridge, the tree is run up, the gallery is an arch, and nothing under the bough but 6 to 9 cells of green air.

## 2. Everything she can stand on

| Columns | Height | What it is | What holds it |
|---|---|---|---|
| 0-7, 7-11 | 0, to 1 | Park path and stone ramp | Quay wall that stands in the park pond |
| 11-29 | 1 | Stone path inside, moss at its edge | The plinth of the house |
| 21-23 | 2 | Buttress root, as thick as a person | Grows out of the trunk behind (y 3), dives into the ground at y -1.4 |
| 29-37 | 1 to -1 | Path slab, wet below x 33 | Plinth |
| 37-49 | -1 | Water, floor just under it | Nothing to build: `S.pool` |
| 38-40, 46-48 | 0 | Flat round stepping stones | The bed of the pond |
| 49-52, 52-57, 57-63 | 1, 3, 5 | Artificial rock, three terraces with flat tops | Rock down to the foundation, joined to the hill wall at x 63 |
| 46-56 | 7 | Canopy walk: steel floor 0.8 thick | Four pairs of rods (x 47, 50, 53, 55.6) up to the gallery beams and the ribs; at 56 a bracket on an iron post at y 4 |
| 31-41 | 7 | Ring deck: planks on a steel ring round the trunk | Six struts from an iron collar on the trunk, seen under it |
| 31-15 | 7 to 11 | The great bough, 1.6 thick at x 31, 1.1 at x 15 | Grows out of the trunk at x 32, y 1 to 3 |
| 12-15 | 12 | Its sawn stump in an iron cradle | Bracket and post at the west wall x 11-12 |
| 18-41 | 14 to 16 | Top gallery, cast iron, 0.8 thick | Brackets on every rib (each 4.6 cells) and rods from the dome |
| 46-58 | 16 to 14 | The same, right piece. Its broken end hangs down a little below its floor | Brackets on the ribs, the east wall |
| 58-63 | 14 | Footbridge over the lean-to roof | East wall and the retaining wall at x 63 |
| 63-72 | 14 | Street on the hill, wet asphalt and kerb | Retaining wall of the hill |
| 4-7 | 3 (board) | Roof of the ticket kiosk | The kiosk |
| 14-18 | 4 (board) | Top of the glass plant case, 3 high, 4 long, lit inside | Its iron frame on the path at 1 |
| 33-38 | 19 (board) | The glazier's cradle, 5 long | Two chains from the dome ring |

Solid as well: the west wall x 11-12 from height 5 up. Headroom: 4 at the door, 3 under the walk at x 52-56, 2.9 to 4 on the bough at x 18-23, more than 4 everywhere else. No fight stands in the low spots.
Lines for `p.ground`: ground `S.floor(-9, 63, top=19)`; bough and deck `S.floor(12, 41, top=12)`; walk `S.floor(46, 56, top=12)`; gallery `S.floor(18, 41, top=1)` and `S.floor(46, 78, top=1)`. Checked against the grid: they give exactly the heights above. For the ground use two pieces with a hole at 37-49 where the pool is; the stones are parts of their own.

## 3. Depth

- Front edge y -1.5, lane to y 2.2, planting beds from 2.4 on (edge: low dark kerb).
- **Trunk**: centre x 35.5, y 4.6, 5 wide at the foot (roots to 9), 3.6 at the deck, 2.4 at height 14; it forks at 13. Three or four tubes grown together, long ink folds, no texture. It never comes in front of y 2.2. Only the great bough and the one root come forward to her.
- Glass wall at **y 12**: a warm masonry base (z 1 to 3.4), then posts and glass up to 18, then the dome. Glass is air: draw bars, a few glare streaks and some whole pale panes, never a filled surface. The misty city stands behind it for free.
- **Dome**: an elliptic arch, x 11.5 to 58, springs at height 18, top at 28 (at y 12 she sees all of it from the gallery). Main ribs each 4.6 cells, as half arches that run from y 12 forward to a cut ring at y 4 over her head. The house is open to us like a doll's house: no rib in front of y 2.
- Neighbours at y 16 to 40 only at two places: park trees (fog 0.35) left of x 11, a row of hill houses right of x 63 (fog 0.25 to 0.5, foot at 14). Between them open mist.
- Hill wall: x 63, rows of dressed stone, seen inside behind the rocks at y 7 to 9.
- Water: `S.pool(37, 49, -1, 12)`. In front of the quay it is as wide as the picture, so the whole ground floor stands 1 to 2 cells over a mirror. That is wanted: at night the glowing house stands upside down in it. If it is too restless in the first pictures, put flat lily leaves and a dark kerb there, or take the pool away and use `under` as in the car park.
- `S.mirror(-4, 76, -1, 22, deep=6)`, `S.wide(72)`, `S.doors(0, 72, 14)`.

## 4. Picture by picture (normal room)

1. **x 3, park.** The one thing: the front of the house as a lit iron lantern, the word パーム in iron letters over the door. Behind: far dome and mist. Kiosk with a warm window, red cloth roof. By day the ramp shines wet; at night the door throws a warm wedge on it.
2. **x 9, door.** Two tall door leaves stand open (each 1.2 wide, 3.4 high, at y 2.2 and turned back), so nobody takes them for closed. Through it one sees green and the lit plant case.
3. **x 18.6, entrance.** The plant case: orchids and ferns behind glass, warm inside, the only red flowers. Above it dark air and the underside of the bough. Behind: calm warm base wall with one diagonal of sun, over it glass and city. Leaves only in two clumps, at x 12.5-13.5 and 20-22, all behind y 3.
4. **x 26, roots.** The trunk fills the right third. Roots like walls in the beds behind. Everything else quiet.
5. **x 42, pond.** The waterfall: 3.2 wide (x 58-61.5, y 7.5), from a stone mouth at height 12 down behind the rocks into the pond, which runs back to y 12. A shaft of rain and light comes down through both gaps. Above: the walk, the deck's struts, and through the gap the sky in the dome.
6. **x 54, rocks.** Dark, near-black rock with pale upper edges, water behind it, one wall lamp in an iron cage at x 62. Under the walk it is low and dark on purpose; the fall is the light.
7. **x 59.5, turn 1.** The fall is now beside her. The iron post of the walk with a red ring and an arrow plate to the left. Above her the glass of the lean-to roof with rain running over it.
8. **x 51, canopy walk.** Look left: the tree with its deck across the gap, lamps on it. Below: the pond, the stones, green. The big calm: mist behind the glass.
9. **x 36, deck.** She stands in front of the trunk. Iron collar, struts, a bench, a small gardener's lamp. Bough goes off to the left, red rings painted on it.
10. **x 24, bough.** Air below, glass behind, the underside of the gallery with its brackets above. The most open picture. Two flat clumps of leaves behind her at y 3.5, none on the bough.
11. **x 13.5, turn 2.** The west window is broken: one looks out over the park, kiosk roof and pond far below. Landing lamp, arrow plate to the right on the bracket's post.
12. **x 30.5, arch.** The ribs run together over her. The crown lies below the floor and behind it.
13. **x 39.5, the hole.** Broken gallery end, bent rail, the hole in the dome above it, rain in a column, crown leaves to both sides, water glinting 17 below. Across it a lamp and the sign that goes on.
14. **x 56, the pane.** The iron frame of one pane is empty, 4 high. Rain, wet bridge, street lamp behind. The lit plate OUT with arrow.
15. **x 66, the street on the hill.** Railing, tram wire, lamp posts, two houses with lit windows, city far below on the right of the dome. The street goes on through the door. No lit door in any house near the lane.

## 5. Light

- **Day:** sun from the right (kit). Main ribs cast (`cast=1`), glazing bars do not (`cast=0`), or the walls fill with stripes. One broad `hall_sun` band per bay on the base wall (x 13-19, x 24-29), `hall_ray` shafts in the gap (x 40.5-46.5) from 20 down to -1, a smaller one at the broken west window.
- **Night:** (1) round glass globes on iron posts, 3.2 high at y 3: x 13, 20, 28, 33 on the ground; x 47, 55 on the walk; x 33, 40 on the deck; x 20, 27, 34, 40, 48, 54 on the gallery; each with pool on the floor and cone. (2) One patch of `palmhouse_glow` behind the whole glass wall at y 12.6, so the house glows as one shape with the ribs dark on it. (3) A lamp behind the fall. (4) Street lamps outside at x 2, 8 and 61, 67.
- Wet floors outside mirror; inside dry, except under the hole (deck x 39.5-41 and gallery ends may be wet: they lie outside the `dry` floors from 41 to 46).

## 6. Signs and arrows

| Where | Normal (`when=1`) | Turned (`when=2`) |
|---|---|---|
| Over the door x 11-14, height 5.5 | パーム, both ways the same (`reads=1`) | the same |
| Hanging plate x 26, height 5, y 1.8 | arrow right, TOP | arrow towards the west door, OUT |
| Post of turn 1, x 56.6, height 9 | arrow left | arrow down |
| Deck, x 33, height 10.6 | arrow left | arrow towards the walk |
| Post of turn 2, x 12.6, height 14.8 | arrow right | arrow down the bough |
| Gallery end x 48, height 19 | none | big arrow down, red, with a wave under it: the leap |
| East pane, x 56, height 18.6 | running figure and arrow right | none (leave it dark) |

Arrows drawn in the normal room are mirrored in the turned one by themselves; give each `when` its own part. Letters there are: Latin 123RPABCEFIOTUX, kana ゲムサカナラーメンホボテルコヒスバトイドリパキグゆ. So no N, L, K, S.
**The red mark:** a red band under the pale rim of walk, deck and gallery (`stripe`, as in the car park) and red paint rings round the bough every 4 cells. On ground and rocks none: there one red enamel plate per station is enough. Other red only: kiosk cloth and the orchids.

## 7. Dry roofs (3)

`S.dry(11.5, 41, 27, -8, 12)`, `S.dry(46, 58, 25, -8, 12)`, `S.dry(58, 63, 13.2, -8, 12)`. Between 41 and 46 the dome is open and the rain falls to the pond. In the room file: `dry` [12,41,4,32], [46,57,4,32], [57,63,13,32].

## 8. Colours

The three tones: **near-black** iron and rock and undersides (`navy`, `hall_dark`, `under`), **one pale warm wall** (the base wall of the house and the hill wall, `hall_wall`, foot `hall_post`), **the misty city** through the glass. Green is the fourth, muted, in few large clumps.

| Surface | Rows |
|---|---|
| Ribs, posts, brackets, rods | `navy_edge` near, `far_a` at y 12 |
| Gallery, walk | `deck` top, `edge` front, `lip` rim, `hall_dark` below, `stripe` band |
| Ring deck | `wood` / `wood_lip` |
| Path inside | `hall_floor`; outside `asphalt`, `stone`; street `asphalt`, `coping` |
| Quay and foundation | `stone` first 0.8, then `under` |
| Water, fall | the pool; `fall`, `fall_shade` |
| Kiosk, cloth | `cloth_b`, `cloth`, `banner`; inside `warm*` |
| Far leaves | `hill_tree` with fog 0.2 |
| Lamps | `lamp`, `hall_pool`, `hall_cone` |

New rows (9): `palmhouse_leaf`, `palmhouse_leaf_deep` (clear dark greens, bluer than `bush`), `palmhouse_leaf_light` (young leaves, sparse), `palmhouse_bark`, `palmhouse_bark_lip` (pale rim of bough, stump and root: she must see where she can run), `palmhouse_rock` (near-black green), `palmhouse_rock_lip` (its pale edge), `palmhouse_glass` (clear, pale, about 12 %), `palmhouse_glow` (clear, by day 00, at night warm, about 20 %).

## 9. What to build, most important first

1. Ground, quay, pool, stones, rocks, walk, deck, gallery, bridge, street with their rims. Then a tour: is the way clear with nothing else?
2. Glass wall and dome (one function for a rib at a depth), base wall, hole over 41-46.
3. The fig: trunk, great bough, root, forks. The bough follows the line `S.floor(12, 31, top=12)` with `p.ground`-like top and a round, wavy underside (surface -1.1 to -1.6). It has to cover the solid cells under it, which reach at most 2 below its surface.
4. Crown: 8 to 10 flat jagged clumps (`bough` of decks.py, wider, 5 to 8 cells) at heights 12 to 14.4 under the arch behind y 2.4, and 17 to 19.5 at both sides of the hole behind y 3.
5. Lamps, glow, light patches.
6. Waterfall (`fall` as in bridge.py, line 0.6), rock wall behind it, foam rings on the pond.
7. Hang everything: rods, brackets, struts, chains. Every floor needs a visible reason.
8. Kiosk, door, plant case with its inside, cradle, bench.
9. Street on the hill with railing, lamps, two houses, tram wire; park with trees and a bench on the left.
10. Plants: big single leaves (banana, fan palm) as flat shapes, one or two inner lines, in five groups; hanging aerial roots at x 29-34 and 44-46 as thin lines, y above 2.4.
11. Signs both ways round.

## 10. Risks

- **A net of thin lines.** Glass bars, rods, ribs, roots and rails together become noise. At most one bar per 2.3 cells in the near glass; far ones as ink wires with line 0.4. No rail in front of her, only behind.
- **Leaves over floors.** Nothing green between y -1.5 and 2.4, nothing on a walkable edge, no pale leaf edges.
- **Bough read as scenery.** Pale rim, red rings, lamp at its end. Look at pictures 9 and 10 first.
- **Bough over the entrance** must not look like a ceiling: keep its underside round, with air at both sides.
- The rim of the rocks has to be as clear as that of floors; terraces really flat.
- The mirror in front of the ground floor may be too bright on a rainy day (see 3).
- Under the walk at x 52-56 only 3 cells: no lamp and no sign there.
- Triangles: the whole house can be in the picture at once. Leaves as single flat pieces, tubes with 8 sides.
- The gap in the walk lies right under the gap in the gallery, as in the car park. It is what makes the leap; the tree, the rain shaft and the water have to make it look like something else.
