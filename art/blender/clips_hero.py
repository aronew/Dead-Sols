"""Hero animation, written as key poses. Times are in game ticks (60 per second).

Rules these follow, because they are what makes the game feel fast:
  * the hit frame of the first two swings lands 6 ticks (0.1 s) after the press
  * one frame of anticipation at most, then a big gap to the strike pose (no in-betweens)
  * the follow-through is held, so the eye gets time to enjoy the pose
"""
from rig import Clip, periodic


def _run(phase):
    foot = [(0.00, 0.50, 0.17, -20), (0.10, 0.24, 0.10, 0), (0.22, -0.10, 0.10, 6), (0.34, -0.46, 0.19, 44),
            (0.46, -0.68, 0.44, 80), (0.58, -0.50, 0.64, 88), (0.70, -0.06, 0.58, 58), (0.82, 0.38, 0.50, 18),
            (0.92, 0.58, 0.32, -14)]
    body = [(0.02, 0.900), (0.12, 0.835), (0.26, 0.90), (0.38, 0.975), (0.52, 0.900), (0.62, 0.835), (0.76, 0.90),
            (0.88, 0.975)]
    fx, fz, fa = periodic(foot, phase + 0.5)
    nx, nz, na = periodic(foot, phase)
    hz, = periodic(body, phase)
    import math
    s = math.sin(2 * math.pi * phase)
    c = math.cos(2 * math.pi * phase)
    s2 = math.sin(4 * math.pi * phase)
    return dict(hz=hz, hyaw=24 + 8 * s, hpitch=17, spitch=13 + 2 * s2, syaw=2 - 16 * s, kpitch=7 + 2 * s2, kyaw=18,
                nfx=nx, nfz=nz, nfa=na, ffx=fx, ffz=fz, ffa=fa, nk=12, fk=12,
                nhx=-0.36 + 0.05 * c, nhz=-0.24 + 0.03 * s2, nhy=-0.24, nel=-150, wa=192 + 5 * s2,
                fhx=0.18 + 0.26 * s, fhz=-0.24 + 0.10 * abs(s), fhy=0.16, fel=-140)


def _idle(t):
    import math
    u = 2 * math.pi * t / 72
    b, b2 = math.sin(u), math.sin(u - 0.7)
    return dict(hz=0.912 + 0.010 * b, spitch=6 - 1.6 * b, hpitch=3, kpitch=4 + 1.2 * b2, nfx=-0.23, ffx=0.17,
                ffa=0, nfa=0, nhx=-0.02 + 0.008 * b2, nhz=-0.44 + 0.012 * b2, wa=-31 + 1.6 * b2,
                fhx=-0.06, fhz=-0.50 + 0.012 * b2, kyaw=24, syaw=4)


def frames(*durs):
    """Durations -> [(time, duration)] sampled at the start of each drawing."""
    out, t = [], 0
    for d in durs:
        out.append((t, d))
        t += d
    return out


READY = dict(hz=0.905, spitch=6, hpitch=3, kpitch=4, nfx=-0.23, ffx=0.17, nhx=-0.02, nhz=-0.44, wa=-31, fhx=-0.06,
             fhz=-0.50, kyaw=24, syaw=4)

CLIPS = {}


def add(c):
    CLIPS[c.name] = c


add(Clip("idle", [], frames(*[9] * 8), loop=True, func=_idle))
add(Clip("run", [], frames(*[3] * 10), loop=True, wind=26, func=lambda t: _run(t / 30.0)))

add(Clip("run_start", [
    (0, dict(READY, hz=0.86, hpitch=16, spitch=12, nfx=-0.30, ffx=0.10, nhx=-0.25, nhz=-0.36, wa=-150 + 360, kpitch=6)),
    (4, dict(hz=0.90, hpitch=22, spitch=14, nfx=-0.52, nfz=0.18, nfa=48, ffx=0.34, ffz=0.36, ffa=8, nhx=-0.36, nhz=-0.22,
             wa=190, fhx=0.34, fhz=-0.16, syaw=-8)),
], frames(3, 3), wind=12))

add(Clip("run_stop", [
    (0, dict(READY, hz=0.86, hpitch=-10, spitch=-4, nfx=-0.30, ffx=0.46, ffa=-14, nhx=0.10, nhz=-0.40, wa=-30, fhx=-0.10,
             fhz=-0.34, kpitch=2)),
    (8, dict(READY, hz=0.88, hpitch=0, spitch=4)),
], frames(4, 4), wind=4))

add(Clip("jump", [
    (0, dict(hz=1.0, hpitch=6, spitch=8, kpitch=-6, kyaw=22, nfx=-0.18, nfz=0.16, nfa=62, ffx=0.20, ffz=0.46, ffa=30,
             nhx=-0.22, nhz=-0.40, wa=214, fhx=0.26, fhz=-0.02, fel=-90, nk=10, fk=20)),
    (6, dict(hz=1.0, nfx=-0.24, nfz=0.12, nfa=72, ffx=0.17, ffz=0.52, ffa=36, wa=208, fhz=0.02), "out"),
], frames(3, 60), fall=-30))

