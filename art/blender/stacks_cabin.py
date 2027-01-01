"""The cabin of the crane driver on the beam: x 42 to 52, floor 21, roof 26 to 27. In the light of his lamp hang two carps cut out of paper, and the
light carries them out through the window, over the whole yard."""
import math
import random

from place_kit import bend, circle, rect, rounded
from parts import sag
from stacks_parts import B, F, H, T, lit_edge, lit_line, ribs, torn

X0, X1, Z0, Z1 = 42.0, 52.0, 21.0, 26.0
W0, W1, WALL = 22.25, 25.35, 2.45                                           # the window: from which height to which, and how deep the back wall stands
BARS = (42.0, 44.6, 47.0, 49.4, 51.75)
LAMP = (47.12, 1.72)
EYE = 46.6                                                                 # the picture is made for a viewer who stands here
RED, BLUE = (45.80, 23.02, 1.98), (48.45, 22.98, 1.90)                      # the carps of paper: middle, foot, height


def build(S):
    shell(S)
    walls(S)
    desk(S)
    carps(S)
    seat(S)
    corner(S)
    floor(S)
    top(S)
    outside(S)


def shell(S):
    with S.part("roof of the cabin", floor=1) as p:
        p.ground([(X0, 27), (X1, 27)], F - 0.35, 3.1, deep=0.14, top=T + "top", side=T + "crane_b", lip=H + "lip", bevel=0.05, ends="ab", rim=T + "crane_b")
    with S.part("roof of the cabin, edge") as p:                            # it leans back towards the wall, so that it looks thin
        for y0, y1, z0, z1, row in ((F - 0.30, 3.05, 26.52, 26.86, "crane"), (F - 0.02, 2.9, 26.0, 26.52, "crane_low")):
            p.box(X0 + (0.05 if z0 > 26.2 else 0.18), X1 - (0.05 if z0 > 26.2 else 0.18), y0, y1, z0, z1, T + row, skip="t" + ("b" if z0 < 26.2 else ""))
        for x in (44.5, 47.0, 49.5):
            p.wire([(x, F - 0.31, 26.54), (x, F - 0.31, 26.85)], 0.45)
        p.bolts([(x, 26.69) for x in (42.3, 44.3, 44.7, 46.8, 47.2, 49.3, 49.7, 51.7)], F - 0.30, r=0.03, w=0.4)
    with S.part("light under the eave", line=0.4, sun=0, cast=0) as p:
        p.box(X0 + 0.5, X1 - 0.5, F - 0.12, F - 0.03, 26.05, 26.13, T + "c_lamp", skip="k")
    with S.part("ceiling of the cabin", line=0.6, sun=0, cast=0) as p:
        z = 26.0
        q = lambda x0, x1, y0, y1, row, k=0.0: p.poly([(x0, y1, z - k), (x1, y1, z - k), (x1, y0, z - k), (x0, y0, z - k)], T + row)
        q(X0 + 0.18, X1 - 0.18, F, WALL, "c_roof_b"); q(43.4, 50.6, -0.5, WALL, "c_roof", 0.004)
        for x0, x1 in ((43.6, 46.3), (47.7, 50.4)):
            p.box(x0, x1, 0.35, 0.75, 25.90, 26.0, T + "c_lamp", skip="t")
    with S.part("posts of the cabin") as p:
        for x in (X0 + 0.04, X1 - 0.24):
            p.box(x, x + 0.20, F - 0.08, F + 0.12, 21.0, 26.0, T + "crane", skip="tb")
            s = 1 if x < 46 else -1
            c = x + (0.20 if s > 0 else 0.0)
            p.extrude([[(c, 26.0), (c, 25.35), (c + s * 0.65, 26.0)]], "xz", F - 0.05, F + 0.05, T + "crane")
            p.box(x - 0.06, x + 0.26, F - 0.14, F + 0.18, 21.0, 21.12, T + "crane_b", skip="b")
    with S.part("side walls of the cabin", sun=0) as p:
        for x in (X0, X1 - 0.2):
            p.box(x, x + 0.2, 1.25, WALL, 21.0, 26.0, T + "crane", skip="tb", **{"right" if x < 46 else "left": T + "c_wall"})
    S.dry(X0, X1, 26.0, F - 0.1, 3.0)
    with S.part("spout of the roof") as p:                                  # the water of the roof runs off here, not over the window
        S.spout(p, X1, 2.7, 26.75, 1, T + "crane_b")


