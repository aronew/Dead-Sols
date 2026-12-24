"""The ground of the palm house. REPO=/…/sw/palmhouse python3 plan.py    Heights in cells, 0 = the park path at the left door."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'bin'))
from grid import Grid, save

W, UP, DOWN, LOW = 72, 24, 9, -9
g = Grid(W, UP, DOWN)

# ---- the ground: park path, stone plinth, jungle, pond
g.fill(0, 7, LOW, 0)
g.ramp(7, 11, 0, 1, LOW)                      # up to the plinth the house stands on
g.fill(11, 29, LOW, 1)
g.fill(20, 22, LOW, 2); g.fill(22, 24, LOW, 3)  # a root of the fig lies across the path: two hops up, one down
g.ramp(29, 37, 1, -1, LOW)                    # down to the pond
g.fill(37, 49, LOW, -1)                       # the pond, ankle-deep; free water from 40 to 46, where the leap ends
for x in (38, 46):
    g.fill(x, x + 2, LOW, 0)                  # stepping stones
# ---- first way up: the artificial rocks beside the waterfall
g.fill(49, 52, LOW, 1); g.fill(52, 57, LOW, 3); g.fill(57, 63, LOW, 5)
g.fill(63, W, LOW, 13)                        # the hill the house leans against
# ---- the canopy walk, the deck round the trunk, and the great bough that goes on from it
g.fill(46, 54, 6, 7)                          # steel walk, hung on rods. The planks between it and the tree have come off
g.fill(31, 41, 6, 7)                          # the ring deck round the trunk
for i in range(3):                            # the bough: 1:4, up to the left, two cells thick
    a, b, top = 27 - 4 * i, 31 - 4 * i, 8 + i
    for x in range(a, b): g.g[g.row(top)][x] = '<'
    g.fill(a, b, top - 2, top - 1)
g.fill(16, 19, 8, 11)                         # its fork, flat: here the tree itself turns the way round
g.fill(15, 16, 8, UP)                         # a limb of the fig that stands upright and goes up to the roof
# ---- the top gallery: an arch along the ribs, over the crown
g.ramp(22, 30, 14, 16, None)
g.fill(22, 26, 13, 14); g.fill(26, 30, 14, 15)
g.fill(30, 46, 15, 16)
g.fill(51, 54, 14, 15)                        # beyond the piece that fell
g.ramp(54, 58, 15, 14, None)
g.fill(54, 58, 13, 14)
g.fill(58, W, 13, 14)                         # footbridge over the lean-to roof, then the street on the hill
# ---- the west wall of the house, over the door
g.fill(11, 12, 5, UP)
g.fill(58, 59, 18, UP)                        # and the east wall over the broken pane
# ---- things one can stand on beside the way
g.boards(14, 18, 4)                           # glass plant case
g.boards(33, 38, 19)                          # the glazier's cradle under the dome

R = lambda h: UP - h
who = lambda x, h, *w: {"x": x, "y": R(h), "who": list(w)}
save('palmhouse', g, ground=UP, left=R(0), right=R(14), folded=True, cam_top=-3, cam_bottom=R(-1) + 3.9,
     dry=[[12, 46, 4, 32], [51, 57, 4, 32], [57, 63, 13, 32]],
     spots=[who(16, 1, "tech", "riot"), who(16.4, 4, "archer", "tech"), who(28.4, 1, "press", "riot"),
            who(35.4, 7, "press", "riot", "tech"),
            who(34, 16, "riot", "tech"), who(39, 16, "press", "riot"), who(35.5, 19, "archer", "wire"),
            who(60.5, 14, "riot", "tech"), who(65, 14, "press", "riot"),
            who(20.5, 6, "drone"), who(28, 20.5, "drone"), who(62, 19.5, "drone")],
     birds=[[3.2, R(0), 5], [15.4, R(4), 3], [18.0, R(1), 3], [27.0, R(1), 4], [39.0, R(0), 3], [60.8, R(5), 4], [50.0, R(7), 4],
            [33.0, R(7), 3], [17.4, R(11), 3], [32.6, R(16), 5], [35.5, R(19), 3], [52.5, R(15), 4], [62.0, R(14), 6], [67.5, R(14), 5]],
     leaves=[[38, R(17.5), 12, 6], [36, R(10), 10, 5]])
