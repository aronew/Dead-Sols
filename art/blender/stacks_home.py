"""The quay (0), two containers over each other with the floor between them cut out, in which somebody lives and mends motors (1), the lane between the
stacks (0), and the row of containers up to the gate (1, then 2): the workshop in which the carps are cut out of paper and cloth."""
import math
import random

from place_kit import bend, circle, rect, rounded
from stacks_parts import B, F, H, T, casting, container, lit_edge, lit_line, ribs, stencil, torn
from stacks_things import (BLUE, CARPS, RED, asleep, awning, bulbs, clip, cone, crate, goods, light_carp, painted, paper_lantern, pipe_line, shelf, steps, stool, streamer, strip_lamp, tins, turned, window)

LOW = -14.0
SEA = -0.62                                                                 # the water of the basin
WALL = 2.5


def build(S):
    ground(S)
    edge(S)
    water(S)
    quay(S)
    frame(S)
    home(S)
    lane(S)
    workshop(S)
    store(S)


def ground(S):
    with S.part("quay", floor=1) as p:
        p.ground([(36, 0), (43, 0), (46, 1)], F, 2.9, deep=0.66, top=H + "quay", ramp=T + "plate_b", side=H + "quay_wall", lip=H + "lip", bevel=0.05, ends="a", rim=H + "quay_wall")
        p.ground([(46, 1), (62, 1)], F, 2.95, deep=1.0, top=T + "timber", side=H + "quay_wall", lip=H + "lip", bevel=0.05, ends="b", rim=T + "plate_b")
        p.ground([(62, 0), (74, 0)], F, 2.9, deep=0.66, top=H + "quay", side=H + "quay_wall", lip=H + "lip", bevel=0.05)
        p.ground([(74, 1), (83, 1), (86, 2), (105, 2)], F, 2.95, deep=1.0, top=T + "timber", ramp=T + "timber", side=H + "quay_wall", lip=H + "lip", bevel=0.05, ends="a", rim=T + "plate_b")
    with S.part("boards of the floors", floor=1, cast=0) as p:
        for a, b, z in ((46, 62, 1.006), (74, 83, 1.006), (86, 96, 2.006)):
            for i in range(1, round((b - a) / 0.8)):
                x = a + 0.8 * i; p.wire([(x, F + 0.07, z), (x, WALL - 0.02, z)], 0.3)
    with S.part("wall of the quay") as p:
        p.box(36, 108, F + 0.9, 2.9, LOW, -0.66, H + "quay_wall", skip="b")
        p.box(46, 62, F, 2.9, -0.66, 0.0, H + "quay_wall", skip="lrtbk")     # the sills under the two homes; their sides may not reach below the lane
        p.box(74, 86, F, 2.9, -0.66, 0.0, H + "quay_wall", skip="lrtbk"); p.box(83, 108, F + 0.01, 2.9, -0.66, 1.0, H + "quay_wall", skip="lrtbk")
    for a, b in ((46, 62), (74, 96)):
        S.dry(a, b, 8.0, F, 2.6)