def walls(S):
    y = WALL
    with S.part("back wall of the cabin", line=0.7, sun=0, cast=0) as p:
        for z0, z1 in ((21.0, W0), (W1, 26.0)):
            p.box(X0 + 0.2, X1 - 0.2, y, y + 0.2, z0, z1, T + "c_wall", skip="b")
        # the light of the lamp lies on the wall: bright close to it, then a hard step
        p.mark([(44.3, W1), (50.1, W1), (50.7, 26.0), (43.6, 26.0)], y, T + "c_wall_b"); p.mark([(45.7, W1), (48.7, W1), (49.2, 26.0), (45.2, 26.0)], y - 0.004, T + "c_wall_a")
        p.mark(rect(X0 + 0.2, 44.9, 21.0, 21.35), y, T + "c_wall_d"); p.mark(rect(49.3, X1 - 0.2, 21.0, 21.35), y, T + "c_wall_d")
        p.mark([(49.3, 21.35), (50.9, 21.35), (50.5, W0), (49.3, W0)], y, T + "c_wall_b")
        for x in (50.45, 51.1):
            p.wire([(x, y - 0.012, 21.36), (x, y - 0.012, W0 - 0.05)], 0.4)
        p.box(X0 + 0.2, X1 - 0.2, y - 0.16, y, W0 - 0.07, W0 + 0.03, T + "c_metal_t", bottom=T + "c_metal_d")       # the sill
    with S.part("bars of the window", line=0.7, sun=0, cast=0) as p:
        for i, x in enumerate(BARS):
            p.box(x + 0.02, x + 0.20, y - 0.03, y + 0.17, W0, W1, T + "c_bar", skip="tb", **({"right": T + "c_bar_b"} if x < 46.5 else {"left": T + "c_bar_b"}))
        p.box(X0 + 0.2, X1 - 0.2, y + 0.02, y + 0.12, 24.86, 24.94, T + "c_bar", skip="kb")
    with S.part("glass of the window", line=0, sun=0, cast=0) as p:         # long slanting glints and a few runs of rain
        r = random.Random(6)
        for a, b in zip(BARS, BARS[1:]):
            p.mark(rect(a + 0.2, b + 0.02, W0, W1), y + 0.10, T + "glass")
        for x, w in ((43.2, 0.34), (43.75, 0.10), (50.05, 0.42), (50.7, 0.12)):
            p.mark([(x, W0), (x + w, W0), (x + w + 1.0, W1), (x + 1.0, W1)], y + 0.09, T + "glass_b")
        for _ in range(26):
            x, z = r.uniform(42.3, 51.6), r.uniform(23.0, W1)
            if any(abs(x - b - 0.1) < 0.16 for b in BARS):
                continue
            h = r.uniform(0.12, 0.7)
            p.mark([(x - 0.010, z), (x + 0.010, z), (x + 0.006, z - h), (x - 0.006, z - h)], y + 0.08, T + "drop")
    with S.part("papers on the wall", line=0.45, sun=0, cast=0) as p:
        for x, z, w, h, t in ((43.55, 25.44, 0.34, 0.42, 0.03), (44.02, 25.50, 0.26, 0.36, -0.03), (49.95, 25.44, 0.30, 0.42, 0.03), (50.50, 25.42, 0.52, 0.44, 0.0)):
            p.mark([(x, z), (x + w, z + t), (x + w - t, z + h + t), (x - t, z + h)], y - 0.012, T + ("c_paper" if w < 0.5 else "c_paper_b"))
            for k in range(3):
                p.wire([(x + 0.05, y - 0.03, z + 0.1 + 0.1 * k), (x + w - 0.08, y - 0.03, z + 0.1 + 0.1 * k + t * 0.7)], 0.35)


