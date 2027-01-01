"""What the gates of the four areas behind the city have in common (oldtown_gate.py, village_gate.py, harbour_gate.py, towers_gate.py).

Such a gate stands on every joint of its area, between two places and before the platform: x = 0 is the joint itself and z = 0 the floor. It is the
wall of the city (pier.py) in other materials, and it keeps its measures, because the places throw its shadow: a front over the way, a wall behind it, a
sill under it. Behind that wall the picture of one place ends and that of the next begins, so the wall is shut, and it must not be narrower than
2.3 to each side. What she walks into is open on both sides: one sees the next place beside it, and its own light.

The rows are those of the area. New ones go to the end of art/areas/NAME.json.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pier import BACK, F, HIGH, LOW, ROOM, STEP, TOP, W

SIDE = 2.72                                                              # half of the wall behind her
DEEP = 3.5                                                               # and how far it goes back


def sill(S, top, lip, front, under, groove=None, high=0.86, seams=(), ink=0.5):
    """The sill of the way through and what is under it. top, lip, front, under: rows. seams: where joints run across its top. The floors of the two
    places run up to it and count as standing behind her, as it does, so none of its edges may lie under one of them."""
    with S.part("threshold", floor=1) as p:
        p.box(-W, W, F, ROOM, -0.12, 0.02, lip, skip="tk", left=under, right=under)
        for x in (-W, *seams, W):
            p.wire([(x, F, 0.025), (x, BACK - 0.05, 0.025)], 0.8 if abs(x) == W else ink)
    with S.part("sheet", floor=1, line=0) as p:
        p.poly([(-W, F, 0.02), (W, F, 0.02), (W, BACK, 0.02), (-W, BACK, 0.02)], top)
    with S.part("below", tuck=1) as p:
        p.box(-W, W, F + 0.02, ROOM, -high, -0.12, front)
        p.extrude([(F + 0.04, LOW), (3.4, LOW), (3.4, -1.1), (ROOM, -1.1), (ROOM, -high), (F + 0.04, -high)], "yz", -W, W, under)
        if groove:
            groove(p)
