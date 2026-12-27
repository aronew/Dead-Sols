"""The river village: D2 the double row of square stones across the river, D3 the second covered boat, the ramp, the red gate tower and the warm lane behind it (x 65.4 to 98.6);
the ten lanterns on a rope of the turned room; and all people who are only in the water. village.py calls build(S).

The gate tower is the end of the place: "own_gate" in the room's file keeps the wall of the city away, and the place is seen as far as x 98.25 (measured on the plane y -1.5).
So a corner of big stones stands there, its front on that plane, and closes the tower for every eye. Between it and the arch she walks past a low side passage.
The people are drawings (art/ink/village_people.py). Her feet, on the grid at -2, show on the front row of stones, whether the camera is sunk or not: it reaches from y -2.9 to -1.3.
"""
import math
import random

import village_kit as K
from village_kit import BEAM, BEAM_D, DOWN, FRONT, LEFT, RIGHT, UP, V, WATER, beam, boards, face, lantern, mossy, patch, smooth, timber

BUILT = [(67, 102, -30, 1), (90, 102, 1, 40)]                              # boxes that need no bare ground any more: (x from, x to, height from, height to), whole cells
TOP = -1.72                                                                # of the stones
FORD = (V + "ford_a", V + "ford_a", V + "ford_b", V + "ford_c")
SAND = (V + "sand_a", V + "sand_a", V + "sand_b", V + "sand_c")
AX, AR, AZ, YF, YB, BACK0 = 93.30, 1.95, 2.45, -1.2, 2.7, .95                          # the arch: its middle, half its width, where it begins to bend; the front of the tower, and its back; BACK0: where its left side is closed again behind her
END = 98.2                                                                 # the corner of the tower, see gate()
SIDE, LOW = (95.95, 97.55), 3.05                                           # the side passage right of the arch: from x to x, and how high it is


# ================================================================== the stones across the river
def stones(S):
    r = random.Random(12)
    rows = []                                                              # for each row its stones: [front left, back left, front right, back right] in x, and the depths there
    for i, (y0, y1, x0, x1) in enumerate(((-2.90, -1.32, 65.35, 87.0), (-1.06, .50, 65.75, 86.7))):
        n, xs = round((x1 - x0) / 1.28), []
        for k in range(n):
            a, b = x0 + (x1 - x0) * k / n, x0 + (x1 - x0) * (k + 1) / n
            g, w = r.uniform(.045, .075), lambda: r.uniform(-.03, .03)
            xs.append((a + g + w(), a + g + w(), b - g + w(), b - g + w(), y0 + r.uniform(-.05, .05), y1 + r.uniform(-.05, .05)))
        rows.append(xs)
    with S.part("stones, joints", floor=1, line=0, sun=0, cast=0) as p:    # dark strips that fill what is open between them, a hair lower
        z = TOP - .02
        for xs in rows:
            for a, b in zip(xs, xs[1:]):
                p.poly([(a[2] - .13, a[4], z), (b[0] + .13, b[4], z), (b[0], b[4] + .13, z), (b[1], b[5] - .12, z), (b[1] + .12, b[5], z), (a[3] - .12, a[5], z), (a[3], a[5] - .12, z), (a[2], a[4] + .13, z)], V + "crack")
        a, b = min(q[5] for q in rows[0]), max(q[4] for q in rows[1])
        p.poly([(65.4, a - .02, z), (86.95, a - .02, z), (86.95, b + .02, z), (65.4, b + .02, z)], V + "crack")
    for i, xs in enumerate(rows):
        with S.part(("stones, front row", "stones, back row")[i], floor=1 + i) as p:      # 2: all of the back row is drawn behind her, its front faces too
            p.rng = random.Random(5 + i)
            for k, (a, a1, b, b1, y0, y1) in enumerate(xs):
                c = [r.uniform(.09, .15) for _ in range(4)]
                L = [(a + c[0], y0), (b - c[1], y0), (b, y0 + c[1]), (b1, y1 - c[2]), (b1 - c[2], y1), (a1 + c[3], y1), (a1, y1 - c[3]), (a, y0 + c[0])]
                face(p, [(x, y, TOP) for x, y in L], FORD[(k * 3 + i + r.randint(0, 1)) % 4], UP)
                for (x, y), (u, v), to in ((L[7], L[0], (-1, -1, 0)), (L[0], L[1], FRONT), (L[1], L[2], (1, -1, 0))):
                    face(p, [(x, y, WATER - .04), (u, v, WATER - .04), (u, v, TOP), (x, y, TOP)], V + "ford_side", to)
                z, u, v = TOP + .006, a + c[0], b - c[1]
                w = .085 if i == 0 else .07
                face(p, [(u - .02, y0 + .012, z), (v + .02, y0 + .012, z), (v - r.uniform(.02, .1), y0 + w, z), ((u + v) / 2 + r.uniform(-.2, .2), y0 + w * r.uniform(.75, 1.2), z), (u + r.uniform(.02, .1), y0 + w, z)], V + ("ford_hl", "ford_hl_b")[i], UP)
                for _ in range(r.randint(1, 3)):                           # worn hollows
                    x, y, q = r.uniform(a + .22, b - .22), r.uniform(y0 + .3, y1 - .25), r.uniform(.05, .13)
                    face(p, [(x + q * 1.3 * math.cos(m) * r.uniform(.7, 1.2), y + q * 1.6 * math.sin(m) * r.uniform(.7, 1.2), z) for m in range(6)], V + "ford_sh", UP)
                if r.random() < .55:                                       # moss creeps in from the back edge or a corner
                    s, e = sorted((r.uniform(a1 + .1, b1 - .1), r.uniform(a1 + .1, b1 - .1)))
                    e = max(e, s + .3) if s + .3 < b1 - .05 else b1 - .05
                    face(p, [(s, y1 - .01, z + .002), (e, y1 - .01, z + .002), (e - .05, y1 - r.uniform(.16, .3), z + .002), ((s + e) / 2, y1 - r.uniform(.1, .42), z + .002), (s + .04, y1 - r.uniform(.12, .26), z + .002)], K.MOSS, UP)
                if r.random() < .3:
                    x, y = (a, y0) if r.random() < .5 else (b, y0)
                    s = 1 if x == a else -1
                    face(p, [(x + s * .01, y + .15, z), (x + s * .20, y + .14, z), (x + s * .15, y + .34, z), (x + s * .01, y + .48, z)], K.MOSS, UP)
    with S.part("marker stone") as p:
        x, y = 67.3, 2.5
        L = [(x - .22, WATER - .1), (x + .22, WATER - .1), (x + .21, -.98), (x + .02, -.76), (x - .21, -1.0)]
        p.extrude(L, "xz", y, y + .30, V + "block_a", side=V + "block_d", back=False)
        patch(p, [(x - .21, -1.0), (x + .02, -.76), (x + .02, -.83), (x - .15, -1.03), (x - .15, -1.5), (x - .21, -1.5)], y, V + "block_hl")
        mossy(p, x - .22, x + .22, WATER, -1.34, y - .006, random.Random(3))