def desk(S):
    a, b = 44.85, 49.35
    with S.part("driver's desk", line=0.8, sun=0) as p:
        p.extrude([[(1.34, 21.0), (WALL, 21.0), (WALL, 22.3), (2.05, 22.3), (1.30, 22.02), (1.30, 21.1)]], "yz", a, b, T + "c_metal")
        p.box(a - 0.05, b + 0.05, 1.24, 1.34, 21.90, 22.06, T + "c_metal_t")    # its edge catches the light
        y = 1.298
        p.mark(rect(a, b, 21.12, 21.24), y, T + "c_metal_d_q")
        for x0, x1 in ((a + 0.14, a + 1.20), (b - 1.20, b - 0.14)):
            for z0, z1 in ((21.32, 21.56), (21.61, 21.84)):
                p.mark(rect(x0, x1, z0, z1), y, T + "c_metal_b"); p.mark(rect((x0 + x1) / 2 - 0.14, (x0 + x1) / 2 + 0.14, z1 - 0.09, z1 - 0.05), y - 0.012, T + "c_metal_d_q")
        for k in range(4):
            p.mark(rect(46.35, 47.85, 21.38 + 0.12 * k, 21.44 + 0.12 * k), y, T + "c_metal_d_q")
    with S.part("on the desk", line=0.7, sun=0, cast=0) as p:
        for x0, x1 in ((45.0, 46.05), (48.62, 49.28)):                      # screens: the yard as a net of small boxes
            p.box(x0, x1, 2.02, 2.16, 22.42, 23.06, T + "c_metal_d"); p.box((x0 + x1) / 2 - 0.08, (x0 + x1) / 2 + 0.08, 2.06, 2.2, 22.28, 22.42, T + "c_metal_d", skip="tb")
            p.mark(rect(x0 + 0.05, x1 - 0.05, 22.48, 23.00), 2.02, T + "c_screen_d")
        for x, z, k in [(45.12 + 0.17 * i, 22.53 + 0.085 * j, 0) for i, n in enumerate((3, 5, 4, 2, 4)) for j in range(n)] + [(48.72 + 0.16 * i, 22.53 + 0.085 * j, 0) for i, n in enumerate((4, 2, 5)) for j in range(n)]:
            p.mark(rect(x, x + 0.12, z, z + 0.05), 2.01, T + ("c_screen" if (int(x * 100) + int(z * 1000)) % 7 == 0 else "c_screen_b"))
        # the lamp: a box with a glass on its top, on a short foot
        x, y = LAMP
        p.box(x - 0.30, x + 0.30, y - 0.22, y + 0.22, 22.42, 22.80, T + "c_metal_d", top=T + "c_lamp"); p.box(x - 0.36, x + 0.36, y - 0.27, y + 0.27, 22.74, 22.84, T + "c_metal_b", top=T + "c_lamp")
        p.box(x - 0.10, x + 0.10, y - 0.10, y + 0.10, 22.1, 22.42, T + "c_metal_d", skip="tb")
        for x, k in ((46.45, -0.05), (47.78, 0.06)):                         # two levers with round heads
            p.tube([(x, 1.55, 22.08), (x + k, 1.50, 22.44)], 0.022, T + "c_metal_d", 6); p.lathe(x + k, 1.50, [(0.03, 22.42), (0.075, 22.47), (0.075, 22.53), (0.03, 22.58)], T + "c_red", 10)
        p.lathe(48.22, 1.78, [(0.12, 22.16), (0.12, 22.62), (0.085, 22.66), (0.085, 22.80), (0.05, 22.82)], T + "c_cloth", 12, sides=[T + "c_cloth", T + "c_metal_t", T + "c_metal_t", T + "c_metal_t"])
        p.lathe(48.47, 1.52, [(0.075, 22.09), (0.085, 22.27)], T + "c_paper", 10)
    with S.part("lit glass of the lamp", line=0, sun=0, cast=0) as p:
        x, y = LAMP
        p.mark(rect(x - 0.34, x + 0.34, 22.79, 22.86), y - 0.28, T + "c_lamp")


