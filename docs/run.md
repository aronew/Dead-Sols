# One run (a plan)

**This is a proposal, and not all of it is agreed.** What is agreed, wanted or open stands in the [design document](gdd.md), and that one counts. What the game has already comes first; everything after that describes what one run looks like from the first station to the last boss, and what makes the next run worth starting. Open decisions are at the end. Every number is a first value to try, not a result.

## The run as it is in the game

```bash
godot --path game
```

| Leg | District | Its light | Its map |
|---|---|---|---|
| 1 | the city | rain and sun, the day goes by | one of the hundred in `game/district/maps.json`, another one every time |
| 2 | Old Town | dusk | `game/district/areas.json`: its two places and the platform behind them, in either order and each of them either way round: eight maps |
| 3 | River Village | night, mist | the same |
| 4 | Harbour of Light | blue night, rain | the same |
| 5 | White Towers | pale day | the same |
| 6 and on | the city again, and so on | where the day was when she left | another map. In the four areas the other place comes first, and both stand the other way round |

- **Between every two of them she rides**, and life and flasks are full again where she gets out. On the first three rides Nagi pours, on every ride Kuri works for gold and Momo for sols ([sols.md](sols.md)).
- **The city begins without the knee slide.** The first small room beside its road is the tram wash, and there she earns it. It stays hers for good, and a run that was left can be gone on with ([saving.md](saving.md)).
- **Every platform behind one of the four areas has two cases:** a sword and a gun, one of them for 200 gold. A third one, for 200 gold as well, stands in the newer one of its two places, beside the road.
- **An area has no teleporters.** They are there to spare her the way back from a dead end, and here nothing lies aside: both places are road from one door to the other, and all three cases stand beside it.
- **Everybody gets stronger with every place.** `WEIGHS` and `LIGHT` in `game/src/run.gd` say how many places a district counts for that lies behind her: eight for the city, two for each of the others, which have two places each. Measured with the test player of `areas.tscn`, eight to sixteen visits to each: a middling one loses about 165 life in Old Town, 130 in the village, 175 in the harbour and 140 in the towers, more than a whole bar, but she has two flasks, and whoever strikes back at once wins part of it back. It fell once in Old Town, three times in the harbour and nowhere else. A good one loses 15 to 40 and fell nowhere. From train to train it takes about 80 seconds in Old Town and 90 to 95 in each of the others, and there are about 250 to 280 gold in each.
- **The run ends when she dies.** The picture says in which district, how many places she has seen, and how many she saw in her best run.

