"""The car park: ramps that lead up and back, round an open well with a red tree in it. REBUILD=1 art/place.sh decks

Its grid is game/rooms/decks_01.json. x and height are the cells of the room, height 0 is the street on the left.
The way: from the street down into the hall, up the first ramp to its landing, back over the second deck, up the second ramp,
and along the roof, which lies as high as the upper street behind it. A red line runs along the front of everything that belongs to it.
Three tones make every picture: near-black ceilings and foundations, one pale warm wall, and the misty city in one wide opening.
"""
import inspect
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cars
from parts import door, drinks, gantry, letters, neon, poster, runner, sag, shutter, smooth, stroke, tank, window, windows, word
from place_kit import RIM, Place, bend, circle, rect, rounded

S = Place("decks", seed=33, palette="station")
S.wide(68)
S.mirror(-4, 72, -3, 24, deep=6.0)
S.doors(0, 68, 14)
S.dry(9, 19, 10.9, -8, 12); S.dry(19, 38, 13.9, -8, 12); S.dry(42, 72, 13.9, -8, 12)
F, LANE, BACK = -1.5, 4.6, 12.0                                            # the front of all floors, the end of the lane, the back wall
TURN = 9.6                                                                 # the wall behind the two bends
ROUND = 5.0                                                                # behind this the cars go on, round the bend and up
HALL, DECK, ROOF = -2, 6, 14
LEFT, RIGHT = (9.4, 38.0), (42.0, 72.0)                                    # the two halves of the building, with the well between them
POSTS = (17.5, 27.0, 37.3, 42.7, 52.5)                                     # where the columns stand
FRONT = [(-9, 0), (9, 0), (15, HALL), (43, HALL), (58, 3), (74, 3)]        # the way as far as the first bend
SECOND = [(9, 11), (17, 11), (32, DECK), (38, DECK)]                       # and as far as the second one
SUN = 0.80 / 0.92                                                          # how far to the right a ray of light comes from, for every cell of height


def at(line, x):
    for (a, b), (c, d) in zip(line, line[1:]):
        if a <= x <= c and c > a:
            return b + (d - b) * (x - a) / (c - a)
    return line[-1][1] if x > line[-1][0] else line[0][1]


def piece(line, x0, x1):
    """A part of a line."""
    return [(x0, at(line, x0))] + [q for q in line if x0 < q[0] < x1] + [(x1, at(line, x1))]


# ================================================================== light and shadow, as patches one can see through
def cut(q, x0, x1, z0, z1):
    """What of a convex shape lies inside a rectangle."""
    for k, lim, s in ((0, x0, 1), (0, x1, -1), (1, z0, 1), (1, z1, -1)):
        out = []
        for a, b in zip(q, q[1:] + q[:1]):
            u, v = s * (a[k] - lim), s * (b[k] - lim)
            if u >= 0:
                out.append(a)
            if u * v < 0:
                t = u / (u - v)
                out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
        q = out
    return q


def slanted(p, x, w, y, x0, x1, z0, z1, mat="hall_sun", lift=0.02):
    """A broad slanted band of light on a wall, from floor to ceiling. x: its left end at the foot of the wall. It ends where the wall ends."""
    q = cut([(x, z0), (x + w, z0), (x + w + SUN * (z1 - z0), z1), (x + SUN * (z1 - z0), z1)], x0, x1, z0, z1)
    if len(q) > 2:
        p.mark(q, y, mat, lift)


def lit_wall(p, x, y, z0, top, w, x0=-99, x1=99):
    """What a lamp close to a wall lays on it: an arch that opens towards the floor."""
    q = [(x + w * i / 12, top - (top - z0) * (i / 12) ** 2) for i in range(12, -13, -1)]
    q = [(min(max(a, x0), x1), b) for a, b in q]
    p.mark([q[-1]] + q[:-1], y, "hall_pool", 0.022)


def wall_lamp(p, x, y, z, w=1.0):
    p.box(x - w / 2, x + w / 2, y - 0.34, y, z, z + 0.16, "frame", bottom="lamp", front="lamp")


def lit_floor(p, x, y, z, a=3.0, b=2.5, line=None):
    """And on the floor below it. line: the ground, where it is a slope."""
    h = (lambda u: at(line, u)) if line else (lambda u: z)
    p.poly([(x + a * math.cos(math.tau * i / 28), y + b * math.sin(math.tau * i / 28), h(x + a * math.cos(math.tau * i / 28)) + 0.012) for i in range(28)], "hall_pool")


def lamp(p, x, y, z, hang, w=2.3):
    """A strip light on two rods."""
    p.box(x - w / 2, x + w / 2, y - 0.17, y + 0.17, z, z + 0.15, "frame"); p.box(x - w / 2 + 0.07, x + w / 2 - 0.07, y - 0.12, y + 0.12, z - 0.11, z, "lamp")
    for s in (-1, 1):
        p.box(x + s * w * 0.34 - 0.025, x + s * w * 0.34 + 0.025, y - 0.025, y + 0.025, z + 0.15, hang, "frame")


def shine(p, x, y, z, foot, w=2.2, wide=5.6):
    """The light in the air under it."""
    p.mark([(x - wide / 2, foot), (x + wide / 2, foot), (x + w / 2, z), (x - w / 2, z)], y, "hall_cone")


def lamps(name, xs, z, foot, ceiling, line=None):
    """A row of lamps over the lane, with what they light."""
    with S.part(name, sun=0) as p:
        for x in xs:
            lamp(p, x, 1.9, z, ceiling)
    with S.part(name + ", light", sun=0, floor=1) as p:
        for x in xs:
            lit_floor(p, x, 1.6, foot, line=line)
    with S.part(name + ", light in the air", sun=0) as p:
        for x in xs:
            shine(p, x, 1.9, z - 0.11, at(line, x) if line else foot)


# ================================================================== the pieces every floor is made of
def red_line(p, line, drop=0.40, thick=0.17):
    """Marks the way."""
    p.mark([(x, z - drop) for x, z in line] + [(x, z - drop - thick) for x, z in line[::-1]], F, "stripe", 0.01)


def rings(p, line, x0, x1, ys=(0.35, 1.9, 3.45), step=1.5, r=0.40):
    """Rings pressed into the concrete of a ramp, so nobody slips."""
    n = round((x1 - x0) / step)
    for j, y in enumerate(ys):
        for i in range(n):
            c = x0 + (i + (0.25 if j % 2 else 0.75)) * step
            p.wire([(c + r * math.cos(math.tau * k / 14), y + r * math.sin(math.tau * k / 14), at(line, c + r * math.cos(math.tau * k / 14)) + 0.006) for k in range(15)], 0.26)


def foundation(name, line, x0, x1, low, first, step=6.0, w=1.05):
    """The dark wall under a floor, set back a little, with pillars."""
    with S.part(name) as p:
        p.below(piece(line, x0, x1), F + 0.20, LANE - 0.2, low, "under")
        x = first
        while x + w < x1:
            p.extrude([(x, low), (x + w, low), (x + w, at(line, x + w) - 0.80), (x, at(line, x) - 0.80)], "xz", F + 0.05, F + 0.20, "under", back=False)
            x += step
        for _ in range(round((x1 - x0) * 0.45)):
            u = S.rng.uniform(x0 + 0.3, x1 - 0.3)
            p.drip(u, at(line, u) - 0.84, F + 0.20, min(S.rng.uniform(0.4, 1.7), max(at(line, u) - 0.9 - low, 0.1)), "under_drip")


def ceiling(name, x0, x1, z, posts, y1=BACK):
    """What a deck looks like from below: almost black, so the bright wall and the lamps stand out."""
    with S.part(name) as p:
        p.box(x0 + 0.05, x1 - 0.05, F + 0.04, y1, z - 0.10, z + 0.25, "hall_dark", skip="t")
        for x in posts:
            p.box(x - 0.42, x + 0.42, F + 0.40, y1, z - 0.66, z - 0.10, "hall_dark", skip="t")
        p.box(x0 + 0.05, x1 - 0.05, 5.0, 5.8, z - 0.66, z - 0.10, "hall_dark", skip="t")
        p.tube([(x0, 3.4, z - 0.36), (x1, 3.4, z - 0.36)], 0.13, "far_b", 10)
        for x in [x for x in (13.2, 21.0, 30.6, 34.4, 45.8, 49.6, 58.2, 63.0) if x0 < x < x1]:
            p.cyl((x, 3.4, z - 0.36), (x + 0.2, 3.4, z - 0.36), 0.19, "far_b", 10)


def columns(name, posts, z0, z1, band, level):
    with S.part(name) as p:
        for x in posts:
            p.box(x - 0.45, x + 0.45, 4.95, 5.85, z0, z1, "hall_post"); p.box(x - 0.48, x + 0.48, 4.92, 5.88, z0, z0 + 0.5, "hall_dark", skip="tb")
            p.mark(rect(x - 0.45, x + 0.45, z0 + 1.45, z0 + 2.95), 4.95, band)
            for s, k in ((-1, "rfkbt"), (1, "lfkbt")):
                p.box(min(x + s * 0.45, x + s * 0.455), max(x + s * 0.45, x + s * 0.455), 4.95, 5.85, z0 + 1.45, z0 + 2.95, band, skip=k)
            p.mark(rect(x + 0.14, x + 0.45, z0 + 0.5, z1 - 0.66), 4.95, "hall_sun", 0.03)
            p.drip(x - 0.25, z1 - 0.7, 4.95, 1.0, "stone_drip")
    for i, x in enumerate(posts):
        with S.part(f"{name} {level}{i}", reads=1) as p:
            letters(p, level, [x], z0 + 1.75, 0.9, 4.95, "hall_line", 0.17)


