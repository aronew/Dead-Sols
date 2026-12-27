# The four of the river village: how each of them fights

For the one who builds them. Behaviour, tell and counter are the design's and stay as they are. Pictures: `key.png`, `beats/1.png` to `4.png` (Ferryman, Widow, Porter, Keeper), cut-outs in `cut/`; the first version lies in `before/`.
Units: cells; 60 steps a second; rectangles as in the code, `Rect2(x, y, w, h)` from its feet, looking right, up is minus. Rows = 26 minus the height in the place's plan. "Glint" = the red glint and the sound `warn` every enemy has; how early it comes is the number `warn` in `walker.gd`.

**Each has one best answer:** Ferryman: stay inside. Widow: step out of the shadow. Porter: jump. Keeper: leave the ring and run at her.
**The pair to build the place around is Ferryman + Widow:** he holds her at the end of his pole, and the Widow's shadow falls where one would back off to. The safe place is where the design wants her, inside his reach.
**All four are machines:** oil and splinters, no blood. All four have their mirror in the water. Whoever stands ONLY in the water belongs to the evening before and is nobody's enemy.

## Her numbers
Worked out step by step with the constants of `hero.gd` and `body.gd` (`w/hers.py`), not played.

| | |
|---|---|
| reaction | 15 steps |
| run from standing | 0.69 in 10, 1.29 in 15, 1.69 in 18, 2.53 in 24, 3.44 in 30, 4.37 in 36, then 0.163 a step |
| the other way round | 1.0 = 13, 1.34 = 16, 1.39 = 16, 1.5 = 17, 2.0 = 21, 2.4 = 24, 2.6 = 25, 3.0 = 28, 4.0 = 34 |
| at full run the wrong way | 1.34 and 1.39 = 19 |
| roll | 3.25 in 15 (she can strike from there), 5.37 in 24; free again 46 after it began |
| held jump | top 2.33; over 0.62 from 3 to 31, over 0.95 from 4 to 29, over 1.35 from 6 to 27; down at 35 |
| tapped jump | top 1.42; over 0.62 from 3 to 22; down at 27 |
| blows | first after 6, reaches 2.7 from her middle; out of a roll after 4; then about every 11. Strength 25, 28, 32; out of a roll 36 |

## Rules for all sixteen enemies that these four rely on
- **One strikes at a time** (new, `main.gd`, about 25 lines, once for all): whoever starts a wind-up books the step in which his blow lands; the next blow of anybody else must lie 46 steps later. Falling Widows and rings on the floor book too. Nobody has waiting times of his own any more.
- **Warning before the blow:** roll 19, low jump 22, jump over 1.35: 25, walking out of a spot 35 from the moment it stands still.
- **One meaning each:** red ring on the floor = Lantern Keeper, nobody else. Dark hard shadow = something falls. Red strip along the floor = something runs.
- **One look:** red `#d9402f`, edge 2 to 3 px, one strength; one glint; the game's row of small puffs; the teal of her roll. The flat red in the beats explains the picture to us; in the game there is only the glint, the Widow's shadow and the Keeper's ring.

| | Pole Ferryman | Eave Widow | Drowned Porter | Lantern Keeper (elite) |
|---|---|---|---|---|
| drawn, high x wide | 2.3 x 1.7, pole 3.4 | 1.3 x 1.9 (hanging 1.8 from beam to claw) | 2.5 x 2.8, raised 3.9 | 2.7 x 1.9 with the lantern |
| `half`, `tall` | 0.42, 2.2 | 0.80, 1.2 | 1.05, 2.4 | 0.42, 2.6 |
| life / `heavy` | 110 / 1.1 | 55 / 0.8 | 240 / 3.2 | 300 / 1.6 |
| damage | thrust 14, sweep 11 | drop 15 | hands 22, wave 14 | strike 18 |
| extends | `Walker` | `Walker`, with a new half under the ceiling | `PressWalker` | `Walker` |
| new code | about 120 lines | about 200 | about 60 | about 150, and `mark.gd` about 90 |

---
## 1. Pole Ferryman
**Against today's six:** the only one whose whole attack lies far away from him: the distance is the danger, his chest is safe.

