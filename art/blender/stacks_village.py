"""The upper street of the container yard, on the third tier (12): a small bar, a garden in an open container (14), a home. Behind it stands the fourth
tier, over it runs the beam of the crane, which also carries the last two containers over the ship. The camera looks from 15.4."""
import math
import random

from place_kit import bend, circle, rect, rounded
from parts import neon
from stacks_parts import B, F, H, T, casting, container, lit_edge, lit_line, ribs, stencil, torn, word
from stacks_people import COOK
from stacks_things import (asleep, awning, bicycle, bulbs, cat, cone, crate, door_warm, goods, drape, opened, paper_lantern, pipe_line, pot_plant, room, room_lamp, shelf, someone, stool, stove_pipe, streamer, strip_lamp, tins,
                           washing, window)


def build(S):
    street(S)
    below(S)
    bar(S)
    beside_the_bar(S)
    garden(S)
    home(S)
    roofs(S)
    carried(S)


def street(S):
    with S.part("roofs of the third tier", floor=1) as p:
        for a, b in ((22, 38), (38, 46), (46, 62)):
            z = 14 if a == 38 else 12
            p.ground([(a, z), (b, z)], F, B, deep=0.2, top=T + ("top" if a != 38 else "earth"), side=T + "plate", lip=H + "lip", bevel=0.05, ends="a" if a == 22 else "ab" if a == 38 else "", rim=T + "plate_b")
    with S.part("seams of the roofs", floor=1, cast=0) as p:
        for x in [22.0 + 2.667 * i for i in range(1, 6)] + [46.0 + 2.667 * i for i in range(1, 6)]:
            p.wire([(x, F + 0.06, 12.006), (x, B - 0.05, 12.006)], 0.35)
    with S.part("end of the street", floor=1, cast=0) as p:                  # here the roof ends over the open hold
        for i in range(5):
            y = F + 0.30 + 0.72 * i; p.poly([(22.16, y, 12.008), (22.62, y, 12.008), (22.62, y + 0.36, 12.008), (22.16, y + 0.36, 12.008)], T + "crane_paint")


def below(S):
    """The third tier itself: one sees its long side under the street, and from the quay its underside."""
    def halco(p, a, b, z0, z1, y):
        p.mark(rect(a + 8.2, b, z0 + 1.90, z0 + 2.04), y, T + "white_low"); p.mark(rect(a, a + 2.6, z0 + 1.90, z0 + 2.04), y, T + "white_low")
    container(S, "third tier over the ship", 22, 38, 8, "wine", doors="l", sign=halco, lid=False)
    with S.part("painted word on the third tier", reads=1, cast=0, line=0) as p:
        stencil(p, "HALCO", 25.6, 9.65, 1.35, F + 0.05, T + "white_low")
    container(S, "third tier over the quay", 38, 46, 8, "grey", lid=False); container(S, "third tier over the home", 46, 62, 8, "blue", doors="r", lid=False)
    r = random.Random(12)
    with S.part("windows under the street", sun=0, cast=0, line=0.8) as p:   # somebody lives under the street as well; they are out, their lamp burns
        y = F + 0.06
        window(p, 49.0, 10.32, 2.3, 1.15, y, r, (0.62,)); drape(p, 49.0, 49.62, 10.32, 11.47, y - 0.08, ("c_low", "c_dim")); pot_plant(p, 50.05, 10.32, 0.78, y - 0.05); room_lamp(p, 50.86, 11.47, 0.14, y - 0.05)
        window(p, 57.2, 10.32, 1.3, 1.15, y, r, 0, 0.55)
    with S.part("container below the garden, number", reads=1, cast=0, line=0) as p:
        stencil(p, "45", 43.3, 10.35, 0.95, F + 0.05, T + "white_low")
    with S.part("container over the home, number", reads=1, cast=0, line=0) as p:
        stencil(p, "308 2205", 57.0, 8.55, 0.5, F + 0.05, T + "white_low")
    with S.part("painted word over the workshop", reads=1, cast=0, line=0) as p:
        stencil(p, "CASPIA", 79.3, 8.72, 1.15, F + 0.05, T + "white_low")
    container(S, "garden", 38, 46, 12, "ochre", high=1.86, lid=False)


# ================================================================== the bar
A0, A1, FRONT, DEEP = 49.3, 56.5, 2.9, 6.3