def wall_behind(name, x0, x1, z0, z1, holes=(), stripe=None):
    """The pale wall at the back. holes: from x, to x, from height, to height, open to the city. stripe: a line of colour along it."""
    with S.part(name) as p:
        p.extrude([rect(x0, x1, z0, z1)] + [rect(*h) for h in holes], "xz", BACK, BACK + 0.4, "hall_wall", side="hall_wall")
        for a, b, c, d in holes:
            p.box(a - 0.1, b + 0.1, BACK - 0.16, BACK + 0.5, c - 0.10, c + 0.06, "hall_post", skip="k")
            p.tube([(a, BACK + 0.1, c + 0.62), (b, BACK + 0.1, c + 0.62)], 0.06, "rail", 6)
            n = max(2, round((b - a) / 3.4))
            for i in range(1, n):
                u = a + (b - a) * i / n
                p.box(u - 0.05, u + 0.05, BACK + 0.05, BACK + 0.15, c, c + 0.6, "rail")
        if stripe:
            a = x0
            for h in sorted(holes) + [(x1, x1, 0, 0)]:
                if h[0] - a > 0.3:
                    p.mark(rect(a, h[0], z0 + 1.46, z0 + 1.94), BACK, stripe)
                a = h[1]


def bays(p, z, xs, y0=5.95, y1=11.6, blocks=True):
    """White lines on the floor, and blocks for the wheels."""
    for x in xs:
        p.poly([(x - 0.07, y0, z + 0.006), (x + 0.07, y0, z + 0.006), (x + 0.07, y1, z + 0.006), (x - 0.07, y1, z + 0.006)], "hall_line")
    if blocks:
        for a, b in zip(xs, xs[1:]):
            p.box((a + b) / 2 - 0.8, (a + b) / 2 + 0.8, y1 - 0.5, y1 - 0.25, z, z + 0.2, "hall_post", skip="b")


def painted_arrow(p, x, y, z, k=1.0, way=1):
    """On the floor of the lane, in the red that marks the way everywhere."""
    q = [(-1.5, -0.16), (0.3, -0.16), (0.3, -0.50), (1.5, 0.0), (0.3, 0.50), (0.3, 0.16), (-1.5, 0.16)]
    r = [(x + way * a * k, y + b * k, z + 0.006) for a, b in q]
    p.face(p.pts(r if way > 0 else r[::-1]), "hall_red")


def oil(p, x, y, z, w=0.9):
    """Where a car has stood for years."""
    r = S.rng
    p.poly([(x + w * r.uniform(0.7, 1.05) * math.cos(math.tau * i / 14), y + 0.55 * w * r.uniform(0.7, 1.05) * math.sin(math.tau * i / 14), z + 0.009) for i in range(14)], "hall_shade")


def mind_the_gap(p, a, b, z, mat="hazard", y1=LANE):
    """Paint on the floor at an open edge."""
    n = round((b - a) / 0.55)
    for i in range(n):
        u = a + (b - a) * i / n
        p.poly([(u, F + 0.16, z + 0.007), (u + 0.27, F + 0.16, z + 0.007), (u + 0.27, y1, z + 0.007), (u, y1, z + 0.007)], mat)


def turn_back(p, way, y, w=0.42, mat="hall_red"):
    """An arrow that goes round a corner."""
    stroke(p, way, w, y, mat)
    e, f = way[-1], way[-2]
    d, k = ((e[0] - f[0]) / math.dist(e, f), (e[1] - f[1]) / math.dist(e, f)), 2.0 * w
    p.mark([(e[0] - d[1] * k, e[1] + d[0] * k), (e[0] + d[0] * 1.6 * k, e[1] + d[1] * 1.6 * k), (e[0] + d[1] * k, e[1] - d[0] * k)], y, mat)


def along(p, a, b, w, y, mat):
    """A straight arrow from a to b, on a wall."""
    turn_back(p, [a, b], y, w, mat)


def cone(p, x, y, z, k=1.0):
    p.box(x - 0.26 * k, x + 0.26 * k, y - 0.26 * k, y + 0.26 * k, z, z + 0.06 * k, "vend")
    p.lathe(x, y, [(0.20 * k, z + 0.06 * k), (0.135 * k, z + 0.36 * k), (0.09 * k, z + 0.54 * k), (0.045 * k, z + 0.76 * k)], "vend", 16, sides=["vend", "cloth", "vend"])


BODIES = "body" in inspect.signature(cars.front).parameters


def parked(p, x, y, z, mat, body="saloon", **how):
    """A car with its nose or its tail to the lane."""
    cars.front(p, x, y, z, mat, **(dict(body=body) if BODIES else {}), **how)


def island(name, x0, x1, z, way, x):
    """The kerb in the middle of a bend: cars go round it, she climbs it. It stands right below the edge of the next floor.
    way: where its sign points, away from the end wall. That is right for those who go up and for those who come down. x: where it stands."""
    h = z + 1
    with S.part(name, floor=1) as p:
        p.slab([(x0, F), (x1, F), (x1, 2.5), (x0, 2.5)], h, 1.0, top="stone", side="cloth")
        p.stripes(x0 + 0.02, x1 - 0.18, z + 0.10, z + 1 - RIM - 0.04, F, "hazard", 4, 0.30)
    with S.part(name + ", post") as p:
        y = 1.5
        p.cyl((x, y, h), (x, y, h + 1.75), 0.06, "frame", 8); p.cyl((x, y - 0.10, h + 1.85), (x, y, h + 1.85), 0.52, "coping", 28); p.mark(circle(x, h + 1.85, 0.43, 28), y - 0.10, "hall_teal", 0.012)
    with S.part(name + ", arrow") as p:
        along(p, (x - way * 0.26, h + 1.85), (x + way * 0.06, h + 1.85), 0.11, 1.388, "cloth")


# ================================================================== the street
def street():
    with S.part("street", floor=1) as p:
        p.ground(piece(FRONT, -9, 12), F, LANE, top="asphalt", ramp="asphalt", smooth=True)
        p.box(-9, 9.0, LANE, 7.4, -0.4, 0, "asphalt", skip="fklr")
        p.chips(-8, 8.2, -RIM, F, "edge", 0.8)
        red_line(p, piece(FRONT, 9.3, 12))
        for x in (-6.4, -2.6, 1.2, 5.0):                                   # a worn line down the middle of the road
            p.poly([(x, 1.62, 0.005), (x + 2.0, 1.62, 0.005), (x + 2.0, 1.80, 0.005), (x, 1.80, 0.005)], "street_line")
        for q in ([(2.6, -0.5), (3.5, 0.2), (3.8, 1.0)], [(7.4, 2.4), (6.9, 3.2), (7.3, 4.0)]):
            p.wire([(a, b, 0.006) for a, b in q], 0.45)
        for r in (0.6, 0.48):                                              # a manhole
            p.wire([(3.0 + r * math.cos(math.tau * i / 26), 3.2 + 0.9 * r * math.sin(math.tau * i / 26), 0.006) for i in range(27)], 0.55)
    with S.part("kerb") as p:
        p.box(-9, 8.95, 6.1, 6.32, 0, 0.16, "coping"); p.box(-9, 8.95, 6.32, 7.4, 0, 0.13, "stone")
        for x in range(-8, 9, 2):
            p.wire([(x + 0.4, 6.09, 0), (x + 0.4, 6.09, 0.16)], 0.4)
    foundation("below", FRONT, -9, 74, -14, -8)


def across_the_street():
    """The house on the other side: somebody is always awake there."""
    y = 7.4
    with S.part("house across the street") as p:
        p.box(-9, 8.7, y, 13, 0, 15.4, "brick"); p.box(-9.1, 8.85, y - 0.16, 13.1, 15.4, 15.7, "stone"); p.box(-9, 8.75, y - 0.08, y, 3.6, 3.8, "stone", skip="k")
        for x, h in ((1.7, 1.5), (4.6, 0.9), (4.75, 1.9), (7.8, 1.2)):
            p.drip(x, 15.4, y, h, "brick_drip")
        for x, h in ((3.2, 0.6), (6.9, 0.9)):
            p.drip(x, 3.6, y, h, "brick_drip")
        p.crack(7.9, 8.0, y, 0.8); p.mark(p.blot(4.5, 7.3, 0.6, 0.8, 18), y, "brick_flake")
        shutter(p, 1.9, 4.6, 0.13, 2.7, y); door(p, 5.7, 0.13, y, 1.15, 2.4, "deck"); poster(p, 7.3, 1.0, 0.8, 1.2, y, S.rng)
        windows(p, S, (2.5, 5.7), (4.7, 8.6, 12.2), 1.7, 1.9, y, 0.55, 0.5)
        p.tube([(8.3, y - 0.14, 0.13), (8.3, y - 0.14, 15.4)], 0.09, "pipe", 8)


