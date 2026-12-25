# ================================================================== the things of the place
def row(p, text, x0, z, k, y, mat, w=0.13, gap=0.30):
    """Katakana side by side. The long bar lies flat here."""
    for i, c in enumerate(text):
        for s in ((((.06, .52), (.94, .52)),) if c == "ー" else KANA[c]):
            stroke(p, [(x0 + (u + i * (1 + gap)) * k, z + v * k) for u, v in s], w * k, y, mat)
    return (len(text) * (1 + gap) - gap) * k


def hanging_sign(name, x, y, z, top, up, down, way=1, bent=False):
    """A sign over the lane. It says one thing to somebody who goes up, and another to somebody who comes down. way: -1 where up is to the left.
    bent: down is through the gap that lies ahead, on the same side as up: an arrow there and down."""
    w, h = 3.6, 1.10
    m = z + h / 2
    with S.part(name, sun=0) as p:
        p.box(x - w / 2, x + w / 2, y, y + 0.16, z, z + h, "store_sign"); p.box(x - w / 2 - 0.06, x + w / 2 + 0.06, y - 0.03, y + 0.19, z + h, z + h + 0.09, "hall_gold"); p.box(x - w / 2 - 0.06, x + w / 2 + 0.06, y - 0.03, y + 0.19, z - 0.07, z, "hall_gold")
        for s in (-1, 1):
            p.box(x + s * 1.3 - 0.03, x + s * 1.3 + 0.03, y + 0.05, y + 0.11, z + h + 0.09, top, "frame")
    with S.part(name + ", up", when=1, sun=0) as p:
        along(p, (x - way * 0.05, m), (x + way * 0.98, m), 0.17, y, "store_line")
    with S.part(name + ", up, what", when=1, reads=1, sun=0) as p:
        letters(p, up, [x - way * 0.98], z + 0.19, 0.72, y, "store_line", 0.17)
    with S.part(name + ", down", when=2, sun=0) as p:
        turn_back(p, [(x + way * 0.10, m + 0.33), (x + way * 0.95, m + 0.33), (x + way * 0.95, m + 0.03)] if bent else [(x - way * 0.05, m), (x - way * 0.98, m)], y, 0.15 if bent else 0.17, "store_line")
    with S.part(name + ", down, what", when=2, reads=1, sun=0) as p:
        letters(p, down, [x - way * 0.85 if bent else x + way * 0.85], z + 0.23, 0.62, y, "store_line", 0.17)


def dummy(p, x, y, z, coat, look=1, long=True, arm=False):
    """A figure for clothes, without a face."""
    P = lambda *q: [(x + look * u, z + v) for u, v in q]
    p.lathe(x, y, [(0.30, z), (0.30, z + 0.05), (0.04, z + 0.08), (0.04, z + 0.9)], "hall_gold", 14)
    low = 0.62 if long else 1.0
    if not long:
        p.extrude(P((-0.17, 0.10), (0.16, 0.10), (0.19, 1.1), (-0.2, 1.1)), "xz", y - 0.10, y + 0.10, "navy")
    p.extrude(P((-0.34, low), (0.36, low), (0.27, 1.20), (0.31, 1.62), (0.13, 1.76), (-0.13, 1.76), (-0.30, 1.62), (-0.25, 1.20)), "xz", y - 0.15, y + 0.15, coat)
    p.wire([(x + look * 0.03, y - 0.16, z + low + 0.02), (x + look * 0.03, y - 0.16, z + 1.62)], 0.5)
    p.extrude(P((-0.36, 1.58), (-0.24, 1.60), (-0.26, 1.0), (-0.36, 0.86), (-0.44, 0.94)), "xz", y - 0.19, y - 0.06, coat)
    p.extrude(P((0.24, 1.60), (0.36, 1.58), (0.66, 1.20), (0.58, 1.10), (0.28, 1.28)) if arm else P((0.24, 1.60), (0.36, 1.58), (0.42, 0.94), (0.34, 0.86), (0.25, 1.0)), "xz", y - 0.19, y - 0.06, coat)
    p.extrude(P((-0.06, 1.72), (0.07, 1.72), (0.07, 1.90), (-0.06, 1.90)), "xz", y - 0.05, y + 0.05, "hall_cream")
    p.extrude([(x + look * 0.03 + 0.13 * math.cos(math.tau * i / 14), z + 2.03 + 0.17 * math.sin(math.tau * i / 14)) for i in range(14)], "xz", y - 0.09, y + 0.09, "hall_cream")


def hat(p, x, y, z, kind, mat, band="navy", k=1.0):
    if kind == 0:                                                          # a bowler
        p.lathe(x, y, [(0.30 * k, z), (0.31 * k, z + 0.03), (0.19 * k, z + 0.04), (0.19 * k, z + 0.10), (0.18 * k, z + 0.17), (0.11 * k, z + 0.24), (0.03, z + 0.26)], mat, 16, sides=[mat, mat, band, mat, mat, mat])
    elif kind == 1:                                                        # a flat straw hat
        p.lathe(x, y, [(0.34 * k, z), (0.34 * k, z + 0.03), (0.19 * k, z + 0.03), (0.19 * k, z + 0.09), (0.18 * k, z + 0.17)], mat, 16, sides=[mat, mat, band, mat])
    else:                                                                  # a bell-shaped one
        p.lathe(x, y, [(0.27 * k, z), (0.20 * k, z + 0.09), (0.20 * k, z + 0.13), (0.17 * k, z + 0.23), (0.09 * k, z + 0.30), (0.02, z + 0.31)], mat, 16, sides=[mat, band, mat, mat, mat])


def brolly(p, x, y, z, r, mat, lean=0.0, way=1):
    """An open umbrella, seen from the side: eight points along its edge, a cap, a crook. z: its tip."""
    M, p.move = p.move, p.move @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(lean, 4, "Y")
    n = 8
    for i in range(n):
        a, b, m = math.tau * i / n, math.tau * (i + 1) / n, math.tau * (i + 0.5) / n
        P = lambda t, k, h: (k * r * math.cos(t), k * r * math.sin(t), -h * r)
        for (k, h), (k2, h2) in (((0.0, 0.0), (0.45, 0.12)), ((0.45, 0.12), (0.8, 0.34))):
            q = [P(a, k, h), P(a, k2, h2), P(b, k2, h2), P(b, k, h)]
            q = q[1:] if k == 0 else q
            p.poly(q, mat); p.poly(q[::-1], mat)
        q = [P(a, 0.8, 0.34), P(a, 1.0, 0.58), P(m, 0.90, 0.50), P(b, 1.0, 0.58), P(b, 0.8, 0.34)]
        p.poly(q, mat); p.poly(q[::-1], mat)
    p.cyl((0, 0, 0.14 * r), (0, 0, -1.35 * r), 0.025, "wood_dark", 6)
    p.wire([(0, 0, -1.35 * r), (way * 0.02, 0, -1.5 * r), (way * 0.12, 0, -1.55 * r), (way * 0.2, 0, -1.45 * r)], 1.6)
    p.move = M


def paper_umbrella(p, x, z, r, y, mat, ring_mat, n=16):
    """An open paper umbrella that shows its top to the viewer."""
    q = [(x + r * (1 if i % 2 == 0 else 0.955) * math.cos(math.tau * i / (2 * n)), z + r * (1 if i % 2 == 0 else 0.955) * math.sin(math.tau * i / (2 * n))) for i in range(2 * n)]
    p.extrude(q, "xz", y, y + 0.06, mat)
    out, inn = circle(x, z, r * 0.74, 32), circle(x, z, r * 0.56, 32)
    for i in range(32):
        j = (i + 1) % 32
        p.mark([out[i], out[j], inn[j], inn[i]], y, ring_mat, 0.008)
    for i in range(n):
        a = math.tau * i / n
        p.wire([(x + r * 0.12 * math.cos(a), y - 0.012, z + r * 0.12 * math.sin(a)), (x + r * math.cos(a), y - 0.012, z + r * math.sin(a))], 0.45)
    p.mark(circle(x, z, r * 0.12, 12), y, "navy", 0.012)


