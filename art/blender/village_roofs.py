"""The river village: C the roofs (x 30 to 50, 13 to 16) with their undersides, C2 the supper room, the open storeys and the mill wall over the water gate, D1 the fallen roof.
village.py calls build(S). What stands here goes into BUILT, so that village.py no longer draws bare ground there.

Heights she runs on: the ridge 16 (x 30 to 33), its slope down to 13 (x 39), the gallery roof 13 (to x 48), the hood 15 (x 42 to 45), the mill's stepped top 15 (x 48 to 50),
the supper room 17 (x 50 to 59), the open storeys 14 to 12 and 5 to 3 (x 53 to 57) and 8 (x 55 to 59), the fallen roof 3 to -2 (x 57 to 67).

Borders: the mill's stone foot below 6 with its beam stands in village_under.py, here its boards begin at 6.0 (front y -1.12, left side y -1.12 to 2.6); only its right end (x 53.1, above 3.2)
is drawn here. The gallery's posts and walls in village_masks.py end at 12.4, under the ceiling of the mask house (12.45) and the beams of the gallery roof. The last tiles lie in the water at x 66.55.
"""
import math
import random

from mathutils import Matrix, Vector

import village_kit as K
from village_kit import (BEAM, BEAM_B, BEAM_D, BLACK, BLOCKS, BOARDS, DARK_BLOCKS, DARK_BOARDS, DOWN, FRONT, GLOOM, LEFT, RIGHT, TILES, UP, V, WATER, beam, blob, boards, bush, face,
                         mossy, patch, pile, planks, ribbon, ridge, smooth, stone, timber, window)

BUILT = [(30, 50, 12, 17), (50, 60, 6, 26), (53, 67, -40, 6)]              # boxes that need no bare ground any more: (x from, x to, height from, height to), whole cells

RIDGE, RIDGE_HL = V + "ridge", V + "ridge_hl"
ROOM = dict(sun=0, cast=0)


def build(S):
    mask_roof(S)
    gallery_roof(S)
    hood(S)
    mill_top(S)
    mill_wall(S)
    supper_room(S)
    supper_things(S)
    supper_roof(S)
    storeys(S)
    storey_things(S)
    lamps(S)
    fallen_roof(S)
    S.dry(30, 50, 12.2, -1.6, 3.4)
    S.dry(50, 57, 22.0, -2.2, 4.4)


# ================================================================== tools of this stretch
def crest(p, x0, x1, z, y0=-.26, y1=.42, h=.20, joint=.52):
    """The pale top of a roof she runs on, quite level: its upper side at z, joints between its stones."""
    r = p.rng
    face(p, [(x0, y0, z - h), (x1, y0, z - h), (x1, y0, z), (x0, y0, z)], RIDGE)
    face(p, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], RIDGE, UP)
    patch(p, [(x0, z - h * .42), (x1, z - h * .42), (x1, z - .004), (x0, z - .004)], y0, RIDGE_HL)
    face(p, [(x0, y0 + .004, z + .004), (x1, y0 + .004, z + .004), (x1, y0 + .10, z + .004), (x0, y0 + .10, z + .004)], RIDGE_HL, UP)
    for x, to in ((x0, LEFT), (x1, RIGHT)):
        face(p, [(x, y0, z - h), (x, y1, z - h), (x, y1, z), (x, y0, z)], RIDGE, to)
    n = max(1, round((x1 - x0) / joint))
    for i in range(1, n):
        x = x0 + (x1 - x0) * i / n + r.uniform(-.05, .05)
        p.wire([(x, y0 - .012, z - h), (x, y0 - .012, z), (x + .01, y1, z + .008)], .55)


def rafters(p, x0, x1, y0, y1, z0, z1, step=.8, w=.14, h=.14, mat=BEAM_D, dark=BLACK, deep=True):
    """The dark underside of a roof: boards, and the rafters that run into the picture under them. z0 at the depth y0, z1 at y1."""
    face(p, [(x0, y0, z0), (x1, y0, z0), (x1, y1, z1), (x0, y1, z1)], dark, DOWN)
    n = max(1, round((x1 - x0) / step))
    for i in range(n + 1):
        u = x0 + .12 + (x1 - x0 - .24) * i / n
        a, b, c, d = (u - w / 2, y0 + .05, z0 - h), (u + w / 2, y0 + .05, z0 - h), (u + w / 2, y1, z1 - h), (u - w / 2, y1, z1 - h)
        face(p, [a, b, c, d], mat, DOWN)
        up = lambda q: (q[0], q[1], q[2] + h)
        face(p, [a, b, up(b), up(a)], BEAM)
        if deep:
            face(p, [a, d, up(d), up(a)], mat, LEFT); face(p, [b, c, up(c), up(b)], mat, RIGHT)


def lip(p, x0, x1, z, y, k=0.0):
    """The worn pale front edge of what she can stand on. k: how steep it is."""
    patch(p, [(x0, z - .075), (x1, z - .075 + k * (x1 - x0)), (x1, z - .006 + k * (x1 - x0)), (x0, z - .006)], y, V + "front_hl", .012)


def side(p, x, y0, y1, z0, z1, mat, to, o=0.0):
    x += to[0] * o
    face(p, [(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)], mat, to)


def side_boards(p, x, y0, y1, z0, z1, to, mats=DARK_BOARDS, step=.48):
    """A plank wall one sees from its end."""
    side(p, x, y0, y1, z0, z1, BLACK, to)
    n = max(1, round((y1 - y0) / step))
    for i in range(n):
        side(p, x, y0 + (y1 - y0) * i / n + .015, y0 + (y1 - y0) * (i + 1) / n - .015, z0, z1, p.rng.choice(mats), to, .012)


