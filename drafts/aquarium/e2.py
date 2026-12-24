def ground_floor():
    with S.part("plaza", floor=1) as p:
        p.ground(piece(GROUND, -9, 9), F, 14.0)
        p.chips(-8, 8.4, -RIM, F, "edge", 0.8); red_line(p, piece(GROUND, 3.0, 9))
        for x in range(-8, 9, 3):
            p.wire([(x + 0.4, F + 0.1, 0.005), (x + 0.4, 13.9, 0.005)], 0.35)
        for y in (1.0, 4.2, 8.4):
            p.wire([(-9, y, 0.005), (9, y, 0.005)], 0.35)
    with S.part("hall floor", floor=1) as p:
        g = piece(GROUND, 9, 52)
        p.ground(g, F, PANE - 0.2, top="hall_floor", ramp="hall_floor", smooth=True)
        p.box(9, LEFT - 0.6, PANE - 0.2, 8.0, -0.5, 0, "hall_floor", skip="klr", front="hall_wall")
        p.chips(12, 40, -2 - RIM, F, "edge", 0.0)
        red_line(p, piece(GROUND, 9, 41)); red_line(p, piece(GROUND, 41, 52))
    under("below", piece(GROUND, -9, 41), -9, 41, -14, -8); under("below the podium", piece(GROUND, 41, 55), 41, 55, -14, 45.5)


def cove():
    """The penguins' cove: moulded rocks under the open sky, between the two tanks. Here the way turns round."""
    line = piece(GROUND, 52, 64)
    with S.part("rocks", floor=1) as p:
        p.ground(line, F, 4.6, deep=1.5, top="lab_floor", ramp="lab_floor", side="lab_wall", lip="lab_lip", smooth=True)
    with S.part("rocks, their foot") as p:                                 # the pale crust ends in a broken edge, below it is dark
        low = {52: -1.9, 53.1: -1.5, 54.3: -2.0, 55: -1.2, 55.9: 0.35, 57.0: 0.95, 57.9: 0.55, 59.2: 1.05, 60.3: 0.62, 61.0: 0.9, 61.6: 3.5, 62.4: 3.05, 63.3: 3.75, 64.0: 3.3}
        q = sorted(low.items())
        p.mark([(52, -14), (64, -14)] + q[::-1], F, "under", 0.012); p.wire([(a, F - 0.016, b) for a, b in q], 0.8)
        for a, b, c, d in ((57.9, 0.55, 58.1, 1.75), (60.3, 0.62, 60.0, 1.3), (62.4, 3.05, 62.7, 4.3), (56.2, 0.5, 56.0, 1.2)):
            p.wire([(a, F - 0.014, b), ((a + c) / 2 + 0.09, F - 0.014, (b + d) / 2), (c, F - 0.014, d)], 0.5)
        for a, b, w, h in ((58.7, 1.5, 0.9, 0.34), (62.0, 4.3, 0.5, 0.6)):
            p.mark(p.blot(a, b, w, h, 14), F, "lab_flake", 0.01)
        for x in (54.0, 60.0):
            p.box(x, x + 1.05, F - 0.014, F, -14, -2.2 if x < 55 else 0.1, "under", skip="kt")
        for _ in range(6):
            u = R.uniform(52.5, 63.5)
            p.drip(u, at(q, u) - 0.05, F - 0.012, R.uniform(0.5, 1.6), "under_drip")
    with S.part("red marks on the rocks") as p:
        red_line(p, piece(GROUND, 52, 55)); red_line(p, [(55.15, 2), (60.9, 2)]); red_line(p, [(61.15, 5), (62.4, 5)])
    with S.part("ice of plaster") as p:                                    # what the penguins thought was the south pole
        for pts, y, deep, mat in (([(51.9, -0.5), (51.9, 1.5), (53.0, 2.7), (54.1, 2.3), (54.7, 0.9), (56.0, 0.4), (56.0, -0.5)], 7.6, 1.6, "lab_wall"),
                                  ([(55.2, -0.5), (55.8, 1.6), (56.7, 3.0), (57.3, 2.7), (58.0, 4.1), (59.0, 4.9), (59.9, 3.7), (60.4, 2.2), (61.4, 1.6), (61.4, -0.5)], 6.4, 2.4, "lab_wall"),
                                  ([(60.0, -0.5), (60.6, 3.6), (61.8, 5.2), (62.4, 6.9), (63.4, 7.5), (64.0, 6.2), (64.6, 5.4), (64.6, -0.5)], 5.4, 2.6, "lab_wall")):
            p.extrude(pts, "xz", y, y + deep, mat)
        for pts, y in (([(57.3, 2.7), (58.0, 4.1), (59.0, 4.9), (58.6, 3.3), (57.9, 1.4), (57.2, 0.0), (56.4, 0.0), (56.7, 1.4)], 6.4), ([(62.4, 6.9), (63.4, 7.5), (63.0, 5.4), (62.4, 3.4), (61.6, 3.2), (61.8, 5.2)], 5.4), ([(53.0, 2.7), (54.1, 2.3), (53.6, 1.0), (52.9, 0.8)], 7.6)):
            p.mark(pts, y, "lab_drip", 0.01)
        for pts, y in (([(59.0, 4.9), (58.6, 3.3), (59.2, 1.9)], 6.4), ([(63.4, 7.5), (63.0, 5.4), (63.7, 4.2)], 5.4)):
            p.wire([(a, y - 0.015, b) for a, b in pts], 0.6)
        p.box(51.9, 64.4, 9.6, 9.9, -3, 1.4, "hall_teal"); p.box(51.9, 64.4, 9.5, 10.0, 1.4, 1.54, "hall_post")
        p.railing(51.95, 64.2, 9.75, 1.54, "rail", 0.9, 2.1, 0.05)
        p.box(51.9, 64.4, 4.6, 9.6, -1.4, -0.9, "lab_side", top="hall_teal")
    for i, (x, y, z, k, s) in enumerate(((54.0, 5.2, -0.86, 0.9, 1), (55.0, 5.5, -0.86, 0.78, -1), (59.9, 3.5, 2.0, 0.95, -1), (57.0, 4.0, 2.0, 0.8, 1))):
        with S.part(f"penguin {i}", line=0.9) as p:
            penguin(p, x, y, z, k, s)
    side_of_the_tank_house(); cylinder()


