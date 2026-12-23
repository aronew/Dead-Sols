"""The wall between two rooms, with the way through. REBUILD=1 art/place.sh gate

It stands on every joint, x = 0 is the joint itself and z = 0 the floor. The picture of the one room ends behind its front, and
that of the next one begins there, so the front has to reach further up and down than anybody can see.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parts import runner, stroke
from place_kit import GATE, Place, bend, rect, rounded

S = Place("gate", seed=4, palette="station")
W, BACK, HIGH, LOW, TOP = GATE["half"], GATE["back"], GATE["high"], GATE["low"], GATE["top"]
F = -1.8                                                                 # the front: well before those of the rooms, or their ink shows through


def threshold():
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


def passage():
    with S.part("passage") as p:
        p.box(-3.4, 3.4, BACK, 3.6, 0, TOP, "wall")
        p.box(-3.4, 3.4, BACK - 0.015, BACK, 1.62, 2.22, "stripe", skip="k")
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
        p.box(-1.5, 1.5, -0.35, 0.35, HIGH - 0.11, HIGH, "frame")
        p.box(-1.42, 1.42, -0.27, 0.27, HIGH - 0.13, HIGH - 0.11, "lamp")


def front():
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
        p.stripes(-W + 0.05, W - 0.25, HIGH + 0.07, HIGH + 0.37, F - 0.12, "hazard", 7, 0.6)
        p.box(-W - 0.10, W + 0.10, F - 0.16, F + 0.3, HIGH + 0.46, HIGH + 0.56, "deck_lip")
    with S.part("sign") as p:                                            # the way on
        z = HIGH + 0.98
        p.box(-1.12, 1.12, F - 0.26, F, z, z + 0.86, "deck")
        p.mark(rounded(-1.03, 1.03, z + 0.08, z + 0.78, 0.05, 3), F - 0.26, "vend_glow")
        runner(p, -0.78, z + 0.14, 0.60, F - 0.268, "vend_b")
        stroke(p, [(0.10, z + 0.43), (0.70, z + 0.43)], 0.13, F - 0.268, "vend_b")
        p.mark([(0.60, z + 0.17), (0.92, z + 0.43), (0.60, z + 0.69)], F - 0.268, "vend_b")
        for x in (-0.8, 0.8):
            p.tube([(x, F - 0.12, z + 0.86), (x, F - 0.12, z + 1.25)], 0.03, "deck", 6)
    with S.part("riser", line=0.9) as p:                                 # a pipe that runs up beside the door
        p.tube([(1.86, F - 0.17, HIGH + 0.56), (1.86, F - 0.17, TOP)], 0.13, "pipe", 10)
        for z in (HIGH + 0.75, HIGH + 3.9, HIGH + 7.4, HIGH + 11.0, HIGH + 14.5, HIGH + 18.0):
            p.cyl((1.86, F - 0.17, z - 0.07), (1.86, F - 0.17, z + 0.07), 0.19, "flange", 10)


threshold(); passage(); front()

if __name__ == "__main__":
    S.save()
