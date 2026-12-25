"""Second pass: points 1 to 6 of the order. Every replacement has to fit exactly once."""
import re
f = '/tmp/claude-0/s/214224207069/scratchpad/sw/aquarium/art/blender/aquarium.py'
s = open(f).read()


def sub(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90])
    s = s.replace(a, b)


# ---------------------------------------------------------------- 1. the floor edge: painted water
sub('''round lift, over the open water, and across an arched bridge to the roof terrace. A red line runs along the front of everything that belongs to it.
''', '''round lift, over the open water, and across an arched bridge to the roof terrace. A strip of painted water runs along the front of everything
that belongs to it. Only the street before the house and the terrace behind it have the red line of the city.
''')
sub('''def red_line(p, line, drop=0.40, thick=0.17, y=F):
    """Marks the way."""
''', '''def water_line(name, *runs, drop=0.43, deep=0.16, high=0.045, crest=0.05, long=1.25):
    """The mark of this house along the way: a strip of painted water, level at its foot, with small waves and a pale crest on top."""
    with S.part(name, sun=0, cast=0, line=0) as p:
        for line in runs:
            a, b = line[0][0], line[-1][0]
            n = max(2, round((b - a) / long * 10))
            xs = sorted({round(a + (b - a) * i / n, 4) for i in range(n + 1)} | {round(x, 4) for x, _ in line})
            top = [at(line, x) - drop + high * math.sin(math.tau * x / long) for x in xs]
            for x, u, h, k in zip(xs, xs[1:], top, top[1:]):
                p.mark([(x, at(line, x) - drop - deep), (u, at(line, u) - drop - deep), (u, k), (x, h)], F, "aquarium_far", 0.010)
                p.mark([(x, h - crest / 2), (u, k - crest / 2), (u, k + crest / 2), (x, h + crest / 2)], F, "aquarium_mid", 0.018)


def red_line(p, line, drop=0.40, thick=0.17, y=F):
    """Marks the way in the street."""
''')
sub('''        red_line(p, piece(GROUND, 9, 41)); red_line(p, piece(GROUND, 41, 52))
''', '''    water_line("water along the hall", piece(GROUND, 9.05, 40.95), piece(GROUND, 41.05, 51.95))
''')
sub('''        red_line(p, piece(TUNNEL, 11, 56.9))
''', '''    water_line("water along the tunnel", piece(TUNNEL, 11, 56.9))
''')
sub('''        red_line(p, piece(TOP, 15.1, 52))
''', '''    water_line("water along the bridge", piece(TOP, 15.1, 51.95))
''')
sub('''    with S.part("red marks on the rocks") as p:
        red_line(p, piece(GROUND, 52, 55)); red_line(p, [(55.15, 2), (60.9, 2)]); red_line(p, [(61.15, 5), (62.4, 5)])
''', '''    water_line("water along the rocks", piece(GROUND, 52.05, 54.95), [(55.15, 2), (60.9, 2)], [(61.15, 5), (63.0, 5)])
''')
sub('''        red_line(p, piece(TOP, 52.1, 64.9), 0.13, 0.13)
''', '')

# ---------------------------------------------------------------- 3. the lift: its floor is no wider than its shaft
sub('''    x, y, z, r = 13.0, 0.75, 8.0, 2.06
''', '''    x, y, z, r = 13.0, 0.75, 8.0, 2.06                                     # r: the rails of the shaft go by it
    c = 1.90                                                               # and the cabin. It has to stay inside columns 11 to 15: only there it feels her
''')
a, b = s.index('    with S.part("lift", lift=0) as p:'), s.index('    with S.part("shaft of the lift") as p:')
part = s[a:b]
for q, w, n in (('circle(x, y, r, 36)', 'circle(x, y, c, 36)', 1), ('[(r, z + 4.30), (r + 0.05, z + 4.34), (r + 0.05, z + 4.56), (r * 0.8, z + 4.78)', '[(c, z + 4.30), (c + 0.05, z + 4.34), (c + 0.05, z + 4.56), (c * 0.8, z + 4.78)', 1), ('around(a, r - 0.08)', 'around(a, c - 0.08)', 2)):
    assert part.count(q) == n, (part.count(q), q); part = part.replace(q, w)
s = s[:a] + part + s[b:]

