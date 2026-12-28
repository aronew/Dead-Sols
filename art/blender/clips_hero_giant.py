"""The giant sword: slow and huge. Every swing takes the whole body: the blade is stuck in the ground, she rips it out, lets the
weight turn her once around, jumps after it, and brings it down. She carries it on her shoulder and drags it when she runs.
"""
import math

from hero_giant import D
from moves import _ball, _down, _run, _top, _up, READY, again, aim, drawn, frames, keyed, on_floor, pose, shared

CLIPS = {}


def add(c):
    CLIPS[c.name] = c


def drag(p, at=0.015):
    """The far corner of the blade scrapes along the ground behind her."""
    return on_floor({**p, "wr": 180}, D, 2.02, -0.14, at=at)


# ================================================================== carried
CARRY = dict(READY, hz=0.885, hyaw=16, hpitch=-2, spitch=-1, syaw=10, kpitch=2, kyaw=18, nfx=0.33, ffx=-0.31, nhx=0.27, nhz=-0.05, nhy=0.02, nel=-75,
             wa=154, wy=0, wr=180, wz=-9, fhx=0.00, fhz=-0.52, fhy=0.27, fel=175)
SHOULDER = pose(CARRY)
STAND = pose(hz=0.945, hyaw=60, syaw=2, hpitch=0, spitch=-1, kpitch=0, kyaw=30, nfx=-0.31, nfy=-0.13, ffx=0.31, ffy=0.05,
             nhx=-0.13, nhz=-0.385, nhy=-0.13, nel=180, fhx=0.225, fhz=-0.05, fhy=0.03, fel=-78, wa=157, wy=0, wr=180, wz=-9, other=1)
add(drawn("idle", [(60, STAND)], loop=True))


def _pull(u):
    s, c, s2 = math.sin(math.tau * u), math.cos(math.tau * u), math.sin(2 * math.tau * u)
    return drag(pose({**_run(u), "hyaw": -14 + 7 * s, "hpitch": 28, "spitch": 22 + 2 * s2, "syaw": 24 - 6 * s, "kpitch": 9 + 2 * s2, "kyaw": 8,
                      "nhx": -0.40 + 0.03 * c, "nhz": -0.27 + 0.02 * s2, "nhy": -0.16, "nel": -160, "wy": 0, "grip": 1.0, "fel": -120}))


add(drawn("run", [(2, _pull(i / 15)) for i in range(15)], loop=True))
_both = dict(wr=180, grip=1.0, wy=0, nhy=-0.14)
_s = [p for p in (dict(_both, hyaw=0, syaw=22, hpitch=12, spitch=10, nhx=0.02, nhz=-0.02, wa=170, wz=0), dict(_both, hyaw=-6, syaw=26, hpitch=20, spitch=16, nhx=-0.24, nhz=-0.12, nel=-170, wa=188),
                  dict(_both, hyaw=-12, syaw=26, hpitch=26, spitch=20, nhx=-0.38, nhz=-0.24, nel=-165, wa=203))]
add(again("run_start", *_s))
_h = [dict(_both, hyaw=-4, syaw=30, hpitch=-4, spitch=6, nhx=-0.36, nhz=-0.30, nel=-165, wa=204), dict(_both, hyaw=4, syaw=26, hpitch=0, spitch=8, nhx=-0.28, nhz=-0.24, nel=-170, wa=196),
      dict(_both, hyaw=8, syaw=20, hpitch=4, spitch=6, nhx=-0.02, nhz=0.02, nel=-170, wa=172, grip=0.6), dict(wr=180, hyaw=12, syaw=12, hpitch=1, spitch=2, nhx=0.24, nhz=-0.01, nhy=0.0, nel=-80, wa=158, wz=-9, fhx=0.04, fhz=-0.46, fhy=0.26, fel=170)]
add(again("run_stop", *_h))
add(again("turn", dict(_both, wr=0, hyaw=10, syaw=-6, nhx=0.34, nhz=-0.34, nhy=-0.12, nel=-120, wa=-22, wy=12), dict(_both, hyaw=-10, syaw=26, nhx=-0.02, nhz=-0.40, nhy=-0.28, nel=-150, wa=214, wy=58),
          dict(_both, hyaw=-14, syaw=26, nhx=-0.36, nhz=-0.27, nhy=-0.18, nel=-165, wa=203, wy=12), ticks=(3, 3, 3)))

