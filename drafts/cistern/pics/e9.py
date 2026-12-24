import sys; sys.path.insert(0, 'pics')
from ed import Ed
a = Ed('pics/part1.py'); b = Ed('pics/part2.py')
b.cut('''    prof = [(1.95 * k, LOW),''', '''    a0, a1 = math.radians(-218)''', '''    prof = [(1.95 * k, LOW), (1.95 * k, -14.1), (1.5 * k, -13.6), (1.5 * k, -5.5), (1.64 * k, -5.5), (1.64 * k, -5.15), (2.05 * k, -4.5), (2.6 * k, -3.75), (3.4 * k, -2.85), (4.35 * k, DECK)]
    prof = [(min(a, head), b) for a, b in prof]                            # over the collar it opens so fast that all of it lies in the shade
    if not near:
        prof = [prof[i] for i in (0, 1, 2, 3, 6, 8, 9)]
''')
b.rep('''n=(44, 30, 12)[min(i, 2)], near=i < 2,''', '''n=20 if i < 2 else 12, near=i < 2,''')
a.rep('''        for k in range(0, N + 1):
            p.wire([(*node(k, 0.05), -7.4), (*node(k, 0.05), 0.4)], 0.45)''', '''        for k in range(0, N + 1):
            p.wire([(*node(k, 0.05), -7.4), (*node(k, 0.05), 0.4)], 0.45)
        for y in (2.2, 8.6):
            p.wire([(x0 + 0.03, y, -11.3), (x0 + 0.03, y, -7.95)], 0.45); p.wire([(x0 + 0.03, y, -7.3), (x0 + 0.03, y, 0.0)], 0.45)
        p.wire([(x0 + 0.03, F + 0.2, -11.4), (x0 + 0.03, CY, -11.4)], 0.45)''')
a.save(); b.save()
c = Ed('pics/colours.py')
c.rep('''"cistern_lit": {"rain": WALL,''', '''"cistern_lit": {"rain": ["#b9b696", "#838570", "#5f6456", "#1b1b17"],''')
c.save()
