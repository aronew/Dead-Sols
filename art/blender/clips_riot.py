"""Riot Shell. Short, heavy steps behind the shield. When the shield comes up for a bash, or the arm for a blow, his side is open."""
import math

from clips_hero import frames
from rig import DEFAULT, Clip, periodic

BASE = dict(hz=0.93, hyaw=26, hpitch=4, spitch=8, syaw=10, kpitch=4, kyaw=24, nfx=-0.26, ffx=0.24, nfz=0.10, ffz=0.10, nhx=-0.05, nhz=-0.50, nhy=-0.32, nel=-160, wa=-64, wy=6,
            fhx=0.38, fhz=-0.38, fhy=0.10, fel=-110, sa=2, sy=20, sz=-0.02)
CLIPS = {}


def add(c):
    CLIPS[c.name] = c


def pose(base=BASE, **k):
    return {**DEFAULT, **base, **k}


add(Clip("idle", [(0, pose())], frames(60), loop=True))


def _walk(t):
    u = t / 48.0
    foot = [(0.00, 0.33, 0.13, -14), (0.12, 0.20, 0.10, 0), (0.30, -0.08, 0.10, 0), (0.48, -0.36, 0.14, 26), (0.60, -0.36, 0.22, 44), (0.74, -0.06, 0.23, 22), (0.88, 0.27, 0.19, -6)]
    nx, nz, na = periodic(foot, u)
    fx, fz, fa = periodic(foot, u + 0.5)
    s, s2 = math.sin(math.tau * u), math.sin(2 * math.tau * u + 0.6)
    return pose(hz=0.905 + 0.024 * s2, hyaw=24 + 5 * s, syaw=10 - 9 * s, sroll=3 * s, hpitch=8, spitch=10 + 2 * s2, kpitch=4 - 2 * s2, nfx=nx, nfz=nz, nfa=na, ffx=fx, ffz=fz, ffa=fa,
                nhx=-0.04 - 0.13 * s, nhz=-0.48 + 0.03 * abs(s), wa=-60 - 14 * s, fhx=0.38, fhz=-0.38 + 0.016 * s2, sa=2 + 2 * s)


add(Clip("walk", [], frames(*[3] * 16), loop=True, func=_walk))

# he has to carry the shield round in front of him: that is the time to hit him
add(Clip("turn", [
    (0, pose(hz=0.91, hyaw=52, syaw=12, kyaw=84, kpitch=6, nfx=-0.22, ffx=0.22, ffz=0.15, ffa=8, nhx=-0.14, nhy=-0.28, wa=-78, fhx=0.42, fhz=-0.36, fhy=-0.06, sy=52, sa=4)),
    (9, pose(hz=0.90, hyaw=92, syaw=8, kyaw=122, kpitch=6, nfx=-0.18, nfy=0.0, nfz=0.10, ffx=0.18, ffy=-0.02, ffz=0.12, ffa=10, nhx=-0.36, nhy=-0.10, nhz=-0.48, wa=-96, fhx=0.17, fhz=-0.36, fhy=-0.30, sy=90, sa=2)),
    (18, pose(hz=0.91, hyaw=128, syaw=6, kyaw=146, kpitch=6, nfx=-0.20, nfy=0.08, nfz=0.14, nfa=8, ffx=0.18, ffy=-0.08, nhx=-0.16, nhy=0.12, nhz=-0.50, wa=-110, fhx=-0.22, fhz=-0.38, fhy=-0.26, sy=132, sa=0)),
], frames(9, 9, 9)))