def penguin(p, x, y, z, k, s):
    q = lambda pts: [(x + s * a * k, z + b * k) for a, b in pts]
    p.mark(smooth(q([(-0.26, 0.0), (0.24, 0.0), (0.31, 0.42), (0.22, 0.80), (0.20, 0.98), (0.10, 1.13), (-0.06, 1.12), (-0.15, 0.98), (-0.20, 0.80), (-0.33, 0.40)]), 3, True), y, "navy")
    p.mark(smooth(q([(0.02, 0.04), (0.22, 0.05), (0.28, 0.42), (0.19, 0.76), (0.08, 0.78), (0.0, 0.42)]), 3, True), y, "cloth", 0.012)
    p.mark(q([(0.17, 1.03), (0.40, 0.97), (0.17, 0.93)]), y, "hall_gold", 0.012); p.mark(circle(x + s * 0.10 * k, z + 1.02 * k, 0.03 * k, 8), y, "cloth", 0.02)
    p.mark(smooth(q([(-0.12, 0.74), (-0.24, 0.52), (-0.36, 0.26), (-0.20, 0.36), (-0.04, 0.58)]), 3, True), y, "navy", 0.03)
    p.mark(q([(-0.1, 0.0), (0.34, 0.0), (0.30, 0.07), (-0.05, 0.07)]), y, "hall_gold", 0.03)


def side_of_the_tank_house():
    with S.part("pipes of the tank house") as p:
        for y, r in ((6.3, 0.16), (7.0, 0.11), (15.5, 0.3)):
            p.tube([(52.0 + r, y, -0.9), (52.0 + r, y, 14.6)], r, "pipe", 10)
            for z in (2.4, 6.2, 10.0):
                p.cyl((52.0 + r, y, z), (52.0 + r, y, z + 0.18), r * 1.4, "flange", 10)
        p.box(52.0, 52.3, PANE - 0.1, FAR, 15.0, 15.5, "hall_post")


def cylinder():
    """The narrow tank: empty, broken, and rained into. The front of it is gone, like the wall of a doll's house."""
    x, y, r = 67.5, 2.0, 3.45
    around = lambda a, q=r: (x + q * math.cos(math.radians(a)), y + q * math.sin(math.radians(a)))
    with S.part("sand of the empty tank", floor=1) as p:
        p.ground([(64, 5), (70, 5)], F, 3.4, deep=1.1, top="aquarium_sand", side="ring_side", lip="lab_lip")
    with S.part("plinth of the empty tank") as p:
        p.box(64.0, 70, F + 0.2, 4.6, -14, 3.92, "under", skip="t")
        for u in (64.6, 66.0, 67.4, 68.8):
            p.wire([(u, F + 0.19, 3.9), (u, F + 0.19, -14)], 0.3)
        p.bolts([(64.5 + 0.72 * i, 4.25) for i in range(8)], F, 0.07, 0.6)
    with S.part("heaps in the empty tank") as p:
        q = [around(a, 3.3) for a in range(0, 181, 12)]
        p.poly([(a, b, 5.012) for a, b in q[::1]], "aquarium_sand")
        for pts, d in (([(64.4, 5.0), (65.1, 5.5), (66.0, 5.72), (66.9, 5.42), (67.7, 5.0)], 3.6), ([(67.2, 5.0), (68.2, 5.62), (69.3, 5.95), (70.3, 5.8), (70.6, 5.0)], 3.0)):
            p.extrude(pts, "xz", d, d + 0.6, "aquarium_sand")
    with S.part("dry corals") as p:
        coral(p, 65.3, 2.7, 5.0, 1.5, "aquarium_coral"); coral(p, 69.0, 2.3, 5.0, 1.9, "bone"); coral(p, 69.7, 2.6, 5.0, 1.2, "aquarium_coral", 0.6); coral(p, 66.1, 3.3, 5.3, 1.1, "bone", 0.5)
        for u, v, w in ((66.6, 2.4, 0.42), (68.1, 2.8, 0.3)):               # and brain corals
            p.lathe(u, v, [(w, 5.0), (w * 1.02, 5.0 + w * 0.4), (w * 0.72, 5.0 + w * 0.8), (w * 0.2, 5.0 + w * 0.95)], "lab_side", 14)
        for u, v, a in ((63.2, 0.5, 0.3), (63.9, 1.5, 1.4), (65.0, 0.4, 2.2), (62.7, 1.9, 2.9)):                    # broken glass
            p.poly([(u + 0.26 * math.cos(a + g), v + 0.18 * math.sin(a + g), 5.02) for g in (0, 1.9, 3.7)], "lab_win_light")
    with S.part("rings of the empty tank") as p:
        for z in (8.7, 15.35):
            q, i = [around(a) for a in range(-8, 189, 7)], [around(a, r - 0.28) for a in range(-8, 189, 7)]
            p.extrude(q + i[::-1], "xy", z, z + 0.42, "ring", side="ring_side")
        for a in (22, 48, 74, 106, 132, 158):
            u, v = around(a, r - 0.12)
            p.tube([(u, v, 5.0), (u, v, 15.4)], 0.055, "ring_side", 6)
        for z in (12.0,):
            p.tube([(*around(a, r - 0.12), z) for a in range(0, 181, 10)], 0.05, "ring_side", 6)
    with S.part("glass of the empty tank", sun=0, line=0) as p:
        for a, b, z0, z1 in ((60, 72, 9.4, 15.2), (112, 118, 9.4, 15.2), (96, 104, 5.6, 8.6)):
            (u, v), (c, d) = around(a), around(b)
            p.poly([(c - 0.6, d, z0), (u - 0.6, v, z0), (u + 0.6, v, z1), (c + 0.6, d, z1)], "hall_sun"); p.poly([(c - 0.6, d, z0), (u - 0.6, v, z0), (u + 0.6, v, z1), (c + 0.6, d, z1)], "hall_ray")
    with S.part("what is left of the glass") as p:                         # as thick as her arm is long. It ends above the way out
        p.box(64, 65, F, 1.2, 9.2, 15.62, "lab_win"); p.box(63.94, 65.06, F - 0.05, 1.3, 9.0, 9.42, "ring", bottom="ring_side"); p.bolts([(64.25, 9.21), (64.75, 9.21)], F - 0.05, 0.06, 0.6)
        p.mark([(64.15, 10.4), (64.42, 10.4), (64.85, 13.6), (64.58, 13.6)], F, "lab_win_light"); p.mark([(64.5, 10.4), (64.58, 10.4), (64.95, 13.2), (64.88, 13.2)], F, "lab_win_light")
        for q in ([(64.02, 9.0), (64.36, 9.0), (64.10, 8.42)], [(64.40, 9.0), (64.72, 9.0), (64.62, 8.05)], [(64.74, 9.0), (64.98, 9.0), (64.93, 8.62)]):
            p.extrude(q, "xz", -0.4, -0.3, "lab_win_light")


