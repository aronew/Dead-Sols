"""The hero's moves, written as key poses. Times are in game ticks (60 per second).

What makes them feel fast and fluid:
  * almost every drawing is held for only two or three ticks, so movement runs at 20 to 30 drawings per second
  * the blade lands 6 ticks (0.1 s) after the press; the wind-up is short, extreme, and never blocks the player
  * between wind-up and hit there is one smear drawing, then the hit pose is held, because that is the one the eye keeps
  * every move ends in the pose the next one starts from: stop, swing, dodge and landing all settle into READY

The camera sees the hero from slightly behind: negative yaw turns the back towards the viewer. The right arm (n, near) holds
the sword. Feet, hands and angles are described in rig.py.
"""
import math

from rig import DEFAULT, Clip, periodic, settle

CLIPS = {}


def add(c):
    CLIPS[c.name] = c


def frames(*durs):
    """Durations -> [(time, duration)], one per drawing."""
    out, t = [], 0
    for d in durs:
        out.append((t, d))
        t += d
    return out


def aim(x, y, z):
    """The two weapon angles that point the blade along a direction. x forward, y into the picture, z up."""
    n = math.sqrt(x * x + y * y + z * z)
    return dict(wa=math.degrees(math.atan2(z, x)), wy=math.degrees(math.asin(-y / n)))


READY = dict(hz=0.865, hyaw=-30, hpitch=4, spitch=5, syaw=-4, kpitch=3, kyaw=7, nfx=0.34, nfz=0.10, nfa=0, ffx=-0.30, ffz=0.10,
             ffa=0, nk=0, fk=0, nhx=0.25, nhz=-0.42, nhy=-0.08, nel=-125, wa=-28, wy=6, fhx=-0.17, fhz=-0.47, fhy=0.12, fel=-110)


def pose(base=READY, **k):
    return {**DEFAULT, **base, **k}


# ================================================================== on the ground
add(Clip("idle", [(0, READY)], frames(60), loop=True))


def _run(u):
    foot = [(0.00, 0.50, 0.17, -20), (0.10, 0.24, 0.10, 0), (0.22, -0.10, 0.10, 6), (0.34, -0.46, 0.19, 44),
            (0.46, -0.68, 0.44, 80), (0.58, -0.50, 0.64, 88), (0.70, -0.06, 0.58, 58), (0.82, 0.38, 0.50, 18),
            (0.92, 0.58, 0.32, -14)]
    body = [(0.02, 0.905), (0.12, 0.835), (0.26, 0.90), (0.38, 0.985), (0.52, 0.905), (0.62, 0.835), (0.76, 0.90), (0.88, 0.985)]
    fx, fz, fa = periodic(foot, u + 0.5)
    nx, nz, na = periodic(foot, u)
    hz, = periodic(body, u)
    s, c, s2 = math.sin(math.tau * u), math.cos(math.tau * u), math.sin(2 * math.tau * u)
    return dict(hz=hz, hyaw=-31 + 8 * s, hpitch=18, spitch=14 + 2 * s2, syaw=2 - 16 * s, kpitch=7 + 2 * s2, kyaw=6,
                nfx=nx, nfz=nz, nfa=na, ffx=fx, ffz=fz, ffa=fa, nk=12, fk=12,
                nhx=-0.36 + 0.05 * c, nhz=-0.24 + 0.03 * s2, nhy=-0.24, nel=-150, wa=192 + 5 * s2, wy=0,
                fhx=0.18 + 0.28 * s, fhz=-0.24 + 0.10 * abs(s), fhy=0.16, fel=-140)


add(Clip("run", [], frames(*[2] * 15), loop=True, func=lambda t: _run(t / 30.0)))

add(Clip("run_start", [
    (0, pose(hz=0.83, hpitch=16, spitch=12, nfx=0.32, nfz=0.13, nfa=6, ffx=-0.36, ffz=0.12, ffa=18, nhx=0.08, nhz=-0.38, wa=-76, wy=34, fhx=0.02, fhz=-0.44)),
    (2, pose(hz=0.85, hpitch=20, spitch=14, kpitch=6, nfx=0.46, nfz=0.28, nfa=-6, ffx=-0.48, ffz=0.20, ffa=44, nhx=-0.14, nhz=-0.34, wa=-126, wy=24, fhx=0.16, fhz=-0.30)),
    (4, pose(hz=0.89, hpitch=20, spitch=14, kpitch=7, nfx=0.56, nfz=0.27, nfa=-16, ffx=-0.62, ffz=0.36, ffa=66, nhx=-0.32, nhz=-0.26, nhy=-0.22, nel=-150, wa=-160, wy=6, fhx=0.24, fhz=-0.22)),
], frames(2, 2, 2)))

add(Clip("run_stop", [
    (0, pose(hz=0.82, hpitch=-8, spitch=-3, kpitch=2, nfx=0.58, nfz=0.13, nfa=-18, ffx=-0.16, ffz=0.14, ffa=26, nhx=0.02, nhz=-0.36, wa=-96, wy=30, fhx=-0.30, fhz=-0.26, fhy=0.20)),
    (3, pose(hz=0.79, hpitch=-2, spitch=4, kpitch=4, nfx=0.52, nfa=0, ffx=-0.20, ffz=0.12, ffa=16, nhx=0.32, nhz=-0.34, wa=-34, wy=14, fhx=-0.30, fhz=-0.32)),
    (6, pose(hz=0.80, hpitch=9, spitch=9, kpitch=7, nfx=0.44, ffx=-0.24, nhx=0.33, nhz=-0.40, wa=-20, fhx=-0.12, fhz=-0.44)),
    (10, pose(hz=0.845, hpitch=6, spitch=6, nfx=0.38, ffx=-0.28, nhx=0.28, wa=-25)),
], frames(3, 3, 4, 4)))

# The body already faces the new way while it still slides the old way.
add(Clip("turn", [
    (0, pose(hz=0.76, hyaw=6, syaw=10, hpitch=20, spitch=16, kpitch=4, kyaw=10, nfx=0.02, nfz=0.14, nfa=20, ffx=-0.64, ffa=0, nhx=-0.10, nhz=-0.36, wa=-140, wy=30, fhx=0.22, fhz=-0.30)),
    (2, pose(hz=0.77, hyaw=-16, syaw=2, hpitch=26, spitch=18, kpitch=6, nfx=0.24, nfz=0.24, nfa=4, ffx=-0.62, ffz=0.12, ffa=16, nhx=-0.26, nhz=-0.32, wa=-156, wy=14, fhx=0.32, fhz=-0.22)),
    (4, pose(hz=0.85, hpitch=22, spitch=15, kpitch=7, nfx=0.50, nfz=0.28, nfa=-12, ffx=-0.66, ffz=0.24, ffa=50, nhx=-0.34, nhz=-0.26, nhy=-0.22, nel=-150, wa=-166, wy=4, fhx=0.28, fhz=-0.22)),
], frames(2, 2, 2)))

