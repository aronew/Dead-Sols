"""The roof of the tank house, in the rain. The stand of the water tank is left, its four legs bent, and in its middle a hole. On the next house its
twin still stands. The way in is on the left, the way on is down. REBUILD=1 art/place.sh tank_top"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Matrix, Vector
from parts import smooth
from place_kit import Place, bend, rect
from road_parts import way_sign
from tank_kit import (BAND, BITE, F, HIGH_TANK, HOOPS, LIT, LOW, NEXT, R, RIM, STEEL, STEP, WELL, cut, decal, drop, glow_floor, level, lid, next_house, patches, side, slanted, torn_end, water, weld)

S = Place("tank_top", seed=16, palette="station")
S.wide(22)
S.mirror(1, 21, -1, 12, 12)
EDGE = 7.0                                                                # the back edge of the roof
ROOF = 1.05                                                               # the roof of the next house


# ================================================================== the roof
def roof():
    for way in (1, -1):
        name = "left" if way > 0 else "right"
        with S.part(f"roof, {name}", floor=1) as p:
            torn = BITE[:-1] + [(6.55, 5.6), (6.75, EDGE)]
            p.slab(side(way, [(-0.6, F)] + torn + [(-0.6, EDGE)]), 0, 0.17, top="roof_flake", side="navy", lip=RIM, foot="hall_dark", rim="stone_flake")
            level(p, side(way, smooth([(2.4, 1.2), (3.6, 0.7), (5.2, 1.3), (6.4, 1.1), (6.7, 2.4), (5.6, 3.3), (4.2, 2.9), (2.7, 3.2)], 4)), 0.006, "floor")
            level(p, side(way, smooth([(3.0, 4.4), (4.4, 4.0), (5.6, 4.6), (5.0, 5.6), (3.4, 5.4)], 4)), 0.006, "floor")
        torn_end(S, way, EDGE)
        with S.part(f"parapet, {name}") as p:
            steps = [(6.95, 0.0), (6.95, 0.26), (6.70, 0.26), (6.70, 0.52), (6.40, 0.52), (6.40, 0.78)]
            p.extrude(side(way, [(-2.6, 0.0)] + steps + [(-2.6, 0.78)]), "xz", EDGE, EDGE + 0.34, "wall", side="brick_flake")
            a, b = sorted(q[0] for q in side(way, [(-2.6, 0), (6.32, 0)]))
            p.box(a, b, EDGE - 0.07, EDGE + 0.41, 0.78, 0.92, "coping")
    with S.part("red line", floor=1, line=0) as p:
        p.poly([(-0.6, -1.14, 0.012), (7.70, -1.14, 0.012), (7.70, -0.72, 0.012), (-0.6, -0.72, 0.012)], "hall_red")
    water(S, ((1, 2.6), (-1, 3.6)))


def shaft():
    """The top of the wall behind the hole: broken away, with the sky behind it."""
    top = [(6.6, 0.0), (7.4, 0.0), (7.4, -0.25), (7.9, -0.25), (7.9, -0.50), (8.6, -0.50), (8.6, -0.70), (9.6, -0.70), (9.6, -0.84), (11.6, -0.84), (11.6, -0.70), (12.7, -0.70), (12.7, -0.50), (13.6, -0.50), (13.6, -0.25), (14.6, -0.25), (14.6, 0.0), (15.4, 0.0)]
    with S.part("top of the wall of the staircase", sun=0, line=0) as p:
        p.extrude([(3.0, LOW), (19.0, LOW), (19.0, 0.0)] + top[::-1] + [(3.0, 0.0)], "xz", WELL, WELL + 0.4, "navy_edge", side="brick_flake", back=False, sides=[""] + ["brick_flake"] * (len(top) + 4))
    with S.part("top of the wall of the staircase, its edge", sun=0) as p:
        p.wire([(x, WELL - 0.01, z) for x, z in top], 0.8); p.wire([(x, WELL + 0.4, z + 0.004) for x, z in top], 0.5)
    with S.part("risers, torn off", sun=0) as p:
        y = WELL - 0.20
        p.tube([(8.62, y, LOW), (8.62, y, -0.42)], 0.09, "pipe", 10, cap="hall_dark"); p.tube(bend([(13.38, y, LOW), (13.38, y, -0.52), (13.12, y - 0.10, -0.10)], 0.2), 0.09, "pipe", 10, cap="hall_dark")
    lit, x0 = LIT

    def strips(q):
        out = []
        for (a, z), (b, w) in zip(top, top[1:]):
            if abs(z - w) < 1e-6 and b > a:
                out.append(cut(q, a, b, LOW, z))
        return out
    patches(S, "shade on the top of the wall", lambda way: [c for k in range(-2, 3) for c in strips(slanted(x0 + k * STEP + lit, STEP - lit, LOW, 0.0))], WELL, "hall_shade", 0.02)
    patches(S, "daylight on the top of the wall", lambda way: [c for k in range(-2, 3) for c in strips(slanted(x0 + k * STEP, lit, LOW, 0.0))], WELL)


# ================================================================== what is left of the stand
def stand():
    """Four legs that were bent outwards when the tank went, and the ring it stood on, torn open."""
    legs = (((6.70, 2.9), [(6.70, 2.9, 0.0), (7.35, 2.9, 2.05), (6.95, 2.7, 3.95)]),
            ((6.05, 5.7), [(6.05, 5.7, 0.0), (7.25, 5.6, 2.35), (8.86, 4.95, 4.12)]),
            ((15.25, 2.9), [(15.25, 2.9, 0.0), (14.60, 2.9, 1.75), (14.30, 2.6, 3.10)]),
            ((15.95, 5.7), [(15.95, 5.7, 0.0), (14.55, 5.6, 2.40), (13.55, 5.4, 3.65)]))
    with S.part("legs of the stand") as p:
        for (x, y), path in legs:
            p.box(x - 0.34, x + 0.34, y - 0.30, y + 0.30, 0.0, 0.09, BAND, skip="b")
            p.tube(bend(path, 0.22, 3), 0.17, BAND, 4)
    turn = Matrix.Translation((11.05, 4.35, 3.72)) @ Matrix.Rotation(math.radians(9), 4, "Y") @ Matrix.Rotation(math.radians(30), 4, "X")
    r, h = 2.45, 0.20
    A = [math.radians(-52 + 268 * i / 34) for i in range(35)]
    def q(a, k, z):
        bent = max(0.0, 1 - min(abs(a - A[0]), abs(a - A[-1])) / 0.45) ** 2     # its torn ends hang down
        return tuple(turn @ Vector((k * math.cos(a) * (1 + 0.10 * bent), k * math.sin(a), z - 0.62 * bent)))
    with S.part("ring of the stand, torn") as p:
        e = 0.0004                                                            # its four sides do not share corners, so the ink shows its edges
        for a, b in zip(A, A[1:]):
            for k, (r0, z0, r1, z1) in enumerate(((r, -h, r, h), (r - 0.30, h, r - 0.30, -h), (r, h, r - 0.30, h), (r - 0.30, -h, r, -h))):
                c = [q(a, r0 + e * k, z0), q(b, r0 + e * k, z0), q(b, r1 + e * k, z1), q(a, r1 + e * k, z1)]
                p.face(weld(p, c[:3]), BAND, True); p.face(weld(p, [c[0], c[2], c[3]]), BAND, True)
        for a, s in ((A[0], 1), (A[-1], -1)):
            e = [q(a, r - 0.30, -h), q(a, r, -h), q(a, r, h), q(a, r - 0.30, h)]
            p.poly(e[::s], BAND)


# ================================================================== the sign
def barrier():
    """Boards round the hole, and on them the brightest thing up here: down."""
    y = 2.25
    with S.part("hoarding") as p:
        for x in (4.95, 7.15):
            p.box(x - 0.08, x + 0.08, y + 0.14, y + 0.30, 0.0, 2.95, "wood_dark")
            p.tube([(x, y + 0.26, 2.1), (x - 0.1, y + 1.1, 0.02)], 0.05, "wood_dark", 4)
        for z0, z1, a, b in ((0.42, 0.98, 4.55, 7.62), (1.06, 1.92, 4.62, 7.50), (2.00, 2.72, 4.50, 7.58)):
            p.box(a, b, y - 0.08, y, z0, z1, "navy")
        p.box(4.55, 7.62, y - 0.10, y - 0.08, 0.50, 0.90, "bone", skip="k")
        p.stripes(4.60, 7.57, 0.50, 0.90, y - 0.10, "hazard", 6, 0.40)
    with S.part("sign: down") as p:
        way_sign(p, 6.08, 1.28, y - 0.10, "down", 1.30)
    with S.part("light of the sign on the roof", sun=0, line=0, floor=1) as p:
        glow_floor(p, 5.45, 0.55, 0.004, 2.1, 1.5)


# ================================================================== round about
def twin():
    """The tank on the next house. It still stands, over the hut, and not over the place of the capsule at x 17 (art/blender/capsule.py)."""
    x, y, z, up = 19.6, 15.4, ROOF, 3.3
    b = z + up
    spot = lambda u, a, r=R: (x + r * math.sin(a), y - r * math.cos(a), b + u)
    next_house(S, LOW, ROOF, (-0.9,), 8.6, 33.0)
    with S.part("roof of the next house", fog=0.42, cast=0) as p:
        p.box(8.5, 33.1, NEXT - 0.12, NEXT + 0.4, ROOF - 0.04, ROOF + 0.30, "coping", skip="b"); p.poly([(8.6, NEXT, ROOF), (33, NEXT, ROOF), (33, 22, ROOF), (8.6, 22, ROOF)], "wall")
    with S.part("its twin, stand", fog=0.30, cast=0) as p:
        feet = [(x + s * 2.35, y + t * 2.35) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        tops = [(x + s * 1.55, y + t * 1.55) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for (a, c), (d, e) in zip(feet, tops):
            p.tube([(a, c, z), (d, e, b - 0.3)], 0.19, BAND, 4)
        for i, j in ((0, 1), (1, 2), (3, 0)):
            m = [(feet[k][0] + (tops[k][0] - feet[k][0]) * t, feet[k][1] + (tops[k][1] - feet[k][1]) * t, z + (up - 0.3) * t) for k, t in ((i, 0.12), (j, 0.88), (j, 0.12), (i, 0.88))]
            p.tube(m[:2], 0.05, BAND, 4); p.tube(m[2:], 0.05, BAND, 4)
        p.lathe(x, y, [(R + 0.28, b - 0.42), (R + 0.28, b)], BAND, 36)
    with S.part("its twin", fog=0.30, cast=0) as p:
        p.lathe(x, y, [(R, b), (R, b + HIGH_TANK)], STEEL, 44)
        for u in HOOPS[1:-1]:
            p.lathe(x, y, [(R + 0.04, b + u - 0.13), (R + 0.04, b + u + 0.13)], BAND, 44, caps=False)
        t = b + HIGH_TANK
        lid(p, lambda u, v, w: (x + u, y + v, t + 0.22 + w), 12)
    with S.part("its twin, the painted drop", fog=0.30, cast=0, line=0, sun=0) as p:
        decal(p, spot, drop(5.62, -0.10, 1.9), "navy", 0.05)


def next_roofs():
    """What else stands around, in the mist."""
    with S.part("house on the left", fog=0.46, cast=0) as p:
        p.box(-16, 6.2, 17.0, 24.0, -14, 3.1, "wall", skip="b"); p.box(-16.1, 6.3, 16.9, 17.3, 3.1, 3.5, "coping", skip="b")
        p.box(1.2, 4.6, 18.5, 22.0, 3.1, 5.6, "wall", skip="b"); p.box(1.0, 4.8, 18.3, 22.2, 5.6, 5.85, "coping", skip="b")
    with S.part("aerials", fog=0.05, cast=0) as p:
        for x, y, z, h, bars in ((3.3, EDGE + 0.2, 0.9, 5.6, (5.3, 5.8)), (20.1, 4.9, 3.55, 3.2, (5.9, 6.35))):
            p.tube([(x, y, z), (x, y, z + h)], 0.035, "frame", 6)
            for k in bars:
                p.tube([(x - 0.62, y, k), (x + 0.62, y, k)], 0.022, "frame", 5)
                for i in range(-2, 3):
                    p.tube([(x + 0.28 * i, y - 0.24, k), (x + 0.28 * i, y + 0.24, k)], 0.014, "frame", 4)


def washing():
    """A line with cloths, high up between two poles. They hang there since that day."""
    with S.part("poles of the washing line") as p:
        for x in (2.75, 6.75):
            p.tube([(x, 6.3, 0.0), (x, 6.3, 5.15)], 0.045, "frame", 6)
    with S.part("washing") as p:
        sagging = lambda x: 5.10 - 0.42 * (1 - ((x - 4.75) / 2.0) ** 2)
        p.wire([(2.75 + 0.2 * i, 6.3, sagging(2.75 + 0.2 * i)) for i in range(21)], 0.8)
        for a, b, h, m in ((3.05, 4.05, 1.30, "cloth"), (4.35, 5.05, 0.92, "cloth_b"), (5.35, 6.25, 1.22, "cloth_c")):
            q = [(a, sagging(a)), (b, sagging(b)), (b - 0.05, sagging(b) - h), (b - 0.3, sagging(b) - h + 0.07), ((a + b) / 2, sagging(b) - h - 0.03), (a + 0.05, sagging(a) - h + 0.03)]
            p.mark(q[::-1], 6.3, m, 0.0)


def hut():
    """The way down that everybody else took: its door is shut."""
    x0, x1, y0, y1, z1 = 16.55, 21.5, 3.5, 6.4, 3.30
    with S.part("hut") as p:
        p.box(x0, x1, y0, y1, 0, z1, "plaster", skip="b"); p.box(x0 - 0.22, x1, y0 - 0.26, y1 + 0.1, z1, z1 + 0.22, "roof", skip="b")
        p.box(17.02, 18.42, y0 - 0.07, y0, 0.0, 2.52, "frame", skip="kb"); p.mark(rect(17.14, 18.30, 0.06, 2.40), y0 - 0.07, "navy")
        p.box(18.06, 18.14, y0 - 0.16, y0 - 0.07, 1.02, 1.30, "coping", skip="k")
    with S.part("hut, wear", sun=0, line=0) as p:
        for x, h in ((16.78, 1.5), (18.7, 1.1)):
            p.drip(x, z1, y0, h, "plaster_drip", 0.10)


roof(); shaft(); stand(); barrier(); twin(); next_roofs(); washing(); hut()

if __name__ == "__main__":
    S.save()