def show_window():
    """The low wing on the street, with one big window."""
    y, o = 7.4, -3.7                                                       # o: how far all of it is moved along the street
    with S.part("wing on the street") as p:
        p.extrude([rect(-9, 8.2, 0, 5.9), rect(0.9 + o, 7.0 + o, 0.85, 4.35)], "xz", y, y + 0.4, "wall", side="lab_side")
        p.box(-9, 8.2, y - 0.10, y, 0, 0.62, "ring", skip="kb"); p.box(-9, 8.2, y - 0.3, y + 0.5, 5.9, 6.25, "ring"); p.box(-9, 8.2, y - 0.12, y, 5.05, 5.17, "hall_gold", skip="k")
        q, m = rect(0.9 + o, 7.0 + o, 0.85, 4.35), rect(0.62 + o, 7.28 + o, 0.62, 4.62)
        p.extrude([m, q], "xz", y - 0.16, y, "ring", side="ring_side")
        for x in (2.93 + o, 4.97 + o):
            p.box(x - 0.05, x + 0.05, y + 0.05, y + 0.2, 0.85, 4.35, "hall_gold", skip="tb")
        for x in (-4.6, 5.0, 7.4):                                             # flat pillars
            p.box(x - 0.5, x + 0.5, y - 0.14, y, 0.62, 5.05, "wall", skip="ktb"); p.box(x - 0.6, x + 0.6, y - 0.2, y, 4.8, 5.05, "hall_gold", skip="k")
        for x, h in ((-6.0, 1.2), (4.0, 0.8), (6.3, 1.5)):
            p.drip(x, 5.0, y, h, "wall_drip")
        p.mark(p.blot(6.0, 2.9, 0.6, 0.9, 14), y, "wall_flake")
    with S.part("behind the show window", sun=0, line=0.8) as p:
        p.box(0.6 + o, 7.3 + o, y + 2.4, y + 2.6, 0.5, 4.8, "warm"); p.box(0.6 + o, 7.3 + o, y + 0.4, y + 2.4, 0.5, 0.85, "warm_floor"); p.box(0.6 + o, 7.3 + o, y + 0.4, y + 2.4, 4.35, 4.6, "warm_dark"); p.box(0.5 + o, 0.7 + o, y + 0.4, y + 2.5, 0.5, 4.8, "warm_dark"); p.box(7.2 + o, 7.4 + o, y + 0.4, y + 2.5, 0.5, 4.8, "warm_dark")
        p.mark(circle(4.0 + o, 2.7, 1.35, 40), y + 2.4, "warm_glare")
        for x in (2.0 + o, 4.0 + o, 6.0 + o):
            p.box(x - 0.6, x + 0.6, y + 1.0, y + 1.3, 4.25, 4.35, "lamp")
    with S.part("figures in the show window", sun=0, line=0.8) as p:
        dummy(p, 1.95 + o, y + 1.2, 0.86, "banner", 1, True); dummy(p, 5.95 + o, y + 1.2, 0.86, "cloth_b", -1, True)
        dummy(p, 3.95 + o, y + 1.0, 0.86, "cloth", 1, True, True); hat(p, 3.98 + o, y + 1.0, 2.96, 2, "banner", "cloth", 0.8); hat(p, 1.98 + o, y + 1.2, 2.98, 0, "navy", "banner", 0.8); hat(p, 5.92 + o, y + 1.2, 2.98, 1, "cloth_c", "navy", 0.8)
        p.cyl((4.62 + o, y + 0.9, 2.02), (4.62 + o, y + 0.9, 3.0), 0.02, "wood_dark", 6); brolly(p, 4.62 + o, y + 0.9, 3.42, 0.72, "cloth_b", 0.12)
        p.lathe(6.8 + o, y + 1.4, [(0.05, 0.85), (0.05, 1.5)], "hall_gold", 8)
    with S.part("awning on the street") as p:
        n = 12
        for i in range(n):
            u, s = 0.7 + o + 6.5 * i / n, 6.5 / n
            m = "banner" if i % 2 else "cloth"
            p.extrude([(y, 4.95), (y, 4.80), (y - 1.35, 4.05), (y - 1.35, 4.17)], "yz", u, u + s, m)
            p.extrude([(u, 4.15), (u, 3.85), (u + s * 0.25, 3.74), (u + s * 0.75, 3.74), (u + s, 3.85), (u + s, 4.15)], "xz", y - 1.38, y - 1.35, m)


def street_sign():
    x, y, top = 6.1, 1.6, 9.5
    neon(S, "sign on the street", "デパート", x, y, top, 0.84, "neon_b")
    with S.part("sign on the street, post") as p:
        p.box(x - 0.09, x + 0.09, y + 0.40, y + 0.58, 0.1, top + 0.5, "frame"); p.box(x - 0.3, x + 0.3, y + 0.25, y + 0.73, 0.0, 0.16, "coping")
        for z in (top - 0.5, top - 4.0):
            p.box(x - 0.06, x + 0.06, y + 0.3, y + 0.42, z - 0.06, z + 0.06, "frame")
    with S.part("arrow under the sign", when=1) as p:
        p.box(x - 0.63, x + 0.63, y, y + 0.3, 4.05, 4.95, "neon_box")
        along(p, (x - 0.42, 4.5), (x + 0.16, 4.5), 0.13, y, "neon_c")
    with S.part("umbrella under the sign", when=2) as p:
        p.box(x - 0.63, x + 0.63, y, y + 0.3, 4.05, 4.95, "neon_box")
        q = [(x + 0.42 * math.cos(math.pi * i / 10), 4.48 + 0.33 * math.sin(math.pi * i / 10)) for i in range(11)]
        stroke(p, q + [(x - 0.14, 4.55), (x + 0.14, 4.55), q[0]], 0.06, y, "neon_a"); stroke(p, [(x, 4.55), (x, 4.2), (x + 0.14, 4.2)], 0.06, y, "neon_a")


def umbrella_stand():
    z = HALL
    canopy(S, "roof of the umbrella stand", 14, 19, 4, "banner", "cloth", -0.74, 2.3, 0.44)
    with S.part("umbrella stand") as p:
        for x in (14.2, 18.8):
            p.box(x - 0.09, x + 0.09, 2.05, 2.23, z, 3.86, "hall_gold")
        p.box(14.3, 18.7, 1.5, 2.6, z + 0.02, z + 0.98, "hall_teal", top="wood_lip"); p.box(14.2, 18.8, 1.4, 2.7, z + 0.92, z + 1.02, "wood_lip"); p.box(14.4, 18.6, 1.6, 2.6, z, z + 0.1, "navy")
        for i in range(4):
            u = 14.55 + 1.02 * i
            p.wire([(u, 1.49, z + 0.2), (u + 0.88, 1.49, z + 0.2), (u + 0.88, 1.49, z + 0.8), (u, 1.49, z + 0.8), (u, 1.49, z + 0.2)], 0.45)
        p.box(14.3, 18.7, 2.62, 2.72, z + 1.0, 3.86, "wood_dark")
        for x, mat, m2 in ((15.05, "cloth_b", "cloth"), (16.5, "cloth", "banner"), (17.95, "cloth_c", "cloth")):
            paper_umbrella(p, x, 3.0, 0.66, 2.46, mat, m2)
        for i in range(9):                                                 # rolled ones in a box
            u = 14.6 + 0.12 * i
            p.cyl((u, 1.95, z + 1.02), (u + 0.05 * math.sin(3 * i), 2.0, z + 1.55 + 0.08 * math.cos(5 * i)), 0.035, ("navy", "banner", "cloth_b")[i % 3], 6)
    with S.part("lamp of the umbrella stand", sun=0) as p:
        p.box(15.2, 17.8, 1.0, 1.25, 3.74, 3.82, "lamp"); shine(p, 16.5, 2.4, 3.72, 2.02, 3.6, 4.2, "hall_cone")
    with S.part("shadow of the umbrella stand", sun=0) as p:
        p.poly([(14.1, 1.15, z + 0.012), (18.9, 1.15, z + 0.012), (18.9, 1.5, z + 0.012), (14.1, 1.5, z + 0.012)], "hall_shade")