# ---------------------------------------------------------------- 2. the grating
sub('''    with S.part("lamp of the footbridge") as p:
        lamp_post(p, 59.0, 2.35, at(TOP, 59.0), 4.6, 1)
    with S.part("lamp of the footbridge, light", sun=0, floor=1, line=0) as p:
        lit_floor(p, 60.0, 0.4, 0, 2.4, 1.7, line=line)
    with S.part("lamp of the footbridge, light in the air", sun=0, line=0) as p:
''', '''    for when in (1, 2):                                                    # on the way back it is almost out: there the light has to come from the grating
        with S.part(f"lamp of the footbridge {when}", when=when) as p:
            lamp_post(p, 59.0, 2.35, at(TOP, 59.0), 4.6, 1, glass="lamp" if when == 1 else "warm_dark")
    with S.part("lamp of the footbridge, light", sun=0, floor=1, line=0, when=1) as p:
        lit_floor(p, 60.0, 0.4, 0, 2.4, 1.7, line=line)
    with S.part("lamp of the footbridge, light in the air", sun=0, line=0, when=1) as p:
''')
a, b = s.index('    with S.part("grating of the cylinder", floor=2) as p:'), s.index('def bench_(p, a, b, y, z):')
s = s[:a] + '''    grating()


def grating():
    """The lid of the empty tank. On the way up one runs over it. On the way back one drops through it: there its hatch stands open.
    What shines through the bars are the two floodlights in the sand below, and the rain falls through it."""
    z, n = 16.0, 19
    a, b, c = 66.28, 68.72, 0.50                                           # the hatch, behind the line on which she runs: from, to, and its front edge
    for when in (1, 2):
        open_ = when == 2
        with S.part(f"grating of the cylinder {when}", floor=2, when=when) as p:
            for y in (F + 0.02, 1.9):
                p.box(65, 70, y, y + 0.22, z - 0.30, z - RIM, "deck")
            p.box(65, 70, F, F + 0.24, z - RIM, z, "deck_lip"); p.box(65, 70, 1.88, 2.12, z - RIM, z, "deck")
            for i in range(n):
                u = 65.06 + 4.88 * i / (n - 1)
                p.box(u - 0.045, u + 0.045, F + 0.24, c if open_ and a < u < b else 1.88, z - RIM, z, "deck", skip="fk", bottom="aquarium_top")
            p.box(65, 70, -0.64, -0.56, z - 0.2, z - 0.02, "deck_low", skip="t")
            for u, v in ((65, a), (b, 70)) if open_ else ((65, 70),):
                p.box(u, v, 0.56, 0.64, z - 0.2, z - 0.02, "deck_low", skip="t")
            for u in (a, b):
                p.box(u - 0.05, u + 0.05, c, 1.88, z - RIM, z + 0.015, "hall_gold")
            p.box(a - 0.05, b + 0.05, c - 0.05, c + 0.05, z - RIM, z + 0.015, "hall_gold")
        with S.part(f"light under the grating {when}", sun=0, cast=0, line=0, floor=2, when=when) as p:
            flat = lambda x0, x1, y0, h, mat: p.poly([(x0, y0, h), (x1, y0, h), (x1, 1.88, h), (x0, 1.88, h)], mat)
            flat(65.0, 70.0, F + 0.24, z - 0.18, "aquarium_mid" if open_ else "aquarium_far"); flat(65.7, 69.3, F + 0.24, z - 0.17, "aquarium_top" if open_ else "aquarium_mid")
            if open_:
                flat(a, b, c, z - 0.16, "aquarium_spot")
        with S.part(f"light through the grating {when}", sun=0, line=0, when=when) as p:      # it fans out, as it comes from below
            fan = lambda u, h: (67.5 + (u - 67.5) * (1 + h / 12.0), z + h)
            for u, v, h in ((65.15, 65.42, 1.9), (65.69, 66.20, 3.2), (66.36, 67.10, 4.6), (67.34, 67.66, 3.5), (67.88, 68.64, 5.0), (68.90, 69.30, 2.9), (69.50, 69.84, 2.0)):
                for share, mat in ((1.0, "aquarium_ray"), (0.52, "aquarium_ray"), (0.24, "aquarium_glow"), (0.30, "hall_sun")) if open_ else ((0.45, "aquarium_ray"),):
                    e = h * share
                    p.mark([fan(u, 0.0), fan(v, 0.0), fan(v, e), fan(u, 0.86 * e)], 1.35 - 0.02 * share, mat)
    with S.part("open hatch of the grating", when=2) as p:                 # it leans back a little, two chains hold it
        lean = lambda h: 1.95 + 0.20 * h

        def bar(u, v, h, k, mat, deep=0.08):
            p.extrude([(lean(h), z + h), (lean(h) + deep, z + h), (lean(k) + deep, z + k), (lean(k), z + k)], "yz", u, v, mat)
        for u in (a, b - 0.13):
            bar(u, u + 0.13, 0.02, 1.52, "hall_cab")
        for h in (0.02, 1.39):
            bar(a + 0.13, b - 0.13, h, h + 0.13, "hall_cab")
        for i in range(1, 9):
            u = a + 0.13 + (b - a - 0.26) * i / 9
            bar(u - 0.035, u + 0.035, 0.15, 1.39, "hall_gold", 0.06)
        for u in (a, b):
            p.wire([(u, lean(1.4), z + 1.4), (u + (0.16 if u < 67 else -0.16), 1.3, z + 0.55), (u, 0.62, z + 0.02)], 0.9)
    for y in (0.85, 1.5):                                                  # what the rain leaves on the bars falls down into the tank, in drops and thin strings
        S.says["edges"].append([[65.15, y, z - 0.32], [69.85, y, z - 0.32]])


''' + s[b:]
sub('''def lamp_post(p, x, y, z, h, s=1, mat="deck"):
''', '''def lamp_post(p, x, y, z, h, s=1, mat="deck", glass="lamp"):
''')
sub('''y - 0.14, y + 0.14, z + h - 0.13, z + h - 0.05, "lamp")
''', '''y - 0.14, y + 0.14, z + h - 0.13, z + h - 0.05, glass)
''')
# the sign: lit, larger, and at the very edge
a, b = s.index('    with S.part("sign at the empty tank", when=2) as p:'), s.index('    # the way out, for those who come down')
s = s[:a] + '''    with S.part("sign at the empty tank", when=2) as p:                    # lit, and right at the edge of the grating
        x, y, z, r = 70.85, 2.3, 18.85, 1.32
        p.box(x - 0.08, x + 0.08, y + 0.16, y + 0.30, 16, z, "deck"); p.box(x - 0.24, x + 0.24, y + 0.04, y + 0.42, 16, 16.14, "deck")
        p.cyl((x, y + 0.03, z), (x, y + 0.16, z), r + 0.07, "frame", 40); p.cyl((x, y, z), (x, y + 0.04, z), r, "vend_glow", 40, cap="vend_glow"); ring(p, x, z, r - 0.14, 0.10, y, "vend_b", 40)
        turn_back(p, [(x - 0.60, z + 0.62), (x - 0.60, z - 0.28)], y, 0.20, "vend_b")
        diver(p, x + 0.22, z, y, "vend_b", 1.25)
''' + s[b:]
a, b = s.index('def diver(p, x, z, y, mat):'), s.index('def neighbours():')
s = s[:a] + '''def diver(p, x, z, y, mat, k=1.0):
    """Somebody who dives in, head first. k: how large."""
    q = lambda *pts: [(x + a * k, z + b * k) for a, b in pts]
    p.mark(circle(x + 0.02 * k, z - 0.46 * k, 0.13 * k, 16), y, mat)
    p.mark(q((-0.12, -0.28), (0.14, -0.28), (0.22, 0.12), (0.02, 0.12)), y, mat)
    for pts, w in ((((0.12, 0.08), (0.20, 0.40), (0.38, 0.62)), 0.13), (((0.08, 0.08), (0.36, 0.26), (0.30, 0.55)), 0.11), (((-0.04, -0.26), (-0.16, -0.48), (-0.08, -0.70)), 0.09), (((0.10, -0.26), (0.20, -0.48), (0.10, -0.70)), 0.09)):
        stroke(p, q(*pts), w * k, y, mat)


''' + s[b:]

