"""The key room: the little room of the man who looks after the parking tower. REBUILD=1 art/place.sh keys

Its grid is game/rooms/keys_01.json: 28 wide, one level floor, a ceiling at height 6, closed on the right.
The picture is a warm box of light in a dark tower. Left a window into the cold shaft, with the desk under it, then the stove.
On the right a cabinet as wide as the wall, lit from inside, with a key for every car. It leaves a wide dark alcove free, and in the light
of the one lamp stands what there is to find, one thing or two. The last doors of the cabinet, from x 21.5 on, are of wood and stay shut:
there stands the capsule (art/blender/capsule.py).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cars
from parts import letters, smooth, stroke
from place_kit import RIM, Place, bend, circle, rect, rounded

S = Place("keys", seed=11, palette="station")
S.wide(28)
S.dry(-14, 42, 15.0, -9, 30)
F, BACK, CAB = -1.5, 5.0, 3.0                                              # the front of the floor, the back wall, the front of the cabinet
END, TOP = 25.0, 6.0                                                       # the wall on the right, the ceiling
WOOD, WALL = "small1_wood", "small1_wall"
WIN = (3.7, 8.6, 2.05, 5.15)                                               # the window into the shaft
CUP = 11.6                                                                 # here the cabinet begins
ALCOVE = (13.60, 21.30, 3.46)                                              # from x, to x, how high
BAYS = ((11.80, 13.40, 1.05, 5.36),) + tuple((13.65 + 1.925 * i, 15.475 + 1.925 * i, 3.66, 5.36) for i in range(4))      # the glass doors
SHUT = ((21.56, 23.14), (23.24, 24.82))                                    # the wooden ones
LAMP, STOVE = 17.3, 10.4
RUG = (2.9, -1.12, 1.35)                                                   # half as wide, from y, to y
R = S.rng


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


def oval(p, x, y, a, b, mat, z=0.0, n=32):
    p.poly([(x + a * math.cos(math.tau * i / n), y + b * math.sin(math.tau * i / n), z + 0.012) for i in range(n)], mat)


# ================================================================== the box
def room():
    with S.part("floor", sun=0, floor=1) as p:
        p.ground([(-10, 0), (END, 0)], F, BACK, deep=0.62, top="small1_floor", side=WOOD, lip="hall_cream")
        ys = (F + 0.12, -0.86, -0.18, 0.56, 1.38, 2.3, 3.34, BACK)         # boards
        u, v = LAMP - RUG[0], LAMP + RUG[0]                                # none under the rug: a line would show through it
        for y in ys[1:-1]:
            for a, b in ((-10, u), (v, END)) if RUG[1] < y < RUG[2] else ((-10, END),):
                p.wire([(a, y, 0.004), (b, y, 0.004)], 0.35)
        for i, (a, b) in enumerate(zip(ys, ys[1:])):
            x = -9 + (i * 2.3) % 4.1
            while x < END - 0.5:
                if not (u - 0.1 < x < v + 0.1 and b > RUG[1] and a < RUG[2]):
                    p.wire([(x, a, 0.004), (x, b, 0.004)], 0.3)
                x += 4.6 + (i % 3) * 0.7
    with S.part("rug", sun=0, floor=1, line=0.8) as p:
        a, b, c, d = LAMP - RUG[0], LAMP + RUG[0], *RUG[1:]
        for q, m, z in ((0.0, "theatre_velvet", 0.006), (0.16, "hall_gold", 0.009), (0.21, "theatre_velvet", 0.012)):
            p.poly([(a + q, c + q, z), (b - q, c + q, z), (b - q, d - q, z), (a + q, d - q, z)], m)
        for u, s in ((a, -1), (b, 1)):                                     # its fringe
            for i in range(13):
                y = c + 0.05 + (d - c - 0.1) * i / 12
                p.wire([(u, y, 0.006), (u + s * 0.13, y - 0.02, 0.006)], 0.5)
    with S.part("under the floor", sun=0) as p:
        p.below([(-10, 0), (END + 14, 0)], F + 0.22, BACK, -16, "under", 0.62)
        for x in (-3.0, 4.2, 11.4, 18.6, 25.8, 33.0):
            p.box(x, x + 1.1, F + 0.06, F + 0.22, -16, -0.64, "under", skip="ktb")
        p.tube([(-10, F + 0.02, -1.55), (END + 14, F + 0.02, -1.55)], 0.11, "navy", 10)
        for x in (0.6, 7.6, 14.8, 21.8, 29.0, 36.2):
            p.cyl((x, F + 0.02, -1.55), (x + 0.24, F + 0.02, -1.55), 0.17, "navy", 10)
    with S.part("back wall", sun=0) as p:
        a, b, c, d = WIN
        p.extrude([rect(-10, END, 0, TOP), rect(a, b, c, d)], "xz", BACK, BACK + 0.45, WALL, side=WOOD)
        p.box(-10, CUP + 0.1, BACK - 0.05, BACK, 0, 1.55, WOOD, skip="kb"); p.box(-10, CUP + 0.1, BACK - 0.11, BACK, 1.55, 1.66, WOOD, skip="k")
        for i in range(23):
            p.wire([(-9.6 + 0.95 * i, BACK - 0.055, 0.02), (-9.6 + 0.95 * i, BACK - 0.055, 1.54)], 0.4)
        p.box(-10, END, BACK - 0.10, BACK, 5.72, TOP, WOOD, skip="kt")
    with S.part("wall at the end", sun=0) as p:                            # nothing of it reaches below the floor: that would show through the boards
        p.box(END, END + 14, F, BACK + 0.45, 0, TOP + 0.5, WALL, front="under", skip="kb"); p.box(END, END + 14, F, F + 0.3, -0.62, 0, "under", skip="klrtb")
        p.box(END - 0.05, END, F + 0.14, CAB, 0, 1.55, WOOD, skip="rbk"); p.box(END - 0.11, END, F + 0.14, CAB, 1.55, 1.66, WOOD, skip="rk")
        p.box(END + 0.55, END + 1.0, F - 0.04, F, 0, TOP - 0.02, "navy", skip="ktb"); p.box(END + 1.6, END + 1.72, F - 0.04, F, -0.6, TOP - 0.02, "navy", skip="ktb")
    with S.part("ceiling", sun=0) as p:
        p.box(-10, END + 14, F + 0.02, BACK + 0.45, TOP, TOP + 0.5, WOOD, front="under", skip="tk")
        for x in (-2.6, 1.6, 5.8, 10.0, 14.2, 18.4, 22.6):
            p.box(x, x + 0.34, F + 0.12, BACK, TOP - 0.26, TOP, WOOD, skip="tk")
        p.box(-10, END + 14, F - 0.05, F + 0.3, TOP + 0.5, TOP + 0.64, "navy", skip="k")          # the girder that carries the tower
        p.box(-10, END + 14, F - 0.05, F + 0.3, TOP - 0.02, TOP + 0.08, "navy", skip="k")
        for x in range(-9, 39, 3):
            p.box(x, x + 0.12, F - 0.02, F + 0.02, TOP + 0.08, TOP + 0.5, "navy", skip="ktb")
    with S.part("dark corners", sun=0, line=0) as p:
        p.mark([(-10, 0), (2.4, 0), (4.6, 5.72), (-10, 5.72)], BACK - 0.13, "small1_dark")
        for q in ([(END - 0.12, F, 1.70), (END - 0.12, F, TOP), (END - 0.12, 4.0, TOP), (END - 0.12, 4.0, 4.4)],):
            p.poly(q[::-1], "small1_dark")
        y = BACK - 0.14                                                    # what the stove lays on the wall
        q = [(STOVE + 1.35 * i / 12, 3.55 - 3.5 * (abs(i) / 12) ** 2.2) for i in range(12, -13, -1)]
        p.mark([(min(a, CUP - 0.02), b) for a, b in q], y, "small1_shaft"); p.mark([(min(STOVE + 0.84 * (a - STOVE), CUP - 0.02), b * 0.80) for a, b in q], y, "small1_shaft", 0.01)


# ================================================================== the tower around it
def nose(p, x, y, z, w, h, mat, dark, pale, tall=0.60, deep=3.6):
    """The front of a parked car as one sees it from far away."""
    P = lambda *q: [(x + u * w, z + v * h) for u, v in q]
    for u in (0.05, 0.77):
        p.box(x + u * w, x + (u + 0.18) * w, y + 0.12, y + 0.8, z, z + 0.3 * h, dark, skip="kt")
    p.extrude(P((0.13, tall), (0.87, tall), (0.80, 0.97), (0.76, 1.0), (0.24, 1.0), (0.20, 0.97)), "xz", y + 1.0, y + deep, mat)
    p.mark(P((0.18, tall + 0.03), (0.82, tall + 0.03), (0.755, 0.94), (0.245, 0.94)), y + 1.0, dark, 0.01)
    p.extrude([(x + a * w, z + b * h) for a, b in rounded(0, 1, 0.17, tall, 0.09, 3)], "xz", y, y + deep + 0.6, mat)
    for u in (0.06, 0.74):
        p.mark(P((u, 0.36), (u + 0.20, 0.36), (u + 0.20, tall - 0.08), (u, tall - 0.08)), y, pale, 0.012)
    p.mark(P((0.30, 0.38), (0.70, 0.38), (0.70, tall - 0.10), (0.30, tall - 0.10)), y, dark, 0.012)
    p.box(x + 0.01 * w, x + 0.99 * w, y - 0.10, y, z + 0.20 * h, z + 0.31 * h, pale, skip="k")


def shaft():
    """What one sees through the window: the shaft with its rails, and the cars on the other side."""
    A, C, D, E = "theatre_sea_c", "theatre_sea_b", "theatre_hill", "theatre_sky"
    with S.part("back of the shaft", sun=0, line=0.5) as p:
        p.box(-20, 70, 17, 17.4, -4, 30, A, skip="kb")
        for z in (2.6, 7.4, 12.2):
            p.box(-20, 70, 16.6, 17, z, z + 0.3, C, skip="k")
        for x in range(-18, 66, 5):
            p.box(x, x + 0.34, 16.5, 17, -4, 30, C, skip="ktb")
    with S.part("cars across the shaft", sun=0, line=0.75) as p:
        for i, x in enumerate((0.75, 3.75, 6.75, 9.75)):
            nose(p, x, 9.6, 1.9, 2.15, 1.9 + 0.06 * (i % 2), D if i % 2 else E, A, "theatre_haze", 0.55 if i % 2 else 0.60)
            nose(p, x, 9.6, 4.95, 2.15, 1.9, E if i % 2 else D, A, "theatre_haze", 0.6)
    with S.part("rack across the shaft", sun=0, line=0.75) as p:
        for z in (1.9, 4.95):
            p.box(-4, 15, 9.3, 14.0, z - 0.32, z, C, skip="k")
        for x in (0.24, 3.24, 6.24, 9.24, 12.24):
            p.box(x, x + 0.18, 9.2, 9.5, -4, 8, C, skip="ktb")
        p.box(-4, 15, 13.9, 14.0, -4, 9, A, skip="kb")
    with S.part("mist in the shaft", sun=0, line=0) as p:
        p.mark([(-4, 0), (15, 0), (15, 2.7), (9.5, 2.3), (6.0, 3.0), (2.0, 2.4), (-4, 2.9)], 9.1, "aquarium_glow")
        p.mark(rect(-4, 15, -1, 9), 8.9, "small1_dark")                    # there is no light in there but what falls out of this window
    with S.part("rails of the shaft", sun=0) as p:
        for x in (4.05, 8.2):
            p.box(x, x + 0.14, 6.9, 7.2, -4, 7.0, "navy", skip="ktb"); p.box(x - 0.13, x + 0.27, 7.2, 7.28, -4, 7.0, "navy_edge", skip="ktb")
        for x in (6.52, 6.80):
            p.box(x, x + 0.05, 7.4, 7.45, -4, 7.0, "navy", skip="ktb")


def tower():
    """Over the ceiling the racks go on. It is dark there and quiet, the light is below."""
    with S.part("cars overhead", sun=0) as p:
        for x, mat, body in ((3.7, "navy_edge", "saloon"), (6.9, "deck", "van"), (15.6, "deck", "saloon"), (18.8, "navy_edge", "kei"), (22.0, "deck", "estate"), (25.2, "navy_edge", "saloon")):
            cars.front(p, x, 1.4, 7.05, mat, body=body)
    with S.part("racks overhead", sun=0) as p:
        for a, b in ((-8, 9.6), (15.0, 44)):
            for z in (7.05, 10.0, 13.2):
                p.box(a, b, 1.0, 6.6, z - 0.23, z, "navy", skip="k")
        for x in (-3.4, 0.1, 3.2, 6.4, 9.5, 14.95, 18.3, 21.4, 24.6, 28.2, 31.6, 35.0, 38.4):
            p.box(x, x + 0.22, 0.9, 1.2, 6.5, 14, "navy_edge", skip="ktb")
        for x in (11.7, 12.0, 12.6, 12.9):                                 # the ropes of the platform, which is somewhere far up
            p.box(x, x + 0.05, 3.4, 3.45, 6.5, 16, "navy", skip="ktb")
    with S.part("veil", sun=0, line=0) as p:
        for i in range(3):
            p.mark(rect(-10, 44, TOP + 0.5, 16), 0.7 - 0.1 * i, "hall_shade")


# ================================================================== the cabinet
TAGS = ("ferry_rust", "store_mint", "store_line", "hall_red", "store_line", "navy_drip", "store_line", "store_mint", "store_line", "hall_red")


def key(p, x, z, y, tag):
    """A key on its hook, under its tag."""
    a = math.radians(R.uniform(-10, 10))
    c, s = math.cos(a), math.sin(a)
    P = lambda *q: [(x + u * c - v * s, z + u * s + v * c) for u, v in q]
    p.mark(P((-0.052, -0.02), (0.052, -0.02), (0.056, -0.165), (-0.056, -0.165)), y, tag, 0.012)
    b = 0.03 * R.choice((-1, 1))
    p.mark(P((b - 0.046, -0.185), (b + 0.046, -0.185), (b + 0.046, -0.25), (b + 0.016, -0.275), (b - 0.016, -0.275), (b - 0.046, -0.25)), y, "under_drip", 0.010)
    p.mark(P((b - 0.016, -0.27), (b + 0.016, -0.27), (b + 0.016, -0.375), (b, -0.40), (b - 0.016, -0.385)), y, "under_drip", 0.008)


def cabinet():
    deep, hang = CAB + 0.62, CAB + 0.52
    with S.part("cabinet, inside", sun=0, line=0.7) as p:
        for x0, x1, z0, z1 in BAYS:
            p.box(x0 - 0.02, x1 + 0.02, deep, deep + 0.08, z0 - 0.02, z1 + 0.02, "small1_amber", skip="klrtb")
            p.box(x0, x1, CAB + 0.12, deep, z0 - 0.03, z0, "warm_dark", skip="fklrb")
            for a, way in ((x0, 1), (x1, -1)):
                f = [(a, CAB + 0.12, z0), (a, deep, z0), (a, deep, z1), (a, CAB + 0.12, z1)]
                p.poly(f if way > 0 else f[::-1], "small1_amber")
            p.box(x0 + 0.1, x1 - 0.1, CAB + 0.35, CAB + 0.45, z1 - 0.10, z1, "lamp", skip="ktlr")
    with S.part("light in the cabinet", sun=0, line=0) as p:               # it falls off in steps, away from the lamp at the top
        for x0, x1, z0, z1 in BAYS:
            m, w = (x0 + x1) / 2, (x1 - x0) / 2
            fall = lambda k, t: [(m - w * k, z1)] + [(m + w * k * math.cos(math.pi * i / 16), z1 - t - 0.5 * w * math.sin(math.pi * i / 16)) for i in range(16, -1, -1)] + [(m + w * k, z1)]
            for k, low, mat in ((1.0, 2.05, "pane_dim"), (1.0, 0.72, "aquarium_gold"), (0.88, 0.06, "lamp")):
                if low + 0.5 * w < z1 - z0:
                    p.mark(fall(k, low), deep, mat, 0.004 + 0.004 * (2.1 - low))
    with S.part("keys", sun=0, line=0.6) as p:
        for x0, x1, z0, z1 in BAYS:
            rows = round((z1 - z0 - 0.12) / 0.47)
            step = (z1 - z0 - 0.12) / rows
            n = round((x1 - x0 - 0.16) / 0.215)
            for r in range(rows):
                z = z1 - 0.16 - step * r
                p.mark(rect(x0, x1, z, z + 0.026), hang + 0.04, "wood_drip", 0.0)
                for k in range(n):
                    if R.random() > 0.07:
                        key(p, x0 + 0.18 + (x1 - x0 - 0.36) * k / (n - 1), z, hang, TAGS[r % len(TAGS)])
    with S.part("cabinet", sun=0) as p:
        a, b, h = ALCOVE
        p.extrude([rect(CUP, END, 0, 5.62)] + [rect(*q) for q in BAYS] + [rounded(a, b, -0.01, h, 0.55, 5, "cd")], "xz", CAB, CAB + 0.12, WOOD, side=WOOD)
        p.box(CUP, CUP + 0.1, CAB + 0.12, BACK, 0, 5.62, WOOD, skip="kf")
        p.extrude([(CAB, 5.44), (CAB - 0.10, 5.50), (CAB - 0.24, 5.60), (CAB - 0.24, 5.74), (BACK, 5.74), (BACK, 5.44)], "yz", CUP - 0.16, END, WOOD, side=WOOD)
        for x0, x1, z0, z1 in BAYS:                                        # the doors
            p.extrude([rect(x0 - 0.03, x1 + 0.03, z0 - 0.03, z1 + 0.03), rect(x0 + 0.10, x1 - 0.10, z0 + 0.10, z1 - 0.10)], "xz", CAB - 0.07, CAB, WOOD, side=WOOD, back=False)
            x = x1 - 0.045
            z = z0 + min(1.5, (z1 - z0) * 0.45)
            p.box(x - 0.025, x + 0.025, CAB - 0.13, CAB - 0.07, z - 0.13, z + 0.13, "theatre_gold", skip="k")
        for i, (x0, x1) in enumerate(SHUT):                                # two doors without glass: nothing behind the capsule shines
            p.extrude([rect(x0, x1, 0.16, 5.36), rect(x0 + 0.20, x1 - 0.20, 0.36, 5.16)], "xz", CAB - 0.07, CAB, WOOD, side=WOOD, back=False)
            x = x0 + 0.09 if i else x1 - 0.09
            p.box(x - 0.025, x + 0.025, CAB - 0.13, CAB - 0.07, 2.42, 2.68, "theatre_gold", skip="k")
        for x0, x1 in (BAYS[0][:2],):                                      # drawers under the tall one
            for z in (0.14, 0.58):
                p.box(x0, x1, CAB - 0.05, CAB, z, z + 0.38, WOOD, skip="k")
                p.box((x0 + x1) / 2 - 0.16, (x0 + x1) / 2 + 0.16, CAB - 0.11, CAB - 0.05, z + 0.17, z + 0.22, "theatre_gold", skip="k")
        for q, way in ((a, 1), (b, -1)):                                   # the alcove
            f = [(q, CAB + 0.12, 0), (q, BACK - 0.06, 0), (q, BACK - 0.06, h), (q, CAB + 0.12, h)]
            p.poly(f if way > 0 else f[::-1], WOOD)
        p.poly([(a, BACK - 0.06, h), (b, BACK - 0.06, h), (b, CAB + 0.12, h), (a, CAB + 0.12, h)], WOOD)
    with S.part("glass of the doors", sun=0, line=0) as p:
        for x0, x1, z0, z1 in BAYS:
            for off, w in ((0.35, 0.42), (0.95, 0.14)):
                q = cut([(x0 + off, z0), (x0 + off + w, z0), (x0 + off + w + 0.62 * (z1 - z0), z1), (x0 + off + 0.62 * (z1 - z0), z1)], x0 + 0.1, x1 - 0.1, z0 + 0.1, z1 - 0.1)
                if len(q) > 2:
                    p.mark(q, CAB - 0.01, "store_glass", 0.0)


def curtain():
    """In the middle the cabinet leaves room for his bed. A dark curtain is drawn before it, and before that stands what there is to find."""
    a, b, h = ALCOVE
    y, top, n = CAB + 0.55, h - 0.20, 19
    with S.part("curtain", sun=0, line=0.8) as p:
        hem = lambda x: 0.10 + 0.05 * math.sin((x - a) * math.pi * n / (b - a) * 2 / 2 + 0.6) + 0.03 * math.sin(x * 3.1)
        xs = [a - 0.1 + (b - a + 0.2) * i / 76 for i in range(77)]
        p.mark([(x, hem(x)) for x in xs] + [(b + 0.1, top), (a - 0.1, top)], y, "theatre_sea_c")
        p.tube([(a - 0.05, y - 0.06, top + 0.04), (b + 0.05, y - 0.06, top + 0.04)], 0.045, "theatre_gold", 8)
        p.mark(rect(a - 0.1, b + 0.1, -0.02, h + 0.1), y + 0.3, "lab_deep")
    with S.part("folds of the curtain", sun=0, line=0) as p:
        for i in range(n):
            x = a + (b - a) * (i + 0.18 + 0.10 * R.random()) / n
            w = (b - a) / n * R.uniform(0.40, 0.58)
            k = R.uniform(-0.10, 0.10)
            p.mark([(x + k, hem(x + k) + 0.004), (x + k + w * 1.15, hem(x + k + w) + 0.004), (x + w * 0.55, top), (x + w * 0.2, top)], y, "lab_deep", 0.006)
        inner = [(a + 0.32, 0.02), (a + 0.32, 1.9), (a + 0.46, 2.34), (a + 0.78, 2.62), (a + 1.3, 2.74), (b - 1.3, 2.74), (b - 0.78, 2.62), (b - 0.46, 2.34), (b - 0.32, 1.9), (b - 0.32, 0.02)]
        p.mark(rect(a, b, 0.02, h), y - 0.11, "small1_dark")
        p.mark([(a, h), (a, 0.02)] + inner + [(b, 0.02), (b, h)], y - 0.12, "small1_dark")      # the shadow of the cabinet on it


# ================================================================== light
def light():
    with S.part("light on the floor", sun=0, floor=1, line=0) as p:
        x0, x1 = BAYS[0][:2]
        p.poly([(x0 - 0.9, 0.35, 0.010), (LAMP - RUG[0] - 0.16, 0.35, 0.010), (x1 + 0.1, CAB - 0.06, 0.010), (x0, CAB - 0.06, 0.010)], "small1_glow")
        oval(p, LAMP, 0.25, 2.5, 1.3, "small1_glow", 0.004)
    with S.part("lamp", sun=0) as p:
        x, y, z = LAMP, 1.4, 4.72
        p.tube([(x, y, z + 0.32), (x, y, TOP)], 0.02, "frame", 6)
        p.lathe(x, y, [(0.62, z), (0.56, z + 0.06), (0.24, z + 0.24), (0.10, z + 0.38)], "hall_teal", 22)
        p.lathe(x, y, [(0.18, z - 0.10), (0.20, z - 0.02), (0.18, z + 0.02)], "lamp", 14)
    with S.part("light in the air", sun=0, line=0) as p:
        p.mark([(LAMP - 2.55, 0.0), (LAMP + 2.55, 0.0), (LAMP + 0.5, 4.68), (LAMP - 0.5, 4.68)], 1.4, "small1_shaft")


# ================================================================== what he has
def screen(p, x, y, z, w, h, d=0.75):
    """A small old monitor. Gives back its glass."""
    p.box(x, x + w, y, y + d * 0.35, z + 0.10, z + h, "crt"); p.extrude([(x + 0.08, z + 0.14), (x + w - 0.08, z + 0.14), (x + w - 0.08, z + h - 0.05), (x + 0.08, z + h - 0.05)], "xz", y + d * 0.35, y + d, "crt")
    p.box(x + w * 0.25, x + w * 0.75, y + 0.05, y + d * 0.8, z, z + 0.10, "unit_dark")
    q = (x + 0.10, x + w - 0.10, z + 0.24, z + h - 0.09)
    p.mark(rounded(*q, 0.07, 3), y, "aquarium_deep", 0.012)
    return q


def desk():
    with S.part("desk", sun=0) as p:
        x0, x1, y0, y1 = 3.85, 8.2, 2.5, 4.2
        p.box(x0, x1, y0, y1, 1.02, 1.13, WOOD); p.box(x1 - 1.35, x1 - 0.1, y0 + 0.08, y1, 0, 1.02, WOOD, skip="tb"); p.box(x0 + 0.06, x0 + 0.16, y0 + 0.08, y1, 0, 1.02, WOOD, skip="tb")
        p.box(x0 + 0.16, x1 - 1.35, y1 - 0.12, y1, 0.3, 1.02, WOOD, skip="tb")
        for z in (0.12, 0.42, 0.72):
            p.box(x1 - 1.28, x1 - 0.17, y0 + 0.04, y0 + 0.08, z, z + 0.25, WOOD, skip="k"); p.box(x1 - 0.83, x1 - 0.62, y0, y0 + 0.04, z + 0.11, z + 0.15, "theatre_gold", skip="k")
    with S.part("screens", sun=0, line=0.9) as p:
        a = screen(p, 4.10, 2.95, 1.13, 1.26, 1.04); b = screen(p, 5.52, 3.05, 1.13, 1.26, 1.04)
        x0, x1, z0, z1 = a                                                 # a car on its rack
        m, y = (x0 + x1) / 2, 2.95
        for q, mat in ((rect(x0 + 0.06, x1 - 0.06, z0 + 0.06, z0 + 0.10), "aquarium_mid"), ([(m - 0.34, z0 + 0.13), (m + 0.34, z0 + 0.13), (m + 0.34, z0 + 0.34), (m + 0.21, z0 + 0.56), (m - 0.21, z0 + 0.56), (m - 0.34, z0 + 0.34)], "aquarium_top")):
            p.mark(q, y, mat, 0.02)
        p.mark([(m - 0.25, z0 + 0.36), (m + 0.25, z0 + 0.36), (m + 0.17, z0 + 0.51), (m - 0.17, z0 + 0.51)], y, "aquarium_deep", 0.028)
        for s in (-1, 1):
            p.mark(rect(m + s * 0.23 - 0.055, m + s * 0.23 + 0.055, z0 + 0.21, z0 + 0.29), y, "aquarium_spot", 0.028)
        x0, x1, z0, z1 = b                                                 # and all the racks, one of them empty
        for i in range(4):
            for j in range(3):
                if (i, j) != (2, 1):
                    u, v = x0 + 0.09 + i * 0.23, z0 + 0.08 + j * 0.20
                    p.mark([(u, v), (u + 0.18, v), (u + 0.18, v + 0.07), (u + 0.14, v + 0.13), (u + 0.04, v + 0.13), (u, v + 0.07)], 3.05, "aquarium_top" if (i, j) != (1, 2) else "aquarium_gold", 0.02)
    with S.part("on the desk", sun=0, line=0.9) as p:
        x, y, z = 6.98, 3.1, 1.13                                          # a radio without a dial: a grille and a slot
        p.box(x, x + 0.98, y, y + 0.36, z, z + 0.60, "theatre_board"); p.mark(rect(x + 0.07, x + 0.58, z + 0.08, z + 0.52), y, "small1_wood")
        for i in range(5):
            p.wire([(x + 0.09, y - 0.012, z + 0.15 + 0.08 * i), (x + 0.56, y - 0.012, z + 0.15 + 0.08 * i)], 0.4)
        p.mark(rect(x + 0.65, x + 0.91, z + 0.34, z + 0.48), y, "pane_lit"); p.box(x + 0.69, x + 0.88, y - 0.05, y, z + 0.14, z + 0.20, "theatre_gold", skip="k")
        p.wire([(x + 0.92, y + 0.18, z + 0.60), (x + 1.15, y + 0.18, z + 1.38)], 1.0)
        x, y = 6.76, 2.72                                                  # his cup
        p.lathe(x, y, [(0.085, 1.13), (0.10, 1.31), (0.105, 1.34)], "hall_cream", 20); p.wire([(x + 0.10, y, 1.29), (x + 0.17, y, 1.27), (x + 0.16, y, 1.19), (x + 0.09, y, 1.18)], 1.0)


def coat():
    """His coat and his cap on their hooks."""
    y, x = BACK - 0.30, 9.34
    with S.part("coat", sun=0) as p:
        p.box(x - 0.62, x + 0.62, BACK - 0.16, BACK - 0.02, 4.24, 4.36, WOOD, skip="k")
        for u in (-0.42, 0.0, 0.42):
            p.box(x + u - 0.025, x + u + 0.025, BACK - 0.30, BACK - 0.16, 4.27, 4.32, "theatre_gold", skip="k")
        P = lambda *q: [(x + a, b) for a, b in q]
        p.extrude(P((-0.40, 2.02), (0.36, 1.98), (0.33, 3.10), (0.36, 3.72), (0.10, 4.16), (-0.12, 4.16), (-0.38, 3.72), (-0.34, 3.10)), "xz", y, y + 0.2, "navy")
        for s in (-1, 1):
            p.extrude(P((s * 0.20, 3.86), (s * 0.40, 3.70), (s * 0.50, 2.62), (s * 0.30, 2.58), (s * 0.24, 3.3)), "xz", y - 0.08, y, "navy")
        p.extrude(P((-0.16, 4.18), (0.14, 4.18), (0.18, 3.92), (0.0, 3.78), (-0.20, 3.92)), "xz", y - 0.10, y, "navy_edge")
        p.wire([(x, y - 0.01, 3.78), (x + 0.02, y - 0.01, 2.02)], 0.6)
        for z in (3.3, 2.9):
            p.mark(circle(x + 0.08, z, 0.03, 8), y, "theatre_gold", 0.012)


def chair():
    """His chair is turned to the stove, and it is taken."""
    x, y = 8.94, 1.75
    with S.part("chair", sun=0) as p:
        p.box(x - 0.42, x + 0.40, y, y + 0.72, 0.60, 0.68, "theatre_board")
        for u in (-0.38, 0.32):
            for v in (0.03, 0.63):
                p.box(x + u, x + u + 0.07, y + v, y + v + 0.07, 0, 0.60, "theatre_board", skip="tb")
        for v in (0.03, 0.63):
            p.extrude([(x - 0.40, 0.68), (x - 0.33, 0.68), (x - 0.43, 1.66), (x - 0.50, 1.66)], "xz", y + v, y + v + 0.07, "theatre_board")
        for z, d in ((1.44, 0.18), (1.10, 0.12)):
            p.extrude([(x - 0.33 - 0.1 * (z - 0.68), z), (x - 0.29 - 0.1 * (z - 0.68), z), (x - 0.31 - 0.1 * (z - 0.68), z + d), (x - 0.35 - 0.1 * (z - 0.68), z + d)], "xz", y + 0.05, y + 0.68, "theatre_board")
        p.box(x - 0.36, x + 0.38, y + 0.05, y + 0.67, 0.68, 0.76, "theatre_velvet")
    with S.part("cat", sun=0, line=0.9) as p:
        z, y = 0.76, 1.95
        P = lambda q: [(x + a, z + b) for a, b in q]
        body = smooth([(-0.32, 0.02), (-0.36, 0.14), (-0.27, 0.27), (-0.08, 0.335), (0.12, 0.30), (0.26, 0.20), (0.32, 0.08), (0.28, 0.01)], 4)
        p.extrude(P(body), "xz", y, y + 0.34, "hall_cream")
        p.mark(P(smooth([(-0.20, 0.30), (-0.02, 0.325), (0.02, 0.22), (-0.12, 0.17), (-0.24, 0.22)], 3, True)), y, "ferry_rust", 0.01)
        head = smooth([(0.10, 0.03), (0.09, 0.13), (0.13, 0.20)], 3)[:-1] + [(0.12, 0.29), (0.19, 0.225), (0.27, 0.225), (0.335, 0.285), (0.335, 0.19)] + smooth([(0.335, 0.19), (0.36, 0.11), (0.33, 0.03), (0.22, 0.0)], 3)
        p.extrude(P(head), "xz", y - 0.07, y, "hall_cream")
        for a in (0.17, 0.27):                                             # it sleeps
            p.wire([(x + a, y - 0.08, z + 0.115), (x + a + 0.025, y - 0.08, z + 0.10), (x + a + 0.05, y - 0.08, z + 0.115)], 0.8)
        tail = smooth([(-0.30, 0.03), (-0.12, 0.05), (0.06, 0.045), (0.15, 0.06)], 3)
        p.extrude(P(tail + [(a, b - 0.062) for a, b in tail[::-1]]), "xz", y - 0.10, y - 0.07, "ferry_rust", side="hall_cream")


def window():
    a, b, c, d = WIN
    with S.part("window", sun=0) as p:
        for u, v, z0, z1 in ((a - 0.14, a, c - 0.1, d + 0.14), (b, b + 0.14, c - 0.1, d + 0.14), (a, b, d, d + 0.14)):
            p.box(u, v, BACK - 0.12, BACK, z0, z1, WOOD, skip="k")
        p.box(a - 0.26, b + 0.26, BACK - 0.34, BACK, c - 0.14, c, WOOD, skip="k")
        for x in (a + (b - a) / 3, a + (b - a) * 2 / 3):
            p.box(x - 0.045, x + 0.045, BACK + 0.12, BACK + 0.26, c, d, WOOD, skip="ktb")
        p.box(a, b, BACK + 0.12, BACK + 0.26, d - 0.72, d - 0.64, WOOD, skip="klr")
    with S.part("glass", sun=0, line=0) as p:
        for off, w in ((0.4, 0.9), (1.6, 0.25), (4.0, 0.6)):
            q = cut([(a + off, c), (a + off + w, c), (a + off + w + 0.7 * (d - c), d), (a + off + 0.7 * (d - c), d)], a, b, c, d)
            p.mark(q, BACK + 0.1, "store_shaft", 0.0)


def stove():
    x, y = STOVE, 3.0
    with S.part("stove", sun=0) as p:
        for s in (-1, 1):
            p.box(x + s * 0.42 - 0.05, x + s * 0.42 + 0.05, y - 0.35, y - 0.25, 0, 0.34, "frame", skip="tb")
        p.lathe(x, y, [(0.50, 0.30), (0.60, 0.34), (0.60, 0.46), (0.56, 0.50), (0.58, 1.10), (0.54, 1.42), (0.40, 1.62), (0.30, 1.68)], "crt_dark", 24)
        p.lathe(x, y, [(0.44, 1.66), (0.46, 1.70), (0.46, 1.76), (0.44, 1.78)], "frame", 20)
        p.tube(bend([(x + 0.05, y + 0.25, 1.6), (x + 0.05, y + 0.45, 3.0), (x + 0.05, y + 0.45, TOP)], 0.3), 0.15, "frame", 20)
        p.lathe(x + 0.05, y + 0.45, [(0.22, 5.55), (0.22, 5.62)], "theatre_gold", 20)
    with S.part("fire", sun=0, line=0.8) as p:
        q = rounded(x - 0.27, x + 0.27, 0.66, 1.14, 0.16, 4, "cd")
        p.mark(rounded(x - 0.34, x + 0.34, 0.60, 1.21, 0.2, 4, "cd"), y - 0.60, "theatre_gold", 0.0); p.mark(q, y - 0.60, "cistern_orange", 0.012)
        p.mark([(x - 0.24, 0.68), (x + 0.24, 0.68), (x + 0.14, 0.86), (x + 0.02, 0.76), (x - 0.10, 0.92)], y - 0.60, "lamp", 0.016)
        for i in range(1, 5):
            u = x - 0.27 + 0.108 * i
            p.box(u - 0.018, u + 0.018, y - 0.66, y - 0.62, 0.66, 1.14, "frame", skip="ktb")
    with S.part("light of the fire", sun=0, floor=1, line=0) as p:
        oval(p, x, 1.5, 1.45, 0.9, "small1_glow", 0.004)
    with S.part("steam", sun=0, line=0) as p:
        q = smooth([(0.0, 0.0), (0.10, 0.22), (0.02, 0.46), (0.14, 0.74), (0.08, 1.02)], 5)
        w = lambda i: 0.055 * math.sin(math.pi * min(1.0, (i + 1.5) / len(q))) + 0.004
        p.mark([(x + 0.45 + a - w(i), 2.16 + b) for i, (a, b) in enumerate(q)] + [(x + 0.45 + a + w(i), 2.16 + b) for i, (a, b) in reversed(list(enumerate(q)))], y - 0.05, "palmhouse_glare")
    with S.part("kettle", sun=0, line=0.9) as p:
        z = 1.78
        p.lathe(x, y - 0.05, [(0.22, z), (0.29, z + 0.06), (0.28, z + 0.20), (0.18, z + 0.33), (0.07, z + 0.36)], "theatre_gold", 16)
        p.tube([(x + 0.24, y - 0.05, z + 0.12), (x + 0.40, y - 0.05, z + 0.26), (x + 0.44, y - 0.05, z + 0.34)], 0.04, "theatre_gold", 8, r2=0.03)
        p.wire([(x - 0.22 + 0.44 * i / 10, y - 0.05, z + 0.28 + 0.30 * math.sin(math.pi * i / 10)) for i in range(11)], 1.6)


room(); shaft(); tower(); cabinet(); curtain(); light(); desk(); coat(); chair(); window(); stove()

if __name__ == "__main__":
    S.save()
