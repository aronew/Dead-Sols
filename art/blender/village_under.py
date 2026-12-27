"""The river village: the lower way (chapter 3 of plan.md): A2 the lane under the arch, the stage with the upturned boat, the washing stones under the houses, A3 the mill landing with its water gate, the wheel and the hoist up to its drum.
village.py calls build(S). What stands here goes into BUILT, so that village.py no longer draws bare ground there.

Under the houses it is dark and quiet: nothing but thin crooked trunks before a blue stone wall. What is golden there comes up from the water: nets
of light on the underside of the floor. The lamps they come from hang only in the water. In the air one thing is warm: the hoist.
"""
import math
import random

import village_kit as K
from village_kit import (BEAM, BEAM_B, BEAM_D, BLACK, BOARDS, DARK_BLOCKS, DOWN, FRONT, GLOOM, GRAIN, HL, LEFT, RIGHT, UP, V, WATER, beam, blob, boards, bush, face, frame, lantern, mossy, patch,
                         pile, planks, smooth, stone, timber)

BUILT = [(24, 50, -6, 2), (50, 53, -6, 6)]                                 # boxes that need no bare ground any more: (x from, x to, height from, height to), whole cells
FLOOR = 6.0                                                                # the underside of the gallery
AX, AR, SPRING, RISE = 27.5, 2.25, 2.4, 2.5                                # the arch over the lane: its middle, half its width, where it begins to bend, how much higher its top is
AY = 1.9                                                                   # its front
WHEEL = (43.1, 7.2, 2.5, 4.7)
DRUM = (47.48, 11.0, .52)                                                  # x, height, radius: the rope comes off its right side, over the middle of the platform
RING = 3.55                                                                # how high over the platform the four ropes meet
WARM = V + "warm"


def build(S):
    lane(S)
    arch(S)
    bank(S)
    ceiling(S)
    poles(S)
    stage(S)
    boat_over(S)
    washing(S)
    landing(S)
    wheel(S)
    hoist(S)
    board(S)
    millfoot(S)
    lights(S)


def level(x):
    """The height of the lane at x."""
    return 2 - 3 * max(0.0, min(1.0, (x - 24) / 6))


def clip(L, f):
    """The part of a convex outline where f(x, z) is above 0."""
    out = []
    for a, b in zip(L, L[1:] + L[:1]):
        u, v = f(*a), f(*b)
        if u > 0:
            out.append(a)
        if (u > 0) != (v > 0):
            t = u / (u - v)
            out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return out


# ================================================================== the paved lane down to the water
def lane(S):
    with S.part("lane", floor=1) as p:
        p.rng = r = random.Random(61)
        ys = [-1.42, -.62, .52, AY + .1]
        for j, (ya, yb) in enumerate(zip(ys, ys[1:])):
            xs = [24.0] + [24.0 + (i + (0, .55, .2)[j] + r.uniform(-.08, .08)) * 1.02 for i in range(0 if j == 1 else 1, 6)] + [30.0]
            xs = sorted(x for x in xs if x <= 30.0)
            lean = [0] + [r.uniform(-.07, .07) for _ in xs[2:]] + [0]
            for i, (a, b) in enumerate(zip(xs, xs[1:])):
                if b - a < .1:
                    continue
                q = lambda x, y, o=0.0: (x, y, level(x) + o)
                p.poly([q(a, ya), q(b, ya), q(min(30, b + lean[i + 1]), yb), q(max(24, a + lean[i]), yb)], V + ("step", "step_b")[(i + j) % 2])
                if 24 < a and (i + j) % 2:                                 # every second joint: with all of them the lane was busier than what stands on it
                    face(p, [q(a - .02, ya, .007), q(a + .02, ya, .007), q(a + lean[i] + .02, yb, .007), q(a + lean[i] - .02, yb, .007)], V + "crack", UP)
                for _ in range(r.randint(1, 2)):                          # worn places
                    x, y, u, w = r.uniform(a + .15, b - .15), r.uniform(ya + .15, yb - .15), r.uniform(.05, .15), r.uniform(.06, .15)
                    face(p, [q(x + u * math.cos(k) * r.uniform(.7, 1.2), y + w * math.sin(k) * r.uniform(.7, 1.2), .005) for k in range(6)], V + "block_a", UP)
            if j:
                face(p, [(24, ya - .018, level(24) + .007), (30, ya - .018, level(30) + .007), (30, ya + .018, level(30) + .007), (24, ya + .018, level(24) + .007)], V + "crack", UP)
    with S.part("lane, its side") as p:
        p.rng = r = random.Random(62)
        y, low = -1.42, WATER - .1
        under = lambda x, z: level(x) - .075 - z
        zs = [low, -1.26, -.62, .02, .5, 1.0, 1.5, 2.0]                      # the courses of the steps go on
        face(p, [(24, y, low), (30, y, low), (30, y, -1), (24, y, 2)], V + "joint_b")
        for j, (z0, zt) in enumerate(zip(zs, zs[1:])):
            h, x = zt - z0, 24.0 - (.30, .62, .22, .55, .34, .66, 0)[j]
            if x < 24:                                                     # every course laps over the seam to the steps, each by another length
                patch(p, [(x - .03, z0), (24.14, z0), (24.14, zt), (x - .03, zt)], y - .22, V + "joint_b", 0)
            while x < 29.98:
                e = x + r.uniform(.75, 1.6)
                e = 30.0 if 30 - e < .4 else e
                L = [(x + .03, z0 + .03), (e - .03, z0 + .03), (e - .03, z0 + h - .03), (x + .03, z0 + h - .03)]
                if all(under(*q) > 0 for q in L):
                    K.block(p, x + .03, e - .03, z0 + .03, z0 + h - .03, y - (.235 if x < 24 else .01), r.choice(K.BLOCKS), r)
                else:
                    L = clip(L, under)
                    if len(L) > 2 and max(b for _, b in L) - min(b for _, b in L) > .1:
                        patch(p, L, y - .01, r.choice(K.BLOCKS))
                        patch(p, [(L[0][0], L[0][1]), (L[1][0], L[1][1]), (L[1][0], min(L[1][1] + .07, under(L[1][0], 0))), (L[0][0], L[0][1] + .07)], y - .01, V + "block_sh", .010)
                if j < 3 and r.random() < (.9, .5, .25)[j] and level(e) > z0 + h * .8:
                    mossy(p, x + .05, e - .05, z0 + .03, z0 + h * r.uniform(.35, .7), y - (.245 if x < 24 else .02), r)
                x = e
        patch(p, [(24, 1.93), (30, -1.07), (30, -1.006), (24, 1.994)], y, V + "step_hl", .025)
        face(p, [(30, y, WATER - .1), (30, 1.2, WATER - .1), (30, 1.2, -1.02), (30, y, -1.02)], V + "block_d", RIGHT)
    with S.part("small bush at the lane", line=.6) as p:
        bush(p, 26.1, -1.46, -.75, .42, .26, 12, .26, 16); bush(p, 28.7, -1.46, -1.45, .34, .2, 8, .24, 17)


