# Harbour of Light: Afterimage, Sweep Runner, Relay Cantor, Signal Marshal

All four fight as the design wrote. Nothing had to be changed; a few things are added so that it stays fair (marked +).
Distances in cells, times in steps (60 a second). Rectangles are written as in the code: `Rect2(from, top, wide, high)` from the feet, looking right.
Pictures: `key.png`, `beats/1` to `4`. They were taken **inside the running game** (`w/gd/set.gd`), so rain, puddles, shadow, mirror and night tint are the game's own.

**Her numbers, measured in the running game (`w/gd/pics.gd`: `mj`, `md`, `mr`), used for every sum below and offered as the one table for all sixteen**
- Held jump from standing: feet above 0.95 from step 4 to 29 (25 steps), above 1.35 from step 6 to 27; 2.33 at the top; back down after 35.
- Roll: 24 steps, 5.5 cells, nothing touches her in it; the next one 22 steps after it (46 from one roll to the next). Blow out of a roll from step 15, lands 4 later, reaches 3.0 ahead.
- Run from standing: 0.8 in 10 steps, 1.4 in 15, 1.8 in 18, 2.1 in 20, 2.8 in 25, 3.6 in 30, then 0.16 a step.
- Blow in the air: lands 6 steps after the button, from 2.8 above her feet to 0.4 below them, 2.6 ahead (`arm.gd`, `air1`).
- Reaction: 15 steps (0.25 s).

**Warnings (the rule for the whole game, all kept here).** Red glint and sound come at least 19 steps before a blow one rolls through, 22 before one jumps low, 25 before one jumps over 1.35; a mark one walks out of stands still for at least 35 steps, 40 if she must go 2 cells.
| | glint to blow | needed |
|---|---|---|
| Afterimage, thrust | 25 | 25 |
| Runner, charge | 22 | 22 |
| Marshal, blade | 19 | 19 |
| Marshal, pulse | stands still for 48 | 40 |

**One striker at a time (+).** Instead of waiting times for each kind: one rule in `main.gd`. In a group one enemy holds the turn from its warning to its last blow; the next gets it when her next roll is free again, 46 steps after the last one began. Lanes, pulses and flying ones count too. Whoever waits keeps his distance and shows no glint. (This replaces the numbers for `stagger_pack` in the first version.)

---

## The rule of this district: how the real one is told from the light

A picture ("decoy") never hurts and can never be hit. What is real always has all of these, and a picture never has a single one:

| | real | picture |
|---|---|---|
| 1. mass | dark clothes, black ink line | coral only, no black anywhere, thin pale line instead of ink |
| 2. **lamp in the chest** | pale core, coral ring, burns all the time, flares before a blow | chest is empty |
| 3. feet | stand on the floor, dark shadow under them | torn off in strips 0.1 to 0.6 above the floor, no shadow |
| 4. wet floor | mirrored; the lamp makes a broken pale column in the puddle | nothing in the floor |
| 5. sound and water | each step splashes and is heard | silent, only a thin hum |
| 6. warning | red glint and the game's warning sound before every blow | no glint, no warning sound (+) |

- Also: pictures have scan lines (5 px apart, 1.4 px dark), a fine upright net, two strips that slip sideways every 8 steps, and hang on a visible beam when a Cantor makes them.
- At 480 px wide, signs 1, 2 and 3 are still clear; 4 is a few pixels; that is why there are six and not one. In a dry room 4 falls away, the other five stay.
- **Never against the giant woman.** She is coral too. Everything that is real is dark and inked, so it stands out before her. Pictures are pale coral and would drown: a picture is not put where the giant or another big coral light is behind it from the camera (a list of columns in the room file, `"no_ghosts": [[x0, x1, row], ...]`); on the ground floor she ends 2 cells above the heads, so there it is no problem. No red shapes are drawn on coral.
- **Red is always true** (+): the lane of a Runner, the pulse disc of the Marshal, cracks, the glint and the warning sound are never copied, whoever the picture is of. What is red hurts, what is coral does not.
- **No hidden damage** (+): a picture never stands within 1.2 cells of a real one that is winding up; if it would, it goes down to a third of its strength. Glint, lamp flare and warning are drawn above all pictures.
- Striking a picture: it tears into strips for 20 steps, a dry crackle, no stop of the world, no star, no sparks. The hand learns it too.

