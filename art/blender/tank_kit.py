"""The tank house: an old block of flats. The water tank on its roof has fallen through every floor, down to the ground, and one looks into
the cut-open flats left and right of the hole. Here is what all its storeys share: the floors with their torn edges, the walls of the rooms
that end at the hole, the wall of the staircase behind it, pipes, cables, lamps, and the tank itself.

tank_top.py, tank_a.py to tank_d.py and tank_foot.py are the storeys. One reaches from z = -1, the underside of its own floor, to z = 5, the
underside of the next one. The game stacks them in any order, and every other one turned round. So whatever runs through all of them stands
the same way seen from both sides of the middle, x = 11, and has no ink where two storeys meet.
"""
import math
import random

from mathutils import Vector
from mathutils.geometry import tessellate_polygon
from parts import smooth
from place_kit import area2, bend, circle, rect

F = -1.5                                                                 # the front edge of every floor
BACK = 5.0                                                               # the back wall of the rooms
WELL = 6.6                                                               # the wall of the staircase, behind the hole
LOW, HIGH = -1.0, 5.0                                                    # a storey reaches from here to here
SUN = 0.80 / 0.92                                                        # how far light goes sideways while it falls by one cell
RIM = "lab_lip"

# The torn edge of the left floor, x and depth. Where somebody can stand it is straight; behind that it leans away from the hole, so that seen from
# the middle nothing reaches further out than the front edge.
BITE = [(8.0, F), (8.0, 0.40), (7.62, 0.95), (7.52, 2.20), (7.10, 2.75), (6.98, 4.10), (6.62, 4.60), (6.56, BACK)]
# The left back wall: how far each course of its bricks reaches, from the floor up, and where the paper on it ends (x and height)
BRICKS = [7.35, 7.60, 7.35, 7.60, 7.85, 7.60, 7.60, 7.85, 8.10, 7.85, 7.60, 7.85, 7.85, 7.60, 7.35, 7.60, 7.35, 7.35, 7.10, 7.30]
COURSE = HIGH / len(BRICKS)
PAPER = smooth([(6.90, 0.0), (7.06, 0.55), (6.86, 1.10), (7.22, 1.75), (7.10, 2.35), (7.40, 2.85), (7.12, 3.40), (6.92, 4.05), (6.62, 4.50), (6.66, HIGH)], 3)


def tear(name):
    """Gives a storey a torn edge of its own. Its lowest and its highest bricks stay where they are, there the next storeys go on."""
    r = random.Random(name)
    middle, wide, far = r.uniform(6, 13), r.uniform(5.0, 8.0), r.uniform(0.40, 0.75)
    for k in range(1, len(BRICKS) - 1):
        BRICKS[k] = 7.35 + 0.25 * min(3, max(-1, round((far * math.exp(-((k - middle) / wide) ** 2) + r.choice((-0.10, 0.12)) + 0.10 * (k % 2)) / 0.25)))
    low = lambda z: min(x for k, x in enumerate(BRICKS) if abs((k + 0.5) * COURSE - z) < 0.45)
    line = [(max(6.55, low(z) - r.uniform(0.22, 0.55)), z) for z in (0.6, 1.15, 1.8, 2.4, 2.95, 3.5, 4.05, 4.5)]
    PAPER[:] = smooth([(6.90, 0.0)] + line + [(6.66, HIGH)], 3)
    return r


def side(way, pts):
    """Points of the left half (way 1), or the same ones on the right half (way -1)."""
    return list(pts) if way > 0 else [(22 - q[0], *q[1:]) for q in pts]


def at(line, k):
    """The x of a torn edge at the depth or height k."""
    for a, b in zip(line, line[1:]):
        if a[1] - 1e-6 <= k <= b[1] + 1e-6 and b[1] - a[1] > 1e-6:
            return a[0] + (b[0] - a[0]) * (k - a[1]) / (b[1] - a[1])
    return line[0][0] if k < line[0][1] else line[-1][0]


# ================================================================== light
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


