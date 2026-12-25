"""e12.py : second pass, 25 Dec. What a first-time player stumbled over: the turning point at the pipe, the landing behind it, the signs at the hole,
the scaffold that looked important, the plain front of the threshold. The ground stays as it is. Applied after e11.py."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from ed import Ed
D = sys.argv[1] if len(sys.argv) > 1 else HERE
a, b = Ed(D + '/part1.py'), Ed(D + '/part2.py')

# ------------------------------------------------------------------ signs
a.rep('''The ramp was made for lorries: it goes on round the whole wall of the shaft and comes back to the lower gallery, whose left half is gone.
''', '''The ramp was made for lorries, and once went on round the whole wall of the shaft down to the lower gallery, whose left half is gone too. Its
first bend has broken off: it now ends in a clean cut over the pipe, and what is left of the rest hangs on the wall far behind.
''')
a.rep('''WAY = {"right": (1, 0), "left": (-1, 0), "up": (0, 1), "down": (0, -1)}
LATIN["U"] = (((.08, .95),) + _bow(.36, .30, .28, .25, 180, 360) + ((.64, .95),),)       # the kit's U has one point twice, which bends its left leg
LATIN["3"] = (_bow(.33, .71, .27, .24, 150, -90), _bow(.34, .27, .31, .23, 90, -150))    # and its 3 is folded in the middle
''', '''WAY = {"right": (1, 0), "left": (-1, 0), "up": (0, 1), "down": (0, -1), "left, up": (-0.7071, 0.7071)}
LATIN["3"] = (_bow(.33, .71, .27, .24, 150, -90), _bow(.34, .27, .31, .23, 90, -150))    # the kit's 3 is folded in the middle
''')
a.cut('''def sign(name, x, y, z, here, there,''', '''    for when, what in ((1, here), (2, there)):''', '''def plate(p, x, y, z, w, h, top, glow):
    """The board of a sign. top: where it hangs from. glow: a frame of light on a dark box."""
    p.box(x - w / 2, x + w / 2, y, y + 0.16, z, z + h, "neon_box" if glow else "hall_teal"); p.box(x - w / 2 - 0.05, x + w / 2 + 0.05, y - 0.03, y + 0.19, z + h, z + h + 0.07, "frame")
    if glow:
        for a, b, c, d in ((x - w / 2 + 0.06, x + w / 2 - 0.06, z + 0.06, z + 0.11), (x - w / 2 + 0.06, x + w / 2 - 0.06, z + h - 0.11, z + h - 0.06), (x - w / 2 + 0.06, x - w / 2 + 0.11, z + 0.06, z + h - 0.06), (x + w / 2 - 0.11, x + w / 2 - 0.06, z + 0.06, z + h - 0.06)):
            p.mark(rect(a, b, c, d), y, "neon_a")
    if top is not None:
        for s in (-1, 1):
            p.box(x + s * w * 0.38 - 0.03, x + s * w * 0.38 + 0.03, y + 0.05, y + 0.11, z + h + 0.07, top, "frame")


def sign(name, x, y, z, here, there, w=2.9, h=1.05, top=None, glow=False, when=0):
    """One says: what is written there, and an arrow. here: for the normal room, there: for the turned one, both as (text, way) or (None, way) for
    the running man. top: where it hangs from. glow: it shines by itself."""
    ink = "neon_a" if glow else "hall_line"
    m = z + h / 2
    with S.part(name, when=when, sun=0) as p:
        plate(p, x, y, z, w, h, top, glow)
''')
a.rep('''s = -1 if way in ("left",) else 1 ''', '''s = -1 if way.startswith("left") else 1 ''')
a.rep('''if flat else 0.70 * h
''', '''if flat else (0.86 if "," in way else 0.70) * h
''')
a.rep('''def mind_the_gap(p, a, b, z, y1=LANE - 0.3):
''', '''def faller(p, x, z, k, y, mat):
    """The running man of the other signs, in the air, k high. x: his middle."""
    at_ = lambda *q: [(x + k * (u - 0.45), z + k * v) for u, v in q]
    p.mark(circle(*at_((0.46, 0.83))[0], 0.105 * k, 20), y, mat); p.mark(at_((0.33, 0.66), (0.59, 0.69), (0.60, 0.36), (0.43, 0.34)), y, mat)
    for q in (((0.37, 0.65), (0.15, 0.73), (0.05, 0.95)), ((0.55, 0.67), (0.77, 0.77), (0.84, 0.99)), ((0.48, 0.39), (0.28, 0.24), (0.34, 0.00)), ((0.55, 0.39), (0.75, 0.27), (0.70, 0.05))):
        stroke(p, at_(*q), 0.10 * k, y, mat)


def leap_sign(name, x, y, z, w=3.0, h=1.6, top=None):
    """It says what one can do here: step off the edge and drop into the water. Only in the normal room, where she comes to the hole first."""
    with S.part(name, when=1, sun=0) as p:
        plate(p, x, y, z, w, h, top, True)
    with S.part(name + ", figure", when=1, sun=0) as p:
        a, b = x - w / 2 + 0.24, x + w / 2 - 0.24
        for u in (0.27, 0.45):
            n = round((b - a) / 0.62 * 4)
            stroke(p, smooth([(a + (b - a) * i / n, z + u + 0.055 * math.sin(math.tau * i / 4)) for i in range(n + 1)], 4), 0.07, y, "neon_a")
        p.mark(rect(x - w / 2 + 0.11, x - 0.74, z + 0.88, z + 1.00), y, "neon_a")          # the edge she steps off
        faller(p, x - 0.18, z + 0.61, h - 0.76, y, "neon_a"); arrow_in(p, "down", x + 0.94, z + h / 2 + 0.21, h - 0.80, y, "neon_a")


def mind_the_gap(p, a, b, z, y1=LANE - 0.3, mat="hazard"):
''')
a.rep('''(u + 0.27, y1, z + 0.007), (u, y1, z + 0.007)], "hazard")''', '''(u + 0.27, y1, z + 0.007), (u, y1, z + 0.007)], mat)''')

# ------------------------------------------------------------------ the big numbers on the wall are the key: dark, and the 1 beside her when she stands at the hole
a.rep('''a red one for every fourth. The three floors have their numbers beside it."""''', '''a red one for every fourth. The three floors have their numbers beside it,
    so big and dark that one reads them from the hole: the 1 stands on the ring that is as high as the floor there."""''')
a.rep('''(("1", 3.4), ("2", -4.1), ("3", -12.4)):''', '''(("1", 1.36), ("2", -4.1), ("3", -12.4)):''')
a.rep('''letters(p, text, [x], z, 3.0, y, "hall_teal", 0.17)''', '''letters(p, text, [x], z, 3.4, y, "cistern_wheel", 0.19)''')

# ------------------------------------------------------------------ the lorry ramp: its first bend is gone
i = a.s.index('def ramp_round_the_wall():')
a.s = a.s[:i] + '''STANDS = 11                                                                # of the pieces of the lorry ramp the first that still stands. The bend before it is gone


def broken_end(p, end, before, h, r):
    """Where the lorry ramp has broken: a ragged edge and bent steel. end, before: the last corner that stands and the one before it."""
    (a, b, u), (c, d, _) = end, before
    e = ((a[0] + b[0] - c[0] - d[0]) / 2, (a[1] + b[1] - c[1] - d[1]) / 2)
    e = (e[0] / math.hypot(*e), e[1] / math.hypot(*e))                     # the way it once went on
    q = lambda t, o: (a[0] + (b[0] - a[0]) * t + e[0] * o, a[1] + (b[1] - a[1]) * t + e[1] * o)
    p.extrude([a] + [q(t, o) for t, o in ((0.22, 0.55), (0.38, 0.25), (0.66, 0.7), (0.84, 0.2))] + [b], "xy", u - h, u - 0.02, "hall_dark", front="hall_floor", side="edge")
    for t in (0.2, 0.62, 0.85):
        x, y = q(t, 1.3)
        p.tube([(*q(t, 0), u - 0.35), (*q(t, 0.8), u - 0.4), (x + r.uniform(-0.2, 0.2), y, u - r.uniform(0.5, 0.9))], 0.035, "flange", 5)


def ramp_round_the_wall():
    whole, h = bend_of_the_ramp(), 0.7
    way = whole[STANDS:]
    with S.part("ramp round the wall", sun=0, line=0.9) as p:
        for (a, b, u), (c, d, v) in zip(way, way[1:]):
            u, v = u - 0.02, v - 0.02
            p.poly([(*a, u), (*b, u), (*d, v), (*c, v)], "hall_floor"); p.poly([(*a, u - h), (*c, v - h), (*d, v - h), (*b, u - h)], "hall_dark")
            p.poly([(*c, v), (*c, v - h), (*a, u - h), (*a, u)], "edge"); p.poly([(*b, u), (*b, u - h), (*d, v - h), (*d, v)], "edge")
        weld(p)
    with S.part("broken ends of the ramp", sun=0) as p:
        broken_end(p, way[-1], way[-2], h, R); broken_end(p, way[0], way[1], h, random.Random(5))
    with S.part("brackets of the ramp", sun=0, line=0.7) as p:
        for k in range(1, N + 8 - STANDS):
            a, b, u = whole[7 + N - k][0], node(k, 0.05), whole[7 + N - k][2]
            c = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); d = (0.12 * math.sin(math.pi * k / N), 0.12 * abs(math.cos(math.pi * k / N)))
            for s in (-1, 1):
                q = [(c[0] + s * d[0], c[1] + s * d[1], u - h), (b[0] + s * d[0], b[1] + s * d[1], u - h), (b[0] + s * d[0], b[1] + s * d[1], u - h - 1.0)]
                p.poly(q if s < 0 else q[::-1], "hall_post")
            p.poly([(c[0] - d[0], c[1] - d[1], u - h), (b[0] - d[0], b[1] - d[1], u - h - 1.0), (b[0] + d[0], b[1] + d[1], u - h - 1.0), (c[0] + d[0], c[1] + d[1], u - h)], "hall_post")
    with S.part("rail of the ramp", sun=0, line=0.7) as p:
        path = [(*a, u) for a, _, u in way]
        for k, r in ((1.1, 0.055), (0.58, 0.032)):
            p.tube([(x, y, z + k) for x, y, z in path], r, "banner", 5)
        for x, y, z in path:
            p.box(x - 0.04, x + 0.04, y - 0.03, y + 0.03, z - 0.1, z + 1.1, "banner", skip="b")
        for (x, y, z), (a, b, c) in zip(path, path[1:]):
            if math.dist((x, y), (a, b)) > 2.4:
                q = ((x + a) / 2, (y + b) / 2, (z + c) / 2)
                p.box(q[0] - 0.04, q[0] + 0.04, q[1] - 0.03, q[1] + 0.03, q[2] - 0.1, q[2] + 1.1, "banner", skip="b")


def cut_end():
    """Where the ramp ends now: cut off clean, three cells over the roof of the pipe and two beside it. A lamp on the cut shows from below where the
    jump goes to, and lights the roof one jumps from."""
    x, z = 38, at(UPPER, 38)
    with S.part("light on the cut end of the ramp", sun=0) as p:
        p.poly([(x + 0.012, u, v) for u, v in ((-1.40, z - 0.94), (2.96, z - 0.94), (2.75, z - 0.36), (0.45, z - 0.36))], "cistern_lit")
    with S.part("lamp on the cut end of the ramp", sun=0) as p:
        p.box(x, x + 0.4, 0.5, 2.7, z - 0.36, z - 0.16, "frame", front="lamp", right="lamp", bottom="lamp")
    with S.part("lamp on the cut end of the ramp, light in the air", sun=0) as p:
        p.mark([(x + 0.02, MID + 2.05), (x + 4.3, MID + 2.05), (x + 0.4, z - 0.38), (x + 0.02, z - 0.38)], 2.5, "hall_cone")
    with S.part("lamp on the cut end of the ramp, light", sun=0, floor=1) as p:
        lit_floor(p, 41.5, 0.55, MID + 2, 1.36, 1.5)


def front_in_the_water(p, line, x0, x1, tiles=None):
    """The front of a floor that stands in the water: stained as high as the water has stood, and a course of tiles over it, from tiles[0] to tiles[1]."""
    r = random.Random(11)
    edge = lambda x: at(line, x) - RIM
    for top, mat, lift in ((WATER + 0.66, "cistern_stain", 0.006), (WATER + 0.26, "cistern_algae", 0.010)):
        xs = [x0 + (x1 - x0) * i / 120 for i in range(121)]
        xs = [x for x in xs if edge(x) > WATER - 0.02]
        up = [(x, min(top + 0.03 * math.sin(1.7 * x) + 0.02 * math.sin(4.3 * x + 1), edge(x))) for x in xs]
        p.mark([(xs[-1], WATER - 0.2), *up[::-1], (xs[0], WATER - 0.2)][::-1], F, mat, lift)
    if tiles:
        a, b, z, h, n = *tiles, PUMPS - 1.02, 0.45, round((tiles[1] - tiles[0]) / 0.5)
        gone = set(r.sample(range(2, n - 2), 2)); gone |= {min(gone) + 1}  # a few have fallen off
        w = (b - a) / n
        i = 0
        while i < n:
            j = i
            while j < n and (j in gone) == (i in gone):
                j += 1
            if i not in gone:
                p.mark(rect(a + w * i, a + w * j, z, z + h), F, "cistern_pillar", 0.012)
                for k in range(i + 1, j):
                    p.wire([(a + w * k, F - 0.014, z), (a + w * k, F - 0.014, z + h)], 0.4)
            i = j
'''
a.save()

# ------------------------------------------------------------------ the galleries
b.rep('''        for a, b, z in ((20.0, 20.85, TOP), (25.15, 26.0, TOP), (30.15, 30.85, MID)):
            mind_the_gap(p, a, b, z)
''', '''        for a, b, z, mat in ((20.0, 20.85, TOP, "hazard"), (25.15, 26.0, TOP, "hazard"), (30.15, 30.85, MID, "hall_cab")):   # below, the yellow of the hoist
            mind_the_gap(p, a, b, z, mat=mat)
''')
b.rep('''        p.rail([(30, MID), (43, MID)], 31.0, 39.7, 2.8, "banner", 1.1, 2.1)
''', '''        p.tube(bend([(25.7, 2.8, 2.1), (25.35, 2.8, 2.0), (24.95, 2.65, 1.25)], 0.3), 0.055, "banner", 6)      # bent where the roof has hit it
        p.rail(UPPER, 25.7, 37.8, 2.8, "banner", 1.1, 2.0)
        p.rail([(30, MID), (43, MID)], 31.0, 39.7, 2.8, "banner", 1.1, 2.1)
''')
b.rep('''        for x in (32.2, 38.6):
            lamp(p, x, 2.7, -3.2 if x < 35 else -4.0, at(UPPER, min(x, 38)) - 0.93, 1.7)
''', '''        for x, z in ((32.2, -3.2), (36.95, -3.7)):
            lamp(p, x, 2.7, z, at(UPPER, x) - 0.93, 1.7)
''')
b.rep('''lit_floor(p, 38.0, 0.9, MID, 1.9, 1.8)''', '''lit_floor(p, 37.3, 0.9, MID, 1.9, 1.8)''')
b.rep('''(x1, -1, 5.7, -3.6, -7.35, 2.3)):''', '''(x1, -1, 5.7, -1.7, -7.35, 2.5)):''')

# ------------------------------------------------------------------ the scaffold is not on the way: no pale edge, no red rail, no birds, no light over it
b.rep('''def scaffold():
    """The workers' boards round the second pillar, with everything they need."""
    z = WATER + 4
    boards(S, "scaffold", 55, 61, z, front=-0.95, back=2.3)
