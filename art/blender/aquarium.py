"""The aquarium: one giant tank that glows through three floors, and a narrow round one that is empty, broken and rained into.
REBUILD=1 art/place.sh aquarium

Its grid is game/rooms/aquarium_01.json (plan.py draws it). x and height are the cells of the room, height 0 is the plaza on the left.
The way: along the foot of the tank, up two rocks in the penguin cove, back through the glass tunnel in the middle of the tank, up in the
round lift, over the open water, and across an arched bridge to the roof terrace. A strip of painted water runs along the front of everything
that belongs to it. Only the street before the house and the terrace behind it have the red line of the city.
Three tones make every picture: near-black ceilings and steel, one pale warm wall, and one wide light opening: the tank, or the misty city.
"""
import math
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parts
from parts import door, letters, poster, runner, sag, smooth, stroke, word
from place_kit import RIM, Place, bend, circle, rect, rounded

parts.KANA["ア"] = (((.08, .90), (.90, .90), (.80, .66), (.60, .52)), ((.50, .74), (.46, .36), (.20, .02)))
parts.KANA["ク"] = (((.38, .96), (.26, .66), (.06, .44)), ((.34, .80), (.84, .80), (.72, .36), (.32, .02)))

S = Place("aquarium", seed=33, palette="station")
S.wide(80)
S.mirror(-4, 84, -3, 26, deep=6.0)
S.doors(0, 80, 16)
S.dry(11, 52, 23.6, -8, 24, edge=((52.1, -1.4, 23.6), (52.1, 21.0, 23.6)))
S.dry(9, 52, 15.0, -8, 9)
S.dry(9, 52, 6.9, -8, 9)
F = -1.5                                                                   # the front of all floors
GROUND = S.floor(-9, 70, 22)                                               # the way as far as the sand in the empty cylinder
TUNNEL = S.floor(11, 57, 15)                                               # back through the tank to the lift
TOP = S.floor(15, 65, 0)                                                   # and over the water
LEFT, RIGHT, FAR = 21.0, 49.0, 22.0                                        # the giant tank: its ends, and how deep it is
BED, WATER = -2.4, 16.4                                                    # its sand, and its surface
PANE = 4.6                                                                 # where its glass stands at the foot
BACK = 3.2                                                                 # the back edge of the tunnel floor
HOLE = 66.0, 69.0                                                          # the open hatch in the lid of the narrow tank, just as wide as in the grid
SUN = 0.80 / 0.92                                                          # how far to the right a ray of light comes from, for every cell of height
R = S.rng


def at(line, x):
    for (a, b), (c, d) in zip(line, line[1:]):
        if a <= x <= c and c > a:
            return b + (d - b) * (x - a) / (c - a)
    return line[-1][1] if x > line[-1][0] else line[0][1]


def piece(line, x0, x1):
    """A part of a line."""
    return [(x0, at(line, x0 + 1e-6))] + [q for q in line if x0 + 1e-6 < q[0] < x1 - 1e-6] + [(x1, at(line, x1 - 1e-6))]


# ================================================================== light and shadow, as patches one can see through
def ring(p, x, z, r, w, y, mat, n=44):
    """A band of even width round a point, painted on a wall."""
    a, b = circle(x, z, r + w / 2, n), circle(x, z, r - w / 2, n)
    for i in range(n):
        j = (i + 1) % n
        p.mark([a[i], a[j], b[j], b[i]], y, mat)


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
    """A broad slanted band of light on a wall, from floor to ceiling. x: its left end at the foot of the wall."""
    q = cut([(x, z0), (x + w, z0), (x + w + SUN * (z1 - z0), z1), (x + SUN * (z1 - z0), z1)], x0, x1, z0, z1)
    if len(q) > 2:
        p.mark(q, y, mat, lift)


def lit_wall(p, x, y, z0, top, w, x0=-99, x1=99, mat="hall_pool"):
    """What a lamp close to a wall lays on it: an arch that opens towards the floor."""
    q = [(x + w * i / 12, top - (top - z0) * (i / 12) ** 2) for i in range(12, -13, -1)]
    q = [(min(max(a, x0), x1), b) for a, b in q]
    p.mark([q[-1]] + q[:-1], y, mat, 0.022)


def lit_floor(p, x, y, z, a=3.0, b=2.5, line=None, mat="hall_pool"):
    h = (lambda u: at(line, u)) if line else (lambda u: z)
    p.poly([(x + a * math.cos(math.tau * i / 28), y + b * math.sin(math.tau * i / 28), h(x + a * math.cos(math.tau * i / 28)) + 0.012) for i in range(28)], mat)


def shine(p, x, y, z, foot, w=2.2, wide=5.6, mat="hall_cone"):
    """The light in the air under a lamp."""
    p.mark([(x - wide / 2, foot), (x + wide / 2, foot), (x + w / 2, z), (x - w / 2, z)], y, mat)


def wall_lamp(p, x, y, z, w=1.0):
    p.box(x - w / 2, x + w / 2, y - 0.34, y, z, z + 0.16, "frame", bottom="lamp", front="lamp")


def sheet(p, pts, h, mat, down=False):
    """A flat shape that lies on a floor, or with down under a ceiling. pts: x and y. h: a height, or a line to follow."""
    z = (lambda x: at(h, x)) if isinstance(h, list) else (lambda x: h)
    q = [(x, y, z(x) + (-0.012 if down else 0.012)) for x, y in pts]
    a = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    p.poly(q if (a > 0) != down else q[::-1], mat)


# ================================================================== the pieces everything is made of
def water_line(name, *runs, drop=0.43, deep=0.16, high=0.045, crest=0.05, long=1.25):
    """The mark of this house along the way: a strip of painted water, level at its foot, with small waves and a pale crest on top."""
    with S.part(name, sun=0, cast=0, line=0) as p:
        for line in runs:
            a, b = line[0][0], line[-1][0]
            n = max(2, round((b - a) / long * 10))
            xs = sorted({round(a + (b - a) * i / n, 4) for i in range(n + 1)} | {round(x, 4) for x, _ in line})
            top = [at(line, x) - drop + high * math.sin(math.tau * x / long) for x in xs]
            for x, u, h, k in zip(xs, xs[1:], top, top[1:]):
                p.mark([(x, at(line, x) - drop - deep), (u, at(line, u) - drop - deep), (u, k), (x, h)], F, "aquarium_far", 0.010)
                p.mark([(x, h - crest / 2), (u, k - crest / 2), (u, k + crest / 2), (x, h + crest / 2)], F, "aquarium_mid", 0.018)


def red_line(p, line, drop=0.40, thick=0.17, y=F):
    """Marks the way in the street."""
    p.mark([(x, z - drop) for x, z in line] + [(x, z - drop - thick) for x, z in line[::-1]], y, "stripe", 0.01)


def soffit(p, line, y0, y1, deep, mat="hall_dark", thick=0.12):
    """The underside of a floor: almost black, so that what shines stands out."""
    top = [(x, z - deep) for x, z in line]
    p.extrude([(x, z - thick) for x, z in top] + top[::-1], "xz", y0, y1, mat)


def turn_back(p, way, y, w=0.42, mat="hall_red"):
    """An arrow that goes round a corner."""
    stroke(p, way, w, y, mat)
    e, f = way[-1], way[-2]
    d, k = ((e[0] - f[0]) / math.dist(e, f), (e[1] - f[1]) / math.dist(e, f)), 2.0 * w
    p.mark([(e[0] - d[1] * k, e[1] + d[0] * k), (e[0] + d[0] * 1.6 * k, e[1] + d[1] * 1.6 * k), (e[0] + d[1] * k, e[1] - d[0] * k)], y, mat)


def along(p, a, b, w, y, mat):
    """A straight arrow from a to b, on a wall."""
    turn_back(p, [a, b], y, w, mat)


def spun(p, y, z, profile, mat, n=24, sides=None):
    """Turned around a level axis that runs along x: hulls, bottles. profile: (x, radius) from left to right."""
    rings = [p.pts([(x, y + r * math.cos(a), z + r * math.sin(a)) for a in (math.tau * (j + 0.5) / n for j in range(n))]) for x, r in profile]
    for i, (A, B) in enumerate(zip(rings, rings[1:])):
        for j in range(n):
            p.face((A[j], A[(j + 1) % n], B[(j + 1) % n], B[j])[::-1], sides[i] if sides else mat, True)
    p.face(rings[0], sides[0] if sides else mat); p.face(rings[-1][::-1], sides[-1] if sides else mat)


def wave(x0, x1, z, high, step=1.6, k=0.0):
    """A soft line that rises and falls."""
    n = round((x1 - x0) / step)
    return [(x0 + (x1 - x0) * i / n, z + high * (0.6 * math.sin(0.42 * (x0 + (x1 - x0) * i / n) + k) + 0.4 * math.sin(0.97 * (x0 + (x1 - x0) * i / n) + 2.1 * k))) for i in range(n + 1)]


def hanging_sign(name, x, y, z, top, up, down, way, w=3.6):
    """A sign over the way. It says one thing to somebody who goes up, and another to somebody who comes down. way: -1 where up is to the left."""
    h = 1.05
    m = z + h / 2
    with S.part(name) as p:
        p.box(x - w / 2, x + w / 2, y, y + 0.16, z, z + h, "hall_teal"); p.box(x - w / 2 - 0.05, x + w / 2 + 0.05, y - 0.03, y + 0.19, z + h, z + h + 0.07, "frame")
        for s in (-1, 1):
            p.box(x + s * w * 0.37 - 0.03, x + s * w * 0.37 + 0.03, y + 0.05, y + 0.11, z + h + 0.07, top, "frame")
    for when, text, s in ((1, up, way), (2, down, -way)):
        with S.part(f"{name}, arrow {when}", when=when) as p:
            along(p, (x + s * (0.0 if text else -0.7), m), (x + s * (1.0 if text else 0.55), m), 0.15, y, "hall_line")
        if text:
            with S.part(f"{name}, text {when}", when=when, reads=1) as p:
                letters(p, text, [x - s * 0.85], z + 0.22, 0.62, y, "hall_line", 0.17)


# ================================================================== the giant tank
def far_water():
    x0, x1, y = LEFT, RIGHT, FAR
    with S.part("far water", sun=0, cast=0, line=0) as p:
        p.mark(rect(x0, x1, BED - 0.4, WATER), y, "aquarium_deep")
        for z, high, k, mat in ((1.6, 0.9, 0.4, "aquarium_far"), (8.4, 1.1, 1.9, "aquarium_mid"), (14.2, 0.5, 3.0, "aquarium_top")):
            q = wave(x0, x1, z, high, k=k)
            p.mark(q + [(x1, WATER), (x0, WATER)], y, mat, 0.01 * (1 + ("far", "mid", "top").index(mat[9:])))
        p.poly([(x0, PANE, BED), (x1, PANE, BED), (x1, FAR, BED), (x0, FAR, BED)], "aquarium_bed")
        for a, b, w in ((25, 9.5, 5.0), (33.5, 13, 7.0), (42, 8.8, 4.6), (30, 18, 5.0), (44, 17, 5.0)):      # ripples in the sand
            p.poly([(a + w * math.cos(t), b + 0.42 * math.sin(t), BED + 0.01) for t in (math.tau * i / 14 for i in range(14))], "aquarium_mid")
    with S.part("shafts of light, far", sun=0, line=0) as p:
        for a, w, v in ((29.0, 1.2, 2.8), (38.4, 2.0, 4.4), (46.4, 0.8, 1.8)):
            p.mark([(a - 7.4, BED + 0.4), (a - 7.4 + v, BED + 0.4), (a + w, WATER), (a, WATER)], 19.0, "aquarium_ray")
    with S.part("shafts of light, near", sun=0, line=0) as p:
        for a, w, v in ((33.6, 1.5, 3.0), (44.0, 0.9, 1.9)):
            p.mark([(a - 7.0, BED + 0.4), (a - 7.0 + v, BED + 0.4), (a + w, WATER), (a, WATER)], 11.0, "aquarium_ray")


def kelp(p, x, y, z, h, mat, k=1.0, lean=0.5):
    """A tall weed: one ribbon with leaves to both sides."""
    n = max(4, round(h / 0.9))
    c = lambda t: x + lean * (t * t) + 0.28 * k * math.sin(5.2 * t + x)
    line = [(c(i / n), z + h * i / n) for i in range(n + 1)]
    p.mark([(a - 0.07 * k, b) for a, b in line] + [(a + 0.07 * k, b) for a, b in line[::-1]], y, mat)
    for i in range(1, n + 1):
        for s in (-1, 1):
            t = (i - (0.45 if s > 0 else 0.0)) / n
            a, b = c(t), z + h * t
            l = (1.15 - 0.5 * t) * k * R.uniform(0.8, 1.15)
            p.mark([(a, b - 0.10 * k), (a + s * 0.55 * l, b + 0.22 * l), (a + s * 0.98 * l, b + 0.92 * l), (a + s * 0.30 * l, b + 0.44 * l), (a, b + 0.16 * k)], y, mat, 0.01)


def reef(p, pts, y, mat):
    p.mark(pts, y, mat)


def weeds():
    with S.part("far weeds", sun=0, cast=0, line=0) as p:
        for x, h, k, l in ((23.5, 9.5, 1.5, 1.2), (25.8, 6.0, 1.3, -0.6), (37.2, 4.6, 1.2, 0.8), (43.6, 8.2, 1.5, -1.2), (46.2, 11.4, 1.6, 0.9), (47.9, 6.4, 1.3, -0.4)):
            kelp(p, x, 19.6, BED, h, "aquarium_deep", k, l)
        reef(p, [(21.05, BED), (21.05, 7.7), (21.6, 7.9), (23.2, 6.6), (23.8, 4.4), (25.4, 3.6), (26.3, 1.4), (28.6, 0.7), (30.2, -1.0), (33.0, -1.4), (34, BED)], 20.4, "aquarium_deep")
        reef(p, [(37, BED), (38.6, -1.3), (40.6, -0.9), (42.0, 1.0), (44.0, 1.7), (45.2, 4.4), (46.8, 5.0), (47.4, 8.4), (48.95, 9.0), (48.95, BED)], 20.5, "aquarium_deep")
    with S.part("near weeds", sun=0, cast=0, line=0) as p:
        reef(p, [(21.05, BED), (21.05, 12.2), (22.0, 12.4), (23.1, 10.6), (22.8, 8.0), (24.2, 6.0), (24.0, 3.2), (25.6, 1.6), (25.9, -0.4), (28.2, -1.5), (29.0, BED)], 8.4, "aquarium_weed")
        reef(p, [(43.0, BED), (43.8, -1.5), (45.6, -0.8), (46.2, 1.6), (47.6, 2.4), (47.2, 6.2), (48.0, 8.0), (47.7, 11.6), (48.95, 12.6), (48.95, BED)], 8.8, "aquarium_weed")
        for x, h, k, l in ((26.4, 6.6, 1.0, 0.7), (28.0, 3.8, 0.9, -0.5), (43.0, 5.0, 1.0, -0.8), (44.9, 8.6, 1.1, 0.7)):
            kelp(p, x, 7.6, BED, h, "aquarium_weed", k, l)