def slanted(x, w, z0, z1, x0=-99, x1=99, foot=0.0):
    """Daylight that falls from the upper right to the lower left between two heights. x: where its left edge crosses the height foot. w: how wide it is."""
    return cut([(x + SUN * (z0 - foot), z0), (x + w + SUN * (z0 - foot), z0), (x + w + SUN * (z1 - foot), z1), (x + SUN * (z1 - foot), z1)], x0, x1, z0, z1)


def patches(S, name, shapes, y, mat="tank_day", lift=0.03):
    """Light or shade on a wall. shapes(way) gives them as they are seen, way -1 in the storeys that are turned round: there too it falls the same way."""
    for w, way in ((1, 1), (2, -1)):
        with S.part(f"{name}, {w}", sun=0, line=0, cast=0, when=w) as p:
            for q in shapes(way):
                if len(q) > 2:
                    p.mark(side(way, q), y, mat, lift)


def glow_wall(p, x, y, z0, top, w, x0=-99, x1=99, mat="tank_glow"):
    """What a lamp throws on the wall behind it: an arch."""
    q = [(x + w * i / 14, top - (top - z0) * abs(i / 14) ** 2.2) for i in range(14, -15, -1)]
    q = [(min(max(a, x0), x1), b) for a, b in q]
    p.mark([q[-1]] + q[:-1], y, mat, 0.022)


def glow_floor(p, x, y, z=0.0, a=2.4, b=1.6, mat="tank_glow", n=30):
    p.poly([(x + a * math.cos(math.tau * i / n), y + b * math.sin(math.tau * i / n), z + 0.012) for i in range(n)], mat)


def glow_air(p, x, y, z, foot, w=0.8, wide=4.6, mat="hall_cone"):
    p.mark([(x - wide / 2, foot), (x + wide / 2, foot), (x + w / 2, z), (x - w / 2, z)], y, mat)


def pendant(p, x, y, z, r=0.5, mat="hall_teal", top=HIGH, lit=True):
    """A lamp on a cord. z: the edge of its shade."""
    p.lathe(x, y, [(r, z), (r * 0.92, z + 0.07), (r * 0.34, z + 0.36), (r * 0.24, z + 0.50), (0.05, z + 0.55)], mat, 18)
    p.lathe(x, y, [(r * 0.8, z - 0.035), (r * 0.8, z + 0.03)], "lamp" if lit else "hall_cream", 18)
    p.box(x - 0.022, x + 0.022, y - 0.022, y + 0.022, z + 0.5, top, "cable", skip="kt")


def shadow(p, x0, x1, y0, y1, z=0.0, mat="hall_shade"):
    """The dark under a thing that stands on a floor."""
    a, b, c, d = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    f = lambda t: math.copysign(abs(t) ** 0.6, t)
    p.poly([(a + c * f(math.cos(math.tau * (i + 0.5) / 20)), b + d * f(math.sin(math.tau * (i + 0.5) / 20)), z + 0.010) for i in range(20)], mat)


def level(p, pts, z, mat):
    """A level patch of any outline, seen from above."""
    pts = list(pts)
    if area2(pts) < 0:
        pts.reverse()
    i = p.pts([(x, y, z) for x, y in pts])
    for t in tessellate_polygon([[Vector((q[0], q[1], 0)) for q in pts]]):
        a, b, c = (pts[k] for k in t)
        up = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) > 0
        p.face([i[k] for k in (t if up else t[::-1])], mat)


# ================================================================== what stands in every storey
def under(p, outline, z0, z1, sides, foot):
    """Upright sides and an underside. It has no top: under a floor that would show through."""
    L, m = list(outline), list(sides)
    if area2(L) < 0:
        L.reverse()
        m = m[-2::-1] + m[-1:]
    A, B = p.pts([(*q, z0) for q in L]), p.pts([(*q, z1) for q in L])
    for i in range(len(L)):
        j = (i + 1) % len(L)
        p.face((A[i], A[j], B[j], B[i]), m[i])
    p.face(A[::-1], foot)


