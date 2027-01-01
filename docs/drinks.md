# Nagi's drinks

On each of the first three rides of a run Nagi holds out a tray with three glasses. The hero takes one of them or none, for nothing. What she has drunk changes one move of hers, and it stays that way until the run is over. It never makes her stronger, it makes one thing she does different.

```bash
godot --path game -- --rooms=train --serve=pinwheel,chaser,double
godot --path game -- --rooms=yard --drinks=pinwheel
```

## The rules

- **Three rides, three glasses.** On the first ride one of each mood: BOLD, COOL and STRANGE. On the second and the third any three she has not drunk. What has not been on a tray in this run comes first, and only when there is no more of that, one she has left comes back. From the fourth ride on Nagi only greets her.
- **One or none.** Nobody stops her, asks her or lets her wait. Two of the same there never are.
- **Until the run is over.** Trains and teleporters take nothing away. She falls, or begins again: all of it is gone.
- **Nine from the start, six later.** Those marked `later` in the list Nagi pours when Momo has been paid for them, three at a time ([sols.md](sols.md)). `--bar=all` puts all fifteen on the bar.
- **Two pairs never meet in one run:** Pinwheel and Upside Down, Barrel Roll and Swap Seats. If one of them has stood on a tray, the other one stays away.
- **Without a gun** none is served that needs one. If a mood has nothing for her then, the first tray has two of another one.
- **The dice of the run do not move.** The bar has its own, thrown from the number of the run and the ride: the same map with and without a bar is the same map.
- **Bags.** The first ride deals each mood out of a bag, and a bag is only filled again when it is empty. The bags outlive a restart, for as long as the game is open. So three runs show all nine, and with `--bar=all` five show all fifteen.

## How she is served

- **The tray is what she sees first.** Three full glasses in the colours of their moods, and they ride with the tray in every drawing Nagi has. If the hero has stood before her for four ticks (`People.SERVES`), Nagi holds the tray out, and leaves her greeting for it if she has to. It stays held out as long as the hero is there.
- **The key counts at once.** When she stands, the words come over the tray, after Nagi's name. The key does not wait for the words, and not for Nagi either. Pressed up to 14 ticks too early it still counts (`SOON`), but only if she holds no direction.
- **Three cards,** left, middle and right as the glasses stand on the tray: the glass, its name, its mood, and what it does in one sentence. Left and right mark one, and that glass rises and sways on the tray. The key takes it. The key that dodges leaves, so does the one that drinks from her flask, and so does walking on: a push of 20 ticks at the end of the row, or of 45 if that push has marked a card. A finger marks a card, and once more on the same card takes it. A click only marks.
- **Pressed twice by mistake nothing is taken.** For 22 ticks after the cards have opened neither the key nor a finger counts (`EARLY`). Strike, jump and shoot do nothing there.
- **It counts from the tick in which she takes it** (`Drinks.take`), and what one sees comes after that. The glass leaves the tray, flies into her free hand, and she drinks it. If she runs on in the same tick, she drinks it on her way: then the glass tips at her lips, with a small splash.
- **Then Nagi says one sentence,** long enough to be read (`TOLD`), and never together with other words over her head.
- **In the corner,** beside her flasks, stand small glasses: what she has drunk in this run. A glass nods when its drink has really done something. It always nods to the end, and no more often than once in a second and a half (`Bar.CALM`), however often its drink works. When she gets off the train the name of the new one stands beside it for four seconds, once.

One thing is not as it looks: there is no drawing in which she drinks from a glass. `art/ink/sips.py` takes her arm and her head out of the drawings in which she drinks from her flask, and `Sip` lays them on the one in which she stands. Everything below the belt stays as it is, so no weapon moves. The giant sword lies on her shoulder, and the hand that holds it there is the one she would need. With that sword the glass always tips at her lips.

## What a drink may do

- None makes a hit critical.
- A blow or a shot of hers ends every protection that comes from a drink.
- What keeps her in the air comes back on the floor and nowhere else. Extra Hops is the one exception, once for each enemy.
- None makes her safer than her roll does without it, and none gives more life back.
- None opens a way that is closed, and none lets her out of the level.

