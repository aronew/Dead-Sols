"""The river village, everything across the river: woods, moon, sky, mist, the houses in the mist, the arched bridge, the far bank, the boat and
its man, the island and the tower that only the water shows. village.py calls far(S).

Nothing here has ink lines but the boat, the man and the tower: what is far away is flat paint that sinks into the mist (fog). In the air not one
of the far windows burns. What the river remembers is only="water": lit windows and lamps of the far bank, the man of the boat, the tower.
"""
import math
import random

import village_kit as K
from village_kit import BEAM, BEAM_D, BLACK, FRONT, UP, V, WATER, _ball, _bar, boat, face, far_house, man, smooth

ISLE = (77.0, 47.0)


def far(S):
    woods(S)
    sky(S)
    moon(S)
    left_bank(S)
    bridge(S)
    far_bank(S)
    island(S)
    tower(S)
    first_boat(S)
    mist(S)


# ================================================================== woods and sky
def crown(x, z, q, r, flat=.74, n=8, fine=2):
    """A tree crown: a round heap with a scalloped edge."""
    o, w = r.uniform(0, 1), 1 + r.uniform(-.14, .14)
    out = []
    for i in range(n):
        a0, a1 = -.35 + (math.pi + .7) * i / n, -.35 + (math.pi + .7) * (i + 1) / n
        k = q * (1 + .06 * math.sin(i * 2.3 + o * 7))
        for h in range(fine):
            t, b = a0 + (a1 - a0) * h / fine, k * (1 + .13 * math.sin(math.pi * h / fine))
            out.append((x + b * w * math.cos(t), z + b * flat * math.sin(t)))
    return out


def fan(p, L, y, mat, at=None):
    """A round shape as triangles round its middle: it may have small dents."""
    cx, cz = at or (sum(a for a, _ in L) / len(L), sum(b for _, b in L) / len(L))
    i = p.pts([(a, y, b) for a, b in L] + [(cx, y, cz)])
    for k in range(len(L)):
        p.face((i[k], i[-1], i[(k + 1) % len(L)]) if K_area(L) < 0 else (i[-1], i[k], i[(k + 1) % len(L)]), mat)


def K_area(p):
    return sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p)))


def forest(S, name, y, line, row, size, seed, see, foot=-2.0, clumps=1.0, n=7, fine=3):
    """A wooded hill: round crowns stand along its edge, and on its slope a few quiet clumps are a little paler above. line: x and height. see: what of it can come into view."""
    r = random.Random(seed)
    L = [(a, b) for a, b, _ in smooth([(a, b, 0) for a, b in line], 4)]
    L = [q for q in L if see[0] - 8 < q[0] < see[1] + 8]
    H = lambda x: next((b0 + (b1 - b0) * (x - a0) / ((a1 - a0) or 1) for (a0, b0), (a1, b1) in zip(L, L[1:]) if a0 <= x <= a1), foot)
    with S.part(name, line=0, sun=0, cast=0) as p:
        for (a, b), (c, d) in zip(L, L[1:]):                             # the hill itself
            if c > a:
                p.poly([(a, y, foot), (c, y, foot), (c, y, d - size * .1), (a, y, b - size * .1)], row)
        d = 0.0
        run = [0.0]
        for (a, b), (e, f) in zip(L, L[1:]):
            run.append(run[-1] + math.hypot(e - a, f - b))
        i = 0
        while d < run[-1]:                                                # crowns along its edge
            while run[i + 1] < d:
                i += 1
            t = (d - run[i]) / ((run[i + 1] - run[i]) or 1)
            x, z = L[i][0] + (L[i + 1][0] - L[i][0]) * t, L[i][1] + (L[i + 1][1] - L[i][1]) * t
            q = size * (r.uniform(.55, .95) if r.random() < .55 else r.uniform(1.0, 1.75))
            fan(p, crown(x, z - q * .3, q, r, r.uniform(.7, .95), n, fine), y - .02, row)
            d += q * r.uniform(.95, 1.45)
        rows = []
        for _ in range(int((L[-1][0] - L[0][0]) * 1.15 / size * clumps)):
            x = r.uniform(L[0][0], L[-1][0]); b = H(x)
            z, q = foot + (b - foot) * r.uniform(.16, .93), size * r.uniform(.7, 1.35)
            if z < b - q * 1.1 and z > 1.5:
                rows.append((z, x, q))
        for j, (z, x, q) in enumerate(sorted(rows, reverse=True)):        # clumps on its slope, a little paler
            e = y - .05 - .012 * j
            C = crown(x, z, q, r, .66, 7, 3)                               # a dome of leaves whose lower edge breaks up into two or three smaller ones
            (a, b), (c, d) = C[-1], C[0]
            low = [(a + (c - a) * t, b + (d - b) * t + q * k) for t, k in ((.12, .10), (.26, .20), (.40, .02), (.55, .16), (.70, .24), (.86, .05))]
            fan(p, C + low, e, row + "_in", (x, z + q * .15))


