# cistern: the storm-water works under the city

A gatehouse on a wet street leads to the rim of a round concrete shaft, 29 cells wide and 29 deep. Through its broken roof one shaft of light falls with the rain into still water.
At the foot a hall of giant pillars stands in the same water, and behind the pumps the works open on the river and the misty city.

This is the place as it is built (25 Dec, after the third pass). Files: `plan.py` (makes the room file), `way.txt` (15 spots for each way round), `art/blender/cistern.py` (made from `pics/part1.py` and `pics/part2.py` by `pics/b.sh`), `leap.js` (what happens at the hole), `pics/map.png`, `pics/map_leap.png`, `NOTES.md` (where the work stands).
Heights: 0 = the street, height = 12 - row. Width 84, 33 rows. Left door row 12, right door row 23 (-11).

## 1. The way
1. x 0-5, height 0: **street**, rain. x 5-8: slope up to +1 (the flood sill of the gatehouse).
2. x 8-14, +1: **through the gatehouse**, 5 high, dry, warm light behind a window.
3. x 14-21, +1: **the rim of the shaft**. The gallery is broken off at x 21, the other half begins at x 25. The light falls through this hole.
4a. **The leap**: off the edge at x 21, 16 cells down into ankle-deep water, 1.2 s. Lands at x 21.7-23 (key let go) or past the hoist on the slipway, x 32 (key held).
4b. On foot: hop over the 4 cells (one short jump is enough), x 25-29 gallery at +1, x 29-38 **ramp down** to -2, where it is cut off.
5. Off its end on to the **old inflow pipe** (x 40-43, -5) at the right wall, down to the **lower gallery** (x 30-43, -7), and **back to the left** under the ramp.
6. x 27-30: **the hoist**, from -7 down to -15. She steps off to the right.
7. x 14-31, -15: **the basin**, water. x 31-37 slipway up, x 37-45 **threshold** at -13, under the lower gallery and **through the arch**. x 45-51 slipway down.
8. x 51-61, -15: **the pillar hall**, water, 13 high. The workers' scaffold round the second pillar (x 55-61, -11).
9. x 61-67: slipway up under the raised **sluice gate** (wall x 62-65, 4 to 6 high). x 67-74, -13: **pump room**, 7 high, the round mouth.
10. x 75: out into the rain. x 74-80 slope up to -11, x 80-84 **the river quay**, right door.

