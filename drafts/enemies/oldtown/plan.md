# Old Town: Socket Thug, Sparehand, Backstreet Ronin, Rackmother

For the one who builds them. Cells and steps (60 a second), measured from the feet, looking right. Behaviour, tell and counter are the design's. Every sum comes out of `sums.py` beside this file, with 15 steps (0.25 s) before she reacts. Her own numbers are measured in the running game (`measure/`). Nobody has played these fights yet.

**Two things of the design cannot be kept as written.** "Parry" for the Ronin: the game has none (question 2). The Patch Vendor whom a Thug protects: he is on no sheet (question 1).

**Her numbers** (step 1 = the key goes down; one table for all sixteen enemies)

| | |
|---|---|
| run from standing | 0.69 cells after 10 steps, 1.04 / 13, 1.69 / 18, 1.96 / 20, 2.68 / 25, 3.44 / 30, then 0.163 a step |
| roll | 2.04 after 10, 3.22 / 15, 5.34 / 24; untouchable 1 to 24, perfect if the blow meets her in the first 15; the next roll 46 steps after the last began |
| out of the roll and back | turning round costs 7 steps |
| held jump, feet above | 0.45: 2 to 32. 0.8: 4 to 30. 1.1: 5 to 28. 1.35: 6 to 27. Top 2.33 at 15, down at 35 |
| chain of the katana | 25, 28, 32, 50 after 6, 17, 29, 51 steps; reaches 2.7 ahead |
| blow out of the roll | rushes from step 16, lands at 20, reaches 3.0 |

| | Thug | Sparehand | Ronin | Rackmother |
|---|---|---|---|---|
| drawn, high x wide | 2.3 x 2.4 | 1.35 x 2.0 (body 1.0) | 2.1 x 1.9 in the stance | 3.2 x 3.5 |
| box: half, tall | 0.48, 2.1 | 0.55, 0.95 | 0.42, 1.95 | 0.75, 2.7 |
| life | 130 | 50 | 110 | 320 |
| damage | 20 | 10 | 22 | swing 18, grab 8 + 14 |
| walk, chase (cells/s) | 1.8, 3.6 | 2.4, 6.5 | 1.8, 3.4 | 1.2, 2.2 |
| `heavy`, `breach_at` | 1.3, 80 | 0.7, 20 | 1.0, 60 | 2.6, 90 |
| bleeds | flesh; right arm and fist lose oil | oil | flesh; right forearm loses oil | flesh; rack and back hands lose oil |
| `turn_time` | 17 | 10 | 14 | 34 |
| **best answer** | **roll through** | **strike first** | **roll at the last moment** | **step out, then back in** |

All four extend `Walker`: pacing, noticing, edges, knees, life bar are there already.

## 1. Socket Thug (`thug.gd`, about 125 lines)

**Fight.** Starts from up to 5 cells away. Lane and direction are fixed when the elbow starts to move.

| state | steps | what |
|---|---|---|
| back | 36 | elbow back by step 10, then held and trembling, steam; red glint on the elbow at **15**, 21 before the punch |
| punch | live 36 to 46 | the fist shoots out while he slides 2.9 cells (0.29 a step) |
| spent | 52, until 98 | arm stretched, body bent over it; then 63 more before the next punch |

Blow: `Rect2(0.3, -1.95, 2.0, 1.45)`, carried along with him, hits once. Farthest point 5.2 ahead.

- **Until the glint any blow stops him. From the glint to the end of the punch none does.** One line the player can see. Said honestly: whoever only starts to strike when the elbow moves lands at 21, six steps too late. It works for somebody already striking. For everybody else the elbow means: get ready to roll.
- Roll toward him on the glint: pressed at 30, untouchable to 54; the fist meets her at step 6 to 9 of the roll, always perfect. She may press as late as 35.
- Punish: from 3.5 cells away she comes out 5 behind him, turns, and lands three blows (71, 82, 94) while he is spent, 85 damage; from 2 away two, from 5 three. The fourth lands before he may punch again (161): 135 against 130 life. After a perfect roll the cut straight through reaches him from anywhere (4.4 at most, it carries 5).
- Walking backwards out of the lane also works, from 2 cells or more (from 3: 25 steps, there are 31).

