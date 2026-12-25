"""Ground plan of harboura, the first place of the harbour of light.   python3 SW/harboura/plan.py   (writes game/rooms/harboura_01.json)
Heights in cells, 0 = the deck at the left door. Row = UP - height. Everything else (what stands where, how it looks) is in plan.md."""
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
g.ramp(24, 27, 0, -1, LOW)
g.fill(27, 32, LOW, -1)
g.ramp(32, 35, -1, 0, LOW)
g.fill(35, 41, LOW, 0)
g.boards(28, 32, 2)                                         # roof of the ticket and umbrella stand
# --- the round hall: the ramp along the glass, the landing, the round bench with the palm
g.ramp(41, 56, 0, 5, LOW)
g.fill(56, 60, LOW, 5)
g.fill(56, 58, 5, 6)
# --- the wall between the hall and the quay, up to the roof
g.fill(60, 61, LOW, 14)
# --- the low quay: post crates, the shelter of the water bus
g.fill(61, W, LOW, -7)
g.fill(70, 74, -7, -6)
g.fill(71, 73, -6, -5)
g.boards(82, 86, -4)
# --- gallery 8, down to the skybridge 7, its closed end with the lift
g.fill(45, 53, 7, 8)
slope(41, 45, 7, 8)
g.fill(26, 41, 6, 7)
g.fill(25, 26, 6, 16)
# --- the roof: balcony 16 with a parapet, lift, terrace 17, roof 16, crest 17, down to the bow 13
g.fill(20, 26, 15, 16)
g.fill(20, 21, 16, 17)
g.fill(30, 33, 15, 17)
g.fill(33, 41, 15, 16)
slope(41, 45, 16, 17)
g.fill(45, 53, 16, 17)
slope(53, 65, 17, 13)
# --- the terrace under the bow, with the second lift
g.fill(65, 68, 8, 9)
g.fill(66, 68, 9, 10)

lifts = [[26, 30, R(17), R(7)], [61, 65, R(9), R(-7)]]
S = lambda x, h, *who: {"x": x, "y": R(h), "who": list(who)}
spots = [                                                    # nobody left of x 24: the first picture stays as the owner drew it
    S(25.5, 3.5, 'drone'), S(29.5, -1, 'tech', 'riot'), S(30, 2, 'archer', 'wire'),                  # under the bridge
    S(44, 5, 'drone'), S(47.5, 8, 'riot', 'tech', 'press'),                                           # hall, gallery
    S(39.5, 7, 'archer', 'tech'), S(35.5, 7, 'riot', 'tech'),                                         # skybridge
    S(39, 16, 'riot', 'press', 'tech'), S(50.5, 17, 'tech', 'riot', 'archer'), S(44, 21.5, 'drone'),  # roof
    S(72, -5, 'archer', 'wire'), S(71, -1.5, 'drone'), S(84, -7, 'riot', 'tech', 'press'), S(84, -4, 'archer', 'wire')]   # quay
birds = [[x, R(h), n] for x, h, n in ((22.4, 0, 4), (30.6, 2, 3), (23.0, 16, 6), (20.5, 17, 2), (31.6, 17, 4), (36.6, 16, 5), (47.0, 17, 4),
                                      (67.0, 10, 4), (72.0, -5, 3), (78.0, -7, 8), (84.6, -4, 3), (86.8, -7, 3))]
dry = [[26, 60, R(13), R(7)], [35, 60, R(6), R(0)]]
save('harboura', g, ground=UP, left=R(0), right=R(-7), folded=True, cam_top=-4, cam_bottom=R(-7) + 3.12, dry=dry, lifts=lifts, spots=spots, birds=birds)
