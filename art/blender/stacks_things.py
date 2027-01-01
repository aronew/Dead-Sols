"""The small real things of the container yard: lamps, windows with somebody behind them, washing, plants in tins, bicycles, a cat, carps of cloth and
of light. Every function builds into a part or makes its own."""
import json
import math
import os
import random

from place_kit import bend, circle, rect, rounded
from stacks_parts import B, F, H, T, ribs
from stacks_people import folk

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


# ================================================================== light
def bulbs(S, name, a, b, drop, n, size=0.075, row=T + "c_lamp", posts=(), foot=None):
    """Bare bulbs on a cable that hangs from a to b. posts: where a stick carries it, foot: the height those stand on."""
    at = lambda t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t - drop * 4 * t * (1 - t))
    with S.part(name + ", cable", line=0.9, sun=0, cast=0) as p:
        p.wire([at(i / 14) for i in range(15)], 0.8)
        for x in posts:
            p.box(x - 0.04, x + 0.04, a[1] - 0.04, a[1] + 0.04, foot, a[2] + 0.06, T + "rail", skip="b")
    with S.part(name + ", bulbs", line=0, sun=0, cast=0) as p:
        for i in range(n):
            x, y, z = at((i + 0.5) / n)
            p.mark([(x + size * u, z - 0.05 - size * v) for u, v in ((-0.5, 0), (-0.95, 0.9), (-0.55, 1.9), (0.55, 1.9), (0.95, 0.9), (0.5, 0))], y - 0.03, row)


def paper_lantern(p, x, y, top, r=0.3, high=0.8, rows=("lan_hot", "lan", "lan_d"), cord=0.25, n=12):
    """A paper lantern with its light in the middle of it."""
    z1 = top - cord; z0 = z1 - high
    p.wire([(x, y, top), (x, y, z1)], 0.7)
    prof = [(r * k, z0 + high * t) for k, t in ((0.55, 0.0), (0.88, 0.16), (1.0, 0.36), (1.0, 0.64), (0.88, 0.84), (0.55, 1.0))]
    p.lathe(x, y, prof, T + rows[1], n, sides=[T + rows[2], T + rows[1], T + rows[0], T + rows[1], T + rows[2]])
    for q in (prof[0], prof[-1]):
        p.box(x - r * 0.6, x + r * 0.6, y - r * 0.6, y + r * 0.6, q[1] - 0.05, q[1] + 0.05, T + "c_ink")
    for q in prof[1:-1]:
        p.wire([(x + q[0] * 1.02 * math.cos(math.radians(a)), y - q[0] * 1.02 * math.sin(math.radians(a)), q[1]) for a in range(20, 161, 28)], 0.35)


def strip_lamp(p, x0, x1, y, z, row=T + "c_lamp"):
    """A long lamp under a ceiling: its case and its tube."""
    p.box(x0 - 0.08, x1 + 0.08, y - 0.02, y + 0.16, z, z + 0.08, T + "c_metal_d", skip="k"); p.box(x0, x1, y, y + 0.12, z - 0.09, z, row, skip="kt")


def cone(p, x, z0, z1, w0, w1, y, rows=("sod_b", "sod")):
    """The light under a lamp as two hard-edged leaves: from the height z1, w1 wide there, down to z0, w0 wide."""
    for k, row in zip((1.0, 0.6), rows):
        p.mark([(x - w0 * k, z0), (x + w0 * k, z0), (x + w1 * k, z1), (x - w1 * k, z1)], y - 0.01 * (1 - k), T + row)


# ================================================================== behind windows
def someone(p, who, x, z, high, y, way=1, rows=("c_shape", "c_shape_b")):
    """Somebody from art/blender/stacks_people.py, dark against the light of the room."""
    folk(lambda tone, L: p.mark(L, y - 0.02 * tone, T + rows[tone]), who, x, z, high, way)


def drape(p, x0, x1, z0, z1, y, rows=("c_low", "c_dim"), pitch=0.16):
    """A curtain in folds; its lower edge is not straight."""
    n = max(2, round((x1 - x0) / pitch))
    for i in range(n):
        a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
        p.mark([(a, z0 + 0.03 * (i % 2)), (b, z0 + 0.03 * ((i + 1) % 2)), (b, z1), (a, z1)], y, T + rows[i % 2])


