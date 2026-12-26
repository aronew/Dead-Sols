"""The low quay behind the hall: wet stone, crates under a net, three lamps, the shelter of the water bus, the boats, the second pier.
Everything stands where plan.md says."""
import math
import random

from place_kit import bend, circle, rect, rounded
from harbour_hall import F, H, Near, crane_flat, sign
from harbour_parts import Flat, person

Q = -7.0
LAMPS, LANDING = (68.2, 78.9, 91.5), 78.9
E = 140.0
WATER_TOP = -7.56


def ground(S):
    look = dict(top=H + "quay", ramp=H + "quay", side=H + "front", bevel=0.05)
    with S.part("quay", floor=1) as p:
        p.ground([(61, Q), (E, Q)], F, 2.6, deep=0.7, **look)
    with S.part("quay, front") as p:
        p.box(61, E, F + 0.16, 2.5, -9.6, Q - 0.68, H + "front_low", skip="t")
        p.box(61, E, 2.45, 2.62, -9.6, Q - 0.05, H + "front_low", skip="tf")
        r = random.Random(4)
        x = 62.4
        while x < 91:                                                          # old tyres on chains, as every quay has them
            c, z = circle(x, Q - 0.52, 0.30, 18), Q - 0.52
            p.extrude([c, circle(x, z, 0.14, 12)], "xz", F - 0.13, F + 0.02, H + "tyre")
            p.wire([(x - 0.16, F - 0.05, z + 0.25), (x - 0.1, F - 0.02, Q - 0.08)], 0.8); p.wire([(x + 0.16, F - 0.05, z + 0.25), (x + 0.1, F - 0.02, Q - 0.08)], 0.8)
            x += r.choice((4.6, 5.4, 6.3))
    with S.part("joints of the quay", floor=1, cast=0) as p:
        z = Q + 0.007
        r = random.Random(12)
        for y in (-0.55, 0.55, 1.6):
            p.wire([(61, y, z), (E, y, z)], 0.32)
        ys = (F + 0.05, -0.55, 0.55, 1.6, 2.6)
        for a, b in zip(ys, ys[1:]):
            x = 61 + r.uniform(0.6, 2.0)
            while x < 108:
                p.wire([(x, a, z), (x, b, z)], 0.32); x += r.choice((1.8, 2.3, 2.7))
        for x in (64.0, 67.1, 70.6, 74.9, 79.4, 83.8, 88.6, 93.0):
            p.wire([(x, F - 0.006, Q - 0.07), (x, F - 0.006, Q - 0.68)], 0.42)
        for x in (66.3, 76.9, 88.0):
            p.box(x, x + 0.9, 1.75, 2.15, Q, Q + 0.012, H + "grate", skip="b")
            for i in range(1, 6):
                p.wire([(x + 0.15 * i, 1.77, z + 0.01), (x + 0.15 * i, 2.13, z + 0.01)], 0.4)
        p.poly([(70, 1, Q - 0.3), (70.1, 1, Q - 0.3), (70, 1, Q - 0.29)], H + "quay")
    with S.part("bollards") as p:
        for x in (66.4, 76.2, 87.2, 95.0):
            p.lathe(x, 2.1, [(0.26, Q), (0.26, Q + 0.06), (0.17, Q + 0.12), (0.16, Q + 0.36), (0.25, Q + 0.42), (0.25, Q + 0.50), (0.12, Q + 0.54)], H + "plate", 14)
    with S.part("ropes", cast=0) as p:
        for (x0, z0, y0), (x1, z1, y1) in (((66.4, Q + 0.34, 2.1), (65.6, -6.25, 6.5)), ((76.2, Q + 0.34, 2.1), (72.9, -6.2, 6.5)), ((76.2, Q + 0.38, 2.1), (80.4, -6.1, 5.3)), ((87.2, Q + 0.34, 2.1), (90.1, -6.0, 5.6))):
            p.wire([(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t - 0.9 * t * (1 - t)) for t in (i / 8 for i in range(9))], 1.0)


