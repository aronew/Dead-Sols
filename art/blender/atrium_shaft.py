"""The shaft of light: the hollow middle of the tower, round, seven floors of offices behind glass round it, a glass roof, and at its foot a round pool with
the white floor she runs on going across it. Its middle is x 68; one leaps in from the garden terrace on the left (height 16) and leaves on the right.

One broad band of sun falls through the roof from the right. It is the same band for everything: plates nobody sees keep the sun off the rest of the walls
(shade), the glass of the offices gets a pale patch where it lies (sheen), and the air shows it (beams). In the turned room the sun still stands on the
right, so all three are there twice, for the room as it is drawn and for the turned one."""
import math
import random

from mathutils import Vector

import atrium_desk as desk
import atrium_parts as K
import atrium_people as P
from atrium_parts import C, F, N, arrow_sign, aside, flat, lamp, lift_arrows, lines, rect, up_arrow
from atrium_wings import FOOT, UNIT

X, Y0, RX, RY = 68.0, 2.2, 8.0, 9.4                                        # the middle of the round wall, where its half circle begins, and how wide and deep it is
RING = 1.75                                                                # how far the galleries stand out from it
FLOORS = range(1, 8)                                                       # a floor every four cells
SLAB = 0.55
POOL = (68.0, 4.7, 5.5, 3.3)                                               # the round water behind her: middle, and how wide and deep
SUN = 0.87                                                                 # so far to the left the sun goes for every cell it falls
BANDS = ((44.0, 49.5), (55.2, 58.3), (58.9, 62.6))                         # where it comes in: from, to, measured at height 0
LIT = {1: ((5, 5), (13, 14)), 2: ((12, 13),), 3: ((5, 5), (13, 15)), 4: ((13, 14),), 5: ((14, 15),), 6: ((5, 5), (12, 13))}      # lit rooms: floor, from bay, to bay, of eighteen. Bay 3 carries the number of the floor, and behind the feathers it stays dark


def on(a, rx, ry):
    a = math.radians(a)
    return (X + rx * math.cos(a), Y0 + ry * math.sin(a))


def skin(p, rows, mat, face, a0=0.0, a1=180.0, n=36, soft=True):
    """A round band. rows: (radius across, radius into the picture, height) from one edge to the other. face: "in" it looks to the middle, "up" or "down".
    mat: a colour, or a function of the angle."""
    A = [a0 + (a1 - a0) * i / n for i in range(n + 1)]
    grid = [p.pts([(*on(a, rx, ry), z) for a in A]) for rx, ry, z in rows]
    for u, v in zip(range(len(rows)), range(1, len(rows))):
        for i in range(n):
            q = [grid[u][i], grid[u][i + 1], grid[v][i + 1], grid[v][i]]
            m = mat((A[i] + A[i + 1]) / 2) if callable(mat) else mat
            if m:
                p.face(turned(p, q, face), m, soft)


def turned(p, q, face):
    a, b, c = (p.v[k] for k in q[:3])
    s, t = [b[k] - a[k] for k in range(3)], [c[k] - b[k] for k in range(3)]
    nx, ny, nz = s[1] * t[2] - s[2] * t[1], s[2] * t[0] - s[0] * t[2], s[0] * t[1] - s[1] * t[0]
    good = nz > 0 if face == "up" else nz < 0 if face == "down" else nx * (X - a[0]) + ny * (Y0 - a[1]) > 0
    return q if good else q[::-1]


def tag(p, a, out, q, mat):
    """A flat shape on the round wall: q in cells to the right of the angle a and up, so far off the wall."""
    x, y = on(a, RX - out, RY - out)
    u, w = on(a - 1, RX - out, RY - out)
    d = Vector((u - x, w - y)).normalized()
    p.face(turned(p, p.pts([(x + d.x * s, y + d.y * s, z) for s, z in q]), "in"), mat)


def along(a):
    """How long a degree of the round wall is at this angle."""
    a = math.radians(a); return math.radians(1) * math.hypot(RX * math.sin(a), RY * math.cos(a))


