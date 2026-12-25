# oldtown_01, the final plan: the street under the dead railway

This is the plan the builder works from. It replaces `SW/oldtowna/plan.md`; what was changed there and why stands in chapter 11.
Numbers: x from the left, z heights over the street, y depth into the picture, all in cells. Grid row = 25 - height. 91 wide, 35 rows. In the turned room x' = 91 - x.
Files here: `plan.py` (makes the ground), `check.sh` (all checks, answer in `checks.txt`), `opening.py` (the table of chapter 2, from the owner's picture through `where.py`), `views.py` (rough box views with the numbers of this plan), `way.txt`.
Pictures: `SW/out/oldtown/map.png` (ground with the way), `pics/map_turned.png`, `pics/opening.png` (the owner's picture and ours as boxes, side by side), `pics/views.png` (16 spots), `pics/views_turned.png` (10 spots, drawn NOT mirrored). Look at these before building: they show where everything lies in the picture.

## 1. The idea
A street of old houses stands on a stone dam in the water, under a branch of the elevated railway that is dead because it broke at both ends.
The street ends at the locked gate in the steel leg of the bridge; a gangway leads from the freight there back over the roofs and up through a hole onto the track, and the track leads to the broken end, where she leaps 20 cells down into the old canal, past the whole tiger.
What one tells a friend: the piece of track that hangs in the air like an island belongs to a stray cat, and the giant tiger over the city IS that cat, because it stands on the warm glass of an old projector.

## 2. The opening: the owner's picture, thing by thing
The camera stands still here until she is at x 9 or so and shows x 0 to 23.1. Measured on enlarged parts of the picture, then sent through `where.py` (what is over the floor is 0.83 as large there). y is the front of a thing. "Size" is wide x high in cells where it stands.

| thing | x | z | depth y | size here | note |
|---|---|---|---|---|---|
| **Noodle stand**: opening | -0.8 to 3.2 | 0.0 to 3.9 | 2 | 3.9 x 3.9 | lit room, y 2 to 4, back wall `pane_lit`-like, two shelves, paper strips under the lintel (y share .65) |
| counter, front of dark planks | -0.4 to 3.4 | 0.0 to 1.1 | 1.5 | 3.8 x 1.1 | pale top edge, no rim along the front (nobody stands on it) |
| pot with steam | -0.2 to 0.6 | 1.0 to 1.4 | 1.7 | 0.9 x 0.4 | steam: three `goes` puffs |
| chopsticks, bowls, chopsticks | -0.2 to 3.1 | 1.0 to 1.4 | 1.7 | 3.3 x 0.3 | at x shares .029, .150, .176 |
| cook | 0.4 to 1.4 | 0.9 to 2.0 | 2.8 | 1.0 x 1.1 | figure `cook`, white band round his head |
| three stools | 0.3 to 2.9 | 0.0 to 0.6 | 1.1 | 2.7 x 0.6 | each 0.6 wide, 0.6 high, at x shares .046, .098, .148; contact shadow |
| red cloth with the bowl | -0.3 to 3.2 | 2.3 to 3.3 | 1.8 | 3.6 x 1.0 | four strips, figure `bowl` on the second, `reads=1` |
| lantern left | -0.6 to 0.1 | 2.4 to 3.4 | 1.3 | 0.7 x 1.0 | with tassel to .667 |
| lantern right | 3.2 to 3.9 | 2.4 to 3.4 | 1.3 | 0.7 x 1.0 | same |
| tube lamp over the cloth | 0.6 to 2.3 | 3.6 to 3.7 | 2 | 1.7 x 0.2 | warm pool on the street under it |
| awning of the stand | -0.8 to 3.7 | 3.9 to 4.5 | 1 | 4.4 x 0.5 | rusty sheet, y 1.0 to 2.6, comes forward and down; no rim |
| **Green shutter** | 4.0 to 8.0 | 0.0 to 3.3 | 2.5 | 4.0 x 3.3 | 15 slats, rust at x shares .31 to .37 near the ground |
| box over the shutter | 4.2 to 8.2 | 3.4 to 3.9 | 2.4 | 4.0 x 0.5 | dark green sheet |
| roof over the shutter | 4.6 to 9.4 | 3.8 to 4.3 | 1.5 | 4.8 x 0.4 | ends in a point to the right at .435 |
| parapet over it | 5.5 to 8.7 | 4.4 to 4.9 | 3 | 3.1 x 0.5 |  |
| end of the left house, pipes | 8.7 to 9.4 | 0.0 to 3.9 | 2.5 | 0.8 x 3.9 | **house only y 2.5 to 5 deep here**, so that the gap stays as wide as in the picture; plaster off at .39 to .40, green foot |
| wall of the upper floor | -2.8 to 3.7 | 4.7 to 6.1 | 4 | 6.5 x 1.4 | stains; pipe with two bends from the left to x share .15 |
| dark window | 1.2 to 2.9 | 5.2 to 6.0 | 3.9 | 1.7 x 0.9 | four panes, not lit |
| air conditioner | 4.0 to 5.1 | 4.5 to 5.5 | 3 | 1.1 x 1.0 | on two brackets, pipe to the wall |
| upper tin roof | -2.4 to 4.2 | 6.0 to 6.4 | 3.5 | 6.6 x 0.3 |  |
| roof block | -4.5 to 0.2 | 6.8 to 7.6 | 6 | 4.7 x 0.8 | thin pipe rail to the right of it, to share .23, and one aerial at .222 |
| **Limb shop**: front wall | 17.2 to 25.2 | 0.0 to 4.9 | 2.6 | 8.0 x 4.9 | y 2.6 to 10. Its left side wall runs into the picture: that is the slanted wall at .64 to .68 |
| meter box, low dark boxes | 15.5 to 16.2 | 0.0 to 1.9 | 3.2 | 0.7 x 1.9 | at the corner, moss at the foot |
| three pipes | 16.0 to 16.8 | 0.0 to 4.7 | 2.5 | 0.8 x 4.7 | down the corner, one bends off to the sign |
| tin roof | 15.7 to 24.3 | 4.7 to 5.2 | 1.5 | 8.6 x 0.5 | y 1.5 to 9, corner runs back to the left |
| attic box on the roof | 20.5 to 22.8 | 5.6 to 6.1 | 4 | 2.3 x 0.6 | with a vent |
| upper storey | 23.2 to 27.5 | 5.7 to 7.5 | 5 | 4.3 x 1.8 | dark window .945 to 1, own small roof |
| dark block on it | 27.4 to 30.0 | 8.0 to 8.8 | 7 | 2.6 x 0.9 | thin rail on top to share .185. Moved a little to the right, so that the tail of the tiger stays free |
| sign with the arm | 18.4 to 22.9 | 3.4 to 4.6 | 2.3 | 4.5 x 1.2 | figure `arm`, dark red on cream, three slanted bars, rusty frame |
| shop front, frame | 18.1 to 23.0 | 0.0 to 3.2 | 2.5 | 4.9 x 3.2 | dark green steel |
| window with the hand | 18.5 to 20.5 | 0.7 to 2.8 | 2.5 | 2.0 x 2.1 | lit box, y 2.5 to 3.6, tube lamp at the top |
| the glowing hand | 19.6 to 20.1 | 0.9 to 2.2 | 3.1 | 0.5 x 1.3 | figure `hand`, on a dark plinth |
| window with the computer | 21.1 to 23.0 | 0.7 to 3.4 | 2.5 | 1.9 x 2.7 | shelves, second tube lamp at .873 to .925 |
| old computer | 22.2 to 23.4 | 0.7 to 1.9 | 2.9 | 1.3 x 1.3 | green screen `oldtown_glow` |
| wall under the hand | 18.1 to 20.4 | 0.0 to 0.6 | 2.45 | 2.4 x 0.6 | plaster off, stains |
| telephone box on a post | 23.6 to 23.9 | 0.0 to 1.8 | 2.4 | 0.3 x 1.8 |  |
| right shutter | 24.4 to 26.3 | 0.0 to 3.2 | 2.5 | 1.9 x 3.2 |  |
| **Gap**: road bridge | 0.8 to 25.6 | -3.1 to -1.7 | 30 | 24.7 x 1.4 | runs through the whole room, x -60 to 150; piers under it at shares .455 and .565; lit tram |
| tower under the front paws | 5.5 to 17.6 | -11.9 to 11.2 | 68 | 12.0 x 23.1 | top exactly under the paw |
| screen with the android | 10.3 to 15.7 | -11.9 to 10.6 | 67.8 | 5.4 x 22.5 | figure `android` in front of violet |
| the android | 10.1 to 16.3 | -11.9 to 8.9 | 67.6 | 6.2 x 20.8 | head to the right, pale green body down behind the bridge |
| lit green bridge between towers | 19.9 to 28.1 | 9.0 to 11.4 | 70 | 8.2 x 2.4 | bands of pale green windows |
| small pink screen | 23.3 to 25.5 | -4.6 to 3.2 | 60 | 2.2 x 7.8 | the same figure in one pale tone |
| tower right of the gap | 28.0 to 39.6 | 3.1 to 19.6 | 62 | 11.6 x 16.5 | two pairs of upright warm windows |
| tower behind the hind legs | 41.9 to 52.1 | 3.1 to 18.8 | 62 | 10.3 x 15.7 | one row of green windows at the top |
| tower left of the gap | -13.2 to -3.0 | 3.1 to 19.4 | 60 | 10.2 x 16.4 | warm and green windows, thin masts |
| **Ring with 改** | -8.9 to -3.1 | 10.8 to 17.3 | 30 | 5.8 x 6.5 | hologram `kai`, amber, `reads=1` |
| pillar of the railway | -12.1 to -9.4 | -1.0 to 12.6 | 24.5 | 2.7 x 13.6 | thick, square; stands behind the roofs |
| its head | -11.7 to -8.0 | 12.6 to 13.8 | 24 | 3.8 x 1.2 | slanted arms to both sides |
| drain left, drain right | 4.1 to 5.0 | -0.7 to -0.4 | -1.5 | 0.9 x 0.4 | the right one at share .929 to .984 |
| rusty pipe on the dam | 15.3 to 22.3 | -0.9 to -0.7 | -1.6 | 6.9 x 0.2 | bends down at both its left ends, .648 and .70 |

**The tiger**: chapter 5. It is the one thing that is NOT made smaller by 0.83: it covers the shares x 0.44 to 0.94, y 0.05 to 0.38, the very spot it has in the owner's picture (0.43 to 0.95, 0.05 to 0.395). So the tower under its paws, the green bridge beside it and the screen are lower than `where.py` says.
**The railway** is a long thing and does not come from a box: front edge at y = 1.4 + (16.7 - x) * 0.65 for every x up to 13, 4.3 deep, underside z 13.8, top z 15, on it a parapet 0.9 high with one amber slit per cell in every second panel. Three thin masts on it. Lamps in the underside every 5 cells, 1.2 long, all lit. That gives the picture's line from the top edge (shares 0.19 and 0.42) down to the left edge.
**Order in depth** at the left: stand y 1 to 2.4, its upper floor from y 4, pillar and railway from y 10 on. At the right: shop y 1.5 to 10.
**The gap must stay a gap.** In the picture the street is a narrow strip and right behind it there is air. So between x 9.4 and 15.9 the street ends at y 3, with a kerb only 0.12 high. Behind it nothing before the road bridge at y 30. Only behind the houses does the ground go on to y 10. (The architect's floor ran on to y 10 and covered the foot of the bridge.)
**The left house** is only 2.5 deep beside the gap (y 2.5 to 5), or its side wall eats the gap.
**Street**: slabs 2.3 wide, thin joints, some cracked; wet, `S.mirror`; warm strokes of light at x 0 to 3 and 18 to 22, green ones at x 12, pale violet between. Front: pale stone edge 0.7 high with moss hanging from its joints, a dark gap, then the old wall, near-black, quiet, down to z -10.
**Light**: stand and shop window warm; everything else violet dusk; one hard shadow edge of the railway across the shutter from the upper left (x 4.5 at z 3.2 to x 8 at z 0.6).
**What moves**: steam, the cook, the tail of the tiger, a lit tram on the far bridge after three seconds, nine birds on the street. Nothing else.
**Nothing here may look as if one could stand on it**: awnings and roofs begin at y 1 or deeper and have no pale rim. No enemy stands in the picture; the first waits at x 24, just outside.
She comes to stand at x 5.5: the same spot in the picture as in the owner's (share 0.24).

## 3. The way and every stretch as a picture
Some 135 cells of running, by the numbers about 20 s for somebody who never stops. The test player with ten fights needed 41 s, turned round 22 s with four.

**A. The street, x 0 to 25, height 0. Outside, wet.** Chapter 2. *Look at:* the tiger over the gap. At x 21 the picture already shows the dark mouth of the lane with the first lanterns: that is the way on.

**B. The covered lane, x 25 to 47, height 0 / -1 / 0. Inside, dry.** A short paved ramp down (x 25-28), 16 cells level at -1, a ramp up (x 44-47). Roof of sheet and beams, underside z 6, so 7 high.
- *Near:* three thin dark posts (y -1.2, x 29.6, 38, 45.6), the dark front beam. *Middle:* one calm brown plank wall (y 7), two closed green shutters (x 30.5-33.7, 43.2-45.6), one lit doorway with a curtain and the shadow of somebody behind it (x 39.2-42.4). *Far:* only at the left end the gap and a green shimmer under the edge of the roof.
- *Look at:* the lantern maker's stall (x 34-38, y 1.6 to 3.6, roof z 2): an old man paints a lantern; over and beside him eight lanterns at different heights (x 32.6 to 43, y 1.2 to 1.9, z 2.7 to 4.5), seven red ones and ONE GREEN with a small tiger on it.
- *Light:* a warm pool on the floor under each group, ceiling near-black, a hard edge of violet daylight at x 45. The big pillar of the railway stands in it (x 31.4-32.8, y 4.2 to 5.4), pale poster "lost cat" on it.
- Calm behind both fights (x 32, x 40.5): wall and shutters, no shelves.

**C. The goods yard, x 47 to 55, height 0 to 4. Outside. No enemy.** FIRST TURN. Crates 2 high (x 49-52), a worn container on pallets 4 high (x 52-55), behind them the steel leg of the bridge with the locked gate. From the container a **gangway** of planks with cleats goes back up to the left, onto the roof of the lane (x 52 to 46, height 4 to 7).
- *Near:* freight, the gangway with a rope rail and three red cloth strips on it. *Middle:* plaster wall y 8 (x 47.5-55, top z 6.2) with one big red arrow: up, then bent to the left, along the line of the gangway. *Far:* on the ground only sky and the tail of the tiger; from the container on the WHOLE tiger stands over the roof, and the gangway leads straight towards it.
- *Look at:* the arrow from the ground, the tiger from the gangway.
- *Light:* one lamp over the gate, its cone on the container top and the foot of the gangway. This has to be the brightest spot of the yard.

**D. The roofs, x 46 to 37, height 7. Outside, but dry: the railway is the roof.** 9 cells level, one fight (x 40.6), the pigeon loft behind it.
- *Near:* rusty sheet, pale rim. *Middle:* pigeon loft (x 39-43, y 0.6 to 3, roof z 9) of wood and wire with one bulb; a line of washing (x 43.6-45.8, y 4). *Far:* tiger, face just under the dark edge of the railway; towers.
- *Look at:* the tiger's face. *Light:* green from the upper left on every edge of the roof, hard shadows to the right. The underside of the railway (z 13.8) near-black, two dead lamps.

**E. Tin roof, attic, chimney, x 37 to 27, height 7 to 12.** SECOND TURN. A steep tin roof (3 up in 6), a flat top at 10, a brick chimney with a plate on it at 12, over it the hole in the track (x 27-31).
- *Near:* the slope with a worn pale strip where people walk. *Middle:* gable wall, chimney with a pale painted arrow up (x 27.2-28.8, z 10.2-11.8, front y -1.4). *Far:* in the hole the tiger's head and chest; left above, on the track, already the cat.
- *Look at:* the light that falls through the hole: one slanted sheet of green (from x 24.5-27 at z 15.6 to x 30.4-33 at z 9, y -1.0, see-through, IN FRONT of her), a bright patch where it lands on the tin roof and the attic. She turns green when she climbs. This is the moment "through its light".

**F. The cat's island, x 21 to 27, height 15. No enemy, quiet.** The piece of track that hangs between two breaks.
- *Near:* rim, rails, weeds, five pigeons. *Middle:* the projector and the cat (chapter 5), a rug, a food bowl with the noodle sign on it (the cook feeds it), a torn poster "lost cat". At the left end a buffer stop of old sleepers, 2 high, with a red stop disc. *Far:* behind the break (x 13 to 21 is empty air) the railway goes on, bends away, small lamps along it, the amber ring over it.
- *Look at:* the cat, and right over it the tiger with the same step.
- *Light:* green from below, one warm slit in the projector. Nothing else.
- Then back over the hole (4 wide, one held jump). Who falls lands on chimney or attic and hops up again.

**G. The long track, x 31 to 59, height 15 and 16.** 28 cells in the open. Goods wagon x 39-47 (one step up), its load x 42-45.
- *Near:* rim, rails, sleepers, flat pools that mirror the tiger. *Middle:* ONLY the wagon. *Far:* the whole tiger beside her, at eye level, for three seconds; the city.
- *Look at:* the tiger. Both fights on the ground (x 37.4, x 49.6) stand before open sky. *Light:* the tiger from behind, one warm lamp at the right end of the wagon.

**H. The broken end, x 54 to 59. No enemy.** The track juts out 2 cells over the steel leg.
- *Near:* rails that bend down over the edge, a broken barrier with a dead red lamp, seven pigeons that fly out over the canal. *Middle:* 9 cells of air, then the loading arm of the goods tower, 3 higher; from its end a **red hoist chain** hangs all the way down to the water. Under the arm the red upright sign ボート with an arrow down. *Far:* the water with its light.
- *Look at:* sign and chain. Both say: down.

**I. THE GREAT LEAP, x 59, from 15 to -5.** 20 cells, 1.33 s (1.7 s with a jump). First the edge and the steel leg slide up, then the tiger stands free beside her (from about height 5 down; its nose leaves the picture on the way, because the picture runs ahead of her), then the water with its image comes up. The chain runs past her all the way as a measure.
- Everything from x 57 to 76 is water, nothing to hit: running she lands at x 72.5, with one jump at 75.5, with two jumps on the slipway or quay (x 78 to 80), straight down at x 59.8.

**J. The old canal, x 57 to 76, height -5 (a stone bed, ankle deep), slipway x 76-80 up to -3.**
- *Near:* rings on the water, open water in front of her with the paws, belly and tail of the tiger upside down. Keep it free: no reeds, no posts. *Middle:* **the last wagon of the goods train**, fallen from the bridge long ago: lies tilted, half under water (x 59 to 67, y 6 to 8.4, z -6.5 to -1.2), grass and birds on it. It tells why the bridge is broken. *Far:* road bridge with the tram, seen twice, once in the water.
- *Look at:* tiger above, tiger below. *Light:* pale violet water, the brightest floor of the place.

**K. Quay and warehouse, x 80 to 91, height -3. No enemy.** Quay with bollard, foot of the lift (x 81-84), then the passage through the ground floor of a brick warehouse (x 86-91, 5 high, dry).
- *Middle:* two lamps, bales, paper lanterns in a row that leads to the door. *Far*, looking back: the hind half of the tiger. *Look at:* the warm passage. Beyond the door (x 91 to 97) build the next lane: wet stones, three lanterns, a rusty roof. So the last picture says: more of the old town, this way.
- In the normal room the lift is dark: no lamp, no arrow. Whoever stands still on it for half a second is carried up all the same; from the arm one simply leaps again.

## 4. Everything she can stand on, and what real thing it is
| x | height | what | held by |
|---|---|---|---|
| 0-57 | 0, -1, 0 | street, lane, yard: stone slabs | the dam |
| 34-38 boards | 2 | tin roof of the lantern maker's stall | its posts |
| 49-52 | 2 | crates under a tarpaulin, y -1.4 to 1.2 | ground |
| 52-55 | 4 | container on two pallets, y -1.4 to 1.4 | ground |
| 46-52 slope of boards | 4 to 7 | gangway, planks 1.8 deep (y -1.2 to 0.6), 0.2 thick | container and edge of the roof, two iron hooks |
| 27-46, 1 thick | 7 | roof of the lane; x 27-29 only to y 2, x 29-46 to y 8.5 | wall y 7, posts |
| 39-43 boards | 9 | roof of the pigeon loft | the loft |
| 31-37 | 7 to 10 | steep tin roof, y -1.5 to 2 | attic |
| 27-31 | 10 | flat top of the attic, y -1.5 to 2 | gable house |
| 27-29 | 12 | brick chimney with a plate, y -1.4 to 1.8 | attic |
| 26-27 | 5 to 14 | gable wall, y -1.5 to 1.6 (no deeper, or it shows in the first picture) | the house below |
| 21-27, 1 thick | 15 | the island of track, y -1.5 to 2.6 | gable wall and a slanted steel brace from (26, z 10.6) to (21.6, z 13.8) |
| 21-22 | 17 | buffer stop of old sleepers | track |
| 31-59, 1 thick | 15 | the long track, a steel girder, y -1.5 to 1.6 (narrow, so that the tiger's face stays free from the roofs) | pillar x 31.4-32.8, y 4.2 to 5.4 with a head z 13 to 13.8; steel leg x 55-57; slanted braces at both |
| 39-47 | 16 | flat goods wagon | wheels on rails, rusted fast |
| 42-45 boards | 18 | its load: a crate with a tarpaulin, y 0.5 to 1.3 | wagon |
| 55-57 | up to 15 | steel leg: four riveted posts (y -1.5 to -0.9 and 1.7 to 2.3) with crossed bars, on a stone foot up to z 0. **One must see the tiger through it.** Solid for her all the same, so a gate and wire mesh fill it up to z 6, crossed bars above | foot in the canal |
| 57-76 | -5 | stone bed of the canal, y -1.5 to 3 | ground |
| 76-80 | -5 to -3 | slipway for boats, y -1.5 to 4.5 | ground |
| 80-91 | -3 | quay, passage | ground |
| 68-71 boards | 18 | wooden end of the loading arm | the arm |
| 71-81, 1 thick | 18 | loading arm, y -1.4 to 2 | goods tower x 80.6-84.4: two rust-red front rails (y 1.6-2.2), two dark back rails (y 4-4.4), up to z 23 |
| 81-84 | -3 to 18 | lift, open platform with a yellow edge and a low back frame | the tower. Its shaft is empty from y -1.5 to 1.6 |
| 86-91 | from 2 up | warehouse wall over the passage | ground |

Nothing else gets a pale rim. Put no further thing to stand on: on the track x 48 to 59 (from a box there one could reach the arm), on the arm, on the quay, on the street.

## 5. The hologram, the projector, the cat
**Tiger**: `S.hologram("tiger", "tiger", x=35.1, y=70, z=11.0, high=23, "green")`. About 60 wide (x 5 to 65), 0.19 as large in the picture: 4.3 cells high there. Walks to the left. Its near forepaw stands on the tower with the android (y 68, top z 11.2), the other one on the lit green bridge (y 70, top 11.4), the hind legs behind the towers x 28 to 52 (y 62, tops z 18 to 20). In the turned room it walks to the right, the same way as she.
It fades at noon and in the morning to a third of its strength, never quite out.

| from | what she sees |
|---|---|
| street x 0-20 | whole, over the gap and the shop roof |
| lane | hidden. Only a green shimmer at the left end, and the one green lantern. A rest for the eyes |
| yard, on the ground | its tail |
| container and gangway, height 4 to 7 | **whole**, she walks towards it |
| roofs, height 7 | from the paws to just over the eyes; the back is behind the railway |
| tin roof, x 33 | head and chest in the hole |
| chimney, x 28, height 12 | whole, and the cat exactly under its head |
| track, height 15 | **whole, eye to eye**, all the way from x 22 to 59 |
| leap | first behind the edge, then free, without its nose from x 64 to 67 on |
| canal, x 72 | body and tail above, paws, belly and tail again in the water in front of her |
| quay | hind half |
| turned: lift | comes level with her from above |
| turned: buffer stop | whole, a little below her eyes, the cat behind her |

**How near she comes**: never nearer than 60 cells to the tiger itself. The near thing is its source: she climbs through its green light at x 27 to 33 and stands one step before the cat.
**Projector**: a dead film projector of the old open-air cinema, x 25.5-26.7, y 1.4 to 2.6, z 15 to 17.2, grey-green, warm lamp slits; its side is broken open, there the green light spills out to the right and down through the hole.
**Plate**: low box x 22.4-25.2, y 1.5 to 2.6, z 15 to 15.7, frosted glass lit from below. It is warm: that is why the cat stands there. Over it a soft green cone, 3 cells high (x 22 to 25.6, y 2.2, very faint). **No big rays up into the sky**: in my box views they looked like dirt on the picture and would show in the opening.
**Cat**: `S.figure("cat", "tiger", x=23.8, y=1.9, z=15.7, high=0.75, rows={fur ...})`, about 2 long, an old orange tomcat. The same drawing as the tiger, so head and tail move in the same moment. No rings on it. It looks at the pigeons at x 22 to 23.
**Trail**: three posters "lost cat" (cream paper, the cat's head, no words): beside the right shutter x 26.6, y 2.55, z 1.2; on the pillar in the lane x 32.1, y 4.15, z 0.6; on the gable x 26.5, y -1.52, z 9. And the torn one on the rug.

## 6. People, birds, trains, aircraft, water
- **People**: cook (two poses, y 2.8); lantern maker at his stall (sits, two poses, x 36, y 2.4, new figure `lantern_maker`); a shadow behind the curtain (x 40.8, y 6.95); dark heads in the tram. Nobody else: it is a tired street, not a market.
- **Birds** (12 flocks, in the room file): street x 9.5 and 14; lane 29; stall roof 36.4; roof 44.4; loft 40; island 23; track 33; load 43.6; **broken end 57.2, seven birds that show the leap**; arm 74; canal 69.
- **Tram** on the road bridge (y 30.5, z -1.7 to 0.2, 14 long, 9 lit windows): `goes=(214, 0, 36, 10, 9)` from x -62. In the first picture it comes into the gap after some three seconds.
- **Aircraft**: one small one with two lamps, y 78, from x 130, z 44, `goes=(-190, 5, 55, 25, 10)`. Seen only from the track and the arm.
- **Water**: `S.pool(57, 80, -4.8, 75)`. She stands in it 0.2 deep at x 57 to 76. Behind the dam (x -20 to 57, y 12 to 75) there must be water or haze too, at z -4.8: she looks down on it from the roofs, the track and in the turned leap. Try the pool from x -20 on, with the dam standing in it. If the game does not like that: a flat strip in the colour of the haze.
- **Dry**: `S.dry(27, 46, 6.9, -8, 8.5)`, `S.dry(31, 46, 13.8, -1.5, 1.6)`, `S.dry(86, 91, 2.0, -8, 9)`. Drops fall from the roof edge at x 46 and through the hole. Weather 0: it has just stopped raining, all floors outside are wet.

## 7. Signs, arrows, writing
Red marks are things people hung up or painted, one every 8 to 10 cells, and only along the way: lanterns, arrow, cloth, chain, sign. No red line on the first 25 cells.
| where | normal (`when=1`) | turned (`when=2`) |
|---|---|---|
| lane, hanging plate from the front beam, x 41, y 0.6, z 3.6-4.8 | arrow right | arrow to the street |
| yard wall, y 7.9, x 48.8-53, z 0.8-6 | big red arrow: up, bent to the roof | the same line, other way: down from the roof, to the lane |
| chimney front, x 27.2-28.8, z 10.2-11.8 | pale arrow up | pale arrow up (whoever fell into the hole must get out) |
| wagon's side, x 40-42.5, y -1.32, z 15.4-15.9 | red arrow to the broken end | red arrow to the cat |
| buffer stop, post at x 21.5, y 1.0 | round red stop disc, z 17.2-18.6 | **red cloth with the bowl and an arrow down** (x 19.5-21.3, z 16.2-18.4) and the **string of 15 lanterns** down to the street |
| under the arm, x 72-73.6, y 1, z 9.6-16.4 | ボート upright, arrow down under it | ボート, no arrow |
| end of the arm, x 69.4, y 0.9 | red hoist chain with block and hook, z 17.7 down to -3.2 | the same |
| goods tower, front, x 84.6-85.8, y 1.5, z -0.6 to 1.4 | nothing, lift dark | green lamp and arrow up, lift lit |
| over the passage, x 86.8-89.8, z 2.5-3.8 | B 2 | B 2 |
| shop sign, cloth, ring | `reads=1` | `reads=1` |

**String of lanterns** (`when=2`): from the post (x 21, z 17.7) in a hanging line z = 4.7 + 13 * ((x - 9.4) / 11.6)^2 to the roof corner over the green shutter (x 9.4), y 1.2 to 1.7, each 0.55 wide. It leaves the tiger's face free in the last picture.
Kit letters are enough (ボ, ー upright, ト, B, 2). The noodle stand, the shop and the posters have pictures, no words.

## 8. The turned room
She comes out of the warehouse; everything is mirrored. Six enemies on the way, seven on the side loop.
| | x' | x | height | what |
|---|---|---|---|---|
| 1 | 0-5 | 91-86 | -3 | passage. Ahead: quay, water, sunken wagon, hind half of the tiger |
| 2 | 7-10 | 84-81 | -3 to 18 | **lift**, 21 cells, 2 s, lit, arrow up. The tiger comes level |
| 3 | 10-23 | 81-68 | 18 | loading arm. The other end of the bridge shows at the lower edge of the picture, 9 cells across and 3 down |
| 4 | 23-32 | 68-59 | | **leap over the broken bridge**: two jumps, 97 to 99 % of all tries land on the track. With one jump or none she falls into the canal: nothing lost, slipway, lift, again |
| 5 | 32-60 | 59-31 | 15 | the track, wagon, the tiger walks beside her |
| 6 | 60-64 | 31-27 | | hole, one held jump. Who falls: chimney and up again, or down over roofs, gangway, yard, lane (the side loop) |
| 7 | 64-70 | 27-21 | 15, 17 | the cat; hop up on the buffer stop: a springboard with a red cloth |
| 8 | 70 to 82 | 21 to 9.4 | 17 to 0 | **the long leap**, 1.2 s, along the string of lanterns down into the owner's picture. Running x 9.4 (before the green shutter), one jump x 7.1, two jumps x 3.2, straight down x 20.3. All of it level street, no enemy |
| 9 | 82-91 | 9.4-0 | 0 | past the noodle stand, door |

She cannot see the street from the edge (the picture shows 3.5 cells below her). The cloth, the lanterns going down, the steam and the warm light on the lowest lanterns tell her. The canal is a dead end there, 23 cells long, with the locked gate at its end: no lamp, no arrow, nothing red in it, so that it does not call her.

## 9. Enemies
13 spots, none in the first picture, in the yard, by the cat, on the broken end, in the canal, on the quay, or on the arm (it cannot be reached in the normal room): street 24; lane 32, 40.5; stall roof 36; roof 40.6; loft 41.5; drones 38 (z 11), 35 and 50 (z 20); track 37.4, 49.6; wagon 45.9; load 43.5.

## 10. What must not go wrong
1. **The first picture.** Build it first, lay it beside the owner's, then go on. Tiger, gap, stand, shutter, shop sign, hand, railway line.
2. **The gap** stays open: nothing between y 3.2 and y 30 from x 9 to 16, and no part of island, brace, gable or attic may show at the right upper corner. Their depths in chapter 4 are chosen for that.
3. **The far railway ends at x 13** and the island begins at x 21. If anything joins them, one thinks one can walk on.
4. **The steel leg is see-through**, the long track is only 3.1 deep. Otherwise the tiger is hidden just when it counts.
5. **The gangway** is the turn. It must be the best lit thing of the yard, pale planks, and nothing may stand in front of it.
6. **Arm 3 higher and 9 away, its last 3 cells boards.** Do not change one of the three alone: nearer or solid, and players in the normal room get onto it and miss the leap; farther, and the turned room does not work. After any change run `check.sh`.
7. **The tiger in the water** has not been seen in the game with a hologram. If it does not show: a second, upside-down copy under the water, z' = -9.6 - z, a third as strong.
8. **Towers at y 60 to 68** must not hide the tiger's face from any height. Highest tops: 11.2 (x 5-18), 20 (x 28-52).
9. **The door on the left**: if another room comes before this one, the game's thick wall covers x 0 to 2.3 and hides part of the noodle stand. As the first place of the district it should be the first room of the run.
10. **The light sheet through the hole** passes in front of her: faint (alpha 0.12 at most), or one cannot see the jump.
11. No red, no lamp and no arrow on what is not the way: dark lift in the normal room, dark canal in the turned one.
12. Tones: near-black (underside of the railway and lane roof, stone below), warm middle (plaster, rust, wood), pale (sky, water). One green light. Rows of the area first (`floor`, `lip`, `wall`, `pane_lit` ...), then about 12 of our own: `oldtown_plaster`, `_plaster_wet`, `_rust`, `_rust_light`, `_shutter`, `_moss`, `_cloth`, `_lantern`, `_fur`, `_fur_dark`, `_fur_light`, `_glow`. Holograms `green_*`, `amber_*`.
Order of building: 1 ground, stone, pool, tiger, sky: opening and mirror. 2 the first 25 cells. 3 railway, island, track, leg. 4 lane. 5 yard with gangway. 6 roofs, attic, cat, projector, light. 7 wagon, broken end, arm, tower, lift. 8 canal, quay, warehouse. 9 signs both ways round. 10 wear, moss, drips.
Figures there or in work: `tiger`, `kai`, `arm`, `hand`, `bowl`, `android`, `android_small`, `cook`. Still to draw: `lantern_maker`, `cat_poster`, the painted green lantern, tram, projector.

## 11. What was changed against the architect's plan
Kept: the dead railway, the locked gate, the hole, the cat that is the tiger, the 20-cell leap, the lift, the long leap into the first picture.
| found | repaired |
|---|---|
| First turn was a jump backwards from the freight, 4 across and 3 up, that one had to guess | a gangway: one walks up, towards the tiger |
| The left end of the track ran on visibly but could not be walked on, and one hop led back to the start | track broken at both ends, an island; buffer stop 2 high. No jump from the chimney ends on the street (92 % by the cat, the rest back on the chimney) |
| 9 % of double jumps off the bridge landed on the arm and missed the leap | arm 3 higher, 9 away, end of boards: 0 % |
| Turned: the arm was 5 higher than the bridge, the landing was under the picture | 3 lower: it shows. The lift is 21 instead of 23 cells |
| A solid stone pier stood before the tiger during the leap | see-through steel leg, set back 2 cells from the edge |
| Most leaps with a jump ended on the slipway, not in the water | canal 19 wide |
| Turned: the lit street was said to be seen from the edge. It is not | the string of lanterns shows the way down |
| Two enemies stood in the first picture, one under the landing | none |
| The street ran on to y 10 in the gap; tiger 2 cells too low or roofs too high; gable at the picture's edge | chapter 2 |
| Wide rays from the cat to the tiger | gone, only plate, cone and the sheet through the hole |
| Plain canal | the fallen wagon, the red chain |

## 12. Not checked
How it looks painted; the real camera (it runs up to 3.6 cells ahead of her, the box views do not); water and hologram together; the light sheet in front of her. Her dodge and the moves of single weapons at the broken bridge (`gap.js` knows only running and jumping). The ground was played in the real game with borrowed scenery and without pictures (end of `checks.txt`).
