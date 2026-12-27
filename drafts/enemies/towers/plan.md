# White Towers: Glass Duelist, Prism Orb, Gate Bailiff, Continuity Clerk

The design's behaviour, tell and counter are kept word for word. Nothing here needs a parry. Units: cells, steps (60 a second), rectangles from the feet, x ahead. Second version: the first is in `before/`.

## What she can do (measured in the running game, `w/measure.sh`; these numbers replace every estimate)
| | |
|---|---|
| reaction | 15 steps, counted in every sum |
| on foot from standing | 0.7 cells in 10 steps, 1.3 in 15, 1.7 in 18, 2.0 in 20, 2.5 in 24, 3.4 in 30, 5.0 in 40, 6.6 in 50; if she has to turn round first 6 to 8 steps more |
| roll | 2.0 in 10, 3.2 in 15, 5.3 in 24, 7.8 in 40; safe for 24 steps; next one 46 steps after the last began; a blow slipped in its first 15 steps is "perfect": the next cut goes straight through (95, reach 5) and puts whoever lives on his knees |
| held jump | 2.33 high; above 0.95 in steps 4 to 29, above 1.35 in 6 to 27; down at 35 |
| second jump at 12 | 4.28 high; above 3.0 in steps 15 to 39, above 3.4 in 17 to 36 |
| cuts, button held | land at 7, 18, 30, 52 (25, 28, 32, 50); reach 2.7 and up to 1.9 she steps after |

One rule for warnings, so that the answer always fits: a roll 19 steps after the glint, a jump over 1.35 needs 25, walking out of a place 35 from the moment it stands still, 40 if she has to go 2 cells.

## In one line each
| | size (high; body) | life | damage | extends | what is its own |
|---|---|---|---|---|---|
| Glass Duelist | 1.9 in the stance, 2.2 upright; half 0.36, tall 2.0 | 90 | 15 | Walker | the tech chops where he stands; she crosses 5 cells in one straight line and is helpless at the end of it |
| Prism Orb | 1.3; half 0.45, tall 1.0, flies | 55 | 12 | Mob, like Drone | the drone throws itself at you; the Orb never comes, it makes one line of the room deadly |
| Gate Bailiff | body 2.7, roof shield 3.35, raised 3.4; half 0.75, tall 2.65 | 300 | 22 slam, 8 shove | Walker | the riot shell can be hammered open from the front; he never, he is a wall that walks, and his own blow nails him to the floor |
| Continuity Clerk, elite | 2.7; half 0.38, tall 2.5 | 240 | 10 (the wall as it closes) | Walker | nobody today changes the ground you fight on |

Life grows 12 %, damage 18 % per tier as for everybody (`_next_due`).
**Bailiff 3.4 instead of 2.9:** the sheet's figure is measured to the top of the raised shield. At 2.9 his body would be 2.3, lower than the press walker. At 3.4 the standing shield is 2.0, as high as she is, and he still fits a doorway of 4.

Against their neighbours in the other districts:
- **Duelist and Ronin** both draw back and dash. The Ronin's secret is WHEN (he waits). Hers is WHERE: a thin gold line lies on the floor from her front foot to the place where she will end, from the first step of the wind-up. There is never a pause to guess. She keeps 5 to 6 cells away, and at the end she is stuck with an open side; he is not.
- **Bailiff, Harbour's Marshal, Press Walker** have nearly the same box and warning. What follows is the difference: only here does the shield stay in the floor, with cracks round it, and he hangs over it. That picture (beat 3) is the thing to draw best.

