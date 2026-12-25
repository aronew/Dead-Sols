"""The storm-water works: a gatehouse on the street, a round shaft as wide as a square, and a hall of giant pillars that stands in the water.
REBUILD=1 art/place.sh cistern

Its grid is game/rooms/cistern_01.json. x and height are the cells of the room, height 0 is the street on the left, the water stands at -15.
The way: through the gatehouse to the rim of the shaft. There the roof has fallen in and has broken the gallery: the light falls through that
hole into the water sixteen cells below, and she can leap after it. Or she hops over it, goes down the ramp, climbs over a pipe to the
gallery below, and rides a hoist down. Then under the arch, through the hall, past the pumps and out on the river.
The ramp was made for lorries, and once went on round the whole wall of the shaft down to the lower gallery, whose left half is gone too. Its
first bend has broken off: it now ends in a clean cut over the pipe, and what is left of the rest hangs on the wall far behind.
Open water mirrors light one can see through as if it were solid. So what lies on walls near the water is paint (cistern_sun, cistern_lit),
or it is cut into strips so thin that the water leaves them out (clear).
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parts import LATIN, _bow, boards, crate, door, drinks, letters, neon, poster, runner, sag, shutter, smooth, stroke, tank, window, windows, word
from place_kit import RIM, Part, Place, bend, circle, rect, rounded

S = Place("cistern", seed=47, palette="station")
S.wide(84)
S.mirror(-4, 88, -15, 14, deep=8.0)
S.doors(0, 84, -11)
R = random.Random(8)
F, LANE = -1.5, 3.0                                                        # the front of all floors, and where the galleries end
TOP, MID, WATER, SILL, PUMPS, QUAY = 1, -7, -15, -13, -13, -11             # the floors
LOW = WATER - 1.0                                                          # what stands in the water goes on to here
S.pool(14, 90, WATER, 70)
CX, CY, RAD, THICK = 28.5, 13.0, 14.5, 1.1                                 # the shaft: its middle, its radius, its wall
N = 13                                                                     # so many flat pieces make the half circle at its back
SIDE = 2 * RAD * math.sin(math.pi / N / 2)                                 # how wide one of them is
PLAIN = N // 2                                                             # the one in the middle has no openings: there stands the gauge
DRUM = 10.0                                                                # its roof
DECK = -2.0                                                                # the ceiling of the hall. The street lies on it
END = 62.0                                                                 # the far wall of the hall
SUN = 0.80 / 0.92                                                          # how far to the right a ray of light comes from, for every cell of height
for q in ((8, 21, 6.9, -8, 30), (14, 21, -0.1, -8, 30), (25, 45, 6.9, -8, 30), (25, 45, -0.1, -8, 30), (21, 25, 6.9, 6.2, 30), (45, 75, -2.1, -8, 62), (-40, 45, -2.1, 29, 62)):
    S.dry(*q)
STREET, UPPER, LOWER = S.floor(-9, 14, top=7), S.floor(25, 38, top=7), S.floor(31, 51, top=21)
OUT = S.floor(61, 92, top=21)


def at(line, x):
    return Part._height(line, x)


def piece(line, x0, x1):
    return [(x0, at(line, x0))] + [q for q in line if x0 < q[0] < x1] + [(x1, at(line, x1))]


# ================================================================== light and signs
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


def slant(x, w, z0, z1):
    """A broad slanted band of light, x: its left end at the foot."""
    return [(x, z0), (x + w, z0), (x + w + SUN * (z1 - z0), z1), (x + SUN * (z1 - z0), z1)]


def lamp_arch(x, z0, top, w):
    """What a lamp close to a wall lays on it: it opens towards the floor."""
    q = [(x + w * i / 12, top - (top - z0) * (i / 12) ** 2) for i in range(12, -13, -1)]
    return [q[-1]] + q[:-1]


def clear(p, q, y, mat, lift=0.02):
    """A patch one can see through, near the water. The water would show it as if it were solid, but it leaves out what is thinner than this."""
    a, b = min(u for u, _ in q), max(u for u, _ in q)
    n = math.ceil((b - a) / (0.0125 * (16 + max(y, 0)) / 16))
    for i in range(n):
        s = cut(q, a + (b - a) * i / n, a + (b - a) * (i + 1) / n, -99, 99)
        s = [c for j, c in enumerate(s) if math.dist(c, s[j - 1]) > 1e-6]
        if len(s) > 2:
            p.face(p.pts([(u, y - lift, v) for u, v in s]), mat, True)


def wall_lamp(p, x, y, z, w=1.0):
    p.box(x - w / 2, x + w / 2, y - 0.34, y, z, z + 0.16, "frame", bottom="lamp", front="lamp")


def lit_floor(p, x, y, z, a=3.0, b=2.5, line=None, mat="hall_pool"):
    h = (lambda u: at(line, u)) if line else (lambda u: z)
    p.poly([(x + a * math.cos(math.tau * i / 28), y + b * math.sin(math.tau * i / 28), h(x + a * math.cos(math.tau * i / 28)) + 0.012) for i in range(28)], mat)


def lamp(p, x, y, z, hang, w=2.0):
    """A strip light on two rods."""
    p.box(x - w / 2, x + w / 2, y - 0.17, y + 0.17, z, z + 0.15, "frame"); p.box(x - w / 2 + 0.07, x + w / 2 - 0.07, y - 0.12, y + 0.12, z - 0.11, z, "lamp")
    for s in (-1, 1):
        p.box(x + s * w * 0.34 - 0.025, x + s * w * 0.34 + 0.025, y - 0.025, y + 0.025, z + 0.15, hang, "frame")


def shine(p, x, y, z, foot, w=1.9, wide=5.0):
    p.mark([(x - wide / 2, foot), (x + wide / 2, foot), (x + w / 2, z), (x - w / 2, z)], y, "hall_cone")


WAY = {"right": (1, 0), "left": (-1, 0), "up": (0, 1), "down": (0, -1), "left, up": (-0.7071, 0.7071)}
LATIN["3"] = (_bow(.33, .71, .27, .24, 150, -90), _bow(.34, .27, .31, .23, 90, -150))    # the kit's 3 is folded in the middle


def arrow_in(p, way, x, z, long, y, mat):
    """An arrow with its middle at x, z, so long from its end to its tip."""
    c, s = WAY[way]
    put = lambda u, v: (x + long * (c * u - s * v), z + long * (s * u + c * v))
    stroke(p, [put(-0.5, 0), put(0.10, 0)], 0.15 * long, y, mat); p.mark([put(0.08, 0.29), put(0.5, 0), put(0.08, -0.29)][::-1], y, mat)


def plate(p, x, y, z, w, h, top, glow):
    """The board of a sign. top: where it hangs from. glow: a frame of light on a dark box."""
    p.box(x - w / 2, x + w / 2, y, y + 0.16, z, z + h, "neon_box" if glow else "hall_teal"); p.box(x - w / 2 - 0.05, x + w / 2 + 0.05, y - 0.03, y + 0.19, z + h, z + h + 0.07, "frame")
    if glow:
        for a, b, c, d in ((x - w / 2 + 0.06, x + w / 2 - 0.06, z + 0.06, z + 0.11), (x - w / 2 + 0.06, x + w / 2 - 0.06, z + h - 0.11, z + h - 0.06), (x - w / 2 + 0.06, x - w / 2 + 0.11, z + 0.06, z + h - 0.06), (x + w / 2 - 0.11, x + w / 2 - 0.06, z + 0.06, z + h - 0.06)):
            p.mark(rect(a, b, c, d), y, "neon_a")
    if top is not None:
        for s in (-1, 1):
            p.box(x + s * w * 0.38 - 0.03, x + s * w * 0.38 + 0.03, y + 0.05, y + 0.11, z + h + 0.07, top, "frame")


def sign(name, x, y, z, here, there, w=2.9, h=1.05, top=None, glow=False, when=0):
    """One says: what is written there, and an arrow. here: for the normal room, there: for the turned one, both as (text, way) or (None, way) for
    the running man. top: where it hangs from. glow: it shines by itself."""
    ink = "neon_a" if glow else "hall_line"
    m = z + h / 2
    with S.part(name, when=when, sun=0) as p:
        plate(p, x, y, z, w, h, top, glow)
    for when, what in ((1, here), (2, there)):
        if not what:
            continue
        text, way = what
        s = -1 if way.startswith("left") else 1                                  # the arrow stands on the side it points to
        flat = way in ("left", "right")
        long = (0.62 if text == "OUT" and w < 2.5 else 0.34 * w) if flat else (0.86 if "," in way else 0.70) * h
        u = x + s * (w / 2 - 0.22 - long / 2 if flat else 0.25 * w)
        with S.part(f"{name}, arrow {when}", when=when, sun=0) as p:
            arrow_in(p, way, u, m, long, y, ink)
        v = x - s * w * (0.22 if text != "OUT" else 0.17)
        if text:
            with S.part(f"{name}, what {when}", when=when, reads=1, sun=0) as p:
                k = h * (0.66 if text != "OUT" else 0.49)
                letters(p, text, [v], m - k / 2, k, y, ink, 0.17)
        else:
            with S.part(f"{name}, runner {when}", when=when, sun=0) as p:
                runner(p, v - s * 0.40 * h, z + 0.13 * h, 0.74 * h, y - 0.012, ink, s)


def faller(p, x, z, k, y, mat):
    """The running man of the other signs, in the air, k high. x: his middle."""
    at_ = lambda *q: [(x + k * (u - 0.45), z + k * v) for u, v in q]
    p.mark(circle(*at_((0.46, 0.83))[0], 0.105 * k, 20), y, mat); p.mark(at_((0.33, 0.66), (0.59, 0.69), (0.60, 0.36), (0.43, 0.34)), y, mat)
    for q in (((0.37, 0.65), (0.15, 0.73), (0.05, 0.95)), ((0.55, 0.67), (0.77, 0.77), (0.84, 0.99)), ((0.48, 0.39), (0.28, 0.24), (0.34, 0.00)), ((0.55, 0.39), (0.75, 0.27), (0.70, 0.05))):
        stroke(p, at_(*q), 0.10 * k, y, mat)


def leap_sign(name, x, y, z, k=0.86, top=None):
    """It says what one can do here: step off the edge and drop into the water. Only in the normal room, where she comes to the hole first. k: how big."""
    w, h = 3.0 * k, 1.6 * k
    with S.part(name, when=1, sun=0) as p:
        plate(p, x, y, z, w, h, top, True)
    with S.part(name + ", figure", when=1, sun=0) as p:
        a, b = x - w / 2 + 0.24 * k, x + w / 2 - 0.24 * k
        for u in (0.28 * k, 0.46 * k):
            n = round((b - a) / (0.62 * k) * 4)
            stroke(p, smooth([(a + (b - a) * i / n, z + u + 0.055 * k * math.sin(math.tau * i / 4)) for i in range(n + 1)], 4), 0.065, y, "neon_a")
        p.mark(rect(x - w / 2 + 0.11, x - 0.74 * k, z + 0.88 * k, z + 1.00 * k), y, "neon_a")          # the edge she steps off
        faller(p, x - 0.18 * k, z + 0.61 * k, 0.84 * k, y, "neon_a"); arrow_in(p, "down", x + 0.94 * k, z + 1.01 * k, 0.80 * k, y, "neon_a")


def mind_the_gap(p, a, b, z, y1=LANE - 0.3):
    n = round((b - a) / 0.55)
    for i in range(n):
        u = a + (b - a) * i / n
        p.poly([(u, F + 0.16, z + 0.007), (u + 0.27, F + 0.16, z + 0.007), (u + 0.27, y1, z + 0.007), (u, y1, z + 0.007)], "hazard")


def foundation(name, line, x0, x1, first, step=6.0, w=1.05, back=4.4, low=LOW):
    """The dark wall under a floor, set back a little, with pillars."""
    with S.part(name) as p:
        p.below(piece(line, x0, x1), F + 0.20, back, low, "under")
        x = first
        while x + w < x1:
            if x >= x0 and min(at(line, x), at(line, x + w)) - 0.8 > low:
                p.extrude([(x, low), (x + w, low), (x + w, at(line, x + w) - 0.80), (x, at(line, x) - 0.80)], "xz", F + 0.05, F + 0.20, "under", back=False)
            x += step
        for _ in range(round((x1 - x0) * 0.4)):
            u = R.uniform(x0 + 0.3, x1 - 0.3)
            if at(line, u) - 0.9 > WATER + 0.4:
                p.drip(u, at(line, u) - 0.84, F + 0.20, min(R.uniform(0.4, 1.7), at(line, u) - 0.9 - WATER), "under_drip")


def rebar(p, x, z, way, ys, long=0.45):
    """Steel that sticks out of broken concrete."""
    for y in ys:
        for dz in (-0.28, -0.72):
            a, b = R.uniform(0.6, 1.2) * long, R.uniform(-0.28, 0.12)
            p.tube([(x - way * 0.1, y, z + dz), (x + way * a * 0.6, y + R.uniform(-0.05, 0.05), z + dz + b * 0.3), (x + way * a, y + R.uniform(-0.1, 0.1), z + dz + b)], 0.032, "flange", 5)


# ================================================================== the round wall
def node(k, off=0.0):
    """Corner k of the wall, off cells inside of it (below 0: outside). 0 to N lie on the half circle from left to right, -1 and N + 1 at its front ends."""
    if k < 0:
        return CX - RAD + off, F + 0.2
    if k > N:
        return CX + RAD - off, F + 0.2
    t = math.radians(180 - 180 * k / N)
    return CX + (RAD - off) * math.cos(t), CY + (RAD - off) * math.sin(t)


def weld(p):
    """Corners that lie on each other become one, so there is no ink where two pieces of a wall meet."""
    seen, to, v = {}, [], []
    for q in p.v:
        k = tuple(round(c, 4) for c in q)
        if k not in seen:
            seen[k] = len(v); v.append(q)
        to.append(seen[k])
    p.v = v
    keep = []
    for i, f in enumerate(p.f):
        g = [to[a] for a in f]; g = [a for j, a in enumerate(g) if a != g[j - 1]]
        if len(set(g)) > 2:
            keep.append((tuple(g), p.mat[i], p.smooth[i]))
    p.f, p.mat, p.smooth = [q[0] for q in keep], [q[1] for q in keep], [q[2] for q in keep]
    p.wires = [(to[a], to[b], w) for a, b, w in p.wires]


def on_wall(p, k, make, lift=0.0):
    """What make() draws in a flat plane, x from 0 to 1 along piece k and y from 0 (inside) to 1 (outside), is put on the round wall."""
    i, a, b = len(p.v), node(k, lift), node(k + 1, lift)
    c, d = node(k, -THICK), node(k + 1, -THICK)
    make()
    for j in range(i, len(p.v)):
        u, t, z = p.v[j]
        p.v[j] = ((a[0] + (b[0] - a[0]) * u) * (1 - t) + (c[0] + (d[0] - c[0]) * u) * t, (a[1] + (b[1] - a[1]) * u) * (1 - t) + (c[1] + (d[1] - c[1]) * u) * t, z)


def round_mark(p, q, z0, z1, mat, lift):
    """A convex shape painted on the round wall. Its x runs along the wall in cells, from its left end."""
    for k in range(N):
        s = cut(q, k * SIDE, (k + 1) * SIDE, z0, z1)
        if len(s) > 2:
            on_wall(p, k, lambda: p.mark([(u / SIDE - k, z) for u, z in s], 0, mat, 0), lift=lift)


def arch(u0, u1, z0, z1, long, n=8):
    """A round-topped opening. long: how many cells one unit of u is."""
    r = (u1 - u0) / 2 * long
    return [(u0, z0), (u1, z0)] + [((u0 + u1) / 2 + (u1 - u0) / 2 * math.cos(math.pi * i / n), z1 - r + r * math.sin(math.pi * i / n)) for i in range(n + 1)]


def ledge(p, z0, z1, d, mat):
    """A band that runs round the wall."""
    for k in range(-1, N + 1):
        a, b, c, e = node(k, 0), node(k + 1, 0), node(k, d), node(k + 1, d)
        if k == -1 and z1 > 0.95:
            a, c = (a[0], 4.6), (c[0], 4.6)
        p.poly([(*c, z0), (*e, z0), (*e, z1), (*c, z1)], mat); p.poly([(*c, z1), (*e, z1), (*b, z1), (*a, z1)], mat); p.poly([(*a, z0), (*b, z0), (*e, z0), (*c, z0)], mat)
        if k == -1:
            p.poly([(*a, z0), (*c, z0), (*c, z1), (*a, z1)], mat)          # its end, where the picture is cut open
    weld(p)


def flat_with_hole(p, hole):
    """The lower half of one piece of the wall, painted, with its opening left out."""
    if not hole:
        p.mark(rect(0, 1, LOW - 0.4, -7.9), 0, "cistern_dim", 0)
        return
    q = hole[0]                                                            # the two feet, then the arch from right to left
    top = q[2:]
    p.mark(rect(0, 0.13, LOW - 0.4, top[-1][1]), 0, "cistern_dim", 0); p.mark(rect(0.87, 1, LOW - 0.4, top[0][1]), 0, "cistern_dim", 0)
    for (a, b), (c, d) in zip(top, top[1:]):
        p.mark([(c, d), (a, b), (a, -7.9), (c, -7.9)], 0, "cistern_dim", 0)
    p.mark(rect(0, 0.13, top[-1][1], -7.9), 0, "cistern_dim", 0); p.mark(rect(0.87, 1, top[0][1], -7.9), 0, "cistern_dim", 0)


WIN, GATE_ = (1.9, 9.2), -8.35                                             # the windows, and how high the openings at the foot are


def shaft():
    x0, x1 = CX - RAD, CX + RAD
    with S.part("shaft wall", sun=0) as p:
        for k in range(N):
            holes = [] if k == PLAIN else [arch(0.13, 0.87, LOW - 0.2, GATE_, SIDE), arch(0.12, 0.88, *WIN, SIDE)]
            on_wall(p, k, lambda: p.extrude([rect(0, 1, LOW - 0.4, DRUM)] + holes, "xz", 0, 1, "cistern_wall", side="hall_post", sides=["", "", "", ""]))
        weld(p)
    with S.part("shaft wall, sides", sun=0) as p:
        p.extrude([[(F + 0.2, LOW), (CY, LOW), (CY, DRUM), (4.4, DRUM), (4.4, 0.05), (F + 0.2, 0.05)], arch(5.6, 8.6, *WIN, 1), arch(9.4, 12.4, *WIN, 1)], "yz", x0 - 0.7, x0, "cistern_wall", side="hall_post", back=False,
                  sides=["", "", "hall_post", "hall_post", "", "under"])
        p.extrude([[(3.4, -8), (9.2, -8), (9.2, LOW), (CY, LOW), (CY, DRUM), (F + 0.2, DRUM), (F + 0.2, -8)], arch(4.0, 7.6, *WIN, 1), arch(8.8, 12.4, *WIN, 1)], "yz", x1, x1 + THICK, "cistern_wall", side="hall_post")
    with S.part("shaft wall, foot", sun=0, line=0.6) as p:                 # it lies in the shade, and is stained as high as the water has stood
        for k in range(N):
            hole = [] if k == PLAIN else [arch(0.13, 0.87, LOW - 0.2, GATE_, SIDE)]
            on_wall(p, k, lambda: flat_with_hole(p, hole), lift=0.006)
            for a, b in ((0, 1),) if k == PLAIN else ((0, 0.13), (0.87, 1)):
                on_wall(p, k, lambda: p.mark(rect(a, b, LOW, -11.4), 0, "cistern_stain", 0), lift=0.012)
                on_wall(p, k, lambda: p.mark(rect(a, b, LOW, -13.7), 0, "cistern_algae", 0), lift=0.024)
        for h, d, mat in ((-11.4, 0.012, "cistern_stain"), (-13.7, 0.024, "cistern_algae")):
            p.poly([(x0 + d, y, z) for y, z in ((-1.3, LOW), (CY, LOW), (CY, h), (-1.3, h))], mat); p.poly([(x1 - d, y, z) for y, z in ((9.2, h), (CY, h), (CY, LOW), (9.2, LOW))], mat)
    with S.part("light on the shaft wall", sun=0) as p:                    # one broad band of day across the back of it
        for z0, z1 in ((-7.35, 0.4), (1.3, DRUM - 0.6)):
            for x, w in ((17.2, 8.2), (27.6, 1.5)):
                q = slant(x, w, -7.35, DRUM)
                if z0 < 0:
                    round_mark(p, q, z0, z1, "cistern_sun", 0.02)
                else:
                    for k in range(N):                                     # above the ring only between the windows
                        for a, b in ((0, 1),) if k == PLAIN else ((0, 0.12), (0.88, 1)):
                            s = cut(q, (k + a) * SIDE, (k + b) * SIDE, z0, z1)
                            if len(s) > 2:
                                on_wall(p, k, lambda: p.mark([(u / SIDE - k, z) for u, z in s], 0, "cistern_sun", 0), lift=0.02)
        for u in (1.5, 8.5, 10.5):
            round_mark(p, lamp_arch(u * SIDE, -7.35, 0.1, 2.5), -7.35, 0.4, "cistern_lit", 0.034)
    with S.part("lamps on the shaft wall", sun=0) as p:
        for u in (1, 8, 10):
            on_wall(p, u, lambda: p.box(0.36, 0.64, -0.62, 0, 0.12, 0.30, "frame", bottom="lamp", front="lamp"))
    with S.part("joints of the shaft wall", line=0.55) as p:
        for z in (-2.2, -4.8):
            p.wire([(*node(k, 0.05), z) for k in range(-1, N + 2)], 0.55)
        for k in range(0, N + 1):
            p.wire([(*node(k, 0.05), -7.4), (*node(k, 0.05), 0.4)], 0.45)
        for y in (2.2, 8.6):
            p.wire([(x0 + 0.03, y, -11.3), (x0 + 0.03, y, -7.95)], 0.45); p.wire([(x0 + 0.03, y, -7.3), (x0 + 0.03, y, 0.0)], 0.45)
        p.wire([(x0 + 0.03, F + 0.2, -11.4), (x0 + 0.03, CY, -11.4)], 0.45)
    with S.part("rings of the shaft wall", sun=0, line=0.8) as p:
        ledge(p, 0.4, 1.3, 0.45, "hall_post"); ledge(p, -7.9, -7.35, 0.35, "hall_post"); ledge(p, 9.4, DRUM, 0.5, "hall_dark")
    with S.part("bars of the windows", sun=0, line=0.6) as p:
        for k in range(N):
            if k != PLAIN:
                on_wall(p, k, lambda: (p.box(0.485, 0.515, 0.5, 0.6, *WIN, "frame", skip="ktb"), [p.box(0.12, 0.88, 0.5, 0.6, z - 0.06, z + 0.06, "frame", skip="klr") for z in (4.0, 6.4)]))
        for x, ys in ((x0 - 0.4, (5.6, 9.4)), (x1 + 0.5, (4.0, 8.8))):
            for y in ys:
                w = 3.0 if x < CX else 3.6
                p.box(x, x + 0.1, y + w / 2 - 0.05, y + w / 2 + 0.05, *WIN, "frame", skip="tb")
                for z in (4.0, 6.4):
                    p.box(x, x + 0.1, y, y + w, z - 0.06, z + 0.06, "frame")
    gauge()


def gauge():
    """How high the water stands: a bar for every cell, a red one for every fourth. The three floors have their numbers beside it,
    so big and dark that one reads them from the hole: the 1 stands on the ring that is as high as the floor there."""
    with S.part("gauge", sun=0, line=0.8) as p:
        k = PLAIN
        for z0, z1 in ((LOW, -7.9), (-7.35, 0.4)):
            on_wall(p, k, lambda: p.box(0.07, 0.31, -0.10, 0, z0, z1, "cloth", skip="kb"))
        for h in range(-14, 1):
            wide = (h - 1) % 4 == 0
            if h == -8:
                continue
            on_wall(p, k, lambda: p.mark(rect(0.07, 0.31 if wide else 0.20, h - 0.02, h + (0.36 if wide else 0.24)), 0, "banner" if wide else "ink", 0.11))
    for text, z in (("1", 1.36), ("2", -4.1), ("3", -12.4)):
        x, y = CX + 0.85, node(PLAIN)[1] - 0.2                             # a little before the wall, which comes nearer on both sides of this piece
        with S.part(f"floor {text}", reads=1, sun=0) as p:
            letters(p, text, [x], z, 3.4, y, "under_drip", 0.24)


def roof():
    """Ribs of steel under a dark roof, and the place where it has fallen in."""
    out = [(F, 7), (F, 8), (3.6, DRUM + 0.7), (28.8, DRUM + 0.7), (28.8, DRUM), (3.4, DRUM), (0.6, 7.6), (0.6, 7)]
    with S.part("roof of the shaft") as p:
        for a, b in ((14, 21), (25, 45)):
            p.extrude(out, "yz", a, b, "hall_dark", sides=["roof", "roof", "roof", "hall_dark", "hall_dark", "hall_dark", "hall_dark", "hall_dark"])
        p.box(21, 25, 6.2, 28.8, DRUM, DRUM + 0.7, "hall_dark", skip="lr"); p.box(13.4, 14, 5.0, 28.8, DRUM, DRUM + 0.7, "hall_dark", skip="r")
        for a, b in ((14, 20.9), (25.1, 45)):                              # a gutter along its front
            p.box(a, b, F - 0.16, F, 7.62, 7.86, "roof", top="hall_dark", skip="k")
        for x, h in ((16.2, 0.5), (20.2, 0.7), (26.6, 0.6), (33.0, 0.8), (39.6, 0.4)):
            p.drip(x, 7.62, F, min(h, 0.6), "roof_drip", 0.05)
        for x in (17.5, 29.0, 33.0, 37.0, 41.0):
            p.wire([(x, F - 0.008, 7.0), (x, F - 0.008, 7.6)], 0.4); p.wire([(x, F, 8.01), (x, 3.6, DRUM + 0.71)], 0.4)
    with S.part("ribs of the roof", sun=0) as p:
        for k in range(1, N):
            a, b, d = node(k, 0.4), node(k, 11.5), 0.16
            p.poly([(a[0] - d, a[1], DRUM - 0.7), (b[0] - d, b[1], DRUM - 0.7), (b[0] + d, b[1], DRUM - 0.7), (a[0] + d, a[1], DRUM - 0.7)][::-1], "roof")
    with S.part("broken edge of the roof") as p:                           # bent steel, and a piece of the grate that still hangs there
        for x, way in ((21, 1), (25, -1)):
            for y, a, b in ((-1.2, 0.9, -0.5), (0.3, 1.3, -1.0), (1.9, 0.8, -0.2), (3.2, 1.2, 0.3)):
                z = 7.45 if y < 0.6 else 7.6 + (y - 0.6) * 0.86
                p.tube(bend([(x - way * 0.1, y, z), (x + way * a * 0.7, y, z + 0.02), (x + way * a, y + 0.1, z + b)], 0.3), 0.05, "flange", 6)
        a, b = (20.75, 1.6, 7.6), (21.75, 1.9, 5.5)
        d = ((b[0] - a[0]), (b[1] - a[1]), (b[2] - a[2]))
        for t in range(5):
            p.tube([(a[0] + d[0] * t / 4, a[1] + d[1] * t / 4, a[2] + d[2] * t / 4), (a[0] + d[0] * t / 4 + 0.95, a[1] + d[1] * t / 4, a[2] + d[2] * t / 4 - 0.5)], 0.04, "flange", 5)
        for t in range(3):
            p.tube([(a[0] + 0.95 * t / 2, a[1], a[2] - 0.5 * t / 2), (b[0] + 0.95 * t / 2, b[1], b[2] - 0.5 * t / 2)], 0.04, "flange", 5)
        S.spout(p, 25.0, 1.1, 7.30, -1, "flange")
    with S.part("lamps under the roof", sun=0) as p:
        for x in (15.4, 31.4, 36.6):
            lamp(p, x, 2.8, 5.95, 7.0, 1.8)
    with S.part("lamps under the roof, light", sun=0, floor=1) as p:
        lit_floor(p, 16.4, 1.0, 1, 2.3, 1.8); lit_floor(p, 31.4, 1.0, 1, 2.3, 1.8, UPPER); lit_floor(p, 35.65, 1.0, 1, 1.85, 1.8, UPPER)
    with S.part("lamps under the roof, light in the air", sun=0) as p:
        for x in (15.4, 31.4, 36.6):
            shine(p, x, 2.8, 5.84, max(at(UPPER, x), -9) if x > 25 else 1)


# ================================================================== the ramp that goes round the wall
def bend_of_the_ramp():
    """The corners of its two sides, and its height, from where she leaves it round to where it is broken off."""
    out = []
    for i in range(7):                                                     # round the corner of the shaft
        t = math.radians(-90 + 90 * i / 6)
        c, s = math.cos(t), math.sin(t)
        out.append(((38 + 1.5 * c, 8.2 + 1.5 * s), (38 + 4.9 * c, 8.2 + 4.9 * s)))
    for k in range(N, -1, -1):                                             # along the wall
        t = math.radians(180 - 180 * k / N)
        out.append(((CX + 11.0 * math.cos(t), CY + 11.0 * math.sin(t)), (CX + 14.4 * math.cos(t), CY + 14.4 * math.sin(t))))
    out.append(((CX - 11.0, 6.4), (CX - 14.4, 5.2)))
    s, long = 0.0, [0.0]
    mid = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in out]
    for a, b in zip(mid, mid[1:]):
        s += math.dist(a, b); long.append(s)
    return [(a, b, -2 - 5 * u / s) for (a, b), u in zip(out, long)]


STANDS = 12                                                                # of the pieces of the lorry ramp the first that still stands. The bend before it is gone


def broken_end(p, end, before, h, r, long=1.0):
    """Where the lorry ramp has broken: a ragged edge and bent steel. end, before: the last corner that stands and the one before it."""
    (a, b, u), (c, d, _) = end, before
    e = ((a[0] + b[0] - c[0] - d[0]) / 2, (a[1] + b[1] - c[1] - d[1]) / 2)
    e = (e[0] / math.hypot(*e), e[1] / math.hypot(*e))                     # the way it once went on
    q = lambda t, o: (a[0] + (b[0] - a[0]) * t + e[0] * o, a[1] + (b[1] - a[1]) * t + e[1] * o)
    p.extrude([a] + [q(t, o) for t, o in ((0.22, 0.55), (0.38, 0.25), (0.66, 0.7), (0.84, 0.2))] + [b], "xy", u - h, u - 0.02, "hall_dark", front="hall_floor", side="edge")
    for t in (0.2, 0.62, 0.85):
        x, y = q(t, 1.3 * long)
        p.tube([(*q(t, 0), u - 0.35), (*q(t, 0.8 * long), u - 0.4), (x + r.uniform(-0.2, 0.2), y, u - r.uniform(0.5, 0.9))], 0.035, "flange", 5)


def ramp_round_the_wall():
    whole, h = bend_of_the_ramp(), 0.7
    way = whole[STANDS:]
    with S.part("ramp round the wall", sun=0, line=0.9) as p:
        for (a, b, u), (c, d, v) in zip(way, way[1:]):
            u, v = u - 0.02, v - 0.02
            p.poly([(*a, u), (*b, u), (*d, v), (*c, v)], "hall_floor"); p.poly([(*a, u - h), (*c, v - h), (*d, v - h), (*b, u - h)], "hall_dark")
            p.poly([(*c, v), (*c, v - h), (*a, u - h), (*a, u)], "edge"); p.poly([(*b, u), (*b, u - h), (*d, v - h), (*d, v)], "edge")
        weld(p)
    with S.part("broken ends of the ramp", sun=0) as p:
        broken_end(p, way[-1], way[-2], h, R); broken_end(p, way[0], way[1], h, random.Random(5), 0.7)
    with S.part("brackets of the ramp", sun=0, line=0.7) as p:
        for k in range(1, N + 8 - STANDS):
            a, b, u = whole[7 + N - k][0], node(k, 0.05), whole[7 + N - k][2]
            c = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); d = (0.12 * math.sin(math.pi * k / N), 0.12 * abs(math.cos(math.pi * k / N)))
            for s in (-1, 1):
                q = [(c[0] + s * d[0], c[1] + s * d[1], u - h), (b[0] + s * d[0], b[1] + s * d[1], u - h), (b[0] + s * d[0], b[1] + s * d[1], u - h - 1.0)]
                p.poly(q if s < 0 else q[::-1], "hall_post")
            p.poly([(c[0] - d[0], c[1] - d[1], u - h), (b[0] - d[0], b[1] - d[1], u - h - 1.0), (b[0] + d[0], b[1] + d[1], u - h - 1.0), (c[0] + d[0], c[1] + d[1], u - h)], "hall_post")
    with S.part("rail of the ramp", sun=0, line=0.7) as p:
        path = [(*a, u) for a, _, u in way]
        for k, r in ((1.1, 0.055), (0.58, 0.032)):
            p.tube([(x, y, z + k) for x, y, z in path], r, "banner", 5)
        for x, y, z in path:
            p.box(x - 0.04, x + 0.04, y - 0.03, y + 0.03, z - 0.1, z + 1.1, "banner", skip="b")
        for (x, y, z), (a, b, c) in zip(path, path[1:]):
            if math.dist((x, y), (a, b)) > 2.4:
                q = ((x + a) / 2, (y + b) / 2, (z + c) / 2)
                p.box(q[0] - 0.04, q[0] + 0.04, q[1] - 0.03, q[1] + 0.03, q[2] - 0.1, q[2] + 1.1, "banner", skip="b")


ARM = 1.60                                                                 # how high the arm of the lamp post at the cut end of the ramp is


def cut_end():
    """Where the ramp ends now: cut off clean, three cells over the roof of the pipe and two beside it. The workers have put a lamp post there, behind the
    rail. Its arm reaches out over the edge: the light falls past the cut on to the roof of the pipe, which is the way in both directions."""
    x, z = 38, at(UPPER, 38)
    with S.part("light on the cut end of the ramp", sun=0) as p:
        p.poly([(x + 0.012, u, v) for u, v in ((-1.46, z - 0.94), (2.97, z - 0.94), (2.97, z - 0.14), (-1.46, z - 0.14))], "cistern_lit")
    with S.part("lamp post at the cut end of the ramp", sun=0) as p:
        u = at(UPPER, x - 0.1)
        p.box(x - 0.17, x - 0.04, 2.74, 2.87, u - 0.02, ARM + 0.08, "frame"); p.box(x - 0.30, x - 0.005, 2.62, 2.98, u - 0.06, u + 0.07, "frame")
        p.box(x - 0.17, x + 2.78, 2.76, 2.85, ARM, ARM + 0.08, "frame")
        lamp(p, x + 2.42, 2.8, ARM - 0.30, ARM, 0.72)
    with S.part("lamp at the cut end of the ramp, light in the air", sun=0) as p:
        p.mark([(x + 0.45, MID + 2.05), (x + 4.95, MID + 2.05), (x + 2.74, ARM - 0.42), (x + 2.10, ARM - 0.42)], 2.95, "hall_cone")
    with S.part("lamp at the cut end of the ramp, light", sun=0, floor=1) as p:
        lit_floor(p, 41.5, 0.55, MID + 2, 1.36, 1.5); lit_floor(p, 37.25, 0.9, MID, 1.3, 1.6)


def front_in_the_water(p, line, x0, x1, tiles=None):
    """The front of a floor that stands in the water: stained as high as the water has stood, and a course of tiles over it, from tiles[0] to tiles[1]."""
    r = random.Random(11)
    edge = lambda x: at(line, x) - RIM
    for top, mat, lift in ((WATER + 0.66, "cistern_stain", 0.006), (WATER + 0.26, "cistern_algae", 0.010)):
        xs = [x0 + (x1 - x0) * i / 120 for i in range(121)]
        xs = [x for x in xs if edge(x) > WATER - 0.02]
        up = [(x, min(top + 0.03 * math.sin(1.7 * x) + 0.02 * math.sin(4.3 * x + 1), edge(x))) for x in xs]
        p.mark([(xs[-1], WATER - 0.2), *up[::-1], (xs[0], WATER - 0.2)][::-1], F, mat, lift)
    if tiles:
        a, b, z, h, n = *tiles, PUMPS - 1.02, 0.45, round((tiles[1] - tiles[0]) / 0.5)
        gone = set(r.sample(range(2, n - 2), 2)); gone |= {min(gone) + 1}  # a few have fallen off
        w = (b - a) / n
        i = 0
        while i < n:
            j = i
            while j < n and (j in gone) == (i in gone):
                j += 1
            if i not in gone:
                p.mark(rect(a + w * i, a + w * j, z, z + h), F, "cistern_pillar", 0.012)
                for k in range(i + 1, j):
                    p.wire([(a + w * k, F - 0.014, z), (a + w * k, F - 0.014, z + h)], 0.4)
            i = j
