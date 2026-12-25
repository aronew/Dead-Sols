

# ================================================================== galleries, pipe, hoist
def galleries():
    for name, line, ends in (("gallery, left", [(14, TOP), (21, TOP)], "b"), ("gallery, right", UPPER, "ab"), ("lower gallery", [(30, MID), (43, MID)], "a")):
        with S.part(name, floor=1) as p:
            p.ground(line, F, LANE, deep=0.95, top="hall_floor", smooth=True, ends=ends, rim="edge")
            a, b = line[0][0], line[-1][0]
            if line is not UPPER:
                p.chips(a + 0.8, b - 0.8, line[0][1] - RIM, F, "edge", 0.5, 0.3)
    with S.part("stripes at the broken edges", floor=1) as p:
        for a, b in ((20.0, 20.85), (25.15, 26.0)):                         # none at the hoist: there the strip is on the plate that moves
            mind_the_gap(p, a, b, TOP)
    with S.part("under the galleries", sun=0) as p:
        for line, a, b in (([(14, 1), (21, 1)], 14, 21), (UPPER, 25, 38), ([(30, MID), (43, MID)], 30, 43)):
            for y in (-0.9, 2.2):
                L = [(x, z - 0.95) for x, z in piece(line, a + (0 if a == 14 else 0.25), b - (0 if b == 43 else 0.25))]
                p.extrude(L + [(x, z - 0.35) for x, z in L[::-1]], "xz", y, y + 0.4, "hall_dark")
    with S.part("broken steel", sun=0) as p:
        rebar(p, 21, 1, 1, (-1.1, 0.2, 1.4, 2.6)); rebar(p, 25, 1, -1, (-0.8, 0.7, 2.1), 0.4); rebar(p, 30, MID, -1, (2.4,), 0.3)
    with S.part("pillars of the galleries") as p:
        for x, top in ((19, 0), (25.7, 0), (36, at(UPPER, 36) - 1)):
            p.lathe(x, 2.2, [(0.62, LOW), (0.62, -14.3), (0.42, -14.0), (0.42, top - 0.9), (0.75, top - 0.2), (0.75, top + 0.05)], "hall_post", 14)
        for x in (19, 25.7):
            p.lathe(x, 2.2, [(0.43, -13.4), (0.43, -13.1)], "cistern_stain", 14, caps=False)
    with S.part("rails of the galleries") as p:
        p.rail([(14, 1), (21, 1)], 14.1, 20.2, 2.8, "banner", 1.1, 2.0)
        p.tube(bend([(20.15, 2.8, 2.1), (20.6, 2.8, 2.05), (21.1, 2.65, 1.2), (21.35, 2.6, 0.7)], 0.3), 0.055, "banner", 6)
        p.tube(bend([(25.7, 2.8, 2.1), (25.35, 2.8, 2.0), (24.95, 2.65, 1.25)], 0.3), 0.055, "banner", 6)      # bent where the roof has hit it
        p.rail(UPPER, 25.7, 37.8, 2.8, "banner", 1.1, 2.0)
        p.rail([(30, MID), (43, MID)], 31.0, 39.7, 2.8, "banner", 1.1, 2.1)
        p.tube(bend([(31.0, 2.8, MID + 1.1), (30.25, 2.95, MID + 1.1), (30.25, 2.95, -13.3), (30.9, 3.05, -13.9), (31.6, 3.05, at(LOWER, 31.6) + 1.1)], 0.35), 0.055, "banner", 6)
    with S.part("trestles") as p:                                          # the workers have shut the broken edge, long ago
        for x in (22.0 - 2.9, 26.7):
            z = 1
            for u in (x - 0.55, x + 0.55):
                p.tube([(u, 2.2, z), (u, 2.35, z + 0.95)], 0.035, "frame", 6); p.tube([(u, 2.55, z), (u, 2.35, z + 0.95)], 0.035, "frame", 6)
            p.box(x - 0.8, x + 0.8, 2.26, 2.34, z + 0.62, z + 0.92, "cloth")
            p.stripes(x - 0.78, x + 0.62, z + 0.64, z + 0.90, 2.26, "hazard", 4, 0.5)
            p.box(x - 0.09, x + 0.09, 2.22, 2.4, z + 0.95, z + 1.02, "frame"); p.lathe(x, 2.31, [(0.11, z + 1.02), (0.13, z + 1.14), (0.05, z + 1.26)], "cistern_orange", 12)


def gallery_lamps():
    with S.part("lamps under the ramp", sun=0) as p:
        lamp(p, 32.2, 2.7, -3.2, at(UPPER, 32.2) - 0.93, 1.7)
    with S.part("lamps under the ramp, light", sun=0, floor=1) as p:
        lit_floor(p, 32.6, 0.9, MID, 2.0, 1.8)


def rain_pipe():
    """The drain of the upper gallery. It is broken off half way down the pillar, and its water falls into the basin."""
    x, y, z = 25.12, 2.05, -8.1
    with S.part("rain pipe") as p:
        p.tube([(x, y, 0.1), (x, y, z)], 0.1, "hall_teal", 10)
        for h in (-0.55, -3.0, -5.5, z + 0.3):
            p.cyl((x, y, h - 0.07), (x, y, h + 0.07), 0.145, "frame", 10, cap="frame"); p.box(x, 25.6, y - 0.05, y + 0.05, h - 0.05, h + 0.05, "frame")
        S.spout(p, x, y, z, -1, "hall_teal")


def pipe_end():
    """The old inflow: its end lies on the gallery, with a blind lid on it. She climbs over it."""
    y, z, r = 0.45, MID + 1.0, 0.90
    with S.part("old pipe") as p:
        p.cyl((40.32, y, z), (43.05, y, z), r, "pipe", 26); p.cyl((40.06, y, z), (40.32, y, z), r + 0.09, "flange", 26); p.cyl((42.0, y, z), (42.12, y, z), r + 0.09, "flange", 26); p.cyl((42.16, y, z), (42.28, y, z), r + 0.09, "flange", 26)
        for x in (40.9, 42.75):
            p.box(x - 0.2, x + 0.2, y - 0.85, y + 0.85, MID, MID + 0.42, "hall_post")
        p.cyl((41.2, y - 0.8, z), (41.2, y - 1.18, z), 0.09, "flange", 10)
        q = circle(41.2, z, 0.44, 24)
        p.tube([(u, y - 1.2, v) for u, v in q + q[:1]], 0.05, "hall_cab", 6, caps=False)
        for a in range(3):
            t = math.tau * a / 6
            p.tube([(41.2 - 0.42 * math.cos(t), y - 1.2, z - 0.42 * math.sin(t)), (41.2 + 0.42 * math.cos(t), y - 1.2, z + 0.42 * math.sin(t))], 0.032, "hall_cab", 5)
        for i in range(8):                                                 # bolts round the lid
            t = math.tau * (i + 0.5) / 8
            p.cyl((39.97, y + (r - 0.1) * math.cos(t), z + (r - 0.1) * math.sin(t)), (40.07, y + (r - 0.1) * math.cos(t), z + (r - 0.1) * math.sin(t)), 0.055, "flange", 7)
    with S.part("grating on the pipe", floor=1) as p:
        p.slab([(40, F), (43, F), (43, 2.4), (40, 2.4)], MID + 2, 0.15, top="deck", side="deck", rim="deck")
        for i in range(1, 9):
            p.wire([(40 + i / 3, F + 0.15, MID + 2.006), (40 + i / 3, 2.4, MID + 2.006)], 0.35)
    with S.part("legs of the grating") as p:
        for x in (40.12, 42.72):
            for u in (F + 0.06, 2.1):
                p.box(x, x + 0.13, u, u + 0.13, MID, MID + 1.85, "deck")
    with S.part("puddle under the pipe", floor=1) as p:
        p.poly([(41.4 + 1.3 * math.cos(math.tau * i / 22) * (1 + 0.1 * math.sin(i * 2.2)), 0.1 + 1.1 * math.sin(math.tau * i / 22), MID + 0.006) for i in range(22)], "cistern_stain")


HX, HY = (27, 30), 3.15                                                    # the hoist: its columns, and the depth of its posts