def coral(p, x, y, z, h, mat, k=1.0):
    """A dry one: a few flat fingers."""
    for a, b, l, w in ((0.0, 0.0, 1.0, 0.15), (-0.12, 0.30, -0.62, 0.11), (0.10, 0.42, 0.55, 0.11), (-0.05, 0.60, -0.36, 0.08), (0.08, 0.68, 0.30, 0.08)):
        if a == 0.0:
            q = [(x, z - 0.05), (x + 0.05 * h, z + 0.55 * h), (x, z + h)]
        else:
            q = [(x + a * 0.2, z + b * h * 0.8), (x + l * h * 0.55, z + (b + 0.10) * h), (x + l * h * 0.62, z + (b + 0.38) * h)]
        q = smooth(q, 3)
        way = [(a1 + w * k * 0.8, b1) for a1, b1 in q] + [(q[-1][0], q[-1][1] + w * k)] + [(a1 - w * k * 0.8, b1) for a1, b1 in q[::-1]]
        p.extrude(way, "xz", y - 0.07 - 0.05 * b, y + 0.07 - 0.05 * b, mat)


def tunnel():
    arch = smooth(ARCH, 4)

    def frame(p, x, w, thick, mat, side=None):
        foot = at(TUNNEL, x)
        q = [(y, foot + (z - 6.0) * (12.05 - foot) / 6.05) for y, z in arch]
        i = [(y - thick if z < 9.5 else y - thick * 0.4, z - (0.0 if z < 9.5 else thick)) for y, z in q]
        p.extrude(q + i[::-1], "yz", x - w, x + w, mat, side=side)
    with S.part("crown of the tunnel", sun=0) as p:
        p.box(LEFT, 50, F + 0.02, -0.1, 12, 13, "hall_dark"); p.box(LEFT, 50, F, F + 0.02, 12.78, 12.9, "hall_post"); p.box(LEFT, 50, F, F + 0.02, 12.1, 12.22, "hall_post")
        for x in (28, 35, 42):
            p.box(x - 0.35, x + 0.35, F - 0.04, F + 0.1, 11.98, 13.02, "hall_dark")
    with S.part("rings of the tunnel", sun=0) as p:
        for x in (28.0, 35.0, 42.0):
            frame(p, x, 0.22, 0.30, "hall_dark")
    with S.part("mouths of the tunnel", sun=0) as p:                       # a pale collar at both ends
        for x in (21.0, 49.75):
            frame(p, x, 0.45, 0.55, "ring", "ring_side"); p.box(x - 0.45, x + 0.45, F - 0.05, 0.0, 11.9, 13.1, "ring", bottom="ring_side")
            p.bolts([(x, 12.5)], F - 0.05, 0.12, 0.6)
    with S.part("walls over the mouths", sun=0) as p:
        for x in (LEFT - 0.6, RIGHT):
            p.extrude([(-0.1, 13.0), (-0.1, 16.0)] + [(8.0, 16.0), (8.0, 7.0 if x < 30 else 6.0), (BACK, 7.0 if x < 30 else 6.0)] + arch[1:][: -1], "yz", x, x + 0.6 if x < 30 else 50, "hall_wall", side="hall_dark")
    with S.part("glass of the tunnel", sun=0, line=0.5) as p:
        for z in (8.2, 10.4):
            y = next(a for a, b in arch if b >= z)
            p.wire([(LEFT, y, z), (50, y, z)], 0.5)
    with S.part("glare on the tunnel", sun=0, line=0) as p:
        for a, b in ((23.2, 26.4), (30.2, 33.6), (36.6, 38.0), (43.6, 47.0)):
            p.poly([(a, 3.1, 8.5), (b, 3.1, 8.5), (b + 0.9, 2.95, 9.4), (a + 0.9, 2.95, 9.4)], "hall_ray")
    with S.part("line of light in the tunnel", sun=0, line=0.5) as p:
        g = piece(TUNNEL, 21.5, 49.3)
        p.extrude([(x, z + 0.02) for x, z in g] + [(x, z + 0.14) for x, z in g[::-1]], "xz", BACK - 0.12, BACK - 0.02, "aquarium_top")
    with S.part("light on the floor of the tunnel", sun=0, floor=1, line=0) as p:
        g = piece(TUNNEL, 21, 50)
        for a, b in ((28.6, 34.5), (35.5, 37.9), (22.2, 26.9), (43.0, 48.8)):
            sheet(p, [(a, BACK - 0.15), (b, BACK - 0.15), (b - 0.6, F + 0.16), (a - 1.0 if a > 23 else a - 0.6, F + 0.16)], g, "aquarium_glow")
    with S.part("end of the tunnel") as p:                                 # its last piece hangs over the cove
        p.railing(50.6, 56.85, BACK - 0.12, 7, "rail", 1.15, 2.0, 0.05)
        p.box(53.8, 54.5, 2.3, 3.0, 2.0, 6.0, "hall_post"); p.box(53.6, 54.7, 2.1, 3.2, 1.0, 1.2, "hall_dark")
        for s in (-1, 1):
            p.extrude([(54.15 + s * 0.35, 4.2), (54.15 + s * 0.35, 4.7), (54.15 + s * 1.5, 5.95), (54.15 + s * 1.95, 5.95)], "xz", 2.5, 2.8, "hall_post")


