# Weapons with a rule or a power, a proposal

Nothing here is agreed or built. The nine weapons stay as they are. A find looks the same but carries ONE more sentence: its own rule, or a power.

## A rule for each weapon

### Katana: QUICK ANSWER

**Cut him while he lifts his weapon, and it is critical.**

The old duel: strike first. It teaches what every fight needs, watching the enemy. It is no parry: she blocks nothing, and if she is late she rolls. Dash into an archer who draws his bow and two cuts kill him, where the plain katana mostly needs three. Light enemies flinch at the first cut, so they give one golden cut each. A Press Walker does not flinch: two golden cuts in one wind-up (about 85) usually put him on his knees.

*To build (small):* New question in game/src/arms/arm.gd: critical(m), false for all plain weapons. Here: m.winding_up() and no shield up, m.guards(...) false, because the Riot Shell also counts as winding up while he pushes with his shield. All six enemies answer winding_up() today. The new sixteen must too.

### Giant sword: STUBBORN

**Get hit in the middle of a swing, and that swing is critical.**

Only this sword swings on through a blow, so only this sword can have the rule. Everybody else rolls away; she starts the big swing into the blow. A hit of 16 leaves about 13 life to win back, and one golden swing (62 becomes 99) brings back 12 of it.

*To build (small):* game/src/hero.gd, hurt(): the branch with arm.firm sets a mark on the sword. _swing() clears it, and so must _begin_slam(false). The leap goes into the slam without a new swing, so the mark lasts until she lands. If the blow had already landed, the mark goes to her next swing. Ask once for the whole swing, not for each enemy. The running trail turns gold (class Sweep in fx.gd).

### Twin blades: SWALLOWS

**Every cut is critical while her feet are off the ground.**

The shortest weapon gets a place of its own: the air. Her third move already leaves the floor, so everybody finds it by accident. The three swings in one jump do about 128 instead of 80, and she still has to come down, where archers and drones wait. The small cuts bleed as on every pair of twin blades.

*To build (small):* critical(m) is: not hero.grounded. She already floats for her first three swings in the air (hero.gd, _attack()). The slam lands on the floor and does not count. No extra standstill for these golden cuts, or the picture stutters.

### Long katana: LAST LOOK

**Turn your back on him, and his cuts open critically.**

The most anime picture of all: she looks away, the sword clicks, he falls apart behind her. My own answer, because the two checks disagreed about standing still. No waiting, and it is a real risk: her back is open. One cut opens for 32 instead of 20, two for 54, three for 96. An archer now dies from one draw and a turn. After a dash through a whole row they are all behind her anyway.

*To build (small):* game/src/arms/long.gd, open_up(): is he behind her, (m.pos.x - hero.pos.x) * hero.dir < 0? Today the cuts open in the same tick as the click, before she has turned, so this version waits 8 ticks in between. The bonus for the full round (1.4) and this one (1.6) do not multiply; the bigger one counts. Shooting backwards while she runs away counts too.

### Whip sword: CORNERED

**Critical when someone is in front of her and someone, or a wall, is behind her.**

Everybody runs from this spot. Here the player looks for it, and the ring that hits all sides finally has its moment. The wall is in the rule so that it also works against one enemy or a boss.

*To build (small):* Asked once for each blow. Look both ways in game.mobs, within about 4.5 cells, as Main.gap_ahead() does, but it must be two different enemies: today a thin one who stands inside her would count on both sides. The wall: level.reaches() behind her, 1.5 cells. The chain can already glow gold (chain_.hot in whip.gd).

### Motor sword: NEVER ENOUGH

**Once it has killed, it bites critically until you let go of the button.**

The saw already asks her to hold on. Now there is a reason not to stop: drag the hot blade into the next one, and the next. To roll away she must give it up. My answer to the third dispute: 'against a wall' stands in the list almost word for word, and 'wet floor' is true nearly everywhere outside. The hardest bites go from 14 to 22. Weak against somebody who stands alone.