def hoist():
    """The workers have put it where the lower gallery is broken off."""
    x0, x1 = HX
    m = (x0 + x1) / 2
    with S.part("frame of the hoist") as p:
        for x in (x0 + 0.05, x1 - 0.35):
            p.box(x, x + 0.3, HY, HY + 0.35, LOW, -0.2, "hall_cab")
            p.box(x - 0.16, x + 0.46, HY - 0.14, HY + 0.5, LOW, -14.5, "hall_post")
        p.box(x0 - 0.15, x1 + 0.15, HY - 0.12, HY + 0.5, -2.2, -1.75, "hall_cab")
        for a, b in ((-14.2, -11.9), (-9.6, -7.2), (-4.5, -2.3)):          # crossed struts
            p.tube([(x0 + 0.3, HY + 0.2, a), (x1 - 0.3, HY + 0.2, b)], 0.045, "hall_cab", 5); p.tube([(x1 - 0.3, HY + 0.25, a), (x0 + 0.3, HY + 0.25, b)], 0.045, "hall_cab", 5)
        for z in (-11.8, -9.7, -7.1, -4.6):
            p.box(x0 + 0.3, x1 - 0.3, HY + 0.1, HY + 0.26, z - 0.08, z + 0.08, "hall_cab")
        p.box(m - 0.5, m + 0.5, HY - 0.55, HY + 0.1, -2.45, -2.2, "frame")
        p.cyl((m, HY - 0.42, -2.75), (m, HY - 0.18, -2.75), 0.46, "frame", 22); p.cyl((m, HY - 0.5, -2.75), (m, HY - 0.40, -2.75), 0.12, "hall_cab", 12)
        p.box(x1 - 0.05, x1 + 0.85, HY - 0.05, HY + 0.55, MID + 1.55, MID + 2.35, "hall_teal"); p.mark(rect(x1 + 0.08, x1 + 0.72, MID + 1.7, MID + 2.2), HY - 0.05, "unit_dark")
        p.mark(circle(x1 + 0.24, MID + 1.95, 0.075, 10), HY - 0.05, "neon_c", 0.012); p.mark(circle(x1 + 0.52, MID + 1.95, 0.075, 10), HY - 0.05, "neon_b", 0.012)
    with S.part("ropes of the hoist") as p:
        for x in (m - 0.42, m + 0.42):
            p.wire([(x, HY + 0.05, -2.8), (x, HY + 0.05, LOW)], 0.7)
    with S.part("joint between gallery and lift", floor=1) as p:           # dark, so that one sees where the floor ends and the plate begins
        q = [(F - 0.006, MID - 0.95), (F - 0.006, MID - RIM), (F + RIM, MID + 0.007), (LANE, MID + 0.007)]
        for (u, v), (s, t) in zip(q, q[1:]):
            p.poly([(x1 - 0.004, u, v), (x1 + 0.17, u, v), (x1 + 0.17, s, t), (x1 - 0.004, s, t)], "ink")
        p.poly([(x1 - 0.008, LANE, MID - 0.95), (x1 - 0.008, F, MID - 0.95), (x1 - 0.008, F, MID - RIM), (x1 - 0.008, F + RIM, MID), (x1 - 0.008, LANE, MID)], "hall_dark")
    with S.part("lift", lift=0) as p:
        a, b = x0 + 0.06, x1 - 0.13
        p.slab([(a, F), (b, F), (b, 2.6), (a, 2.6)], WATER, 0.4, top="wood", side="hall_cab", rim="hall_cab")           # planks: another floor than the gallery's, day and night
        for i in range(1, 6):
            u = a + 0.48 + (b - a - 0.96) * i / 6
            p.wire([(u, F + RIM, WATER + 0.006), (u, 2.6 - RIM, WATER + 0.006)], 0.35)
        p.stripes(a + 0.04, b - 0.22, WATER - 0.36, WATER - 0.16, F, "ink", 6, 0.6)
        for u, v in ((a + RIM, a + 0.48), (b - 0.48, b - RIM)):            # the strip on both its ends, where one gets on and off
            p.poly([(u, F + RIM, WATER + 0.006), (v, F + RIM, WATER + 0.006), (v, 2.6 - RIM, WATER + 0.006), (u, 2.6 - RIM, WATER + 0.006)], "hall_cab")
            for i in range(5):
                y = F + 0.26 + 0.74 * i
                p.poly([(u, y, WATER + 0.012), (v, y + 0.16, WATER + 0.012), (v, y + 0.53, WATER + 0.012), (u, y + 0.37, WATER + 0.012)], "ink")
        for x in (x0 + 0.08, x1 - 0.24):
            p.box(x, x + 0.16, 2.42, 2.6, WATER, WATER + 3.4, "hall_cab")
        p.box(x0 + 0.08, x1 - 0.08, 2.40, 2.62, WATER + 3.4, WATER + 3.62, "hall_cab")
        for z in (0.55, 1.1):
            p.box(x0 + 0.24, x1 - 0.24, 2.46, 2.54, WATER + z - 0.04, WATER + z + 0.04, "hall_cab")
        p.box(m - 0.3, m + 0.3, 2.3, 2.42, WATER + 3.28, WATER + 3.42, "frame", bottom="lamp", front="lamp")
    with S.part("lift, light", lift=0) as p:
        lit_floor(p, m - 0.03, 0.6, WATER, 0.92, 1.6)
    with S.part("lift, light in the air", lift=0) as p:
        clear(p, [(x0 + 0.24, WATER + 0.02), (x1 - 0.24, WATER + 0.02), (m + 0.34, WATER + 3.27), (m - 0.34, WATER + 3.27)], 2.3, "hall_cone")
    with S.part("lamps of the hoist, light in the air", sun=0) as p:
        for z, foot in ((-4.3, MID), (-12.0, WATER)):
            clear(p, [(m - 1.45, foot + 0.02), (m + 1.45, foot + 0.02), (m + 0.55, z - 0.01), (m - 0.55, z - 0.01)], HY - 0.05, "hall_cone")
    with S.part("lamps of the hoist", sun=0) as p:
        for z in (-4.3, -12.0):
            wall_lamp(p, m, HY + 0.1, z, 1.1)


# ================================================================== where the light lands
def bough(p, x, y, z, w, h, mat, dark=None):
    """One flat cloud of leaves: jagged all round, flatter below."""
    n = 2 * round(8 + 3.4 * w)
    a0, pts = R.uniform(0, 1), []
    for i in range(n):
        a = math.tau * (i + a0) / n
        lump = 1 + 0.10 * math.sin(3 * a + 7 * a0) + 0.06 * math.sin(5 * a + 3 * x)
        k = lump * (1.0 if i % 2 else 0.84 - 0.10 / w) * R.uniform(0.95, 1.05) * (0.70 if math.sin(a) < -0.2 else 1.0)
        pts.append((x + w / 2 * k * math.cos(a), z + h / 2 * k * math.sin(a)))
    p.extrude(pts, "xz", y, y + 0.16, mat, back=False)


def fern(p, x, y, z, k, mat):
    for i in range(7):
        a = math.radians(24 + 22 * i + R.uniform(-5, 5)); l = k * R.uniform(0.8, 1.1) * (1.0 if 1 < i < 5 else 0.85)
        way = math.cos(a)
        tip = (x + l * way * 1.05, z + l * math.sin(a) * 0.72 - 0.22 * l * abs(way))
        mid = (x + l * way * 0.5, z + l * math.sin(a) * 0.62)
        n = (-(mid[1] - z), mid[0] - x); d = math.hypot(*n) or 1; n = (n[0] / d * 0.09 * k, n[1] / d * 0.09 * k)
        p.extrude([(x - 0.02, z), (mid[0] - n[0], mid[1] - n[1]), tip, (mid[0] + n[0], mid[1] + n[1])], "xz", y - 0.03 * i, y - 0.03 * i + 0.02, mat, back=False)


def block(p, x, y, z, w, d, h, tilt, turn_, mat, top=None):
    """A lump of broken concrete, leaning."""
    from mathutils import Matrix, Vector
    old = p.move
    p.move = Matrix.Translation(Vector((x, y, z))) @ Matrix.Rotation(math.radians(turn_), 4, "Z") @ Matrix.Rotation(math.radians(tilt), 4, "Y")
    p.box(-w / 2, w / 2, -d / 2, d / 2, 0, h, mat, top=top or mat)
    p.move = old


def heap_(p, x, y, w, d, z0, z1, mat, top, n=17, seed=1):
    r = random.Random(seed)
    k = [r.uniform(0.84, 1.12) for _ in range(n)]
    A = p.pts([(x + w / 2 * k[i] * math.cos(math.tau * i / n), y + d / 2 * k[i] * math.sin(math.tau * i / n), z0) for i in range(n)])
    B = p.pts([(x + w / 2 * (k[i] - 0.13) * math.cos(math.tau * i / n), y + d / 2 * (k[i] - 0.13) * math.sin(math.tau * i / n), z1) for i in range(n)])
    for i in range(n):
        p.face((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]), mat, True)
    p.face(B, top)


IX, IY = 22.3, 5.0


