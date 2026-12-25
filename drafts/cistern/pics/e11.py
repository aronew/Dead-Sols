"""e11.py : NOT YET APPLIED (24 Dec, 21:40: a player was walking through this copy). For the next build: python3 pics/e11.py, then ONE= T=3 pics/b.sh
Arrows of the signs stay inside their frames, and U and 3 are drawn clean. D: the folder of part1.py and part2.py."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from ed import Ed
D = sys.argv[1] if len(sys.argv) > 1 else HERE
a = Ed(D + '/part1.py')
a.cut('''def arrow_on(p, way, y, w, mat):''', '''def sign(name,''', '''WAY = {"right": (1, 0), "left": (-1, 0), "up": (0, 1), "down": (0, -1)}
LATIN["U"] = (((.08, .95),) + _bow(.36, .30, .28, .25, 180, 360) + ((.64, .95),),)       # the kit's U has one point twice, which bends its left leg
LATIN["3"] = (_bow(.33, .71, .27, .24, 150, -90), _bow(.34, .27, .31, .23, 90, -150))    # and its 3 is folded in the middle


def arrow_in(p, way, x, z, long, y, mat):
    """An arrow with its middle at x, z, so long from its end to its tip."""
    c, s = WAY[way]
    put = lambda u, v: (x + long * (c * u - s * v), z + long * (s * u + c * v))
    stroke(p, [put(-0.5, 0), put(0.10, 0)], 0.15 * long, y, mat); p.mark([put(0.08, 0.29), put(0.5, 0), put(0.08, -0.29)][::-1], y, mat)


''')
a.cut('''        q = WAYS[way]
''', '''        v = x - s * w''', '''        flat = way in ("left", "right")
        long = (0.62 if text == "OUT" and w < 2.5 else 0.34 * w) if flat else 0.70 * h
        u = x + s * (w / 2 - 0.22 - long / 2 if flat else 0.25 * w)
        with S.part(f"{name}, arrow {when}", when=when, sun=0) as p:
            arrow_in(p, way, u, m, long, y, ink)
''')
a.rep('''k = h * (0.66 if text != "OUT" else 0.52)''', '''k = h * (0.66 if text != "OUT" else 0.49)''')
a.rep('''from parts import boards, crate,''', '''from parts import LATIN, _bow, boards, crate,''')
a.save()