def middle_floor():
    with S.part("tunnel floor", floor=1) as p:
        p.ground(piece(TUNNEL, 11, 57), F, BACK, deep=1.0, top="hall_floor", ramp="hall_floor", smooth=True, ends="b", rim="hall_post")
        p.box(9, 20.4, BACK, 7.0, 7, 8, "hall_floor", skip="fkl")
        red_line(p, piece(TUNNEL, 11, 56.9))
    with S.part("under the tunnel", sun=0) as p:
        soffit(p, piece(TUNNEL, 11, 57), F + 0.04, BACK, 1.0)
        p.box(9, LEFT, BACK, 8.0, 6.86, 7.0, "hall_dark")
        for x in (13.4, 18.4, 23.0, 27.4, 32.0, 36.8, 41.6, 46.0, 50.4):
            z = at(TUNNEL, x) - 1.1
            p.extrude([(x - 0.22, z - 0.34), (x + 0.22, z - 0.34), (x + 0.22, at(TUNNEL, x + 0.22) - 1.05), (x - 0.22, at(TUNNEL, x - 0.22) - 1.05)], "xz", F + 0.4, BACK + (4.6 if x < 20 else 0.0), "hall_dark")


def arched(x0, x1, z0, z1, n=10):
    """A tall window with a round top."""
    r = (x1 - x0) / 2
    return [(x0, z0), (x1, z0)] + [((x0 + x1) / 2 + r * math.cos(math.pi * i / n), z1 - r + r * math.sin(math.pi * i / n)) for i in range(n + 1)]


def walls():
    y = 7.0
    win = [(a, b, z, z + 5.5) for a, b in ((11.5, 14.5), (15.9, 18.9)) for z in (9.0, 17.1)]
    with S.part("back of the lift hall") as p:
        p.extrude([rect(9, LEFT, 7.9, 24.2)] + [arched(*w) for w in win], "xz", y, y + 0.4, "hall_wall")
        for z in (8.0, 16.0):
            p.box(11, LEFT - 0.6, y - 0.06, y, z, z + 0.72, "hall_teal", skip="k"); p.box(11, LEFT - 0.6, y - 0.12, y, z + 0.72, z + 0.84, "hall_post", skip="k")
    with S.part("windows of the lift hall", line=0.8) as p:
        for a, b, z0, z1 in win:
            m = (a + b) / 2
            for q in (a, b, m):
                p.box(q - 0.06, q + 0.06, y + 0.10, y + 0.24, z0, z1 - (0.0 if q == m else 1.5), "hall_dark")
            for h in (z0, z0 + 2.0, z0 + 4.0):
                p.box(a, b, y + 0.10, y + 0.24, h - 0.05, h + 0.06, "hall_dark")
            p.box(a - 0.12, b + 0.12, y - 0.18, y + 0.1, z0 - 0.14, z0, "hall_post")
    with S.part("light in the lift hall", sun=0, line=0) as p:
        for z in (8.84, 16.84):
            slanted(p, 17.0, 1.5, y, 18.95, LEFT - 0.6, z, z + 6.6, lift=0.03)
        lit_wall(p, 15.2, y, 8.84, 14.4, 1.7, 11, 20.4); lit_wall(p, 15.2, y, 16.84, 22.6, 1.9, 11, 20.4)
    with S.part("end of the tank, left") as p:
        p.box(LEFT - 0.6, LEFT, 7.0, FAR, 16.0, 24.2, "hall_wall")
    upper_hall()