def bar(S):
    opened(S, "fourth tier with the bar", 47.5, 63.5, 12, "grey", [(A0, A1, 12.06, 15.20), (58.6, 60.9, 13.15, 14.75)])
    room(S, "bar", A0, A1, 12.06, 15.20, FRONT + 0.1, DEEP, (51.0, 54.8), spread=1.25)
    r = random.Random(21)
    with S.part("shelves of the bar", line=0.5, sun=0, cast=0) as p:
        y = DEEP
        for z in (13.55, 14.20):
            shelf(p, 49.5, 52.0, z, y, 0.35); goods(p, 49.6, 51.95, z, y - 0.2, r, "bbjbb", 0.46)
        shelf(p, 54.0, 56.3, 14.05, y, 0.35); goods(p, 54.1, 56.25, 14.05, y - 0.2, r, "jtjtj", 0.42)
        for i, x in enumerate((52.18, 52.50, 52.82)):                         # what there is to eat today, one strip of paper each, left of his head
            h = (0.94, 0.74, 0.86)[i]
            p.mark(rect(x, x + 0.21, 14.80 - h, 14.80), y - 0.02, T + "c_paper_q"); p.mark(rect(x + 0.05, x + 0.16, 14.68, 14.74), y - 0.03, T + "c_red")
            for k in range(round((h - 0.24) / 0.15)):
                u = (0.065, 0.055, 0.080, 0.060)[(k + i) % 4]; p.mark(rect(x + u, x + 0.21 - u, 14.60 - 0.15 * k - 0.045, 14.60 - 0.15 * k), y - 0.03, T + "c_shape_b")
    with S.part("cook", line=0.7, sun=0, cast=0, clean=1) as p:
        cook(p, 53.2, 12.25, 2.0, 4.4)
    with S.part("counter of the bar", line=0.8, sun=0) as p:
        p.box(A0, A1, FRONT - 0.18, FRONT + 0.5, 12.02, 13.02, T + "c_wood", skip="bk"); p.box(A0 - 0.06, A1 + 0.06, FRONT - 0.32, FRONT + 0.66, 13.02, 13.14, T + "c_wood_b", bottom=T + "c_wood_d")
        n = 9
        for i in range(n):
            a = A0 + 0.08 + (A1 - A0 - 0.16) * i / n; b = a + (A1 - A0 - 0.16) / n - 0.08
            p.mark(rect(a, b, 12.16, 12.90), FRONT - 0.18, T + ("c_wood_d_q" if i % 2 else "c_bar_b"))
        p.mark(rect(A0, A1, 12.90, 13.02), FRONT - 0.185, T + "c_wood_d_q")
    with S.part("on the counter", line=0.6, sun=0, cast=0) as p:
        y = FRONT + 0.15
        for x, k, row in ((49.75, 0.12, "b_cream"), (50.35, 0.11, "b_blue"), (51.55, 0.13, "b_red"), (55.1, 0.12, "b_cream")):    # bowls
            p.lathe(x, y, [(k * 0.5, 13.14), (k, 13.26), (k * 1.05, 13.28)], T + row, 10)
        p.lathe(54.15, y + 0.2, [(0.30, 13.14), (0.33, 13.24), (0.33, 13.58), (0.35, 13.60)], T + "c_metal_b", 14, sides=[T + "c_metal_d", T + "c_metal_b", T + "c_metal_t"])
        p.box(53.76, 53.90, y + 0.12, y + 0.28, 13.44, 13.50, T + "c_metal_d"); p.box(54.40, 54.54, y + 0.12, y + 0.28, 13.44, 13.50, T + "c_metal_d")
        p.lathe(55.65, y, [(0.06, 13.14), (0.06, 13.38), (0.025, 13.44), (0.025, 13.52)], T + "b_green", 8); p.lathe(55.85, y, [(0.05, 13.14), (0.05, 13.32), (0.02, 13.38)], T + "b_amber", 8)
        p.box(52.0, 52.34, y - 0.1, y + 0.1, 13.14, 13.34, T + "c_wood_d")
        for i in range(5):
            p.wire([(52.05 + 0.055 * i, y, 13.34), (52.02 + 0.07 * i, y, 13.56)], 0.6)
    with S.part("steam over the pot", line=0, sun=0, cast=0) as p:
        for k, (w, row) in enumerate(((1.0, "steam_b"), (0.55, "steam"))):
            l, q = [], []
            for i in range(8):
                t = i / 7; c = 54.15 + 0.22 * t * math.sin(t * 6.5); u = (0.16 + 0.22 * t) * w
                l.append((c - u, 13.62 + 1.35 * t)); q.append((c + u, 13.62 + 1.35 * t))
            p.mark(q + l[::-1], FRONT + 0.32 - 0.02 * k, T + row)
    with S.part("lamps of the bar", line=0.5, sun=0, cast=0) as p:
        for x in (51.0, 54.8):
            p.lathe(x, 4.2, [(0.40, 14.62), (0.12, 14.86), (0.04, 14.90)], T + "c_metal_d", 12); p.box(x - 0.16, x + 0.16, 4.1, 4.3, 14.53, 14.63, T + "c_lamp"); p.wire([(x, 4.2, 14.9), (x, 4.2, 15.2)], 0.7)
    with S.part("curtain of the bar", swing=(15.18, 0.02, 3.6, 0), line=0.8) as p:       # five strips of cloth, one has to duck
        n = 5
        for i in range(n):
            a = A0 + 0.16 + (A1 - A0 - 0.32) * i / n; b = a + (A1 - A0 - 0.32) / n - 0.07; y = FRONT - 0.06
            p.extrude([[(a, 15.18), (b, 15.18), (b + 0.02, 14.52), ((a + b) / 2, 14.47), (a - 0.02, 14.52)]], "xz", y, y + 0.02, T + "q_c")
            p.mark([(a - 0.02, 14.52), ((a + b) / 2, 14.47), (b + 0.02, 14.52), (b + 0.017, 14.62), ((a + b) / 2, 14.57), (a - 0.017, 14.62)], y, T + "q_d")
            c = (a + b) / 2                                                 # a scale of a fish, the sign of the house
            p.mark([(c - 0.26, 14.98), (c - 0.18, 14.78), (c, 14.69), (c + 0.18, 14.78), (c + 0.26, 14.98), (c, 14.88)], y - 0.004, T + "b_cream")
    with S.part("stools of the bar", line=0.8, sun=0) as p:
        for x in (50.4, 51.9, 54.6, 55.9):
            stool(p, x, 2.05, 12.0)
    awning(S, "awning of the bar", A0 - 0.35, A1 + 0.35, 15.86, FRONT, 1.35, 0.42, T + "koi_red", stays=False)
    with S.part("lanterns of the bar", line=0.8, sun=0, cast=0) as p:
        paper_lantern(p, 48.55, 2.25, 15.55, 0.36, 0.98, cord=0.3, n=14)
        paper_lantern(p, 57.25, 2.25, 15.55, 0.30, 0.80, ("lan_hot", "lan", "lan_d"), cord=0.45)
        for x in (48.55, 57.25):
            p.box(x - 0.04, x + 0.04, 2.2, FRONT + 0.1, 15.52, 15.60, T + "rail")
    with S.part("light of the bar", line=0, sun=0, cast=0) as p:            # warm light on the steel beside it, in two hard steps
        for x0, x1 in ((47.75, A0 - 0.02), (A1 + 0.02, 58.3)):
            p.mark(rect(x0, x1, 12.1, 15.6), FRONT - 0.01, T + "glow_b")
        p.mark(rect(48.4, A0 - 0.02, 12.1, 15.3), FRONT - 0.014, T + "glow"); p.mark(rect(A1 + 0.02, 57.5, 12.1, 15.3), FRONT - 0.014, T + "glow")
    with S.part("light of the bar on the wet street", floor=1, line=0, sun=0, cast=0) as p:
        r = random.Random(9)
        for x, w, row in ((48.6, 0.34, "on_red"), (50.6, 0.62, "on_warm"), (52.2, 0.85, "on_warm"), (52.2, 0.42, "on_hot"), (54.3, 0.75, "on_warm"), (55.8, 0.5, "on_hot"), (57.3, 0.30, "on_red"), (59.7, 0.55, "on_warm")):
            torn(p, r, x, w, 12.012, T + row, n=14, gaps=0.12)
    S.shine(52.9, 2.0, 14.2, 3.6, T + "glow", 0.30, flat=0.7)


