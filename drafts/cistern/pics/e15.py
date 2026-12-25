"""e15.py : third and last pass, 25 Dec. The second first-time player: both true ways at the hole told alike, "3, down" at the cut end of the ramp and a lamp
there that is no step, the lift not to be mistaken for the floor beside it, fewer signs. The ground stays as it is. Applied after e14.py."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from ed import Ed
D = sys.argv[1] if len(sys.argv) > 1 else HERE
a, b = Ed(D + '/part1.py'), Ed(D + '/part2.py')

# ------------------------------------------------------------------ 1. the leap sign smaller, as high as the other one and no louder
a.cut('''def leap_sign(name''', '''def mind_the_gap(''', '''def leap_sign(name, x, y, z, k=0.86, top=None):
    """It says what one can do here: step off the edge and drop into the water. Only in the normal room, where she comes to the hole first. k: how big."""
    w, h = 3.0 * k, 1.6 * k
    with S.part(name, when=1, sun=0) as p:
        plate(p, x, y, z, w, h, top, True)
    with S.part(name + ", figure", when=1, sun=0) as p:
        a, b = x - w / 2 + 0.24 * k, x + w / 2 - 0.24 * k
        for u in (0.28 * k, 0.46 * k):
            n = round((b - a) / (0.62 * k) * 4)
            stroke(p, smooth([(a + (b - a) * i / n, z + u + 0.055 * k * math.sin(math.tau * i / 4)) for i in range(n + 1)], 4), 0.065, y, "neon_a")
        p.mark(rect(x - w / 2 + 0.11, x - 0.74 * k, z + 0.88 * k, z + 1.00 * k), y, "neon_a")          # the edge she steps off
        faller(p, x - 0.18 * k, z + 0.61 * k, 0.84 * k, y, "neon_a"); arrow_in(p, "down", x + 0.94 * k, z + 1.01 * k, 0.80 * k, y, "neon_a")


''')

# ------------------------------------------------------------------ 2. the cut end of the ramp: a lamp post instead of the box that looked like a step
a.cut('''def cut_end():''', '''def front_in_the_water(''', '''ARM = 1.60                                                                 # how high the arm of the lamp post at the cut end of the ramp is


def cut_end():
    """Where the ramp ends now: cut off clean, three cells over the roof of the pipe and two beside it. The workers have put a lamp post there, behind the
    rail. Its arm reaches out over the edge: the light falls past the cut on to the roof of the pipe, which is the way in both directions."""
    x, z = 38, at(UPPER, 38)
    with S.part("light on the cut end of the ramp", sun=0) as p:
        p.poly([(x + 0.012, u, v) for u, v in ((-1.46, z - 0.94), (2.97, z - 0.94), (2.97, z - 0.14), (-1.46, z - 0.14))], "cistern_lit")
    with S.part("lamp post at the cut end of the ramp", sun=0) as p:
        u = at(UPPER, x - 0.1)
        p.box(x - 0.17, x - 0.04, 2.74, 2.87, u - 0.02, ARM + 0.08, "frame"); p.box(x - 0.30, x - 0.005, 2.62, 2.98, u - 0.06, u + 0.07, "frame")
        p.box(x - 0.17, x + 2.78, 2.76, 2.85, ARM, ARM + 0.08, "frame")
        lamp(p, x + 2.42, 2.8, ARM - 0.30, ARM, 0.72)
    with S.part("lamp at the cut end of the ramp, light in the air", sun=0) as p:
        p.mark([(x + 0.45, MID + 2.05), (x + 4.95, MID + 2.05), (x + 2.74, ARM - 0.42), (x + 2.10, ARM - 0.42)], 2.95, "hall_cone")
    with S.part("lamp at the cut end of the ramp, light", sun=0, floor=1) as p:
        lit_floor(p, 41.5, 0.55, MID + 2, 1.36, 1.5); lit_floor(p, 37.25, 0.9, MID, 1.3, 1.6)


''')

# ------------------------------------------------------------------ 3. the lift
b.rep('''for a, b, z, mat in ((20.0, 20.85, TOP, "hazard"), (25.15, 26.0, TOP, "hazard"), (30.15, 30.85, MID, "hall_cab")):   # below, the yellow of the hoist
            mind_the_gap(p, a, b, z, mat=mat)''', '''for a, b in ((20.0, 20.85), (25.15, 26.0)):                         # none at the hoist: there the strip is on the plate that moves
            mind_the_gap(p, a, b, TOP)''')
a.rep('''def mind_the_gap(p, a, b, z, y1=LANE - 0.3, mat="hazard"):''', '''def mind_the_gap(p, a, b, z, y1=LANE - 0.3):''')
a.rep('''(u + 0.27, y1, z + 0.007), (u, y1, z + 0.007)], mat)''', '''(u + 0.27, y1, z + 0.007), (u, y1, z + 0.007)], "hazard")''')
b.rep('''    with S.part("lift", lift=0) as p:
        p.slab([(x0 + 0.06, F), (x1 - 0.06, F), (x1 - 0.06, 2.6), (x0 + 0.06, 2.6)], WATER, 0.4, top="deck", side="hall_cab", rim="deck")
        p.stripes(x0 + 0.1, x1 - 0.3, WATER - 0.36, WATER - 0.16, F, "ink", 6, 0.6)
''', '''    with S.part("joint between gallery and lift", floor=1) as p:           # dark, so that one sees where the floor ends and the plate begins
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
''')
b.rep('''lit_floor(p, m, 0.6, WATER, 1.36, 1.8)''', '''lit_floor(p, m - 0.03, 0.6, WATER, 0.92, 1.6)''')

# ------------------------------------------------------------------ 4. fewer signs
b.cut('''def signs():''', '''shaft(); roof(); ramp_round_the_wall();''', '''def signs():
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


''')
b.rep('''    with S.part("lamps over the threshold", sun=0) as p:
        for x in (34.2, 39.2):''', '''    with S.part("lamps over the threshold", sun=0) as p:                   # the third hangs in the arch and leads through it, both ways
        for x in (34.2, 39.2, 44.0):''')
b.rep('''lit_floor(p, 39.4, 0.7, SILL, 2.2, 1.9)''', '''lit_floor(p, 39.4, 0.7, SILL, 2.2, 1.9); lit_floor(p, 43.3, 0.7, SILL, 1.62, 1.7)''')
b.rep('''        for x in (34.2, 39.2):
            clear(p, [(x - 2.3, at(LOWER, x) - 0.1), (x + 2.3, at(LOWER, x) - 0.1), (x + 0.8, -9.42), (x - 0.8, -9.42)], 1.6, "hall_cone")''', '''        for x, w in ((34.2, 2.3), (39.2, 2.3), (44.0, 1.5)):
            clear(p, [(x - w, at(LOWER, x) - 0.1), (x + w, at(LOWER, x) - 0.1), (x + 0.8, -9.42), (x - 0.8, -9.42)], 1.6, "hall_cone")''')

# ------------------------------------------------------------------ small: the lamp on the right wall clear of the sign over the pipe, two pools of light on the ramp that ran into each other
b.rep('''(x1, -1, 5.7, -1.7, -7.35, 2.5)):''', '''(x1, -1, 5.7, -2.75, -7.35, 2.4)):''')
a.rep('''lit_floor(p, 35.4, 1.0, 1, 2.4, 1.8, UPPER)''', '''lit_floor(p, 35.65, 1.0, 1, 1.85, 1.8, UPPER)''')
a.save(); b.save()
