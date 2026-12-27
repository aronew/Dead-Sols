"""The river village, its beginning: x -10 to 24.5, all one sees in the first picture (chapter 2 of plan.md). village.py calls front(S).

The boardwalk she starts on, the dark wooden house at the left whose upper floor hangs over the walk, its roof corner with the big dull lantern,
the four worn steps, the three houses at the bend that stand on crooked poles, their fronts turned towards the river. One window is lit.
Numbers in x (cells of the room), depth y (into the picture), height z (0 = the boardwalk, the river at -1.8).
"""
import math
import random

import village_kit as K
from village_kit import (BEAM, BEAM_B, BEAM_D, BLACK, BLOCKS, BOARDS, DARK_BLOCKS, DARK_BOARDS, DOWN, FRONT, GLOOM, GRAIN, HL, LEFT, RIGHT, UP, V, WATER, beam, blob, boards, bush, face,
                         frame, house, lantern, leaf, maize, mossy, patch, pile, planks, rail, ribbon, smooth, stone, tiles, timber, window)

A0, A1, B0, B1 = -6.0, 13.75, 15.1, 18.7                                  # the boardwalk, and between them a plank that lies lower


def front(S):
    boardwalk(S)
    left_house(S)
    left_roof(S)
    left_end(S)
    steps(S)
    bend(S)
    feet(S)


# ================================================================== the boardwalk
def boardwalk(S):
    r = random.Random(4)
    with S.part("under the walk, stone", sun=0, cast=0) as p:               # nearly black: what one sees between the posts
        stone(p, A0, 9.3, WATER, -.62, 1.55, .5, (V + "block_e", V + "block_e", V + "joint"), .1, fine=0, long=1.3)
    with S.part("under the walk, posts behind", sun=0, cast=0) as p:
        for x in (-7, -3.4, .2, 2.6, 4.9, 7.4, 9.9, 13.0, 15.8, 17.9):
            p.box(x + .1, x + .6, 1.0, 1.3, WATER, -.3, V + "board_c", skip="kt")
        for a, b in ((A0, 13.6), (B0, B1)):
            p.box(a, b, .35, .6, -.84, -.5, V + "board_b", skip="k")
    with S.part("under the walk, posts") as p:
        for x, w in ((-8.2, .62), (-5.6, .6), (-3.2, .62), (-.9, .6), (1.75, .62), (4.8, .62), (9.05, .62), (12.3, .60), (13.35, .55), (15.65, .60), (18.15, .6)):
            pile(p, x, -.80, WATER, -.3, w, BEAM, r.uniform(-.05, .05), .72, .5)
        for x, q in ((1.35, -1), (2.15, 1), (5.2, 1), (9.45, 1), (17.75, -1)):
            timber(p, (x, -.95, -1.15), (x + q * 1.05, -.95, -.40), .26, BEAM, .2)
    with S.part("boardwalk", floor=1) as p:
        p.rng = random.Random(23)
        planks(p, A0, A1, 0.0); planks(p, B0, B1, 0.0, ends=1)
    with S.part("lower plank", floor=1) as p:
        p.rng = random.Random(24)
        planks(p, 13.6, 15.2, -.14, -1.1, .60, .26, .40)
    with S.part("lower plank, bearers") as p:
        for a in (13.42, 15.12):
            beam(p, a, a + .28, -.45, -.2, -.80, -.36, BEAM_D, much=.4)
    with S.part("sill behind the walk", floor=1, sun=0) as p:
        p.poly([(A0, .68, -.02), (5.95, .68, -.02), (5.95, 2.6, -.02), (A0, 2.6, -.02)], GLOOM)


