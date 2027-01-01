"""The ship beside the quay, cut open lengthwise: its hold with the containers stowed in it (-2), the container on the hook of the crane, the deck (2), the
gangway. One falls into it from the street at 12, past the lamps on the guides."""
import math
import random

from place_kit import bend, circle, rect, rounded
from harbour_parts import Mist
from harbour_quay import train_sign
from stacks_parts import B, F, H, T, casting, container, far_container, lit_edge, lit_line, mast, ribs, stencil, torn, word
from stacks_people import folk
from stacks_things import bulbs, clip, cone, crate, paper_lantern, pipe_line, steps, strip_lamp, tins

LOW = -14.0
SEA = -0.62                                                                 # the water of the harbour basin: beside the ship and before the quay
BACK = 4.6                                                                  # so deep stand the ends of the containers at the back of the hold


def build(S):
    floor(S)
    stow(S)
    guides(S)
    corner(S)
    house(S)
    hull(S)
    lift(S)


def floor(S):
    with S.part("floor of the hold", floor=1) as p:
        p.ground([(3.9, -2), (22, -2)], F, B, deep=0.2, top=T + "top", side=T + "plate", lip=H + "lip", bevel=0.05)
        p.ground([(22, 0), (25, 0)], F, B, deep=0.2, top=T + "top", side=T + "plate", lip=H + "lip", bevel=0.05, ends="a", rim=T + "plate_b")
        p.ground([(25, 2), (30, 2), (36, 0)], F, B, deep=0.3, top=T + "deck", ramp=T + "timber", side=T + "plate_b", lip=H + "lip", bevel=0.05, ends="a", rim=T + "plate_b")
    with S.part("gap behind the containers in the hold", line=0, cast=0) as p:
        p.poly([(3.9, B, -2.4), (25, B, -2.4), (25, BACK + 0.4, -2.4), (3.9, BACK + 0.4, -2.4)], T + "black")
    for i, (x0, x1, z, hue) in enumerate(((4, 20, -6, "blue"), (20, 25, -6, "petrol"), (4, 12, -10, "wine"), (12, 25, -10, "grey"))):
        container(S, f"stowed in the hold {i}", x0, x1, z, hue, lid="tlr")
    container(S, "step in the hold", 22, 25, -2, "ochre", high=1.86, lid=False)
    with S.part("number on what is stowed", reads=1, cast=0, line=0) as p:
        stencil(p, "3302", 5.0, -3.6, 0.9, F + 0.05, T + "white_low"); stencil(p, "08", 17.2, -3.6, 0.9, F + 0.05, T + "white_low")
    with S.part("light on the floor of the hold", floor=1, line=0, sun=0, cast=0) as p:
        r = random.Random(61)
        for x, w, row in ((7.2, 0.62, "on_warm"), (7.2, 0.3, "on_hot"), (10.2, 0.34, "edge_pale"), (14.6, 0.66, "edge_pale"), (16.6, 0.34, "on_warm"), (23.4, 0.3, "on_warm")):
            torn(p, r, x, w, -1.988 if x < 22 else 0.012, T + row, n=14, gaps=0.2)


def face(p, x0, x1, z0, z1, y, hue, r, lit=None):
    """The end of a container with its two doors, as the cranes stow them: four bars, their handles, hinges, a plate with a number."""
    a, b = x0 + 0.06, x1 - 0.06
    p.box(a, b, y, y + 0.3, z0 + 0.04, z1 - 0.04, T + hue, skip="kb")
    m = (a + b) / 2
    for u, v in ((a + 0.20, m - 0.04), (m + 0.04, b - 0.20)):
        p.mark(rect(u, v, z0 + 0.34, z1 - 0.32), y, T + hue + "_p")
        for i in range(4):
            z = z0 + 0.62 + (z1 - z0 - 1.1) * i / 3; p.mark(rect(u + 0.06, v - 0.06, z, z + 0.16), y - 0.004, T + hue + "_r")
        for k in (0.24, 0.72):
            x = u + (v - u) * k
            p.box(x - 0.045, x + 0.045, y - 0.13, y - 0.05, z0 + 0.2, z1 - 0.2, T + "rail", skip="ktb")
            z = z0 + (z1 - z0) * 0.40; w = 0.42 if k < 0.5 else -0.42
            p.box(min(x, x + w), max(x, x + w), y - 0.16, y - 0.10, z, z + 0.08, T + "tin", skip="k")
    p.wire([(m, y - 0.012, z0 + 0.34), (m, y - 0.012, z1 - 0.32)], 0.8)
    for x in (a + 0.17, b - 0.17):
        for z in (z0 + 0.18, z1 - 0.18):
            casting(p, x, z, y - 0.02)
    p.mark(rect(b - 1.28, b - 0.5, z1 - 0.95, z1 - 0.62), y - 0.012, T + "white_low")


