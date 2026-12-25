"""The ground of the aquarium: python3 plan.py . Heights, 0 = the plaza at the left door.
Two tanks: the big one glows (x 21 to 49), the narrow round one is empty and broken (x 64 to 71). Between them the penguin cove, open to the city."""
import os, sys
os.environ.setdefault('REPO', os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.environ['REPO']), 'bin'))
from grid import Grid, save

W, UP, DOWN = 80, 27, 8
g = Grid(W, UP, DOWN)
LOW = -DOWN

def slab_ramp(x0, x1, a, b, thick=1):
    """A slope that is a slab: one cell of solid under every step."""
    g.ramp(x0, x1, a, b)
    n = abs(b - a); step = (x1 - x0) // n
    for i in range(n):
        top = a + i + 1 if b > a else a - i
        g.fill(x0 + i * step, x0 + (i + 1) * step, top - 1 - thick, top - 1)

# ---- ground floor
g.fill(0, 19, LOW, 0)                 # plaza (0-9), doors, entrance hall
g.ramp(19, 27, 0, -2, LOW)            # the hall sinks towards the tank
g.fill(27, 41, LOW, -2)               # foot of the tank
g.fill(41, 51, LOW, -1)               # podium with the submarine
g.ramp(51, 55, -1, 0, LOW)            # out into the penguin cove, gently up
g.fill(55, 61, LOW, 2)                # one long low rock
g.fill(61, 70, LOW, 5)                # the high rock, and the sandy bottom of the empty cylinder
g.fill(70, W, LOW, 16)                # the house under the roof terrace

# ---- middle floor, from right to left
g.fill(42, 57, 6, 7)                  # tunnel, right half; its end is a balcony over the cove
slab_ramp(38, 42, 6, 7)
g.fill(27, 38, 5, 6)                  # tunnel, the middle of the tank
slab_ramp(19, 27, 8, 6)
g.fill(9, 19, 7, 8)                   # lift hall and the foot of the lift
g.fill(9, 11, 5, UP)                  # the front of the building, over the entrance
g.fill(21, 50, 12, 13)                # the steel crown of the tunnel: the glass ends under it
g.fill(21, 50, 12, 15)                # and above it there is only water, up to the bridge: nobody gets in there
g.fill(23, 39, 15, 16)

# ---- top floor, from left to right
g.fill(15, 19, 15, 16)                # landing of the lift
slab_ramp(19, 23, 16, 17)
g.fill(23, 39, 16, 17)                # feeding bridge
slab_ramp(39, 43, 17, 16)
g.fill(43, 53, 15, 16)                # pump deck; the glass roof breaks off at 52
slab_ramp(53, 57, 16, 17)             # an arched footbridge high over the cove
g.fill(57, 61, 16, 17)
slab_ramp(61, 65, 17, 16)
g.fill(64, 65, 9, 15)                 # the glass of the empty cylinder; under it the broken pane

# ---- extras: real things beside the way
g.boards(5, 8, 3)                     # the ticket booth, an old diving bell
g.boards(43, 48, 2)                   # deck of the yellow submarine
g.boards(43, 48, 18)                  # roof of the shark cage that stands on the pump deck
# The lid over the empty cylinder: its hatch stands open, a real hole of 3 cells (66 to 69), 11 cells down to the sand. One cell of the old grating is left on each side.
# The one at the bridge is made of boards: they carry her just the same, but she cannot catch their edge. If she could, she would pull herself up again in 32 of 38 runs on
# the way back, instead of falling (pics/hole.js). The one at the terrace is solid: whoever only runs on, on the way up, still catches it in 28 of 34 runs.
g.boards(65, 66, 16)
g.fill(69, 70, 15, 16)

R = lambda h: UP - h                  # height -> row
S = lambda x, h, *who: {'x': x, 'y': R(h), 'who': list(who)}
save('aquarium', g, ground=UP, left=R(0), right=R(16), folded=True, cam_top=-1, cam_bottom=34,
     lifts=[[11, 15, R(16), R(8)]],
     dry=[[11, 52, R(24), R(16)], [9, 52, R(15), R(-3)]],
     spots=[S(15.5, 0, 'tech', 'riot'), S(30, -2, 'riot', 'tech', 'press'), S(36, -2, 'press', 'riot'), S(45.5, 2, 'archer', 'wire'), S(48.5, -1, 'tech', 'riot'),
            S(51, 7, 'tech', 'riot'), S(45.5, 7, 'riot', 'press', 'tech'), S(35.5, 6, 'riot', 'press', 'tech'), S(30, 6, 'press', 'tech'),
            S(26, 17, 'tech', 'riot'), S(45.5, 18, 'archer', 'wire'), S(35, 17, 'riot', 'press', 'tech'), S(59, 17, 'riot', 'press', 'tech'),
            S(38, 21, 'drone'), S(58, 21, 'drone')],
     # No flock may fly up across a sign or a mark that lies before her: python3 pics/birds3.py checks it against her real way. That is why none sits on the low rock (the 2F sign over
     # it), by the turnstiles (the sign over the doors) and beside the hatch (its edge, and the diver sign on the way back).
     birds=[[3.6, R(0), 5], [6.5, R(3), 3], [10.5, R(0), 3], [51.4, R(7), 6], [67.5, R(5), 5], [54, R(7), 4],
            [46.5, R(18), 3], [51.2, R(16), 5], [59, R(17), 6], [77.8, R(16), 4]])
