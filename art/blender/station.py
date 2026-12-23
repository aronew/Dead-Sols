"""The station in the rain: the first place of the game. Run by art/place.sh.

The hero runs along y = 0, the platform is at z = 0. The rows of game/rooms/station_01.json are cells; row 17 is z = 0.
"""
import math
import os
import random
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import place_export
from place_kit import ROOT, Place, arc, bend, circle, rect, rounded

S = Place("station", seed=11)


# ================================================================== ground
def platforms():
    with S.part("platform", floor=1) as p:
        p.slab([(-9, -1.5), (41.2, -1.5), (41.2, 4.6), (-9, 4.6)], 0, 0.82)
        p.chips(-8, 40.4, -0.075, -1.5, "edge")
        for y, a, b in ((0.95, -9, 41), (2.5, -9, 41)):                 # joints between the paving slabs
            p.wire([(a, y, 0.004), (b, y, 0.004)], 0.45)
        for x in range(-6, 41, 5):
            p.wire([(x + 0.4, -1.42, 0.004), (x + 0.4, 4.4, 0.004)], 0.35)
    with S.part("below") as p:
        p.box(-9, 41.2, -1.05, 4, -7, -0.82, "under")
        for x in range(-8, 41, 6):
            p.box(x, x + 1.05, -1.3, -1.05, -7, -0.82, "under")
        p.chips(-8, 41, -1.4, -1.05, "under", amount=0.0, seams=False)


# ================================================================== station entrance
def entrance():
    with S.part("pier") as p:
        p.box(-9, 1.5, 0.9, 3, 0, 7, "wall")
        p.box(-9, 1.52, 0.88, 0.9, 1.78, 2.42, "stripe")
        p.box(1.5, 1.52, 0.88, 1.7, 1.78, 2.42, "stripe")
        p.mark(p.blot(0.62, 5.0, 0.5, 1.5, 22), 0.9, "wall_flake")
        p.mark(p.blot(0.35, 3.3, 0.3, 0.75, 16), 0.9, "wall_flake")
        p.mark(p.blot(0.20, 0.75, 0.28, 0.5, 14), 0.9, "wall_flake")
        for x, h in ((0.1, 0.9), (0.2, 0.5), (0.95, 0.35), (0.42, 1.2)):
            p.drip(x, 7, 0.9, h, "wall_drip")
        p.crack(1.1, 1.5, 0.9, 0.6)
    # the glass doors stand at an angle, so you see into the waiting room
    A, B = Vector((1.5, 1.7, 0)), Vector((5.4, 4.4, 0))
    L = (B - A).length
    turn = Matrix.Translation(A) @ Matrix.Rotation(math.atan2(B.y - A.y, B.x - A.x), 4, "Z")
    with S.part("doors", sun=0) as p:
        p.move = turn
        p.box(0, L, 0, 0.4, 5.75, 7.0, "frame")
        p.box(0, L, -0.05, 0.34, 4.18, 4.48, "frame")
        for u in (0, L - 0.2):
            p.box(u, u + 0.2, -0.03, 0.34, 0, 5.75, "frame")
        for k in (1, 2, 3):
            u = L * k / 4
            p.box(u - 0.07, u + 0.07, 0, 0.26, 4.48, 5.75, "frame")
        for u0, u1, y in ((0.2, 1.18, 0.06), (L - 1.15, L - 0.2, 0.06), (L - 1.62, L - 0.72, 0.2)):
            for a, b in ((u0, u0 + 0.1), (u1 - 0.1, u1)):
                p.box(a, b, y, y + 0.1, 0.02, 4.18, "frame")
            for a, b in ((0.02, 0.2), (1.86, 1.98), (4.04, 4.18)):
                p.box(u0 + 0.1, u1 - 0.1, y + 0.01, y + 0.09, a, b, "frame")
        p.box(0, L, -0.02, 0.3, -0.02, 0.03, "frame")
    with S.part("waiting room", sun=0, line=0.8) as p:                   # everything in it stays behind the wall and the doors
        p.extrude([(-9, 2.9), (1.5, 1.74), (5.4, 4.44), (5.4, 5.0), (8.4, 5.0), (8.4, 11), (-9, 11)], "xy", -0.3, 0.012, "warm_floor")
        p.box(-9, 8.4, 11, 11.2, 0, 7, "warm")
        p.box(-9, 8.4, 10.95, 11, 0, 1.75, "warm_deep")
        p.box(-9, 8.4, 10.9, 10.95, 1.70, 1.82, "warm_dark")
        p.box(-9, 8.4, 5.1, 11, 6.5, 6.9, "warm_dark")
        for y in (5.4, 7.2, 9.0):                                        # beams
            p.box(-9, 8.4, y, y + 0.35, 5.95, 6.5, "warm_deep")
        for x in (-5.2, -0.4, 4.0):                                      # strip lights
            p.box(x, x + 3.0, 7.9, 8.3, 6.05, 6.2, "warm_glare")
        for x in (-6.2, 0.35, 5.9):
            p.box(x, x + 0.62, 9.2, 9.82, 0, 6.5, "warm_shade", right="warm_dark", left="warm_dark")
        p.box(-3.9, -0.9, 10.86, 10.95, 2.5, 4.9, "warm_glare")          # a lit time table
        for z in (3.0, 3.4, 3.8, 4.2):
            p.wire([(-3.7, 10.85, z), (-1.1, 10.85, z)], 0.45)
        p.box(1.9, 4.1, 10.86, 10.95, 0.02, 4.4, "warm_deep")            # a door
        p.box(2.0, 4.0, 10.84, 10.86, 0.02, 4.3, "warm_glare")
        p.wire([(3.0, 10.83, 0.02), (3.0, 10.83, 4.3)], 0.6)
    with S.part("bench", sun=0) as p:
        bench(p, -2.9, 1.1, 7.6, "seat")
    with S.part("canopy") as p:
        p.extrude([(-9, -1.5), (4.4, -1.5), (9.4, 4.4), (9.4, 5.2), (-9, 5.2)], "xy", 7.0, 8.15, "ceil", front="roof", side="fascia")
        d = Vector((5.0, 5.9)).normalized()
        for k in (1.7, 3.5, 5.3):                                        # seams of the metal band
            q = Vector((4.4, -1.5)) + d * k
            p.wire([(q.x + 0.01, q.y - 0.01, 7.0), (q.x + 0.01, q.y - 0.01, 8.15)], 0.6)
        for y in (0.6, 2.7):
            p.wire([(-9, y, 6.996), (4.4 + 5.0 * (y + 1.5) / 5.9, y, 6.996)], 0.55)
        for x, y in ((-3.2, -0.55), (0.9, -0.55), (2.7, 1.55), (4.5, 3.6)):
            p.box(x, x + 2.3, y, y + 0.72, 6.9, 7.0, "frame")
            p.box(x + 0.07, x + 2.23, y + 0.07, y + 0.65, 6.88, 6.9, "lamp")
    with S.part("great roof") as p:                                      # a wedge of dark steel hanging over the entrance
        p.extrude([(-9, 8.15), (3.2, 8.15), (4.0, 8.6), (13.6, 14.6), (13.6, 17), (-9, 17)], "xz", -2.6, 5.4, "roof")
        for x in (-4.0, 0.4, 4.6, 8.2):
            z = 8.15 if x < 3.2 else 8.6 + (x - 4.0) * 0.625
            p.wire([(x, -2.61, z), (x, -2.61, 17)], 0.7)
        for y in (0.2, 2.8):
            p.wire([(3.2, y, 8.146), (4.0, y, 8.595), (13.6, y, 14.595)], 0.6)
        p.mark(p.blot(3.7, 9.6, 1.9, 0.75, 26, 0.45), -2.6, "roof_flake")
        p.mark(p.blot(0.0, 11.2, 0.8, 0.6, 18, 0.5), -2.6, "roof_flake")


