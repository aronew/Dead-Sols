# The look

A frame from an anime film: one thin line, flat colour, hard shadows, and nothing blurred. These rules were measured from the four pictures that set the direction.

1. **One line.** Outlines are 2.1 pixels wide at 1080p, lines inside a shape two thirds of that, far things a little less. Always near-black, always sharp, never thicker for effect.
2. **Two tones per surface.** One in the light, one in shadow, with a clean edge between them. No gradients, no texture. Only the sun may glow.
3. **Shadows are shapes.** The sun stands high on the right, and its shadows cut across walls and floors as big diagonal shapes. They do more for a picture than any detail.
4. **Quiet surfaces, busy things.** Walls stay empty. Detail lives in rails, pipes, signs, cables and machines, and sits in groups with calm between them.
5. **Few colours, one red.** Every time of day has a handful of muted colours. Red is saved for small things that matter: the sash, a stripe, a tree, a vending machine.
6. **Distance is paler colour.** Far things lean towards the sky. They are never blurred. There is always some air behind the hero, so she never drowns in a busy wall.
7. **Drawings are held.** The game runs at 60 steps a second, but every drawing stays up for two to eight of them. Wind-ups are held long, blows snap.
8. **Effects are drawn too.** Swings are crescents, hits are stars, water flies off the blade as drops. All flat, all with an ink edge. What is light itself, a beam or a muzzle flash, is as bright at night as by day.
9. **Colours say who.** Cream and teal belong to the hero's blade and to the beam of her laser. Gold is the big cut. Her other guns flash cream and orange. Violet, dark blue and lime are the light on a weapon that has been worked on: violet for clean cuts, dark blue for heavy hits, lime for fast hands. With one step it is a thin line, with two it is full. A red glint means a blow is coming.
10. **The biggest blow is staged like a film cut.** The place falls dark, one negative frame, a few frames of pure ink, then colour again. It is short and rare, and N switches it off.
11. **The screen stays free.** Life is five cream circles. Words appear only while they are needed.
12. **What can be stood on has a pale rim.** One thin, light edge along the front, on concrete, wood, steel and tiles alike. Nothing else in front has one, so a glance is enough.
13. **Water mirrors in strokes.** Never a smooth mirror: horizontal strokes that swing a little, and at night long broken columns of light.
14. **Blood is a shape too.** Flat red with one dark tone, no gloss except a few light flecks while it is wet. Machines lose black oil. Rain washes both away.
15. **A weapon is one picture.** Every drawing of her gets the same one, turned but never redrawn, with the line of rule 1 around it. Each has a shape of its own that can be told from far away.

## Sizes

| | |
|---|---|
| One cell | 83 pixels at 1080p, on the plane where the hero runs |
| Screen | 23.1 by 13 cells |
| Hero | 2.2 cells tall |
| Drawings | 144 pixels per cell, so they stay sharp on screens up to about 1870 pixels high |
| Camera | 16 cells away from the hero, a real camera, so near things slide past faster than far ones |

## The day

A place is built once. All rooms of an area share one file of colours, `game/art/station/palette.json`. It holds one row for every material: in the light, in shadow, underside, ink. The first hour is painted by hand. `art/hours.py` works out the others from a few words per hour, such as which tint the light has, and every row can be overruled by hand.

The result is one small picture with a column for every stop of the day. The game reads it between two columns, so every colour glides from one hour to the next and nobody ever sees the light change. A whole day takes about ten minutes; dawn and dusk go slower than the rest.

| Stop | Colours |
|---|---|
| Night | Blue, a big moon, stars, warm lamps |
| First light, 5:40 | Violet, the sky glows low down |
| Sunrise, 6:20 | Rose and apricot, violet shadows |
| Morning, 6:50 | Peach sky, long warm light |
| Forenoon, 8:00 | Cream, the first green in the sky |
| Noon, 10:00 to 15:00 | Pale green and cream, high contrast |
| Golden hour, 16:50 | Gold light, blue shadows, big clouds |
| Dusk, 18:10 | Orange light, purple shadows |
| Afterglow, 19:10 | Dark violet, the lamps take over |
| Rain, by day | Teal and warm grey, cream light, lit windows |
| Rain, at night | Dark green, wet lights |

- **Weather comes and goes by itself.** Clouds draw together before the first drops. At dawn and dusk they always break, even in the rain, so nobody misses the sun.
- **Two neighbours should not be opposites.** Pink that turns into green passes through grey. Put a stop in between.
- **Windows light up one by one.** The rows under `evening` say when.
- **The sun and the moon** stay where open sky is seen most, some four cells above the middle of the picture.

