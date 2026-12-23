"""Reed Archer. Calm and exact: every shot is the same slow draw, one held breath, and a snap. The bow is in the far hand (wa: where the arrow points)."""
import math

from clips_hero import frames
from rig import DEFAULT, Clip, periodic

BASE = dict(hz=0.945, hyaw=42, hpitch=2, spitch=5, syaw=4, kpitch=8, kyaw=26, nfx=-0.20, ffx=0.20, nfz=0.10, ffz=0.10, nhx=-0.16, nhz=-0.42, nhy=-0.24, nel=-150, wa=-24, wy=0,
            fhx=0.34, fhz=-0.40, fhy=0.06, fel=-110)
CLIPS = {}


def add(c):
    CLIPS[c.name] = c


def pose(base=BASE, **k):
    return {**DEFAULT, **base, **k}


add(Clip("idle", [(0, pose())], frames(60), loop=True))


def _walk(t):
    u = t / 40.0
    foot = [(0.00, 0.34, 0.13, -16), (0.12, 0.20, 0.10, 0), (0.30, -0.08, 0.10, 0), (0.48, -0.36, 0.15, 30), (0.60, -0.36, 0.24, 52), (0.74, -0.06, 0.25, 28), (0.88, 0.28, 0.19, -8)]
    nx, nz, na = periodic(foot, u)
    fx, fz, fa = periodic(foot, u + 0.5)
    s, s2 = math.sin(math.tau * u), math.sin(2 * math.tau * u + 0.6)
    return pose(hz=0.925 + 0.020 * s2, hyaw=36 + 6 * s, syaw=4 - 10 * s, hpitch=6, spitch=8, kpitch=8 - s2, nfx=nx, nfz=nz, nfa=na, ffx=fx, ffz=fz, ffa=fa,
                nhx=-0.10 - 0.20 * s, nhz=-0.44 + 0.03 * abs(s), fhx=0.33 + 0.08 * s, fhz=-0.40, wa=-26 - 6 * s)


add(Clip("walk", [], frames(*[3, 2] * 8), loop=True, func=_walk))

add(Clip("turn", [
    (0, pose(hz=0.93, hyaw=78, syaw=10, kyaw=112, kpitch=6, nfx=-0.17, nfy=-0.03, ffx=0.17, ffy=0.02, ffz=0.15, ffa=12, nhx=-0.24, nhy=-0.14, fhx=0.32, fhz=-0.40, fhy=-0.10, wa=-50)),
    (6, pose(hz=0.935, hyaw=122, syaw=8, kyaw=148, kpitch=8, nfx=-0.18, nfy=0.07, nfz=0.14, nfa=10, ffx=0.17, ffy=-0.07, nhx=-0.10, nhy=0.10, fhx=-0.14, fhz=-0.42, fhy=-0.26, wa=-128)),
], frames(6, 6)))


def _aim(pull, a, **k):
    """Both hands on the line of the arrow, `a` degrees up. pull: how far the string is drawn, 0 to 1."""
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    ox, oz = 0.02, 0.02                                          # the middle of the line, just under the chin
    fx, nx = 0.545, 0.33 - 0.55 * pull
    base = dict(BASE, hz=0.875, hyaw=58, syaw=8 + 10 * pull, hpitch=-a * 0.30, spitch=-a * 0.35, kpitch=2 - a * 0.7, kyaw=16, nfx=-0.44, nfa=0, nfz=0.10, ffx=0.40, wa=a, wy=0,
                fhx=ox + fx * c, fhz=oz + fx * s, fhy=0.0, fel=-120, nhx=ox + nx * c, nhz=oz + nx * s, nhy=-0.08 - 0.05 * pull, nel=176 + a * 0.5)
    return {**DEFAULT, **base, **k}


