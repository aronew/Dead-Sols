"""The thick wall between two rooms, with the way through. gate.py, gate_on.py, gate_side.py, gate_wall.py and their houses of brick and
plaster (gate_on_b.py, gate_on_c.py ..) put it together.

It stands on every joint, x = 0 is the joint itself and z = 0 the floor. The picture of the one room ends behind its front, and
that of the next one begins there, so the front has to reach further up and down than anybody can see.

face: what the pier is made of. None is the concrete of the city, "brick" and "plaster" are houses. In a district every crossing has one of
them, so that not every door looks like the one before. The doorstep, the lintel, the sign and the light are the same in all of them.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parts import ac, evening, leaves, poster, window
from place_kit import GATE, Place, circle, rect
from road_parts import way_sign

W, BACK, HIGH, LOW, TOP = GATE["half"], GATE["back"], GATE["high"], GATE["low"], GATE["top"]
F = -1.8                                                                 # the front: well before those of the rooms, or their ink shows through
ROOM = -1.5                                                              # where their floors begin
STEP = 3.55                                                              # from one joint, band or landing to the next


def threshold(S):
    """The sill of the door, and the foundation under it.

    The floors of the rooms run up to it, and in front of the hero they count as standing behind her, so that her feet are drawn over them.
    The ends of the pier do the same (tuck). Its lines do not, so no edge of it may lie under a floor, or it shows through."""
    with S.part("threshold", floor=1) as p:                              # a steel sheet lies on the floors of both rooms, with a pale nosing before them
        p.box(-W, W, F, ROOM, -0.10, 0.02, "deck_lip", skip="tk", left="under", right="under")
        for x, w in ((-W, 0.8), (-W + 0.42, 0.5), (W - 0.42, 0.5), (W, 0.8)):
            p.wire([(x, F, 0.025), (x, BACK - 0.05, 0.025)], w)
        for y in (-0.55, 0.42):
            p.wire([(-W + 0.42, y, 0.025), (W - 0.42, y, 0.025)], 0.4)
    with S.part("sheet", floor=1, line=0) as p:
        p.poly([(-W, F, 0.02), (W, F, 0.02), (W, BACK, 0.02), (-W, BACK, 0.02)], "deck")
    with S.part("below", tuck=1) as p:
        p.box(-W, W, F + 0.02, ROOM, -0.86, -0.10, "edge")
        p.stripes(-W + 0.12, W - 0.32, -0.74, -0.22, F + 0.02, "hazard", 6, 0.6)
        p.extrude([(F + 0.04, LOW), (3.4, LOW), (3.4, -1.1), (ROOM, -1.1), (ROOM, -0.86), (F + 0.04, -0.86)], "yz", -W, W, "under")
        for x in (-1.75, 0.95):                                          # grooves, as in every pier of the city
            p.wire([(x, F + 0.03, LOW), (x, F + 0.03, -1.3), (x + 0.8, F + 0.03, -1.3), (x + 0.8, F + 0.03, LOW)], 0.6)
        for x in (-0.6, -0.42, 0.3, 1.95):
            p.drip(x, -0.86, F + 0.04, S.rng.uniform(0.5, 1.7), "under_drip")


# ================================================================== what the front is made of
def concrete(S, p, low, high, base):
    """Castings with bolts, as in every pier of the city. base: the height of a joint."""
    p.box(-W, W, F, BACK, low, high, "wall", bottom="ceil")
    if base:                                                             # over a door
        for z in (HIGH + 3.55, HIGH + 7.1, HIGH + 10.65, HIGH + 14.2, HIGH + 17.75, HIGH + 21.3):
            p.wire([(-W, F - 0.006, z), (W, F - 0.006, z)], 0.5)
            for x in (-W + 0.35, W - 0.35):
                p.bolts([(x, z + 0.32), (x, z - 0.32)], F, 0.05, 0.45)
        for x, z, h in ((-1.95, 7.5, 0.9), (-1.8, 7.5, 1.7), (1.3, 7.5, 0.6), (0.2, 11.1, 1.2), (0.34, 11.1, 0.5), (1.9, 14.6, 1.8), (-1.2, 14.6, 0.8), (-0.4, 18.2, 1.4)):
            p.drip(x, z, F, h, "wall_drip")
        p.crack(1.6, 6.9, F, 0.7); p.crack(-1.5, 9.8, F, 0.8); p.crack(0.9, 16.4, F, 0.9)
        p.mark(p.blot(-1.65, 5.6, 0.42, 0.8, 18), F, "wall_flake"); p.mark(p.blot(1.75, 12.6, 0.5, 0.9, 18), F, "wall_flake")
        return
    for n in range(int(low / STEP) + 1, int(high / STEP)):
        z = n * STEP
        p.wire([(-W, F - 0.006, z), (W, F - 0.006, z)], 0.5)
        for x in (-W + 0.35, W - 0.35):
            p.bolts([(x, z + 0.32), (x, z - 0.32)], F, 0.05, 0.45)
        for k in range(S.rng.choice((0, 1, 1, 2))):
            p.drip(S.rng.uniform(-1.95, 1.4), z, F, S.rng.uniform(0.5, 1.8), "wall_drip")
        if n % 3 == 0:
            p.crack(S.rng.uniform(-1.5, 1.0), z + S.rng.uniform(1.2, 2.4), F, S.rng.uniform(0.6, 0.9))
        if n % 4 == 1:
            p.mark(p.blot(S.rng.choice((-1.6, 1.0)), z + 1.7, 0.42, 0.8, 18), F, "wall_flake")


def courses(p, x, z, y, rows, w=0.50, h=0.19):
    """A few bricks or tiles that show. rows: for each, from the top down, where the first one begins and how many there are."""
    for i, (a, n) in enumerate(rows):
        for k in range(n):
            u, v = x + (a + k) * w, z - i * h
            p.wire([(u, y, v), (u + w, y, v), (u + w, y, v - h), (u, y, v - h), (u, y, v)], 0.42)


def landings(low, high, base):
    return [base + n * STEP for n in range(math.ceil((low - base) / STEP), int((high - base) / STEP) + 1)]


def brick(S, p, low, high, base):
    """Bricks with bands of stone and light corners."""
    r, y = S.rng, F - 0.006
    p.box(-W, W, F, BACK, low, high, "brick", bottom="ceil")
    for z in landings(low, high, base):
        if low + 0.5 < z < high - 0.2:
            p.box(-W - 0.05, W + 0.05, F - 0.06, F + 0.3, z - 0.13, z + 0.13, "stone")
            for x in (r.uniform(-1.4, -0.7), r.uniform(0.2, 1.2)):
                p.drip(x, z - 0.13, F, r.uniform(0.4, 1.3), "brick_drip")
        for i in range(5):
            a, w = z + 0.30 + i * 0.63, 0.66 if i % 2 else 0.40
            if low < a and a + 0.44 < high:
                for u, v in ((-W, w - W), (W - w, W)):
                    p.mark(rect(u, v, a, a + 0.44), F, "stone", 0.004)
                    p.wire([(u, y, a), (v, y, a), (v, y, a + 0.44), (u, y, a + 0.44), (u, y, a)], 0.5)
        for x, a in ((r.uniform(-1.4, -1.0), r.uniform(1.1, 1.5)), (r.uniform(-0.1, 0.4), r.uniform(2.5, 3.0))):
            if low < z + a - 0.6 and z + a < high:
                courses(p, x, z + a, y, r.choice((((0.5, 2), (0, 3), (0.5, 1)), ((0, 2), (0.5, 2)), ((0.5, 1), (0, 2), (0.5, 2)))))


def plaster(S, p, low, high, base):
    """The plaster of a house with a stair behind it: a window on every landing, a green band under it. Here and there the bricks show."""
    r, y = S.rng, F - 0.006
    p.box(-W, W, F, BACK, low, high, "plaster", bottom="ceil")
    for i, z in enumerate(landings(low, high, base)):
        if low + 0.5 < z < high - 0.4:
            p.box(-W - 0.04, W + 0.04, F - 0.05, F + 0.3, z - 0.05, z + 0.24, "hall_teal")
            p.drip(r.uniform(-1.9, -1.2), z - 0.05, F, r.uniform(0.6, 1.6), "plaster_drip"); p.drip(r.uniform(0.2, 1.6), z - 0.05, F, r.uniform(0.4, 1.0), "plaster_drip")
            if z + 2.6 < high:
                window(p, -0.72, z + 0.80, 1.44, 1.5, F, evening(0.0, z, 0.75), "hall_dark", (2, 1), "stone")
        x, a = r.choice((-1.55, 1.45)), z + r.uniform(1.2, 2.4)
        if low < a - 0.8 and a + 0.8 < high:
            if i % 2 == 0:
                p.mark(p.blot(x, a, 0.46, 0.62, 16), F, "plaster_flake"); courses(p, x - 0.42, a + 0.16, y - 0.006, ((0, 1), (0.5, 1), (0, 1)), 0.44, 0.17)
            else:
                p.crack(-x * 0.7, a, F, 0.8)


FACES = {None: concrete, "brick": brick, "plaster": plaster}


# ================================================================== the pieces
def passage(S, band="stripe", wide=1.5, face=None):
    """What one sees through the pier while one walks past behind its front. wide: half the length of the lamp."""
    with S.part("passage") as p:
        p.box(-3.4, 3.4, BACK, 3.6, 0, TOP, {None: "wall", "brick": "plaster", "plaster": "store_tile"}[face])
        if band:
            p.box(-3.4, 3.4, BACK - 0.015, BACK, 1.62, 2.22, band, skip="k")
        if face == "brick":                                              # bricks below, and paper on the wall
            p.box(-3.4, 3.4, BACK - 0.06, BACK, 0.2, 1.30, "brick"); p.box(-3.4, 3.4, BACK - 0.10, BACK, 1.30, 1.42, "stone")
            courses(p, -1.9, 1.10, BACK - 0.066, ((0.5, 2), (0, 2), (0.5, 1))); courses(p, 0.7, 0.86, BACK - 0.066, ((0, 2), (0.5, 2)))
            poster(p, -1.98, 1.66, 0.66, 1.0, BACK - 0.02, S.rng); poster(p, -1.22, 1.74, 0.58, 0.84, BACK - 0.02, S.rng)
        elif face == "plaster":                                          # tiles, a few of which show their joints
            for x, z, rows in ((-2.0, 3.0, ((0, 4), (0, 3), (0, 4))), (0.6, 1.5, ((0, 4), (0, 5), (0, 3))), (-1.6, 0.98, ((0, 2), (0, 3)))):
                courses(p, x, z, BACK - 0.006, rows, 0.30, 0.30)
        else:
            for x in (-1.15, 1.15):
                p.wire([(x, BACK - 0.02, 0), (x, BACK - 0.02, HIGH)], 0.45)
            for x, h in ((-2.0, 0.6), (-1.85, 1.1), (0.6, 0.5), (2.0, 0.9)):
                p.drip(x, HIGH, BACK, h, "wall_drip")
            p.crack(-0.4, 3.3, BACK, 0.5)
        p.box(-3.4, 3.4, BACK - 0.1, BACK, 0, 0.2, "stone" if face else "wall")
    with S.part("passage pipes", line=0.9, cast=0) as p:                 # they would leave a notch in the big shadow
        p.tube([(-3.4, BACK - 0.17, 3.42), (3.4, BACK - 0.17, 3.42)], 0.11, "pipe", 10)
        for x in (-2.4, 0.0, 2.4):
            p.cyl((x - 0.06, BACK - 0.17, 3.42), (x + 0.06, BACK - 0.17, 3.42), 0.16, "flange", 10)
        p.tube([(-3.4, BACK - 0.07, 3.12), (3.4, BACK - 0.07, 3.12)], 0.035, "cable", 5)
    with S.part("passage light", sun=0) as p:
        p.box(-wide, wide, -0.35, 0.35, HIGH - 0.11, HIGH, "frame")
        p.box(-wide + 0.08, wide - 0.08, -0.27, 0.27, HIGH - 0.13, HIGH - 0.11, "lamp")
    low = wide + 0.62                                                    # its light, from dusk to dawn: on the wall, in the air and on the steel
    with S.part("passage glow", sun=0, cast=0, line=0) as p:
        p.mark([(-low, 0.2), (low, 0.2), (wide, HIGH - 0.16), (-wide, HIGH - 0.16)], BACK - 0.12, "hall_pool")
        p.mark([(-low, 0.03), (low, 0.03), (wide - 0.08, HIGH - 0.13), (-wide + 0.08, HIGH - 0.13)], 0.3, "hall_cone")
        p.poly([(a * low, 0.05 + b * 1.32, 0.036) for a, b in circle(0, 0, 1, 40)], "hall_pool")


def front(S, sign=None, striped=True, face=None):
    """The pier over the door. sign: what hangs there, drawn by a function of the part it goes into."""
    with S.part("front", tuck=1) as p:
        FACES[face](S, p, HIGH, TOP, HIGH)
    with S.part("lintel", tuck=1) as p:                                  # the frame of the doorway
        p.box(-W - 0.06, W + 0.06, F - 0.12, F + 0.3, HIGH - 0.02, HIGH + 0.46, "frame")
        if striped:
            p.stripes(-W + 0.05, W - 0.25, HIGH + 0.07, HIGH + 0.37, F - 0.12, "hazard", 7, 0.6)
        p.box(-W - 0.10, W + 0.10, F - 0.16, F + 0.3, HIGH + 0.46, HIGH + 0.56, "coping")
    if sign:
        with S.part("sign") as p:
            sign(p)
    if face == "brick":
        with S.part("ivy", line=0.8) as p:                               # hangs down beside the sign
            leaves(p, ((1.75, F - 0.24, HIGH + 5.2, 1.5, 1.0), (1.9, F - 0.30, HIGH + 4.4, 1.2, 0.9), (1.98, F - 0.36, HIGH + 3.6, 0.95, 0.8), (2.02, F - 0.42, HIGH + 2.9, 0.6, 0.6)), S.rng, "bush", 24)
    elif face == "plaster":
        with S.part("unit", line=0.8) as p:
            ac(p, 0.98, F, HIGH + 2.45)
            p.tube([(1.86, F - 0.08, HIGH + 0.56), (1.86, F - 0.08, HIGH + 2.40)], 0.04, "cable", 5)
    else:
        riser(S, HIGH + 0.56, TOP, [HIGH + 0.75, HIGH + 3.9, HIGH + 7.4, HIGH + 11.0, HIGH + 14.5, HIGH + 18.0])


def riser(S, low, high, clamps):
    with S.part("riser", line=0.9) as p:                                 # a pipe that runs up beside the door
        p.tube([(1.86, F - 0.17, low), (1.86, F - 0.17, high)], 0.13, "pipe", 10)
        for z in clamps:
            p.cyl((1.86, F - 0.17, z - 0.07), (1.86, F - 0.17, z + 0.07), 0.19, "flange", 10)


def plain(S, low, high, face=None):
    """The same pier where there is no door, from the height low to the height high."""
    with S.part("front", tuck=1) as p:
        FACES[face](S, p, low, high, 0.0)
    with S.part("behind") as p:
        p.box(-3.4, 3.4, BACK, 3.6, low, high, "wall")
    if not face:
        riser(S, low, high, [n * STEP + 0.35 for n in range(int(low / STEP) + 1, int(high / STEP))])


# ================================================================== the walls of a district, in each of the three faces
def board(p):
    """A train and an arrow: here the road goes on."""
    way_sign(p, -0.14, HIGH + 0.98, F, "right", 1.18, 0.4)


def gate_on(name, seed, face=None):
    """Its arrow points to the right. Where the road goes to the left the game takes the turned one, NAME_flip."""
    S = Place(name, seed=seed, palette="station")
    S.wide(0)
    threshold(S)
    passage(S, face=face)
    front(S, board, face=face)
    return S


def gate_side(name, seed, face=None):
    S = Place(name, seed=seed, palette="station")
    threshold(S)
    passage(S, band=None, wide=0.6, face=face)
    front(S, None, striped=False, face=face)
    return S


def gate_wall(name, seed, face=None):
    S = Place(name, seed=seed, palette="station")
    plain(S, -70.0, 70.0, face)
    return S