Turned round (`cistern~`, x' = 84 - x; left and right here as in the normal plan): in from the river, down through pumps and hall, over the threshold; **hoist up**, right along the lower gallery (away from the exit), pipe, up on the ramp, **back to the left**, hop through the light, gatehouse, street. Without the hoist nobody gets higher than the scaffold: it is the turn. A miss at the hole costs 16 cells, with the hoist next to where she lands.

## 2. What she can stand on (nothing else gets a pale rim; the scaffold has none, because it leads nowhere)
| columns | height | what it is | what holds it |
|---|---|---|---|
| 0-14 | 0, slope 5-8, +1 | street, flood sill, gatehouse floor | the earth |
| 14-21 | +1, 1 thick | left half of the gallery | left shaft wall, round pillar at x 19, y 2.2 |
| 25-29, ramp 29-38 | +1 to -2, 1 thick | right half of the gallery and the ramp | round pillars at x 25.7 and 36, y 2.2, down to the water; at x 38 the ramp ends in a clean cut; behind the rail there a lamp post (y 2.8) with an arm to x 40.8 |
| 40-43 | -5 | end of the old inflow pipe, 2 thick, blind lid at x 40, flat grating on top | comes out of the right shaft wall, lies on two saddles on the gallery |
| 30-43 | -7, 1 thick | lower gallery | right shaft wall, the pillar at x 36 |
| 27-30 | -7 / -15 | platform of the hoist: brown planks, a yellow and black strip at both ends and along the front; a dark joint (x 30-30.17) between it and the lower gallery | its frame: two steel posts behind her (y 3.15) from the water to -0.2, cross beam with a wheel |
| 14-31 | -15 | floor of the basin (no geometry: the pool) | |
| 31-51 | slipway, -13, slipway | threshold under the arch | the ground |
| 51-61 | -15 | floor of the hall (the pool) | |
| 55-61 | -11, boards | the workers' scaffold | three steel tubes at y 2.05 with brackets to the front: no post stands before her |
| 61-74 | slipway, -13 | pump room floor | the ground |
| 74-90 | slope, -11 | the quay of the river | embankment wall that stands in the water |

Solid in the grid but not reachable: gatehouse house (x 8-14, +6 to +10), shaft roof (x 14-21 and 25-45, +7 to +8), right shaft wall x 43-45 (+7 to -8), hall ceiling -2, sluice wall x 62-65 (down to -9), pump room ceiling -6, street over all that at 0.

## 3. Depth plan
- Front edge of every floor y -1.5. Lane to y 3. Galleries end at **y 3.0**; red handrail at y 2.8.
- **Shaft wall**: straight sides to y 13, then half a circle, middle (28.5, 13), radius 14.5, back at **y 27.5**, of 13 flat pieces. So deep that from the rim one sees down to the arches at the water. On the left it comes to the front of the picture, on the right it is cut with the earth.
- Its rings: a ledge at +0.4 to +1.3 and one at -7.9 to -7.35. Between them joints and what is left of the old lorry ramp, on brackets and with a red rail: from x 33, y 25 at -4.2 round to the left wall at -7, broken at both ends. Above: a tall window in each piece, +1.9 to +9.2, behind it the misty city. At the foot an arch in each piece up to -8.35: through them one sees the pillars of the hall and pale mist. Dark stain to -11.4, green to -13.7.
- The middle piece has no openings. It carries the **gauge** (a bar for every cell, a red one for every fourth) and right of it, dark and about 3 cells high, the figures **1, 2, 3** at the heights of the three floors: the 1 stands on the ledge that is level with the rim.
- Roof: slopes from +7 at the front to +10 at y 3.6, then flat, near-black, thin ribs; the hole is x 21-25, y to 6.2, with bent bars and a piece of grate that hangs on the left.
- **Hall**: pillars 3 thick with a collar and an open head, rows at y 4.5, 13.5, 22.5, 31.5, 40.5, 49.5, every 9 cells (x 49 and 58 in the first row), also behind the arches of the shaft. Fog 0 / 0.10 / 0.24 / 0.38 / 0.52 / 0.66. End wall y 62, fog 0.8. Towards the river (x 64) it is open in arches.
- **Pump room**: back wall y 9. In it the **round mouth**: middle x 70.3, height -9.7, radius 2.8, thick ring, and the turning wheel. Behind it the river and the city.
- Fronts of floors that stand in the water: a stain line and algae, on threshold and pump room also a course of tiles with a few missing.
- Outside, x 75 on: right face of the works, quay with rail, lamp and one bollard, works boat at y 8.6, gate towers at y 34 and far bank at y 46 in fog.
- Street: gatehouse front, brick house y 7.4-13, fence and open barrier, houses y 22-27 in fog. Over the hall: street with two lamp posts at y 5.8, houses at y 15-31 in fog.
- **One sheet of water for hall, basin and river**: `S.pool(14, 90, -15, 70)`. It mirrors truly, also in front of her. It draws see-through patches as if they were solid: near water they are cut into thin strips (`clear`), and lamp light on walls is paint.
- Section cuts (left of x 13.3, over the hall): `under`, wall joints, three old pipe ends in one group.

## 4. Picture by picture
The ONE thing is in bold. The numbers are the spots of `way.txt`, line 1.
1. *Street*: **the round hatch sign** on the gatehouse, 2.6 across, a ring of light with a drop and waves; the lit window under it. Warning lamps, open barrier. スイドー (waterway) on the corner.
2. *Gatehouse*: **the lit control room**, a man who has nodded off before his dials.
3. *Rim*: **the light** through the hole, far behind it the wall with 1, 2, 3. Two lit signs of about the same size: the falling figure on her side, "2, right" on the other. Red rail bent down at the broken edge.
4. *Gallery*: the same from the other side; under her the wheel of the hoist.
5. *Ramp*: **the curve of the wall** with its windows. The red rail runs down to the cut, where a lit "3, down" hangs from the arm of a lamp post.
6. *Pipe*: **the end of the pipe**, yellow hand wheel, bolts. No sign: two pools of light and pigeons lead left to the hoist. Right of the wall the street above the hall.
7. *Lower gallery*: **the hoist** in its yellow frame, behind it the light.
8. *Basin*: **the light where it lands**: green island with one tree (x 18-26.6, y 3-7, never on the lane), everything upside down below. A string of water from a broken rain pipe on the pillar x 25.7. From here one does not see the hole in the roof, only the light.
9., 10. *Slipway and threshold*: quiet. Dark gallery above, arches behind; through the arch the first giant pillar.
11., 12. *Hall*: **the pillars**, each row behind paler. Two work lamps and a generator, warm light on the two nearest pillars, birds in the water of the way. The scaffold stays dark.
13. *Pump room*: **the round mouth with the slowly turning wheel in it**, one pump, gauges, the red line on the wall.
14., 15. *Quay*: **river and city**, lamp post, boat; the running man of the next room.

## 5. Light
- The beam (`cistern_beam`): two see-through layers at y 6.17 and 3.9 and four streaks at y 6.1; x 21.5-24.8 at the roof, 18.4-25.8 at the water. By day pale, at night amber (street lamps). Light on both broken edges.
- On the shaft wall two broad bands of day (`cistern_sun`), one hard edge on the first pillar of the hall.
- `sun=0` for the walls and signs inside.
- Warm lamps: under the roof x 15.4, 31.4, 36.6; under the ramp x 32.2; on a post at the cut end of the ramp, x 40.4; on the shaft wall three, on its sides two; over the threshold x 34.2, 39.2, 44; hoist: two on the frame and one in the cabin; hall: work lamps x 51.6 and 54.4 and small far ones; pumps two; quay, street and upper street one or two each. Each with a pool on floor or wall.

## 6. Three tones
1. Dark: roof, ceilings, section cuts, front of floors, shade of the pillars.
2. Pale concrete: shaft wall, pump room wall.
3. Misty mint: windows, beam, mist behind the pillars, round mouth, river.
**Red** is the handrail, from the rim to the quay, bent at the hole; at the broken edge of the lower gallery it turns down to the slipway. Plus the stripes at the two edges of the hole and the line on the wall of gatehouse and pump room. **Yellow** is the hoist and what the workers brought. Yellow and black strips are only on its platform, never on a fixed floor.

## 7. Colours
14 rows of my own, worked out by `pics/colours.py`: `cistern_wall`, `cistern_beam` (clear), `cistern_pillar`, `cistern_cap`, `cistern_dim`, `cistern_stain`, `cistern_algae`, `cistern_moss`, `cistern_moss_b`, `cistern_wheel`, `cistern_orange` (light), and three for paint: `cistern_lit` (lamp on the wall), `cistern_sun` (day on the wall, gone at night), `cistern_glow` (lamp on a pillar). All that stands in lamp light has night colours of its own, or it turns violet at dusk.

## 8. Roofs and wet floors
Seven `S.dry` (line 38 of the source). Left out is x 21-25: there it rains down to the water. Room file: dry `[8,21,4,32]`, `[25,75,4,32]`.
`S.mirror(-4, 88, -15, 14, deep=8)` for street and quay. Two `S.spout`: at the roof hole x 25, and at the broken rain pipe x 25.1, -8.1, whose string reaches the water. The game lets strings longer than 6.9 cells fade out, so one string from the roof to the basin is not possible.

## 9. Signs
As one sees them. Floors are called 1 (rim), 2 (lower gallery), 3 (water). All of them are lit. 6 in the normal room, 5 in the turned one.
| where | normal | turned |
|---|---|---|
| gatehouse x 11, +8 | ring, drop, waves | the same |
| x 18.6, over the rim | an edge, a falling figure over waves, arrow down | nothing |
| x 27.4, over the other side | 2, right | OUT, right |
| x 39.9, on the arm at the cut end of the ramp | 3, down | nothing |
| x 41.6, on the wall over the pipe | nothing | 1, up and right |
| hoist, above, -5.3 | 3, down | nothing |
| hoist, over the wheel, -1.5 | nothing | 1, left |
| hoist, below | OUT, right | 1, up |
| sluice x 63.5 | running man, right | 1, right |

No signs at the pumps, in the arch and on the lower gallery: lamps, pools of light and pigeons lead there.

## 10. Risks
- **The view down**: at the rim the picture shows only 3.6 cells below her feet at her own depth. The sign with the falling figure, beam, rings, gauge and the figures 1, 2, 3 have to tell her that it goes down 16 cells and that she may leap.
- With the key held she falls past the hoist and lands on the slipway (played twice). If the platform is on its way it may catch her halfway. Harmless.
- The hop over the hole on the way up is the only place where a miss costs much.