def clay(p, A, B, C, D, rows, cols, sag=0.0, caps=True, hl=.4, fine=True, calm=False):
    """The same loose tiles as tiles() of the kit, with half of its triangles: for the large roofs close to her."""
    r = p.rng
    A, B, C, D = (Vector(q) for q in (A, B, C, D))
    n = (B - A).cross(D - A).normalized()
    n = n if n.z > 0 else -n
    at = lambda a, t, h=0.0: tuple((D + (A - D) * t) * (1 - a) + (C + (B - C) * t) * a + Vector((0, 0, -sag * math.sin(math.pi * t))) + n * h)
    m = 3 if sag else 1
    for i in range(m):
        face(p, [at(0, i / m), at(1, i / m), at(1, (i + 1) / m), at(0, (i + 1) / m)], V + "tile_gap", n)
    for i in range(cols):
        a0, a1 = (i + .05) / cols, (i + .95) / cols
        w, off = a1 - a0, r.uniform(0, .75)
        ts = [0.0] + [min(1, (j + off + r.uniform(-.07, .07)) / rows) for j in range(1 if off < .3 else 0, rows) if .25 < j + off < .95 * rows] + [1.0]
        for t0, t1 in zip(ts, ts[1:]):
            e, dt = min(1.012, t1 + .06 / rows), .30 / rows
            edge = [at(a0 + w * q, min(1.02, e + dt * h - dt * .4), .055) for q, h in (((0, 0), (.18, .55), (.5, 1), (.82, .55), (1, 0)) if fine else ((0, 0), (.5, 1), (1, 0)))]
            face(p, [at(a0, t0, .012), *edge, at(a1, t0, .012)], r.choice(TILES), n)
            face(p, [at(a0 + w * .68, t0, .018), at(a0 + w * .74, e, .060), at(a1, e - dt * .4, .060), at(a1, t0, .018)], V + "tile_sh", n)
            if r.random() < hl:
                face(p, [at(a0 + w * .14, t0 + (e - t0) * .30, .03), at(a0 + w * .16, e - dt * .2, .062), at(a0 + w * .38, e + dt * .1, .062), at(a0 + w * .34, t0 + (e - t0) * .30, .03)], V + "tile_hl", n)
            if calm:                                                       # seen from low down: one dark strip instead of ink, or its lines run into each other
                down = (A - D).normalized() * .10 - n * .02
                face(p, [*edge, *[tuple(Vector(q) + down) for q in edge[::-1]]], V + "tile_gap", n)
            else:
                p.wire(edge, .62)
    f, d = (0, -1, .3) if n.y < 0 else (0, 1, .3), -.03 if n.y < 0 else .03
    for i in range(cols if caps else 0):                                  # the round pale ends of the lowest tiles
        a0, w = i / cols, 1 / cols
        top = [at(a0 + w * q, 1.0, .06) for q in (.97, .03)]
        low = [tuple(Vector(at(a0 + w * q, 1.0)) + Vector((0, 0, -h))) for q, h in ((.03, .04), (.2, .12), (.5, .17), (.8, .12), (.97, .04))]
        face(p, [tuple(Vector(q) + Vector((0, d, 0))) for q in top + low], RIDGE, f)
        p.wire([tuple(Vector(q) + Vector((0, d * 1.2, 0))) for q in low], .7)


def tiles_down(p, x0, z0, x1, z1, y0, y1, rows, cols, calm=True):
    """A tiled slope that falls to the right, its rows run down with it."""
    d = .05
    clay(p, (x1, y0, z1 - d), (x1, y1, z1 - d), (x0, y1, z0 - d), (x0, y0, z0 - d), rows, cols, 0, caps=False, hl=.25, fine=False, calm=calm)


def verge(p, x0, z0, x1, z1, y, n, wob=0.0):
    """The front edge of such a slope: a pale row of round tiles, one after the other, and the board they lie on."""
    r = p.rng
    at = lambda x: z0 + (z1 - z0) * (x - x0) / (x1 - x0)
    for i in range(n - 1, -1, -1):
        a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
        j = r.uniform(-wob, wob)
        L = [(a, at(a) + .03 + j), (b + .02, at(b) + .075 + j), (b + .09, at(b) + .0 + j), (b + .06, at(b) - .13 + j), (b - .02, at(b) - .17 + j), (a, at(a) - .15 + j)]
        o = .02 + .004 * (i % 2)
        patch(p, L, y, RIDGE if r.random() < .75 else V + "tile_b", o)
        patch(p, [L[0], L[1], (b + .06, at(b) + .02 + j), (a, at(a) - .035 + j)], y, RIDGE_HL, o + .006)
        p.wire([(u, y - o - .012, v) for u, v in L[1:] + [L[0], L[1]]], .75)


def under(p, x0, x1, z, y0, y1):
    """What one sees of a floor from below: brown boards with their joints, and the beams they lie on. Never one black sheet."""
    q = lambda a, b, c, d, h, mat: face(p, [(a, c, h), (b, c, h), (b, d, h), (a, d, h)], mat, DOWN)
    q(x0, x1, y0, y1, z - .012, V + "under_a")
    n = max(1, round((x1 - x0) / .7))
    for i in range(n):
        a = x0 + (x1 - x0) * i / n
        q(a + .02, a + (x1 - x0) / n - .02, y0, y1, z - .018, V + ("under_c", "under_d")[i % 2])
    for y in (-.9, .5, 1.9, 3.3):
        if y + .26 < y1:
            p.box(x0 + .05, x1 - .05, y, y + .26, z - .20, z - .02, BEAM_D, skip="kt", bottom=V + "under_a")


def slab(p, x0, z0, x1, z1, y0, y1, seed, thick=.28, step=.72, below=False):
    """A floor of planks that has given way at one end: it stands on the line from x0, z0 to x1, z1."""
    a = math.atan2(z0 - z1, x1 - x0)
    keep = p.move
    p.move = keep @ Matrix.Translation((x0, 0, z0)) @ Matrix.Rotation(a, 4, "Y")
    planks(p, 0, math.hypot(x1 - x0, z1 - z0), 0, y0, y1, thick, step, random.Random(seed))
    lip(p, 0, math.hypot(x1 - x0, z1 - z0), 0, y0)
    if below:
        under(p, .05, math.hypot(x1 - x0, z1 - z0) - .15, -thick, y0 + .05, y1)
    p.move = keep


def splinters(p, x, z, y0, y1, r, way=1, long=(.3, .95), k=0.0, thick=.24, step=.95):
    """The ends of planks that have broken off, each at another place. k: how steep the floor is."""
    n = max(1, round((y1 - y0) / step))
    for i in range(n - 1, -1, -1):
        a, b, l = y0 + (y1 - y0) * i / n + .02, y0 + (y1 - y0) * (i + 1) / n - .02, r.uniform(*long)
        q = lambda u, y, d=0.0: (x + way * u, y, z + k * u - d)
        g, j, top_l = r.uniform(.45, .8), r.uniform(.3, .7), l * r.uniform(.55, .8)
        top = [q(0, a), q(top_l + .06, a), q(l, a * (1 - j) + b * j), q(l * .86, a * (.7 - j * .5) + b * (.3 + j * .5)), q(l * (g + .12), b), q(0, b)]
        c = V + r.choice(("plank_a", "plank_b", "plank_c"))
        for t in ((0, 1, 2), (0, 2, 3), (0, 3, 5), (3, 4, 5)):
            face(p, [top[j] for j in t], c, UP)
        face(p, [q(0, a, thick), q(top_l, a, thick * .8), q(top_l + .06, a, .0), q(0, a, 0)], V + "front")
        if i == 0:
            face(p, [tuple(Vector(v) + Vector((0, -.004, 0))) for v in (q(0, a, .05), q(top_l + .04, a, .05), q(top_l + .06, a, 0), q(0, a, 0))], V + "front_hl")


