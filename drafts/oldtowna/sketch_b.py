"""Sketch B, not chosen: the street ends at an old bath house. In, up its boiler hoist, back left over the drying roofs, up the chimney gallery to the railway, right, and down through the glass roof into the bath."""
import json, os, sys
sys.path.insert(0, '../bin')
from grid import Grid
W, UP, DOWN = 82, 22, 10
g = Grid(W, UP, DOWN)
g.fill(0, 34, -DOWN, 0); g.fill(33, 35, 4, 15)                    # street, front wall of the bath house, door 4 high
g.ramp(34, 37, 0, 1, -DOWN); g.fill(37, 48, -DOWN, 1)             # changing room
g.ramp(48, 54, 1, -1, -DOWN); g.fill(54, 66, -DOWN, -1)           # the bath, drained to the ankles
g.fill(66, 70, -DOWN, 1); g.fill(70, W, -DOWN, 1)                 # boiler room, coal hoist at 70-74
g.fill(35, 52, 7, 8); g.fill(64, 70, 7, 8)                        # first floor
g.boards(52, 64, 8)
g.fill(26, 33, 7, 8); g.fill(33, 35, 4, 8)
g.fill(26, 28, 8, 11); g.fill(29, 56, 14, 15); g.fill(62, W, 14, 15)
g.fill(76, W, 5, 15)
json.dump(dict(name='sketch_b', place='sketch_b', ground=UP, left=UP, right=UP - 15, folded=True, lifts=[[70, 74, UP - 8, UP - 1]], grid=g.text()), open('pics/sketch_b.json', 'w'))
for i, r in enumerate(g.text()): print('%3d %s' % (UP - i, r))
