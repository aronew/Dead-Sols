def board_of_signs(name, x0, x1, z0, z1, y, up=(), down=(), only=None, mat="hall_teal", hang=None, ink="hall_line"):
    """A sign that says one thing to somebody on the way up and another to somebody on the way down.
    up, down: lists of (text, x, height of its foot, how high) and of arrows, which are lists of points."""
    how = dict(when=only) if only else {}
    with S.part(name, **how) as p:
        p.box(x0, x1, y, y + 0.14, z0, z1, mat); p.box(x0 - 0.05, x1 + 0.05, y - 0.03, y + 0.17, z1, z1 + 0.07, "frame")
        if hang:
            for x in (x0 + 0.25, x1 - 0.31):
                p.box(x, x + 0.06, y + 0.04, y + 0.10, z1 + 0.07, hang, "frame")
    for when, what in ((1, up), (2, down)):
        if not what:
            continue
        with S.part(f"{name}, what it says {when}", when=when, reads=1) as p:
            for w in what:
                if isinstance(w[0], str):
                    letters(p, w[0], [w[1]], w[2], w[3], y, ink, 0.17)
                elif isinstance(w[0], (int, float)):
                    runner(p, w[0], w[1], w[2], y, ink, w[3])
                else:
                    turn_back(p, list(w), y, 0.15, ink)


def signs():
    # the hall: on the wall under the whale's head
    board_of_signs("sign in the hall", 17.5, 20.3, 3.32, 4.28, 7.9, (("2F", 18.3, 3.52, 0.56), ((18.95, 3.8), (19.65, 3.8))), (("EXIT", 19.25, 3.52, 0.56), ((18.35, 3.8), (17.95, 3.8))))
    # the foot of the tank
    board_of_signs("sign at the foot of the tank", 37.4, 40.6, 2.55, 3.55, 2.4, (("2F", 38.3, 2.76, 0.58), ((38.95, 3.05), (39.95, 3.05))), (("EXIT", 39.55, 2.76, 0.58), ((38.55, 3.05), (37.95, 3.05))), hang=5.3)
    # the end of the tank, over the round window: up the rocks
    board_of_signs("sign at the cove", 49.35, 51.75, 3.85, 4.85, PANE - 0.16, (("2F", 50.0, 4.06, 0.58), ((50.55, 4.08), (51.2, 4.55))), (("EXIT", 50.95, 4.10, 0.5), ((50.15, 4.35), (49.75, 4.35))))
    # the end of the tunnel
    board_of_signs("sign at the end of the tunnel", 54.5, 56.8, 7.45, 8.3, 2.86, (("2F", 56.1, 7.62, 0.5), ((55.55, 7.87), (55.0, 7.87))), (("EXIT", 55.35, 7.62, 0.5), ((56.1, 8.1), (56.55, 8.1), (56.55, 7.75), (56.2, 7.75))))
    # the wall over the mouth of the tunnel
    board_of_signs("sign at the lift", 15.7, 18.3, 13.35, 14.35, 1.3, (("3F", 17.5, 13.56, 0.58), ((16.9, 13.6), (16.2, 13.6), (16.2, 14.0))), (("1F", 16.4, 13.56, 0.58), ((17.0, 13.85), (17.75, 13.85))), hang=14.95)
    board_of_signs("sign on the landing", 16.0, 18.6, 20.5, 21.5, 1.3, (((16.6, 21.0), (17.85, 21.0)),), (("1F", 17.8, 20.71, 0.58), ((17.2, 21.25), (16.5, 21.25), (16.5, 20.98))), hang=23.7)
    # the roof: out, this way
    with S.part("posts of the sign on the roof", when=1) as p:
        for x in (72.9, 76.0):
            p.box(x - 0.07, x + 0.07, 4.05, 4.19, 16, 19.2, "deck"); p.box(x - 0.2, x + 0.2, 3.92, 4.32, 16, 16.12, "deck")
    with S.part("sign on the roof", when=1, reads=1) as p:
        a, b, z0, z1, y = 72.6, 76.3, 18.85, 20.15, 3.85
        p.box(a, b, y, y + 0.34, z0, z1, "navy", front="exit"); p.box(a - 0.06, b + 0.06, y - 0.04, y + 0.38, z1, z1 + 0.08, "frame"); p.box(a - 0.06, b + 0.06, y - 0.04, y + 0.38, z0 - 0.08, z0, "frame")
        runner(p, 73.05, 18.98, 1.05, y, "exit_ink"); along(p, (74.35, 19.5), (75.45, 19.5), 0.2, y, "exit_ink")
    with S.part("sign on the roof, light", when=1, sun=0, floor=1, line=0) as p:
        lit_floor(p, 74.5, 3.0, 16, 2.4, 1.5)
    # coming down: head first into the empty tank
    with S.part("sign at the empty tank", when=2, reads=1) as p:
        x, y, z = 72.0, 3.6, 18.6
        p.box(x - 0.07, x + 0.07, y + 0.05, y + 0.17, 16, 17.7, "deck"); p.box(x - 0.2, x + 0.2, y - 0.08, y + 0.3, 16, 16.12, "deck")
        p.cyl((x, y, z), (x, y + 0.12, z), 0.98, "hall_teal", 34, cap="hall_teal"); ring(p, x, z, 0.86, 0.09, y, "hall_line", 34)
        turn_back(p, [(x - 0.52, z + 0.42), (x - 0.52, z - 0.25)], y, 0.17, "hall_line")
        diver(p, x + 0.12, z, y, "hall_line")
    # the way out, for those who come down: at the doors and on the plaza
    board_of_signs("sign over the doors, inside", 11.3, 13.7, 3.5, 4.4, 7.9, (), ((12.35, 3.6, 0.72, -1), ((12.1, 3.95), (11.65, 3.95))), only=2, mat="exit", ink="exit_ink")
    with S.part("sign on the plaza", when=2) as p:
        for x in (1.3, 3.9):
            p.box(x - 0.06, x + 0.06, 3.4, 3.52, 0, 3.3, "deck"); p.box(x - 0.18, x + 0.18, 3.28, 3.64, 0, 0.12, "deck")
        p.box(0.95, 4.25, 3.24, 3.56, 2.9, 4.1, "navy", front="exit"); p.box(0.9, 4.3, 3.2, 3.6, 4.1, 4.18, "frame"); p.box(0.9, 4.3, 3.2, 3.6, 2.82, 2.9, "frame")
    with S.part("sign on the plaza, what it says", when=2, reads=1) as p:
        runner(p, 3.85, 3.02, 0.96, 3.24, "exit_ink", -1); along(p, (2.6, 3.5), (1.6, 3.5), 0.19, 3.24, "exit_ink")