**What a blow gives back** is 12 % of its plain strength (without what Kuri has done to the weapon) or of the life it has really cost him, whichever is less, and no more than 15 for one blow, however many it goes through. That goes for a blow, a shot, a bite of the saw and a cut that opens later (`Hero.won`, `RALLY_HIT`, `RALLY_MOST`). Somebody who has 5 life left gives her 0.6, whatever hits him.

## The list

| | | | |
|---|---|---|---|
| `pinwheel` | Pinwheel | BOLD | Your second jump is also a cut, all around you. |
| `hops` | Extra Hops | BOLD | Every enemy you hit in the air gives you one more jump. |
| `express` | Express | BOLD | While a kill makes you fast, you run straight through people and cut them. |
| `nospill` | No Spill | BOLD, later | Roll in the middle of a swing, and the swing goes on after the roll. |
| `onme` | Drinks on Me | BOLD, later | Slam down, and everybody near slides to your feet. |
| `barrel` | Barrel Roll | COOL, gun | Every roll loads your gun. |
| `chaser` | Chaser | COOL, gun | Cut him, shoot him, and your next cut is the big one. |
| `rebound` | Rebound | COOL | Roll into a wall and you shoot back off it. |
| `hang` | Hang Time | COOL, gun, later | You do not fall while you shoot. |
| `corkscrew` | Corkscrew | COOL, gun, later | Your shots bend towards the last one you cut. |
| `double` | Double Vision | STRANGE | Your shadow repeats every cut a moment later. |
| `hisround` | His Round | STRANGE | Roll at the last moment, and his blow hits his friends. |
| `sake` | Hot Sake | STRANGE | After a hit, you run and cut faster until the pale part of your life is gone. |
| `swap` | Swap Seats | STRANGE, gun, later | Shoot out of a roll, and you change places with whoever you hit. |
| `upside` | Upside Down | STRANGE, later | Your jump protects you now, and your roll does not. |

BOLD is orange, COOL a light blue, STRANGE pink: `Drinks.COLOURS`, and nowhere else. In whatever a drink draws, the light of a blade comes first, and the colour of its mood is the second tone.

## Where it lives

| | |
|---|---|
| `game/src/drinks.gd` | The list with every word, the tray, the bags, what she has drunk, and the way from the game to each of them (`game.drinks`) |
| `game/src/drinks/drink.gd` | What the game tells a drink and what it asks it. All of it is empty |
| `game/src/drinks/ID.gd` | What one drink does, all of it. If there is no such file, she can drink it all the same, and nothing happens |
| `game/src/bar.gd` | Nagi's tray: when it is hers, the keys, the glass on its way, what Nagi says, and the corner of the picture |
| `game/src/menu.gd` | The three cards |
| `game/src/sip.gd`, `game/art/sip/` | She drinks out of the glass. The pictures come from `art/ink/sips.py` |
| `game/art/drinks/` | Every glass in three sizes: `ID.png` for the card, `ID_small.png` for the corner, `ID_tray.png` for the tray and her hand. `art/drinks/draw.py` draws them |
| `Arm.topped()`, `game/src/bend.gd` | What only the drinks for guns need: a new load is in it at once, and a way round a corner through free air |
| `hang_far`, `hang`, `hang_near` of `hero_smg` | She hangs on her own fire and points it down, 19, 39 and 59 degrees: `python3 art/weapons/hang.py`, then `arm.py hero_smg hang_far,hang,hang_near` and `pack.py` |
| `game/src/shadow.gdshader` | Her shadow of Double Vision: the same drawing printed in cream and pink, with its thin line, whatever she wears and carries |
| `game/tests/drinks.gd`, `game/tests/drinks/ID.gd` | The test, and what it asks about one drink |
| `game/tests/bar.gd` | The test of the tray |
| `game/tests/drinks/pairs.gd` | Two or three of them together, and random hands |

