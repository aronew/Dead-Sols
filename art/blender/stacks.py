"""The container yard of the harbour of light, a rainy night: stacks as high as houses, a gantry crane over them, a ship with its hold open, and two
carps of light that swim over it all. REBUILD=1 art/place.sh stacks

Its grid is game/rooms/stacks_01.json. x and height are the cells of the room, height 0 is the quay. A container is 4 high and 16 or 8 long, a half-height
one 2 high. As it is drawn one comes in on the beam of the crane (20), goes through the driver's cabin, drops onto the fourth tier, walks back over
the third (12), leaps into the hold (-2) and goes on along the quay. The yard over there stands on height 0 as well and hides the foot of the far city.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place_kit import Place, bend, circle, rect, rounded
from harbour_parts import Mist

from stacks_things import bulbs, crate, drape, painted, paper_lantern, pipe_line, pot_plant, room_lamp, tins, window
from stacks_parts import B, F, H, T, casting, container, far_container, far_crane, lane_lamp, lit_edge, lit_line, lived, mast, ribs, stencil, torn, word

import stacks_cabin
import stacks_hold
import stacks_home
import stacks_village

S = Place("stacks", seed=23, palette="harbour")
S.wide(96)
S.mirror(-20, 112, -4, 36, deep=50)
S.doors(20, 96, 2)
S.koi = {"red": (18.4, 24.3, 18.0), "blue": (75.6, 24.0, 17.6)}                    # the two giant carps, at the depth 36: middle, foot, height. From the cabin one sees one of them on each side of it
LOW = -14.0                                                                 # as far down as any camera sees


# ================================================================== the yard over there, row behind row
# what is drawn by hand there: (row, x of the stack, tier): colour, what kind of home, who lives there or the painted word
HOMES = {(0, 24, 5): ("f_petrol", 0, "table"), (0, 24, 4): ("f_blue", None, ""), (0, 24, 3): ("f_wine", 2, ""), (0, 57.5, 5): ("f_ochre", None, ""), (0, 57.5, 4): ("f_petrol", 0, "curtain"),
         (0, 57.5, 3): ("f_grey", 2, ""), (0, 74, 5): ("f_grey", 0, "sill"), (0, 74, 4): ("f_wine", None, "HOSHI"),
         (0, 24, 1): ("f_blue", 1, ""), (0, 41.5, 1): ("f_petrol", 0, "plant"), (0, 57.5, 1): ("f_blue", 2, "")}


def yard():
    """Every row: depth, how many tiers from place to place, how thick the haze is on its roofs and at its foot."""
    r = random.Random(5)
    for i, (a, b, fog) in enumerate(((2.9, 9, 0.02), (9, 16, 0.10), (16, 25, 0.22), (25, 37, 0.36), (37, 52, 0.50), (52, 76, 0.62))):
        with S.part(f"ground of the yard {i}", fog=fog, line=0, cast=0) as p:
            p.poly([(24.5 if a < 25 else -70, a, 0), (180, a, 0), (180, b, 0), (24.5 if a < 25 else -70, b, 0)], T + "f_lane")
    rows = (
        (13.0, 0.05, 0.20, [(-26, 3), (-9.5, 3), (7, 3), (24, 6), (41.5, 2), (57.5, 6), (74, 6), (90.5, 6), (107, 7)]),
        (26.0, 0.16, 0.36, [(-34, 4), (-17, 3), (0, 3), (15.5, 4), (36, 2), (54.5, 3), (73, 5), (87, 4), (104, 6), (121, 5)]),
        (41.0, 0.28, 0.50, [(-52, 5), (-35, 4), (-18, 4), (-1, 5), (19, 4), (38.5, 3), (56, 4), (73, 5), (90, 6), (107, 5), (127, 6), (144, 5)]),
        (57.0, 0.42, 0.62, [(-66 + 17 * i, (5, 5, 6, 4, 5, 5, 6, 5, 4, 6, 5, 6, 5, 5, 6)[i]) for i in range(15)]))
    said = []
    for k, (y, a, b, stacks) in enumerate(rows):
        m = Mist(S, f"yard row {k}", 24.0, 0.0, a, b, steps=6, soft=0.9, lamps=0.4, line=0.8 - 0.1 * k, ink=T + "f_deep")
        for x, n in stacks:
            for t in range(n):
                hue = r.choice(("f_blue", "f_deep", "f_petrol", "f_grey", "f_blue", "f_deep", "f_petrol", "f_wine", "f_ochre"))
                short = r.random() < 0.25
                win = r.choice((0, 0, 0, 1, 2)) if k < 2 else r.choice((0, 0, 0, 0, 2))
                for u, v in (((0, 7.95), (8.05, 16)) if short else ((0, 16),)):
                    home = HOMES.get((k, x, t))
                    if home:
                        hue, short, win = home[0], False, 0
                    if home and u == 0:
                        far_container(m, r, x, x + 16, y, y + 4, 4.0 * t, home[0], top=t == n - 1, line=0.8, pitch=0.8)
                        if home[1] is not None:
                            lived(m, r, x, x + 16, y, 4.0 * t, *home)
                        elif home[2]:
                            said.append((home[2], x + 0.9, y - 0.06, 4.0 * t + 1.35, a + (b - a) * (1 - t / 6)))
                    if home:
                        continue
                    far_container(m, r, x + u, x + v, y, y + 4, 4.0 * t, hue, windows=win, top=t == n - 1, line=0.8, pitch=1.0 if k < 2 else 1.6)
                    if short:
                        hue = r.choice(("f_blue", "f_grey", "f_petrol")); win = 0
        m.done()
    for text, x, y, z, fog in said:                                         # each word is a part of its own, so that it stays readable in the turned room
        with S.part(f"painted word {text}", fog=round(fog, 3), line=0, sun=0, cast=0, reads=1) as p:
            word(lambda L: p.mark(L, y, T + "f_white"), text, x, z, 1.25)
    m = Mist(S, "cranes over there", 60.0, 0.0, 0.22, 0.50, steps=6, lamps=0.25, line=0.6, ink=T + "f_deep")
    for i, x in enumerate((-52, -23, 6, 35, 64, 93, 122, 151)):                      # a row of them along the water, their arms raised: no ship lies there tonight
        far_crane(m, x, 66 + (i % 2), 0, 0.74, 1, up=i not in (1, 5))
    m.done()
    S.mist(76, 14, 62, T + "haze_b", 0.90, seed=4, cut=0.12); S.mist(46, -2, 26, T + "haze", 0.30, seed=9, cut=0.3)
    for i, (x, y, z, wall, fog) in enumerate(((34.0, 22, 9.6, 26, 0.12), (45.2, 36, 9.4, 41, 0.22), (53.4, 23, 10.4, 41, 0.12), (58.0, 36, 9.2, 41, 0.22), (13.0, 23, 13.0, 26, 0.12), (78.0, 21, 11.0, 26, 0.12), (-6, 36, 12, 41, 0.22), (94, 23, 12, 26, 0.12))):
        lane_lamp(S, f"lamp in a lane {i}", x, y, z, wall, fog)
    for i, (x, y, top, fog) in enumerate(((0, 24, 33, 0.18), (40.0, 45, 34, 0.30), (89.5, 24, 34, 0.18), (110, 36, 38, 0.30), (-22, 36, 36, 0.30))):
        mast(S, f"mast with floodlights {i}", x, y, 0, top, fog)


# ================================================================== the crane we walk on
def crane():
    with S.part("pier the beam ends on") as p:                              # it stands behind the wall between two places, only its right side shows
        p.box(-9, 3.9, F + 0.2, 7.0, LOW, 19.0, H + "pier"); p.box(-9, 4.1, F, 3.6, 17.6, 19.0, H + "pier_b")
        for z in range(-12, 17, 4):
            p.wire([(3.91, F + 0.2, z), (3.91, 3.4, z)], 0.5)
    line = S.floor(-9, 70, top=4)
    with S.part("beam of the crane, floor", floor=1) as p:
        p.ground([q for q in line if q[0] <= 16.001 and q[1] < 20.5], F, 2.3, deep=0.35, top=T + "deck", side=T + "crane", lip=H + "lip", bevel=0.05)
        p.ground([(16, 20.0), (16, 21), (22, 21), (22, 20.0)][1:3], F, 2.3, deep=1.0, top=T + "deck", side=T + "plate", lip=H + "lip", bevel=0.05, ends="ab")
        p.ground([q for q in line if q[0] >= 21.999 and q[1] <= 21.001 and not (q[0] < 22.001 and q[1] > 20.5)], F, 2.3, deep=0.35, top=T + "deck", ramp=T + "deck", side=T + "crane", lip=H + "lip", bevel=0.05, ends="b", rim=T + "crane_b")
    h = lambda x: 21.0 if 39 <= x <= 54 else 20 + (x - 36) / 3 if 36 < x < 39 else 20 + (57 - x) / 3 if 54 < x < 57 else 20.0
    with S.part("beam of the crane, girder in front") as p:                 # a box of steel plate; it swells under the cabin
        L = [(-9, 18.9), (33, 18.9), (38, 19.3), (55, 19.3), (60, 18.9), (69.5, 18.9), (69.98, 19.4)]
        U = [(69.98, 19.66), (57, 19.66), (54, 20.66), (39, 20.66), (36, 19.66), (-9, 19.66)]
        p.extrude([L + U], "xz", F + 0.05, F + 0.5, T + "crane", side=T + "crane_low")
        low = lambda x: 18.9 if x < 33 or x > 60 else 19.3 if 38 <= x <= 55 else 18.9 + 0.4 * ((x - 33) / 5 if x < 38 else (60 - x) / 5)
        y = F + 0.05
        for x0, x1 in ((33, 38), (38, 55), (55, 60)):                       # the lower flange, a little darker
            p.poly([(x0, y - 0.008, low(x0)), (x1, y - 0.008, low(x1)), (x1, y - 0.008, low(x1) + 0.16), (x0, y - 0.008, low(x0) + 0.16)], T + "crane_low")
        p.mark(rect(-9, 33, 18.9, 19.06), y, T + "crane_low"); p.mark(rect(60, 69.5, 18.9, 19.06), y, T + "crane_low")
        for x in list(range(-6, 34, 5)) + [36, 39, 43.6, 49.2, 54, 57, 62]:
            p.wire([(x, y - 0.012, low(x) + 0.17), (x, y - 0.012, h(x) - 0.36)], 0.5)
        for x in (39, 54):                                                  # splice plates
            p.box(x - 0.42, x + 0.42, y - 0.06, y, 19.55, 20.55, T + "crane_b", skip="k"); p.bolts([(x + u, z) for u in (-0.28, 0.28) for z in (19.68, 19.92, 20.18, 20.42)], y - 0.06, r=0.045, w=0.5)
        r = random.Random(17)
        for x in [r.uniform(-4, 69) for _ in range(46)]:
            p.drip(x, h(x) - 0.36, y - 0.004, r.uniform(0.15, 0.7), T + "crane_stain", r.uniform(0.015, 0.05))
    with S.part("paint on the beam of the crane", cast=0) as p:
        y = F + 0.045
        for x0, x1, n in ((39.7, 41.9, 5), (51.3, 53.4, 5), (67.2, 69.4, 5)):
            z = 20.36 if x0 < 60 else 19.36
            p.stripes(x0, x1, z, z + 0.26, y, T + "crane_paint", n, 0.9)
        p.mark(rect(43.9, 48.95, 20.42, 20.52), y, T + "crane_paint")
    with S.part("number of the crane", cast=0, reads=1) as p:
        stencil(p, "07", 44.6, 19.62, 0.64, F + 0.045, T + "crane_pale")
    with S.part("beam of the crane, girder behind") as p:
        p.box(-9, 69.8, 2.35, 2.95, 18.9, 20.0, T + "crane_low")
    with S.part("cable under the beam") as p:                               # the cable the trolley pulls along, in loops
        for a, b in ((23.0, 35.6), (57.6, 69.2)):
            n = round((b - a) / 1.4)
            for i in range(n):
                x0, x1 = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
                p.tube([(x0 + (x1 - x0) * t, F + 0.75, 18.78 - 2.6 * t * (1 - t)) for t in [k / 6 for k in range(7)]], 0.05, T + "dark", 5, caps=False); p.box(x0 - 0.08, x0 + 0.08, F + 0.65, F + 0.85, 18.74, 18.95, T + "plate")
    with S.part("beam of the crane, cross ties") as p:
        for x in range(2, 70, 4):
            p.box(x - 0.15, x + 0.15, F + 0.5, 2.35, 19.0, 19.5, T + "crane_low", skip="fk")
    with S.part("light on the wet beam", floor=1, line=0, sun=0, cast=0) as p:      # the steel shows in torn columns what stands behind and over it
        r = random.Random(44)
        for x, w, row in ((8.0, 0.34, "on_warm"), (13.2, 0.5, "on_red"), (25.6, 0.42, "on_red"), (28.4, 0.8, "on_red"), (31.0, 0.36, "on_red"), (34.2, 0.24, "on_warm"), (59.2, 0.34, "on_warm"), (61.05, 0.62, "on_warm"), (61.05, 0.3, "on_hot"), (63.3, 0.5, "on_warm"), (65.6, 0.7, "on_blue"), (67.6, 0.34, "on_blue")):
            torn(p, r, x, w, 20.012, T + row, n=15, gaps=0.14)
    with S.part("railing of the beam", floor=1, clean=1) as p:
        p.railing(5.2, 15.4, 2.15, 20, T + "rail", h=1.25, step=2.55); p.railing(22.8, 35.6, 2.15, 20, T + "rail", h=1.25, step=2.56)
        p.railing(57.4, 69.7, 2.15, 20, T + "rail", h=1.25, step=2.46)
    with S.part("legs of the crane") as p:                                  # one pair on the quay beside the ship, one in the lane
        for x in (37.0, 63.3):
            for y in (3.3, 9.5):
                p.box(x - 0.8, x + 0.8, y, y + 1.5, 1.6, 18.9 if y < 5 else 19.2, T + "crane_low", skip="tb")
                p.box(x - 1.7, x + 1.7, y - 0.1, y + 1.6, 0.7, 1.7, T + "crane_low")
                for q in (-1.1, 0, 1.1):
                    p.cyl((x + q, y + 0.2, 0.42), (x + q, y + 1.3, 0.42), 0.4, T + "dark", 14)
        p.box(36.2, 64.1, 3.5, 4.6, 17.6, 18.9, T + "crane_low")
    with S.part("trolley") as p:                                            # it runs on the beam; the hook hangs from it
        p.box(16.3, 21.7, 2.4, 4.4, 20.0, 21.0, T + "plate"); p.box(16.9, 21.1, 2.6, 4.2, 21.0, 22.9, T + "plate_b"); p.box(17.3, 20.7, 2.5, 2.6, 21.3, 22.5, T + "plate")
        for x in (16.9, 18.9, 21.1):
            p.cyl((x, 2.3, 20.2), (x, 2.4, 20.2), 0.36, T + "dark", 14)
        for x in (17.4, 19.0, 20.6):
            p.wire([(x, 2.49, 21.35), (x, 2.49, 22.45)], 0.5)
    with S.part("machine house") as p:                                      # the winches of the crane, a low box behind the walkway
        p.box(60.0, 68.6, 3.1, 7.0, 20.0, 23.0, T + "crane"); p.box(59.7, 68.9, 2.9, 7.2, 23.0, 23.24, T + "crane_b", top=T + "top")
        for x in (62.1, 64.3, 66.5):
            p.wire([(x, 3.09, 20.05), (x, 3.09, 22.95)], 0.5)
        for i in range(6):
            p.box(64.55, 66.25, 3.02, 3.1, 20.75 + 0.3 * i, 20.90 + 0.3 * i, T + "dark", skip="k")
        p.mark(rect(60.4, 61.7, 20.05, 22.5), 3.1, T + "crane_low"); p.wire([(60.4, 3.07, 20.05), (60.4, 3.07, 22.5), (61.7, 3.07, 22.5), (61.7, 3.07, 20.05)], 0.6)
        p.mark(rect(60.4, 68.2, 22.62, 22.76), 3.1, T + "crane_paint")
        p.cyl((63.0, 5, 23.24), (63.0, 5, 23.9), 0.28, T + "plate", 14); p.box(65.0, 67.6, 3.9, 5.8, 23.24, 23.9, T + "crane_b", top=T + "top")
    with S.part("lamp at the machine house", line=0.6, sun=0, cast=0) as p:
        p.box(60.75, 61.35, 2.86, 3.08, 22.52, 22.62, T + "c_lamp", skip="k"); p.mark(rect(62.5, 63.9, 21.2, 22.2), 3.09, T + "c_shape"); p.mark(rect(62.6, 63.8, 21.3, 22.1), 3.085, T + "c_warm"); p.mark(rect(62.6, 63.8, 21.3, 21.62), 3.08, T + "c_dim")


def on_the_beam():
    """What stands on the crane and who sits on the roofs over there."""
    with S.part("things at the back end of the beam", line=0.9) as p:
        p.box(6.6, 8.5, 1.35, 2.0, 20.0, 20.95, T + "petrol"); p.box(6.55, 8.55, 1.30, 2.05, 20.95, 21.05, T + "petrol_p"); p.stripes(6.7, 8.2, 20.12, 20.34, 1.35, T + "crane_paint", 5, 0.8)
        p.wire([(7.55, 1.34, 20.02), (7.55, 1.34, 20.94)], 0.6); p.box(7.35, 7.46, 1.28, 1.35, 20.5, 20.66, T + "tin"); p.box(7.64, 7.75, 1.28, 1.35, 20.5, 20.66, T + "tin")
        p.lathe(9.25, 1.7, [(0.20, 20.0), (0.25, 20.45)], T + "tin", 11); p.tube(bend([(9.03, 1.7, 20.42), (9.05, 1.7, 20.80), (9.45, 1.7, 20.80), (9.47, 1.7, 20.42)], 0.12, 3), 0.018, T + "rail", 5)
        for i in range(3):                                                  # a coil of rope over the railing
            p.tube([(12.35 + 0.07 * i + 0.34 * math.cos(a) , 2.02 - 0.04 * i, 20.85 + 0.46 * math.sin(a)) for a in [math.tau * k / 14 for k in range(15)]], 0.045, T + "bamboo", 5, caps=False)
        p.box(14.05, 14.15, 1.95, 2.05, 20.0, 23.4, T + "rail", skip="b"); p.box(13.2, 14.15, 1.96, 2.04, 23.32, 23.42, T + "rail"); p.box(13.1, 13.8, 1.85, 2.15, 23.2, 23.34, T + "plate_b")
    with S.part("lamp at the back end of the beam", line=0, sun=0, cast=0) as p:
        p.box(13.16, 13.74, 1.88, 2.12, 23.12, 23.2, T + "c_lamp", skip="t")
    S.shine(13.45, 1.9, 23.0, 1.5, T + "glow", 0.8)
    with S.part("details of the trolley", line=0.8) as p:                    # drums with the rope of the hook, a lamp, a shutter
        for x in (17.0, 19.3):
            p.cyl((x, 3.3, 23.35), (x + 1.7, 3.3, 23.35), 0.48, T + "rust", 14)
            for u in (x - 0.1, x + 1.7):
                p.cyl((u, 3.3, 23.35), (u + 0.1, 3.3, 23.35), 0.66, T + "plate_b", 14)
            for i in range(1, 8):
                u = x + 1.7 * i / 8; p.wire([(u, 3.3 - 0.485 * math.cos(math.radians(a)), 23.35 + 0.485 * math.sin(math.radians(a))) for a in range(-20, 100, 24)], 0.4)
        for i in range(7):
            p.box(17.5, 18.75, 2.42, 2.5, 21.42 + 0.145 * i, 21.50 + 0.145 * i, T + "dark", skip="k")
        p.stripes(16.5, 21.3, 20.72, 20.94, 2.4, T + "crane_paint", 12, 0.8)
        y = F - 0.012                                                       # the edge she steps up to is painted, so that one sees the step
        p.mark(rect(16.2, 21.8, 20.50, 20.60), y, T + "crane_paint")
        for a, b in ((16.25, 17.15), (20.85, 21.75)):
            p.stripes(a, b, 20.10, 20.36, y, T + "crane_paint", 2, 0.9)
        for x in (17.6, 20.4):
            p.wire([(x, y, 20.04), (x, y, 20.48)], 0.5); p.bolts([(x + u, z) for u in (-0.16, 0.16) for z in (20.16, 20.36)], y, r=0.035, w=0.5)
    with S.part("window of the trolley", line=0.6, sun=0, cast=0, clean=1) as p:       # the one on shift, with a mug
        window(p, 19.2, 21.5, 1.25, 0.95, 2.5, random.Random(1), 0, 0.0, ("shift", 0.34, 0.84, 1), "c_warm", True, False)
    with S.part("lamp of the trolley", line=0.6, sun=0, cast=0) as p:          # in a housing on a short arm, over the door of the machine
        p.box(18.0, 18.06, 2.22, 2.5, 22.68, 22.74, T + "plate_b"); p.box(17.62, 18.44, 2.10, 2.42, 22.54, 22.68, T + "dark"); p.box(17.68, 18.38, 2.14, 2.38, 22.46, 22.54, T + "c_lamp", skip="t")
    with S.part("things before the cabin", line=0.9) as p:
        crate(p, 32.2, 33.3, 1.35, 2.0, 20.0, 20.62, T + "petrol", 2); p.lathe(34.0, 1.75, [(0.18, 20.0), (0.18, 20.72), (0.11, 20.84), (0.06, 20.86), (0.06, 20.96)], T + "koi_red", 11)
        tins(p, 24.3, 1.75, 20.0, random.Random(8), 3, 0.55)
    with S.part("end of the beam", line=0.9) as p:                           # a buffer and a red lamp: here it ends
        p.box(69.1, 69.66, 1.55, 2.2, 20.0, 21.0, T + "plate", skip="b"); p.stripes(69.14, 69.5, 20.25, 20.75, 1.55, T + "crane_paint", 2, 0.35); p.box(69.66, 69.84, 1.70, 2.05, 20.35, 20.72, T + "rail"); p.box(69.84, 70.0, 1.55, 2.2, 20.2, 20.86, T + "dark")
        p.box(69.55, 69.65, 1.85, 1.95, 21.0, 22.3, T + "rail", skip="b")
    with S.part("spare hook of the crane", line=0.9) as p:                   # it hangs in the dark nearer to us than she runs: falling into the hold she passes behind it
        x, y = 12.6, -4.2
        p.box(x - 0.35, x + 0.35, y - 0.3, F, 18.35, 18.9, T + "dark")
        for u in (-0.20, 0.20):
            p.cyl((x + u, y, 6.35), (x + u, y, 18.4), 0.032, T + "dark", 5)
        p.extrude([rounded(x - 0.42, x + 0.42, 5.35, 6.4, 0.22, 3)], "xz", y - 0.2, y + 0.2, T + "dark"); p.box(x - 0.1, x + 0.1, y - 0.1, y + 0.1, 4.95, 5.4, T + "dark")
        p.tube(bend([(x, y, 5.0), (x, y, 4.72), (x + 0.30, y, 4.55), (x + 0.30, y, 4.16), (x, y, 4.0), (x - 0.30, y, 4.16), (x - 0.30, y, 4.38)], 0.12, 3), 0.075, T + "dark", 7)
        p.stripes(x - 0.3, x + 0.3, 5.72, 5.98, y - 0.205, T + "ochre", 3, 0.6)
    with S.part("red lamp at the end of the beam", line=0.5, sun=0, cast=0) as p:
        p.lathe(69.6, 1.9, [(0.10, 22.3), (0.13, 22.38), (0.13, 22.56), (0.05, 22.64)], T + "c_red", 9)
    S.shine(69.6, 1.8, 22.48, 0.9, T + "on_red", 0.5)
    with S.part("lamps along the flat rack", line=0.8) as p:
        for x in (63.4, 67.0, 70.6, 73.6):
            z = 12 + (x - 62) / 3; p.box(x - 0.05, x + 0.05, B - 0.42, B - 0.32, z - 0.1, z + 1.25, T + "rail", skip="b"); p.box(x - 0.17, x + 0.17, B - 0.50, B - 0.24, z + 1.25, z + 1.33, T + "plate_b")
    with S.part("light along the flat rack", floor=1, line=0, sun=0, cast=0) as p:
        for x in (63.4, 67.0, 70.6, 73.6):
            z = 12 + (x - 62) / 3; p.box(x - 0.11, x + 0.11, B - 0.47, B - 0.27, z + 1.06, z + 1.25, T + "c_lamp", skip="t")
            if x < 73:
                at = lambda u, y: (x + u, y, 12.012 + (x + u - 62) / 3); p.poly([at(-1.0, 0.4), at(-0.55, -0.5), at(0.55, -0.5), at(1.0, 0.4), at(0.75, B - 0.45), at(-0.75, B - 0.45)], T + "glow"); p.poly([at(-0.55, 0.8), at(-0.3, 0.1), at(0.3, 0.1), at(0.55, 0.8), at(0.42, B - 0.5), at(-0.42, B - 0.5)], T + "glow")
    with S.part("lamp on the half-height container", line=0.7, sun=0, cast=0) as p:
        p.box(77.55, 77.65, 2.0, 2.1, 18.0, 20.3, T + "rail", skip="b"); p.box(76.9, 77.65, 2.0, 2.1, 20.22, 20.32, T + "rail"); p.box(76.75, 77.25, 1.9, 2.2, 20.08, 20.22, T + "plate_b"); p.box(76.8, 77.2, 1.92, 2.18, 20.0, 20.08, T + "c_lamp", skip="t")
    S.shine(77.0, 1.9, 19.9, 1.3, T + "glow", 0.7)
    with S.part("light on the half-height container", floor=1, line=0, sun=0, cast=0) as p:
        r = random.Random(5)
        for x, w, row in ((76.9, 0.6, "on_warm"), (76.9, 0.3, "on_hot"), (75.1, 0.3, "on_blue")):
            torn(p, r, x, w, 18.012, T + row, n=14, gaps=0.14)
    # somebody stands on the roof over there under an umbrella and looks at the carp
    c, y, z = 60.3, 13.5, 23.92
    with S.part("hatch on a roof over there", fog=0.04, line=0.6, cast=0, clean=1) as p:
        p.box(c + 2.3, c + 4.0, 14.2, 15.6, z, z + 0.62, T + "f_steel_b", top=T + "f_top"); p.box(c + 2.2, c + 4.1, 14.1, 15.7, z + 0.62, z + 0.72, T + "f_steel", top=T + "f_top")
        p.box(c + 5.1, c + 5.7, 14.0, 14.5, z, z + 1.25, T + "f_steel_b", top=T + "f_top"); p.lathe(c + 5.4, 14.25, [(0.40, z + 1.25), (0.10, z + 1.52)], T + "f_steel", 10)
    with S.part("under an umbrella on a roof over there", fog=0.02, line=0, sun=0, cast=0, clean=1) as p:
        painted(p, "watcher", lambda u, v: (c + 3.1 * u, z + 3.1 * v), y, ("f_coat", "f_umb_b", "f_umb", "f_coat_b", "f_skin", "f_line"), ("whole", "umb_b", "umb", "mid", "light", "line"), 0.012)
    with S.part("post of the lamp on a roof over there", fog=0.03, line=0.5, cast=0, clean=1) as p:
        x = c - 1.95
        p.box(x - 0.05, x + 0.05, y + 0.1, y + 0.2, z, z + 2.1, T + "f_steel"); p.box(x - 0.16, x + 0.16, y, y + 0.3, z, z + 0.10, T + "f_steel"); p.box(x - 0.20, x + 0.20, y, y + 0.3, z + 2.08, z + 2.15, T + "f_steel"); p.box(x - 0.24, x + 0.24, y, y + 0.3, z + 2.52, z + 2.60, T + "f_steel"); p.extrude([[(x - 0.18, z + 2.60), (x + 0.18, z + 2.60), (x + 0.05, z + 2.72), (x - 0.05, z + 2.72)]], "xz", y + 0.02, y + 0.28, T + "f_steel")
    with S.part("lamp on a roof over there", fog=0.0, line=0, sun=0, cast=0, clean=1) as p:
        p.mark(rect(x - 0.15, x + 0.15, z + 2.15, z + 2.52), y, T + "f_lamp")
    S.shine(x, y - 0.1, z + 2.33, 1.7, T + "glow", 0.7)


# ================================================================== the turn at the right, and the stack that carries it
def right_stack():
    r = random.Random(3)
    for i, (z, hue) in enumerate(((8, "petrol"), (12, "grey"), (16, "blue"), (20, "wine"), (24, "petrol"))):
        x0 = 74 if z < 16 else 78
        container(S, f"right stack {i}", x0, x0 + 16 if z >= 16 else 78 + 12, z, hue, doors="l" if z >= 16 else "", cast=1)
        container(S, f"right stack {i}, next one", (x0 + 16 if z >= 16 else 90), 108, z, r.choice(("blue", "grey", "petrol")))
    with S.part("painted word on the right stack", reads=1, cast=0, line=0) as p:
        stencil(p, "PACIFIC", 78.95, 17.5, 1.0, F + 0.05, T + "white_low")
    with S.part("windows in the right stack", sun=0, cast=0, line=0.8) as p:   # nobody at home: a curtain, a lamp, a plant
        q = random.Random(15); y = F + 0.06
        window(p, 80.6, 21.3, 2.4, 1.5, y, q, (0.5,)); drape(p, 82.25, 83.0, 21.3, 22.8, y - 0.08); pot_plant(p, 81.15, 21.3, 0.95, y - 0.05, 7); room_lamp(p, 82.0, 22.8, 0.20, y - 0.05)
        window(p, 85.6, 21.3, 1.3, 1.5, y, q, 0, 0.5)
    with S.part("plants in the right stack", line=0.6) as p:
        tins(p, 80.8, F - 0.08, 21.19, random.Random(3), 2, 0.5)
    with S.part("half-height container on the turn", floor=1) as p:
        p.ground([(74, 18), (78, 18)], F, B, deep=0.3, top=T + "top", side=T + "ochre", lip=H + "lip", bevel=0.05, ends="a", rim=T + "ochre_p")
        p.box(74.04, 78, F + 0.08, B, 16.02, 17.7, T + "ochre", skip="t"); ribs(p, 74.3, 77.9, 16.25, 17.6, F + 0.08, T + "ochre_r")
        casting(p, 74.2, 17.55, F + 0.06); casting(p, 74.2, 16.18, F + 0.06)
    line = [(62, 12), (74, 16)]
    with S.part("flat rack that leans on the stack", floor=1) as p:
        p.ground(line, F, B - 0.2, deep=0.34, top=T + "timber", ramp=T + "timber", side=T + "plate_b", lip=H + "lip", bevel=0.05)
    with S.part("frame of the flat rack") as p:
        p.extrude([[(62.3, 11.76), (74, 15.66), (74, 15.05), (64.2, 11.78)]], "xz", F + 0.05, F + 0.35, T + "ochre", side=T + "plate")
        p.extrude([[(62.3, 11.76), (74, 15.66), (74, 15.05), (64.2, 11.78)]], "xz", B - 0.6, B - 0.3, T + "plate", side=T + "plate")
    with S.part("boards of the flat rack", floor=1, cast=0) as p:
        for i in range(1, 24):
            x = 62 + 0.5 * i; z = 12 + (x - 62) / 3 + 0.006
            p.wire([(x, F + 0.06, z), (x, B - 0.25, z)], 0.35)
        p.poly([(62, B - 0.3, 11.9), (62.01, B - 0.3, 11.9), (62, B - 0.3, 11.91)], T + "timber")


def lights():
    S.hologram("carp of light, coral", "stacks_koi_a", S.koi["red"][0], 36, *S.koi["red"][1:], "coral")
    S.hologram("carp of light, cyan", "stacks_koi_b", S.koi["blue"][0], 36, *S.koi["blue"][1:], "cyan")
    S.hologram("carp in the lane", "stacks_koi_a_small", 68.0, 10.5, 1.2, 9.0, "coral", rings=False)


yard()
crane()
on_the_beam()
stacks_cabin.build(S)
right_stack()
stacks_village.build(S)
stacks_hold.build(S)
stacks_home.build(S)
lights()
S.save()
