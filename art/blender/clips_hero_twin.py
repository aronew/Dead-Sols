"""The twin blades: the fastest and the shortest. She stays low, like a cat: cuts that cross, a spin on one heel with one blade
flying on its cord, a wheel through the air, and a slide past whoever is still standing.
"""
import math

from hero_twin import D
from moves import _ball, _down, _run, _top, _up, READY, again, drawn, pose, settle, shared

CLIPS = {}


def add(c):
    CLIPS[c.name] = c


def way(a):
    """The pale edge stays below, whichever way the blade points."""
    return 180 if math.cos(math.radians(a)) < 0 else 0


def two(p, **k):
    """Both blades with their edges down."""
    p = {**p, **k}
    q = p.get("brot", 0)
    p.setdefault("wr", way(p["wa"] - q))
    p.setdefault("vr", way(p["va"] - q))
    return p


def P(base=None, **k):
    """A pose of hers with both blades. Without wr or vr the edges point down."""
    k = {"wy": 0, "vy": 0, **(base or {}), **k}
    return two({**{q: v for q, v in pose().items() if q not in ("wr", "vr") or q in k}, **k})


# ================================================================== low, one blade before the face, one at the hip
LOW = dict(hz=0.78, hyaw=36, hpitch=13, spitch=9, syaw=8, kpitch=3, kyaw=22, nfx=-0.53, nfy=-0.13, nfz=0.10, nfa=0, ffx=0.35, ffy=0.08, ffz=0.10, ffa=0,
           nhx=-0.24, nhz=-0.27, nhy=-0.17, nel=165, wa=6, fhx=0.40, fhz=-0.02, fhy=0.02, fel=-85, va=3)
add(drawn("idle", [(60, P(LOW))], loop=True))

# ================================================================== running: nearly flat, both arms far behind
BACK = dict(nhx=-0.46, nhz=-0.13, nhy=-0.17, nel=-170, wa=187, fhx=-0.44, fhz=0.02, fhy=0.13, fel=150, va=189)


def _dash(u):
    s, c, s2 = math.sin(math.tau * u), math.cos(math.tau * u), math.sin(2 * math.tau * u)
    r = _run(u)
    return P({**r, "hz": r["hz"] - 0.095, "hyaw": -22 + 7 * s, "hpitch": 32, "spitch": 24 + 2 * s2, "syaw": 2 - 10 * s, "kpitch": 4 + 2 * s2, "kyaw": 6, "fhy": 0.13,
                **BACK, "nhz": -0.13 + 0.025 * s2, "fhz": 0.02 - 0.025 * s2, "nhx": -0.46 + 0.02 * c, "wa": 187 + 3 * s2, "va": 189 - 3 * s2})


add(drawn("run", [(2, _dash(i / 15)) for i in range(15)], loop=True))


def legs(name, *over, ticks=None, **same):
    """The katana's legs under another upper body."""
    c = again(name, *over, ticks=ticks, **same)
    out = []
    for i, (t, d) in enumerate(c.frames):
        p = {k: v for k, v in c.pose(t).items() if k not in ("wr", "vr")}
        o = over[min(i, len(over) - 1)]
        out.append((d, two(p, **{k: o[k] for k in ("wr", "vr") if k in o})))
    return drawn(name, out, c.loop, c.events)


_flat = dict(wy=0, vy=0)
add(legs("run_start", dict(_flat, hz=0.70, hyaw=8, hpitch=24, spitch=16, nhx=-0.30, nhz=-0.30, nhy=-0.18, nel=175, wa=150, fhx=0.24, fhz=-0.26, fhy=0.08, fel=-100, va=-24),
         dict(_flat, hz=0.74, hyaw=-8, hpitch=30, spitch=20, nhx=-0.40, nhz=-0.22, nhy=-0.18, nel=-175, wa=176, fhx=-0.16, fhz=-0.38, fhy=0.17, fel=-150, va=214),
         dict(_flat, hz=0.79, hyaw=-18, hpitch=32, spitch=23, **{**BACK, "fhz": -0.10})))