def stick(p, a1, q, out, mat):
    """A flat shape on the round wall that bends with it. q: in cells to the right of the angle a1, along the wall, and up."""
    L = []
    for s, z in q:
        a = a1 - s / along(a1); a = a1 - s / along((a1 + a) / 2); L.append((*on(a, RX - out, RY - out), z))
    k = sum(q[i - 1][0] * q[i][1] - q[i][0] * q[i - 1][1] for i in range(len(q)))
    p.face(p.pts(L if k > 0 else L[::-1]), mat)


def edge(off=0.0, n=40):
    """The front edge of a gallery, from the wall on the right to the wall on the left: round like the shaft, and at both ends it bends outwards and runs into the
    wall. off: so far back from it."""
    ix, iy, a0, y, r = RX - RING, RY - RING, 13.0, Y0 + .06, 1.0; rx, ry = ix + off, iy + off
    E = on(a0, rx, ry); b = on(a0 + .5, rx, ry); d = ((E[0] - b[0]), (E[1] - b[1])); t = (y + off - E[1]) / d[1]; M = (E[0] + d[0] * t, y + off); W = (min(X + RX, M[0] + r), y + off)
    bow_ = [tuple((1 - u) ** 2 * W[i] + 2 * u * (1 - u) * M[i] + u * u * E[i] for i in (0, 1)) for u in (v / 8 for v in range(9))]
    right = [(X + RX, y + off)] + bow_; middle = [on(a0 + (180 - 2 * a0) * i / n, rx, ry) for i in range(1, n)]
    return right + middle + [(2 * X - u, v) for u, v in right[::-1]]


def strip(p, rows, mat, soft=True):
    """An upright band along such an edge that looks to the middle. rows: (off, height) from its lower to its upper side."""
    (o0, z0), (o1, z1) = rows; A, B = edge(o0), edge(o1); lo, hi = p.pts([(*q, z0) for q in A]), p.pts([(*q, z1) for q in B])
    for i in range(len(A) - 1):
        p.face((lo[i + 1], lo[i], hi[i], hi[i + 1]), mat, soft)


def arc(a0, a1, rx, ry, z, n=24):
    return [(*on(a0 + (a1 - a0) * i / n, rx, ry), z) for i in range(n + 1)]


def clip(q, axis, at, more):
    """What of a flat shape lies above or below a value."""
    out = []
    for a, b in zip(q, q[1:] + q[:1]):
        u, v = ((a[axis] - at), (b[axis] - at)) if more else ((at - a[axis]), (at - b[axis]))
        if u >= 0:
            out.append(a)
        if u * v < 0:
            t = u / (u - v); out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return out


# ================================================================== the sun
def sun(S):
    for when in (1, 2):
        mir = (lambda x: x) if when == 1 else (lambda x: 2 * X - x)
        x0, x1 = 55.0, 84.5
        edges = [-60.0] + [v for b in BANDS for v in b] + [140.0]
        with S.part(f"plates that keep the sun off {when}", draw=0, when=when) as p:
            for a, b in zip(edges[::2], edges[1::2]):
                q = [(a - 6 * SUN, -6), (b - 6 * SUN, -6), (b + 60 * SUN, 60), (a + 60 * SUN, 60)]
                q = clip(clip(q, 0, x0, True), 0, x1, False)
                if len(q) > 2:
                    p.mark([(mir(x), z) for x, z in q], 2.0, C + "white", 0)
        with S.part(f"sun on the glass {when}", sun=0, cast=0, line=0, when=when) as p:
            for k in range(1, 7):
                lo, hi, out = 4 * k, 4 * k + 4 - SLAB, 0.05
                for u0, u1 in BANDS:
                    for i in range(60):
                        a, b = 3.0 * i, 3.0 * (i + 1)
                        xa, xb = mir(on(a, RX - out, 0)[0]), mir(on(b, RX - out, 0)[0])
                        q = [(a, (xa - u1) / SUN), (b, (xb - u1) / SUN), (b, (xb - u0) / SUN), (a, (xa - u0) / SUN)]
                        q = clip(clip(q, 1, lo, True), 1, hi, False)
                        if len(q) > 2:
                            p.face(turned(p, p.pts([(*on(s, RX - out, RY - out), z) for s, z in q]), "in"), N + "sheen", True)
        for i, (y, m, (u0, u1)) in enumerate(((8.7, "beam", BANDS[1]), (8.7, "beam", BANDS[2]), (1.72, "beam_b", (BANDS[1][0], BANDS[2][1])))):
            with S.part(f"sun in the air {when}.{i}", sun=0, cast=0, line=0, when=when) as p:
                q = clip(clip([(u0, 0.02), (u1, 0.02), (u1 + 31 * SUN, 31), (u0 + 31 * SUN, 31)], 0, 60.02, True), 0, 75.98, False)
                p.mark([(mir(x), z) for x, z in q], y, N + m, 0)