def pot_plant(p, x, z, high, y, n=9, row="c_shape", pot="c_shape_b"):
    """A plant in its pot behind a pane."""
    p.mark([(x - 0.13 * high, z), (x + 0.13 * high, z), (x + 0.17 * high, z + 0.27 * high), (x - 0.17 * high, z + 0.27 * high)], y - 0.02, T + pot)
    for i in range(n):
        t = math.radians(24 + 132 * i / (n - 1)); l = high * (0.58 if i % 2 else 0.76)
        q = lambda u, v: (x + math.cos(t) * l * u - math.sin(t) * v, z + 0.25 * high + math.sin(t) * l * u + math.cos(t) * v - 0.16 * l * u * u)
        p.mark([q(0, 0), q(0.45, -0.06 * high), q(1, 0), q(0.45, 0.06 * high)], y - 0.001 * i, T + row)


def room_lamp(p, x, top, drop, y, w=0.2):
    """A lamp that hangs in a room, seen through its window."""
    z = top - drop
    p.mark(rect(x - 0.012, x + 0.012, z, top), y, T + "c_shape"); p.mark([(x - w, z - 0.14), (x + w, z - 0.14), (x + w * 0.35, z), (x - w * 0.35, z)], y - 0.01, T + "c_shape"); p.mark(rect(x - w * 0.62, x + w * 0.62, z - 0.18, z - 0.14), y - 0.01, T + "c_lamp")


def cat(p, x, z, k, y, row=T + "c_shape", way=1, eyes=None):
    """It sits and looks. k: how high."""
    q = lambda L: [(x + way * u * k, z + v * k) for u, v in L]
    p.mark(q([(-0.26, 0), (0.26, 0), (0.27, 0.16), (0.18, 0.44), (0.17, 0.60), (0.24, 0.72), (0.25, 0.86), (0.235, 1.02), (0.13, 0.93), (0.02, 0.93), (-0.08, 1.02), (-0.10, 0.84), (-0.08, 0.68), (-0.16, 0.48), (-0.28, 0.26)]), y, row)
    p.mark(q([(-0.24, 0), (-0.24, 0.10), (-0.46, 0.14), (-0.56, 0.30), (-0.50, 0.44), (-0.60, 0.40), (-0.66, 0.26), (-0.52, 0.04)]), y, row)
    if eyes:
        for u in (0.02, 0.15):
            p.mark(q([(u - 0.03, 0.80), (u, 0.775), (u + 0.03, 0.80), (u, 0.825)]), y - 0.008, eyes)


def asleep(p, x, z, k, y, row, dark):
    """The cat again, rolled up. k: how long."""
    q = lambda L: [(x + u * k, z + v * k) for u, v in L]
    p.mark(q([(-0.5, 0), (0.5, 0), (0.55, 0.14), (0.42, 0.33), (0.16, 0.42), (-0.14, 0.41), (-0.25, 0.36), (-0.31, 0.47), (-0.37, 0.36), (-0.47, 0.37), (-0.50, 0.46), (-0.58, 0.32), (-0.60, 0.16)]), y, row)
    p.mark(q([(-0.35, 0.02), (0.44, 0.02), (0.46, 0.08), (0.1, 0.11), (-0.3, 0.09)]), y - 0.006, dark)


def window(p, x, z, w, h, y, r, bars=1, blind=0.0, who=None, lit="c_warm", things=True, sill=True):
    """A lit window in a wall of steel. who: somebody in it, (name in stacks_people.py, where in shares of the width, how high, 1 or -1: which way they look).
    bars: how many, or where they are, in shares of the width. Who stands there is clearly nearer than the light and clearly behind the bars: with less room between
    them the lines of the one show through the other."""
    p.mark(rect(x - 0.13, x + w + 0.13, z - 0.13, z + h + 0.13), y, T + "c_bar"); p.mark(rect(x, x + w, z, z + h), y - 0.008, T + lit)
    if lit == "c_warm":
        p.mark(rect(x, x + w, z + h * 0.86, z + h), y - 0.012, T + "c_hot")
    if things:
        u = x
        while u < x + w - 0.16:                                              # what stands on the sill and on the shelf inside
            k = min(x + w - u, r.uniform(0.14, 0.42)); g = r.uniform(0.07, 0.24) * h
            p.mark(rect(u, u + k, z, z + g), y - 0.016, T + r.choice(("c_dim", "c_low", "c_low"))); u += k + r.choice((0.0, 0.0, 0.12, 0.3))
    if who is not None:
        someone(p, who[0], x + w * who[1], z, who[2], y - 0.07, who[3])
    if blind:
        p.mark(rect(x, x + w, z + h * (1 - blind), z + h), y - 0.028, T + "c_dim")
        for i in range(1, round(blind * h / 0.14)):
            p.wire([(x, y - 0.04, z + h - 0.14 * i), (x + w, y - 0.04, z + h - 0.14 * i)], 0.3)
    for t in ([i / (bars + 1) for i in range(1, bars + 1)] if isinstance(bars, int) else bars):
        u = x + w * t; p.mark(rect(u - 0.035, u + 0.035, z, z + h), y - (0.13 if who or not isinstance(bars, int) else 0.034), T + "c_bar")
    if sill:
        p.box(x - 0.22, x + w + 0.22, y - 0.22, y, z - 0.21, z - 0.12, T + "plate_b", skip="k")