def joints(p, way, kind, z=0.004):
    """The joints of a floor: boards, tiles, or mats with their dark borders."""
    end = lambda x: max([y for y in (F + 0.13 + 0.05 * i for i in range(128)) if y <= BACK and at(BITE, y) >= x + 0.02], default=F)
    if kind == "mats":
        for x in (2.0, 4.0, 6.0):
            for a, b in ((F + 0.13, end(x + 0.05)),):
                p.poly(turned_up(side(way, [(x - 0.07, a, z), (x + 0.07, a, z), (x + 0.07, b, z), (x - 0.07, b, z)])), "hall_dark")
        for x0, x1, y in ((2.0, 4.0, 1.2), (4.0, 6.0, 2.6)):
            p.wire(side(way, [(x0 + 0.07, y, z), (x1 - 0.07, y, z)]), 0.5)
        return
    step = {"boards": 0.62, "tiles": 0.80}[kind]
    x = 2.0
    while x < 7.9:
        p.wire(side(way, [(x, F + 0.13, z), (x, end(x), z)]), 0.4)
        x += step
    if kind == "tiles":
        for y in (-0.55, 0.45, 1.6, 2.9, 4.2):
            p.wire(side(way, [(-0.4, y, z), (at(BITE, y) - 0.05, y, z)]), 0.4)


def turned_up(ps):
    """The corners of a level face, in the order in which it is seen from above."""
    return ps if area2([q[:2] for q in ps]) > 0 else ps[::-1]


def floor(S, way, top, kind="boards", front="navy", core="stone_flake", rim=RIM):
    """The floor of one flat: what one walks on, the concrete under it, and the torn end with its bars. way: 1 left of the hole, -1 right of it."""
    with S.part("floor, " + ("left" if way > 0 else "right"), floor=1, sun=0) as p:
        p.slab(side(way, [(-0.6, F)] + BITE + [(-0.6, BACK)]), 0, 0.17, top=top, side=front, lip=rim, foot="hall_dark", rim=core)
        joints(p, way, kind)
    torn_end(S, way, BACK, front, core)


def torn_end(S, way, back, front="navy", core="stone_flake"):
    """What is under a floor: its front, its underside, and the concrete where it broke off, with bent bars in it. No two ends are alike."""
    r, name = S.rng, "left" if way > 0 else "right"
    with S.part(f"under the floor, {name}", floor=1, sun=0) as p:
        deep = [(7.84, F)] + [(x - (0.10 if i % 2 else 0.30), y + 0.08) for i, (x, y) in enumerate(BITE[1:-1])] + [(6.40, back)]
        under(p, side(way, [(-0.6, F)] + deep + [(-0.6, back)]), LOW, -0.17, [front] + [core] * (len(deep) - 1) + [front, front], "hall_dark")
        j = lambda x, d=0.14: x + r.uniform(-d, d)
        a, b = j(7.42, 0.2), j(7.12, 0.3)                                 # here the front has broken off and the bare concrete shows
        p.mark(side(way, [(7.98, -0.17), (7.90, j(-0.40, 0.06)), (7.94, -0.60), (7.80, -0.80), (7.84, LOW), (b, LOW), (j(b + 0.12, 0.06), -0.74), (j((a + b) / 2 - 0.22), j(-0.50, 0.08)), (a, -0.17)]), F, core, 0.006)
        x, z = r.choice(((b - 0.16, LOW), (r.uniform(3.4, 5.6), LOW), (r.uniform(3.2, 6.0), -0.17)))
        up, line = (1 if z == LOW else -1), [(x, z)]
        for _ in range(r.randint(3, 4)):
            x, z = x - r.uniform(0.10, 0.36), z + up * r.uniform(0.06, 0.22)
            line.append((x, z))
        p.wire(side(way, [(x, F - 0.01, z) for x, z in line]), 0.45)
    with S.part(f"bars, {name}", sun=0, line=0.7) as p:                  # thin, and at most 0.3 beyond the edge
        for y, z in ((-1.20, -0.38), (-0.15, -0.62), (1.80, -0.45), (3.10, -0.55)):
            x, y = at(BITE, y), y + r.uniform(-0.12, 0.12)
            a, b = r.uniform(0.18, 0.28) + (0.18 if y > 1 else 0.0), r.choice((-1, 1)) * r.uniform(0.20, 0.38)
            p.tube(side(way, bend([(x - 0.40, y, z), (x + a * 0.5, y, z + 0.02), (x + a, y, z + b)], 0.14, 4)), 0.036, "seat_out", 6)


