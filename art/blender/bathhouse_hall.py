"""The bath hall: the great pool, the mountain at sunset on tiles, and in the steam before it the tiger, because a cat sits in a wooden tub before a lamp."""
import math
import random

from bathhouse_kit import B, O, crack, damp, flat, glow, grid, missing, moss, put, runs
from place_kit import circle, rect

BACK = 8.6                                                                  # how deep in the picture the wall with the mountain stands
WATER = -0.76
EDGE = 1.9                                                                  # behind this depth the pool has upright edges instead of slopes
M0, M1, F0, F1 = 44.0, 73.4, 3.12, 9.28                                     # the picture on the wall


def mural(S):
    r = random.Random(4)
    L = lambda k: 0.004 + 0.003 * k
    with S.part("mountain on tiles", sun=0, cast=0, line=0.6) as p:
        y = BACK - 0.04
        m = lambda pts, mat, k: p.mark([(min(max(u, M0), M1), min(max(v, F0), F1)) for u, v in pts], y, B + mat, L(k))
        p.mark(rect(M0, M1, F0, F1), y, B + "m_a", L(0))
        w = lambda z, a, f, s: [(M0 + (M1 - M0) * i / 40, z + a * math.sin(f * i / 40 * math.tau + s) + 0.4 * a * math.sin(2.7 * f * i / 40 * math.tau + s)) for i in range(41)]
        for k, (z, c) in enumerate(((8.45, "m_b"), (7.72, "m_c"), (7.05, "m_d"), (6.42, "m_e"), (5.82, "m_f"))):
            m(w(z, 0.10, 1.6, k * 1.7) + [(M1, F0), (M0, F0)], c, k + 1)
        m(circle(51.6, 6.02, 1.12, 44), "m_f", 6); m(circle(51.6, 6.02, 0.86, 44), "m_sun", 7)
        for x0, x1, z, h, c in ((45.0, 50.2, 7.48, 0.15, "m_cloud"), (46.8, 53.8, 7.16, 0.12, "m_cloud"), (44.3, 47.4, 6.64, 0.10, "m_cloud"), (66.2, 72.6, 7.62, 0.17, "m_cloud"), (68.0, 73.2, 7.22, 0.11, "m_cloud"), (52.6, 56.6, 8.62, 0.10, "m_cloud_b"), (65.0, 70.4, 8.7, 0.12, "m_cloud_b"), (45.4, 49.2, 8.3, 0.10, "m_cloud_b"), (50.2, 55.0, 6.36, 0.08, "m_cloud"), (49.6, 53.4, 5.72, 0.07, "m_cloud_b")):
            m([(x0, z), (x0 + 0.5, z + h * 0.7), (x0 + (x1 - x0) * 0.42, z + h), (x0 + (x1 - x0) * 0.62, z + h * 0.45), (x1 - 0.5, z + h * 0.62), (x1, z + 0.02), (x1 - 0.9, z - h * 0.35), (x0 + (x1 - x0) * 0.5, z - h * 0.2), (x0 + 0.8, z - h * 0.4)], c, 8)
        m([(M0, 5.0), (M0, 5.42), (45.6, 5.66), (47.2, 5.35), (48.9, 5.74), (50.4, 5.42), (52.6, 5.6), (55, 5.2), (64, 5.1), (66.5, 5.5), (68.4, 5.85), (70.2, 5.5), (71.8, 5.72), (M1, 5.46), (M1, 5.0)], "m_far", 9)
        # the mountain has two heads with a deep notch between them: it is of this town and of no other
        left = [(47.2, 4.7), (50.4, 5.1), (52.6, 5.7), (53.8, 6.0), (54.6, 6.7), (55.6, 6.95), (56.6, 7.8), (57.3, 8.1), (57.9, 8.85)]
        crown = [(58.35, 9.05), (58.8, 8.72), (59.3, 8.2), (59.75, 7.92), (60.2, 8.12), (60.8, 8.62), (61.25, 8.7)]
        right = [(61.9, 8.1), (62.7, 7.55), (63.5, 7.3), (64.6, 6.55), (65.8, 6.2), (67.2, 5.6), (69.6, 5.15), (72.4, 4.7)]
        m(left + crown + right, "m_mount", 10)
        m(left + [(58.35, 9.05), (58.2, 8.3), (58.6, 7.6), (57.9, 7.0), (58.3, 6.2), (57.3, 5.6), (57.4, 5.0), (56.6, 4.7)], "m_mount_l", 11)
        m([(59.75, 7.92), (60.2, 8.12), (60.8, 8.62), (61.25, 8.7), (61.0, 8.0), (61.4, 7.3), (60.7, 6.6), (61.0, 5.9), (60.0, 5.5), (59.9, 6.4), (59.4, 7.2)], "m_mount_l", 11)
        m([(61.25, 8.7)] + right + [(63.2, 4.7), (62.2, 5.2), (62.4, 5.7), (61.5, 6.4), (61.9, 7.1), (61.6, 7.9)], "m_mount_d", 12)
        m([(56.6, 7.8), (57.3, 8.1), (57.9, 8.85), (58.35, 9.05), (58.8, 8.72), (59.3, 8.2), (59.0, 7.9), (58.85, 8.1), (58.6, 7.3), (58.3, 7.9), (58.0, 7.0), (57.6, 7.7), (57.3, 7.25), (57.0, 7.65)], "m_snow", 13)
        m([(58.35, 9.05), (58.8, 8.72), (59.3, 8.2), (59.0, 7.9), (58.85, 8.1), (58.6, 7.3), (58.45, 7.6), (58.2, 8.3)], "m_snow_s", 14)
        m([(60.2, 8.12), (60.8, 8.62), (61.25, 8.7), (61.9, 8.1), (62.7, 7.55), (62.3, 7.5), (62.0, 7.75), (61.8, 7.0), (61.5, 7.6), (61.2, 6.9), (60.9, 7.6), (60.6, 7.4), (60.4, 7.8)], "m_snow", 13)
        m([(61.25, 8.7), (61.9, 8.1), (62.7, 7.55), (62.3, 7.5), (62.0, 7.75), (61.8, 7.0), (61.5, 7.6), (61.35, 7.9)], "m_snow_s", 14)
        # hills, the lake, the way of the sun on it
        m([(M0, 4.3), (M0, 5.02), (45.8, 5.2), (47.6, 4.98), (49.8, 4.72), (52.8, 4.62), (56.5, 4.86), (59.6, 4.98), (62.8, 4.76), (66.0, 4.98), (69.6, 5.22), (M1, 5.0), (M1, 4.3)], "m_hill", 15)
        m([(M0, 3.1), (M0, 4.42), (73.4, 4.42), (73.4, 3.1)], "m_lake", 16)
        for a, b, z, h, c in ((49.0, 54.6, 4.28, 0.05, "m_lake_b"), (50.2, 53.4, 4.12, 0.06, "m_lake_b"), (49.6, 54.0, 3.92, 0.07, "m_lake_b"), (50.6, 52.9, 3.72, 0.07, "m_lake_b"), (49.2, 53.9, 3.48, 0.09, "m_lake_b"), (55.5, 64.0, 4.24, 0.06, "m_lake_d"), (56.8, 62.4, 4.05, 0.07, "m_lake_d"), (55.8, 64.6, 3.82, 0.08, "m_lake_d"), (57.6, 61.6, 3.58, 0.08, "m_lake_d"), (66.0, 70.0, 4.0, 0.06, "m_lake_d"), (55.0, 60.0, 3.3, 0.08, "m_lake_b")):
            m([(a, z), (a + 0.4, z + h), (b - 0.6, z + h * 0.8), (b, z), (b - 0.5, z - h), (a + 0.7, z - h * 0.8)], c, 17)
        m([(M0, 4.34), (47.0, 4.52), (50.6, 4.42), (50.4, 4.36), (M0, 4.24)], "m_hill_b", 18); m([(61.0, 4.36), (64.6, 4.56), (68.0, 4.44), (M1, 4.62), (M1, 4.24), (61.4, 4.32)], "m_hill_b", 18)
        m([(64.55, 3.62), (65.95, 3.62), (65.7, 3.42), (64.8, 3.42)], "m_boat", 19); m([(65.2, 3.68), (65.26, 4.56), (65.95, 3.76)], "m_sail", 19); m([(65.14, 3.68), (65.18, 4.36), (64.74, 3.76)], "m_sail", 19)
        # pines on both sides: a stem that leans, flat clouds of needles
        for x, z, k, s in ((45.2, 3.12, 1.0, 1), (46.4, 3.12, 0.66, 1), (72.0, 3.12, 1.18, -1), (70.6, 3.12, 0.72, -1)):
            m([(x - 0.13 * k, z), (x + 0.15 * k, z), (x + s * 0.28 * k, z + 1.3 * k), (x + s * 0.10 * k, z + 2.6 * k), (x, z + 2.6 * k), (x + s * 0.12 * k, z + 1.3 * k)], "m_pine", 20)
            for u, v, a in ((-0.35, 1.0, 0.8), (0.75, 1.35, 0.95), (-0.45, 1.8, 0.9), (0.55, 2.15, 0.8), (0.05, 2.7, 0.75)):
                q = [(-1, 0), (-0.8, 0.2), (-0.45, 0.2), (-0.3, 0.42), (0.1, 0.36), (0.3, 0.5), (0.62, 0.28), (0.86, 0.24), (1, 0), (0.5, -0.12), (0, -0.04), (-0.5, -0.13)]
                m([(x + s * u * k + a * k * c * 0.8, z + v * k + d * 0.62 * k) for c, d in q], "m_pine", 21); m([(x + s * u * k + a * k * c * 0.62 - 0.05, z + v * k + 0.05 + d * 0.42 * k) for c, d in q[:9]], "m_pine_b", 22)
        m([(M0, 3.12), (M0, 3.42), (46.0, 3.52), (48.4, 3.30), (49.6, 3.12)], "m_shore", 23); m([(67.8, 3.12), (69.4, 3.34), (71.6, 3.56), (M1, 3.48), (M1, 3.12)], "m_shore", 23)
        for x, z, n in ((47.4, 8.68, 1), (71.3, 8.06, 2), (69.44, 4.34, 1), (52.7, 9.0, 1)):      # tiles that have fallen off
            s = 0.62; a, b = M0 + s * round((x - M0) / s), F0 + s * round((z - F0) / s)
            for i in range(n):
                p.mark(rect(a + 0.02 + s * i, a + s * (i + 1) - 0.02, max(F0, b + 0.02), min(F1, b + s - 0.02)), y, B + "tile_off", L(25))
        runs(p, r, 67.5, 73, F1, y - L(26), B + "m_a", 4, 1.0, 0.10); runs(p, r, 44.2, 46.4, F1, y - L(26), B + "m_a", 3, 0.9, 0.10)
        s = 0.62; x = M0 + s
        while x < M1 - 0.1:
            p.wire([(x, y - 0.10, F0), (x, y - 0.10, F1)], 0.20); x += s
        for i in range(1, 10):
            p.wire([(M0, y - 0.10, F0 + s * i), (M1, y - 0.10, F0 + s * i)], 0.20)
    with S.part("picture, shade and shine", sun=0, cast=0, line=0) as p:     # the shadow of the beam over it, and two streaks of light on the glaze
        y = BACK - 0.16; p.mark(rect(M0, M1, 8.98, F1), y, B + "shade")
        for a, w, k in ((55.4, 1.5, 3.1), (57.5, 0.45, 3.1), (68.2, 1.1, 3.1)):
            p.mark([(a - k, F0), (a - k + w, F0), (a + w, F1), (a, F1)], y - 0.01, B + "shine")
    with S.part("frame of the picture", sun=0, cast=0) as p:
        for a, b, c, d in ((M0 - 0.22, M1 + 0.22, F1, F1 + 0.22), (M0 - 0.22, M1 + 0.22, F0 - 0.2, F0), (M0 - 0.22, M0, F0, F1), (M1, M1 + 0.22, F0, F1)):
            p.box(a, b, BACK - 0.14, BACK, c, d, B + "wood", bottom=B + "beam", skip="k")