def woods(S):
    h = V + "hill_"
    forest(S, "farthest woods", 90, [(-130, 12), (-96, 22), (-70, 26), (-52, 34), (-36, 31), (-22, 24), (-12, 17), (0, 10), (16, 7), (34, 8), (52, 12), (76, 17), (100, 25), (124, 30), (150, 25), (190, 28)], h + "d", 3.4, 4, (-66, 162), clumps=.10, n=5)
    forest(S, "left woods", 74, [(-130, 9), (-104, 14), (-80, 26), (-60, 34), (-44, 32), (-30, 27), (-18, 24), (-8, 22.5), (0, 24), (6, 21), (12, 14), (16, 3), (21, -2)], h + "c", 2.4, 1, (-54, 21), clumps=.4, n=8)
    forest(S, "right woods", 74, [(34, -2), (44, 4), (58, 8), (70, 12), (84, 13), (98, 17), (112, 24), (130, 30), (160, 33)], h + "c", 2.6, 9, (34, 150), clumps=.2, n=6)
    forest(S, "near woods", 64, [(-36, -2), (-24, 3), (-16.5, 6.5), (-8, 11), (2, 15), (9, 20.4), (16, 24), (23, 27), (29.5, 26.4), (33.5, 31), (40, 33), (46, 34.5), (50, 32), (54, 32.5), (57, 29), (60, 24.5), (64, 23.5), (67, 19), (70, 13.5), (74, 12), (79, 7.5), (87, 5.5), (94, 4), (106, -2)], h + "a", 2.1, 2, (-36, 106), clumps=.62, n=8)
    forest(S, "right near woods", 64, [(82, -2), (92, 3), (104, 8), (114, 14), (124, 20), (136, 27), (156, 34)], h + "a", 2.4, 7, (82, 143), clumps=.3, n=6)
    forest(S, "nearest woods", 60, [(16, -2), (24, 3), (30, 8), (36, 13), (41, 14.5), (46, 18), (51, 17), (55, 12), (60, 9), (65, 7.5), (71, 4), (76, 2), (84, -2)], h + "b", 1.8, 12, (16, 84), clumps=.45, n=8)


def sky(S):
    S.clouds(112, -90, 190, 2, 78, V + "cloud_a", 1.0, 3)


def moon(S, x=95.0, z=30.5, y=84.0, r=6.0):
    """It stands over the river's end and is not in the first picture."""
    for q, a in ((3.4, .10), (2.3, .12), (1.5, .16)):
        S.shine(x, y + 1, z, r * q, V + "moon_glow", a * 1.6)
    rr = random.Random(5)
    with S.part("moon", line=0, sun=0, cast=0) as p:
        fan(p, [(x + r * math.cos(i * math.tau / 40), z + r * math.sin(i * math.tau / 40)) for i in range(40)], y, V + "moon")
        for i in range(9):
            a, d, q = rr.uniform(0, 6.3), rr.uniform(0, .7) * r, rr.uniform(.1, .34) * r
            fan(p, [(x + d * math.cos(a) + q * math.cos(j * .6) * rr.uniform(.8, 1.2), z + d * math.sin(a) + q * math.sin(j * .6) * rr.uniform(.7, 1.1)) for j in range(11)], y - .1 - .02 * i, V + "moon_mark")