def crates(S):
    look = dict(top=H + "crate_top", ramp=H + "crate_top", side=H + "crate", bevel=0.05, rim=H + "crate")
    boxes = ((70.0, 71.97, Q, -1.2, 1.2), (72.03, 74.0, Q, -1.2, 1.2), (71.0, 73.0, Q + 1, -1.12, 1.05))
    for i, (x0, x1, z, y0, y1) in enumerate(boxes):
        with S.part(f"crate {i}", floor=1) as p:
            p.ground([(x0, z + 1), (x1, z + 1)], y0, y1, deep=1.0, ends="ab", **look)
    with S.part("boards and straps of the crates", cast=0) as p:
        r = random.Random(5)
        for x0, x1, z, y0, y1 in boxes:
            y = y0 - 0.008
            for k in (0.26, 0.50, 0.73):
                p.wire([(x0 + 0.02, y, z + k), (x1 - 0.02, y, z + k)], 0.42)
            for x in (x0 + 0.16, x1 - 0.16):
                p.box(x - 0.075, x + 0.075, y0 - 0.05, y0, z + 0.02, z + 0.93, H + "crate_b", skip="k")
                p.bolts([(x, z + k) for k in (0.13, 0.38, 0.62, 0.85)], y0 - 0.05, r=0.02, w=0.4)
            p.wire([(x0 - 0.008, y0 + 0.1, z + 0.5), (x0 - 0.008, y1, z + 0.5)], 0.4)
        # stencils: a small crane, lines of a waybill, an arrow for this side up
        crane_flat(p, 70.95, -1.21, Q + 0.30, 0.42, 1, ("crate_ink", "crate_ink", "crate_ink"))
        p.mark(rect(73.05, 73.55, Q + 0.34, Q + 0.70), -1.2, H + "waybill")
        for k in range(4):
            p.wire([(73.1, -1.215, Q + 0.41 + 0.07 * k), (73.1 + r.uniform(0.2, 0.4), -1.215, Q + 0.41 + 0.07 * k)], 0.5)
        for x in (71.62, 72.38):
            p.mark([(x - 0.10, Q + 1.52), (x + 0.10, Q + 1.52), (x, Q + 1.70)], -1.12, H + "crate_ink"); p.mark(rect(x - 0.035, x + 0.035, Q + 1.30, Q + 1.515), -1.12, H + "crate_ink")
        for x0, x1, za, zb, y in ((71.0, 70.0, Q + 2, Q + 1.02, -1.16), (73.0, 74.0, Q + 2, Q + 1.02, -1.16)):          # the straps that hold the pile
            p.wire([(x0, y, za - 0.05), (x1 + (0.12 if x1 < x0 else -0.12), y - 0.04, zb)], 1.1)


def lamps(S):
    with S.part("lamps of the quay") as p:
        for x in LAMPS:
            if x == LANDING:
                continue
            p.box(x - 0.2, x + 0.2, 1.95, 2.35, Q, Q + 0.22, H + "plate")
            p.tube([(x, 2.15, Q + 0.2), (x, 2.15, -2.75)] + bend([(x, 2.15, -2.7), (x + 0.03, 2.1, -2.36), (x + 0.55, 1.8, -2.30)], 0.3, 5), 0.062, H + "steel", 8)
            p.box(x + 0.35, x + 1.6, 1.42, 1.82, -2.30, -2.19, H + "steel")
            p.box(x - 0.11, x + 0.11, 2.02, 2.12, Q + 0.9, Q + 1.35, H + "steel_b")
    with S.part("light of the lamps", line=0.5, sun=0, cast=0) as p:
        for x in LAMPS:
            if x == LANDING:
                continue
            p.box(x + 0.42, x + 1.53, 1.46, 1.78, -2.36, -2.30, H + "lamp_near", skip="t")
    with S.part("light under the lamps", line=0, sun=0, cast=0, floor=1) as p:
        r = random.Random(2)
        for x in LAMPS:
            c = x + 0.97
            for k in (1.5, 1.05, 0.66) if x == LANDING else (1.0, 0.66):
                p.poly([(c + 2.35 * k * math.cos(math.tau * i / 36), 0.55 + 1.75 * min(k, 1.1) * math.sin(math.tau * i / 36), Q + 0.012 + 0.002 * k) for i in range(36)], H + "lamp_pool")
            for i in range(15):                                               # and its torn column on the wet stone
                y = 1.35 - 0.19 * i
                if y < F + 0.08 or r.random() < 0.12:
                    continue
                w = 0.42 * r.choice((0.5, 0.7, 0.9, 1.0, 1.3)); q = c + r.uniform(-0.06, 0.06)
                p.poly([(q - w, y - 0.06, Q + 0.018), (q + w, y - 0.06, Q + 0.018), (q + w * 0.9, y + 0.05, Q + 0.018), (q - w * 0.9, y + 0.05, Q + 0.018)], H + "deck_hot")
    # no cone of light in the air here: open water would show it as a solid block