# ================================================================== the wooden house on its stone foot
def left_house(S):
    with S.part("left house, dark inside", sun=0, cast=0) as p:
        face(p, [(A0, 2.7, -.1), (5.75, 2.7, -.1), (5.75, 2.7, 6.6), (A0, 2.7, 6.6)], BLACK)
        face(p, [(A0, 3.2, 6.6), (5.0, 3.2, 6.6), (5.0, 3.2, 12.6), (A0, 3.2, 12.6)], BLACK)
        face(p, [(A0, .5, 6.45), (5.4, .5, 6.45), (5.4, 6.2, 6.45), (A0, 6.2, 6.45)], BLACK, DOWN)
        beam(p, 3.85, 4.2, 3.0, 3.1, 7, 12, BEAM_D, much=.3); beam(p, A0, 5, 2.9, 3.05, 9.7, 10.1, BEAM_D, much=.2)
    with S.part("left house, plank wall", sun=0) as p:
        boards(p, 2.55, 5.5, 0, 4.75, 2.55, BOARDS, .42)
        boards(p, 2.7, 5.4, 4.95, 6.4, 2.56, DARK_BOARDS, .7, much=.5)
        beam(p, 2.5, 5.5, 2.42, 2.55, 4.62, 4.98, BEAM); beam(p, 2.5, 5.5, 2.42, 2.55, .05, .42, BEAM_D); beam(p, 2.55, 2.85, 2.42, 2.55, .42, 4.62, BEAM_D)
    with S.part("left house, door", sun=0) as p:
        boards(p, 3.0, 4.15, .46, 3.95, 2.48, BOARDS, .30)
        for x0, x1, z0, z1 in ((2.88, 4.27, 3.95, 4.30), (3.05, 4.10, 2.15, 2.42), (2.88, 3.05, .42, 3.95), (4.10, 4.27, .42, 3.95)):
            beam(p, x0, x1, 2.36, 2.46, z0, z1, BEAM_D, much=.6)
        p.box(3.95, 4.02, 2.33, 2.4, 1.10, 1.37, BLACK, skip="k")                # low: it must not stand on her head in the first picture
    with S.part("left house, posts") as p:
        beam(p, 5.45, 5.95, 1.95, 2.35, 0, 6.3, BEAM); beam(p, 4.0, 5.6, 2.2, 2.35, 5.45, 5.8, BEAM_D)
        beam(p, 1.95, 2.45, 1.65, 2.0, 0, 5.95, BEAM_B)
        beam(p, A0, 2.5, 1.68, 1.9, 5.95, 6.35, BEAM_D)
    with S.part("left house, stone wall") as p:
        p.rng = random.Random(8)
        stone(p, A0, 1.95, -.02, 5.95, 1.85, .72, moss=.32)
    with S.part("ivy", line=.6) as p:
        for x, y, z, w, h, n, q, s, up in ((.50, 1.75, 4.45, 1.15, .78, 60, .33, 5, 0), (.95, 1.75, 3.45, .8, .55, 32, .31, 6, 0), (1.45, 1.75, 2.70, .4, .42, 13, .28, 7, 0)):
            bush(p, x, y, z, w, h, n, q, s, bool(up))
        for x, y, z, w, h, n, q, s in ((2.35, 1.6, .85, .38, .42, 12, .31, 8), (2.75, 1.5, .05, .50, .90, 25, .32, 9), (1.45, 1.7, .2, .34, .45, 11, .28, 11)):
            bush(p, x, y, z, w, h, n, q, s, True)
        for a, b in (((.9, 3.9), (1.3, 2.2)), ((.3, 4.0), (.2, 1.5))):
            p.wire([(x, 1.80, z) for x, z in ((a[0], a[1]), ((a[0] + b[0]) / 2 + .1, (a[1] + b[1]) / 2), b)], .8)
    # ---- the upper floor, which hangs over the walk
    with S.part("upper floor, wall") as p:
        boards(p, A0, 2.55, 6.9, 12.2, .85, DARK_BOARDS, .55)
        beam(p, A0, 2.5, .66, .84, 9.05, 9.5, BEAM)
    with S.part("upper floor, side railing", sun=0) as p:                  # it runs away from us
        x = 5.3
        side = lambda y0, y1, z0, z1, mat: face(p, [(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)], mat, RIGHT)
        for y in (6.2, 5.3, 4.5, 3.8, 3.1, 2.5, 1.95, 1.45, 1.0):
            for z0, z1 in ((7.0, 7.25), (7.47, 8.35), (8.55, 8.95)):      # from bar to bar: in one piece every line of it would run through the bars
                side(y, y + .16, z0, z1, BEAM_D)
        for z, h in ((7.25, .22), (8.35, .2), (8.95, .24)):
            side(.5, 6.4, z, z + h, BEAM)
        side(.5, 6.5, 6.45, 7.0, BEAM); side(6.2, 6.6, 6.2, 11.4, BEAM_D); side(.5, 7.0, 10.2, 10.6, V + "board_c")
        timber(p, (5.75, 2.4, 4.3), (5.6, 6.0, 6.5), .30, BEAM_D); timber(p, (5.7, 2.4, 5.3), (5.5, 4.4, 6.5), .26, BEAM_D)
        timber(p, (5.3, 6.3, 9.7), (6.6, 5.0, 11.0), .28, BEAM_D)
    with S.part("upper floor, railing") as p:
        rail(p, 2.90, 4.83, .62, 7.02, 1.95, .36)
    with S.part("upper floor, beams") as p:
        beam(p, A0, 2.55, .46, .9, 6.45, 6.95, BEAM); beam(p, 2.90, 4.83, .44, .9, 6.45, 7.02, BEAM)
        timber(p, (2.35, .7, 4.35), (3.75, .7, 6.45), .36, BEAM); timber(p, (4.15, 1.6, 5.3), (4.85, 1.6, 6.35), .28, BEAM_D)
        beam(p, 2.5, 2.9, .28, .7, 5.7, 12.2, BEAM); beam(p, 4.83, 5.37, .24, .8, 6.5, 12.2, BEAM_B)
        beam(p, 4.77, 5.43, .18, .84, 5.75, 6.5, BEAM_B); beam(p, .85, 1.35, .36, .8, 5.85, 6.45, BEAM)


