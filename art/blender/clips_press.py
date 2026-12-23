"""Press Walker. Everything takes long to start and cannot be stopped. The ground should seem to give under each step."""
import math

from clips_hero import frames
from rig import DEFAULT, Clip, periodic

BASE = dict(hz=0.90, hyaw=54, hpitch=4, spitch=12, syaw=2, nfx=-0.30, ffx=0.28, nfz=0.10, ffz=0.10, nfy=-0.14, ffy=0.14, nhx=-0.30, nhz=-0.80, nhy=-0.46, nel=-170, wa=-90,
            fhx=0.60, fhz=-0.46, fhy=0.24, fel=-100)
CLIPS = {}


def add(c):
    CLIPS[c.name] = c


def pose(base=BASE, **k):
    return {**DEFAULT, **base, **k}


add(Clip("idle", [(0, pose())], frames(60), loop=True))


def _walk(t):
    u = t / 64.0
    foot = [(0.00, 0.34, 0.14, -14), (0.10, 0.24, 0.10, 0), (0.30, -0.04, 0.10, 0), (0.52, -0.34, 0.12, 16), (0.62, -0.34, 0.24, 34), (0.76, -0.02, 0.30, 16), (0.90, 0.30, 0.24, -6)]
    nx, nz, na = periodic(foot, u)
    fx, fz, fa = periodic(foot, u + 0.5)
    s, s2 = math.sin(math.tau * u), math.sin(2 * math.tau * u + 0.8)
    return pose(hz=0.875 + 0.030 * s2, hyaw=52 + 5 * s, hroll=-4 * s, syaw=4 - 10 * s, sroll=6 * s, hpitch=7, spitch=13 + 2 * s2, nfx=nx, nfz=nz, nfa=na, ffx=fx, ffz=fz, ffa=fa,
                nhx=-0.28 - 0.20 * s, nhz=-0.78 + 0.03 * abs(s), fhx=0.58 + 0.12 * s, fhz=-0.46)


add(Clip("walk", [], frames(*[4] * 16), loop=True, func=_walk))

# 40 ticks to turn round, and the ground hears every one of them
add(Clip("turn", [
    (0, pose(hz=0.88, hyaw=66, syaw=8, nfx=-0.30, nfy=-0.05, ffx=0.28, ffy=0.08, ffz=0.18, ffa=10, nhx=-0.38, nhz=-0.78, nhy=-0.36, fhx=0.64, fhz=-0.44, fhy=0.04)),
    (10, pose(hz=0.86, hyaw=86, syaw=5, nfx=-0.25, nfy=-0.02, ffx=0.25, ffy=0.03, ffz=0.10, nhx=-0.55, nhz=-0.76, nhy=-0.16, fhx=0.62, fhz=-0.48, fhy=-0.10)),
    (20, pose(hz=0.88, hyaw=104, syaw=3, nfx=-0.24, nfy=0.04, nfz=0.20, nfa=12, ffx=0.24, ffy=-0.05, nhx=-0.50, nhz=-0.78, nhy=0.04, fhx=0.54, fhz=-0.48, fhy=-0.28)),
    (30, pose(hz=0.87, hyaw=120, syaw=1, nfx=-0.26, nfy=0.08, nfz=0.10, ffx=0.27, ffy=-0.09, nhx=-0.26, nhz=-0.78, nhy=0.20, fhx=0.38, fhz=-0.48, fhy=-0.40)),
], frames(10, 10, 10, 10)))

# 48 ticks: he sinks, heaves the press up behind him, and hangs there
_top = dict(BASE, hz=0.93, hyaw=50, syaw=14, hpitch=-8, spitch=-10, nfx=-0.46, nfa=12, nfz=0.12, ffx=0.42, ffz=0.10, nhx=-0.66, nhz=0.52, nhy=-0.30, nel=-190, wa=120, fhx=0.76, fhz=-0.22, fel=-80)
add(Clip("windup", [
    (0, pose(hz=0.78, hpitch=12, spitch=18, syaw=-4, nhx=-0.18, nhz=-0.84, fhx=0.52, fhz=-0.48, nfx=-0.36, ffx=0.32)),
    (10, pose(_top, hz=0.88, hpitch=-2, spitch=0, syaw=16, nhx=-0.92, nhz=-0.06, nel=-120, wa=170)),
    (18, pose(_top)),
    (30, pose(_top, hz=0.95, hpitch=-14, nhx=-0.76, nhz=0.46, ffx=0.46, ffz=0.18, ffa=-12)),
], frames(5, 5, 4, 4, 6, 6, 60)))
_pit = dict(BASE, hz=0.62, hyaw=30, syaw=-18, hpitch=22, spitch=24, nfx=-0.56, nfa=34, nfz=0.15, ffx=0.40, nhx=0.56, nhz=-0.56, nhy=-0.36, nel=-60, wa=-80, fhx=0.20, fhz=-0.02, fhy=0.42, fel=160)
add(Clip("slam", [
    (0, pose(_top, hz=0.86, hyaw=40, syaw=0, hpitch=10, spitch=6, nfx=-0.52, nfa=26, nfz=0.14, ffx=0.50, ffz=0.14, ffa=-8, nhx=0.16, nhz=0.66, nel=-160, wa=40, fhx=0.52, fhz=-0.20)),
    (4, pose(_pit)),
    (14, pose(_pit), "hold"),
    (32, pose(hz=0.76, hyaw=44, hpitch=16, spitch=20, syaw=-6, nhx=0.20, nhz=-0.76, nfx=-0.42, nfa=16, nfz=0.12, ffx=0.36, fhx=0.44, fhz=-0.38)),
    (46, pose()),
], frames(4, 18, 10, 7, 7), events={"hit": 4}))

