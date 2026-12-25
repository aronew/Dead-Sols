# towers: the white towers, first place. The plan to build from

Files here: `plan.py` writes `game/rooms/towers_01.json` (`bash check.sh > checks.txt` tests it: ways, skips, leaps). `way.txt`: spots for tour.sh, line 1 normal, line 2 turned.
`python3 view.py OUT.png "x,height,dir;…" [turned]` draws rough block pictures with the game's camera, `things.py` holds every number of this page as blocks.
`pics/open2.png` owner's picture over ours, `pics/n.png` the normal way, `pics/t.png` the turned way, `pics/end.png` leap and landing, `pics/small.png` the small and the big globe. The map is `SW/out/towers/map.png`.
**The sheet the owner sees: `SW/out/towers/story.png`**, each picture alone in `SW/out/towers/story/`, painted by `story/story.py` from the numbers on this page. How a thing looks: the sheet counts. Where it stands: this page counts.
The block pictures show **where things stand, not how they look**. All heights are Blender z, 0 = the deck of the owner's picture, row = 31 - height. The room is 90 wide, 39 rows. Turned room: x' = 90 - x. **All x on this page are x of the normal room.**

## 1. The idea
1. High over a hazy city two leaning towers are joined by one white bridge with a glass gallery in its belly. The bridge has a gap in the middle: each half hangs on its own tower, because the towers sway.
2. She crosses the deck, rides up the tower's foot, runs back through the gallery to the lamp, rides up **inside the light that throws the amber globe over the city**, passes the child's paper lantern it is the picture of, and runs over the bridge's back into the flight hall.
3. There the aircraft start: down their ramp at full speed, off its end, 21 cells down onto a white airfield in the sun. In the turned room the leap is another one: down through the gap of the bridge, past the globe, onto the owner's deck.

Three things people tell each other: the leap off the aircraft ramp; riding up in the light and finding that the giant globe is a child's paper lantern; falling through the bridge.

**Why the way turns.** The tower's foot is a wall, the only thing there is a lift. The lift ends in the bridge, a bridge leads across. The bridge ends at the lamp, its platform goes up to the roof. The roof is the walk to the aircraft.

| | columns | height | what | |
|---|---|---|---|---|
| 1 | 0-18 | 0 | deck 1, the owner's picture | calm |
| 2 | 18-19 | -1 | small joint with two rails, closed below. A runner does not notice it, nobody falls through | |
| 3 | 19-28 | 0 | deck 2 | fight |
| 4 | 28-38 | 0 | tall hall at the tower's foot, 12 high, portal 5 clear | |
| 5 | 34-38 | 0 to 13 | **lift 1**, out of the hall into the light | 13 cells |
| 6 | 34-21 | 13 | gallery, right arm, to the left | fight |
| 7 | 21-16 | 13 | **big joint, gallery**: 5 wide | one held jump |
| 8 | 16-8 | 13 | gallery, left arm | calm |
| 9 | 8-4 | 13 to 21 | **lift 2**, the platform in the light. Wall behind it: the way turns | 8 cells |
| 10 | 8-20 | 21 | back of the bridge, left arm, to the right | fight |
| 11 | 20-25 | 21 to 20 | **big joint, back**: 5 wide, one down | one held jump |
| 12 | 25-38 | 20, 21 from x 28, ramp x 35-38 to 22 | back of the bridge, right arm | fight |
| 13 | 38-50 | 22 | flight hall, 8 high, doors 5 high | fight |
| 14 | 50-62 | 22 to 19, level from x 59 | launch ramp 1:3 | nobody |
| 15 | 62-81 | 19 to -2 | **the leap**, 21 down, 1.4 s. Key held: lands at x 75 to 79 (one jump 77 to 79, two 81 to 83) | nobody |
| 16 | 62-90 | -2, ramp x 81-84 to -1 | sunlit airfield, taxiway up to the door | one fight, x 67 to 71, behind the landing |

About 125 cells, two turns, no stairs, no ladder. The test program runs it in 18 s without enemies, the game's own test player in 52 s with all of them.