''', '''def scaffold():
    """The workers' boards round the second pillar. Nobody has to climb up there: they are boards of the kit, but without the pale edge that the way
    has, their rail is not red, and the lamps light the pillar only below them."""
    z = WATER + 4
    with S.part("scaffold", floor=2) as p:
        x0, x1, front, back = 55, 61, -0.95, 2.3
        p.box(x0, x1, front, back, z - RIM, z, "wood", bottom="wood_dark")
        for y in (front + 0.08, back - 0.3):
            p.box(x0 + 0.08, x1 - 0.08, y, y + 0.2, z - 0.42, z - RIM, "wood", bottom="wood_dark")
        for i in range(4):
            x = x0 + 0.24 + (x1 - x0 - 0.48) * i / 3
            p.box(x - 0.13, x + 0.13, front - 0.10, back - 0.05, z - 0.34, z - RIM, "wood", bottom="wood_dark")
        for i in range(1, 7):
            x = x0 + (x1 - x0) * i / 7 + S.rng.uniform(-0.06, 0.06)
            p.wire([(x, front, z + 0.004), (x, back, z + 0.004)], 0.35); p.wire([(x, front - 0.004, z), (x, front - 0.004, z - RIM)], 0.4)
        for x, h in ((x0 + 0.7, 0.16), (x1 - 0.9, 0.2)):
            p.drip(x, z - RIM - 0.01, front + 0.08, h, "wood_drip", 0.03)
