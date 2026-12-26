"""Signs of a district in which the way winds: they say the same everywhere.

A train and an arrow: this way to the train. It hangs over every door of the road, and wherever the road goes up or down.
A door without it leads to something one can find.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parts import stroke
from place_kit import circle, rounded


INK = "clock_ink"                                                        # stays as dark in the sun as at night, and so does the board


def train_mark(p, x, z, k, y, mat=INK, hole="vend_glow"):
    """The front of a train as a sign shows it, k high and 0.8 k wide. x: its middle, z: its foot. hole: the colour of the board under it."""
    at = lambda q: [(x + (a - 0.5) * k, z + b * k) for a, b in q]
    stroke(p, at(((0.33, 0.24), (0.16, 0.02))), 0.085 * k, y, mat)
    stroke(p, at(((0.67, 0.24), (0.84, 0.02))), 0.085 * k, y, mat)
    stroke(p, at(((0.26, 0.115), (0.74, 0.115))), 0.07 * k, y, mat)
    p.mark(at(rounded(0.14, 0.86, 0.22, 1.0, 0.15, 5)), y, mat)
    p.mark(at(rounded(0.25, 0.75, 0.56, 0.83, 0.05, 3)), y - 0.006, hole)
    for a in (0.32, 0.68):
        p.mark(at(circle(a, 0.385, 0.062, 14)), y - 0.006, hole)


def way_arrow(p, x, z, k, y, way, mat=INK):
    """An arrow k long round the point x, z. way: right, left, up, down."""
    ux, uz = dict(right=(1, 0), left=(-1, 0), up=(0, 1), down=(0, -1))[way]
    at = lambda a, b: (x + (a * ux - b * uz) * k, z + (a * uz + b * ux) * k)
    stroke(p, [at(-0.5, 0), at(0.22, 0)], 0.16 * k, y, mat)
    q = [at(0.10, 0.32), at(0.10, -0.32), at(0.5, 0)]
    p.mark(q, y, mat)


def way_sign(p, x, z, y, way="right", k=1.0, hang=0.0, panel="vend_glow", ink=INK, frame="frame"):
    """The lit board, 2.24 k wide and 0.86 k high, its foot at z, its back at y. hang: so long are the two rods it hangs from."""
    w, h, f = 1.12 * k, 0.86 * k, y - 0.26
    p.box(x - w, x + w, f, y, z, z + h, frame)
    p.mark(rounded(x - w + 0.09 * k, x + w - 0.09 * k, z + 0.08 * k, z + h - 0.08 * k, 0.05 * k, 3), f, panel)
    s = -1 if way == "left" else 1
    train_mark(p, x - s * 0.50 * k, z + 0.13 * k, 0.60 * k, f - 0.008, ink, panel)
    way_arrow(p, x + s * 0.42 * k, z + 0.43 * k, (0.82 if way in ("right", "left") else 0.60) * k, f - 0.008, way, ink)
    for a in (-0.8 * k, 0.8 * k) if hang else ():
        p.tube([(x + a, y - 0.13, z + h), (x + a, y - 0.13, z + h + hang)], 0.03, "deck", 6)


def shaft_sign(p, way, arm, x=11.0, y=3.45, k=1.60):
    """The same in the shaft of a lift, over the platform: it hangs on two rods from a beam that goes across from wall to wall. arm: what the
    beam is made of."""
    way_sign(p, x, 2.80, y, way, k, hang=0.52)
    p.box(x - 3.12, x + 3.12, y - 0.24, y - 0.02, 2.80 + 0.86 * k + 0.50, 2.80 + 0.86 * k + 0.70, arm, skip="lrk")


def capsule_shade(S, x):
    """The teleporter is a piece of its own that the game puts there (capsule.py), and it throws no shadow. In the open the place throws it for
    it: here is its shape as it stands when it is awake, x its middle. Nobody sees it, only its shadow."""
    with S.part("shade of the teleporter", draw=0) as p:
        p.extrude(rounded(x - 1.50, x + 1.50, 0.12, 3.05, 0.62, 5), "xz", -0.42, 0.50, "frame")
        p.box(x - 1.55, x + 1.55, 0.18, 0.46, 3.10, 3.42, "frame")
        p.box(x - 0.54, x + 0.54, 0.20, 1.03, 3.40, 3.75, "frame")