def walls(S):
    r = random.Random(5); y = BACK
    with S.part("hall, back wall", sun=0, cast=0) as p:
        p.box(35, 78, y, y + 0.4, -3.2, 11, B + "tile", skip="klrtb")
        p.mark(rect(46.9, 78, -1.2, 1.55), y, B + "tile_g", 0.004); p.mark(rect(35, 46.9, 0, 1.55), y, B + "tile_g", 0.004)
        for z in (1.55, 1.72):
            p.mark(rect(35, 78, z, z + 0.07), y, B + "tile_e", 0.006)
        for _ in range(60):
            s = 0.62; a, b = s * (57 + r.randrange(69)), r.choice((0.0, 0.62)); p.mark(rect(a, min(a + s, 78), b, b + s), y, B + "tile_gb", 0.007)
        for _ in range(26):
            a, b = r.choice([s * i for i in range(57, 70)] + [s * i for i in range(119, 125)]), 1.86 + s * r.randrange(13); p.mark(rect(a, min(a + s, 78), b, b + s), y, B + r.choice(("tile_c", "tile_e", "tile_c")), 0.007)
        grid(p, 35, 78, -0.62, 1.55, y - 0.012, 0.62, 0.26); grid(p, 35, 43.8, 1.86, 9.4, y - 0.012, 0.62, 0.22); grid(p, 73.6, 78, 1.86, 9.4, y - 0.012, 0.62, 0.22)
        runs(p, r, 35, 43.6, 9.4, y - 0.010, B + "tile_low", 16, 2.6, 0.16); runs(p, r, 73.8, 78, 9.4, y - 0.010, B + "tile_low", 8, 2.2, 0.14)
        for x, z, n in ((38.0, 5.8, 5), (42.0, 3.9, 3), (36.5, 8.2, 2), (76.2, 6.8, 4)):      # whole tiles that have come down
            missing(p, r, x, z, n, y - 0.010, 43.4 if x < 50 else 78)
        for x, z, k in ((38.6, 8.8, 2.2), (42.6, 7.4, 2.8), (36.2, 4.0, 1.6)):
            crack(p, r, x, z, y - 0.014, k, 0.4)
    with S.part("hall, back wall, under the picture", sun=0, cast=0) as p:  # dark tiles up to the ledge, so that the light in the steam stands before something dark
        p.mark(rect(43.54, 73.46, -1.2, 2.42), y - 0.02, B + "tile_g"); p.mark(rect(43.54, 73.46, 2.42, 2.52), y - 0.02, B + "tile_e")
        for _ in range(64):
            a = 0.62 * (71 + r.randrange(47)); b = r.choice((0.0, 0.62, 1.24, 1.86, 1.86)); p.mark(rect(a, min(a + 0.62, 73.46), b, min(2.42, b + 0.62)), y - 0.02, B + "tile_gb", 0.008)
        grid(p, 43.54, 73.46, -0.62, 2.42, y - 0.035, 0.62, 0.26); p.mark(rect(43.54, 73.46, 2.52, 2.70), y - 0.02, B + "tile_low", 0.008)
        damp(p, r, 47, 67, WATER, 0.32, y - 0.036, B + "kerb_p"); moss(p, r, 47.2, 66.8, WATER + 0.02, y - 0.04, 22, 0.16)
    with S.part("limbs on hooks", sun=0, cast=0, line=0.8) as p:            # what she has ready: two arms, a hand, a leg
        d = y - 0.16
        for x, kind in ((67.7, 0), (68.6, 1), (69.4, 0), (75.0, 0), (76.0, 1), (76.9, 0)):
            z = 2.36 if x < 74 else 3.7; p.box(x - 0.03, x + 0.03, y - 0.2, y, z, z + 0.1, B + "brass", skip="k")
            if kind:
                p.tube([(x, d, z), (x + 0.04, d, z - 0.62)], 0.11, B + "steel", 9, r2=0.08); p.tube([(x + 0.04, d, z - 0.62), (x - 0.02, d, z - 1.12)], 0.085, B + "red", 9, r2=0.06); p.box(x - 0.24, x + 0.06, d - 0.06, d + 0.06, z - 1.22, z - 1.12, B + "boiler_e")
            else:
                p.tube([(x, d, z), (x + 0.03, d, z - 0.42)], 0.085, B + "steel", 9, r2=0.07); p.tube([(x + 0.03, d, z - 0.42), (x - 0.05, d, z - 0.84)], 0.07, B + "steel", 9, r2=0.05); [p.tube([(x - 0.05 + u, d, z - 0.84), (x - 0.06 + 1.5 * u, d, z - 1.06)], 0.016, B + "boiler_e", 5) for u in (-0.04, 0.0, 0.04)]
            p.box(x - 0.10, x + 0.10, d - 0.09, d + 0.09, z - 0.03, z + 0.03, B + "brass")
    with S.part("ledge under the picture", sun=0, cast=0) as p:
        p.box(43.4, 74.0, y - 0.5, y, 2.70, 2.86, B + "wood", bottom=B + "beam", skip="k")
        for i in range(8):
            x = 45.6 + 3.8 * i; p.box(x - 0.07, x + 0.07, y - 0.45, y, 2.42, 2.70, B + "post", skip="kt")
    with S.part("clerestory", sun=0, cast=0, line=0.8) as p:                # a long window under the roof: outside it is dusk
        p.box(35, 78, y - 0.05, y, 9.46, 10.98, B + "post", skip="klr"); p.mark(rect(35, 78, 9.62, 9.68), y - 0.05, B + "wood_p"); x = 35.4
        while x < 77.5:
            p.mark(rect(x, x + 1.28, 9.84, 10.6), y - 0.05, B + r.choice(("dusk", "dusk", "dusk_b", "dusk_c"))); p.mark(rect(x + 0.61, x + 0.67, 9.84, 10.6), y - 0.052, B + "post"); x += 1.42


