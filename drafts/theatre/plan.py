"""The ground of the old playhouse. x in cells from the left, heights in cells over the alley. REPO=SW/theatre python3 plan.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'bin'))
os.environ.setdefault('REPO', os.path.dirname(os.path.abspath(__file__)))
from grid import Grid, save

W, UP, DOWN = 78, 30, 7
ALLEY, DRESS, STAGE, ROCK, LEADS, BRIDGE, EAVE, RIDGE, FOYER = 0, 1, 2, 3, 10, 11, 16, 18, 16
g = Grid(W, UP, DOWN)

# ---- on the ground
g.fill(0, W, -DOWN, ALLEY)
g.boards(5, 10, 3)                                  # the costume van
g.ramp(15, 18, ALLEY, DRESS, -DOWN)                 # inside the stage door a short ramp for the costume rails
g.fill(18, 28, -DOWN, DRESS)                        # the dressing room
g.ramp(28, 31, DRESS, STAGE, -DOWN)                 # the ramp for props, up to the stage
g.fill(31, 66, -DOWN, STAGE)
g.boards(32, 36, STAGE + 2)                         # the painted boat: well clear of the place where the long leap ends
g.fill(48, 56, STAGE, ROCK)                         # the painted rock, a wooden platform
g.fill(66, W, -DOWN, FOYER)                         # the fire wall, and the paint workshop behind it

# ---- the wall to the alley with the chimney on it, and the wall beside the stage
g.fill(13, 15, 4, 25)
g.fill(29, 31, 6, BRIDGE - 1)

# ---- roof of the dressing rooms, fly gallery, lighting bridge
g.fill(15, 27, LEADS - 1, LEADS)                    # the flat roof of the dressing rooms, one lower than the bridge
g.ramp(24, 27, LEADS, BRIDGE, None)
g.fill(27, 41, BRIDGE - 1, BRIDGE)                  # level right up to the gap: both ends look alike and lie at the same height
g.fill(15, 17, LEADS, BRIDGE + 2)                   # the shoulder of the chimney
g.fill(45, 62, BRIDGE - 1, BRIDGE)                  # the gap in front of the moon: four cells, a held running jump is enough

# ---- the roof
g.fill(21, 24, EAVE - 1, EAVE)
g.ramp(24, 30, EAVE, RIDGE, None)
g.fill(24, 27, EAVE - 1, EAVE); g.fill(27, 30, EAVE, EAVE + 1)
g.fill(30, 45, RIDGE - 1, RIDGE)
g.fill(49, 60, RIDGE - 1, RIDGE)                    # the hole of the skylight: four cells, 45 to 49. Whoever misses the jump lands on the bridge below it, not on the stage;
                                                    # turned round, running off at 49 leads past both edges of the bridge down to the stage (at 48 its far edge would catch her)
g.ramp(60, 66, RIDGE, FOYER, None)
g.fill(60, 63, RIDGE - 2, RIDGE - 1); g.fill(63, 66, RIDGE - 3, RIDGE - 2)
g.boards(52, 59, RIDGE + 3)                         # the gangway of the big sign

R = lambda h: UP - h
S = lambda x, h, *who: {"x": x, "y": R(h), "who": list(who)}
spots = [
    S(23, DRESS, "tech", "riot"),
    S(43, STAGE, "riot", "press", "tech"),
    S(53, ROCK, "riot", "tech"),
    S(52.5, BRIDGE, "riot", "tech"),
    S(56.5, BRIDGE, "tech", "riot", "press"),
    S(31, BRIDGE, "riot", "press", "tech"),
    S(22.5, LEADS, "tech", "archer"),
    S(34, RIDGE, "tech", "riot"),
    S(55, RIDGE, "riot", "press", "tech"),
    S(56, RIDGE + 3, "archer", "wire"),
    S(69, FOYER, "press", "riot", "tech"),
    S(39, RIDGE + 4, "drone"),
    S(63, RIDGE + 4, "drone"),
    S(48, STAGE + 4.5, "drone"),
]
birds = [[3.6, R(0), 5], [7.5, R(3), 4], [11.6, R(0), 3], [16, R(13), 3], [19.4, R(10), 5], [45.2, R(2), 6], [22.6, R(16), 4], [38.5, R(18), 6], [50.4, R(18), 4],
         [54, R(21), 4], [59, R(18), 5], [73, R(16), 7]]
save('theatre', g, ground=R(0), left=R(ALLEY), right=R(FOYER), folded=True, cam_top=-2, cam_bottom=36,
     dry=[[13, 21, R(9), R(-3)], [21, 45, R(15), R(-3)], [49, 78, R(15), R(-3)]],
     lifts=[[62, 66, R(BRIDGE), R(STAGE)]], spots=spots, birds=birds)