def cook(p, x, z, k, y):
    """He looks down at what he is cooking. His drawing is in stacks_people.py."""
    for i, (row, L) in enumerate(COOK):
        p.mark([(x + q[0] * k, z + q[1] * k) for q in L], y - 0.012 * i, T + row)


def beside_the_bar(S):
    r = random.Random(31)
    neon(S, "sign of the bar", "コイ", 57.95, 1.75, 17.62, 0.72, "neon_b", None, 0.26)
    with S.part("arm of the sign") as p:
        p.box(57.9, 58.0, 2.0, 3.4, 16.02, 16.12, T + "rail"); p.box(57.9, 58.0, 2.02, 2.12, 15.9, 16.3, T + "rail")
    with S.part("window beside the bar", sun=0, cast=0, line=0.8, clean=1) as p:
        window(p, 58.75, 13.30, 2.0, 1.32, 3.0, r, (0.60,), 0.0, ("dreams", 0.33, 1.14, -1)); drape(p, 60.38, 60.75, 13.30, 14.62, 2.92); room_lamp(p, 60.2, 14.62, 0.18, 2.95, 0.14)
    with S.part("beside the bar", line=0.8) as p:
        bicycle(p, 59.9, 2.55, 12.0, -1)
        p.box(61.55, 62.75, 2.35, 2.9, 14.1, 14.9, T + "plate_b")
        for i in range(5):
            p.wire([(61.65, 2.34, 14.24 + 0.13 * i), (62.3, 2.34, 14.24 + 0.13 * i)], 0.45)
        pipe_line(p, [(62.6, 2.75, 14.1), (62.6, 2.75, 12.0)], 0.05); pipe_line(p, [(58.3, 2.8, 12.0), (58.3, 2.8, 16.0)], 0.07, T + "rail")
    with S.part("plants beside the bar", line=0.7) as p:
        tins(p, 61.35, 2.15, 12.0, r, 2, 0.5); tins(p, 47.75, 2.2, 12.0, r, 2, 0.6)
    with S.part("gas bottles of the bar") as p:
        for x in (46.45, 46.95):
            p.lathe(x, 2.2, [(0.20, 12.0), (0.20, 12.86), (0.13, 12.98), (0.07, 13.0), (0.07, 13.12)], T + ("koi_blue" if x < 46.6 else "koi_red"), 12)
    stove_pipe(S, "stove pipe of the bar", 49.0, 3.6, 16.0, 17.45, None, 1.5)


