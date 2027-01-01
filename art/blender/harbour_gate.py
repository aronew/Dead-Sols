"""The wall between two places of the harbour, with the way through: a wet steel bulkhead, a lamp on each side of the way. REBUILD=1 art/place.sh harbour_gate

Its measures, and why the wall behind her is shut: area_gate.py.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from area_gate import BACK, DEEP, F, HIGH, LOW, SIDE, STEP, TOP, W, sill
from place_kit import Place, circle, rect, rounded
from road_parts import way_sign

H = "harbour_"
LAMPS = 1.84                                                             # so far to each side they hang. Further out the corner post of a place would cut one of them in half
S = Place("harbour_gate", seed=41, palette="harbour")
r = S.rng


def groove(p):
    p.wire([(-W, F + 0.012, -0.40), (W, F + 0.012, -0.40)], 0.45)
    for x in (-1.5, -0.3, 0.9, 1.9):
        p.drip(x, -0.86, F + 0.04, r.uniform(0.5, 1.6), H + "pier_stain")


sill(S, H + "steel", H + "curb", H + "plate", H + "pier", groove, seams=(-W + 0.42, W - 0.42))

# ---------------------------------------------------------------- behind her
with S.part("passage") as p:
    p.box(-SIDE, SIDE, BACK, DEEP, 0, TOP, H + "stand")
    for x in (-SIDE, -1.62, 1.50, SIDE - 0.12):                           # its ribs
        p.box(x, x + 0.12, BACK - 0.14, BACK, 0, HIGH + 0.5, H + "steel")
    p.box(-SIDE, SIDE, BACK - 0.08, BACK, 0, 0.34, H + "plate")
    p.box(-SIDE, SIDE, BACK - 0.05, BACK, 3.52, 3.66, H + "steel")
with S.part("window behind her", sun=0, cast=0) as p:                    # somebody is at work behind it: a long window with round ends, as on a ship
    p.mark(rounded(-1.30, 1.34, 1.66, 2.62, 0.47, 9), BACK, H + "steel_b"); p.mark(rounded(-1.17, 1.21, 1.79, 2.49, 0.35, 9), BACK - 0.01, H + "in")
    p.mark(rect(-0.94, 0.98, 1.80, 1.92), BACK - 0.02, H + "in_mid")
    for a, b, c, d in ((-0.72, -0.30, 1.92, 2.18), (-0.24, 0.06, 1.92, 2.06), (0.62, 0.78, 1.92, 2.34)):
        p.mark(rect(a, b, c, d), BACK - 0.02, H + "in_dim")
    for x in (-0.37, 0.41):
        p.mark(rect(x - 0.035, x + 0.035, 1.79, 2.49), BACK - 0.03, H + "steel")

# ---------------------------------------------------------------- over the way
with S.part("front", tuck=1) as p:
    p.box(-W, W, F, BACK, HIGH, TOP, H + "stand", bottom=H + "pier_dark")
    for n in range(0, 13):
        z = HIGH + 3.9 + n * STEP
        if z < TOP:
            p.wire([(-W, F - 0.006, z), (W, F - 0.006, z)], 0.6)
            p.bolts([(x, z + 0.24) for x in (-1.95, -0.98, 0.0, 0.98, 1.95)], F, 0.045, 0.45)
            for x in (r.uniform(-2.0, -0.6), r.uniform(-0.2, 1.1)):
                p.drip(x, z, F, r.uniform(0.6, 1.9), H + "front_stain")
    for x in (-W + 0.02, W - 0.24):                                       # two ribs hold the plates
        p.box(x, x + 0.22, F - 0.14, F, HIGH + 0.56, TOP, H + "steel")
with S.part("lintel", tuck=1) as p:
    p.box(-W - 0.08, W + 0.08, F - 0.16, F + 0.3, HIGH - 0.02, HIGH + 0.50, H + "plate")
    p.stripes(-W + 0.05, W - 0.25, HIGH + 0.09, HIGH + 0.39, F - 0.16, H + "hazard", 7, 0.6)
    p.box(-W - 0.14, W + 0.14, F - 0.22, F + 0.3, HIGH + 0.50, HIGH + 0.60, H + "curb")
with S.part("sign") as p:
    way_sign(p, 0.0, HIGH + 1.15, F, "right", 1.18, 0.45, H + "mark_board", H + "mark_a", H + "mark_side")

# ---------------------------------------------------------------- a lamp on each side, in a cage
with S.part("lamps", sun=0, cast=0) as p:
    for x in (-LAMPS, LAMPS):
        p.box(x - 0.20, x + 0.20, BACK - 0.30, BACK - 0.02, 3.18, 3.34, H + "lamp_cap")
        p.extrude(rounded(x - 0.15, x + 0.15, 2.60, 3.18, 0.13, 5), "xz", BACK - 0.26, BACK - 0.06, H + "lamp_near")
        for z in (2.78, 2.98):
            p.wire([(x - 0.17, BACK - 0.28, z), (x + 0.17, BACK - 0.28, z)], 0.7)
        p.wire([(x, BACK - 0.28, 2.58), (x, BACK - 0.28, 3.18)], 0.7)
with S.part("light of the lamps", sun=0, cast=0, line=0) as p:
    for x in (-LAMPS, LAMPS):
        p.mark([(x - 0.95, 0.06), (x + 0.95, 0.06), (x + 0.16, 2.66), (x - 0.16, 2.66)], BACK - 0.20, H + "lamp_cone")
        p.poly([(x + a * 1.0, 0.1 + b * 1.1, 0.036) for a, b in circle(0, 0, 1, 36)], H + "lamp_pool")
with S.part("wet steel", floor=1, sun=0, cast=0, line=0) as p:           # the lamps and the window in the water on the sill, in torn strokes
    for x, wide, mat in ((-1.6, 0.34, "deck_hot"), (1.6, 0.34, "deck_hot"), (0.02, 0.9, "deck_warm")):
        for i in range(7):
            y, a = 0.86 - 0.33 * i, wide * r.uniform(0.45, 1.0) * (1 - 0.07 * i)
            u = x * (1 - 0.01 * i) + r.uniform(-0.1, 0.1)
            p.poly([(u - a, y, 0.034), (u - a * 0.6, y - 0.07, 0.034), (u + a * 0.7, y - 0.07, 0.034), (u + a, y, 0.034), (u + a * 0.5, y + 0.05, 0.034), (u - a * 0.5, y + 0.05, 0.034)], H + mat)
for x in (-LAMPS, LAMPS):
    S.shine(x, BACK - 0.35, 2.9, 1.3, H + "glow", 0.5)

if __name__ == "__main__":
    S.save()