def edge(S):
    """The wall under the way, down to the water: what a harbour hangs on it, and the line the tide has left."""
    r, y = random.Random(88), F
    with S.part("stones of the quay", line=0.5, cast=0, sun=0) as p:          # big blocks, a few of them paler
        for a, b, rows_, d in ((36.1, 46, ((-0.44, -0.04),), F), (62.1, 74, ((-0.44, -0.04),), F), (46.1, 61.9, ((-0.44, -0.04), (0.06, 0.66)), F), (74.1, 82.9, ((-0.44, -0.04), (0.06, 0.66)), F), (86.2, 105, ((-0.44, 0.04), (0.14, 0.92), (1.02, 1.66)), F)):
            for z0, z1 in rows_:
                x = a + r.uniform(0.0, 0.8)
                while x < b - 0.6:
                    w = min(b - x, r.uniform(1.2, 2.6))
                    if r.random() < 0.42:
                        p.mark(rect(x, x + w - 0.07, z0, z1), d, H + r.choice(("pier", "pier", "pier_b")))
                    x += w
    with S.part("line of the tide on the quay", line=0, cast=0, sun=0) as p:
        x = 36.0
        while x < 108:                                                      # wet stone, and weed that hangs from it
            w = r.uniform(0.5, 1.6); h = r.uniform(0.14, 0.27)
            p.mark([(x, SEA - 0.1), (x + w, SEA - 0.1), (x + w, SEA + h * 0.9), (x + w * 0.6, SEA + h), (x + w * 0.2, SEA + h * 0.8), (x, SEA + h * 0.92)], y - 0.004, T + "tide")
            if r.random() < 0.6:
                for row, lift in (("weed", 0.0), ("weed_b", 0.06)):           # one hanging tuft: its upper edge lies in a joint, its strands end in points
                    u, v = x + w * r.uniform(0.0, 0.3), x + w * r.uniform(0.6, 1.0); n = max(3, round((v - u) / 0.07)); t = SEA + h * 0.85 - lift; L = [(v, t), ((u + v) / 2, t + 0.025), (u, t)]
                    for i in range(n):
                        c = u + (v - u) * i / n; d = (v - u) / n; q = math.sin(math.pi * (i + 0.5) / n) ** 0.5; L += [(c + d * 0.35, t - (0.10 + 0.16 * r.random()) * q), (c + d, t - 0.05 * q)]
                    p.mark(L[:-1], y - 0.010 - lift * 0.1, T + row)
            x += w
        for x in (48.1, 54.6, 61.2, 75.1, 82.2, 87.0, 95.0):
            p.drip(x, 0.9 if x < 84 else 1.9, y - 0.01, r.uniform(0.6, 1.2), T + "tide", 0.05)
    with S.part("tyres on the quay", line=0.8, cast=0, sun=0) as p:          # two truck tyres on chains: here the boats rub along
        for x, z, top in ((51.6, 0.02, 0.92), (88.0, 0.78, 1.92)):
            ring = lambda k, n=22: [(x + k * math.cos(math.tau * i / n), z + k * math.sin(math.tau * i / n)) for i in range(n)]
            p.extrude([ring(0.52), ring(0.24)], "xz", y - 0.30, y - 0.02, T + "dark", side=T + "black"); p.extrude([ring(0.43), ring(0.30)], "xz", y - 0.315, y - 0.30, T + "rail", side=T + "rail")
            for i in range(16):
                a = math.tau * i / 16; p.wire([(x + 0.45 * math.cos(a), y - 0.32, z + 0.45 * math.sin(a)), (x + 0.515 * math.cos(a), y - 0.305, z + 0.515 * math.sin(a))], 0.5)
            for s in (-1, 1):
                n = round((top - z - 0.36) / 0.11)
                for i in range(n):                                          # links, one from the front, one from the side
                    t = (i + 0.5) / n; c, d = x + s * (0.20 + 0.10 * t), z + 0.38 + (top - z - 0.38) * t
                    p.box(c - (0.035 if i % 2 else 0.018), c + (0.035 if i % 2 else 0.018), y - 0.20, y - 0.14, d - 0.065, d + 0.065, T + "tin", skip="k")
                p.box(x + s * 0.30 - 0.09, x + s * 0.30 + 0.09, y - 0.22, y, top - 0.08, top, T + "plate_b")
    with S.part("rings and ropes on the quay", line=0.7, cast=0, sun=0) as p:
        for x, z in ((56.3, 0.34), (60.2, 0.34), (65.9, -0.22), (40.6, -0.22)):
            p.box(x - 0.11, x + 0.11, y - 0.06, y, z + 0.06, z + 0.22, T + "plate_b", skip="k"); p.tube([(x + 0.13 * math.cos(math.tau * i / 12), y - 0.09, z + 0.13 * math.sin(math.tau * i / 12)) for i in range(13)], 0.028, T + "tin", 6, caps=False)
        p.tube([(56.3 + 3.9 * i / 12, y - 0.12, 0.22 - 0.62 * 4 * (i / 12) * (1 - i / 12) * (1.15 - 0.3 * i / 12)) for i in range(13)], 0.045, T + "bamboo", 6, caps=False)          # a rope left hanging between two of them
        p.tube([(65.9, y - 0.12, -0.34), (65.6, y - 0.16, -0.50), (65.1, y - 0.20, SEA - 0.02)], 0.045, T + "bamboo", 6, caps=False); p.tube([(40.6, y - 0.12, -0.34), (40.9, y - 0.16, -0.50), (41.5, y - 0.20, SEA - 0.02)], 0.045, T + "bamboo", 6, caps=False)
    with S.part("drain in the quay", line=0.8, cast=0, sun=0) as p:
        c = lambda k, n=16: [(78.9 + k * math.cos(math.tau * i / n), 0.24 + k * math.sin(math.tau * i / n)) for i in range(n)]
        p.extrude([c(0.34), c(0.25)], "xz", y - 0.12, y, T + "plate_b", side=T + "plate"); p.mark(c(0.25), y - 0.01, T + "black")
        pipe_line(p, [(84.0, y - 0.08, 0.72), (86.2, y - 0.08, 1.42), (107, y - 0.08, 1.42)], 0.06, T + "plate_b")
        for x in (87.1, 89.9, 92.9, 95.2):
            p.box(x - 0.05, x + 0.05, y - 0.16, y, 1.32, 1.52, T + "plate")
    with S.part("thin run of water from the drain", line=0, cast=0, sun=0) as p:
        for a, b, row in ((-0.13, 0.12, "sea_b"), (-0.07, 0.00, "sea_p"), (0.05, 0.08, "sea_p")):
            p.mark([(78.9 + a, 0.02), (78.9 + b, 0.02), (78.9 + b * 1.2, -0.25), (78.9 + b * 0.9, SEA), (78.9 + a * 1.1, SEA), (78.9 + a * 0.9, -0.2)], y - 0.125 - 0.004 * (row == "sea_p"), T + row)
    with S.part("lamps on the quay wall", line=0.5, cast=0, sun=0) as p:      # few of them, and one is out
        for x, z, lit in ((48.9, 0.36, 1), (59.0, 0.62, 0), (81.6, 0.36, 1), (92.0, 1.02, 1)):
            p.box(x - 0.30, x + 0.30, y - 0.12, y, z + 0.06, z + 0.13, T + "plate_b"); p.mark(rect(x - 0.24, x + 0.24, z - 0.07, z + 0.06), y - 0.06, T + ("c_lamp" if lit else "dark"))
            for u in (-0.27, -0.09, 0.09, 0.27):
                p.box(x + u - 0.014, x + u + 0.014, y - 0.10, y - 0.07, z - 0.10, z + 0.06, T + "dark", skip="kb")
            if lit:
                for k, row in ((1.0, "glow_b"), (0.62, "glow")):
                    p.mark([(x - 0.24 * k, z - 0.07), (x + 0.24 * k, z - 0.07), (x + 0.62 * k, SEA), (x - 0.62 * k, SEA)], y - 0.014 - 0.004 * (k < 1), T + row)
    with S.part("numbers on the quay", reads=1, cast=0, sun=0, line=0) as p:
        stencil(p, "12", 46.9, 0.16, 0.46, y - 0.005, T + "white_low"); stencil(p, "13", 84.4, 0.14, 0.46, y - 0.005, T + "white_low")


def water(S):
    """The basin before the quay. It is painted upright in the plane where the picture is cut, from the line of the water downwards, as one sees water on a flat picture:
    so it ends cleanly at the hull of the ship. What shines over it stands in it as torn columns, and those sway a little."""
    y, r = F - 0.10, random.Random(7)
    with S.part("water before the quay", line=0, cast=0, sun=0) as p:
        p.mark(rect(29.7, 108, LOW, SEA), y, T + "sea"); p.box(29.7, 29.74, y, F + 0.12, LOW, SEA - 0.001, T + "sea", skip="tbk")
        x = 29.7
        while x < 108:                                                      # close to the wall it shows the dark wall
            w = r.uniform(0.6, 2.2); h = r.uniform(0.10, 0.30)
            p.mark([(x, SEA), (x + w, SEA), (x + w * 0.96, SEA - h * 0.6), (x + w * 0.7, SEA - h), (x + w * 0.2, SEA - h * 0.9), (x + 0.02, SEA - h * 0.5)], y - 0.004, T + "sea_d"); x += w
        for i in range(210):                                                # ripples: short and close together far off, longer towards the eye
            t = r.random() ** 1.5; c = r.uniform(30.2, 107); z = SEA - 0.12 - (3.9 if c < 45 else 2.4) * t; w = r.uniform(0.25, 0.7) * (1 + 1.6 * t); h = 0.018 + 0.05 * t
            p.mark([(c - w, z), (c - w * 0.5, z - h), (c + w * 0.6, z - h * 0.9), (c + w, z + h * 0.2), (c + w * 0.4, z + h), (c - w * 0.6, z + h * 0.8)], y - 0.008, T + ("sea_d" if i % 3 == 0 else "sea_b"))
        lit_line(p, r, 29.8, 107, y - 0.012, SEA - 0.03, 0.026, T + "sea_p", 0.55, (0.3, 1.5))
        for k in (0.34, 0.62):                                              # rings where the drain runs in
            p.mark([(78.9 - k, SEA - 0.05 * k * 2), (78.9 + k, SEA - 0.05 * k * 2), (78.9 + k * 0.7, SEA - 0.05 * k * 2 - 0.03), (78.9 - k * 0.7, SEA - 0.05 * k * 2 - 0.03)], y - 0.016, T + "sea_p")
    lights = ((31.6, 0.30, "sea_w"), (33.4, 0.22, "sea_c"), (37.8, 0.40, "sea_c"), (39.8, 0.5, "sea_w"), (42.3, 0.85, "sea_w"), (42.3, 0.34, "sea_h"), (45.0, 0.3, "sea_c"),
              (48.9, 0.62, "sea_w"), (48.9, 0.30, "sea_h"), (50.6, 0.5, "sea_c"), (53.2, 1.0, "sea_w"), (51.9, 0.28, "sea_h"), (54.6, 0.4, "sea_h"), (57.3, 0.75, "sea_r"), (58.75, 0.24, "sea_h"), (60.2, 0.6, "sea_c"),
              (64.0, 0.34, "sea_w"), (66.3, 0.55, "sea_r"), (67.7, 1.05, "sea_r"), (67.6, 0.40, "sea_rh"), (69.2, 0.5, "sea_r"), (72.7, 0.7, "sea_w"), (72.7, 0.28, "sea_h"),
              (76.6, 0.8, "sea_w"), (76.4, 0.3, "sea_h"), (78.4, 0.3, "sea_r"), (80.6, 0.7, "sea_w"), (81.6, 0.36, "sea_h"), (84.6, 0.5, "sea_c"), (89.1, 0.5, "sea_w"), (92.0, 0.5, "sea_h"), (94.6, 0.4, "sea_c"))
    for k in range(3):
        with S.part(f"lights in the water before the quay {k}", swing=(SEA, 0.05, (5.3, 6.1, 7.2)[k], 1.9 * k), line=0) as p:
            for i, (x, w, row) in enumerate(lights):
                if i % 3 != k:
                    continue
                z, h, core = SEA - r.uniform(0.03, 0.09), 0.024, "h" in row
                if core:
                    w *= 0.8
                while z > (-4.5 if x < 45 else -3.0):                       # only beside the ship does one see deeper. Stroke under stroke, each of another width, as on the wet floors: that tears the sides of the column
                    if r.random() > (0.24 if core else 0.13):
                        wide = w * (1 + 0.10 * (SEA - z))
                        a, b = (wide * r.choice((0.35, 0.5, 0.7, 0.85, 1.0, 1.0, 1.45)) for _ in range(2)); c = x + r.uniform(-0.16, 0.16) * w
                        p.mark([(c - a, z - h * 0.45), (c - a * 0.75, z - h), (c + b * 0.8, z - h), (c + b, z - h * 0.62), (c + b * 0.72, z), (c - a * 0.8, z)], y - 0.020 - 0.004 * core, T + row)
                    z -= h * r.choice((1.0, 1.0, 1.0, 1.25, 1.7)); h = min(0.095, h * 1.07)