def door_warm(p, x, z, w, h, y):
    """A door that stands open: the lit room behind it, a shelf, a curtain of strings."""
    p.mark(rect(x - 0.13, x + w + 0.13, z, z + h + 0.13), y, T + "c_bar"); p.mark(rect(x, x + w, z, z + h), y - 0.008, T + "c_warm"); p.mark(rect(x, x + w, z, z + h * 0.18), y - 0.012, T + "c_dim")
    p.mark(rect(x + w * 0.55, x + w, z + h * 0.18, z + h * 0.52), y - 0.014, T + "c_low"); p.mark(rect(x + w * 0.60, x + w, z + h * 0.52, z + h * 0.62), y - 0.016, T + "c_shape_b")
    n = round(w / 0.13)
    for i in range(n):
        u = x + w * (i + 0.5) / n; p.mark(rect(u - 0.028, u + 0.028, z + h * (0.56 + 0.05 * ((i * 5) % 3)), z + h), y - 0.022, T + ("c_red" if i % 3 == 1 else "c_paper_b"))


def opened(S, name, x0, x1, z0, hue, holes, y0=2.9, y1=7.0, high=4.0, pitch=0.5):
    """A container with pieces cut out of its long side. holes: (from x, to x, from height, to height)."""
    e, z1 = 0.05, z0 + high
    a, b = x0 + e, x1 - e
    with S.part(name) as p:
        p.extrude([rect(a, b, z0 + 0.03, z1 - 0.03)] + [rect(*q) for q in holes], "xz", y0 + 0.07, y0 + 0.20, T + hue, side=T + "c_bar", back=False)
        p.box(a, b, y0 + 0.2, y1, z0 + 0.03, z1 - 0.03, T + hue, skip="fkb")
        for u in (a, b - 0.24):
            p.box(u, u + 0.24, y0, y0 + 0.07, z0 + 0.03, z1 - 0.03, T + hue, skip="ktb")
        p.box(a, b, y0, y0 + 0.07, z1 - 0.21, z1 - 0.03, T + hue, skip="k")
        n = round((b - a - 0.48) / pitch)
        for i in range(n):
            u = a + 0.24 + (i + 0.5) * (b - a - 0.48) / n
            lo = z0 + 0.1
            for h0, h1 in sorted((q[2], q[3]) for q in holes if q[0] - 0.14 < u < q[1] + 0.14) + [(z1 - 0.21, z1)]:
                if h0 - lo > 0.1:
                    p.mark(rect(u - 0.095, u + 0.095, lo, min(h0 - 0.05, z1 - 0.21)), y0 + 0.07, T + hue + "_r")
                lo = h1 + 0.05


def steps(p, x0, x1, z0, z1, y, lamps, rows=("c_wall_d", "c_wall", "c_wall_b", "c_wall_a"), spread=1.5, foot=0.0):
    """A wall in lamp light: dark where no lamp reaches, then two or three hard steps. lamps: their x, or (x, height) for one that hangs lower than the ceiling."""
    h = z1 - z0
    p.mark(rect(x0, x1, z0, z1), y, T + rows[0])
    for k, (wide, low) in enumerate(((1.0, foot), (0.70, foot + 0.17), (0.40, foot + 0.45))[:len(rows) - 1]):
        for q in lamps:
            x, top = q if isinstance(q, tuple) else (q, z1)
            a, b = spread * h * 0.62 * wide, spread * h * 0.30 * wide
            L = [(x - a, z0 + h * low), (x + a, z0 + h * low), (x + b, top), (x - b, top)]
            L = clip(L, x0, x1)
            if len(L) > 2:
                p.mark(L, y - 0.006 * (k + 1), T + rows[k + 1])