## 1. Glass Duelist (`duelist.gd`, about 150 lines)
**Best answer: over the line or through it, then her flank.**
States: patrol, notice 14, keep (wants 5 to 6 cells, walks 0.030, chases 0.080, steps back 0.05 when closer than 3) -> **wind-up 40** (kneels, blade back, gold line on the floor at step 0, glint on the tip at 15) -> **lunge 8** (0.62 a step, 5 cells) -> **stuck 48** (deep in the lunge, blade out) -> up 12 -> rest 63.
- Direction and height are fixed at the first step of the wind-up. Blow `Rect2(0.2, -1.25, 6.6, 0.5)`: a needle at chest height, once, 15. Her body does not hurt.
- Can be hit always. Flinches in steps 0 to 10 of the wind-up, then armoured, `breach_at` 50 (two cuts) brings her down. Stuck: **from behind or above blows count 1.5 times**, she does not turn.
- Sum, jump on the glint: 15 + 15 + 6 = 36, blade 40 to 48, she is over 1.35 until 57. Held, 4 to spare. (With 34 as before the blade came first: only the roll worked.)
- Sum, roll on the glint: pressed at 30, safe 30 to 54, the blade comes in its 10th step: perfect. The cut straight through lands 17 steps after she sticks: 95, her end at tier one. That is the prize for "glass".
- Sum, after an earlier, plain roll: free 7 steps into "stuck", 5.6 behind her back; cuts land 34 and 45 steps into it, of 48. Two cuts, 53 x 1.5 = 80 of 90. After a jump: 23 and 40, 73 of 90.
- Sum, leaving on foot from 5 cells: the point ends at 6.8, so 1.8 + 0.35 = 2.15 cells = 22 steps, she has 40 - 15 = 25. Held only if she goes at the kneel; at the glint it is too late, then jump or roll.
- Edges: lunges only where the floor goes on for 3 cells, stops dead at an edge. A wall or barrier in the way: the blade sticks, stuck 80 (put a Clerk's wall between you). Never over a lift shaft. Turned room: everything hangs on `dir`.
- Seen and heard: gold line and yellow visor (group "shines", so also at dusk and in a crowd), glint; a rising steel note from step 0, a click at 15.
- Flies off: blood, two sparks from the steel forearms and shins. Chunks: head with visor, torso with cape, arm with rapier, two legs.
- Clips: idle 1, walk 16, turn 3, wind-up 6, lunge 3, stuck 3, up 3, hurt 2, hurt2 2, stagger 2, stunned 3 = **44 drawings, 5 sheets**, one model sheet. No "death": enemies burst into pieces (gore.gd).

## 2. Prism Orb (`orb.gd`, about 130 lines; Drone is the pattern, `Beam` the light)
**Best answer: when the line goes thick and the hum stops, go sideways.**
States: hover -> hunt (3.2 beside and 4.2 above her feet, on the side with sky; if somebody else of the room is within 8 cells of her it climbs to 6.8 and its line comes down over their heads, as in the key) -> **aim 22** (fins begin to open, a thin line follows, `aim.slerp 0.14`, never flatter than 35 degrees) -> **lock 40** (fins snap wide open, the line stands still and goes thick: `fx.aim_line(..., true)`) -> **beam 12** -> **cool 54** (fins shut; glides down along its own line to 2.4 above the floor) -> hunt.
- Beam: from the lens to the first solid cell, 0.36 thick, 12 once, only in its first 6 steps. The line starts in the middle of the lens and ends on the floor **without a ring**: a red ring on the floor belongs to the Lantern Keeper alone.
- Can be hit always (while it hunts: second jump, or a gun). Any blow in aim or lock breaks it off, it tumbles 0.6 back (`breach_at` 20). Stagger 62.
- Sum, out of the line at 45 degrees: 0.95 (it goes through her heart) + 0.35 + 0.25 = 1.55 cells = 17 steps; at the flattest, 35 degrees: 2.0 = 21 steps. She has 40 - 15 = 25. Held on foot, 4 to spare. (32 was too short.) A roll does it in 10.
- Sum, punishing: it ends 1.4 beside the old spot. She walked away: 2.1 cells to go, turning included 23 + 6 = 29 of 54. She rolled away: 4.7 to go, 40 + 6 = 46 of 54. Held.
- NEW: `Beam` gets its two colours as variables (foe: red rim, foam heart) and `level.first_solid(a, way)` (exists as a loop in `sees`): 12 lines.
- Edges: keeps 1 cell off walls and ceilings; at a lift it perches beside the shaft.
- Seen and heard: thin line and thick line differ in width and sound (a hum that climbs, then stops dead: silence = locked). Lens and line are light, drawn over night and crowd. Fins shut, half open, wide open are three silhouettes.
- Flies off: machine: three fins whole, the ball in two halves, oil.
- Clips: idle, move, back, open 2, locked, fire, cool, hurt, stagger = **10 drawings, inked from an exact model, 0 sheets**. Four pyramids and a ball: half a day.

## 3. Gate Bailiff (`bailiff.gd`, about 220 lines; Riot's `guards` and `blocked` are the pattern)
**Best answer: let him slam, and be behind him.**
States: patrol 0.018, chase 0.026, turn **44**; all that time behind his shield, the second one over him like a roof -> **wind-up 44** (the roof shield goes up and back; glint on its edge at 25) -> **slam 4** -> **stuck 58** (the struck shield stands slanting in the floor 2.5 to 3.3 cells before him, cracks, dust; he is bent over it, the other shield idle behind it) -> lift 14 -> rest 60. **Shove**, only if she stands at his shield (closer than 1.9) for 40 steps: warning 24, `Rect2(0.3, -2.0, 2.3, 2.0)`, 8, throws her 3 cells back.
- Slam `Rect2(0.2, -3.2, 3.5, 3.3)`, 22. He has no blow to the rear at all.
- Guard: everything from the front, always, also while he winds up; while he walks the roof also stops blows from straight above. Back open always. **No guard points: hammering, the chain's heavy last blow, shots and saw all ring off. Only the blow after a perfect dodge tears it** (in Riot's `take` the test is `big or crit`; here `crit` alone, which today comes from nothing but a perfect dodge).
- Flinches never (`armoured`). `breach_at` 90, counted while he is stuck and not while he winds up, brings him to his knees for 84.
- Sum, out of the slam on foot, from his shield (1.6 ahead): 3.7 + 0.35 - 1.6 = 2.45 cells = 24 steps, she has 44 - 15 = 29. Held.
- Sum, rolling through on the glint, pressed at 40 of 44: free 17 steps after the slam, 1.6 to 4.0 behind his middle; cuts land at 23, 34, 46 of 58: about 82. Rolled as late as 43: 26, 37, 49. Four openings end him. That roll is also perfect: if she strikes at once the cut straight through (95) puts him on his knees and a whole chain follows; two openings.
- Sum, over him (walking 3.35, wind-up 3.4): from 2.5 cells ahead, second jump at 12: she passes at 3.47 and is behind him after 31 steps; from 3.5, second at 16: at 4.0, after 38. **From closer than 2.5 a jump does not clear him: then roll.** So a way past him is always open.
- For that he needs 5.6 cells of free air (3.4 + 1.85 + 0.35): where something hangs lower his walk ends.
- Edges: stops, never falls, does not follow over steps higher than 1; stands beside a lift shaft. Doors: 3.4 under 4. Never two in one group.
- NEW: nothing in kind. Guard with a roof (12 lines), damage counted while stuck (5).
- Seen and heard: he gets hardly taller; what changes is the outline: the block opens, one shield leaves the head and the visor lies bare. Hydraulics climb, one step of the foot before the blow. Each step shakes a little (0.02).
- Flies off: machine: both shields fall whole and lie, torso, fists, legs, much oil, dust.
- Clips: idle 1, walk 16, turn 5, wind-up 7, slam 4, stuck 2, lift 3, shove 5, block 1, stagger 2, stunned 3, rise 2 = **51 drawings, inked from an exact model, 0 sheets**. Not proven yet: the two poses of the pictures (roof, stuck) were built from flat plates and sit beside the design's drawing, but nobody has seen him walk. **First make the walk only (16 drawings, half a day). If it looks dead: 5 sheets.**

