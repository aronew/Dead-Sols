"""The yard: a well between apartment houses, and the way out is on the roof. REBUILD=1 art/place.sh yard

Its grid is game/rooms/yard_01.json. x and height are the cells of the room, height 0 is the floor of the door on the left.
"""
import math
import os
import sys
from random import Random

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parts import KANA, ac, arrow, boards, canopy, crate, door, fence, gantry, lantern, laundry, neon, plant, poster, sag, shutter, stroke, tank, window, windows, word  # noqa: F401
from place_kit import RIM, Place, bend, circle, rect, rounded

S = Place("yard", seed=21, palette="station")
S.wide(40)
S.mirror(-4, 44, -1, 15, deep=4.6)
S.doors(0, 40, 21)
S.dry(21, 27, 3, -0.7, 4.6); S.dry(9, 21, 12, -1.05, 4.6)
WALL = 4.6                                                               # where the houses stand


def ground():
    with S.part("ground", floor=1) as p:
        p.ground([(-9, 0), (30, 0)], -1.5, 4.6)                            # it ends at the corner of the tower: what ran on behind that front showed its lines through it
        p.chips(-8, 30, -RIM, -1.5, "edge")
        for y in (0.95, 2.6):
            p.wire([(-9, y, 0.004), (30, y, 0.004)], 0.45)
        for x in range(-7, 30, 4):
            p.wire([(x + 0.5, -1.42, 0.004), (x + 0.5, 4.5, 0.004)], 0.35)
        for q in (circle(12.2, 1.75, 0.62, 28), circle(12.2, 1.75, 0.5, 28)):                    # a manhole
            p.wire([(a, 1.75 + (b - 1.75) * 0.9, 0.006) for a, b in q + q[:1]], 0.6)
        for i in range(-2, 3):
            p.wire([(12.2 + 0.18 * i, 1.4, 0.006), (12.2 + 0.18 * i, 2.1, 0.006)], 0.4)
    with S.part("below") as p:
        p.box(-9, 30.4, -1.05, 4, -14, -0.82, "under")
        for x in range(-8, 30, 6):
            p.box(x, x + 1.05, -1.3, -1.05, -14, -0.82, "under")
        for _ in range(12):
            p.drip(S.rng.uniform(-6, 29), -0.82, -1.05, S.rng.uniform(0.4, 1.6), "under_drip")


def left_house():
    """Plaster, seven storeys, washing on every balcony."""
    with S.part("left house") as p:
        p.box(-9, 12, WALL, 10, 0, 46, "plaster")
        p.box(-9, 12.02, WALL - 0.02, WALL, 0, 0.5, "stone", skip="k")
        for z in (5.6, 11.4, 17.2, 23.0, 28.8, 34.6):                       # a ledge at every other storey
            p.box(-9, 12.12, WALL - 0.12, 10.1, z, z + 0.22, "stone")
        for x, z, h in ((1.2, 5.6, 1.4), (7.9, 11.4, 1.8), (8.05, 11.4, 0.9), (11.4, 11.4, 1.3), (2.6, 17.2, 1.1), (11.1, 17.2, 2.1), (5.6, 23, 1.6), (9.9, 28.8, 1.7)):
            p.drip(x, z, WALL, h, "plaster_drip")
        p.mark(p.blot(5.3, 8.0, 0.8, 1.3, 22), WALL, "plaster_flake"); p.mark(p.blot(1.9, 13.9, 0.8, 1.2, 20), WALL, "plaster_flake")
        p.mark(p.blot(5.9, 22.0, 1.0, 0.9, 20), WALL, "plaster_flake"); p.mark(p.blot(9.2, 16.2, 0.8, 0.8, 20), WALL, "plaster_flake")
        p.crack(8.9, 12.6, WALL, 1.1); p.crack(2.2, 9.8, WALL, 0.8); p.crack(9.0, 22.6, WALL, 1.0)
    with S.part("left windows") as p:
        windows(p, S, (7.0, 9.7), (7.4, 13.2, 19.0, 24.8, 30.6, 36.4), 1.5, 1.9, WALL, 0.42, 0.35)
        windows(p, S, (3.3,), (19.6, 24.8, 30.6, 36.4), 1.5, 1.9, WALL, 0.5, 0.4)
        shutter(p, 3.9, 7.4, 0, 2.55, WALL)
        door(p, 9.2, 0, WALL)
        for z in (9, 15):                                                 # the doors behind the balconies
            door(p, 3.2, z, WALL, 1.1, 2.3, "wood", lamp=False)
    with S.part("left pipes") as p:
        p.tube(bend([(12.0 - 0.45, WALL - 0.24, 0), (12.0 - 0.45, WALL - 0.24, 46)], 0.2), 0.15, "pipe", 10)
        for z in (1.4, 4.9, 8.4, 11.9, 15.4, 18.9, 22.4, 25.9, 29.4):
            p.cyl((11.55, WALL - 0.24, z), (11.55, WALL - 0.24, z + 0.16), 0.21, "flange", 10)
        p.tube(bend([(8.75, WALL - 0.1, 0.6), (8.75, WALL - 0.1, 4.4), (6.1, WALL - 0.1, 4.4), (6.1, WALL - 0.1, 17.0)], 0.2), 0.05, "cable", 6)