BAYS = (6.0, 10.2, 14.4, 18.6, 22.8)
END = 12.6                                                                  # so far back the containers in the hold reach; at 13 begins the yard behind the ship


def stow(S):
    r = random.Random(4)
    tiers = ((0, -2.0, 2.2, ("blue", "wine", "petrol", "grey", "blue")), (1, 2.2, 6.3, ("grey", "petrol", "blue", None, None)), (2, 6.3, 10.4, ("petrol", "blue", None, None, None)))
    for k, z0, z1, hues in tiers:
        with S.part(f"ends of the containers in the hold {k}", line=0.75) as p:
            for i, hue in enumerate(hues):
                x0 = 1.8 + 4.2 * i
                if hue:
                    face(p, max(x0, 1.8), x0 + 4.2, z0, z1 - 0.1, BACK, hue, r)
        last = max(i for i, hue in enumerate(hues) if hue)
        with S.part(f"bodies of the containers in the hold {k}", line=0.75, cast=0) as p:     # one sees past the front of the last one of each tier, along its side
            for i, hue in enumerate(hues):
                x0, x1 = 1.8 + 4.2 * i + 0.06, 1.8 + 4.2 * i + 4.14
                if not hue:
                    continue
                free = not (k < 2 and tiers[k + 1][3][i])
                p.box(x0, x1, BACK + 0.3, END, z0 + 0.04, z1 - 0.14, T + hue, skip="fkb" + ("" if free else "t") + ("" if i == last else "r") + ("" if i == 0 else "l"), top=T + "top")
                if i == last:
                    for y in [BACK + 0.9 + 0.62 * j for j in range(int((END - BACK - 1.2) / 0.62) + 1)]:          # the hollows of its corrugated side
                        p.poly([(x1 + 0.012, y, z0 + 0.34), (x1 + 0.012, y + 0.24, z0 + 0.34), (x1 + 0.012, y + 0.24, z1 - 0.44), (x1 + 0.012, y, z1 - 0.44)], T + hue + "_r")
                    for u, v in ((z0 + 0.04, z0 + 0.24), (z1 - 0.36, z1 - 0.14)):
                        p.box(x1, x1 + 0.05, BACK + 0.3, END, u, v, T + hue, skip="lkf")
                    for y in (BACK + 0.3, END - 0.28):
                        p.box(x1, x1 + 0.05, y, y + 0.28, z0 + 0.24, z1 - 0.36, T + hue, skip="ltb")
    with S.part("behind the step of the hold") as p:
        p.box(22.9, 25.0, BACK - 0.3, BACK + 0.4, -2.4, 1.72, T + "plate"); p.box(3.9, 25.0, BACK + 0.35, BACK + 0.45, LOW, -2.0, T + "black", skip="b")