def diver(p, x, z, y, mat):
    """Somebody who dives in, head first."""
    p.mark(circle(x + 0.02, z - 0.46, 0.13, 16), y, mat)
    p.mark([(x - 0.12, z - 0.28), (x + 0.14, z - 0.28), (x + 0.22, z + 0.12), (x + 0.02, z + 0.12)], y, mat)
    stroke(p, [(x + 0.12, z + 0.08), (x + 0.20, z + 0.40), (x + 0.38, z + 0.62)], 0.13, y, mat); stroke(p, [(x + 0.08, z + 0.08), (x + 0.36, z + 0.26), (x + 0.30, z + 0.55)], 0.11, y, mat)
    stroke(p, [(x - 0.04, z - 0.26), (x - 0.16, z - 0.48), (x - 0.08, z - 0.70)], 0.09, y, mat); stroke(p, [(x + 0.10, z - 0.26), (x + 0.20, z - 0.48), (x + 0.10, z - 0.70)], 0.09, y, mat)


def neighbours():
    """Houses in the mist, so that the cove and the street are not alone."""
    with S.part("neighbour behind the cove", fog=0.42, cast=0, line=0.7) as p:
        p.box(55.5, 63.6, 24, 30, -24, 6.6, "hall_wall"); p.box(55.2, 63.9, 23.7, 30.3, 6.6, 7.1, "hall_teal"); p.box(57.0, 59.4, 26, 28, 7.1, 9.0, "hall_wall"); p.box(56.8, 59.6, 25.8, 28.2, 9.0, 9.2, "hall_teal")
        for i in range(5):
            for j in range(4):
                parts.window(p, 56.2 + 1.45 * i, 4.4 - 2.3 * j, 0.8, 1.3, 24, "window" if (i * 3 + j) % 4 == 0 else "pane_dim", "frame", (1, 1), "coping")
        p.tube([(61.6, 25, 7.1), (61.6, 25, 9.4)], 0.06, "frame", 6)
    with S.part("neighbour behind the bay", fog=0.58, cast=0, line=0.6) as p:
        p.box(66.5, 74.5, 34, 40, -24, 12.4, "navy"); p.box(66.2, 74.8, 33.7, 40.3, 12.4, 12.9, "navy_edge"); p.lathe(70.4, 37, [(1.7, 14.0), (1.75, 14.2), (1.75, 16.0), (0.2, 17.0)], "hall_teal", 16)
        for u in (69.2, 71.6):
            p.box(u - 0.1, u + 0.1, 36, 36.2, 12.9, 14.0, "frame")
        for i in range(5):
            for j in range(5):
                if (i * 5 + j * 3) % 7 != 1:
                    p.box(67.2 + 1.5 * i, 67.9 + 1.5 * i, 33.94, 34, 10.2 - 2.4 * j, 11.4 - 2.4 * j, "window" if (i + 2 * j) % 3 == 0 else "pane_dim", skip="klrtb")