def shops():
    """The ground floor across the yard: a bar with its lights on."""
    B0, B1 = 20.8, 28.0
    with S.part("shops") as p:
        p.extrude([[(12, 0), (31, 0), (31, 7.2), (12, 7.2)], rect(B0, B1, 0.0001, 2.85)], "xz", WALL, WALL + 0.5, "brick", side="brick")
        p.box(12, 31, WALL + 0.5, 9.8, 6.8, 7.2, "brick"); p.box(12, B0, WALL + 0.5, 9.8, 0, 6.8, "brick"); p.box(B1, 31, WALL + 0.5, 9.8, 0, 6.8, "brick")
        p.box(12, 31, WALL - 0.14, 10, 7.2, 7.5, "stone")
        p.box(12, 31, WALL - 0.05, WALL, 3.4, 3.62, "stone", skip="k")
        for i in range(26):                                                # a few courses of brick, where the plaster has gone
            x, z = S.rng.uniform(12.4, 20.0) if i % 2 else S.rng.uniform(12.2, 30), S.rng.uniform(3.9, 6.8)
            p.wire([(x, WALL - 0.006, z), (x + S.rng.uniform(0.3, 0.8), WALL - 0.006, z)], 0.4)
        for x, h in ((13.1, 1.0), (15.4, 0.6), (18.7, 1.4), (24.4, 0.8), (29.4, 1.2)):
            p.drip(x, 7.2, WALL, h, "brick_drip")
        window(p, 13.0, 4.5, 2.3, 1.5, WALL, "pane_dim", bars=(3, 1)); window(p, 16.8, 4.5, 2.3, 1.5, WALL, "pane", bars=(3, 1), blind=0.4)
        window(p, 21.8, 4.6, 2.0, 1.4, WALL, "pane_lit", bars=(3, 1)); window(p, 25.2, 4.6, 2.0, 1.4, WALL, "pane", bars=(3, 1), blind=0.6)
        poster(p, 13.2, 1.1, 0.9, 1.35, WALL, S.rng); poster(p, 14.25, 1.25, 0.8, 1.2, WALL, S.rng); poster(p, 13.4, 2.55, 0.7, 0.8, WALL, S.rng)
    with S.part("bar room", sun=0, line=0.85) as p:
        p.box(B0 - 0.3, B1 + 0.3, 8.6, 8.8, 0, 3.2, "warm"); p.box(B0 - 0.3, B1 + 0.3, WALL + 0.5, 8.7, 2.85, 3.0, "warm_deep")
        p.box(B0 - 0.3, B0, WALL + 0.5, 8.7, 0, 3, "warm_dark"); p.box(B1, B1 + 0.3, WALL + 0.5, 8.7, 0, 3, "warm_dark")
        p.box(B0 - 0.3, B1 + 0.3, WALL, 8.7, -0.02, 0.012, "warm_floor")
        for z in (1.35, 1.95):                                            # shelves with bottles and bowls
            p.box(B0 + 0.4, B1 - 0.4, 8.3, 8.6, z, z + 0.07, "warm_dark")
            x = B0 + 0.6
            while x < B1 - 0.8:
                w, h = S.rng.uniform(0.13, 0.26), S.rng.uniform(0.2, 0.42)
                p.box(x, x + w, 8.32, 8.5, z + 0.07, z + 0.07 + h, S.rng.choice(("vend_a", "vend_b", "stripe", "warm_glare", "warm_dark")), skip="kb")
                x += w + S.rng.uniform(0.06, 0.3)
        p.box(B0 + 0.4, B1 - 0.4, 8.5, 8.6, 2.5, 2.66, "warm_glare")
    with S.part("bar") as p:                                              # the counter, stools, the cloth over the door
        p.box(B0 + 0.2, B1 - 1.6, WALL + 0.25, WALL + 0.95, 0, 0.98, "wood"); p.box(B0 + 0.1, B1 - 1.5, WALL + 0.12, WALL + 1.05, 0.98, 1.08, "wood_top")
        for i in range(1, 8):
            p.wire([(B0 + 0.2 + 0.68 * i, WALL + 0.244, 0), (B0 + 0.2 + 0.68 * i, WALL + 0.244, 0.98)], 0.4)
        for i in range(4):
            x = B0 + 0.9 + 1.35 * i
            p.cyl((x, 3.95, 0), (x, 3.95, 0.62), 0.05, "frame", 8); p.cyl((x, 3.95, 0.62), (x, 3.95, 0.72), 0.24, "vend", 16); p.cyl((x, 3.95, 0), (x, 3.95, 0.05), 0.18, "frame", 14)
        for i in range(5):
            a = B0 + 0.05 + 1.42 * i
            p.extrude([(a, 2.85), (a + 1.36, 2.85), (a + 1.34, 2.02 + 0.05 * (i % 2)), (a + 0.7, 1.96), (a + 0.03, 2.03)], "xz", WALL + 0.02, WALL + 0.06, "banner")
            p.mark(circle(a + 0.68, 2.42, 0.22, 20), WALL + 0.02, "banner_mark")
    canopy(S, "awning", 21, 27, 3, wall=WALL)
    with S.part("lanterns", sun=0) as p:
        for x in (21.5, 23.2, 24.9, 26.5):
            lantern(p, x, 1.25, 2.9, 0.27, "lantern" if x != 24.9 else "lantern_b", 0.12)
    canopy(S, "small awning", 5, 8, 3, "cloth_b", "cloth", wall=WALL)
    with S.part("vending machine") as p:
        x0, x1, y0, h = 16.3, 17.55, 3.65, 2.5
        p.box(x0, x1, y0, WALL, 0.08, h, "vend_b", front="cloth_b"); p.box(x0 + 0.05, x1 - 0.05, y0 + 0.05, WALL, 0, 0.08, "frame")
        p.mark(rect(x0 + 0.1, x1 - 0.1, 1.15, 2.38), y0, "vend_glow")
        for r in range(3):
            for i in range(6):
                q, z = x0 + 0.2 + 0.155 * i, 1.94 - 0.36 * r
                p.mark(rounded(q, q + 0.10, z, z + 0.27, 0.03, 2, "cd"), y0, ("stripe", "vend_a", "vend_b", "sign_ink")[(i * 3 + r) % 4], 0.009)
        p.mark(rect(x0 + 0.1, x0 + 0.72, 0.3, 0.62), y0, "unit_dark")
    with S.part("crates") as p:
        crate(p, 18.4, 3.5, 0); crate(p, 19.35, 3.6, 0, 0.8, 0.62); crate(p, 18.75, 3.55, 0.7, 0.85, 0.6, mat="cloth_b")
        for x, y in ((14.9, 4.1), (15.5, 4.2)):                             # gas bottles
            p.lathe(x, y, [(0.22, 0), (0.22, 0.95), (0.12, 1.12), (0.12, 1.2)], "unit", 14)


