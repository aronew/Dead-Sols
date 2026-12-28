"""The round sign of the knee slide: somebody on her knees, leaning far back, under something low. It hangs wherever a way is too low to walk.

It belongs to the round signs over the side gates (hints.py): the same box, the same bar. A ring lamp round its face says that this one is about
a move and not about a place. Dark means not yet: dark glass with a reflection on it, the ring a tube without light, and one still sees its colour. Lit it is the same drawing, switched on.

sign_slide(S, x, y, z) puts it into any place. As a place of its own the game can hang it anywhere and swap the dark one for the lit one:
slide_off.py and slide_on.py, x = 0 its middle, z = 0 the middle of its face, y = 0 the wall.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place_kit import circle

FACE = 0.71 / 0.80                                                        # how much of the box is its face, as in hints.py
DEEP, FREE = 0.30, 0.24                                                   # how thick the box is, and how far it hangs free of the wall
OFF = dict(face="slide_glass", figure="slide_dim", ring="slide_tube")
LIT = dict(face="slide_teal", figure="vend_glow", ring="slide_ring")


def limb(pts, wide):
    """Arms and legs: round ends, each stretch from one width to the next."""
    out = []
    for (a, b), (c, d), w, v in zip(pts, pts[1:], wide, wide[1:]):
        t = math.degrees(math.atan2(d - b, c - a))
        out.append(circle(a, b, w / 2, 12, t + 90, t + 270) + circle(c, d, v / 2, 12, t - 90, t + 90))
    return out


def roof(x0, z0, z1, r=0.885, n=14):
    """The low thing she slides under: from x0 to the edge of the glass on the side she goes to."""
    a, b = (math.degrees(math.asin(z / r)) for z in (z0, z1))
    return [(x0, z0)] + circle(0, 0, r, n, a, b) + [(x0, z1)]


def slider():
    """She slides to the right: knees first, leaning far back, one arm stretched out before her. (With the arm behind her on the floor it looked, from
    afar, like somebody who crawls the other way.) In here the face has the radius 1."""
    s = limb([(-0.26, 0.05), (-0.03, -0.29)], [0.27, 0.27])               # her back
    s += limb([(-0.03, -0.305), (0.51, -0.315)], [0.25, 0.19])            # thighs, the knees, and the shins under them
    s += limb([(0.55, -0.375), (0.41, -0.505), (-0.34, -0.525)], [0.15, 0.13, 0.10])
    s += limb([(-0.20, 0.09), (0.14, 0.0), (0.47, 0.09)], [0.13, 0.11, 0.09])
    s.append(circle(-0.37, 0.28, 0.165, 32))
    return s


def sign_slide(S, x, y, z, lit=False, way=1, r=0.80, bar=True, name="", when=0):
    """x, z: the middle of the sign. y: the front of the wall it hangs on; its face is then at y - 0.54. way: 1 she slides to the right, -1 to the left
    (a room that is turned round turns the drawing with it). r: how large the box is; 0.80 as over the gates. bar: False without the bar it hangs from, if
    the place holds it in another way. name: something of your own when a place has more than one. when: as for S.part."""
    c = LIT if lit else OFF
    front, face, top = y - FREE - DEEP, r * FACE, z + 1.4875 * r          # the bar is at top
    name = f"slide sign {name}".strip()
    if lit:                                                               # its light on the wall: little by day, more at night
        with S.part(name + " light", sun=0, cast=0, line=0, when=when) as p:
            p.mark(circle(x, z, 1.62 * r, 64), y, "slide_halo", 0.02)
            p.mark(circle(x, z, 1.32 * r, 64), y, "slide_halo", 0.03)
    if bar:
        q, k = y - 0.39, r / 0.80
        with S.part(name + " bar", when=when) as p:
            for s in (-1, 1):
                u = x + s * 0.52 * k                                      # what carries it on the wall
                p.cyl((u, y - 0.04, top), (u, y, top), 0.125 * k, "deck", 20)
                p.cyl((u, q + 0.16, top), (u, y - 0.04, top), 0.04 * k, "deck", 16)
            p.cyl((x - 0.62 * k, q, top), (x + 0.62 * k, q, top), 0.055 * k, "deck", 16)
            for s in (-1, 1):
                u = x + s * 0.36 * k
                p.cyl((u, q, z + math.sqrt(r * r - (0.36 * k) ** 2) - 0.02), (u, q, top - 0.05 * k), 0.04 * k, "deck", 16)
    with S.part(name + " box", when=when) as p:
        p.extrude(circle(x, z, r, 64), "xz", front, front + DEEP, "frame", smooth=True)
    with S.part(name + " face", sun=0, cast=0, line=0, when=when) as p:
        at = [front - 0.006]

        def add(mat, *shapes):
            at[0] -= 0.003
            for q in shapes:
                p.mark([(x + way * face * a, z + face * b) for a, b in q], at[0], mat, 0.0)
        p.mark(circle(x, z, face, 64), front, c["face"])
        if not lit:                                                       # the day in the dark glass
            for a, b in ((-0.62, -0.38), (-0.28, -0.20)):
                add("slide_glare", [(u, v) for u, v in glare(a, b)])
        add(c["figure"], roof(-0.52, 0.51, 0.74), *slider())
        add(c["figure"], *(limb([(a, h), (b, h)], [w, w])[0] for a, b, h, w in ((-0.62, 0.62, -0.665, 0.075), (-0.82, -0.63, 0.20, 0.065), (-0.86, -0.52, -0.02, 0.065), (-0.84, -0.46, -0.24, 0.065))))      # the floor, and how fast she is
        n = 72                                                            # the ring lamp
        o, i = circle(0, 0, 0.985, n), circle(0, 0, 0.905, n)
        add(c["ring"], *([o[k], o[(k + 1) % n], i[(k + 1) % n], i[k]] for k in range(n)))


def glare(a, b, lean=0.55, n=8):
    """A slanted strip across the glass, from edge to edge, between a and b (measured along the middle)."""
    t = math.radians(60)
    d, e = (math.cos(t), math.sin(t)), (math.sin(t), -math.cos(t))         # along the strip, and across it
    end = lambda s, way: [(s * e[0] + way * math.sqrt(0.81 - s * s) * d[0], s * e[1] + way * math.sqrt(0.81 - s * s) * d[1])]
    return end(a, -1) + end(b, -1) + end(b, 1) + end(a, 1)
