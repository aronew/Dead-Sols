"""Socket Thug. Everything he does is a quarrel between a man and his right arm: he swaggers, and it swings late and drags his shoulder
along; he strikes, and it pulls him off his feet. So the hips go first, the chest follows, the steel comes last and then goes too far.

Feet and wrists are given in cells of the world (`fist`, `claw`), seen from the point between his feet.
"""
import math

import thug
from moves import drawn
from rig import DEFAULT, Clip, periodic, solve

CLIPS = {}
BASE = dict(hz=.985, hx=-.02, hyaw=40, hpitch=15, spitch=24, syaw=18, sroll=-6, kpitch=6, kyaw=24, nfx=-.70, nfy=-.15, nfz=.125, ffx=.54, ffy=.13, ffz=.125, nel=165, fel=-120, su=-.03, fw=-4, jb=6, jn=2, jf=4, hb=0, bt=4)


def add(c):
    CLIPS[c.name] = c


def tread(z, a):
    """No toe and no heel goes into the ground: how high the ankle has to be for a foot that is tilted by a."""
    a = math.radians(a)
    return max(z, .125 * math.cos(a) + (.33 if a > 0 else .12) * abs(math.sin(a)))


def pose(base=None, fist=None, claw=None, deep=-.46, wide=.30, down=False, **k):
    """fist: where the wrist of the steel arm is, claw: that of the left hand. deep, wide: how far towards the viewer and into the picture.
    down: the fist is lifted until its knuckles just stand on the ground."""
    p = {**DEFAULT, **thug.MORE, **BASE, **(base or {}), **k}
    p["nfz"], p["ffz"] = tread(p["nfz"], p["nfa"]), tread(p["ffz"], p["ffa"])
    if fist or claw:
        mid = solve(p, thug.D)["chest"] @ thug.Vector((0, thug.SH_UP, 0))
        if fist:
            p.update(nhx=fist[0] - mid.x, nhz=fist[1] - mid.z, nhy=deep - mid.y)
        if claw:
            p.update(fhx=claw[0] - mid.x, fhz=claw[1] - mid.z, fhy=wide - mid.y)
        for _ in range(8 if down else 0):
            f = solve(p, thug.D)["fist"]
            p["nhz"] += .045 - min((f @ thug.Vector((0, y, z))).z for y, z in ((.44, -.24), (.50, -.12), (.50, .12), (.40, .25)))
    return p


# he breathes through his teeth. The chest rises, the fist hangs behind it like a weight on a rope
RISEN = pose(hz=1.015, spitch=14, sroll=-10, su=.085, sb=.13, syaw=28, nel=172, fw=4, kpitch=0, kyaw=19, jb=12, jn=6, bt=0, cr=16, cw=-10, fist=(-.46, 1.335), claw=(.87, 1.44), fel=-100)
add(drawn("idle", [
    (22, pose(su=.03, sb=.12, syaw=26, nel=172, fw=8, fist=(-.42, 1.25), claw=(.88, 1.36), fel=-100)),
    (20, RISEN),
    (18, pose(hz=1.000, spitch=21, sroll=-6, su=.04, sb=.12, syaw=26, nel=172, fw=-7, kpitch=5, jb=5, jn=0, bt=5, cr=6, cw=-4, fist=(-.40, 1.295), claw=(.87, 1.38), fel=-100)),
], loop=True))

STEP = 64.0                                             # ticks for two steps, 1.92 cells: 0.030 a tick
FOOT = [(0.00, .50, .165, -20), (0.06, .375, .130, -5), (0.125, .245, .125, 0), (0.25, .005, .125, 0), (0.375, -.235, .125, 0), (0.47, -.415, .150, 14), (0.545, -.53, .225, 38), (0.64, -.45, .335, 58), (0.76, -.02, .325, 34), (0.88, .38, .245, -4), (0.95, .50, .205, -18)]