For whoever shows them: `serves()` is the tray of this ride, always the same three also when one has been taken, `taken` which one that was, `may_take(id)` whether she may, `take(id)` drinks it. `had` is what she has drunk, in order, `nod(id)` whether its drink has just done something (1, then less, then 0), `about(id)` its words and `colour(id)` its colour. A drink she has not drunk costs nothing: every call goes through an empty list.

## When a drink is called

In every tick: `before`, her own step, `tick`, then the enemies and everything that flies, then `world`.

| | |
|---|---|
| `before` | Her keys are read, she has not moved |
| `tick` | She has moved, and shows the drawing that will be seen |
| `world` | Everybody has moved. Also while she is carried, or dead. Here falls what waits for its time |
| `jumped(second)` | She has jumped. `second`: in the air |
| `lands` | She has a floor again and her second jump is back. Not when she is put somewhere |
| `will_roll`, `rolled` | Right before a roll, when the swing it breaks off still stands in `hero`, and right after it has begun |
| `rolling` | Every tick of it. `true`: the drink has ended the roll itself |
| `meets_wall` | In every tick a roll is up against a wall she cannot climb over. `true`: as before |
| `roll_over` | It has ended, however that was |
| `swings(name)` | A swing begins, or `"slam"`, or `"cut"`, the one straight through somebody |
| `blow(area, power, angle, big, crit, met)` | The tick it lands, also in thin air. Twin blades have two of them |
| `bites(area, power, met)` | One bite of the motor sword |
| `slammed(area, power, crit, met)` | She has come down with it |
| `shoots(gun)` | A shot leaves the gun. Nobody has been hit by it yet |
| `hit(m, power, by)` | A blow, a bite or a shot has gone through somebody. `by.is_gun`: a shot. `hero.grounded`: not in the air |
| `stopped(m)` | A blow or a shot has met somebody's guard, and nothing has gone through |
| `opened(m, power, by)` | A cut that has waited opens |
| `killed(m)` | Somebody has died, by whatever it was |
| `hurt(power, from)` | She has been hit, and her life is less already |
| `slipped(by, area, what, first)` | A blow has gone through her in the first fifteen ticks of a roll (`Hero.PERFECT`). `area`: where it lands, empty if it travels |
| `spared` | The same later in the roll: it does her nothing, and wins her nothing |
| `enters(room)` | Another room, on her own feet |
| `drunk` | She drinks it |
| `dropped` | She falls, comes out of a teleporter, takes a train or leaves it: forget whatever is not finished |
| `over` | The run is over. `dropped` has come just before |

And what it is asked. Each question gets what it would be without the drink and gives back what it is. All she has drunk are asked one after the other.

| | |
|---|---|
| `slips(ticks)` | For how many ticks has a move of hers been protecting her? `-1`: none does. Up to `Hero.PERFECT` it was the last moment |
| `hit_box(box)` | Where does a blow of theirs meet her? It may be larger than she is while nothing can hurt her |
| `dives(yes)` | In the air: does the cut straight through go down to him whose blow she has just slipped? |
| `passes(yes)` | Does she pass through people? |
| `keeps(yes)` | Does the swing her roll has broken off go on after it? Then the long katana stays bare meanwhile, and what it has cut stays shut |
| `breaks_off(yes)` | May a jump break off a swing, as a roll does? |
| `pace(share)` | How much faster does she run, from 0 to 1? |
| `waits(ticks, swing)` | When may the next blow come after this one? |
| `every(ticks)` | How long from shot to shot with the SMG, from bite to bite with the motor sword? |
| `opens(name, out_of_dodge)` | With which swing does a blow begin? The light of her sword (`fx.lit`) is the plain one again when this is asked |
| `floats(ticks)`, `lifts(speed)` | How long does the laser cannon hold her up, and how fast does the second shot of the double-barrel lift her? |
| `bends(gun, from, way, far)` | Which way does a shot go? `null`: straight. Else a `Bend` (`game/src/bend.gd`), a list of points round a corner: `Volley` flies along it and `Beam` is drawn along it. The laser cannon asks in every tick its beam is on |
| `weighs(power, who)` | How hard does a blow hit this one, if it does not hit all of them alike? |

