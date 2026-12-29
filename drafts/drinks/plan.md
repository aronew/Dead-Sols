# Nagi's drinks

Agreed on 29 Dec: all fifteen get built. Nagi pours one free drink on each of the first three train rides, three are offered (Bold, Cool, Strange), and it lasts for the run (docs/gdd.md). This is the plan as it was before the building began; what the game does in the end stands in docs/drinks.md.

## Bold

### Pinwheel

**Your second jump is also a cut, all around you.**

Nagi: "Careful. This one spins the room, and everybody in it."

The second jump was only height. Now she jumps INTO people on purpose, spins, and is already in the next cut. One feels it with the first jump of the run.

- **Fits:** All six swords. Giant sword: a heavy blow without the long wind-up. Twin blades with SWALLOWS: the spin is golden because her feet are off the floor, and it bleeds. Long katana: a mark on everybody around her. Works against one boss too. With a gun in her hands the sword still does the spin.
- **Numbers:** One blow, 4 ticks after the second jump. 2.2 cells to each side, from 2.6 cells above her feet to 1.4 below. As strong as the first air cut of her sword: katana 26, giant sword 58, long katana 38, whip sword 28, motor sword 34, twin blades 2 x 11. Once per second jump. It gives no hop from Extra Hops.
- **Code:** hero.gd, _try_jump(): the branch air_jumps > 0 starts a counter of 4, counted down in tick(), cleared in hurt(). Then game.swat() and game.strike() with the power of sword.swings[sword.air[0]], by = sword. Drawing 'flip' is there. The trail is one round line in fx.gd, not tied to the blade, so it also works while she holds a gun. Long katana: no click follows, the marks wait for her next cut or open after 190 ticks as today.
- **Effort:** small. **From the first run:** yes

### Extra Hops

**Every enemy you hit in the air gives you one more jump.**

Nagi: "Beer has hops. Now you do too."

People stop seeing enemies on a floor. They see stepping stones. A drone is no longer a pest, it is the next step.

- **Fits:** Twin blades with SWALLOWS most of all, because it keeps her feet off the floor. Whip sword finds somebody from far away. Double-barrel fired straight down hits a whole group. A plain katana with its two air cuts already gains. Gun hits count too.
- **Numbers:** One jump for each enemy until she lands. Never more than one spare jump. The same enemy again only after 45 ticks: by then she has fallen about 3 cells, so one big enemy alone is no endless lift. It gives back the jump only. The short float of her air cuts and of the guns comes back only on the floor.
- **Code:** main.gd, next to hero.won() in _hit(), shot() and saw(): if she is not grounded and this enemy is not in her list, hero.air_jumps = 1. The list holds who and when, and is cleared where grounded resets air_jumps. Not for the Pinwheel spin and not for the shadow of Double Vision. Run the way test: hops may reach ledges meant for later moves.
- **Effort:** small. **From the first run:** yes

### Express

**While a kill makes you fast, you run straight through people and cut them.**

Nagi: "This one does not stop at every station."

The speed after a kill is in the game, but it only feels nice. Now it is a plan. Wound the row, kill the first one, and run through the rest.

- **Fits:** Any weapon, gun kills count too. Red SMG: wound them all, then run. Long katana: every pass leaves a mark, and with LAST LOOK they all stand behind her. Motor sword and bleeding give the first kills. Weak against one enemy alone.
- **Numbers:** 24 damage for each pass, the same enemy again after 40 ticks at the earliest. That is low on purpose: it finishes the wounded, it does not kill fresh ones (60 to 260 life). One kill gives 1.3 seconds of it, two in a row about 4. She runs 12 cells a second then, not 9.9. She can still be hit. A shield stops the cut, but not her. It never works in a roll.
- **Code:** hero.gd: passing() is also true while flow > 0.25 and state is MOVE on the ground, so main.gd _spread() no longer pushes her aside. In _flow(): one game.strike() on her own box, with a list of who and when, by = sword, no freeze. The pale echo behind her is drawn already. The 24 grows with the + and ++ of the sword, because enemies get more life.
- **Effort:** small. **From the first run:** yes

### No Spill

**Roll in the middle of a swing, and the swing goes on after the roll.**

Nagi: "Move how you like. My glass stays full."

Today a roll throws the swing away and starts the round again. Now she lifts the giant sword, sees the danger, rolls through him, and it comes down on his back. Slow weapons suddenly feel daring.

