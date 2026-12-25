"""e13.py : after the first pictures of the second pass. The corner over the pipe gets calm: one lamp, one sign, one clean cut."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from ed import Ed
D = sys.argv[1] if len(sys.argv) > 1 else HERE
a, b = Ed(D + '/part1.py'), Ed(D + '/part2.py')
a.rep('''STANDS = 11 ''', '''STANDS = 12 ''')
a.rep('''def broken_end(p, end, before, h, r):
''', '''def broken_end(p, end, before, h, r, long=1.0):
''')
a.rep('''for t in (0.2, 0.62, 0.85):
        x, y = q(t, 1.3)
        p.tube([(*q(t, 0), u - 0.35), (*q(t, 0.8), u - 0.4), (x''', '''for t in (0.2, 0.62, 0.85):
        x, y = q(t, 1.3 * long)
        p.tube([(*q(t, 0), u - 0.35), (*q(t, 0.8 * long), u - 0.4), (x''')
a.rep('''broken_end(p, way[0], way[1], h, random.Random(5))''', '''broken_end(p, way[0], way[1], h, random.Random(5), 0.7)''')
a.rep('''        lit_floor(p, 41.5, 0.55, MID + 2, 1.36, 1.5)
''', '''        lit_floor(p, 41.5, 0.55, MID + 2, 1.36, 1.5); lit_floor(p, 38.45, 0.9, MID, 1.4, 1.7)
''')
b.rep('''        for x, z in ((32.2, -3.2), (36.95, -3.7)):
            lamp(p, x, 2.7, z, at(UPPER, x) - 0.93, 1.7)
''', '''        lamp(p, 32.2, 2.7, -3.2, at(UPPER, 32.2) - 0.93, 1.7)
''')
b.rep('''lit_floor(p, 32.6, 0.9, MID, 2.0, 1.8); lit_floor(p, 37.3, 0.9, MID, 1.9, 1.8)''', '''lit_floor(p, 32.6, 0.9, MID, 2.0, 1.8)''')
b.rep('''z - RIM, z, "wood", bottom="wood_dark")
        for y in (front + 0.08, back - 0.3):
            p.box(x0 + 0.08, x1 - 0.08, y, y + 0.2, z - 0.42, z - RIM, "wood", bottom="wood_dark")''', '''z - RIM, z, "wood_dark", top="wood")
        for y in (front + 0.08, back - 0.3):
            p.box(x0 + 0.08, x1 - 0.08, y, y + 0.2, z - 0.42, z - RIM, "wood_dark")''')
b.rep('''back - 0.05, z - 0.34, z - RIM, "wood", bottom="wood_dark")''', '''back - 0.05, z - 0.34, z - RIM, "wood_dark")''')
a.rep('''        x, y = CX + 0.55, node(PLAIN)[1] - 0.05
''', '''        x, y = CX + 0.85, node(PLAIN)[1] - 0.18                            # a little before the wall, which bends away from the picture beside it
''')
a.rep('''letters(p, text, [x], z, 3.4, y, "cistern_wheel", 0.19)''', '''letters(p, text, [x], z, 3.2, y, "under_drip", 0.2)''')
a.save(); b.save()