def big_fish(name, x, y, z, k, way, ride):
    """The one everybody comes for. Its own kind: a blunt head with a wide mouth, whiskers, a ribbon of a tail, and two rows of spots that shine
    like the windows of a night train. x, z: the middle of its body. It is 15 long at k = 1."""
    q = lambda pts: [(x + way * a * k, z + b * k) for a, b in pts]
    with S.part(name, ride=ride, line=0.9) as p:
        back = [(7.15, -0.10), (7.30, 0.30), (7.05, 0.88), (6.35, 1.42), (5.1, 1.86), (3.2, 2.10), (1.0, 2.02), (-1.2, 1.66), (-3.2, 1.10), (-4.8, 0.66)]
        tail = [(-5.8, 0.86), (-6.6, 1.72), (-7.3, 2.75), (-8.3, 3.35), (-7.95, 2.35), (-7.25, 1.10), (-6.65, 0.28), (-7.1, -0.35), (-7.75, -1.20), (-7.95, -1.90), (-7.0, -1.45), (-6.1, -0.62), (-5.2, 0.02)]
        under = [(-3.6, -0.36), (-1.6, -0.98), (0.6, -1.46), (2.8, -1.66), (4.8, -1.46), (6.2, -0.98), (6.95, -0.46)]
        for f in ([(2.7, 1.98), (1.9, 2.72), (1.0, 3.02), (0.55, 2.86), (0.35, 1.98)], [(-1.6, 1.50), (-2.6, 2.30), (-3.7, 2.62), (-3.95, 2.40), (-3.9, 0.90)], [(-2.2, -0.70), (-3.1, -1.35), (-3.9, -1.55), (-3.75, -0.95), (-3.55, -0.30)]):
            p.mark(smooth(q(f), 4), y + 0.10, "aquarium_fish", 0)                                               # the fins behind the body
        p.mark(smooth(q(back + tail + under), 4, True), y, "aquarium_fish")
        edge = [(6.98, -0.12), (5.9, -0.42), (4.4, -0.42), (2.6, -0.62), (0.4, -0.70), (-1.6, -0.52), (-3.4, -0.18)]
        p.mark(smooth(q(edge), 4) + smooth(q([(-3.6, -0.34), (-1.6, -0.95), (0.6, -1.43), (2.8, -1.63), (4.8, -1.43), (6.2, -0.95), (6.92, -0.45)]), 4), y, "aquarium_belly", 0.02)
        for row, (a, b, n, r0, r1) in enumerate(((4.35, -4.4, 12, 0.235, 0.11), (3.95, -3.7, 10, 0.165, 0.085))):          # like lit windows
            for i in range(n):
                u = a + (b - a) * i / (n - 1)
                h = (0.50 + 0.10 * math.sin(0.5 * u) if row == 0 else 1.22 - 0.013 * u * u - 0.02 * (4 - u)) + (0.0 if u > 0 else -0.045 * u * (-1 if row == 0 else -1) * 0.4)
                p.mark(circle(x + way * u * k, z + h * k, (r0 + (r1 - r0) * i / (n - 1)) * k, 10), y, "aquarium_spot", 0.03)
        fin = [(3.3, -0.55), (2.6, -1.35), (1.3, -2.35), (0.3, -2.75), (0.15, -2.45), (0.75, -1.65), (1.25, -0.70)]                 # the broad fin on its side
        p.mark(smooth(q(fin), 4), y - 0.12, "aquarium_fish", 0)
        for u in (0, 1, 2):
            p.wire([(x + way * a * k, y - 0.14, z + b * k) for a, b in ((2.55 - 0.45 * u, -0.85), (1.75 - 0.42 * u, -1.7 + 0.05 * u), (1.05 - 0.28 * u, -2.32 + 0.12 * u))], 0.5)
        for u in (0, 1, 2, 3):                                             # gills
            p.wire([(x + way * a * k, y - 0.03, z + b * k) for a, b in smooth([(4.95 - 0.27 * u, 0.12), (4.82 - 0.27 * u, -0.10), (4.90 - 0.27 * u, -0.38)], 3)], 0.6)
        p.wire([(x + way * a * k, y - 0.03, z + b * k) for a, b in smooth([(7.24, 0.10), (6.7, 0.02), (6.1, 0.10), (5.75, 0.26)], 4)], 0.9)                                # its mouth
        p.mark(circle(x + way * 6.0 * k, z + 0.80 * k, 0.24 * k, 16), y, "aquarium_spot", 0.03); p.mark(circle(x + way * 6.05 * k, z + 0.80 * k, 0.13 * k, 12), y, "aquarium_weed", 0.045)
        for w in ([(7.15, 0.0), (7.7, -0.35), (7.85, -0.95), (7.6, -1.5)], [(6.9, -0.3), (7.25, -0.8), (7.15, -1.35), (6.8, -1.75)]):
            stroke(p, smooth(q(w), 4), 0.075 * k, y - 0.02, "aquarium_belly")


def small_fish(p, x, z, k, y, mat, a=0.0):
    """One of a shoal. a: which way it swims, in radians."""
    c, s = math.cos(a), math.sin(a)
    q = [(0.50, 0.0), (0.22, 0.17), (-0.16, 0.13), (-0.34, 0.02), (-0.56, 0.17), (-0.50, 0.0), (-0.56, -0.15), (-0.34, -0.02), (-0.14, -0.13), (0.22, -0.13)]
    p.mark([(x + (u * c - v * s) * k, z + (u * s + v * c) * k) for u, v in q], y, mat)


def shoal(name, x, y, z, r0, r1, n, k, mat, speed, turn0=0.0):
    """Small fish that swim round and round, always forwards."""
    with S.part(name, turn=(x, y, z, speed), line=0) as p:
        for i in range(n):
            t = turn0 + math.tau * i / n * 0.80 + R.uniform(-0.09, 0.09)
            r = r0 + (r1 - r0) * R.random()
            small_fish(p, x + r * math.cos(t), z + r * math.sin(t), k * R.uniform(0.75, 1.2), y + R.uniform(-0.5, 0.5), mat, t + (math.pi / 2 if speed > 0 else -math.pi / 2))


def ray(name, x, y, z, k, way, ride):
    """A flat fish on its way over the tunnel, seen a little from below."""
    q = lambda pts: [(x + way * a * k, z + b * k) for a, b in pts]
    with S.part(name, ride=ride, line=0.8) as p:
        p.mark(smooth(q([(1.5, 0.0), (0.9, 0.35), (0.1, 0.75), (-0.75, 1.60), (-1.30, 1.95), (-1.15, 1.05), (-1.25, 0.15), (-1.05, -0.40), (-1.2, -0.95), (-1.55, -1.35), (-0.55, -1.10), (0.5, -0.45)]), 4, True), y, "aquarium_belly")
        p.mark(smooth(q([(1.5, 0.0), (0.9, 0.35), (0.1, 0.75), (-0.75, 1.60), (-1.30, 1.95), (-1.0, 0.95), (-0.4, 0.30), (0.4, 0.08)]), 4, True), y, "aquarium_fish", 0.02)
        stroke(p, smooth(q([(-1.2, 0.0), (-2.2, 0.05), (-3.2, 0.35), (-4.2, 0.32)]), 4), 0.07 * k, y + 0.02, "aquarium_fish")
        for u in (0.95, 0.75, 0.55):
            p.wire([(x + way * u * k, y - 0.03, z - 0.04 * k), (x + way * (u - 0.06) * k, y - 0.03, z - 0.22 * k)], 0.5)


def life():
    big_fish("the big fish, low", 33.6, 14.0, 3.15, 1.0, 1, (3.4, 0.5, 52))
    big_fish("the big fish, high", 35.6, 14.0, 9.55, 1.0, -1, (-3.6, 0.6, 58))
    ray("ray over the tunnel", 41.0, 9.0, 13.2, 1.15, -1, (-9.0, 0.8, 44)); ray("ray at the foot", 25.6, 10.5, 1.6, 0.9, 1, (7.0, 1.6, 40))
    shoal("shoal", 35.0, 11.6, 6.6, 6.0, 7.8, 34, 0.85, "aquarium_belly", 3.2); shoal("shoal, gold", 36.0, 7.6, 6.4, 4.7, 5.7, 13, 0.62, "aquarium_gold", -4.4, 2.2)


def tank_front():
    """What holds the glass at its foot: a sill, a beam under the tunnel, and only three posts."""
    line = piece(GROUND, LEFT, 49.4)
    with S.part("frame of the tank", sun=0) as p:
        flat = [(LEFT, 0.10), (27.0, -1.65), (41.0, -1.65), (41.0, -0.62), (49.4, -0.62)]
        p.extrude([(a, -3.2) for a, _ in (flat[0], flat[-1])] + flat[::-1], "xz", 4.35, PANE + 0.25, "hall_dark")
        for x in (27.4, 41.6):
            p.box(x - 0.42, x + 0.42, 3.5, 4.3, at(GROUND, x), at(TUNNEL, x) - 0.95, "hall_dark"); p.box(x - 0.62, x + 0.62, 3.4, 4.4, at(GROUND, x), at(GROUND, x) + 0.35, "hall_dark", skip="b")
        p.box(LEFT - 0.7, LEFT + 0.25, 3.3, PANE + 0.6, -2, 7.0, "hall_dark"); p.poly([(LEFT - 0.6, 8.1, -2), (LEFT - 0.6, PANE + 0.6, -2), (LEFT - 0.6, PANE + 0.6, 7.0), (LEFT - 0.6, 8.1, 7.0)], "hall_wall")
        top = piece(TUNNEL, LEFT, 49.4)
        p.extrude([(x, z - 1.02) for x, z in top] + [(x, z - 0.1) for x, z in top[::-1]], "xz", BACK, PANE + 0.2, "hall_dark")
    with S.part("light on the floor of the foot", sun=0, floor=1, line=0) as p:
        g = piece(GROUND, 21.4, 41.0)
        for a, b in ((22.4, 26.9), (28.2, 40.9)):
            sheet(p, [(a, 4.3), (b, 4.3)] + [(x, F + 0.15) for x, _ in ((b + 1.0 if b < 40 else b, 0), (a - 1.6, 0))], g, "aquarium_glow") if a > 27 else None
        sheet(p, [(27.0, 4.3), (27.0, F + 0.15), (24.2, 0.6), (22.2, 4.3)], g, "aquarium_glow")
        sheet(p, [(43.0, 4.3), (48.6, 4.3), (48.6, 1.0), (42.4, F + 0.6)], -1.0, "aquarium_glow")
    with S.part("light on the ceiling of the foot", sun=0, line=0) as p:
        sheet(p, [(27.0, BACK), (38.0, BACK), (38.0, 0.6), (34.0, -0.2), (29.0, 0.1), (27.0, 1.2)], 5.0 - 0.14, "aquarium_glow", True)


# ================================================================== the floors of the way
def under(name, line, x0, x1, low, first, step=6.0, w=1.05, y1=4.0, left=True):
    """The dark wall under a floor, set back a little, with pillars."""
    with S.part(name) as p:
        g = piece(line, x0, x1)
        p.extrude([(x0, low), (x1, low)] + [(x, z - 0.98) for x, z in g[::-1]], "xz", F + 0.20, y1, "under", sides=["under", "under"] + [""] * (len(g) - 1) + ["under" if left else ""])   # no face right behind a pale rim: it would show through
        x = first
        while x + w < x1:
            p.extrude([(x, low), (x + w, low), (x + w, at(line, x + w) - 0.99), (x, at(line, x) - 0.99)], "xz", F + 0.05, F + 0.20, "under", back=False)
            x += step
        for _ in range(round((x1 - x0) * 0.35)):
            u = R.uniform(x0 + 0.3, x1 - 0.3)
            p.drip(u, at(line, u) - 1.0, F + 0.20, min(R.uniform(0.4, 1.7), max(at(line, u) - 0.9 - low, 0.1)), "under_drip")


def ground_floor():
    with S.part("plaza", floor=1) as p:
        p.ground(piece(GROUND, -9, 9), F, 14.0, deep=1.0)
        p.chips(-8, 8.4, -RIM, F, "edge", 0.8); red_line(p, piece(GROUND, 3.0, 9))
        for x in range(-8, 9, 3):
            p.wire([(x + 0.4, F + 0.1, 0.005), (x + 0.4, 13.9, 0.005)], 0.35)
        for y in (1.0, 4.2, 8.4):
            p.wire([(-9, y, 0.005), (9, y, 0.005)], 0.35)
    with S.part("hall floor", floor=1) as p:
        g = piece(GROUND, 9, 52)
        p.ground(g, F, PANE - 0.2, deep=1.0, top="hall_floor", ramp="hall_floor", smooth=True)
        p.box(9, LEFT - 0.6, PANE - 0.2, 8.0, -0.5, 0, "hall_floor", skip="klr", front="hall_wall")
        p.chips(12, 40, -2 - RIM, F, "edge", 0.0)
    water_line("water along the hall", piece(GROUND, 9.05, 40.95), piece(GROUND, 41.05, 51.95))
    under("below", piece(GROUND, -9, 41), -9, 41, -14, -8); under("below the podium", piece(GROUND, 41, 52.6), 41, 52.6, -14, 41.0, left=False)


def middle_floor():
    with S.part("tunnel floor", floor=1) as p:
        p.ground(piece(TUNNEL, 11, 57), F, BACK, deep=1.0, top="hall_floor", ramp="hall_floor", smooth=True, ends="b", rim="hall_post")
        p.box(9, LEFT - 0.25, BACK, 7.0, 7, 8, "hall_floor", skip="fkl")
    water_line("water along the tunnel", piece(TUNNEL, 11, 56.9))
    with S.part("under the tunnel", sun=0) as p:
        soffit(p, piece(TUNNEL, 11, 57), F + 0.04, BACK, 1.0)
        p.box(9, LEFT - 0.3, BACK, 8.0, 6.86, 7.0, "hall_dark")
        for x in (13.4, 18.4, 23.0, 27.4, 32.0, 36.8, 41.6, 46.0, 50.4):
            z = at(TUNNEL, x) - 1.1
            p.extrude([(x - 0.22, z - 0.34), (x + 0.22, z - 0.34), (x + 0.22, at(TUNNEL, x + 0.22) - 1.05), (x - 0.22, at(TUNNEL, x - 0.22) - 1.05)], "xz", F + 0.4, BACK + (4.6 if x < 20 else 0.0), "hall_dark")


def top_floor():
    with S.part("bridge", floor=1) as p:
        p.ground(piece(TOP, 15, 52), F, 1.8, deep=1.0, top="hall_floor", ramp="hall_floor", smooth=True, ends="ab", rim="hall_post")
        p.box(9, 20.4, 3.4, 7.0, 15, 16, "edge", top="hall_floor", skip="kl"); p.box(15, 20.4, 1.8, 3.4, 15, 16, "edge", top="hall_floor", skip="fk")
        p.box(RIGHT, 52, 1.8, 8.0, 15, 16, "edge", top="hall_floor", skip="fk")
    water_line("water along the bridge", piece(TOP, 15.1, 51.95))
    with S.part("under the bridge", sun=0) as p:
        soffit(p, piece(TOP, 15, 52), F + 0.04, 1.8, 1.0); p.box(9, 20.4, 3.4, 7.0, 14.88, 15.0, "hall_dark"); p.box(15, 20.4, 1.8, 3.4, 14.88, 15.0, "hall_dark")
        for x in (17.4, 23.0, 27.0, 31.0, 35.0, 39.0, 45.0, 50.4):
            z = at(TOP, x) - 1.1
            p.box(x - 0.18, x + 0.18, F + 0.35, 1.8, z - 0.3, z + 0.06, "hall_dark", skip="t")
    with S.part("rail of the bridge") as p:
        p.rail(piece(TOP, 19.4, 42.9), 19.4, 42.9, 1.66, "rail", 1.1, 2.6, 0.05)
        ring_(p, 27.0, 17.62, 0.34, 0.14, 1.52, "vend", "cloth")
        for x, k in ((24.0, 1.0), (24.55, 0.85)):
            p.lathe(x, 1.2, [(0.17 * k, 17), (0.23 * k, 17 + 0.44 * k), (0.25 * k, 17 + 0.46 * k), (0.20 * k, 17 + 0.42 * k)], "hall_teal", 16)
    pump_deck(); roof_lamps(); footbridge(); terrace()


# ================================================================== the tunnel
ARCH = [(BACK, 6.0), (BACK + 0.05, 7.6), (BACK - 0.22, 9.2), (BACK - 0.95, 10.6), (1.2, 11.6), (-0.3, 12.05)]                 # the glass, seen from the side: depth and height


def tunnel():
    arch = smooth(ARCH, 4)

    def frame(p, x, w, thick, mat, side=None):
        foot = at(TUNNEL, x)
        q = [(y, foot + (z - 6.0) * (12.05 - foot) / 6.05) for y, z in arch]
        i = [(y - thick if z < 9.5 else y - thick * 0.4, z - (0.0 if z < 9.5 else thick)) for y, z in q]
        p.extrude(q + i[::-1], "yz", x - w, x + w, mat, side=side)
    with S.part("crown of the tunnel", sun=0) as p:
        a, b = 21.45, 49.3
        p.box(a, b, F + 0.02, -0.1, 12, 13, "hall_dark", skip="lr"); p.box(a, b, F, F + 0.02, 12.78, 12.9, "hall_post", skip="lr"); p.box(a, b, F, F + 0.02, 12.1, 12.22, "hall_post", skip="lr")
        for x in (28, 35, 42):
            p.box(x - 0.35, x + 0.35, F - 0.04, F + 0.1, 11.98, 13.02, "hall_dark")
    with S.part("rings of the tunnel", sun=0) as p:
        for x in (28.0, 35.0, 42.0):
            frame(p, x, 0.22, 0.30, "hall_dark")
    with S.part("mouths of the tunnel", sun=0) as p:                       # a pale collar at both ends
        for x in (21.0, 49.75):
            frame(p, x, 0.45, 0.55, "ring", "ring_side"); p.box(x - 0.45, x + 0.45, F - 0.05, 0.0, 11.9, 13.1, "ring", bottom="ring_side")
            p.bolts([(x, 12.5)], F - 0.05, 0.12, 0.6)
    with S.part("walls over the mouths", sun=0, line=0) as p:
        for a, b, low in ((LEFT - 0.6, LEFT, 7.0), (RIGHT, 50, 6.0)):
            top = [(-0.1, 15.2), (1.85, 15.2), (1.85, 16.4), (8.0, 16.4)] if a < 30 else [(-0.1, 14.95), (8.0, 14.95)]
            p.extrude([(-0.1, 13.0)] + top + [(8.0, low), (BACK, low)] + arch[1:][: -1], "yz", a, b, "hall_wall", side="hall_dark")
    with S.part("glass of the tunnel", sun=0, line=0.5) as p:
        for z in (8.2, 10.4):
            y = next(a for a, b in arch if b >= z)
            p.wire([(LEFT, y, z), (50, y, z)], 0.5)
    with S.part("line of light in the tunnel", sun=0, line=0.5) as p:
        g = piece(TUNNEL, 21.5, 49.3)
        p.extrude([(x, z + 0.02) for x, z in g] + [(x, z + 0.14) for x, z in g[::-1]], "xz", BACK - 0.12, BACK - 0.02, "aquarium_top")
    with S.part("light on the floor of the tunnel", sun=0, floor=1, line=0) as p:
        g = piece(TUNNEL, 21, 50)
        for a, b in ((28.6, 34.5), (35.5, 37.9), (22.2, 26.9), (43.0, 48.8)):
            sheet(p, [(a, BACK - 0.15), (b, BACK - 0.15), (b - 0.6, F + 0.16), (a - 1.0 if a > 23 else a - 0.6, F + 0.16)], g, "aquarium_glow")
    with S.part("end of the tunnel") as p:                                 # its last piece hangs over the cove
        p.railing(50.6, 56.85, BACK - 0.12, 7, "rail", 1.15, 2.0, 0.05)
        g = at(GROUND, 54.15)
        p.box(53.8, 54.5, 2.3, 3.0, g - 0.3, 6.0, "hall_post"); p.box(53.55, 54.75, 2.05, 3.25, g - 0.4, g + 0.28, "hall_dark")
        for s in (-1, 1):
            p.extrude([(54.15 + s * 0.35, 4.2), (54.15 + s * 0.35, 4.7), (54.15 + s * 1.5, 5.95), (54.15 + s * 1.95, 5.95)], "xz", 2.5, 2.8, "hall_post")