def hall_things():
    z = HALL
    a, b, c, d = HATS
    m = (a + b) / 2
    with S.part("hats, inside", sun=0, line=0.8) as p:
        p.box(a - 0.3, b + 0.3, SIDE + 0.95, SIDE + 1.1, 2.2, 6.0, "warm"); p.box(a - 0.1, b + 0.1, SIDE + 0.4, SIDE + 0.95, 2.3, 2.55, "warm_floor")
        for v in (3.36, 4.17):
            p.box(a, b, SIDE + 0.45, SIDE + 0.95, v - 0.05, v, "warm_dark")
        for i, (u, v) in enumerate(((m - 0.56, 2.55), (m, 2.55), (m + 0.56, 2.55), (m - 0.56, 3.36), (m, 3.36), (m + 0.56, 3.36), (m - 0.3, 4.17), (m + 0.3, 4.17))):
            p.cyl((u, SIDE + 0.65, v), (u, SIDE + 0.65, v + 0.2), 0.03, "hall_gold", 6); hat(p, u, SIDE + 0.65, v + 0.18, i % 3, ("banner", "cloth", "cloth_b", "navy", "cloth_c")[i % 5], "navy" if i % 5 != 3 else "banner", 0.74)
    with S.part("hats, frame") as p:
        p.extrude([grown(a, b, c, d, 0.2, 14), arch(a, b, c, d, 14)], "xz", SIDE - 0.12, SIDE + 0.02, "hall_gold", side="hall_gold")
    with S.part("umbrellas under the ceiling", sun=0) as p:                # they hang open, as a sky of cloth
        for x, y, h, r, mat, lean in ((14.7, 6.4, 6.3, 0.72, "banner", 0.10), (16.2, 7.2, 5.95, 0.80, "cloth_c", -0.08), (17.6, 6.4, 6.4, 0.62, "cloth_b", 0.0), (18.6, 7.4, 5.9, 0.74, "cloth", 0.08)):
            p.wire([(x, y, h), (x, y, 6.95)], 0.6)
            brolly(p, x, y, h, r, mat, lean)
    with S.part("lamps of the hall", sun=0) as p:
        for x in (13.45, 20.6):
            globe(p, x, 4.0, 5.3, 6.95, 0.40)
    with S.part("light of the hall lamps", sun=0) as p:
        for x in (13.45, 20.6):
            lit_floor(p, x, 3.2, z, 2.6, 2.2)
    hanging_sign("sign in the hall", 10.95, 2.6, 4.9, 6.95, "2F", "OUT")
    with S.part("name of the house", reads=1, sun=0) as p:                 # brass letters across the front
        row(p, "デパート", 12.55, 8.30, 1.62, F - 0.02, "store_brass", 0.14, 0.45)
    with S.part("name of the house, its lamps", sun=0) as p:               # small lamps over the letters
        for x in (13.35, 15.7, 18.05, 20.4):
            p.tube([(x, F, 10.45), (x, F - 0.42, 10.5), (x, F - 0.5, 10.36)], 0.03, "frame", 6); p.lathe(x, F - 0.5, [(0.17, 10.2), (0.05, 10.38)], "hall_gold", 10)
            p.mark([(x - 1.1, 7.85), (x + 1.1, 7.85), (x + 0.25, 10.2), (x - 0.25, 10.2)], F - 0.005, "hall_cone", 0.0)


def flood(p, x, y, z, h, k=1.0, tilt=-10):
    """A work lamp of the rescue crew on three legs: two square lights in yellow boxes."""
    p.cyl((x, y, z + 0.5), (x, y, z + h - 0.3), 0.04, "frame", 8)
    for a in (0.5, 2.6, 4.7):
        p.tube([(x, y, z + 0.8), (x + 0.5 * math.cos(a), y + 0.35 * math.sin(a), z + 0.02)], 0.03, "frame", 6)
    p.box(x - 0.62 * k, x + 0.62 * k, y - 0.03, y + 0.03, z + h - 0.34, z + h - 0.27, "frame")
    M = p.move
    for s in (-1, 1):
        p.move = M @ Matrix.Translation((x + s * 0.34 * k, y, z + h)) @ Matrix.Rotation(math.radians(tilt), 4, "Y")
        p.box(-0.28 * k, 0.28 * k, -0.14, 0.12, -0.22 * k, 0.22 * k, "vend_a"); p.mark(rect(-0.21 * k, 0.21 * k, -0.15 * k, 0.15 * k), -0.14, "lamp", 0.012)
        for q in (-0.07, 0.07):
            p.wire([(q * k, -0.16, -0.15 * k), (q * k, -0.16, 0.15 * k)], 0.5)
    p.move = M