def back_house():
    with S.part("back house") as p:
        p.box(21, 40, 7.0, 14, 7.2, 31, "wall")
        for z in (12.6, 18.4, 24.2, 30.0):
            p.box(20.9, 40, 6.9, 14.1, z, z + 0.2, "stone")
        for x, z, h in ((22.4, 12.6, 1.5), (26.3, 18.4, 1.0), (26.45, 18.4, 1.9), (22.9, 24.2, 1.3), (27.9, 30, 1.6)):
            p.drip(x, z, 7.0, h, "wall_drip")
        p.crack(24.0, 16.8, 7.0, 0.9); p.mark(p.blot(24.4, 22.9, 0.7, 1.2, 20), 7.0, "wall_flake")
        p.box(20.7, 40, 6.8, 14.2, 31, 31.7, "stone")
    with S.part("back windows") as p:
        windows(p, S, (22.0, 25.0, 28.0), (8.6, 14.4, 20.2, 26.0), 1.8, 2.0, 7.0, 0.5, 0.45)
    with S.part("tank on the back house") as p:
        tank(p, 25.4, 9.6, 31.7, 1.7, 2.8, 1.6)
        p.box(29.2, 29.32, 9, 9.12, 31.7, 38, "deck")
        for z in (34.6, 35.8, 37.0):
            p.box(28.5, 30.0, 9.03, 9.09, z, z + 0.07, "deck")
    with S.part("house in the mist", fog=0.36, line=0.85) as p:
        p.box(8, 24, 19, 26, -14, 17.4, "wall"); p.box(7.8, 24.2, 18.8, 26.2, 17.4, 18.0, "stone")
        for i, x in enumerate((12.6, 15.0, 17.4, 19.8)):
            for z in (8.0, 11.0, 14.0):
                window(p, x, z, 1.4, 1.6, 19, "pane_dim" if (i * 7 + int(z)) % 5 == 0 else "pane", bars=(2, 1), sill=None)
    with S.part("tank in the mist", fog=0.36, line=0.85) as p:
        tank(p, 17.2, 22, 18.0, 2.0, 3.0, 1.8, "unit")