def clip(L, x0, x1):
    """A convex outline cut off at x0 and x1."""
    for at, s in ((x0, 1), (x1, -1)):
        out = []
        for (ax, az), (bx, bz) in zip(L, L[1:] + L[:1]):
            a, b = (ax - at) * s, (bx - at) * s
            if a >= 0:
                out.append((ax, az))
            if a * b < 0:
                t = a / (a - b); out.append((ax + (bx - ax) * t, az + (bz - az) * t))
        L = out
    return L


def room(S, name, x0, x1, z0, z1, y0, y1, lamps, rows=("c_wall_d", "c_wall", "c_wall_b", "c_wall_a"), floor="c_wall_d", ceil="c_roof_b", spread=1.5):
    """The inside of such a hole: back wall, sides, ceiling, floor."""
    with S.part(name + ", inside", line=0.6, sun=0, cast=0) as p:
        p.poly([(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)], T + rows[1]); p.poly([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)][::-1], T + rows[1])      # they look into the room
        p.poly([(x0, y0, z1), (x0, y1, z1), (x1, y1, z1), (x1, y0, z1)], T + ceil); p.poly([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], T + floor)
    with S.part(name + ", light on the wall", line=0, sun=0, cast=0) as p:
        steps(p, x0, x1, z0, z1, y1 - 0.01, lamps, rows, spread)


def goods(p, x0, x1, z, y, r, kinds="bbjbtj", high=0.42):
    """Bottles, jars and tins side by side on a shelf."""
    x = x0
    while x < x1 - 0.1:
        k, w, h = r.choice(kinds), r.uniform(0.10, 0.17), high * r.uniform(0.72, 1.0)
        row = T + r.choice(("b_green", "b_red", "b_blue", "b_cream", "b_amber", "b_green", "b_cream", "c_shape_b"))
        if k == "b":
            p.mark([(x, z), (x + w, z), (x + w, z + h * 0.58), (x + w * 0.66, z + h * 0.74), (x + w * 0.66, z + h), (x + w * 0.34, z + h), (x + w * 0.34, z + h * 0.74), (x, z + h * 0.58)], y, row)
            if r.random() < 0.5:
                p.mark(rect(x, x + w, z + h * 0.18, z + h * 0.40), y - 0.005, T + "b_cream")
        elif k == "j":
            w *= 1.5; p.mark(rounded(x, x + w, z, z + h * 0.62, 0.03, 2), y, row); p.mark(rect(x + 0.01, x + w - 0.01, z + h * 0.55, z + h * 0.66), y - 0.005, T + "c_metal_t_q")
        else:
            w *= 1.3; p.mark(rect(x, x + w, z, z + h * 0.5), y, row); p.mark(rect(x, x + w, z + h * 0.12, z + h * 0.30), y - 0.005, T + "c_paper_b")
        x += w + r.choice((0.02, 0.03, 0.05, 0.05, 0.22))


def shelf(p, x0, x1, z, y, deep=0.3, row=T + "c_wood_b"):
    p.box(x0, x1, y - deep, y, z - 0.06, z, row, skip="k", bottom=T + "c_wood_d")