add(Clip("apex", [
    (0, dict(hz=1.0, hpitch=8, spitch=10, kpitch=2, kyaw=22, nfx=-0.24, nfz=0.36, nfa=60, ffx=0.18, ffz=0.50, ffa=26,
             nhx=-0.26, nhz=-0.30, wa=200, fhx=0.32, fhz=-0.12, nk=10, fk=20)),
    (8, dict(nfz=0.40, ffz=0.46, nhz=-0.22, wa=194, fhz=-0.06)),
], frames(4, 60), fall=4))

add(Clip("fall", [
    (0, dict(hz=1.0, hpitch=2, spitch=8, kpitch=9, kyaw=24, nfx=-0.20, nfz=0.32, nfa=44, ffx=0.20, ffz=0.26, ffa=18,
             nhx=-0.30, nhz=-0.08, wa=176, fhx=0.34, fhz=0.10, fhy=0.26, nk=10, fk=20, nel=-160, fel=-60)),
    (8, dict(nhz=0.00, wa=168, fhz=0.16, nfz=0.36, ffz=0.24)),
    (16, dict(nhz=-0.04, wa=172, fhz=0.13, nfz=0.34, ffz=0.26)),
], frames(4, 4, 4, 4), loop=False, fall=46))

add(Clip("land", [
    (0, dict(READY, hz=0.70, hpitch=20, spitch=18, kpitch=10, nfx=-0.30, ffx=0.26, nhx=-0.26, nhz=-0.30, wa=188, fhx=0.30,
             fhz=-0.36, sqx=1.05, sqz=0.95)),
    (4, dict(hz=0.76, hpitch=14, spitch=14, sqx=1.0, sqz=1.0)),
    (12, dict(READY, wa=329)),
], frames(3, 3, 3)))

# Double jump: one tight forward somersault, coat and blade drawing a circle.
add(Clip("flip", [
    (0, dict(hz=0.86, hpitch=30, spitch=30, kpitch=36, nfx=0.10, nfz=0.42, nfa=50, ffx=0.26, ffz=0.50, ffa=40, nhx=0.02,
             nhz=-0.30, wa=210, fhx=0.24, fhz=-0.30, nk=30, fk=30, brot=0, bpz=0.10)),
    (20, dict(brot=360, wa=210), "out"),
    (24, dict(hz=1.0, hpitch=8, spitch=10, kpitch=2, nfx=-0.24, nfz=0.36, ffx=0.18, ffz=0.50, nhx=-0.26, nhz=-0.30,
              wa=200, fhx=0.32, fhz=-0.12)),
], frames(2, 2, 3, 3, 3, 3, 4, 4), fall=-6))

# Dodge: 24 ticks. A low spin like a dial snapping round. The coat flares, the lining flashes,
# and the flash of marigold is the player's "I am invulnerable" signal.
_spin = dict(hz=0.66, hpitch=20, spitch=16, kpitch=16, nfx=-0.34, nfz=0.13, nfa=34, ffx=0.30, ffz=0.11, ffa=6,
             nhx=-0.20, nhz=-0.30, fhx=0.20, fhz=-0.30, wa=186, flare=1.5)
add(Clip("roll", [
    (0, dict(READY, hz=0.74, hpitch=24, spitch=16, kpitch=10, nfx=-0.40, nfz=0.13, nfa=34, ffx=0.30, nhx=-0.24, nhz=-0.32,
             wa=196, fhx=0.34, fhz=-0.28, hyaw=20, kyaw=18, flare=0.4)),
    (3, dict(_spin, hyaw=-40, kyaw=-30)),
    (15, dict(_spin, hyaw=-290, kyaw=-290), "lin"),
    (20, dict(hz=0.74, hyaw=-336, kyaw=-340, flare=0.7, nhx=-0.30, nhz=-0.26, wa=192)),
    (24, dict(hz=0.84, hpitch=18, spitch=14, kpitch=7, flare=0.1)),
], frames(3, 3, 3, 3, 3, 3, 3, 3), wind=14))