def tower():
    """The house with the way out on its roof. Its front stands right before us."""
    X0, F = 30.0, -1.5
    with S.part("tower") as p:
        p.box(X0, 48, F, WALL + 3, -14, 20.2, "wall", skip="flt")
        v = p.pts([(X0, F, -14), (48, F, -14), (48, F, 20.2), (X0, F, 20.2), (X0, F, -RIM), (X0, F + RIM, 0), (X0, WALL + 3, 0), (X0, WALL + 3, 20.2), (48, WALL + 3, 20.2)])
        for q in ((0, 1, 2, 3, 4), (7, 6, 5, 4, 3), (3, 2, 8, 7)):         # its side only begins at the floor and at its pale rim: further down it hid that rim
            p.face([v[i] for i in q], "wall")
        for z in (5.4, 10.6, 15.8):
            p.box(X0 - 0.1, 48, F - 0.1, F, z, z + 0.2, "stone")
            p.box(X0 - 0.1, X0, F, 7.0, z, z + 0.2, "stone")
        for x, z, h in ((30.7, 20.2, 1.6), (30.85, 20.2, 0.8), (34.4, 20.2, 1.2), (33.9, 15.8, 1.5), (36.9, 10.6, 1.8), (30.6, 10.6, 1.1), (34.2, 5.4, 1.3)):
            p.drip(x, z, F, h, "wall_drip")
        p.mark(p.blot(34.2, 18.7, 0.6, 1.0, 20), F, "wall_flake"); p.mark(p.blot(31.0, 3.6, 0.7, 1.1, 18), F, "wall_flake")
        p.crack(34.1, 12.9, F, 0.9); p.crack(36.7, 4.2, F, 0.7)
        p.wire([(X0, 7.0, 7.2), (X0, 7.0, 20.2)], 0.68)                    # the corner where it meets the house at the back
    with S.part("tower windows") as p:
        windows(p, S, (31.7, 35.0), (6.9, 12.1, 17.0), 1.7, 1.9, F, 0.6, 0.0)
        for x, z in ((32.0, 11.0), (35.4, 15.9)):
            ac(p, x, F, z, d=0.4)
    with S.part("climb", when=1) as p:                                   # painted on the wall: it goes up here
        x, z = 33.6, 1.0
        stroke(p, [(x, z), (x, z + 2.3)], 0.42, F, "stripe")
        p.mark([(x - 0.95, z + 2.1), (x, z + 3.3), (x + 0.95, z + 2.1)], F, "stripe")
    with S.part("leap", when=2) as p:                                     # and from the roof it goes down
        x, z = 33.6, 1.0
        stroke(p, [(x, z + 1.0), (x, z + 3.3)], 0.42, F, "stripe")
        p.mark([(x - 0.95, z + 1.2), (x, z), (x + 0.95, z + 1.2)], F, "stripe")
    with S.part("roof", floor=1) as p:
        p.slab([(X0 - 0.3, F), (48, F), (48, WALL + 3), (X0 - 0.3, WALL + 3)], 21, 0.8)
        p.stripes(30.1, 31.8, 20.32, 20.86, F, "hazard", 3, 0.5)
        p.chips(32.4, 47, 21 - RIM, F, "edge")
        for y in (0.95, 2.6):
            p.wire([(X0 - 0.2, y, 21.004), (48, y, 21.004)], 0.45)
        for x in range(33, 48, 4):
            p.wire([(x + 0.5, -1.42, 21.004), (x + 0.5, 7.5, 21.004)], 0.35)
    with S.part("on the roof") as p:
        p.box(33.4, 36.2, 4.2, 6.4, 21, 22.5, "unit"); p.box(33.3, 36.3, 4.1, 6.5, 22.5, 22.65, "coping")
        for x in (34.1, 35.5):
            q = circle(x, 21.75, 0.52, 24)
            p.mark(q, 4.2, "unit_dark"); p.wire([(a, 4.18, b) for a, b in q + q[:1]], 0.6)
            for a in (20, 80, 140):
                c, s = 0.5 * math.cos(math.radians(a)), 0.5 * math.sin(math.radians(a))
                p.wire([(x - c, 4.185, 21.75 - s), (x + c, 4.185, 21.75 + s)], 0.45)
        p.tube(bend([(36.2, 5.0, 21.5), (37.0, 5.0, 21.5), (37.0, 5.0, 21.0)], 0.3), 0.14, "pipe", 10)
        p.railing(30.0, 33.2, 6.9, 21, "rail", 1.4, 1.6, 0.06)
        p.box(34.4, 34.52, 6.5, 6.62, 21, 29.5, "deck")                    # the aerial. All of it stands clear of the thick wall at the end of the place
        for z in (26.6, 27.6, 28.6):
            p.box(33.7, 35.2, 6.53, 6.59, z, z + 0.07, "deck")
    with S.part("tower pipes") as p:
        for y, r in ((2.6, 0.15), (3.1, 0.15)):
            p.tube(bend([(X0 - 0.24, y, 0.2), (X0 - 0.24, y, 19.75), (X0 + 0.2, y, 19.75)], 0.2), r, "pipe", 10)      # they go into the wall right under the roof
            for z in (2.2, 6.4, 10.4, 14.4, 18.4):
                p.cyl((X0 - 0.24, y, z), (X0 - 0.24, y, z + 0.16), r + 0.06, "flange", 10)


