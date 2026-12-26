"""The old playhouse, cut open and seen from where the audience sits. REBUILD=1 art/place.sh theatre

Its grid is game/rooms/theatre_01.json (plan.py writes it). x and height are the cells of the room, height 0 is the alley on the left.
The way: from the alley through the dressing room on to the stage, across it to the hoist, back over the lighting bridge right in front of
the paper moon, out through the loft door, round over that door, and along the roof past the broken skylight to the house next door.
Three tones make every picture: near-black ceilings and foundations, one warm wall or the painted night sea, and the misty city in an opening.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cars
from parts import LATIN, _bow, crate, door, gantry, neon, plant, poster, runner, sag, smooth, stroke, tank, window, windows
from place_kit import RIM, Place, bend, circle, rect, rounded

S = Place("theatre", seed=41, palette="station")
S.wide(78)
S.mirror(-4, 82, -1, 26, deep=8.0)
S.doors(0, 78, 16)
S.dry(13, 21, 9.9, -8, 12); S.dry(21, 30, 14.9, -8, 12); S.dry(30, 45, 17.9, -8, 12); S.dry(49, 60, 17.9, -8, 12)
S.dry(60, 75, 15.9, -8, 12); S.dry(45, 49, 17.9, 4.6, 12); S.dry(71.7, 74.4, 19.3, 0.9, 3.2)
S.says["still"] = [[13, 23.6, 8.0, 10.1]]                                  # it rains on the leads, but nothing drips into the dressing room below them
F = -1.5                                                                    # the front of all floors
ALLEY, DRESS, STAGE, ROCK, LEADS, BRIDGE, EAVE, RIDGE, SHOP = 0, 1, 2, 3, 10, 11, 16, 18, 16
SUN = 0.80 / 0.92                                                          # how far to the right a ray of light comes from, for every cell of height
LOW = S.floor(-9, 66, 26)                                                  # the way on the ground, as far as the hoist
UP_L, UP_R = S.floor(21, 45, 0), S.floor(49, 96, 0)                        # the roof, left and right of the skylight
GALLERY = S.floor(15, 41, 17)                                              # from the chimney to the gap in the bridge
MOON = (42.9, 9.0, 10.4, 3.4)                                              # x, depth, height, radius
PLATE = 62.34                                                              # where the plate of the lift begins, in front and at the back: with the tip of her foot on it, it takes her
LAMP = (49.66, 19.15)                                                      # the mouth of the work lamp beside the skylight


def at(line, x):
    for (a, b), (c, d) in zip(line, line[1:]):
        if a <= x <= c and c > a:
            return b + (d - b) * (x - a) / (c - a)
    return line[-1][1] if x > line[-1][0] else line[0][1]


def piece(line, x0, x1):
    """A part of a line."""
    inner = [q for q in line if x0 < q[0] < x1]
    a = next((b + (d - b) * (x0 - u) / (c - u) for (u, b), (c, d) in zip(line, line[1:]) if u <= x0 < c), line[-1][1])
    e = next((b + (d - b) * (x1 - u) / (c - u) for (u, b), (c, d) in zip(line, line[1:]) if u < x1 <= c), line[-1][1])
    return [(x0, a)] + inner + [(x1, e)]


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


def half(q, a, b, c):
    """What of a shape lies on the side a * x + b * z >= c."""
    out = []
    for u, v in zip(q, q[1:] + q[:1]):
        i, j = a * u[0] + b * u[1] - c, a * v[0] + b * v[1] - c
        if i >= 0:
            out.append(u)
        if i * j < 0:
            out.append((u[0] + (v[0] - u[0]) * i / (i - j), u[1] + (v[1] - u[1]) * i / (i - j)))
    return out


def sunny(p, q, y, lift=0.02, wide=3.8):
    """The sun of a clear day falls through the hole in the roof: one sharp band across moon, waves and boards. What of it lies on this shape."""
    c = 41.0 - 0.30 * y - 0.42 * STAGE
    q = half(half([tuple(u) for u in q], 1, -0.42, c), -1, 0.42, -c - wide)
    if len(q) > 2:
        p.mark(q, y, "theatre_sun", lift)


def slanted(p, x, w, y, x0, x1, z0, z1, mat="hall_sun", lift=0.02):
    """A broad slanted band of light on a wall, from floor to ceiling. x: its left end at the foot of the wall."""
    q = cut([(x, z0), (x + w, z0), (x + w + SUN * (z1 - z0), z1), (x + SUN * (z1 - z0), z1)], x0, x1, z0, z1)
    if len(q) > 2:
        p.mark(q, y, mat, lift)


def lit_wall(p, x, y, z0, top, w, x0=-99, x1=99):
    """What a lamp close to a wall lays on it: an arch that opens towards the floor."""
    q = [(x + w * i / 12, top - (top - z0) * (i / 12) ** 2) for i in range(12, -13, -1)]
    q = [(min(max(a, x0), x1), b) for a, b in q]
    p.mark([q[-1]] + q[:-1], y, "hall_pool", 0.022)


def lit_floor(p, x, y, z, a=3.0, b=2.5, line=None, mat="hall_pool"):
    """And on the floor below it. line: the ground, where it is a slope."""
    h = (lambda u: at(line, u)) if line else (lambda u: z)
    p.poly([(x + a * math.cos(math.tau * i / 28), y + b * math.sin(math.tau * i / 28), h(x + a * math.cos(math.tau * i / 28)) + 0.012) for i in range(28)], mat)


def shine(p, x, y, z, foot, w=2.2, wide=5.6, mat="hall_cone"):
    """The light in the air under a lamp."""
    p.mark([(x - wide / 2, foot), (x + wide / 2, foot), (x + w / 2, z), (x - w / 2, z)], y, mat)


def pendant(p, x, y, z, top, r=0.55, mat="hall_teal"):
    """An enamel lamp on a rod."""
    p.lathe(x, y, [(r, z), (r * 0.92, z + 0.07), (r * 0.32, z + 0.34), (r * 0.24, z + 0.50), (0.05, z + 0.55)], mat, 18)
    p.lathe(x, y, [(r * 0.8, z - 0.035), (r * 0.8, z + 0.03)], "lamp", 18)
    p.box(x - 0.025, x + 0.025, y - 0.025, y + 0.025, z + 0.5, top, "frame")


def bulb(p, x, z, y, r=0.10):
    p.mark(circle(x, z, r, 10), y, "lamp", 0.02)


def shadow(p, x0, x1, y0, y1, z):
    """Where something stands on the floor."""
    n, cx, cy, a, b = 18, (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    p.poly([(cx + a * math.copysign(abs(math.cos(math.tau * i / n)) ** 0.6, math.cos(math.tau * i / n)), cy + b * math.copysign(abs(math.sin(math.tau * i / n)) ** 0.6, math.sin(math.tau * i / n)), z + 0.01) for i in range(n)], "hall_shade")


# ================================================================== the pieces every floor is made of
def red_line(p, line, drop=0.40, thick=0.17, y=F):
    """A stripe along the kerb. Only the street has one: in the house the reds belong to curtain, flag and signs."""
    p.mark([(x, z - drop) for x, z in line] + [(x, z - drop - thick) for x, z in line[::-1]], y, "stripe", 0.01)


def joists(line):
    """The ends of the joists that look out of a wooden beam: the front of the upper floor."""
    with S.part(f"joists from {line[0][0]:.0f}") as p:
        x = line[0][0] + 0.55
        while x < line[-1][0] - 0.3:
            z = at(line, x)
            p.box(x - 0.15, x + 0.15, F - 0.06, F, z - 0.62, z - 0.34, "wood", skip="k")
            x += 1.2


def channel(p, line, y, deep, step=0.8):
    """The front of the catwalk: a thin steel channel with rivets."""
    for a, b in ((0.13, 0.20), (deep - 0.07, deep)):
        p.extrude([(x, z - b) for x, z in line] + [(x, z - a) for x, z in line[::-1]], "xz", y - 0.07, y, "navy_edge", back=False)
    n = round((line[-1][0] - line[0][0]) / step)
    p.bolts([(x, at(line, x) - (deep + 0.13) / 2) for x in (line[0][0] + (line[-1][0] - line[0][0]) * (i + 0.5) / n for i in range(n))], y, 0.035, 0.5)


def gutter(line):
    """A plain gutter right below the pale rim of the roof, held by straps."""
    with S.part(f"gutter from {line[0][0]:.0f}") as p:
        p.extrude([(x, z - 0.50) for x, z in line] + [(x, z - 0.20) for x, z in line[::-1]], "xz", F - 0.17, F, "navy_edge")
        x = line[0][0] + 0.7
        while x < line[-1][0] - 0.2:
            z = at(line, x)
            p.box(x - 0.05, x + 0.05, F - 0.20, F, z - 0.58, z - 0.17, "navy", skip="k")
            x += 2.4


def brink(name, x, way, z, back):
    """The edge of a gap that one jumps over. All four in the house carry the same mark, as at the hoist: black and yellow bars under the pale rim,
    round the corner along the whole end, a yellow line on the floor from front to back, and a striped post. x: where the ground of the room ends, way: 1 the gap
    lies to the right, -1 to the left. The flat top ends exactly there, only its sloping rim (RIM) lies beyond."""
    u = lambda a: x - way * a                                              # so far from the edge
    r = lambda q: q if way > 0 else q[::-1]
    lo, hi = z - 0.42, z - RIM
    with S.part(f"{name}, bars", line=0, cast=0) as p:                     # no floor: the game draws floors in front of the hero as if they lay behind her, and the end of the roof is none
        p.mark([(u(-RIM), lo), (u(0.86), lo), (u(0.86), hi), (u(-RIM), hi)], F, "hall_cab", 0.008)
        for i in range(3):
            a = -0.02 + 0.31 * i
            p.mark([(u(a), lo), (u(a + 0.155), lo), (u(a + 0.27), hi), (u(a + 0.115), hi)], F, "ink", 0.014)
        e, far = u(-RIM - 0.008), min(back, 1.62); long = far - F           # the end that looks at the gap
        p.poly(r([(e, F, lo), (e, far, lo), (e, far, hi), (e, F, hi)]), "hall_cab")
        n = 5
        for i in range(n):
            a, w, k = F + long * (i + 0.30) / n, long / n / 2, 0.115
            p.poly(r([(e + way * 0.006, a + k, lo), (e + way * 0.006, a + k + w, lo), (e + way * 0.006, a + w, hi), (e + way * 0.006, a, hi)]), "ink")
    with S.part(f"{name}, line on the floor", floor=1, line=0, cast=0) as p:
        p.poly(r([(u(-RIM - 0.004), F, hi + 0.007), (u(-RIM - 0.004), far, hi + 0.007), (u(0), far, z + 0.010), (u(0), F + RIM, z + 0.010)]), "hall_cab")
        p.poly(r([(u(0.16), F + RIM, z + 0.010), (u(0), F + RIM, z + 0.010), (u(0), far, z + 0.010), (u(0.16), far, z + 0.010)]), "hall_cab")
    with S.part(f"{name}, post") as p:
        (a, b), n, h = sorted((u(0.02), u(0.24))), 5, 1.22
        for i in range(n):
            p.box(a, b, 1.40, 1.62, z + h * i / n, z + h * (i + 1) / n, "ink" if i % 2 else "hall_cab", skip="b" if i == n - 1 else "tb")
        if back > 2:                                                       # behind the post a low dark curb hides the rest of the edge: it runs away from the viewer, and one would not know which end of it counts
            a, b = sorted((u(-RIM - 0.01), u(0.24)))
            p.box(a, b, 1.62, back, hi - 0.01, z + 0.62, "navy", skip="kb")


def caged_bulb(p, x, y, z, k=1.0):
    """The bare bulb in a cage that burns on an empty stage."""
    p.lathe(x, y, [(0.09 * k, z), (0.09 * k, z + 0.10 * k)], "frame", 10); p.lathe(x, y, [(0.06 * k, z + 0.10 * k), (0.15 * k, z + 0.22 * k), (0.17 * k, z + 0.34 * k), (0.12 * k, z + 0.46 * k), (0.03 * k, z + 0.52 * k)], "lamp", 14)
    for a in (-1.0, -0.36, 0.36, 1.0):
        p.wire([(x + 0.24 * k * a * math.sin(math.pi * i / 8), y - 0.22 * k * math.sin(math.pi * i / 8) * (1.05 - abs(a)), z + 0.08 * k + 0.56 * k * i / 8) for i in range(9)], 0.7)
    p.wire([(x - 0.24 * k, y - 0.05, z + 0.36 * k), (x + 0.24 * k, y - 0.05, z + 0.36 * k)], 0.7)


def downpipe(x, y, top, foot, step=3.0, r=0.10):
    with S.part(f"downpipe at {x:.0f}") as p:
        p.cyl((x, y, foot), (x, y, top), r, "navy_edge", 12)
        z = foot + 1.0
        while z < top - 0.4:
            p.lathe(x, y, [(r + 0.04, z), (r + 0.04, z + 0.12)], "navy", 12); z += step


def turn_back(p, way, y, w=0.42, mat="hall_red"):
    """An arrow that goes round a corner."""
    stroke(p, way, w, y, mat)
    e, f = way[-1], way[-2]
    d, k = ((e[0] - f[0]) / math.dist(e, f), (e[1] - f[1]) / math.dist(e, f)), 2.0 * w
    p.mark([(e[0] - d[1] * k, e[1] + d[0] * k), (e[0] + d[0] * 1.6 * k, e[1] + d[1] * 1.6 * k), (e[0] + d[1] * k, e[1] - d[0] * k)], y, mat)


ABC = dict(LATIN, N=(((.08, 0), (.08, .95)), ((.62, 0), (.62, .95)), ((.10, .90), (.60, .05))), L=(((.10, .95), (.10, .06), (.58, .06)),),                  # two that were missing
           O=(_bow(.38, .50, .31, .45, 80, 275, 20), _bow(.38, .50, .31, .45, 265, 460, 20)),            # both without a nick
           U=(((.08, .95),) + _bow(.36, .30, .28, .25, 180, 360) + ((.64, .95),),),
           **{"3": (_bow(.33, .71, .27, .24, 150, -90), _bow(.34, .27, .31, .23, 90, -150))})


def letters(p, what, x, z, k, y, mat, w=0.15, gap=0.22):
    """Upright letters in a row, k high, x is their middle."""
    a = x - letters_long(what, k, gap) / 2
    for c in what:
        for s in ABC.get(c, ()):
            stroke(p, [(a + u * k, z + v * k) for u, v in s], w * k, y, mat)
        a += ((max(u for s in ABC[c] for u, _ in s) if c != " " else 0.3) + gap) * k


def text(name, what, x, z, k, y, mat, w=0.17, when=0):
    """Writing that stays readable both ways round."""
    with S.part(name, reads=1, when=when) as p:
        letters(p, what, x, z, k, y, mat, w)


def lit_sign(name, x, y, z, top, up, down, up_way, down_way, w=4.0, h=1.15, cords=True):
    """A sign in a gilded frame that hangs over the way. up: what it says to somebody who goes up, down: to somebody who comes down
    (None: the turned room has no such sign). up_way, down_way: its arrow, as a path in cells from the middle of the arrow's field."""
    m = z + h / 2
    with S.part(name, when=0 if down else 1) as p:
        p.box(x - w / 2, x + w / 2, y, y + 0.2, z, z + h, "theatre_gold"); p.mark(rect(x - w / 2 + 0.09, x + w / 2 - 0.09, z + 0.09, z + h - 0.09), y, "neon_box", 0.012)
        if cords:
            for s in (-1, 1):
                p.box(x + s * w * 0.38 - 0.025, x + s * w * 0.38 + 0.025, y + 0.07, y + 0.12, z + h, top, "frame")
    for when, what, way in ((1, up, up_way), (2, down, down_way))[:2 if down else 1]:
        if way is None:                                                    # only a name: here it is
            text(f"{name}, words {when}", what, x, z + 0.30, 0.56, y - 0.02, "neon_c", 0.145, when)
            continue
        s = 1 if way[-1][0] >= way[0][0] else -1
        long = letters_long(what, 0.56)
        with S.part(f"{name}, arrow {when}", when=when) as p:
            c = x + s * (w / 2 - 0.80)
            turn_back(p, [(c + a, m + b) for a, b in way], y - 0.02, 0.13, "neon_c")
        text(f"{name}, words {when}", what, x + s * (w / 2 - 1.58 - long / 2), z + 0.30, 0.56, y - 0.02, "neon_c", 0.145, when)


def letters_long(what, k, gap=0.22):
    wide = lambda c: max(u for s in ABC[c] for u, _ in s) if c != " " else 0.3
    return sum(wide(c) for c in what) * k + gap * k * (len(what) - 1)