# ================================================================== the round wall
def round_wall(S):
    """The galleries, one above the other. Front, line of light, glass and handrail of each run on the same edge, all the way into the walls on both sides."""
    r = random.Random(7); wall = [q[:2] for q in arc(0, 180, RX, RY, 0, 48)]
    for k in FLOORS:
        z = 4 * k; E = edge()
        with S.part(f"shaft, floor {k}", line=.8, cast=0) as p:            # the gallery: its white front. It throws no shadow, so that the band of sun stays one clear slanting shape
            strip(p, ((0, z - SLAB), (0, z)), C + "white")
        with S.part(f"shaft, floor {k}, under", sun=0, cast=0, line=.5) as p:
            K.roof(p, [(*q, z - SLAB) for q in E + wall[::-1]], C + "belly")
        with S.part(f"shaft, floor {k}, top", sun=0, cast=0, line=.4) as p:
            flat(p, [(*q, z) for q in E + wall[::-1]], C + "deck_bl"); skin(p, [(RX, RY, z - SLAB), (RX, RY, z)], C + "shade_w", "in")
        with S.part(f"shaft, floor {k}, light", sun=0, cast=0, line=0) as p:
            strip(p, ((-.012, z - SLAB + .06), (-.012, z - SLAB + .12)), C + "cyan")
        lines(f"shaft, joints {k}", C + "white", [([(*on(a, RX - RING - .015, RY - RING - .015), z - SLAB + .02), (*on(a, RX - RING - .015, RY - RING - .015), z - .02)], .4) for a in range(18, 180, 24)], sun=0)
        if k < 7:
            storey(S, k, z, r)
    foot_wall(S)


def runs(L):
    """Numbers that follow each other, together."""
    out = []
    for i in L:
        if out and out[-1][-1] == i - 1:
            out[-1].append(i)
        else:
            out.append([i])
    return out


def storey(S, k, z, r):
    top, warm = z + 4 - SLAB, {b for u, v in LIT[k] for b in range(u, v + 1)}
    with S.part(f"offices {k}", sun=0, cast=0, line=.5) as p:
        for i in range(18):
            if i not in warm:
                skin(p, [(RX, RY, z), (RX, RY, top)], N + ("glass", "glass", "glass_b", "glass_b", "glass_c")[0 if 6 <= i <= 11 else r.randrange(5)], "in", 10 * i, 10 * i + 10, 2)
    with S.part(f"offices {k}, rooms", sun=0, cast=0, line=0) as p:
        for i in warm:
            skin(p, [(RX, RY, z), (RX, RY, z + 1.0)], N + "room_d", "in", 10 * i, 10 * i + 10, 2); skin(p, [(RX, RY, z + 1.0), (RX, RY, top)], N + "room", "in", 10 * i, 10 * i + 10, 2)
    dark = [[10 * i for i in run] for run in runs(i for i in range(18) if i not in warm)]
    lines(f"offices {k}, bars", N + "glass", [([(*on(a, RX - .06, RY - .06), z + .02), (*on(a, RX - .06, RY - .06), top - .02)], .7) for a in range(10, 180, 10)]
          + [(arc(q[0], q[-1] + 10, RX - .03, RY - .03, z + .55, 2 * len(q)), .4) for q in dark], sun=0)
    with S.part(f"offices {k}, inside", sun=0, cast=0, line=0) as p:
        for n, (u, v) in enumerate(LIT[k]):
            a0, a1 = 10 * u, 10 * (v + 1); wide = (a1 - a0) * along((a0 + a1) / 2)
            skin(p, [(RX - .02, RY - .02, top - .42), (RX - .02, RY - .02, top - .30)], N + "room_l", "in", a0 + 1.5, a1 - 1.5, 6)
            desk.fill(f"shaft {k}.{n}", 0, z, 0, wide, z, top, lambda row, L, out: [stick(p, a1, q, .01 + out, (C if row == desk.WHO else N) + row) for q in L])
    with S.part(f"rail {k}", sun=0, cast=0, line=0, clean=1) as p:
        strip(p, ((.10, z), (.10, z + .98)), C + "glass_l")
    with S.part(f"rail {k}, bar", sun=0, cast=0, line=.45, clean=1) as p:
        strip(p, ((.08, z + .98), (.08, z + 1.07)), C + "shade_w")
        q = edge(.11); n = len(q) - 1; lo, hi = p.pts([(*e, z + .98) for e in q]), p.pts([(*e, z + 1.07) for e in q])      # where it bends outwards one sees its back from the garden
        for i in [*range(10), *range(n - 10, n)]:
            p.face((lo[i], lo[i + 1], hi[i + 1], hi[i]), C + "shade_w", True)
        for x, skips in ((X + RX, "rkb"), (X - RX, "lkb")):                # it ends in a small plate on the wall
            s = -1 if x > X else 1; p.box(min(x, x + .07 * s), max(x, x + .07 * s), Y0 - .02, Y0 + .30, z + .90, z + 1.15, C + "steel_p", skip=skips[:2])
    ix, iy = RX - RING, RY - RING
    lines(f"rail {k}, posts", C + "rib", [([(*on(a, ix + .09, iy + .09), z), (*on(a, ix + .09, iy + .09), z + .98)], .45) for a in range(18, 180, 24)], sun=0, clean=1)