| state | steps | what |
|---|---|---|
| follow | | stops at 4.2 from her. Closer than 1.3 he steps back (0.05 a step), never over an edge |
| `thrust` wind-up | 34 | **both hands go to the rear end of the pole, fists 0.3 apart**, the whole pole lies before him; he leans back. Glint at 15 (19 before) |
| thrust | blow at 34, there for 4 | `Rect2(1.3, -1.75, 3.1, 0.7)`, fixed at step 0: a step of 0.9, then 3.5 of pole. **Nothing nearer than 1.3** |
| `spent` | 52 | the pole stays out, he hangs behind it. The first two blows make him flinch, but he goes on |
| `shift` | 30 | **hands slide to the middle of the pole**, the rear end goes down behind him (1.1 of pole behind the rear hand). Glint at 8 (22 before) |
| sweep | blow at 30, there for 4 | `Rect2(-1.2, -0.6, 4.6, 0.6)`: low, in front and a little behind |
| recovery | 40 | the pole lies on the boards |

- **The sweep always follows**, with its own change of hands. Only a third blow or the critical blow after a perfect dodge cancels it: `spent` and `shift` count as wind-up for `breach`, `breach_at` 75 (two blows give at most 69, three at least 78), and a critical blow fills it at once (one line in `take`). He goes down, 84 steps.
- **Tell:** where the hands are. Rear end: thrust (beat 1). Middle: sweep (key). By ear: bamboo that creaks; a palm that rasps along it. Both sounds start with the wind-up.
- *Roll in:* from 4.2, begun 8 before the blow; her blows land 11, 26 and 38 after the thrust. 38 < 52: he is down before the sweep.
- *Wait outside, then close in:* from 4.8 it is 1.5 after his step: 15 + 17 + 6 = 38 < 52. From 5.9 it is 2.6: 15 + 25 + 6 = 46 < 52. Second and third blow then fall into the change of hands (step 17 of 30 at the latest); who stops after two must jump.
- *Jump the sweep:* 15 + 3 = 18 < 22. Even a blow begun at the glint is free in time: 16 + 3 = 19 < 22.
- **Edges:** stops like every walker; his pole reaches over them. On a floor one lower she stands under the thrust (its lower edge is 1.05 over his boards, her head 0.85). **Lifts:** never steps on one, no wind-up while the floor under her moves.
- **Three at once:** only the nearest may thrust, the others wait at 6.5. Never one on each side of her within the same turn: between two poles there is no inside. If a Widow falls between thrust and sweep, `spent` lasts 6 longer (two times 46 = 92, thrust to sweep is 86).
- **Clips:** idle 1, walk 16, turn 3, thrust 5 + 3, spent 1, shift 4, sweep 5, step back 3, hurt 2, hurt2 2, stagger 2, stunned 3 = **50 drawings on 5 sheets**, 1 sheet for his model. The pole is in no drawing; it is put in exactly (`exact` in `art/redraw/*.json`, like her blade).
- **Pieces:** head with knot, cape, two forearms, two hand-feet, trousers, the pole in two halves.
- **Stands:** landing, column 43.5, row 27 (first time, alone, 9 flat cells). Gallery, column 43, row 19, with a Widow (key).

**He and the man in the boat.** The boatman of the place is a friend and may never be taken for him. He is in none of these pictures.
| | the man in the boat | the Ferryman |
|---|---|---|
| where | ONLY in the water, far out: x 0.3 and x 83, no enemy within 30 cells | on boards, x 38 to 48, and like all bodies in the water too |
| head | wide straw hat, grey beard | bare head, black knot, half his jaw is metal |
| outline | closed and upright, pole straight up | wide open stance, pole level or slanting |
| colour | indigo from top to bottom | ochre cape |

**Please make the boatman's red sash straw** (`plan.md` of the place, chapter 5): a dark red sash is the Ferryman's, and straw hat with red sash is already today's Reed Archer.

---
## 2. Eave Widow
**Against today's six:** the only one above her, that does nothing at all but fall, and that she can bring down before it does.

