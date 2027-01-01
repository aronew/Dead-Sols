"""The wall between two places of the river village, with the way through: river stone and dark wood, a small tiled roof with horns over the way, a red lantern.
REBUILD=1 art/place.sh village_gate

Its measures, and why the wall behind her is shut: area_gate.py. Its stones, boards and tiles are those of village_kit.py.
"""
import os
import sys

from mathutils import Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from area_gate import BACK, DEEP, F, HIGH, LOW, SIDE, TOP, W, sill
from place_kit import Place
from road_parts import way_sign
from village_kit import BEAM, BEAM_B, BOARDS, DARK_BOARDS, GLOOM, V, _part, beam, boards, lantern, ridge, stone, tiles, window

S = Place("village_gate", seed=37, palette="village")
I = Matrix.Identity(4)


def part(name, **how):
    return _part(S, name, I, 5, **how)


sill(S, V + "step", V + "step_hl", V + "block_c", V + "under_a", None, high=1.0, seams=(-1.2, 0.2, 1.3))
with part("river stones", tuck=1, sun=0) as p:                            # what the sill lies on: the same stones as the banks
    stone(p, -W, W, -12.4, -0.12, F + 0.02, .72, moss=.35, back=False)

# ---------------------------------------------------------------- behind her
with S.part("passage") as p:
    p.box(-SIDE, SIDE, BACK, DEEP, 0, TOP, V + "board_d")
with part("passage stones", sun=0) as p:
    stone(p, -SIDE, SIDE, 0, 1.45, BACK - .03, .62, moss=.4)
with part("passage boards", sun=0) as p:
    boards(p, -SIDE, SIDE, 1.62, HIGH + .5, BACK - .02, DARK_BOARDS, .46)
    beam(p, -SIDE - .04, SIDE + .04, BACK - .14, BACK, 1.45, 1.64)
    for x in (-SIDE, SIDE - .30):
        beam(p, x, x + .30, BACK - .20, BACK, 0, HIGH + .5)
with part("passage window", sun=0, cast=0) as p:
    window(p, -.30, 1.62, 1.98, 3.26, BACK - .05, 5, 3, lit=V + "lit")

# ---------------------------------------------------------------- over the way
with S.part("front", tuck=1) as p:
    p.box(-W, W, F, BACK, HIGH, TOP, V + "board_b", bottom=V + "under_b")
with part("front boards", tuck=1, sun=0) as p:
    boards(p, -W, W, HIGH + .5, TOP, F - .02, BOARDS, .50)
with part("front timbers", tuck=1) as p:
    beam(p, -W - .18, W + .18, F - .22, F + .3, HIGH - .02, HIGH + .48, BEAM_B)
    for x in (-W - .02, W - .28):
        beam(p, x, x + .30, F - .10, F + .1, HIGH + .48, TOP)
    z = HIGH + 6.4
    while z < TOP - 1:
        beam(p, -W - .06, W + .06, F - .14, F + .1, z, z + .34); z += 6.2

E0, E1, DROP = HIGH + 2.42, HIGH + 3.86, 1.35                              # eaves and ridge of the small roof, and how far it comes forward
with part("small roof", cast=1) as p:
    tiles(p, (-W - .72, F - DROP, E0), (W + .72, F - DROP, E0), (W + .34, F - .05, E1), (-W - .34, F - .05, E1), rows=4, cols=12, sag=.10)
with part("small roof, ridge") as p:
    ridge(p, (-W - .30, F - .10, E1 + .02), (W + .30, F - .10, E1 + .02), h=.24, curl=.72)
with part("small roof, wood", sun=0) as p:
    beam(p, -W - .62, W + .62, F - DROP + .06, F - DROP + .26, E0 - .30, E0 - .08)
    for x in (-1.9, 1.9):                                                # the two arms that carry it
        p.extrude([(F, HIGH + .62), (F - .18, HIGH + .62), (F - DROP + .30, E0 - .30), (F - DROP + .06, E0 - .30), (F - DROP + .06, E0 - .14), (F, E0 - .14), (F, E0 - .34), (F - DROP + .55, E0 - .34), (F, HIGH + .98)], "yz", x - .10, x + .10, BEAM)
with S.part("sign") as p:
    way_sign(p, 0.0, HIGH + .92, F - .02, "right", 1.18, 0.0, frame=BEAM)
with part("window over the way", sun=0, cast=0) as p:
    for n in range(6):
        z = HIGH + 8.4 + n * 6.2
        if z + 1.6 < TOP:
            window(p, -.80, .80, z, z + 1.35, F - .05, 4, 3, lit=V + "lit" if n % 2 == 0 else None)

lantern(S, "lantern", -1.45, .45, HIGH - .02, h=.92, lit=.9)
with S.part("its light on the floor", floor=1, line=0, sun=0, cast=0) as p:
    for i in range(5):                                                   # one patch for every pane, longer and wider towards the viewer
        a, b, c, d = (x0 + (x1 - x0) * (i + k) / 5 for x0, x1 in ((-.30, 1.62), (-.72, 2.04)) for k in (.08, .92))
        p.poly([(c, -.9, .034), (d, -.9, .034), (b, BACK - .5, .034), (a, BACK - .5, .034)], V + "low")

if __name__ == "__main__":
    S.save()