def island():
    """What fell down with the roof has become a small green island."""
    x, y = IX, IY
    with S.part("island", sun=0) as p:
        heap_(p, x, y, 8.6, 4.4, LOW, -14.72, "hall_post", "cistern_moss_b", 19, 3); heap_(p, x - 0.5, y + 0.5, 5.6, 3.2, -14.74, -14.34, "cistern_moss_b", "cistern_moss", 17, 5); heap_(p, x + 0.4, y + 0.8, 3.0, 1.8, -14.36, -14.02, "cistern_moss_b", "cistern_moss", 15, 8)
    with S.part("rubble", sun=0) as p:
        block(p, x + 2.5, y + 0.2, -14.95, 3.6, 2.0, 0.6, -36, 8, "edge", "hall_floor"); block(p, x - 3.1, y - 0.8, -15.1, 1.5, 1.2, 0.75, 13, 20, "edge", "hall_floor"); block(p, x - 1.9, y - 1.6, -14.95, 0.9, 0.8, 0.5, -9, -24, "hall_post"); block(p, x + 1.3, y - 1.7, -15.05, 1.1, 0.9, 0.62, 10, 32, "hall_post", "cistern_moss"); block(p, x + 4.4, y - 1.5, -15.25, 0.9, 0.8, 0.6, -14, 10, "hall_post")
        for u, v, a in ((4.45, 0.0, 0.35), (4.5, 0.5, 0.1), (4.4, -0.5, 0.6)):                      # steel at the end of the slab
            p.tube([(x + u - 0.7, y + v, -13.1), (x + u - 0.25, y + v, -12.75), (x + u - 0.05 + a * 0.4, y + v, -12.55 + a * 0.5)], 0.032, "flange", 5)
    with S.part("tree on the island", sun=0) as p:
        t = x + 0.2
        p.tube(bend([(t, y + 0.9, -14.2), (t + 0.15, y + 0.9, -13.0), (t - 0.25, y + 0.9, -11.6), (t + 0.05, y + 0.9, -10.2), (t + 0.25, y + 0.9, -9.2)], 0.5), 0.13, "trunk", 8, r2=0.035)
        for q in ([(-0.12, -12.2), (-0.8, -11.4), (-1.5, -11.1)], [(-0.15, -11.7), (0.6, -11.0), (1.35, -10.8)], [(0.0, -10.5), (-0.6, -9.9), (-1.0, -9.7)]):
            p.tube(bend([(t + u, y + 0.88, h) for u, h in q], 0.3), 0.06, "trunk", 6, r2=0.02)
    with S.part("leaves of the tree", sun=0, line=0.7) as p:
        for u, d, h, w, k in ((-1.7, 1.05, -10.85, 2.9, 1.2), (1.6, 1.05, -10.55, 2.8, 1.15), (0.0, 1.10, -9.4, 3.8, 1.7)):
            bough(p, t + u, y + d, h, w, k, "cistern_moss_b")
        for u, d, h, w, k in ((-1.95, 0.55, -10.6, 2.1, 0.85), (1.85, 0.55, -10.25, 2.0, 0.85), (-0.75, 0.50, -9.4, 2.3, 1.05), (0.75, 0.42, -8.95, 2.4, 1.1)):
            bough(p, t + u, y + d, h, w, k, "cistern_moss")
    with S.part("ferns", sun=0, line=0.7) as p:
        for u, v, h, k, m in ((-2.5, -0.9, -14.70, 0.95, "cistern_moss"), (-1.1, -1.0, -14.42, 0.8, "cistern_moss_b"), (1.9, -0.8, -14.70, 1.05, "cistern_moss"), (-3.4, 0.6, -14.72, 0.8, "cistern_moss_b"), (0.9, 0.0, -14.3, 0.7, "cistern_moss")):
            fern(p, x + u, y + v, h, k, m)
    with S.part("moss at the wall", sun=0, line=0.6) as p:
        for k, u, w in ((3, 0.12, 0.7), (9, 0.05, 0.5)):
            on_wall(p, k, lambda: p.mark([(u, -7.9), (u + w * 0.26, -7.9), (u + w * 0.24, -8.6), (u + w * 0.17, -8.5), (u + w * 0.12, -9.4), (u + w * 0.07, -8.7), (u + 0.01, -9.0)], 0, "cistern_moss_b", 0), lift=0.36)


def beam():
    """The light that falls through the roof. The water mirrors only its streaks."""
    fall = lambda t0, t1, top=DRUM + 0.68: [(18.4 + 7.4 * t0, WATER), (18.4 + 7.4 * t1, WATER), (21.5 + 3.3 * t1, top), (21.5 + 3.3 * t0, top)]
    with S.part("light through the roof", sun=0) as p:
        clear(p, fall(0, 1), 6.17, "cistern_beam")
        clear(p, fall(0.16, 0.86, DRUM - 0.05), 3.9, "cistern_beam")
    with S.part("streaks in the light", sun=0) as p:
        for a, b in ((0.10, 0.15), (0.24, 0.52), (0.60, 0.64), (0.78, 0.80)):
            p.mark(fall(a, b), 6.1, "cistern_beam")
    with S.part("light on the broken edges", sun=0, floor=1) as p:
        for q in ([(19.3, F + 0.14), (20.88, F + 0.14), (20.88, LANE), (18.6, LANE)], [(25.12, F + 0.14), (26.3, F + 0.14), (25.5, LANE), (25.12, LANE)]):
            p.poly([(u, v, 1.014) for u, v in q], "hall_sun")


def side_walls():
    """The two straight pieces of the shaft wall: an old outlet and its lamp on the left, a lamp over the pipe on the right."""
    x0, x1 = CX - RAD, CX + RAD
    y, z = 6.4, -12.4
    with S.part("old outlet", sun=0) as p:
        p.cyl((x0 - 0.1, y, z), (x0 + 0.42, y, z), 1.12, "flange", 26, cap="frame"); p.cyl((x0 + 0.40, y, z), (x0 + 0.43, y, z), 0.93, "ink", 26, caps=True)
        for i in range(-2, 3):                                             # bars in front of it
            h = math.sqrt(0.93 ** 2 - (0.34 * i) ** 2)
            p.box(x0 + 0.43, x0 + 0.49, y + 0.34 * i - 0.035, y + 0.34 * i + 0.035, z - h, z + h, "flange", skip="ltb")
        q = [(y + 0.55, LOW), (y - 0.5, LOW), (y - 0.36, z - 1.0), (y + 0.36, z - 1.0)]
        p.poly([(x0 + 0.05, a, b) for a, b in q[::-1]], "cistern_moss_b")
    with S.part("lamps on the side walls", sun=0) as p:
        for x, s, u, top, foot, w in ((x0, 1, 6.4, -9.6, -14.9, 3.0), (x1, -1, 5.7, -2.75, -7.35, 2.4)):
            q = [(x + s * 0.034, a, b) for a, b in lamp_arch(u, foot, top, w)]
            p.poly(q if s > 0 else q[::-1], "cistern_lit")
            p.box(min(x, x + s * 0.4), max(x, x + s * 0.4), u - 0.5, u + 0.5, top + 0.02, top + 0.2, "frame", bottom="lamp", **({"right": "lamp"} if s > 0 else {"left": "lamp"}))


# ================================================================== the pillar hall
def pillar(p, x, y, r=1.5, mat="cistern_pillar", foot="cistern_pillar", n=22, near=True, head=9.0):
    """One giant pillar, wide at its foot and opening like a mushroom under the ceiling. Only the side one can see."""
    k = r / 1.5
    prof = [(1.95 * k, LOW), (1.95 * k, -14.1), (1.5 * k, -13.6), (1.5 * k, -5.5), (1.64 * k, -5.5), (1.64 * k, -5.15), (2.05 * k, -4.5), (2.6 * k, -3.75), (3.4 * k, -2.85), (4.35 * k, DECK)]
    prof = [(min(a, head), b) for a, b in prof]                            # over the collar it opens so fast that all of it lies in the shade
    if not near:
        prof = [prof[i] for i in (0, 1, 2, 3, 6, 8, 9)]
    a0, a1 = math.radians(-218), math.radians(38)
    rings = [p.pts([(x + q * math.cos(a0 + (a1 - a0) * j / n), y + q * math.sin(a0 + (a1 - a0) * j / n), z) for j in range(n + 1)]) for q, z in prof]
    for i, (A, B) in enumerate(zip(rings, rings[1:])):
        for j in range(n):
            p.face((A[j], A[j + 1], B[j + 1], B[j]), foot if i < 2 else mat, True)
    p.face(p.pts([(x + 1.95 * k * math.cos(math.tau * j / 20), y + 1.95 * k * math.sin(math.tau * j / 20), -14.1 + 0.001) for j in range(20)]), foot)