# ================================================================== the open quay beside the ship
def quay(S):
    with S.part("bollards", line=0.9) as p:
        for x in (37.2, 41.3):
            p.lathe(x, 1.9, [(0.30, 0), (0.24, 0.12), (0.19, 0.34), (0.30, 0.52), (0.30, 0.62), (0.12, 0.68)], T + "dark", 14)
        p.tube([(37.2, 1.9, 0.36), (35.6, 2.2, 0.55), (33.6, 2.35, 1.1), (30.4, 2.4, 2.3)], 0.055, T + "bamboo", 6, caps=False)
        for z in (0.26, 0.34, 0.42):
            p.lathe(37.2, 1.9, [(0.245, z - 0.04), (0.245, z + 0.04)], T + "bamboo", 12, caps=False)
    with S.part("lamp on the quay", line=0.8) as p:
        p.box(43.05, 43.19, 2.45, 2.59, 0.0, 5.2, T + "rail", skip="tb"); p.box(42.0, 43.19, 2.46, 2.58, 5.1, 5.22, T + "rail"); p.box(42.85, 43.39, 2.3, 2.74, 0, 0.14, T + "plate"); p.box(41.9, 42.75, 2.35, 2.7, 4.96, 5.12, T + "plate_b")
    with S.part("light of the lamp on the quay", line=0, sun=0, cast=0) as p:
        p.box(42.0, 42.65, 2.4, 2.66, 4.88, 4.97, T + "c_lamp", skip="t"); cone(p, 42.32, 0.02, 4.88, 2.3, 0.36, 2.62)
    with S.part("light on the wet quay", floor=1, line=0, sun=0, cast=0) as p:
        r = random.Random(71)
        for x, w, row in ((37.7, 0.36, "on_blue"), (39.6, 0.5, "on_warm"), (42.3, 0.9, "on_warm"), (42.3, 0.45, "on_hot"), (40.9, 0.3, "on_blue"), (63.0, 0.42, "on_warm"), (64.4, 0.4, "on_blue"), (67.2, 0.9, "on_red"), (68.3, 0.6, "on_red"), (66.3, 0.4, "on_red"), (72.9, 0.6, "on_warm"), (72.9, 0.3, "on_hot")):
            torn(p, r, x, w, 0.012, T + row, n=15, gaps=0.12)
    with S.part("under the street, lamps", line=0.5, sun=0, cast=0) as p:     # two lamps under the containers that hang over the quay
        strip_lamp(p, 39.0, 41.0, 1.0, 7.86); strip_lamp(p, 29.0, 31.0, 1.0, 7.86)
    with S.part("light on the bottom of the street", line=0, sun=0, cast=0) as p:
        for x in (30.0, 40.0):
            p.poly([(x - 2.2, F + 0.2, 7.96), (x + 2.2, F + 0.2, 7.96), (x + 2.2, B - 0.2, 7.96), (x - 2.2, B - 0.2, 7.96)][::-1], T + "glow")
    with S.part("pallets on the quay", line=0.8) as p:
        for i in range(5):
            z = 0.17 * i; k = 0.06 * (i % 2)
            p.box(38.4 + k, 40.2 + k, 2.05, 2.85, z + 0.09, z + 0.15, T + "timber")
            for x in (38.45, 39.2, 39.95):
                p.box(x + k, x + 0.2 + k, 2.05, 2.85, z, z + 0.09, T + "rust", skip="tb")
        p.box(38.6, 39.5, 2.15, 2.8, 0.85, 1.30, T + "koi_blue"); p.wire([(39.05, 2.14, 0.85), (39.05, 2.14, 1.30)], 0.5)
    with S.part("paint on the leg of the crane", cast=0) as p:
        p.stripes(36.35, 37.55, 2.2, 2.55, 3.3, T + "crane_paint", 3, 0.8); p.stripes(62.65, 63.85, 2.2, 2.55, 3.3, T + "crane_paint", 3, 0.8)
    with S.part("number on the leg of the crane", cast=0, reads=1, line=0) as p:
        stencil(p, "07", 36.55, 3.1, 0.95, 3.29, T + "crane_pale"); stencil(p, "07", 62.85, 3.1, 0.95, 3.29, T + "crane_pale")


# ================================================================== the shells of the two lived-in rows
def frame(S):
    for name, a, b in (("home", 46, 62), ("row up to the gate", 74, 108)):
        with S.part(name + ", ends") as p:
            for x in ((a, b - 0.4) if b < 100 else (a,)):
                out = -1 if x == a else 1; e = x if x == a else x + 0.4
                p.box(x, x + 0.4, F + 0.05, 2.7, 5.0, 8.0, T + ("blue" if a == 46 else "petrol")); p.box(x, x + 0.4, 1.9, 2.7, 1, 5.0, T + "plate_b")
                p.box(x - 0.03, x + 0.43, F + 0.02, 2.7, 4.9, 5.06, T + "crane_paint")
        with S.part(name + ", front of the floor above") as p:              # the edge of the two containers over the way, seen from below
            p.box(a + 0.4, min(b, 108) - 0.4, F + 0.05, F + 0.25, 7.55, 8.0, T + ("blue" if a == 46 else "petrol"), skip="t")
            p.box(a + 0.4, min(b, 108) - 0.4, F + 0.25, WALL, 7.86, 7.9, T + "c_wall_e", skip="tlrfk")
            for x in range(a + 2, min(b, 104), 2):
                p.box(x - 0.06, x + 0.06, F + 0.25, WALL, 7.66, 7.86, T + "c_wall_d", skip="tk")