add(legs("run_stop", dict(_flat, hz=0.72, hyaw=-6, hpitch=-2, spitch=2, nhx=-0.34, nhz=-0.26, nhy=-0.2, nel=-175, wa=196, fhx=0.18, fhz=0.12, fhy=0.12, fel=-110, va=58),
         dict(_flat, hz=0.67, hyaw=14, hpitch=8, spitch=8, kyaw=14, nhx=-0.36, nhz=-0.20, nhy=-0.2, nel=175, wa=176, fhx=0.36, fhz=0.02, fhy=0.06, fel=-90, va=24),
         dict(_flat, hz=0.68, hyaw=26, hpitch=14, spitch=11, kyaw=18, nfx=-0.30, ffx=0.40, nhx=-0.30, nhz=-0.27, nhy=-0.18, nel=168, wa=34, fhx=0.40, fhz=-0.06, fhy=0.03, fel=-85, va=6),
         dict(_flat, **{**LOW, "hz": 0.71, "hpitch": 15})))
add(legs("turn", dict(_flat, hz=0.62, hyaw=18, syaw=20, hpitch=22, spitch=16, nhx=-0.34, nhz=-0.10, nhy=-0.2, nel=-180, wa=164, fhx=0.42, fhz=-0.30, fhy=0.05, fel=-100, va=-22),
         dict(_flat, hz=0.64, hyaw=-10, syaw=6, hpitch=30, spitch=20, nhx=-0.30, nhz=-0.36, nhy=-0.22, wa=206, wy=24, fhx=0.10, fhz=-0.44, fhy=0.16, fel=-120, va=-60),
         dict(_flat, hz=0.75, hyaw=-20, hpitch=32, spitch=23, **{**BACK, "fhx": -0.28, "fhz": -0.22}), ticks=(2, 2, 2)))

# ================================================================== in the air: arms spread like a bird, then drawn in
add(legs("jump", dict(_flat, hyaw=-16, hpitch=22, spitch=14, nhx=-0.38, nhz=-0.32, nel=-165, wa=212, fhx=-0.30, fhz=-0.34, fhy=0.2, fel=-160, va=222),
         dict(_flat, hyaw=-14, hpitch=18, spitch=12, nhx=-0.42, nhz=-0.24, nel=-165, wa=204, fhx=-0.34, fhz=-0.24, fhy=0.24, fel=-165, va=212),
         dict(_flat, hyaw=-10, hpitch=16, spitch=12, nhx=-0.44, nhz=-0.14, nel=-170, wa=194, fhx=-0.36, fhz=-0.10, fhy=0.28, fel=-170, va=200),
         dict(_flat, hyaw=-6, hpitch=15, spitch=12, nhx=-0.45, nhz=-0.04, nel=-175, wa=184, fhx=-0.34, fhz=0.04, fhy=0.32, fel=-175, va=184)))
add(legs("apex", dict(_flat, hyaw=0, hpitch=16, spitch=14, nhx=-0.45, nhz=0.06, nel=-180, wa=172, fhx=-0.26, fhz=0.16, fhy=0.36, fel=-180, va=158),
         dict(_flat, hyaw=6, hpitch=15, spitch=14, nhx=-0.43, nhz=0.14, nel=-182, wa=162, fhx=-0.10, fhz=0.24, fhy=0.38, fel=180, va=132),
         dict(_flat, hyaw=10, hpitch=13, spitch=13, nhx=-0.41, nhz=0.19, nel=-184, wa=155, fhx=0.06, fhz=0.28, fhy=0.38, fel=170, va=106)))