# ================================================================== the arch that carries the white wall
def arch(S):
    L, R, z1 = 24.55, 30.4, FLOOR
    at = lambda a, q=0.0: (AX - (AR + q) * math.cos(a), SPRING + (RISE + q * 1.06) * math.sin(a))
    n = 14
    with S.part("arch, wall", sun=0, cast=0) as p:
        A = [at(math.pi * i / n) for i in range(n + 1)]
        out = [(L, .2), (AX - AR, .2)] + A + [(AX + AR, WATER - .1), (R, WATER - .1), (R, z1), (L, z1)]
        p.mark(out, AY, V + "plaster_s", 0)
        face(p, [(R, AY, WATER - .1), (R, 2.9, WATER - .1), (R, 2.9, z1), (R, AY, z1)], V + "plaster_c", RIGHT)
        r = random.Random(63)                                              # the shadow of what sticks out over it, with a slanted edge
        S0 = [(L, z1), (L, 4.55), (25.6, 4.9), (26.6, 5.25), (28.6, 5.05), (R, 4.35), (R, z1)]
        p.mark(S0, AY, V + "plaster_c", .008)
        for x, z, w, h in ((24.85, 3.6, .22, .35), (30.1, 3.3, .22, .42), (30.15, .5, .18, .5)):
            patch(p, [(min(R, max(L, a)), b) for a, b in blob(r, x, z, w, h, 10)], AY, V + "plaster_c", .010)
    with S.part("arch, its inside", sun=0, cast=0, line=.8) as p:
        I = [(AX - AR, .2)] + [at(math.pi * i / n) for i in range(n + 1)] + [(AX + AR, WATER - .1)]
        for i, (a, b) in enumerate(zip(I, I[1:])):
            mid = ((a[0] + b[0]) / 2 - AX, (a[1] + b[1]) / 2 - SPRING)
            face(p, [(a[0], AY, a[1]), (b[0], AY, b[1]), (b[0], 2.9, b[1]), (a[0], 2.9, a[1])], V + "stone_d", (-mid[0], 0, -max(0, mid[1])))
    with S.part("arch, wedge stones", sun=0, cast=0) as p:
        r = random.Random(64)
        for i in range(15):
            a, b, q = math.pi * i / 15 + .012, math.pi * (i + 1) / 15 - .012, .50 + r.uniform(-.03, .04)
            patch(p, [at(a, -.02), at(b, -.02), at(b, q), at(a, q)], AY, V + r.choice(("step", "step_b", "step_b")), .05)
            if r.random() < .5:
                patch(p, [at(a + .02, q - .07), at(b - .02, q - .07), at(b - .02, q - .02), at(a + .02, q - .02)], AY, V + "block_hl", .056)
        r = random.Random(65)
        stone(p, AX - AR - .56, AX - AR, .3, SPRING - .02, AY - .05, .52, K.BLOCKS, .3, r=r, fine=.6)
        stone(p, AX + AR, AX + AR + .56, WATER - .1, SPRING - .02, AY - .05, .52, K.BLOCKS, .5, r=r, fine=.6)
    with S.part("arch, dark under the wall", sun=0, cast=0, line=0) as p:
        face(p, [(24.0, -.97, z1 - .01), (30.4, -.97, z1 - .01), (30.4, AY, z1 - .01), (25.2, AY, z1 - .01), (24.15, .3, z1 - .01)], BLACK, DOWN)      # its far corner drawn in: from the walk it stood out beyond the wall as a black spike


# ================================================================== the back of the undercroft: the old bank
def old_wall(p, x0, x1, z0, z1, y, r, course=.92, moss=.12):
    """Big dark blue blocks without ink, far enough behind her to be one calm ground. A few are a little paler, one or two have slipped."""
    face(p, [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], V + "bank_j")
    n = max(1, round((z1 - z0) / course))
    for i in range(n):
        a, b, x = z0 + (z1 - z0) * i / n, z0 + (z1 - z0) * (i + 1) / n, x0 - (i % 2) * r.uniform(.3, .8)
        while x < x1 - .05:
            e = x + r.uniform(1.15, 2.1)
            u, v, c = max(x0, x) + .025, min(x1, e) - .025, r.uniform(.05, .11)
            if v - u > .15:
                patch(p, [(u + c, a + .025), (v - c, a + .025), (v, a + .025 + c), (v, b - .025 - c), (v - c, b - .025), (u + c, b - .025), (u, b - .025 - c), (u, a + .025 + c)], y, V + r.choice(("bank_a", "bank_a", "bank_b", "bank_b", "bank_c", "bank_d")), .01)
                if r.random() < .35:
                    patch(p, blob(r, r.uniform(u + .2, max(u + .21, v - .2)), r.uniform(a + .25, b - .2), r.uniform(.06, .16), r.uniform(.04, .09), 6), y, V + r.choice(("bank_d", "bank_c")), .016)
                if r.random() < moss * (2.5 if i < 2 else 1):
                    k = max(2, int((v - u) / .45))
                    patch(p, [(u, a + .02), (v, a + .02)] + K.moss_edge(r, lambda t: v - (v - u) * t, a + (b - a) * .28, (b - a) * .35, k), y, V + "bank_moss", .02)
            x = e


