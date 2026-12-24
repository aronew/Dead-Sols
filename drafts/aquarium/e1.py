def house_front():
    """The side of the house one sees from the plaza: a dark pier over the open doors."""
    with S.part("house front") as p:
        p.box(9, 11, F, 8.5, 5, 27, "navy"); p.box(9, 11, 3.6, 8.5, 0, 5, "navy")
        p.box(8.94, 11.06, F - 0.06, 3.7, 4.86, 5.14, "navy_edge"); p.box(8.94, 11.06, F - 0.06, 8.5, 8.55, 8.75, "navy_edge")
        for z in (12.4, 16.2, 20.0, 23.8):
            p.wire([(9, F - 0.008, z), (11, F - 0.008, z)], 0.5)
        for x, z, h in ((9.3, 4.86 + 3.6, 0.9), (10.7, 12.4, 1.3), (9.5, 20.0, 1.6), (10.5, 23.8, 0.8)):
            p.drip(x, z, F, h, "navy_drip")
        p.bolts([(9.22, z) for z in (6.0, 7.2, 9.6, 11.0)] + [(10.78, z) for z in (6.0, 7.2, 9.6, 11.0)], F, 0.05, 0.5)
        for x in (9.0, 10.86):                                             # the doors stand open: four leaves folded against the wall
            p.box(x, x + 0.14, 3.3, 3.6, 0, 4.86, "frame")
        for i, x in enumerate((9.18, 9.62, 10.06, 10.48)):
            p.box(x, x + 0.40, 3.46 - 0.05 * (i % 2), 3.6, 0.05, 4.4, "frame"); p.mark(rect(x + 0.06, x + 0.34, 0.5, 4.25), 3.46 - 0.05 * (i % 2), "warm")
            p.mark(rect(x + 0.06, x + 0.34, 1.6, 1.7), 3.46 - 0.05 * (i % 2), "frame", 0.012)
    with S.part("lamp over the doors", sun=0) as p:
        p.box(9.2, 10.8, -0.6, 2.6, 4.74, 4.86, "frame", bottom="lamp")
    with S.part("lamp over the doors, light", sun=0, floor=1, line=0) as p:
        lit_floor(p, 9.9, 1.0, 0, 2.5, 2.3)
    with S.part("lamp over the doors, light in the air", sun=0, line=0) as p:
        shine(p, 10.0, 2.9, 4.7, 0.01, 1.6, 4.4)


def facade():
    """The old front hall: a pale wall under a roof like two waves."""
    y = 8.6
    x0, x1 = 0.6, 9.1
    top = [(x0 + (x1 - x0) * i / 34, 10.2 + 1.15 * abs(math.sin(math.pi * (i / 34) * 2.0)) ** 0.8) for i in range(35)]
    with S.part("old front hall") as p:
        p.extrude([(x0, 0), (x1, 0)] + top[::-1], "xz", y, y + 6, "hall_wall")
        p.extrude([(a, b) for a, b in top] + [(a, b + 0.36) for a, b in top[::-1]], "xz", y - 0.5, y + 6.2, "hall_teal")
        p.box(x0 - 0.08, x1, y - 0.10, y, 0, 1.0, "hall_teal", skip="k"); p.box(x0 - 0.12, x1, y - 0.16, y, 1.0, 1.14, "hall_post", skip="k")
        for k in range(9):                                                 # painted waves
            c = x0 + 0.62 + 0.95 * k
            for r in (0.40, 0.20):
                stroke(p, [(c + r * math.cos(math.radians(g)), 1.66 + r * math.sin(math.radians(g))) for g in range(0, 181, 20)], 0.07, y, "hall_teal")
        p.drip(1.2, 10.2, y, 1.7, "stone_drip"); p.drip(1.36, 10.2, y, 0.8, "stone_drip"); p.drip(4.9, 10.2, y, 1.1, "stone_drip"); p.crack(1.7, 4.6, y, 0.9)
        p.tube([(1.0, y - 0.14, 1.1), (1.0, y - 0.14, 10.1)], 0.08, "pipe", 8)