# ================================================================== C: the roof of the mask house
def mask_roof(S):
    H = lambda x: 16 - .5 * (x - 33) if x > 33 else 16.0
    with S.part("mask roof, gable wall", sun=0) as p:
        p.rng = random.Random(4)
        boards(p, 30.1, 33.0, 12.55, 15.4, -1.10, BOARDS, .72)
        boards(p, 33.2, 38.5, 12.55, 15.4, -1.10, BOARDS, .46, top=lambda x: H(x) - .40)
        patch(p, [(30.1, 15.4), (30.1, 14.75), (32.9, 14.55), (32.9, 15.4)], -1.10, V + "board_d", .03)
        patch(p, [(33.2, 15.4), (33.2, 14.65), (38.5, 12.55), (38.5, 12.85)], -1.10, V + "shade", .03)
        side_boards(p, 30.1, -1.1, 3.4, 12.2, 15.6, LEFT)
        window(p, 30.75, 32.35, 12.95, 13.65, -1.14, 5, 2)
    with S.part("mask roof, timbers", sun=0) as p:
        p.rng = random.Random(5)
        beam(p, 29.85, 39.45, -1.42, -1.10, 12.15, 12.58, BEAM)
        beam(p, 30.0, 32.85, -1.24, -1.10, 13.95, 14.22, BEAM)
        beam(p, 33.2, 36.3, -1.24, -1.10, 13.95, 14.22, BEAM_D)
        beam(p, 32.85, 33.2, -1.34, -1.10, 12.58, 15.6, BEAM_B)
        timber(p, (33.3, -1.42, 15.35), (36.0, -1.42, 12.75), .26, BEAM, .12)
        beam(p, 30.0, 30.3, -1.30, -1.10, 12.58, 15.05, BEAM_B)
    with S.part("mask roof, underneath", line=.8, **ROOM) as p:              # what one sees over the gallery
        rafters(p, 30.0, 39.2, -1.15, 3.5, 12.45, 12.45, 1.15, .26, .22)
        face(p, [(33.2, -1.66, 15.55), (39.4, -1.66, 12.45), (39.4, -1.1, 12.45), (33.2, -1.1, 15.55)], BLACK, DOWN)
    with S.part("mask roof, rafters of the ridge", line=0, **ROOM) as p:
        rafters(p, 29.7, 33.1, -1.95, -1.15, 15.30, 15.62, .7, deep=False)
    with S.part("mask roof, eaves of the ridge", sun=0) as p:
        p.rng = random.Random(6)
        beam(p, 29.75, 33.1, -1.72, -1.5, 15.03, 15.36, BEAM)
        clay(p, (29.65, -2.0, 15.45), (33.15, -2.0, 15.45), (33.15, -.25, 15.92), (29.65, -.25, 15.92), 3, 8, .02)
        side(p, 29.65, -2.0, -.25, 15.25, 15.45, BEAM, LEFT)
        face(p, [(29.65, .4, 15.9), (33.0, .4, 15.9), (33.0, 2.2, 14.9), (29.65, 2.2, 14.9)], V + "tile_c", (0, 1, 1))
    with S.part("mask roof, ridge", floor=1) as p:
        p.rng = random.Random(7)
        crest(p, 29.6, 33.05, 16.0)
    with S.part("mask roof, horn", sun=0) as p:
        L = [(29.10, .56, 16.72), (29.22, .56, 16.32), (29.55, .56, 16.02), (30.0, .56, 15.93), (31.45, .56, 15.92), (32.9, .56, 15.93), (33.35, .56, 16.02), (33.68, .56, 16.32), (33.80, .56, 16.72)]
        ribbon(p, smooth(L, 2), .26, .22, RIDGE, RIDGE_HL, 0)
    with S.part("mask roof, slope", floor=1, line=.55) as p:
        p.rng = random.Random(8)
        tiles_down(p, 33.0, 16.0, 38.72, 13.14, -1.66, 2.5, 6, 5)         # its last tips end before the gallery's roof begins
        face(p, [(38.3, -1.62, 13.17), (39.1, -1.62, 12.80), (39.1, 2.5, 12.80), (38.3, 2.5, 13.17)], V + "tile_c", UP)
    with S.part("mask roof, verge", sun=0) as p:
        p.rng = random.Random(9)
        timber(p, (33.0, -1.60, 15.66), (39.4, -1.60, 12.46), .32, BEAM, .10, ends=False)
        verge(p, 33.0, 16.0, 39.4, 12.8, -1.68, 14)


# ================================================================== the flat roof of the gallery, 13 high
def gallery_roof(S):
    with S.part("gallery roof, underneath", line=.8, **ROOM) as p:
        rafters(p, 39.25, 50.0, -2.15, 1.4, 11.98, 12.05, .72, deep=False)
        face(p, [(39.2, 1.4, 12.2), (50, 1.4, 12.2), (50, 3.4, 11.98), (39.2, 3.4, 11.98)], BLACK, DOWN)
    with S.part("gallery roof, beams", sun=0) as p:
        p.rng = random.Random(12)
        beam(p, 39.0, 50.0, -1.62, -1.34, 11.72, 11.98, BEAM)
        beam(p, 39.0, 50.0, 1.36, 1.64, 11.95, 12.22, BEAM_D, much=.5)
    with S.part("gallery roof, tiles", line=.9) as p:
        p.rng = random.Random(13)
        clay(p, (39.05, -2.25, 12.12), (50.0, -2.25, 12.12), (50.0, -.22, 12.90), (39.05, -.22, 12.90), 4, 21, .04)
        face(p, [(39.05, .4, 12.95), (50, .4, 12.95), (50, 3.5, 12.08), (39.05, 3.5, 12.08)], V + "tile_c", (0, 1, 1))
        face(p, [(39.05, -2.25, 11.95), (39.05, -.22, 12.7), (39.05, -.22, 12.93), (39.05, -2.25, 12.17)], BEAM, LEFT)
        face(p, [(50.0, -2.25, 11.95), (50.0, -.22, 12.7), (50.0, -.22, 12.93), (50.0, -2.25, 12.17)], BEAM, RIGHT)
    with S.part("gallery roof, ridge", floor=1) as p:
        p.rng = random.Random(14)
        crest(p, 38.97, 48.0, 13.0)


# ================================================================== the smoke hood, a small roof one can stand on, 15 high
def hood(S):
    with S.part("smoke hood, box", sun=0, floor=2) as p:
        p.rng = random.Random(15)
        face(p, [(42.4, .62, 12.98), (44.6, .62, 12.98), (44.6, .62, 14.6), (42.4, .62, 14.6)], BLACK)
        for i in range(4):
            beam(p, 42.45, 44.55, .42, .54, 13.14 + .34 * i, 13.32 + .34 * i, BEAM_D, much=.4, skip="k")
        for x in (42.28, 44.72):
            beam(p, x - .12, x + .12, .30, .54, 13.0, 14.6, BEAM, skip="kbt")
        for x in (42.45, 44.55):
            beam(p, x - .12, x + .12, -1.0, -.76, 12.62, 14.45, BEAM_B, skip="kbt")
        beam(p, 41.9, 45.1, -1.08, -.9, 14.22, 14.40, BEAM, much=.5, skip="k")
    with S.part("smoke hood, rafters", floor=2, line=0, **ROOM) as p:
        rafters(p, 41.8, 45.2, -1.55, .6, 14.32, 14.66, .55, .10, .08, deep=False)
    with S.part("smoke hood, tiles", sun=0, floor=2, line=.9) as p:
        p.rng = random.Random(16)
        clay(p, (41.72, -1.62, 14.46), (45.28, -1.62, 14.46), (45.28, -.22, 14.92), (41.72, -.22, 14.92), 3, 8, .02)
        side(p, 41.72, -1.62, -.22, 14.36, 14.52, BEAM, LEFT); side(p, 45.28, -1.62, -.22, 14.36, 14.52, BEAM, RIGHT)
    with S.part("smoke hood, ridge", sun=0, floor=2) as p:
        p.rng = random.Random(17)
        crest(p, 41.75, 45.25, 15.0, -.24, .30, .17, .44)
        L = [(41.49, .36, 15.32), (41.61, .36, 15.02), (41.85, .36, 14.93), (43.5, .36, 14.92), (45.15, .36, 14.93), (45.39, .36, 15.02), (45.51, .36, 15.32)]
        ribbon(p, smooth(L, 2), .16, .14, RIDGE, RIDGE_HL, 0)


