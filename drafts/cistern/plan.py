"""The ground plan of the cistern. REPO is this folder. Heights, 0 = the street.
Down: street, gatehouse, rim of the shaft, then the leap through the light, or gallery, ramp, pipe, middle gallery, hoist. Then basin, arch, hall, pumps, quay."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.environ.setdefault('REPO', HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'bin'))
from grid import Grid, save

W, UP, DOWN = 84, 12, 21
RIM, MID, WATER, APRON, PUMPS, QUAY = 1, -7, -15, -13, -13, -11      # the floors
LOW = -DOWN
row = lambda h: UP - h
g = Grid(W, UP, DOWN)

# the street and the gatehouse, on solid ground
g.fill(0, 5, LOW, 0); g.ramp(5, 8, 0, RIM, LOW); g.fill(8, 14, LOW, RIM)
g.fill(8, 14, RIM + 5, 10)                                           # the house over the passage
# the roof over the shaft: whole but for the hole where the light comes in
g.fill(14, 21, 7, 8); g.fill(25, 45, 7, 8)
# upper gallery: the platform, 4 cells broken out, the other half, and the ramp down along the wall
g.fill(14, 21, RIM - 1, RIM); g.fill(25, 29, RIM - 1, RIM)
g.ramp(29, 38, RIM, RIM - 3)
for i in range(3):
    g.fill(29 + 3 * i, 32 + 3 * i, RIM - 2 - i, RIM - 1 - i)
# middle gallery, and on it the end of the old inflow pipe
g.fill(30, 43, MID - 1, MID); g.fill(40, 43, MID, MID + 2)
# the wall of the shaft on the right, with the great arch under it
g.fill(43, 45, MID - 1, 7)
# the foot of the shaft: a basin, a slipway up to the threshold under the arch, and down again into the hall
g.fill(14, 31, LOW, WATER); g.ramp(31, 37, WATER, APRON, LOW); g.fill(37, 45, LOW, APRON); g.ramp(45, 51, APRON, WATER, LOW)
# the pillar hall and its scaffold
g.fill(51, 61, LOW, WATER); g.boards(55, 61, WATER + 4)
g.fill(45, 62, -2, 0)                                                # its ceiling, the street over it
# the pump room behind the sluice, and out to the quay
g.ramp(61, 67, WATER, PUMPS, LOW); g.fill(67, 74, LOW, PUMPS); g.ramp(74, 80, PUMPS, QUAY, LOW); g.fill(80, W, LOW, QUAY)
g.fill(62, 65, -9, 0); g.fill(65, 75, -6, 0)

S = lambda x, h, *who: dict(x=x, y=row(h), who=list(who))
save('cistern', g, ground=UP, left=row(0), right=row(QUAY), folded=True, cam_top=-3, cam_bottom=row(WATER) + 3.64,
     lifts=[[27, 30, row(MID), row(WATER)]],
     dry=[[8, 21, 4, 32], [25, 75, 4, 32]],
     spots=[
         S(15.3, RIM, 'tech', 'riot'),
         S(35, MID, 'riot', 'tech'),
         S(16.5, WATER, 'tech', 'riot'),
         S(39.5, APRON, 'riot', 'tech'), S(42.5, APRON, 'press', 'riot'),
         S(52, WATER, 'riot', 'tech'), S(54.5, WATER, 'press', 'riot', 'tech'), S(57.5, WATER + 4, 'archer', 'wire'),
         S(70, PUMPS, 'press', 'riot', 'tech'), S(72.6, PUMPS, 'tech', 'riot'),
         S(34, 4.5, 'drone'), S(38, -9.8, 'drone'), S(53, -9.5, 'drone'), S(77, -5.5, 'drone')],
     birds=[[3.4, row(0), 4], [11, row(10), 6], [16.8, row(RIM), 4], [29.5, row(8), 6], [27, row(RIM), 4], [41.6, row(MID + 2), 4], [32.5, row(MID), 4], [22.8, row(WATER), 7],
            [38, row(APRON), 4], [59.2, row(WATER), 4], [53, row(WATER), 4], [70, row(PUMPS), 5], [80.8, row(QUAY), 6]])