# ================================================================== its roof: one long slope that comes down to the river
def left_roof(S):
    top = lambda x: 12.6 + (3.05 - x) * .49
    with S.part("left roof, underneath", sun=0, cast=0) as p:
        face(p, [(2.6, 1.5, 11.6), (8.7, 1.5, 9.3), (8.7, 5.5, 9.2), (2.6, 5.5, 11.3)], BLACK, DOWN)
        for i in range(6):                                                # rafters that run down with the slope
            y = 2.0 + i * .62
            timber(p, (2.8, y, 11.32), (8.5, y, 9.20), .16, BEAM_D, hl=False, much=0, see=DOWN)
        for t in (.14, .38, .60, .82):
            x, z = 3.4 + 5.15 * t, 11.55 - 2.1 * t
            beam(p, x - .14, x + .2, 1.95, 5.4, z - .74, z - .40, BEAM_D, much=0, skip="kt")
    with S.part("left roof, gable board") as p:
        timber(p, (2.6, 1.5, 11.62), (8.75, 1.5, 9.18), .46, BEAM, .16)
        timber(p, (3.2, 1.45, top(3.2) - .75), (A0, 1.45, top(A0) - .75), .44, BEAM, .16)
    with S.part("left roof", line=.9) as p:                                # tiles from its ridge down to the river, seen from the roofs and in the water
        r = random.Random(6)
        up = [(3.0, 12.3), (5.2, 11.35), (7.0, 10.55), (8.2, 10.05), (9.1, 9.85)]
        for (xa, za), (xb, zb) in zip(up, up[1:]):
            face(p, [(xa, 1.4, za), (xb, 1.4, zb), (xb, 6.4, zb), (xa, 6.4, za)], V + "tile_a", (.4, 0, 1))
        face(p, [(3.0, 1.4, 12.3), (A0, 1.4, top(A0) - .3), (A0, 6.4, top(A0) - .3), (3.0, 6.4, 12.3)], V + "tile_a", UP)
        edge = [(3.0, 1.41, 11.65), (5.0, 1.41, 10.8), (6.6, 1.41, 10.1), (8.0, 1.41, 9.6), (9.1, 1.41, 9.45)]
        for (a, b), (c, d) in zip(zip(edge, edge[1:]), zip(up, up[1:])):
            face(p, [a, b, (d[0], 1.41, d[1]), (c[0], 1.41, c[1])], V + "tile_c")
        def cap(x, z, w, mat):
            L = [(x - .20 * w, z + .30), (x - .18, z - .06), (x - .04, z - .19), (x + .12, z - .19), (x + .26, z - .04), (x + .20 + .02 * w, z + .24)]
            patch(p, L, 1.38, mat, 0); patch(p, [L[0], L[1], (x - .10, z - .12), (x - .11, z + .27)], 1.38, V + "ridge_hl", .008)
            p.wire([(a, 1.365, b) for a, b in L], .8)
        for i in range(17):
            t = i / 16
            cap(3.0 + 5.95 * t, 11.72 - 2.22 * t - .16 * math.sin(math.pi * t) + .02, 1, V + "ridge" if r.random() < .7 else V + "tile_b")
        for i in range(30):
            x = 3.0 - .42 * i
            if x > A0:
                cap(x, top(x) - .52, 1, V + "ridge" if r.random() < .7 else V + "tile_b")
    with S.part("left roof, ridge along its edge") as p:
        ribbon(p, smooth([(3.0, 1.35, 12.2), (5.0, 1.35, 11.22), (6.8, 1.35, 10.34), (8.0, 1.35, 9.82), (8.8, 1.35, 9.66), (9.35, 1.35, 9.84), (9.66, 1.35, 10.40)], 4), .40, .34, V + "ridge", V + "ridge_hl", .62, (0, 1))
        ribbon(p, [(A0, 1.35, top(A0) - .4), (-3.5, 1.35, top(-3.5) - .4), (3.1, 1.35, top(3.1) - .4)], .40, .34, V + "ridge", V + "ridge_hl", 0, (0, 0))
    with S.part("left roof, gable") as p:
        for i in range(20):
            a = A0 + .65 * i
            b = min(a + .62, 3.4)
            if b > a:
                patch(p, [(a, 11.9), (b, 11.9), (b, top(b) - .5), (a, top(a) - .5)], .86, DARK_BOARDS[i % 3])
        beam(p, A0, 2.9, .72, .85, 11.75, 12.2, BEAM)
    lantern(S, "big lantern", 7.95, 1.3, 9.15, 1.5, .42)


