# Sols

Enemies lose sols when they fall. Momo takes them on the train, feeds them to her engine and builds things for them that stay, also when she falls. Gold is for this run ([gold.md](gold.md)), sols are for all that come after it. What she has not spent when she falls is gone.

There are sols only where there is gold: on a road, in a district with a map ([district.md](district.md)). And there is a shop only in the run as it is meant (the game without any options), or with `--shop=`. Everywhere else she owns what there is, as if there were no shop, and has two flasks.

```bash
godot --path game -- --map=30 --rooms=train --shop= --sols=80
```

## The rules

- **Who has any.** 1 to 3, by kind: `Sols.WORTH`. Small ones 1, middle ones 2, the strong ones and the four elites 3. As with gold only those whom the map has placed: whoever is called or let down has none. **Behind the first train it is twice as many** (`Sols.FURTHER`): they are stronger there, and she has more to lose.
- **They come by themselves.** Gold bursts, hops and lies about. Sols rise out of him, hang over his head for a breath and then fly to her, through walls and doors, from however far away. They are hers from the moment they leave him: a door, a lift, a teleporter or a train loses none.
- **Their number** stands beside that of the gold as soon as she has had the first one.
- **She falls, or begins again:** they rise out of her, all at once, and go out one after the other. The train takes her on with them.
- **Momo** stands at her engine. Whoever stops in front of her and uses the key sees up to five jars: a small thing, two middle ones, a large one, and one dark shape. The key once more pours into the marked one what it still needs, or all she has. **Paid is paid, also in parts.** What is begun always stands there. When a jar is full its thing is hers in that very tick, and the next thing takes its place.
- **Her keys** do what they do at Kuri's: only the one that uses things opens and pays, it hears only somebody who stands and holds no direction, and pressed twice by mistake it pays nothing. Strike, jump and shoot do nothing, a roll or a step away goes on. A finger pays on the marked jar, a click never does. Nobody waits: she may go on in the tick in which she has paid.
- **A dark shape** is a thing whose plan Momo does not have yet. Marked it says who has it.
- **Plans.** That of the long katana lies in the open on the road of the first district. The other three are carried by the Rackmother, the Signal Marshal and the Continuity Clerk, as a roll of paper in the belt, and they fall out of them every time, as long as she has not brought it. She only carries a plan (a small roll beside her numbers). It is with Momo as soon as she comes within seven cells of her, also when she only runs past. If she falls before that, it is where it was.
- **A weapon that is built** can lie in the cases from the next district on. New drinks stand on Nagi's tray from the next train on.
- **The gold that outlives her** is what she had when she fell, at most 200 or 500. The rest bursts out of her. The key that begins again does the same.
- **The rack in the station.** Once the first sword is paid for, a rack stands behind the place where she begins, with all she owns and does not have with her. She stops before it, the key opens a card, and the key once more gives her the next one, in its place lies what she had. It costs nothing, and the next run begins with it too. With the first gun there is a second card. As soon as she has left the station it is over for this run.

## Where it lives

| | |
|---|---|
| `game/src/shop.gd` | `LIST`: every thing, its price, its words, what it needs before it. Nothing else knows a price. `row` says which jars stand there. Whoever wants to know what she owns asks here: `flasks`, `saves`, `weapons`, `pours`, `picks`, `begins` |
| `game/src/progress.gd` | `paid` and `plans`: what stays for good. `next`: the first weapons she has chosen, and the gold that outlives her. `Shop.pays`, `brings`, `chooses` and `rests` write them and call `changed()`. With `--shop=` they write into `Shop.tried` and the like instead, and nothing is kept ([saving.md](saving.md)) |
| `game/src/sols.gd` | Who has how many, how they rise, hang and come, what she has, the plans on the road, in a belt and with her. `keeps()` and `takes()`: what belongs to a run that is left and gone on with |
| `game/src/boiler.gd` | Momo's trade: whom she hears, the jars open and shut, paying, and what she does with it (`leads`): she catches it, looks at it, throws it into the fire, and the small sun of the engine swells a little |
| `game/src/jars.gd` | How the jars look, and the picture of what she has got |
| `game/src/pegs.gd` | The rack in the station. Its cards are those of Kuri (`Choice.paints`) |
| `game/src/purse.gd` | The number, the same as for gold, with another picture |
| `art/sols.py` | Draws all of it: `game/art/sols/`. `python3 art/sols.py try OUT.png` lays it on light and dark grounds |
| `tools/make_sounds.py` | `sol`, `sols`, `sols_gone`, `paper`, `pour`, `jar_full`, `blaze` |

**A new thing:** a line in `Shop.LIST` (its size says which place it can have), one place in the game that asks `Shop.has("its name")`, and a picture in `game/art/sols/` if there is none of it. `tests/shop.gd` tries every thing in the list by itself, only the sum of the prices stands there as a number.

**A sol looks like** a tiny eclipsed sun: a black disc, a thin rim of white light, a little warm, and a soft halo. It keeps most of its own light at every hour, and an ink line lies outside of the rim, so that it stands before a pale sky as well. Never two at the same height: side by side they are a pair of eyes.

## Numbers

| | Sols on the whole map | What the test player brings to the train |
|---|---|---|
| City | 86 to 114, 98 on average (all maps) | 84 to 91 |
| Old Town | 56 to 66 | 54 to 66 |
| River Village | 68 to 82 | 50 to 78 |
| Harbour of Light | 54 to 62 | 50 to 62 |
| White Towers | 60 to 72 | 52 to 72 |

The four areas behind the first train have two places each, and every enemy there has twice as many. Once round through all five is some 355 on the maps and some 330 in her hand. Everything together costs 1570: whoever always comes as far as the first train has it after 18 runs, whoever gets round once every time after 5. The first run pays for the third flask and half of what comes next.

A hundred sols in the air take a tick 0.09 ms on average and 0.21 ms at most.

## Trying it

| Option | |
|---|---|
| `--sols=80` | she begins with so many |
| `--shop=` | the shop, and nothing is bought. Nothing that happens is kept |
| `--shop=flask,long` | these are hers |
| `--shop=whip:40,plan:motor` | 40 are paid for the whip sword, and of the motor sword she has only brought the plan |
| `--route=all --map=30 --shop=first_sword,first_gun` | the station with the rack, and the whole run behind it |

```bash
godot --headless --path game --fixed-fps 60 res://tests/sols.tscn -- --map=30 --seed=32
godot --headless --path game --fixed-fps 60 res://tests/sols.tscn -- --rooms=yard,canal      # without a road there are none
godot --headless --path game --fixed-fps 60 res://tests/shop.tscn -- --map=30 --seed=32 --rooms=train --only=none --shop=
godot --headless --path game --fixed-fps 60 res://tests/shop.tscn -- --route=all --map=30 --seed=32 --only=none --shop= --part=lies,borne,runs,whole,rack
```

The first counts by kind, through doors, lifts, teleporters and trains, and when she falls. The third tries every thing at every state of its jar, every key at every moment, a finger, a mouse, the keyboard and a pad. The last one plays the run as it is meant: the plans, two trains one after the other, what is bought in the next run, and the rack. `--part=` takes only some of it.
