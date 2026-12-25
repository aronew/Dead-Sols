"""The thick wall between two rooms, with the way through. gate.py, gate_on.py, gate_side.py and gate_wall.py put it together.

It stands on every joint, x = 0 is the joint itself and z = 0 the floor. The picture of the one room ends behind its front, and
that of the next one begins there, so the front has to reach further up and down than anybody can see.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place_kit import GATE

W, BACK, HIGH, LOW, TOP = GATE["half"], GATE["back"], GATE["high"], GATE["low"], GATE["top"]
F = -1.8                                                                 # the front: well before those of the rooms, or their ink shows through


def threshold(S):
    """The sill of the door, and the foundation under it."""
    with S.part("threshold", floor=1) as p:                              # a steel plate over the floors of both rooms
        p.box(-W, W, F, BACK, -0.10, 0.02, "deck_lip", top="deck")
        for x in (-W + 0.42, W - 0.42):
            p.wire([(x, F + 0.02, 0.025), (x, BACK, 0.025)], 0.5)
        for y in (-0.55, 0.42):
            p.wire([(-W + 0.42, y, 0.025), (W - 0.42, y, 0.025)], 0.4)
    with S.part("below") as p:
        p.box(-W, W, F + 0.02, 3.4, -0.86, -0.10, "edge")
        p.stripes(-W + 0.12, W - 0.32, -0.74, -0.22, F + 0.02, "hazard", 6, 0.6)
        p.box(-W, W, F + 0.04, 3.4, LOW, -0.86, "under")
        for x in (-1.75, 0.95):                                          # grooves, as in every pier of the city
            p.wire([(x, F + 0.03, LOW), (x, F + 0.03, -1.3), (x + 0.8, F + 0.03, -1.3), (x + 0.8, F + 0.03, LOW)], 0.6)
        for x in (-0.6, -0.42, 0.3, 1.95):
            p.drip(x, -0.86, F + 0.04, S.rng.uniform(0.5, 1.7), "under_drip")


def passage(S, band="stripe", wide=1.5):
    """What one sees through the pier while one walks past behind its front. wide: half the length of the lamp."""
    with S.part("passage") as p:
        p.box(-3.4, 3.4, BACK, 3.6, 0, TOP, "wall")
        if band:
            p.box(-3.4, 3.4, BACK - 0.015, BACK, 1.62, 2.22, band, skip="k")
        for x in (-1.15, 1.15):
            p.wire([(x, BACK - 0.02, 0), (x, BACK - 0.02, HIGH)], 0.45)
        for x, h in ((-2.0, 0.6), (-1.85, 1.1), (0.6, 0.5), (2.0, 0.9)):
            p.drip(x, HIGH, BACK, h, "wall_drip")
        p.crack(-0.4, 3.3, BACK, 0.5)
        p.box(-3.4, 3.4, BACK - 0.1, BACK, 0, 0.2, "wall")
    with S.part("passage pipes", line=0.9) as p:
        p.tube([(-3.4, BACK - 0.17, 3.42), (3.4, BACK - 0.17, 3.42)], 0.11, "pipe", 10)
        for x in (-2.4, 0.0, 2.4):
            p.cyl((x - 0.06, BACK - 0.17, 3.42), (x + 0.06, BACK - 0.17, 3.42), 0.16, "flange", 10)
        p.tube([(-3.4, BACK - 0.07, 3.12), (3.4, BACK - 0.07, 3.12)], 0.035, "cable", 5)
    with S.part("passage light", sun=0) as p:
        p.box(-wide, wide, -0.35, 0.35, HIGH - 0.11, HIGH, "frame")
        p.box(-wide + 0.08, wide - 0.08, -0.27, 0.27, HIGH - 0.13, HIGH - 0.11, "lamp")


def front(S, sign=None, striped=True):
    """The pier over the door. sign: what hangs there, drawn by a function of the part it goes into."""
    with S.part("front") as p:
        p.box(-W, W, F, BACK, HIGH, TOP, "wall", bottom="ceil")
        for z in (HIGH + 3.55, HIGH + 7.1, HIGH + 10.65, HIGH + 14.2, HIGH + 17.75, HIGH + 21.3):      # joints of the castings
            p.wire([(-W, F - 0.006, z), (W, F - 0.006, z)], 0.5)
            for x in (-W + 0.35, W - 0.35):
                p.bolts([(x, z + 0.32), (x, z - 0.32)], F, 0.05, 0.45)
        for x, z, h in ((-1.95, 7.5, 0.9), (-1.8, 7.5, 1.7), (1.3, 7.5, 0.6), (0.2, 11.1, 1.2), (0.34, 11.1, 0.5), (1.9, 14.6, 1.8), (-1.2, 14.6, 0.8), (-0.4, 18.2, 1.4)):
            p.drip(x, z, F, h, "wall_drip")
        p.crack(1.6, 6.9, F, 0.7); p.crack(-1.5, 9.8, F, 0.8); p.crack(0.9, 16.4, F, 0.9)
        p.mark(p.blot(-1.65, 5.6, 0.42, 0.8, 18), F, "wall_flake"); p.mark(p.blot(1.75, 12.6, 0.5, 0.9, 18), F, "wall_flake")
    with S.part("lintel") as p:                                          # the frame of the doorway
        p.box(-W - 0.06, W + 0.06, F - 0.12, F + 0.3, HIGH - 0.02, HIGH + 0.46, "frame")
        if striped:
            p.stripes(-W + 0.05, W - 0.25, HIGH + 0.07, HIGH + 0.37, F - 0.12, "hazard", 7, 0.6)
        p.box(-W - 0.10, W + 0.10, F - 0.16, F + 0.3, HIGH + 0.46, HIGH + 0.56, "coping")
    if sign:
        with S.part("sign") as p:
            sign(p)
    with S.part("riser", line=0.9) as p:                                 # a pipe that runs up beside the door
        p.tube([(1.86, F - 0.17, HIGH + 0.56), (1.86, F - 0.17, TOP)], 0.13, "pipe", 10)
        for z in (HIGH + 0.75, HIGH + 3.9, HIGH + 7.4, HIGH + 11.0, HIGH + 14.5, HIGH + 18.0):
            p.cyl((1.86, F - 0.17, z - 0.07), (1.86, F - 0.17, z + 0.07), 0.19, "flange", 10)


def plain(S, low, high):
    """The same pier where there is no door, from the height low to the height high."""
    step = 3.55
    with S.part("front") as p:
        p.box(-W, W, F, BACK, low, high, "wall")
        n0, n1 = int(low / step) + 1, int(high / step)
        for n in range(n0, n1):
            z = n * step
            p.wire([(-W, F - 0.006, z), (W, F - 0.006, z)], 0.5)
            for x in (-W + 0.35, W - 0.35):
                p.bolts([(x, z + 0.32), (x, z - 0.32)], F, 0.05, 0.45)
            for k in range(S.rng.choice((0, 1, 1, 2))):
                p.drip(S.rng.uniform(-1.95, 1.4), z, F, S.rng.uniform(0.5, 1.8), "wall_drip")
            if n % 3 == 0:
                p.crack(S.rng.uniform(-1.5, 1.0), z + S.rng.uniform(1.2, 2.4), F, S.rng.uniform(0.6, 0.9))
            if n % 4 == 1:
                p.mark(p.blot(S.rng.choice((-1.6, 1.0)), z + 1.7, 0.42, 0.8, 18), F, "wall_flake")
    with S.part("behind") as p:
        p.box(-3.4, 3.4, BACK, 3.6, low, high, "wall")
    with S.part("riser", line=0.9) as p:
        p.tube([(1.86, F - 0.17, low), (1.86, F - 0.17, high)], 0.13, "pipe", 10)
        for n in range(n0, n1):
            z = n * step + 0.35
            p.cyl((1.86, F - 0.17, z - 0.07), (1.86, F - 0.17, z + 0.07), 0.19, "flange", 10)