def jump_board(name, x, z, w, h, y, post, foot, k):
    """Only in the turned room: a board on an arm that reaches out over the hole, with an arrow straight down. post, foot: where it stands. k: how fat the arrow is."""
    s, top = 1 if x > post else -1, z + h + 0.30
    with S.part(name, when=2) as p:
        p.box(post - 0.07, post + 0.07, y + 0.02, y + 0.16, foot, top + 0.16, "frame"); p.box(post - 0.17, post + 0.17, y - 0.06, y + 0.24, foot, foot + 0.07, "frame", skip="b")
        a, b = sorted((post, x + s * w * 0.46))
        p.box(a, b, y + 0.05, y + 0.13, top, top + 0.09, "frame")
        p.extrude([(post, top - 0.62), (post, top - 0.48), (post + s * 0.62, top), (post + s * 0.76, top)], "xz", y + 0.06, y + 0.12, "frame")
        for u in (-0.32, 0.32):
            p.box(x + u * w - 0.022, x + u * w + 0.022, y + 0.07, y + 0.11, z + h, top, "frame")
        p.box(x - w / 2, x + w / 2, y, y + 0.18, z, z + h, "theatre_gold"); p.mark(rect(x - w / 2 + 0.09, x + w / 2 - 0.09, z + 0.09, z + h - 0.09), y, "neon_box", 0.012)
    with S.part(name + ", arrow", when=2) as p:
        turn_back(p, [(x, z + h - 0.26), (x, z + 0.24 + 3.2 * k)], y - 0.02, k, "neon_b")


RIGHT, LEFT = ((-0.42, 0), (0.12, 0)), ((0.42, 0), (-0.12, 0))
UPWARDS, DOWNWARDS = ((0, -0.34), (0, 0.10)), ((0, 0.34), (0, -0.10))


# ================================================================== the alley
def alley():
    with S.part("alley", floor=1) as p:
        p.ground(piece(LOW, -9, 15), F, 5.4, top="asphalt")
        p.box(-9, 13, 5.4, 8.6, -0.4, 0, "asphalt", skip="fklr")
        p.chips(-8, 12.4, -RIM, F, "edge", 0.8)
        red_line(p, [(2.4, 0), (15, 0)])
        for r in (0.6, 0.48):                                              # a manhole
            p.wire([(1.6 + r * math.cos(math.tau * i / 26), 2.6 + 0.9 * r * math.sin(math.tau * i / 26), 0.006) for i in range(27)], 0.55)
        for q in ([(1.4, -0.5), (2.3, 0.2), (2.6, 1.0)], [(11.2, 2.0), (11.9, 2.9), (11.7, 4.0)]):
            p.wire([(a, b, 0.006) for a, b in q], 0.45)
    with S.part("below the alley") as p:
        p.box(-9, 31, F + 0.20, 5, -9, -0.80, "under", skip="tb")
        for x in (-7.4, -1.4, 4.6, 10.6, 16.6, 22.6, 28.6):
            p.box(x, x + 1.05, F + 0.05, F + 0.20, -9, at(LOW, x) - 0.80, "under", skip="tbk")
        for _ in range(12):
            u = S.rng.uniform(-8, 30)
            p.drip(u, -0.84, F + 0.20, S.rng.uniform(0.4, 1.7), "under_drip")
        p.extrude([(15, -0.85), (31, -0.85)] + [(x, z - 0.80) for x, z in piece(LOW, 15, 31)[::-1]], "xz", F + 0.20, 5, "under", back=False, sides=["", "under"] + [""] * 4)
    y = 8.6
    with S.part("wall of the alley") as p:
        p.box(-9, 13, y, y + 0.35, 0, 2.7, "brick"); p.box(-9, 13, y - 0.08, y + 0.43, 2.7, 2.86, "stone"); p.box(-9, 13, y - 0.05, y, 0, 0.35, "stone", skip="k")
        for x in (-5.2, 1.2, 7.4):
            p.box(x - 0.3, x + 0.3, y - 0.12, y, 0, 2.7, "brick", skip="ktb")
        for i, x in enumerate((2.0, 3.35, 4.7)):                           # the same night, again and again
            bill(p, x, 0.75, 1.15, 1.62, y)
        for x, h in ((-3.0, 0.9), (0.4, 0.6), (9.6, 1.0), (11.4, 0.7)):
            p.drip(x, 2.7, y, h, "brick_drip")
    with S.part("house on the alley") as p:                                # it closes the picture on the left
        p.box(-12, -1.6, 9.6, 16, 0, 12.5, "plaster"); p.box(-12, -1.4, 9.44, 16.1, 12.5, 12.8, "stone"); p.box(-12, -1.55, 9.52, 9.6, 6.6, 6.76, "stone", skip="k")
        windows(p, S, (-7.4, -4.2), (3.7, 7.9), 1.6, 1.8, 9.6, 0.5, 0.5)
        p.drip(-2.2, 12.5, 9.6, 1.6, "plaster_drip"); p.drip(-2.0, 6.6, 9.6, 0.8, "plaster_drip")
    with S.part("things in the alley") as p:
        for x, z, w, h, m in ((9.9, 0, 1.0, 0.8, "wood"), (10.2, 0.8, 0.8, 0.6, "wood")):
            crate(p, x, 5.6, z, w, h, 0.8, m)
        p.cyl((-0.4, 6.6, 0), (-0.4, 6.6, 1.0), 0.34, "unit", 18); p.cyl((-0.4, 6.6, 1.0), (-0.4, 6.6, 1.08), 0.38, "frame", 18)
        p.box(0.4, 1.3, 6.2, 7.0, 0, 0.75, "unit_dark")
    cars.van(S, "costume van", 5, 10, 0, "hall_cream", "theatre_velvet")
    with S.part("moon on the van") as p:                                   # the sign of the house
        crescent(p, 6.45, 1.95, 0.42, 0.2, "theatre_gold", 0.02)


def bill(p, x, z, w, h, y):
    """A bill for tonight: the moon over the sea."""
    p.mark(rect(x, x + w, z, z + h), y, "theatre_hill"); p.mark(circle(x + w * 0.56, z + h * 0.62, w * 0.30, 22), y, "cloth", 0.012)
    p.mark([(x, z + h * 0.30)] + [(x + w * i / 8, z + h * (0.34 + 0.05 * (i % 2))) for i in range(9)] + [(x + w, z), (x, z)], y, "banner", 0.016)
    for i in range(2):
        p.wire([(x + w * 0.14, y - 0.022, z + h * (0.19 - 0.08 * i)), (x + w * (0.84 - 0.2 * i), y - 0.022, z + h * (0.19 - 0.08 * i))], 0.5)


def torn_bill(p, x, z, w, h, y):
    """The same bill, larger, and somebody or the wind has torn it: a corner is gone, a strip hangs down."""
    top = [(x + w, z + h * 0.52), (x + w * 0.90, z + h * 0.60), (x + w * 0.93, z + h * 0.70), (x + w * 0.76, z + h * 0.76), (x + w * 0.79, z + h * 0.88), (x + w * 0.62, z + h * 0.92), (x + w * 0.60, z + h)]
    moon = [(x + w * 0.48 + w * 0.31 * math.cos(math.tau * i / 28), z + h * 0.60 + w * 0.31 * math.sin(math.tau * i / 28)) for i in range(28)]
    p.mark(rect(x - 0.05, x + w + 0.06, z - 0.04, z + h + 0.05), y, "sill", 0.012)                       # what hung there before it
    p.mark([(x, z), (x + w, z)] + top + [(x, z + h)], y, "theatre_hill", 0.022); p.mark(moon, y, "cloth", 0.030)
    p.mark([(x, z + h * 0.30)] + [(x + w * i / 8, z + h * (0.33 + 0.05 * (i % 2))) for i in range(9)] + [(x + w, z), (x, z)], y, "banner", 0.036)
    for i in range(2):
        p.wire([(x + w * 0.14, y - 0.044, z + h * (0.19 - 0.08 * i)), (x + w * (0.84 - 0.2 * i), y - 0.044, z + h * (0.19 - 0.08 * i))], 0.5)
    q = [(x + w * 0.76, z + h * 0.76), (x + w * 0.93, z + h * 0.70), (x + w * 1.10, z + h * 0.44), (x + w * 1.02, z + h * 0.40), (x + w * 0.98, z + h * 0.46)]
    p.mark(q, y, "bone", 0.05)                                             # the torn corner hangs over and shows its back


def crescent(p, x, z, r, y, mat, lift=0.006, a0=52, bite=0.80, off=0.42, n=22):
    """A young moon, open to the right."""
    big = [(x + r * math.cos(math.radians(a0 + (360 - 2 * a0) * i / n)), z + r * math.sin(math.radians(a0 + (360 - 2 * a0) * i / n))) for i in range(n + 1)]
    q = r * bite
    a, b = big[-1], big[0]
    c = x + off * r + (r * 0.10)
    t0, t1 = math.atan2(a[1] - z, a[0] - c), math.atan2(b[1] - z, b[0] - c)
    k = math.hypot(a[0] - c, a[1] - z)
    if t0 > 0:
        t0 -= math.tau
    small = [(c + k * math.cos(t0 - (math.tau - (t1 - t0) if False else (t0 - t1 + math.tau) % math.tau) * i / n), z + k * math.sin(t0 - ((t0 - t1 + math.tau) % math.tau) * i / n)) for i in range(1, n)]
    p.mark(big + small, y, mat, lift)


def outer_wall():
    """The wall of the playhouse towards the alley, with the stage door in it. The chimney stands on it."""
    x0, x1 = 13, 15
    with S.part("outer wall") as p:
        p.box(x0, x1, F, 2.7, 4, 9.0, "brick", bottom="hall_dark", skip="t"); p.box(x0, x1, 2.7, 12, 0, LEADS + 0.9, "brick")
        p.box(x0 - 0.1, x1 + 0.1, 1.7, 12, LEADS + 0.9, LEADS + 1.1, "stone")
        p.box(x0, x1, F - 0.02, F, 4.0, 4.34, "stone", skip="k")
        p.crack(13.6, 7.0, F, 0.8); p.mark(p.blot(14.45, 6.0, 0.5, 0.8, 18), F, "brick_flake")
    with S.part("top of the chimney") as p:
        p.box(x0 - 0.14, x1 + 0.14, F - 0.14, 1.84, 24.4, 25, "stone")
        for x, y in ((13.5, 0.1), (14.4, 0.1)):
            p.lathe(x, y, [(0.27, 25), (0.23, 25.7), (0.30, 25.75), (0.30, 25.9)], "pot", 14)
    with S.part("chimney, what throws its shadow", draw=0) as p:           # all in one piece: between the bands and the fronts a hair of sun came through
        p.box(x0 + 0.02, x1 - 0.02, F + 0.02, 1.68, 8.8, 24.6, "brick")
    with S.part("chimney, its sides", floor=2, line=0) as p:               # they run through behind the bands, and only their back edges get a line, below
        p.box(x0, x1, F, 1.7, 9.2, 24.4, "brick", skip="fktb"); p.box(x0, x1, 1.7, 2.7, 9.2, LEADS + 0.9, "brick", skip="fktb")
    with S.part("chimney", floor=2) as p:                                  # she presses against it on the leads and on the air shaft: floor=2, so all of it stands behind her, its front too
        # Nothing of it that faces up or down reaches from before her to behind her: a hair of it would show through its front.
        for x in (x0, x1):
            p.wire([(x, 1.7, LEADS + 0.9), (x, 1.7, 24.4)], 1.0)
        for z0, z1 in ((9.2, 15.4), (15.6, 20.0), (20.2, 24.4)):
            p.poly([(x0, F, z0), (x1, F, z0), (x1, F, z1), (x0, F, z1)], "brick")
        for z, end, y0, y1 in ((9.0, x1, 12, None), (15.4, x1 + 0.06, 1.76, 1.76), (20.0, x1 + 0.06, 1.76, 1.76)):      # bands of stone. The lowest hides where the wall ends and the chimney begins
            p.box(x0 - 0.06, end, F - 0.06, F, z, z + 0.2, "stone", skip="klrt")
            p.poly([(x0 - 0.06, y0, z), (x0 - 0.06, F - 0.06, z), (x0 - 0.06, F - 0.06, z + 0.2), (x0 - 0.06, y0, z + 0.2)], "stone")
            if y1:
                p.poly([(end, F - 0.06, z), (end, y1, z), (end, y1, z + 0.2), (end, F - 0.06, z + 0.2)], "stone")
        for x, z, h in ((13.4, 24.4, 1.9), (14.6, 24.4, 1.2), (13.3, 13.0, 1.7), (14.5, 13.0, 1.1), (14.7, 13.0, 2.4)):
            p.drip(x, z, F, h, "brick_drip")
        p.mark(p.blot(13.6, 21.6, 0.5, 0.9, 18), F, "brick_flake"); p.crack(13.8, 18.6, F, 0.9)
    with S.part("stage door") as p:                                        # its leaf stands open against the wall, a lamp hangs over it
        p.box(x0 - 0.10, x0, 2.75, 5.0, 0.05, 3.5, "hall_teal", skip="r"); p.box(x0 - 0.12, x0 - 0.10, 3.3, 4.4, 1.9, 3.0, "pane_dim", skip="r")
        p.box(x0 - 0.12, x0 + 0.06, 2.62, 2.76, 0, 4.0, "stone", skip="b")
        p.box(x0, x1, 2.62, 2.7, 0, 0.5, "hall_teal", skip="kb"); p.box(x0, x1, 2.58, 2.7, 0.5, 0.58, "stone", skip="kb")
        bill(p, 13.36, 0.95, 1.2, 1.75, 2.7); p.box(13.3, 14.62, 2.66, 2.7, 2.70, 2.78, "wood", skip="k")
        p.extrude([(x0, 4.55), (x0 - 1.5, 4.20), (x0 - 1.5, 4.06), (x0, 4.06)], "xz", F + 0.1, 3.0, "theatre_velvet", side="theatre_velvet", sides=["theatre_velvet", "theatre_gold", "lamp", "theatre_velvet"])
        for z in (4.9,):
            p.tube([(x0, F + 0.35, z + 0.9), (x0 - 1.45, F + 0.2, 4.2)], 0.03, "frame", 6); p.tube([(x0, 2.7, z + 0.9), (x0 - 1.45, 2.85, 4.2)], 0.03, "frame", 6)
    with S.part("stage door, light", sun=0, floor=1) as p:
        lit_floor(p, 12.4, 0.8, 0, 2.6, 2.4)
    with S.part("stage door, light in the air", sun=0) as p:
        shine(p, 12.2, 1.0, 4.06, 0, 1.5, 4.2)
    neon(S, "moon in neon", "ムーン", 12.15, F - 0.30, 9.0, 0.92, "neon_c", arm=13, deep=0.30)


# ================================================================== the dressing room
def dressing_room():
    y, x1 = 7.0, 29.0
    with S.part("dressing room floor", floor=1) as p:
        p.ground(piece(LOW, 15, 31), F, 3.0, top="hall_floor", ramp="hall_floor", smooth=True)
        p.box(18, 28, 3.0, y, DRESS - 0.3, DRESS, "hall_floor", skip="fklr")
        p.poly([(15, 3.0, 0), (18, 3.0, 1), (18, y, 1), (15, y, 0)], "hall_floor"); p.poly([(28, 3.0, 1), (31, 3.0, 2), (31, y, 2), (28, y, 1)], "hall_floor")
        p.chips(18.4, 27.6, DRESS - RIM, F, "edge", 0.7, seams=False)
        for yy in (0.6, 2.6, 4.6):                                          # boards
            p.wire([(18, yy, 1.004), (28, yy, 1.004)], 0.32)
        for a, za, b, zb in ((15.02, 0, 15.3, 0.1), (30.7, 1.9, 30.98, 2)):
            p.poly([(a, F + 0.14, za + 0.008), (b, F + 0.14, zb + 0.008), (b, 3, zb + 0.008), (a, 3, za + 0.008)], "frame")
    with S.part("dressing room wall") as p:
        p.box(15, 31, y, y + 0.35, 0, 10, "plaster", skip="tb"); p.box(15, 31, y - 0.06, y, 0, 2.55, "hall_teal", skip="kb", top="stone")
        for x in range(16, 31, 2):
            p.wire([(x, y - 0.07, 0), (x, y - 0.07, 2.5)], 0.35)
        p.drip(16.1, 9.0, y, 1.3, "plaster_drip"); p.drip(28.2, 9.4, y, 1.7, "plaster_drip"); p.crack(27.0, 8.2, y, 0.8); p.mark(p.blot(16.3, 5.2, 0.6, 0.9, 18), y, "plaster_flake")
    with S.part("over the dressing room") as p:
        p.box(15.02, 29, F + 0.04, y, 8.9, 9.2, "hall_dark", skip="tl"); p.extrude([(23.6, 9.2), (29, 9.2), (29, 10.12), (27, 10.12), (24, 9.12)], "xz", F + 0.06, y, "lab_deep", back=False)
        for x in (18.6, 22.6, 26.6):
            p.box(x - 0.2, x + 0.2, F + 0.3, y, 8.45, 8.9, "hall_dark", skip="t")
    with S.part("light in the dressing room", sun=0) as p:
        slanted(p, 15.6, 3.2, y, 15, x1, 2.55, 8.45); slanted(p, 19.8, 0.7, y, 15, x1, 2.55, 8.45)
        lit_wall(p, 22.9, y, 2.55, 7.6, 5.2, 15, x1)
    mirrors(y)
    masks(y)
    with S.part("costumes") as p:
        rail(p, 15.9, 18.3, 5.6, at(LOW, 16.0), ("coat", "dress", "robe"), ("theatre_velvet", "cloth_c", "cloth_b"))
        rail(p, 25.0, 28.0, 4.9, DRESS, ("robe", "dress", "coat", "robe"), ("cloth_b", "theatre_gold", "theatre_velvet", "cloth"))
    with S.part("lamps in the dressing room", sun=0) as p:
        for x in (16.6,):
            pendant(p, x, 2.4, 6.3, 8.9)
    with S.part("lamps in the dressing room, pools", sun=0, floor=1) as p:
        lit_floor(p, 22.2, 2.4, DRESS, 3.6, 2.0); lit_floor(p, 16.6, 1.2, 0, 1.5, 2.2, LOW)
    with S.part("lamps in the dressing room, light", sun=0) as p:
        shine(p, 16.6, 2.4, 6.3, 0.6, 0.9, 3.8)
    lit_sign("sign in the dressing room", 26.7, 2.0, 5.35, 8.9, "ACT 1", "OUT", RIGHT, LEFT)


