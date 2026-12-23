"""Weapons simple enough to be redrawn as exact shapes: long smooth blades, a lacquered scabbard. Traced from the approved drawing,
in its pixels; art/weapons/plates.py fills them at full size, so an edge is one clean curve however long it is.

Every function gives a list of (colour, outline), the later ones on top. The line around the whole weapon is added by lay.py.
"""
import math

import numpy as np

INK = "#0c1016"
STEEL, SHADE, MID, DARK = "#f1eee6", "#b4b7b8", "#a3a5a4", "#7b7f80"
BLACK, SHINE = "#20242f", "#3c4152"
RED, RED2, CREAM, BROWN, BROWN2 = "#b9433a", "#8f3630", "#eedfc5", "#7a6548", "#54452f"


def curve(knots):
    """A smooth line through a few points, as a function of x."""
    x, y = np.array(knots, float).T
    n = len(x)
    h = np.diff(x)
    A, r = np.eye(n), np.zeros(n)
    for i in range(1, n - 1):
        A[i, i - 1:i + 2] = h[i - 1], 2 * (h[i - 1] + h[i]), h[i]
        r[i] = 6 * ((y[i + 1] - y[i]) / h[i] - (y[i] - y[i - 1]) / h[i - 1])
    m = np.linalg.solve(A, r)

    def f(q):
        i = int(np.clip(np.searchsorted(x, q) - 1, 0, n - 2))
        a, b = x[i + 1] - q, q - x[i]
        return (m[i] * a ** 3 + m[i + 1] * b ** 3) / (6 * h[i]) + (y[i] / h[i] - m[i] * h[i] / 6) * a + (y[i + 1] / h[i] - m[i + 1] * h[i] / 6) * b
    return f


def strip(top, low, x0, x1, n=60):
    xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
    return [(x, top(x)) for x in xs] + [(x, low(x)) for x in xs[::-1]]


def oval(cx, cy, rx, ry, n=40):
    return [(cx + rx * math.cos(math.tau * i / n), cy + ry * math.sin(math.tau * i / n)) for i in range(n)]


def rounded(x0, y0, x1, y1, r):
    out = []
    for cx, cy, a in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        out += [(cx + r * math.cos(math.radians(a + q)), cy + r * math.sin(math.radians(a + q))) for q in range(0, 91, 15)]
    return out


def long_handle():
    out = [(BLACK, rounded(8, 18.3, 174, 34.9, 2)), (SHINE, rounded(13, 18.3, 174, 22.0, 1))]
    out += [(CREAM, [(x - 4.2, 26.3), (x, 20.9), (x + 4.2, 26.3), (x, 31.7)]) for x in np.linspace(23.6, 161.9, 12)]
    out += [(MID, rounded(4.5, 18.0, 14, 35.4, 4)), (STEEL, rounded(6, 19.6, 13, 24.5, 2.4)), (INK, [(14, 18), (15.8, 18), (15.8, 35), (14, 35)])]
    return out + [(BROWN2, oval(178, 26.5, 5.2, 22.6)), (BROWN, oval(176.4, 26.5, 3.4, 20.6))]


def long_blade(upto=9.9, thick=1.2):
    """upto: the rest of it is in the scabbard, in cells from the guard."""
    top = curve([(184, 18.6), (260, 21.8), (340, 25.3), (420, 28.2), (500, 28.6), (580, 26.6), (660, 21.7), (730, 14.6), (775, 8.2), (801, 3.4)])
    low = curve([(184, 35.6), (260, 38.8), (340, 41.6), (420, 43.2), (500, 42.6), (580, 40.0), (660, 35.4), (730, 28.6), (764, 22.3), (782, 15.6), (794, 9.0), (801, 3.6)])
    mid = lambda x: (top(x) + low(x)) / 2
    t = lambda x: mid(x) - (mid(x) - top(x) - 1.6) * thick
    b = lambda x: mid(x) + (low(x) - mid(x) - 1.6) * thick
    end = next(x / 10 for x in range(7800, 8010) if b(x / 10) <= t(x / 10) + 0.1)          # where back and edge meet
    ridge = lambda x: t(x) + (b(x) - t(x)) * 0.36
    end = min(end, 184 + upto * 322)
    return [(STEEL, strip(t, b, 184, end, 90)), (SHADE, strip(t, ridge, 184, end - (12 if upto > 9 else 0), 90))]