def well_things():
    y = WALL
    with S.part("shops in the well, inside", sun=0, line=0.8) as p:
        for (a, b), wall in zip(SHOPS, ("warm", "warm")):
            p.box(a - 0.3, b + 0.3, y + 2.6, y + 2.8, 0, 4.6, wall); p.box(a - 0.3, b + 0.3, y + 0.5, y + 2.6, 0, 0.02, "warm_floor"); p.box(a - 0.35, a - 0.2, y + 0.5, y + 2.6, 0, 4.6, "warm_dark"); p.box(b + 0.2, b + 0.35, y + 0.5, y + 2.6, 0, 4.6, "warm_dark"); p.box(a - 0.3, b + 0.3, y + 0.5, y + 2.6, 4.4, 4.6, "warm_dark")
        a, b = SHOPS[0]
        for v in (1.9, 2.7, 3.5):                                          # rolls of cloth on shelves
            p.box(a, b, y + 2.2, y + 2.6, v - 0.06, v, "warm_dark")
            for i in range(8):
                u = a + 0.32 + 0.37 * i
                p.cyl((u, y + 2.05, v + 0.15), (u, y + 2.55, v + 0.15), 0.15, ("banner", "cloth", "cloth_b", "cloth_c", "navy")[(i * 2 + int(v * 3)) % 5], 12)
        dummy(p, a + 0.95, y + 1.3, 0.02, "cloth_b", 1, False); dummy(p, b - 0.8, y + 1.5, 0.02, "banner", -1, True)
        a, b = SHOPS[1]
        p.box(a + 0.3, a + 1.7, y + 1.6, y + 2.3, 0, 0.9, "warm_dark"); dummy(p, b - 0.9, y + 1.4, 0.02, "cloth", -1, True)
        for v in (1.9, 2.7):
            p.box(a, b, y + 2.3, y + 2.6, v - 0.06, v, "warm_dark")
            for i in range(9):
                u = a + 0.25 + 0.36 * i
                p.box(u, u + 0.24, y + 2.3, y + 2.5, v, v + 0.24 + 0.1 * (i % 3), ("cloth", "banner", "cloth_c", "cloth_b")[(i + int(v * 5)) % 4])
    with S.part("shops in the well, fronts") as p:
        for a, b in SHOPS:
            p.extrude([grown(a, b, 0.02, 2.5, 0.22, 14)[2:] , ] if False else [grown(a, b, 0.24, 2.5, 0.22, 14), arch(a, b, 0.02, 2.5, 14)], "xz", y - 0.14, y + 0.02, "navy", side="navy_edge")
            m = (a + b) / 2
            p.box(a, b, y + 0.1, y + 0.2, 2.44, 2.56, "navy"); p.box(m - 0.05, m + 0.05, y + 0.1, y + 0.2, 0.02, 4.05, "navy")
            for x in (a + 0.02, b - 0.10):
                p.box(x, x + 0.08, y + 0.1, y + 0.2, 0.02, 2.5, "navy")
        a, b = SHOPS[1]
        shutter(p, a + 0.02, b - 0.02, 1.25, 2.46, y + 0.02, "shutter")
    with S.part("boards of the shops", sun=0) as p:
        for x in (30.72, 41.12):
            p.box(x - 0.33, x + 0.33, y - 0.62, y - 0.50, 3.1, 5.2, "navy"); p.box(x - 0.36, x + 0.36, y - 0.64, y - 0.48, 5.2, 5.28, "hall_gold"); p.box(x - 0.03, x + 0.03, y - 0.46, y, 4.9, 4.96, "frame"); p.box(x - 0.03, x + 0.03, y - 0.46, y, 3.3, 3.36, "frame")
    with S.part("name of the cloth shop", reads=1, sun=0) as p:
        word(p, "コート", 30.72, 5.02, 0.44, y - 0.62, "hall_line", 0.13)
    with S.part("name of the ribbon shop", reads=1, sun=0) as p:
        word(p, "リボン", 41.12, 5.02, 0.44, y - 0.62, "hall_line", 0.13)
    with S.part("wheels on the floor") as p:                               # one axle of the carriage tore off and rolled here
        x, d = 31.7, 7.4
        p.move = Matrix.Translation((x, d, 0.95)) @ Matrix.Rotation(math.radians(66), 4, "Z") @ Matrix.Rotation(math.radians(-9), 4, "Y")
        for a in (-1.0, 1.0):
            e = -1
            p.cyl((a + 0.10, 0, 0), (a - 0.12, 0, 0), 0.86, "navy_edge", 34, cap="train_low"); p.cyl((a + 0.10, 0, 0), (a + 0.20, 0, 0), 0.98, "navy_edge", 34, cap="navy")
            p.cyl((a - 0.12, 0, 0), (a - 0.36, 0, 0), 0.27, "train_frame", 18)
            for k in (0.70, 0.42):
                p.wire([(a - 0.127, k * math.cos(math.tau * i / 28), k * math.sin(math.tau * i / 28)) for i in range(29)], 0.6)
            for i in range(6):
                g = math.tau * i / 6
                p.cyl((a - 0.12, 0.56 * math.cos(g), 0.56 * math.sin(g)), (a - 0.135, 0.56 * math.cos(g), 0.56 * math.sin(g)), 0.085, "navy", 12)
        p.cyl((-1.5, 0, 0), (1.5, 0, 0), 0.13, "train_frame", 14)
        p.move = Matrix.Identity(4)
        for a, b, k in ((30.2, 6.9, 0.35), (33.1, 6.2, 0.42), (33.4, 7.6, 0.3), (30.0, 6.0, 0.26)):
            q = [(a + k * S.rng.uniform(0.75, 1.15) * math.cos(math.tau * i / 6), b + 0.7 * k * S.rng.uniform(0.75, 1.15) * math.sin(math.tau * i / 6)) for i in range(6)]
            p.extrude(q, "xy", 0, k * 0.8, "stone")
        flood(p, 34.6, 8.4, 0, 2.5)
    with S.part("shadow of the wheels", sun=0) as p:
        shadow(p, 31.6, 7.0, 0, 1.5, 1.0); shadow(p, 50.4, 4.7, POOL + 0.05, 1.5, 0.9)
    with S.part("light of the work lamp", sun=0) as p:
        lit_wall(p, 31.9, WALL - 0.3, 0.0, 5.7, 4.6, 26.9, TALL[0]); lit_floor(p, 32.2, 5.6, 0, 4.6, 3.2)
    with S.part("lamp under the water", sun=0, line=0) as p:
        n = 26
        p.poly([(52.0 + 2.6 * math.cos(math.tau * i / n), 2.6 + 2.4 * math.sin(math.tau * i / n), POOL + 0.052) for i in range(n)], "hall_pool")
        p.poly([(52.2 + 1.2 * math.cos(math.tau * i / n), 2.6 + 1.1 * math.sin(math.tau * i / n), POOL + 0.056) for i in range(n)], "hall_pool")
        p.poly([(52.2 + 0.34 * math.cos(math.tau * i / 16), 2.6 + 0.30 * math.sin(math.tau * i / 16), POOL + 0.060) for i in range(16)], "store_deep")
        for w, h in ((3.3, 2.9), (2.1, 1.85)):                             # and its light in the wet air, behind the bird
            p.mark([(50.9 + w * math.cos(math.tau * i / 40), 2.75 + h * math.sin(math.tau * i / 40)) for i in range(40)], 5.3, "hall_cone", 0.0)


def bottle(p, x, y, z, i, k=1.0):
    r, h, mat = ((0.10, 0.30, "cloth_b"), (0.13, 0.20, "cloth_c"), (0.08, 0.38, "banner"), (0.12, 0.26, "cloth"), (0.09, 0.24, "neon_a"))[i % 5]
    mat = "ring" if mat == "neon_a" else mat
    p.box(x - r * k, x + r * k, y - 0.08, y + 0.08, z, z + h * k, mat); p.box(x - 0.03 * k, x + 0.03 * k, y - 0.03, y + 0.03, z + h * k, z + h * k + 0.09 * k, "hall_gold")


def robot(p, x, y, z, k, mat, eyes="lamp"):
    """A tin robot."""
    B = lambda a, b, c, d, m, o=0.0, t=0.12: p.box(x + a * k, x + b * k, y - t * k - o, y + t * k, z + c * k, z + d * k, m)
    B(-0.30, -0.06, 0.0, 0.42, "navy_edge"); B(0.06, 0.30, 0.0, 0.42, "navy_edge"); B(-0.36, -0.02, 0.0, 0.10, "navy", 0.06); B(0.02, 0.36, 0.0, 0.10, "navy", 0.06)
    B(-0.40, 0.40, 0.42, 1.10, mat, 0.04, 0.2); B(-0.56, -0.42, 0.52, 1.02, "navy_edge"); B(0.42, 0.56, 0.52, 1.02, "navy_edge"); B(-0.27, 0.27, 1.16, 1.56, mat, 0.04, 0.16); B(-0.10, 0.10, 1.10, 1.16, "navy")
    f = y - 0.16 * k - 0.05
    p.mark(rect(x - 0.24 * k, x + 0.24 * k, z + 0.62 * k, z + 0.96 * k), y - 0.2 * k - 0.04, "hall_cream", 0.01)
    p.mark(circle(x - 0.10 * k, z + 0.80 * k, 0.07 * k, 10), y - 0.2 * k - 0.05, "banner" if mat != "banner" else "navy", 0.012); p.mark(circle(x + 0.12 * k, z + 0.80 * k, 0.05 * k, 10), y - 0.2 * k - 0.05, "navy", 0.012)
    for s in (-0.11, 0.11):
        p.mark(circle(x + s * k, z + 1.38 * k, 0.065 * k, 10), y - 0.16 * k - 0.04, eyes, 0.01)
    p.wire([(x, y, z + 1.56 * k), (x, y, z + 1.76 * k)], 1.0); p.cyl((x, y, z + 1.76 * k), (x, y, z + 1.84 * k), 0.05 * k, "banner", 8)