def mirrors(y):
    """Three mirrors with bulbs all round, a long table, chairs."""
    with S.part("mirrors") as p:
        p.box(19.0, 25.0, y - 1.15, y - 0.06, 1.86, 2.02, "wood", bottom="wood_dark")
        for x in (19.1, 21.9, 24.7):
            p.box(x, x + 0.2, y - 1.05, y - 0.1, 1, 1.86, "wood_dark")
        for i in range(3):
            a, b, c, d = 19.25 + 1.92 * i, 20.95 + 1.92 * i, 2.35, 4.95
            p.box(a, b, y - 0.22, y - 0.06, c, d, "frame"); p.mark(rect(a + 0.26, b - 0.26, c + 0.24, d - 0.26), y - 0.22, "lab_win", 0.01)
            p.mark(cut([(a + 0.3, c + 0.24), (a + 0.75, c + 0.24), (a + 1.9, d), (a + 1.45, d)], a + 0.26, b - 0.26, c + 0.24, d - 0.26), y - 0.22, "lab_win_light", 0.016)
            for k in range(6):
                for u in (a + 0.13, b - 0.13):
                    bulb(p, u, c + 0.24 + (d - c - 0.40) * k / 5, y - 0.22)
            for k in range(1, 4):
                bulb(p, a + 0.13 + (b - a - 0.26) * k / 4, d - 0.16, y - 0.22)
    with S.part("on the table") as p:
        r = S.rng
        for x, h, w, m in ((19.5, 0.34, 0.12, "banner"), (19.8, 0.22, 0.16, "cloth"), (21.05, 0.40, 0.10, "cloth_b"), (21.3, 0.24, 0.16, "theatre_gold"), (22.9, 0.30, 0.13, "cloth"), (23.2, 0.42, 0.10, "banner"), (24.5, 0.26, 0.17, "cloth_c")):
            p.cyl((x, y - 0.7, 2.02), (x, y - 0.7, 2.02 + h), w * 0.75, m, 12)
        head(p, 22.1, y - 0.75, 2.02, 1.25)                                # a head for a wig
        for x in (20.2, 23.9):                                             # chairs, one pushed back
            q = y - 1.75
            p.box(x - 0.36, x + 0.36, q - 0.36, q + 0.36, 1.52, 1.62, "wood")
            for s in (-0.3, 0.24):
                for t in (-0.3, 0.24):
                    p.box(x + s, x + s + 0.07, q + t, q + t + 0.07, 1, 1.52, "wood")
            p.box(x - 0.36, x + 0.36, q - 0.40, q - 0.33, 2.02, 2.42, "wood"); p.box(x - 0.34, x - 0.27, q - 0.40, q - 0.33, 1.6, 2.42, "wood"); p.box(x + 0.27, x + 0.34, q - 0.40, q - 0.33, 1.6, 2.42, "wood")
    with S.part("on the table, shadows", sun=0, floor=1) as p:
        shadow(p, 18.9, 25.1, y - 1.5, y - 0.1, DRESS)


def head(p, x, y, z, k=1.0, mat="bone"):
    p.lathe(x, y, [(0.13 * k, z), (0.10 * k, z + 0.10 * k), (0.07 * k, z + 0.16 * k), (0.15 * k, z + 0.24 * k), (0.19 * k, z + 0.38 * k), (0.16 * k, z + 0.52 * k), (0.02, z + 0.58 * k)], mat, 16)


def garment(p, kind, x, y, z, w, h, mat):
    """Something on a hanger. x: its middle, z: the rail."""
    q = {"coat": [(0.0, -0.06), (0.22, -0.10), (0.50, -0.22), (0.62, -0.78), (0.44, -0.80), (0.40, -0.45), (0.46, -1.0), (-0.46, -1.0), (-0.40, -0.45), (-0.44, -0.80), (-0.62, -0.78), (-0.50, -0.22), (-0.22, -0.10)],
         "dress": [(0.0, -0.10), (0.20, -0.07), (0.28, -0.18), (0.20, -0.42), (0.58, -0.98), (0.30, -1.0), (0.10, -0.97), (-0.12, -1.0), (-0.34, -0.97), (-0.58, -0.98), (-0.20, -0.42), (-0.28, -0.18), (-0.20, -0.07)],
         "robe": [(0.0, -0.09), (0.30, -0.10), (0.72, -0.16), (0.74, -0.62), (0.40, -0.60), (0.38, -1.0), (-0.38, -1.0), (-0.40, -0.60), (-0.74, -0.62), (-0.72, -0.16), (-0.30, -0.10)]}[kind]
    p.extrude([(x + a * w, z + b * h) for a, b in q], "xz", y - 0.04, y + 0.04, mat)
    p.wire([(x, y - 0.05, z - 0.09 * h), (x + 0.04 * w, y - 0.05, z - 0.97 * h)], 0.5)
    if kind == "robe":
        p.mark([(x - 0.39 * w, z - 0.46 * h), (x + 0.39 * w, z - 0.46 * h), (x + 0.39 * w, z - 0.56 * h), (x - 0.39 * w, z - 0.56 * h)], y - 0.04, "theatre_gold" if mat != "theatre_gold" else "banner", 0.008)
    p.wire([(x, y, z - 0.09 * h), (x, y, z + 0.04)], 0.7)


def rail(p, x0, x1, y, z, kinds, mats):
    """A rail with costumes, on wheels."""
    top = z + 2.55
    p.tube([(x0, y, top), (x1, y, top)], 0.05, "rail", 8)
    for x in (x0 + 0.05, x1 - 0.05):
        p.box(x - 0.04, x + 0.04, y - 0.04, y + 0.04, z + 0.2, top, "rail"); p.box(x - 0.05, x + 0.05, y - 0.45, y + 0.45, z + 0.14, z + 0.22, "rail")
        for t in (-0.38, 0.38):
            p.cyl((x - 0.05, y + t, z + 0.08), (x + 0.05, y + t, z + 0.08), 0.08, "frame", 10)
    n = len(kinds)
    for i, (k, m) in enumerate(zip(kinds, mats)):
        garment(p, k, x0 + 0.45 + (x1 - x0 - 0.9) * i / max(1, n - 1), y - 0.03 * i, top, 0.80, 2.0 if k != "coat" else 1.7, m)


def masks(y):
    """Giant masks for the stage, on hooks: one that laughs, a fox, one that weeps."""
    z = 6.75
    with S.part("masks") as p:
        for c, mat, s in ((18.75, "theatre_gold", 1), (23.95, "cloth_b", -1)):
            q = [(-0.88, 0.80), (-0.5, 0.98), (0, 1.03), (0.5, 0.98), (0.88, 0.80), (0.92, 0.10), (0.66, -0.62), (0.30, -1.02), (0, -1.12), (-0.30, -1.02), (-0.66, -0.62), (-0.92, 0.10)]
            p.extrude([(c + a, z + b) for a, b in smooth(q, 3, True)[:-1]], "xz", y - 0.34, y - 0.04, mat)
            for t in (-1, 1):                                              # eyes, brows, mouth
                e = [(c + t * (0.40 + 0.24 * math.cos(math.radians(g))), z + 0.22 + 0.17 * math.sin(math.radians(g)) * s) for g in range(0, 181, 20)]
                p.mark(e, y - 0.34, "frame", 0.01)
                stroke(p, [(c + t * 0.14, z + 0.52 + 0.10 * (s < 0)), (c + t * 0.42, z + 0.66), (c + t * 0.68, z + 0.52 + 0.06 * s)], 0.08, y - 0.35, "frame")
            m = [(-0.46, -0.24), (0, -0.34), (0.46, -0.24), (0.30, -0.62), (0, -0.76), (-0.30, -0.62)] if s > 0 else [(-0.42, -0.70), (-0.28, -0.40), (0, -0.28), (0.28, -0.40), (0.42, -0.70), (0, -0.50)]
            p.mark([(c + a, z + b) for a, b in m], y - 0.34, "frame", 0.01)
            p.mark([(c - 0.10, z + 0.20), (c + 0.10, z + 0.20), (c + 0.16, z - 0.12), (c - 0.16, z - 0.12)], y - 0.34, "sill" if s < 0 else "hall_cab", 0.008)
        c, z = 21.35, 6.85                                                 # the fox
        q = [(-1.12, 1.42), (-0.62, 0.92), (0, 0.78), (0.62, 0.92), (1.12, 1.42), (1.10, 0.52), (0.92, 0.0), (0.42, -0.66), (0.20, -1.14), (0, -1.24), (-0.20, -1.14), (-0.42, -0.66), (-0.92, 0.0), (-1.10, 0.52)]
        p.extrude([(c + a, z + b) for a, b in q], "xz", y - 0.42, y - 0.04, "bone")
        for t in (-1, 1):
            p.mark([(c + t * a, z + b) for a, b in ((1.00, 1.18), (0.98, 0.72), (0.72, 0.84))], y - 0.42, "banner", 0.01)
            p.mark([(c + t * a, z + b) for a, b in ((0.22, 0.02), (0.50, 0.22), (0.86, 0.36), (0.66, 0.06), (0.42, -0.04))], y - 0.42, "frame", 0.01)
            p.mark([(c + t * a, z + b) for a, b in ((0.20, 0.36), (0.44, 0.62), (0.50, 0.50))], y - 0.42, "banner", 0.01)
            for k in range(2):
                stroke(p, [(c + t * 0.36, z - 0.52 + 0.17 * k), (c + t * 0.74, z - 0.24 + 0.17 * k)], 0.05, y - 0.43, "banner")
        p.mark([(c - 0.13, z - 0.90), (c + 0.13, z - 0.90), (c, z - 1.10)], y - 0.42, "frame", 0.01); p.mark(circle(c, z + 0.48, 0.11, 14), y - 0.42, "banner", 0.01)


# ================================================================== the stage house: walls, floor, ceiling
def stage_house():
    with S.part("wall beside the stage") as p:                             # cut through, with the way on below it
        p.box(29, 31, F, 3.0, 6, 10, "brick", skip="t", bottom="hall_dark"); p.box(29, 31, 3.0, 12.4, 0, 10, "brick", front="plaster", left="plaster", right="wood_dark", skip="t")
        p.box(29.6, 31, 3.0, 12.4, 10, 17, "wood_dark", skip="t")
        p.box(28.94, 31.06, F - 0.03, F, 6, 6.34, "stone", skip="k")
        p.drip(29.5, 9.9, F, 1.4, "brick_drip"); p.crack(30.4, 8.6, F, 0.7)
    with S.part("stage", floor=1) as p:
        p.ground(piece(LOW, 31, 48), F, 12, top="theatre_board", side="wood_dark", lip="wood_lip")
        p.ground([(56, STAGE), (PLATE - 0.06, STAGE)], F, 12, top="theatre_board", side="wood_dark", lip="wood_lip")
        p.box(47.2, 56.8, F + 0.36, 2.5, 0.9, STAGE - 0.30, "under", skip="tblrk")                         # the dark under the painted rock. Higher up it would cover the pale edge beside it
        p.box(48, 56, 2.6, 12, 1.5, STAGE, "theatre_board", skip="fklrb"); p.box(PLATE - 0.06, 66, 3.2, 12, 1.5, STAGE, "theatre_board", skip="klrb", front="lab_deep")
        for i in range(1, 29):                                             # boards that run away from the viewer
            x = 31 + 1.22 * i
            if x < 47.8 or 56.2 < x < 61.8:
                p.wire([(x, F + RIM, STAGE + 0.004), (x, 12, STAGE + 0.004)], 0.32)
        for x, y in ((33.8, 1.2), (38.9, 3.0), (43.0, 0.6), (45.8, 2.2), (58.4, 1.0), (60.4, 2.8)):
            p.wire([(x - 0.61, y, STAGE + 0.004), (x + 0.61, y, STAGE + 0.004)], 0.32)
    with S.part("front of the stage") as p:
        p.box(31, 66, F + 0.12, 5, -9, STAGE - 0.80, "under", skip="tb")
        for i in range(14):
            x = 31.5 + 2.2 * i
            p.box(x, x + 1.8, F + 0.02, F + 0.12, -0.75, 0.75, "wood_dark", skip="k")
        p.box(31, 66, F - 0.04, F + 0.12, 0.92, 1.18, "theatre_gold", skip="k"); p.box(31, 66, F - 0.02, F + 0.12, -1.0, -0.75, "wood_dark", skip="k")
    footlights([32.6 + 1.52 * i for i in range(10)] + [57.0 + 1.5 * i for i in range(3)])
    audience()
    ceilings()
    with S.part("round the skylight, inside") as p:                        # what one sees of the loft through the hole
        p.box(43.6, 50.4, 12.3, 12.5, 18.5, 20.6, "lab_deep", skip="k")
        for x, k in ((44.93, "lab_deep"), (49.0, "lab_deep")):
            p.extrude([(4.6, 17.0), (12.3, 17.0), (12.3, 18.2), (8.3, 20.6), (4.6, 17.95)], "yz", x, x + 0.07, k)
    with S.part("wall that ends the painted sea") as p:
        p.box(56.9, 57.3, 3.9, 12.4, STAGE, 17, "lab_deep", skip="tb")


def under(x):
    """How high the ceiling under the roof is: it runs along with it, one cell lower."""
    return at(UP_L if x < 46 else UP_R, x) - 0.97


def ceilings():
    """What one sees of the roof from below: near-black, all in one piece, and it follows the slope. Beams with square ends run into the depth."""
    with S.part("under the roof") as p:
        for xs, near in (((21.4, 24, 30, 45), 8.0), ((49, 60, 66), 10.4)):
            y0, flat = F + 0.05, (30, 45) if near == 8.0 else (49, 60)     # over the stage it goes on to the back cloth
            A, B = p.pts([(x, y0, under(x)) for x in xs]), p.pts([(x, near, under(x)) for x in xs])
            for i in range(len(xs) - 1):
                p.face((A[i], B[i], B[i + 1], A[i + 1]), "hall_dark")
            i = xs.index(flat[0]); C = p.pts([(x, 12.4, under(x)) for x in flat])
            p.face((B[i], C[0], C[1], B[i + 1]), "hall_dark")
        for x, far in ((25.0, 8.0), (26.9, 8.0), (28.8, 8.0), (33.5, 12), (37.6, 12), (41.7, 12), (51.6, 12), (55.7, 12), (61.3, 10.4), (63.1, 10.4), (64.9, 10.4)):
            k = -1 / 3 if x > 60 else 1 / 3 if x < 30 else 0
            c, s = 1 / math.hypot(1, k), k / math.hypot(1, k)              # square to the slope it hangs from
            q = lambda a, b: (x + a * c + b * s, under(x) + a * s - b * c)
            p.extrude([q(-0.17, 0.42), q(0.17, 0.42), q(0.17, 0.0), q(-0.17, 0.0)], "xz", F + 0.36, far, "hall_dark")