def long_scabbard():
    p = lambda c: (lambda x: sum(k * ((x - 47) / 746) ** (3 - i) for i, k in enumerate(c)))
    top, low = p([-9.58, -42.48, 40.71, 86.43]), p([-18.16, -32.43, 32.07, 111.81])
    t, b = (lambda x: top(x) + 2.4), (lambda x: low(x) - 2.4)
    out = [(BLACK, strip(t, b, 49, 790)), (SHINE, strip(t, lambda x: t(x) + (b(x) - t(x)) * 0.30, 49, 772)), (INK, strip(t, b, 55.2, 57.0, 2))]
    x0 = 768
    y, r = (t(780) + b(780)) / 2, (b(780) - t(780)) / 2
    out += [(MID, strip(t, b, x0, 780, 6)), (MID, oval(780, y, 11, r)), (STEEL, rounded(x0 + 2, y - r + 1.4, 787, y - r + 6.2, 2)), (INK, strip(t, b, x0 - 1.8, x0, 2))]
    for x in (75, 299.5, 545.5):                              # three turns of red cord
        up, dn = t(x + 10) - 2.6, b(x + 10) + 2.6
        out.append((INK, rounded(x - 1.2, up, x + 21.2, dn, 2)))
        for i in range(3):
            q = x + 0.2 + i * 6.8
            out += [(RED, rounded(q, up, q + 5.6, dn, 2.2)), (RED2, rounded(q, dn - 8.5, q + 5.6, dn, 2.2)), (RED2, [(q, dn - 8.5), (q + 5.6, dn - 8.5), (q + 5.6, dn - 4), (q, dn - 4)])]
    return out


def moved(shapes, by, to):
    return [(c, [(x * by + to[0], y * by + to[1]) for x, y in p]) for c, p in shapes]


def bent(shapes, by, at):
    """Turned about a point by some degrees."""
    c, s = math.cos(math.radians(by)), math.sin(math.radians(by))
    return [(col, [(at[0] + (x - at[0]) * c - (y - at[1]) * s, at[1] + (x - at[0]) * s + (y - at[1]) * c) for x, y in p]) for col, p in shapes]


def long_closed():
    k = 322 / 350                                             # the scabbard is drawn a little larger than the sword
    return moved(long_scabbard(), k, (183 - 48 * k, 26.6 - 99.3 * k)) + bent(long_handle(), 6, (182, 26.5))


GRIP, GRIP2, GRIP3 = "#74503f", "#4f3529", "#3a261e"
GREEN, GREEN2, GREEN3 = "#4d706b", "#34504d", "#22312f"
BONE, BONE2 = "#eee0ca", "#aaa294"


def bar(a, b, wide, end=None):
    """A straight bar from a to b, as wide at b as `end` says."""
    (x, y), (u, v), end = a, b, wide if end is None else end
    d = math.hypot(u - x, v - y)
    n = (-(v - y) / d, (u - x) / d)
    return [(x + n[0] * wide / 2, y + n[1] * wide / 2), (u + n[0] * end / 2, v + n[1] * end / 2), (u - n[0] * end / 2, v - n[1] * end / 2), (x - n[0] * wide / 2, y - n[1] * wide / 2)]


def whip_grip():
    """Handle, winch and crank. The blade is not here: its plates run on a cable, and the game draws them wherever they fly."""
    out = [(GRIP, rounded(74, 56, 203, 88.6, 1)), (GRIP2, rounded(74, 79, 203, 88.6, 1))]
    for x in range(88, 190, 19):                              # the leather strips cross
        out += [(GRIP3, bar((x, 56), (x + 13, 88.6), 2.6)), (GRIP3, bar((x + 13, 56), (x, 88.6), 2.6))]
    out += [(INK, rounded(77, 53, 82, 91.6, 2)), (GRIP, rounded(59.5, 51.6, 78.5, 92.6, 7)), (GRIP2, rounded(60.5, 80, 78, 92.6, 6))]
    out += [(INK, rounded(190, 53, 206, 91.6, 3)), (GRIP2, rounded(193, 55, 206, 89.6, 2))]
    # the crank
    out += [(INK, bar((221, 37), (272, 11), 13, 11)), (GREEN, bar((236, 29.5), (272, 11), 7.4, 6.4)), (INK, oval(222.5, 35.5, 12.5, 12.5)), (MID, oval(222.5, 35.5, 9.4, 9.4)), (STEEL, bar((222.5, 35.5), (238, 28), 9, 7)), (INK, oval(222.5, 35, 2.8, 2.8))]
    out += [(INK, oval(272.5, 10.5, 9.4, 9.4)), (GREEN, oval(272.5, 10, 6.8, 6.8))]
    # the winch
    out += [(INK, oval(234.5, 75, 38.9, 38.9, 72)), (GREEN2, oval(234.5, 75, 37.6, 37.6, 72)), (GREEN3, oval(234.5, 77, 35.8, 35.8, 72)), (GREEN, oval(234.2, 73, 35.2, 34.8, 72)), (GREEN3, oval(234, 73.4, 29.6, 29.6, 72)), (GREEN, oval(234, 73, 27.6, 27.6, 72))]
    for x, y in ((234, 53.4), (234, 92.8), (214.2, 73), (253.8, 73)):
        out += [(INK, oval(x, y, 4.9, 4.9, 20)), (STEEL, oval(x, y, 3.4, 3.4, 20))]
    return out