def roof_inside(S):
    y = BACK
    with S.part("hall, ceiling", sun=0, cast=0, line=0.7) as p:
        for a, b in ((35, 70), (74, 78.6)):
            p.poly([(a, -1.5, 10.98), (a, y, 10.98), (b, y, 10.98), (b, -1.5, 10.98)], B + "ceil")
        for i in range(10):
            x = 37.0 + 4.25 * i
            if not 69.4 < x + 0.2 < 74.4:
                p.box(x, x + 0.42, -1.4, y, 10.30, 10.98, B + "beam", skip="kt")
        for d in (6.9, 2.6):
            p.box(35, 78, d, d + 0.34, 9.98, 10.34, B + "beam", skip="klr"); p.mark(rect(35, 78, 9.99, 10.03), d, B + "beam_e")
        for x in (43.3, 73.7):                                              # the posts left and right of the picture
            p.box(x - 0.24, x + 0.24, y - 0.42, y, -0.2, 9.98, B + "post", skip="ktb"); p.mark(rect(x - 0.20, x - 0.14, 0, 9.9), y - 0.42, B + "wood_p")
            for s in (-1, 1):
                p.extrude([(x + s * 0.24, 8.75), (x + s * 1.35, 9.98), (x + s * 1.02, 9.98), (x + s * 0.24, 9.12)], "xz", y - 0.36, y - 0.14, B + "post", back=False)
        p.box(34.6, 35.0, -1.44, y, -3, 10.98, B + "wall_e", skip="klt"); p.box(35.0, 35.04, -1.44, y, -3, 1.6, B + "tile_g", skip="klb")
        for z in [0.62 * i for i in range(-4, 16)]:
            p.wire([(35.05 if z < 1.6 else 35.01, -1.4, z), (35.05 if z < 1.6 else 35.01, y, z)], 0.24)
        p.box(77.9, 78.3, 0.45, y, 0, 10.98, B + "wall_e", front=B + "tile", skip="kt"); p.box(77.86, 77.9, 0.45, y, 0, 1.6, B + "tile_g", skip="kt"); p.box(77.9, 78.64, 0.43, 0.47, 0, 10.98, B + "tile", skip="krt"); p.mark(rect(77.9, 78.64, 0, 1.55), 0.43, B + "tile_g"); grid(p, 77.9, 78.64, 0.62, 10.6, 0.43, 0.62, 0.22)
        for z in [0.62 * i for i in range(1, 16)]:
            p.wire([(77.85 if z < 1.6 else 77.89, 0.46, z), (77.85 if z < 1.6 else 77.89, y, z)], 0.24)
    with S.part("side wall on the right, things on it", sun=0, cast=0, line=0.8) as p:
        x = 77.88; to = (-1, 0, 0); side = lambda a, b, c, d, mat, k=0: put(p, [(x - 0.015 * k, a, c), (x - 0.015 * k, b, c), (x - 0.015 * k, b, d), (x - 0.015 * k, a, d)], B + mat, to); q = random.Random(12)
        for _ in range(26):
            a, c = 0.66 + 0.62 * q.randrange(12), 1.86 + 0.62 * q.randrange(13); side(a, a + 0.6, c, c + 0.6, q.choice(("tile_c", "tile_low", "tile_off")), 1)
        side(3.1, 5.5, 3.1, 5.9, "post", 2); side(3.25, 5.35, 3.25, 5.75, "tw_mid", 3)                # a picture of the house: a tub, steam over it
        for a, h in ((3.85, 0.75), (4.3, 1.0), (4.75, 0.75)):
            m = [(a + 0.13 * math.sin(math.tau * i / 8), 4.45 + h * i / 8, 0.02 + 0.07 * math.sin(math.pi * (i + 0.5) / 9)) for i in range(9)]; [put(p, [(x - 0.06, u - k, v), (x - 0.06, u + k, v), (x - 0.06, c + e, d), (x - 0.06, c - e, d)], B + "cloth_b", to) for (u, v, k), (c, d, e) in zip(m, m[1:])]
        side(3.55, 5.05, 4.0, 4.28, "cloth_b", 4); side(3.75, 4.85, 3.78, 4.0, "cloth_b", 4)
        p.box(77.55, 77.62, 0.2, 7.9, 2.34, 2.42, B + "brass")
        for a, w, h, m in ((0.5, 0.7, 1.0, "tw_mid"), (1.5, 0.6, 1.25, "cloth_b"), (6.0, 0.8, 1.1, "tw_mid"), (7.1, 0.5, 0.9, "cloth_b")):      # towels on a rail
            put(p, [(77.52, a, 2.40 - h), (77.52, a + w, 2.40 - h), (77.52, a + w, 2.44), (77.52, a, 2.44)], B + m, to); put(p, [(77.50, a, 2.52 - h), (77.50, a + w, 2.52 - h), (77.50, a + w, 2.60 - h), (77.50, a, 2.60 - h)], B + ("tw_deep" if m == "tw_mid" else "tw_mid"), to)
        for a in (2.6, 5.9):
            p.cyl((77.66, a, 1.7), (77.66, a, 10.6), 0.10, O + "pipe", 10); [p.cyl((77.66, a, z), (77.66, a, z + 0.10), 0.15, O + "pipe", 10) for z in (3.9, 7.2)]
    with S.part("lamps of the hall", sun=0, cast=0, line=0.85) as p:
        for x, z, d in LAMPS:
            p.box(x - 0.014, x + 0.014, d, d + 0.03, z + 0.4, 10.98, B + "beam", skip="kt")
            p.lathe(x, d, [(0.52, z), (0.50, z + 0.05), (0.30, z + 0.24), (0.10, z + 0.34), (0.08, z + 0.5)], B + "enamel", 20, caps=False)
            p.extrude([(x + 0.15 * math.cos(math.tau * i / 16), z - 0.03 + 0.15 * math.sin(math.tau * i / 16)) for i in range(16)], "xz", d - 0.05, d + 0.02, O + "tube", back=False)
    with S.part("light of the lamps", sun=0, cast=0, line=0) as p:
        for x, z, d in LAMPS:
            glow(p, x, z - 0.1, d - 0.6, 2.1, 1.7, O + "glow_hot", 9)
            p.mark([(x - 0.45, z - 0.02), (x + 0.45, z - 0.02), (x + 2.2, z - 5.2), (x - 2.2, z - 5.2)], d - 0.65, B + "beam_w")
    with S.part("bulbs under the picture", sun=0, cast=0, line=0.7) as p:
        for i in range(9):
            x = 45.4 + 3.3 * i; p.box(x - 0.10, x + 0.10, y - 0.42, y - 0.30, 2.86, 2.95, B + "post"); p.mark(circle(x, 3.04, 0.10, 12), y - 0.43, O + "tube")
    with S.part("light of the bulbs", sun=0, cast=0, line=0) as p:
        for i in range(9):
            glow(p, 45.4 + 3.3 * i, 3.35, y - 0.2, 1.5, 0.95, O + "glow_hot", 6)


