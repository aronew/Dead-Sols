"""Zealot clips. The long, still wind-up is the readable part; the hit itself is two drawings."""
import math
from rig import Clip, periodic
from clips_hero import frames

BASE = dict(hz=0.98, hyaw=30, hpitch=10, spitch=20, syaw=6, kpitch=8, kyaw=60, nfx=-0.22, ffx=0.24, nhx=0.16, nhz=-0.40, nhy=-0.26,
            wa=74, grip=0.0, fhx=0.10, fhz=-0.52, fhy=0.24, nel=-140)
CLIPS = {}


def add(c):
    CLIPS[c.name] = c


def _idle(t):
    u = 2 * math.pi * t / 80
    b, b2 = math.sin(u), math.sin(u - 0.9)
    return dict(BASE, hz=0.98 + 0.012 * b, spitch=20 - 2 * b, kpitch=10 + 2 * b2, nhz=-0.40 + 0.014 * b2, wa=74 + 1.4 * b2,
                fhz=-0.52 + 0.012 * b2)


def _walk(t):
    ph = t / 48.0
    foot = [(0.00, 0.34, 0.12, -14), (0.12, 0.22, 0.10, 0), (0.30, -0.02, 0.10, 0), (0.48, -0.30, 0.13, 24), (0.60, -0.34, 0.24, 46),
            (0.74, -0.06, 0.26, 24), (0.88, 0.28, 0.18, -8)]
    nx, nz, na = periodic(foot, ph)
    fx, fz, fa = periodic(foot, ph + 0.5)
    s, s2 = math.sin(2 * math.pi * ph), math.sin(4 * math.pi * ph + 0.6)
    return dict(BASE, hz=0.965 + 0.022 * s2, hyaw=28 + 6 * s, syaw=4 - 8 * s, sroll=3 * s, spitch=22 + 2 * s2, kpitch=12 - 2 * s2,
                nfx=nx, nfz=nz, nfa=na, ffx=fx, ffz=fz, ffa=fa, nhx=0.14 + 0.03 * s, nhz=-0.40 + 0.02 * s2, wa=76 + 3 * s,
                fhx=0.08 + 0.16 * s, fhz=-0.50)


add(Clip("idle", [], frames(*[10] * 8), loop=True, func=_idle))
add(Clip("walk", [], frames(*[6] * 8), loop=True, wind=4, func=_walk))

WIND = dict(hz=0.98, hpitch=-10, hyaw=36, spitch=-8, syaw=34, kpitch=2, kyaw=58, nfx=-0.40, ffx=0.26, nhx=-0.22, nhz=0.36, nhy=-0.24,
            nel=-200, wa=150, grip=1.0)
# 36 ticks (0.6 s) of wind-up, then the drop. The game flashes the warning 19 ticks before the hit.
add(Clip("windup", [
    (0, dict(BASE)),
    (10, dict(WIND, wa=118, nhz=0.20, hpitch=-2, spitch=2), "out"),
    (22, dict(WIND), "out"),
    (36, dict(WIND, hpitch=-15, wa=164, nhz=0.40, nhx=-0.28, ffx=0.32, ffz=0.18, ffa=-10), "in"),
], frames(5, 5, 6, 6, 8, 60)))
add(Clip("strike", [
    (0, dict(hz=0.72, hpitch=30, hyaw=4, spitch=32, syaw=-24, kpitch=18, kyaw=50, nfx=-0.66, nfa=44, nfz=0.17, ffx=0.56, ffz=0.10,
             nhx=0.52, nhz=-0.28, nhy=-0.08, nel=-120, wa=-14, grip=1.0, sqx=1.04, sqz=0.96)),
    (4, dict(hz=0.69, nhz=-0.38, wa=-19, sqx=1, sqz=1), "out"),
    (26, dict(hz=0.71), "smooth"),
    (42, dict(hz=0.86, hpitch=18, spitch=26, nfx=-0.40, nfa=20, nfz=0.12, ffx=0.36, nhx=0.32, nhz=-0.34, wa=20, grip=0.6)),
    (52, dict(BASE)),
], frames(4, 10, 12, 8, 8, 8)))
# Follow-up: hooks the axe back out along the floor
add(Clip("sweep_up", [
    (0, dict(hz=0.76, hpitch=22, hyaw=0, spitch=30, syaw=-44, kpitch=12, kyaw=52, nfx=-0.44, ffx=0.40, nhx=-0.05, nhz=-0.42, nhy=0.0,
             wa=-160, grip=1.0, wy=-10)),
    (18, dict(nhx=-0.12, wa=-172, syaw=-52), "out"),
    (20, dict(hz=1.0, hpitch=0, hyaw=40, spitch=6, syaw=30, kpitch=2, nhx=0.50, nhz=0.14, nhy=-0.2, wa=26, wy=0, nel=-150), "hold"),
    (24, dict(nhx=0.10, nhz=0.42, wa=112, nel=-190), "hold"),
    (44, dict(nhx=0.06, wa=118), "out"),
    (56, dict(BASE)),
], frames(8, 12, 4, 10, 10, 8)))
add(Clip("hurt", [
    (0, dict(BASE, hpitch=-14, spitch=-6, kpitch=-16, nfx=-0.34, ffx=0.32, ffz=0.18, ffa=-16, nhx=0.0, nhz=-0.18, wa=100, fhx=0.42, fhz=-0.06)),
    (8, dict(BASE, hpitch=0, spitch=10, kpitch=0)),
], frames(6, 6), wind=-10))
add(Clip("stagger", [
    (0, dict(BASE, hz=0.80, hpitch=-18, spitch=-12, kpitch=-26, nfx=-0.46, ffx=0.36, ffz=0.2, ffa=-20, nhx=-0.20, nhz=-0.30, wa=120, fhx=0.46,
             fhz=0.10)),
    (10, dict(hz=0.62, hpitch=20, spitch=30, kpitch=34, nfx=-0.40, nfa=70, nfz=0.12, ffx=0.26, ffz=0.10, ffa=0, nhx=0.30, nhz=-0.44, wa=50,
              fhx=0.16, fhz=-0.62)),
    (30, dict(hz=0.60, spitch=34, kpitch=40)),
], frames(5, 5, 10, 10, 60)))
