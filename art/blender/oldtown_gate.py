"""The wall between two places of the old town, with the way through: a brick house on timbers, a rusty fire door pushed aside on its rail, a lantern over the way.
REBUILD=1 art/place.sh oldtown_gate

Its measures, and why the wall behind her is shut: area_gate.py.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from area_gate import BACK, DEEP, F, HIGH, LOW, SIDE, STEP, TOP, W, sill
from pier import courses
from place_kit import Place, circle, rect, rounded
from road_parts import way_sign

O = "oldtown_"
S = Place("oldtown_gate", seed=31, palette="oldtown")
r = S.rng


def timber(p, x0, x1, y0, y1, z0, z1, mat=O + "beam", edge=O + "beam_b"):
    """A squared beam, its upper edge worn. Along its front run two cracks."""
    p.box(x0, x1, y0, y1, z0, z1, mat)
    if x1 - x0 > z1 - z0:
        p.mark(rect(x0, x1, z1 - 0.07, z1 - 0.01), y0, edge)
        for z in (z0 + (z1 - z0) * 0.35, z0 + (z1 - z0) * 0.62):
            a = r.uniform(x0 + 0.2, x1 - 1.6)
            p.wire([(a, y0 - 0.008, z), (a + r.uniform(0.7, 1.4), y0 - 0.008, z + r.uniform(-0.02, 0.02))], 0.45)
    else:
        for x in (x0 + (x1 - x0) * 0.4,):
            p.wire([(x, y0 - 0.008, z0 + 0.5), (x + 0.02, y0 - 0.008, min(z1, z0 + 2.3))], 0.45)


def paper(p, x0, x1, z0, z1, y, across, up):
    """A paper window with somebody at home: warm, brighter below, thin dark bars."""
    p.box(x0 - 0.14, x1 + 0.14, y - 0.10, y, z0 - 0.14, z1 + 0.14, O + "beam_d")
    p.mark(rect(x0, x1, z0, z1), y - 0.10, O + "paper_warm")
    p.mark(rect(x0, x1, z0, z0 + (z1 - z0) * 0.42), y - 0.10, O + "paper_mid", 0.010)
    for i in range(1, across):
        x = x0 + (x1 - x0) * i / across
        p.box(x - 0.028, x + 0.028, y - 0.15, y - 0.11, z0, z1, O + "beam_d", skip="ktb")
    for i in range(1, up):
        z = z0 + (z1 - z0) * i / up
        p.box(x0, x1, y - 0.15, y - 0.11, z - 0.028, z + 0.028, O + "beam_d", skip="klr")


def groove(p):
    for z in (-0.34, -0.60):                                             # the kerb: two courses of long stones
        p.wire([(-W, F + 0.012, z), (W, F + 0.012, z)], 0.45)
    for x, a, b in ((-1.3, -0.12, -0.34), (0.5, -0.12, -0.34), (-0.4, -0.34, -0.60), (1.5, -0.34, -0.60), (-1.6, -0.60, -0.86), (0.9, -0.60, -0.86)):
        p.wire([(x, F + 0.012, a), (x, F + 0.012, b)], 0.45)
    for x in (-1.5, -1.36, 0.9, 1.9):
        p.drip(x, -0.86, F + 0.04, r.uniform(0.5, 1.5), O + "dam_moss")


sill(S, O + "stone_t", O + "lip", O + "kerb", O + "dam", groove, seams=(-0.9, 0.7))

# ---------------------------------------------------------------- behind her
with S.part("passage") as p:
    p.box(-SIDE, SIDE, BACK, DEEP, 0, HIGH + 0.4, O + "plaster_b", skip="t")
    p.box(-SIDE, SIDE, BACK, DEEP, HIGH + 0.4, TOP, O + "tile_s", skip="b")
    p.box(-SIDE, SIDE, BACK - 0.05, BACK, 0, 1.02, O + "stall", skip="k")  # boards below
    for i in range(1, 9):
        x = -SIDE + 2 * SIDE * i / 9
        p.wire([(x, BACK - 0.056, 0.14), (x, BACK - 0.056, 1.02)], 0.42)
    courses(p, -0.36, 1.66, BACK - 0.006, ((0, 1), (0, 1)), 0.40, 0.17)
with S.part("passage timbers") as p:
    timber(p, -SIDE - 0.04, SIDE + 0.04, BACK - 0.12, BACK, 1.02, 1.20)
    timber(p, -SIDE - 0.04, SIDE + 0.04, BACK - 0.10, BACK, 0, 0.14)
    for x in (-SIDE, SIDE - 0.30):
        timber(p, x, x + 0.30, BACK - 0.16, BACK, 0, HIGH + 0.4)
with S.part("passage window", sun=0, cast=0) as p:
    paper(p, 0.16, 2.06, 1.52, 3.14, BACK, 4, 3)

# the fire door hangs from a rail along the whole wall. It was pushed aside long ago and nobody has moved it since
X0, X1, Z0, Z1, D = -2.36, -0.44, 0.10, 3.42, BACK - 0.34
with S.part("rail of the fire door") as p:
    p.box(-SIDE + 0.06, SIDE - 0.06, BACK - 0.30, BACK - 0.12, 3.60, 3.74, O + "iron_b")
    for x in (-2.2, 0.1, 2.3):
        p.box(x - 0.06, x + 0.06, BACK - 0.24, BACK - 0.10, 3.74, 3.92, O + "iron_d")
with S.part("fire door") as p:
    p.box(X0, X1, D, D + 0.12, Z0, Z1, O + "iron_p", right=O + "iron_s")
    for z in (0.56, 1.72, 2.90):                                         # its straps
        p.box(X0, X1, D - 0.04, D, z, z + 0.15, O + "iron", skip="k")
        p.bolts([(x, z + 0.075) for x in (X0 + 0.16, X0 + 0.68, X1 - 0.68, X1 - 0.16)], D - 0.04, 0.03, 0.4)
    L = [(X1, 0.10), (X0, 0.10), (X0, 0.50), (-2.14, 0.34), (-1.92, 0.44), (-1.62, 0.27), (-1.3, 0.36), (-0.98, 0.24), (-0.72, 0.42), (X1, 0.36)]      # rust: most of it at the foot, where the water stands
    p.mark(L, D, O + "iron_r")
    for z in (2.90, 1.72):                                               # and thin runs of it from the straps
        for x in (X0 + 0.16, X0 + 0.24, X0 + 0.68, X1 - 0.68, X1 - 0.60, X1 - 0.16):
            p.drip(x, z, D, r.uniform(0.25, 0.8), O + "iron_r", 0.03)
    for x in (X0 + 0.34, X1 - 0.34):                                      # the rollers it hangs from
        p.box(x - 0.08, x + 0.08, D - 0.02, D + 0.10, Z1, 3.64, O + "iron_b"); p.cyl((x, D - 0.06, 3.68), (x, D + 0.02, 3.68), 0.13, O + "iron", 14)
    p.tube([(X1 - 0.22, D - 0.02, 1.30), (X1 - 0.22, D - 0.13, 1.36), (X1 - 0.22, D - 0.13, 2.02), (X1 - 0.22, D - 0.02, 2.08)], 0.035, O + "iron_b", 8)

# ---------------------------------------------------------------- over the way
with S.part("front", tuck=1) as p:
    p.box(-W, W, F, BACK, HIGH, TOP, O + "tile", bottom=O + "ceil")
    for n in range(0, 12):                                               # one storey of the house after the other, as high as anybody can see
        z = HIGH + 4.6 + n * 2 * STEP
        for x, a, rows in ((-2.0, 1.2, ((0.5, 2), (0, 3), (0.5, 1))), (0.9, 4.9, ((0, 2), (0.5, 2))), (1.0, 2.2, ((0.5, 1), (0, 2))), (-1.9, 5.7, ((0, 2), (0.5, 1)))):
            if z + a < TOP:
                courses(p, x, z + a, F - 0.006, rows)
    for x, z, rows in ((-2.05, HIGH + 3.9, ((0, 2), (0.5, 1))), (1.05, HIGH + 3.2, ((0.5, 1), (0, 2), (0.5, 1)))):
        courses(p, x, z, F - 0.006, rows)
    for x, z, h in ((-1.7, HIGH + 4.4, 0.9), (-1.55, HIGH + 4.4, 1.5), (1.75, HIGH + 4.4, 0.7), (0.4, HIGH + 11.5, 1.2), (-1.9, HIGH + 18.6, 1.3)):
        p.drip(x, z, F, h, "brick_drip")
with S.part("front timbers", tuck=1) as p:
    timber(p, -W - 0.16, W + 0.16, F - 0.20, F + 0.3, HIGH - 0.02, HIGH + 0.56)
    for x in (-1.5, 1.5):                                                # the ends of the beams that carry the house
        p.box(x - 0.17, x + 0.17, F - 0.34, F - 0.2, HIGH + 0.10, HIGH + 0.44, O + "beam_s")
    for n in range(0, 12):
        z = HIGH + 4.4 + n * 2 * STEP
        if z + 0.4 < TOP:
            timber(p, -W - 0.08, W + 0.08, F - 0.12, F + 0.3, z, z + 0.34)
            if z + 4 < TOP:
                paper(p, -0.95, 0.95, z + 1.75, z + 3.35, F, 4, 3)
with S.part("sign") as p:
    way_sign(p, 0.0, HIGH + 1.15, F, "right", 1.18, 0.5, frame=O + "sign_frame")

# ---------------------------------------------------------------- the lantern over the way
x, y, top, high, w = -0.14, 0.45, HIGH - 0.34, 0.92, 0.37
z = top - high
side = [(0.17, 0.09), (0.62, 0.115), (0.84, 0.18), (0.96, 0.28), (1.0, 0.40), (1.0, 0.58), (0.96, 0.70), (0.85, 0.80), (0.64, 0.87), (0.20, 0.91)]
side = [(w * a, z + high * b) for a, b in side]
with S.part("lantern", sun=0, cast=0) as p:
    p.extrude([(x + a, b) for a, b in side] + [(x - a, b) for a, b in side[::-1]], "xz", y, y + 0.02, O + "lantern")
    for a, b, c in ((0.47, top - high * 0.10, top), (0.43, z, z + high * 0.095)):
        p.box(x - w * a, x + w * a, y - 0.03, y + 0.02, b, c, O + "cap")
    p.box(x - 0.02, x + 0.02, y, y + 0.02, top, top + 0.5, O + "cap"); p.box(x - 0.042, x + 0.042, y - 0.02, y + 0.02, z - 0.26, z, O + "tassel")
with S.part("lantern, light in it", sun=0, cast=0, line=0) as p:
    for i, (a, b, c, m) in enumerate(((0.84, 0.345, 0.47, "lantern_b"), (0.70, 0.30, 0.455, "lantern_mid"), (0.53, 0.24, 0.43, "lantern_c"), (0.36, 0.18, 0.41, "lantern_hot"))):
        p.mark([(x + w * a * u, z + high * c + high * b * v) for u, v in circle(0, 0, 1, 28)], y - 0.004 * i, O + m)
with S.part("lantern, ribs", sun=0, cast=0) as p:
    p.poly([(x, y + 0.015, top - 0.04), (x + 0.0008, y + 0.015, top - 0.04), (x, y + 0.015, top - 0.0392)], O + "ribs")
    wide = lambda q: next(a[0] + (b[0] - a[0]) * (q - a[1]) / (b[1] - a[1]) for a, b in zip(side, side[1:]) if a[1] <= q <= b[1])
    for i in range(9):
        q = z + high * (0.165 + 0.67 * i / 8); k = wide(q) - 0.01; d = 0.035 * high * (1 if i > 3 else -1) * abs(i - 4) / 4
        p.wire([(x + k * u, y - 0.03, q + d * (1 - u * u)) for u in (-1, -0.6, -0.2, 0.2, 0.6, 1)], 0.5)
S.shine(x, y + 0.25, z + 0.42, 1.5, O + "glow_red", 0.24)
with S.part("light of the window on the floor", floor=1, line=0, sun=0, cast=0) as p:
    p.poly([(-0.10, -1.2, 0.034), (2.22, -1.2, 0.034), (2.06, BACK - 0.3, 0.034), (0.16, BACK - 0.3, 0.034)], O + "lane_pool")

if __name__ == "__main__":
    S.save()