def booth():
    """The ticket booth. A cat lives in it."""
    x0, x1, y0, y1 = 4.15, 6.85, 0.55, 2.35
    with S.part("booth") as p:
        p.box(x0, x1, y0, y1, 0, 1.02, "cloth_b"); p.box(x0 - 0.05, x1 + 0.05, y0 - 0.10, y1 + 0.05, 1.02, 1.12, "coping"); p.box(x0 - 0.04, x1 + 0.04, y0 - 0.04, y1 + 0.04, 0, 0.16, "stone")
        p.mark(rect(x0, x1, 0.44, 0.70), y0, "cloth")
        for a in (x0, x1 - 0.13):
            for b in (y0, y1 - 0.13):
                p.box(a, a + 0.13, b, b + 0.13, 1.12, 2.62, "frame")
        p.box(x0, x1, y0, y0 + 0.13, 2.48, 2.62, "frame"); p.box(5.42, 5.52, y0 + 0.02, y0 + 0.12, 1.12, 2.48, "frame")
        p.box(x0 - 0.04, x1 + 0.04, y0 - 0.04, y1 + 0.04, 2.62, 2.90, "cloth_b")
    with S.part("light in the booth", sun=0, line=0.85) as p:
        p.box(x0 + 0.1, x1 - 0.1, y1 - 0.16, y1 - 0.06, 1.12, 2.62, "warm"); p.box(x0 + 0.1, x0 + 0.16, y0 + 0.13, y1 - 0.1, 1.12, 2.62, "warm_dark"); p.box(x1 - 0.16, x1 - 0.1, y0 + 0.13, y1 - 0.1, 1.12, 2.62, "warm_dark")
        p.box(x0 + 0.13, x1 - 0.13, y0 + 0.1, y1 - 0.1, 2.56, 2.61, "warm_deep")
        p.box(4.45, 5.25, y1 - 0.2, y1 - 0.16, 1.62, 2.3, "warm_glare")                                    # the prices
        for z in (1.8, 1.95, 2.1):
            p.wire([(4.55, y1 - 0.21, z), (5.1, y1 - 0.21, z)], 0.5)
        p.box(6.25, 6.55, 1.5, 1.8, 1.12, 1.5, "warm_dark"); p.mark(rounded(6.28, 6.52, 1.2, 1.45, 0.04, 2), 1.5, "crt_glow")
    with S.part("cat", line=0.8, sun=0) as p:                              # asleep on the counter
        c, z, y = 5.95, 1.12, 0.75
        p.extrude([(c - 0.40, z), (c + 0.36, z), (c + 0.42, z + 0.12), (c + 0.34, z + 0.26), (c + 0.12, z + 0.33), (c - 0.14, z + 0.30), (c - 0.22, z + 0.24), (c - 0.22, z + 0.34), (c - 0.29, z + 0.27), (c - 0.38, z + 0.27),
                   (c - 0.44, z + 0.34), (c - 0.46, z + 0.20), (c - 0.46, z + 0.07)], "xz", y, y + 0.2, "cloth")
        p.wire([(c - 0.42, y - 0.01, z + 0.15), (c - 0.385, y - 0.01, z + 0.13), (c - 0.35, y - 0.01, z + 0.15)], 0.7); p.wire([(c - 0.30, y - 0.01, z + 0.15), (c - 0.265, y - 0.01, z + 0.13), (c - 0.23, y - 0.01, z + 0.15)], 0.7)
        p.mark([(c + 0.02, z + 0.31), (c + 0.12, z + 0.33), (c + 0.24, z + 0.30), (c + 0.18, z + 0.18), (c + 0.05, z + 0.2)], y, "cloth_c", 0.01)
        p.tube(bend([(c + 0.34, y + 0.02, z + 0.05), (c + 0.50, y - 0.04, z - 0.10), (c + 0.44, y - 0.06, z - 0.34)], 0.12, 4), 0.045, "cloth", 7)
    with S.part("booth roof", floor=2) as p:
        p.box(4, 7, -0.74, 2.6, 3 - RIM, 3, "deck_lip", top="fascia", bottom="ceil"); p.box(4.02, 6.98, -0.70, -0.62, 2.70, 3 - RIM, "cloth_b")
    with S.part("barrier") as p:                                           # it stands open
        p.box(7.62, 8.02, 1.1, 1.55, 0, 1.12, "vend_a"); p.box(7.56, 8.08, 1.04, 1.61, 1.12, 1.22, "frame")
        a = math.radians(101)
        c, s = math.cos(a), math.sin(a)
        for i in range(8):
            q = [(7.82 + u * c - v * s, 0.98 + u * s + v * c) for u, v in ((i * 0.5, -0.075), (i * 0.5 + 0.5, -0.075), (i * 0.5 + 0.5, 0.075), (i * 0.5, 0.075))]
            p.extrude(q, "xz", 0.96, 1.06, "stripe" if i % 2 else "cloth")
        p.cyl((7.82, 0.94, 0.98), (7.82, 1.10, 0.98), 0.14, "frame", 14)


def sign():
    """The big P over the way in, on the corner of the building."""
    x, y, z0, z1, w = 7.40, 0.9, 5.3, 8.5, 2.5
    with S.part("P box") as p:
        p.box(x - w / 2, x + w / 2, y, y + 0.42, z0, z1, "neon_box")
        q = rounded(x - w / 2 + 0.10, x + w / 2 - 0.10, z0 + 0.10, z1 - 0.10, 0.28, 5)
        k = rounded(x - w / 2 + 0.19, x + w / 2 - 0.19, z0 + 0.19, z1 - 0.19, 0.22, 5)
        for i in range(len(q)):
            j = (i + 1) % len(q)
            p.mark([q[i], q[j], k[j], k[i]], y, "neon_a")
        for z in (z0 + 0.7, z1 - 0.7):
            p.box(x + w / 2, 9.2, y + 0.14, y + 0.28, z - 0.07, z + 0.07, "frame")
    with S.part("P", reads=1) as p:
        letters(p, "P", [x], z0 + 1.02, 1.75, y, "neon_a", 0.17)
    with S.part("P arrow", when=1) as p:
        along(p, (x - 0.62, z0 + 0.58), (x + 0.36, z0 + 0.58), 0.15, y, "neon_b")
    with S.part("P car", when=2) as p:                                     # who leaves here needs no arrow that points back in
        a, b = x, z0 + 0.42
        stroke(p, [(a + u, b + v) for u, v in ((-0.42, 0), (0.42, 0))], 0.07, y, "neon_b"); stroke(p, [(a + u, b + v) for u, v in ((-0.80, 0), (-0.84, 0.24), (-0.52, 0.32), (-0.30, 0.60), (0.34, 0.60), (0.56, 0.32), (0.86, 0.26), (0.82, 0))], 0.07, y, "neon_b")
        for u in (-0.60, 0.60):
            c = [(a + u + 0.15 * math.cos(math.tau * i / 16), b + 0.15 * math.sin(math.tau * i / 16)) for i in range(17)]
            stroke(p, c, 0.07, y, "neon_b")


# ================================================================== the hall
def hall():
    z = HALL
    with S.part("hall floor", floor=1) as p:
        p.ground([(12, -1), (15, z), (43, z)], F, LANE, top="hall_floor", ramp="hall_floor", smooth=True)
        p.box(LEFT[0], 56.4, LANE, BACK, z - 0.3, z, "hall_floor", skip="fklr")
        p.chips(16, 42.4, z - RIM, F, "edge", 0.8)
        red_line(p, piece(FRONT, 12, 43))
        p.poly([(11.92, F + 0.1, -0.96), (12.2, F + 0.1, -1.055), (12.2, LANE, -1.055), (11.92, LANE, -0.96)], "frame")   # where the rain is caught
        bays(p, z, (18.6, 21.4, 24.2)); bays(p, z, (32.2, 35.0)); bays(p, z, (43.9, 46.7, 49.5))
        for x, y, w in ((24.7, 1.3, 0.8), (33.2, 2.4, 1.0), (29.4, 7.6, 1.0), (17.0, 2.9, 0.6)):
            oil(p, x, y, z, w)
    for w, s in ((1, 1), (2, -1)):
        with S.part(f"hall floor, arrow {w}", when=w, floor=1) as p:
            painted_arrow(p, 34.6, 2.9, z, 1.0, s); painted_arrow(p, 16.9, 0.9, z, 0.9, s)
    wall_behind("back of the hall", LEFT[0], LEFT[1], z, 5, [(18.3, 36.8, -0.8, 4.25)], "hall_teal")
    wall_behind("back of the hall, right", RIGHT[0], 56.02, z, 5, [(43.6, 52.0, -0.8, 4.25)], "hall_teal")
    with S.part("light in the hall", sun=0) as p:
        slanted(p, 9.6, 4.3, BACK, LEFT[0], 18.2, z, 4.34); slanted(p, 14.9, 0.9, BACK, LEFT[0], 18.2, z, 4.34)
        for x in (11.6, 15.6):
            lit_wall(p, x, BACK, z, 4.2, 2.6, LEFT[0], 18.2); wall_lamp(p, x, BACK, 4.2)
    columns("hall columns", POSTS, z, 5, "hall_teal", "1")
    ceiling("under the second deck", 9, LEFT[1], 5, (17.5, 27.0, 37.3)); ceiling("under the second deck, right", RIGHT[0], 56, 5, (42.7, 52.5))
    lamps("hall lamps", (24.4, 31.6), 3.45, z, 4.9); lamps("hall lamp", (12.9,), 3.45, z, 4.9, FRONT)
    with S.part("machines") as p:
        drinks(p, 14.10, 5.1, 5.85, z, "stripe", "vend_a"); drinks(p, 15.45, 5.1, 5.85, z)
        p.cyl((13.72, 5.5, z), (13.72, 5.5, z + 0.8), 0.23, "unit", 16); p.cyl((13.72, 5.5, z + 0.8), (13.72, 5.5, z + 0.86), 0.25, "frame", 16)
    cars.side(S, "taxi", 20, 23, z, "hall_cab", taxi=True)
    cars.van(S, "van", 26, 31, z, "hall_cream", "hall_teal")
    with S.part("parked in the hall", line=0.9) as p:
        parked(p, 19.9, 6.4, z, "navy_edge", "estate", tail=True); parked(p, 24.8, 6.5, z, "hall_teal", "kei"); parked(p, 33.6, 6.4, z, "hall_car", "saloon"); parked(p, 45.3, 6.4, z, "hall_cream", "kei", tail=True)
    hanging_sign("first sign", 19.9, 2.2, 1.35, 4.9, "2", "OUT"); hanging_sign("hall sign", 34.6, 1.6, 1.25, 4.9, "2", "OUT")


