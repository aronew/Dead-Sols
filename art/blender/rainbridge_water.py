"""The evening that only the water under the rain bridge still has: a lit gallery behind the piers, seven open stalls, and a crowd that walks against her.
rainbridge.py calls build(S). In the air nothing is left of it but stumps and a few boards.

Each open stall stands below a shut one of the street and has the same board (rainbridge_trades.py). Between two stalls it is night, with a string of lamps.
The gallery lies low over the river, so that the water shows everybody on it from the feet to over the head, right under the stones she runs on.
Before the moon the gallery is empty but for those who walk, and a row of open umbrellas hangs over them, as in the hall above.
"""
import math
import random

import village_kit as K
from rainbridge_trades import STALLS, board, lay
from village_kit import BEAM, BEAM_D, DOWN, FRONT, V, WATER, beam, face, patch, timber

R = "rainbridge_"
T, Q = V + "then_", R + "then_"
FLOOR, M0, M1 = .50, 6.5, 8.8                                              # its floor, its front edge, and the depth of the counters
LEFT_OVER = ((22.2, 24.6, 1, 1), (33.6, 37.4, 0, 1), (51.0, 53.2, 1, 1), (63.4, 65.8, 0, 0))      # what has not fallen yet: from x to x, with a railing, with its floor
HOW = dict(sun=0, cast=0, line=0, only="water")
OPEN = (44.2, 53.8)                                                        # before the moon


def build(S):
    stumps(S)
    gallery(S)
    stalls(S)
    strings(S)
    crowd(S)
    buyers(S)


def stumps(S):
    """What is left of it in the air: stumps in a double row, most of them short and rotten, and at four places a piece of it that has not fallen yet."""
    r = random.Random(17)
    pole = lambda p, x, y, h, l, w=.26: (timber(p, (x + l, y, WATER - .2), (x, y, WATER + h), w, BEAM_D, w * .9, hl=False, much=.5, ends=False),
                                         patch(p, [(x - w / 2, WATER + h - .01), (x - w * .3, WATER + h + r.uniform(.05, .2)), (x, WATER + h + .02), (x + w * .25, WATER + h + r.uniform(.02, .14)), (x + w / 2, WATER + h - .01)], y - w * .45, BEAM_D, .002))
    with S.part("stumps", fog=.26, sun=0, cast=0, only="air") as p:
        p.rng = r
        x = 18.6
        while x < 82:
            whole = any(a - .4 < x < b + .4 for a, b, _, _ in LEFT_OVER)
            for y in (M1, M0):
                if not whole and r.random() < .72:
                    pole(p, x + r.uniform(-.35, .35), y, r.choice((.25, .3, .4, .55, .9)), r.choice((-.3, -.12, .05, .1, .34)))
            x += 2.1
        for a, b, rails, floor in LEFT_OVER:
            for x, y, l in ((a + .2, M1, .1), (b - .3, M1, -.2), (a + .3, M0, -.15), (b - .5, M0, .25)):
                timber(p, (x + l, y, WATER - .2), (x, y, FLOOR - .2), .21, BEAM_D, .2, hl=False, much=.5, ends=False)
            if not floor:                                                  # only two of its beams still lie on the poles, one has slipped
                timber(p, (a - .1, M0 - .05, FLOOR - .25), (b + .3, M0 - .05, FLOOR - .12), .2, BEAM_D, .2, hl=False, much=.4)
                timber(p, (a + .2, M1, FLOOR - .1), (b + .1, M1, WATER + .5), .2, BEAM_D, .2, hl=False, much=.4)
                continue
            p.box(a, b - .35, M0, M1, FLOOR - .22, FLOOR, BEAM, skip="kb", top=V + "plank_c")
            for i, l in enumerate((.10, -.2, .02)):
                p.box(b - .36, b + l, M0 + .7 * i, M0 + .7 * i + .6, FLOOR - .16, FLOOR - .02, BEAM_D, skip="kb")
            if not rails:
                timber(p, (b - 1.1, M0 - .1, FLOOR - .1), (b + .9, M0 - .3, WATER + .1), .3, BEAM, .06, hl=False, much=.5)
                continue
            n = 5                                                          # a railing, its last bar hangs down
            for i in range(n):
                u = a + .14 + .36 * i
                p.box(u - .035, u + .035, M0 + .05, M0 + .12, FLOOR, FLOOR + (.86 if i < 4 else .5), BEAM_D, skip="kb")
            p.box(a, a + 1.36, M0 + .02, M0 + .15, FLOOR + .86, FLOOR + .97, BEAM, skip="k"); p.box(a, a + 1.36, M0 + .03, M0 + .14, FLOOR + .16, FLOOR + .24, BEAM, skip="k")
            timber(p, (a + 1.30, M0 + .05, FLOOR + .90), (b - .30, M0 + .05, FLOOR + .28), .09, BEAM_D, .08, hl=False, much=.3)