# ================================================================== the garden, the calm place
def garden(S):
    r = random.Random(77)
    with S.part("path through the garden", floor=1, cast=0) as p:            # flat stones in the earth
        for x, y, w, d in ((38.7, 0.0, 0.5, 0.95), (40.0, -0.25, 0.55, 0.9), (41.35, 0.1, 0.52, 1.0), (42.75, -0.2, 0.56, 0.9), (44.1, 0.05, 0.5, 1.0), (45.4, -0.2, 0.48, 0.9)):
            q = [(x + w * math.cos(math.radians(a)) * r.uniform(0.9, 1.1), y + d * math.sin(math.radians(a)) * r.uniform(0.9, 1.1), 14.03) for a in range(0, 360, 45)]
            p.poly(q, T + "top"); p.wire(q + q[:1], 0.5)
    with S.part("grass in the garden", line=0.5, cast=0) as p:
        for x in [38.15 + 0.31 * i for i in range(26)]:
            if r.random() < 0.42:
                continue
            for k in range(r.choice((3, 4, 5))):
                a, l = r.uniform(-0.5, 0.5), r.uniform(0.14, 0.34); u = x + r.uniform(-0.1, 0.1)
                p.mark([(u - 0.025, 14.0), (u + 0.025, 14.0), (u + a * l, 14.0 + l)], F + 0.16, T + ("leaf" if k % 2 else "leaf_b"))
    with S.part("fence of the garden", line=0.7, clean=1) as p:                       # bamboo, tied with cord
        for z in (14.35, 15.0):
            p.box(38.1, 45.9, 2.42, 2.50, z - 0.05, z + 0.05, T + "bamboo")
        for i in range(27):
            x = 38.2 + 0.29 * i; h = 15.18 + 0.16 * ((i * 7) % 5) / 4
            p.box(x - 0.07, x + 0.07, 2.34, 2.43, 14.0, h, T + "bamboo", skip="kb")
        for x in (39.36, 41.68, 44.0):
            for z in (14.35, 15.0):
                p.mark(rect(x - 0.10, x + 0.10, z - 0.09, z + 0.09), 2.33, T + "c_ink")
    with S.part("reeds behind the fence", line=0.5, cast=0) as p:
        for i in range(34):
            x = r.uniform(38.0, 46.0); l, a = r.uniform(1.0, 2.0), r.uniform(-0.28, 0.28)
            p.mark([(x - 0.035, 14.6), (x + 0.035, 14.6), (x + a * l * 0.5 + 0.045, 14.6 + l * 0.6), (x + a * l * 1.4, 14.6 + l)], 2.62 + 0.02 * (i % 4), T + ("pine" if i % 3 else "pine_b"))
    with S.part("small pine", line=0.6) as p:
        pine(p, 44.95, 14.0, 2.1, r)
    with S.part("bench in the garden", line=0.8) as p:
        for y in (1.45, 1.72, 1.99):
            p.box(41.75, 43.75, y, y + 0.22, 14.52, 14.60, T + "timber", top=T + "bamboo")
        for x in (41.95, 43.35):
            p.box(x, x + 0.18, 1.5, 2.15, 14.0, 14.52, T + "plate_b", skip="tb")
    with S.part("cat on the bench", sun=0, cast=0, line=0.8) as p:
        cat(p, 43.2, 14.60, 0.62, 1.62, T + "koi_cream_q", -1); p.mark([(43.10, 14.98), (43.28, 15.0), (43.34, 14.84), (43.22, 14.74)], 1.60, T + "crane_paint"); p.mark(rect(43.02, 43.045, 15.08, 15.12), 1.60, T + "koi_ink"); p.mark(rect(43.10, 43.125, 15.08, 15.12), 1.60, T + "koi_ink")
    with S.part("lantern in the garden", line=0.8, sun=0, cast=0) as p:
        p.box(43.97, 44.07, 1.9, 2.0, 14.0, 16.2, T + "rail"); p.box(43.55, 44.07, 1.91, 1.99, 16.05, 16.13, T + "rail"); paper_lantern(p, 43.62, 1.95, 16.05, 0.26, 0.66, ("lan_hot", "b_cream", "b_amber"), cord=0.14)
    S.shine(43.62, 2.0, 15.5, 1.7, T + "glow", 0.75)
    with S.part("light of the garden lantern", floor=1, line=0, sun=0, cast=0) as p:
        q = random.Random(6)
        for x, w in ((43.6, 0.42), (41.3, 0.30)):
            torn(p, q, x, w, 14.036, T + "on_warm", n=10, gaps=0.2)
    tub(S)
    with S.part("pole of the carps") as p:
        p.cyl((38.75, 2.15, 14.0), (38.75, 2.15, 18.55), 0.075, T + "bamboo", 8, r2=0.05)
        p.cyl((38.6, 2.15, 18.25), (42.6, 2.15, 18.42), 0.05, T + "bamboo", 7); p.wire([(38.75, 2.1, 18.6), (41.2, 2.1, 18.36)], 0.6)
        p.lathe(38.75, 2.15, [(0.02, 18.5), (0.11, 18.6), (0.11, 18.68), (0.02, 18.78)], T + "crane_paint", 8)
    for i, (x, long, row, t) in enumerate(((39.75, 2.55, "koi_red", 0.3), (40.95, 2.10, "koi_blue", 2.1), (41.95, 1.65, "koi_cream", 4.0))):
        with S.part(f"carp of cloth {i}", swing=(18.3, 0.035, 4.6 + 0.5 * i, 1.3 * i), line=0.8) as p:
            streamer(p, x, 2.05, 18.28 + 0.05 * i, long, row, t)