LAMPS = ((46.4, 7.5, 4.4), (71.6, 7.5, 5.2))


def floors(S, line):
    r = random.Random(6)
    with S.part("hall, floor", floor=1, sun=0) as p:
        p.ground(line, -1.5, EDGE, low=-1.2, top=B + "wet_tile", side=B + "kerb", lip=B + "rim", smooth=True, ends="a")
        h = lambda x: p._height(line, x)
        for a, b in ((45, 47), (67, 78)):                                   # behind the slopes the edges of the pool are upright
            p.box(a, b, EDGE, BACK, -1.2, 0, B + "wet_tile", front=B + "tile_g", skip="k"); e = b - 0.16 if a == 45 else a
            p.box(e, e + 0.16, EDGE, BACK, 0.0, 0.05, B + "rim", skip="kb")
        for x in [45 + 0.75 * i for i in range(45)]:
            if x < 49.2 or x > 64.8:
                p.wire([(x, -1.42, h(x) + 0.004), (x, EDGE if 47 < x < 67 else BACK, h(x) + 0.004)], 0.28)
        for d in (-0.6, 0.35, 1.3):
            p.wire([(45, d, 0.004), (47, d, 0.004), (49.2, d, h(49.2) + 0.004)], 0.28); p.wire([(64.8, d, h(64.8) + 0.004), (67, d, 0.004), (78 if d > 0.4 else 78.6, d, 0.004)], 0.28)
        for d in (2.3, 3.4, 4.6, 6.0, 7.4):
            p.wire([(45, d, 0.004), (46.8, d, 0.004)], 0.24); p.wire([(67.2, d, 0.004), (78, d, 0.004)], 0.24)
        for x in [65.6 + 0.9 * i for i in range(14)] + [45.9, 46.8, 47.7, 48.5]:
            p.wire([(x, -1.51, h(x) - 0.09), (x, -1.51, -1.2)], 0.32)
        p.wire([(67, -1.51, -0.62), (78.6, -1.51, -0.62)], 0.32); runs(p, r, 45.2, 48.5, -0.10, -1.5, B + "kerb_p", 5, 0.5, 0.06); runs(p, r, 66, 77.8, -0.10, -1.5, B + "kerb_p", 14, 0.5, 0.06)
    with S.part("water, behind her", floor=1, sun=0, line=0) as p:
        p.poly([(49.26, 0, WATER), (64.74, 0, WATER), (64.74, EDGE, WATER), (49.26, EDGE, WATER)], "water")
        p.poly([(47, EDGE, WATER), (67, EDGE, WATER), (67, BACK, WATER), (47, BACK, WATER)], "water")
    with S.part("water, before her", sun=0, line=0) as p:                   # it covers her ankles
        p.poly([(49.26, -1.44, WATER), (64.74, -1.44, WATER), (64.74, 0, WATER), (49.26, 0, WATER)], "water")
    with S.part("edge of the pool", sun=0) as p:
        p.extrude([(49.0, -1.2), (65.0, -1.2), (65.0, -0.70), (49.0, -0.70)], "xz", -1.62, -1.44, B + "kerb", side=B + "rim", back=False)
        p.mark(rect(49.0, 65.0, -0.82, -0.70), -1.62, B + "rim"); x = 49.0
        while x < 64.9:
            p.wire([(x, -1.63, -0.82), (x, -1.63, -1.2)], 0.35); x += 1.0
        runs(p, r, 49.2, 64.8, -0.82, -1.626, B + "kerb_p", 20, 0.36, 0.08)