# ================================================================== the mill: the step of its white wall, 15 high, and its wall over the water gate
def mill_top(S):
    with S.part("mill, stepped wall", sun=0) as p:
        p.rng = random.Random(21)
        face(p, [(48.0, -1.05, 12.3), (50.0, -1.05, 12.3), (50.0, -1.05, 14.7), (48.0, -1.05, 14.7)], V + "plaster")
        patch(p, [(48.0, 14.7), (48.0, 13.75), (49.0, 13.95), (50, 14.0), (50, 14.7)], -1.05, V + "plaster_s")
        patch(p, blob(p.rng, 49.1, 13.2, .32, .22, 10, .3), -1.05, V + "plaster_c", .01)
        side(p, 48.0, -1.05, 1.2, 12.3, 14.7, V + "plaster_c", LEFT)
        beam(p, 47.94, 50.0, -1.20, -1.05, 12.50, 12.72, BEAM_D, much=.4, skip="k")
    with S.part("mill, stepped wall, tiles", sun=0, line=.9) as p:
        p.rng = random.Random(22)
        clay(p, (47.72, -1.62, 14.48), (50.0, -1.62, 14.48), (50.0, -.22, 14.92), (47.72, -.22, 14.92), 3, 6, .02)
        face(p, [(47.72, -1.6, 14.42), (50.0, -1.6, 14.42), (50.0, -1.05, 14.42), (47.72, -1.05, 14.42)], BLACK, DOWN)
        face(p, [(47.72, -1.62, 14.34), (47.72, -.26, 14.66), (47.72, 1.2, 14.40), (47.72, 1.2, 14.60), (47.72, .42, 14.90), (47.72, -.26, 14.90), (47.72, -1.62, 14.46)], BEAM, LEFT)
        face(p, [(47.72, .4, 14.92), (50, .4, 14.92), (50, 1.3, 14.5), (47.72, 1.3, 14.5)], V + "tile_c", (0, 1, 1))
    with S.part("mill, stepped wall, ridge", floor=1) as p:
        p.rng = random.Random(23)
        crest(p, 47.70, 50.0, 15.0)


def mill_wall(S):
    with S.part("mill wall, boards", sun=0) as p:
        p.rng = random.Random(31)
        boards(p, 50.0, 53.0, 6.0, 9.05, -1.12, BOARDS, .5, much=.7); boards(p, 50.0, 53.0, 9.35, 12.5, -1.12, BOARDS, .5, much=.7)
        patch(p, [(50, 12.4), (50, 11.75), (53, 10.85), (53, 12.4)], -1.12, V + "shade", .03); patch(p, [(50, 9.05), (50, 8.55), (53, 8.7), (53, 9.05)], -1.12, V + "shade", .03)
        window(p, 50.95, 52.25, 6.95, 8.45, -1.18, 4, 4)
        side_boards(p, 50.0, -1.12, 2.6, 6.0, 12.5, LEFT)
    with S.part("mill wall, timbers", sun=0) as p:
        p.rng = random.Random(32)
        beam(p, 49.92, 53.08, -1.34, -1.12, 9.02, 9.38, BEAM)
        for x in (50.0, 52.68):
            beam(p, x, x + .32, -1.28, -1.12, 6.0, 9.02, BEAM_B, skip="kbt"); beam(p, x, x + .32, -1.28, -1.12, 9.38, 12.4, BEAM_B, skip="kbt")
        beam(p, 49.92, 53.08, -1.34, -1.12, 12.4, 12.7, BEAM_D)
        beam(p, 49.92, 53.08, -1.36, -1.05, 15.85, 16.25, BEAM)
        for x in (50.3, 51.15, 52.0, 52.8):
            p.box(x - .19, x + .19, -1.32, -.6, 16.25, 16.66, BEAM_B, skip="kt")
        face(p, [(50, -.9, 16.2), (53.0, -.9, 16.2), (53.0, -.9, 16.7), (50, -.9, 16.7)], BLACK)
        for x, to in ((50.0, LEFT), (53.0, RIGHT)):
            side(p, x, -1.2, 2.6 if to is LEFT else 3.8, 15.85, 16.7, BEAM_D, to)
    with S.part("mill wall, plaster", sun=0) as p:
        p.rng = random.Random(33)
        K.plaster(p, 50.0, 53.0, 12.7, 15.85, -1.14, [(51.0, 52.35, 13.45, 14.8)], (.40, .30))
        window(p, 51.0, 52.35, 13.45, 14.8, -1.16, 3, 3)
        for y in (1.0,):
            side(p, 50.0, -1.14, 2.6, 12.5, 15.85, V + "plaster_c", LEFT)
        side(p, 53.0, -1.14, 3.8, 12.7, 15.85, V + "plaster_c", RIGHT)


# ================================================================== C2: the supper room, 17 high
def supper_room(S):
    with S.part("supper room, floor", floor=1) as p:
        p.rng = random.Random(41)
        planks(p, 50.0, 54.0, 17.0, -1.4, 4.4, .34, .80)
        side(p, 50.0, -1.4, 4.4, 16.66, 17.0, V + "front", LEFT)
        lip(p, 50.0, 54.0, 17.0, -1.4)
    with S.part("supper room, floor over the river", floor=2) as p:
        p.rng = random.Random(42)
        planks(p, 54.0, 58.45, 17.0, -1.4, 4.4, .34, .74); lip(p, 54.0, 58.45, 17.0, -1.4)
        splinters(p, 58.45, 17.0, -1.4, 3.6, random.Random(9), 1, (.45, 1.0))
        timber(p, (58.72, -1.22, 16.86), (59.22, -1.22, 15.55), .24, V + "plank_c", .10, hl=False)
    with S.part("supper room, joists under the floor", **ROOM) as p:
        for y in (-.9, .5, 1.9, 3.3):
            p.box(53.0, 58.5 + .2 * math.sin(y * 5), y - .13, y + .13, 16.44, 16.64, BEAM_D, skip="kt")
    with S.part("supper room, back wall", **ROOM) as p:
        p.rng = random.Random(43)
        boards(p, 50.0, 57.2, 17.0, 22.3, 4.4, BOARDS, .56, much=.6)
        patch(p, [(50, 22.3), (50, 20.9), (53.5, 21.35), (57.2, 21.5), (57.2, 22.3)], 4.4, GLOOM, .03)
        beam(p, 50, 57.2, 4.24, 4.4, 17.0, 17.24, BEAM_D, much=.5)
        window(p, 50.85, 53.0, 18.55, 20.75, 4.36, 5, 4)
        for a, b in ((.06, .30), (.40, .50)):                              # the moon stands behind it: two hard bands of light on its paper
            w = 2.15
            patch(p, [(50.85 + w * a, 18.55), (50.85 + w * b, 18.55), (50.85 + w * min(1, b + .48), 20.75), (50.85 + w * (a + .48), 20.75)], 4.36, V + "moonpane", .03)
        side_boards(p, 50.05, 1.35, 4.4, 17.0, 22.2, RIGHT, DARK_BOARDS, .5)
        side_boards(p, 49.98, 1.2, 4.4, 16.7, 22.2, LEFT, DARK_BOARDS, .5)
        side(p, 50.05, -1.2, 1.35, 21.0, 22.2, V + "board_d", RIGHT); side(p, 49.98, -1.2, 1.35, 21.0, 22.2, V + "board_d", LEFT)
        rafters(p, 50.0, 57.3, -1.3, 4.4, 22.2, 22.2, 1.0, .24, .14)
    with S.part("supper room, posts", sun=0) as p:
        p.rng = random.Random(44)
        beam(p, 49.9, 50.28, -1.36, -1.0, 17.0, 21.8, BEAM_B, skip="kbt"); beam(p, 56.95, 57.35, -1.36, -1.0, 17.0, 21.8, BEAM_B, skip="kbt")
        beam(p, 49.8, 57.6, -1.42, -1.0, 21.8, 22.2, BEAM)
        beam(p, 57.0, 57.3, 4.1, 4.4, 17.0, 22.2, BEAM_D, skip="kbt")
    with S.part("supper room, moonlight", line=0, floor=1, **ROOM) as p:
        q = lambda a, b: (51.35 + (2.35 + .35 * b) * a + .85 * b, 3.5 - 4.4 * b, 17.012)
        for i in range(4):
            for j in range(3):
                a0, a1, b0, b1 = (i + .06) / 4, (i + .94) / 4, (j + .06) / 3, (j + .94) / 3
                face(p, [q(a0, b0), q(a1, b0), q(a1, b1), q(a0, b1)], V + "moonfloor", UP)


