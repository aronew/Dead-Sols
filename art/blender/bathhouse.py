"""The public bath of the old town, cut open: street with the tiled front, the long tin roof, the drying floor, the hall with the pool, the broken basin,
the boiler room, the coal yard. REBUILD=1 art/place.sh bathhouse

Its grid is game/rooms/bathhouse_01.json. x and height are the cells of the room, height 0 is the street at the door on the left.
Colours: art/areas/oldtown.json, those of its own begin with bathhouse_. The hall is in bathhouse_hall.py, its people in bathhouse_figures.py."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bathhouse_kit as kit
from bathhouse_hall import BACK, hall
from bathhouse_town import ash_pit, boiler_room_boiler, culvert, drain, dries_her_hair, heap, hot_pipes, leans_on_the_sill, old_arch, pours_the_tea, roofs, somebody, stones, stones_under, tower, truck, tub, unit, window, workbench
from bathhouse_kit import B, O, bared, bath_letter, broken, crack, curve, damp, flat, glow, grid, lantern, missing, moss, pipe, pool, put, round_it, run, runs, specks, tin, tube
from place_kit import Place, circle, rect, rounded

S = Place("bathhouse", seed=23, palette="oldtown")
kit.use(S)
W = 98
S.wide(W)
S.doors(0, W, -4)
S.mirror(-8, 104, -1, 11, deep=BACK, px=18, low=5.0)
S.dry(35, 70, 12, -8, BACK); S.dry(74, 78.3, 12, -8, BACK); S.dry(68.6, 74.4, -0.1, -8, BACK); S.dry(78, 82.4, -2, -8, BACK); S.dry(17, 35, 4, -1.5, 5)      # where a room is cut open the nearest strokes of the rain do not pass before it either. Only under the hatch it rains in
TOP = S.floor(17, 70)                                                       # the tin roof and the drying floor
STREET, HALL, BASIN, DEEP = S.floor(-9, 17), S.floor(45, 78, 14), S.floor(35, 49, 14), S.floor(49, 105, 28)
HALL = HALL[:-1] + [(78.6, 0)]                                              # it runs on under the foot of the tower, whose front begins there
SLOPE = [(17, 4), (33, 12)]


def arrow(p, pts, w, y, mat=O + "red_p", head=2.7, long=1.7):
    """An arrow along a line, bent if it likes."""
    from mathutils import Vector
    P = [Vector(q) for q in pts]; u = (P[-1] - P[-2]).normalized(); tip = P[-1]; P[-1] = tip - u * w * long; way = [(b - a).normalized() for a, b in zip(P, P[1:])]; L, R = [], []
    for i, q in enumerate(P):
        a, b = way[max(i - 1, 0)], way[min(i, len(way) - 1)]; m = Vector((-(a + b).y, (a + b).x)).normalized(); k = w / 2 / max(0.4, m.dot(Vector((-b.y, b.x)))); L.append(q + m * k); R.append(q - m * k)
    n = Vector((-u.y, u.x)); p.mark([tuple(q) for q in L] + [tuple(P[-1] + n * w * head / 2), tuple(tip), tuple(P[-1] - n * w * head / 2)] + [tuple(q) for q in R[::-1]], y, mat)


def sign(name, x, z, y, wide, high, pts, when, w=0.2, wall=None):
    """A cream plate with a red arrow along pts (measured from its middle). wall: how deep the wall behind it is, on which its shadow lies."""
    if wall:
        with S.part(name + ", its shadow", sun=0, cast=0, line=0, when=when) as p:
            a, b = wide / 2 + 0.05, high / 2 + 0.05; p.mark([(x - a - 0.10, z - b - 0.13), (x + a - 0.10, z - b - 0.13), (x + a - 0.10, z + b - 0.13), (x - a - 0.10, z + b - 0.13)], wall - 0.14, B + "shade")
    with S.part(name, sun=0, cast=0, line=0.8, when=when) as p:
        p.box(x - wide / 2 - 0.05, x + wide / 2 + 0.05, y, y + 0.07, z - high / 2 - 0.05, z + high / 2 + 0.05, O + "sign_frame"); p.box(x - wide / 2, x + wide / 2, y - 0.02, y, z - high / 2, z + high / 2, O + "disc", skip="k"); specks(p, random.Random(int(x)), x - wide * 0.46, x + wide * 0.46, z - high * 0.42, z + high * 0.42, y - 0.021, O + "sign_drip", 9, 0.05)
        arrow(p, [(x + u, z + v) for u, v in pts], w, y - 0.024, O + "red_paint")


# ================================================================== the street before the tiled front
def street():
    r = random.Random(1); y = 4.6
    with S.part("street", floor=1) as p:
        p.ground([(-9, 0), (17, 0)], -1.5, y, deep=0.52, top="floor", side=O + "kerb", lip=O + "lip")
        for x in (-6, -3, 0.4, 3.1, 6.2, 9.0, 12.1, 15.0):
            p.wire([(x, -1.42, 0.004), (x, y, 0.004)], 0.3)
        p.wire([(-9, 0.8, 0.004), (17, 0.8, 0.004)], 0.28); p.chips(-8, 16, -0.09, -1.5, O + "kerb", 0.7, 0.34)
    with S.part("under the street") as p:
        p.box(-9, 34.9, -1.4, 3, -13, -0.5, O + "dam", skip="kt")
        stones(p, r, -9, 33.5, -0.56, -6.2, -1.402); runs(p, r, -9, 17, -0.6, -1.406, O + "dam_drip", 14, 1.4, 0.10); moss(p, r, -9, 17, -0.6, -1.41, 18, 0.18, down=True); drain(p, r, 24.6, -1.7, -1.41, 0.26)
    culvert(S)
    with S.part("front") as p:                                              # pale tiles above, green ones below, a cornice
        p.box(-9, 17, y, y + 0.4, 0, 9.4, B + "front", skip="k"); [p.mark(rect(q, e, 0, 1.24), y, B + "front_b") for q, e in ((-9, 6.18), (11.02, 17))]; p.box(-9.2, 17.2, y - 0.3, y + 0.5, 9.4, 9.8, B + "stone"); p.box(-9, 17, y - 0.08, y, 5.3, 5.5, B + "front_b", skip="k")
        grid(p, -9, 17, 0, 5.3, y - 0.004, 0.62, 0.24, holes=[rect(x - 0.02, x + 2.22, 2.28, 4.42) for x in (-4.6, -1.6, 13.0)] + [rect(6.1, 11.1, -0.1, 3.72)]); runs(p, r, -9, 17, 9.4, y - 0.006, O + "plaster_drip", 24, 1.8, 0.14); runs(p, r, -9, 17, 5.3, y - 0.006, O + "plaster_drip", 18, 1.0, 0.10); damp(p, r, -9, 17, 1.24, 0.4, y - 0.006, O + "foot_low2")
    with S.part("front, windows", sun=0, cast=0) as p:
        for x in (-4.6, -1.6, 13.0):
            p.box(x, x + 2.2, y - 0.08, y, 2.3, 4.4, O + "frame", skip="k"); p.mark(rect(x + 0.1, x + 2.1, 2.4, 4.3), y - 0.08, B + "pane"); p.mark([(x + 0.1, 2.4), (x + 2.1, 2.4), (x + 2.1, 3.3), (x + 1.2, 3.6), (x + 0.1, 3.2)], y - 0.084, B + "pane_b"); [p.mark(rect(x + 0.1 + 0.5 * i - 0.025, x + 0.1 + 0.5 * i + 0.025, 2.4, 4.3), y - 0.088, O + "frame") for i in (1, 2, 3)]
        for x, z, w, h, k in ((-6.5, 6.4, 1.3, 1.8, "shut"), (-3.6, 6.3, 1.5, 2.0, "cloth"), (-0.5, 6.5, 1.1, 1.7, "dusk"), (1.9, 6.3, 1.6, 2.0, "warm"), (11.5, 6.4, 1.2, 1.8, "dusk"), (14.2, 6.3, 1.7, 2.0, "calm")):
            window(p, x, z, w, h, y, k)
    with S.part("front, somebody at a window", sun=0, cast=0, line=0, clean=1) as p:
        somebody(p, 14.80, 6.43, y - 0.074, 0.92, dries_her_hair, (14.29, 15.81, 6.39, 8.21))
    with S.part("front, things on it") as p:
        unit(p, 0.75, 6.4, y, 0.95, 0.66); unit(p, 12.95, 6.5, y, 1.0, 0.7); pipe(p, [(4.3, y - 0.14, 5.2), (4.3, y - 0.14, 9.3)], 0.07, collars=(((4.3, y - 0.14, 6.4), (0, 0, 1)), ((4.3, y - 0.14, 8.6), (0, 0, 1)))); pipe(p, [(17.05, y - 0.25, 9.3), (16.75, y - 0.18, 8.9), (16.75, y - 0.18, 0.1)], 0.09, turn=0.1, collars=tuple(((16.75, y - 0.18, q), (0, 0, 1)) for q in (2.6, 5.4, 8.0)))
        p.extrude(rect(5.9, 11.0, 6.55, 8.55), "xz", y - 0.07, y, O + "beam_s", back=False); p.mark(rect(6.02, 10.88, 6.67, 8.43), y - 0.07, O + "board_b")
    with S.part("name board of the bath", sun=0, cast=0, line=0) as p:       # three clouds of steam over a wave: it is the same on every board of the house
        for c, h in ((7.5, 0.72), (8.45, 0.95), (9.4, 0.72)):
            L = [(c + 0.15 * math.sin(math.tau * i / 12), 7.35 + h * i / 12) for i in range(13)]; k = lambda i: 0.10 * math.sin(math.pi * (i + 1.2) / 14.4) ** 0.6; p.mark([(u - k(i), v) for i, (u, v) in enumerate(L)] + [(u + k(i), v) for i, (u, v) in reversed(list(enumerate(L)))], y - 0.075, B + "indigo_f")
        p.mark([(6.9, 7.24), (10.0, 7.24), (9.75, 6.98), (9.3, 6.84), (7.6, 6.84), (7.15, 6.98)], y - 0.075, B + "indigo_f"); p.mark([(7.02, 7.16), (9.88, 7.16), (9.84, 7.10), (7.06, 7.10)], y - 0.08, O + "board_b")
    with S.part("bench before the bath", when=1) as p:
        p.box(1.5, 4.3, 3.1, 3.7, 0.62, 0.74, B + "wood"); [p.box(u, u + 0.14, 3.15, 3.65, 0, 0.62, B + "post") for u in (1.7, 4.0)]; tub(p, 2.3, 3.4, 0.74, 0.34, 0.34); p.box(3.05, 3.75, 3.2, 3.55, 0.74, 0.86, B + "sheet"); p.box(3.1, 3.7, 3.22, 3.53, 0.86, 0.95, B + "indigo")
    with S.part("stool before the bath", when=2) as p:                      # the other way round the gate to the next place stands close: there is only room for a stool
        p.box(3.95, 5.05, 3.1, 3.7, 0.62, 0.74, B + "wood"); [p.box(u, u + 0.12, 3.15, 3.65, 0, 0.62, B + "post") for u in (4.06, 4.82)]; tub(p, 4.50, 3.4, 0.74, 0.34, 0.34)
    with S.part("porch", sun=1) as p:                                      # its heavy roof bends like a brow
        a, b, c = 5.4, 11.8, 8.6; bow = [(a + (b - a) * i / 24, 4.75 + 1.15 * math.sin(math.pi * i / 24) ** 1.6) for i in range(25)]
        p.extrude([(u, v - 0.42) for u, v in bow][::-1] + [(a - 0.5, 4.62), (a - 0.5, 4.95)] + [(u, v) for u, v in bow] + [(b + 0.5, 4.95), (b + 0.5, 4.62)], "xz", 1.9, y, O + "tile", side=O + "tile_s", front=B + "wood")
        p.extrude([(u, v + 0.02) for u, v in bow][::-1] + [(a - 0.62, 4.93), (a - 0.62, 5.16)] + [(u, v + 0.26) for u, v in bow] + [(b + 0.62, 5.16), (b + 0.62, 4.93)], "xz", 1.7, y + 0.1, O + "tile", side=O + "tile", front=O + "tile")
        for x in (a + 0.1, b - 0.45):
            p.box(x, x + 0.35, 2.1, 2.45, 0, 4.6, B + "wood", right=B + "post", left=B + "post")
        p.box(a, b, 1.90, 2.3, 3.75, 4.05, B + "wood", bottom=B + "beam")
    with S.part("porch, inside", sun=0, cast=0) as p:
        p.box(6.2, 11.0, y - 0.05, y, 0, 3.7, B + "pane_c", skip="k"); [p.mark(rect(x + 0.06, x + 1.14, 0.9, 3.5), y - 0.05, B + "pane") for x in (6.2, 7.4, 8.6, 9.8)]; [p.mark(rect(x + 0.06, x + 1.14, 1.4, 3.5), y - 0.054, B + "pane_b") for x in (7.4, 8.6)]; [p.box(x - 0.06, x + 0.06, y - 0.17, y - 0.06, 0, 3.7, B + "post", skip="kb") for x in (6.2, 7.4, 8.6, 9.8, 11.0)]
    with S.part("split curtain", sun=0, cast=0, reads=1) as p:
        for i in range(4):
            x0 = 6.0 + 1.34 * i; p.extrude([(x0, 3.8), (x0 + 1.28, 3.8), (x0 + 1.25, 2.1 + 0.05 * (i % 2)), (x0 + 0.04, 2.16)], "xz", 2.0, 2.04, B + "noren")
        bath_letter(p, 8.79, 3.70, 1.46, 1.99, B + "kana", slits=((8.62, 8.68), (7.28, 7.34), (9.96, 10.02)))
    with S.part("roof of the front") as p:
        tin(p, (-9, 4.2, 9.8), (17.2, 4.2, 9.8), (17.2, 9, 12.0), (-9, 9, 12.0), r, 0.7)
    for i, x in enumerate((5.0, 12.25)):
        lantern(S, f"lantern of the porch {i}", x, 1.75, 2.5, 1.3, 0.5)
    with S.part("light on the street", sun=0, cast=0, line=0, floor=1) as p:
        for x, w in ((5.0, 0.9), (8.6, 2.4), (12.25, 0.9), (14.1, 1.0), (-0.6, 1.2)):
            pool(p, r, x, w, eye=8.5)
    with S.part("laundry cart", floor=1) as p:
        p.box(13, 17, -1.2, 1.3, 0.62, 0.86, B + "wood", front=B + "wood", skip="b"); [p.box(x, x + 0.14, -1.42, -1.2, 0.62, 1.7, B + "post", skip="kb") for x in (13.05, 14.9, 16.8)]
        for z in (0.98, 1.24, 1.50):                                        # the slats of its side
            p.box(13.02, 16.98, -1.27, -1.23, z, z + 0.10, B + "wood", skip="k")
        for x in (13.98, 16.02):                                            # wheels with spokes
            c = [(x + 0.40 * math.cos(math.tau * i / 22), -1.30, 0.44 + 0.40 * math.sin(math.tau * i / 22)) for i in range(23)]; p.tube(c, 0.045, B + "post", 6, caps=False)
            for i in range(3):
                a = 0.2 + math.pi * i / 3; p.tube([(x - 0.38 * math.cos(a), -1.30, 0.44 - 0.38 * math.sin(a)), (x + 0.38 * math.cos(a), -1.30, 0.44 + 0.38 * math.sin(a))], 0.024, B + "wood", 6, caps=False)
            p.cyl((x, -1.40, 0.44), (x, -1.20, 0.44), 0.085, B + "post", 10)
        p.box(13.3, 16.7, -1.16, -1.06, 0.38, 0.50, B + "post", skip="k"); [p.tube([(13.1, d, 0.72), (12.55, d, 0.86), (12.05, d, 1.22)], 0.035, B + "wood", 7) for d in (0.5, 1.1)]; p.tube([(12.05, 0.45, 1.22), (12.05, 1.15, 1.22)], 0.03, B + "wood", 7)
        for x0, x1, m, f, s, e0 in ((13.02, 14.50, "indigo", "cloth_bd", 0.56, "knot_b"), (14.42, 15.78, "sheet", "tw_deep", 0.69, "knot_w"), (15.70, 16.98, "red", "red_f", 0.55, "knot_r")):      # three bundles, each tied up in its own cloth
            w = x1 - x0; p.extrude([(x0 + 0.10, 0.86), (x1 - 0.10, 0.86), (x1 - 0.01, 1.02), (x1, 1.54), (x1 - 0.05, 1.70), (x1 - 0.16, 1.78), (x0 + 0.16, 1.78), (x0 + 0.05, 1.70), (x0, 1.54), (x0 + 0.01, 1.02)], "xz", -1.12, 1.1, B + m)
            k = x0 + w * s; z = 1.64; y0 = -1.122                            # its knot, and the folds that run to it from the corners
            for u, v, a in ((x0 + 0.16, 1.70, 0.05), (x1 - 0.16, 1.70, 0.05), (x0 + 0.10, 1.12, 0.05), (x1 - 0.10, 1.10, 0.05), (k - 0.16, 0.92, 0.05), (k + 0.22, 0.92, 0.045)):
                d = math.hypot(k - u, z - v); c, e = (z - v) / d * a, -(k - u) / d * a; p.mark([(u - c, v - e), (k - c * 0.2, z - e * 0.2), (k + c * 0.2, z + e * 0.2), (u + c, v + e)], y0, B + f)
            for e, w0, h in ((-1, 0.20, 0.34), (1, 0.13, 0.44)):            # the two ends of the cloth hang down from the knot, one longer than the other
                p.extrude([(k + e * 0.01, z), (k + e * 0.07, z + 0.02), (k + e * (w0 + 0.04), z - h + 0.06), (k + e * (w0 - 0.10), z - h)][::-e], "xz", -1.46, -1.42, B + e0, back=False)
            p.extrude(rounded(k - 0.09, k + 0.09, z - 0.06, z + 0.09, 0.05), "xz", -1.49, -1.42, B + e0, back=False)
        p.extrude([(15.02, 1.02), (15.62, 1.02), (15.60, 0.66), (15.50, 0.30), (15.36, 0.52), (15.22, 0.44), (15.06, 0.72)], "xz", -1.30, -1.275, B + "sheet", back=False); p.mark([(15.34, 1.0), (15.40, 1.0), (15.44, 0.50), (15.38, 0.56)], -1.30, B + "tw_deep")      # a corner hangs out between the slats
        p.box(12.98, 17.0, -1.33, 1.2, 1.87, 2.0, B + "sheet", front=O + "lip", skip="kb")      # a board of folded sheets lies over them, level


# ================================================================== the long tin roof of the side wing
def wing():
    r = random.Random(2); at = lambda x: 4 + (x - 17) / 2
    with S.part("wing, wall") as p:
        p.extrude([(17, -1.0), (34.6, -1.0), (34.6, 11.4), (33, 11.4), (17.02, 3.62)], "xz", -1.2, 3, O + "plaster", side=O + "side_low", back=False)
        p.mark(rect(17.02, 34.6, -1.0, 1.24), -1.2, B + "front_b", 0.002); grid(p, 17.02, 34.6, -0.62, 1.24, -1.204, 0.62, 0.24); damp(p, r, 17.1, 34.5, 1.24, 0.35, -1.206, O + "foot_low2")
        up = lambda L, d: [(x, at(x) - d) for x in L]; p.mark([(17.9, 3.5)] + up((18.4, 33.0), 0.55) + [(33.0, at(33) - 1.25), (18.6, at(18.6) - 1.0)], -1.2, O + "eave", 0.004)      # the shade of the roof's edge
        bared(p, r, [(32.76, 4.76), (32.76, 6.92), (32.54, 6.86), (32.42, 6.60), (32.16, 6.56), (32.06, 6.28), (31.78, 6.20), (31.70, 5.92), (31.84, 5.66), (31.62, 5.44), (31.34, 5.36), (31.26, 5.06), (31.00, 4.94), (30.96, 4.76)], -1.206, O + "plaster_off", w=0.24)
        for x, z, w, h in ((27.95, 3.0, 0.78, 0.52), (33.25, 7.5, 0.5, 0.5), (22.6, 3.72, 0.32, 0.24), (23.1, 3.9, 0.2, 0.16), (26.55, 7.05, 0.34, 0.26), (32.2, 7.25, 0.26, 0.2), (33.0, 4.9, 0.22, 0.2)):
            p.mark(broken(r, x, z, w, h, 0, 0.12), -1.206, O + "plaster_off")
        crack(p, r, 32.3, 8.3, -1.21, 1.0, 0.35); crack(p, r, 27.75, 2.8, -1.21, 0.9, 0.35)
        runs(p, r, 20, 34.4, 4.4, -1.204, O + "plaster_drip", 9, 1.0, 0.10); runs(p, r, 27, 34.4, 8.3, -1.204, O + "plaster_drip", 7, 1.2, 0.10)
    with S.part("wing, timber") as p:                                       # the old part of the bath: dark posts and beams in the plaster
        for x in (24.5, 28.7, 32.9):
            p.box(x - 0.14, x + 0.14, -1.30, -1.2, 1.24, at(x) - 0.62, O + "beam_s", skip="kb")
        for z, x0 in ((4.5, 20.2), (8.4, 27.2)):
            p.box(x0, 34.6, -1.31, -1.2, z, z + 0.26, O + "beam_s", skip="k")
        for x, z, s_ in ((24.5, 4.76, 1), (28.7, 4.76, -1), (32.9, 8.66, -1)):  # braces
            p.extrude([(x + s_ * 1.5, z), (x + s_ * 1.15, z), (x + s_ * 0.14, z + 1.05), (x + s_ * 0.14, z + 1.35)], "xz", -1.27, -1.2, O + "beam_s", back=False)
    with S.part("wing, windows", sun=0, cast=0) as p:
        for x, z, w, h, k in ((21.4, 1.9, 2.0, 1.5, "warm"), (25.6, 1.8, 1.7, 1.7, "calm"), (29.9, 1.9, 1.9, 1.5, "calm"), (29.3, 5.6, 1.5, 1.7, "cloth"), (33.3, 2.0, 0.9, 1.3, "dusk"), (25.4, 5.3, 1.0, 1.0, "dusk")):
            window(p, x, z, w, h, -1.2, k)
    with S.part("wing, two at their windows", sun=0, cast=0, line=0, clean=1) as p:
        somebody(p, 30.40, 2.02, -1.274, 1.02, pours_the_tea, (29.99, 31.71, 1.99, 3.31)); somebody(p, 26.80, 1.92, -1.274, 1.04, leans_on_the_sill, (25.69, 27.21, 1.89, 3.41))
    with S.part("wing, pipes", cast=1) as p:                                # hot water from the boiler: they go along the wall and up under the roof
        pipe(p, [(33.58, -1.36, 4.05), (24.05, -1.36, 4.05), (24.05, -1.36, 1.3)], 0.10, O + "pipe_red", 0.3, [((x, -1.36, 4.05), (1, 0, 0)) for x in (25.4, 28.2, 31.0)])
        pipe(p, [(33.58, -1.34, 7.7), (31.7, -1.34, 7.7), (31.7, -1.34, 10.2)], 0.08, O + "pipe", 0.25, [((31.7, -1.34, 9.2), (0, 0, 1))]); unit(p, 27.05, 5.1, -1.2, 1.05, 0.72, 0.28)
    with S.part("wing, arrow", sun=0, cast=0, line=0, when=1) as p:          # painted on the wall by somebody, up along the roof
        arrow(p, [(18.3, 1.55), (20.7, 2.75)], 0.26, -1.21, O + "red_paint")
    with S.part("tin roof", floor=1) as p:
        n = 24
        for i in range(n):
            a, b = 17 + 16 * i / n, 17 + 16 * (i + 1) / n; m = O + r.choice(("tin", "tin", "tin_b", "rust", "rust_b", "tin"))
            put(p, [(a, -1.5, at(a)), (b, -1.5, at(b)), (b, 3.6, at(b)), (a, 3.6, at(a))], m, (0, 0, 1)); put(p, [(a + 0.03, -1.5, at(a) + 0.02), (a + 0.09, -1.5, at(a) + 0.05), (a + 0.09, 3.6, at(a) + 0.05), (a + 0.03, 3.6, at(a) + 0.02)], O + "tin_seam", (0, 0, 1))
        put(p, [(17, -1.5, 3.9), (33, -1.5, 11.9), (33, -1.5, 12), (17, -1.5, 4)], O + "lip"); put(p, [(17, -1.49, 3.56), (33, -1.49, 11.56), (33, -1.49, 11.9), (17, -1.49, 3.9)], O + "tin_edge"); p.box(16.96, 17.1, -1.5, 3.6, 3.6, 4.0, O + "tin_edge")


# ================================================================== the drying floor
CLOTHS = ((35.5, "c", 2.9, "white"), (37.2, "b", 2.5, "blue"), (39.9, "a", 3.2, "white"), (42.6, "d", 1.4, "white"), (43.5, "d", 1.3, "blue"), (47.0, "a", 2.3, "white"), (49.7, "b", 2.0, "red"), (52.2, "c", 2.2, "white"), (53.8, "d", 1.1, "blue"), (57.4, "b", 1.9, "blue"), (59.9, "a", 2.2, "white"), (62.5, "c", 2.5, "blue"))
DYE = dict(white=dict(deep=B + "tw_deep", mid=B + "tw_mid", light=B + "cloth_l", line=B + "tw_line"), blue=dict(deep=B + "cloth_bd", mid=B + "cloth_b", light=B + "tw_mid", line=B + "tw_line"), red=dict(deep=B + "cloth_rd", mid=B + "st_red", light=B + "tw_mid", line=B + "tw_line"))


def deck():
    r = random.Random(3); y1 = 8.0
    line = [q for q in TOP if q[0] >= 33]; line = line if line[0][0] == 33 else [(33, 12)] + line
    line = [(33, 12)] + [q for q in line if q[0] > 33.001]
    with S.part("drying floor", floor=1) as p:
        p.ground(line, -1.5, y1, low=11.45, top=B + "deck", side=B + "wood", lip=O + "lip", smooth=True, ends="b"); p.ground([(74, 12), (78.6, 12)], -1.5, y1, low=11.45, top=B + "deck", side=B + "wood", lip=O + "lip", ends="a")
        h = lambda x: p._height(line, x)
        for i in range(1, 75):
            x = 33 + 0.5 * i
            if x < 70:
                p.wire([(x, -1.42, h(x) + 0.005), (x, y1, h(x) + 0.005)], 0.3)
        for x in (74.5, 75, 75.5, 76, 76.5, 77, 77.5, 78):
            p.wire([(x, -1.42, 12.005), (x, y1, 12.005)], 0.3)
    with S.part("drying floor, its edge", cast=0, line=0.8) as p:            # boards, their ends, straps of iron, and a rope somebody has wound round a hook
        y = -1.502; low = 11.5
        for z in (11.78, 12.12, 12.46, 12.80):
            x = 33.0
            while x < 78.6:
                b = x + r.uniform(1.6, 3.6); a = x; x = b
                for u, v in ((max(a, 33.0), min(b, 70.0)), (max(a, 74.0), min(b, 78.6))):
                    if v - u > 0.3 and min(h(u) if u < 70 else 12, h(v) if v <= 70 else 12) - 0.16 > z + 0.06:
                        p.wire([(u, y - 0.006, z), (v, y - 0.006, z)], 0.35); p.wire([(v, y - 0.006, z), (v, y - 0.006, z - 0.34)], 0.35)
                        if r.random() < 0.45:
                            p.mark(rect(u + 0.02, v - 0.02, z - 0.32, z - 0.02), y, B + r.choice(("wood_d", "wood_p", "wood_d")))
        for x in (36.2, 41.9, 46.3, 50.6, 55.2, 59.8, 63.4, 68.2, 76.1):
            p.box(x - 0.07, x + 0.07, y - 0.03, y, 11.5, h(x if x < 70 else 69.9) - 0.12, O + "iron_s", skip="k"); p.bolts([(x, 11.66), (x, 11.96)], y - 0.03, 0.03)
        p.tube([(52.6 + 0.20 * math.cos(math.tau * i / 14), y - 0.05, 12.28 + 0.26 * math.sin(math.tau * i / 14)) for i in range(15)], 0.035, O + "rope", 6, caps=False); p.tube([(52.6, y - 0.05, 12.54), (52.7, y - 0.05, 12.0), (52.64, y - 0.05, 11.2)], 0.03, O + "rope", 6); p.box(52.55, 52.65, y - 0.1, y, 12.5, 12.6, O + "iron_s")
    with S.part("roof, cut", sun=0) as p:
        p.box(33, 70, -1.44, y1, 10.98, 11.5, B + "beam", skip="kt"); p.box(74, 78.6, -1.44, y1, 10.98, 11.5, B + "beam", skip="kt")
        p.box(33.6, 34.96, -1.46, 3.2, -3, 11.0, B + "beam", skip="kbtr")
        for i in range(9):
            x = 36.2 + 3.9 * i; p.mark(rect(x, x + 0.5, 11.02, 11.42), -1.44, B + "beam_e") if x < 69 else None
    with S.part("cloths", cast=1) as p:
        z = 16.4
        for x in (34.4, 44.6, 54.8, 64.6):
            p.box(x, x + 0.16, 3.0, 3.16, h(x), z + 0.5, B + "wood")
        p.tube([(34.4, 3.08, z), (44.6, 3.08, z - 0.02), (54.8, 3.08, z), (64.6, 3.08, z)], 0.03, B + "post", 6)
    for i, (x, kind, high, dye) in enumerate(CLOTHS):                       # they are drawings that move, each in its own time
        S.figure(f"cloth {i}", f"bathhouse_cloth_{kind}", x, 3.02 - 0.02 * (i % 2), z - 0.02 - high, high, DYE[dye])
    with S.part("shade of the cloths", draw=0) as p:
        for x, kind, high, _ in CLOTHS:
            w = high * dict(a=0.86, b=0.62, c=0.76, d=0.62)[kind] / 2; p.box(x - w, x + w, 3.0, 3.05, z - high, z - 0.05, "wall")
    with S.part("steam hatch") as p:                                       # its two leaves stand up behind the hole
        for a, b in ((69.85, 71.9), (72.1, 74.15)):
            p.box(a, b, 2.6, 2.75, 12.0, 14.1, B + "wood", right=B + "post", left=B + "post"); [p.box(a, b, 2.54, 2.6, z, z + 0.16, B + "post", skip="k") for z in (12.4, 13.5)]; [p.wire([(a + 0.342 * i, 2.59, 12.1), (a + 0.342 * i, 2.59, 14.08)], 0.4) for i in range(1, 6)]; p.mark(rect(a + 0.342, a + 0.684, 12.1, 14.08), 2.6, B + "wood_d"); p.mark(rect(a + 1.368, a + 1.71, 12.1, 14.08), 2.6, B + "wood_p")
        p.box(70, 74, 2.45, 2.6, 11.45, 12.12, B + "post", skip="k")
    with S.part("chimney", fog=0.12) as p:
        p.lathe(33.6, 13.0, [(1.7, 6), (1.62, 14), (1.45, 24.5), (1.62, 24.6), (1.62, 25.3), (1.4, 25.3)], B + "brick", 26); [p.lathe(33.6, 13.0, [(1.70 - 0.018 * (z - 6), z), (1.70 - 0.018 * (z - 6), z + 0.16)], B + "steel", 26, caps=False) for z in (12, 15.5, 19, 22.5)]
    R = lambda z: 1.62 - 0.0162 * (z - 14)
    with S.part("chimney, its bricks", fog=0.12, sun=0, cast=0, line=0.8) as p:      # soot under its mouth, stains under the bands, here and there some bricks that are lighter
        q = random.Random(71); p.mark([(31.9, 24.5), (35.3, 24.5), (35.3, 23.3), (34.9, 22.9), (34.6, 23.2), (34.2, 22.4), (33.9, 22.8), (33.5, 22.0), (33.2, 22.7), (32.8, 22.3), (32.5, 23.0), (31.9, 22.7)], 11.3, B + "soot")
        for x, z, n in ((32.55, 22.95, 3), (34.45, 21.1, 4), (32.6, 19.9, 4), (34.3, 18.1, 3), (33.0, 17.2, 5), (34.5, 15.9, 3), (32.5, 14.6, 4), (34.0, 13.6, 4)):
            for i in range(n):
                a, b = x + 0.27 * (i % 2) + 0.5 * (i // 2) - 0.25 * (i % 3 == 2), z - 0.25 * (i % 3); p.mark(rect(a, a + 0.46, b + 0.02, b + 0.23), 11.3, B + q.choice(("brick_b", "brick_b", "brick_c")))
        round_it(p, 33.6, 13.0, R)
    with S.part("chimney, its joints", fog=0.12, sun=0, cast=0, line=0.8) as p:
        q = random.Random(72); on = lambda x, z: (x, 13.0 - math.sqrt(max(0.01, (R(z) + 0.02) ** 2 - (x - 33.6) ** 2)), z)
        for x, z, w in ((32.4, 23.6, 0.9), (34.0, 20.7, 1.0), (32.2, 19.5, 1.0), (33.8, 17.6, 1.1), (32.5, 16.8, 1.2), (34.1, 15.0, 0.9), (32.2, 14.1, 1.1)):      # short pieces of a few courses, as one sees them from far away
            for i in range(4):
                a, b = x + q.uniform(-0.1, 0.25), x + w * q.uniform(0.7, 1.1); v = z - 0.25 * i; p.wire([on(a + (b - a) * k / 4, v) for k in range(5)], 0.3); [p.wire([on(c, v), on(c, v - 0.25)], 0.26) for c in (a + 0.18 + 0.24 * (i % 2), a + 0.68 + 0.12 * (i % 2)) if i < 3 and c < b]
        L = [(34.45, 19.0), (34.30, 18.5), (34.42, 18.15), (34.16, 17.6), (34.24, 17.1), (33.98, 16.7), (34.06, 16.2), (33.9, 15.8)]; p.wire([on(u, v) for u, v in L], 0.5); p.wire([on(34.16, 17.6), on(33.95, 17.35), on(33.98, 17.1)], 0.4)
        p.box(34.95, 35.92, 12.96, 13.04, 18.38, 18.46, O + "iron_s", skip="k"); p.box(35.3, 35.36, 12.97, 13.03, 18.0, 18.38, O + "iron_s", skip="k"); p.lathe(35.86, 13.0, [(0.07, 18.46), (0.10, 18.52), (0.06, 18.56), (0.09, 18.60), (0.05, 18.66)], O + "disc", 8)      # the arm that holds the wire
    smoke = dict(deep=B + "smoke_c", mid=B + "smoke_b", light=B + "smoke_a"); S.figure("smoke of the chimney 1", "bathhouse_smoke_a", 33.5, 13.3, 25.1, 1.0, smoke, fog=0.05); S.figure("smoke of the chimney 2", "bathhouse_smoke_b", 33.9, 13.5, 25.15, 1.0, smoke, fog=0.05)
    with S.part("chimney, sign", fog=0.05, reads=1, sun=0, cast=0) as p:
        bath_letter(p, 33.6, 21.85, 2.25, 11.3, B + "kana_l"); round_it(p, 33.6, 13.0, R, 0.03)
    for when in (1, 2):
        with S.part(f"sign over the hatch {when}", when=when, reads=1, sun=0, cast=0) as p:
            p.box(75.4, 77.6, 1.9, 2.2, 13.4 if when == 1 else 14.6, 17.2, B + "sign_k"); p.mark(rect(75.52, 77.48, 13.52 if when == 1 else 14.72, 17.08), 1.9, B + "sign_l"); bath_letter(p, 76.47, 16.86, 1.74, 1.89, B + "sign_k")
            if when == 1:
                arrow(p, [(77.1, 14.6), (75.9, 13.85)], 0.24, 1.89, B + "red")
            p.box(76.4, 76.6, 2.0, 2.1, 12, 13.4 if when == 1 else 14.6, B + "post")
        with S.part(f"sign over the hatch {when}, light", when=when, sun=0, cast=0, line=0) as p:
            glow(p, 76.5, 15.6, 2.3, 2.4, 2.8, O + "glow_soft", 12)
    puff = dict(deep=B + "puff_a", mid=B + "puff_b")                         # what rises out of the hatch: one knows what is below
    S.figure("steam out of the hatch 1", "bathhouse_steam_curl_a", 71.3, 2.35, 11.3, 1.25, puff); S.figure("steam out of the hatch 2", "bathhouse_steam_curl_b", 72.9, 2.30, 11.3, 1.05, puff); S.figure("steam out of the hatch 3", "bathhouse_steam_curl_b", 72.2, 2.9, 12.6, 1.35, puff)
    S.shine(72.0, 2.2, 12.4, 2.6, B + "steam_g", 0.55, flat=0.8); S.mist(2.1, 12.9, 14.6, B + "steam", 0.30, 67, 77, seed=5, cut=0.35)


# ================================================================== the broken basin, the boiler room, the yard
def basin():
    r = random.Random(4)
    slope = [(35, -3), (41, -3), (49, -7)]
    with S.part("dry basin, floor", floor=1, sun=0) as p:
        p.ground(slope, -1.5, 5.0, low=-13, top=B + "wet_tile", side=O + "dam", lip=B + "rim", smooth=True)
        for i in range(1, 19):
            x = 35 + 0.75 * i; z = p._height(slope, x) + 0.005; p.wire([(x, -1.42, z), (x, 5, z)], 0.3)
        for d in (0, 1.5, 3.0):
            p.wire([(35, d, -2.995), (41, d, -2.995), (49, d, -6.995)], 0.3)
    with S.part("dark under the edge of the hall", sun=0, cast=0, line=0, floor=1) as p:
        for i, x in enumerate((45.2, 46.2, 47.3)):
            a = lambda u: -3 - (u - 41) / 2 + 0.01 + 0.002 * i; put(p, [(x, -1.3, a(x)), (49, -1.3, a(49)), (49, 5, a(49)), (x + 0.8, 5, a(x + 0.8))], B + "shade", (0, 0, 1))
    with S.part("dry basin, walls", sun=0, cast=0) as p:
        p.box(35, 46, 5.0, 5.2, -8, 0.0, B + "tile_g", skip="k"); p.mark(rect(35, 46, -0.14, 0.0), 5.0, B + "rim"); grid(p, 35, 45, -3, 0, 4.99, 0.62, 0.26)
        p.poly([(35, 5.0, 0), (45, 5.0, 0), (45, BACK, 0), (35, BACK, 0)], B + "wet_tile"); p.mark([(41, -3), (45.5, -5.2), (46, -8), (35, -8), (35, -3)], 4.98, B + "beam")
        for x0, z0, w, h in ((44.62, -0.72, 0.40, 0.16), (44.78, -1.12, 0.24, 0.14)):      # what still hangs on the edge
            p.box(x0, x0 + w, -1.2, 1.4, z0, z0 + h, B + "wet_tile", front=B + "kerb", skip="k")
        p.mark([(35, -3), (35, -1.6), (38, -1.9), (41.5, -2.2), (44, -1.6), (46, -2.0), (46, -6), (41, -3)], 4.97, B + "shade")
    with S.part("dry basin, its foundation", sun=0, cast=0, line=0.9) as p:
        stones_under(p, r, slope, -10.5, -1.502); drain(p, r, 37.4, -5.6, -1.51, 0.46, True); runs(p, r, 35.2, 41, -3.35, -1.506, O + "dam_drip", 6, 1.2, 0.10)
    with S.part("carp of small stones", sun=0, cast=0, line=0) as p:        # on the wall of the basin, half of it has fallen off since the water went
        y = 4.985; K = lambda L, m, n=1: p.mark([(36.2 + u, -2.62 + v) for u, v in L], y - 0.006 * n, B + m); body = curve([(0.2, 1.05), (0.9, 1.55), (2.2, 1.75), (3.6, 1.45), (4.8, 1.05), (5.5, 1.25), (6.3, 1.75), (6.15, 1.0), (6.5, 0.35), (5.5, 0.72), (4.6, 0.72), (3.4, 0.45), (1.9, 0.35), (0.8, 0.6)], 5)
        K(body, "tile_e"); K(curve([(1.5, 1.66), (2.5, 1.72), (2.9, 1.3), (2.3, 1.0), (1.6, 1.2)], 4), "m_e", 2); K(curve([(3.7, 1.38), (4.6, 1.08), (4.5, 0.8), (3.8, 0.9)], 4), "m_e", 2); K(curve([(0.35, 1.1), (0.9, 1.42), (1.0, 1.0), (0.7, 0.75)], 4), "m_e", 2); K([(2.0, 1.72), (2.5, 2.2), (3.3, 2.1), (3.5, 1.52)], "tile_c", 1); K([(2.1, 0.36), (2.4, -0.05), (3.0, 0.0), (2.9, 0.40)], "tile_c", 1); K(circle(0.72, 1.14, 0.07, 10), "beam", 3)
        for i in range(5):
            K([(5.6 + 0.12 * i, 1.0 + 0.05 * i), (6.2, 1.25 - 0.14 * i), (6.2, 1.21 - 0.14 * i), (5.6 + 0.12 * i, 0.96 + 0.05 * i)], "tile_c", 3)
        for x, z, n in ((39.0, -2.1, 3), (41.3, -1.4, 2), (37.5, -2.2, 1), (35.5, -2.4, 2), (43.4, -1.0, 2)):      # whole tiles are gone, and what was on them
            missing(p, r, x, z, n, y - 0.022, 44.9, half=False)
    with S.part("dry basin, what lies in it", sun=0, cast=0) as p:
        for x, d, w, h, t in ((36.0, 3.4, 0.34, 0.06, 0.3), (36.5, 3.9, 0.3, 0.05, -0.2), (36.2, 3.7, 0.3, 0.12, 0.1), (37.9, 2.6, 0.3, 0.05, 0.5)):
            p.extrude([(x - w, -3), (x + w, -3), (x + w * 0.9, -3 + h), (x - w * 0.8, -3 + h * 1.3)], "xz", d, d + 0.5, B + "tile_g", side=B + "rim", back=False)
        tub(p, 37.1, 3.9, -3.0, 0.40, 0.34)
    with S.part("wooden tub", floor=1, sun=0) as p:                          # big enough to sit in, turned over: one can stand on its floor
        n = 22; f = lambda k, z, a: (40 + k * math.cos(a), 0.05 + 1.25 * k * math.sin(a), z)
        for i in range(n):
            a, b = math.pi + math.pi * i / n, math.pi + math.pi * (i + 1) / n; put(p, [f(1.10, -3, a), f(1.10, -3, b), f(1.0, -1.0, b), f(1.0, -1.0, a)], B + ("wood_p" if i % 3 == 0 else "wood"), (math.cos(a), math.sin(a), 0))
        top = lambda k, z: [f(k, z, math.tau * i / 36) for i in range(36)]; p.poly(top(1.0, -1.0), B + "rim"); p.poly(top(0.88, -0.995), B + "wood_d2"); [p.wire([(u, 0.05 - 1.08 * math.sqrt(1 - (u - 40) ** 2 / 0.78), -0.99), (u, 0.05 + 1.08 * math.sqrt(1 - (u - 40) ** 2 / 0.78), -0.99)], 0.3) for u in (39.45, 39.78, 40.12, 40.5)]
        for v in (-2.62, -1.42):
            k = 1.10 - 0.05 * (v + 3); p.tube([f(k * 1.01, v, math.pi + math.pi * i / 20) for i in range(21)], 0.05, B + "brass", 7, caps=False)
    with S.part("red cloth on the edge", sun=0, cast=0, when=2) as p:       # the other way round one has to go up here: a red cloth hangs over the edge, in the light of the hall
        p.extrude([(u + 0.8, v) for u, v in ((45.03, 0.05), (45.95, 0.05), (45.92, -0.95), (45.70, -0.86), (45.48, -1.0), (45.27, -0.88), (45.06, -0.96))], "xz", -1.64, -1.56, B + "red", back=False); [p.mark([(u, -0.1), (u + 0.05, -0.1), (u + 0.09, -0.86), (u + 0.01, -0.84)], -1.64, B + "red_f") for u in (46.02, 46.3, 46.54)]; p.box(45.83, 46.75, -1.64, -1.1, 0.0, 0.05, B + "red", skip="b")
    with S.part("light over the edge", sun=0, cast=0, line=0) as p:          # the lamp of the hall throws its light down to the tub
        for k in (0.0, 0.5, 0.9):
            p.mark([(45.9, 6.9), (46.6, 6.9), (45.3 - k * 0.4, 0.1), (41.6 - k, -2.9), (37.9 + k * 1.6, -2.9)], 2.6 - 0.01 * k, B + "beam_w")
    S.mist(2.2, -0.2, 0.6, B + "steam", 0.34, 38, 52, seed=41, cut=0.34)
    for when, pts in ((1, [(0.85, 0.42), (-0.75, 0.42), (-0.75, -0.36), (0.85, -0.36)]), (2, [(-0.2, -0.7), (-0.2, 0.2), (0.9, 0.2)])):
        sign(f"arrow at the basin {when}", 41.7 if when == 1 else 40.2, 3.6 if when == 1 else 2.5, BACK - 0.42, 2.3, 1.6, pts, when, 0.22, BACK)


def boiler():
    r = random.Random(5); y = 6.0
    line = [(49, -7)] + [q for q in DEEP if q[0] > 49]
    with S.part("boiler room, floor", floor=1) as p:
        p.ground([(x, z) for x, z in line if x <= 83] , -1.5, y, low=-14, top=B + "stone", side=O + "dam", lip=B + "rim", smooth=True)
    with S.part("boiler room, wall", sun=0, cast=0) as p:
        # washed with lime once, and steam stands before it: it is pale and calm, so that everybody who comes this way stands out before it
        p.box(44, 78, y, y + 0.3, -8, -1.2, B + "hz_brick", skip="klrtb"); grid(p, 44, 78, -7, -1.2, y - 0.004, 0.5, 0.17, cols=False)
        for _ in range(70):
            a, z = 44 + 0.5 * r.randrange(67), -7 + 0.5 * r.randrange(11); p.mark(rect(a, min(78, a + 0.9), z + 0.02, z + 0.48), y, B + r.choice(("hz_b", "hz_c", "hz_b")), 0.003)
        runs(p, r, 44, 78, -1.6, y - 0.006, B + "hz_soot", 20, 2.2, 0.3)
    with S.part("under the tower, wall", sun=0, cast=0) as p:               # plastered, with a pillar where it ends: behind it the yard begins
        p.box(78, 82, y, y + 0.3, -8, -1.9, B + "yw", skip="klrtb"); bared(p, r, [(78.02, -5.02), (78.02, -6.0), (79.3, -6.0), (79.22, -5.72), (78.98, -5.62), (78.90, -5.34), (78.56, -5.28), (78.42, -5.06)], y - 0.004, B + "yw_off", w=0.24); p.mark(broken(r, 81.1, -3.0, 0.5, 0.34, 0, 0.1), y - 0.004, B + "yw_off")
        p.box(81.9, 82.3, y - 0.16, y + 0.4, -8, -1.9, B + "hz_brick", left=B + "hz_c", right=B + "hz_c", skip="kb"); grid(p, 81.9, 82.3, -7, -2, y - 0.164, 0.25, 0.2, cols=False)
    with S.part("under the hall", sun=0, cast=0) as p:
        p.box(45, 78.58, -1.46, y, -2.0, -1.2, B + "beam", skip="ktr"); [p.box(x, x + 0.4, -1.3, y, -2.4, -2.0, B + "beam", skip="kt") for x in (48, 52.4, 56.8, 61.2, 65.6, 70, 74.4)]
        for x in (47.6, 66.8, 76.6):
            p.box(x, x + 0.5, 3.4, 3.9, -7, -2, B + "post", skip="ktb")
    with S.part("boiler room, its foundation", sun=0, cast=0, line=0.9) as p:
        stones_under(p, r, [(x, z) for x, z in line if x <= 83], -12.5, -1.502); runs(p, r, 50, 82, -7.35, -1.506, O + "dam_drip", 12, 1.2, 0.10)
    boiler_room_boiler(S); workbench(S); ash_pit(S); hot_pipes(S)
    with S.part("dark under the floor", sun=0, cast=0, line=0) as p:         # so that the hall above it stays the picture
        for i in range(7):
            z = -2.25 - 0.13 * i; p.mark([(47.4 - 0.6 * (z + 1.9), z), (82 - 0.35 * i, z), (82, -1.9), (47.4, -1.9)], 2.4 - 0.01 * i, O + "shade_soft")
    with S.part("red pipe under the hall", sun=0, cast=0, turn=(0, 0, 0, 0)) as p:
        pipe(p, [(45.4, -1.56, -1.62), (78.5, -1.56, -1.62)], 0.085, O + "pipe_red", 0.2, [((x, -1.56, -1.62), (1, 0, 0)) for x in (48.4, 53.6, 58.8, 64.0, 69.2, 74.4)])
    with S.part("coal", sun=0, cast=0) as p:
        heap(p, r, [(69.3, -6), (70.2, -5.3), (71.3, -4.5), (72.5, -4.05), (73.6, -4.2), (74.9, -4.9), (76.4, -5.5), (77.6, -6)], 3.4, lumps=46); heap(p, r, [(70.6, -6), (71.3, -5.55), (72.2, -5.75), (73.0, -6)], 2.6, lumps=9)
        p.tube([(73.9, 3.2, -4.6), (74.9, 3.0, -2.95)], 0.04, O + "crate_b", 7); p.tube([(74.76, 3.0, -2.9), (75.06, 3.0, -3.02)], 0.035, O + "crate_b", 7)      # a shovel stands in it
        for x0, z0, h in ((68.8, -6, 1.7), (78.3, -6, 1.15)):               # boards that hold the coal together
            [p.box(x0, x0 + 0.14, 2.6 + 0.02 * i, 6, z0 + 0.42 * i, z0 + 0.42 * i + 0.39, O + "crate_s", front=O + "crate") for i in range(round(h / 0.42))]
    with S.part("barrow", sun=0, cast=0) as p:
        x, y, z = 79.3, 3.6, -6.0; p.extrude(circle(x + 1.75, z + 0.28, 0.28, 16), "xz", y + 0.2, y + 0.32, O + "tyre", back=False); p.extrude([(x + 0.25, z + 0.45), (x + 1.4, z + 0.40), (x + 1.85, z + 0.95), (x, z + 1.0)], "xz", y, y + 0.9, O + "iron", front=O + "iron_r2", back=False); p.tube([(x - 0.65, y + 0.05, z + 0.78), (x + 0.3, y + 0.05, z + 0.42), (x + 1.75, y + 0.05, z + 0.28)], 0.035, O + "crate_b", 7); p.tube([(x + 0.45, y + 0.05, z + 0.42), (x + 0.38, y + 0.05, z)], 0.035, O + "iron_s", 6); heap(p, r, [(x + 0.1, z + 0.97), (x + 0.8, z + 1.25), (x + 1.7, z + 0.95)], y + 0.1, lumps=5)
    for i, x in enumerate((67.6, 77.0)):
        tube(S, f"lamp in the boiler room {i}", x - 0.4, x + 0.4, -2.62, 2.3, 1.8, 1.3)
    for when, w in ((1, 1), (2, -1)):                                       # it hangs from the beam of the tower
        sign(f"arrow in the boiler room {when}", 80.0, -3.1, 4.6, 1.8, 0.8, [(-0.7 * w, 0), (0.7 * w, 0)], when, 0.2)
    with S.part("rods of the plate", sun=0, cast=0) as p:
        [p.box(x - 0.02, x + 0.02, 4.62, 4.66, -2.66, -2.0, O + "iron_s", skip="ktb") for x in (79.3, 80.7)]


def yard():
    r = random.Random(6); y = 5.0
    line = [q for q in DEEP if q[0] >= 83]; line = [(83, -6)] + [q for q in line if q[0] > 83]
    with S.part("yard, ground", floor=1) as p:
        p.ground(line, -1.5, 9, deep=0.6, top="floor", side=O + "kerb", lip=O + "lip", smooth=True)
    with S.part("under the yard") as p:
        p.below(line, -1.4, 4, -14, O + "dam", 0.58); stones_under(p, r, [(x, z - 0.5) for x, z in line if x <= 105], -11, -1.402); runs(p, r, 89, 104, -4.7, -1.41, O + "dam_drip", 8, 1.2, 0.10)
    with S.part("yard, wall behind") as p:
        p.box(79.6, 105, 9, 9.4, -8, -0.4, O + "plaster", skip="k"); p.box(79.6, 105, 8.8, 9.5, -0.4, -0.1, O + "tin_dark"); runs(p, r, 82, 105, -0.4, 8.99, O + "plaster_drip", 20, 1.6, 0.14); damp(p, r, 82, 105, -6, 1.0, 8.98, O + "foot_low2")
        bared(p, r, [(95.2, -0.42), (98.3, -0.42), (98.2, -0.80), (97.9, -0.92), (97.82, -1.22), (97.4, -1.34), (97.2, -1.72), (96.7, -1.80), (96.5, -1.54), (96.1, -1.50), (95.96, -1.16), (95.5, -1.04), (95.36, -0.74)], 8.985, O + "plaster_off", w=0.26)
        for x, z, w, h in ((90.4, -2.3, 0.8, 0.5), (91.2, -2.72, 0.28, 0.22), (99.9, -4.2, 1.0, 0.6), (94.1, -3.1, 0.3, 0.26)):
            p.mark(broken(r, x, z, w, h, 0, 0.12), 8.985, O + "plaster_off")
    with S.part("yard, things on the wall behind") as p:
        pipe(p, [(82.5, 8.86, -1.0), (105, 8.86, -1.0)], 0.10, O + "pipe", 0.2, [((x, 8.86, -1.0), (1, 0, 0)) for x in (90.5, 93.5, 96.5, 99.5)]); pipe(p, [(91.9, 8.86, -1.0), (91.9, 8.86, -5)], 0.08, O + "pipe", 0.2, [((91.9, 8.86, -2.8), (0, 0, 1))])
    with S.part("sheds of the yard") as p:
        p.box(83.4, 87.6, 6.5, 9, -6, -2.2, O + "crate_s", front=O + "crate", right=B + "post", left=B + "post"); tin(p, (83.1, 6.0, -2.3), (87.9, 6.0, -2.3), (87.9, 9, -1.4), (83.1, 9, -1.4), r, 0.6)
        [p.wire([(83.4 + 0.42 * i, 6.49, -5.9), (83.4 + 0.42 * i, 6.49, -2.2)], 0.35) for i in range(1, 10)]; [p.mark(rect(83.4 + 0.42 * i, 83.82 + 0.42 * i, -5.9, -2.32), 6.5, O + "crate_d") for i in (1, 4, 5, 8)]; p.box(83.4, 87.6, 6.42, 6.5, -3.3, -3.08, O + "crate_s", skip="k"); window(p, 85.9, -4.2, 1.1, 0.9, 6.5, "warm")
    with S.part("yard, wood for the stove", sun=0, clean=1) as p:                    # sawn and laid up between two posts, on a beam that lies level although the yard does not
        q = random.Random(17); x0, z0, k = 83.72, -4.98, 0.126; p.box(x0 - 0.12, 85.72, 5.96, 6.44, z0 - 0.14, z0, O + "crate_s", skip="k"); p.box(x0 - 0.06, x0 + 0.34, 6.0, 6.4, -6, z0 - 0.14, O + "dam_stone", skip="kb"); p.box(84.62, 84.92, 6.0, 6.4, -6, z0 - 0.14, O + "dam_stone", skip="kb")
        for x in (x0 - 0.10, 85.62):
            p.box(x, x + 0.10, 6.14, 6.28, z0, z0 + 1.28, O + "crate_s", skip="kb")
        rows = [[(x0 + k + 2 * k * i + (k if n % 2 else 0), z0 + k + n * k * 1.74) for i in range(7 - n % 2)] for n in range(4)]; rows[3] = rows[3][:5]; rows.append([(x0 + k + 2 * k * i, z0 + k + 4 * k * 1.74) for i in (1, 2, 3)]); u, v = rows[3][4]; rows[4].append((u + 1.85 * k, v + 0.55 * k))      # the last one slips
        for L in rows:
            for u, v in L:
                s = k * q.uniform(0.93, 1.0); a = q.uniform(0, 1); p.extrude([(u + s * math.cos(a + math.tau * i / 10), v + s * math.sin(a + math.tau * i / 10)) for i in range(10)], "xz", 6.0 + q.uniform(-0.04, 0.05), 6.42, O + q.choice(("crate_b", "crate_b", "crate", "board_d")), side=O + "crate_s", back=False)
                e = [(u + 0.012 + s * 0.5 * math.cos(math.tau * i / 8), 5.95, v + s * 0.5 * math.sin(math.tau * i / 8)) for i in range(9)]; p.wire(e, 0.22)
    truck(S, 89.1, 4.4, -4.0); old_arch(S)
    lantern(S, "lantern of the yard", 88.2, 6.0, -2.9, 0.95, 0.38)


def hoist():
    with S.part("evening on the floor", sun=0, cast=0, line=0, floor=1) as p:
        flat(p, [(68.6, -1.36), (72.6, -1.36), (73.4, 1.3), (69.4, 1.3)], 0.008, B + "evening")
    with S.part("hoist, frame", cast=0, clean=1) as p:
        for x in (69.72, 74.08):
            p.box(x, x + 0.2, 1.42, 1.62, 0, 14.6, B + "steel", right=O + "iron_s", left=O + "iron_s", skip="kb"); [p.box(x - 0.05, x + 0.25, 1.38, 1.66, z, z + 0.12, O + "iron_s") for z in (0, 3.6, 7.2, 10.6)]
        p.box(69.6, 74.4, 1.3, 1.75, 14.6, 14.95, B + "steel", bottom=O + "iron_u"); p.extrude(circle(72, 14.4, 0.30, 20), "xz", 1.36, 1.5, O + "iron_s", back=False); [p.mark([(72 + 0.22 * math.cos(t - 0.42), 14.4 + 0.22 * math.sin(t - 0.42)), (72 + 0.22 * math.cos(t + 0.42), 14.4 + 0.22 * math.sin(t + 0.42)), (72 + 0.07 * math.cos(t), 14.4 + 0.07 * math.sin(t))], 1.355, O + "drain") for t in (0.3, 1.87, 3.44, 5.01)]
        for x in (71.86, 72.14):
            p.box(x - 0.018, x + 0.018, 1.5, 1.53, 0.3, 14.4, O + "drain", skip="kbt")
    for when in (1, 2):
        with S.part(f"hoist, plate {when}", lift=0, when=when, line=0.85) as p:
            x0, x1 = 70.06, 73.94; p.box(x0, x1, -1.4, 1.36, -0.22, 0.0, O + ("lift_y" if when == 2 else "leg"), top=B + "deck", bottom=O + "iron_u"); p.box(x0, x1, -1.44, -1.40, -0.07, 0.0, O + "deck_lip")
            for i in range(12 if when == 2 else 0):
                a = x0 + 0.06 + 0.32 * i; p.mark([(a, -0.2), (a + 0.14, -0.2), (min(x1, a + 0.28), -0.08), (a + 0.14, -0.08)], -1.4, O + "lift_k")
        with S.part(f"hoist, rail {when}", lift=0, when=when, line=0.85, clean=1) as p:
            p.box(x0, x1, 1.24, 1.36, 1.0, 1.1, O + ("lift_y" if when == 2 else "leg_s")); [p.box(x, x + 0.1, 1.24, 1.36, 0, 1.0, O + ("lift_y" if when == 2 else "leg_s")) for x in (x0, 71.95, x1 - 0.1)]
    sign("plate in the hall", 75.9, 5.25, BACK - 0.42, 1.5, 0.8, [(0.56, 0), (-0.56, 0)], 1, 0.2, BACK)      # who has come down through the hatch reads: to the left
    with S.part("hoist, light", sun=0, cast=0, line=0.8, when=2) as p:
        p.box(74.28, 74.50, 1.56, 1.62, 3.5, 3.62, O + "iron_s", skip="k"); p.box(74.40, 75.06, 1.5, 1.7, 2.95, 4.35, O + "machine_d"); arrow(p, [(74.73, 3.16), (74.73, 4.16)], 0.17, 1.5, O + "glass_g")
    with S.part("column of evening", sun=0, cast=0, line=0) as p:           # what comes down through the hatch
        for k in (0, 0.5):
            p.mark([(70.1 + k, 11.9), (73.9 - k, 11.9), (72.8 - k, 0.02), (68.4 + k, 0.02)], 1.9 - 0.01 * k, B + "beam_v")


street(); wing(); deck(); roofs(S); tower(S); hall(S, HALL); basin(); boiler(); yard(); hoist()
S.veils(3.6)
S.save()
