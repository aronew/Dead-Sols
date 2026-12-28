"""The long katana: calm, upright, patient. The sword stays in its scabbard at her hip until it cuts, and after a cut it goes back
in, slowly. One long draw, a rising cut on her toes, a cut down with both hands, then the sheath: that is when it all falls apart.
"""
import math

from mathutils import Vector

from hero_long import D
from moves import _ball, _down, _run, _top, _up, READY, again, drawn, pose, settle, shared, solve, DEFAULT

CLIPS = {}
OUT, SHUT, HALF, LAST, NOT = 5, 1, 2, 3, 4              # pictures of the sword: bare, both together, half in, nearly in, none
EMPTY, BOTH = 3, 1                                      # pictures of the scabbard: empty, with the sword in it


def add(c):
    CLIPS[c.name] = c


def flat(p):
    return {**DEFAULT, **p, "brot": 0, "ox": 0, "oz": 0}


def at_hip(p, x=0.17, z=0.075, y=0.16):
    """Her far hand goes to her hip, where the mouth of the scabbard is: x forward, z up, y away from the viewer."""
    T = solve({**flat(p), "grip": 0}, D)
    c = T["chest"]
    at = T["hips"] @ Vector((y, z, x)) - (c.translation + c.col[1].xyz * D["sh_up"])
    return {**p, "fhx": at.x / D["scale"], "fhy": at.y / D["scale"], "fhz": at.z / D["scale"]}


def way(a):
    """The edge stays below, whichever way it points."""
    return 180 if math.cos(math.radians(a)) < 0 else 0


def shut(base=None, x=0.17, z=0.075, y=0.16, **k):
    """In the scabbard, her far hand on its mouth, the near one free. x=None: the far hand is given by hand."""
    p = pose(**{"wy": 0, "vy": 0, "va": 172, "fel": -150, **(base or {}), **k})
    p.update(pick=NOT, pick2=BOTH, free=1, grip=0, vr=way(p["va"] - p["brot"]))
    return at_hip(p, x, z, y) if x is not None else p


def bare(base=None, x=0.12, z=0.075, y=0.16, **k):
    """The sword in her near hand, the empty scabbard in the far one."""
    b = {"wy": 0, "vy": 0, "va": 172, "fel": -150, **(base or {}), **k}
    p = pose(**b)
    p.update(pick=OUT, pick2=EMPTY, free=0, vr=way(p["va"] - p["brot"]))
    p["wr"] = b.get("wr", way(p["wa"] - p["brot"]))
    return at_hip(p, x, z, y) if x is not None and p["grip"] < 0.5 else p


def into(base, much, x=0.12, z=0.075, y=0.16, **k):
    """Partly in: `much` of the blade still shows between guard and mouth, both in one line. Her near hand goes where the hilt is."""
    p = bare(base, x, z, y, **k)
    p.update(pick=HALF if much > 0.3 else LAST, wa=p["va"], wy=p["vy"], wr=p["vr"], wz=-0.6)
    for _ in range(6):
        T = solve(flat(p), D)
        s = T["second"]
        miss = s @ Vector((0, -0.14 - much - 0.158, 0)) - T["weapon"].translation
        for a, v in zip(("nhx", "nhy", "nhz"), miss):
            p[a] += v / D["scale"]
    if miss.length > 0.05:
        print(f"the hilt is {miss.length:.2f} out of her reach")
    return p


# ================================================================== waiting: low and long, one hand open above the hilt
LOW = dict(hz=0.655, hyaw=16, hpitch=22, spitch=15, syaw=12, kpitch=7, kyaw=18, nfx=0.54, nfy=-0.12, ffx=-0.70, ffz=0.145, ffa=24, ffy=0.10,
           nhx=0.41, nhz=-0.30, nhy=-0.10, nel=-100, va=168)
WAIT = shut(LOW)
add(drawn("idle", [(60, WAIT)], loop=True))


