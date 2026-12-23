"""Hollow Tech. It moves like something that is switched on and off: long stillness, a sudden twitch, then all of its weight at once."""
import math

from clips_hero import frames
from rig import DEFAULT, Clip, periodic

BASE = dict(hz=0.955, hyaw=28, hpitch=5, spitch=15, syaw=6, kpitch=24, kyaw=44, nfx=-0.15, ffx=0.17, nfz=0.10, ffz=0.10, nhx=0.13, nhz=-0.52, nhy=-0.20, nel=-150,
            wa=-68, wy=0, fhx=0.16, fhz=-0.54, fhy=0.18, fel=-140)
CLIPS = {}


def add(c):
    CLIPS[c.name] = c


def pose(base=BASE, **k):
    return {**DEFAULT, **base, **k}


_tilt = dict(kroll=17, kpitch=14, kyaw=34, fhx=0.22, fhz=-0.50)
add(Clip("idle", [(0, pose()), (90, pose(**_tilt), "hold"), (96, pose(), "hold"), (99, pose(**_tilt), "hold"), (130, pose(), "hold")], frames(90, 6, 3, 31, 40), loop=True))


def _walk(t):
    u = t / 48.0
    foot = [(0.00, 0.34, 0.12, -14), (0.12, 0.20, 0.10, 0), (0.30, -0.06, 0.10, 0), (0.48, -0.32, 0.14, 26), (0.60, -0.34, 0.22, 48), (0.74, -0.06, 0.24, 26), (0.88, 0.28, 0.18, -8)]
    nx, nz, na = periodic(foot, u)
    fx, fz, fa = periodic(foot, u + 0.5)
    s, s2 = math.sin(math.tau * u), math.sin(2 * math.tau * u + 0.6)
    return pose(hz=0.935 + 0.022 * s2, hyaw=26 + 7 * s, syaw=6 - 14 * s, sroll=4 * s, hpitch=9, spitch=17 + 2 * s2, kpitch=20 - 2 * s2, kroll=-5 * s, nfx=nx, nfz=nz, nfa=na, ffx=fx, ffz=fz,
                ffa=fa, nhx=0.12 - 0.16 * s, nhz=-0.51 + 0.03 * abs(s), wa=-66 - 16 * s, fhx=0.16 + 0.24 * s, fhz=-0.50 + 0.05 * abs(s))


add(Clip("walk", [], frames(*[3] * 16), loop=True, func=_walk))

# the head goes first, all the way round, and the body has to follow. In the last drawing it already looks the other way; then the game mirrors it
add(Clip("turn", [
    (0, pose(hz=0.945, hyaw=40, syaw=16, kyaw=140, kpitch=16, kroll=6, nhx=0.06, nhy=-0.26, wa=-76, fhx=0.22, fhy=0.10)),
    (7, pose(hz=0.93, hyaw=86, syaw=18, kyaw=150, kpitch=18, nfx=-0.13, nfy=-0.03, nfz=0.10, ffx=0.13, ffy=0.03, ffz=0.16, ffa=14, nhx=-0.13, nhy=-0.14, nhz=-0.52, wa=-92, fhx=0.26, fhy=-0.06)),
    (12, pose(hz=0.945, hyaw=126, syaw=14, kyaw=146, kpitch=20, nfx=-0.13, nfy=0.07, ffx=0.14, ffy=-0.08, nhx=-0.17, nhy=0.04, nhz=-0.52, wa=-108, fhx=0.16, fhy=-0.20)),
], frames(7, 5, 5)))