| state | steps | what |
|---|---|---|
| `hang` | | legs round the beam, still. Hangs 1.8 below its underside. The lowest point is its feet (`pos`), so `box()` works as it is |
| `creep` | | when she is within 9: along the underside at 0.045 a step; she runs 0.163 and can simply leave. Splinters trickle, soft scraping |
| `scrape` | 30 | over her (less than 0.4 aside) it stops, claws dig in. **Place fixed.** Loud scraping, the shadow becomes full and hard. Glint at 11, at the claws |
| drop | 17 for 3.2, 18 for 3.6, 25 for 5.2, 28 for 6.2 | pushes off with 0.12, then the game's own gravity. Straight down |
| landing | 4 | `Rect2(-1.0, -1.2, 2.0, 1.2)` |
| `lie` | 48 | legs spread, eye up: open for everything |
| `scuttle`, `leap` | up to 60, 24 | runs up to 3 cells away from her, leaps up to the beam. On the floor it hurts nobody |

- **Tell, all three as the design wants:** scraping (a loop whose loudness follows the distance; heard before it is seen), pale legs under a dark beam, the shadow. **Its shadow has a body and six legs**, 2 wide, strength 0.35 while it creeps, 0.88 with a hard edge from `scrape` on. Never red, never a ring. It needs its own drawing: the game's `_shadow` is gone at 6 cells of height.
- *Step out:* 1.0 + 0.34 = 1.34 = 16 steps; 15 + 16 = 31 < 47 (30 + 17, the shortest). From the glint alone: 31 < 36. From a full run the wrong way: 15 + 19 = 34 < 36.
- *Strike it when it lies there:* she stands 1.5 away; reaction, turn, blows at 21, 32 and 44 of 48: 85 > 55.
- *Bring it down first:* any shot, or a double jump (feet at 3.9, blade 2.9 over them = 6.8; the claws hang 5.2 over the landing). One hit in the air and it falls onto its back (84 steps) without a blow.
- **Where it may hang:** where solid ground lies 4 to 7 over the floor (`level.solid`, looked up from her feet). Works in the turned room by itself. Never over a lift, never within 2 of a door, never where the floor is narrower than 3: there is always a way out.
- **Three at once:** one in the air; the next only creeps while the first lies on the floor.
- **Clips:** hang 2, creep 8, scrape 3, drop 2, land 3, lie 2, scuttle 8, leap 3, hurt 2, stunned 2 = **35 drawings, 0 sheets**: shells, tubes and an eye, inked straight from an exact Blender model. Moss and rust are flat patches of its texture.
- **Pieces:** three roof shells, the eye, six legs. Wood and oil.
- **Stands:** under the gallery, column 36.5 over the stones (the first enemy of the place, alone, 1 s of scraping before anything else). Under the front beam of the mask house, column 37.8, row 14 (key); the beam has to be solid in the room file.

---
## 3. Drowned Porter
**Against today's six:** the Press Walker beats one place in front of him and one can roll behind him; here only the jump helps.
**For the design, one line:** that the wave runs to BOTH sides is my reading of "a short shockwave along the boards"; if it should run only forward, one can get behind him and he is easier.