def street():
    """What the plaza opens to: a wet street that goes on, a tram that waits, and lamps that get smaller."""
    with S.part("street behind the plaza", floor=1) as p:
        p.box(-24, 0.6, 14.0, 26, -0.3, 0, "asphalt", skip="fklr")
    with S.part("tram stop", line=0.9) as p:
        p.box(-24, 0.4, 11.4, 11.7, 0, 0.14, "coping")
        for x in (-3.0, -0.2):
            p.box(x - 0.06, x + 0.06, 9.0, 9.12, 0, 2.7, "frame")
        p.box(-3.4, 0.2, 8.5, 10.4, 2.7, 2.86, "hall_teal", bottom="ceil"); p.box(-2.8, -0.5, 9.3, 9.75, 0.42, 0.55, "seat_out")
        for x in (-2.6, -0.7):
            p.box(x - 0.05, x + 0.05, 9.45, 9.6, 0, 0.42, "frame")
        p.box(-3.02, -0.18, 9.98, 10.02, 0.5, 2.7, "pane")
    with S.part("tram", line=0.85) as p:
        x0, x1, y = -15.5, -1.4, 13.0
        p.extrude(rounded(x0, x1, 0.45, 3.9, 0.35, 4, "cd"), "xz", y, y + 2.4, "hall_cream"); p.box(x0 + 0.4, x1 - 0.4, y + 0.2, y + 2.2, 0.08, 0.45, "frame")
        p.mark(rect(x0, x1, 0.55, 1.35), y, "hall_teal"); p.box(x0 + 1, x1 - 1.4, y + 0.4, y + 2.0, 3.9, 4.15, "unit")
        u = x0 + 0.5
        while u + 1.5 < x1:
            p.mark(rounded(u, u + 1.45, 1.75, 3.2, 0.12, 2), y, "window"); p.mark(rect(u, u + 1.45, 2.95, 3.12), y, "window_shade", 0.012)
            u += 1.75
        p.tube([(x1 - 3.0, y + 1.2, 4.15), (x1 - 4.2, y + 1.2, 4.9), (x1 - 3.0, y + 1.2, 5.7)], 0.05, "frame", 6)
        p.wire([(-40, y + 1.2, 5.75), (20, y + 1.2, 5.75)], 0.6)
    with S.part("lamps of the street") as p:
        for x, y, h in ((-0.6, 7.0, 6.2), (-7.2, 11.0, 6.2), (-15.0, 17.0, 6.2)):
            p.box(x - 0.16, x + 0.16, y - 0.16, y + 0.16, 0, 0.5, "stone"); p.tube(bend([(x, y, 0.4), (x, y, h - 0.4), (x + 1.4, y, h)], 0.5), 0.075, "deck", 8)
            p.box(x + 0.9, x + 1.9, y - 0.18, y + 0.18, h - 0.06, h + 0.08, "deck"); p.box(x + 1.0, x + 1.8, y - 0.14, y + 0.14, h - 0.14, h - 0.06, "lamp")
    with S.part("lamps of the street, light", sun=0, floor=1, line=0) as p:
        lit_floor(p, 0.8, 5.6, 0, 2.6, 2.2); lit_floor(p, -5.8, 10.4, 0, 2.6, 1.6)
    with S.part("lamps of the street, light in the air", sun=0, line=0) as p:
        shine(p, 0.8, 7.0, 6.06, 0, 0.8, 5.0); shine(p, -5.8, 11.0, 6.06, 0, 0.8, 5.0)