def mist(S):
    """It lies on the river behind the boat, never before the near water."""
    f = V + "fog_"
    S.mist(86, -2, 11, f + "d", .75, seed=3); S.mist(72, -2, 9, f + "e", .75, seed=5); S.mist(59, -2.6, 7, f + "a", .9, seed=8, cut=.3)
    S.mist(58, 4, 15, f + "e", .75, -40, 24, 21, .42)
    S.mist(49.6, -2.8, 2.6, f + "a", .95, 24, 220, 13, .18); S.mist(48.8, -2.6, .7, f + "b", .60, 24, 220, 17, .3)
    S.mist(58.4, -1.5, 6.5, f + "e", .62, -60, -3, 26, .15)                       # over the foot of the left wood
    S.mist(36.5, -1.0, 4.6, f + "c", .50, -24, 30, 23, .35); S.mist(36, -2.6, 1.3, f + "f", .92, -24, 40, 11, .2)
    S.mist(34, -2.3, -.7, f + "f", .34, 34, 200, 14, .35); S.mist(29, -2.3, -.2, f + "b", .72, seed=12, cut=.25)
    S.mist(45, -2.2, -1.0, f + "b", .35, 62, 94, 31, .35)


# ================================================================== houses in the mist
def left_bank(S):
    """Five on the left bank, six on the right one, as in the first picture. Three dull lanterns."""
    H = lambda n, x, y, deg, w, d, zf, ze, zr, fog, white=False, lamps=(): _one(S, n, x, y, deg, w, d, zf, ze, zr, fog, white, lamps)
    H(31, -9.5, 44, 10, 8.5, 6, 2.2, 5.6, 8.4, .70); H(32, -3.2, 47, 8, 8, 6, 3.4, 8.2, 11.2, .76, True)
    H(33, -7.6, 37, 12, 7.6, 5, 1.4, 5.6, 8.0, .57, lamps=(.5, 4.4)); H(34, -1.4, 40, 10, 7.4, 6, 2.0, 6.3, 9.0, .65, True, (3.6,)); H(35, -.4, 38.6, 10, 3.2, 3, .6, 2.6, 3.9, .62, True)
    H(36, 6, 52, 6, 6, 5, 1.5, 4.8, 6.8, .84); H(37, 11.6, 57, 4, 6, 5, .8, 3.2, 4.8, .84)
    H(38, 10.6, 38, -14, 6.8, 6, 2.0, 6.0, 8.9, .57, lamps=(.8,)); H(39, 13.6, 34, -12, 6, 5, .9, 3.6, 5.2, .54); H(40, 17.6, 42, -10, 7, 6, 2.6, 7.4, 10.4, .66, True); H(41, 24.2, 44, -8, 8, 6, 2, 6, 9, .70)


def _one(S, seed, x, y, deg, w, d, zf, ze, zr, fog, white, lamps):
    with S.part(f"house in the mist {seed}", fog=fog, line=0, sun=0, cast=0) as p:
        far_house(p, x, y, deg, w, d, zf, ze, zr, seed, white)
    if lamps:
        with S.part(f"dull lantern {seed}", fog=fog * .35, line=0, sun=0, cast=0) as p:
            p.move = K.frame(x, y, deg)
            for u in lamps:
                c, b = ze - .5, -.9
                p.mark([(u - .30, c - .2), (u + .30, c - .2), (u + .42, c - .5), (u + .42, c - .9), (u + .30, c - 1.25), (u - .30, c - 1.25), (u - .42, c - .9), (u - .42, c - .5)], b, V + "lan_hot")
                p.mark([(u - .22, c - .55), (u + .22, c - .55), (u + .22, c - 1.1), (u - .22, c - 1.1)], b, V + "lan_warm", .1)
                p.mark([(u - .06, c - 1.2), (u + .06, c - 1.2), (u + .06, c - 1.8), (u - .06, c - 1.8)], b, V + "lan_hot", .1)