def bench(p, x0, x1, y, mat):
    n = max(1, round((x1 - x0) / 1.3))
    w = (x1 - x0) / n
    p.box(x0, x1, y - 0.75, y + 0.02, 0.78, 0.98, mat)
    for i in range(n):                                                   # the back leans away
        a, b = x0 + i * w + 0.05, x0 + (i + 1) * w - 0.05
        p.extrude([(y - 0.05, 0.98), (y + 0.35, 2.12), (y + 0.5, 2.12), (y + 0.12, 0.98)], "yz", a, b, mat)
    for x in (x0 + 0.35, (x0 + x1) / 2, x1 - 0.35):
        p.box(x - 0.05, x + 0.05, y - 0.62, y - 0.52, 0, 0.78, "frame")
        p.box(x - 0.05, x + 0.05, y - 0.12, y - 0.02, 0, 0.78, "frame")


def side_wall():
    with S.part("side wall") as p:
        p.box(5.4, 12.6, 4.4, 5.0, 0, 7.3, "wall")
        p.box(5.4, 12.6, 4.38, 4.4, 1.78, 2.42, "stripe")
        for x in (7.1, 9.5):
            p.wire([(x, 4.39, 0), (x, 4.39, 7.3)], 0.45)
        for x, h in ((8.0, 1.5), (8.12, 0.8), (9.75, 0.9), (9.9, 2.1), (10.6, 0.6), (11.4, 1.0), (6.4, 1.1)):
            p.drip(x, 7.0, 4.4, h, "wall_drip")
        p.crack(8.6, 3.4, 4.4, 0.7); p.crack(10.5, 5.8, 4.4, 0.5)
        p.box(5.4, 12.6, 4.3, 4.4, 0, 0.22, "wall")
        p.box(8.4, 12.6, 5.0, 11.4, 0, 7.0, "wall")                       # the building goes back this far
        p.box(-9, 12.6, 5.2, 11.4, 6.95, 7.2, "wall")
    with S.part("pipes") as p:
        for x, top in ((11.7, 7.55), (12.55, 7.45)):
            p.tube(bend([(x, 3.98, 0.1), (x, 3.98, top), (x - 0.15, 5.6, top)], 0.55, 7), 0.27, "pipe", 14)
            for z in (0.12, 1.95, 4.5, 6.35):
                p.cyl((x, 3.98, z - 0.09), (x, 3.98, z + 0.09), 0.34, "flange", 14)
            p.cyl((x, 3.98, 0), (x, 3.98, 0.22), 0.38, "pipe", 14)
        p.tube([(11.18, 4.2, 0), (11.18, 4.2, 7.3)], 0.05, "cable", 6)


# ================================================================== train
def train(x0=13.4, x1=28.2, y=6.0, z0=0.25, z1=4.55, windows=4):
    deep = 2.8
    with S.part("train") as p:
        out = rounded(x0 - 6, x1, z0, z1, 1.25, 9, "c")
        holes = [rounded(a, a + 2.55, 1.86, 3.62, 0.3, 5) for a in (x0 + 0.95 + 3.35 * i for i in range(windows))]
        sides = [None] * len(out)
        p.extrude([out] + holes, "xz", y, y + 0.16, "train", side="train_frame", sides=["train_roof" if i > 0 else None for i in range(len(out) - 1)] + [None])
        inner = rounded(x0 - 5.9, x1 - 1.3, z0 + 0.1, z1 - 0.1, 0.3, 3, "c")
        p.extrude([out, inner], "xz", y + 0.16, y + deep, "train", side="window_shade", sides=["train_roof" if i > 0 else None for i in range(len(out) - 1)] + [None])
        for h in holes:                                                  # rubber frame around the glass
            x, z = (min(q[0] for q in h) + max(q[0] for q in h)) / 2, (min(q[1] for q in h) + max(q[1] for q in h)) / 2
            big = [(x + (q[0] - x) * 1.07, z + (q[1] - z) * 1.10) for q in h]
            p.extrude([big, h], "xz", y - 0.03, y, "train_frame")
        p.box(x0 - 6, x1 - 0.02, y - 0.015, y, 1.02, 1.36, "stripe", skip="k")
        p.wire([(x0 - 6, y - 0.01, 4.05), (x1 - 0.5, y - 0.01, 4.05)], 0.55)
        for x in (x1 - 1.62, x1 - 0.62):
            p.wire([(x, y - 0.02, z0), (x, y - 0.02, 4.46 if x < x1 - 1 else 4.2)], 0.6)
        p.box(x1 - 0.42, x1 - 0.14, y - 0.02, y, 1.75, 3.5, "train_low")
        p.box(x1 - 1.42, x1 - 0.95, y - 0.02, y, 3.3, 3.5, "train_low")
        p.box(x1 - 2.7, x1 - 1.85, y - 0.03, y, 0.35, 0.95, "train_frame")
        for z in (0.45, 0.55, 0.65, 0.75, 0.85):
            p.wire([(x1 - 2.6, y - 0.035, z), (x1 - 1.95, y - 0.035, z)], 0.5)
        for x, h in ((15.1, 0.35), (18.2, 0.2), (21.8, 0.3), (24.9, 0.25), (26.2, 0.5)):
            p.drip(x, 4.05, y, h, "train_drip")
        p.crack(17.0, 0.9, y, 0.35)
    with S.part("train inside", sun=0, line=0.75) as p:
        p.box(x0 - 5.8, x1 - 1.4, y + deep - 0.2, y + deep, z0, z1, "window")
        p.box(x0 - 5.8, x1 - 1.4, y + 0.3, y + deep - 0.2, 3.95, 4.1, "window_shade")
        p.box(x0 - 5.8, x1 - 1.4, y + 1.5, y + 1.6, 3.05, 3.26, "glass_glare")
        p.box(x0 - 5.8, x1 - 1.4, y + 1.5, y + 1.6, 3.42, 3.52, "window_shade")
        for i in range(windows):
            a = x0 + 0.95 + 3.35 * i
            p.box(a + 0.28, a + 0.42, y + 1.9, y + 2.0, z0, 4.0, "window_shade")
            for k in (0.55, 1.95) if i % 2 else (1.75,):                 # straps
                p.wire([(a + k, y + 0.75, 3.7), (a + k, y + 0.75, 3.16)], 1.0)
                q = rounded(a + k - 0.075, a + k + 0.075, 2.90, 3.18, 0.07, 3)
                p.wire([(u, y + 0.75, v) for u, v in q + q[:1]], 1.0)
            for k in (0.5, 1.28):
                p.extrude(rounded(a + k + 0.1 * (i % 2), a + k + 0.68 + 0.1 * (i % 2), 0.6, 2.42, 0.14, 4, "cd"), "xz", y + 0.55, y + 0.95, "seat")
    with S.part("train roof") as p:
        p.extrude(rounded(x0 - 6, 21.6, z1, z1 + 0.44, 0.40, 6, "c"), "xz", y + 0.35, y + 2.0, "train_top")
        for a, b in ((14.4, 16.4), (16.7, 17.9), (18.3, 19.4)):
            n = round((b - a) / 0.4)
            for i in range(n):
                p.box(a + 0.4 * i, a + 0.4 * i + 0.3, y + 0.33, y + 0.35, z1 + 0.12, z1 + 0.31, "train_low")
        for a, b, h in ((22.5, 23.5, 0.42), (24.4, 25.4, 0.24)):
            p.extrude(rounded(a, b, z1, z1 + h, 0.09, 3, "cd"), "xz", y + 0.4, y + 1.6, "train_top")
            p.box(a - 0.06, b + 0.06, y + 0.36, y + 1.6, z1, z1 + 0.14, "train_top")
    with S.part("train skirt") as p:
        p.box(x0 - 6, x1 - 0.05, y + 0.12, y + deep, -0.9, z0, "train_low")
        for x in range(14, 28, 2):
            p.wire([(x, y + 0.11, -0.9), (x, y + 0.11, z0)], 0.5)


def railings():
    with S.part("railing") as p:
        p.railing(13.7, 21.4, 4.15, 0, "rail", 1.62, 1.95, 0.075)