def bank(S):
    with S.part("old bank", sun=0, cast=0, line=0, fog=.06) as p:
        r = random.Random(81)
        old_wall(p, 27.8, 30.3, WATER - .1, 3.72, 6.75, r); face(p, [(30.3, 6.75, WATER - .1), (30.3, 8.4, WATER - .1), (30.3, 8.4, 3.72), (30.3, 6.75, 3.72)], V + "bank_d", RIGHT); old_wall(p, 30.0, 38.4, WATER - .1, 6.1, 8.4, r)
        old_wall(p, 38.35, 39.7, WATER - .1, 3.2, 8.3, r, moss=.4); old_wall(p, 39.6, 40.8, WATER - .1, .6, 8.2, r, moss=.6)
        for x, z0, z1, y in ((38.4, 3.2, 6.1, 8.4), (39.7, .6, 3.2, 8.3), (40.8, WATER - .1, .6, 8.2)):
            face(p, [(x, y, z0), (x, y + .9, z0), (x, y + .9, z1), (x, y, z1)], V + "bank_d", RIGHT)
    with S.part("post at the end of the last house", sun=0, cast=0, line=.6, fog=.06) as p:      # the floor of house C ends here, against the bank
        beam(p, 30.12, 30.62, 7.75, 8.05, 3.6, 6.1, BEAM_D, much=.4)
    with S.part("bush on the old bank", line=.5, sun=0, cast=0) as p:
        bush(p, 38.95, 8.0, 3.25, .75, .45, 16, .42, 77); bush(p, 40.2, 7.9, .7, .5, .3, 9, .36, 78)


# ================================================================== the dark floor over her, and the light that comes up from the water
def ceiling(S):
    y0, far, near = -1.25, 8.4, 4.35                                       # over the wheel it ends before the wheel
    joists = [(u, far if u < 38.4 else near) for u in (31.4, 34.2, 37.0, 39.8, 42.6, 45.4)]
    with S.part("floor over her", sun=0, cast=0, line=.7) as p:
        r = random.Random(82)
        for x0, x1, e in ((30.0, 38.4, far), (38.4, 45.9, near)):
            for a, b in ((y0, near), (near, e)):
                b > a and face(p, [(x0, a, FLOOR), (x1, a, FLOOR), (x1, b, FLOOR), (x0, b, FLOOR)], V + "under_a", DOWN)
            face(p, [(x0, y0, FLOOR + .02), (x1, y0, FLOOR + .02), (x1, e, FLOOR + .02), (x0, e, FLOOR + .02)], V + "under_a", UP)      # seen from the gallery and the roofs
            y = y0
            while y < e - .1:                                              # its boards: dark joints that run along it
                y += r.uniform(.62, .80)
                face(p, [(x0, y - .02, FLOOR - .006), (x1, y - .02, FLOOR - .006), (x1, y + .02, FLOOR - .006), (x0, y + .02, FLOOR - .006)], V + "crack", DOWN) if y < e - .1 else None
        for u, e in joists:
            p.box(u - .13, u + .13, y0 + .1, e, FLOOR - .24, FLOOR, V + "under_b", skip="tk")
    with S.part("light on the floor over her", sun=0, cast=0, line=0) as p:   # where the lamps of that evening hang under the same beams
        r = random.Random(83)
        for u, y, w, d in ((32.4, 3.4, 2.0, 2.6), (35.4, 3.6, 1.7, 2.9), (38.3, 2.3, 1.5, 1.9), (41.8, 2.2, 2.1, 1.9)):
            for k in (1.25, .92, .60, .32):
                face(p, [(max(30.02, u + w * k * math.cos(t * math.tau / 12) * r.uniform(.9, 1.1)), max(y0 + .05, min(near if u > 37 else far, y + d * k * math.sin(t * math.tau / 12) * r.uniform(.9, 1.1))), FLOOR - .010 - .003 * (k < 1.2) - .003 * (k < .9) - .003 * (k < .5)) for t in range(12)], V + "net_glow", DOWN)
    for i, (sx, secs) in enumerate(((.45, 7.0), (-.6, 9.0), (.3, 5.0))):    # three sheets of the net, each drifts for itself
        with S.part(f"golden net {i}", ride=(sx, 0, secs), line=0) as p:
            r = random.Random(84 + i)
            for j in range(26):                                            # threads that lie across each other, most of them near a lamp
                u, d = r.choice(((32.4, 3.4), (35.4, 3.6), (38.4, 2.4), (41.8, 2.2), (44.2, 2.0), (33.9, 1.2)))
                x, w = u + r.gauss(0, 1.1), r.uniform(.5, 1.5)
                e = far if x + w < 37.4 else near
                y, o, k = max(.0, min(e - .35, d + r.gauss(0, 1.15))), r.uniform(0, 6), r.uniform(.5, 1.0)
                wave(p, max(30.7, x - w), min(45.4, x + w), y, r.uniform(.06, .15), o, k, V + ("net" if r.random() < .6 else "net_b"), FLOOR - .03 - .004 * i, r.uniform(-.45, .45), e - .06)


def wave(p, x0, x1, y, d, o, k, mat, z, lean=0.0, far=9.0, n=8):
    """One thread of the net of light: a thin wave on the underside of the floor, pointed at both ends."""
    q = lambda t: (x0 + (x1 - x0) * t, min(far, max(-1.0, y + lean * (t - .5) * (x1 - x0) + .20 * k * math.sin(t * 7.5 * k + o) + .06 * math.sin(t * 15 + o))))
    for i in range(n):
        (a, b), (c, e) = q(i / n), q((i + 1) / n)
        u, v = d * math.sin(math.pi * i / n), d * math.sin(math.pi * (i + 1) / n)
        face(p, [(a, b - u / 2, z), (c, e - v / 2, z), (c, e + v / 2, z), (a, b + u / 2, z)], mat, DOWN)


