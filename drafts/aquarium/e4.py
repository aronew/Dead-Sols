"""e4.py : the fourth round of small mends. Every piece of old text must occur exactly once."""
T = 'art/blender/aquarium.py'; s = open(T).read()
def sub(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:90]); s = s.replace(a, b)

# A. no edges directly behind the painted ends of the tank: they showed as lines in the water
sub('p.box(LEFT - 0.6, LEFT, PANE + 0.6, 8.1, -2, 7.0, "hall_wall")', 'p.box(LEFT - 0.6, LEFT - 0.25, PANE + 0.6, 8.1, -2, 7.0, "hall_wall", skip="frtk")')
sub('        p.box(LEFT - 0.6, LEFT, 7.0, FAR, 7.0, 24.2, "hall_wall")\n', '        p.box(LEFT - 0.6, LEFT - 0.25, 7.0, FAR, 7.0, WATER, "hall_wall", skip="frtk"); p.box(LEFT - 0.6, LEFT, 7.0, FAR, WATER, 24.2, "hall_wall", skip="b")\n')
sub('        for x in (LEFT - 0.6, RIGHT):\n            p.extrude([(-0.1, 13.0), (-0.1, 14.95)] + [(8.0, 14.95), (8.0, 7.0 if x < 30 else 6.0), (BACK, 7.0 if x < 30 else 6.0)] + arch[1:][: -1], "yz", x, x + 0.6 if x < 30 else 50, "hall_wall", side="hall_dark")',
    '        for a, b, low in ((LEFT - 0.6, LEFT - 0.25, 7.0), (RIGHT + 0.25, 50, 6.0)):\n            p.extrude([(-0.1, 13.0), (-0.1, 14.95), (8.0, 14.95), (8.0, low), (BACK, low)] + arch[1:][: -1], "yz", a, b, "hall_wall", side="hall_dark")')

# B, C. the ends of the tank: the pale band under the surface goes round the corner, and the rocks lean on them
a = s.index('def tank_ends():'); b = s.index('def foot_things():')
s = s[:a] + '''def tank_ends():
    """The two ends of the tank. The glass stands further to the front the higher one gets."""
    def fill(p, x, s, q, mat):
        for t in tessellate_polygon([[Vector((a, b, 0)) for a, b in q]]):
            a, b, c = (q[i] for i in t)
            up = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) > 0
            p.poly([(x, *v) for v in ((a, b, c) if up == (s > 0) else (c, b, a))], mat)
    low = BED - 0.4
    with S.part("ends of the tank", sun=0, cast=0, line=0) as p:
        for x, s in ((LEFT + 0.01, 1), (RIGHT - 0.01, -1)):
            h1, h2, h3 = (at(wave(LEFT, RIGHT, z, high, k=w), x) for z, high, w in ((1.6, 0.9, 0.4), (8.4, 1.1, 1.9), (14.2, 0.5, 3.0)))
            fill(p, x, s, [(PANE, low), (FAR, low), (FAR, h1), (PANE, h1)], "aquarium_deep")
            fill(p, x, s, [(PANE, h1), (FAR, h1), (FAR, h2), (2.98, h2), (3.2, 8.0), (BACK, 6.0), (BACK, 5.0), (PANE, 5.0)], "aquarium_far")
            fill(p, x, s, [(2.98, h2), (FAR, h2), (FAR, h3), (-0.1, h3), (-0.1, 13.0), (-0.1, 12.1), (1.2, 11.6), (2.25, 10.6), (2.7, 9.8)], "aquarium_mid")
            fill(p, x, s, [(-0.1, h3), (FAR, h3), (FAR, WATER), (3.6, WATER), (3.6, 14.9), (-0.1, 14.9)], "aquarium_top")
        for x, s, y, z, v, w in ((LEFT, 1, 8.4, 12.2, 20.4, 7.7), (RIGHT, -1, 8.8, 12.6, 20.5, 9.0)):       # the same rocks as in weeds(), where they lean on the end
            fill(p, x + 0.03 * s, s, [(v, low), (v, w), (v - 1.4, w - 0.4), (v - 2.6, w - 2.6), (v - 5.2, w - 3.7), (v - 6.4, w - 6.0), (v - 9.6, w - 7.4), (y + 0.02, w - 8.9), (y + 0.02, low)], "aquarium_deep")
            fill(p, x + 0.04 * s, s, [(y, low), (y, z), (y - 0.7, z - 0.8), (y - 0.9, z - 3.2), (y - 1.8, z - 4.3), (y - 2.0, z - 7.2), (y - 3.0, z - 9.0), (y - 3.3, z - 11.8), (y - 3.6, low)], "aquarium_weed")


''' + s[b:]
sub('import math', 'import math\nfrom mathutils import Vector\nfrom mathutils.geometry import tessellate_polygon') if s.count('import math') == 1 else None