## 2. The opening: everything in the owner's picture
**The eye.** BRIEF.md and `where.py` put her feet at 72 % of the picture. The game has them at **76 %** (`FEET` in main.gd), so its eye is 3.38 over the floor, not 2.86. All numbers here are made for the true eye with `sketch/where76.py` (`where.py` with the right number). Use that one, or things stand up to half a cell too low.
First picture: middle x 11.55, z 3.38; she stands at x 4 (the game sets her there), the owner has her at about 5. The picture does not move until x 10. It shows z -3.1 to 9.9 at y 0.
Compare with the owner's at `W=1672 H=941`, laid over each other. Whole first picture: at most 26,000 triangles.

| thing | x | depth y | height z | how |
|---|---|---|---|---|
| deck 1 | to 17.45 at the front, 18.15 at the back | -1.5 to 3.4 | 0 | large slabs, joints straight into the depth at x 7.8, 14.0, 16.3. Front: pale band **only 0.5 high**, grey line 0.2, then dark works. Two small cyan squares x 6.8 and 15.6, little marks x 9.7 and 17.0 |
| dark works | -30 to 38 | from -1.3 | -0.7 down to -12 | one wide funnel x 9 to 12, two hanging blocks x 5 and 15, else quiet |
| small joint | 17.45 to 18.75 (front), 18.15 to 20.05 (back) | | floor -1 | dark teal body, two double cyan strips x 18.0 and 18.25, z -1.4 to -4. Two dark rails across, y 0.6 and 2.6, z -0.45 |
| deck 2 | from 18.75 (front), 20.05 (back) | -1.5 to 3.6 | 0 | front dark blue-grey, one long cyan strip x 20.4 to 21.3, z -0.4. Step at its back: x 21 to 27.8, y 3.7 to 5.5, 0.35 high |
| lamps | 9.0, 15.7, 22.1 | 3.4 | 0 to 0.25 (the third on the step) | amber, 0.4 wide, each with a short glow on the floor before it. Tiny amber inlays at the corners of the slabs at the joint |
| round pool | rim: ellipse, middle -2.82, half 6.84 wide; tip x 4.0. Water: middle -1.48, half 5.08 | rim: middle -0.93, half 2.61. Water: middle -0.84, half 1.88 | **all level with the deck**, front face 0 to -0.4 | behind y -1.5 it is an inlay under thick glass one walks on; before it the rim sticks out over the deck's front. Dark water, one cyan and one amber stroke painted in. Whole in `when=1`; in `when=2` only what lies at x 2.4 and more |
| glass lobby | cylinder, middle -3.7, radius 5 | middle 8.4, front 3.4 | 0 to 10.6 | dark glass, thin bars, inside amber ring lamps (z about 7), three cyan upright strips |
| lift in it | -2.1 to -0.1 | 5.5 | 0 to 3.8 | two steel doors, **shut**, cyan bar over them. Plate with up and down x 0.3 to 0.7, z 1.7 to 2.4 |
| round canopy | disc, middle -8.33, radius 15.5: right tip x 7.2 | middle 14.0, front -1.5 | 10.63 to 12.0 | rim white with panels, underside brown-grey with joints like rays. **Cyan line**: circle middle (-9.73, y 16.7), radius 12.07. Dark inner ring: middle (-12.84, y 19.24), radius 12.35. Two amber slits |
| dark shaft on the canopy | 1 to 5.9 | 8 to 11 | 12 and up | only its foot shows over the rim |
| left far tower | foot -9.5 to 16.4 (z -6.5), -1.7 to 8.6 (z 24.5), goes on to z 38, slanted top | 36 | | glass strip (12.2-14.3, -3) to (6.1-8.6, 24.5) with groups of cyan bars; second strip (-2.6-0.7, 13.1) to (-0.8-1.0, 0.2) |
| its near leg | (-8.7 to 1.7, -6.1) up to (-3.8 to -2.2, 11.5) | 34 | | right face bright, left face in shade |
| its arc of lines | from (2.1, 3.1) and (7.3, 1.5) up to (7.8, 15.8) and (8.3, 13.3) | 35.8 | | five cyan lines, closed at the foot |
| right far tower | foot 27.2 to 49.9 (z -6.5), 36.6 to 47.7 (z 24.5), goes on to z 36 | 36 | | strip (35.3-37.5, -3.7) to (41.6-44.1, 24.5), a groove left of it |
| its waves | field (39.3, 5.0) (46.1, 8.6) (46.7, 16.8) (42.7, 15.1) | 35.8 | | two waves of about 14 thin cyan lines |
| glass tube | -1.1 to 33.2 | 31 to 34 | 6.0 to 8.8 | ribs x -0.1, 2.1, 6.4, 12.0, 16.7, 22.9, 27.9, 32.4; brackets x 2.6, 14.1, 31.6; six people 0.8 high, floor 6.7, x 5.3, 15.0, 19.6, 25.0, 25.6, 30.7, two of them walk |
| **amber globe** | middle 23.0 | 50 | middle 22.2, radius 7.27 | section 5 |
| aircraft | 31.0 to 35.1 | 50 | 15.5 | pale trail, flies slowly (`goes`), `start` so that it is at its spot in the first seconds |
| terrace house | 36.3 to 45.9 | 30 | steps at -0.8, 0.7, 2.3 | two cyan strips x 41.1 and 41.8, z 0 to 2 |
| low city | block 19.1 to 26.3, top 3.3; masts x 22.8, 34.5, 35.4, top 6 | 64 to 70 | | pale violet, terraces, a few cyan strips; behind it the area's own far city |