def home(S):
    r = random.Random(14)
    with S.part("home, light on the wall", tuck=1, line=0, sun=0, cast=0) as p:
        steps(p, 46.4, 50.2, 1, 7.9, WALL, ((48.2, 5.9),), ("q_d", "q_c", "q_b"), 0.95)
        steps(p, 50.2, 56.2, 1, 5.0, WALL, ((51.9, 4.7), (54.4, 4.7)), ("p_d", "p_c", "p_b", "p_a"), 1.2); steps(p, 50.2, 56.2, 5.0, 7.9, WALL, ((54.9, 6.9),), ("c_wall_e", "c_wall_d", "c_wall"), 1.0)
        steps(p, 56.2, 61.6, 1, 7.9, WALL, ((58.7, 7.9),), ("c_wall_e", "c_wall_d", "c_wall"), 1.1)
    with S.part("home, wall", tuck=1, line=0.5, sun=0, cast=0) as p:
        for x in (50.2, 56.2):
            p.mark(rect(x - 0.07, x + 0.07, 1, 7.9), WALL - 0.02, T + "c_bar")
        for a, b, z, row in ((46.4, 50.13, 2.35, "q_a"), (56.27, 61.6, 2.0, "c_wall_b")):
            p.mark(rect(a, b, z, z + 0.05), WALL - 0.022, T + row)
        for i in range(1, 15):                                              # tiles over the stove
            p.wire([(50.27 + 0.4 * i, WALL - 0.03, 2.1), (50.27 + 0.4 * i, WALL - 0.03, 3.55)], 0.25)
        for z in (2.45, 2.82, 3.19, 3.55):
            p.wire([(50.27, WALL - 0.03, z), (56.13, WALL - 0.03, z)], 0.25)
    workbench(S, r); kitchen(S, r); bed(S, r); table(S, r)
    with S.part("lanterns at the door of the home", line=0.8, sun=0, cast=0) as p:
        paper_lantern(p, 45.5, 1.9, 5.2, 0.30, 0.78, ("lan_hot", "b_cream", "b_amber"), cord=0.25); p.box(45.46, 46.1, 1.86, 1.94, 5.18, 5.26, T + "rail")


def workbench(S, r):
    with S.part("bench of the workshop", line=0.8, sun=0) as p:
        p.box(46.9, 49.7, 1.55, WALL, 1.92, 2.04, T + "c_wood_b", bottom=T + "c_wood_d")
        for x in (47.0, 49.45):
            p.box(x, x + 0.16, 1.65, 1.8, 1.0, 1.92, T + "c_wood_d", skip="tb")
        p.box(48.0, 49.3, 1.75, WALL, 1.05, 1.80, T + "c_metal"); p.mark(rect(48.08, 49.22, 1.44, 1.74), 1.75, T + "c_metal_b"); p.mark(rect(48.08, 49.22, 1.10, 1.40), 1.75, T + "c_metal_b"); p.mark(rect(48.45, 48.85, 1.62, 1.67), 1.74, T + "c_metal_d_q"); p.mark(rect(48.45, 48.85, 1.28, 1.33), 1.74, T + "c_metal_d_q")
    with S.part("motor of a boat on its stand", line=0.9, sun=0) as p:       # the thing he is at work on
        x, y = 47.75, 1.95
        p.extrude([rounded(x - 0.45, x + 0.42, 2.72, 3.42, 0.20, 4)], "xz", y - 0.3, y + 0.3, T + "koi_red", side=T + "koi_red"); p.mark(rect(x - 0.45, x + 0.42, 2.72, 2.84), y - 0.3, T + "c_metal_d_q"); p.mark(rect(x - 0.34, x + 0.30, 3.02, 3.10), y - 0.3, T + "b_cream")
        p.box(x - 0.16, x + 0.16, y - 0.16, y + 0.16, 2.04, 2.72, T + "c_metal_b", skip="tb"); p.box(x - 0.55, x - 0.16, y - 0.08, y + 0.08, 2.46, 2.60, T + "c_metal_d"); p.tube([(x + 0.40, y, 2.95), (x + 0.95, y, 3.02)], 0.045, T + "c_metal_d", 6)
    with S.part("tools on the wall", line=0.5, sun=0, cast=0) as p:
        y = WALL - 0.03
        p.mark(rect(46.85, 49.85, 3.62, 5.05), y, T + "q_d")
        for x, z, L, row in ((47.05, 4.9, [(-0.05, 0), (0.05, 0), (0.05, -0.62), (0.13, -0.72), (0.13, -0.9), (-0.13, -0.9), (-0.13, -0.72), (-0.05, -0.62)], "x_b"), (47.5, 4.9, [(-0.06, 0), (0.06, 0), (0.05, -0.45), (0.03, -0.95), (-0.03, -0.95), (-0.05, -0.45)], "b_red"),
                             (47.85, 4.9, [(-0.04, 0), (0.04, 0), (0.04, -0.7), (0.20, -0.7), (0.20, -0.86), (-0.20, -0.86), (-0.20, -0.7), (-0.04, -0.7)], "x_b"), (48.3, 4.9, [(-0.10, 0), (0.0, -0.08), (0.10, 0), (0.06, -0.3), (0.09, -0.8), (0.02, -0.8), (0, -0.36), (-0.02, -0.8), (-0.09, -0.8), (-0.06, -0.3)], "b_amber")):
            p.mark([(x + u, z + v) for u, v in L], y - 0.012, T + row)
        q = [(48.62, 4.25), (49.68, 4.72), (49.62, 4.42), (48.72, 4.08)]; p.mark(q, y - 0.012, T + "x_a"); p.mark([(49.52, 4.80), (49.78, 4.80), (49.78, 4.36), (49.56, 4.36)], y - 0.018, T + "c_wood_q")
        shelf(p, 46.7, 49.95, 5.75, WALL, 0.34, T + "c_wood"); goods(p, 46.8, 48.2, 5.75, WALL - 0.2, r, "jtj", 0.40); p.mark(rect(48.5, 49.7, 5.75, 6.30), WALL - 0.3, T + "b_amber"); p.mark(rect(48.5, 49.7, 6.05, 6.12), WALL - 0.305, T + "c_wood_d_q")
        p.lathe(49.2, 1.95, [(0.13, 2.04), (0.13, 2.36)], T + "b_blue", 10)
        p.lathe(48.2, 1.55, [(0.34, 5.42), (0.10, 5.66), (0.04, 5.70)], T + "c_metal_d", 12); p.box(48.05, 48.35, 1.45, 1.65, 5.33, 5.43, T + "c_lamp"); p.wire([(48.2, 1.55, 5.7), (48.2, 1.55, 7.66)], 0.7)