### New code for the pictures, shared by Afterimage and Cantor: `decoy.gd` (about 100 lines) and `decoy.gdshader` (about 60)
- `Decoy extends Node2D`: shows a drawing of its design (his own sprite set, any clip), has a place, a direction, a delay; not in `game.mobs`, so blades, guns, her step after a target and the room counter pass over it.
- The shader turns the finished drawing into light: dark tones to deep coral, light tones to pale, ink line to a pale line, scan lines, torn foot. **No drawing has to be made for it.** `w/pose.py`, function `pale()`, is the recipe with all colours (deep a04a54, mid f07a65, light ffcbb0, line ffdec8, strength 0.86).
- They are drawn on a **sheet of their own**, one place before the characters' sheet (render order 9, the characters are 10, see `w/gd/set.gd`). That alone gives: no mirror in the puddle, no shadow, always behind the real ones. The sheet is only alive while there is a picture; half size is enough on a phone.
- At most 2 pictures for one real enemy, 3 in a room. While a Cantor projects an Afterimage, he does not throw his own (+): never two kinds of lie about the same man.

---

## 1. Afterimage — `afterimage.gd extends Walker`, about 120 lines
*Projects a false windup while its physical body attacks. The real body has a solid chest anchor and foot shadow; follow those.*

2.1 high in his stance, 2.8 wide with the blade; `half 0.38, tall 1.95`. Life 90, `heavy 0.9`, breach 60. Walk 0.034, chase 0.064. `warn 25` (the others: 19). Damage 14.

| state | steps | what happens |
|---|---|---|
| throw | 0 to 10 | a picture steps out of him and crosses to the **other side of her**, 3.2 behind her back. No floor there, a wall between, or the giant behind it: then 1.4 in front of himself |
| warning | 0 to 45 | the real one sinks into his stance, knife low, lamp swells from step 6 and stays wide |
| false blow | 18 | the picture has raised its blade high and brings it down. Nothing happens |
| he sets himself | 20 | only now he fixes direction and rectangle (turns at once if she is behind him). **Red glint on the knife, warning sound** |
| **real blow** | 45 | long low thrust, `Rect2(0.3, -1.35, 4.1, 0.95)`, he slides 1.8 forward in 4 steps, so it ends 6.2 before him (the red shape in `beats/1`). 14 damage |
| recovery | 46 to 87 | arm stretched, chest open, the lamp is dim. Then the usual second of rest |

- Starts when she is within 3.6 on his floor. The late fixing is the one difference from `Walker.wind()` (which fixes at step 0): call it again at step 20.
- Can be hit always, any side. Flinches until step 14; after that he holds until the blow (as the tech does), but 60 damage in the warning break him: stagger 84 steps. Any blow tears his picture at once.
- **Sums.** Roll: glint 20 + 15 reaction = 35 < 45, 10 to spare, and she cannot be touched for 24. Jump: 20 + 15 + 6 = 41 < 45, she is above 1.35. Walking away from the glint does not do (10 steps are 0.8 cells); whoever went at the start is out. Punish: rolled at 36, out behind him at 60, blows at 66 and 77, recovery ends at 87: two blows (53), with the bonus of a perfect dodge 78. Two rounds and he is gone.
- **Who follows the light:** the picture strikes at 18, so she rolls at about 14, is done at 38, may roll again at 60. Rolling away from the picture means rolling through him: at 38 she stands 2 to 3 behind him, he has turned at 20, and the thrust at 45 meets her. (Whoever rolls *into* the picture passes through it and is out of reach: allowed, the light never hurts.) That is the whole trick, and the only one: her question here is not when but *who*. Look for the lamp, then roll.
- Edges: slides at most to the edge, never over. Turned room: nothing changes, all drawings are mirrored as with today's enemies. Lift: he does not strike while one of the two stands on a moving lift.
- Three at once: one strikes at a time (rule above), and (+) only that one has a picture. So without a Cantor there is never more than one lie in the air, and with one never more than the Cantor's two about him.
- Dark or crowd: the lamp is light itself (group `shines`, not darkened by the night). Sound: wet steps, a glass chime when the picture leaves, the game's warning sound at the real blade.
- Pieces: machine under porcelain, black oil; mask, knife with hand, lamp, coat half, two boots.
- Drawings: idle 1, walk 16, turn 3, windup 6, thrust 5, recovery 2, overhead for the picture 9, hurt 2, hurt2 2, stagger 2, stunned 3 = **51, 6 sheets**. The overhead is only drawn with an empty chest.
- Unlike today's six: the first one where watching the *wrong* figure is the mistake, not bad timing.