# ================================================================== in the air
_up = dict(READY, hz=1.0, hyaw=-30, hpitch=8, spitch=6, syaw=-2, kpitch=-7, kyaw=8, nk=22, fk=4, nel=-160)
add(Clip("jump", [
    (0, pose(_up, hz=0.96, hpitch=12, nfx=0.24, nfz=0.44, nfa=14, ffx=-0.26, ffz=0.11, ffa=62, nhx=-0.18, nhz=-0.40, wa=-138, wy=20, fhx=0.18, fhz=-0.18)),
    (2, pose(_up, nfx=0.24, nfz=0.58, nfa=22, ffx=-0.30, ffz=0.10, ffa=74, nhx=-0.26, nhz=-0.36, wa=-150, wy=10, fhx=0.32, fhz=0.12, fhy=0.2, fel=-60)),
    (4, pose(_up, nfx=0.22, nfz=0.62, nfa=26, ffx=-0.28, ffz=0.13, ffa=78, nhx=-0.30, nhz=-0.32, wa=-156, wy=6, fhx=0.32, fhz=0.24, fhy=0.2, fel=-60)),
    (7, pose(_up, nfx=0.20, nfz=0.58, nfa=30, ffx=-0.26, ffz=0.18, ffa=76, nhx=-0.32, nhz=-0.30, wa=-160, wy=4, fhx=0.32, fhz=0.20, fhy=0.2, fel=-60)),
], frames(2, 2, 3, 60)))

_top = dict(_up, hpitch=10, spitch=10, kpitch=2, nhy=-0.18)
add(Clip("apex", [
    (0, pose(_top, nfx=0.18, nfz=0.56, nfa=34, ffx=-0.24, ffz=0.26, ffa=70, nhx=-0.34, nhz=-0.22, wa=-168, wy=2, fhx=0.34, fhz=0.06, fhy=0.2, fel=-70)),
    (3, pose(_top, nfx=0.17, nfz=0.50, nfa=34, ffx=-0.24, ffz=0.32, ffa=62, nhx=-0.35, nhz=-0.14, wa=-174, wy=2, fhx=0.35, fhz=0.00, fhy=0.2, fel=-70)),
    (6, pose(_top, nfx=0.16, nfz=0.44, nfa=30, ffx=-0.24, ffz=0.34, ffa=54, nhx=-0.35, nhz=-0.06, wa=-182, wy=2, fhx=0.35, fhz=0.04, fhy=0.2, fel=-70)),
], frames(3, 3, 60)))

_down = dict(_up, hpitch=4, spitch=8, kpitch=13, nhy=-0.2, nel=-170)
add(Clip("fall", [
    (0, pose(_down, nfx=0.16, nfz=0.38, nfa=26, ffx=-0.24, ffz=0.32, ffa=50, nhx=-0.34, nhz=0.02, wa=172, wy=2, fhx=0.36, fhz=0.10, fhy=0.2, fel=-60)),
    (3, pose(_down, nfx=0.17, nfz=0.32, nfa=20, ffx=-0.25, ffz=0.30, ffa=48, nhx=-0.32, nhz=0.12, wa=160, wy=2, fhx=0.36, fhz=0.18, fhy=0.2, fel=-50)),
    (6, pose(_down, nfx=0.18, nfz=0.28, nfa=16, ffx=-0.26, ffz=0.29, ffa=46, nhx=-0.30, nhz=0.17, wa=153, wy=2, fhx=0.35, fhz=0.23, fhy=0.2, fel=-50)),
    (9, pose(_down, nfx=0.17, nfz=0.30, nfa=18, ffx=-0.25, ffz=0.31, ffa=48, nhx=-0.31, nhz=0.15, wa=156, wy=2, fhx=0.36, fhz=0.20, fhy=0.2, fel=-50)),
], frames(3, 3, 4, 4)))

add(Clip("land", [
    (0, pose(hz=0.62, hpitch=24, spitch=20, kpitch=12, nfx=0.40, ffx=-0.34, ffa=10, ffz=0.12, nhx=-0.20, nhz=-0.26, nhy=-0.2, wa=-172, wy=4, fhx=0.26, fhz=-0.42, sqx=1.05, sqz=0.95)),
    (3, pose(hz=0.70, hpitch=18, spitch=14, kpitch=9, nfx=0.38, ffx=-0.32, nhx=0.06, nhz=-0.36, wa=-104, wy=30, fhx=0.08, fhz=-0.46)),
    (6, pose(hz=0.79, hpitch=10, spitch=9, kpitch=6, nfx=0.36, ffx=-0.31, nhx=0.26, nhz=-0.40, wa=-44, wy=14, fhx=-0.08, fhz=-0.48)),
], frames(3, 3, 3)))

# From high up: down on one hand, a held breath, then up.
_deep = dict(hz=0.46, hpitch=34, spitch=30, kpitch=8, nfx=0.44, ffx=-0.40, ffz=0.16, ffa=44, fk=-14, nhx=-0.26, nhz=0.02, nhy=-0.22, nel=-190, wa=158, wy=6, fhx=0.24, fhz=-0.62, fhy=0.10, fel=-150)
add(Clip("land_hard", [
    (0, pose(**_deep, sqx=1.06, sqz=0.94)),
    (3, pose(**dict(_deep, hz=0.48))),
    (9, pose(**dict(_deep, hz=0.53, hpitch=30, nhz=-0.06, wa=170, fhz=-0.60))),
    (13, pose(hz=0.66, hpitch=20, spitch=18, kpitch=8, nfx=0.42, ffx=-0.36, ffz=0.13, ffa=20, nhx=-0.04, nhz=-0.34, wa=-128, wy=26, fhx=0.10, fhz=-0.46)),
    (17, pose(hz=0.79, hpitch=10, spitch=9, kpitch=5, nfx=0.37, ffx=-0.31, nhx=0.25, nhz=-0.40, wa=-46, wy=14, fhx=-0.08, fhz=-0.48)),
], frames(3, 6, 4, 4, 4)))