def _walk(t):
    u = t / STEP
    wave = lambda late, n=1: math.cos(math.tau * n * (u - late))        # 1 when it is due, and again a step (n=2) or two steps later
    nx, nz, na = periodic(FOOT, u)
    fx, fz, fa = periodic(FOOT, u + 0.5)
    arm = math.radians(9 + 36 * wave(.17) + 5 * wave(.10, 2))           # the steel arm: back when the near foot lands, a sixth of the cycle late
    long = .735 - .05 * (1 - wave(.17)) / 2
    p = pose(hx=.015 * wave(.30, 2), hz=1.095 - .046 * wave(.105, 2) - .018 * wave(.12), hyaw=30 - 11 * wave(.02), hroll=-6 * wave(.20), hpitch=15 + 2.5 * wave(.12, 2),
             spitch=24 + 3.5 * wave(.16, 2) + 2 * wave(.15), syaw=14 + 27 * wave(.08), sroll=2 + 9 * wave(.42) + 3 * wave(.15, 2), sb=.055 * wave(.20), su=-.035 - .03 * wave(.42, 2),
             kpitch=6 + 3.5 * wave(.20, 2), kyaw=25 + 3 * wave(.1), kroll=3 * wave(.25), nfx=nx, nfz=nz, nfa=na, ffx=fx, ffz=fz, ffa=fa, nk=6, fk=6, nel=165,
             fw=13 * wave(.42), jb=13 - 8 * wave(.25, 2), jc=6 * wave(.33, 2), jn=4 - 9 * wave(.12), jf=5 + 7 * wave(.12), hb=6 - 7 * wave(.22, 2), bt=6 - 14 * wave(.28), cr=10 * wave(.2), fel=-125)
    j = thug.solve_joint(p)
    p["nhx"], p["nhz"] = j[0] - math.sin(arm) * long, j[1] - math.cos(arm) * long
    p["nhy"] = -.44
    s = wave(.03)
    p["fhx"], p["fhz"], p["fhy"] = .26 + .21 * s, -.44 + .07 * abs(s) + .05 * s, .16
    return p


add(Clip("walk", [], [(i * 4, 4) for i in range(16)], loop=True, func=_walk))

# turning round: the head first, then the hips, and the fist swings past in front of him like a wrecking ball
add(drawn("turn", [
    (6, pose(hz=1.03, hx=-.02, hyaw=56, syaw=22, hpitch=8, spitch=18, sroll=4, kyaw=60, kpitch=12, nfx=-.46, nfa=0, ffx=.38, ffz=.17, ffa=12, su=-.04, jb=0, jn=22, jf=-8, hb=0, bt=14, fw=16, fist=(-.44, 1.10), claw=(.62, 1.30), wide=.10)),
    (6, pose(hz=1.05, hx=.02, hyaw=98, syaw=14, hpitch=6, spitch=12, sroll=8, kyaw=130, kpitch=12, nfx=-.26, nfy=-.02, nfz=.15, nfa=10, ffx=.24, ffy=.02, su=-.05, jb=0, jn=26, jf=-18, hb=8, bt=-10, fw=14, fist=(.02, .98), deep=-.66, claw=(.50, 1.22), wide=-.12)),
    (5, pose(hz=1.08, hx=.02, hyaw=136, syaw=4, hpitch=4, spitch=8, sroll=4, kyaw=152, kpitch=8, nfx=-.26, nfy=.06, ffx=.26, ffy=-.06, ffz=.15, ffa=10, su=-.03, jb=-6, jn=22, jf=-22, hb=10, bt=-20, fw=-6, fist=(.42, 1.10), deep=-.62, claw=(-.02, 1.26), wide=-.30)),
]))
# he already looks the other way: the fist arrives last and swings past him
add(drawn("turned", [
    (6, pose(hz=1.075, hyaw=26, syaw=2, hpitch=14, spitch=22, sroll=10, sb=-.05, su=-.05, kpitch=10, kyaw=22, nfx=-.36, ffx=.34, jb=24, jc=10, jn=-14, jf=16, hb=14, bt=26, fw=-14, fist=(.34, 1.12), claw=(.44, 1.30))),
]))