def light_and_steam(S, lx, lz, ld, cx, cz, cd):
    """lx, lz, ld: the lamp. cx, cz, cd: the cat in the tub."""
    r = random.Random(8)
    # soft sheets, one behind the other. Each is thickest a good way over the water and gone where it meets it, so none of them draws a line
    S.mist(8.2, WATER + 1.1, 3.4, B + "steam_w", 0.60, 42, 80, seed=23, cut=0.24); S.mist(7.3, WATER + 1.2, 4.4, B + "steam_w", 0.50, 42, 80, seed=3, cut=0.30); S.mist(6.3, WATER + 1.1, 2.8, B + "steam", 0.42, 42, 80, seed=29, cut=0.30)
    puff = dict(deep=B + "puff_a", mid=B + "puff_b", light=B + "puff_c")
    for i, (f, x, y, h) in enumerate((("bank_a", 50.5, 7.6, 1.5), ("bank_b", 64.6, 7.5, 1.35), ("curl_a", 47.8, 7.2, 1.35), ("curl_b", 66.2, 7.0, 1.2), ("bank_b", 53.2, 4.4, 0.95), ("bank_a", 61.8, 4.2, 0.72), ("bank_b", 48.9, 2.6, 0.55))):
        S.figure(f"steam {i}", f"bathhouse_steam_{f}", x, y, WATER, h, {t: puff[t] for t in (("deep", "mid", "light") if "bank" in f else ("deep", "mid"))})
    S.hologram("tiger in the bath", "bathhouse_tiger", TX, TY, WATER, TH, "green", rings=False, column=False)
    S.mist(4.9, WATER + 1.1, 1.9, B + "steam_g", 0.62, 42, 74, seed=7, cut=0.32); S.mist(4.0, WATER + 1.1, 1.5, B + "steam", 0.44, 42, 74, seed=31, cut=0.32); S.mist(3.45, WATER + 1.0, 0.9, B + "steam", 0.50, 43, 72, seed=11, cut=0.34)      # behind the man and the old woman: nothing veils them
    S.mist(1.5, WATER + 0.9, 0.55, B + "steam", 0.26, 44, 70, seed=17, cut=0.40)
    at = lambda x, d, y: LOOK + (x - LOOK) * (16 + y) / (16 + d)             # where something at the depth d is seen on a sheet at the depth y
    up = lambda z, d, y: 2.62 + (z - 2.62) * (16 + y) / (16 + d)
    with S.part("light of the lamp", sun=0, cast=0, line=0) as p:
        y = ld + 0.4
        for k, a in ((1.0, 0.0), (0.72, 0.004)):
            p.mark([(lx - 0.1, lz - 0.07), (lx - 0.1, lz + 0.07), (at(TX + 1, TY, y), up(WATER + TH * (0.5 + 0.5 * k), TY, y)), (at(TX - 1.75 * TH, TY, y), up(WATER + TH * 0.62 * k, TY, y)), (at(TX - 1.75 * TH, TY, y), up(WATER, TY, y))], y - a, B + "beam_g")
        glow(p, lx - 0.1, lz, ld - 0.25, 0.75, 0.62, O + "glow_green", 9)
        for k in (1.0, 0.6):                                                # on its way to the tub one sees it
            p.mark([(lx - 0.22, lz - 0.14 * k), (lx - 0.22, lz + 0.14 * k), (cx + 0.2, cz + 0.05 + 0.52 * k), (cx - 0.9, cz + 0.05 + 0.40 * k), (cx - 0.9, cz + 0.02), (cx + 0.7, cz + 0.02)], 3.36 - 0.01 * k, B + "beam_h")
    with S.part("depth of the water", sun=0, cast=0, line=0, floor=1) as p:
        p.poly([(47, EDGE, WATER + 0.003), (67, EDGE, WATER + 0.003), (67, TY - 0.1, WATER + 0.003), (47, TY - 0.1, WATER + 0.003)], B + "tint"); p.poly([(49.26, 0, WATER + 0.003), (64.74, 0, WATER + 0.003), (64.74, EDGE, WATER + 0.003), (49.26, EDGE, WATER + 0.003)], B + "tint")
    with S.part("depth of the water, in front", sun=0, cast=0, line=0) as p:
        p.poly([(49.26, -1.44, WATER + 0.003), (64.74, -1.44, WATER + 0.003), (64.74, 0, WATER + 0.003), (49.26, 0, WATER + 0.003)], B + "tint")
    with S.part("light on the water", sun=0, cast=0, line=0, floor=1) as p:
        for c, much, mat, n in ((51.6, 1.3, "rip_w", 34), (59.0, 5.5, "rip_v", 26)):      # the evening of the picture lies on the water, in a column below its sun
            for _ in range(n):
                d = r.uniform(0.1, 8.2); x = LOOK + (c - LOOK) * (16 + d) / (16 + BACK) + r.gauss(0, 0.5) * much; w, h = r.uniform(0.3, 1.5) * (1.4 if much > 2 else 1), r.uniform(0.03, 0.09)
                x = min(max(x, 48.0 + w / 2 if d > EDGE else 49.5 + w / 2), 66.4 - w / 2 if d > EDGE else 64.4 - w / 2); flat(p, [(x - w / 2, d), (x - w * 0.3, d - h), (x + w * 0.35, d - h), (x + w / 2, d + h * 0.2), (x + w * 0.2, d + h), (x - w * 0.36, d + h)], WATER + 0.005, B + mat)
        for _ in range(64):                                                 # round the tiger the water carries his light, in level strokes
            x, d = r.uniform(TX - 1.75 * TH, TX + 1.75 * TH), TY - 0.2 - 2.6 * r.random() ** 1.6; w, h = r.uniform(0.4, 2.0), r.uniform(0.03, 0.10)
            flat(p, [(x - w / 2, d), (x - w * 0.3, d - h), (x + w * 0.35, d - h), (x + w / 2, d + h * 0.2), (x + w * 0.2, d + h), (x - w * 0.36, d + h)], WATER + 0.006, B + "rip_g")
        for a, b in ((-1.60, -1.24), (-1.10, -0.20), (-0.30, 0.98), (1.20, 1.50)):      # where his chin, his back and his tail go in, the water closes round them
            x0, x1 = TX + a * TH - 0.12, TX + b * TH + 0.12; m = (x0 + x1) / 2
            for k in range(4):
                w = (x1 - x0) / 2 * (1 + 0.22 * k); d = TY - 0.10 - 0.17 * k; h = 0.045 - 0.006 * k; u = m + r.uniform(-0.15, 0.15); flat(p, [(u - w, d), (u - w * 0.5, d - h), (u + w * 0.5, d - h), (u + w, d), (u + w * 0.5, d + h), (u - w * 0.5, d + h)], WATER + 0.007, B + "rip_g")
        for _ in range(34):                                                 # the dark tiles stand on their heads in the far water
            x, d = r.uniform(48, 66), r.uniform(5.9, 8.3); w, h = r.uniform(0.8, 3.4), r.uniform(0.05, 0.13); x = min(max(x, 47.4 + w / 2), 66.6 - w / 2)
            flat(p, [(x - w / 2, d), (x - w * 0.3, d - h), (x + w * 0.35, d - h), (x + w / 2, d), (x + w * 0.2, d + h), (x - w * 0.36, d + h)], WATER + 0.004, B + "rip_d")
        for _ in range(16):
            x, d = r.uniform(48, 66), r.uniform(1.0, 3.0); w, h = r.uniform(0.5, 1.6), r.uniform(0.03, 0.08)
            flat(p, [(x - w / 2, d), (x + w * 0.3, d - h), (x + w / 2, d), (x - w * 0.3, d + h)], WATER + 0.006, B + r.choice(("rip_v", "rip_w")))
        for ox, od, a0, b0, n in ((cx, cd, 0.92, 0.44, 3), (MAN, 3.12, 0.78, 0.40, 3)):      # rings round the tub and round the man
            for k in range(n):
                a, b = a0 + 0.34 * k, b0 + 0.22 * k; q = [(ox + a * math.cos(math.tau * i / 40), od + b * math.sin(math.tau * i / 40)) for i in range(41)]
                for i in range(40):
                    if (i * 7 + k * 5) % 11 > 3 and max(q[i][0], q[i + 1][0]) < 66.85:
                        f = 1 - 0.05 / a; u, v = q[i], q[i + 1]; flat(p, [u, v, (ox + (v[0] - ox) * f, od + (v[1] - od) * f), (ox + (u[0] - ox) * f, od + (u[1] - od) * f)], WATER + 0.008, B + "rip_g")
    with S.part("his shade in the water", sun=0, cast=0, line=0, floor=1) as p:
        for w, d, h in ((0.62, 2.98, 0.16), (0.50, 2.70, 0.10), (0.34, 2.46, 0.06)):
            flat(p, [(MAN + w * math.cos(math.tau * i / 18), d + h * math.sin(math.tau * i / 18)) for i in range(18)], WATER + 0.006, B + "shade")