def on_pillar(p, x, y, r, a0, a1, low, top, mat, n=14):
    """Paint on a pillar, from the angle a0 to a1 (-90 is the front). low, top: heights at t = 0 to 1 along it."""
    A, B = [], []
    for i in range(n + 1):
        t = i / n; a = math.radians(a0 + (a1 - a0) * t); c = (x + r * math.cos(a), y + r * math.sin(a))
        A.append((*c, low(t))); B.append((*c, max(top(t), low(t))))
    A, B = p.pts(A), p.pts(B)
    for i in range(n):
        q = [A[i], A[i + 1]] + ([B[i + 1]] if p.v[B[i + 1]][2] - p.v[A[i + 1]][2] > 1e-4 else []) + ([B[i]] if p.v[B[i]][2] - p.v[A[i]][2] > 1e-4 else [])
        if len(q) > 2:
            p.face(q, mat, True)


def outside(x, y, more=1.2):
    return math.hypot(x - CX, max(y - CY, 0)) > RAD + THICK + more and not (y < CY and x < CX + RAD + 3)


ROWS = ((4.5, 0.0), (13.5, 0.10), (22.5, 0.24), (31.5, 0.38), (40.5, 0.52), (49.5, 0.66))


def hall():
    for i, (y, fog) in enumerate(ROWS):
        with S.part(f"pillars {i}", sun=0, cast=0, fog=fog, line=1.0 - 0.5 * fog) as p:
            for x in range(-14, 63, 9):
                if outside(x, y) and not (i == 0 and x < 45) and not (x < 14 and y < 20):
                    if i in (1, 2, 3) and (x // 9 + i) % 2 == 0 and x > 10:       # small lamps far back, so one sees at night how far it goes on
                        z = -8.6
                        p.box(x - 0.35, x + 0.35, y - 1.75, y - 1.4, z, z + 0.2, "frame", bottom="lamp", front="lamp")
                        on_pillar(p, x, y, 1.545, -150, -30, lambda t: -13.5, lambda t: z - 0.05 - 4.9 * (2 * t - 1) ** 2, "cistern_glow", 10)
                    pillar(p, x, y, n=20 if i < 2 else 12, near=i < 2, head=max(1.5, math.hypot(x - CX, max(y - CY, 0)) - RAD - THICK - 0.15))
    with S.part("marks on the pillars", sun=0, line=0.6) as p:             # how high the water has stood, and a number for every pillar
        flat = lambda h: (lambda t: h)
        for x, y in ((49, 4.5), (58, 4.5)):
            on_pillar(p, x, y, 1.565, -205, 25, flat(-8.35), flat(-8.0), "hall_line", 18)
        on_pillar(p, 49, 4.5, 1.545, -210, -118, flat(-13.55), lambda t: -6.9 - 4.6 * t, "cistern_sun", 16)
        glow = lambda t, h: -13.55 + h * math.sqrt(max(0.0, 1 - t * t))
        on_pillar(p, 58, 4.5, 1.55, -192, -84, flat(-13.55), lambda t: glow(t, 2.3), "cistern_glow", 16)
        on_pillar(p, 49, 4.5, 1.55, -96, 12, flat(-13.55), lambda t: glow(1 - t, 4.4), "cistern_glow", 16)
    edges = [F, 9, 18, 27, 36, 45, 54, END]
    for i, (a, b) in enumerate(zip(edges, edges[1:])):                     # the ceiling, which is the street above
        fog = min(0.72, max(0.0, (a - 4) * 0.0135))
        with S.part(f"ceiling of the hall {i}", sun=0, cast=0, fog=fog, line=1 - 0.5 * fog) as p:
            ys = [a + (b - a) * j / 6 for j in range(7)]
            half = lambda y: math.sqrt(max((RAD + THICK) ** 2 - max(y - CY, 0) ** 2, 0)) if y < CY + RAD + THICK else 0
            for way in (1, -1):
                L = [(CX + way * half(y), y) for y in ys] + [(65.0 if way > 0 else -34.0, b), (65.0 if way > 0 else -34.0, a)]
                if way < 0 and b < 16:
                    continue
                p.poly([(x, y, DECK) for x, y in (L if way > 0 else L[::-1])], "cistern_cap")
            for x in range(-14, 63, 9):                                    # beams from pillar to pillar
                if outside(x, max(a, 4), 0.8) and x > (45 if b < 28 else -99):
                    p.box(x - 0.6, x + 0.6, max(a, 4), b, DECK - 0.7, DECK, "cistern_cap", skip="tk")
    with S.part("far wall of the hall", sun=0, cast=0, fog=0.8, line=0.4) as p:
        p.box(-60, 66, END, END + 1, LOW, DECK + 0.1, "hall_wall")
    for i, (a, b, fog) in enumerate(((9.4, 20, 0.06), (20, 32, 0.22), (32, 45, 0.4), (45, END, 0.58))):   # towards the river it is open
        with S.part(f"river side of the hall {i}", sun=0, cast=0, fog=fog, line=1 - 0.5 * fog) as p:
            m = round((b - a) / 5.6)
            w = (b - a) / m
            p.extrude([rect(a, b, LOW - 0.4, DECK)] + [arch(a + w * j + 0.8, a + w * (j + 1) - 0.8, LOW - 0.2, -5.0, 1) for j in range(m)], "yz", 64, 65.2, "cistern_wall", side="hall_post", sides=["", "", "", ""])


def scaffold():
    """The workers' boards round the second pillar. Nobody has to climb up there: they are boards of the kit, but without the pale edge that the way
    has, their rail is not red, and the lamps light the pillar only below them."""
    z = WATER + 4
    with S.part("scaffold", floor=2) as p:
        x0, x1, front, back = 55, 61, -0.95, 2.3
        p.box(x0, x1, front, back, z - RIM, z, "wood_dark", top="wood")
        for y in (front + 0.08, back - 0.3):
            p.box(x0 + 0.08, x1 - 0.08, y, y + 0.2, z - 0.42, z - RIM, "wood_dark")
        for i in range(4):
            x = x0 + 0.24 + (x1 - x0 - 0.48) * i / 3
            p.box(x - 0.13, x + 0.13, front - 0.10, back - 0.05, z - 0.34, z - RIM, "wood_dark")
        for i in range(1, 7):
            x = x0 + (x1 - x0) * i / 7 + S.rng.uniform(-0.06, 0.06)
            p.wire([(x, front, z + 0.004), (x, back, z + 0.004)], 0.35); p.wire([(x, front - 0.004, z), (x, front - 0.004, z - RIM)], 0.4)
        for x, h in ((x0 + 0.7, 0.16), (x1 - 0.9, 0.2)):
            p.drip(x, z - RIM - 0.01, front + 0.08, h, "wood_drip", 0.03)
    with S.part("scaffold tubes", sun=0) as p:
        for x in (55.35, 58.0, 60.65):                                     # the boards rest on brackets, so nothing stands before her
            p.box(x - 0.24, x + 0.24, 1.81, 2.29, LOW, WATER + 0.06, "frame"); p.tube([(x, 2.05, LOW), (x, 2.05, z + 1.25)], 0.055, "unit", 8)
            p.tube([(x, 2.05, z - 1.7), (x, -0.65, z - 0.46)], 0.05, "unit", 6); p.tube([(x, 2.05, z - 0.46), (x, -0.8, z - 0.46)], 0.05, "unit", 6)
        p.tube([(55.1, 2.05, -13.0), (60.9, 2.05, -13.0)], 0.045, "unit", 6)
        p.tube([(55.35, 2.05, -14.7), (58.0, 2.05, z - 0.4)], 0.04, "unit", 6); p.tube([(60.65, 2.05, -14.7), (58.0, 2.05, z - 0.4)], 0.04, "unit", 6)
    with S.part("rail of the scaffold") as p:
        p.tube([(55.1, 2.05, z + 1.1), (60.9, 2.05, z + 1.1)], 0.055, "flange", 8); p.tube([(55.1, 2.05, z + 0.58), (60.9, 2.05, z + 0.58)], 0.035, "flange", 6)
    with S.part("things on the scaffold") as p:
        crate(p, 59.2, 1.0, z, 0.95, 0.7, 0.8); crate(p, 59.35, 1.1, z + 0.7, 0.7, 0.5, 0.6, "hall_teal")
    with S.part("generator") as p:                                         # on a raft of planks, a step behind the way
        x, y, g = 52.45, 3.3, -14.55
        p.box(x - 0.2, x + 2.1, y - 0.2, y + 1.5, LOW, g, "wood", top="wood_top")
        p.box(x, x + 1.9, y, y + 1.2, g + 0.14, g + 1.15, "hall_cab"); p.box(x - 0.05, x + 1.95, y - 0.05, y + 1.25, g, g + 0.14, "frame"); p.box(x + 0.1, x + 1.8, y + 0.1, y + 1.1, g + 1.15, g + 1.25, "frame")
        for i in range(5):
            p.mark(rect(x + 0.14, x + 0.86, g + 0.32 + 0.14 * i, g + 0.39 + 0.14 * i), y, "ink")
        p.mark(rect(x + 1.1, x + 1.72, g + 0.55, g + 0.98), y, "unit_dark"); p.mark(circle(x + 1.27, g + 0.76, 0.1, 12), y, "cloth", 0.012); p.mark(rect(x + 1.45, x + 1.62, g + 0.7, g + 0.82), y, "neon_c", 0.012)
        p.tube(bend([(x + 0.3, y + 0.8, g + 1.2), (x + 0.3, y + 0.8, g + 1.75), (x + 0.02, y + 0.8, g + 1.85)], 0.15), 0.06, "flange", 8)
    with S.part("work lamps", sun=0) as p:
        for x, y, foot, way in ((51.6, 3.1, LOW, 1), (54.35, 5.0, LOW, 1)):
            top = -11.35
            for s in (-0.5, 0.5):
                p.tube([(x + s, y + 0.25, foot), (x, y, top - 1.1)], 0.035, "frame", 6)
            p.tube([(x, y - 0.5, foot), (x, y, top - 1.1)], 0.035, "frame", 6); p.tube([(x, y, top - 1.3), (x, y, top)], 0.04, "frame", 6); p.box(x - 0.75, x + 0.75, y - 0.05, y + 0.05, top, top + 0.07, "frame")
            for u in (-0.42, 0.42):
                p.box(x + u - 0.32, x + u + 0.32, y - 0.2, y + 0.1, top + 0.08, top + 0.56, "hall_cab"); p.mark(rect(x + u - 0.25, x + u + 0.25, top + 0.15, top + 0.49), y - 0.2, "lamp"); p.box(x + u - 0.36, x + u + 0.36, y - 0.42, y - 0.2, top + 0.56, top + 0.60, "hall_cab")
                for b in (-0.08, 0.09):
                    p.wire([(x + u + b, y - 0.21, top + 0.15), (x + u + b, y - 0.21, top + 0.49)], 0.7)
    with S.part("cables of the workers") as p:
        sag(p, (54.3, 3.9, -13.5), (54.35, 4.9, -12.4), 0.15, 0.9, 8); sag(p, (52.6, 3.5, -13.6), (51.65, 3.1, -12.4), 0.2, 0.9, 8)
        sag(p, (55.35, 2.05, z + 1.2), (49.8, 3.2, -9.0), 0.8, 0.9, 14); sag(p, (60.65, 2.05, z + 1.2), (62.2, 1.6, -9.3), 0.3, 0.9, 10)


def threshold():
    with S.part("threshold", floor=1) as p:
        p.ground(LOWER, F, 8.0, low=LOW, top="hall_floor", ramp="stone", smooth=True)
        p.chips(38, 44.5, SILL - RIM, F, "edge", 0.5, 0.4)
        front_in_the_water(p, LOWER, 31, 51, (36, 46))
    with S.part("grate in the threshold", floor=1) as p:
        for i in range(12):
            x = 43.2 + 0.13 * i
            p.poly([(x, F + 0.4, SILL + 0.006), (x + 0.07, F + 0.4, SILL + 0.006), (x + 0.07, 5.5, SILL + 0.006), (x, 5.5, SILL + 0.006)], "ink")
    with S.part("rail of the threshold") as p:
        line = piece(LOWER, 31, 51)
        p.rail(line, 31.6, 46.7, 3.05, "banner", 1.1, 2.52)
        z = at(LOWER, 46.7)
        p.tube(bend([(46.65, 3.05, z + 1.1), (46.98, 3.05, z + 0.98), (46.98, 3.05, z - 0.1)], 0.25), 0.055, "banner", 6)
    with S.part("lamps over the threshold", sun=0) as p:                   # the third hangs in the arch and leads through it, both ways
        for x in (34.2, 39.2, 44.0):
            lamp(p, x, 1.6, -9.3, -8.0, 1.8)
    with S.part("lamps over the threshold, light", sun=0, floor=1) as p:
        lit_floor(p, 34.0, 0.7, 0, 2.2, 1.7, LOWER); lit_floor(p, 39.4, 0.7, SILL, 2.2, 1.9); lit_floor(p, 43.3, 0.7, SILL, 1.62, 1.7)
    with S.part("lamps over the threshold, light in the air", sun=0) as p:
        for x, w in ((34.2, 2.3), (39.2, 2.3), (44.0, 1.5)):
            clear(p, [(x - w, at(LOWER, x) - 0.1), (x + w, at(LOWER, x) - 0.1), (x + 0.8, -9.42), (x - 0.8, -9.42)], 1.6, "hall_cone")


def section():
    """Where the picture is cut open one sees the dark earth between the rooms."""
    foundation("earth, left", STREET, -9, CX - RAD - 0.7, -8, 5.5, 1.0)
    with S.part("old pipes in the earth", sun=0) as p:                     # three of them, cut off with the rest
        for x, z, r in ((9.4, -4.2, 0.62), (11.0, -4.35, 0.42), (12.1, -4.1, 0.28)):
            p.cyl((x, F - 0.05, z), (x, F + 0.6, z), r, "pipe", 20, cap="frame"); p.extrude([circle(x, z, r + 0.08, 22), circle(x, z, r - 0.05, 22)], "xz", F - 0.12, F + 0.1, "flange")
    with S.part("wall of the shaft, cut") as p:
        p.box(43, 45, F, 3.4, -8, 8, "under", left="cistern_wall", bottom="hall_dark", skip="kt")
        p.wire([(43, F - 0.008, -4.9), (45, F - 0.008, -4.9)], 0.5); p.wire([(43, F - 0.008, 2.9), (45, F - 0.008, 2.9)], 0.5)
        p.box(42.9, 45.1, F - 0.06, 3.4, -8.0, -7.4, "hall_dark", skip="k")
    with S.part("sluice wall, cut") as p:
        p.box(62, 65, F, 9, -9, DECK, "under", right="cistern_wall", left="cistern_wall", bottom="hall_dark", skip="kt"); p.box(65, 75, F, 9.4, -6, -0.02, "under", bottom="hall_dark", right="cistern_wall", skip="klt"); p.box(62, 65, F, 9, DECK, -0.02, "under", skip="ktlrb")
        p.box(62.4, 65, 5.6, 9.4, LOW, -9, "cistern_wall", skip="kt")
        for x in (68.3, 71.7):
            p.wire([(x, F - 0.008, -5.9), (x, F - 0.008, -0.1)], 0.45)
        for x, h in ((66.2, 1.6), (70.4, 0.9), (73.9, 1.3), (63.2, 1.1), (46.8, 0.9)):
            p.drip(x, -0.12 if x > 62 else -0.2, F, h, "under_drip", 0.05)


def upper_street():
    """The street over the hall. Nobody walks there now."""
    with S.part("street over the hall", cast=0) as p:
        p.box(45, 65.3, F, 30, DECK, 0, "edge", top="asphalt", front="under", bottom="cistern_cap", skip="kb"); p.box(-34, 65, 30, END, DECK + 0.05, 0, "edge", top="asphalt", skip="b"); p.box(-34, 13.4, 4.6, 30, -1, 0, "edge", top="asphalt", skip="b"); p.box(65.3, 75, F, 9.4, -0.6, 0, "under", top="asphalt", skip="bk")
        p.box(45, 75, 5.2, 9.0, 0, 0.16, "stone", top="hall_floor", skip="b")
        for i in range(5):
            p.poly([(47 + 4 * i, 2.0, 0.01), (49.2 + 4 * i, 2.0, 0.01), (49.2 + 4 * i, 2.2, 0.01), (47 + 4 * i, 2.2, 0.01)], "street_line")
    with S.part("lamp posts over the hall") as p:
        for x in (49.0, 60.5):
            p.box(x - 0.2, x + 0.2, 5.6, 6.0, 0.16, 0.6, "stone"); p.tube(bend([(x, 5.8, 0.5), (x, 5.8, 6.1), (x + 1.7, 5.8, 6.5)], 0.6), 0.085, "deck", 8); p.box(x + 1.2, x + 2.3, 5.6, 6.0, 6.44, 6.6, "deck", bottom="lamp"); p.box(x + 1.3, x + 2.2, 5.64, 5.96, 6.36, 6.44, "lamp")
        sag(p, (45, 6, 7.4), (49, 5.8, 6.3), 0.5, 0.8); sag(p, (49, 5.8, 6.3), (60.5, 5.8, 6.3), 1.1, 0.8)
    with S.part("lamp posts over the hall, light", sun=0) as p:
        for x in (49.0, 60.5):
            lit_floor(p, x + 1.7, 4.0, 0, 2.7, 1.7); shine(p, x + 1.75, 5.8, 6.36, 0.16, 0.9, 5.0)
    houses("houses over the hall", ((46.4, 55.0, 15, 9.5, "plaster", 0.18), (56.5, 63.5, 18, 13.5, "wall", 0.26), (39.0, 45.6, 31, 15.5, "brick", 0.36)))
    houses("houses on the left", ((-9, 2.6, 22, 12.5, "wall", 0.22), (4.2, 12.4, 27, 17.0, "plaster", 0.32)))


def houses(name, rows):
    for i, (x0, x1, y, h, mat, fog) in enumerate(rows):
        with S.part(f"{name} {i}", fog=fog, line=1 - 0.7 * fog, cast=0) as p:
            p.box(x0, x1, y, y + 7, 0, h, mat, skip="b"); p.box(x0 - 0.15, x1 + 0.15, y - 0.2, y + 7, h, h + 0.35, "stone")
            n = max(2, round((x1 - x0) / 2.6)); g = (x1 - x0) / n
            for j in range(n):
                for k, z in enumerate(range(4, int(h) - 1, 3)):
                    if (j * 7 + k * 3 + i) % 5:
                        window(p, x0 + g * j + g * 0.24, z, g * 0.52, 1.6, y, sill=None)
            shutter(p, x0 + 1.0, x0 + 3.4, 0.16, 2.7, y); door(p, x1 - 2.2, 0.16, y, 1.1, 2.4, "deck")
            p.box(x0 + 0.5, x1 - 0.5, y - 0.8, y, 3.05, 3.2, "tile_edge")


# ================================================================== pumps and river
MX, MZ, MR, MY = 70.3, -9.7, 2.8, 9.0                                      # the round mouth


def pump_room():
    with S.part("floor of the pump room", floor=1) as p:
        p.ground(piece(OUT, 61, 75), F, MY, low=LOW, top="hall_floor", ramp="stone", smooth=True)
        p.chips(67.5, 73.5, PUMPS - RIM, F, "edge", 0.5, 0.4)
        front_in_the_water(p, OUT, 61, 75, (66, 75))
    with S.part("back wall of the pump room", sun=0) as p:
        p.extrude([rect(65, 75, LOW, -6), circle(MX, MZ, MR, 44)], "xz", MY, MY + 0.9, "cistern_wall", side="hall_post")
        for x in (66.3,):
            p.wire([(x, MY - 0.006, -13), (x, MY - 0.006, -6)], 0.45)
    with S.part("light on the wall of the pumps", sun=0) as p:
        for a, b in ((65, MX - 3.36), (MX + 3.36, 75)):
            p.mark(rect(a, b, PUMPS + 0.95, PUMPS + 1.25), MY, "banner")   # the red line goes on
        for x, a, b in ((66.05, 65, MX - 3.36), (74.3, MX + 3.36, 75)):
            for z0, z1 in ((PUMPS, PUMPS + 0.95), (PUMPS + 1.25, -6.7)):
                q = cut(lamp_arch(x, PUMPS, -6.8, 2.4), a, b, z0, z1)
                if len(q) > 2:
                    p.mark(q, MY, "cistern_lit", 0.002)
    with S.part("round mouth") as p:
        p.extrude([circle(MX, MZ, MR + 0.55, 44), circle(MX, MZ, MR, 44)], "xz", MY - 0.3, MY + 0.05, "hall_teal", side="hall_teal")
        p.bolts([(MX + (MR + 0.28) * math.cos(math.tau * i / 16), MZ + (MR + 0.28) * math.sin(math.tau * i / 16)) for i in range(16)], MY - 0.3, 0.09, 0.7)
    with S.part("wheel in the mouth", turn=(MX, MY + 0.4, MZ, 9)) as p:
        p.cyl((MX, MY + 0.1, MZ), (MX, MY + 0.7, MZ), 0.55, "cistern_wheel", 20)
        for i in range(6):
            a = math.tau * i / 6
            q = [(0.45, -0.22), (MR - 0.12, -0.75), (MR - 0.10, 0.35), (0.45, 0.25)]
            p.extrude([(MX + u * math.cos(a) - v * math.sin(a), MZ + u * math.sin(a) + v * math.cos(a)) for u, v in q], "xz", MY + 0.35, MY + 0.45, "cistern_wheel")
    with S.part("light from the mouth", sun=0, floor=1) as p:              # it lies on the floor as a long bright shape
        q = [(MX - 0.4 + 2.5 * math.cos(math.tau * i / 30) + 0.91 * math.sin(math.tau * i / 30), 4.6 + 3.2 * math.sin(math.tau * i / 30), PUMPS + 0.012) for i in range(30)]
        p.poly([(min(max(x, 67.1), 73.9), y, z) for x, y, z in q], "hall_sun")
    with S.part("pump") as p:                                              # one group on the right of the mouth
        x, y, z = 74.0, 6.6, PUMPS
        p.box(x - 1.0, x + 0.9, y - 0.9, y + 1.0, z, z + 0.35, "hall_post")
        p.lathe(x, y, [(0.72, z + 0.35), (0.80, z + 0.6), (0.80, z + 1.2), (0.55, z + 1.45), (0.55, z + 2.5), (0.42, z + 2.75)], "hall_teal", 22)
        p.lathe(x, y, [(0.86, z + 0.85), (0.86, z + 1.0)], "flange", 22); p.lathe(x, y, [(0.62, z + 1.5), (0.62, z + 1.62)], "flange", 20)
        p.tube(bend([(x - 0.6, y - 0.1, z + 0.75), (x - 2.0, y - 0.1, z + 0.75), (x - 2.0, y - 0.1, z - 0.3)], 0.5), 0.26, "pipe", 14)
        p.tube(bend([(x, y, z + 2.7), (x, y, z + 4.2), (x, y + 2.6, z + 4.2)], 0.6), 0.3, "pipe", 14); p.cyl((x, y, z + 3.2), (x, y, z + 3.35), 0.4, "flange", 16)
    with S.part("gauges", sun=0) as p:
        y = MY
        p.box(65.35, 66.75, y - 0.22, y, -10.3, -8.3, "hall_teal"); p.box(65.3, 66.8, y - 0.26, y, -8.3, -8.22, "frame")
        for i, (u, v) in enumerate(((65.75, -8.8), (66.35, -8.8), (66.05, -9.45))):
            p.mark(circle(u, v, 0.25, 20), y - 0.22, "clock"); a = math.radians((120, 60, 200)[i])
            p.wire([(u, y - 0.235, v), (u + 0.19 * math.cos(a), y - 0.235, v + 0.19 * math.sin(a))], 0.9)
            c = circle(u, v, 0.25, 20); p.wire([(a_, y - 0.23, b_) for a_, b_ in c + c[:1]], 0.7)
        for u, m in ((65.65, "neon_a"), (65.9, "neon_a"), (66.15, "neon_b")):
            p.mark(circle(u, -10.0, 0.07, 10), y - 0.22, m)
        p.tube(bend([(66.0, y - 0.12, -8.22), (66.0, y - 0.12, -7.3), (68.6, y - 0.12, -6.45), (71.5, y - 0.12, -6.45)], 0.4), 0.06, "pipe", 6)
    with S.part("lamps of the pump room", sun=0) as p:
        for x in (67.2, 73.0):
            lamp(p, x, 3.6, -7.1, -6, 1.9)
    with S.part("lamps of the pump room, light", sun=0, floor=1) as p:
        lit_floor(p, 71.4, 1.4, PUMPS, 2.4, 2.0); lit_floor(p, 64.6, 1.4, 0, 2.0, 1.8, OUT)
    with S.part("lamps of the pump room, light in the air", sun=0) as p:
        for x in (67.2, 73.0):
            clear(p, [(x - 2.4, PUMPS), (x + 2.4, PUMPS), (x + 0.85, -7.2), (x - 0.85, -7.2)], 3.6, "hall_cone")
    sluice()


def sluice():
    """The gate hangs in its frame over the way. One sees its edge."""
    with S.part("sluice gate", sun=0) as p:
        p.box(63.35, 63.65, F + 0.25, 5.6, -10.0, -9, "hall_teal", skip="t"); p.box(63.28, 63.72, F + 0.18, 5.6, -10.18, -9.98, "hall_cab")
        for u in (0.2, 1.9, 3.6, 5.2):
            p.box(63.2, 63.35, u, u + 0.16, -9.98, -9, "deck", skip="t"); p.box(63.65, 63.8, u, u + 0.16, -9.98, -9, "deck", skip="t")
        p.box(62.6, 64.4, F + 0.02, F + 0.3, -9.35, -9, "hall_dark", skip="t")


def quay():
    with S.part("quay", floor=1) as p:
        p.ground(piece(OUT, 75, 92), F, 4.6, low=LOW, top="floor", ramp="stone", smooth=True)
        p.chips(80.5, 91, QUAY - RIM, F, "edge", 0.5, 0.4)
        front_in_the_water(p, OUT, 75, 92)
    with S.part("things on the quay") as p:
        line = piece(OUT, 75, 92)
        p.rail(line, 75.4, 91.5, 4.35, "banner", 1.1, 2.4)
        x = 79.3
        z = at(OUT, x)
        p.box(x - 0.2, x + 0.2, 3.6, 4.0, z - 0.2, z + 0.5, "stone"); p.tube(bend([(x, 3.8, z + 0.4), (x, 3.8, z + 5.9), (x - 1.6, 3.8, z + 6.3)], 0.6), 0.085, "deck", 8); p.box(x - 2.2, x - 1.1, 3.6, 4.0, z + 6.24, z + 6.4, "deck", bottom="lamp"); p.box(x - 2.1, x - 1.2, 3.64, 3.96, z + 6.16, z + 6.24, "lamp")
        for u in (80.9,):
            p.lathe(u, 3.5, [(0.2, QUAY), (0.16, QUAY + 0.35), (0.26, QUAY + 0.42), (0.26, QUAY + 0.55)], "frame", 14)
    with S.part("quay lamp, light", sun=0, floor=1) as p:
        lit_floor(p, 77.7, 1.8, 0, 2.1, 1.8, OUT)
    with S.part("quay lamp, light in the air", sun=0) as p:
        shine(p, 77.6, 3.8, at(OUT, 79.3) + 6.16, at(OUT, 77.6), 0.9, 4.8)
    with S.part("works boat") as p:                                        # moored behind the quay
        x0, x1, y, z = 77.2, 84.5, 8.6, WATER - 0.4
        q = lambda u, v: (x0 + (x1 - x0) * u, z + 2.6 * v)
        out = [q(0.05, 0), q(0.90, 0), q(0.97, 0.5), q(1.0, 1.15), q(0.86, 1.0), q(0.0, 0.92)]
        p.extrude(out, "xz", y, y + 3.0, "hall_teal", side="hall_teal", sides=["", "hall_teal", "hall_teal", "wood_top", "wood_top", "hall_teal"])
        p.mark([q(0.0, 0.92), q(0.004, 0.80), q(0.86, 0.88), q(0.992, 1.03), q(1.0, 1.15), q(0.86, 1.0)], y, "cloth", 0.012)
        p.box(x0 + 0.7, x0 + 3.3, y + 0.5, y + 2.6, z + 2.4, z + 5.0, "cloth"); p.box(x0 + 0.5, x0 + 3.5, y + 0.3, y + 2.8, z + 5.0, z + 5.18, "hall_teal")
        for u in (0.95, 2.2):
            p.mark(rect(x0 + u, x0 + u + 0.9, z + 3.6, z + 4.6), y + 0.5, "pane_dim")
        p.box(x0 + 1.1, x0 + 1.5, y + 1.2, y + 1.6, z + 5.18, z + 6.2, "banner"); p.tube([(x0 + 4.3, y + 1.5, z + 2.4), (x0 + 4.3, y + 1.5, z + 7.4)], 0.07, "wood", 8); p.tube([(x0 + 4.3, y + 1.5, z + 3.2), (x0 + 6.6, y + 1.5, z + 6.4)], 0.05, "wood", 6)
        p.wire([(x0 + 4.3, y + 1.5, z + 7.3), (x0 + 6.6, y + 1.5, z + 6.4), (x0 + 6.6, y + 1.5, z + 3.8)], 0.7); p.box(x0 + 4.2, x0 + 4.4, y + 1.4, y + 1.6, z + 7.4, z + 7.6, "lamp")
    with S.part("far bank", fog=0.42, line=0.6, cast=0) as p:
        y = 46
        p.box(66, 130, y, y + 14, LOW, -10.5, "wall", skip="b")
        for x0, x1, h, m in ((67, 75, -4.2, "tower_a"), (76.5, 82, -6.6, "tower_b"), (83.2, 90, -2.6, "tower_a"), (91.5, 99, -5.8, "tower_b"), (100, 108, -3.2, "tower_a")):
            p.box(x0, x1, y + 2, y + 9, -10.5, h, m, skip="b")
            for i in range(int((x1 - x0) / 1.7)):
                for z in range(-9, int(h) - 1, 2):
                    if R.random() < 0.65:
                        p.mark(rect(x0 + 0.5 + 1.7 * i, x0 + 1.3 + 1.7 * i, z, z + 1.0), y + 2, "far_eve_" + R.choice("abcdef") if R.random() < 0.5 else "tower_win")
    with S.part("gate towers in the river", fog=0.30, line=0.7, cast=0) as p:
        for x in (74.5, 86.0):
            p.box(x, x + 3.0, 34, 38, LOW, 2.0, "hall_wall", skip="b"); p.box(x - 0.5, x + 3.5, 33.5, 38.5, 2.0, 4.8, "hall_post"); p.box(x - 0.7, x + 3.7, 33.3, 38.7, 4.8, 5.2, "hall_dark")
            p.mark(rect(x + 0.4, x + 2.6, 2.9, 4.0), 33.5, "pane_dim")
        p.box(77.5, 86.0, 34.6, 35.2, -4.5, 1.2, "hall_teal"); p.box(77.4, 86.1, 34.0, 38, 1.2, 2.0, "hall_dark")
        for i in range(1, 4):
            p.wire([(77.5, 34.59, -4.5 + 1.42 * i), (86, 34.59, -4.5 + 1.42 * i)], 0.6)


# ================================================================== the street and the gatehouse
def street():
    with S.part("street", floor=1) as p:
        p.ground(piece(STREET, -9, 8), F, 4.6, top="asphalt", ramp="stone", smooth=True)
        p.chips(-8, 4.6, -RIM, F, "edge", 0.6, 0.4)
    with S.part("floor of the gatehouse", floor=1) as p:
        p.ground(piece(STREET, 8, 14), F, 4.6, top="hall_floor", smooth=True)
    with S.part("kerb") as p:
        p.box(-9, 4.2, 4.3, 7.4, 0, 0.2, "stone", top="hall_floor", skip="b")
    with S.part("house on the street") as p:                               # somebody is always awake there
        y = 7.4
        p.box(-9, 3.4, y, 13, 0, 13.4, "brick", skip="b"); p.box(-9.1, 3.55, y - 0.16, 13.1, 13.4, 13.7, "stone"); p.box(-9, 3.45, y - 0.08, y, 3.6, 3.8, "stone", skip="k")
        for x, h in ((-2.3, 1.5), (0.6, 0.9), (0.75, 1.9), (2.8, 1.2)):
            p.drip(x, 13.4, y, h, "brick_drip")
        shutter(p, -3.2, -0.5, 0.2, 2.7, y); door(p, 0.7, 0.2, y, 1.15, 2.4, "deck"); poster(p, 2.3, 1.1, 0.75, 1.15, y, S.rng)
        windows(p, S, (-2.9, 0.4), (4.9, 8.8), 1.7, 1.9, y, 0.55, 0.5)
        p.tube([(3.1, y - 0.14, 0.2), (3.1, y - 0.14, 13.4)], 0.09, "pipe", 8)
    with S.part("street lamp") as p:
        x = 2.15
        p.box(x - 0.18, x + 0.18, 4.5, 4.86, 0.2, 0.62, "stone"); p.tube(bend([(x, 4.68, 0.5), (x, 4.68, 6.0), (x - 1.6, 4.68, 6.4)], 0.6), 0.085, "deck", 8); p.box(x - 2.2, x - 1.1, 4.48, 4.88, 6.34, 6.5, "deck", bottom="lamp"); p.box(x - 2.1, x - 1.2, 4.52, 4.84, 6.26, 6.34, "lamp")
    with S.part("street lamp, light", sun=0) as p:
        shine(p, 0.5, 4.68, 6.26, 0.2, 0.9, 5.0); lit_floor(p, 0.4, 2.0, 0, 2.7, 1.8)
    with S.part("fence of the works") as p:
        for i in range(6):
            x = 3.45 + 1.62 * i
            p.box(x, x + 1.56, 9.6, 9.66, 0.1, 2.5, "unit" if i != 2 else "hall_teal"); p.box(x - 0.05, x + 0.03, 9.56, 9.7, 0, 2.7, "frame")
        p.box(3.4, 13.1, 9.55, 9.6, 1.9, 2.14, "hazard")
    with S.part("barrier of the works") as p:                              # it stands open
        z = at(STREET, 6.6)
        p.box(6.35, 6.85, 3.2, 3.7, z - 0.1, z + 1.15, "hall_cab"); p.box(6.3, 6.9, 3.15, 3.75, z + 1.15, z + 1.25, "frame")
        c, s = math.cos(math.radians(99)), math.sin(math.radians(99))
        for i in range(8):
            q = [(6.6 + u * c - v * s, z + 1.0 + u * s + v * c) for u, v in ((i * 0.48, -0.075), (i * 0.48 + 0.48, -0.075), (i * 0.48 + 0.48, 0.075), (i * 0.48, 0.075))]
            p.extrude(q, "xz", 3.06, 3.16, "hazard" if i % 2 else "cloth")
        p.cyl((6.6, 3.04, z + 1.0), (6.6, 3.2, z + 1.0), 0.14, "frame", 14)
    with S.part("warning lamps", sun=0) as p:
        for x in (5.4, 7.6):
            z = at(STREET, x)
            p.box(x - 0.06, x + 0.06, 2.75, 2.87, z - 0.1, z + 1.2, "frame"); p.lathe(x, 2.81, [(0.13, z + 1.2), (0.15, z + 1.36), (0.05, z + 1.5)], "cistern_orange", 12)


def gatehouse():
    """A concrete house over the way. Behind the glass sits the man who watches the water."""
    x0, x1, z0, z1 = 8, 14, 6, 10
    with S.part("gatehouse") as p:
        p.extrude([rect(x0, x1, z0, z1)], "xz", F, 6.4, "wall", side="wall", sides=["hall_dark", "wall", "roof", "wall"])
        p.box(x0 - 0.18, x1 + 0.18, F - 0.18, 6.6, z1, z1 + 0.34, "stone", top="roof"); p.box(x0 - 0.06, x1 + 0.06, F - 0.10, F, z0, z0 + 0.34, "stone", skip="k")
        p.wear(x0 + 0.3, x1 - 0.3, z0 + 0.5, z1, F, "wall", 0.7)
        p.box(x0, x0 + 0.55, 3.9, 6.4, 1, z0, "wall", skip="tb"); p.box(x1 - 0.5, x1, 3.9, 6.4, 1, z0, "wall", skip="tb")
    with S.part("wall in the passage", sun=0) as p:
        p.extrude([rect(x0 + 0.55, x1 - 0.5, 1, z0), rect(9.35, 12.75, 2.1, 4.5)], "xz", 4.6, 4.85, "cistern_wall", side="hall_post")
        p.mark(rect(x0 + 0.55, x1 - 0.5, 1.5, 1.8), 4.6, "banner")
        p.box(9.25, 12.85, 4.45, 4.6, 1.98, 2.1, "stone"); p.box(9.25, 12.85, 4.5, 4.6, 4.5, 4.62, "frame")
        for x in (9.25, 11.0, 12.75):
            p.box(x, x + 0.1, 4.52, 4.66, 2.1, 4.5, "frame")
    with S.part("control room", sun=0, line=0.85) as p:
        a, b, back = 8.6, 13.4, 8.6
        p.box(a, b, back, back + 0.1, 1.6, 5.0, "warm", skip="k"); p.box(a - 0.1, a, 4.85, back, 1.6, 5.0, "warm_dark"); p.box(b, b + 0.1, 4.85, back, 1.6, 5.0, "warm_dark"); p.box(a, b, 4.85, back, 1.5, 1.6, "warm_floor"); p.box(a, b, 4.85, back, 5.0, 5.1, "warm_deep")
        p.box(9.2, 12.9, 8.3, 8.6, 2.2, 4.5, "warm_dark")
        for i, x in enumerate((9.75, 10.65, 11.55, 12.4)):                 # dials
            p.mark(circle(x, 3.85, 0.33, 22), 8.3, "warm_glare"); c = circle(x, 3.85, 0.33, 22); p.wire([(u, 8.29, v) for u, v in c + c[:1]], 0.7)
            t = math.radians((130, 70, 100, 40)[i]); p.wire([(x, 8.28, 3.85), (x + 0.25 * math.cos(t), 8.28, 3.85 + 0.25 * math.sin(t))], 0.9)
        for i in range(9):
            p.mark(circle(9.6 + 0.35 * i, 3.1, 0.07, 10), 8.3, ("neon_a", "neon_c", "neon_b")[(i * 4) % 3 if i % 4 else 0])
        p.box(9.3, 12.8, 6.2, 7.2, 2.35, 2.5, "warm_deep")                  # the desk, a chair, a screen, a man who has nodded off
        p.box(12.0, 12.7, 6.3, 6.8, 2.5, 3.05, "crt_dark", front="crt_dark"); p.mark(rounded(12.07, 12.63, 2.56, 2.99, 0.06, 2), 6.3, "crt_glow")
        p.extrude(rounded(10.05, 10.85, 2.0, 3.35, 0.2, 4), "xz", 5.5, 5.62, "crt_dark"); p.box(10.4, 10.5, 5.5, 5.62, 1.6, 2.0, "crt_dark")
        p.extrude([(10.1, 2.5), (10.95, 2.5), (10.9, 2.95), (10.65, 3.15), (10.3, 3.12), (10.1, 2.85)], "xz", 5.7, 5.9, "navy"); p.extrude(circle(10.72, 3.32, 0.25, 16), "xz", 5.72, 5.9, "crt_dark"); p.extrude([(10.45, 3.42), (10.98, 3.42), (11.12, 3.36), (10.95, 3.5), (10.86, 3.62), (10.56, 3.62)], "xz", 5.68, 5.92, "navy")
        p.lathe(9.6, 6.4, [(0.02, 2.5), (0.16, 2.52), (0.02, 2.56), (0.02, 3.0), (0.2, 3.0), (0.09, 3.22)], "crt_dark", 12)
    with S.part("light from the control room", sun=0, floor=1) as p:
        p.poly([(9.0, 4.3, 1.012), (8.7, 0.4, 1.012), (12.9, 0.4, 1.012), (12.9, 4.3, 1.012)], "hall_pool")
    with S.part("lamps of the passage", sun=0) as p:
        lamp(p, 11.0, 1.2, 5.5, 6.0, 2.2)
    with S.part("sign on the gatehouse", sun=0) as p:                      # a ring of light with a drop in it
        x, z, r = 11.0, 8.05, 1.3
        p.extrude(circle(x, z, r + 0.12, 44), "xz", F - 0.22, F, "neon_box")
        p.extrude([circle(x, z, r, 44), circle(x, z, r - 0.11, 44)], "xz", F - 0.25, F - 0.21, "neon_a", back=False)
        drop = [(x, z + 0.82)] + [(x + 0.52 * math.cos(math.radians(a)), z - 0.22 + 0.52 * math.sin(math.radians(a))) for a in range(30, -211, -12)]
        inn = [(x + (u - x) * 0.80, z - 0.12 + (v - z + 0.12) * 0.80) for u, v in drop]
        for i in range(len(drop)):
            j = (i + 1) % len(drop)
            p.mark([drop[i], drop[j], inn[j], inn[i]], F - 0.22, "neon_a", 0.01)
        for dz in (-0.05, -0.38):
            stroke(p, smooth([(x - 0.36, z + dz), (x - 0.18, z + dz + 0.09), (x, z + dz), (x + 0.18, z + dz - 0.09), (x + 0.36, z + dz)], 5), 0.07, F - 0.225, "neon_a")
    neon(S, "waterway", "スイドー", 7.05, -1.3, 10.2, 0.88, "neon_b", arm=8.0)


def signs():
    """Few, and every one of them lit. Where the way is plain lamps and pigeons lead: at the pumps, through the arch, along the lower gallery."""
    leap_sign("sign at the hole", 18.6, 2.2, 4.04, top=7.0)
    sign("sign on the other side", 27.35, 2.2, 4.2, ("2", "right"), ("OUT", "left"), top=7.0, glow=True)
    sign("sign at the cut end of the ramp", 39.02, 2.70, ARM - 1.05, ("3", "down"), None, top=ARM, w=1.75, h=0.86, glow=True, when=1)
    sign("sign over the pipe", 41.6, 2.4, -1.80, None, ("1", "left, up"), w=2.2, h=0.95, glow=True, when=2)      # up on the pipe, and from there on to the ramp
    with S.part("arms of the sign over the pipe", when=2, sun=0) as p:
        for z in (-1.60, -1.10):
            p.box(42.7, 43.0, 2.44, 2.50, z - 0.03, z + 0.03, "frame")
    sign("sign at the hoist, above", 28.5, HY - 0.3, -5.3, ("3", "down"), None, w=2.3, h=0.9, glow=True, when=1)
    sign("sign at the hoist, top", 28.5, HY - 0.3, -1.50, None, ("1", "right"), w=2.3, h=0.9, glow=True, when=2)    # over the wheel: from the water one does not see it yet
    sign("sign at the hoist, below", 28.5, HY - 0.3, -11.35, ("OUT", "right"), ("1", "up"), w=2.3, h=0.95, glow=True)
    sign("sign on the sluice", 63.5, F - 0.18, -8.35, (None, "right"), ("1", "left"), w=2.5, h=0.95, glow=True)


shaft(); roof(); ramp_round_the_wall(); cut_end(); galleries(); gallery_lamps(); rain_pipe(); pipe_end(); hoist(); island(); beam(); side_walls()
hall(); scaffold(); threshold(); section(); upper_street(); pump_room(); quay(); street(); gatehouse(); signs()

if __name__ == "__main__":
    S.save()