def footlights(xs):
    """Small shells of brass along the front edge, below the rim: their light goes up."""
    with S.part("footlights") as p:
        for x in xs:
            z = 1.22
            p.extrude([(x + 0.40 * math.cos(math.pi * i / 10), z + 0.40 * math.sin(math.pi * i / 10)) for i in range(11)], "xz", F - 0.16, F - 0.02, "theatre_gold", front="lamp")
            for g in (45, 90, 135):
                p.wire([(x, F - 0.168, z + 0.03), (x + 0.38 * math.cos(math.radians(g)), F - 0.168, z + 0.38 * math.sin(math.radians(g)))], 0.6)
    with S.part("footlights, light", sun=0, floor=1) as p:
        for a, b in ((31.6, 47.4),):
            p.poly([(a, F + 0.2, STAGE + 0.014), (b, F + 0.2, STAGE + 0.014), (b - 1.2, 1.7, STAGE + 0.014), (a + 1.2, 1.7, STAGE + 0.014)], "hall_pool")


def audience():
    """The backs of the first row, and who sits there: six people in two groups, seen from behind, with the light of the stage along their heads."""
    y0, y1, top = -3.5, -3.1, 0.42
    with S.part("first row", sun=0, cast=0) as p:
        for i in range(22):
            x = 32.4 + 1.16 * i
            lean = lambda a, b, d=0.0: (a, y0 + 0.86 * (top - b) - d, b)   # the backs lean, so they lie in the deepest of the three reds
            q = rounded(x, x + 1.06, -2.4, top, 0.30, 4, "cd")
            A, B = p.pts([lean(*u) for u in q]), p.pts([(a, y1, b) for a, b in q])
            p.face(A, "theatre_velvet")
            for j in range(2, len(q) - 1):
                p.face((A[j + 1], A[j], B[j], B[j + 1]), "wood_dark")
            p.wire([lean(a, b, 0.012) for a, b in ((x + 0.14, -2.3), (x + 0.14, top - 0.32), (x + 0.32, top - 0.14), (x + 0.74, top - 0.14), (x + 0.92, top - 0.32), (x + 0.92, -2.3))], 0.5)
        p.box(31.6, 58.2, y1, y1 + 0.3, -9, -0.6, "lab_deep", skip="kb")
    with S.part("they watch", sun=0, cast=0) as p:
        for i, (seat, kind, k, tilt, dx) in enumerate(((4, "", 1.0, 0, 0), (5, "", 0.96, -17, 0.05), (6, "bun", 0.94, 3, 0), (11, "hat", 1.04, 0, 0), (12, "", 0.80, 0, 0), (14, "bun", 0.98, -2, 0))):
            guest(p, 32.4 + 1.16 * seat + 0.53 + dx, 0.16, y1 + 0.12 + 0.02 * i, kind, k, tilt)


def guest(p, x, z, y, kind, k, tilt):
    """Head, neck and shoulders from behind, as one outline. kind: what is on the head. tilt: how far it leans over, in degrees."""
    arc = lambda cx, cz, a, b, g0, g1, n: [(cx + a * math.cos(math.radians(g0 + (g1 - g0) * i / n)), cz + b * math.sin(math.radians(g0 + (g1 - g0) * i / n))) for i in range(n + 1)]
    side = [(0.58, 0.0), (0.575, 0.22), (0.50, 0.40), (0.33, 0.50), (0.18, 0.57), (0.125, 0.66)]
    right = smooth(side, 4)[:-1]
    h = 1.02                                                               # the middle of the head
    if kind == "hat":                                                      # a tall one
        head = arc(0, h, 0.25, 0.32, -58, 4, 6) + [(0.27, 1.10), (0.43, 1.13), (0.45, 1.17), (0.42, 1.19), (0.26, 1.17), (0.235, 1.36), (0.255, 1.55)]
        head += [(0.12, 1.58), (-0.12, 1.58)] + [(-a, b) for a, b in head[::-1]]
    elif kind == "bun":
        head = arc(0, h, 0.24, 0.31, -58, 66, 11) + arc(0, 1.40, 0.145, 0.13, -34, 214, 14) + arc(0, h, 0.24, 0.31, 114, 238, 11)
    else:
        head = arc(0, h, 0.25, 0.32, -58, 238, 26)
    c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    def put(q):                                                            # only from the shoulders up it leans
        out = []
        for a, b in q:
            t = min(max((b - 0.25) / 0.45, 0), 1)
            u, v = a * c - (b - 0.25) * s, 0.25 + a * s + (b - 0.25) * c
            out.append((x + k * (a + (u - a) * t), z + k * (b + (v - b) * t)))
        return out
    whole = put([(0.58, -0.7)] + right + head + [(-a, b) for a, b in right[::-1]] + [(-0.58, -0.7)])
    p.mark(whole, y, "under_drip", 0); p.wire([(a, y - 0.004, b) for a, b in whole + whole[:1]], 0.68)      # the one row that is dark at noon as well; it has no outline of its own
    inner = lambda q, d: [(a * (1 - d), b - d * 0.5) for a, b in q]
    for q in ([u for u in inner(head, 0.075) if u[1] > (1.12 if kind != "hat" else 1.18)], inner(right[4:18], 0.05), [(-a, b) for a, b in inner(right[4:18], 0.05)][::-1]):
        stroke(p, put(q), 0.034, y - 0.012, "theatre_moon_mark")


# ================================================================== the painted night
def painted_night():
    x0, x1, y = 30.6, 57.0, 12.0
    with S.part("back cloth", sun=0, cast=0) as p:
        p.box(x0, x1, y, y + 0.2, STAGE, 18.9, "theatre_sky", skip="tbklr")                                  # so high that its upper edge is no line at the height of the roof, seen through the hole
        r = S.rng
        for z, h, mat in ((8.6, 0, "theatre_haze"),):                      # the light over the sea
            pts = [(x0, STAGE), (x1, STAGE)] + [(x1 - (x1 - x0) * i / 26, z + 0.30 * math.sin(i * 0.9) + 0.18 * math.sin(i * 2.1)) for i in range(27)]
            p.mark(pts, y, mat)
        for cx, cz, w, h in ((35.6, 13.2, 7.0, 1.0), (52.6, 12.0, 6.6, 0.95), (50.0, 14.2, 4.4, 0.6), (38.2, 10.2, 4.2, 0.6)):
            cloud(p, cx, cz, w, h, y)
        sunny(p, rect(x0, x1, 5, 8.2), y, 0.04)
        for x in (35.0, 39.4, 43.8, 48.2, 52.6):                           # where its strips are sewn together
            p.wire([(x, y - 0.03, STAGE), (x, y - 0.03, 18.9)], 0.35)
    with S.part("light round the moon", sun=0) as p:
        for k in (1.30, 1.62):
            p.mark(circle(MOON[0], MOON[2], MOON[3] * k, 48), y - 0.10 - 0.02 * k, "theatre_beam")
    stars()
    mountain()
    waves("far waves", 7.5, 6.35, "theatre_sea_a", "theatre_haze", 1.55, 0.0)
    waves("middle waves", 6.0, 5.35, "theatre_sea_b", "theatre_sea_a", 1.75, 0.8)
    breakers("near waves", 4.5, 4.55, "theatre_sea_c", "theatre_sea_a")
    paper_moon()


def cloud(p, x, z, w, h, y):
    """A flat painted cloud: three bars with round ends."""
    for dx, dz, k in ((0, 0, 1.0), (0.16, 0.62, 0.62), (-0.20, -0.62, 0.55)):
        a, b = x + dx * w - k * w / 2, x + dx * w + k * w / 2
        p.mark(rounded(max(a, 30.7), min(b, 56.9), z + dz * h, z + dz * h + 0.62 * h, 0.31 * h, 5), y, "theatre_haze", 0.012)


def stars():
    """Paper stars on threads."""
    with S.part("paper stars", sun=0, cast=0) as p:
        for x, z, r in ((34.2, 11.7, 0.34), (37.0, 14.7, 0.26), (39.0, 12.2, 0.22), (48.9, 13.4, 0.32), (51.6, 10.2, 0.26), (54.6, 13.9, 0.24)):
            q = [(x + r * (1 if i % 2 == 0 else 0.44) * math.cos(math.radians(90 + 36 * i)), z + r * (1 if i % 2 == 0 else 0.44) * math.sin(math.radians(90 + 36 * i))) for i in range(10)]
            p.extrude(q, "xz", 9.6, 9.66, "theatre_gold", front="theatre_moon", back=False); p.wire([(x, 9.63, z + r), (x, 9.63, 17)], 0.45)


def mountain():
    with S.part("painted mountain", sun=0, cast=0) as p:
        y = 8.4
        q = [(30.6, STAGE), (30.6, 5.2), (32.4, 5.9), (34.2, 7.3), (35.5, 8.7), (36.2, 9.15), (37.0, 9.1), (37.8, 8.5), (39.4, 7.0), (41.4, 5.8), (44.5, 5.0), (44.5, STAGE)]
        p.extrude(q, "xz", y, y + 0.08, "theatre_hill", back=False); sunny(p, q, y)
        p.mark([(34.72, 7.86), (35.5, 8.7), (36.2, 9.15), (37.0, 9.1), (37.8, 8.5), (38.5, 7.84), (37.9, 7.98), (37.4, 7.42), (36.9, 7.96), (36.3, 7.30), (35.8, 7.95), (35.3, 7.6)], y, "cloth", 0.012)
        q = [(46.5, STAGE), (46.5, 5.4), (49.2, 6.1), (51.6, 7.2), (52.8, 7.5), (54.4, 6.9), (57.0, 6.2), (57.0, STAGE)]
        p.extrude(q, "xz", y, y + 0.08, "theatre_hill", back=False)


def waves(name, y, top, mat, ink, r, shift, x0=30.9, x1=56.9):
    """A flat row of waves like fish scales: every arch with two more inside."""
    n = round((x1 - x0) / (2 * r)) + 1
    foot = STAGE
    with S.part(name, sun=0, cast=0) as p:
        xs = [x0 - r + shift + 2 * r * i for i in range(n + 1)]
        edge = []
        for c in xs:
            for i in range(11):
                a = math.pi * (1 - i / 10)
                edge.append((c + r * math.cos(a), top - r * 0.62 + r * 0.62 * math.sin(a)))
        edge = [(min(max(a, x0), x1), b) for a, b in edge]
        out = []
        for q in edge:
            if not out or abs(q[0] - out[-1][0]) + abs(q[1] - out[-1][1]) > 1e-3:
                out.append(q)
        while len(out) > 2 and out[1][0] <= x0 + 1e-6:
            out.pop(0)
        while len(out) > 2 and out[-2][0] >= x1 - 1e-6:
            out.pop()
        p.extrude([(x0, foot), (x1, foot)] + out[::-1], "xz", y, y + 0.08, mat, back=False)
        for c in xs:
            for k, w in ((0.84, 0.10), (0.56, 0.08), (0.28, 0.07)):
                q = [(c + r * k * math.cos(math.pi * i / 14), top - r * 0.62 + r * 0.62 * k * math.sin(math.pi * i / 14)) for i in range(15)]
                q = [u for u in q if x0 + 0.05 < u[0] < x1 - 0.05]
                if len(q) > 4:
                    stroke(p, q, w, y - 0.012, ink)
        sunny(p, [(x0, foot), (x1, foot)] + out[::-1], y, 0.03)


CURL = [(0, .20), (.14, .24), (.28, .36), (.40, .56), (.49, .80), (.60, .96), (.74, 1.0), (.87, .90), (.95, .70), (.93, .54), (.86, .62), (.80, .74), (.71, .77), (.64, .68), (.62, .50), (.70, .33), (.84, .22)]


def breakers(name, y, top, mat, ink, x0=30.9, x1=56.9, wide=3.25):
    """The nearest row: breakers with foam."""
    h = top - STAGE - 0.6
    n = math.ceil((x1 - x0) / wide)
    with S.part(name, sun=0, cast=0) as p:
        up, foam = [], []
        for i in range(n):
            a = x0 + wide * i
            c = smooth([(a + u * wide, STAGE + 0.6 + v * h) for u, v in CURL + [(1.0, .20)]], 3)
            up += c[:-1]
            foam.append([(a + u * wide, STAGE + 0.6 + v * h) for u, v in CURL])
        up = [q for q in up if q[0] < x1] + [(x1, STAGE + 0.6 + 0.2 * h)]
        p.extrude([(x0, STAGE), (x1, STAGE)] + up[::-1], "xz", y, y + 0.08, mat, back=False)
        for q in foam:
            if q[8][0] > x1:
                continue
            body = smooth(q[3:9], 4)
            k = [(u + 0.16 * (0.4 + 0.6 * math.sin(math.pi * i / (len(body) - 1))), v - 0.13 * (0.5 + 0.8 * math.sin(math.pi * i / (len(body) - 1)))) for i, (u, v) in enumerate(body)]
            p.mark(body + k[::-1], y, "cloth", 0.012)
            stroke(p, smooth([(q[1][0] + 0.1, q[1][1] - 0.22), (q[3][0] + 0.12, q[3][1] - 0.32), (q[5][0] - 0.10, q[5][1] - 0.62)], 5), 0.08, y - 0.014, ink)
            stroke(p, smooth([(q[1][0] + 0.5, q[1][1] - 0.42), (q[3][0] + 0.40, q[3][1] - 0.72), (q[4][0] + 0.26, q[4][1] - 1.0)], 5), 0.07, y - 0.014, ink)
        sunny(p, [(x0, STAGE), (x1, STAGE)] + up[::-1], y, 0.03)


def paper_moon():
    """The landmark: a moon of paper and laths, as tall as a house."""
    x, y, z, r = MOON
    with S.part("paper moon", sun=0) as p:
        p.extrude([circle(x, z, r + 0.10, 72), circle(x, z, r - 0.02, 72)], "xz", y - 0.05, y + 0.35, "theatre_gold")
        p.extrude(circle(x, z, r, 72), "xz", y, y + 0.2, "theatre_moon", back=False)
    with S.part("on the paper moon", sun=0) as p:
        for u, v, w, h in ((-1.35, 1.10, 1.35, 1.10), (-0.30, 1.75, 0.70, 0.55), (0.95, -0.15, 1.75, 1.45), (-1.05, -1.25, 0.95, 0.75), (1.65, 1.35, 0.60, 0.52), (0.35, -2.10, 0.85, 0.55), (-2.35, -0.25, 0.60, 0.75)):
            p.mark(p.blot(x + u, z + v, w, h, 20, 0.12), y, "theatre_moon_mark", 0.012)
        for k in (-2.3, -1.15, 0.0, 1.15, 2.3):                            # the laths show through the paper
            e = math.sqrt(r * r - k * k) - 0.04
            p.wire([(x + k * (1 - 0.10 * math.cos(t)), y - 0.02, z + e * math.sin(t)) for t in (math.pi * (i / 12 - 0.5) for i in range(13))], 0.30)
        q = [(-0.70, -0.80), (0.10, -0.50), (-0.10, 0.00), (-0.85, -0.25)]      # a tear, mended
        p.mark([(x + a, z + b) for a, b in q], y, "cloth", 0.016)
        for a, b in zip(q, q[1:] + q[:1]):
            for t in (0.25, 0.6):
                u, v = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
                p.wire([(x + u - 0.06, y - 0.03, z + v - 0.07), (x + u + 0.06, y - 0.03, z + v + 0.07)], 0.7)
        sunny(p, half(circle(x, z, r - 0.03, 72), 0.28, -1, 0.28 * 43 - 10.1), y, 0.04)                        # its lower part: above, the roof keeps it in the shade
    with S.part("ropes of the paper moon", cast=0) as p:
        for s in (-1, 1):
            u = s * 1.25
            p.cyl((x + u, y + 0.15, z + math.sqrt(r * r - u * u)), (x + u, y + 0.15, 16.2), 0.035, "cable", 6)
        p.cyl((37.6, y + 0.15, 16.25), (44.3, y + 0.15, 16.25), 0.09, "frame", 10)                       # a bar of its own, behind the valance. It ends under the roof: in the hole it would look like a step
        for u in (38.0, 41.0, 44.1):
            p.cyl((u, y + 0.15, 16.3), (u, y + 0.15, 17), 0.03, "cable", 6)