# ================================================================== its end on the left
def left_end(S):
    """Where the place ends on this side ("own_gate"): a post on a stone, its front on the plane y -1.5 on which the game cuts it off at x -2.25. The boards of the house begin over the way."""
    x0, x1, y = -2.2, -1.78, -1.5
    with S.part("left end, stone") as p:
        p.rng = random.Random(41)
        p.box(x0, x1 + .16, y, -1.06, WATER - .1, .02, V + "block_d", skip="kb", left=V + "block_e")
        p.box(x0, x1 + .10, y, -1.06, .02, .62, V + "block_c", skip="kb", top=V + "step_b", left=V + "block_e")
    with S.part("left end, post") as p:
        p.rng = random.Random(42)
        beam(p, x0, x1, y, -1.10, .62, 13.2, BEAM, much=.5)
        timber(p, (x1 - .02, -1.36, 3.55), (-.95, -1.36, 4.85), .24, BEAM, .14)
    e = -.60                                                               # further right it would come into the first picture
    with S.part("left end, loft over the way", sun=0) as p:
        p.rng = random.Random(43)
        face(p, [(x0, -1.2, 4.95), (e, -1.2, 4.95), (e, .9, 4.95), (x0, .9, 4.95)], BEAM_D, DOWN)
        boards(p, x0 + .05, e, 5.1, 11.4, -1.16, DARK_BOARDS, .5)
        for i in range(4):
            c, d = -1.16 + .5 * i, -1.16 + .5 * i + .47
            face(p, [(e, c, 5.1), (e, d, 5.1), (e, d, 11.4), (e, c, 11.4)], DARK_BOARDS[i % 3], RIGHT)
        beam(p, x1 - .05, e + .12, -1.42, -1.12, 4.75, 5.15, BEAM_B, much=.5)
        beam(p, x1 - .05, e, -1.34, -1.14, 8.2, 8.5, BEAM, much=.4)
        for a, b in ((4.75, 5.15), (8.2, 8.5)):                            # the same beams go round its corner
            p.box(e - .02, e + .10, -1.12, .9, a, b, BEAM_D, skip="kf")
        beam(p, e - .18, e + .12, -1.38, -1.10, 5.15, 11.6, BEAM_B, much=.4)
        beam(p, x1 - .05, e + .3, -1.62, -1.38, 11.35, 11.62, BEAM, much=.3)
        face(p, [(x1, -1.7, 11.6), (e + .25, -1.7, 11.6), (e + .25, 1.4, 12.9), (x1, 1.4, 12.9)], V + "tile_a", UP)
        for i in range(4):
            a = x1 + (e + .25 - x1) * i / 4; w = (e + .25 - x1) / 4
            patch(p, [(a + .02, 11.72), (a + .05, 11.52), (a + w * .5, 11.44), (a + w - .05, 11.52), (a + w - .02, 11.72)], -1.71, V + "ridge", 0)
            p.wire([(a + .02, -1.725, 11.72), (a + .05, -1.725, 11.52), (a + w * .5, -1.725, 11.44), (a + w - .05, -1.725, 11.52), (a + w - .02, -1.725, 11.72)], .7)