def _stride(u):
    """Long light steps, her back straight, the scabbard one level line behind her."""
    s, c, s2 = math.sin(math.tau * u), math.cos(math.tau * u), math.sin(2 * math.tau * u)
    r = _run(u)
    return shut({**r, "hz": r["hz"] + 0.02, "hyaw": -20 + 9 * s, "hpitch": 11, "spitch": 7 + 2 * s2, "syaw": 2 - 18 * s, "kpitch": 4 + 2 * s2, "kyaw": 6,
                 "nhx": -0.02 - 0.34 * s, "nhz": -0.33 + 0.11 * abs(s), "nhy": -0.16, "nel": 200, "va": 179 + 2 * s2})


add(drawn("run", [(2, _stride(i / 15)) for i in range(15)], loop=True))


def legs(name, *over, ticks=None):
    """The katana's legs, her own upper body: one dict per drawing."""
    c = again(name, *[{}], ticks=ticks)
    return drawn(name, [(d, shut({**c.pose(t), "wy": 0, "wr": 0, **over[min(i, len(over) - 1)]})) for i, (t, d) in enumerate(c.frames)], c.loop, c.events)


_hand = dict(nhx=0.40, nhz=-0.36, nhy=-0.06, nel=-100)     # near the hilt
add(legs("run_start", dict(hyaw=4, hpitch=22, spitch=12, syaw=4, nhx=0.24, nhz=-0.36, nhy=-0.14, va=170), dict(hyaw=-8, hpitch=20, spitch=11, syaw=2, nhx=0.02, nhz=-0.42, nhy=-0.18, va=174),
         dict(hyaw=-16, hpitch=16, spitch=9, nhx=-0.26, nhz=-0.30, nhy=-0.20, nel=200, va=177)))
add(legs("run_stop", dict(hyaw=-6, hpitch=-6, spitch=0, nhx=0.02, nhz=-0.44, nhy=-0.18, va=184), dict(hz=0.76, hyaw=4, hpitch=2, spitch=6, syaw=6, nfx=0.56, ffx=-0.30, nhx=0.28, nhz=-0.40, nhy=-0.12, va=178),
         dict(hz=0.71, hyaw=12, hpitch=14, spitch=11, syaw=10, kyaw=14, nfx=0.56, ffx=-0.46, **_hand, va=172), dict(LOW, hz=0.68, hpitch=19, ffx=-0.60, ffa=14)))
add(legs("turn", dict(hyaw=14, syaw=14, hpitch=16, spitch=12, nhx=0.20, nhz=-0.40, nhy=-0.10, va=176, vy=24), dict(hyaw=-8, hpitch=22, spitch=13, nhx=0.02, nhz=-0.42, nhy=-0.18, va=176, vy=10),
         dict(hyaw=-16, hpitch=18, spitch=10, nhx=-0.24, nhz=-0.32, nhy=-0.2, nel=200, va=177)))

# ================================================================== in the air: straight, one hand on the scabbard
_a = dict(hyaw=-18, syaw=2, hpitch=8, spitch=6)
add(legs("jump", dict(_a, nhx=0.12, nhz=-0.14, nhy=-0.18, nel=-140, va=196), dict(_a, nhx=0.02, nhz=-0.30, nhy=-0.24, nel=200, va=200), dict(_a, nhx=-0.10, nhz=-0.36, nhy=-0.26, nel=200, va=198),
         dict(_a, nhx=-0.16, nhz=-0.36, nhy=-0.26, nel=200, va=194)))
add(legs("apex", dict(_a, nhx=-0.20, nhz=-0.32, nhy=-0.28, nel=200, va=188), dict(_a, nhx=-0.22, nhz=-0.26, nhy=-0.30, nel=200, va=182), dict(_a, nhx=-0.22, nhz=-0.18, nhy=-0.33, nel=200, va=177)))
add(legs("fall", dict(_a, hpitch=4, nhx=-0.22, nhz=-0.06, nhy=-0.36, nel=200, va=171), dict(_a, hpitch=3, nhx=-0.20, nhz=0.04, nhy=-0.36, nel=190, va=166), dict(_a, hpitch=2, nhx=-0.18, nhz=0.10, nhy=-0.36, nel=190, va=163),
         dict(_a, hpitch=2, nhx=-0.19, nhz=0.07, nhy=-0.36, nel=190, va=164)))