# ================================================================== the frame of the stage
def stage_frame():
    """A gilded rail, a red valance with a gold fringe and a post on either side: moon and sea hang in it like a picture.
    The storm that broke the skylight has torn the middle of the cloth away: there the light comes through."""
    x0, x1, y0, y1, z = 31.0, 57.36, 2.46, 2.84, 16.42
    with S.part("frame of the stage", sun=0) as p:
        for a, b in ((x0, x0 + 0.46), (x1 - 0.46, x1)):
            p.box(a, b, y0, y1, STAGE, z, "theatre_gold", skip="tb")
            p.box(a - 0.07, b + 0.07, y0 - 0.07, y1, STAGE, STAGE + 0.55, "theatre_gold", skip="b")
            for u in (a + 0.10, b - 0.10):
                p.wire([(u, y0 - 0.01, STAGE + 0.55), (u, y0 - 0.01, z)], 0.4)
        for a, b, e in ((x0 - 0.05, 44.7, 1), (49.3, x1 + 0.05, -1)):       # broken off under the skylight, and nothing of it reaches into the hole
            q = [(a, z), (b, z), (b - 0.22, z + 0.15), (b + 0.12, z + 0.27), (b - 0.10, z + 0.53), (a, z + 0.53)] if e > 0 else [(a + 0.14, z), (b, z), (b, z + 0.53), (a - 0.06, z + 0.53), (a + 0.20, z + 0.33), (a - 0.12, z + 0.20)]
            p.extrude(q, "xz", y0, y1, "theatre_gold")
            p.box(a if e > 0 else a + 0.10, b - 0.16 if e > 0 else b, y0 - 0.10, y0, 16.76, 16.95, "theatre_gold", skip="k")
    n, a0, a1, low, y = 18, x0 + 0.46, x1 - 0.46, 15.66, y0 + 0.04
    w = (a1 - a0) / n
    torn = {9: [(0, 0), (0, -1.02), (0.10, -1.16), (0.19, -0.90), (0.28, -1.0), (0.35, -0.60), (0.44, -0.66), (0.50, -0.22), (0.54, 0)],
            12: [(0.44, 0), (0.50, -0.34), (0.56, -0.26), (0.63, -0.72), (0.72, -0.62), (0.80, -1.06), (0.88, -0.96), (1, -1.32), (1, 0)]}
    for k in (0, 1):                                                       # one lobe is lit, the next one hangs in the shade: the two reds of the curtain
        with S.part(f"valance {k + 1}", sun=k, cast=0) as p:
            for i in range(k, n, 2):
                a, b = a0 + w * i, a0 + w * (i + 1)
                if i in torn:
                    p.mark([(a + torn[i][0][0] * w, z + 0.20)] + [(a + u * w, z + v) for u, v in torn[i][1:-1]] + [(a + torn[i][-1][0] * w, z + 0.20)], y, "theatre_velvet")
                elif not 9 < i < 12:
                    p.mark([(a, z), (a, low)] + circle((a + b) / 2, low, w / 2, 14, 180, 360)[1:-1] + [(b, low), (b, z)], y, "theatre_velvet")
    with S.part("fringe of the valance", sun=0) as p:
        for i in range(n):
            a, b = a0 + w * i, a0 + w * (i + 1)
            if i not in torn and not 9 < i < 12:
                stroke(p, circle((a + b) / 2, low + 0.02, w / 2 - 0.05, 14, 180, 360), 0.12, y - 0.02, "theatre_gold")
        a = a0 + w * 9
        p.tube(smooth([(a + 0.02, y - 0.04, low - 0.35), (a + 0.10, y - 0.05, low - 0.95), (a - 0.05, y - 0.05, low - 1.5), (a + 0.12, y - 0.04, low - 2.0)], 4), 0.045, "theatre_gold", 6)      # its fringe hangs down where it is torn


# ================================================================== curtains, light, boat, rock
def curtain(name, x0, x1, side, y=3.35, top=16.6, tie=5.2):
    """One half of the great curtain, gathered. side: -1 the left half, 1 the right one."""
    n = 9
    levels = [(top, 1.0, 1.0), (13.0, 1.0, 1.0), (10.0, 0.98, 1.0), (7.8, 0.86, 1.0), (6.2, 0.62, 0.9), (tie + 0.16, 0.36, 0.6), (tie - 0.16, 0.36, 0.6), (4.3, 0.50, 0.8), (3.2, 0.60, 1.0), (STAGE, 0.64, 1.0)]
    w = x1 - x0
    with S.part(name, sun=0) as p:
        rows = []
        for z, k, deep in levels:
            row = []
            for i in range(2 * n + 1):
                t = i / (2 * n) * k
                u = x0 + t * w if side < 0 else x1 - t * w
                row.append((u, y + (0.42 if i % 2 else -0.42) * deep * (0.75 + 0.25 * math.sin(i * 1.7)), z))
            rows.append(p.pts(row))
        for A, B in zip(rows, rows[1:]):
            for i in range(2 * n):
                q = (B[i], B[i + 1], A[i + 1], A[i]) if side < 0 else (B[i + 1], B[i], A[i], A[i + 1])
                p.face((q[0], q[1], q[2]), "theatre_velvet"); p.face((q[0], q[2], q[3]), "theatre_velvet")
    with S.part(name + ", cord", sun=0) as p:
        a, b = (x0 - 0.1, x0 + 0.38 * w) if side < 0 else (x1 - 0.38 * w, x1 + 0.1)
        p.tube(bend([(a, y + 0.2, tie + 0.3), (a + 0.05, y - 0.55, tie + 0.05), (b - 0.05, y - 0.55, tie - 0.05), (b, y + 0.2, tie + 0.3)], 0.4, 4), 0.11, "theatre_gold", 8)
        c = b - 0.35 if side < 0 else a + 0.35
        p.lathe(c, y - 0.66, [(0.17, tie - 1.05), (0.13, tie - 0.42), (0.16, tie - 0.36), (0.10, tie - 0.12)], "theatre_gold", 10)


def beam():
    """The light of a work lamp falls through the skylight and through the hole in the bridge: the way of the long leap."""
    with S.part("the long beam", sun=0) as p:
        (x, z), (a, b) = LAMP, (-0.859 * 0.26, 0.512 * 0.26)                # across the way of the light
        p.mark([(36.3, STAGE), (40.9, STAGE), (x - a, z - b), (x + a, z + b)], 1.75, "theatre_beam")
        p.mark([(37.3, STAGE), (39.9, STAGE), (x - a / 2, z - b / 2), (x + a / 2, z + b / 2)], 1.74, "theatre_beam")
    with S.part("where the beam ends", sun=0, floor=1) as p:
        for i in range(3):
            lit_floor(p, 38.6, 0.55, STAGE + 0.003 * i, 2.5, 1.75, mat="theatre_beam")
        f = lambda y: 41.0 - 0.30 * y
        p.poly([(f(-0.9), -0.9, STAGE + 0.024), (f(-0.6) + 3.8, -0.6, STAGE + 0.024), (f(4.44) + 3.8, 4.44, STAGE + 0.024), (f(4.44), 4.44, STAGE + 0.024)], "theatre_sun")


def wet_boards():
    """It rains through the skylight on to the stage."""
    with S.part("wet boards", floor=1, line=0.3, cast=0) as p:
        q = [(min(a, 47.9), max(b, F + RIM + 0.02)) for a, b in p.blot(46.0, 1.3, 3.9, 4.9, 30, 0.10)]
        p.poly([(a, b, STAGE + 0.006) for a, b in q], "wood")


def boat():
    """A painted boat, cut out of boards, on a low trolley. One can climb on the roof of its cabin."""
    a, b, y = 32.0, 36.0, 0.55
    with S.part("boat", sun=0) as p:
        hull = [(31.2, 3.28), (31.5, 2.62), (32.0, 2.30), (36.0, 2.30), (36.7, 2.62), (37.3, 3.42), (36.6, 3.16), (35.8, 3.02), (32.4, 3.02)]
        p.extrude(hull, "xz", y, y + 0.14, "navy", side="wood"); p.extrude([(q, r) for q, r in hull], "xz", 2.0, 2.12, "navy", side="wood")
        p.mark([(31.38, 2.88), (36.94, 2.88), (37.13, 3.16), (36.6, 3.02), (35.8, 2.98), (32.4, 2.98), (31.30, 3.12)], y, "cloth", 0.01)
        p.mark(circle(36.55, 2.82, 0.10, 14), y, "theatre_gold", 0.02)
        p.box(32.35, 35.65, y + 0.14, 2.0, 2.9, 3.62, "cloth_b", skip="tb"); p.box(32.3, 35.7, y + 0.10, y + 0.14, 3.02, 3.62, "cloth_b", skip="t")
        for x in (32.95, 34.0, 35.05):
            p.mark(circle(x, 3.31, 0.23, 18), y + 0.10, "theatre_gold", 0.01); p.mark(circle(x, 3.31, 0.17, 18), y + 0.10, "pane_lit", 0.016)
    with S.part("trolley", sun=0) as p:
        p.box(31.7, 36.4, y + 0.2, 2.0, 2.14, 2.30, "wood_dark")
        for x in (32.2, 34.0, 35.8):
            p.cyl((x, y + 0.12, 2.12), (x, y + 0.24, 2.12), 0.12, "frame", 12)
    with S.part("boat, shadow", sun=0, floor=1) as p:
        shadow(p, 31.0, 37.2, 0.2, 2.6, STAGE)
    with S.part("roof of the cabin", floor=2) as p:
        z = STAGE + 2
        p.box(a, b, -0.74, 2.2, z - RIM, z, "wood_lip", top="wood", bottom="wood_dark"); p.box(a + 0.04, b - 0.04, -0.70, -0.58, z - 0.34, z - RIM, "wood_dark", skip="t")
        for x in (a + 0.2, b - 0.34):
            p.box(x, x + 0.14, -0.58, 0.6, z - 0.32, z - RIM, "wood_dark", skip="t")
        for x in (33.0, 34.0, 35.0):
            p.wire([(x, -0.7, z + 0.004), (x, 2.2, z + 0.004)], 0.35)
    with S.part("mast", sun=0) as p:                                       # yard and sail are lashed upright to it: nothing to stand on, nothing that looks like it
        p.cyl((34.0, 2.5, 2.3), (34.0, 2.5, 8.4), 0.08, "wood", 10)
        p.tube([(34.17, 2.42, 4.45), (34.17, 2.42, 7.75)], 0.05, "wood", 8)
        p.lathe(34.30, 2.40, [(0.03, 4.56), (0.09, 4.78), (0.12, 5.5), (0.115, 6.5), (0.09, 7.3), (0.03, 7.62)], "cloth_c", 12)
        for h in (4.95, 5.6, 6.25, 6.9):
            p.wire([(33.92, 2.24, h + 0.03), (34.20, 2.20, h), (34.46, 2.24, h + 0.05)], 0.9)
        p.extrude([(34.05, 8.36), (35.1, 8.16), (34.05, 7.94)], "xz", 2.48, 2.52, "banner")
        for x in (31.4, 37.1):
            p.wire([(x, 1.3, 3.2), (34.0, 2.5, 8.3)], 0.6)


def rock():
    """A platform on trestles, with a painted rock in front of it."""
    with S.part("rock", floor=1) as p:
        p.slab([(48, F), (56, F), (56, 2.6), (48, 2.6)], ROCK, 0.30, top="theatre_board", side="wood_dark", lip="wood_lip", rim="wood")
        for i in range(1, 8):
            p.wire([(48 + i, F + 0.14, ROCK + 0.004), (48 + i, 2.6, ROCK + 0.004)], 0.32)
    with S.part("front of the rock", sun=0) as p:
        top = [(48.0, 2.71), (56.0, 2.71)]
        low = [(56.0, 1.62), (54.9, 1.42), (53.6, 1.58), (52.2, 1.38), (50.7, 1.56), (49.3, 1.40), (48.0, 1.60)]
        p.extrude(top + low, "xz", F + 0.02, F + 0.12, "theatre_hill", back=False)
        for q in ([(48.9, 2.68), (49.7, 1.52), (50.6, 2.68)], [(51.6, 2.68), (52.3, 1.44), (53.0, 2.68)], [(54.2, 2.68), (54.7, 1.50), (55.3, 2.68)]):
            p.mark([q[0], q[1], ((q[1][0] + q[2][0]) / 2 - 0.1, 2.30), q[2]], F + 0.02, "theatre_sea_b", 0.01)
        p.box(48.0, 48.1, F + 0.12, 2.6, 2.0, 2.71, "wood_dark", skip="tbrfk"); p.box(55.9, 56.0, F + 0.12, 2.6, 2.0, 2.71, "wood_dark", skip="tblfk")       # only what looks outwards: the rest would shine through the deck
    with S.part("rocks behind", sun=0) as p:                               # cut out of boards, a step further back
        p.extrude([(47.7, STAGE), (55.4, STAGE), (55.1, 3.6), (54.2, 4.5), (53.4, 4.2), (52.5, 5.3), (51.5, 5.7), (50.7, 4.7), (49.9, 4.9), (48.9, 3.7)], "xz", 2.66, 2.74, "theatre_hill", back=False)
        p.mark([(51.5, 5.7), (52.5, 5.3), (53.0, 3.1), (52.0, 3.0), (52.1, 4.4)], 2.66, "theatre_sea_b", 0.01); p.mark([(54.2, 4.5), (55.1, 3.6), (55.3, 3.0), (54.4, 3.0)], 2.66, "theatre_sea_b", 0.01)


# ================================================================== the wing with the hoist
def wing():
    y = 10.0
    with S.part("back of the wing") as p:
        gate = rect(57.7, 65.6, 3.2, 11.0)
        p.extrude([[(57.3, STAGE), (66.0, STAGE), (66.0, 15.0), (60.0, 17.0), (57.3, 17.0)], gate], "xz", y, y + 0.4, "plaster", side="stone")
        p.box(57.5, 65.8, y - 0.14, y + 0.5, 11.0, 11.35, "navy"); p.box(57.5, 57.7, y - 0.14, y, 3.2, 11.0, "navy", skip="k"); p.box(65.6, 65.8, y - 0.14, y, 3.2, 11.0, "navy", skip="k")
        p.box(57.3, 66, y - 0.2, y + 0.6, 3.0, 3.2, "stone"); p.box(57.4, 65.9, y - 0.5, y + 0.1, 11.35, 12.1, "frame")      # the rolled up shutter
        for i in range(9):
            p.wire([(57.5, y - 0.51, 11.42 + 0.08 * i), (65.8, y - 0.51, 11.42 + 0.08 * i)], 0.25)
        for x, h in ((58.3, 0.9), (61.6, 0.6), (64.9, 1.1)):
            p.drip(x, 3.0, y, h * 0.7, "plaster_drip")
    with S.part("light in the wing", sun=0) as p:
        slanted(p, 55.6, 2.6, y, 57.35, 65.95, 12.1, 16.9); lit_wall(p, 61.5, y, 12.1, 16.5, 3.6, 57.35, 65.95)
    flats()
    hoist()


def flats():
    """Scenery that waits, seen from behind: laths, cloth, a number."""
    with S.part("scenery that waits") as p:
        for x0, x1, y0, top, lean, m in ((57.32, 58.9, 7.2, 8.6, 0.5, "cloth_c"), (57.32, 59.5, 6.2, 6.6, 0.5, "bone")):
            q = [(y0, STAGE), (y0 + 0.12, STAGE), (y0 + 0.12 + lean, top), (y0 + lean, top)]
            p.extrude(q, "yz", x0, x1, m)
            sk = lambda z: y0 + lean * (z - STAGE) / (top - STAGE) - 0.09
            for x in (x0, (x0 + x1) / 2 - 0.08, x1 - 0.16):
                p.extrude([(sk(STAGE), STAGE), (sk(STAGE) + 0.09, STAGE), (sk(top) + 0.09, top), (sk(top), top)], "yz", x, x + 0.16, "wood")
            for z in (STAGE + 0.1, (STAGE + top) / 2, top - 0.2):
                p.box(x0, x1, sk(z) - 0.03, sk(z) + 0.09, z, z + 0.16, "wood")
    with S.part("scenery that waits, shadow", sun=0, floor=1) as p:
        shadow(p, 57.2, 59.9, 5.6, 7.6, STAGE)


