"""The lower way of the rain bridge: five arches of red stone, the feet of the piers she runs over, and what lies between them on the water.
rainbridge.py calls build(S). The picture this is made for: she runs alone from pier to pier, and in the water the market under the bridge is lit and full
of people with lamps, and all of them walk against her.

Depths: she runs at 0. The stone face stands at FACE behind her and is as thick as to BACK. The street above her hangs over the river as far as EDGE, on struts.
The market itself stands in rainbridge_water.py. In the air there are only the stumps of its poles.
"""
import math
import random

import village_kit as K
from village_kit import BEAM, BEAM_B, BEAM_D, DOWN, FRONT, LEFT, RIGHT, UP, V, WATER, beam, blob, bush, face, lantern, mossy, patch, planks, timber
from village_roofs import under

R = "rainbridge_"
FACE, BACK, EDGE = 1.15, 5.4, -1.25
TOP = -1.72                                                                # of the stones between the piers. Seen from her eyes that is the floor of the grid at -2
RING = .60                                                                 # how wide the wedge stones are
ARCHES = ((23.05, 4.70, .20), (36.0, 4.75, .40), (49.0, 4.75, .80), (62.0, 4.75, .40), (75.3, 5.05, .20))      # middle, half width, where it begins to bend
PIERS = ((27, 32), (40, 45), (53, 58), (66, 71))                           # their feet, as in the grid
SAND = (R + "sand_a", R + "sand_a", R + "sand_b", R + "sand_c")
WET = (R + "wet_a", R + "wet_a", R + "wet_b")
CAP = 6.72                                                                 # where the wall ends and the timber begins
END = 80.35


def build(S):
    wall(S)
    rings(S)
    vaults(S)
    niches(S)
    feet(S)
    stones(S)
    punts(S)
    timbers(S)
    lamps(S)


# ================================================================== the wall
def reach(arch, z, o=0.0):
    """Half the width of an arch at the height z, o wider all round."""
    _, r, sp = arch
    r += o
    return r if z <= sp else math.sqrt(max(0.0, r * r - (z - sp) ** 2))


def masonry(p, x0, x1, z0, z1, y, r, course=.71, left=None, right=None, mats=SAND):
    """Courses of red stone from x0 to x1. left, right: the arches it ends at; its stones follow their curve and go on a little behind the wedge stones."""
    n = round((z1 - z0) / course)
    for j in range(n):
        z, e = z0 + (z1 - z0) * j / n, z0 + (z1 - z0) * (j + 1) / n
        lo = lambda q: max(x0, left[0] + reach(left, q, .16)) if left else x0
        hi = lambda q: min(x1, right[0] - reach(right, q, .16)) if right else x1
        u = x0 - r.uniform(.2, 1.2)
        row = WET if z < .45 else mats
        while u < x1:
            v = u + r.uniform(1.15, 2.3)
            if x1 - v < .5:
                v = x1
            qs = [z + .025, z + (e - z) * .35, z + (e - z) * .7, e - .025]
            a, b = [max(u + .025, lo(q)) for q in qs], [min(v - .025, hi(q)) for q in qs]
            ok = [i for i in range(4) if b[i] - a[i] > .10]
            if len(ok) > 1:
                m = r.choice(row)
                patch(p, [(a[i], qs[i]) for i in ok] + [(b[i], qs[i]) for i in ok[::-1]], y, m, .012)
                i = ok[-1]
                if i == 3 and b[i] - a[i] > .3 and r.random() < .62:       # its worn upper edge, not on every stone and not all along
                    s, t = a[i] + (b[i] - a[i]) * r.uniform(0, .25), b[i] - (b[i] - a[i]) * r.uniform(0, .3)
                    patch(p, [(s, e - .075), (t - .05, e - .065), (t, e - .03), (s, e - .03)], y, R + ("wet_hl" if row is WET else "sand_hl"), .018)
                if b[0] - a[0] > .7 and r.random() < .20:                  # a stain
                    patch(p, blob(r, r.uniform(a[0] + .25, b[0] - .25), r.uniform(z + .16, e - .16), r.uniform(.08, .22), r.uniform(.05, .12), 7), y, R + ("sand_sh" if row is not WET else "wet_b"), .018)
            u = v