def guides(S):
    """The rails the containers glide down in. On each of them hang lamps, one below the other: one falls past them."""
    with S.part("guides of the hold") as p:
        for i, x in enumerate(BAYS):
            top = (12.4, 12.4, 8.4, 4.2, 2.3)[i]; y = BACK - 0.42
            p.box(x - 0.10, x + 0.10, y, BACK, -2.4, top, T + "crane_low", skip="bk"); p.box(x - 0.30, x + 0.30, y - 0.1, y, -2.4, top, T + "crane_b", skip="bk")
            p.extrude([[(x - 0.30, top), (x + 0.30, top), (x + 0.62, top + 0.7), (x + 0.42, top + 0.7), (x, top + 0.12), (x - 0.42, top + 0.7), (x - 0.62, top + 0.7)]], "xz", y - 0.1, y, T + "crane_b")
            z = -1.2
            while z < top - 0.4:
                p.mark(rect(x - 0.05, x + 0.05, z, z + 0.16), y - 0.1, T + "dark"); z += 0.9
    lamps = [(6.0, 9.6), (10.2, 7.6), (6.0, 5.4), (14.4, 6.2), (10.2, 3.2), (14.4, 1.9), (18.6, 3.1)]
    with S.part("lamps on the guides", line=0.6, sun=0, cast=0) as p:
        for x, z in lamps:
            p.box(x - 0.16, x + 0.16, BACK - 0.74, BACK - 0.5, z - 0.55, z + 0.55, T + "rail", skip="k"); p.mark(rect(x - 0.095, x + 0.095, z - 0.46, z + 0.46), BACK - 0.74, H + "cold")
    with S.part("light of the lamps on the guides", line=0, sun=0, cast=0) as p:
        for x, z in lamps:                                                  # two hard leaves of cold light on the doors beside each lamp
            p.mark([(x - 1.75, z - 2.6), (x + 1.75, z - 2.6), (x + 0.34, z + 0.5), (x - 0.34, z + 0.5)], BACK - 0.20, T + "cold_low")
    for text, z in (("86", 8.2), ("84", 4.2), ("82", 0.55)):                  # ships count the tiers on deck from 82
        with S.part(f"number of the tier {text}", reads=1, cast=0, line=0.7) as p:
            p.box(7.42, 8.78, BACK - 0.30, BACK - 0.22, z - 0.55, z + 0.55, T + "dark"); stencil(p, text, 7.62, z - 0.36, 0.72, BACK - 0.30, T + "white")


def corner(S):
    """The quiet end of the hold, left of where one lands: a lamp, a stack of crates, a cloth. Its floor from 5 to 10 stays free."""
    with S.part("bulkhead at the end of the hold", line=0.8) as p:
        pipe_line(p, [(4.35, 2.9, -2.4), (4.35, 2.9, 11)], 0.13, T + "tin"); pipe_line(p, [(4.75, 3.2, -2.4), (4.75, 3.2, 4.6), (4.1, 3.2, 4.9)], 0.09, T + "rust", 0.3)
        p.lathe(4.35, 2.9, [(0.20, 0.3), (0.20, 0.42)], T + "plate", 9); p.lathe(4.35, 2.9, [(0.20, 3.4), (0.20, 3.52)], T + "plate", 9)
    with S.part("frames of the hull", line=0.7, cast=0) as p:                 # where the ship is cut open one sees its frames, and two lamps in cages
        y = F + 0.2
        for x in (-7.3, -5.5, -3.7, -1.9, -0.1, 1.7):
            p.box(x - 0.08, x + 0.08, y - 0.07, y, LOW, 11.0, T + "plate", skip="kb"); p.box(x - 0.19, x + 0.19, y - 0.10, y - 0.07, LOW, 11.0, T + "plate_b", skip="b")
        for z in (-2.3, 2.4, 7.1, 11.0):
            p.box(-9, 3.8, y - 0.12, y, z - 0.10, z + 0.10, T + "plate_b", skip="k")
        for z in (1.9, 6.6):
            p.box(2.50, 3.10, y - 0.16, y, z + 0.16, z + 0.28, T + "dark"); p.tube([(2.8, y - 0.06, z + 0.28), (2.8, y - 0.06, z + 4.4 if z < 3 else 11.0)], 0.045, T + "tin", 6)
    with S.part("lamps on the frames of the hull", line=0, sun=0, cast=0) as p:
        for z in (1.9, 6.6):
            p.mark(rounded(2.60, 3.00, z - 0.34, z + 0.16, 0.12, 3), F + 0.1, T + "c_lamp"); cone(p, 2.8, z - 2.9, z - 0.05, 0.66, 0.2, F + 0.19, ("cold_low", "cold_low"))
    with S.part("crates in the corner of the hold", line=0.9) as p:
        crate(p, 4.9, 6.1, 3.1, 4.0, -2.0, -1.05, T + "timber"); crate(p, 5.1, 5.95, 3.15, 3.9, -1.05, -0.38, T + "rust"); crate(p, 9.5, 10.6, 3.2, 4.0, -2.0, -1.25, T + "timber")
        p.extrude([[(6.25, -2.0), (9.4, -2.0), (9.25, -1.45), (8.5, -1.18), (7.6, -1.25), (6.9, -1.05), (6.35, -1.4)]], "xz", 3.5, 4.0, T + "koi_blue", side=T + "koi_blue")
        for L in ([(6.9, -1.05), (7.05, -2.0)], [(8.5, -1.18), (8.35, -2.0)], [(7.6, -1.25), (7.7, -2.0)]):
            p.wire([(u, 3.49, v) for u, v in L], 0.5)
        p.wire([(6.2, 3.48, -1.62), (9.4, 3.48, -1.62)], 0.8)
    with S.part("lantern in the corner of the hold", line=0.8, sun=0, cast=0) as p:
        p.tube([(5.5, 3.6, -0.36), (5.5, 3.6, -0.3)], 0.14, T + "c_ink", 8); p.lathe(5.5, 3.6, [(0.13, -0.30), (0.17, -0.18), (0.17, 0.0), (0.12, 0.10)], T + "c_hot", 10); p.lathe(5.5, 3.6, [(0.16, 0.10), (0.06, 0.20)], T + "c_ink", 8)
        p.wire([(5.36, 3.6, 0.1), (5.40, 3.6, 0.40), (5.60, 3.6, 0.40), (5.64, 3.6, 0.1)], 0.6)
    S.shine(5.5, 3.5, -0.1, 2.3, T + "glow", 0.9)