# ================================================================== in the air: it hangs after her
_hang = dict(_both, syaw=20, spitch=12, nhx=-0.32, nel=-165)
add(again("jump", dict(_hang, nhz=-0.36, wa=228, hyaw=-14), dict(_hang, nhz=-0.36, wa=233, hyaw=-14), dict(_hang, nhz=-0.34, wa=229, hyaw=-14), dict(_hang, nhz=-0.32, wa=222, hyaw=-14)))
add(again("apex", dict(_hang, nhz=-0.27, wa=212, hyaw=-14), dict(_hang, nhz=-0.21, wa=202, hyaw=-14), dict(_hang, nhz=-0.14, wa=192, hyaw=-14)))
add(again("fall", dict(_hang, nhz=-0.05, wa=180, hyaw=-14), dict(_hang, nhx=-0.28, nhz=0.04, wa=170, hyaw=-14), dict(_hang, nhx=-0.26, nhz=0.10, wa=164, hyaw=-14), dict(_hang, nhx=-0.27, nhz=0.08, wa=167, hyaw=-14)))
_down1 = drag(pose({**_both, "hz": 0.60, "hyaw": -10, "syaw": 28, "hpitch": 26, "spitch": 22, "kpitch": 8, "nfx": 0.44, "ffx": -0.36, "ffa": 12, "ffz": 0.12, "nhx": -0.38, "nhz": -0.26, "nel": -165, "sqx": 1.05, "sqz": 0.95}))
add(drawn("land", [(3, _down1), (3, drag({**_down1, "hz": 0.68, "hpitch": 18, "spitch": 16, "nhx": -0.32, "sqx": 1.0, "sqz": 1.0})),
                   (4, pose({**_both, "hz": 0.80, "hyaw": 4, "syaw": 22, "hpitch": 8, "spitch": 8, "nfx": 0.36, "ffx": -0.30, "nhx": -0.06, "nhz": 0.0, "nel": -170, "wa": 174}))]))
_deep = {**_down1, "hz": 0.47, "hpitch": 32, "spitch": 28, "kpitch": 6, "nfx": 0.48, "ffx": -0.42, "ffz": 0.16, "ffa": 44, "fk": -14, "nhz": -0.22, "sqx": 1.06, "sqz": 0.94}
add(drawn("land_hard", [(3, drag(_deep)), (7, drag({**_deep, "hz": 0.49, "sqx": 1.0, "sqz": 1.0})), (4, drag({**_deep, "hz": 0.58, "hpitch": 24, "spitch": 22, "ffz": 0.13, "ffa": 20, "sqx": 1.0, "sqz": 1.0})),
                        (4, pose({**_both, "hz": 0.72, "hyaw": 0, "syaw": 24, "hpitch": 14, "spitch": 12, "nfx": 0.40, "ffx": -0.34, "nhx": -0.22, "nhz": -0.10, "nel": -170, "wa": 186})),
                        (4, pose({**_both, "hz": 0.84, "hyaw": 8, "syaw": 18, "hpitch": 4, "spitch": 4, "nfx": 0.32, "ffx": -0.29, "nhx": 0.08, "nhz": 0.03, "nel": -120, "wa": 166, "grip": 0.5}))]))

# ================================================================== 1: she rips it out of the ground
_set = drag(pose({**_both, "hz": 0.70, "hyaw": 0, "syaw": 38, "hpitch": 10, "spitch": 12, "kpitch": 4, "kyaw": 10, "nfx": 0.44, "ffx": -0.42, "ffz": 0.12, "ffa": 10, "nhx": -0.40, "nhz": -0.28, "nel": -165}))
_pullout = drag({**_set, "hz": 0.655, "hpitch": 24, "spitch": 20, "kpitch": 8, "nfx": 0.60, "ffx": -0.52, "ffz": 0.16, "ffa": 34, "nhx": -0.42, "nhz": -0.24})
_ripped = pose(hz=0.70, hyaw=-20, syaw=-14, hpitch=-4, spitch=-6, kpitch=0, kyaw=6, nfx=0.66, nfa=0, ffx=-0.60, ffz=0.15, ffa=30, nhx=0.44, nhz=-0.20, nhy=-0.04, nel=-110, wa=16, wy=0, wr=0, grip=1.0, fel=-100)
_heave = [(4, pose(CARRY, hz=0.84, hyaw=0, syaw=16, hpitch=-6, spitch=-4, nfx=0.40, ffx=-0.36, nhx=0.24, nhz=0.10, nhy=-0.04, nel=-130, wa=92, wr=34, wz=0, grip=1.0)),
          (4, pose(CARRY, hz=0.88, hyaw=10, syaw=16, hpitch=-2, spitch=-2, nfx=0.33, ffx=-0.31, nhx=0.22, nhz=0.04, nhy=0.0, wa=132, wr=180, grip=0.5)),
          (4, pose(CARRY, hz=0.895, nhz=-0.07, wa=157))]