- **Fits:** Best with slow, heavy blows: giant sword (62, 58 and the leap), last cut of the katana (50), whip arc (40). Good with STUBBORN: take the blow or roll, both are right. Works at a boss. A little for the twin blades: their wheel is not lost any more.
- **Numbers:** The roll counts as the wind-up. The blow lands 3 ticks after she can leave the roll (tick 15), so about 18 ticks after the press. It has its normal damage and lands OUTSIDE the safe part. So pressing cut and roll together wins nothing: today the lunge out of a roll does 66 with the giant sword anyway. The round goes on too: after blow three comes blow four. If she rolled past him, she turns to him. A swing that has landed already gives nothing.
- **Code:** hero.gd, _try_dodge(): coming from S.ATTACK before the last hit, remember swing, st, swing_hits and combo. In _dodge() at st 15: _swing() again with st = the smaller of (old st + 15) and (hit - 3), and sprite.seek(st), the same trick as from_run. The turn: gap_ahead() both ways, as twin.gd choose() does. Moves without a blow of their own (leap, hook, saw, click) begin again from their start.
- **Effort:** middle. **From the first run:** no, unlocked at Momo

### Drinks on Me

**Slam down, and everybody near slides to your feet.**

Nagi: "Say it loud and watch them come running."

The slam was an ending. Now it is a beginning: slam, they slide in, and THEN she cuts. Archers who kept their distance suddenly stand next to her.

- **Fits:** Whip sword with CORNERED: a crowd on both sides is what it wants. Motor sword with NEVER ENOUGH: brings the next one to the hot saw. Double-barrel: everybody at arm's length. Laser cannon: one tidy row. Weak against one boss.
- **Numbers:** 6 cells to both sides, same floor, only whom she can see. The slam hurts only its own small circle, as today (katana 45 within 1.8 cells). Whoever comes from further away takes no damage. The slide takes 12 ticks after the blow. Light ones come all the way, a Riot Shell half, a Press Walker a quarter. Nobody is pulled over an edge. The same enemy only every 90 ticks, so slamming again and again does not hold a room still. Drones stay up there.
- **Code:** hero.gd, _crash(): for each enemy on this floor whom level.sees() finds, start a pull. A small counter in mob.gd does the slide with step_x(), stops at edge_ahead(), and holds him meanwhile, as the whip sword does with 'held'. Whoever is winding up lightly flinches first. Whoever is armoured in his blow stays where he is, or his blow would land in an empty place. Lines from fx.wind() towards her.
- **Effort:** middle. **From the first run:** no, unlocked at Momo

## Cool

### Barrel Roll

**Every roll loads your gun.**

Nagi: "Yes, it is a joke. No, I am not sorry."

No more waiting for shells. Bang, bang, roll, bang. The hands find a beat at once, and the roll goes towards them instead of away.

- **Fits:** Double-barrel: roll through him, one more shot into his back. Red SMG: slide on both knees and never run dry. Laser cannon: a roll and one tap is a real beam. With ON THE TAB the paid third shot still needs a full reload. Needs a gun. Works at a boss.
- **Numbers:** It loads when the roll BEGINS, so a leap out of the roll at tick 10 loads too. Double-barrel: ONE shell. Counted with all waits, about 250 damage a second instead of about 220. Red SMG: all 30 rounds, instead of a reload of about 44 ticks. Laser cannon: one lamp more, up to 3. That is 85 instead of 45.
- **Code:** A small new function in arm.gd, topped(), empty for swords. Not rested(): that would set the laser back to 2 lamps. double.gd: loaded = mini(loaded + 1, 2), loading = -1. smg.gd: rounds = MAGAZINE, loading = -1. laser.gd: if fill < 3, fill = minf(fill + 1, 3). Called in hero.gd _try_dodge(), the sound 'shut' at tick 8.
- **Effort:** small. **From the first run:** yes

### Chaser

**Cut him, shoot him, and your next cut is the big one.**

Nagi: "First the strong one. Then something to wash it down."

Cut, bang, BIG CUT. One simple beat of three with both hands. Whoever always forgets the gun will never forget it again. It works at a boss, because it needs no kill.