# ================================================================== the shell of the house
def walls():
    y = 7.0
    win = [(a, b, z, z + 5.5) for a, b in ((11.5, 14.5), (15.9, 18.9)) for z in (9.0, 17.1)]
    with S.part("back of the lift hall") as p:
        q = LEFT - 0.25
        p.extrude([[(9, 7.9), (q, 7.9), (q, WATER - 0.1), (LEFT, WATER - 0.1), (LEFT, 24.2), (9, 24.2)]] + [arched(*w) for w in win], "xz", y, y + 0.4, "hall_wall")
        for z in (8.0, 16.0):
            p.box(11, LEFT - 0.6, y - 0.06, y, z, z + 0.72, "hall_teal", skip="k"); p.box(11, LEFT - 0.6, y - 0.12, y, z + 0.72, z + 0.84, "hall_post", skip="k")
    with S.part("windows of the lift hall", line=0.8) as p:
        for a, b, z0, z1 in win:
            m = (a + b) / 2
            for q in (a, b, m):
                p.box(q - 0.06, q + 0.06, y + 0.10, y + 0.24, z0, z1 - (0.0 if q == m else 1.5), "hall_dark")
            for h in (z0, z0 + 2.0, z0 + 4.0):
                p.box(a, b, y + 0.10, y + 0.24, h - 0.05, h + 0.06, "hall_dark")
            p.box(a - 0.12, b + 0.12, y - 0.18, y + 0.1, z0 - 0.14, z0, "hall_post")
    with S.part("light in the lift hall", sun=0, line=0) as p:
        for z in (8.84, 16.84):
            slanted(p, 17.0, 1.5, y, 18.95, LEFT - 0.6, z, z + 6.6, lift=0.03)
        lit_wall(p, 15.2, y, 8.84, 14.4, 1.7, 11, 20.4); lit_wall(p, 15.2, y, 16.84, 22.6, 1.9, 11, 20.4)
    with S.part("a bench and a palm in the lift hall") as p:
        bench_(p, 17.0, 19.0, 6.2, 8.0); parts.plant(p, 19.8, 6.0, 8.0, R, 1.5, "hall_teal", "bush")
        parts.crate(p, 19.3, 4.4, 16.0, 1.0, 0.7, 0.8, "wood"); parts.crate(p, 19.45, 4.5, 16.7, 0.8, 0.55, 0.7, "unit")
    with S.part("end of the tank, left", line=0) as p:                    # no lines of its own: they would show in the water. Two are drawn by hand
        p.box(LEFT - 0.6, LEFT - 0.25, 7.0, FAR, 7.0, WATER, "hall_wall", skip="frtk"); p.box(LEFT - 0.6, LEFT, 7.0, FAR, WATER, 24.2, "hall_wall", skip="b")
    with S.part("edges of the end of the tank, left") as p:
        p.box(LEFT - 0.6, LEFT, 1.8, 7.0, 16.4, 16.54, "hall_post", skip="bk"); p.wire([(LEFT, 6.99, WATER + 0.4), (LEFT, 6.99, 24.2), (LEFT, FAR, 24.2)], 1.0); p.wire([(LEFT - 0.6, 7.0, 24.2), (LEFT, 6.99, 24.2)], 1.0); p.wire([(LEFT + 0.01, 3.6, WATER - 0.03), (LEFT + 0.01, FAR, WATER - 0.03)], 0.6); p.wire([(RIGHT - 0.01, 3.6, WATER - 0.03), (RIGHT - 0.01, FAR, WATER - 0.03)], 0.6)
    upper_hall()


def cove():
    """The penguins' cove: moulded rocks under the open sky, between the two tanks. Here the way turns round."""
    line = piece(GROUND, 52, 64)
    with S.part("rocks", floor=1) as p:
        p.ground(line, F, 4.6, deep=10, top="lab_floor", ramp="lab_floor", side="lab_wall", lip="lab_lip", smooth=True)
    with S.part("rocks, their foot") as p:                                 # the pale crust ends in a broken edge, below it is dark
        low = {52: -1.9, 53.1: -1.5, 54.3: -2.0, 55: -1.35, 55.9: 0.35, 57.0: 0.95, 57.9: 0.55, 59.2: 1.05, 60.3: 0.62, 61.0: 0.9, 61.6: 3.5, 62.4: 3.05, 63.3: 3.75, 64.0: 3.3}
        q = sorted(low.items())
        p.mark([(51.88, -14), (64, -14)] + q[::-1] + [(51.88, -1.95)], F, "under", 0.012); p.wire([(a, F - 0.016, b) for a, b in q], 0.8)
        for a, b, c, d in ((57.9, 0.55, 58.1, 1.35), (60.3, 0.62, 60.0, 1.3), (62.4, 3.05, 62.7, 4.3), (56.2, 0.5, 56.0, 1.2)):
            p.wire([(a, F - 0.014, b), ((a + c) / 2 + 0.09, F - 0.014, (b + d) / 2), (c, F - 0.014, d)], 0.5)
        for _ in range(8):
            u = R.uniform(52.5, 63.5)
            p.drip(u, at(q, u) - 0.05, F - 0.012, R.uniform(0.5, 1.6), "under_drip")
    water_line("water along the rocks", piece(GROUND, 52.05, 54.95), [(55.15, 2), (60.9, 2)], [(61.15, 5), (63.0, 5)])
    with S.part("ice of plaster") as p:                                    # what the penguins thought was the south pole
        for pts, y, deep, mat in (([(51.9, -0.5), (51.9, 1.5), (53.0, 2.7), (54.1, 2.3), (54.7, 0.9), (56.0, 0.4), (56.0, -0.5)], 7.6, 1.6, "lab_wall"),
                                  ([(55.2, -0.5), (55.8, 1.6), (56.7, 3.0), (57.3, 2.7), (58.0, 4.1), (59.0, 4.9), (59.9, 3.7), (60.4, 2.2), (61.4, 1.6), (61.4, -0.5)], 6.4, 2.4, "lab_wall"),
                                  ([(60.0, -0.5), (60.6, 3.6), (61.8, 5.2), (62.4, 6.9), (63.4, 7.5), (64.0, 6.2), (64.6, 5.4), (64.6, -0.5)], 5.4, 2.6, "lab_wall")):
            p.extrude(pts, "xz", y, y + deep, mat)
        for pts, y in (([(57.3, 2.7), (58.0, 4.1), (59.0, 4.9), (58.6, 3.3), (57.9, 1.4), (57.2, 0.0), (56.4, 0.0), (56.7, 1.4)], 6.4), ([(62.4, 6.9), (63.4, 7.5), (63.0, 5.4), (62.4, 3.4), (61.6, 3.2), (61.8, 5.2)], 5.4), ([(53.0, 2.7), (54.1, 2.3), (53.6, 1.0), (52.9, 0.8)], 7.6)):
            p.mark(pts, y, "lab_drip", 0.01)
        for pts, y in (([(59.0, 4.9), (58.6, 3.3), (59.2, 1.9)], 6.4), ([(63.4, 7.5), (63.0, 5.4), (63.7, 4.2)], 5.4)):
            p.wire([(a, y - 0.015, b) for a, b in pts], 0.6)
        p.box(51.9, 64.4, 9.6, 9.9, -3, 1.4, "hall_teal"); p.box(51.9, 64.4, 9.5, 10.0, 1.4, 1.54, "hall_post")
        p.railing(51.95, 64.2, 9.75, 1.54, "rail", 0.9, 2.1, 0.05)
        p.box(51.9, 64.4, 4.6, 9.6, -1.4, -0.9, "lab_side", top="hall_teal")
    for i, (x, y, z, k, s) in enumerate(((52.9, 5.4, -0.9, 0.95, 1), (59.4, 3.5, 2.0, 0.95, -1), (57.0, 4.0, 2.0, 0.8, 1))):
        with S.part(f"penguin {i}", line=0.9) as p:
            penguin(p, x, y, z, k, s)
    with S.part("shadows in the cove", sun=0, floor=1, line=0) as p:
        for x, y, z, a, b in ((52.95, 5.42, -0.9, 0.42, 0.15), (59.35, 3.52, 2.0, 0.44, 0.17), (57.05, 4.02, 2.0, 0.38, 0.14), (60.3, 4.25, 2.0, 0.42, 0.24),
                              (65.3, 2.72, 5.012, 0.46, 0.20), (69.0, 2.32, 5.012, 0.52, 0.22), (69.7, 2.62, 5.012, 0.34, 0.16), (66.1, 3.3, 5.012, 0.36, 0.16), (66.6, 2.4, 5.012, 0.60, 0.54), (68.1, 2.8, 5.012, 0.44, 0.40)):
            p.poly([(x + a * math.cos(t), y + b * math.sin(t), z + 0.009) for t in (math.tau * i / 16 for i in range(16))], "hall_shade")
    side_of_the_tank_house(); cylinder(); cove_lamps(); neighbours()


def lift():
    """The round lift: a cabin without a front, between two brass rails."""
    x, y, z, r = 13.0, 0.75, 8.0, 2.06                                     # r: the rails of the shaft go by it
    c = 1.90                                                               # and the cabin. It has to stay inside columns 11 to 15: only there it feels her
    around = lambda a, q=r: (x + q * math.cos(math.radians(a)), y + q * math.sin(math.radians(a)))
    with S.part("lift", lift=0) as p:
        p.slab(circle(x, y, c, 36), z, 0.20, top="hall_floor", side="hall_gold", lip="lab_lip")
        p.lathe(x, y, [(c, z + 4.30), (c + 0.05, z + 4.34), (c + 0.05, z + 4.56), (c * 0.8, z + 4.78), (0.3, z + 4.95)], "hall_gold", 32, sides=["hall_gold", "hall_gold", "hall_dark", "hall_dark"])
        p.lathe(x, y, [(0.95, z + 4.24), (0.95, z + 4.31)], "lamp", 24)
        for a in (12, 38, 64, 90, 116, 142, 168):
            u, v = around(a, c - 0.08)
            p.box(u - 0.045, u + 0.045, v - 0.045, v + 0.045, z, z + 4.32, "hall_gold", skip="tb")
        for h, k in ((1.05, 0.05), (0.18, 0.04), (3.4, 0.035)):
            p.tube([(*around(a, c - 0.08), z + h) for a in range(12, 169, 12)], k, "hall_gold", 6)
    with S.part("shaft of the lift") as p:
        for a in (30, 150):
            u, v = around(a, r + 0.34)
            p.box(u - 0.10, u + 0.10, v - 0.10, v + 0.10, 8.0, 22.95, "hall_gold")
        for h in (11.2, 14.9, 19.0, 22.4):
            q, i = [around(a, r + 0.50) for a in range(4, 177, 9)], [around(a, r + 0.28) for a in range(4, 177, 9)]
            p.extrude(q + i[::-1], "xy", h, h + (0.30 if h != 14.9 else 1.0), "hall_gold")
        v = around(30, r + 0.34)[1]
        p.box(x - 2.3, x + 2.3, v - 0.16, v + 0.16, 22.95, 23.3, "hall_dark"); p.box(x - 0.3, x + 0.3, v - 0.5, v - 0.16, 22.9, 23.25, "hall_dark")
        p.cyl((x, v - 0.75, 22.75), (x, v - 0.5, 22.75), 0.62, "hall_gold", 26); p.cyl((x, v - 0.8, 22.75), (x, v - 0.75, 22.75), 0.14, "frame", 12)
        ring(p, x, 22.75, 0.42, 0.05, v - 0.75, "ink", 24)
    with S.part("cable of the lift") as p:                                 # it runs down behind the cabin
        for s in (-0.6, 0.6):
            p.wire([(x + s, y + r + 0.14, 22.75), (x + s, y + r + 0.14, 8.2)], 0.9)
    with S.part("light under the lift", sun=0, floor=1, line=0) as p:
        lit_floor(p, x, y, 8.0, 2.6, 2.2)


def house_front():
    """The side of the house one sees from the plaza: a dark pier over the open doors."""
    with S.part("house front") as p:
        p.box(9, 11, F, 8.5, 5, 27, "navy", right="hall_wall"); p.box(9, 11, 3.6, 8.5, 0, 5, "navy", right="hall_wall")
        p.box(8.94, 11.06, F - 0.06, 3.7, 4.86, 5.14, "navy_edge"); p.box(8.94, 11.06, F - 0.06, 8.5, 8.55, 8.75, "navy_edge")
        for z in (12.4, 16.2, 20.0, 23.8):
            p.wire([(9, F - 0.008, z), (11, F - 0.008, z)], 0.5)
        for x, z, h in ((9.3, 4.86 + 3.6, 0.9), (10.7, 12.4, 1.3), (9.5, 20.0, 1.6), (10.5, 23.8, 0.8)):
            p.drip(x, z, F, h, "navy_drip")
        p.bolts([(9.22, z) for z in (6.0, 7.2, 9.6, 11.0)] + [(10.78, z) for z in (6.0, 7.2, 9.6, 11.0)], F, 0.05, 0.5)
        for x in (9.0, 10.86):                                             # the doors stand open: four leaves folded against the wall
            p.box(x, x + 0.14, 3.3, 3.6, 0, 4.86, "frame")
        for i, x in enumerate((9.18, 9.62, 10.06, 10.48)):
            p.box(x, x + 0.40, 3.46 - 0.05 * (i % 2), 3.6, 0.05, 4.4, "frame"); p.mark(rect(x + 0.06, x + 0.34, 0.5, 4.25), 3.46 - 0.05 * (i % 2), "warm")
            p.mark(rect(x + 0.06, x + 0.34, 1.6, 1.7), 3.46 - 0.05 * (i % 2), "frame", 0.012)
    with S.part("lamp over the doors", sun=0) as p:
        p.box(9.2, 10.8, -0.6, 2.6, 4.74, 4.86, "frame", bottom="lamp")
    with S.part("lamp over the doors, light", sun=0, floor=1, line=0) as p:
        lit_floor(p, 9.9, 1.0, 0, 2.5, 2.3)
    with S.part("lamp over the doors, light in the air", sun=0, line=0) as p:
        shine(p, 10.0, 2.9, 4.7, 0.01, 1.6, 4.4)


def facade():
    """The old front hall: a pale wall under a roof like two waves."""
    y = 8.6
    x0, x1 = 0.6, 9.1
    top = [(x0 + (x1 - x0) * i / 34, 10.2 + 1.15 * abs(math.sin(math.pi * (i / 34) * 2.0)) ** 0.8) for i in range(35)]
    with S.part("old front hall") as p:
        p.extrude([(x0, 0), (x1, 0)] + top[::-1], "xz", y, y + 6, "hall_wall")
        p.extrude([(a, b) for a, b in top] + [(a, b + 0.36) for a, b in top[::-1]], "xz", y - 0.5, y + 6.2, "hall_teal")
        p.box(x0 - 0.08, x1, y - 0.10, y, 0, 1.0, "hall_teal", skip="k"); p.box(x0 - 0.12, x1, y - 0.16, y, 1.0, 1.14, "hall_post", skip="k")
        for k in range(9):                                                 # painted waves
            c = x0 + 0.62 + 0.95 * k
            for r in (0.40, 0.20):
                stroke(p, [(c + r * math.cos(math.radians(g)), 1.66 + r * math.sin(math.radians(g))) for g in range(0, 181, 20)], 0.07, y, "hall_teal")
        p.drip(1.2, 10.2, y, 1.7, "stone_drip"); p.drip(1.36, 10.2, y, 0.8, "stone_drip"); p.drip(4.9, 10.2, y, 1.1, "stone_drip"); p.crack(1.7, 4.6, y, 0.9)
        p.tube([(1.0, y - 0.14, 1.1), (1.0, y - 0.14, 10.1)], 0.08, "pipe", 8)