# ================================================================== the worn steps
def ends_at(p, x):
    """Cuts off what stands farther right: there the lane goes down (village_under.py)."""
    p.v = [(min(a, x), b, c) for a, b, c in p.v]
    keep = [i for i, f in enumerate(p.f) if min(p.v[k][0] for k in f) < x - 1e-4]
    p.f, p.mat, p.smooth = ([q[i] for i in keep] for q in (p.f, p.mat, p.smooth))
    p.wires = [w for w in p.wires if min(p.v[w[0]][0], p.v[w[1]][0]) < x - 1e-4]


def steps(S):
    r, back = random.Random(9), 3.2
    for i, (a, h) in enumerate(((21.0, 2.0), (20.0, 1.5), (19.0, 1.0), (18.0, .5))):
        y0, e = -1.45 + .02 * i, 25.4
        ys = [y0] + [y0 + (back - y0) * q + r.uniform(-.14, .14) for q in (.24, .49, .74)] + [back]
        dx = [[r.uniform(-.07, .05) for _ in range(2)] for _ in range(4)]            # no slab lies quite where the next one does
        dx[0][0] = 0
        t1 = e if i == 0 else a + 1.08
        with S.part(f"step {i}", floor=1) as p:
            p.rng = random.Random(30 + i)
            cols = [a, 23.1, e] if i == 0 else [a, t1]
            for j, (ya, yb) in enumerate(zip(ys, ys[1:])):                           # worn slabs, each with a tone of its own
                for c, (xa, xb) in enumerate(zip(cols, cols[1:])):
                    la, lb = (xa + dx[j][0], xa + dx[j][1]) if c == 0 else (xa, xa)
                    p.poly([(la, ya, h), (xb, ya, h), (xb, yb, h), (lb, yb, h)], V + ("step", "step_b")[(j * 2 + i + c + (j > 1)) % 2])
                    if c == 0 and j % 2 == i % 2:                                    # a corner broken off
                        q = r.uniform(.10, .17)
                        face(p, [(la - .002, ya, h + .006), (la + q * 1.2, ya, h + .006), (la + q * .7, ya + q * .8, h + .006), (la + (lb - la) * .2, ya + q * 1.9, h + .006)], V + "crack", UP)
                    for _ in range(r.randint(0, 2)):                                 # worn places
                        x, y = r.uniform(xa + .2, min(xb, xa + 1.9) - .2), r.uniform(ya + .2, yb - .2)
                        q, w = r.uniform(.06, .16), r.uniform(.08, .2)
                        face(p, [(x + q * math.cos(k) * r.uniform(.7, 1.2), y + w * math.sin(k) * r.uniform(.7, 1.2), h + .005) for k in range(6)], V + "block_a", UP)
                if j:                                                                # the dark joint between two slabs
                    y, s = ya, r.uniform(-.05, .05)
                    face(p, [(a - .03, y - .02, h + .007), (t1, y - .02 + s, h + .007), (t1, y + .02 + s, h + .007), (a - .03, y + .02, h + .007)], V + "crack", UP)
                if i == 0:
                    face(p, [(23.08, ya, h + .007), (23.12, ya, h + .007), (23.12, yb, h + .007), (23.08, yb, h + .007)], V + "crack", UP)
            stone(p, a, e, h - .5, h, y0, .5, BLOCKS, .35, long=1.7, r=p.rng)
            patch(p, [(a + .02, h - .06), (t1, h - .06), (t1, h - .004), (a + .02, h - .004)], y0, V + "step_hl", .025)
            ends_at(p, 24.0)
        with S.part(f"step {i}, its side", floor=1) as p:                            # one worn block under every slab, moss at its foot
            p.rng = random.Random(60 + i)
            face(p, [(a + .06, y0, h - .5), (a + .06, back, h - .5), (a + .06, back, h - .01), (a + .06, y0, h - .01)], V + "joint", LEFT)
            for j, (ya, yb) in enumerate(zip(ys, ys[1:])):
                (u, v), n = dx[j], math.hypot(yb - ya, dx[j][0] - dx[j][1])
                p.move = frame(a + v, yb, math.degrees(math.atan2(ya - yb, u - v)))
                K.block(p, .025, n - .025, h - .485, h - .012, 0, (V + "block_c", V + "block_d", V + "block_c", V + "block_b")[(i + j) % 4], p.rng, .8)
                patch(p, [(.06, h - .06), (n - .06, h - .06), (n - .09, h - .014), (.09, h - .014)], 0, V + "block_hl", .014)
                if (i + j) % 3 != 1:
                    mossy(p, .05, n - .05, h - .485, h - .485 + p.rng.uniform(.14, .26), -.016, dots=.7)
    with S.part("foot of the steps") as p:
        p.rng = random.Random(41)
        stone(p, 18.75, 25.4, WATER - .1, .02, -1.40, .60, BLOCKS, .75, long=1.25)
        mossy(p, 18.75, 25.4, WATER - .1, -1.40, -1.425, dots=.8)
        face(p, [(18.75, -1.4, WATER), (18.75, 3, WATER), (18.75, 3, 0), (18.75, -1.4, 0)], V + "block_d", LEFT)
        ends_at(p, 24.0)
    with S.part("small bushes at the steps", line=.6) as p:
        for x, z, w, h, n, q, s in ((21.4, -.55, .45, .32, 14, .28, 6), (23.2, .75, .5, .34, 14, .28, 7), (19.7, -.9, .35, .22, 9, .25, 8)):
            bush(p, x, -1.47, z, w, h, n, q, s)


