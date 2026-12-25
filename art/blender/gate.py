"""The wall between two rooms, with the way through. REBUILD=1 art/place.sh gate

It stands on every joint, x = 0 is the joint itself and z = 0 the floor. The picture of the one room ends behind its front, and
that of the next one begins there, so the front has to reach further up and down than anybody can see.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parts import runner, stroke
from pier import F, HIGH, front, passage, threshold
from place_kit import Place, rounded

S = Place("gate", seed=4, palette="station")


def sign(p):                                                             # the way on
    z = HIGH + 0.98
    p.box(-1.12, 1.12, F - 0.26, F, z, z + 0.86, "deck")
    p.mark(rounded(-1.03, 1.03, z + 0.08, z + 0.78, 0.05, 3), F - 0.26, "vend_glow")
    runner(p, -0.78, z + 0.14, 0.60, F - 0.268, "vend_b")
    stroke(p, [(0.10, z + 0.43), (0.70, z + 0.43)], 0.13, F - 0.268, "vend_b")
    p.mark([(0.60, z + 0.17), (0.92, z + 0.43), (0.60, z + 0.69)], F - 0.268, "vend_b")
    for x in (-0.8, 0.8):
        p.tube([(x, F - 0.12, z + 0.86), (x, F - 0.12, z + 1.25)], 0.03, "deck", 6)


threshold(S)
passage(S)
front(S, sign)

if __name__ == "__main__":
    S.save()