def bowl(p, x, y, z, mat, inside, q=1.0):
    r, h = .24 * q, .22 * q
    face(p, [(x - r, y, z + h), (x + r, y, z + h), (x + r * .52, y, z), (x - r * .52, y, z)], mat)
    face(p, [(x + r * math.cos(i * math.tau / 10), y + r * math.sin(i * math.tau / 10) * .9, z + h) for i in range(10)], inside, UP)


def supper_things(S):
    with S.part("supper, stools", **ROOM) as p:
        for u, y in ((51.75, 3.35), (53.0, 3.4), (54.6, 3.35), (55.8, 3.4)):
            p.box(u - .32, u + .32, y - .22, y + .22, 17.50, 17.60, BEAM, skip="kb")
            for q in (-.24, .24):
                p.box(u + q - .04, u + q + .04, y - .18, y - .10, 17.0, 17.50, BEAM_D, skip="kbt")
    with S.part("supper, table", **ROOM) as p:
        p.rng = random.Random(46)
        x0, x1, y0, y1, z = 51.05, 56.35, 1.5, 3.0, 17.95
        for i in range(3):
            a, b = y0 + (y1 - y0) * i / 3, y0 + (y1 - y0) * (i + 1) / 3
            face(p, [(x0 + .05 * (i == 1), a, z), (x1 - .04 * (i == 2), a, z), (x1 - .04 * (i == 2), b - .025, z), (x0 + .05 * (i == 1), b - .025, z)], V + ("beam_hl", "plank_c", "beam_hl")[i], UP)
        beam(p, x0, x1, y0 - .02, y0 + .06, z - .17, z - .001, BEAM, skip="kt")
        for u in (x0 + .28, x1 - .28):
            beam(p, u - .1, u + .1, y0 + .10, y0 + .26, 17.0, z - .17, BEAM_B, much=.5, skip="kbt")
            p.box(u - .08, u + .08, y1 - .3, y1 - .16, 17.0, z - .05, BEAM_D, skip="kbt")
        beam(p, x0 + .38, x1 - .38, y0 + .16, y0 + .22, 17.26, 17.38, BEAM_D, much=.4, skip="k")
    with S.part("supper, laid for five", line=.8, **ROOM) as p:
        z = 17.955
        for i, (u, y) in enumerate(((51.75, 1.95), (52.8, 2.55), (53.9, 1.95), (54.8, 2.55), (55.7, 1.95))):
            bowl(p, u, y, z, V + ("ware_a", "ware_b", "ware_c", "ware_b", "ware_a")[i], V + "sheet" if i == 2 else BLACK)
            for d in (0, .07):
                face(p, [(u + .34, y - .22 + d, z + .012), (u + .66, y - .28 + d, z + .012), (u + .66, y - .25 + d, z + .012), (u + .34, y - .19 + d, z + .012)], V + "straw", UP)
        p.lathe(53.35, 2.72, [(.15, z), (.17, z + .16), (.08, z + .40), (.09, z + .52)], V + "ware_a", 8)
        p.lathe(52.22, 2.2, [(.065, z), (.075, z + .15)], V + "ware_b", 7)
    with S.part("supper, shelf", **ROOM) as p:
        p.rng = random.Random(47)
        beam(p, 53.95, 56.65, 4.02, 4.36, 19.28, 19.40, BEAM, much=.5, skip="k")
        for u in (54.2, 56.4):
            p.extrude([(4.36, 18.98), (4.36, 19.28), (4.10, 19.28)], "yz", u - .05, u + .05, BEAM_D)
        for u, q, c in ((54.3, 1, "ware_a"), (54.78, 1.2, "ware_c"), (55.3, .9, "ware_d"), (55.8, 1.3, "ware_a"), (56.32, 1, "blind_a")):
            p.lathe(u, 4.18, [(.09 * q, 19.40), (.17 * q, 19.40 + .13 * q), (.15 * q, 19.40 + .26 * q), (.08 * q, 19.40 + .34 * q)], V + c, 7, caps=False)
    with S.part("supper, the sheet with the hat", line=.7, **ROOM) as p:
        patch(p, [(54.72, 19.92), (55.70, 19.90), (55.72, 21.12), (54.70, 21.14)], 4.36, V + "sheet", .02)
        p.wire([(a, 4.33, b) for a, b in ((54.72, 19.92), (55.70, 19.90), (55.72, 21.12), (54.70, 21.14), (54.72, 19.92))], .7)
        patch(p, [(54.83, 20.40), (55.17, 20.72), (55.25, 20.72), (55.59, 20.40), (55.42, 20.34), (55.00, 20.34)], 4.36, BEAM_D, .03)
    S.figure("steam of the third bowl", "village_steam", 53.9, 1.85, 18.18, 1.25, dict(mid=V + "steam"))
    S.shine(53.9, 1.95, 18.7, 1.0, V + "moon_glow", .16)