- **Fits:** Every sword with every gun, and each sword has its own big one. Katana: the heavy cut (50). Giant sword: the leap (105). Twin blades: the wheel (4 x 8, bleeding). Long katana: the hard first draw (46), and it clicks right after. Whip sword: hook him and pull him in (14 and 56). Motor sword: she stands on it and saws. Needs a gun.
- **Numbers:** The cut must land, the shot must HIT within 40 ticks, the next cut must come within 40 ticks after that. One bullet of the SMG is enough. No extra damage: the prize is to skip the small cuts. Giant sword: the leap does 105 here, not 160. Long katana: the click comes 8 ticks after the draw and opens two cuts for 34. On the floor only, and not straight out of a roll. A short white glint on the blade says it is ready.
- **Code:** arm.gd: one new name for each sword, chaser = 'atk4'. giant 'atk3', twin 'atk3', long 'atk1', the rest 'atk4'. hero.gd: note the tick in _blow() and in struck() of the saw. Set the mark in Main.shot(), _hit() when by.is_gun. _try_attack() takes arm.chaser when the mark is fresh. draw_arm() clears combo, so the mark stands apart. giant: a flag so that _crash() takes power[0].
- **Effort:** small. **From the first run:** yes

### Rebound

**Roll into a wall and you shoot back off it.**

Nagi: "Walls are only shy. Lean in."

A wall was the end of a good roll. Now it is a springboard. The player looks for walls, throws himself at one, and comes back over their heads before they have turned round.

- **Fits:** The COOL glass that needs no gun. Whip sword with CORNERED: she looks for walls anyway. Laser cannon with HOMECOMING: she and her beam both come back. Double-barrel: fly in and fire close up. Giant sword: a lunge of 66 out of nowhere. Strong in trains, halls and tight cells, weak on wide roofs.
- **Numbers:** She flies back with the speed of a leap out of a roll: about 5 cells, further if she started high up. A cut within 40 ticks is her lunge out of a roll: katana 36, giant sword 66. No golden blow. She stays safe only for what was left of the roll (24 ticks in all), and a blow or shot ends that. Once for each time in the air, and the next roll waits 22 ticks as always, so nobody climbs a shaft with it. A low edge still pulls her up.
- **Code:** hero.gd, _dodge(): where 'wall != 0 and _try_mantle()' says no: turn dir, vel = (0.20 * dir, -0.20), leap = LEAP, ramp = 1, dodge_wait = DODGE_WAIT, state MOVE. The rest of the safe ticks go into a new number that _swing() and the guns set to 0, not into 'safe', which would last through a blow. fx.kick_up() at the wall. The lunge in the air should be looked at once: its drawing was made for the floor.
- **Effort:** small. **From the first run:** yes

### Hang Time

**You do not fall while you shoot.**

Nagi: "Up there nobody can ask you to pay."

Jump, hold the trigger, and she hangs over the street in her own muzzle fire. This is the picture everybody wants from an anime gun fight. It is worth saving sols for.

- **Fits:** Red SMG: a whole magazine down on the crowd. Laser cannon: she fills all five lamps up in the air. Double-barrel: the second shot lifts too. Then down with a slam, or into the air cuts of the twin blades with SWALLOWS. Archers and drones are the answer to it. Needs a gun.
- **Numbers:** One float for each time in the air, 150 ticks (2.5 seconds) at most. It ends when the magazine is empty or the beam goes off. Only the FLOOR gives it back, no hop. So: one magazine of 30, or one big beam (3 lamps take 62 ticks). Double-barrel: the second shot lifts her 1 cell, once, instead of only slowing her. She drifts at half her speed.
- **Code:** smg.gd, carried(): while firing in the air, hero.vel.y = minf(hero.vel.y, -Body.GRAVITY) every tick. Checked: then she sinks 0 cells. Both older ways sank 4 to 9 cells in one magazine. laser.gd: the same in _load(), FLOATS 150, and floated is not cleared by a hop. double.gd, _up(): 0.225 instead of HOLDS, once. The SMG has no air drawing that points down: it needs one or two new ones, pointing down ahead of her as the laser does, and _aim() may bend more there. That is most of the work. Run the way test.
- **Effort:** middle. **From the first run:** no, unlocked at Momo

### Corkscrew

**Your shots bend towards the last one you cut.**

Nagi: "It goes in crooked and it comes out right."

The sword chooses, the gun obeys. Cut one, leave him, run from the others and shoot wherever you like. Bullets that turn in the air: nothing else looks like that.

