# Saving

What she has earned and paid for stays for good, and so does how far she ever got. A run can be left at any moment and gone on with later. That is a pause, and never a way back: when she falls the run is over, and nothing that has happened to her is undone by leaving.

## The rules

- **For good stay** her moves, what has been paid at Momo's and the plans that were brought to her, the first weapons she has chosen at the rack, and the best: places in one run, trains in one run, runs begun.
- **The next run has** the gold that outlives her ([sols.md](sols.md)). It is hers once. Whoever leaves a run and wants a new one from the cover has as much of it as if she had fallen.
- **The run that was left** goes on in the place she was in, behind the door she came in by, or on the platform, or in the train. Nobody notices her before she does something, and for a second and a half nobody can hurt her. The picture opens on her and says where she is.
- **As she left it is everything that belongs to her:** weapons and their marks, gold, sols and plans, also those still on their way to her, life, flasks, drinks. Also what she has done: who has fallen, what was bought or has shut, which teleporters are awake, what the small map knows, the hour and the weather, and on the train the tray, and what has been taken from it.
- **Not kept** is a fight. Whoever still stands is at his place again, with full life, and what she could have won back of her own is lost.
- **It is over in the tick in which she falls,** before anything is shown of it. The key for a new run ends it too. The last forty runs that are over are remembered by name, so an older copy on another device does not come back to life.
- **Only the run as it is meant is kept.** As soon as rooms, maps, areas or anything else is asked for, nothing is read and nothing is written: so no test and no test page ever sees it. `--touch`, `--calm` and `--new` do not count.

| | |
|---|---|
| `--new` | begins a new run, whatever was left |
| `--keep=/tmp/keep.json` | everything is kept in this file, also with other options. For tests and pictures |

## Where it lives

All of it is one text, about 1 to 5 KB.

| | |
|---|---|
| `game/src/progress.gd` | What stays, and the text: how it is written, and how as much as possible is read of a broken one |
| `game/src/keep.gd` | When it is written, whether a run that was left still fits, and how it is put back. `_all` is the list of everybody who has something to keep |
| `web/index.html` | On the page: keeps the text, joins two copies, Continue and New run on the cover |
| `user://deadsols.json` | On a computer. The new text is written beside it first (`.new`), and the one before stays (`.old`): so there always is a whole one |

**On the page** the text lies in `localStorage` (`deadsols`, and `deadsols.old`), and, if the page is shown by somebody who has a store for its users (`window.claude`), in the document `data/users/ID/keep` as well. That one is the same on every device.

- Two copies are joined. Of what stays for good nothing gets lost: every move of both, and the larger number. Of two runs that were left the later one counts, unless it is over.
- The other store is written at most every 15 seconds, and when the page is hidden. It is never written before it has been read, and if that fails it is read again first. The page waits for it for three and a half seconds at most after the download. If its answer comes later, and nobody has pressed anything yet, the cover changes.
- The area she is in has a pack of its own ([run.md](run.md)). It comes with the start then, and the bar counts it.

**It is written** as soon as she falls, pays, drinks, takes a weapon, learns a move, or comes into another district or into the train, and when the game is shut or its page is left. Everything else once a second, if anything is another way than before.

## Something new has to be kept

- **For the run:** give the class these two functions, and put it into the list in `Keep._all`.

  ```gdscript
  func keeps() -> Dictionary:
  	return {"awake": awake}

  func takes(d: Dictionary) -> void:
  	awake = clampi(int(d.get("awake", 0)), 0, MOST)
  ```

  `takes` is called when the district has been laid out again, before the picture opens, and only if there is something of it in the text. Numbers come back as floats. Whatever is in there may be broken: so ask with `get`, and hold it within its limits. Only what `Keep.LOOKS` names is looked at beforehand.
- **For good:** a member of `Progress`, in `text()` and in `read()`, and `Progress.changed()` whenever it changes. Numbers in a Dictionary and names in a list are joined by the page as they are. Only of `next`, what the next run begins with, the later one counts.
- **Written at once,** and not within the second: put it into `counts` in `Keep.tick`.
- **Maps and rooms may change.** If a district is not exactly as it was, with the same people in it, the run that was left is dropped, and what stays for good stays.

## Testing it

```bash
godot --headless --path game --fixed-fps 60 res://tests/keep.tscn -- --keep=/tmp/keep.json --part=moments,ends
```

`moments` leaves her in the air, in a fight, on a lift, in a teleporter, beside everybody on the train. `plays` lets the test player play, takes it away at any tick and lets it go on (`--area=harbour --seed=5 --times=12`). `hundred` leaves and goes on a hundred times. `shop` has all that belongs to sols: on their way, with her, in a jar, the rack, and the gold that outlives her. `before` reads two runs that were left when every area had one place only (`game/tests/left/`): one on an old map ends cleanly, one in the train goes on. `ends`, `broken` and `quick` are what they say. Without `--part=` all of them come, about eight minutes.