# Second jump: one tight somersault, then the body opens again.
_ball = dict(READY, hz=0.86, hyaw=-24, syaw=0, hpitch=30, spitch=34, kpitch=44, kyaw=4, nfx=0.18, nfz=0.50, nfa=46, ffx=0.06, ffz=0.44, ffa=56, nk=34, fk=34,
             nhx=-0.10, nhz=-0.34, nhy=-0.22, nel=-150, wa=206, wy=8, fhx=0.24, fhz=-0.34, fel=-140, bpz=0.12)


def _flip(t):
    u = min(t / 18.0, 1.0)
    turn = 360 * (1 - (1 - u) ** 1.7)
    if t >= 20:
        return pose(_top, nfx=0.18, nfz=0.50, nfa=34, ffx=-0.22, ffz=0.34, ffa=62, nhx=-0.35, nhz=-0.16, wa=-174, wy=2, fhx=0.35, fhz=0.04, fhy=0.2, fel=-70)
    p = pose(_ball, brot=turn)
    if t < 2:
        p.update(hpitch=18, spitch=20, kpitch=16, nfx=0.24, nfz=0.54, ffx=-0.10, ffz=0.24, ffa=66, fhx=0.32, fhz=-0.10, brot=14)
    if u > 0.8:
        k = (u - 0.8) / 0.2
        p.update(nfz=0.50 + 0.04 * k, ffx=0.06 - 0.20 * k, ffz=0.44 - 0.06 * k, spitch=34 - 18 * k, hpitch=30 - 16 * k, kpitch=44 - 34 * k)
    return p


add(Clip("flip", [], frames(2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 60), func=_flip))


# ================================================================== the dodge: 24 ticks, a low dive that rolls over the shoulder
def _roll(t):
    from hero import D
    if t < 3:
        return pose(hz=0.70, hyaw=-26, hpitch=44, spitch=30, kpitch=26, nfx=0.10, nfz=0.12, nfa=18, ffx=-0.62, ffz=0.16, ffa=50, nhx=0.10, nhz=-0.44, nhy=-0.2, wa=-160, wy=8,
                    fhx=0.44, fhz=-0.28, fel=-140)
    if t < 5:
        return settle(pose(_ball, hz=0.86, brot=52, ox=0.05, nfx=-0.06, nfz=0.32, nfa=70, ffx=-0.34, ffz=0.30, ffa=86, fhx=0.40, fhz=-0.30, kpitch=30), D)
    if t < 19:
        u = (t - 5) / 14.0
        return settle(pose(_ball, brot=92 + 262 * u, ox=0.04), D)
    if t < 21:
        return pose(hz=0.56, hpitch=34, spitch=28, kpitch=14, nfx=0.36, nfa=0, ffx=-0.18, ffz=0.14, ffa=36, nhx=-0.24, nhz=-0.30, nhy=-0.22, wa=-166, wy=6, fhx=0.32, fhz=-0.38)
    return pose(hz=0.74, hpitch=26, spitch=18, kpitch=8, nfx=0.20, nfa=2, ffx=-0.52, ffz=0.24, ffa=52, nhx=-0.32, nhz=-0.27, nhy=-0.22, nel=-150, wa=-168, wy=4, fhx=0.28, fhz=-0.26)


add(Clip("roll", [], frames(3, 2, 2, 2, 2, 2, 2, 2, 2, 2, 3), func=_roll))

# ================================================================== the knee slide: down on both knees, leaning back, one arm far out ahead of her
# Her body is the one from the red SMG (clips_hero_smg.py), number for number: seven drawings that every weapon shares. The arm that is stretched
# out is her far one until she gets up again (`other`). The middle three go round for as long as she slides, the last two are the rise.
_knees = {**DEFAULT, **dict(hx=-0.10, hz=0.395, hyaw=30, syaw=20, hpitch=-26, spitch=-12, sroll=10, kpitch=1, kyaw=16, nfz=0.115, nfa=168, nfy=-0.13, nk=-4, ffx=-0.06, ffz=0.115, ffa=168, ffy=0.13, fk=2,
          nhx=-0.36, nhz=-0.48, nhy=-0.14, nel=150, fhx=0.6127, fhz=0.0713, fhy=0.08, fel=-80, other=1, wa=17)}
add(Clip("slide", [
    (0, {**DEFAULT, **dict(hz=0.62, hyaw=4, syaw=4, hpitch=6, spitch=8, kpitch=4, kyaw=12, nfx=-0.30, nfz=0.195, nfa=42, nfy=-0.12, nk=-20, ffx=0.36, ffz=0.14, ffa=-10, ffy=0.10, fk=10,
         nhx=0.20, nhz=-0.34, nhy=-0.20, nel=-140, fhx=0.5471, fhz=-0.055, fhy=0.06, fel=-90, other=1, wa=-38)}),
    (2, {**_knees, **dict(hz=0.44, hpitch=-14, spitch=-6, nfz=0.13, nfa=140, ffz=0.14, ffa=130, nhx=-0.20, nhz=-0.52, fhx=0.6082, fhz=0.0331, sqx=1.04, sqz=0.97, wa=2)}),
    (5, _knees),
    (9, {**_knees, **dict(hz=0.39, hpitch=-29, spitch=-13, kpitch=-1, nhx=-0.38, nhz=-0.47, fhz=0.0823, wa=15)}),
    (13, {**_knees, **dict(hpitch=-27, kpitch=2, nhx=-0.35, nhz=-0.49, fhx=0.6091, fhz=0.0738, wa=16.5)}),
    (17, {**DEFAULT, **dict(hx=-0.02, hz=0.53, hyaw=16, syaw=12, hpitch=2, spitch=6, kpitch=4, kyaw=14, nfx=-0.36, nfz=0.236, nfa=62, nfy=-0.13, nk=-60, ffx=0.36, ffy=0.10, fk=36,
          nhx=-0.20, nhy=-0.18, nel=170, fhx=0.5473, fhz=0.0211, fhy=0.06, fel=-90, other=1, wa=6)}),
    (20, {**DEFAULT, **dict(hz=0.70, hyaw=-14, syaw=-6, hpitch=18, spitch=14, kpitch=6, kyaw=8, nfx=-0.50, nfz=0.205, nfa=46, nfy=-0.10, ffx=0.30, ffy=0.08,
          nhx=0.5253, nhz=-0.016, nhy=-0.05, nel=-100, fhx=0.10, fhz=-0.40, fhy=0.14, fel=-140, wa=-24)}),
], frames(2, 3, 4, 4, 4, 3, 4)))