''')
b.rep('''p.tube([(55.1, 2.05, z + 1.1), (60.9, 2.05, z + 1.1)], 0.055, "banner", 8); p.tube([(55.1, 2.05, z + 0.58), (60.9, 2.05, z + 0.58)], 0.035, "banner", 6)''',
      '''p.tube([(55.1, 2.05, z + 1.1), (60.9, 2.05, z + 1.1)], 0.055, "flange", 8); p.tube([(55.1, 2.05, z + 0.58), (60.9, 2.05, z + 0.58)], 0.035, "flange", 6)''')
b.rep('''        p.lathe(56.2, 1.5, [(0.2, z), (0.17, z + 0.42)], "hall_cab", 14); p.tube(bend([(56.02, 1.5, z + 0.4), (56.2, 1.42, z + 0.72), (56.38, 1.5, z + 0.4)], 0.15), 0.014, "frame", 5)
''', '')
b.rep('''lambda t: glow(t, 4.9), "cistern_glow", 16)''', '''lambda t: glow(t, 2.3), "cistern_glow", 16)''')

# ------------------------------------------------------------------ fronts that stand in the water
b.rep('''        p.chips(38, 44.5, SILL - RIM, F, "edge", 0.5, 0.4)
''', '''        p.chips(38, 44.5, SILL - RIM, F, "edge", 0.5, 0.4)
        front_in_the_water(p, LOWER, 31, 51, (36, 46))