# ================================================================== ramp, paving, the wall under it
def ramp(S):
    r, y0, y1 = random.Random(21), -1.45, 2.6
    ys = [y0, -.62, .30, 1.36, y1]
    for name, x0, x1, up in (("ramp", 86.4, 90.0, lambda x: (x - 90) / 2), ("paving", 90.0, END + .2, lambda x: 0.0)):
        with S.part(name, floor=1) as p:
            p.rng = random.Random(22)
            FAR = 101.0                                                    # behind the corner the paving of the passage goes on, as far as one looks in
            if name == "paving":
                face(p, [(x1, YF + .3, -.004), (FAR, YF + .3, -.004), (FAR, y1, -.004), (x1, y1, -.004)], V + "step_b", UP)
            for j, (ya, yb) in enumerate(zip(ys, ys[1:])):
                xs = [x0]
                while xs[-1] < x1 - .9:
                    xs.append(min(x1, xs[-1] + (.62 if len(xs) == 1 and j % 2 else r.uniform(1.05, 1.5))))
                xs[-1] = x1
                for k, (a, b) in enumerate(zip(xs, xs[1:])):
                    face(p, [(a, ya, up(a)), (b, ya, up(b)), (b, yb, up(b)), (a, yb, up(a))], V + ("step", "step_b")[(j + k) % 2 if r.random() < .8 else 0], UP)
                    q = lambda x, y, dz=.006: (x, y, up(x) + dz)
                    if r.random() < .75:                                   # worn places
                        x, y, w = r.uniform(a + .2, b - .2), r.uniform(ya + .2, yb - .2), r.uniform(.06, .15)
                        face(p, [q(x + 1.3 * w * math.cos(m) * r.uniform(.7, 1.2), y + w * math.sin(m) * r.uniform(.7, 1.2)) for m in range(6)], V + "block_a", UP)
                    if k:
                        face(p, [q(a - .02, ya, .007), q(a + .02, ya, .007), q(a + .02, yb, .007), q(a - .02, yb, .007)], V + "crack", UP)
                if j:
                    face(p, [q(x0, ya - .02, .007), q(x1, ya - .02, .007), q(x1, ya + .02, .007), q(x0, ya + .02, .007)], V + "crack", UP)
            if name == "paving":                                           # its edge towards the river, blocks under it
                K.stone(p, x0, x1, WATER - .1, -.02, y0, .60, K.BLOCKS, .5, long=1.3, fine=.4)
                mossy(p, x0, x1, WATER - .1, -1.44, y0 - .025, dots=.04)
                for a, b, h in ((91.2, 92.6, .30), (94.7, 95.5, .22), (96.5, 97.9, .34)):      # and moss that hangs over it
                    patch(p, [(a, -.02), (b, -.02)] + [(b - (b - a) * (m + .5) / 6, -.02 - h * r.uniform(.35, 1)) for m in range(6)], y0, K.MOSS, .03)
                patch(p, [(x0, -.065), (x1, -.065), (x1, 0), (x0, 0)], y0, V + "step_hl", .034)
            else:                                                          # the side of the ramp: courses that run into its slant
                face(p, [(x0, y0, WATER - .02), (x1, y0, WATER - .02), (x1, y0, 0), ], V + "joint")
                for a, b, z, e in ((86.75, 87.95, -1.80, -1.28), (88.0, 88.9, -1.80, -1.28), (88.95, 89.97, -1.80, -1.28), (87.75, 88.75, -1.24, -.70), (88.8, 89.97, -1.24, -.70), (88.9, 89.97, -.66, -.09)):
                    t = lambda x: min(e, up(x) - .10)
                    L = [(a, z), (b, z), (b, t(b))] + ([(90 + 2 * (e + .10), e)] if t(a) < e < t(b) + 1e-6 and t(b) >= e else []) + [(a, max(z, t(a)))]
                    patch(p, L[:-1] if t(a) <= z else L, y0, V + r.choice(("block_c", "block_a", "block_d")), .012)
                    if r.random() < .6:
                        mossy(p, a + .05, b - .05, z, z + .22, y0 - .016, r, .5)
                patch(p, [(x0, up(x0) - .07), (x1, -.07), (x1, 0), (x0, up(x0))], y0, V + "step_hl", .03)

    with S.part("dark behind the wall", only="water", sun=0, cast=0, line=0) as p:      # where a stroke of the water reaches over the foot of the wall it finds this, and not the lit windows far behind
        for y in (-1.15, -.6):
            face(p, [(87.2, y, WATER), (END + .2, y, WATER), (END + .2, y, -.12), (90.0, y, -.12), (87.2, y, -1.5)], V + "joint", FRONT)
    with S.part("back of the paving", sun=0, cast=0, line=0) as p:         # from the sunk camera one looks a little under it
        face(p, [(87.0, y1, WATER - .1), (END + .2, y1, WATER - .1), (END + .2, y1, -.01), (90.0, y1, -.01), (87.0, y1, -1.52)], V + "block_d", FRONT)