def right_things():
    with S.part("perfumes, inside", sun=0, line=0.75) as p:
        for a, b in NICHES:
            p.box(a - 0.2, b + 0.2, SHOP + 0.9, SHOP + 1.0, 1.4, 4.9, "warm"); p.box(a, b, SHOP + 0.4, SHOP + 0.9, 1.5, 1.7, "warm_floor")
            for v in (2.45, 3.2, 3.9):
                p.box(a, b, SHOP + 0.4, SHOP + 0.9, v - 0.05, v, "warm_dark")
            for v, n in ((1.7, 5), (2.45, 5), (3.2, 5), (3.9, 3)):
                for i in range(n):
                    bottle(p, a + 0.9 + (i - (n - 1) / 2) * 0.34, SHOP + 0.6, v, i * 2 + int(v * 4) + int(a), 1.15)
    with S.part("perfumes, frames") as p:
        for a, b in NICHES:
            p.extrude([grown(a, b, 1.7, 3.5, 0.16, 14), arch(a, b, 1.7, 3.5, 14)], "xz", SHOP - 0.10, SHOP + 0.02, "hall_gold", side="hall_gold")
        q = lambda r: [(67.15 + r * math.cos(math.tau * i / 28), 2.9 + r * 1.25 * math.sin(math.tau * i / 28)) for i in range(28)]
        p.extrude([q(0.48), q(0.40)], "xz", SHOP - 0.10, SHOP + 0.02, "hall_gold"); p.mark(q(0.40), SHOP - 0.03, "lab_win_light", 0.01); p.mark([(66.88, 2.55), (67.02, 2.5), (67.40, 3.32), (67.24, 3.38)], SHOP - 0.04, "lab_floor", 0.012)
    with S.part("counter of the perfumes") as p:
        for a, b in ((64.3, 66.8), (67.5, 70.0)):
            p.box(a, b, 5.6, 6.6, 0, 0.95, "wood", top="wood_lip"); p.box(a - 0.06, b + 0.06, 5.5, 6.7, 0.95, 1.03, "hall_gold"); p.box(a + 0.1, b - 0.1, 5.58, 5.60, 0.18, 0.80, "wood_dark", skip="k")
            for i in range(1, 4):
                u = a + (b - a) * i / 4
                p.wire([(u, 5.57, 0.18), (u, 5.57, 0.80)], 0.5)
        for i, u in enumerate((64.6, 64.9, 65.25, 67.8, 69.3, 69.6)):
            bottle(p, u, 6.0, 1.03, i * 3 + 1, 1.2)
        p.box(65.6, 66.3, 5.9, 6.2, 1.03, 1.5, "hall_gold"); p.box(65.55, 66.35, 5.8, 6.3, 1.5, 1.56, "hall_gold")
        p.lathe(68.6, 6.0, [(0.12, 1.03), (0.12, 1.06), (0.03, 1.1), (0.03, 1.35)], "hall_gold", 10); p.extrude(circle(68.6, 1.62, 0.28, 20), "xz", 5.96, 6.02, "hall_gold", front="lab_win_light")
    with S.part("shadow of the counter", sun=0) as p:
        for a, b in ((64.2, 66.9), (67.4, 70.1)):
            p.poly([(a, 5.2, 0.012), (b, 5.2, 0.012), (b, 5.62, 0.012), (a, 5.62, 0.012)], "hall_shade")
    with S.part("shade on the right wing", sun=0) as p:
        shaded(p, SHOP - 0.04, 60.6, 76, 0.8, 5.9, [(60.4, 3.0), (64.3, 0.7), (69.2, 2.8)]); shaded(p, SHOP - 0.04, 60.6, 76, GAL + 0.8, 13.0, [(56.0, 4.6), (62.6, 0.9), (67.6, 3.6)])
        for x in (67.15, 72.6):
            lit_wall(p, x, SHOP - 0.03, 0.8, 5.5, 2.7, 60.6, 76); lit_floor(p, x, 3.0, 0, 3.0, 2.4)
        for x in (62.0, 72.2):
            lit_wall(p, x, SHOP - 0.03, GAL + 0.8, 12.4, 3.0, 60.6, 76)
        for x in (57.3, 62.9):
            lit_floor(p, x, 2.6, GAL, 3.0, 1.9)
    with S.part("lamps of the right wing", sun=0) as p:
        for x in (67.15, 71.3):
            globe(p, x, 3.0, 4.55, 5.95, 0.34)
        globe(p, 62.9, 3.0, 11.0, 12.95, 0.42); globe(p, 57.82, 4.2, 11.0, 12.1, 0.34)      # the second one on an arm of the column: over it the platform is broken off
        p.tube([(58.4, 4.2, 12.1), (57.79, 4.2, 12.1)], 0.035, "frame", 6); p.tube([(58.4, 4.2, 11.75), (58.05, 4.2, 12.1)], 0.028, "frame", 6)
    a, b, c, d = TOYS
    with S.part("toy shop, inside", sun=0, line=0.8) as p:
        y = SHOP + 1.9
        p.box(a - 0.3, b + 0.3, y, y + 0.2, c - 0.3, d + 0.4, "warm"); p.box(a - 0.3, b + 0.3, SHOP + 0.4, y, c - 0.2, c, "warm_floor"); p.box(a - 0.3, b + 0.3, SHOP + 0.4, y, d, d + 0.2, "warm_dark"); p.box(a - 0.3, a - 0.15, SHOP + 0.4, y, c, d, "warm_dark"); p.box(b + 0.15, b + 0.3, SHOP + 0.4, y, c, d, "warm_dark")
        p.mark(circle((a + b) / 2 - 0.2, c + 1.7, 1.25, 36), y, "warm_glare")
        robot(p, 66.20, SHOP + 1.0, c, 1.35, "cloth_b"); robot(p, 64.90, SHOP + 1.2, c, 0.95, "banner"); robot(p, 67.40, SHOP + 1.25, c, 0.8, "cloth_c")
        p.box(68.10, b, SHOP + 1.3, y, c + 1.35, c + 1.42, "warm_dark")      # the model of a train on a shelf, and blocks under it
        for i in range(2):
            u = 68.25 + 1.12 * i
            p.box(u, u + 1.05, SHOP + 1.4, SHOP + 1.7, c + 1.52, c + 1.92, "train_roof"); p.box(u, u + 1.05, SHOP + 1.38, SHOP + 1.4, c + 1.58, c + 1.66, "banner", skip="k")
            for k in range(3):
                p.mark(rect(u + 0.10 + 0.31 * k, u + 0.33 + 0.31 * k, c + 1.70, c + 1.84), SHOP + 1.4, "navy")
        for u, v, k, m in ((68.40, 0, 0.42, "cloth"), (68.95, 0, 0.42, "banner"), (68.68, 0.42, 0.42, "cloth_b"), (69.80, 0, 0.5, "cloth_c")):
            p.box(u, u + k, SHOP + 1.1, SHOP + 1.1 + k, c + v, c + v + k, m)
        p.extrude([(68.90, d - 0.95), (69.80, d - 0.55), (70.20, d - 0.15), (69.30, d - 0.35)], "xz", SHOP + 1.2, SHOP + 1.23, "banner"); p.wire([(68.90, SHOP + 1.2, d - 0.95), (68.60, SHOP + 1.2, d - 1.15), (68.72, SHOP + 1.2, d - 1.35)], 0.8)
    with S.part("toy shop, front") as p:
        p.extrude([rect(a - 0.22, b + 0.22, c - 0.22, d + 0.22), rect(a, b, c, d)], "xz", SHOP - 0.14, SHOP + 0.02, "navy", side="navy_edge")
        for x in (a + 2.2, b - 2.2):
            p.box(x - 0.05, x + 0.05, SHOP + 0.05, SHOP + 0.15, c, d, "navy", skip="tb")
        p.box(a - 0.3, b + 0.3, SHOP - 0.5, SHOP, d + 0.22, d + 0.36, "hall_gold")
    with S.part("name of the toy shop", reads=1, sun=0) as p:
        row(p, "トイ", 66.5, d + 0.50, 0.62, SHOP - 0.03, "navy", 0.14, 0.35)
    with S.part("railing of the gallery") as p:
        p.railing(55.3, 59.7, LANE - 0.2, GAL, "hall_gold", 1.05, 1.1, 0.045)
    hanging_sign("sign in the hall of perfumes", 62.2, 2.6, 3.5, 5.95, "2F", "OUT")
    hanging_sign("sign on the gallery", 59.9, 2.6, 10.6, 12.95, "RF", "1F", -1, True)
    with S.part("number at the lift, plate") as p:
        p.box(76.18, 77.62, F - 0.10, F, 2.3, 4.7, "navy_edge", skip="k")
        p.box(76.12, 77.68, F - 0.14, F, 4.7, 4.80, "hall_gold", skip="k"); p.box(76.12, 77.68, F - 0.14, F, 2.2, 2.3, "hall_gold", skip="k")
    with S.part("number at the lift", when=1, reads=1) as p:
        letters(p, "2F", [76.9], 3.75, 0.70, F - 0.10, "store_line", 0.17)
    with S.part("number at the lift, arrow", when=1) as p:
        along(p, (76.9, 2.5), (76.9, 3.0), 0.18, F - 0.10, "store_line")
    with S.part("number at the lift, turned round", when=2, reads=1) as p:
        letters(p, "1F", [76.9], 3.1, 0.85, F - 0.10, "store_line", 0.17)


