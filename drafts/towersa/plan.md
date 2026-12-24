# towersa: the white towers, first place. Plan for the builder

High above a hazy city: a white deck, a round glass lobby, a leaning tower, and between the two a white bridge with a glass gallery in its belly.
A lift takes her up through the roof of the hall, she runs back through the gallery to the lamp that draws the amber globe, rides up inside its light,
runs over the white back of the bridge past the globe, through the flight hall, down the launch ramp for aircraft, and leaps off its end.

Files: `plan.py` writes `game/rooms/towersa_01.json`. `check.sh` runs every check, `checks.txt` is its last answer. `leap.js` + `leaps.txt` say where each leap ends.
`way.txt` has the spots for tour.sh (line 1 normal, line 2 turned). `view.py` + `things.py` draw rough block pictures with the game's camera
(`python3 view.py OUT.png "x,height;…"`, a third word `flip` for the turned room). In `SW/out/towersa`: `map.png`, `opening.png` (owner's picture over our block
picture), `blocks_normal.png` and `blocks_turned.png` (every stretch). The block pictures show where things stand, not how they look.
All heights are Blender z, 0 = the deck of the owner's picture. Row = 28 - height. Width 90. Turned room: x' = 90 - x. "Drawn" x means x of the normal room.

## 1. Two sketches, and why this one
- **Sketch 1** (`sketch/sketch1.py`, `sketch/sketch1.png`): deck, right tower, tube back to the left, leap at the left down through the deck to the dark works, out below.
  It does not work. The hole of the leap lies in the way of the first run: whoever drops in there is on the last stretch at once. skips.sh says so: a wall across the tube, and
  a wall across the upper floor, are both passed. The hole can also not be closed, and the owner's picture has none.
- **Sketch 2, chosen**: the leap is at the far right, behind the tower. The tower itself is the wall between beginning and end, so nothing can be skipped.
  The way goes to the right, back to the left one floor higher, and to the right again over the top.

**Why it turns round, in the place's own words.** At the foot of the tower there is a hall with one lift and no other door. The lift ends in the bridge, and a bridge leads across: to the
lobby tower. There the bridge ends at the lamp, and the lamp's platform goes up to the roof. The roof is the walk to the aircraft. Their ramp ends in the air, as such ramps do.
**Every day:** people come up in the lobby, cross the deck, go through the gallery, up at the lamp, over the roof into the flight hall, and fly off. Aircraft come home on the hangar deck
below and go up to the ramp on their own lift.

**What people tell each other:**
1. The leap: down the launch ramp at full speed and off its end, 20 cells down, about 1.4 s (with a held jump 1.7 s).
2. The ride inside the light that draws the globe (lift 2).
3. The place itself: the huge round roof over the first door is where the globe is made. Its amber slits, seen from below in the first picture, are that lamp.
   Smaller: the first lift leaves the hall through its roof.