## Another area

An area is a district with a light of its own: other colours, another sky, another city far away. It says how it differs from the station, in `art/areas/NAME.json`, and `python3 art/area.py NAME` paints the rest. The head of `art/area.py` explains every word of that file.

- **Hours of its own.** The first one is the picture the area was made from. Each starts from an hour of the station and is moved from there: the tint of the light and of the shade, how pale the distance looks, how dark the ink is. Any row can be painted by hand on top.
- **Colours of its own.** Signs, holograms, a pale plaster. Their names begin with the name of the area.
- **Its own time.** An area can stay at the hour and in the weather it looks best in. The light still glides, slowly, between two hours that lie close together.
- **The station's colours in its light.** `NAME/palette.*` begins with the rows the station had when the area was made. `art/area.py` leaves them as they are, because the places know their colours by number, so rows for a new place can be added at the end at any time. When the station gets new rows, run `python3 art/area.py NAME lent` for all four: it writes them in the light of each area to `NAME/lent.bin`, and no place has to be built again.
- **Its own far city.** `NAME_city` and `NAME_clouds` take the place of the station's as soon as they exist.
- **Its own gate.** `NAME_gate` stands between two of its places and before the platform, in place of the thick wall of the city ([rooms.md](rooms.md#the-gate-of-an-area) says how it is measured). Old Town has a brick house on timbers with a rusty fire door pushed aside on its rail, the River Village dark boards on river stone under a small roof of tiles with horns, the Harbour a wet bulkhead of steel with a lamp on each side, the White Towers a slab of white stone with a line of light. Each has a lit window in its passage, so that nobody takes it for the end of the way.
- **One sky.** The moon over the village and the amber globe over the towers belong to the whole area, and each place paints them where its picture wants them. Near a wall between two such places both draw them in one and the same spot (`_one_sky` in `game/src/scenery.gd`). The game knows the moon by its row, `NAME_moon`, and the globe as a solid drawing of light that stands still more than 40 cells behind her.

A room says where it belongs with `"area": "NAME"`. Rooms that were painted in the station's colours can stand in any area, and wear its light there. To see that without changing a room:

```bash
godot --path game -- --rooms=decks --area=NAME
```

Four areas have two places each:

| Area | Its light | Its first place | Its second place |
|---|---|---|---|
| `harbour` | blue night and rain | under a skybridge, up through a glass hall, over a wet roof past a giant hologram, down to the quay | `stacks`: along the beam of a crane and through its driver's cabin, two giant carps of light outside, back over the roofs of those who live in the containers, a long leap into the hold of a ship, and out over the quay |
| `towers` | clear noon, later a golden afternoon | up a beam of light, past the small lantern that throws the great globe into the sky, down to an airfield | `atrium`: over still water into a hall, back up a hanging ramp, up the outer wall on a cleaner's platform, over the garden on the roof, and down a round shaft past a spiral of white wings to the pool |
| `oldtown` | dusk | from the noodle bar over rusty roofs to the projector of the tiger, along a broken railway, down into the canal | `bathhouse`: over a long tin roof, down a hatch into a bath hall where the tiger lies in the water, past the boilers and out over the coal |
| `village` | night, mist and a full moon | along a walk of planks, under the houses, up on a hoist to a mask carver's gallery, over the roofs, and one long leap down to a drowned road. In the water everybody is still there | `rainbridge`: a covered bridge on stone arches, three times: over its roofs, back through its street of shut stalls, and on below from pier to pier. In the water its market is open |

A run has one area at a time. With `--stops=` the rooms of several areas follow each other. When the last room of a stop is `platform`, a train waits there, in the light of that area and before its city: it takes her on, the picture closes, and she rides on in it ([district.md](district.md#the-train)). When she gets off, everything of the area is put away, and the next one is opened in the dark. Without a train she walks on. `res://tests/stops.tscn` checks both ways, that each area comes in its own colours, and that nothing is left over, but leaves the ride out.

```bash
godot --path game -- --stops=harbour,platform/towers,platform/oldtown,platform/village,platform
godot --headless --path game --fixed-fps 60 res://tests/stops.tscn -- --stops=harbour,platform/towers,platform/oldtown,platform/village,platform --only=none
```

`GAME=places web/build.sh` builds a page of its own with the four of them. There one picks which comes first.