# ================================================================== the same slide under a low edge: her back nearly flat, all of her under 1.1 cells
# Four drawings: 0 is the way down from the slide, and the way up again; 1 to 3 go round for as long as there is something over her. The finished
# bodies are bent out of the ones of the slide (art/weapons/low.py), which follow the joints of these poses.
_flat = {**_knees, **dict(hz=0.35, hpitch=-54, spitch=-20, kpitch=-7, nhx=-0.45, nhz=-0.35, fhx=0.55, fhz=0.17, wa=0)}
add(Clip("low", [
    (0, {**_knees, **dict(hz=0.372, hpitch=-40, spitch=-16, kpitch=-3, nhx=-0.41, nhz=-0.42, fhx=0.59, fhz=0.125, wa=7)}),
    (3, _flat),
    (7, {**_flat, **dict(hpitch=-55.5, kpitch=-8.5, nhx=-0.465, nhz=-0.34, wa=-1)}),
    (11, {**_flat, **dict(hpitch=-54.5, kpitch=-6, nhx=-0.44, nhz=-0.355, wa=0.5)}),
], frames(3, 4, 4, 4)))

# ================================================================== the ground chain: down, up, round, and the big one
# 1: from high behind the shoulder down to the far hip
_wrap = dict(hz=0.74, hyaw=-36, syaw=-34, hpitch=20, spitch=20, kpitch=7, kyaw=6, nfx=0.56, nfa=0, ffx=-0.60, ffz=0.15, ffa=34, nhx=0.04, nhz=-0.45, nhy=0.16, nel=-110, wa=-160, wy=-14,
             fhx=-0.26, fhz=-0.34, fhy=0.14)
add(Clip("atk1", [
    (0, pose(hz=0.88, hyaw=-14, syaw=16, hpitch=-5, spitch=-8, kpitch=0, nfx=0.24, nfz=0.18, nfa=-6, ffx=-0.30, nhx=-0.16, nhz=0.24, nhy=-0.24, nel=-195, wa=112, wy=4, fhx=0.30, fhz=-0.14, fhy=0.14)),
    (2, pose(hz=0.89, hyaw=-10, syaw=22, hpitch=-9, spitch=-12, kpitch=-2, nfx=0.32, nfz=0.24, nfa=-10, ffx=-0.30, nhx=-0.28, nhz=0.30, nhy=-0.24, nel=-195, wa=146, wy=4, fhx=0.34, fhz=-0.08, fhy=0.14)),
    (4, pose(hz=0.82, hyaw=-24, syaw=2, hpitch=8, spitch=4, kpitch=2, nfx=0.52, nfz=0.16, nfa=-10, ffx=-0.46, ffz=0.13, ffa=20, nhx=0.12, nhz=0.36, nhy=-0.20, nel=-170, wa=78, wy=4, fhx=0.10, fhz=-0.24)),
    (6, pose(hz=0.73, hyaw=-34, syaw=-16, hpitch=20, spitch=17, kpitch=7, nfx=0.60, ffx=-0.64, ffz=0.16, ffa=40, nhx=0.52, nhz=-0.12, nhy=-0.06, nel=-120, wa=-12, wy=0, fhx=-0.30, fhz=-0.20, sqx=1.03, sqz=0.98)),
    (9, pose(_wrap, syaw=-26, nhx=0.34, nhz=-0.42, nhy=0.06, wa=-62, wy=-22)),
    (11, pose(_wrap, nhx=0.12, wa=-138, wy=-18)),
    (14, pose(_wrap, wa=-164)),
    (18, pose(_wrap, hz=0.755, hpitch=17, spitch=17, wa=-168, nfx=0.52, ffx=-0.52, ffz=0.13, ffa=20)),
    (22, pose(hz=0.80, hyaw=-32, syaw=-18, hpitch=11, spitch=11, kpitch=5, nfx=0.44, ffx=-0.38, nhx=0.18, nhz=-0.44, nhy=0.02, wa=-92, wy=-26, fhx=-0.22, fhz=-0.42)),
    (25, pose(hz=0.845, hpitch=6, spitch=7, syaw=-8, nfx=0.37, ffx=-0.32, nhx=0.27, nhz=-0.42, wa=-38, wy=-4)),
], frames(2, 2, 2, 3, 2, 3, 4, 4, 3, 3), events={"hit": 6}))

# 2: out of the wrapped pose, stepping through, up over the head
_high = dict(hz=0.93, hyaw=-8, syaw=26, hpitch=-6, spitch=-12, kpitch=-4, kyaw=10, nfx=-0.34, nfz=0.12, nfa=16, ffx=0.40, ffa=0, nhx=-0.06, nhz=0.42, nhy=-0.18, nel=-195, wa=136, wy=8,
             fhx=-0.20, fhz=-0.40, fhy=0.18)
add(Clip("atk2", [
    (0, pose(_wrap, hz=0.73, hyaw=-38, syaw=-42, hpitch=24, spitch=21, nfx=0.40, ffx=-0.40, ffz=0.20, ffa=40, nhx=-0.02, nhz=-0.44, nhy=0.17, wa=-172)),
    (2, pose(_wrap, hz=0.74, hyaw=-38, syaw=-44, hpitch=22, spitch=20, nfx=0.24, ffx=-0.10, ffz=0.28, ffa=26, nhx=-0.05, nhz=-0.43, nhy=0.17, wa=-182)),
    (4, pose(hz=0.82, hyaw=-28, syaw=-16, hpitch=14, spitch=8, kpitch=3, nfx=0.00, nfa=6, ffx=0.34, ffz=0.18, ffa=-10, nhx=0.36, nhz=-0.36, nhy=0.04, nel=-110, wa=-48, wy=-14, fhx=-0.24, fhz=-0.34)),
    (6, pose(hz=0.90, hyaw=-16, syaw=12, hpitch=4, spitch=-2, kpitch=-2, kyaw=9, nfx=-0.26, nfz=0.13, nfa=22, ffx=0.46, ffa=0, nhx=0.52, nhz=0.08, nhy=-0.12, nel=-140, wa=18, wy=2, fhx=-0.24, fhz=-0.38, sqx=0.98, sqz=1.03)),
    (9, pose(_high, syaw=20, nhx=0.26, nhz=0.36, wa=72, spitch=-7, hpitch=-2)),
    (11, pose(_high, nhx=0.02, nhz=0.42, wa=122)),
    (14, pose(_high, wa=140)),
    (18, pose(_high, hz=0.915, wa=144, spitch=-9, hpitch=-4)),
    (22, pose(hz=0.89, hyaw=-20, syaw=8, hpitch=0, spitch=-1, kpitch=1, nfx=-0.12, nfz=0.16, nfa=14, ffx=0.20, nhx=0.12, nhz=0.10, nhy=-0.18, nel=-150, wa=66, wy=10, fhx=-0.18, fhz=-0.44)),
    (25, pose(hz=0.87, hyaw=-28, syaw=-2, nfx=0.22, nfz=0.12, nfa=0, ffx=-0.14, nhx=0.26, nhz=-0.26, wa=2, wy=8)),
], frames(2, 2, 2, 3, 2, 3, 4, 4, 3, 3), events={"hit": 6}))