# ================================================================== on the walls and before them
def washing(S, name, x0, x1, y, z, drop, seed, swing=4.2, start=0.4, rows=("cloth_a", "cloth_b", "cloth_c", "cloth_a", "cloth_b"), fog=0.0):
    """A line with washing on it that moves a little."""
    r = random.Random(seed)
    at = lambda x: z - drop * 4 * ((x - x0) / (x1 - x0)) * (1 - (x - x0) / (x1 - x0))
    with S.part(name + ", line", sun=0, cast=0, fog=fog) as p:
        p.wire([(x0 + (x1 - x0) * i / 12, y, at(x0 + (x1 - x0) * i / 12)) for i in range(13)], 0.8)
    with S.part(name, swing=(z, 0.025, swing, seed % 3), line=0.8, fog=fog) as p:
        x, k = x0 + start, 0
        while x < x1 - 0.9:
            row, kind, q, g = T + rows[k % len(rows)], "stwps"[(k + seed) % 5], at(x + 0.4), r.uniform(0.9, 1.08)
            if kind == "s":
                w, L = 0.86 * g, [(0.22, 0), (0.38, -0.06), (0.62, -0.06), (0.78, 0), (1.12, -0.30), (0.98, -0.52), (0.80, -0.38), (0.82, -1.0), (0.20, -1.04), (0.20, -0.38), (0.02, -0.52), (-0.12, -0.30)]
            elif kind == "t":
                w, L = 0.52 * g, [(0, 0), (1, 0), (1.02, -1.7), (0.66, -1.74), (0.3, -1.69), (0.0, -1.72)]
            elif kind == "w":
                w, L = 1.25 * g, [(0, 0), (1, 0), (1.01, -0.98), (0.75, -1.03), (0.5, -0.97), (0.25, -1.03), (0.0, -0.99)]
            else:
                w, L = 0.62 * g, [(0.05, 0), (0.95, 0), (1.04, -1.9), (0.62, -1.92), (0.52, -0.6), (0.38, -1.92), (-0.04, -1.9)]
            p.extrude([(x + a * w, q + b * w) for a, b in L], "xz", y - 0.02, y + 0.02, row)
            if kind == "w":
                p.mark([(x + a * w, q + b * w) for a, b in ((0.0, -0.78), (1.0, -0.78), (1.0, -0.86), (0.0, -0.86))], y - 0.02, T + "white_low")
            x += w + r.uniform(0.22, 0.5); k += 1


def awning(S, name, x0, x1, z, y=2.9, out=1.25, drop=0.55, row=T + "awning", stays=True):
    """A roof of cloth on two sticks over a door or a window, with a cut edge. z: where it meets the wall."""
    f, low = y - out, z - drop
    with S.part(name) as p:
        p.poly([(x0, f, low), (x1, f, low), (x1, y, z), (x0, y, z)], row); p.poly([(x0, y, z), (x1, y, z), (x1, f, low), (x0, f, low)][::1], T + "c_shape_b")
        n = max(3, round((x1 - x0) / 0.55))
        for i in range(n):
            a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
            p.mark([(a, low), (a, low - 0.20), (a + (b - a) * 0.3, low - 0.28), (a + (b - a) * 0.7, low - 0.28), (b, low - 0.20), (b, low)], f, row if i % 2 else T + "cloth_a")
            if i:
                p.wire([(a, f, low + 0.006), (a, y, z + 0.006)], 0.4)
        p.wire([(x0, f, low), (x1, f, low)], 0.9); p.wire([(x0, f, low), (x0, y, z), (x1, y, z), (x1, f, low)], 0.8)
        if stays:
            for u in (x0 + 0.1, x1 - 0.1):
                p.tube([(u, f + 0.05, low), (u, y, low - 0.55)], 0.03, T + "rail", 5, caps=False)


def tins(p, x, y, z, r, n=3, lean=0.5):
    """Plants in old tins, side by side."""
    for i in range(n):
        u, h, w = x + i * r.uniform(0.40, 0.52), r.uniform(0.22, 0.34), r.uniform(0.13, 0.19)
        p.lathe(u, y, [(w * 0.92, z), (w, z + h)], T + r.choice(("tin", "rust", "tin", "wine", "petrol")), 9)
        m = r.choice((5, 6, 7))
        for j in range(m):
            a = math.radians(90 + (j - (m - 1) / 2) * r.uniform(20, 30) * lean * 2); l = r.uniform(0.30, 0.62)
            q = lambda s, v: (u + math.cos(a) * l * s - math.sin(a) * v, z + h + math.sin(a) * l * s + math.cos(a) * v - 0.16 * l * s * s)
            p.mark([q(0, 0), q(0.45, -0.055), q(1, 0), q(0.45, 0.055)], y - 0.02 + 0.03 * (j % 3), T + ("leaf" if j % 2 else "pine_b"))


