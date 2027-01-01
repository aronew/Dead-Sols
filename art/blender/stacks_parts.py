"""Tools of the place stacks: containers close by and far away, cranes over there, torn light on wet steel."""
import math
import random

from place_kit import circle, rect, rounded
from harbour_parts import Mist
from stacks_people import folk

T, H = "stacks_", "harbour_"
F, B = -1.5, 2.5                                                            # the front and the back of everything one walks on


def ribs(p, x0, x1, z0, z1, y, row, pitch=0.5, wide=0.19):
    """Corrugated steel: the hollows, as upright strips of the darker tone."""
    n = max(1, round((x1 - x0) / pitch))
    for i in range(n):
        x = x0 + (i + 0.5) * (x1 - x0) / n
        p.mark(rect(x - wide / 2, x + wide / 2, z0, z1), y, row)


def casting(p, x, z, y, row=T + "dark"):
    """The cast corner a crane takes hold of, with its long hole."""
    p.box(x - 0.17, x + 0.17, y - 0.03, y + 0.16, z - 0.14, z + 0.14, row, skip="k")
    p.mark(rounded(x - 0.085, x + 0.085, z - 0.05, z + 0.05, 0.045, 3), y - 0.03, T + "black")


def door_end(p, x, way, y0, y1, z0, z1, hue):
    """The end with the two doors. way: 1 when it looks to the right, -1 to the left. Four bars, handles, hinges."""
    out = x + way * 0.02
    m = (y0 + y1) / 2
    def pane(a, b, c, d, row, lift=0.0):
        k = out + way * lift
        q = [(k, a, c), (k, b, c), (k, b, d), (k, a, d)]
        p.poly(q if way > 0 else q[::-1], row)
    pane(y0 + 0.14, m - 0.03, z0 + 0.22, z1 - 0.20, T + hue + "_p"); pane(m + 0.03, y1 - 0.14, z0 + 0.22, z1 - 0.20, T + hue + "_p")
    for y in (y0 + 0.62, m - 0.45, m + 0.45, y1 - 0.62):
        p.tube([(x + way * 0.09, y, z0 + 0.12), (x + way * 0.09, y, z1 - 0.12)], 0.045, T + "rail", 6)
        a, b = sorted((x, x + way * 0.16))
        for z in (z0 + 0.35, z0 + (z1 - z0) * 0.42, z1 - 0.35):
            p.box(a, b, y - 0.10, y + 0.10, z - 0.06, z + 0.06, T + "rail")
        p.box(a, b, y - 0.02, y + 0.42, z0 + (z1 - z0) * 0.36, z0 + (z1 - z0) * 0.36 + 0.07, T + "rail")
    p.wire([(out + way * 0.01, m, z0 + 0.1), (out + way * 0.01, m, z1 - 0.1)], 0.7)


def container(S, name, x0, x1, z0, hue, y0=F, y1=B, high=4.0, ends="", doors="", sign=None, pitch=0.5, lid=True, **how):
    """One container that shows its long side: body, frame, corrugation, cast corners. ends: which ends show doors, l or r. sign: a function that paints on its side.
    lid=False: a floor lies on it, so its own roof is left out, else the front half of that roof would be drawn over the floor; "tlr" leaves out its ends as well."""
    e, z1 = 0.05, z0 + high
    with S.part(name, tuck=1, **how) as p:
        a, b = x0 + e, x1 - e
        p.box(a, b, y0 + 0.07, y1, z0 + 0.03, z1 - 0.03, T + hue, skip="" if lid is True else "t" if lid is False else lid)
        p.box(a, b, y0, y0 + 0.07, z0 + 0.03, z0 + 0.27, T + hue, skip="k"); p.box(a, b, y0, y0 + 0.07, z1 - 0.21, z1 - 0.03, T + hue, skip="k")
        for x in (a, b - 0.24):
            p.box(x, x + 0.24, y0, y0 + 0.07, z0 + 0.27, z1 - 0.21, T + hue, skip="ktb")
        ribs(p, a + 0.24, b - 0.24, z0 + 0.27, z1 - 0.21, y0 + 0.07, T + hue + "_r", pitch)
        for x in (a + 0.17, b - 0.17):
            for z in (z0 + 0.17, z1 - 0.17):
                casting(p, x, z, y0)
        if "l" in doors:
            door_end(p, a, -1, y0, y1, z0, z1, hue)
        if "r" in doors:
            door_end(p, b, 1, y0, y1, z0, z1, hue)
        if sign:
            sign(p, a + 0.24, b - 0.24, z0 + 0.27, z1 - 0.21, y0 + 0.07)