# 3: a full turn on the ball of the foot, the blade flat out, one ring of steel
def _spin(yaw, reach=0.42, side=0.20, up=-0.06, lead=0.0, tilt=0.0, head=None, **k):
    """yaw: which way the body faces, 0 forward, -90 away from the viewer. The sword arm goes round with it."""
    a = math.radians(yaw)
    f, r = (math.cos(a), -math.sin(a)), (-math.sin(a), -math.cos(a))
    b = math.radians(yaw + lead)
    d = (math.cos(b), -math.sin(b))
    y = (yaw + 180) % 360 - 180
    p = dict(hyaw=y, syaw=0, nhx=f[0] * reach + r[0] * side, nhy=f[1] * reach + r[1] * side, nhz=up, **aim(d[0], d[1], math.tan(math.radians(tilt))),
             fhx=-f[0] * 0.10 - r[0] * 0.34, fhy=-f[1] * 0.10 - r[1] * 0.34, fhz=-0.18, nel=-90, fel=-90, kyaw=y if head is None else head)
    p.update(k)
    return pose(**p)


def _atk3(t):
    if t < 2:
        return pose(_high, hz=0.84, hyaw=4, syaw=34, hpitch=2, spitch=-4, nfx=-0.26, nfa=10, ffx=0.30, nhx=-0.30, nhz=0.06, nhy=-0.24, wa=176, wy=16, fhx=0.24, fhz=-0.16, kyaw=16)
    if t < 4:
        return pose(_high, hz=0.78, hyaw=10, syaw=40, hpitch=6, spitch=0, nfx=-0.24, nfa=14, ffx=0.32, nhx=-0.36, nhz=-0.02, nhy=-0.22, wa=182, wy=20, fhx=0.30, fhz=-0.20, kyaw=16)
    if t < 16:                                                 # one turn and a bit, fast first
        u = (t - 4) / 12.0
        yaw = 30 - 400 * (1 - (1 - u) ** 1.35)
        low = 0.72 + 0.10 * math.sin(math.pi * u)
        head = 10 if yaw > -70 else (yaw if yaw > -250 else -350)
        r = math.radians(yaw)
        legs = dict(nfx=0.26 * math.cos(r) - 0.12 * math.sin(r), nfy=-0.10 - 0.10 * math.sin(r), nfz=0.13 + 0.05 * math.sin(math.pi * u), nfa=16,
                    ffx=-0.24 * math.cos(r) + 0.10 * math.sin(r), ffy=0.10 + 0.08 * math.sin(r), ffz=0.12 + 0.16 * math.sin(math.pi * u), ffa=40)
        return _spin(yaw, lead=-8, tilt=4 - 8 * u, head=(head + 180) % 360 - 180, hz=low, hpitch=8, spitch=6, kpitch=4, **legs)
    k = min((t - 16) / 14.0, 1.0)
    return pose(_wrap, hz=0.64 + 0.03 * k, hyaw=-34, syaw=-30, hpitch=22, spitch=18, nfx=0.66 - 0.05 * k, ffx=-0.58, ffz=0.14, ffa=26, nhx=0.20 - 0.14 * min(k * 3, 1), nhz=-0.30, nhy=0.20,
                wa=-172 - 6 * k, wy=-20 + 6 * k, fhx=-0.34, fhz=-0.18, fhy=0.2)


add(Clip("atk3", [], frames(2, 2, 2, 2, 2, 2, 2, 2, 3, 4, 5, 6), func=_atk3, events={"hit": 7}))

# 4: both hands, a real wind-up, and all the weight of the body
_buried = dict(hz=0.56, hyaw=-34, syaw=-14, hpitch=34, spitch=28, kpitch=12, kyaw=6, nfx=0.66, nfa=0, ffx=-0.76, ffz=0.18, ffa=50, nhx=0.44, nhz=-0.36, nhy=0.02, nel=-120, wa=-17, wy=0, grip=1.0)
add(Clip("atk4", [
    (0, pose(hz=0.84, hyaw=-24, syaw=0, hpitch=6, spitch=2, nfx=0.30, ffx=-0.30, nhx=0.10, nhz=0.04, nhy=-0.06, nel=-170, wa=96, grip=1.0)),
    (2, pose(hz=0.94, hyaw=-16, syaw=10, hpitch=-6, spitch=-10, kpitch=-6, nfx=0.24, nfz=0.30, nfa=8, ffx=-0.24, nhx=-0.10, nhz=0.36, nhy=-0.08, nel=-195, wa=134, grip=1.0)),
    (5, pose(hz=1.02, hyaw=-12, syaw=14, hpitch=-14, spitch=-17, kpitch=-8, nfx=0.32, nfz=0.50, nfa=14, ffx=-0.22, ffz=0.14, ffa=22, nhx=-0.22, nhz=0.40, nhy=-0.08, nel=-195, wa=164, grip=1.0)),
    (9, pose(hz=1.04, hyaw=-10, syaw=16, hpitch=-18, spitch=-20, kpitch=-8, nfx=0.38, nfz=0.54, nfa=14, ffx=-0.20, ffz=0.18, ffa=30, nhx=-0.26, nhz=0.40, nhy=-0.08, nel=-195, wa=178, grip=1.0)),
    (12, pose(hz=0.88, hyaw=-24, syaw=0, hpitch=10, spitch=6, kpitch=4, nfx=0.60, nfz=0.22, nfa=-8, ffx=-0.50, ffz=0.16, ffa=34, nhx=0.20, nhz=0.36, nhy=-0.04, nel=-170, wa=66, grip=1.0)),
    (14, pose(_buried, sqx=1.05, sqz=0.95)),
    (18, pose(_buried, hz=0.54, nhz=-0.42, wa=-21)),
    (24, pose(_buried, hz=0.555, hpitch=31, nhz=-0.42, wa=-20)),
    (30, pose(_buried, hz=0.62, hpitch=25, spitch=22, nfx=0.58, ffx=-0.60, ffz=0.15, ffa=30, nhx=0.36, nhz=-0.42, wa=-24, grip=0.6)),
    (34, pose(hz=0.74, hpitch=14, spitch=13, kpitch=6, nfx=0.46, ffx=-0.42, ffz=0.12, ffa=12, nhx=0.32, nhz=-0.42, wa=-30, grip=0.2)),
    (38, pose(hz=0.83, hpitch=7, spitch=7, nfx=0.38, ffx=-0.32, nhx=0.27, wa=-30)),
], frames(2, 3, 4, 3, 2, 4, 6, 6, 4, 4, 4), events={"hit": 14}))