_knee = dict(LOW, hz=0.505, hpitch=26, spitch=18, kpitch=4, nfx=0.52, ffx=-0.56, ffz=0.17, ffa=48, fk=0, nhx=0.38, nhz=-0.40, nhy=-0.06, va=163)
add(drawn("land", [(3, shut(_knee, sqx=1.05, sqz=0.95)), (3, shut(_knee, hz=0.56, hpitch=24, ffx=-0.58, ffa=36, va=166)), (3, shut(LOW, hz=0.62, ffx=-0.66, va=167))]))
add(drawn("land_hard", [(3, shut(_knee, hz=0.445, hpitch=33, sqx=1.07, sqz=0.93, va=158)), (6, shut(_knee, hz=0.455, hpitch=32, va=159)), (4, shut(_knee, hz=0.49, va=162)),
                        (4, shut(_knee, hz=0.56, hpitch=24, ffx=-0.58, ffa=36, va=166)), (4, shut(LOW, hz=0.62, ffx=-0.66, va=167))]))

# ================================================================== the way back in, after every cut that is not followed by another
_calm = dict(hz=0.80, hyaw=14, hpitch=10, spitch=8, syaw=12, kpitch=8, kyaw=18, nfx=0.42, ffx=-0.44, ffz=0.115, ffa=10, va=172)
OVER = bare(_calm, hz=0.78, x=0.10, nhx=0.42, nhz=-0.24, nhy=-0.08, nel=-100, wa=171)
INTO = into(_calm, 0.44, x=-0.02)
CLICK = shut(LOW, hz=0.72, hpitch=17, nfx=0.48, ffx=-0.58, ffz=0.13, ffa=16, nhx=0.42, nhz=-0.42, nhy=0.02, va=170)
BACK = [(3, OVER), (4, INTO), (5, CLICK)]

# ================================================================== 1: the draw
_lunge = dict(hz=0.575, hyaw=2, hpitch=18, spitch=8, syaw=2, kpitch=4, kyaw=14, nfx=0.90, nfy=-0.11, ffx=-0.80, ffz=0.17, ffa=40, ffy=0.10, va=162)
add(drawn("atk1", [
    (2, shut(LOW, hz=0.585, hyaw=30, syaw=20, hpitch=28, spitch=17, nhx=0.42, nhz=-0.42, nhy=0.04)),
    (2, into(_lunge, 0.44, x=-0.06, hz=0.60, hyaw=20, syaw=14, hpitch=24, spitch=14, nfx=0.68, ffx=-0.70, ffa=26, va=166)),
    (2, bare(_lunge, x=0.0, nhx=0.44, nhz=-0.10, nhy=-0.24, wa=-10, wy=52, stick=1)),
    (3, bare(_lunge, x=0.0, nhx=0.52, nhz=0.00, nhy=-0.08, nel=-90, wa=2, stick=1)),
    (6, bare(_lunge, x=0.0, hz=0.58, nhx=0.52, nhz=0.015, nhy=-0.08, nel=-90, wa=3, stick=1)),
    (3, bare(_calm, hz=0.68, hyaw=6, nfx=0.66, ffx=-0.60, ffa=20, nhx=0.46, nhz=-0.12, nhy=-0.26, nel=-80, wa=18, wy=58, stick=1)),
    *BACK], events={"hit": 4}))

