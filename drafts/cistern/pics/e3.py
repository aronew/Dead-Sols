import sys; sys.path.insert(0,'pics')
from ed import Ed
e=Ed('pics/part2.py'); rep=e.rep
e.cut('        q = slant(63.2, 2.6, PUMPS, -6)\n','        for x, a, b in ((66.05, 65, MX - 3.36)','')
rep('lit_floor(p, 65.6, 1.4, 0, 2.2, 1.8, OUT)','lit_floor(p, 64.6, 1.4, 0, 2.0, 1.8, OUT)'); rep('lit_floor(p, 77.8, 1.8, 0, 2.6, 1.8, OUT)','lit_floor(p, 77.7, 1.8, 0, 2.1, 1.8, OUT)')
rep('at(UPPER, min(x, 37.9)) - 1.3 if x < 38 else at(UPPER, 37.9) - 0.9, 1.7)','at(UPPER, min(x, 38)) - 0.93, 1.7)')
rep('p.wire([(x, HY - 0.3, -2.8), (x, HY - 0.3, LOW)], 0.7)','p.wire([(x, HY + 0.05, -2.8), (x, HY + 0.05, LOW)], 0.7)')
e.save()
e=Ed('pics/part1.py'); rep=e.rep
rep('lit_floor(p, 31.4, 1.0, 1, 2.6, 1.8, UPPER)','lit_floor(p, 31.4, 1.0, 1, 2.3, 1.8, UPPER)')
e.save()
