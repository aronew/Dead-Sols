# ferry: a car ferry in its dock

A small old car ferry, the イルカ ("dolphin"), lies in the rain with its stern door down on the quay, and we see it cut open along the lane.
In over the stern door, through the car deck to the bow, back through the lounge, out and up over the after deck, along the boat deck past the red funnel, and over the gangway into the terminal.

This plan says what stands now (the level designer's nine points are in it). Heights: 0 = the quay. Row on the map = 24 - height. Ground: `plan.py` -> `game/rooms/ferry_01.json`.
Scenery: `art/blender/ferry.py`. Colours: `colours.py`. Tours: `way.txt`. State of the work: `NOTES.md`.
Decks, 8 cells apart: car deck C = -1, lounge deck B = 7, boat deck A = 15. Water = -2.2. The room is 80 wide. All x here are of the normal room; turned x = 80 - x.

## 1. The way up
1. x 0-12, h 0: the quay. Open sky, the sister ship in the mist, the stern of our ship on the right.
2. x 12-16, h 0 -> -1: the lowered stern door, a gentle slope, under the overhanging stern.
3. x 16-40, h -1: the car deck. x 20-28, h 0: over the empty bed of a low loader. Then 12 cells of calm floor.
4. x 40-43, h 0: a crate in the light that falls through both hatches. Normal room: nothing hangs over it, the hook is drawn up under the tip of the crane (a net over the crate looked like the way back up). Turned room: the net full of mail hangs there, x 41.6, h 1.6 to 4.55, nothing to stand on.
5. x 46-55, h -1 -> 2: up the let-down upper deck of a car transporter, x 55-64 level over its cab.
6. x 64-68, h 5: the housing of the bow door's machinery, in the bow hall. One jump up. The bow wall (x 68) turns her round.
7. A leap left over 3 cells to x 61, h 7: the lounge deck. x 45-61 is level: the tatami is a low stage behind the lane.
8. x 46-42, h 7 -> 8: the cover of the lower hatch lies at its rim as a ramp, with yellow chevrons and an arrow. From it one jump clears the hatch, x 37-42 (5 cells). Good from the rim to 2.5 cells before it (x 44.5); with a double jump from x 46.5 on.
9. x 31-37, h 7: the hall with the machines and the red trunk of the funnel. Door x 30-31, 4 high.
10. x 25-30, h 7: out under the roof of the after deck. Then left and up: container x 19-25 h 10, ventilator house x 16-19 h 12. The stern gantry (x 14-16, up to h 20) turns her round.
11. A leap right over 3 cells to x 22, h 14: the lower end of the boat deck. A slope x 25-29 up to h 15.
12. x 29-37, h 15: the funnel. x 37-41, h 18: the house of the deck crane. Who runs over it flies over the upper hatch, x 41-45 (4 cells), and lands on h 15.
13. x 45-70, h 15: under the lifeboat (boards h 19), over the skylight x 54-59 h 16, past the wheelhouse.
14. x 70-74, h 15 -> 14: the gangway. x 74-80, h 14: the upper level of the terminal, right door.

**Turned round:** gangway, wheelhouse, skylight, lifeboat, then the upper hatch. The house of the crane is a wall of 3 cells behind it: who runs on hits it and falls through BOTH hatches, 16 cells, and lands running on the car deck
at turned x 45.5. Then the transporter lies behind her and the low loader, the stern door and the quay before her. That is why the hatches are staggered: upper x 41-45, lower x 37-42. Do not "correct" this. The far edge has to stay at 37 (at 38 the leap ends on the lounge deck), the near one at 42 (at 41 the two no longer overlap and no rope hangs through both).
Who lets go early lands on the ramp or in the lounge; every arrow there leads back to the hatch. The after deck is a side trip in the turned room. Nobody leaves the ship over the stern: the gantry is in the way.

## 2. Everything she can stand on besides the decks
| x | h | what | what holds it |
|---|---|---|---|
| 12-16 | 0 -> -1 | stern door with cleats | hinge at x 16, lip on the quay, two chains to the gantry |
| 20-28 | 0 | bed of a low loader, no tractor | three axles, two legs |
| 40-43 | 0 | crate with a wooden lid | stands on the deck |
| 46-64 | -1 -> 2 | upper deck of the car transporter | its frame, wheels, the cab at x 60.8-63.8 |
| 64-68 | 5 | housing of the bow door's machinery | the deck |
| 42-46 | 8 -> 7 | cover of the hatch, laid down as a ramp 1:3, level at x 42-43 | the deck |
| 19-25 | 10 | container, six cells long, three high | the deck |
| 14-19 | 12 | ventilator house with louvres | the deck |
| 14-16 | 20 | stern gantry: a wall, nobody gets on top of it | the ventilator house |
| 22-29 | 14 -> 15 | lower end of the boat deck, roof over the after deck | two posts, the deckhouse |
| 37-41 | 18 | machine house of the deck crane | the deck |
| 47-53 | 19 | lifeboat under its cover; the only boards (`=`) | two davits, y 3 |
| 54-59 | 16 | skylight of the lounge, steel frame, glass that shines | the deck |
| 70-74 | 15 -> 14 | gangway with a hand rail behind | the ship, rollers on the terminal |
Nothing else in the lane (y -1.5 to 1.5). Railings, vending machines, benches and lorries behind it get no pale rim.
**Behind the lower hatch the side of the ship is one tall teal panel from the car deck to the boat deck. Nothing level behind the hole, no walkway, rail, pale edge or joint: a player took that for floor.**
**Never add anything to stand on above h 0 at x 28-46 on the car deck, or above h 8 at x 30-58 in the lounge.** She reaches 6.1 above what she stands on, and would get up through a hatch.

## 3. Depth
| y | what |
|---|---|
| -1.5 | front edge of the quay and of all decks: pale rim, white steel with the thin red line, dark underside. Below the car deck the red hull, down into the water |
| -1.5 to 3 | lane. Nothing in it but the list above |
| 3.3 to 8.9 | car deck: lorries, trunk, crates, mail; lounge: tatami, benches, machines; boat deck: funnel, crane, wheelhouse, davits |
| 9 to 9.3 | far side of the ship |
| 9.3 to 74 | the harbour, water: breakwater with a light (y 31), tug (y 22), sister ship (y 44), cranes, far quay with sheds (y 56) |
`S.pool(-9, 88, -2.2, 74)`. The strip of water along the lower edge mirrors the hull and the lamps: keep y -1.5 to -5 empty there.
Openings to the harbour: the whole quay; two wide ports in the car deck, x 19-24.9 and 46-54.4; four round windows in the lounge; one great round window in the bow; the boat deck is all open.

## 4. Tones and colours
- **Near-black**: ceilings, deck beams, everything under the transporter.
- **One pale warm wall**: far wall of the car deck (cooler) and of the lounge (warmer), wheelhouse, sister ship. Teal dado up to 1.7 on the car deck.
- **The misty harbour** in the openings.
Red only on: funnel and its trunk, hull below the car deck, the thin line on every deck edge, the way on the walls, mouths of the ventilators, the lifeboat's stripe, signs. No red car. Yellow is light, the crane, and hazard stripes.
Own rows (12 of 14): `ferry_deck` (soaks), `ferry_red`, `ferry_name` (painted), `ferry_trunk`, `ferry_steel`, `ferry_cream`, `ferry_dado`, `ferry_tatami`, `ferry_glass`, `ferry_rust` (painted), `ferry_shaft`, `ferry_glow` (clear).

## 5. What one looks at
Quay: the sister ship, small and whole; the sign フェリー; the ticket hut. Car deck: lorries nose to us, the red trunk with its C. Hatch: one band of daylight from the roof to the car deck, rain, in the turned room the net under its two spots. Transporter: the car on its lower deck.
Bow: the great round window, the wheel of the bow door, right of it the outside of the bow with the name and the anchor. Lounge: three round windows, tatami, paper lanterns. Hall: the trunk with its B, two machines. After deck: the container with the dolphin,
ventilators, sister ship. Boat deck: the funnel, the crane, the lifeboat, flags, the lit wheelhouse. Terminal: the lit hall, a footbridge on piles with open water under it.

## 6. Signs
| where | normal (`when=1`) | turned (`when=2`) |
|---|---|---|
| quay, round plate x 6.4 | to the ship | to the door |
| walls of the car deck, red line with heads | to the bow | to the stern |
| wall of the bow and the lounge, red line | up and to the left, to the stern | to the hatch |
| lounge, plate on a post x 60.3 | to the stern | to the hatch |
| lounge, plate over the hatch x 46.9 | left | left and down |
| lower hatch, board | beyond the hole, x 35.75: running man and an arrow to the left, its own lamp | over the hole, x 39.5: C and a big arrow straight down, its own lamp |
| ramp at the lower hatch | arrow and chevrons to the left | the same, they point to the hole |
| after deck, plate x 26.7 | up and to the left, over the container | to the door |
| boat deck, board at the hatch | beyond the gap, x 46.4: running man and an arrow to the bow | in a yellow frame right over the gap, x 43: C and a big arrow straight down |
| wheelhouse x 64.6 | running man, to the terminal | running man, to the hatch |
| terminal board | running man, out | ship, on board |
Writing: C, B, イルカ, フェリー. Nothing else, no names. No arrows on the floor.

## 7. Rain and light
Dry roofs, five: `S.dry(14, 23, 6, -8, 9.2)`; `(22, 31, 13, ..)`; `(30, 41, 14, ..)`; `(45, 70, 14, ..)` (they overlap, else a thin wet strip stays); terminal `(74.2, 90, 18.9, 0.9, 13.6)`.
The hatch in the boat deck cuts it in two down to y 8.2, so that from the crane house one sees a gap and not a step. It rains into the lounge at x 41-45 and down to the car deck at x 41-42. `S.spout`: x 22, h 13.6.
By day one slanted shape of light per bay; by night dish lamps with pools on the floor and wall, lanterns in the lounge, spots on the hook over the net (turned room), a lamp over the far rim of the lower hatch (normal room), light on the funnel, the lit wheelhouse, skylight and terminal.

## 8. What the checks said
See `NOTES.md`: ways, skips, wild with the date of the last run. After every change of the ground: plan.py, ways.sh, skips.sh, map.sh, and `node pics/leaps2.js $PWD` flies the leaps with her real numbers.