def teeth(z1=HIGH):
    """The torn end of the bricks as an outline, from the floor up."""
    return [(x, z) for k, x in enumerate(BRICKS) for z in (k * COURSE, (k + 1) * COURSE) if z <= z1 + 1e-6]


def room_wall(S, way, paper, dado=None, high=1.0, trim=None, flaps=((3.05, 1.0), (4.55, 0.72))):
    """The back wall of one flat, up to where it was torn away: bricks, and the paper on them, which ends a little earlier.
    dado: another colour for its lower part, so high, with a strip of trim on it. flaps: where the paper comes off (height, how long)."""
    name = "left" if way > 0 else "right"
    with S.part(f"back wall, {name}", sun=0) as p:
        p.extrude(side(way, [(-2.6, 0.0)] + teeth() + [(-2.6, HIGH)]), "xz", BACK, BACK + 0.25, "brick", side="brick_flake", back=False)
        for k in range(1, len(BRICKS)):                                   # a few of the joints
            a, b = at(PAPER, k * COURSE) + 0.10, min(BRICKS[k - 1], BRICKS[k]) - 0.06
            if b - a > 0.12:
                p.wire(side(way, [(a, BACK - 0.008, k * COURSE), (b, BACK - 0.008, k * COURSE)]), 0.35)
        edge = [q for q in PAPER]
        if dado:
            up, lo = [(at(PAPER, high), high)] + [q for q in edge if q[1] > high + 0.02], [q for q in edge if q[1] < high - 0.02] + [(at(PAPER, high), high)]
            p.extrude(side(way, [(-2.6, high)] + up + [(-2.6, HIGH)]), "xz", BACK - 0.05, BACK, paper, side="bone", back=False)
            p.extrude(side(way, [(-2.6, 0.0)] + lo + [(-2.6, high)]), "xz", BACK - 0.06, BACK, dado, side="bone", back=False)
            if trim:
                a, b = sorted(q[0] for q in side(way, [(-2.6, 0), (at(PAPER, high) + 0.03, 0)]))
                p.box(a, b, BACK - 0.10, BACK, high - 0.05, high + 0.06, trim, skip="k")
        else:
            p.extrude(side(way, [(-2.6, 0.0)] + edge + [(-2.6, HIGH)]), "xz", BACK - 0.05, BACK, paper, side="bone", back=False)
        for z, k in flaps:                                                 # a tongue of paper has come off, hangs down and shows its back
            x = at(PAPER, z)
            tongue = [(0.03, 0.02), (-0.16, -0.20), (-0.24, -0.62), (-0.44, -1.02), (-0.30, -1.10), (-0.05, -0.98), (0.13, -0.58), (0.12, -0.22)]
            p.mark(side(way, [(x + a * k, z + b * k) for a, b in tongue]), BACK - 0.12, "bone", 0.0)
    with S.part(f"where the wall went on, {name}", sun=0, line=0) as p:   # between two storeys: the rough end of the floor in the wall
        p.mark(side(way, [(5.0, LOW), (7.30, LOW), (7.30, -0.62), (7.42, -0.62), (7.42, -0.30), (7.35, -0.30), (7.35, 0.0), (5.0, 0.0)]), BACK, "hall_dark", 0.0)


HALF, SILL, SPRING = 1.55, 0.35, 2.70                                    # the stair window: half as wide, its foot, and where its round part begins
CROWN = SPRING + HALF


def arched(d=0.0):
    """The outline of the stair window, wider by d on all sides."""
    a = HALF + d
    return [(11 - a, SILL - d), (11 + a, SILL - d), (11 + a, SPRING)] + circle(11, SPRING, a, 24, 0, 180)[1:-1] + [(11 - a, SPRING)]