def carps(S):
    lx, ly = LAMP
    a, b, drop = (44.70, ly, 25.62), (49.50, ly, 25.62), 0.26
    at = lambda x: a[2] - 4 * drop * ((x - a[0]) / (b[0] - a[0])) * (1 - (x - a[0]) / (b[0] - a[0]))
    with S.part("string of the carps", line=1, sun=0, cast=0) as p:
        sag(p, a, b, drop, 0.9, 16)
        for x, z in ((RED[0] - 0.50, 24.84), (RED[0] + 0.14, 24.66), (BLUE[0] - 0.06, 24.66), (BLUE[0] + 0.44, 24.72)):
            p.wire([(x, ly, at(x)), (x, ly, z)], 0.55)
        for x, y, z in (a, b):                                              # two hooks in the ceiling
            p.box(x - 0.035, x + 0.035, y - 0.03, y + 0.03, z - 0.05, 26.0, T + "c_metal_d", skip="t")
    red = {"deep": T + "red_deep", "mid": T + "red_mid", "light": T + "red_light", "line": T + "red_line"}
    blue = {"deep": T + "blue_deep", "mid": T + "blue_mid", "light": T + "blue_light", "line": T + "blue_line"}
    S.figure("paper carp, red", "stacks_koi_a_small", RED[0], ly, RED[1], RED[2], red); S.figure("paper carp, blue", "stacks_koi_b_small", BLUE[0], ly, BLUE[1], BLUE[2], blue)
    with S.part("light of the lamp", line=0, sun=0, cast=0) as p:           # two leaves of light, one to each carp
        z = 22.86
        for (cx, cz, h), wide in ((RED, 0.62), (BLUE, 0.62)):
            for k, row in ((1.0, "glow_b"), (0.62, "glow")):
                m = cz + h * 0.55
                p.mark([(lx - 0.28 * k, z), (lx + 0.28 * k, z), (cx + wide * k, m + 0.35 * k), (cx - wide * k, m + 0.35 * k)], ly + 0.05 + 0.02 * k, T + row)
    # the same light outside, in pieces one behind the other, on its way to the two giant ones
    with S.part("light on its way to the giant carps", line=0, sun=0, cast=0) as p:
        for (cx, cz, h), (gx, gz), row in ((RED, (S.koi["red"][0] - 1.5, S.koi["red"][1] + 0.62 * S.koi["red"][2]), "beam_red"), (BLUE, (S.koi["blue"][0] + 1.5, S.koi["blue"][1] + 0.62 * S.koi["blue"][2]), "beam_blue")):
            A, G = (cx, ly, cz + h * 0.55), (gx, 35.5, gz)
            at = lambda t, w: ((A[0] + (G[0] - A[0]) * t + w), A[1] + (G[1] - A[1]) * t, A[2] + (G[2] - A[2]) * t)
            dx, dz = G[0] - A[0], G[2] - A[2]
            l = math.hypot(dx, dz); nx, nz = -dz / l, dx / l
            n = 8
            for i in range(n):
                t0, t1 = 0.03 + 0.97 * i / n, 0.03 + 0.97 * (i + 1) / n
                for k, much in ((1.0, "_b"), (0.55, "")):
                    w0, w1 = (0.4 + 8.6 * t0) * k, (0.4 + 8.6 * t1) * k
                    (ax, ay, az), (bx, by, bz) = at(t0, 0), at(t1, 0)
                    q = [(ax - nx * w0, ay, az - nz * w0), (bx - nx * w1, by, bz - nz * w1), (bx + nx * w1, by, bz + nz * w1), (ax + nx * w0, ay, az + nz * w0)]
                    p.poly(q, T + row + much)