# Out of the dodge: one long step with the blade dragged through
_reach = dict(hz=0.54, hyaw=-40, syaw=-22, hpitch=32, spitch=22, kpitch=10, nfx=0.74, nfa=0, ffx=-0.84, ffz=0.18, ffa=54, nhx=0.56, nhz=-0.10, nhy=0.0, nel=-120, wa=4, wy=0, fhx=-0.42, fhz=0.02, fhy=0.2, fel=-160)
add(Clip("rush", [
    (0, pose(hz=0.62, hyaw=-18, syaw=8, hpitch=30, spitch=20, kpitch=8, nfx=0.30, nfz=0.20, nfa=0, ffx=-0.56, ffz=0.16, ffa=40, nhx=-0.36, nhz=-0.16, nhy=-0.22, nel=-170, wa=178, wy=6, fhx=0.34, fhz=-0.20)),
    (2, pose(hz=0.58, hyaw=-26, syaw=-4, hpitch=30, spitch=20, kpitch=8, nfx=0.58, nfz=0.15, nfa=-10, ffx=-0.72, ffz=0.18, ffa=50, nhx=0.10, nhz=-0.30, nhy=-0.24, nel=-120, wa=-120, wy=52, fhx=0.10, fhz=-0.20)),
    (4, pose(_reach, sqx=1.04, sqz=0.97)),
    (7, pose(_reach, nhx=0.52, nhz=0.06, wa=24)),
    (9, pose(_reach, hz=0.57, nhx=0.32, nhz=0.32, nel=-170, wa=72, syaw=-10, spitch=16)),
    (12, pose(_reach, hz=0.60, hpitch=26, spitch=10, syaw=2, nhx=0.10, nhz=0.38, nel=-190, wa=112, fhx=-0.36, fhz=-0.14, nfx=0.66, ffx=-0.74)),
    (16, pose(hz=0.70, hyaw=-28, syaw=2, hpitch=16, spitch=8, kpitch=5, nfx=0.52, ffx=-0.50, ffz=0.13, ffa=18, nhx=0.20, nhz=0.12, nel=-160, wa=70, fhx=-0.26, fhz=-0.34)),
    (20, pose(hz=0.82, hpitch=7, spitch=7, nfx=0.40, ffx=-0.34, nhx=0.29, nhz=-0.28, wa=6)),
], frames(2, 2, 3, 2, 3, 4, 4, 4), events={"hit": 4}))

# The answer to a blow that was rolled through: wound up tight with the blade far behind him, then gone, and standing behind the enemy.
# Nothing happens for a fifth of a second. Then the cut opens. The game moves the hero during the second drawing
_past = dict(hz=0.53, hyaw=-42, syaw=-26, hpitch=30, spitch=20, kpitch=8, kyaw=4, nfx=0.62, nfa=0, ffx=-0.80, ffz=0.18, ffa=52, nhx=0.55, nhz=0.06, nhy=-0.04, nel=-125, wa=10, wy=0, fhx=-0.46, fhz=0.04, fhy=0.2, fel=-160)
add(Clip("iai", [
    (0, pose(hz=0.55, hyaw=4, syaw=36, hpitch=34, spitch=22, kpitch=2, kyaw=14, nfx=0.46, nfa=0, ffx=-0.64, ffz=0.18, ffa=48, nhx=-0.42, nhz=-0.14, nhy=-0.24, wa=186, wy=14, fhx=0.30, fhz=-0.28, fhy=0.04, sqx=1.03, sqz=0.97)),
    (5, pose(hz=0.52, hyaw=-34, syaw=-10, hpitch=48, spitch=30, kpitch=20, nfx=0.56, nfz=0.20, nfa=-8, ffx=-0.94, ffz=0.30, ffa=72, nhx=0.52, nhz=-0.12, nhy=0.02, nel=-115, wa=-9, wy=-10, fhx=-0.44, fhz=-0.10, fhy=0.2, sqx=1.07, sqz=0.95)),
    (7, pose(_past, sqx=1.03)),
    (11, pose(_past, hz=0.515, nhx=0.53, nhz=0.10, wa=16, fhz=-0.02)),
    (21, pose(_past, hz=0.52, kpitch=16, nhx=0.52, nhz=0.08, wa=14, fhx=-0.42, fhz=-0.08)),
], frames(5, 2, 4, 10, 10), events={"hit": 7}))

# The rain is flicked off the blade, and that was that
add(Clip("flick", [
    (0, pose(hz=0.875, syaw=4, hpitch=2, spitch=3, nhx=0.14, nhz=-0.08, nhy=-0.18, nel=-150, wa=44, wy=4, fhx=-0.20, fhz=-0.45)),
    (4, pose(hz=0.90, hyaw=-24, syaw=12, hpitch=-3, spitch=-3, kpitch=1, nhx=-0.02, nhz=0.24, nhy=-0.22, nel=-190, wa=112, wy=4, fhx=-0.22, fhz=-0.44)),
    (9, pose(hz=0.85, hyaw=-32, syaw=-8, hpitch=8, spitch=8, kpitch=6, nhx=0.50, nhz=0.00, nhy=-0.14, nel=-130, wa=4, fhx=-0.28, fhz=-0.40)),
    (11, pose(hz=0.80, hyaw=-36, syaw=-14, hpitch=11, spitch=11, kpitch=16, nfx=0.40, ffx=-0.34, ffz=0.11, ffa=8, nhx=0.42, nhz=-0.40, nhy=-0.10, nel=-115, wa=-50, wy=6, fhx=-0.32, fhz=-0.38)),
    (25, pose(hz=0.845, hpitch=6, spitch=7, syaw=-7, kpitch=7, nfx=0.36, nhx=0.31, nhz=-0.42, wa=-36, wy=6, fhx=-0.22, fhz=-0.45)),
], frames(4, 5, 2, 14, 6), events={"hit": 9}))

