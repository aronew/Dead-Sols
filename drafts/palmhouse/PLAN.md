# The palm house: the plan, as it is built

A giant old palm house of iron and glass stands in a park pond and leans against a hill. One fig tree has grown through the middle of it. You go in at its foot, hop up rocks beside a waterfall, cross a walk into the tree, run up its great bough, and the tree itself turns you round: a limb stands upright before you. Then over the arch under the dome, over the hole where a piece of it fell, and through a broken pane onto the street on the hill.

This is the state after the level designer's points and after the scenery was built (the architect's first text had a kiosk, one low root, a stump at x 12 and both holes on top of each other: all gone).

Files: `plan.py` (makes the room file: `REPO=<this copy> python3 plan.py`), `art/blender/palmhouse.py` (scenery), `colours.json` (own colours), `way.txt` (the pictures along the way), `fall.js` (where jumps and falls end), `NOTES.md` (what is done and open). Heights are cells over the park path; row = 24 - height. In Blender the same numbers.

## 1. The way (normal room)

| | Columns | Height | Station |
|---|---|---|---|
| 1 | 0-7 | 0 | Park path in the rain, balustrade, lamps, the lake behind it |
| 2 | 7-11 | 0 to 1 | Stone ramp up to the plinth, open double door at x 11-12 |
| 3 | 12-20 | 1 | Entrance hall, open up to the dome (x 12-15). Lit plant case. Calm, 8 cells to fight |
| 4 | 20-24 | 2, 3 | A root of the fig lies across the path: two hops up, one down |
| 5 | 24-29 | 1 | Under the bough. Calm |
| 6 | 29-37 | 1 to -1 | The path slopes down to the pond |
| 7 | 37-49 | -1 | Pond, ankle-deep, two stepping stones (0). Free water from 40 to 46: here the leap ends |
| 8 | 49-63 | 1, 3, 5 | Rocks beside the waterfall, three steps of 2. TURN 1 at the wall of the hill |
| 9 | 54-46 | 7 | Canopy walk to the left, steel |
| 10 | 46-41 | gap | Its planks have come off: jump of 5 into the tree, over the pond |
| 11 | 41-31 | 7 | Ring deck round the trunk. The tree is the landmark, here she stands at it |
| 12 | 31-19 | 7 to 10 | The great bough: she runs up it to the left, 1:4 |
| 13 | 19-16 | 11 | The fork, with a few boards. The limb at x 15 stands upright and closes the way. TURN 2 |
| 14 | 19-22 | gap | Jump of 3 and 3 up to the gallery |
| 15 | 22-30 | 14 to 16 | Top gallery, rises like an arch along the ribs |
| 16 | 30-46 | 16 | In the crown, under the dome. 16 cells to fight |
| 17 | 46-51 | gap | The piece that fell lies in the pond below. Jump of 5. Rain and light come through the hole in the dome |
| 18 | 51-58 | 15, 15 to 14 | Beyond the hole, down to the east wall; one of its panes is gone |
| 19 | 58-63 | 14 | Bridge between house and hill, in the rain |
| 20 | 63-72 | 14 | The street on the hill, right door |