def landing_light(S):
    """The tallest lamp of the quay stands where the leap off the bow comes down. From the bow one sees its lamps long before one sees the ground."""
    x = LANDING
    with S.part("mast at the landing") as p:
        p.box(x - 0.26, x + 0.26, 1.9, 2.4, Q, Q + 0.3, H + "plate"); p.box(x - 0.08, x + 0.08, 2.07, 2.23, Q + 0.3, 2.5, H + "steel")
        p.box(x - 1.25, x + 1.25, 2.02, 2.12, 2.18, 2.30, H + "steel")
        for d in (-1.0, -0.36, 0.36, 1.0):                                       # four lamps on a beam, turned down
            p.extrude([[(1.75, 1.82), (2.02, 2.04), (1.9, 2.18), (1.6, 1.98)]], "yz", x + d - 0.24, x + d + 0.24, H + "lamp_cap")
        for k in range(7):
            p.box(x - 0.2, x + 0.2, 2.0, 2.05, Q + 1.2 + 1.1 * k, Q + 1.25 + 1.1 * k, H + "steel", skip="kb")
    with S.part("lamps at the landing", line=0.6, sun=0, cast=0) as p:
        for d in (-1.0, -0.36, 0.36, 1.0):
            p.box(x + d - 0.21, x + d + 0.21, 1.58, 1.62, 1.74, 1.94, H + "lamp_near", skip="k")
    with S.part("glow of the lamps at the landing", line=0, sun=0, cast=0) as p:
        for k in (0.55, 0.9):
            p.mark(rounded(x - 1.0 - k, x + 1.0 + k, 1.84 - k, 1.84 + k, k * 0.95, 6), 2.5, H + "glow_c")
    with S.part("board at the landing", cast=0, when=1) as p:
        p.extrude([rounded(x - 0.5, x + 0.5, -0.25, 1.45, 0.06, 3)], "xz", 1.86, 1.94, H + "mark_board", front=H + "mark_board", side=H + "mark_side")
    with S.part("board at the landing, light", line=0.35, sun=0, cast=0, when=1) as p:
        crane_flat(p, x - 0.02, 1.848, 0.68, 0.62, 1)
        for k in range(2):
            z = 0.48 - 0.27 * k
            p.mark([(x - 0.24, z), (x, z - 0.18), (x + 0.24, z), (x + 0.24, z - 0.13), (x, z - 0.31), (x - 0.24, z - 0.13)], 1.848, H + ("mark_b", "mark_a")[k])


def train_sign(S, name, x, y, z, way, when, floor):
    """Beside the way out: the train stops behind it. A small train of light and a stroke that shows the way."""
    with S.part(name, when=when, cast=0) as p:
        p.extrude([rounded(x - 0.85, x + 0.85, z, z + 0.8, 0.05, 3)], "xz", y, y + 0.07, H + "mark_board", front=H + "mark_board", side=H + "mark_side")
        p.box(x - 0.045, x + 0.045, y + 0.02, y + 0.10, floor, z, H + "steel"); p.box(x - 0.16, x + 0.16, y - 0.06, y + 0.18, floor, floor + 0.05, H + "steel")
    with S.part(name + ", light", when=when, line=0.35, sun=0, cast=0) as p:
        q = lambda *ps: [(x + way * a, z + b) for a, b in ps]
        p.mark(q((-0.72, 0.20), (0.26, 0.20), (0.36, 0.27), (0.34, 0.36), (0.18, 0.62), (0.08, 0.66), (-0.72, 0.66)), y - 0.012, H + "mark_a")
        for a, b in ((-0.64, -0.46), (-0.38, -0.20)):
            p.mark(q((a, 0.40), (b, 0.40), (b, 0.57), (a, 0.57)), y - 0.018, H + "mark_board")
        p.mark(q((-0.10, 0.40), (0.23, 0.40), (0.13, 0.56), (-0.10, 0.56)), y - 0.018, H + "mark_board")
        p.mark(q((-0.72, 0.29), (0.35, 0.29), (0.36, 0.33), (-0.72, 0.33)), y - 0.018, H + "mark_c")
        p.mark(q((-0.76, 0.11), (0.40, 0.11), (0.40, 0.15), (-0.76, 0.15)), y - 0.012, H + "mark_b")
        p.mark(q((0.50, 0.18), (0.72, 0.40), (0.50, 0.62), (0.50, 0.46), (0.56, 0.40), (0.50, 0.34)), y - 0.012, H + "mark_b")