**What must not show in this picture:** gallery, bridge, lamp, hall. They stay out as long as nothing is lower than z 9.3 at y -1.5, 9.9 at y 0, 11.5 at y 4, 12.3 at y 6, 13.1 at y 8, and the portal stands no farther left than x 28 (at y 4 the picture ends at x 26, at y 9 at x 29.6). The gallery's floor is 12 to 13 and no deeper than y 4: **do not lower or deepen it.** The beam (section 5) must be gone by y 28.
The opening is whole only when this is the first room of a run. Later in a run the wall between two rooms covers x 0 to 2.3, and with it the lift doors.

## 3. Every stretch as a picture
Rules for all: white stone lit from the right, every left face in one flat blue-grey shade. White stone, dark glass and cyan lines belong to the houses. **Small amber lamps belong to the way and stand nowhere else**: one every 6.6 cells along its back edge, every 3 cells before a leap. Runway lights are cyan-white for that reason. No red anywhere except on her.

1. **x 3-12, the owner's picture.** ONE thing: the globe.
2. **x 19-30, deck 2.** Near: nothing. Middle: the white portal (x 28 to 30, z 5 to 12) with a cyan line under its beam, legs at y 3.5, and through it the warm hall. Behind the beam a side wall (x 29.6 to 30, z 5 to 12) runs back to y 9, so that no sky shows over the hall. Far: tube and globe. ONE thing: the lit hall. One hard shadow, the bridge's, a band over the floor x 22 to 26. Calm behind the fight.
3. **x 30-38, hall (inside).** 12 high, back wall y 9, pale and warm, ceiling (z 12) near-black with one long lamp. ONE thing: an **old aircraft hanging from the ceiling**, x 30 to 37, z 7 to 9.5, y 5: the lift takes her past it at eye level. A long low desk x 31 to 36, y 7, a bench, a patch of sun from the left on wall and floor. Right: the lift, glass and white.
4. **Ride 1, x 34-38.** ONE thing: stepping out of the warm hall into the light, the globe over the gallery's rail. The tower's face on the right (front y -1.4) must not be a blank wall: a leaning band of dark glass from x 39.4-44.6 (z 0.8) to 43.8-49 (z 20.4), in it three lit storeys 2.6 high at z 1.6, 7.6 and 14.4 with people behind the glass, a cyan bar between storeys, waves of thin cyan lines x 47.6 to 51.6, z 5 to 14. At z 16 a big cyan arrow to the left.
5. **x 34-21, gallery, right arm (dry, 6 clear).** Near: nothing. Middle: glass at y 4, a rib every 4 cells that bends over into the ceiling, a rail 1.1 high, slanted rib shadows over the floor. Far: the owner's tube, now below her, and the towers. ONE thing: the globe, over her head behind the glass.
6. **x 21-16, big joint.** Both ends are **cut faces, dark teal with two cyan strips**, exactly like the small joint in the owner's picture, leaning like the towers (1.2 cells to the right from front to back). Two thick rails and a railed gangway at y 3 to 4 span the gap: the people do not jump. An amber lamp at each edge. ONE thing: the globe without glass before it.
7. **x 16-8, gallery, left arm.** ONE thing: the column of light at its end. By the rail at x 12, y 3.4, a father with a **child on his shoulders that points at the globe**. Nobody fights here. The floor gets more amber towards the light.
8. **Ride 2, x 4-8.** Left a white wall with a big 3 and an arrow up, behind her the dark shaft with thin upright lines, she in amber, rings of light gliding past. The hull sinks away on the right and the globe stands free; the **small paper globe** comes down to meet her. ONE thing: the small globe. This and the next are the best pictures of the place: put the work here.
9. **x 8-20, back of the bridge, left arm (open sky).** ONE thing: small globe, mirror, beam and giant globe in one picture, both globes at the same height (x 8 to 17). Floor: calm white slabs. Both far towers show their tops. The tower's hard shadow lies over x 8 to 11. Nothing else.
10. **x 25-38, right arm.** Middle: a round side pad (middle x 34.6, y 10.5, radius 3.7, a thin strut under it) with one small white aircraft, and a windsock, cream with amber stripes, on a mast at x 36.6, y 5.2, z 21.6 to 27.6. Right: the tower with the lit door. ONE thing: the lit door, 5 high, with the departures board behind it.
11. **x 38-50, flight hall (inside, dry).** Back wall y 8, warm pale; ceiling z 30 near-black, one long lamp. ONE thing: the **departures board**, wide and dark: x 40.2 to 47.8, z 24.5 to 28.5, y 7.2, 0.25 deep, on two thin rods from the ceiling (x 41.6 and 46.4). Dark blue, pale frame, one thin cyan line along its upper edge, five rows 0.7 apart. Each row: a small cyan aircraft 1 long, three or four short cyan bars like words, one amber bar at the right (lengths: `BOARD` in things.py), all bars 0.24 high. **No digits, no hands, no ring of ticks, nothing round: the owner wants nothing that looks like a clock.** The board stands still. Desk x 40 to 42, bench x 46, y 5 to 6. A slanted patch of sun from the right door. Through the left door one sees the globe.
12. **x 50-62, launch ramp.** Near: nothing. Lamps every 3 cells on the back edge and set into the front face. Dark chevrons on the floor, all pointing to its end. A white aircraft on the same slope, x 54 to 61, y 11, ready to go. Right: sky, the next white tower, **and at the lower edge the far end of the runway**: the landing is announced. ONE thing: the ramp's end in the air. At the very end a slice of the real globe stands at the left edge and its reflection at the right.
13. **The leap.** The lift's mast (x 62 and 65, y 3.2) rushes by as a scale, an aircraft flies out below her (y 12, z 6, `goes`), then the bright floor. ONE thing: the depth.
14. **x 62-90, airfield (open, sunny).** Pale floor to about y 60: left edge from (62, y 0) to (72, y 60). **Runway** x 70.8 to 77.2 from y 5 to 60, straight behind the landing, a shade darker, cyan-white lights along both sides. Parked aircraft at (90, y 13), (96, y 20), (66.5, y 24). Left: the workshop under the ramp, x 52 to 62, up to z 7, glass front z -1.4 to 5.4, inside an aircraft on trestles. Amber lamps y 3.6 at x 74, 77.5, 81, 84.5, 88 up the taxiway to the door. ONE thing: the next white tower with the globe in its glass (section 5). It says: more of this, that way.

