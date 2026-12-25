"""The department store: a train carriage lies in its roof. REBUILD=1 art/place.sh store

Its grid is game/rooms/store_01.json. x and height are the cells of the room, height 0 is the street on the left.
The elevated railway used to end on the roof of this house. A carriage ran through the buffer, broke through the glass roof and came to rest
with its front on the roof terrace and its tail on the gallery. Since then it rains through the hole into the fountain.
The way: street, hall, light well, glass lift, back over the gallery, up through the inside of the carriage to the terrace with the Ferris
wheel, back over the carriage's own roof, over the hole and out along the platform of the railway.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Matrix, Vector

from parts import KANA, canopy, crate, drinks, gantry, letters, neon, plant, runner, sag, shutter, smooth, stroke, word
from place_kit import RIM, Place, arc, bend, circle, rect, rounded

KANA["デ"] = (((.14, .92), (.63, .92)), ((.04, .60), (.82, .60)), ((.46, .60), (.40, .24), (.16, .00)), ((.77, .99), (.83, .85)), ((.97, .99), (1.03, .85)))
KANA["パ"] = KANA["パ"][:2] + tuple(tuple((.88 + .115 * math.cos(math.pi * (i / 9 + h)), .93 + .115 * math.sin(math.pi * (i / 9 + h))) for i in range(10)) for h in (0, 1))      # its ring is round

S = Place("store", seed=47, palette="station")
S.wide(80)
S.mirror(-4, 84, -5, 24, deep=9.0)
S.doors(0, 80, 15)
S.dry(8, 26, 13.9, -8, 12)                                                 # the front building
S.dry(26, 32, 16.9, -8, 1.7); S.dry(32, 38, 14.9, -8, 1.7)                 # the carriage: the rain only knows level roofs
S.dry(38, 52, 13.9, -8, 1.7)                                               # the rest of it, and the steel plates over it. Behind them it rains in
S.dry(26, 38, 13.9, 1.7, 12)                                               # what is left of the glass roof
S.dry(57, 86, 13.9, -8, 12)                                                # the right building
S.dry(66, 72, 18.9, -1.0, 4.4)                                             # the canopy of the platform
F, LANE = -1.5, 4.6                                                        # the front of all floors, the end of the lane
WALL, SHOP, SIDE = 11.0, 8.2, 9.0                                          # the back wall of the well, of the right wing, of the hall
HALL, POOL, GAL, ROOF, STATION = 1, -1, 7, 14, 15
SUN = 0.80 / 0.92                                                          # how far to the right a ray of light comes from, for every cell of height
GROUND = [(-9, 0), (8, 0), (11, HALL), (24, HALL), (26, 0), (35, 0), (38, 1), (40, 1), (43, 0), (45, 0), (48, POOL), (58, POOL), (58, 0), (76, 0)]
FOOT = [(-9, 0), (8, 0), (11, HALL), (24, HALL), (26, 0), (45, 0), (48, POOL), (58, POOL), (58, 0), (76, 0)]          # the same without the fallen slab
# The ragged ends of the floors at the two gaps, from the front edge into the depth (x, y). Every one leans back along the line of sight of
# somebody who stands on the other side: so in the picture the floor ends where she can stand, and nothing behind it seems to reach further.
STUB_END = [(49, F), (49, 0.0), (48.55, 1.0), (48.45, 1.7), (48.0, 2.5), (47.9, 3.4), (47.45, LANE)]
GAL_END = [(53, F), (53, 0.1), (53.4, 1.0), (53.42, 1.8), (53.85, 2.6), (53.85, 3.5), (54.2, LANE)]
LINE_END = [(57, F), (57, 0.0), (57.35, 0.8), (57.45, 1.7), (57.85, 2.5), (57.9, 3.5), (58.05, 4.4)]
BED_END = [(58.05, 4.4), (58.6, 5.3), (58.65, 6.3), (59.2, 7.2), (59.3, 8.3), (59.9, 9.8)]
TILT = math.atan2(7, 21)
CAR = Matrix.Translation((26, 0, ROOF)) @ Matrix.Rotation(TILT, 4, "Y")    # the carriage is built level: u along its floor from the front, v up from it
C, N = math.cos(TILT), math.sin(TILT)
LONG = math.hypot(7, 21)


def at(line, x):
    for (a, b), (c, d) in zip(line, line[1:]):
        if a <= x <= c and c > a:
            return b + (d - b) * (x - a) / (c - a)
    return line[-1][1] if x > line[-1][0] else line[0][1]


def piece(line, x0, x1):
    return [(x0, at(line, x0))] + [q for q in line if x0 < q[0] < x1] + [(x1, at(line, x1))]


# ================================================================== light and shadow, as patches one can see through
def cut(q, x0, x1, z0, z1):
    """What of a convex shape lies inside a rectangle."""
    for k, lim, s in ((0, x0, 1), (0, x1, -1), (1, z0, 1), (1, z1, -1)):
        out = []
        for a, b in zip(q, q[1:] + q[:1]):
            u, v = s * (a[k] - lim), s * (b[k] - lim)
            if u >= 0:
                out.append(a)
            if u * v < 0:
                t = u / (u - v)
                out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
        q = out
    return q


def slanted(p, x, w, y, x0, x1, z0, z1, mat="hall_sun", lift=0.02):
    """A broad slanted band of light on a wall, from floor to ceiling. x: its left end at the foot of the wall. It ends where the wall ends."""
    q = cut([(x, z0), (x + w, z0), (x + w + SUN * (z1 - z0), z1), (x + SUN * (z1 - z0), z1)], x0, x1, z0, z1)
    if len(q) > 2:
        p.mark(q, y, mat, lift)


def shaded(p, y, x0, x1, z0, z1, bands, mat="store_shade", lift=0.02):
    """The other way round: the wall lies in the shade, but for slanted bands of light. bands: (left end at the foot, how wide)."""
    k, h = SUN * (z1 - z0), z1 - z0
    edges = [x0 - k - 1] + [q for x, w in sorted(bands) for q in (x, x + w)] + [x1 + 1]
    for a, b in zip(edges[::2], edges[1::2]):
        q = cut([(a, z0), (b, z0), (b + k, z1), (a + k, z1)], x0, x1, z0, z1)
        if len(q) > 2:
            p.mark(q, y, mat, lift)


def lit_wall(p, x, y, z0, top, w, x0=-99, x1=99):
    """What a lamp close to a wall lays on it: an arch that opens towards the floor."""
    q = [(x + w * i / 12, top - (top - z0) * (i / 12) ** 2) for i in range(12, -13, -1)]
    q = [(min(max(a, x0), x1), b) for a, b in q]
    p.mark([q[-1]] + q[:-1], y, "hall_pool", 0.022)


def lit_floor(p, x, y, z, a=3.0, b=2.5, line=None):
    """And on the floor below it. line: the ground, where it is a slope."""
    h = (lambda u: at(line, u)) if line else (lambda u: z)
    p.poly([(x + a * math.cos(math.tau * i / 28), y + b * math.sin(math.tau * i / 28), h(x + a * math.cos(math.tau * i / 28)) + 0.012) for i in range(28)], "hall_pool")


def shine(p, x, y, z, foot, w=2.2, wide=5.6, mat="hall_cone"):
    """The light in the air under a lamp."""
    p.mark([(x - wide / 2, foot), (x + wide / 2, foot), (x + w / 2, z), (x - w / 2, z)], y, mat)


def lamp(p, x, y, z, hang, w=2.3):
    """A strip light on two rods."""
    p.box(x - w / 2, x + w / 2, y - 0.17, y + 0.17, z, z + 0.15, "frame"); p.box(x - w / 2 + 0.07, x + w / 2 - 0.07, y - 0.12, y + 0.12, z - 0.11, z, "lamp")
    for s in (-1, 1):
        p.box(x + s * w * 0.34 - 0.025, x + s * w * 0.34 + 0.025, y - 0.025, y + 0.025, z + 0.15, hang, "frame")


def globe(p, x, y, z, hang, r=0.42):
    """The round lamps of the house: a ball of milk glass in a brass ring."""
    p.lathe(x, y, [(r * math.cos(math.radians(a)), z + r * math.sin(math.radians(a))) for a in (-80, -50, -22, 6, 34)], "lamp", 18)
    p.lathe(x, y, [(r * 0.90, z + r * 0.50), (r * 0.62, z + r * 1.0), (r * 0.22, z + r * 1.25)], "hall_gold", 18)
    p.box(x - 0.03, x + 0.03, y - 0.03, y + 0.03, z + r * 1.2, hang, "frame")


# ================================================================== the pieces every floor is made of
def red_line(p, line, drop=0.40, thick=0.17, mat="hall_red"):
    """The stripe of the railway, on its platform only."""
    p.mark([(x, z - drop) for x, z in line] + [(x, z - drop - thick) for x, z in line[::-1]], F, mat, 0.01)


def house_edge(p, line, bed=False, gone=(), y=F, seed=0):
    """The edge every floor of this house has: under the pale rim a thin brass line and a row of small mint tiles, on a dark band. Only the
    railway and the carriage have a red stripe. bed: the front is not dark itself. gone: (from, to), where the tiles have fallen off."""
    dice = random.Random(round(100 * line[0][0]) + seed)
    band = lambda a, b, mat, lift: p.mark([(x, z - a) for x, z in line] + [(x, z - b) for x, z in line[::-1]], y, mat, lift)
    if bed:
        band(RIM, 0.64, "lab_edge", 0.006)
    band(0.205, 0.265, "store_brass", 0.012)
    for (a, za), (b, zb) in zip(line, line[1:]):
        n = max(1, round((b - a) / 0.30))
        for i in range(n):
            u, v = a + (b - a) * i / n + 0.02, a + (b - a) * (i + 1) / n - 0.02
            if dice.random() < 0.04 or any(c < (u + v) / 2 < d for c, d in gone):
                continue
            p.mark([(q, za + (zb - za) * (q - a) / (b - a) - h) for q, h in ((u, 0.34), (v, 0.34), (v, 0.56), (u, 0.56))], y, "store_mint", 0.012)


def dice_as_before(*how):
    """Draws nothing. Broken bits used to be here, before the tiles: this throws their dice, so that all other wear stays where it is."""
    S.part("never built").chips(*how)


def foundation(name, line, x0, x1, low, first, step=6.0, w=1.05):
    """The dark wall under a floor, set back a little, with pillars."""
    with S.part(name) as p:
        p.below(piece(line, x0, x1), F + 0.20, LANE - 0.2, low, "under")
        x = first
        steps = [a[0] for a, b in zip(line, line[1:]) if b[0] - a[0] < 1e-6]
        while x + w < x1:
            u = next((k + 0.10 for k in steps if x - 0.05 < k < x + w), x)     # a pillar never stands half under a step of the floor
            p.extrude([(u, low), (u + w, low), (u + w, at(line, u + w) - 0.80), (u, at(line, u) - 0.80)], "xz", F + 0.05, F + 0.20, "under", back=False)
            x += step
        for _ in range(round((x1 - x0) * 0.45)):
            u = S.rng.uniform(x0 + 0.3, x1 - 0.3)
            p.drip(u, at(line, u) - 0.84, F + 0.20, min(S.rng.uniform(0.4, 1.7), max(at(line, u) - 0.9 - low, 0.1)), "under_drip")


def ceiling(name, x0, x1, z, y1, beams=(), deep=0.6):
    """What a floor looks like from below: almost black, so the bright wall and the lamps stand out."""
    with S.part(name) as p:
        p.box(x0 - 0.03, x1 + 0.03, F + 0.04, y1, z - 0.10, z + 0.25, "hall_dark", skip="t")
        for x in beams:                                                    # a beam, or (beam, where its front end is)
            x, y0 = x if isinstance(x, tuple) else (x, F + 0.40)
            p.box(x - 0.35, x + 0.35, y0, y1, z - deep, z - 0.10, "hall_dark", skip="t")


def turn_back(p, way, y, w=0.42, mat="hall_red"):
    """An arrow that goes round a corner."""
    stroke(p, way, w, y, mat)
    e, f = way[-1], way[-2]
    d, k = ((e[0] - f[0]) / math.dist(e, f), (e[1] - f[1]) / math.dist(e, f)), 2.0 * w
    p.mark([(e[0] - d[1] * k, e[1] + d[0] * k), (e[0] + d[0] * 1.6 * k, e[1] + d[1] * 1.6 * k), (e[0] + d[1] * k, e[1] - d[0] * k)], y, mat)


def along(p, a, b, w, y, mat):
    turn_back(p, [a, b], y, w, mat)


def shadow(p, x, y, z, a, b=None):
    """The dark spot where a thing meets the floor."""
    b = b or a * 0.6
    p.poly([(x + a * math.cos(math.tau * i / 20), y + b * math.sin(math.tau * i / 20), z + 0.010) for i in range(20)], "hall_shade")


def arch(x0, x1, foot, spring, n=18):
    """The outline of an opening with a round top."""
    c, r = (x0 + x1) / 2, (x1 - x0) / 2
    return [(x0, foot), (x1, foot)] + [(c + r * math.cos(math.pi * i / n), spring + r * math.sin(math.pi * i / n)) for i in range(n + 1)]


def grown(x0, x1, foot, spring, k, n=18):
    return arch(x0 - k, x1 + k, foot - k, spring, n)


def ringed(p, x0, x1, foot, spring, y, w=0.5, deep=0.24, n=24, mat="ring", stones=14):
    """The thick frame of a round-topped window, in the green of old bronze."""
    p.extrude([grown(x0, x1, foot, spring, w, n), arch(x0, x1, foot, spring, n)], "xz", y - deep, y + 0.02, mat, side="ring_side")
    c, r = (x0 + x1) / 2, (x1 - x0) / 2
    for i in range(1, stones):
        a = math.pi * i / stones
        p.wire([(c + k * math.cos(a), y - deep - 0.007, spring + k * math.sin(a)) for k in (r, r + w)], 0.5)
    m = max(1, round((spring - foot) / 1.3))
    for i in range(m + 1):
        z = foot + (spring - foot) * i / m
        for a, b in ((x0 - w, x0), (x1, x1 + w)):
            p.wire([(a, y - deep - 0.007, z), (b, y - deep - 0.007, z)], 0.5)


# ================================================================== the street
def street():
    with S.part("street", floor=1) as p:
        p.ground([(-9, 0), (8, 0)], F, 5.4, top="asphalt")
        p.chips(-8, 7.6, -RIM, F, "edge", 0.8)
        for x in (-6.4, -2.6, 1.2, 5.0):
            p.poly([(x, 1.62, 0.005), (x + 2.0, 1.62, 0.005), (x + 2.0, 1.80, 0.005), (x, 1.80, 0.005)], "street_line")
        for r in (0.6, 0.48):                                              # a manhole
            p.wire([(5.9 + r * math.cos(math.tau * i / 26), 3.5 + 0.9 * r * math.sin(math.tau * i / 26), 0.006) for i in range(27)], 0.55)
        p.wire([(3.6, -0.6, 0.006), (4.3, 0.2, 0.006), (4.4, 1.0, 0.006)], 0.45)
    with S.part("pavement") as p:
        p.box(-9, 7.98, 5.4, 5.6, -0.3, 0.16, "coping"); p.box(-9, 7.98, 5.6, 7.4, -0.3, 0.13, "stone")
        for x in range(-8, 8, 2):
            p.wire([(x + 0.4, 5.39, 0), (x + 0.4, 5.39, 0.16)], 0.4)
    foundation("below", FOOT, -9, 76.5, -14, -8.4)


# ================================================================== the entrance hall
HATS = (22.2, 24.0, 2.55, 4.3)


def hall():
    z = HALL
    with S.part("hall floor", floor=1) as p:
        p.ground(piece(GROUND, 8, 26), F, SIDE, top="lab_floor", ramp="lab_floor", step="lab_floor", side="lab_edge", lip="lab_lip", riser="lab_side")
        dice_as_before(11.5, 23.4, z - RIM, F, "lab_edge", 0.7, 0.5)
        house_edge(p, piece(GROUND, 8.05, 24))
        for x in range(12, 24, 2):                                         # big tiles, every second one laid on its corner
            p.wire([(x, F + 0.12, z + 0.004), (x, SIDE, z + 0.004)], 0.35)
        for y in (0.4, 2.3, 4.2, 6.1, 8.0):
            p.wire([(11, y, z + 0.004), (24, y, z + 0.004)], 0.35)
        for x in range(13, 24, 2):
            for y in (1.35, 5.15):
                p.poly([(x - 0.46, y, z + 0.006), (x, y - 0.44, z + 0.006), (x + 0.46, y, z + 0.006), (x, y + 0.44, z + 0.006)], "store_inlay")
    with S.part("front building") as p:                                    # what lies over the hall: one dark block with a cornice
        p.box(8.0, 26, F, 9.4, 7.0, ROOF - 0.9, "under", bottom="hall_dark", right="lab_side", skip="tk")
        p.box(7.86, 26.02, F - 0.14, F + 0.3, 7.0, 7.62, "lab_edge", bottom="hall_dark"); p.box(7.92, 26.0, F - 0.08, F + 0.3, 7.62, 7.80, "lab_edge")
        for x in (8.5, 10.1, 23.6, 25.2):
            p.box(x - 0.32, x + 0.32, F - 0.06, F, 7.8, ROOF - 0.9, "under", skip="ktb")
        p.box(8, 26, F - 0.10, F, 10.55, 10.75, "under", skip="k")
        for x in (11.4, 13.8, 16.2, 18.6, 21.0):                           # windows of the upper floors, dark, their blinds down
            p.box(x, x + 1.5, F - 0.05, F, 11.2, 12.9, "under_drip" if False else "lab_deep", skip="k")
            for k in range(1, 6):
                p.wire([(x + 0.06, F - 0.06, 11.2 + 0.28 * k), (x + 1.44, F - 0.06, 11.2 + 0.28 * k)], 0.4)
        for x, h in ((9.7, 1.4), (24.4, 1.1), (25.7, 1.6)):
            p.drip(x, ROOF - 0.95, F, h, "under_drip")
    with S.part("doorway") as p:                                           # the doors stand open and are folded back
        p.box(8.0, 8.5, LANE, SIDE + 0.4, 0, 7.0, "lab_wall", left="plaster"); p.box(8.02, 8.46, F + 0.1, LANE, 5.6, 7.0, "navy", bottom="navy")
        p.box(7.96, 8.56, LANE - 0.34, LANE, 0, 7.0, "navy")
        for v in (0.45, 1.5, 5.3):                                         # one leaf of the door
            p.box(8.56, 9.5, LANE + 0.02, LANE + 0.12, v, v + 0.12, "hall_gold")
        for x in (8.56, 9.40):
            p.box(x, x + 0.10, LANE, LANE + 0.14, 0.42, 5.42, "hall_gold")
    with S.part("back of the hall", sun=0) as p:
        p.extrude([rect(8.4, 26, z, 7.0), arch(*HATS, 14)], "xz", SIDE, SIDE + 0.4, "lab_wall", side="lab_side"); p.box(25.6, 26, SIDE + 0.4, WALL + 0.4, 0, 7.0, "lab_side")
        p.box(8.5, 26, SIDE - 0.08, SIDE, z, z + 1.02, "ring", skip="kb"); p.box(8.5, 26, SIDE - 0.14, SIDE, z + 1.02, z + 1.14, "hall_gold", skip="k")
        for x in (11.9, 15.0, 18.1, 21.2, 24.3):                           # flat pillars with a brass foot
            p.box(x - 0.42, x + 0.42, SIDE - 0.05, SIDE, z + 1.14, 6.3, "lab_wall", skip="ktb"); p.box(x - 0.47, x + 0.47, SIDE - 0.16, SIDE, z, z + 1.2, "ring", skip="kb")
            p.box(x - 0.52, x + 0.52, SIDE - 0.2, SIDE, 6.1, 6.32, "hall_gold", skip="k")
        p.drip(10.4, 6.9, SIDE, 1.1, "lab_drip"); p.drip(23.4, 6.9, SIDE, 1.5, "lab_drip"); p.crack(16.4, 5.5, SIDE, 0.8)
    with S.part("light in the hall", sun=0) as p:
        shaded(p, SIDE - 0.055, 8.5, 26, z + 1.14, 7.0, [(9.6, 4.2), (14.6, 0.8), (22.4, 6)])
        for x in (12.6, 20.0):
            lit_wall(p, x, SIDE - 0.05, z + 1.14, 6.4, 2.8, 8.5, 25.6)
    ceiling("under the front building", 8.5, 26, 7.0, 9.4, (11.9, 18.1, 24.3), 0.5)
    with S.part("pillar at the well") as p:
        p.box(25.1, 25.95, 5.2, 6.05, 0.3, 7.0, "lab_wall", left="lab_side", right="lab_side"); p.box(25.0, 26.05, 5.1, 6.15, 0.2, 0.9, "ring"); p.box(24.95, 26.1, 5.05, 6.2, 6.3, 6.52, "hall_gold")


# ================================================================== the light well
BASIN = (51.5, 0.0, 6.5)                                                   # the round basin: its middle and how far it reaches


def rim_of_basin(y):
    c, b, r = BASIN
    return math.sqrt(max(r * r - (y - b) ** 2, 0.0))


def well():
    cx, cy, r = BASIN
    with S.part("well floor", floor=1) as p:
        p.ground(piece(GROUND, 26, 35), F, 0.6, top="hall_floor"); p.ground([(35, 0), (45, 0)], F, 0.6, top="hall_floor"); p.ground(piece(GROUND, 45, 58) + [(58, 0), (60, 0)], F, 0.6, top="hall_floor", ramp="hall_floor", side="edge", riser="stone")
        a0 = math.asin(0.6 / r)
        edge = [(cx - r * math.cos(a0 + (math.pi - 2 * a0) * i / 40), r * math.sin(a0 + (math.pi - 2 * a0) * i / 40)) for i in range(41)]        # the round edge behind the lane, from left to right
        out = [(26, 0.6), edge[0]] + edge[1:-1] + [edge[-1], (60, 0.6), (60, WALL), (26, WALL)]
        i = p.pts([(x, y, 0) for x, y in out])
        flat(p, out, 0, "hall_floor")
        h = lambda x: max(POOL, min(0, -(x - 45) / 3))
        lo, hi = p.pts([(x, y, h(x)) for x, y in edge]), p.pts([(x, y, 0) for x, y in edge])       # the wall of the basin, and its bed
        for i in range(len(edge) - 1):
            p.face((lo[i], lo[i + 1], hi[i + 1], hi[i]), "stone", True)
        left = [q for q in edge if q[0] < 48]; k = math.sqrt(r * r - (48 - cx) ** 2)
        flat(p, [(45.03, 0.6), (48, 0.6), (48, k)] + left[::-1][:-1], None, "hall_floor", h)
        right = [q for q in edge if q[0] >= 48]
        flat(p, [(48, 0.6), (edge[-1][0], 0.6)] + right[::-1][1:] + [(48, k)], POOL, "store_tile")
        for x0, x1 in ((27, 34.6), (43.4, 45)):
            dice_as_before(x0, x1, -RIM, F, "edge", 0.8)
        house_edge(p, [(26.05, 0), (34.95, 0)], True, [(33.6, 34.3)]); house_edge(p, [(43.05, 0), (45, 0), (48, POOL), (57.95, POOL)], True, [(43.0, 43.6)]); house_edge(p, [(58.05, 0), (60, 0)], True)
        for i in range(17):                                                # the floor: a big chequered board
            for j in range(6):
                a, b, c, d = 26 + 2 * i, 28 + 2 * i, -0.55 + 1.9 * j, 1.35 + 1.9 * j
                if (i + j) % 2 or (34.5 < b and a < 43.4 and c < 3.3):
                    continue
                if any(x > cx - rim_of_basin(y) - 0.45 and x < cx + rim_of_basin(y) + 0.45 for x in (a, b) for y in (c, d)) or (b > 45 and c < 0.6) or b > 60:
                    continue
                p.poly([(a, c, 0.004), (b, c, 0.004), (b, d, 0.004), (a, d, 0.004)], "store_tile")
    with S.part("water in the basin", floor=1) as p:
        right = [q for q in edge if q[0] >= 47.9]
        flat(p, [(47.86, F + 0.14), (57.9, F + 0.14), (57.95, 0.6)] + right[::-1] + [(47.86, right[0][1])], POOL + 0.045, "water")
    with S.part("rim of the basin") as p:                                  # a low kerb of pale stone, only behind her
        n = 44
        a1 = math.asin(2.0 / r)
        ring = lambda k, i: (cx - (r + k) * math.cos(a1 + (math.pi - 2 * a1) * i / n), (r + k) * math.sin(a1 + (math.pi - 2 * a1) * i / n))
        A, B, C_, D = (p.pts([(*ring(k, i), z) for i in range(n + 1)]) for k, z in ((0, -0.02), (0, 0.36), (0.42, 0.36), (0.42, 0)))
        for i in range(n):
            p.face((A[i], A[i + 1], B[i + 1], B[i]), "stone", True); p.face((B[i], B[i + 1], C_[i + 1], C_[i]), "coping", True); p.face((C_[i], C_[i + 1], D[i + 1], D[i]), "stone", True)
        for i in range(4, n, 4):                                           # it is laid of long blocks
            (ax, ay), (qx, qy) = ring(-0.006, i), ring(0.42, i)
            p.wire([(ax, ay, 0), (ax, ay, 0.366), (qx, qy, 0.366)], 0.5)
        for i in (0, n):
            (ax, ay), (qx, qy) = ring(0, i), ring(0.42, i)
            q = [(ax, ay, 0), (qx, qy, 0), (qx, qy, 0.36), (ax, ay, 0.36)]
            p.poly(q if i else q[::-1], "stone")
    back_of_the_well(); fallen_slab(); fountain()


def flat(p, outline, z, mat, h=None):
    """Any level outline in x and y, as one face that looks up. h: its height at every x, where it is a slope."""
    from mathutils.geometry import tessellate_polygon
    i = p.pts([(x, y, h(x) if h else z) for x, y in outline])
    for t in tessellate_polygon([[Vector((x, y, 0)) for x, y in outline]]):
        a, b, c = (outline[k] for k in t)
        up = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if abs(up) > 1e-9:
            p.face([i[k] for k in (t if up > 0 else t[::-1])], mat)


GREAT = (42.5, 59.5, 1.2, 4.0)                                             # the great window: from x, to x, sill, where its arch begins
TALL = (31.4, 35.6, 1.2, 6.6)
SHOPS = ((26.95, 30.15), (36.95, 40.55))


def back_of_the_well():
    y = WALL
    with S.part("back wall of the well") as p:
        p.extrude([rect(26, 60.4, 0, ROOF)] + [arch(*GREAT, 40), arch(*TALL, 20)] + [arch(a, b, 0.02, 2.5, 14) for a, b in SHOPS], "xz", y, y + 0.5, "lab_wall", side="lab_side")
        for a, b in ((26, 31.0), (36.0, 42.1)):                            # a band of green stone, and a cornice halfway up
            p.box(a, b, y - 0.16, y, 6.3, 6.62, "ring", skip="k"); p.box(a, b, y - 0.26, y, 6.62, 6.80, "lab_side", skip="k")
        p.box(26, 60, y - 0.3, y + 0.5, ROOF - 0.5, ROOF, "ring")
        for a, b in ((26, 26.9), (30.2, 31.0), (36.0, 36.9), (40.6, 42.0)):
            p.box(a, b, y - 0.08, y, 0, 0.7, "ring", skip="kb")
        p.box(26, 26.9, y - 0.3, y, 0.0, 13.5, "lab_wall", right="lab_side", skip="k")
        for x, h in ((29.0, 2.2), (29.2, 1.0), (38.7, 1.7), (41.2, 2.6)):
            p.drip(x, 13.4, y, h, "lab_drip", 0.05)
        p.crack(37.6, 10.8, y, 1.2); p.crack(28.2, 8.9, y, 0.9); p.mark(p.blot(40.9, 8.6, 0.7, 1.1, 18), y, "lab_flake")
    with S.part("great window") as p:
        x0, x1, foot, spring = GREAT
        ringed(p, *GREAT, y, 0.62, 0.34, 40, stones=18)
        c, r = (x0 + x1) / 2, (x1 - x0) / 2
        a, b = y + 0.16, y + 0.42
        for x in (-5.4, -2.0, 2.0, 5.4):
            p.box(c + x - 0.10, c + x + 0.10, a, b, foot, spring, "navy", skip="tb")
        p.box(x0, x1, a - 0.05, b + 0.05, spring - 0.16, spring + 0.16, "navy", skip="lr")
        for rr in (3.9,):
            out = [(c + (rr + 0.11) * math.cos(math.pi * i / 30), spring + (rr + 0.11) * math.sin(math.pi * i / 30)) for i in range(31)]
            inn = [(c + (rr - 0.11) * math.cos(math.pi * i / 30), spring + (rr - 0.11) * math.sin(math.pi * i / 30)) for i in range(31)]
            p.extrude(out + inn[::-1], "xz", a, b, "navy")
        for g in (30, 60, 90, 120, 150):
            d = (math.cos(math.radians(g)), math.sin(math.radians(g)))
            q = [(c + d[0] * u - d[1] * v, spring + d[1] * u + d[0] * v) for u, v in ((4.0, -0.09), (r + 0.02, -0.09), (r + 0.02, 0.09), (4.0, 0.09))]
            p.extrude(q, "xz", a, b, "navy")
    with S.part("tall window") as p:
        x0, x1, foot, spring = TALL
        ringed(p, *TALL, y, 0.42, 0.28, 20, stones=8)
        c, r = (x0 + x1) / 2, (x1 - x0) / 2
        p.box(c - 0.08, c + 0.08, y + 0.16, y + 0.4, foot, spring + r, "navy", skip="tb")
        for z in (3.0, 4.8, spring):
            p.box(x0, x1, y + 0.18, y + 0.36, z - 0.07, z + 0.07, "navy", skip="lr")
    with S.part("glass in the windows", sun=0, cast=0, line=0) as p:       # broad bands of reflected sky, and a few panes that are left
        c = (GREAT[0] + GREAT[1]) / 2
        for q in ([(44.2, 1.3), (45.9, 1.3), (45.9, 3.8), (44.6, 3.8)], [(46.2, 4.6), (47.6, 4.2), (49.0, 7.0), (48.2, 7.5)], [(53.6, 1.3), (56.7, 1.3), (56.7, 3.8), (55.4, 3.8)], [(53.2, 8.3), (54.0, 8.0), (55.7, 10.6), (54.9, 11.1)]):
            p.mark(q, y + 0.3, "store_glass")
        for q in ([(31.5, 1.5), (32.6, 1.5), (33.4, 4.4), (32.3, 4.7)], [(33.7, 5.1), (34.6, 5.1), (35.5, 7.4), (35.0, 8.0)]):
            p.mark(q, y + 0.3, "store_glass")


def fallen_slab():
    """The piece that broke out of the gallery. It lies here in two halves, bent over its own rubble."""
    line = [(35, 0), (38, 1), (40, 1), (43, 0)]
    Y = F - 0.14                                                           # it sticks out a little over the edge of the floor, or the lines of that edge show through it
    with S.part("fallen slab", floor=1) as p:
        p.ground(line, Y, 3.3, top="lab_floor", ramp="lab_floor", side="lab_edge", lip="lab_lip", low=-0.4, smooth=True, ends="ab")
        house_edge(p, [(36.1, at(line, 36.1)), (38, 1), (39.12, 1)], gone=[(38.5, 39.2)], y=Y); house_edge(p, [(39.5, 1), (40, 1), (41.9, at(line, 41.9))], gone=[(39.4, 39.8), (41.2, 41.5)], y=Y)
        for x in (36, 37, 38, 39, 41, 42):
            p.wire([(x, Y + 0.12, at(line, x) + 0.004), (x + 0.2, 3.2, at(line, x + 0.2) + 0.004)], 0.35)
        for y in (0.2, 1.7):
            p.wire([(x, y, at(line, x) + 0.004) for x in (35.2, 38, 40, 42.8)], 0.35)
        p.wire([(39.4, Y + 0.12, 1.006), (39.0, 0.1, 1.006), (39.5, 1.2, 1.006), (39.1, 2.2, 1.006), (39.3, 3.2, 1.006)], 0.9)       # here it broke
        p.wire([(39.4, Y - 0.016, 1.0), (39.2, Y - 0.016, 0.7), (39.45, Y - 0.016, 0.45), (39.2, Y - 0.016, 0.1)], 0.9)
    with S.part("rubble") as p:
        r = S.rng
        for x, y, k in ((34.6, 3.9, 0.5), (36.0, 4.2, 0.7), (37.4, 4.4, 0.45), (41.6, 4.1, 0.65), (43.2, 3.8, 0.4), (42.6, 4.9, 0.5), (35.2, 5.3, 0.35)):
            q = [(x + k * r.uniform(0.75, 1.15) * math.cos(math.tau * i / 7), y + 0.7 * k * r.uniform(0.75, 1.15) * math.sin(math.tau * i / 7)) for i in range(7)]
            p.extrude(q, "xy", 0, k * r.uniform(0.7, 1.1), "stone")
        for x, y, a, b in ((39.2, 3.35, -0.5, 1.5), (39.7, 3.35, 0.4, 1.9), (40.3, 3.4, 0.7, 1.4)):
            p.tube(bend([(x, y, 0.7), (x + a * 0.3, y, 0.7 + b * 0.6), (x + a, y, 0.7 + b)], 0.3), 0.045, "stripe_flake" if False else "navy_edge", 6)


def fountain():
    """The bird of the fountain, in green bronze. It has lost its water, now the sky brings it."""
    x, y, z = 50.4, 4.7, POOL
    with S.part("bird of the fountain") as p:
        p.lathe(x, y, [(1.15, z), (1.0, z + 0.5), (0.55, z + 0.75), (0.42, z + 1.3), (0.5, z + 1.5), (1.45, z + 1.85), (1.62, z + 2.05), (1.5, z + 2.05)], "stone", 28, sides=["stone", "stone", "coping", "stone", "stone", "coping", "coping"])
        b = z + 2.05
        P = lambda *q: [(x + u, b + v) for u, v in q]
        body = smooth(P((-1.15, 1.05), (-0.75, 1.28), (-0.2, 1.52), (0.25, 1.62), (0.45, 1.9), (0.42, 2.35), (0.55, 2.75), (0.84, 2.92), (1.02, 2.84), (1.03, 2.72), (0.82, 2.66), (0.70, 2.42), (0.74, 1.95), (0.66, 1.45), (0.35, 1.06), (-0.2, 0.92), (-0.7, 0.98)), 4, True)[:-1]
        p.extrude(body, "xz", y - 0.16, y + 0.16, "ring", side="ring_side")
        p.extrude(P((0.98, 2.86), (1.66, 2.98), (0.99, 2.70)), "xz", y - 0.05, y + 0.05, "hall_gold")
        p.extrude(smooth(P((0.1, 1.45), (-0.6, 1.95), (-1.5, 2.75), (-1.95, 2.85), (-1.7, 2.3), (-1.2, 1.55), (-0.7, 1.15)), 3, True)[:-1], "xz", y - 0.30, y - 0.16, "ring", side="ring_side")      # a wing half open
        for u, v in ((-1.62, 2.52), (-1.32, 2.12), (-1.0, 1.72)):
            p.wire([(x + u, y - 0.31, b + v), (x + u + 0.85, y - 0.31, b + v - 0.34)], 0.5)
        for u, k in ((-0.05, 0.10), (0.22, -0.12)):
            p.tube([(x + u, y + k, b), (x + u + 0.04, y + k, b + 0.55), (x + u, y + k, b + 1.05)], 0.05, "ring", 7)
        p.wire([(x + 0.90, y - 0.17, b + 2.82), (x + 0.94, y - 0.17, b + 2.82)], 1.2)


def rain_column():
    """What comes down through the hole: a shaft of light, and water from the broken gutters."""
    with S.part("light in the rain", sun=0, cast=0, line=0) as p:
        for x, w, top in ((50.2, 4.6, 14.0), (50.2, 4.6, 15.2), (51.6, 1.1, 14.6), (53.2, 0.5, 13.6)):
            k = 0.13 * (top + 1)
            on, g = k * (GAL - POOL - 0.1) / (top - POOL - 0.1), GAL_END[4][0]                      # how far it has moved to the right where it meets the gallery
            foot = [(x, POOL + 0.1), (x + w, POOL + 0.1)] if x + w + on < g else [(x, POOL + 0.1), (g - on, POOL + 0.1), (g, GAL), (x + w + on, GAL)] if x + on < g else [(x + on, GAL), (x + w + on, GAL)]
            p.mark(foot + [(x + w + k, top), (x + k, top)], 3.2, "store_shaft", 0.02 * w)
    with S.part("spouts over the hole", sun=0) as p:
        for x, y, z, s in ((51.45, 0.9, 13.35, 1), (51.15, 1.95, 13.5, 1), (58.2, 3.9, 13.35, -1)):
            S.spout(p, x, y, z, s)


# ================================================================== the right wing: perfumes below, toys above, and the lift
NICHES, TOYS = ((65.0, 66.6), (67.7, 69.3)), (64.0, 70.6, GAL + 0.8, GAL + 3.9)


def right_wing():
    with S.part("hall of perfumes, floor", floor=1) as p:
        p.ground([(60, 0), (76, 0)], F, SHOP, top="lab_floor", side="edge")
        house_edge(p, [(60, 0), (76, 0)], True); dice_as_before(60.5, 71.5, -RIM, F, "edge", 0.8)
        for x in range(62, 72, 2):
            p.wire([(x, F + 0.12, 0.004), (x, SHOP, 0.004)], 0.35)
        for y in (0.4, 2.3, 4.2, 6.1):
            p.wire([(60, y, 0.004), (72, y, 0.004)], 0.35)
        for x in range(61, 72, 2):
            for y in (1.35, 5.15):
                p.poly([(x - 0.46, y, 0.006), (x, y - 0.44, 0.006), (x + 0.46, y, 0.006), (x, y + 0.44, 0.006)], "store_inlay")
    with S.part("back of the right wing", sun=0) as p:
        p.extrude([rect(60, 76.2, 0, 6.0)] + [arch(a, b, 1.7, 3.5, 14) for a, b in NICHES], "xz", SHOP, SHOP + 0.4, "lab_wall", side="lab_side"); p.extrude([rect(60, 76.2, GAL - 0.4, 13.0), rect(*TOYS)], "xz", SHOP, SHOP + 0.4, "lab_wall", side="lab_side")
        p.box(60, 60.4, SHOP + 0.4, WALL + 0.5, 0, ROOF - 0.8, "lab_side"); p.box(59.9, 60.6, SHOP - 0.35, SHOP + 0.5, 0, 13.0, "lab_wall", left="lab_side", right="lab_side")
        for z in (0, GAL):
            p.box(60.6, 76, SHOP - 0.08, SHOP, z, z + 0.7, "ring", skip="kb"); p.box(60.6, 76, SHOP - 0.13, SHOP, z + 0.7, z + 0.80, "hall_gold", skip="k")
    with S.part("gallery", floor=1) as p:
        p.slab([(72, F), (72, 3.95), (76, 3.95), (76, SHOP), (60, SHOP), (60, LANE)] + GAL_END[::-1], GAL, 1.0, top="lab_floor", side="lab_edge", lip="lab_lip", rim="lab_side", foot="hall_dark")
        house_edge(p, [(53.3, GAL), (54.3, GAL)], gone=[(53.2, 53.65)]); house_edge(p, [(54.3, GAL), (71.95, GAL)], gone=[(55.4, 55.8)])
        dice_as_before(55, 71.5, GAL - RIM, F, "lab_edge", 0.8, 0.6)
        for x in range(56, 72, 2):
            p.wire([(x, F + 0.12, GAL + 0.004), (x, LANE - 0.1 if x < 60 else SHOP, GAL + 0.004)], 0.35)
        for x, y in ((53.3, 0.4), (53.85, 2.3)):
            p.wire([(x, y, GAL + 0.004), (72, y, GAL + 0.004)], 0.35)
        p.wire([(54, F + 0.12, GAL + 0.004), (54, 3.7, GAL + 0.004)], 0.35)
        for x in range(57, 72, 2):
            p.poly([(x - 0.46, 1.35, GAL + 0.006), (x, 0.91, GAL + 0.006), (x + 0.46, 1.35, GAL + 0.006), (x, 1.79, GAL + 0.006)], "store_inlay")
    with S.part("under the gallery") as p:
        for x in (58.5, 64.0, 69.5):
            p.box(x - 0.3, x + 0.3, F + 0.4, LANE if x < 60 else SHOP, 5.55, 6.0, "hall_dark", skip="t")
        p.box(60, 76, 4.2, 4.7, 5.6, 6.0, "hall_dark", skip="t")
        for x, y, a, b in ((53.0, -1.1, -0.12, -0.40), (53.0, -0.2, -0.28, 0.10), (53.31, 0.8, -0.30, -0.45), (53.63, 2.2, -0.30, -0.30), (53.97, 3.9, -0.30, -0.50)):
            rod(p, x, y, a, b)
    with S.part("columns of the gallery") as p:
        for x in (58.5, 69.5):
            iron_column(p, x, 4.2, 0, 6.0)
            iron_column(p, x, 4.2, GAL, 13.0)
        iron_column(p, 46.0, 4.0, 0, 6.0)
    with S.part("stub of the gallery", floor=1) as p:
        p.slab([(45.2, F)] + STUB_END + [(45.2, LANE)], GAL, 1.0, top="lab_floor", side="lab_edge", lip="lab_lip", rim="lab_side", foot="hall_dark")
        house_edge(p, [(47.0, GAL), (48.8, GAL)], gone=[(48.4, 48.9)])
    with S.part("rods of the stub") as p:
        for x, y, a, b in ((49.0, -1.0, 0.28, -0.45), (48.87, 0.3, 0.25, 0.12), (48.5, 1.3, 0.30, -0.35), (47.95, 3.0, 0.26, -0.50)):
            rod(p, x, y, a, b)
    stripes()
    with S.part("under the platform") as p:                                # as ceiling() does it, but it ends along the break
        out = [(x - 0.03, y) for x, y in [(57, F + 0.04)] + LINE_END[1:] + BED_END[1:-1]] + [(59.71, 9.4)]
        p.extrude([(75.99, F + 0.04), (75.99, 9.4)] + out[::-1], "xy", 12.9, 13.25, "hall_dark")
        for x0, x1, y0, y1 in ((58.15, 58.85, 3.0, 4.55), (63.65, 64.35, F + 0.4, 9.4), (69.15, 69.85, F + 0.4, 9.4)):      # the first one is only the head of the column, behind the sign, or it hides it from above
            p.box(x0, x1, y0, y1, 12.45, 12.9, "hall_dark", skip="t")
    end_wall()


def rod(p, x, y, a, b):
    """A bent bar out of the broken side of the gallery at x: it sticks out by a, no more than 0.3, and hangs down by b."""
    p.tube(bend([(x - a, y, 6.5), (x + a * 0.7, y, 6.5), (x + a, y, 6.5 + b)], 0.12), 0.04, "navy_edge", 6)


def stripes():
    """Red paint where she has to jump. Not in the turned room: there both ways lead down through the gap, not across it."""
    with S.part("stripes at the gaps", floor=1, when=1) as p:
        for z, some in ((ROOF, ((50.0, 1.86, 1.86), (50.5, 1.86, 1.86), (51.0, 1.86, 1.86), (51.5, 0.16, 0.16))),
                        (GAL, ((53.26, 0.37, 0.91), (53.76, 1.86, 1.86), (54.26, 1.86, 1.86), (54.76, 1.86, 1.86), (47.5, 1.86, 1.86), (48.0, 1.86, 1.7), (48.5, 0.8, 0.27)))):
            for u, a, b in some:
                p.poly([(u, F + 0.14, z + 0.007), (u + 0.24, F + 0.14, z + 0.007), (u + 0.24, b, z + 0.007), (u, a, z + 0.007)], "hazard")


def break_off(p, x, y1, z, low, line, side, rim):
    """The left end of a floor that p.ground() has just made at x is broken off along a line, which goes from its front edge to its back."""
    b = RIM
    find = lambda *q: next(i for i, v in enumerate(p.v) if max(abs(m - n) for m, n in zip(v, q)) < 1e-4)
    foot, out, inn, back = find(x, F, low), find(x, F, z - b), find(x + b, F + b, z), find(x + b, y1, z)
    for k in reversed(range(len(p.f))):                                    # the straight end goes
        if all(p.v[i][0] < x + b + 1e-4 for i in p.f[k]):
            del p.f[k], p.mat[k], p.smooth[k]
    n = [((d - b_) / math.hypot(c - a, d - b_), -(c - a) / math.hypot(c - a, d - b_)) for (a, b_), (c, d) in zip(line, line[1:])]      # into the floor
    inner = []
    for k, (u, v) in enumerate(line[1:-1], 1):
        m = (n[k - 1][0] + n[k][0], n[k - 1][1] + n[k][1]); q = b / max(0.3, m[0] * n[k][0] + m[1] * n[k][1])
        inner.append((u + m[0] * q, v + m[1] * q, z))
    inner.append((line[-1][0] + b / n[-1][0], line[-1][1], z))
    foot = [foot] + p.pts([(u, v, low) for u, v in line[1:]]); out = [out] + p.pts([(u, v, z - b) for u, v in line[1:]]); inn = [inn] + p.pts(inner)
    for k in range(len(line) - 1):
        p.face((out[k + 1], out[k], inn[k], inn[k + 1]), rim); p.face((foot[k], out[k], out[k + 1], foot[k + 1]), side)
    k = next(k for k, f in enumerate(p.f) if inn[0] in f and back in f)
    j = p.f[k].index(back)
    p.f[k] = p.f[k][:j] + tuple(inn[:0:-1]) + p.f[k][j + 1:]


def iron_column(p, x, y, foot, top, r=0.24):
    """A slender column of cast iron with a brass collar."""
    p.lathe(x, y, [(r * 1.9, foot), (r * 1.9, foot + 0.35), (r * 1.2, foot + 0.55), (r, foot + 0.7), (r * 0.86, top - 0.9), (r * 1.25, top - 0.72), (r * 0.9, top - 0.62), (r * 1.9, top)], "navy", 18, sides=["navy", "navy", "navy_edge", "navy", "hall_gold", "hall_gold", "navy"])


def end_wall():
    """The house ends here. Its section carries the platform and the wall between the rooms."""
    with S.part("side of the house", floor=2) as p:                        # she stands close to it at the lift. floor=2: she is drawn in front of it
        p.box(76, 90, F - 0.02, 9.4, 0, 13.2, "lab_wall", skip="fkrtb")
    with S.part("end of the house") as p:
        p.box(76, 90, F - 0.02, 9.4, 0, 13.2, "under", skip="kbl"); p.box(76, 90, F - 0.02, 9.4, -14, 0, "under", skip="kbtl")
        for x in (80.2, 86.0):
            p.box(x, x + 0.7, F - 0.16, F - 0.02, -14, 13.0, "under", skip="k")
        for x, h in ((76.5, 2.4), (76.65, 1.1), (78.6, 1.7)):
            p.drip(x, 13.0, F - 0.02, h, "under_drip")


# ================================================================== the carriage
WIN, DOORS = ((4.95, 7.25), (7.65, 9.95), (12.25, 14.55), (14.95, 17.25), (19.2, 20.7)), ((2.95, 4.45), (10.35, 11.85), (17.35, 18.85))
WORLD = lambda u, v: (26 + u * C + v * N, ROOF - u * N + v * C)
LOCAL = lambda x, z: ((x - 26) * C - (z - ROOF) * N, (x - 26) * N + (z - ROOF) * C)
TEAR = (37.36, 40.2)                                                       # here the belly of the carriage is torn open
SEATS = ((0.7, 2.75), (4.65, 10.15), (12.05, 17.15), (19.05, 20.9))


def flush_end(p, line, y1, deep):
    """The lower end of the carriage's floor lies flush on the stub of the gallery: a flat strip of steel instead of a bevel, and nothing upright
    below it. The game lets everything that is under a floor, but in front of her, show through that floor, lines too."""
    x, z = line[-1]
    find = lambda *q: next(i for i, v in enumerate(p.v) if max(abs(m - n) for m, n in zip(v, q)) < 1e-4)
    a, c, d, e = find(x, F, z - RIM), find(x, y1, z - RIM), find(x, F, z - deep), find(x, y1, z - deep)
    u, w = p.pts([(x, F + RIM, z), (x, y1, z)])
    g, h = p.pts([(x - 1.7, y, at(line, x - 1.7) - deep) for y in (F, y1)])
    for k in reversed(range(len(p.f))):
        q = p.f[k]
        if set(q) == {a, c, d, e}:                                         # the upright end goes
            del p.f[k], p.mat[k], p.smooth[k]
        elif a in q and c in q:                                            # the bevel becomes the strip
            p.f[k] = tuple({a: u, c: w}.get(i, i) for i in q)
        elif d in q and e in q:                                            # the last bit of the underside, inside the stub, in a colour that has no outlines
            p.f[k] = tuple({d: g, e: h}.get(i, i) for i in q); p.face((h, e, d, g), "hall_red")
        elif d in q:
            j = q.index(d); p.f[k] = q[:j + 1] + (g,) + q[j + 1:] if q[j - 1] == a else q[:j] + (g,) + q[j:]
        elif a in q and p.mat[k] == "lip":
            j = q.index(a); p.f[k] = q[:j + 1] + (u,) + q[j + 1:]


def carriage():
    y0, y1 = 1.60, 1.78                                                    # its far side
    with S.part("carriage, floor", floor=1) as p:
        whole = [(26, ROOF), (47, GAL)]
        z = lambda x, d: at(whole, x) - d
        p.ground(whole, F, y0, deep=0.34, top="seat", ramp="wood", side="train", smooth=True, ends="b", rim="train_low")
        flush_end(p, whole, y0, 0.34)
        for a, b in ((26, TEAR[0]), (TEAR[1], 47)):                        # the skirt and the belly below it: whole on both sides of the tear
            p.poly([(a, F - 0.004, z(a, 1.0)), (b, F - 0.004, z(b, 1.0)), (b, F - 0.004, z(b, RIM)), (a, F - 0.004, z(a, RIM))], "train")
            p.poly([(a, y0, z(a, 1.0)), (b, y0, z(b, 1.0)), (b, F - 0.004, z(b, 1.0)), (a, F - 0.004, z(a, 1.0))], "train")
        a, k = TEAR[0], (TEAR[1] - TEAR[0]) / 3.0                          # in the tear the lower edge of the skirt is gone
        low = [(0.00, 1.0), (0.16, 1.0), (0.30, 0.80), (0.50, 0.90), (0.64, 0.72), (1.00, 0.77), (1.14, 0.96), (1.34, 0.93), (1.52, 0.70), (2.02, 0.75), (2.16, 0.88), (2.34, 0.72), (2.68, 0.81), (2.84, 1.0), (3.00, 1.0)]
        p.poly([(a + u * k, F - 0.004, z(a + u * k, d)) for u, d in low] + [(TEAR[1], F - 0.004, z(TEAR[1], RIM)), (a, F - 0.004, z(a, RIM))], "train")
        for i in range(1, 15):                                             # boards across the floor
            x = 26 + 1.42 * i
            z = at([(26, ROOF), (47, GAL)], x)
            p.wire([(x, F + 0.12, z + 0.005), (x, y0, z + 0.005)], 0.35)
        p.move = CAR
        p.mark([(0.1, -0.34), (LONG - 0.05, -0.34), (LONG - 0.05, -0.62), (0.3, -0.62)], F, "stripe", 0.012)
        for u in (2.95, 4.45, 10.35, 11.85, 17.35, 18.85):
            p.wire([(u, F - 0.012, -0.12), (u, F - 0.012, -0.93)], 0.5)
        for u, h in ((5.6, 0.3), (8.8, 0.2), (13.0, 0.35), (20.0, 0.3)):
            p.drip(u, -0.62, F, h, "train_drip")
    with S.part("carriage, far side", sun=0) as p:
        p.move = CAR
        out = [(0.2, -0.95), (LONG - 0.1, -0.95), (LONG - 0.18, 0.0), (LONG - 0.46, 0.9), (LONG - 0.92, 2.4), (LONG - 1.29, 3.6), (LONG - 1.6, 4.62), (-0.5, 4.62), (-1.35, 4.35), (-1.72, 3.7), (-1.85, 2.4), (-1.6, 1.1), (-1.05, 0.1), (-0.5, -0.4)]
        holes = [rounded(a, b, 1.15, 2.75, 0.22, 4) for a, b in WIN] + [rounded(-1.25, 0.15, 1.45, 2.95, 0.2, 4), rounded(0.75, 2.45, 1.15, 2.75, 0.22, 4)]
        p.extrude([out] + holes, "xz", y0, y1, "train", front="warm", side="window_shade")
    with S.part("carriage, fittings", sun=0, line=0.8) as p:
        p.move = CAR
        p.mark(rect(0.4, LONG - 0.4, 0, 0.95), y0, "warm_deep"); p.mark(rect(0.4, LONG - 1.1, 2.95, 3.4), y0, "warm_shade")
        for a, b in WIN + ((0.75, 2.45),):
            q = rounded(a, b, 1.15, 2.75, 0.22, 4); k = rounded(a - 0.10, b + 0.10, 1.05, 2.85, 0.28, 4)
            p.extrude([k, q], "xz", y0 - 0.05, y0, "warm_dark")
        for a, b in DOORS:                                                 # doors: two leaves with a narrow window each
            p.mark(rect(a, b, 0.02, 3.0), y0, "warm_shade", 0.012)
            m = (a + b) / 2
            for c, d in ((a + 0.14, m - 0.12), (m + 0.12, b - 0.14)):
                p.mark(rounded(c, d, 1.15, 2.65, 0.12, 3), y0, "pane_dim", 0.02)
            p.wire([(m, y0 - 0.02, 0.02), (m, y0 - 0.02, 3.0)], 0.7)
            for u in (a, b):
                p.box(u - 0.06, u + 0.06, y0 - 0.12, y0, 0, 3.4, "warm_dark", skip="k")
        for k, (a, b) in enumerate(SEATS):                                 # long benches with red cushions
            p.box(a, b, 1.02, y0, 0.40, 0.60, "store_seat", bottom="warm_dark"); p.box(a, b, 1.40, y0, 0.60, 1.12, "store_seat"); p.box(a + 0.05, b - 0.05, 1.18, y0, 0.0, 0.40, "warm_dark", skip="t")
            n = max(1, round((b - a) / 0.9))
            for i in range(1, n):
                u = a + (b - a) * i / n
                p.wire([(u, 1.015, 0.40), (u, 1.015, 0.60), (u, 1.39, 0.61), (u, 1.39, 1.12)], 0.45)
            for u in (a, b):
                p.cyl((u, 1.02, 0), (u, 1.02, 3.4), 0.045, "hall_gold", 8)
        p.tube([(0.4, 1.0, 3.02), (LONG - 1.2, 1.0, 3.02)], 0.035, "hall_gold", 7)
        for i in range(25):                                                # straps hang straight down, whatever the carriage does
            u = 1.2 + 0.78 * i
            if any(a - 0.15 < u < b + 0.15 for a, b in DOORS) or u > LONG - 1.6:
                continue
            d = lambda s, w=0.0: (u + N * s + C * w, 0.98, 3.02 - C * s + N * w)
            p.wire([d(0), d(0.42)], 1.0)
            q = [d(0.55 + 0.13 * math.cos(math.tau * i / 10), 0.11 * math.sin(math.tau * i / 10)) for i in range(11)]
            p.wire(q, 1.3)
        for u, mat in ((6.1, "cloth"), (13.4, "cloth_b"), (16.1, "cloth")):      # paper that hangs from the ceiling
            d = lambda s, w: (u + N * s + C * w, 3.36 - C * s + N * w)
            p.extrude([d(0.0, -0.5), d(0.75, -0.5), d(0.75, 0.5), d(0.0, 0.5)], "xz", 1.24, 1.26, mat)
            p.mark([d(0.14, -0.4), d(0.36, -0.4), d(0.36, 0.1), d(0.14, 0.1)], 1.24, "stripe" if mat == "cloth" else "cloth_c", 0.01)
            for s in (0.48, 0.60):
                p.wire([(*d(s, -0.4)[:1], 1.23, d(s, -0.4)[1]), (d(s, 0.4)[0], 1.23, d(s, 0.4)[1])], 0.5)
    with S.part("carriage, ceiling", sun=0, line=0.8) as p:
        p.move = CAR
        p.box(-0.4, LONG - 1.3, F + 0.30, y0, 3.40, 3.52, "warm_dark", skip="t")
        for a in (1.0, 5.4, 9.8, 14.2, 18.0):
            p.box(a, a + 2.5, -0.1, 0.5, 3.32, 3.40, "warm_dark", bottom="warm_glare", front="warm_glare")
    with S.part("carriage, roof", floor=1) as p:
        p.ground([(26, 19), (41, 14)], F, y1, deep=1.40, top="train_top", side="train", lip="deck_lip", smooth=True, ends="a", rim="train_roof")
        p.move = CAR
        u1 = LOCAL(41, 14)[0]
        p.extrude([(u1 - 0.02, 3.41), (LONG - 1.1, 3.41), (LONG - 1.4, 4.62), (u1 - 0.02, 4.62)], "xz", F, y1, "train", side="train_top")
        for u in (-0.6, 2.95, 4.45, 7.4, 10.35, 11.85, 14.8, 17.35, 18.85):
            p.wire([(u + 0.05, F - 0.01, 3.44), (u + 0.05, F - 0.01, 4.62)], 0.5)
        p.mark([(-0.9, 3.42), (LONG - 1.12, 3.42), (LONG - 1.17, 3.62), (-1.0, 3.62)], F, "train_low", 0.012)
        for u, h in ((1.4, 0.4), (6.3, 0.3), (9.1, 0.5), (13.2, 0.3)):
            p.drip(u, 4.55, F, h, "train_drip")
        for u in (0.9, 3.7, 6.5, 9.3, 12.1):
            p.wire([(u, F + 0.14, 4.752), (u, y1, 4.752)], 0.4)
        p.crack(5.0, 4.4, F, 0.5)
    with S.part("carriage, on the roof") as p:                             # air boxes and the folded pantograph, behind her
        p.move = CAR
        for a, b in ((5.2, 7.4), (8.2, 10.4), (11.2, 12.8)):
            p.extrude(rounded(a, b, 4.70, 5.22, 0.12, 3, "cd"), "xz", 1.0, 1.7, "train_top")
            for i in range(round((b - a - 0.3) / 0.26)):
                p.wire([(a + 0.2 + 0.26 * i, 0.99, 4.82), (a + 0.2 + 0.26 * i, 0.99, 5.08)], 0.5)
        for y in (1.0, 1.6):
            p.tube([(1.3, y, 4.78), (3.7, y, 5.25), (1.5, y, 5.62)], 0.045, "deck", 6)
        p.tube([(1.5, 0.85, 5.64), (1.5, 1.75, 5.64)], 0.05, "deck", 6); p.tube([(3.7, 0.95, 5.25), (3.7, 1.65, 5.25)], 0.04, "deck", 6); p.box(1.0, 1.9, 0.95, 1.65, 4.72, 4.86, "train_low")
    with S.part("carriage, end frame", sun=0) as p:                        # the frame the end wall broke out of, still with bits of its bellows
        p.move = CAR
        q = lambda v: LONG - 0.02 - 0.31 * v
        p.extrude([(q(0) - 0.32, 0.0), (q(0), 0.0), (q(3.5), 3.5), (q(3.5) - 0.32, 3.5)], "xz", 1.22, y1 + 0.03, "train", side="train_roof")
        p.extrude([(q(3.4) - 0.32, 3.4), (q(3.4), 3.4), (q(4.7), 4.7), (q(4.7) - 0.32, 4.7)], "xz", F - 0.03, y1 + 0.03, "train", side="train_roof")
        for y, h in ((-1.2, 0.42), (-0.7, 0.75), (-0.1, 0.35), (0.5, 0.9), (0.95, 0.5)):
            p.poly([(q(3.4) - 0.16 + N * a, y + w, 3.42 - C * a) for a, w in ((0, 0), (h, 0.10), (h * 0.8, 0.28), (0, 0.42))], "train_low")
            p.poly([(q(3.4) - 0.16 + N * a, y + w, 3.42 - C * a) for a, w in ((0, 0), (h, 0.10), (h * 0.8, 0.28), (0, 0.42))][::-1], "train_low")
    nose()
    under_the_carriage()
    torn_belly()


def nose():
    """Its front, which came up on the terrace. The window is out: here she climbs out."""
    with S.part("shell of the cab") as p:
        p.move = CAR
        out = [(-0.5, 4.74), (-1.38, 4.45), (-1.84, 3.75), (-1.98, 2.4), (-1.72, 1.05), (-1.15, 0.0), (-0.7, -0.4)]
        inn = [(-0.55, 4.3), (-1.12, 4.12), (-1.48, 3.6), (-1.60, 2.4), (-1.36, 1.2), (-0.85, 0.25), (-0.45, -0.1)]
        p.extrude(out + inn[::-1], "xz", 1.15, 1.80, "train", side="train_roof")
        p.extrude([(-1.98, 2.4), (-1.72, 1.05), (-1.6, 0.85), (-1.86, 2.35)], "xz", 1.12, 1.15, "stripe", back=False)
    with S.part("front of the carriage", sun=0) as p:
        p.box(25.62, 26.0, 1.28, 1.80, ROOF, 18.9, "train", left="train_roof"); p.box(25.62, 26.0, F, 1.80, 17.62, 18.86, "train", left="train_roof", bottom="warm_dark")
        p.mark(rect(25.62, 26.0, ROOF + 0.55, ROOF + 0.85), 1.28, "stripe")
        x, z = 24.75, 15.35
        p.cyl((x + 0.55, 1.42, z), (x - 0.10, 1.42, z + 0.02), 0.27, "train_low", 18, 0.32, cap="lamp")
        p.cyl((25.4, -0.4, 18.25), (25.1, -0.4, 18.27), 0.17, "train_low", 14, 0.2, cap="lamp"); p.cyl((25.4, 0.5, 18.25), (25.1, 0.5, 18.27), 0.17, "train_low", 14, 0.2, cap="lamp")
    with S.part("headlamp, light in the air", sun=0, line=0) as p:
        p.mark([(24.9, 15.06), (24.9, 15.66), (10.4, 16.5), (10.4, 14.05)], 1.9, "store_beam")
    with S.part("glass on the terrace") as p:
        r = S.rng
        for _ in range(16):
            u, v, k = r.uniform(22.2, 25.4), r.uniform(-0.9, 3.4), r.uniform(0.05, 0.16)
            t = r.uniform(0, 6)
            p.poly([(u + k * math.cos(t + a), v + k * math.sin(t + a), ROOF + 0.012) for a in (0, 1.9, 3.6)], "fall")


def under_the_carriage():
    with S.part("under the carriage") as p:
        p.move = CAR
        p.box(6.4, 9.6, 0.1, 1.5, -1.72, -0.98, "train_low", skip="t"); p.box(10.2, 12.0, 0.3, 1.5, -1.55, -0.98, "train_low", skip="t")
        for u in (6.8, 7.4, 8.0, 8.6, 9.2):
            p.wire([(u, 0.09, -1.62), (u, 0.09, -1.08)], 0.6)
        bogie(p, 4.0, 0.0)
    with S.part("loose bogie") as p:                                       # the one at the tail hangs by one bolt
        p.move = CAR @ Matrix.Translation((17.2, 0, -1.0)) @ Matrix.Rotation(math.radians(13), 4, "Y") @ Matrix.Translation((-17.2, 0, 1.0))
        bogie(p, 17.2, 0.0)
    with S.part("cables under the carriage") as p:
        a, b = WORLD(9.8, -1.0), WORLD(12.2, -1.0)
        sag(p, (a[0], 0.4, a[1]), (b[0], 0.4, b[1]), 1.2, 1.4)
        q = WORLD(15.6, -1.0)
        p.tube(smooth([(q[0], 0.5, q[1]), (q[0] + 0.1, 0.5, q[1] - 1.0), (q[0] - 0.25, 0.5, q[1] - 1.9), (q[0] - 0.05, 0.5, q[1] - 2.6)], 5), 0.045, "cable", 6)


def pool_on(p, x, y, a, b, line, mat="hall_pool"):
    """The light of a lamp on a floor that is bent: one piece for every slope of it."""
    q = [(x + a * math.cos(math.tau * i / 32), y + b * math.sin(math.tau * i / 32)) for i in range(32)]
    for (x0, z0), (x1, z1) in zip(line, line[1:]):
        k = cut(q, x0, x1, F + 0.10, 9)
        if len(k) > 2 and x1 > x0:
            p.poly([(u, v, at(line, u) + 0.014) for u, v in k], mat)


def torn_belly():
    """Between the boxes and the loose bogie the belly is torn open. The light of the carriage falls through it onto the fallen slab, and a bench
    hangs out of it by one end."""
    a, b = (LOCAL(x, at([(26, ROOF), (47, GAL)], x))[0] for x in TEAR)
    with S.part("torn belly", sun=0, floor=2) as p:                        # what one sees of the lit inside, only from below
        p.move = CAR
        q = [(a - 0.1, F + 0.05), (b + 0.35, F + 0.05), (b + 0.35, 1.60), (a - 0.1, 1.60)]
        p.poly([(x, y, -0.36) for x, y in q[::-1]], "warm_floor")
        p.poly([(a, 1.585, -0.95), (b + 0.3, 1.585, -0.95), (b + 0.3, 1.585, -0.36), (a, 1.585, -0.36)], "warm_shade")
        for u, y1, t in ((a + 0.55, 1.58, 0.0), (a + 1.35, 0.55, 0.12), (a + 2.10, 1.58, 0.0), (a + 2.75, 1.58, 0.0)):        # the joists of the floor
            p.extrude([(u - 0.05, F + 0.40), (u + 0.05, F + 0.40), (u + t + 0.05, y1), (u + t - 0.05, y1)], "xy", -0.64, -0.48, "warm_dark")
    with S.part("torn belly, its two ends", floor=2) as p:                 # floor=2: else the game draws them over the rim of the floor
        for x, k in ((TEAR[0], 1), (TEAR[1], -1)):
            q = at([(26, ROOF), (47, GAL)], x)
            p.poly([(x, F, q - 1.0), (x, 1.60, q - 1.0), (x, 1.60, q - 0.60), (x, F, q - 0.60)][::k], "train")
    x, z = WORLD(a + 0.80, -1.0)
    with S.part("hanging bench", sun=0) as p:
        p.move = Matrix.Translation((x, 1.0, z + 0.42)) @ Matrix.Rotation(math.radians(66), 4, "Y")
        p.box(0, 2.25, -0.30, 0.26, 0.0, 0.20, "store_seat", bottom="warm_dark"); p.box(0, 2.25, 0.06, 0.26, 0.20, 0.72, "store_seat"); p.box(0.05, 2.2, -0.14, 0.26, -0.34, 0.0, "warm_dark", skip="t")
        for u in (0.75, 1.50):
            p.wire([(u, -0.305, 0.0), (u, -0.305, 0.20), (u, 0.055, 0.21), (u, 0.055, 0.72)], 0.5)
        p.cyl((2.25, -0.30, -0.02), (2.25, -0.30, 1.25), 0.04, "hall_gold", 8)
    with S.part("cables of the belly") as p:
        for u, y, q in ((a + 0.16, 0.3, ((0, 0), (0.05, -0.6), (-0.10, -1.1), (0.03, -1.5))), (a + 2.62, 0.7, ((0, 0), (0.05, -0.8), (-0.14, -1.5), (-0.02, -2.1)))):
            c, d = WORLD(u, -0.6)
            p.tube(smooth([(c + s, y, d + t) for s, t in q], 5), 0.034, "cable", 6)
    slab = [(35, 0), (38, 1), (40, 1), (43, 0)]
    with S.part("light out of the belly", sun=0, line=0) as p:
        l, r = WORLD(a + 0.05, -1.0), WORLD(b - 0.05, -1.0)
        p.mark([(36.0, at(slab, 36.0)), (38, 1), (40, 1), (41.9, at(slab, 41.9)), r, l], 1.9, "store_beam", 0.0)
        pool_on(p, 39.0, 0.9, 2.7, 1.7, slab)


def bogie(p, u, y):
    """Two axles in a frame."""
    p.extrude([(u - 1.7, -1.30), (u - 1.3, -1.62), (u - 0.5, -1.62), (u - 0.3, -1.85), (u + 0.3, -1.85), (u + 0.5, -1.62), (u + 1.3, -1.62), (u + 1.7, -1.30), (u + 0.5, -1.05), (u - 0.5, -1.05)], "xz", 0.10, 0.30, "train_low")
    p.box(u - 0.45, u + 0.45, 0.3, 1.5, -1.6, -0.96, "navy")
    for s in (-1.05, 1.05):
        p.cyl((u + s, 0.62, -1.66), (u + s, 0.34, -1.66), 0.60, "navy", 26, cap="navy_edge"); p.cyl((u + s, 0.36, -1.66), (u + s, 0.30, -1.66), 0.50, "train_low", 26); p.cyl((u + s, 0.32, -1.66), (u + s, 0.05, -1.66), 0.20, "train_frame", 14)
        p.cyl((u + s, 1.5, -1.66), (u + s, 0.5, -1.66), 0.09, "navy", 8); p.cyl((u + s, 1.6, -1.66), (u + s, 1.36, -1.66), 0.60, "navy", 26)
    for s in (-0.25, 0.0, 0.25):
        p.cyl((u + s, 0.02, -1.78), (u + s, 0.02, -1.22), 0.08, "train_frame", 8)


def torn_end():
    """The end wall of the carriage broke off and hangs over the fountain: lamps, sign, and a door that swings."""
    x, y, z = 46.55, 1.95, 6.0                                             # so far in that nothing of it shows beyond the edge of the stub
    with S.part("torn end of the carriage") as p:
        p.move = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(8), 4, "Y")
        out = rounded(-1.75, 1.75, -3.85, 0.1, 0.55, 6, "ab")
        out = [(-1.75, -3.35), (-1.2, -3.85), (0.55, -3.85), (0.8, -3.6), (1.1, -3.85), (1.75, -3.3), (1.75, -0.7), (1.45, -0.2), (0.9, 0.1), (-0.9, 0.1), (-1.45, -0.2), (-1.75, -0.7)]
        holes = [rect(-0.52, 0.52, -3.5, -0.95), rounded(-1.5, -0.75, -2.0, -0.95, 0.12, 3), rounded(0.75, 1.5, -2.0, -0.95, 0.12, 3)]
        p.extrude([out] + holes, "xz", 0, 0.16, "train", side="train_roof")
        for a, b in ((-1.75, -0.6), (0.6, 1.75)):
            p.mark(rect(a, b, -2.72, -2.42), 0, "stripe")
        p.extrude([rect(-0.62, 0.62, -3.6, -0.85), rect(-0.5, 0.5, -3.48, -0.97)], "xz", -0.08, 0, "train_frame")
        p.box(-0.6, 0.6, 0.3, 0.36, -3.55, -0.85, "lab_deep"); p.box(-0.6, -0.5, 0.16, 0.3, -3.55, -0.85, "lab_deep"); p.box(0.5, 0.6, 0.16, 0.3, -3.55, -0.85, "lab_deep")
        for i in range(1, 5):                                              # the folds of the torn bellows behind the door
            p.wire([(-0.5 + 0.2 * i, 0.29, -3.5), (-0.5 + 0.2 * i, 0.29, -0.95)], 0.7)
        for a, b in ((-1.52, -0.73), (0.73, 1.52)):
            p.box(a, b, 0.10, 0.13, -2.02, -0.93, "pane", skip="k")
            p.mark([(a + 0.12, -1.9), (a + 0.36, -1.9), (a + 0.62, -1.1), (a + 0.40, -1.1)], 0.10, "store_glass", 0.01)
        p.box(-0.62, 0.62, -0.06, 0.02, -0.68, -0.10, "train_low")
        for s in (-1, 1):
            p.cyl((s * 1.2, -0.10, -3.12), (s * 1.2, 0.02, -3.12), 0.27, "train_low", 20)
        for s in (-1, 1):
            p.tube([(s * 1.5, 0.08, 0.0), (s * 1.62, 0.08, 0.9)], 0.05, "navy_edge", 6)
        p.crack(-1.2, -2.2, 0, 0.7); p.crack(1.3, -0.6, 0, 0.5)
    with S.part("lights of the torn end", sun=0) as p:
        p.move = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(8), 4, "Y")
        for s in (-1, 1):
            p.mark(circle(s * 1.2, -3.12, 0.19, 20), -0.10, "store_tail", 0.01)
        p.mark(rounded(-0.55, 0.55, -0.62, -0.16, 0.06, 3), -0.06, "vend_glow", 0.01)
    k = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(8), 4, "Y") @ Vector((0, 0, -0.39))
    for g, when in ((8, 1), (-8, 2)):                                      # the board leans the other way in the turned room, the number has to follow it
        with S.part("route of the torn end" + (", turned" if when == 2 else ""), sun=0, reads=1, when=when) as p:
            p.move = Matrix.Translation(k) @ Matrix.Rotation(math.radians(g), 4, "Y") @ Matrix.Translation((0, 0, 0.39))
            letters(p, "23", [0.0], -0.56, 0.34, -0.075, "sign_ink", 0.2)
    with S.part("halo of the tail lamps", sun=0, line=0) as p:
        p.move = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(8), 4, "Y")
        for s in (-1, 1):
            p.mark(circle(s * 1.2, -3.12, 0.62, 24), -0.12, "store_halo", 0.01)
    with S.part("swinging door") as p:
        p.move = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(8), 4, "Y") @ Matrix.Translation((0.52, -0.05, -0.95)) @ Matrix.Rotation(math.radians(-62), 4, "Z") @ Matrix.Rotation(math.radians(7), 4, "Y")
        p.extrude([rect(0, 1.0, -2.5, 0), rounded(0.2, 0.8, -1.1, -0.25, 0.1, 3)], "xz", -0.04, 0.04, "train_low")


# ================================================================== the roof
def glass_roof():
    """The glass roof of the well: whole on the left, torn open from where the carriage came down."""
    y0, y1, ym, top = 2.2, 10.8, 6.5, 17.0
    rise = lambda y: ROOF + 0.12 + (top - ROOF - 0.12) * (1 - abs(y - ym) / (ym - y0))
    def rib(p, x, a, b, bow=0.0, r=0.10):
        q = [(x + bow * i / 6 * i / 6, a + (b - a) * i / 6, rise(a + (b - a) * i / 6) - abs(bow) * 0.5 * (i / 6) ** 3) for i in range(7)]
        p.tube(q if bow else [q[0], q[-1]], r, "navy", 6)
    with S.part("glass roof, iron", line=0.9) as p:
        p.box(26, 38.2, y0 - 0.2, y0 + 0.1, ROOF - 0.35, ROOF + 0.22, "navy"); p.box(26, 60.4, y1 - 0.1, y1 + 0.4, ROOF - 0.05, ROOF + 0.3, "navy")
        p.box(26, 38.6, ym - 0.12, ym + 0.12, top - 0.1, top + 0.14, "navy")
        for i in range(7):
            x = 26.2 + 2 * i
            rib(p, x, y0, ym); rib(p, x, y1, ym)
        for y in (4.35, 8.65):
            p.tube([(26, y, rise(y)), (38.4, y, rise(y))], 0.07, "navy", 6)
        for x, a, b, bow in ((40.2, y1, 7.4, 0.2), (42.2, y1, 8.9, 0.5), (44.2, y1, 8.2, -0.3), (46.2, y1, 9.4, 0.4), (48.2, y1, 8.6, 0.5), (50.2, y1, 9.6, -0.4), (52.2, y1, 8.9, 0.3)):
            rib(p, x, a, b, bow)
        rib(p, 40.2, ym, 4.6, 0.9)
        for x, a in ((54.4, 7.9), (56.4, 7.2)):
            rib(p, x, y1, a, 0.15)
        p.tube(bend([(38.6, ym, top), (40.0, ym, top - 0.1), (41.0, ym - 0.2, top - 0.7), (41.6, ym - 0.3, top - 1.7)], 0.5), 0.11, "navy", 6)
    with S.part("glass roof, glass", sun=0, cast=0, line=0.4) as p:
        q = lambda a, b, c, d: [(a, c, rise(c)), (b, c, rise(c)), (b, d, rise(d)), (a, d, rise(d))]
        for i in range(6):
            a = 26.2 + 2 * i
            for c, d in ((y0, 4.35), (4.35, ym)):
                p.poly(q(a + 0.08, a + 1.92, c, d), "store_glass")
        p.poly([(38.28, 4.35, rise(4.35)), (39.4, 4.85, rise(4.85)), (39.7, ym, rise(ym)), (38.28, ym, rise(ym))], "store_glass")
        for a, b in ((38.2, 0.9), (40.2, 0.6), (44.2, 1.0), (48.2, 0.7), (50.2, 0.9), (54.6, 1.0)):       # shards in the far half
            p.poly([(a + 0.08, y1, rise(y1)), (a + 1.92, y1, rise(y1)), (a + 1.3, y1 - 0.9, rise(y1 - 0.9)), (a + 0.9, y1 - 2.6 * b, rise(y1 - 2.6 * b)), (a + 0.3, y1 - 1.2, rise(y1 - 1.2))], "store_glass")
    with S.part("broken rib over the hole") as p:                          # it hangs from the end of the plates. On the other side the torn rails hang down
        p.tube(smooth([(50.7, 1.72, ROOF - 0.4), (51.25, 1.72, ROOF - 0.6), (51.55, 1.72, ROOF - 1.6), (51.4, 1.72, ROOF - 2.9), (51.7, 1.72, ROOF - 3.9)], 4), 0.08, "navy", 6)


def plates():
    """What the rescue crew laid over the wreck: steel plates on beams. It is the way from the carriage to the hole."""
    z = ROOF
    with S.part("steel plates", floor=1) as p:
        # two rows of plates. The far one ends sooner: seen from the platform it would seem to reach further than one can stand
        p.extrude([(41, F), (52, F), (52, 0.3), (51.45, 0.3), (51.45, 1.9), (41, 1.9)], "xy", z - RIM, z, "deck_low", front="deck", sides=["deck_lip", "deck", "deck", "deck", "deck_lip", "deck"])
        p.box(41.0, 52, F + 0.06, F + 0.18, z - 0.62, z - RIM, "deck"); p.box(47.2, 51.45, 1.6, 1.8, z - 0.62, z - RIM, "deck", bottom="deck_low")
        for x in (43.2, 45.4, 47.6, 49.8):
            p.wire([(x, F + 0.02, z + 0.005), (x, 1.88, z + 0.005)], 0.6)
        for x in (43.35, 45.55, 47.75, 49.95):
            for d in (0, 1.75):
                for y in (F + 0.3, 1.6):
                    c = circle(min(x + d, 51.3) if y > 0.3 else x + d, y, 0.05, 8)
                    p.wire([(a, b, z + 0.006) for a, b in c + c[:1]], 0.4)
        p.mark(rect(41.2, 51.95, z - 0.35, z - 0.27), F + 0.06, "store_brass", 0.012)      # not a floor of the house, so no tiles: the crew painted one yellow line
    with S.part("beams under the plates") as p:
        p.extrude([(41.0, 13.38), (47.4, 13.38), (47.4, 12.2), (47.0, 12.0), (44.0, 13.0), (41.0, 13.9)], "xz", F + 0.5, 1.6, "roof")       # what is left between the carriage and the plates
        # Cross beams. In front of her they are only a flat bar at the foot of the girder: what lies close under a wet floor there shows through it, lines up to 0.1 behind her too
        for x in (47.6, 49.8, 51.3):
            p.extrude([(F + 0.18, z - 0.66), (1.6, z - 0.66), (1.6, z - RIM), (0.46, z - RIM), (0.40, z - 0.60), (F + 0.18, z - 0.60)], "yz", x - 0.08, x + 0.08, "deck_low", sides=["deck_low", "deck_low", "", "deck_low", "deck_low", "deck_low"])
        for a, b in ((45.9, 49.7), (46.6, 51.2)):                          # struts that stand on the roof of the carriage
            for y in (F + 0.34, 1.5):
                q = 14 - (a - 41) / 3
                p.tube([(a, y, q + 0.05), (b, y, z - 0.6)], 0.075, "deck", 6); p.box(a - 0.22, a + 0.16, y - 0.13, y + 0.13, q - 0.10, q + 0.10, "deck", skip="b")
        for x, q in ((42.4, ((0, 0), (-0.5, -0.5), (-0.3, -1.1))), (44.8, ((0, 0), (0.5, -0.5), (0.25, -1.0)))):
            p.tube([(x + a, F + 0.3, z - 0.6 + b) for a, b in q], 0.06, "navy_edge", 6)
        p.rail([(41, 14), (52, 14)], 41.6, 51.4, 1.75, "rail", 1.1, 2.4, 0.045)


def terrace():
    z = ROOF
    with S.part("terrace floor", floor=1) as p:
        p.ground([(8, z), (26, z)], F, 12.0, top="floor", deep=0.92, side="edge")
        house_edge(p, [(10.05, z), (25.95, z)], True); dice_as_before(11, 25, z - RIM, F, "edge", 0.8)
        for x in range(12, 26, 2):
            p.wire([(x, F + 0.12, z + 0.004), (x, 12, z + 0.004)], 0.35)
        for y in (0.4, 2.3, 4.2, 6.1, 8.0, 10.0):
            p.wire([(10, y, z + 0.004), (26, y, z + 0.004)], 0.35)
    with S.part("parapet") as p:
        p.box(8, 10, F, 3.2, z, 17.7, "wall", right="wall"); p.box(7.88, 10.12, F - 0.12, 3.32, 17.7, 18, "stone", top="stone")
        p.box(7.95, 10.05, F - 0.05, 3.25, z + 0.9, z + 1.06, "stone", skip="k")
        p.box(8, 10, 3.2, 12, z, z + 1.1, "wall"); p.box(7.9, 10.1, 3.2, 12, z + 1.1, z + 1.25, "stone")
        p.box(10, 26, 11.6, 12, z, z + 0.9, "wall"); p.box(10, 26, 11.5, 12.1, z + 0.9, z + 1.05, "stone")
        p.railing(10.1, 26, 11.8, z + 1.05, "rail", 0.8, 2.6, 0.05)
        for x, h in ((8.5, 1.4), (9.5, 0.8)):
            p.drip(x, 17.7, F, h, "wall_drip")


def right_roof():
    z = ROOF
    line = [(57, z), (61, z), (64, STATION), (90, STATION)]
    with S.part("end of the line", floor=1) as p:
        p.ground(line, F, 4.4, low=13.0, top="floor", side="edge", smooth=True, ends="a", rim="stone")
        break_off(p, 57, 4.4, z, 13.0, LINE_END, "edge", "stone")
        red_line(p, piece(line, 57.4, 90)); p.chips(58, 60.8, z - RIM, F, "edge", 0.7, 0.3); p.chips(65, 79, STATION - RIM, F, "edge", 0.8)
        for x in range(66, 90, 4):
            p.wire([(x, F + 0.12, STATION + 0.004), (x, 4.4, STATION + 0.004)], 0.35)
        p.poly([(64.1, 3.66, STATION + 0.006), (90, 3.66, STATION + 0.006), (90, 3.92, STATION + 0.006), (64.1, 3.92, STATION + 0.006)], "hall_gold")
        p.wire([(64.2, 1.2, STATION + 0.004), (90, 1.2, STATION + 0.004)], 0.4)
    with S.part("girder of the platform") as p:                            # the steel that carries the end of the line
        p.box(57.12, 76, F - 0.03, F, 13.02, 13.62, "deck_low", skip="k"); p.box(57.05, 76, F - 0.12, F, 13.62, 13.74, "deck", skip="k"); p.box(57.05, 76, F - 0.12, F, 12.96, 13.06, "deck", skip="k")
        for i in range(13):
            x = 57.5 + 1.5 * i
            p.box(x - 0.05, x + 0.05, F - 0.10, F - 0.03, 13.06, 13.62, "deck", skip="ktb")
        p.bolts([(57.75 + 0.5 * i, 13.52) for i in range(36) if i % 3 != 2], F - 0.03, 0.035, 0.35)
    with S.part("track bed", floor=1) as p:
        p.extrude([BED_END[0], (90, 4.4), (90, 9.8)] + BED_END[:0:-1], "xy", 13.0, z, "edge", front="asphalt", sides=[""] + ["edge"] * 7); p.box(60, 90, 9.6, 10.0, z, z + 0.7, "wall"); p.box(59.95, 90, 9.5, 10.1, z + 0.7, z + 0.85, "stone")
    with S.part("track") as p:
        for i in range(24):
            x = 61.6 + 1.2 * i
            p.box(x, x + 0.42, 5.5, 8.1, z, z + 0.12, "wood_dark", skip="b")
        for y in (6.0, 7.6):
            p.box(61.2, 90, y - 0.06, y + 0.06, z + 0.12, z + 0.30, "navy_edge")
        for q in ([(61.2, 6.0, 0.2), (60.2, 5.35, 0.12), (59.1, 4.1, 0.06), (58.3, 2.95, 0.05), (57.75, 2.25, 0.04), (57.45, 1.95, -0.2), (57.32, 1.85, -0.8), (57.3, 1.85, -1.25)],
                  [(61.2, 7.6, 0.2), (60.4, 6.8, 0.12), (59.5, 5.55, 0.06), (58.75, 4.3, 0.05), (58.15, 3.55, 0.04), (57.72, 3.15, -0.2), (57.6, 3.05, -0.85), (57.58, 3.05, -1.3)]):
            p.tube(smooth([(x, y, z + h) for x, y, h in q], 4), 0.085, "navy_edge", 6)      # torn off, they point at where the carriage went, and hang down over the break
    with S.part("buffer") as p:
        buffer(p)


def buffer(p):
    """What the carriage ran through: a heavy striped beam on two frames of rail, broken in the middle."""
    z = ROOF
    for x, y, h, a, b, l in ((60.85, 7.9, 1.05, -12, -13, 1.7), (59.55, 5.6, 0.62, 24, 21, 1.5)):
        p.move = Matrix.Translation((x, y, z + h)) @ Matrix.Rotation(math.radians(a), 4, "Z") @ Matrix.Rotation(math.radians(b), 4, "Y")
        p.box(-l / 2, l / 2, -0.22, 0.22, -0.34, 0.34, "hall_cream")
        for i in range(3):
            q = -l / 2 + 0.06 + l / 3 * i
            p.mark([(q, -0.34), (q + l / 6, -0.34), (q + l / 6 + 0.18, 0.34), (q + 0.18, 0.34)], -0.22, "banner", 0.01)
        p.cyl((0.1, -0.22, 0), (0.1, -0.62, 0), 0.12, "navy_edge", 12); p.cyl((0.1, -0.60, 0), (0.1, -0.74, 0), 0.36, "navy_edge", 24)
    p.move = Matrix.Identity(4)
    for a, b in (((60.5, 8.1, z), (60.2, 8.1, z + 1.3)), ((59.4, 8.1, z), (60.2, 8.1, z + 1.1)), ((61.4, 8.2, z), (60.2, 8.1, z + 1.1)), ((58.1, 5.9, z), (58.4, 5.8, z + 0.7)), ((59.3, 6.0, z), (58.5, 5.8, z + 0.6))):
        p.tube([(x + 0.95, y, h) for x, y, h in (a, b)], 0.075, "navy_edge", 6)


def resting_train():
    """The rest of the train still stands at the platform, with its lights on."""
    x0, x1, y, z0, z1 = 70.2, 96.0, 5.6, STATION + 0.25, STATION + 4.55
    deep = 2.8
    wins = [73.4 + 3.35 * i for i in range(6)]
    with S.part("train") as p:
        out = [(x0 + 0.3, z0), (x1, z0), (x1, z1), (x0 + 0.9, z1), (x0 + 0.5, z1 - 0.2), (x0 + 0.7, z1 - 0.9), (x0 + 0.25, z1 - 1.5), (x0 + 0.45, z1 - 2.3), (x0, z1 - 3.0), (x0 + 0.2, z1 - 3.7)]
        holes = [rounded(a, a + 2.55, STATION + 1.86, STATION + 3.62, 0.3, 5) for a in wins]
        p.extrude([out] + holes, "xz", y, y + 0.16, "train", side="train_frame")
        p.box(x0 + 0.6, x1, y + 0.16, y + deep, z1 - 0.16, z1, "train_roof"); p.box(x0 + 0.5, x1, y + 0.16, y + deep, z0, z0 + 0.16, "warm_floor")
        for a in wins:
            c, d = a + 1.275, STATION + 2.74
            big = [(c + (q[0] - c) * 1.07, d + (q[1] - d) * 1.10) for q in rounded(a, a + 2.55, STATION + 1.86, STATION + 3.62, 0.3, 5)]
            p.extrude([big, rounded(a, a + 2.55, STATION + 1.86, STATION + 3.62, 0.3, 5)], "xz", y - 0.03, y, "train_frame")
        p.box(x0 + 0.35, x1, y - 0.015, y, STATION + 1.02, STATION + 1.36, "stripe", skip="k")
        p.wire([(x0 + 0.7, y - 0.01, STATION + 4.05), (x1, y - 0.01, STATION + 4.05)], 0.55)
        for x, h in ((72.9, 0.35), (76.4, 0.2), (79.8, 0.3)):
            p.drip(x, STATION + 4.05, y, h, "train_drip")
    with S.part("train inside", sun=0, line=0.75) as p:
        a, b, e = x0 + 0.7, x1, STATION
        p.box(a, b, y + deep - 0.2, y + deep, z0, z1 - 0.16, "window"); p.box(a, b, y + 0.3, y + deep - 0.2, e + 3.95, e + 4.1, "window_shade")
        p.box(a, b, y + 1.5, y + 1.6, e + 3.05, e + 3.26, "glass_glare")
        for i, w in enumerate(wins):
            p.box(w + 0.28, w + 0.42, y + 1.9, y + 2.0, z0, e + 4.0, "window_shade")
            for k in (0.55, 1.95) if i % 2 else (1.75,):
                p.wire([(w + k, y + 0.75, e + 3.7), (w + k, y + 0.75, e + 3.16)], 1.0)
                q = rounded(w + k - 0.075, w + k + 0.075, e + 2.90, e + 3.18, 0.07, 3)
                p.wire([(u, y + 0.75, v) for u, v in q + q[:1]], 1.0)
            for k in (0.5, 1.28):
                p.extrude(rounded(w + k, w + k + 0.68, e + 0.6, e + 2.42, 0.14, 4, "cd"), "xz", y + 0.55, y + 0.95, "seat")
    with S.part("train roof") as p:
        p.extrude(rounded(x0 + 2.2, x1, z1, z1 + 0.44, 0.40, 6, "d"), "xz", y + 0.35, y + 2.0, "train_top")
        p.box(x0 + 0.5, x1, y + 0.12, y + deep, ROOF + 0.1, z0, "train_low")
        for i in range(10):                                                # the torn bellows
            pass


# ================================================================== the things of the place
def row(p, text, x0, z, k, y, mat, w=0.13, gap=0.30):
    """Katakana side by side. The long bar lies flat here."""
    for i, c in enumerate(text):
        for s in ((((.06, .52), (.94, .52)),) if c == "ー" else KANA[c]):
            stroke(p, [(x0 + (u + i * (1 + gap)) * k, z + v * k) for u, v in s], w * k, y, mat)
    return (len(text) * (1 + gap) - gap) * k


def hanging_sign(name, x, y, z, top, up, down, way=1, bent=False):
    """A sign over the lane. It says one thing to somebody who goes up, and another to somebody who comes down. way: -1 where up is to the left.
    bent: down is through the gap that lies ahead, on the same side as up: an arrow there and down."""
    w, h = 3.6, 1.10
    m = z + h / 2
    with S.part(name, sun=0) as p:
        p.box(x - w / 2, x + w / 2, y, y + 0.16, z, z + h, "store_sign"); p.box(x - w / 2 - 0.06, x + w / 2 + 0.06, y - 0.03, y + 0.19, z + h, z + h + 0.09, "hall_gold"); p.box(x - w / 2 - 0.06, x + w / 2 + 0.06, y - 0.03, y + 0.19, z - 0.07, z, "hall_gold")
        for s in (-1, 1):
            p.box(x + s * 1.3 - 0.03, x + s * 1.3 + 0.03, y + 0.05, y + 0.11, z + h + 0.09, top, "frame")
    with S.part(name + ", up", when=1, sun=0) as p:
        along(p, (x - way * 0.05, m), (x + way * 0.98, m), 0.17, y, "store_line")
    with S.part(name + ", up, what", when=1, reads=1, sun=0) as p:
        letters(p, up, [x - way * 0.98], z + 0.19, 0.72, y, "store_line", 0.17)
    with S.part(name + ", down", when=2, sun=0) as p:
        turn_back(p, [(x + way * 0.10, m + 0.33), (x + way * 0.95, m + 0.33), (x + way * 0.95, m + 0.03)] if bent else [(x - way * 0.05, m), (x - way * 0.98, m)], y, 0.15 if bent else 0.17, "store_line")
    with S.part(name + ", down, what", when=2, reads=1, sun=0) as p:
        letters(p, down, [x - way * 0.85 if bent else x + way * 0.85], z + 0.23, 0.62, y, "store_line", 0.17)


def dummy(p, x, y, z, coat, look=1, long=True, arm=False):
    """A figure for clothes, without a face."""
    P = lambda *q: [(x + look * u, z + v) for u, v in q]
    p.lathe(x, y, [(0.30, z), (0.30, z + 0.05), (0.04, z + 0.08), (0.04, z + 0.9)], "hall_gold", 14)
    low = 0.62 if long else 1.0
    if not long:
        p.extrude(P((-0.17, 0.10), (0.16, 0.10), (0.19, 1.1), (-0.2, 1.1)), "xz", y - 0.10, y + 0.10, "navy")
    p.extrude(P((-0.34, low), (0.36, low), (0.27, 1.20), (0.31, 1.62), (0.13, 1.76), (-0.13, 1.76), (-0.30, 1.62), (-0.25, 1.20)), "xz", y - 0.15, y + 0.15, coat)
    p.wire([(x + look * 0.03, y - 0.16, z + low + 0.02), (x + look * 0.03, y - 0.16, z + 1.62)], 0.5)
    p.extrude(P((-0.36, 1.58), (-0.24, 1.60), (-0.26, 1.0), (-0.36, 0.86), (-0.44, 0.94)), "xz", y - 0.19, y - 0.06, coat)
    p.extrude(P((0.24, 1.60), (0.36, 1.58), (0.66, 1.20), (0.58, 1.10), (0.28, 1.28)) if arm else P((0.24, 1.60), (0.36, 1.58), (0.42, 0.94), (0.34, 0.86), (0.25, 1.0)), "xz", y - 0.19, y - 0.06, coat)
    p.extrude(P((-0.06, 1.72), (0.07, 1.72), (0.07, 1.90), (-0.06, 1.90)), "xz", y - 0.05, y + 0.05, "hall_cream")
    p.extrude([(x + look * 0.03 + 0.13 * math.cos(math.tau * i / 14), z + 2.03 + 0.17 * math.sin(math.tau * i / 14)) for i in range(14)], "xz", y - 0.09, y + 0.09, "hall_cream")


def hat(p, x, y, z, kind, mat, band="navy", k=1.0):
    if kind == 0:                                                          # a bowler
        p.lathe(x, y, [(0.30 * k, z), (0.31 * k, z + 0.03), (0.19 * k, z + 0.04), (0.19 * k, z + 0.10), (0.18 * k, z + 0.17), (0.11 * k, z + 0.24), (0.03, z + 0.26)], mat, 16, sides=[mat, mat, band, mat, mat, mat])
    elif kind == 1:                                                        # a flat straw hat
        p.lathe(x, y, [(0.34 * k, z), (0.34 * k, z + 0.03), (0.19 * k, z + 0.03), (0.19 * k, z + 0.09), (0.18 * k, z + 0.17)], mat, 16, sides=[mat, mat, band, mat])
    else:                                                                  # a bell-shaped one
        p.lathe(x, y, [(0.27 * k, z), (0.20 * k, z + 0.09), (0.20 * k, z + 0.13), (0.17 * k, z + 0.23), (0.09 * k, z + 0.30), (0.02, z + 0.31)], mat, 16, sides=[mat, band, mat, mat, mat])


def brolly(p, x, y, z, r, mat, lean=0.0, way=1):
    """An open umbrella, seen from the side: eight points along its edge, a cap, a crook. z: its tip."""
    M, p.move = p.move, p.move @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(lean, 4, "Y")
    n = 8
    for i in range(n):
        a, b, m = math.tau * i / n, math.tau * (i + 1) / n, math.tau * (i + 0.5) / n
        P = lambda t, k, h: (k * r * math.cos(t), k * r * math.sin(t), -h * r)
        for (k, h), (k2, h2) in (((0.0, 0.0), (0.45, 0.12)), ((0.45, 0.12), (0.8, 0.34))):
            q = [P(a, k, h), P(a, k2, h2), P(b, k2, h2), P(b, k, h)]
            q = q[1:] if k == 0 else q
            p.poly(q, mat); p.poly(q[::-1], mat)
        q = [P(a, 0.8, 0.34), P(a, 1.0, 0.58), P(m, 0.90, 0.50), P(b, 1.0, 0.58), P(b, 0.8, 0.34)]
        p.poly(q, mat); p.poly(q[::-1], mat)
    p.cyl((0, 0, 0.14 * r), (0, 0, -1.35 * r), 0.025, "wood_dark", 6)
    p.wire([(0, 0, -1.35 * r), (way * 0.02, 0, -1.5 * r), (way * 0.12, 0, -1.55 * r), (way * 0.2, 0, -1.45 * r)], 1.6)
    p.move = M


def paper_umbrella(p, x, z, r, y, mat, ring_mat, n=16):
    """An open paper umbrella that shows its top to the viewer."""
    q = [(x + r * (1 if i % 2 == 0 else 0.955) * math.cos(math.tau * i / (2 * n)), z + r * (1 if i % 2 == 0 else 0.955) * math.sin(math.tau * i / (2 * n))) for i in range(2 * n)]
    p.extrude(q, "xz", y, y + 0.06, mat)
    out, inn = circle(x, z, r * 0.74, 32), circle(x, z, r * 0.56, 32)
    for i in range(32):
        j = (i + 1) % 32
        p.mark([out[i], out[j], inn[j], inn[i]], y, ring_mat, 0.008)
    for i in range(n):
        a = math.tau * i / n
        p.wire([(x + r * 0.12 * math.cos(a), y - 0.012, z + r * 0.12 * math.sin(a)), (x + r * math.cos(a), y - 0.012, z + r * math.sin(a))], 0.45)
    p.mark(circle(x, z, r * 0.12, 12), y, "navy", 0.012)


def show_window():
    """The low wing on the street, with one big window."""
    y, o = 7.4, -3.7                                                       # o: how far all of it is moved along the street
    with S.part("wing on the street") as p:
        p.extrude([rect(-9, 8.2, 0, 5.9), rect(0.9 + o, 7.0 + o, 0.85, 4.35)], "xz", y, y + 0.4, "wall", side="lab_side")
        p.box(-9, 8.2, y - 0.10, y, 0, 0.62, "ring", skip="kb"); p.box(-9, 8.2, y - 0.3, y + 0.5, 5.9, 6.25, "ring"); p.box(-9, 8.2, y - 0.12, y, 5.05, 5.17, "hall_gold", skip="k")
        q, m = rect(0.9 + o, 7.0 + o, 0.85, 4.35), rect(0.62 + o, 7.28 + o, 0.62, 4.62)
        p.extrude([m, q], "xz", y - 0.16, y, "ring", side="ring_side")
        for x in (2.93 + o, 4.97 + o):
            p.box(x - 0.05, x + 0.05, y + 0.05, y + 0.2, 0.85, 4.35, "hall_gold", skip="tb")
        for x in (-4.6, 5.0, 7.4):                                             # flat pillars
            p.box(x - 0.5, x + 0.5, y - 0.14, y, 0.62, 5.05, "wall", skip="ktb"); p.box(x - 0.6, x + 0.6, y - 0.2, y, 4.8, 5.05, "hall_gold", skip="k")
        for x, h in ((-6.0, 1.2), (4.0, 0.8), (6.3, 1.5)):
            p.drip(x, 5.0, y, h, "wall_drip")
        p.mark(p.blot(6.0, 2.9, 0.6, 0.9, 14), y, "wall_flake")
    with S.part("behind the show window", sun=0, line=0.8) as p:
        p.box(0.6 + o, 7.3 + o, y + 2.4, y + 2.6, 0.5, 4.8, "warm"); p.box(0.6 + o, 7.3 + o, y + 0.4, y + 2.4, 0.5, 0.85, "warm_floor"); p.box(0.6 + o, 7.3 + o, y + 0.4, y + 2.4, 4.35, 4.6, "warm_dark"); p.box(0.5 + o, 0.7 + o, y + 0.4, y + 2.5, 0.5, 4.8, "warm_dark"); p.box(7.2 + o, 7.4 + o, y + 0.4, y + 2.5, 0.5, 4.8, "warm_dark")
        p.mark(circle(4.0 + o, 2.7, 1.35, 40), y + 2.4, "warm_glare")
        for x in (2.0 + o, 4.0 + o, 6.0 + o):
            p.box(x - 0.6, x + 0.6, y + 1.0, y + 1.3, 4.25, 4.35, "lamp")
    with S.part("figures in the show window", sun=0, line=0.8) as p:
        dummy(p, 1.95 + o, y + 1.2, 0.86, "banner", 1, True); dummy(p, 5.95 + o, y + 1.2, 0.86, "cloth_b", -1, True)
        dummy(p, 3.95 + o, y + 1.0, 0.86, "cloth", 1, True, True); hat(p, 3.98 + o, y + 1.0, 2.96, 2, "banner", "cloth", 0.8); hat(p, 1.98 + o, y + 1.2, 2.98, 0, "navy", "banner", 0.8); hat(p, 5.92 + o, y + 1.2, 2.98, 1, "cloth_c", "navy", 0.8)
        p.cyl((4.62 + o, y + 0.9, 2.02), (4.62 + o, y + 0.9, 3.0), 0.02, "wood_dark", 6); brolly(p, 4.62 + o, y + 0.9, 3.42, 0.72, "cloth_b", 0.12)
        p.lathe(6.8 + o, y + 1.4, [(0.05, 0.85), (0.05, 1.5)], "hall_gold", 8)
    with S.part("awning on the street") as p:
        n = 12
        for i in range(n):
            u, s = 0.7 + o + 6.5 * i / n, 6.5 / n
            m = "banner" if i % 2 else "cloth"
            p.extrude([(y, 4.95), (y, 4.80), (y - 1.35, 4.05), (y - 1.35, 4.17)], "yz", u, u + s, m)
            p.extrude([(u, 4.15), (u, 3.85), (u + s * 0.25, 3.74), (u + s * 0.75, 3.74), (u + s, 3.85), (u + s, 4.15)], "xz", y - 1.38, y - 1.35, m)


def street_sign():
    x, y, top = 6.1, 1.6, 9.5
    neon(S, "sign on the street", "デパート", x, y, top, 0.84, "neon_b")
    with S.part("sign on the street, post") as p:
        p.box(x - 0.09, x + 0.09, y + 0.40, y + 0.58, 0.1, top + 0.5, "frame"); p.box(x - 0.3, x + 0.3, y + 0.25, y + 0.73, 0.0, 0.16, "coping")
        for z in (top - 0.5, top - 4.0):
            p.box(x - 0.06, x + 0.06, y + 0.3, y + 0.42, z - 0.06, z + 0.06, "frame")
    with S.part("arrow under the sign", when=1) as p:
        p.box(x - 0.63, x + 0.63, y, y + 0.3, 4.05, 4.95, "neon_box")
        along(p, (x - 0.42, 4.5), (x + 0.16, 4.5), 0.13, y, "neon_c")
    with S.part("umbrella under the sign", when=2) as p:
        p.box(x - 0.63, x + 0.63, y, y + 0.3, 4.05, 4.95, "neon_box")
        q = [(x + 0.42 * math.cos(math.pi * i / 10), 4.48 + 0.33 * math.sin(math.pi * i / 10)) for i in range(11)]
        stroke(p, q + [(x - 0.14, 4.55), (x + 0.14, 4.55), q[0]], 0.06, y, "neon_a"); stroke(p, [(x, 4.55), (x, 4.2), (x + 0.14, 4.2)], 0.06, y, "neon_a")


def umbrella_stand():
    z = HALL
    canopy(S, "roof of the umbrella stand", 14, 19, 4, "banner", "cloth", -0.74, 2.3, 0.44)
    with S.part("umbrella stand") as p:
        for x in (14.2, 18.8):
            p.box(x - 0.09, x + 0.09, 2.05, 2.23, z, 3.86, "hall_gold")
        p.box(14.3, 18.7, 1.5, 2.6, z + 0.02, z + 0.98, "hall_teal", top="wood_lip"); p.box(14.2, 18.8, 1.4, 2.7, z + 0.92, z + 1.02, "wood_lip"); p.box(14.4, 18.6, 1.6, 2.6, z, z + 0.1, "navy")
        for i in range(4):
            u = 14.55 + 1.02 * i
            p.wire([(u, 1.49, z + 0.2), (u + 0.88, 1.49, z + 0.2), (u + 0.88, 1.49, z + 0.8), (u, 1.49, z + 0.8), (u, 1.49, z + 0.2)], 0.45)
        p.box(14.3, 18.7, 2.62, 2.72, z + 1.0, 3.86, "wood_dark")
        for x, mat, m2 in ((15.05, "cloth_b", "cloth"), (16.5, "cloth", "banner"), (17.95, "cloth_c", "cloth")):
            paper_umbrella(p, x, 3.0, 0.66, 2.46, mat, m2)
        for i in range(9):                                                 # rolled ones in a box
            u = 14.6 + 0.12 * i
            p.cyl((u, 1.95, z + 1.02), (u + 0.05 * math.sin(3 * i), 2.0, z + 1.55 + 0.08 * math.cos(5 * i)), 0.035, ("navy", "banner", "cloth_b")[i % 3], 6)
    with S.part("lamp of the umbrella stand", sun=0) as p:
        p.box(15.2, 17.8, 1.0, 1.25, 3.74, 3.82, "lamp"); shine(p, 16.5, 2.4, 3.72, 2.02, 3.6, 4.2, "hall_cone")
    with S.part("shadow of the umbrella stand", sun=0) as p:
        p.poly([(14.1, 1.15, z + 0.012), (18.9, 1.15, z + 0.012), (18.9, 1.5, z + 0.012), (14.1, 1.5, z + 0.012)], "hall_shade")


def hall_things():
    z = HALL
    a, b, c, d = HATS
    m = (a + b) / 2
    with S.part("hats, inside", sun=0, line=0.8) as p:
        p.box(a - 0.3, b + 0.3, SIDE + 0.95, SIDE + 1.1, 2.2, 6.0, "warm"); p.box(a - 0.1, b + 0.1, SIDE + 0.4, SIDE + 0.95, 2.3, 2.55, "warm_floor")
        for v in (3.36, 4.17):
            p.box(a, b, SIDE + 0.45, SIDE + 0.95, v - 0.05, v, "warm_dark")
        for i, (u, v) in enumerate(((m - 0.56, 2.55), (m, 2.55), (m + 0.56, 2.55), (m - 0.56, 3.36), (m, 3.36), (m + 0.56, 3.36), (m - 0.3, 4.17), (m + 0.3, 4.17))):
            p.cyl((u, SIDE + 0.65, v), (u, SIDE + 0.65, v + 0.2), 0.03, "hall_gold", 6); hat(p, u, SIDE + 0.65, v + 0.18, i % 3, ("banner", "cloth", "cloth_b", "navy", "cloth_c")[i % 5], "navy" if i % 5 != 3 else "banner", 0.74)
    with S.part("hats, frame") as p:
        p.extrude([grown(a, b, c, d, 0.2, 14), arch(a, b, c, d, 14)], "xz", SIDE - 0.12, SIDE + 0.02, "hall_gold", side="hall_gold")
    with S.part("umbrellas under the ceiling", sun=0) as p:                # they hang open, as a sky of cloth
        for x, y, h, r, mat, lean in ((14.7, 6.4, 6.3, 0.72, "banner", 0.10), (16.2, 7.2, 5.95, 0.80, "cloth_c", -0.08), (17.6, 6.4, 6.4, 0.62, "cloth_b", 0.0), (18.6, 7.4, 5.9, 0.74, "cloth", 0.08)):
            p.wire([(x, y, h), (x, y, 6.95)], 0.6)
            brolly(p, x, y, h, r, mat, lean)
    with S.part("lamps of the hall", sun=0) as p:
        for x in (13.45, 20.6):
            globe(p, x, 4.0, 5.3, 6.95, 0.40)
    with S.part("light of the hall lamps", sun=0) as p:
        for x in (13.45, 20.6):
            lit_floor(p, x, 3.2, z, 2.6, 2.2)
    hanging_sign("sign in the hall", 10.95, 2.6, 4.9, 6.95, "2F", "OUT")
    with S.part("name of the house", reads=1, sun=0) as p:                 # brass letters across the front
        row(p, "デパート", 12.55, 8.30, 1.62, F - 0.02, "store_brass", 0.14, 0.45)
    with S.part("name of the house, its lamps", sun=0) as p:               # small lamps over the letters
        for x in (13.35, 15.7, 18.05, 20.4):
            p.tube([(x, F, 10.45), (x, F - 0.42, 10.5), (x, F - 0.5, 10.36)], 0.03, "frame", 6); p.lathe(x, F - 0.5, [(0.17, 10.2), (0.05, 10.38)], "hall_gold", 10)
            p.mark([(x - 1.1, 7.85), (x + 1.1, 7.85), (x + 0.25, 10.2), (x - 0.25, 10.2)], F - 0.005, "hall_cone", 0.0)


def flood(p, x, y, z, h, k=1.0, tilt=-10):
    """A work lamp of the rescue crew on three legs: two square lights in yellow boxes."""
    p.cyl((x, y, z + 0.5), (x, y, z + h - 0.3), 0.04, "frame", 8)
    for a in (0.5, 2.6, 4.7):
        p.tube([(x, y, z + 0.8), (x + 0.5 * math.cos(a), y + 0.35 * math.sin(a), z + 0.02)], 0.03, "frame", 6)
    p.box(x - 0.62 * k, x + 0.62 * k, y - 0.03, y + 0.03, z + h - 0.34, z + h - 0.27, "frame")
    M = p.move
    for s in (-1, 1):
        p.move = M @ Matrix.Translation((x + s * 0.34 * k, y, z + h)) @ Matrix.Rotation(math.radians(tilt), 4, "Y")
        p.box(-0.28 * k, 0.28 * k, -0.14, 0.12, -0.22 * k, 0.22 * k, "vend_a"); p.mark(rect(-0.21 * k, 0.21 * k, -0.15 * k, 0.15 * k), -0.14, "lamp", 0.012)
        for q in (-0.07, 0.07):
            p.wire([(q * k, -0.16, -0.15 * k), (q * k, -0.16, 0.15 * k)], 0.5)
    p.move = M


def well_things():
    y = WALL
    with S.part("shops in the well, inside", sun=0, line=0.8) as p:
        for (a, b), wall in zip(SHOPS, ("warm", "warm")):
            p.box(a - 0.3, b + 0.3, y + 2.6, y + 2.8, 0, 4.6, wall); p.box(a - 0.3, b + 0.3, y + 0.5, y + 2.6, 0, 0.02, "warm_floor"); p.box(a - 0.35, a - 0.2, y + 0.5, y + 2.6, 0, 4.6, "warm_dark"); p.box(b + 0.2, b + 0.35, y + 0.5, y + 2.6, 0, 4.6, "warm_dark"); p.box(a - 0.3, b + 0.3, y + 0.5, y + 2.6, 4.4, 4.6, "warm_dark")
        a, b = SHOPS[0]
        for v in (1.9, 2.7, 3.5):                                          # rolls of cloth on shelves
            p.box(a, b, y + 2.2, y + 2.6, v - 0.06, v, "warm_dark")
            for i in range(8):
                u = a + 0.32 + 0.37 * i
                p.cyl((u, y + 2.05, v + 0.15), (u, y + 2.55, v + 0.15), 0.15, ("banner", "cloth", "cloth_b", "cloth_c", "navy")[(i * 2 + int(v * 3)) % 5], 12)
        dummy(p, a + 0.95, y + 1.3, 0.02, "cloth_b", 1, False); dummy(p, b - 0.8, y + 1.5, 0.02, "banner", -1, True)
        a, b = SHOPS[1]
        p.box(a + 0.3, a + 1.7, y + 1.6, y + 2.3, 0, 0.9, "warm_dark"); dummy(p, b - 0.9, y + 1.4, 0.02, "cloth", -1, True)
        for v in (1.9, 2.7):
            p.box(a, b, y + 2.3, y + 2.6, v - 0.06, v, "warm_dark")
            for i in range(9):
                u = a + 0.25 + 0.36 * i
                p.box(u, u + 0.24, y + 2.3, y + 2.5, v, v + 0.24 + 0.1 * (i % 3), ("cloth", "banner", "cloth_c", "cloth_b")[(i + int(v * 5)) % 4])
    with S.part("shops in the well, fronts") as p:
        for a, b in SHOPS:
            p.extrude([grown(a, b, 0.02, 2.5, 0.22, 14)[2:] , ] if False else [grown(a, b, 0.24, 2.5, 0.22, 14), arch(a, b, 0.02, 2.5, 14)], "xz", y - 0.14, y + 0.02, "navy", side="navy_edge")
            m = (a + b) / 2
            p.box(a, b, y + 0.1, y + 0.2, 2.44, 2.56, "navy"); p.box(m - 0.05, m + 0.05, y + 0.1, y + 0.2, 0.02, 4.05, "navy")
            for x in (a + 0.02, b - 0.10):
                p.box(x, x + 0.08, y + 0.1, y + 0.2, 0.02, 2.5, "navy")
        a, b = SHOPS[1]
        shutter(p, a + 0.02, b - 0.02, 1.25, 2.46, y + 0.02, "shutter")
    with S.part("boards of the shops", sun=0) as p:
        for x in (30.72, 41.12):
            p.box(x - 0.33, x + 0.33, y - 0.62, y - 0.50, 3.1, 5.2, "navy"); p.box(x - 0.36, x + 0.36, y - 0.64, y - 0.48, 5.2, 5.28, "hall_gold"); p.box(x - 0.03, x + 0.03, y - 0.46, y, 4.9, 4.96, "frame"); p.box(x - 0.03, x + 0.03, y - 0.46, y, 3.3, 3.36, "frame")
    with S.part("name of the cloth shop", reads=1, sun=0) as p:
        word(p, "コート", 30.72, 5.02, 0.44, y - 0.62, "hall_line", 0.13)
    with S.part("name of the ribbon shop", reads=1, sun=0) as p:
        word(p, "リボン", 41.12, 5.02, 0.44, y - 0.62, "hall_line", 0.13)
    with S.part("wheels on the floor") as p:                               # one axle of the carriage tore off and rolled here
        x, d = 31.7, 7.4
        p.move = Matrix.Translation((x, d, 0.95)) @ Matrix.Rotation(math.radians(66), 4, "Z") @ Matrix.Rotation(math.radians(-9), 4, "Y")
        for a in (-1.0, 1.0):
            e = -1
            p.cyl((a + 0.10, 0, 0), (a - 0.12, 0, 0), 0.86, "navy_edge", 34, cap="train_low"); p.cyl((a + 0.10, 0, 0), (a + 0.20, 0, 0), 0.98, "navy_edge", 34, cap="navy")
            p.cyl((a - 0.12, 0, 0), (a - 0.36, 0, 0), 0.27, "train_frame", 18)
            for k in (0.70, 0.42):
                p.wire([(a - 0.127, k * math.cos(math.tau * i / 28), k * math.sin(math.tau * i / 28)) for i in range(29)], 0.6)
            for i in range(6):
                g = math.tau * i / 6
                p.cyl((a - 0.12, 0.56 * math.cos(g), 0.56 * math.sin(g)), (a - 0.135, 0.56 * math.cos(g), 0.56 * math.sin(g)), 0.085, "navy", 12)
        p.cyl((-1.5, 0, 0), (1.5, 0, 0), 0.13, "train_frame", 14)
        p.move = Matrix.Identity(4)
        for a, b, k in ((30.2, 6.9, 0.35), (33.1, 6.2, 0.42), (33.4, 7.6, 0.3), (30.0, 6.0, 0.26)):
            q = [(a + k * S.rng.uniform(0.75, 1.15) * math.cos(math.tau * i / 6), b + 0.7 * k * S.rng.uniform(0.75, 1.15) * math.sin(math.tau * i / 6)) for i in range(6)]
            p.extrude(q, "xy", 0, k * 0.8, "stone")
        flood(p, 34.6, 8.4, 0, 2.5)
    with S.part("shadow of the wheels", sun=0) as p:
        shadow(p, 31.6, 7.0, 0, 1.5, 1.0); shadow(p, 50.4, 4.7, POOL + 0.05, 1.5, 0.9)
    with S.part("light of the work lamp", sun=0) as p:
        lit_wall(p, 31.9, WALL - 0.3, 0.0, 5.7, 4.6, 26.9, TALL[0]); lit_floor(p, 32.2, 5.6, 0, 4.6, 3.2)
    with S.part("lamp under the water", sun=0, line=0) as p:
        n = 26
        p.poly([(52.0 + 2.6 * math.cos(math.tau * i / n), 2.6 + 2.4 * math.sin(math.tau * i / n), POOL + 0.052) for i in range(n)], "hall_pool")
        p.poly([(52.2 + 1.2 * math.cos(math.tau * i / n), 2.6 + 1.1 * math.sin(math.tau * i / n), POOL + 0.056) for i in range(n)], "hall_pool")
        p.poly([(52.2 + 0.34 * math.cos(math.tau * i / 16), 2.6 + 0.30 * math.sin(math.tau * i / 16), POOL + 0.060) for i in range(16)], "store_deep")
        for w, h in ((3.3, 2.9), (2.1, 1.85)):                             # and its light in the wet air, behind the bird
            p.mark([(50.9 + w * math.cos(math.tau * i / 40), 2.75 + h * math.sin(math.tau * i / 40)) for i in range(40)], 5.3, "hall_cone", 0.0)


def bottle(p, x, y, z, i, k=1.0):
    r, h, mat = ((0.10, 0.30, "cloth_b"), (0.13, 0.20, "cloth_c"), (0.08, 0.38, "banner"), (0.12, 0.26, "cloth"), (0.09, 0.24, "neon_a"))[i % 5]
    mat = "ring" if mat == "neon_a" else mat
    p.box(x - r * k, x + r * k, y - 0.08, y + 0.08, z, z + h * k, mat); p.box(x - 0.03 * k, x + 0.03 * k, y - 0.03, y + 0.03, z + h * k, z + h * k + 0.09 * k, "hall_gold")


def robot(p, x, y, z, k, mat, eyes="lamp"):
    """A tin robot."""
    B = lambda a, b, c, d, m, o=0.0, t=0.12: p.box(x + a * k, x + b * k, y - t * k - o, y + t * k, z + c * k, z + d * k, m)
    B(-0.30, -0.06, 0.0, 0.42, "navy_edge"); B(0.06, 0.30, 0.0, 0.42, "navy_edge"); B(-0.36, -0.02, 0.0, 0.10, "navy", 0.06); B(0.02, 0.36, 0.0, 0.10, "navy", 0.06)
    B(-0.40, 0.40, 0.42, 1.10, mat, 0.04, 0.2); B(-0.56, -0.42, 0.52, 1.02, "navy_edge"); B(0.42, 0.56, 0.52, 1.02, "navy_edge"); B(-0.27, 0.27, 1.16, 1.56, mat, 0.04, 0.16); B(-0.10, 0.10, 1.10, 1.16, "navy")
    f = y - 0.16 * k - 0.05
    p.mark(rect(x - 0.24 * k, x + 0.24 * k, z + 0.62 * k, z + 0.96 * k), y - 0.2 * k - 0.04, "hall_cream", 0.01)
    p.mark(circle(x - 0.10 * k, z + 0.80 * k, 0.07 * k, 10), y - 0.2 * k - 0.05, "banner" if mat != "banner" else "navy", 0.012); p.mark(circle(x + 0.12 * k, z + 0.80 * k, 0.05 * k, 10), y - 0.2 * k - 0.05, "navy", 0.012)
    for s in (-0.11, 0.11):
        p.mark(circle(x + s * k, z + 1.38 * k, 0.065 * k, 10), y - 0.16 * k - 0.04, eyes, 0.01)
    p.wire([(x, y, z + 1.56 * k), (x, y, z + 1.76 * k)], 1.0); p.cyl((x, y, z + 1.76 * k), (x, y, z + 1.84 * k), 0.05 * k, "banner", 8)


def right_things():
    with S.part("perfumes, inside", sun=0, line=0.75) as p:
        for a, b in NICHES:
            p.box(a - 0.2, b + 0.2, SHOP + 0.9, SHOP + 1.0, 1.4, 4.9, "warm"); p.box(a, b, SHOP + 0.4, SHOP + 0.9, 1.5, 1.7, "warm_floor")
            for v in (2.45, 3.2, 3.9):
                p.box(a, b, SHOP + 0.4, SHOP + 0.9, v - 0.05, v, "warm_dark")
            for v, n in ((1.7, 5), (2.45, 5), (3.2, 5), (3.9, 3)):
                for i in range(n):
                    bottle(p, a + 0.9 + (i - (n - 1) / 2) * 0.34, SHOP + 0.6, v, i * 2 + int(v * 4) + int(a), 1.15)
    with S.part("perfumes, frames") as p:
        for a, b in NICHES:
            p.extrude([grown(a, b, 1.7, 3.5, 0.16, 14), arch(a, b, 1.7, 3.5, 14)], "xz", SHOP - 0.10, SHOP + 0.02, "hall_gold", side="hall_gold")
        q = lambda r: [(67.15 + r * math.cos(math.tau * i / 28), 2.9 + r * 1.25 * math.sin(math.tau * i / 28)) for i in range(28)]
        p.extrude([q(0.48), q(0.40)], "xz", SHOP - 0.10, SHOP + 0.02, "hall_gold"); p.mark(q(0.40), SHOP - 0.03, "lab_win_light", 0.01); p.mark([(66.88, 2.55), (67.02, 2.5), (67.40, 3.32), (67.24, 3.38)], SHOP - 0.04, "lab_floor", 0.012)
    with S.part("counter of the perfumes") as p:
        for a, b in ((64.3, 66.8), (67.5, 70.0)):
            p.box(a, b, 5.6, 6.6, 0, 0.95, "wood", top="wood_lip"); p.box(a - 0.06, b + 0.06, 5.5, 6.7, 0.95, 1.03, "hall_gold"); p.box(a + 0.1, b - 0.1, 5.58, 5.60, 0.18, 0.80, "wood_dark", skip="k")
            for i in range(1, 4):
                u = a + (b - a) * i / 4
                p.wire([(u, 5.57, 0.18), (u, 5.57, 0.80)], 0.5)
        for i, u in enumerate((64.6, 64.9, 65.25, 67.8, 69.3, 69.6)):
            bottle(p, u, 6.0, 1.03, i * 3 + 1, 1.2)
        p.box(65.6, 66.3, 5.9, 6.2, 1.03, 1.5, "hall_gold"); p.box(65.55, 66.35, 5.8, 6.3, 1.5, 1.56, "hall_gold")
        p.lathe(68.6, 6.0, [(0.12, 1.03), (0.12, 1.06), (0.03, 1.1), (0.03, 1.35)], "hall_gold", 10); p.extrude(circle(68.6, 1.62, 0.28, 20), "xz", 5.96, 6.02, "hall_gold", front="lab_win_light")
    with S.part("shadow of the counter", sun=0) as p:
        for a, b in ((64.2, 66.9), (67.4, 70.1)):
            p.poly([(a, 5.2, 0.012), (b, 5.2, 0.012), (b, 5.62, 0.012), (a, 5.62, 0.012)], "hall_shade")
    with S.part("shade on the right wing", sun=0) as p:
        shaded(p, SHOP - 0.04, 60.6, 76, 0.8, 5.9, [(60.4, 3.0), (64.3, 0.7), (69.2, 2.8)]); shaded(p, SHOP - 0.04, 60.6, 76, GAL + 0.8, 13.0, [(56.0, 4.6), (62.6, 0.9), (67.6, 3.6)])
        for x in (67.15, 72.6):
            lit_wall(p, x, SHOP - 0.03, 0.8, 5.5, 2.7, 60.6, 76); lit_floor(p, x, 3.0, 0, 3.0, 2.4)
        for x in (62.0, 72.2):
            lit_wall(p, x, SHOP - 0.03, GAL + 0.8, 12.4, 3.0, 60.6, 76)
        for x in (57.3, 62.9):
            lit_floor(p, x, 2.6, GAL, 3.0, 1.9)
    with S.part("lamps of the right wing", sun=0) as p:
        for x in (67.15, 71.3):
            globe(p, x, 3.0, 4.55, 5.95, 0.34)
        globe(p, 62.9, 3.0, 11.0, 12.95, 0.42); globe(p, 57.82, 4.2, 11.0, 12.1, 0.34)      # the second one on an arm of the column: over it the platform is broken off
        p.tube([(58.4, 4.2, 12.1), (57.79, 4.2, 12.1)], 0.035, "frame", 6); p.tube([(58.4, 4.2, 11.75), (58.05, 4.2, 12.1)], 0.028, "frame", 6)
    a, b, c, d = TOYS
    with S.part("toy shop, inside", sun=0, line=0.8) as p:
        y = SHOP + 1.9
        p.box(a - 0.3, b + 0.3, y, y + 0.2, c - 0.3, d + 0.4, "warm"); p.box(a - 0.3, b + 0.3, SHOP + 0.4, y, c - 0.2, c, "warm_floor"); p.box(a - 0.3, b + 0.3, SHOP + 0.4, y, d, d + 0.2, "warm_dark"); p.box(a - 0.3, a - 0.15, SHOP + 0.4, y, c, d, "warm_dark"); p.box(b + 0.15, b + 0.3, SHOP + 0.4, y, c, d, "warm_dark")
        p.mark(circle((a + b) / 2 - 0.2, c + 1.7, 1.25, 36), y, "warm_glare")
        robot(p, 66.20, SHOP + 1.0, c, 1.35, "cloth_b"); robot(p, 64.90, SHOP + 1.2, c, 0.95, "banner"); robot(p, 67.40, SHOP + 1.25, c, 0.8, "cloth_c")
        p.box(68.10, b, SHOP + 1.3, y, c + 1.35, c + 1.42, "warm_dark")      # the model of a train on a shelf, and blocks under it
        for i in range(2):
            u = 68.25 + 1.12 * i
            p.box(u, u + 1.05, SHOP + 1.4, SHOP + 1.7, c + 1.52, c + 1.92, "train_roof"); p.box(u, u + 1.05, SHOP + 1.38, SHOP + 1.4, c + 1.58, c + 1.66, "banner", skip="k")
            for k in range(3):
                p.mark(rect(u + 0.10 + 0.31 * k, u + 0.33 + 0.31 * k, c + 1.70, c + 1.84), SHOP + 1.4, "navy")
        for u, v, k, m in ((68.40, 0, 0.42, "cloth"), (68.95, 0, 0.42, "banner"), (68.68, 0.42, 0.42, "cloth_b"), (69.80, 0, 0.5, "cloth_c")):
            p.box(u, u + k, SHOP + 1.1, SHOP + 1.1 + k, c + v, c + v + k, m)
        p.extrude([(68.90, d - 0.95), (69.80, d - 0.55), (70.20, d - 0.15), (69.30, d - 0.35)], "xz", SHOP + 1.2, SHOP + 1.23, "banner"); p.wire([(68.90, SHOP + 1.2, d - 0.95), (68.60, SHOP + 1.2, d - 1.15), (68.72, SHOP + 1.2, d - 1.35)], 0.8)
    with S.part("toy shop, front") as p:
        p.extrude([rect(a - 0.22, b + 0.22, c - 0.22, d + 0.22), rect(a, b, c, d)], "xz", SHOP - 0.14, SHOP + 0.02, "navy", side="navy_edge")
        for x in (a + 2.2, b - 2.2):
            p.box(x - 0.05, x + 0.05, SHOP + 0.05, SHOP + 0.15, c, d, "navy", skip="tb")
        p.box(a - 0.3, b + 0.3, SHOP - 0.5, SHOP, d + 0.22, d + 0.36, "hall_gold")
    with S.part("name of the toy shop", reads=1, sun=0) as p:
        row(p, "トイ", 66.5, d + 0.50, 0.62, SHOP - 0.03, "navy", 0.14, 0.35)
    with S.part("railing of the gallery") as p:
        p.railing(55.3, 59.7, LANE - 0.2, GAL, "hall_gold", 1.05, 1.1, 0.045)
    hanging_sign("sign in the hall of perfumes", 62.2, 2.6, 3.5, 5.95, "2F", "OUT")
    hanging_sign("sign on the gallery", 59.9, 2.6, 10.6, 12.95, "RF", "1F", -1, True)
    with S.part("number at the lift, plate") as p:
        p.box(76.18, 77.62, F - 0.10, F, 2.3, 4.7, "navy_edge", skip="k")
        p.box(76.12, 77.68, F - 0.14, F, 4.7, 4.80, "hall_gold", skip="k"); p.box(76.12, 77.68, F - 0.14, F, 2.2, 2.3, "hall_gold", skip="k")
    with S.part("number at the lift", when=1, reads=1) as p:
        letters(p, "2F", [76.9], 3.75, 0.70, F - 0.10, "store_line", 0.17)
    with S.part("number at the lift, arrow", when=1) as p:
        along(p, (76.9, 2.5), (76.9, 3.0), 0.18, F - 0.10, "store_line")
    with S.part("number at the lift, turned round", when=2, reads=1) as p:
        letters(p, "1F", [76.9], 3.1, 0.85, F - 0.10, "store_line", 0.17)


# ================================================================== on the roofs
def wheel():
    """The Ferris wheel of the roof garden. It still turns, very slowly."""
    x, y, z, r = 16.5, 7.0, 19.9, 4.2
    with S.part("legs of the wheel") as p:
        for d in (y - 1.05, y + 1.05):
            for s in (-1, 1):
                p.tube([(x + s * 0.16, d, z + 0.1), (x + s * 2.3, d, ROOF)], 0.13, "navy", 8); p.box(x + s * 2.3 - 0.3, x + s * 2.3 + 0.3, d - 0.3, d + 0.3, ROOF, ROOF + 0.18, "coping")
            p.tube([(x - 1.35, d, 16.8), (x + 1.35, d, 16.8)], 0.07, "navy", 6)
        p.cyl((x, y - 1.35, z), (x, y + 1.3, z), 0.24, "navy_edge", 18); p.cyl((x, y - 1.42, z), (x, y - 1.35, z), 0.36, "hall_gold", 20)
    with S.part("wheel of the roof garden", turn=(x, y, z, 5.0)) as p:
        n = 40
        for d in (y - 0.55, y + 0.55):
            for k, w in ((r, 0.085), (r - 0.62, 0.05)):
                q = [(x + k * math.cos(math.tau * i / n), d, z + k * math.sin(math.tau * i / n)) for i in range(n + 1)]
                p.tube(q, w, "banner" if k == r else "navy_edge", 6, caps=False)
            for i in range(20):
                a = math.tau * i / 20
                e = math.tau * (i + (0.5 if i % 2 else -0.5)) / 20
                p.wire([(x + (r - 0.62) * math.cos(a), d, z + (r - 0.62) * math.sin(a)), (x + r * math.cos(e), d, z + r * math.sin(e))], 0.8)
            for i in range(10):
                a = math.tau * i / 10
                p.tube([(x + 0.3 * math.cos(a), d, z + 0.3 * math.sin(a)), (x + r * math.cos(a), d, z + r * math.sin(a))], 0.035, "navy_edge", 5)
        p.cyl((x, y - 0.7, z), (x, y + 0.7, z), 0.42, "navy", 20)
        for i in range(10):                                                # round cabins look the same whichever way they hang
            a = math.tau * (i + 0.5) / 10
            u, v = x + r * math.cos(a), z + r * math.sin(a)
            m = ("cloth", "banner", "cloth_b", "cloth_c")[i % 4] if i < 8 else ("cloth", "cloth_b")[i - 8]
            p.cyl((u, y - 0.42, v), (u, y + 0.42, v), 0.60, m, 24); p.cyl((u, y - 0.46, v), (u, y - 0.42, v), 0.42, "hall_gold", 24, cap="pane_lit")
            p.wire([(u - 0.4, y - 0.47, v), (u + 0.4, y - 0.47, v)], 0.6); p.wire([(u, y - 0.47, v - 0.4), (u, y - 0.47, v + 0.4)], 0.6)


def bulbs(p, a, b, drop, n):
    """Coloured bulbs on a cable."""
    q = [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n, a[2] + (b[2] - a[2]) * i / n - 4 * drop * (i / n) * (1 - i / n)) for i in range(n + 1)]
    p.wire(q, 0.9)
    for i in range(1, n):
        u, d, v = q[i]
        p.cyl((u, d, v - 0.02), (u, d, v - 0.12), 0.05, "frame", 6); p.lathe(u, d, [(0.05, v - 0.36), (0.12, v - 0.28), (0.12, v - 0.20), (0.05, v - 0.12)], ("lamp", "lantern", "lamp", "neon_c")[i % 4] if i % 4 != 3 else "lamp", 8)


def terrace_things():
    z = ROOF
    wheel()
    with S.part("sweets stand") as p:
        p.box(11.2, 14.8, 1.3, 3.2, z, z + 1.05, "hall_teal"); p.box(11.1, 14.9, 1.15, 3.3, z + 1.05, z + 1.15, "coping")
        for x in (11.2, 14.62):
            p.box(x, x + 0.18, 1.3, 1.48, z + 1.15, z + 2.88, "hall_cream"); p.box(x, x + 0.18, 3.0, 3.18, z + 1.15, z + 2.88, "hall_cream")
        for i in range(6):
            p.box(11.3 + 0.6 * i, 11.6 + 0.6 * i, 1.28, 1.3, z + 0.12, z + 0.95, "hall_cream", skip="k")
    with S.part("sweets stand, inside", sun=0, line=0.8) as p:
        p.box(11.3, 14.7, 3.1, 3.2, z + 1.1, z + 2.88, "warm"); p.box(11.6, 14.4, 2.0, 2.2, z + 2.76, z + 2.86, "lamp")
        p.box(11.5, 14.5, 2.8, 3.1, z + 2.0, z + 2.06, "warm_dark")
        for i in range(7):
            p.lathe(11.8 + 0.4 * i, 2.9, [(0.13, z + 2.06), (0.13, z + 2.30), (0.07, z + 2.36)], ("banner", "cloth", "cloth_c", "cloth_b")[i % 4], 10)
        for i, u in enumerate((12.0, 12.5, 13.6)):                         # ices and a machine
            p.lathe(u, 2.0, [(0.02, z + 1.2), (0.12, z + 1.5), (0.15, z + 1.55), (0.10, z + 1.72), (0.02, z + 1.82)], ("cloth", "banner", "cloth_b")[i], 10, sides=["cloth_c", "cloth_c", ("cloth", "banner", "cloth")[i], ("cloth", "banner", "cloth")[i]])
    canopy(S, "roof of the sweets stand", 11, 15, 17, "cloth_b", "cloth", -0.74, 3.3, 0.44)
    with S.part("sweets stand, stays") as p:
        for x in (11.2, 14.68):
            p.box(x, x + 0.12, 1.35, 1.47, 16.5, 16.9, "frame")
    with S.part("light of the sweets stand", sun=0) as p:
        lit_floor(p, 13.0, 0.4, z, 3.0, 1.6); lit_floor(p, 22.0, 1.4, z, 3.0, 2.2); shadow(p, 13.0, 1.5, z, 2.0, 0.5)
    gantry(S, "stage of the wheel", 20, 24, 17, ROOF, (20.5, 23.5), True, 1.9)
    with S.part("lamp under the stage", sun=0) as p:
        p.box(21.2, 22.8, 0.5, 0.7, 16.42, 16.52, "lamp"); shine(p, 22, 1.2, 16.4, ROOF, 1.6, 4.6)
    with S.part("round sign at the stage") as p:                           # back over the roof of the carriage
        p.box(23.62, 23.76, 1.42, 1.56, 17, 18.70, "frame"); p.cyl((23.7, 1.38, 19.4), (23.7, 1.5, 19.4), 0.72, "store_sign", 30, cap="store_sign")
        q, m = circle(23.7, 19.4, 0.70, 30), circle(23.7, 19.4, 0.62, 30)
        for i in range(30):
            j = (i + 1) % 30
            p.mark([q[i], q[j], m[j], m[i]], 1.38, "store_line", 0.01)
    with S.part("round sign, arrow", when=1) as p:
        along(p, (23.25, 19.4), (23.85, 19.4), 0.17, 1.38, "store_line")
    with S.part("round sign, arrow the other way", when=2) as p:
        turn_back(p, [(24.02, 19.70), (23.42, 19.70), (23.42, 19.20), (23.72, 19.20)], 1.38, 0.13, "store_line")
    with S.part("machine on the terrace") as p:
        drinks(p, 18.0, 4.6, 5.4, z, "vend", "vend_low")
    with S.part("things along the terrace") as p:
        for x in (24.2, 25.0):
            plant(p, x, 8.6, z, S.rng, 1.2)
        for x in (12.2, 20.6):                                             # benches at the parapet
            p.box(x, x + 2.2, 10.2, 10.7, z + 0.44, z + 0.54, "wood", bottom="wood_dark"); p.box(x, x + 2.2, 10.7, 10.8, z + 0.6, z + 1.05, "wood")
            for u in (x + 0.2, x + 1.9):
                p.box(u, u + 0.1, 10.25, 10.75, z, z + 0.44, "frame")
    with S.part("bulbs over the roofs", sun=0, line=0.8) as p:
        bulbs(p, (16.62, 5.95, 20.02), (26.6, 2.3, 20.3), 1.0, 13); bulbs(p, (26.6, 2.3, 20.3), (41.6, 2.1, 17.0), 0.9, 18)
    with S.part("bulbs at the hole", when=1, sun=0, line=0.8) as p:        # in the turned room the way does not go across, so nothing shines there
        bulbs(p, (41.6, 2.1, 17.0), (51.15, 2.1, 16.9), 0.8, 12); bulbs(p, (51.15, 2.1, 16.9), (57.8, 1.45, 17.2), 0.7, 7)
    with S.part("poles of the bulbs") as p:
        p.move = CAR
        u, v = LOCAL(26.6, 20.4)
        p.box(u - 0.05, u + 0.05, 1.66, 1.76, 4.7, v, "frame")
        p.move = Matrix.Identity(4)
        p.box(41.55, 41.65, 1.78, 1.88, ROOF, 17.1, "frame")
    with S.part("poles of the bulbs at the hole", when=1) as p:
        p.box(51.05, 51.15, 1.78, 1.88, ROOF, 17.0, "frame"); p.box(57.75, 57.87, 1.30, 1.42, ROOF, 17.3, "frame")
    with S.part("neon on the parapet, back of it") as p:
        for x in (8.3, 9.7):
            p.box(x - 0.05, x + 0.05, 2.0, 2.1, 18, 20.6, "frame"); p.tube([(x, 2.05, 20.2), (x, 3.1, 18.1)], 0.035, "frame", 6)
        p.box(8.0, 10.0, 1.85, 2.0, 18.5, 20.6, "neon_box")
    with S.part("neon on the parapet", reads=1, sun=0) as p:
        q, m = circle(9.0, 19.55, 0.85, 30), circle(9.0, 19.55, 0.76, 30)
        for i in range(30):
            j = (i + 1) % 30
            p.mark([q[i], q[j], m[j], m[i]], 1.85, "neon_b")
        letters(p, "RF", [9.0], 19.15, 0.8, 1.85, "neon_c", 0.13)


def crew_things():
    """What the rescue crew left on its plates, and on the platform."""
    z = ROOF
    with S.part("small sign on the plates", when=1, sun=0) as p:
        p.box(46.0, 48.6, 1.64, 1.72, 15.25, 16.15, "store_sign"); p.box(45.95, 48.65, 1.62, 1.74, 16.15, 16.22, "hall_gold")
        for x in (46.3, 48.2):
            p.box(x, x + 0.1, 1.80, 1.88, z, 15.24, "frame"); p.box(x, x + 0.1, 1.725, 1.88, 15.10, 15.24, "frame")
    with S.part("way to the platform", when=1) as p:
        along(p, (47.75, 15.70), (48.2, 15.70), 0.11, 1.64, "store_line")
    with S.part("way to the platform, what", when=1, reads=1) as p:
        for i, c in enumerate("ホーム"):
            row(p, c, 46.18 + 0.48 * i, 15.51, 0.38, 1.64, "store_line", 0.14)
    with S.part("lamp at the hole", when=1) as p:
        flood(p, 50.4, 1.45, z, 1.9, 0.9)
    with S.part("light at the hole", when=1, sun=0) as p:                  # it ends where the plates end
        q = [(50.4 + 2.2 * math.cos(math.tau * i / 28), 0.3 + 1.3 * math.sin(math.tau * i / 28)) for i in range(28)]
        p.poly([(min(x, 51.97 if y < 0.301 else 51.42), y, z + 0.012) for x, y in q[:1] + [(52.6, 0.302)] + q[1:]], "hall_pool")
    with S.part("lamps on the plates") as p:
        flood(p, 43.6, 1.45, z, 1.9, 0.9)
        crate(p, 44.6, 1.05, z, 0.8, 0.45, 0.7, "vend_a"); crate(p, 45.6, 1.15, z, 0.6, 0.35, 0.6, "banner")
    with S.part("light on the plates", sun=0) as p:
        lit_floor(p, 43.6, 0.3, z, 2.2, 1.3)
    with S.part("sign at the hole, post", when=2) as p:                    # turned round: down here
        p.box(60.72, 60.88, 2.5, 2.66, z, 18.4, "frame"); p.cyl((60.8, 2.36, 17.2), (60.8, 2.54, 17.2), 0.95, "navy", 36, cap="lamp")
        p.box(59.78, 61.82, 2.36, 2.54, 18.24, 19.02, "navy", front="lamp")
    with S.part("sign at the hole", when=2) as p:
        along(p, (60.8, 17.78), (60.8, 17.12), 0.24, 2.36, "navy")
    with S.part("sign at the hole, what", when=2, reads=1) as p:
        letters(p, "OUT", [60.8], 18.37, 0.52, 2.36, "navy", 0.15)
    boards_canopy()


def boards_canopy():
    z = STATION
    with S.part("canopy of the platform", floor=2) as p:
        p.box(66, 72, -0.95, 4.3, 19 - RIM, 19, "deck_lip", top="deck", bottom="under")
        p.box(66.02, 71.98, -0.88, -0.76, 18.55, 19 - RIM, "deck"); p.box(66.02, 71.98, 4.1, 4.25, 18.55, 19 - RIM, "deck")
        for x in (66.05, 68.95, 71.8):
            p.box(x, x + 0.14, -0.76, 4.1, 18.6, 19 - RIM, "deck_low")
        for x, h in ((66.9, 0.2), (70.7, 0.26)):
            p.drip(x, 18.56, -0.88, h, "deck_drip", 0.03)
    with S.part("canopy of the platform, posts") as p:
        for x in (67.2, 70.8):
            p.box(x - 0.12, x + 0.12, 1.9, 2.14, z, 18.6, "deck"); p.box(x - 0.3, x + 0.3, 1.75, 2.3, z, z + 0.12, "deck")
            for s in (-1, 1):
                p.tube([(x, 2.02, 17.4), (x, 2.02 + s * 1.5, 18.55)], 0.06, "deck", 6)
        p.box(66.4, 71.6, 1.0, 1.25, 18.42, 18.54, "lamp")
    with S.part("light under the canopy", sun=0) as p:
        shine(p, 69, 2.0, 18.4, z, 5.2, 7.0); lit_floor(p, 69, 1.6, z, 4.0, 2.0)
    with S.part("station board", sun=0) as p:
        p.box(67.6, 70.4, 2.75, 2.86, 16.4, 17.7, "hall_cream"); p.box(67.55, 70.45, 2.72, 2.89, 17.7, 17.78, "frame"); p.mark(rect(67.6, 70.4, 16.4, 16.62), 2.75, "stripe", 0.01)
        for x in (67.9, 70.0):
            p.box(x, x + 0.08, 2.78, 2.84, 17.78, 18.6, "frame")
    with S.part("station board, writing", reads=1, sun=0) as p:
        row(p, "ホーム", 68.05, 16.84, 0.62, 2.75, "navy", 0.14, 0.2)
    with S.part("bench on the platform") as p:
        p.box(68.0, 70.0, 2.9, 3.4, z + 0.44, z + 0.54, "banner"); p.box(68.0, 70.0, 3.4, 3.5, z + 0.6, z + 1.1, "banner")
        for x in (68.2, 69.7):
            p.box(x, x + 0.1, 2.95, 3.45, z, z + 0.44, "frame")
    with S.part("shadow of the bench", sun=0) as p:
        shadow(p, 69.0, 3.1, z, 1.2, 0.4)
    with S.part("masts of the railway") as p:
        for x in (63.2, 74.6, 86.0):
            p.box(x - 0.13, x + 0.13, 9.0, 9.26, ROOF, 23.4, "deck"); p.box(x - 0.09, x + 0.09, 5.8, 9.0, 22.2, 22.36, "deck"); p.tube([(x, 9.0, 21.0), (x, 6.6, 22.2)], 0.05, "deck", 6)
        for a, b in ((63.2, 74.6), (74.6, 86.0)):
            sag(p, (a, 6.8, 22.2), (b, 6.8, 22.2), 0.55, 1.0); p.wire([(a, 6.8, 20.6), (b, 6.8, 20.6)], 0.9)
            for i in (1, 2, 3, 4, 5):
                t = i / 6
                p.wire([(a + (b - a) * t, 6.8, 22.2 - 2.2 * t * (1 - t)), (a + (b - a) * t, 6.8, 20.6)], 0.5)
        p.wire(smooth([(63.2, 6.8, 20.6), (60.9, 6.5, 19.9), (59.6, 6.2, 18.0), (59.5, 6.0, 16.9), (59.9, 5.9, 16.1)], 6), 0.9)        # torn: its ends hang down
        p.wire(smooth([(63.2, 6.8, 22.2), (61.9, 6.6, 21.4), (61.2, 6.6, 19.9), (61.35, 6.6, 18.9)], 6), 0.9)


# ================================================================== the neighbours, in the mist
def tower(p, x0, x1, y, top, mat, deep=6.0, foot=-6.0, step=2.4, wide=2.0, skip=0.35, glass="tower_win", crown=1):
    """A house far away, with some windows."""
    p.box(x0, x1, y, y + deep, foot, top, mat, skip="kb"); p.box(x0 - 0.2, x1 + 0.2, y - 0.2, y + deep, top, top + 0.4, mat, skip="kb")
    n, z = max(1, int((x1 - x0 - 0.6) / wide)), top - 1.6
    while z > max(foot + 1, top - 22):
        for i in range(n):
            if S.rng.random() > skip:
                u = x0 + 0.5 + (x1 - x0 - 1.0) * (i + 0.5) / n
                g = "far_" + evening_(u, z)
                p.mark(rect(u - 0.45, u + 0.45, z - 1.1, z), y, g if g != "far_" else glass)
        z -= step
    if crown:
        c = x0 + (x1 - x0) * S.rng.uniform(0.3, 0.7)
        p.box(c - 0.9, c + 0.9, y + 1, y + 3, top + 0.4, top + 1.8, mat, skip="kb")


def evening_(x, z, share=0.42):
    k = math.sin(x * 12.9898 + z * 78.233) * 43758.5453 % 1.0
    return "eve_" + "abcdef"[int(k / share * 6)] if k < share else ""


def neighbours():
    how = dict(line=0.8, cast=0)
    with S.part("house across the street", fog=0.18, **how) as p:
        tower(p, -10, -1.5, 15, 12.5, "wall"); tower(p, -0.6, 6.4, 19, 16.5, "far_b")
    with S.part("house behind the terrace", fog=0.42, line=0.65, cast=0) as p:
        tower(p, 2, 10, 30, 21.5, "wall"); tower(p, 24, 33, 34, 18.0, "far_b"); tower(p, 60, 68, 30, 19.5, "wall"); tower(p, 77, 90, 26, 22.5, "far_b")
    with S.part("house behind the great window", fog=0.50, line=0.6, cast=0) as p:
        tower(p, 44.5, 50.0, 30, 9.5, "wall"); tower(p, 51.0, 57.0, 36, 12.5, "far_b"); tower(p, 33, 42, 32, 13.0, "wall"); tower(p, 58, 63, 33, 11.0, "far_b")


def crew_crane():
    """The crane of the rescue crew stands behind the house. It laid the plates over the wreck, the next one still hangs on it."""
    (x0, z0), (x1, z1), y = (30.5, 11.5), (51.5, 28.0), 14.0
    long = math.hypot(x1 - x0, z1 - z0); dx, dz = (x1 - x0) / long, (z1 - z0) / long
    thick = lambda s: 0.62 * min(1.0, 0.35 + s / 4.0, 0.30 + (long - s) / 5.0)
    P = lambda s, v, w=0.0: (x0 + dx * s - dz * v, y + w, z0 + dz * s + dx * v)
    with S.part("crane of the crew", fog=0.24, line=0.7, cast=0) as p:
        cuts = [0, 2.6, long - 3.5, long]
        for v in (-1, 1):
            for w in (-0.5, 0.5):
                p.tube([P(s, v * thick(s), w * min(1, thick(s) / 0.5)) for s in cuts], 0.085, "hall_gold", 6)
        n = 21
        for i in range(n):                                                 # the lattice: tubes in front, thin lines at the back
            a, b, v = long * i / n, long * (i + 1) / n, 1 if i % 2 else -1
            p.tube([P(a, v * thick(a), -0.5 * min(1, thick(a) / 0.5)), P(b, -v * thick(b), -0.5 * min(1, thick(b) / 0.5))], 0.045, "hall_gold", 5, caps=False)
            p.wire([P(a, -v * thick(a), 0.5), P(b, v * thick(b), 0.5)], 0.5)
        for w in (-0.35, 0.35):
            p.wire([P(long, 0.25, w), (27.5, y + w, 13.0)], 0.7)            # the ropes that hold it up
        x, z = P(long + 0.15, 0)[0], P(long + 0.15, 0)[2]
        p.cyl((x, y - 0.28, z), (x, y + 0.28, z), 0.42, "navy", 18, cap="navy_edge"); p.cyl((x, y - 0.32, z), (x, y - 0.28, z), 0.14, "hall_gold", 10)
        x += 0.42
        for u in (x - 0.10, x + 0.10):
            p.wire([(u, y, z), (u, y, 23.6)], 0.7)
        p.box(x - 0.30, x + 0.30, y - 0.2, y + 0.2, 22.9, 23.6, "hall_gold"); p.box(x - 0.31, x + 0.31, y - 0.21, y + 0.21, 23.15, 23.35, "navy")
        p.tube(smooth([(x, y, 22.9), (x, y, 22.6), (x + 0.16, y, 22.4), (x + 0.02, y, 22.24), (x - 0.14, y, 22.36)], 4), 0.05, "navy", 6)
        for a in (-1.55, 1.55):
            for b in (-1.0, 1.0):
                p.wire([(x, y, 22.28), (x + a, y + b, 20.82 - a * 0.06)], 0.7)
        p.extrude([(x - 1.75, 20.90), (x + 1.75, 20.69), (x + 1.75, 20.46), (x - 1.75, 20.67)], "xz", y - 1.2, y + 1.2, "deck_lip", side="deck_low")
    with S.part("lamp of the crane", sun=0, line=0.8, cast=0) as p:
        q = P(long - 0.7, 0.62)
        p.box(q[0] - 0.05, q[0] + 0.05, y - 0.05, y + 0.05, q[2] - 0.5, q[2] - 0.1, "navy")
        p.mark(circle(q[0], q[2], 0.55, 20), y - 0.14, "store_halo", 0.0); p.cyl((q[0], y - 0.16, q[2]), (q[0], y + 0.1, q[2]), 0.16, "store_tail", 12)
# ================================================================== the glass lift
def lift():
    x0, x1, top = 72, 76, 12.6
    with S.part("lift shaft") as p:
        for x in (x0 + 0.12, x1 - 0.30):                                   # two rails, the cross beams between them, and the wheel on top
            p.box(x, x + 0.18, 3.35, 3.65, 0, top, "navy")
        for z in (0.2, 2.6, 5.0, GAL + 0.2, GAL + 2.6, top - 0.2):
            p.box(x0 + 0.12, x1 - 0.12, 3.42, 3.58, z, z + 0.16, "navy")
        for a, b in ((0.2, 2.6), (2.6, 5.0), (GAL + 0.2, GAL + 2.6)):
            p.tube([(x0 + 0.3, 3.5, a + 0.1), (x1 - 0.3, 3.5, b + 0.05)], 0.035, "navy", 5); p.tube([(x1 - 0.3, 3.5, a + 0.1), (x0 + 0.3, 3.5, b + 0.05)], 0.035, "navy", 5)
        p.box(x0 + 0.1, x1 - 0.1, 2.9, 3.9, top, top + 0.3, "navy")
        c = (x0 + x1) / 2
        for s in (-0.5, 0.5):
            p.wire([(c + s, 3.15, top - 0.5), (c + s, 3.15, 4.4)], 1.1)
    with S.part("plate over the lift", sun=0) as p:                        # which floors it goes to
        c, z, y = (x0 + x1) / 2, 11.66, 2.78
        p.extrude(rounded(c - 1.15, c + 1.15, z, z + 1.0, 0.14, 4), "xz", y, y + 0.16, "hall_gold"); p.mark(rounded(c - 1.03, c + 1.03, z + 0.12, z + 0.88, 0.08, 3), y, "hall_cream", 0.01)
    with S.part("floors over the lift", sun=0, reads=1) as p:
        letters(p, "1F", [c - 0.5], z + 0.26, 0.48, y - 0.03, "navy", 0.14); letters(p, "2F", [c + 0.5], z + 0.26, 0.48, y - 0.03, "hall_red", 0.14)
    with S.part("lift", lift=0) as p:
        a, b, y0, y1 = x0 + 0.06, x1 - 0.06, F, 2.7
        p.box(a, b, y0, y1, -RIM, 0, "lab_lip", top="lab_floor", skip="lrkb"); p.box(a, b, y0 + 0.02, y1, -0.64, -RIM, "lab_edge", bottom="hall_dark", skip="lrkt")
        house_edge(p, [(a, 0), (b, 0)], y=y0 + 0.02)
        p.wire([(a + 0.2, y0 + 0.3, 0.005), (b - 0.2, y0 + 0.3, 0.005), (b - 0.2, y1 - 0.2, 0.005), (a + 0.2, y1 - 0.2, 0.005), (a + 0.2, y0 + 0.3, 0.005)], 0.5)
        for x in (a + 0.04, b - 0.18):                                     # brass posts at the back, nothing at the sides
            p.box(x, x + 0.14, y1 - 0.16, y1, 0, 4.0, "hall_gold")
        p.box(a, b, y1 - 0.12, y1, 0.0, 0.95, "ring"); p.box(a, b, y1 - 0.18, y1, 0.95, 1.07, "hall_gold")
        n = 7
        for i in range(1, n):
            x = a + (b - a) * i / n
            p.box(x - 0.03, x + 0.03, y1 - 0.09, y1 - 0.03, 1.07, 3.6, "hall_gold", skip="tb")
        p.box(a, b, y1 - 0.12, y1, 3.55, 3.72, "hall_gold")
        for i in range(n):                                                 # a fan in every pane, as everywhere in this house
            c, r = a + (b - a) * (i + 0.5) / n, (b - a) / n / 2
            p.wire([(c + r * math.cos(math.radians(g)), y1 - 0.10, 3.2 + r * 0.8 * math.sin(math.radians(g))) for g in range(0, 181, 20)], 0.6)
        p.box(a, b, 0.7, y1, 3.95, 4.12, "hall_gold", bottom="warm_glare"); p.box(a + 0.3, b - 0.3, 0.9, y1 - 0.2, 4.12, 4.36, "navy")
        p.box(b - 0.62, b - 0.40, y1 - 0.24, y1 - 0.12, 1.3, 1.9, "hall_gold")
        for z in (1.45, 1.72):
            p.mark(circle(b - 0.51, z, 0.05, 10), y1 - 0.24, "lamp", 0.01)
    with S.part("light of the lift", lift=0) as p:
        p.mark(rect(x0 + 0.12, x1 - 0.12, 1.07, 3.55), 2.62, "store_glass", 0.0)
        shine(p, 74, 1.2, 3.95, 0.02, 3.2, 3.7)


street(); hall(); well(); rain_column(); right_wing(); carriage(); torn_end()
glass_roof(); plates(); terrace(); right_roof(); resting_train(); lift()
show_window(); street_sign(); umbrella_stand(); hall_things(); well_things(); right_things(); terrace_things(); crew_things(); neighbours(); crew_crane()

if __name__ == "__main__":
    S.save()
