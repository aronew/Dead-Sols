# theatre: what stands (ground and scenery, brought up to date by the builder)
(25 Dec: some numbers here changed in the second pass, see "Numbers in PLAN.md" in NOTES.md.)

A big old playhouse, cut open, seen from where the audience sits: she runs over the stage in front of a painted night sea, with a huge paper moon above it.
A hoist takes her up to the lighting bridge that passes right in front of that moon, she leaves through the loft door under the eaves, turns round over it, and runs back over the roof in the rain, where the skylight is broken and the moon shines up through the hole.

Files: `plan.py` makes the room (run `REPO=<this copy> python3 plan.py`), `check.sh` runs every check, `checks.txt` is its last answer, `drop.js` / `drops.txt` say where she comes down when she goes through the holes, `way.txt`, `art/blender/theatre.py` (the scenery), `rows.json` (14 colour rows, already in the palette of this copy), `pics/map.png`, `pics/map_turned.png`.
Heights are Blender z. Row = 30 - height. Width 78. In the turned room x' = 78 - x.

## 1. Way (up)
| | columns | height | what |
|---|---|---|---|
| 1 | 0-13 | 0 | alley in the rain, costume van, stage door |
| 2 | 13-15 | 0 | through the outer wall (4 high; the tall chimney stands on it) |
| 3 | 15-18 | 0 to 1 | short ramp for costume rails |
| 4 | 18-28 | 1 | dressing room, 10 long, ceiling at 10 |
| 5 | 28-31 | 1 to 2 | prop ramp, under the wall beside the stage (x 29-31, open from 2 to 6) |
| 6 | 31-48 | 2 | the stage. Moon, boat, light on the floor |
| 7 | 48-56 | 3 | painted rock: a wooden platform |
| 8 | 56-62 | 2 | right wing, stacked scenery, scene dock open to the city |
| 9 | 62-66 | 2 to 11 | stage hoist (lift 0) |
| 10 | 62-46 | 11 | lighting bridge, to the left |
| 11 | 46-41 | hole | 5 wide. A held jump is enough (lands at 40.2) |
| 12 | 41-37 | 10 to 11 | the broken end of the bridge: four cells of boards that hang down |
| 13 | 37-24 | 11 to 10 | bridge, then fly gallery on the wall, from x 27 one down |
| 14 | 24-17 | 10 | out through the loft door on to the roof of the dressing rooms, rain |
| 15 | 15-17 | 13 | shoulder of the chimney: turn, hop |
| 16 | 21-24 | 16 | the eaves over the door she came out of |
| 17 | 24-30 | 16 to 18 | tiled slope |
| 18 | 30-44 | 18 | roof |
| 19 | 44-49 | hole | broken skylight, 5 wide |
| 20 | 49-60 | 18 | roof, big sign OPERA that faces us |
| 21 | 60-66 | 18 to 16 | slope down |
| 22 | 66-78 | 16 | flat roof of the paint workshop next door, covered footbridge, door |

No stairs at all. Turned round: down the same way, or off the skylight. She who runs off the edge and keeps the key held falls 16 cells in one go, 1.13 s, to the stage (x' 40.6). She who only steps off lands on the end of the bridge (x' 29.5, height 11) and sees the second hole right in front of her. That is why the two holes only overlap at x 44-46 (bridge open x 41-46, roof open x 44-49). Do not "correct" this.

## 2. Everything she can stand on besides the floors
| columns | height | what | held up by |
|---|---|---|---|
| 5-10, boards | 3 | roof of the costume van, `cars.van(S, "costume van", 5, 10, 0)`. Body reaches 4.9 to 11.1 | its wheels |
| 32-36, boards | 4 | cabin roof of the painted boat (stage prop, plywood, on a low trolley) | trolley on the stage |
| 48-56, solid | 3 | painted rock: boards on trestles with a cut-out rock front | the stage |
| 37-41, boards that slope | 11 to 10 | broken end of the bridge | one rod still holds, the other has snapped |
| 15-17, solid | 13 | brick shoulder of the chimney | the outer wall |
| 52-59, boards | 21 | gangway for the people who service the big sign | the sign's steel legs, at y 2.2 |

The chimney (x 13-15, up to 25) is a wall, nobody gets on it. Nothing else may have a pale rim. Never put a thing to stand on on the stage between x 36 and 48 that is higher than 2, and nothing at all on the bridge: from there one could reach the next floor.

## 3. The landmark
Paper moon: disc at x 44, y 9, z 10.4, radius 3.4 (`theatre_moon`), flat craters, one tear mended with a patch, a gold ring round it. It hangs from a bar of its own (z 15.35, x 38.6-51.4), so that no rod ends in the air under the hole in the roof. The camera stands 2.86 over her feet, 16 in front. Three pictures, all looked at by day, dusk and night:
- from the stage (x 40-46): whole, between the two halves of the bridge.
- from the bridge (x 41-47): right behind her, only its foot goes behind the bridge.
- from the roof (x 40-47): its upper edge shows in the hole.