# ================================================================== 2: the rising cut
_toes = dict(hz=0.985, hyaw=-76, syaw=-12, hpitch=-3, spitch=-6, kpitch=-6, kyaw=-46, nfx=0.17, nfz=0.20, nfa=54, nfy=-0.10, ffx=-0.13, ffz=0.20, ffa=54, ffy=0.08, fhx=-0.42, fhz=-0.36, fhy=-0.02, fel=-160, va=197)
add(drawn("atk2", [
    (2, bare(hz=0.70, hyaw=-24, syaw=-22, hpitch=16, spitch=12, kpitch=8, kyaw=6, nfx=0.50, ffx=-0.36, ffz=0.12, ffa=14, nhx=0.16, nhz=-0.42, nhy=-0.26, nel=-140, wa=-150, wy=34, va=186)),
    (2, bare(_toes, x=None, hz=0.84, nfz=0.10, nfa=0, ffz=0.12, ffa=16, fhx=-0.30, fhz=-0.44, nhx=0.44, nhz=-0.26, nhy=-0.16, wa=-34, va=190, stick=1)),
    (3, bare(_toes, x=None, nhx=0.56, nhz=0.36, nhy=-0.08, nel=-60, wa=25, stick=1)),
    (6, bare(_toes, x=None, hz=0.975, nhx=0.55, nhz=0.38, nhy=-0.08, nel=-60, wa=29, stick=1)),
    (3, bare(_calm, hz=0.84, hyaw=-20, syaw=-4, kyaw=0, nhx=0.46, nhz=0.10, nhy=-0.24, nel=-70, wa=70, wy=40, va=182, stick=1)),
    *BACK], events={"hit": 4}))

# ================================================================== 3: the cut down, both hands
RISE = bare(_calm, hz=0.70, hyaw=10, nfx=0.62, ffx=-0.58, ffa=16, nhx=0.46, nhz=-0.26, nhy=-0.22, nel=-80, wa=-6, wy=52)
_wide = dict(hz=0.65, hyaw=18, syaw=6, hpitch=12, spitch=9, kpitch=10, kyaw=20, nfx=0.74, nfy=-0.11, ffx=-0.70, ffz=0.145, ffa=24, ffy=0.10, va=172, grip=1.0)
add(drawn("atk3", [
    (3, bare(_wide, hz=0.90, hyaw=0, hpitch=-7, spitch=-9, kpitch=-2, nfx=0.36, ffx=-0.36, ffz=0.12, ffa=12, nhx=0.02, nhz=0.44, nhy=-0.04, nel=40, wa=140, wr=0)),
    (2, bare(_wide, hz=0.75, hpitch=6, spitch=4, nfx=0.62, nhx=0.42, nhz=0.14, nhy=-0.04, nel=-60, wa=34)),
    (3, bare(_wide, nhx=0.42, nhz=-0.37, nhy=-0.04, wa=-21)),
    (6, bare(_wide, hz=0.655, nhx=0.42, nhz=-0.35, nhy=-0.04, wa=-18)),
    (3, RISE), *BACK], events={"hit": 5}))

# ================================================================== 4: back in the scabbard, and everything she cut falls apart
_still = dict(hz=0.962, hyaw=18, syaw=6, hpitch=0, spitch=2, kpitch=14, kyaw=22, nfx=0.10, nfy=-0.09, ffx=-0.06, ffy=0.09, va=178)
add(drawn("atk4", [
    (2, bare(_calm, hz=0.80, hyaw=8, hpitch=2, spitch=2, kpitch=2, nfx=0.46, ffx=-0.36, nhx=0.40, nhz=0.22, nhy=-0.18, nel=-70, wa=66, wy=20, va=176)),
    (3, bare(_calm, hz=0.86, hyaw=6, hpitch=4, spitch=4, kpitch=8, nfx=0.34, ffx=-0.28, nhx=0.44, nhz=-0.32, nhy=-0.20, nel=-90, wa=-42, wy=10, va=176, stick=1)),
    (3, bare(_calm, hz=0.90, x=0.10, hpitch=4, spitch=5, kpitch=11, nfx=0.26, ffx=-0.20, ffa=0, ffz=0.10, nhx=0.42, nhz=-0.26, nhy=-0.08, wa=174, va=175)),
    (3, into(_still, 0.44, x=-0.02, hz=0.94, hpitch=4, spitch=4, nfx=0.18, ffx=-0.12, va=177)),
    (11, into(_still, 0.22, x=0.06)),
    (9, shut(_still, x=0.12, nhx=0.36, nhz=-0.46, nhy=0.02, nel=-110, va=178)),
    (3, shut(LOW, hz=0.84, hyaw=16, hpitch=10, spitch=8, kpitch=9, nfx=0.36, ffx=-0.36, ffz=0.11, ffa=8, nhx=0.40, nhz=-0.40, va=173)),
    (3, CLICK),
], events={"hit": 22}))