def hanging_sign(name, x, y, z, top, up, down, way=1):
    """A sign over the lane. It says one thing to somebody who goes up, and another to somebody who comes down. way: -1 where up is to the left."""
    w, h = 3.5, 1.05
    m = z + h / 2
    with S.part(name) as p:
        p.box(x - w / 2, x + w / 2, y, y + 0.16, z, z + h, "hall_teal"); p.box(x - w / 2 - 0.05, x + w / 2 + 0.05, y - 0.03, y + 0.19, z + h, z + h + 0.07, "frame")
        for s in (-1, 1):
            p.box(x + s * 1.3 - 0.03, x + s * 1.3 + 0.03, y + 0.05, y + 0.11, z + h + 0.07, top, "frame")
    with S.part(name + ", up", when=1) as p:
        along(p, (x - way * 0.1, m), (x + way * 0.90, m), 0.15, y, "hall_line")
    with S.part(name + ", up, what", when=1, reads=1) as p:
        letters(p, up, [x - way * 0.95], z + 0.17, 0.72, y, "hall_line", 0.17)
    with S.part(name + ", down", when=2) as p:
        along(p, (x - way * 0.25, m), (x - way * 0.95, m), 0.15, y, "hall_line")
    with S.part(name + ", down, what", when=2, reads=1) as p:
        letters(p, down, [x + way * 0.65], z + 0.24, 0.58, y, "hall_line", 0.17)


# ================================================================== the well with the tree
def bough(p, x, y, z, w, h, mat):
    """One flat cloud of leaves: jagged all round, flatter below."""
    r, n = S.rng, 2 * round(9 + 3.2 * w)
    a0, pts = r.uniform(0, 1), []
    for i in range(n):
        a = math.tau * (i + a0) / n
        lump = 1 + 0.10 * math.sin(3 * a + 7 * a0) + 0.06 * math.sin(5 * a + 3 * x)       # it swells here and there
        k = lump * (1.0 if i % 2 else 0.86 - 0.10 / w) * r.uniform(0.95, 1.05) * (0.70 if math.sin(a) < -0.2 else 1.0)
        pts.append((x + w / 2 * k * math.cos(a), z + h / 2 * k * math.sin(a)))
    p.extrude(pts, "xz", y, y + 0.2, mat, back=False)
    for _ in range(round(1.2 * w)):
        u, v = x + r.uniform(-0.34, 0.34) * w, z + r.uniform(-0.18, 0.28) * h
        p.wire([(u, y - 0.01, v), (u + 0.13, y - 0.01, v + 0.11), (u + 0.26, y - 0.01, v + 0.02)], 0.5)


def well():
    x, y, z = 40.0, 3.9, HALL
    with S.part("planter") as p:
        p.lathe(x, y, [(1.62, z), (1.66, z + 0.62), (1.66, z + 0.80), (1.36, z + 0.80), (1.36, z + 0.62)], "stone", 40, sides=["stone", "coping", "coping", "stone"])
        p.lathe(x, y, [(1.36, z + 0.5), (1.34, z + 0.66)], "trunk", 30)
    with S.part("tree") as p:
        p.tube(bend([(x, y, z + 0.6), (x + 0.34, y, z + 2.2), (x - 0.35, y, z + 4.6), (x + 0.22, y, z + 7.2), (x - 0.15, y, z + 10.4), (x + 0.15, y, z + 13.6), (x, y, z + 18.4)], 1.2), 0.34, "trunk", 12, r2=0.05)
        for q, r in (([(-0.05, 1.4), (-1.2, 2.5), (-2.3, 2.9)], 0.13), ([(-0.3, 2.2), (1.1, 3.0), (2.4, 3.4)], 0.13), ([(0.05, 7.2), (-1.0, 9.1), (-2.2, 11.0)], 0.13), ([(-0.1, 8.0), (1.1, 9.6), (2.3, 11.3)], 0.13),
                     ([(-0.05, 9.4), (-0.8, 11.1), (-1.4, 12.6)], 0.09), ([(0.05, 9.9), (0.8, 11.4), (1.4, 12.8)], 0.09), ([(0.1, 12.0), (-0.8, 13.9), (-1.3, 15.3)], 0.08), ([(0.1, 12.4), (0.8, 14.2), (1.3, 15.8)], 0.08)):
            p.tube(bend([(x + u, y - 0.1 * i, h) for i, (u, h) in enumerate(q)], 0.6), r, "trunk", 8, r2=0.035)
        for u, l in ((200, 0.9), (250, 0.7), (320, 0.9)):                 # roots
            p.tube([(x, y, z + 0.9), (x + l * math.cos(math.radians(u)), y + l * math.sin(math.radians(u)), z + 0.66)], 0.13, "trunk", 7, r2=0.04)
    with S.part("leaves", line=0.7) as p:                                  # two boughs in the hall, the crown under the roof, and its top above it. Where she jumps over the shaft there are none
        for u, d, h, w, k in ((-2.35, 0.35, 2.75, 3.3, 1.5), (2.3, 0.35, 3.15, 3.2, 1.4), (-1.9, 0.55, 11.0, 4.2, 1.9), (1.9, 0.55, 11.2, 4.4, 1.9), (0.0, 0.60, 12.3, 6.2, 2.6), (-1.2, 0.55, 13.5, 4.2, 1.9), (1.3, 0.55, 13.7, 3.8, 1.8),
                              (-0.4, 0.50, 15.6, 4.9, 2.3), (0.6, 0.50, 16.9, 3.9, 1.9)):
            bough(p, x + u, y + d, h, w, k, "hall_leaf_b")
        for u, d, h, w, k in ((-2.5, -0.35, 3.05, 3.0, 1.3), (2.5, -0.35, 3.5, 2.9, 1.2), (-2.5, -0.40, 11.4, 3.5, 1.6), (2.4, -0.55, 11.7, 3.4, 1.6), (0.2, 0.10, 11.6, 3.2, 1.5), (-1.4, -0.45, 12.8, 3.6, 1.7), (1.6, -0.40, 13.1, 3.3, 1.6),
                              (0.0, -0.35, 14.0, 3.0, 1.5), (-1.3, -0.30, 15.4, 3.0, 1.6), (1.3, -0.30, 15.9, 2.9, 1.6), (-0.1, -0.2, 17.3, 3.0, 1.6)):
            bough(p, x + u, y + d, h, w, k, "hall_leaf")
        fallen(p, 35.2, 43.6, HALL, 14, -1.1, 6.0); fallen(p, 35.6, 37.7, DECK, 3, -1.0, 4.0); fallen(p, 42.4, 44.4, DECK, 3, -1.0, 4.0); fallen(p, 35.8, 37.8, ROOF, 3, -1.0, 4.0); fallen(p, 42.3, 44.6, ROOF, 3, -1.0, 4.0)
    with S.part("light in the well", sun=0) as p:                          # the one place where the sun comes down
        for u, w in ((36.2, 1.5), (38.4, 0.7)):
            q = cut([(u, HALL), (u + w, HALL), (u + w + SUN * 15.9, ROOF - 0.1), (u + SUN * 15.9, ROOF - 0.1)], 38.05, 41.95, HALL, ROOF - 0.1)
            if len(q) > 2:
                p.mark(q, 7.0, "hall_ray")
    a, b = LEFT[1], RIGHT[0]
    with S.part("across the well") as p:                                   # behind the tree the decks go on, or no car would get round
        for h, top in ((DECK, "hall_floor"), (ROOF, "floor")):
            p.box(a - 0.05, b + 0.05, TURN, BACK, h - 1.0, h, "edge", top=top, bottom="hall_dark", skip="kl")
            for k in (0.6, 1.15):
                p.tube([(a, TURN + 0.12, h + k), (b, TURN + 0.12, h + k)], 0.05, "rail", 6)
            for i in range(4):
                q = a + 0.1 + (b - a - 0.2) * i / 3
                p.box(q - 0.045, q + 0.045, TURN + 0.08, TURN + 0.16, h, h + 1.15, "rail")
        for q in (a - 0.12, b + 0.12):                                     # and rails along the open edges
            for h in (DECK, ROOF):
                for k in (0.6, 1.15):
                    p.tube([(q, LANE + 0.3, h + k), (q, TURN + 0.12, h + k)], 0.05, "rail", 6)
                for y0 in (LANE + 0.3, 7.2):
                    p.box(q - 0.045, q + 0.045, y0, y0 + 0.08, h, h + 1.15, "rail")
    with S.part("behind the well") as p:
        p.box(a, b, BACK, BACK + 0.4, HALL, -0.8, "hall_wall"); p.box(a - 0.1, b + 0.1, BACK - 0.16, BACK + 0.5, -0.90, -0.74, "hall_post")
        p.tube([(a - 1.2, BACK + 0.1, -0.18), (b + 1.6, BACK + 0.1, -0.18)], 0.06, "rail", 6)
        p.box(a, b, BACK, BACK + 0.4, DECK - 1, DECK + 1.2, "hall_wall"); p.box(a - 0.1, b + 0.1, BACK - 0.16, BACK + 0.5, DECK + 1.10, DECK + 1.26, "hall_post")