def street():
    """What the plaza opens to: a wet street that goes on, a tram that waits, and lamps that get smaller."""
    with S.part("street behind the plaza", floor=1) as p:
        p.box(-24, 0.6, 14.0, 26, -0.3, 0, "asphalt", skip="fklr")
    with S.part("tram stop", line=0.9) as p:
        p.box(-24, 0.4, 11.4, 11.7, 0, 0.14, "coping")
        for x in (-3.0, -0.2):
            p.box(x - 0.06, x + 0.06, 9.0, 9.12, 0, 2.7, "frame")
        p.box(-3.4, 0.2, 8.5, 10.4, 2.7, 2.86, "hall_teal", bottom="ceil"); p.box(-2.8, -0.5, 9.3, 9.75, 0.42, 0.55, "seat_out")
        for x in (-2.6, -0.7):
            p.box(x - 0.05, x + 0.05, 9.45, 9.6, 0, 0.42, "frame")
        p.box(-3.02, -0.18, 9.98, 10.02, 0.5, 2.7, "pane")
    with S.part("tram", line=0.85) as p:
        x0, x1, y = -15.5, -1.4, 13.0
        p.extrude(rounded(x0, x1, 0.45, 3.9, 0.35, 4, "cd"), "xz", y, y + 2.4, "hall_cream"); p.box(x0 + 0.4, x1 - 0.4, y + 0.2, y + 2.2, 0.08, 0.45, "frame")
        p.mark(rect(x0, x1, 0.55, 1.35), y, "hall_teal"); p.box(x0 + 1, x1 - 1.4, y + 0.4, y + 2.0, 3.9, 4.15, "unit")
        u = x0 + 0.5
        while u + 1.5 < x1:
            p.mark(rounded(u, u + 1.45, 1.75, 3.2, 0.12, 2), y, "window"); p.mark(rect(u, u + 1.45, 2.95, 3.12), y, "window_shade", 0.012)
            u += 1.75
        p.tube([(x1 - 3.0, y + 1.2, 4.15), (x1 - 4.2, y + 1.2, 4.9), (x1 - 3.0, y + 1.2, 5.7)], 0.05, "frame", 6)
        p.wire([(-40, y + 1.2, 5.75), (20, y + 1.2, 5.75)], 0.6)
    with S.part("lamps of the street") as p:
        for x, y, h in ((-0.6, 7.0, 6.2), (-7.2, 11.0, 6.2), (-15.0, 17.0, 6.2)):
            p.box(x - 0.16, x + 0.16, y - 0.16, y + 0.16, 0, 0.5, "stone"); p.tube(bend([(x, y, 0.4), (x, y, h - 0.4), (x + 1.4, y, h)], 0.5), 0.075, "deck", 8)
            p.box(x + 0.9, x + 1.9, y - 0.18, y + 0.18, h - 0.06, h + 0.08, "deck"); p.box(x + 1.0, x + 1.8, y - 0.14, y + 0.14, h - 0.14, h - 0.06, "lamp")
    with S.part("lamps of the street, light", sun=0, floor=1, line=0) as p:
        lit_floor(p, 0.8, 5.6, 0, 2.6, 2.2); lit_floor(p, -5.8, 10.4, 0, 2.6, 1.6)
    with S.part("lamps of the street, light in the air", sun=0, line=0) as p:
        shine(p, 0.8, 7.0, 6.06, 0, 0.8, 5.0); shine(p, -5.8, 11.0, 6.06, 0, 0.8, 5.0)


def diving_bell():
    """The ticket booth: an old iron diving bell on three feet."""
    x, y = 6.5, 2.0
    with S.part("diving bell") as p:
        p.lathe(x, y, [(1.30, 0.42), (1.42, 0.42), (1.42, 0.72), (1.30, 0.72), (1.22, 1.9), (1.06, 2.36), (0.72, 2.62), (0.5, 2.66), (0.5, 2.88)], "vend_low", 30, sides=["frame", "rail", "rail", "vend_low", "vend_low", "vend_low", "vend_low", "rail"])
        p.lathe(x, y, [(1.265, 1.42), (1.265, 1.56)], "rail", 30, caps=False)
        for a in (200, 270, 340):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            p.box(x + 1.2 * c - 0.13, x + 1.2 * c + 0.13, y + 1.2 * s - 0.13, y + 1.2 * s + 0.13, 0, 0.5, "frame", skip="b")
        for i in range(11):                                                # rivets, as short strokes
            a = math.radians(196 + 14.8 * i)
            c, s = math.cos(a), math.sin(a)
            p.wire([(x + 1.44 * c - 0.03, y + 1.44 * s, 0.57), (x + 1.44 * c + 0.03, y + 1.44 * s, 0.57)], 0.9)
        p.cyl((x - 0.12, 0.62, 1.28), (x - 0.12, 0.95, 1.28), 0.60, "rail", 26, cap="rail"); p.cyl((x - 0.12, 0.60, 1.28), (x - 0.12, 0.80, 1.28), 0.47, "frame", 24)
    with S.part("light in the diving bell", sun=0) as p:
        p.mark(circle(x - 0.12, 1.28, 0.43, 24), 0.60, "warm", 0.012)
        p.mark(cut(circle(x - 0.12, 1.28, 0.43, 24), x - 1, x + 1, 0.8, 1.10), 0.60, "warm_dark", 0.02)
        p.mark([(x + 0.02, 1.10), (x + 0.02, 1.34), (x + 0.10, 1.44), (x + 0.20, 1.34), (x + 0.22, 1.10)], 0.60, "warm_deep", 0.026)                                   # who sells the tickets
    with S.part("ledge of the diving bell") as p:
        p.box(x - 0.62, x + 0.38, 0.42, 0.70, 0.70, 0.78, "coping"); p.box(x + 0.62, x + 1.12, 0.93, 0.97, 1.0, 1.62, "sign")
        for z in (1.14, 1.28, 1.42):
            p.wire([(x + 0.70, 0.925, z), (x + 1.04, 0.925, z)], 0.6)
    with S.part("lid of the diving bell", floor=2) as p:
        p.box(5, 8, -0.74, 3.0, 3 - RIM, 3, "deck_lip", top="fascia", bottom="deck_low"); p.box(5.05, 7.95, -0.68, -0.58, 2.78, 3 - RIM, "rail")
        for u in (5.5, 6.5, 7.5):
            p.box(u - 0.07, u + 0.07, -0.6, 2.9, 2.72, 3 - RIM, "rail", skip="t")
    with S.part("shadow of the diving bell", sun=0, floor=1, line=0) as p:
        sheet(p, [(x + 1.6 * math.cos(math.tau * i / 20) - 0.3, y + 1.5 * math.sin(math.tau * i / 20)) for i in range(20)], 0.0, "hall_shade")


def neon_sign():
    """The house sign: the spotted fish in a ring of light, over the plaza."""
    x, y, z, r = 5.55, 1.1, 6.35, 1.95
    with S.part("neon sign, box") as p:
        p.extrude(circle(x, z, r, 40), "xz", y, y + 0.4, "neon_box")
        for h in (z + 0.9, z - 0.9):
            p.box(x + 1.6, 9.0, y + 0.14, y + 0.28, h - 0.07, h + 0.07, "frame")
    with S.part("neon sign", reads=1) as p:
        for q, w, mat in ((r - 0.14, 0.10, "neon_a"), (r - 0.34, 0.05, "neon_a")):
            ring(p, x, z, q, w, y, mat)
        P = lambda *q: [(x + 0.05 + 0.205 * a, z + 0.42 + 0.235 * b) for a, b in q]
        line = lambda q, w=0.085, mat="neon_b", closed=False: stroke(p, smooth(P(*q), 4, closed), w, y, mat)
        line(((-4.9, 0.60), (-3.2, 1.10), (-1.2, 1.70), (1.0, 2.05), (3.2, 2.15), (5.1, 1.90), (6.4, 1.40), (7.2, 0.60), (6.9, -0.35), (6.2, -0.98), (4.8, -1.50), (2.8, -1.70), (0.6, -1.50), (-1.6, -1.00), (-3.6, -0.38), (-5.2, 0.02)))
        line(((-4.9, 0.60), (-6.0, 1.3), (-7.4, 3.0), (-7.2, 1.2), (-6.4, 0.2), (-7.2, -1.8), (-5.9, -0.7), (-5.2, 0.02)))
        line(((2.8, 2.2), (1.9, 3.1), (0.6, 3.2), (0.3, 2.1)), 0.07); line(((2.8, -1.7), (1.6, -2.9), (0.4, -3.1), (0.9, -1.8)), 0.07)
        for i in range(6):
            p.mark(circle(*P((3.9 - 1.42 * i, 0.55 + 0.02 * i))[0], 0.075 - 0.007 * i, 10), y, "neon_c")
        p.mark(circle(*P((5.9, 0.75))[0], 0.075, 12), y, "neon_a")
        for i, c in enumerate("アクア"):
            for s in parts.KANA[c]:
                stroke(p, [(x + (i - 1) * 0.62 + (u - 0.5) * 0.46, z - 1.20 + v * 0.46) for u, v in s], 0.075, y, "neon_c")


def entrance_hall():
    y, x1, z = 8.0, LEFT - 0.6, 7.0
    with S.part("back of the entrance hall") as p:
        p.box(9, x1 + 0.1, y, y + 0.5, -0.5, z, "hall_wall"); p.box(11, x1 + 0.1, y - 0.07, y, 0, 0.95, "hall_teal", skip="k"); p.box(11, x1 + 0.1, y - 0.13, y, 0.95, 1.07, "hall_post", skip="k")
        for u in (14.2, 17.4):
            p.wire([(u, y - 0.01, 1.07), (u, y - 0.01, 6.8)], 0.35)
        p.drip(19.9, 6.8, y, 1.5, "wall_drip"); p.drip(20.05, 6.8, y, 0.7, "wall_drip")
        poster(p, 11.9, 1.7, 1.0, 1.5, y, R)
    with S.part("map of the house") as p:
        a, b = 17.9, 20.0
        p.box(a, b, y - 0.12, y, 1.45, 3.05, "hall_teal"); p.box(a - 0.06, b + 0.06, y - 0.16, y, 3.05, 3.13, "frame")
        stroke(p, [(a + 0.2, 1.75), (a + 1.6, 1.75), (a + 1.6, 2.25), (a + 0.5, 2.25), (a + 0.5, 2.75), (b - 0.2, 2.75)], 0.07, y - 0.12, "hall_line"); p.mark(circle(a + 0.2, 1.75, 0.11, 12), y - 0.12, "hall_red", 0.02); p.mark(rounded(a + 0.72, a + 1.4, 2.42, 2.6, 0.05, 2), y - 0.12, "aquarium_top", 0.015)
    with S.part("light in the entrance hall", sun=0, line=0) as p:
        slanted(p, 11.0, 2.6, y, 11, x1, 1.07, 6.86, lift=0.03); slanted(p, 14.4, 0.7, y, 11, x1, 1.07, 6.86, lift=0.03)
        lit_wall(p, 13.0, y, 1.07, 6.3, 2.0, 11.0, x1); lit_wall(p, 18.9, y, 1.07, 6.3, 1.9, 11.0, x1)
    with S.part("lamps of the entrance hall", sun=0) as p:
        wall_lamp(p, 13.0, y, 6.35); wall_lamp(p, 18.9, y, 6.35)
    with S.part("turnstiles") as p:
        for i, q in enumerate((1.7, 3.3, 4.9)):
            p.box(12.3, 13.7, q, q + 0.42, 0, 1.02, "unit"); p.box(12.24, 13.76, q - 0.04, q + 0.46, 1.02, 1.12, "frame"); p.mark(rect(12.5, 12.9, 0.62, 0.84), q, "hall_teal"); p.mark(circle(13.35, 0.72, 0.10, 12), q, "hall_gold")
            if i < 2:
                for a in (0.0, 0.42, -0.42):
                    p.cyl((13.0, q + 0.42, 0.86), (13.0 + a, q + 1.25, 0.86 - abs(a) * 0.9 + (0.0 if a else 0.05)), 0.035, "rail", 6)
        p.poly([(12.0, 1.2, 0.007), (14.0, 1.2, 0.007), (14.0, 5.6, 0.007), (12.0, 5.6, 0.007)], "hall_shade")
    skeleton()


def skeleton():
    """A whale that has hung here since the house was opened."""
    y = 4.2
    spine = smooth([(11.55, 4.95), (12.5, 5.52), (13.6, 5.86), (14.8, 5.92), (15.8, 5.72), (16.35, 5.55)], 5)
    up = lambda x: at(spine, x)
    shapes = []
    with S.part("skeleton", sun=0, line=0.85) as p:
        p.tube([(a, y, b) for a, b in spine][::-1], 0.115, "bone", 7, r2=0.045)
        for i in range(17):                                                # one thorn on every vertebra
            x = 11.9 + 0.262 * i
            h, w = 0.14 + 0.022 * i - 0.0016 * max(0, i - 10) ** 2, 0.055 + 0.002 * i
            q = [(x - w, up(x) + 0.03), (x - w * 0.9 - 0.10, up(x) + 0.08 + h), (x + w * 0.5 - 0.10, up(x) + 0.10 + h), (x + w, up(x) + 0.04)]
            p.extrude(q, "xz", y - 0.05, y + 0.05, "bone")
            p.extrude([(a, 2 * up(x) - b + (0.02 if i > 8 else h * 0.5)) for a, b in q], "xz", y - 0.05, y + 0.05, "bone") if i < 9 else None
        for far in (1, 0):
            for i in range(8):
                x = 13.75 + 0.30 * i
                l = 1.62 - 0.075 * abs(i - 5) ** 1.5
                s = 1 if far else -1
                q = [(x, y + s * 0.10, up(x) - 0.02), (x - 0.02, y + s * 0.62, up(x) - 0.20 * l), (x - 0.12, y + s * 0.82, up(x) - 0.62 * l), (x - 0.30, y + s * 0.60, up(x) - l)]
                p.tube(smooth(q, 2), 0.062, "bone", 6, r2=0.035)
        skull = [(16.15, 5.95), (16.55, 6.30), (17.05, 6.26), (17.7, 6.02), (18.35, 5.62), (18.92, 5.05), (18.80, 4.98), (18.2, 5.34), (17.55, 5.56), (17.0, 5.50), (16.75, 5.16), (16.35, 5.10), (16.2, 5.45)]
        p.extrude(skull, "xz", y - 0.42, y + 0.42, "bone")
        for s in (0.5, -0.62):                                             # its lower jaw
            jaw = smooth([(16.42, 5.06), (16.72, 4.52), (17.3, 4.22), (17.95, 4.26), (18.5, 4.56), (18.92, 4.98)], 3)
            p.extrude([(a, b + 0.09) for a, b in jaw] + [(a, b - 0.09) for a, b in jaw[::-1]], "xz", y + s, y + s + 0.12, "bone")
        p.mark([(16.62, 5.42), (16.85, 5.52), (16.92, 5.72), (16.72, 5.82), (16.52, 5.66)], y - 0.42, "hall_dark")
        for q in ([(15.75, 5.0), (15.35, 4.55), (15.1, 4.3)], [(15.1, 4.3), (14.75, 3.75), (14.35, 3.45)], [(15.08, 4.28), (14.6, 3.92), (14.1, 3.75)], [(15.12, 4.26), (14.95, 3.7), (14.72, 3.3)]):      # a flipper
            p.tube([(a, y - 0.75, b) for a, b in q], 0.075 if q[0][0] > 15.5 else 0.045, "bone", 6)
        for x, h in ((12.4, up(12.4)), (14.6, up(14.6)), (16.9, 6.25), (18.0, 5.85)):
            p.wire([(x, y, h), (x + 0.15, y, 6.9)], 0.8)
    with S.part("skeleton, shadow", line=0) as p:                          # its shadow on the wall, thrown by the lamps in front of it
        m, w = "stone_drip", 8.0
        move = lambda a, b: (13.2 + (a - 14.6) * 1.12 - 0.5, 4.3 + (b - 5.4) * 1.12 - 0.55)
        p.mark([move(a, b + 0.12) for a, b in spine] + [move(a, b - 0.12) for a, b in spine[::-1]], w, m, 0.012)
        p.mark([move(a, b) for a, b in skull], w, m, 0.013)
        jaw = smooth([(16.42, 5.06), (16.72, 4.52), (17.3, 4.22), (17.95, 4.26), (18.5, 4.56), (18.92, 4.98)], 3)
        p.mark([move(a, b + 0.09) for a, b in jaw] + [move(a, b - 0.09) for a, b in jaw[::-1]], w, m, 0.014)
        for i in range(8):
            x = 13.75 + 0.30 * i
            l = 1.62 - 0.075 * abs(i - 5) ** 1.5
            stroke(p, [move(x, up(x)), move(x - 0.06, up(x) - 0.5 * l), move(x - 0.30, up(x) - l)], 0.10, w, m)