# ================================================================== the poles: thin fir trunks, crooked, each on a footing of its own
def poles(S):
    with S.part("poles behind", sun=0, cast=0, line=.8) as p:
        p.rng = random.Random(90)
        for u, l in ((30.8, .5), (32.7, -.4), (34.9, .7), (36.2, -.6), (38.0, .4)):
            timber(p, (u + l, 4.8, WATER - .05), (u, 4.8, FLOOR), .21, V + "pole_b", hl=False, much=.3, ends=False)
    r = random.Random(12)
    with S.part("poles", sun=0, cast=0) as p:
        p.rng = random.Random(91)
        y = 2.1
        for i, (u, l, w, f) in enumerate(((30.7, .30, .28, .25), (31.9, -.55, .24, 0), (34.0, .22, .30, .4), (35.6, -.30, .25, 0), (37.6, .55, .27, .2), (38.6, -.20, .30, .55), (40.4, .35, .26, 0), (45.75, -.25, .30, .3))):
            f = .42 if u in (37.6, 38.6) else f
            foot, mid = WATER + f, WATER + 7.8 * (.45 + .10 * r.random())
            x = u + l * .35 + .10 * (-1) ** i
            if f and u != 37.6:                                            # the two that stand close share one stone
                a, b = (37.78, 38.76) if u == 38.6 else (u + l - .36, u + l + .36)
                p.box(a, b, y - .34, y + .34, WATER - .1, WATER + (.42 if u == 38.6 else f) + .02, V + "block_c", skip="kb", top=V + "step_b")
                mossy(p, a + .02, b - .02, WATER - .1, WATER + f * .75, y - .345)
            timber(p, (u + l, y, foot - .02), (x, y, mid), w, BEAM, much=.8, ends=False)
            timber(p, (x, y, mid - .04), (u, y, FLOOR), w * .92, BEAM, much=.8, ends=False)
            if i % 3 == 0:                                                 # mended with a rope
                p.box(x - w * .62, x + w * .62, y - .20, y - .12, mid - .24, mid + .16, V + "band_straw", skip="k")
                for j in range(3):
                    patch(p, [(x - w * .6, mid - .15 + .1 * j), (x + w * .6, mid - .12 + .1 * j), (x + w * .6, mid - .09 + .1 * j), (x - w * .6, mid - .12 + .1 * j)], y - .20, GRAIN, .008)
            if not f:
                mossy(p, u + l - w * .5, u + l + w * .5, WATER - .05, WATER + .75, y - w * .5, dots=2)
        for u, q in ((34.0, 1), (38.6, -1), (45.75, -1)):
            timber(p, (u + .02 * q, y - .33, 4.55), (u + 1.15 * q, y - .33, FLOOR), .2, BEAM, .14, much=.6, ends=False)


# ================================================================== the stage with the upturned boat
def stage(S):
    with S.part("stage, posts") as p:
        p.rng = random.Random(70)
        for x, w in ((30.55, .5), (32.3, .5), (33.65, .5)):
            pile(p, x, -.95, WATER - .05, -1.28, w, BEAM, p.rng.uniform(-.04, .04), .27, .45)
    with S.part("stage, posts behind", sun=0, cast=0) as p:
        for x in (31.4, 33.1):
            p.box(x, x + .45, .6, .9, WATER - .05, -1.3, V + "board_c", skip="kt")
    with S.part("stage", floor=1) as p:
        p.rng = random.Random(71)
        planks(p, 30.0, 34.05, -1.0, -1.45, 1.15, .32, .72, ends=1)
    with S.part("stage, tar pot", floor=2) as p:
        p.lathe(33.72, .80, [(.17, -1.0), (.20, -.86), (.19, -.64), (.17, -.62)], BEAM, 10)
        p.lathe(33.72, .80, [(.15, -.615), (.02, -.61)], V + "tar", 10)
        timber(p, (33.70, .80, -.7), (33.92, .80, -.10), .05, BEAM_B, hl=False, much=0)


def boat_over(S):
    """An upturned boat on two trestles, freshly tarred: its flat bottom is what she stands on."""
    ym, top, n = .16, 1.0, 20
    x0, x1 = 30.62, 34.42
    ts = [i / n for i in range(n + 1)]
    X = lambda t: x0 + (x1 - x0) * t
    wide = lambda t: .78 * (1 - abs(2 * t - 1) ** 3.2) + .05                # half its width at the rim
    keel = lambda t: top - .72 * (max(0, abs(2 * t - 1) - .48) / .52) ** 2.1
    rim = lambda t: .16 + .16 * abs(2 * t - 1) ** 3
    q = lambda t, s, k: (X(t), ym + s * wide(t) * (1 - .52 * k ** 1.7), rim(t) + (keel(t) - rim(t)) * k)
    with S.part("upturned boat", floor=2, cast=1) as p:
        for a, b in zip(ts, ts[1:]):
            for s, to in ((-1, FRONT), (1, (0, 1, 0))):
                for k0, k1 in ((0, .5), (.5, 1)):
                    face(p, [q(a, s, k0), q(b, s, k0), q(b, s, k1), q(a, s, k1)], V + "tar", (0, s, .3), True)
            face(p, [q(a, -1, 1), q(b, -1, 1), q(b, 1, 1), q(a, 1, 1)], V + "tar", UP, True)
            face(p, [q(a, -1, 0), q(b, -1, 0), q(b, 1, 0), q(a, 1, 0)], BLACK, DOWN)
            o = lambda t, k, d=.012: tuple(c + e for c, e in zip(q(t, -1, k), (0, -d, 0)))
            if 0 < a and b < 1:
                face(p, [o(a, 0, .03), o(b, 0, .03), o(b, .15, .03), o(a, .15, .03)], V + "tar_b", FRONT)      # its rim, a plank thicker
        for a, b in zip(ts[2:-2], ts[3:-2]):
            face(p, [o(a, .93), o(b, .93), o(b, 1.0), o(a, 1.0)], V + "tar_hl", FRONT)
        for k in (.40, .70):                                               # the seams of its planks
            p.wire([o(t, k, .02) for t in ts[1:-1]], .55)
        face(p, [o(.27, .56, .02), o(.41, .58, .02), o(.39, .78, .02), o(.29, .77, .02)], V + "tar_hl", FRONT); face(p, [o(.44, .58, .02), o(.47, .58, .02), o(.45, .78, .02), o(.42, .78, .02)], V + "tar_hl", FRONT)
    with S.part("trestles", floor=2) as p:
        p.rng = random.Random(72)
        for u in (31.55, 33.45):
            timber(p, (u + .34, .55, -1), (u + .06, .45, .12), .15, BEAM_D, much=.4); timber(p, (u - .34, .55, -1), (u - .06, .45, .12), .15, BEAM_D, much=.4)
            timber(p, (u - .36, -.12, -1), (u - .07, -.05, .11), .16, BEAM, much=.6); timber(p, (u + .36, -.12, -1), (u + .07, -.05, .11), .16, BEAM, much=.6)
            timber(p, (u - .26, .22, -.60), (u + .26, .22, -.60), .11, BEAM_B, .06, much=.4)