def seat(S):
    with S.part("seat of the driver", line=0.8, sun=0) as p:
        p.box(50.30, 50.86, 1.2, 1.6, 21.0, 21.14, T + "c_metal_d", skip="b"); p.box(50.48, 50.68, 1.3, 1.5, 21.14, 21.62, T + "c_metal", skip="tb")
        p.box(49.92, 51.22, 0.92, 2.0, 21.62, 21.90, T + "c_seat", top=T + "c_seat_b", skip="b")
        back = rounded(50.02, 51.12, 21.92, 23.52, 0.26, 5)
        p.extrude([back], "xz", 0.86, 1.06, T + "c_seat", side=T + "c_seat_b")
        p.mark(rounded(50.16, 50.98, 22.05, 23.36, 0.18, 4), 0.86, T + "c_seat_d_q"); p.mark(rounded(50.16, 50.74, 22.05, 23.36, 0.18, 4, "ad"), 0.85, T + "c_seat_q")
        for z in (22.48, 22.92):
            p.wire([(50.17, 0.835, z), (50.97, 0.835, z)], 0.5)
        p.extrude([rounded(50.24, 50.90, 23.60, 23.98, 0.13, 4)], "xz", 0.90, 1.06, T + "c_seat", side=T + "c_seat_b"); p.box(50.48, 50.66, 0.95, 1.02, 23.5, 23.62, T + "c_metal_d", skip="tb")
        for x in (49.80, 51.14):
            p.box(x, x + 0.20, 1.0, 1.9, 22.26, 22.36, T + "c_metal_d", top=T + "c_metal_t"); p.box(x + 0.05, x + 0.14, 1.1, 1.2, 21.8, 22.26, T + "c_metal_d", skip="tb")