def whip_plate(last=False):
    """One arrowhead of the blade, 100 long, pointing right: a hollow back with two barbs, a small eye for the cable."""
    n = 14
    long = 118 if last else 100
    up = [(2 + (long - 2) * i / n, -41 * (1 - (i / n) ** (1.55 if not last else 1.25)) - (0 if last else 3.0 * (i / n) ** 2)) for i in range(n + 1)]
    down = [(x + (3 if i < 3 else 0), -y) for i, (x, y) in enumerate(up)]
    notch = (22, 0)
    body = up + down[::-1] + [notch]
    shade = down + [(long - 1, 0 if last else 1.5)] + [(2 + (long - 2) * i / n, 41 * (1 - (i / n) ** 1.25) * 0.44) for i in range(n - 1, 1, -1)] + [(16.2, 12)]
    return [(BONE, body), (BONE2, shade), (INK, oval(28, 0, 7.2, 7.2, 20)), (MID, oval(28, 0, 4.2, 4.2, 20))]


def whip_shut():
    """All of it closed, as a sword: how it hangs on her back."""
    k, x0, y0 = 398 / 417, 234.5, 73                          # its plates lie as game/src/chain.gd lays them
    out = []
    for i in range(14):
        out += moved(ringed(whip_plate(i == 13), 4.4), k, (x0 + (0.115 + 0.092 * i) * 398 - 28 * k, y0))
    return out + whip_grip()


def ringed(shapes, wide):
    """With its own line around it, for a shape that lies on another one of the same plate."""
    body = shapes[0][1]
    return [(INK, bar(a, b, wide)) for a, b in zip(body, body[1:] + body[:1]) if math.dist(a, b) > 0.01] + [(INK, oval(x, y, wide / 2, wide / 2, 10)) for x, y in body] + shapes


HILT, HILT2, BRASS, BRASS2 = "#5c382e", "#3c241e", "#73603f", "#a28a5c"


def katana_handle():
    """The sword she starts with, 600 pixels to a cell; the origin is where her fist holds it."""
    out = [(HILT, rounded(-129, -11, 43, 10, 1)), (HILT2, [(-129, 4), (43, 4), (43, 10), (-129, 10)])]
    out += [(BRASS2, [(x - 5, -0.5), (x, -6.5), (x + 5, -0.5), (x, 5.5)]) for x in range(-112, 40, 19)]
    out += [(INK, [(-127, -12), (-124.6, -12), (-124.6, 11), (-127, 11)]), (BRASS, rounded(-141, -12, -126.6, 11, 4))]
    return out + [(BRASS, oval(48.5, 0, 7.0, 29)), (BRASS2, oval(46.6, 0, 3.4, 26))]


def katana_curve(tip=744):
    return lambda x: -33 * ((x - 54) / (tip - 54)) ** 2


def katana():
    bow = katana_curve()
    top, low = (lambda x: bow(x) - 9.6), (lambda x: bow(x) + 21.6 - 31.2 * max(0.0, (x - 664) / 80) ** 1.8)
    shade = lambda x: top(x) + (low(x) - top(x)) * 0.24
    return [("#f0e9dd", strip(top, low, 54, 744, 90)), ("#cdc6bb", strip(top, shade, 54, 728, 90))] + katana_handle()


def katana_shut():
    bow = katana_curve()
    top, low = (lambda x: bow(x) - 14), (lambda x: bow(x) + 25)
    out = [(BLACK, strip(top, low, 54, 758, 60)), (SHINE, strip(lambda x: top(x) + 3, lambda x: top(x) + 13, 64, 742, 60))]
    y = bow(752) + 5.5
    out += [(INK, strip(top, low, 726, 729, 2)), (BRASS, strip(top, low, 729, 756, 8)), (BRASS, oval(756, y, 12, 19.5)), (BRASS2, strip(lambda x: top(x) + 3, lambda x: top(x) + 10, 731, 754, 4))]
    out += [(INK, strip(top, low, 78, 81, 2)), (BRASS, strip(top, low, 56, 78, 4)), (BRASS2, strip(lambda x: top(x) + 3, lambda x: top(x) + 10, 58, 77, 3))]
    return out + katana_handle()


