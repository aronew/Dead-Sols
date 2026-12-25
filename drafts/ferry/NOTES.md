# ferry: notes of the builder (kept up to date, newest state)

## Done
- Ground: all nine cures of the level designer are in `plan.py` -> `game/rooms/ferry_01.json`. The ground has not changed since 19:22.
- Scenery: `art/blender/ferry.py`. Built both ways round at 21:25: 69,624 / 71,101 triangles, 28,135 / 28,123 lines, 1.35 / 1.37 MB (budget 80,000 / 55,000 / 2.4).
- 12 own palette rows (of 14), all in `colours.py` (python3 colours.py | bash ../bin/colours.sh ferry).
- Faces that look away from the viewer are left out (`seen_only` in ferry.py): 10,000 triangles less, the picture stays the same (compared pixel by pixel at noon).
- Lamp on the crane's hook (designer's point 7). Decks are one plate each with the hatch cut out (`plate_deck`), no gutter behind the hatch any more. Dry roofs overlap, no thin wet strips.
- The red trunk is calm in the lounge, and in the turned room also on the car deck (`ferry_trunk`, no sun).
- way.txt and PLAN.md describe what stands now. `whole_ship.sh` takes the whole ship in one picture (bin/whole.sh cuts off everything beyond x 62).

## Decided
- In the turned room every arrow of the lounge leads to the open hatch and down; the after deck is a side trip there.
- The gantry on the stern is a wall: nobody leaves the ship over the stern without having been inside.
- Signs have no writing but OUT, C, B; the ship is called イルカ.

## Open
- ways, skips, wild on the last build; show.sh once more (day alone: 15 pictures in full size take longer than the helper's 150 seconds when other jobs run); look at the final pictures; report.
