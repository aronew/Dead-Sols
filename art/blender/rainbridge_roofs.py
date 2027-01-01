"""The top of the rain bridge (15 to 24 high): the open storey of the gate house, the roofs she runs over by moonlight, and the red gate tower at the far head.
rainbridge.py calls build(S).

The slopes of the great roof are long and quite clear, for she can slide down them on her knees. What there is to look at stands behind them: the fish tails of
the ridge, a paper swallow that hangs from one of them, lines of small paper flags from house to house. Nothing stands nearer than she runs but the tiles below her feet.
"""
import math
import random

import village_kit as K
from rainbridge_trades import ring
from rainbridge_under import rain
from village_kit import BEAM, BEAM_B, BEAM_D, BLACK, DOWN, FRONT, LEFT, RIGHT, UP, V, WATER, beam, boards, face, lantern, patch, planks, timber
from village_roofs import clay, crest, lip, rafters, tiles_down, under, verge

R = "rainbridge_"
DARK = dict(sun=0, cast=0)
SHADE = dict(sun=0, cast=0, line=0, floor=1)


def build(S):
    gate_house(S)
    wing_roofs(S)
    wing_end(S)
    great_roof(S)
    fish_tails(S)
    kite(S)
    flags(S)
    shadows(S)
    tower(S)
    tower_room(S)