def upper_hall():
    """Over the open water: a house of glass and steel, and where it has broken off, the rain."""
    x0, x1 = LEFT, 52.0
    with S.part("back of the upper hall") as p:
        p.box(x0, x1, FAR, FAR + 0.5, WATER - 1, 18.3, "hall_wall"); p.box(x0, x1, FAR - 0.25, FAR + 0.5, 18.3, 18.55, "hall_post")
        p.box(x0, x1, FAR - 0.06, FAR, WATER + 0.05, WATER + 0.55, "hall_teal", skip="k")
    with S.part("glass wall of the upper hall", sun=0, line=0.8) as p:
        n = 8
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i / n
            w = 0.24 if i % 2 == 0 else 0.10
            p.box(x - w, x + w, FAR + 0.05, FAR + 0.4, 18.5, 25.0, "hall_dark")
        for z in (20.7, 23.0):
            p.box(x0, x1, FAR + 0.1, FAR + 0.3, z - 0.07, z + 0.07, "hall_dark")
    with S.part("glass roof", sun=0) as p:
        prof = lambda y: 23.6 + 2.5 * math.sin(math.pi * (y - F) / (FAR - F)) ** 0.8 + 0.055 * (y - F)
        ys = [F + (FAR - F) * i / 9 for i in range(10)]
        for i, x in enumerate((15, 22.6, 30.2, 37.8, 45.4, 51.8)):
            y1 = 7.2 if x < 20 else FAR
            q = [(y, prof(y)) for y in ys if y <= y1 + 0.1]
            p.extrude([(a, b - 0.42) for a, b in q] + [(a, b) for a, b in q[::-1]], "yz", x - 0.16, x + 0.16, "roof")
        ends = (52.0, 50.7, 52.4, 51.2, 52.1, 51.6)
        for y, e in zip((F, 2.6, 6.8, 11.2, 15.6, 20.0), ends):            # beams along it. Some have come off
            p.box(11 if y < 7 else x0, e, y, y + 0.22, prof(y) - 0.24, prof(y), "roof")
        for x in (18.8, 26.4, 34.0, 41.6, 48.6):
            y1 = 6.9 if x < 20 else FAR
            q = [(y, prof(y)) for y in ys if y <= y1 + 0.1]
            for a, b in zip(q, q[1:]):
                p.wire([(x, a[0], a[1] - 0.1), (x, b[0], b[1] - 0.1)], 0.9)
    with S.part("panes of the glass roof", sun=0, line=0) as p:
        for x, w, y0, y1 in ((16.2, 1.6, 0, 6), (24.4, 1.0, 0, 9), (31.6, 2.0, 2, 14), (39.4, 1.2, 0, 8), (43.2, 1.0, 4, 12), (47.0, 1.5, 0, 6)):
            p.poly([(x, y0, prof(y0) - 0.05), (x + 1.4, y1, prof(y1) - 0.05), (x + 1.4 + w, y1, prof(y1) - 0.05), (x + w, y0, prof(y0) - 0.05)], "hall_sun")
    with S.part("where the glass roof has broken off", sun=0) as p:
        for y, z, a in ((0.4, prof(0.4), 0.9), (4.6, prof(4.6), 1.5), (9.0, prof(9.0), 0.6)):
            p.tube([(51.9, y, z), (52.5, y + 0.1, z - 0.3 - a), (52.3, y + 0.1, z - 0.8 - a)], 0.06, "roof", 6)
        for q in ([(51.0, 23.4), (52.3, 23.4), (51.5, 22.3)], [(49.6, 23.4), (50.6, 23.4), (50.35, 22.75)]):
            p.extrude(q, "xz", F + 0.05, F + 0.11, "lab_win_light")
        p.tube([(51.7, 3.0, prof(3.0) - 0.2), (51.9, 3.0, 21.9), (53.2, 3.0, 21.3)], 0.05, "roof", 6); p.tube([(51.9, 3.0, 21.9), (51.7, 3.0, 20.9), (53.0, 3.0, 20.4), (53.2, 3.0, 21.3)], 0.05, "roof", 6)
    with S.part("surface of the water", sun=0, line=0) as p:
        q = [(x0, -0.1), (RIGHT, -0.1), (RIGHT, FAR), (x0, FAR)]
        p.poly([(a, b, WATER) for a, b in q], "aquarium_mid"); p.poly([(a, b, WATER - 0.02) for a, b in q[::-1]], "aquarium_top")
        for i in range(46):                                                # light on it, in strokes that get longer the farther they are
            y = 2.6 + 19.0 * (i / 46) ** 1.2
            x, w = R.uniform(x0 + 1, RIGHT - 1), R.uniform(0.7, 2.6) * (0.8 + y / 16)
            a, b = max(x0 + 0.1, x - w), min(RIGHT - 0.1, x + w)
            h = R.uniform(0.06, 0.15) * (1 + y / 9)
            p.poly([(a, y, WATER + 0.01), (a + 0.3 * (b - a), y - h, WATER + 0.01), (b, y - 0.1 * h, WATER + 0.01), (a + 0.6 * (b - a), y + h, WATER + 0.01)], "aquarium_top" if i % 4 else "aquarium_spot")
        for i in range(16):                                                # and seen from below
            x, y, w = R.uniform(x0 + 2, RIGHT - 2), R.uniform(3, 20), R.uniform(1.0, 3.2)
            p.poly([(x - w, y, WATER - 0.03), (x - 0.2 * w, y + 0.35, WATER - 0.03), (x + w, y + 0.1, WATER - 0.03), (x + 0.3 * w, y - 0.35, WATER - 0.03)], "aquarium_spot" if i % 3 else "aquarium_mid")
    with S.part("light of the water on the wall", sun=0, line=0) as p:
        for i in range(9):
            x = x0 + 1.4 + 3.3 * i
            q = smooth([(x, WATER + 0.7), (x + 1.2, WATER + 1.25), (x + 2.6, WATER + 0.95), (x + 3.1, WATER + 1.5)], 3)
            stroke(p, q, 0.16, FAR, "aquarium_glow"); stroke(p, [(a, b + 0.35) for a, b in q], 0.10, FAR, "aquarium_glow")
    with S.part("a fin in the open water", ride=(6.5, 0.0, 34), line=0.9) as p:
        k, x, y, z = 1.0, 30.5, 8.0, WATER + 0.02
        p.mark(smooth([(x + a, z + b) for a, b in ((-0.9, 0.0), (-0.55, 0.85), (-0.35, 1.75), (-0.62, 2.0), (0.10, 1.9), (0.75, 1.0), (1.35, 0.0))], 4), y, "aquarium_fish")
        p.mark([(x - 1.7, z), (x - 0.9, z + 0.10), (x + 1.5, z + 0.12), (x + 2.2, z)], y - 0.1, "aquarium_spot")