# ================================================================== far away
HUES = ("f_blue", "f_deep", "f_petrol", "f_grey", "f_blue", "f_deep", "f_petrol", "f_wine", "f_ochre")


def far_container(m, r, x0, x1, y0, y1, z0, hue, high=4.0, windows=0, top=True, line=0.75, pitch=1.0, ends="lr"):
    """A container over there, in a Mist: a front with a few dark strips, its ends, its roof. windows: 1 warm, 2 dim: somebody lives in it."""
    z1 = z0 + high - 0.08
    m.box(x0, x1, y0, y1, z0, z1, T + hue, side=T + hue, top=T + ("f_top" if top else hue), w=line, ends=ends)
    f = y0 - 0.03
    q = lambda a, b, c, d, row, k=0.0: m.poly([(a, f - k, c), (b, f - k, c), (b, f - k, d), (a, f - k, d)], T + row)
    n = max(1, round((x1 - x0) / pitch))
    for i in range(n):
        x = x0 + (i + 0.5) * (x1 - x0) / n
        q(x - 0.17 * pitch, x + 0.17 * pitch, z0 + 0.25, z1 - 0.25, hue + "_r")
    if windows:
        x = x0 + r.uniform(0.8, 2.0)
        while x < x1 - 2.2:
            w = r.choice((1.0, 1.4, 2.2))
            a, b = z0 + high * 0.36, z0 + high * 0.72
            lit = r.random() < 0.7
            q(x - 0.12, x + w + 0.12, a - 0.12, b + 0.12, "f_shape", 0.02)
            q(x, x + w, a, b, ("f_in" if windows == 1 else "f_in_b") if lit else "f_in_dim", 0.04)
            if lit:
                q(x, x + w, a, a + (b - a) * 0.3, "f_in_dim", 0.05)
                if w > 1.2:
                    q(x + w / 2 - 0.05, x + w / 2 + 0.05, a, b, "f_shape", 0.06)
            x += w + r.uniform(0.8, 3.4)


