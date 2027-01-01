# Gold

Enemies lose gold when they fall. It buys one weapon of two out of a case, and on the train Kuri makes the sword and the gun she carries stronger for it. When she falls, all of it is gone, until Momo has built something against that ([sols.md](sols.md)).

There is gold only where there is a road: in a district with a map ([docs/district.md](district.md)). A run without one (`--rooms=yard`, `--stops=`) has no gold, no number and no prices, and Kuri only greets her there. That is why all of it hangs on `Road` (`game.road.gold`, `game.road.forge`), and nothing else has to ask whether there is any. So to try his trade right away: `--map=30 --rooms=train --gold=350`. `--rooms=train` without a map has the gold and the cards too, but it is only good for looking: behind the red door comes the same train again.

```bash
godot --path game -- --map=30 --seed=32
```

## The rules

- **Who has any.** 5 to 30, by kind: `Gold.WORTH`. Only enemies the map has placed carry it. Whoever is made in any other way (called by a clerk, let down by a rack) has none, so nobody can be milked.
- **Nothing is lost, and nothing calls her back.** What has once heard her comes to her, however fast she runs. What lies within twelve cells when she leaves a room, or when a teleporter or the train carries her off, comes along. What lies further away waits.
- **A weapon in a case costs 200.** Where two stand side by side she gets one, and the other case shuts for good: the words say "only one of the two" before she pays, also when she has too little. What is hidden costs nothing: behind a wall with the white bird, or behind a low hole. With too little gold nothing happens, but the words shake and there is a dull knock.
- **What can lie in a case** is only what she owns: `Shop.weapons`. In the run as it is meant that is the giant sword, the twin blades, the double-barrel and what she begins with, until Momo has built more.
- **What she leaves in a case stays hers.** She may take it back and change her mind as often as she likes, for nothing.
- **Kuri** has his forge in the middle of the train between two districts ([docs/district.md](district.md)). `+` costs 300 and hits 20 % harder, `++` costs 600 more and hits 40 % harder than the plain one. Sword and gun each for itself. She stands at his anvil, or up to two cells past him, and uses the key: she walks the last steps by herself, and two cards open: her sword, and her gun, as they would be. The marked one lies in his hands meanwhile. The key once more, and he does it. Who can pay for neither reads the price there and not what the key is for, and on the marked card how much she still needs. After he has worked for her the words stay away until she leaves him and comes back.
- **Only that one key pays.** Strike, jump, shoot and roll cost nothing there, a finger pays only on the marked card, and a click never does. The key pressed twice by mistake opens the cards and buys nothing: it only pays when the cards have been open for a third of a second, and never while a direction is held that was held before they opened. That time begins with the cards and not with every press, so whoever presses it again and again has bought it as soon as it is over: one step, not two. What is `++` already cannot be marked, and when both are he only greets her.
- **It belongs to that very thing, not to its name.** Left in a case the weapon keeps its mark (`KATANA ++`), and taken back it still has it. Another katana, found elsewhere, is a plain one.
- **Every way in which a weapon does damage gets harder,** also its criticals, what it does to walls of light and to somebody's balance. What a blow gives back to her stays as it was, and is never more than a share of the life it has really cost him ([drinks.md](drinks.md)), or a stronger sword would also heal her better.
- **She never waits at his forge.** Whoever runs past is asked nothing, whatever key is pressed on the way: he only listens to somebody who stands and holds no direction. If she walks on, the cards lean with her and let her go, and what he has of hers comes back. The key is heard at once, also while the weapon is still on its way to him, and what is paid for stays paid for. Once she has paid she holds the other weapon, may walk on, and it flies after her. If she reaches for it, it is hers at once.
- **She pays, and sees it go.** Her gold flies into the case or to his knees, and only when the last of it is in does her old weapon rise out of the case.
- **She falls, or begins again:** all of it bursts out of her, and the number runs down to nothing while the picture closes, however much it was. Of what she had, up to 200 or 500 is in her hand again when the next run begins, once that is paid for at Momo's (`Shop.saves`). **The train** takes her on with her gold and with both weapons as they are.

## Where it lives