# ================================================================== the washing stones
def washing(S):
    """A close double row of worn stones, a finger over the water. Her floor is level at -2: seen from her eyes that is the middle of the front row."""
    r, top, n = random.Random(5), WATER + .08, 5
    x0, x1 = 34.12, 40.98
    for m, (v0, v1) in enumerate(((-.45, .85), (-2.30, -.95))):
        with S.part(f"washing stones {m}", floor=2 - m) as p:                  # the back row is drawn wholly behind her, or its front faces cut her boots
            for i in range(n):
                s = .16 if m == 0 else 0
                a, b = x0 + (x1 - x0) * i / n + .07 + s * (i > 0) + r.uniform(0, .05), x0 + (x1 - x0) * (i + 1) / n - .07 + s * (i < n - 1) - r.uniform(0, .05)
                y0, y1, h = v0 + r.uniform(-.08, .12), v1 + r.uniform(-.12, .08), top + r.uniform(-.012, .012)
                c = [r.uniform(.10, .24) for _ in range(4)]
                L = [(a + c[0], y0), (b - c[1], y0), (b, y0 + c[1] * 1.2), (b + r.uniform(-.05, .03), y1 - c[2]), (b - c[2], y1), (a + c[3], y1), (a, y1 - c[3]), (a + r.uniform(-.03, .05), y0 + c[0] * 1.2)]
                p.poly([(x, y, h) for x, y in L], V + ("wash_a", "wash_b")[(i + m) % 2])
                for (xa, ya), (xb, yb) in ((L[7], L[0]), (L[0], L[1]), (L[1], L[2])):
                    face(p, [(xa, ya, WATER - .02), (xb, yb, WATER - .02), (xb, yb, h), (xa, ya, h)], V + "stone_d", FRONT)
                e = .045
                face(p, [(L[0][0] + .03, y0 + .015, h + .006), (L[1][0] - .03, y0 + .015, h + .006), (L[1][0] - .06, y0 + .015 + e * 1.6, h + .006), (L[0][0] + .06, y0 + .015 + e * 1.6, h + .006)], V + "wash_hl", UP)
                for _ in range(3):                                         # hollows worn into it
                    x, y, u = r.uniform(a + .3, b - .3), r.uniform(y0 + .3, y1 - .3), r.uniform(.10, .24)
                    face(p, [(x + u * math.cos(k * .9) * r.uniform(.8, 1.2), y + u * .8 * math.sin(k * .9) * r.uniform(.8, 1.2), h + .005) for k in range(7)], V + r.choice(("wash_sh", "wash_sh", "wash_hl")) if u < .17 else V + "wash_sh", UP)
                if r.random() < .5:
                    x = r.uniform(a + .3, b - .5)
                    face(p, [(x, y1 - .03, h + .009), (x + .34, y1 - .03, h + .009), (x + .24, y1 - .34, h + .009), (x + .06, y1 - .26, h + .009)], K.MOSS, UP)


# ================================================================== the landing of the mill
def landing(S):
    with S.part("landing, posts") as p:
        p.rng = random.Random(73)
        for x, w in ((41.45, .55), (43.6, .52), (45.65, .5)):
            pile(p, x, -.95, WATER - .05, -1.28, w, BEAM, p.rng.uniform(-.04, .04), .27, .45)
    with S.part("landing, posts behind", sun=0, cast=0) as p:
        for x in (42.3, 44.6):
            p.box(x, x + .45, .6, .9, WATER - .05, -1.3, V + "board_c", skip="kt")
    with S.part("landing", floor=1) as p:
        p.rng = random.Random(74)
        planks(p, 41.0, 46.0, -1.0, -1.45, 1.15, .32, .78)
        face(p, [(41, -1.45, -1.32), (41, 1.15, -1.32), (41, 1.15, -1), (41, -1.45, -1)], V + "front", LEFT)
    with S.part("landing, stone", floor=1, line=0) as p:                    # without lines: they would shine through the platform that lies on it
        p.rng = r = random.Random(75)
        ys, xs = (-1.42, -.35, .75, 1.7), (46.0, 47.3, 48.75, 50.0)
        for j, (ya, yb) in enumerate(zip(ys, ys[1:])):
            for i, (a, b) in enumerate(zip(xs, xs[1:])):
                p.poly([(a, ya, -1), (b, ya, -1), (b, yb, -1), (a, yb, -1)], V + ("step", "step_b")[(i + j) % 2])
                if i:
                    face(p, [(a - .02, ya, -.993), (a + .02, ya, -.993), (a + .02, yb, -.993), (a - .02, yb, -.993)], V + "crack", UP)
            if j:
                face(p, [(46, ya - .02, -.993), (50, ya - .02, -.993), (50, ya + .02, -.993), (46, ya + .02, -.993)], V + "crack", UP)
    with S.part("landing, its stone foot") as p:
        p.rng = random.Random(76)
        stone(p, 46.0, 50.0, WATER - .1, -1.0, -1.42, .45, K.BLOCKS, .6, long=1.6)
        patch(p, [(46, -1.065), (50, -1.065), (50, -1.004), (46, -1.004)], -1.42, V + "step_hl", .025)
        face(p, [(46, -1.42, WATER - .1), (46, 1.7, WATER - .1), (46, 1.7, -1.02), (46, -1.42, -1.02)], V + "block_d", LEFT)