# ================================================================== the three houses at the bend
def bend(S):
    r = random.Random(3)
    house(S, "house A", 13.55, 12.8, -35, 4.3, 4.6, 4.15, 7.55, 10.5, seed=11, wins=((.64, .92),), gallery=.9, curl=.62, lean=1.0,
          more=lambda p: K.blind(p, .52, 1.95, 5.35, 7.32, .70))
    F = frame(13.55, 12.6, -35)
    hang(S, "lantern of house A", F, (-.30, -.35, 7.35), 1.3)

    def glazed(p):                                                        # house B: a glazed gallery before its lower storey, with a small roof
        face(p, [(-.1, -.35, 3.2), (4.2, -.35, 3.2), (4.2, -.35, 5.9), (-.1, -.35, 5.9)], BLACK)
        window(p, .30, 1.35, 4.55, 5.7, -.40, 3, 3); window(p, 1.55, 2.6, 4.55, 5.7, -.40, 3, 3); window(p, 3.25, 3.7, 4.7, 5.6, -.40, 2, 2, lit=V + "lit", fr=.05)
        boards(p, -.1, 4.2, 3.1, 4.3, -.5, BOARDS, .34, much=.6)
        for x0, x1, y, z0, z1 in ((-.2, 4.3, -.58, 4.28, 4.48), (-.3, 4.4, -.60, 2.8, 3.12)):
            beam(p, x0, x1, y, y + .1, z0, z1, BEAM)
        for u in (-.05, 1.45, 2.8, 4.15):
            for z0, z1 in ((3.12, 4.28), (4.48, 6.0)):
                beam(p, u - .1, u + .1, -.58, -.5, z0, z1, BEAM, much=.4, skip="kbt")
        face(p, [(-.1, -.35, 3.1), (-.1, .6, 3.1), (-.1, .6, 6.0), (-.1, -.35, 6.0)], V + "board_c", LEFT)
        face(p, [(-.6, -1.15, 5.86), (4.6, -1.15, 5.86), (4.6, .5, 6.2), (-.6, .5, 6.2)], BLACK, DOWN)
    F = house(S, "house B", 19.6, 12.9, -41, 4.2, 5.0, 3.1, 9.9, 12.9, seed=12, white=6.5, wins=((.36, .72),), wz=(4.45, .75), gallery=.5, porch=False, over=.8, curl=.62, lean=.9, more=glazed)
    with K._part(S, "house B, small roof", F, 12) as p:
        tiles(p, (-.65, -1.2, 5.93), (4.65, -1.2, 5.93), (4.5, .45, 6.85), (-.5, .45, 6.85), 4, 12, .08)
    at = F @ K.Vector((3.48, -.9, 5.1))
    S.shine(at.x, at.y, at.z, 1.7, V + "glow", .34)
    house(S, "house C", 24.0, 11.2, -38, 6.6, 6.0, 4.15, 8.7, 12.0, seed=13, wins=((.10, .62),), wz=(1.35, .75), gallery=1.1, over=.9, rise=1.35, curl=.7, tile=.46, more=lambda p: maize(p, .35, -.42, 8.4))
    hang(S, "lantern of house C", frame(24.0, 10.8, -38), (5.0, -.4, 8.55), 1.6)
    thicket(S)