add(keyed("atk1", [
    (0, pose(CARRY, hz=0.86, hyaw=6, syaw=24, hpitch=0, spitch=2, nfx=0.32, ffx=-0.32, nhx=-0.04, nhz=0.06, nhy=-0.10, nel=-170, wa=172, wz=0, grip=1.0)),
    (3, pose(_set, hz=0.80, hpitch=2, spitch=4, nfx=0.36, ffx=-0.38, nhx=-0.30, nhz=-0.10, wa=190)),
    (6, _set), (10, _pullout),
    (13, pose(_pullout, hz=0.68, hyaw=-6, syaw=18, hpitch=14, spitch=10, nfx=0.64, nhx=-0.06, nhz=-0.42, nhy=-0.24, nel=-140, wa=222, wy=62, wr=150)),
    (15, pose(_ripped, hz=0.68, hyaw=-14, syaw=2, hpitch=4, spitch=2, nhx=0.34, nhz=-0.40, nhy=-0.16, wa=-26, wy=34, wr=40)),
    (17, _ripped), (20, pose(_ripped, hz=0.76, hpitch=-9, spitch=-9, nhx=0.40, nhz=0.02, wa=40)),
    (24, pose(_ripped, hz=0.735, hpitch=-6, spitch=-6, nhx=0.42, nhz=-0.06, wa=33)), (31, pose(_ripped, hz=0.74, hpitch=-5, spitch=-5, nhx=0.42, nhz=-0.07, wa=31)),
    (35, _heave[0][1]), (39, _heave[1][1]), (43, _heave[2][1]),
], (3, 3, 4, 3, 2, 2, 3, 4, 7, 4, 4, 4, 4), events={"hit": 17}))


# ================================================================== 2: the weight turns her once around
def _turn(way, tilt=0.0, reach=0.45, lead=66, head=None, **k):
    """way: where the blade points, seen from above: 0 forward, -90 away from the viewer, -180 back. She hangs on the end of it."""
    b, yaw = math.radians(way), way + lead
    d = (math.cos(b), -math.sin(b))
    y, r = (yaw + 180) % 360 - 180, math.radians(yaw)
    lift = 0.5 - 0.5 * math.cos(r)                             # one leg flies out when her back is turned
    return pose(**{**dict(hz=0.80 + 0.08 * lift, hx=-0.10 * d[0], hyaw=y, syaw=-8, hpitch=-13 * d[0], spitch=-9 * d[0], kpitch=6 * d[0], kyaw=y if head is None else head,
                          nhx=d[0] * reach, nhy=d[1] * reach, nhz=-0.17, nel=-90, fel=-90, grip=1.0, **aim(d[0], d[1], math.tan(math.radians(tilt))), wr=0 if d[0] >= 0 else 180,
                          nfx=0.34 * math.cos(r) - 0.12 * math.sin(r), nfy=-0.10 - 0.12 * math.sin(r), nfz=0.11 + 0.34 * lift, nfa=6 + 52 * lift, nk=10,
                          ffx=-0.32 * math.cos(r) - 0.10 * d[0], ffy=0.08 + 0.06 * math.sin(r), ffz=0.11 + 0.05 * lift, ffa=22), **k})