def on_the_well(q):
    """What of a slanted shape falls on the wall of the staircase: all round its window, but not on it."""
    d = 0.21
    a = HALF + d
    out = [cut(q, 4, 11 - a, LOW, HIGH), cut(q, 11 + a, 18, LOW, HIGH), cut(q, 11 - a, 11 + a, LOW, SILL - d), cut(q, 11 - a, 11 + a, SPRING + a, HIGH)]
    ring = circle(11, SPRING, a, 24, 0, 180)
    for (x1, z1), (x0, z0) in zip(ring, ring[1:]):
        c = cut(q, x0, x1, min(z0, z1), SPRING + a)                       # beside the arch: what lies above its chord
        if len(c) > 2:
            k = (z1 - z0) / max(x1 - x0, 1e-9)
            s = [z - (z0 + k * (x - x0)) for x, z in c]
            r = []
            for i in range(len(c)):
                j = (i + 1) % len(c)
                if s[i] >= 0:
                    r.append(c[i])
                if s[i] * s[j] < 0:
                    t = s[i] / (s[i] - s[j]); r.append((c[i][0] + (c[j][0] - c[i][0]) * t, c[i][1] + (c[j][1] - c[i][1]) * t))
            out.append(r)
    return out


NEXT = 11.6                                                              # the wall of the next house, in the mist


def next_house(S, z0, z1, rows, x0=4.0, x1=18.0):
    """What one sees through the window of the staircase: a wall in the mist, and by night a lit window here and there. It runs through all storeys."""
    r = random.Random(S.name + " next")
    light = [(z, k) for z in rows for k in (-1, 1)]
    light = r.choice(light)
    with S.part("next house", fog=0.42, sun=0, line=0, cast=0) as p:
        p.mark(rect(x0, x1, z0, z1), NEXT, "wall", 0.0)
    with S.part("next house, its windows", fog=0.42, sun=0, line=0.7, cast=0) as p:
        for z in rows:
            for k in range(-3, 4, 2):
                x = 11 + 1.28 * k
                if x0 + 0.6 < x < x1 - 0.6:
                    p.box(x - 0.66, x + 0.66, NEXT - 0.10, NEXT, z - 0.12, z, "coping", skip="k")
                    p.mark(rect(x - 0.52, x + 0.52, z, z + 1.6), NEXT, "pane_lit" if (z, k) == light else "pane", 0.012)


def staircase(S, paper, other, wall="navy_edge", foot=LOW):
    """The wall behind the hole. It is dark, with one tall window in every storey, and at its sides hangs what is left of the wallpaper.
    paper: the colour of the flat on the left, other: of the one on the right."""
    next_house(S, foot, HIGH, (-0.9, 2.1) if foot == LOW else (2.1,))
    with S.part("wall of the staircase", sun=0, line=0) as p:
        p.extrude([rect(3.0, 19.0, foot, HIGH), arched(0.1)], "xz", WELL, WELL + 0.4, wall, side="hall_dark", back=False, sides=["", "", "", ""])
    with S.part("paper on the wall of the staircase", sun=0, line=0.7) as p:
        torn = [(6.0, 0.55), (7.86, 0.55), (7.80, 1.30), (8.06, 1.42), (8.02, 2.60), (8.30, 2.72), (8.24, 3.70), (7.96, 3.78), (7.92, 4.60), (6.0, 4.60)]
        for way, mat in ((1, paper), (-1, other)):
            p.mark(side(way, torn), WELL, mat, 0.012)
    with S.part("stair window", sun=0) as p:
        p.extrude([arched(0.21), arched()], "xz", WELL - 0.10, WELL + 0.30, "stone_flake", side="hall_dark", back=False)
        p.box(11 - HALF - 0.36, 11 + HALF + 0.36, WELL - 0.26, WELL + 0.1, SILL - 0.20, SILL - 0.02, "stone_flake", skip="k")
        y0, y1 = WELL + 0.12, WELL + 0.20
        p.box(10.95, 11.05, y0, y1, SILL, CROWN, "frame", skip="kbt")
        for z in (1.50, SPRING):
            p.box(11 - HALF, 11 + HALF, y0, y1, z - 0.045, z + 0.045, "frame", skip="klr")
        for a in (45, 135):                                               # the ribs of the arch
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            p.extrude([(11 - 0.035 * s, SPRING + 0.035 * c), (11 + 0.035 * s, SPRING - 0.035 * c), (11 + HALF * c + 0.035 * s, SPRING + HALF * s - 0.035 * c), (11 + HALF * c - 0.035 * s, SPRING + HALF * s + 0.035 * c)], "xz", y0, y1, "frame", back=False)
    with S.part("glass of the stair window", sun=0, line=0) as p:         # some of its panes are gone
        for q in (slanted(9.0, 0.9, SILL, SPRING, 9.45, 10.95), slanted(10.6, 0.35, SILL, SPRING, 11.05, 12.55)):
            p.mark(q, WELL + 0.15, "hall_sun")