def diving_bell():
    """The ticket booth: an old iron diving bell on three feet."""
    x, y = 6.5, 2.0
    with S.part("diving bell") as p:
        p.lathe(x, y, [(1.30, 0.42), (1.42, 0.42), (1.42, 0.72), (1.30, 0.72), (1.22, 1.9), (1.06, 2.36), (0.72, 2.62), (0.5, 2.66), (0.5, 2.88)], "vend_low", 30, sides=["frame", "rail", "rail", "vend_low", "vend_low", "vend_low", "vend_low", "rail"])
        p.lathe(x, y, [(1.265, 1.42), (1.265, 1.56)], "rail", 30, caps=False)
        for a in (200, 270, 340):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            p.box(x + 1.2 * c - 0.13, x + 1.2 * c + 0.13, y + 1.2 * s - 0.13, y + 1.2 * s + 0.13, 0, 0.5, "frame", skip="b")
        for i in range(11):                                                # rivets, as short strokes
            a = math.radians(196 + 14.8 * i)
            c, s = math.cos(a), math.sin(a)
            p.wire([(x + 1.44 * c - 0.03, y + 1.44 * s, 0.57), (x + 1.44 * c + 0.03, y + 1.44 * s, 0.57)], 0.9)
        p.cyl((x - 0.12, 0.62, 1.28), (x - 0.12, 0.95, 1.28), 0.60, "rail", 26, cap="rail"); p.cyl((x - 0.12, 0.60, 1.28), (x - 0.12, 0.80, 1.28), 0.47, "frame", 24)
    with S.part("light in the diving bell", sun=0) as p:
        p.mark(circle(x - 0.12, 1.28, 0.43, 24), 0.60, "warm", 0.012)
        p.mark(cut(circle(x - 0.12, 1.28, 0.43, 24), x - 1, x + 1, 0.8, 1.10), 0.60, "warm_dark", 0.02)
        p.mark([(x + 0.02, 1.10), (x + 0.02, 1.34), (x + 0.10, 1.44), (x + 0.20, 1.34), (x + 0.22, 1.10)], 0.60, "warm_deep", 0.026)                                   # who sells the tickets
    with S.part("ledge of the diving bell") as p:
        p.box(x - 0.62, x + 0.38, 0.42, 0.70, 0.70, 0.78, "coping"); p.box(x + 0.62, x + 1.12, 0.93, 0.97, 1.0, 1.62, "sign")
        for z in (1.14, 1.28, 1.42):
            p.wire([(x + 0.70, 0.925, z), (x + 1.04, 0.925, z)], 0.6)
    with S.part("lid of the diving bell", floor=2) as p:
        p.box(5, 8, -0.74, 3.0, 3 - RIM, 3, "deck_lip", top="fascia", bottom="deck_low"); p.box(5.05, 7.95, -0.68, -0.58, 2.78, 3 - RIM, "rail")
        for u in (5.5, 6.5, 7.5):
            p.box(u - 0.07, u + 0.07, -0.6, 2.9, 2.72, 3 - RIM, "rail", skip="t")
    with S.part("shadow of the diving bell", sun=0, floor=1, line=0) as p:
        sheet(p, [(x + 1.6 * math.cos(math.tau * i / 20) - 0.3, y + 1.5 * math.sin(math.tau * i / 20)) for i in range(20)], 0.0, "hall_shade")


def neon_sign():
    """The house sign: the spotted fish in a ring of light, over the plaza."""
    x, y, z, r = 5.55, 1.1, 6.35, 1.95
    with S.part("neon sign, box") as p:
        p.extrude(circle(x, z, r, 40), "xz", y, y + 0.4, "neon_box")
        for h in (z + 0.9, z - 0.9):
            p.box(x + 1.6, 9.0, y + 0.14, y + 0.28, h - 0.07, h + 0.07, "frame")
    with S.part("neon sign", reads=1) as p:
        for q, w, mat in ((r - 0.14, 0.10, "neon_a"), (r - 0.34, 0.05, "neon_a")):
            stroke(p, circle(x, z, q, 44) + [circle(x, z, q, 44)[0], circle(x, z, q, 44)[1]], w, y, mat)
        P = lambda *q: [(x + 0.05 + 0.205 * a, z + 0.42 + 0.235 * b) for a, b in q]
        line = lambda q, w=0.085, mat="neon_b", closed=False: stroke(p, smooth(P(*q), 4, closed), w, y, mat)
        line(((-4.9, 0.60), (-3.2, 1.10), (-1.2, 1.70), (1.0, 2.05), (3.2, 2.15), (5.1, 1.90), (6.4, 1.40), (7.2, 0.60), (6.9, -0.35), (6.2, -0.98), (4.8, -1.50), (2.8, -1.70), (0.6, -1.50), (-1.6, -1.00), (-3.6, -0.38), (-5.2, 0.02)))
        line(((-4.9, 0.60), (-6.0, 1.3), (-7.4, 3.0), (-7.2, 1.2), (-6.4, 0.2), (-7.2, -1.8), (-5.9, -0.7), (-5.2, 0.02)))
        line(((2.8, 2.2), (1.9, 3.1), (0.6, 3.2), (0.3, 2.1)), 0.07); line(((2.8, -1.7), (1.6, -2.9), (0.4, -3.1), (0.9, -1.8)), 0.07)
        for i in range(6):
            p.mark(circle(*P((3.9 - 1.42 * i, 0.55 + 0.02 * i))[0], 0.075 - 0.007 * i, 10), y, "neon_c")
        p.mark(circle(*P((5.9, 0.75))[0], 0.075, 12), y, "neon_a")
        for i, c in enumerate("アクア"):
            for s in parts.KANA[c]:
                stroke(p, [(x + (i - 1) * 0.62 + (u - 0.5) * 0.46, z - 1.20 + v * 0.46) for u, v in s], 0.075, y, "neon_c")