# D. the glare on the tunnel looked like left over rectangles
a = s.index('    with S.part("glare on the tunnel"'); b = s.index('    with S.part("line of light in the tunnel"'); s = s[:a] + s[b:]

# E. what stands in the cove throws a shadow at its foot. One coral hung in the air
sub('    side_of_the_tank_house(); cylinder(); cove_lamps(); neighbours()\n', '''    with S.part("shadows in the cove", sun=0, floor=1, line=0) as p:
        for x, y, z, a, b in ((52.95, 5.42, -0.9, 0.42, 0.15), (59.35, 3.52, 2.0, 0.44, 0.17), (57.05, 4.02, 2.0, 0.38, 0.14), (60.3, 4.25, 2.0, 0.42, 0.24),
                              (65.3, 2.72, 5.012, 0.46, 0.20), (69.0, 2.32, 5.012, 0.52, 0.22), (69.7, 2.62, 5.012, 0.34, 0.16), (66.1, 3.3, 5.012, 0.36, 0.16), (66.6, 2.4, 5.012, 0.60, 0.54), (68.1, 2.8, 5.012, 0.44, 0.40)):
            p.poly([(x + a * math.cos(t), y + b * math.sin(t), z + 0.009) for t in (math.tau * i / 16 for i in range(16))], "hall_shade")
    side_of_the_tank_house(); cylinder(); cove_lamps(); neighbours()
''')
sub('coral(p, 66.1, 3.3, 5.3, 1.1, "bone", 0.5)', 'coral(p, 66.1, 3.3, 5.0, 1.3, "bone", 0.5)')

# F. signs: a pale line round every board, so that they stand out from the blue
sub('''        if hang:
            for x in (x0 + 0.25, x1 - 0.31):''', '''        c, d, e, f, w = x0 + 0.08, x1 - 0.08, z0 + 0.08, z1 - 0.08, 0.045
        for q in (rect(c, d, e, e + w), rect(c, d, f - w, f), rect(c, c + w, e + w, f - w), rect(d - w, d, e + w, f - w)):
            p.mark(q, y, ink, 0.012)
        if hang:
            for x in (x0 + 0.25, x1 - 0.31):''')
# the figure over the doors ran off its board
sub('((12.35, 3.6, 0.72, -1), ((12.1, 3.95), (11.65, 3.95)))', '((13.05, 3.6, 0.72, -1), ((12.6, 3.95), (12.0, 3.95)))')

# H. lamps over the bridge: something to look at by day, and a warm light at night
sub('def pump_deck():\n', '''def roof_lamps():
    y = 2.6
    with S.part("lamps under the glass roof", sun=0) as p:
        for x in (22.6, 28.6, 34.6):
            p.box(x - 0.03, x + 0.03, y - 0.03, y + 0.03, 21.9, 25.2, "frame", skip="tb"); p.box(x - 0.22, x + 0.22, y - 0.12, y + 0.12, 25.1, 25.25, "frame")
            p.lathe(x, y, [(0.62, 21.28), (0.62, 21.34), (0.46, 21.62), (0.16, 21.86), (0.10, 22.0)], "hall_teal", 22); p.cyl((x, y, 21.262), (x, y, 21.30), 0.50, "lamp", 20, cap="lamp")
    with S.part("lamps under the glass roof, light on the floor", sun=0, floor=1, line=0) as p:
        for x in (22.6, 28.6, 34.6):
            lit_floor(p, x, 0.45, 0, 2.0, 1.25, TOP)
    with S.part("lamps under the glass roof, light in the air", sun=0, line=0) as p:
        for x in (22.6, 28.6, 34.6):
            shine(p, x, y, 21.26, at(TOP, x) + 0.05, 1.0, 4.0)


def pump_deck():
''')
sub('    pump_deck(); footbridge(); terrace()\n', '    pump_deck(); roof_lamps(); footbridge(); terrace()\n')
open(T, 'w').write(s)