- **Fits:** Bleeding katana with a red SMG with Second Bite: every bullet finds the one who bleeds. Long katana with LAST LOOK: she looks away and still hits him. Laser cannon: through the first one, then over to the marked one. Good against archers behind a shield. Needs a gun. Against one boss it only means that she never misses.
- **Numbers:** Up to 12 cells, only if she can see him. Bullets and beam keep their normal damage. The laser makes one bend, after the first enemy it meets or at its end, and nobody is hit twice by one beam. Double-barrel: the normal blast, and one thick curved streak that reaches him up to 8 cells away for 50. The mark is a small steady light on him. It moves with the next cut and goes out when he dies.
- **Code:** hero.gd remembers the last one cut, from struck() of the sword. volley.gd: a Round is one straight line today, in flight and in drawing. It must keep a short list of points and turn a little each tick. laser.gd, _burn(): a second game.pierce() with the same list of hits, and a second Beam. double.gd: one Round of its own. The light on him: Mob._draw_marks() shows how.
- **Effort:** middle. **From the first run:** no, unlocked at Momo

## Strange

### Double Vision

**Your shadow repeats every cut a moment later.**

Nagi: "How many of me do you see? Good. It works."

She cuts, rolls away, and the cut comes again without her. Soon the player leaves cuts behind on purpose: in a doorway, or in front of a runner. That is a new skill, and it works at a boss.

- **Fits:** Any sword. Giant sword: one slow blow becomes two, and she can roll in between. Twin blades: more bleeding. Long katana: the shadow leaves a mark too, and two marks open for 34 instead of 20. Whip sword: the shadow holds the other side. A gun goes well with it: cut, step back, shoot while the shadow cuts.
- **Numbers:** 28 ticks later (about half a second), on the spot where she stood, looking the way she looked. 40 percent of the damage. It comes even if her own cut missed. It pushes nobody, wins back no life, gives no hop and does not count for Chaser. Slams too. Motor sword: every fifth bite. If it is too strong, 30 percent.
- **Code:** hero.gd, _blow() and _crash(): on the hit tick put area, power, direction and drawing into a list with 28 ticks to wait. main.gd works it off like 'cuts', with game.strike() and an empty list of hits, and without hero.won(). fx.ghost() draws only one still picture today. The shadow should play the last six ticks of the swing. That is most of the work. Pale, and behind everybody, so that it never hides a red warning.
- **Effort:** middle. **From the first run:** yes

### His Round

**Roll at the last moment, and his blow hits his friends.**

Nagi: "This round is on him."

She steps out of the way and lets them do the work. The player walks into the thickest crowd and waits for the biggest blow. She blocks nothing: it is still a roll.

- **Fits:** Any weapon, because the roll does it. Best against many. Whip sword with CORNERED stands in the middle anyway. Katana with QUICK ANSWER trains the same eye. Slow time, the double blow and the cut straight through stay as they are today, so sword and gun both go on from it.
- **Numbers:** 45 damage to the others where his blow lands, 1 cell wider. 25 to himself, so it is not useless in a duel. Both grow with his strength, as his blow does. If his attack is a dash, a wave or a hook, the place is around HER, 2 cells to each side. An arrow she slips through flies on with four times its damage (52), as a struck arrow does today. It must come in the first 15 ticks of the roll.
- **Code:** hero.gd, slipped(by) gets a second value, the place. Walker.hit() passes its own area. Drone, wave and hook pass nothing, because the drone never sets strike_at: then the box around her counts. slipped() runs in the middle of his own tick, so the strike waits one tick in a list like 'cuts'. Arrows: shot.gd, _try_hero(): foe = false, damage *= 4, the rest is there. Each new enemy with a dash must be checked once.
- **Effort:** middle. **From the first run:** yes

### Hot Sake

**After a hit, you run and cut faster until the pale part of your life is gone.**

Nagi: "It burns at first. Then you will like it."

A hit makes people shy. Now it makes them wild: the legs and the blade are quick, and one throws oneself back in to win the life back. The bigger the wound, the longer the rush.

- **Fits:** Any weapon, any enemy. Giant sword with STUBBORN: she takes the blow, and the swing is golden AND quick. Double-barrel with ON THE TAB: the paid shot opens the pale part too, so she buys speed with her life. Motor sword and SMG bite and fire a little faster.
- **Numbers:** Legs 30 percent faster, the same as after two kills. It does not add up with that: the bigger one counts. The wait after each blow is half as long: a round of the katana takes 51 ticks instead of 67. SMG: a shot every 4 ticks instead of 5. The saw the same. After a blow of 16 it lasts 2 seconds. While she keeps hitting, the pale part waits. Winning all of it back ends the rush, after about four cuts. The pale part of the bar is the only sign, plus the echo behind her.
- **Code:** No second hero.tick(): that would stutter. hero.gd: a question hot(), true while hp < rally. _run() takes the bigger one of flow and hot(). In _attack(): next and free become hit + half of the wait, never sooner than 3 ticks after the last blow of the swing. won(): with hot() set rally_wait = RALLY_WAIT. RATE in smg.gd and EVERY in motor.gd become a function. Damage and drawings stay the same.
- **Effort:** small. **From the first run:** yes