add(legs("fall", dict(_flat, hyaw=12, hpitch=10, spitch=12, nhx=-0.38, nhz=0.25, nel=-188, wa=148, fhx=0.16, fhz=0.30, fhy=0.34, fel=150, va=86),
         dict(_flat, hyaw=14, hpitch=8, spitch=11, nhx=-0.36, nhz=0.29, nel=-190, wa=142, fhx=0.22, fhz=0.32, fhy=0.32, fel=140, va=76),
         dict(_flat, hyaw=14, hpitch=7, spitch=11, nhx=-0.34, nhz=0.31, nel=-190, wa=138, fhx=0.24, fhz=0.33, fhy=0.32, fel=140, va=71),
         dict(_flat, hyaw=14, hpitch=7, spitch=11, nhx=-0.35, nhz=0.30, nel=-190, wa=140, fhx=0.23, fhz=0.33, fhy=0.32, fel=140, va=74)))
_cat = dict(hz=0.45, hyaw=20, syaw=4, hpitch=38, spitch=26, kpitch=-6, kyaw=16, nfx=-0.36, nfz=0.16, nfa=40, nfy=-0.14, ffx=0.34, ffy=0.10, nk=-10,
            nhx=-0.36, nhz=0.08, nhy=-0.24, nel=-190, wa=158, fhx=0.34, fhz=-0.50, fhy=0.10, fel=-150, va=-18)
add(drawn("land", [(3, P(_cat, sqx=1.05, sqz=0.95)), (3, P({**_cat, "hz": 0.52, "hpitch": 32, "nhz": -0.02, "wa": 170, "fhz": -0.40, "va": -10})),
                   (3, P({**LOW, "hz": 0.63, "hpitch": 20, "spitch": 14, "nhx": -0.30, "nhz": -0.18, "wa": 150, "fhz": -0.16, "va": -4}))]))
_catd = dict(_cat, hz=0.37, hpitch=46, spitch=30, kpitch=-10, nfx=-0.46, ffx=0.42, fhx=0.40, fhz=-0.52)
add(drawn("land_hard", [(3, P(_catd, sqx=1.07, sqz=0.93)), (6, P({**_catd, "hz": 0.385})), (4, P({**_catd, "hz": 0.44, "hpitch": 40, "nhz": 0.02, "wa": 166})),
                        (4, P({**_cat, "hz": 0.54, "hpitch": 30, "spitch": 20, "nhz": -0.06, "wa": 164, "fhz": -0.34, "va": -12})),
                        (4, P({**LOW, "hz": 0.64, "hpitch": 19, "spitch": 13, "nhx": -0.30, "nhz": -0.18, "wa": 140, "fhz": -0.14, "va": -2}))]))

# ================================================================== 1: both arms cross, all the way down into a lunge
_long = dict(hz=0.475, hyaw=22, syaw=16, hpitch=30, spitch=20, kpitch=6, kyaw=16, nfx=-0.82, nfy=-0.10, nfz=0.17, nfa=48, ffx=0.66, ffy=0.08, nk=-16,
             nhx=-0.42, nhz=-0.20, nhy=-0.20, nel=-175, wa=196, fhx=0.46, fhz=-0.34, fhy=-0.02, fel=-110, va=-18)
add(drawn("atk1", [
    (2, P(hz=0.66, hyaw=30, syaw=26, hpitch=6, spitch=-2, kpitch=0, kyaw=18, nfx=-0.36, nfy=-0.12, ffx=0.30, ffz=0.18, ffa=-8, nhx=0.34, nhz=-0.36, nhy=-0.16, nel=-110, wa=-34, fhx=-0.04, fhz=0.40, fhy=0.16, fel=160, va=128)),
    (2, P(hz=0.58, hyaw=24, syaw=20, hpitch=18, spitch=10, kpitch=3, kyaw=16, nfx=-0.60, nfy=-0.11, nfz=0.14, nfa=26, ffx=0.56, ffz=0.16, ffa=-10, nhx=0.36, nhz=0.04, nhy=-0.24, nel=-120, wa=28, fhx=0.34, fhz=0.26, fhy=0.04, fel=-60, va=52)),
    (3, P(_long, sqx=1.04, sqz=0.97)),
    (3, P({**_long, "hz": 0.48, "nhz": -0.10, "wa": 186, "fhz": -0.40, "va": -28})),
    (3, P({**_long, "hz": 0.51, "nfx": -0.74, "nhz": -0.12, "wa": 184, "fhx": 0.42, "fhz": -0.36, "va": -24, "hpitch": 27})),
    (3, P(hz=0.60, hyaw=28, syaw=12, hpitch=20, spitch=14, kpitch=4, kyaw=18, nfx=-0.56, nfy=-0.12, nfz=0.12, nfa=16, ffx=0.50, nhx=-0.36, nhz=-0.20, nhy=-0.18, nel=175, wa=150, fhx=0.40, fhz=-0.22, fhy=0.0, fel=-95, va=-10)),
    (3, P({**LOW, "hz": 0.69, "nfx": -0.47, "ffx": 0.40, "hpitch": 16, "nhx": -0.28, "wa": 52})),
], events={"hit": 4}))