def shelter(S):
    x0, x1 = 82.0, 86.0
    with S.part("roof of the shelter", floor=1) as p:
        p.ground([(x0, -4), (x1, -4)], -1.2, 2.0, deep=0.24, ends="ab", top=H + "roof", ramp=H + "roof", side=H + "front", bevel=0.05, rim=H + "front")
    with S.part("shelter") as p:
        for x in (x0 + 0.12, x1 - 0.12):
            p.box(x - 0.07, x + 0.07, 1.74, 1.88, Q, -4.24, H + "steel"); p.box(x - 0.16, x + 0.16, 1.66, 1.96, Q, Q + 0.05, H + "plate")
            p.extrude([[(0.2, -4.24), (1.74, -4.95), (1.74, -4.24)]], "yz", x - 0.04, x + 0.04, H + "steel")
        p.box(x0 + 0.12, x1 - 0.12, 1.78, 1.84, -6.62, -6.54, H + "steel"); p.box(x0 + 0.12, x1 - 0.12, 1.78, 1.84, -4.62, -4.54, H + "steel")
        for x in (83.35, 84.68):
            p.box(x - 0.025, x + 0.025, 1.79, 1.83, -6.54, -4.6, H + "steel")
        p.box(82.55, 84.75, 0.95, 1.50, -6.52, -6.44, H + "wood"); p.box(82.55, 84.75, 1.52, 1.58, -6.12, -5.92, H + "wood")          # a bench
        for x in (82.8, 84.5):
            p.box(x - 0.04, x + 0.04, 1.0, 1.56, Q, -6.52, H + "steel"); p.box(x - 0.03, x + 0.03, 1.58, 1.62, -6.5, -5.9, H + "steel")
        p.box(84.98, 85.72, 1.66, 1.76, -6.25, -4.72, H + "steel")
    with S.part("light of the shelter", line=0.6, sun=0, cast=0) as p:
        p.box(x0 + 0.35, x1 - 0.35, 0.1, 0.35, -4.30, -4.245, H + "lamp_near", skip="t")
        for x in (82.55, 83.72, 85.0):                                        # panes: a few slanting strokes, more one does not see of glass
            for d, w in ((0.0, 0.10), (0.18, 0.035)):
                p.wire([(x + d, 1.78, -6.3), (x + d + 0.42, 1.78, -5.0)], 6 * w)
        p.mark(rect(85.03, 85.67, -6.18, -4.79), 1.66, H + "timetable")
        r = random.Random(7)
        crane_flat(p, 85.33, 1.645, -5.24, 0.34, 1, ("table_ink", "table_ink", "table_ink"))
        for i in range(6):
            z = -5.42 - 0.115 * i
            p.mark(rect(85.10, 85.10 + r.uniform(0.18, 0.28), z, z + 0.045), 1.655, H + "table_ink"); p.mark(rect(85.42, 85.42 + r.uniform(0.08, 0.19), z, z + 0.045), 1.655, H + "table_ink")
    with S.part("light on the floor of the shelter", line=0, sun=0, cast=0, floor=1) as p:
        p.poly([(x0 - 0.1, -1.15, Q + 0.012), (x1 + 0.1, -1.15, Q + 0.012), (x1 - 0.1, 1.9, Q + 0.012), (x0 + 0.1, 1.9, Q + 0.012)], H + "lamp_pool")
    S.dry(81.7, 86.3, -4.2, -1.2, 2.0)