def _twirl(k):
    way = (8, -14, -44, -84, -124, -164, -204, -246, -290, -336, -378, -416, -452, -486, -514)[k]
    tilt = (24, 16, 9, 5, 3, 2, 1, 0, -2, -3, -3, -4, -6, -10, -14)[k]
    seen = way + 62
    return _turn(way, tilt, head=6 if seen > -60 else None if seen > -250 else 6)


_low = drag(pose({**_both, "hz": 0.62, "hyaw": -6, "syaw": 34, "hpitch": 22, "spitch": 20, "kpitch": 4, "kyaw": 8, "nfx": 0.46, "ffx": -0.44, "ffz": 0.13, "ffa": 22, "nhx": -0.40, "nhz": -0.26, "nel": -165}))
add(drawn("atk2", [(3, _twirl(0)), (3, _twirl(1))] + [(2, _twirl(k)) for k in range(2, 13)] + [(3, _twirl(13)), (3, _low), (6, drag({**_low, "hz": 0.60})), (5, drag({**_low, "hz": 0.68, "hpitch": 16}))], events={"hit": 22}))

# ================================================================== 3: she jumps after it, 4: and brings it down
_tuck = dict(_top, hz=0.96, hyaw=-14, syaw=6, hpitch=16, spitch=8, kpitch=14, kyaw=8, nfx=0.16, nfz=0.58, nfa=40, ffx=-0.08, ffz=0.42, ffa=62, nk=26, fk=22,
             nhx=0.06, nhz=0.47, nhy=-0.04, nel=-200, fel=-200, wa=246, wr=180, grip=1.0)
add(drawn("atk3", [(3, drag({**_low, "hz": 0.56, "hpitch": 30, "spitch": 24})), (2, pose(_low, hz=0.92, hpitch=22, spitch=14, nfx=0.34, nfz=0.24, nfa=0, ffx=-0.52, ffz=0.20, ffa=58, nhx=-0.34, nhz=-0.12, wa=212)),
                   (3, pose(_tuck, hz=1.0, hpitch=12, nfz=0.46, ffx=-0.30, ffz=0.24, ffa=70, nhx=-0.16, nhz=0.30, wa=228)), (4, pose(_tuck, nhx=0.0, nhz=0.44, wa=240)), (60, pose(_tuck))], events={"hit": 5}))
_over = dict(_tuck, hpitch=-6, spitch=-12, kpitch=14, nfx=0.24, nfz=0.44, nfa=20, ffx=-0.22, ffz=0.36, ffa=66, nhx=-0.06, nhz=0.46, wa=160)
add(drawn("slam_fall", [(3, pose(_over, hpitch=4, spitch=-4, nhx=0.02, nhz=0.47, wa=200)), (3, pose(_over, wa=172)), (2, pose(_over, wa=156, wr=62)), (60, pose(_over, wa=142, wr=0))]))
_down4 = dict(hz=0.56, hyaw=-22, syaw=-8, hpitch=30, spitch=26, kpitch=10, kyaw=6, nfx=0.62, nfa=0, ffx=-0.72, ffz=0.18, ffa=48, nhx=0.38, nhz=-0.40, nhy=-0.02, nel=-120, wa=-15, wy=0, wr=0, grip=1.0, fel=-110)
add(drawn("slam_land", [(2, pose(_down4, hz=0.66, hpitch=12, spitch=8, nfx=0.52, ffx=-0.50, nhx=0.34, nhz=0.24, nel=-160, wa=46)), (5, pose(_down4, sqx=1.06, sqz=0.94)), (9, pose(_down4, hz=0.545, nhz=-0.43, wa=-17)),
                        (6, pose(_down4, hz=0.56, hpitch=26, nhz=-0.42, wa=-16)), (5, pose(_down4, hz=0.64, hpitch=10, spitch=12, nfx=0.56, ffx=-0.58, nhx=0.36, nhz=-0.34, wa=-6)),
                        (4, pose(_down4, hz=0.74, hyaw=-10, syaw=0, hpitch=-2, spitch=2, nfx=0.46, ffx=-0.44, ffz=0.12, ffa=14, nhx=0.38, nhz=-0.12, wa=36)), *_heave], events={"hit": 2}))