def bicycle(p, x, y, z, s=1, k=1.0, paint=T + "koi_blue_q"):
    """It leans at the wall."""
    X = lambda u: x + s * u * k
    Z = lambda v: z + v * k
    r0 = 0.44
    def bar(pts, w, d0, d1, mat):
        for (a, b), (c, d) in zip(pts, pts[1:]):
            l = math.hypot(c - a, d - b); nx, nz = -(d - b) / l * w / 2, (c - a) / l * w / 2
            p.mark([(a - nx, b - nz), (c - nx, d - nz), (c + nx, d + nz), (a + nx, b + nz)], y - d0, mat)
    for u in (-0.68, 0.68):
        out, inn = circle(X(u), Z(r0), r0 * k, 20), circle(X(u), Z(r0), (r0 - 0.06) * k, 20)
        for i in range(20):
            j = (i + 1) % 20; p.mark([out[i], out[j], inn[j], inn[i]], y, T + "c_ink")
        for i in range(4):
            a = math.pi * i / 4 + 0.3; c, d = (r0 - 0.06) * k * math.cos(a), (r0 - 0.06) * k * math.sin(a)
            p.wire([(X(u) + c, y - 0.01, Z(r0) + d), (X(u) - c, y - 0.01, Z(r0) - d)], 0.35)
    A, B_, C, D, E = (-0.68, r0), (-0.10, 0.40), (-0.30, 1.00), (0.50, 1.02), (0.68, r0)
    for q in ((A, B_), (A, C), (B_, C), (C, D), (B_, D), (D, E)):
        bar([(X(u), Z(v)) for u, v in q], 0.06 * k, 0.03, 0.04, paint)
    bar([(X(-0.34), Z(1.14)), (X(-0.28), Z(0.95))], 0.05, 0.03, 0.04, T + "c_ink"); bar([(X(0.44), Z(1.24)), (X(0.52), Z(0.98))], 0.05, 0.03, 0.04, T + "c_ink"); bar([(X(0.30), Z(1.26)), (X(0.46), Z(1.24))], 0.05, 0.03, 0.04, T + "c_ink")
    a, b = sorted((X(-0.52), X(-0.18))); p.box(a, b, y - 0.10, y + 0.06, Z(1.12), Z(1.20), T + "c_ink")
    a, b = sorted((X(-1.02), X(-0.48))); p.box(a, b, y - 0.16, y + 0.10, Z(0.94), Z(1.30), T + "bamboo"); p.wire([(a, y - 0.17, Z(1.12)), (b, y - 0.17, Z(1.12))], 0.4)


def stove_pipe(S, name, x, y, z0, z1, wall=None, smoke=0.0):
    """A stove pipe with its hat. wall: it comes out of a wall at that depth with a knee. smoke: so long is what comes out of it."""
    with S.part(name) as p:
        path = [(x, y, z0), (x, y, z1)] if wall is None else bend([(x, wall, z0), (x, y, z0), (x, y, z1)], 0.14, 3)
        p.tube(path, 0.12, T + "tin", 9, caps=False)
        for z in (z0 + 0.5, (z0 + z1) / 2, z1 - 0.3):
            p.lathe(x, y, [(0.145, z), (0.145, z + 0.08)], T + "plate", 9, caps=False)
        p.lathe(x, y, [(0.26, z1 + 0.10), (0.03, z1 + 0.26)], T + "plate_b", 9)
        for s in (-1, 1):
            p.wire([(x + 0.10 * s, y, z1), (x + 0.20 * s, y, z1 + 0.10)], 0.6)
    if smoke:
        with S.part(name + ", smoke", line=0, sun=0, cast=0) as p:
            for k, (w, row) in enumerate(((1.0, "steam_b"), (0.55, "steam"))):
                l, r = [], []
                for i in range(9):
                    t = i / 8; c = x + 0.34 * t * math.sin(t * 7.0 + 0.5) + 0.5 * t * t; u = (0.08 + 0.42 * t) * w * (1.0 if t < 0.85 else 0.5)
                    l.append((c - u, z1 + 0.15 + smoke * t)); r.append((c + u, z1 + 0.15 + smoke * t))
                p.mark(r + l[::-1], y - 0.02 * k, T + row)


def stool(p, x, y, z, h=0.72, row=T + "b_red"):
    p.lathe(x, y, [(0.24, z + h - 0.10), (0.25, z + h - 0.02), (0.21, z + h)], T + "c_seat", 12, sides=[T + "c_seat", T + "c_seat_b"])
    p.tube([(x, y, z), (x, y, z + h - 0.1)], 0.045, T + "c_metal_d", 6, caps=False); p.lathe(x, y, [(0.20, z), (0.07, z + 0.07)], T + "c_metal_d", 10)


def crate(p, x0, x1, y0, y1, z0, z1, row=T + "rust", slats=3):
    p.box(x0, x1, y0, y1, z0, z1, row)
    for i in range(1, slats):
        z = z0 + (z1 - z0) * i / slats; p.wire([(x0, y0 - 0.006, z), (x1, y0 - 0.006, z)], 0.45)
    for x in (x0 + 0.09, x1 - 0.09):
        p.wire([(x, y0 - 0.006, z0), (x, y0 - 0.006, z1)], 0.45)