# ================================================================== the water wheel
def wheel(S):
    cx, cy, cz, R = WHEEL
    P = lambda a, q, v: (cx + q * math.cos(a), cy + v, cz + q * math.sin(a))
    with S.part("wheel, what holds it", sun=0, cast=0, fog=.30, line=.6) as p:
        for q in (-1, 1):
            timber(p, (cx + 1.5 * q, cy + 1.7, WATER - .1), (cx + .1 * q, cy + 1.7, cz + .1), .30, V + "wheel_b", hl=False, much=.2)
        timber(p, (cx - .9, cy + 1.65, .1), (cx + .9, cy + 1.65, .1), .18, V + "wheel_b", hl=False, much=.2)

    def rim(p, v, mat, spoke):
        for q0, q1 in ((R, R - .24), (R - .82, R - .98)):
            for i in range(36):
                a, b = i * math.tau / 36, (i + 1) * math.tau / 36
                face(p, [P(a, q0, v), P(b, q0, v), P(b, q1, v), P(a, q1, v)], mat, FRONT, True)
        for i in range(10 if spoke else 0):
            a = i * math.tau / 10
            u = .08
            c, s = math.cos(a), math.sin(a)
            e = lambda q, o: (cx + q * c - o * s, cy + v + .04, cz + q * s + o * c)
            face(p, [e(.4, -u), e(R - .98, -u), e(R - .98, u), e(.4, u)], spoke)
    turn = (cx, cy, cz, 9.0)
    with S.part("wheel, far side", turn=turn, fog=.30, line=.6) as p:
        rim(p, 1.1, V + "wheel_b", None)                                    # its far spokes would only be scribble
    with S.part("wheel", turn=turn, fog=.12, line=1.0) as p:
        for i in range(24):                                                # its buckets
            a = i * math.tau / 24
            face(p, [P(a, R + .30, .03), P(a, R + .30, 1.1), P(a + .07, R - .85, 1.1), P(a + .07, R - .85, .03)], V + "wheel_b", (math.sin(a), 0, -math.cos(a)))
            face(p, [P(a, R + .32, .02), P(a + .07, R - .85, .02), P(a + .085, R - .85, .02), P(a + .02, R + .32, .02)], V + "wheel_hl")
        rim(p, 0, V + "wheel", V + "wheel")
        ring = lambda q, v, mat, m: face(p, [P(i * math.tau / m, q, v) for i in range(m)], mat)
        ring(.62, -.06, V + "wheel", 16); ring(.44, -.10, V + "wheel_hl", 14); ring(.25, -.16, V + "tar", 10)
    with S.part("wheel, moonlight on its wet rim", sun=0, cast=0, line=0, fog=.2) as p:
        for q, w, a0, a1 in ((R - .01, .06, .22, .70), (R - .83, .035, .28, .60)):
            n = 14
            for i in range(n):
                a, b = math.pi * (a0 + (a1 - a0) * i / n), math.pi * (a0 + (a1 - a0) * (i + 1) / n)
                k0, k1 = w * math.sin(math.pi * i / n), w * math.sin(math.pi * (i + 1) / n)
                face(p, [P(a, q, -.05), P(b, q, -.05), P(b, q - k1, -.05), P(a, q - k0, -.05)], V + "drop")
    r = random.Random(2)
    for i in range(7):                                                     # drops that fall from its rim
        a = r.uniform(-1.15, .5) if i % 2 else r.uniform(2.7, 4.3)
        x, y, z = P(a, R + .05, .3)
        h, w = z - WATER, r.uniform(.022, .032)
        if h < .6:
            continue
        with S.part(f"drop {i}", goes=(0, -h, math.sqrt(h) * .42, r.uniform(.8, 2.4), r.uniform(0, 3)), line=0, fog=.2) as p:
            face(p, [(x, y, z + r.uniform(.25, .5)), (x + w, y, z), (x, y, z - .05), (x - w, y, z)], V + "drop")


# ================================================================== the hoist
def rope(p, a, b, w=.055, rim=.03):
    """A rope with a dark rim of its own: lines would be drawn behind her where it passes before her."""
    K._bar(p, a, b, w + 2 * rim, V + "line"); K._bar(p, a, b, w, V + "rope", .012)


