"""The ground of the white towers. Heights: 0 is the white deck of the owner's picture. python3 plan.py writes game/rooms/towers_01.json"""
import os, sys
os.environ.setdefault('REPO', os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, '/tmp/claude-0/s/214224207069/scratchpad/sw/bin')
from grid import Grid, save

W, UP, LOW = 90, 31, -8
GAL, BACK, TIP, HALL, LIP = 13, 21, 20, 22, 19     # gallery in the bridge, the bridge's back, the low tip of its right arm, flight hall, end of the launch ramp
SHOP, APRON, OUT = 7, -2, -1                       # roof of the workshop under the ramp, the apron she lands on, its door on the right
ARMS = (16, 21), (20, 25)                          # the joint of the bridge: from x to x in the gallery, and in the back
LIFT3 = 62, 65                                     # 3 wide and 21 rows, not less: so the plate that comes up never touches her when she leaps (node leap.js)
g = Grid(W, UP, -LOW)
R = lambda h: UP - h                               # the row she stands on at height h

# ---- the deck of the owner's picture (x 0 to 23), and the tall hall at the foot of the leaning tower
g.fill(0, 18, LOW, 0)                              # deck 1
g.fill(18, 19, LOW, -1)                            # the small joint with the two rails: one deep and closed. A runner does not even notice it
g.fill(19, 38, LOW, 0)                             # deck 2 and the floor of the hall
g.fill(28, 30, 5, GAL - 1)                         # the white portal; the hall behind it is 12 high, its ceiling is the floor of the gallery

# ---- the lobby tower over the round canopy: the lamp that draws the globe
g.fill(2, 8, GAL - 1, GAL)                         # its floor lies on the canopy
g.fill(2, 4, GAL, UP)                              # its shaft goes on up: here the way turns

# ---- the bridge: two arms that do not touch, each hung on its own tower. The big joint leans like the towers
(a, b), (c, d) = ARMS
g.fill(8, a, GAL - 1, GAL); g.fill(b, 34, GAL - 1, GAL)
g.fill(8, c, BACK - 2, BACK)
g.ramp(d, d + 3, TIP, BACK, BACK - 2)              # the right arm dips to its tip: so one jumps down on the way right, and runs down into the leap on the way left
g.fill(d + 3, 35, BACK - 2, BACK)
g.ramp(35, 38, BACK, HALL, BACK - 2)

# ---- the leaning tower with the flight hall
# behind it, over the desk: the departures board, x 40.2 to 47.8, height 24.5 to 28.5, y 7.2 (plan.md 3.11, things.py `board`). Nothing in this place may look like a clock
g.fill(38, 52, LOW, LIP - 1)
g.fill(38, 50, LIP - 1, HALL)
g.fill(38, 39, HALL + 5, UP); g.fill(49, 50, HALL + 5, UP); g.fill(39, 49, HALL + 8, UP)

# ---- the launch ramp for aircraft: 1:3 down, a level end, and there it stops
g.ramp(50, 59, HALL, LIP)
for x in range(50, 59):
    f = HALL - (x - 50) // 3 - 1
    g.fill(x, x + 1, LIP - 1 if x < 52 else f - 2, f)
g.fill(59, 62, LIP - 2, LIP)

# ---- the other side: the workshop under the ramp, the aircraft lift against its wall, the apron, the taxiway up to the door
g.fill(52, 62, LOW, SHOP)
g.fill(62, 81, LOW, APRON)
g.ramp(81, 84, APRON, OUT, LOW)
g.fill(84, W, LOW, OUT)
g.boards(67, 70, APRON + 2)                        # the flat roof of an aircraft tug

S = lambda x, h, *who: {"x": x, "y": R(h), "who": list(who)}
if __name__ == '__main__':
    save('towers', g, area='towers', ground=R(0), left=R(0), right=R(OUT), folded=True, cam_top=-3, cam_bottom=R(APRON - 4.2),
         lifts=[[34, 38, R(GAL), R(0)], [4, 8, R(BACK), R(GAL)], [*LIFT3, R(LIP), R(APRON)]],
         dry=[[28, 38, R(11.5), R(-1)], [8, 38, R(18), R(11.8)], [38, 50, R(29), R(21)]],
         spots=[
             S(24.5, 0, 'riot', 'tech', 'press'), S(26.5, 5.5, 'drone'),
             S(29, GAL, 'riot', 'tech'), S(26.5, GAL, 'tech', 'riot'),
             S(13, BACK, 'riot', 'tech', 'press'), S(15, BACK, 'tech', 'riot'),
             S(32.5, BACK, 'riot', 'tech'), S(34.5, BACK, 'press', 'riot'), S(31.5, BACK + 4.5, 'drone'),
             S(42, HALL, 'riot', 'press', 'tech'), S(45, HALL, 'tech', 'riot'),
             S(68.5, APRON + 2, 'archer', 'wire'), S(70.5, APRON, 'riot', 'tech', 'press')],
         birds=[[9, R(0), 5], [14.5, R(0), 4], [21.5, R(0), 4], [16.8, R(BACK), 5], [29, R(BACK), 4],
                [36.5, R(HALL) + .5, 2], [60.5, R(LIP), 4], [57, R(SHOP), 5], [68.5, R(APRON + 2), 3], [79, R(APRON), 6], [85, R(OUT), 4]])