# ---- three-hit chain -------------------------------------------------------
# Each swing ends where the next one starts, so the chain reads as one long line.
# 1: overhand cut, high-back to low, finishing wrapped around the far side
add(Clip("atk1", [
    (0, dict(hz=0.90, hpitch=-8, hyaw=30, spitch=-12, syaw=34, kpitch=0, kyaw=18, nfx=-0.34, ffx=0.22, ffz=0.16, ffa=-12,
             nhx=-0.26, nhz=0.26, nhy=-0.24, nel=-190, wa=118, fhx=0.30, fhz=-0.16, fhy=0.16)),
    (3, dict(nhx=-0.32, nhz=0.30, wa=140), "out"),
    (6, dict(hz=0.76, hpitch=20, hyaw=6, spitch=20, syaw=-22, kpitch=8, kyaw=20, nfx=-0.62, nfa=34, nfz=0.15, ffx=0.50, ffz=0.10,
             ffa=0, nhx=0.50, nhz=-0.12, nhy=-0.10, nel=-110, wa=-12, fhx=-0.30, fhz=-0.22, sqx=1.03, sqz=0.98), "hold"),
    (10, dict(nhx=0.06, nhz=-0.42, nhy=0.10, wa=-158, spitch=26, syaw=-48, hyaw=-4, sqx=1, sqz=1, wy=-14), "hold"),
    (18, dict(hz=0.78, nhx=0.02, nhz=-0.44, wa=-164, spitch=24), "out"),
    (26, dict(hz=0.84, hpitch=12, spitch=14, syaw=-20, nfx=-0.40, ffx=0.34, nhx=-0.10, nhz=-0.40, wa=-172), "smooth"),
    (30, dict(READY, wy=0), "hold"),
], frames(3, 3, 4, 6, 6, 4, 4), events={"hit": 6}))

# 2: rising backhand, out of the wrapped pose up to high-back
add(Clip("atk2", [
    (0, dict(hz=0.74, hpitch=22, hyaw=-6, spitch=26, syaw=-54, kpitch=8, kyaw=18, nfx=-0.56, nfa=30, nfz=0.14, ffx=0.44,
             nhx=0.00, nhz=-0.44, nhy=0.10, nel=-120, wa=-166, wy=-14, fhx=-0.18, fhz=-0.34)),
    (3, dict(nhx=-0.04, wa=-176, syaw=-60), "out"),
    (6, dict(hz=0.94, hpitch=6, hyaw=32, spitch=-2, syaw=28, kpitch=-2, kyaw=22, nfx=-0.36, nfa=34, nfz=0.15, ffx=0.50, nhx=0.52,
             nhz=0.06, nhy=-0.24, nel=-140, wa=14, wy=0, fhx=-0.26, fhz=-0.40, sqx=0.98, sqz=1.03), "hold"),
    (10, dict(nhx=0.00, nhz=0.42, wa=138, spitch=-14, hpitch=-4, syaw=40, sqx=1, sqz=1, nel=-190), "hold"),
    (18, dict(hz=0.92, nhx=-0.06, nhz=0.40, wa=146, spitch=-10), "out"),
    (26, dict(READY, nhx=0.02, nhz=-0.10, wa=70, hz=0.89), "smooth"),
    (30, dict(READY)),
], frames(3, 3, 4, 6, 6, 4, 4), events={"hit": 6}))

# 3: two-handed finisher. The only one with a real wind-up (14 ticks), and it steps in hard.
add(Clip("atk3", [
    (0, dict(hz=0.90, hpitch=-8, hyaw=34, spitch=-14, syaw=30, kpitch=2, kyaw=16, nfx=-0.30, ffx=0.16, ffz=0.18, ffa=-6,
             nhx=-0.16, nhz=0.36, nhy=-0.18, nel=-200, wa=136, grip=1.0)),
    (6, dict(hz=0.98, hpitch=-16, spitch=-18, nhx=-0.26, nhz=0.38, wa=166, ffx=0.30, ffz=0.42, ffa=10, nfa=24, nfz=0.14), "out"),
    (13, dict(hz=1.03, hpitch=-20, nhx=-0.30, nhz=0.38, wa=178, ffx=0.40, ffz=0.50), "out"),
    (14, dict(hz=0.62, hpitch=30, hyaw=2, spitch=30, syaw=-24, kpitch=12, kyaw=20, nfx=-0.72, nfa=48, nfz=0.18, ffx=0.56,
              ffz=0.10, ffa=0, nhx=0.46, nhz=-0.34, nhy=-0.06, nel=-120, wa=-14, sqx=1.05, sqz=0.95), "hold"),
    (18, dict(hz=0.60, nhx=0.42, nhz=-0.42, wa=-19, sqx=1, sqz=1), "out"),
    (30, dict(hz=0.62, hpitch=27, spitch=27), "smooth"),
    (40, dict(READY, hz=0.80, hpitch=14, spitch=14, nhx=0.20, nhz=-0.40, wa=-28, grip=0.4, nfz=0.12, nfa=10, nfx=-0.40, ffx=0.34)),
    (44, dict(READY, grip=0.0, nfz=0.10, nfa=0)),
], frames(3, 4, 7, 4, 7, 5, 5, 5, 4), events={"hit": 14}))