def bow(cx, cz, rx, rz, a0, a1, n=14):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cz + rz * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


DIGIT = {                                                                  # the numbers of the floors as strokes, 0 to .7 wide, 0 to 1 high
    1: [[(.42, 0), (.42, 1)], [(.40, .93), (.14, .74)]],
    2: [bow(.34, .69, .25, .23, 165, -35) + [(.14, .16)], [(.05, .08), (.65, .08)]],
    3: [bow(.34, .705, .235, .20, 158, -90) + bow(.34, .295, .265, .21, 90, -158)[1:]],
    4: [[(.44, 1), (.07, .28)], [(.05, .28), (.68, .28)], [(.50, 0), (.50, .60)]],
    5: [[(.60, .92), (.17, .92), (.14, .54)] + bow(.33, .31, .27, .235, 122, -150)],
    6: [[(.50, .98), (.22, .60)] + bow(.34, .30, .26, .23, 160, 520, 24)]}


def number(p, k, a, z, high, wide, mat, out, mirror):
    """The number of a floor on the curved glass, so high and so wide. mirror: for the turned room, where it is turned round again."""
    for j, L in enumerate(DIGIT[k]):
        L = [((u - .35) * wide, v * high) for u, v in L]; w = .085 * high
        A, B = aside(L, w), aside(L, -w)
        for i in range(len(L) - 1):
            q = [A[i], A[i + 1], B[i + 1], B[i]]
            tag(p, a, out + j * .004, [((-u if mirror else u), z + v) for u, v in q], mat)


def numbers(S):
    """Every floor carries its number, so one counts down while one falls."""
    for when in (1, 2):
        with S.part(f"shaft, numbers of the floors {when}", sun=0, cast=0, line=0, when=when) as p:
            for k in range(1, 7):
                number(p, k, 35, 4 * k + .95, 1.75, 2.5, C + "sign", .07, when == 2)