| | |
|---|---|
| `game/src/gold.gd` | Who has how much, how it bursts, hops, lies, comes to her, and what one hears. `burst`, `comes_along`, `settle`, `spill`, and `pay_out`, for the case and for Kuri alike |
| `game/src/purse.gd` | What she has, the number beside her cards on its small dark plate, how a price is written. `pays` says whether it was enough |
| `game/src/road/road.gd` | `PRICE`, and which cases have one: those of the side ways get it in `begin`. What a room hides is put there later, and so it is free |
| `game/src/road/cases.gd` | `take` and `_pays`. `Find.price`, `Find.plus`, `Find.other` (the case beside it). `clears` moves the picture on a phone, so that no case with a price lies under the buttons |
| `game/src/forge.gd` | Kuri's trade: `PRICE` of the two steps (nowhere else), who has which weapon, the hammer, the way back into her hand. `hears` says whether the key asks him, `reads` is what her keys do while the cards are open |
| `game/src/choice.gd` | The two cards over his anvil, and what stands on them |
| `game/src/people.gd` | He himself, as well as Nagi and Momo ([train.md](train.md)), and where in his hands or on his anvil a thing lies (`lies`) |
| `game/src/arms/arm.gd` | `plus` on the weapon itself, `HARDER`, and `harder(power, by)`: the one place that says how hard a blow really is |
| `game/src/edge.gd` | How a weapon looks that has been worked on, in her hand, on her back, in a case, in a swing. There are three looks, and `Edge.WEARS` says which weapon has which (below). In the pictures of black and white that stand for a moment on a great blow the light keeps a pale half and one in the shade (`stark.gdshaderinc`), and is never red |
| `game/src/lightline.gd` | The thread of light at the end of a quick weapon. It stays before her or behind her, never across her, and a train or a lift takes it along |
| `game/src/hud.gd` | The words over a case: `offer`, `cost`, `tag`, and who somebody on the train is |
| `game/src/main.gd` | `_next_due` gives them their gold, `mob_died` lets it burst, `hero_died` and the restart key spill it, `_enter` takes along what is near |
| `game/src/bot.gd` | The test player buys the first weapon it can pay in every district and spends the rest at Kuri's, first on its sword (`_upgrades`) |

**The light of a weapon that has been worked on** goes by how it fights. `+` is a thin line, `++` is all of it.

| | | |
|---|---|---|
| `LONG`, violet | clean cuts: katana, long katana, laser cannon | The light grows out past the blade |
| `NIGHT`, dark blue | heavy hits: giant sword, motor sword, double-barrel | The steel itself turns dark, with the bright wave of a tempered blade |
| `TAIL`, lime | fast hands: twin blades, whip sword, red SMG | Only the end is lit, and it draws a thread behind it |

A new weapon gets its look with one line in `Edge.WEARS`: clean, heavy or quick. All the rest follows from that: her hand, her back, the cards, the case, the anvil, the swing and the flash of a shot. The test `looks` holds a list of its own and says so if they differ.

**A new weapon** has to ask `Arm.harder(power, self)` wherever it strikes somebody without `Main.strike`, `pierce`, `shot`, `blast`, `saw` or `cut_later`, and it hands its plain strength to `hero.won`. Then `python3 art/weapons/edge/bake.py` finds out how it lies in its drawings. After every set it lists the drawings in which the light would fall on her own clothes: that list has to be empty. If its picture shows it in its sheath, it also needs a bare picture for the anvil (`BARE` in `art/weapons/loose.py` and in `forge.gd`).

**A new enemy** needs a line in `Gold.WORTH`. The test says so if it is missing.

## The numbers

A full map has 55 to 68 enemies and 755 to 1030 gold in the first district, and up to 1165 in the third (the thirteen maps of the page, twelve throws of the dice each). Not all of it is picked up on the way: the test player felled 53 on map 30 and had 730. That is one weapon and one or two steps at Kuri's on every train, never everything. The short map has only 366, so the page does not begin there. `--first=30` begins with map 30, because the first case comes early there: the test player reaches it with about 300 gold.

Up to 40 small plates and the rest in bundles of five fall out of one enemy, never more than 160 lie about at once, and with 192 of them a tick of the world takes less than half a millisecond.

## Try it

| | |
|---|---|
| `--gold=900` | she begins with so much |
| `--plus=1`, `--plus=2` | both weapons have been worked on already |
| `--look=0`, `1`, `2` | all weapons have the same look: violet, dark blue or lime. Without it each has its own |
| `--fight=marshal:4` | one who has his gold on him stands four cells away |
| `--map=30 --bot=play` | the test player goes through a whole district and shops, also on the train |
| `--rooms=train --at=44.3,13 --gold=900` | with `--map=30`: she stands in front of Kuri |
| `--bot=seek` | the same, but it buys whatever it can pay |

```bash
godot --headless --path game --fixed-fps 60 res://tests/gold.tscn -- --map=30 --seed=32
godot --headless --path game --fixed-fps 60 res://tests/forge.tscn -- --map=30 --seed=32 --rooms=train --only=none
godot --headless --path game --fixed-fps 60 res://tests/harder.tscn
godot --headless --path game --fixed-fps 60 res://tests/looks.tscn -- --map=30 --seed=32
godot --headless --path game --fixed-fps 60 res://tests/gold_walk.tscn -- --map=30 --seed=32 --bot=play
```