def entrance_hall():
    y, x1, z = 8.0, LEFT - 0.6, 7.0
    with S.part("back of the entrance hall") as p:
        p.box(9, x1 + 0.1, y, y + 0.5, -0.5, z, "hall_wall"); p.box(11, x1 + 0.1, y - 0.07, y, 0, 0.95, "hall_teal", skip="k"); p.box(11, x1 + 0.1, y - 0.13, y, 0.95, 1.07, "hall_post", skip="k")
        for u in (14.2, 17.4):
            p.wire([(u, y - 0.01, 1.07), (u, y - 0.01, 6.8)], 0.35)
        p.drip(19.9, 6.8, y, 1.5, "wall_drip"); p.drip(20.05, 6.8, y, 0.7, "wall_drip")
        poster(p, 11.9, 1.7, 1.0, 1.5, y, R)
    with S.part("map of the house") as p:
        a, b = 17.9, 20.0
        p.box(a, b, y - 0.12, y, 1.45, 3.05, "hall_teal"); p.box(a - 0.06, b + 0.06, y - 0.16, y, 3.05, 3.13, "frame")
        stroke(p, [(a + 0.2, 1.75), (a + 1.6, 1.75), (a + 1.6, 2.25), (a + 0.5, 2.25), (a + 0.5, 2.75), (b - 0.2, 2.75)], 0.07, y - 0.12, "hall_line"); p.mark(circle(a + 0.2, 1.75, 0.11, 12), y - 0.12, "hall_red", 0.02); p.mark(rounded(a + 0.72, a + 1.4, 2.42, 2.6, 0.05, 2), y - 0.12, "aquarium_top", 0.015)
    with S.part("light in the entrance hall", sun=0, line=0) as p:
        slanted(p, 11.0, 2.6, y, 11, x1, 1.07, 6.86, lift=0.03); slanted(p, 14.4, 0.7, y, 11, x1, 1.07, 6.86, lift=0.03)
        lit_wall(p, 13.0, y, 1.07, 6.3, 2.0, 11.0, x1); lit_wall(p, 18.9, y, 1.07, 6.3, 1.9, 11.0, x1)
    with S.part("lamps of the entrance hall", sun=0) as p:
        wall_lamp(p, 13.0, y, 6.35); wall_lamp(p, 18.9, y, 6.35)
    with S.part("turnstiles") as p:
        for i, q in enumerate((1.7, 3.3, 4.9)):
            p.box(12.3, 13.7, q, q + 0.42, 0, 1.02, "unit"); p.box(12.24, 13.76, q - 0.04, q + 0.46, 1.02, 1.12, "frame"); p.mark(rect(12.5, 12.9, 0.62, 0.84), q, "hall_teal"); p.mark(circle(13.35, 0.72, 0.10, 12), q, "hall_gold")
            if i < 2:
                for a in (0.0, 0.42, -0.42):
                    p.cyl((13.0, q + 0.42, 0.86), (13.0 + a, q + 1.25, 0.86 - abs(a) * 0.9 + (0.0 if a else 0.05)), 0.035, "rail", 6)
        p.poly([(12.0, 1.2, 0.007), (14.0, 1.2, 0.007), (14.0, 5.6, 0.007), (12.0, 5.6, 0.007)], "hall_shade")
    skeleton()