## 2. Sweep Runner — `runner.gd extends Walker`, about 130 lines
*Charges along the floor with a low sweeping attack. Wheels brace and the projector tilts; jump over or interrupt the charge.*

1.5 high, 2.3 long (seen from the side it comes out 0.1 shorter than planned); `half 0.85, tall 1.4`. Life 100, `heavy 1.8`, breach 45. Machine. Rolls 0.045, hunts 0.07 and keeps 5 to 8 away. Damage 14.

| state | steps | what happens |
|---|---|---|
| warning | 0 to 48 | wheels splay 11 degrees and dig in, water flies off behind, the body tips 13 degrees forward, the head goes down another 9 and throws the **lane** on the floor: one flat red strip, exactly as long as the charge will be. Lane fixed at 14 (it stops creeping and gets its hard edge). **Glint and sound at 26** |
| charge | up to 40 | 0.24 a step (14.4 a second, half as fast again as she runs), at most 9.5 cells. What hurts runs along with it: `Rect2(-0.6, -0.95, 1.9, 0.95)`. Once per charge |
| braking | 50 | slides out nose up, turned away from her, wheels stand still. Free to hit |
| against a wall | 66 | stagger with sparks, like the lens drone (that code can be taken over) |

- The lane ends 0.6 before an edge, at a wall, at a closed door, at a lift shaft; it bends with ramps (`level.path`). Shorter than 3 cells: it does not charge but rolls back first. So it never falls and never enters a lift.
- **A red strip along the floor means a Runner, in the whole game**, as a red ring means the Keeper.
- Can be hit always. Flinches until step 14. **Interrupt:** 45 damage in the warning, or one big blow, and it tips over: stagger 84.
- **The best answer is the jump, and it pays** (+): while it charges, a blow from above counts double towards breaking. Air blow 26 x 2 = 52 > 45: it goes over in full run and slides out on its back, stagger 84. A roll saves her too, but then it stands up to 9 cells away.
- **Sums.** In time: glint 26 + 15 + 4 = 45 < 48, 3 to spare even at its nose, and every cell of distance adds 4. Over it: it passes a standing hero in (1.9 + 0.68) / 0.24 = 11 steps, she is above 0.95 for 25: 14 to spare. Strike on the way: jump and button at once, lands at step 6, feet at 1.35, blade down to 0.95, its back is at 1.5: hits, if it is within 2.6 before her. Interrupt before: 48 - 15 reaction - 17 (second blow lands) = 16 steps = 1.5 cells, plus 2.7 reach: works from up to 4.2 away, farther away one jumps. After a jump without a blow: at worst it stands 9 further on, 50 steps of braking bring her 6.8 near, + 2.7 reach: one blow, usually two.
- Several at once: only one lane at a time (rule above). Lanes go through allies; it does not hurt them.
- Dark or crowd: the lane is light on the floor, below everybody's feet, nobody can hide it. Sound: ratchet of the brakes, a rising whine, then the wheels.
- Pieces: two rings, head, body plate, arm. Oil. The rings roll away for a second.
- **New:** drawing the lane (30 lines, `Fx.lane`, follows the floor; written in `w/gd/pics.gd`). The run itself is `drone.gd`, dash, on the ground.
- Drawings: idle 1, roll 8, turn 5, brace 4, tilt 2, charge 4, brake 3, hurt 2, stagger 2 = **31, all inked from an exact Blender model, no credits. Proven:** `w/runner_model.py` is that model (90 lines), and the Runner in `key.png` and `beats/2` comes out of it through the game's own `inkmat.py` and `ink.py`, 3 seconds a drawing. `runner_model.png` shows the design's drawing and next to it four poses: rolling, braced, charging, braking.
- Unlike today's six: it holds a whole stretch of floor, the walker's wave is one short hop.