def cove_lamps():
    with S.part("lamps of the cove") as p:
        lamp_post(p, 60.3, 4.25, 2.0, 5.2, -1)
        p.box(55.2, 56.6, 0.4, 0.7, 5.80, 5.88, "frame", bottom="lamp")
    with S.part("lamps of the cove, light", sun=0, floor=1, line=0) as p:
        lit_floor(p, 58.4, 1.6, 2.0, 2.3, 1.9); sheet(p, [(52.2, 3.6), (54.8, 3.6), (54.9, -0.9), (53.6, -1.2), (52.4, 0.2)], piece(GROUND, 52, 55), "hall_pool")
    with S.part("lamps of the cove, light in the air", sun=0, line=0) as p:
        shine(p, 58.85, 4.25, 7.05, 2.0, 0.8, 4.4); shine(p, 55.9, 2.2, 5.8, 2.0, 1.2, 3.0)
    with S.part("lamp in the empty tank", when=2) as p:                   # so that nobody jumps into a black hole
        p.box(66.6, 68.4, 1.86, 2.0, 15.5, 15.66, "frame", bottom="lamp"); p.box(67.2, 67.8, 2.6, 2.9, 5.1, 5.5, "hall_cab", front="lamp")
    with S.part("lamp in the empty tank, light", when=2, sun=0, line=0) as p:
        shine(p, 67.5, 2.3, 15.5, 5.0, 1.6, 5.2); lit_floor(p, 67.5, 0.8, 5.0, 2.3, 1.9)


def cove():
    """The penguins' cove: moulded rocks under the open sky, between the two tanks. Here the way turns round."""
    line = piece(GROUND, 52, 64)
    with S.part("rocks", floor=1) as p:
        p.ground(line, F, 4.6, deep=10, top="lab_floor", ramp="lab_floor", side="lab_wall", lip="lab_lip", smooth=True)
    with S.part("rocks, their foot") as p:                                 # the pale crust ends in a broken edge, below it is dark
        low = {52: -1.9, 53.1: -1.5, 54.3: -2.0, 55: -1.35, 55.9: 0.35, 57.0: 0.95, 57.9: 0.55, 59.2: 1.05, 60.3: 0.62, 61.0: 0.9, 61.6: 3.5, 62.4: 3.05, 63.3: 3.75, 64.0: 3.3}
        q = sorted(low.items())
        p.mark([(52, -14), (64, -14)] + q[::-1], F, "under", 0.012); p.wire([(a, F - 0.016, b) for a, b in q], 0.8)
        for a, b, c, d in ((57.9, 0.55, 58.1, 1.35), (60.3, 0.62, 60.0, 1.3), (62.4, 3.05, 62.7, 4.3), (56.2, 0.5, 56.0, 1.2)):
            p.wire([(a, F - 0.014, b), ((a + c) / 2 + 0.09, F - 0.014, (b + d) / 2), (c, F - 0.014, d)], 0.5)
        for _ in range(8):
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
    for i, (x, y, z, k, s) in enumerate(((52.9, 5.4, -0.9, 0.95, 1), (59.4, 3.5, 2.0, 0.95, -1), (57.0, 4.0, 2.0, 0.8, 1))):
        with S.part(f"penguin {i}", line=0.9) as p:
            penguin(p, x, y, z, k, s)
    side_of_the_tank_house(); cylinder(); cove_lamps(); neighbours()


