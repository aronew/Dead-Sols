"""Wire Jack. Never stands straight, never stands still: low, springy, always half a step away from you."""
import math

from clips_hero import frames
from rig import DEFAULT, Clip, periodic

BASE = dict(hz=0.80, hyaw=30, hpitch=16, spitch=18, syaw=12, kpitch=2, kyaw=26, nfx=-0.34, nfa=6, ffx=0.30, nfz=0.11, ffz=0.10, nhx=-0.06, nhz=-0.36, nhy=-0.34, nel=-170, wa=-40, wy=10,
            fhx=0.36, fhz=-0.34, fhy=0.16, fel=-110)
CLIPS = {}


def add(c):
    CLIPS[c.name] = c


def pose(base=BASE, **k):
    return {**DEFAULT, **base, **k}


add(Clip("idle", [(0, pose())], frames(60), loop=True))


def _walk(t):                                                   # a loping run, body low, arms wide
    u = t / 32.0
    foot = [(0.00, 0.48, 0.16, -18), (0.10, 0.24, 0.10, 0), (0.24, -0.12, 0.10, 6), (0.38, -0.50, 0.20, 44), (0.50, -0.62, 0.40, 74), (0.64, -0.28, 0.46, 62), (0.78, 0.26, 0.38, 16), (0.90, 0.54, 0.26, -12)]
    nx, nz, na = periodic(foot, u)
    fx, fz, fa = periodic(foot, u + 0.5)
    s, s2 = math.sin(math.tau * u), math.sin(2 * math.tau * u)
    return pose(hz=0.85 + 0.045 * math.sin(2 * math.tau * u - 0.9), hyaw=26 + 8 * s, syaw=10 - 18 * s, hpitch=24, spitch=18 + 2 * s2, kpitch=4, nfx=nx, nfz=nz, nfa=na, ffx=fx, ffz=fz, ffa=fa, nk=10, fk=10,
                nhx=-0.10 - 0.30 * s, nhz=-0.30 + 0.06 * abs(s), wa=-60 - 60 * s, fhx=0.14 + 0.34 * s, fhz=-0.28 + 0.05 * abs(s), fel=-140)


add(Clip("walk", [], frames(*[2] * 16), loop=True, func=_walk))

add(Clip("turn", [                                              # a spin on the ball of the foot
    (0, pose(hz=0.78, hyaw=74, syaw=22, kyaw=108, hpitch=8, spitch=14, nfx=-0.24, nfy=-0.04, ffx=0.24, ffy=0.02, ffz=0.16, ffa=16, nhx=-0.32, nhz=-0.30, nhy=-0.16, wa=-110, fhx=0.42, fhz=-0.22, fhy=-0.02)),
    (5, pose(hz=0.80, hyaw=122, syaw=16, kyaw=146, hpitch=-4, spitch=-8, nfx=-0.28, nfy=0.06, nfz=0.16, nfa=16, ffx=0.26, ffy=-0.06, nhx=-0.40, nhz=-0.32, nhy=0.08, wa=-140, fhx=0.18, fhz=-0.26, fhy=-0.26)),
], frames(5, 4)))