def tank_ends():
    """The two ends of the tank. The glass stands further to the front the higher one gets."""
    def fill(p, x, s, q, mat):
        for t in tessellate_polygon([[Vector((a, b, 0)) for a, b in q]]):
            a, b, c = (q[i] for i in t)
            up = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) > 0
            p.poly([(x, *v) for v in ((a, b, c) if up == (s > 0) else (c, b, a))], mat)
    low = BED - 0.4
    with S.part("ends of the tank", sun=0, cast=0, line=0) as p:
        for x, s in ((LEFT + 0.01, 1), (RIGHT - 0.01, -1)):
            h1, h2, h3 = (at(wave(LEFT, RIGHT, z, high, k=w), x) for z, high, w in ((1.6, 0.9, 0.4), (8.4, 1.1, 1.9), (14.2, 0.5, 3.0)))
            fill(p, x, s, [(PANE, low), (FAR, low), (FAR, h1), (PANE, h1)], "aquarium_deep")
            fill(p, x, s, [(PANE, h1), (FAR, h1), (FAR, h2), (2.98, h2), (3.2, 8.0), (BACK, 6.0), (BACK, 5.0), (PANE, 5.0)], "aquarium_far")
            fill(p, x, s, [(2.98, h2), (FAR, h2), (FAR, h3), (-0.1, h3), (-0.1, 13.0), (-0.1, 12.1), (1.2, 11.6), (2.25, 10.6), (2.7, 9.8)], "aquarium_mid")
            fill(p, x, s, [(-0.1, h3), (FAR, h3), (FAR, WATER)] + ([(1.9, WATER), (1.9, 15.3), (-0.1, 15.3)] if s > 0 else [(3.6, WATER), (3.6, 15.42), (1.8, 15.42), (1.8, 14.95), (-0.1, 14.95)]), "aquarium_top")
        for x, s, y, z, v, w in ((LEFT, 1, 8.4, 12.2, 20.4, 7.7), (RIGHT, -1, 8.8, 12.6, 20.5, 9.0)):       # the same rocks as in weeds(), where they lean on the end
            fill(p, x + 0.03 * s, s, [(v, low), (v, w), (v - 1.4, w - 0.4), (v - 2.6, w - 2.6), (v - 5.2, w - 3.7), (v - 6.4, w - 6.0), (v - 9.6, w - 7.4), (y + 0.02, w - 8.9), (y + 0.02, low)], "aquarium_deep")
            fill(p, x + 0.04 * s, s, [(y, low), (y, z), (y - 0.7, z - 0.8), (y - 0.9, z - 3.2), (y - 1.8, z - 4.3), (y - 2.0, z - 7.2), (y - 3.0, z - 9.0), (y - 3.3, z - 11.8), (y - 3.6, low)], "aquarium_weed")


def foot_things():
    """Seen against the light: a rail to lean on, and a bench for those who want to stay."""
    z = -2.0
    with S.part("rail before the glass", sun=0) as p:
        p.railing(28.3, 40.9, 4.0, z, "frame", 1.05, 3.1, 0.05)
    with S.part("bench before the glass", sun=0) as p:
        a, b = 30.2, 34.6
        p.box(a, b, 2.4, 3.2, z + 0.50, z + 0.64, "frame")
        for x in (a + 0.4, b - 0.55):
            p.box(x, x + 0.15, 2.5, 3.1, z, z + 0.5, "frame")
        p.poly([(a - 0.2, 2.1, z + 0.008), (b + 0.2, 2.1, z + 0.008), (b + 0.2, 3.3, z + 0.008), (a - 0.2, 3.3, z + 0.008)], "hall_shade")


def submarine():
    """The only yellow thing in the house: a small research boat on two cradles. One can stand on its deck."""
    x0, y, z, r = 41.9, 2.25, 0.82, 1.16
    f = -1.0
    with S.part("submarine") as p:
        spun(p, y, z, [(x0, 0.16), (x0 + 0.25, 0.42), (x0 + 0.9, 0.80), (x0 + 1.7, 1.06), (x0 + 2.4, r), (x0 + 5.0, r), (x0 + 5.6, 1.08)], "hall_cab", 26)
        spun(p, y, z, [(x0 + 5.6, 1.14), (x0 + 5.84, 1.14)], "frame", 26)
        spun(p, y, z, [(x0 + 5.84, 1.02), (x0 + 6.3, 0.92), (x0 + 6.66, 0.66), (x0 + 6.86, 0.34), (x0 + 6.92, 0.08)], "pane", 26)
        for u in (x0 + 1.7, x0 + 3.7):
            spun(p, y, z, [(u, r + 0.02 if u > x0 + 2 else 1.08), (u + 0.12, r + 0.02 if u > x0 + 2 else 1.10)], "hall_gold", 26)
        for q in (y - 0.86, y + 0.86):                                     # its two floats
            spun(p, q, z - 1.02, [(x0 + 0.9, 0.12), (x0 + 1.1, 0.27), (x0 + 5.6, 0.27), (x0 + 5.9, 0.12)], "unit_dark", 14)
        for s in (-1, 1):                                                  # fins and screw at its stern
            p.extrude([(x0 + 0.05, z + s * 0.2), (x0 + 0.95, z + s * 0.5), (x0 + 0.5, z + s * 1.28), (x0 - 0.05, z + s * 1.32)], "xz", y - 0.06, y + 0.06, "hall_cab")
        p.cyl((x0 - 0.35, y, z), (x0, y, z), 0.07, "frame", 8); p.box(x0 - 0.36, x0 - 0.28, y - 0.10, y + 0.10, z - 0.62, z + 0.62, "hall_gold")
        for u in (x0 + 2.55, x0 + 4.55):                                   # round windows
            p.cyl((u, y - r - 0.06, z + 0.10), (u, y - r + 0.3, z + 0.10), 0.40, "frame", 24); p.mark(circle(u, z + 0.10, 0.31, 22), y - r - 0.06, "warm"); p.mark(cut(circle(u, z + 0.10, 0.31, 22), u - 1, u + 1, z - 1, z - 0.02), y - r - 0.06, "warm_dark", 0.012)
        p.mark([(x0 + 2.95, z + 0.44), (x0 + 4.15, z + 0.44), (x0 + 4.15, z + 0.30), (x0 + 2.95, z + 0.30)], y - r, "cloth", 0.06)
        for u in (x0 + 1.5, x0 + 4.6):                                     # cradles
            p.extrude([(u - 0.42, f), (u + 0.42, f), (u + 0.24, z - 1.0), (u - 0.24, z - 1.0)], "xz", 1.0, 3.5, "unit_dark")
            p.box(u - 0.7, u + 0.7, 0.9, 3.6, f, f + 0.14, "frame", skip="b")
        for u in (x0 + 6.05, x0 + 6.35):
            p.wire([(u, y - 0.95, z + 0.15), (u + 0.06, y - 0.88, z + 0.42)], 0.7)
        p.cyl((x0 + 5.5, y - 0.95, z - 0.72), (x0 + 6.05, y - 0.95, z - 0.72), 0.16, "frame", 12, cap="lamp")                                # a headlamp
    with S.part("deck of the submarine", floor=2) as p:
        p.box(43, 48, -0.74, 2.9, 2 - RIM, 2, "deck_lip", top="deck", bottom="deck_low"); p.box(43.02, 47.98, -0.68, -0.56, 1.66, 2 - RIM, "hall_cab")
        for u in (43.3, 45.4, 47.6):
            p.extrude([(-0.6, 1.88), (y - 0.7, 1.88), (y - 0.7, 1.45)], "yz", u - 0.06, u + 0.06, "hall_cab")
    with S.part("tower of the submarine") as p:
        p.extrude([(44.6, 2.0), (46.5, 2.0), (46.2, 2.95), (44.8, 2.95)], "xz", 1.7, 2.8, "hall_cab"); p.box(44.72, 46.3, 1.62, 2.88, 2.95, 3.05, "frame"); p.cyl((45.0, 2.3, 3.05), (45.0, 2.3, 4.0), 0.05, "rail", 8); p.box(45.0, 45.26, 2.25, 2.35, 3.9, 4.0, "rail")
        p.mark(circle(45.5, 2.48, 0.22, 18), 1.7, "frame"); p.mark(circle(45.5, 2.48, 0.15, 16), 1.7, "warm", 0.012)
    with S.part("submarine, shadow on the floor", sun=0, floor=1, line=0) as p:
        sheet(p, [(42.6, 0.7), (48.6, 0.7), (48.9, 3.4), (42.2, 3.4)], f, "hall_shade")


def end_wall():
    """The pale wall between the tank and the cove, with one round window on every floor."""
    with S.part("end of the tank, right", line=0) as p:
        z1 = 15.0
        p.extrude([rect(RIGHT, 52, -1.2, z1), circle(50.5, 2.3, 0.95, 28)], "xz", PANE, PANE + 0.5, "hall_wall")
    with S.part("side of the tank house") as p:
        p.wire([(RIGHT, PANE - 0.01, -1.0), (RIGHT, PANE - 0.01, 5.0)], 1.0)
        p.poly([(52, PANE, -2), (52, FAR + 0.4, -2), (52, FAR + 0.4, 20), (52, PANE, 20)], "hall_wall")
        p.box(RIGHT, 52, PANE - 0.07, PANE, -1, -0.05, "hall_teal", skip="k"); p.box(RIGHT, 52.05, PANE - 0.13, PANE, -0.05, 0.07, "hall_post", skip="k")
        p.drip(51.5, 5.9, PANE, 1.3, "wall_drip")
    with S.part("round window", sun=0) as p:
        q, i = circle(50.5, 2.3, 1.22, 36), circle(50.5, 2.3, 0.92, 36)
        p.extrude([q, i], "xz", PANE - 0.14, PANE + 0.02, "ring", side="ring_side")
        p.bolts([(50.5 + 1.07 * math.cos(math.tau * k / 12), 2.3 + 1.07 * math.sin(math.tau * k / 12)) for k in range(12)], PANE - 0.14, 0.04, 0.5)
        p.mark(circle(50.5, 2.3, 0.95, 30), PANE + 0.52, "aquarium_far"); p.mark(cut(circle(50.5, 2.3, 0.95, 30), 49, 52, 1.2, 1.9), PANE + 0.52, "aquarium_deep", 0.012)
        small_fish(p, 50.3, 2.55, 0.62, PANE + 0.50, "aquarium_gold", 0.15); small_fish(p, 50.9, 2.05, 0.45, PANE + 0.50, "aquarium_gold", 0.1)


def penguin(p, x, y, z, k, s):
    q = lambda pts: [(x + s * a * k, z + b * k) for a, b in pts]
    p.mark(smooth(q([(-0.26, 0.0), (0.24, 0.0), (0.31, 0.42), (0.22, 0.80), (0.20, 0.98), (0.10, 1.13), (-0.06, 1.12), (-0.15, 0.98), (-0.20, 0.80), (-0.33, 0.40)]), 3, True), y, "navy")
    p.mark(smooth(q([(0.02, 0.04), (0.22, 0.05), (0.28, 0.42), (0.19, 0.76), (0.08, 0.78), (0.0, 0.42)]), 3, True), y, "cloth", 0.012)
    p.mark(q([(0.17, 1.03), (0.40, 0.97), (0.17, 0.93)]), y, "hall_gold", 0.012); p.mark(circle(x + s * 0.10 * k, z + 1.02 * k, 0.03 * k, 8), y, "cloth", 0.02)
    p.mark(smooth(q([(-0.12, 0.74), (-0.24, 0.52), (-0.36, 0.26), (-0.20, 0.36), (-0.04, 0.58)]), 3, True), y, "navy", 0.03)
    p.mark(q([(-0.1, 0.0), (0.34, 0.0), (0.30, 0.07), (-0.05, 0.07)]), y, "hall_gold", 0.03)


def side_of_the_tank_house():
    with S.part("pipes of the tank house") as p:
        for y, r in ((6.3, 0.16), (7.0, 0.11), (15.5, 0.3)):
            p.tube([(52.0 + r, y, -0.9), (52.0 + r, y, 14.6)], r, "pipe", 10)
            for z in (2.4, 6.2, 10.0):
                p.cyl((52.0 + r, y, z), (52.0 + r, y, z + 0.18), r * 1.4, "flange", 10)
        p.box(52.0, 52.3, PANE - 0.1, FAR, 15.0, 15.5, "hall_post")


def heap(x, y):
    """How high the sand lies in the empty tank, over its floor. It has slid into the two corners, and out where the pane is broken."""
    h = 0.0
    for a, b, high, wide in ((70.3, 4.3, 2.75, 3.15), (64.9, 4.1, 1.85, 2.15)):
        h = max(h, high * max(0.0, 1 - math.hypot(x - a, y - b) / wide) ** 1.15)
    return h


def shrunk(q, d):
    """The same outline, moved inwards by d. Sharp corners do not run away."""
    out, s = [], 1 if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, q[1:] + q[:1])) > 0 else -1
    for a, b, c in zip(q[-1:] + q[:-1], q, q[1:] + q[:1]):
        (u, v), (k, l) = ((b[0] - a[0], b[1] - a[1]), (c[0] - b[0], c[1] - b[1])); m, n = math.hypot(u, v), math.hypot(k, l)
        e, f = (-v / m - l / n) * s, (u / m + k / n) * s
        w = d / max(0.35, math.hypot(e, f) / 2) / max(1e-6, math.hypot(e, f))
        out.append((b[0] + e * w, b[1] + f * w))
    return out


def fish_plate(p, x0, x1, z0, z1, y):
    """What lived in here: a cream enamel plate with a fish, and three lines nobody reads."""
    p.box(x0, x1, y - 0.07, y, z0, z1, "hall_cream"); y -= 0.07
    x, z, k = x0 + 0.80, (z0 + z1) / 2, (z1 - z0) / 0.88
    q = lambda *pts: [(x + a * k, z + b * k) for a, b in pts]
    p.mark(smooth(q((-0.62, -0.02), (-0.42, 0.17), (-0.08, 0.27), (0.24, 0.19), (0.46, 0.03), (0.24, -0.15), (-0.08, -0.22), (-0.42, -0.15)), 4, True), y, "vend_b")
    p.mark(q((0.36, 0.02), (0.72, 0.27), (0.62, 0.02), (0.72, -0.23)), y, "vend_b"); p.mark(q((-0.16, 0.22), (0.12, 0.38), (0.16, 0.18)), y, "vend_b"); p.mark(q((-0.12, -0.17), (0.10, -0.34), (0.12, -0.14)), y, "vend_b")
    p.mark(circle(*q((-0.40, 0.05))[0], 0.045 * k, 12), y, "hall_cream", 0.012)
    for a, b in ((-0.18, 0.09), (0.0, 0.09), (0.17, 0.07), (-0.09, -0.03), (0.09, -0.03), (0.26, -0.02)):
        p.mark(circle(*q((a, b))[0], 0.030 * k, 8), y, "hall_cream", 0.012)
    for i, w in enumerate((0.80, 0.56, 0.68)):
        u, v = x1 - 0.98, z1 - 0.21 - 0.20 * i
        p.mark(rect(u, u + w, v - 0.045, v + 0.045), y, "vend_b" if i == 0 else "stone_drip")
    p.bolts([(a, b) for a in (x0 + 0.08, x1 - 0.08) for b in (z0 + 0.08, z1 - 0.08)], y, 0.028, 0.5)