def hull(p, a, b, y0, y1, deck, mat, low, stern=0.55, rake=1.6, n=9):
    """A hull from the side: straight stern, a bow that leans forward and narrows. Its near side bends in towards the bow."""
    base = -8.4
    top = lambda t: deck + 0.42 * max(0.0, t - 0.55) ** 2 / 0.2                  # the deck line rises to the bow
    side = lambda t: y0 + (y1 - y0) * 0.5 * max(0.0, (t - 0.62) / 0.38) ** 2.0   # and the side turns in
    xs = [i / n for i in range(n + 1)]
    X = lambda t, z: a + (b - a) * t - (rake * (1 - (z - base) / (top(1) - base)) * max(0.0, (t - 0.55) / 0.45) if t > 0.55 else -stern * (1 - (z - base) / (deck - base)) * max(0.0, (0.2 - t) / 0.2))
    for z0f, z1f, m in ((0.0, 0.42, low), (0.42, 1.0, mat)):
        for t0, t1 in zip(xs, xs[1:]):
            q = lambda t, f: (X(t, base + (top(t) - base) * f), side(t) + 0.25 * (1 - f), base + (top(t) - base) * f)
            A, B, C, D = q(t0, z0f), q(t1, z0f), q(t1, z1f), q(t0, z1f)
            p.face(p.pts([A, B, C]), m, True); p.face(p.pts([A, C, D]), m, True)
    p.poly([(X(0, base) , y0 + 0.25, base), (a, y0, top(0)), (a, y1, top(0)), (X(0, base), y1, base)], mat)
    line = [(X(t, top(t)), side(t), top(t)) for t in xs]
    for (xa, ya, za), (xb, yb, zb) in zip(line, line[1:]):                       # the deck, piece by piece
        p.poly([(xa, ya, za), (xb, yb, zb), (xb, y1 - (yb - y0), zb), (xa, y1 - (ya - y0), za)] if abs(za - zb) < 1e-6 else [(xa, ya, za), (xb, yb, zb), (xb, y1 - (yb - y0), zb)], H + "boat_deck")
        if abs(za - zb) >= 1e-6 and (y1 - (yb - y0)) - yb < 1e-6:
            pass
        elif abs(za - zb) >= 1e-6:
            p.poly([(xa, ya, za), (xb, y1 - (yb - y0), zb), (xa, y1 - (ya - y0), za)], H + "boat_deck")
    p.wire([(x, y - 0.012, z) for x, y, z in line], 0.9)
    return lambda t, f: (X(t, base + (top(t) - base) * f), side(t) + 0.25 * (1 - f) - 0.015, base + (top(t) - base) * f)


def stripe(p, on, f0, f1, mat, t0=0.0, t1=1.0, n=12):
    for i in range(n):
        a, b = t0 + (t1 - t0) * i / n, t0 + (t1 - t0) * (i + 1) / n
        p.face(p.pts([on(a, f0), on(b, f0), on(b, f1)]), mat, True); p.face(p.pts([on(a, f0), on(b, f1), on(a, f1)]), mat, True)