def house(S):
    """Behind the hold stands the house of the ship with its bridge: lit windows, a funnel, a mast."""
    for i, (a, b, fog) in enumerate(((5.6, 12, 0.04), (12, 22, 0.14), (22, 25, 0.24))):
        with S.part(f"deck of the ship behind the hold {i}", fog=fog, line=0, cast=0) as p:
            p.poly([(-70, a, 2.4), (24.6, a, 2.4), (24.6, b, 2.4), (-70, b, 2.4)], T + "f_lane")
    m = Mist(S, "house of the ship", 24.0, 2.0, 0.04, 0.14, steps=4, soft=1.0, lamps=0.3, ink=T + "f_deep")
    y = 17.0
    for k, (x0, x1, z0, z1, out) in enumerate(((8.0, 25.0, 2.4, 7.0, 0.0), (9.0, 24.0, 7.0, 11.0, 0.6), (10.0, 23.0, 11.0, 15.0, 1.2), (8.4, 24.6, 15.0, 18.6, 0.2))):
        m.box(x0, x1, y + out, 24.0, z0, z1, T + "f_ship", side=T + "f_ship_b", top=T + "f_top", w=0.9)
        f = y + out - 0.05
        q = lambda a, b, c, d, row, e=0.0: m.poly([(a, f - e, c), (b, f - e, c), (b, f - e, d), (a, f - e, d)], T + row)
        q(x0, x1, z1 - 0.5, z1 - 0.2, "f_ship_b")
        if k < 3:                                                           # portholes with round corners, half of them lit
            n = 5 + (k == 0); r = random.Random(40 + k)
            for i in range(n):
                x = x0 + 1.4 + (x1 - x0 - 2.8) * i / (n - 1); lit = r.random() < 0.62
                m.plate([[(u, f - 0.02, v) for u, v in rounded(x - 0.70, x + 0.70, z0 + 1.35, z0 + 2.95, 0.3, 2)]], T + "f_shape")
                m.plate([[(u, f - 0.05, v) for u, v in rounded(x - 0.55, x + 0.55, z0 + 1.5, z0 + 2.8, 0.25, 2)]], T + ("f_in" if lit else "f_ship_d"))
                if lit:
                    q(x - 0.55, x + 0.55, z0 + 1.72, z0 + 2.02, "f_in_dim", 0.07)
            m.box(x0 - 0.8, x1 + 0.8, y + out - 1.5, y + out, z1 - 0.16, z1, T + "f_ship_b", top=T + "f_top", w=0.8)
            g = y + out - 1.48; u = x0 - 0.8
            m.poly([(x0 - 0.8, g, z1 + 1.02), (x1 + 0.8, g, z1 + 1.02), (x1 + 0.8, g, z1 + 1.12), (x0 - 0.8, g, z1 + 1.12)], T + "f_ship")
            while u < x1 + 0.9:
                m.poly([(u - 0.04, g, z1), (u + 0.04, g, z1), (u + 0.04, g, z1 + 1.04), (u - 0.04, g, z1 + 1.04)], T + "f_ship"); u += 1.1
        else:                                                               # the bridge: one long window
            q(x0 + 0.7, x1 - 0.7, z0 + 1.1, z0 + 2.9, "f_shape", 0.02); q(x0 + 0.85, x1 - 0.85, z0 + 1.25, z0 + 2.75, "f_in_b", 0.05); q(x0 + 0.85, x1 - 0.85, z0 + 2.3, z0 + 2.75, "f_in", 0.06); q(x0 + 3.0, x1 - 5.0, z0 + 1.25, z0 + 1.7, "f_in_dim", 0.07)
            n = 9
            for i in range(1, n):
                x = x0 + 0.85 + (x1 - x0 - 1.7) * i / n; q(x - 0.09, x + 0.09, z0 + 1.25, z0 + 2.75, "f_shape", 0.08)
            folk(lambda tone, L: m.plate([[(u, f - 0.12 - 0.02 * tone, v) for u, v in L]], T + ("f_shape", "f_shape_b")[tone]), "shift", 14.9, z0 + 1.25, 1.42, -1)
    m.box(14.0, 19.0, 21.0, 24.0, 18.6, 24.5, T + "f_wine", side=T + "f_wine", top=T + "f_deep"); m.poly([(14.0, 20.95, 21.6), (19.0, 20.95, 21.6), (19.0, 20.95, 22.8), (14.0, 20.95, 22.8)], T + "f_ship")
    m.box(13.8, 19.2, 20.8, 24.2, 23.5, 24.1, T + "f_deep"); m.box(13.9, 19.1, 20.9, 24.1, 24.5, 24.7, T + "f_ship_b", top=T + "f_deep")       # the funnel: a dark rim, slots for the air, four pipes
    for x in (14.6, 15.8, 17.0, 18.2):
        m.box(x, x + 0.62, 22.0, 22.6, 24.7, 25.5 + 0.3 * (x in (15.8, 17.0)), T + "f_steel_b", top=T + "f_deep")
    for z in (19.1, 19.5, 19.9, 20.3, 20.7):
        m.poly([(14.7, 20.93, z), (18.3, 20.93, z), (18.3, 20.93, z + 0.18), (14.7, 20.93, z + 0.18)], T + "f_deep")
    m.poly([(16.9, 20.92, 22.2 - 0.62), (17.9, 20.92, 22.2 - 0.62), (17.9, 20.92, 22.2 + 0.62), (16.9, 20.92, 22.2 + 0.62)], T + "f_wine"); m.poly([(15.1, 20.92, 21.58), (16.1, 20.92, 21.58), (16.1, 20.92, 22.82), (15.1, 20.92, 22.82)], T + "f_wine")
    # the mast: two legs that lean together, a lookout with its rail, a slanting bar of the radar on a short post, two thin antennas, a lamp, stays to both sides
    for L in ([(10.55, 18.6), (10.85, 18.6), (11.45, 23.0), (11.20, 23.0)], [(12.30, 18.6), (12.60, 18.6), (11.90, 23.0), (11.65, 23.0)], [(11.32, 23.0), (11.72, 23.0), (11.64, 25.3), (11.40, 25.3)]):
        m.plate([[(u, 18.2, v) for u, v in L]], T + "f_steel_b"); m.ink([(*L[0][:1], 18.19, L[0][1]), (*L[3][:1], 18.19, L[3][1])], 0.6); m.ink([(*L[1][:1], 18.19, L[1][1]), (*L[2][:1], 18.19, L[2][1])], 0.6)
    for z in (19.7, 20.8, 21.9):
        k = (z - 18.6) / 4.4; m.ink([(10.72 + 0.60 * k, 18.18, z), (12.44 - 0.66 * k, 18.18, z + 0.55)], 0.6)
    m.box(10.5, 12.6, 17.6, 18.6, 22.95, 23.10, T + "f_ship_b", top=T + "f_top", w=0.7)
    m.ink([(10.5, 17.6, 23.72), (12.6, 17.6, 23.72)], 0.9); m.ink([(10.5, 17.6, 23.42), (12.6, 17.6, 23.42)], 0.6)
    for x in (10.5, 11.2, 11.9, 12.6):
        m.ink([(x, 17.6, 23.1), (x, 17.6, 23.72)], 0.8)
    m.plate([[(10.35, 17.9, 24.62), (12.62, 17.9, 25.04), (12.58, 17.9, 25.26), (10.31, 17.9, 24.84)]], T + "f_ship"); m.ink([(10.35, 17.89, 24.62), (12.62, 17.89, 25.04), (12.58, 17.89, 25.26), (10.31, 17.89, 24.84), (10.35, 17.89, 24.62)], 0.7)
    m.ink([(10.75, 18.0, 23.1), (10.66, 18.0, 27.2)], 1.0); m.ink([(12.38, 18.0, 23.1), (12.44, 18.0, 25.9)], 1.0)
    m.ink([(11.45, 18.3, 25.1), (8.9, 18.3, 18.6)], 0.5); m.ink([(11.60, 18.3, 25.1), (14.1, 19.5, 24.5)], 0.5)
    m.box(11.38, 11.66, 18.0, 18.3, 25.3, 25.42, T + "f_steel_b", w=0.5); m.poly([(11.42, 17.95, 25.42), (11.62, 17.95, 25.42), (11.62, 17.95, 25.70), (11.42, 17.95, 25.70)], T + "f_lamp")
    m.done()
    with S.part("name of the ship", fog=0.06, line=0, sun=0, cast=0, reads=1) as p:
        word(lambda L: p.mark(L, 18.1, T + "f_white"), "HELIOS", 12.2, 13.9, 0.95)
    m = Mist(S, "on the deck of the ship", 14.0, -2.0, 0.02, 0.10, steps=3, ink=T + "f_deep")
    r = random.Random(8)
    for x, n in ((-12, 3), (-2, 3)):
        for t in range(n):
            far_container(m, r, x, x + 9.5, 9.5, 13.5, 2.4 + 4 * t, r.choice(("f_blue", "f_petrol", "f_grey", "f_wine")), top=t == n - 1, pitch=0.7)
    m.done()