# ================================================================== the way on: gantries, the raised block, the shelter
def gantry(name, x0, x1, z, foot, posts, rail=True, back=1.3):
    """A steel walkway you can jump up through. It has a pale rim, so it reads at a glance."""
    with S.part(name, floor=2) as p:
        p.box(x0, x1, -0.74, back, z - 0.075, z, "deck_lip", top="deck", bottom="deck_low")
        p.box(x0 + 0.02, x1 - 0.02, -0.68, -0.56, z - 0.38, z - 0.075, "deck")
        p.box(x0 + 0.02, x1 - 0.02, back - 0.14, back - 0.02, z - 0.38, z - 0.075, "deck")
        for x in (x0 + 0.02, x1 - 0.14):
            p.box(x, x + 0.12, -0.56, back - 0.14, z - 0.38, z - 0.075, "deck")
        n = round((x1 - x0) / 0.9)
        for i in range(1, n):
            x = x0 + (x1 - x0) * i / n
            p.box(x - 0.04, x + 0.04, -0.56, back - 0.14, z - 0.26, z - 0.075, "deck_low")
        p.bolts([(x0 + 0.25 + (x1 - x0 - 0.5) * i / n, z - 0.23) for i in range(n + 1)], -0.68, 0.035, 0.4)
        for x, h in ((x0 + 0.9, 0.2), (x1 - 1.3, 0.26)):
            p.drip(x, z - 0.075, -0.68, h, "deck_drip", 0.03)
    with S.part(name + " legs") as p:
        y = back - 0.42
        for x in posts:
            p.box(x - 0.12, x + 0.12, y, y + 0.24, foot, z - 0.38, "deck")
            p.box(x - 0.26, x + 0.26, y - 0.13, y + 0.37, foot, foot + 0.1, "deck")
            for s in (-1, 1):
                q = x + s * 0.95
                if x0 + 0.1 < q < x1 - 0.1:
                    p.extrude([(x + s * 0.1, z - 1.45), (x + s * 0.1, z - 1.22), (q - s * 0.08, z - 0.38), (q + s * 0.12, z - 0.38)], "xz", y + 0.06, y + 0.18, "deck")
        if rail:
            p.railing(x0 + 0.12, x1 - 0.12, back - 0.1, z, "rail", 1.15, 1.5, 0.045)


def number(p, x, z, y, k, mat, w=0.09):
    """A drawn 3, for platform 3."""
    pts = [Vector(q) for q in ((0, 1), (0.62, 1), (0.28, 0.58), (0.5, 0.58), (0.66, 0.42), (0.66, 0.18), (0.5, 0.0), (0.18, 0.0), (0.0, 0.16))]
    way = [(b - a).normalized() for a, b in zip(pts, pts[1:])]
    side = [Vector((-u.y, u.x)) for u in way]
    left, right = [], []
    for i, q in enumerate(pts):                       # one outline round the whole stroke, so no joint shows
        a, b = side[max(i - 1, 0)], side[min(i, len(side) - 1)]
        m = (a + b).normalized()
        m *= min(1.0 / max(m.dot(b), 0.1), 2.0) * w * 0.5 / k
        left.append(q + m)
        right.append(q - m)
    p.mark([(x + k * q.x, z + k * q.y) for q in left + right[::-1]], y, mat)


def arrow(p, x, z, y, k, mat):
    p.mark([(x, z + 0.06 * k), (x + 0.6 * k, z + 0.06 * k), (x + 0.6 * k, z - 0.06 * k), (x, z - 0.06 * k)], y, mat)
    p.mark([(x + 0.52 * k, z + 0.26 * k), (x + 0.92 * k, z), (x + 0.52 * k, z - 0.26 * k)], y, mat)


def first_steps():
    gantry("gantry", 13, 19, 4, 0, (14.2, 17.8))
    with S.part("platform sign") as p:
        for x in (15.0, 17.0):
            p.box(x - 0.03, x + 0.03, 0.32, 0.38, 3.35, 3.7, "deck")
        p.box(14.6, 17.4, 0.25, 0.45, 2.72, 3.36, "sign", left="deck", right="deck", top="deck", bottom="deck")
        p.mark(rect(14.6, 15.32, 2.72, 3.36), 0.25, "stripe")
        number(p, 14.82, 2.86, 0.243, 0.36, "sign", 0.075)
        arrow(p, 15.62, 3.04, 0.25, 0.62, "sign_ink")
        for i, w in enumerate((0.72, 0.5)):
            p.mark(rect(16.42, 16.42 + w, 3.1 - 0.17 * i, 3.18 - 0.17 * i), 0.25, "sign_ink")
    with S.part("block", floor=1) as p:
        p.slab([(22.34, -1.05), (30, -1.05), (30, 4.6), (22, 4.6), (22, -0.7)], 2, 0.56, bevel=0.07)
        p.stripes(22.62, 23.62, 1.50, 1.90, -1.05, "hazard", 2, 0.5)
        p.chips(24.0, 29.9, 1.93, -1.05, "edge", deep=0.36)
        for x in (24.9, 27.5):
            p.wire([(x, -1.0, 2.004), (x, 4.4, 2.004)], 0.35)
        p.wire([(22.1, 1.2, 2.004), (29.9, 1.2, 2.004)], 0.4)
    with S.part("block body") as p:
        p.box(22.5, 29.62, -0.62, 4.4, 0, 1.44, "under")
        for x in (23.9, 25.4, 26.9, 28.4):
            p.wire([(x, -0.63, 0), (x, -0.63, 1.44)], 0.5)
        for x in (24.6, 24.75, 27.9, 28.0):
            p.drip(x, 1.44, -0.62, S.rng.uniform(0.3, 0.9), "under_drip")
        p.box(25.75, 26.6, -0.66, -0.62, 0.42, 1.0, "deck_low")
        for z in (0.52, 0.62, 0.72, 0.82, 0.92):
            p.wire([(25.82, -0.67, z), (26.53, -0.67, z)], 0.5)
    with S.part("block rail") as p:
        p.railing(22.4, 29.6, 4.1, 2, "rail", 1.5, 1.9, 0.07)
    gantry("lookout", 23, 29, 6, 2, (24.0, 28.0))
    with S.part("speaker") as p:                                        # a loudspeaker and a cable on the lookout
        p.box(28.05, 28.2, 0.9, 1.05, 6, 9.1, "deck")
        p.cyl((28.05, 0.98, 8.75), (27.45, 0.98, 8.62), 0.12, "sign", 14, 0.36, cap="deck_low")
        p.box(27.98, 28.4, 0.86, 1.1, 8.55, 8.95, "sign")
        p.tube([(28.28, 0.98, 6.0), (28.28, 0.98, 8.6)], 0.025, "cable", 5)