def skeleton():
    """A whale that has hung here since the house was opened."""
    y = 4.2
    spine = smooth([(11.55, 4.95), (12.5, 5.52), (13.6, 5.86), (14.8, 5.92), (15.8, 5.72), (16.35, 5.55)], 5)
    up = lambda x: at(spine, x)
    shapes = []
    with S.part("skeleton", sun=0, line=0.85) as p:
        p.tube([(a, y, b) for a, b in spine][::-1], 0.115, "bone", 7, r2=0.045)
        for i in range(17):                                                # one thorn on every vertebra
            x = 11.9 + 0.262 * i
            h, w = 0.14 + 0.022 * i - 0.0016 * max(0, i - 10) ** 2, 0.055 + 0.002 * i
            q = [(x - w, up(x) + 0.03), (x - w * 0.9 - 0.10, up(x) + 0.08 + h), (x + w * 0.5 - 0.10, up(x) + 0.10 + h), (x + w, up(x) + 0.04)]
            p.extrude(q, "xz", y - 0.05, y + 0.05, "bone")
            p.extrude([(a, 2 * up(x) - b + (0.02 if i > 8 else h * 0.5)) for a, b in q], "xz", y - 0.05, y + 0.05, "bone") if i < 9 else None
        for far in (1, 0):
            for i in range(8):
                x = 13.75 + 0.30 * i
                l = 1.62 - 0.075 * abs(i - 5) ** 1.5
                s = 1 if far else -1
                q = [(x, y + s * 0.10, up(x) - 0.02), (x - 0.02, y + s * 0.62, up(x) - 0.20 * l), (x - 0.12, y + s * 0.82, up(x) - 0.62 * l), (x - 0.30, y + s * 0.60, up(x) - l)]
                p.tube(smooth(q, 2), 0.062, "bone", 6, r2=0.035)
        skull = [(16.15, 5.95), (16.55, 6.30), (17.05, 6.26), (17.7, 6.02), (18.35, 5.62), (18.92, 5.05), (18.80, 4.98), (18.2, 5.34), (17.55, 5.56), (17.0, 5.50), (16.75, 5.16), (16.35, 5.10), (16.2, 5.45)]
        p.extrude(skull, "xz", y - 0.42, y + 0.42, "bone")
        for s in (0.5, -0.62):                                             # its lower jaw
            jaw = smooth([(16.42, 5.06), (16.72, 4.52), (17.3, 4.22), (17.95, 4.26), (18.5, 4.56), (18.92, 4.98)], 3)
            p.extrude([(a, b + 0.09) for a, b in jaw] + [(a, b - 0.09) for a, b in jaw[::-1]], "xz", y + s, y + s + 0.12, "bone")
        p.mark([(16.62, 5.42), (16.85, 5.52), (16.92, 5.72), (16.72, 5.82), (16.52, 5.66)], y - 0.42, "hall_dark")
        for q in ([(15.75, 5.0), (15.35, 4.55), (15.1, 4.3)], [(15.1, 4.3), (14.75, 3.75), (14.35, 3.45)], [(15.08, 4.28), (14.6, 3.92), (14.1, 3.75)], [(15.12, 4.26), (14.95, 3.7), (14.72, 3.3)]):      # a flipper
            p.tube([(a, y - 0.75, b) for a, b in q], 0.075 if q[0][0] > 15.5 else 0.045, "bone", 6)
        for x, h in ((12.4, up(12.4)), (14.6, up(14.6)), (16.9, 6.25), (18.0, 5.85)):
            p.wire([(x, y, h), (x + 0.15, y, 6.9)], 0.8)
    with S.part("skeleton, shadow", line=0) as p:                          # its shadow on the wall, thrown by the lamps in front of it
        m, w = "stone_drip", 8.0
        move = lambda a, b: (13.2 + (a - 14.6) * 1.12 - 0.5, 4.3 + (b - 5.4) * 1.12 - 0.55)
        p.mark([move(a, b + 0.12) for a, b in spine] + [move(a, b - 0.12) for a, b in spine[::-1]], w, m, 0.012)
        p.mark([move(a, b) for a, b in skull], w, m, 0.013)
        jaw = smooth([(16.42, 5.06), (16.72, 4.52), (17.3, 4.22), (17.95, 4.26), (18.5, 4.56), (18.92, 4.98)], 3)
        p.mark([move(a, b + 0.09) for a, b in jaw] + [move(a, b - 0.09) for a, b in jaw[::-1]], w, m, 0.014)
        for i in range(8):
            x = 13.75 + 0.30 * i
            l = 1.62 - 0.075 * abs(i - 5) ** 1.5
            stroke(p, [move(x, up(x)), move(x - 0.06, up(x) - 0.5 * l), move(x - 0.30, up(x) - l)], 0.10, w, m)