def foot_wall(S):
    """The ground floor behind the pool: a white wall, a wide glass door with the desk behind it, a low hedge in a white bed."""
    top, d0, d1 = 4 - SLAB, 98, 128
    with S.part("shaft, foot of the wall", line=.6) as p:
        skin(p, [(RX, RY, 0), (RX, RY, top)], C + "white_c", "in", 0, d0, 20); skin(p, [(RX, RY, 0), (RX, RY, top)], C + "white_c", "in", d1, 180, 12); skin(p, [(RX, RY, 2.7), (RX, RY, top)], C + "white_c", "in", d0, d1, 6)
    with S.part("shaft, door", sun=0, cast=0, line=.7) as p:
        skin(p, [(RX, RY, 0), (RX, RY, .9)], N + "room_d", "in", d0, d1, 6); skin(p, [(RX, RY, .9), (RX, RY, 2.7)], N + "room", "in", d0, d1, 6)
    with S.part("shaft, door, inside", sun=0, cast=0, line=0) as p:
        skin(p, [(RX - .02, RY - .02, 2.38), (RX - .02, RY - .02, 2.48)], N + "room_l", "in", d0 + 2, d1 - 2, 6)
        desk.fill("door", 0, 0, 0, (d1 - d0) * along((d0 + d1) / 2), 0, 2.7, lambda row, L, out: [stick(p, d1, q, .01 + out, (C if row == desk.WHO else N) + row) for q in L])
    lines("shaft, door, frame", C + "navy", [([(*on(a, RX - .04, RY - .04), 0), (*on(a, RX - .04, RY - .04), 2.7)], .8) for a in (d0, 105.5, 113, 120.5, d1)], sun=0)
    lines("shaft, joints of the wall", C + "white", [([(*on(a, RX - .03, RY - .03), 0), (*on(a, RX - .03, RY - .03), top)], .4) for a in (24, 48, 72, 150)], sun=0)
    waves = []                                                             # thin lines of light run over the wall in long waves, like those on the other towers
    for j in range(5):
        waves.append(([(*on(a, RX - .04, RY - .04), 1.62 + .29 * j + (.22 + .03 * j) * math.sin(math.radians((a - 16) * 3.3 + 11 * j))) for a in (16 + 78 * i / 40 for i in range(41))], 1.0))
    lines("shaft, waves on the wall", C + "sign", waves, sun=0)
    for k, (a0, a1) in enumerate(((26, 92), (134, 158))):                  # a clipped hedge in a white bed: a light top, a dark foot, a few leaves drawn on it
        n = round((a1 - a0) / 3); o = RX - 1.15, RY - 1.15
        with S.part(f"bed {k}", line=.6) as p:
            skin(p, [(*o, 0), (*o, .36)], C + "white", "in", a0, a1, n); skin(p, [(*o, .36), (o[0] + .12, o[1] + .12, .36)], C + "white_b", "up", a0, a1, n)
            for a in (a0, a1):
                p.face(turned(p, p.pts([(*on(a, *o), 0), (*on(a, RX, RY), 0), (*on(a, RX, RY), .36), (*on(a, *o), .36)]), "in"), C + "white_c")
        with S.part(f"hedge {k}", sun=0, cast=0, line=.55) as p:
            q = o[0] + .14, o[1] + .14; e0, e1 = a0 + 1, a1 - 1
            skin(p, [(*q, .36), (*q, .66)], N + "leaf_c", "in", e0, e1, n); skin(p, [(*q, .66), (*q, 1.02)], N + "leaf_b", "in", e0, e1, n); skin(p, [(*q, 1.02), (RX - .1, RY - .1, 1.02)], N + "leaf", "up", e0, e1, n)
            for a in (e0, e1):
                p.face(turned(p, p.pts([(*on(a, *q), .36), (*on(a, RX, RY), .36), (*on(a, RX, RY), 1.02), (*on(a, *q), 1.02)]), "in"), N + "leaf_c")
        with S.part(f"hedge {k}, leaves", sun=0, cast=0, line=0) as p:
            a = e0 + .7
            while a < e1 - .7:
                u, h, w = r_.uniform(-.05, .05), r_.uniform(.48, .94), r_.uniform(.07, .12)
                tag(p, a, 1.03, [(u - w, h), (u, h - .05), (u + w, h + .01), (u, h + .05)], N + ("leaf_d" if h < .66 else "leaf")); a += r_.uniform(.35, .9)


r_ = random.Random(3)