def kitchen(S, r):
    with S.part("stove and kitchen", line=0.8, sun=0) as p:
        p.box(50.9, 52.3, 1.5, WALL, 1.16, 2.04, T + "c_metal_d", top=T + "c_metal_b"); p.box(50.86, 52.34, 1.44, WALL, 2.04, 2.11, T + "c_metal_b")
        for x in (51.0, 52.1):
            p.box(x, x + 0.1, 1.55, 1.65, 1.0, 1.16, T + "c_metal_d", skip="tb")
        p.mark(rounded(51.1, 51.95, 1.30, 1.86, 0.06, 3), 1.5, T + "c_ink"); p.mark(rounded(51.16, 51.89, 1.36, 1.80, 0.05, 3), 1.49, T + "lan_d"); p.mark([(51.20, 1.37), (51.86, 1.37), (51.74, 1.58), (51.64, 1.50), (51.52, 1.72), (51.40, 1.52), (51.30, 1.62)], 1.482, T + "b_amber"); p.mark([(51.34, 1.37), (51.72, 1.37), (51.62, 1.50), (51.52, 1.58), (51.44, 1.48)], 1.476, T + "c_hot")
        p.box(52.6, 55.7, 1.6, WALL, 1.1, 2.02, T + "c_wood"); p.box(52.55, 55.75, 1.54, WALL, 2.02, 2.11, T + "x_b", bottom=T + "c_wood_d")
        for a, b in ((52.68, 53.62), (53.70, 54.64), (54.72, 55.62)):
            p.mark(rect(a, b, 1.18, 1.94), 1.6, T + "c_wood_b_q"); p.mark(rect(a + 0.07, b - 0.07, 1.25, 1.87), 1.594, T + "c_wood_q"); p.mark(rect(b - 0.17, b - 0.12, 1.5, 1.68), 1.588, T + "c_metal_d_q")
    with S.part("pipe of the stove", line=0.8, sun=0) as p:
        p.tube([(51.25, 2.2, 2.11), (51.25, 2.2, 7.9)], 0.11, T + "c_metal", 9, caps=False)
        for z in (2.9, 4.1, 5.6, 6.8):
            p.lathe(51.25, 2.2, [(0.135, z), (0.135, z + 0.09)], T + "c_metal_b", 9, caps=False)
    with S.part("in the kitchen", line=0.65, sun=0, cast=0) as p:
        x = 51.85
        p.lathe(x, 1.95, [(0.20, 2.12), (0.25, 2.21), (0.22, 2.38), (0.10, 2.48), (0.04, 2.50), (0.05, 2.56)], T + "b_amber", 14, sides=[T + "c_metal_b", T + "b_amber", T + "b_amber", T + "c_metal_t", T + "c_metal_d"])
        p.tube(bend([(x - 0.20, 1.95, 2.23), (x - 0.35, 1.95, 2.31), (x - 0.37, 1.95, 2.43)], 0.05, 3), 0.028, T + "c_metal_b", 6); p.tube(bend([(x - 0.17, 1.95, 2.40), (x - 0.18, 1.95, 2.68), (x + 0.16, 1.95, 2.68), (x + 0.15, 1.95, 2.44)], 0.08, 3), 0.018, T + "c_metal_d", 6)
        p.box(53.9, 55.0, 1.7, 2.3, 2.07, 2.12, T + "c_metal_d"); p.tube(bend([(54.45, 2.35, 2.1), (54.45, 2.35, 2.62), (54.45, 2.0, 2.62), (54.45, 2.0, 2.50)], 0.1, 3), 0.03, T + "x_a", 6)
        p.lathe(53.1, 2.0, [(0.16, 2.11), (0.18, 2.34)], T + "q_b", 12)
        for i in range(4):
            p.wire([(53.02 + 0.05 * i, 2.0, 2.34), (52.95 + 0.10 * i, 2.0, 2.62 + 0.04 * (i % 2))], 0.7)
        p.box(55.2, 55.6, 1.8, 2.2, 2.11, 2.34, T + "b_cream")
        shelf(p, 52.4, 55.9, 3.72, WALL, 0.34); goods(p, 52.45, 55.85, 3.72, WALL - 0.2, r, "jbjtbj", 0.44)
        for x, k in ((52.75, 0.17), (53.25, 0.21), (53.80, 0.15)):            # pans on hooks
            p.wire([(x, 2.2, 3.66), (x, 2.2, 3.52)], 0.6); p.mark(rect(x - 0.02, x + 0.02, 3.24, 3.54), 2.2, T + "c_metal_d_q"); p.mark(circle(x, 3.24 - k, k, 14), 2.2, T + "c_metal_b"); p.mark(circle(x - 0.02, 3.24 - k + 0.02, k * 0.66, 12), 2.19, T + "c_metal_t_q")
        p.mark([(54.6, 3.62), (55.1, 3.62), (55.12, 2.86), (54.58, 2.90)], 2.3, T + "b_cream"); p.mark(rect(54.6, 55.1, 3.02, 3.10), 2.29, T + "b_red")
        strip_lamp(p, 51.4, 52.6, 1.2, 4.72); strip_lamp(p, 53.8, 55.0, 1.2, 4.72)