# 42 ticks from the first move to the loose
add(Clip("draw", [
    (0, pose(hz=0.88, hyaw=50, spitch=8, syaw=8, nfx=-0.34, ffx=0.32, nhx=0.12, nhz=-0.26, nhy=-0.20, fhx=0.40, fhz=-0.24, wa=-14)),
    (8, _aim(0.10, 0)),
    (15, _aim(0.62, 0)),
    (22, _aim(1.00, 0)),
], frames(4, 4, 4, 3, 3, 4, 60)))
add(Clip("drawlow", [
    (0, pose(hz=0.88, hyaw=50, spitch=8, syaw=8, nfx=-0.34, ffx=0.32, nhx=0.12, nhz=-0.26, nhy=-0.20, fhx=0.40, fhz=-0.24, wa=-14)),
    (8, _aim(0.35, -30)),
    (18, _aim(1.00, -30)),
], frames(8, 10, 60)))
_open = dict(nhx=-0.62, nhz=0.16, nhy=-0.20, nel=-160)
add(Clip("shoot", [
    (0, _aim(1.0, 0, syaw=24, **_open)),
    (14, _aim(0.6, 0, hz=0.90, nhx=-0.44, nhz=-0.10, nhy=-0.26, nel=-150, fhz=-0.10, wa=-8)),
], frames(7, 7, 10), events={"hit": 0}))
add(Clip("shootlow", [
    (0, _aim(1.0, -30, syaw=24, nhx=-0.54, nhz=0.36, nhy=-0.20, nel=-160)),
    (14, _aim(0.6, 0, hz=0.90, nhx=-0.44, nhz=-0.10, nhy=-0.26, nel=-150, fhz=-0.10, wa=-8), "hold"),
], frames(14, 10), events={"hit": 0}))
add(Clip("hop", [
    (0, pose(hz=1.00, hyaw=46, hpitch=-6, spitch=4, nfx=-0.30, nfz=0.36, nfa=48, ffx=0.26, ffz=0.44, ffa=20, nk=14, fk=14, nhx=-0.36, nhz=-0.06, fhx=0.42, fhz=-0.12, wa=10)),
    (10, pose(hz=0.98, hyaw=46, hpitch=8, spitch=10, nfx=-0.34, nfz=0.24, nfa=24, ffx=0.30, ffz=0.22, ffa=-4, nhx=-0.42, nhz=0.08, fhx=0.46, fhz=0.00, wa=20)),
], frames(10, 60)))
# too close: the bow becomes a staff
add(Clip("strike", [
    (0, pose(hz=0.86, hyaw=66, syaw=30, hpitch=-4, spitch=0, nfx=-0.40, ffx=0.34, nhx=-0.10, nhz=-0.24, fhx=-0.10, fhz=0.24, fhy=0.10, fel=70, wa=150)),
    (9, pose(hz=0.82, hyaw=48, syaw=8, hpitch=8, spitch=8, nfx=-0.48, nfa=18, nfz=0.13, ffx=0.42, ffz=0.14, ffa=-8, nhx=-0.20, nhz=-0.22, fhx=0.34, fhz=0.26, fhy=0.02, fel=-30, wa=62)),
    (12, pose(hz=0.74, hyaw=22, syaw=-24, hpitch=20, spitch=20, nfx=-0.56, nfa=34, nfz=0.15, ffx=0.48, nhx=-0.30, nhz=-0.20, nhy=-0.30, fhx=0.60, fhz=-0.16, fhy=-0.04, fel=-110, wa=-56)),
    (24, pose(hz=0.86, hyaw=34, hpitch=8, spitch=10, nfx=-0.36, nfa=8, ffx=0.32, fhx=0.44, fhz=-0.38, wa=-40)),
], frames(9, 3, 12, 10), events={"hit": 12}))
add(Clip("hurt", [(0, pose(hz=0.92, hyaw=50, syaw=20, hpitch=-14, spitch=-10, kpitch=-14, nfx=-0.32, ffx=0.32, ffz=0.18, ffa=-16, nhx=-0.34, nhz=-0.12, fhx=0.42, fhz=-0.04, fel=-50, wa=16)),
                  (5, pose(hz=0.93, hyaw=46, syaw=12, hpitch=-4, spitch=0, kpitch=0, nfx=-0.28, ffx=0.26, ffz=0.12, ffa=-6, nhx=-0.26, nhz=-0.30, fhx=0.38, fhz=-0.26, fel=-80, wa=-6))], frames(5, 7)))
