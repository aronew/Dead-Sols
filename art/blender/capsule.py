"""The teleporter: an upright capsule of two halves that slide apart under a beam of steel. This file has all its shapes, and the machine that
stands still, asleep. capsule_on.py is the same awake. capsule_left.py and capsule_right.py are the halves where they are when it is shut, drawn
behind her, and capsule_left_front.py and capsule_right_front.py the same halves for while she is inside: what is before her is drawn over her.

x = 0 is its middle, z = 0 the floor, y = 0 the line she runs on. The game puts the left half 0.66 to the left and the right one 0.66 to the
right when it is open, and draws a slab of light, 1.30 wide and from z 0.20 to 2.85, at y = 0 while it is shut. One sees that light only
through the slit in the middle and through the slots, so there is no other way through the shell.

Two things to know before changing it. All that lies before y = 0 is drawn just behind her (floor=2), pressed into a thin layer. What lies
between y 0 and 0.02 would stand before that layer, as a hair line across it: so nothing level goes through there, it stops at y = 0 and goes on
at GAP. And lines are drawn 0.12 nearer to the eye than they are: what has to hide a line stands at least 0.15 before it.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector

from capsule_shell import NONE, Shell
from parts import smooth
from place_kit import Place, bend, circle

GAP, EDGE, FREE = 0.022, 0.0215, 0.16                                    # behind y = 0: where things go on, and from where on a line is hidden by what is before it
SUN = (42, 45, 78)                                                       # the light on the enamel: from the right, from above, and so far round. The sun of every place stands there
SLIT, LIP, SKIN = 0.025, 0.080, 0.140                                    # beside the middle: the edge of the slit, where its bevel begins, where the enamel begins
BODY = Shell(0.85, 0.75, 0.12, 3.05, (0.42, 3.0), (0.78, 2.5))           # the enamel shell
HOLLOW = Shell(0.78, 0.68, 0.19, 2.98, (0.36, 3.0), (0.72, 2.5))         # the inside of it
CORE = Shell(0.74, 0.48, 0.17, 2.96, (0.36, 3.0), (0.72, 2.5))           # the back that stays where it is, and carries the light
FOOT, CROWN = BODY.reach(0.36)[0], BODY.reach(0.20)[1]                   # below and above that the shell is all but flat
SLOTS, SLOT_A = [(2.02, 2.077), (2.15, 2.207), (2.28, 2.337)], (18.0, 42.0)
FRAME = (SLOTS[0][0] - 0.09, SLOTS[-1][1] + 0.09)                          # the line round them, from and to
BAND, STRIPE = (0.62, 1.20), (1.265, 1.312)
SEAM = 2.62
BACK = 0.042                                                             # the hollow of a half begins at this depth
LOCK = (0.80, 1.02, 24.0)                                                # the plates that lock the halves: from and to this height, and so far round
RIBS = (0.80, 1.56)
PLATE = 0.085                                                            # how high the foot plate is
EN, TEAL, RED, STEEL, DARK, GLOW, PALE = "cap_cream", "cap_teal", "cap_red", "cap_steel", "cap_teal_b", "cap_core", "cap_edge"

# the two characters on the left half, in strokes in a square from 0 to 1
TEN = (((.04, .86), (.46, .86)), ((.25, .99), (.25, .01)), ((.09, .37), (.09, .70), (.41, .70), (.41, .37), (.09, .37)), ((.09, .535), (.41, .535)), ((.01, .20), (.49, .20)),
       ((.59, .86), (.93, .86)), ((.53, .57), (.99, .57)), ((.73, .57), (.61, .11), (.94, .16)), ((.82, .33), (.97, .02)))
SO = (((.09, .95), (.20, .80)), ((.03, .57), (.19, .57), (.19, .20)), ((.02, .02), (.19, .20), (.34, .07), (.56, .03), (.99, .03)),
      ((.49, .99), (.56, .84)), ((.88, .99), (.79, .84)), ((.41, .78), (.95, .78)), ((.35, .55), (.99, .55)), ((.67, .78), (.65, .47), (.38, .17)), ((.68, .50), (.97, .17)))


def quiet(p, ids, w=NONE):
    """The edges of a face get no line, or one of another weight."""
    ids = tuple(ids)
    p.wires += [(a, b, w) for a, b in zip(ids, ids[1:] + ids[:1])]
    return ids


def weigh(p, where, w=NONE):
    """All edges that lie in one place get a line of another weight, or none. where: the test for a point."""
    ok = [where(Vector(v)) for v in p.v]
    p.wires += [(a, b, w) for f in p.f for a, b in zip(f, f[1:] + f[:1]) if ok[a] and ok[b]]


# ================================================================== the halves
def colour(s):
    """What is where on the enamel of a half."""
    def paint(a, z):
        x = BODY.wide(a, z)
        if x < LIP or SLOT_A[0] < a < SLOT_A[1] and any(b < z < c for b, c in SLOTS):
            return None
        if x < SKIN or a < LOCK[2] and LOCK[0] < z < LOCK[1]:
            return STEEL
        dark = "_b" if BODY.lit(a, z, s, SUN) < 0 else ""
        return (TEAL if BAND[0] < z < BAND[1] else RED if STRIPE[0] < z < STRIPE[1] else EN) + dark
    return paint


def frame(a0, a1, z0, z1, ra=6.0):
    """A line in the shape of a box with round corners, drawn on the shell. ra: how far round a corner goes, in degrees."""
    r = 0.80 * math.radians(ra)
    corner = lambda a, z, t0: [(a + ra * math.cos(math.radians(t)), z + r * math.sin(math.radians(t))) for t in range(t0, t0 + 91, 30)]
    run = corner(a1 - ra, z1 - r, 0) + BODY.level(z1, a1 - ra, a0 + ra)[1:-1] + corner(a0 + ra, z1 - r, 90)
    run += corner(a0 + ra, z0 + r, 180) + BODY.level(z0, a0 + ra, a1 - ra)[1:-1] + corner(a1 - ra, z0 + r, 270)
    return run + run[:1]


def enamel(p, s):
    side = BODY.side
    def edge(y, up):
        """The edge behind, where it is y deep, below or above."""
        x, y = LIP / BODY.A, y / BODY.B
        return 180 - math.degrees(math.atan2(x, y)), BODY.reach(BODY.A * math.hypot(x, y))[up]
    ends = [BODY.reach(x) for x in (LIP, SKIN)]
    behind = [(90, ends[0][0])] + [edge(y, 0) for y in (EDGE, 0.05, 0.09, FREE, 0.235)] + BODY.upright(LIP, FOOT, CROWN, back=True) + [edge(y, 1) for y in (0.09, 0.05, EDGE)] + [(90, ends[0][1])]
    lines = [(BODY.upright(LIP, FOOT, CROWN, tips=True), 0), (behind, 0), (BODY.upright(SKIN, FOOT, CROWN, tips=True), 0.65)]
    up = BODY.upright(SKIN, FOOT, CROWN, back=True, tips=True)
    top = next(i for i, (a, z) in enumerate(up) if z > SEAM)
    lines += [(up[:top + 1], 0), (up[top:], 0.65)]
    lines += [([(90, z) for z in (ends[0][0], ends[1][0], *BODY.heights(FOOT, CROWN, 0.085), ends[1][1], ends[0][1])], 0)]         # y = 0: art/ink cuts everything there
    lines += [(BODY.level(z, side(SKIN, z), 180 - side(SKIN, z)), w) for z, w in ((BAND[0], 0.65), (BAND[1], 0.65), (STRIPE[0], 0), (STRIPE[1], 0), (SEAM, 0.6))]
    lines += [(BODY.edge_of_light(s, SUN, SKIN, (SEAM, FRAME[1], *SLOTS[2])), 0)]
    for b, c in SLOTS:
        lines.append(([*BODY.level(b, *SLOT_A), *BODY.level(c, *SLOT_A[::-1]), (SLOT_A[0], b)], 0.65))
    b, c, a = LOCK
    lines.append(([(side(SKIN, b), b), (12, b), (18, b), (a - 3, b), (a, b + 0.04), (a, c - 0.04), (a - 3, c), (18, c), (12, c), (side(SKIN, c), c)], 0.7))
    lines.append((frame(SLOT_A[0] - 6, SLOT_A[1] + 6, *FRAME), 0.6))
    where = BODY.weave(p, s, lines, colour(s), 0, 180, FOOT, CROWN)
    weigh(p, lambda v: 0.20 < v.y < 0.47 and 0.26 < s * v.x < 0.57 and v.z > SEAM)          # the hanger stands here: no outline of the head through it
    for b, c in SLOTS:                                                       # the edges of the slots, so that one sees how thick the shell is
        q = [*BODY.level(b, *SLOT_A), *BODY.level(c, *SLOT_A[::-1])]
        o, i = [BODY.at(a, z, s) for a, z in q], [BODY.at(a, z, s, 0.04) for a, z in q]
        for k in range(len(q)):
            j = (k + 1) % len(q)
            f = quiet(p, p.pts((o[k], o[j], i[j], i[k])))
            p.face(f[::-1] if s < 0 else f, STEEL)
    for a, z, m in [(a, z, DARK) for a in (15.0, 21.0) for z in (LOCK[0] + 0.045, LOCK[1] - 0.045)] + \
                   [(a, z, STEEL) for a in (SLOT_A[0] - 2.6, SLOT_A[1] + 2.6) for z in (SLOTS[0][0] - 0.052, SLOTS[-1][1] + 0.052)]:
        i = quiet(p, p.pts([BODY.at(a + 1.15 * math.cos(math.tau * k / 8), z + 0.016 * math.sin(math.tau * k / 8), s, -0.004) for k in range(8)]))      # bolts
        p.face(i if s > 0 else i[::-1], m)
    return where


def lip(p, s, where):
    """The steel edges that meet in the middle: a bevel all the way round, down to the slit, and from there on, dark, into the hollow."""
    ring = [(i, a, z) for i, (a, z) in where.items() if abs(BODY.wide(a, z) - LIP) < 3e-4]
    ring.sort(key=lambda q: math.atan2(q[2] - 1.6, -BODY.B * BODY.f(q[2]) * math.cos(math.radians(q[1]))))

    def under(x, deep):
        q = []
        for i, a, z in ring:
            n = BODY.out(a, z)
            v = Vector((0, n.y, n.z)).normalized() * deep
            q.append((s * x, p.v[i][1] - v.y, p.v[i][2] - v.z))
        return p.pts(q)
    j, m, n = under(SLIT, 0.055), under(0.045, 0.095), len(ring)
    for k in range(n):
        l = (k + 1) % n
        o, i = (ring[k][0], ring[l][0]), (j[k], j[l])
        y0, y1 = sorted(p.v[q][1] for q in o)
        if y0 < 1e-4 and y1 > 1e-4:                                          # the first bit behind y = 0 stays open
            up = p.v[o[0]][2] > 1.6
            q, r = (o[0], i[0]) if p.v[o[0]][1] > 1e-4 else (o[1], i[1])
            f = p.pts([Vector(p.v[v]) + Vector((x, 0.001, 0)) for v, x in ((q, 0), (r, 0), (r, s * 0.03), (q, s * 0.03))])                           # what one sees through that crack
            p.face(quiet(p, f if (s > 0) == up else f[::-1]), STEEL if up else DARK)
            # art/ink leaves these pieces out, they are too small, but it knows from them where the bevel turns away
            a, b = [[Vector(p.v[v]) for v in e] for e in (o, i)]
            cuts = [(o[0], i[0])] + [p.pts([e[0].lerp(e[1], c / 6) for e in (a, b)]) for c in range(1, 6)] + [(o[1], i[1])]
            for u, v in zip(cuts, cuts[1:]):
                f = (u[0], v[0], v[1], u[1])
                p.face(f if s < 0 else f[::-1], STEEL, True)
                p.wires += [(u[0], v[0], NONE), (u[1], v[1], NONE), (u[0], u[1], 0.6), (v[0], v[1], 0.6)]
            p.wires += [(*o, 0.65 if up else NONE)]
            continue
        out, deep = NONE if y1 > -0.36 and p.v[o[0]][2] < 0.21 else 0.65, NONE if -0.001 < y0 < FREE - 0.001 else 0.9      # no line where it would show through what is before it
        for f, mat, soft in (((*o, *i[::-1]), STEEL, True), ((*i, m[l], m[k]), DARK, False)):
            p.face(f if s < 0 else f[::-1], mat, soft)
        p.wires += [(*o, out), (*i, deep), (m[k], m[l], NONE)]
        for c in (0, 1):
            d = (k, l)[c]
            p.wires += [(o[c], i[c], 0.6), (i[c], m[d], NONE)]


def section(sh, y):
    """How wide a shell is at that height, where it is y deep."""
    return lambda z: sh.A * math.sqrt(max(0.0, sh.f(z) ** 2 - (y / sh.B) ** 2)) if sh.low < z < sh.high else 0.0


def inside(p, s):
    """What one sees of a half when it stands open: a dark hollow with two ribs."""
    lo, hi, back = HOLLOW.reach(0.42)[0], HOLLOW.reach(0.20)[1], 0.04
    low, high = 0.30, 2.90                                                   # below and above that one sees it before y = 0, too
    near, far = lambda z: HOLLOW.side(back, z), lambda z: 180 - HOLLOW.side(back, z)
    behind = lambda z: 90 + math.degrees(math.asin(BACK / (HOLLOW.B * HOLLOW.f(z))))
    paint = lambda a, z: DARK if (60 if low < z < high else near(z)) < a < 90 or behind(z) < a < far(z) else None
    zs = HOLLOW.heights(lo, hi)
    lines = [([(90, z) for z in zs], 0), ([(behind(z), z) for z in zs], 0), (HOLLOW.upright(back, lo, hi, back=True), 0), ([(60, z) for z in HOLLOW.heights(low, high)], 0)]
    for z0, z1, e in ((lo, low, lo), (high, hi, hi)):
        z = z0 + z1 - e
        lines += [(HOLLOW.upright(back, z0, z1), 0), ([(near(z), z), *[(a, z) for a in range(12, 61, 12)]], 0)]
        lines += [([(near(e), e), *[(a, e) for a in range(12, 91, 12) if a > near(e) + 6], (90, e)], 0), ([(behind(e), e), *[(a, e) for a in range(108, 165, 12) if a > behind(e) + 6], (far(e), e)], 0)]
    HOLLOW.weave(p, s, lines, paint, 0, 180, lo, hi, hollow=True, columns=(66, 180))
    for z, up in ((lo, 1), (hi, 0)):
        for a, b, y in ((near(z), 90, 0.0), (behind(z), far(z), BACK)):
            i = quiet(p, p.pts([HOLLOW.at(a + (b - a) * k / 8, z, s) for k in range(9)] + [(s * back, y, z)]))
            p.face(i if (s > 0) == bool(up) else i[::-1], DARK)
    # how thick the shell is, at that depth: it closes every view between the front and the hollow
    out, in_ = section(BODY, BACK), section(HOLLOW, BACK)
    zb, zt = BODY.reach(LIP)
    rows = []
    for wide, low, high in ((lambda z: in_(z) - 0.004, lo + 0.004, hi - 0.004), (lambda z: out(z) - 0.008, BODY.low + 0.012, BODY.high - 0.012)):
        row = []
        for t in range(31):
            t = math.radians(-89 + 178 * t / 30)
            c, n = math.cos(t), math.sin(t)
            u, v = 0.0, 2.0
            for _ in range(40):
                r = (u + v) / 2
                z = 1.585 + r * n
                bevel = zb + LIP + 0.006 - r * c < z < zt - LIP - 0.006 + r * c
                u, v = (r, v) if low < z < high and r * c < wide(z) and bevel else (u, r)
            row.append((s * max(SLIT, u * c), BACK, 1.585 + u * n))
        rows.append(p.pts(row))
    A, B = rows
    for k in range(len(A) - 1):
        f = quiet(p, [A[k], B[k], B[k + 1], A[k + 1]])
        p.face(f if s > 0 else f[::-1], DARK)
    for z in RIBS:
        a = [104 + 70 * i / 9 for i in range(10)]
        ids = [p.pts([HOLLOW.at(t, z + h, s, d) for t in a]) for h, d in ((0, 0), (0, 0.055), (0.10, 0.055), (0.10, 0))]
        for A, B in zip(ids, ids[1:]):
            for k in range(9):
                f = (A[k], A[k + 1], B[k + 1], B[k])
                p.face(f if s < 0 else f[::-1], STEEL, True)


def holds(p, s):
    """A half hangs from the beam on a block whose foot follows the round head."""
    on = lambda x, y: BODY.reach(BODY.A * math.hypot(x / BODY.A, y / BODY.B))[1]
    xs = (0.28, 0.37, 0.46, 0.55)
    f, k = [p.pts([(s * x, y, on(x, y)) for x in xs] + [(s * x, y, 3.125) for x in xs[::-1]]) for y in (0.20, 0.44)]
    p.face(f if s > 0 else f[::-1], STEEL)
    for a, b in ((3, 4), (7, 0)):
        q = (f[a], k[a], k[b], f[b])
        p.face(q if s > 0 else q[::-1], STEEL)
        p.wires += [(f[c], k[c], 0.65 if c in (0, 3) else NONE) for c in (a, b)]
    p.wires += [(f[a], f[a + 1], 0.65 if a < 3 else NONE) for a in (0, 1, 2, 4, 5, 6)]


def slide(p, s):
    """And it runs on the plate on a flat dark shoe, half an ellipse. Its upper edge follows the shell."""
    w, d, foot, n = 0.54, 0.38, PLATE + 0.002, 9
    top = lambda x, y: BODY.reach(BODY.A * math.hypot(x / BODY.A, y / BODY.B))[0] + (0.02 if y <= 0 or y > GAP + 0.01 or x == 0 else -0.012)

    def wall(q, hide=()):
        i, j = p.pts([(x, y, foot) for x, y in q]), p.pts([(x, y, top(x, y)) for x, y in q])
        for k in range(len(q) - 1):
            p.face((i[k], i[k + 1], j[k + 1], j[k]), DARK)
            p.wires += [(i[k], i[k + 1], NONE), (j[k], j[k + 1], NONE)]
        p.wires += [(i[k], j[k], NONE) for k in (0, -1)]
        return i, j
    for way in (-1, 1):                                                      # before y = 0, and behind it
        t = sorted([math.pi / 2 * k / n for k in range(n + 1)] + ([math.asin((GAP + 0.001) / d), math.asin((GAP + 0.012) / d)] if way > 0 else []))
        run = [(s * w * math.cos(a), way * d * math.sin(a) + (1e-6 if way > 0 else 0)) for a in t]                        # from the side to the middle
        i, j = wall(run if s * way > 0 else run[::-1])
        if way < 0:
            p.wires += [(a, b, 0.7) for a, b in zip(i, i[1:])] + [(i[k], j[k], 0.7) for k in ((-1,) if s * way > 0 else (0,))]
        y0 = 0.0 if way < 0 else GAP
        end = [(0, way * d + (y0 - way * d) * k / 6) for k in range(7)]      # where it ends in the middle, and over that up to the bevel
        i, j = wall(end if s * way > 0 else end[::-1])
        q = p.pts([(s * 0.065, p.v[k][1], p.v[k][2]) for k in j])
        for k in range(6):
            f = (j[k], j[k + 1], q[k + 1], q[k])
            p.face(quiet(p, f), DARK)
    i = quiet(p, p.pts([(0, GAP, foot), (s * 0.03, GAP, foot), (s * 0.03, GAP, 0.14), (0, GAP, 0.14)]))              # behind the crack between the two
    p.face(i if s > 0 else i[::-1], DARK)


def writing(p):
    """転送, "sent on", small on the left half."""
    k, w, x = 0.20, 0.10, -0.335
    for i, c in enumerate((TEN, SO)):
        for q in c:
            for n, (a, b) in enumerate(zip(q, q[1:])):                       # every stroke is a few straight bars, and they overlap at its corners
                a, b = Vector(a), Vector(b)
                u = (b - a).normalized() * w / 2
                v = Vector((-u.y, u.x))
                a, b = a - u * (n > 0 or q[0] == q[-1]), b + u * (n < len(q) - 2 or q[0] == q[-1])
                flat = [(x + (h.x - 0.5) * k, 1.82 - k * (1 - h.y) - i * k * 1.18) for h in (a - v, b - v, b + v, a + v)]
                p.face(p.pts([BODY.at(BODY.side(-g, z), z, -1, -0.006) for g, z in flat]), DARK)


def half(name, s, front):
    S = Place(name, seed=31, palette="station")
    how = dict(sun=0, cast=0, floor=0 if front else 2)
    with S.part("shell", **how) as p:
        lip(p, s, enamel(p, s))
    with S.part("inside", **how) as p:
        inside(p, s)
    with S.part("hanger and slide", **how) as p:
        holds(p, s)
        slide(p, s)
    if s < 0:
        with S.part("writing", line=0, reads=1, **how) as p:
            writing(p)
    S.save()


# ================================================================== the machine that stands still
TRACK, END, OUT = 0.30, 1.46, 1.55                                       # half as deep as the track is, so far out it goes, and with its buffers
RIM = {True: [(1.20, 0.0), (1.20, 0.045), (1.13, PLATE)], False: [(1.17, 0.0), (1.17, 0.045), (1.17, PLATE)]}             # the edge of the plate, in front with a bevel, and behind: how far from the middle, how high
RING = (0.84, 0.87, 1.00, 1.03)                                          # the ring in it: dark, light, dark


def deep(y):
    """The back half of the plate is a little flatter than round, so that it stays clear of a wall."""
    return y if y < TRACK else TRACK + (y - TRACK) * 0.87


def buffer(p, s):
    """The end of the track: a block on its front half. On the back half there is none: its lines would show through the open shell."""
    a, b, d, h = s * END, s * OUT, 0.002, 0.18
    for q, ws in (([(a, -TRACK, 0), (b, -TRACK, 0), (b, -TRACK, h), (a, -TRACK, h)], (1, 1, 1, 1)),
                  ([(a, -TRACK, h), (b, -TRACK, h), (b, -d, h), (a, -d, h)], (1, 1, 1, 1)),
                  ([(b, -TRACK, 0), (b, -d, 0), (b, -d, h), (b, -TRACK, h)], (1, 1, 1, 1)),
                  ([(a, -d, PLATE), (a, -TRACK, PLATE), (a, -TRACK, h), (a, -d, h)], (0.8, 1, 1, NONE))):
        i = p.pts(q)
        p.face(i if s > 0 else i[::-1], STEEL)
        p.wires += [(i[k], i[(k + 1) % 4], w) for k, w in enumerate(ws)]


def foot(S, awake):
    """A flat round plate with a ring of light in it, and across it the track on which the halves run. All in one level, so that no two faces fight."""
    n, ring = 26, GLOW if awake else TEAL
    with S.part("foot plate", sun=0, cast=0, floor=2) as p:
        for front in (True, False):
            def row(r, z):
                t = math.degrees(math.asin(TRACK / r))                       # in front the first and the last step are long: else one small facet at the left end is dark
                turn = [180 + t, *[210 + 120 * k / (n - 2) for k in range(n - 1)], 360 - t] if front else [t + (180 - 2 * t) * k / n for k in range(n + 1)]
                return p.pts([(r * math.cos(math.radians(a)), deep(r * math.sin(math.radians(a))), z) for a in turn])
            side, edge, top = (row(*q) for q in RIM[front])
            rows = [side, edge, top] + [row(r, PLATE) for r in RING[::-1]]
            for A, B, m, soft in zip(rows, rows[1:], (STEEL, STEEL, STEEL, DARK, ring, DARK), (True, False, False, False, False, False)):
                for k in range(n):
                    p.face((A[k], A[k + 1], B[k + 1], B[k]), m, soft)
                p.wires += [(A[0], B[0], NONE), (A[n], B[n], NONE)]
            p.face(rows[-1], STEEL)
            for A, w in ((side, 1.0 if front else 0.6), (edge, NONE), (top, 0.75 if front else 1.0)):
                p.wires += [(A[k], A[k + 1], w) for k in range(n)]
            p.wires.append((rows[-1][0], rows[-1][-1], NONE))
            w = -1 if front else 1
            long = END if front else OUT
            for y0, y1, m in ((0.0 if front else GAP, 0.15, STEEL), (0.15, 0.21, DARK), (0.21, TRACK, STEEL)):          # the track, with a groove
                y0, y1 = sorted((w * y0, w * y1))
                i = quiet(p, p.pts([(-long, y0, PLATE), (long, y0, PLATE), (long, y1, PLATE), (-long, y1, PLATE)]))
                p.face(i, m)
                if y0 > 0.1:                                                 # its ends, but not where a line would show through the buffer
                    p.wires += [(i[1], i[2], 0.68), (i[3], i[0], 0.68)]
            for s in (-1, 1):                                                # its edge where it stands out beyond the plate
                a, b, c = [(math.sqrt(r * r - TRACK ** 2), z) for r, z in RIM[front]]
                i = p.pts([(s * x, w * TRACK, z) for x, z in (a, (long, 0), (long, PLATE), c, b)])
                if front:
                    p.face(i if s > 0 else i[::-1], STEEL)
                    p.wires += [(i[a], i[(a + 1) % 5], v) for a, v in enumerate((1.0, NONE, 1.0, NONE, NONE))]
                else:
                    p.wires.append((i[2], i[3], 0.68))
                    j = p.pts([(s * OUT, GAP, 0), (s * OUT, GAP, PLATE)])
                    p.face((j[0], i[1], i[2], j[1]) if s > 0 else (j[1], i[2], i[1], j[0]), STEEL)
                    p.wires += [(j[0], i[1], 0.68), (i[2], j[1], 0.68), (j[0], j[1], NONE), (i[1], i[2], 0.68)]
        i = quiet(p, p.pts([(-OUT, GAP, PLATE - 0.02), (OUT, GAP, PLATE - 0.02), (OUT, GAP, PLATE), (-OUT, GAP, PLATE)]))
        p.face(i, STEEL)
        for s in (-1, 1):
            buffer(p, s)
        i = p.pts([(-1.56, 0.0004, -0.002), (1.56, 0.0004, -0.002), (1.56, 0.0004, 0.007), (-1.56, 0.0004, 0.007)])      # the floor of the room has a hair line there, too: over it
        p.face(quiet(p, i), STEEL)


MID, OVAL = 0.615, 0.78                                                  # the cap: how deep its middle lies, and how much less deep than wide it is


def gantry(S, awake):
    with S.part("mast", sun=0, cast=0) as p:
        z = 3.325                                                            # up to the cap, behind the beam
        p.extrude([(-0.20, 0), (0.20, 0), (0.20, 2.45), (0.62, 3.13), (0.40, z), (-0.40, z), (-0.62, 3.13), (-0.20, 2.45)], "xz", 0.86, 1.03, STEEL)
        weigh(p, lambda v: v.z > z - 1e-6)
    with S.part("beam", sun=0, cast=0) as p:
        z = 3.13
        up = smooth([(1.55, z + 0.30), (1.10, z + 0.215), (0.50, z + 0.20), (0.0, z + 0.20)], 5)
        q = up + [(-a, b) for a, b in up[-2::-1]] + [(-1.46, z), (1.46, z)]
        p.extrude(q, "xz", 0.18, 0.46, STEEL)
        weigh(p, lambda v: v.y > 0.45 and v.z > z + 0.1 and abs(v.x) < 0.501)      # under the cap
        p.box(-1.36, 1.36, 0.17, 0.18, z + 0.045, z + 0.10, DARK, skip="k")                                          # a lamp in a groove
        if awake:
            p.poly([(-1.345, 0.164, z + 0.056), (1.345, 0.164, z + 0.056), (1.345, 0.164, z + 0.089), (-1.345, 0.164, z + 0.089)], PALE)
    with S.part("cap", sun=0, cast=0) as p:
        n = 28                                                               # radius, height, weight of the line there
        prof = [(0.54, 3.335, 1.0), (0.54, 3.415, 1.0), (0.44, 3.43, NONE), (0.44, 3.495, NONE), (0.50, 3.51, 1.0), (0.50, 3.655, 1.0), (0.30, 3.70, 0.8), (0.30, 3.75, 1.0)]
        rows = [p.pts([(r * math.cos(math.tau * k / n), MID + r * OVAL * math.sin(math.tau * k / n), z) for k in range(n)]) for r, z, _ in prof]
        for A, B, m in zip(rows, rows[1:], (STEEL, STEEL, GLOW if awake else DARK, STEEL, STEEL, STEEL, STEEL)):
            for k in range(n):
                p.face((A[k], A[(k + 1) % n], B[(k + 1) % n], B[k]), m, True)
        p.face(rows[-1], STEEL)
        for A, (_, _, w) in zip(rows, prof):
            p.wires += [(A[k], A[(k + 1) % n], w) for k in range(n)]
        weigh(p, lambda v: v.y > MID and abs(v.z - 3.70) < 1e-6)             # behind the top


def hoses(S):
    n = 15

    def tube(p, path, r, w0, w1):
        """w0, w1: the lines at its ends. An end that is stuck in something gets none: it would show through."""
        i = len(p.v)
        p.tube(path, r, STEEL, n)
        for a, w in ((i, w0), (len(p.v) - n, w1)):
            p.wires += [(a + k, a + (k + 1) % n, w) for k in range(n)]
    with S.part("hoses", sun=0, cast=0) as p:
        for x, r, t in ((-1.02, 0.058, -20), (-1.20, 0.045, 30), (1.08, 0.058, 0)):
            s, t = math.copysign(1, x), math.radians(t)
            foot = Vector((s * 0.485 * math.cos(t), MID + OVAL * 0.485 * math.sin(t), 3.5825))
            path = bend([foot, (x, 0.75, 3.68), (x + s * 0.05, 0.95, 2.2), (x - s * 0.02, 0.95, 0.0)], 0.34, 6)
            top, low = path[-2:]
            at = lambda z: low.lerp(top, z / top.z)
            d = (path[1] - foot).normalized()
            neck, i = foot + d * 0.11, len(p.v)
            tube(p, [foot, neck], r * 1.25, NONE, 0.8)
            for k in range(n):                                               # it begins where the drum of the cap ends, all the way round
                v = Vector(p.v[i + k])
                u, w = 0.0, 0.2
                for _ in range(30):
                    m = (u + w) / 2
                    q = v - d * 0.06 + d * m
                    u, w = (m, w) if math.hypot(q.x, (q.y - MID) / OVAL) < 0.498 else (u, m)
                p.v[i + k] = tuple(v + d * (u - 0.06))
            tube(p, [neck, *path[1:-1]], r, NONE, NONE)
            tube(p, [top, at(top.z - 0.10)], r * 1.35, 0.8, 0.8)
            tube(p, [at(top.z - 0.10), at(0.22)], r, NONE, NONE)
            tube(p, [at(0.22), low], r * 1.4, 0.8, NONE)


# ------------------------------------------------------------------ the light
FACE = 0.165                                                             # where the back that stays ends: a flat cut at this depth
FIELDS = [Shell(CORE.A - k, CORE.B, CORE.low + k, CORE.high - k, (CORE.foot[0] - k * 0.5, 3.0), (CORE.head[0] - k * 0.6, 2.5)) for k in (0.07, 0.205)]


def cut(sh, y):
    """The line on the back of a shell where it is y deep, from the lower end up to the upper one."""
    a = 180 - math.degrees(math.acos(y / sh.B))
    n = 5
    tip = lambda i: [(180 - (180 - a - 14) * k / n, sh.reach(sh.A * y / sh.B / math.cos(math.radians((180 - a - 14) * k / n)))[i]) for k in range(n + 1)]
    lo, hi = tip(0), tip(1)
    mid = [(180 - math.degrees(math.acos(min(1.0, y / (sh.B * sh.f(z))))), z) for z in sh.heights(lo[-1][1], hi[-1][1], 0.10)[1:-1]]
    return lo + mid + hi[::-1]


def light(S, awake):
    """The back that stays: a hollow as tall as the shell. Awake it is one field of light."""
    rim = cut(CORE, FACE)
    lo, hi = rim[0][1], rim[-1][1]

    def paint(a, z):
        if a < 91 or -CORE.B * CORE.f(z) * math.cos(math.radians(a)) < FACE:
            return None
        x = CORE.wide(a, z)
        for sh, on in ((FIELDS[1], GLOW), (FIELDS[0], PALE)):
            if sh.low < z < sh.high and x < sh.A * sh.f(z):
                return on if awake else DARK
        return STEEL

    def outline(sh):
        run = []
        for z in sh.heights(sh.low, sh.high, 0.07):
            x = sh.A * sh.f(z)
            if x < CORE.A * CORE.f(z):
                run.append((180 - CORE.side(x, z), z))
        return run
    for s in (-1, 1):
        with S.part(f"hollow {s}", sun=0, cast=0) as p:
            ends = [z for sh in FIELDS for z in (sh.low, sh.high)]
            mid = sorted([z for z in CORE.heights(lo, hi) if all(abs(z - e) > 0.045 for e in ends)] + ends)
            lines = [(rim, 0), ([(180, z) for z in mid], 0)] + [(outline(sh), w) for sh, w in zip(FIELDS, (0.65, 0 if awake else 0.65))]
            CORE.weave(p, s, lines, paint, 90, 180, lo, hi, hollow=True, columns=(144, 180))
            a = [CORE.at(*q, s) for q in rim]                                # and a flat steel rim, so that its outline is there from every side
            b = []
            for k, q in enumerate(a):
                t = a[min(k + 1, len(a) - 1)] - a[max(k - 1, 0)]
                out = Vector((s * abs(t.z), 0, -abs(t.x) if k < len(a) / 2 else abs(t.x))).normalized() if 0 < k < len(a) - 1 else Vector((0, 0, 1 if k else -1))
                b.append(q + out * 0.024)
            a, b = p.pts(a), p.pts(b)
            for k in range(len(a) - 1):
                f = (a[k], b[k], b[k + 1], a[k + 1])
                p.face(quiet(p, f if s > 0 else f[::-1]), STEEL)
                p.wires.append((b[k], b[k + 1], 0.9))
    with S.part("what it stands on", sun=0, cast=0) as p:                    # its upper edge follows the hollow
        y = FACE + 0.02
        xs = [0.56 * k / 7 for k in range(-7, 8)]
        up = p.pts([(x, y, CORE.reach(CORE.A * math.hypot(x / CORE.A, y / CORE.B))[0]) for x in xs])
        lo_ = p.pts([(x, y, PLATE) for x in xs])
        ends = p.pts([(x, y, p.v[u][2] - 0.07) for x, u in ((xs[0], up[0]), (xs[-1], up[-1]))])                         # the line at its corner ends here, below the rim
        for k in range(14):
            p.face((lo_[k], lo_[k + 1], *((ends[1],) if k == 13 else ()), up[k + 1], up[k], *((ends[0],) if k == 0 else ())), STEEL)
            p.wires += [(up[k], up[k + 1], NONE), (lo_[k], lo_[k + 1], 0.8)]
        for s, k, c in ((-1, 0, ends[0]), (1, 14, ends[1])):
            b = p.pts([(s * 0.56, 0.44, PLATE), (s * 0.56, 0.44, p.v[up[k]][2])])
            f = (lo_[k], b[0], b[1], up[k], c)
            p.face(f if s > 0 else f[::-1], STEEL)
            p.wires += [(b[0], b[1], NONE), (up[k], b[1], NONE), (up[k], c, NONE)]


def strip(p, z, h, x, before, mat):
    """A level strip that lies on the field of light, x to both sides of its middle."""
    A, B, n = CORE.A - before, CORE.B - before, 14
    a = math.asin(x / A)
    q = [(A * math.sin(t), B * math.cos(t)) for t in (-a + 2 * a * k / n for k in range(n + 1))]
    for (x0, y0), (x1, y1) in zip(q, q[1:]):
        p.poly([(x0, y0, z), (x1, y1, z), (x1, y1, z + h), (x0, y0, z + h)], mat)


def shine(S):
    """What is there only while it is awake: a pale wave that climbs the field again and again, and light on the floor. The wave lies close on
    the field, so it comes out where the foot of the field turns round, and goes in at the last fine line, where its head does."""
    x, before = FIELDS[1].A + 0.004, 0.012
    out = CORE.high - CORE.head[0] * (1 - (1 - (1 - before / CORE.B) ** CORE.head[1]) ** (1 / CORE.head[1]))
    with S.part("fine lines", sun=0, cast=0, line=0) as p:
        for k in range(10):
            strip(p, out - 0.012 - 0.2 * k, 0.012, x, 0.02, PALE)
        strip(p, 0.45, 2.1, FIELDS[1].A - 0.03, -0.012, GLOW)                # behind the field, so that no dark dot shows between its small faces
    with S.part("wave", sun=0, cast=0, line=0, goes=(0, out + 0.10, 5.0, 0.8)) as p:
        for z, h in ((0.03, 0.12), (-0.03, 0.03), (-0.08, 0.015)):
            strip(p, z, h, x, before, PALE)
    with S.part("light on the floor", sun=0, cast=0, line=0) as p:
        n = 60
        for r in (1.56, 1.90):
            for k in range(n):
                q = []
                for t, out in ((k, 0), (k, 1), (k + 1, 1), (k + 1, 0)):
                    c, d = math.cos(math.tau * t / n), math.sin(math.tau * t / n)
                    near = max(1.203, min(1.56 / max(abs(c), 1e-9), 0.305 / max(abs(d), 1e-9)))       # it begins beyond the plate, the track and the buffers
                    w = max(near, r) if out else near
                    q.append((w * c, max(-1.46, deep(w * d)), 0.012))
                if (Vector(q[1]) - Vector(q[0])).length + (Vector(q[2]) - Vector(q[3])).length > 0.02:
                    p.poly(q, "cap_halo")


def machine(name, awake):
    S = Place(name, seed=30, palette="station")
    foot(S, awake)
    gantry(S, awake)
    hoses(S)
    light(S, awake)
    if awake:
        shine(S)
    S.save()


if __name__ == "__main__":
    machine("capsule", False)