def corner(S):
    """Left of the desk: a cupboard with a kettle, a coat on a hook, a pair of boots."""
    with S.part("cupboard in the cabin", line=0.8, sun=0) as p:
        p.box(42.85, 44.45, 1.55, WALL, 21.1, 22.10, T + "c_wood", top=T + "c_wood_b"); p.box(42.80, 44.50, 1.50, WALL, 22.10, 22.18, T + "c_wood_b", bottom=T + "c_wood_d")
        p.mark(rect(42.85, 44.45, 21.98, 22.10), 1.55, T + "c_wood_d_q")
        for x0, x1 in ((42.93, 43.61), (43.69, 44.37)):
            p.mark(rect(x0, x1, 21.18, 21.92), 1.55, T + "c_wood_b_q"); p.mark(rect(x0 + 0.07, x1 - 0.07, 21.25, 21.85), 1.545, T + "c_wood_q")
        p.mark(rect(43.50, 43.56, 21.55, 21.70), 1.53, T + "c_metal_d_q"); p.mark(rect(43.74, 43.80, 21.55, 21.70), 1.53, T + "c_metal_d_q")
    with S.part("on the cupboard", line=0.75, sun=0, cast=0) as p:
        x = 43.95
        p.box(x - 0.30, x + 0.30, 1.75, 2.2, 22.18, 22.30, T + "c_metal_d", skip="b"); p.mark(rect(x - 0.16, x + 0.16, 22.20, 22.25), 1.74, T + "c_warm")
        p.lathe(x, 1.98, [(0.20, 22.31), (0.24, 22.40), (0.21, 22.56), (0.10, 22.66), (0.04, 22.68), (0.05, 22.74)], T + "c_metal_t", 14, sides=[T + "c_metal_b", T + "c_metal_t", T + "c_metal_t", T + "c_metal_b", T + "c_metal_d"])
        p.tube(bend([(x + 0.20, 1.98, 22.42), (x + 0.34, 1.98, 22.50), (x + 0.36, 1.98, 22.62)], 0.05, 3), 0.028, T + "c_metal_b", 6); p.tube(bend([(x - 0.17, 1.98, 22.58), (x - 0.18, 1.98, 22.86), (x + 0.16, 1.98, 22.86), (x + 0.15, 1.98, 22.62)], 0.08, 3), 0.018, T + "c_metal_d", 6)
        p.lathe(43.25, 1.95, [(0.13, 22.18), (0.17, 22.44)], T + "c_seat_b", 12)
        r = random.Random(4)
        for i in range(11):                                                 # a plant with long leaves
            a = math.radians(18 + 144 * i / 10 + r.uniform(-6, 6)); l = r.uniform(0.42, 0.78)
            q = lambda u, v: (43.25 + math.cos(a) * l * u - math.sin(a) * v, 22.42 + math.sin(a) * l * u + math.cos(a) * v - 0.30 * l * u * u)
            p.mark([q(0, 0), q(0.4, -0.05), q(0.75, -0.045), q(1.05, 0), q(0.75, 0.045), q(0.4, 0.05)], 1.90 + 0.004 * i, T + ("c_green" if i % 3 else "c_green_b"))
    with S.part("coat of the driver", line=0.8, sun=0, cast=0) as p:
        y, x, z = 1.18, 42.78, 25.06                                        # oilskin with a hood; it hangs on a hook by its neck
        at = lambda L: [(x + u, z + v) for u, v in L]
        sleeve = [(-0.30, -0.42), (-0.46, -0.62), (-0.52, -1.10), (-0.50, -1.52), (-0.34, -1.54), (-0.30, -1.10), (-0.24, -0.70)]
        body = [(-0.13, -0.24), (-0.32, -0.40), (-0.36, -1.20), (-0.40, -2.02), (-0.18, -2.10), (0.02, -2.05), (0.22, -2.11), (0.42, -2.00), (0.37, -1.20), (0.32, -0.40), (0.13, -0.24)]
        hood = [(-0.15, -0.26), (-0.20, -0.06), (-0.12, 0.12), (0.02, 0.18), (0.15, 0.10), (0.20, -0.06), (0.15, -0.26), (0.0, -0.36)]
        for k, L in enumerate((sleeve, [(-u, v) for u, v in sleeve], body, hood)):
            p.mark(at(L), y - 0.012 * k, T + "c_coat")
        p.mark(at([(-0.10, -0.24), (-0.13, -0.06), (-0.06, 0.05), (0.03, 0.08), (0.11, 0.02), (0.13, -0.08), (0.10, -0.24), (0.0, -0.30)]), y - 0.044, T + "c_coat_b_q")
        p.mark(at([(0.14, -0.40), (0.32, -0.42), (0.37, -1.20), (0.42, -2.00), (0.24, -2.10), (0.20, -1.2)]), y - 0.030, T + "c_coat_b_q"); p.mark(at([(0.30, -0.44), (0.42, -0.60), (0.40, -1.10), (0.36, -1.52), (0.34, -1.54), (0.31, -1.0)]), y - 0.018, T + "c_coat_b_q")
        p.wire([(x + u, y - 0.05, z + v) for u, v in ((0.0, -0.34), (0.01, -1.0), (0.02, -2.04))], 0.6)
        for v in (-0.62, -0.98, -1.34):
            p.box(x + 0.035, x + 0.085, y - 0.06, y - 0.03, z + v, z + v + 0.05, T + "c_metal_d", skip="k")
        p.wire([(x, y - 0.03, z + 0.16), (x, y - 0.03, z + 0.36)], 0.8)
    with S.part("boots by the door", line=0.7, sun=0, cast=0) as p:
        for x in (42.62, 42.98):
            p.extrude([[(x - 0.09, 21.0), (x + 0.26, 21.0), (x + 0.25, 21.12), (x + 0.10, 21.18), (x + 0.09, 21.52), (x - 0.09, 21.52)]], "xz", 1.0 + (x - 42.6) * 0.3, 1.16 + (x - 42.6) * 0.3, T + "c_cloth_b", side=T + "c_cloth")