def bed(S, r):
    with S.part("bed under the roof", floor=2) as p:
        p.ground([(50, 5), (56, 5)], F + 0.9, 2.5, deep=0.2, top=T + "h_wood", side=T + "h_wood", lip=H + "lip", bevel=0.05, ends="ab")
    with S.part("what carries the bed", floor=2, line=0.8) as p:
        p.box(50.1, 55.9, 2.2, 2.4, 4.6, 4.8, T + "c_wood_d")
        for x in (50.3, 55.6):
            p.extrude([[(2.5, 4.8), (1.1, 4.8), (1.1, 4.68), (2.5, 3.9)]], "yz", x, x + 0.12, T + "c_wood_d")
    with S.part("bedding", floor=2, line=0.8, sun=0) as p:
        p.box(52.2, 55.8, 1.05, 2.4, 5.0, 5.24, T + "b_cream", front=T + "shirt_d"); p.extrude([[(52.9, 5.24), (55.75, 5.24), (55.75, 5.40), (55.2, 5.52), (54.2, 5.44), (53.3, 5.56), (52.85, 5.42)]], "xz", 0.98, 2.4, T + "q_b", side=T + "q_a")
        p.mark([(52.92, 5.02), (55.75, 5.02), (55.75, 5.24), (52.9, 5.24)], 0.99, T + "q_c")
        for i in range(5):
            p.mark([(53.1 + 0.55 * i, 5.06), (53.35 + 0.55 * i, 5.06), (53.35 + 0.55 * i, 5.22), (53.1 + 0.55 * i, 5.22)], 0.985, T + "q_a")
        p.extrude([rounded(52.25, 52.85, 5.24, 5.54, 0.12, 3)], "xz", 1.3, 2.2, T + "shirt", side=T + "shirt")
    with S.part("cat on the bed", line=0.7, sun=0, cast=0) as p:
        asleep(p, 54.55, 5.47, 0.85, 1.3, T + "crane_ink", T + "c_shape_b")
    with S.part("over the bed", line=0.5, sun=0, cast=0) as p:
        window(p, 52.5, 6.15, 1.5, 1.0, WALL - 0.02, r, 1, 0.0, None, "water_b", False, False)       # the night outside, a few lights in it
        for x, z, row in ((52.65, 6.35, "c_warm"), (52.80, 6.55, "c_warm"), (53.45, 6.30, "c_screen"), (53.6, 6.62, "c_warm"), (53.75, 6.40, "c_red")):
            p.mark(rect(x, x + 0.08, z, z + 0.05), WALL - 0.045, T + row)
        for x, z, w, h, row in ((54.35, 6.25, 0.5, 0.7, "c_paper_b"), (55.0, 6.45, 0.55, 0.42, "b_cream"), (55.05, 5.95, 0.40, 0.40, "q_a")):
            p.mark(rect(x, x + w, z, z + h), WALL - 0.03, T + row)
        p.mark([(54.42, 6.32), (54.60, 6.60), (54.70, 6.45), (54.78, 6.32)], WALL - 0.036, T + "c_wall_b"); p.mark([(55.05, 6.50), (55.25, 6.70), (55.35, 6.58), (55.5, 6.50)], WALL - 0.036, T + "q_b")
        p.lathe(55.5, 1.9, [(0.16, 7.15), (0.05, 7.3)], T + "b_red", 10); p.box(55.42, 55.58, 1.85, 1.95, 7.08, 7.16, T + "c_lamp"); p.wire([(55.5, 1.9, 7.3), (55.5, 1.9, 7.66)], 0.6)


def table(S, r):
    """The lamp on the table, two small carps of paper over it, and what it makes of them on the wall."""
    lx = 58.75
    cord = lambda x: 7.15 - 0.62 * 4 * (x - 56.6) * (60.9 - x) / 4.3 ** 2     # it sags a little between its two nails
    with S.part("table in the home", line=0.8, sun=0) as p:
        p.box(57.5, 60.0, 1.35, 2.25, 1.86, 1.96, T + "c_wood_b", bottom=T + "c_wood_d")
        for x in (57.62, 59.74):
            p.box(x, x + 0.14, 1.45, 1.6, 1.0, 1.86, T + "c_wood_d", skip="tb")
        stool(p, 57.0, 1.75, 1.0, 0.66); stool(p, 60.5, 1.75, 1.0, 0.66)
    with S.part("on the table in the home", line=0.65, sun=0, cast=0) as p:
        p.box(lx - 0.26, lx + 0.26, 1.60, 2.0, 1.96, 2.26, T + "c_metal_d", top=T + "c_lamp"); p.box(lx - 0.31, lx + 0.31, 1.55, 2.05, 2.20, 2.30, T + "c_metal_b", top=T + "c_lamp"); p.mark(rect(lx - 0.29, lx + 0.29, 2.25, 2.32), 1.54, T + "c_lamp")
        p.lathe(57.95, 1.7, [(0.05, 1.96), (0.11, 2.06), (0.12, 2.08)], T + "b_blue", 10); p.lathe(59.55, 1.7, [(0.07, 1.96), (0.08, 2.14)], T + "b_cream", 10)
        p.mark([(59.1, 1.965), (59.35, 1.965), (59.33, 2.02), (59.12, 2.02)], 1.5, T + "b_red")
        p.wire([(56.6 + 4.3 * i / 16, 1.8, cord(56.6 + 4.3 * i / 16)) for i in range(17)], 0.7)          # the string both paper ones hang on, from wall to wall under the ceiling
    with S.part("leaves of light over the table", line=0, sun=0, cast=0) as p:
        for s in (-1, 1):
            for k, row in ((1.0, "glow_b"), (0.6, "glow")):
                p.mark([(lx - 0.24, 2.32), (lx + 0.24, 2.32), (lx + s * 1.38 + 1.05 * k, 5.9 + k), (lx + s * 1.38 - 1.05 * k, 5.9 + k)], WALL - 0.06 - 0.01 * k, T + row)
    for key, x, z, high, deg, rows, paper, px, pz, t, k in (("a", 57.42, 5.05, 3.0, -4, ("wall_red_d", "wall_red", "wall_red_b", "wall_red_k"), RED, lx - 0.50, 3.62, 0.0, "red"),
                                                        ("b", 60.16, 4.95, 3.1, -16, ("wall_blue_d", "wall_blue", "wall_blue_b", "wall_blue_k"), BLUE, lx + 0.52, 3.50, 1.4, "blue")):
        light_carp(S, f"carp of light on the wall, {k}", key, x, WALL - 0.09, z, high, (7.6, 0.02, 5.2, t), rows, deg)
        with S.part(f"small carp of paper in the home, {k}", swing=(cord(px), 0.03, 5.2, t), line=0) as p:
            painted(p, key, turned(px, pz, 1.05, deg), 1.80, paper)
        with S.part(f"thread of the small carp, {k}", swing=(cord(px), 0.03, 5.2, t), line=0.6) as p:
            p.wire([(px, 1.81, pz + 0.42), (px, 1.81, cord(px))], 0.5)