def hoist(S):
    dx, dz, dr = DRUM
    with S.part("hoist, posts") as p:
        p.rng = random.Random(92)
        beam(p, 46.02, 46.28, 1.4, 1.66, -1, 12, BEAM); beam(p, 49.62, 49.88, 1.4, 1.66, -1, 12, BEAM)
        beam(p, 45.85, 50.0, 1.22, 1.40, 11.62, 11.92, BEAM_D)
        for u in (dx - .75, dx + .75):                                     # what the drum turns in
            beam(p, u - .09, u + .09, .55, .75, 10.85, 11.62, BEAM_D, much=.3)
        beam(p, 45.85, 50.0, .50, .72, 11.62, 11.88, BEAM_D)
    z = -1.0
    with S.part("hoist, platform", lift=0) as p:                          # built before the drum: the lift test measures the first part that belongs to a lift
        r = random.Random(93); p.rng = r
        a0, a1, y0, y1 = 46.04, 49.96, -1.46, 1.28
        xs = [a0 + (a1 - a0) * i / 6 + (r.uniform(-.05, .05) if 0 < i < 6 else 0) for i in range(7)]
        face(p, [(a0, y0 + .02, z - .03), (a1, y0 + .02, z - .03), (a1, y1, z - .03), (a0, y1, z - .03)], V + "crack", UP)
        for i, (a, b) in enumerate(zip(xs, xs[1:])):
            p.poly([(a + .017, y0, z), (b - .017, y0, z), (b - .017, y1, z), (a + .017, y1, z)], WARM)
            for _ in range(3):
                u, y, e = r.uniform(a + .08, b - .08), r.uniform(y0 + .1, y1 - .6), r.uniform(.3, 1.0)
                face(p, [(u - .014, y, z + .004), (u + .014, y, z + .004), (u, min(y1, y + e), z + .004)], V + "plank_grain", UP)
        p.box(a0, a1, y0, y0 + .2, z - .27, z - .001, V + "warm_front", skip="tk")
        patch(p, [(a0 + .02, z - .055), (a1 - .02, z - .055), (a1 - .02, z - .004), (a0 + .02, z - .004)], y0, V + "warm_hl", .006)
        p.see = FRONT
        K.grain(p, lambda u, o: (a0 + .05 + u, y0 - .008, z - .25 + o), a1 - a0 - .1, .18, 1.3)
        p.box(a0, a1, y0 + .2, y1, z - .18, z - .031, V + "warm_front", skip="tf")
    with S.part("hoist, drum", lift=0, turn=(dx, .30, dz, -math.degrees(1 / dr))) as p:
        p.cyl((dx, -.02, dz), (dx, .50, dz), dr, V + "beam", 18)
        for q, m, v in ((dr * .86, V + "beam_b", -.03), (.13, V + "tar", -.05)):
            face(p, [(dx + q * math.cos(i * math.tau / 16), v, dz + q * math.sin(i * math.tau / 16)) for i in range(16)], m)
        for i in range(3):
            c, s = math.cos(i * math.pi / 3 + .3), math.sin(i * math.pi / 3 + .3)
            for k in (-1, 1):
                e = lambda q, o: (dx + k * (q * c - o * s), -.045, dz + k * (q * s + o * c))
                face(p, [e(.16, -.045), e(dr * .84, -.045), e(dr * .84, .045), e(.16, .045)], V + "beam_d")
    with S.part("ropes from the wheel", sun=0, cast=0, line=0) as p:
        cx, cy, cz, _ = WHEEL
        for o in (0, .30):
            rope(p, (cx + o * .8, cy - .4, cz + .26 - o), (dx - .35 + o * 2.1, .62, dz + .38 - o * 2.2), .05, .022)
    x = 48.0
    with S.part("hoist, the rope that gets shorter", lift=0, turn=(x, .10, dz, 0), hang=dz + 1 - RING, line=0) as p:
        rope(p, (x, .10, -1 + RING), (x, .10, dz), .075, .032)
    with S.part("hoist, ropes behind her", lift=0, line=0) as p:
        for u in (46.22, 49.78):
            rope(p, (u, 1.1, z), (x, .14, z + RING))
            p.box(u - .07, u + .07, 1.03, 1.17, z, z + .16, V + "rope", skip="b")
        face(p, [(x + .17 * math.cos(i * math.tau / 12), .07, z + RING + .17 * math.sin(i * math.tau / 12)) for i in range(12)], V + "line")
        face(p, [(x + .125 * math.cos(i * math.tau / 12), .06, z + RING + .125 * math.sin(i * math.tau / 12)) for i in range(12)], V + "iron")
        face(p, [(x + .06 * math.cos(i * math.tau / 8), .05, z + RING + .06 * math.sin(i * math.tau / 8)) for i in range(8)], V + "line")
    with S.part("hoist, ropes before her", lift=0, line=0) as p:
        for u in (46.14, 49.86):
            rope(p, (u, -1.38, z), (x, -.05, z + RING - .05))
            p.box(u - .075, u + .075, -1.45, -1.31, z, z + .16, V + "rope", skip="b")
    with S.part("hoist, light on it", lift=0, line=0, only="air") as p:
        face(p, [(47.3, y0, z + .012), (a1, y0, z + .012), (a1, y1, z + .012), (48.3, y1, z + .012)], V + "low_hot", UP)


def board(S):
    """Who worked here painted an arrow on a board: up."""
    with S.part("board with the arrow", sun=0, cast=0) as p:
        p.rng = random.Random(94)
        beam(p, 44.86, 45.10, 1.30, 1.50, -1, 3.05, BEAM_B)
        p.box(44.42, 45.54, 1.18, 1.28, .75, 2.95, V + "board_dark", skip="kb")
        for a, b in ((44.44, 44.80), (44.82, 45.15), (45.17, 45.52)):
            patch(p, [(a, .77), (b, .77), (b, 2.93), (a, 2.93)], 1.18, V + "board_b", .006)
        for z in (1.0, 2.72):
            patch(p, [(44.44, z - .05), (45.52, z - .05), (45.52, z + .05), (44.44, z + .05)], 1.18, V + "board_c", .010)
        U = lambda a, b: (44.98 + a, 1.86 + b)
        p.mark([U(-.13, -.76), U(.13, -.74), U(.12, .10), U(.40, .08), U(.01, .84), U(-.40, .10), U(-.13, .10)], 1.18, V + "white", .016)