def cylinder():
    """The narrow tank: empty, broken, and rained into. The front of it is gone, like the wall of a doll's house."""
    x, y, r = 67.5, 2.0, 3.45
    around = lambda a, q=r: (x + q * math.cos(math.radians(a)), y + q * math.sin(math.radians(a)))
    with S.part("sand of the empty tank", floor=1) as p:
        p.ground([(64, 5), (70, 5)], F, 3.4, deep=1.1, top="aquarium_sand", side="ring_side", lip="lab_lip")
    with S.part("plinth of the empty tank") as p:
        p.box(64.0, 70, F + 0.2, 4.6, -14, 3.92, "under", skip="t")
        for u in (64.6, 69.4):
            p.wire([(u, F + 0.19, 3.9), (u, F + 0.19, -14)], 0.3)
        for z in (2.9, -1.6):
            p.wire([(64.0, F + 0.19, z), (70, F + 0.19, z)], 0.3)
    with S.part("plate of the empty tank") as p:
        fish_plate(p, 65.72, 68.42, 3.99, 4.81, F)
    with S.part("drain of the empty tank") as p:
        u, z = 67.0, 0.7
        p.extrude([circle(u, z, 1.02, 32), circle(u, z, 0.80, 32)], "xz", F - 0.02, F + 0.4, "pipe"); p.mark(circle(u, z, 0.82, 32), F + 0.19, "ink", 0.01)
        p.bolts([(u + 0.91 * math.cos(math.tau * k / 10), z + 0.91 * math.sin(math.tau * k / 10)) for k in range(10)], F - 0.02, 0.05, 0.5)
        for i in range(-2, 3):
            h = math.sqrt(0.80 ** 2 - (0.3 * i) ** 2)
            p.box(u + 0.3 * i - 0.04, u + 0.3 * i + 0.04, F + 0.02, F + 0.1, z - h, z + h, "pipe", skip="tb")
        p.drip(u - 0.2, z - 1.0, F + 0.2, 2.6, "under_drip"); p.drip(u + 0.15, z - 1.0, F + 0.2, 1.7, "under_drip")
    with S.part("heaps in the empty tank") as p:
        p.poly([(a, b, 5.012) for a, b in [around(a, 3.3) for a in range(0, 181, 12)]], "aquarium_sand")
        for lo, hi, n in ((64.24, 67.05, 11), (67.15, 69.98, 11)):         # from the glass down to where one walks, as steep as dry sand lies
            m, rows = 7, []
            for i in range(n + 1):
                u = lo + (hi - lo) * i / n
                b = y + math.sqrt(max(0.0, 3.30 ** 2 - (u - x) ** 2))
                a = next((q for q in (1.1 + 0.02 * k for k in range(230)) if q >= b or heap(u, q) > 0.004), b)
                if b - a > 0.05:
                    rows.append(p.pts([(u, a + (b - a) * j / m, 5.014 + (heap(u, a + (b - a) * j / m) if j else 0.0)) for j in range(m + 1)]))
            for A, B in zip(rows, rows[1:]):
                for j in range(m):
                    p.face((A[j], B[j], B[j + 1]), "aquarium_sand", True); p.face((A[j], B[j + 1], A[j + 1]), "aquarium_sand", True)
        for (u, v), a0, a1, d in (((70.3, 4.3), 186, 262, 1.05), ((70.3, 4.3), 182, 258, 1.75), ((70.3, 4.3), 196, 250, 2.35), ((64.9, 4.1), 280, 352, 0.75), ((64.9, 4.1), 290, 350, 1.30)):      # how it has slid
            q = [(u + d * math.cos(math.radians(a0 + (a1 - a0) * i / 12)), v + d * math.sin(math.radians(a0 + (a1 - a0) * i / 12)) * (1 + 0.05 * math.sin(i * 1.9))) for i in range(13)]
            p.wire([(a, b, 5.03 + heap(a, b)) for a, b in q if a < 69.95], 0.4)
    with S.part("dry corals") as p:
        for u, v, h, mat, k in ((65.5, 2.7, 1.5, "aquarium_coral", 1.0), (69.0, 2.5, 1.9, "bone", 1.0), (69.65, 2.9, 1.2, "aquarium_coral", 0.6), (66.15, 3.4, 1.2, "bone", 0.5)):
            coral(p, u, v, 4.98 + heap(u, v), h, mat, k)
        for u, v, w in ((66.6, 2.4, 0.42), (68.1, 2.8, 0.3)):               # and brain corals
            b = 5.0 + 0.7 * heap(u, v)
            p.lathe(u, v, [(w, b), (w * 1.02, b + w * 0.4), (w * 0.72, b + w * 0.8), (w * 0.2, b + w * 0.95)], "lab_side", 14)
        for u, v, a in ((63.2, 0.5, 0.3), (63.9, 1.5, 1.4), (65.0, 0.4, 2.2), (62.7, 1.9, 2.9), (67.3, 3.9, 0.8), (67.75, 3.3, 2.0)):                    # broken glass
            p.poly([(u + 0.26 * math.cos(a + g), v + 0.18 * math.sin(a + g), 5.02) for g in (0, 1.9, 3.7)], "lab_win_light")
    with S.part("rings of the empty tank") as p:
        for z in (8.7, 15.35):
            q, i = [around(a) for a in range(-8, 189, 7)], [around(a, r - 0.28) for a in range(-8, 189, 7)]
            p.extrude(q + i[::-1], "xy", z, z + 0.42, "ring", side="ring_side")
        for a in (22, 48, 74, 106, 132, 158):
            u, v = around(a, r - 0.12)
            p.tube([(u, v, 5.0), (u, v, 15.4)], 0.055, "ring_side", 6)
        for z in (12.0,):
            p.tube([(*around(a, r - 0.12), z) for a in range(0, 181, 10)], 0.05, "ring_side", 6)
    with S.part("broken pane of the empty tank") as p:                     # what is left of it stands in its frame
        (u1, v), (u0, _) = around(74, r - 0.12), around(106, r - 0.12)
        hole = [(66.70, 5.85), (67.10, 6.50), (66.72, 7.02), (66.72, 7.66), (67.02, 8.02), (66.86, 8.58), (67.30, 7.52), (67.50, 8.62), (67.84, 8.16), (68.02, 8.60), (68.30, 8.26), (67.86, 7.34), (68.30, 6.92), (68.28, 6.44),
                (67.98, 6.02), (68.14, 5.20), (67.74, 5.74), (67.46, 5.10), (67.16, 5.46), (66.94, 5.08)]
        p.extrude([rect(u0, u1, 5.0, 8.72), hole], "xz", v - 0.06, v - 0.01, "lab_win", front="lab_win_light")
        p.extrude([rect(u0, u1, 5.0, 8.72), shrunk(hole, 0.065)], "xz", v - 0.008, v + 0.05, "lab_lip")      # where it has broken, the glass is pale
        for q in ([(66.60, 6.62), (66.82, 6.48), (67.06, 6.50)], [(66.82, 6.48), (66.86, 6.12)], [(68.40, 7.62), (68.14, 7.44), (67.90, 7.36)], [(67.28, 8.70), (67.20, 8.24), (67.29, 7.62)]):
            p.wire([(a, v - 0.068, b) for a, b in q], 0.5)
    with S.part("panes of the empty tank", sun=0, line=0) as p:            # the others are whole, and a little blind
        for a, b in ((22, 48), (48, 74), (74, 106), (106, 132), (132, 158), (158, 178)):
            for z0, z1 in ((5.0, 8.72), (9.1, 12.0), (12.0, 15.36)):
                if (a, z0) != (74, 5.0):
                    (u, v), (c, d) = around(b, r - 0.12), around(a, r - 0.12)
                    p.poly([(u, v, z0), (c, d, z0), (c, d, z1), (u, v, z1)], "aquarium_glow")
    with S.part("cover of the empty tank", cast=0) as p:                   # behind the grating one walks on, the bars go on as far as the ring. From the sand one sees them against the sky. Under the open hatch there are none
        for i in range(14):
            u = 64.77 + 0.42 * i
            v = y + math.sqrt(max(0.0, 3.2 ** 2 - (u - x) ** 2))
            if v > 2.5 and not HOLE[0] - 0.05 < u < HOLE[1] + 0.05:
                p.box(u - 0.05, u + 0.05, 2.12, v, 15.60, 15.74, "deck", skip="fk", bottom="aquarium_top")
    with S.part("floodlights in the empty tank", sun=0) as p:              # they were meant for the coral, and nobody has put them out
        for u, v in ((65.85, 1.75), (69.30, 1.05)):
            p.box(u - 0.30, u + 0.30, v, v + 0.36, 5.0, 5.20, "frame", top="aquarium_spot", front="hall_dark"); p.box(u - 0.36, u + 0.36, v - 0.05, v + 0.41, 5.0, 5.06, "frame")
    with S.part("floodlights in the empty tank, light in the air", sun=0, line=0) as p:
        for q, v, u, r_ in (((65.55, 66.15, 68.30, 64.45), 1.95, 65.85, 1.35), ((69.00, 69.60, 70.00, 66.70), 1.25, 69.30, 1.15)):
            p.mark([(q[0], 5.2), (q[1], 5.2), (q[2], 15.6), (q[3], 15.6)], v, "aquarium_ray")
            p.mark([(min(u + r_ * math.cos(math.pi * i / 20), 69.98), 5.02 + r_ * math.sin(math.pi * i / 20)) for i in range(21)], v - 0.03, "aquarium_ray")
    with S.part("floodlights in the empty tank, light on the sand", sun=0, floor=1, line=0) as p:
        lit_floor(p, 65.9, 1.3, 5.012, 1.7, 1.2, mat="aquarium_ray"); lit_floor(p, 68.6, 1.1, 5.016, 1.38, 1.1, mat="aquarium_ray")
    with S.part("light that fills the empty tank", sun=0, line=0, when=2) as p:       # on the way back she comes down into it
        p.mark(rect(64.35, 69.98, 5.02, 15.6), 4.9, "aquarium_glow")
    with S.part("light on the sand, where she lands", sun=0, floor=1, line=0, when=2) as p:
        lit_floor(p, 67.4, 0.2, 5.020, 2.3, 1.5, mat="aquarium_ray")
    with S.part("sun through the hatch, on the sand", sun=0, floor=1, line=0) as p:   # as wide as the hole, and stripes where there are still bars
        for u, w in ((64.70, 0.22), (65.18, 0.22), (65.66, 2.90), (68.80, 0.22), (69.28, 0.22)):
            p.poly([(u, -1.25, 5.024), (u + w, -1.25, 5.024), (min(u + w + 0.24, 69.98), 1.10, 5.024), (min(u + 0.24, 69.98), 1.10, 5.024)], "hall_sun")
    with S.part("broken rim of the empty tank") as p:                      # the foot of the thick glass, behind the way: one runs past its end
        for q, y0, y1, w in (([(64.0, 5), (65.0, 5), (65.0, 5.34), (64.86, 5.28), (64.66, 5.74), (64.50, 5.46), (64.30, 5.58), (64.12, 6.02), (64.0, 5.86)], 0.75, 1.25, [(64.60, 5.05), (64.71, 5.05), (64.69, 5.52), (64.63, 5.60)]),
                             ([(64.0, 5), (65.0, 5), (65.0, 5.85), (64.80, 6.40), (64.62, 5.95), (64.40, 6.15), (64.22, 6.85), (64.0, 6.60)], 1.55, 2.0, [(64.72, 5.3), (64.86, 5.3), (64.84, 6.12), (64.77, 6.16)])):
            p.extrude(q, "xz", y0, y1, "lab_win"); p.mark(w, y0, "lab_win_light", 0.01)
    with S.part("glass of the empty tank", sun=0, line=0) as p:
        for a, b, z0, z1 in ((60, 72, 9.4, 15.2), (112, 118, 9.4, 15.2), (120, 126, 6.9, 8.6)):
            (u, v), (c, d) = around(a), around(b)
            p.poly([(c - 0.6, d, z0), (u - 0.6, v, z0), (u + 0.6, v, z1), (c + 0.6, d, z1)], "hall_sun"); p.poly([(c - 0.6, d, z0), (u - 0.6, v, z0), (u + 0.6, v, z1), (c + 0.6, d, z1)], "hall_ray")
    with S.part("what is left of the glass") as p:                         # as thick as her arm is long. It has broken off above the way out
        end = [(64.0, 8.98), (64.13, 9.22), (64.29, 8.62), (64.44, 9.16), (64.58, 8.90), (64.72, 9.30), (64.88, 8.70), (65.0, 9.06)]
        p.extrude([(64.0, 15.62)] + end + [(65.0, 15.62)], "xz", F, 1.2, "lab_win")
        p.mark(end + [(a, b + 0.16) for a, b in end[::-1]], F, "lab_win_light")
        p.mark([(64.15, 10.4), (64.42, 10.4), (64.85, 13.6), (64.58, 13.6)], F, "lab_win_light"); p.mark([(64.5, 10.4), (64.58, 10.4), (64.95, 13.2), (64.88, 13.2)], F, "lab_win_light")
        p.wire([(64.44, F - 0.008, 9.32), (64.60, F - 0.008, 9.72), (64.52, F - 0.008, 10.08)], 0.6); p.wire([(64.60, F - 0.008, 9.72), (64.86, F - 0.008, 10.0)], 0.5)


def coral(p, x, y, z, h, mat, k=1.0):
    """A dry one: a few flat fingers."""
    for a, b, l, w in ((0.0, 0.0, 1.0, 0.15), (-0.12, 0.30, -0.62, 0.11), (0.10, 0.42, 0.55, 0.11), (-0.05, 0.60, -0.36, 0.08), (0.08, 0.68, 0.30, 0.08)):
        if a == 0.0:
            q = [(x, z - 0.05), (x + 0.05 * h, z + 0.55 * h), (x, z + h)]
        else:
            q = [(x + a * 0.2, z + b * h * 0.8), (x + l * h * 0.55, z + (b + 0.10) * h), (x + l * h * 0.62, z + (b + 0.38) * h)]
        q = smooth(q, 3)
        way = [(a1 + w * k * 0.8, b1) for a1, b1 in q] + [(q[-1][0], q[-1][1] + w * k)] + [(a1 - w * k * 0.8, b1) for a1, b1 in q[::-1]]
        p.extrude(way, "xz", y - 0.07 - 0.05 * b, y + 0.07 - 0.05 * b, mat)


def arched(x0, x1, z0, z1, n=10):
    """A tall window with a round top."""
    r = (x1 - x0) / 2
    return [(x0, z0), (x1, z0)] + [((x0 + x1) / 2 + r * math.cos(math.pi * i / n), z1 - r + r * math.sin(math.pi * i / n)) for i in range(n + 1)]


def upper_hall():
    """Over the open water: a house of glass and steel, and where it has broken off, the rain."""
    x0, x1 = LEFT, 52.0
    with S.part("back of the upper hall") as p:
        p.box(x0, x1, FAR, FAR + 0.5, WATER, 18.3, "hall_wall"); p.box(x0, x1, FAR - 0.25, FAR + 0.5, 18.3, 18.55, "hall_post")
        p.box(x0, x1, FAR - 0.06, FAR, WATER + 0.05, WATER + 0.55, "hall_teal", skip="k")
    with S.part("glass wall of the upper hall", sun=0, line=0.8) as p:
        n = 8
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i / n
            w = 0.24 if i % 2 == 0 else 0.10
            p.box(x - w, x + w, FAR + 0.05, FAR + 0.4, 18.5, 25.0, "hall_dark")
        for z in (20.7, 23.0):
            p.box(x0, x1, FAR + 0.1, FAR + 0.3, z - 0.07, z + 0.07, "hall_dark")
    with S.part("glass roof", sun=0) as p:
        prof = lambda y: 23.6 + 2.5 * max(0.0, math.sin(math.pi * (y - F) / (FAR - F))) ** 0.8 + 0.055 * (y - F)
        ys = [F + (FAR - F) * i / 9 for i in range(10)]
        for i, x in enumerate((15, 22.6, 30.2, 37.8, 45.4, 51.8)):
            y1 = 7.2 if x < 20 else FAR
            q = [(y, prof(y)) for y in ys if y <= y1 + 0.1]
            p.extrude([(a, b - 0.42) for a, b in q] + [(a, b) for a, b in q[::-1]], "yz", x - 0.16, x + 0.16, "roof")
        ends = (52.0, 50.7, 52.4, 51.2, 52.1, 51.6)
        for y, e in zip((F, 2.6, 6.8, 11.2, 15.6, 20.0), ends):            # beams along it. Some have come off
            p.box(11 if y < 7 else x0, e, y, y + 0.22, prof(y) - 0.24, prof(y), "roof")
        for x in (18.8, 26.4, 34.0, 41.6, 48.6):
            y1 = 6.9 if x < 20 else FAR
            q = [(y, prof(y)) for y in ys if y <= y1 + 0.1]
            for a, b in zip(q, q[1:]):
                p.wire([(x, a[0], a[1] - 0.1), (x, b[0], b[1] - 0.1)], 0.9)
    with S.part("panes of the glass roof", sun=0, line=0) as p:
        for x, w, y0, y1 in ((16.2, 1.6, 0, 6), (24.4, 1.0, 0, 9), (31.6, 2.0, 2, 14), (39.4, 1.2, 0, 8), (43.2, 1.0, 4, 12), (47.0, 1.5, 0, 6)):
            p.poly([(x, y0, prof(y0) - 0.05), (x + 1.4, y1, prof(y1) - 0.05), (x + 1.4 + w, y1, prof(y1) - 0.05), (x + w, y0, prof(y0) - 0.05)], "hall_sun")
    with S.part("where the glass roof has broken off", sun=0) as p:
        for y, z, a in ((0.4, prof(0.4), 0.9), (4.6, prof(4.6), 1.5), (9.0, prof(9.0), 0.6)):
            p.tube([(51.9, y, z), (52.5, y + 0.1, z - 0.3 - a), (52.3, y + 0.1, z - 0.8 - a)], 0.06, "roof", 6)
        for q in ([(51.0, 23.4), (52.3, 23.4), (51.5, 22.3)], [(49.6, 23.4), (50.6, 23.4), (50.35, 22.75)]):
            p.extrude(q, "xz", F + 0.05, F + 0.11, "lab_win_light")
        p.tube([(51.7, 3.0, prof(3.0) - 0.2), (51.9, 3.0, 21.9), (53.2, 3.0, 21.3)], 0.05, "roof", 6); p.tube([(51.9, 3.0, 21.9), (51.7, 3.0, 20.9), (53.0, 3.0, 20.4), (53.2, 3.0, 21.3)], 0.05, "roof", 6)
    with S.part("surface of the water", sun=0, line=0) as p:
        q = [(x0, 1.9), (43.0, 1.9), (43.0, 3.4), (RIGHT, 3.4), (RIGHT, FAR), (x0, FAR)]
        p.poly([(a, b, WATER) for a, b in q], "aquarium_mid"); p.poly([(a, b, WATER - 0.02) for a, b in q[::-1]], "aquarium_top")
        for i in range(46):                                                # light on it, in strokes that get longer the farther they are
            y = 4.0 + 17.6 * (i / 46) ** 1.2
            x, w = R.uniform(x0 + 1, RIGHT - 1), R.uniform(0.7, 2.6) * (0.8 + y / 16)
            a, b = max(x0 + 0.1, x - w), min(RIGHT - 0.1, x + w)
            h = R.uniform(0.06, 0.15) * (1 + y / 9)
            p.poly([(a, y, WATER + 0.01), (a + 0.3 * (b - a), y - h, WATER + 0.01), (b, y - 0.1 * h, WATER + 0.01), (a + 0.6 * (b - a), y + h, WATER + 0.01)], "aquarium_top" if i % 4 else "aquarium_spot")
        for i in range(16):                                                # and seen from below
            x, y, w = R.uniform(x0 + 2, RIGHT - 2), R.uniform(3, 20), R.uniform(1.0, 3.2)
            p.poly([(x - w, y, WATER - 0.03), (x - 0.2 * w, y + 0.35, WATER - 0.03), (x + w, y + 0.1, WATER - 0.03), (x + 0.3 * w, y - 0.35, WATER - 0.03)], "aquarium_spot" if i % 3 or y > 7 else "aquarium_mid")
    with S.part("light of the water on the wall", sun=0, line=0) as p:
        for i in range(9):
            x = x0 + 1.4 + 3.3 * i
            q = smooth([(x, WATER + 0.7), (x + 1.2, WATER + 1.25), (x + 2.6, WATER + 0.95), (x + 3.1, WATER + 1.5)], 3)
            stroke(p, q, 0.16, FAR, "aquarium_glow"); stroke(p, [(a, b + 0.35) for a, b in q], 0.10, FAR, "aquarium_glow")
    k, x, y, z, go = 1.0, 30.5, 8.0, WATER + 0.02, (6.5, 0.0, 34)
    fin = smooth([(x + a, z + b) for a, b in ((-0.9, 0.0), (-0.55, 0.85), (-0.35, 1.75), (-0.62, 2.0), (0.10, 1.9), (0.75, 1.0), (1.35, 0.0))], 4)
    with S.part("a fin in the open water", ride=go, line=0) as p:
        p.mark(fin, y, "aquarium_fish"); p.mark([(x - 1.7, z), (x - 0.9, z + 0.10), (x + 1.5, z + 0.12), (x + 2.2, z)], y - 0.1, "aquarium_spot")
    with S.part("a fin in the open water, its line", ride=go, line=0.9) as p:      # no line at its foot: from the tunnel it would show through the surface
        p.wire([(a, y - 0.02, b) for a, b in fin if b > z + 0.12], 0.9); p.mark([(x, z + 0.6), (x + 0.004, z + 0.6), (x, z + 0.604)], y, "aquarium_fish")