# ================================================================== swings in the air
_air = dict(_up, hpitch=6, spitch=6, kpitch=4)
add(Clip("air1", [
    (0, pose(_air, hyaw=-12, syaw=16, hpitch=-6, spitch=-8, nfx=0.16, nfz=0.50, nfa=30, ffx=-0.26, ffz=0.32, ffa=64, nhx=-0.20, nhz=0.28, nhy=-0.22, nel=-195, wa=124, fhx=0.32, fhz=-0.04)),
    (2, pose(_air, hyaw=-8, syaw=22, hpitch=-10, spitch=-12, nfx=0.14, nfz=0.54, nfa=34, ffx=-0.30, ffz=0.38, ffa=70, nhx=-0.28, nhz=0.32, nhy=-0.22, nel=-195, wa=150, fhx=0.34, fhz=0.02)),
    (4, pose(_air, hyaw=-24, syaw=2, hpitch=10, spitch=6, nfx=0.20, nfz=0.48, nfa=30, ffx=-0.36, ffz=0.42, ffa=74, nhx=0.14, nhz=0.36, nhy=-0.18, nel=-170, wa=76, fhx=0.10, fhz=-0.14)),
    (6, pose(_air, hyaw=-34, syaw=-16, hpitch=24, spitch=20, kpitch=10, nfx=0.24, nfz=0.42, nfa=22, ffx=-0.48, ffz=0.46, ffa=78, nhx=0.52, nhz=-0.12, nhy=-0.06, nel=-120, wa=-14, fhx=-0.32, fhz=-0.08)),
    (9, pose(_air, hyaw=-36, syaw=-28, hpitch=26, spitch=22, kpitch=10, nfx=0.22, nfz=0.40, nfa=24, ffx=-0.48, ffz=0.46, ffa=78, nhx=0.32, nhz=-0.42, nhy=0.06, nel=-110, wa=-66, wy=-20, fhx=-0.32, fhz=-0.14)),
    (11, pose(_air, hyaw=-36, syaw=-36, hpitch=24, spitch=20, kpitch=9, nfx=0.20, nfz=0.42, nfa=26, ffx=-0.42, ffz=0.44, ffa=74, nhx=0.04, nhz=-0.44, nhy=0.16, nel=-110, wa=-160, wy=-14, fhx=-0.28, fhz=-0.24)),
    (15, pose(_air, hyaw=-34, syaw=-28, hpitch=18, spitch=16, kpitch=8, nfx=0.18, nfz=0.44, nfa=28, ffx=-0.34, ffz=0.40, ffa=66, nhx=0.00, nhz=-0.43, nhy=0.12, nel=-120, wa=-170, wy=-12, fhx=-0.16, fhz=-0.30)),
    (19, pose(_air, hpitch=12, spitch=12, nfx=0.17, nfz=0.46, nfa=30, ffx=-0.26, ffz=0.36, ffa=60, nhx=-0.20, nhz=-0.34, nhy=-0.14, wa=-172, wy=2, fhx=0.16, fhz=-0.16)),
], frames(2, 2, 2, 3, 2, 4, 4, 5), events={"hit": 6}))


# the second one rolls the whole body over the blade: a wheel
def _wheel(t):
    base = dict(_air, hz=0.94, hyaw=-26, syaw=-6, hpitch=22, spitch=20, kpitch=22, nfx=0.10, nfz=0.42, nfa=40, ffx=-0.16, ffz=0.38, ffa=60, nk=26, fk=20, fhx=-0.16, fhz=-0.34, bpz=0.16)
    if t < 2:
        return pose(base, hyaw=-14, syaw=10, hpitch=-8, spitch=-8, kpitch=2, nhx=-0.14, nhz=0.36, nhy=-0.16, nel=-195, wa=128, fhx=0.22, fhz=-0.10)
    if t < 4:
        return pose(base, hyaw=-14, syaw=12, hpitch=-12, spitch=-12, kpitch=4, nhx=-0.20, nhz=0.38, nhy=-0.16, nel=-195, wa=156, fhx=0.26, fhz=-0.06)
    if t < 18:
        u = (t - 4) / 14.0
        r = 360 * (1 - (1 - u) ** 1.5)
        return pose(base, brot=r, nhx=0.46, nhz=0.0, nhy=-0.08, nel=-130, wa=-8, grip=0.0)   # one pose, turned: it is drawn once
    return pose(_air, hpitch=14, spitch=14, nfx=0.17, nfz=0.46, nfa=30, ffx=-0.28, ffz=0.38, ffa=62, nhx=0.20, nhz=-0.40, nhy=0.0, wa=-64, wy=20, fhx=0.06, fhz=-0.24)


add(Clip("air2", [], frames(2, 2, 2, 2, 2, 2, 2, 2, 2, 5), func=_wheel, events={"hit": 6}))

_dive = dict(_air, hz=1.0, hyaw=-24, syaw=-4, hpitch=14, spitch=16, kpitch=18, nfx=0.02, nfz=0.66, nfa=52, ffx=-0.24, ffz=0.62, ffa=80, nk=24, fk=14, nhx=0.24, nhz=0.06, nhy=-0.06, nel=-160, fel=-60, wa=-88, grip=1.0)
add(Clip("slam_fall", [
    (0, pose(_dive, hpitch=2, spitch=2, nfz=0.58, ffz=0.50, nhx=0.10, nhz=0.36, nel=-190, wa=60)),
    (2, pose(_dive, hpitch=8, spitch=10, nhx=0.22, nhz=0.30, wa=-30)),
    (4, pose(_dive)),
    (7, pose(_dive, nfz=0.68, ffz=0.66, nhz=0.03)),
], frames(2, 2, 3, 60)))
_stuck = dict(hz=0.50, hyaw=-30, syaw=-6, hpitch=36, spitch=32, kpitch=12, nfx=0.44, nfa=0, ffx=-0.52, ffz=0.16, ffa=40, nhx=0.36, nhz=-0.30, nhy=0.0, nel=-130, wa=-58, wy=0, grip=1.0)
add(Clip("slam_land", [
    (0, pose(_stuck, sqx=1.08, sqz=0.92)),
    (3, pose(_stuck, hz=0.52)),
    (8, pose(_stuck, hz=0.54, hpitch=33)),
    (12, pose(_stuck, hz=0.64, hpitch=22, spitch=20, nhx=0.32, nhz=-0.24, wa=-40, grip=0.6)),
    (16, pose(hz=0.76, hpitch=12, spitch=11, kpitch=5, nfx=0.40, ffx=-0.38, ffz=0.12, ffa=10, nhx=0.30, nhz=-0.36, wa=-24)),
    (20, pose(hz=0.84, hpitch=6, spitch=6, nfx=0.36, ffx=-0.31, nhx=0.26, wa=-28)),
], frames(3, 5, 4, 4, 4, 4)))