## 3. Relay Cantor — `cantor.gd extends Mob` (flies), about 140 lines
*Projects decoys for nearby allies. Panels spread while projecting; destroy it to remove the deception.*

2.2 high, 1.8 wide shut, 2.4 open; `half 0.55, tall 2.2`. Life 50, `heavy 0.8`. Machine. No blow of its own, no damage.

| state | steps | what happens |
|---|---|---|
| hang | | panels shut, tip 3.3 above the floor (up to 4.8 when she stands right under it), 2 to 3 behind an ally, sways |
| spreading | 0 to 30 | panels fold out, the lamp gets bright, a chord swells |
| projecting | 300 | from each outer panel one beam to one picture of the **nearest ally within 10** (not of itself, not of another Cantor). The pictures stand 3 to 6 to its left and right and do what it does, 14 steps earlier, without anything red |
| shut | 120 | panels fold, pictures tear. That is the quiet moment |

- Hit once: flinches and drops both pictures for 60 steps. Gone: all its pictures tear within 20 steps, and the ally they were of stands dazed for 40 (+): so the detour pays.
- **Sums.** Reach: one jump brings her feet to 2.33, her air blow reaches 2.8 higher = 5.1, its lowest tip is at 3.3: one jump is enough; at 4.8 the second jump (feet 4.4) is. Life: two air blows 26 + 32 = 58 > 50: one jump, two blows, gone.
- **Whom it projects, and what one sees then** (+). *Afterimage:* two of him raise the knife; he throws no picture of his own meanwhile. *Runner:* two pictures of it brace and roll off, **without a lane**: no red strip, no charge. *Marshal:* two of him raise the blade and let it fall; no cracks, no closing ring, **no disc on the floor**. *Tech, riot shell, wire jack, archer:* their windup and blow, no glint, no sound; shots and hooks are not shown at all.
- Never more than one projecting in a room; a second Cantor waits. It drifts from her at 0.05 (3 a second) but not beyond its ally, so nobody has to hunt it. Alone in the room it sinks to 2.0 and closes: no flying around for the last enemy.
- Rooms: needs 6 free cells over the floor (halls and outdoors, not corridors). It does not pass doors or lift shafts.
- The beams always show who is false and where they come from. Behind her, thin, `beam.gd` is not needed: 20 lines in `decoy.gd`.
- Dark or crowd: open panels are the widest thing in the air; sound comes from above and stops with it.
- Pieces: shell halves, lamp, three panels, the hose. Oil.
- Drawings: idle 4, open 5, held 2, hurt 2, stagger 3 = **16, exact Blender model, no credits.** (An egg, a ring and three plates: simpler than the Runner, whose model works.)
- Unlike today's six: the drone wants to be dodged, this one wants to be *chosen first*.

## 4. Signal Marshal, elite — `marshal.gd extends Walker`, about 160 lines
*Combines heavy blade strikes with delayed signal pulses. Chest emitter contracts before a pulse; punish the blade recovery, then disengage.*

2.6 to the hair, 3.0 with the fan, 2.9 wide; `half 0.52, tall 2.55`. Life 320, `heavy 2.6`, breach 110. Walk 0.026, chase 0.040, turn 30. One per room, never with a second elite.

Time counted from the moment the blade lands:

