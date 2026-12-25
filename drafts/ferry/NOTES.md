# ferry: notes of the builder (kept up to date, newest state)

## Done
- Ground: all nine cures of the level designer are in `plan.py` -> `game/rooms/ferry_01.json`. One change on 24 Dec: the hatch in the boat deck is 4 cells wide, x 41-45 (was 5). One on 25 Dec: the lower hatch is 5 cells wide, x 37-42 (was 37-43), and its cover is a ramp x 46-42, h 7 -> 8.
- Scenery: `art/blender/ferry.py`. Last build 25 Dec, 06:46: 67,952 / 69,912 triangles, 27,603 / 27,871 lines, 1.33 / 1.36 MB (budget 80,000 / 55,000 / 2.4).
- 12 own palette rows (of 14), all in `colours.py` (python3 colours.py | bash ../bin/colours.sh ferry).
- Faces that look away from the viewer are left out (`seen_only` in ferry.py): 10,000 triangles less, the picture stays the same (compared pixel by pixel at noon).
- Lamp on the crane's hook (designer's point 7). Decks are one plate each with the hatch cut out (`plate_deck`), no gutter behind the hatch any more. Dry roofs overlap, no thin wet strips.
- The red trunk is calm in the lounge, and in the turned room also on the car deck (`ferry_trunk`, no sun).
- way.txt and PLAN.md describe what stands now. `whole_ship.sh` takes the whole ship in one picture (bin/whole.sh cuts off everything beyond x 62).

- Hatch in the sun deck, after the first-time player fell in: the deck is cut in two almost across the ship (`WELL`), red and pale bars on both rims at the same height (`rim_bars`, `side_bars`; the same on the lower hatch), nothing between the rims (the hook is drawn up in the normal room). Sign beyond the gap: running man, arrow to the right. "C, arrow down" only in the turned room, in a yellow frame over the gap. The crane's lamp lights the far rim (normal) or shines down the hatch (turned).
- Lower hatch, after the same player fell in there: walkway, rail and pale edge behind it are gone, the ship's side is one tall teal panel there. Striped rims on both sides at h 7. Sign with running man, arrow and lamp on the far rim (normal), "C, arrow down" with lamp over the hole (turned). Net and ropes only in the turned room.
- The upright pale side of a hatch belongs to the part "bars at the hatches", not to the floor: low upright sides of a floor part are pushed back before the hero, and the dark ceiling came through at the corner.
- `parts.py`: the letter U is the one of `area`.
- Checked on the last build: ways both ways round (168 of 170, stuck 0), 10 + 7 skips, and with play.sh the roof hatch (players/ferry_hatch_*) and the lower hatch (players/ferry_low_*). Not run again: wild.sh, film.sh.

## Decided
- In the turned room every arrow of the lounge leads to the open hatch and down; the after deck is a side trip there.
- The gantry on the stern is a wall: nobody leaves the ship over the stern without having been inside.
- The net is not a way back up: as a board at h 4 it would let a player of the normal way skip the whole bow on the first visit (skips.sh, walls at x 50, 58, 61), at h 6 it is out of reach and stops the turned leap. So it is gone in the normal room.
- Signs have no writing but C and B; the ship is called イルカ.

## Open
- The pictures in out/ferry (not those in out/ferry/hatch) are older than both hatches. show.sh once more, then whole_ship.sh.
- Lower hatch, normal room: one held jump from x 46.5 to 44.75, at the foot of the ramp, is too early and falls to the car deck.
- Car deck by day: a small crumb of sun low on the left of the red trunk with the C.
- Normal room: whoever stops on the crane house and lets go in the air still falls to the car deck. Running on (played: lands at x 45.9) or one jump (x 47.4) clears the gap.
