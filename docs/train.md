# The train

Between two districts she rides in a small train. She boards it at the platform, walks through it, past Nagi's bar, Kuri's forge and Momo's engine, and gets off through a red door into the next district. The train is where she can breathe: nothing hunts her there, and somebody is glad to see her.

How the train takes her on, and what happens to the map, the dice and the places meanwhile, stands in [district.md](district.md#the-train). What Kuri asks for his work stands in [gold.md](gold.md). This page is about the inside of it and those who live there.

```bash
godot --path game -- --map=30 --at=236,57 --gold=350
```

She stands a few steps before the train at the end of map 30.

## The rules

- **She never has to do anything, and she never has to wait.** No door opens for a key, nobody stops her, nothing counts down. Who only runs is through in about eight seconds, and the red door is open when she gets there. Who wants to stay can stay as long as she likes.
- **Whoever runs past is asked nothing.** Kuri only answers when she has come to a stand and holds no direction. The three greet a runner all the same: Nagi lifts a glass, Kuri laughs, Momo holds up her iron hand until she is past.
- **The key which uses things does not shoot at them.** Close to one of the three (`People.CLOSE`) it is a greeting: Nagi and Momo nod or wave back. The key that only shoots still shoots there, as everywhere.
- **She points nothing at anybody.** As long as she stands in the train her weapon hangs down. The giant sword lies on her shoulder and the whip is rolled up, so they stay as they are. When she runs, the red SMG goes onto her back and the sword into her hand. If Kuri has the sword just then, her hands are empty.
- **Only Kuri has something to sell so far.** At Nagi's and Momo's there is no key to press, no price and no promise. Their work comes later.
- **Each of them says who they are once in a run,** small and quiet, over their heads. At Kuri's the name goes before the words of the key come, never both together. On a phone only the name stands there, larger.
- **The light inside never changes.** It is as warm at noon as at midnight, no lamp blinks, and nothing looks like a clock. Only what one sees through the windows has the hour and the weather of the run. The moon and the disc of the sun stay away while she rides: they would flash in one window after the other.
- **Nobody is hurt in there.** No enemy, no trap, no small map, no teleporter.

## Who lives there

| | Where | When she comes | When nobody is there |
|---|---|---|---|
| **Nagi**, the bar | the round bright window | turns to her. If she stops, she holds out the tray, and takes it back when she goes on | takes a glass off the tray, holds it to the light and puts it back |
| **Kuri**, the forge | on his mat behind the anvil | looks up and laughs. At the anvil he makes a weapon stronger | taps the anvil and listens to it |
| **Momo**, the engine | beside the fire door | lifts her machine arm and holds the hand open | knocks on the engine |

Nobody makes the same jest twice in eight seconds, and nobody begins with anything while she comes running: they will be greeting her.

## The way through

The room `train_01` is 87 columns long. She comes in on the left, in the last bit of the coach she has boarded. Then the bar (its warm brown and blue), the forge (grey wall, fire) and the engine (mint green, a small sun behind glass), each with a light of its own around the one who works there. A red line on the floor leads through all of it to the red door, and goes on outside.

At column 50.5 the train begins to brake. Lamps and signs lean forward, and a lit platform slides in behind the door. The door opens when the train stands: a small jerk, then softly. In the doorway she runs out by herself, into the picture and away behind the wall, and the picture closes after her.

What passes outside are three strips of the city and a canal. Near by there are only masts, piers and wires, so nothing flickers.

## Where it lives

| | |
|---|---|
| `game/src/ride.gd` | The ride: how fast it goes, when it brakes, the door, and how she runs out |
| `game/src/people.gd` | The three: whom they greet and when, what they do alone, what one hears, their names. `play("momo", ["greet", "offer"])` tells somebody what to do, `led = true` stops everything they do by themselves |
| `game/src/forge.gd`, `game/src/choice.gd` | Kuri's trade and its two cards, see [gold.md](gold.md) |
| `game/src/hero.gd` | `lowers`: the weapon hangs down while she stands. `_slings`: the red SMG goes onto her back while she runs |
| `game/src/edge.gdshaderinc` | `without`: takes the katana out of her drawings, for the run with empty hands |
| `game/src/hours.gd` | `rides`: neither moon nor sun in the windows |
| `game/src/run.gd` | `boards` says whether she is in the train, `riding` that she is |
| `game/rooms/train_01.json` | The floor, where the three stand (`people`), the strips outside, where it brakes and stops, the door |
| `game/district/last_stop.json` | A map of one room, the platform with the train. With `--plan=` every run begins there |
| `game/sound/` | `rolling`, `joint`, `roof_rain`, `brakes`, `halt`, `door`, `glasses`, `tap`, `iron`, `servo`, `hearth`, `engine` |

How a room that rides is built stands in [rooms.md](rooms.md), under "A room that rides".

## Try it

| | |
|---|---|
| `--map=30 --at=236,57` | she stands just before the train |
| `--plan=res://district/last_stop.json --map=30` | every run begins on a platform with the train, and map 30 comes after the ride, as on the page |
| `--map=30 --rooms=train --gold=350` | the run begins inside the train |
| `--rooms=train` | the same without a map, only good for looking: behind the red door comes the same train again |
| `--stops=harbour,platform/towers` | a ride in a run without a map: there is no gold, so Kuri only greets her |
| `--rooms=train --at=20,13` | with or without a map: at Nagi's. 44.3 is Kuri's anvil, 69.4 is Momo |
| `--ride=0` | leaves the ride out |
| `--bot=run` | she runs through it by herself |
| `--hour=20 --weather=1 --still` | an evening in the rain that stays one |

```bash
godot --headless --path game --fixed-fps 60 res://tests/train.tscn -- --map=30,13 --seed=4 --only=none
godot --headless --path game --fixed-fps 60 res://tests/train.tscn -- --stops=harbour,platform/towers,platform --only=none
godot --headless --path game --fixed-fps 60 res://tests/people.tscn -- --rooms=train --only=none
godot --headless --path game --fixed-fps 60 res://tests/forge.tscn -- --map=30 --seed=32 --rooms=train --only=none
godot --headless --path game --fixed-fps 60 res://tests/kuri.tscn
```

The first two ride: how long a runner takes, that she is never pushed and never waits, and that she gets off as she got on. `people` checks that the drawings of the three are complete, walks past them, stops, waits, presses the key and goes on. `forge` is Kuri's trade. `kuri` looks at the drawings and the times of his work. To look at all of Momo's moves in a window: `res://tests/momo.tscn -- --rooms=train --at=69.4,13 --only=none`.

## Easily done wrong

- **Where she can be greeted, she can also be running.** Whatever somebody does for her has to be over, or to look right, when she is already past. `SOONER` lets a greeting begin earlier the faster she comes.
- **What is still going on is cut short where the drawings fit.** `STILL` and `SKIPS` in `people.gd` name the ticks from which a move can go on somewhere else without a leap. New drawings mean new numbers there.
- **A thing with a price asks only somebody who stands.** `Forge.hears` wants her to stand and to hold no direction. The cards stay shut for a key pressed on the run.
- **Do not brake a train that stands.** `Ride._brakes` works out a way that is longer than nothing, and does not come back from nothing.
- **A name does not lie on a pipe.** `People.HEAD` says where each name stands. Look at it by day as well.
- **What shines outside moves.** Anything bright in the sky passes behind the panes and the wall between them, and so it blinks. That is why moon and sun stay away (`Hours.rides`).
- **The colours in there are rows of their own** (`ride_...` in the palette of the station). They have one look for the day and one for the night, close together, so nobody sees them change.
- **The katana can only be taken out of a drawing where nothing of her lies behind it.** That is so in the run. In the first drawings of a start, a turn and a stop the blade lies over her leg, so `_slings` leaves them out.
- **A test that has to stay in the train** needs `Hands.walks_on = false`, or its player walks out through the door.

## Make it again

| To change | Do this |
|---|---|
| The coaches | `art/blender/train.py`, then `REBUILD=1 art/place.sh train` |
| The door, the platform behind it, the city outside | `REBUILD=1 art/place.sh train_door_left` (`train_door_right`, `train_halt`, `train_out_a`, `_b`, `_c`). They stand in `train_door.py`, `train_halt.py` and `train_city.py` |
| The colours inside | `python3 art/train_rows.py`, then `python3 art/hours.py station`, then `python3 art/area.py NAME lent` for each of the four areas |
| Fire, steam, the small sun | `python3 art/ink/train_drawings.py`, then build the train again |
| Nagi's moves | `art/blender/clips_nagi.py`. Then `art/render.sh nagi`, `bends_nagi.py`, `python3 art/redraw/mend_nagi.py`, `python3 art/ink/pack.py nagi` |
| Kuri's moves | `art/blender/clips_kuri.py`. Then `art/render.sh kuri`, `python3 art/redraw/mend_kuri.py`, `python3 art/ink/pack.py kuri` |
| Momo's moves | `art/blender/clips_momo.py`. Then `art/render.sh momo`, `bends_momo.py`, `python3 art/redraw/mend_momo.py`, `python3 art/ink/pack.py momo` |
| A sound | `python3 tools/make_sounds.py rolling`, or any other of the twelve |

What each of these steps reads and leaves stands at the top of its file.

The page to try it on: `GAME=train web/build.sh`, its words are in `web/train.json`.