def risers(S, broken=1):
    """Two pipes that run up the wall of the staircase, through all storeys. broken: on which side a piece is missing, 0 on none."""
    y = WELL - 0.20
    with S.part("risers", sun=0) as p:
        for way in (1, -1):
            x = 8.62 if way > 0 else 13.38
            if way == broken:
                p.tube([(x, y, LOW), (x, y, 0.95)], 0.09, "pipe", 10, cap="hall_dark"); p.tube(bend([(x, y, HIGH), (x, y, 3.25), (x + 0.20 * way, y - 0.14, 2.74)], 0.2), 0.09, "pipe", 10, cap="hall_dark")
            else:
                p.tube([(x, y, LOW), (x, y, HIGH)], 0.09, "pipe", 10, caps=False)
            for z in (0.62, 3.92):
                p.cyl((x, y, z - 0.055), (x, y, z + 0.055), 0.14, "flange", 10); p.box(x - 0.045, x + 0.045, y, WELL, z - 0.045, z + 0.045, "flange", skip="k")


def cables(S, drops=((1, 3.5, 2.6, 1.30), (1, 4.2, 1.5, 1.05), (-1, 3.7, 3.3, 1.45))):
    """Thin cables that hang out of the torn floor above, at the back of the hole. drops: (side, depth, how long, how far out)."""
    with S.part("cables", sun=0, cast=0, line=0.7) as p:
        for way, y, long, out in drops:
            x = at(BITE, y)
            pts = smooth([(x - 0.4, y, 5.52), (x + 0.30, y, 5.50), (x + out * 0.82, y, 5.10), (x + out, y, HIGH - long * 0.45), (x + out * 0.90, y, HIGH - long * 0.85), (x + out * 0.94, y, HIGH - long)], 3)
            p.tube(side(way, pts), 0.030, "cable", 5)


def wet_edge(S, way):
    """Where the rain comes in the floor shines: a strip along the torn edge."""
    q = smooth([(7.86, -1.02), (7.42, -0.30), (7.02, 0.70), (6.88, 1.80), (6.55, 2.70), (6.30, 3.70), (5.95, 4.60)], 4)
    edge = [(at(BITE, y) - 0.14, y) for y in (4.6, 4.1, 3.4, 2.75, 2.2, 1.6, 0.95, 0.4, -0.5)]
    with S.part("wet " + ("left" if way > 0 else "right"), sun=0, line=0, floor=1) as p:
        level(p, side(way, q + edge), 0.007, "floor")


def water(S, spots):
    """Strings of water out of torn pipes in the edges of the floors. spots: (way, depth)."""
    with S.part("torn pipes", sun=0) as p:
        for way, y in spots:
            x = at(BITE, y) - 0.02
            S.spout(p, x if way > 0 else 22 - x, y, -0.55, way, "pipe")


LIT = (1.75, 8.6)                                                        # the daylight on the wall of the staircase: how wide, and where at the floor
STEP = 6 * SUN                                                           # so far light goes sideways in one storey: there the next one takes it over