# he has seen her: the head comes up, then the chin and the left hand: come here
add(drawn("notice", [
    (5, RISEN),
    (60, pose(hz=.97, hx=.02, spitch=28, hpitch=16, syaw=12, sroll=4, su=-.02, nel=150, kpitch=0, kyaw=26, kroll=-5, jb=-2, jn=-4, hb=6, bt=10, cr=-40, cw=-30, fw=-10, fist=(-.42, 1.12), claw=(1.04, 1.62), fel=-70)),
]))

# ------------------------------------------------------------------ the blow
# elbow back in ten steps, then it creeps and creeps, 36 steps in all
COIL = dict(hz=1.00, hx=-.07, hyaw=44, hpitch=10, spitch=16, syaw=30, sroll=-20, su=.07, sb=.12, kpitch=9, kyaw=24, nfx=-.78, ffx=.54, nel=172, fw=8, jb=16, jn=8, jf=-4, bt=6, fel=-105, cw=-8)
add(drawn("back", [
    (3, pose(hz=.98, hx=.07, hyaw=26, syaw=4, hpitch=18, spitch=24, sroll=8, sb=-.05, su=-.04, kpitch=5, kyaw=20, nfx=-.70, nfz=.16, nfa=14, ffx=.54, jb=-4, jn=-8, hb=-4, bt=-8, fw=-10, fist=(.18, 1.08), claw=(.60, 1.30))),
    (3, pose(hz=1.02, hx=-.04, hyaw=40, syaw=16, hpitch=8, spitch=18, sroll=-6, sb=.06, su=.05, kpitch=6, kyaw=22, nfx=-.74, nfz=.22, nfa=20, ffx=.54, jb=2, jn=14, hb=6, bt=12, fw=22, nel=150, fist=(-.50, 1.20), claw=(.78, 1.38))),
    (4, pose(COIL, hz=1.06, hx=-.09, syaw=32, sroll=-24, su=.12, sb=.15, spitch=10, jb=24, jn=16, hb=10, bt=16, fw=20, fist=(-.70, 1.74), claw=(1.02, 1.50))),
    (6, pose(COIL, fw=-10, fist=(-.50, 1.56), claw=(.98, 1.44))),
    (6, pose(COIL, hz=.985, hx=-.09, syaw=32, spitch=17, ext=-.02, jb=13, fw=-2, fist=(-.54, 1.555), claw=(1.00, 1.44), cr=-6)),
    (7, pose(COIL, hz=.96, hx=-.125, syaw=34, spitch=18, sroll=-22, ext=-.03, jb=11, jn=6, fw=4, fist=(-.59, 1.56), claw=(1.01, 1.43), cr=-14)),
    (7, pose(COIL, hz=.925, hx=-.185, hpitch=6, syaw=37, spitch=18, sroll=-25, ext=-.04, su=.10, kpitch=12, ffz=.145, ffa=-9, jb=8, jn=4, fw=10, fist=(-.70, 1.575), claw=(1.00, 1.41), cr=-22, cw=-20)),
]))
# one drawing: from the toe of the back foot to the knuckles he is a single line, and his jacket is still where he stood
add(drawn("punch", [
    (5, pose(hz=1.00, hx=.26, hyaw=10, syaw=-26, hpitch=32, spitch=10, sroll=-16, sb=-.16, su=.04, kpitch=24, kyaw=16, nfx=-1.06, nfz=.27, nfa=52, ffx=1.00, ffz=.185, ffa=-16, ext=.24, nel=-90, fw=0, js=.15, jb=42, jc=14, jn=44, jf=36, hb=34, bt=74,
             fist=(2.1, 1.44), deep=-.42, claw=(-.10, 1.26), wide=.46, fel=-170)),
    (5, pose(hz=.88, hx=.38, hyaw=6, syaw=-24, hpitch=40, spitch=12, sroll=-10, sb=-.14, su=.02, kpitch=30, kyaw=18, nfx=-.96, nfz=.24, nfa=56, ffx=.94, ext=.21, nel=-90, fw=4, js=.09, jb=30, jc=40, jn=26, jf=22, hb=16, bt=40,
             fist=(2.1, 1.26), deep=-.42, claw=(.02, 1.10), wide=.46, fel=-170)),
], events={"hit": 0}))
# and then it is only a heavy thing at the end of his arm
OVER = dict(hyaw=16, syaw=-4, nel=-60, kyaw=22, fw=0, fr=0)
add(drawn("spent", [
    (4, pose(OVER, hz=.86, hx=.48, hyaw=8, syaw=-18, js=.04, hpitch=56, spitch=16, sroll=10, sb=-.12, su=-.05, kpitch=34, nfx=-.62, nfz=.42, nfa=74, nk=-10, ffx=.86, ext=.14, jb=4, jc=30, jn=-20, jf=-16, hb=-10, bt=-14, fist=(2.1, .58), claw=(.20, .92), wide=.42, fel=-160)),
    (5, pose(OVER, hz=.90, hx=.58, hyaw=12, hpitch=70, spitch=22, sroll=12, sb=-.12, su=-.06, kpitch=56, nfx=-.34, nfz=.66, nfa=88, nk=-20, ffx=.82, ext=.08, jb=-34, jc=-22, jn=-40, jf=-34, hb=-26, bt=-34, down=True, fist=(1.52, .43), claw=(.88, .78), wide=.40, fel=-140)),
    (7, pose(OVER, hz=.865, hx=.46, hyaw=20, hpitch=58, spitch=30, sroll=10, sb=-.08, su=-.05, kpitch=62, nfx=-.14, nfz=.145, nfa=10, ffx=.80, jb=-16, jc=-24, jn=-12, jf=-10, hb=-14, bt=-6, down=True, fist=(1.38, .42), claw=(.86, .84), wide=.36)),
    (9, pose(OVER, hz=.835, hx=.40, hyaw=22, hpitch=52, spitch=36, sroll=9, sb=-.07, su=-.06, kpitch=62, nfx=-.14, ffx=.80, jb=-4, jc=-10, jn=0, hb=-6, bt=2, down=True, fist=(1.38, .42), claw=(.84, .80), wide=.36)),
    (9, pose(OVER, hz=.87, hx=.37, hyaw=24, hpitch=46, spitch=30, sroll=6, sb=-.05, su=-.03, kpitch=42, nfx=-.14, ffx=.80, jb=6, jc=2, jn=4, hb=2, bt=0, down=True, fist=(1.38, .42), claw=(.86, .86), wide=.36)),
    (8, pose(OVER, hz=.95, hx=.10, hyaw=34, syaw=8, hpitch=24, spitch=22, sroll=16, sb=-.10, su=-.09, kpitch=20, nfx=-.44, ffx=.62, ffz=.15, ffa=-8, jb=22, jc=10, jn=14, hb=10, bt=-18, fw=18, nel=-90, fist=(1.02, .72), claw=(.60, 1.16), wide=.34)),
    (10, RISEN),
]))

