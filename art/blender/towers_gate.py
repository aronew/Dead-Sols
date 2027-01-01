"""The wall between two places of the white towers, with the way through: a slab of white stone, a clean opening, a cyan line around it.
REBUILD=1 art/place.sh towers_gate

Its measures, and why the wall behind her is shut: area_gate.py.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from area_gate import BACK, DEEP, F, HIGH, LOW, SIDE, STEP, TOP, W, sill
from place_kit import Place, rect, rounded
from road_parts import way_sign

C = "towers_"
S = Place("towers_gate", seed=43, palette="towers")
r = S.rng


def groove(p):
    p.mark(rect(-W, W, -0.50, -0.42), F + 0.02, C + "cyan_b")
    for x in (-0.75, 0.75):
        p.wire([(x, F + 0.03, -1.0), (x, F + 0.03, LOW)], 0.5)


sill(S, C + "deck_l", C + "edge", C + "front", C + "grey", groove, seams=(-0.75, 0.75))

# ---------------------------------------------------------------- behind her: the same stone, and a wide window into a room that is lit
with S.part("passage") as p:
    p.box(-SIDE, SIDE, BACK, DEEP, 0, TOP, C + "white_c")
    p.box(-SIDE, SIDE, BACK - 0.06, BACK, 0, 0.16, C + "grey")
with S.part("passage window", sun=0, cast=0) as p:
    p.mark(rounded(-2.06, 2.06, 0.96, 3.16, 0.22, 5), BACK, C + "steel_p")
    p.mark(rounded(-1.98, 1.98, 1.04, 3.08, 0.18, 5), BACK - 0.006, C + "room_l")
    p.mark(rect(-1.94, 1.94, 1.08, 1.34), BACK - 0.014, C + "hall_f")
    for x, w, h in ((-1.46, 0.50, 0.62), (0.96, 0.66, 0.44)):            # two tubs with leaves behind the glass, no more than their shapes
        p.mark([(x, 1.34), (x + w, 1.34), (x + w - 0.05, 1.56), (x + 0.05, 1.56)], BACK - 0.016, C + "hall_d")
        for a, b in ((-0.10, 0.62), (0.12, 0.95), (0.36, 1.0), (0.62, 0.80), (0.92, 0.55)):
            c = x + w * 0.5
            p.mark([(c - 0.03, 1.56), (x + w * a - 0.10, 1.56 + h * b), (x + w * a, 1.56 + h * (b + 0.24)), (x + w * a + 0.10, 1.56 + h * b), (c + 0.03, 1.56)], BACK - 0.018, C + "leaf")
    p.mark([(-0.50, 1.04), (-0.18, 1.04), (0.56, 3.08), (0.24, 3.08)], BACK - 0.022, C + "sheen")
    for x in (-0.66, 0.66):
        p.mark(rect(x - 0.03, x + 0.03, 1.04, 3.08), BACK - 0.02, C + "steel_p")
with S.part("passage line", sun=0, cast=0, line=0) as p:
    for L in (rect(-SIDE + 0.20, SIDE - 0.20, 3.44, 3.52), rect(-SIDE + 0.20, -SIDE + 0.28, 0.16, 3.44), rect(SIDE - 0.28, SIDE - 0.20, 0.16, 3.44)):
        p.mark(L, BACK - 0.01, C + "cyan")

# ---------------------------------------------------------------- over the way
with S.part("front", tuck=1) as p:
    p.box(-W, W, F, BACK, HIGH, TOP, C + "white_b", bottom=C + "white_c")
    for n in range(0, 7):                                                # large slabs: few joints
        z = HIGH + 5.2 + n * 2 * STEP
        if z < TOP:
            p.wire([(-W, F - 0.006, z), (W, F - 0.006, z)], 0.5)
    p.wire([(-1.50, F - 0.006, HIGH + 0.62), (-1.50, F - 0.006, TOP)], 0.4)
with S.part("line around the way", sun=0, cast=0, line=0) as p:
    p.mark(rect(-W, W, HIGH + 0.26, HIGH + 0.36), F - 0.01, C + "cyan")
with S.part("light in the ceiling", sun=0) as p:
    p.box(-1.7, 1.7, -0.12, 0.12, HIGH - 0.03, HIGH, C + "lamp_w")
with S.part("sign") as p:
    way_sign(p, 0.0, HIGH + 1.15, F, "right", 1.18, 0.0, C + "sign_d", C + "cyan", C + "steel_c")

if __name__ == "__main__":
    S.save()