def fallen(p, x0, x1, z, n, y0, y1):
    for _ in range(n):
        u, v, t, r = S.rng.uniform(x0, x1), S.rng.uniform(y0, y1), S.rng.uniform(0, 6), S.rng.uniform(0.06, 0.09)
        p.poly([(u + r * m * math.cos(t + g), v + 0.7 * r * m * math.sin(t + g), z + 0.008) for g, m in ((0, 1.0), (1.3, 0.6), (2.6, 0.9), (4.4, 0.7))], S.rng.choice(("hall_leaf", "hall_leaf_b")))


# ================================================================== up, and back
def parapet(name, line, x0, x1, h=1.05, y=LANE):
    """The low wall behind a ramp."""
    with S.part(name) as p:
        top = [(x, z + h) for x, z in piece(line, x0, x1)]
        p.extrude([(x, z - h - 0.5) for x, z in top] + top[::-1], "xz", y, y + 0.26, "hall_wall")
        p.extrude(top + [(x, z + 0.14) for x, z in top[::-1]], "xz", y - 0.07, y + 0.33, "hall_post")


def first_ramp():
    line = piece(FRONT, 43, 74)
    with S.part("first ramp", floor=1) as p:
        p.ground(line, F, LANE, top="hall_floor", ramp="hall_floor", smooth=True)
        rings(p, line, 43.6, 57.6)
        red_line(p, piece(FRONT, 43, 64.6))
    parapet("behind the first ramp", FRONT, 43.6, 56.2)
    with S.part("light on the first ramp", sun=0, floor=1) as p:
        for x in (47.6, 53.8):
            lit_floor(p, x, 1.6, 0, 2.6, 2.4, FRONT)
    for w, a, b in ((1, (49.6, -1.62), (53.5, -0.32)), (2, (54.4, -0.02), (50.5, -1.32))):
        with S.part(f"on the first ramp, arrow {w}", when=w) as p:         # painted on its side
            along(p, a, b, 0.40, F + 0.05, "hall_red")


def first_landing():
    """Here the way turns back. The wall says so."""
    y, z = TURN, 3
    with S.part("landing floor", floor=1) as p:
        p.box(56.6, 74, LANE, y, z - 0.8, z, "hall_floor", skip="fkbr", left="hall_wall")
        q = bend([(58.6, 1.7, z + 0.006), (62.4, 1.7, z + 0.006), (64.0, 4.4, z + 0.006), (63.4, 7.2, z + 0.006), (62.3, 7.2, z + 0.006)], 1.4)
        for i in range(1, len(q) - 3, 4):                                  # a dashed line round the bend
            (a, b, h), (c, d, _) = q[i], q[i + 2]
            if math.dist((a, b), (c, d)) > 0.05:
                k = 0.09 / math.hypot(c - a, d - b)
                p.poly([(a + (d - b) * k, b - (c - a) * k, h), (c + (d - b) * k, d - (c - a) * k, h), (c - (d - b) * k, d + (c - a) * k, h), (a - (d - b) * k, b + (c - a) * k, h)], "hall_line")
    with S.part("landing wall") as p:
        p.box(56.3, 74, y, y + 0.4, z - 0.2, ROOF - 1, "hall_wall"); p.box(56.0, 56.7, y + 0.4, BACK + 0.4, HALL, ROOF - 1, "hall_wall"); p.box(56.7, 74, y - 0.08, y, z, z + 0.45, "hall_post", skip="k")
        p.box(56.02, 56.6, LANE, BACK, HALL, DECK - 0.4, "hall_wall", top="hall_post")
        for x in (59.6, 62.8):
            p.wire([(x, y - 0.01, z + 0.45), (x, y - 0.01, ROOF - 1)], 0.35)
        p.drip(57.2, ROOF - 1, y, 1.6, "wall_drip"); p.drip(64.2, ROOF - 1, y, 1.9, "wall_drip")
    with S.part("light on the landing", sun=0) as p:
        slanted(p, 54.6, 3.6, y, 56.32, 64.7, z + 0.45, ROOF - 1, lift=0.03); slanted(p, 59.2, 0.8, y, 56.32, 64.7, z + 0.45, ROOF - 1, lift=0.03)
        for x in (58.7, 62.4):
            lit_wall(p, x, y, z + 0.45, 12.1, 2.5, 56.32, 64.7)
    with S.part("landing, up", when=1) as p:                               # red, as tall as a house: round and back
        turn_back(p, [(63.2, 4.9), (63.2, 10.9), (58.9, 10.9)], y, 0.58)
    with S.part("landing, up, what", when=1, reads=1) as p:
        letters(p, "2", [60.0], 6.5, 2.9, y, "hall_red", 0.18)
    with S.part("landing, down", when=2) as p:
        turn_back(p, [(57.4, 11.2), (63.2, 11.2), (63.2, 6.4), (60.6, 6.4)], y, 0.54)
    with S.part("landing, down, what", when=2, reads=1) as p:
        letters(p, "1", [60.2], 7.9, 2.5, y, "hall_red", 0.18)
    with S.part("landing lamps", sun=0) as p:
        for x in (58.7, 62.4):
            wall_lamp(p, x, y, 12.15, 1.7)
    round_the_back("lane behind the first bend", 62.2, 56.6, 54.2, z)
    island("island of the first bend", 59, 61, z, -1, 60.0)


def round_the_back(name, foot, edge, end, z):
    """Where the cars go: round the island, and behind it up to the next floor. foot: where this lane begins to climb, edge: where the
    next floor begins, end: where the lane has reached it. She takes the short way, over the island."""
    s = 1 if end > foot else -1
    up = lambda x: z + 3 * (x - foot) / (end - foot)
    y0, y1 = ROUND, TURN
    with S.part(name, floor=1) as p:
        q = [(foot, z), (edge, z), (edge, z + 2.0), (end, z + 2.0), (end, z + 3)]
        p.extrude(q, "xz", y0, y1, "hall_wall", back=False, sides=["hall_wall"] * 4 + ["hall_floor"])
        for i in range(5):
            a = foot + (end - foot) * (0.06 + 0.19 * i); b = a + s * 0.85
            c = [(a, 7.12, up(a) + 0.008), (b, 7.12, up(b) + 0.008), (b, 7.30, up(b) + 0.008), (a, 7.30, up(a) + 0.008)]
            p.poly(c if s > 0 else c[::-1], "hall_line")
    with S.part(name + ", kerb") as p:
        a, b = foot + s * 0.25, end
        p.extrude([(x, up(x) + h) for x, h in ((a, 0), (b, 0), (b, 0.30), (a, 0.30))], "xz", y0 - 0.06, y0 + 0.16, "hall_post")
        for h in (0.72, 1.18):
            p.tube([(a + s * 0.12, y0 + 0.05, up(a) + h), (b, y0 + 0.05, up(b) + h)], 0.05, "rail", 6)
        for i in range(5):
            x = a + s * 0.12 + (b - a - s * 0.2) * i / 4
            p.box(x - 0.045, x + 0.045, y0 + 0.01, y0 + 0.09, up(x) + 0.28, up(x) + 1.18, "rail")


def end_wall():
    """The building ends here, under the way into the next room. It stands before the wall that every joint has (gate.py)."""
    x, y, top = 64.7, -1.88, ROOF - 0.87
    with S.part("end of the building") as p:
        p.box(x, 74, y, TURN, 3, top, "under", left="hall_wall", skip="kb"); p.box(x, 74, y, F + 0.6, -14, 3, "under", skip="kbt")
        for i in range(3):                                                 # nobody drives into its corner
            z = 3.05 + 0.42 * i
            p.mark([(x, z), (x + 0.42, z + 0.24), (x + 0.42, z + 0.45), (x, z + 0.21)], y, "hazard" if i % 2 else "cloth", 0.01)
        p.wire([(66.9, y - 0.008, -14), (66.9, y - 0.008, top)], 0.4)
        for q, h in ((65.6, 2.4), (65.75, 1.1), (66.4, 1.7)):
            p.drip(q, top, y, h, "under_drip")