*To build (small):* game/src/arms/motor.gd, struck(): if he is dead now, set a mark. Clear it when attack is not held, when she is hurt, or when she does anything but saw. Main.saw() knows no critical bite yet: more damage, gold sparks and more mess for each enemy, without the stop of 4 ticks that _bite() makes for a perfect roll.

### Laser cannon: HOMECOMING

**A beam that meets a wall comes back.**

A joy without any numbers. She starts to look for walls and lines, and whoever sneaks up behind her is hit too. The way there does full damage, the way back 60 percent. On open roofs it is a plain laser.

*To build (middle):* game/src/arms/laser.gd, _burn(): level.reaches() already finds the wall. Then a second game.pierce() with a list of its own for who was hit, and a second Beam. A shot into the floor from the air is mirrored. The wall must be inside the picture, because the beam ends at its edge.

### Red SMG: LAST WORD

**Shots fired back over her shoulder are critical.**

Only our gun can do this. Running away becomes an attack. To keep it from being the safest way to play, this one only looks back at somebody within 5 cells, not 9: she has to tease him, not flee. That is about ten shots of 14 instead of 9, then he is too far behind. Shields, archers and drones are the answer to it.

*To build (small):* game/src/arms/smg.gd: critical when the drawing is run_back, and FOLLOWS is 5 for this one. In game/src/volley.gd each Round must keep its own mark: today every bolt in the air gets the same answer again in every tick.

### Double-barrel: ON THE TAB

**It has a third shot: that one is critical and costs her life.**

Both checks were right about the first version: with many paid shots it breaks the game, and paying only to skip a reload of 0.4 seconds is worth nothing. So it is one shot for each load, and it is a big one: 160. It costs 15 life. 12 of that can be won back, but only with the sword.

*To build (small):* game/src/arms/double.gd, shoot(): the branch loaded == 0 fires once for each load. It needs a fresh press, holding the button never pays. hero.gd: a small pay() that lowers life, keeps the pale part of the bar and shows no hurt move. Not allowed at 15 life or less. No hit of this gun wins life back, otherwise two shots would pay for the third. The card shows a third shell in dark red.

## Powers

### Bleeding

**Whoever it hits goes on bleeding, and faster while he moves.**

*Look:* A thin dark red trail behind the cut, and a drop falls from the tip when she stands. He leaves a trail on the floor. Machines leave oil. Dark blood red, never the bright red that means danger.

*Numbers:* 35 percent of the hit again, paid within 3 seconds. 70 percent if he keeps moving. New hits add up. Two cuts of the katana (53) cost 18 more, or 37 if he follows her: then even a Wire Jack (85) falls after two cuts. Not on the twin blades, they bleed already. Not on the motor sword.

*To build (small):* game/src/mob.gd: an amount he still owes, next to bleed and bleed_left, paid out in _bleed() every 12 ticks. 'Moving' must compare with his place at the last drip: comparing with last.x always gives zero there. It pauses while somebody is held and nothing is lost. Told from _hit(), shot() and saw() in main.gd, and from open_up() in long.gd.

### Second Bite

**It hits critically whoever is already bleeding, burning or shocked.**

*Look:* A plain steel edge. When somebody near is hurt in that way, one thin gold line runs along it.

*Numbers:* 1.6 times, like every critical rule. An SMG shot does 14 instead of 9, a close double-barrel 160 instead of 100. Alone it does nothing, so it is only offered when she carries something that bleeds, burns or shocks. Plain twin blades already do. Never on the twin blades themselves. This is the 'Hunter' of our plan under a new name.

*To build (small):* One question in game/src/mob.gd: is he hurt already? Used by critical(m) in arm.gd, so it comes for free with the shared rule for criticals.

### Splinters

**Whoever it kills bursts, and the pieces hurt everybody near.**

*Look:* They burst as they do today, only wider. Pieces that hit somebody leave a short white line.

*Numbers:* 40 damage within 2.5 cells. Somebody killed by pieces does not burst again like this, so there is no endless row.

*To build (small):* Main.mob_died() does not know today which weapon did it: note the last weapon on the enemy. Then one strike around his middle, marked as pieces. gore.burst() already takes a strength.