def storey(S, left, right, tops, kinds=("boards", "boards"), broken=1, spots=((1, 2.6), (-1, 3.6)), dado=(None, None), high=(1.0, 1.0), trim=(None, None), day=((3.0, 1.7), (15.2, 1.9))):
    """Everything of a storey but its furniture. left, right: the colours of the two flats. tops, kinds: of their floors.
    day: where daylight lies on their walls, None for a flat that only has its lamp (x at the floor, how wide)."""
    S.wide(22)
    r = tear(S.name)
    S.mirror(4, 18, -1, 5, WELL)
    S.says["still"] = [[-1, 7.0, -2, 6], [15.0, 23, -2, 6]]
    staircase(S, left, right); risers(S, broken); water(S, spots)
    cables(S, [(way, r.uniform(3.3, 4.3), r.uniform(*long), r.uniform(1.0, 1.45)) for way, long in ((1, (2.2, 3.4)), (r.choice((1, -1)), (0.9, 1.7)), (-1, (2.4, 3.6)))])
    for i, way in enumerate((1, -1)):
        floor(S, way, tops[i], kinds[i]); room_wall(S, way, (left, right)[i], dado[i], high[i], trim[i], [(r.uniform(2.7, 3.4), r.uniform(0.8, 1.1)), (r.uniform(4.35, 4.7), r.uniform(0.5, 0.8))])
    lit, x0 = LIT
    patches(S, "shade on the wall of the staircase", lambda way: [c for k in range(-2, 3) for c in on_the_well(slanted(x0 + k * STEP + lit, STEP - lit, LOW, HIGH))], WELL, "hall_shade", 0.02)
    patches(S, "daylight on the wall of the staircase", lambda way: [c for k in range(-2, 3) for c in on_the_well(slanted(x0 + k * STEP, lit, LOW, HIGH))], WELL)
    for i, way in enumerate((1, -1)):
        if day[i]:
            x, w = day[i]
            lim = [(-3.0, 6.6), (15.4, 25.0)]
            f = lambda see, i=i: [slanted(x if see > 0 else 22 - x - w, w, 0.0, HIGH, *(lim[i] if see > 0 else [22 - q for q in lim[i][::-1]]))]
            patches(S, f"daylight on the back wall, {'left' if way > 0 else 'right'}", f, BACK - 0.06)


# ================================================================== what one can stand on at the edge of the hole
def stand(S, top="unit", side_="deck", x=6.0):
    """The top of the piece of furniture at the hole: two cells wide from x on, z 2, with the pale rim."""
    with S.part("furniture, top", floor=1, sun=0) as p:
        p.slab([(x, F), (x + 2, F), (x + 2, 0.7), (x, 0.7)], 2, 0.15, top=top, side=side_, lip=RIM, rim=side_)


# ================================================================== the water tank: whole on the next roof, in pieces in this house
R, HIGH_TANK = 2.15, 9.0                                                 # as thick as a man is tall, and as high as a storey and a half
HOOPS = (0.0, 2.25, 4.5, 6.75, 9.0)
STEEL, BAND, LID = "unit", "unit_dark", "hall_leaf"


def weld(p, ps):
    """Corners that several faces share. Between smooth faces that share them there is no ink."""
    seen = p.__dict__.setdefault("seen", {})
    out = []
    for q in ps:
        k = tuple(round(c, 4) for c in q)
        if k not in seen:
            seen[k] = p.pts([q])[0]
        out.append(seen[k])
    return out


def outward(p, spot, q, u, a, mat, smoothly=True):
    """A face on the skin of the tank, seen from outside."""
    c = Vector(spot(u, a, 0.0))
    m = Vector((0, 0, 0))
    for i in range(len(q)):
        m += (Vector(q[i]) - c).cross(Vector(q[(i + 1) % len(q)]) - c)
    if m.length > 1e-9:
        i = list(dict.fromkeys(weld(p, q)))
        if len(i) > 2:
            p.face(i if m.dot(sum((Vector(k) for k in q), Vector()) / len(q) - c) > 0 else i[::-1], mat, smoothly)


def skin(p, spot, us, a0, a1, mat, n=36, r=R):
    """A piece of a round wall. spot(u, a, r): the place in space of a point that lies u along the tank, at the angle a, r from its middle.
    us: the rings it is made of."""
    A = [a0 + (a1 - a0) * j / n for j in range(n + 1)]
    for u0, u1 in zip(us, us[1:]):
        for a, b in zip(A, A[1:]):
            outward(p, spot, [spot(u0, a, r), spot(u0, b, r), spot(u1, b, r), spot(u1, a, r)], (u0 + u1) / 2, (a + b) / 2, mat)