## 4. Continuity Clerk, elite (`clerk.gd`, about 200 lines, and `wall.gd`, about 150)
**Best answer: roll at him while the panels fly.**
States: walks 0.022, keeps 6 to 9 cells, steps back when she is closer than 3 (0.05) -> **call 48** (hand up, ring lights; the gold outline and floating panels stand where the wall will be) -> **shut** -> the wall stands **240** -> flickers for the last 30 -> gone. Next call after 150. At most two walls, 5 cells apart.
- **He never stands alone: always with a Duelist or an Orb**, for alone he can hardly hurt her and would be easier than a plain Bailiff. Kill order is the point: they strike, he cuts the room so that they can.
- The wall: one column wide, **3.0 high**: more than a held jump, less than the second. As it shuts it pushes whoever stands in it out to the nearer side and costs 10, once. It stops everything: her shots, the Orb's beam, the Duelist's lunge; so it is hers too. It takes 70 life (three cuts) and shatters; when he dies all of them fall.
- Where: between him and her, or 3.5 behind her. Never under a ceiling lower than 5.5, within 2 cells of a door, an edge, a lift or a teleporter, twice on the same side of her, or within 4 cells behind a Bailiff. **So the way over it is always open and it never closes the only way out.**
- **Interrupt:** any blow on him during the call ends it: the ring in his hand breaks, the outline springs open at the top, the panels turn over and drop (beat 4). He flinches at everything, `breach_at` 60.
- Sum, interrupting with a roll: from 8 cells 15 + 20 = 35 of 48, from 9 cells 38. Held from everywhere he likes to stand. On foot: from 6 cells 35, from 7 it lands at 42 (just), from 8 at 49, too late. The roll is the answer, so the call stays 48 and the player learns something.
- Sum, getting out of the outline: 0.5 + 0.35 = 0.85 cells = 12 steps, she has 48 - 15 = 33. She chooses the side.
- Sum, over a finished wall: above 3.0 from step 15 for 24 steps = 3.9 cells, wall and she are 1.7. Held.
- NEW, the biggest piece of this set: ground that changes. `level.gd` is asked by everybody (`solid`, `blocks`, `sees`, `goes_on`, `floor_below`); a short list of standing walls is asked there first, for her level and the mobs' alike (two objects). About 60 lines and a test that nobody is ever inside one. The wall draws itself: gold double line with ink on both sides, flat dark gold at 35 % between, panels in the navy and cream of his coat.
- Edges, turned room: stops at edges; walls are given in level columns, so turning costs nothing. Never two Clerks in one room.
- Seen and heard: outline and ring are light; panels fly from him to the place, so one sees who does it; ten clicks that get quicker, then a low shut; a falling clatter when it is broken off.
- Flies off: blood; the arms are steel. The disc rolls away and falls over. Chunks: head, torso with cape, coat, arm, disc.
- Clips: idle 1, walk 16, turn 3, call 6, hold 2, back 3, hurt 2, hurt2 2, stagger 2, stunned 3 = **40 drawings, 4 sheets**, full to the last place, one model sheet. Panels, wall and ring are drawn by code.

