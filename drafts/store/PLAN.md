# store: department store with a train carriage in its roof

Status: built. Chapters 1, 3, 8, 9 and 10 say what stands now. Chapters 4 to 7 are the picture plan; where they differ from chapter 1 or 3, those count.
The scenery is `art/blender/store.py`. It is glued from `part1.py` (ground, walls, carriage, roofs), `part3.py` (things, signs, lamps, neighbours) and `part2.py` (lift, and the calls) by `make.sh`.

An old terminal department store: the elevated railway used to end on its roof. A carriage ran through the buffer, shot over the glass roof, caught with its front on the roof terrace beside the little Ferris wheel, and its tail broke down through the glass onto the gallery; since then the rain falls through the hole, past the gallery, into the fountain on the ground floor.

Files: `plan.py` (ground, from heights), `way.txt` (spots for pictures), `pics/map.png` (plan), `pics/checks.txt` (ways and skips), `pics/leap.js` (where she lands in the leap). All heights below are Blender heights, 0 = street. Grid row = 28 - height. Width 80. S.floor needs `top=` a row below the floor above: ground floor `top=22`, gallery `top=19`, roof plain. For the carriage do not use S.floor, use the two lines given in chapter 3.

## 1. The way (normal room), long run of about 185 cells
1. x 0-8, 0: street. Wet, open sky, neon, lit shop windows with mannequins.
2. x 8-11, 0 to +1: sloping threshold in the open doorway (`>>>`).
3. x 11-24, +1: entrance hall, dry, calm, ceiling +7. First fight. Umbrella stand.
4. x 24-26, +1 to 0: marble steps, the only stairs, one cell high.
5. x 26-45, 0: light well, left part. Under the carriage. x 35-43 is a mound, up to +1: the broken piece of the gallery, bent over its rubble.
6. x 45-48 a slope down into the round basin of the fountain, x 48-58 at -1, ankle-deep. Light and strings of water from the hole at x 50-56.
7. x 58-72, 0: hall of perfumes under the gallery, ceiling +6. Second fight.
8. x 72-76: lift in a brass cage, 0 to +7. First turn.
9. x 72-53, +7: gallery back to the left. Third fight. Headroom 6.
10. x 53-49: jump over the broken-out piece, 4 cells (5 until 25 Dec: a first-time player took it for 3, because the drawn edges stuck out, and fell). Both drawn edges end where she can stand, red take-off stripes on both.
11. x 49-47, +7, then x 47-26, +7 to +14: in at the open tail of the carriage and up through its inside. No fight in it, headroom 3 to 4.
12. x 26-10, +14: out of its front onto the roof terrace. Second turn: a parapet up to +18 on the left, the carriage itself closes the way right.
13. x 20-24, +17, boards: up on the stage of the Ferris wheel (from below through the boards), then 2 across and 2 up onto the carriage.
14. x 26-41, +19 to +14: down along the roof of the carriage, onto the steel plates of the rescue crew, x 41-52, +14.
15. x 52-57: jump the hole with the rain, 5 cells. Who misses it while running lands on the gallery (+7), not at the bottom.
16. x 57-61, +14: end of the line, broken buffer. x 61-64 up to +15. x 64-80, +15: platform of the elevated railway, door right.

The wreck: the carriage came from the right, through the buffer (x 58-60), tore the glass roof open from x 38 to 57, broke a piece out of the gallery (it lies at x 35-43 on the ground) and came to rest with its front on the terrace. Its end wall tore off and hangs from the stub of the gallery over the fountain (x 46-49.5): that is what says "train" from the ground. One axle lies at x 31.

Turned room (she still runs to the right; numbers here as drawn, from right to left): platform +15 -> down its end ramp -> past the broken buffer -> LEAP at x 57, 15 cells down to -1 -> fountain -> well -> hall -> street.
Tested with her real movement (`pics/leap.js`): running off and holding the way for 25 ticks or longer (0.4 s) lands in the basin after 1.05 s, x 46.9 to 52.1. 15 ticks or fewer land on the gallery at x 53.7-56.1. Jumping with the way held clears the hole (x 51.8): then roof of the carriage, terrace, and down through the inside is the longer other way, with the wheel as its reward. A third way down in the turned room: over the parapet (4 high, two jumps) and 18 cells down to the street. In the normal room the parapet leads only back to the start.