# ================================================================== on the roofs
def wheel():
    """The Ferris wheel of the roof garden. It still turns, very slowly."""
    x, y, z, r = 16.5, 7.0, 19.9, 4.2
    with S.part("legs of the wheel") as p:
        for d in (y - 1.05, y + 1.05):
            for s in (-1, 1):
                p.tube([(x + s * 0.16, d, z + 0.1), (x + s * 2.3, d, ROOF)], 0.13, "navy", 8); p.box(x + s * 2.3 - 0.3, x + s * 2.3 + 0.3, d - 0.3, d + 0.3, ROOF, ROOF + 0.18, "coping")
            p.tube([(x - 1.35, d, 16.8), (x + 1.35, d, 16.8)], 0.07, "navy", 6)
        p.cyl((x, y - 1.35, z), (x, y + 1.3, z), 0.24, "navy_edge", 18); p.cyl((x, y - 1.42, z), (x, y - 1.35, z), 0.36, "hall_gold", 20)
    with S.part("wheel of the roof garden", turn=(x, y, z, 5.0)) as p:
        n = 40
        for d in (y - 0.55, y + 0.55):
            for k, w in ((r, 0.085), (r - 0.62, 0.05)):
                q = [(x + k * math.cos(math.tau * i / n), d, z + k * math.sin(math.tau * i / n)) for i in range(n + 1)]
                p.tube(q, w, "banner" if k == r else "navy_edge", 6, caps=False)
            for i in range(20):
                a = math.tau * i / 20
                e = math.tau * (i + (0.5 if i % 2 else -0.5)) / 20
                p.wire([(x + (r - 0.62) * math.cos(a), d, z + (r - 0.62) * math.sin(a)), (x + r * math.cos(e), d, z + r * math.sin(e))], 0.8)
            for i in range(10):
                a = math.tau * i / 10
                p.tube([(x + 0.3 * math.cos(a), d, z + 0.3 * math.sin(a)), (x + r * math.cos(a), d, z + r * math.sin(a))], 0.035, "navy_edge", 5)
        p.cyl((x, y - 0.7, z), (x, y + 0.7, z), 0.42, "navy", 20)
        for i in range(10):                                                # round cabins look the same whichever way they hang
            a = math.tau * (i + 0.5) / 10
            u, v = x + r * math.cos(a), z + r * math.sin(a)
            m = ("cloth", "banner", "cloth_b", "cloth_c")[i % 4] if i < 8 else ("cloth", "cloth_b")[i - 8]
            p.cyl((u, y - 0.42, v), (u, y + 0.42, v), 0.60, m, 24); p.cyl((u, y - 0.46, v), (u, y - 0.42, v), 0.42, "hall_gold", 24, cap="pane_lit")
            p.wire([(u - 0.4, y - 0.47, v), (u + 0.4, y - 0.47, v)], 0.6); p.wire([(u, y - 0.47, v - 0.4), (u, y - 0.47, v + 0.4)], 0.6)


def bulbs(p, a, b, drop, n):
    """Coloured bulbs on a cable."""
    q = [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n, a[2] + (b[2] - a[2]) * i / n - 4 * drop * (i / n) * (1 - i / n)) for i in range(n + 1)]
    p.wire(q, 0.9)
    for i in range(1, n):
        u, d, v = q[i]
        p.cyl((u, d, v - 0.02), (u, d, v - 0.12), 0.05, "frame", 6); p.lathe(u, d, [(0.05, v - 0.36), (0.12, v - 0.28), (0.12, v - 0.20), (0.05, v - 0.12)], ("lamp", "lantern", "lamp", "neon_c")[i % 4] if i % 4 != 3 else "lamp", 8)


def terrace_things():
    z = ROOF
    wheel()
    with S.part("sweets stand") as p:
        p.box(11.2, 14.8, 1.3, 3.2, z, z + 1.05, "hall_teal"); p.box(11.1, 14.9, 1.15, 3.3, z + 1.05, z + 1.15, "coping")
        for x in (11.2, 14.62):
            p.box(x, x + 0.18, 1.3, 1.48, z + 1.15, z + 2.88, "hall_cream"); p.box(x, x + 0.18, 3.0, 3.18, z + 1.15, z + 2.88, "hall_cream")
        for i in range(6):
            p.box(11.3 + 0.6 * i, 11.6 + 0.6 * i, 1.28, 1.3, z + 0.12, z + 0.95, "hall_cream", skip="k")
    with S.part("sweets stand, inside", sun=0, line=0.8) as p:
        p.box(11.3, 14.7, 3.1, 3.2, z + 1.1, z + 2.88, "warm"); p.box(11.6, 14.4, 2.0, 2.2, z + 2.76, z + 2.86, "lamp")
        p.box(11.5, 14.5, 2.8, 3.1, z + 2.0, z + 2.06, "warm_dark")
        for i in range(7):
            p.lathe(11.8 + 0.4 * i, 2.9, [(0.13, z + 2.06), (0.13, z + 2.30), (0.07, z + 2.36)], ("banner", "cloth", "cloth_c", "cloth_b")[i % 4], 10)
        for i, u in enumerate((12.0, 12.5, 13.6)):                         # ices and a machine
            p.lathe(u, 2.0, [(0.02, z + 1.2), (0.12, z + 1.5), (0.15, z + 1.55), (0.10, z + 1.72), (0.02, z + 1.82)], ("cloth", "banner", "cloth_b")[i], 10, sides=["cloth_c", "cloth_c", ("cloth", "banner", "cloth")[i], ("cloth", "banner", "cloth")[i]])
    canopy(S, "roof of the sweets stand", 11, 15, 17, "cloth_b", "cloth", -0.74, 3.3, 0.44)
    with S.part("sweets stand, stays") as p:
        for x in (11.2, 14.68):
            p.box(x, x + 0.12, 1.35, 1.47, 16.5, 16.9, "frame")
    with S.part("light of the sweets stand", sun=0) as p:
        lit_floor(p, 13.0, 0.4, z, 3.0, 1.6); lit_floor(p, 22.0, 1.4, z, 3.0, 2.2); shadow(p, 13.0, 1.5, z, 2.0, 0.5)
    gantry(S, "stage of the wheel", 20, 24, 17, ROOF, (20.5, 23.5), True, 1.9)
    with S.part("lamp under the stage", sun=0) as p:
        p.box(21.2, 22.8, 0.5, 0.7, 16.42, 16.52, "lamp"); shine(p, 22, 1.2, 16.4, ROOF, 1.6, 4.6)
    with S.part("round sign at the stage") as p:                           # back over the roof of the carriage
        p.box(23.62, 23.76, 1.42, 1.56, 17, 18.70, "frame"); p.cyl((23.7, 1.38, 19.4), (23.7, 1.5, 19.4), 0.72, "store_sign", 30, cap="store_sign")
        q, m = circle(23.7, 19.4, 0.70, 30), circle(23.7, 19.4, 0.62, 30)
        for i in range(30):
            j = (i + 1) % 30
            p.mark([q[i], q[j], m[j], m[i]], 1.38, "store_line", 0.01)
    with S.part("round sign, arrow", when=1) as p:
        along(p, (23.25, 19.4), (23.85, 19.4), 0.17, 1.38, "store_line")
    with S.part("round sign, arrow the other way", when=2) as p:
        turn_back(p, [(24.02, 19.70), (23.42, 19.70), (23.42, 19.20), (23.72, 19.20)], 1.38, 0.13, "store_line")
    with S.part("machine on the terrace") as p:
        drinks(p, 18.0, 4.6, 5.4, z, "vend", "vend_low")
    with S.part("things along the terrace") as p:
        for x in (24.2, 25.0):
            plant(p, x, 8.6, z, S.rng, 1.2)
        for x in (12.2, 20.6):                                             # benches at the parapet
            p.box(x, x + 2.2, 10.2, 10.7, z + 0.44, z + 0.54, "wood", bottom="wood_dark"); p.box(x, x + 2.2, 10.7, 10.8, z + 0.6, z + 1.05, "wood")
            for u in (x + 0.2, x + 1.9):
                p.box(u, u + 0.1, 10.25, 10.75, z, z + 0.44, "frame")
    with S.part("bulbs over the roofs", sun=0, line=0.8) as p:
        bulbs(p, (16.62, 5.95, 20.02), (26.6, 2.3, 20.3), 1.0, 13); bulbs(p, (26.6, 2.3, 20.3), (41.6, 2.1, 17.0), 0.9, 18)
    with S.part("bulbs at the hole", when=1, sun=0, line=0.8) as p:        # in the turned room the way does not go across, so nothing shines there
        bulbs(p, (41.6, 2.1, 17.0), (51.15, 2.1, 16.9), 0.8, 12); bulbs(p, (51.15, 2.1, 16.9), (57.8, 1.45, 17.2), 0.7, 7)
    with S.part("poles of the bulbs") as p:
        p.move = CAR
        u, v = LOCAL(26.6, 20.4)
        p.box(u - 0.05, u + 0.05, 1.66, 1.76, 4.7, v, "frame")
        p.move = Matrix.Identity(4)
        p.box(41.55, 41.65, 1.78, 1.88, ROOF, 17.1, "frame")
    with S.part("poles of the bulbs at the hole", when=1) as p:
        p.box(51.05, 51.15, 1.78, 1.88, ROOF, 17.0, "frame"); p.box(57.75, 57.87, 1.30, 1.42, ROOF, 17.3, "frame")
    with S.part("neon on the parapet, back of it") as p:
        for x in (8.3, 9.7):
            p.box(x - 0.05, x + 0.05, 2.0, 2.1, 18, 20.6, "frame"); p.tube([(x, 2.05, 20.2), (x, 3.1, 18.1)], 0.035, "frame", 6)
        p.box(8.0, 10.0, 1.85, 2.0, 18.5, 20.6, "neon_box")
    with S.part("neon on the parapet", reads=1, sun=0) as p:
        q, m = circle(9.0, 19.55, 0.85, 30), circle(9.0, 19.55, 0.76, 30)
        for i in range(30):
            j = (i + 1) % 30
            p.mark([q[i], q[j], m[j], m[i]], 1.85, "neon_b")
        letters(p, "RF", [9.0], 19.15, 0.8, 1.85, "neon_c", 0.13)