def second_deck():
    z = DECK
    with S.part("second deck", floor=1) as p:
        p.slab([(42, F), (56, F), (56, ROUND), (54.2, ROUND), (54.2, TURN), (56, TURN), (56, BACK), (42, BACK)], z, 1.0, top="hall_floor", rim="hall_post")
        red_line(p, [(42.1, z), (55.9, z)]); p.chips(43, 55.4, z - RIM, F, "edge", 0.7, 0.25, seams=False)
        bays(p, z, (43.9, 46.7, 49.5, 52.3))
        p.box(LEFT[0], LEFT[1], LANE, BACK, z - 1.0, z, "edge", top="hall_floor", skip="fkl")
        bays(p, z, (29.4, 32.2, 35.0))
        mind_the_gap(p, 42.25, 43.35, z); mind_the_gap(p, 36.65, 37.75, z); mind_the_gap(p, 54.65, 55.75, z)
        oil(p, 45.6, 2.6, z, 0.8); oil(p, 53.6, 1.4, z, 0.6)
    for w, s in ((1, -1), (2, 1)):
        with S.part(f"second deck, arrow {w}", when=w, floor=1) as p:
            painted_arrow(p, 46.0, 1.4, z, 1.0, s); painted_arrow(p, 33.6, 2.4, z, 0.9, s)
    columns("deck columns", POSTS[1:], z, 13, "hall_gold", "2")
    ceiling("under the roof, left", 19, LEFT[1], 13, (27.0, 37.3)); ceiling("under the roof, right", RIGHT[0], RIGHT[1], 13, (42.7, 52.5, 62.0), BACK)
    wall_behind("back of the deck", 19, LEFT[1], z, 13, [(19.6, 30.8, 7.2, 12.2)], "hall_gold")
    wall_behind("back of the deck, right", RIGHT[0], 56.02, z, 13, [(43.6, 53.4, 7.2, 12.2)], "hall_gold")
    with S.part("light on the deck", sun=0) as p:
        slanted(p, 29.2, 2.7, BACK, 30.95, 37.95, z, 12.34); slanted(p, 33.0, 0.7, BACK, 30.95, 37.95, z, 12.34)
        lit_wall(p, 33.9, BACK, z, 12.2, 2.9, 30.95, 37.95); lit_wall(p, 54.7, BACK, z, 12.2, 1.5, 53.5, 55.95)
        wall_lamp(p, 33.9, BACK, 12.2); wall_lamp(p, 54.7, BACK, 12.2)
    lamps("deck lamps", (46.0,), 11.45, z, 12.9); lamps("ramp lamp", (32.0,), 11.45, z, 12.9, SECOND)
    hanging_sign("deck sign", 35.9, 1.6, 9.35, 12.9, "3", "OUT", -1)       # one sees it before one jumps
    with S.part("parked on the deck", line=0.9) as p:
        parked(p, 45.3, 6.4, z, "hall_cream", "saloon"); parked(p, 33.0, 6.4, z, "hall_cab", "kei", tail=True)
    stacker()


def stacker():
    """A lift that parks one car over the other."""
    x0, x1, z = 48, 53, 9
    with S.part("stacker", floor=2) as p:
        p.box(x0, x1, -0.74, 2.5, z - RIM, z, "deck_lip", top="deck", bottom="deck_low"); p.box(x0 + 0.02, x1 - 0.02, -0.68, -0.54, z - 0.44, z - RIM, "hall_cab"); p.box(x0 + 0.02, x1 - 0.02, 2.3, 2.44, z - 0.44, z - RIM, "hall_cab")
        p.box(x0 + 0.5, x1 - 0.5, 2.5, 8.3, z - 0.34, z - 0.02, "deck", top="deck", bottom="deck_low")
        n = 7
        for i in range(n):
            a = x0 + 0.1 + i * (x1 - x0 - 0.2) / n
            p.mark([(a, z - 0.44), (a + 0.32, z - 0.44), (a + 0.52, z - RIM), (a + 0.20, z - RIM)], -0.68, "ink", 0.01)
    with S.part("stacker posts") as p:
        for s, x in ((1, x0 + 0.05), (-1, x1 - 0.37)):
            p.box(x, x + 0.32, 2.5, 2.95, DECK, 12.2, "hall_cab"); p.box(x - 0.14, x + 0.46, 2.35, 3.10, DECK, DECK + 0.12, "frame")
            for i in range(9):
                p.wire([(x + 0.09, 2.49, DECK + 0.5 + 0.62 * i), (x + 0.23, 2.49, DECK + 0.5 + 0.62 * i)], 0.7)
            p.box(x - 0.06, x + 0.38, 1.9, 2.5, z - 0.62, z + 0.42, "frame")                             # the platform hangs on them
            c = x + 0.16
            p.extrude([(c - 0.10, z + 0.40), (c + 0.10, z + 0.40), (c + s * 0.9 + 0.1, z - 0.02), (c + s * 0.9 - 0.1, z - 0.02)], "xz", 2.2, 2.32, "frame")
        p.box(x0 + 0.05, x1 - 0.05, 2.55, 2.9, 12.2, 12.55, "hall_cab")
    with S.part("work lamp", sun=0) as p:
        x = (x0 + x1) / 2
        p.box(x - 0.75, x + 0.75, 2.0, 2.4, 11.98, 12.14, "frame", bottom="lamp", front="lamp"); p.box(x - 0.05, x + 0.05, 2.2, 2.6, 12.14, 12.3, "frame")
    with S.part("work lamp, light in the air", sun=0) as p:
        shine(p, x, 2.2, 11.98, z + 0.01, 1.4, 4.2)
    with S.part("car in the stacker", line=0.95) as p:
        parked(p, 49.8, 3.3, DECK, "hall_car", "kei"); parked(p, 49.25, 3.1, z, "hall_teal", "estate")


def second_ramp():
    line = piece(SECOND, 9, 38)
    with S.part("second ramp", floor=1) as p:
        p.ground(piece(line, 19, 38), F, LANE, top="hall_floor", ramp="hall_floor", smooth=True, ends="b", rim="hall_post")
        rings(p, line, 19.4, 31.4)
        red_line(p, piece(line, 19, 37.9))
    with S.part("second landing", floor=1) as p:
        p.ground(piece(line, 9, 19), F, LANE, smooth=True, ends="a")
        rings(p, line, 17.2, 18.6, (0.35, 1.9))
        red_line(p, piece(line, 9.1, 19)); p.chips(12, 16.6, 11 - RIM, F, "edge", 0.7, seams=False)
        p.poly([(18.86, F + 0.1, 10.386), (19.14, F + 0.1, 10.292), (19.14, LANE, 10.292), (18.86, LANE, 10.386)], "frame")
        p.box(9.4, 19, LANE, TURN, DECK - 1, 11, "hall_wall", top="floor", skip="fklb")
    parapet("behind the second ramp", SECOND, 19.0, 32.6)
    with S.part("under the second ramp") as p:                             # the deck goes on below it
        q = piece(line, 9, 32 - 3 * 0.75)
        p.extrude([(9, DECK - 0.05)] + [(x, z - 0.80) for x, z in q[::-1]], "xz", F + 0.20, F + 0.6, "under", back=False, side="under")
        u = 32 - 3 * (DECK - 0.02 + 0.82 - DECK)
        p.extrude([(9, DECK - 1), (32, DECK - 1), (32, DECK - 0.82), (u, DECK - 0.02), (9, DECK - 0.02)], "xz", F, F + 0.6, "edge", back=False, sides=["hall_dark", "edge", "edge", "edge", "edge"])
        for x in (11.6, 16.6, 21.6):
            p.extrude([(x, DECK - 0.02), (x + 1.05, DECK - 0.02), (x + 1.05, at(SECOND, x + 1.05) - 0.80), (x, at(SECOND, x) - 0.80)], "xz", F + 0.05, F + 0.20, "under", back=False)
        for a in (9.3, 10.9, 12.5):                                        # over the way in: mind your head
            p.mark([(a, 5.10), (a + 0.55, 5.10), (a + 1.10, 5.78), (a + 0.55, 5.78)], F, "hazard")
        for x, h in ((13.2, 1.6), (13.35, 0.7), (19.6, 1.1), (24.4, 0.8)):
            p.drip(x, at(SECOND, x) - 0.84, F + 0.2, h, "under_drip")
    with S.part("on the second ramp, arrow", when=2) as p:                 # only for those who come down: from the hall it would point the wrong way
        along(p, (21.6, 7.90), (25.0, 6.767), 0.33, F + 0.05, "hall_red")
    with S.part("side of the building") as p:
        p.extrude([[(LANE, -2.3), (BACK, -2.3), (BACK, 11), (LANE, 11)], rect(5.7, 11.0, 1.0, 4.0), rect(5.7, 11.0, 7.2, 9.4)], "yz", 9.0, 9.4, "wall", side="wall")


def second_landing():
    """The way turns once more, under the open sky, and comes up on the roof."""
    y, z = TURN, 11
    with S.part("behind the bend") as p:
        p.box(9.4, 19, y, y + 0.4, 10.2, 16.2, "wall"); p.box(9.3, 19.1, y - 0.10, y + 0.5, 16.2, 16.36, "stone"); p.box(9.4, 19, y - 0.06, y, z, z + 0.4, "stone", skip="k")
        for x, h in ((11.7, 0.9), (17.9, 1.4), (18.1, 0.7)):
            p.drip(x, 16.2, y, h, "wall_drip")
        p.railing(9.6, 18.9, y + 0.2, 16.36, "rail", 0.8, 1.9, 0.05)
    with S.part("bend, up", when=1) as p:
        turn_back(p, [(12.0, 11.75), (12.0, 15.3), (16.9, 15.3)], y, 0.42, "stripe")
    with S.part("bend, up, what", when=1, reads=1) as p:
        letters(p, "3", [15.6], 13.15, 1.65, y, "stripe", 0.19)
    with S.part("bend, down", when=2) as p:
        turn_back(p, [(18.2, 15.4), (11.9, 15.4), (11.9, 12.9), (13.4, 12.9)], y, 0.40, "stripe")
    with S.part("bend, down, what", when=2, reads=1) as p:
        letters(p, "2", [16.6], 13.4, 1.6, y, "stripe", 0.18)
    round_the_back("lane behind the second bend", 13.2, 19, 20.8, z)
    island("island of the second bend", 14, 16, z, 1, 14.5)