# ================================================================== 2: down on one heel and once around, one blade let go on its cord
R_CORD = 1.62


def _whirl(yaw, lead, k=1.0, **more):
    """yaw: which way her chest faces, 0 forward, 90 to the viewer. lead: how far the loose blade is ahead of it."""
    y = (yaw + 180) % 360 - 180
    a, b = math.radians(yaw), math.radians(yaw + lead)
    f = (math.cos(a), -math.sin(a))
    l = math.radians(yaw + 16)
    leg = 0.97
    p = dict(hz=0.315, hyaw=y, syaw=0, hpitch=4 * math.cos(a), spitch=9, kpitch=2, kyaw=max(min(y, 60), -60) if abs(y) < 110 else y,
             nfx=-0.10 * f[0], nfy=-0.10 * f[1] - 0.03, nfz=0.16, nfa=46, nk=24, ffx=math.cos(l) * leg, ffy=-math.sin(l) * leg, ffz=0.13, ffa=-16, fk=70,
             nhx=f[0] * 0.22 - f[1] * 0.06, nhy=f[1] * 0.22 - 0.10, nhz=-0.10, nel=-150, wa=8 if math.cos(a) >= 0 else 172, wy=0,
             fhx=math.cos(b) * 0.38, fhy=-math.sin(b) * 0.38, fhz=-0.30, fel=-90, loose=1, lx=math.cos(b) * R_CORD * k, ly=-math.sin(b) * R_CORD * k, lz=0.54 - 0.21 * math.sin(b) * R_CORD * k)       # seen from a little above
    d = math.cos(b), -math.sin(b)
    p.update(va=0 if d[0] >= 0 else 180, vy=math.degrees(math.asin(max(-1, min(1, -d[1])))))
    p.update(more)
    return P(p)


add(drawn("atk2", [
    (2, P(hz=0.52, hyaw=-26, syaw=-26, hpitch=20, spitch=14, kpitch=4, kyaw=10, nfx=-0.30, nfy=-0.12, nfz=0.12, nfa=20, ffx=0.44, ffy=0.10, nhx=-0.10, nhz=-0.36, nhy=-0.24, nel=-160, wa=200, fhx=0.06, fhz=-0.34, fhy=-0.04, fel=-110, va=196)),
    (2, _whirl(-50, 30, 0.55)),
    (2, _whirl(10, 34, 0.94)), (2, _whirl(76, 30)), (2, _whirl(140, 26)), (2, _whirl(204, 22)), (2, _whirl(268, 18)), (2, _whirl(330, 20)),
    (3, _whirl(382, 6, 0.72, ffx=0.76, hz=0.38)),
    (3, P(hz=0.53, hyaw=32, syaw=10, hpitch=20, spitch=14, kpitch=3, kyaw=20, nfx=-0.24, nfy=-0.12, nfz=0.13, nfa=24, ffx=0.52, ffy=0.08, nhx=-0.10, nhz=-0.22, nhy=-0.2, nel=-170, wa=14, fhx=0.44, fhz=-0.16, fhy=0.0, fel=-90, va=-4)),
    (3, P({**LOW, "hz": 0.66, "hpitch": 17})),
], events={"hit": 5}))

