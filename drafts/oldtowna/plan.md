# oldtown, first place: the street under the dead railway

A street of old houses on a stone dam between two waters, under a goods branch of the elevated railway that nobody uses any more.
The street ends at a locked gate in the bridge pier. The freight that piled up there is the way up: back over the roofs of the covered lane, up through a hole in the track, then right along the track, at eye level with the tiger, to where the bridge is broken. She leaps 20 cells down into the old canal.
On the track she finds out what the giant tiger is: a stray cat that stands in front of an old projector and stalks pigeons.

Status: plan, not built. `oldtowna` is only the name of this planning copy; the real room is `oldtown_01`, scenery `art/blender/oldtown.py` (DISTRICTS, chapter 3).
Files: `plan.py` makes the ground (`REPO=<copy> python3 plan.py`), `check.sh` runs all checks, `checks.txt` is its answer, `leaps.js` + `leaps.json` say where she comes down, `gap.js` is the sweep that chose the broken bridge, `way.txt` spots for pictures, `views.py` rough box views with the numbers of this plan. Pictures in `SW/out/oldtowna/`: `map.png`, `map_turned.png`, `opening.png` (owner's picture and ours side by side), `views.png`, `views_turned.png`.
Numbers: x from the left, heights z over the street, depth y into the picture. Grid row = 25 - height. Width 91, 35 rows. In the turned room x' = 91 - x.

## 0. Why this one
**Truth.** A dam street with houses only on one side of the way, open water in front and behind. The goods branch once brought freight to a tower at the canal; a lift took it down to boats. The bridge fell, the branch died, people roofed the lane under it, put a pigeon loft on the roof, and freight still gets dumped at the gate that is never opened. Three things turn the way round, all of them real: the locked gate (up and back), the end of the roof at the gable (up through the hole), the broken bridge (down).
**Adventure.** (1) The leap: 20 cells, 1.33 s, from the broken track into the canal, over the tiger's mirror image. (2) In the light: she climbs through the hole into the projector's green rays and stands at eye level with the tiger. (3) The tiger is a cat. It moves in step with the giant one, because it is the same figure.
**The other sketch** (`sketch_b.py`, `pics/sketch_b.png`): the street ends at a bath house, up in its boiler hoist, back over drying roofs, leap through the glass roof into the bath. Not taken: half the way is indoors without the tiger, the leap ends in a room she has already crossed, and it is too close to the fountain of the store.

## 1. The way (normal room), about 170 cells
| | x | height | what |
|---|---|---|---|
| 1 | 0-23 | 0 | the owner's picture: street, level, nothing to climb |
| 2 | 23-26 | 0 to -1 | short paved ramp (`>>>`) down into the covered lane |
| 3 | 26-43 | -1 | covered lane, dry, 7 high. Lantern maker's stall x 33-37 |
| 4 | 43-46 | -1 to 0 | ramp up, out into the open |
| 5 | 46-57 | 0, 2, 4 | goods yard. Freight 2 high (x 50-53), 4 high (x 53-57), locked gate in the pier. **First turn** |
| 6 | 53 to 49 | 4 to 7 | jump back to the edge of the roof: 4 across, 3 up, one held jump lands at x 48.6 |
| 7 | 49-37 | 7 | roof of the lane, under the railway. Pigeon loft x 40-44 |
| 8 | 37-31 | 7 to 10 | steep tin roof (`<<`) |
| 9 | 31-27 | 10, 12 | flat top of the attic, brick block x 27-29 under the hole in the track |
| 10 | 27 or 31 | 12 to 15 | up through the hole: 3 up, left to the cat or right to the track. **Second turn** |
| 11 | 27-20 | 15 | left piece of track: cat, projector, stop block x 20-21 (16) |
| 12 | 27-31 | hole | 4 wide, one held jump lands at x 32.2. Who falls lands on brick or attic and hops up again |
| 13 | 31-60 | 15, wagon 16 | the track, flat goods wagon x 40-48, its load 18 |
| 14 | 60 to 73 | 15 to -5 | **the leap.** Run off with the key held: x 73.5, 1.33 s. One held jump: x 76, 1.65 s. Let go at once: x 60.8. All safe |
| 15 | 60-73 | -5 | old canal, ankle deep |
| 16 | 73-79 | -5 to -3 | slipway for boats |
| 17 | 79-91 | -3 | quay, foot of the lift x 79-82, passage through the warehouse x 86-91, door |

No stairs. Everything she climbs is freight, a roof, a brick block or a ramp.
Whoever reaches the loading arm (height 20) with two perfect jumps, 9 % of tries, only gets the view and the shaft of the lift down to the quay. Nothing is lost.

## 2. Everything she can stand on, and what holds it
| x | height | what | held by |
|---|---|---|---|
| 0-57 | 0, -1, 0 | street, lane, yard: old stone slabs, wet | the dam, stone wall down into the water |
| 33-37, boards | 2 | tin roof of the lantern maker's stall | its posts |
| 50-53, solid | 2 | crates under a tarpaulin, y -1.4 to 1.2 | ground |
| 53-57, solid | 4 | two flat crates and a worn steel container, y -1.4 to 1.4 | ground |
| 27-49, solid, 1 thick | 7 | roof of the covered lane: sheet on beams. x 26-33 only to y 4.9, x 33-49 to y 8.5 | lane wall y 7, posts at y -1.2 at x 27.5, 38, 48.5 (thin, dark) |
| 40-44, boards | 9 | pigeon loft, wood and wire, y 0.6 to 3 | the roof |
| 31-37, solid | 7 to 10 | steep tin roof, y -1.5 to 4 | attic |
| 27-31, solid | 10 | flat top of the attic, y -1.5 to 4 | gable house |
| 27-29, solid | 12 | brick block, old chimney with a plate over it, y -1.4 to 3 | attic |
| 26-27, solid | 5 to 14 | gable wall. Closes the corner, carries the left piece of track | the house below, y -1.5 to 4 |
| 20-27, solid, 1 thick | 15 | left piece of the track | gable, and the railway goes on behind |
| 20-21, solid | 16 | stop block of old sleepers, y -0.2 to 1.6 | track |
| 31-60, solid, 1 thick | 15 | the straight track | pillar x 31.4-32.8 (y 4.2 to 5.4, crosshead z 13 to 13.8), pier |
| 40-48, solid | 16 | flat goods wagon, brakes rusted fast | wheels, on rails |
| 43-46, boards | 18 | its load: a crate with a tarpaulin | wagon |
| 57-60, solid | 15 | bridge pier, stone, y -1.5 to 2.4 only (so that one sees the tiger past it) | goes down into the canal |
| 60-73 | -5 | stone bed of the canal, y -1.5 to 3, water over it | ground |
| 73-91 | -5 to -3 | slipway and quay, y -1.5 to 4.5 | ground |
| 67-79, solid, 1 thick | 20 | loading arm of the goods tower, y -1.4 to 2 | the tower x 78.6-82.4: two rust-red front rails y 1.6-2.2, two dark back rails y 4-4.4, up to z 25 |
| 79-82 | -3 to 20 | lift, open platform with yellow edge | the tower. Its shaft stays empty at y -1.5 to 1.6 |
| 86-91 | 2 and up | warehouse over the passage: wall | ground |

Nothing else gets a pale rim. **In the first 23 cells nothing at all may look as if one could stand on it**: awnings and roofs there begin at y 1 or deeper and get no rim. Do not put a thing to stand on: on the street x 0-26; on the track x 49-60 (from there one could reach the arm easily); on the quay.

## 3. The opening: the owner's picture, thing by thing
The camera stands still here (x up to 11.55). All boxes come from `where.py`, which takes what is over the floor 0.83 as large round its own middle.
| thing | y | x | z | note |
|---|---|---|---|---|
| noodle stand, opening | 2 | -0.8 to 3.2 | 0 to 3.6 | warm inside, back wall y 3.6 |
| counter, with pot, bowls, chopsticks | 1.4 | -0.2 to 3.5 | 0 to 1.0 | steam from the pot, the only thing that moves near us |
| three stools | 1 | 0.3 to 3.0 | 0 to 0.7 | |
| red cloth with the bowl | 1.8 | 0.2 to 3.4 | 2.3 to 3.3 | figure `bowl`, `reads=1` |
| two red lanterns | 1.2 | -0.5 to 0.2, 3.3 to 4.0 | 2.2 to 3.4 | |
| tube lamp | 2 | 0.7 to 2.3 | 3.6 | |
| cook | 3 | 0.3 to 1.2 | 0.9 to 2.0 | new figure, two poses are enough |
| awning of the stand | 1 | -0.3 to 3.7 | 4.0 to 4.5 | rusty sheet, scenery |
| green shutter | 2.5 | 4.0 to 8.0 | 0 to 3.2 | rust stains |
| tin roof over it | 1.5 | 4.4 to 9.4 | 4.0 to 4.3 | |
| parapet over it | 3 | 5.6 to 9.3 | 4.4 to 4.9 | |
| wall of the upper floor | 4 | -2.3 to 3.6 | 4.7 to 6.1 | stained plaster, dark window x 1.2-2.9, z 5.2-6.0 |
| upper tin roof | 3.5 | -1.9 to 4.2 | 6.0 to 6.3 | |
| roof block | 6 | -3.9 to 0 | 6.8 to 7.6 | |
| air conditioner | 3 | 4.0 to 5.1 | 4.7 to 5.5 | pipes from it to the left and down |
| end of the left house | 2.5 | 8.5 to 9.5 | 0 to 4.2 | pipes, two bins |
| **gap with the city** | 20 | 8.3 to 17.4 | | nothing nearer than y 25 in it. The street's back edge is a low kerb |
| road bridge | 30 | the whole width of the room | -3.2 to -1.7 | piers down to the water; a lit tram runs over it (`goes`) |
| android screen, violet | 60, on a tower | 10.0 to 15.9 | -10 to 11.8 | new figure `android`; tower behind it y 60.1, x 4.6 to 18, top 12 |
| small pink screen | 60 | 23.2 to 25.6 | -4.6 to 3.1 | the same figure, small; just cut by the limb shop, as in the picture |
| **tiger** | 64 | 6 to 60.6 | paw 11.1, back 32.5 | chapter 4 |
| ring with the sign | 30 | -8.9 to -3.1 | 11.7 to 18.3 | hologram `kai`, amber, `reads=1` |
| railway | see chapter 5 | | 13.8 to 15 | |
| limb shop, wall | 2.6 | 15.9 to 24.1 | 0 to 4.9 | plaster with holes, moss at the foot, pipes at x 15.9-16.4 |
| shop front | 2.5 | 18.1 to 23.1 | 0 to 3.3 | |
| sign with the arm | 2.3 | 18.3 to 22.7 | 3.5 to 4.6 | figure `arm`, dark red on cream |
| window with the hand | 2.5 | 18.5 to 20.5 | 0.7 to 2.9 | hand y 3.2, x 19.4-20.2, z 0.7-2.3, figure `hand`, glowing |
| old green computer | 3 | 22.2 to 23.4 | 0.7 to 2.0 | |
| right shutter | 2.5 | 24.4 to 25.8 | 0 to 3.2 | first lost-cat poster beside it, x 24.0, outside the first picture |
| tin roof of the shop | 1.5 | 15.6 to 24.5 | 4.8 to 5.3 | |
| attic on it | 4 | 19.9 to 22.8 | 5.5 to 6.1 | |
| upper storey | 5 | 22.8 to 26.3 | 5.7 to 7.5 | |
| street front | -1.5 | | 0 to -5 | old stone, moss on the edge; drain at x 3.6-4.4 and x 21-22.4, z -0.9; rusty pipe from x 15 to the right, z -1.3. Water from z -4.8 |

She can stand on: the street. All the rest is scenery. The first enemies stand at x 16 and 20.5, at the right edge of the picture; if the owner's picture is to be quite empty, take x 20.5 only.
`pics/opening.png` shows both side by side. Three wanted differences: everything over the floor is smaller (she is 17 % high here), the tiger is 10 % larger than `where.py` says and stands 1.8 lower (then the paws come down on the tower in the gap, as in the owner's picture, and it is whole from the roofs too), and below the street one sees 3.6 cells of the old stone wall. Water shows nowhere in this picture, as in the owner's.

## 4. The landmark: tiger, projector, cat
**Tiger**: `S.hologram("tiger", "tiger", x=33.3, y=64, z=11.1, high=21.3, "green", reads=0)`, box x 6 to 60.6, z 11 to 32.7. Front paws on the tower with the android screen (top 12), hind feet behind and between the towers x 24-38, z up to 17, y 62. Looks left. What she sees of it, from `views.py`:
| from | what shows |
|---|---|
| street x 0-20 | whole, over the gap and the roof of the limb shop |
| lane | only green light under the back edge of the roof and in the puddles: a rest for the eyes |
| freight, x 55, height 4 | whole, in a frame of roof, railway and pier: this picture says "up there" |
| roofs, x 45-41, height 7 | face, chest and paws, its back behind the railway; at x 41 and further left the pillar crosses the face |
| attic, x 29, height 10 | its back above the track, its paws below it, the head exactly behind the projector |
| track, x 22-59, height 15 | whole and free, its eye a little over hers. The nearest one |
| fall, x 60-73 | goes up past her, first the head, then the belly |
| canal, x 65-73, height -5 | hind half up in the sky, paws and tail again in the water below her |
| quay, x 80 | hind half |

**Projector**: a dead film projector of the old open-air cinema, big as a wardrobe, grey-green, x 25.0-26.4, y 1.6 to 3.0, z 15 to 17.4, warm lamp slits in its side, a rug and a food bowl beside it. It throws its light to the LEFT on a frosted plate and from there out over the city.
**Plate**: low dark box x 21.8-24.8, y 1.8 to 3.2, z 15 to 15.9, lit green from below.
**Cat**: `S.figure("cat", "tiger", x=23.3, y=1.9, z=15.95, high=0.75, rows=orange fur)`, about 2 long: a big old tomcat. The same figure as the tiger, so head and tail move in the same moment, for nothing. Whiskers and stripes stay; the rings of light must not be drawn on it.
**Rays**: a flat see-through pyramid from the cat (23.3, 2.5, 16.5) to the outline of the tiger, 5 or 6 faces, alpha 0.06 to 0.1 each, behind her. In front of her only one: `front=True`, x 24 to 31, z 10 to 17, a slanted green sheet that falls down through the hole on attic and brick. She is green for a moment when she climbs up.
**Pigeons** at x 21.6 on the track (birds in the room file): the cat stalks them. When she comes they fly, the cat does not care.
**The trail**: posters "lost cat", cream paper with the head of the cat (new small figure `cat_poster`, no writing needed): x 24.0 beside the shutter; x 31.9 on the pillar in the lane, z 1; x 49.4 in the yard, z 1.5; x 26.5 on the front of the gable, z 9; and a torn one lies on the rug beside the projector.

## 5. The railway
One narrow deck, 1.2 thick, z 13.8 to 15. Front edge: y = -1.5 for x > 26.5; from there an arc of radius 18 to x 16.7 (y 1.4); left of it straight, 0.65 deeper per cell. Width 3.6 at the right, 4.3 at the left. So the first picture shows it running from the far left to over her head, leaving the picture's top at 0.27 (front edge) and 0.42 (back edge), as in the owner's picture.
- Left of x 20 a parapet 0.9 high with small amber slits; on the piece she walks no parapet, a rim instead.
- Amber lamps in the underside, every 5 cells, the last one over x 27; dead ones to the right of it.
- Thick pillar at the left: x -12 to -9.3, y 24.5 to 27, crosshead x -13.2 to -8.4, z 12.6 to 13.8.
- Hole x 27-31: only the front two thirds are gone. At y 1 to 2.1 a strip of deck still runs through, with one bent rail. So the railway stays one line.
- Two rails (y -0.3 and 1.1), sleepers, weeds and pools between them. Rails at the broken end x 60: bent down 1.5 cells over the edge.
- From x 60 on nothing stands before the arm; the other half of the bridge is gone. One stump of a pier in the canal behind, x 69-71, y 14, top -2, tells that there was more.

## 6. Picture by picture (normal room)
1. **x 0-20, street, 0.** The owner's picture (chapter 3). One thing: the tiger. Near: moss edge, wet slabs with warm lights in them. Middle: stand, shutter, limb shop. Far: gap, bridge, towers. Light: stand and shop window are warm, the rest lies in the violet dusk; hard shadow of the railway across the shutter from upper left.
2. **x 23-43, covered lane, -1.** One thing: the lantern maker's stall, seven or eight red lanterns of different size hanging on it (x 32 to 41, y 1.2 to 1.9, z 2.6 to 4.2), three of them painted with a small tiger. Near: the dark front beam of the roof, thin posts. Middle: wall y 7, two closed green shutters (x 30-33.4, x 45-48.4), one lit doorway with a curtain (x 38.5-41.9). Calm and flat behind the fights: wall in one brown, no shelves. Far: only at the left end the gap, and a green glow. Light: from the lanterns, pools on the floor under each, ceiling near-black; at x 43 a hard edge where the violet daylight begins. Dry floor, so the calm after the wet.
3. **x 46-57, goods yard, 0.** One thing: a red arrow, 4 cells high, painted on the plaster wall y 8 (x 49-55, top 5.5): up, then bent to the left. Near: freight. Middle: the wall, on the left face of the pier the locked gate (y -0.9 to 2.6, z 4 to 8, two leaves, chain, one lamp over it; it is above the freight, so one sees what the freight waits for). Far: tail of the tiger over the roof, sky. On the freight, looking left: the whole tiger framed. Light: lamp over the gate, a cone on the crates. No enemy here: she has to find the way.
4. **x 49-37, roofs, 7.** One thing: the tiger's face under the edge of the railway. Near: rim and rusty sheet. Middle: pigeon loft with one lit bulb, a row of washing (x 45.5-48, y 4). Far: sky, towers. Above her the near-black underside with dead lamps. Behind the fight x 41-48 the sky is empty. Light: green from the back left, so everything on the roof has a green upper left edge and a hard shadow to the right.
5. **x 37-27, tin roof and attic, 7 to 12.** One thing: the light that falls through the hole. Near: the slope, worn pale strip where people walk. Middle: the second painted arrow, up through the hole, on the front of the brick block (x 27.2-28.8, z 10.2-11.8), pale, because red is lost on brick. Far: the tiger's back above, its paws below the track; cat and projector already at the left above. Light: green, slanting down from the upper left, a bright patch on attic and brick.
6. **x 20-27, by the cat, 15.** One thing: the cat, and right over it the tiger with the same step. Near: rails, weeds, pigeons. Middle: plate, projector, rug, bowl. Far: whole tiger, amber ring, the railway bending away over the roofs of the first street. Light: everything green from below, one warm slit in the projector. No enemy on this piece: the moment is quiet.
7. **x 31-60, the track, 15.** One thing: the tiger, whole, beside her for three seconds. Near: rim, rails, pools that mirror it. Middle: nothing but the goods wagon (x 40-48). Far: city. Both fights here stand before open sky, at x 36.5 and x 53. Light: tiger from behind (she gets a green outline on the wet floor only), warm lamp on the wagon's end x 47.5.
8. **x 58-60, the broken end.** One thing: the red upright sign ボート with an arrow down under the arm, across the gap. Near: bent rails, a bar with a red lamp that lies broken. Far: canal down there with the tiger in it. No enemy from x 54 on.
9. **The fall and the canal, -5.** One thing: the mirror. The tiger goes up in the sky, its image comes up from below. Near: rings on the water. Middle: slipway with one old boat, upside down (x 74.5-77.5, y 3 to 4.3, z -4.2 to -3.2, scenery). Far: road bridge with the lit tram, twice, once in the water. Light: pale violet water, the brightest floor of the place.
10. **x 79-91, quay and warehouse, -3.** One thing: the warm passage. Near: lift platform with yellow edge, bollard. Middle: tower rails, brick wall, two lamps in the passage, bales. Far, looking back: tiger from behind. Light: warm, two cones, the end of the violet. No enemy: a rest before the door.

Speed: street and lane are 5.8 s of level running, the longest flat piece. Three things break it: ramp, stall roof with an archer, change of light at x 26 and x 43. If it still feels long when played, take 4 cells out of the lane at x 38-42, nothing hangs on them.

## 7. The turned room (she comes from the warehouse, everything mirrored)
| | x (plan) | x' | height | what |
|---|---|---|---|---|
| 1 | 91-82 | 0-9 | -3 | passage, quay. Ahead of her: water, tower, hind half of the tiger, whole street far off |
| 2 | 82-79 | 9-12 | -3 to 20 | lift, 23 cells, the city sinks, the tiger comes level |
| 3 | 79-67 | 12-24 | 20 | loading arm. The way right is the quay's end and deep view: arrow up on the lift (`when=2`) |
| 4 | 67-60 | 24-31 | 20 to 15 | first leap over the broken bridge: 7 across, 5 down. One held jump lands at x 58.4, 100 % of tries. Who only runs falls into the canal and takes the lift again |
| 5 | 60-31 | 31-60 | 15 | track, wagon, the tiger walks the same way as she |
| 6 | 31-27 | 60-64 | hole | 4 wide, one held jump lands at x 25.6. Who falls stands on brick or attic: hop up again, or take roofs, yard and lane |
| 7 | 27-20 | 64-71 | 15 | cat and projector |
| 8 | 20 to 8.8 | 71 to 82 | 15 to 0 | **the long leap**, 1.13 s, off the stop block, down in front of the green shutter: into the owner's picture |
| 9 | 8.8-0 | 82-91 | 0 | past the noodle stand, door |

The leap is **seen**: from x 27 on the picture shows the edge, the railway bending away behind it, and far below the lit street. **Wanted**: a red pennant with the noodle bowl and an arrow down hangs at the edge (x 18.3-19.6, y 1.2, z 14.6 to 17, `when=2`), steam and two red lanterns below. **Safe**: run x 8.8, one jump x 6.4, two jumps x 2.4, let go at once x 19.3, all on the level street; the stop block (1 high) makes sure that nobody runs over by accident.
In the normal room the same edge is a way back to the start. There (`when=1`) a round red stop disc on a post (x 21.2, y 1.8, z 15-17) and no pennant.
Lane, yard and roofs are then a side loop with six enemies and the birds: nobody has to go there. From the lane one gets back up over the freight.

## 8. Signs and arrows
Kit letters only: カ サ パ ト ー ホ ム ゲ コ リ ボ ン バ イ ス, 1 2 3 R P A B C E F I O T U X. ー must stand upright.
| where | normal (`when=1`) | turned (`when=2`) |
|---|---|---|
| lane, hanging from the front beam, x 41, y 0.6, z 3.6-5 | pale plate, arrow right | arrow to the street |
| yard wall, y 8 | big red arrow up, bent left | the same arrow turned: down, then along the lane |
| brick block, front, z 10.2-11.8 | pale arrow up | pale arrow to the roofs |
| track, on the wagon's side, x 41-43 | red arrow to the broken end | red arrow to the cat |
| left edge | stop disc, x 21.2 | pennant with bowl and arrow down, x 18.3-19.6 |
| under the arm, x 67.6-69.2, y 1, z 11.4-18.4 | ボート upright, arrow down | ボート upright, no arrow |
| lift, on the tower's front, y 1.5, x 82.5-83.7, z -0.5 to 1.5 | none | arrow up |
| warehouse, over the passage, x 86.5-90, z 2.4-3.8 | B 2 | B 2 |
One red line guides through all of it: front edge of the lane's beam, edge of the roof, side of the track, sill of the lift. Not on the first 23 cells and not on the piece x 20-27 in the normal room.

## 9. Enemies, birds, dry, water
13 spots: street 16, 20.5; lane 30, 39.5; stall roof 35 (2); roof 43, loft 42 (9), drone 39 (11); track 36.5, 53; load 44.5 (18); drones 34.5 and 50 (20). None in the yard, by the cat, in the canal, on the quay.
12 flocks, see `plan.py`. The one at x 57.5 on the broken end (7 birds) flies up when she comes: it draws the eye to the edge. The one at x 70.5 on the water goes when she lands.
Dry in the room file: lane x 27-49; roof under the track x 31-49; passage x 86-91. Scenery: `S.dry(26, 49, 6.9, -8, 8.5); S.dry(31, 60, 14.9, -1.5, 2.1); S.dry(86, 91, 2.0, -8, 9)`. Wet all the same after the rain: street, yard, track, quay. It drips from the edge of the roof x 49 and through the hole.
`S.wide(91); S.doors(0, 91, -3); S.pool(60, 79, -4.8, 75)`. The game mirrors by a second camera under the water, so the tiger at y 64 is in it as long as the hologram is drawn on that layer. Seen from the canal its image lies in the water IN FRONT of her (y -4.6 for the paws, -10.6 for the back; the water ends at -11): keep everything in front of x 60 to 73 free, no reeds, no posts, no rail.

## 10. Depth
-1.5 front of all floors; in front of it only water. 0 she. 0.6 to 3 things on the way (stall, loft, wagon, cat). 2.5 to 10 houses of the street (one row, nothing behind it). 7 lane wall, 8 yard wall. 10 back edge of the dam. **12 to 25 only water and air.** 30 road bridge. 60 to 68 the towers that carry the tiger and the screens. 64 tiger. From 82 the far city of the area.

## 11. Colours and tones
Near-black: underside of railway and lane roof, pier in shadow, stone below the street. Warm and middle: plaster, rust, wood. Pale: sky and water. Then one green light, and red only for lanterns, arrows, sign.
Take the names of the area's palette (`floor`, `lip`, `wall`, `pane_lit` ...). Own rows, about 14: `oldtown_plaster`, `_plaster_wet`, `_rust`, `_rust_light`, `_shutter`, `_moss`, `_wood`, `_cloth_red`, `_lantern`, `_fur`, `_fur_dark`, `_fur_light`, `_beam` (rays, see-through), `_glow` (green patch on floors). Holograms: `green_*` for the tiger, `amber_*` for the ring.
At noon and in the morning the tiger is paler (alpha down to a third), lanterns and lamps stay on, the hole still gets its green patch.

## 12. New drawings
`cook` (2 poses), `android` (head and neck, two tones), `cat_poster`, lantern with painted tiger, tram (lit, dark people), the projector. `tiger`, `kai`, `arm`, `hand`, `bowl` are being made or there. No real names anywhere.

## 13. Order of building
1. Ground, stone front, pool, tiger, sky: does the opening stand, does the water mirror the tiger? 2. The first 23 cells complete, next to the owner's picture. 3. Railway with bend, hole, pillar. 4. Lane with lanterns, yard with arrow. 5. Roofs, attic. 6. Cat, projector, rays. 7. Wagon, broken end, arm, tower, lift, sign. 8. Canal, slipway, quay, warehouse. 9. Signs both ways round. 10. Wear, moss, drips.
Triangles, a guess: opening 30,000; lane 12,000; yard and roofs 10,000; railway 10,000; projector and wagon 6,000; tower and arm 5,000; canal and quay 6,000; bridge and towers 6,000.

## 14. Risks and open points
- **Mirror.** Moment 1 needs the tiger in the water. The code says it can (`place.gd`, `scenery.gd`: second camera, no limit of depth), nobody has seen it with a hologram. Look at it first. If it fails: a second, upside-down copy of the hologram under the water (z' = -9.6 - z, alpha a third).
- **The door on the left.** If another room comes before this one, the game's gate (x 0 to 2.25, 4 high, wall above it) covers the stand's upper left and part of the railway. The owner's picture is only complete when this is the first room of the run. Keep the lanterns and stools at y 1 or deeper, so they stand behind the gate.
- **Lift 23 cells** high, the brief says up to about 20. It is on the main way only in the turned room, and nobody waits for it at the top. If 23 is too long, raise the quay to 0 (longer slipway x 70-79), nothing else changes.
- **The hole gives a choice.** From the brick block one can hop right at once and miss the piece with the cat. She still sees it: at the left above from the attic, and at the left edge of the picture until x 35. Do not force it.
- **Jump freight to roof** is the only place in the normal room where she must look back. The arrow has to be seen from x 46; look at that before anything else in the yard.
- **Gable** shows at the right edge of the opening from z 5 up. Paint it as part of the limb shop's row, calm.
- **Rays** can wash out the sky. Fewer faces rather than more alpha.
- Not checked: enemies, the real camera, the real pool, how it looks painted. `views.py` only draws boxes.
