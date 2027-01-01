"""The street of the rain bridge (x 18 to 82, 9 to 15 high): seven shut stalls, the quiet hall of umbrellas under the great roof, the tea bales under the
tower, and the hatch before the shut gate of the town with the barge below it. rainbridge.py calls build(S).

Every shut stall is another trade, and one sees which from its shape and its board (rainbridge_trades.py). Its open twin stands below it in the water.
Between two stalls the street is open to the river. The depths: she runs at 0, boards hang at 1.9, the shut fronts stand at 2.95.
"""
import math
import random

import village_kit as K
from rainbridge_trades import STALLS, board, lay, ring
from rainbridge_roofs import hank
from village_kit import BEAM, BEAM_B, BEAM_D, BLACK, DOWN, FRONT, LEFT, RIGHT, UP, V, WATER, beam, boards, face, lantern, patch, planks, timber
from village_roofs import lip, side_boards, under

R = "rainbridge_"
DARK = dict(sun=0, cast=0)
WALL = 2.95


def build(S):
    floors(S)
    stalls(S)
    bales(S)
    hall(S)
    umbrellas(S)
    bench(S)
    hatch(S)
    barge(S)


def floors(S):
    """The street of stalls, 9 high, and its two slopes up to the hall, 11 high."""
    for n, (x0, x1) in enumerate(((24.0, 33.0), (65.0, 82.0))):
        with S.part(f"street {n}, floor", floor=1, sun=0) as p:
            p.rng = random.Random(40 + n)
            planks(p, x0, x1, 9.0, -1.3, 3.0, .5, .8)
            lip(p, x0, x1, 9.0, -1.3)
            face(p, [(x0, -1.28, 8.492), (x1, -1.28, 8.492), (x1, 3.0, 8.492), (x0, 3.0, 8.492)], V + "under_c", DOWN)       # from the boat and from the gallery one sees it from below
            for i in range(1, round((x1 - x0) / .8)):
                x = x0 + .8 * i
                face(p, [(x - .03, -1.28, 8.486), (x + .03, -1.28, 8.486), (x + .03, 3.0, 8.486), (x - .03, 3.0, 8.486)], V + "under_a", DOWN)
    for n, (x0, z0, x1, z1) in enumerate(((33.0, 9.0, 41.0, 11.0), (57.0, 11.0, 65.0, 9.0))):
        with S.part(f"street, slope {n}", floor=1, sun=0) as p:
            r = random.Random(44 + n)
            k = 11
            at = lambda x: z0 + (z1 - z0) * (x - x0) / (x1 - x0)
            face(p, [(x0, -1.3, z0 - .5), (x1, -1.3, z1 - .5), (x1, -1.3, z1), (x0, -1.3, z0)], V + "front")
            patch(p, [(x0, z0 - .07), (x1, z1 - .07), (x1, z1), (x0, z0)], -1.3, V + "front_hl", .01)
            face(p, [(x0, -1.3, z0 - .02), (x1, -1.3, z1 - .02), (x1, 3, z1 - .02), (x0, 3, z0 - .02)], V + "crack", UP)
            for i in range(k):
                a, b = x0 + (x1 - x0) * i / k + .02, x0 + (x1 - x0) * (i + 1) / k - .02
                face(p, [(a, -1.3, at(a)), (b, -1.3, at(b)), (b, 3, at(b)), (a, 3, at(a))], V + r.choice(("plank_a", "plank_b", "plank_c")), UP)
            face(p, [(x0, -1.3, z0 - .5), (x1, -1.3, z1 - .5), (x1, 3, z1 - .5), (x0, 3, z0 - .5)], V + "under_c", DOWN)
def floor_at(x):
    """How high the street is there."""
    return 9 + 2 * max(0.0, min(1.0, (x - 33) / 8 if x < 49 else (65 - x) / 8))