def tower():
    x0, x1 = 9, 11
    with S.part("tower") as p:
        p.box(x0, x1, F, 3.4, 11, 25, "stone"); p.box(x0 - 0.14, x1 + 0.14, F - 0.14, 3.54, 24.6, 25, "wall", top="stone")
        for z in (15.6, 20.2):
            p.box(x0 - 0.05, x1 + 0.05, F - 0.05, 3.45, z, z + 0.16, "wall")
        p.box(x0 - 0.01, x1 + 0.01, F - 0.01, 3.41, 21.6, 22.5, "stripe", skip="tb")
        for x, h in ((9.4, 1.9), (10.6, 1.2)):
            p.drip(x, 24.6, F, h, "stone_drip")
        for x, y, h in ((9.6, 1.0, 3.4), (10.3, 2.0, 2.2)):
            p.box(x - 0.04, x + 0.04, y, y + 0.08, 25, 25 + h, "deck")
        p.box(9.25, 9.95, 1.02, 1.06, 27.2, 27.26, "deck"); p.box(9.35, 9.85, 1.02, 1.06, 27.8, 27.86, "deck")
    with S.part("light on the tower", sun=0) as p:
        p.lathe(10.3, 2.04, [(0.10, 27.2), (0.13, 27.3), (0.13, 27.46), (0.06, 27.56)], "banner", 12)
    neon(S, "parking", "パーキング", 10.0, F - 0.36, 21.0, 0.88, "neon_b", deep=0.34)


# ================================================================== the roof
def roof():
    z = ROOF
    with S.part("roof", floor=1) as p:
        p.slab([(19, F), (38, F), (38, BACK), (19, BACK), (19, TURN), (20.8, TURN), (20.8, ROUND), (19, ROUND)], z, 1.0, rim="wall"); p.slab([(42, F), (74, F), (74, BACK), (42, BACK)], z, 1.0, rim="wall")
        red_line(p, [(19.1, z), (37.9, z)]); red_line(p, [(42.1, z), (74, z)])
        for a, b in ((20, 37.4), (43, 65)):
            p.chips(a, b, z - RIM, F, "edge", 0.7, 0.25, seams=False)
        for x in (25.6, 30.2, 47.5, 57.4, 63.0):
            p.wire([(x, F + 0.1, z + 0.004), (x, BACK, z + 0.004)], 0.35)
        bays(p, z, (27.8, 30.6, 33.4), blocks=False); bays(p, z, (43.4, 46.2, 49.0), blocks=False); bays(p, z, (56.6, 59.4), blocks=False)
        mind_the_gap(p, 36.65, 37.75, z); mind_the_gap(p, 42.25, 43.35, z); mind_the_gap(p, 19.25, 20.35, z)
    with S.part("spouts of the roof", sun=0) as p:                         # what falls on the roof runs off into the open shaft
        S.spout(p, 38, 1.35, z - 0.52); S.spout(p, 42, 3.3, z - 0.52, -1)
    for w, s in ((1, 1), (2, -1)):
        with S.part(f"roof, arrow {w}", when=w, floor=1) as p:
            painted_arrow(p, 28.0, 0.5, z, 1.0, s)
    with S.part("edge of the roof") as p:
        for a, b in ((19, 38), (38, 42), (42, 60.4)):
            p.box(a, b, BACK - 0.1, BACK + 0.3, z, z + 0.85, "wall"); p.box(a, b, BACK - 0.18, BACK + 0.38, z + 0.85, z + 1.0, "stone")
        p.railing(19.1, 37.9, BACK + 0.1, z + 1.0, "rail", 0.8, 2.6, 0.05); p.railing(42.1, 60.3, BACK + 0.1, z + 1.0, "rail", 0.8, 2.6, 0.05)
        p.railing(19.1, 19.5, BACK - 0.5, z, "rail", 1.15, 1.6, 0.05)
    with S.part("parked on the roof", line=0.9) as p:
        parked(p, 32.0, 6.4, z, "cloth_b", "estate"); parked(p, 34.8, 6.5, z, "unit", "saloon", tail=True); parked(p, 44.8, 6.4, z, "navy_edge", "van"); parked(p, 58.0, 6.5, z, "cloth", "kei")
    billboard(); air_unit(); lamp_posts(); way_out(); upper_street()
    with S.part("motorbike") as p:
        cars.motorbike(p, 60.8, 2.5, z, "vend")


def billboard():
    """The biggest sign of the quarter, with a walkway at its foot."""
    x0, x1, z, y = 23.4, 32.6, 17, 1.9
    gantry(S, "walkway of the sign", 24, 32, z, ROOF, (24.6, 31.4), rail=False)
    with S.part("frame of the sign") as p:
        for x in (24.2, 28.0, 31.8):
            p.box(x - 0.13, x + 0.13, y + 0.5, y + 0.76, ROOF, z + 6.0, "deck"); p.box(x - 0.3, x + 0.3, y + 0.35, y + 0.92, ROOF, ROOF + 0.14, "deck")
        for x in (25.0, 28.0, 31.0):                                       # lamps that shine up at it
            p.box(x - 0.03, x + 0.03, 0.9, y, z + 0.30, z + 0.36, "frame"); p.box(x - 0.28, x + 0.28, 0.8, 1.05, z + 0.28, z + 0.44, "frame", top="lamp")
    with S.part("sign on the roof") as p:
        p.box(x0, x1, y, y + 0.5, z + 0.55, z + 5.75, "neon_box"); p.box(x0 - 0.1, x1 + 0.1, y - 0.05, y + 0.55, z + 5.75, z + 5.9, "frame"); p.box(x0 - 0.1, x1 + 0.1, y - 0.05, y + 0.55, z + 0.40, z + 0.55, "frame")
    with S.part("carp", reads=1) as p:
        carp(p, (x0 + x1) / 2, z + 3.15, y)


def carp(p, x, z, y):
    """A neon carp that leaps out of the waves. The letters say: fish."""
    P = lambda *q: [(x + a, z + b) for a, b in q]
    line = lambda q, w=0.135, mat="neon_b", closed=False: stroke(p, smooth(P(*q), 6, closed), w, y, mat)
    x -= 0.35
    line(((2.74, 0.30), (2.42, 0.86), (1.62, 1.28), (0.40, 1.34), (-0.80, 0.86), (-1.70, 0.16), (-2.30, -0.36)))                     # back
    line(((2.74, 0.30), (2.46, -0.06), (1.72, -0.34), (0.55, -0.40), (-0.70, -0.44), (-1.62, -0.52), (-2.44, -0.72)))                 # belly
    line(((-2.30, -0.36), (-2.62, 0.36), (-3.20, 1.02), (-3.92, 1.30), (-3.74, 0.52), (-3.36, -0.20), (-3.30, -0.62), (-3.72, -1.14), (-3.96, -1.72), (-3.14, -1.44), (-2.44, -0.72)))      # tail
    line(((-0.62, 1.00), (-0.72, 1.56), (-0.36, 2.02), (0.50, 2.10), (1.12, 1.72), (1.34, 1.36)))                                     # fins
    line(((1.40, -0.40), (1.20, -1.00), (0.56, -1.42), (0.10, -1.40), (0.34, -0.90), (0.42, -0.44)))
    line(((-0.72, -0.48), (-1.00, -0.94), (-1.50, -1.12), (-1.44, -0.76), (-1.30, -0.52)))
    line(((1.62, 1.24), (1.36, 0.74), (1.34, 0.20), (1.62, -0.28)))                                                                   # gill
    line(((2.62, 0.10), (2.98, -0.10), (3.06, -0.52)), 0.10); line(((2.40, -0.10), (2.56, -0.44), (2.44, -0.76)), 0.10)
    p.mark(circle(x + 2.08, z + 0.52, 0.17, 18), y, "neon_c")
    for a, b in ((0.86, 0.92), (0.90, 0.36), (0.80, -0.14), (0.28, 0.66), (0.26, 0.10), (-0.32, 0.72), (-0.34, 0.22), (-0.30, -0.20), (-0.90, 0.40), (-0.94, -0.10), (-1.52, -0.06)):      # scales
        stroke(p, [(x + a + 0.25 * math.cos(math.radians(g)), z + b + 0.25 * math.sin(math.radians(g))) for g in range(108, 253, 18)], 0.095, y, "neon_c")
    x += 0.35
    for i in range(8):                                                                                                               # waves
        c = -3.92 + 1.12 * i
        for r in (0.50, 0.27):
            stroke(p, [(x + c + r * math.cos(math.radians(g)), z - 2.36 + r * math.sin(math.radians(g))) for g in range(0, 181, 15)], 0.09, y, "neon_a")
    for a, b, r in ((-3.1, 1.86, 0.09), (-2.0, 1.36, 0.07), (2.86, 1.50, 0.08), (1.9, -1.26, 0.08), (-2.2, -1.56, 0.07), (2.5, -1.5, 0.06)):
        p.mark(circle(x + a, z + b, r, 12), y, "neon_a")
    word(p, "サカナ", x + 3.86, z + 2.05, 0.72, y, "neon_c", 0.12, 0.3)