| | steps | what happens |
|---|---|---|
| warning | -46 to 0 | the big blade goes up over his shoulder, held. Glint and sound at -19 |
| **blade** | 0 | `Rect2(0.2, -3.2, 3.6, 3.3)`, 22 damage. It stays in the floor on her side, 2.2 to 2.5 before his feet; cracks (74 steps), spray |
| recovery | 1 to 62 | he leans on it and pulls. Free to hit |
| **contraction** | 32 to 80 | the ring in his chest closes to a white point, one ring of light closes round it, streaks run in to it; red glint in the chest at 32. The edge of the pulse is drawn round him as one thin red line and a disc on the floor, and does not move any more. **He is still leaning on the blade in the floor** (`beats/4`) |
| **pulse** | 80 | all round his chest (1.9 up and 0.25 behind his feet, because he leans) as far as **3.6**, only where he sees her (a wall stops it). 16 damage, throws her back 2 |
| rest | 81 to 140 | fan open, steaming, turns slowly. Second chance for one or two blows |

- Below half of his life he strikes twice, the second blow 48 after the first. **Its glint must be shown while the first blade is still in the floor** (+): glint and sound at 29, he tears it out at 34, up over the shoulder at 40, down at 48. So whoever ran in for the punish is warned before he moves. Her next roll is free at 38, she sees the glint at 29 + 15 = 44: fits; one blow (at +11) before it is allowed. The long punish, the contraction and the pulse then come after the second, counted from there. Never a pulse without a blade before it, so the order can be learned.
- Does not flinch (as the press walker). 110 damage between -46 and 0 break him: knees, 84 steps, no pulse. When he is broken during the contraction, the pulse is off.
- **Sums.** Blade: glint -19 + 15 = -4, roll covers 24: fits. Punish: roll from -8, blow out of the roll at +11 (36, critical 72), then +26 (25) and +37 (28): 89 to 125 damage a round, three to four rounds. Get out: contraction seen at 32 + 15 = 47; from 1.5 before him she needs 3.6 + 0.34 - 0.25 - 1.5 = 2.2 cells = 21 steps running, 68 < 80; from 1.5 behind him 2.7 cells = 24 steps, 71 < 80; by a roll 12 steps, 59 < 80. A roll **through** the pulse also works, so nobody is trapped at a wall.
- Edges: stops 0.8 before them. He does not follow over lifts or through doors lower than 3.4. Turned room: mirrored.
- With others: he holds the turn (rule above) from the raised blade to the pulse, so nobody else begins in between.
- Dark or crowd: the disc on the floor is wider than any crowd. Sound: a hum that gets higher and *stops* 8 steps before the pulse.
- Pieces: blade, fan, coat, head, chest ring. Oil: his brow and jaw have plate seams, his chest is the porcelain of the Afterimage's mask.
- **New:** the pulse (circle against box, 15 lines) and its drawing (`Fx.gather`, `Fx.disc`, 40 lines; both are written in `w/gd/pics.gd`).
- Drawings: idle 1, walk 16, turn 4, windup 7, strike 5, stuck 3, second strike 5, contraction 4, pulse 3, rise 2, hurt 1, stagger 2, stunned 3 = **56, 6 sheets**.
- Unlike today's six (the press walker's slam has nearly the same box and warning): what follows it. The blade gives a big opening, the pulse takes it back.

---

## Where they stand in `harbour` (column, row of the floor)

| place | who | why |
|---|---|---|
| 17, 27 (wet, flat, 23 wide) | one Afterimage alone | the lesson: rain, puddles, the giant above the heads, nothing else going on. This is the place in the pictures |
| 72, 34 (quay, 28 wide) | one Runner | room for the whole lane, she comes down from above and sees it from there |
| hall 26 to 47, row 20, 6 high | Cantor at 40 (tip at 16.7), Afterimage at 37, a hollow tech at 44 | the pairing. Dry floor: lamp, ink and feet must do. The tech's picture is easy to see through and explains the Cantor |
| roof 44 to 51, row 10 | archer and wire jack as today | **no pictures here:** the giant fills the whole background |
| 84, 34 (end of the quay) | the Marshal, one Runner comes in from 64 at half of his life | elite before the way out |

## Drawings and credits