def flat(p, a, b, y, c, d, m):
    face(p, [(a, y, c), (b, y, c), (b, y, d), (a, y, d)], m)


def small_lamp(p, x, y, z, q, h):
    """A paper lamp of the market: red, bright in the middle, a dark cap above and below, a tassel."""
    oval = lambda s, d, m: face(p, [(x + q * s * math.cos(k * math.tau / 10), y - d, z + h * s * math.sin(k * math.tau / 10)) for k in range(10)], m)
    oval(1, 0, Q + "red"); oval(.72, .02, Q + "a"); oval(.42, .03, T + "hot")
    for s in (-1, 1):
        a, b = sorted((z + s * h * .88, z + s * h * 1.16))
        flat(p, x - q * .5, x + q * .5, y - .04, a, b, Q + "dark")
    flat(p, x - .04, x + .04, y - .03, z - h * 1.7, z - h * 1.1, Q + "red")


def gallery(S):
    with S.part("market, floor", **HOW) as p:
        x0, x1, x = 18.4, 81.6, 18.4
        while x < x1 + .1:                                                 # its poles, with a slanted one between every second pair
            for y in (M1, M0 + .05):
                flat(p, x - .12, x + .12, y, WATER - .2, FLOOR - .18, Q + "dark"); flat(p, x - .12, x - .05, y - .01, WATER - .2, FLOOR - .18, T + "wood")
            x += 2.1
        face(p, [(x0, M0, FLOOR - .18), (x1, M0, FLOOR - .18), (x1, M1, FLOOR - .18), (x0, M1, FLOOR - .18)], Q + "dark", DOWN)
        flat(p, x0, x1, M0, FLOOR - .20, FLOOR, T + "wood"); flat(p, x0, x1, M0 - .01, FLOOR - .07, FLOOR, T + "band")


