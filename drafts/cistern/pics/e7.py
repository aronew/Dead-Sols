import sys; sys.path.insert(0,'pics')
from ed import Ed
e=Ed('pics/part1.py'); e.rep('a[0] + d[0] * t / 4 - 0.2 * (t % 2) * 0, a[1]','a[0] + d[0] * t / 4, a[1]'); e.save()
e=Ed('pics/part2.py'); rep=e.rep
rep('        p.lathe(41.2, y - 0.02, [(0.0, 0)], "pipe", 6, caps=False) if False else None\n','')
rep('38.6 + 0.3 * i if False else 43.2 + 0.13 * i','43.2 + 0.13 * i')
rep('- 0.35 * 2.6 * math.sin(math.tau * i / 30) * -1','+ 0.91 * math.sin(math.tau * i / 30)')
rep('rect(x0, x1, z0, z1)] + [], "xz"','rect(x0, x1, z0, z1)], "xz"'); rep('(12.9, 4.3, 1.012)][::1]','(12.9, 4.3, 1.012)]')
rep('def beam():\n','def beam():\n')
rep('top = DRUM + 0.68\n    fall = lambda t0, t1: [(18.4 + 7.4 * t0, WATER), (18.4 + 7.4 * t1, WATER), (21.5 + 3.3 * t1, top), (21.5 + 3.3 * t0, top)]','fall = lambda t0, t1, top=DRUM + 0.68: [(18.4 + 7.4 * t0, WATER), (18.4 + 7.4 * t1, WATER), (21.5 + 3.3 * t1, top), (21.5 + 3.3 * t0, top)]')
rep('clear(p, fall(0.16, 0.86), 3.9, "cistern_beam")','clear(p, fall(0.16, 0.86, DRUM - 0.05), 3.9, "cistern_beam")')
e.save()
