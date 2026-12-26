"""The far city of the towers: high above it one looks down on terraces, slabs and thin masts, layer after layer into white violet haze. REBUILD=1 art/place.sh towers_city

It repeats: the game sets copies of it side by side, every 350 cells. Pieces and depths: far_parts.py. The sky over it stays empty.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from far_parts import LEFT, RIGHT, Depth, Fade, bank, lines_first, veil
from place_kit import Place

S = Place("towers_city", seed=13, palette="towers")
C = "towers_city_"
r = random.Random(77)


def layer(name, y, row, steps, line, low, air=0.0):
    """Rows of a layer: slabs (row), what lies in shadow (_bay), walls (_wall), floors seen from above (_roof). air: over this height it is clear,
    the haze lies deep below."""
    D = Depth(S, name, y, C + row, C + row + "_bay", C + row + "_roof", steps=steps, line=line, low=low, start=0.0)
    D.wall, D.row = C + row + "_wall", row
    D.air = air
    return D


# ---------------------------------------------------------------- what stands on the floors
def rail(D, x0, x1, z, dy, f, h=1.15, gaps=0.16):
    """Panes along a terrace, posts between them."""
    k, x = D.k, x0
    while x < x1 - 0.3 * k:
        w = min(r.choice((0.7, 1.3, 1.3, 2.2, 3.0)) * k, x1 - x)
        if r.random() > gaps:
            D.lamp(x, x + w - 0.12 * k, z, z + h * k * r.choice((1, 1, 1, 0.72)), C + r.choice(("pane", "pane", "pane", "pane_b")), dy, f)
        x += w
    D.lamp(x0, x1, z + (h + 0.05) * k, z + (h + 0.17) * k, C + "edge", dy, f)


def tubes(D, x, z, dy, f, *each):
    """Slim round shafts in a group. each: (place, width, height, needle)."""
    k = D.k
    for i, (u, w, h, n) in enumerate(each):
        D.drum(x + u * k, w * k / 2, z + h * k, z - 0.2, dy=dy + 0.4 * (i % 2), n=6, fade=f, edge=0.5, mat=D.mat, roof=D.mat)
        D.pole(x + u * k, z + h * k, z + (h + n) * k, 0.13 * k, dy + 0.3, f)
        if n > 1.6:
            D.pole(x + u * k, z + h * k, z + (h + n * 0.45) * k, 0.3 * k, dy + 0.3, f)
    a, b = x + each[0][0] * k, x + each[-1][0] * k
    for q in (0.3, 0.72):
        z1 = z + min(e[2] for e in each) * k * q
        D.card([(a, z1), (b, z1), (b, z1 + 0.28 * k), (a, z1 + 0.28 * k)], dy + 0.6, f, D.dark)


def boxes(D, a, b, z, dy, f, n):
    """Low houses on a roof."""
    k = D.k
    for _ in range(n):
        w = min(r.uniform(1.6, 6.5) * k, (b - a) * 0.6)
        x, h = r.uniform(a, b - w), r.uniform(0.6, 1.7) * k
        pale = w < 3.6 * k and r.random() < 0.6
        _, s, _ = D.box(x, w, z + h, z, dy=dy + r.uniform(1.5, 4), d=3, fade=f, edge=0.35 if pale else 0.5, mat=C + "cream" if pale else None)
        if not pale:
            s.lit(0, w, z + h - 0.12 * k, z + h, C + "edge", 0.02)
        if r.random() < 0.4:
            D.box(x + w * 0.2, w * 0.4, z + h * 1.7, z + h, dy=dy + 4.5, d=2, fade=f, edge=0.5)
        if r.random() < 0.35:
            aerial(D, x + w * 0.8, z + h, r.uniform(1.5, 4), dy + 3, f)


def aerial(D, x, z, h, dy, f, t=0.14):
    D.pole(x, z, z + h * D.k, t * D.k, dy, f)


# ---------------------------------------------------------------- houses
def cyan(wall, u, z0, z1, n=2, w=0.55, gap=0.34, mat="cyan"):
    k = wall.depth.k
    for i in range(n):
        wall.lit(u + i * (w + gap) * k, u + (i * (w + gap) + w) * k, z0, z1, C + mat)


def slab(D, a, b, z, t, dy, f, d=13, parts=1):
    """A floor that sticks out: white line along its edge, joints in its front, light on top."""
    k = D.k
    _, s, _ = D.box(a, b - a, z, z - t, dy=dy, d=d, fade=f, edge=0.6)
    y = D.y + dy
    D.body[D.step(f, z - t, D.steps)].poly([(a, y + d, z - t), (b, y + d, z - t), (b, y, z - t), (a, y, z - t)], D.mat)
    if parts:                                                          # a part of the front in another tone
        u = r.uniform(0.2, 0.7) * (b - a); q = min(r.uniform(5, 14) * k, b - a - u)
        s.strip(u, u + q, z - t, z, D.dark, 0.03)
        for j in (u, u + q, r.uniform(0.05, 0.95) * (b - a)):
            s.seam(j, z - t, z, 0.4)
    if t > 1.9 * k:
        s.ledge(z - t * 0.72, w=0.35)
    for _ in range(1 + int((b - a) / (22 * k))):                       # a vent or two
        u = r.uniform(0.05, 0.9) * (b - a); s.strip(u, min(b - a, u + r.uniform(0.8, 1.8) * k), z - t * 0.5, z - t * 0.5 + 0.2 * k, C + "vent", 0.04)
    s.lit(0, b - a, z - 0.17 * k, z, C + "edge", 0.05)
    return s


def bays(D, w, z0, z1, f, lamps=0):
    """The wall under a floor lies in its shadow: deep bays, paler pillars between them, shelves, a glass front, few small windows."""
    k, u = D.k, 0.0
    top = z1 - 0.95 * k
    w.strip(0, w.long, top, z1, D.mat, 0.04)
    while u < w.long - 0.5 * k:
        p = min(r.choice((0.5, 0.9, 1.7, 2.4)) * k, w.long - u)          # a pillar
        w.strip(u, u + p, z0, top, D.wall, 0.07); w.seam(u + p, z0, top, 0.35)
        u += p
        q = min(r.choice((1.6, 2.8, 4.2, 5.6)) * k, w.long - u)          # a bay
        if q < 0.5 * k:
            break
        kind = r.random()
        if kind < 0.24:                                                # glass
            w.strip(u, u + q, z0, top - 0.3 * k, C + "glass_" + D.row, 0.05)
            for i in range(1, int(q / (0.9 * k))):
                w.seam(u + 0.9 * i * k, z0, top - 0.3 * k, 0.35)
        elif kind < 0.5:                                               # something deeper still
            w.strip(u + q * 0.12, u + q * 0.88, z0, top - r.uniform(0.9, 2.6) * k, D.mat, 0.05)
        for i in range(r.choice((0, 1, 1, 2))):
            w.ledge(top - r.uniform(0.5, 6) * k, u, u + q, 0.35)
        u += q
    w.seam(w.long, z0, z1, 0.4)
    for _ in range(lamps):
        u, z = r.uniform(0.04, 0.9) * w.long, z1 - 0.32 * k
        for i in range(r.choice((1, 1, 2, 3))):
            w.lit(u + 0.62 * i * k, min(w.long, u + (0.62 * i + 0.46) * k), z - 0.36 * k, z, C + r.choice(("warm", "warm", "pane")), 0.12)


def house(D, dy, *floors, strips=(), top=(), lamps=2, rails=0.65, depth=13):
    """Terraces over each other. floors: (left, right, height, thickness), from the uppermost down, each sticks out farther to us.
    strips: lights (place, which wall, how long, how many upright ones; 1 is a broad one, -1 a thin one, 0 lies along the floor). top: groups of shafts on the roof (place, shafts)."""
    f = Fade(max(D.air, floors[0][2]), D.air - 44 * D.k, 0.93, 1.05)
    n, k = len(floors), D.k
    for i, (a, b, z, t) in enumerate(floors):
        y = dy + (n - 1 - i) * 2.4
        below = floors[i + 1][2] if i + 1 < n else D.low
        slab(D, a, b, z, t, y, f, depth)
        p, q = r.uniform(0.7, 2.2) * k, r.uniform(0.7, 2.2) * k
        _, w, _ = D.box(a + p, b - a - p - q, z - t, below - 0.05, dy=y + 1.7, d=depth - 3, fade=f, mat=D.dark, edge=0.5)
        bays(D, w, below, z - t, f, lamps if z - t - below > 1.6 * k else 0)
        for x, j, long, m in strips:
            if j == i and m == 0:                                      # a line along the floor over it
                w.lit(x - a - p, min(w.long, x - a - p + long), z - t - 0.5 * k, z - t - 0.3 * k, C + "cyan", 0.13)
            elif j == i:
                cyan(w, x - a - p, max(below, z - t - long), z - t, max(1, m), {1: 0.95, -1: 0.26}.get(m, 0.55))
        free = [(a, b)] if i == 0 else [(a, floors[i - 1][0] - 0.3), (floors[i - 1][1] + 0.3, b)]
        for u, v in free:
            if v - u > 2.5 * k and r.random() < rails:
                q = r.uniform(3, 10) * k
                s = r.uniform(u + 0.2, max(u + 0.3, v - q))
                rail(D, s, min(v - 0.2, s + q), z, y + 1.0, f)
        if i == 0:
            boxes(D, a + 0.5, b - 0.5, z, y, f, 1 + int((b - a) / (11 * k)))
            for x, each in top:
                tubes(D, x, z, y + 3, f, *each)
    return f


def tower(D, dy, x, w, z, split=0.4, sign=0, masts=True, strips=0, side=1):
    """An upright one, two parts of different height. sign: an angle of light on its front, how long."""
    f, k = Fade(max(D.air, z), D.air - 34 * D.k, 0.93, 1.05), D.k
    a, b = (x, x + w * split) if side > 0 else (x + w * (1 - split), x + w)
    _, s, _ = D.box(a, b - a, z - 1.8 * k, dy=dy + 1.2, d=9, fade=f, mat=D.mat); s.seam((b - a) * 0.5, D.low, z - 1.8 * k, 0.35)
    c, e = (x + w * split - 0.1, x + w) if side > 0 else (x, x + w * (1 - split) + 0.1)
    _, front, _ = D.box(c, e - c, z, dy=dy, d=9, fade=f, mat=D.wall)
    front.strip(0, e - c, z - 1.0 * k, z, D.mat, 0.03); front.ledge(z - 1.0 * k, w=0.4); front.lit(0, e - c, z - 0.14 * k, z, C + "edge", 0.05)
    front.seam((e - c) * 0.16, D.low, z - 1 * k, 0.35); front.seam((e - c) * 0.84, D.low, z - 1 * k, 0.35)
    m = x + w * 0.45
    _, h, _ = D.box(m - w * 0.22, w * 0.6, z + 1.5 * k, z - 0.1, dy=dy + 2, d=5, fade=f); h.lit(0, w * 0.6, z + 1.38 * k, z + 1.5 * k, C + "edge", 0.03)
    D.box(m - w * 0.06, w * 0.24, z + 2.2 * k, z + 1.5 * k, dy=dy + 3, d=3, fade=f, edge=0.5)
    if masts:
        for u, q, t in ((0.0, 7.5, 0.42), (0.9, 4.6, 0.36), (2.6, 1.9, 0.2)):
            D.pole(m + u * k, z + 1.5 * k, z + (1.5 + q * 0.55) * k, t * k, dy + 2.5, f, D.mat); D.pole(m + u * k, z + (1.5 + q * 0.55) * k, z + (1.5 + q) * k, t * 0.35 * k, dy + 2.5, f, D.mat)
    if sign:
        u, q = (e - c) * 0.18, (e - c) * 0.62
        for j in (0, 1):
            front.lit(u + 0.2 * k, u + q, z - (2.3 + 0.75 * j) * k, z - (1.9 + 0.75 * j) * k, C + "cyan_b")
        cyan(front, u, z - (4.4 + sign) * k, z - 4.4 * k, 2, 0.42, 0.3, "cyan_b")
    if strips:
        front.dashes(r, (e - c) * 0.7, z - 3 * k, strips, [C + "pane", C + "pane_b"], 0.34, 0.8, 1.5, 0.35)
    return f


def table(D, dy, a, b, z, t, *legs, depth=6):
    """A bridge like a table, on one or two flat legs."""
    f, k = Fade(max(D.air, z), D.air - 40 * D.k, 0.93, 1.05), D.k
    slab(D, a, b, z, t * 0.42, dy, f, depth, 0)
    _, s, _ = D.box(a + 0.4 * k, b - a - 0.8 * k, z - t * 0.42, z - t, dy=dy + 0.5, d=depth - 1, fade=f, mat=D.dark, edge=0.5)
    s.ledge(z - t * 0.7, w=0.35)
    for x, w in legs:
        _, s, _ = D.box(x, w * k, z - t, dy=dy + 1.2, d=depth - 3, fade=f, mat=D.wall, edge=0.5)
        s.strip(w * k * 0.72, w * k, D.low, z - t, D.dark, 0.03); s.strip(0, w * k, z - t - 0.6 * k, z - t, D.dark, 0.04)


# ---------------------------------------------------------------- the middle of the reference picture, traced
def Q(x, y, d):
    """A point of the reference picture (1672 x 941), at the depth d, as x and height of this city: the first room of the towers looks at it from x 11.55, height 9.38."""
    k = (16 + d) / 16
    return 11.55 + (x / 1672 - 0.5) * 23.1 * k, 9.38 + (0.5 - y / 941 * 0.76 / 0.87) * 13 * k


class Traced:
    """Boxes, cards and lights of one layer, given in the pixels of that picture."""

    def __init__(self, D, foot, sink=0.8, curve=1.6):
        self.D, self.how = D, (foot, sink, curve)

    def f(self, y, d):
        return Fade(Q(0, y, d)[1] + 2, Q(0, self.how[0], d)[1], *self.how[1:])

    def box(self, x0, x1, y0, y1, dy, mat=None, d=3.0, edge=0.5, top=None):
        D = self.D; t = D.y + dy; a, z1 = Q(x0, y0, t); b, z0 = Q(x1, y1, t)
        w = D.box(a, b - a, z1, z0, dy=dy, d=d, fade=self.f(min(y0, 560), t), edge=edge, mat=mat, roof=mat if mat else None)
        if top:
            w[1].lit(0, b - a, z1 - (Q(0, y0, t)[1] - Q(0, y0 + 1.3, t)[1]), z1, C + top, 0.03)
        return w[1]

    def pole(self, x, y0, y1, w, dy, mat=None):
        t = self.D.y + dy; self.D.pole(Q(x, 0, t)[0], Q(0, y1, t)[1], Q(0, y0, t)[1], w * 23.1 * (16 + t) / 16 / 1672, dy, self.f(520, t), mat)

    def lamp(self, x0, x1, y0, y1, dy, mat):
        t = self.D.y + dy; a, z1 = Q(x0, y0, t); b, z0 = Q(x1, y1, t); self.D.lamp(a, b, z0, z1, C + mat, dy, self.f(520, t))


def block_with_sign(D):
    """The upright block with the angle of light, two masts on it."""
    p = Traced(D, 900)
    p.box(949, 984, 553, 800, 5, D.mat); p.box(957, 963, 551.5, 554, 6, D.mat, edge=0.3)
    p.box(974, 1018, 536, 545, 6, D.mat); p.box(1003, 1015, 533, 537, 7, D.mat, edge=0.3)
    s = p.box(984, 1031, 543, 800, 3, D.wall, top="edge"); p.box(971.5, 984.5, 543, 800, 3.6, D.mat)
    p.box(985.6, 990.4, 521, 537, 6.5, D.dark, 1); p.pole(988, 498, 522, 1.5, 6.6, D.mat); p.box(992.6, 995.8, 525, 537, 6.5, D.dark, 1); p.pole(994.2, 516, 526, 1.3, 6.6, D.mat)
    p.lamp(995, 1023, 554, 556.6, 2.8, "cyan"); p.lamp(995, 1023, 558, 560, 2.8, "cyan")
    p.lamp(988.6, 992.2, 569, 630, 2.8, "cyan"); p.lamp(994.6, 997.8, 569, 630, 2.8, "cyan"); p.lamp(1004, 1024, 583.6, 584.8, 2.8, "pane_b")
    p.box(1031, 1064, 607, 800, 8, D.wall, edge=0.35); p.box(1031, 1060, 655, 800, 4, D.mat, edge=0.35); p.lamp(1046, 1060, 641, 672, 3.9, "pane_b"); p.lamp(947, 965, 647, 700, 2.7, "pane_b"); p.box(943, 960, 660, 800, 2.4, D.wall, edge=0.35)
    p.box(900, 949, 598, 800, 7, D.wall, edge=0.35); p.box(934, 939, 584, 600, 7.5, D.dark, 1, edge=0.35)


def bridge_and_house(D):
    """The long low bridge, and on its right the wide house with a row of white windows, a double light, two pairs of masts."""
    p = Traced(D, 960)
    B, W, G = D.mat, D.wall, D.dark
    # behind the roof
    p.box(1222, 1330, 516, 640, 14, B); p.box(1235, 1330, 512, 517, 14.5, B, edge=0.35)
    p.box(1167, 1226, 557, 640, 10, G); p.box(1183, 1210, 548, 558, 11, G)
    p.box(1140, 1148, 526, 640, 8, B, 2); p.pole(1143.2, 499, 527, 1.5, 8.6, B); p.box(1151, 1163, 516, 640, 8, B, 2); p.box(1153.4, 1159, 511.5, 517, 8.5, B, 1, 0.35); p.pole(1156.4, 496, 512, 1.5, 8.6, B); p.box(1148, 1151, 540, 543, 8.3, B, 1, 0.3)
    p.box(1066, 1078, 563, 640, 7, W); p.box(1078, 1117, 570, 640, 6.5, W); p.box(1088, 1099.5, 559, 571, 7, G, 1); p.pole(1095.3, 542, 560, 1.3, 7.5, B); p.pole(1107.3, 541, 571, 1.3, 7.5, B)
    p.box(1099, 1190, 575, 640, 5, B, top="edge"); p.lamp(1191, 1206, 585.5, 589, 4, "pane"); p.lamp(1208, 1218, 586, 589, 4, "pane_b")
    # the house
    p.box(1062, 1420, 603, 960, 2.4, W, edge=0.4)
    p.box(1051, 1420, 591, 605, 0, B, 9, top="edge"); p.box(1126, 1420, 604, 611, 0.6, B, 5, 0.4)
    for x0, x1, m in ((1062, 1082, G), (1098, 1127, G), (1205, 1300, G)):
        p.box(x0, x1, 610, 960, 2.2, m, 0.3, 0.3)
    for x0, x1 in ((1126, 1138), (1139.5, 1151), (1152.5, 1176), (1177.5, 1199), (1200.5, 1214), (1215.5, 1238), (1240, 1262), (1264, 1300)):
        p.lamp(x0, x1, 593.6, 600.4, -0.2, "pane")
    p.lamp(1113, 1117, 604.6, 698, 2.0, "cyan"); p.lamp(1119, 1122.6, 604.6, 698, 2.0, "cyan"); p.lamp(1137, 1138.4, 611.6, 672, 2.0, "pane_b")
    # the bridge
    p.box(860, 1077, 621, 637, -6, B, 4, 0.5); p.box(860, 1081, 619.4, 621.4, -6.3, G, 5, 0.3, top="edge"); p.box(988, 997, 637, 960, -5, B, 2, 0.4)
    for x0, x1, y, m in ((935, 983, 626.6, "pane_b"), (989, 997, 626, "pane"), (1005, 1022, 626.6, "pane"), (1027, 1070, 627, "pane_b")):
        p.lamp(x0, x1, y, y + (2.4 if m == "pane" else 1.2), -6.4, m)
    # the lower ones before it
    p.box(1187, 1400, 665, 700, -8, B, 3, 0.4, top="edge"); p.lamp(1188, 1200, 661, 665, -7.6, "pane"); p.lamp(1202, 1216, 661.6, 665, -7.6, "pane")
    p.box(1128, 1187, 686, 700, -7.5, G, 2, 0.3, top="edge"); p.lamp(1147, 1187, 683.4, 687, -7.7, "pane_b")
    p.box(1160, 1400, 691, 960, -9, G, 3, 0.4, top="edge"); p.box(1167, 1181, 709, 960, -9.2, W, 0.2, 0.3); p.box(1181, 1187, 700, 960, -9.2, B, 0.2, 0.3)
    p.box(1073, 1130, 703, 720, -9.5, B, 2, 0.4); p.box(1131, 1161, 705.4, 720, -9.4, G, 2, 0.4)
    for x0, x1 in ((1131.5, 1137.5), (1138.5, 1143), (1144.5, 1151), (1152, 1160)):
        p.lamp(x0, x1, 706, 716.6, -9.7, "pane")
    p.box(1055, 1161, 718, 960, -11, B, 3, 0.4, top="edge"); p.lamp(1121, 1125, 733, 736, -11.2, "warm"); p.lamp(1129, 1137, 733, 736, -11.2, "warm"); p.lamp(1120, 1161, 739.4, 740.6, -11.2, "pane_b")
    p.box(1010, 1060, 711, 728, -8, G, 3, 0.3, top="edge"); p.box(1000, 1066, 735, 743, -10, B, 3, 0.4, top="edge"); p.box(1022, 1056, 743, 960, -9.5, G, 2, 0.3)


# ---------------------------------------------------------------- the layers, the farthest first
def farthest():
    """Pale shapes without a line, and three of the leaning towers, white against the haze."""
    D = layer("d", 192, "d", 14, 0, -110)
    for x, w, z, top, lean, s in ((118, 36, 60, 7, 5, 1), (156, 30, 45, 6, -6, -1), (-84, 28, 38, 6, 5, 1)):
        f, low = Fade(z + 14, z - 84, 0.95, 1.0), -90.0                   # wide at the foot, slim at the top, a band of glass down one side
        m = x + w / 2 + lean * 1.5
        at = lambda u, t: (x + w * u + (m - top / 2 + top * u - x - w * u) * t, low + (z - low) * t)
        shape = lambda u0, u1, t: [at(u0, 0), at(u1, 0), at(u1, t), at(u0, t)]
        g = (lambda u: u) if s > 0 else (lambda u: 1 - u)
        D.card(shape(*sorted((g(0.0), g(0.5))), 1), 9, f, C + "white"); D.card(shape(*sorted((g(0.72), g(1.0))), 0.955), 9, f, C + "white_b")
        D.card(shape(*sorted((g(0.5), g(0.72))), 0.98), 9.1, f, C + "glass")
        for j in range(34):                                            # floors with light behind the glass
            t = 0.55 + 0.0125 * j
            u0, u1 = sorted((g(0.525), g(r.choice((0.7, 0.7, 0.62)))))
            if r.random() < 0.42:
                D.card([at(u0, t), at(u1, t), at(u1, t + 0.004), at(u0, t + 0.004)], 8.9, f, C + "cyan_c")
    D.card([(139, 19.6), (167, 19.6), (167, 21.4), (139, 21.4)], 8.8, Fade(40, -20, 0.6), C + "white"); D.card([(139, 20.2), (167, 20.2), (167, 20.9), (139, 20.9)], 8.7, Fade(40, -20, 0.6), C + "cyan_c")
    x = LEFT
    while x < RIGHT - 6:
        w = r.uniform(6, 19); z = r.choice((r.uniform(-14, 6), r.uniform(-4, 14), r.uniform(8, 24)))
        w, clear = min(w, RIGHT - x), 0 < x + w and x < 74                  # behind the middle of the reference picture the sky is empty
        z = min(z, -9 + 0.2 * w) if clear else z
        dy, f = r.uniform(0, 9), Fade(z + 3, z - 50, 0.95, 1.0)
        D.box(x, w, z, dy=dy, d=3, edge=0, fade=f)
        if r.random() < 0.55:
            D.box(x + w * r.uniform(0.1, 0.4), w * 0.4, z + r.uniform(1.5, 5), z, dy=dy, d=2, edge=0, fade=f)
        if r.random() < 0.3 and not clear:
            m = x + w * r.uniform(0.2, 0.8); D.pole(m, z, z + r.uniform(8, 20), 0.5, dy, f); D.pole(m + 1.6, z, z + r.uniform(4, 9), 0.4, dy, f)
        x += w * r.uniform(0.75, 1.15)
    D.done()


def third():
    D = layer("c", 152, "c", 20, 0.5, -90, 9)
    block_with_sign(D)
    tower(D, 5, 80, 10, 15, 0.45, 0, True, 7, -1)
    house(D, 1, (2, 18, -3, 2.2), (-6, 24, -9, 2.6), strips=((8, 1, 9, 0),), lamps=1)
    tower(D, 8, -9, 9, 8, 0.4, 0, False, 6)
    house(D, 5, (-42, -20, 4, 2.4), (-47, -14, -1, 2.0), (-52, -10, -10, 2.6), strips=((-26, 1, 8, -1),), lamps=1)
    tower(D, 1, -66, 12, 14, 0.36, 7.5, True, 0, -1)
    house(D, 7, (-94, -72, 0, 2.2), (-100, -66, -6, 2.6), top=((-84, ((0, 0.9, 5, 2), (1.4, 0.9, 6.4, 1.8), (2.6, 0.8, 3.4, 0.6))),), lamps=1)
    tower(D, 3, -114, 11, 10, 0.42, 0, True, 6)
    tower(D, 6, 101, 11, 9, 0.4, 0, True, 6)
    house(D, 2, (96, 122, -4, 2.4), (90, 130, -11, 2.8), strips=((104, 0, 9, 0),), lamps=1)
    tower(D, 1, 134, 13, 17, 0.38, 9, True, 0, 1)
    house(D, 6, (150, 176, 6, 2.4), (145, 182, 1, 2.2), (141, 188, -9, 2.6), top=((164, ((0, 1.1, 7.5, 2.4), (1.6, 1.0, 5.4, 1.2))),), lamps=1)
    tower(D, 3, 190, 9.5, 12, 0.45, 0, False, 7, -1)
    house(D, 5, (202, 224, 2, 2.2), (198, 229, -5, 2.6), strips=((206, 1, 11, 0),), lamps=1)
    table(D, 3, 84, 98, -1, 2.6, (92, 1.4)); table(D, 4, 176, 193, 0, 2.6, (184, 1.4)); table(D, 2, -56, -44, 2, 2.4)
    D.done()


def second():
    D = layer("b", 116, "b", 24, 0.55, -75, 6)
    bridge_and_house(D)
    house(D, 5, (-14, 6, -1.5, 2.2), (-18, 12, -6, 2.0), strips=((-2, 1, 10, 2),), lamps=2)
    house(D, 2, (-46, -24, 3, 2.0), (-50, -20, -1.6, 2.4), (-55, -14, -12, 2.2), top=((-33, ((0, 1.1, 7, 2.8), (1.7, 0.9, 4.6, 1.0), (3.0, 0.9, 5.6, 1.4))),), strips=((-42, 1, 9, 2),))
    house(D, 6, (-80, -58, -4, 2.2), (-85, -54, -9, 2.2), lamps=3, rails=1)
    house(D, 3, (-116, -92, 5, 2.0), (-119, -88, 0.6, 1.8), (-119.5, -82, -10, 2.4), top=((-104, ((0, 1.2, 8.6, 2.6), (1.8, 1.0, 6.4, 2.2))),), strips=((-98, 1, 9, -1), (-112, 1, 8, 0)))
    table(D, 0, -88, -56, 0.4, 2.8, (-76, 1.6), (-64, 1.3))
    house(D, 4, (74, 92, -2.6, 2.0), (69, 97, -8, 2.4), strips=((88, 1, 11, 2),), lamps=3)
    house(D, 1, (104, 130, 3.4, 2.2), (100, 135, -1.4, 2.0), (96, 140, -13, 2.4), top=((112, ((0, 0.9, 4.8, 1.4), (1.3, 0.9, 5.8, 1.6), (2.6, 0.9, 4.0, 0.8))),), strips=((125, 1, 11, -1),), rails=1)
    table(D, 7, 88, 106, 1.8, 2.6, (97, 1.5))
    house(D, 5, (148, 168, -6, 2.2), (143, 174, -10.6, 2.2), lamps=3, rails=1); table(D, 1, 134, 160, -3, 2.8, (146, 1.6))
    house(D, 2, (178, 204, 5.4, 2.0), (174, 208, 0.8, 2.2), (171, 214, -11, 2.4), top=((192, ((0, 1.2, 7.8, 3.0), (1.9, 1.2, 9.4, 2.4))),), strips=((183, 1, 9, 2),))
    house(D, 5, (212, 227, -4, 2.2), (208, 229.5, -9, 2.2), lamps=3)
    D.done()


def first():
    D = layer("a", 86, "a", 30, 0.65, -60, 4)
    # on the left of the reference picture: two wide slabs, two shafts and a row of short ones
    house(D, 4, (-12.5, 8.6, 0.2, 2.3), (-15.5, 14, -3.6, 1.9), strips=((6.2, 1, 9, 1),), lamps=6, rails=1,
          top=((-6.3, ((0, 1.0, 4.6, 1.6), (1.7, 1.4, 4.8, 2.0))), (4.0, ((0, 0.45, 2.9, 0), (0.95, 0.55, 2.9, 0), (2.3, 0.5, 2.0, 0)))))
    # on its right: the darker one with the broad double light
    house(D, 5, (76, 96, 6.0, 2.2), (72, 99, 1.8, 2.6), (69, 104, -1.6, 1.9), strips=((78, 2, 12, 2),), lamps=3, rails=1)
    house(D, 0, (44, 62, -13.5, 1.8), (40, 68, -17.6, 2.2), strips=((46, 1, 9, 0),), lamps=4, rails=1)
    house(D, 3, (-52, -30, -3, 2.0), (-57, -26, -7, 2.2), strips=((-47, 1, 13, -1),), top=((-41, ((0, 1.1, 5.4, 2.2), (1.7, 0.8, 3.6, 0.6))),), lamps=5, rails=1)
    house(D, 0, (-34, -20, -14, 1.9), (-38, -15, -18, 2.2), lamps=4, rails=1)
    house(D, 6, (-86, -66, 4.4, 2.0), (-90, -63, 0.4, 2.2), (-94, -58, -8, 2.0), strips=((-76, 1, 9, 0), (-82, 2, 12, 2)), top=((-78, ((0, 1.2, 7, 2.6), (1.8, 1.0, 5.2, 1.4))),), lamps=3, rails=1)
    house(D, 1, (-116, -102, -9, 2.0), (-119, -98, -13, 2.2), strips=((-114, 1, 8, 0),), lamps=4, rails=1)
    table(D, 2, -104, -84, -3.4, 2.4, (-96, 1.5)); table(D, 7, 58, 74, -2.4, 2.4, (65, 1.4))
    house(D, 2, (112, 134, -2, 2.2), (108, 138, -6.4, 2.0), strips=((130, 1, 10, 2),), top=((118, ((0, 0.9, 4.2, 1.2), (1.4, 1.3, 6.2, 2.4))),), lamps=5, rails=1)
    house(D, 0, (100, 113, -15, 1.9), (96, 119, -19, 2.0), lamps=3)
    house(D, 5, (150, 172, 3.2, 2.2), (146, 176, -1, 2.0), (142, 181, -9.6, 2.2), strips=((152, 1, 10, 0), (170, 2, 11, 2)), lamps=3, rails=1)
    table(D, 3, 136, 149, -4.6, 2.4, (142, 1.4))
    for x, w, z in ((-70, 17, -20), (-14, 20, -22), (29, 15, -25), (86, 13, -21), (134, 18, -18), (170, 14, -23)):    # deep below
        house(D, -3, (x, x + w, z, 1.7), (x - 4, x + w + 3, z - 4.2, 1.9), strips=((x + 5, 1, 7, r.choice((-1, 0))),), lamps=4, rails=1)
    house(D, 1, (188, 206, -7.4, 2.0), (184, 211, -11.4, 2.2), strips=((200, 1, 13, -1), (190, 1, 5, 0)), top=((192, ((0, 1.0, 4.4, 1.8), (1.5, 0.8, 3.0, 0.4))),), lamps=5, rails=1)
    house(D, 4, (214, 226, -1.6, 2.0), (211, 229.5, -5.4, 2.2), lamps=4, rails=1)
    D.done()


def air():
    rows = [C + "mist_" + k for k in "abcdef"]
    with S.part("haze", line=0, cast=0, sun=0) as p:
        veil(p, 188, -46, 8, rows); veil(p, 146, -44, 0, rows); veil(p, 110, -44, -8, rows[1:])
        for i in range(16):
            bank(p, r, r.uniform(LEFT, RIGHT - 60), r.choice((187.5, 145.5, 109.5)), r.uniform(-16, 3), r.uniform(28, 60), r.uniform(1.4, 3.2), rows[4])


farthest(); third(); second(); first(); air(); lines_first(S)

if __name__ == "__main__":
    S.save()