def hoist():
    """The stage hoist: an open platform between two rails, with a wheel under the roof."""
    x0, x1 = 62, 66
    with S.part("pit of the hoist", floor=1, line=0) as p:                  # without lines, and in two pieces: both would shine through boards and plate
        p.box(x0, x1, F + 0.09, 0, STAGE - 0.5, STAGE - 0.20, "lab_deep", skip="bk"); p.box(x0, x1, 0.02, 3.2, STAGE - 0.5, STAGE - 0.216, "lab_deep", skip="bf")
        e = PLATE - 0.06
        p.poly([(e, F + 0.02, STAGE - 0.8), (e, 3.2, STAGE - 0.8), (e, 3.2, STAGE - 0.004), (e, F + 0.02, STAGE - 0.14)], "wood_dark"); p.poly([(x1, 3.2, STAGE - 0.8), (x1, F + 0.02, STAGE - 0.8), (x1, F + 0.02, STAGE), (x1, 3.2, STAGE)], "lab_deep")      # its sides
    with S.part("shaft of the hoist", floor=1) as p:
        p.box(PLATE - 0.04, x1, F + 0.02, F + 0.3, 1.18, STAGE - 0.45, "wood_dark", skip="kb"); p.box(x0 + 0.3, x1 - 0.3, F + 0.02, F + 0.12, -0.75, 0.75, "wood_dark", skip="k")
    with S.part("rails of the hoist") as p:
        for x in (x0, x1 - 0.38):
            p.box(x, x + 0.28, 2.75, 3.05, STAGE, 14.2, "navy")
            for i in range(9):
                p.wire([(x + 0.07, 2.74, STAGE + 0.6 + 1.3 * i), (x + 0.21, 2.74, STAGE + 0.6 + 1.3 * i)], 0.6)
        for z in (6.4, 10.4):
            p.box(x0 + 0.28, x1 - 0.38, 2.85, 2.97, z, z + 0.16, "navy", skip="lr")
        p.box(x0 - 0.2, x1 - 0.05, 2.5, 3.2, 14.2, 14.6, "navy")
        for x in (63.1, 64.9):                                             # two wheels, the ropes run over them
            p.extrude([circle(x, 13.9, 0.46, 24), circle(x, 13.9, 0.34, 24)], "xz", 2.25, 2.45, "hall_cab"); p.box(x - 0.36, x + 0.36, 2.3, 2.4, 13.85, 13.95, "hall_cab"); p.box(x - 0.05, x + 0.05, 2.3, 2.4, 13.56, 14.24, "hall_cab")
            p.box(x - 0.09, x + 0.09, 2.35, 2.6, 13.9, 14.3, "frame")
        for x in (62.66, 63.54, 64.46, 65.34):
            p.cyl((x, 2.40, STAGE + 0.2), (x, 2.40, 13.9), 0.022, "cable", 5, caps=False)
    with S.part("lift", lift=0) as p:
        a, b, z = PLATE, x1 - 0.05, STAGE                                                                   # boards up to it and one dark joint: nobody should think that they stand on it already
        p.slab([(a, F), (b, F), (b, 2.2), (a, 2.2)], z, RIM + 0.02, top="deck", side="hall_cab", lip="deck_lip", rim="deck")
        p.box(a, b, F, F + 0.07, z - 0.46, z - RIM, "hall_cab", skip="tk")                                                  # only an apron in front: ends of the plate would shine through the floor beside it
        n = 6
        for i in range(n):
            q = a + 0.12 + i * (b - a - 0.1) / n
            p.mark([(q, z - 0.46), (q + 0.30, z - 0.46), (q + 0.46, z - RIM), (q + 0.16, z - RIM)], F, "ink", 0.01)
        for x in (a + 0.10, b - 0.28):
            p.box(x, x + 0.18, 2.02, 2.2, z, z + 3.5, "hall_cab")
        p.box(a + 0.10, b - 0.10, 1.96, 2.24, z + 3.5, z + 3.78, "hall_cab")
        for h in (0.55, 1.15):
            p.box(a + 0.28, b - 0.28, 2.08, 2.15, z + h, z + h + 0.08, "hall_cab", skip="lr")
        p.wire([(a + 0.28, 2.1, z + 0.6), (b - 0.28, 2.1, z + 1.15)], 0.8); p.wire([(a + 0.28, 2.1, z + 1.15), (b - 0.28, 2.1, z + 0.6)], 0.8)
        p.box(63.3, 64.7, 1.7, 1.96, z + 3.42, z + 3.58, "frame", bottom="lamp", front="lamp")
    lit_sign("sign at the hoist", 59.7, 2.1, 7.1, 10.4, "ACT 2", "OUT", ((-0.34, -0.22), (0.16, -0.22), (0.16, 0.02)), LEFT)


# ================================================================== the lighting bridge and the fly gallery
def lighting_bridge():
    b1 = 1.6
    with S.part("lighting bridge", floor=1) as p:
        p.slab([(45 - RIM, F), (62, F), (62, b1), (45 - RIM, b1)], BRIDGE, 0.42, top="deck", side="navy", lip="deck_lip", rim="deck")
        channel(p, [(45.86, BRIDGE), (62, BRIDGE)], F, 0.42)
        for x in range(46, 62, 2):
            p.wire([(x, F + 0.14, BRIDGE + 0.004), (x, b1, BRIDGE + 0.004)], 0.35)
        for x in (45.7, 49.6, 53.6, 57.6, 61.4):                           # its cross beams, in this part, else they shine through the rim
            p.box(x - 0.12, x + 0.12, F + 0.12, b1 + 0.1, BRIDGE - 0.60, BRIDGE - 0.42, "navy", skip="t")
    with S.part("lighting bridge, beyond the gap", floor=1) as p:
        p.ground([(31, BRIDGE), (41 + RIM, BRIDGE)], F, b1, deep=0.42, top="deck", side="navy", lip="deck_lip", ends="b", rim="deck")
        channel(p, [(31, BRIDGE), (40.14, BRIDGE)], F, 0.42)
        for x in (33, 35, 37, 39):
            p.wire([(x, F + 0.14, BRIDGE + 0.004), (x, b1, BRIDGE + 0.004)], 0.35)
        for x in (33.6, 36.4, 40.3):
            p.box(x - 0.12, x + 0.12, F + 0.12, b1 + 0.1, BRIDGE - 0.60, BRIDGE - 0.42, "navy", skip="t")
    brink("bridge, right edge", 45, -1, BRIDGE, b1); brink("bridge, left edge", 41, 1, BRIDGE, b1)
    with S.part("rail of the bridge") as p:
        for a, b in ((45.24, 61.8), (31.2, 40.76)):
            truss(p, a, b, b1 - 0.08, BRIDGE, 1.15)
    with S.part("lamp beyond the gap", sun=0, when=1) as p:                 # it burns where she lands. In the turned room the way leads down, not over
        p.cyl((40.87, 1.51, BRIDGE + 1.2), (40.87, 1.51, BRIDGE + 2.35), 0.035, "frame", 8); caged_bulb(p, 40.87, 1.51, BRIDGE + 2.30)      # high enough to stand beside the moon and not before it
    with S.part("lamp beyond the gap, light", sun=0, when=1) as p:
        for r in (0.42, 0.75):
            p.mark(circle(40.87, BRIDGE + 2.62, r, 28), 1.75, "hall_cone")
    with S.part("lamp beyond the gap, pool", sun=0, floor=1, when=1) as p:
        lit_floor(p, 39.90, 0.0, BRIDGE, 1.05, 1.3)
    with S.part("rods of the bridge", cast=0) as p:
        for x in (32.2, 36.6, 49.4, 53.9, 61.4):
            p.cyl((x, b1 - 0.02, BRIDGE - 0.1), (x, b1 - 0.02, 17 if x < 60 else 16), 0.035, "cable", 6, caps=False)
    spotlights()
    lit_sign("sign on the bridge", 59.45, 2.2, 14.2, 17, "ACT 3", None, LEFT, None)
    jump_board("board at the broken edge", 44.2, 12.8, 1.35, 1.5, 1.62, 45.55, BRIDGE, 0.19)


def truss(p, x0, x1, y, z, h, mat="navy_edge"):
    """A rail that carries: two chords, posts, one diagonal in each field. Thin, so that one sees through it."""
    p.box(x0, x1, y - 0.04, y + 0.04, z + h - 0.09, z + h, mat); p.box(x0, x1, y - 0.03, y + 0.03, z + 0.10, z + 0.17, mat)
    n = max(1, round((x1 - x0) / 1.55))
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        x = min(max(x, x0 + 0.04), x1 - 0.04)
        p.box(x - 0.035, x + 0.035, y - 0.03, y + 0.03, z, z + h - 0.09, mat, skip="t")
        if i < n:
            e = x0 + (x1 - x0) * (i + 1) / n
            a, b = (z + 0.17, z + h - 0.09) if i % 2 else (z + h - 0.09, z + 0.17)
            p.cyl((x, y, a), (e, y, b), 0.022, mat, 5, caps=False)


def spotlight(p, x, y, z, way=-1, k=1.0, tip=-38):
    """A big spotlight on a yoke, from the side. way: where it shines, -1 to the left. tip: how far it looks down."""
    c, s = math.cos(math.radians(tip)), math.sin(math.radians(tip))
    P = lambda u, v: (x + way * k * (u * c - v * s), z + k * (u * s + v * c))
    body = [(-0.62, -0.30), (0.42, -0.36), (0.42, 0.36), (-0.62, 0.30), (-0.80, 0.16), (-0.80, -0.16)]
    p.extrude([P(*q) for q in body], "xz", y, y + 0.7 * k, "navy")
    p.extrude([P(*q) for q in ((0.42, -0.44), (0.60, -0.44), (0.60, 0.44), (0.42, 0.44))], "xz", y - 0.05, y + 0.75 * k, "frame")
    p.extrude([P(*q) for q in ((0.60, -0.38), (0.66, -0.38), (0.66, 0.38), (0.60, 0.38))], "xz", y, y + 0.7 * k, "lamp")
    p.extrude([P(*q) for q in ((0.60, 0.44), (1.05, 0.66), (1.08, 0.60), (0.64, 0.38))], "xz", y, y + 0.7 * k, "frame")
    for u in (-0.44, -0.26, -0.08):
        p.wire([(*(lambda q: (q[0], y - 0.01, q[1]))(P(u, -0.22)),), (*(lambda q: (q[0], y - 0.01, q[1]))(P(u, 0.22)),)], 0.8)
    p.cyl((x, y - 0.06, z), (x, y, z), 0.12 * k, "theatre_gold", 12)


def spotlights():
    with S.part("spotlights", sun=0) as p:
        for x, w in ((49.0, -1), (53.8, -1), (34.4, 1)):
            z = BRIDGE + 1.75
            p.box(x - 0.05, x + 0.05, 1.72, 1.84, BRIDGE + 0.2, z, "frame"); p.box(x - 0.09, x + 0.09, 1.66, 1.9, BRIDGE + 1.0, BRIDGE + 1.2, "frame")
            spotlight(p, x, 1.75, z, w)
    with S.part("spotlights, light", sun=0) as p:
        for x, w in ((49.0, -1), (53.8, -1), (34.4, 1)):
            a, b = x + w * 0.46, BRIDGE + 1.75 - 0.42
            d = 7.4 if x > 40 else 5.6
            q = [(a - w * 0.26, b - 0.26), (a + w * d, STAGE + 1.0), (a + w * (d + 3.0), STAGE + 2.6), (a + w * 0.24, b + 0.28)]
            p.mark(q, 2.52, "theatre_beam")


def gallery():
    """Where the ropes come down: the fly gallery on the wall, and the loft door at its end."""
    y = 8.0
    with S.part("gallery", floor=1) as p:
        p.ground(piece(GALLERY, 21, 31), F, 3.0, top="wood", ramp="wood", side="wood_dark", lip="deck_lip", deep=0.92, smooth=True)
        p.box(21, 24, 3.0, y, 9.6, LEADS, "wood", skip="fklrb"); p.poly([(24, 3.0, 10), (27, 3.0, 11), (27, y, 11), (24, y, 10)], "wood"); p.box(27, 30, 3.0, y, 10.6, BRIDGE, "wood", skip="fklrb")
        for yy in (0.4, 2.0, 3.6, 5.2):
            p.wire([(21, yy, 10.004), (24, yy, 10.004), (27, yy, 11.004), (31, yy if yy < 3 else yy, 11.004)], 0.32)
    with S.part("wall of the gallery") as p:
        p.box(21, 30, y, y + 0.3, 9, 17, "plaster", skip="tb"); p.box(21, 30, y - 0.07, y, 10, 12.4, "hall_teal", skip="kb", top="stone")
        p.box(21, 21.4, 2.6, y + 0.3, LEADS, 15.1, "brick", skip="tb", right="plaster", front="stone"); p.box(21, 21.4, F, 2.6, 14.72, 15.1, "stone", skip="t")
        for x, h in ((22.7, 1.0), (28.9, 1.6)):
            p.drip(x, 15.0, y, h, "plaster_drip")
    with S.part("ropes", sun=0) as p:                                      # a rail with pins, and the ropes that hold the scenery
        q = 5.4
        p.box(21.9, 25.8, q, q + 0.22, 12.0, 12.26, "wood")
        for x in (22.1, 25.45):
            p.box(x, x + 0.18, q + 0.02, q + 0.2, at(GALLERY, x), 12.0, "wood")
        for i in range(8):
            x = 22.42 + 0.41 * i
            p.cyl((x, q + 0.08, 12.2), (x, q + 0.08, under(x)), 0.028, "bone", 5, caps=False); p.box(x - 0.035, x + 0.035, q - 0.03, q + 0.03, 11.78, 12.5, "wood_dark")
            c, h, k = x, 11.66 - 0.05 * (i % 3), 0.30 + 0.05 * (i % 3)
            p.extrude([[(c + 0.15 * math.cos(math.tau * j / 14), h + k * math.sin(math.tau * j / 14)) for j in range(14)], [(c + 0.06 * math.cos(math.tau * j / 14), h + (k - 0.11) * math.sin(math.tau * j / 14)) for j in range(14)]], "xz", q - 0.12, q - 0.04, "bone")
    winch(27.7, 12.75, 1.22)
    with S.part("lamp of the gallery", sun=0) as p:
        pendant(p, 24.3, 2.6, 13.5, under(24.3), 0.5)
    with S.part("lamp of the gallery, light", sun=0) as p:
        shine(p, 24.3, 2.6, 13.5, 10.1, 0.8, 4.0); lit_wall(p, 24.1, y, 12.4, 14.9, 2.7, 21.4, 30); slanted(p, 20.6, 2.0, y, 21.4, 30, 12.4, 14.95); slanted(p, 23.2, 0.5, y, 21.4, 30, 12.4, 14.95)
    with S.part("lamp of the gallery, pool", sun=0, floor=1) as p:
        lit_floor(p, 24.3, 1.0, 0, 2.4, 1.9, GALLERY)
    sandbags()


def winch(c, z, r):
    """The big winch for the scenery: a wheel that is turned by hand, a drum behind it, two legs that carry both, two ropes over the drum."""
    with S.part("legs of the winch", sun=0) as p:
        for y in (5.62, 7.30):                                             # in front of the drum and behind it
            for s in (-1, 1):
                a, foot = c + s * 1.02, at(GALLERY, c + s * 1.02)
                p.extrude([(a - 0.12, foot), (a + 0.12, foot), (c + s * 0.10 + 0.10, z + 0.30), (c + s * 0.10 - 0.10, z + 0.30)], "xz", y, y + 0.18, "wood")
            p.box(c - 0.86, c + 0.86, y + 0.02, y + 0.16, 11.42, 11.58, "wood")
    with S.part("drum of the winch", sun=0) as p:
        p.cyl((c, 5.9, z), (c, 7.2, z), 0.46, "wood_dark", 20); p.cyl((c, 5.84, z), (c, 5.94, z), 0.62, "wood", 24)
        for y in (6.25, 6.45, 6.65, 6.85):                                 # the rope round it
            p.cyl((c, y, z), (c, y + 0.12, z), 0.50, "bone", 16)
        for s, y in ((-1, 6.3), (1, 6.75)):
            p.cyl((c + s * 0.50, y, z), (c + s * 0.50, y, under(c + s * 0.50)), 0.04, "bone", 6, caps=False)
    with S.part("wheel of the winch", sun=0) as p:
        p.extrude([circle(c, z, r, 40), circle(c, z, r - 0.20, 40)], "xz", 5.05, 5.25, "wood")
        for i in range(8):
            g = math.tau * i / 8 + 0.2
            u, v = (math.cos(g), math.sin(g)), (-math.sin(g), math.cos(g))
            q = lambda a, b: (c + u[0] * a + v[0] * b, z + u[1] * a + v[1] * b)
            p.extrude([q(0.16, -0.055), q(r - 0.18, -0.055), q(r - 0.18, 0.055), q(0.16, 0.055)], "xz", 5.09, 5.21, "wood")
            p.extrude([q(r, -0.045), q(r + 0.20, -0.065), q(r + 0.20, 0.065), q(r, 0.045)], "xz", 5.09, 5.21, "wood")             # its grips
        p.cyl((c, 4.98, z), (c, 5.62, z), 0.22, "wood_dark", 16, cap="theatre_gold")


def sandbags():
    """What balances the backdrops, and the edges of two of them."""
    with S.part("sandbags", cast=0) as p:
        for x, y, z in ((51.0, 5.2, 13.4), (51.7, 5.4, 12.9), (52.3, 5.2, 13.7), (38.2, 5.0, 14.6), (38.8, 5.1, 14.1)):
            p.lathe(x, y, [(0.12, z), (0.27, z + 0.10), (0.30, z + 0.42), (0.20, z + 0.72), (0.07, z + 0.84), (0.13, z + 0.98)], "wood_top", 12); p.cyl((x, y, z + 0.9), (x, y, 17), 0.025, "cable", 5, caps=False)


# ================================================================== out on the leads, and round over the door
def no_line_at(p, x, along=None):
    """What runs into the chimney gets no ink where it ends: the chimney stands behind her, so a line that lies before her would show through its front.
    With along (1 = into the picture, 2 = up) only the edges that run that way lose their ink."""
    on = {i for i, v in enumerate(p.v) if abs(v[0] - x) < 1e-6}
    for a, b in {(min(a, b), max(a, b)) for f in p.f for a, b in zip(f, f[1:] + f[:1]) if a in on and b in on}:
        if along is None or all(abs(p.v[a][k] - p.v[b][k]) < 1e-6 for k in range(3) if k != along):
            p.wires.append((a, b, 0.001))