def floor(S):
    z = 21.006
    with S.part("floor of the cabin", floor=1, sun=0, line=0.6) as p:
        p.poly([(X0, F + 0.06, z), (X1, F + 0.06, z), (X1, WALL, z), (X0, WALL, z)], T + "c_floor")
    with S.part("marks on the floor of the cabin", floor=1, sun=0, cast=0) as p:
        for x in (43.9, 45.9, 48.0, 50.1):
            p.wire([(x, F + 0.08, z + 0.004), (x, WALL, z + 0.004)], 0.4)
        p.wire([(X0 + 0.1, 0.55, z + 0.004), (X1 - 0.1, 0.55, z + 0.004)], 0.35)
        for y in (F + 0.42, F + 0.72):                                      # a tread plate: rows of short strokes
            for i in range(30):
                x = 42.3 + 0.325 * i + (0.16 if y > F + 0.5 else 0)
                p.poly([(x, y, z + 0.004), (x + 0.12, y + 0.05, z + 0.004), (x + 0.13, y + 0.09, z + 0.004), (x + 0.01, y + 0.04, z + 0.004)], T + "c_tread")
    with S.part("light on the floor of the cabin", floor=1, line=0, sun=0, cast=0) as p:
        r = random.Random(9)
        torn(p, r, 47.1, 1.05, z + 0.012, T + "on_warm", eye=EYE); torn(p, r, 47.1, 0.55, z + 0.014, T + "on_warm", eye=EYE)
        torn(p, r, 45.0, 0.30, z + 0.012, T + "on_warm", eye=EYE, gaps=0.3); torn(p, r, 49.6, 0.34, z + 0.012, T + "on_warm", eye=EYE, gaps=0.3)


def top(S):
    """What stands on the roof."""
    with S.part("cooler on the roof") as p:
        p.box(43.0, 45.1, 0.5, 2.3, 27.12, 28.05, T + "plate_b"); p.box(42.95, 45.15, 0.45, 2.35, 28.05, 28.15, T + "crane_b")
        for x in (43.2, 44.7):
            p.box(x, x + 0.2, 0.6, 2.2, 27.0, 27.12, T + "dark", skip="tb")
        for i in range(5):
            p.box(43.15, 44.35, 0.44, 0.5, 27.24 + 0.15 * i, 27.32 + 0.15 * i, T + "dark", skip="k")
        p.wire([(44.5, 0.49, 27.14), (44.5, 0.49, 28.04)], 0.5)
        p.tube(bend([(45.1, 1.4, 27.4), (45.6, 1.4, 27.4), (45.6, 1.4, 27.02)], 0.2, 4), 0.07, T + "plate", 8)
    with S.part("aerial on the roof") as p:
        p.cyl((50.9, 1.5, 27.0), (50.9, 1.5, 29.2), 0.035, T + "dark", 8, r2=0.02); p.box(50.72, 51.08, 1.3, 1.7, 27.0, 27.14, T + "plate")
        for z, w in ((28.95, 0.26), (28.65, 0.38), (28.35, 0.50)):
            p.box(50.9 - w, 50.9 + w, 1.48, 1.52, z, z + 0.035, T + "dark")
        for x, s in ((49.7, -1), (50.1, 1)):                                 # two horns for calling out
            p.cyl((x, 0.9, 27.42), (x + s * 0.42, 0.75, 27.50), 0.06, T + "plate_b", 12, r2=0.20)
        p.box(49.84, 49.96, 0.85, 0.97, 27.0, 27.48, T + "dark")