## 2. What was changed in the seed, and why
- The carriage lies with its FRONT up on the terrace and its TAIL down. Only so the wreck has a reason one can see: rails, broken buffer, hole, carriage, in one line.
- The right door leads onto the railway platform (+15), not onto a mere roof. The way out is a thing that goes on: rails, the rest of the train.
- Gallery +7 instead of +8, so that from the ground floor (she sees 9.4 up) the open lit tail is in the picture. Roof +14.
- The wheel can NOT be seen over the facade from the street: the picture there reaches +9 and the camera stands right of the wall. The neon sign on the street carries a drawn wheel instead; the real one is first seen from the upper half of the carriage, over the terrace.
- Hole in the roof x 52-57, hole in the gallery x 49-53.
- To get from the terrace onto the carriage one needs a step: the boarding stage of the wheel.

## 3. Everything she can stand on
| columns | height | what it is | what holds it |
|---|---|---|---|
| 0-8 | 0 | street, asphalt | ground |
| 8-26 | 0..+1..0 | threshold, marble hall floor, steps | ground |
| 14-19 | +4, boards | canopy of the round umbrella stand (extra) | its counter and 4 brass posts |
| 26-45 | 0 | stone floor of the well | ground |
| 35-43 | 0 to +1 to 0 | fallen gallery slab in two halves | rubble |
| 45-58 | 0 to -1 (slope 45-48), -1 | floor of the fountain basin, thin water | ground |
| 58-72 | 0 | cosmetics hall | ground |
| 72-76 | 0 to +7 | glass lift | two rails, cable, wheel at +11.8 |
| 53-72 | +7, slab 1 thick | gallery | iron columns at x 58.5 and 69.5, y 4.2; brackets to the back wall |
| 47-49 | +7, slab 1 thick | stub of the gallery, crushed under the tail | iron column at x 46, y 4 |
| 47-26 | +7 to +14 | floor of the carriage | tail on the stub, front on the terrace |
| 10-26 | +14 | roof terrace, tiles | front building |
| 11-15 | +17, boards | roof of the sweets stand (extra, archer) | its walls |
| 20-24 | +17, boards | boarding stage of the wheel | two steel posts |
| 26-41 | +19 to +14 | roof of the carriage | the carriage |
| 41-52 | +14 | steel plates of the rescue crew | beams on the crushed roof of the carriage, struts |
| 57-64 | +14 to +15 | concrete end of the line, end ramp of the platform | right building |
| 64-80 | +15 | railway platform | right building |
| 66-72 | +19, boards | canopy of the platform (extra, archer) | 2 steel posts, y 1.8 |
x 8-10 is a parapet, solid from +14 up to +18. x 76-80 is solid below the platform: end of the house.