def tank_ends():
    """The two ends of the tank. The glass stands further to the front the higher one gets."""
    front = [(PANE, BED - 0.4), (PANE, 5.0), (BACK, 5.0), (BACK, 6.0)] + smooth(ARCH, 3)[1:] + [(-0.1, 13.0), (-0.1, WATER)]
    with S.part("ends of the tank", sun=0, cast=0, line=0) as p:
        for x, s in ((LEFT + 0.01, 1), (RIGHT - 0.01, -1)):
            for k, (z0, z1, mat) in enumerate(((BED - 0.4, 1.4, "aquarium_deep"), (1.4, 9.0, "aquarium_far"), (9.0, WATER, "aquarium_mid"))):
                q = [(PANE, z0), (FAR, z0), (FAR, z1), (PANE, z1)] if k == 0 else [(PANE, z0), (FAR, z0), (FAR, z1), (2.98, z1), (3.2, 8.0), (BACK, 6.0), (BACK, 5.0), (PANE, 5.0)] if k == 1 else [(2.98, z0), (FAR, z0), (FAR, z1), (-0.1, z1), (-0.1, 13.0), (-0.1, 12.1), (1.2, 11.6), (2.25, 10.6), (2.7, 9.8)]
                from mathutils import Vector
                from mathutils.geometry import tessellate_polygon
                for t in tessellate_polygon([[Vector((a, b, 0)) for a, b in q]]):
                    a, b, c = (q[i] for i in t)
                    up = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) > 0
                    ps = [(x, *v) for v in ((a, b, c) if up == (s > 0) else (c, b, a))]
                    p.poly(ps, mat)


def far_water():
    x0, x1, y = LEFT, RIGHT, FAR
    with S.part("far water", sun=0, cast=0, line=0) as p:
        p.mark(rect(x0, x1, BED - 0.4, WATER), y, "aquarium_deep")
        for z, high, k, mat in ((1.6, 0.9, 0.4, "aquarium_far"), (8.4, 1.1, 1.9, "aquarium_mid"), (14.2, 0.5, 3.0, "aquarium_top")):
            q = wave(x0, x1, z, high, k=k)
            p.mark(q + [(x1, WATER), (x0, WATER)], y, mat, 0.01 * (1 + ("far", "mid", "top").index(mat[9:])))
        p.poly([(x0, PANE, BED), (x1, PANE, BED), (x1, FAR, BED), (x0, FAR, BED)], "aquarium_bed")
        for a, b, w in ((25, 9.5, 5.0), (33.5, 13, 7.0), (42, 8.8, 4.6), (30, 18, 5.0), (44, 17, 5.0)):      # ripples in the sand
            p.poly([(a + w * math.cos(t), b + 0.42 * math.sin(t), BED + 0.01) for t in (math.tau * i / 14 for i in range(14))], "aquarium_mid")
    with S.part("shafts of light, far", sun=0, line=0) as p:
        for a, w, v in ((29.0, 1.2, 2.8), (38.4, 2.0, 4.4), (46.4, 0.8, 1.8)):
            p.mark([(a - 7.4, BED + 0.4), (a - 7.4 + v, BED + 0.4), (a + w, WATER), (a, WATER)], 19.0, "aquarium_ray")
    with S.part("shafts of light, near", sun=0, line=0) as p:
        for a, w, v in ((33.6, 1.5, 3.0), (44.0, 0.9, 1.9)):
            p.mark([(a - 7.0, BED + 0.4), (a - 7.0 + v, BED + 0.4), (a + w, WATER), (a, WATER)], 11.0, "aquarium_ray")


def foot_things():
    """Seen against the light: a rail to lean on, and a bench for those who want to stay."""
    z = -2.0
    with S.part("rail before the glass", sun=0) as p:
        p.railing(28.3, 40.9, 4.0, z, "frame", 1.05, 3.1, 0.05)
    with S.part("bench before the glass", sun=0) as p:
        a, b = 30.2, 34.6
        p.box(a, b, 2.4, 3.2, z + 0.50, z + 0.64, "frame")
        for x in (a + 0.4, b - 0.55):
            p.box(x, x + 0.15, 2.5, 3.1, z, z + 0.5, "frame")
        p.poly([(a - 0.2, 2.1, z + 0.008), (b + 0.2, 2.1, z + 0.008), (b + 0.2, 3.3, z + 0.008), (a - 0.2, 3.3, z + 0.008)], "hall_shade")