def tunnel():
    arch = smooth(ARCH, 4)

    def frame(p, x, w, thick, mat, side=None):
        foot = at(TUNNEL, x)
        q = [(y, foot + (z - 6.0) * (12.05 - foot) / 6.05) for y, z in arch]
        i = [(y - thick if z < 9.5 else y - thick * 0.4, z - (0.0 if z < 9.5 else thick)) for y, z in q]
        p.extrude(q + i[::-1], "yz", x - w, x + w, mat, side=side)
    with S.part("crown of the tunnel", sun=0) as p:
        a, b = 21.45, 49.3
        p.box(a, b, F + 0.02, -0.1, 12, 13, "hall_dark", skip="lr"); p.box(a, b, F, F + 0.02, 12.78, 12.9, "hall_post", skip="lr"); p.box(a, b, F, F + 0.02, 12.1, 12.22, "hall_post", skip="lr")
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
            p.extrude([(-0.1, 13.0), (-0.1, 14.95)] + [(8.0, 14.95), (8.0, 7.0 if x < 30 else 6.0), (BACK, 7.0 if x < 30 else 6.0)] + arch[1:][: -1], "yz", x, x + 0.6 if x < 30 else 50, "hall_wall", side="hall_dark")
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
        g = at(GROUND, 54.15)
        p.box(53.8, 54.5, 2.3, 3.0, g - 0.3, 6.0, "hall_post"); p.box(53.55, 54.75, 2.05, 3.25, g - 0.4, g + 0.28, "hall_dark")
        for s in (-1, 1):
            p.extrude([(54.15 + s * 0.35, 4.2), (54.15 + s * 0.35, 4.7), (54.15 + s * 1.5, 5.95), (54.15 + s * 1.95, 5.95)], "xz", 2.5, 2.8, "hall_post")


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
            p.box(u - 0.10, u + 0.10, v - 0.10, v + 0.10, 8.0, 22.95, "hall_gold")
        for h in (11.2, 14.9, 19.0, 22.4):
            q, i = [around(a, r + 0.50) for a in range(4, 177, 9)], [around(a, r + 0.28) for a in range(4, 177, 9)]
            p.extrude(q + i[::-1], "xy", h, h + (0.30 if h != 14.9 else 1.0), "hall_gold")
        v = around(30, r + 0.34)[1]
        p.box(x - 2.3, x + 2.3, v - 0.16, v + 0.16, 22.95, 23.3, "hall_dark"); p.box(x - 0.3, x + 0.3, v - 0.5, v - 0.16, 22.9, 23.25, "hall_dark")
        p.cyl((x, v - 0.75, 22.75), (x, v - 0.5, 22.75), 0.62, "hall_gold", 26); p.cyl((x, v - 0.8, 22.75), (x, v - 0.75, 22.75), 0.14, "frame", 12)
        ring(p, x, 22.75, 0.42, 0.05, v - 0.75, "ink", 24)
    with S.part("cable of the lift") as p:                                 # it runs down behind the cabin
        for s in (-0.6, 0.6):
            p.wire([(x + s, y + r + 0.14, 22.75), (x + s, y + r + 0.14, 8.2)], 0.9)
    with S.part("light under the lift", sun=0, floor=1, line=0) as p:
        lit_floor(p, x, y, 8.0, 2.6, 2.2)


#CALLS
far_water(); tank_ends(); weeds(); life(); tank_front(); foot_things()
street(); facade(); diving_bell(); neon_sign(); house_front()
ground_floor(); entrance_hall(); submarine(); end_wall()
middle_floor(); tunnel(); walls(); lift()
cove(); top_floor(); signs()

