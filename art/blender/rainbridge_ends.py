"""Both ends of the rain bridge: the high bank of the town on the left (13 high at the door, 15 at the gate house) with a willow over its lane, and on the right the landing at the
foot of the tower, the boat on ropes that is the lift, and the low bank (9 high). rainbridge.py calls build(S).

The boat is empty. Only the water shows who stands in it: somebody in a cape of straw and a wide hat, and he is the only one in the water who does not walk. It is the cape
that is missing in the gate house. He goes up and down with the boat.
"""
import math
import random

import village_kit as K
from rainbridge_roofs import cape, rect, streak
from rainbridge_trades import ring
from rainbridge_under import rain
from rainbridge_water import small_lamp
from village_kit import BEAM, BEAM_B, BEAM_D, BLACK, DOWN, FRONT, LEFT, RIGHT, UP, V, WATER, beam, boards, face, lantern, patch, planks, timber
from village_roofs import clay, side_boards

R = "rainbridge_"
DARK = dict(sun=0, cast=0)


def build(S):
    high_bank(S)
    river_side(S)
    willow(S)
    landing(S)
    lift(S)
    low_bank(S)


def paving(S, name, x0, x1, z, y0=-1.3, y1=3.6, step=1.7):
    """Level stone she runs on: slabs with a pale front edge."""
    with S.part(name, floor=1, sun=0) as p:
        r = p.rng = random.Random(name)
        face(p, [(x0, y0, z - .02), (x1, y0, z - .02), (x1, y1, z - .02), (x0, y1, z - .02)], V + "joint", UP)
        n = max(1, round((x1 - x0) / step))
        for j, (a, b) in enumerate(((y0, -.1), (-.1, 1.5), (1.5, y1))):
            for i in range(n + 1):
                u, v = max(x0, x0 + step * (i - (.5 if j % 2 else 0)) + .02), min(x1, x0 + step * (i + 1 - (.5 if j % 2 else 0)) - .02)
                if v - u > .1:
                    face(p, [(u, a + .02, z), (v, a + .02, z), (v, b - .02, z), (u, b - .02, z)], V + r.choice(("step", "step", "step_b")), UP)
        p.box(x0, x1, y0, y0 + .1, z - .34, z, V + "block_a", skip="kt")
        patch(p, [(x0, z - .085), (x1, z - .085), (x1, z), (x0, z)], y0, V + "step_hl", .012)


def high_bank(S):
    """The river wall of the town and the lane on it, the steps, the foot of the gate house."""
    paving(S, "lane at the gate", -8, 6, 13.0)
    paving(S, "floor of the gate house", 10, 18, 15.0)
    with S.part("steps to the gate house", floor=1, sun=0) as p:
        for i in range(8):                                                 # quarter steps; she runs through their middle
            x, z = 6 + .5 * i, 13 + .25 * (i + 1)
            p.box(x - .25 if i else 6, 10.0, -1.3, 3.2, z - .25, z, V + "step_b", skip="kbr", top=V + "step")
            patch(p, [(x - .25 if i else 6, z - .07), (10, z - .07), (10, z), (x - .25 if i else 6, z)], -1.3, V + "step_hl", .01)
    with S.part("river wall", sun=0) as p:
        p.rng = random.Random(2)
        K.stone(p, -8, 18, WATER - .2, 12.68, -1.22, 1.0, K.BLOCKS, .12, long=1.3, fine=.25)
        K.stone(p, 6, 18, 12.68, 13.0, -1.22, .4, K.BLOCKS, .0, long=2, fine=0)
        K.stone(p, 10, 18, 13.0, 14.68, -1.2, .84, K.BLOCKS, .1, long=1.3, fine=.25)
        p.extrude([(6, 13.0), (10, 13.0), (10, 14.7)], "xz", -1.2, -1.1, V + "block_c", back=False)
        for j in range(17):                                                # its right side, seen from the bridge
            z = WATER - .2 + (14.7 - WATER) * j / 17
            for i in range(5):
                a, b = max(-1.2, -1.2 + 1.5 * (i - (.5 if j % 2 else 0))), min(5.4, -1.2 + 1.5 * (i + 1 - (.5 if j % 2 else 0)))
                b > a and face(p, [(18, a + .03, z + .03), (18, b - .03, z + .03), (18, b - .03, z + .94), (18, a + .03, z + .94)], V + p.rng.choice(("block_c", "block_d", "block_c")), RIGHT)
        face(p, [(17.99, -1.2, WATER - .2), (17.99, 5.4, WATER - .2), (17.99, 5.4, 14.7), (17.99, -1.2, 14.7)], V + "joint", RIGHT)
    with S.part("town wall", sun=0, cast=0) as p:                          # it closes the lane behind, with a tiled top
        p.rng = random.Random(3)
        K.stone(p, -8, 9.6, 13, 16.2, 3.2, .9, K.DARK_BLOCKS, .1, long=1.4, fine=.2)
        clay(p, (-8, 2.6, 16.1), (9.7, 2.6, 16.1), (9.7, 3.5, 16.7), (-8, 3.5, 16.7), 2, 42, hl=.2, fine=False)
        K.ridge(p, (-8, 3.5, 16.7), (9.7, 3.5, 16.7), .22, .5, ends=(0, 1))
        K.bush(p, 8.7, 3.05, 15.5, .7, .8, 34, .24, 5)
    with S.part("stone with the name", **DARK) as p:                       # the name of the bridge, where one comes to it
        p.rng = random.Random(4)
        x, y = 4.35, 2.1
        p.box(x - .78, x + .78, y - .1, y + .7, 13.0, 13.34, V + "block_b", skip="kb")
        L = [(x - .52, 13.34), (x + .52, 13.34), (x + .56, 15.2), (x + .34, 15.62), (x - .22, 15.70), (x - .55, 15.3)]
        p.extrude(L, "xz", y, y + .45, V + "step_b", side=V + "block_b", back=False)
        patch(p, [(x - .50, 15.2), (x - .20, 15.60), (x + .32, 15.53), (x + .28, 15.62), (x - .22, 15.68), (x - .54, 15.3)], y, V + "step_hl", .008)
        patch(p, rect(x - .40, x + .40, 13.95, 15.1), y, V + "block_d", .010)
        K.mossy(p, x - .78, x + .78, 13.0, 13.2, y - .11, p.rng); K.mossy(p, x - .5, x + .1, 13.34, 13.62, y - .02, p.rng)
    with S.part("stone with the name, its sign", sun=0, cast=0, line=0, reads=1) as p:
        rain(p, 4.35, 14.52, 2.1, .76, V + "step_hl", .02)