def pipe_line(p, pts, r=0.07, row=T + "plate_b", r0=0.14):
    """A pipe along a wall, with soft knees."""
    p.tube(bend(pts, r0, 3), r, row, 7, caps=False)


# ================================================================== carps of cloth, of paper and of light
with open(f"{ROOT}/art/source/stacks_carps.json") as _f:                     # art/blender/stacks_koi.py writes it
    CARPS = json.load(_f)


def streamer(p, x, y, top, long, row, turn=0.0, flat=1.0):
    """A carp of cloth that hangs by its mouth from a ring, tail down: body, belly, big scales, an eye, fins. row: koi_red, koi_blue or koi_cream."""
    w = long * 0.17 * flat
    X = lambda u, t: (x + u * w + math.sin(t * 2.6 + turn) * 0.10 * long * t, top - 0.16 - t * long)
    side = [(0.55, 0.0), (0.86, 0.06), (1.0, 0.2), (0.96, 0.42), (0.74, 0.62), (0.44, 0.78), (0.40, 0.84), (1.05, 1.0)]
    body = [X(-u, t) for u, t in side] + [X(0.10, 0.90)] + [X(u, t) for u, t in side[::-1]]
    p.extrude([body], "xz", y, y + 0.05, T + row, side=T + row)
    q = T + row + "_q"
    p.mark([X(u, t) for u, t in ((-0.55, 0.0), (0.55, 0.0), (0.74, 0.035), (-0.74, 0.035))], y, T + "koi_cream_q" if row != "koi_cream" else T + "koi_red_q")
    for s in (-1, 1):
        e = X(0.50 * s, 0.115); p.mark(circle(*e, 0.062 * long ** 0.5, 10), y, T + "koi_cream_q" if row != "koi_cream" else T + "koi_ink"); p.mark(circle(*e, 0.030 * long ** 0.5, 8), y - 0.006, T + "koi_ink")
    for i, t in enumerate((0.24, 0.35, 0.46, 0.57, 0.67)):
        n = (3, 4, 3, 4, 3)[i]; k = 0.9 - 0.9 * max(0.0, t - 0.35)
        for j in range(n):
            u = ((j + 0.5) / n * 2 - 1) * k; d = k / n
            p.mark([X(u - d * 0.9, t - 0.03), X(u - d * 0.66, t + 0.035), X(u, t + 0.065), X(u + d * 0.66, t + 0.035), X(u + d * 0.9, t - 0.03), X(u, t + 0.018)], y, q)
    for s in (-1, 1):
        p.extrude([[X(0.94 * s, 0.24), X(1.62 * s, 0.36), X(1.36 * s, 0.44), X(0.92 * s, 0.36)]], "xz", y + 0.01, y + 0.04, T + row)
    p.wire([(x, y + 0.02, top), X(-0.5, 0)[:1] + (y + 0.02, X(-0.5, 0)[1])], 0.5); p.wire([(x, y + 0.02, top), X(0.5, 0)[:1] + (y + 0.02, X(0.5, 0)[1])], 0.5)


RED, BLUE = ("red_deep", "red_mid", "red_light", "red_k"), ("blue_deep", "blue_mid", "blue_light", "blue_k")       # the tones of a carp of paper: shade, body, pale patches, lines


def painted(p, key, at, y, rows, tones=("whole", "mid", "light", "line"), step=0.006):
    """A drawing from art/source/stacks_carps.json as flat areas over each other. at: where a point of it, 1 high, comes to lie."""
    for k, (tone, row) in enumerate(zip(tones, rows)):
        for L in CARPS[key][tone]:
            p.mark([at(u, v) for u, v in L], y - step * k, T + row)


def turned(x, z, high, deg=0.0, flip=1):
    """Where the points of such a drawing go: its middle to x and z, high cells long, turned by deg against the clock."""
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return lambda u, v: (x + high * flip * (u * c - (v - 0.5) * s), z + high * (u * s + (v - 0.5) * c))


def light_carp(S, name, key, x, y, z, high, swing, rows, deg=0.0, when=0):
    """A carp of light on a wall: the shadow play of a paper one in front of a lamp. x, z: its middle."""
    with S.part(name, swing=swing, line=0, when=when) as p:
        painted(p, key, turned(x, z, high, deg), y, rows)