### Heavy Hand

**Its heavy blows throw him twice as far, and whatever he hits hurts him.**

*Look:* Wind lines behind him while he flies. At the wall cracks, dust, and a big spot of what was in him.

*Numbers:* 30 damage at a wall, 30 after a fall of more than 3 cells, 30 for him and for another enemy he flies into. Once for each throw. The last cut of the katana throws an archer 6 cells instead of 3, a Riot Shell 3.5, a Press Walker less than 2. Never further than 8 cells. Only on weapons with a heavy blow: katana, giant sword, whip sword, laser with 4 or 5 lamps, double-barrel.

*To build (middle):* game/src/mob.gd: a mark 'thrown'. body.gd knows wall and landed (how far he fell). The push must be remembered from the tick before, because physics() clears it at a wall.

### Shock

**It jumps to the next enemy, and through blood to everybody who stands in it.**

*Look:* One pale crooked line with an ink edge, seen for four ticks. Through blood it runs low along the floor. Whoever gets it twitches.

*Numbers:* 35 percent of the hit. One more enemy within 4 cells, or up to four who stand in the same blood. At most two flashes a second; fast weapons save up. He counts as shocked for 3 seconds. A flash never makes another flash. Nothing extra against somebody who stands alone.

*To build (middle):* main.gd: look for the next one with level.sees(), then a quiet damage as in Mob._bleed(). The line is one new shape in fx.gd. Blood needs the list of spots on the floor: stains.gd only paints them, so nothing can ask where they are. Filled in gore.gd pool(), shortened by age and rain.

### Fire

**It burns him, and it lights the oil on the floor.**

*Look:* Small sparks along the edge. Flat flames with an ink line on his shoulders and knees, and a low row of them where the oil lies.

*Numbers:* 10 life a second for 3 seconds. A new hit starts the time again and does not add up. Burning oil: 20 a second for whoever stands in it, for 4 seconds. Never hurts her. It also burns in the rain. In a room with only people it is weak, and that is its price.

*To build (large):* The same list of spots, with oil in it. A burning state in mob.gd next to the bleeding. Drawn flames and two sounds are most of the work.

## Six builds

### 1. Mark and Shoot

Katana with Bleeding, with Red SMG with Second Bite.

Two quick cuts, one step back. He comes after you and bleeds faster with every step. You pull the trigger, and every bullet is gold because he bleeds. He falls before he reaches you, and you are already running at the next one.

### 2. Don't Look Back

Long katana LAST LOOK, with Red SMG LAST WORD.

Roll, one long dash through three of them. You are behind them, your back turned. Click. All three open at once. One still stands and runs after you, and you do not even turn your head: the gun fires over your shoulder until he drops.

### 3. On Credit

Giant sword STUBBORN, with Double-barrel ON THE TAB.

One shot, two shots, and a third that costs you life. The pale part of your life bar is open. Now you lift the giant sword while he strikes. It hurts, the blade turns gold, it comes down, and most of your life is back. Everybody who watches holds their breath.

### 4. No Floor

Twin blades SWALLOWS (they bleed by themselves), with Double-barrel with Shock.

Jump, a wheel of golden cuts, blood rains on the floor below. You point the gun straight down and fire. The shot lifts you higher, and under you the flash runs through the blood into everybody who stands in it. Then you have to land somewhere.

### 5. The Middle of the Room

Whip sword CORNERED, with Laser cannon HOMECOMING.

You walk into the middle on purpose. One in front, two behind: the chain turns gold and the ring hits them all. You roll out to one side, kneel, and let the beam go. It runs through the whole row, meets the wall, and comes back through all of them.

### 6. Grease Fire

Motor sword NEVER ENOUGH, with Double-barrel with Fire.

The first machine dies on the chain and its oil runs out. You do not let go: the hot blade eats into the second one. The others come running, right into the oil. You jump, fire down, and the shot carries you up while the whole floor burns.

## Later