def roof_lamps():
    y = 2.6
    with S.part("lamps under the glass roof", sun=0) as p:
        for x in (22.6, 28.6, 34.6):
            p.box(x - 0.03, x + 0.03, y - 0.03, y + 0.03, 21.9, 25.2, "frame", skip="tb"); p.box(x - 0.22, x + 0.22, y - 0.12, y + 0.12, 25.1, 25.25, "frame")
            p.lathe(x, y, [(0.62, 21.28), (0.62, 21.34), (0.46, 21.62), (0.16, 21.86), (0.10, 22.0)], "hall_teal", 22); p.cyl((x, y, 21.262), (x, y, 21.30), 0.50, "lamp", 20, cap="lamp")
    with S.part("lamps under the glass roof, light on the floor", sun=0, floor=1, line=0) as p:
        for x in (22.6, 28.6, 34.6):
            lit_floor(p, x, 0.45, 0, 2.0, 1.25, TOP)
    with S.part("lamps under the glass roof, light in the air", sun=0, line=0) as p:
        for x in (22.6, 28.6, 34.6):
            shine(p, x, y, 21.26, at(TOP, x) + 0.05, 1.0, 4.0)


def pump_deck():
    z = 16.0
    with S.part("pump deck") as p:
        p.box(43.0, RIGHT, 1.8, 3.4, z - 0.6, z, "edge", top="hall_floor", skip="f")
        p.box(LEFT, 43.0, 1.8, 1.98, z - 0.6, z + 0.52, "hall_post", front="hall_teal"); p.box(43.0, RIGHT, 3.4, 3.56, z - 0.6, z + 0.52, "hall_post", front="hall_teal"); p.box(42.9, 43.06, 1.8, 3.56, z - 0.6, z + 0.52, "hall_post")
    with S.part("shark cage") as p:
        a, b, y0, y1, h = 43.05, 47.95, 0.55, 2.55, z + 2 - RIM
        for y in (y0, y1):
            for q in (z + 0.02, z + 0.98, h - 0.12):
                p.box(a, b, y - 0.05, y + 0.05, q, q + 0.10, "rail")
            n = 14 if y == y0 else 7
            for i in range(n + 1):
                u = a + 0.05 + (b - a - 0.1) * i / n
                w = 0.075 if i in (0, n) else 0.035
                p.box(u - w, u + w, y - 0.035, y + 0.035, z, h, "rail", skip="tb")
        for u in (a + 0.02, b - 0.10):
            for q in (z + 0.02, z + 0.98, h - 0.12):
                p.box(u, u + 0.08, y0, y1, q, q + 0.10, "rail")
        p.poly([(a, y0, z + 0.008), (b, y0, z + 0.008), (b, y1, z + 0.008), (a, y1, z + 0.008)], "hall_shade")
        p.cyl((44.4, 1.6, z + 0.02), (44.4, 1.6, z + 0.62), 0.26, "aquarium_coral", 16); p.cyl((45.2, 1.9, z + 0.02), (45.2, 1.9, z + 0.5), 0.24, "unit", 16)
    with S.part("lid of the shark cage", floor=2) as p:
        p.box(43, 48, -0.74, 2.7, z + 2 - RIM, z + 2, "deck_lip", top="deck", bottom="deck_low")
        for u in (43.4, 45.5, 47.6):
            p.box(u - 0.06, u + 0.06, -0.62, 2.6, z + 1.72, z + 2 - RIM, "rail", skip="t")
    with S.part("filter") as p:                                            # what keeps the water clear still runs
        x, y = 50.6, 5.4
        for u in (49.6, 51.2):
            p.lathe(u, y, [(0.72, z), (0.74, z + 0.2), (0.68, z + 0.25), (0.68, z + 1.9), (0.42, z + 2.3), (0.16, z + 2.42)], "hall_teal", 22, sides=["frame", "hall_teal", "hall_teal", "hall_teal", "hall_teal"]); p.cyl((u, y, z + 2.4), (u, y, z + 2.75), 0.10, "pipe", 8)
            p.lathe(u, y, [(0.70, z + 1.2), (0.70, z + 1.34)], "hall_gold", 22, caps=False)
        p.tube(bend([(49.6, y, z + 2.7), (51.2, y, z + 2.7), (51.2, y, z + 2.4)], 0.2), 0.10, "pipe", 8)
        p.cyl((50.4, y - 0.12, z + 2.98), (50.4, y + 0.05, z + 2.98), 0.2, "hall_gold", 18); p.box(50.36, 50.44, y - 0.04, y + 0.04, z + 2.7, z + 2.8, "pipe")
    with S.part("crane") as p:
        x, y = 48.4, 2.75
        p.cyl((x, y, z), (x, y, z + 0.35), 0.40, "unit_dark", 18); p.cyl((x, y, z + 0.3), (x, y, z + 5.0), 0.15, "unit_dark", 12); p.box(x - 0.2, x + 0.2, y - 0.2, y + 0.2, z + 4.7, z + 5.2, "frame")
        p.box(38.6, x + 1.4, y - 0.10, y + 0.10, z + 5.2, z + 5.42, "unit_dark"); p.tube([(x, y, z + 6.2), (39.4, y, z + 5.45)], 0.035, "frame", 6); p.tube([(x, y, z + 5.2), (x, y, z + 6.25)], 0.09, "unit_dark", 8); p.tube([(x, y, z + 6.2), (x + 1.3, y, z + 5.45)], 0.035, "frame", 6)
        p.box(x + 0.9, x + 1.5, y - 0.24, y + 0.24, z + 4.8, z + 5.2, "frame")
        p.box(39.6, 40.2, y - 0.14, y + 0.14, z + 5.05, z + 5.2, "frame")
    with S.part("net of the crane", line=0.8) as p:
        x, y, t = 39.9, 2.75, z + 3.7
        p.wire([(x, y, z + 5.1), (x, y, t + 0.7)], 1.0)
        for s in (-1, 1):
            p.wire([(x, y, t + 0.7), (x + s * 0.75, y, t)], 0.7)
        p.tube([(x + 0.78 * math.cos(math.tau * i / 16), y + 0.4 * math.sin(math.tau * i / 16), t) for i in range(17)], 0.045, "rail", 6)
        f = lambda u, v: (x + 0.76 * u * math.sqrt(max(0.0, 1 - (0.86 * v) ** 2)), y - 0.3, t - 1.5 * v)
        for i in range(-3, 4):
            p.wire([f(i / 3, k / 6) for k in range(7)], 0.4)
        for k in range(1, 6):
            p.wire([f(i / 3, k / 6) for i in range(-3, 4)], 0.4)
        p.mark(circle(x + 0.1, t - 0.95, 0.32, 16), y - 0.2, "hall_gold")


def ring_(p, x, z, r, w, y, a, b):
    """A lifebelt: eight pieces, every second one pale."""
    for i in range(8):
        q = circle(x, z, r, 4, 45 * i + 10, 45 * i + 55); k = circle(x, z, r - w, 4, 45 * i + 10, 45 * i + 55)
        p.extrude(q + k[::-1], "xz", y - 0.05, y + 0.06, b if i % 2 else a)


def footbridge():
    line = piece(TOP, 52, 65)
    with S.part("footbridge", floor=1) as p:
        p.ground(line, F, 2.2, deep=0.40, top="deck", ramp="deck", side="deck_low", smooth=True)
        x = 52.35
        while x < 65:                                                      # an open grating: the rain goes through it
            p.wire([(x, F + 0.14, at(TOP, x) + 0.005), (x, 2.15, at(TOP, x) + 0.005)], 0.4)
            x += 0.42
    water_line("water along the footbridge", piece(TOP, 52.1, 64.9), drop=0.255, deep=0.115, high=0.028, crest=0.04)
    with S.part("under the footbridge") as p:                              # an arch of steel
        low = [(52, 13.5)] + [(52 + 13 * i / 12, 13.5 + 2.55 * math.sin(math.pi * i / 12)) for i in range(1, 12)] + [(65, 13.5)]
        for y in (F + 0.45, 1.7):
            p.extrude([(a, b - 0.14) for a, b in low] + [(a, b + 0.14) for a, b in low[::-1]], "xz", y, y + 0.22, "deck")
            for i in range(1, 12):
                a, b = low[i]
                if at(TOP, a) - 0.45 - b > 0.3:
                    p.box(a - 0.06, a + 0.06, y + 0.04, y + 0.18, b, at(TOP, a) - 0.4, "deck")
        for i in range(2, 12, 2):
            a, b = low[i]
            p.box(a - 0.07, a + 0.07, F + 0.67, 1.7, b - 0.1, b + 0.08, "deck_low")
        p.box(51.6, 52.3, F + 0.3, 2.1, 12.9, 15.0, "hall_dark")
    with S.part("rail of the footbridge") as p:
        p.rail(piece(TOP, 52, 65), 52.1, 64.4, 2.08, "rail", 1.12, 1.6, 0.05)
    for when in (1, 2):                                                    # on the way back it is almost out: there the light has to come from the grating
        with S.part(f"lamp of the footbridge {when}", when=when) as p:
            lamp_post(p, 59.0, 2.35, at(TOP, 59.0), 4.6, 1, glass="lamp" if when == 1 else "warm_dark")
    with S.part("lamp of the footbridge, light", sun=0, floor=1, line=0, when=1) as p:
        lit_floor(p, 60.0, 0.4, 0, 2.4, 1.7, line=line)
    with S.part("lamp of the footbridge, light in the air", sun=0, line=0, when=1) as p:
        shine(p, 60.4, 2.35, 17 + 4.5, 16.7, 0.7, 4.2)
    grating()


def grating():
    """What is left of the lid of the empty tank: one cell of grating at the bridge and one at the terrace. Between them its hatch stands open, down to
    the sand. On the way up she hops over it, on the way back she runs on and falls. What shines up through it are the two floodlights below."""
    z, (a, b), back, low = 16.0, HOLE, 2.0, 0.46
    for x0, x1, way in ((65.0, a, 1), (b, 70.0, -1)):
        side = "bridge" if way > 0 else "terrace"
        e0, e1, u0, u1 = (x1 - 0.13, x1, x0, x1 - 0.13) if way > 0 else (x0, x0 + 0.13, x0 + 0.13, x1)      # the beam along the hole, and the bars beside it
        with S.part("grating at the " + side, floor=2) as p:                                    # 2: all of it is drawn behind her, because she falls past it
            p.box(u0, u1, F + 0.24, back + 0.12, z - low, z - 0.06, "deck_low", skip="f")        # closed below, so that nobody takes it for a hole as well
            for i in range(4):
                u = u0 + 0.11 + 0.215 * i
                p.box(u - 0.05, u + 0.05, F + 0.24, back + 0.12, z - 0.06, z, "deck", skip="bf")
            p.box(e0, e1, F + 0.24, back + 0.12, z - low, z - 0.13, "frame", skip="ft"); p.box(e0, e1, F + 0.24, back + 0.12, z - 0.13, z + 0.012, "hall_cab", skip="fb")
            p.box(x0, x1, F, F + 0.24, z - RIM, z, "deck_lip"); p.box(x0, x1, F + 0.02, F + 0.24, z - low, z - RIM, "frame", skip="t")
        with S.part("stripes at the " + side, floor=2) as p:                                    # the same at both edges of the hole
            for i in range(4):
                u = x0 + 0.03 + 0.24 * i
                p.mark([(u, z - low + 0.02), (u + 0.125, z - low + 0.02), (u + 0.215, z - RIM - 0.015), (u + 0.09, z - RIM - 0.015)], F + 0.02, "hall_cab")
        with S.part("lamp at the hatch, " + side, sun=0) as p:
            u = (e0 + e1) / 2
            p.box(u - 0.06, u + 0.06, 1.64, 1.76, z, z + 1.0, "hall_cab"); p.cyl((u, 1.70, z + 1.0), (u, 1.70, z + 1.06), 0.19, "frame", 14); p.lathe(u, 1.70, [(0.11, z + 1.06), (0.165, z + 1.18), (0.14, z + 1.33), (0.06, z + 1.40)], "lamp", 12)
        with S.part("lamp at the hatch, light, " + side, sun=0, line=0) as p:
            p.mark(circle(u, z + 1.22, 0.62, 28), 1.80, "hall_cone"); p.mark(circle(u, z + 1.22, 0.36, 24), 1.79, "hall_cone")
    lean, high = (lambda h: back + 0.05 + 0.16 * h), 2.25

    def bar(p, u, v, h, k, mat, deep=0.10, off=0.0):
        p.extrude([(lean(h) + off, z + h), (lean(h) + off + deep, z + h), (lean(k) + off + deep, z + k), (lean(k) + off, z + k)], "yz", u, v, mat)
    with S.part("open hatch of the empty tank") as p:                     # it leans back a little, two chains hold it
        bar(p, a + 0.10, b - 0.10, 0.10, high - 0.10, "deck_low", 0.03, 0.09)
        for u in (a, b - 0.15):
            bar(p, u, u + 0.15, 0.0, high, "hall_cab", 0.14)
        bar(p, a + 0.15, b - 0.15, high - 0.15, high, "hall_cab", 0.14); bar(p, a + 0.15, b - 0.15, 0.0, 0.10, "frame", 0.14)      # the one at the hinge is dark: nothing bright lies behind the hole at the height of the floor
        for i in range(1, 10):
            u = a + 0.15 + 2.7 * i / 10
            bar(p, u - 0.04, u + 0.04, 0.15, high - 0.15, "deck", 0.05, 0.02)
    with S.part("light on the open hatch", sun=0, line=0) as p:            # its bars catch what comes from below
        on = lambda u, h, d: (u, lean(h) + d, z + h)
        p.poly([on(a + 0.15, 0.15, 0.085), on(b - 0.15, 0.15, 0.085), on(b - 0.55, 1.62, 0.085), on(a + 0.95, 1.62, 0.085)], "aquarium_far"); p.poly([on(a + 0.45, 0.15, 0.080), on(b - 0.45, 0.15, 0.080), on(b - 0.85, 1.02, 0.080), on(a + 1.05, 1.02, 0.080)], "aquarium_mid")
    with S.part("chains of the hatch") as p:
        for u, v in ((a + 0.06, a - 0.065), (b - 0.06, b + 0.065)):
            p.wire([(u, lean(high - 0.1), z + high - 0.1), ((u + v) / 2, 1.95, z + 1.52), (v, 1.70, z + 1.04)], 1.0)
    with S.part("light through the hatch", sun=0, line=0) as p:            # the beams of the two floodlights: they cross in the opening, come up in front of the leaf and go on into the sky
        for y, q in ((1.95, [(a, 15.6), (68.30, 15.6), (70.9, 27.6), (66.3, 27.6)]), (1.25, [(66.70, 15.6), (b, 15.6), (68.7, 27.6), (64.1, 27.6)])):
            p.mark(q, y, "aquarium_ray")
    for y, u, v in ((0.85, 65.15, a - 0.1), (0.85, b + 0.1, 69.85), (back + 0.06, a, b)):      # what the rain leaves on the rest of the lid falls down into the tank
        h = z - low - 0.02 if y < 1 else z - 0.05
        S.says["edges"].append([[u, y, h], [v, y, h]])