def arch(cx, z0, w, h, o=0.0, n=8):
    return [(cx - w - o, z0), (cx + w + o, z0)] + [(cx + (w + o) * math.cos(t * math.pi / n), z0 + h - w + (w + o) * math.sin(t * math.pi / n)) for t in range(n + 1)]


def drain(p, cx, z0, w, h, y, a, b):
    """An old opening for the water of the town, with a grille. a, b: the rows of its wedge stones."""
    patch(p, arch(cx, z0, w, h, .30), y, V + "joint", .03); patch(p, arch(cx, z0, w, h), y, V + "mk_hole", .05)
    q = lambda t, u: (cx - u * math.cos(t), z0 + h - w + u * math.sin(t))
    for i in range(9):
        s, e = math.pi * i / 9 + .02, math.pi * (i + 1) / 9 - .02
        patch(p, [q(s, w + .02), q(e, w + .02), q(e, w + .28), q(s, w + .28)], y, (a, b)[i % 2], .045)
    for s in (-1, 1):
        k = max(1, round((h - w) / .6))
        for i in range(k):
            u, v = z0 + (h - w) * i / k, z0 + (h - w) * (i + 1) / k
            x = sorted((cx + s * (w + .02), cx + s * (w + .28)))
            patch(p, rect(*x, u + .02, v - .02), y, (b, a)[i % 2], .045)
    n = max(3, round(w / .22))
    for i in range(n):
        x = cx - w + 2 * w * (i + .5) / n
        patch(p, rect(x - .04, x + .04, z0, z0 + h - w + math.sqrt(max(0, w * w - (x - cx) ** 2)) - .02), y, V + "iron", .07)
    for t in (.3, .62):
        patch(p, rect(cx - w, cx + w, z0 + h * t - .04, z0 + h * t + .04), y, V + "iron", .078)


def iron_ring(p, x, z, y, r=.19):
    """A ring to moor at, in a plate."""
    patch(p, rect(x - .11, x + .11, z + r * .5, z + r * .5 + .24), y, V + "iron", .03)
    K.band(p, [(x + r * math.cos(t * math.tau / 12), z + r * math.sin(t * math.tau / 12)) for t in range(13)], [.07] * 13, y - .05, V + "line")
    K.band(p, [(x + r * math.cos(t * math.tau / 12), z + r * math.sin(t * math.tau / 12)) for t in range(13)], [.04] * 13, y - .06, V + "mk_steel")