def rect(x0, x1, z0, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


def streak(p, x, z, y, h, mat):
    """Where rain has run down a wall: a few thin lines beside each other, each with its own length."""
    for d, w, q in ((-.11, .028, .62), (-.03, .040, 1.0), (.06, .030, .78), (.13, .022, .45)):
        patch(p, [(x + d - w, z), (x + d + w, z), (x + d + w * .8, z - h * q * .7), (x + d + w * .15, z - h * q), (x + d - w * .6, z - h * q * .8)], y, mat, 0)


def hank(p, x, z, y, s=1.0):
    """A hank of rope on a wooden peg: z is the peg. Four turns lie in each other, and a short cord is wound round them, so nobody takes it for a ring."""
    O = lambda w, h, c: [(x + w * s * math.sin(t * math.tau / 16) * (.62 if math.cos(t * math.tau / 16) > .5 else .84 if math.cos(t * math.tau / 16) > .2 else 1), z + (c + h * math.cos(t * math.tau / 16)) * s) for t in range(16)]
    for i in range(4):                                                     # from the outer turn to the inner one; between them a line of ink
        w, h, c = .250 - .052 * i, .480 - .062 * i, -.400 - .014 * i
        patch(p, O(w + .014, h + .014, c), y, V + "line", .010 + .008 * i); patch(p, O(w, h, c), y, V + ("band_straw", "mk_10_l", "band_straw", "mk_10_l")[i], .014 + .008 * i)
    patch(p, O(.036, .25, -.47), y, V + "board_d", .046)
    for i in range(4):                                                     # the cord, and its end
        h = -.20 - .052 * i
        patch(p, [(x - .19 * s, z + (h - .030) * s), (x + .19 * s, z + (h - .014) * s), (x + .19 * s, z + (h + .030) * s), (x - .19 * s, z + (h + .014) * s)], y, V + "rope", .054)
    K.band(p, [(x + .12 * s, z - .37 * s), (x + .17 * s, z - .50 * s), (x + .15 * s, z - .62 * s)], [.035 * s, .035 * s, .02 * s], y - .06, V + "rope")
    p.box(x - .05 * s, x + .05 * s, y - .20, y, z - .03 * s, z + .07 * s, BEAM, skip="k")


# ================================================================== the gate house
def frame_of(p, x0, x1, z0, z1, y, n):
    for i in range(n + 1):
        x = x0 + .16 + (x1 - x0 - .32) * i / n
        beam(p, x - .16, x + .16, y - .3, y, z0, z1, BEAM_B, much=.4, skip="kbt")


def cape(p, x, y, z, h, seed, hat=True, rows=(V + "mk_straw", V + "mk_10", V + "mk_10_d", V + "mk_straw", V + "mk_10")):
    """A cape of straw on a peg, the hat over it. In this light it looks like somebody who stands at the wall."""
    r = random.Random(seed)
    w = h * .28
    n = 8
    low = [(x - w + 2 * w * i / (2 * n), z - h + (.10 if i % 2 else 0) + r.uniform(0, .05)) for i in range(2 * n + 1)]
    L = [(x - .10, z), (x - w * .62, z - h * .16), (x - w * .86, z - h * .5), *low, (x + w * .86, z - h * .5), (x + w * .62, z - h * .16), (x + .10, z)]
    patch(p, [(a + (.03 if a > x else -.03), b - .02) for a, b in L], y, V + "line", 0)
    patch(p, L, y, rows[0], .01)
    patch(p, [(x + .10, z), (x + w * .62, z - h * .16), (x + w * .86, z - h * .5), *low[:n + 2:-1], (x + w * .2, z - h * .5)], y, rows[1], .015)
    for i in range(1, 4):                                                  # its layers
        t = z - h * (.20 + .20 * i)
        q = w * (.60 + .11 * i)
        patch(p, [(x - q, t)] + [(x - q + 2 * q * (k + .5) / 6, t - (.10 if k % 2 else .04)) for k in range(6)] + [(x + q, t), (x + q, t + .03), (x - q, t + .03)], y, rows[2], .02)
    if hat:
        H = [(x - .56, z - .06), (x - .03, z + .36), (x + .03, z + .36), (x + .56, z - .06), (x + .30, z - .13), (x - .30, z - .13)]
        patch(p, [(x - .60, z - .07), (x - .03, z + .41), (x + .03, z + .41), (x + .60, z - .07), (x + .31, z - .17), (x - .31, z - .17)], y, V + "line", .03)
        patch(p, H, y, rows[3], .035); patch(p, [(x + .03, z + .36), (x + .56, z - .06), (x + .30, z - .13), (x + .08, z - .11)], y, rows[4], .04)


def gate_house(S):
    """An open storey of posts on the head of the bridge, where the keeper took the toll. His board is still there, and the capes of straw hang in their row. One peg is empty."""
    Y = 3.0
    with S.part("gate house, back", **DARK) as p:
        r = p.rng = random.Random(5)
        for a, b in ((10.2, 20.9), (24.4, 27.8)):
            boards(p, a, b, 15, 19.9, Y, step=.9, much=.2)
        frame_of(p, 10.2, 27.8, 15, 19.9, Y - .04, 5)
        beam(p, 10, 28, 2.5, 2.9, 19.3, 19.8, BEAM_D, much=.3)
        beam(p, 10, 28, -1.3, -1.0, 19.75, 20.1, BEAM, much=.4)
        K.window(p, 11.1, 13.1, 16.5, 18.5, Y, 4, 3)
        for a, b in ((14.1, 17.1), (24.6, 27.4)):                          # two rails with pegs
            beam(p, a, b, Y - .16, Y - .03, 18.72, 18.90, BEAM, much=.3, skip="k")
        for i, x in enumerate((14.48, 15.16, 15.84, 16.52)):
            p.box(x - .03, x + .03, Y - .30, Y - .16, 18.78, 18.84, BEAM, skip="k")
        beam(p, 20.9, 24.4, Y - .3, Y - .1, 18.9, 19.3, BEAM_D, much=.3, skip="k")      # the open bay looks out over the river
    with S.part("gate house, capes", clean=1, **DARK) as p:
        for i, x in enumerate((14.48, 15.16, 16.52)):                      # one peg is empty. Whose cape that was: see the boat at the landing
            cape(p, x, Y - .34, 18.66, 1.9 + .12 * (i % 2), (0, 1, 3)[i])
        for i, x in enumerate((25.3, 26.5)):
            cape(p, x, Y - .34, 18.66, 1.85, 10 + i)
    with S.part("gate house, rail", clean=1, **DARK) as p:
        p.rng = random.Random(11)
        K.rail(p, 21.1, 24.2, Y - .2, 15.0, 1.2, .36)
    with S.part("gate house, toll board", **DARK) as p:
        r = random.Random(8)
        a, b = 17.75, 20.55
        p.box(a, b, Y - .16, Y - .03, 16.55, 18.75, V + "mk_10_d", skip="k")
        beam(p, a - .1, b + .1, Y - .22, Y - .1, 18.72, 18.90, BEAM, much=.3, skip="k"); beam(p, a - .1, b + .1, Y - .22, Y - .1, 16.42, 16.58, BEAM, much=.3, skip="k")
        for j in range(3):                                                 # a wooden tag for everybody who is on the bridge; the last one is red
            patch(p, rect(a + .1, b - .1, 18.52 - .70 * j, 18.56 - .70 * j), Y - .16, V + "mk_dark", .01)
            for i in range(9):
                x, last = a + .28 + .28 * i, (i, j) == (6, 2)
                if r.random() < .78 and (i, j) not in ((5, 2), (7, 2)) or last:
                    L = [(x - .09, 17.98 - .70 * j), (x + .09, 17.98 - .70 * j), (x + .09, 18.42 - .70 * j), (x, 18.50 - .70 * j), (x - .09, 18.42 - .70 * j)]
                    patch(p, L, Y - .16, V + ("lan_hot" if last else r.choice(("mk_2_d", "mk_10", "mk_0_d"))), .02)
                    patch(p, rect(x - .02, x + .02, 18.06 - .70 * j, 18.30 - .70 * j), Y - .16, V + "mk_dark", .03)
    with S.part("gate house, sill", **DARK) as p:                          # the keeper's low desk under the window
        p.rng = random.Random(9)
        beam(p, 10.9, 13.3, 2.1, 2.9, 15.92, 16.04, BEAM, much=.5, skip="k"); p.box(11.0, 13.2, 2.25, 2.9, 15.0, 15.92, V + "board_b", skip="kb")
        for x in (11.7, 12.5):
            patch(p, rect(x - .30, x + .30, 15.35, 15.75), 2.25, V + "board_c", .01); patch(p, ring(x, 15.55, .05, n=7), 2.25, V + "iron", .02)
        p.lathe(12.9, 2.4, [(.12, 16.04), (.15, 16.20), (.09, 16.34)], V + "mk_jar_b", 9)
        p.box(11.2, 12.0, 2.3, 2.7, 16.04, 16.14, V + "mk_2_d", skip="kb"); p.box(11.25, 11.95, 2.3, 2.7, 16.14, 16.22, V + "mk_1_d", skip="kb")
    with S.part("gallery of the gate house, floor", floor=1, sun=0) as p:
        p.rng = random.Random(6)
        planks(p, 18, 28, 15, -1.3, 3.0, .34, .8)
    with S.part("gallery of the gate house, moonlight", **SHADE) as p:
        face(p, [(21.1, 2.9, 15.012), (24.2, 2.9, 15.012), (23.2, -1.28, 15.012), (20.1, -1.28, 15.012)], V + "moonfloor", UP)
    with S.part("gallery of the gate house, underneath", **DARK) as p:
        under(p, 18.05, 27.95, 14.66, -1.25, 3.0)
    K.roof(S, "gate house, roof", K.frame(0, 0), 9.4, 28.6, -2.1, 5.2, 20.2, 23.8, 7, 34, .9, 5, fine=.4)
    with S.part("gate house, name board", reads=1, **DARK) as p:           # the sign for rain, the same as on the key stone under the bridge
        p.rng = random.Random(7)
        x, z, y = 10.05, 18.55, -1.44
        p.box(x - .62, x + .62, y, y + .14, z - .74, z + .74, BEAM, skip="k"); patch(p, rect(x - .52, x + .52, z - .64, z + .64), y, V + "mk_10_d", .01)
        rain(p, x, z, y, .86, V + "mk_2", .02)
    lantern(S, "gate house, lantern", 20.98, .7, 19.7, 1.2)
    lantern(S, "gate house, lantern 2", 27.2, .7, 19.7, 1.0)


# ================================================================== the roofs
def wing_roofs(S):
    """The roofs of both wings of the street: she runs along their ridges, 15 high."""
    for n, (x0, x1) in enumerate(((28.0, 37.05), (60.95, 77.0))):
        with S.part(f"wing {n}, ridge", floor=1, sun=0) as p:
            p.rng = random.Random(10 + n)
            crest(p, x0, x1 + .16 * n, 15.0)                               # the right one reaches over the edge of its gable
        with S.part(f"wing {n}, tiles", sun=0) as p:
            p.rng = random.Random(12 + n)
            clay(p, (x0, -2.3, 13.95), (x1, -2.3, 13.95), (x1, -.24, 14.86), (x0, -.24, 14.86), 5, round((x1 - x0) / .52), .04, fine=False)
            face(p, [(x0, .4, 14.9), (x1, .4, 14.9), (x1, 3.6, 13.6), (x0, 3.6, 13.6)], V + "tile_c", (0, 1, 1))
            face(p, [(x0, -2.19, 13.80), (x1, -2.19, 13.80), (x1, -2.19, 13.985), (x0, -2.19, 13.985)], V + "under_a")      # nothing shines through between the round tile ends
            beam(p, x0, x1, -2.1, -1.9, 13.55, 13.85, BEAM, much=.4)
        with S.part(f"wing {n}, underneath", **DARK) as p:
            rafters(p, x0, x1, -2.2, 3.2, 13.85, 14.0, .8, deep=False)
            under(p, x0 - 10 if n == 0 else x0, x1 - .1, 14.0, -1.0, 3.2)      # it ends where the floor of the tower's storey is open


def wing_end(S):
    """The roof of the right wing ends where the floor of the tower's storey is open: a gable of boards that follows it, pale tiles along its edge. One sees it from the low bank
    and from the tea bales."""
    x = 77.06
    with S.part("wing 1, its gable", **DARK) as p:
        p.rng = random.Random(15)
        L = [(-2.28, 13.50), (3.10, 13.50), (3.10, 13.80), (.44, 14.86), (-.26, 14.86), (-2.28, 13.94)]
        p.extrude(L, "yz", x - .08, x, V + "board_b", side=BEAM_D)
        face(p, [(x + .01, -2.28, 13.50), (x + .01, 3.10, 13.50), (x + .01, 3.10, 13.70), (x + .01, -2.28, 13.70)], BEAM, RIGHT)      # the beam under it
        for i in range(1, 4):                                              # the joints of its boards
            y = -2.28 + .77 * i
            p.wire([(x + .014, y, 13.72), (x + .014, y, min(14.80, 13.84 + .45 * (y + 2.28)))], .6)
        a, b = (-2.36, 13.96), (-.20, 14.93)                               # a pale row along the slope in front
        for i in range(5):
            (u, c), (v, d) = ((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in (i / 5, (i + 1) / 5))
            face(p, [(x + .09, u + .012, c - .12), (x + .09, v - .012, d - .12), (x + .09, v - .012, d + .05), (x + .09, u + .012, c + .05)], V + "ridge", RIGHT)
            face(p, [(x + .094, u + .012, c), (x + .094, v - .012, d), (x + .094, v - .012, d + .04), (x + .094, u + .012, c + .04)], V + "ridge_hl", RIGHT)
        face(p, [(x - .05, a[0], a[1] + .05), (x + .09, a[0], a[1] + .05), (x + .09, b[0], b[1] + .05), (x - .05, b[0], b[1] + .05)], V + "ridge", UP)
        face(p, [(x + .09, -2.37, 13.84), (x + .09, -2.37, 14.01), (x - .05, -2.37, 14.01), (x - .05, -2.37, 13.84)], V + "ridge")
        face(p, [(x + .09, .40, 14.80), (x + .09, 3.16, 13.72), (x + .09, 3.16, 13.89), (x + .09, .40, 14.97)], V + "ridge", RIGHT)     # and one along the slope behind


def great_roof(S):
    """The roof of the hall: its slopes fall to the left and to the right, quite clear, so that she can slide down them on her knees."""
    with S.part("great roof, crest", floor=1, sun=0) as p:
        p.rng = random.Random(20)
        crest(p, 45.0, 53.0, 21.0, -1.7, 2.4, .24)
    with S.part("great roof, front", sun=0) as p:                          # its short front slope, with a horn at both corners
        p.rng = random.Random(24)
        clay(p, (43.9, -3.1, 19.55), (54.1, -3.1, 19.55), (53.0, -1.74, 20.86), (45.0, -1.74, 20.86), 4, 19, .05, fine=False)
        face(p, [(44.0, -3.02, 19.40), (54.0, -3.02, 19.40), (54.0, -3.02, 19.585), (44.0, -3.02, 19.585)], V + "under_a")       # nothing shines through between the round tile ends
        beam(p, 44.1, 53.9, -2.95, -2.75, 19.15, 19.45, BEAM, much=.4)
        face(p, [(44.0, -3.0, 19.45), (54.0, -3.0, 19.45), (53.0, -1.6, 20.6), (45.0, -1.6, 20.6)], V + "under_c", DOWN)
    with S.part("great roof, horns", sun=0) as p:
        for s in (-1, 1):
            q = K.smooth([(49 + s * 3.9, -1.76, 20.90), (49 + s * 4.45, -2.42, 20.14), (49 + s * 5.0, -3.08, 19.52), (49 + s * 5.40, -3.22, 19.46), (49 + s * 5.72, -3.28, 19.86)], 3)
            K.ribbon(p, q if s > 0 else q[::-1], .24, .2, V + "ridge", V + "ridge_hl", 0, (0, 1) if s > 0 else (1, 0))
    with S.part("great roof, right slope", floor=1, line=.55, sun=0) as p:
        p.rng = random.Random(21)
        tiles_down(p, 53.0, 21.0, 61.0, 17.0, -1.7, 2.6, 9, 6)
    with S.part("great roof, left slope", floor=1, line=.55, sun=0) as p:      # the same slope, mirrored
        p.rng = random.Random(22)
        d = .05
        clay(p, (37.0, 2.6, 17 - d), (37.0, -1.7, 17 - d), (45.0, -1.7, 21 - d), (45.0, 2.6, 21 - d), 9, 6, 0, caps=False, hl=.25, fine=False, calm=True)
    with S.part("great roof, edge", sun=0) as p:
        p.rng = random.Random(23)
        timber(p, (53.0, -1.62, 20.62), (61.0, -1.62, 16.62), .36, BEAM, .10, ends=False); timber(p, (45.0, -1.62, 20.62), (37.0, -1.62, 16.62), .36, BEAM, .10, ends=False)
        beam(p, 44.6, 53.4, -1.68, -1.5, 20.40, 20.78, BEAM)
        verge(p, 53.0, 21.0, 61.0, 17.0, -1.72, 18)
        verge(p, 45.0, 21.0, 37.0, 17.0, -1.72, 18)
        for x, s in ((37.0, 1), (61.0, -1)):                               # the corner posts. They stand under the roof, not on the wing, so nobody gets behind them
            a, b = sorted((x + s * .02, x + s * .42))
            beam(p, a, b, -1.86, -1.4, 14.0, 16.84, BEAM_B, skip="k")
    with S.part("great roof, ends", **DARK) as p:                          # the step down to the wings: a wall of upright boards, a strip over them, the lowest tiles
        p.rng = random.Random(26)
        low = lambda y: 15.0 + .45 * min(0, y + .2)                        # the boards stand on the roof of the wing, which falls away to the front
        for x, to in ((37.0, LEFT), (61.0, RIGHT)):
            s = to[0]
            wall = lambda o, a, b, c, d, mat, up=0: face(p, [(x + s * o, a, c(a) + up), (x + s * o, min(max(-.2, a), b), c(min(max(-.2, a), b)) + up), (x + s * o, b, c(b) + up), (x + s * o, b, d), (x + s * o, a, d)], mat, to)
            wall(0, -1.6, 4.42, low, 16.9, V + "crack")
            n = 7
            for i in range(n):
                wall(.02, -1.6 + 6.02 * i / n + .03, -1.6 + 6.02 * (i + 1) / n - .03, low, 16.9, V + ("board_a", "board_b", "board_a", "board_c")[i % 4])
            for a, b in ((-1.6, -.2), (-.2, 4.42)):                        # a strip along their feet
                face(p, [(x + s * .05, a, low(a) - .02), (x + s * .05, b, low(b) - .02), (x + s * .05, b, low(b) + .14), (x + s * .05, a, low(a) + .14)], BEAM_D, to)
            u, v = sorted((x, x + s * .10)); p.box(u, v, -1.64, 4.46, 16.52, 16.72, BEAM, skip="k")
            u, v = sorted((x - s * .30, x + s * .16)); p.box(u, v, -1.90, 2.64, 16.86, 17.0, V + "ridge", skip="k")
            u, v = sorted((x, x + s * .13)); p.box(u, v, 2.64, 4.50, 16.72, 16.86, V + "ridge", skip="k", bottom=BEAM_D, **{"right" if s < 0 else "left": BEAM_D})
            e = x + s * .165
            face(p, [(e, -1.90, 16.94), (e, 2.64, 16.94), (e, 2.64, 17.0), (e, -1.90, 17.0)], V + "ridge_hl", to)
            for i in range(8):                                             # their round ends, side by side
                a, b = -1.76 + .55 * i + .02, -1.76 + .55 * (i + 1) - .02
                m, w = (a + b) / 2, (b - a) / 2
                face(p, [(e + s * .01, a, 16.90), (e + s * .01, m - w * .62, 16.76), (e + s * .01, m, 16.71), (e + s * .01, m + w * .62, 16.76), (e + s * .01, b, 16.90)], V + "ridge", to)
    with S.part("great roof, underneath", clean=1, **DARK) as p:             # what is spilled on the ridge does not come through the roof
        for a, b, c, d in ((37.0, 16.7, 45.0, 20.7), (53.0, 20.7, 61.0, 16.7)):
            n = (0, 0, -1)
            face(p, [(a, -1.55, b), (c, -1.55, d), (c, 4.4, d), (a, 4.4, b)], V + "under_a", n)
            for i in range(7):
                y = -1.2 + .85 * i
                face(p, [(a, y, b - .1), (c, y, d - .1), (c, y + .2, d - .1), (a, y + .2, b - .1)], V + "under_c", n)
        under(p, 45.0, 53.0, 20.75, -1.55, 4.4)


def fish_tails(S):
    """At both ends of the great ridge a fish of clay stands on its head and bites the ridge, as on old gates, with its tail up in the air. They stand behind her."""
    for s, x in ((1, 45.45), (-1, 52.55)):
        with S.part(f"fish tail {x}", sun=0, clean=1) as p:
            L = [(-.44, 0), (.50, 0), (.76, .14), (.56, .25), (.74, .40), (.52, .58), (.27, .78), (.12, 1.02), (.09, 1.26), (.36, 1.42), (.66, 1.86), (.24, 1.74), (.05, 2.06), (-.12, 1.74), (-.52, 1.88), (-.34, 1.44),
                 (-.20, 1.24), (-.27, 1.00), (-.60, .96), (-.44, .74), (-.74, .60), (-.52, .40), (-.70, .18)]
            X = lambda a, b: (x + s * a * .92, 20.9 + b * .92)
            p.extrude([X(a, b) for a, b in L][::s], "xz", 2.5, 2.80, V + "ridge", side=V + "ridge_hl", back=False)
            patch(p, [X(a, b) for a, b in ((.44, .04), (.68, .14), (.48, .25), (.66, .40), (.46, .55), (.22, .76), (.07, 1.02), (.02, 1.26), (-.06, 1.26), (-.02, .98), (.10, .66), (.20, .36), (.18, .04))], 2.5, V + "ridge_hl", .01)
            p.wire([(X(a, b)[0], 2.48, X(a, b)[1]) for a, b in ((.24, .44), (.34, .49), (.44, .44))], 1.1); p.wire([(X(a, b)[0], 2.48, X(a, b)[1]) for a, b in ((.10, .62), (.18, .42), (.13, .20))], .8)
            for a, b, c in ((-.14, .22, .15), (-.34, .44, .14), (-.06, .50, .14), (-.24, .72, .13), (-.02, .76, .11)):      # its scales
                p.wire([(X(a - c, b + .07)[0], 2.48, X(0, b + .07)[1]), (X(a, b)[0], 2.48, X(0, b - .07)[1]), (X(a + c, b + .07)[0], 2.48, X(0, b + .07)[1])], .7)
            for a, b in ((.44, 1.66), (.05, 1.86), (-.34, 1.70)):          # the rays of its tail
                p.wire([(X(-.05, 1.34)[0], 2.48, X(0, 1.34)[1]), (X(a, b)[0], 2.48, X(0, b)[1])], .6)
            p.box(x - .7, x + .7, 2.4, 2.96, 20.7, 20.92, V + "ridge", skip="kb")
    with S.part("great roof, back edge", sun=0) as p:                      # the rim of the ridge behind her feet
        p.rng = random.Random(27)
        for i in range(12):
            a = 46.3 + 5.4 * i / 12
            p.box(a + .01, a + .44, 2.42, 2.7, 20.9, 21.12, V + ("ridge", "tile_a")[i % 2], skip="kb")


def kite(S):
    """A paper kite somebody lost: its line is caught on the right fish tail, and it hangs there and turns a little. Its tail with the bows lies down the slope."""
    x, z, y, k = 54.55, 23.45, 2.75, 1.25
    c, s = math.cos(math.radians(-20)), math.sin(math.radians(-20))
    X = lambda u, v: (x + k * (u * c - v * s), z + k * (u * s + v * c))
    top, left, right, low, mid = (0, .78), (-.66, .24), (.66, .24), (0, -1.0), (0, .24)
    with S.part("paper kite", swing=(22.3, .030, 6.2, 0), sun=0, cast=0, clean=1) as p:
        for L, m in (((top, mid, left), "kite"), ((top, right, mid), "kite_red"), ((left, mid, low), "kite_red"), ((mid, right, low), "kite_d")):
            patch(p, [X(*q) for q in L], y, R + m, 0)
        for a, b in ((top, low), (left, right)):                           # its two sticks
            K.band(p, [X(*a), X(*b)], [.05, .05], y - .01, V + "mk_10_d")
        p.wire([(X(*q)[0], y - .012, X(*q)[1]) for q in (top, right, low, left, top)], .8)
    with S.part("paper kite, tail", swing=(22.3, .045, 6.2, .5), sun=0, cast=0, clean=1) as p:
        P = [X(*low), (54.62, 21.75), (55.0, 21.35), (54.85, 20.9), (55.35, 20.55), (55.9, 20.45), (56.3, 20.0)]
        Q = [(a, b) for a, _, b in K.smooth([(a, y, b) for a, b in P], 3)]
        K.band(p, Q, [.045] * len(Q), y - .01, V + "rope")
        for i, n in enumerate((4, 8, 12, 15)):
            (a, b), (u, v) = Q[n], Q[n + 1]
            d = math.hypot(u - a, v - b); e, g = (u - a) / d, (v - b) / d
            at = lambda q, w: (a + e * q - g * w, b + g * q + e * w)
            for o in (-1, 1):
                patch(p, [at(0, 0), at(.13, .27 * o), at(-.13, .27 * o)], y - .02, R + ("kite", "kite_red")[i % 2], 0)
    with S.part("line of the kite", sun=0, cast=0, line=0, clean=1) as p:
        K.band(p, [X(*mid), (53.55, 22.75), (52.62, 22.05), (52.35, 21.7)], [.03] * 4, 2.46, V + "rope")


def flags(S):
    """Two slack lines with small paper flags, left over from a feast: from the gate house to the great roof, and from there to the tower. They show where the way goes."""
    for n, (a, b, sag, k) in enumerate((((28.35, 24.15), (45.40, 22.10), 1.1, 15), ((52.60, 22.10), (73.6, 22.55), 1.1, 18))):
        at = lambda t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - 4 * sag * t * (1 - t))
        y = 2.62
        with S.part(f"flags {n}, line", sun=0, cast=0, line=0, clean=1) as p:
            K.band(p, [at(i / 18) for i in range(19)], [.035] * 19, y, V + "rope")
        r = random.Random(31 + n)
        for part in range(3):
            with S.part(f"flags {n} {part}", swing=(at(.2 + .3 * part)[1] + .1, .10, 3.1 + .5 * part, part * 1.1), line=.6, sun=0, cast=0, clean=1) as p:
                for i in range(part, k, 3):
                    t = (i + .6) / (k + .2)
                    if r.random() < .14:                                   # some are gone
                        continue
                    (x, z), (u, v) = at(t), at(t + .016)
                    h = r.uniform(.46, .62)
                    torn = r.random() < .3
                    face(p, [(x, y - .01, z), (u, y - .01, v), (u + .03, y - .01, v - h), ((x + u) / 2, y - .01, z - h * (.62 if torn else .84)), (x + .03, y - .01, z - h)], R + ("kite", "kite_red", "kite", "kite_blue")[i % 4])


def shadows(S):
    """What the moon leaves dark on the tiles: each with one hard edge. The long slopes stay clear."""
    with S.part("shadows on the roofs", **SHADE) as p:
        for a, b, c, d in ((28.0, 30.3, 28.0, 29.1), (34.9, 37.05, 36.1, 37.05)):      # of the gate house, and of the step up to the great roof, on the left wing
            face(p, [(a, -2.32, 13.99), (b, -2.32, 13.99), (d, -.25, 14.92), (c, -.25, 14.92)], V + "shade", (0, -1, .6))
        for a, b, c, d in ((60.95, 63.1, 60.95, 61.9), (71.6, 77.0, 73.3, 77.0)):
            face(p, [(a, -2.32, 13.99), (b, -2.32, 13.99), (d, -.25, 14.92), (c, -.25, 14.92)], V + "shade", (0, -1, .6))
        for x, s in ((45.5, 1), (52.5, -1)):                               # the two fish tails lie long across the ridge
            face(p, [(x - .6, 2.4, 21.012), (x + .55, 2.4, 21.012), (x - s * .1 + .25, -1.68, 21.012), (x - s * .1 - .35, -1.68, 21.012)], V + "shade", UP)


# ================================================================== the gate tower
TONES = (R + "sand_a", R + "sand_b", R + "sand_c", R + "sand_a")


def tower(S):
    """The gate tower at the far head of the bridge: red stone, corner stones, barred windows, a lantern on an iron arm, ivy, and a tiled roof with horns high over the way.
    Nobody climbs it. Under its eaves the sign for rain."""
    x0, x1, y = 82.0, 86.0, -1.3
    with S.part("tower", sun=0) as p:
        r = p.rng = random.Random(80)
        p.box(x0, x1, y, 4.5, 8.0, 22.5, R + "sand_joint", skip="kt", left=R + "sand_d", right=R + "sand_d", bottom=V + "under_a")
        z, j = 8.0, 0
        while z < 21.9:                                                    # courses, corner stones at both ends, darker and wet towards its foot
            e = z + .66
            long = 1.02 if j % 2 else .66
            for a, b in ((x0, x0 + long), (x1 - long, x1)):
                patch(p, rect(a + .02, b - .02, z + .02, e - .02), y, R + ("ring_b", "ring_a")[j % 3 == 0], .03)
                patch(p, rect(a + .04, b - .04, e - .085, e - .03), y, R + "ring_hl", .036)
            u = x0 + long
            while u < x1 - long - .02:
                v = min(x1 - long, u + r.uniform(.85, 1.5)); v = x1 - long if x1 - long - v < .4 else v
                m = r.choice((R + "wet_a", R + "wet_b", R + "sand_c")) if z < 9.6 else r.choice(TONES)
                patch(p, rect(u + .025, v - .025, z + .025, e - .025), y, m, .012)
                r.random() < .5 and z > 9.6 and patch(p, rect(u + .05, v - r.uniform(.05, .4), e - .09, e - .04), y, R + "sand_hl", .018)
                u = v
            z, j = e, j + 1
        for x, to in ((x0, LEFT), (x1, RIGHT)):
            for j in range(21):
                p.wire([(x + to[0] * .01, y, 8 + .66 * j), (x + to[0] * .01, 4.5, 8 + .66 * j)], .5)
        for z in (14.0, 20.1):                                             # two bands of stone that stand out
            p.box(x0 - .18, x1 + .18, y - .22, 4.5, z, z + .36, R + "ring_b", skip="k"); patch(p, rect(x0 - .18, x1 + .18, z + .27, z + .34), y - .22, R + "ring_hl")
    with S.part("tower, foot", sun=0) as p:                                # it stands on the last pier; one row of stones carries what hangs over the river
        p.box(x0 - .10, x1 + .10, y - .10, 4.5, 7.70, 8.0, R + "ring_b", skip="k", bottom=V + "under_a"); patch(p, rect(x0 - .10, x1 + .10, 7.91, 7.98), y - .10, R + "ring_hl")
        p.box(x0, x1, .80, 4.5, 6.9, 7.72, R + "sand_d", skip="ktb")
        for i in range(4):
            a = x0 + .06 + 1.093 * i
            p.extrude([(.82, 6.92), (.82, 7.70), (-1.22, 7.70), (-1.22, 7.20)], "yz", a, a + .60, R + "ring_a", side=R + "ring_a", back=True)
    with S.part("tower, windows", sun=0, cast=0) as p:
        for cx, z0, w, h in ((84.0, 15.7, .62, 2.5), (84.0, 10.0, .52, 2.1)):
            A = lambda o, low=0.0: [(cx - w - o, z0 - low), (cx + w + o, z0 - low)] + [(cx + (w + o) * math.cos(t * math.pi / 8), z0 + h - w + (w + o) * math.sin(t * math.pi / 8)) for t in range(9)]
            patch(p, A(.24), y, R + "ring_b", .05); patch(p, A(.0), y, V + "mk_hole", .056)
            n = 9
            for i in range(n):                                             # wedge stones round its head
                a, b = math.pi * i / n + .02, math.pi * (i + 1) / n - .02
                q = lambda t, u: (cx - u * math.cos(t), z0 + h - w + u * math.sin(t))
                patch(p, [q(a, w + .02), q(b, w + .02), q(b, w + .24), q(a, w + .24)], y, R + ("ring_a", "ring_b")[i % 2], .06)
            patch(p, [(cx - w, z0), (cx - w * .55, z0), (cx - w * .55, z0 + h - w * .2), (cx - w, z0 + h - w * .9)], y, R + "sand_d", .06)      # how thick the wall is
            for i in range(3):
                x = cx - w * .42 + w * .48 * i
                patch(p, rect(x - .035, x + .035, z0, z0 + h - .04 - .12 * abs(i - .8)), y, V + "iron", .066)
            for t in (.34, .68):
                patch(p, rect(cx - w, cx + w, z0 + h * t - .03, z0 + h * t + .03), y, V + "iron", .07)
            p.box(cx - w - .34, cx + w + .34, y - .24, y, z0 - .24, z0, R + "ring_a", skip="k"); patch(p, rect(cx - w - .32, cx + w + .32, z0 - .08, z0 - .02), y - .24, R + "ring_hl")
    with S.part("tower, weather", sun=0, cast=0, line=0) as p:
        p.rng = random.Random(82)
        for x, z, h in ((82.9, 20.08, 2.4), (83.15, 20.08, 1.3), (85.3, 20.08, 3.0), (83.3, 15.44, 1.2), (84.75, 15.44, .9), (85.1, 13.98, 2.1), (82.6, 13.98, 1.5), (83.45, 9.74, 1.2), (84.6, 9.74, 1.4)):
            streak(p, x, z, y - .03, h * .7, R + "sand_sh")
        patch(p, [(x0, 22.3), (x1, 22.3), (x1, 21.50), (x0, 21.20)], y, V + "shade", .09)      # the shadow of the eaves
    with S.part("tower, ivy", sun=0, cast=0) as p:                          # it has climbed the right edge from the river to the first band
        for x, z, w, h, n in ((85.6, 8.5, .55, .8, 30), (85.75, 9.8, .42, .9, 26), (85.5, 11.2, .55, .8, 30), (85.8, 12.5, .34, .8, 20), (85.35, 13.3, .55, .5, 22), (82.3, 14.6, .36, .42, 16)):
            K.bush(p, x, y - .12, z, w, h, n, .22, int(x * 10 + z))
    with S.part("tower, its sign", sun=0, cast=0, line=0, reads=1) as p:
        cx, z = 84.0, 20.98
        patch(p, rect(cx - .66, cx + .66, z - .50, z + .50), y, R + "ring_hl", .05); patch(p, rect(cx - .58, cx + .58, z - .42, z + .42), y, R + "sand_d", .056)
        rain(p, cx, z, y, .68, R + "ring_hl", .07)
    with S.part("tower, iron arm", **DARK) as p:
        p.box(80.85, 82.1, y - .14, y - .06, 19.30, 19.38, V + "iron", skip="k"); K._bar(p, (82.05, y - .10, 18.72), (81.45, y - .10, 19.32), .07, V + "iron"); p.box(81.98, 82.1, y - .16, y, 18.6, 19.5, V + "iron", skip="k")
    # the roof: eaves that reach far out, brackets under them, a horn at each corner
    with S.part("tower, brackets", **DARK) as p:
        p.rng = random.Random(83)
        for i in range(5):
            x = x0 + .25 + 3.5 * i / 4
            p.box(x - .20, x + .20, y - .30, y, 21.55, 21.78, BEAM_B, skip="k"); p.box(x - .34, x + .34, y - .62, y, 21.78, 22.00, BEAM, skip="k"); p.box(x - .14, x + .14, y - .95, y, 22.00, 22.18, BEAM_D, skip="k")
        beam(p, x0 - .9, x1 + .9, y - .98, y - .70, 22.12, 22.34, BEAM, much=.4)
        face(p, [(x0 - 1.5, y - 1.7, 22.30), (x1 + 1.5, y - 1.7, 22.30), (x1, 1, 22.7), (x0, 1, 22.7)], BLACK, DOWN)
        for i in range(12):
            u = x0 - 1.2 + 6.4 * i / 11
            p.box(u - .07, u + .07, y - 1.62, y - .6, 22.20, 22.32, BEAM_D, skip="kt")
    with S.part("tower, roof", sun=0) as p:
        p.rng = random.Random(84)
        clay(p, (x0 - 1.7, y - 1.8, 22.34), (x1 + 1.7, y - 1.8, 22.34), (x1 - .5, 1.6, 25.1), (x0 + .5, 1.6, 25.1), 9, 15, .30, fine=False)
        for s, x in ((-1, x0), (1, x1)):                                   # the eaves at its two sides, seen from below
            face(p, [(x + s * 1.7, y - 1.8, 22.34), (x + s * 1.7, -.5, 22.34), (x, -.5, 22.55), (x, y, 22.55)], BLACK, DOWN)
            a, b = sorted((x + s * 1.56, x + s * 1.74)); p.box(a, b, y - 1.78, -.5, 22.28, 22.50, V + "tile_c", skip="k")
    with S.part("tower, horns", sun=0) as p:
        for s, x in ((-1, x0), (1, x1)):
            at = lambda t: (x + s * (2.2 * t - .56), 1.6 - 4.7 * t, 25.1 - 2.76 * t - .30 * math.sin(math.pi * t) - .03)      # the edge of the tiles: a horn lies on it, and no sky shows between them
            q = K.smooth([at(0), at(.24), at(.48), at(.72), at(.93), (x + s * 2.04, -3.28, 22.52), (x + s * 2.30, -3.40, 22.98)], 3)
            K.ribbon(p, q if s > 0 else q[::-1], .30, .26, V + "ridge", V + "ridge_hl", .6, (0, 1) if s > 0 else (1, 0))
        K.ridge(p, (x0 + .4, 1.5, 25.05), (x1 - .4, 1.5, 25.05), .22, .42)
    lantern(S, "tower, lantern", 81.15, y - .1, 19.2, .95)


def tower_room(S):
    """The open storey before the tower. Its floor is open over the tea bales, a hook hangs down through it: the way goes down there."""
    with S.part("tower room, back", **DARK) as p:
        p.rng = random.Random(81)
        boards(p, 74.4, 82, 14, 19.9, 3.0, step=.9, much=.2)
        K.window(p, 78.6, 81.0, 16.5, 18.5, 3.0, 4, 3)
        frame_of(p, 74.3, 82.0, 15, 19.9, 2.96, 2)
        beam(p, 74, 82, -1.3, -1.0, 19.75, 20.1, BEAM, much=.4)
        beam(p, 77.2, 81.9, 1.2, 1.6, 19.55, 19.85, BEAM, much=.4)
        p.cyl((79.02, 1.1, 19.4), (79.02, 1.7, 19.4), .28, V + "wheel", 12)
        beam(p, 77.0, 82.0, 2.62, 3.0, 13.72, 14.06, BEAM, much=.4)         # the wall stands on it; before it the floor is open from side to side
        hank(p, 75.95, 18.0, 2.94)
    with S.part("tower room, moonlight on the edge", **SHADE) as p:
        face(p, [(75.2, .40, 15.012), (77.0, .40, 15.012), (77.0, -.24, 15.012), (75.0, -.24, 15.012)], V + "moonfloor", UP)
    K.roof(S, "tower room, roof", K.frame(0, 0), 73.3, 82.0, -2.1, 5.2, 20.2, 22.3, 5, 16, .9, 7, ends=(1, 0), fine=.4)
    lantern(S, "tower room, lantern", 75.0, .7, 19.7, 1.2)