def far_crane(m, x, y, foot, k=1.0, way=1, up=False, lamps=True):
    """A gantry crane that loads ships, seen from the side: two legs, the long arm, the frame on top and its stays. way: 1 when its arm reaches to the right."""
    X = lambda v: x + v * k * way
    Z = lambda v: foot + v * k
    def beam(a, b, w, row="f_steel", lift=0.0):
        (ax, az), (bx, bz) = (X(a[0]), Z(a[1])), (X(b[0]), Z(b[1]))
        dx, dz = bx - ax, bz - az
        l = (dx * dx + dz * dz) ** 0.5
        nx, nz = -dz / l * w * k / 2, dx / l * w * k / 2
        q = [(ax - nx, y - lift, az - nz), (bx - nx, y - lift, bz - nz), (bx + nx, y - lift, bz + nz), (ax + nx, y - lift, az + nz)]
        m.poly(q, T + row)
        m.ink([q[0], q[1]], 0.6); m.ink([q[3], q[2]], 0.6)
    beam((0, 0), (0, 30), 1.4); beam((13, 0), (13, 30), 1.4); beam((0, 9), (13, 9), 1.1); beam((0, 9), (13, 24), 0.6)
    beam((-9, 30), (17, 30), 1.9, "f_steel_b", 0.05)
    tip = (44, 30) if not up else (22, 62)
    beam((17, 30), tip, 1.5, "f_steel_b", 0.05)
    beam((13, 30), (10, 46), 1.0); beam((0, 30), (10, 46), 0.8)
    beam((10, 46), (-7, 31), 0.35, lift=0.02); beam((10, 46), ((31, 31) if not up else (20.4, 50)), 0.35, lift=0.02)
    if not up:
        beam((10, 46), (42, 31), 0.3, lift=0.02)
        m.poly([(X(25) if way > 0 else X(29), y - 0.2, Z(26.4)), (X(29) if way > 0 else X(25), y - 0.2, Z(26.4)), (X(29) if way > 0 else X(25), y - 0.2, Z(29)), (X(25) if way > 0 else X(29), y - 0.2, Z(29))], T + "f_steel")
        a, b = sorted((X(25.5), X(28.5)))
        m.poly([(a, y - 0.3, Z(26.9)), (b, y - 0.3, Z(26.9)), (b, y - 0.3, Z(28.1)), (a, y - 0.3, Z(28.1))], T + "f_in_b")
    a, b = sorted((X(-8.5), X(-1.5)))
    m.box(a, b, y - 0.4, y + 3, Z(31), Z(35.5), T + "f_steel", w=0.6)
    if lamps:
        for v in ((-9, 29), (6, 29), (20, 29), (34, 29)) if not up else ((-9, 29), (6, 29)):
            c, d = X(v[0]), Z(v[1])
            m.poly([(c - 0.35 * k, y - 0.5, d - 0.3 * k), (c + 0.35 * k, y - 0.5, d - 0.3 * k), (c + 0.35 * k, y - 0.5, d), (c - 0.35 * k, y - 0.5, d)], T + "f_lamp")


def mast(S, name, x, y, foot, top, fog, n=4):
    """A mast with floodlights over the lanes."""
    with S.part(name, fog=fog, cast=0) as p:
        p.cyl((x, y, foot), (x, y, top), 0.22, T + "f_steel", 8, r2=0.13)
        p.box(x - 1.5, x + 1.5, y - 0.15, y + 0.15, top - 0.05, top + 0.12, T + "f_steel")
    with S.part(name + ", lamps", fog=fog * 0.4, line=0, sun=0, cast=0) as p:
        for i in range(n):
            q = x - 1.3 + 2.6 * i / (n - 1)
            p.poly([(q - 0.26, y - 0.3, top - 0.45), (q + 0.26, y - 0.3, top - 0.45), (q + 0.3, y - 0.3, top - 0.08), (q - 0.3, y - 0.3, top - 0.08)], T + "f_lamp")


# ================================================================== light on wet steel
def torn(p, r, x, w, z, mat, y0=F + 0.10, y1=B - 0.3, n=13, gaps=0.10, eye=None, thick=0.5):
    """A column of light on a wet floor, torn into strokes. eye: the x of the picture's middle from which it stands upright."""
    for i in range(n):
        if r.random() < gaps:
            continue
        a, b = [w * r.choice((0.55, 0.7, 0.8, 0.95, 1.1, 1.5)) for _ in range(2)]
        y, d = y0 + (y1 - y0) * (i + 0.5) / n, thick * (y1 - y0) / n
        c = x if eye is None else eye + (x - eye) * (16 + y) / 16
        p.poly([(c - a, y - d * 0.5, z), (c - a * 0.8, y - d, z), (c + b * 0.8, y - d, z), (c + b, y + d * 0.3, z), (c + b * 0.7, y + d, z), (c - a * 0.7, y + d, z)], mat)


def lit_edge(p, r, x, y, w, z0, z1, mat, gaps=0.16):
    """A torn bright line down an upright edge. w below 0: to the left of x."""
    z = z0
    while z < z1:
        h = min(z1 - z, r.uniform(0.25, 1.5))
        if r.random() > gaps:
            a = w * r.choice((0.7, 1.0, 1.0, 1.3))
            u, v = sorted((x, x + a))
            p.poly([(u, y, z), (v, y, z), (v, y, z + h - 0.04), (u, y, z + h - 0.04)], mat)
        z += h