def wall(S):
    r = random.Random(41)
    ends = [None, *ARCHES, None]
    for i in range(len(ARCHES) + 1):
        a, b = ends[i], ends[i + 1]
        x0, x1 = a[0] if a else 17.6, b[0] if b else 91.0
        with S.part(f"stone face {i}", sun=0, cast=0) as p:
            p.rng = r
            L = [(x0, WATER - .3)] if not a else [(a[0] + reach(a, q, .04), q) for q in (WATER - .3, a[2])] + [(a[0] + reach(a, a[2] + (a[1] + .04) * math.sin(t * math.pi / 20), .04), a[2] + (a[1] + .04) * math.sin(t * math.pi / 20)) for t in range(1, 11)]
            Q = [(x1, WATER - .3)] if not b else [(b[0] - reach(b, q, .04), q) for q in (WATER - .3, b[2])] + [(b[0] - reach(b, b[2] + (b[1] + .04) * math.sin(t * math.pi / 20), .04), b[2] + (b[1] + .04) * math.sin(t * math.pi / 20)) for t in range(1, 11)]
            p.mark(L + [(x0, CAP), (x1, CAP)] + Q[::-1], FACE, R + "sand_joint", 0)
            masonry(p, x0, x1, WATER - .2, CAP, FACE, r, left=a, right=b)
    with S.part("streaks", sun=0, cast=0, line=0) as p:                    # under the cornice and under the niches
        p.rng = random.Random(77)
        for a, b in PIERS:
            m = (a + b) / 2
            for x, z, h in ((m - 1.1, CAP - .16, 2.2), (m + .75, CAP - .16, 3.0), (m + .95, CAP - .16, 1.6), (m - .52, 1.15, .7), (m + .40, 1.15, .95)):
                p.drip(x, z, FACE - .02, h, R + "sand_sh", .075)
    with S.part("shade of the street", sun=0, cast=0, line=0) as p:        # one hard edge: what hangs over keeps the moon off the upper part
        for i in range(len(ARCHES) + 1):
            a, b = ends[i], ends[i + 1]
            for z, row in ((4.75, "shade_b"), (5.55, "shade")):
                qs = [z + (CAP - z) * t / 8 for t in range(9)]
                lo = [(max(17.6, a[0] + reach(a, q, .0)) if a else 17.6, q) for q in qs]
                hi = [(min(91.0, b[0] - reach(b, q, .0)) if b else 91.0, q) for q in qs]
                p.mark(lo + hi[::-1], FACE - .17, R + row, 0 if row == "shade_b" else .02)
    with S.part("cornice", sun=0, cast=0) as p:
        p.rng = random.Random(8)
        x = 17.6
        while x < 90.9:
            e = min(91.0, x + p.rng.uniform(1.7, 2.6))
            p.box(x + .012, e - .012, FACE - .24, FACE + .1, CAP, CAP + .34, R + p.rng.choice(("ring_a", "ring_b", "ring_b")), skip="k")
            patch(p, [(x + .03, CAP + .25), (e - .03, CAP + .25), (e - .03, CAP + .32), (x + .03, CAP + .32)], FACE - .24, R + "ring_hl")
            x = e
        p.box(17.6, 91.0, FACE - .12, FACE + .1, CAP - .16, CAP, R + "sand_d", skip="k")
    with S.part("green on the face", sun=0, cast=0) as p:                  # moss at the water line, ferns out of joints, ivy from the cornice on one pier
        p.rng = random.Random(12)
        for a, b in PIERS:
            m = (a + b) / 2
            mossy(p, m - 1.74, m + 1.74, WATER - .1, .02 + p.rng.uniform(.15, .3), FACE - .03, dots=.5)
        for x, z, w, h, n, s in ((40.9, 6.35, .62, .95, 64, .23), (66.2, 6.4, .45, .70, 40, .22), (32.3, 6.45, .55, .5, 36, .22), (54.3, 1.05, .28, .22, 12, .18), (44.0, .32, .3, .24, 12, .18)):
            bush(p, x, FACE - .16, z, w, h, n, s, int(x * 7), up=z < 2)