### Swap Seats

**Shoot out of a roll, and you change places with whoever you hit.**

Nagi: "You did not like your seat? Take his."

Roll, bang, and she stands where he stood. He looks the wrong way, and his friends stand around him instead of her. This is the glass people will tell their friends about.

- **Fits:** Red SMG and laser cannon reach far: jump across half the room to the archer. Long katana with LAST LOOK is made for it: after the change he stands behind her back. Katana and twin blades cut him before he has turned. Also a way past a Riot Shell. Works close up with the double-barrel. Needs a gun.
- **Numbers:** Only if the trigger is pressed fresh DURING the roll. Holding it down does nothing, and a shot after the roll is a normal shot. So it does not happen by accident. Up to 9 cells. Both must fit in the other place and both must have a floor within 3 cells below. If not, it is a normal shot. Never bosses. If he was winding up, his blow breaks off, or it would land on her. He needs 9 to 40 ticks to turn, by kind. She is safe for 10 ticks or until she strikes. The laser takes the last one in the line.
- **Code:** hero.gd, _dodge(): pad.shoot sets a mark, gone 40 ticks after the roll or with the next shot. Main.shot() and _hit() with by.is_gun put the pair into a list, done one tick later: swap pos and last, set fall_from, clear vel and bump, flinch(). Before that a test like _free() in body.gd, level.sees() and level.floor_below(). Two short white trails. The camera follows softly already: try it over 9 cells.
- **Effort:** middle. **From the first run:** no, unlocked at Momo

### Upside Down

**Your jump protects you now, and your roll does not.**

Nagi: "Same glass, other end. Try not to spill."

The one habit everybody has is turned round. Danger means up, not aside. At first one dies of it. Then one flies through a room and cannot imagine playing in any other way.

- **Fits:** Twin blades with SWALLOWS and everything that likes the air. Double-barrel: jump over the blow and fire straight down on him. Extra Hops and Hang Time feel natural with it. His Round and the slow moment now belong to a JUMP at the last moment. Works with any weapon and at a boss.
- **Numbers:** The same numbers as the roll, only on another button. 24 safe ticks from ONE press, from the floor or in the air, the first 15 count as the last moment. Then 22 ticks until a jump protects again. So more jumps never make her safer than the roll does today. A blow or a shot ends it. The jump may break off any swing, and a hurt move after 8 ticks, just as the roll does. The roll is as fast as before and still goes through people. A pale trail shows a jump that protects. No trail, no protection.
- **Code:** hero.gd: a counter 'guard' and its wait, started in _try_jump(), ended in _swing(), at each shot and in hurt(). invulnerable() asks guard instead of S.DODGE, slipped() asks guard instead of st. _attack(), _slam(), _slam_land(), _heal() and _hurt() try the jump where they try the roll. main.gd, _spread(): no pushing while guard > 0. Walker, drone and shots only call invulnerable() and slipped(), so they stay as they are. Every new enemy needs one test with it.
- **Effort:** middle. **From the first run:** no, unlocked at Momo

## Three that go well together

- **name:** Same Beat; **weapons:** Plain katana and plain double-barrel. Everything here is there from the start.; **drinks:** Barrel Roll + Chaser + Express; **play:** Cut, bang, bang, and the big cut comes at once. Together that is about 275, enough for a Press Walker (260) in about a second. Roll through the next one: a shell is in. The first kill makes her fast, so she runs straight through those who are wounded already.
- **name:** Never Down; **weapons:** Twin blades SWALLOWS and double-barrel with Shock; **drinks:** Pinwheel + Extra Hops + Hang Time; **play:** Jump into them, spin, and the spin is golden. Two quick cuts hit two people, and each hit gives the next jump. Point the gun down, fire twice, and the flash runs through the blood below. Float, short hang and shots come back only on the floor, so she has to land somewhere. Choose the place well.
- **name:** On Credit; **weapons:** Giant sword STUBBORN and double-barrel ON THE TAB; **drinks:** Hot Sake + No Spill + Drinks on Me; **play:** The third shot costs life. The pale part opens, and she is fast. Slam: the room slides to her feet. Now she lifts the giant sword. Take the blow, and it turns golden. Or roll through it, and the sword comes down after the roll. Either way she wins her life back.
- **name:** Don't Look Back; **weapons:** Long katana LAST LOOK and red SMG LAST WORD; **drinks:** Swap Seats + Double Vision + Corkscrew; **play:** One draw marks him, and her shadow marks him again. Roll, press the trigger in the roll, and she stands where he stood. He is behind her now. The sword clicks and he falls apart behind her back. The next one is marked. She runs away from him, and every bullet turns round in the air.