def stalls(S):
    """Seven open stalls: a glowing wall with what they sell as large dark shapes before it, a counter with a cloth, somebody behind it, an awning in broad stripes, their board on top."""
    C = dict(a=Q + "sign", b=Q + "dark", c=T + "hot")
    for k, (kind, a, b) in enumerate(STALLS):
        a, b, f, y = a - .1, b + .1, FLOOR, M1
        h, m = f + 3.35, (a + b) / 2
        cloth = R + "goods_" + "abcabca"[k]
        with S.part(f"market, {kind}", **HOW) as p:
            flat(p, a, b, y, f, h, Q + "c"); flat(p, a + .14, b - .14, y - .02, f + .9, h - .1, Q + "a"); flat(p, a + .45, b - .45, y - .03, f + 1.0, h - .45, Q + "b")
            D = dict(a=Q + "shape", b=Q + "shape_b", c=Q + "a")
            n = 2 if kind in ("fans", "cloth") else 3                      # what hangs or stands in the light, above the heads of those who walk past
            for i in range(n):
                u, s = a + (b - a) * (i + .5) / n, (1.0, .82, 1.08)[(i + k) % 3]
                lay(p, kind, u, y - .05, f + 2.36 + (.10, -.04, .04)[i], s, D)
            flat(p, a, b, y - .5, f, f + .92, Q + "dark"); flat(p, a + .06, b - .06, y - .51, f + .02, f + .84, Q + "front"); flat(p, a - .08, b + .08, y - .56, f + .84, f + .98, T + "rail")
            c, d = m - (b - a) * .30, m + (b - a) * .30
            face(p, [(c, y - .58, f + .86), (d, y - .58, f + .86), (d, y - .58, f + .40), (m, y - .58, f + .26), (c, y - .58, f + .40)], cloth)
            u = a + (b - a) * (.24 if k % 2 else .76)                      # who sells: a head and shoulders, a white band round the head
            body = lambda L, m_, o: face(p, [(u + x, y - .3 - o, f + .98 + z) for x, z in L], m_)
            body([(-.42, 0), (.42, 0), (.38, .34), (.16, .50), (-.16, .50), (-.38, .34)], Q + "dark", 0); body([(.19 * math.cos(t * .7), .70 + .23 * math.sin(t * .7)) for t in range(9)], V + "walk_light", .01)
            body([(-.20, .74), (.20, .74), (.16, .96), (-.16, .96)], Q + "dark", .02); body([(-.21, .74), (.21, .74), (.21, .81), (-.21, .81)], T + "core", .03)
            for u in (a + .08, b - .08):
                flat(p, u - .09, u + .09, M0 + 1.1, f, h, T + "wood")
            n, M = 6, M0 + .95
            row = ((Q + "red", Q + "red_b"), (R + "goods_b", Q + "red_b"), (R + "goods_c", Q + "red_b"))[k % 3]
            for i in range(n):
                u, v = a - .25 + (b - a + .5) * i / n, a - .25 + (b - a + .5) * (i + 1) / n
                q = lambda t: t * .94 + m * .06
                face(p, [(u, M, h - .05), (v, M, h - .05), (q(v), M1, h + .62), (q(u), M1, h + .62)], row[i % 2], (0, -1, .6))
                face(p, [(u, M - .01, h - .05), (v, M - .01, h - .05), (v, M - .01, h - .20), ((u + v) / 2, M - .01, h - .34), (u, M - .01, h - .20)], row[i % 2])
                face(p, [(u, M + .01, h - .06), (v, M + .01, h - .06), (v, M1, h - .06), (u, M1, h - .06)], Q + "c", DOWN)
            board(p, kind, m, M - .1, h + 1.02, 1.05, C, Q + "plate", T + "band")
            for u in (a + .15, b - .15):
                small_lamp(p, u, M - .05, h - .62, .22, .30)
        S.shine(m, M1 + .4, f + 1.8, 3.4, V + "glow", .42, only="water")


