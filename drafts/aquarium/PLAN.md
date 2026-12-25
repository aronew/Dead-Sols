# The aquarium: plan, as built

A big city aquarium, half abandoned, still lit. One giant tank glows blue through three floors. One narrow round tank is empty, broken, and rained into.
She goes along the foot of the giant, comes back through a glass tunnel in the middle of it, rides a round lift, and crosses over its open water to the roof.

Ground: `plan.py` -> `game/rooms/aquarium_01.json`. 80 columns, height = 27 - row. Scenery: `art/blender/aquarium.py`. Colours: `colours.py`. Spots for pictures: `way.txt`.
Pictures of the ground: `pics/map.png`, `pics/map_turned.png`. No stairs. The turns are rocks to hop up (right) and a lift (left).

## 1. The way, normal room (up)

| | columns | height | what |
|---|---|---|---|
| 1 | 0-9 | 0 | Plaza, outside, rain. Diving bell as ticket booth, round neon with the spotted fish, a waiting tram |
| 2 | 9-19 | 0 | Through the open doors into the entrance hall. Whale skeleton overhead, turnstiles, map |
| 3 | 19-27 | 0 to -2 | The hall floor sinks gently (1:4). The tank opens up on the right |
| 4 | 27-41 | -2 | Foot of the tank. 14 calm cells before one big pane. First fight |
| 5 | 41-51 | -1 | One step up: podium with the yellow submarine; pale end wall 49-52 with a round window |
| 6 | 51-64 | -1 to 0, 2, 5 | Penguin cove, open to the misty city: a slope, one long rock (55-61, height 2), one high rock (61-64, height 5). **First turn** |
| 7 | 57-42 | 7 | Hop back to the left onto the end of the glass tunnel, a balcony over the cove |
| 8 | 42-27 | 7 to 6 | Tunnel through the middle of the tank. A steel crown (heights 12-15) lies on it: over it is water, solid in the grid |
| 9 | 27-15 | 6 to 8 | Slope up 27-19, lift hall 19-15 |
| 10 | 15-11 | 8 to 16 | Round brass lift. **Second turn** |
| 11 | 15-43 | 16, 17, 16 | Landing 15-19, bridge 23-39 at 17 over the open water |
| 12 | 43-52 | 16 | Pump deck: shark cage, crane with net, two filters. The glass roof has broken off at 52 |
| 13 | 52-65 | 16, 17, 16 | Arched open footbridge, high over the cove. Rain, city |
| 14 | 65-70 | 16 | The lid of the empty tank. Its hatch stands open: a real hole, x 66 to 69, 11 cells down to the sand. One cell of old grating on each side, with a pale front edge, the same gold and black stripes and a small lamp. She hops over it |
| 15 | 70-80 | 16 | Roof terrace, right door at 16 |

**Turned room (down).** She starts on the terrace. At the very edge of the hole stands a large lit sign (somebody who dives, arrow down). Light comes up through the hole, and the lamp on the footbridge is almost out. If she just runs on, she falls: 11 cells
into the empty tank, onto its sand (height 5), out through the broken pane, over the rocks into the cove, along the foot of the tank, out over the plaza.
If she jumps over the hole: footbridge, bridge, lift down, tunnel, balcony, cove. Both ways meet at the cove. The drop is the normal way now, the long one is for those who jump.

## 2. Everything she can stand on besides the floors

| columns | height | thing | rests on |
|---|---|---|---|
| 5-8, boards | 3 | Lid of the old iron **diving bell** (ticket booth) | three feet on the plaza |
| 43-48, boards | 2 | Deck of the yellow **research submarine** | two steel cradles on the podium |
| 43-48, boards | 18 | Lid of the **shark cage** | the cage stands on the pump deck |
| 65-66, boards; 69-70, solid | 16 | What is left of the **grating** over the empty tank | upper steel ring of that tank |
| 55-61, 61-64, solid | 2, 5 | **Penguin rocks**: pale moulded crust with a broken lower edge, dark foundation below | ground |
| 64-70, solid | 5 | **Sand** in the empty tank | its steel rim and plinth |
| 64-65, solid, heights 9 to 16 | - | What is left of the thick glass of the empty tank. It ends over the way out | hangs from the end of the footbridge |

What holds the floors: two dark posts at x 27.4 and 41.6 (y 3.5-4.3), a beam behind the tunnel floor, a post with braces at x 54 under the tunnel end, steel beams under every floor, an arch of steel under the footbridge.

## 3. Depth

