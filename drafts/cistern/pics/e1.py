import sys; sys.path.insert(0,'pics')
from ed import Ed
e=Ed('pics/part2.py'); rep=e.rep
rep('def pillar(p, x, y, r=1.5, mat="cistern_pillar", foot="cistern_pillar", n=22, near=True):','def pillar(p, x, y, r=1.5, mat="cistern_pillar", foot="cistern_pillar", n=22, near=True, head=9.0):')
rep('(3.4 * k, -2.7), (4.35 * k, DECK)]\n','(3.4 * k, -2.7), (4.35 * k, DECK)]\n    prof = [(min(a, head), b) for a, b in prof]\n')
rep('pillar(p, x, y, n=20 if i < 2 else 12, near=i < 2)','pillar(p, x, y, n=20 if i < 2 else 12, near=i < 2, head=max(1.5, math.hypot(x - CX, max(y - CY, 0)) - RAD - THICK - 0.15))')
rep('if outside(x, b, 0) and x > (45 if b < 28 else -99):','if outside(x, max(a, 4), 0.8) and x > (45 if b < 28 else -99):')
e.cut('def on_pillar(','def outside(','''def on_pillar(p, x, y, r, a0, a1, low, top, mat, n=14):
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


''')
rep('"cistern_stain" if False else "cistern_cap", 18)','"cistern_algae", 18)')
rep('neon(S, "waterway", "スイドー", 6.9, 1.6, 10.2, 0.88, "neon_b", arm=8.0)','neon(S, "waterway", "スイドー", 7.05, -1.3, 10.2, 0.88, "neon_b", arm=8.0)')
rep('sign("sign at the hole", 17.4, 2.55','sign("sign at the hole", 18.1, 2.55'); rep('sign("sign on the other side", 28.0, 2.55','sign("sign on the other side", 27.7, 2.55')
rep('''    sign("sign on the quay", 82.2 - 0.6, 3.9, -7.6, (None, "right"), ("1", "left"), w=2.5, h=0.95, glow=True)
    with S.part("post of the sign on the quay") as p:
        for x in (80.7, 82.5):
            p.box(x - 0.05, x + 0.05, 3.95, 4.05, QUAY, -7.6, "frame")
''','''    sign("sign at the pumps", 73.3, 0.6, -7.75, None, ("1", "left"), top=-6.0, w=2.5, h=0.95, glow=True, when=2)
''')
# moss off the 3
rep('for k, u, w in ((3, 0.12, 0.7), (6, 0.62, 1.1), (9, 0.05, 0.5)):','for k, u, w in ((3, 0.12, 0.7), (9, 0.05, 0.5)):')
# work lamps with a face
rep('''                p.box(x + u - 0.3, x + u + 0.3, y - 0.22, y + 0.1, top + 0.1, top + 0.55, "hall_cab", front="lamp")''','''                p.box(x + u - 0.32, x + u + 0.32, y - 0.2, y + 0.1, top + 0.08, top + 0.56, "hall_cab"); p.mark(rect(x + u - 0.25, x + u + 0.25, top + 0.15, top + 0.49), y - 0.2, "lamp"); p.box(x + u - 0.36, x + u + 0.36, y - 0.42, y - 0.2, top + 0.56, top + 0.60, "hall_cab")
                for b in (-0.08, 0.09):
                    p.wire([(x + u + b, y - 0.21, top + 0.15), (x + u + b, y - 0.21, top + 0.49)], 0.7)''')
# the gate: a thin plate in its slots
e.cut('def sluice():','def quay():','''def sluice():
    """The gate hangs in its frame over the way. One sees its edge."""
    with S.part("sluice gate", sun=0) as p:
        p.box(63.35, 63.65, F + 0.25, 5.6, -10.0, -9, "hall_teal", skip="t"); p.box(63.28, 63.72, F + 0.18, 5.6, -10.18, -9.98, "hall_cab")
        for u in (0.2, 1.9, 3.6, 5.2):
            p.box(63.2, 63.35, u, u + 0.16, -9.98, -9, "deck", skip="t"); p.box(63.65, 63.8, u, u + 0.16, -9.98, -9, "deck", skip="t")
        p.box(62.6, 64.4, F + 0.02, F + 0.3, -9.35, -9, "hall_dark", skip="t")


''')
# houses
rep(', (64.5, 74.0, 14, 7.6, "brick", 0.16)))',', (39.0, 45.6, 31, 15.5, "brick", 0.36)))')
rep('p.box(65.3, 75, F, 12, -0.6, 0, "under", top="asphalt", skip="b")','p.box(65.3, 75, F, 9.4, -0.6, 0, "under", top="asphalt", skip="bk")')
# street: a fence of the works across the gap
rep('''    with S.part("barrier of the works") as p:''','''    with S.part("fence of the works") as p:
        for i in range(6):
            x = 3.45 + 1.62 * i
            p.box(x, x + 1.56, 9.6, 9.66, 0.1, 2.5, "unit" if i != 2 else "hall_teal"); p.box(x - 0.05, x + 0.03, 9.56, 9.7, 0, 2.7, "frame")
        p.box(3.4, 13.1, 9.55, 9.6, 1.9, 2.14, "hazard")
    with S.part("barrier of the works") as p:''')