# ---------------------------------------------------------------- 2 and 4. the empty tank: its lid seen from below, lit
sub('''    with S.part("glass of the empty tank", sun=0, line=0) as p:
''', '''    with S.part("cover of the empty tank", cast=0) as p:                   # behind the grating one walks on, the bars go on as far as the ring. From the sand one sees them against the sky
        for i in range(14):
            u = 64.77 + 0.42 * i
            v = y + math.sqrt(max(0.0, 3.2 ** 2 - (u - x) ** 2))
            if v > 2.5:
                p.box(u - 0.05, u + 0.05, 2.12, v, 15.60, 15.74, "deck", skip="fk", bottom="aquarium_top")
    with S.part("floodlights in the empty tank", sun=0) as p:              # they were meant for the coral, and nobody has put them out
        for u, v in ((65.85, 1.95), (69.30, 1.75)):
            p.box(u - 0.30, u + 0.30, v, v + 0.36, 5.0, 5.20, "frame", top="aquarium_spot", front="hall_dark"); p.box(u - 0.36, u + 0.36, v - 0.05, v + 0.41, 5.0, 5.06, "frame")
    with S.part("floodlights in the empty tank, light in the air", sun=0, line=0) as p:
        for q, v, u, r_ in (((65.55, 66.15, 68.30, 64.45), 2.15, 65.85, 1.35), ((69.00, 69.60, 70.00, 66.70), 1.95, 69.30, 1.15)):
            p.mark([(q[0], 5.2), (q[1], 5.2), (q[2], 15.6), (q[3], 15.6)], v, "aquarium_ray")
            p.mark([(min(u + r_ * math.cos(math.pi * i / 20), 69.98), 5.02 + r_ * math.sin(math.pi * i / 20)) for i in range(21)], v - 0.03, "aquarium_ray")
    with S.part("floodlights in the empty tank, light on the sand", sun=0, floor=1, line=0) as p:
        lit_floor(p, 65.9, 1.3, 5.012, 1.7, 1.2, mat="aquarium_ray"); lit_floor(p, 68.6, 1.1, 5.016, 1.38, 1.1, mat="aquarium_ray")
    with S.part("light that fills the empty tank", sun=0, line=0, when=2) as p:       # on the way back she comes down into it
        p.mark(rect(64.35, 69.98, 5.02, 15.6), 4.9, "aquarium_glow")
    with S.part("light on the sand, where she lands", sun=0, floor=1, line=0, when=2) as p:
        lit_floor(p, 67.4, 0.2, 5.020, 2.3, 1.5, mat="aquarium_ray")
    with S.part("sun through the bars, on the sand", sun=0, floor=1, line=0) as p:
        for i in range(9):
            u = 64.7 + 0.52 * i
            p.poly([(u, -1.25, 5.024), (u + 0.24, -1.25, 5.024), (u + 0.59, 2.2, 5.024), (u + 0.35, 2.2, 5.024)], "hall_sun")
    with S.part("broken rim of the empty tank") as p:                      # the foot of the thick glass, behind the way: one runs past its end
        for q, y0, y1, w in (([(64.0, 5), (65.0, 5), (65.0, 5.38), (64.86, 5.30), (64.66, 5.92), (64.50, 5.55), (64.30, 5.70), (64.12, 6.25), (64.0, 6.05)], 0.75, 1.25, [(64.60, 5.05), (64.72, 5.05), (64.70, 5.62), (64.62, 5.70)]),
                             ([(64.0, 5), (65.0, 5), (65.0, 6.25), (64.80, 6.95), (64.62, 6.35), (64.40, 6.60), (64.22, 7.50), (64.0, 7.20)], 1.55, 2.0, [(64.70, 5.4), (64.86, 5.4), (64.84, 6.60), (64.76, 6.62)])):
            p.extrude(q, "xz", y0, y1, "lab_win"); p.mark(w, y0, "lab_win_light", 0.01)
    with S.part("glass of the empty tank", sun=0, line=0) as p:
''')
sub('''    with S.part("lamp in the empty tank", when=2) as p:                   # so that nobody jumps into a black hole
        p.box(66.6, 68.4, 1.86, 2.0, 15.5, 15.66, "frame", bottom="lamp"); p.box(67.2, 67.8, 2.6, 2.9, 5.1, 5.5, "hall_cab", front="lamp")
    with S.part("lamp in the empty tank, light", when=2, sun=0, line=0) as p:
        shine(p, 67.5, 2.3, 15.5, 5.0, 1.6, 5.2); lit_floor(p, 67.5, 0.8, 5.0, 2.3, 1.9)
''', '''    turning_point()


def turning_point():
    """Where the way up turns round: a lit plate under a small roof with a lamp in it, on the edge of the rock before the empty tank.
    On the way back the same plate shows the way out."""
    x, y, z = 62.75, 3.6, 5.0
    with S.part("lamp on the rock") as p:
        p.box(x - 0.20, x + 0.20, y + 0.14, y + 0.54, z, z + 0.42, "stone"); p.tube([(x, y + 0.34, z + 0.4), (x, y + 0.34, z + 4.2)], 0.075, "deck", 8)
        p.box(x - 1.55, x + 1.55, y - 0.30, y + 0.50, z + 4.18, z + 4.32, "hall_teal"); p.box(x - 1.40, x + 1.40, y - 0.20, y + 0.40, z + 4.09, z + 4.18, "lamp")
    with S.part("lamp on the rock, light", sun=0, floor=1, line=0) as p:
        lit_floor(p, 62.5, 1.1, z, 1.42, 1.75)
    with S.part("lamp on the rock, light in the air", sun=0, line=0) as p:
        shine(p, x, y + 0.45, z + 4.09, z, 2.7, 3.3)
    board_of_signs("sign on the rock", x - 1.45, x + 1.45, 7.50, 8.55, y, (("2F", 63.42, 7.72, 0.62), ((62.66, 8.03), (61.98, 8.03))), (("EXIT", 63.28, 7.77, 0.52), ((62.42, 8.03), (62.0, 8.03))),
                   mat="vend_glow", ink="vend_b", hang=z + 4.09)
''')