## 2. The way (normal room)
| | columns | height | what | lifts, jumps |
|---|---|---|---|---|
| 1 | 0-17 | 0 | deck 1, the owner's picture | |
| 2 | 17-19 | -1 | the joint with the two rails, closed below. Nobody can fall through | hop; who only runs loses a blink |
| 3 | 19-28 | 0 | deck 2. First fight | |
| 4 | 28-34 | 0 | portal (5 clear) and hall at the foot of the tower (7 clear) | |
| 5 | 34-38 | 0 to 12 | **lift 1**. Inside to 8, then out through the roof | 12 cells, about 1.9 s with its wait |
| 6 | 34-21 | 12 | glass gallery, to the left. Second fight. 6 clear | |
| 7 | 21-16 | 12 | **the Eye**, lower opening, 5 wide | a held jump is enough. Below: deck 1, she has to ride again |
| 8 | 16-8 | 12 | end of the gallery. Nobody waits here: calm before the light | |
| 9 | 8-4 | 12 to 20 | **lift 2**, the platform in the light. Behind it a wall: the way turns | 8 cells, about 1.5 s |
| 10 | 8-20 | 20 | white back of the bridge, to the right. Third fight | |
| 11 | 20-25 | 20 | the Eye, upper opening, 5 wide | a held jump just reaches, with the second jump it is easy. Below: the gallery |
| 12 | 25-38 | 20, from 35 up to 21 | back of the bridge | 1:3 |
| 13 | 38-48 | 21 | flight hall in the tower. Fourth fight, dry, 6 clear (doors 5) | |
| 14 | 48-60 | 21 to 17 | launch ramp, 1:3 down | |
| 15 | 60-62 | 17 | its level end | |
| 16 | 62-66 | 17 | plate of **lift 3**, the aircraft lift. It is usually still on its way up when she runs past: she leaps over it | |
| 17 | 66-83 | 17 to -3 | **the leap** | key held: lands at x 75.5 to 82.4, with no, one or two jumps. Lets go at the edge: she comes down beside the mast at x 66.8, and walks on |
| 18 | 70-90 | -3 | hangar deck, out on the right | |

About 120 cells to run, three turns of direction in all, no stairs, no ladders. Fights stand on 9 to 13 level cells.
The gallery is 12 over the deck and not 7 or 8, on purpose: anything lower would hang into the owner's picture. Gallery and back are 8 apart.
Do not move: Eye openings (x 16-21 and x 20-25). They are shifted by four so that she falls through both when she runs off, see 6.

## 3. Everything she can stand on
| columns | height | what it is | what holds it |
|---|---|---|---|
| 0-17, 19-38 | 0 | decks of white slabs, 0.95 thick | dark works below, `under` |
| 17-19 | -1 | the dark body between the decks | stands on the works |
| 28-34 | 8 | portal and roof of the hall. Out of reach from the deck (8 up), only birds and those who climb out of lift 1 sideways | portal legs at y 2 to 4, back wall y 9 |
| 2-8 | 12 | drum of the lamp, on the round canopy | canopy and lobby tower |
| 8-16, 21-34 | 11-12 | floor of the gallery | hangs in the bridge by its ribs, one every 4 cells |
| 8-20, 25-38 | 18-20 | the bridge itself: a white hull, 2 thick | lobby tower on the left, leaning tower on the right |
| 29-33, boards | 23 | washing carriage: an arch on two rails that straddles the back | two thin legs each side, y 3 to 3.3 |
| 38-48 | 21 | floor of the flight hall | the tower |
| 48-62 | 21 to 17 | launch ramp, 1.8 thick | the tower, one strut from (52, 4) to (61, 15) at y 2.5, and the mast of lift 3 |
| 54-59, boards | -1 | wing of an aircraft that is being repaired under the ramp (extra, archer) | the aircraft on trestles, y 2 to 6 |
| 52-90 | -4, from x 67 to 70 up to -3 | hangar deck | foundations |
x 2-4 is a wall from 12 up. x 38-52 is the tower: solid from the bottom to the ramp. Over the hall it goes on to 28 and more.
**Never add anything to stand on:** in the gallery (from 2 cells up she reaches the back through the Eye), on deck 2 near the portal, on the hangar deck between x 74 and 84 (landing).
Nothing in the owner's 23 cells can be stood on except the decks: pool, lobby, canopy and lamps are scenery.