# whoever stands too close gets the back of it
add(Clip("sweep", [
    (0, pose(hz=0.82, hyaw=40, syaw=-20, hpitch=10, spitch=14, nfx=-0.38, nfa=10, ffx=0.34, nhx=0.24, nhz=-0.56, nhy=-0.30, nel=-90, wa=-150, fhx=0.40, fhz=-0.40)),
    (8, pose(hz=0.76, hyaw=30, syaw=-34, hpitch=14, spitch=18, nfx=-0.40, nfa=14, ffx=0.34, nhx=0.42, nhz=-0.36, nhy=-0.10, nel=-90, wa=-170, fhx=0.30, fhz=-0.36)),
    (17, pose(hz=0.74, hyaw=26, syaw=-42, hpitch=16, spitch=20, nfx=-0.41, nfa=16, ffx=0.33, nhx=0.38, nhz=-0.30, nhy=0.02, nel=-90, wa=-180, fhx=0.26, fhz=-0.34)),
    (26, pose(hz=0.84, hyaw=54, syaw=16, hpitch=4, spitch=6, nfx=-0.46, nfa=16, nfz=0.12, ffx=0.42, nhx=0.42, nhz=-0.12, nhy=-0.72, nel=-140, wa=0, fhx=0.40, fhz=-0.40)),
    (34, pose(hz=0.86, hyaw=62, syaw=30, hpitch=0, spitch=2, nfx=-0.44, ffx=0.40, nhx=-0.80, nhz=-0.10, nhy=-0.46, nel=-120, wa=60, fhx=0.62, fhz=-0.36)),
    (50, pose()),
], frames(8, 9, 9, 8, 8, 8), events={"hit": 26}))

add(Clip("hurt", [(0, pose(hz=0.88, hyaw=60, syaw=10, hpitch=-10, spitch=-2, nfx=-0.36, ffx=0.34, ffz=0.16, ffa=-12, nhx=-0.50, nhz=-0.70, fhx=0.72, fhz=-0.14, fel=-60))], frames(12)))
_kneel = dict(hz=0.54, hyaw=46, syaw=0, hpitch=24, spitch=26, nfx=-0.38, nfa=64, nfz=0.13, nk=-34, ffx=0.36, nhx=0.16, nhz=-0.74, fhx=0.52, fhz=-0.54)
add(Clip("stagger", [
    (0, pose(hz=0.80, hyaw=62, syaw=10, hpitch=-16, spitch=-8, nfx=-0.46, nfa=10, ffx=0.40, ffz=0.22, ffa=-18, nhx=-0.66, nhz=-0.54, fhx=0.76, fhz=0.08, fel=-40)),
    (7, pose(hz=0.68, hyaw=52, syaw=2, hpitch=10, spitch=12, nfx=-0.42, nfa=36, nfz=0.15, ffx=0.38, nhx=-0.20, nhz=-0.70, fhx=0.70, fhz=-0.26, fel=-60)),
], frames(7, 6)))
add(Clip("stunned", [
    (0, pose(**_kneel)),
    (18, pose(**dict(_kneel, hz=0.55, hpitch=20, spitch=22, sroll=5, syaw=6, nhx=0.12, fhx=0.56, fhz=-0.50)), "hold"),
    (36, pose(**dict(_kneel, hz=0.535, hpitch=23, spitch=24, sroll=-5, syaw=-6, nhx=0.19, fhx=0.49, fhz=-0.56)), "hold"),
], frames(18, 18, 18), loop=True))
# the light comes back on, and it pushes itself up on the fist
add(Clip("rise", [
    (0, pose(hz=0.66, hyaw=44, syaw=-8, hpitch=24, spitch=24, nfx=-0.40, nfa=32, nfz=0.14, ffx=0.36, nhx=0.36, nhz=-0.62, nhy=-0.36, fhx=0.34, fhz=-0.46)),
    (9, pose(hz=0.80, hyaw=50, syaw=0, hpitch=10, spitch=14, nfx=-0.38, nfa=10, ffx=0.34, nhx=-0.02, nhz=-0.76, fhx=0.50, fhz=-0.44)),
], frames(9, 9)))