What a drink does itself:

| | |
|---|---|
| `game.drinks.did(id)` | It has really done something: its glass nods |
| `game.drinks.guards(ticks)` | Nothing hits her for so long. Her next blow or shot ends it, and so does whatever drops the rest. No drink has to look after that |
| `lights()` | Until the end of this tick whatever her blade leaves in the air has the colour of the drink as its second tone. Called in `before` |
| `game.drinks.strike(...)` | A blow of its own. It is never critical, no drink is told of it, and it gives no life back unless the last word says so |
| `game.drinks.stands` | A blow that does not come from where she is: set it before `strike` and back to `Vector2.INF` after it. The wounds and the pieces lie as if she stood there |

## Chaser and Double Vision

**Chaser.** Which swing is the big one of a sword stands in the sword (`Arm.chaser`): `atk4`, with the giant sword and the twin blades `atk3`, with the long katana `atk1`. The big one is a cut like any other: another shot right after it, and the next one is big as well. It is only spent when it really comes: if Rebound makes the lunge out of that cut, it waits for the next one.

- **The beat.** 40 ticks from the cut to the shot, 40 from the last shot that hit to the next cut. Whoever keeps shooting him keeps it, and while a gun fills up or is loaded the time stands still. A thumb that is 20 ticks late every time still gets it.
- **In the air** only the twin blades have a big one (`Arm.chaser_high`). With every other sword it waits until she stands again.
- **The light.** As long as her next cut is the big one, a small star stands on the grip of her sword, on her back or in her hand. It flashes up large when the shot hits.
- **Giant sword:** the leap goes to the one she has shot, also over somebody else. He gets 160, everybody else there 105 (`weighs`). It is a pounce then (`POUNCE_*` in `arms/giant.gd`): never higher than one cell, and the blow lands 20 ticks after she strikes, not 35. On its way down the sword also meets who flies there, up to 3.8 cells over the floor, and the next shot comes out of the landing after 7 ticks, not 14. Without the shot her leap is as it always was.
- **Twin blades:** the wheel is four cuts, and each a little heavier than usual (`WHEEL`), and a shot waits for the fourth.
- **Long katana:** it clicks 8 ticks after that draw (`soon` in `arms/long.gd`), or at once if she shoots before that, and opens the cuts.

**Double Vision.** While she cuts, every tick of her is written down: drawing, place, sash, whip, and what `fx` has drawn of her blade. 28 ticks later that is played again, from 6 ticks before the blow until 9 after it, by one node that lies right under the signs on the floor (`game.marks`), so behind everybody and under everything red. The blow is `drinks.strike` with 40 % of what hers was and the same area. It does not matter what she does by then. The saw of the motor sword comes again every fifth bite, with the strength of all five. The marks of the long katana come again as marks, and her next click opens them with the others.

## The four of her legs

- **Pinwheel.** The blow lands 4 ticks after the second jump, 2.3 cells to each side, from 1.35 below her feet to 3.45 above them, over a shield as well. It is as strong as the first cut of that sword in the air. With a gun in her hands she takes the sword out for it. She rises while the ring opens: whoever it has gone over on the way has all of it.
- **Extra Hops.** The jump comes on top of her second one if she still has that, and her own goes first. Never more than one of them to spare. Nobody gives a jump twice within 45 ticks, and nobody gives one when she is more than one cell higher than the first time: with one fast enemy that keeps up with her she would climb without an end (measured 23 cells in ten seconds, now 7.1).
- **Rebound.** Once for each time in the air. She is safe for as long as the roll would have been (with Upside Down not at all), and a cut within 40 ticks is the lunge out of a roll. While the stick is still pushed at the wall from the roll it does not count, for 20 ticks. A kerb is no wall.
- **Upside Down.** Everything that is written about her roll holds for one press of jump: 24 ticks, the first 15 of them the last moment, then 22 until a jump protects her again. For as long as it is the last moment a blow also finds her where she has jumped from, so one that sweeps by under her feet counts. The pale trail is there exactly as long as she is safe. The cut straight through is often struck from high up then: whoever has the ring on him is cut, however far her way leads over his back (`cut_whom` in `hero.gd`), and a row opens in the order the blade goes through it.