## Together
- **One rule in main.gd instead of a waiting time per enemy:** in a group one strikes at a time; the next blow may fall only 46 steps after the last one began, that is when her roll is free again. Beams, walls that shut and marks on the floor count as blows. It replaces `stagger_pack(self, N)` for all sixteen.
- **Bailiff and Orb, the signature pair:** the Orb takes the side of the Bailiff's front, its line ends on the floor before his shield: he controls the approach, it makes her move. Way out: over him from 2.5 cells away, or through him with a roll.
- Duelist: comes third, from the other side. Clerk: last, always behind one of them.
- Largest group: Bailiff, Orb, Duelist; or Clerk with two of them. All four only in one room of a run (the key).
- **Rank:** the elite Clerk (2.7) is smaller than the plain Bailiff (3.4). Sizes stay. He gets his rank from the place: a step higher in the picture, by himself, in his own light, and no Bailiff on the same floor.

## Where in `towers` (column, row)
| who | place |
|---|---|
| Duelist alone | 27, 18 (platform 21 to 33, first meeting) |
| Orb alone | 26.5, 25.5 over the entrance (today the drone's place) |
| Bailiff alone | 13, 10 (platform 8 to 19) |
| Bailiff and Orb | 32.5, 10 and Orb 28, 6 (open sky above) |
| Clerk with Duelist | 46, 9 and 41, 9: the hall is the highest floor, warm lamps, 8 cells of air; walls may stand in columns 41 to 47; 13 cells from the Bailiff |
| all four (later runs) | row 31: Duelist 20, Orb 19.5 at row 24, Bailiff walks 21 to 25, Clerk 33.5, his wall at 31 |

## Build once, used by others too
- A blow that travels and stops at walls, edges and shafts (Duelist; Ronin, Runner, Thug).
- "Stuck": a long state after the blow in which damage counts towards the breaking point and a side can count more (Duelist, Bailiff; nearly all sixteen).
- The first solid cell along a line (Orb; Cantor, Marshal).
- A list of what has steel bones, for blood or oil (Duelist and Clerk bleed, their arms spark).
- One red `#d9402f`, one edge of 2 to 3 px, one glint, one dust and the game's own teal `#4f8f8a` for where she was: in all beats alike.

## What it takes
| | drawings | sheets of poses | model sheet | credits | with one in five redone |
|---|---|---|---|---|---|
| Duelist | 44 | 5 | 1 | 19.5 | 23.4 |
| Orb | 10 | 0 | 0 | 0 | 0 |
| Bailiff | 51 | 0 (5 if the walk looks dead) | 0 | 0 (16.25) | 0 (19.5) |
| Clerk | 40 | 4 | 1 | 16.25 | 19.5 |
| set | 145 | 9 | 2 | 35.75 | **42.9** (62.4 with the Bailiff drawn over) |

The two model sheets are 7.8 of it. Old Town and Harbour use the design's sheet as the model; if that is good enough there it is good enough here, and the set costs 35.1.

## Order
1. **Prism Orb**: free, half of it exists, and it shows at once whether "locked, now move" is fun. 2. **Gate Bailiff**, his walk first: with the Orb the design's signature pair is playable without a credit spent. 3. Glass Duelist. 4. Continuity Clerk, because the wall touches the ground everybody stands on, and because he needs one of the others beside him.

## Only the design can say
1. The Clerk's gold disc: a weapon he throws (then he is dangerous alone, one more sheet), or only his seal, and he always hides behind others?

## The pictures
`w/cuts.py` makes cut/, `w/key.py ../key.png` the key, `w/beats.py 1 2 3 4` the beats, `w/all.py` the sheet. `cutter.py` and `ink.py` take a figure of the design's sheet apart into silhouette, flats and line centres, `foe.py` puts it together again at any size with the game's lines; `limbs.py` and `pose.py` build the Bailiff's new arm, his roof and his stuck shield from flat plates; `fx2.py` holds barrier, gold line, aim line, dust; `measure.gd` is the test bench for her numbers.
- What the beats show: 1 over the needle, her end marked in gold on the floor. 2 the line is locked, she has rolled out of it. 3 the shield is stuck, she is behind him; the pale red arc is where it went. 4 the roll got there in time, the wall falls apart. Red lanes are for explaining, the game shows only what is under "seen and heard".
- In the key all four threaten at once and stand on one floor, to show the set and its sizes; in the game the group rule and the Clerk's own place apply.
- **Weak:** in the key the Bailiff stands at column 26, where the sign tower hangs 5.0 above the floor from column 28: over him she comes down in the 0.9 cells between his back and the tower; in the game his walk ends at 25. His two new poses are plates, a little plainer than the design's drawing beside them. The Orb is small and pale, it needs dark glass or its own dark ball behind the fins. The gold floor line is an addition of ours, thin at 480 px. The Clerk's ring is tiny, one reads the panels and not the hand.
