"""The ground of the department store. Heights: 0 is the street. python3 plan.py writes game/rooms/store_01.json"""
import os, sys
os.environ.setdefault('REPO', os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, '/tmp/claude-0/s/214224207069/scratchpad/sw/bin')
from grid import Grid, save

W, UP, LOW = 80, 28, -9
GAL, ROOF, STATION = 7, 14, 15                        # the gallery, the roof of the store, the platform of the railway
g = Grid(W, UP, -LOW)
R = lambda h: UP - h                                  # the row she stands on at height h

# ---- the ground floor
g.fill(0, 8, LOW, 0)                                  # the street
g.ramp(8, 11, 0, 1, LOW)                              # the sloping threshold in the doorway
g.fill(11, 24, LOW, 1)                                # entrance hall
g.ramp(24, 26, 1, 0, LOW)                             # marble steps down into the light well
g.fill(26, 45, LOW, 0)                                # the well
g.ramp(35, 38, 0, 1, LOW); g.fill(38, 40, LOW, 1); g.ramp(40, 43, 1, 0, LOW)      # the piece that broke out of the gallery lies here, bent over its rubble
g.ramp(45, 48, 0, -1, LOW); g.fill(48, 58, LOW, -1)   # the round basin of the fountain, its left side a slope
g.fill(58, 76, LOW, 0)                                # under the gallery, to the lift

# ---- the front building: what is over the hall, and the corner tower
g.fill(8, 26, 7, ROOF)
g.fill(8, 10, ROOF, ROOF + 4)                         # the parapet of the terrace, with the back of the big neon sign on it
g.boards(14, 19, 4)                                   # roof of the umbrella stand

# ---- the gallery, and the end of the house
g.fill(47, 49, GAL - 1, GAL)                          # the stub on which the tail of the carriage lies: the landing of the jump
g.fill(53, 72, GAL - 1, GAL)                          # the gallery, 4 cells from the stub
g.fill(76, W, LOW, STATION)                           # the end of the house: it carries the platform

# ---- the carriage: its floor climbs from the gallery to the roof, its own roof lies five cells higher
A, Z = 26, 47                                         # its front on the roof terrace, its open tail
g.ramp(A, Z, ROOF, GAL)
g.ramp(A, 41, ROOF + 5, ROOF)
for x in range(A, Z):
    f = ROOF - (x - A) // 3                           # the floor slopes from f to f - 1 here
    g.fill(x, x + 1, f - 2, f - 1)
    g.fill(x, x + 1, f + 3, f + 4 if x < 41 else ROOF)      # from x 41 on it lies under the gangway of the glass roof
g.fill(47, 52, ROOF - 1, ROOF)                        # the steel plates of the rescue crew go on to the hole

# ---- the roof
g.boards(20, 24, ROOF + 3)                            # the boarding deck of the Ferris wheel, on posts
g.boards(11, 15, ROOF + 3)                            # roof of the sweets stand
g.fill(57, 61, ROOF - 1, ROOF)                        # the end of the line, with the broken buffer
g.ramp(61, 64, ROOF, STATION, ROOF - 1)               # platforms end in a ramp
g.fill(64, W, ROOF - 1, STATION)                      # the platform
g.boards(66, 72, STATION + 4)                         # its canopy

S = lambda x, h, *who: {"x": x, "y": R(h), "who": list(who)}
save('store', g, ground=R(0), left=R(0), right=R(STATION), folded=True, cam_top=-1, cam_bottom=R(-4.2),
     lifts=[[72, 76, R(GAL), R(0)]],
     dry=[[8, 45, R(5.5), R(-1)], [57, 80, R(12), R(0)], [26, 32, R(14.5), R(11.8)], [32, 41, R(13), R(8.8)], [41, 49, R(9.5), R(6.8)], [66, 72, R(18), R(14.8)]],
     spots=[
         S(16.5, 1, 'tech', 'riot'), S(16.5, 4, 'archer', 'wire'), S(20, 1, 'riot', 'tech'),
         S(30.5, 0, 'press', 'riot'), S(34, 0, 'tech', 'riot'),
         S(63, 0, 'riot', 'press', 'tech'), S(67, 0, 'tech', 'riot'),
         S(60.5, GAL, 'press', 'riot', 'tech'), S(66, GAL, 'tech', 'riot'),
         S(13, ROOF + 3, 'archer', 'wire'), S(12.5, ROOF, 'tech', 'riot'), S(14.6, ROOF, 'riot', 'press'),
         S(66, STATION, 'riot', 'tech'), S(70, STATION, 'press', 'riot'), S(69, STATION + 4, 'archer', 'wire'),
         S(44, ROOF + 5, 'drone')],
     birds=[[4.5, R(0), 5], [17, R(4), 3], [32, R(0), 4], [43.5, R(0), 4], [62, R(0), 3], [56.8, R(GAL), 4], [13.5, R(ROOF + 3), 4], [17.4, R(ROOF), 5],
            [22, R(ROOF + 3), 3], [59.6, R(ROOF), 4], [68.6, R(STATION + 4), 4], [74, R(STATION), 6]])