def bridge(S):
    n = 20
    X = lambda i: 1.0 + 12.6 * i / n
    Z = lambda i: .35 + (1.55 * math.sin(math.pi * i / n) ** .8 if 0 < i < n else 0)
    y = 38.0
    with S.part("arched bridge, piers", fog=.76, line=0, sun=0, cast=0) as p:
        for x in (4.6, 9.6):
            p.mark([(x - .75, WATER - 1), (x + .75, WATER - 1), (x + .75, 1.2), (x - .75, 1.2)], y, V + "block_c")
            p.mark([(x - 1.0, .7), (x + 1.0, .7), (x + .85, 1.4), (x - .85, 1.4)], y, V + "block_a", .1)
    with S.part("arched bridge", fog=.58, line=0, sun=0, cast=0) as p:
        for i in range(n):
            p.poly([(X(i), y - .2, Z(i) - .62), (X(i + 1), y - .2, Z(i + 1) - .62), (X(i + 1), y - .2, Z(i + 1)), (X(i), y - .2, Z(i))], BEAM)
            _bar(p, (X(i), y - .3, Z(i)), (X(i + 1), y - .3, Z(i + 1)), .16, V + "beam_hl")
            for h in (.55, 1.05):
                _bar(p, (X(i), y - .4, Z(i) + h), (X(i + 1), y - .4, Z(i + 1) + h), .15, V + "board_b")
        for i in range(0, n + 1, 2):
            big = i % 6 == 2
            _bar(p, (X(i), y - .5, Z(i)), (X(i), y - .5, Z(i) + (1.5 if big else 1.1)), .30 if big else .17, BEAM_D if big else V + "board_b")


def row(S, name, x0, x1, y, seed, fog, tall=1.0, behind=False):
    """Houses wall to wall, dark in the air, every window lit in the water."""
    r, x, i = random.Random(seed), x0, 0
    while x < x1:
        w = r.uniform(4.2, 7.6)
        zf = r.choice((1.4, 2.0, 2.6, 3.3)) + r.uniform(-.2, .3)
        h = r.choice((3.0, 3.8, 5.6, 6.6, 7.6)) * tall
        zr, yy, deg, white = zf + h + r.uniform(2.0, 2.9), y + r.uniform(-1.4, 1.6), r.uniform(-7, 7), r.random() < .36
        with S.part(f"{name} {i}", fog=fog + r.uniform(-.05, .05), line=0, sun=0, cast=0) as p, S.part(f"{name} {i}, that evening", fog=.05, line=0, sun=0, cast=0, only="water") as lit:
            far_house(p, x, yy, deg, w, 6, zf, zf + h, zr, seed * 50 + i, white, lit=lit, behind=behind, pale=True)
        S.shine(x + w / 2, yy - 1.2, zf + h / 2, w * .85, V + "glow", .30, only="water")
        x += w * r.uniform(.90, .97)
        i += 1


def far_bank(S):
    row(S, "far bank", 27, 69, 53.5, 5, .50); row(S, "far bank, behind", 33, 62, 58.5, 6, .64, 1.35, True)
    row(S, "far bank, right", 91, 148, 50.5, 8, .48); row(S, "far bank, right, behind", 97, 138, 56, 9, .62, 1.3, True)


# ================================================================== the boat
def first_boat(S):
    boat(S, "the empty boat", -.60, 26.0, 6.9, 1.30, seed=1, fog=.04)
    with S.part("the man of the boat", sun=0, cast=0, only="water", line=0) as p:                 # he stands inside the hull: one sees him grow out of the boat
        _bar(p, (-.66, 26.58, WATER - .3), (-.80, 26.58, 1.75), .17, V + "line"); _bar(p, (-.66, 26.55, WATER - .3), (-.80, 26.55, 1.75), .09, V + "man_pole")
        man(p, .02, 26.6, -1.50, 2.12, legs=False)
    K.lantern(S, "the lamp in the boat", 1.75, 25.3, .24, .68, 1.0, only="water", tassel=False, glow=False, n=8)
    S.shine(1.75, 25.1, -.10, .95, V + "then_lit", .34, only="water")
    S.shine(.6, 27.9, -.3, 3.0, V + "then_lit", .40, only="water")                      # behind man and hull, or it turns them grey


