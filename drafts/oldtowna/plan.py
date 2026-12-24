"""The ground of the old town, first place. x in cells from the left, heights in cells over the street. REPO=SW/oldtowna python3 plan.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'bin'))
os.environ.setdefault('REPO', os.path.dirname(os.path.abspath(__file__)))
from grid import Grid, save

W, UP, DOWN = 91, 25, 10
STREET, LANE, ROOF, LOFT, BRICK, DECK, WAGON, ARM, WATER, QUAY = 0, -1, 7, 10, 12, 15, 16, 20, -5, -3
g = Grid(W, UP, DOWN)

# ---- the street on the dam
g.fill(0, 23, -DOWN, STREET)                        # the owner's picture: level
g.ramp(23, 26, STREET, LANE, -DOWN)                 # down into the covered lane
g.fill(26, 43, -DOWN, LANE)
g.boards(33, 37, LANE + 3)                          # roof of the lantern maker's stall
g.ramp(43, 46, LANE, STREET, -DOWN)
g.fill(46, 57, -DOWN, STREET)                       # goods yard
g.fill(50, 53, STREET, 2)                           # freight that waits before the closed gate
g.fill(53, 57, STREET, 4)
g.fill(57, 60, -DOWN, DECK)                         # the bridge pier with the closed gate

# ---- the roofs of the covered lane
g.fill(27, 49, ROOF - 1, ROOF)
g.fill(26, 27, ROOF - 2, DECK - 1)                  # its gable, up to the railway: closes the corner under the hole
g.ramp(31, 37, LOFT, ROOF, ROOF)                    # steep tin roof
g.fill(27, 31, ROOF, LOFT)                          # flat top of the attic
g.fill(27, 29, LOFT, BRICK)                         # brick block under the hole
g.boards(40, 44, ROOF + 2)                          # pigeon loft

# ---- the dead branch of the elevated railway
g.fill(20, 27, DECK - 1, DECK)                      # the left piece: cat, projector, edge over the street
g.fill(20, 21, DECK, DECK + 1)                      # stop block of old sleepers: nobody runs over this edge by accident
g.fill(31, 60, DECK - 1, DECK)
g.fill(40, 48, DECK, WAGON)                         # flat goods wagon
g.boards(43, 46, WAGON + 2)                         # its load

# ---- canal, goods tower, warehouse
g.fill(60, 73, -DOWN, WATER)                        # the old canal, ankle-deep here
g.ramp(73, 79, WATER, QUAY, -DOWN)                  # slipway for boats
g.fill(79, W, -DOWN, QUAY)
g.fill(67, 79, ARM - 1, ARM)                        # loading arm
g.fill(86, W, QUAY + 5, UP)                         # the warehouse, a passage through its ground floor

R = lambda h: UP - h
S = lambda x, h, *who: {"x": x, "y": R(h), "who": list(who)}
spots = [
    S(16, STREET, "tech", "riot"),
    S(20.5, STREET, "riot", "tech"),
    S(30, LANE, "riot", "press", "tech"),
    S(35, LANE + 3, "archer", "wire"),
    S(39.5, LANE, "press", "riot", "tech"),
    S(42, ROOF + 2, "archer", "wire"),
    S(43, ROOF, "tech", "riot"),
    S(36.5, DECK, "riot", "tech"),
    S(44.5, WAGON + 2, "archer", "wire"),
    S(53, DECK, "press", "riot", "tech"),
    S(34.5, DECK + 5, "drone"),
    S(50, DECK + 5, "drone"),
    S(39, ROOF + 4, "drone"),
]
birds = [[9.5, R(STREET), 5], [13.5, R(STREET), 4], [26.6, R(LANE), 3], [35.4, R(LANE + 3), 3], [47.4, R(ROOF), 6], [41.2, R(ROOF + 2), 5], [21.6, R(DECK), 5], [33, R(DECK), 4], [44.6, R(WAGON + 2), 4], [57.5, R(DECK), 7], [72, R(ARM), 4], [70.5, R(WATER), 6]]
if __name__ == "__main__":
    save('oldtowna', g, ground=R(0), left=R(STREET), right=R(QUAY), folded=True, cam_top=-5, cam_bottom=R(WATER) + 6,
         dry=[[27, 49, R(ROOF - 1), R(LANE)], [31, 49, R(DECK - 1), R(ROOF)], [86, 91, R(QUAY + 5), R(QUAY)]], lifts=[[79, 82, R(ARM), R(QUAY)]], spots=spots, birds=birds)