# ---- air -------------------------------------------------------------------
add(Clip("air_atk", [
    (0, dict(hz=1.0, hpitch=-6, spitch=-10, syaw=32, hyaw=30, kpitch=2, kyaw=18, nfx=-0.26, nfz=0.34, nfa=56, ffx=0.18, ffz=0.48,
             ffa=20, nhx=-0.24, nhz=0.32, wa=136, nel=-190, fhx=0.32, fhz=-0.06, nk=10, fk=20)),
    (6, dict(hpitch=22, spitch=20, syaw=-26, hyaw=8, kpitch=10, nfx=-0.46, nfz=0.46, nfa=74, ffx=0.26, ffz=0.40, nhx=0.48,
             nhz=-0.14, nhy=-0.10, nel=-110, wa=-20, fhx=-0.28, fhz=-0.18), "hold"),
    (10, dict(nhx=0.06, nhz=-0.42, nhy=0.10, wa=-150, syaw=-46, wy=-12), "hold"),
    (17, dict(nhx=0.02, wa=-160), "out"),
    (24, dict(hpitch=8, spitch=10, syaw=6, hyaw=28, nfx=-0.24, nfz=0.36, ffx=0.18, ffz=0.46, nhx=-0.16, nhz=-0.34, nhy=-0.2,
              wa=-168, wy=0)),
], frames(3, 3, 4, 6, 5, 4), fall=10, events={"hit": 6}))

add(Clip("slam_fall", [
    (0, dict(hz=1.0, hpitch=10, spitch=14, kpitch=16, kyaw=18, nfx=-0.24, nfz=0.56, nfa=66, ffx=0.10, ffz=0.62, ffa=50, nhx=0.20,
             nhz=0.12, nhy=-0.10, wa=-90, wr=0, grip=1.0, nel=-160, fel=-60, nk=18, fk=26, syaw=-6)),
    (6, dict(nhx=0.22, nhz=0.02, nfz=0.60, ffz=0.64), "out"),
], frames(3, 60), fall=60))
add(Clip("slam_land", [
    (0, dict(READY, hz=0.60, hpitch=30, spitch=30, kpitch=14, nfx=-0.50, nfa=30, nfz=0.14, ffx=0.40, nhx=0.44, nhz=-0.40, nhy=-0.08,
             wa=-18, grip=1.0, nel=-120, sqx=1.08, sqz=0.92, flare=0.8)),
    (4, dict(hz=0.63, sqx=1, sqz=1), "out"),
    (14, dict(hz=0.68, hpitch=24, spitch=24, flare=0)),
    (24, dict(READY, grip=0.0)),
], frames(4, 5, 5, 5, 5)))

# ---- the rest --------------------------------------------------------------
add(Clip("hurt", [
    (0, dict(hz=0.86, hpitch=-22, spitch=-16, kpitch=-18, kyaw=30, nfx=-0.30, ffx=0.34, ffz=0.24, ffa=-24, nhx=-0.12, nhz=-0.20,
             wa=-120, fhx=0.38, fhz=0.06, fel=-60)),
    (10, dict(hz=0.88, hpitch=-12, spitch=-6, kpitch=-6, ffz=0.10, ffa=0)),
], frames(6, 8), wind=-18))

add(Clip("mantle", [
    (0, dict(hz=0.70, hpitch=20, spitch=14, kpitch=-6, nfx=-0.06, nfz=-0.02, nfa=66, ffx=0.04, ffz=0.20, ffa=40, nhx=0.22, nhz=0.30,
             nhy=-0.16, fhx=0.30, fhz=0.34, wa=230, nel=-120, fel=-120)),
    (6, dict(hz=0.72, hpitch=40, spitch=20, kpitch=10, nfx=-0.10, nfz=0.10, ffx=0.26, ffz=0.24, ffa=10, nhx=0.20, nhz=-0.42,
             fhx=0.32, fhz=-0.44, wa=200)),
    (12, dict(READY, hz=0.80, hpitch=18, wa=196, nhx=-0.2, nhz=-0.34)),
], frames(4, 4, 4)))

add(Clip("death", [
    (0, dict(hz=0.86, hpitch=-24, spitch=-20, kpitch=-24, nfx=-0.24, ffx=0.30, ffz=0.2, nhx=0.0, nhz=-0.2, wa=-140, fhx=0.4,
             fhz=0.1)),
    (14, dict(hz=0.56, hpitch=16, spitch=30, kpitch=40, nfx=-0.40, nfa=74, nfz=0.12, ffx=0.20, ffz=0.10, ffa=0, nhx=0.18, nhz=-0.40,
              wa=-60, fhx=0.2, fhz=-0.5)),
    (40, dict(hz=0.50, hpitch=24, spitch=44, kpitch=62, nhx=0.24, nhz=-0.46, wa=-22)),
], frames(8, 6, 7, 7, 8, 30)))