def rings(S):
    """The wedge stones. The key stone of the middle arch is taller than the others, and the sign for rain is carved in it: that is the name of the bridge."""
    for k, (cx, r0, sp) in enumerate(ARCHES):
        with S.part(f"wedge stones {k}", sun=0, cast=0) as p:
            r = random.Random(70 + k)
            n, y = 17, FACE - .13
            q = lambda a, u, d=y: (cx - u * math.cos(a), d, sp + u * math.sin(a))
            for i in range(n):
                a, b, o = math.pi * i / n + .006, math.pi * (i + 1) / n - .006, r0 + (RING + .16 if i == n // 2 else RING)
                m = R + r.choice(("ring_a", "ring_b"))
                M = (a + b) / 2
                face(p, [q(a, r0), q(M, r0), q(b, r0), q(b, o), q(M, o), q(a, o)], m, FRONT)
                face(p, [q(a, o), q(b, o), q(b, o, FACE + .02), q(a, o, FACE + .02)], m, (-math.cos(M), 0, math.sin(M)))
                g = lambda A, u: (cx - u * math.cos(A), y - .006, sp + u * math.sin(A))
                face(p, [g(a + .015, o - .075), g(b - .015, o - .075), g(b - .015, o - .02), g(a + .015, o - .02)], R + "ring_hl", FRONT)
            for s in (-1, 1):                                              # the upright stones it stands on
                lo, m = -.62, max(2, round((sp + .62) / .72))
                for j in range(m):
                    z, e = lo + (sp - lo) * j / m, lo + (sp - lo) * (j + 1) / m
                    a, b = sorted((cx + s * r0, cx + s * (r0 + RING - (.14 if j % 2 else 0))))
                    low = e < -.45
                    p.box(a, b, y, FACE + .02, z + .012, e - .012, R + (r.choice(("wet_a", "wet_b")) if low else r.choice(("ring_a", "ring_b"))), skip="k")
                    patch(p, [(a + .03, e - .085), (b - .03, e - .085), (b - .03, e - .03), (a + .03, e - .03)], y, R + ("wet_hl" if low else "ring_hl"))
    key_stone(S)


def rain(p, x, z, y, s, row, lift=.02):
    """The sign for rain, s high, as strokes on a wall that faces the viewer: a roof line, a cloth of cloud under it, four drops."""
    L = [[(-.46, .40), (.46, .42), (.48, .50), (-.47, .48)], [(-.055, .44), (.05, .44), (.05, -.46), (-.03, -.48), (-.05, -.40)], [(-.50, .22), (-.42, .25), (-.42, -.42), (-.50, -.46)],
         [(-.45, .25), (.50, .25), (.47, .16), (-.45, .17)], [(.40, .20), (.50, .22), (.50, -.38), (.36, -.50), (.34, -.44), (.42, -.36)]]
    for c in (-1, 1):
        L += [[(c * .15, .08), (c * .30, .01), (c * .28, -.06), (c * .14, .01)], [(c * .15, -.14), (c * .30, -.21), (c * .28, -.28), (c * .14, -.21)]]
    for i, q in enumerate(L):
        patch(p, [(x + a * s, z + b * s) for a, b in q], y, row, lift + .001 * i)


def key_stone(S):
    cx, r0, sp = ARCHES[2]
    a, z0, z1, y = .46, sp + r0 - .05, sp + r0 + 1.12, FACE - .30
    with S.part("key stone", sun=0, cast=0) as p:
        p.extrude([(cx - a * .84, z0), (cx + a * .84, z0), (cx + a * 1.12, z1), (cx - a * 1.12, z1)], "xz", y, FACE, R + "ring_a", side=R + "ring_b", back=False)
        patch(p, [(cx - a * 1.08, z1 - .09), (cx + a * 1.08, z1 - .09), (cx + a * 1.09, z1 - .03), (cx - a * 1.09, z1 - .03)], y, R + "ring_hl")
        patch(p, [(cx - a * .70, z0 + .14), (cx + a * .70, z0 + .14), (cx + a * .88, z1 - .18), (cx - a * .88, z1 - .18)], y, R + "sand_d", .010)
    with S.part("key stone, its sign", sun=0, cast=0, line=0, reads=1) as p:
        rain(p, cx + .012, (z0 + z1) / 2 - .012, y, .68, R + "sand_joint", .014)      # the cut edge in the shade, then the sign itself
        rain(p, cx, (z0 + z1) / 2, y, .68, R + "ring_hl", .03)


def vaults(S):
    """The inside of the arches. It is dark, darkest in its crown. The market lights it, but only in the water."""
    tone = lambda t: "abcde"[min(4, int(t * 4.6))]
    with S.part("vaults", sun=0, cast=0, line=0) as p:
        for cx, r0, sp in ARCHES:
            n = 20
            at = lambda i, y, o=0.0: (cx - (r0 - o) * math.cos(math.pi * i / n), y, sp + (r0 - o) * math.sin(math.pi * i / n))
            for i in range(n):
                m = math.pi * (i + .5) / n
                face(p, [at(i, FACE - .12), at(i + 1, FACE - .12), at(i + 1, BACK), at(i, BACK)], R + "vault_" + tone(math.sin(m) ** 1.3), (math.cos(m), 0, -math.sin(m)))
            for i in range(n):                                             # its far edge has the moon on it
                m = math.pi * (i + .5) / n
                face(p, [at(i, BACK - .16, .02), at(i + 1, BACK - .16, .02), at(i + 1, BACK, .02), at(i, BACK, .02)], R + "vault_rim", (math.cos(m), 0, -math.sin(m)))
            for i in range(1, n, 1):                                       # joints along it, and across it from stone to stone
                m, w = math.pi * i / n, .018 / r0
                P = [(cx - (r0 - .012) * math.cos(m + d), sp + (r0 - .012) * math.sin(m + d)) for d in (-w, w)]
                face(p, [(P[0][0], FACE, P[0][1]), (P[1][0], FACE, P[1][1]), (P[1][0], BACK, P[1][1]), (P[0][0], BACK, P[0][1])], R + "vault_joint", (math.cos(m), 0, -math.sin(m)))
            for i in range(n):
                m = math.pi * (i + .5) / n
                for y in ((2.0, 3.5, 4.9) if i % 2 else (1.6, 2.8, 4.2)):
                    face(p, [at(i, y - .02, .012), at(i + 1, y - .02, .012), at(i + 1, y + .02, .012), at(i, y + .02, .012)], R + "vault_joint", (math.cos(m), 0, -math.sin(m)))
            for s, to in ((-1, RIGHT), (1, LEFT)):                         # and its two upright sides
                x = cx + s * r0
                q = lambda a, b, c, d, o, mat: face(p, [(x - s * o, a, c), (x - s * o, b, c), (x - s * o, b, d), (x - s * o, a, d)], mat, to)
                q(FACE - .13, BACK, WATER - .2, sp, 0, R + "vault_a")
                k = max(2, round((sp - WATER) / .72))
                for j in range(1, k + 1):
                    z = WATER - .2 + (sp - WATER + .2) * j / k
                    q(FACE - .13, BACK, z - .018, z + .018, .012, R + "vault_joint")
                    for y in ((2.0, 3.5, 4.9) if j % 2 else (1.6, 2.8, 4.2)):
                        q(y - .02, y + .02, z - (sp - WATER + .2) / k, z, .012, R + "vault_joint")
                q(FACE - .10, BACK, WATER - .2, -.75, .008, V + "moss_c"); q(BACK - .16, BACK, -.6, sp, .02, R + "vault_rim")
    with S.part("vaults, that evening", sun=0, cast=0, line=0, only="water") as p:      # warm from behind, with an edge that is not straight
        for cx, r0, sp in ARCHES:
            n = 20
            for s, to in ((-1, RIGHT), (1, LEFT)):
                x = cx + s * (r0 - .03)
                for a, b, m in ((2.1, 3.2, "then_vault_c"), (3.2, 4.3, "then_vault_b"), (4.3, BACK, "then_vault")):
                    face(p, [(x, a + .35, WATER), (x, b, WATER), (x, b, sp), (x, a, sp)], R + m, to)
            for i in range(n):
                m = math.pi * (i + .5) / n
                at = lambda i, y: (cx - (r0 - .03) * math.cos(math.pi * i / n), y, sp + (r0 - .03) * math.sin(math.pi * i / n))
                for a, b, t in ((2.6, 3.7, "then_vault_c"), (3.7, 4.6, "then_vault_b"), (4.6, BACK, "then_vault")):
                    face(p, [at(i, a), at(i + 1, a), at(i + 1, b), at(i, b)], R + t, (math.cos(m), 0, -math.sin(m)))
    with S.part("back of the bridge", sun=0, cast=0, line=0) as p:         # it closes the piers behind, for the water looks round them
        for a, b in zip((None, *ARCHES), (*ARCHES, None)):
            x0, x1 = a[0] + a[1] if a else 17.6, b[0] - b[1] if b else 91.0
            face(p, [(x0, BACK, WATER - .2), (x1, BACK, WATER - .2), (x1, BACK, 7), (x0, BACK, 7)], R + "vault_c", (0, 1, 0))


def niches(S):
    """In every pier a small arched niche with a lamp of stone. In the air it is cold; in the water a flame burns in it."""
    for i, (a, b) in enumerate(PIERS):
        x, z0, w, h, y = (a + b) / 2, 1.42, .44, 1.45, FACE
        A = lambda o: [(x - w - o, z0 - o * .6), (x + w + o, z0 - o * .6)] + [(x + (w + o) * math.cos(t * math.pi / 8), z0 + h - w + (w + o) * math.sin(t * math.pi / 8)) for t in range(9)]
        with S.part(f"niche {i}", sun=0, cast=0) as p:
            p.extrude(A(.17), "xz", y - .10, y - .02, R + "ring_b", side=R + "ring_a", back=False)
            patch(p, A(0), y - .10, R + "vault_e", .012)
            patch(p, [(x - w - .17, z0 + .3), (x - w - .11, z0 + .3), (x - w - .11, z0 + h - w), (x - w - .17, z0 + h - w)], y - .10, R + "ring_hl", .012)
            p.box(x - w - .28, x + w + .28, y - .26, y, z0 - .24, z0, R + "ring_a", skip="k")
            patch(p, [(x - w - .26, z0 - .08), (x + w + .26, z0 - .08), (x + w + .26, z0 - .02), (x - w - .26, z0 - .02)], y - .26, R + "ring_hl")
            for c, d, e, f, m in ((-.20, .20, .02, .14, "block_b"), (-.08, .08, .14, .34, "block_c"), (-.22, .22, .34, .42, "block_b"), (-.17, .17, .42, .70, "block_c"), (-.27, .27, .70, .80, "block_b"), (-.12, .12, .80, .92, "block_a")):
                patch(p, [(x + c, z0 + e), (x + d, z0 + e), (x + d * .92, z0 + f), (x + c * .92, z0 + f)], y - .10, V + m, .03)
            patch(p, [(x - .09, z0 + .47), (x + .09, z0 + .47), (x + .09, z0 + .65), (x - .09, z0 + .65)], y - .10, V + "black", .04)
        with S.part(f"niche {i}, that evening", sun=0, cast=0, line=0, only="water") as p:
            patch(p, A(-.02), y - .10, R + "then_vault_b", .05)
            patch(p, [(q, z) for q, z in ((x - .30, z0), (x + .30, z0), (x + .30, z0 + .75), (x, z0 + 1.12), (x - .30, z0 + .75))], y - .10, R + "then_vault", .06)
            patch(p, [(x - .27, z0 + .30), (x + .27, z0 + .30), (x + .20, z0 + .72), (x + .27, z0 + .80), (x, z0 + .98), (x - .27, z0 + .80), (x - .20, z0 + .72)], y - .10, V + "then_dark", .07)
            patch(p, [(x - .12, z0 + .42), (x + .12, z0 + .42), (x + .12, z0 + .68), (x - .12, z0 + .68)], y - .10, V + "then_hot", .08)
        S.shine(x, y - .3, z0 + .55, 1.25, V + "then_lit", .42, only="water")


# ================================================================== what she runs over
def feet(S):
    """The feet of the piers, pointed like a boat against the river. Grey stone: the paler one is what she can stand on."""
    for k, (x0, x1) in enumerate(PIERS):
        m, r = (x0 + x1) / 2, random.Random(20 + k)
        P = [(x0, -.42), (m - .62, -1.72), (m + .62, -1.72), (x1, -.42)]
        with S.part(f"pier foot {k}", floor=1, sun=0) as p:
            p.rng = r
            L = [(x0, FACE + .05), *P, (x1, FACE + .05)]
            face(p, [(x, y, 0) for x, y in L], V + "joint", UP)
            for a, b, mat in ((x0, x0 + 1.36, "step"), (x0 + 1.36, m + .18, "step_b"), (m + .18, x1 - 1.18, "step"), (x1 - 1.18, x1, "step_b")):      # four long slabs, cut to the point
                front = lambda x: -.42 - 1.30 * min(1, min(x - x0, x1 - x) / ((x1 - x0) / 2 - .62))
                xs = sorted({a, b, *(q for q in (m - .62, m + .62) if a < q < b)})
                g = .025
                face(p, [(a + g, FACE, .006), *((min(max(x, a + g), b - g), front(x) + .01, .006) for x in xs), (b - g, FACE, .006)], V + mat, UP)
                u, w = r.uniform(a + .3, b - .3), r.uniform(-.6, .3)
                face(p, [(u + .2 * math.cos(t) * r.uniform(.7, 1.2), w + .16 * math.sin(t) * r.uniform(.7, 1.2), .010) for t in range(6)], V + "block_a", UP)
            for a, b in ((x0 + .3, x0 + 1.5), (x1 - 1.9, x1 - .4)):       # moss from the wall
                face(p, [(a, FACE, .014), (b, FACE, .014), *((b - (b - a) * (i + .5) / 5, FACE - r.uniform(.12, .5), .014) for i in range(5))], K.MOSS, UP)
        with S.part(f"pier foot {k}, sides", sun=0) as p:
            p.rng = r
            keep = p.move
            for (a, b), (c, d), n in zip(P, P[1:], ("left", "front", "right")):
                long, deg = math.hypot(c - a, d - b), math.degrees(math.atan2(d - b, c - a))
                p.move = K.frame(a, b, deg)
                K.stone(p, 0, long, WATER - .1, -.03, 0, .60, K.BLOCKS if n != "right" else (V + "block_c", V + "block_d", V + "block_c"), .16, long=1.3, fine=.5 if n != "right" else .2, r=r)
                patch(p, [(0, WATER - .1), (long, WATER - .1), (long, -1.36), (long * .7, -1.30), (long * .35, -1.40), (0, -1.34)], -.026, V + "bank_a", 0)
                mossy(p, 0, long, WATER - .1, -1.44 + r.uniform(0, .10), -.032, r, .8)
                patch(p, [(0, -.085), (long, -.085), (long, 0), (0, 0)], 0, V + "step_hl", .036)
            p.move = keep
            for x, to in ((x0, LEFT), (x1, RIGHT)):
                face(p, [(x, -.42, WATER - .1), (x, FACE, WATER - .1), (x, FACE, 0), (x, -.42, 0)], V + "block_d", to)


def stones(S):
    """Flat stones a finger over the water, between the feet of the piers: two rows, as at the other ford of the village. The moon lies on them under every arch."""
    for n, (x0, x1) in enumerate(((45.0, 53.0), (58.0, 66.0), (71.0, 81.0))):
        r = random.Random(90 + n)
        for i, (y0, y1) in enumerate(((-2.86, -1.30), (-1.02, .50))):
            k = round((x1 - x0) / 1.6)
            with S.part(f"stones {n}, {('front', 'back')[i]} row", floor=1 + i, sun=0) as p:
                for j in range(k):
                    a, b = x0 + (x1 - x0) * j / k + r.uniform(.05, .09), x0 + (x1 - x0) * (j + 1) / k - r.uniform(.05, .09)
                    c, u, v = [r.uniform(.10, .20) for _ in range(4)], y0 + r.uniform(-.06, .10), y1 + r.uniform(-.1, .04)
                    L = [(a + c[0], u), (b - c[1], u), (b, u + c[1]), (b, v - c[2]), (b - c[2], v), (a + c[3], v), (a, v - c[3]), (a, u + c[0])]
                    face(p, [(x, y, TOP) for x, y in L], V + ("ford_a", "ford_b", "ford_c", "ford_a")[(j * 3 + i) % 4], UP)
                    for (x, y), (s, t), to in ((L[7], L[0], (-1, -1, 0)), (L[0], L[1], FRONT), (L[1], L[2], (1, -1, 0)), (L[2], L[3], RIGHT), (L[6], L[7], LEFT)):
                        face(p, [(x, y, WATER - .04), (s, t, WATER - .04), (s, t, TOP), (x, y, TOP)], V + "ford_side", to)
                    e = TOP + .006
                    face(p, [(a + c[0], u + .012, e), (b - c[1], u + .012, e), (b - c[1] - .06, u + .09, e), ((a + b) / 2, u + r.uniform(.06, .11), e), (a + c[0] + .06, u + .09, e)], V + ("ford_hl", "ford_hl_b")[i], UP)
                    for _ in range(2):
                        x, y, q = r.uniform(a + .3, b - .3), r.uniform(u + .35, v - .3), r.uniform(.06, .14)
                        face(p, [(x + q * 1.4 * math.cos(m) * r.uniform(.7, 1.2), y + q * 1.6 * math.sin(m) * r.uniform(.7, 1.2), e) for m in range(6)], V + "ford_sh", UP)
                    if r.random() < .5:
                        s = r.uniform(a + .2, b - .7)
                        face(p, [(s, v - .01, e), (s + .55, v - .01, e), (s + .45, v - r.uniform(.15, .3), e), (s + .25, v - r.uniform(.1, .4), e), (s + .05, v - .2, e)], K.MOSS, UP)


def punts(S):
    """Two flat boats, moored side by side under the second arch and forgotten there: she runs over their decks (-1)."""
    for n, (a, b) in enumerate(((32.0, 36.0), (36.0, 40.0))):
        a, b = a + .03, b - .03
        with S.part(f"flat boat {n}, deck", floor=1, sun=0) as p:
            p.rng = random.Random(60 + n)
            planks(p, a, b, DECK, -1.15, .95, .16, .58)
        with S.part(f"flat boat {n}, hull", sun=0) as p:
            p.rng = random.Random(62 + n); p.see = FRONT
            y, z = -1.17, DECK
            patch(p, [(a, z), (a + .10, z - .28), (a + .34, WATER - .1), (b - .34, WATER - .1), (b - .10, z - .28), (b, z)], y, V + "boat", 0)
            patch(p, [(a, z), (a + .10, z - .28), (b - .10, z - .28), (b, z)], y, V + "boat_b", .02)
            patch(p, [(a, z - .06), (b, z - .06), (b, z), (a, z)], y, V + "boat_hl", .03)
            K.grain(p, lambda u, o: (a + .4 + u, y - .025, z - .27 + o), b - a - .8, .2, 1.2)
            p.wire([(a + .3, y - .012, z - .52), (b - .3, y - .012, z - .52)], .6)
            for x, to in ((a, LEFT), (b, RIGHT)):
                s = to[0]
                face(p, [(x, y, z), (x, .95, z), (x - s * .10, .95, z - .28), (x - s * .10, y, z - .28)], V + "boat_b", to)
                face(p, [(x - s * .10, y, z - .28), (x - s * .10, .95, z - .28), (x - s * .34, .95, WATER - .1), (x - s * .34, y, WATER - .1)], V + "boat", to)
            for u in (a + .9, b - .9):                                     # ribs
                patch(p, [(u - .07, z - .02), (u + .07, z - .02), (u + .05, WATER - .1), (u - .05, WATER - .1)], y, V + "boat_b", .035)
    with S.part("mooring ring", sun=0, cast=0, line=0) as p:              # on the foot of the next pier
        for w, m in ((.17, "line"), (.135, "iron"), (.075, "line")):
            face(p, [(41.15 + w * math.cos(i * math.tau / 10), -1.13 - .5 * (.2 - w), -.52 + w * math.sin(i * math.tau / 10)) for i in range(10)], V + m)
    with S.part("rope between the boats", sun=0, cast=0, line=0) as p:
        for x0, x1, z0, sag in ((35.1, 36.9, DECK - .06, .22), (31.4, 32.9, -.55, .3), (39.2, 41.15, -.66, .42)):
            L = [(x0 + (x1 - x0) * i / 8, z0 - sag * math.sin(math.pi * i / 8)) for i in range(9)]
            for w, d, m in ((.10, 0, V + "line"), (.055, .01, V + "rope")):
                K.band(p, L, [w] * 9, -1.26 - d, m)


DECK = -1.0


# ================================================================== the timber over her head
def timbers(S):
    """The street stands on the stone and hangs over the river on both sides: struts from the wall, a long beam over them, and on it the joists."""
    for n, (x0, x1, z, a, b) in enumerate(((24.0, 41.0, 8.0, 24.0, 33.0), (41.0, 57.0, 9.0, 41.0, 57.0), (57.0, 81.9, 8.0, 65.0, 81.9))):
        with S.part(f"under the street {n}", sun=0, cast=0) as p:
            p.rng = random.Random(30 + n)
            under(p, x0, x1, z, EDGE + .2, 1.9)
            for y in (1.9, 3.3):                                           # behind the stone only where the street is level: under its slopes one would see them hang free over the water
                p.box(a + .05, b - .05, y, y + .26, z - .20, z - .02, BEAM_D, skip="kt", bottom=V + "under_a")
            face(p, [(x0, 1.9, z - .012), (x1, 1.9, z - .012), (x1, BACK + .4, z - .012), (x0, BACK + .4, z - .012)], V + "under_a", DOWN)
        with S.part(f"boards over the stone {n}", sun=0, cast=0) as p:
            p.rng = random.Random(36 + n)
            K.boards(p, x0, x1, CAP + .3, z - .05, FACE + .25, K.DARK_BOARDS, .9, much=.2)
        with S.part(f"struts {n}", sun=0, cast=0) as p:
            p.rng = random.Random(33 + n)
            k = round((x1 - x0) / 3.25)
            for i in range(k + 1):
                x = x0 + .25 + (x1 - x0 - (1.3 if n == 2 else .5)) * i / k      # the last one keeps clear of the tower
                beam(p, x - .17, x + .17, FACE - .30, FACE + .1, CAP + .34, z - .2, BEAM_B, much=.5, skip="kb")
                if x < 28.4:                                               # over the gallery of the loaders nothing hangs before her face
                    continue
                timber(p, (x, FACE - .20, z - 1.05), (x, EDGE + .45, z - .30), .24, BEAM, .2, see=(0, -1, -.6), much=.6)
                p.box(x - .13, x + .13, EDGE + .05, FACE, z - .42, z - .20, BEAM_D, skip="k", bottom=V + "under_a")
            beam(p, max(x0, 28.4), x1, EDGE + .28, EDGE + .56, z - .66, z - .40, BEAM, much=.4)


def lamps(S):
    """Two dull lanterns that nobody has taken in, and the moon on the stones under the arches."""
    lantern(S, "lantern at the arch, left", 43.35, .1, 5.05, 1.12)
    lantern(S, "lantern at the arch, right", 55.9, .1, 5.75, 1.25)
    with S.part("ropes of the lanterns", sun=0, cast=0, line=0) as p:
        for x, z in ((43.35, 5.05), (55.9, 5.75)):
            face(p, [(x - .025, .1, z), (x + .025, .1, z), (x + .025, .1, 8.6), (x - .025, .1, 8.6)], V + "line")
    with S.part("moonlight on the stones", sun=0, cast=0, line=0, floor=1) as p:
        for cx, w in ((49.0, 3.1), (62.0, 3.1), (75.6, 3.4)):
            face(p, [(cx - w * .8, .48, TOP + .012), (cx + w * .8, .48, TOP + .012), (cx + w, -2.8, TOP + .012), (cx - w, -2.8, TOP + .012)], V + "moonlight", UP)