## 4. The opening: every thing of the owner's picture
Camera of the first picture: middle x 11.55, z 2.86, 16 in front of y 0. It shows z -3.6 to 9.4 at y 0. Worked out with where.py; the canopy was fitted to 31 points of the drawing (mean miss 0.1 cells).
| thing | x | y | z | notes |
|---|---|---|---|---|
| deck 1 | to 17 | -1.5 to 3.7 | -0.95 to 0 | large slabs, thin slanted joints at x 5.4, 11 and 15.8 (at y 0). Front: pale band, panels, two small cyan squares (x 6.6, 15.4), little marks. Below y -1.3 dark works with one wide funnel (x 8.7 to 12) and two hanging blocks (x 5, 15) |
| joint, two rails | 17 to 19 | rails at y 0.6 and 2.6, z -0.45 | body top -1 | body dark, front y -1.2, with cyan strips: one short, one double (x 18.2) |
| deck 2 | from 19 | -1.5 to 3.7 | -0.95 to 0 | front dark blue with one long cyan strip (x 21 to 22). A step at the back, y 3.7 to 5.5, 0.35 high, from x 21.4 |
| small lamps | 9.0, 15.7, 22.2 | 3.4 | 0 to 0.25 | amber, 0.4 wide, each with a short glow on the slab before it |
| round pool | 2.4 to 4.6 | -1.6 to -4 | rim -0.15, water -0.35 | an ellipse, middle x -0.9, drawn in front of the deck's front. **Cut it at x 2.4**: nearer to the wall of the door nothing may stand before y -1.5. Dark water with the reflections of the lobby painted on (cyan and amber strokes). No S.pool |
| glass lobby | cylinder, middle x -5.3, y 8.1, radius 6.6 | front y 1.5 | 0 to 8.8 | dark glass, 9 bars, inside: back wall, amber ring lamps at z 6.4 and 5.7, three cyan upright strips |
| lift in it | -0.6 to 1.1 | 2.2 | 0 to 3.9 | two steel doors, **shut**; cyan bar over it; plate with up and down at x 1.5, z 1.4 to 2.2 |
| round canopy | disc, middle x -5.3, y 8.1, radius 13.1 | **cut at y -1.5** | 8.8 to 10 | right tip x 7.8. Rim white, panels every 12 degrees. Underside brown-grey, joints like rays. Cyan line: circle radius 9.3. Dark inner ring: radius 7.9. Two amber slits, z 8.7 |
| dark house over the canopy | 3 to 7.6 | 4.5 to 8 | 10 to 40 | the shaft of the lobby tower. In the picture only its foot shows over the rim, as in the owner's. It is the back wall of lift 2 |
| left tower | foot -9.5 to 16.4, at z 24 -1.7 to 8.6, point (2 to 5, 38) | 36 | -5 to 38 | its top is seen from the back of the bridge, so finish it: a slanted cut |
| its glass strip | (12.2 to 14.3, -2) to (6.1 to 8.6, 24), goes on up | 35.9 | | dark glass, cyan bars in groups. A second strip x -2.9 to 0.7, z -4.6 to 13 |
| its near buttress | (-9.5 to 1.3, -5.4) to (-9.5 to -2.8, 12) | 34 | | right face bright, left face in shade, joints every 5 cells |
| its arc of lines | from (2.1, 3.7) and (7.3, 2.2) up to (7.8, 15.7) | 35.8 | | 5 cyan lines, closed at the foot |
| right tower | foot 27.2 to 49.9, at z 24 36.6 to 47.7, top 36 | 36 | -5 to 36 | strip (35.3 to 37.5, -3) to (41.6 to 44.1, 24), a groove left of it |
| its waves | field (39.1, 4.3) (45.9, 5) (47.4, 20) (43.2, 17.7), two waves in it | 35.8 | | 14 thin lines each |
| glass tube | -1.1 to 33.2 | 31 to 34 | 6.4 to 9 | ribs at x -0.1, 2.2, 6.4, 11.9, 16.8, 22.9, 27.9, 32.4. Brackets under x 3, 14.4, 31.4. Six people, 0.8 high, at x 5.4, 15, 19.4, 24.7, 25.3, 30.3, z 7; two of them walk (`goes`) |
| **amber globe** | middle 21.6 | 42 | middle 19.8, radius 6.05 | see 5 |
| aircraft with trail | 31 to 35 | 50 | 15.6 | `goes=[60, 2, 26, 14, 0.4]`, so that it stands near its spot at the start |
| terrace house at the right | 36.3 to 45 | 30 | -3 to 2.8 | three steps, two cyan strips x 41.1 and 41.8 |
| low city | | 60 to 82, then the area's far city | roofs -10 to 7 at y 90 | terraces, masts at x 25.6, 40, 41 (y 90), a road at y 70 from x 19 to 30, z -1 |