def lit_line(p, r, x0, x1, y, z, w, mat, gaps=0.2, long=(0.5, 2.4)):
    """The same along a level edge."""
    x = x0
    while x < x1:
        h = min(x1 - x, r.uniform(*long))
        if r.random() > gaps:
            p.poly([(x, y, z), (x + h - 0.05, y, z), (x + h - 0.05, y, z + w), (x, y, z + w)], mat)
        x += h


# ================================================================== painted letters
#   Block letters in a field 1 wide and 2 high, put together from bars (x0, x1, z0, z1) and a few slanting pieces
_W = 0.27
BAR = {"t": (0, 1, 2 - _W, 2), "M": (0, 1, 1 - _W / 2, 1 + _W / 2), "b": (0, 1, 0, _W), "x": (0, _W, 0.9, 2), "y": (1 - _W, 1, 0.9, 2), "L": (0, _W, 0, 1.1), "R": (1 - _W, 1, 0, 1.1),
       "c": (0.5 - _W / 2, 0.5 + _W / 2, 0, 2)}
SIGNS = {"1": "c", "2": "tMbyL", "3": "tMbyR", "4": "xyMR", "5": "tMbxR", "6": "tMbxLR", "8": "tMbxyLR", "9": "tMbxyR", "A": "tMxyLR", "C": "tbxL", "E": "tMbxL", "F": "tMxL", "H": "xyMLR", "I": "c", "L": "xLb",
         "O": "tbxyLR", "P": "tMxyL", "S": "tMbxR", "U": "xyLRb", "J": "yRbL"}
CUT = {"7": [[(0, 2), (1, 2), (1, 1.70), (0.50, 0), (0.19, 0), (0.69, 1.73), (0, 1.73)]],
       "0": [[(0.46, 2), (0.24, 2), (0, 1.76), (0, 0.24), (0.24, 0), (0.46, 0), (0.46, _W), (0.35, _W), (_W, 0.36), (_W, 1.64), (0.35, 1.73), (0.46, 1.73)],
             [(0.54, 0), (0.76, 0), (1, 0.24), (1, 1.76), (0.76, 2), (0.54, 2), (0.54, 1.73), (0.65, 1.73), (1 - _W, 1.64), (1 - _W, 0.36), (0.65, _W), (0.54, _W)]]}


def word(mark, text, x, z, high, gap=0.34):
    """Painted letters in a row, high cells high, their left end at x, their foot at z. mark: a function that paints an outline. Gives back where they end."""
    k = high / 2
    for c in text.replace("O", "0"):
        for q in CUT.get(c, ()):
            mark([(x + u * k, z + v * k) for u, v in q])
        for q in SIGNS.get(c, "") if c not in CUT else "":
            a, b, u, v = BAR[q]
            s = 0.5 - _W / 2 if c == "I" else 0.0                         # a thin letter needs only the room of its stroke, else the word falls apart
            mark(rect(x + (a - s) * k, x + (b - s) * k, z + u * k, z + v * k))
        x += k * ((_W if c == "I" else 1) + gap)
    return x


def stencil(p, text, x, z, high, y, row, gap=0.34):
    return word(lambda L: p.mark(L, y, row), text, x, z, high, gap)