rep('IX, IY = 22.6, 6.3','IX, IY = 22.3, 6.3')
rep('block(p, x + 3.0, y + 0.3, -14.95, 3.6, 2.0, 0.6, -34, 8, "edge", "hall_floor")','block(p, x + 2.5, y + 0.2, -14.95, 3.6, 2.0, 0.6, -36, 8, "edge", "hall_floor")')
rep('p.tube([(x + u - 0.2, y + v, -13.1)','p.tube([(x + u - 0.7, y + v, -13.1)'); rep('(x + u + 0.25, y + v, -12.75), (x + u + 0.45 + a * 0.4,','(x + u - 0.25, y + v, -12.75), (x + u - 0.05 + a * 0.4,')
# the leaves
e.cut('        for u, d, h, w, k in ((-1.5, 1.05, -10.9','    with S.part("ferns"','''        for u, d, h, w, k in ((-1.7, 1.05, -10.85, 2.9, 1.2), (1.6, 1.05, -10.55, 2.8, 1.15), (0.0, 1.10, -9.4, 3.8, 1.7)):
            bough(p, t + u, y + d, h, w, k, "cistern_moss_b")
        for u, d, h, w, k in ((-1.95, 0.55, -10.6, 2.1, 0.85), (1.85, 0.55, -10.25, 2.0, 0.85), (-0.75, 0.50, -9.4, 2.3, 1.05), (0.75, 0.42, -8.95, 2.4, 1.1)):
            bough(p, t + u, y + d, h, w, k, "cistern_moss")
''')
# the beam: one body one can see through but that the water leaves out, and a few bright streaks that it mirrors
e.cut('def beam():','# ================================================================== the pillar hall','''def beam():
    """The light that falls through the roof. The water mirrors only its streaks."""
    fall = lambda t0, t1, y, k=0.0: [(18.4 + 7.4 * t0 - k, WATER), (18.4 + 7.4 * t1 - k, WATER), (21.2 + 3.7 * t1, 7.4), (21.2 + 3.7 * t0, 7.4)]
    with S.part("light through the roof", sun=0) as p:
        clear(p, fall(0, 1, 4.0), 4.0, "cistern_beam")
        clear(p, fall(0.16, 0.86, 5.6), 5.6, "cistern_beam")
    with S.part("streaks in the light", sun=0) as p:
        for a, b in ((0.10, 0.15), (0.24, 0.52), (0.60, 0.64), (0.78, 0.80)):
            p.mark(fall(a, b, 4.8), 4.8, "cistern_beam")
    with S.part("light on the broken edges", sun=0, floor=1) as p:
        for q in ([(19.3, F + 0.14), (20.88, F + 0.14), (20.88, LANE), (18.6, LANE)], [(25.12, F + 0.14), (26.3, F + 0.14), (25.5, LANE), (25.12, LANE)]):
            p.poly([(u, v, 1.014) for u, v in q], "hall_sun")


''')
e.save()
e=Ed('pics/part1.py'); rep=e.rep
rep('glow=False, turned_x=None):','glow=False, when=0):')
rep('    with S.part(name) as p:\n        p.box(x - w / 2, x + w / 2, y, y + 0.16','    with S.part(name, when=when) as p:\n        p.box(x - w / 2, x + w / 2, y, y + 0.16')
rep('for u in (1.5, 3.5, 5.5, 9.5, 11.5):','for u in (1.5, 8.5, 10.5):'); rep('for u in (1, 3, 5, 9, 11):','for u in (1, 8, 10):')
rep('for x in (16.4, 28.4, 35.2):\n            lamp(p, x, 2.2, 5.95, 7.0)','for x in (15.4, 31.4, 36.6):\n            lamp(p, x, 2.2, 5.95, 7.0, 1.8)')
rep('lit_floor(p, 16.6, 1.0, 1, 2.3, 1.8); lit_floor(p, 28.2, 1.0, 1, 2.6, 1.8, UPPER); lit_floor(p, 35.0, 1.0, 1, 2.6, 1.8, UPPER)','lit_floor(p, 16.4, 1.0, 1, 2.3, 1.8); lit_floor(p, 31.4, 1.0, 1, 2.6, 1.8, UPPER); lit_floor(p, 35.4, 1.0, 1, 2.4, 1.8, UPPER)')
rep('for x in (16.4, 28.4, 35.2):\n            shine(','for x in (15.4, 31.4, 36.6):\n            shine(')
# the broken end of the ramp
e.cut('    with S.part("broken end of the ramp"','    with S.part("brackets of the ramp"','''    with S.part("broken end of the ramp", sun=0) as p:
        a, b, u = way[-1]
        c = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - d) for t, d in ((0, 0.0), (0.22, 0.55), (0.38, 0.25), (0.66, 0.7), (0.84, 0.2), (1.0, 0.0))]
        p.extrude([a] + c[1:-1] + [b], "xy", u - h, u - 0.02, "hall_dark", front="hall_floor", side="edge")
        for t in (0.2, 0.62, 0.85):
            x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - 0.3
            p.tube([(x, y + 0.3, u - 0.35), (x + 0.05, y - 0.5, u - 0.4), (x + R.uniform(-0.2, 0.2), y - 1.0, u - R.uniform(0.5, 0.9))], 0.035, "flange", 5)
''')
# the lower wall lies in the shade
rep('''    with S.part("shaft wall, foot", sun=0, line=0.6) as p:                 # stained as high as the water has stood
        for k in range(N):
''','''    with S.part("shaft wall, foot", sun=0, line=0.6) as p:                 # it lies in the shade, and is stained as high as the water has stood
        for k in range(N):
            hole = [] if k == PLAIN else [arch(0.13, 0.87, LOW - 0.2, GATE_, SIDE)]
            on_wall(p, k, lambda: p.extrude([rect(0, 1, LOW - 0.4, -7.9)] + hole, "xz", 0, 1, "cistern_dim", back=False, sides=["", "", "", ""]) if False else flat_with_hole(p, hole), lift=0.006)
''')
rep('''WIN, GATE_ = (1.9, 9.2), -8.35''','''def flat_with_hole(p, hole):
    """The lower half of one piece of the wall, painted, with its opening left out."""
    if not hole:
        p.mark(rect(0, 1, LOW - 0.4, -7.9), 0, "cistern_dim", 0)
        return
    q = hole[0]                                                            # the two feet, then the arch from right to left
    top = q[2:]
    p.mark(rect(0, 0.13, LOW - 0.4, top[-1][1]), 0, "cistern_dim", 0); p.mark(rect(0.87, 1, LOW - 0.4, top[0][1]), 0, "cistern_dim", 0)
    for (a, b), (c, d) in zip(top, top[1:]):
        p.mark([(c, d), (a, b), (a, -7.9), (c, -7.9)], 0, "cistern_dim", 0)
    p.mark(rect(0, 0.13, top[-1][1], -7.9), 0, "cistern_dim", 0); p.mark(rect(0.87, 1, top[0][1], -7.9), 0, "cistern_dim", 0)


WIN, GATE_ = (1.9, 9.2), -8.35''')
rep('on_wall(p, k, lambda: p.extrude([rect(0, 1, LOW - 0.4, -7.9)] + hole, "xz", 0, 1, "cistern_dim", back=False, sides=["", "", "", ""]) if False else flat_with_hole(p, hole), lift=0.006)','on_wall(p, k, lambda: flat_with_hole(p, hole), lift=0.006)')
e.save()
e=Ed('pics/colours.py'); rep=e.rep
rep('"cistern_lit": {"rain": ["#b9b295", "#827f6c", "#5f5d4e", "#1b1b17"]','"cistern_lit": {"rain": WALL'); rep('"cistern_glow": {"rain": ["#6f8c82", "#48635a", "#36493f", "#151d1a"]','"cistern_glow": {"rain": PIL')
rep('"cistern_beam": {"rain": ["#f6f8e64a"], "night": ["#ffd99a3a"]','"cistern_beam": {"rain": ["#f8faea58"], "night": ["#ffd99a3a"]')
rep(''' "cistern_stain":''',''' "cistern_dim": {"rain": ["#8c9180", "#5c665b", "#424c43", "#171a16"], "night": ["#62716a", "#3a4844", "#28332f"], "kind": "painted"},
 "cistern_stain":''')
e.save()