Colours: palette `towers` of the area has the owner's tones, use its rows (`floor`, `lip`, `wall`, `under`, `ceil`, `frame`, …). Own rows, about ten, names `towers_…`: hull, hull in shade, slab, dark glass, deep glass, cyan (light), amber (light), lamp column (clear), beam (clear), gallery pane (clear, alpha 0.15). Measured in the owner's picture: sky #c0c1dc to #d6d3e8, stone lit #e6d6d5, in shade #969aad, deck top #d5cac7, its front #857d82, works #4d4f5e, front of deck 2 #323846, joint #1e2c37, canopy below #8c8480, cyan #7df3ea, lamp #fff3c6 with #f1c289 round it.
The bridge's front is 2 high and runs through many pictures: panel joints every 6 cells, one thin cyan line near its foot, a lit upper edge, else calm.

## 4. Every ledge and what it is
| columns | height | what it is | what holds it |
|---|---|---|---|
| 0-18, 19-38 | 0 | white decks | the dark works |
| 18-19 | -1 | small joint | the works |
| 28-30 | 5 to 12 | beam of the portal (nobody stands on it: the gallery's floor lies on it) | legs at y 3.5 |
| 2-8 | 12 to 13 | floor of the lamp | lies on the canopy. **Draw nothing under z 12 here** |
| 8-16, 21-34 | 12 to 13 | floor of the gallery | ribs, one every 4 cells, up to the bridge |
| 8-20, 25-38 | 19 to 21 (tip 20, foot 22) | the bridge's white hull | left arm: lobby tower; right arm: leaning tower |
| 38-50 | 22 | floor of the flight hall | the tower |
| 50-62 | 22 to 19 | launch ramp, 2 thick | tower, one strut from (53-55, z 7) to (59.6-61, z 17), y 2.5, and the lift's mast |
| 52-62 | 7 | roof of the workshop | extra, reached only from lift 3 in the turned room. Birds |
| 67-70, boards | 0 | **flat roof of an aircraft tug**, 2 over the airfield, like the van in the car park. Yellow body, white roof, dark cab, y 0.9 to 3.4 | its wheels |
| 62-81, 84-90 | -2, -1 | airfield, taxiway | foundations, `under` |
Three lifts: `lift=0` x 34-38, z 0 to 13, white floor plate, glass back, rails y 2.4 up to z 17. `lift=1` x 4-8, z 13 to 21, only a round glass plate with a white ring, lit from below. `lift=2` x 62-65, z -2 to 19, open steel plate with amber edges, mast y 3.2 with a brace every 3 cells.
**Never add anything to stand on** in the gallery (2 cells up are enough to reach the bridge's back through the joint), on deck 2 near the portal, or on the airfield at x 72 to 84.
Nothing in the owner's picture except the decks can be stood on.

## 5. The hologram
**Giant.** Figure `globe` (`SW/figures/solids/globe.json`, one turn in 64 s). **It is not finished** (see NOTES.md there): the side in the owner's picture is good, the far side has no charts yet and one face is badly filled. Until that is done let both globes stand still, their good side to us. `S.hologram(part, "globe", 23.0, 50, 14.93, 14.54, "amber")`, foot 14.93, height 14.54. A white ring round it, 18.5 wide, tilted as in the owner's picture: the figure has none, make it (half length 1.356 times the globe's radius, rises 20 degrees to the right, half of it passes behind the ball).
**Small.** The lead's rule: every giant is the picture of something small and real, and both are once in one picture. Here it is a **child's paper lantern**: a ball of amber paper on wire hoops (picture 7 of the sheet shows it large), crooked cut-out windows and bars (the charts of the giant), a ring of white card round it. 1.3 wide, middle x 6, y 2.2, z 23.9, on a white thread from the mirror's frame. Same figure file at height 1.3 with the paper body, same ring, same tilt, **same speed and the same start of its turn**.
**Lamp.** Lens in the plate of lift 2. Column of light x 4.2 to 7.8, y 1.5, z 13 to 28, stronger below, faint round the small globe so that the globe is the brightest thing in it. Four or five thin rings gliding up. Behind it the dark shaft x 2.6 to 8, y 5 to 7.5, from z 13 **to 27.2 only**, on it a white cap (x 2.3 to 8.25, y 4.8 to 7.7, to z 27.75) with two struts that carry the mirror: the beam must get out over it. **Mirror**: a tilted white dish from (4 to 8, y 0.5, z 27.6-28.6) to (y 4.4, z 31-32). From it a wide beam towards the globe, five steps, alpha 0.45 to 0.05, gone by y 28.

| from | its middle, over (+) or under (-) the middle of the picture | |
|---|---|---|
| first picture | +4.6 | as the owner has it |
| hall | hidden, comes out on ride 1 at height 6 | |
| gallery | +1.4 | over her head, behind glass, free in the big joint |
| ride 2 | sinks from +1 to -0.5 | the hull passes before it |
| back of the bridge | -0.5 | at the height of her head: she runs through its disc |
| flight hall | in the left door | |
| ramp, leap, airfield, lift 3 | **hidden behind our own tower** | its reflection takes over |

**Reflection.** The next white tower: front x 88 to 116 at y 30, leaning to 99 to 109 at z 54. Its left side runs from (88, y 30) to (81, y 42), leans with it and is dark mirror glass. In it the globe's picture, turned round, with its charts and its ring: a whole circle, radius 3.7, middle (86.8, y 36, z 10.3), a little paler than the globe itself, cut by the panes into nine flat strips, each shifted 0.16 to and fro. It stays inside the glass. The angle is right: from the ramp's end to the landing this glass does look at the globe. First its reflection, then itself: so it goes in the turned room.
Nearest: she passes one cell from the small globe (ride 2) and stands in its light. The giant stays 50 cells away.
The bridge's underside must rise to the back, from z 19 at y 1 to 20.3 at y 5.6, or it cuts the globe's top off in the gallery. The flight hall is 8 to 8.5 deep, not more, or the slice at the ramp's end is lost.

## 6. People, birds, aircraft, water
- **People** (all calm, small, none on the fighting floors' line): six in the far tube; three behind the tower's lit storeys; one at the desk in the hall, y 7; father and child, gallery x 12, y 3.4; one crossing the gangway of the joint, y 3.5, `goes`; one at the desk of the flight hall; a mechanic in the workshop.
- **Aircraft**: one model, about 1,500 triangles, one flat shape for signs. In the sky with trail; hanging in the hall (older, cream); on the side pad; on the ramp; one that flies out under the leap (`goes`, every 14 s); one in the workshop; three on the airfield. Far ones as flat shapes.
- **Birds**: 11 groups, in the room file. Those at x 9 and 14.5 fly up in the first picture, x 60.5 at the ramp's end just before she leaps.
- **Water**: only the pool, painted. Hazy day, no rain. If it rains later: `S.dry` for hall (28-38, z 11.9), gallery (8-20 and 25-38, z 18.9), flight hall (38-50, z 29.9), canopy (to 7.2, z 10.6), workshop (52-62, z 6.9). Six, eight are allowed. The room file has its `dry` already.
- `S.wide(90)`, `S.doors(0, 90, -1)`. The far city follows the floor of the left door by itself.

## 7. Signs, arrows, writing
Own plate: dark blue, thin pale frame, cyan drawing, `reads=1`. No words needed: storeys 1 deck, 2 gallery, 3 roof; an arrow; and the **small aircraft**, the thread of the place: it flies in the first picture, is on every sign, and at the end she takes its ramp.
| where | normal, `when=1` | turned, `when=2` |
|---|---|---|
| portal, x 28.25-29.75, z 6.3-9 | 2, arrow up, aircraft | running figure, arrow to the way out (left) |
| tower's face, x 38.9-41.6, z 15.5-17.1 | big arrow left, aircraft | 1, arrow down |
| gallery, hanging at x 24, foot 17 | aircraft, arrow left | 1, arrow left |
| wall at the lamp, x 2.3-3.7, z 14-18 | 3, arrow up | 1, arrow down |
| back, by the joint, x 26.5, y 3, z 21-23.4 | none | **running figure, large arrow down** |
| floor of the right arm, x 25-31 | none | three amber chevrons down the tip to the edge |
| flight hall, the departures board | aircraft and bars, see 3.11 | the same |
| over the hall's right door, z 28 | aircraft, arrow right | none |
| over the hall's left door, z 28 | none | running figure, arrow left |
| ramp, floor | four dark chevrons to its end | the same chevrons up the ramp |
| lift 3, by the mast, x 65.6, y 3.4, z 0 to 2 | none | 3, arrow up |
| lift 2, back, x 8.6, z 22-23.5 | none | 1, arrow down |
**Nowhere anything that looks like a clock**: no round face with hands or ticks, no digits that could be a time.
Never a lit door that is not the way: the lobby's lift stays shut and has no lamp of its own except the owner's cyan bar.

## 8. The turned room (she runs from x 90 to 0)
1. **x 90-66, airfield.** First picture: runway, next tower, the globe in its glass. One fight at the tug. The door's side is one step higher: she runs down the taxiway.
2. **Lift 3, x 62-65, -2 to 19**, 2 s: the big ride. The workshop roof, the ramp's underside and the far tower pass by, the airfield sinks away.
3. **Up the ramp, flight hall.** The real globe stands in the open left door. Out onto the bridge, straight at it. Fights in the hall and at x 32 to 35.
4. **The leap, x 25.** The tip slopes down, lamps every 3 cells, chevrons, arrow. She just keeps running: through both halves of the joint, 21 down, 1.3 s, past the globe, and lands on deck 1 at x 11.8: the owner's picture, turned round. Seven of seven runs landed there in the real game.
   - Lets go of the key early: lands in the gallery at x 21 to 25, one more hole, down to the deck.
   - Jumps by habit: left arm, x 16 to 20. From there down in the lamp's light, gallery, joint, deck. Longer, nobody is lost, tested.
5. **x 11.8-0**, out past lobby and pool.
About 85 cells, 11 s without enemies, 29 s for the game's test player with them: the turned one is the fast one. Lamp, left arm and hall are extras there.

## 9. What must not go wrong
1. The first picture beside the owner's, before anything else is built. Pale band of the deck 0.5 high, not more. Eye 3.38.
2. Nothing of gallery, lamp, beam or hall in it (limits in section 2).
3. The heights of the room file. Lift 3 is 3 wide and 21 high **on purpose**: with 4 wide or a shorter way its plate comes up under a runner in the middle of the leap.
4. Nobody and nothing on ramp, joints, landing (x 72-84), in the first picture, at the lamp. The 13 places for enemies are in the room file and keep to that.
5. The two globes: same shape, same tilt, turning together. If one cannot tell at x 9 that they belong together, the place has lost its point.
6. The landing: runway and airfield must be seen at the lower edge from the ramp's end (from y 44 on they are). Keep that corner free, nothing dark there.
7. The turned leap: lamps, chevrons and arrow must say "down". A player who jumps misses the best moment. If testers jump, make sign and lamps stronger, do not change the gap.
8. The gap must be a joint, not a broken bridge: clean cut faces, rails, gangway, lamps. It is the big brother of the small one.
9. The front of the leaning tower and of the hull: large pale faces that run through many pictures. Glass band, storeys and lines on the first, calm on the second. No blank wall, no wallpaper.
10. Under all floors closed and dark, `under`, down to z -12. Under the airfield too.
11. Budget 90,000 triangles, 60,000 lines. Opening with far towers and tube 26,000; lamp, mirror, beam, both globes 11,000; gallery, joint, hull 14,000; hall and tower's face 10,000; flight hall 6,000; ramp, mast, workshop 9,000; airfield, next tower 6,000; signs, people, small things 5,000. Leaves 3,000.
12. Order: floors and big bodies, then the first picture, then the lamp with both globes, then joint and gallery, ramp and airfield, hall, flight hall, signs and people last. Look with tour.sh and `way.txt` after each.

## 10. What the pictures promise the owner (keep it)
1. Picture 1 is the owner's picture, thing for thing.
2. The glass bridge with its white back and the clean gap in both floors, the globe free in the gap.
3. The child on the father's shoulders that points at the globe.
4. She stands in the amber light, the paper lantern over her; on the roof lantern, mirror, beam and giant are in one picture, same tilt, same ring.
5. The leap past the globe with nothing but sky round it.
6. The departures board, never a clock.
7. The ramp with dark chevrons, its end in the empty air, the runway far below.
8. The broken picture of the globe in the next tower's glass: it leads on to the door.
In the overview (13) the globe hangs higher than in the game, only so that one sees it.

Weak or open: three lifts are many (the normal way rides two). The gallery is 13 over the deck and not 7 or 8, because the owner's picture leaves no room lower down. A 21 drop is more than the 10 to 16 of the brief; it is the big one of the district. In the normal room the plate of lift 3 can touch her only if she starts from standing at x 53.0 to 53.3 or lets the key go in the air. Who lets go lands beside the mast and walks on.