def bench_(p, a, b, y, z):
    p.box(a, b, y, y + 0.62, z + 0.46, z + 0.58, "hall_teal"); p.box(a, b, y + 0.56, y + 0.66, z + 0.72, z + 1.12, "hall_teal")
    for x in (a + 0.25, b - 0.37):
        p.box(x, x + 0.12, y + 0.06, y + 0.62, z, z + 0.46, "frame"); p.box(x, x + 0.12, y + 0.62, y + 0.70, z + 0.4, z + 1.1, "frame")
    p.poly([(a - 0.1, y - 0.1, z + 0.007), (b + 0.1, y - 0.1, z + 0.007), (b + 0.1, y + 0.7, z + 0.007), (a - 0.1, y + 0.7, z + 0.007)], "hall_shade")


def lamp_post(p, x, y, z, h, s=1, mat="deck", glass="lamp"):
    p.box(x - 0.18, x + 0.18, y - 0.18, y + 0.18, z, z + 0.45, "stone"); p.tube(bend([(x, y, z + 0.4), (x, y, z + h - 0.35), (x + s * 1.4, y, z + h)], 0.5), 0.07, mat, 8)
    a, b = sorted((x + s * 0.95, x + s * 1.9))
    p.box(a, b, y - 0.18, y + 0.18, z + h - 0.05, z + h + 0.09, mat); p.box(a + 0.08, b - 0.08, y - 0.14, y + 0.14, z + h - 0.13, z + h - 0.05, glass)


def terrace():
    z = 16.0
    with S.part("terrace", floor=2) as p:
        p.slab([(70, F), (96, F), (96, 8.4), (70, 8.4)], z, 1.0, top="lab_floor", side="lab_edge", lip="lab_lip", rim="hall_post")
        red_line(p, [(70.1, z), (80, z)])
        for x in (73, 76, 79, 82, 85, 88):
            p.wire([(x, F + 0.1, z + 0.004), (x, 8.3, z + 0.004)], 0.35)
        for y in (1.4, 4.4):
            p.wire([(70.1, y, z + 0.004), (96, y, z + 0.004)], 0.35)
    with S.part("house under the terrace") as p:
        p.box(70, 96, F + 0.25, 8.3, 5.0, 15.02, "under", skip="tb"); p.box(70, 96, F + 0.25, 8.3, -14, 5.0, "under", skip="tbl")
        for u in (72.6, 78.0, 83.4):
            p.box(u, u + 0.9, F + 0.12, F + 0.25, -14, 15.02, "under", skip="tk")
        p.box(70, 96, F + 0.08, F + 0.25, 9.6, 9.85, "under", skip="k")
        for u, h in ((71.4, 1.2), (75.2, 1.9), (76.4, 0.8), (80.2, 1.4)):
            p.drip(u, 15.0, F + 0.25, h, "under_drip")
        p.tube(bend([(71.8, F + 0.1, 15.0), (71.8, F + 0.1, 11.4), (74.8, F + 0.1, 11.4), (74.8, F + 0.1, -14)], 0.4), 0.13, "pipe", 10)
    with S.part("windows of the staff") as p:
        for u, q, lit in ((75.6, 11.2, "warm"), (75.6, 5.6, "pane_dim"), (71.0, 6.2, "warm")):
            parts.window(p, u, q, 1.5, 1.7, F + 0.25, lit, "frame", (2, 1), "coping")
    with S.part("rail of the terrace") as p:                               # steel waves
        y = 8.1
        for q in (0.10, 1.12):
            p.box(70.2, 96, y - 0.04, y + 0.04, z + q, z + q + 0.07, "rail")
        x = 70.3
        while x < 95:
            p.wire([(x + 0.8 * i / 8, y - 0.05, z + 0.62 + 0.34 * math.sin(math.tau * i / 8)) for i in range(9)], 1.6)
            x += 0.8
        for i in range(13):
            p.box(70.2 + 2 * i, 70.3 + 2 * i, y - 0.05, y + 0.05, z, z + 1.15, "rail")
        p.tube([(70.25, 3.0, z + 1.12), (70.25, y, z + 1.12)], 0.045, "rail", 6); p.tube([(70.25, 3.0, z + 0.6), (70.25, y, z + 0.6)], 0.03, "rail", 6); p.box(70.2, 70.3, 2.95, 3.05, z, z + 1.12, "rail")
    with S.part("bench on the terrace") as p:
        bench_(p, 74.0, 76.4, 6.4, z)
    with S.part("telescopes") as p:
        for x in (71.9, 77.4):
            p.cyl((x, 6.9, z), (x, 6.9, z + 1.0), 0.09, "unit_dark", 8); p.cyl((x, 6.9, z), (x, 6.9, z + 0.08), 0.3, "unit_dark", 14)
            p.cyl((x - 0.16, 6.6, z + 1.12), (x + 0.10, 7.2, z + 1.26), 0.17, "hall_teal", 14); p.cyl((x - 0.18, 6.52, z + 1.11), (x - 0.16, 6.6, z + 1.12), 0.21, "frame", 14)
    with S.part("lamps of the terrace") as p:
        for x, s in ((79.4, -1), (86.0, -1), (92.6, -1)):
            lamp_post(p, x, 4.9, z, 5.4, s)
    with S.part("lamps of the terrace, light", sun=0, floor=1, line=0) as p:
        for x in (78.0, 84.6):
            lit_floor(p, x, 3.4, z, 2.8, 2.0)
    with S.part("lamps of the terrace, light in the air", sun=0, line=0) as p:
        for x in (78.0, 84.6):
            shine(p, x, 4.9, z + 5.26, z, 0.8, 4.8)


def board_of_signs(name, x0, x1, z0, z1, y, up=(), down=(), only=None, mat="vend_glow", hang=None, ink="vend_b"):
    """A sign that says one thing to somebody on the way up and another to somebody on the way down.
    up, down: lists of (text, x, height of its foot, how high) and of arrows, which are lists of points."""
    how = dict(when=only) if only else {}
    with S.part(name, **how) as p:
        p.box(x0, x1, y, y + 0.14, z0, z1, mat); p.box(x0 - 0.05, x1 + 0.05, y - 0.03, y + 0.17, z1, z1 + 0.07, "frame")
        c, d, e, f, w = x0 + 0.08, x1 - 0.08, z0 + 0.08, z1 - 0.08, 0.045
        for q in (rect(c, d, e, e + w), rect(c, d, f - w, f), rect(c, c + w, e + w, f - w), rect(d - w, d, e + w, f - w)):
            p.mark(q, y, ink, 0.012)
        if hang:
            for x in (x0 + 0.25, x1 - 0.31):
                p.box(x, x + 0.06, y + 0.04, y + 0.10, z1 + 0.07, hang, "frame")
    for when, what in ((1, up), (2, down)):
        if not what:
            continue
        with S.part(f"{name}, text {when}", when=when, reads=1) as p:     # texts are turned round again in the turned room, arrows are not
            for w in what:
                if isinstance(w[0], str):
                    letters(p, w[0], [w[1]], w[2], w[3], y, ink, 0.17)
        with S.part(f"{name}, arrow {when}", when=when) as p:
            for w in what:
                if isinstance(w[0], (int, float)):
                    runner(p, w[0], w[1], w[2], y, ink, w[3])
                elif not isinstance(w[0], str):
                    turn_back(p, list(w), y, 0.15 if len(w) == 2 else 0.12, ink)


def signs():
    # the hall: on the wall under the whale's head
    board_of_signs("sign in the hall", 17.5, 20.3, 3.22, 4.32, 7.9, (("2F", 18.26, 3.49, 0.56), ((18.86, 3.47), (19.62, 3.47), (19.62, 3.79))), (("EXIT", 19.36, 3.52, 0.50), ((18.56, 3.77), (18.14, 3.77))))
    # the foot of the tank
    board_of_signs("sign at the foot of the tank", 37.7, 40.5, 3.75, 4.6, 2.4, (("2F", 38.5, 3.92, 0.5), ((39.1, 4.17), (39.86, 4.17))), (("EXIT", 39.64, 3.92, 0.5), ((38.86, 4.17), (38.34, 4.17))), hang=5.3)
    # the end of the tank, over the round window: up the rocks
    board_of_signs("sign at the cove", 49.35, 51.75, 3.85, 4.85, PANE - 0.16, (("2F", 50.0, 4.06, 0.58), ((50.52, 4.04), (51.08, 4.41))), (("EXIT", 51.0, 4.12, 0.46), ((50.32, 4.35), (49.98, 4.35))))
    # the end of the tunnel
    board_of_signs("sign at the end of the tunnel", 53.9, 56.85, 7.42, 8.32, 2.86, (("2F", 56.0, 7.60, 0.54), ((55.4, 7.87), (54.7, 7.87))), (("EXIT", 54.92, 7.63, 0.48), ((56.30, 8.14), (56.30, 8.05), (56.30, 7.97))))
    # the wall over the mouth of the tunnel
    board_of_signs("sign at the lift", 15.7, 18.3, 13.35, 14.35, 1.3, (("3F", 17.5, 13.56, 0.58), ((16.95, 13.60), (16.2, 13.60), (16.2, 13.84))), (("1F", 16.4, 13.56, 0.58), ((17.0, 13.85), (17.66, 13.85))), hang=14.95)
    board_of_signs("sign on the landing", 16.0, 18.6, 20.5, 21.5, 1.3, (((16.6, 21.0), (17.85, 21.0)),), (("1F", 17.8, 20.71, 0.58), ((17.25, 21.26), (16.5, 21.26), (16.5, 21.03))), hang=23.7)
    # coming down: head first into the empty tank
    with S.part("sign at the empty tank", when=2) as p:                    # lit, and right at the edge of the grating
        x, y, z, r = 70.85, 2.3, 18.85, 1.32
        p.box(x - 0.08, x + 0.08, y + 0.16, y + 0.30, 16, z, "deck"); p.box(x - 0.24, x + 0.24, y + 0.04, y + 0.42, 16, 16.14, "deck")
        p.cyl((x, y + 0.03, z), (x, y + 0.16, z), r + 0.07, "frame", 40); p.cyl((x, y, z), (x, y + 0.04, z), r, "vend_glow", 40, cap="vend_glow"); ring(p, x, z, r - 0.14, 0.10, y, "vend_b", 40)
        turn_back(p, [(x - 0.60, z + 0.62), (x - 0.60, z - 0.28)], y, 0.20, "vend_b")
        diver(p, x + 0.22, z, y, "vend_b", 1.25)
    # the way out, for those who come down
    board_of_signs("sign over the doors", 8.92, 11.32, 5.44, 6.42, F - 0.16, (), ((11.08, 5.57, 0.72, -1), ((10.16, 5.92), (9.56, 5.92))), only=2)
    # beyond the open hatch, for those who go up: over there it goes on
    with S.part("post beyond the hatch", when=1) as p:
        x, y, z = 71.0, 2.3, 16
        p.box(x - 0.07, x + 0.07, y + 0.16, y + 0.28, z, z + 3.35, "deck"); p.box(x - 0.24, x + 0.24, y + 0.02, y + 0.42, z, z + 0.14, "deck")
    board_of_signs("sign beyond the hatch", 69.8, 72.2, 18.20, 19.18, 2.3, ((70.04, 18.33, 0.72, 1), ((70.96, 18.68), (71.56, 18.68))), (), only=1)


def diver(p, x, z, y, mat, k=1.0):
    """Somebody who dives in, head first. k: how large."""
    q = lambda *pts: [(x + a * k, z + b * k) for a, b in pts]
    p.mark(circle(x + 0.02 * k, z - 0.46 * k, 0.13 * k, 16), y, mat)
    p.mark(q((-0.12, -0.28), (0.14, -0.28), (0.22, 0.12), (0.02, 0.12)), y, mat)
    for pts, w in ((((0.12, 0.08), (0.20, 0.40), (0.38, 0.62)), 0.13), (((0.08, 0.08), (0.36, 0.26), (0.30, 0.55)), 0.11), (((-0.04, -0.26), (-0.16, -0.48), (-0.08, -0.70)), 0.09), (((0.10, -0.26), (0.20, -0.48), (0.10, -0.70)), 0.09)):
        stroke(p, q(*pts), w * k, y, mat)


def neighbours():
    """Houses in the mist, so that the cove and the street are not alone."""
    with S.part("neighbour behind the cove", fog=0.42, cast=0, line=0.7) as p:
        p.box(55.5, 63.6, 24, 30, -24, 6.6, "hall_wall"); p.box(55.2, 63.9, 23.7, 30.3, 6.6, 7.1, "hall_teal"); p.box(57.0, 59.4, 26, 28, 7.1, 9.0, "hall_wall"); p.box(56.8, 59.6, 25.8, 28.2, 9.0, 9.2, "hall_teal")
        for i in range(5):
            for j in range(4):
                parts.window(p, 56.2 + 1.45 * i, 4.4 - 2.3 * j, 0.8, 1.3, 24, "window" if (i * 3 + j) % 4 == 0 else "pane_dim", "frame", (1, 1), "coping")
        p.tube([(61.6, 25, 7.1), (61.6, 25, 9.4)], 0.06, "frame", 6)
    with S.part("neighbour behind the bay", fog=0.58, cast=0, line=0.6) as p:
        p.box(66.5, 74.5, 34, 40, -24, 12.4, "navy"); p.box(66.2, 74.8, 33.7, 40.3, 12.4, 12.9, "navy_edge"); p.lathe(70.4, 37, [(1.7, 14.0), (1.75, 14.2), (1.75, 16.0), (0.2, 17.0)], "hall_teal", 16)
        for u in (69.2, 71.6):
            p.box(u - 0.1, u + 0.1, 36, 36.2, 12.9, 14.0, "frame")
        for i in range(5):
            for j in range(5):
                if (i * 5 + j * 3) % 7 != 1:
                    p.box(67.2 + 1.5 * i, 67.9 + 1.5 * i, 33.94, 34, 10.2 - 2.4 * j, 11.4 - 2.4 * j, "window" if (i + 2 * j) % 3 == 0 else "pane_dim", skip="klrtb")


def cove_lamps():
    with S.part("lamps of the cove") as p:
        lamp_post(p, 60.3, 4.25, 2.0, 5.2, -1)
        p.box(55.2, 56.6, 0.4, 0.7, 5.80, 5.88, "frame", bottom="lamp")
    with S.part("lamps of the cove, light", sun=0, floor=1, line=0) as p:
        lit_floor(p, 58.4, 1.6, 2.0, 2.3, 1.9); sheet(p, [(52.2, 3.6), (54.8, 3.6), (54.9, -0.9), (53.6, -1.2), (52.4, 0.2)], piece(GROUND, 52, 55), "hall_pool")
    with S.part("lamps of the cove, light in the air", sun=0, line=0) as p:
        shine(p, 58.85, 4.25, 7.05, 2.0, 0.8, 4.4); shine(p, 55.9, 2.2, 5.8, 2.0, 1.2, 3.0)
    turning_point()


def turning_point():
    """Where the way up turns round: the lamp of the cove has a second arm over the edge of the rock, and under it hangs a lit plate.
    On the way back the same plate shows the way out."""
    x, y, z = 60.3, 4.25, 9.0
    with S.part("lamp on the rock") as p:
        p.tube([(x, y, 6.4), (x, y, z + 0.16)], 0.07, "deck", 8); p.box(x - 0.12, 63.45, y - 0.06, y + 0.06, z + 0.10, z + 0.20, "deck")
        p.box(60.72, 63.40, y - 0.32, y + 0.32, z - 0.02, z + 0.12, "hall_teal"); p.box(60.86, 63.26, y - 0.22, y + 0.22, z - 0.12, z - 0.02, "lamp")
    with S.part("lamp on the rock, light", sun=0, floor=1, line=0) as p:
        lit_floor(p, 62.4, 1.2, 5.0, 1.36, 1.7)
    with S.part("lamp on the rock, light in the air", sun=0, line=0) as p:
        shine(p, 62.4, y + 0.1, z - 0.12, 5.0, 2.2, 2.72)
    board_of_signs("sign on the rock", 60.68, 63.44, 7.30, 8.30, 4.0, (("2F", 62.68, 7.50, 0.60), ((62.0, 7.80), (61.34, 7.80))), (("EXIT", 62.56, 7.55, 0.50), ((61.74, 7.80), (61.36, 7.80))), hang=z - 0.02)


# ================================================================== everything
far_water(); tank_ends(); weeds(); life(); tank_front(); foot_things()
street(); facade(); diving_bell(); neon_sign(); house_front()
ground_floor(); entrance_hall(); submarine(); end_wall()
middle_floor(); tunnel(); walls(); lift()
cove(); top_floor(); signs()

if __name__ == "__main__":
    S.save()
