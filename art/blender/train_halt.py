"""The platform that slides in behind the red door when the train brakes: a lit hall with one open side, on short piers over the canal.

A place of its own, so the game can let it glide with everything else outside (Ride, Scenery). Where it stands in the end x = 0 is the column 60 of the train
(rooms/train_01.json, "halt"): then the door opens at DOOR - 60, and the red line that came through the train goes on here. All of it stays lower than
the roof of the train; what one sees of it is what the panes and the open door show, and what stands beyond the nose.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parts import drinks, plant
from place_kit import RIM, Place, arc, circle, rect
from road_parts import way_sign
from train_parts import DOOR

S = Place("train_halt", seed=31, palette="station")
S.over_water()
R = random.Random(8)

WEST, EAST = 2.0, 58.0                                     # one of its ends lies behind the engine, the other one out of the picture
NEAR, WALL = 2.95, 7.4                                     # the edge at the train, and the wall of the hall
TOP, ROOF = 3.95, 4.30
WATER = -2.0
M = (DOOR[0] + DOOR[1]) / 2 - 60                           # the middle of the door
LINE = 0.76                                                # the red line is so wide
COLUMNS = [M - 10.3 + 7.4 * i for i in range(7)]           # none of them in front of the door
S.dry(WEST, EAST, TOP, NEAR - 0.3, WALL)


def ground():
    with S.part("floor", floor=1, sun=0) as p:
        p.slab([(WEST, NEAR), (EAST, NEAR), (EAST, WALL), (WEST, WALL)], 0, 0.55, top="hall_floor", side="edge", lip="lip", rim="edge")
        p.mark(rect(WEST, EAST, -0.40, -0.27), NEAR, "hall_red")
        for x in range(4, 58, 4):
            p.wire([(x + 0.6, NEAR + 0.62, 0.004), (x + 0.6, WALL, 0.004)], 0.35)
        p.wire([(WEST, 5.6, 0.004), (EAST, 5.6, 0.004)], 0.35)
    with S.part("pale strip at the edge", floor=1, sun=0, line=0.5) as p:
        for a, b in ((WEST, M - LINE / 2), (M + LINE / 2, EAST)):
            p.poly([(a, NEAR + RIM + 0.10, 0.005), (b, NEAR + RIM + 0.10, 0.005), (b, NEAR + RIM + 0.36, 0.005), (a, NEAR + RIM + 0.36, 0.005)], "coping")
    with S.part("red line", floor=1, sun=0, line=0.5) as p:  # out of the door, a bend, and along the wall
        r, w, y = 0.45, LINE, 4.7
        bend = lambda q: [(M + w / 2 + r - q * math.cos(math.pi / 2 * i / 7), y - r + q * math.sin(math.pi / 2 * i / 7), 0.006) for i in range(8)]
        p.poly([(M + w / 2, NEAR, 0.006), *bend(r), (EAST, y, 0.006), (EAST, y + w, 0.006), *bend(r + w)[::-1], (M - w / 2, NEAR, 0.006)], "hall_red")
    with S.part("under the floor", cast=0) as p:
        p.box(WEST + 0.3, EAST, NEAR + 0.7, WALL, WATER, -0.5, "under", skip="tkb")
        for x in range(5, 58, 5):
            p.box(x - 0.35, x + 0.35, NEAR + 0.12, NEAR + 0.8, WATER, -0.53, "deck_low", skip="tkb")


def hall():
    with S.part("wall", sun=0, line=0.8) as p:
        p.box(WEST, EAST, WALL, WALL + 0.3, 0, TOP, "rail_wall", skip="b")
        p.box(WEST, EAST, WALL - 0.05, WALL, 0, 1.18, "hall_teal", skip="kb"); p.box(WEST, EAST, WALL - 0.08, WALL, 1.18, 1.28, "hall_cream", skip="k")
        p.mark(rect(WEST, EAST, 3.24, 3.40), WALL, "hall_red")
        for x in range(3, 58, 3):
            p.wire([(x + 0.2, WALL - 0.055, 0), (x + 0.2, WALL - 0.055, 1.18)], 0.45)
    with S.part("columns", sun=0, line=0.85) as p:
        for x in COLUMNS:
            p.box(x - 0.15, x + 0.15, 6.0, 6.3, 0, TOP, "deck", skip="tb"); p.box(x - 0.24, x + 0.24, 5.91, 6.39, 0, 0.32, "deck_low", skip="b")
            for s in (-1, 1):
                p.tube([(x + s * (0.12 + 0.75 * (1 - math.cos(math.pi / 2 * i / 5))), 6.15, 3.9 - 0.8 * (1 - math.sin(math.pi / 2 * i / 5))) for i in range(6)], 0.045, "deck", 5)
    with S.part("roof", sun=0, line=0.85) as p:
        p.box(WEST, EAST, NEAR + 0.35, WALL + 0.5, TOP, ROOF, "deck", top="train_top", bottom="rail_glow")
        p.box(WEST, EAST, NEAR + 0.27, NEAR + 0.35, TOP - 0.10, ROOF + 0.04, "deck_low")
        p.mark(rect(WEST, EAST, TOP + 0.08, TOP + 0.18), NEAR + 0.27, "hall_red")
    with S.part("lamps", sun=0, line=0.6) as p:              # two lines of light, as in the train
        for y in (4.3, 6.75):
            p.box(WEST, EAST, y - 0.12, y + 0.12, TOP - 0.06, TOP, "theatre_gold", skip="t"); p.box(WEST, EAST, y - 0.08, y + 0.08, TOP - 0.10, TOP - 0.06, "vend_glow", skip="t")
    with S.part("light on the floor", sun=0, line=0, cast=0) as p:
        p.poly([(WEST, 3.7, 0.010), (EAST, 3.7, 0.010), (EAST, 5.0, 0.010), (WEST, 5.0, 0.010)], "store_beam")
        p.poly([(WEST, 6.5, 0.012), (EAST, 6.5, 0.012), (EAST, WALL, 0.012), (WEST, WALL, 0.012)], "hall_shade")


def seat(a, b, y):
    """The bench of the other platform."""
    with S.part(f"bench {a:.0f}", sun=0, line=0.8) as p:
        for x in (a + 0.25, (a + b) / 2, b - 0.25):
            p.extrude([(y + 0.02, 0), (y + 0.10, 0), (y + 0.16, 0.40), (y + 0.46, 0.40), (y + 0.62, 0), (y + 0.71, 0), (y + 0.60, 0.46), (y + 0.72, 1.06), (y + 0.65, 1.06), (y + 0.50, 0.47), (y + 0.02, 0.47)], "yz", x - 0.035, x + 0.035, "deck_low")
        for i in range(3):
            p.box(a, b, y + 0.17 * i, y + 0.17 * i + 0.13, 0.47, 0.52, "wood"); p.box(a, b, y + 0.49 + 0.035 * i, y + 0.53 + 0.035 * i, 0.60 + 0.17 * i, 0.73 + 0.17 * i, "wood")


def poster(x, w, draw):
    with S.part(f"poster {x:.0f}", sun=0, line=0.7) as p:
        p.box(x - w / 2 - 0.06, x + w / 2 + 0.06, WALL - 0.06, WALL, 1.50, 3.10, "deck_low", skip="k")
        draw(p, x, w)


def hill(p, x, w):
    a, y = x - w / 2, WALL - 0.06
    p.mark(rect(a, a + w, 1.56, 3.04), y, "hall_teal", 0.010)
    p.mark(circle(x + w * 0.16, 2.52, 0.24, 20), y, "hall_gold", 0.014)
    p.mark([(a + 0.02, 1.58), (a + w * 0.36, 2.44), (a + w * 0.52, 2.10), (a + w * 0.66, 2.28), (a + w - 0.02, 1.70), (a + w - 0.02, 1.58)], y, "hall_cream", 0.018)
    p.mark(rect(a, a + w, 1.56, 1.76), y, "hall_red", 0.022)


def line(p, x, w):
    """The map of the line, as over the door of the coach."""
    y = WALL - 0.06
    p.mark(rect(x - w / 2, x + w / 2, 1.56, 3.04), y, "ferry_cream", 0.010)
    at = [(x - w / 2 + 0.2 + (w - 0.4) * i / 5, 2.05 + 0.16 * (0, 0, 1, 3, 4, 4)[i]) for i in range(6)]
    for (a, b), (c, d) in zip(at, at[1:]):
        k = 0.035 / math.hypot(c - a, d - b); p.mark([(a + (d - b) * k, b - (c - a) * k), (c + (d - b) * k, d - (c - a) * k), (c - (d - b) * k, d + (c - a) * k), (a - (d - b) * k, b + (c - a) * k)], y, "hall_red", 0.014)
    for a, b in at:
        p.mark(circle(a, b, 0.065, 10), y, "wood_dark", 0.018)


ground(); hall()
with S.part("light behind the door", sun=0, line=0, cast=0) as p:      # brighter than the engine room, from the moment the platform slides in
    p.mark(rect(M - 1.75, M + 1.75, 1.28, TOP - 0.02), WALL, "ride_pool", 0.004); p.mark(rect(M - 1.45, M + 1.45, 1.28, TOP - 0.02), WALL, "ride_pool", 0.006); p.mark(rect(M - 1.45, M + 1.45, 1.28, TOP - 0.02), WALL, "ride_pool", 0.008)
with S.part("sign behind the door", sun=0, line=0.8) as p:  # what one sees through the open door says at once that this is a platform: the lit sign of the way on,
    way_sign(p, M + 0.02, 1.86, 5.4, "right", 0.76, TOP - 1.86 - 0.86 * 0.76)      # a plant and the end of a bench, before a bright wall
with S.part("plant at the door", sun=0) as p:
    plant(p, M - 0.95, 6.55, 0, R, 1.05, "pot", "bush")
seat(M + 1.55, M + 4.15, 6.45)
poster(M - 5.6, 1.9, line); poster(M + 10.4, 1.9, line); poster(M + 20.0, 1.15, hill); poster(M + 27.5, 1.9, line)
with S.part("drinks machines", sun=0) as p:
    drinks(p, M + 6.1, 6.2, 7.2, 0, "navy", "navy"); drinks(p, M + 7.45, 6.2, 7.2, 0, "cloth_b", "vend_b")
seat(M + 13.6, M + 16.2, 6.45)
with S.part("plants", sun=0) as p:
    for x in (M + 9.2, M + 17.0, M + 23.6, M - 8.2):
        plant(p, x, 6.6, 0, R, 1.0, "pot", "bush")
with S.part("sign of the way out", sun=0, line=0.8) as p:
    for x in (M + 11.6, M + 24.0):
        way_sign(p, x, 2.72, 5.4, "right", 1.05, TOP - 2.72 - 0.86 * 1.05)

if __name__ == "__main__":
    S.save()