# overhead blow: the shield goes aside, the arm goes up. 29 ticks
_up = dict(BASE, hz=0.88, hyaw=30, syaw=34, hpitch=-6, spitch=-4, kpitch=2, kyaw=30, nfx=-0.42, nfa=14, nfz=0.12, ffx=0.34, nhx=-0.22, nhz=0.34, nhy=-0.26, nel=-200, wa=132, fhx=0.42, fhz=-0.34, sa=8, sy=40)
add(Clip("windup", [
    (0, pose(hz=0.89, syaw=18, spitch=10, nhx=-0.16, nhz=-0.24, nel=-190, wa=-140, wy=20)),
    (5, pose(_up, hz=0.89, syaw=24, nhx=-0.10, nhz=0.14, wa=96)),
    (11, pose(_up)),
    (19, pose(_up, hz=0.86, hpitch=-10, syaw=40, nhx=-0.27, nhz=0.32, wa=150, ffx=0.40, ffz=0.17, ffa=-12, sa=12)),
], frames(3, 2, 3, 3, 8, 60)))
_down = dict(BASE, hz=0.72, hyaw=6, syaw=-14, hpitch=24, spitch=24, kpitch=8, kyaw=22, nfx=-0.62, nfa=42, nfz=0.17, ffx=0.52, nhx=0.52, nhz=-0.28, nhy=-0.20, nel=-120, wa=-30, fhx=0.20, fhz=-0.30, fhy=0.22, sa=-16, sy=30)
add(Clip("strike", [
    (0, pose(_up, hz=0.82, hyaw=22, syaw=10, hpitch=8, spitch=8, nfx=-0.52, nfa=30, nfz=0.15, ffx=0.48, ffz=0.14, ffa=-8, nhx=0.24, nhz=0.30, nel=-170, wa=58, sa=0)),
    (4, pose(_down, sqx=1.04, sqz=0.96)),
    (10, pose(_down, hz=0.70, nhz=-0.36, wa=-38)),
    (22, pose(hz=0.82, hpitch=14, spitch=16, nfx=-0.44, nfa=20, nfz=0.13, ffx=0.36, nhx=0.26, nhz=-0.44, wa=-56, fhx=0.32, fhz=-0.36, sa=-4)),
    (34, pose()),
], frames(4, 6, 6, 6, 6, 6), events={"hit": 4}))

# shield bash: he sinks behind it, then drives it forward with a long step
_push = dict(BASE, hz=0.76, hyaw=16, syaw=26, hpitch=22, spitch=14, kpitch=2, kyaw=20, nfx=-0.70, nfa=46, nfz=0.18, ffx=0.50, nhx=-0.36, nhz=-0.30, nhy=-0.30, nel=-170, wa=-150, fhx=0.60, fhz=-0.22, fhy=0.06, fel=-90, sa=-8, sy=14)
add(Clip("bash", [
    (0, pose(hz=0.80, hpitch=12, spitch=16, syaw=0, kpitch=8, nfx=-0.34, nfa=8, ffx=0.20, nhx=-0.10, nhz=-0.42, wa=-110, fhx=0.24, fhz=-0.34, sa=8, sy=24)),
    (8, pose(hz=0.74, hpitch=8, spitch=20, syaw=-10, hyaw=30, kpitch=10, nfx=-0.42, nfa=14, nfz=0.12, ffx=0.14, ffz=0.16, ffa=-6, nhx=-0.16, nhz=-0.38, wa=-126, fhx=0.17, fhz=-0.32, sa=12, sy=26)),
    (20, pose(_push, sqx=1.0)),
    (38, pose(hz=0.88, hpitch=10, spitch=10, nfx=-0.40, nfa=16, nfz=0.12, ffx=0.32, nhx=-0.14, nhz=-0.46, wa=-86, fhx=0.46, fhz=-0.36, sa=0)),
], frames(8, 12, 18, 10), events={"hit": 20}))

add(Clip("block", [
    (0, pose(hz=0.80, hpitch=-2, spitch=10, syaw=0, kpitch=12, nfx=-0.44, nfa=6, ffx=0.20, nhx=-0.16, nhz=-0.44, wa=-104, fhx=0.26, fhz=-0.24, sa=10, sy=24)),
], frames(15)))

add(Clip("hurt", [
    (0, pose(hz=0.90, hyaw=34, syaw=26, hpitch=-14, spitch=-10, kpitch=-18, nfx=-0.34, ffx=0.32, ffz=0.18, ffa=-14, nhx=-0.12, nhz=-0.34, wa=-128, fhx=0.44, fhz=-0.20, sa=14, sy=44)),
    (5, pose(hz=0.91, hyaw=30, syaw=18, hpitch=-4, spitch=0, kpitch=-2, nfx=-0.32, ffx=0.30, ffz=0.12, ffa=-6, nhx=-0.10, nhz=-0.44, wa=-96, fhx=0.40, fhz=-0.30, sa=8, sy=32)),
], frames(5, 7)))
add(Clip("hurt2", [                                             # a low blow folds him over the edge of the shield
    (0, pose(hz=0.82, hx=-0.10, hyaw=30, syaw=0, hpitch=26, spitch=24, kpitch=34, nfx=-0.44, nfa=10, nfz=0.12, ffx=0.18, nhx=0.20, nhz=-0.42, wa=-50, fhx=0.44, fhz=-0.40, sa=-12, sy=34)),
    (5, pose(hz=0.87, hx=-0.05, hyaw=28, syaw=6, hpitch=14, spitch=16, kpitch=20, nfx=-0.36, ffx=0.20, nhx=0.06, nhz=-0.48, wa=-60, fhx=0.40, fhz=-0.40, sa=-4, sy=26)),
], frames(5, 7)))