# ------------------------------------------------------------------ being struck: the steel stays where it is, he is thrown about round it
add(drawn("hurt", [
    (5, pose(hz=1.04, hx=-.14, hyaw=40, syaw=24, hpitch=-14, spitch=-16, sroll=-8, sb=-.06, su=-.04, kpitch=-30, kyaw=34, nfx=-.64, ffx=.40, ffz=.24, ffa=-22, jb=-14, jn=-22, jf=-18, hb=-24, bt=-24, fw=10, nel=175, fist=(-.10, 1.12), claw=(.56, 1.86), wide=.42, fel=-40, cw=30)),
    (7, pose(hz=1.01, hx=-.09, hyaw=36, syaw=20, hpitch=0, spitch=4, sroll=2, su=-.03, kpitch=-4, kyaw=28, nfx=-.66, ffx=.46, ffz=.14, ffa=-6, jb=14, jn=8, hb=10, bt=8, fw=12, fist=(-.34, 1.06), claw=(.66, 1.50), wide=.36, fel=-80)),
]))
add(drawn("hurt2", [
    (5, pose(hz=.92, hx=-.18, hyaw=34, syaw=6, hpitch=40, spitch=36, sroll=8, sb=-.06, su=-.05, kpitch=54, kyaw=30, nfx=-.66, nfz=.15, nfa=10, ffx=.42, jb=-30, jc=-14, jn=-24, hb=-18, bt=-20, fw=-12, fist=(.44, .80), claw=(.34, 1.06), wide=.12, fel=-120)),
    (7, pose(hz=.96, hx=-.12, hyaw=34, syaw=8, hpitch=28, spitch=28, sroll=8, sb=-.02, su=-.05, kpitch=28, kyaw=26, nfx=-.68, ffx=.48, jb=6, jc=8, jn=4, hb=6, bt=8, fw=8, fist=(-.08, .92), claw=(.44, 1.14), wide=.16, fel=-120)),
]))
KNEEL = dict(hz=.725, hx=-.04, hyaw=34, syaw=10, hpitch=24, spitch=34, sroll=8, sb=-.04, su=.03, kpitch=44, kyaw=30, nfx=-.52, nfz=.15, nfa=76, nk=-34, ffx=.42, fel=-150)
KNELT = pose(KNEEL, hz=.71, spitch=38, kpitch=56, jb=4, bt=4, down=True, fist=(.60, .42), claw=(.44, .76), wide=.34)
add(drawn("stagger", [
    (6, pose(hz=1.02, hx=-.20, hyaw=48, syaw=30, hpitch=-20, spitch=-16, sroll=-14, sb=.10, su=.02, kpitch=-32, kyaw=40, nfx=-.58, ffx=.26, ffz=.36, ffa=-30, jb=-22, jn=-30, jf=-20, hb=-26, bt=-40, fw=24, nel=180, ext=.14, fist=(-1.45, 2.25), claw=(.52, 1.98), wide=.44, fel=-30, cw=30)),
    (8, KNELT),
]))
add(drawn("stunned", [
    (14, KNELT),
    (14, pose(KNEEL, hz=.74, hx=-.02, spitch=29, kpitch=24, kroll=16, kyaw=44, sroll=11, jb=8, hb=6, bt=0, down=True, fist=(.60, .42), claw=(.46, .80), wide=.34)),
    (14, pose(KNEEL, hz=.725, hx=-.05, spitch=31, kpitch=26, kroll=-12, kyaw=62, sroll=5, jb=2, hb=-6, bt=8, down=True, fist=(.60, .42), claw=(.42, .77), wide=.34)),
], loop=True))
# up again: he pushes himself off the fist, and has to pull it after him
add(drawn("rise", [
    (8, pose(hz=.88, hx=.04, hyaw=28, syaw=4, hpitch=44, spitch=22, sroll=8, sb=-.08, su=.05, kpitch=4, kyaw=24, nfx=-.46, nfz=.20, nfa=30, ffx=.40, jb=2, jn=-6, hb=8, bt=-6, down=True, fist=(.72, .43), claw=(.62, .92), wide=.36, fel=-130)),
    (9, pose(hz=1.02, hx=-.05, hyaw=38, syaw=18, hpitch=12, spitch=18, sroll=14, sb=-.04, su=-.08, kpitch=8, kyaw=24, nfx=-.56, ffx=.46, jb=16, jn=10, hb=2, bt=12, fw=20, fist=(.22, .92), claw=(.66, 1.26))),
]))