def gauge(p, x, z0, z1, y):
    """A board that shows how high the river stands: pale wood, short thin marks on one side, and a number of strokes at every fourth of them."""
    p.box(x - .17, x + .17, y - .07, y, z0, z1, V + "mk_2_d", skip="kb")
    patch(p, rect(x - .15, x - .11, z0, z1 - .04), y - .07, V + "mk_2", .006)
    k, step = int((z1 - z0 - .1) / .25), .25
    for i in range(1, k + 1):
        z, far = z0 + step * i, i % 4 == 0
        patch(p, rect(x - .17, x - (-.01 if far else .07), z - .014, z + .014), y - .07, V + "mk_10_d", .010)
        if far:
            for j in range(i // 4):
                patch(p, rect(x + .035 + .030 * j, x + .050 + .030 * j, z - .07, z + .07), y - .07, V + "mk_10_d", .012)


def river_side(S):
    """What one sees of the town wall from the hatch and from the barge: a barred opening high up, a drain at the water, a ring, flood marks, ivy from above."""
    y = -1.25
    with S.part("river wall, openings", **DARK) as p:
        p.rng = random.Random(21)
        a, b = V + "block_hl", V + "block_b"
        drain(p, 15.0, 9.9, .78, 2.5, y, V + "block_b", V + "block_a")
        p.box(13.7, 16.3, y - .26, y, 9.62, 9.9, V + "step_b", skip="k"); patch(p, rect(13.72, 16.28, 9.82, 9.89), y - .26, V + "step_hl")
        drain(p, 14.7, WATER - .1, 1.05, 2.9, y, V + "block_b", V + "block_a")
        iron_ring(p, 17.4, 3.2, y)
        gauge(p, 16.72, WATER - .1, 2.7, y)
    with S.part("river wall, a boat in its slings", **DARK) as p:           # out of the water, under two beams in the wall
        p.rng, p.see = random.Random(23), FRONT
        a, b, z, o = 10.9, 16.1, 4.75, y - .62
        for x in (12.0, 15.0):
            p.box(x - .15, x + .15, y - .95, y, 6.55, 6.85, BEAM_B, skip="k")
        L = [(a, z + .22), (a + .30, z - .34), (a + 1.1, z - .86), (b - 1.1, z - .86), (b - .30, z - .34), (b, z + .22), (b - .50, z + .02), (a + .50, z + .02)]
        patch(p, L, o, V + "boat", 0)
        patch(p, [(a, z + .22), (a + .24, z - .24), (b - .24, z - .24), (b, z + .22), (b - .50, z + .02), (a + .50, z + .02)], o, V + "boat_b", .01)
        patch(p, [(a, z + .22), (a + .46, z - .06), (b - .46, z - .06), (b, z + .22), (b - .50, z + .02), (a + .50, z + .02)], o, V + "warm_hl", .02)
        p.wire([(a + .62, o - .03, z - .55), (b - .62, o - .03, z - .55)], .6)
        for x in (12.0, 15.0):
            patch(p, rect(x - .05, x + .05, z - .87, 6.55), o, V + "rope", .03)
    with S.part("river wall, a lamp behind the bars", sun=0, cast=0, line=0) as p:
        O = lambda a, b: [(15.0 + a * math.cos(k * math.tau / 12), 10.95 + b * math.sin(k * math.tau / 12)) for k in range(12)]
        patch(p, rect(14.985, 15.015, 11.3, 12.3), y, V + "iron", .054); patch(p, O(.30, .38), y, V + "lan_rib", .056); patch(p, O(.20, .28), y, V + "lan", .060); patch(p, O(.11, .16), y, V + "lan_hot", .064)
        patch(p, rect(14.86, 15.14, 11.29, 11.37), y, V + "iron", .066); patch(p, rect(14.88, 15.12, 10.53, 10.60), y, V + "iron", .066)
    with S.part("river wall, weather", sun=0, cast=0, line=0) as p:
        p.rng = random.Random(22)
        for x, z, h in ((14.3, 9.6, 1.6), (15.4, 9.6, 2.6), (15.8, 9.6, 1.0), (13.0, 14.6, 1.8), (16.6, 14.6, 1.2)):
            streak(p, x, z, y - .02, h * .7, V + "block_sh")
    with S.part("river wall, ivy", sun=0, cast=0) as p:
        for x, z, w, h, n in ((17.2, 14.1, .75, .65, 34), (16.9, 13.0, .5, .7, 28), (17.4, 12.0, .36, .6, 18), (12.9, 8.6, .6, .8, 30), (13.1, 7.5, .36, .6, 18), (17.5, 5.3, .42, .8, 24), (17.45, 4.2, .3, .5, 14), (9.6, 9.6, 1.0, .6, 40), (9.2, 8.4, .6, .8, 30), (9.9, 7.3, .36, .6, 18)):
            K.bush(p, x, y - .06, z, w, h, n, .24, int(x * 7 + z))


WILLOW = [(5.20, 12.95), (5.42, 13.30), (5.40, 14.20), (5.48, 15.20), (5.58, 16.00), (5.42, 16.90), (4.95, 17.75), (4.25, 18.55), (3.55, 19.05), (2.75, 19.26), (1.95, 19.22), (1.30, 18.98),
          (1.95, 19.36), (2.70, 19.44), (3.02, 19.50), (2.30, 19.86), (1.66, 20.06), (2.42, 20.02), (3.42, 19.66), (4.38, 19.08), (4.95, 18.50), (5.28, 18.08),
          (5.18, 18.90), (4.86, 19.80), (4.60, 20.60), (4.52, 21.30), (4.82, 20.66), (5.20, 19.86), (5.58, 19.02), (5.84, 18.22), (6.05, 17.84),
          (6.48, 18.38), (6.98, 19.06), (7.36, 19.80), (7.62, 20.70), (7.58, 19.86), (7.50, 19.60), (8.06, 19.80), (8.52, 19.74), (8.98, 19.46),
          (8.50, 19.58), (8.06, 19.60), (7.46, 19.30), (7.20, 18.80), (6.84, 18.02), (6.48, 17.20), (6.34, 16.40), (6.20, 15.40), (6.22, 14.30), (6.32, 13.50), (6.66, 12.95)]


def willow(S):
    """An old willow leans out of the lane over the wall. Trunk and branches are one body with one outline, and every branch runs out to a point among the leaves. Its strands hang still and only breathe."""
    y = 2.62
    with S.part("willow, trunk", sun=0, cast=0) as p:
        p.rng = random.Random(30)
        p.extrude(WILLOW, "xz", y, 3.0, V + "beam_b", side=V + "beam_d", back=False)
    with S.part("willow, bark", sun=0, cast=0, line=0) as p:               # its shady side, and strokes of the brush along trunk and branches
        p.rng = random.Random(31)
        patch(p, [(6.64, 12.97), (6.30, 13.50), (6.20, 14.30), (6.18, 15.40), (6.32, 16.40), (6.46, 17.20), (6.82, 18.02), (7.18, 18.80), (7.42, 19.24), (6.98, 18.66), (6.56, 17.98), (6.14, 17.20), (5.98, 16.40), (5.92, 15.40), (5.96, 14.30), (6.00, 13.50), (6.04, 12.97)], y, V + "beam_d", .006)
        patch(p, [(5.84, 18.20), (5.58, 19.00), (5.20, 19.84), (4.84, 20.60), (5.02, 19.94), (5.34, 19.06), (5.56, 18.16), (5.72, 17.70), (6.02, 17.84)], y, V + "beam_d", .006)
        for L in ([(5.56, 13.3), (5.54, 14.2), (5.62, 15.1)], [(5.74, 13.1), (5.72, 13.9), (5.76, 14.5)], [(5.72, 15.3), (5.80, 16.1), (5.70, 16.8), (5.36, 17.5)], [(5.60, 17.5), (5.20, 18.1), (4.60, 18.7)], [(6.00, 16.9), (6.36, 17.7), (6.76, 18.4)], [(4.20, 18.84), (3.50, 19.32), (2.90, 19.58)], [(5.40, 18.5), (5.16, 19.3), (4.90, 20.0)]):
            K.band(p, L, [.02, *[.045] * (len(L) - 2), .015], y - .012, V + "grain")
        for L in ([(5.46, 13.5), (5.45, 14.2), (5.53, 15.2), (5.62, 16.0)], [(5.20, 17.45), (4.90, 17.95), (4.32, 18.62)]):
            K.band(p, L, [.02, *[.05] * (len(L) - 2), .02], y - .014, V + "beam_hl")
        K.mossy(p, 5.36, 6.50, 13.0, 13.34, y - .02, p.rng)
    r = random.Random(33)
    with S.part("willow, crown", line=.7, sun=0, cast=0) as p:             # behind the branches, and before their ends
        for x, z, w, h, n in ((4.7, 20.75, 1.9, .9, 46), (7.0, 20.35, 1.6, .8, 38), (2.7, 20.15, 1.35, .7, 30)):
            K.bush(p, x, 3.1, z, w, h, n, .32, int(x * 9), deep=.5)
        for x, z, w, h, n in ((4.55, 21.0, .95, .50, 20), (7.75, 20.45, .80, .50, 18), (1.75, 20.0, .72, .42, 16), (8.75, 19.62, .42, .30, 10), (1.45, 19.15, .40, .28, 10)):
            K.bush(p, x, 2.52, z, w, h, n, .30, int(x * 11), deep=.1)
    tops = [(1.5 + 7.0 * (i + r.uniform(-.3, .3)) / 39, r.uniform(20.2, 21.5)) for i in range(40)]
    for g in range(4):
        with S.part(f"willow, strands {g}", swing=(20.0, .020, 4.6 + g * .7, g * 1.3), line=0, sun=0, cast=0) as p:
            for i in range(g, 40, 4):
                x, z = tops[i]
                z -= .5 + .5 * abs(x - 5) * .4
                long = r.uniform(2.7, 5.0) * (1 - .05 * abs(x - 4.5))
                y = 2.3 + .04 * i if i % 3 else 2.3 + .005 * i             # some of them before the branches, most behind
                row = V + ("leaf_c", "leaf_a", "leaf_c", "leaf_b")[(i // 4) % 4]
                bend = r.uniform(-.25, .25)
                P = [(x + bend * (t / 6) ** 2, z - long * t / 6) for t in range(7)]
                K.band(p, P, [.05, .05, .045, .04, .035, .03, .02], y, row)
                m = int(long / .27)
                for k in range(m):                                         # narrow leaves that hang to both sides
                    t = (k + .6) / m
                    a, b = x + bend * t * t, z - long * t
                    s = 1 if k % 2 else -1
                    l = .42 * (1 - .45 * t)
                    face(p, [(a, y - .004, b + .02), (a + s * l * .42, y - .004, b - l * .45), (a + s * l * .30, y - .004, b - l), (a + s * .02, y - .004, b - l * .35)], row)


# ================================================================== the landing and the boat
def net(p, a, b, z, y, base):
    """A fishing net folded over the bar of a low trestle to dry. Its folds lie close on each other, the corks of its upper edge hang in front."""
    for x in (a + .28, b - .28):
        for s in (-1, 1):
            timber(p, (x + s * .24, y + .16, base), (x, y + .16, z + .02), .09, BEAM_D, hl=False, much=.2)
    p.box(a - .16, b + .16, y + .08, y + .22, z - .05, z + .07, BEAM, skip="k")
    r, n = random.Random(7), 9
    X = [a + (b - a) * i / n for i in range(n + 1)]
    Z = [z - .66 - (.20 if i % 3 == 1 else .06) - r.uniform(0, .08) for i in range(n + 1)]
    body = [(X[0] + .02, z + .10), (X[0] + .3, z + .15), (X[-1] - .4, z + .14), (X[-1], z + .09)] + [(X[i] + (.05 if i == 0 else -.05 if i == n else 0), Z[i]) for i in range(n, -1, -1)]
    p.extrude(body, "xz", y - .02, y + .06, V + "mk_10_d", side=V + "mk_dark", back=False)
    for i in range(1, n):                                                  # its folds
        K.band(p, [(X[i] + .04, z + .10), (X[i] - .03, z - .26), (X[i], Z[i] + .05)], [.02, .05, .02], y - .034, V + ("mk_dark" if i % 2 else "mk_10"))
    lo = lambda x: min((Z[i] + (Z[i + 1] - Z[i]) * (x - X[i]) / (X[i + 1] - X[i]) for i in range(n) if X[i] <= x <= X[i + 1]), default=z)
    for s in (-1, 1):                                                      # its meshes
        for k in range(-7, 24):
            u0, P = a + .105 * k + .05, []
            for j in range(33):
                u, v = u0 + s * .105 * j / 4, z + .10 - .03 * j
                if a + .04 < u < b - .04 and v > lo(u) + .03:
                    P.append((u, v))
            if len(P) > 3:
                K.band(p, [P[0], P[-1]], [.020, .020], y - .046 - (.004 if s > 0 else 0), V + "mk_10_l")
    for i in range(6):                                                     # corks on the rope of its edge
        u = a + .2 + (b - a - .4) * i / 5
        v = lo(u)
        patch(p, [(u + .095 * math.cos(k * math.tau / 7), v + .07 * math.sin(k * math.tau / 7)) for k in range(7)], y - .03, V + ("mk_1_d" if i % 3 == 1 else "mk_10_l"), .03)


def coil(p, x, y, z, r=.34):
    """A rope laid down in three turns, one on the other."""
    O = lambda w, h, c: [(x + w * math.cos(t * math.tau / 14), c + h * math.sin(t * math.tau / 14)) for t in range(14)]
    K.band(p, [(x + r * .8, z + .03), (x + r * 1.5, z + .02), (x + r * 2.1, z + .05)], [.07, .07, .05], y + .01, V + "band_straw")
    for i, k in enumerate((1.0, .95, .88)):
        c = z + .09 + .085 * i
        patch(p, O(r * k + .018, .118, c), y, V + "line", .010 * i); patch(p, O(r * k, .10, c), y, V + ("band_straw", "mk_10_l", "band_straw")[i], .004 + .010 * i)
    patch(p, O(r * .56, .050, z + .275), y, V + "mk_10_d", .032)


def landing(S):
    """The landing at the foot of the tower: a net over a trestle, a ring, a coil of rope, two poles on the planks, and the board that shows where the boat goes."""
    from rainbridge_under import FACE
    with S.part("landing, top", floor=1, sun=0) as p:
        p.rng = random.Random(90)
        planks(p, 81.0, 86.0, -1.0, -1.4, 1.1, .3, .8)
    with S.part("landing, piles", sun=0) as p:
        p.rng = random.Random(91)
        for x in (81.4, 83.5, 85.6):
            K.pile(p, x, -1.0, WATER - .2, -1.3, .34, moss=.3)
        beam(p, 81.1, 85.9, -1.22, -1.0, -1.62, -1.44, BEAM_D, much=.3)
    with S.part("landing, wall", **DARK) as p:
        p.rng = random.Random(97)
        iron_ring(p, 81.95, .45, FACE, .22)
        for x, z, w, h, n in ((85.4, 6.2, .5, .7, 28), (85.6, 5.1, .32, .6, 18), (81.2, 6.5, .5, .35, 22)):
            K.bush(p, x, FACE - .14, z, w, h, n, .23, int(x * 7))
    with S.part("landing, net", **DARK) as p:
        p.rng = random.Random(99)
        net(p, 82.75, 84.55, .18, .56, -1.0)
    with S.part("landing, coil", **DARK) as p:
        coil(p, 81.75, .42, -1.0)
    with S.part("landing, old boats' poles", **DARK) as p:                 # two punting poles lie at the foot of the wall
        timber(p, (81.3, .92, -.95), (85.55, 1.02, -.95), .08, V + "bamboo", hl=False, much=0); timber(p, (82.2, .84, -.95), (85.85, .80, -.95), .08, V + "bamboo", hl=False, much=0)
    with S.part("landing, board with the arrow", when=1, **DARK) as p:     # up: the boat is a lift. Turned round she comes down with it, and nobody has to be told
        x, z, y = 85.42, 1.55, FACE - .05
        p.box(x - .46, x + .46, y - .08, y, z - .92, z + .92, V + "board_dark", skip="kb")
        for a, b in ((-.45, -.16), (-.14, .14), (.16, .45)):
            patch(p, rect(x + a, x + b, z - .90, z + .90), y - .08, V + "board_b", .006)
        for h in (-.70, .70):
            patch(p, rect(x - .45, x + .45, z + h - .05, z + h + .05), y - .08, V + "board_c", .010)
    with S.part("landing, the arrow", when=1, only="air", **DARK) as p:    # the water shows the board without it, for there it would point down
        p.mark([(x + .80 * a, z + .76 * b) for a, b in ((-.13, -.76), (.13, -.74), (.12, .10), (.40, .08), (.01, .84), (-.40, .10), (-.13, .10))], y - .08, V + "white", .016)


def lift(S):
    """The boat that hangs from a crane: it is the lift, and it is empty."""
    z, a, b = -1.0, 86.05, 89.95
    with S.part("lift, the boat", lift=0) as p:
        p.rng, p.see = random.Random(92), FRONT
        for i in range(6):
            u, v = a + (b - a) * i / 6, a + (b - a) * (i + 1) / 6
            face(p, [(u + .015, -1.1, z), (v - .015, -1.1, z), (v - .015, 1.0, z), (u + .015, 1.0, z)], V + ("warm", "plank_b")[i % 2], UP)
        L = [(a - .02, z + .16), (a + .22, z - .32), (a + .8, z - .80), (b - .8, z - .80), (b - .22, z - .32), (b + .02, z + .16)]
        patch(p, [L[0], *L[1:5], L[5], (b - .30, z + .02), (a + .30, z + .02)], -1.12, V + "boat", 0)
        patch(p, [(a - .02, z + .16), (a + .19, z - .28), (b - .19, z - .28), (b + .02, z + .16), (b - .30, z + .02), (a + .30, z + .02)], -1.12, V + "boat_b", .02)
        patch(p, [(a + .01, z + .15), (a + .32, z - .06), (b - .32, z - .06), (b - .01, z + .15), (b - .30, z + .02), (a + .30, z + .02)], -1.12, V + "warm_hl", .03)
        K.grain(p, lambda u, o: (a + .5 + u, -1.15, z - .26 + o), b - a - 1, .18, 1.4)
        p.wire([(a + .45, -1.145, z - .52), (b - .45, -1.145, z - .52)], .6)
        for x in (a + 1.0, b - 1.0):                                       # the slings that carry it
            patch(p, [(x - .07, z + .02), (x + .07, z + .02), (x + .07, z - .80), (x - .07, z - .80)], -1.12, V + "rope", .045)
        p.box(a + .62, b - .62, .96, 1.04, z, z + .22, V + "boat_b", skip="kb")       # shorter than the boat is, so it never looks out past the bow
    with S.part("lift, drum", lift=0, turn=(88.0, .4, 15.2, -math.degrees(1 / .55))) as p:
        p.cyl((88.0, .0, 15.2), (88.0, .7, 15.2), .55, BEAM, 16)
        for t in range(4):
            K._bar(p, (88.0, -.01, 15.2), (88.0 + .5 * math.cos(t * math.pi / 2), -.01, 15.2 + .5 * math.sin(t * math.pi / 2)), .09, BEAM_D)
    with S.part("lift, rope", lift=0, turn=(88.0, .3, 15.2, 0), hang=13.2, line=0) as p:
        p.box(87.96, 88.04, .28, .32, 2.0, 15.2, V + "rope")
    with S.part("lift, four ropes", lift=0, line=0) as p:
        for x in (a + 1.0, b - 1.0):
            for y in (-1.0, .9):
                K._bar(p, (x, y, -1.0), (88.0, .28, 2.0), .06, V + "rope")
        face(p, [(88.0 + .12 * math.cos(t), .26, 2.0 + .12 * math.sin(t)) for t in range(7)], V + "iron")
    with S.part("who stands in the boat", lift=0, only="water", line=0) as p:      # he looks over the water to the left. Under the hat one sees no face
        x, y = 89.36, .45
        for s in (-1, 1):
            patch(p, rect(x + s * .16 - .10, x + s * .16 + .10, -1.0, -.30), y, V + "mk_dark", 0)
        patch(p, [(x - .30, .44), (x + .30, .44), (x + .24, .86), (x - .24, .86)], y, V + "line", .03)
        cape(p, x, y - .03, .62, 1.36, 3, rows=(V + "mk_10", V + "mk_10_d", V + "mk_dark", V + "mk_straw", V + "mk_10"))
        K._bar(p, (x - .80, y - .12, -1.0), (x - .72, y - .12, 1.55), .07, V + "mk_10")
        patch(p, [(x - .72, .12), (x - .42, .24), (x - .40, .10), (x - .72, .0)], y, V + "mk_10_d", .10)
        small_lamp(p, x - .74, y - .14, 1.06, .20, .28)
    with S.part("crane", **DARK) as p:
        p.rng = random.Random(93)
        beam(p, 86.1, 86.4, 1.6, 1.9, -1.2, 16, BEAM_B); beam(p, 89.6, 89.9, 1.6, 1.9, 8, 16, BEAM_B)
        beam(p, 85.9, 90.6, 1.2, 1.6, 15.7, 16.1, BEAM); beam(p, 85.9, 90.6, -.4, -.1, 15.7, 16.0, BEAM)
        beam(p, 86.3, 89.7, 1.55, 1.75, 11.0, 11.25, BEAM_D, much=.4)
        timber(p, (86.3, 1.6, 13.7), (87.6, 1.6, 15.7), .22, BEAM_D, hl=False, much=.3); timber(p, (89.7, 1.6, 13.7), (88.4, 1.6, 15.7), .22, BEAM_D, hl=False, much=.3)
        for x, to in ((87.5, 1), (88.5, -1)):
            p.box(x - .06, x + .06, .1, .6, 15.1, 15.7, V + "iron", skip="k")
    K.roof(S, "crane roof", K.frame(0, 0), 86.1, 91.0, -1.6, 3.0, 16.2, 18.0, 4, 9, .7, 9, ends=(0, 1), fine=.4)
    lantern(S, "crane, lantern", 89.9, .9, 15.5, .95)


def low_bank(S):
    """The low bank: the small house of a fisherman with a light in its window, a bench and a basket before it, and beside it the wall of his garden. The last of the
    bank stands forward as a pier, as far as the wall at the joint does (art/blender/area_gate.py: front at -1.8, its sill .14 high), so edge, stones and water
    run on without a step. The house ends before that wall begins: nothing of it is cut."""
    Q, AT, T = -1.83, 94.5, 9.03                                           # a finger before that sill and over it, so its corner lies inside this stone
    paving(S, "low bank", 90, AT, 9.0)
    with S.part("low bank, pier", floor=1, sun=0) as p:
        p.box(AT, 98, Q, Q + .3, 8.88, T, V + "step_hl", skip="tk", left=V + "step_b")
        p.wire([(AT, Q, T + .005), (AT, 3.98, T + .005)], .8)
    with S.part("low bank, pier, its top", floor=1, sun=0, line=0) as p:
        face(p, [(AT, Q, T), (98, Q, T), (98, 4.4, T), (AT, 4.4, T)], V + "step", UP)
    with S.part("low bank, pier of stone", sun=0) as p:
        p.rng = random.Random(94)
        K.stone(p, AT, 98, WATER - .2, 8.88, Q + .02, .72, K.BLOCKS, .3, long=1.0, fine=.25)
        face(p, [(AT + .01, Q + .02, WATER - .2), (AT + .01, -1.2, WATER - .2), (AT + .01, -1.2, 8.9), (AT + .01, Q + .02, 8.9)], V + "joint", LEFT)
        for j in range(15):
            a, b = WATER - .2 + 11.08 * j / 15, WATER - .2 + 11.08 * (j + 1) / 15
            face(p, [(AT, Q + .02, a + .03), (AT, -1.2, a + .03), (AT, -1.2, b - .03), (AT, Q + .02, b - .03)], V + ("block_c", "block_d")[j % 2], LEFT)
    with S.part("low bank, wall", sun=0) as p:
        p.rng = random.Random(95)
        K.stone(p, 90, AT, WATER - .2, 8.68, -1.22, 1.0, K.BLOCKS, .12, long=1.3, fine=.25)
        for j in range(10):                                                # its left side, seen from the landing
            z = WATER - .2 + 10.6 * j / 10
            for i in range(5):
                u, v = max(-1.2, -1.2 + 1.5 * (i - (.5 if j % 2 else 0))), min(5.4, -1.2 + 1.5 * (i + 1 - (.5 if j % 2 else 0)))
                v > u and face(p, [(90, u + .03, z + .03), (90, v - .03, z + .03), (90, v - .03, z + 1.03), (90, u + .03, z + 1.03)], V + p.rng.choice(("block_c", "block_d", "block_d")), LEFT)
        face(p, [(90.01, -1.2, WATER - .2), (90.01, 5.4, WATER - .2), (90.01, 5.4, 8.7), (90.01, -1.2, 8.7)], V + "joint", LEFT)
        K.stone(p, 85.9, 90, WATER - .2, 8.4, 1.9, 1.0, K.DARK_BLOCKS, .1, long=1.3, fine=.2)
    with S.part("low bank, openings", **DARK) as p:
        p.rng = random.Random(98)
        drain(p, 92.75, WATER - .1, .95, 2.7, -1.25, V + "block_b", V + "block_a"); gauge(p, 90.95, WATER - .1, 2.7, -1.25)
        for x, y, z, w, h, n in ((90.9, -1.34, 8.1, .7, .6, 32), (90.6, -1.34, 7.0, .4, .7, 22), (95.0, Q - .1, 8.2, .46, .42, 20)):
            K.bush(p, x, y, z, w, h, n, .24, int(x * 7 + z))
    with S.part("low bank, garden wall", **DARK) as p:                     # it runs on behind the wall at the joint
        p.rng = random.Random(89)
        K.stone(p, 94.2, 102, 9.0, 10.9, 4.3, .9, K.DARK_BLOCKS, .15, long=1.3, fine=.2)
        clay(p, (94.3, 3.9, 10.85), (102, 3.9, 10.85), (102, 4.6, 11.3), (94.3, 4.6, 11.3), 1, 19, hl=.2, fine=False)
        K.ridge(p, (94.3, 4.6, 11.3), (102, 4.6, 11.3), .18, .5, ends=(0, 0))
        for x, h, n in ((95.6, .9, 30), (97.1, 1.2, 36)):
            K.bush(p, x, 4.9, 11.7 + .3 * h, 1.0, h, n, .32, int(x), deep=.3)
    with S.part("low bank, house", **DARK) as p:
        r = p.rng = random.Random(96)
        Y, E = 4.0, 94.5
        boards(p, 91.2, E, 9.0, 14.2, Y, step=.9, much=.2)
        face(p, [(E, Y, 9.0), (E, 8.0, 9.0), (E, 8.0, 14.2), (E, Y, 14.2)], V + "board_d", RIGHT)
        for x in (91.2, E - .32):
            beam(p, x, x + .32, Y - .28, Y, 9.0, 14.2, BEAM_B, much=.4, skip="kbt")
        beam(p, 91, E + .2, Y - .3, Y, 13.6, 14.0, BEAM, much=.4)
        a, b, c, d = 91.85, 93.85, 10.5, 12.5                              # the window is lit: here somebody is at home
        patch(p, rect(a, b, c, d), Y, V + "lan_hot", .02); patch(p, rect(a, b, c, d - .5), Y, V + "lan_warm", .026); patch(p, rect(a + .5, b - .3, c, d - 1.1), Y, V + "lan_core", .030)
        patch(p, [(92.72, c), (93.32, c), (93.40, c + .22), (93.24, c + .44), (92.80, c + .44), (92.64, c + .22)], Y, V + "mk_dark", .034); patch(p, [(92.66, c + .34), (92.46, c + .44), (92.42, c + .38), (92.66, c + .18)], Y, V + "mk_dark", .034)
        for i in range(5):
            u = a + (b - a) * i / 4
            p.box(u - .035, u + .035, Y - .12, Y - .04, c, d, BEAM_D, skip="kbt")
        for v in (c, c + .68, c + 1.36, d):
            p.box(a - .06, b + .06, Y - .16, Y - .04, v - .04, v + .04, BEAM, skip="k")
        beam(p, 91.5, 93.9, Y - 1.1, Y - .5, 9.52, 9.66, BEAM, much=.5, skip="k")      # a bench and a basket on it
        for x in (91.7, 93.6):
            p.box(x - .07, x + .07, Y - 1.0, Y - .6, 9.0, 9.52, BEAM_D, skip="kt")
        p.lathe(92.3, Y - .8, [(.24, 9.66), (.34, 10.02)], V + "mk_10", 11)
    K.roof(S, "low bank, roof", K.frame(0, 0), 90.7, 94.95, 2.6, 9, 14.2, 17.2, 6, 8, .6, 11, ends=(1, 1), fine=.4)
    lantern(S, "low bank, lantern", 94.35, 2.6, 13.6, 1.0)
