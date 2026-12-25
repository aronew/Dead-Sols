"""The ground of harbourb: the magic lantern at the harbour. Heights, 0 = the deck of the owner's picture. python3 plan.py writes game/rooms/harbourb_01.json"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ['REPO'] = HERE
sys.path.insert(0, os.path.join(HERE, '..', 'bin'))
from grid import Grid, save

W, UP, DOWN = 85, 28, 9
g = Grid(W, UP, DOWN)
r = g.row

# 1 the deck (the owner's picture is x 0 to 23), a slope, the forecourt with the lift
g.fill(0, 23, -DOWN, 0)
g.ramp(23, 29, 0, 2, -DOWN)
g.fill(29, 38, -DOWN, 2)
# 2 the pylon: closes the deck, carries the bridge, the lift goes up at it
g.fill(38, 39, -DOWN, 19)
# 3 the high footbridge, up on to the lantern's roof, the roof falls to the right like the light inside
g.fill(39, 51, 18, 19)
g.ramp(51, 57, 19, 21, 18)
g.fill(57, 66, 19, 21)
g.ramp(66, 69, 21, 20, 18); g.ramp(69, 72, 20, 19, 17); g.ramp(72, 75, 19, 18, 16)
g.fill(75, 77, 16, 18)
# 4 the lantern inside: lamp room at 11, slope, lens hall at 9
g.fill(70, 81, 7, 11)
g.ramp(64, 70, 9, 11, 7)
g.fill(55, 64, 7, 9)
g.fill(77, 79, 11, 13); g.fill(79, 81, 11, 15)      # two lens crates under the hole in the roof
# 5 the chimney: right wall of all
g.fill(81, 85, 7, UP)
g.fill(83, 85, -2, 7)
# 6 the low quay, the moon bridge, the roof of the boat stop
g.fill(39, 85, -DOWN, -6)
g.ramp(57, 63, -6, -4, -DOWN); g.fill(63, 67, -DOWN, -4); g.ramp(67, 73, -4, -6, -DOWN)
g.boards(75, 80, -3)

if __name__ == '__main__':
    save('harbourb', g, place='harbourb', ground=UP, left=r(0), right=r(-6), folded=True, cam_top=-8, cam_bottom=r(-6) + 6,
         dry=[[55, 77, r(21), r(7)], [74, 81, r(26), r(7)], [55, 85, r(7), r(-7)]],
         lifts=[[34, 38, r(19), r(2)], [51, 55, r(9), r(-6)]],
         spots=[], birds=[])