# ================================================================== the gate tower
def arc(R, n=18, a0=0.0, a1=math.pi):
    return [(AX - R * math.cos(a0 + (a1 - a0) * i / n), AZ + R * 1.04 * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]


def wall(p, x0, x1, z0, z1, side, r):
    """Courses of red stone round the arch, from x0 to x1: only what lies left (side -1) or right (1) of its middle, or 0: all of it."""
    n, H = round((z1 - z0) / .66), AR + .06                               # they go on behind the ring
    for j in range(n):
        z, e = z0 + (z1 - z0) * j / n, z0 + (z1 - z0) * (j + 1) / n
        hole = lambda q: H if q < AZ else H * math.sqrt(max(0, 1 - ((q - AZ) / 1.04 / H) ** 2))
        h = max(hole(z), 0) if z < AZ + H * 1.04 else 0
        u, k = x0 - (.5 if j % 2 else 0), 0
        while u < x1 - .02:
            w = r.uniform(.85, 1.6)
            v = x1 if x1 - u - w < .45 else u + w
            for a, b in ((max(u, x0), v),) if not h else ((max(u, x0), min(v, AX - h)), (max(u, AX + h), v)):
                if b - a < .12:
                    continue
                m = r.choice(SAND if z < 5 else SAND[2:])                  # the lanterns light the lower part
                patch(p, [(a + .03, z + .03), (b - .03, z + .03), (b - .03, e - .03), (a + .03, e - .03)], YF, m, .012)
                patch(p, [(a + .04, e - .085), (b - .04, e - .085), (b - .04, e - .035), (a + .04, e - .035)], YF, V + "sand_hl", .017)
                if r.random() < .32:
                    x, y = r.uniform(a + .1, max(a + .11, b - .4)), r.uniform(z + .1, z + .3)
                    patch(p, [(x, y), (min(x + .3, b - .05), y + .04), (min(x + .2, b - .05), y + .22), (x + .02, y + .18)], YF, V + "sand_sh", .017)
            u = v


def ring(p, half, r):
    """The wedge stones round the arch, and the three on each side it stands on. half: -1 the left ones and the key stone, 1 the right ones."""
    n = 13
    q = lambda a, R, y=YF - .10: (AX - R * math.cos(a), y, AZ + R * 1.04 * math.sin(a))
    for i in range(n):
        if (i <= n // 2) != (half < 0):
            continue
        a, b, R = math.pi * i / n, math.pi * (i + 1) / n, AR + (.64 if i == n // 2 else .52)
        m = V + ("ring_a", "ring_b", "ring_a")[(i * 2 + i // 3) % 3]
        face(p, [q(a + .010, AR), q(b - .010, AR), q(b - .010, R), q(a + .010, R)], m, FRONT)
        face(p, [q(a + .010, R), q(b - .010, R), q(b - .010, R, YF), q(a + .010, R, YF)], m, (-math.cos((a + b) / 2), 0, math.sin((a + b) / 2)))
        o = lambda a, R: tuple(c + d for c, d in zip(q(a, R), (0, -.006, 0)))
        face(p, [o(a + .02, R - .07), o(b - .02, R - .07), o(b - .02, R - .012), o(a + .02, R - .012)], V + "ring_hl", FRONT)
    for j in range(3):
        a, b = sorted((AX + half * AR, AX + half * (AR + .52)))
        p.box(a, b, YF - .10, YF + .02, AZ / 3 * j + .012, AZ / 3 * (j + 1) - .012, V + ("ring_b", "ring_a", "ring_b")[(j + (half > 0)) % 3], skip="k")
        patch(p, [(a + .02, AZ / 3 * (j + 1) - .08), (b - .02, AZ / 3 * (j + 1) - .08), (b - .02, AZ / 3 * (j + 1) - .025), (a + .02, AZ / 3 * (j + 1) - .025)], YF - .10, V + "ring_hl")


def corner(p, z1, r):
    """The right corner of the tower: big dressed stones, long and short by turns. Its front stands on the plane on which the place ends."""
    y, n = -1.5, round(z1 / .84)
    h = z1 / n
    face(p, [(SIDE[1] + .13, y + .02, 0), (END, y + .02, 0), (END, y + .02, z1), (SIDE[1] + .13, y + .02, z1)], V + "sand_joint")
    face(p, [(END, y + .03, 0), (END + .3, y + .03, 0), (END + .3, y + .03, z1), (END, y + .03, z1)], V + "black")      # its last line, up to the cut
    for j in range(n):
        a, z, e = SIDE[1] + (0, .13)[j % 2], h * j + .012, h * (j + 1) - .012
        m = V + ("ring_b", "ring_a")[j % 2] if j < 6 else V + "band"
        p.box(a, END, y, YF + .02, z, e, m, skip="k", left=V + "sand_side", right=V + "sand_side")
        patch(p, [(a + .02, e - .085), (END - .02, e - .085), (END - .02, e - .025), (a + .02, e - .025)], y, V + "ring_hl")
        if r.random() < .5:
            x, w = r.uniform(a + .10, END - .32), z + r.uniform(.12, .3)
            patch(p, [(x, w), (x + .2, w + .03), (x + .15, w + .17), (x + .02, w + .14)], y, V + "sand_c", .008)


def gate(S):
    r = random.Random(99)
    cut = 5.28                                                             # the band over the arch
    A = arc(AR + .06)
    with S.part("gate, front") as p:                                       # she passes behind both feet of the arch, and behind the corner
        patch(p, [(91.0, 0), (AX - AR - .06, 0)] + A[:10] + [(AX, cut), (91.0, cut)], YF, V + "sand_joint", 0)
        patch(p, [(AX + AR + .06, 0), (SIDE[0], 0), (SIDE[0], LOW), (END, LOW), (END, cut), (AX, cut)] + A[9:], YF, V + "sand_joint", 0)
        patch(p, [(91.0, cut), (END, cut), (END, 10.6), (91.0, 10.6)], YF, V + "sand_joint", 0)
        wall(p, 91.0, AX, 0, cut, -1, r)
        wall(p, AX, SIDE[0], 0, LOW + .30, 1, r)
        wall(p, AX, SIDE[1] + .2, LOW + .32, cut, 1, r)
        wall(p, 91.0, SIDE[1] + .2, cut + .04, 10.36, 0, r)
        ring(p, -1, r); ring(p, 1, r)
        for a, b, o in ((5.35, 5.75, .14), (10.30, 10.80, .18)):
            beam(p, 91.0 - o * .8, SIDE[1] + .1, YF - o, YF + .1, a, b, V + "band", hl=False, much=0)
            patch(p, [(91.0 - o * .8, b - .08), (SIDE[1] + .1, b - .08), (SIDE[1] + .1, b - .01), (91.0 - o * .8, b - .01)], YF - o, V + "ring_hl", .008)
        for i in range(5):
            u = 91.0 + 1.35 * i
            p.box(u, u + .7, YF - .05, YF + .45, 10.8, 11.5, V + "band", skip="k")
        u, z = AX, 7.9                                                     # a plain tablet with a lantern carved in it
        p.box(u - 1.02, u + 1.02, YF - .10, YF, z - .97, z + .97, V + "ring_b", skip="k")
        patch(p, [(u - .86, z - .81), (u + .86, z - .81), (u + .86, z + .81), (u - .86, z + .81)], YF - .10, V + "tablet", .012)
        patch(p, [(u + .40 * math.cos(i * .785 + .39), z - .04 + .50 * math.sin(i * .785 + .39)) for i in range(8)], YF - .10, V + "carved", .024)
        for q in (-.14, .14):
            patch(p, [(u + q - .022, z - .46), (u + q + .022, z - .46), (u + q + .022, z + .38), (u + q - .022, z + .38)], YF - .10, V + "tablet", .03)
        for a, b in ((z + .42, z + .74), (z - .74, z - .50)):
            patch(p, [(u - .045, a), (u + .045, a), (u + .045, b), (u - .045, b)], YF - .10, V + "carved", .024)
        p.box(SIDE[0] - .28, SIDE[1] + .05, YF - .12, YF + .5, LOW, LOW + .36, V + "ring_a", skip="k")      # one long stone lies over the side passage
        patch(p, [(SIDE[0] - .26, LOW + .28), (SIDE[1], LOW + .28), (SIDE[1], LOW + .345), (SIDE[0] - .26, LOW + .345)], YF - .12, V + "ring_hl")
        corner(p, 11.5, r)
    side = lambda p, x, ya, yb, za, zb, mat, to: face(p, [(x, ya, za), (x, yb, za), (x, yb, zb), (x, ya, zb)], mat, to)
    with S.part("gate, inside", floor=2, sun=0, cast=0) as p:              # the underside of the arch and its two walls, in the light of the lane
        F = arc(AR)
        for i, (a, b) in enumerate(zip(F, F[1:])):
            t = abs(math.cos(math.pi * (i + .5) / 18))
            face(p, [(a[0], YF, a[1]), (b[0], YF, b[1]), (b[0], YB, b[1]), (a[0], YB, a[1])], V + "vault_" + "dcba"[min(3, int(t * 3.6))], (math.cos(math.pi * (i + .5) / 18), 0, -math.sin(math.pi * (i + .5) / 18)))
            if i:                                                          # joints as thin strips: a line would show through from behind
                w, t = .016, math.pi * i / 18
                P = [(AX - (AR - .012) * math.cos(t + d), AZ + (AR - .012) * 1.04 * math.sin(t + d)) for d in (-w / AR, w / AR)]
                face(p, [(P[0][0], YF, P[0][1]), (P[1][0], YF, P[1][1]), (P[1][0], YB, P[1][1]), (P[0][0], YB, P[0][1])], V + "line", (math.cos(t), 0, -math.sin(t)))
        for x, to, ya, m in ((AX + AR, LEFT, YF, "vault_b"), (AX - AR, RIGHT, BACK0, "vault_c")):      # the left one begins behind the opening through which she comes in
            side(p, x, ya, YB, 0, AZ, V + m, to)
            for j in range(5):
                q = x + to[0] * .012
                j and face(p, [(q, ya, .52 * j - .016), (q, YB, .52 * j - .016), (q, YB, .52 * j + .016), (q, ya, .52 * j + .016)], V + "line", to)
                for y in ((-.7, .55, 1.8) if j % 2 else (-.1, 1.2, 2.4)):
                    if y > ya + .15:
                        face(p, [(q, y - .02, .52 * j), (q, y + .02, .52 * j), (q, y + .02, min(AZ, .52 * j + .52)), (q, y - .02, min(AZ, .52 * j + .52))], V + "line", to)
        side(p, AX - AR, YF, -.55, 0, AZ, V + "vault_c", RIGHT)
    with S.part("gate, side passage", floor=2, sun=0, cast=0) as p:        # low and brown; the light of the arch falls through it in one slanted piece
        x0, x1, y = AX + AR + .06, 101.0, YB
        face(p, [(x0, y, 0), (x1, y, 0), (x1, y, 3.6), (x0, y, 3.6)], V + "lane_wall_b")
        face(p, [(x0, YF, LOW + .2), (x1, YF, LOW + .2), (x1, y, LOW + .2), (x0, y, LOW + .2)], V + "lane_far", DOWN)
        n = 6
        for j in range(1, n):
            z = (LOW + .2) * j / n
            patch(p, [(x0, z - .016), (x1, z - .016), (x1, z + .016), (x0, z + .016)], y, V + "line", .012)
        for j in range(n):
            z, e = (LOW + .2) * j / n, (LOW + .2) * (j + 1) / n
            for i in range(8):
                x = x0 + .45 + .92 * i + (.46 if j % 2 else 0)
                x < x1 and patch(p, [(x - .016, z), (x + .016, z), (x + .016, e), (x - .016, e)], y, V + "line", .012)
        patch(p, [(x0, 0), (97.3, 0), (96.45, 2.6), (x0, 2.6)], y, V + "vault_d", .006)
        side(p, x0, YF, YB, 0, LOW + .2, V + "lane_wall_b", RIGHT)
    with S.part("gate, left side") as p:                                   # open below, so that she can go in; the wall over it, and the pillar at the back
        p.rng = random.Random(4)
        x0, x1 = 90.98, AX - AR - .01                                      # the pillar is as thick as the wall and ends flush with the inside
        for j in range(7):
            z, e, m = .66 * j, .66 * (j + 1), V + ("sand_b", "sand_c")[j % 2]
            p.box(x0, x1, BACK0, YB, z + .012, e - .012, m, skip="kr", left=V + "sand_side")
            patch(p, [(x0 + .02, e - .085), (x1 - .02, e - .085), (x1 - .02, e - .035), (x0 + .02, e - .035)], BACK0, V + "sand_hl")
        side(p, x0 + .02, BACK0 + .02, YB, 0, 4.62, V + "sand_joint", LEFT); face(p, [(x0 + .02, BACK0 + .02, 0), (x1, BACK0 + .02, 0), (x1, BACK0 + .02, 4.62), (x0 + .02, BACK0 + .02, 4.62)], V + "sand_joint")
        face(p, [(91.0, YF, 4.62), (91.0, YB, 4.62), (91.0, YB, 10.6), (91.0, YF, 10.6)], V + "sand_side", LEFT)
        face(p, [(91.0, YF, 4.62), (91.0, YB, 4.62), (91.0 + .5, YB, 4.62), (91.0 + .5, YF, 4.62)], V + "sand_side", DOWN)
        face(p, [(91.0, YF, 0), (91.0, -.75, 0), (91.0, -.75, 4.62), (91.0, YF, 4.62)], V + "sand_side", LEFT)
        for j in range(1, 16):
            z, e = .66 * j, YB if j > 6 else -.75
            p.wire([(90.985, YF, z), (90.985, e, z)], .6)
            if j > 6:
                for y in ((-.1, 1.5) if j % 2 else (.7, 2.2)):
                    p.wire([(90.985, y, z), (90.985, y, min(10.6, z + .66))], .6)
    with S.part("gate, beam", cast=0) as p:
        beam(p, 89.75, 91.3, -1.52, -1.32, 4.99, 5.17, BEAM, much=.5)
        beam(p, 96.05, 97.4, -1.50, -1.32, 4.93, 5.10, BEAM, much=.5)
    lantern(S, "gate lantern left", 90.15, -1.42, 4.98, 1.35, 1.0)
    lantern(S, "gate lantern right", 96.75, -1.42, 4.92, 1.40, 1.0)
    S.shine(92.4, -.4, 2.6, 3.9, V + "lane_glow", .22)
    with S.part("gate, gallery on top", cast=0) as p:                      # wood with a railing and a roof; so high up that she never comes near it
        p.rng = random.Random(91)
        beam(p, 90.6, END, -.9, .3, 11.5, 11.8, BEAM, much=.3)
        K.rail(p, 90.7, END, -.8, 11.8, 1.1, .6)
        boards(p, 91.4, END, 11.8, 14.7, 1.0, step=.9, much=.3)
        K.window(p, 92.4, 94.3, 12.7, 14.0, 1.0)
        for x in (90.8, 93.6, 96.4):
            beam(p, x, x + .24, -.85, -.6, 11.8, 14.7, BEAM, much=.3, skip="ktb")
        face(p, [(89.9, -1.6, 14.6), (END, -1.6, 14.6), (END, 3.5, 17.5), (91.2, 3.5, 17.5)], V + "tile_a", (0, -1, 1))
        beam(p, 89.8, END, -1.75, -1.55, 14.45, 14.7, BEAM, much=.3)


# ================================================================== the lane that goes on behind the arch
def lane(S):
    L = V + "lane_"
    how = dict(sun=0, cast=0)
    q = lambda a, b, y, z0, z1: [(a, y, z0), (b, y, z0), (b, y, z1), (a, y, z1)]
    with S.part("lane", **how) as p:
        P = lambda s, t: (91.4 + 5.2 * t + (7.6 + 5.8 * t) * s, 2.62 + 8.6 * t, 0.0)      # s across, t into the picture
        ts, ss = (0, .12, .26, .42, .60, .80, 1), (0, .17, .34, .50, .67, .84, 1)
        for i, (a, b) in enumerate(zip(ts, ts[1:])):
            for k, (c, d) in enumerate(zip(ss, ss[1:])):
                o = .085 if i % 2 else 0
                c, d = min(1, c + (o if k else 0)), min(1, d + (o if k < 5 else 0))
                face(p, [P(c, a), P(d, a), P(d, b), P(c, b)], L + ("floor", "floor_b")[(i * 2 + k + k // 3) % 2], UP)
        A = [(91.4, 2.62), (91.62, 2.62), (93.05, 8.15), (94.9, 8.4)]        # the corner beside the houses on the left
        face(p, [(x, y, 0) for x, y in A], L + "floor_b", UP)
        face(p, [(93.05, 8.15, 0), (94.9, 8.4, 0), (96.8, 10.6, 0), (93.7, 10.9, 0)], L + "floor", UP)
        for (x, y), (u, v) in (((91.0, 2.6), (91.62, 2.62)), ((91.62, 2.62), (93.05, 8.15)), ((93.05, 8.15), (93.7, 10.9))):
            face(p, [(x, y, WATER - .1), (u, v, WATER - .1), (u, v, 0), (x, y, 0)], V + "block_d", (-1, .3, 0))
        face(p, q(97.7, 116, 11.9, 0, 9), L + "far")
        for i in range(5):                                                 # five steps up between the houses
            z, y = .28 * i, 10.1 + .22 * i
            face(p, q(100.4, 102.6, y, z, z + .28), L + ("step", "step_b")[i % 2])
            face(p, q(100.4, 102.6, y - .01, z + .21, z + .28), L + "step_hl")
            face(p, [(100.4, y, z + .28), (102.6, y, z + .28), (102.6, y + .22, z + .28), (100.4, y + .22, z + .28)], L + "step", UP)
        face(p, q(100.3, 102.6, 11.3, 1.4, 9), L + "back")
    with S.part("lane, houses", **how) as p:
        p.rng = random.Random(31)
        for a, b, y, h, m in ((96.63, 100.5, 10.5, 9, "wall"), (102.5, 110, 9.8, 9, "wall_b")):
            face(p, q(a, b, y, 0, h), L + m)
            u = a + .5
            while u < b - .1:                                              # boards
                p.wire([(u, y - .01, 0), (u, y - .01, h)], .5)
                u += p.rng.uniform(.42, .6)
        face(p, [(102.5, 9.8, 0), (102.5, 11.3, 0), (102.5, 11.3, 9), (102.5, 9.8, 9)], L + "back", LEFT)
        for x0, x1, z0, z1, y, bars in ((97.6, 99.3, 0, 3.3, 10.4, (98.45,)), (103.4, 105.0, 2.2, 4.0, 9.7, (103.93, 104.46))):
            face(p, q(x0, x1, y, z0, z1), V + "lit")
            face(p, q(x0 + .2, x1 - .2, y - .01, z0, z0 + (z1 - z0) * .8), V + "lit_hot")
            for a, b, c, d in ((x0 - .15, x0, z0, z1 + .15), (x1, x1 + .15, z0, z1 + .15), (x0, x1, z1, z1 + .15), *((u - .05, u + .05, z0, z1) for u in bars)):
                p.box(a, b, y - .10, y - .02, c, d, L + "wood", skip="k")
        for a, b, y, z in ((96.7, 100.6, 9.9, 4.6), (102.4, 110, 9.2, 5.0)):  # a beam under the eaves, where the lamps hang
            p.box(a, b, y, y + .3, z, z + .28, L + "wood", skip="k")
    # on its left a row of houses that one only sees from the right, so nothing of them stands beside the tower when she comes over the river
    with S.part("lane, left side", **how) as p:
        p.rng = random.Random(8)
        p.move = K.frame(91.64, 2.72, 70.5)
        u, k = 0.0, 0
        while u < 7.2:
            e = min(7.2, u + p.rng.uniform(.42, .62))
            face(p, q(u, e, 0, 0, 9), L + ("wall", "wall_b", "wall", "wall_hl", "wall_b")[k % 5])
            u, k = e, k + 1
        face(p, q(7.2, 160, 0, -3, 40), L + "back")
        for a, b, c, d in ((.9, 2.2, .0, 2.8), (3.3, 5.0, 1.1, 2.9), (8.2, 9.6, 1.0, 2.9), (13, 15, 0, 3.0)):
            face(p, q(a - .14, b + .14, -.03, max(0, c - .14), d + .14), L + "wood")
            face(p, q(a, b, -.05, c, d), V + "lit")
            face(p, q(a + .16, b - .16, -.07, c, c + (d - c) * .78), V + "lit_hot")
            for g in range(1, 3):
                x = a + (b - a) * g / 3
                face(p, q(x - .045, x + .045, -.09, c, d), L + "wood")
            face(p, q(a, b, -.09, c + (d - c) * .62, c + (d - c) * .62 + .08), L + "wood")
        face(p, q(0, 7.2, -.05, 3.55, 3.8), L + "wood")
        p.move = K.frame(95.5, 10.0, 60)                                   # and one more farther back, for the same reason only from the right
        face(p, q(0, 6, 0, -3, 9), L + "wall_b")
    for n, (x, z, y) in enumerate(((100.0, 4.75, 9.8), (101.6, 5.9, 9.4), (93.0, 4.15, 5.5))):
        lantern(S, f"lane lamp {n}", x, y, z, .95, 1.0, tassel=False, glow=False, n=8)
    S.shine(99.6, 8.6, 1.9, 6.2, V + "lane_glow", .40)
    S.shine(93.2, 5.4, 3.4, 2.6, V + "lane_glow", .30)


# ================================================================== the turned room: ten lanterns on a rope from the horn down to the boardwalk show her the way
def rope(S):
    a, b = (24.05, 15.0), (12.7, 2.1)
    at = lambda t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - .55 * math.sin(math.pi * t))
    with S.part("rope of lanterns", when=2, cast=0) as p:
        p.see = FRONT
        P = [at(i / 24) for i in range(25)]
        for (x, z), (u, w) in zip(P, P[1:]):
            face(p, [(x, 1.5, z - .035), (u, 1.5, w - .035), (u, 1.5, w + .035), (x, 1.5, z + .035)], V + "blind_a", FRONT)
        timber(p, (12.75, 1.62, -1.9), (12.6, 1.62, 2.5), .24, BEAM)
        beam(p, 12.3, 12.95, 1.42, 1.52, 2.06, 2.22, BEAM, much=.5)
    for i in range(10):
        x, z = at((i + .6) / 10.2)
        lantern(S, f"rope lantern {i}", x, 1.40, z - .02, .82, 1.0, when=2, n=8)


# ================================================================== who is only in the water
LAMP = V + "road_lamp"


def person(S, name, what, x, y, z, h, coat, **more):
    S.figure(name, "village_" + what, x, y, z, h, dict(dark=V + "walk_dark", deep=V + coat + "_d", mid=V + coat, light=V + "walk_light", line=V + "line"), only="water", **more)


def lamp(S, name, how, x, y, z, h, **more):
    """The lamp somebody carries: on a stick, or in the hand."""
    k, high = h / 1.7, .46 * h / 1.7
    u, v = (.95, 1.62) if how == "stick" else (.42, 1.12)
    S.hologram(name, "village_lamp", x + u * k, y, z + v * k - .04, high, LAMP, only="water", rings=False, column=False, **more)


def people(S):
    for i, (x, y, how, h, coat, hat) in enumerate(((62.6, .30, "hand", 1.70, "a", 0), (64.6, .02, "", 1.72, "b", 0), (65.5, .16, "stick", 1.18, "c", 0), (68.0, .30, "stick", 1.78, "a", 0), (69.2, .02, "", 1.66, "c", 0),
                                                   (71.4, .16, "hand", 1.72, "b", 1), (72.5, .02, "", 1.12, "a", 0), (74.3, .30, "stick", 1.70, "a", 0))):
        way = dict(goes=(12.2, 0, 30.5, 0, (x - 1.4 - 61) / .4))           # .4 of a cell in a second; they come at x 61 and are gone at 73.2, so the tower stays free
        what = "walker_child" if h < 1.3 and how else "walker_hat" if hat else "walker_" + how if how else "walker"
        person(S, f"walker {i}", what, 61.0, y, TOP, h, "walk_" + coat, soft=1, **way)
        if how:
            lamp(S, f"walker {i}, lamp", how, 61.0, -.10, TOP, h, **way)
    # the man of the second boat
    x, y, z, h = 83.1, 4.40, -1.10, 2.15
    how = dict(only="water", when=1, near=(77.6, 97.0))
    S.figure("boatman", "village_boatman", x, y, z, h, dict(dark=V + "man_leg", deep=V + "man_coat", mid=V + "man_coat_l", light=V + "man_sash", line=V + "line"), **how)
    S.figure("boatman, hat", "village_boatman_hat", x, y - .06, z, h, dict(deep=V + "man_hat_d", mid=V + "man_skin", light=V + "man_hat", dark=V + "man_beard", line=V + "line"), **how)
    with S.part("boatman's pole", only="water", when=1, sun=0, cast=0, line=0) as p:
        for w, dy, m in ((.09, 0, V + "line"), (.05, -.02, V + "man_pole")):
            face(p, [(83.95 - w, y - .1 + dy, -2.2), (83.95 + w, y - .1 + dy, -2.2), (84.1 + w, y - .1 + dy, 2.4), (84.1 - w, y - .1 + dy, 2.4)], m, FRONT)
    S.hologram("boatman's lamp", "village_lamp", 84.6, 4.30, .90, .58, LAMP, only="water", when=1, rings=False, column=False)
    S.shine(83.6, 4.75, .3, 2.5, V + "then_lit", .30, only="water", when=1)
    # two women who rinse cloth under the houses, and those who wait at the landing
    for i, x in enumerate((33.0, 42.2)):
        z, y = -1.0, -1.52                                                 # before the edge of the planks, or its mirror image cuts the cloth in two
        S.figure(f"washer {i}", "village_washer", x, y, z, 1.6, dict(dark=V + "wash_skirt", deep=V + "wash_coat_d", mid=V + "wash_coat", light=V + "walk_light", line=V + "line"), only="water")
        S.figure(f"washer {i}, cloth", "village_washer_cloth", x, y - .05, z, 1.6, dict(deep=V + "wash_blue", light=V + "wash_white", line=V + "line"), only="water")
        S.hologram(f"washer {i}, lamp", "village_lamp", x - .95, y, z + .62, .40, LAMP, only="water", rings=False, column=False)
    for i, (x, how, h, coat) in enumerate(((31.0, "hand", 1.7, "b"), (44.2, "stick", 1.7, "a"), (45.4, "", 1.2, "c"))):
        S.figure(f"landing {i}", f"village_stand_{how}" if how else "village_stand_child", x, -1.2, -1.0, h, dict(dark=V + "walk_dark", deep=V + "walk_" + coat + "_d", mid=V + "walk_" + coat, light=V + "walk_light", line=V + "line"), only="water")
        if how:
            lamp(S, f"landing {i}, lamp", how, x, -1.2, -1.0, h)


def build(S):
    stones(S)
    ramp(S)
    gate(S)
    lane(S)
    K.boat(S, "the second boat", 82.3, 4.6, 6.2, 1.40, seed=2, when=1)
    rope(S)
    people(S)