| To change | Do this |
|---|---|
| Which areas come, and in which order | `ROUTE` in `game/src/run.gd` |
| The places of an area, and where the case with a weapon stands in one of them | `AREAS` and `FINDS` in `tools/plan/areas.js`, then `node tools/plan/areas.js` and `node tools/plan/way.js game/district/areas.json`. The first lays all maps anew, proves them and writes `game/district/areas.json`, the second writes the ways of the test player |
| The gate between two places of an area | `art/blender/AREA_gate.py`, see [look.md](look.md#another-area) |
| Begin somewhere else | `--route=harbour,village`; `--route=all --map=30` begins on this map of the city; `--earn=` gives her every move |
| Rooms one behind the other, as before there were districts | `--rooms=...` |

```bash
godot --headless --path game --fixed-fps 60 res://tests/journey.tscn
godot --headless --path game --fixed-fps 60 res://tests/areas.tscn -- --bot=play --in=oldtown
```

The second one sends the test player through all eight maps of an area, with everybody who waits there, each as strong as in a real run. `--bot=clumsy --passes=3` counts how often a middling player falls, how long the way takes and how much gold there is.

## The line

Three districts and a boss, two districts and a boss, one district and the last boss. A train ride lies between every two stops. A won run should take about 45 minutes (estimated from how long a test player needs, times two).

| | District | Light | Who is met most | What her movement is for |
|---|---|---|---|---|
| Act 1 | **The city**, with the station. Always the start | rain, as today | riot shell, hollow tech | up through broken buildings, ledge by ledge |
| | **Old town** or **highway market** | dusk / dark and wet | archer, wire jack / riot shell, press walker | long leaps from roof to roof / rolling through blows under a low deck |
| | **Harbour of light** or **neon city** | blue night / violet night | drone, riot shell, archer / wire jack, drone, tech | slamming down into ship holds / up house fronts with the second jump |
| | **Boss 1**, on the railway bridge out of the city | night, rain | | |
| Act 2 | **White towers** | pale day | press walker, drone | long glass bridges, faster with every kill |
| | **Bamboo forest** | green mist | archer, tech, wire jack | the last-moment roll |
| | **Boss 2**, under the waterfall | green mist | | |
| Act 3 | **Snow mountain** | pink sky | press walker, riot shell, archer | one long climb: leap, catch, pull up |
| | **Last boss**, on the summit | pink sky | | |

- Inside a district the light only drifts slowly. The big change comes with the train.
- With eight districts on six stops, two stops have a choice. The **river village** would be the ninth, and has no stop in this table yet. A tenth and eleventh idea would give the stops of acts 2 and 3 a second way too.
- "Who is met most" was written before the sixteen new enemies. Old town, harbour, white towers and the river village get [their own](gdd.md#enemies).
- How many places a visit has grows with the run: about 6, then 9, then 12. All of them are built by hand. The city has 14 with the station; harbour, white towers, old town and the river village have two each, the others none. So every new one starts small and grows. The three boss places come on top.

## How a district is laid out

By the rules of the roguevania generator, with its four types and three sizes. Decided; the test page of one district ([district.md](district.md)) is a small one, mixed.

| Type | What it is like | District |
|---|---|---|
| mixed | a bit of everything | the city |
| long halls | wide and flat, with floors above and below | harbour of light |
| towers | open walls, joined by towers one climbs inside | white towers |
| tight cells | small rooms, low doors, many ways through | old town |

| Size | Places | Where |
|---|---|---|
| small | about 6 | the three districts before boss 1 |
| medium | about 9 | the two before boss 2 |
| large | about 12 | the last one |

- One road winds up, down and back through the places and splits between them. What the generator joins with ladders is joined here with lifts, jumps and long drops.
- The generator says how places are joined. It does not make the places.
- Highway market, neon city, bamboo forest and snow mountain get their type when their first place is planned.

## A district

- It starts on a platform and ends on one, where the train waits. No guard and no lock at the end. Running past enemies stays allowed.
- **Nobody walks back.** A dead end, or anything that takes more than about ten seconds to walk back through, ends in a teleporter, and from every teleporter she chooses on the map which of the others she wants to go to ([district.md](district.md#the-teleporters)). This is decided, and the test page of one district has it.
- **In the corners:** a white bird leads to a secret place, and only to that ([secrets.md](secrets.md)).
- **A lamp:** one more lamp of life (+20) and 10% more damage, with every weapon. One on the way, one in a corner. 11 in a run.
- **A weapon** in a parcel locker, and two purses of gold.
- **A strong one:** one of the six enemies in a colour of its own, with twice the life, always off the way. (In a district with its own enemies, their elite could take this place.) It carries a blueprint, or a weapon once there are no blueprints left.
- The first find of every run is a gun, on the way.

## The train

The room between two districts. She gets in at the back and walks through; life and flasks are full again where she gets out. Whoever wants nothing is through in twenty seconds.

| Who | Takes | Gives | Lasts |
|---|---|---|---|
| **Collector** | sols, in parts. What is in the jar stays there | weapons, skills, mutations and outfits whose blueprint she brought; more flasks, a backpack, recycling, gold that outlives her | for good |
| **Shop** | gold | the weapon in her hand one step better; two others to buy | this run |
| **Mutations** | nothing | one of three, on the first three rides. She wears three. Changing one later costs gold | this run |
| **Blacksmith**, only after a boss | sols | + (after boss 1), ++ (after boss 2) and S (after the last boss) turn up more often | for good |
| **The last door** | | two pictures where there is a choice, then the next district | |

If she dies, she is back at the station. Gold, finds and unspent sols are gone. What was paid for stays.

## Sols and gold

What is in the game now stands in [gold.md](gold.md) and [sols.md](sols.md). This is the older plan with more in it, and nothing here is agreed.

| Sols | |
|---|---|
| come from | 1 for every 4 enemies, 5 from a strong one, 10 / 15 / 25 from the bosses. A won run brings about 110 |
| third and fourth flask | 10, 40 |
| recycling, backpack | 20, 30 |
| keep 100 / 200 gold after death | 20, 40 |
| weapons | long katana 15, laser cannon 25, whip sword 25, motor sword 35. The other five can be found from the start |
| mutations, skills, outfits | 10 to 50 |
| the big forge | + 4 × 30, ++ 3 × 100, S 400 |

| Gold | |
|---|---|
| comes from | drone 5, archer 8, wire jack 8, tech 12, riot shell 15, press walker 30, purses 50, bosses 150. About 360 in a district |
| the weapon in her hand | to + 150, to ++ 300 |
| another weapon | 200, with + 300, with ++ 450 |
| changing a mutation | 100 |

- Blueprints never depend on luck. If she dies before the train, the blueprint waits in the same spot in the next run.
- **What a mark does:** + hits 20% harder and changes the last blow, ++ 40% and a second trait, S 70% and a move of its own. No other number stands on a weapon.
- **A favourite stays good.** Raised twice, her first katana needs about four strikes for a riot shell in every district. Never raised, it needs four at first and six at the end.

## How it gets harder

Enemies get stronger only when she steps off the train, never inside a district.

| District | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| their life | ×1.0 | ×1.4 | ×1.6 | ×2.0 | ×2.2 | ×2.5 |
| their blows | ×1.0 | ×1.3 | ×1.7 | ×2.0 | ×2.5 | ×3.0 |
| her life, with the lamps most people find | 120 | 140 | 180 | 200 | 240 | 280 |

Today's values, which these build on: a katana strike does 25 to 50, an enemy's blow 9 to 18, the press walker's 24.

## The bosses

| | Boss 1 | Boss 2 | Last boss |
|---|---|---|---|
| What it asks | watch, roll through, hit back | keep moving, use the room | everything |
| Height (she is 2.2 cells) | 4 to 5 | 5 to 6.5, or up to 8 wide | 3 to 4 |
| Attacks | 3, one more from half life | 3, two more from half life | 6, in three parts |
| Warning before a blow | 0.6 s | 0.45 s | 0.4 s |
| Life | 3,000 | 6,000 | 8,000 |
| Should last about | 90 s | 2 min | 2½ min |

The floor is flat and 24 to 30 cells wide, so nearly everything stays in the picture. No planks and no other enemies. Doors close only here.

**What a picture of a boss needs:** from the side, facing right, standing, the whole body. Nothing behind it but plain grey. A big weapon that is not in front of the body. Thin dark lines, flat colours, hard shadows. Few loose parts: long coats, chains and loose hair flicker, because every drawing is made again. Nothing written on it, because the drawing is mirrored when it turns.

## Still open

1. **How she grows during a run:** one kind of lamp for every weapon, or three colours to choose between.
2. **Skills besides sword and gun:** one, two, or none.
3. The order of the districts.
4. Who the people on the train are, and what they look like.
5. Mutations: which ones, and how she gets them.
6. Lamps, blueprints, purses, and gold that outlives her: whether we want them at all.

## Not known until somebody plays it

- How many sols and how much gold people really bring to the train.
- Whether six places feel like a district.
- How many tries the first boss takes.
- Whether people want to stop in the middle. Then a run has to be kept on every train.

## In which order, once we build

1. The train with the Collector and the shop, gold and sols, lamps, one strong enemy in each district, and an end to the run, all with places that are finished.
2. The first boss, and the Blacksmith after it.
3. Act 2, then act 3.
4. The choice between two districts.