def leads():
    """The flat roof of the dressing rooms: four cells under the open sky, and the way goes up over the door."""
    with S.part("leads", floor=1) as p:
        p.ground([(15, LEADS), (21, LEADS)], F, 5.0, top="roof", side="wood_dark", lip="lip", deep=0.92); no_line_at(p, 15)
        for x in (18.6, 20.2):
            p.wire([(x, F + 0.14, LEADS + 0.004), (x, 5, LEADS + 0.004)], 0.35)
    joists([(15, LEADS), (24, LEADS), (27, BRIDGE), (31, BRIDGE)]); downpipe(21.2, 2.46, 15.06, LEADS, 2.2, 0.085)
    with S.part("parapet of the leads") as p:
        p.box(15, 21, 5.0, 5.3, 9, LEADS + 0.75, "brick", skip="b"); p.box(15, 21, 4.9, 5.4, LEADS + 0.75, LEADS + 0.9, "stone")
        p.box(15, 21, 5.3, 12, 9, LEADS - 0.05, "roof", skip="bf")
    with S.part("air shaft", floor=1) as p:                                # the dressing rooms breathe through it: sheet iron, louvres, a tin lid
        p.ground([(15, 13), (17, 13)], F, 1.7, deep=0.24, top="unit", side="deck", ends="b", rim="unit")
        p.box(15, 16.92, F + 0.08, 1.62, LEADS, 12.76, "unit_dark", skip="btl")
        p.box(15, 16.92, F + 0.05, F + 0.08, 12.52, 12.60, "deck", skip="kl"); p.box(15, 16.92, F + 0.05, F + 0.08, 10.10, 10.18, "deck", skip="kl")
        no_line_at(p, 15)                                                  # it leans against the chimney: it has no left end
        p.mark(rect(15.36, 16.64, 10.42, 12.34), F + 0.08, "frame", 0.01)
        for i in range(8):                                                 # its slats lean outwards, so that the rain runs off
            z = 10.52 + 0.225 * i
            p.extrude([(F - 0.02, z), (F + 0.07, z + 0.15), (F + 0.07, z + 0.12), (F - 0.02, z - 0.03)], "yz", 15.40, 16.60, "deck")
        p.bolts([(x, z) for x in (15.20, 16.80) for z in (10.6, 11.4, 12.2)], F + 0.08, 0.04, 0.5)
    with S.part("arm on the chimney", when=1) as p:                        # the last board hangs from it
        p.box(15.0, 20.0, 1.34, 1.44, 17.5, 17.6, "frame"); p.box(15.0, 15.08, 1.24, 1.54, 17.1, 19.5, "frame", skip="l")
        p.cyl((15.05, 1.39, 19.3), (19.6, 1.39, 17.58), 0.035, "frame", 6)
    lit_sign("sign over the leads", 17.55, 1.3, 15.95, 17.5, "FINALE", None, ((-0.26, -0.30), (-0.26, 0.10), (0.04, 0.10)), None, w=4.5)
    with S.part("lamp under the eaves", sun=0) as p:
        p.box(20.45, 21.0, 0.2, 0.32, 15.30, 15.38, "frame"); p.lathe(20.3, 0.26, [(0.42, 14.98), (0.36, 15.10), (0.12, 15.34), (0.05, 15.42)], "hall_teal", 16); p.lathe(20.3, 0.26, [(0.32, 14.93), (0.32, 15.0)], "lamp", 16)
    with S.part("lamp under the eaves, light", sun=0) as p:
        p.mark([(15.0, 13.0), (17.6, 10.0), (21.0, 10.0), (20.6, 14.95), (20.0, 14.95)], 0.9, "hall_cone")
    with S.part("lamp under the eaves, pool", sun=0, floor=1) as p:
        lit_floor(p, 19.0, 0.8, LEADS, 2.0, 1.9)


# ================================================================== the roof
def tile_rows(p, x0, x1, y0, y1, lift, line, step=0.78):
    """Rows of round tiles on a slope that looks at the viewer. line: the height at its foot, lift: how much higher its ridge is."""
    n = round((x1 - x0) / step)
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        p.wire([(x, y0 - 0.01, at(line, x) + 0.02), (x, y1 - 0.01, at(line, x) + lift + 0.02)], 0.34)
    for t in (0.34, 0.68):
        y = y0 + (y1 - y0) * t
        p.wire([(x, y - 0.012, at(line, x) + lift * t + 0.02) for x in [x0] + [q for q, _ in line if x0 < q < x1] + [x1]], 0.34)


def tiled(name, line, x0, x1, y0=4.6, y1=8.4, lift=2.7, mat="navy_edge"):
    """The slope of the roof behind the way, with a pale ridge."""
    pts = piece(line, x0, x1)
    with S.part(name) as p:
        for (a, za), (b, zb) in zip(pts, pts[1:]):
            p.poly([(a, y0, za), (b, y0, zb), (b, y1, zb + lift), (a, y1, za + lift)], mat)
        tile_rows(p, x0, x1, y0, y1, lift, pts)
        for (a, za), (b, zb) in zip(pts, pts[1:]):
            q = [(a, za + lift - 0.10), (b, zb + lift - 0.10), (b, zb + lift + 0.26), (a, za + lift + 0.26)]
            p.extrude(q, "xz", y1 - 0.16, y1 + 0.2, "navy")
        r = S.rng
        for _ in range(round((x1 - x0) / 2.6)):                            # newer tiles
            u = r.uniform(x0 + 0.3, x1 - 1.4); t = r.choice((0.0, 0.34, 0.68)); f = lambda v, k: (v, y0 + (y1 - y0) * k - 0.006, at(pts, v) + lift * k + 0.012)
            k = t + 0.33
            p.poly([f(u, t), f(u + 0.78, t), f(u + 0.78, k), f(u, k)], "navy_flake")


def roof():
    with S.part("roof, left", floor=1) as p:
        p.ground(UP_L[:-1] + [(45 + RIM, RIDGE)], F, 4.6, top="roof", ramp="roof", side="navy", lip="lip", deep=0.95, smooth=True, ends="ab", rim="stone")
        for x in (26, 28, 32.4, 35.4, 38.4, 41.4):
            p.wire([(x, F + 0.14, at(UP_L, x) + 0.005), (x, 4.6, at(UP_L, x) + 0.005)], 0.35)
    with S.part("roof, right", floor=1) as p:
        p.ground([(49 - RIM, RIDGE)] + piece(UP_R, 49, 66)[1:], F, 4.6, top="roof", ramp="roof", side="navy", lip="lip", deep=0.95, smooth=True, ends="a", rim="stone")
        p.ground(piece(UP_R, 66, 96), F, 9.0, top="floor", side="edge", lip="lip", deep=0.95, smooth=True)
        p.extrude([(60, 17.9), (66, 15.9), (66, 16), (60, 18)], "xz", 4.6, 9.0, "roof", back=False)
        for x in (51.6, 54.6, 57.6, 62, 64):
            p.wire([(x, F + 0.14, at(UP_R, x) + 0.005), (x, 4.6, at(UP_R, x) + 0.005)], 0.35)
        p.chips(66.4, 95, SHOP - RIM, F, "edge", 0.7, 0.25, seams=False)
        for x in (69.5, 73.0):
            p.wire([(x, F + 0.14, SHOP + 0.005), (x, 9, SHOP + 0.005)], 0.35)
    gutter(piece(UP_L, 21, 44.14)); gutter(piece(UP_R, 49.86, 66)); brink("roof, left edge", 45, 1, RIDGE, 4.6); brink("roof, right edge", 49, -1, RIDGE, 4.6); downpipe(66.45, F - 0.16, SHOP - 0.9, -9)
    tiled("tiles, left", UP_L, 23.0, 45.0); tiled("tiles, right", [(49, 18), (60, 18)], 49.0, 58.2)
    with S.part("ends of the tiles") as p:                                 # the hip on the left, the gable on the right
        p.poly([(21, 4.6, 16), (23, 4.6, 16), (23, 8.4, 18.7)], "navy")
        p.extrude([(4.6, 17.1), (8.4, 17.1), (8.4, 20.7), (4.6, 18.0)], "yz", 58.0, 58.2, "plaster")
        p.extrude([(4.3, 17.9), (8.5, 20.88), (8.5, 21.1), (4.3, 18.16)], "yz", 58.2, 58.42, "wood")
    dormer(33.2, 1, 2.3); dormer(39.0, 2, 1.8)
    with S.part("lightning rod") as p:
        p.cyl((30.0, 8.4, 20.8), (30.0, 8.4, 24.6), 0.045, "frame", 6); p.lathe(30.0, 8.4, [(0.02, 24.6), (0.14, 24.74), (0.02, 24.88)], "theatre_gold", 10); crescent(p, 30.0, 23.4, 0.42, 8.3, "theatre_gold")


def dormer(x, n, w):
    """A window in the tiles, lit: somebody has forgotten a lamp up there."""
    z, y0, y1, h = RIDGE, 5.0, 8.2, 1.75
    with S.part(f"dormer {n}") as p:
        p.box(x - w / 2, x + w / 2, y0, y1, z + 0.30, z + h, "plaster", skip="kb")                         # it grows out of the tiles, not out of the floor
        p.extrude([(x - w / 2 - 0.28, z + h - 0.10), (x + w / 2 + 0.28, z + h - 0.10), (x + w / 2 + 0.28, z + h + 0.06), (x, z + h + 0.86), (x - w / 2 - 0.28, z + h + 0.06)], "xz", y0 - 0.25, y1, "navy")
        p.mark([(x - w / 2 + 0.1, z + h + 0.02), (x + w / 2 - 0.1, z + h + 0.02), (x, z + h + 0.62)], y0 - 0.25, "wood_dark", 0.01)
        window(p, x - w / 2 + 0.32, z + 0.55, w - 0.64, h - 0.80, y0, "pane_lit", "frame", (2, 1), "coping")


def skylight():
    """The glass over the stage. The storm has broken its lower half: iron and teeth of glass, and the moon shines up."""
    x0, x1, y0, y1, z, lift = 45.0, 49.0, 4.6, 8.4, RIDGE, 2.7
    f = lambda x, t, up=0.0: (x, y0 + (y1 - y0) * t, z + lift * t + up)
    with S.part("skylight, glass", sun=0) as p:
        n = 4
        for i in range(n):
            a, b = x0 + 0.1 + (x1 - x0 - 0.2) * i / n, x0 + 0.1 + (x1 - x0 - 0.2) * (i + 1) / n
            p.poly([f(a, 0.5), f(b, 0.5), f(b, 1.0), f(a, 1.0)], "pane_dim" if i in (0, 2) else "pane_lit")
            if i in (0, 1, 3):                                             # teeth
                k = (0.18, 0.10, 0.34, 0.22)[i]
                p.poly([f(a, 0.5), f(a + (b - a) * 0.3, k), f(a + (b - a) * 0.52, 0.40), f(a + (b - a) * 0.8, k + 0.08), f(b, 0.5)], "pane_lit")
    with S.part("skylight, iron") as p:
        n = 4
        for i in range(n + 1):
            x = x0 + 0.05 + (x1 - x0 - 0.1) * i / n
            t = (0.0, 0.12, 0.40, 0.36, 0.0)[i]
            p.tube([f(x, t, 0.04 - (0.25 if 0 < i < n and t > 0.2 else 0)), f(x, min(t + 0.10, 0.5), 0.04), f(x, 1.0, 0.04)], 0.05, "frame", 6)
        for t in (0.5, 0.75):
            p.tube([f(x0, t, 0.05), f(x1, t, 0.05)], 0.045, "frame", 6)
        p.extrude([(x0 - 0.1, z + lift - 0.1), (x1 + 0.1, z + lift - 0.1), (x1 + 0.1, z + lift + 0.3), (x0 - 0.1, z + lift + 0.3)], "xz", y1 - 0.18, y1 + 0.22, "frame")
    with S.part("light out of the skylight", sun=0) as p:
        p.mark([(45.15, 18.0), (48.85, 18.0), (49.6, 22.2), (44.4, 22.2)], 4.55, "hall_cone"); p.mark([(45.8, 18.0), (48.2, 18.0), (48.7, 21.75), (45.3, 21.75)], 4.53, "hall_cone")
    with S.part("work lamp", sun=0) as p:                                  # on three legs beside the hole: from the left it burns where she lands, and it lights the long way down
        x, y = LAMP[0] + 0.24, 2.0
        spotlight(p, x, y - 0.25, LAMP[1] + 0.40, -1, 0.7, -59); p.cyl((x, y, RIDGE + 0.5), (x, y, LAMP[1] + 0.35), 0.045, "frame", 8)
        for a, b in ((-0.36, -0.24), (0.42, -0.24), (0.06, 0.42)):
            p.cyl((x, y, RIDGE + 0.72), (x + a, y + b, RIDGE + 0.02), 0.03, "frame", 6)
    with S.part("work lamp, pool", sun=0, floor=1) as p:
        lit_floor(p, 50.25, 0.3, RIDGE, 1.2, 1.5)
    with S.part("arm of the last sign", when=1) as p:                      # FINALE, over there: it hangs from the gangway of the great sign
        p.box(50.25, 53.7, 0.66, 0.78, 20.44, 20.54, "frame")
    lit_sign("sign beyond the skylight", 51.95, 0.62, 19.30, 20.44, "FINALE", None, None, None, w=3.3, h=1.10)      # no arrow: from the lighting bridge one sees it together with ACT 3, which points the other way
    jump_board("board at the skylight", 47.5, 19.75, 1.75, 1.95, 3.2, 49.5, RIDGE, 0.26)       # for those who come over the roof: down here


def opera():
    """The great sign on the roof, turned towards the stage door and towards us."""
    x0, x1, z, y = 51.2, 59.8, 21, 1.9
    gantry(S, "gangway of the sign", 52, 59, z, RIDGE, (52.9, 58.1), rail=False)
    with S.part("frame of the sign") as p:
        for x in (52.2, 55.5, 58.8):
            p.box(x - 0.12, x + 0.12, y + 0.5, y + 0.74, RIDGE, z + 4.4, "deck"); p.box(x - 0.28, x + 0.28, y + 0.35, y + 0.90, RIDGE, RIDGE + 0.14, "deck")
        for x in (53.4, 55.5, 57.6):                                       # lamps that shine up at it: each stands on the ledge on a short bent arm
            p.box(x - 0.16, x + 0.16, 0.36, 0.62, z, z + 0.05, "frame", skip="b")
            p.tube(bend([(x, 0.49, z + 0.04), (x, 0.49, z + 0.26), (x, 0.90, z + 0.33)], 0.10, 3), 0.045, "deck", 7)
            p.box(x - 0.36, x + 0.36, 0.86, 1.10, z + 0.24, z + 0.40, "deck", top="lamp")
    with S.part("sign on the roof") as p:
        top = [(x0, z + 0.55), (x1, z + 0.55), (x1, z + 3.5)] + [(55.5 + 2.6 * math.cos(math.radians(a)), z + 3.5 + 2.2 * math.sin(math.radians(a))) for a in range(0, 181, 12)] + [(x0, z + 3.5)]
        p.extrude(top, "xz", y, y + 0.5, "neon_box")
        q = [(a + (0.14 if a < 55.5 else -0.14) * (abs(a - 55.5) > 2.7), b + (0.14 if b < z + 1 else -0.14 if b >= z + 3.49 else 0)) for a, b in top]
        long = sum(math.dist(a, b) for a, b in zip(q, q[1:] + q[:1]))
        n, d, k = round(long / 0.42), 0.0, 0
        way = list(zip(q, q[1:] + q[:1]))
        for i in range(n):                                                 # bulbs all round
            s = long * i / n
            while s > d + math.dist(*way[k]):
                d += math.dist(*way[k]); k += 1
            a, b = way[k]; t = (s - d) / math.dist(a, b)
            p.mark(circle(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, 0.075, 8), y, "neon_c", 0.02)
    text("opera", "OPERA", 55.5, z + 1.10, 1.78, y, "neon_b", 0.16)
    with S.part("moon on the sign") as p:
        crescent(p, 55.35, z + 4.45, 0.82, y, "neon_c", 0.02)
    glow(z)