add(Clip("hurt2", [
    (0, pose(hz=0.84, hx=-0.10, hyaw=48, syaw=-6, hpitch=28, spitch=28, kpitch=40, nfx=-0.38, nfa=8, ffx=0.18, nhx=0.16, nhz=-0.42, nhy=-0.24, wa=-44, fhx=0.44, fhz=-0.40)),
    (5, pose(hz=0.89, hx=-0.05, hyaw=44, hpitch=15, spitch=16, kpitch=22, nfx=-0.30, ffx=0.20, nhx=0.0, nhz=-0.44, wa=-32, fhx=0.38, fhz=-0.42)),
], frames(5, 7)))
add(Clip("stagger", [
    (0, pose(hz=0.92, hyaw=50, syaw=20, hpitch=-14, spitch=-10, kpitch=-14, nfx=-0.32, ffx=0.32, ffz=0.18, ffa=-16, nhx=-0.34, nhz=-0.12, fhx=0.42, fhz=-0.04, fel=-50, wa=16)),
], frames(7)))
_kneel = dict(hz=0.56, hyaw=38, syaw=4, hpitch=22, spitch=26, kpitch=32, nfx=-0.36, nfa=74, nfz=0.12, nk=-30, ffx=0.28, nhx=0.10, nhz=-0.50, fhx=0.36, fhz=-0.34, wa=8)
add(Clip("stunned", [
    (0, pose(**_kneel)),
    (14, pose(**dict(_kneel, hz=0.565, spitch=21, kpitch=16, kroll=14, kyaw=44, sroll=3)), "hold"),
    (28, pose(**dict(_kneel, hz=0.555, spitch=24, kpitch=22, kroll=-12, kyaw=10, sroll=-3)), "hold"),
], frames(14, 14, 14), loop=True))
add(Clip("death", [
    (0, pose(hz=0.95, hyaw=52, syaw=24, hpitch=-26, spitch=-22, kpitch=-30, nfx=-0.22, nfz=0.12, ffx=0.36, ffz=0.32, ffa=-26, nhx=-0.42, nhz=0.14, nel=-200, fhx=0.36, fhz=0.26, fel=-30, wa=44)),
    (6, pose(hz=0.80, hyaw=48, syaw=22, hpitch=-46, spitch=-16, kpitch=-22, nfx=0.04, nfz=0.18, ffx=0.60, ffz=0.38, ffa=-40, nhx=-0.44, nhz=0.02, nel=-190, fhx=0.38, fhz=0.24, fel=-20, wa=56)),
    (12, pose(hz=0.44, hx=-0.08, hyaw=42, syaw=18, hpitch=-66, spitch=-10, kpitch=-10, nfx=0.36, nfz=0.16, nfa=-14, nk=30, ffx=0.68, ffz=0.28, ffa=-46, nhx=-0.44, nhz=-0.24, nel=-190, fhx=0.34, fhz=0.26, fel=0, wa=70)),
    (19, pose(hz=0.16, hx=-0.14, hyaw=36, syaw=16, hpitch=-85, spitch=-4, kpitch=-2, nfx=0.36, nfz=0.12, nfa=-8, nk=70, ffx=0.76, ffz=0.11, ffa=-64, nhx=-0.42, nhz=0.12, nhy=-0.34, nel=60, fhx=0.34, fhz=0.16, fhy=0.24, fel=60, wa=84)),
], frames(6, 6, 7, 40)))