def water_bus(S, a=79.8, y=5.2, name="water bus", rnd=3):
    b, y1 = a + 10.8, y + 2.8
    with S.part(f"{name}, hull") as p:
        on = hull(p, a, b, y, y1, -6.15, H + "boat", H + "boat_low")
    with S.part(f"{name}, lines", line=0, sun=0, cast=0) as p:
        stripe(p, on, 0.86, 0.905, H + "boat_red"); stripe(p, on, 0.62, 0.66, H + "boat_line")
        crane_flat(p, a + 0.95, y - 0.03, -6.72, 0.34, 1, ("boat_line", "boat_line", "boat_line"))
    c0, c1, cz, top = a + 1.5, a + 8.2, -6.12, -4.05
    with S.part(f"{name}, cabin") as p:
        yy = y + 0.38
        wins = [(c0 + 0.2 + 1.07 * i, c0 + 0.2 + 1.07 * i + 0.93) for i in range(6)]
        p.extrude([rect(c0, c1, cz, top)] + [rect(u, v, cz + 0.58, top - 0.22) for u, v in wins], "xz", yy, yy + 0.06, H + "boat_cabin")
        p.poly([(c0, y1 - 0.4, cz), (c0, yy, cz), (c0, yy, top), (c0, y1 - 0.4, top)], H + "boat_cabin_b")
        p.poly([(c1, yy, cz), (c1 + 0.55, yy, cz), (c1, yy, top)], H + "boat_cabin"); p.poly([(c1 + 0.55, yy, cz), (c1 + 0.55, y1 - 0.4, cz), (c1, y1 - 0.4, top), (c1, yy, top)], H + "boat_glass")
        p.extrude([[(c0 - 0.35, top), (c1 + 0.45, top), (c1 + 0.25, top + 0.17), (c0 - 0.15, top + 0.17)]], "xz", yy - 0.2, y1 - 0.2, H + "boat_roof")
        p.box(c0 + 0.9, c0 + 2.5, yy + 0.5, y1 - 0.8, top + 0.17, top + 0.5, H + "boat_cabin"); p.box(c1 - 2.1, c1 - 0.5, yy + 0.35, y1 - 0.7, top + 0.17, top + 0.95, H + "boat_cabin")
        p.mark(rect(c1 - 1.95, c1 - 0.65, top + 0.42, top + 0.84), yy + 0.35, H + "boat_glass")
        p.tube([(c1 - 1.3, yy + 1.0, top + 0.95), (c1 - 1.3, yy + 1.0, top + 2.5)], 0.03, H + "steel", 6); p.tube([(c1 - 1.75, yy + 1.0, top + 2.0), (c1 - 0.85, yy + 1.0, top + 2.0)], 0.018, H + "steel", 5)
        p.railing(a + 0.15, c0 - 0.35, y + 0.2, -6.15, H + "steel", h=0.85, step=0.6, r=0.025); p.railing(c1 + 0.7, b - 0.75, y + 0.95, -6.05, H + "steel", h=0.85, step=0.8, r=0.025)
        for x in (a + 0.9, a + 4.1, a + 7.3):                                    # fenders over the side
            p.lathe(x, y - 0.10, [(0.03, -6.45), (0.10, -6.55), (0.11, -7.0), (0.04, -7.12)][::-1], H + "tyre", 9); p.wire([(x, y - 0.1, -6.45), (x, y, -6.12)], 0.8)
        q = circle(c0 + 0.02, cz + 0.32, 0.2, 14)
    with S.part(f"{name}, light inside", line=0.6, sun=0, cast=0) as p:
        m = Near(p); back = yy + 1.25
        p.poly([(c0 + 0.05, back, cz), (c1 - 0.05, back, cz), (c1 - 0.05, back, top), (c0 + 0.05, back, top)], H + "bus_in")
        p.poly([(c0 + 0.05, back - 0.01, top - 0.75), (c1 - 0.05, back - 0.01, top - 0.75), (c1 - 0.05, back - 0.01, top), (c0 + 0.05, back - 0.01, top)], H + "bus_hot")
        r = random.Random(rnd)
        for i in range(7):                                                      # rows of seats, three people, poles to hold on to
            x = c0 + 0.45 + 0.92 * i
            p.mark(rounded(x, x + 0.42, cz + 0.2, cz + 1.0, 0.08, 3), back - 0.4, H + "bus_seat")
        for i, (x, way) in enumerate(((c0 + 1.35, 1), (c0 + 3.6, -1), (c0 + 5.5, 1))):
            person(m, Flat((x - 1, back - 0.55), (x + 1, back - 0.55)), 1.0, cz + 0.05, 1.62 - 0.07 * i, H + "bus_folk", 0.02 * way, 0.0, way, 1.1)
        for x in (c0 + 0.8, c0 + 2.9, c0 + 5.0):
            p.box(x - 0.012, x + 0.012, back - 0.75, back - 0.73, cz, top, H + "bus_seat")
        p.mark(rect(c1 - 1.9, c1 - 0.7, top + 0.46, top + 0.56), yy + 0.34, H + "bus_dim")
        p.lathe(c1 - 1.3, yy + 1.0, [(0.05, top + 2.5), (0.09, top + 2.56), (0.05, top + 2.66)], H + "lamp_near", 8)
        p.box(c0 + 1.0, c0 + 2.4, yy + 0.44, yy + 0.5, top + 0.21, top + 0.46, H + "mark_board", skip="k"); 
        for i in range(6):
            p.mark(rect(c0 + 1.1 + 0.2 * i, c0 + 1.1 + 0.2 * i + r.uniform(0.08, 0.16), top + 0.29, top + 0.38), yy + 0.435, H + "lamp_near")
    with S.part(f"{name}, light on the water", line=0, sun=0, cast=0) as p:
        for u, v in wins:
            p.poly([(u + 0.05, yy + 0.02, cz + 0.62), (v - 0.4, yy + 0.02, cz + 0.62), (v - 0.1, yy + 0.02, top - 0.24), (u + 0.35, yy + 0.02, top - 0.24)], H + "glint")