**Express** is on for as long as a kill makes her fast at all, so for as long as one sees the pale pictures behind her: 2.1 seconds after one kill, 5 after two.

A swing can say two things for the sake of a drink that changes its time (`arms/*.gd`). `last`: up to this tick it does something that is no blow, a saw that bites or a sword that clicks, and nothing hurries her out of it sooner. `again`: broken off by a roll and taken up again it begins at this tick, not just before its next blow, because what comes before is half of the move.

## A new drink

1. A line in `Drinks.LIST`. If it changes no move by code of its own, that is all: whoever needs it asks `game.drinks.has("ID")`.
2. `game/src/drinks/ID.gd`:

```gdscript
extends Drink
## Pinwheel. Her second jump is also a cut, all around her.

func jumped(second: bool) -> void:
	if second:
		var n: int = game.drinks.strike(Rect2(hero.pos - Vector2(2, 3), Vector2(4, 4)), 12.0, 0.0, 0.1, {})
		if n > 0:
			game.drinks.did(id)
```

3. `game/tests/drinks/ID.gd`, with one function. Turn the drink off once and see the test fail:

```gdscript
extends RefCounted

func run(t: Node) -> void:
	for ids in ["", "pinwheel"]:
		t.fresh(14.0)
		t.with_drinks(ids)
		...
	t.truth("the second jump cuts whoever stands beside her", ...)
```

4. A new moment or a new question goes into `drink.gd`, `drinks.gd` and the `Probe` of the test, and the place that calls it is one line.

## Three that move the others

Drinks on Me, Swap Seats and His Round have to do with every enemy there is. What each of them does with whom:

| | Drinks on Me: how much of the way he comes | Swap Seats | His Round: where his blow falls |
|---|---|---|---|
| `tech`, `archer`, `wire`, `ronin`, `thug`, `duelist`, `ferryman`, `spare`, `after` | all of it | yes | in the place his blow was meant for. `thug`, `ronin`, `duelist` and `spare` come running along: around her. An arrow flies on, four times as hard |
| `widow` | all of it, on the floor only | on the floor only | as above |
| `riot`, `runner` | half | yes, also when the shield has stopped the shot | in front of him; `runner`: around her |
| `keeper`, `clerk` | half | never | the light of the one, the wall of the other |
| `press`, `porter` | a quarter | yes, `porter` not while his hands are in the floor | in front of him, and his wave around her |
| `marshal`, `rack` | a quarter, `rack` not while she is dug in | never | in front of them |
| `bailiff` | does not move | never | in front of him |
| `drone`, `orb`, `cantor` | do not move: they fly | yes | around her; `orb`: only where its beam is; `cantor`: his pictures hurt nobody |

- **Weight decides, not the name:** `heavy` under 1.4, 2.4 and 4.0 (`SHARES` in `onme.gd`). A new enemy needs no line there. One who is a fight of his own goes into `NEVER` in `swap.gd`.
- **Drinks on Me gives her the first cut.** Whoever has come sways for 24 ticks (`BREATH`) before he can do anything, so his next blow begins 42 ticks after hers at the soonest. With the 90 ticks until he can be fetched again nobody is held still by it. Whoever stands at her feet already, or is in the middle of a blow that nothing puts off, does not sway.
- **A new blow has to say where it lands.** `Walker._lands_on` tells the place to `slipped`, and His Round hits exactly there, one cell wider to each side. Without a place it falls around her. As soon as it has gone round, what he has drawn into the air (`fx.sweep`, his red copies, his red line) takes the colours of the drink: red is only what is meant for her.
- **Nobody is brought off his blow that cannot be:** who strikes under armour stays where he is when she slams.
- **Changing places looks at both places first:** room for the body, a floor, sight, walls of light, lifts, the room he guards. If one of them is wrong, it is a shot and nothing else: a line breaks off in front of him, a pink ring lies round his feet, and the glass does not nod. After a change she looks at his back, and a stick that is still held from the roll does not turn her away for 12 ticks.