| | sheets | drawings | credits |
|---|---|---|---|
| Afterimage | 6 | 51 | 19.5 |
| Sweep Runner | 0 | 31 | 0 |
| Relay Cantor | 0 | 16 | 0 |
| Signal Marshal | 6 | 56 | 19.5 |
| pictures of light | 0 | 0 (shader) | 0 |
| one in five again | 2.4 | | 7.8 |
| **all** | **12** | **154** | **46.8** |

- All four lose **oil**, none bleeds.
- The design's sheet is the model sheet for the two on sheets; no credits for one.
- The two free ones hang on inking from a model. For the Runner that is proven; if the Cantor should fail against expectation, 2 sheets = 6.5 more.

## What this set shares with the other twelve (build once)

A blow that travels with the body and stops at walls, edges and shafts (Afterimage's slide, Runner). A red mark on the floor that follows ramps and steps (Runner's strip, Marshal's disc). One long state after the blow in which damage counts towards breaking (Afterimage 46 to 87, Runner 50, Marshal 1 to 62). The turn in `main.gd`. Pictures of light belong to this district alone.

## Order

1. **Sweep Runner**: free, its model is begun, one clear lesson, tests the lane and the turn.
2. **Afterimage** with rough figures, until the trick is fun; only then his six sheets. `decoy.gd` is made here.
3. **Relay Cantor**: free, half a day once `decoy.gd` exists.
4. **Signal Marshal**: last, he needs the others around him to be tuned.

## Questions for the design

None.

---

## The pictures

- **Red shapes** are all drawn by one function (`zone` in `w/gd/pics.gd`): the game's own red d9402f, flat, one edge of 2.6 px with a thin ink line; the glint, the hit star, the dust, the spray and the teal shape of where she was are the game's own, called from `fx.gd`. The lane is a flat strip without marks in it. I left out the shape for its height (0.95): I tried it, it looked like a glass fence, and her jump says it.
- In `key.png` her blade now meets the hull of the Cantor. She stands 0.4 higher; the rest was done by hanging the Cantor lower (tip 3.55 instead of 4.75), which is also where this plan wants it.
- The first version of everything is in `before/`.

## What stays weak in the pictures

- The three figures from the sheet exist in one drawing each. The Marshal in `beats/4` is put together from it at the joints (`w/marshal.py`): head mirrored, legs apart, body leaning 16 degrees, blade turned and cut off at the floor. It holds at full size, but the collar stands a little stiff, and both boots are the same boot. In `key.png` he still waits as on the sheet.
- The Runner's copper back, the best part of the design's drawing, is half hidden by the near ring once it is seen from the side. If he misses it: turn the model 36 degrees instead of 30 (as in the braking pose).
- In `key.png` the arc covers the left panel of the Cantor.
- The lamp in the chest is drawn a little larger than on the sheet (0.12 instead of 0.05 cells), or nobody would find it on a phone.
- The column of the lamp in the puddle is drawn by hand here; in the game keep this drawing (it lies under the characters' sheet, 20 lines) or give `wet.gdshader` a short list of lamps; what it mirrors today are only the big figures of light.

## Files

- `cut/*.png`: the four, twice the size of the sheet; `cut/marshal_stuck.png` after his blow, `cut/runner_model.png` braced, out of the model. `w/art/*.png`: the same at 144 pixels a cell with the game's line, plus bent poses and pictures of light; `w/art/feet.json`: where the feet are.
- `w/runner.sh roll,brace,charge,brake`: model to ink in ten seconds (`w/runner_model.py`, `w/runner_ink.py`). `w/marshal.py`: the pose after the blow.
- `w/pic.sh NAME out.png 1920 1080`: one frame out of the running game; NAME is a function in `w/gd/pics.gd` (`key`, `b1` to `b4`): who stands where, which keys she presses, at which step the picture is taken. `w/beats.py` cuts the four, `w/all.py` lays the sheet.
- `w/gd/pics.gd` holds the drawing of lamp, puddle column, beams, lane, thrust, pulse and gathering light as real game code: copy from there.