# ================================================================== homes in the stacks over there
def far_washing(m, x0, x1, y, z0, z1, sag, cloths, lean=0.0):
    """A line that sags, and what hangs on it by its upper corners. cloths: (kind, colour, from x, wide, long)."""
    at = lambda x: z0 + (z1 - z0) * (x - x0) / (x1 - x0) - sag * 4 * (x - x0) * (x1 - x) / (x1 - x0) ** 2
    m.ink([(x0 + (x1 - x0) * i / 10, y, at(x0 + (x1 - x0) * i / 10)) for i in range(11)], 0.7)
    for kind, hue, x, w, h in cloths:
        a, b = at(x), at(x + w)
        q = lambda u, v: (x + u * w + lean * v * h, y - 0.03, a + (b - a) * u - v * h)
        L = {"towel": [(0, 0), (1, 0), (1.03, 0.97), (0.74, 1.04), (0.50, 0.98), (0.24, 1.05), (-0.02, 1.0)],
             "sheet": [(0, 0), (0.34, 0.03), (0.67, 0.03), (1, 0), (1.01, 0.95), (0.84, 1.03), (0.62, 0.96), (0.40, 1.04), (0.18, 0.97), (-0.01, 1.02)],
             "shirt": [(0.16, 0), (0.36, 0.05), (0.64, 0.05), (0.84, 0), (1.14, 0.42), (0.98, 0.55), (0.83, 0.38), (0.86, 0.98), (0.50, 1.03), (0.16, 0.99), (0.17, 0.38), (0.02, 0.55), (-0.14, 0.42)],
             "trousers": [(0.05, 0), (0.95, 0), (1.02, 1.0), (0.64, 1.02), (0.52, 0.36), (0.38, 1.02), (-0.02, 1.0)]}[kind]
        m.plate([[q(u, v) for u, v in L][::-1]], T + hue)
        if kind in ("towel", "sheet"):
            m.plate([[q(u, v) for u, v in ((0.0, 0.76), (1.01, 0.76), (1.02, 0.85), (0.0, 0.85))][::-1]], T + ("f_cloth_b" if hue != "f_cloth_b" else "f_cloth"))