# ================================================================== 3: a wheel, both arms out, both blades drawing one circle
WHEEL = dict(hz=0.90, hyaw=-66, syaw=-8, hpitch=20, spitch=36, kpitch=46, kyaw=-34, nfx=0.24, nfy=0.10, nfz=0.60, nfa=50, ffx=0.06, ffy=0.26, ffz=0.52, ffa=60, nk=50, fk=50,
             nhx=0.60, nhz=-0.02, nhy=-0.06, nel=90, wa=0, wr=0, fhx=-0.60, fhz=0.02, fhy=0.10, fel=90, va=180, vr=0, bpz=0.12)


def _wheel(turn, **k):
    return {**pose(), "wy": 0, "vy": 0, **WHEEL, "brot": turn, **k}


add(drawn("atk3", [
    (2, P(hz=0.60, hyaw=-34, syaw=-20, hpitch=28, spitch=20, kpitch=6, kyaw=4, nfx=-0.34, nfy=-0.1, nfz=0.16, nfa=40, ffx=0.40, nhx=-0.40, nhz=-0.14, nhy=-0.2, nel=-175, wa=192, fhx=0.10, fhz=-0.40, fhy=0.14, fel=-120, va=214)),
    (2, P(hz=0.92, hyaw=-60, syaw=-8, hpitch=20, spitch=26, kpitch=24, kyaw=-20, nfx=-0.34, nfz=0.24, nfa=70, ffx=0.26, ffz=0.62, ffa=20, fk=30, nhx=0.42, nhz=0.12, nhy=-0.10, nel=100, wa=24, fhx=-0.40, fhz=0.0, fhy=0.12, fel=170, va=196, brot=16)),
    *[(2, _wheel(62 + 47 * i)) for i in range(6)],
    (3, P({**_cat, "hyaw": -4, "nhx": -0.42, "nhz": 0.10, "fhz": -0.46, "hz": 0.47})),
    (3, P({**_cat, "hz": 0.55, "hyaw": 12, "hpitch": 28, "spitch": 18, "nhz": -0.06, "wa": 172, "fhz": -0.32, "va": -12})),
    (3, P({**LOW, "hz": 0.66, "hpitch": 18})),
], events={"hit": 6}))

# ================================================================== 4: down on the floor and through between their legs
_glide = dict(hz=0.27, hyaw=-30, syaw=-8, hpitch=8, spitch=16, kpitch=4, kyaw=4, nfx=-0.44, nfy=-0.12, nfz=0.12, nfa=70, nk=-4, ffx=0.86, ffy=0.08, ffz=0.18, ffa=-34, fk=24,
              nhx=-0.46, nhz=-0.08, nhy=-0.18, nel=-170, wa=189, fhx=-0.42, fhz=0.08, fhy=0.16, fel=160, va=190)
add(drawn("atk4", [
    (2, P(hz=0.52, hyaw=4, syaw=20, hpitch=26, spitch=18, kpitch=4, kyaw=14, nfx=-0.44, nfy=-0.1, nfz=0.16, nfa=44, ffx=0.36, ffz=0.14, ffa=-8, nhx=0.28, nhz=-0.24, nhy=-0.16, nel=-120, wa=-6, fhx=0.34, fhz=-0.10, fhy=0.06, fel=-90, va=6)),
    (2, P({**_glide, "hz": 0.36, "hpitch": 16, "spitch": 20, "ffx": 0.74, "nhx": 0.10, "nhz": -0.44, "nhy": -0.24, "wa": -52, "wy": 40, "fhx": 0.02, "fhz": -0.42, "fhy": 0.2, "va": 238, "vy": -30}, sqx=1.05, sqz=0.96)),
    (4, P(_glide, sqx=1.03, sqz=0.98)), (4, P({**_glide, "nhz": -0.02, "fhz": 0.14, "wa": 184, "va": 184, "ffz": 0.22})),
    (3, P({**_glide, "hz": 0.34, "hpitch": 18, "ffx": 0.72, "ffz": 0.12, "ffa": -10, "nhz": 0.04, "fhz": 0.16, "wa": 178})),
    (3, P(hz=0.50, hyaw=-6, syaw=6, hpitch=28, spitch=20, kpitch=2, kyaw=10, nfx=-0.40, nfy=-0.12, nfz=0.16, nfa=44, ffx=0.48, nhx=-0.42, nhz=0.0, nhy=-0.2, nel=-180, wa=172, fhx=0.10, fhz=-0.30, fhy=0.18, fel=-120, va=-50)),
    (3, P({**LOW, "hz": 0.62, "hyaw": 22, "hpitch": 20, "nhx": -0.32, "nhz": -0.14, "wa": 160, "fhz": -0.16, "va": -8})),
    (3, P({**LOW, "hz": 0.70, "hpitch": 15, "wa": 40})),
], events={"hit": 4}))

