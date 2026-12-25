"""e14.py : with the build for the neon arms (parts.py, function neon). The numbers on the shaft wall heavier, and the sign on the far side of the hole clear of the 1."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from ed import Ed
D = sys.argv[1] if len(sys.argv) > 1 else HERE
a, b = Ed(D + '/part1.py'), Ed(D + '/part2.py')
a.rep('''node(PLAIN)[1] - 0.18                            # a little before the wall, which bends away from the picture beside it''', '''node(PLAIN)[1] - 0.2                             # a little before the wall, which comes nearer on both sides of this piece''')
a.rep('''letters(p, text, [x], z, 3.2, y, "under_drip", 0.2)''', '''letters(p, text, [x], z, 3.4, y, "under_drip", 0.24)''')
b.rep('''sign("sign on the other side", 27.7, 2.2,''', '''sign("sign on the other side", 27.35, 2.2,''')
a.save(); b.save()