def decal(p, spot, outline, mat, lift=0.02, step=0.11):
    """A flat shape laid round the tank, in strips that run along it: each is flat, so that it becomes one face. outline: (u, a) of its corners."""
    lo, hi = min(q[1] for q in outline), max(q[1] for q in outline)
    n = max(1, math.ceil((hi - lo) / step - 1e-6))
    for t in tessellate_polygon([[Vector((*q, 0)) for q in outline]]):
        for i in range(n):
            a, b = lo + (hi - lo) * i / n, lo + (hi - lo) * (i + 1) / n
            c = cut([outline[k] for k in t], -99, 99, a, b)
            if len(c) > 2:
                q = [Vector(spot(u, a, R + lift)).lerp(Vector(spot(u, b, R + lift)), (k - a) / (b - a)) for u, k in c]
                outward(p, spot, q, sum(u for u, _ in c) / len(c), (a + b) / 2, mat, False)


def around(p, spot, line, w=0.6, lift=0.03, step=0.1):
    """Ink along a line on the tank."""
    pts = []
    for (u0, a0), (u1, a1) in zip(line, line[1:]):
        n = max(1, round(max(abs(u1 - u0) / 0.4, abs(a1 - a0) / step)))
        pts += [spot(u0 + (u1 - u0) * i / n, a0 + (a1 - a0) * i / n, R + lift) for i in range(n)]
    p.wire(pts + [spot(*line[-1], R + lift)], w)


def rivets(p, spot, dots, mat, r=0.036, lift=0.04, n=6):
    """Small round heads on the skin. dots: (u, a)."""
    for u, a in dots:
        outward(p, spot, [spot(u + r * math.cos(math.tau * i / n), a + r * math.sin(math.tau * i / n) / R, R + lift) for i in range(n)], u, a, mat)


def drop(u, a, k, n=26):
    """The outline of a drop on the side of the tank: here was water. u, a: its middle, k: how high."""
    out = []
    for i in range(n):
        t = math.tau * i / n                                                # it begins at its tip, which looks up
        out.append((u + 0.5 * k * math.cos(t), a + 0.40 * k * math.sin(t) * math.sin(t / 2) ** 1.4 / R))
    return out


def lid(p, put, n=14, hit=None):
    """The red roof of the tank, of sheets with seams between them. put(x, y, z): from its own middle into the place. hit: the seam where it was hit."""
    r, h = R + 0.24, 1.46
    A = [math.tau * (i + 0.5) / n for i in range(n)]
    far = lambda i: r * (0.80 if i == hit else 1.0)
    rim = [put(far(i) * math.cos(a), far(i) * math.sin(a), 0.16 if i == hit else 0.0) for i, a in enumerate(A)]
    low = [put(far(i) * math.cos(a), far(i) * math.sin(a), -0.10 if i == hit else -0.30) for i, a in enumerate(A)]
    tip = put(0.0, 0.0, h)
    fold = put(r * 0.44 * math.cos(A[hit or 0]), r * 0.44 * math.sin(A[hit or 0]), h * 0.40)
    for i in range(n):
        j = (i + 1) % n
        m = "hall_leaf_b" if hit is not None and 110 < math.degrees(A[i] + math.pi / n) % 360 < 262 else LID       # the light comes from the right
        if hit is not None and i == hit:
            p.poly([rim[i], rim[j], fold], "hall_leaf_b"); p.poly([fold, rim[j], tip], LID)
        elif j == hit:
            p.poly([rim[i], rim[j], fold], LID); p.poly([rim[i], fold, tip], m)
        else:
            p.poly([rim[i], rim[j], tip], m)
        p.poly([low[i], low[j], rim[j], rim[i]], "hall_leaf_b")
    p.poly(low[::-1], "hall_dark")
    q, w = ([put(0.27 * math.cos(math.tau * i / 14), 0.27 * math.sin(math.tau * i / 14), h + z) for i in range(14)] for z in (-0.18, 0.24))
    for i in range(14):                                                    # its vent
        p.face(weld(p, [q[i], q[(i + 1) % 14], w[(i + 1) % 14], w[i]]), BAND, True)
    p.poly(w, BAND)