def pump_deck():
    z = 16.0
    with S.part("pump deck") as p:
        p.box(43.0, RIGHT, 1.8, 3.4, z - 0.6, z, "edge", top="hall_floor", skip="f")
    with S.part("shark cage") as p:
        a, b, y0, y1, h = 43.05, 47.95, 0.55, 2.55, z + 2 - RIM
        for y in (y0, y1):
            for q in (z + 0.02, z + 0.98, h - 0.12):
                p.box(a, b, y - 0.05, y + 0.05, q, q + 0.10, "rail")
            n = 14 if y == y0 else 7
            for i in range(n + 1):
                u = a + 0.05 + (b - a - 0.1) * i / n
                w = 0.075 if i in (0, n) else 0.035
                p.box(u - w, u + w, y - 0.035, y + 0.035, z, h, "rail", skip="tb")
        for u in (a + 0.02, b - 0.10):
            for q in (z + 0.02, z + 0.98, h - 0.12):
                p.box(u, u + 0.08, y0, y1, q, q + 0.10, "rail")
        p.poly([(a, y0, z + 0.008), (b, y0, z + 0.008), (b, y1, z + 0.008), (a, y1, z + 0.008)], "hall_shade")
        p.cyl((44.4, 1.6, z + 0.02), (44.4, 1.6, z + 0.62), 0.26, "aquarium_coral", 16); p.cyl((45.2, 1.9, z + 0.02), (45.2, 1.9, z + 0.5), 0.24, "unit", 16)
    with S.part("lid of the shark cage", floor=2) as p:
        p.box(43, 48, -0.74, 2.7, z + 2 - RIM, z + 2, "deck_lip", top="deck", bottom="deck_low")
        for u in (43.4, 45.5, 47.6):
            p.box(u - 0.06, u + 0.06, -0.62, 2.6, z + 1.72, z + 2 - RIM, "rail", skip="t")
    with S.part("filter") as p:                                            # what keeps the water clear still runs
        x, y = 50.6, 5.4
        for u in (49.6, 51.2):
            p.lathe(u, y, [(0.72, z), (0.74, z + 0.2), (0.68, z + 0.25), (0.68, z + 1.9), (0.42, z + 2.3), (0.16, z + 2.42)], "hall_teal", 22, sides=["frame", "hall_teal", "hall_teal", "hall_teal", "hall_teal"]); p.cyl((u, y, z + 2.4), (u, y, z + 2.75), 0.10, "pipe", 8)
            p.lathe(u, y, [(0.70, z + 1.2), (0.70, z + 1.34)], "hall_gold", 22, caps=False)
        p.tube(bend([(49.6, y, z + 2.7), (51.2, y, z + 2.7), (51.2, y, z + 2.4)], 0.2), 0.10, "pipe", 8)
        p.cyl((50.4, y - 0.12, z + 2.98), (50.4, y + 0.05, z + 2.98), 0.24, "frame", 18, cap="clock"); p.wire([(50.4, y - 0.13, z + 2.98), (50.5, y - 0.13, z + 3.12)], 0.9); p.box(50.36, 50.44, y - 0.04, y + 0.04, z + 2.7, z + 2.8, "pipe")
    with S.part("crane") as p:
        x, y = 48.4, 2.75
        p.cyl((x, y, z), (x, y, z + 0.35), 0.40, "unit_dark", 18); p.cyl((x, y, z + 0.3), (x, y, z + 5.0), 0.15, "unit_dark", 12); p.box(x - 0.2, x + 0.2, y - 0.2, y + 0.2, z + 4.7, z + 5.2, "frame")
        p.box(38.6, x + 1.4, y - 0.10, y + 0.10, z + 5.2, z + 5.42, "unit_dark"); p.tube([(x, y, z + 6.2), (39.4, y, z + 5.45)], 0.035, "frame", 6); p.tube([(x, y, z + 5.2), (x, y, z + 6.25)], 0.09, "unit_dark", 8); p.tube([(x, y, z + 6.2), (x + 1.3, y, z + 5.45)], 0.035, "frame", 6)
        p.box(x + 0.9, x + 1.5, y - 0.24, y + 0.24, z + 4.8, z + 5.2, "frame")
        p.box(39.6, 40.2, y - 0.14, y + 0.14, z + 5.05, z + 5.2, "frame")
    with S.part("net of the crane", line=0.8) as p:
        x, y, t = 39.9, 2.75, z + 3.7
        p.wire([(x, y, z + 5.1), (x, y, t + 0.7)], 1.0)
        for s in (-1, 1):
            p.wire([(x, y, t + 0.7), (x + s * 0.75, y, t)], 0.7)
        p.tube([(x + 0.78 * math.cos(math.tau * i / 16), y + 0.4 * math.sin(math.tau * i / 16), t) for i in range(17)], 0.045, "rail", 6)
        f = lambda u, v: (x + 0.76 * u * math.sqrt(max(0.0, 1 - (0.86 * v) ** 2)), y - 0.3, t - 1.5 * v)
        for i in range(-3, 4):
            p.wire([f(i / 3, k / 6) for k in range(7)], 0.4)
        for k in range(1, 6):
            p.wire([f(i / 3, k / 6) for i in range(-3, 4)], 0.4)
        p.mark(circle(x + 0.1, t - 0.95, 0.32, 16), y - 0.2, "hall_gold")


def top_floor():
    with S.part("bridge", floor=1) as p:
        p.ground(piece(TOP, 15, 52), F, 1.8, deep=1.0, top="hall_floor", ramp="hall_floor", smooth=True, ends="ab", rim="hall_post")
        p.box(9, 20.4, 3.4, 7.0, 15, 16, "edge", top="hall_floor", skip="kl"); p.box(15, 20.4, 1.8, 3.4, 15, 16, "edge", top="hall_floor", skip="fk")
        p.box(RIGHT, 52, 1.8, 8.0, 15, 16, "edge", top="hall_floor", skip="fk")
        red_line(p, piece(TOP, 15.1, 52))
    with S.part("under the bridge", sun=0) as p:
        soffit(p, piece(TOP, 15, 52), F + 0.04, 1.8, 1.0); p.box(9, 20.4, 3.4, 7.0, 14.88, 15.0, "hall_dark"); p.box(15, 20.4, 1.8, 3.4, 14.88, 15.0, "hall_dark")
        for x in (17.4, 23.0, 27.0, 31.0, 35.0, 39.0, 45.0, 50.4):
            z = at(TOP, x) - 1.1
            p.box(x - 0.18, x + 0.18, F + 0.35, 1.8, z - 0.3, z + 0.06, "hall_dark", skip="t")
    with S.part("rail of the bridge") as p:
        p.rail(piece(TOP, 19.4, 42.9), 19.4, 42.9, 1.66, "rail", 1.1, 2.6, 0.05)
        for x in (24.2, 34.6):                                             # a lifebelt, two buckets
            p.box(x - 0.2, x + 0.2, 1.0, 1.4, 17, 17.02, "hall_shade", skip="klrb")
        ring_(p, 27.0, 17.62, 0.34, 0.14, 1.52, "vend", "cloth")
        for x, k in ((24.0, 1.0), (24.55, 0.85)):
            p.lathe(x, 1.2, [(0.17 * k, 17), (0.23 * k, 17 + 0.44 * k), (0.25 * k, 17 + 0.46 * k), (0.20 * k, 17 + 0.42 * k)], "hall_teal", 16)
    pump_deck(); footbridge(); terrace()


