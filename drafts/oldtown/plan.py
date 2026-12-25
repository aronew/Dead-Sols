"""The ground of the old town, first place. x in cells from the left, heights in cells over the street. REPO=SW/oldtown python3 plan.py"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'bin')); os.environ.setdefault('REPO', HERE)
from grid import Grid, save

W, UP, DOWN = 91, 25, 10
STREET, LANE, ROOF, LOFT, ATTIC, BRICK, DECK, STOP, WAGON, ARM, CANAL, QUAY = 0, -1, 7, 9, 10, 12, 15, 17, 16, 18, -5, -3
g = Grid(W, UP, DOWN)

# ---- the street on the dam
g.fill(0, 25, -DOWN, STREET)                        # the owner's picture: level
g.ramp(25, 28, STREET, LANE, -DOWN)                 # down into the covered lane
g.fill(28, 44, -DOWN, LANE)
g.boards(34, 38, LANE + 3)                          # roof of the lantern maker's stall
g.ramp(44, 47, LANE, STREET, -DOWN)                 # up into the goods yard
g.fill(47, 55, -DOWN, STREET)
g.fill(49, 52, STREET, 2)                           # freight that waits before the locked gate: crates
g.fill(52, 55, STREET, 4)                           # and a container on two pallets
g.fill(55, 57, -DOWN, DECK)                         # steel leg of the bridge with the locked gate, on its stone foot
g.ramp(46, 52, ROOF, STREET + 4, boards=True)       # THE GANGWAY: from the container back up to the roof of the lane

# ---- the roofs of the covered lane
g.fill(27, 46, ROOF - 1, ROOF)
g.fill(26, 27, ROOF - 2, DECK - 1)                  # gable wall: carries the island of track, closes the corner under the hole
g.ramp(31, 37, ATTIC, ROOF, ROOF)                   # steep tin roof
g.fill(27, 31, ROOF, ATTIC)                         # flat top of the attic
g.fill(27, 29, ATTIC, BRICK)                        # brick chimney with a plate on it, under the hole
g.boards(39, 43, LOFT)                              # pigeon loft

# ---- the dead branch of the elevated railway
g.fill(21, 27, DECK - 1, DECK)                      # the island: cat and projector
g.fill(21, 22, DECK, STOP)                          # buffer stop of old sleepers at its broken end: nobody runs over this edge by accident
g.fill(31, 59, DECK - 1, DECK)                      # the long piece
g.fill(39, 47, DECK, WAGON)                         # flat goods wagon
g.boards(42, 45, WAGON + 2)                         # its load

# ---- canal, goods tower, warehouse
g.fill(57, 76, -DOWN, CANAL)                        # the old canal, ankle deep on a stone bed
g.ramp(76, 80, CANAL, QUAY, -DOWN)                  # slipway for boats
g.fill(80, W, -DOWN, QUAY)
g.boards(68, 71, ARM)                               # wooden end of the loading arm: nobody can pull herself up on it from the bridge
g.fill(71, 81, ARM - 1, ARM)
g.fill(86, W, QUAY + 5, UP)                         # the warehouse, a passage through its ground floor

R = lambda h: UP - h
S = lambda x, h, *who: {"x": x, "y": R(h), "who": list(who)}
spots = [
    S(24, STREET, "tech", "riot"),
    S(32, LANE, "riot", "press", "tech"),
    S(36, LANE + 3, "archer", "wire"),
    S(40.5, LANE, "press", "riot", "tech"),
    S(40.6, ROOF, "tech", "riot"),
    S(41.5, LOFT, "archer", "wire"),
    S(38, ROOF + 4, "drone"),
    S(37.4, DECK, "riot", "tech"),
    S(45.9, WAGON, "tech", "riot"),
    S(43.5, WAGON + 2, "archer", "wire"),
    S(49.6, DECK, "press", "riot", "tech"),
    S(35, DECK + 5, "drone"),
    S(50, DECK + 5, "drone"),
]
birds = [[9.5, R(STREET), 5], [14, R(STREET), 4], [29, R(LANE), 3], [36.4, R(LANE + 3), 3], [44.4, R(ROOF), 6], [40, R(LOFT), 5], [23, R(DECK), 5],
         [33, R(DECK), 4], [43.6, R(WAGON + 2), 4], [57.2, R(DECK), 7], [74, R(ARM), 4], [69, R(CANAL), 6]]
if __name__ == "__main__":
    save('oldtown', g, ground=R(0), left=R(STREET), right=R(QUAY), folded=True, cam_top=-6, cam_bottom=R(CANAL) + 6,
         dry=[[27, 46, R(ROOF - 1), R(LANE)], [31, 46, R(DECK - 1), R(ROOF)], [86, W, R(QUAY + 5), R(QUAY)]], lifts=[[81, 84, R(ARM), R(QUAY)]], spots=spots, birds=birds)