# 36 ticks up, long and still at the top; the game flashes its warning 19 ticks before the blow
_up = dict(BASE, hz=0.80, hyaw=20, syaw=26, hpitch=-3, spitch=6, kpitch=16, kyaw=44, nfx=-0.44, nfa=16, nfz=0.12, ffx=0.38, nhx=-0.24, nhz=0.34, nhy=-0.22, nel=-200, wa=128, fhx=0.52, fhz=-0.18, fel=-90)
add(Clip("windup", [
    (0, pose(hz=0.88, hpitch=14, spitch=18, syaw=-14, nfx=-0.24, ffx=0.26, nhx=0.24, nhz=-0.46, wa=-96, fhx=0.06, fhz=-0.50)),
    (5, pose(_up, hz=0.86, syaw=16, nhx=0.10, nhz=0.10, nel=-170, wa=62, fhx=0.32, fhz=-0.34)),
    (10, pose(_up)),
    (18, pose(_up, hz=0.775, hpitch=-7, syaw=32, nhx=-0.29, nhz=0.31, wa=146, fhx=0.56, fhz=-0.12, ffx=0.42, ffz=0.16, ffa=-12)),
], frames(3, 2, 3, 2, 4, 4, 60)))

_down = dict(BASE, hz=0.64, hyaw=4, syaw=-26, hpitch=30, spitch=30, kpitch=16, kyaw=40, nfx=-0.62, nfa=46, nfz=0.18, ffx=0.52, nhx=0.52, nhz=-0.30, nhy=-0.06, nel=-120, wa=-14, fhx=-0.36, fhz=-0.18, fel=-150)
add(Clip("strike", [
    (0, pose(_up, hz=0.74, hyaw=14, syaw=4, hpitch=12, spitch=14, nfx=-0.52, nfa=34, nfz=0.16, ffx=0.50, ffz=0.14, ffa=-8, nhx=0.24, nhz=0.34, nhy=-0.16, nel=-170, wa=52, fhx=0.16, fhz=-0.30)),
    (4, pose(_down, sqx=1.04, sqz=0.96)),
    (12, pose(_down, hz=0.62, nhz=-0.38, wa=-20)),
    (24, pose(_down, hz=0.70, hpitch=24, spitch=26, nhx=0.42, nhz=-0.42, wa=-30, nfx=-0.50, nfa=30, nfz=0.15, ffx=0.42, fhx=-0.20, fhz=-0.34)),
    (34, pose(hz=0.86, hpitch=12, spitch=18, syaw=-8, nhx=0.24, nhz=-0.50, wa=-56, nfx=-0.28, nfa=8, ffx=0.26, fhx=0.06, fhz=-0.50)),
], frames(4, 8, 6, 6, 5, 5, 8), events={"hit": 4}))

# the hidden second blow: the blade is dragged back along the floor, then goes round flat at the height of the hips
_coil = dict(BASE, hz=0.70, hyaw=24, syaw=40, hpitch=16, spitch=20, kpitch=10, kyaw=40, nfx=-0.46, nfa=20, nfz=0.13, ffx=0.42, nhx=-0.42, nhz=-0.26, nhy=-0.24, nel=-170, wa=-172, wy=4, fhx=0.44, fhz=-0.14, fel=-110)
add(Clip("sweep", [
    (0, pose(_coil, syaw=14, hz=0.68, hpitch=22, spitch=26, nhx=-0.02, nhz=-0.48, wa=-128, wy=24, fhx=0.24, fhz=-0.30)),
    (6, pose(_coil)),
    (18, pose(_coil, hyaw=12, syaw=6, hz=0.70, hpitch=22, spitch=22, nhx=0.14, nhz=-0.24, nhy=-0.42, wa=-34, wy=62, nfx=-0.52, nfa=32, nfz=0.15, ffx=0.46, fhx=0.12, fhz=-0.26)),
    (20, pose(hz=0.70, hyaw=0, syaw=-22, hpitch=24, spitch=24, kpitch=12, kyaw=36, nfx=-0.58, nfa=40, nfz=0.17, ffx=0.50, nhx=0.54, nhz=-0.14, nhy=-0.10, nel=-120, wa=4, wy=0, fhx=-0.28, fhz=-0.22, fel=-150, sqx=1.03)),
    (24, pose(hz=0.74, hyaw=-6, syaw=-44, hpitch=20, spitch=22, kpitch=12, kyaw=34, nfx=-0.52, nfa=34, nfz=0.15, ffx=0.46, nhx=0.16, nhz=0.06, nhy=0.16, nel=-60, wa=150, wy=-16, fhx=-0.30, fhz=-0.30, fel=-150)),
    (36, pose(hz=0.86, hyaw=16, syaw=-12, spitch=18, nfx=-0.26, nfa=8, ffx=0.26, nhx=0.24, nhz=-0.34, nhy=-0.10, wa=-20, fhx=0.02, fhz=-0.50)),
], frames(6, 12, 2, 4, 12, 9), events={"hit": 20}))