def dark_boat(S):
    a, y = 64.6, 6.4
    b, y1 = a + 9.0, y + 2.6
    with S.part("sleeping boat, hull") as p:
        on = hull(p, a, b, y, y1, -6.25, H + "boat_dark", H + "boat_low")
    with S.part("sleeping boat, lines", line=0, sun=0, cast=0) as p:
        stripe(p, on, 0.90, 0.94, H + "boat_line_b")
    with S.part("sleeping boat, house") as p:
        yy = y + 0.45
        p.extrude([[(a + 1.0, -6.25), (a + 3.7, -6.25), (a + 3.45, -4.25), (a + 1.15, -4.25)]], "xz", yy, y1 - 0.4, H + "boat_cabin")
        p.extrude([[(a + 0.85, -4.25), (a + 3.75, -4.25), (a + 3.6, -4.1), (a + 1.0, -4.1)]], "xz", yy - 0.15, y1 - 0.25, H + "boat_roof")
        for u in (a + 1.35, a + 2.05, a + 2.75):
            p.mark([(u, -5.35), (u + 0.55, -5.35), (u + 0.52, -4.55), (u + 0.02, -4.55)], yy, H + "boat_glass_b")
        p.box(a + 4.3, a + 6.4, yy + 0.2, y1 - 0.5, -6.25, -5.75, H + "boat_cabin"); p.box(a + 4.2, a + 6.5, yy + 0.12, y1 - 0.45, -5.75, -5.66, H + "boat_roof")
        p.tube([(a + 3.95, yy + 0.6, -6.2), (a + 3.95, yy + 0.6, -2.6)], 0.05, H + "steel", 7); p.tube([(a + 3.95, yy + 0.6, -5.3), (a + 7.3, yy + 0.6, -3.6)], 0.035, H + "steel", 6)      # mast and boom
        p.wire([(a + 3.95, yy + 0.6, -2.7), (a + 7.3, yy + 0.6, -3.6)], 0.7); p.wire([(a + 7.3, yy + 0.6, -3.6), (a + 7.32, yy + 0.6, -5.2)], 0.7); p.wire([(a + 3.95, yy + 0.6, -2.7), (a + 0.2, yy + 0.6, -6.2)], 0.6)
        p.box(a + 7.2, a + 7.44, yy + 0.5, yy + 0.7, -5.4, -5.2, H + "plate")
        for x in (a + 2.2, a + 6.4):
            p.lathe(x, y - 0.1, [(0.03, -6.5), (0.10, -6.6), (0.11, -7.05), (0.04, -7.15)][::-1], H + "tyre", 9); p.wire([(x, y - 0.1, -6.5), (x, y, -6.25)], 0.8)
    with S.part("sleeping boat, lamp", line=0.5, sun=0, cast=0) as p:
        p.lathe(a + 3.95, y + 1.05, [(0.05, -2.6), (0.10, -2.52), (0.06, -2.40)], H + "ring_light", 8)
        p.mark(rect(a + 1.42, a + 1.62, -4.9, -4.6), y + 0.44, H + "bus_dim")


def far_boats(S):
    """A lit water bus that crosses far out, and its light on the water."""
    y, z = 30.0, -7.5
    x = 130.0
    way = dict(line=0, sun=0, cast=0, goes=[-184.0, 0, 95, 20, 34])
    with S.part("water bus far out", **way) as p:
        p.poly([(x + 1.2, y, z), (x + 10.6, y, z), (x + 10.9, y, z + 1.3), (x, y, z + 1.55)], H + "boat")
        p.poly([(x + 2.6, y + 0.05, z + 1.2), (x + 9.4, y + 0.05, z + 1.2), (x + 9.4, y + 0.05, z + 3.1), (x + 3.2, y + 0.05, z + 3.1)], H + "boat_cabin")
        p.poly([(x + 3.0, y - 0.01, z + 3.1), (x + 9.7, y - 0.01, z + 3.1), (x + 9.6, y - 0.01, z + 3.32), (x + 3.2, y - 0.01, z + 3.32)], H + "boat_roof")
        p.poly([(x + 0.55, y - 0.02, z + 0.98), (x + 10.8, y - 0.02, z + 0.86), (x + 10.82, y - 0.02, z + 0.96), (x + 0.45, y - 0.02, z + 1.08)], H + "boat_red")
        for i in range(6):
            p.poly([(x + 3.3 + i, y - 0.02, z + 1.75), (x + 4.12 + i, y - 0.02, z + 1.75), (x + 4.12 + i, y - 0.02, z + 2.8), (x + 3.3 + i, y - 0.02, z + 2.8)], H + "bus_in")
        r = random.Random(9)
        for i in range(9):
            a = x + 3.0 + 6.4 * r.random(); yy = 28.4 - 0.9 * i; w = r.uniform(0.3, 1.0) * (1 - 0.05 * i)
            p.poly([(a - w, yy, WATER_TOP), (a + w, yy, WATER_TOP), (a + w * 0.9, yy + 0.35, WATER_TOP), (a - w * 0.9, yy + 0.35, WATER_TOP)], H + "bus_dim")


