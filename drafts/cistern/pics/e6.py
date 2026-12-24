import sys; sys.path.insert(0,'pics')
from ed import Ed
e=Ed('pics/part2.py'); rep=e.rep
rep('fall = lambda t0, t1, y, k=0.0: [(18.4 + 7.4 * t0 - k, WATER), (18.4 + 7.4 * t1 - k, WATER), (21.2 + 3.7 * t1, 7.4), (21.2 + 3.7 * t0, 7.4)]','top = DRUM + 0.68\n    fall = lambda t0, t1: [(18.4 + 7.4 * t0, WATER), (18.4 + 7.4 * t1, WATER), (21.5 + 3.3 * t1, top), (21.5 + 3.3 * t0, top)]')
rep('clear(p, fall(0, 1, 8.6), 8.6, "cistern_beam")\n        clear(p, fall(0.16, 0.86, 4.2), 4.2, "cistern_beam")','clear(p, fall(0, 1), 6.17, "cistern_beam")\n        clear(p, fall(0.16, 0.86), 3.9, "cistern_beam")')
rep('p.mark(fall(a, b, 8.3), 8.3, "cistern_beam")','p.mark(fall(a, b), 6.1, "cistern_beam")')
rep('IX, IY = 22.3, 5.7','IX, IY = 22.3, 5.0')
rep('heap_(p, x, y, 8.6, 5.0, LOW','heap_(p, x, y, 8.6, 4.4, LOW')
rep('            on_pillar(p, x, y, 1.535, -205, 25, flat(-13.55), flat(-11.4), "cistern_algae", 18)\n',''); rep('flat(-10.6), flat(-10.25), "hall_line", 18)','flat(-8.35), flat(-8.0), "hall_line", 18)')
rep('glow(t, 5.4)','glow(t, 4.9)'); rep('glow(1 - t, 4.6)','glow(1 - t, 4.4)')
rep('''                        p.mark(rect(x0 + 0.5 + 1.7 * i, x0 + 1.3 + 1.7 * i, z, z + 1.0), y + 2, "tower_win")''','''                        p.mark(rect(x0 + 0.5 + 1.7 * i, x0 + 1.3 + 1.7 * i, z, z + 1.0), y + 2, "far_eve_" + R.choice("abcdef") if R.random() < 0.5 else "tower_win")''')
e.save()