Checked with the block picture: nothing of the bridge, the drum or the hall shows in the first picture. Limits for that: at y -1.5 everything over 8.7 is out of the picture, at y 0 over 9.4, at y 4 over 11.0,
at y 6 over 11.8; to the right at y 4 from x 26, at y 9 from x 29.6. So the gallery floor may be no deeper than y 4 and the portal no deeper than y 4.
She starts at x 3; the owner shows her at x 5.2. The picture does not move until x 9.

## 5. The globe and its lamp
- **Globe**: figure `globe` (solid, turns once in about 60 s), `S.hologram(…, 21.6, 42, 13.75, 12.1, "amber")`, white ring round it 15.4 wide, tilted as in the picture. It stands behind the towers' line, between them.
  Its middle in our picture, over (+) or under (-) the middle of the picture: from the deck +4.7 (top edge of the picture), from the gallery +1.4 (over her head), from the back -0.8 (right behind her body: she runs through its disc), from the
  ramp at the left edge, on the ride of lift 3 it comes into view at height 5 to 10. From the hangar deck it is hidden by the right far tower: the only stretch without it.
- **Lamp**: at the drum, x 4 to 8, y -1 to 3. In the floor a glass lens with a white ring, which is the plate of lift 2 (glass, pale rim). Over it an upright column of light, x 4.2 to 7.8, z 12 to 27, see-through amber, stronger at the foot.
  In it five thin rings that glide up and down (figure with `rings`), and pieces of the globe: grid arcs, a bar chart, a column of strokes. Two of them pass in front of her (`front=True`, only `line`, thin), the rest at y 1.5 to 2.5.
- **Mirror**: a tilted white dish over the column, from (4 to 8, y 0.5, z 26.4) to (y 4.4, z 31). From it a wide faint beam to the globe, that has dissolved after two thirds of the way (seven steps, alpha 0.45 to 0.05).
  It must end there: farther on it would show in the first picture. From the back of the bridge one sees lamp, beam and globe in one picture: this is the poster of the place.

## 6. The turned room (x as drawn; she runs from 90 to 0)
1. x 90-70, hangar deck: aircraft in their bays, one fight at x 71. Rails and amber lamps lead to lift 3.
2. x 66-62, **lift 3**, -4 to 17, about 2.6 s: the big ride. The white deck sinks away, the globe comes into view on the right side.
3. Up the ramp, flight hall (fight), out on the back of the bridge (fight at x 32), straight towards the globe.
4. **The leap through the Eye**, x 25: the opening lies right in front of the globe, its white ring glows amber. She runs off and keeps the key: down through both openings, past the globe, 20 cells, 1.3 s, lands on deck 1 at x 11.6.
   This is the owner's picture again, from the other side; the door is ten cells further on.
   - lets go early (within about 0.3 s): lands in the gallery at x 22 to 24, right in front of the second opening. Runs off again: the deck.
   - one held jump or two, key held: over it (x 19.7 and 15.3). Lets go of the key in the jump: mostly the gallery. Then on to the lamp, down in its light, gallery, second opening (or lift 1), deck. Longer, and never lost.
   - tested with 23 different runs-up: runs off and keeps the key, 23 of 23 reach the deck (`node sketch/sweep.js`).
5. x 11.6-0, out past the lobby.
So the turned room is short and fast (about 80 cells), the normal one long. The way up through lamp and gallery stays an extra there.