def pine(p, x, z, y, r):
    """A small old tree in a box: a bent trunk, flat clouds of needles."""
    p.box(x - 0.62, x + 0.62, y - 0.35, y + 0.35, z, z + 0.42, T + "timber"); p.box(x - 0.68, x + 0.68, y - 0.4, y + 0.4, z + 0.36, z + 0.46, T + "rust")
    p.tube([(x + 0.10, y, z + 0.4), (x + 0.22, y, z + 0.85), (x - 0.12, y, z + 1.35), (x + 0.05, y, z + 1.85), (x + 0.0, y, z + 2.2)], 0.13, T + "bark", 7, r2=0.05)
    p.tube([(x - 0.06, y, z + 1.25), (x - 0.55, y, z + 1.45)], 0.05, T + "bark", 5); p.tube([(x + 0.1, y, z + 1.0), (x + 0.6, y, z + 1.15)], 0.05, T + "bark", 5)
    for cx, cz, w, h, d in ((x - 0.62, z + 1.48, 1.15, 0.52, 0.06), (x + 0.66, z + 1.20, 1.05, 0.48, 0.02), (x + 0.12, z + 1.96, 1.25, 0.60, -0.04), (x - 0.02, z + 2.42, 0.85, 0.46, -0.08)):
        for k, row, dz in ((1.0, "pine", 0.0), (0.72, "pine_b", 0.09)):
            n = 15; L = []
            for i in range(n):
                a = math.tau * i / n; q = 1.0 if i % 2 else 0.84
                L.append((cx + w / 2 * k * q * math.cos(a) + (0 if k == 1.0 else 0.04), cz + dz + h / 2 * k * q * math.sin(a) * (0.72 if math.sin(a) < 0 else 1.0)))
            p.mark(L, y - 0.16 + d - 0.03 * (k < 1), T + row)
            if k == 1.0:
                p.wire([(a, y - 0.17 + d, b) for a, b in L + L[:1]], 0.5)