def supper_roof(S):
    x0, x1, y0, ym, y1, ze, zr = 49.3, 56.7, -2.3, 1.6, 5.5, 22.1, 24.9
    xb = 50.0                                                              # where the boards under it close its left end
    sag = .22
    Y = lambda t: ym + (y0 - ym) * t
    Z = lambda t: zr + (ze - zr) * t - sag * math.sin(math.pi * t)
    with S.part("supper roof, tiles", line=.9) as p:
        p.rng = random.Random(51)
        clay(p, (x0, y0, ze), (x1, y0, ze), (x1, ym, zr), (x0, ym, zr), 7, 16, sag)
        face(p, [(x0, y1, ze), (x1, y1, ze), (x1, ym, zr), (x0, ym, zr)], V + "tile_c", (0, 1, 1))
        w = (x1 - x0) / 16
        for i, (t0, t1) in enumerate(((0, .86), (0, .55), (.10, .42), (0, .24))):      # the torn side: every row ends somewhere else
            a = x1 + w * i
            clay(p, (a, Y(t1), Z(t1)), (a + w, Y(t1), Z(t1)), (a + w, Y(t0), Z(t0)), (a, Y(t0), Z(t0)), max(1, round(7 * (t1 - t0))), 1, 0, caps=False)
    with S.part("supper roof, underneath", line=.8, **ROOM) as p:
        rafters(p, x0 + .1, x1 + .3, y0 + .05, -1.0, ze - .12, ze + .5, .7)
        face(p, [(xb, y0, ze - .14), (xb, ym, zr - .14), (x1 + .4, ym, zr - .14), (x1 + .4, y0, ze - .14)], BLACK, DOWN)
        face(p, [(xb, y1, ze - .14), (xb, ym, zr - .14), (x1 + .4, ym, zr - .14), (x1 + .4, y1, ze - .14)], BLACK, DOWN)
        face(p, [(x1 + .3, y0 + .3, ze + .1), (x1 + .3, y1, ze + .1), (x1 + .3, ym, zr - .1)], BLACK, RIGHT)
    with S.part("supper roof, bare rafters", sun=0) as p:
        p.rng = random.Random(52)
        for u, t in ((57.25, .99), (57.95, .76), (58.65, .92), (59.3, .47)):
            timber(p, (u, Y(0), Z(0) - .16), (u + .05, Y(t), Z(t) - .16), .18, BEAM, see=(0, -1, .6))
        timber(p, (56.6, ym, zr - .16), (59.75, ym - .02, zr - .30), .26, BEAM_B)
        timber(p, (56.7, Y(.52), Z(.52) - .06), (58.95, Y(.52), Z(.52) - .14), .14, BEAM)
        patch(p, [(57.35, 22.9), (57.78, 22.74), (57.68, 22.26), (57.25, 22.42)], -1.55, V + "tile_a", 0)            # one tile hangs
        p.wire([(a, -1.562, b) for a, b in ((57.35, 22.9), (57.78, 22.74), (57.68, 22.26), (57.25, 22.42), (57.35, 22.9))], .8)
    with S.part("supper roof, gable") as p:
        for a, b in ((y0, ym), (y1, ym)):
            mid = ((a + b) / 2, (ze + zr) / 2 - sag)
            for (ya, za), (yb, zb) in zip([(a, ze), mid], [mid, (b, zr)]):
                v = x0 - .05
                face(p, [(v, ya, za - .34), (v, yb, zb - .34), (v, yb, zb - .02), (v, ya, za - .02)], BEAM, LEFT)
                face(p, [(v, ya, za - .16), (v, yb, zb - .16), (xb, yb, zb - .16), (xb, ya, za - .16)], BEAM_D, DOWN)      # brown boards under what hangs out there, not one black sheet
                face(p, [(v - .01, ya, za - .06), (v - .01, yb, zb - .06), (v - .01, yb, zb + .06), (v - .01, ya, za + .06)], RIDGE, LEFT)
                face(p, [(x0 + .16, ya, za + .06), (x0 + .16, yb, zb + .06), (v, yb, zb + .06), (v, ya, za + .06)], RIDGE_HL, UP)
        face(p, [(50.0, -.9, 22.2), (50.0, 4.4, 22.2), (50.0, ym, zr - .4)], V + "board_c", LEFT)
    with S.part("supper roof, ridge", sun=0) as p:
        ridge(p, (x0 + .1, ym, zr), (57.0, ym, zr), .25, .9, ends=(1, 0), fine=4)
        ribbon(p, [(57.1, ym, zr - .02), (57.7, ym, zr - .06), (58.3, ym, zr - .14)], .22, .22, RIDGE, RIDGE_HL, .4, (0, 0))