# ================================================================== left and right
def side_walls(S):
    """What the tower shows of its walls where it is cut open: white fronts with a narrow strip of dark windows, the same on all three. Towards the shaft they are bare,
    so that nothing stands beside the feathers."""
    zt = 16 - .86
    with S.part("pier to the hall", tuck=1, sun=0, line=.9) as p:
        p.box(58, 60, F, Y0, -.6, zt, C + "wall_l", front=C + "white", left=C + "shade_w", right=C + "wall_l", skip="kbt")
    K.window_slot("pier to the hall, windows", 58.72, 59.28, 1.3, 14.2, seed_=4, lit=(4,)); K.joints("pier to the hall, joints", [(58.02, 58.72, 5.0), (59.28, 59.98, 5.0), (58.02, 58.72, 9.6), (59.28, 59.98, 9.6), (58.02, 59.98, .9)])
    lines("pier to the hall, joints of its side", C + "wall_l", [([(60.01, F + .02, z), (60.01, Y0, z)], .45) for z in (5.0, 9.6)], sun=0)
    lines("pier to the hall, joints towards the hall", C + "shade_w", [([(57.99, F + .02, z), (57.99, 8.96, z)], .45) for z in (5.0, 9.6)] + [([(57.99, 6.0, 1), (57.99, 6.0, 13)], .4)], sun=0)
    with S.part("pier to the hall, slot of light", sun=0, cast=0, line=.5) as p:      # a tall thin slot in the blank wall, and the light in it
        k_ = K.Skin(p, (20, -16, 6)); k_.face([(57.985, 6.9, 2.2), (57.985, 7.3, 2.2), (57.985, 7.3, 8.6), (57.985, 6.9, 8.6)], C + "far_glass_a"); k_.face([(57.97, 7.0, 2.3), (57.97, 7.14, 2.3), (57.97, 7.14, 8.5), (57.97, 7.0, 8.5)], N + "room_l")
    with S.part("wall over the door", tuck=1) as p:
        p.box(58, 60, F, Y0, 21, 31, C + "wall_l", front=C + "white", right=C + "wall_l", left=C + "shade_w", bottom=C + "belly", skip="k")
    K.window_slot("wall over the door, windows", 58.72, 59.28, 24.0, 31, seed_=9, lit=(2,)); K.joints("wall over the door, joints", [(58.02, 58.72, 25.4), (59.28, 59.98, 25.4)])
    with S.part("right wall", tuck=1) as p:
        p.box(76, 78, F, Y0, 5, 31, C + "wall_l", front=C + "white", left=C + "shade_w", right=C + "white", bottom=C + "belly", skip="k")
    K.window_slot("right wall, windows", 76.72, 77.28, 8.6, 31, seed_=6, lit=(3, 9)); K.joints("right wall, joints", [(76.02, 76.72, z) for z in (11.0, 15.6, 20.2, 24.8)] + [(77.28, 77.98, z) for z in (11.0, 15.6, 20.2, 24.8)])
    with S.part("tower round the shaft", tuck=1) as p:
        p.box(58, 60, Y0, 13, 0, 40, C + "wall_l", front=C + "wall_l", left=C + "shade_w", right=C + "shade_w", skip="kb"); p.box(76, 78, Y0, 13, 0, 40, C + "wall_l", front=C + "wall_l", right=C + "white", left=C + "shade_w", skip="kb")
    K.side_slot("tower round the shaft, windows on the left", 58, 5.4, 8.6, 17.6, 39, 1.6, 21, lit=(2, 3, 8), eye=-1); K.side_slot("tower round the shaft, windows on the right", 78, 5.4, 8.6, 1.6, 39, 1.6, 22, lit=(3, 9, 10), eye=1)
    lines("tower round the shaft, joints", C + "shade_w", [([(57.99, a, z), (57.99, b, z)], .45) for z in (20.4, 25.2, 30) for a, b in ((2.24, 5.4), (8.6, 12.9))] + [([(57.99, 4.6, 16), (57.99, 4.6, 40)], .4)], sun=0)
    lines("tower round the shaft, joints on the right", C + "white", [([(78.01, a, z), (78.01, b, z)], .45) for z in (4.4, 9.2, 14, 18.8) for a, b in ((2.24, 5.4), (8.6, 12.9))] + [([(78.01, 4.6, 0), (78.01, 4.6, 40)], .4)], sun=0)
    with S.part("light under the edges", sun=0, cast=0, line=0) as p:
        p.box(76.02, 77.98, F - .01, F, 5.12, 5.22, C + "cyan", skip="k"); p.box(58.02, 59.98, F - .01, F, 21.12, 21.22, C + "cyan", skip="k")
    with S.part("right wall, post", cast=1, line=.7) as p:                 # it stands on this, behind the way
        p.box(76.3, 77.7, 1.55, Y0, 0, 5, C + "white_c", left=C + "shade_w", skip="ktb")