## Risks

- Nothing here is agreed, built or played. All numbers come from reading today's code and from sums on paper.
- MEND THIS FIRST, before any drink. hero.won() gives back 12 percent of the POWER of a blow for every enemy hit, even if he had 5 life left. A full laser beam gives 27.6 life for each enemy. New rule: 12 percent of the life really taken, and at most 15 life for one blow, all enemies together. Places: _hit(), shot(), saw() and _open_cuts() in main.gd, open_up() in long.gd.
- FOUR HOUSE RULES keep the set clean. 1: weapons give golden hits, drinks give moves, so no drink says 'critical'. 2: a blow or a shot ends every extra protection. 3: whatever keeps her in the air comes back only on the floor. The hop is the one exception, once for each enemy. 4: no drink makes her safer than the roll does today, and none gives more life back.
- HOW NAGI SETS THE TABLE. First ride: one glass of each mood. Second and third ride: any three she has not taken yet, and a glass left standing may come back. With nine glasses from the start, one run then shows about seven of them, not all nine. At least one glass always fits the weapons she carries. On the last ride before a boss, at least one glass works against a single enemy: Pinwheel, No Spill, Barrel Roll, Chaser, Rebound, Hang Time, Double Vision, Hot Sake or Upside Down.
- GUN. Five glasses need one: Barrel Roll, Chaser, Hang Time, Corkscrew, Swap Seats. Without a gun Nagi does not set them out and takes a BOLD or STRANGE one instead. Ten glasses work without a gun, seven of them from the start. Among the COOL ones only Rebound does.
- TWO PAIRS SHE NEVER SERVES in the same run. Pinwheel and Upside Down: the spin would end the protection of the jump. Barrel Roll and Swap Seats: with Barrel Roll one shoots out of a roll all the time and would change places by accident.
- TEST FIRST, too strong? Extra Hops with Hang Time and the laser cannon: she must land after one big beam. Barrel Roll with ON THE TAB: the paid shot must wait for a real reload. Double Vision with the giant sword. Drinks on Me again and again with the giant sword: the 90 ticks for each enemy are the brake.
- WAYS. Extra Hops, Hang Time, Rebound and a second lift of the double-barrel reach a little further than today. New moves shall open closed ways for good, so no drink may open them. Run the way test with each of them.
- WORK. Seven are small. No Spill, Drinks on Me, Hang Time, Corkscrew, Double Vision, His Round, Swap Seats and Upside Down are middle. Hang Time needs new drawings with the gun pointing down. Corkscrew needs bullets that can fly in a curve.
- BUILD FIRST, to see if drinks are fun at all: Pinwheel, Extra Hops, Barrel Roll, Chaser, Double Vision. Then His Round, Express, Rebound and Hot Sake. That is the whole start set.
- Fast hands need calm eyes. Shadows and echoes stay pale and behind everybody. They must never hide a red warning.
- SPARES: Heavy Water, if Hang Time is too much work: every landing from high up hits like a small slam, shown and heard only when it hits somebody. After that Hair of the Dog, but only once the life won back is mended.

## Open questions

- His Round: may a roll at the last moment turn his blow against his friends? She blocks nothing, but it is the nearest of all to a parry.
- May a STRANGE drink take something away? Upside Down takes the protection out of the roll. I say yes, but only for STRANGE ones, and never on the first run.
- Does she always have a gun by the first train ride? I would put one gun case in every first district. If not, four of the five COOL glasses can stay away.
- Nine glasses from the start and six at Momo's. Is that right, or shall twelve be there from the start, so that runs differ more?
- May a glass she left standing come back on a later ride? I say yes, because one starts to hope for it.
- Changing a drink later for gold stood in an older plan. Is it still wanted? I say no: one glass, one choice.