def tub(S):
    """A tub of wood, filled by the rain, with two real carps in it."""
    x, y, z = 40.55, 1.55, 14.0
    with S.part("tub with fish", line=0.8) as p:
        p.lathe(x, y, [(0.80, z), (0.92, z + 0.66)], T + "timber", 20, caps=False); p.lathe(x, y, [(0.92, z + 0.66), (0.82, z + 0.66), (0.80, z + 0.52)], T + "bamboo", 20, caps=False)
        for h in (0.14, 0.50):
            p.lathe(x, y, [(0.825 + 0.12 * h, z + h - 0.03), (0.83 + 0.12 * h, z + h + 0.03)], T + "plate", 20, caps=False)
        for i in range(-4, 5):
            a = math.radians(-90 + 19 * i); p.wire([(x + 0.81 * math.cos(a), y + 0.81 * math.sin(a), z), (x + 0.925 * math.cos(a), y + 0.925 * math.sin(a), z + 0.64)], 0.35)
    with S.part("water of the tub", line=0.4, sun=0, cast=0) as p:
        q = lambda L, dz: [(x + u, y + v, z + 0.54 + dz) for u, v in L]
        p.poly(q([(0.815 * math.cos(math.tau * i / 20), 0.815 * math.sin(math.tau * i / 20)) for i in range(20)], 0), T + "water")
        p.poly(q([(0.1, 0.5), (0.45, 0.35), (0.66, 0.1), (0.3, 0.2), (-0.1, 0.55)], 0.004), T + "water_b"); p.poly(q([(0.2, -0.60), (0.5, -0.45), (0.35, -0.3), (0.0, -0.5)], 0.004), T + "on_warm")
        for cx, cy, a, k, row, spot in ((-0.22, -0.12, 20, 0.62, "b_red", "b_cream"), (0.24, 0.10, 205, 0.5, "b_cream", "b_red")):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            f = lambda L: [(cx + (u * c - v * s) * k, cy + (u * s + v * c) * k) for u, v in L]
            p.poly(q(f([(0.5, 0), (0.36, 0.13), (0.05, 0.17), (-0.28, 0.08), (-0.58, 0.20), (-0.46, 0), (-0.58, -0.20), (-0.28, -0.08), (0.05, -0.17), (0.36, -0.13)]), 0.008), T + row)
            p.poly(q(f([(0.20, 0.13), (0.02, 0.15), (-0.08, 0.02), (0.12, -0.05)]), 0.012), T + spot)


