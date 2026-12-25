"""The ground of the ferry in its dock. Heights: 0 is the quay, the water stands at -2.2. python3 plan.py"""
import os, sys
os.environ.setdefault('REPO', os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.environ['REPO']), 'bin'))
from grid import Grid, save

W, UP, DOWN = 80, 24, 6
LOW = -DOWN
CAR, LOUNGE, BOAT = -1, 7, 15                         # the three decks, 8 cells apart
g = Grid(W, UP, DOWN)

# ---- the quay, the lowered stern door, the car deck
g.fill(0, 12, LOW, 0)
g.ramp(12, 16, 0, CAR, LOW)                           # the stern door lies on the quay
g.fill(16, 70, LOW, CAR)
g.fill(20, 28, CAR, 0)                                # the empty bed of a low loader
g.fill(40, 43, CAR, 0)                                # a pallet with mail sacks, right under the hatch
g.ramp(46, 55, CAR, 2, LOW)                           # the car transporter: its upper deck, let down at the tail
g.fill(55, 64, CAR, 2)                                # and level over its cab
g.fill(64, 68, CAR, 5)                                # the housing of the bow door's machinery

# ---- the passenger deck: after deck, vending hall, lounge
g.fill(14, 37, LOUNGE - 1, LOUNGE)                    # its hatch, x 37-42, is one cell longer than the one above and lies
                                                      # further aft: who runs into the upper one falls through both, down to the car deck
g.fill(42, 61, LOUNGE - 1, LOUNGE)
g.fill(42, 43, LOUNGE, LOUNGE + 1)                    # the cover of that hatch lies at its rim as a ramp: one runs up it,
g.ramp(43, 46, LOUNGE + 1, LOUNGE, LOUNGE)            # and from its upper half one jump is enough
g.fill(30, 31, LOUNGE + 4, BOAT)                      # over the door to the after deck

# ---- up the after deck
g.fill(19, 25, LOUNGE, 10)                            # a container
g.fill(14, 19, LOUNGE, 12)                            # the ventilator house
g.fill(14, 16, 12, 20)                                # the stern gantry, which holds the chains of the stern door: turns her round, and in
                                                      # the turned room nobody leaves the ship over the stern without having been inside

# ---- the boat deck
g.fill(22, 25, 13, 14)                                # its lower end, the roof over the after deck
g.ramp(25, 29, 14, BOAT, 13)
g.fill(29, 41, 14, BOAT)
g.fill(37, 41, BOAT, 18)                              # the machine house of the deck crane: who runs over it flies over the hatch, who comes
                                                      # from the other side hits its wall and falls through both hatches
g.fill(45, 70, 14, BOAT)                              # the open hatch is 4 cells wide: a gap one jumps
g.boards(47, 53, BOAT + 4)                            # a lifeboat in its davits
g.fill(54, 59, BOAT, 16)                              # the skylight of the lounge

# ---- the bow, the gangway, the terminal
g.fill(68, 70, LOW, BOAT)
g.ramp(70, 74, BOAT, 14, LOW)
g.fill(74, W, LOW, 14)

R = lambda h: UP - h
S = lambda x, h, *who: {'x': x, 'y': R(h), 'who': list(who)}
save('ferry', g, ground=UP, left=R(0), right=R(14), folded=True, cam_top=-4, cam_bottom=R(CAR) + 3.62,
     dry=[[14, 38, R(6), R(-2)], [42, 70, R(6), R(-2)], [22, 30, R(13), R(7)], [30, 41, R(14), R(7)], [45, 70, R(14), R(5)]],
     spots=[S(22, 0, 'tech', 'riot'), S(25.5, 0, 'press', 'riot'), S(33.5, -1, 'riot', 'tech', 'press'),
            S(58, 2, 'tech', 'riot'), S(66.2, 5, 'tech', 'archer'),
            S(48.5, 7, 'archer', 'wire', 'tech'), S(52.5, 7, 'riot', 'press', 'tech'),
            S(33, 7, 'tech', 'riot'),
            S(31.5, 15, 'riot', 'press', 'tech'),
            S(51.5, 15, 'press', 'riot', 'tech'), S(50, 19, 'archer', 'wire'), S(56.5, 16, 'tech', 'riot', 'archer'),
            S(63, 15, 'riot', 'press'), S(66.5, 15, 'tech', 'riot'),
            S(9, 8, 'drone'), S(11.5, 15, 'drone'), S(61, 20.5, 'drone')],
     birds=[[3.6, R(0), 5], [9.5, R(0), 4], [24, R(0), 3], [41.5, R(0), 4], [66, R(5), 4], [22, R(10), 6], [17.4, R(12), 3], [26.8, R(15) + 0.45, 4],
            [34, R(15), 5], [39, R(18), 3], [50, R(19), 5], [56.5, R(16), 4], [64, R(15), 6], [76, R(14), 5]])