# ================================================================== the island: bare in the air, with its tower in the water
def island(S):
    X, Y = ISLE
    A, B = V + "block_a", V + "block_c"
    q = lambda p, L, y, mat: p.poly([(X + a, Y + y, b) for a, b in L], mat)
    with S.part("island", fog=.30, sun=0, cast=0, line=.5) as p:
        q(p, [(-9, WATER), (9, WATER), (7.6, -.9), (4, -.5), (-5, -.4), (-8, -1)], 4, V + "moss_c")
        q(p, [(-8.6, WATER), (8.8, WATER), (7.4, -1.15), (5.2, -.9), (-5.4, -.85), (-7.8, -1.2)], 0, V + "block_d")
        K.stone(p, X - 5.6, X + 5.6, -1.2, .1, Y - 1, .66, moss=0, fine=0); K.stone(p, X - 5.1, X + 5.1, .1, 1.0, Y - .2, .5, moss=0, fine=0)
        p.poly([(X - 5.8, Y - 1, .1), (X + 5.8, Y - 1, .1), (X + 5.3, Y + 3, .1), (X - 5.3, Y + 3, .1)], V + "step")
        p.poly([(X - 5.3, Y - .2, 1.0), (X + 5.3, Y - .2, 1.0), (X + 4.9, Y + 2.6, 1.0), (X - 4.9, Y + 2.6, 1.0)], V + "step")
        for i in range(5):
            p.box(X - 1.3, X + 1.3, Y - 2.4 + .28 * i, Y - 1, WATER + .35 * i, WATER + .35 * (i + 1), B if i % 2 else A, skip="kb", top=V + "step")
        for u in (-4.7, -1.65, 1.65, 4.7):                                # foot stones of pillars that are not there
            p.box(X + u - .28, X + u + .28, Y - .4, Y + .1, 1.0, 1.5, A, skip="kb", top=V + "step")
    with S.part("reeds at the island", fog=.34, sun=0, cast=0, line=0) as p:
        r = random.Random(21)
        for i in range(34):
            u = r.uniform(5.7, 8.3) * (1 if i % 2 else -1)
            _bar(p, (X + u, Y - .6, -1.45), (X + u + r.uniform(-.35, .35), Y - .6, -1.0 + r.uniform(.5, 1.5) * (1.2 - abs(abs(u) - 6.6) * .4)), .10, V + ("moss_c" if i % 3 else "leaf_b"))
        for u, w in ((-5.0, .9), (4.6, 1.1), (-2.6, .6), (2.9, .5)):       # green that has come up over its edge
            K.bush(p, X + u, Y - 1.2, .15, w, .45, 9, .5, int(40 + u))


def strip(p, X, Y, L, w, mat):
    """A line of its own colour, w wide, through these points (x from the middle, height), at the depth Y. Its corners are closed."""
    n, side = len(L), []
    for i in range(n):
        (a, b), (c, d) = L[max(i - 1, 0)], L[min(i + 1, n - 1)]
        q = math.hypot(c - a, d - b) or 1
        side.append((-(d - b) / q * w / 2, (c - a) / q * w / 2))
    for (a, b), (c, d), (u, v), (s, t) in zip(L, L[1:], side, side[1:]):
        face(p, [(X + a - u, Y, b - v), (X + c - s, Y, d - t), (X + c + s, Y, d + t), (X + a + u, Y, b + v)], mat, FRONT)