**Whom he protects.** He has a guard point: he stands before a person, on her side, and never goes more than 5 cells from him. 15 lines. Until the Vendor exists that person is the old lantern maker, who already stands painted at his stall in the yard (about column 35). He cannot be struck. So the choice "Thug first or the other first" is NOT there yet; it needs a Vendor who does something (question 1).
**Dark and crowd.** A cream fist as big as his chest, behind the body. The amber piston is a row of kind "light". Sound: `ratchet` three times as the elbow goes back, `steam`, then `warn`; blow `slam` at 1.3.
**New.** `Walker.carried(box, speed, steps)`: a blow that travels with the body, hits once, and stops dead at walls, edges and lift shafts. 30 lines. The Ronin uses it too, and so can the Duelist, the Afterimage, the Runner and the Ferryman: build it once.
**Pieces.** Head, jacket, two legs, near arm: flesh. Shoulder joint, upper arm, fist: metal; the fist lands with `clank` and stays.
**Drawings.** idle 1, walk 16, turn 3, back 6, punch 5, spent 4, hurt 2, hurt2 2, stagger 2, stunned 3 = **44, 5 sheets**. The fist goes into the layout as an exact shape (`exact` in `art/redraw/riot.json`), or it changes size from drawing to drawing.
**Unlike today's six:** Riot Shell and Hollow Tech strike where they stand, he crosses three cells with the blow. **He does look like the Wire Jack** (red jacket, big arm): keep the Wire Jack out of Old Town.

## 2. Sparehand (`spare.gd`, about 140 lines)

**Fight.** Scuttles at 6.5 cells/s, stops up to 6.5 cells away. The front hand rises, the fingers spread: the tell. In that step the landing place is fixed: where she stands now.

| state | steps | what |
|---|---|---|
| spread | 36 | fingers spread by 6, body sinks on the other two hands; glint on the palm at 17 |
| leap | 28 | straight along, underside 2.2 up at the middle (`8.8 u (1-u)`) |
| knuckles | 34 | lands with bent fingers, cannot turn; then 63 until the next leap |
| on its back | 60 | after being struck in `spread` or `leap` |

Blow: `Rect2(-0.55, -0.8, 1.1, 0.8)` round its body from step 4 of the leap, hits once.
**Where it lands** its own hard dark shadow lies on the floor from step 0, small, full size when it leaves. Never a red ring: in the whole game a dark shadow means "something falls here", and a red ring belongs to the Lantern Keeper alone.

- Intercept: from 3.2 cells the first blow lands at 21. From 6.8: roll pressed at 15, the rush out of it lands at 34, it leaves at 36. Two steps to spare, so from the full distance only for the quick. Any blow of 20 or more in `spread` or `leap` throws it on its back, also in the air.
- Evade: 0.9 cells are enough, 12 steps; she may start as late as 49.
- Rolling under it always works. Running under it from 3 to 5 cells does not: the climbing body meets her.
- Two blows of the chain kill it: 53 against 50.

**Whoever stands still.** If she has moved less than one cell in the last 45 steps, its wait runs twice as fast: a leap every 2.2 s instead of 2.7. That is the design's "pressure on players who stand still", in three lines.
**Dark and crowd.** The amber lamp in its middle flares when the fingers spread. Sound: finger tips (`tick`, fast), silence while spread, then `warn` at 1.25.
**New.** The leap along a fixed arc and the shadow ahead of it, following slopes: 40 lines (the Eave Widow needs the same shadow). It may leap 4.5 cells up or down and across gaps if the landing place has floor (`level.floor_below`); struck in the air it falls where it is, also into the canal. Never onto a moving lift.
**Pieces.** Three hands and the middle, metal, black oil. One hand keeps opening and closing for a second.
**Drawings.** No cloth, no skin: inked straight from an exact model, **0 sheets**. idle 4, scuttle 12, turn 4, spread 6, leap 4, land 4, hurt 2, on its back 3, up again 3 = 42. Model one hand well (three joints a finger): used three times here, twice more on Rackmother.
**Unlike today's six:** the drone comes straight down out of the air; this leaves the floor in an arc, and one good blow stops it before it starts.

## 3. Backstreet Ronin (`ronin.gd`, about 120 lines)

