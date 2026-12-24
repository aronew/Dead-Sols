# The market, in plain blocks

A test level that stands beside the game. It answers one question before any art is made: **is it fun to move through tall rooms?** The game itself, its rooms and its page know nothing of it. Everybody in it, every blow and all nine weapons are the game's own.

```bash
godot --path game res://district.tscn
```

## What is in it

A train brings her in, another one takes her on. Between them stand four of six tall rooms, in a new order every time, some of them the other way round. The first market after the game has opened is one with a lift on the way and a good mix of streets, houses and cellars.

- **Every room has three heights:** the roofs in the rain, the street with houses she runs through, and what lies below: cellars, a canal, the pool of a bath house. She changes between them on stairs, ledges, lifts and long drops. There are no ladders.
- **Every room has six doors,** one at each height on the left and on the right, always in the same rows. That is why any room fits next to any other. Which of them are open is part of the plan.
- **She has to turn back** at least once, and go on at another height.
- **Shutters are shortcuts.** One opens by itself when she comes from the right side, and then stays open. It always leads back to where she has been before. The arrows on it point the way it opens.
- **A lift** comes when she is near, waits until she stands on it, and leaves. If she jumps onto it while it is still coming, it turns round with her at once.
- **Stairs that part:** she takes the ones that lead up. While down is held she takes the ones that lead down, or goes past those that lead up. Down and jump drops her through boards, through stairs of boards and through a lift, even while it moves.
- **Chests** stand off the way. A blow or a shot opens one. It holds gold, which buys nothing yet, and gives one flask back.
- **Falling never hurts.**
- At the end a card shows her way as a red line, how long it took, how many chests she found and how many enemies fell.

| Room | What one remembers |
|---|---|
| Stalls | A sunken lane full of awnings, and over it a highway that has broken in two |
| Lift house | A warehouse with open lift shafts. In one version a single lift goes all the way from the canal to the roofs |
| Flats | One stairwell that zigzags from the cellar to the attic |
| Court | A deep well. From the tip of the hoist it is 42 rows down, into the canal |
| Baths | A high hall with pools, where the rain comes in through a broken skylight |
| Scaffold | A building site. The load of the crane has gone straight down through everything |

## Draw a room

A room is a small script in `tools/district/market`, for example `stalls.js`. It draws with the strokes of `tools/district/kit.js`: a floor, a flight of stairs, a house with doors, a lift, a chest, a place for somebody to stand. Every stroke is explained there. Each room has several versions: which ways up and down inside it are open this time.

1. **Check it.** This sends her through every version, both ways round, with exactly the physics of the game, and says what is wrong: a door she cannot reach, a place she cannot leave, a chest nobody can get to.

   ```bash
   node tools/district/check.js stalls --png=/tmp/stalls
   ```

   The pictures show her quickest ways from door to door.

2. **Draw new plans.** This puts rooms together at random and keeps the plans that are an adventure. It writes `game/districts/market.json`, the only file the game reads.

   ```bash
   node tools/district/plan.js 2000
   ```

   If only the picture of a room has changed, or who stands in it, the plans can stay as they are:

   ```bash
   node tools/district/plan.js --rooms
   ```

3. **Prove them.** This walks through whole markets, from every place she can get to. It leaves out a plan if a single missed jump costs her more than so many seconds of running. It also notes which ones have a lift on the quickest way and how long she is below at a time.

   ```bash
   node tools/district/prove.js --sieve=24
   ```

## Test it

A test player runs through whole markets in the real game. It needs to know the way, which `prove.js` writes down for it:

```bash
node tools/district/prove.js 0-7 /tmp/ways
```

```bash
godot --headless --path game --fixed-fps 60 res://tests/market.tscn -- --bot=play --foes --ways=/tmp/ways --plans=0,1,2,3
```

Without `--foes` nobody stands in its way. It fails if she does not reach the train, if she leaves the picture, or if she sinks into the ground.

Another one presses everything at random, from hundreds of places. It looks whether she ever gets into the ground, gets stuck or falls out of the world, and prints the last ticks before it. With `--foes` everybody throws her about as well:

```bash
godot --headless --path game --fixed-fps 60 res://tests/wild.tscn -- --plans=0,5,9 --seed=1 --scenes=60
```

A third one does everything one can do with a lift, with every lift there is: waits for it in the shaft, drops through it, jumps in while it comes, hops about on it, dies on it. It takes a few minutes. `--rooms` picks some of them; `~` is a room the other way round:

```bash
godot --headless --path game --fixed-fps 60 res://tests/lifts.tscn -- --rooms=baths-1,lifthouse-3~
```

In the game itself, `--plan=12` always plays the same market. Most of what the game understands after `--` works there too: `--seed`, `--hour`, `--shots`. `--rooms` does nothing here, and the test player (`--bot=run`) needs the folder with its way as well (`--ways=/tmp/ways`).

## Its page

```bash
GAME=market web/build.sh
```

The result is `game/export/market`. The words that differ from the page of the game are in `web/market.json`.

## Its look

The blocks are drawn by the game itself, out of the text of the rooms: `game/src/district/blocks.gd` finds the edges, `plain.gd` builds floors, walls and ceilings from them. Every room has its own colours for its houses from the outside, for the walls inside and for its cellar, so one knows where one has been. They are made by `art/plain.py`. If the market turns out to be fun, real houses take the place of the blocks, and the ground stays as it is.