# the wire goes round over his head; the game draws it from the hand
_whirl = dict(BASE, hz=0.86, hyaw=38, syaw=38, hpitch=-4, spitch=-2, kpitch=2, kyaw=26, nfx=-0.44, nfa=10, nfz=0.12, ffx=0.36, nhx=-0.38, nhz=0.38, nhy=-0.24, nel=-200, wa=80, fhx=0.50, fhz=-0.10, fel=-80)
_low = pose(hz=0.68, hpitch=22, spitch=24, syaw=24, nhx=-0.44, nhz=-0.18, nel=-190, wa=-150, fhx=0.38, fhz=-0.32, nfx=-0.32, ffx=0.32)
add(Clip("windup", [
    (0, _low),
    (3, pose(_whirl, hz=0.76, hpitch=10, spitch=12, syaw=32, nhx=-0.46, nhz=0.12, nel=-195, wa=170, fhx=0.44, fhz=-0.22)),
    (6, pose(_whirl), "hold"),
    (12, pose(_whirl, nhx=-0.27, nhz=0.45, wa=60, hz=0.845), "hold"),
    (18, pose(_whirl), "hold"),
    (24, pose(_whirl, nhx=-0.50, nhz=0.14, wa=150, syaw=48, hz=0.78, hpitch=-10, ffz=0.16, ffa=-12, ffx=0.42), "hold"),
], frames(3, 3, 6, 6, 6, 60)))
_fling = dict(BASE, hz=0.58, hyaw=20, syaw=-26, hpitch=26, spitch=14, kpitch=2, kyaw=20, nfx=-0.86, nfa=52, nfz=0.19, ffx=0.66, nhx=0.58, nhz=0.02, nhy=-0.04, nel=-110, wa=4, wy=0, fhx=-0.54, fhz=-0.04, fhy=0.20, fel=-160)
add(Clip("throw", [
    (0, pose(_whirl, hz=0.72, hyaw=26, syaw=4, hpitch=12, spitch=8, nfx=-0.60, nfa=34, nfz=0.16, ffx=0.56, ffz=0.14, ffa=-8, nhx=0.24, nhz=0.34, nel=-170, wa=48, fhx=0.10, fhz=-0.18)),
    (3, pose(_fling)),
    (12, pose(_fling, hz=0.66, hpitch=18, spitch=12, syaw=-10, nfx=-0.70, nfa=36, nfz=0.16, ffx=0.58, nhx=0.52, nhz=-0.10, wa=-8, fhx=-0.26, fhz=-0.20)),
], frames(3, 9, 60), events={"hit": 3}))
# both hands on the wire
add(Clip("reel", [
    (0, pose(hz=0.70, hyaw=30, syaw=24, hpitch=-6, spitch=0, kpitch=4, nfx=-0.44, ffx=0.50, ffz=0.12, ffa=-10, nhx=0.20, nhz=-0.12, nel=-150, wa=6, fhx=0.42, fhz=-0.14, fhy=0.0)),
    (3, pose(hz=0.68, hyaw=32, syaw=34, hpitch=-10, spitch=-2, kpitch=4, nfx=-0.42, ffx=0.51, ffz=0.12, ffa=-12, nhx=-0.04, nhz=-0.10, nel=-170, wa=5, fhx=0.44, fhz=-0.10, fhy=0.0), "hold"),
    (6, pose(hz=0.66, hyaw=34, syaw=40, hpitch=-14, spitch=-4, kpitch=4, nfx=-0.40, ffx=0.52, ffz=0.13, ffa=-14, nhx=-0.26, nhz=-0.10, nel=-190, wa=4, fhx=0.34, fhz=-0.10, fhy=0.0), "hold"),
    (9, pose(hz=0.68, hyaw=30, syaw=16, hpitch=-10, spitch=-2, kpitch=4, nfx=-0.42, ffx=0.51, ffz=0.12, ffa=-12, nhx=0.10, nhz=-0.24, nel=-150, wa=5, fhx=0.16, fhz=-0.12, fhy=0.0), "hold"),
], frames(3, 3, 3, 3), loop=True))
add(Clip("hop", [
    (0, _low),
    (4, pose(hz=0.98, hpitch=4, spitch=14, kpitch=10, nfx=-0.20, nfz=0.46, nfa=60, ffx=0.36, ffz=0.34, ffa=10, nk=14, fk=14, nhx=-0.10, nhz=-0.02, wa=60, fhx=0.44, fhz=0.04, fel=-60)),
    (14, pose(hz=0.96, hpitch=12, spitch=20, kpitch=8, nfx=-0.26, nfz=0.32, nfa=40, ffx=0.32, ffz=0.24, ffa=0, nhx=-0.20, nhz=0.06, wa=80, fhx=0.44, fhz=0.12, fel=-50)),
], frames(4, 10, 60)))
_kick = dict(BASE, hz=0.92, hyaw=44, syaw=-6, hpitch=-30, spitch=-6, kpitch=-4, kyaw=30, nfx=-0.10, nfz=0.10, nfa=0, ffx=0.98, ffz=0.86, ffa=-62, fk=30, nhx=-0.36, nhz=-0.20, nel=-190, wa=-150, fhx=-0.10, fhz=-0.30, fhy=0.30)
add(Clip("kick", [
    (0, pose(hz=0.84, hyaw=30, hpitch=-4, spitch=10, nfx=-0.16, ffx=0.24, ffz=0.52, ffa=30, fk=20, nhx=-0.10, nhz=-0.24, fhx=0.32, fhz=-0.20)),
    (6, pose(_kick, ffx=0.60, ffz=0.72, ffa=-20, hpitch=-18)),
    (10, pose(_kick, sqx=1.03)),
    (18, pose(_kick, hz=0.88, hyaw=36, hpitch=-12, spitch=2, ffx=0.52, ffz=0.50, ffa=-10, fk=24, nhx=-0.20, nhz=-0.26, fhx=0.14, fhz=-0.30), "hold"),
    (22, pose(), "hold"),
], frames(6, 4, 8, 4, 6), events={"hit": 10}))
add(Clip("hurt", [
    (0, pose(hz=0.84, hyaw=38, syaw=26, hpitch=-14, spitch=-10, kpitch=-18, nfx=-0.34, ffx=0.32, ffz=0.20, ffa=-18, nhx=-0.26, nhz=-0.10, wa=-160, fhx=0.42, fhz=0.04, fel=-50)),
    (5, pose(hz=0.81, hyaw=34, syaw=18, hpitch=2, spitch=6, kpitch=-4, nfx=-0.36, ffx=0.32, ffz=0.13, ffa=-6, nhx=-0.18, nhz=-0.26, wa=-100, fhx=0.40, fhz=-0.18, fel=-80)),
], frames(5, 7)))
add(Clip("hurt2", [
    (0, pose(hz=0.74, hx=-0.10, hyaw=34, syaw=0, hpitch=36, spitch=34, kpitch=46, nfx=-0.44, nfa=14, nfz=0.13, ffx=0.20, nhx=0.26, nhz=-0.40, nel=-140, wa=-70, fhx=0.40, fhz=-0.36, fel=-120)),
    (5, pose(hz=0.77, hx=-0.05, hyaw=32, hpitch=24, spitch=26, kpitch=26, nfx=-0.38, nfa=8, ffx=0.24, nhx=0.08, nhz=-0.42, wa=-50, fhx=0.38, fhz=-0.38)),
], frames(5, 7)))
add(Clip("stagger", [
    (0, pose(hz=0.80, hyaw=40, syaw=34, hpitch=-20, spitch=-14, kpitch=-24, nfx=-0.40, ffx=0.34, ffz=0.24, ffa=-22, nhx=-0.34, nhz=0.02, wa=150, fhx=0.44, fhz=0.18, fel=-40)),
    (6, pose(hz=0.54, hyaw=30, syaw=10, hpitch=24, spitch=26, kpitch=30, nfx=-0.36, nfa=74, nfz=0.12, nk=-30, ffx=0.28, nhx=0.24, nhz=-0.48, wa=-60, fhx=0.18, fhz=-0.40, fhy=0.06)),
], frames(6, 8)))
_kneel = dict(hz=0.52, hyaw=30, syaw=10, hpitch=26, spitch=32, kpitch=40, nfx=-0.36, nfa=76, nfz=0.12, nk=-30, ffx=0.28, nhx=0.25, nhz=-0.50, wa=-60, fhx=0.17, fhz=-0.42, fhy=0.06)
add(Clip("stunned", [
    (0, pose(**_kneel)),
    (14, pose(**dict(_kneel, hz=0.525, spitch=27, kpitch=24, kroll=14, kyaw=44, sroll=3)), "hold"),
    (28, pose(**dict(_kneel, hz=0.515, spitch=30, kpitch=30, kroll=-12, kyaw=12, sroll=-3)), "hold"),
], frames(14, 14, 14), loop=True))
add(Clip("death", [
    (0, pose(hz=0.90, hyaw=44, syaw=36, hpitch=-26, spitch=-24, kpitch=-34, nfx=-0.24, nfz=0.12, ffx=0.36, ffz=0.32, ffa=-26, nhx=-0.40, nhz=0.16, nel=-200, wa=150, fhx=0.40, fhz=0.26, fel=-30)),
    (5, pose(hz=0.78, hyaw=42, syaw=30, hpitch=-44, spitch=-18, kpitch=-24, nfx=0.04, nfz=0.18, ffx=0.60, ffz=0.40, ffa=-40, nhx=-0.44, nhz=0.06, nel=-190, wa=170, fhx=0.38, fhz=0.28, fel=-20)),
    (11, pose(hz=0.44, hx=-0.08, hyaw=38, syaw=24, hpitch=-64, spitch=-10, kpitch=-10, nfx=0.34, nfz=0.16, nfa=-14, nk=30, ffx=0.66, ffz=0.30, ffa=-46, nhx=-0.44, nhz=-0.22, nel=-190, wa=180, fhx=0.30, fhz=0.34, fel=0)),
    (18, pose(hz=0.17, hx=-0.14, hyaw=34, syaw=20, hpitch=-84, spitch=-4, kpitch=-2, nfx=0.34, nfz=0.12, nfa=-8, nk=70, ffx=0.74, ffz=0.11, ffa=-64, nhx=-0.40, nhz=0.12, nhy=-0.34, nel=60, wa=170, fhx=0.36, fhz=0.30, fhy=0.22, fel=60)),
], frames(5, 6, 7, 40)))