# ================================================================== out of a run: she is past before the blade is seen
_dash = dict(hz=0.555, hyaw=-14, syaw=-10, hpitch=26, spitch=14, kpitch=3, kyaw=4, nfx=0.92, nfy=-0.11, ffx=-0.84, ffz=0.18, ffa=48, ffy=0.10, va=168)
add(drawn("rush", [
    (2, shut(_dash, hz=0.62, hyaw=16, syaw=14, hpitch=34, spitch=18, nfx=0.40, nfz=0.22, nfa=-8, ffx=-0.66, ffz=0.24, ffa=54, nhx=0.40, nhz=-0.44, nhy=0.02, va=172)),
    (2, into(_dash, 0.44, x=-0.08, hz=0.58, hyaw=6, hpitch=30, spitch=16, nfx=0.74, ffx=-0.78, va=170)),
    (2, bare(_dash, x=0.0, nhx=0.42, nhz=-0.16, nhy=-0.26, wa=-6, wy=58, stick=1)),
    (9, bare(_dash, x=0.0, nhx=0.52, nhz=-0.06, nhy=-0.10, nel=-90, wa=-2)),
    (3, bare(_calm, hz=0.68, hyaw=0, hpitch=14, nfx=0.66, ffx=-0.60, ffa=20, nhx=0.46, nhz=-0.12, nhy=-0.26, nel=-80, wa=18, wy=58)),
    (3, OVER), (3, INTO), (7, into(_calm, 0.22, x=0.06, hz=0.82, kpitch=13, nfx=0.38, ffx=-0.40)), (6, CLICK),
], events={"hit": 5}))

# ================================================================== in the air
_fly = dict(hz=0.86, hyaw=-10, syaw=-6, hpitch=14, spitch=10, kpitch=4, kyaw=6, nfx=0.34, nfz=0.44, nfa=10, ffx=-0.46, ffz=0.36, ffa=74, nk=20, va=174)
_open = dict(_fly, hz=0.94, hpitch=6, spitch=6, nfx=0.18, nfz=0.34, nfa=20, ffx=-0.26, ffz=0.30, ffa=50)
add(drawn("air1", [
    (2, shut(_fly, hyaw=24, syaw=20, hpitch=20, spitch=16, nfx=0.26, nfz=0.56, ffx=-0.20, ffz=0.40, nhx=0.40, nhz=-0.42, nhy=0.04)),
    (2, bare(_fly, x=0.0, nhx=0.42, nhz=-0.14, nhy=-0.26, wa=-4, wy=56)),
    (3, bare(_fly, x=0.0, nhx=0.52, nhz=0.0, nhy=-0.10, nel=-90, wa=-3)),
    (5, bare(_fly, x=0.0, hz=0.865, nhx=0.52, nhz=0.02, nhy=-0.10, nel=-90, wa=0)),
    (4, into(_open, 0.44, x=-0.02)),
    (60, shut(_open, nhx=0.38, nhz=-0.40, nhy=-0.04, va=171)),
], events={"hit": 4}))
add(drawn("air2", [
    (3, bare(_fly, grip=1.0, hyaw=-6, syaw=0, hpitch=-14, spitch=-20, kpitch=-8, nfx=0.10, nfz=0.36, nfa=40, ffx=-0.36, ffz=0.40, ffa=80, nhx=-0.02, nhz=0.44, nhy=-0.04, nel=60, wa=196, wr=0)),
    (2, bare(_fly, grip=1.0, hpitch=4, spitch=4, kpitch=4, nfx=0.24, nfz=0.42, nhx=0.34, nhz=0.36, nhy=-0.04, nel=-30, wa=66)),
    (3, bare(_fly, grip=1.0, hpitch=30, spitch=24, kpitch=14, nfx=0.02, nfz=0.42, nfa=64, ffx=-0.42, ffz=0.52, ffa=90, nhx=0.38, nhz=-0.40, nhy=-0.04, wa=-52)),
    (5, bare(_fly, grip=1.0, hpitch=28, spitch=22, kpitch=14, nfx=0.02, nfz=0.40, nfa=64, ffx=-0.40, ffz=0.50, ffa=88, nhx=0.38, nhz=-0.39, nhy=-0.04, wa=-49)),
    (4, into(_open, 0.44, x=-0.02)),
    (60, shut(_open, nhx=0.38, nhz=-0.40, nhy=-0.04, va=171)),
], events={"hit": 5}))