def air_unit():
    """What blows the air out of the decks below: a long box with louvres. The water tank of the house stands behind it."""
    x0, x1, z0, z1 = 50, 55, ROOF, 16
    with S.part("air unit", floor=1) as p:
        p.box(x0 + 0.03, x1 - 0.03, F + 0.04, 2.6, z0, z1 - 0.3, "unit"); p.slab([(x0, F), (x1, F), (x1, 2.64), (x0, 2.64)], z1, 0.3, top="stone", side="unit")
        p.box(x0, x1, F, 2.64, z0, z0 + 0.14, "frame", skip="b")
    with S.part("air unit, front") as p:
        y = F + 0.04
        for a in (x0 + 0.30, x0 + 2.62):
            p.box(a, a + 2.08, y - 0.05, y, z0 + 0.34, z0 + 1.52, "frame", front="unit_dark", skip="k")
            for i in range(1, 6):
                p.wire([(a + 0.06, y - 0.06, z0 + 0.34 + 1.18 * i / 6), (a + 2.02, y - 0.06, z0 + 0.34 + 1.18 * i / 6)], 0.6)
        for x, h in ((x0 + 0.5, 0.5), (x1 - 0.6, 0.4)):
            p.drip(x, z1 - 0.34, y, h, "stone_drip")
    with S.part("tank on the roof") as p:
        tank(p, 57.0 - 4.4, 7.4, ROOF, 1.5, 2.2, 3.3, "unit")


def lamp_posts():
    with S.part("lamp posts") as p:
        for x, s in ((57.8, -1), (21.6, -1), (46.4, -1)):
            p.box(x - 0.2, x + 0.2, 4.1, 4.5, ROOF, ROOF + 0.5, "stone"); p.tube(bend([(x, 4.3, ROOF + 0.4), (x, 4.3, ROOF + 6.4), (x + s * 1.7, 4.3, ROOF + 6.9)], 0.6), 0.085, "deck", 8)
            a, b = sorted((x + s * 1.25, x + s * 2.35))
            p.box(a, b, 4.10, 4.50, ROOF + 6.84, ROOF + 7.0, "deck", bottom="lamp"); p.box(a + 0.1, b - 0.1, 4.14, 4.46, ROOF + 6.76, ROOF + 6.84, "lamp")
        sag(p, (31.9, 2.6, 22.9), (44.4, 4.3, ROOF + 6.9), 1.1, 0.8); sag(p, (46.4, 4.3, ROOF + 6.6), (55.8, 4.3, ROOF + 6.9), 0.9, 0.8)
    with S.part("lamp posts, light", sun=0, floor=1) as p:
        for x, s in ((57.8, -1), (21.6, -1), (46.4, -1)):
            lit_floor(p, x + s * 1.8, 2.6, ROOF, 2.7, 1.9)
    with S.part("lamp posts, light in the air", sun=0) as p:
        for x, s in ((57.8, -1), (21.6, -1), (46.4, -1)):
            shine(p, x + s * 1.8, 4.3, ROOF + 6.76, ROOF, 0.9, 5.2)


def way_out():
    """The sign over the roof that says where the next district lies."""
    x, y, z = 47.4, 4.0, ROOF + 3.3
    with S.part("sign for the way") as p:
        p.box(x - 1.5, x + 1.5, y, y + 0.3, z, z + 1.1, "deck"); p.mark(rounded(x - 1.40, x + 1.40, z + 0.09, z + 1.01, 0.06, 3), y, "vend_glow")
        for u in (x - 1.2, x + 1.2):
            p.box(u - 0.06, u + 0.06, y + 0.1, y + 0.22, ROOF, z, "deck")
    for w, s in ((1, 1), (2, -1)):
        with S.part(f"sign for the way, what it says {w}", when=w) as p:
            runner(p, x - s * 1.05, z + 0.17, 0.76, y - 0.012, "vend_b", s)
            along(p, (x - s * 0.05, z + 0.55), (x + s * 0.62, z + 0.55), 0.16, y - 0.012, "vend_b")


def upper_street():
    """The town lies on a slope: behind the roof runs the next street, as high as the roof. That is where the way goes on."""
    z = ROOF
    with S.part("upper street") as p:
        p.box(60.4, 96, BACK, 17.2, 9, z, "wall", top="asphalt"); p.box(60.3, 96, 16.0, 16.2, z, z + 0.16, "coping"); p.box(60.3, 96, 16.2, 17.4, z, z + 0.13, "stone")
        p.railing(60.4, 60.8, BACK + 0.4, z, "rail", 1.1, 1.0, 0.05)
        for x in (62.4, 66.4, 70.4, 74.4, 78.4):
            p.poly([(x, 14.0, z + 0.005), (x + 2.0, 14.0, z + 0.005), (x + 2.0, 14.2, z + 0.005), (x, 14.2, z + 0.005)], "street_line")
        p.box(60.38, 60.6, BACK + 0.4, 17.2, z, z + 0.7, "wall")
    y = 17.4
    with S.part("houses on the upper street", fog=0.10, line=0.9) as p:
        for x0, x1, top, mat in ((61.2, 66.6, 21.8, "plaster"), (66.6, 73.4, 24.6, "brick"), (73.4, 80.0, 20.6, "wall"), (80.0, 92, 26.0, "plaster")):
            p.box(x0, x1, y, y + 8, 9, top, mat); p.box(x0 - 0.12, x1 + 0.12, y - 0.18, y + 8.1, top, top + 0.35, "stone")
        shutter(p, 62.0, 64.6, z + 0.13, z + 2.7, y); door(p, 65.1, z + 0.13, y, 1.1, 2.4, "deck")
        window(p, 67.4, z + 0.6, 3.2, 2.0, y, "warm", "frame", (3, 1)); door(p, 71.4, z + 0.13, y, 1.15, 2.4, "vend")
        p.extrude([(67.0, z + 3.0), (71.0, z + 3.0), (71.2, z + 3.7), (66.8, z + 3.7)], "xz", y - 1.0, y, "banner"); shutter(p, 74.2, 78.6, z + 0.13, z + 2.8, y)
        windows(p, S, (62.2, 64.7), (z + 4.3,), 1.5, 1.7, y, 0.6, 0.4); windows(p, S, (67.6, 70.4), (z + 4.8, z + 7.9), 1.6, 1.8, y, 0.5, 0.3); windows(p, S, (74.4, 77.2), (z + 3.9,), 1.6, 1.7, y, 0.5, 0.3)
        p.box(61.8, 65.2, y - 0.9, y, z + 3.1, z + 3.25, "deck")
    neon(S, "shop on the upper street", "カメラ", 66.4, y - 0.7, z + 8.4, 1.0, "neon_c")


# ================================================================== what one sees through the openings
def gasometer(p, x, y, r, top, low, ribs=11):
    """A round tower in the mist."""
    p.lathe(x, y, [(r, low), (r, top)], "tower_a", 40); p.lathe(x, y, [(r * 1.03, top - 0.5), (r * 1.03, top + 0.3)], "tower_b", 40); p.lathe(x, y, [(r * 0.98, top + 0.3), (r * 0.55, top + 0.16 * r), (0.2, top + 0.22 * r)], "tower_b", 40)
    for i in range(1, ribs):
        a = math.pi * (1 + i / ribs)
        c, s = x + r * 1.012 * math.cos(a), y + r * 1.012 * math.sin(a)
        p.wire([(c, s, low), (c, s, top - 0.5)], 0.7)
    k = low + 3
    while k < top - 1.5:
        p.lathe(x, y, [(r * 1.015, k), (r * 1.015, k + 0.28)], "tower_b", 40, caps=False)
        k += 4.2


def quarter():
    """The town behind it, in the mist: one big thing in every opening, and roofs."""
    r = S.rng
    how = dict(line=0.55, cast=0)
    with S.part("round tower", fog=0.10, **how) as p:
        gasometer(p, 25.0, 52, 9.0, 8.4, -12)
    with S.part("round tower further on", fog=0.22, **how) as p:
        gasometer(p, 58.0, 70, 11.0, 19.0, -12)
    with S.part("roofs in the mist", fog=0.16, **how) as p:
        for x0, x1, y, top, mat in ((36.5, 47.0, 46, 3.6, "tower_a"), (47.0, 55.5, 50, 6.2, "tower_b"), (4.0, 14.0, 48, 5.0, "tower_a"), (12.0, 33.5, 44, 0.6, "tower_b"), (55.5, 68, 47, 2.6, "tower_a")):
            p.box(x0, x1, y, y + 8, -14, top, mat)
            for i in range(int((x1 - x0) / 2.3)):
                for z in range(-3, int(top) - 1, 3):
                    if r.random() < 0.6:
                        p.mark(rect(x0 + 0.8 + 2.3 * i, x0 + 1.9 + 2.3 * i, z, z + 1.3), y, "tower_win")
    with S.part("houses further off", fog=0.45, line=0.6) as p:
        for x0, x1, y, top, mat in ((-16, -2, 42, 26, "wall"), (0, 9, 46, 15.0, "wall"), (31.5, 36.0, 58, 13.0, "wall"), (41.0, 47.5, 60, 17.5, "plaster")):
            p.box(x0, x1, y, y + 8, -8, top, mat)
            for i in range(round((x1 - x0) / 3.2)):
                for z in range(2, int(top) - 2, 4):
                    p.mark(rect(x0 + 1.0 + 3.2 * i, x0 + 2.6 + 3.2 * i, z, z + 1.8), y, "pane_dim" if r.random() < 0.2 else "pane")


street(); across_the_street(); booth(); sign()
hall(); well(); first_ramp(); first_landing(); second_deck(); second_ramp(); second_landing(); tower(); end_wall()
roof(); quarter()

if __name__ == "__main__":
    S.save()