def ring_(p, x, z, r, w, y, a, b):
    """A lifebelt: eight pieces, every second one pale."""
    for i in range(8):
        q = circle(x, z, r, 4, 45 * i + 10, 45 * i + 55); k = circle(x, z, r - w, 4, 45 * i + 10, 45 * i + 55)
        p.extrude(q + k[::-1], "xz", y - 0.05, y + 0.06, b if i % 2 else a)


def footbridge():
    line = piece(TOP, 52, 65)
    with S.part("footbridge", floor=1) as p:
        p.ground(line, F, 2.2, deep=0.40, top="deck", ramp="deck", side="deck_low", smooth=True)
        red_line(p, piece(TOP, 52.1, 64.9), 0.13, 0.13)
        x = 52.35
        while x < 65:                                                      # an open grating: the rain goes through it
            p.wire([(x, F + 0.14, at(TOP, x) + 0.005), (x, 2.15, at(TOP, x) + 0.005)], 0.4)
            x += 0.42
    with S.part("under the footbridge") as p:                              # an arch of steel
        low = [(52, 13.5)] + [(52 + 13 * i / 12, 13.5 + 2.55 * math.sin(math.pi * i / 12)) for i in range(1, 12)] + [(65, 13.5)]
        for y in (F + 0.45, 1.7):
            p.extrude([(a, b - 0.14) for a, b in low] + [(a, b + 0.14) for a, b in low[::-1]], "xz", y, y + 0.22, "deck")
            for i in range(1, 12):
                a, b = low[i]
                if at(TOP, a) - 0.45 - b > 0.3:
                    p.box(a - 0.06, a + 0.06, y + 0.04, y + 0.18, b, at(TOP, a) - 0.4, "deck")
        for i in range(0, 13, 2):
            a, b = low[i]
            p.box(a - 0.07, a + 0.07, F + 0.67, 1.7, b - 0.1, b + 0.08, "deck_low")
        p.box(51.6, 52.3, F + 0.3, 2.1, 12.9, 15.0, "hall_dark")
    with S.part("rail of the footbridge") as p:
        p.rail(piece(TOP, 52, 65), 52.1, 64.4, 2.08, "rail", 1.12, 1.6, 0.05)
    with S.part("lamp of the footbridge") as p:
        lamp_post(p, 59.0, 2.35, at(TOP, 59.0), 4.6, 1)
    with S.part("lamp of the footbridge, light", sun=0, floor=1, line=0) as p:
        lit_floor(p, 60.0, 0.4, 0, 2.4, 1.7, line=line)
    with S.part("lamp of the footbridge, light in the air", sun=0, line=0) as p:
        shine(p, 60.4, 2.35, 17 + 4.5, 16.7, 0.7, 4.2)
    with S.part("grating of the cylinder", floor=2) as p:
        z = 16.0
        for y in (F + 0.02, 1.9):
            p.box(65, 70, y, y + 0.22, z - 0.30, z - RIM, "deck")
        p.box(65, 70, F, F + 0.24, z - RIM, z, "deck_lip"); p.box(65, 70, 1.88, 2.12, z - RIM, z, "deck")
        n = 25
        for i in range(n):
            u = 65.06 + (5 - 0.12) * i / (n - 1)
            p.box(u - 0.045, u + 0.045, F + 0.24, 1.88, z - RIM, z, "deck", skip="fkb")
        for y in (-0.6, 0.6):
            p.box(65, 70, y - 0.04, y + 0.04, z - 0.2, z - 0.02, "deck_low", skip="t")


def lamp_post(p, x, y, z, h, s=1, mat="deck"):
    p.box(x - 0.18, x + 0.18, y - 0.18, y + 0.18, z, z + 0.45, "stone"); p.tube(bend([(x, y, z + 0.4), (x, y, z + h - 0.35), (x + s * 1.4, y, z + h)], 0.5), 0.07, mat, 8)
    a, b = sorted((x + s * 0.95, x + s * 1.9))
    p.box(a, b, y - 0.18, y + 0.18, z + h - 0.05, z + h + 0.09, mat); p.box(a + 0.08, b - 0.08, y - 0.14, y + 0.14, z + h - 0.13, z + h - 0.05, "lamp")