add(Clip("hurt", [
    (0, pose(hz=0.93, hyaw=34, syaw=20, hpitch=-16, spitch=-12, kpitch=-20, kroll=-12, nfx=-0.30, ffx=0.30, ffz=0.18, ffa=-16, nhx=-0.10, nhz=-0.34, nhy=-0.30, wa=-120, fhx=0.44, fhz=-0.02, fel=-60)),
    (5, pose(hz=0.90, hyaw=30, syaw=12, hpitch=-6, spitch=2, kpitch=4, kroll=6, nfx=-0.30, ffx=0.24, nhx=0.04, nhz=-0.48, wa=-90, fhx=0.32, fhz=-0.32)),
], frames(5, 9)))

# the second kind of blow lands low: it folds over the blade
add(Clip("hurt2", [
    (0, pose(hz=0.84, hx=-0.10, hyaw=34, syaw=-4, hpitch=28, spitch=30, kpitch=50, kroll=10, nfx=-0.34, ffx=0.20, nhx=0.40, nhz=-0.38, nhy=-0.20, nel=-120, wa=-36, fhx=0.40, fhz=-0.34, fel=-110)),
    (5, pose(hz=0.90, hx=-0.05, hyaw=32, hpitch=16, spitch=24, kpitch=38, kroll=-6, nfx=-0.30, ffx=0.20, nhx=0.26, nhz=-0.48, wa=-58, fhx=0.28, fhz=-0.46)),
], frames(5, 9)))

# the strings are cut: knees in, arms hanging, the head on its chest
add(Clip("stagger", [
    (0, pose(hz=0.80, hyaw=34, syaw=16, hpitch=-14, spitch=-10, kpitch=-24, nfx=-0.40, ffx=0.32, ffz=0.18, ffa=-18, nhx=-0.16, nhz=-0.36, nhy=-0.30, wa=-130, fhx=0.44, fhz=0.08, fel=-60)),
    (6, pose(hz=0.60, hyaw=26, syaw=0, hpitch=22, spitch=34, kpitch=44, nfx=-0.34, nfa=66, nfz=0.12, ffx=0.26, nhx=0.26, nhz=-0.54, nhy=-0.16, wa=-22, fhx=0.24, fhz=-0.58, fhy=0.14)),
], frames(6, 8)))
_hang = dict(hz=0.57, hyaw=26, syaw=0, hpitch=25, spitch=40, kpitch=56, kroll=8, nfx=-0.34, nfa=70, nfz=0.12, ffx=0.26, nhx=0.28, nhz=-0.55, nhy=-0.16, wa=-16, fhx=0.26, fhz=-0.59, fhy=0.14)
add(Clip("stunned", [                                           # the head rolls round on its cables
    (0, pose(**_hang)),
    (14, pose(**dict(_hang, hz=0.575, spitch=35, kpitch=38, kroll=20, kyaw=58, sroll=4, nhx=0.24, fhx=0.22)), "hold"),
    (28, pose(**dict(_hang, hz=0.565, spitch=38, kpitch=44, kroll=-16, kyaw=30, sroll=-4, nhx=0.30, fhx=0.29)), "hold"),
], frames(14, 14, 14), loop=True))