# ================================================================== the rest
add(Clip("hurt", [
    (0, pose(hz=0.86, hyaw=-10, syaw=18, hpitch=-24, spitch=-20, kpitch=-22, kyaw=24, nfx=0.36, nfz=0.26, nfa=-26, ffx=-0.24, nhx=0.10, nhz=-0.16, nhy=-0.24, wa=-108, wy=20, fhx=0.40, fhz=0.08, fhy=0.2, fel=-60)),
    (3, pose(hz=0.84, hyaw=-14, syaw=14, hpitch=-26, spitch=-16, kpitch=-14, kyaw=20, nfx=0.40, nfz=0.22, nfa=-24, ffx=-0.30, nhx=0.04, nhz=-0.20, nhy=-0.24, wa=-120, wy=16, fhx=0.38, fhz=0.02, fhy=0.2, fel=-60)),
    (7, pose(hz=0.82, hyaw=-24, syaw=4, hpitch=-10, spitch=-2, kpitch=-2, kyaw=12, nfx=0.38, nfz=0.12, nfa=-4, ffx=-0.36, nhx=0.12, nhz=-0.32, wa=-80, wy=16, fhx=0.16, fhz=-0.28)),
], frames(3, 4, 8)))

add(Clip("mantle", [
    (0, pose(hz=0.66, hyaw=-24, hpitch=12, spitch=8, kpitch=-14, nfx=0.04, nfz=0.10, nfa=50, ffx=-0.12, ffz=-0.02, ffa=70, nhx=0.24, nhz=0.26, nhy=-0.14, nel=-120, wa=128, wy=10, fhx=0.32, fhz=0.36, fel=-120)),
    (2, pose(hz=0.70, hyaw=-24, hpitch=26, spitch=16, kpitch=-6, nfx=0.12, nfz=0.26, nfa=40, ffx=-0.16, ffz=0.02, ffa=72, nhx=0.26, nhz=0.02, nhy=-0.14, nel=-140, wa=160, wy=10, fhx=0.32, fhz=0.10, fel=-140)),
    (4, pose(hz=0.70, hyaw=-26, hpitch=42, spitch=22, kpitch=6, nfx=0.24, nfz=0.36, nfa=12, ffx=-0.20, ffz=0.12, ffa=70, nhx=0.18, nhz=-0.36, nhy=-0.16, nel=-150, wa=184, wy=8, fhx=0.28, fhz=-0.42, fel=-150)),
    (6, pose(hz=0.64, hyaw=-28, hpitch=38, spitch=24, kpitch=10, nfx=0.32, nfz=0.12, nfa=0, ffx=-0.24, ffz=0.24, ffa=60, nhx=-0.06, nhz=-0.40, nhy=-0.18, wa=-166, wy=8, fhx=0.26, fhz=-0.44)),
    (8, pose(hz=0.74, hpitch=22, spitch=16, kpitch=8, nfx=0.32, ffx=-0.26, ffz=0.14, ffa=26, nhx=-0.08, nhz=-0.38, nhy=-0.16, wa=-140, wy=20, fhx=0.14, fhz=-0.42)),
], frames(2, 2, 2, 2, 3)))

_sip = dict(READY, hz=0.88, hyaw=-22, syaw=2, hpitch=0, spitch=0, nfx=0.26, ffx=-0.24, nhx=0.12, nhz=-0.46, wa=-44)
add(Clip("heal", [
    (0, pose(_sip, fhx=-0.06, fhz=-0.40, kpitch=8)),
    (4, pose(_sip, fhx=0.22, fhz=-0.18, fel=-90, kpitch=6)),
    (8, pose(_sip, fhx=0.22, fhz=0.12, fel=-60, kpitch=-10, spitch=-4)),
    (13, pose(_sip, hz=0.89, fhx=0.20, fhz=0.18, fel=-40, kpitch=-26, spitch=-10, hpitch=-3)),
    (26, pose(_sip, fhx=0.24, fhz=0.02, fel=-70, kpitch=-4, spitch=-2)),
    (31, pose(_sip, fhx=0.10, fhz=-0.36, kpitch=5, spitch=3)),
    (35, pose(hz=0.86, nhx=0.22, wa=-32)),
], frames(4, 4, 5, 13, 5, 4, 5)))

add(Clip("death", [
    (0, pose(hz=0.86, hyaw=-8, syaw=18, hpitch=-26, spitch=-22, kpitch=-26, kyaw=24, nfx=0.34, nfz=0.22, nfa=-22, ffx=-0.26, nhx=0.06, nhz=-0.14, nhy=-0.24, wa=-112, wy=18, fhx=0.40, fhz=0.12, fhy=0.2, fel=-60)),
    (5, pose(hz=0.80, hyaw=-14, syaw=12, hpitch=-14, spitch=-6, kpitch=-10, kyaw=18, nfx=0.30, ffx=-0.34, ffz=0.12, ffa=20, nhx=0.12, nhz=-0.34, wa=-96, wy=22, fhx=0.26, fhz=-0.14)),
    (10, pose(hz=0.60, hyaw=-24, hpitch=10, spitch=14, kpitch=14, nfx=0.26, ffx=-0.34, ffz=0.14, ffa=60, fk=-30, nhx=0.24, nhz=-0.34, wa=-44, wy=24, fhx=0.10, fhz=-0.42)),
    (15, pose(hz=0.44, hyaw=-28, hpitch=18, spitch=26, kpitch=34, nfx=0.24, ffx=-0.42, ffz=0.12, ffa=84, fk=-40, nhx=0.27, nhz=-0.30, wa=-30, wy=12, fhx=0.12, fhz=-0.52)),
    (22, pose(hz=0.42, hyaw=-30, hpitch=24, spitch=38, kpitch=54, nfx=0.24, ffx=-0.42, ffz=0.12, ffa=86, fk=-40, nhx=0.27, nhz=-0.32, wa=-26, wy=12, fhx=0.10, fhz=-0.56)),
    (30, pose(hz=0.42, hyaw=-30, hpitch=25, spitch=41, kpitch=60, nfx=0.24, ffx=-0.42, ffz=0.12, ffa=86, fk=-40, nhx=0.27, nhz=-0.33, wa=-25, wy=12, fhx=0.08, fhz=-0.57)),
], frames(5, 5, 5, 7, 8, 30)))