def terrace():
    z = 16.0
    with S.part("terrace", floor=1) as p:
        p.slab([(70, F), (96, F), (96, 8.4), (70, 8.4)], z, 1.0, top="lab_floor", side="lab_edge", lip="lab_lip", rim="hall_post")
        red_line(p, [(70.1, z), (80, z)])
        for x in (73, 76, 79, 82, 85, 88):
            p.wire([(x, F + 0.1, z + 0.004), (x, 8.3, z + 0.004)], 0.35)
        for y in (1.4, 4.4):
            p.wire([(70.1, y, z + 0.004), (96, y, z + 0.004)], 0.35)
    with S.part("house under the terrace") as p:
        p.box(70, 96, F + 0.25, 8.3, -14, 15.02, "under", skip="t")
        for u in (72.6, 78.0, 83.4):
            p.box(u, u + 0.9, F + 0.12, F + 0.25, -14, 15.02, "under", skip="tk")
        p.box(70, 96, F + 0.08, F + 0.25, 9.6, 9.85, "under", skip="k")
        for u, h in ((71.4, 1.2), (75.2, 1.9), (76.4, 0.8), (80.2, 1.4)):
            p.drip(u, 15.0, F + 0.25, h, "under_drip")
        p.tube(bend([(71.8, F + 0.1, 15.0), (71.8, F + 0.1, 11.4), (74.8, F + 0.1, 11.4), (74.8, F + 0.1, -14)], 0.4), 0.13, "pipe", 10)
    with S.part("windows of the staff") as p:
        for u, q, lit in ((75.6, 11.2, "warm"), (75.6, 5.6, "pane_dim"), (71.0, 6.2, "warm")):
            parts.window(p, u, q, 1.5, 1.7, F + 0.25, lit, "frame", (2, 1), "coping")
    with S.part("rail of the terrace") as p:                               # steel waves
        y = 8.1
        for q in (0.10, 1.12):
            p.box(70.2, 96, y - 0.04, y + 0.04, z + q, z + q + 0.07, "rail")
        x = 70.3
        while x < 95:
            p.wire([(x + 0.8 * i / 8, y - 0.05, z + 0.62 + 0.34 * math.sin(math.tau * i / 8)) for i in range(9)], 1.6)
            x += 0.8
        for i in range(13):
            p.box(70.2 + 2 * i, 70.3 + 2 * i, y - 0.05, y + 0.05, z, z + 1.15, "rail")
        p.tube([(70.25, 3.0, z + 1.12), (70.25, y, z + 1.12)], 0.045, "rail", 6); p.tube([(70.25, 3.0, z + 0.6), (70.25, y, z + 0.6)], 0.03, "rail", 6); p.box(70.2, 70.3, 2.95, 3.05, z, z + 1.12, "rail")
    with S.part("telescopes") as p:
        for x in (71.9, 77.4):
            p.cyl((x, 6.9, z), (x, 6.9, z + 1.0), 0.09, "unit_dark", 8); p.cyl((x, 6.9, z), (x, 6.9, z + 0.08), 0.3, "unit_dark", 14)
            p.cyl((x - 0.16, 6.6, z + 1.12), (x + 0.10, 7.2, z + 1.26), 0.17, "hall_teal", 14); p.cyl((x - 0.18, 6.52, z + 1.11), (x - 0.16, 6.6, z + 1.12), 0.21, "frame", 14)
    with S.part("lamps of the terrace") as p:
        for x, s in ((79.4, -1), (86.0, -1), (92.6, -1)):
            lamp_post(p, x, 4.9, z, 5.4, s)
    with S.part("lamps of the terrace, light", sun=0, floor=1, line=0) as p:
        for x in (78.0, 84.6):
            lit_floor(p, x, 3.4, z, 2.8, 2.0)
    with S.part("lamps of the terrace, light in the air", sun=0, line=0) as p:
        for x in (78.0, 84.6):
            shine(p, x, 4.9, z + 5.26, z, 0.8, 4.8)


def lift():
    """The round lift: a cabin without a front, between two brass rails."""
    x, y, z, r = 13.0, 0.75, 8.0, 2.06
    around = lambda a, q=r: (x + q * math.cos(math.radians(a)), y + q * math.sin(math.radians(a)))
    with S.part("lift", lift=0) as p:
        p.slab(circle(x, y, r, 36), z, 0.20, top="hall_floor", side="hall_gold", lip="lab_lip")
        p.lathe(x, y, [(r, z + 4.30), (r + 0.05, z + 4.34), (r + 0.05, z + 4.56), (r * 0.8, z + 4.78), (0.3, z + 4.95)], "hall_gold", 32, sides=["hall_gold", "hall_gold", "hall_dark", "hall_dark"])
        p.lathe(x, y, [(0.95, z + 4.24), (0.95, z + 4.31)], "lamp", 24)
        for a in (12, 38, 64, 90, 116, 142, 168):
            u, v = around(a, r - 0.08)
            p.box(u - 0.045, u + 0.045, v - 0.045, v + 0.045, z, z + 4.32, "hall_gold", skip="tb")
        for h, k in ((1.05, 0.05), (0.18, 0.04), (3.4, 0.035)):
            p.tube([(*around(a, r - 0.08), z + h) for a in range(12, 169, 12)], k, "hall_gold", 6)
    with S.part("shaft of the lift") as p:
        for a in (30, 150):
            u, v = around(a, r + 0.34)
            p.box(u - 0.10, u + 0.10, v - 0.10, v + 0.10, 8.0, 22.6, "hall_gold")
        for h in (11.2, 14.9, 19.0, 22.4):
            q, i = [around(a, r + 0.50) for a in range(4, 177, 9)], [around(a, r + 0.28) for a in range(4, 177, 9)]
            p.extrude(q + i[::-1], "xy", h, h + (0.30 if h != 14.9 else 1.0), "hall_gold")
        p.box(x - 1.6, x + 1.6, y + 0.9, y + 1.5, 22.9, 23.3, "hall_dark"); p.cyl((x, y + 0.6, 22.9), (x, y + 0.9, 22.9), 0.62, "hall_gold", 26); p.cyl((x, y + 0.55, 22.9), (x, y + 0.6, 22.9), 0.14, "frame", 12)
        ring(p, x, 22.9, 0.42, 0.05, y + 0.6, "ink", 24)
    with S.part("cable of the lift") as p:
        for s in (-0.6, 0.6):
            p.wire([(x + s, y + 0.75, 22.9), (x + s, y + 0.75, 20.6)], 0.9)
    with S.part("light under the lift", sun=0, floor=1, line=0) as p:
        lit_floor(p, x, y, 8.0, 2.6, 2.2)


#CALLS
far_water(); tank_ends(); weeds(); life(); tank_front(); foot_things()
street(); facade(); diving_bell(); neon_sign(); house_front()
ground_floor(); entrance_hall(); submarine(); end_wall()
middle_floor(); tunnel(); walls(); lift()
cove(); top_floor()