def crew_things():
    """What the rescue crew left on its plates, and on the platform."""
    z = ROOF
    with S.part("small sign on the plates", when=1, sun=0) as p:
        p.box(46.0, 48.6, 1.64, 1.72, 15.25, 16.15, "store_sign"); p.box(45.95, 48.65, 1.62, 1.74, 16.15, 16.22, "hall_gold")
        for x in (46.3, 48.2):
            p.box(x, x + 0.1, 1.80, 1.88, z, 15.24, "frame"); p.box(x, x + 0.1, 1.725, 1.88, 15.10, 15.24, "frame")
    with S.part("way to the platform", when=1) as p:
        along(p, (47.75, 15.70), (48.2, 15.70), 0.11, 1.64, "store_line")
    with S.part("way to the platform, what", when=1, reads=1) as p:
        for i, c in enumerate("ホーム"):
            row(p, c, 46.18 + 0.48 * i, 15.51, 0.38, 1.64, "store_line", 0.14)
    with S.part("lamp at the hole", when=1) as p:
        flood(p, 50.4, 1.45, z, 1.9, 0.9)
    with S.part("light at the hole", when=1, sun=0) as p:                  # it ends where the plates end
        q = [(50.4 + 2.2 * math.cos(math.tau * i / 28), 0.3 + 1.3 * math.sin(math.tau * i / 28)) for i in range(28)]
        p.poly([(min(x, 51.97 if y < 0.301 else 51.42), y, z + 0.012) for x, y in q[:1] + [(52.6, 0.302)] + q[1:]], "hall_pool")
    with S.part("lamps on the plates") as p:
        flood(p, 43.6, 1.45, z, 1.9, 0.9)
        crate(p, 44.6, 1.05, z, 0.8, 0.45, 0.7, "vend_a"); crate(p, 45.6, 1.15, z, 0.6, 0.35, 0.6, "banner")
    with S.part("light on the plates", sun=0) as p:
        lit_floor(p, 43.6, 0.3, z, 2.2, 1.3)
    with S.part("sign at the hole, post", when=2) as p:                    # turned round: down here
        p.box(60.72, 60.88, 2.5, 2.66, z, 18.4, "frame"); p.cyl((60.8, 2.36, 17.2), (60.8, 2.54, 17.2), 0.95, "navy", 36, cap="lamp")
        p.box(59.78, 61.82, 2.36, 2.54, 18.24, 19.02, "navy", front="lamp")
    with S.part("sign at the hole", when=2) as p:
        along(p, (60.8, 17.78), (60.8, 17.12), 0.24, 2.36, "navy")
    with S.part("sign at the hole, what", when=2, reads=1) as p:
        letters(p, "OUT", [60.8], 18.37, 0.52, 2.36, "navy", 0.15)
    boards_canopy()


def boards_canopy():
    z = STATION
    with S.part("canopy of the platform", floor=2) as p:
        p.box(66, 72, -0.95, 4.3, 19 - RIM, 19, "deck_lip", top="deck", bottom="under")
        p.box(66.02, 71.98, -0.88, -0.76, 18.55, 19 - RIM, "deck"); p.box(66.02, 71.98, 4.1, 4.25, 18.55, 19 - RIM, "deck")
        for x in (66.05, 68.95, 71.8):
            p.box(x, x + 0.14, -0.76, 4.1, 18.6, 19 - RIM, "deck_low")
        for x, h in ((66.9, 0.2), (70.7, 0.26)):
            p.drip(x, 18.56, -0.88, h, "deck_drip", 0.03)
    with S.part("canopy of the platform, posts") as p:
        for x in (67.2, 70.8):
            p.box(x - 0.12, x + 0.12, 1.9, 2.14, z, 18.6, "deck"); p.box(x - 0.3, x + 0.3, 1.75, 2.3, z, z + 0.12, "deck")
            for s in (-1, 1):
                p.tube([(x, 2.02, 17.4), (x, 2.02 + s * 1.5, 18.55)], 0.06, "deck", 6)
        p.box(66.4, 71.6, 1.0, 1.25, 18.42, 18.54, "lamp")
    with S.part("light under the canopy", sun=0) as p:
        shine(p, 69, 2.0, 18.4, z, 5.2, 7.0); lit_floor(p, 69, 1.6, z, 4.0, 2.0)
    with S.part("station board", sun=0) as p:
        p.box(67.6, 70.4, 2.75, 2.86, 16.4, 17.7, "hall_cream"); p.box(67.55, 70.45, 2.72, 2.89, 17.7, 17.78, "frame"); p.mark(rect(67.6, 70.4, 16.4, 16.62), 2.75, "stripe", 0.01)
        for x in (67.9, 70.0):
            p.box(x, x + 0.08, 2.78, 2.84, 17.78, 18.6, "frame")
    with S.part("station board, writing", reads=1, sun=0) as p:
        row(p, "ホーム", 68.05, 16.84, 0.62, 2.75, "navy", 0.14, 0.2)
    with S.part("bench on the platform") as p:
        p.box(68.0, 70.0, 2.9, 3.4, z + 0.44, z + 0.54, "banner"); p.box(68.0, 70.0, 3.4, 3.5, z + 0.6, z + 1.1, "banner")
        for x in (68.2, 69.7):
            p.box(x, x + 0.1, 2.95, 3.45, z, z + 0.44, "frame")
    with S.part("shadow of the bench", sun=0) as p:
        shadow(p, 69.0, 3.1, z, 1.2, 0.4)
    with S.part("masts of the railway") as p:
        for x in (63.2, 74.6, 86.0):
            p.box(x - 0.13, x + 0.13, 9.0, 9.26, ROOF, 23.4, "deck"); p.box(x - 0.09, x + 0.09, 5.8, 9.0, 22.2, 22.36, "deck"); p.tube([(x, 9.0, 21.0), (x, 6.6, 22.2)], 0.05, "deck", 6)
        for a, b in ((63.2, 74.6), (74.6, 86.0)):
            sag(p, (a, 6.8, 22.2), (b, 6.8, 22.2), 0.55, 1.0); p.wire([(a, 6.8, 20.6), (b, 6.8, 20.6)], 0.9)
            for i in (1, 2, 3, 4, 5):
                t = i / 6
                p.wire([(a + (b - a) * t, 6.8, 22.2 - 2.2 * t * (1 - t)), (a + (b - a) * t, 6.8, 20.6)], 0.5)
        p.wire(smooth([(63.2, 6.8, 20.6), (60.9, 6.5, 19.9), (59.6, 6.2, 18.0), (59.5, 6.0, 16.9), (59.9, 5.9, 16.1)], 6), 0.9)        # torn: its ends hang down
        p.wire(smooth([(63.2, 6.8, 22.2), (61.9, 6.6, 21.4), (61.2, 6.6, 19.9), (61.35, 6.6, 18.9)], 6), 0.9)