## 7. Every stretch as a picture
Main rule of colour: white stone, dark glass, cyan lines belong to the houses. **Small amber lamps belong to the way** and stand nowhere else: one every 6.6 cells at its back edge as in the owner's picture, every 3 cells before a leap.
1. **x 3-12, the first picture.** Near: pool rim, canopy. Middle: lobby, deck. Far: towers, tube, city. ONE thing: the globe. Light from the right: bright right faces, all left faces in one flat shade.
2. **x 19-30, deck 2.** Near: nothing. Middle: the white portal, slanting legs, a cyan line under its beam; behind it the hall, amber, with a long desk (y 6), two plants, a map of lines on the back wall (y 9). Far: tube and globe. ONE thing: the lit hall with the glass lift.
   One hard shadow: the bridge's, a band across the deck at x 23 to 27. Calm behind the fight: only the far tube.
3. **x 34-38, ride 1.** Up to z 8 warm hall, then the roof goes by like a line and there is only light and air: portal roof from above, tube at eye level, globe over it. Right: the tower's face (front at y -1.4), and it must not be a blank wall: edge strip white (38 to 39),
   slanted strip of dark glass (39.2 to 41 at the foot, 43 to 45 at z 20) with cyan bars and three lit rooms with people, then a blue-grey field with the waves (45 to 51, z 6 to 15). At z 14 to 15.6 a big cyan arrow to the left. ONE thing: the way out into the light.
4. **x 34-21, gallery.** Near: nothing. Middle: glass wall at y 4 with a rib every 4 cells that bends over to the ceiling, handrail, ribs' shadows slanting over the floor. Far: the owner's tube, now below her, with its people. ONE thing: the globe over the rail.
   Ceiling: dark underside of the hull. **It rises to the back, from z 18 at y 1 to 19.3 at y 5**, or it cuts off the top of the globe.
5. **x 21-16, the Eye.** A round opening right through the bridge, leaning like the towers. Half round to the back: rim from y -1.5 to 2.6, white ring, amber light in it. Behind it (y 2.6 to 4) the walk goes round it, with a rail: people do not have to jump. Above, through the upper opening, the sky. ONE thing: the globe without glass before it.
6. **x 16-8, end of the gallery.** Left the column of light in front of the dark shaft. ONE thing: the lamp. Everything else quiet, light patches on the floor get stronger.
7. **x 4-8, ride 2.** Left a white wall (x 2 to 4, front -1.5) with a big 3 and an arrow up; behind the dark shaft with thin upright lines; she in amber, rings gliding past. The hull sinks by at the right (z 18 to 20), and as it does the globe stands free. ONE thing: she herself in the light.
8. **x 8-20, on the back.** ONE thing: globe, beam and mirror in one line. Floor: large white slabs, two thin rails at y 4 and 5.4 (of the washing carriage). Hard shadow of the lobby tower over x 8 to 13. Both far towers show their tops. Nothing else.
9. **x 25-38.** Middle: washing carriage, a white arch with a brush roller, its shadow at x 30 to 35. Right: the tower and the open, warm flight hall. ONE thing: the lit gate, 5 high.
10. **x 38-48, flight hall.** Walls pale and warm at y 8, near-black ceiling at 27 with one long lamp. ONE thing: a round flight dial, radius 2.2, middle (43, 24.4), on the wall: dark blue with cyan lines, three small aircraft creep round it (three `turn` parts). It is the brother of the station's clock.
    A counter y 5 to 6 at x 40 to 42, a bench at x 45. Both doors open to the light, one slanted patch of sun on the floor from the right.