def ways_up():
    gantry(S, "gallery", 8, 19, 6, 0, (9.4, 17.6), back=1.5)
    with S.part("balconies", floor=1) as p:
        for x0, x1, z in ((2, 6, 9), (26, 30, 15)):
            p.slab([(x0, -1.05), (x1 + (0.2 if x1 == 30 else 0), -1.05), (x1 + (0.2 if x1 == 30 else 0), WALL if x0 == 2 else 2.4), (x0, WALL if x0 == 2 else 2.4)], z, 0.42)
            p.chips(x0 + 0.3, x1 - 0.2, z - RIM, -1.05, "edge", 0.7, 0.24)
        p.slab([(9, -1.05), (21, -1.05), (21, 5.2), (9, 5.2)], 12, 0.62)
        p.stripes(9.25, 10.6, 11.46, 11.86, -1.05, "hazard", 3, 0.5); p.chips(11, 20.6, 12 - RIM, -1.05, "edge", 1.0, 0.36)
        for x in (12.5, 16.5):
            p.wire([(x, -1.0, 12.004), (x, 5.1, 12.004)], 0.35)
    with S.part("under the walkway") as p:
        for y in (-0.6, 2.2):
            p.box(9.3, 20.7, y, y + 0.35, 11.0, 11.38, "under")
        for x in (12.8, 18.4):
            p.box(x, x + 0.5, 4.75, 5.15, 7.4, 11.38, "wall")
        for x in (26.7, 28.6):                                             # under the balcony on the tower
            p.extrude([(x + 0.0, 14.58), (30, 14.58), (30, 13.3)], "xz", 0.4, 0.62, "frame")
        for x, y in ((2.3, 1.75), (5.2, 1.0)):                              # the left one stands wholly inside the thick wall where there is one: no tip of it looks out
            p.extrude([(y, 8.58), (WALL, 8.58), (WALL, 7.6)], "yz", x, x + 0.2, "frame")
    with S.part("rails") as p:
        p.railing(9.2, 20.8, 4.4, 12, "rail", 1.4, 1.9, 0.06)
        p.railing(26.2, 29.9, 2.2, 15, "rail", 1.3, 1.8, 0.05)
        p.railing(2.1, 5.9, 2.0, 9, "rail", 1.15, 1.8, 0.05)
        p.box(2.06, 2.15, 1.96, 2.04, 9, 10.12, "rail")                     # its last post, at the thick wall
    gantry(S, "rack", 22, 26, 9, 7.5, (), rail=False)
    with S.part("rack stays") as p:
        for x in (22.4, 25.6):
            p.box(x - 0.08, x + 0.08, 1.1, 7.0, 8.46, 8.62, "deck")
            p.tube([(x, 1.2, 8.5), (x, 7.0, 6.9 + 0.8)], 0.05, "deck", 6)
    boards(S, "washing place", 3, 7, 15)
    with S.part("washing place brackets") as p:                            # both stand clear of the thick wall at the end of the place
        for x in (4.15, 6.65):
            p.extrude([(1.4, 14.58), (WALL, 14.58), (WALL, 13.5), (WALL - 0.18, 13.5), (WALL - 0.3, 13.9), (1.4, 14.38)], "yz", x - 0.09, x + 0.09, "wood")
    with S.part("garden", floor=0) as p:
        for x in (10.0, 20.4):
            p.box(x - 0.15, x + 0.15, 1.0, 1.3, 12, 17.58, "wood")
    boards(S, "roof garden", 9, 22, 18, back=2.6)
    with S.part("garden fence") as p:
        fence(p, 9.4, 21.6, 2.35, 18, 1.0, 2.4)
        for x, h in ((11.2, 1.1), (13.0, 0.8), (17.6, 1.2), (19.2, 0.9)):
            plant(p, x, 1.85, 18, S.rng, h, "pot" if h > 0.85 else "unit", "bush" if h > 1 else "bush_dark")
    gantry(S, "sign rack", 25, 28, 18, 15, (), rail=False, back=0.9)
    with S.part("sign rack arms") as p:                                    # it hangs from the tower: two arms from its frame to the wall, and at its back a stay up to a plate under the roof
        for y in (-0.42, 0.62):
            p.box(28, 30, y, y + 0.14, 17.60, 17.76, "deck"); p.box(29.9, 30, y - 0.10, y + 0.24, 17.44, 17.92, "frame", skip="r")
        p.box(29.9, 30, 0.54, 0.86, 19.55, 20.0, "frame", skip="r"); p.box(25.45, 25.75, 0.62, 0.84, 18.0, 18.10, "frame", skip="b")
        p.tube([(25.6, 0.72, 18.05), (29.96, 0.72, 19.80)], 0.045, "deck", 6)