- Floors: front y = -1.5. Lane to y 4.4 at the foot, 3.2 in the tunnel, 1.8 on the bridge, 2.2 on the footbridge, 8 on terrace, 14 on the plaza.
- **The tank is really deep:** x 21 to 49, y 4.6 to 22 (tunnel: from y 3.2, bridge: from y 2), z -2.8 to 16.4. Painted far wall, two painted end walls (the same bands of blue go round the corner, and the rocks lean on them), sand floor, water surface seen from above and from below.
- Layers from the back: far wall, far shafts of light (y 19), far weeds (20), **two big fish (y 14; one low at z 3 for the foot, one high at z 9.5 for tunnel and bridge)**, near shafts (11), shoals (7.6 and 11.6), rays (9 and 10.5), near weeds and rocks (8).
- Big fish: 15 long, own kind. `ride` 3.5 cells to and fro in about 55 seconds, because it does not turn round. The shoals are wheels (`turn`), so they always swim forwards.
- Back walls: old front hall y 8.6, entrance hall y 8, lift hall y 7 (tall windows to the city), end wall y 4.6. Cove: plaster ice at y 5-9, behind it the city and two houses in the mist (y 24 and 34).
- House under the terrace: dark, three lit windows, a pipe. Plinth of the empty tank: dark, one round drain.
- Nothing nearer than y -1.5 except floor fronts. The game puts its own gate wall at both doors, with a running figure and an arrow: that is the last picture of the room, so the terrace has no sign of its own for the way up.

## 4. One thing to look at per picture

Plaza: neon. Entrance: skeleton. Foot: the big fish. Podium: submarine. Cove: pale rocks and the city. Top rock: round mouth of the tunnel. Tunnel: fish again. Lift hall: brass lift.
Bridge: water with a fin in it. Pump deck: broken roof. Footbridge: the city. Grating: the empty tank below. Terrace: the way out.

## 5. Light

- Day: one slanting patch in the entrance hall, one in the lift hall on each floor, slanting shafts in the tank, sun and hard shadows on the cove wall and rocks.
- Night: the tank is the lamp (blue light on floor and ceiling at the foot, on the tunnel floor, ripples on the wall over the water). Warm lamps: street 2, doors, entrance hall 2, bell, submarine, under the tunnel end, cove 1 and its second arm over the top rock, lift cabin, lift hall, three enamel lamps in a row over the bridge (x 22.6, 28.6, 34.6), footbridge 1 (only the way up), terrace 2. In the sand of the empty tank two floodlights that shine up at the lid: one sees what is left of its bars lit from below, and the light goes out through the open hatch, both ways round. In the turned room the whole empty tank is filled with that light.

## 6. Signs (texts `reads=1`; arrows in parts of their own `when=1` / `when=2`, never `reads`, or they point the wrong way in the turned room)

| where | way up | way down |
|---|---|---|
| wall of the entrance hall, x 19 | 2F, on and then up | EXIT, left |
| foot of the tank, x 39, under the ceiling | 2F, right | EXIT, left |
| end wall over the round window, x 50.5 | 2F, up to the right | EXIT, left |
| rail of the tunnel end, x 55.4 | 2F, left | EXIT, right and back |
| lift hall below, x 17 | 3F, left and up | 1F, right |
| landing above, x 17.3 | right | 1F, left and down |
| **top rock, x 62, lit, under the second arm of the cove lamp** | 2F, left: here the way turns round | EXIT, right |
| terrace, x 70.8, lit | - | diver, down |
| on the pier over the doors, x 10.1, lit | - | running figure, left |

(Directions as in the normal drawing; the turned room mirrors them.) Every board has a thin pale line inside its edge, so that teal boards stand out from the blue. **A strip of painted water** (blue, small waves on top) along the front of every floor of the way, inside the house, on the rocks and on the footbridge. The red line of the city is only on the plaza and on the terrace. Other red: the bell, one poster, one lifebelt.

## 7. Rain

`S.dry(11, 52, 23.6, ...)` glass roof, with water running off its broken edge at x 52; `S.dry(9, 52, 15, ...)` over the tunnel floor; `S.dry(9, 52, 6.9, ...)` over the ground floor. Plaza, cove, footbridge, grating, empty tank and terrace are wet.
The room file says the same: `dry` [11,52,3,11] and [9,52,12,30].

## 8. Own colours (14 rows, `colours.py`)

aquarium_deep, _far, _mid, _top, _weed, _bed (water, light rows), _ray, _glow (see-through), _fish, _belly, _spot, _gold (light, with dark ink), _sand, _coral. The water is bluer and deeper than the mint city, so the two do not run together.

## 9. Known limits

- From the long rock one can reach the tunnel end with the second jump. That saves the high rock, not the turn.
- The big fish never turns round; it drifts forwards and backwards very slowly.
- The gate of the game hides about two cells of the plaza and of the terrace.
