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


SHAPES = {"long": lambda: long_blade() + long_handle(), "long_sheath": long_scabbard, "long_closed": long_closed,
          "long_half": lambda: long_blade(0.44) + long_handle(), "long_last": lambda: long_blade(0.22) + long_handle()}