CHAIN, CHAIN2, PIN = "#353435", "#232224", "#8b8785"
METAL, METAL2, METAL3, TOOTH = "#b9b1ad", "#948f8c", "#e3d9d2", "#efe6dd"


def motor_chain(phase=0.0, teeth=1.0, every=72.0):
    """The bar of the motor sword with its running chain. The chain comes out under the engine, goes forward along the lower edge, round
    the nose and back on top, the hooks ahead. phase: how far it has run, 0 to 1 from one hook to the next. None: the bar alone."""
    cx, cy, r, back = 862, 179.5, 39.0, 336                   # the nose, the middle of the chain, and where it goes in under the engine
    low, arc = cx - back, math.pi * r

    def at(s, n=0.0):
        """s along the way of the chain, n away from the bar."""
        if s < low:
            return back + s, cy + r + n
        if s < low + arc:
            a = math.pi / 2 - (s - low) / r
            return cx + (r + n) * math.cos(a), cy + (r + n) * math.sin(a)
        return cx - (s - low - arc), cy - r - n

    whole = low + arc + (cx - 384)
    out = []
    hook = [(-9, 5), (-11, 14), (-7, 23), (2, 29.5), (13, 32), (24, 31), (35, 26.5), (25, 25.5), (17, 21.5), (11.5, 14.5), (9.5, 5)]
    dark = [(35, 26.5), (25, 25.5), (17, 21.5), (11.5, 14.5), (9.5, 5), (3.5, 5), (6, 15), (12.5, 23), (22, 27.6)]
    s = 34 + phase * every if phase is not None else whole
    ends = []
    while s < whole - 38:
        if s > 30:
            shape = lambda pts: [at(s + t * teeth, 4 + (n - 4) * teeth) for t, n in pts]
            out += [(TOOTH, shape(hook)), (METAL, shape(dark))]
            ends.append((INK, [at(s + t * teeth, n) for t, n in ((-12, 7), (-6, 7), (0, 7), (6, 7), (12, 7), (12, 11.5), (6, 11.5), (0, 11.5), (-6, 11.5), (-12, 11.5))]))
        s += every
    out += ends
    body = lambda n, x0: [(x0, cy - r - n)] + [at(low + arc * (1 - i / 24), n) for i in range(25)] + [(x0, cy + r + n)]
    out += [(CHAIN, body(9.5, back)), (CHAIN2, [(back, cy + r - 9.5), (cx, cy + r - 9.5), (cx, cy + r - 3), (back, cy + r - 3)])]
    s = 34 + phase * every - every if phase is not None else whole
    while s < whole:                                          # two rollers for every hook
        for d in (every * 0.36, every * 0.64):
            if 4 < s + d < whole:
                x, y = at(s + d)
                out += [(CHAIN2, oval(x, y, 8.0, 8.0, 18)), (PIN, oval(x, y, 4.9, 4.9, 16))]
        s += every
    out += [(INK, body(9.5 - 21.5, back)), (METAL, body(-14.0, back))]
    top, bot = cy - r + 14, cy + r - 14
    out += [(METAL2, [(back, top), (512, top), (430, bot), (back, bot)]), (METAL2, [(690, top), (786, top), (692, bot), (606, bot)])]
    out += [(METAL3, [(back, top), (cx + 6, top), (cx + 14, top + 4.6), (back, top + 4.6)])]
    for y in (cy - 14, cy + 15):
        out += [(INK, oval(cx + 3, y, 7.0, 7.0, 20)), (METAL2, oval(cx + 3, y, 4.2, 4.2, 20))]
    return out


SHAPES = {"long": lambda: long_blade() + long_handle(), "long_sheath": long_scabbard, "long_closed": long_closed,
          "long_half": lambda: long_blade(0.44) + long_handle(), "long_last": lambda: long_blade(0.22) + long_handle(),
          "katana": katana, "katana_shut": katana_shut, "whip_shut": whip_shut, "whip": whip_grip, "whip_plate": whip_plate, "whip_tip": lambda: whip_plate(True),
          "chain": lambda: motor_chain(None), "chain_a": lambda: motor_chain(0.0, 1.3), "chain_b": lambda: motor_chain(1 / 3, 1.3), "chain_c": lambda: motor_chain(2 / 3, 1.3)}