def lived(m, r, x0, x1, y0, z0, hue, kind=0, scene=""):
    """What makes a container over there a home. kind 0: a wide front, and scene says who lives there; 1: an awning, somebody in the open door; 2: two windows and a cooler.
    scene: "table" two at their supper, "sill" somebody leans out, "curtain" half drawn and nobody to be seen, "plant" a big plant, and one window dark."""
    f = y0 - 0.05
    q = lambda a, b, c, d, row, k=0.0: m.poly([(a, f - k, c), (b, f - k, c), (b, f - k, d), (a, f - k, d)], T + row)
    def plate(L, row, k):
        L = L if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(L, L[1:] + L[:1])) > 0 else L[::-1]
        m.plate([[(u, f - k, v) for u, v in L]], T + row)
    def window(a, b, c, d, bars=(0.5,), lit="f_in", low=True):
        q(a - 0.13, b + 0.13, c - 0.13, d + 0.13, "f_shape"); q(a, b, c, d, lit, 0.02)
        if low:
            u = a
            while u < b - 0.3:                                               # shelves, a table, somebody's plants: dark shapes along the foot
                w = min(b - u, r.uniform(0.3, 0.9)); h = r.uniform(0.12, 0.42) * (d - c)
                q(u, u + w, c, c + h, "f_in_dim", 0.03); u += w + r.uniform(0.0, 0.5)
        q(a, b, d - 0.16 * (d - c), d, "f_in_b", 0.035)
        for t in bars:
            u = a + (b - a) * t; q(u - 0.045, u + 0.045, c, d, "f_shape", 0.14)
    def who(name, x, c, h, way=1):
        folk(lambda tone, L: plate(L, ("f_shape", "f_shape_b")[tone], 0.08 + 0.02 * tone), name, x, c, h, way)
    def lamp(x, d, drop, w=0.34):
        q(x - 0.02, x + 0.02, d - drop, d, "f_shape", 0.06); plate([(x - w, d - drop - 0.20), (x + w, d - drop - 0.20), (x + w * 0.35, d - drop), (x - w * 0.35, d - drop)], "f_shape", 0.065); q(x - w * 0.6, x + w * 0.6, d - drop - 0.26, d - drop - 0.20, "f_lamp", 0.065)
    def curtain(a, b, c, d, n, rows=("f_in_dim", "f_drape")):
        for i in range(n):
            u, v = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
            plate([(u, c + 0.03 * (i % 2)), (v, c + 0.03 * ((i + 1) % 2)), (v, d), (u, d)], rows[i % 2], 0.10)
    def leaves(x, c, h, n=7, row="f_shape", k=0.08):
        plate([(x - 0.20 * h, c), (x + 0.20 * h, c), (x + 0.25 * h, c + 0.30 * h), (x - 0.25 * h, c + 0.30 * h)], row, k)
        for i in range(n):
            t = math.radians(28 + 124 * i / (n - 1)); l = h * (0.62 if i % 2 else 0.78)
            p = lambda u, v: (x + math.cos(t) * l * u - math.sin(t) * v, c + 0.28 * h + math.sin(t) * l * u + math.cos(t) * v - 0.16 * l * u * u)
            plate([p(0, 0), p(0.45, -0.07 * h), p(1, 0), p(0.45, 0.07 * h)], row, k + 0.002 * i)
    def balcony(a, b):
        m.box(a, b, y0 - 1.7, y0, z0 + 0.22, z0 + 0.42, T + "f_steel", top=T + "f_top", w=0.7)
        g = y0 - 1.68
        bar = lambda u0, u1, v0, v1: m.poly([(u0, g, v0), (u1, g, v0), (u1, g, v1), (u0, g, v1)], T + "f_steel")
        bar(a, b, z0 + 1.32, z0 + 1.42)
        n = round((b - a) / 0.55)
        for i in range(n + 1):
            u = a + (b - a) * i / n; bar(u - 0.03, u + 0.03, z0 + 0.42, z0 + 1.34)
    if kind == 0 and scene == "table":
        a = x0 + 2.5; b = a + 4.8; c, d = z0 + 1.3, z0 + 3.05
        window(a, b, c, d, (0.13, 0.87), low=False); q(a + 1.55, a + 3.35, c, c + 0.36, "f_in_dim", 0.05); q(a + 1.40, a + 3.50, c + 0.34, c + 0.42, "f_shape", 0.07); q(a + 2.25, a + 2.55, c + 0.42, c + 0.56, "f_shape_b", 0.07); lamp(a + 2.42, d, 0.32)
        q(a + 0.1, a + 0.52, c + 0.7, c + 0.78, "f_in_dim", 0.05); q(a + 0.16, a + 0.30, c + 0.78, c + 1.05, "f_in_dim", 0.05)
        who("eats", a + 1.18, c, 1.42); who("tells", a + 3.68, c, 1.50, -1)
        window(b + 0.7, b + 1.9, z0 + 0.45, z0 + 3.1, (), "f_in_b", False); curtain(b + 0.7, b + 1.9, z0 + 2.0, z0 + 3.1, 5)
        balcony(a - 0.7, b + 2.5)
        far_washing(m, b + 2.55, x1 - 0.35, y0 - 0.55, z0 + 3.15, z0 + 3.25, 0.34, (("shirt", "f_cloth", b + 3.25, 0.82, 0.95), ("towel", "f_cloth_b", b + 4.45, 0.55, 1.2), ("trousers", "f_cloth_c", b + 5.3, 0.55, 1.3)))
        for u in (b + 2.55, x1 - 0.35):
            m.box(u - 0.05, u + 0.05, y0 - 0.62, y0, z0 + 3.12, z0 + 3.24, T + "f_steel", w=0.5)
    elif kind == 0 and scene == "sill":
        a = x0 + 5.0; b = a + 3.1; c, d = z0 + 1.35, z0 + 3.0
        q(x0 + 2.1, x0 + 3.5, z0 + 0.42, z0 + 3.1, "f_shape"); q(x0 + 2.2, x0 + 3.4, z0 + 0.42, z0 + 3.0, "f_steel_b", 0.02); q(x0 + 2.5, x0 + 3.1, z0 + 2.0, z0 + 2.7, "f_in_dim", 0.03); balcony(x0 + 1.3, x0 + 4.2)
        window(a, b, c, d, (0.60,), low=False); curtain(a + 2.45, b, c, d, 4); q(a + 2.0, a + 2.4, c, c + 0.5, "f_in_dim", 0.05); lamp(a + 1.0, d, 0.16, 0.26)
        who("leans", a + 0.95, c - 0.02, 1.30); m.box(a - 0.3, b + 0.3, y0 - 0.42, y0 - 0.06, c - 0.24, c - 0.12, T + "f_steel", top=T + "f_top", w=0.6)
        for u, h in ((b - 0.25, 0.6), (a + 2.05, 0.45)):
            leaves(u, c - 0.12, h, 5, "f_awning_b", 0.24)
        m.poly([(a - 0.5, y0 - 1.1, d + 0.20), (b + 0.5, y0 - 1.1, d + 0.20), (b + 0.5, y0, d + 0.62), (a - 0.5, y0, d + 0.62)], T + "f_cloth_c"); m.poly([(a - 0.5, y0 - 1.1, d + 0.04), (b + 0.5, y0 - 1.1, d + 0.04), (b + 0.5, y0 - 1.1, d + 0.20), (a - 0.5, y0 - 1.1, d + 0.20)], T + "f_cloth")
        m.ink([(a - 0.5, y0 - 1.1, d + 0.04), (b + 0.5, y0 - 1.1, d + 0.04), (b + 0.5, y0 - 1.1, d + 0.20)], 0.6)
        m.box(b + 1.7, b + 3.0, y0 - 0.7, y0, z0 + 1.0, z0 + 1.9, T + "f_steel_b", top=T + "f_top", w=0.7)
        for i in range(3):
            q(b + 1.85, b + 2.8, z0 + 1.18 + 0.22 * i, z0 + 1.26 + 0.22 * i, "f_steel", 0.72)
    elif kind == 0 and scene == "curtain":
        a = x0 + 7.2; b = a + 3.9; c, d = z0 + 1.2, z0 + 3.0
        window(a, b, c, d, (0.5,), "f_in_b", True); curtain(a, a + 1.75, c, d, 7); curtain(b - 0.5, b, c, d, 2); lamp(a + 2.75, d, 0.35)
        q(x0 + 3.4, x0 + 4.8, z0 + 0.25, z0 + 3.1, "f_shape"); q(x0 + 3.5, x0 + 4.7, z0 + 0.25, z0 + 3.0, "f_steel_b", 0.02); q(x0 + 3.5, x0 + 4.7, z0 + 0.25, z0 + 0.34, "f_in", 0.03); q(x0 + 3.85, x0 + 4.35, z0 + 2.7, z0 + 2.82, "f_lamp", 0.05)
        m.box(b + 1.1, b + 2.3, y0 - 0.6, y0, z0 + 0.9, z0 + 1.7, T + "f_steel_b", top=T + "f_top", w=0.7)
    elif kind == 0:
        a = x0 + 1.6; b = a + 3.0; c, d = z0 + 1.2, z0 + 3.0
        window(a, b, c, d, (), "f_in", False); leaves(a + 0.95, c, 1.45, 9); q(a + 1.9, a + 2.7, c, c + 0.5, "f_in_dim", 0.05); q(a + 2.0, a + 2.2, c + 0.5, c + 0.85, "f_shape_b", 0.05)
        a = b + 1.2; b = a + 1.2
        window(a, b, z0 + 0.35, z0 + 3.05, (), "f_in_b", False); curtain(a, b, z0 + 2.1, z0 + 3.05, 5)
        a = b + 1.9; b = a + 2.6                                              # here everybody sleeps: only the sky is in the panes
        q(a - 0.13, b + 0.13, c - 0.13, d + 0.13, "f_shape"); q(a, b, c, d, "f_steel_b", 0.02); plate([(a + 0.3, c), (a + 0.9, c), (a + 1.7, d), (a + 1.1, d)], "f_blue", 0.03); q(a + 1.25, a + 1.35, c, d, "f_shape", 0.05)
        far_washing(m, b + 0.5, x1 - 0.4, y0 - 0.5, z0 + 3.1, z0 + 3.2, 0.28, (("sheet", "f_cloth_b", b + 1.0, 1.25, 0.95), ("towel", "f_cloth", b + 2.6, 0.5, 1.15)))
    elif kind == 1:
        a = x0 + (x1 - x0) * 0.58
        window(a, a + 1.5, z0 + 0.3, z0 + 3.0, (), "f_in", False); q(a + 0.95, a + 1.5, z0 + 0.3, z0 + 1.5, "f_in_dim", 0.04); who("waits", a + 0.42, z0 + 0.3, 2.05)
        window(a - 3.6, a - 1.2, z0 + 1.4, z0 + 2.9); curtain(a - 1.9, a - 1.2, z0 + 1.4, z0 + 2.9, 4)
        m.poly([(a - 4.0, y0 - 1.5, z0 + 3.02), (a + 1.9, y0 - 1.5, z0 + 3.02), (a + 1.9, y0, z0 + 3.5), (a - 4.0, y0, z0 + 3.5)], T + "f_awning"); m.poly([(a - 4.0, y0 - 1.5, z0 + 2.84), (a + 1.9, y0 - 1.5, z0 + 2.84), (a + 1.9, y0 - 1.5, z0 + 3.02), (a - 4.0, y0 - 1.5, z0 + 3.02)], T + "f_awning_b")
        m.ink([(a - 4.0, y0 - 1.5, z0 + 2.84), (a + 1.9, y0 - 1.5, z0 + 2.84), (a + 1.9, y0 - 1.5, z0 + 3.02)], 0.7)
    else:
        a = x0 + (x1 - x0) * 0.22
        window(a, a + 1.5, z0 + 1.2, z0 + 2.9, lit="f_in_b"); window(x1 - 5.2, x1 - 3.1, z0 + 1.2, z0 + 2.9); curtain(x1 - 5.2, x1 - 4.5, z0 + 1.2, z0 + 2.9, 3)
        m.box(a + 2.4, a + 3.7, y0 - 0.7, y0, z0 + 0.9, z0 + 1.8, T + "f_steel_b", top=T + "f_top", w=0.7)
        for i in range(3):
            q(a + 2.55, a + 3.5, z0 + 1.08 + 0.22 * i, z0 + 1.16 + 0.22 * i, "f_steel", 0.72)


