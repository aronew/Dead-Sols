"""e6.py : the last lines that showed through the painted ends and through the surface"""
T = 'art/blender/aquarium.py'; s = open(T).read()
def sub(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:90]); s = s.replace(a, b)
sub('for a, b, low in ((LEFT - 0.6, LEFT - 0.25, 7.0), (RIGHT + 0.25, 50, 6.0)):', 'for a, b, low in ((LEFT - 0.6, LEFT, 7.0), (RIGHT, 50, 6.0)):')
sub('p.box(9, 21.0, BACK, 7.0, 7, 8, "hall_floor", skip="fkl")', 'p.box(9, LEFT - 0.25, BACK, 7.0, 7, 8, "hall_floor", skip="fkl")')
sub('p.box(9, LEFT, BACK, 8.0, 6.86, 7.0, "hall_dark")', 'p.box(9, LEFT - 0.3, BACK, 8.0, 6.86, 7.0, "hall_dark")')
sub('p.extrude([rect(9, LEFT, 7.9, 24.2)] + [arched(*w) for w in win], "xz", y, y + 0.4, "hall_wall")', 'q = LEFT - 0.25\n        p.extrude([[(9, 7.9), (q, 7.9), (q, WATER - 0.1), (LEFT, WATER - 0.1), (LEFT, 24.2), (9, 24.2)]] + [arched(*w) for w in win], "xz", y, y + 0.4, "hall_wall")')
# the pale wall at the right end: without lines of its own, its edge is drawn by hand as far as the glass stands on it
sub('''    with S.part("end of the tank, right") as p:
        z1 = 15.0
        p.extrude([rect(RIGHT, 52, -1.2, z1), circle(50.5, 2.3, 0.95, 28)], "xz", PANE, PANE + 0.5, "hall_wall")
''', '''    with S.part("end of the tank, right", line=0) as p:
        z1 = 15.0
        p.extrude([rect(RIGHT, 52, -1.2, z1), circle(50.5, 2.3, 0.95, 28)], "xz", PANE, PANE + 0.5, "hall_wall")
    with S.part("side of the tank house") as p:
        p.wire([(RIGHT, PANE - 0.01, -1.0), (RIGHT, PANE - 0.01, 5.0)], 1.0)
''')
sub('p.wire([(LEFT + 0.01, 7.0, WATER), (LEFT + 0.01, FAR, WATER)], 0.6)', 'p.wire([(LEFT + 0.01, 3.6, WATER - 0.03), (LEFT + 0.01, FAR, WATER - 0.03)], 0.6); p.wire([(RIGHT - 0.01, 3.6, WATER - 0.03), (RIGHT - 0.01, FAR, WATER - 0.03)], 0.6)')
a = s.index('    with S.part("a fin in the open water"'); b = s.index('def roof_lamps():')
s = s[:a] + '''    k, x, y, z, go = 1.0, 30.5, 8.0, WATER + 0.02, (6.5, 0.0, 34)
    fin = smooth([(x + a, z + b) for a, b in ((-0.9, 0.0), (-0.55, 0.85), (-0.35, 1.75), (-0.62, 2.0), (0.10, 1.9), (0.75, 1.0), (1.35, 0.0))], 4)
    with S.part("a fin in the open water", ride=go, line=0) as p:
        p.mark(fin, y, "aquarium_fish"); p.mark([(x - 1.7, z), (x - 0.9, z + 0.10), (x + 1.5, z + 0.12), (x + 2.2, z)], y - 0.1, "aquarium_spot")
    with S.part("a fin in the open water, its line", ride=go, line=0.9) as p:      # no line at its foot: from the tunnel it would show through the surface
        p.wire([(a, y - 0.02, b) for a, b in fin if b > z + 0.12], 0.9); p.mark([(x, z + 0.6), (x + 0.004, z + 0.6), (x, z + 0.604)], y, "aquarium_fish")


''' + s[b:]
open(T, 'w').write(s)