def strings(S):
    """Between the stalls it is night: a low fence, lamps on a slack line. Over the open place before the moon open umbrellas hang on it."""
    ends = [18.6] + [q for _, a, b in STALLS for q in (a, b)] + [81.4]
    gaps = [(a + .3, b - .3) for a, b in zip(ends[::2], ends[1::2]) if b - a > 1.5]
    with S.part("market, strings of lamps", **HOW) as p:
        for a, b in gaps:
            if a < 49 < b:
                gaps += [(a, OPEN[0]), (OPEN[1], b)]
                continue
            n = max(1, round((b - a) / 1.9))
            top = FLOOR + 3.45
            P = [(a + (b - a) * i / 8, top - .36 * math.sin(math.pi * i / 8)) for i in range(9)]
            K.band(p, P, [.045] * 9, M0 + .92, Q + "dark")
            for i in range(n):
                t = (i + .5) / n
                small_lamp(p, a + (b - a) * t, M0 + .9, top - .36 * math.sin(math.pi * t) - .46, .25, .33)
            for x in (a, b):
                flat(p, x - .07, x + .07, M0 + .95, FLOOR, top + .1, Q + "dark")
            k = max(2, round((b - a) / .8))                                # the fence at its back
            for i in range(k + 1):
                x = a + (b - a) * i / k
                flat(p, x - .04, x + .04, M1, FLOOR, FLOOR + .95, Q + "dark")
            flat(p, a, b, M1 - .01, FLOOR + .82, FLOOR + .92, T + "wood"); flat(p, a, b, M1 - .01, FLOOR + .42, FLOOR + .48, T + "wood")
        a, b = OPEN
        top = FLOOR + 4.05
        K.band(p, [(a + (b - a) * i / 10, top - .30 * math.sin(math.pi * i / 10)) for i in range(11)], [.045] * 11, M0 + .32, Q + "dark")
        for x in (a, b):
            flat(p, x - .08, x + .08, M0 + .35, FLOOR, top + .15, Q + "dark"); flat(p, x - .08, x - .03, M0 + .34, FLOOR, top + .15, T + "wood")
        for i in range(5):
            x, z = a + (b - a) * (i + .5) / 5, top - .30 * math.sin(math.pi * (i + .5) / 5) - .55
            if i % 2:
                small_lamp(p, x, M0 + .28, z + .08, .26, .34)
            else:
                shade(p, x, M0 + .3, z - .30, .86, (Q + "red", Q + "red_b", R + "goods_b")[i // 2])
    S.shine(49, M0 + .6, FLOOR + 3.2, 3.2, V + "glow", .20, only="water")


def shade(p, x, y, z, w, row):
    """An open umbrella, seen from a little below, with light in it."""
    P = [(-1, 0), (-.72, .30), (-.36, .50), (0, .58), (.36, .50), (.72, .30), (1, 0), (.68, .05), (.34, -.03), (0, .05), (-.34, -.03), (-.68, .05)]
    face(p, [(x + w * a, y, z + w * b) for a, b in P[:7]], row)
    for i in range(3):
        u, v, t = P[6 + 2 * i], P[7 + 2 * i], P[(8 + 2 * i) % 12]
        face(p, [(x + w * q[0], y - .01, z + w * q[1]) for q in (u, v, t)], row)
    for a in (-.68, -.34, .0, .34, .68):
        K._bar(p, (x, y - .02, z + w * .58), (x + w * a, y - .02, z + w * .04), .035, Q + "dark")
    flat(p, x - .025, x + .025, y - .015, z - w * .55, z + w * .70, Q + "dark")


# ================================================================== the crowd
LAMP = V + "road_lamp"
TALL, PACE = 2.25, 1.24                                                     # how high they are, and how far they get in a second with these steps
GROUP = ("umbrella", "child", "bundle", "yoke", "cape", "umbrella", "bundle", "child", "cape", "yoke", "umbrella", "bundle", "cape", "yoke")
LIGHTS = dict(umbrella=(.44, .94, .44), bundle=(.98, 1.56, .48), cape=(.48, 1.02, .42))      # where a lamp hangs from: to the front, height, how large; for somebody 1.7 high


def crowd(S):
    """They walk to the left while she runs to the right. In the room turned round she comes the other way, and so do they."""
    r = random.Random(3)
    x0, x1 = 16.0, 84.0
    long = x1 - x0
    sec = long / PACE
    for when, side in ((1, "left"), (2, "right")):
        left, at, n = when == 1, 0.0, len(GROUP)
        for i, kind in enumerate(GROUP):
            small = kind == "child"
            h = 1.55 if small else TALL * r.uniform(.95, 1.05)
            at += .42 if small else 1 + r.uniform(-.06, .06)               # a child walks close behind somebody
            t = at / sum(.42 if k == "child" else 1 for k in GROUP)
            y = (6.62, 7.02)[i % 2]
            goes = (-long if left else long, 0, sec, 0, sec * ((1 - t) % 1))
            c = R + "walk_" + "abc"[(i * 2 + i // 3) % 3]
            name = f"walker {when} {i}"
            S.figure(name, f"rainbridge_{kind}_{side}", x1 if left else x0, y, FLOOR, h, dict(dark=R + "walk_dark", deep=c + "_d", mid=c, light=R + "walk_light", line=V + "line"), only="water", when=when, soft=1, goes=goes)
            if kind in LIGHTS:
                k, (u, v, q) = h / 1.7, LIGHTS[kind]
                S.hologram(name + ", lamp", "village_lamp", (x1 - u * k) if left else (x0 + u * k), 6.58 if y < 6.8 else 6.98, FLOOR + v * k, q * k, LAMP, only="water", when=when, rings=False, column=False, goes=goes)


def buyers(S):
    """Some stand at the stalls and wait. They do not turn round."""
    for i, (x, kind, h, c) in enumerate(((26.6, "sash", 2.1, "b"), (31.8, "basket", 2.2, "c"), (36.9, "sash", 2.0, "a"), (61.9, "sash", 2.1, "c"), (67.2, "basket", 2.2, "b"), (72.0, "sash", 2.05, "b"), (76.9, "basket", 2.15, "a"))):
        S.figure(f"buyer {i}", f"rainbridge_buyer_{kind}_right", x, 7.9, FLOOR, h, dict(dark=R + "walk_dark", deep=R + f"walk_{c}_d", mid=R + "walk_" + c, light=R + "walk_light", line=V + "line"), only="water")