11. **x 48-62, launch ramp.** Near: nothing. Middle: amber lamps every 3 cells on both edges (front ones set into the front face), three dark chevrons on the floor that point to the end, an aircraft ready to go at y 7 to 11, x 52 to 60, on the same slope. Right: all sky, the next white tower (x 88 to 112, y 26). ONE thing: the end of the ramp in the air.
12. **The leap.** Lattice mast of lift 3 (x 62 and 66, y 3.2) as a scale that rushes by, a second aircraft that flies out below her (y 10, z 5, `goes`), then the white edge of the next deck and the dark mouth of the hangar under it. ONE thing: the depth.
13. **x 75-90, hangar deck.** Dark steel floor, pale rim. Behind it, from y 7, the hangar under the white deck (z 2 to 3.4): three bays with pillars (x 75, 80.5, 86; one cyan strip each), a white aircraft nose in each. In front, between y 2.2 and 3.4, two rails that lead on through the door.
    ONE thing: the row of noses. Last picture: rails, three amber lamps in a line into the door, the next white tower over the wall: more of the same.
Below all floors: `under`, dark blue-grey, with big blocks and funnels as in the owner's picture, down to z -12. In the block pictures one still looks through under the hangar deck: close it.

## 8. Lifts
| | columns | rows | in Blender |
|---|---|---|---|
| 0 | 34-38 | 16 to 28 | `S.part("lift 1", lift=0)`: glass cabin, floor plate white, back frame y 2, amber lamp. Two rails at y 2.2, x 34.1 and 37.9, up to z 17 |
| 1 | 4-8 | 8 to 16 | `lift=1`: only the round glass plate with its white ring (ellipse, y -1.4 to 3), lit from below. No cabin. A little of the light goes with it |
| 2 | 62-66 | 11 to 32 | `lift=2`: open steel plate with amber edge stripes. Mast at y 3.2, brackets every 3 cells |
In the normal room lift 3 starts at the bottom and needs about 1.7 s to come up. A runner is past it by then. Who stops at the end of the ramp gets the plate under her feet, and can step off it into the same leap.

## 9. Signs
Own sign plate: dark blue, thin pale frame, cyan drawing. Words are not needed: number (1 deck, 2 gallery, 3 roof), arrow, and a **small aircraft** (one flat shape, the same as the one in the sky). The aircraft is the thread: it flies in the first picture, stands on every sign, and at the end she takes its ramp.
| where | normal (`when=1`) | turned (`when=2`) |
|---|---|---|
| portal, x 28.3-29.7, z 5.5-7.6 | 2, arrow up | running figure, arrow to the way out |
| tower's face, x 38.9-41.6, z 14-15.6 | big arrow left, aircraft | 1, arrow down |
| gallery, hanging at x 23.5, foot 16.4 | aircraft, arrow left | arrow down |
| wall at the lamp, x 2.3-3.7, z 13-17 | 3, arrow up | 1 |
| Eye, upper, board at x 25.7, y 3, 1.2 high | aircraft, arrow right | **running figure, big arrow down**, amber |
| over the hall's far door, z 26.2 | aircraft, right | running figure, left as drawn |
| ramp, floor | three chevrons to the end | three chevrons up the ramp |
| lift 3, x 66.5, y 3.4, z -2 to 0 | none | 3, arrow up |

## 10. Colours (from the owner's picture)
Palette `towers` when the area has it, with the station's names. Measured: sky #c0c1dc above, #d6d3e8 below; white stone lit #e6d6d5, in shade #969aad; deck top #d5cac7, front #857d82; dark works #4d4f5e; deck 2 front #323846, gap #1e2c37;
canopy below #8c8480; far glass #41596c, lobby glass #131d23; cyan #7df3ea; amber lamp #fff3c6 with #f1c289 round it; globe #c89d89 to #fcd69c; tube #83a9b8, its floor #506272; city #828baa near, #a3a9c9 far; aircraft #737c9b; pool #2f444d.
Own rows, 10: `towers_hull`, `towers_shade`, `towers_slab`, `towers_glass`, `towers_deep`, `towers_cyan` (light), `towers_amber` (light), `towers_lamp` (clear, the column), `towers_beam` (clear), `towers_pane` (clear, gallery glass, alpha about 0.15).
Three tones: near-black glass and works, white stone, lavender haze. Red only on her. The front of the hull (2 high) runs through many pictures: keep it calm, panel joints every 6 cells, one thin cyan line near its foot, lit upper edge.