''')
b.rep('''        p.chips(67.5, 73.5, PUMPS - RIM, F, "edge", 0.5, 0.4)
''', '''        p.chips(67.5, 73.5, PUMPS - RIM, F, "edge", 0.5, 0.4)
        front_in_the_water(p, OUT, 61, 75, (66, 75))
''')
b.rep('''        p.chips(80.5, 91, QUAY - RIM, F, "edge", 0.5, 0.4)
''', '''        p.chips(80.5, 91, QUAY - RIM, F, "edge", 0.5, 0.4)
        front_in_the_water(p, OUT, 75, 92)
''')

# ------------------------------------------------------------------ signs
b.rep('''    sign("sign at the hole", 18.1, 2.2, 4.2, ("3", "down"), ("OUT", "left"), top=7.0)
''', '''    leap_sign("sign at the hole", 18.6, 2.2, 3.85, top=7.0)
    sign("sign at the hole, turned", 18.1, 2.2, 4.2, None, ("OUT", "left"), top=7.0, when=2)
''')
b.rep('''("3", "left"), ("1", "right"), top=at(UPPER, 34) - 0.95, w=2.6, h=0.95)
''', '''("3", "left"), None, top=at(UPPER, 34) - 0.95, w=2.6, h=0.95, when=1)
    sign("sign over the pipe", 41.6, 2.4, -3.75, None, ("1", "left, up"), w=2.2, h=0.95, glow=True, when=2)      # up on the pipe, and from there on to the ramp
    with S.part("arms of the sign over the pipe", when=2, sun=0) as p:
        for z in (-3.55, -3.05):
            p.box(42.7, 43.0, 2.44, 2.50, z - 0.03, z + 0.03, "frame")
''')
b.rep('''ramp_round_the_wall(); galleries();''', '''ramp_round_the_wall(); cut_end(); galleries();''')
b.save()