def submarine():
    """The only yellow thing in the house: a small research boat on two cradles. One can stand on its deck."""
    x0, y, z, r = 41.9, 2.25, 0.82, 1.16
    f = -1.0
    with S.part("submarine") as p:
        spun(p, y, z, [(x0, 0.16), (x0 + 0.25, 0.42), (x0 + 0.9, 0.80), (x0 + 1.7, 1.06), (x0 + 2.4, r), (x0 + 5.0, r), (x0 + 5.6, 1.08)], "hall_cab", 26)
        spun(p, y, z, [(x0 + 5.6, 1.14), (x0 + 5.84, 1.14)], "frame", 26)
        spun(p, y, z, [(x0 + 5.84, 1.02), (x0 + 6.3, 0.92), (x0 + 6.66, 0.66), (x0 + 6.86, 0.34), (x0 + 6.92, 0.08)], "pane", 26)
        for u in (x0 + 1.7, x0 + 3.7):
            spun(p, y, z, [(u, r + 0.02 if u > x0 + 2 else 1.08), (u + 0.12, r + 0.02 if u > x0 + 2 else 1.10)], "hall_gold", 26)
        for q in (y - 0.86, y + 0.86):                                     # its two floats
            spun(p, q, z - 1.02, [(x0 + 0.9, 0.12), (x0 + 1.1, 0.27), (x0 + 5.6, 0.27), (x0 + 5.9, 0.12)], "unit_dark", 14)
        for s in (-1, 1):                                                  # fins and screw at its stern
            p.extrude([(x0 + 0.05, z + s * 0.2), (x0 + 0.95, z + s * 0.5), (x0 + 0.5, z + s * 1.28), (x0 - 0.05, z + s * 1.32)], "xz", y - 0.06, y + 0.06, "hall_cab")
        p.cyl((x0 - 0.35, y, z), (x0, y, z), 0.07, "frame", 8); p.box(x0 - 0.36, x0 - 0.28, y - 0.10, y + 0.10, z - 0.62, z + 0.62, "hall_gold")
        for u in (x0 + 2.55, x0 + 4.55):                                   # round windows
            p.cyl((u, y - r - 0.06, z + 0.10), (u, y - r + 0.3, z + 0.10), 0.40, "frame", 24); p.mark(circle(u, z + 0.10, 0.31, 22), y - r - 0.06, "warm"); p.mark(cut(circle(u, z + 0.10, 0.31, 22), u - 1, u + 1, z - 1, z - 0.02), y - r - 0.06, "warm_dark", 0.012)
        p.mark([(x0 + 2.95, z + 0.44), (x0 + 4.15, z + 0.44), (x0 + 4.15, z + 0.30), (x0 + 2.95, z + 0.30)], y - r, "cloth", 0.06)
        for u in (x0 + 1.5, x0 + 4.6):                                     # cradles
            p.extrude([(u - 0.42, f), (u + 0.42, f), (u + 0.24, z - 1.0), (u - 0.24, z - 1.0)], "xz", 1.0, 3.5, "unit_dark")
            p.box(u - 0.7, u + 0.7, 0.9, 3.6, f, f + 0.14, "frame", skip="b")
        for u in (x0 + 6.05, x0 + 6.35):
            p.wire([(u, y - 0.95, z + 0.15), (u + 0.06, y - 0.88, z + 0.42)], 0.7)
        p.cyl((x0 + 5.5, y - 0.95, z - 0.72), (x0 + 6.05, y - 0.95, z - 0.72), 0.16, "frame", 12, cap="lamp")                                # a headlamp
    with S.part("deck of the submarine", floor=2) as p:
        p.box(43, 48, -0.74, 2.9, 2 - RIM, 2, "deck_lip", top="deck", bottom="deck_low"); p.box(43.02, 47.98, -0.68, -0.56, 1.66, 2 - RIM, "hall_cab")
        for u in (43.3, 45.4, 47.6):
            p.extrude([(-0.6, 1.88), (y - 0.7, 1.88), (y - 0.7, 1.45)], "yz", u - 0.06, u + 0.06, "hall_cab")
    with S.part("tower of the submarine") as p:
        p.extrude([(44.6, 2.0), (46.5, 2.0), (46.2, 2.95), (44.8, 2.95)], "xz", 1.7, 2.8, "hall_cab"); p.box(44.72, 46.3, 1.62, 2.88, 2.95, 3.05, "frame"); p.cyl((45.0, 2.3, 3.05), (45.0, 2.3, 4.0), 0.05, "rail", 8); p.box(45.0, 45.26, 2.25, 2.35, 3.9, 4.0, "rail")
        p.mark(circle(45.5, 2.48, 0.22, 18), 1.7, "frame"); p.mark(circle(45.5, 2.48, 0.15, 16), 1.7, "warm", 0.012)
    with S.part("submarine, shadow on the floor", sun=0, floor=1, line=0) as p:
        sheet(p, [(42.6, 0.7), (48.6, 0.7), (48.9, 3.4), (42.2, 3.4)], f, "hall_shade")


