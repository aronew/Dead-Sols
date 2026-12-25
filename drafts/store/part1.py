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


