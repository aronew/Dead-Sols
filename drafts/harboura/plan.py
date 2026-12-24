"""Ground plan of harboura, the first place of the harbour of light.   REPO=SW/harboura python3 SW/harboura/plan.py
Heights in cells, 0 = the deck at the left door. Row = UP - height."""
import os, sys
sys.path.insert(0, '/tmp/claude-0/s/214224207069/scratchpad/sw/bin')
os.environ.setdefault('REPO', '/tmp/claude-0/s/214224207069/scratchpad/sw/harboura')
from grid import Grid, save

W, UP, DOWN = 90, 27, 12
LOW = -DOWN
g = Grid(W, UP, DOWN)
R = lambda h: UP - h

def slope(x0, x1, a, b, thick=1):
    """A slanted slab: from height a at x0 to b at x1, only `thick` cells of ground under it (for bridges and roofs)."""
    n = abs(b - a); step = (x1 - x0) // n
    assert step * n == x1 - x0
    for i in range(n):
        xa, xb = x0 + i * step, x0 + (i + 1) * step
        top = a + i + 1 if b > a else a - i                 # the row in which the slope stands
        for x in range(xa, xb):
            g.g[R(top)][x] = '>' if b > a else '<'
        g.fill(xa, xb, top - 1 - thick, top - 1)

# --- the deck: 0, it dips under the skybridge, and comes up to the hall
g.fill(0, 24, LOW, 0)
g.ramp(24, 28, 0, -1, LOW)
g.fill(28, 34, LOW, -1)
g.ramp(34, 38, -1, 0, LOW)
g.fill(38, 44, LOW, 0)
# --- the round hall: the ramp along the glass, the landing, the round bench with the palm
g.ramp(44, 59, 0, 5, LOW)
g.fill(59, 64, LOW, 5)
g.fill(59, 61, 5, 6)
# --- the wall between the hall and the quay, up to the roof
g.fill(64, 66, LOW, 14)
# --- the low quay
g.fill(66, W, LOW, -7)
# --- gallery 8, down to the skybridge 7, its closed end with the lift
g.fill(43, 56, 7, 8)
slope(39, 43, 7, 8)
g.fill(26, 39, 6, 7)
g.fill(25, 26, 6, 16)
# --- the roof: balcony 16 with a parapet, lift, terrace 17, roof 16, crest 17, down to the disc 13
g.fill(20, 26, 15, 16)
g.fill(20, 21, 16, 17)
g.fill(30, 34, 15, 17)
g.fill(34, 42, 15, 16)
slope(42, 46, 16, 17)
g.fill(46, 54, 16, 17)
slope(54, 66, 17, 13)
g.fill(66, 68, 12, 13)
g.fill(74, 76, 12, 13)
g.fill(80, 82, 12, 13)

lifts = [[26, 30, R(17), R(7)], [76, 80, R(13), R(-7)]]
spots = []
birds = []
dry = [[25, 64, R(16), R(1)]]
save('harboura', g, ground=UP, left=R(0), right=R(-7), folded=True, cam_top=-4, cam_bottom=R(-7) + 3, dry=dry, lifts=lifts, spots=spots, birds=birds)