# ================================================================== the lane between the stacks
def lane(S):
    with S.part("forklift", floor=2, line=0.9) as p:                         # its roof is at 2, one can stand on it
        for a, b, y in ((69.0, 72.0, 0.35), (69.0, 72.0, 2.15)):
            p.box(a, b, y, y + 0.22, 1.86, 2.0, T + "crane_paint", top=T + "plate_b")
        for i in range(8):
            x = 69.0 + 0.40 * i; p.box(x, x + 0.14, 0.45, 2.3, 1.88, 1.985, T + "plate_b", skip="b")
        for x, k in ((69.15, 0.0), (71.75, 0.18)):
            for y in (0.42, 2.18):
                p.tube([(x + k, y + 0.05, 0.95), (x, y + 0.05, 1.88)], 0.05, T + "rail", 6, caps=False)
        p.extrude([[(69.1, 0.30), (71.9, 0.30), (72.15, 0.55), (72.15, 1.12), (71.1, 1.12), (70.95, 0.92), (69.9, 0.78), (69.1, 0.86)]], "xz", 0.55, 2.2, T + "ochre", side=T + "ochre_p")
        p.mark(rect(71.25, 72.05, 0.62, 0.98), 0.55, T + "crane_ink"); p.stripes(71.28, 71.9, 0.66, 0.94, 0.544, T + "crane_paint", 3, 0.5)
        p.box(70.15, 70.85, 0.9, 1.8, 0.92, 1.04, T + "dark"); p.box(70.75, 70.90, 0.9, 1.8, 1.04, 1.58, T + "dark"); p.tube([(69.55, 1.35, 0.85), (69.75, 1.35, 1.22)], 0.035, T + "rail", 5); p.box(69.62, 69.92, 1.15, 1.55, 1.2, 1.25, T + "dark")
        for x, k in ((69.6, 0.40), (71.5, 0.34)):
            p.cyl((x, 0.42, k), (x, 0.75, k), k, T + "dark", 16); p.mark(circle(x, k, k * 0.45, 12), 0.41, T + "tin")
        for y in (0.7, 1.9):
            p.box(68.78, 68.92, y, y + 0.14, 0.05, 2.75, T + "rail"); p.box(67.55, 68.86, y, y + 0.14, 0.18, 0.26, T + "tin")
        for z in (1.2, 2.6):
            p.box(68.80, 68.90, 0.7, 2.04, z, z + 0.12, T + "rail")
    with S.part("load of the forklift", floor=2, line=0.9) as p:
        p.box(67.3, 68.7, 0.65, 2.1, 0.26, 0.38, T + "timber"); crate(p, 67.4, 68.6, 0.75, 2.0, 0.38, 1.30, T + "rust", 4)
    with S.part("lamp in the lane", line=0.8) as p:
        p.box(73.55, 73.95, 2.3, 2.5, 6.25, 6.45, T + "rail"); p.box(72.5, 73.7, 2.35, 2.45, 6.42, 6.52, T + "rail"); p.box(72.3, 73.1, 2.2, 2.6, 6.28, 6.44, T + "plate_b")
    with S.part("light of the lamp in the lane", line=0, sun=0, cast=0) as p:
        p.box(72.4, 73.0, 2.25, 2.55, 6.2, 6.28, T + "c_lamp", skip="t"); cone(p, 72.7, 0.02, 6.2, 1.9, 0.34, 2.56)
    with S.part("drums in the lane", line=0.9) as p:
        for x, y, row in ((62.9, 2.1, "koi_blue"), (64.05, 2.3, "rust")):
            p.lathe(x, y, [(0.42, 0), (0.42, 1.18)], T + row, 16)
            for z in (0.06, 0.42, 0.78, 1.14):
                p.lathe(x, y, [(0.445, z - 0.035), (0.445, z + 0.035)], T + row, 16, caps=False)
        tins(p, 64.75, 2.2, 0.0, random.Random(2), 2, 0.6)
    bulbs(S, "lights across the lane", (62.2, 2.45, 9.7), (73.8, 2.45, 9.7), 0.55, 11, 0.09)


# ================================================================== the workshop of the carps, and the store before the gate
def workshop(S):
    r = random.Random(33)
    with S.part("workshop of the carps, light on the wall", tuck=1, line=0, sun=0, cast=0) as p:
        steps(p, 74.4, 83.0, 1, 7.9, WALL, ((76.6, 7.9), (80.6, 7.9)), ("c_wall_e", "c_wall_d", "c_wall", "c_wall_b"), 0.95)
    with S.part("workshop of the carps, wall", tuck=1, line=0.5, sun=0, cast=0) as p:
        p.mark(rect(82.93, 83.07, 1, 7.9), WALL - 0.03, T + "c_bar")
        # the big drawing: the carp in ink on a long sheet, and sheets with trials beside it
        p.mark(rect(79.0, 81.7, 3.05, 7.05), WALL - 0.03, T + "c_paper_b"); p.mark(rect(79.0, 81.7, 6.85, 7.05), WALL - 0.035, T + "c_paper_q"); p.box(78.9, 81.8, WALL - 0.12, WALL - 0.02, 7.05, 7.14, T + "c_wood_d"); p.box(78.9, 81.8, WALL - 0.12, WALL - 0.02, 2.96, 3.05, T + "c_wood_d")
        for x, z, w, h in ((82.05, 4.6, 0.62, 0.86), (82.0, 3.4, 0.70, 0.9), (78.0, 5.4, 0.66, 0.5)):
            p.mark([(x, z), (x + w, z + 0.03), (x + w - 0.02, z + h), (x + 0.02, z + h - 0.02)], WALL - 0.03, T + "c_paper_q")
            p.mark([(x + w * 0.2, z + h * 0.3), (x + w * 0.5, z + h * 0.62), (x + w * 0.78, z + h * 0.5), (x + w * 0.6, z + h * 0.28)], WALL - 0.036, T + ("c_red" if x < 82.03 else "q_b"))
    with S.part("drawing of the carps on the sheet", tuck=1, line=0, sun=0, cast=0) as p:       # one in ink, one only as a sketch: they swim round each other
        painted(p, "b", turned(80.33, 5.82, 2.50, 88), WALL - 0.045, ("q_c", "q_b", "c_paper_q", "c_ink"))
        painted(p, "a", turned(80.37, 4.22, 2.30, 84), WALL - 0.045, ("b_cream", "c_paper_b", "c_paper_q", "q_c"))
    with S.part("pencil round the carps on the sheet", tuck=1, line=0.5, sun=0, cast=0) as p:
        for key, at in (("b", turned(80.33, 5.82, 2.50, 88)), ("a", turned(80.37, 4.22, 2.30, 84))):
            L = [at(u, v) for u, v in CARPS[key]["whole"][0]]; p.wire([(u, WALL - 0.075, v) for u, v in L + L[:1]], 0.6)
        for z in (3.32, 3.44):
            p.wire([(79.25, WALL - 0.05, z), (80.1 + 2 * (z - 3.3), WALL - 0.05, z)], 0.4)
    for i, (x, top, long, row, t, y) in enumerate(((75.2, 7.3, 2.5, "koi_red", 0.4, 1.9), (76.35, 7.3, 2.0, "koi_cream", 2.6, 2.0), (77.5, 7.3, 2.9, "koi_blue", 4.3, 1.9), (82.35, 7.3, 1.7, "koi_red", 5.5, 1.7))):
        with S.part(f"carp that dries {i}", swing=(7.35, 0.03, 4.4 + 0.4 * i, 0.9 * i), line=0.8) as p:
            streamer(p, x, y, top, long, row, t)
    with S.part("line of the carps that dry", line=0.8, sun=0, cast=0) as p:
        p.wire([(74.5, 1.95, 7.4), (76.3, 1.95, 7.32), (78.4, 1.95, 7.4)], 0.9); p.wire([(81.9, 1.7, 7.4), (82.9, 1.7, 7.34)], 0.9)
        strip_lamp(p, 75.8, 77.4, 1.0, 7.56); strip_lamp(p, 79.8, 81.4, 1.0, 7.56)
    with S.part("table of the workshop", line=0.8, sun=0) as p:
        p.box(78.5, 82.4, 1.3, WALL, 1.96, 2.08, T + "c_wood_b", bottom=T + "c_wood_d"); p.box(78.7, 82.2, 1.5, WALL, 1.35, 1.42, T + "c_wood")
        for x in (78.6, 82.1):
            p.box(x, x + 0.18, 1.4, 1.58, 1.0, 1.96, T + "c_wood_d", skip="tb"); p.box(x, x + 0.18, 2.2, 2.38, 1.0, 1.96, T + "c_wood_d", skip="tb")
    with S.part("on the table of the workshop", line=0.65, sun=0, cast=0) as p:
        p.poly([(78.9, 1.45, 2.09), (81.0, 1.42, 2.09), (81.05, 2.15, 2.09), (78.95, 2.2, 2.09)], T + "c_red"); p.mark([(78.95, 2.085), (80.95, 2.085), (80.95, 1.72), (80.4, 1.60), (79.6, 1.78), (79.0, 1.66)], 1.29, T + "c_red")
        for x, h, row in ((81.35, 0.24, "b_red"), (81.62, 0.20, "b_blue"), (81.88, 0.26, "b_cream"), (82.14, 0.20, "b_amber")):
            p.lathe(x, 1.75, [(0.10, 2.08), (0.11, 2.08 + h)], T + "c_metal_b", 9); p.lathe(x, 1.75, [(0.115, 2.08 + h - 0.05), (0.115, 2.08 + h)], T + row, 9)
        for i in range(4):
            p.wire([(81.88 + 0.03 * i, 1.75, 2.3), (81.80 + 0.07 * i, 1.75, 2.72 + 0.05 * (i % 2))], 0.9)
        for i, (x0, w, row) in enumerate(((78.8, 1.2, "b_cream"), (80.1, 0.9, "q_b"), (81.1, 0.95, "b_red"))):
            for k in range(3):
                p.box(x0 + 0.03 * k, x0 + w, 1.55, 2.4, 1.42 + 0.09 * k, 1.49 + 0.09 * k, T + row, skip="k")
        stool(p, 78.0, 1.7, 1.0, 0.70)
        p.box(74.7, 75.7, 1.7, 2.45, 1.0, 1.55, T + "bamboo"); p.wire([(74.7, 1.69, 1.2), (75.7, 1.69, 1.2)], 0.4); p.wire([(74.7, 1.69, 1.38), (75.7, 1.69, 1.38)], 0.4)
        for i, row in enumerate(("b_cream", "b_red", "q_b", "b_cream", "b_amber")):
            p.tube([(74.85 + 0.17 * i, 2.1, 1.5), (74.75 + 0.20 * i, 2.15, 2.35 + 0.16 * (i % 3))], 0.07, T + row, 8)