def end_wall():
    """The pale wall between the tank and the cove, with one round window on every floor."""
    with S.part("end of the tank, right") as p:
        z1 = 15.0
        p.extrude([rect(RIGHT, 52, -1.2, z1), circle(50.5, 2.3, 0.95, 28)], "xz", PANE, PANE + 0.5, "hall_wall")
        p.poly([(52, PANE, -2), (52, FAR + 0.4, -2), (52, FAR + 0.4, 20), (52, PANE, 20)], "hall_wall")
        p.box(RIGHT, 52, PANE - 0.07, PANE, -1, -0.05, "hall_teal", skip="k"); p.box(RIGHT, 52.05, PANE - 0.13, PANE, -0.05, 0.07, "hall_post", skip="k")
        p.drip(51.5, 5.9, PANE, 1.3, "wall_drip")
    with S.part("round window", sun=0) as p:
        q, i = circle(50.5, 2.3, 1.22, 36), circle(50.5, 2.3, 0.92, 36)
        p.extrude([q, i], "xz", PANE - 0.14, PANE + 0.02, "ring", side="ring_side")
        p.bolts([(50.5 + 1.07 * math.cos(math.tau * k / 12), 2.3 + 1.07 * math.sin(math.tau * k / 12)) for k in range(12)], PANE - 0.14, 0.04, 0.5)
        p.mark(circle(50.5, 2.3, 0.95, 30), PANE + 0.52, "aquarium_far"); p.mark(cut(circle(50.5, 2.3, 0.95, 30), 49, 52, 1.2, 1.9), PANE + 0.52, "aquarium_deep", 0.012)
        small_fish(p, 50.3, 2.55, 0.62, PANE + 0.50, "aquarium_gold", 0.15); small_fish(p, 50.9, 2.05, 0.45, PANE + 0.50, "aquarium_gold", 0.1)


def walls():
    with S.part("back of the lift hall") as p:
        w = [(9.9, 14.2), (15.4, 19.7)]
        p.extrude([rect(9, LEFT, 8, 27)] + [rect(a, b, z, z + 5.4) for a, b in w for z in (8.9, 17.0)], "xz", 7.0, 7.4, "hall_wall")
    with S.part("end of the tank, left") as p:
        p.box(LEFT - 0.6, LEFT, BACK, 8.0, 7.0, 24, "hall_wall")
    with S.part("back of the open water") as p:
        p.box(LEFT, 52, FAR, FAR + 0.4, WATER, 20.0, "hall_wall")
    with S.part("surface of the water", sun=0, line=0) as p:
        p.poly([(LEFT, -0.1, WATER), (RIGHT, -0.1, WATER), (RIGHT, FAR, WATER), (LEFT, FAR, WATER)], "aquarium_mid")
        p.poly([(LEFT, -0.1, WATER - 0.02), (RIGHT, -0.1, WATER - 0.02), (RIGHT, FAR, WATER - 0.02), (LEFT, FAR, WATER - 0.02)][::-1], "aquarium_top")
    with S.part("glass roof") as p:
        for x in (15, 23, 31, 39, 47):
            p.box(x - 0.16, x + 0.16, F, FAR, 23.6, 24.2, "roof")


#CALLS
far_water(); tank_ends(); weeds(); life(); tank_front(); foot_things()
street(); facade(); diving_bell(); neon_sign(); house_front()
ground_floor(); entrance_hall(); submarine(); end_wall()
middle_floor(); tunnel()
top_floor(); walls(); cove(); lift()