def hull(S):
    with S.part("hull of the ship") as p:
        p.box(25, 29.4, F + 0.1, B, LOW, 1.7, T + "plate"); p.box(29.4, 29.7, F + 0.1, 24, LOW, 1.7, T + "dark", skip="lkb")
        for z in (-3, -7):
            p.wire([(25, F + 0.09, z), (29.4, F + 0.09, z)], 0.5)
        p.mark(rect(25, 29.4, 0.6, 0.95), F + 0.1, T + "wine_p"); p.mark(rect(25, 29.4, 0.45, 0.53), F + 0.1, T + "white_low")
        for x in (25.6, 27.2, 28.8):
            p.drip(x, 0.45, F + 0.09, 1.6, T + "crane_stain", 0.05)
        for x in (26.35, 28.05):                                            # somebody of the crew is awake below the deck
            p.mark(rounded(x - 0.62, x + 0.62, -1.42, -0.38, 0.28, 4), F + 0.095, T + "plate_b"); p.mark(rounded(x - 0.50, x + 0.50, -1.30, -0.50, 0.22, 4), F + 0.09, T + "c_warm"); p.mark(rounded(x - 0.50, x + 0.50, -1.30, -0.98, 0.16, 4), F + 0.085, T + "c_wall_b")
            p.bolts([(x + u, z) for u in (-0.56, 0.56) for z in (-1.12, -0.68)], F + 0.094, r=0.03, w=0.4)
    with S.part("bulwark of the ship", floor=1, clean=1) as p:                         # the edge of the deck behind her, with a cleat and a rope
        p.box(25.2, 29.5, B - 0.25, B, 2.0, 2.55, T + "plate_b", top=T + "deck", skip="b")
        for x in (25.3, 27.3, 29.3):
            p.box(x - 0.05, x + 0.05, B - 0.12, B - 0.02, 2.5, 3.5, T + "rail", skip="b")
        for z in (3.0, 3.45):
            p.box(25.3, 29.3, B - 0.10, B - 0.04, z - 0.03, z + 0.03, T + "rail")
    with S.part("winch on the deck", line=0.9) as p:
        p.box(26.0, 28.2, 3.2, 4.4, 2.2, 2.7, T + "plate"); p.cyl((26.3, 3.8, 3.2), (27.9, 3.8, 3.2), 0.5, T + "rust", 16); p.cyl((26.2, 3.8, 3.2), (26.3, 3.8, 3.2), 0.72, T + "plate_b", 16); p.cyl((27.9, 3.8, 3.2), (28.0, 3.8, 3.2), 0.72, T + "plate_b", 16)
        for i in range(1, 9):
            x = 26.3 + 1.6 * i / 9; p.wire([(x, 3.8 - 0.505 * math.cos(math.radians(a)), 3.2 + 0.505 * math.sin(math.radians(a))) for a in range(-20, 100, 24)], 0.4)
    with S.part("lamp on the deck", line=0.6, sun=0, cast=0) as p:
        p.box(25.55, 25.65, 2.55, 2.65, 2.5, 5.6, T + "rail"); p.box(25.4, 26.3, 2.5, 2.7, 5.55, 5.68, T + "rail"); p.box(25.75, 26.25, 2.5, 2.72, 5.45, 5.55, T + "c_lamp"); cone(p, 26.0, 2.56, 5.45, 1.5, 0.3, 3.1)
    with S.part("water beside the ship", line=0, sun=0, cast=0) as p:           # it stands as high as before the quay, see stacks_home.water()
        p.poly([(29.7, F, SEA), (36.1, F, SEA), (36.1, 24.0, SEA), (29.7, 24.0, SEA)], T + "sea")
        r = random.Random(3)
        for i in range(40):
            y = F + 12.0 * r.random() ** 2; x, w = r.uniform(30.2, 35.4), r.uniform(0.15, 0.7); p.poly([(x - w, y, SEA + 0.01), (x + w, y, SEA + 0.01), (x + w * 0.7, y + 0.10, SEA + 0.01), (x - w * 0.8, y + 0.10, SEA + 0.01)], T + r.choice(("sea_b", "sea_b", "sea_d", "on_warm", "edge_pale")))
    with S.part("gangway", clean=1) as p:
        p.extrude([[(29.7, 1.72), (36, -0.38), (36, -0.62), (29.7, 1.48)]], "xz", F + 0.1, F + 0.3, T + "plate")
        for x in (30.2, 32.1, 34.0, 35.9):
            z = 2 - (x - 30) / 3; p.box(x - 0.045, x + 0.045, B - 0.12, B - 0.03, z, z + 1.05, T + "rail", skip="b")
        for d in (0.55, 1.05):
            p.tube([(30.2, B - 0.08, 1.93 + d), (35.9, B - 0.08, 0.03 + d)], 0.035, T + "rail", 6)
    with S.part("slats of the gangway", floor=1, cast=0) as p:
        for i in range(1, 15):
            x = 30 + 0.4 * i; z = 2 - (x - 30) / 3 + 0.008; p.wire([(x, F + 0.06, z), (x, B - 0.1, z)], 0.35)
    train_sign(S, "sign in the hold", 15.2, BACK - 0.95, 0.2, 1, 1, -2.0)