def thicket(S):
    """Under the houses it is black: a wood of crooked poles, and only through a few slits between them the pale river."""
    r = random.Random(12)
    slits = [(15.0, 15.7, 0), (16.9, 16.6, .20), (18.7, 19.2, .16), (20.6, 20.2, .24), (22.3, 22.7, .15), (24.6, 24.3, .2), (27.5, 27.5, 0)]      # x at the water, x at the top, half its width
    with S.part("dark under the houses", line=0, sun=0, cast=0) as p:
        for (a, b, w), (c, d, u) in zip(slits, slits[1:]):
            face(p, [(a + w * 1.7, 17.6, WATER - .3), (c - u * 1.7, 17.6, WATER - .3), (d - u * .6, 17.6, 4.7), (b + w * .6, 17.6, 4.7)], GLOOM)
    with S.part("dark poles behind the houses", line=.5, sun=0, cast=0) as p:
        for x, d in ((14.0, .75), (14.7, -.5), (15.6, .9), (16.6, -.4), (17.6, .3), (18.4, 1.0), (19.5, -.6), (20.4, .5), (21.3, -.9), (22.4, .4), (23.4, -.3)):
            timber(p, (x, 17, WATER), (x + d, 17, 4.5), .34, V + "board_d", hl=False, much=0, ends=False)
        for a, b, z, q in ((14.2, 18.9, 1.5, .3), (18.2, 23.4, 1.1, -.25)):
            timber(p, (a, 16.8, z), (b, 16.8, z + q), .22, V + "board_d", hl=False, much=0, ends=False)
    with S.part("poles between them", line=.6, sun=0, cast=0) as p:
        for x, d in ((15.2, .8), (17.1, -.7), (18.9, .6), (20.9, -.8), (22.6, .7)):
            timber(p, (x, 14.5, WATER), (x + d, 14.5, 4.3), .30, BEAM_D, hl=False, much=.3, ends=False)


def hang(S, name, F, at, h, lit=.42, **more):
    """A lantern at a spot of a house that is turned."""
    q = F @ K.Vector(at)
    lantern(S, name, q.x, q.y, q.z, h, lit, **more)


# ================================================================== what the last house stands on, behind the steps
def feet(S):
    with S.part("stone feet of the last house") as p:
        p.rng = random.Random(8)
        stone(p, 21.6, 27, WATER, 3.9, 5.2, .72, DARK_BLOCKS, .3, fine=.5)
        beam(p, 22.3, 27, 4.95, 5.3, 3.95, 4.40, BEAM_D)
        p.poly([(21.6, 5.2, 3.9), (27, 5.2, 3.9), (27, 6.4, 3.9), (21.6, 6.4, 3.9)], V + "block_d")
        face(p, [(21.6, 5.2, WATER), (21.6, 6.2, WATER), (21.6, 6.2, 3.9), (21.6, 5.2, 3.9)], V + "block_d", LEFT)
    with S.part("posts at the last house") as p:
        beam(p, 22.8, 23.2, 4.4, 4.75, 1.4, 4.3, BEAM); beam(p, 24.5, 24.9, 4.4, 4.75, 1.4, 4.3, BEAM)
    with S.part("wall behind the steps") as p:
        p.rng = random.Random(18)
        stone(p, 24.8, 28, WATER, 4.0, 4.0, .66, BLOCKS, .2, fine=.5)
        p.box(24.8, 28, 4.02, 5.2, WATER, 4.0, V + "block_c", skip="fkb", top=V + "step")
    with S.part("ferns on the steps", line=.6) as p:
        bush(p, 23.4, 3.6, 2.15, .95, .55, 28, .32, 3, True); bush(p, 24.7, 3.6, 2.4, .7, .5, 18, .30, 4, True)