## 11. Dry, water, weather
Hazy day, no rain, is what counts. Room file: dry are the hall x 28-38, the gallery x 8-38, the flight hall x 38-48.
`S.dry(28,34,6.9,-8,9)`, `S.dry(8,20,17.9,-1.5,4)`, `S.dry(25,38,17.9,-1.5,4)`, `S.dry(38,48,26.9,-8,9)`, `S.dry(76,96,1.9,7,22)`, `S.dry(-19,7.8,8.7,1,21)`. The deck under the bridge stays wet if it rains: the bridge hangs 12 over it and nobody sees it from there.
`S.wide(90)`, `S.doors(0, 90, -3)`, `S.mirror(-4, 40, 0, 9, deep=3.7)` for the polished deck.

## 12. Enemies and birds
14 spots, all in the room file, tried in no fight yet: deck 2 (24.5 and a drone 26.5), gallery (26, 29), back (13, 15, 32.5, archer on the washing carriage 31, drone over the Eye 23), flight hall (42, 44.5), drone over the ramp 56.5, hangar (archer on the wing 56.5, one at 71.3).
Free on purpose: the owner's picture, the end of the gallery with the lamp, ramp and leap, landing and way out. All ground ones stand 5 cells or more from every edge she jumps from; the one at x 71.3 stands 4 cells short of the landing.
11 groups of birds; those at x 9 and 14.5 fly up in the first picture, those at x 61 at the end of the ramp just before she leaps.

## 13. Order of work, and the budget (90,000 triangles, 60,000 lines)
1. Floors with rims, hull, tower, canopy, dark works. Look at pictures 1, 4, 8, 11 and compare with the block pictures.
2. The first picture until it stands beside the owner's (about 26,000 triangles with far towers and tube).
3. Lamp, mirror, beam, globe (6,000). 4. Gallery ribs and Eye (9,000). 5. Portal, hall, tower's face (9,000). 6. Flight hall with dial (6,000).
7. Ramp, aircraft (one model, used 5 times, 1,500 each), mast (9,000). 8. Hangar, next tower (8,000). 9. Signs, people, birds' places, wear: very little, this city is clean.

## 14. Weak or open
- Three lifts are many. The normal way uses two (3.4 s of riding together), the turned one uses one.
- The leap through the Eye wants her to run off, not to jump. Whoever jumps by habit lands on the other side. Nothing breaks, but the leap is missed: sign and light at the Eye have to say "down". The car park has the same.
- From x 20 a held jump over the upper Eye only just reaches (x 25.3). If players miss it often, close column 20 (upper opening then 4 wide, x 21-25). The turned leap then still works, but slower runs brush the edge.
- The opening is complete only if this is the first room of a run. Otherwise the game's own wall between two rooms covers x 0 to 2.3, and with it the lift doors of the lobby.
- **Two floors are closer than 7 cells over a floor one walks on**, against the rule of the task: the washing carriage (3 over the back, x 29 to 33, she runs under it) and the wing (3 over the hangar deck, x 54 to 59, off the way).
  Both are boards one jumps up through, as the van and the kiosk in other places. If the rule is meant strictly: delete the two `g.boards` lines in plan.py and their two archers, 12 spots stay. Tried (`sketch/noboards.py`): same way, same leaps, every check still good. The arch can stay as scenery at y 3.
- When she jumps in the first picture the camera may rise a little and show the dark underside of the gallery over x 8 to 16. The block picture only shows her standing. Look at it early; an underside in haze colour would hide it.
- The hangar deck has no globe. The aircraft and the next tower have to carry it.
- The front of the bridge is a long pale band. If it gets boring, make it 1.5 high in the drawing and the rest dark (the grid stays).
- Not tested: anything in the running game (it needs the art), so the feel of lift 2 and lift 3, the camera on the ride at the left wall, and enemies on the lifts' floors.