Turned round (x' = 72 - x) there is one way that is told, and it goes **down**: from the street through the pane to the broken edge (x' 21, sign "down to the water"), down onto the walk (x' 18-26, height 7), at its end the same sign again and a lamp over the water, down into the pond (x' 26-31), OUT at the quay, past the kiosk, out of the west door. Run on over the first edge and she falls 15 cells in one go and lands in the pond (x' 31.9, on a stepping stone). The gallery, the fork, the bough and the tree deck can still be walked (they are solid and lead round), but nothing points there: their lamps are out and a chain with a round red plate hangs before the bough and before the far gallery. Before 25 Dec two OUT signs, on the rocks and in the fork, sent a new player round in a circle.

The two holes are not on top of each other (46-51 above, 41-46 below).

Not like the car park: only one of the climbs is a floor made by man. Rocks are hopped, the walk is a bridge, the tree is run up, the gallery is an arch.

## 2. Everything she can stand on

| Columns | Height | What it is | What holds it |
|---|---|---|---|
| 0-11 | 0, to 1 | Park path and stone ramp | Quay wall that stands in the pond |
| 11-29 | 1 | Stone path inside | The plinth of the house |
| 20-24 | 2, 3 | Buttress root | Grows out of the trunk behind, dives over the quay into the water |
| 29-37 | 1 to -1 | Path slab | Plinth |
| 37-49 | -1 | Water, the floor just under it (surface -0.8) | `S.pool` |
| 38-40, 46-48 | 0 | Round stepping stones | The bed of the pond |
| 49-52, 52-57, 57-63 | 1, 3, 5 | Rock terraces with a worn pale edge | Rock down to the water, joined to the hill wall at x 63 |
| 46-54 | 7 | Canopy walk: steel, lattice beams | The iron columns at x 45.3 and 52.2 with brackets |
| 31-41 | 7 | Ring deck: planks on a steel ring | Six struts from an iron collar on the trunk |
| 31-19 | 7 to 10 | The great bough | Grows out of the trunk |
| 16-19 | 11 | Boards in the fork | Lie on two beams in the fork of the bough |
| 22-46 | 14 to 16 | Top gallery, cast iron | Columns at x 25.45 and 45.3 with brackets |
| 51-58 | 15, to 14 | The same, beyond the hole | Column at x 52.2, east wall |
| 58-63 | 14 | Bridge | East wall and hill wall |
| 63-72 | 14 | Street on the hill | The hill, with blind arches |
| 14-18 | 4 (board) | Top of the glass plant case, lit inside | Its iron frame |

Solid as well: the west wall x 11 from height 5 up, the upright limb x 15 from height 8 up, the east wall x 58 from height 18 up. Nobody gets past them.
Lines for `p.ground`: ground `S.floor(-9, 63, top=19)`, walk `S.floor(46, 54, top=12)`, deck `S.floor(31, 41, top=12)`, bough `S.floor(19, 31, top=12)`, gallery `S.floor(22, 46, top=1)` and `S.floor(51, 80, top=7)`.

## 3. Depth

- Front edge y -1.5, lane to y 2.2, planting beds from 2.4 on.
- Trunk: centre x 35.5, y 5.25. Only the great bough and the one root come forward to her.
- Glass wall at y 12: warm base wall (to 3.4), posts, glass up to 17, then the dome. Glass is air: bars, a few streaks. The misty city stands behind it.
- Dome: ribs each 4.7 cells, from y 12 forward to y 3.4 over her head. Open to us like a doll's house. Broken between x 46 and 51, jagged panes still stick in the frame.
- Waterfall x 46-49 at y 8, from a stone mouth at height 12 down into the pond; rock wall behind the terraces with a buttress left of the fall.
- Outside: park trees, a little palm house on the other bank left of x 11; hill houses right of x 63.
- Water: `S.pool(-9, 49, -0.8, 40)`: pond, lake and the water before the quay are one.

## 4. Picture by picture (normal room, as in way.txt)

1. **x 3, park.** Wet path, balustrade, the lake, the little palm house in the mist. The name board パーム hangs over the door.
2. **x 9, door.** Two leaves stand open. Through the door: the lit plant case, palms.
3. **x 17.6, hall.** Red orchids behind glass, over it the underside of the bough, open air up to the dome with a shaft of light.
4. **x 27, roots.** The bough overhead, the trunk begins at the right.
5. **x 42, pond.** Before it from the quay: its steps go on under the water, thin rings round the stones, a white heron and pigeons stand in it. The foot of the trunk, the waterfall, light through the hole, the fallen piece of the gallery in the water.
6. **x 54, x 59.5, rocks, turn 1.** Dark rock, pale edges, the red cloth from above, the post TOP with its arrow to the left.
7. **x 50, walk.** The tree with its lit deck across the gap; red bars at both edges, dark bushes behind it.
8. **x 36, deck.** She stands before the trunk; red orchids on it, lamps, the bough goes off to the left with its pale edge, iron straps, moss and lanterns on a rope.
9. **x 25, bough.** Air below, gallery above, the fork with its lantern and the post TOP ahead.
10. **x 17.5, fork, turn 2.** The upright limb behind her, the arrow points right to the gallery. On the west wall behind it: palm leaves cast in the iron, a climber in three masses, a basket of ferns.
11. **x 30.5, gallery.** In the crown, lamps, the post OUT.
12. **x 44, the hole.** Red bars at both edges, a lamp and the red cloth on the other side, rain and light, water far below. What sticks out of the torn ends is thin and at most .3 long.
13. **x 53, x 61, east wall.** The empty pane, over it the lit running figure. Bridge, rain.
14. **x 66, street on the hill.** Flower shop, lit windows, tram wire, street lamp.

## 5. Light

- **Day:** sun from the right. Light falls through the hole down to the pond (`palmhouse_ray`) and through the open hall.
- **Night:** round globes on iron posts: x 1.2, 8.4, 12.9, 20, 29.4 on the ground, 31.9 and 39.9 on the deck, 49.4 on the walk, 24.2, 31.4, 39.6, 45.5, 56 on the gallery, 64.6 on the hill; lanterns on the rope of the bough and in the fork. Turn 1 has a chain of light, one shape on every step of the climb: a pool on the step at 3 (cut off straight by the shadow of the walk), a lantern on an arm at x 60.6, height 10.6 with its cone over the step at 5 and on the hill wall, a lantern on a hook at the end of the walk (x 54.35) with a pool on its last boards. A lamp on the west wall (x 12.8, height 9.1) shines up behind the climber. Two floodlights shine up the trunk, fans of light stand on every second rib of the west half.
- **New on the quay (both rooms):** a globe at x 33.05. In the normal room the lamp beyond the hole stands at the edge (x 51.75), in the turned one at x 56.
- **Turned room, out:** both globes on the deck, the globes at 39.6 and 45.5 on the gallery, the lanterns of the bough, the fork and the end of the walk, the two floodlights on the trunk. **Lit instead:** a lamp on a long chain in the gap between walk and tree (x 43.5, height 10.7) with its cone and a pool on the water.
- High behind the gallery (x 35.6, y 3.9, height 21) hangs a basket of ferns with a lamp. It is where the glazier's cradle was: that looked like a platform.
- Dusk: the greens have dusk colours of their own, or the crown turns grey.

## 6. Signs and arrows

| Where | Normal (`when=1`) | Turned (`when=2`) |
|---|---|---|
| Board over the door, x 8.75, height 6-7.7 | パーム | the same |
| Post on the rocks (turn 1), x 61.1, height 7.4 | arrow left, TOP | none |
| Post in the fork (turn 2), x 18.45, height 13.5 | arrow right, TOP | none |
| Post on the gallery, x 29, height 18.35 | arrow right, OUT | none |
| Hole, x 53, height 17 | none | lit box, green on cream: running figure, arrow down, waves |
| End of the walk at the gap, x 47, height 8.8 | none | the same box again |
| Quay, x 35.35, height 1.15 | none | lit box: running figure, OUT, arrow right |
| Foot of the bough (x 31.45 to 29.45) and far end of the gallery (x 45.65 to 43.3) | none | chain with a round red plate: closed. Not solid |
| East pane, x 58.5, height 17 | lit running figure and arrow: the way out | none |
| West door, x 11.5, height 4 | none | the same lit sign: the way out |

**Colours of the signs in the turned room:** green on cream shows the way, red only says closed; the cloth at the hole is green there, red in the normal room.

**The edge of the floors:** in the house no town stripe. Under the pale rim of walk, deck and gallery runs a band of cast iron with rosettes, moss hangs over it in places (only on the front, never on top); on the bough iron straps under the posts of the rope, and moss. The red stripe is left only on the street on the hill (x 63-80). In the normal room three slanted red bars (`bars()`) mark both edges of both gaps. Red inside: signs, bars, orchids, the cloth in the hole, and what stands behind glass.

## 7. Dry roofs (5)

x 11.5-46 and 51-58.5, each at height 27 and once more at 13 (for the floors far below), and 58.5-63 at height 13 under the bridge. Between 46 and 51 the dome is open and the rain falls to the pond. In the room file: `dry` [12,46,4,32], [51,57,4,32], [57,63,13,32].

## 8. Colours

Three tones: near-black iron and rock (`navy`, `palmhouse_rock`, `under`), one pale warm wall (`hall_wall` and stone), the misty city. Green is the fourth, in few large clumps. Own rows (13): `palmhouse_leaf`, `_leaf_deep`, `_leaf_light`, `_bark`, `_bark_lip`, `_rock`, `_rock_lip`, `_glass`, `_glare`, `_glow`, `_halo`, `_ray`, `_red`.

## 9. What to keep an eye on

- **A net of thin lines.** Glass bars, ribs, air roots and rails together become noise. No rail in front of her, only behind.
- **Leaves over floors.** Nothing green between y -1.5 and 2.4.
- **What lies under a floor in front of her** (rock tops, beams) must stay 0.6 below it, else it is drawn over the pale rim.
- **The pond's mirror** draws see-through colours solid (see NOTES.md).
- **Triangles:** the whole house can be in the picture at once. Crown, palms and big leaves are flat pieces and are not stored a second time for the mirror.