# ================================================================== out of the dodge: both blades at once, opening like scissors
_open = dict(hz=0.46, hyaw=10, syaw=6, hpitch=36, spitch=22, kpitch=2, kyaw=10, nfx=-0.86, nfy=-0.10, nfz=0.18, nfa=54, nk=-16, ffx=0.68, ffy=0.08,
             nhx=0.36, nhz=-0.30, nhy=-0.34, nel=-120, wa=-16, wy=26, fhx=0.44, fhz=0.12, fhy=0.12, fel=-60, va=22)
add(drawn("rush", [
    (2, P(hz=0.52, hyaw=2, syaw=0, hpitch=36, spitch=24, kpitch=6, kyaw=12, nfx=-0.44, nfy=-0.1, nfz=0.16, nfa=44, ffx=0.30, ffz=0.18, nhx=0.18, nhz=-0.12, nhy=-0.10, nel=-140, wa=122, wy=-20, fhx=0.12, fhz=-0.34, fhy=0.0, fel=-110, va=226)),
    (2, P({**_open, "hz": 0.49, "nfx": -0.70, "ffx": 0.58, "ffz": 0.14, "nhx": 0.34, "nhz": -0.06, "nhy": -0.2, "wa": 50, "wy": 14, "fhx": 0.36, "fhz": -0.16, "va": -40})),
    (3, P(_open, sqx=1.05, sqz=0.96)),
    (3, P({**_open, "nhx": 0.24, "nhz": -0.42, "nhy": -0.38, "wa": -40, "wy": 34, "fhx": 0.36, "fhz": 0.30, "va": 52})),
    (3, P({**_open, "hz": 0.50, "hpitch": 30, "nhx": 0.0, "nhz": -0.46, "nhy": -0.34, "wa": -84, "wy": 30, "fhx": 0.28, "fhz": 0.30, "va": 66, "nfx": -0.74})),
    (3, P(hz=0.60, hyaw=24, syaw=8, hpitch=20, spitch=14, kpitch=4, kyaw=18, nfx=-0.54, nfy=-0.12, nfz=0.12, nfa=16, ffx=0.48, nhx=-0.24, nhz=-0.34, nhy=-0.2, nel=175, wa=208, fhx=0.38, fhz=0.06, fhy=0.04, fel=-80, va=26)),
    (3, P({**LOW, "hz": 0.69, "hpitch": 16, "wa": 24})),
], events={"hit": 4}))