# ================================================================== the stone foot of the mill with the barred water gate
def millfoot(S):
    x0, x1, y, top = 50.0, 53.1, -1.2, 5.55
    cx, q, sp, rise = 51.56, 1.07, 1.55, 1.21
    at = lambda a, o=0.0: (cx - (q + o) * math.cos(a), sp + (rise + o * 1.06) * math.sin(a))
    n = 12
    with S.part("mill foot, dark inside", sun=0, cast=0, line=0) as p:
        face(p, [(x0 + .3, .95, WATER - .2), (x1 - .3, .95, WATER - .2), (x1 - .3, .95, 3.2), (x0 + .3, .95, 3.2)], BLACK)
        I = [(cx - q, WATER - .1)] + [at(math.pi * i / n) for i in range(n + 1)] + [(cx + q, WATER - .1)]
        for a, b in zip(I, I[1:]):
            face(p, [(a[0], y, a[1]), (b[0], y, b[1]), (b[0], .95, b[1]), (a[0], .95, a[1])], V + "stone_d", (cx - (a[0] + b[0]) / 2, 0, -max(0, (a[1] + b[1]) / 2 - sp)))
    with S.part("mill foot, stone") as p:
        p.rng = r = random.Random(95)
        A = [at(math.pi * i / n, .06) for i in range(n + 1)]
        p.mark([(x0, WATER - .1), (cx - q - .06, WATER - .1)] + A + [(cx + q + .06, WATER - .1), (x1, WATER - .1), (x1, top), (x0, top)], y, V + "joint", 0)
        h = (top - WATER + .1) / 12
        for j in range(12):
            z0, z1 = WATER - .1 + h * j, WATER - .1 + h * (j + 1)
            if z0 < sp + rise + .06:                                       # the wedge stones lie over their ends
                w = (q + .08) * math.sqrt(1 - (max(0, z0 - sp) / (rise + .08)) ** 2)
                spans = [(x0, cx - w), (cx + w, x1)]
            else:
                spans = [(x0, x1)]
            for a, b in spans:
                m = max(1, round((b - a) / 1.0))
                k = [a + (b - a) * i / m + (r.uniform(-.14, .14) + (.2 if j % 2 else -.2) * (m > 1) if 0 < i < m else 0) for i in range(m + 1)]
                for u, v in zip(k, k[1:]):
                    if v - u > .12:
                        K.block(p, u + .02, v - .02, z0 + .02, z1 - .02, y - .01, r.choice(K.BLOCKS), r, 1.0 if v - u > .7 else 0.0)
                        if r.random() < (.8 if j < 2 else .22):
                            mossy(p, u + .04, v - .04, z0 + .02, z0 + h * r.uniform(.4, .9), y - .02, r)
        face(p, [(x1, y, WATER - .1), (x1, 1.1, WATER - .1), (x1, 1.1, 3.2), (x1, y, 3.2)], V + "block_d", RIGHT)      # higher up its end stands in village_roofs.py
        r = random.Random(96)                                              # its left side, which one sees from the landing: big dark blocks
        side = lambda a, b, c, d, mat, o=0.0: face(p, [(x0 - o, a, c), (x0 - o, b, c), (x0 - o, b, d), (x0 - o, a, d)], mat, LEFT)
        side(y, 2.6, WATER - .1, top, V + "joint")
        for i in range(11):
            z0, z1, a = WATER - .1 + (top - WATER + .1) * i / 11, WATER - .1 + (top - WATER + .1) * (i + 1) / 11, y - (.45 if i % 2 else 0)
            while a < 2.6:
                side(max(y, a) + .02, min(2.6, a + .95) - .02, z0 + .02, z1 - .02, V + r.choice(("block_d", "block_e", "block_c")), .01) if min(2.6, a + .95) - max(y, a) > .1 else None
                a += .95
    with S.part("mill foot, wedge stones") as p:
        r = random.Random(97)
        for i in range(11):
            a, b, o = math.pi * i / 11 + .015, math.pi * (i + 1) / 11 - .015, .42 + r.uniform(-.03, .03)
            patch(p, [at(a, -.02), at(b, -.02), at(b, o), at(a, o)], y, V + r.choice(("step", "step_b")), .05)
            patch(p, [at(a + .03, o - .06), at(b - .03, o - .06), at(b - .03, o - .015), at(a + .03, o - .015)], y, V + "block_hl", .056)
    with S.part("water gate", sun=0, cast=0) as p:                         # five upright, three level bars
        for u in (50.74, 51.15, 51.56, 51.97, 52.38):
            z1 = sp + rise * math.sqrt(max(0, 1 - ((u - cx) / q) ** 2)) + .3
            p.box(u - .045, u + .045, -.94, -.86, WATER - .1, z1, V + "iron", skip="kbt")
        for z in (-.9, .25, 1.4):
            p.box(cx - q - .2, cx + q + .2, -.98, -.945, z - .045, z + .045, V + "iron", skip="klr")
    with S.part("mill foot, beam") as p:
        p.rng = random.Random(98)
        beam(p, 49.92, 53.2, y - .08, y + .2, top, 6.0, BEAM)
        p.box(49.92, 50.1, y + .2, 2.6, top, 6.0, BEAM_D, skip="kbr")


# ================================================================== light: warm at the hoist and low behind the gate, golden in the water
def lights(S):
    cx = 51.56
    with S.part("water gate, low glow", sun=0, cast=0, line=0, only="air") as p:       # dim: only on the water in there lies a breath of gold
        r = random.Random(99)
        for i in range(5):
            u, z, w = cx + r.uniform(-.6, .6), WATER + .05 + .09 * i, r.uniform(.45, .8) * (1 - i * .12)
            K.band(p, [(max(cx - 1.05, u - w), z), (u - w * .3, z + .03), (u + w * .3, z - .01), (min(cx + 1.05, u + w), z + .03)], [.005, .032, .028, .005], .90, V + ("net" if i < 2 else "net_b"))
    S.shine(cx, .6, WATER - .1, 1.5, V + "glow", .34, only="air", flat=.75)
    with S.part("water gate, that evening", sun=0, cast=0, line=0, only="water") as p:      # a lamp far in: round like the vault, dark over the water, no hard edge at the bars
        for w, z0, z1, y, m in ((1.02, WATER + .42, 2.45, -.80, "then_deep"), (.76, WATER + .70, 1.85, -.815, "then_band"), (.36, WATER + 1.0, 1.05, -.83, "then_lit")):
            face(p, [(cx - w, y, z0 + .12), (cx - w * .8, y, z0), (cx + w * .8, y, z0), (cx + w, y, z0 + .12)] + [(cx + w * math.cos(math.pi * i / 8), y, z1 - w * .8 + w * .8 * math.sin(math.pi * i / 8)) for i in range(9)], V + m)
    S.shine(cx, -.6, .2, 2.0, V + "then_lit", .16, only="water")
    S.shine(49.2, 1.0, -.7, 3.4, V + "glow", .30, only="air", flat=.62); S.shine(48.4, 1.3, -.9, 1.9, V + "then_lit", .22, only="air", flat=.4)
    for i, (u, z) in enumerate(((32.4, 2.35), (35.4, 1.95), (38.6, 2.5), (41.8, 2.1))):      # on long cords: only what hangs below 2.5 comes into her picture, the water shows it upside down
        lantern(S, f"lamp of that evening {i}", u, 3.0, z, 1.15, 1.0, only="water", glow=False, n=10)
        with S.part(f"its cord {i}", line=0, sun=0, cast=0, only="water") as p:
            K._bar(p, (u, 3.0, z), (u, 3.0, FLOOR), .05, V + "line")
        S.shine(u, 3.6, z - .8, 2.0, V + "then_lit", .42, only="water")
    S.shine(36.6, 7.5, 1.4, 6.8, V + "then_lit", .20, only="water", flat=.42)
    for x in (31.6, 35.2, 38.6):                                           # and a last breath of it on the foot of the old wall
        S.shine(x, 8.0, WATER + .1, 2.8, V + "glow", .15, only="air", flat=.45)
    S.mist(4.4, -2.0, -.1, V + "haze", .30, 26, 54, 41, .30)