**Fight.** From up to 6 cells away he sinks into the stance and stands still. Then one straight cut. **His secret is WHEN**: the pause has two lengths, and he ends behind her with his back turned. (The Glass Duelist's secret is WHERE: always the same length, but a long lane and only one open side. Keep the two apart like this, or they are one enemy.)

| state | steps | what |
|---|---|---|
| sink | 14 | hand to the hilt, coat settles |
| still | 30 or 46 | nothing moves but the yellow band; glint at the mouth of the scabbard always **25 before the cut** |
| cut | 8 (+1) | he travels up to 5.2 cells, 0.65 a step |
| sheathe | 62 | the blade goes home slowly; then 63 until the next |

Blow: `Rect2(-0.2, -1.35, 1.5, 0.9)`, carried with him. Lane 6.5 long, 0.45 to 1.35 high. Below, 0 = the glint.

- **Best: roll through him at the last moment.** Pressed anywhere from 13 to 25 it is perfect from 2 cells on, on the glint itself (15) too. Her next blow is critical, and from 3.7 cells or more the cut straight through reaches his back: 95 of his 110. From nearer she has to run after him first: one or two blows while he sheathes.
- **Calm: jump** (this is in the picture). Pressed at 15 her feet are over 1.35 at 21, the cut comes at 25: four steps to spare at 1 cell, seven at 3, ten at 5. It is over at 34, she stays above until 42. She lands at 50, at most 3.2 cells from his back: 85 damage while he sheathes (until 96), the fourth blow kills him (135).
- So the roll pays more and the jump is safer. Rolling too early in the long pause costs her: after 24 steps she can be hit again.

**Parry.** The roll at the last moment takes its place. If the design wants a parry, he is the enemy to build it on: one blow, one moment.
**Hit.** In `sink` he flinches and the stance is lost. In `still` he does not, but 60 damage (three quick blows) bring him to his knees.
**Edges.** He takes the stance only with 3 cells of floor ahead. The cut stops 0.3 before an edge, wall or shaft: he never falls off the broken railway.
**Dark and crowd.** Red lining of the collar and the yellow band; the lowest, widest outline of the three people. Sound: his steps stop, a short nothing, then the thumb pushes the guard (`click`) together with `warn`; the cut is `iai`, the end `sheath`.
**New.** `carried()` from the Thug. `fx.flash_step` in the red of enemies, one argument. The sword as one picture laid into every drawing, as her long katana is (`art/weapons/arm.py`).
**Pieces.** Flesh, right forearm metal, scabbard and sword as things.
**Drawings.** idle 1, walk 16, turn 3, sink 5, still 1, cut 4, sheathe 7, hurt 2, hurt2 2, stagger 2, stunned 3 = **46, 5 sheets**. Band and coat tails are `Sash`, moved by the game.
**Unlike today's six:** nobody else waits. The danger is the stillness.

## 4. Rackmother, elite (`rack.gd`, about 170 lines, and 50 for her back arms)

**Fight.** Swing, grab, swing, grab: always in turn, so the player learns to wait for the grab.

| state | steps | what |
|---|---|---|
| raise | 38 | prybar far back; glint on its claw at 19 |
| swing | 4 + 26 | broad, low to high, also a little behind her |
| open | 46 | both back hands rise and open wide, lamps on the posts flare, place fixed at 0; glint on the front palm at 27 |
| grab | 46 to 49 | one step of 1.4 and a deep bow bring the rack forward; the hands close from above and below |
| stuck | until 106 | the fingers are dug into the ground, she hangs behind them and cannot turn; then 42 until the next blow |

Blows: swing `Rect2(-1.2, -2.7, 4.6, 2.7)`, 18. Grab `Rect2(0.8, -2.9, 2.9, 2.9)` from where she stood at 0, 8.
**True to the sheet.** The sheet shows short cuffs, so nothing slides out. Open, her finger tips stand 1.55 ahead; the step gives 1.4, the bow 0.75: 3.7. That is enough. Only if the design wants her to reach farther: three tubes that slide out of the cuff, to 4.8 (then from 3 cells 22 steps to get out instead of 14).
Caught: as with the Wire Jack's hook. A hard pull to her (`hero.bump`, `hero.safe = 4`), then the butt of the bar 22 steps later, 14. From step 8 on she can roll out of it. No new state for the hero, no drawings of her being held.

- Bait it: from 3 cells away she must get beyond 4.04: 14 steps, there are 31 after the hands open (from 2 cells 21 steps).
- On the glint alone it is too late to walk: then roll, pressed at 42, untouchable to 66. Rolling AWAY is always safe but leaves her 6.4 cells off: one blow, or two if she rolled as soon as the hands opened. Stepping out is the better answer, and the player finds that out alone.
- Strike: back in, blows at 63, 74, 86 while she is stuck: 85. The fourth at 108 is still before she can strike (148): 135. Swing and grab together take 4.3 s; she lasts three to four rounds.
- Swing: out of 3.4 from 2 cells in 19 steps, there are 23. From nearer: roll through, to her back.

**Hit.** From any side. She flinches only while stuck. 90 damage in one wind-up bring her to her knees (Press Walker 80).
**Dark and crowd.** The open hands stand higher than anybody else in the district, pale against dark walls. Sound: `drag` for the bar, `rattle` and `steam` for the hands.
**New.** Two arms as a layer of their own, inked from the exact hand of the Sparehand, moved by the game between posts and fingers: 50 lines, no credits.
**Pieces.** Flesh; rack, two back hands and the prybar as metal.
**Drawings** (without the back arms). idle 2, walk 16, turn 4, raise 5, swing 5, open 3, grab 3, stuck 2, hurt 2, stagger 2, stunned 3, rise 2 = **49, 7 sheets** (8 on a sheet: she is large). Back hands: 14 for nothing.
**Unlike today's six:** the Press Walker has one big blow; she has two with opposite answers: stay near for one, get out of the other.

## All of them

- **Three at once: one rule in `main.gd`, about 20 lines,** instead of a waiting time in every plan. A new wind-up may begin only if its blow lands at least 50 steps after every other blow within 9 cells (she can roll again after 46). Every enemy already says how long until its blow lands (`danger()`); flying ones and marks on the floor count too. Whoever may not strike paces. It replaces `stagger_pack`.
- **How many.** At most one Sparehand beside two walkers, two alone.
- **Warnings, one rule:** answer roll 19 steps or more before the blow (Thug 21, swing 19), jump over 1.35: 25 (Ronin), walk out of a place 35 or more from the moment it is fixed (grab 46, leap 56).
- **Stuck state:** `spent`, `sheathe`, `knuckles`, `stuck` are one state with a length and a drawing; damage in it counts toward breaking. Build it once in `Walker`.
- **Blood and oil.** `machine` is one switch for the whole body today. New, 10 lines in `mob.gd`: a list `steel` of bones; a cut on them gives sparks and oil, everywhere else blood.
- **Turned room, lifts.** `Walker` stops at edges and shafts, `sprite.flip` mirrors them. No letters on any of them. The steel arm changes sides, as the Riot Shell's shield does today.
- **The red shapes in the pictures** explain the fight, they are not in the game. One style for all sixteen: flat d9402f at 40 percent, one 2.4 px edge with a hair of ink (`zone`, `will`, `rim` in `fxs.py`). In the game itself there are only glint, sound, and the Sparehand's shadow.

## Where they stand (`oldtown_01`, column, row)

| | place | why |
|---|---|---|
| Thug | 32, 26 in the yard before the stall; 40.6, 18 on the roof (no guard point) | level floor for the punch |
| Sparehand | 36, 23 on the awning above him; 41.5, 16 on the shed | comes from above, second or third |
| Ronin | 50, 10 and 53, 10 on the broken railway | 12 cells straight, an edge at 59, the tiger behind him |
| Rackmother | 23, 25 before the shop with the arm on its sign | open sky, flat from 9 to 25. She is the reason to stop here |

Thug first; the Sparehand joins from the awning once he is below half. Take `wire` out of the three spots of this file that have it: 36, 23; 41.5, 16; 43.5, 7.

## Cost and order

| | drawings | sheets | credits |
|---|---|---|---|
| Thug | 44 | 5 | 16.25 |
| Sparehand | 42 | 0 | 0 |
| Ronin | 46 | 5 | 16.25 |
| Rackmother | 49 + 14 | 7 | 22.75 |
| one in five again | | 3.4 | 11.05 |
| **together** | **195** | **17 + 3.4** | **66.3** |

The design's sheet serves as model sheet (the cut-outs in `cut/`). If inking a machine straight from a model fails, the Sparehand costs 5 sheets more (19.50 with the repeats), so prove it first.

Build: **1. Sparehand**: free, it is the small proof for every machine among the sixteen, and Rackmother needs its hand. **2. Thug**: brings `carried()` and the stuck state. With these two the design's pairing can be played. **3. Ronin. 4. Rackmother.** Play each with the rough figure before paying for sheets.

## The pictures

- `key.png` is staged for one frame: the Ronin stands 8.3 cells from her, his range is 6. Nearer to her there is no calm wall for the stance.
- `beats/3.png` shows the jump, not the roll at the last moment: a roll through him covers the very stance and lane the picture has to explain, and it would be the picture of the Thug again. He is drawn stopping after 4.6 cells instead of 5.2, clear of the barrier.
- `beats/4.png` shows her rolling back, not stepping: the game has no back step, and walking away she turns her back, which reads as fleeing. The best answer in play is to walk out.
- `beats/2.png`: her blade is already at its palm; the red arc is the leap that will not happen.
- Shades of where she was are in the game's paler teal (9fd0c4). Its darker one (4f8f8a) vanishes before the green houses.

## Questions for the design

1. **Who is the Patch Vendor?** He is on no sheet. Does he mend the others while they fight, and can she strike him? Only then is there a choice whom to go for first.
2. Does she get a parry? The Ronin works without one; with one he would be the enemy that teaches it.
