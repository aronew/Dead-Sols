"""The ground of the river village, first place: the final one. x in cells from the left, heights in cells over the boardwalk. The water stands at -1.8.
REPO=SW/village python3 plan.py"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'bin')); os.environ.setdefault('REPO', HERE)
from grid import Grid, save

W, UP, DOWN = 96, 26, 11
WALK, BANK, STAGE, BED, FLOOR, S1, S2, S3, HORN, RIDGE, ROOF, SUPPER = 0, 2, -1, -2, 7, 9, 11, 14, 15, 16, 13, 17
g = Grid(W, UP, DOWN)

# ---- A. the reference picture: boardwalk, worn stone steps, the bank; then the lane down to the water, through the arch in the white wall
g.fill(0, 18, -DOWN, WALK)
g.ramp(18, 22, WALK, BANK, -DOWN)                   # the four worn stone steps of the picture, half a cell each
g.fill(22, 24, -DOWN, BANK)
g.ramp(24, 30, BANK, STAGE, -DOWN)                  # paved boat lane, down through the arch
g.fill(30, 34, -DOWN, STAGE)                        # plank stage where boats are tarred
g.boards(31, 34, STAGE + 2)                         # an upturned boat on two trestles
g.fill(34, 41, -DOWN, BED)                          # washing stones, a hand under water
g.fill(41, 50, -DOWN, STAGE)                        # the mill's landing, foot of the sack hoist x 46-50

# ---- the mill: stone feet with the barred water gate, wall
g.fill(50, 53, -DOWN, SUPPER - 1)

# ---- B. the gallery before the wheel, the house of the masks, the yard of the cloths
g.fill(30, 46, FLOOR - 1, FLOOR)

# ---- the white fire wall: it stands on the arch over the lane, its stepped top is the way up
g.fill(24, 30, FLOOR - 1, S1)
g.fill(24, 28, S1, S2)
g.fill(24, 26, S2, S3)
g.fill(24, 25, S3, HORN)                            # the turned-up end of its top: nobody runs over this edge by accident; turned round it is the springboard

# ---- C. the roofs
g.fill(30, 33, ROOF - 1, RIDGE)
g.ramp(33, 39, RIDGE, ROOF, ROOF - 1)               # tiled roof of the house of the masks
g.fill(39, 50, ROOF - 1, ROOF)                      # tiled roof of the gallery
g.boards(42, 45, ROOF + 2)                          # smoke hood: a small roof over the roof
g.fill(48, 50, ROOF, ROOF + 2)                      # stepped top of the mill's fire wall
g.fill(50, 54, SUPPER - 1, SUPPER)                  # top room of the mill
g.boards(54, 59, SUPPER)                            # its floor boards, out over the river: the other half of the house is gone
g.fill(50, 57, 22, 24)                              # its roof

# ---- the open storeys, and the fallen half: its roof leans against them and runs down into the river
g.fill(53, 55, -DOWN, 4)
g.ramp(53, 57, 5, 3, -DOWN)                         # the lowest floor has sunk at its outer end: the way up goes on from the fallen roof without a step
g.ramp(57, 67, 3, BED, -DOWN)
g.boards(55, 59, 8)                                 # first open floor, a hole at the wall (x 53-55): there one comes up
g.ramp(53, 57, 14, 12, boards=True)                 # second open floor, sagging, a hole at its outer end (x 57-59)

# ---- D. the drowned road, the boat ramp, the gate
g.fill(67, 86, -DOWN, BED)                          # a close double row of square stepping stones, flush with the water
g.ramp(86, 90, BED, WALK, -DOWN)
g.fill(90, W, -DOWN, WALK)
g.fill(92, W, WALK + 5, UP)                         # the gate tower, a passage through its foot

R = lambda h: UP - h
S = lambda x, h, *who: {"x": x, "y": R(h), "who": list(who)}
spots = [
    S(32.4, STAGE + 2, "archer", "wire"),
    S(35.6, BED, "tech", "riot"),
    S(38.5, 3, "drone"),
    S(42.4, STAGE, "press", "riot", "tech"),
    S(41.5, FLOOR, "riot", "tech"),
    S(35.4, FLOOR, "press", "tech", "riot"),
    S(38, RIDGE + 4, "drone"),
    S(41, ROOF, "tech", "riot"),
    S(43.5, ROOF + 2, "archer", "wire"),
    S(45.6, ROOF, "press", "riot"),
    S(46, ROOF + 5, "drone"),
]
birds = [[13, R(WALK), 4], [23, R(BANK), 3], [38, R(BED), 4], [44, R(STAGE), 3], [31.5, R(FLOOR), 4], [27, R(S2), 3], [32, R(RIDGE), 7], [40, R(ROOF), 5], [57.4, R(SUPPER), 6],
         [76, R(BED), 7], [61, R(1), 5], [87, R(BED), 3]]
if __name__ == "__main__":
    # peek: the game does not turn this field round (main.gd). The second entry is the horn, counted from the left of the turned room; in the normal room nobody can stand there.
    # The last two: on the drowned road the picture sinks 1.6 rows, so that the mirror fills its lower half
    save('village', g, area="village", ground=R(0), left=R(WALK), right=R(WALK), folded=True, cam_top=-4, cam_bottom=R(BED) + 6,
         dry=[[24, 46, R(FLOOR - 1), R(BED)], [30, 50, R(ROOF - 1), R(FLOOR)], [50, 57, R(22), R(SUPPER)], [92, W, R(WALK + 5), R(WALK)]],
         lifts=[[46, 50, R(FLOOR), R(STAGE)]], peek=[[56.0, 59.5, R(SUPPER), 6], [70.0, 72.5, R(HORN), 6], [66.0, 87.0, R(BED), 1.6], [9.0, 30.0, R(BED), 1.6]], spots=spots, birds=birds)
