"""The signs over the side gates: a round lit box, and on it a picture of what lies behind the gate. hint_arcade.py, hint_band.py .. hang one each.

Over the gates of the road to the train hangs a board with a train and an arrow (road_parts.py). A gate that leads aside has one of these
instead: round, in a colour of its own, no arrow. One glance says that something is there, and what.

Every sign is a place of its own with the origin of the gates (pier.py), x = 0 the joint and z = 0 the floor. The game draws it over any gate, so
its shadow on the wall cannot be cut out of the light like all others: it is a patch of shade that is there while the sun shines (hint_shade),
and from dusk to dawn a pool of its own light lies there instead.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pier import F, HIGH
from place_kit import Place, circle, rect, rounded

X, Z = 0.0, 5.55                                                         # the middle of the sign
R, DEEP, FACE = 0.80, 0.30, 0.71                                         # the box, and how large its lit face is
FRONT = F - 0.24 - DEEP                                                  # it hangs free of the wall
BAR, Y = 6.74, F - 0.39                                                  # the bar it hangs from: how high, and how far before the wall
RODS, ENDS = 0.36, 0.62                                                  # so far beside the middle are the two rods, and the ends of the bar
ARMS = 0.52                                                              # and what carries it on the wall
SUN = (-0.80, 0.95, -0.92)                                               # the way the light travels (art/ink/place.py)

CREAM, SHELL, INK = "vend_glow", "hint_shell", "clock_ink"               # cream and its shade, and a black that stays as it is at every hour
RED, WINE, GOLD = "hint_red", "hint_wine", "aquarium_gold"


# ================================================================== drawing on the lit face
def oval(x, z, w, h, n=28, a0=0.0, a1=360.0):
    return [(x + w * a, z + h * b) for a, b in circle(0, 0, 1, n, a0, a1)]


def turned(pts, a, x=0.0, z=0.0, k=1.0):
    """A shape turned by a degrees against the clock, k times as large, and moved to x, z."""
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return [(x + k * (u * c - v * s), z + k * (u * s + v * c)) for u, v in pts]


def curve(pts, n=6, closed=False):
    """A soft line through all points."""
    m, out = len(pts), []
    for i in range(m if closed else m - 1):
        a, b, c, d = (pts[j % m] if closed else pts[min(max(j, 0), m - 1)] for j in (i - 1, i, i + 1, i + 2))
        for t in (j / n for j in range(n)):
            out.append(tuple(0.5 * (2 * q + (r - p) * t + (2 * p - 5 * q + 4 * r - s) * t * t + (3 * q - p - 3 * r + s) * t ** 3) for p, q, r, s in zip(a, b, c, d)))
    return out if closed else out + [tuple(pts[-1])]


def band(pts, w, ends=True):
    """A drawn line as one outline, w wide, with round ends. w can also be a list: how wide it is at every point."""
    m = len(pts)
    w = [w] * m if isinstance(w, (int, float)) else w
    left, right = [], []
    for i, (x, z) in enumerate(pts):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, m - 1)]
        d = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.0
        u, v = (b[0] - a[0]) / d, (b[1] - a[1]) / d
        left.append((x - v * w[i] / 2, z + u * w[i] / 2)); right.append((x + v * w[i] / 2, z - u * w[i] / 2))
    out = right + left[::-1]
    if ends:
        caps = []
        for (x, z), (a, b), k in ((pts[-1], pts[-2], w[-1]), (pts[0], pts[1], w[0])):
            t = math.degrees(math.atan2(z - b, x - a))
            caps.append(circle(x, z, k / 2, 8, t - 90, t + 90)[1:-1])
        out = right + caps[0] + left[::-1] + caps[1]
    return out


class Picture:
    """The lit face. In here its radius is 1 and 0, 0 is its middle. What comes later lies on top, by a hair only: at the edge of the picture
    one sees the sign from the side, and thicker layers would slide against each other."""

    def __init__(self, p):
        self.p, self.y = p, FRONT - 0.006

    def add(self, mat, *shapes):
        self.y -= 0.003
        for q in shapes:
            self.p.mark([(X + FACE * a, Z + FACE * b) for a, b in q], self.y, mat, 0.0)

    def line(self, mat, w, *paths):
        self.add(mat, *(band(q, w) for q in paths))


# ================================================================== the pictures
def joystick(f):
    """A games arcade: a red ball on a stick, on its box."""
    f.add(SHELL, rounded(-0.66, 0.66, -0.66, -0.34, 0.09, 4, "ab"))
    f.add(CREAM, [(-0.66, -0.34), (0.66, -0.34), (0.50, -0.08), (-0.50, -0.08)])
    f.add(INK, oval(-0.08, -0.20, 0.20, 0.07))
    f.line(CREAM, 0.13, [(-0.08, -0.20), (-0.08, 0.35)])
    f.add(RED, oval(-0.08, 0.46, 0.32, 0.32, 40), oval(0.34, -0.20, 0.11, 0.055, 18))
    f.add(CREAM, turned(oval(0, 0, 0.09, 0.05, 14), 40, -0.20, 0.58))


def guitar(f):
    """The rehearsal room of a band: an electric guitar."""
    at = lambda q: turned(q, 52, 0.02, 0.0, 1.10)
    body = [(-.80, .02), (-.77, .21), (-.63, .325), (-.46, .285), (-.33, .23), (-.20, .275), (-.04, .345), (.03, .285), (-.05, .19), (-.13, .09), (-.13, -.09), (-.06, -.17), (-.03, -.26), (-.12, -.30), (-.25, -.245), (-.38, -.24), (-.52, -.31), (-.68, -.305), (-.78, -.16)]
    f.add(CREAM, at([(u, 1.1 * v) for u, v in curve(body, 5, True)]))
    f.add(GOLD, at(rect(-.16, .56, -.058, .058)))
    f.add(CREAM, at([(.54, -.06), (.60, -.09), (.80, -.08), (.845, .03), (.78, .09), (.60, .065), (.54, .06)]))
    f.add(RED, at(rounded(-.46, -.12, -.165, .165, .04, 3)))
    f.add(INK, at(rect(-.225, -.16, -.12, .12)), at(rect(-.40, -.335, -.12, .12)), at(rect(-.62, -.54, -.12, .12)))


def key(f):
    """The key room of the parking tower: a key."""
    at = lambda q: turned(q, -45)
    f.add(INK, at(oval(-.44, 0, .36, .36, 36)), at(rect(-.20, .80, -.09, .09)), at(rounded(.40, .55, -.34, 0, .03, 2, "ab")), at(rounded(.65, .80, -.27, 0, .03, 2, "ab")))
    f.add(GOLD, at(oval(-.48, 0, .17, .17, 28)))


def torii(f):
    """The shrine on a roof: its red gate."""
    f.add("hint_slate", circle(0, 0, 1.0, 24, 218, 322))
    f.add(RED, *([(s * 0.35, -0.616), (s * 0.52, -0.616), (s * 0.46, 0.34), (s * 0.32, 0.34)] for s in (-1, 1)), rect(-0.62, 0.62, 0.00, 0.14), rect(-0.07, 0.07, 0.1, 0.36))
    f.add("hint_navy", *([(s * 0.33, -0.66), (s * 0.55, -0.66), (s * 0.535, -0.42), (s * 0.325, -0.42)] for s in (-1, 1)))
    f.add(RED, curve([(-0.64, 0.38), (-0.34, 0.31), (0.0, 0.29), (0.34, 0.31), (0.64, 0.38)]) + curve([(0.68, 0.53), (0.34, 0.44), (0.0, 0.41), (-0.34, 0.44), (-0.68, 0.53)]))
    f.add("hint_navy", curve([(-0.68, 0.49), (-0.34, 0.40), (0.0, 0.37), (0.34, 0.40), (0.68, 0.49)]) + curve([(0.73, 0.64), (0.34, 0.53), (0.0, 0.50), (-0.34, 0.53), (-0.73, 0.64)]))


def crescent(x, z, r, r2, dx, dz, n=40):
    """What is left of a round moon behind another disc of radius r2 that stands dx, dz from its middle."""
    d, t = math.hypot(dx, dz), math.degrees(math.atan2(dz, dx))
    a = math.degrees(math.acos((r * r + d * d - r2 * r2) / (2 * r * d)))
    b = math.degrees(math.acos((r2 * r2 + d * d - r * r) / (2 * r2 * d)))
    return circle(x, z, r, n, t + a, t + 360 - a) + circle(x + dx, z + dz, r2, n, t + 180 + b, t + 180 - b)[1:-1]


def moon(f):
    """An old theatre with a big paper moon between its curtains."""
    f.add(GOLD, circle(0, 0, 1.0, 24, 223, 317))
    f.add(CREAM, crescent(0.03, -0.085, 0.515, 0.44, 0.24, 0.067))
    half = curve([(0.30, 0.95), (0.38, 0.52), (0.58, 0.12), (0.74, -0.12), (0.62, -0.38), (0.55, -0.70)], 6) + circle(0, 0, 1.0, 30, -44.4, 72.5)
    folds = [([(0.50, 0.80), (0.60, 0.40), (0.76, 0.06), (0.84, -0.09)], 0.06), ([(0.72, 0.66), (0.80, 0.34), (0.90, 0.00)], 0.05), ([(0.84, -0.15), (0.74, -0.38), (0.71, -0.66)], 0.055)]
    folds = [band(curve(q), [w * math.sin(math.pi * (0.12 + 0.76 * i / (6 * len(q) - 6))) ** 0.7 for i in range(6 * len(q) - 5)]) for q, w in folds]
    f.add(RED, *([(s * a, b) for a, b in half] for s in (-1, 1)))
    f.add(WINE, *([(s * a, b) for a, b in q] for q in folds for s in (-1, 1)))
    f.add(RED, circle(0, 0, 1.0, 30, 41, 139) + [q for i in range(4) for q in curve([(-0.755 + 0.3775 * i, 0.656), (-0.755 + 0.3775 * (i + 0.5), 0.50), (-0.755 + 0.3775 * (i + 1), 0.656)], 6)[:-1]])


def drain(f):
    """The storm drain: three waves under an arch of stone."""
    arch = lambda r, a0, a1: circle(0, -0.02, r, 44, a0, a1)
    rim = lambda a, b: circle(0, 0, 1.0, 12, a, b)                       # along the edge of the face
    foot = lambda r: math.degrees(math.acos(r))
    f.add(CREAM, arch(0.80, 0, 180) + rim(180 + foot(0.80), 180 + foot(0.57)) + arch(0.57, 180, 0) + rim(360 - foot(0.57), 360 - foot(0.80)))
    f.add(INK, arch(0.572, 0, 180) + [(-0.572, -0.14), (0.572, -0.14)])
    f.add("aquarium_deep", [(-0.572, -0.10), (0.572, -0.10)] + circle(0, 0, 1.0, 24, 304.8, 235.2))
    f.line(INK, 0.032, *([(r * math.cos(math.radians(a)), r * math.sin(math.radians(a)) - 0.02) for r in (0.56, 0.775)] for a in (22, 49, 76, 104, 131, 158)))      # its stones
    f.line("aquarium_top", 0.11, *([(x, z + 0.055 * math.cos(x / 0.47 * math.tau)) for x in (0.46 * (i / 16 - 1) for i in range(33))] for z in (-0.10, -0.34, -0.58)))


def frond(base, bow, tip, w, teeth=5):
    """One leaf of a palm: a bow from base to tip, whole above and cut into teeth below."""
    at = lambda t: tuple((1 - t) ** 2 * a + 2 * (1 - t) * t * b + t * t * c for a, b, c in zip(base, bow, tip))
    side = -1 if tip[0] < base[0] else 1

    def off(t, k):
        (x, z), (a, b), (c, d) = at(t), at(max(t - 0.02, 0)), at(min(t + 0.02, 1))
        n = math.hypot(c - a, d - b)
        return x - side * (d - b) / n * k, z + side * (c - a) / n * k
    up = [off(t, 0.32 * w * math.sin(math.pi * min(1, 0.08 + t * 0.92))) for t in (i / 14 for i in range(15))]
    low = []
    for i in range(teeth):
        t = (i + 1) / (teeth + 0.4)
        low += [off(t - 0.55 / teeth, -0.30 * w), off(t, -w * (0.55 + 0.45 * math.sin(math.pi * t)))]
    return up + low[::-1]


def palm(f):
    """The palm house: a palm."""
    c = (0.07, 0.22)
    f.add(SHELL, frond(c, (-0.20, 0.24), (-0.40, -0.30), 0.20, 4), frond(c, (0.36, 0.22), (0.52, -0.34), 0.20, 4))
    f.add(CREAM, circle(0, -1.44, 0.95, 24, 55, 125))
    f.add(CREAM, band(curve([(-0.16, -0.62), (-0.10, -0.25), (0.02, 0.05), (0.07, 0.24)]), [0.21 - 0.09 * i / 18 for i in range(19)], False))
    f.add(CREAM, frond(c, (-0.36, 0.52), (-0.78, -0.04), 0.24, 4), frond(c, (0.52, 0.48), (0.84, -0.12), 0.24, 4))
    f.add(CREAM, frond(c, (-0.10, 0.70), (-0.56, 0.62), 0.20, 4), frond(c, (0.34, 0.74), (0.74, 0.46), 0.20, 4), frond(c, (0.02, 0.62), (0.20, 0.90), 0.15, 3))


def anchor(f):
    """The car ferry: an anchor."""
    f.add(CREAM, oval(0, 0.60, 0.20, 0.20, 32))
    f.add("hint_marine", oval(0, 0.60, 0.095, 0.095, 24))
    f.line(CREAM, 0.15, [(-0.34, 0.24), (0.34, 0.24)], [(0, 0.42), (0, -0.60)])
    f.add(CREAM, circle(0, -0.02, 0.70, 40, 200, 340) + circle(0, 0.16, 0.66, 40, 323, 217), *([(s * 0.74, 0.12), (s * 0.84, -0.32), (s * 0.40, -0.22)] for s in (-1, 1)))


def car(f):
    """The car park: a car from the front under a P."""
    f.add(INK, [(-0.29, 0.10), (-0.11, 0.10), (-0.11, 0.84), (-0.29, 0.84)])
    f.add(INK, [(-0.29, 0.84), (0.06, 0.84)] + circle(0.06, 0.60, 0.24, 20, 90, -90) + [(-0.29, 0.36)])
    f.add("store_deep", [(-0.11, 0.70), (0.05, 0.70)] + circle(0.05, 0.60, 0.10, 14, 90, -90) + [(-0.11, 0.50)])
    f.add(INK, rounded(-0.62, 0.62, -0.60, -0.26, 0.11, 4), curve([(-0.52, -0.30), (-0.42, -0.07), (-0.34, -0.03)], 4) + curve([(0.34, -0.03), (0.42, -0.07), (0.52, -0.30)], 4))
    f.add(INK, rounded(-0.58, -0.36, -0.72, -0.50, 0.05, 3), rounded(0.36, 0.58, -0.72, -0.50, 0.05, 3))
    f.add("store_deep", [(-0.40, -0.28), (0.40, -0.28), (0.32, -0.10), (-0.32, -0.10)])
    f.add(CREAM, oval(-0.45, -0.42, 0.095, 0.095, 22), oval(0.45, -0.42, 0.095, 0.095, 22))
    f.add("store_deep", rect(-0.24, 0.24, -0.45, -0.39))


def bag(f):
    """The department store: a shopping bag with a ribbon."""
    at = lambda q: turned(q, 0, 0.0, 0.06, 1.10)
    f.add(INK, at(band(circle(0, 0.26, 0.24, 24, 0, 180), 0.085, False)), at(rect(-0.2825, -0.1975, 0.16, 0.27)), at(rect(0.1975, 0.2825, 0.16, 0.27)))
    f.add(CREAM, at([(-0.50, -0.70), (0.34, -0.70), (0.34, 0.20), (-0.46, 0.20)]))
    f.add(SHELL, at([(0.34, -0.70), (0.52, -0.62), (0.48, 0.20), (0.34, 0.20)]))
    f.add(RED, at(rect(-0.12, 0.00, -0.70, 0.20)))
    x, z = -0.06, -0.10
    f.add(RED, *(at(curve([(x, z), (x + s * 0.17, z + 0.17), (x + s * 0.34, z + 0.15), (x + s * 0.34, z - 0.09), (x + s * 0.17, z - 0.10)], 5, True)) for s in (-1, 1)))
    f.add(WINE, at(oval(x, z, 0.085, 0.095, 18)))


def fish(f):
    """The aquarium: a fish."""
    f.add(GOLD, curve([(0.34, 0.08), (0.54, 0.26), (0.80, 0.42)], 5) + curve([(0.68, 0.18), (0.655, 0.02), (0.68, -0.14)], 4) + curve([(0.80, -0.38), (0.54, -0.22), (0.34, -0.04)], 5))
    f.add(GOLD, curve([(-0.28, 0.28), (-0.10, 0.50), (0.24, 0.62)], 5) + curve([(0.21, 0.44), (0.30, 0.16)], 4))
    f.add(GOLD, curve([(-0.14, -0.26), (0.00, -0.46), (0.26, -0.54)], 5) + curve([(0.20, -0.38), (0.24, -0.14)], 4))
    f.add(GOLD, curve([(-0.74, 0.00), (-0.54, 0.24), (-0.20, 0.37), (0.14, 0.28), (0.46, 0.04), (0.14, -0.26), (-0.20, -0.35), (-0.54, -0.22)], 6, True))
    f.add(CREAM, band(curve([(-0.155, 0.335), (-0.06, 0.02), (-0.155, -0.315)]), 0.14, False))
    f.add(CREAM, oval(-0.45, 0.07, 0.105, 0.105, 24))
    f.add(INK, oval(-0.465, 0.07, 0.06, 0.06, 18))
    f.add("aquarium_belly", oval(-0.70, 0.40, 0.075, 0.075, 18), oval(-0.55, 0.62, 0.11, 0.11, 22))


def tram(f):
    """The tram wash: a tram from the front between two brushes, its feet in foam."""
    for s in (-1, 1):
        for i in range(5):                                               # one skirt of bristles hangs over the next
            z = 0.60 - 0.27 * i
            low = [(s * (0.45 + 0.42 * k / 6), z - 0.31 - (0.0 if k % 2 else 0.055)) for k in range(7)]
            f.add(CREAM if i % 2 else "hint_blue", [(s * 0.80, z), (s * 0.52, z)] + low)
    f.add(CREAM, rounded(-0.38, 0.38, -0.12, 0.70, 0.14, 5, "cd"))
    f.add("hint_leaf", rounded(-0.40, 0.40, -0.66, -0.10, 0.05, 3, "ab"))
    f.add(INK, rounded(-0.31, 0.31, 0.00, 0.40, 0.06, 4)); f.add(GOLD, rounded(-0.265, 0.265, 0.045, 0.355, 0.03, 3))
    f.add(INK, rounded(-0.17, 0.17, 0.48, 0.60, 0.04, 3))
    f.add(CREAM, oval(-0.24, -0.33, 0.095, 0.095, 24), oval(0.24, -0.33, 0.095, 0.095, 24))
    f.add("hint_foam", *(oval(x, z, r, r, 24) for x, z, r in ((-0.62, -0.66, 0.15), (-0.42, -0.72, 0.16), (-0.18, -0.76, 0.14), (0.06, -0.78, 0.15), (0.30, -0.75, 0.15), (0.52, -0.69, 0.16), (0.70, -0.62, 0.10), (-0.48, 0.62, 0.09), (-0.33, 0.73, 0.12), (-0.13, 0.76, 0.10))))


SIGNS = {"arcade": ("hint_violet", joystick), "band": (WINE, guitar), "keys": (GOLD, key), "shrine": ("lantern_b", torii), "theatre": ("hint_navy", moon), "cistern": ("hint_slate", drain),
         "palmhouse": ("hint_green", palm), "ferry": ("hint_marine", anchor), "decks": ("store_deep", car), "store": ("hint_rose", bag), "aquarium": ("aquarium_mid", fish), "tramwash": ("hint_sky", tram)}


# ================================================================== the sign
def on_the_wall(x, y, z):
    """Where the shadow of a point falls on the front of the gate."""
    t = (F - y) / SUN[1]
    return x + t * SUN[0], z + t * SUN[2]


def hint(name):
    """The sign over a gate. name: what lies behind it, a word of SIGNS."""
    S = Place(f"hint_{name}", seed=3, palette="station")
    hang(S, name)
    return S


def hang(S, name):
    """Puts the parts of the sign into a place."""
    face, picture = SIGNS[name]
    top = Z + math.sqrt(R * R - RODS * RODS) - 0.02
    with S.part("sign shade", sun=0, cast=0, line=0) as p:               # by day: its shadow
        (a, b), (c, d) = on_the_wall(X, FRONT, Z), on_the_wall(X, FRONT + DEEP, Z)
        w = math.degrees(math.atan2(b - d, a - c))
        p.mark(circle(a, b, R, 30, w - 90, w + 90) + circle(c, d, R, 30, w + 90, w + 270), F, "hint_shade", 0.02)
        h, t = 0.055, 0.04
        (x0, z), (x1, _) = on_the_wall(X - ENDS, Y, BAR), on_the_wall(X + ENDS, Y, BAR)
        p.mark(rect(x0, x1, z - h, z + h), F, "hint_shade", 0.02)
        for x in (X - RODS, X + RODS):                                   # down to where the shadow of the box begins
            u, _ = on_the_wall(x, Y, BAR)
            p.mark(rect(u - t, u + t, d + math.sqrt(R * R - (u - c) ** 2), z - h), F, "hint_shade", 0.02)
        for x in (X - ARMS, X + ARMS):
            u, _ = on_the_wall(x, Y, BAR)
            p.mark([(x - t, BAR - h), (x + t, BAR - h), (u + t, z + h), (u - t, z + h)], F, "hint_shade", 0.02)
    with S.part("sign light", sun=0, cast=0, line=0) as p:               # from dusk to dawn: its light
        p.mark([(X + a, max(Z + b, HIGH + 0.50)) for a, b in circle(0, 0, 1.24, 64)], F, "hall_pool", 0.03)
    with S.part("sign bar", cast=0) as p:
        for x in (X - ARMS, X + ARMS):                                   # (they end just short of the bar, or their round ends would be drawn on it)
            p.cyl((x, F - 0.04, BAR), (x, F, BAR), 0.125, "deck", 20)
            p.cyl((x, Y + 0.16, BAR), (x, F - 0.04, BAR), 0.04, "deck", 16)
        p.cyl((X - ENDS, Y, BAR), (X + ENDS, Y, BAR), 0.055, "deck", 16)
        for x in (X - RODS, X + RODS):
            p.cyl((x, Y, top), (x, Y, BAR - 0.05), 0.04, "deck", 16)
    with S.part("sign box", cast=0) as p:
        p.extrude(circle(X, Z, R, 64), "xz", FRONT, FRONT + DEEP, "frame", smooth=True)
    with S.part("sign face", sun=0, cast=0, line=0) as p:
        p.mark(circle(X, Z, FACE, 64), FRONT, face)
        picture(Picture(p))
