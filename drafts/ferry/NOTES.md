# ferry: notes of the builder (kept up to date, newest state)

## Done
- Ground: all nine cures of the level designer are in `plan.py` -> `game/rooms/ferry_01.json`. ways.sh and skips.sh ran clean on it (19:22), the ground has not changed since.
- Scenery: `art/blender/ferry.py`, all three decks, quay, bow, terminal, harbour. Built both ways round at 20:56: 70,209 / 71,722 triangles (budget 80,000).
- 12 own palette rows (of 14), all in `colours.py` (python3 colours.py | bash ../bin/colours.sh ferry): ferry_deck, red, name, steel, cream, dado, tatami, glass, rust, trunk, shaft, glow.
- Faces that look away from the viewer are left out (`seen_only` in ferry.py): 10,000 triangles less, the picture stays the same (compared pixel by pixel at noon).
- Lamp on the crane's hook with light on the crate (designer's point 7).

## Decided
- In the turned room every arrow of the lounge leads to the open hatch and down; the after deck is a side trip there.
- The gantry on the stern is a wall: nobody leaves the ship over the stern without having been inside.
- Signs have no writing but OUT, C, B; the ship is called イルカ.

## Open
- Look once more at day and night (boat deck, hatch, terminal), small mends.
- way.txt and PLAN.md still describe the architect's ground: bring them up to date.
- map.sh on the new ground; ways, skips, wild at the very end; show.sh; look at the final pictures.