# ---------------------------------------------------------------- 5. the first sign: on, then up. And no arrow runs over the line round its plate any more
sub('''board_of_signs("sign in the hall", 17.5, 20.3, 3.32, 4.28, 7.9, (("2F", 18.3, 3.52, 0.56), ((18.95, 3.8), (19.65, 3.8))), (("EXIT", 19.25, 3.52, 0.56), ((18.35, 3.8), (17.95, 3.8))))''',
    '''board_of_signs("sign in the hall", 17.5, 20.3, 3.22, 4.32, 7.9, (("2F", 18.26, 3.49, 0.56), ((18.86, 3.44), (19.62, 3.44), (19.62, 3.68))), (("EXIT", 19.36, 3.52, 0.50), ((18.56, 3.77), (18.14, 3.77))))''')
sub('''((39.1, 4.17), (39.95, 4.17))), (("EXIT", 39.6, 3.92, 0.5), ((38.7, 4.17), (38.15, 4.17)))''', '''((39.1, 4.17), (39.86, 4.17))), (("EXIT", 39.64, 3.92, 0.5), ((38.86, 4.17), (38.34, 4.17)))''')
sub('''((50.55, 4.08), (51.2, 4.55))), (("EXIT", 50.95, 4.10, 0.5), ((50.15, 4.35), (49.75, 4.35)))''', '''((50.52, 4.04), (51.08, 4.41))), (("EXIT", 51.0, 4.12, 0.46), ((50.32, 4.35), (49.98, 4.35)))''')
sub('''((16.9, 13.6), (16.2, 13.6), (16.2, 14.0))), (("1F", 16.4, 13.56, 0.58), ((17.0, 13.85), (17.75, 13.85)))''', '''((16.95, 13.58), (16.2, 13.58), (16.2, 13.73))), (("1F", 16.4, 13.56, 0.58), ((17.0, 13.85), (17.66, 13.85)))''')
sub('''((17.2, 21.25), (16.5, 21.25), (16.5, 20.98))''', '''((17.25, 21.28), (16.5, 21.28), (16.5, 21.12))''')
open(f, 'w').write(s)

g = f.replace('aquarium.py', 'parts.py')
t = open(g).read()
a = '''    "U": (((.08, .95), (.08, .30)) + _bow(.36, .30, .28, .25, 180, 360) + ((.64, .95),),),
'''
assert t.count(a) == 1
open(g, 'w').write(t.replace(a, '''    "U": (((.08, .95),) + _bow(.36, .30, .28, .25, 180, 360) + ((.64, .95),),),
'''))