def second_pier(S):
    """The concrete that closes the picture on the right when nothing follows: like the pier on the left, without a door."""
    x0, x1, y0, y1 = 89.0, 97.0, 3.4, 5.0
    with S.part("second pier") as p:
        p.box(x0 + 0.35, 120, y0, y1, -9.0, 20.0, H + "pier", left=H + "pier_side", skip="k")
        p.extrude([[(x0, -2.4), (120, -2.4), (120, 3.4), (x0 - 0.15, 3.4), (x0 - 0.15, -1.6)]], "xz", y0 - 0.5, y0, H + "pier_low", side=H + "pier_side")
        for z in (-4.6, 6.8, 11.4, 16.0):
            p.wire([(x0 + 0.35, y0 - 0.008, z), (112, y0 - 0.008, z)], 0.6)
        for x in (92.2, 95.8, 99.5):
            p.wire([(x, y0 - 0.008, 3.4), (x, y0 - 0.008, 20)], 0.5); p.wire([(x - 0.8, y0 - 0.508, -2.4), (x - 0.8, y0 - 0.508, 3.4)], 0.5)
        for z in (5.2, 9.0, 13.6):
            p.box(90.0, 91.8, y0 - 0.05, y0, z, z + 1.3, H + "pier_b", skip="k"); p.bolts([(x, z + d) for x in (90.12, 91.68) for d in (0.12, 1.18)], y0 - 0.05, r=0.035, w=0.45)
        for i, x in enumerate((93.2, 93.7)):
            p.tube(bend([(x, y0 - 0.16, 20.0), (x, y0 - 0.16, 4.6 + 0.5 * i), (120, y0 - 0.16, 4.6 + 0.5 * i)], 0.35, 5), 0.11, H + "copper", 9)
        for x, z, h, w in ((90.6, 6.8, 1.3, 0.05), (92.0, 3.4, 2.2, 0.06), (94.8, 11.4, 1.8, 0.05), (96.2, 3.4, 1.5, 0.05)):
            p.drip(x, z, y0 - 0.51 if z < 4 else y0 - 0.01, h, H + "pier_stain", w)
    with S.part("lamp on the second pier", line=0.6, sun=0, cast=0) as p:
        p.box(90.2, 91.6, y0 - 0.62, y0 - 0.5, -1.4, -1.22, H + "lamp_near", skip="k")


def build(S):
    ground(S)
    crates(S)
    lamps(S)
    landing_light(S)
    shelter(S)
    water_bus(S)
    water_bus(S, 95.0, 5.4, "next water bus", 8)
    dark_boat(S)
    far_boats(S)
    second_pier(S)
    sign(S, "sign at the quay, turned", 88.2, 1.7, -5.15, -1, 2, post_to=Q)
    sign(S, "sign at the terrace, turned", 65.5, 1.62, 11.2, -1, 2, post_to=9.0)
    train_sign(S, "sign with a train", 85.0, 1.5, -3.5, 1, 1, -4.0)
    train_sign(S, "sign with a train, turned", 4.7, 2.1, 2.0, -1, 2, 0.0)
    sign(S, "sign at the end of the roof, turned", 32.2, 2.6, 18.2, -1, 2, post_to=17.0)
    sign(S, "sign on the balcony, turned", 22.6, 1.32, 17.2, -1, 2, post_to=16.0)