## Try it

| | |
|---|---|
| `--drinks=pinwheel,hops` | she has drunk these from the start of every run |
| `--serve=pinwheel,chaser,double` | the first tray of every run is exactly this. `/` goes on with the next ride: `--serve=pinwheel,chaser,double/hops,rebound,sake` |
| `--bar=all` | also those that only come later |
| `--rooms=train` | the run begins in the train, and behind the red door comes the next one: four rides in a row |

```bash
godot --headless --path game --fixed-fps 60 res://tests/drinks.tscn
godot --headless --path game --fixed-fps 60 res://tests/drinks.tscn -- --part=pinwheel
```

`res://tests/bar.tscn -- --map=30 --seed=32 --rooms=train --only=none` is the tray: every key at the wrong moment, running past, running off with the glass, every weapon, how a glass in the corner nods, fingers, a run without a gun, four rides, and the end of a run in the middle of it.

```bash
godot --headless --path game --fixed-fps 60 res://tests/drinks.tscn -- --part=pairs --share=1/6
godot --headless --path game --fixed-fps 60 res://tests/drinks.tscn -- --part=pairs --pairs=double+chaser,hops+hang+onme
```

`pairs` only runs when it is asked for. It takes any two that can meet, puts her among enemies with one weapon after the other and presses keys at random. Then it looks for an error in a script, more life than she can have, life that comes back faster than the rule says, a place outside the level or in the ground, a move that never ends, time that stays slow, a number below zero, an enemy who sticks in a wall or hangs in the air, whether everything comes to rest when the keys are let go, and whether anything of hers goes on when she has fallen. `--share=1/6` is the first sixth of all pairs, one to three minutes. `--with=double` are all pairs with that one, `--threes=40` forty rounds with three, `--ticks=1500` longer rounds, `--kinds=all` every enemy there is, `--pairs=none` the same without a drink, `--seed=4` other dice.

`table` deals the trays of thousands of runs, with and without a gun, and looks at each. `mend` is what a blow gives back. `moments` and `questions` give her a drink that only writes down what it is told, and that answers what it is asked: is every call in its place, and does every answer count? `ride` goes from train to train and lets her fall. All the others are drinks.

## Easily done wrong

- **The dice.** What a drink does by chance has dice of its own. One throw of `game.rng` or `randf` more and the same run is another one.
- **Somebody it waits for can be gone.** `killed` comes in the middle of a blow, a door takes away whoever is far behind, and a body lies about for a while: `is_instance_valid(m) and m.alive()`.
- **Strike back in `world`, not in `slipped` or `hurt`.** Those come in the middle of his step, while the list of enemies is being gone through.
- **`hit` comes before `blow`** in the same tick, and `killed` before `hit`. The two ticks after `blow` can still bring somebody.
- **The first `slipped` slows time.** Count ticks in `tick` or `before`. They stand still when the world does.
- **`S.DODGE` is a roll, not a protection.** Whether she is protected says `hero.invulnerable()`.
- **`ID_tray.png` stands with its foot at 24, 60** and its glass is 54 dots high, `ID_small.png` at 48, 89, `ID.png` at 168, 312. `Bar` counts on it.
- **Whoever paints her standing or drinking anew runs `art/ink/sips.py`.** It stops with a message if the weapons do not stand alike any more, or if there is no skin where her hand was.
- **A new enemy** asks `hero.hit_box()` where a blow lands, not `hero.box()`, and `hero.slips() >= 0` where it wants to know whether she is getting through. Then a jump with Upside Down counts as a roll does. Whether he begins a blow at all goes by `hero.box()`.
- **What is drawn has to go.** A drink that has put a node into the picture takes it away in `over`.