def arrow(S, name, x, y, floor, z, way, post=True):
    """A lit board with one arrow, on a post or (post=False) on what stands behind it, only in the turned room. way: "up", or 1 or -1 for along the street as it is drawn. z: its lower edge over the floor."""
    with S.part(name, when=2, cast=0, clean=1) as p:
        if post:
            p.box(x - 0.05, x + 0.05, y + 0.02, y + 0.12, floor, floor + z, T + "rail", skip="tb"); p.box(x - 0.18, x + 0.18, y - 0.08, y + 0.22, floor, floor + 0.06, T + "rail")
        p.extrude([rounded(x - 0.50, x + 0.50, floor + z, floor + z + 1.0, 0.06, 3)], "xz", y, y + 0.09, H + "mark_board", front=H + "mark_board", side=H + "mark_side")
    with S.part(name + ", light", when=2, line=0.35, sun=0, cast=0, clean=1) as p:
        L = [(0.36, 0.0), (0.0, 0.36), (0.0, 0.13), (-0.36, 0.13), (-0.36, -0.13), (0.0, -0.13), (0.0, -0.36)]
        q = lambda u, v: (-v, u) if way == "up" else (u * way, v)
        p.mark([(x + a, floor + z + 0.5 + b) for a, b in (q(*v) for v in L)], y - 0.012, H + "mark_a")