## 4. Picture by picture (spots of way.txt)
1. **x 3, alley.** Costume van with a crescent, stage door under a red awning, playbill, neon, first look into the dressing room.
2. **x 21, dressing room.** Three mirrors with bulbs, three big masks, two rails of costumes. Sign ACT 1.
3. **x 32, on to the stage.** The reveal: curtain, boat, moon.
4. **x 42, middle.** Moon in the gap of the bridge. A work lamp in the skylight sends a slanted beam down to a pool at x 36-41: that is where the long leap ends. Wet boards at x 44-48, it rains in there.
5. **x 53, on the rock.** Moon at the left, curtain and hoist at the right.
6. **x 60, wing.** Sign ACT 2 with an arrow up, flats, a wide gate to the city, hoist, and the cut-open paint workshop next door (a half painted sun).
7. **x 56, bridge.** Spotlights on the back rail, sign ACT 3 with an arrow to the left.
8. **x 47, at the hole.** Her in front of the moon.
9. **x 33, gallery.** Pin rail with ropes, big wheel, pale opening to the rain.
10. **x 19, outside.** Chimney with two pale arrows: up, and back over the door. Lamp under the eaves.
11. **x 16, shoulder.** 12. **x 28, slope.** Two lit dormers. 13. **x 42.5, skylight.** 14. **x 55, sign OPERA.**
15. **x 73, end.** The old broken moon behind a tarpaulin, water tank, covered footbridge with lamps. The game's own gate wall begins at x 75.75 and carries the green runner, so there is no second one.

Turned (line 2 of way.txt): 1 = 15, 2 = 14, 3 = the skylight with a red arrow down on a board, 4-7 = the long way for people who jumped over it, 8-11 = stage, 12-14 = dressing room, alley, street.

## 5. Depth
- y -1.5 front of all floors. The bridge is narrow (to y 1.6), so one sees moon and sea behind it.
- Stage: puppets and seat backs at y -3.5 (below the floor line), footlights on the stage front, boat y 0.4-2, rocks y 2.7, curtain y 3.35, waves y 4.5-7.5, mountain y 8.4, moon y 9, back cloth y 12. At x 57 a dark wall ends the painted sea.
- Dressing room wall y 7, gallery wall y 8, back wall of the wing y 10 with its gate at x 57.7-65.6, z 3.2-11, the city behind it.
- Roof: tiles from y 4.6 to a ridge at y 8.4. At x 60-78 only a railing.
- Next door, x 68-76.4: the workshop, z 4.2-13.4, back wall y 5; under it a brick strip with two cellar windows. Nobody can get in, a fire wall (x 66-68) stands in between.

## 6. Signs and arrows
Own `letters` in theatre.py (O and U drawn anew, those of parts.py have a nick). Each hanging sign has two texts:
- `when=1`: ACT 1 right (x 26.7), ACT 2 up (x 59.7), ACT 3 left (x 57.4), two pale painted arrows on the chimney (red was lost on the brick at noon and at dusk).
- `when=2`: OUT with an arrow along the turned way at the same places, an arrow down on a board in the skylight, an arrow down on the shoulder of the chimney.
- A red line (`stripe`) along the front of every floor of the way. On the stage the footlights take its place. In the turned room it bends down over the edge of the skylight.

## 7. Dry
```
S.dry(13, 21, 9.9, -8, 12); S.dry(21, 30, 14.9, -8, 12); S.dry(30, 44, 17.9, -8, 12); S.dry(49, 60, 17.9, -8, 12)
S.dry(60, 75, 15.9, -8, 12); S.dry(44, 49, 17.9, 4.6, 12); S.dry(74, 90, 20.0, -8, 4)
```
Rain falls through the hole on the bridge end x 46-49 and the stage x 44-48. S.doors(0, 78, 16); S.wide(78). The `dry` of the room file agrees.

## 8. Three tones and colours
Near-black: ceilings `hall_dark`, foundations `under`, wings and loft `lab_deep`. Pale and warm: `plaster` in the dressing room, moonlit sea and back cloth on the stage. City: alley, dock gate, loft door, roof.
| surface | rows |
|---|---|
| alley | `asphalt`, `edge`, `brick`, `stone` for the parapet |
| dressing room | floor `hall_floor`, wall `plaster`, skirting `hall_teal`, mirrors `pane`, bulbs `lamp`, costumes `cloth`, `cloth_b`, `cloth_c`, masks `bone` and `banner` |
| stage | `theatre_board` top, `wood_dark` front, `wood_lip` rim |
| curtain, seams | `theatre_velvet`, cord `theatre_gold`. Darker than the red of the marks on purpose |
| scenery | `theatre_sky`, `_haze`, `_hill`, `_sea_a` (far) to `_sea_c` (near), `_moon`, `_moon_mark` |
| light | beam `theatre_beam`, on the floor `theatre_spot`; lamps `hall_pool`, `hall_cone`; by day `hall_sun` |
| bridge, hoist | `navy`, `navy_edge`, rim `deck_lip`, rods `cable`, hoist frame yellow |
| roof | `tile`, `tile_edge`, `navy_edge`, rim `lip`. Not one red field |
| audience | `theatre_seat`, puppets `lab_deep` |
| next door | `brick`, `stone`, inside `warm`, `warm_deep`, `lantern` |

## 9. Risks
- The bridge can eat the moon seen from the stage. If so, move the moon, not the bridge.
- Outside at x 17-21 there are only four cells between chimney shoulder and door: she has to understand "up and back over the door".
- The level pieces x 36-48 and x 17-37 carry the leap and the gallery: no new thing to stand on there.
- Headroom is 4 in the stage door (x 13-15), under the wall at x 29-31 and at the top of the hoist. No enemy stands there; at the spots it is 5 or more.
- The lift is new in the game. How it feels to ride it for 9 cells nobody has judged.