| state | steps | what |
|---|---|---|
| walk | | on hands and feet, 0.018 a step. Water drips from the box |
| `windup` | 48 | hands leave the boards (8), then **the whole torso comes up on both legs**: belly in rings, the yellow eye, elbows out, both hands over the box. 2.5 becomes 3.9 (top of the box 3.1). Glint at 26 (22 before), between the hands |
| slam | blow at 48, falling for 4 | `Rect2(-1.7, -2.2, 3.4, 2.2)`: under him and beside him |
| wave | 18 | two halves from the hands (1.4 left and right), 0.25 a step, 0.84 x 0.62, each **4.5 long** (today's runs 6.4): "short" |
| `stuck` | 60 | hands in the boards, head down. This is the time |

- **Tell:** the raised torso, the highest outline on the picture. By ear: straps that creak, water that pours.
- *Jump the wave:* 15 + 3 = 18 < 22, and nobody has to wait for the glint: the torso is up 30 before. The wave reaches her 3 (at 3 cells) to 11 (at 5 cells) after the slam and passes in 6; every held jump begun between 13 before the slam and the slam itself clears it at any distance.
- *Strike in the recovery:* off at 7 before the slam, down 28 after it, on him; blows at 34, 45 and 57 < 60: three.
- **Flinches** never. **Breaks** while the torso is up: `breach_at` 75 (today's Press Walker has 80, but three blows can come out at 78).
- **Edges:** the wave ends at every edge and wall and goes up and down steps (it does already). In beat 3 the right half ends at the gallery's edge, x 46. His arms need 4.2 of height.
- **Three at once:** one Porter to a floor. His wave does not touch the others.
- **Clips:** idle 1, walk 12, turn 4, windup 7, slam 4, stuck 3, pull out 3, hurt 1, stagger 2, stunned 3, rise 2 = **42 drawings, 0 sheets**, from an exact model: box, barrels, shells, straps, tubes. **Not proven for anything this large:** ink three poses first (stand, raised, hands down). If the shell of his back looks dead: 5 sheets, about 20 credits more.
- **Pieces:** box (bursts into boards; a jar, a wet coat, a child's lantern roll out), two barrels, two hands, shell, legs.
- **Stands:** at the back of the mask house, column 31.8, row 19 (the place's spot 35.4 moves there): dark calm wall, boards, 5.4 high. He sleeps on his hands until the Ferryman on the gallery is down or she comes within 5, then walks out onto the gallery, where beat 3 shows him.
- What today's code gives: `press.gd` whole, `Shot` kind `wave` whole. New: the second half of the wave, its length as a number, no back-hand sweep.

---
## 4. Lantern Keeper, elite
**Against today's six:** the only one that strikes a place and not a person, and that is helpless while her light is gone.

| state | steps | what |
|---|---|---|
| keeps away | | wants 5 to 7 between them; glides back at 0.06 a step, stops at edges. Slower than the hero on purpose. **The lantern hangs low** |
| `seek` | 40 | she looks at the floor. A pale ring crawls along the floor after the hero at 0.09 a step |
| **`fix`** | 36 | **the lantern goes up, the ring stands still and turns red.** Two dry knocks with the clapper in her other hand, then silence. Glint in the lantern at 14 (22 before) |
| strike | blow at 36, there for 8 | a shaft of lantern light falls into the ring: `Rect2(-1.05, -3.4, 2.1, 3.4)` from the ring's middle. Her lantern goes out in the same step |
| `dark` | 50 | she stands with a dead lantern and looks for the flame. Open |
| under half her life | | a second ring, fixed 26 after the first, where the hero is then. Never a third |

- *Leave the ring:* 1.05 + 0.34 = 1.39 = 16 steps; 15 + 16 = 31 < 36. From a full run the wrong way: 34 < 36.
- *Close in:* from 5.5 she needs 11 steps more until 2.4 is reached: 31 + 11 + 6 = 48 = 12 after the strike; blows at 12, 23 and 35 of 50. From 9.0, the farthest: 15 + 50 + 6 = 71 = 35 after it: one blow.
- *Second ring:* falls at 62. Who keeps running is out of both after 2.2 cells = 15 + 22 = 37. Who stopped and has to start again: 26 + 15 + 16 = 57 < 62.
- **Flinches** in `seek` (the ring is gone) and in `dark`. In `fix` she does not, but **breaks** at 70 (three quick blows): the ring goes out and nothing falls.
- **A way out always:** a ring is only fixed where the floor goes on for at least 1.5 on one side.
- **How she stays readable:** higher than the others in the picture, alone, in her own light, never beside a Porter, who raised is 1.2 taller. In the dark she is the brightest thing there; the ring lies over the shadows and under the figures, on steps and slopes too (`level.path`). The knocks tell the time to everybody who looks elsewhere.
- **The design's rules:** a plain double line, no hand, no shrinking, nothing that counts like a clock. Only her own lantern goes out; the light of the place never changes.
- **Clips:** idle 4, glide 10, turn 3, seek 3, lift 5, strike 3, dark 4, relight 3, hurt 2, hurt2 2, stagger 2, stunned 3 = **44 drawings on 6 sheets of 8**, 1 sheet for her model. The lantern is a piece of its own on a `Cord` and in no drawing.
- **New:** `mark.gd` (mark on the ground that follows steps and slopes, shaft of light with hard edges after `beam.gd`, its warning in `danger()` for the test player). The Widow's shadow uses the same ground line.
- **Pieces:** head, two sleeves, robe in three, clapper, lantern (rolls, burns 2 s, goes out). When she falls all rings are gone in the same step.
- **Stands:** roof, column 46, row 13, before the quiet supper room: 9 flat cells. One Ferryman at column 41 comes first; she begins when he is down.

---
## How many, where, never
- **Never more than three awake, never Porter and Keeper at once.** Widow 2, Ferryman 2, Porter 1, Keeper 1 on the spots of chapter 9 of the place's plan; the rest are today's drones and archers.
- **The key keeps this rule:** Ferryman and Widow fight; the Porter stands on his hands at the back and has not noticed her; the Keeper waits on the roof, lantern low, no ring. Nobody stands on the hoist.
- **Turned room:** x' = 96 - x, columns turn with the room. There the roofs come first (Keeper at column 50 of the turned room), gallery and stones are a side way.
- **Never here:** first picture, bank, white wall, supper room and everything beyond x 50. That half belongs to the water.

**Beats 2 and 4 stand where the moment shows best,** not on the spots above: the Widow over the landing (42.3), the Keeper on the stones, where the mirror doubles ring and lantern. Both would work there too.

## Where I did not follow the notes
**No ring in the key at the spot she has just left.** The Keeper is not awake there: she would be the fourth fighter, together with a Porter, and her light would have to fall through the roof. The ring is in beat 4, exactly at the spot she has just left. Everything else is changed as asked. Beat 3 shows the raised torso instead of the running wave, because the torso is the design's tell; the red strips say where the wave will run.

## Built once for all sixteen
The booking of blows (`main.gd`). A blow that travels with the body and stops at walls and edges (Ferryman's step). A mark that follows the ground (Keeper, Widow). A long stuck state in which damage counts towards breaking (Ferryman, also Thug and others). The list of who has steel bones: oil or blood.

## What it takes
| | drawings | sheets | |
|---|---|---|---|
| Ferryman | 50 | 5 + 1 model | cloth, face |
| Widow | 35 | 0 | exact model |
| Porter | 42 | 0 | exact model; if it fails 5 |
| Keeper | 44 | 6 + 1 model | cloth, face |

13 sheets, one in five again: 15.6 x 3.25 = **51 credits**. Without the two model sheets, with the design's sheet as the model: 43 (decide once for all districts). With the Porter on sheets too: 70.

## Order
1. **Porter**: two thirds of him exist and he costs nothing; his three test poses also show whether a large machine can be inked from a model. 2. **Widow**: free as well; walking under a ceiling and falling is the only new kind of movement. 3. **Ferryman**: first credits; then the pair is played on the gallery. 4. **Keeper**: `mark.gd` last, when one can see whether a ring is still readable among the others.

## Only the design can say
Is the Lantern Keeper **one person**, met once in a run, or a kind that may stand in several places of the river district?

## What stays weak in the pictures
- **Ferryman:** his face looks away over the pole, as on the sheet. In the game he looks where he thrusts.
- **Widow:** drawn from above in a picture seen from the side; her model must be posed for the game's low eye. In the key, small, her front claws mix with the masks behind them; the shadow reads first.
- **Porter raised:** put together from the sheet's pieces: the right hand is the left one mirrored, belly and upper arms are drawn by script. The outline is right, the finished drawing has to be made.
- **Keeper:** in the key her arm is still half out, because it is the sheet's arm turned at the shoulder. At rest it should hang lower, so that lifting it is a bigger change.
- **Beat 4:** the teal picture of her roll inside the red light turns muddy when small.
- **The place** is the painter's, not a capture: the village is not built. Its ink is now about 2 px as in the game.
- To make them again: `cd paint; python3 key.py; python3 beats.py 1 2 3 4; python3 all.py` (one minute).