- Giant sword FALLING BELL: the further she falls, the harder her blow from above. Roofs and towers become weapons.
- Laser cannon LONG BREATH: its lamps stay lit until she fires. The smallest change of all.
- Double-barrel TRAMPOLINE: a shot down onto a new head costs no shell. The shot must not push him away then.
- Long katana NOBODY'S SHADOW: after a roll at the last moment they lose sight of her for a second. Large work, every enemy needs a look.
- New gun: it drinks the blood and oil from the floor and shoots it back. Blood carries shock, oil burns.
- New sword: an umbrella with a blade in it. Open, she floats down in the rain. Shut, it stabs.
- Mutation at Nagi's: striking back wins back twice as much life.
- Mutation at Nagi's: blood burns too. It turns every known pair around.

## Order

THE FRAME. The nine weapons stay as they are today. A find is either plain, or it looks the same and has a name, a coloured trail and ONE sentence: its own rule, or a power. Never both. So she has two new sentences to remember at most, one on the sword and one on the gun. A find never hits weaker than the plain one. + and ++ only change the damage.

FIRST: the groundwork, then two pairs.
1. A weapon is more than its name. Today a second katana cannot be picked up: take_up() in hero.gd compares only names, _take() would throw away the drawings she needs, and road.gd puts her old weapon in the case by name only. It becomes name + gift + marks. The agreed gold upgrade that stays on its weapon needs the same change.
2. 'Critical' is asked for each enemy. A rule makes a hit 1.6 times as strong, with a gold star. The roll at the last moment stays at 2 times. Only the biggest one counts, they never multiply. A golden hit from a rule does not break shields. That stays with the roll at the last moment and with heavy blows.
3. On the test page: build 1 (Mark and Shoot: the bleeding katana the author asked for) and build 3 (On Credit). All small work.

SECOND: the other rules. Build 2, SWALLOWS, CORNERED, NEVER ENOUGH, QUICK ANSWER, then HOMECOMING. Build 5 is complete then. Also Splinters and Heavy Hand. One more good pair here: katana QUICK ANSWER with a Heavy Hand double-barrel.

THIRD: one list of where blood and oil lie on the floor. Then Shock (build 4), and Fire last (build 6), because it needs the most drawing. Each liquid has one job: blood carries shock, oil carries fire.

## Risks

- All numbers come from reading today's code. Nobody has played any of it. There are no bosses in the code yet, so nobody can say how these rules feel against one.
- Test first: On Credit against a Press Walker. Three shots do 360 in about half a second, and a whole round with reload takes about 1.1 seconds. That is roughly 320 a second for a price of 15 life each time, against about 220 for the plain gun. If big enemies melt, the third shot goes down to 130.
- LAST WORD could make running away too good in a room with only chasers. Try it in rooms with a shield, an archer or a drone. If it is still too easy, 4 cells instead of 5.
- LAST LOOK could be too easy, because turning around is one tap. If so, she has to stay turned away until the cuts open.
- NEVER ENOUGH and Splinters do little against one enemy alone. A boss needs helpers, or the gun must carry that fight.
- Second Bite with plain twin blades is always on, because they always bleed. If it is too strong, 1.4 times for this power only.
- Heavy Hand is the closest to weapons on the author's list. General idea, own numbers, but look at it once more. Also check that nobody is thrown to a place she cannot reach, or the room never counts as cleared.
- The colour: her blade is part of the drawings and cannot simply change colour. Easy are the trail, a small drop or spark at the tip, the picture in the corner and the name. A thin line along the blade should be tried on the katana first. The long katana and the twin blades use lines that only know plain or gold today.
- The sixteen new enemies must say when they lift their weapon and when a shield is up, or some rules will not work on them. How many of them are machines decides how good Fire is in each district.

## Open

- Shall the plain weapons stay, and each find carry only ONE extra sentence, its own rule or a power, never both? (I say yes.)
- Shock was planned to run through puddles and rain. In the game nearly every floor outside counts as wet, so it would work almost everywhere and feel like luck. May it run through blood instead? (I say yes.)
- When she carries one half of a good pair, may a case or stand offer a fitting other half a little more often? (I say yes, about one time in three.)