def glow(z):
    """At night the letters lay their light on the ledge, on the posts and on the wet roof. It has a hard edge, and in the wet it breaks up into strokes."""
    r, m = random.Random(7), "theatre_glow"
    with S.part("light of the sign", sun=0) as p:
        p.mark(rect(52.0, 59.0, z - RIM, z), -0.74, m, 0.012); p.mark([(52.02, z - 0.42), (58.98, z - 0.42), (58.98, z - RIM), (52.02, z - RIM)], -0.68, m, 0.012)
        for x, y in ((52.9, 0.88), (58.1, 0.88), (52.2, 2.4), (55.5, 2.4), (58.8, 2.4)):
            p.mark([(x - 0.12, RIDGE + 0.72), (x + 0.12, RIDGE + 0.94), (x + 0.12, z - 0.40), (x - 0.12, z - 0.40)], y, m, 0.012)
            if y > 1:
                p.mark(rect(x - 0.12, x + 0.12, z, z + 0.55), y, m, 0.012)
    with S.part("light of the sign, on the floor", sun=0, floor=1) as p:
        p.poly([(52.02, -0.60, z + 0.012), (58.98, -0.60, z + 0.012), (58.98, 1.28, z + 0.012), (52.02, 1.28, z + 0.012)], m)
        f = lambda x: at(UP_R, x) + 0.013
        p.poly([(a, b, RIDGE + 0.013) for a, b in ((49.9, F + 0.13), (60, F + 0.13), (60, 1.40), (59.2, 3.4), (51.5, 3.4))], m)
        p.poly([(60, F + 0.13, f(60)), (61.1, F + 0.13, f(61.1)), (60, 1.40, f(60))], m)
        a = 55.5 - letters_long("OPERA", 1.78) / 2
        for c in "OPERA":                                                  # every letter has a reflection of its own
            wide = letters_long(c, 1.78)
            for y, d, gap in ((-1.16, 0.15, 0.21), (-0.80, 0.17, 0.21), (-0.42, 0.19, 0.22), (0.0, 0.22, 0.24), (0.50, 0.26, 0.28), (1.08, 0.30, 0.34), (1.78, 0.36, 0.40), (2.60, 0.42, 0.44)):
                w = wide * r.uniform(0.30, 0.95); u = a + wide / 2 + r.uniform(-0.16, 0.16)
                v, e, s = y + r.uniform(-0.36, 0.36) * gap, d * r.uniform(0.55, 1.05), min(0.30, 0.36 * w)
                for i in range(2):                                         # each stroke ends in points
                    p.poly([(f, g, RIDGE + 0.018 + 0.002 * i) for f, g in ((u - w / 2 + s, v), (u + w / 2 - s, v), (u + w / 2, v + e / 2), (u + w / 2 - s, v + e), (u - w / 2 + s, v + e), (u - w / 2, v + e / 2))], m)
            a += wide + 0.22 * 1.78


# ================================================================== the workshop next door, and the way out
def workshop():
    """The house next door, cut open: here the scenery is painted. One sees it from the hoist, but nobody gets in from there."""
    x0, x1, y = 68.0, 75.6, 5.0                                            # its right wall stands before the thick wall at the end of the place (that begins at 75.75), so the room closes with a wall of its own
    with S.part("fire wall") as p:
        p.box(66, x0, F, 10.4, STAGE, SHOP - 0.9, "brick", skip="tb"); p.box(66, x0, F, 10.4, -9, STAGE, "brick", skip="tbl"); p.box(x1, 96, F, 6, 4.2, SHOP - 0.9, "brick", skip="tb")
        p.box(x0, x1, F, 6, 13.4, SHOP - 0.9, "under", skip="tk", bottom="warm_dark"); p.box(x0, 96, F, 6, -9, 4.2, "under", skip="bk", top="wood_dark"); p.box(x0, 96, F - 0.04, F, 0.9, 4.2, "brick", skip="k"); p.box(66, x1 + 3, F - 0.08, F, 0.62, 0.92, "stone", skip="k")
        no_line_at(p, x1, 1)                                               # the seams of floor and ceiling are drawn by the room itself, 0.05 further in
        for x, h in ((66.5, 1.8), (67.6, 1.1), (77.4, 1.5), (80.2, 2.0)):
            p.drip(x, SHOP - 0.95, F, h, "brick_drip")
        p.crack(67.2, 9.0, F, 0.9); p.mark(p.blot(66.7, 6.3, 0.5, 0.9, 18), F, "brick_flake")
        for a in (69.6, 73.0):                                             # the windows of its cellar, with bars
            p.box(a - 0.14, a + 1.94, F - 0.10, F, 1.56, 1.72, "stone", skip="k"); p.box(a - 0.06, a + 1.86, F - 0.07, F, 1.72, 3.24, "frame", skip="k"); p.mark(rect(a + 0.06, a + 1.74, 1.80, 3.14), F - 0.07, "pane_lit" if a < 72 else "pane_dim", 0.006)
            for i in range(1, 5):
                p.box(a + 0.36 * i - 0.03, a + 0.36 * i + 0.03, F - 0.13, F - 0.08, 1.72, 3.24, "frame", skip="k")
        for z in (4.2, 13.2):
            p.box(66, x0, F - 0.05, F, z, z + 0.24, "stone", skip="k")
    with S.part("workshop", sun=0, line=0.9) as p:
        p.box(x0, x1, y, y + 0.2, 4.2, 13.4, "warm", skip="kb"); p.box(x0, x0 + 0.05, F + 0.2, y, 4.2, 13.4, "warm_deep", skip="lbt"); p.box(x1 - 0.05, x1, F + 0.2, y, 4.2, 13.4, "warm_deep", skip="rbt")
        p.box(x0, x1 - 0.05, F + 0.2, y, 4.2, 4.26, "warm_floor", skip="kb"); p.mark(rect(x0, x1, 4.26, 5.9), y, "warm_shade", 0.01)
        for x in (70.8, 73.6):
            p.box(x - 0.12, x + 0.12, y - 0.2, y, 4.26, 13.4, "warm_dark", skip="kbt")
        p.box(x0, x1, y - 0.3, y, 12.3, 12.6, "warm_dark", skip="klr")
    with S.part("what they paint there", sun=0, line=0.95) as p:
        rays = [(72.2 + (3.35 if i % 2 else 2.55) * math.cos(math.pi * i / 14), 9.0 + (3.35 if i % 2 else 2.55) * math.sin(math.pi * i / 14)) for i in range(28)]
        p.extrude(rays, "xz", 4.42, 4.5, "warm_glare", back=False)                                        # the next piece: a sun, half painted
        p.extrude(circle(72.2, 9.0, 2.5, 44), "xz", 4.2, 4.4, "lantern", back=False)
        q = [(72.2 + 2.5 * math.cos(math.radians(a)), 9.0 + 2.5 * math.sin(math.radians(a))) for a in range(-148, 21, 8)]
        p.mark(q + [(73.6, 9.5), (72.6, 9.1), (71.8, 9.4), (71.0, 8.3), (70.4, 8.1)], 4.2, "warm_glare", 0.012)
        p.box(69.2, 75.4, 3.0, 4.0, 7.0, 7.12, "wood", bottom="wood_dark")                                 # a scaffold, paint pots, a bench
        for x in (69.4, 72.2, 75.0):
            p.box(x, x + 0.14, 3.1, 3.24, 4.26, 7.0, "wood")
        for a, b in ((69.5, 72.2), (75.1, 72.3)):
            p.extrude([(a, 4.4), (a, 4.6), (b, 6.95), (b, 6.75)], "xz", 3.3, 3.38, "wood")
        for x, m, h in ((70.0, "hall_teal", 0.4), (70.5, "banner", 0.36), (73.9, "theatre_gold", 0.42), (74.4, "cloth", 0.34)):
            p.cyl((x, 3.4, 7.12), (x, 3.4, 7.12 + h), 0.17, "unit", 14); p.cyl((x, 3.4, 7.12 + h), (x, 3.4, 7.14 + h), 0.15, m, 14)
        p.box(68.6, 70.6, 1.6, 2.4, 5.1, 5.24, "wood", bottom="wood_dark")
        for x in (68.7, 70.35):
            p.box(x, x + 0.14, 1.7, 2.3, 4.26, 5.1, "wood")
        for x, m, h in ((69.0, "cloth_b", 0.42), (69.45, "cloth_c", 0.32), (69.95, "vend", 0.4)):
            p.cyl((x, 2.0, 5.24), (x, 2.0, 5.24 + h), 0.16, m, 12)
        for i, (x, m) in enumerate(((74.45, "bone"), (74.8, "cloth_b"), (75.12, "bone"))):                  # rolled cloths in the corner
            p.cyl((x, 2.6 + 0.2 * i, 4.26), (x + 0.22, 3.4 + 0.2 * i, 6.6 - 0.3 * i), 0.17, m, 12)
        pendant(p, 72.2, 1.4, 11.6, 13.4, 0.6)
    with S.part("workshop, light", sun=0) as p:
        shine(p, 72.2, 1.4, 11.6, 4.26, 1.0, 6.6)


def end_of_the_way():
    """The roof of the workshop. The last piece of wall is still the theatre's: an awning, a warm lamp, a torn bill. From x 74.6 on everything belongs to the gate."""
    z = SHOP
    with S.part("edge of the workshop roof") as p:
        p.extrude([(64.3, z + 0.45), (66, z - 0.1), (66, 15), (96, 15), (96, z + 0.45)], "xz", 9.0, 9.3, "stone"); p.railing(61.9, 95, 9.15, z + 0.45, "rail", 0.95, 2.4, 0.05)
        p.box(66, 66.3, 4.6, 9.0, z, z + 0.45, "stone", skip="b")
    with S.part("cloths under a tarpaulin") as p:
        q = [(2.3, z), (2.36, z + 0.75), (2.9, z + 1.18), (3.7, z + 1.10), (4.2, z + 0.62), (4.3, z)]
        p.extrude(q, "yz", 66.8, 69.6, "hall_teal")
        for x in (67.7, 68.7):
            p.wire([(x, a - 0.012, b + 0.012) for a, b in q], 0.9)
        for y, h, m in ((2.75, 0.32, "bone"), (3.35, 0.32, "cloth_c"), (3.05, 0.78, "bone"), (3.85, 0.30, "cloth_b")):
            p.cyl((69.5, y, z + h), (70.3, y, z + h), 0.24, m, 14)
    with S.part("cloths under a tarpaulin, shadow", sun=0, floor=1) as p:
        shadow(p, 66.5, 70.6, 1.9, 4.7, z)
    with S.part("tank next door") as p:
        tank(p, 65.9, 12.6, z - 1, 1.6, 2.4, 3.4, "wood")
    a, b, y = 71.9, 74.4, 3.15
    with S.part("last wall") as p:
        p.box(a, b, y, y + 0.35, z, z + 3.9, "brick"); p.box(a - 0.07, b + 0.05, y - 0.06, y + 0.41, z + 3.9, z + 4.06, "stone"); p.box(a, b, y - 0.05, y, z, z + 0.32, "stone", skip="k")
        for x, h in ((a + 0.25, 0.9), (b - 0.2, 0.6)):
            p.drip(x, z + 3.9, y, h, "brick_drip")
        torn_bill(p, 72.40, z + 0.80, 1.50, 2.05, y)
    with S.part("awning") as p:                                            # it ends with a post on either side, before the gate and behind her
        p.extrude([(y, z + 3.84), (y, z + 3.70), (1.0, z + 3.22), (1.0, z + 3.36)], "yz", a - 0.30, b, "navy", side="navy_edge", sides=["navy_edge", "hall_dark", "navy_edge", "navy_edge"])
        for x in (a - 0.24, b - 0.18):
            p.box(x, x + 0.16, 1.06, 1.22, z, z + 3.26, "navy_edge"); p.box(x - 0.07, x + 0.23, 0.99, 1.29, z, z + 0.08, "navy", skip="b")
        for x in (a - 0.24, b - 0.18):
            p.extrude([(1.22, z + 2.66), (1.22, z + 2.84), (1.78, z + 3.42), (1.94, z + 3.42)], "yz", x + 0.03, x + 0.13, "navy_edge")
    with S.part("lamp over the bill", sun=0) as p:
        p.tube(bend([(73.15, y, z + 3.28), (73.15, 2.45, z + 3.40), (73.15, 2.35, z + 3.18)], 0.2, 4), 0.035, "frame", 7)
        p.lathe(73.15, 2.35, [(0.40, z + 2.92), (0.34, z + 3.03), (0.12, z + 3.18), (0.05, z + 3.24)], "hall_teal", 18); p.lathe(73.15, 2.35, [(0.31, z + 2.87), (0.31, z + 2.94)], "lamp", 18)
    with S.part("lamp over the bill, light", sun=0) as p:
        shine(p, 73.15, 2.30, z + 2.87, z, 0.55, 2.3); lit_wall(p, 73.15, y, z + 0.02, z + 3.2, 1.45, a + 0.02, b - 0.02)
    with S.part("lamp over the bill, pool", sun=0, floor=1) as p:
        lit_floor(p, 73.10, 1.5, z, 1.45, 1.5)
    with S.part("old moon") as p:                                          # it has hung over the stage for thirty years
        x, y, h, k = 69.3, 5.6, z + 1.35, 1.75
        p.extrude(circle(x, h, k, 40), "xz", y, y + 0.16, "bone"); p.extrude([circle(x, h, k + 0.07, 40), circle(x, h, k - 0.02, 40)], "xz", y - 0.03, y + 0.2, "wood")
        for u, v, w in ((-0.6, 0.6, 0.6), (0.5, 0.2, 0.8), (0.1, 1.1, 0.35)):
            p.mark(p.blot(x + u, h + v, w, w * 0.8, 16, 0.12), y, "sill", 0.01)
        p.mark([(x + 0.9, h + 1.5), (x + 0.2, h + 0.75), (x + 0.65, h + 0.6), (x + 0.45, h - 0.1), (x + 1.0, h + 0.55), (x + 0.75, h + 0.75), (x + 1.25, h + 1.22)], y, "wood_dark", 0.014)


# ================================================================== the town in the mist
def round_tower(p, x, y, r, top, low, ribs=11):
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
    r = S.rng
    how = dict(line=0.55, cast=0)
    with S.part("round tower", fog=0.10, **how) as p:
        round_tower(p, 66.0, 54, 8.0, 14.5, -12)
    with S.part("round tower further on", fog=0.22, **how) as p:
        round_tower(p, 14.0, 72, 10.0, 24.0, -12)
    with S.part("roofs in the mist", fog=0.16, **how) as p:
        for x0, x1, y, top, mat in ((-8, 3.5, 46, 8.6, "tower_a"), (3.5, 13, 50, 5.4, "tower_b"), (12, 25, 47, 13.6, "tower_a"), (25, 36, 52, 16.5, "tower_b"), (48, 59, 50, 9.0, "tower_a"), (71, 84, 47, 11.6, "tower_a"), (84, 96, 52, 17.0, "tower_b")):
            p.box(x0, x1, y, y + 8, -14, top, mat)
            for i in range(int((x1 - x0) / 2.3)):
                for z in range(-1, int(top) - 1, 3):
                    if r.random() < 0.6:
                        p.mark(rect(x0 + 0.8 + 2.3 * i, x0 + 1.9 + 2.3 * i, z, z + 1.3), y, "tower_win")
    with S.part("houses behind the alley", fog=0.42, line=0.7, cast=0) as p:
        for x0, x1, y, top, mat in ((0.5, 5.6, 20, 9.6, "plaster"), (6.4, 12.0, 24, 7.2, "wall"), (13.2, 22.6, 27, 12.0, "plaster")):
            p.box(x0, x1, y, y + 8, -8, top, mat); p.box(x0 - 0.15, x1 + 0.15, y - 0.2, y + 8.1, top, top + 0.4, "stone")
            for i in range(round((x1 - x0) / 2.4)):
                for z in range(1, int(top) - 1, 3):
                    p.mark(rect(x0 + 0.8 + 2.4 * i, x0 + 2.0 + 2.4 * i, z, z + 1.6), y, "eve_b" if r.random() < 0.3 else "pane")
    with S.part("houses behind the workshop", fog=0.30, line=0.7, cast=0) as p:
        for x0, x1, y, top, mat in ((79.0, 88.0, 17, 21.5, "plaster"), (58.4, 62.4, 26, 6.6, "wall"), (62.8, 71.0, 30, 9.4, "plaster"), (71.0, 77.0, 27, 18.6, "wall")):
            p.box(x0, x1, y, y + 7, -8, top, mat); p.box(x0 - 0.15, x1 + 0.15, y - 0.2, y + 7.1, top, top + 0.4, "stone")
            for i in range(round((x1 - x0) / 2.4)):
                for z in range(int(top) % 3, int(top) - 1, 3):
                    p.mark(rect(x0 + 0.8 + 2.4 * i, x0 + 2.0 + 2.4 * i, z, z + 1.6), y, "eve_b" if r.random() < 0.3 else "pane")


alley(); outer_wall(); dressing_room()
stage_house(); painted_night(); stage_frame(); curtain("curtain, left", 31.0, 35.4, -1); curtain("curtain, right", 53.0, 56.9, 1); beam(); wet_boards(); boat(); rock()
wing(); lighting_bridge(); gallery(); leads()
roof(); skylight(); opera(); workshop(); end_of_the_way(); quarter()

if __name__ == "__main__":
    S.save()