The first asks everything about the gold and the cases, over every floor of the map. With `--rooms=yard,canal` in place of the map it looks that there is none of it. The second is Kuri's trade: every price, every key, every tick in which she can change her mind, reach for it or walk off, and every way to leave the train. The third lets every weapon do everything it can, plain, with `+` and with `++`, and compares. The fourth looks at the light of every weapon wherever it is seen: with every other weapon beside it, in a swing, in a case, in Kuri's hands and on his anvil, after she has fallen, in the next district. The fifth sends the test player through a district and onto the train, and counts at every door: what the fallen had is hers, was paid, or lies there.

```bash
godot --headless --path game --fixed-fps 60 res://tests/purse.tscn -- --map=30 --seed=32
```

This one keeps the books: every blow of all nine weapons tick by tick, what she has after every step of a whole run, one key at one moment, and with `--part=rare,seen` what hardly ever happens and what she sees while it does (no gold under a rising lift, no swing left in the air after a blow, no mark shining through the open map). All of it takes about four minutes. `--part=blows,shots` asks only these.

## Easily done wrong

- **While the cards are open her keys are not hers.** `Road.hands` hands them to `Forge.reads`, and what that returns is which way she walks. A new key has to be told what it does there.
- **Nothing takes her where she does not want to go.** On her way to the anvil a direction that points away from it stops her after nine ticks (`Forge.TAPS`), and then the cards let her go. A shorter push only chooses.
- **Only one of her weapons can be with him.** `Hero.lends` knows one. The other card marked means: he gives the one back, and then she hands him the other (`_hands_over`).
- **`Arm.plus` goes up in the tick in which she pays,** or she could lose it on her way out. What the pictures still show as it was asks `Forge.owes`.
- **Whatever she pays with is no gold any more.** A piece with `to` set is worth nothing and nobody picks it up. Count `Purse.has`, not the pieces.
- **A lift is faster than gold that is going up.** `_under` catches a piece also while it rises, and `_comes` does so while it sets off. On a lift it hops as fast as it met the lift, not the world.
- **`Find.up` below nothing means "not yet".** It counts up to 0 while her gold flies, and the glint at the edge of the case comes with 0.
- **Violet has more blue than red, and red than green.** `stark.gdshaderinc` tells it from her red by that, and knows the lime by its green. A fourth look with another colour has to be looked at there as well.
- **The light of her sprite goes with the drawings.** `InkSprite.swap` takes both at once, and `Hero._lights` sets it whenever she is animated, also while a train carries her. Set apart, a sword wears the light of the gun it takes the place of.
- **The marks on her cards lie over the whole picture of words** (`marks`, `signs` in `hud.gd`). What covers the cards has to fade them itself: `_under_map`.
- **A drawing that is not there yet** must be asked for before it is shown: `Hero._hands_free`, `Forge._can`, and `warm_up` in `road.gd`, which draws one of each once behind the closed picture. One of each means every place it is used in: she herself, what hangs on her back and the card in the corner each cost a picture of their own, although all three draw with the same shader.
- **`--first=` has to be one of `--map=`.** Else there is an error in the log, and it begins with any of them.

## Make it again

| To change | Do this |
|---|---|
| The plates of gold and the sign beside the number | `python3 art/gold.py` |
| The light on the weapons | `python3 art/weapons/edge/bake.py`, once more whenever a weapon or a drawing of her has changed |
| Kuri's moves | `python3 art/blender/clips_kuri.py` and what it says there. `lay` and `lay1` in his drawings say where a thing lies in his hands |
| A sound | `python3 tools/make_sounds.py gold`, and `tink`, `short`, `anvil`, `ting`, `tap`, `hearth` |

The page to try it on: `GAME=gold web/build.sh`, its words are in `web/gold.json`. What stands there in `more` is left out in a window as low as a phone lying down, so that nobody has to scroll. The picture on it, `web/gold.jpg`, is out of the running game: the highest roof of the Rooftops on map 30 at half past three at night (`--at=148.5,51 --hour=3.5 --bare --near=1.2 --plus=2 --gun=double`, 3200x1800, cut to 2400x1350 at 0,75). The enemies were put there for it: a Hollow Tech and a Press Walker with 1 health fall to the first shot, and some 36 ticks later the first blow of the katana goes through their gold while it is in the air. The Press Walker that still stands has 900 health. All of it stands on the lower edge, so the page shows it from there in every window.