# ================================================================== the home
def home(S):
    r = random.Random(5)
    opened(S, "fourth tier with the home", 22.5, 34.5, 12, "petrol", [(24.1, 27.5, 12.95, 14.95), (29.4, 30.8, 12.06, 14.85)])
    room(S, "home on the street", 24.0, 27.6, 12.9, 15.0, 3.0, 5.4, (25.6,), spread=1.7); room(S, "door of the home", 29.3, 30.9, 12.06, 14.9, 3.0, 5.4, (30.1,), spread=1.2)
    with S.part("in the home on the street", line=0.5, sun=0, cast=0) as p:
        shelf(p, 24.2, 25.2, 14.15, 5.3, 0.3); goods(p, 24.25, 25.15, 14.15, 5.15, r, "jtb", 0.34); p.mark(rect(26.2, 27.0, 13.9, 14.55), 5.36, T + "q_c"); p.mark([(26.25, 13.95), (26.55, 14.28), (26.72, 14.1), (26.95, 13.95)], 5.35, T + "q_a")
        p.box(24.1, 27.5, 3.5, 3.75, 12.9, 13.18, T + "c_low"); p.lathe(25.55, 3.7, [(0.17, 13.18), (0.20, 13.36), (0.05, 13.42)], T + "b_red", 10)
        p.lathe(25.6, 4.3, [(0.30, 14.52), (0.10, 14.70)], T + "b_cream", 12); p.box(25.48, 25.72, 4.2, 4.4, 14.45, 14.53, T + "c_lamp"); p.wire([(25.6, 4.3, 14.7), (25.6, 4.3, 15.0)], 0.6)
        p.mark(rect(30.25, 30.85, 12.06, 13.1), 5.3, T + "c_low"); p.mark(rect(29.45, 29.95, 13.5, 14.2), 5.35, T + "c_paper_b")
    with S.part("mother and child at the table", line=0, sun=0, cast=0, clean=1) as p:
        someone(p, "eats", 26.72, 12.98, 1.52, 3.9, -1); someone(p, "dreams", 24.72, 12.98, 0.98, 4.0, 1)
    with S.part("frame of the window of the home", line=0.8) as p:
        for a, b, c, d in ((24.0, 27.6, 14.93, 15.07), (24.0, 27.6, 12.80, 12.96), (24.0, 24.12, 12.9, 15.0), (27.48, 27.6, 12.9, 15.0), (25.76, 25.84, 12.9, 15.0), (29.3, 29.42, 12.05, 14.95), (30.78, 30.9, 12.05, 14.95), (29.3, 30.9, 14.83, 14.97)):
            p.box(a, b, 2.84, 3.0, c, d, T + "plate_b")
        p.box(23.85, 27.75, 2.45, 2.95, 12.72, 12.82, T + "timber")
        for x in (24.3, 27.3):
            p.tube([(x, 2.5, 12.74), (x, 2.93, 12.35)], 0.03, T + "rail", 5, caps=False)
    with S.part("plants on the sill of the home", line=0.6) as p:
        tins(p, 24.05, 2.66, 12.82, r, 3, 0.45); tins(p, 26.85, 2.66, 12.82, r, 2, 0.55)
    with S.part("curtain in the door of the home", swing=(14.8, 0.02, 4.1, 0.7), line=0.6) as p:
        for i in range(2):
            a = 29.5 + 0.62 * i; p.extrude([[(a, 14.8), (a + 0.58, 14.8), (a + 0.59, 13.95), (a + 0.3, 13.90), (a - 0.01, 13.95)]], "xz", 2.95, 2.97, T + "p_c"); p.mark([(a + 0.12, 14.55), (a + 0.46, 14.55), (a + 0.46, 14.47), (a + 0.12, 14.47)], 2.95, T + "p_a")
    awning(S, "awning of the home", 23.7, 27.9, 15.72, 2.9, 1.2, 0.5, T + "awning"); awning(S, "awning over the door of the home", 29.0, 31.2, 15.5, 2.9, 0.9, 0.35, T + "timber", stays=False)
    washing(S, "washing of the home", 31.3, 37.2, 2.25, 15.25, 0.32, 3, rows=("cloth_a", "cloth_c", "cloth_b", "cloth_a", "cloth_b"))
    with S.part("pole for the washing") as p:
        p.box(37.15, 37.27, 2.2, 2.32, 12.0, 15.4, T + "rail"); p.box(31.2, 31.3, 2.2, 2.95, 15.2, 15.28, T + "rail")
    with S.part("before the home", line=0.8) as p:
        crate(p, 27.95, 28.85, 2.05, 2.75, 12.0, 12.5, T + "rust"); p.lathe(28.4, 2.4, [(0.16, 12.5), (0.21, 12.86)], T + "tin", 10)
        for x in (29.5, 29.8, 30.3):                                         # shoes at the door
            p.box(x, x + 0.13, 2.3, 2.65, 12.0, 12.10, T + ("koi_red" if x > 30 else "dark"))
        p.box(33.0, 34.1, 2.3, 2.9, 13.9, 14.65, T + "plate_b")
        for i in range(4):
            p.wire([(33.1, 2.29, 14.05 + 0.14 * i), (33.75, 2.29, 14.05 + 0.14 * i)], 0.45)
        pipe_line(p, [(33.9, 2.75, 13.9), (33.9, 2.75, 12.0)], 0.05)
        p.lathe(34.0, 1.95, [(0.30, 12.0), (0.36, 12.62)], T + "koi_blue", 12); p.lathe(34.0, 1.95, [(0.33, 12.56), (0.33, 12.58)], T + "water_b", 12)
    with S.part("plants before the home", line=0.6) as p:
        tins(p, 31.9, 2.2, 12.0, r, 2, 0.6)
    stove_pipe(S, "stove pipe of the home", 28.55, 2.55, 14.6, 17.2, 2.95, 1.7)
    with S.part("light of the home on the wet street", floor=1, line=0, sun=0, cast=0) as p:
        q = random.Random(19)
        for x, w, row in ((24.9, 0.55, "on_warm"), (26.1, 0.72, "on_warm"), (26.0, 0.35, "on_hot"), (30.1, 0.52, "on_warm"), (30.1, 0.26, "on_hot"), (35.4, 0.40, "on_warm"), (23.0, 0.3, "on_warm")):
            torn(p, q, x, w, 12.012, T + row, n=14, gaps=0.14)
    with S.part("lamp at the end of the street", line=0.6, sun=0, cast=0) as p:   # where the roof ends one sees that it ends
        p.box(22.35, 22.47, 2.1, 2.22, 12.0, 14.6, T + "rail"); p.box(22.2, 22.62, 1.95, 2.3, 14.6, 14.72, T + "plate_b"); p.box(22.27, 22.55, 2.0, 2.24, 14.34, 14.6, T + "c_lamp")