# ================================================================== the neighbours, in the mist
def tower(p, x0, x1, y, top, mat, deep=6.0, foot=-6.0, step=2.4, wide=2.0, skip=0.35, glass="tower_win", crown=1):
    """A house far away, with some windows."""
    p.box(x0, x1, y, y + deep, foot, top, mat, skip="kb"); p.box(x0 - 0.2, x1 + 0.2, y - 0.2, y + deep, top, top + 0.4, mat, skip="kb")
    n, z = max(1, int((x1 - x0 - 0.6) / wide)), top - 1.6
    while z > max(foot + 1, top - 22):
        for i in range(n):
            if S.rng.random() > skip:
                u = x0 + 0.5 + (x1 - x0 - 1.0) * (i + 0.5) / n
                g = "far_" + evening_(u, z)
                p.mark(rect(u - 0.45, u + 0.45, z - 1.1, z), y, g if g != "far_" else glass)
        z -= step
    if crown:
        c = x0 + (x1 - x0) * S.rng.uniform(0.3, 0.7)
        p.box(c - 0.9, c + 0.9, y + 1, y + 3, top + 0.4, top + 1.8, mat, skip="kb")


def evening_(x, z, share=0.42):
    k = math.sin(x * 12.9898 + z * 78.233) * 43758.5453 % 1.0
    return "eve_" + "abcdef"[int(k / share * 6)] if k < share else ""


def neighbours():
    how = dict(line=0.8, cast=0)
    with S.part("house across the street", fog=0.18, **how) as p:
        tower(p, -10, -1.5, 15, 12.5, "wall"); tower(p, -0.6, 6.4, 19, 16.5, "far_b")
    with S.part("house behind the terrace", fog=0.42, line=0.65, cast=0) as p:
        tower(p, 2, 10, 30, 21.5, "wall"); tower(p, 24, 33, 34, 18.0, "far_b"); tower(p, 60, 68, 30, 19.5, "wall"); tower(p, 77, 90, 26, 22.5, "far_b")
    with S.part("house behind the great window", fog=0.50, line=0.6, cast=0) as p:
        tower(p, 44.5, 50.0, 30, 9.5, "wall"); tower(p, 51.0, 57.0, 36, 12.5, "far_b"); tower(p, 33, 42, 32, 13.0, "wall"); tower(p, 58, 63, 33, 11.0, "far_b")


def crew_crane():
    """The crane of the rescue crew stands behind the house. It laid the plates over the wreck, the next one still hangs on it."""
    (x0, z0), (x1, z1), y = (30.5, 11.5), (51.5, 28.0), 14.0
    long = math.hypot(x1 - x0, z1 - z0); dx, dz = (x1 - x0) / long, (z1 - z0) / long
    thick = lambda s: 0.62 * min(1.0, 0.35 + s / 4.0, 0.30 + (long - s) / 5.0)
    P = lambda s, v, w=0.0: (x0 + dx * s - dz * v, y + w, z0 + dz * s + dx * v)
    with S.part("crane of the crew", fog=0.24, line=0.7, cast=0) as p:
        cuts = [0, 2.6, long - 3.5, long]
        for v in (-1, 1):
            for w in (-0.5, 0.5):
                p.tube([P(s, v * thick(s), w * min(1, thick(s) / 0.5)) for s in cuts], 0.085, "hall_gold", 6)
        n = 21
        for i in range(n):                                                 # the lattice: tubes in front, thin lines at the back
            a, b, v = long * i / n, long * (i + 1) / n, 1 if i % 2 else -1
            p.tube([P(a, v * thick(a), -0.5 * min(1, thick(a) / 0.5)), P(b, -v * thick(b), -0.5 * min(1, thick(b) / 0.5))], 0.045, "hall_gold", 5, caps=False)
            p.wire([P(a, -v * thick(a), 0.5), P(b, v * thick(b), 0.5)], 0.5)
        for w in (-0.35, 0.35):
            p.wire([P(long, 0.25, w), (27.5, y + w, 13.0)], 0.7)            # the ropes that hold it up
        x, z = P(long + 0.15, 0)[0], P(long + 0.15, 0)[2]
        p.cyl((x, y - 0.28, z), (x, y + 0.28, z), 0.42, "navy", 18, cap="navy_edge"); p.cyl((x, y - 0.32, z), (x, y - 0.28, z), 0.14, "hall_gold", 10)
        x += 0.42
        for u in (x - 0.10, x + 0.10):
            p.wire([(u, y, z), (u, y, 23.6)], 0.7)
        p.box(x - 0.30, x + 0.30, y - 0.2, y + 0.2, 22.9, 23.6, "hall_gold"); p.box(x - 0.31, x + 0.31, y - 0.21, y + 0.21, 23.15, 23.35, "navy")
        p.tube(smooth([(x, y, 22.9), (x, y, 22.6), (x + 0.16, y, 22.4), (x + 0.02, y, 22.24), (x - 0.14, y, 22.36)], 4), 0.05, "navy", 6)
        for a in (-1.55, 1.55):
            for b in (-1.0, 1.0):
                p.wire([(x, y, 22.28), (x + a, y + b, 20.82 - a * 0.06)], 0.7)
        p.extrude([(x - 1.75, 20.90), (x + 1.75, 20.69), (x + 1.75, 20.46), (x - 1.75, 20.67)], "xz", y - 1.2, y + 1.2, "deck_lip", side="deck_low")
    with S.part("lamp of the crane", sun=0, line=0.8, cast=0) as p:
        q = P(long - 0.7, 0.62)
        p.box(q[0] - 0.05, q[0] + 0.05, y - 0.05, y + 0.05, q[2] - 0.5, q[2] - 0.1, "navy")
        p.mark(circle(q[0], q[2], 0.55, 20), y - 0.14, "store_halo", 0.0); p.cyl((q[0], y - 0.16, q[2]), (q[0], y + 0.1, q[2]), 0.16, "store_tail", 12)