def signs():
    neon(S, "noodles", "ラーメン", 28.35, 1.9, 13.0, 1.05, "neon_b", arm=30)
    neon(S, "hotel", "ホテル", 13.4, 6.4, 28.6, 1.5, "neon_a", arm=12)
    with S.part("noodle sign") as p:                                       # square: in a district a round sign with a picture says that a side way begins here
        x, z, y = 19.6, 5.55, 3.65
        p.box(x - 0.66, x + 0.66, y, 3.9, z - 0.66, z + 0.66, "neon_box")
        for a, b in (((-0.57, -0.57), (0.57, -0.50)), ((-0.57, 0.50), (0.57, 0.57)), ((-0.57, -0.50), (-0.50, 0.50)), ((0.50, -0.50), (0.57, 0.50))):
            p.mark(rect(x + a[0], x + b[0], z + a[1], z + b[1]), y, "neon_c")
        p.mark([(x - 0.36, z - 0.02), (x - 0.30, z - 0.22), (x - 0.16, z - 0.34), (x + 0.16, z - 0.34), (x + 0.30, z - 0.22), (x + 0.36, z - 0.02)], y, "neon_c")      # the bowl
        for u in (-0.18, 0.0, 0.18):                                       # what rises from it
            stroke(p, [(x + u, z + 0.08), (x + u + 0.05, z + 0.17), (x + u - 0.03, z + 0.26), (x + u + 0.02, z + 0.36)], 0.055, y, "neon_c")
        p.box(x - 0.06, x + 0.06, 3.85, WALL, z - 0.06, z + 0.06, "frame")


