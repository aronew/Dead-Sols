import sys; sys.path.insert(0,'pics')
from ed import Ed
e=Ed('pics/part1.py'); rep=e.rep
rep('p.extrude([[(-1.3, LOW), (CY, LOW), (CY, DRUM), (4.6, DRUM), (4.6, 0.9), (-1.3, 0.9)]','p.extrude([[(4.4, LOW), (CY, LOW), (CY, DRUM), (4.4, DRUM)]')
rep('with S.part(name, when=when) as p:\n        p.box(x - w / 2, x + w / 2, y, y + 0.16','with S.part(name, when=when, sun=0) as p:\n        p.box(x - w / 2, x + w / 2, y, y + 0.16')
rep('with S.part(f"{name}, arrow {when}", when=when)','with S.part(f"{name}, arrow {when}", when=when, sun=0)'); rep('with S.part(f"{name}, what {when}", when=when, reads=1)','with S.part(f"{name}, what {when}", when=when, reads=1, sun=0)'); rep('with S.part(f"{name}, runner {when}", when=when)','with S.part(f"{name}, runner {when}", when=when, sun=0)')
e.save()
e=Ed('pics/part2.py'); rep=e.rep
rep('''            for y in (-0.55, 2.05):
                p.box(x - 0.24''','''            for y in (-0.55, 2.05):
                if x == 58.0 and y < 0:
                    continue
                p.box(x - 0.24''')
e.save()