# ================================================================== the roofs of the fourth tier, and what carries the street
def roofs(S):
    with S.part("on the roofs of the fourth tier") as p:                    # from the crane one looks down on them
        for x0, x1 in ((22.6, 34.4), (47.6, 63.4)):
            p.box(x0, x1, 2.95, 6.95, 15.96, 16.02, T + "top", skip="b")
        for x in (25.2, 31.2, 50.2, 54.4, 58.6):                             # skylights with their bars
            p.box(x, x + 2.1, 4.7, 6.3, 16.0, 16.22, T + "plate_b", top=T + "c_warm")
            for i in (1, 2):
                p.box(x + 0.7 * i - 0.05, x + 0.7 * i + 0.05, 4.7, 6.3, 16.22, 16.27, T + "c_bar", skip="b")
            p.box(x, x + 2.1, 5.45, 5.55, 16.22, 16.27, T + "c_bar", skip="b")
        p.box(60.9, 62.4, 4.2, 5.6, 16.0, 17.0, T + "plate"); p.box(27.9, 29.3, 5.0, 6.4, 16.0, 16.7, T + "plate")
        p.lathe(23.9, 5.4, [(0.75, 16.02), (0.75, 17.1), (0.1, 17.35)], T + "koi_blue", 16)
    for i, (a, b, n) in enumerate(((22.8, 34.3, 11), (34.3, 47.8, 12), (47.8, 63.2, 14))):
        bulbs(S, f"lights over the street {i}", (a, 3.05, 17.05), (b, 3.05, 17.05), 0.28 if i != 1 else 0.5, n, 0.10, posts=(a, b) if i != 1 else (), foot=16.0)


def carried(S):
    """The two containers over the ship hang on the beam, the one over the quay lies on the portal of the crane."""
    with S.part("hangers of the street") as p:
        for x in (23.4, 35.9):
            for y in (2.55,):
                p.box(x - 0.09, x + 0.09, y, y + 0.14, 12.1, 18.95, T + "crane_b"); p.box(x - 0.24, x + 0.24, y - 0.05, y + 0.19, 11.6, 12.35, T + "plate_b"); p.box(x - 0.24, x + 0.24, y - 0.05, y + 0.19, 18.45, 18.95, T + "plate_b")
                p.box(x - 0.16, x + 0.16, y - 0.03, y + 0.17, 16.35, 17.0, T + "crane")
                p.bolts([(x + u, z) for u in (-0.15, 0.15) for z in (11.75, 12.2, 18.6, 18.82)], y - 0.05, 0.04, 0.45)
    with S.part("yokes under the street") as p:                               # two beams of steel the containers lie on, seen from the quay and from the hold
        for x in (23.4, 35.9):
            p.box(x - 0.35, x + 0.35, F - 0.05, 2.9, 7.45, 7.6, T + "crane_b"); p.box(x - 0.12, x + 0.12, F - 0.02, 2.85, 7.6, 7.86, T + "crane_low"); p.box(x - 0.35, x + 0.35, F - 0.05, 2.9, 7.86, 8.02, T + "crane_b")
            p.box(x - 0.09, x + 0.09, 2.62, 2.76, 7.6, 12.1, T + "crane_b")
        p.box(36.0, 46.3, 2.6, 3.3, 7.3, 8.0, T + "crane_low"); p.extrude([[(37.9, 5.0), (38.4, 5.0), (41.2, 7.3), (40.4, 7.3)]], "xz", 3.3, 3.6, T + "crane_low")
        p.box(45.3, 45.9, 2.62, 3.2, 0.0, 7.3, T + "crane_low", skip="tb")