def lines():
    with S.part("washing", line=0.9) as p:
        laundry(p, 3.72, 9.2, 1.9, 17.3, S.rng, 0.12, 0.2)                 # both lines on the left stand clear of the thick wall at the end of the place
        laundry(p, 12.0, 21.0, 5.4, 15.4, S.rng, 0.5, 0.8)
        laundry(p, 12.0, 21.0, 6.2, 22.6, S.rng, 0.6, 1.4)
        laundry(p, 3.72, 6.0, 1.2, 12.0, Random(7990), 0.1, 0.26)          # a towel and a shirt
        for x, z in ((3.72, 17.3), (3.72, 12.0), (6.0, 12.0)):
            p.box(x - 0.04, x + 0.04, 1.16 if z < 13 else 1.86, WALL, z - 0.04, z + 0.04, "frame")
        p.box(9.16, 9.24, 1.86, 1.94, 17.26, 17.66, "frame", skip="t")     # the upper one hangs here from the first joist of the roof garden
        for y, z in ((5.4, 15.4), (6.2, 22.6)):                            # on the right it hangs from a rod at the corner of the house at the back
            p.box(21.0, 21.08, y - 0.06, 7.0, z - 0.04, z + 0.04, "frame", skip="k")
    with S.part("cables", line=0.9) as p:                                  # every one ends at a holder on a wall that faces it. The two high ones stop at the corner of the house at the back, not somewhere before its windows
        for a, b, d in (((12, 5.0, 9.6), (30, 3.4, 11.2), 1.1), ((12, 5.0, 20.4), (30, 4.0, 19.2), 1.3), ((12, 8.4, 27.0), (21, 8.2, 25.4), 0.8), ((12, 9.0, 29.6), (21, 8.8, 28.6), 0.9), ((12, 9, 33), (24, 8.5, 34), 0.9)):
            sag(p, (a[0] + 0.16, *a[1:]), (b[0] - 0.16, *b[1:]), d, 1.0, 16)
            for (x, y, z), s in ((a, 1), (b, -1)):
                if x != 24:
                    p.box(min(x, x + s * 0.20), max(x, x + s * 0.20), y - 0.07, y + 0.07, z - 0.10, z + 0.10, "frame", skip="l" if s > 0 else "r")
    with S.part("box of cables") as p:
        p.box(7.9, 8.7, WALL - 0.35, WALL, 3.75, 4.75, "deck"); p.wire([(8.3, WALL - 0.356, 3.8), (8.3, WALL - 0.356, 4.7)], 0.5)


ground(); left_house(); shops(); back_house(); tower(); ways_up(); signs(); lines()

if __name__ == "__main__":
    S.save()