# ================================================================== out of the dodge: once round with it, flat above the ground
_flat = dict(hz=0.56, hyaw=-34, syaw=-20, hpitch=28, spitch=20, kpitch=8, kyaw=6, nfx=0.72, nfa=0, ffx=-0.78, ffz=0.18, ffa=52, nhx=0.44, nhz=-0.30, nhy=-0.02, nel=-115, wa=2, wy=0, wr=24, grip=1.0, fel=-110)
add(drawn("rush", [(3, drag({**_pullout, "hz": 0.60, "nfx": 0.50})), (2, pose(_pullout, hz=0.57, hyaw=-10, syaw=10, hpitch=26, spitch=18, nfx=0.66, nhx=-0.02, nhz=-0.40, nhy=-0.28, nel=-140, wa=200, wy=66, wr=120)),
                   (2, pose(_flat, hyaw=-24, syaw=-4, nhx=0.32, nhz=-0.36, nhy=-0.18, wa=-10, wy=40, wr=50)), (3, pose(_flat, sqx=1.03, sqz=0.98)), (4, pose(_flat, hyaw=-42, syaw=-30, nhx=0.36, nhz=-0.26, nhy=0.14, wa=8, wy=-34)),
                   (6, pose(_flat, hz=0.575, hyaw=-42, syaw=-30, nhx=0.34, nhz=-0.24, nhy=0.15, wa=11, wy=-38)), (4, pose(_flat, hz=0.70, hyaw=-20, syaw=-8, hpitch=10, spitch=8, nfx=0.52, ffx=-0.52, ffz=0.13, ffa=18, nhx=0.36, nhz=-0.06, wa=44, wy=-10)),
                   *_heave], events={"hit": 7}))

# ================================================================== in the air: over the head and down, and the weight folds her in half
_cut = dict(_up, hz=0.98, hyaw=-24, syaw=-8, hpitch=26, spitch=22, kpitch=12, nfx=0.20, nfz=0.50, nfa=34, ffx=-0.40, ffz=0.46, ffa=78, nhx=0.46, nhz=-0.06, nhy=-0.04, nel=-120, wa=-4, wr=0, grip=1.0, fel=-110)
add(drawn("air1", [(3, pose(_tuck, hpitch=2, spitch=-6, nfz=0.50, ffx=-0.24, ffz=0.34, nhx=-0.10, nhz=0.42, wa=214)), (3, pose(_tuck, hpitch=-8, spitch=-14, nfx=0.24, nfz=0.44, ffx=-0.30, ffz=0.40, ffa=72, nhx=-0.12, nhz=0.44, wa=188)),
                   (2, pose(_cut, hpitch=6, spitch=2, nhx=0.20, nhz=0.36, nel=-170, wa=70)), (3, pose(_cut)), (3, pose(_cut, hpitch=34, spitch=28, nfz=0.56, ffz=0.54, nhx=0.34, nhz=-0.36, wa=-50)),
                   (4, pose(_cut, hpitch=34, spitch=28, nfz=0.56, ffz=0.54, nhx=0.14, nhz=-0.44, nhy=-0.12, wa=-94)), (5, pose(_cut, hpitch=22, spitch=18, nhx=-0.10, nhz=-0.42, nhy=-0.20, wa=-126, wr=130)),
                   (60, pose({**_up, **_hang}, hpitch=12, nhz=-0.32, wa=218))], events={"hit": 8}))

# ================================================================== what she does with it on the floor behind her, or turning with her
_trail = dict(floor=(2.02, -0.14, 172, 262), wy=0, wr=180, wz=-9)
add(shared("roll", D, _trail))
add(shared("slide", D, dict(floor=(2.02, -0.14, 180, 250), wy=0, wr=180, wz=-9)))          # it drags on behind her, as when she runs
add(shared("flip", D, wy=0, wr=180, wz=-9))
add(shared("low", D, dict(floor=(2.02, -0.14, 180, 250), wy=0, wr=180, wz=-9)))            # flat behind her, right over the floor
add(shared("mantle", D, dict(way=246, wy=0, wr=180, wz=-9), dict(way=238, wy=0, wr=180, wz=-9), _trail))
add(shared("heal", D, dict(floor=(2.02, -0.14, 0, -70), wy=0, wr=0)))
add(shared("hurt", D, _trail))
add(shared("death", D, _trail))
add(shared("iai", D, dict(way=184, wy=0, wr=180), dict(wy=0, wr=0)))
