"""The ground of the white towers. Heights: 0 is the white deck of the owner's picture. python3 plan.py writes game/rooms/towersa_01.json"""
import os, sys
os.environ.setdefault('REPO', os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, '/tmp/claude-0/s/214224207069/scratchpad/sw/bin')
from grid import Grid, save

W, UP, LOW = 90, 28, -9
GAL, BACK, HALL, LIP, HANGAR, OUT = 12, 20, 21, 17, -4, -3     # gallery in the bridge, the bridge's white back, flight hall, end of the launch ramp, hangar deck, its door
g = Grid(W, UP, -LOW)
R = lambda h: UP - h                                  # the row she stands on at height h

# ---- the deck of the owner's picture (x 0 to 23), and the hall at the foot of the leaning tower
g.fill(0, 17, LOW, 0)                                 # deck 1
g.fill(17, 19, LOW, -1)                               # the joint with the two rails: one cell deep and closed, nobody falls through
g.fill(19, 38, LOW, 0)                                # deck 2 and the floor of the hall
g.fill(28, 30, 5, 8)                                  # the white portal of the hall
g.fill(30, 34, 7, 8)                                  # its roof. The lift (x 34-38) comes out through it

# ---- the lobby tower over the round canopy
g.fill(2, 8, 9, GAL)                                  # the drum on the round canopy: the lamp that draws the globe lies in it
g.fill(2, 4, GAL, UP)                                 # the dark shaft of the lobby tower goes on up: here the way turns

# ---- the bridge: a glass gallery, and its white back eight cells higher. The Eye goes slanting through both
g.fill(8, 16, GAL - 1, GAL)
g.fill(21, 34, GAL - 1, GAL)
g.fill(8, 20, BACK - 2, BACK)
g.fill(25, 35, BACK - 2, BACK)
g.ramp(35, 38, BACK, HALL, BACK - 2)
g.boards(29, 33, BACK + 3)                            # the washing carriage that straddles the back

# ---- the leaning tower with the flight hall
g.fill(38, 52, LOW, LIP - 1)
g.fill(38, 48, LIP - 1, HALL)
g.fill(38, 39, HALL + 5, UP); g.fill(47, 48, HALL + 5, UP); g.fill(39, 47, HALL + 6, UP)

# ---- the launch ramp for aircraft: 1:3 down, a level end, and there it stops
g.ramp(48, 60, HALL, LIP)
for x in range(48, 60):
    f = HALL - (x - 48) // 3 - 1
    g.fill(x, x + 1, LIP - 1 if x < 52 else f - 1, f)
g.fill(60, 62, LIP - 2, LIP)

# ---- the hangar deck far below
g.fill(52, 67, LOW, HANGAR)
g.ramp(67, 70, HANGAR, OUT, LOW)                       # one cell up, so that the lift stands in a shallow pit
g.fill(70, W, LOW, OUT)
g.boards(54, 59, HANGAR + 3)                          # the wing of a parked aircraft

S = lambda x, h, *who: {"x": x, "y": R(h), "who": list(who)}
if __name__ == '__main__':
    save('towersa', g, ground=R(0), left=R(0), right=R(OUT), folded=True, cam_top=-3, cam_bottom=R(HANGAR - 4.2),
         lifts=[[34, 38, R(GAL), R(0)], [4, 8, R(BACK), R(GAL)], [62, 66, R(LIP), R(HANGAR)]],
         dry=[[28, 38, R(6.5), R(-1)], [8, 38, R(17), R(10.8)], [38, 48, R(26), R(20)]],
         spots=[
             S(24.5, 0, 'riot', 'tech', 'press'), S(26.5, 5.5, 'drone'),
             S(29, GAL, 'riot', 'tech'), S(26, GAL, 'tech', 'riot'),
             S(13, BACK, 'riot', 'tech', 'press'), S(15, BACK, 'tech', 'riot'),
             S(31, BACK + 3, 'archer', 'wire'), S(32.5, BACK, 'press', 'riot'),
             S(42, HALL, 'riot', 'press', 'tech'), S(44.5, HALL, 'tech', 'riot'),
             S(56.5, HANGAR + 3, 'archer', 'wire'), S(71.3, OUT, 'riot', 'tech', 'press'),
             S(23, BACK + 4, 'drone'), S(56.5, HALL + 2.5, 'drone')],
         birds=[[9, R(0), 5], [14.5, R(0), 4], [21.5, R(0), 4], [29, R(8), 3], [16.8, R(BACK), 5], [27, R(BACK), 4], [31, R(BACK + 3), 3],
                [36.5, R(HALL) + .5, 2], [61, R(LIP), 4], [58, R(HANGAR + 3), 3], [84, R(OUT), 6]])
