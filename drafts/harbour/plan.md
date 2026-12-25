# The harbour of light: plan of the first place

For the one who builds it. SW is `/tmp/claude-0/s/214224207069/scratchpad/sw`. All numbers are cells (1 cell = 1 metre): **x** to the right, **y** into the picture, **z** up. z 0 is the deck at the left door. In the room file: row = 27 - z.

| What to look at | Where |
|---|---|
| The way in 13 pictures (the owner gets this sheet) | `SW/out/harboura/story.png`, single ones in `SW/out/harboura/story/01.png` to `13.png` |
| The turned room in 12 pictures | `SW/out/harboura/turned.png` |
| The ground plan | `SW/out/harboura/map.png` |
| The room file, and the script that writes it | `SW/harboura/game/rooms/harboura_01.json`, `SW/harboura/plan.py` |
| Every solid of the pictures with its numbers | `SW/harboura/tools_own/place.py` (one function per part: pier, deck, hall, tower, lift, roof, bow, quay). If this plan leaves something open, take it from there |
| New figures, ready to copy | `SW/harboura/figures/` (section 7) |

**The one trap in the numbers.** The game puts her feet at **76 %** of the picture's height (`const FEET := 0.76`), not at 72 % as BRIEF.md, DISTRICTS.md and `where.py` say. So the eye stands 3.38 over her feet; she sees 9.9 up and 3.1 down. In the owner's picture her feet are at 87 %. To keep every thing at the same distance from her, things of the owner's picture are taken 0.76 / 0.87 = 0.874 times as large. All numbers here are worked out for that. `where.py` gives slightly other ones: do not mix them.

---

## 1. The idea

A water bus harbour at night. The city has built a **walk of light** here: people come to see the giant woman of light over the water. One goes along the deck, under a lit bridge, into a round glass hall, up a ramp, over the bridge past her face, up in a glass lift and over the roof, where a paper crane of light seems to stand in her open hand. Then one leaps down to the low quay where the boats lie.

**The secret, which nobody says and everybody can see:** the giant is the picture of a small doll in the hall. The crane of light is the picture of a small folded paper crane in a glass box. Small one and giant move in the same moment. This is one rule for all three districts (the tiger of the old town is the picture of a stray cat): every giant picture of light is thrown by something small and real, and the way leads past it.

