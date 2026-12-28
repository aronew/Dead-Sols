"""The platform at the end of the line: a light roof of steel and glass, a calm floor, and the track that begins here.

The little sister of the station. The floor is z = 0 and ends at x = 26, where the floor of the carriage goes on (art/blender/carriage.py, a place of its
own that the game puts on the track and lets leave). Without it the empty track is what remains. Rails at z = -1.2.

The platform of a district is the same one, only that the smith has his workbench there: smithy.py runs this file with SMITHY set.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bench import SPOT, workbench
from parts import crate, drinks, mist, plant, shutter
from place_kit import RIM, Place, circle, rect
from road_parts import capsule_shade, way_sign

SMITHY = globals().get("SMITHY", False)
S = Place("smithy" if SMITHY else "platform", seed=52, palette="station")
S.wide(52)

FRONT, BACK = -1.5, 5.4                                    # the floor
END = 26.0                                                 # where it ends and the track begins
RAIL = -1.2
BED = -1.44                                                # what the track lies on
FAR = 3.3                                                  # the low wall behind the track
WEST, EAST = -9.0, 66.0
LINE = (0.42, 1.18)                                        # the red line on the floor, as in the carriage
COLUMNS = [4.4, 10.8, 17.2, 23.6, 30.0]
ROOF = 31.2                                                # here the roof ends, over the train
BENCH = 16.7                                               # the middle of the smith's workbench: the last thing before the place of the capsule
LAMPS = [7.6, 22.0]                                        # one for the kiosk, one over the place of the capsule (x 20.3 to 23.7 stays free). Between them hangs the sign, and after them comes the train
if SMITHY:
    LAMPS = [7.6, BENCH - SPOT, BENCH + SPOT]              # one for the kiosk, one over each of the two spots at the bench. The train has light of its own
HANG = 1.37                                                # so deep in the picture runs the beam they hang from
WALL = 3.4                                                 # so far the thick wall between two places reaches in: the roof begins at it, not inside it
R = random.Random(9)

S.mirror(-8, 62, -1.6, 14, 3.3)
S.doors(0, 52, None)
S.dry(-9, ROOF, 10, -8, 8)                                 # the front half of the roof is cut away, and still it keeps the rain off
S.says["still"] = [[END, EAST, -2.2, -1.3]]                # and nothing runs off the edge of the track: it is quiet down there
S.says["drops"] = 0.001                                    # no rings on the floor, it lies under the roof. Outside, on the track, the rain still lands


def vault(t, inset=0.0):
    """The curve of the ribs. t: 0 at the column, 1 at the front edge, where the picture cuts the roof off."""
    a = math.pi / 2 * t
    return -2.6 + (7.0 - inset) * math.cos(a), 5.6 + (4.8 - inset) * math.sin(a)


def over(y, inset=0.0):
    """How high the vault is at this depth."""
    return 5.6 + (4.8 - inset) * math.sqrt(1 - ((y + 2.6) / (7.0 - inset)) ** 2)


# ================================================================== the ground
def ground():
    with S.part("floor", floor=1) as p:
        p.slab([(WEST, FRONT), (END, FRONT), (END, BACK), (WEST, BACK)], 0, 0.70, top="hall_floor", rim="edge")     # it lies under the roof: a stone that never mirrors
        p.chips(4, 24, -RIM, FRONT, "edge", amount=0.4)
        p.wire([(WEST, 2.9, 0.004), (END - 0.2, 2.9, 0.004)], 0.4)
        for x in range(-6, 25, 4):
            p.wire([(x + 0.6, FRONT + RIM, 0.004), (x + 0.6, BACK, 0.004)], 0.35)
        p.mark(rect(WEST, END, -0.47, -0.31), FRONT, "hall_red")
    with S.part("rim at the train", line=0, cast=0) as p:     # a floor lets everything just behind it shine through its rim. Here the train lies there
        p.poly([(24.4, FRONT - 0.002, 0.002 - RIM), (END, FRONT - 0.002, 0.002 - RIM), (END - RIM, FRONT + RIM - 0.002, 0.002), (24.4, FRONT + RIM - 0.002, 0.002)], "lip")
    with S.part("red line", sun=0, line=0.5) as p:            # from the door straight into the train
        p.poly([(WEST, LINE[0], 0.006), (END, LINE[0], 0.006), (END, LINE[1], 0.006), (WEST, LINE[1], 0.006)], "hall_red")
    with S.part("end of the floor", floor=1, sun=0, line=0.5) as p:      # a pale strip across it: here it ends when no train stands there
        for a, b in ((FRONT + RIM + 0.06, LINE[0] - 0.08), (LINE[1] + 0.08, 3.2)):
            p.poly([(25.22, a, 0.005), (25.62, a, 0.005), (25.62, b, 0.005), (25.22, b, 0.005)], "coping")
            for x in (25.32, 25.42, 25.52):
                p.wire([(x, a, 0.009), (x, b, 0.009)], 0.35)
    with S.part("under the floor") as p:
        p.box(WEST, END, -1.08, BACK, -7, -0.68, "under", skip="t")
        for x in range(-6, 26, 6):
            p.box(x, x + 1.0, -1.3, -1.08, -7, -0.68, "under", skip="t")
        for _ in range(8):
            p.drip(R.uniform(3, 24), -0.70, -1.08, R.uniform(0.4, 1.4), "under_drip")
    with S.part("railing") as p:
        p.railing(3.7, 24.9, 5.1, 0, "rail", 1.2, 2.1, 0.05)


def track():
    with S.part("track bed", floor=1) as p:
        p.box(END, EAST, FRONT, FAR, BED - 0.42, BED, "roof")
    with S.part("foundation of the track") as p:
        p.box(END, EAST, -1.12, 4, -7, BED - 0.40, "under", skip="t")
        for x in range(30, 66, 6):
            p.box(x, x + 1.0, -1.34, -1.12, -7, BED - 0.40, "under", skip="t")
        for _ in range(8):
            p.drip(R.uniform(28, 60), BED - 0.42, -1.12, R.uniform(0.4, 1.2), "under_drip")
    with S.part("sleepers", line=0.7) as p:
        x = END + 0.4
        while x < EAST:
            p.box(x, x + 0.34, -1.24, 1.24, BED, BED + 0.10, "deck_low", skip="b")
            x += 1.0
    with S.part("rails", line=0.8) as p:
        for y in (-0.75, 0.75):
            p.box(END + 0.1, EAST, y - 0.06, y + 0.06, BED + 0.09, RAIL, "far_rail", top="train_roof")
    with S.part("puddles", floor=1, line=0.5) as p:
        for x, y, w, h in ((29.4, 0.0, 2.4, 0.6), (35.6, 0.1, 3.4, 0.7), (41.6, -0.1, 2.0, 0.5), (47.6, 0.0, 3.6, 0.7), (38.4, 2.2, 3.8, 0.7), (31.6, 2.2, 2.6, 0.5), (50.6, 2.1, 3.0, 0.6)):
            p.poly([(a, b, BED + 0.004) for a, b in p.blot(x, y, w, h, 18, 0.25)], "water")
    with S.part("wall behind the track") as p:
        p.box(END, EAST, FAR, FAR + 0.5, BED - 0.4, 0.42, "edge")
        p.box(END, EAST, FAR - 0.08, FAR + 0.56, 0.42, 0.58, "deck")
        for x in range(28, 66, 4):
            p.wire([(x + 0.5, FAR - 0.008, BED), (x + 0.5, FAR - 0.008, 0.42)], 0.5)
        for _ in range(10):
            p.drip(R.uniform(27, 62), 0.42, FAR, R.uniform(0.3, 1.1), "edge_drip")
    with S.part("cables on the wall", line=0.7) as p:
        for k in (0, 1):
            p.tube([(END + 0.1, FAR - 0.12, -0.30 - 0.2 * k), (EAST, FAR - 0.12, -0.30 - 0.2 * k)], 0.045, "cable", 5)


def buffers():
    """The line ends here. They are low: the train hangs over them."""
    x = END + 0.95
    with S.part("buffers") as p:
        for y in (-0.75, 0.75):
            p.box(x - 0.2, x, y - 0.1, y + 0.1, RAIL, -0.56, "train_frame")
            p.extrude([(x - 0.86, RAIL), (x - 0.66, RAIL), (x - 0.1, -0.72), (x - 0.2, -0.60)], "xz", y - 0.07, y + 0.07, "train_low")
            p.cyl((x + 0.24, y, -0.74), (x + 0.52, y, -0.74), 0.09, "train_frame", 10)
            p.cyl((x + 0.52, y, -0.74), (x + 0.62, y, -0.74), 0.19, "train_frame", 14)
        p.box(x, x + 0.26, -1.22, 1.22, -0.98, -0.58, "hall_car")
        for y in (-0.42, 0.0, 0.42):
            p.poly([(x + 0.268, y - 0.12, -0.98), (x + 0.268, y + 0.12, -0.98), (x + 0.268, y + 0.12, -0.58), (x + 0.268, y - 0.12, -0.58)], "hall_cream")
    with S.part("lamp at the buffers", sun=0) as p:         # it is always on
        p.cyl((x + 0.13, -1.22, -0.78), (x + 0.13, -1.27, -0.78), 0.115, "frame", 14)
        p.cyl((x + 0.13, -1.27, -0.78), (x + 0.13, -1.29, -0.78), 0.080, "store_tail", 14)


# ================================================================== the roof
def roof():
    T = [i / 9 for i in range(10)]
    ribs = [x for c in COLUMNS for x in (c, c + 3.2) if x < ROOF]
    big = lambda x: any(abs(x - c) < 0.1 for c in COLUMNS + [-2.0])
    for x in sorted(ribs):
        w = 0.13 if big(x) else 0.07
        with S.part(f"rib {x:.1f}", cast=0) as p:
            p.extrude([vault(q) for q in T] + [vault(q, 0.40 if big(x) else 0.22) for q in T[::-1]], "yz", x - w, x + w, "deck", side="deck_low")
    for x in COLUMNS:
        foot = 0 if x < END else BED
        with S.part(f"column {x:.1f}") as p:
            p.box(x - 0.13, x + 0.13, 4.27, 4.53, foot, 5.6, "deck")
            p.box(x - 0.22, x + 0.22, 4.18, 4.62, foot, foot + 0.34, "deck"); p.box(x - 0.20, x + 0.20, 4.20, 4.60, 5.3, 5.62, "deck")
            for s in (-1, 1):                              # braces to the long beam
                q = [(x + s * (0.12 + 1.15 * (1 - math.cos(math.pi / 2 * i / 6))), 4.4, 5.5 - 1.25 * (1 - math.sin(math.pi / 2 * i / 6))) for i in range(7)]
                p.tube(q, 0.05, "deck", 5)
    with S.part("long beams", cast=0) as p:
        p.box(WEST, ROOF, 4.28, 4.52, 5.46, 5.74, "deck")
        for y in (3.34, HANG):
            p.tube([(WALL + 0.05, y, over(y, 0.1)), (ROOF, y, over(y, 0.1))], 0.06, "deck", 5)
        y, z = vault(1.0); p.box(WALL + 0.05, ROOF, y - 0.12, y + 0.12, z - 0.3, z + 0.1, "deck")
    with S.part("end of the roof", cast=0) as p:            # the last rib is the strongest: a bow over the train
        p.extrude([vault(q, -0.12) for q in T] + [vault(q, 0.50) for q in T[::-1]], "yz", ROOF - 0.12, ROOF + 0.12, "deck", side="deck_low")
    with S.part("glazing bars", line=0.55, cast=0) as p:
        x = WEST + 1.6 * 8
        while x < ROOF:
            p.wire([(x, *vault(q)) for q in T], 0.7)
            x += 1.6
    with S.part("glass", line=0, cast=0, sun=0) as p:
        xs = [WALL + 0.03, *sorted(ribs), ROOF]
        for a, b in zip(xs, xs[1:]):
            for u, v in zip(T, T[1:]):
                p.poly([(a, *vault(u)), (b, *vault(u)), (b, *vault(v)), (a, *vault(v))], "palmhouse_glass")
    with S.part("shadow of the roof in front", draw=0) as p:      # the half that is cut away still lets its bars fall on the floor
        for x in sorted(ribs + [-2.0, 1.2, -5.2]):
            w = 0.26 if big(x) else 0.12
            q = [(-2.6 - 7.0 * math.cos(math.pi / 2 * t), 5.6 + 4.8 * math.sin(math.pi / 2 * t)) for t in T]
            i = [(-2.6 - 6.7 * math.cos(math.pi / 2 * t), 5.6 + 4.5 * math.sin(math.pi / 2 * t)) for t in T]
            p.extrude(q + i[::-1], "yz", x - w, x + w, "deck")


def lamps():
    y = HANG
    with S.part("lamps") as p:
        for x in LAMPS:
            p.tube([(x, y, 6.42), (x, y, over(y, 0.1))], 0.025, "deck", 5)
            p.lathe(x, y, [(0.06, 6.42), (0.10, 6.34), (0.42, 6.14), (0.44, 6.06)], "deck", 14)
    with S.part("light of the lamps", sun=0) as p:
        for x in LAMPS:
            p.lathe(x, y, [(0.10, 5.52), (0.27, 5.60), (0.30, 6.06)], "lamp", 14)
    with S.part("pools of light", sun=0, line=0, cast=0) as p:
        for x in LAMPS:
            p.poly([(a, b, 0.010) for a, b in [(x + 2.7 * math.cos(math.tau * i / 28), y - 0.2 + 1.35 * math.sin(math.tau * i / 28)) for i in range(28)]], "hall_pool")
            p.mark([(x - 0.28, 5.6), (x + 0.28, 5.6), (x + 2.5, 0.03), (x - 2.5, 0.03)][::-1], y, "hall_cone")
    with S.part("string of lights", sun=0, line=0.5, cast=0) as p:
        for a, b in zip(COLUMNS, COLUMNS[1:]):
            q = [(a + (b - a) * i / 14, 4.05, 5.35 - 0.95 * 4 * (i / 14) * (1 - i / 14)) for i in range(15)]
            p.wire(q, 0.6)
            for x, y_, z in q[1:-1]:
                p.lathe(x, y_, [(0.03, z - 0.17), (0.07, z - 0.12), (0.05, z - 0.02)], "lamp", 6)


# ================================================================== what stands on it
def kiosk():
    a, b, y0, y1 = 5.6, 9.0, 2.6, 4.0
    with S.part("kiosk") as p:
        p.box(a, b, y0, y1, 0, 2.9, "cloth_b", skip="b")
        shutter(p, a + 0.25, b - 0.25, 1.0, 2.35, y0, "shutter")
        p.box(a - 0.05, b + 0.05, y0 - 0.32, y0, 0.86, 0.98, "deck")
        for i in range(1, 7):
            u = a + (b - a) * i / 7
            p.wire([(u, y0 - 0.008, 0.06), (u, y0 - 0.008, 0.84)], 0.4)
        p.box(a - 0.35, b + 0.35, y0 - 0.75, y1 + 0.1, 2.9, 3.06, "deck")
        p.box(a - 0.30, b + 0.30, y0 - 0.72, y0 - 0.66, 2.72, 2.92, "hall_red", skip="t")
        p.box(a + 0.7, b - 0.7, y0 - 0.5, y0 - 0.36, 3.06, 3.64, "deck_low")
        p.mark(rect(a + 0.78, b - 0.78, 3.13, 3.57), y0 - 0.5, "hall_cream")
    with S.part("sign of the kiosk", line=0.6, reads=1) as p:      # a cup that steams
        x, z, y = a + 1.1, 3.35, y0 - 0.51
        p.mark(circle(x, z + 0.03, 0.17, 14, 180, 360), y, "vend_b"); p.mark(rect(x - 0.17, x + 0.17, z + 0.02, z + 0.08), y, "vend_b")
        for k in (0.40, 0.76, 1.12):
            p.mark(rect(x + k, x + k + 0.27, z - 0.09, z + 0.07), y, "sign_ink")
    with S.part("crates") as p:                              # what came for it and was not put away
        crate(p, 9.45, 2.9, 0, 0.85, 0.6, 0.7, "wood"); crate(p, 9.55, 2.95, 0.6, 0.7, 0.42, 0.6, "wood")


def bench(x0, x1, y):
    """Slats of wood on three cast feet. Somebody forgot an umbrella."""
    with S.part("bench") as p:
        for x in (x0 + 0.25, (x0 + x1) / 2, x1 - 0.25):
            p.extrude([(y + 0.02, 0), (y + 0.10, 0), (y + 0.16, 0.40), (y + 0.46, 0.40), (y + 0.62, 0), (y + 0.71, 0), (y + 0.60, 0.46), (y + 0.72, 1.06), (y + 0.65, 1.06), (y + 0.50, 0.47), (y + 0.02, 0.47)],
                      "yz", x - 0.035, x + 0.035, "deck_low")
        for i in range(3):
            p.box(x0, x1, y + 0.17 * i, y + 0.17 * i + 0.13, 0.47, 0.52, "wood")
        for i in range(3):
            p.box(x0, x1, y + 0.49 + 0.035 * i, y + 0.53 + 0.035 * i, 0.60 + 0.17 * i, 0.73 + 0.17 * i, "wood")
    with S.part("umbrella", line=0.8) as p:
        a, b = (x1 + 0.12, y - 0.06, 0.02), (x1 - 0.02, y + 0.30, 0.80)
        at = lambda t: tuple(a[k] + (b[k] - a[k]) * t for k in range(3))
        p.cyl(at(0.08), at(0.74), 0.022, "cloth_c", 8, r2=0.075)
        p.tube([at(0.0), at(0.08)], 0.012, "frame", 5)
        p.tube([at(0.74), at(1.0), (b[0] - 0.05, b[1] + 0.02, b[2] + 0.07), (b[0] - 0.13, b[1] + 0.03, b[2] + 0.06), (b[0] - 0.15, b[1] + 0.03, b[2] - 0.02)], 0.018, "frame", 6)


def things():
    kiosk()
    with S.part("drinks machine" if SMITHY else "drinks machines") as p:
        if SMITHY:
            drinks(p, 11.15, 2.7, 3.5, 0, "cloth_b", "vend_b")
        else:
            drinks(p, 12.05, 2.7, 3.5, 0, "cloth_b", "vend_b"); drinks(p, 13.4, 2.7, 3.5, 0, "navy", "navy")
    with S.part("glow of the machine" if SMITHY else "glow of the machines", sun=0, line=0, cast=0) as p:
        if SMITHY:
            p.poly([(11.15, 2.68, 0.012), (12.40, 2.68, 0.012), (12.9, 1.25, 0.012), (10.6, 1.25, 0.012)][::-1], "hall_pool")
        else:
            p.poly([(12.05, 2.68, 0.012), (14.65, 2.68, 0.012), (15.3, 0.9, 0.012), (11.4, 0.9, 0.012)][::-1], "hall_pool")
    with S.part("sign to the train", sun=0) as p:
        way_sign(p, 9.7 if SMITHY else 14.0, 4.25, HANG + 0.13, "right", 1.6, over(HANG, 0.1) - 4.25 - 0.86 * 1.6)
    if SMITHY:
        workbench(S, BENCH)
    else:
        bench(16.4, 19.0, 2.9)
        with S.part("bin") as p:
            p.cyl((15.75, 3.2, 0), (15.75, 3.2, 0.78), 0.23, "deck", 14)
            p.cyl((15.75, 3.2, 0.78), (15.75, 3.2, 0.86), 0.26, "coping", 14)
    with S.part("plants") as p:
        for x, y, h in ((10.25, 4.3, 0.9),) if SMITHY else ((15.15, 3.5, 1.0), (10.25, 4.3, 0.9)):
            plant(p, x, y, 0, R, h, "pot", "bush")


def catenary():
    """Masts and wires over the track."""
    masts = (36.0, 48.0, 60.0)
    with S.part("masts", line=0.9) as p:
        for x in masts:
            p.box(x - 0.15, x + 0.15, 4.2, 4.5, BED, 9.9, "deck")
            p.box(x - 0.06, x + 0.06, 0.3, 4.2, 9.1, 9.22, "deck")
            p.tube([(x, 4.2, 7.9), (x, 0.7, 9.1)], 0.045, "deck", 5)
            p.cyl((x, 0.55, 8.7), (x, 0.55, 9.1), 0.08, "flange", 8)
        first = COLUMNS[-2] + 3.2                           # under the roof the wires hang from the ribs, and here they end
        for x in (first, COLUMNS[-1]):
            p.box(x - 0.03, x + 0.03, 0.52, 0.58, 8.3, over(0.55, 0.2), "deck")
            p.cyl((x, 0.55, 8.0), (x, 0.55, 8.4), 0.08, "flange", 8)
        p.wire([(first, 0.55, 8.72), (ROOF, 0.55, 8.72)], 0.7)
        p.wire([(first, 0.55, 8.0), (ROOF, 0.55, 8.0)], 0.9)
        ends = (ROOF,) + masts + (72.0,)
        for a, b in zip(ends, ends[1:]):
            q = [(a + (b - a) * i / 12, 0.55, 8.72 - 0.42 * 4 * (i / 12) * (1 - i / 12)) for i in range(13)]
            p.wire(q, 0.7)
            for i in range(1, 12, 2):
                p.wire([q[i], (q[i][0], 0.55, 8.0)], 0.35)
        p.wire([(ROOF, 0.55, 8.0), (72, 0.55, 8.0)], 0.9)


# ================================================================== far away
def far():
    """The line goes on over a viaduct, out into the city, and now and then a train passes there."""
    y, top = 60.0, 0.0
    with S.part("viaduct", fog=0.55, line=0.45, cast=0) as p:
        holes = [[(a + 1.2, -18), (a + 8.8, -18)] + [(a + 5.0 + 3.8 * math.cos(math.radians(q)), -5.4 + 3.8 * math.sin(math.radians(q))) for q in range(0, 181, 12)] for a in (-90 + 10.0 * i for i in range(28))]
        p.extrude([rect(-90, 190, -22, top)] + holes, "xz", y, y + 3, "far_a", side="far_b")
        p.box(-90, 190, y - 0.4, y + 3.4, top, top + 0.45, "far_a")
        for x in range(-75, 190, 20):
            p.box(x - 0.13, x + 0.13, y + 2.0, y + 2.3, top, top + 6.6, "far_rail"); p.box(x - 0.1, x + 0.1, y - 0.2, y + 2.3, top + 6.0, top + 6.2, "far_rail")
        p.wire([(-90, y + 0.8, top + 5.6), (190, y + 0.8, top + 5.6)], 0.45)
    with S.part("train far away", fog=0.55, line=0.45, goes=(240, 0, 70, 45, 26)) as p:
        for i in range(3):
            a = -112 + 11.0 * i
            p.box(a, a + 10.7, y + 0.2, y + 2.4, top + 0.7, top + 3.4, "train")
            for k in range(6):
                p.mark(rect(a + 0.7 + 1.6 * k, a + 1.8 + 1.6 * k, top + 1.8, top + 2.8), y + 0.2, "warm_glare")
    mist(S, R, -90, 170, ((54, -5.6, 3.4, "mist_c"),))


ground(); track(); buffers(); roof(); lamps(); things(); catenary(); far()
capsule_shade(S, 22.0)

if __name__ == "__main__":
    S.save()