def store(S):
    r = random.Random(52)
    with S.part("store before the gate, light on the wall", tuck=1, line=0, sun=0, cast=0) as p:
        steps(p, 83.0, 96.0, 1, 7.9, WALL, ((86.4, 7.9), (91.4, 7.9)), ("q_d", "q_c", "q_b"), 0.85)
        steps(p, 96.0, 108, 1, 7.9, WALL, (), ("q_d",))
    with S.part("store before the gate, wall", tuck=1, line=0.5, sun=0, cast=0) as p:
        for x in (87.9, 92.9):
            p.mark(rect(x - 0.06, x + 0.06, 1, 7.9), WALL - 0.02, T + "q_d")
        p.mark([(83.0, 1), (86.0, 2), (96.0, 2), (96.0, 3.1), (86.0, 3.1), (83.0, 2.1)], WALL - 0.03, T + "p_d"); p.mark([(83.0, 2.1), (86.0, 3.1), (96.0, 3.1), (96.0, 3.18), (86.0, 3.18), (83.0, 2.18)], WALL - 0.034, T + "b_cream")
    with S.part("shelves of the store", line=0.6, sun=0, cast=0) as p:
        for z in (3.55, 4.55, 5.55):
            shelf(p, 84.3, 87.7, z, WALL, 0.5, T + "c_wood"); x = 84.4
            while x < 87.3:                                                 # rolls of paper, seen from their ends, and boxes
                if r.random() < 0.55:
                    for k in range(3):
                        c = (x + 0.14 + 0.25 * k, z + 0.13); p.mark(circle(*c, 0.125, 12), WALL - 0.5, T + r.choice(("b_cream", "b_cream", "b_red", "q_a"))); p.mark(circle(*c, 0.05, 8), WALL - 0.506, T + "c_shape_b")
                        if k < 2:
                            c = (x + 0.265 + 0.25 * k, z + 0.35); p.mark(circle(*c, 0.125, 12), WALL - 0.5, T + r.choice(("b_cream", "q_a", "b_cream"))); p.mark(circle(*c, 0.05, 8), WALL - 0.506, T + "c_shape_b")
                    x += 0.88
                else:
                    w, h = r.uniform(0.45, 0.7), r.uniform(0.4, 0.66); p.box(x, x + w, WALL - 0.45, WALL - 0.05, z, z + h, T + r.choice(("bamboo", "rust", "timber")), skip="kb"); p.mark(rect(x + 0.1, x + w - 0.12, z + h * 0.3, z + h * 0.58), WALL - 0.456, T + "c_paper_b"); x += w + 0.12
        for x in (84.25, 87.65):
            p.box(x, x + 0.10, WALL - 0.5, WALL, 2.0, 6.5, T + "c_wood_d", skip="kb")
        strip_lamp(p, 85.6, 87.2, 1.0, 7.56); strip_lamp(p, 90.6, 92.2, 1.0, 7.56)
    with S.part("finished lamps with a carp", line=0.7, sun=0, cast=0) as p:    # what leaves the workshop: three lamps, ready to be carried away
        for x, z, row, key in ((89.1, 5.0, "b_cream", "a"), (91.0, 5.4, "b_cream", "b")):
            p.wire([(x, 1.9, z + 1.5), (x, 1.9, 7.66)], 0.7); p.box(x - 0.50, x + 0.50, 1.5, 2.3, z, z + 1.5, T + "c_warm", bottom=T + "c_hot"); p.mark(rect(x - 0.44, x + 0.44, z + 0.06, z + 1.44), 1.5, T + "c_hot")
            for a, b in ((x - 0.52, z), (x - 0.52, z + 1.44)):
                p.box(a, x + 0.52, 1.47, 2.33, b, b + 0.07, T + "c_ink")
    with S.part("carps on the finished lamps", line=0, sun=0, cast=0) as p:
        for x, z, key, deg, rows in ((89.1, 5.0, "a", -14, ("red_deep", "red_mid", "red_light", "red_k")), (91.0, 5.4, "b", -42, ("blue_deep", "blue_mid", "blue_light", "blue_k"))):
            painted(p, key, turned(x, z + 0.75, 1.24, deg), 1.48, rows)
    S.shine(89.1, WALL - 0.1, 5.75, 1.8, T + "glow", 0.7); S.shine(91.0, WALL - 0.1, 6.15, 1.8, T + "glow", 0.7)
    with S.part("crates before the gate", line=0.9) as p:
        crate(p, 88.3, 89.7, 1.75, 2.45, 2.0, 2.95, T + "timber", 3); crate(p, 88.5, 89.3, 1.8, 2.4, 2.95, 3.5, T + "rust", 2); crate(p, 91.3, 92.6, 1.8, 2.45, 2.0, 2.8, T + "bamboo", 3)
        for x in (91.55, 91.95, 92.3):
            p.tube([(x, 2.1, 2.75), (x + 0.05, 2.1, 3.35)], 0.08, T + "koi_cream", 7)