def outside(S):
    """The platform in front of both doors."""
    with S.part("railing of the platform", floor=1, clean=1) as p:
        p.railing(39.2, 41.7, 2.15, 21, T + "rail", h=1.25, step=1.25); p.railing(52.4, 53.9, 2.15, 21, T + "rail", h=1.25, step=1.5)
    with S.part("lamps beside the doors", line=0.6, sun=0, cast=0) as p:
        for x, s in ((41.98, -1), (52.02, 1)):
            a, b = sorted((x + s * 0.06, x + s * 0.20)); u, v = sorted((x, x + s * 0.24))      # a strip of light in a dark housing with a little roof
            p.box(a, b, 1.55, 1.95, 24.0, 24.9, T + "c_lamp"); p.box(a, b, 1.545, 1.955, 24.0, 24.22, T + "c_dim", skip="b")
            for z0, z1 in ((23.92, 24.0), (24.9, 24.99)):
                p.box(u, v, 1.48, 2.02, z0, z1, T + "dark")
            k, l = sorted((x + s * 0.20, x + s * 0.25)); p.box(k, l, 1.50, 2.0, 24.0, 24.9, T + "dark", skip="tb"); k, l = sorted((x, x + s * 0.06)); p.box(k, l, 1.50, 2.0, 24.0, 24.9, T + "dark", skip="tb")
    with S.part("light on the platform", floor=1, line=0, sun=0, cast=0) as p:
        r = random.Random(12)
        for x in (41.3, 52.8):
            torn(p, r, x, 0.42, 21.016, T + "on_warm", eye=EYE); torn(p, r, x, 0.2, 21.018, T + "on_hot", eye=EYE, gaps=0.25)
        for x, row in ((40.35, "on_red"), (53.45, "on_blue")):                  # and what the wet steel shows of the two outside
            torn(p, r, x, 0.62 if x < 50 else 0.34, 21.012, T + row, eye=EYE, n=15, gaps=0.16)
    with S.part("things on the platform") as p:
        p.lathe(39.9, 1.75, [(0.30, 21.0), (0.36, 21.5), (0.33, 21.5)], T + "ochre", 14)
        for x in (53.0, 53.42):
            p.lathe(x, 1.8, [(0.17, 21.0), (0.17, 21.85), (0.08, 22.0), (0.05, 22.12)], T + ("petrol" if x > 53.2 else "wine"), 12)
    with S.part("leaves on the platform", line=0.8) as p:
        r = random.Random(2)
        for i in range(13):
            a = math.radians(14 + 152 * i / 12 + r.uniform(-6, 6)); l = r.uniform(0.7, 1.15)
            q = lambda u, v: (39.9 + math.cos(a) * l * u - math.sin(a) * v, 21.5 + math.sin(a) * l * u + math.cos(a) * v - 0.30 * l * u * u)
            p.mark([q(0, 0), q(0.4, -0.07), q(0.75, -0.06), q(1.05, 0), q(0.75, 0.06), q(0.4, 0.07)], 1.70 + 0.004 * i, T + ("leaf" if i % 3 else "leaf_b"))
    with S.part("light of the carps on the cabin", line=0, sun=0, cast=0) as p:          # edges to the left are coral, those to the right cyan
        r = random.Random(31)
        lit_edge(p, r, X0 + 0.04, F - 0.085, 0.055, 21.15, 25.95, T + "edge_red"); lit_edge(p, r, X1 - 0.04, F - 0.085, -0.055, 21.15, 25.95, T + "edge_blue")
        lit_line(p, r, X0 + 0.05, 45.5, F - 0.31, 26.80, 0.05, T + "edge_red", 0.12); lit_line(p, r, 48.4, X1 - 0.05, F - 0.31, 26.80, 0.05, T + "edge_blue", 0.12)
        lit_edge(p, r, 42.99, 0.49, 0.06, 27.14, 28.04, T + "edge_red", 0.05)