# ================================================================== the foot
def foot(S):
    x, y, rx, ry = POOL
    ring = lambda a0, a1, n=48, e=0.0: [(x + (rx + e) * math.cos(math.radians(a0 + (a1 - a0) * i / n)), y + (ry + e) * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    with S.part("floor of the shaft", floor=1) as p:
        p.ground([(58, 0), (80, 0)], F, 1.45, deep=.24, top=N + "floor", side=C + "front", lip=C + "edge")
    lines("floor of the shaft, joints", C + "front", [([(u, F + .13, .004), (u, 1.44, .004)], .45) for u in (64.4, 68, 71.6, 75.2)], floor=1)
    with S.part("floor of the shaft, lights", cast=0, sun=0, line=.4) as p:
        for u in (66.2, 69.8, 73.4):
            p.box(u - .16, u + .16, F - .012, F, -.19, -.14, C + "cyan", skip="k")
    inner = [v for v in ring(180, 0) if v[1] >= 1.45]; outer = [v for v in ring(180, 0, e=.34) if v[1] >= 1.45]
    with S.part("floor round the pool", floor=1, line=.5) as p:
        L = [(76, 1.45), (76, Y0)] + [q[:2] for q in arc(0, 180, RX, RY, 0, 48)] + [(60, 1.45)]
        flat(p, [(*v, 0.0) for v in L + [(outer[0][0], 1.45)] + outer + [(outer[-1][0], 1.45)]], N + "floor")
    with S.part("kerb of the pool", floor=1, line=.5) as p:
        flat(p, [(*v, 0.0) for v in outer + inner[::-1]], N + "floor_b")
    with S.part("edge of the pool", floor=1, line=.5, sun=0, cast=0) as p:
        lo, hi = p.pts([(*v, -.4) for v in inner]), p.pts([(*v, 0) for v in inner])
        for i in range(len(inner) - 1):
            p.face((lo[i], lo[i + 1], hi[i + 1], hi[i]), C + "rib", True)
    with S.part("light of the pool", floor=1, line=0, sun=0, cast=0) as p:
        q = [((u - x) * .995 + x, (v - y) * .995 + y) for u, v in inner]
        for a, b in zip(q, q[1:]):
            p.face(p.pts([(*a, -.245), (*b, -.245), (*b, -.19), (*a, -.19)]), C + "cyan", True)
    with S.part("lamps of the shaft", cast=0) as p:
        for u in (65.0, 71.2, 75.6):
            lamp(p, u, 1.5, 0)


def folk(S):
    """The people round the shaft. Nobody hurries: one waters the hedge, one walks in to the desk, two talk, one leans on the rail, one looks up at the feathers."""
    who = lambda *a, **k: P.somebody(S, *a, **k)
    who("she waters the hedge", "water", 70.7, 8.5, 0, 1.72, 1, coat="coat_g", legs="trousers", hair="hair_b", skin="skin_c", thing="coat_t")
    who("somebody on the way to the desk", "folder", 67.9, 9.1, 0, 1.8, -1, coat="coat_t", legs="trousers", hair="hair", skin="skin_b", thing="coat_s", thing_d="coat_s_d")
    who("one looks up at the feathers", "up", 66.3, 10.2, 4.0, 1.74, 1, coat="coat_v", legs="trousers", hair="hair", skin="skin")
    who("one leans on the rail", "lean", 73.66, 6.7, 8.0, 1.78, -1, coat="coat_s", legs="trousers", hair="hair_b", skin="skin_c")
    who("two talk, one tells", "talk", 64.1, 9.1, 12.0, 1.82, 1, coat="coat", legs="trousers_b", hair="hair_g", skin="skin_c")
    who("two talk, one listens", "cup", 65.35, 9.1, 12.0, 1.70, -1, coat="coat_g", legs="trousers", hair="hair", skin="skin_b")
    who("one waits on the fifth floor", "wait", 71.8, 9.0, 20.0, 1.80, -1, coat="coat_t", legs="trousers", hair="hair", skin="skin")


# ================================================================== the glass lift
def lift(S):
    """The glass lift at the left wall, on one slim white column. Only the turned room has it: there it is the way up. In the room as it is drawn nothing stands beside the feathers."""
    with S.part("glass lift, column", sun=0, cast=0, line=.7, when=2) as p:
        p.box(60.12, 60.62, 1.86, 2.2, 0, 19.0, C + "white_c", front=C + "wall_l", right=C + "shade_w", left=C + "shade_w", skip="b")
        p.box(60.30, 60.44, 1.85, 1.86, .1, 18.8, C + "navy", skip="k")
    with S.part("glass lift, cabin", lift=1, sun=0, line=.6, when=2) as p:
        p.box(60.05, 63.95, F, 1.7, -.2, 0.015, N + "floor", front=C + "white_b", left=C + "wall_l", bottom=C + "grey")
        p.box(60.2, 63.8, .4, 1.68, 3.02, 3.16, C + "white_b", front=C + "white_b", bottom=C + "belly")
        p.box(60.22, 60.52, 1.62, 1.80, .02, 3.02, C + "white_b", right=C + "shade_w", skip="tb")
    lift_arrows("glass lift", 1, (61.1, 62.0, 62.9), 0, .22, -1, 2)
    with S.part("glass lift, glass", lift=1, sun=0, cast=0, line=0, when=2) as p:
        p.mark([(60.52, .02), (63.74, .02), (63.74, 3.02), (60.52, 3.02)], 1.66, C + "glass_g", 0); p.mark([(61.2, .3), (61.8, .3), (63.2, 2.8), (62.6, 2.8)], 1.65, C + "glass_l", 0)
    with S.part("glass lift, rim of the glass", lift=1, sun=0, cast=0, line=0, when=2) as p:
        p.box(63.70, 63.75, 1.63, 1.67, .02, 3.02, C + "white_b", skip="tbk"); p.box(60.52, 63.75, 1.60, 1.66, 1.0, 1.06, C + "white_b", skip="k")
    with S.part("glass lift, post", sun=0, cast=0, line=.6, when=2) as p:  # its call post: an arrow that shines
        p.box(64.40, 64.74, 1.62, 1.80, 0, 1.40, C + "white_b", left=C + "shade_w", skip="kb"); p.mark(rect(64.45, 64.69, .92, 1.34), 1.615, C + "sign_d", 0); up_arrow(p, 64.57, 1.13, .22, 1.60, C + "cyan", "up")


def roof_of_glass(S):
    with S.part("glass roof, ribs", sun=0, cast=0, line=.6) as p:
        for a in range(0, 181, 15):
            u, v = on(a, RX - RING, RY - RING), (X, POOL[1])
            p.tube([(*u, 28.0), (*v, 30.2)], .06, C + "white_b", 6)
        for t, z in ((.36, 28.0 + 2.2 * .64), (.68, 28 + 2.2 * .32)):
            p.tube([(X + (RX - RING) * t * math.cos(math.radians(a)), POOL[1] * (1 - t) + (Y0 + (RY - RING) * math.sin(math.radians(a))) * t, z) for a in range(0, 181, 10)], .045, C + "white_b", 5)


def wings(S):
    """The feathers. Their threads and their ink belong to the figure itself (atrium_wings.py)."""
    S.figure("wings", "atrium_wings", X, 5.7, FOOT, UNIT, dict(deep=N + "wing_d", mid=N + "wing_e", light=N + "wing_l", line=N + "wing_i"))


def signs(S):
    arrow_sign("sign down", 59, 22.4, "down", 1); arrow_sign("sign to the terrace", 59, 22.4, "left", 2)
    arrow_sign("sign to the garden", 77, 7.0, "right", 1); arrow_sign("sign to the lift", 77, 7.0, "left", 2)


def build(S):
    sun(S); round_wall(S); numbers(S); side_walls(S); foot(S); lift(S); roof_of_glass(S); wings(S); folk(S); signs(S)
