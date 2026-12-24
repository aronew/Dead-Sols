"""e5.py : lines that still showed through the painted ends of the tank"""
T = 'art/blender/aquarium.py'; s = open(T).read()
def sub(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:90]); s = s.replace(a, b)
sub('with S.part("walls over the mouths", sun=0) as p:', 'with S.part("walls over the mouths", sun=0, line=0) as p:')
sub('''    with S.part("end of the tank, left") as p:
''', '''    with S.part("end of the tank, left", line=0) as p:                    # no lines of its own: they would show in the water. Two are drawn by hand
''')
sub('    upper_hall()\n', '''    with S.part("edges of the end of the tank, left") as p:
        p.wire([(LEFT, 6.99, WATER + 0.1), (LEFT, 6.99, 24.2), (LEFT, FAR, 24.2)], 1.0); p.wire([(LEFT - 0.6, 7.0, 24.2), (LEFT, 6.99, 24.2)], 1.0); p.wire([(LEFT + 0.01, 7.0, WATER), (LEFT + 0.01, FAR, WATER)], 0.6)
    upper_hall()
''')
sub('p.box(LEFT - 0.6, LEFT - 0.25, PANE + 0.6, 8.1, -2, 7.0, "hall_wall", skip="frtk")', 'p.poly([(LEFT - 0.6, 8.1, -2), (LEFT - 0.6, PANE + 0.6, -2), (LEFT - 0.6, PANE + 0.6, 7.0), (LEFT - 0.6, 8.1, 7.0)], "hall_wall")')
sub('p.box(x0, x1, FAR, FAR + 0.5, WATER - 1, 18.3, "hall_wall")', 'p.box(x0, x1, FAR, FAR + 0.5, WATER, 18.3, "hall_wall")')
sub('"aquarium_spot" if i % 3 else "aquarium_mid")', '"aquarium_spot" if i % 3 or y > 7 else "aquarium_mid")')
open(T, 'w').write(s)