def shelter():
    """A little glass waiting shelter. Its roof is the next step up."""
    with S.part("shelter roof", floor=2) as p:
        p.slab([(33, -0.85), (39, -0.85), (39, 2.9), (33, 2.9)], 4, 0.30, top="roof", side="fascia", lip="deck_lip", bevel=0.06, foot="ceil")
        for x in (34.5, 36.0, 37.5):
            p.wire([(x, -0.855, 3.7), (x, -0.855, 3.94)], 0.5)
        for x in (33.9, 36.5):
            p.box(x, x + 1.6, 0.6, 1.15, 3.64, 3.7, "lamp", front="frame", back="frame", left="frame", right="frame")
    with S.part("shelter") as p:
        for x in (33.35, 36.0, 38.65):
            p.box(x - 0.09, x + 0.09, 2.3, 2.48, 0, 3.7, "frame")
        for z in (0.32, 1.9, 3.5):
            p.box(33.44, 38.56, 2.34, 2.44, z, z + 0.09, "frame")
        for x in (33.35, 38.65):                                          # side panes
            p.box(x - 0.05, x + 0.05, 1.05, 1.15, 0, 3.7, "frame")
            for z in (0.32, 1.9):
                p.box(x - 0.04, x + 0.04, 1.15, 2.3, z, z + 0.09, "frame")
        p.extrude(rect(33.7, 34.85, 0.75, 2.75), "xz", 2.26, 2.33, "sign", side="frame")
        p.mark(circle(34.27, 2.0, 0.36, 28), 2.26, "stripe")                   # a poster: red sun over three lines
        for i, w in enumerate((0.85, 0.6, 0.72)):
            p.mark(rect(33.86, 33.86 + w, 1.3 - 0.16 * i, 1.36 - 0.16 * i), 2.26, "sign_ink")
        p.wire([(37.3, 2.33, 3.3), (37.75, 2.33, 2.7)], 0.5); p.wire([(37.55, 2.33, 3.35), (38.2, 2.33, 2.5)], 0.5)
    with S.part("shelter bench") as p:
        bench(p, 35.4, 38.3, 1.95, "seat_out")
    with S.part("vending machine") as p:
        x0, x1, y0, y1, h = 31.35, 32.6, 1.5, 2.45, 2.55
        p.box(x0, x1, y0, y1, 0.08, h, "vend")
        p.box(x0 + 0.05, x1 - 0.05, y0 + 0.05, y1, 0, 0.08, "frame")
        p.mark(rect(x0 + 0.1, x1 - 0.1, 1.18, 2.42), y0, "vend_glow")
        for r in range(3):
            z = 1.98 - 0.36 * r
            p.wire([(x0 + 0.1, y0 - 0.01, z - 0.04), (x1 - 0.1, y0 - 0.01, z - 0.04)], 0.5)
            for i in range(6):
                q = x0 + 0.2 + 0.155 * i
                k = ("stripe", "vend_a", "vend_b", "sign_ink")[(i * 2 + r * 3 + i // 3) % 4]
                p.mark(rounded(q, q + 0.10, z, z + 0.27, 0.03, 2, "cd"), y0, k, 0.009)
        p.mark(rect(x0 + 0.1, x0 + 0.72, 0.3, 0.62), y0, "vend_low")
        p.mark(rect(x1 - 0.3, x1 - 0.14, 0.72, 1.0), y0, "vend_low")
        p.wire([(x0 + 0.1, y0 - 0.01, 1.1), (x1 - 0.1, y0 - 0.01, 1.1)], 0.6)
    with S.part("bin") as p:
        p.cyl((39.75, 1.9, 0), (39.75, 1.9, 0.92), 0.27, "deck", 16)
        p.cyl((39.75, 1.9, 0.92), (39.75, 1.9, 1.04), 0.31, "deck_lip", 16)


def catenary():
    """Masts and wires of the railway."""
    with S.part("masts", line=0.9) as p:
        for x in (17.5, 31.0, 44.6):
            p.box(x - 0.16, x + 0.16, 9.6, 9.92, -8, 11.4, "deck")
            p.box(x - 0.07, x + 0.07, 7.0, 9.6, 10.15, 10.3, "deck")
            p.tube([(x, 9.6, 8.9), (x, 7.3, 10.15)], 0.05, "deck", 6)
            p.cyl((x, 7.4, 9.75), (x, 7.4, 10.15), 0.09, "flange", 8)
        for x in range(-12, 45):                                          # carrier wire: it sags between the masts
            s = lambda q: 9.75 - 0.42 * (1 - (((q - 17.5) / 6.75) % 2 - 1) ** 2)
            p.wire([(x, 7.4, s(x)), (x + 1, 7.4, s(x + 1))], 0.7)
            if x % 2 == 0:
                p.wire([(x, 7.4, s(x)), (x, 7.4, 8.35)], 0.35)
        p.wire([(-12, 7.4, 8.35), (45, 7.4, 8.35)], 0.8)
    with S.part("pantograph") as p:
        for y in (6.9, 7.9):
            p.tube([(20.3, y, 5.0), (19.3, y, 6.6), (20.4, y, 8.2)], 0.045, "deck", 6)
        for z, x in ((6.6, 19.3), (8.2, 20.4)):
            p.tube([(x, 6.6, z), (x, 8.2, z)], 0.045, "deck", 6)
        p.box(20.15, 20.65, 6.5, 8.3, 8.22, 8.3, "deck")
        p.box(19.4, 20.9, 6.7, 8.1, 4.9, 5.1, "train_low")


# ================================================================== the laboratory, cut open
def lab():
    X0, X1, Z0, Z1, Y = 44.0, 58.0, 3.0, 12.0, 3.4
    with S.part("lab step", floor=1) as p:
        p.slab([(41, -1.5), (44.4, -1.5), (44.4, 4.6), (41, 4.6)], 1, 0.62)
        p.chips(41.2, 44, 0.925, -1.5, "edge", deep=0.4)
        p.stripes(41.25, 42.0, 0.46, 0.84, -1.5, "hazard", 2, 0.5)
    with S.part("below the lab") as p:
        p.box(41.25, 44.4, -1.05, 4, -7, 0.38, "under")
        p.box(44.15, 58.4, -0.95, 3.4, -7, 2.3, "under")
        for x in (47.4, 50.8, 54.2):
            p.box(x, x + 0.9, -1.15, -0.95, -7, 2.3, "under")
        for x in (45.4, 46.3, 49.0, 52.6, 56.2):
            p.drip(x, 2.3, -0.95, S.rng.uniform(0.4, 1.4), "under_drip")
        p.tube(bend([(48.9, -1.12, -7), (48.9, -1.12, 1.6), (50.4, -1.12, 1.6), (50.4, -1.12, 2.3)], 0.3), 0.12, "pipe", 8)
    with S.part("lab floor", floor=1) as p:
        p.slab([(44, -1.3), (56.2, -1.3), (56.2, Y), (44, Y)], 3, 0.72, top="lab_floor", side="lab_edge", lip="lab_lip")
        p.chips(44.3, 56, 2.925, -1.3, "lab_edge", deep=0.5)
        for y in (-0.35, 0.65, 1.7, 2.7):
            p.wire([(44, y, 3.004), (56, y, 3.004)], 0.4)
        for i in range(9):
            p.wire([(44.9 + 1.4 * i, -1.22, 3.004), (44.9 + 1.4 * i, 3.2, 3.004)], 0.35)
        for x, y in ((47.5, 1.2), (52.0, 0.2), (54.3, 2.2)):
            p.poly([(q[0], y + (q[1] - y) * 0.9, 3.003) for q in p.blot(x, y, 0.7, 0.22, 12)], "lab_floor_worn")
    with S.part("lab steps", floor=1) as p:
        p.slab([(56, -1.3), (58.3, -1.3), (58.3, Y), (56, Y)], 4, 1.05, top="lab_floor", side="lab_stripe", lip="lab_lip")
        p.stripes(56.18, 57.65, 3.12, 3.78, -1.3, "bone", 3, 0.42)
        p.box(56.0, 58.2, -1.2, Y, 2.3, 2.95, "lab_edge")
    c = (50.9, 8.0)
    with S.part("lab wall") as p:
        hole = circle(*c, 2.55, 56)
        p.extrude([rect(X0 + 0.9, X1 + 0.5, Z0, Z1), hole], "xz", Y, Y + 0.45, "lab_wall", side="lab_side")
        for x in (46.5, 48.05, 53.8, 55.3, 56.9):
            p.wire([(x, Y - 0.006, 3.35), (x, Y - 0.006, 12)], 0.5)
        for a, b in ((44.9, 48.1), (53.75, 58.5)):
            p.wire([(a, Y - 0.006, 9.75), (b, Y - 0.006, 9.75)], 0.45)
        p.box(X0 + 0.9, X1 + 0.5, Y - 0.015, Y, 4.12, 4.62, "lab_stripe", skip="k")
        p.box(X0 + 0.9, 56, Y - 0.26, Y, 3, 3.36, "sill")
        for x in (47.0, 48.6, 50.2, 51.8, 53.4, 55.0):
            p.wire([(x, Y - 0.265, 3), (x, Y - 0.265, 3.36)], 0.45)
        for x in (47.25, 54.2):
            p.box(x, x + 0.95, Y - 0.05, Y, 3.52, 3.95, "vent")
            for i in range(6):
                p.wire([(x + 0.13 + 0.138 * i, Y - 0.055, 3.58), (x + 0.13 + 0.138 * i, Y - 0.055, 3.89)], 0.55)
        for x, z, h in ((46.9, 11.9, 1.6), (47.06, 11.9, 0.8), (54.6, 11.9, 1.1), (56.2, 11.9, 2.0), (56.35, 11.9, 0.9), (45.6, 11.9, 0.7)):
            p.drip(x, z, Y, h, "lab_drip", 0.03)
        p.crack(57.4, 7.6, Y, 0.9); p.crack(47.3, 6.4, Y, 0.6)
        p.mark(p.blot(57.9, 5.3, 0.42, 0.75, 16), Y, "lab_flake"); p.mark(p.blot(45.4, 9.1, 0.4, 0.8, 16), Y, "lab_flake")
    with S.part("lab window") as p:
        p.extrude([circle(*c, 3.02, 56), circle(*c, 2.48, 56)], "xz", Y - 0.2, Y + 0.02, "ring", side="ring_side")
        for i in range(16):
            a = math.radians(11 + 22.5 * i)
            p.wire([(c[0] + r * math.cos(a), Y - 0.207, c[1] + r * math.sin(a)) for r in (2.48, 3.02)], 0.6)
        p.bolts([(c[0] + 2.75 * math.cos(math.radians(22.5 * i)), c[1] + 2.75 * math.sin(math.radians(22.5 * i))) for i in range(16)], Y - 0.2, 0.05, 0.5)
        p.extrude(circle(*c, 2.6, 56), "xz", Y + 0.42, Y + 0.5, "lab_win")
        for x in (-0.95, 0.95):
            h = math.sqrt(2.5 ** 2 - x * x)
            p.box(c[0] + x - 0.05, c[0] + x + 0.05, Y + 0.3, Y + 0.42, c[1] - h, c[1] + h, "lab_win_dark")
        h = math.sqrt(2.5 ** 2 - 0.7 ** 2)
        p.box(c[0] - h, c[0] + h, Y + 0.32, Y + 0.42, c[1] + 0.7, c[1] + 0.8, "lab_win_dark")
        cut = lambda pts: [q for q in pts]
        p.mark(cut([(c[0] - 2.1, c[1] - 1.0), (c[0] - 1.6, c[1] - 1.7), (c[0] + 1.2, c[1] + 2.05), (c[0] + 0.45, c[1] + 2.3)]), Y + 0.42, "lab_win_light")
        p.mark(cut([(c[0] - 1.2, c[1] - 1.95), (c[0] - 0.95, c[1] - 2.1), (c[0] + 1.95, c[1] + 1.35), (c[0] + 1.7, c[1] + 1.65)]), Y + 0.42, "lab_win_light")
    with S.part("lab bed", floor=2) as p:                                # hangs from the ceiling: you can jump up through it
        p.extrude(rounded(48.05, 53.95, 6.70, 7.0, 0.13, 4), "xz", -0.68, 0.98, "bone")
        p.box(48.0, 54.0, -0.72, 1.02, 6.52, 6.70, "bed_frame")
        for x in (49.5, 52.2):
            p.box(x, x + 0.26, -0.70, 1.0, 6.69, 7.012, "bed_strap")
        for x in (48.35, 50.95, 53.55):
            p.box(x - 0.07, x + 0.07, -0.55, 0.85, 6.36, 6.52, "bed_frame")
    with S.part("bed rods", line=0.8) as p:
        for x in (48.12, 53.88):
            for y in (-0.62, 0.92):
                p.tube([(x, y, 6.6), (x, y, 12)], 0.035, "bed_frame", 6)
                p.box(x - 0.09, x + 0.09, y - 0.09, y + 0.09, 6.48, 6.78, "bed_frame")
    with S.part("lab ceiling") as p:
        p.box(43.5, 59.3, -1.4, Y + 0.45, Z1, 14, "lab_frame", bottom="lab_deep")
        p.box(43.4, 59.4, -1.55, Y + 0.5, 13.75, 14.05, "lab_frame")
        p.box(43.5, 59.3, -1.46, -1.4, Z1, Z1 + 0.26, "lab_frame")
        for i in range(7):                                               # bolted plates
            a = 43.7 + 2.22 * i
            r = rect(a, a + 2.0, 12.42, 13.6)
            p.wire([(q[0], -1.407, q[1]) for q in r + r[:1]], 0.55)
            p.bolts([(a + 0.16, 12.58), (a + 1.84, 12.58), (a + 0.16, 13.44), (a + 1.84, 13.44)], -1.4, 0.05, 0.5)
        p.extrude([(43.5, 12.0), (43.5, 9.9), (44.05, 9.9), (45.9, 11.75), (45.9, 12.0)], "xz", -1.4, -1.0, "lab_frame")
        p.bolts([(43.8, 10.4), (43.8, 11.6), (45.1, 11.72)], -1.4, 0.05, 0.5)
        p.mark(p.blot(49.6, 13.2, 0.8, 0.4, 16), -1.4, "roof_flake"); p.mark(p.blot(56.9, 12.75, 0.5, 0.35, 14), -1.4, "roof_flake")
        p.box(43.7, 44.9, 1.9, Y + 0.45, Z0, Z1, "lab_frame")
        p.wire([(43.695, 2.5, Z0), (43.695, 2.5, Z1)], 0.5)
        p.bolts([(44.3, z) for z in (3.5, 5.6, 7.7, 9.8, 11.5)], 1.9, 0.06, 0.5)
    with S.part("lab roof") as p:                                        # what stands on top of it
        p.box(46.0, 48.6, 0.4, 2.6, 14.05, 15.1, "deck"); p.box(45.9, 48.7, 0.3, 2.7, 15.1, 15.25, "deck")
        for i in range(5):
            p.box(46.3 + 0.42 * i, 46.6 + 0.42 * i, 0.37, 0.4, 14.35, 14.85, "deck_low")
        p.cyl((51.4, 1.6, 14.05), (51.4, 1.6, 15.6), 0.62, "deck", 20); p.cyl((51.4, 1.6, 15.6), (51.4, 1.6, 15.8), 0.72, "deck", 20)
        p.box(54.2, 54.34, 1.5, 1.64, 14, 20.5, "deck")
        for z in (17.2, 18.4, 19.6):
            p.box(53.6, 54.94, 1.54, 1.6, z, z + 0.07, "deck")
    with S.part("lab pipes") as p:
        p.tube([(44.9, 2.7, 11.45), (58.6, 2.7, 11.45)], 0.21, "pipe", 12)
        for x in (46.2, 49.9, 53.6, 57.3):
            p.cyl((x - 0.08, 2.7, 11.45), (x + 0.08, 2.7, 11.45), 0.27, "flange", 12)
        p.tube([(44.9, 3.1, 10.95), (58.6, 3.1, 10.95)], 0.09, "pipe", 8)
    with S.part("monitor") as p:
        x0, x1, z0, z1 = 45.55, 47.15, 6.95, 8.25
        p.extrude(rounded(x0, x1, z0, z1, 0.1, 3), "xz", 2.35, 3.1, "crt")
        p.extrude(rounded(x0 + 0.13, x1 - 0.42, z0 + 0.2, z1 - 0.14, 0.12, 4), "xz", 2.31, 2.35, "crt_dark")
        p.mark(rounded(x0 + 0.21, x1 - 0.50, z0 + 0.28, z1 - 0.22, 0.09, 4), 2.31, "crt_glow")
        wave = [(x0 + 0.27 + 0.1 * i, 7.6 + v) for i, v in enumerate((0, 0, 0.02, -0.12, 0.3, -0.2, 0.05, 0, 0))]
        p.wire([(a, 2.29, b) for a, b in wave], 0.9)
        for z in (7.9, 7.58):
            p.cyl((x1 - 0.2, 2.35, z), (x1 - 0.2, 2.29, z), 0.075, "stripe", 12)
        for z in (7.3, 7.2, 7.1):
            p.wire([(x1 - 0.34, 2.34, z), (x1 - 0.1, 2.34, z)], 0.5)
        p.box(46.1, 46.6, 3.0, Y, 6.7, 6.95, "deck"); p.box(45.7, 47.0, 2.5, Y, 6.82, 6.95, "deck")
        p.tube(bend([(46.9, 3.0, 8.2), (46.9, 3.0, 9.0), (47.4, 3.2, 9.6), (47.4, 3.2, 11.2)], 0.4), 0.045, "cable", 6)
    with S.part("robot arm") as p:
        y = 2.25
        p.box(55.45, 56.75, 2.75, Y, 8.95, 10.45, "bone"); p.box(55.35, 56.85, 3.15, Y, 8.85, 10.55, "crt")
        p.bolts([(55.6, 9.1), (56.6, 9.1), (55.6, 10.3), (56.6, 10.3)], 2.75, 0.05, 0.5)
        joints = [(55.95, 9.75), (54.75, 8.55), (55.15, 7.0), (54.55, 6.3)]
        p.cyl((55.95, 2.75, 9.75), (55.95, y - 0.2, 9.75), 0.36, "bone", 20)
        for (a, b), (c_, d), r, r2 in ((joints[0], joints[1], 0.25, 0.2), (joints[1], joints[2], 0.19, 0.15)):
            p.cyl((a, y, b), (c_, y, d), r, "bone", 16, r2)
        for (a, b), r in ((joints[1], 0.30), (joints[2], 0.23)):
            p.cyl((a, y + 0.24, b), (a, y - 0.24, b), r, "crt", 20); p.cyl((a, y - 0.24, b), (a, y - 0.28, b), r * 0.55, "bed_frame", 16)
        p.cyl((55.15, y, 7.0), (54.62, y, 6.42), 0.1, "bed_frame", 10)
        p.cyl((54.72, y, 6.55), (54.28, y, 6.05), 0.2, "bone", 18, 0.52, cap="lamp")
        p.tube(bend([(56.1, y + 0.3, 9.9), (55.0, y + 0.35, 9.3), (54.4, y + 0.3, 8.3), (54.8, y + 0.3, 7.2)], 0.5), 0.035, "cable", 6)
    with S.part("wall lamp", sun=0) as p:
        p.box(57.05, 57.75, 3.2, Y, 9.35, 10.35, "deck")
        p.extrude(rounded(57.15, 57.65, 9.45, 10.25, 0.22, 5), "xz", 2.98, 3.2, "lamp")
        for x in (57.28, 57.52):
            p.wire([(x, 2.97, 9.47), (x, 2.97, 10.23)], 0.9)
        for z in (9.7, 10.0):
            p.wire([(57.15, 2.97, z), (57.65, 2.97, z)], 0.9)
    gantry("lab ledge", 40, 45, 8, 1, (43.2,), rail=False)
    with S.part("ledge stays") as p:
        for x in (40.6,):
            p.tube([(x, 1.1, 8), (44.0, 2.2, 11.2)], 0.035, "deck", 6)


# ================================================================== the terrace with the great clock
CLOCK = (65.0, 10.35, 2.75)                              # where its middle is, and its radius; the hands are drawn by the game


def terrace():
    with S.part("terrace", floor=1) as p:
        p.slab([(58.3, -1.5), (84, -1.5), (84, 5.4), (58, 5.4), (58, -1.2)], 6, 0.82)
        p.stripes(58.55, 60.0, 5.32, 5.86, -1.5, "hazard", 3, 0.5)
        p.chips(60.4, 83, 5.925, -1.5, "edge")
        for y, a, b in ((0.95, 58, 84), (2.5, 58, 84)):
            p.wire([(a, y, 6.004), (b, y, 6.004)], 0.45)
        for x in range(60, 84, 5):
            p.wire([(x + 0.4, -1.42, 6.004), (x + 0.4, 5.2, 6.004)], 0.35)
    with S.part("below the terrace") as p:
        p.box(58.4, 84, -1.05, 5, -7, 5.18, "under")
        for x in range(60, 84, 6):
            p.box(x, x + 1.05, -1.3, -1.05, -7, 5.18, "under")
        for _ in range(16):
            p.drip(S.rng.uniform(58.8, 82), 5.18, -1.05, S.rng.uniform(0.4, 1.6), "under_drip")
        p.box(57.985, 58.0, -1.2, 3.4, 4.02, 5.1, "lab_stripe")
    cx, cz, R = CLOCK
    with S.part("clock wall") as p:
        p.extrude([rect(60.9, 90, 6, 14.2), circle(cx, cz, R + 0.05, 64)], "xz", 4.4, 5.2, "wall", side="ring_side")
        p.box(60.9, 90, 4.385, 4.4, 6.0, 6.3, "wall", skip="k")
        p.box(60.9, 61.35, 4.385, 4.4, 7.62, 8.22, "stripe", skip="k")
        p.box(68.65, 90, 4.385, 4.4, 7.62, 8.22, "stripe", skip="k")
        for x in (61.35, 68.65, 72.3):
            p.wire([(x, 4.38, 6), (x, 4.38, 14.2)], 0.45)
        for x, h in ((61.9, 1.4), (62.05, 0.7), (63.9, 0.35), (66.2, 0.5), (68.3, 1.9), (68.42, 0.8), (70.0, 1.1)):
            p.drip(x, 13.9, 4.4, h, "wall_drip")
        p.crack(62.2, 7.4, 4.4, 0.7); p.crack(69.4, 9.7, 4.4, 0.6)
        p.mark(p.blot(61.7, 12.6, 0.45, 0.9, 18), 4.4, "wall_flake"); p.mark(p.blot(68.1, 7.0, 0.3, 0.5, 14), 4.4, "wall_flake")
    with S.part("clock ring") as p:
        p.extrude([circle(cx, cz, R + 0.55, 72), circle(cx, cz, R, 72)], "xz", 4.05, 4.45, "ring", side="ring_side")
        for i in range(24):
            a = math.radians(7.5 + 15 * i)
            p.wire([(cx + r * math.cos(a), 4.043, cz + r * math.sin(a)) for r in (R, R + 0.55)], 0.55)
        p.bolts([(cx + (R + 0.28) * math.cos(math.radians(15 * i)), cz + (R + 0.28) * math.sin(math.radians(15 * i))) for i in range(24)], 4.05, 0.05, 0.5)
    with S.part("clock face", sun=0) as p:
        p.extrude(circle(cx, cz, R + 0.06, 72), "xz", 4.62, 4.9, "clock")
        for i in range(60):
            a, big = math.radians(6 * i), i % 5 == 0
            r0, r1, w = (R * 0.72, R * 0.92, 0.075 if i % 15 else 0.13) if big else (R * 0.875, R * 0.92, 0.018)
            c, s = math.cos(a), math.sin(a)
            p.mark([(cx + r0 * c + w * s, cz + r0 * s - w * c), (cx + r1 * c + w * s, cz + r1 * s - w * c), (cx + r1 * c - w * s, cz + r1 * s + w * c), (cx + r0 * c - w * s, cz + r0 * s + w * c)], 4.62, "clock_ink")
        q = circle(cx, cz, R * 0.955, 72)
        p.wire([(a, 4.612, b) for a, b in q + q[:1]], 0.6)
        q = circle(cx, cz, R * 0.30, 48)
        p.wire([(a, 4.612, b) for a, b in q + q[:1]], 0.5)
    with S.part("clock desk") as p:                                      # where you turn it
        p.extrude([(1.35, 6), (1.35, 6.86), (1.95, 7.2), (2.15, 7.2), (2.15, 6)], "yz", 64.45, 65.55, "crt")
        p.box(64.35, 65.65, 1.3, 2.2, 6, 6.12, "deck")
        p.box(64.6, 65.4, 1.335, 1.35, 6.24, 6.62, "deck_low")
        p.cyl((64.8, 1.6, 7.0), (64.8, 1.53, 7.12), 0.09, "stripe", 12); p.cyl((65.06, 1.6, 7.0), (65.06, 1.53, 7.12), 0.06, "lamp", 12)
        p.tube([(65.36, 1.66, 7.0), (65.44, 1.40, 7.62)], 0.032, "deck", 6); p.cyl((65.43, 1.42, 7.56), (65.45, 1.36, 7.72), 0.075, "stripe", 10)
    with S.part("terrace roof") as p:
        p.extrude([(61, 14.0), (84, 14.0), (84, 23), (50.6, 23), (50.6, 20.4), (59.6, 14.5)], "xz", -2.6, 6.4, "roof")
        for x in (56.4, 60.2, 64.6, 69.0, 73.4):
            z = 14.0 if x > 61 else 14.5 + (59.6 - x) * 0.655 if x < 59.6 else 14.25
            p.wire([(x, -2.61, z), (x, -2.61, 23)], 0.7)
        for y in (0.2, 2.8):
            p.wire([(61, y, 13.996), (59.6, y, 14.495), (50.6, y, 20.395)], 0.6)
        p.mark(p.blot(62.2, 15.9, 1.9, 0.75, 26, 0.45), -2.6, "roof_flake")
    with S.part("terrace lights") as p:
        for x in (62.2, 66.0):
            p.box(x, x + 2.3, 0.2, 0.95, 13.9, 14.0, "frame")
            p.box(x + 0.07, x + 2.23, 0.27, 0.88, 13.88, 13.9, "lamp")
    with S.part("way out") as p:
        p.box(70, 84, -1.5, 3.0, 10, 14.2, "wall")
        p.box(69.97, 70, -1.5, 3.0, 10, 10.35, "hazard")
        p.stripes(70.3, 73.0, 10.0, 10.42, -1.5, "hazard", 5, 0.6)
        for x, h in ((70.6, 1.2), (71.4, 0.5), (71.52, 0.9)):
            p.drip(x, 13.9, -1.5, h, "wall_drip")
        p.wire([(71.2, -1.506, 10.42), (71.2, -1.506, 14)], 0.45)
        p.box(70.35, 71.6, -1.62, -1.5, 11.5, 12.1, "deck"); p.mark(rect(70.42, 71.53, 11.56, 12.04), -1.62, "vend_glow")
        arrow(p, 70.62, 11.8, -1.62, 0.8, "stripe")
        p.box(73.0, 84, 0.9, 3, 6, 10, "wall"); p.box(72.985, 84, 0.885, 0.9, 7.62, 8.22, "stripe")
    with S.part("terrace railing") as p:
        p.railing(58.4, 60.7, 5.0, 6, "rail", 1.5, 1.2, 0.07)


def maple():
    """The one red thing that grows here."""
    r = S.rng
    with S.part("maple trunk") as p:
        p.box(58.75, 60.35, 2.7, 4.2, 6, 6.55, "edge"); p.box(58.66, 60.44, 2.62, 4.28, 6.42, 6.62, "lip", bottom="edge")
        p.tube(bend([(59.5, 3.4, 6.5), (59.62, 3.4, 7.7), (59.2, 3.4, 8.7), (59.45, 3.4, 9.8)], 0.7), 0.13, "trunk", 10, r2=0.07)
        for q in ([(59.3, 3.4, 8.5), (58.6, 3.3, 9.2), (58.0, 3.2, 10.0)], [(59.35, 3.4, 9.0), (60.1, 3.4, 9.5), (60.7, 3.5, 10.3)], [(59.3, 3.4, 8.9), (59.0, 3.4, 9.9), (59.1, 3.4, 10.8)]):
            p.tube(q, 0.065, "trunk", 7, r2=0.03)
    with S.part("maple leaves", line=0.75) as p:
        for x, y, z, w, h in ((58.1, 3.7, 10.2, 1.9, 1.05), (60.7, 3.8, 10.4, 1.8, 1.0), (59.4, 3.9, 11.4, 2.3, 1.2), (57.5, 3.3, 9.4, 1.2, 0.7), (61.3, 3.4, 9.5, 1.1, 0.65),
                              (59.2, 3.1, 10.4, 2.1, 1.0), (60.1, 3.0, 9.3, 1.3, 0.65), (58.5, 2.9, 9.6, 1.1, 0.6), (59.9, 3.2, 12.1, 1.2, 0.65)):
            n = 34
            pts = []
            for i in range(n):                                             # a cloud of leaves: spiky all round, flatter below
                a = math.tau * i / n
                k = (1.0 if i % 2 else 0.80) * r.uniform(0.88, 1.08) * (0.72 if math.sin(a) < -0.2 else 1.0)
                pts.append((x + w * 0.62 * k * math.cos(a), z + h * 0.72 * k * math.sin(a)))
            p.extrude(pts, "xz", y, y + 0.22, "leaf")
            for _ in range(5):
                u, v = x + r.uniform(-0.38, 0.38) * w, z + r.uniform(-0.30, 0.30) * h
                p.wire([(u, y - 0.01, v), (u + 0.12, y - 0.01, v + 0.1), (u + 0.24, y - 0.01, v + 0.02)], 0.55)
        for _ in range(9):                                                 # leaves on the ground
            u, v = r.uniform(58.4, 62.6), r.uniform(0.6, 3.8)
            p.poly([(u, v, 6.006), (u + 0.11, v - 0.03, 6.006), (u + 0.16, v + 0.06, 6.006), (u + 0.05, v + 0.08, 6.006)], "leaf")


# ================================================================== far away
def highway():
    turn = Matrix.Translation((22, 30, 0)) @ Matrix.Rotation(math.radians(-1.6), 4, "Z")
    with S.part("highway", line=0.85) as p:
        p.move = turn
        p.box(-110, 130, 0, 9, 10.3, 12.4, "far_a")
        p.box(-110, 130, 1.0, 8, 7.4, 10.3, "far_b")
        for x in range(-104, 130, 14):
            p.wire([(x, -0.01, 10.3), (x, -0.01, 12.4)], 0.55)
        for x, w in ((-31, 2.6), (5, 2.4), (37, 2.0), (58, 2.4)):
            p.mark([(x + (a - x) * 1.0, b) for a, b in p.blot(x, 10.75, w, 0.9, 20, 0.5)], 0, "far_flake")
        for x in range(-108, 130, 5):
            p.drip(x + S.rng.uniform(-2, 2), 12.4, 0, S.rng.uniform(0.4, 1.7), "far_drip", 0.09)
        p.box(-110, 130, 0.35, 0.55, 13.45, 13.65, "far_rail"); p.box(-110, 130, 0.38, 0.52, 12.85, 12.97, "far_rail")
        for x in range(-108, 130, 4):
            p.box(x, x + 0.2, 0.36, 0.54, 12.4, 13.45, "far_rail")
    for x in (-24, 19, 62, 105):
        with S.part("highway column", line=0.85) as p:
            p.move = turn @ Matrix.Translation((x - 22, 0, 0))
            side = arc((6.0, 7.6), (3.9, 6.6), (3.55, 3.4), 9)
            p.extrude([(-3.55, -40), (3.55, -40)] + side[::-1] + [(6.0, 8.4), (-6.0, 8.4)] + [(-a, b) for a, b in side], "xz", 1.6, 7.4, "far_a")
            p.box(-3.7, 3.7, 1.5, 7.5, 2.9, 3.4, "far_a")
            p.crack(1.6, 0.6, 1.6, 1.6)


def tower(p, x, y, w, d, h, mat, foot=-70):
    p.box(x, x + w, y, y + d, foot, h, mat)


def towers():
    y, a = 92, "tower_a"

    def windows(p, *boxes):
        for q in boxes:
            c = rect(*q); p.wire([(u, y - 0.1, v) for u, v in c + c[:1]], 0.6)

    def pair(p, x):                                                       # a tall pair with an aerial
        tower(p, x, y, 17, 18, 38, a); tower(p, x - 4, y + 6, 6, 14, 27, a); tower(p, x + 2.5, y + 5, 7.5, 10, 40, a)
        p.wire([(x + 7.6, y - 0.1, -60), (x + 7.6, y - 0.1, 38)], 0.8); p.wire([(x + 9, y - 0.1, 6), (x + 9, y - 0.1, 34.5), (x + 7.8, y - 0.1, 34.5)], 0.6)
        windows(p, (x + 11.5, x + 15.3, 32.4, 33.7), (x + 3, x + 6, 17, 17.01), (x + 2, x + 6, -4, -2.7), (x + 14.4, x + 16.2, 12, 12.9))
        for u, h in ((x + 7.0, 46), (x + 8.8, 49.5)):
            p.box(u, u + 0.32, y + 8, y + 8.32, 38, h, a)

    def low(p, x):                                                        # a lower block
        tower(p, x, y + 4, 19, 18, 28.5, a); tower(p, x + 2.4, y + 8, 10.5, 10, 31.8, a); tower(p, x - 1.8, y + 10, 4, 8, 23, a)
        windows(p, (x + 11.5, x + 17.7, 24.3, 25.4)); p.box(x + 7, x + 7.7, y + 11, y + 12, 31.8, 34, a)

    def tank(p, x):                                                       # the water tank
        p.cyl((x, y, -70), (x, y, 28), 8.3, a, 36); p.cyl((x, y, 28), (x, y, 31.5), 9.8, a, 36)
        p.cyl((x, y, 31.5), (x, y, 41), 9.2, a, 36); p.cyl((x, y, 41), (x, y, 43.2), 9.9, a, 36)
        p.cyl((x, y, 43.2), (x, y, 43.9), 5.0, a, 24)
        for z in (33.0, 34.6, 36.2, 37.8, 39.2):
            p.cyl((x, y, z), (x, y, z + 0.7), 9.32, "tower_win", 36)
        for t in range(-75, 76, 25):
            c, s = math.sin(math.radians(t)), -math.cos(math.radians(t))
            p.box(x + 9.4 * c - 0.55, x + 9.4 * c + 0.55, y + 9.4 * s, y + 9.4 * s + 1, 31.5, 41, a)
        p.tube(bend([(x - 9.6, y - 3, -60), (x - 9.6, y - 3, 21), (x - 7.4, y - 3, 21)], 1.2), 0.4, a, 8)
        p.tube(bend([(x + 9.3, y - 3, -60), (x + 9.3, y - 3, 25), (x + 7.4, y - 3, 25)], 1.2), 0.4, a, 8)

    def slim(p, x):
        tower(p, x, y, 14.5, 18, 35.5, a); tower(p, x - 2.8, y + 5, 4, 12, 31.5, a); tower(p, x + 2, y + 4, 5.5, 8, 37.2, a)
        windows(p, (x + 2.4, x + 7, 28.6, 29.7), (x + 3, x + 4.6, -2, 8)); p.box(x + 9.4, x + 9.75, y + 8, y + 8.35, 35.5, 44, a)
    with S.part("towers", line=0.8, cast=0) as p:
        pair(p, -13); low(p, 11); tank(p, 48); slim(p, 69)
        tower(p, 86, y + 8, 21, 20, 16, a); tower(p, 97, y + 12, 9, 14, 21, a)
        pair(p, 112); tank(p, 146); low(p, 160)
        slim(p, -42); low(p, -72); tower(p, 27, y + 14, 9, 14, 9, a); tower(p, 32, y + 12, 7, 14, 2, a)
    with S.part("far towers", line=0.7, cast=0) as p:
        y2, b = 150, "tower_b"
        for x, w, h in ((-120, 30, 30), (-92, 20, 42), (-60, 16, 12), (-46, 40, 3), (-16, 26, 14), (12, 10, 34), (22, 14, 20), (36, 14, 5), (64, 28, 8), (78, 14, 27),
                        (92, 34, 1), (118, 22, 33), (140, 30, 14), (166, 24, 40), (190, 40, 18)):
            tower(p, x, y2 + (x % 7), w, 20, h, b, -110)
        for i in range(9):                                                # rooftops stepping down into the mist
            tower(p, 40 + 6 * i, y2 - 20 + i, 6, 10, -4 - 5 * ((i * 5) % 4), b, -110)


def heap(r, humps, x0, x1, base, step=0.8, shift=(0, 0), grow=1.0):
    """The outline of a heaped cloud: the upper edge of many circles, flat below. humps: (x, height, radius)."""
    circles = []
    for x, z, k in humps:
        circles.append((x + shift[0] * k, z - k + shift[1] * k, k * grow))
        for i in range(9):                                                # small humps sit on the big ones
            a = math.radians(12 + 156 * (i + r.uniform(-0.3, 0.3)) / 8)
            q = k * r.uniform(0.20, 0.42)
            circles.append((x + (k - q * 0.55) * math.cos(a) + shift[0] * k, z - k + (k - q * 0.55) * math.sin(a) + shift[1] * k, q * grow))
    n = round((x1 - x0) / step)
    top = []
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        top.append((x, max([base + 0.01] + [z + math.sqrt(k * k - (x - c) ** 2) for c, z, k in circles if abs(x - c) < k])))
    return top


def lens(x, z, w, h, r):
    """A thin flat cloud."""
    n, a, b = 40, r.uniform(0, 6), r.uniform(0, 6)
    t = [-1 + 2 * i / n for i in range(n + 1)]
    up = [(x + w * u, z + h * max(0.0, 1 - u * u) ** 0.7 * (0.75 + 0.25 * math.sin(5 * u + a) + 0.12 * math.sin(13 * u + b))) for u in t]
    low = [(x + w * u, z - 0.22 * h * max(0.0, 1 - u * u) ** 0.5) for u in t]
    return low + up[-2:0:-1]


def weather():
    """What hangs in the sky. Each hour shows its own: a colour that is see-through in the palette is not there."""
    r = random.Random(5)
    how = dict(line=0, cast=0, sun=0)
    big = [(-262, 150, 62), (-190, 118, 48), (-120, 134, 52), (-52, 112, 40), (16, 128, 44), (74, 176, 66), (150, 140, 50), (214, 116, 44), (290, 158, 60), (370, 128, 55)]
    far = [(x, 122 + 22 * math.sin(x * 0.021 + 1) + r.uniform(-12, 12), 46) for x in range(-340, 440, 46)]
    with S.part("clouds", **how) as p:
        p.mark([(-360, -140), (460, -140)] + heap(r, far, -360, 460, -140)[::-1], 446, "cloud_far")
        state = r.getstate()
        edge = heap(r, big, -340, 440, -140)
        p.mark([(-340, -140), (440, -140)] + edge[::-1], 440, "cloud")
        r.setstate(state)
        low = heap(r, big, -340, 440, -140, shift=(-0.24, -0.30), grow=0.97)
        p.mark([(-340, -140), (440, -140)] + [(x, min(z, e - 2.2)) for (x, z), (_, e) in zip(low, edge)][::-1], 436, "cloud_shade")
    with S.part("streaks", **how) as p:
        for x, z, w, h in ((-150, 150, 70, 9), (-105, 141, 52, 7), (-10, 164, 62, 9), (32, 156, 48, 6), (118, 128, 40, 6), (170, 172, 78, 11), (214, 163, 58, 7), (262, 136, 46, 7), (330, 160, 66, 9)):
            for k in range(3):
                p.mark(lens(x + r.uniform(-0.45, 0.45) * w, z - 3.4 * k + r.uniform(-1, 1), w * r.uniform(0.55, 1.0), h * r.uniform(0.55, 1.0), r), 430 - 0.4 * k, "streak")
    with S.part("moon", **how) as p:
        p.mark(circle(-14, 133, 29, 96), 444, "moon")
        for x, z, w, h in ((-24, 143, 16, 12), (-5, 130, 20, 14), (-21, 121, 10, 8), (0, 147, 7, 6)):
            p.mark(p.blot(x, z, w, h, 22, 0.4), 443, "moon_mark")


def lit_windows():
    """Somebody is still up. They only show at night: by day they have the colour of the wall."""
    r = random.Random(8)
    with S.part("lit windows", line=0, cast=0, sun=0) as p:
        for x, y, w, top, k in ((-13, 92, 17, 36, 0.16), (11, 96, 19, 26.5, 0.2), (69, 92, 14.5, 33.5, 0.18), (86, 100, 21, 14, 0.2), (112, 92, 17, 36, 0.16), (160, 96, 19, 26.5, 0.2),
                                (-42, 92, 14.5, 33.5, 0.18), (-72, 96, 19, 26.5, 0.2)):
            for i in range(int((w - 2) / 1.9)):
                for j in range(int((top + 12) / 2.7)):
                    if r.random() < k:
                        u, v = x + 1.5 + i * 1.9, top - 1.6 - j * 2.7
                        p.mark(rect(u, u + (2.7 if r.random() < 0.2 else 0.95), v, v + 1.25), y - 0.15, "tower_lit")


platforms(); entrance(); side_wall(); train(); railings(); first_steps(); shelter(); catenary(); lab(); terrace(); maple(); highway(); towers(); lit_windows(); weather()

if __name__ == "__main__":
    os.makedirs(f"{ROOT}/build/raw/station", exist_ok=True)
    place_export.write("station", f"{ROOT}/build/raw/station/place.npz", set(S.palette["colours"]))