**The carriage in numbers.** Floor line (47, 7) to (26, 14), roof line (26, 19) to (47, 12), 1:3. 22 long, 4.7 high square to its floor (the station's train is 4.3): it had to grow a little so that she fits. y from -1.5 to 1.6.
Use `p.ground([(26,14),(47,7)], -1.5, 1.6, deep=1.0, smooth=True)`; roof the same from (26,19) to (41,14). The grid stops her head between 3 and 4 above the floor, so draw the ceiling 3.5 above it. Under the gangway (x 41-47) all is filled between ceiling and +14: broken glass, bent ribs, truss, all near-black.
Cut open towards us: the front side is missing between floor and ceiling. Below the floor a skirt 1 high in the livery (train, stripe, train_low), above the ceiling a band 1.5 high (train, train_roof). Back side at y 1.6 with windows as real holes. Two bogies hang under it at x 31 and x 42, y 0.3 to 1.5, down to 2.2 under the floor. She can pass in front of them.

## 4. Picture by picture (normal room)
She sees 9.4 up and 3.6 down; the picture stops at -4.2.
1. **x 4, street.** ONE thing: the standing neon デパート, x 6.6, y 0.9, from +4.4 to +9, with a small neon wheel and an arrow under it. Behind, y 7: a long low wing of the store, one storey, cream stone, two big lit shop windows with 3 mannequins each (coat, umbrella, hat), striped cloth above, its top at +6. Above it the misty city. Below: `under`. Right: the hall stands open, warm. Night: windows and neon on the wet asphalt.
2. **x 16, hall.** ONE thing: the umbrella stand, a round counter with open umbrellas hanging under its canopy like flowers, teal, cream, one red. Behind, y 10: calm cream wall with one long diagonal of light, hat shelves only at x 20.5-23.5. Above: near-black ceiling at +7, two round lamps. Right: through the opening the rain column, far away and bright.
3. **x 29, well.** ONE thing: the great window, seen from the side, with the city; before it, at the right edge, the red tail lamps and the hanging bogie. Back wall left of the window: two storeys of arches (`arcade`), y 11, the lower ones lit shops, the upper ones shutters. Behind the carriage the wall stays plain.
4. **x 41, fallen slab.** ONE thing: the belly of the carriage slanting up to the left over her head, its lit windows, both bogies. Between x 37.4 and 40.2 the belly is torn open: amber light, the joists of the floor, a red bench that hangs out by one end; at night its light falls on the slab. Below her the slab with rim, rods, shards.
5. **x 52, fountain.** The poster picture. ONE thing: the column of rain, 4 wide, falling in front of the round top of the great window into the basin; left the open tail with warm light, right the broken gallery edge. Fountain figure (a stone crane, neck up, original) at x 51.5, y 4.6, 3.2 high. By day the light comes down the column as a pale shaft (new row `store_shaft`), at night a lamp under water and the lit tail do it.
6. **x 67, cosmetics.** ONE thing: the glass lift, a cage of light. Near-black gallery above at +6. Behind: a calm wall and one long glass counter with lit bottles, y 5. End wall x 76 onwards: dark, with a big pale 2F and an arrow up.
7. **x 70, +7, gallery.** ONE thing: the big half-round dial over the lift, y 3.4, +10.4 to +12. Behind her the toy shop: one wide lit window, y 8, with tin robots and a paper kite. Above: near-black underside of the roof at +13.
8. **x 57, +7, at the gap.** ONE thing: the open tail of the carriage at eye height, warm and bright, the rain between her and it. Behind: the arch of the great window. The broken edges lean back along the line of sight from the take-off, so no floor shows past x 53 and x 49; thin bars at most 0.3.
9. **x 42 and 10. x 32, inside.** ONE thing: the lit tunnel climbing left: benches, poles and straps. Straps and hanging signs hang straight down, so they stand askew to the carriage. Red seats. Through the back windows: first the well, from x 34 on the wet glass roof, and over the terrace the wheel. City, not wall, behind the windows from +11 up.
11. **x 21, +16, stage.** ONE thing: the wheel, hub x 16.5, y 7, +19.8, radius 4.4, ten round cabins, turning slowly. Left: tower with the back of the neon frame. Sweets stand x 11-15. A string of bulbs runs from the wheel's axle over the front of the carriage to the gangway and on: that is the arrow. Behind: all sky and city, and in the mist the boom of the crane of the rescue crew (foot x 30.5 hidden behind the wall, tip x 51.5, +28, y 14). It leans the way she goes, and the next plate hangs from it over the hole.
12. **x 32, roof of the carriage.** ONE thing: the view, the pale slope going down to the right to the hole. Glass roof left and right behind it (y 2.5 to 11, ridge +17 at y 7), lit from below at night. Old pantograph folded at x 28.5, y 0.6 to 1.4, low.
13. **x 47, gangway.** ONE thing: the hole: torn ribs, hanging panes, rain going down into light. Beyond it the bent rails and the broken buffer.
14. **x 59.5, end of the line.** ONE thing: the buffer, red and cream, broken in two, x 58-60.4, y 5 to 8. Its rails curl over the edge of the hole at y 2.2 to 4. Nothing of it nearer than y 2.
15. **x 73, platform.** ONE thing: the rest of the train, x 69 to 90, y 5.6, lit, its open end with a torn bellows. Station board ホーム, way-out sign. Rails and a lamp go on to the right behind the wall of the door.
Turned room, the same places from the other side; the leap picture is x 59 as drawn: a level edge, the rain and the light coming up out of the hole.

## 5. Depth
- -1.5 front edge of all floors; dark fronts below. In front of it nothing.
- 0 she. 1.0 to 4.5 lane and things with contact shadow: counters, fountain figure, planters.
- 4.5 back edge of gallery slab and of the platform. Basin: ellipse, x 45-58, cut at y -1.5, back rim at y 7.
- 5.2 to 8.2 the track on the right roof at +14, rest of the train on it.
- 8.5 to 11 narrow back gallery at +7, only x 26-41 and x 61-76. Not in front of the window.
- 11 back wall of the well. In it the great window: iron and glass, x 42.5-59.5, sill +1.2, springing +4, half circle radius 8.5, top +12.5. Bars few and thick, no fine net.
- Neighbours y 16 to 40, fog 0.25 to 0.6: seen in the street (x -14 to 5), in the great window (one round tower off its middle, two roofs, else mist), and over the roof (different heights, all below +19 between x 24 and 60 so the sky stays open).
- City of the game from 82 on: street, great window, everything on the roof.

## 6. Three tones
Near-black: `hall_dark`, `roof`, `under`, `navy` for ceilings, foundations, iron of roof and window. One pale warm wall: `lab_wall` / `lab_side` (hall, well, wing on the street). Misty city: great window and roof. The carriage is the fourth thing, green-grey outside, amber inside, and the only one of its kind.

## 7. Light
- Day: through the great window one broad slanted band (`hall_sun`, cut to the wall) on floor and left wall of the well, falling to the left; one in the hall from the door. `hall_ray` in the air of the hole.
- Night: carriage windows and inside always lit (`warm` rows), laying slanted light patches on gallery stub, terrace and well floor; lift cage; shop windows; `hall_pool` + `hall_cone` under hall lamps x 13.45, 20.6, lamps under the gallery x 67.15, 71.3, gallery lamps x 57.3, 62.9, platform lamps x 65, 73; bulbs of the wheel; lamp under water. Headlamps of the carriage throw one clear beam to the left over the terrace.
- Darkest spots to check at night: x 30-36 on the ground, terrace x 10-14, gangway x 44-50.

## 8. Signs (kit letters only: カ サ パ ト ー ホ ム ゲ コ リ ボ ン バ イ ス; Latin 1 2 3 R P A B C E F I O T U X)
The kit draws ー upright: write katakana from top to bottom (`word`), never in a row. デ is missing: in store.py put a KANA["デ"] into the dict of parts (テ made narrower, plus the two small strokes of ド). Do not edit parts.py.
Copy `hanging_sign` from decks.py (when=1 / when=2, writing with reads=1). way 1 = to the right as drawn.
| where | normal | turned |
|---|---|---|
| neon, street x 6.1 | デパート, arrow into the house | デパート, an umbrella instead of the arrow |
| brass letters on the front, x 12.5-22, +8.3 | デパート in a row (own function `row`, the long bar lies flat) | the same |
| hanging, hall x 11.3, bottom +4.9 | 2F, right | OUT, to the street |
| hanging, x 62.2, ground, bottom +3.5 | 2F, right | OUT, to the street |
| end wall x 76.2-77.6, ground | 2F, arrow up | 1F, no arrow |
| hanging, gallery x 59.9, bottom +10.6 | RF, left | 1F, right then bent down (to the hole beside her) |
| stage x 23.7, round sign on a post, +19.4 | arrow right (onto the roof of the carriage) | arrow that turns back (down and into the carriage) |
| plates x 46-48.6, board | ホーム, right | none (the way goes down here) |
| buffer x 60.8, y 2.4, round | none | big round lamp sign, arrow DOWN over the hole, plate OUT above it |
| red stripes (both edges of the lower gap, the plates at the upper one), bulbs over the hole, flood lamp on the plates x 50.4 | there | none |
| platform x 67.6-70.4, station board | ホーム | ホーム |
The way out at the right door is the lit sign of the gate itself (running figure, arrow right). It comes with the next room, so none was built here.
Shop names, small: コート, リボン (shops in the well), トイ (toys, gallery).
One red line: a red runner. Hall and well: narrow inlaid red band in the front edge (`red_line`). Lift: red sill. Gallery front, carriage skirt stripe, carriage roof edge, gangway handrail behind her (y 2.2), platform front. It never lies on something she cannot follow.

## 9. Dry roofs (never more than 7 in one picture)
```
S.wide(80); S.doors(0, 80, 15); S.mirror(-4, 84, -5, 24, deep=9.0)
S.dry(8, 26, 13.9, -8, 12)          # front building
S.dry(26, 32, 16.9, -8, 1.7)        # carriage, upper part (solid ceiling 17, 16)
S.dry(32, 38, 14.9, -8, 1.7)        # carriage, middle (15, 14)
S.dry(38, 52, 13.9, -8, 1.7)        # rest of it, and the plates; behind them it rains in
S.dry(26, 38, 13.9, 1.7, 12)        # glass roof behind the carriage
S.dry(57, 86, 13.9, -8, 12)         # right building
S.dry(66, 72, 18.9, -1.0, 4.4)      # platform canopy
```
Rain falls inside at x 52-57, and behind the carriage (y > 1.7) from x 38 on. The floors in the room's `dry` agree with this. If rain shows in front of the slanted carriage roof at x 26-32, that is the first thing to look at: the rain only knows level roofs.

## 10. Surfaces
Street `asphalt`, `street_line`. Hall and well floor `hall_floor`, hall inlay `lab_floor`; basin `water` (it mirrors), rim `lab_lip`. Rims `lip`, wood rims `wood_lip`. Iron `navy`, `navy_edge`. Brass `hall_gold`. Walls `lab_wall`, `lab_side`, `lab_flake`, `lab_drip`. Fronts below floors `under`, `under_drip`. Slab fronts `edge` or `lab_edge`. Every floor of the store has an edge of its own (`house_edge` in part1.py): pale rim, thin brass line, row of small mint tiles on a dark band, a few tiles missing. The red stripe (`hall_red`) is only on the platform, the carriage keeps `stripe`, the plates of the crew have one yellow line and no tiles. Carriage `train*`, `stripe`, inside `warm*`, `window_shade`, benches `store_seat`. Goods `cloth`, `cloth_b`, `cloth_c`, `bone` (mannequins). Wheel `hall_cream` rim and spokes, cabins `hall_teal`, `hall_gold`, two `banner`. Terrace `deck`. Platform `floor`, edge line `hall_gold`.
New rows, 14 (that is all we may have): `store_glass`, `store_shaft`, `store_halo`, `store_beam`, `store_shade` (all see-through), `store_tail` and `store_deep` (lights), `store_tile` (soaks), `store_inlay` (painted), and three with their own colours for every hour, so that they stay readable: `store_sign` (teal boards), `store_line` (letters and arrows on them), `store_seat` (red benches), and `store_mint` and `store_brass` for the edge of the floors (`store_brass` also for the big letters デパート). They are in `colours.json`. `store_deep` is the lamp under the water.

## 11. Parts to build, in this order
1. All floors with rims, dark fronts, back walls, great window. Then look: does the way read with nothing else?
2. The carriage: cut-open body, windows, seats, straps, skirt, tail with lamps, front, bogies. A third of all work goes here. Build it level in its own frame and turn it with `p.move` (18.43 degrees); check its floor line against the grid.
3. Hole, rain column (long thin `fall` strokes, 12 to 16, plus the shaft), basin with rings, crane.
4. Glass roof with torn edge, gangway, buffer, rails, rest of the train.
5. Lift: cabin in `S.part("lift", lift=0)`, x 72.1-75.9, y -1.4 to 3, floor plate at 0, back frame, lamp; shaft, dial, wheel standing still.
6. Wheel (`turn=(16.5, 7, 19.8, 5)`), stage, string of bulbs. Its cabins turn WITH it, so make them round with a round window, nothing in them that can stand on its head.
7. Street wing with windows and mannequins, neon, umbrella stand, signs both ways round.
8. Arcade shops, toy window, counter, sweets stand, canopy, neighbours. Then wear, drips, shards.
Budget guess, triangles: carriage 14,000, train rest 4,000, wheel 9,000, glass roof 6,000, street 9,000, goods 10,000, else 18,000.

## 12. Risks
- The dark block over the hall can become a big empty surface. It shows only +7 to +10 from the hall (brass letters) and +11 to +13 from the terrace (dark windows): keep it `under`.
- Inside the carriage the way is a slope of 21 cells with 3 to 4 cells of headroom: she bumps her head in a full jump. That is why no enemy stands there. If enemies follow her in, look at it.
- Seen from the ground the carriage is mostly belly. If picture 4 does not say "train", lower the skirt stripe and light the windows more; the tail with two red lamps has to do it in picture 3 and 5.
- The gangway fill at x 41-47 between carriage and +14 is a solid wedge in the grid; it must look like truss and crushed glass, not like a block.
- The lift code is in this copy now; the test player rides it.