# ================================================================== the open storeys of the fallen half
SKEW = Matrix(((1, -.16, 0, -.18), (0, 1, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))


def storeys(S):
    with S.part("storeys, back wall", **ROOM) as p:
        p.rng = random.Random(61)
        boards(p, 53.0, 58.2, 2.4, 7.72, 3.8, BOARDS, .55, much=.6)
        torn = lambda z0, z1, w, n, s: [(58.2 + random.Random(s + i).uniform(-.35, .35), z0 + (z1 - z0) * i / n) for i in range(n + 1)]
        for z0, z1, a, b, s in ((8.0, 12.9, "paper_a", "paper_b", 3), (12.9, 16.66, "paper_c", "paper_d", 5)):
            patch(p, [(53, z1), (53, z0)] + torn(z0, z1, .3, 6, s), 3.8, V + a, .006)
            for i in range(9):                                             # its pattern: faint stripes
                x = 53.35 + .56 * i
                patch(p, [(x, z0), (x + .13, z0), (x + .13, z1), (x, z1)], 3.8, V + b, .012)
        side_boards(p, 53.0, -1.12, 3.8, 6.0, 12.7, RIGHT, DARK_BOARDS, .5)
        beam(p, 53, 58.6, 3.62, 3.8, 7.62, 8.0, BEAM_D, much=.5); beam(p, 53, 58.6, 3.62, 3.8, 16.3, 16.66, BEAM_D, much=.5)
        timber(p, (53, 3.66, 13.75), (58.5, 3.66, 11.0), .30, BEAM_D, .12, much=.5)
        window(p, 55.95, 57.45, 9.0, 10.95, 3.74, 3, 4); window(p, 54.05, 55.35, 14.5, 15.85, 3.74, 3, 3)
        patch(p, [(53.75, 12.9), (54.72, 12.9), (54.55, 12.2), (54.30, 12.42), (54.18, 11.62), (53.98, 12.35)], 3.8, V + "board_b", .02)      # where the paper hangs off in strips
        patch(p, [(54.18, 11.62), (54.30, 12.42), (54.62, 11.75), (54.42, 11.30)], 3.8, V + "paper_b", .03)
        patch(p, [(53.02, 8.0), (53.95, 8.0), (53.78, 8.55), (53.55, 8.35), (53.32, 9.25), (53.02, 9.0)], 3.8, V + "board_b", .02)
    with S.part("storeys, posts", sun=0) as p:
        p.rng = random.Random(62)
        timber(p, (58.62, 2.0, WATER), (58.42, 2.0, 16.6), .36, BEAM_B, ends=False)
        timber(p, (58.25, 3.62, 2.4), (58.25, 3.62, 16.3), .30, BEAM_D, ends=False)
        timber(p, (58.4, 1.72, 5.3), (56.5, 1.72, 7.7), .22, BEAM, .16); timber(p, (58.35, 1.72, 13.9), (56.9, 1.72, 16.55), .22, BEAM, .16)
    r = random.Random(63)
    with S.part("storeys, first open floor", sun=0, floor=2) as p:
        p.rng = random.Random(64)
        p.move = SKEW                                                      # further back it ends further left: nothing of it looks out behind the corner post
        planks(p, 55.1, 58.75, 8.0, -1.15, 3.7, .30, .74); lip(p, 55.1, 58.75, 8.0, -1.15)
        splinters(p, 55.1, 8.0, -1.15, 3.6, r, -1, (.3, .95), 0, .24)
        under(p, 55.1, 58.55, 7.70, -1.1, 3.6)
        p.move = Matrix.Identity(4)
        beam(p, 53.0, 53.6, -1.1, -.8, 7.70, 7.98, BEAM, much=.5)
        timber(p, (54.98, -1.0, 7.75), (54.5, -1.0, 6.75), .20, V + "plank_c", .1, hl=False)
    with S.part("storeys, second open floor", sun=0, floor=2) as p:
        p.move = SKEW
        slab(p, 53.0, 14.0, 57.0, 12.0, -1.15, 3.6, 65, below=True)
        splinters(p, 57.0, 12.0, -1.15, 3.5, r, 1, (.3, .9), -.5, .24)
        p.move = Matrix.Identity(4)
    with S.part("storeys, sunk floor", sun=0, floor=1) as p:
        slab(p, 53.1, 4.95, 57.15, 2.925, -1.2, 3.0, 66, .30, below=True)
    with S.part("storeys, dark under the sunk floor", line=0, **ROOM) as p:
        face(p, [(53.0, 1.4, WATER), (58.6, 1.4, WATER), (58.6, 1.4, 2.2), (57, 1.4, 2.7), (53, 1.4, 4.7)], GLOOM)
    with S.part("storeys, stone foot", sun=0) as p:
        p.rng = random.Random(67)
        courses(p, 53.1, -1.19, 3.8, 3.2, 5.55); side(p, 53.1, -1.19, 3.8, 5.55, 6.0, BEAM_D, RIGHT); face(p, [(52.9, -1.19, 6.0), (53.1, -1.19, 6.0), (53.1, 3.8, 6.0), (52.9, 3.8, 6.0)], BEAM_D, UP)      # the end of the mill's stone foot; it reaches to 53.1
        stone(p, 53.0, 55.4, WATER, 3.2, -1.12, .66, BLOCKS, .30, fine=.35, long=1.35); courses(p, 55.4, -1.12, 1.4, 1.4, 3.2)
        face(p, [(53, -1.12, 3.2), (55.4, -1.12, 3.2), (55.4, 1.4, 3.2), (53, 1.4, 3.2)], V + "block_c", UP)
        stone(p, 55.42, 57.1, WATER, 1.4, -1.05, .66, DARK_BLOCKS, .35, fine=.3, long=1.25); courses(p, 57.1, -1.05, 1.4, WATER, 1.4)
        face(p, [(55.4, -1.05, 1.4), (57.1, -1.05, 1.4), (57.1, 1.4, 1.4), (55.4, 1.4, 1.4)], V + "block_c", UP)
        mossy(p, 53, 57.1, WATER, WATER + .4, -1.15, dots=.5)
        timber(p, (53.9, -1.0, 3.2), (53.9, -1.0, 4.35), .26, BEAM); timber(p, (56.6, -.95, 1.4), (56.35, -.95, 3.05), .24, BEAM)


def courses(p, x, y0, y1, z0, z1, h=.66):
    """The end of a stone wall: worn blocks, seen from the right."""
    side(p, x, y0, y1, z0, z1, V + "joint", RIGHT)
    n, r = max(1, round((z1 - z0) / h)), p.rng
    for i in range(n):
        a, b = z0 + (z1 - z0) * i / n + .025, z0 + (z1 - z0) * (i + 1) / n - .025
        m = y0 + (y1 - y0) * r.uniform(.35, .65)
        for c, d in ((y0, m), (m, y1)):
            q = .09
            face(p, [(x + .012, c + .025 + u, v) for u, v in ((q, a), (d - c - .05 - q, a), (d - c - .05, a + q), (d - c - .05, b - q), (d - c - .05 - q, b), (q, b), (0, b - q), (0, a + q))], V + r.choice(("block_d", "block_d", "block_c")), RIGHT)


def storey_things(S):
    with S.part("storeys, things", **ROOM) as p:
        p.rng = random.Random(71)
        beam(p, 55.0, 55.8, 3.05, 3.6, 8.0, 10.2, BEAM, skip="kb")                       # a cupboard, one drawer pulled out
        for i in range(4):
            z = 8.18 + .48 * i
            patch(p, [(55.08, z), (55.72, z), (55.72, z + .42), (55.08, z + .42)], 3.05, V + "board_b", .012)
            p.wire([(a, 3.03, b) for a, b in ((55.08, z), (55.72, z), (55.72, z + .42), (55.08, z + .42), (55.08, z))], .6)
            patch(p, [(55.33, z + .19), (55.47, z + .19), (55.47, z + .24), (55.33, z + .24)], 3.05, V + "straw", .03)
        p.box(55.08, 55.72, 2.75, 3.04, 9.14, 9.50, BEAM, skip="kb", top=BLACK)
        beam(p, 55.95, 57.65, 3.40, 3.48, 15.74, 15.84, BEAM, much=.3, hl=False)          # a robe spread out on its bar
        robe = [(55.98, 15.72), (57.62, 15.72), (57.64, 14.86), (57.22, 14.80), (57.34, 13.02), (56.80, 12.94), (56.28, 13.00), (56.38, 14.80), (55.96, 14.84)]
        patch(p, robe, 3.40, V + "indigo", .02)
        p.wire([(a, 3.37, b) for a, b in robe + robe[:1]], .9)
        patch(p, [(56.60, 15.72), (57.00, 15.72), (56.80, 15.02)], 3.40, BEAM_D, .03)          # open at the neck, one side over the other
        for L in ([(56.50, 15.72), (56.60, 15.72), (56.98, 14.42), (56.88, 14.38)], [(57.10, 15.72), (57.00, 15.72), (56.76, 14.96), (56.82, 14.80)]):
            patch(p, L, 3.40, V + "indigo_mark", .036)
        patch(p, [(56.39, 14.42), (57.21, 14.42), (57.22, 14.20), (56.38, 14.20)], 3.40, V + "mk_cloth_d", .036)      # its sash, and one fold
        patch(p, [(56.74, 14.20), (56.80, 14.20), (56.72, 12.95), (56.62, 12.96)], 3.40, V + "mk_cloth_d", .036)
        for a, b in ((55.98, 56.37), (57.23, 57.62)):
            patch(p, [(a, 14.90), (b, 14.90), (b, 14.97), (a, 14.97)], 3.40, V + "indigo_mark", .03)
        patch(p, [(56.29, 13.14), (57.33, 13.16), (57.33, 13.23), (56.30, 13.21)], 3.40, V + "indigo_mark", .04)
    with S.part("storeys, chest", sun=0, floor=1) as p:                                          # it slid down the floor
        p.move = Matrix.Translation((55.25, 0, 3.875)) @ Matrix.Rotation(math.atan(.5), 4, "Y")
        p.rng = random.Random(72)
        beam(p, 0, 1.2, 1.2, 1.9, .02, .5, BEAM, skip="kbt")                                      # empty: its lid is thrown back, a sleeve hangs out
        face(p, [(.05, 1.88, .10), (1.15, 1.88, .10), (1.15, 1.88, .50), (.05, 1.88, .50)], BLACK)
        for a, b, c, d in ((0, 1.2, 1.2, 1.27), (0, .06, 1.2, 1.9), (1.14, 1.2, 1.2, 1.9)):
            face(p, [(a, c, .5), (b, c, .5), (b, d, .5), (a, d, .5)], BEAM_B, UP)
        face(p, [(.06, 1.27, .44), (1.14, 1.27, .44), (1.14, 1.9, .44), (.06, 1.9, .44)], BLACK, UP)
        face(p, [(-.04, 1.90, .50), (1.24, 1.90, .50), (1.24, 2.16, 1.14), (-.04, 2.16, 1.14)], BEAM_D, FRONT)
        p.box(-.04, 1.24, 2.10, 2.24, 1.10, 1.20, BEAM_B, skip="kb")
        L = [(.30, .53), (.66, .53), (.74, .20), (.80, -.06), (.52, -.12), (.40, .16)]
        patch(p, L, 1.2, V + "indigo", .03); p.wire([(a, 1.155, b) for a, b in L + L[:1]], .7)
        patch(p, [(.775, .02), (.80, -.06), (.52, -.12), (.495, -.04)], 1.2, V + "indigo_mark", .036)


def lamp(S, name, x, y, z, h, burns, when):
    """A small paper lantern like the kit's, with few triangles. Out it is only dark red paper."""
    r, top, n = h * .36, z - .22 * h, 10
    low = top - h
    with S.part(name, sun=0, cast=0, when=when) as p:
        p.lathe(x, y, [(r * q, top - h * t) for q, t in ((.62, 1), (.94, .87), (1, .55), (.96, .16), (.62, 0))], V + ("lan" if burns else "lan_out"), n, caps=False)
        for a in (top, low - .08 * h):
            p.box(x - r * .56, x + r * .56, y - r * .56, y + r * .56, a, a + .09 * h, V + "lan_rib", skip="k")
        at = lambda u, t, o: (x + r * u, y - r * math.sqrt(max(.02, 1 - u * u)) - o, top - h * t)
        for w, k, t, m, row, o in ((.88, .42, .52, 12, "then_red", .03), (.64, .32, .57, 12, "then_lit", .05), (.36, .18, .62, 8, "then_hot", .07)) if burns else ():
            face(p, [at(w * math.cos(i * math.tau / m), t + k * math.sin(i * math.tau / m), o) for i in range(m)], V + row)
        for u in (-.62, .62) if burns else (-.62, 0, .62):
            p.wire([at(u * q, t, .09 if burns else .02) for q, t in ((.62, .01), (.98, .28), (.98, .72), (.62, .99))], .5)
        p.extrude([(x - .035 * h, low - .06 * h), (x + .035 * h, low - .06 * h), (x + .08 * h, low - .48 * h), (x - .08 * h, low - .48 * h)][::-1], "xz", y - .04 * h, y + .04 * h, V + ("lan" if burns else "lan_out"), back=False)


def lamps(S):
    """One in every hole she has to find in the turned room: there they burn, in the other one they are out."""
    for i, (x, z, h, up) in enumerate(((55.4, 7.35, .8, .35), (53.95, 11.6, .85, 1.75), (57.95, 15.3, .85, 1.35), (55.6, 16.35, .7, .30))):
        lamp(S, f"lamp {i} out", x, .9, z, h, False, 1); lamp(S, f"lamp {i} lit", x, .9, z, h, True, 2)
        with S.part(f"lamp {i}, its string", line=0, cast=0) as p:
            face(p, [(x - .025, .9, z - .15), (x + .025, .9, z - .15), (x + .025, .9, z + up), (x - .025, .9, z + up)], V + "line")
        S.shine(x, .5, z - .75 * h, h * 2.3, V + "lan_glow", .34, when=2); S.shine(x, .45, z - .75 * h, h * 1.05, V + "glow", .42, when=2)


# ================================================================== D1: the roof that slid into the river
def fallen_roof(S):
    H = lambda x: 3 - .5 * (x - 57)
    x0, x1 = 56.95, 66.2                                                   # before the first stones of the road, not in between them
    with S.part("fallen roof, tiles", floor=1, line=.55) as p:
        p.rng = random.Random(81)
        tiles_down(p, x0, H(x0), x1, H(x1), -1.70, 2.6, 8, 5)
        p.box(x1 - .04, x1 + .08, -1.72, 2.6, H(x1) - .15, H(x1) - .01, RIDGE, skip="kl"); p.box(x1 - .10, x1 + .02, -1.68, 2.6, H(x1) - .28, H(x1) - .15, BLACK, skip="kl")      # its lowest row ends in one pale strip
    with S.part("fallen roof, verge", sun=0) as p:
        p.rng = random.Random(82)
        timber(p, (x0, -1.62, H(x0) - .36), (64.9, -1.62, H(64.9) - .36), .36, BEAM, .10, ends=False)
        verge(p, x0, H(x0), x1, H(x1), -1.72, 18, .02)
    with S.part("fallen roof, dark under it", line=0, **ROOM) as p:
        face(p, [(57, .9, H(57) - .15), (65.9, .9, H(65.9) - .15), (65.9, .9, WATER - .1), (57, .9, WATER - .1)], GLOOM)
        face(p, [(57, -1.6, H(57) - .12), (66, -1.6, H(66) - .12), (66, 2.6, H(66) - .12), (57, 2.6, H(57) - .12)], BLACK, DOWN)
    with S.part("fallen roof, props", sun=0) as p:
        p.rng = random.Random(83)
        for i, x in enumerate((58.6, 60.7, 62.5)):
            pile(p, x, -1.3, WATER, H(x) - .5, .26, BEAM, (-.2, .15, -.25)[i], .35)
        timber(p, (59.0, -.4, H(59) - .62), (61.6, -.4, WATER), .18, BEAM_D, .14)
    with S.part("fallen roof, ridge at its back", sun=0) as p:
        ribbon(p, smooth([(57.2, 2.68, H(57.2)), (60, 2.68, H(60) - .05), (63.5, 2.68, H(63.5) - .02), (65.2, 2.68, H(65.2) + .12), (65.9, 2.68, H(65.9) + .55), (66.1, 2.68, H(66.1) + 1.05)], 2), .26, .24, RIDGE, RIDGE_HL, .62, (0, 1))
    with S.part("fallen roof, timbers in the river", sun=0) as p:
        p.rng = random.Random(84)
        timber(p, (60.5, 5.4, WATER), (59.6, 5.4, 3.6), .40, BEAM_D); timber(p, (63.4, 6.5, WATER), (64.6, 6.5, 1.8), .34, BEAM_D); timber(p, (66.2, 5.6, WATER), (65.9, 5.6, .5), .34, BEAM_D)
        timber(p, (58.4, 5.0, 3.0), (64.9, 6.0, .9), .26, BEAM_D)
    with S.part("fallen roof, green", sun=0, line=.6) as p:
        bush(p, 57.9, -1.78, 2.15, .55, .34, 9, .32, 41)