# ================================================================== in the air
_x = {k: _top[k] for k in ("hz", "nfx", "nfz") if k in _top}
AIR = dict(_up, nfx=-0.22, nfz=0.40, nfa=66, nfy=-0.1, ffx=0.20, ffz=0.54, ffa=20, ffy=0.1, nk=10, fk=24, hyaw=16, kyaw=16)
AIR = {k: v for k, v in AIR.items() if k not in ("wa", "wy", "wr")}
add(drawn("air1", [
    (2, P({**AIR, "syaw": 20, "hpitch": 2, "spitch": -4, "kpitch": 6}, nhx=0.30, nhz=-0.38, nhy=-0.16, nel=-120, wa=-40, fhx=-0.06, fhz=0.40, fhy=0.16, fel=165, va=130)),
    (2, P({**AIR, "syaw": 14, "hpitch": 10, "spitch": 6, "kpitch": 10}, nhx=0.38, nhz=-0.02, nhy=-0.22, nel=-120, wa=20, fhx=0.32, fhz=0.28, fhy=0.06, fel=-50, va=54)),
    (3, P({**AIR, "syaw": 6, "hpitch": 24, "spitch": 18, "kpitch": 14, "nfx": -0.34, "ffz": 0.50}, nhx=-0.36, nhz=0.20, nhy=-0.24, nel=-185, wa=150, fhx=0.42, fhz=-0.32, fhy=0.0, fel=-110, va=-34)),
    (3, P({**AIR, "syaw": 4, "hpitch": 24, "spitch": 18, "kpitch": 14, "nfx": -0.32, "ffz": 0.48}, nhx=-0.38, nhz=0.24, nhy=-0.22, nel=-188, wa=146, fhx=0.34, fhz=-0.42, fhy=0.04, fel=-120, va=-50)),
    (4, P({**AIR, "hpitch": 16, "spitch": 14, "kpitch": 12}, nhx=-0.38, nhz=0.26, nhy=-0.2, nel=-188, wa=146, fhx=0.32, fhz=-0.20, fhy=0.14, fel=-120, va=-20)),
    (60, P({**AIR, "hpitch": 10, "spitch": 12, "kpitch": 13}, nhx=-0.36, nhz=0.28, nhy=-0.2, nel=-190, wa=143, fhx=0.30, fhz=0.14, fhy=0.24, fel=-60, va=44)),
], events={"hit": 4}))
add(drawn("air2", [
    (2, P({**AIR, "hyaw": -40, "syaw": -14, "hpitch": 18, "spitch": 22, "kpitch": 20, "kyaw": -6}, nhx=0.30, nhz=0.26, nhy=-0.10, nel=100, wa=58, fhx=-0.34, fhz=-0.12, fhy=0.12, fel=170, va=212)),
    *[(2, _wheel(36 + 52 * i, hz=1.0)) for i in range(6)],
    (4, P({**AIR, "hyaw": -8, "hpitch": 16, "spitch": 14, "kpitch": 12}, nhx=-0.40, nhz=0.16, nhy=-0.2, nel=-182, wa=160, fhx=0.34, fhz=0.02, fhy=0.18, fel=-90, va=16)),
    (60, P({**AIR, "hpitch": 9, "spitch": 12, "kpitch": 13}, nhx=-0.36, nhz=0.28, nhy=-0.2, nel=-190, wa=143, fhx=0.28, fhz=0.24, fhy=0.28, fel=-60, va=64)),
], events={"hit": 5}))

# straight down on both points
_dive = dict(AIR, hyaw=10, hpitch=26, spitch=24, kpitch=26, nfx=-0.16, nfz=0.74, nfa=70, ffx=0.10, ffz=0.70, ffa=50, nk=40, fk=44)
add(drawn("slam_fall", [
    (3, P({**_dive, "hpitch": 8, "spitch": 2, "kpitch": 10}, nhx=-0.10, nhz=0.42, nhy=-0.2, nel=-195, wa=-84, wr=0, fhx=0.18, fhz=0.42, fhy=0.12, fel=150, va=-88, vr=0)),
    (3, P({**_dive, "hpitch": 16, "spitch": 12}, nhx=0.12, nhz=0.24, nhy=-0.24, nel=-150, wa=-88, wr=0, fhx=0.32, fhz=0.22, fhy=0.10, fel=-60, va=-90, vr=0)),
    (60, P(_dive, nhx=0.20, nhz=-0.40, nhy=-0.18, nel=-150, wa=-92, wr=0, fhx=0.32, fhz=-0.36, fhy=0.06, fel=-130, va=-86, vr=0)),
]))
_stuck = dict(hz=0.40, hyaw=14, syaw=0, hpitch=48, spitch=30, kpitch=8, kyaw=14, nfx=-0.40, nfy=-0.14, nfz=0.16, nfa=44, ffx=0.18, ffy=0.12, ffz=0.10, nk=-8, fk=10,
              nhx=0.12, nhz=-0.33, nhy=-0.22, nel=-160, wa=-94, wr=0, fhx=0.30, fhz=-0.30, fhy=0.12, fel=-130, va=-84, vr=0)