# ================================================================== from above: one cut from the sky to the ground
_drop = dict(hz=0.92, hyaw=-4, syaw=0, hpitch=2, spitch=-4, kpitch=12, kyaw=8, nfx=0.24, nfz=0.56, nfa=20, ffx=-0.10, ffz=0.34, ffa=66, nk=26, va=176, grip=1.0, nhx=0.12, nhz=0.44, nhy=-0.04, nel=30)
add(drawn("slam_fall", [
    (3, bare(_drop, hz=0.90, hpitch=-10, spitch=-12, kpitch=-4, nhx=0.0, wa=168, wr=0)),
    (3, bare(_drop, nhx=0.08, wa=128)),
    (60, bare(_drop, wa=116)),
]))
_down1 = dict(hz=0.475, hyaw=8, syaw=6, hpitch=34, spitch=20, kpitch=0, kyaw=14, nfx=0.66, nfy=-0.11, ffx=-0.60, ffz=0.17, ffa=48, ffy=0.10, fk=0, va=158, grip=1.0, nhx=0.40, nhz=-0.44, nhy=-0.04)
add(drawn("slam_land", [
    (3, bare(_down1, wa=-8, sqx=1.05, sqz=0.95)), (9, bare(_down1, hz=0.485, wa=-8)),
    (4, RISE), *BACK], events={"hit": 0}))

# ================================================================== the same as ever, the shut sword in her near hand
_in = dict(pick=SHUT, pick2=2, wy=0, wz=0, wr=180)


def carried(name, *ways):
    add(shared(name, D, *[dict(_in, way=w) for w in ways]))


carried("roll", 178, 186, 194, 190, 180, 170, 165, 170, 175, 178, 176)
add(shared("slide", D, *[dict(_in, way=w, wz=-9) for w in (187, 189, 193, 192, 193, 189, 186)]))      # in its scabbard, the hilt ahead of her: ready to draw
add(shared("low", D, *[dict(_in, way=w, wz=-9) for w in (191, 190, 191, 189.5)]))              # flat behind her, right over the floor
carried("flip", 188, 198, 205, 197, 184, 172, 167, 172, 178, 183, 186)
carried("mantle", 226, 222, 208, 194, 184)
carried("heal", 186)
carried("hurt", 200, 196, 192)
carried("death", 190, 190, 190, 188, 187, 187)
_c = shared("iai", D, dict(pick=OUT, pick2=EMPTY, sash=1, va=172, vr=180))
add(drawn("iai", [(d, _c.pose(t)) for t, d in _c.frames] + BACK, events=_c.events))