LOOK = 59.0                                                                 # the middle of the picture this was painted for
TX, TY, TH = 55.5, 5.6, 4.2
ROUND, OVAL, CAT = 0.52, 1.50, 0.40                                          # half the depth of the tub, and how much longer it is than deep; how high the cat in it stands out
MAN, WOMAN = 66.06, 67.96                                                    # he sits in the water, she kneels on the edge, her hands at his open arm


def people(S):
    lx, lz, ld = 69.30, 1.36, 1.52
    cx, cz, cd = 63.95, -0.38, 2.5
    light_and_steam(S, lx, lz, ld, cx, cz, cd)
    with S.part("tub", sun=0, cast=0, line=0.9) as p:
        R = ROUND; n = 26; f = lambda k, z, a: (cx + k * OVAL * R * math.cos(a), cd + k * R * math.sin(a), z); top, low = cz + 0.02, WATER
        for i in range(n):
            a, b = math.tau * i / n, math.tau * (i + 1) / n
            if math.sin((a + b) / 2) < 0:
                put(p, [f(0.93, low, a), f(0.93, low, b), f(1, top, b), f(1, top, a)], B + ("wood_p" if i % 3 else "wood"), (math.cos(a), math.sin(a), 0))
            else:
                put(p, [f(0.9, low, a), f(0.9, low, b), f(0.93, top, b), f(0.93, top, a)], B + "beam", (-math.cos(a), -math.sin(a), 0))
            put(p, [f(0.90, top, a), f(0.90, top, b), f(1, top, b), f(1, top, a)], B + "beam_e", (0, 0, 1))
        for z in (low + 0.07, top - 0.13):
            p.tube([f(1.0, z, math.pi + math.pi * i / 16) for i in range(17)], 0.018, B + "brass", 6, caps=False)
    cat = lambda n, f, x, y, z: [S.figure(f"cat in the tub{n}, {k}", f"bathhouse_cat{f}_{k}", x, y - 0.012 * i, z, CAT, q) for i, (k, q) in enumerate((("fur", dict(deep=O + "fur_deep", mid=O + "fur_mid", light=O + "fur_light", line=O + "fur_ink")), ("cream", dict(mid=O + "fur_line", line=O + "fur_ink"))))]
    cat("", "", cx - 0.06, cd, cz + 0.02)
    with S.part("tub, front", sun=0, cast=0, line=0.9) as p:
        a = [math.pi + math.pi * i / 17 for i in range(18)]; R = ROUND; top, low = cz + 0.02, WATER; y = cd - 0.03
        for u, v, i in zip(a, a[1:], range(17)):
            q = lambda t, k, z: (cx + k * OVAL * R * math.cos(t), y - 0.82 * k * R * abs(math.sin(t)), z)
            put(p, [q(u, 0.93, low), q(v, 0.93, low), q(v, 1, top), q(u, 1, top)], B + ("wood_p" if i % 3 else "wood"))
        for z in (low + 0.07, top - 0.12):
            p.tube([(cx + 1.01 * OVAL * R * math.cos(t), y - 0.84 * R * abs(math.sin(t)), z) for t in a], 0.018, B + "brass", 6, caps=False)
    cat(", paw", "_paw", cx - 0.25, cd - 0.10 - 0.84 * ROUND, cz + 0.05)
    fig = lambda n, x, y, z, rows: [S.figure(f"{n}, {k}", f"bathhouse_{n}_{k}", x, y - 0.012 * i, z, 1.0, {t: (O if v[0] == "o" else B) + v[1:] for t, v in q.items()}) for i, (k, q) in enumerate(rows.items())]
    skin, hair = dict(deep="bsk_deep", mid="bsk_mid", light="bsk_light", line="bsk_line"), dict(deep="bha_deep", mid="bha_mid", light="bha_light", line="bst_line")
    steel, towel = dict(deep="bst_deep", mid="bst_mid", light="bst_light", line="bst_line"), dict(deep="btw_deep", mid="btw_mid", line="btw_line")
    fig("bather", MAN, 3.12, WATER, dict(skin=skin, hair=hair, towel=towel, band=dict(mid="bcloth_b", line="bcloth_b"), steel=steel, wire=dict(mid="bst_red", light="obowl_print")))
    white = dict(deep="bwh_deep", mid="bwh_mid", light="bwh_light", line="bwh_line")
    fig("mender", WOMAN, 2.90, 0.0, dict(sock=dict(deep="bso_deep", mid="bso_mid", line="bwh_line"), trousers=dict(deep="btr_deep", mid="btr_mid", light="btr_light", line="btr_line"), coat=dict(deep="ocoat_deep", mid="ocoat_mid", light="ocoat_light", line="ocoat_fold"), towel=towel, skin=skin, hair=white, band=dict(mid="bst_red", line="bsk_line"), lens=dict(mid="otiger_ink", light="olantern_g3", line="bst_line"), brass=dict(deep="bbrass_d", mid="bbrass_l", line="bst_line")))
    with S.part("lamp of the mender", sun=0, cast=0, line=0.9) as p:        # an old signal lamp with a green glass, hung on the post of the hoist: it shines over her shoulder
        x = lx - 0.10; p.box(x, x + 0.42, ld - 0.17, ld + 0.17, lz - 0.32, lz + 0.32, O + "machine_d", top=O + "machine", right=O + "machine_e", bottom=O + "machine_e", skip="k"); p.box(x - 0.13, x, ld - 0.13, ld + 0.13, lz - 0.17, lz + 0.17, O + "machine", left=O + "glass_hot", skip="k"); p.mark(rect(x - 0.13, x - 0.07, lz - 0.17, lz + 0.17), ld - 0.13, O + "glass_g")
        p.box(x + 0.06, x + 0.36, ld - 0.14, ld + 0.14, lz + 0.32, lz + 0.41, O + "machine_e"); p.tube([(x + 0.21, ld, lz + 0.41), (x + 0.21, ld, lz + 0.62), (x + 0.44, ld, lz + 0.66)], 0.022, O + "machine_l", 6); p.mark(circle(x + 0.21, lz, 0.10, 14), ld - 0.17, O + "glass_g"); p.box(69.70, 69.94, ld - 0.14, ld + 0.12, lz + 0.58, lz + 0.72, O + "machine_e")
    with S.part("shade under things", sun=0, cast=0, line=0, floor=1) as p:
        for x, d, a, b in ((WOMAN + 0.13, 2.86, 0.72, 0.26), (70.1, 2.86, 0.55, 0.30), (75.7, 3.4, 0.62, 0.36), (76.6, 3.7, 0.55, 0.34), (45.62, 4.2, 0.6, 0.36), (76.0, 5.2, 1.1, 0.36)):
            flat(p, [(x + a * math.cos(math.tau * i / 20), d + b * math.sin(math.tau * i / 20)) for i in range(20)], 0.006, B + "shade")
    with S.part("tools and tubs", sun=0, cast=0, line=0.85) as p:
        x, y = 69.75, 2.7
        p.box(x, x + 0.62, y, y + 0.36, 0, 0.36, B + "red", right=B + "red_f", skip="k"); p.box(x + 0.02, x + 0.60, y + 0.02, y + 0.34, 0.36, 0.40, B + "post"); p.extrude([(x + 0.02, 0.40), (x + 0.60, 0.40), (x + 0.60, 0.74), (x + 0.02, 0.74)], "xz", y + 0.33, y + 0.37, B + "red_f", back=False)
        for k, (a, b) in enumerate(((0.10, 0.62), (0.22, 0.56), (0.38, 0.66))):
            p.box(x + a, x + a + 0.05, y + 0.1, y + 0.15, 0.36, b, B + ("steel", "brass", "steel")[k])
        for a, d, z in ((75.6, 3.4, 0.0), (75.62, 3.4, 0.34), (76.5, 3.7, 0.0), (75.64, 3.42, 0.68), (45.5, 4.2, 0.0), (45.52, 4.2, 0.34)):
            p.lathe(a, d, [(0.36, z), (0.41, z + 0.31)], B + "wood", 18); p.lathe(a, d, [(0.375, z + 0.08), (0.385, z + 0.14)], B + "brass", 18, caps=False)
        p.box(75.1, 76.9, 5.0, 5.5, 0.34, 0.42, B + "wood", skip="k"); [p.box(a, a + 0.12, 5.0, 5.5, 0, 0.34, B + "post", skip="k") for a in (75.2, 76.7)]
    with S.part("washing places", sun=0, cast=0, line=0.8) as p:
        for i in range(4):
            x = 74.6 + 1.0 * i - (0.0 if i < 4 else 0); y = BACK
            if x > 77.4:
                continue
            p.box(x - 0.34, x + 0.34, y - 0.06, y, 1.0, 2.1, B + "steel", skip="k"); p.mark(rect(x - 0.29, x + 0.29, 1.05, 2.05), y - 0.06, B + "dusk_c"); p.mark([(x - 0.2, 1.05), (x - 0.02, 1.05), (x + 0.24, 2.05), (x + 0.06, 2.05)], y - 0.062, B + "dusk")
            for s, m in ((-0.12, "red"), (0.12, "indigo")):
                p.box(x + s - 0.03, x + s + 0.03, y - 0.22, y, 0.62, 0.68, B + "brass", skip="k"); p.box(x + s - 0.05, x + s + 0.05, y - 0.26, y - 0.20, 0.66, 0.76, B + m)
        p.box(74.0, 78, BACK - 0.42, BACK, 0.34, 0.44, B + "rim", skip="k")


def spout(S):
    """Hot water runs into the pool out of an old brass pipe."""
    with S.part("spout", sun=0, cast=0) as p:
        x, y = 45.7, BACK; p.box(47.0 - 0.9, 47.0, y - 0.9, y, 0, 0.62, B + "stone", top=B + "rim", skip="k"); p.tube([(46.7, y - 0.45, 0.62), (46.7, y - 0.45, 0.98), (47.2, y - 0.45, 1.02), (47.42, y - 0.45, 0.86)], 0.09, B + "brass", 9)
        p.mark([(47.34, 0.84), (47.52, 0.84), (47.60, 0.2), (47.62, WATER), (47.40, WATER), (47.42, 0.2)], y - 0.5, O + "wash_a")


def hall(S, line):
    mural(S); walls(S); roof_inside(S); floors(S, line); spout(S); people(S)
