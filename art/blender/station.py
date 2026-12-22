"""The station in the rain: the first place of the game. Run by art/place.sh.

The hero runs along y = 0, the platform is at z = 0. The rows of game/rooms/station_01.json are cells; row 17 is z = 0.
"""
import math
import os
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
        p.chips(-8, 41, -0.075, -1.5, "edge")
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
        p.extrude([(-9, 2.9), (1.5, 1.74), (5.4, 4.44), (5.4, 5.0), (10.5, 5.0), (10.5, 11), (-9, 11)], "xy", -0.3, 0.012, "warm_floor")
        p.box(-9, 10.5, 11, 11.2, 0, 7, "warm")
        p.box(-9, 10.5, 10.95, 11, 0, 1.75, "warm_deep")
        p.box(-9, 10.5, 10.9, 10.95, 1.70, 1.82, "warm_dark")
        p.box(-9, 10.5, 5.1, 11, 6.5, 6.9, "warm_dark")
        for y in (5.4, 7.2, 9.0):                                        # beams
            p.box(-9, 10.5, y, y + 0.35, 5.95, 6.5, "warm_deep")
        for x in (-5.2, -0.4, 4.4):                                      # strip lights
            p.box(x, x + 3.0, 7.9, 8.3, 6.05, 6.2, "warm_glare")
        for x in (-6.2, 0.35, 6.2):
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


# ================================================================== far away
def highway():
    turn = Matrix.Translation((22, 30, 0)) @ Matrix.Rotation(math.radians(-1.6), 4, "Z")
    with S.part("highway", line=0.85) as p:
        p.move = turn
        p.box(-90, 110, 0, 9, 14.3, 16.5, "far_a")
        p.box(-90, 110, 1.0, 8, 11.6, 14.3, "far_b")
        for x in range(-84, 110, 14):
            p.wire([(x, -0.01, 14.3), (x, -0.01, 16.5)], 0.55)
        for x, w in ((-31, 2.6), (7, 2.4), (30, 2.0), (58, 2.4)):
            p.mark([(x + (a - x) * 1.0, b) for a, b in p.blot(x, 14.75, w, 0.9, 20, 0.5)], 0, "far_flake")
        for x in range(-88, 110, 5):
            p.drip(x + S.rng.uniform(-2, 2), 16.5, 0, S.rng.uniform(0.4, 1.7), "far_drip", 0.09)
        p.box(-90, 110, 0.35, 0.55, 17.75, 17.95, "far_rail"); p.box(-90, 110, 0.38, 0.52, 17.1, 17.22, "far_rail")
        for x in range(-88, 110, 4):
            p.box(x, x + 0.2, 0.36, 0.54, 16.5, 17.75, "far_rail")
    for x in (-32, 24, 80):
        with S.part("highway column", line=0.85) as p:
            p.move = turn @ Matrix.Translation((x - 22, 0, 0))
            side = arc((3.0, 11.6), (1.9, 8.4), (1.75, 7.0), 8)
            p.extrude([(-1.75, -30), (1.75, -30)] + side[::-1] + [(3.0, 12.6), (-3.0, 12.6)] + [(-a, b) for a, b in side], "xz", 1.6, 7.4, "far_a")
            p.box(-1.85, 1.85, 1.5, 7.5, 6.6, 7.0, "far_a")
            p.crack(0.6, 4.2, 1.6, 1.2)


def tower(p, x, y, w, d, h, mat, foot=-60):
    p.box(x, x + w, y, y + d, foot, h, mat)


def towers():
    with S.part("towers", line=0.8, cast=0) as p:
        y = 92
        a = "tower_a"
        # a tall pair with an aerial
        tower(p, -34, y, 24, 20, 46, a); tower(p, -38.5, y + 6, 6, 14, 33, a); tower(p, -31, y + 5, 9, 10, 48.5, a)
        p.wire([(-23, y - 0.1, -40), (-23, y - 0.1, 46)], 0.8); p.wire([(-21, y - 0.1, 10), (-21, y - 0.1, 42), (-22.6, y - 0.1, 42)], 0.6)
        for q in ((-15.5, 40, -10.2, 41.6), (-19, 22, -15, 22), (-27, -4, -21, -2.4)):
            c = rect(q[0], q[2], q[1], q[3]); p.wire([(u, y - 0.1, v) for u, v in c + c[:1]], 0.6)
        for u, h in ((-26.5, 56), (-24.4, 61)):
            p.box(u, u + 0.35, y + 8, y + 8.35, 46, h, a)
        # a lower block
        tower(p, 2, y + 4, 26, 18, 33, a); tower(p, 5, y + 8, 14, 10, 37.5, a); tower(p, -2, y + 10, 5, 8, 27, a)
        c = rect(18, 27, 28.4, 29.6); p.wire([(u, y + 3.9, v) for u, v in c + c[:1]], 0.6)
        p.box(11, 11.8, y + 11, y + 12, 37.5, 41, a)
        # the water tank
        p.cyl((57, y, -60), (57, y, 38), 12.5, a, 36)
        p.cyl((57, y, 38), (57, y, 42.5), 14.6, a, 36)
        p.cyl((57, y, 42.5), (57, y, 53), 13.6, a, 36)
        p.cyl((57, y, 53), (57, y, 55.5), 14.8, a, 36)
        for z in (44, 45.6, 47.2, 48.8, 50.4):
            p.cyl((57, y, z), (57, y, z + 0.8), 13.75, "tower_win", 36)
        for t in range(-75, 76, 25):
            c, s = math.sin(math.radians(t)), -math.cos(math.radians(t))
            p.box(57 + 13.9 * c - 0.8, 57 + 13.9 * c + 0.8, y + 13.9 * s, y + 13.9 * s + 1, 42.5, 53, a)
        p.tube(bend([(43.2, y - 3, -40), (43.2, y - 3, 30), (46, y - 3, 30)], 1.5), 0.5, a, 8)
        # and on to the right
        tower(p, 96, y, 22, 18, 41, a); tower(p, 92, y + 5, 5, 12, 36, a); tower(p, 99, y + 4, 8, 8, 43.5, a)
        for q in ((100, 33, 105.5, 34.4), (101.5, -2, 103.5, 12)):
            c = rect(q[0], q[2], q[1], q[3]); p.wire([(u, y - 0.1, v) for u, v in c + c[:1]], 0.6)
        p.box(112, 112.4, y + 8, y + 8.4, 41, 52, a)
        tower(p, 134, y + 8, 30, 20, 52, a); tower(p, 128, y + 14, 8, 14, 40, a); tower(p, 166, y, 14, 16, 30, a)
        tower(p, -84, y, 22, 18, 38, a); tower(p, -66, y + 6, 16, 14, 52, a)
    with S.part("far towers", line=0.7, cast=0) as p:
        y, b = 150, "tower_b"
        for x, w, h in ((-120, 30, 40), (-92, 20, 58), (-60, 16, 18), (-46, 40, 6), (-8, 30, 30), (30, 16, 54), (46, 22, 24), (70, 28, 12), (82, 14, 38), (96, 40, 4),
                        (124, 26, 46), (156, 30, 20), (186, 24, 56), (212, 40, 26)):
            tower(p, x, y + (x % 7), w, 20, h, b, -90)


platforms(); entrance(); side_wall(); train(); railings(); highway(); towers()

if __name__ == "__main__":
    os.makedirs(f"{ROOT}/build/raw/station", exist_ok=True)
    place_export.write("station", f"{ROOT}/build/raw/station/place.npz", set(S.palette["colours"]))