def lane_lamp(S, name, x, y, z, wall, fog, wide=3.2):
    """A lamp on an arm in a lane between the stacks, and its light on the wall of steel behind it, which stands at the depth wall."""
    with S.part(name, fog=fog, cast=0, line=0.6) as p:
        p.box(x - 0.09, x + 0.09, y - 0.09, y + 0.09, 0, z + 0.25, T + "f_steel", skip="tb"); p.box(x - 0.9, x + 0.9, y - 0.1, y + 0.1, z + 0.12, z + 0.25, T + "f_steel")
    with S.part(name + ", light", fog=fog * 0.3, line=0, sun=0, cast=0) as p:
        for s in (-1, 1):
            p.mark(rect(x + s * 0.62 - 0.26, x + s * 0.62 + 0.26, z - 0.08, z + 0.12), y - 0.12, T + "f_lamp")
        for k, row in ((1.0, "f_pool_b"), (0.58, "f_pool")):
            n = 22
            p.mark([(x + wide * k * math.cos(math.pi * i / n), z - 0.2 + 0.9 * k * math.sin(math.pi * i / n)) for i in range(n + 1)] + [(x - wide * k * 1.25, z - 5.0 * k), (x + wide * k * 1.25, z - 5.0 * k)], wall - 0.12 - 0.02 * k, T + row)