def tower(S, top=20.8, n=7):
    """A slender pale river tower, seven slim storeys, a lamp at every corner of its thin roofs. Its edges are painted strips, for in the water there is no ink on what is light:
    dark corners, doors and windows brighter than the wall, and under every dark roof the pale line of its turned-up eaves. That line is what one reads first."""
    X, Y = ISLE
    T = V + "then_"
    z, hs = 1.0, [2.85 - .17 * i for i in range(n)]
    f = (top - 3.4 - z) / sum(hs)
    S.shine(X, Y + 3, 11, 15, V + "glow", .46, only="water"); S.shine(X, Y + 2.9, 6, 8, V + "glow", .30, only="water")
    with S.part("the tower", fog=.02, sun=0, cast=0, line=0, only="water") as p:
        m = lambda L, y, mat: p.mark([(X + a, b) for a, b in L], Y - 1 - y, mat, 0)
        R = lambda a, b, c, d: [(a, c), (b, c), (b, d), (a, d)]
        line = lambda L, y, w, mat: strip(p, X, Y - 1 - y, L, w, T + mat)
        for i in range(n):
            h = hs[i] * f
            w, w1 = 3.0 * (1 - .078 * i), 3.0 * (1 - .078 * (i + 1))
            c, zr, e = .46 * w, z + h * .80, w + 1.05
            m(R(-w, -c, z, zr + .1), -.1, T + "wall_b"); m(R(c, w, z, zr + .1), -.1, T + "wall_b"); m(R(-c, c, z, zr + .1), 0, T + "wall")
            m(R(-w, w, zr - .20, zr + .1), .06, T + "band")               # the warm shade under its roof
            arch = lambda u, q, z0, z1, k=6: [(u - q, z0), (u + q, z0)] + [(u + q * math.cos(math.pi * j / k), z1 - q + q * math.sin(math.pi * j / k)) for j in range(k + 1)]
            q = .52 - .03 * i
            D = arch(0, q, z + .1, zr - .26)
            m(D, .12, T + "door"); m(arch(0, q - .14, z + .1, zr - .42), .18, T + "core"); line(D[1:] + D[:1], .24, .085, "ink")
            for u in (-.73 * w, .73 * w):
                W = arch(u, .25, z + .52, zr - .40)
                m(W, .12, T + "win"); line(W + W[:1], .24, .065, "ink")
            for u in (-w, -c, c, w):
                line([(u, z), (u, zr + .1)], .30, .085, "ink")
            for z_, t in ((.50, .10), (.07, .13)):                        # the railing round it
                line([(-w - .28, z + z_), (w + .28, z + z_)], .42, t, "rail")
            k = int(w * 2.4)
            for j in range(k + 1):
                u = -w - .2 + (2 * w + .4) * j / k
                line([(u, z + .1), (u, z + .5)], .38, .055, "rail")
            low = [(a, b) for a, b, _ in smooth([(-e - .55, zr + .95, 0), (-e - .28, zr + .34, 0), (-e + .30, zr + .06, 0), (0, zr - .06, 0), (e - .30, zr + .06, 0), (e + .28, zr + .34, 0), (e + .55, zr + .95, 0)], 3)]
            last, t, k = i == n - 1, z + h, len(low) - 1
            up = (.22, t + 1.1) if last else (w1 + .10, t)
            g = lambda j: (-up[0] + 2 * up[0] * j / k, up[1])
            for j in range(k):                                            # the roof in strips from its curved edge to the storey above
                m([low[j], low[j + 1], g(j + 1), g(j)], .8, T + "roof")
            for j in range(2, k - 1, 2):
                line([low[j], g(j)], .86, .06, "roof_l")
            line([low[0], g(0)], .92, .09, "rim"); line([g(0), g(k)], .92, .08, "rim"); line([g(k), low[-1]], .92, .09, "rim")
            line([(a, b - .13) for a, b in low], .92, .09, "rim")          # dark under the pale edge, or it runs into the wall
            line(low, 1.0, .15, "eave")
            for u in (-e - .30, e + .30):
                line([(u, zr + .32), (u, zr)], 1.05, .05, "rim")
                m([(u + .24 * math.cos(j * .785), zr - .30 + .33 * math.sin(j * .785)) for j in range(8)], 1.1, T + "red"); m([(u + .17 * math.cos(j * 1.05), zr - .31 + .25 * math.sin(j * 1.05)) for j in range(6)], 1.15, T + "core")
                S.shine(X + u, Y - 2.3, zr - .3, 1.5, V + "glow", .42, only="water")
            z += h
        line([(0, z + .8), (0, z + 3.3)], .5, .17, "win")                  # its golden tip stands on the last roof
        for b, q in ((.25, .42), (.85, .31), (1.35, .21)):
            m([(q * math.cos(j * .785), z + 1.0 + b + q * .8 * math.sin(j * .785)) for j in range(8)], .6, T + "lit")