def lift(S):
    """The container on the hook: a yellow frame holds it at four ropes. It is built where it stands at the bottom. In the room as it is drawn it
    only stands there, its lamp is out; turned round it is the lift, and a lit arrow points up."""
    with S.part("container on the hook", lift=0) as p:
        p.box(18.0, 22.0, F + 0.05, B - 0.1, -2.3, -1.93, T + "timber", top=T + "lift_floor")
        p.box(18.0, 22.0, 2.2, B - 0.1, -2.0, 2.0, T + "ochre"); p.box(18.0, 22.0, F + 0.05, B - 0.1, 2.0, 2.24, T + "ochre")
        for x in (18.0, 21.8):
            p.box(x, x + 0.2, F + 0.05, F + 0.25, -2.0, 2.0, T + "ochre", skip="tb"); p.box(x, x + 0.2, 2.0, 2.2, -2.0, 2.0, T + "ochre_p", skip="tb")
        for i in range(8):
            x = 18.45 + 0.44 * i; p.mark(rect(x - 0.09, x + 0.09, -1.8, 1.85), 2.19, T + "ochre_r")
        for x in (18.17, 21.83):
            casting(p, x, 2.10, F + 0.03); casting(p, x, -2.14, F + 0.03)
    with S.part("stripes on the floor of the container on the hook", lift=0) as p:
        p.stripes(18.5, 21.1, -2.26, -2.05, F + 0.04, T + "crane_paint", 6, 0.9)
    with S.part("hook of the crane", lift=0) as p:
        for y in (-1.2, 1.9):
            p.box(18.05, 21.95, y - 0.12, y + 0.12, 2.30, 2.52, T + "crane_paint")
        p.box(19.3, 20.7, -1.2, 1.9, 2.32, 2.50, T + "crane_paint")
        for x in (18.25, 21.75):
            for y in (-1.2, 1.9):
                p.tube([(x, y, 2.5), (20.0 + (x - 20) * 0.12, 0.35, 4.3)], 0.035, T + "dark", 5, caps=False)
        p.box(19.62, 20.38, 0.05, 0.75, 4.25, 4.95, T + "crane_paint"); p.box(19.55, 20.45, 0.0, 0.8, 4.90, 5.02, T + "plate")
        p.stripes(19.66, 20.22, 4.45, 4.75, 0.05, T + "crane_ink", 3, 0.5)
    for k, x in enumerate((19.8, 20.2)):
        with S.part(f"rope of the hook {k}", lift=0, turn=(x, 0.4, 19.0, 0), hang=14.0) as p:
            p.cyl((x, 0.4, 5.0), (x, 0.4, 19.0), 0.045, T + "dark", 6)
    with S.part("lamp of the container on the hook", lift=0, when=2) as p:
        p.box(19.0, 21.0, 0.9, 1.1, 1.88, 1.98, T + "c_lamp", skip="t")
        for w0, w1, z, row in ((1.72, 1.1, -1.98, "wash"), (1.1, 0.8, -1.98, "wash")):
            p.mark([(20 - w0, z), (20 + w0, z), (20 + w1, 1.9), (20 - w1, 1.9)], 2.17 - 0.01 * w1, T + row)
    with S.part("strips of light in the container on the hook", lift=0, when=2, line=0.6) as p:     # where it is lit one gets in; the arrow up stands beside its foot
        for x in (18.42, 21.50):
            p.box(x - 0.07, x + 0.15, 2.0, 2.16, -1.75, 1.75, T + "dark", skip="k"); p.mark(rect(x - 0.02, x + 0.10, -1.66, 1.66), 2.0, H + "cold")
    arrow(S, "sign at the foot of the lift", 23.95, 2.55, 0.0, 1.45, "up"); arrow(S, "sign on the post at the street", 23.4, 2.44, 12.0, 1.62, 1, post=False)    # up, and then along the street
    with S.part("lamp of the container on the hook, out", lift=0, when=1) as p:
        p.box(19.0, 21.0, 0.9, 1.1, 1.88, 1.98, T + "plate_b", skip="t")
        for a, b, h in ((18.35, 19.35, 1.15), (19.5, 20.3, 0.8)):
            p.box(a, b, 1.3, 2.1, -1.93, -1.93 + h, T + "h_wood", top=T + "timber")
            for t in (0.33, 0.66):
                p.wire([(a, 1.29, -1.93 + h * t), (b, 1.29, -1.93 + h * t)], 0.45)
            for u in (a + 0.10, b - 0.10):
                p.wire([(u, 1.29, -1.93), (u, 1.29, -1.93 + h)], 0.45)
            p.wire([(a, 1.28, -1.915), (b, 1.28, -1.915), (b + 0.01, 2.1, -1.915)], 1.1)        # where it stands
    with S.part("shadow of the boxes in the container on the hook", lift=0, when=1, line=0) as p:
        for a, b, h in ((18.35, 19.35, 1.15), (19.5, 20.3, 0.8)):
            p.poly([(a + 0.05, 1.3, -1.92), (a + 0.30, 0.92, -1.92), (b + 0.55, 0.92, -1.92), (b + 0.5, 2.1, -1.92), (b, 2.1, -1.92), (b, 1.3, -1.92)], T + "shade_low")