def rect(x0, x1, z0, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


# ================================================================== the shut stalls
WORN = dict(tea=(V + "mk_3_l", V + "mk_4", V + "mk_2_l"), paper=(V + "mk_2_l", V + "mk_4", V + "mk_1"), pots=(V + "mk_7_l", V + "mk_4", V + "mk_2_l"), fans=(V + "mk_1_l", V + "mk_4", V + "mk_2_l"),
            keys=(V + "mk_gold", V + "mk_4", V + "mk_2_l"), lamps=(V + "mk_1_l", V + "mk_4", V + "mk_2"), cloth=(V + "mk_cloth_l", V + "mk_4", V + "mk_2"))      # what is left of the paint on the boards


def stalls(S):
    for k, (kind, a, b) in enumerate(STALLS):
        z, y = min(floor_at(a), floor_at(b)), WALL
        with S.part(f"stall {kind}", **DARK) as p:
            p.rng = random.Random(50 + k)
            boards(p, a, b, z, 13.45, y, K.DARK_BOARDS, .78, much=.15)
            for x in (a, b):
                beam(p, x - .16, x + .16, y - .42, y, z, 13.5, BEAM_B, much=.4, skip="kbt")
            beam(p, a, b, y - .30, y, z + 2.72 if kind not in ("cloth", "pots") else 12.15, z + 2.98 if kind not in ("cloth", "pots") else 12.4, BEAM, much=.4, skip="k")
            n = 7
            for i in range(1, n):                                          # the lattice over the door
                x = a + (b - a) * i / n
                p.box(x - .035, x + .035, y - .10, y - .04, z + 2.98 if kind not in ("cloth", "pots") else 12.4, 13.45, BEAM_D, skip="kbt")
            globals()["shut_" + kind](p, a + .16, b - .16, z, y)
        x, hang = (a + b) / 2, 12.55 if kind not in ("cloth", "pots") else 12.85
        with S.part(f"stall {kind}, its board", swing=(13.9, .018, 5 + .7 * k, 1.3 * k), clean=1, **DARK) as p:
            w, h = board(p, kind, x, 1.9, hang, 1.0, dict(zip("abc", WORN[kind])), V + "board_d", BEAM)
            for u in (x - w * .7, x + w * .7):
                p.box(u - .022, u + .022, 1.94, 1.98, hang + h, 13.9, V + "rope", skip="kbt")
    with S.part("street, rail over the river", **DARK) as p:               # the open places between them
        p.rng = random.Random(51)
        beam(p, 18, 37, 2.4, 2.9, 13.45, 13.9, BEAM_D, much=.3); beam(p, 61, 82, 2.4, 2.9, 13.45, 13.9, BEAM_D, much=.3)
    with S.part("street, rails", clean=1, **DARK) as p:
        p.rng = random.Random(52)
        for a, b in ((27.96, 30.74), (64.56, 65.74), (69.16, 70.54), (73.96, 74.54), (77.96, 82)):
            K.rail(p, a, b, 2.7, 9.0, 1.1, .36)
    for i, (x, z, h) in enumerate(((29.35, 13.3, 1.15), (65.15, 13.3, .95), (69.85, 13.3, 1.1), (78.9, 13.5, .9))):
        lantern(S, f"street, lantern {i}", x, 1.6, z, h)
    with S.part("moonlight in the street", sun=0, cast=0, line=0, floor=1) as p:      # through the open places it falls on the planks
        for a, b in ((28.1, 30.5), (69.2, 70.5), (78.4, 81.6)):
            k = (a - 49) * .035
            face(p, [(a, 2.9, 9.012), (b, 2.9, 9.012), (b + k, -1.28, 9.012), (a + k, -1.28, 9.012)], V + "moonfloor", UP)


def shutter(p, a, b, z0, z1, y, mat=V + "board_a", lines=5):
    """A shutter of boards that lie one over the other."""
    patch(p, rect(a, b, z0, z1), y, V + "board_dark", .02)
    for i in range(lines):
        u, v = z0 + (z1 - z0) * i / lines, z0 + (z1 - z0) * (i + 1) / lines
        patch(p, rect(a + .03, b - .03, u + .02, v - .02), y, mat if (i * 7 + int(a * 10)) % 3 else V + "board_b", .032)
        patch(p, rect(a + .03, b - .03, v - .055, v - .02), y, V + "board_hl", .038)


def ledge(p, a, b, z, y, out=.55):
    """The counter: a thick board on two struts, pale along its edge."""
    beam(p, a, b, y - out, y, z - .16, z, BEAM, much=.5, skip="k")
    for x in (a + .2, b - .2):
        timber(p, (x, y - .04, z - .75), (x, y - out + .12, z - .16), .12, BEAM_D, hl=False, much=.2)


def shut_tea(p, a, b, z, y):
    """Tea: a wall of small drawers, each with a ring, and three caddies on the counter."""
    c = a + 2.0
    patch(p, rect(a, c, z + .95, z + 2.66), y, V + "mk_10_d", .02)
    for i in range(5):
        for j in range(4):
            u, v = a + .07 + .385 * i, z + 1.0 + .41 * j
            patch(p, rect(u, u + .34, v, v + .36), y, V + ("mk_10", "mk_10", "mk_10_l")[(i * 3 + j * 5) % 7 % 3], .035)
            patch(p, ring(u + .17, v + .16, .045, n=7), y, V + "mk_hole", .042)
    shutter(p, c + .10, b, z + .95, z + 2.66, y)
    ledge(p, a, b, z + .92, y)
    for x, h, m in ((a + .32, .50, "mk_3"), (a + .78, .40, "mk_1"), (b - .5, .56, "mk_3")):
        p.lathe(x, y - .30, [(.19, z + .92), (.20, z + .92 + h * .8), (.11, z + .92 + h * .86), (.11, z + .92 + h)], V + m, 10)
    for x, q in ((b - .46, .42), (b - 1.10, .34)):                         # two sacks before it, tied at the neck
        patch(p, [(x - q, z + .02), (x + q, z + .02), (x + q * .92, z + .46), (x + q * .30, z + .74), (x + q * .42, z + .92), (x - q * .42, z + .92), (x - q * .30, z + .74), (x - q * .92, z + .46)], y - .62, V + "mk_2_d", 0)
        patch(p, [(x - q * .9, z + .05), (x - q * .45, z + .04), (x - q * .2, z + .70), (x - q * .85, z + .44)], y - .62, V + "mk_10_d", .008)


def shut_paper(p, a, b, z, y):
    """Paper: two sliding doors of lattice and paper, torn in three places, and long rolls in a tub."""
    for k in range(2):
        u, v = a + .02 + k * 1.28, a + 1.30 + k * 1.28
        patch(p, rect(u, v, z + .1, z + 2.66), y, BEAM_D, .02 + .03 * k)
        patch(p, rect(u + .08, v - .08, z + .62, z + 2.58), y, V + ("blind_b", "paper_b")[0], .026 + .03 * k)
        patch(p, rect(u + .08, v - .08, z + .18, z + .54), y, V + "board_b", .026 + .03 * k)
        for q in (((.20, 1.55), (.62, 1.48), (.74, 1.86), (.44, 2.0), (.22, 1.84)),) if k else (((.50, .74), (.96, .70), (1.0, 1.06), (.70, 1.18)), ((.16, 2.2), (.44, 2.16), (.40, 2.44), (.18, 2.46))):
            patch(p, [(u + c, z + d) for c, d in q], y, V + "mk_hole", .032 + .03 * k)
        for i in range(1, 4):
            x = u + .08 + (v - u - .16) * i / 4
            patch(p, rect(x - .022, x + .022, z + .62, z + 2.58), y, BEAM_D, .038 + .03 * k)
        for i in range(1, 6):
            h = z + .62 + 1.96 * i / 6
            patch(p, rect(u + .08, v - .08, h - .022, h + .022), y, BEAM_D, .040 + .03 * k)
    x = b - .40
    p.lathe(x, y - .45, [(.30, z), (.36, z + .62)], V + "mk_10", 12)
    for o, h, t in ((-.18, 1.9, -.10), (.0, 2.25, .02), (.17, 1.75, .12), (.06, 1.55, .05)):
        p.cyl((x + o, y - .42, z + .5), (x + o + t, y - .36, z + h), .085, V + "mk_2_d", 8, cap=V + "mk_hole")


def shut_keys(p, a, b, z, y):
    """Keys: a door of iron bands with a padlock as large as a head, and a rail of keys over it."""
    shutter(p, a, b, z + .1, z + 2.2, y, V + "board_c", 4)
    for h in (.42, 1.72):
        beam(p, a, b, y - .12, y, z + h, z + h + .16, V + "iron", hl=False, much=0, skip="k")
        for i in range(7):
            x = a + .2 + (b - a - .4) * i / 6
            patch(p, ring(x, z + h + .08, .04, n=6), y - .12, V + "mk_steel", .006)
    m = (a + b) / 2
    K.band(p, [(m + .20 * math.cos(t * math.pi / 8), z + 1.24 + .26 * math.sin(t * math.pi / 8)) for t in range(9)], [.09] * 9, y - .20, V + "mk_steel")
    p.box(m - .34, m + .34, y - .32, y - .14, z + .74, z + 1.26, V + "iron", skip="k")
    patch(p, rect(m - .30, m + .30, z + 1.16, z + 1.22), y - .32, V + "mk_steel", .008)
    patch(p, ring(m, z + 1.03, .07, n=8) , y - .32, V + "mk_hole", .008); patch(p, [(m - .03, z + 1.0), (m + .03, z + 1.0), (m + .055, z + .84), (m - .055, z + .84)], y - .32, V + "mk_hole", .009)
    beam(p, a + .1, b - .1, y - .16, y - .04, z + 2.60, z + 2.70, BEAM, much=.2, skip="k")
    for i in range(8):
        x, s = a + .30 + (b - a - .6) * i / 7, (.52, .40, .60, .46)[i % 4]
        if i != 5:                                                         # one hook is empty
            lay(p, "keys", x, y - .14, z + 2.62 - s * .5, s, dict(a=V + ("mk_gold", "mk_steel", "iron")[i % 3], b=V + "mk_4", c=V + "mk_2"))


def shut_cloth(p, a, b, z, y):
    """Cloth: three long strips still hang over the pole, faded, and bolts lie on the shelf under them."""
    z = floor_at(b) - .1
    beam(p, a, b, y - .5, y - .38, 12.06, 12.17, V + "bamboo", hl=False, much=0, skip="k")
    for i, (m, n, h, w) in enumerate((("cloth", "cloth_sh", 1.72, .78), ("bale", "bale_hl", 1.40, .66), ("cloth", "cloth_sh", 1.55, .80))):
        u = a + .10 + .92 * i
        t = 12.16 - h
        patch(p, [(u, t + .05), (u + w * .33, t - .02), (u + w * .66, t + .05), (u + w, t), (u + w, 12.17), (u, 12.17)], y - .5, R + m, .01 + .002 * i)
        if i == 1:
            for j in range(4):
                patch(p, rect(u + .04, u + w - .04, t + .22 + .30 * j, t + .28 + .30 * j), y - .5, V + "mk_1", .02)
        else:                                                              # a pattern of waves
            for j in range(4):
                for q in range(2):
                    c, d = u + w * (.28 + .46 * q), t + .26 + .36 * j
                    patch(p, [(c - .13, d), (c, d + .09), (c + .13, d), (c, d - .035)], y - .5, V + "mk_mark", .02)
        patch(p, [(u + w * .46, t + .02), (u + w * .60, t + .05), (u + w * .56, 12.15), (u + w * .48, 12.15)], y - .5, R + n, .016)
    for i, (m, l) in enumerate((("mk_cloth", 0), ("mk_1", .16), ("mk_3", .05))):
        h = z + .18 + .29 * (i // 2)
        x = a + .10 + 1.34 * (i % 2) + l * .5
        p.cyl((x, y - .34, h), (x + 1.24, y - .34, h), .15, V + m, 9, cap=V + "mk_2_d")


def jar(p, x, y, z, s, m):
    p.lathe(x, y, [(.24 * s, z), (.40 * s, z + .34 * s), (.43 * s, z + .62 * s), (.30 * s, z + .86 * s), (.20 * s, z + .93 * s), (.25 * s, z + 1.05 * s)], V + m, 12)
    p.lathe(x, y, [(.435 * s, z + .56 * s), (.435 * s, z + .66 * s)], V + "mk_dark", 12, caps=False)


def shut_pots(p, a, b, z, y):
    """Pots: jars as high as a child before the shutters, smaller ones on a shelf, one lies on its side."""
    shutter(p, a, b, floor_at(a) - .7, 12.1, y, V + "board_c", 4)
    for i, (x, s, m) in enumerate(((a + .55, 1.55, "mk_7"), (a + 1.52, 1.20, "mk_jar_b"), (b - .55, 1.72, "mk_7"))):
        jar(p, x, y - .55, floor_at(x) - .02, s, m)
    x = b - 1.52
    h = floor_at(x) + .26
    p.cyl((x - .34, y - .6, h), (x + .18, y - .55, h + .02), .20, V + "mk_jar", 10, r2=.30); p.cyl((x + .18, y - .55, h + .02), (x + .36, y - .55, h + .02), .20, V + "mk_jar", 10, r2=.23, cap=V + "mk_hole")
    beam(p, a + .1, a + 2.4, y - .42, y, 11.52, 11.62, BEAM, much=.3, skip="k")
    for i, (o, s, m) in enumerate(((.35, .46, "mk_jar_b"), (.86, .36, "mk_7"), (1.30, .50, "mk_jar"), (1.86, .40, "mk_7"))):
        jar(p, a + .1 + o, y - .22, 11.62, s, m)


def shut_fans(p, a, b, z, y):
    """Fans: over the whole shutter a fan is painted, half washed off; shut fans stick in a rack beside it."""
    shutter(p, a, b, z + .1, z + 2.66, y, V + "board_a", 6)
    m, f = (a + b) / 2 - .10, z + .55
    at = lambda t, q: (m + q * math.sin(t), f + q * math.cos(t))
    n, w = 10, 1.12
    for i in range(n):
        t, u = -w + 2 * w * i / n, -w + 2 * w * (i + 1) / n
        gone = i in (3, 8)                                                 # the rain has taken these
        patch(p, [at(t + .012, .72), at(u - .012, .72), at(u - .012, 1.62 - .22 * gone), at(t + .012, 1.62 - .05 * gone)], y, V + (("mk_1", "mk_2_d") if not gone else ("mk_1_d", "mk_10_d"))[i % 2], .05)
        patch(p, [at((t + u) / 2 - .05, .06), at((t + u) / 2 + .05, .06), at((t + u) / 2 + .025, .70), at((t + u) / 2 - .025, .70)], y, V + "mk_10", .052)
    patch(p, ring(*at(0, 0), .09, n=8), y, V + "mk_gold", .06)
    ledge(p, a, b, z + .30, y, .42)


def shut_lamps(p, a, b, z, y):
    """Lamps: their frames hang there without paper, and one sees through them."""
    shutter(p, a, b, z + .1, z + 2.66, y, V + "board_c", 4)
    ledge(p, a, b, z + .86, y, .5)
    for i, (o, top, q, h) in enumerate(((.42, 2.55, .30, .84), (1.36, 2.40, .25, .66), (2.26, 2.55, .33, .92))):
        x, c = a + o, y - .36
        face(p, [(x - .012, c, z + top), (x + .012, c, z + top), (x + .012, c, z + 2.72), (x - .012, c, z + 2.72)], V + "rope")
        for t in (0, 1):
            patch(p, rect(x - q * .55, x + q * .55, z + top - h * t - .05, z + top - h * t + .03), c, V + "mk_10_l", .006)
        for u in (-1, -.5, 0, .5, 1):                                      # ribs
            L = [(x + u * q * k, z + top - h * t) for k, t in ((.55, 0), (.93, .2), (1, .5), (.93, .8), (.55, 1))]
            K.band(p, L, [.03] * 5, c - .01, V + "mk_10_l")
        for t in (.25, .5, .75):
            patch(p, rect(x - q * (.96 if t != .5 else 1), x + q * (.96 if t != .5 else 1), z + top - h * t - .014, z + top - h * t + .014), c, V + "mk_10", .016)
    for i in range(3):                                                     # some lie folded flat on the counter
        patch(p, rect(b - .95 + .05 * i, b - .25 - .04 * i, z + .87 + .11 * i, z + .96 + .11 * i), y - .5, V + ("mk_1", "mk_1_d", "mk_2_d")[i], 0)


def bales(S):
    """Under the hole in the tower's floor: she lands on them, and turned round they are the way up. A hook hangs down through the hole."""
    with S.part("tea bales", floor=1, sun=0) as p:
        p.rng = random.Random(55)
        for k, (a, b, c, d) in enumerate(((78.0, 80.0, 9.0, 11.0), (80.0, 82.0, 9.0, 11.0), (80.0, 82.0, 11.0, 13.0))):
            p.box(a + .03, b - .03, -1.1, 1.0, c, d, R + "bale", skip="kb")
            for u in (.24, .76):
                q = a + (b - a) * u
                patch(p, rect(q - .055, q + .055, c, d), -1.1, V + "rope", .01)
                face(p, [(q - .055, -1.1, d + .006), (q + .055, -1.1, d + .006), (q + .055, 1.0, d + .006), (q - .055, 1.0, d + .006)], V + "rope", UP)
            patch(p, rect(a + .03, b - .03, (c + d) / 2 - .05, (c + d) / 2 + .05), -1.1, V + "rope", .014)
            patch(p, rect(a + .03, b - .03, d - .09, d), -1.1, R + "bale_hl", .02)
            for _ in range(7):                                             # creases of the sacking
                x, z = p.rng.uniform(a + .2, b - .5), p.rng.uniform(c + .15, d - .3)
                patch(p, [(x, z), (x + .28, z + .03), (x + .02, z + .045)], -1.1, V + "mk_10", .012)
            if k != 1:
                lay(p, "tea", (a + b) / 2, -1.1, (c + d) / 2, .78, dict(a=V + "mk_1", b=V + "mk_1_d", c=V + "mk_1"), .03)
    with S.part("hoist over the bales", turn=None, swing=(19.9, .008, 7.0, .5), sun=0, cast=0, line=.7) as p:
        z = 18.35                                                          # drawn up, well over her head: nothing hangs in the opening
        p.box(78.98, 79.06, 1.45, 1.50, z, 19.9, V + "rope", skip="kbt")
        K.band(p, [(79.02, z + .1), (79.02, z - .2), (79.20, z - .36), (79.34, z - .22), (79.30, z - .08)], [.09, .11, .11, .08, .03], 1.44, V + "mk_steel")


# ================================================================== the hall of umbrellas
def hall(S):
    """The middle of the street, 11 high, open up to the roof, and quite still. An arched beam at its back frames the moon."""
    with S.part("hall, floor", floor=1, sun=0) as p:
        p.rng = random.Random(60)
        planks(p, 41, 57, 11.0, -1.3, 3.8, .5, .8)
        lip(p, 41, 57, 11.0, -1.3)
        p.box(41, 57, -.9, 3.8, 9.0, 10.5, BEAM_D, skip="kt", bottom=V + "under_a")
    with S.part("hall, front of the floor", sun=0) as p:                   # the posts that lift the hall two steps above the street, boards between them
        p.rng = random.Random(62)
        n = 8
        for i in range(n):
            a, b = 41 + 16 * i / n, 41 + 16 * (i + 1) / n
            boards(p, a + .12, b - .12, 9.2, 10.4, -.94, step=.47, much=.15)
        for i in range(n + 1):
            x = 41 + 16 * i / n
            beam(p, x - .13, x + .13, -1.2, -.95, 9.0, 10.5, BEAM_B, much=.4, skip="kbt")
        beam(p, 41, 57, -1.24, -1.0, 9.0, 9.24, BEAM, much=.4)
    with S.part("hall, back", **DARK) as p:
        p.rng = random.Random(61)
        y = 3.4
        for x in (41.2, 45.2, 52.8, 56.8):
            beam(p, x - .24, x + .24, y, y + .4, 9.5, 16.4 + min(4, (x - 37) / 2 if x < 49 else (61 - x) / 2) - 1.5, BEAM_B, much=.4, skip="kbt")
        arc = lambda o: [(49 + 3.62 * math.cos(t * math.pi / 12), 14.55 + o + 2.15 * math.sin(t * math.pi / 12)) for t in range(13)]
        for (a, b), (c, d) in zip(zip(arc(0), arc(0)[1:]), zip(arc(.46), arc(.46)[1:])):      # bent like the bridge itself
            face(p, [(a[0], y, a[1]), (b[0], y, b[1]), (d[0], y, d[1]), (c[0], y, c[1])], BEAM)
            face(p, [(a[0], y, a[1]), (b[0], y, b[1]), (b[0], y + .3, b[1]), (a[0], y + .3, a[1])], V + "under_a", DOWN)
            face(p, [(c[0], y - .006, c[1] - .09), (d[0], y - .006, d[1] - .09), (d[0], y - .006, d[1] - .01), (c[0], y - .006, c[1] - .01)], K.HL)
        for a, b in ((41.44, 44.96), (53.04, 56.56)):
            boards(p, a, b, 11, 14.9, y + .35, step=.88, much=.2)
            beam(p, a, b, y, y + .3, 14.9, 15.2, BEAM, much=.4)
            for i in range(1, 8):                                          # a lattice over it, the night behind
                x = a + (b - a) * i / 8
                p.box(x - .04, x + .04, y + .1, y + .18, 15.2, 16.5, BEAM_D, skip="kbt")
            p.box(a, b, y + .06, y + .16, 15.80, 15.88, BEAM_D, skip="klr"); beam(p, a, b, y, y + .3, 16.5, 16.74, BEAM, much=.4)
    with S.part("hall, rail", clean=1, **DARK) as p:
        p.rng = random.Random(63)
        K.rail(p, 45.44, 52.56, 3.4, 11.0, 1.1, .36)
    with S.part("hall, moonlight on the floor", sun=0, cast=0, line=0, floor=1) as p:
        for a, b, m in ((45.6, 52.4, V + "moonlight"),):
            face(p, [(a, 3.5, 11.012), (b, 3.5, 11.012), (b - .25, -1.28, 11.012), (a + .25, -1.28, 11.012)], m, UP)


def umbrella(p, x, y, z, q, m, band=True, n=14, stick=.62):
    """An open umbrella of oiled paper that hangs there: z is its edge, q half as wide as it is. Its ribs show through; a pale ring runs round it. stick: how far its handle reaches down."""
    at = lambda i, k, o=0.0: (x + q * k * math.cos(math.tau * (i + .5) / n), y + q * k * math.sin(math.tau * (i + .5) / n) * .9 - o, z + q * .50 * (1 - k ** 1.25))
    for i in range(n):
        front = math.sin(math.tau * (i + 1) / n) < 0
        if front:                                                          # its outside, one half in the moon
            lit = math.cos(math.tau * (i + 1) / n) * (1 if x < 49 else -1) > -.15
            for a, b, r in ((1.0, .70, m), (.70, .46, R + "oil_band" if band else m), (.46, .04, m)):
                face(p, [at(i, a), at(i + 1, a), at(i + 1, b), at(i, b)], r if lit else r + "_d", FRONT)
        else:
            face(p, [at(i, 1), at(i + 1, 1), at(i + 1, .04), at(i, .04)], R + "oil_in", (0, -1, -1))
    for i in range(n):
        if math.sin(math.tau * (i + .5) / n) < .05:
            p.wire([at(i, 1.0, .004), at(i, .5, .004), at(i, .04, .004)], .5)
    K._bar(p, (x, y, z - q * stick), (x, y, z + q * .45), .05, V + "bamboo")
    K._bar(p, (x, y - .01, z - q * stick), (x, y - .01, z - q * (stick - .22 if stick < .5 else .30)), .075, V + "mk_dark")
    p.box(x - .04, x + .04, y - .04, y + .04, z + q * .48, z + q * .66, V + "mk_dark", skip="kb")


def umbrellas(S):
    """Umbrellas of oiled paper hang in the roof, all of them open, as they do in the water before the moon."""
    L = ((42.3, 16.4, 1.7, .95, "b"), (44.3, 17.5, 2.3, 1.15, "a"), (46.1, 19.24, 2.6, 1.0, "c"), (47.4, 17.7, 1.5, 1.25, "b"), (49.5, 19.37, 2.2, 1.35, "a"), (51.3, 17.9, 1.8, 1.1, "c"), (52.9, 19.2, 2.7, .95, "b"), (53.9, 17.0, 1.5, 1.3, "a"), (55.9, 16.5, 2.2, .9, "b"), (40.5, 15.6, 2.5, .8, "a"), (57.6, 15.5, 2.4, .8, "c"))
    for i, (x, z, y, q, m) in enumerate(L):
        top = 20.5 - max(0, 45 - x, x - 53) * .5
        with S.part(f"umbrella {i}", swing=(top, .012, 7 + (i * 37 % 10) * .3, i * .9), line=.8, clean=1, **DARK) as p:
            umbrella(p, x, y, z, q, R + "oil_" + m, band=i % 3 != 2, n=14 if q > 1 else 12, stick=.36 if z > 19 else .62)      # the three highest have short handles: seen from the ridge they would hang out below the eaves without an umbrella
            p.wire([(x, y - .02, z + q * .60), (x, y - .02, top)], .6)


def bench(S):
    """Who made them has left everything as it was: a skeleton without paper on its stand, shut umbrellas in a tub, pots of paint."""
    y = 2.75
    with S.part("umbrella maker's bench", **DARK) as p:
        p.rng = random.Random(66)
        beam(p, 53.3, 56.3, y - .45, y + .45, 11.72, 11.86, BEAM, much=.6, skip="k")
        for x in (53.5, 56.1):
            beam(p, x - .09, x + .09, y - .36, y - .2, 11, 11.72, BEAM_D, much=.2, skip="kbt")
        x, z, q = 54.7, 12.75, .95                                         # the skeleton: ribs and nothing else
        K._bar(p, (x, y, 11.86), (x, y, z + .62), .06, V + "bamboo_l")
        for i in range(9):
            a = -1 + 2 * i / 8
            K._bar(p, (x, y - .01 - .004 * i, z + .56), (x + q * a, y - .01 - .004 * i, z + .10 * (1 - a * a) - .02), .035, V + "bamboo_l")
            K._bar(p, (x, y - .05 - .002 * i, z + .02), (x + q * a * .55, y - .05 - .002 * i, z + .33 - .06 * a * a), .025, V + "bamboo")
        for o, h, m in ((-1.15, .22, "mk_1"), (-.88, .17, "mk_cloth"), (1.15, .24, "mk_2_d")):
            p.lathe(54.8 + o, y - .15, [(.10, 11.86), (.13, 11.86 + h)], V + m, 8)
    with S.part("shut umbrellas", **DARK) as p:
        p.rng = random.Random(67)
        x = 41.95
        p.lathe(x, y + .1, [(.26, 11.0), (.33, 11.62)], V + "mk_10", 12)
        for i, (o, t, h, m) in enumerate(((-.16, -.16, 2.0, "oil_a"), (.16, .20, 1.9, "oil_c"), (.0, .02, 2.2, "oil_b"), (.09, -.04, 1.75, "oil_a"))):      # thin below, thick in the middle, a short stick on top
            X = lambda u: (x + o + t * u, 11.5 + (h - .5) * u)
            (a, c), (b, d) = X(0), X(1)
            L = [(a - .045, c), (a + .045, c), (X(.72)[0] + .13, X(.72)[1]), (X(.9)[0] + .05, X(.9)[1]), (X(.9)[0] - .05, X(.9)[1]), (X(.72)[0] - .13, X(.72)[1])]
            patch(p, L, y - .1 - .05 * i, R + m + ("" if i % 2 else "_d"), 0)
            K._bar(p, (*X(.9)[:1], y - .11 - .05 * i, X(.9)[1]), (b, y - .11 - .05 * i, d), .04, V + "mk_dark")


# ================================================================== the hatch
def hatch(S):
    """The street ends before the shut gate of the town: its floor is open there. A hoist hangs over the opening, its rope runs down to the barge: that is the way on."""
    with S.part("shut gate", **DARK) as p:                                 # in the side of the town wall, seen from its end
        p.rng = random.Random(70)
        side_boards(p, 18.02, -.9, 2.7, 9.0, 12.9, RIGHT, (V + "board_b", V + "board_a"), .6)
        for z in (9.5, 10.9, 12.3):
            p.box(18.03, 18.12, -.95, 2.75, z, z + .18, V + "iron", skip="l")
        p.box(18.0, 18.26, -1.2, 3.0, 8.7, 9.0, BEAM, skip="l"); p.box(18.0, 18.30, -1.2, 3.0, 12.9, 13.3, BEAM, skip="l")
        for y in (-1.15, 2.72):
            p.box(18.0, 18.24, y, y + .26, 9.0, 12.9, BEAM_B, skip="ltb")
        beam(p, 18.0, 24.4, 1.45, 1.75, 13.42, 13.78, BEAM, much=.4, skip="k")     # what the hoist hangs from
        timber(p, (18.1, 1.6, 12.2), (19.5, 1.6, 13.45), .2, BEAM_D, hl=False, much=.3)
    with S.part("hoist over the hatch, wheel", **DARK) as p:
        p.cyl((21.9, 1.5, 12.98), (21.9, 1.7, 12.98), .34, V + "wheel", 14); p.cyl((21.9, 1.48, 12.98), (21.9, 1.5, 12.98), .10, V + "iron", 8)
        for u in (21.52, 22.28):
            p.box(u - .03, u + .03, 1.5, 1.7, 12.9, 13.45, V + "iron", skip="kb")
    with S.part("hoist over the hatch", swing=(12.9, .010, 6.5, 0), sun=0, cast=0, line=.8) as p:      # a net with two sacks
        p.box(22.22, 22.27, 1.57, 1.61, 5.1, 12.98, V + "rope", skip="kbt")
        x, z = 22.245, 3.55
        for c in (-.60, -.2, .2, .60):
            K._bar(p, (x + c, 1.52, z + .55), (x, 1.52, z + 1.60), .05, V + "rope")
        for c, q, m, dark, o in ((.30, .42, "mk_10", "mk_10_d", 0), (-.26, .46, "mk_10_l", "mk_10", .05)):      # sacks: narrow at the neck, heavy below, one before the other
            L = [(x + c + q * a, z + b) for a, b in ((-.30, .84), (-.16, .76), (.16, .76), (.30, .84), (.34, .72), (.62, .62), (.92, .36), (1.0, .10), (.90, -.10), (.55, -.20), (0, -.23), (-.55, -.20), (-.90, -.10), (-1.0, .10), (-.92, .36), (-.62, .62), (-.34, .72))]
            m0, n0 = x + c, z + .30
            patch(p, [(m0 + (u - m0) * 1.07, n0 + (v - n0) * 1.055) for u, v in L], 1.5 - o, V + "line", 0); patch(p, L, 1.5 - o, V + m, .01)
            patch(p, [(x + c + q * a, z + b) for a, b in ((.16, .76), (.30, .84), (.34, .72), (.62, .62), (.92, .36), (1.0, .10), (.90, -.10), (.55, -.20), (.10, -.225), (.46, .02), (.50, .34), (.24, .62))], 1.5 - o, V + dark, .016)
            patch(p, [(x + c - q * .36, z + .68), (x + c + q * .36, z + .68), (x + c + q * .34, z + .76), (x + c - q * .34, z + .76)], 1.5 - o, V + "mk_dark", .022)
        for L in ([(-.36, .72), (-.50, .40), (-.50, .05), (-.36, -.20)], [(-.18, .72), (-.07, .40), (-.05, .05), (-.14, -.21)], [(.37, .72), (.49, .40), (.50, .05), (.40, -.20)]):       # the net
            K.band(p, [(x + a, z + b) for a, b in L], [.035] * 4, 1.42, V + "rope")
    lantern(S, "hatch, lantern over it", 20.4, 1.2, 13.35, 1.2)            # it says from above: here down, and the one below: here up
    lantern(S, "hatch, lantern under the street", 25.55, .1, 7.75, .95)
    with S.part("gallery of the loaders", floor=2, sun=0) as p:
        p.rng = random.Random(71)
        planks(p, 23.0, 28.0, 6.0, -1.0, 1.1, .2, .7)
    with S.part("gallery of the loaders, struts", **DARK) as p:
        p.rng = random.Random(72)
        face(p, [(23.05, -.95, 5.79), (27.95, -.95, 5.79), (27.95, 1.1, 5.79), (23.05, 1.1, 5.79)], V + "under_c", DOWN)
        for i in range(5):
            x = 23.45 + 1.02 * i
            p.box(x - .07, x + .07, -.85, 1.1, 5.62, 5.79, BEAM_D, skip="kt")
        for x in (23.4, 27.6):
            beam(p, x - .1, x + .1, .9, 1.1, 5.8, 8.2, BEAM_B, much=.4, skip="k")
            timber(p, (x, 1.05, 4.5), (x, -.75, 5.62), .18, BEAM_D, .16, see=(0, -1, -.5), hl=False)
        beam(p, 23.2, 27.8, .86, .98, 7.0, 7.14, BEAM, much=.4, skip="k")
        for x, h in ((24.2, .50), (26.9, .38)):                            # two buckets on hooks
            p.lathe(x, .6, [(.17, 4.95 - h), (.24, 4.95)], V + "mk_10", 9); K._bar(p, (x - .22, .5, 4.95), (x, .5, 5.62), .025, V + "rope"); K._bar(p, (x + .22, .5, 4.95), (x, .5, 5.62), .025, V + "rope")
        hank(p, 26.85, 7.07, .86, .86)


def chest(p, a, b, c, d, kind, mat, r):
    """A box of trade: boards between corner posts, iron at its corners, the sign of a trade burnt into it."""
    y = -.95
    p.box(a + .03, b - .03, y, .95, c, d, V + "board_dark", skip="kbt")
    face(p, [(a + .03, y, d), (b - .03, y, d), (b - .03, .95, d), (a + .03, .95, d)], V + "plank_b", UP)
    n = max(2, round((d - c) / .5))
    for i in range(n):
        u, v = c + .05 + (d - c - .1) * i / n, c + .05 + (d - c - .1) * (i + 1) / n
        patch(p, rect(a + .07, b - .07, u + .012, v - .012), y, V + mat + ("", "_d", "")[(i + r) % 3], .012)
    for u in (a + .03, b - .25):
        patch(p, rect(u, u + .22, c, d), y, V + "mk_10", .03); patch(p, rect(u, u + .05, c, d), y, V + "mk_10_l", .036)
    for u, s in ((a + .03, 1), (b - .03, -1)):
        for w, t in ((c, 1), (d, -1)):
            patch(p, [(u, w), (u + s * .42, w), (u + s * .36, w + t * .12), (u + s * .12, w + t * .12), (u + s * .12, w + t * .34), (u, w + t * .40)], y, V + "iron", .045)
    patch(p, rect(a + .03, b - .03, d - .075, d), y, V + "front_hl", .05)
    lay(p, kind, (a + b) / 2, y, (c + d) / 2, min(.95, (d - c) * .58), dict(a=V + "mk_4", b=V + "mk_dark", c=V + "mk_4"), .03)


def fender(p, x, z, y):
    """A bundle of straw on a rope that hangs over the edge of a boat, two cords round it."""
    K._bar(p, (x, y - .03, z + .03), (x, y - .03, z - .14), .05, V + "mk_10_l")
    L = [(x - .09, z - .10), (x + .09, z - .10), (x + .16, z - .20), (x + .17, z - .44), (x + .15, z - .62), (x + .06, z - .68), (x - .06, z - .68), (x - .15, z - .62), (x - .17, z - .44), (x - .16, z - .20)]
    p.extrude(L, "xz", y - .10, y, V + "mk_10", side=V + "mk_10_d", back=False)
    patch(p, [(x + .05, z - .11), (x + .09, z - .10), (x + .16, z - .20), (x + .17, z - .44), (x + .15, z - .62), (x + .06, z - .68), (x + .03, z - .5)], y - .10, V + "mk_10_d", .006)
    for o, a, b in ((-.10, -.20, -.60), (-.03, -.30, -.64), (.10, -.24, -.58)):
        p.wire([(x + o, y - .115, z + a), (x + o * .9, y - .115, z + b)], .5)
    for h in (.26, .52):
        patch(p, rect(x - .172, x + .172, z - h - .03, z - h + .025), y - .10, V + "mk_10_l", .014)


def barge(S):
    """The barge lies under the hatch. Chests stand on it and on the foot of the first pier; turned round they are the way up."""
    with S.part("barge, deck", floor=1, sun=0) as p:
        p.rng = random.Random(73)
        planks(p, 18.02, 27.0, -1.0, -1.2, .95, .18, .7)                    # its bow lies close at the wall of the town
    with S.part("barge, hull", sun=0) as p:
        p.rng, p.see = random.Random(74), FRONT
        a = 18.03
        patch(p, [(a, -1), (a + .10, -1.35), (a + .34, WATER - .1), (27, WATER - .1), (27, -1)], -1.22, V + "boat", 0)
        patch(p, [(a, -1), (a + .08, -1.28), (27, -1.28), (27, -1)], -1.22, V + "boat_b", .02)
        patch(p, [(a, -1.06), (27, -1.06), (27, -1), (a, -1)], -1.22, V + "boat_hl", .03)
        K.grain(p, lambda u, o: (a + .4 + u, -1.26, -1.26 + o), 8.2, .18, 1.2)
        p.wire([(a + .26, -1.24, -1.52), (27, -1.24, -1.52)], .6)
        for x in (18.9, 20.7, 22.5, 24.3, 26.1):
            patch(p, [(x - .08, -1.02), (x + .08, -1.02), (x + .06, WATER - .1), (x - .06, WATER - .1)], -1.22, V + "boat_b", .035)
        face(p, [(a, -1.22, -1), (a, .95, -1), (a + .34, .95, WATER - .1), (a + .34, -1.22, WATER - .1)], V + "boat_b", LEFT)
    with S.part("barge, fenders", **DARK) as p:                            # two bundles of old straw keep her off the stones
        for x in (21.6, 25.2):
            fender(p, x, -1.02, -1.26)
    with S.part("barge, pole with a lamp", **DARK) as p:
        timber(p, (19.45, .8, -1.0), (19.45, .8, 1.95), .13, BEAM, hl=True, much=.3)
        K._bar(p, (19.45, .72, 1.85), (20.05, .72, 1.78), .07, V + "iron")
    lantern(S, "barge, lamp", 20.0, .7, 1.78, .72)
    with S.part("chests", floor=1, sun=0) as p:
        chest(p, 25.0, 27.0, -1.0, 1.0, "pots", "mk_10", 0); chest(p, 27.0, 29.0, 0.0, 1.5, "paper", "mk_0", 1); chest(p, 27.0, 29.0, 1.5, 3.0, "fans", "mk_10", 1)