# guard broken: the shield is torn aside, one knee goes down
add(Clip("stagger", [
    (0, pose(hz=0.86, hyaw=40, syaw=36, hpitch=-18, spitch=-14, kpitch=-22, nfx=-0.42, ffx=0.36, ffz=0.22, ffa=-20, nhx=-0.30, nhz=-0.20, wa=-150, fhx=0.50, fhz=0.10, fhy=0.24, fel=-50, sa=34, sy=60, sz=0.02)),
    (6, pose(hz=0.60, hyaw=30, syaw=16, hpitch=18, spitch=20, kpitch=26, nfx=-0.30, nfa=70, nfz=0.12, nk=-30, ffx=0.32, nhx=0.12, nhz=-0.54, wa=-18, fhx=0.42, fhz=-0.44, fhy=0.24, sa=-20, sy=50, sz=0.11)),
], frames(6, 8)))
_kneel = dict(hz=0.57, hyaw=30, syaw=16, hpitch=20, spitch=24, kpitch=32, nfx=-0.30, nfa=74, nfz=0.12, nk=-30, ffx=0.32, nhx=0.13, nhz=-0.56, wa=-14, fhx=0.42, fhz=-0.46, fhy=0.24, sa=-24, sy=50, sz=0.12)
add(Clip("stunned", [
    (0, pose(**_kneel)),
    (14, pose(**dict(_kneel, hz=0.575, spitch=19, kpitch=16, kroll=14, kyaw=40, sroll=3, nhx=0.10)), "hold"),
    (28, pose(**dict(_kneel, hz=0.565, spitch=22, kpitch=22, kroll=-12, kyaw=10, sroll=-3, nhx=0.15)), "hold"),
], frames(14, 14, 14), loop=True))

add(Clip("death", [
    (0, pose(hz=0.88, hyaw=38, syaw=34, hpitch=-24, spitch=-20, kpitch=-28, nfx=-0.30, ffx=0.34, ffz=0.26, ffa=-24, nhx=-0.36, nhz=0.02, nhy=-0.34, nel=-200, wa=140, fhx=0.44, fhz=0.16, fhy=0.26, fel=-40, sa=40, sy=60)),
    (6, pose(hz=0.70, hyaw=36, syaw=26, hpitch=-34, spitch=-16, kpitch=-20, nfx=-0.02, nfz=0.12, ffx=0.52, ffz=0.24, ffa=-34, nhx=-0.40, nhz=-0.20, nhy=-0.36, nel=-190, wa=170, fhx=0.40, fhz=0.14, fhy=0.28, fel=-40, sa=58, sy=60)),
    (13, pose(hz=0.40, hyaw=34, syaw=20, hpitch=-58, spitch=-12, kpitch=-8, hx=-0.10, nfx=0.36, nfz=0.12, nfa=-10, ffx=0.62, ffz=0.16, ffa=-40, nhx=-0.42, nhz=-0.36, nhy=-0.34, nel=-190, wa=180, fhx=0.36, fhz=0.20, fhy=0.28, fel=-20, sa=78, sy=60)),
    (20, pose(hz=0.20, hyaw=32, syaw=16, hpitch=-82, spitch=-6, kpitch=-4, hx=-0.16, nfx=0.44, nfz=0.12, nfa=-14, nk=40, ffx=0.70, ffz=0.12, ffa=-60, nhx=-0.44, nhz=-0.10, nhy=-0.34, nel=60, wa=178, fhx=0.42, fhz=0.24, fhy=0.24, fel=60, sa=88, sy=60)),
], frames(6, 7, 7, 40)))