add(drawn("slam_land", [
    (3, P(_stuck, sqx=1.07, sqz=0.93)), (6, P({**_stuck, "hz": 0.41})), (3, P({**_stuck, "hz": 0.46, "hpitch": 42})),
    (3, P({**_cat, "hz": 0.50, "hpitch": 32, "nhx": -0.24, "nhz": -0.30, "wa": 214, "fhz": -0.44, "va": -44})),
    (3, P({**LOW, "hz": 0.62, "hpitch": 20, "nhx": -0.30, "nhz": -0.2, "wa": 168, "fhz": -0.18, "va": -10})),
    (3, P({**LOW, "hz": 0.70, "hpitch": 15, "wa": 30})),
], events={"hit": 0}))

# ================================================================== what is the same with every weapon
_b = dict(wy=0, wr=180, vy=0, vr=180)
add(shared("roll", D, dict(_b, far=206), dict(_b, far=200), *[dict(_b, far=196)] * 7, dict(_b, far=204), dict(_b, far=198)))
_t = dict(wy=0, vy=0, vz=-0.15, other=0)                         # one blade ahead of her, the other trails just above the ground; she gets up on the other arm
add(shared("slide", D, dict(_t, way=-26, wr=0, far=-34, vr=0), *[dict(_t, way=w, wr=180, far=f, vr=0) for w, f in ((200, 0), (194, 12), (193, 10), (194, 11), (202, 4))], dict(_t, way=-22, wr=0, far=-42, vr=0)))
add(shared("low", D, *[dict(_t, way=w, wr=180, far=f, vr=0) for w, f in ((194, 10), (190, 6), (189, 4), (190, 5))]))      # both flat
add(shared("flip", D, dict(_b, far=190)))
add(shared("mantle", D, dict(_b, way=250, far=244), dict(_b, way=236, far=232), dict(_b, way=212, far=206), dict(_b, way=206, far=200), dict(_b, way=202, far=196)))
_put = dict(wy=0, wr=0, loose=1, lx=0.74, ly=0.12, lz=0.50, va=-86, vy=0, vr=0)
_drink = shared("heal", D, *[dict(_put, way=-44)] * 7)
# One drawing more than the others have. The last one of "heal" is how she stands among people with a weapon hanging down (Hero.LOWERED): the flask is away, and the
# other blade is not left in the floor but hangs behind her in her far hand.
add(drawn("heal", [(d, _drink.pose(t)) for t, d in _drink.frames] + [(5, shared("heal", D, dict(_b, wr=0, way=-44, far=230)).pose(_drink.frames[-1][0]))]))
add(shared("hurt", D, dict(_b, way=168, far=38, vr=0), dict(_b, way=176, far=28, vr=0), dict(_b, way=196, far=4, vr=0)))
add(shared("death", D, dict(_b, way=168, far=38, vr=0), dict(_b, way=196, far=12, vr=0), dict(_b, way=204, far=-30, vr=0), dict(_b, way=200, far=-52, vr=0), dict(_b, way=196, far=-50, vr=0), dict(_b, way=194, far=-48, vr=0)))
add(shared("iai", D, dict(_b, way=186, far=-32, vr=0), dict(wy=0, wr=0, vy=0, vr=180, far=190), dict(wy=0, wr=0, vy=0, vr=180, far=188), dict(wy=0, wr=0, vy=0, vr=180, far=184), dict(wy=0, wr=0, vy=0, vr=180, far=190)))
