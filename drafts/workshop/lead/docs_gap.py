"""docs_gap.py COPY : what the six new places taught, written into docs/rooms.md of a copy. Can be run twice."""
import os, sys
f = os.path.join(sys.argv[1], 'docs/rooms.md'); s = open(f).read()
after = "- **Up on foot, down in one leap.** The other way round, the shaft is a drop of sixteen cells past the tree.\n"
new = """- **A gap shows how wide it is.** The drawn floor ends where the floor that carries her ends, on both sides. No broken slab reaches further, and nothing behind the gap looks like floor. Both edges carry the same mark, the far one a lamp or a sign, and four cells are enough for one jump. Whoever tried a new place and fell, fell where a gap lied.
- **What looks open is open.** A lit hole that holds her like a floor is the worst surprise a place can have.
- **Light and signs tell one story.** Of two ways the brighter one is taken. Look at every sign together with the next one, in the room and in the turned room: two arrows that are right by themselves can lead round in a circle.
- **Shallow water looks shallow:** birds stand in it, steps go under and stay in sight.
- **Try it on somebody who has never seen it,** both ways round, and watch where they stop. They are right.
"""
if '**A gap shows how wide it is.**' not in s:
    assert after in s
    s = s.replace(after, after + new)
lift = "- **In Blender:** `S.part(\"lift\", lift=0)` is the cabin of the first lift in the list, `lift=1` of the second. Build it at the lower floor, in one part: a plate with a pale rim and a wall behind it, no walls at its sides. Shaft, rails and the ground below stand still, so they belong into other parts.\n"
if 'the floor beside it has none' not in s:
    assert lift in s
    s = s.replace(lift, lift[:-1] + " The stripes at its edge are on the plate only and the floor beside it has none, or people stop one step short and wait for nothing.\n")
open(f + '.new', 'w').write(s); os.replace(f + '.new', f); print('docs/rooms.md:', len(s))