**Three colours of light, each with one meaning:** cyan = the cranes = this is the way. Coral = the woman. Warm yellow = inside, people. Nothing else shines (only the teal sign of the owner's picture).

**Why she has to go over the roof:** the short way from the hall to the boats, a door on the landing, is shut for the night (dark, grating down). So the way is the walk of light, and the leap at its end.

**Why the way turns round by itself:** the hall is round, its ramp is a spiral. Whoever goes up arrives looking back to where they came from. The bridge leads back over the deck because it links the hall to the lift tower, and the roof leads right again because it is the roof of all that.

---

## 2. The way

Pure running, without a fight, 16.8 s (run with exact physics, door to door). Spots as in `way.txt`.

| s | x | z | She does | She sees |
|---|---|---|---|---|
| 0 | 0 to 24 | 0 | runs along the wet deck | the owner's picture. Nothing in her way, no enemy |
| 2.1 | 24 to 35 | 0, -1, 0 | down into the dip under the bridge and up again | the lit stand, umbrellas, over it the bridge with people |
| 3.3 | 35 to 41 | 0 | into the hall | the doll in her ring of light, over it the giant's face |
| 3.9 | 41 to 56 | 0 to 5 | up the ramp | doll, giant and paper crane in one picture |
| 5.6 | 56 to 53 | 5, 6, 8 | turns, one jump up to the edge of the gallery (2 to 3 up, 3 across) | crane sign at the edge, beak to the left |
| 6.2 | 53 to 30 | 8, 7 | left: gallery, slope, bridge | the giant fills the glass |
| 8.6 | 30 to 26 | 7 to 17 | lift 1 takes her up by itself | first the wall and the name ヒカリ, then the whole city |
| 10.8 | 26 to 45 | 17, 16, 17 | right over the roof, wet, open sky | giant and crane apart |
| 12.7 | 49 | 17 | the photo spot | the crane stands in the giant's hand |
| 13 | 53 to 65 | 17 to 13 | down the slope to the bow | the line of lanterns that runs down from its end |
| 14.4 | 65 to 78.5 | 13 to -7 | the leap: 20 deep, 1.33 s | quay, boats, black water come up to meet her |
| 15.7 | 78.5 to 90 | -7 | right along the water, out | lit water bus, the next crane far ahead |

The leap is safe for everybody. Just running off the bow she lands at x 78.6. With a jump at the edge at 80.2. With two jumps on the roof of the shelter (z -4, x 82.3 to 83.3), and runs off it. Whoever only steps off the end without speed lands on the terrace under the bow or on its bench (z 9 or 10) and runs on from there to the quay (x 80). Nothing to hit, nothing to miss.

**The turned room** (`harboura~`, x' = 90 - x, she comes in at the quay): 12.3 s.

| s | x' | z | She does | She sees |
|---|---|---|---|---|
| 0 | 0 to 16 | -7 | right along the quay | the giant's hand at the upper right, the lantern line that leads up |
| 1.4 | 16 to 20 | -6, -5 | over the crates, by running alone | |
| 2.6 | 25 to 29 | -7 to 9 | lift 2 takes her up 16 | through the glass into the hall: ramp, palm, people |
| 4.9 | 25 to 22 | 9, 10 | steps left onto the terrace and its bench | crane sign, beak to the right |
| 5.1 | 25 | 13 | one jump to the right, pulls herself up on the bow | |
| 5.5 | 25 to 57 | 13, 17, 16 | up the slope, over the crest and the roof | at x' 37.2 the photo spot, mirrored |
| 8.7 | 57 to 64 | 17 | step, terrace, over lift 1, which is up by then | |
| 9.8 | 64 to 70 | 16, 17 | balcony and its parapet | the whole owner's picture from above, mirrored |
| 10.4 | 70 to 81.7 | 17 to 0 | the leap: 17 deep, 1.2 s | she falls into the owner's picture |
| 11.6 | 81.7 to 90 | 0 | right along the deck, out at the pier | |

**The second way** in the turned room: whoever stops on lift 1 (x' 60 to 64) is carried down to the bridge and goes over gallery, ramp, hall with the doll, dip and deck. It is longer, calmer and has the secret in it. Both ways end at the same door.

---

## 3. Everything she can stand on

Each one is a real thing, and something holds it. Pale rim along the front edge of all of these, and of nothing else.

| What | x | z | y | What it is made of, what holds it |
|---|---|---|---|---|
| Deck | -6 to 24 | 0 | -1.5 to 0.75 | wet steel. Front: plate 0.95 high, then set back to y -1.2 down to z -1.6. Stands on round piles, 0.4 thick, at x 2.1, 7.1, 13.2, 19.6 (y -1.3 to -0.7), down into the water. The bolted plates sit over the piles |
| Slope, dip, slope | 24 to 27 to 32 to 35 | 0, -1, 0 | -1.5 to 0.75, from x 27 on to 3.0 | the same steel. It goes down so that carts pass under the bridge; the puddle never dries here. Piles at 25.6, 31.4 |
| Roof of the stand | 28 to 32 (boards) | 2 | -1.1 to 2.9 | an awning of sheet metal, 0.22 thick, on the stand's walls (stand: x 28.5 to 31.5, y 1.3 to 2.8, z -1 to 1.55) |
| Hall floor | 35 to 60 | 0 | -1.5 to 13 | warm stone, polished. Under it the quay wall of the old harbour: dark blocks from z -1.6 down into the water, x 35 to 60.5, front y -1.3 |
| Ramp | 41 to 56 | 0 to 5 (1:3) | -1.5 to 1.6 | slab 0.65 thick: the front half of the spiral. Its lower end lies on the floor until x 43. Handrail at y 1.6 |
| Landing | 56 to 60 | 5 | -1.5 to 5 | the same slab, fixed in the wall x 60 |
| Bench round the palm | 56 to 58 | 6 | -1.35 to 1.2 | a wooden trough with rounded corners, palm in it at (57, 1.4), 3.2 high |
| Gallery | 45 to 53 | 8 | -1.5 to 2.4 | slab 0.62 thick, hangs on two posts of the glass drum (y 2.4). Rail at y 2.4 only. Its free end is open; a chain hangs down from a post at y 1.4, so the gap has a reason |
| Slope, bridge | 45 to 41 to 26 | 8, 7 | -1.5 to 2.4 | the same slab. Held by the drum at x 41 and by the slim pylon at x 25.6 to 27 (y 1.6 to 3.0, from the water to z 15.4) |
| End wall of the bridge | 25 to 26 | 6 to 16 | -1.5 to 2.4 | the shaft wall of lift 1 |
| Balcony | 20 to 26 | 16 | -1.5 to 1.4 | 0.6 thick, on two short brackets to the pylon (from z 14.4 at x 25.6 to z 15.4 at x 22.4; any lower and they show in the first picture) |
| Its parapet | 20 to 21 | 17 | -1.35 to 1.2 | a stone trough with low bushes. Pigeons live here |
| Terrace over the lift | 30 to 33 | 17 | -1.5 to 2.6 | block 1.6 thick: in it the wheel of lift 1 and a tank |
| Roof | 33 to 41 | 16 | -1.5 to 2.6 | slab 0.6 thick, on the posts of the bridge glass (every 3.2) |
| Slope, crest | 41 to 45, 45 to 53 | 16, 17 | -1.5 to 2.6 | the walk winds round the outside of the glass drum. Behind it, y 2.6 to 13, the glass roof of the hall, lit from below |
| Slope to the bow | 53 to 65 | 17 to 13 (1:3) | -1.5 to 2.6 | the same slab; rests on the wall x 60 to 61, the last 4 stand out freely |
| Terrace under the bow | 65 to 68 | 9 | -1.5 to 1.6 | 0.6 thick, on two brackets to the posts of lift 2 and one post at (67.6, y 1.9) down to the quay |
| Its bench | 66 to 68 | 10 | -1.3 to 1.0 | a long box bench for people who wait for a boat |
| Quay | 61 to 96 and on | -7 | -1.5 to 2.6 | stone slabs, edge 0.75 high over the water |
| Crates | 70 to 74 and 71 to 73 | -6, -5 | -1.2 to 1.2 | post crates under a net: two below, one on top |
| Roof of the shelter | 82 to 86 (boards) | -4 | -1.2 to 2.0 | water bus stop, two posts at (82, 1.8), (86, 1.8) |

Heights: bridge 7 over the hall floor and 8 over the dip, gallery 8 over the hall floor, roof 9 over the bridge, crest 9 over the gallery. **One exception:** the ramp comes up under the gallery, so at x 44 to 53 only 3 to 5 cells are free over it (3 at x 50 to 53, as in the car park). Enough to run, no enemy stands there.

**Beside the way, near** (scenery, nobody stands on it):

| What | Where |
|---|---|
| Pylon | x 25.6 to 27, y 1.6 to 3.0, z -9 to 15.4 |
| Glass drum of the hall | middle (49.5, y 3), half axes 11 x 10, rear half only, z 0 to 16.4: plinth 0.9 high, a post every 20 degrees, beams at z 7.6, 12, 16.3 |
| Rear half of the spiral | along the glass, 2 wide, from the landing (z 5) to the head of the bridge (z 7) at x 39 to 41; rail on its inner side |
| Wall between hall and quay | x 60 to 61, y -1.5 to 10.5, from z -9 up to the slab of the roof (z 13.8, no slit). Windows inside: y 0.6 to 10, z 1.0 to 4.4 and 6.2 to 11.4. Outside, to the quay: the same and z -5.6 to -2.4 |
| The shut door to the boats | in that wall on the landing: y 2.6 to 4.6, z 5 to 8.2, dark glass with a grating, no light; leave the windows out there. The same dark door on the outside, seen from lift 2 |
| Store shutter under the landing | x 60, y 2.2 to 7.6, z 0 to 3.6, dark |
| Tubs with palms | (44.6, y 8.5) 3.0 high, (55.4, 5.4) 3.4, (57.8, 4.6) 2.8; tub r 0.8, 0.7 high |
| Lantern line | from a mast at the bow (64.7, y 1.9, top z 17.2) to the lamp on the quay (79.6, y 2.2, z -2.2), sag 1.6; lanterns every 1.1, three small cranes among them |
| Lamps on the quay | posts at x 68.2, 78.9, 91.5, y 2.1, 4.5 high, arm to the right |
| Bollards | x 66.4, 76.2, 87.2, y 2.0, r 0.26, 0.5 high |
| Boats | water bus, lit: x 79.8 to 90.6, y 5.2 to 8, deck z -6.1, cabin to z -3.8. Dark one: x 64.6 to 73.6, y 6.4. A third: x 95 to 105, y 5.4 |
| Shelter | bench x 82.7 to 84.7 (y 0.9 to 1.5), timetable x 85.0 to 85.8 (y 1.8, z -6.2 to -4.6), glass behind |

---

## 4. The first picture: x 0 to 23

Camera x 11.55, eye z 3.38. It stands still until she is at x 9.6. **She can only stand on the deck. Everything else is scenery behind her.** Nothing of ours may show here: the bridge begins at x 25, its balcony at x 20 is above the picture (z 15.4), the stand and the doll are outside. Test at x 4.6 (the spot of the owner's picture).

| thing | depth y | x from, to | z from, to |
|---|---|---|---|
| **PIER, left, close** | | | |
| pier: front face | 0.9 | -0.2, 2.8 | -0.1, 10.2 |
| pier: its paler side (runs back to y 3.2) | 0.9 | 2.8, 3.2 | -0.1, 10.2 |
| overhang, underside black | 0.9 | -0.2, 3.5 | 4.2, 6.5 |
| steel door | 0.9 | 0.4, 1.6 | -0.1, 3.3 |
| lamp over the door | 0.9 | 0.6, 1.6 | 3.5, 3.8 |
| hazard stripes on the side face | 0.9 | 2.6, 3.1 | 0.9, 1.8 |
| two copper pipes, upright | 0.8 | 1.5, 2.0 | 5.6, 10.2 |
| pipes bend to the left | 0.8 | -0.1, 2.0 | 5.3, 5.7 |
| **FAR PROMENADE** | | | |
| rail | 42 | all along | -7.0, -6.4 |
| its edge above the water | 42 | all along | -7.8, -7.0 |
| water that mirrors | 41 | all along | -8.5, -7.6 |
| bollard 1 | 42 | -3.3, -2.9 | -7.0, -5.3 |
| bollard 2 | 42 | 8.7, 9.1 | -7.0, -5.3 |
| bollard 3 | 42 | 17.7, 18.1 | -7.0, -5.3 |
| bollard 4 | 42 | 27.8, 28.3 | -7.0, -5.3 |
| bollard 5 | 42 | 44.1, 44.5 | -7.0, -5.3 |
| person 1 with umbrella | 42 | 4.6, 6.6 | -7.0, -4.2 |
| person 2 | 42 | 22.2, 24.1 | -7.0, -4.2 |
| person 3, farther | 42 | 34.8, 36.2 | -7.0, -4.8 |
| person 4 | 42 | 48.9, 51.1 | -7.0, -3.9 |
| **ROUND BUILDING and what stands with it** | | | |
| top roof, left end | 50 | -20.8 | 16.4 |
| top roof, right end | 50 | -2.2 | 11.9 |
| window band 1 | 50 | -19.2, -2.2 | 7.2, 13.1 |
| narrow band 2 | 48 | -18.2, 0.2 | 2.1, 5.1 |
| windows with palms | 47 | -3.6, -0.1 | -1.2, 2.1 |
| upright window strip | 47 | -8.2, -6.4 | -7.9, 2.6 |
| tall windows | 46 | -3.4, 5.6 | -7.7, -2.2 |
| low annex | 48 | -0.3, 8.8 | -8.1, -0.8 |
| cyan paper crane | 50 | -19.2, -5.0 | 16.1, 27.9 |
| **SIGN TOWER** | | | |
| tower | 57 | -2.0, 5.1 | 7.9, 33.0 |
| cream sign | 56 | 0.2, 3.4 | 10.4, 28.3 |
| far skybridge, lit, 7 dark people in it | 56 | 2.9, 17.8 | 2.5, 6.6 |
| **CORAL WOMAN** | | | |
| whole | 60 | 17.4, 52.4 | -3.5, 33.2 |
| face | 60 | 29.8, 37.5 | 23.5, 31.6 |
| hand | 60 | 43.3, 52.4 | 16.5, 21.0 |
| her palm (a point) | 60 | 47.6 | 18.1 |
| low dark houses before her foot | 50 | 13.7, 33.7 | -8.5, -1.7 |
| **PAVILION and teal sign, right** | | | |
| disc roof, left tip | 44 | 33.6 | 0.5 |
| disc roof, upper edge at the right | 44 | 53.8 | 5.6 |
| lit oval opening in it | 44 | 38.4, 43.7 | -1.6, 0.7 |
| pillar 1 | 44 | 38.8, 40.1 | -7.4, -1.6 |
| pillar 2 | 44 | 43.8, 46.6 | -7.4, -1.6 |
| upper windows | 46 | 47.7, 55.2 | -0.7, 1.9 |
| tall windows | 46 | 47.7, 55.2 | -7.7, -1.8 |
| teal sign | 57 | 57.2, 60.3 | 6.4, 27.1 |
| its dark tower | 58 | 50.6, 63.6 | 4.6, 33.4 |
| **FAR TOWERS** | | | |
| big dark tower behind the woman | 72 | 19.3, 47.6 | -4.6, 39.1 |
| tall tower with the mast | 95 | 8.3, 18.1 | -6.7, 40.6 |
| mast | 95 | 12.5, 13.0 | 40.6, 46.9 |
| pale tower left of it | 110 | 1.9, 6.7 | -8.0, 38.5 |
| **THE DECK** | | | |
| its top, a thin band | -1.5 | all along | 0.0, 0.4 |
| its front | -1.5 | all along | -1.0, 0.0 |
| ledge line on the front | -1.5 | all along | -0.6 |
| bolted plate 1 | -1.5 | 2.1, 2.8 | -0.7, -0.0 |
| bolted plate 2 | -1.5 | 7.1, 7.8 | -0.7, -0.0 |
| bolted plate 3 | -1.5 | 13.2, 13.9 | -0.7, -0.0 |
| bolted plate 4 | -1.5 | 19.6, 20.3 | -0.7, -0.0 |

Exact places of the figures (they come out on the owner's picture within a few pixels):

| Figure | call |
|---|---|
| The giant | `S.hologram("giant", "woman_lifts", 34.95, 60, -5.73, 38.9, "coral")` : face x 29.8 to 37.5, z 23.5 to 31.6; palm at (47.6, 18.1) |
| The far crane | `S.hologram("crane far", "crane_still", -12.0, 50, 16.15, 11.9, "cyan")` |
| Cream sign | `S.figure("rain moon", "rain_moon", 1.83, 56, 10.1, 18.6, rows, reads=1)` |
| Teal sign | `S.figure("sea city", "sea_city", 58.8, 57, 5.9, 21.7, rows, reads=1)` |
| People with umbrellas | y 41.8, z -7; `umbrella_man_far`, `umbrella_woman_far`: x 5.6 (high 2.8), 23.2 (2.8), 35.5 (2.15, looks left), 50 (3.1) |

What `where.py` and the picture do not tell:
- **The far promenade lies 7 lower than the deck.** That is why its people are so small and stand so low in the owner's picture. It has the same height as our quay (z -7), and there is one water: z -7.6. The whole harbour hangs together.
- **The round house: its bands of windows slant,** because its floors are ramps, as in our hall. It is the twin of our hall. Three drums: middle (-16, y 62), r 11.3, z 6.5 to 13.3; (-15, y 61), r 13, z 0 to 7; (-15.6, y 60), r 13, down to the water. Its top roof is 4.5 higher at the left end than at the right end; the bands follow.
- **The pavilion roof is a disc that is really tilted** towards us: middle (57, y 57, z 0.7), 23.5 x 11.5 half axes, its near edge 4.4 higher than its middle, rim 1.5 high. Only so one sees its underside, as in the picture. Lit oval in it at (41.2, y 47, z -0.35), 6 x 2.5.
- **The pier** is left of everything: front face y 0.9, the paler side runs back to y 3.2. The game puts no wall at the left door of the first room of a run, so the pier has to close the place by itself: build it on to x -8 and up to z 20, with a plain flat roof, a rail and two vents (in the turned room one sees that roof from the balcony, it is the goal). When the harbour is a later room, the game's own wall stands there. Make `harbour_gate` of the same concrete, with the copper pipes, so that both look like one thing. Try a room before it too: wall and pier must not stand in each other.
- **The other end needs the same.** When the turned room is the first of a run, nothing stands at the quay door. Build a second pier of the same concrete there: x 89 to 97, y 3.4 to 5.0, z -9 to 20, no door, no lamp. It stands in the water between quay and water bus, the quay runs on in front of it to x 140. In the normal room the game's wall hides it.
- **The far city does not follow our floor** when this is the first room of a run (`SW/cities/NOTES.md`, "city zero"). Its foot must be hidden behind the low houses at y 50 and the mist. Look at that line in the first picture.
- **The rim of the deck is warm here** (`#f0b48c`, the light of the city on wet steel) up to x 24, then it goes over to the usual pale blue.
- Behind the giant stands the large dark tower (y 72). It makes her readable. Keep it calm: only 3 of 100 windows lit.

---

## 5. What stands in which depth

| y | What |
|---|---|
| -1.8 to 1.3 | the game's walls at the doors, 4 high |
| -1.5 to 3 | the way: deck, ramp, bridge, roof, quay, lifts |
| 0.9 to 13 | pier, stand, doll, paper crane, palms, glass drum of the hall (middle (49.5, y 3), half axes 11 x 10) |
| 5 to 9 | boats at the quay |
| 3 to 41.9 | black water, z -7.6 |
| 42 to 45 | the far promenade, z -7: rail, lamps every 9 cells, people with umbrellas |
| 45 to 58 | round house, pavilion, low houses, sign towers |
| 60 | the giant |
| 62 to 72 | dark towers that belong to the picture |
| 82 and on | the far city of the area (`harbour_city`), paler and paler |

Continue the promenade, the low houses and the towers to the right as far as x 140 (the camera goes to 78.45, at y 42 one then sees up to x 120) and to the left as far as x -50. To the right of the pavilion: low houses x 66 to 99 and 121 to 146 (y 50, tops at z -2 to -4), behind them the far city, and as the goal of it all the **next hall with the next crane** at (109, y 60): `S.hologram("crane next", "crane_still", 109, 55, 10.2, 12.5, "cyan")`. She sees it from the bow on: that is where it goes on.

---

## 6. Each stretch is a picture

"Eye" is the middle of the picture (x, z). Numbers 1 to 12 are the pictures of the sheet.

**1 The harbour on a rainy night** (x 0 to 23, eye 11.55, 3.4)
- Near: the wet deck, thin, with the broken strokes of all lights. Middle: water. Far: the owner's picture.
- To look at: the giant. Then the crane, then her own small figure in front of it all.
- Light: warm windows left, coral light on the water and on the steel in the middle, cyan far left. Hard shape: the black underside of the pier's overhang.
- Calm: the dark towers. No fight here.

**2 Under the lit skybridge** (x 24 to 35, eye 30, 2.4)
- Near: the stand, a lit box in the dark: somebody sits in it, umbrellas to hire hang in a row (red, cream, teal, red, grey), counter at z 0. Over it the black underside of the bridge with one thin warm line of light along its front edge. Middle: pylon. Far: only the lower half of the giant; her face is hidden by the bridge. That makes one want to see it again.
- To look at: the lit stand and its mirror in the puddle.
- Hard shape: the shadow of the bridge on the deck from x 26 to 41, sharp edge.
- First sign: crane at x 36.2, beak to the right.
- Fight: dip x 27 to 32, archer on the stand's roof. Behind them water and mist: calm.

**3 The giant is this small doll** (x 35 to 41, eye 39.2, 3.4)
- Near: the doll in her basin with the ring of coral light, the lens behind her (section 7). Middle: hall floor, palm. Far: the giant's face, free over the bridge, exactly over the doll. Her body in between is cut by the bridge.
- To look at: the doll. One look up shows the giant with the same face.
- Warm line under the bridge. The ring lays a coral light on the floor round the basin, hard edge.

**4 Up the ramp in the hall** (x 41 to 56, eye 50.5, 5.6)
- Near: the ramp, its underside black with a warm line along the edge. Middle: doll left, paper crane in its glass box on a column in the middle, with the cyan beam going up; the second half of the spiral behind, with people. Far: giant with face, hand and body. Right: the inner wall with a tall grid of warm windows (offices of the harbour).
- To look at: doll, giant, crane: the whole secret in one picture.
- Hard shapes: the triangle of shadow under the ramp; the grid of the window bars laid over the landing.
- Calm behind: glass and mist. Fights on the gallery above, not on the ramp.

**5 One hop, then back to the left** (x 60 to 53, eye 52 to 55, 9.4)
- Near: landing, bench with the palm, the free end of the gallery with the sign, beak to the left. Behind the bench the shut door to the boats, dark. Over her the ring of the glass roof with the beam through it.
- To look at: the edge of the gallery: the brightest rim in the picture, and the sign.
- She has room: 3.4 cells across, the jump takes her 5.7.

**6 Over the bridge, past her face** (x 53 to 30, eye 35 to 50, 10.4)
- Near: a long quiet floor. The light of the giant falls through the glass in **slanting coral patches with hard edges**, the posts between them throw thin shadows. Middle: posts every 3.2, one rail of light at the foot of the glass. Far: she, as large as the glass, from the collar to the pin in her hair. **This is the near moment.**
- To look at: only she. Two dark people stand at the glass at x 33.3 and 34.2, a low bench x 30.6 to 32.6. **Nobody and nothing between x 36 and 41**: there she fills the glass.
- Fight: x 34 to 40, against the calmest background of the place.

**7 Up in the glass lift** (x 26 to 30, z 7 to 17)
- Near: cabin of glass and thin steel, 4.2 high, lamp in its roof. Left the wall with the name ヒカリ (upright, warm, x 25.1 to 25.9, z 9.35 to 12.85). Up here the ceiling of the bridge passes (z 15.4), then the sky opens.
- To look at: the moment in which the city comes up. In the opening one looked up at the giant, now one stands before her face.

**8 Out on the roof, in the rain** (x 30 to 45, eye 38, 19.4)
- Near: wet dark roof with a low rail at y 2.6, behind it the warm glow of the glass roof, flat like a lit pond. Far: the giant, the large crane right of her hand, both free. Tops of the towers, sky.
- Fight: x 35 to 41 and 45 to 53 behind the photo spot. Background: dark tower and sky.

**9 The crane lands in her hand** (x 49, eye 50.9, 20.4)
- A round plate in the floor (steel, cyan ring, two feet painted on it) at x 49, y 0.4. Who stands on it and looks right sees the foot of the crane exactly on the giant's palm. When she lifts her hand (every 12 s), it touches the crane.
- Test at a moment in which the hand is neutral (0, 6, 12 … s on the clock): palm at 0.70 left of the middle of the picture and 0.48 under it; foot of the crane at 0.69 and 0.39. If it is off, shift the crane, not the giant.
- Nothing else in this picture. No sign, no person, no lamp.

**10 Down to the end of the roof** (x 53 to 65, eye 62, 18.3)
- Near: the slope, rail at y 2.6 ends at x 64.2. Crane sign at x 63.2, beak to the right. At the end a slim mast (64.7, y 1.9, up to z 17.2); from it a line with paper lanterns and three small cyan cranes runs down out of the picture.
- Far: giant and crane left behind, the next crane right ahead.
- She sees: the roof ends, light goes down there, and there is nothing in the way. That is the whole invitation.

**11 The long leap, down to the quay** (x 65 to 78.5; the camera is at the landing before her)
- Left the wall of the hall with its lit windows, the lift under the bow. Right along the lantern line down: crates, dark boat, quay with pools of lamplight, the lit water bus. At the upper left the giant's hand, as if it had let her go.
- Calm: the black water between the boats, exactly where she comes down.

**12 Along the black water, and out** (x 78.5 to 90, eye 78.5, -3.6)
- Near: wet stone, two lamps (x 78.9 and 91.5) with hard round pools of light. In front of the quay the water, in it everything stands on its head. Middle: water bus with people behind its windows, shelter with bench and timetable. Far: pavilion from below, promenade, the next crane.
- The way out: the quay goes on under the wall. A lamp strip in the passage, dark inside. No other door.

**The turned room** has the same pictures mirrored. Its own ones:
- **T1, the quay as the first picture:** water bus left, the lantern line rises to the right up to the bow, the hand of the giant at the upper right. All point to lift 2.
- **T2, in lift 2:** past the end of the wall (x 60 to 61, one cell wide, dark) one looks into the lit hall like into a lit ship: ramp, palm, people, crane beam, giant. The hall is cut open towards us all the way, so nothing may stand there in front of y -1.5: no facade, no post, no curtain.
- **T3, the balcony** (z 16): the owner's picture from above. From the parapet one sees the deck, the crane, the cream sign; the far bridge is level with her while she falls.

---

## 7. The two small originals

**The doll.** A mechanical greeting doll, as old houses have them at the door: porcelain face and hand, black hair with a brass pin, vermilion cape. 1.72 high, smaller than the heroine.
- Basin: round, middle (39.45, y 3.2), 1.55 x 1.25 half axes, 0.72 high, dark stone. In it a ring of coral light (r 1.38 to 1.05), dark in the middle.
- She stands in it: hem at z 0.74. Three flat figures over each other, a hair apart:
  `S.figure("doll cloth", "doll_cloth", 39.45, 3.200, 0.74, 1.72, …)`, `"doll_skin"` at y 3.197, `"doll_hair"` at y 3.194.
  Colours: cloth deep #6d2430, mid #a93a3c, light #d9574c, line #f3a27f. Skin #a88f8c, #d9c3b8, #fff3e6, #ffffff. Hair #14121d, #2a2230, #4a3a48, #caa25a.
- A lens behind her: disc of coral glass, middle (39.35, y 4.35, z 1.95), r 1.04, in a brass ring r 1.18, on a brass arm that comes out of the basin on the right. From it a coral cone of light goes back towards the giant, only 5 long (y 4.5 to 9), otherwise it shows in the first picture.
- Make her a thing: thin dark seam round the wrist and under the chin, a brass key in her back.
- **They move together because it is one drawing.** `doll_*.json` and `woman_lifts.json` have the same shapes and the same bends, and the game moves all bends by one clock. The gesture is larger than in the first `woman.json`: hand 9 degrees, head 2 degrees, in 12 s. With the old 1.5 degrees the doll's hand would have moved by one pixel. If you change the bends, change all four files (`tools_own/dolls.py` writes them).

**The paper crane.** Folded from cream paper (#a9a296, #d8d1c3, #fffaf0, line #7e776c), 0.72 high, in a glass box of 1.1 x 1 x 1 on a stone column.
- Column x 49.45 to 50.35, y 5.6 to 6.4, z 0 to 2.85; plate to z 3.0, lit from inside; box z 3 to 4. Crane: `S.figure("paper crane", "crane_still", 49.86, 6, 3.06, 0.72, …)`.
- Beam: see-through cyan, two cones in each other, from the box up through a **steel ring in the glass roof** (middle (49.9, y 6), 1.7 x 1.3, z 16.45) to z 24. Very faint (alpha 0.12).
- In the beam small cranes of light rise and grow: at z 4.9 (0.55 high), 6.5 (0.75), 8.9 (1.0), 11.6 (1.3), 14.4 (1.65). Or 4 of them on their way with `goes=[0, 12, 16, 0, start]`, start 0, 4, 8, 12.
- Over the roof the large one: `S.hologram("crane", "crane_still", 49.23, 6, 19.85, 3.8, "cyan")`. Its lowest point is 0.19 of its height right of its middle, so at x 49.95. **Not higher than 3.8**: at 4.5 its tail covers her face at the photo spot.
- `crane_still.json` is the crane of the figure makers with spin 0 and the three rings of the owner's picture. It must stand still, seen from the side: the opening and the photo spot need its side view.

Files to copy to `art/source/holo/`: `woman_lifts`, `doll_cloth`, `doll_skin`, `doll_hair`, `crane_still` from `SW/harboura/figures/`; `rain_moon`, `sea_city` from `SW/figures/signs/`; `umbrella_*` from `SW/figures/people/`. No copy of a figure faces left: for people who walk to the left a mirrored file is needed.

---

## 8. Signs of the way

One mark, always the same: a dark plate, 1.0 wide and 0.8 high, with a small cyan paper crane. **Its beak shows the way.** It hangs or stands at y 1.7 to 2.6, never in front of her. Each one is there in one direction only. `S.figure` knows no `when`, so build these small cranes as solids in an `S.part(…, when=1)` or `when=2`, from the points and faces of `crane_still.json` (0.56 high; for a beak to the left mirror x). Those for the turned room point to the left in Blender: the game mirrors them.

| Normal room (`when=1`) | beak | Turned room (`when=2`), x of the normal room | beak in the turned room |
|---|---|---|---|
| x 36.2, z 2.1, on a post at the hall's entrance | right | x 87.0, z -4.9, on a post at the quay | right |
| x 52.4, z 9.0, on the gallery's rail | left | x 66.0, z 11.1, on a post at the terrace bench | right |
| x 27.6, z 12.6, in the shaft of lift 1 | left (from the bridge: "here") | x 32.2, z 18.4, at the end of the roof | right |
| x 63.2, z 14.9, on the bow's rail | right | x 22.6, z 17.3, on the balcony's rail | right |

The photo plate: x 49.0 with `when=1`, x 52.8 with `when=2`. The lantern line from the bow to the quay is there in both rooms. In the turned room a second one of the same kind hangs from a mast on the balcony (20.4, y 1.3, top z 19) down to a post on the rear edge of the deck (7.5, y 0.6, top z 3.4), beside the line of her fall: only `when=2`, it would spoil the opening.

The name of the hall: ヒカリ ("light") upright on the end wall, warm, `reads=1`. No other writing except the two signs of the owner's picture and small lines on the timetable.

---

## 9. Light, wet, dry

- **Lamps:** over the pier's door; one warm line under the front edge of ramp, landing, gallery, bridge (#ffe6b8, 0.05 high); a line at the foot of the bridge glass (z 7.6, y 2.35); a long lamp under the roof over the bridge (y 2.3, z 15.25, x 30 to 41); lamps in both lift cabins; three on the quay (x 68.2, 78.9, 91.5). On the roof none: its light is the glass roof and the crane.
- **Three tones:** near-black undersides and foundations (#0f1826, #121b27), one warm surface (hall floor and ramp #b1946a, bridge #98805c), the blue misty city. Only the hall and the bridge are warm. The roof is blue steel (#37506a).
- **The giant's light on near things:** coral patches on the bridge floor (see-through, #ff8f78, alpha 0.5, hard edges, one per bay from x 29.5 to 39), a coral edge on the posts there, coral on the wet deck between x 14 and 24, on the water under her.
- **Water:** `S.pool(-60, 150, -7.6, 41.9)`. It lies under the deck, behind the hall, behind and in front of the quay. Build deck piles, quay wall and pylon down to z -9.
- **Wet floors:** `S.mirror(-8, 98, -8, 28, deep=50)`: what the deck mirrors is the round house and its lights.
- **Roofs for the rain** (at most 8 in one picture; here never more than 7): `S.dry(25, 30, 21.4, -1.5, 2.6)` glass lid over lift 1; `S.dry(30, 45, 15.4, -1.5, 2.6)`; `S.dry(45, 53.5, 16.4, -1.5, 2.6)`; `S.dry(53.5, 57, 15.1, -1.5, 2.6)`; `S.dry(57, 65, 12.4, -1.5, 2.6)`; `S.dry(38.5, 60.5, 16.45, 2.6, 13)` glass roof. Under the bridge: `S.dry(25, 41, 6.4, -1.5, 2.4, leaks=6)`, it drips there. Shelter: `S.dry(81.7, 86.3, -4.2, -1.2, 2.0)`.
- The room's `dry` list: x 26 to 60 rows 14 to 20 (gallery, bridge), x 35 to 60 rows 21 to 27 (hall). The dip stays wet on purpose.

**Colours.** They are in `art/areas/harbour.json`; own rows go there under `"rows"`, their names begin with `harbour_`. The rows of the holograms (`coral_deep`, `_mid`, `_light`, `_line`, `_ring`, `_halo`, the same for `cyan`) were not there yet on 25 December: they are needed first. Take the rows of the area `harbour` as far as they go (`floor`, `edge`, `under`, `lip`, `rail`, `pane_lit`, `hall_pool`, `hall_cone` …). Own rows needed: `harbour_lip` (warm rim), `harbour_stone` (hall floor), `harbour_ramp`, `harbour_roof`, `harbour_coral_patch` (clear), `harbour_beam` (clear cyan), four each for the doll's cloth, skin and hair, four for the paper, three for the crane signs. Holograms: coral deep #8c5a63, mid #dc7468, light #fa9172, line #ffc49a, almost solid (alpha 0.85 to 0.95): that is how the owner's picture looks. Cyan deep #1f8c9c, mid #3fb0bd, light #74d6de, line #d2fffb, alpha about 0.86.
**Red** is only her sash, the doll's cape and one thin line on the lit water bus.

---

## 10. Lifts

`lifts: [[26, 30, 10, 20], [61, 65, 18, 34]]`

- **Lift 1**, x 26 to 30, from the bridge (z 7) to the roof (z 17). Cabin 4.2 high: floor, glass back at y 1.2, roof with a lamp. Frame of the shaft (standing still): two rails at x 26.1 and 29.9, y 1.3, up to z 21.4, glass lid on top.
- **Lift 2**, x 61 to 65, from the quay (z -7) to the terrace under the bow (z 9). **Its cabin may be at most 2.7 high**: the slab of the bow hangs 3 over it at the top. Open frame of four posts, y -1.1 and 1.3, up to z 12.2.
- Lift 2 comes up by itself when she hops to the gallery (it notices her within 11 cells and 3 rows of its upper floor). One sees it rise to the right of the wall, a small hint that something is there. It then waits up there under the bow. The leap passes it.
- In the turned room lift 1 comes up by itself while she runs over the roof, and is there in the very moment she needs it. Whoever is a little faster lands on it a little lower and rides the rest. Harmless, tried.
- **Never put a lift under the leap or beyond it.** I tried: it comes up and catches her in mid air.

---

## 11. Enemies, birds, people

Enemies (14 spots, in the room file). **Nobody left of x 24**: the first picture stays as the owner drew it.

| Where | x, z | who |
|---|---|---|
| over the slope to the dip | 25.5, 3.5 | drone |
| dip | 29.5, -1 | tech, riot |
| roof of the stand | 30, 2 | archer, wire |
| hall, over the foot of the ramp | 44, 5 | drone |
| gallery | 47.5, 8 | riot, tech, press |
| bridge | 39.5, 7 and 35.5, 7 | archer, tech; riot, tech |
| roof | 39, 16 | riot, press, tech |
| crest | 50.5, 17 | tech, riot, archer |
| sky over the roof | 44, 21.5 | drone |
| crates | 72, -5 | archer, wire |
| over the quay | 71, -1.5 | drone |
| quay | 84, -7 | riot, tech, press |
| roof of the shelter | 84, -4 | archer, wire |

Birds (10 groups): pigeons on the deck's edge (22.4), stand (30.6), balcony (23) and parapet (20.5), roof (36.6), crest (47), terrace bench (67), crates (72); gulls on the quay (78, eight of them: they fly up just as she lands) and at 86.8.

People and movement, quiet and few: umbrella people on the promenade walk (`goes`, speed as written in their files); dark standing people without umbrella: two on the bridge (33.3 and 34.2), three on the rear ramp (57.6, 8.4), (53.2, 10.7), (52.2, 10.8), one in the stand, three in the water bus. A lit water bus may cross the basin at y 30 from x 130 to x -50 in 90 s, start 30, so that it is not in the first picture at once. The boats at the quay lie still.

Behind the hall's ramp: the second half of the spiral, scenery, 2 wide, along the glass from the landing (z 5) to the head of the bridge (z 7, between x 39 and 41, where the bridge has no glass). **This is how everybody else walks up.** So the bridge must be open to the back there.

---

## 12. Building order

1. **The first picture** (sections 4, 5, 7 the figures): pier, deck, water, promenade, round house, sign tower, far bridge, pavilion, giant, far crane, signs, umbrella people, towers. All other ground only as plain pieces. Compare with `beside.sh`, at a moment in which the giant's hand is neutral (0, 6, 12 … s on the clock).
2. **Hall, ramp, doll, paper crane** (pictures 2 to 5). Check: doll and giant's face in one picture at x 37.3; doll, giant's hand and paper crane in one picture at x 47.6.
3. **Bridge and lift 1** (6, 7). Check the coral patches and that nothing stands before her between x 36 and 41.
4. **Roof, photo spot, bow** (8 to 10). Check the photo spot first of all, before any rail is built.
5. **Leap, quay, boats** (11, 12), then what the turned room needs (T1 to T3).
6. Life, birds, drips, stains, small things.

Step 1 is step 1 of `SW/DISTRICT_BUILD.md`: report there and wait for the answer.

Limits: 80,000 triangles, 55,000 lines, 8 dry roofs in one picture (BRIEF.md), 16 lights one can see through in the whole place (here: giant, three large cranes, four in the beam = 8), of which a wet floor shows the six largest. The largest pieces are the drum of the hall (posts, 3 beams), the window bands far away and the boats. I guess 60,000 to 75,000 triangles, not measured. Far windows as single flat faces.

`plan.py` writes the room as `harboura`. For the real one change the name in the last line to `harbour` (it already says `"area": "harbour"`).

---

## 13. Tried and dropped, so that nobody tries it again

- A round roof with an opening to leap through, with a lift in it: the lift comes up and catches her in mid air.
- A second woman of light in the hall: two holograms of the same woman kill each other. The doll is a thing.
- The giant nearer than y 60: she no longer fits into the owner's picture.
- An eye in the hall's ceiling, a grating in the deck, a hole in the bridge: ways to skip half of the place.
- A pergola on the roof, two ramps with two hops: more things, no better.
- The gallery's slope at x 37 to 41: from the hall floor it cuts through the giant's face. Now at x 41 to 45.

## 14. Weak points, look at these first

1. **In the turned room the main way passes neither the doll nor the paper crane.** One sees them through the glass from lift 2, and only the second way leads past them. The secret is told in the normal room.
2. **The hop from the terrace under the bow** (turned room) needs its sign: she comes out of the lift, has to step back to the left, and jump up to the right. One held jump is enough from anywhere on the bench (tried from x' 22.0 to 24.0), from the terrace it takes two. Whoever misses lands on the lift again. Nothing bad happens, but watch players there.
3. **From the bow one does not see the quay itself**, only the lantern line, water and boats (she sees 3 down; with the down key 4.5 more). The line has to do the work.
4. **The first 24 cells are level and empty.** The owner's picture wants it so. The dip after it must bring the first fight.
5. The quay is 29 cells long and level. Only the crates break it.
6. An archer on the crates can shoot her in the back after the leap. Watch it in play, else take the spot out.

## 15. Checks on this room file

- `ways.sh`: normal: door reached, 168 of 168 places reached, stuck 0, no way back from 0. Turned: the same.
- `skips.sh`, normal: walls at x 10, 29, 38, 48 (ramp), 47 (gallery), 34 (bridge), 31, 37, 49, 57, 64 (roof), 72, 84: each time the door is not reached. So no turn can be skipped.
- `skips.sh`, turned: quay (5, 17), slope and crest (27, 32, 40), roof (52, 58), deck (79) cannot be passed. Terrace bench (22), balcony (67), ramp, gallery and hall (42, 55, 51) can: these are the two ways.
- With exact physics and lifts (`tools_own/try.js`), keys only: normal door to door 1005 ticks (16.8 s), turned 737 ticks (12.3 s). Eight small steps off the bow, from hardly any speed to almost full: she lands on the terrace below, on its bench or on the quay, never on or under the lift. Four ways over the roof in the turned room, with and without jumps: lift 1 is there each time.
- Floors over each other: 7 or more everywhere, except over the ramp (section 3).
- Not checked: anything in the game itself. There is no scenery yet, no fight was tried, and the holograms' code had never run when I read it.
