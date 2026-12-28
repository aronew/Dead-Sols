"""The whip sword: loose and lazy when she stands, the chain hanging from her hand, and then the whole arm in one long wave. A lash far
ahead, a ring all around her, an arc over everybody's head, and last she lets it fly, cranks it in and has somebody on the point.
"""
import math

from hero_whip import D
from moves import _ball, _down, _run, _top, _up, READY, again, drawn, pose, shared

CLIPS = {}


def add(c):
    CLIPS[c.name] = c


def way(a):
    """The crank stays above, whichever way it points."""
    return 180 if math.cos(math.radians(a)) < 0 else 0


def P(base=None, **k):
    """A pose of hers with the whip sword. Without wr the crank is on top."""
    k = {"wy": 0, **(base or {}), **k}
    p = {**{q: v for q, v in pose().items() if q != "wr" or q in k}, **k}
    p.setdefault("wr", way(p["wa"] - p.get("brot", 0)))
    return p


# ================================================================== standing: tall and loose, the chain hangs down and trails off
STAND = dict(hz=0.935, hyaw=-10, syaw=-4, hpitch=-4, spitch=3, kpitch=6, kyaw=16, nfx=0.35, nfy=-0.11, ffx=-0.33, ffy=0.11, ffz=0.105, ffa=5,
             nhx=0.28, nhz=-0.40, nhy=-0.12, nel=-115, wa=-56, fhx=-0.23, fhz=-0.41, fhy=0.14, fel=-120)
add(drawn("idle", [(60, P(STAND))], loop=True))


# ================================================================== running: the blade shut, one arm stretched far behind
def _stride(u):
    s, c, s2 = math.sin(math.tau * u), math.cos(math.tau * u), math.sin(2 * math.tau * u)
    r = _run(u)
    return P({**r, "hz": r["hz"] - 0.03, "hyaw": -27 + 8 * s, "hpitch": 25, "spitch": 18 + 2 * s2, "syaw": 2 - 14 * s, "kpitch": 5 + 2 * s2, "kyaw": 6,
              "nhx": -0.47 + 0.025 * c, "nhz": -0.13 + 0.03 * s2, "nhy": -0.16, "nel": -170, "wa": 197 + 4 * s2,
              "fhx": 0.15 + 0.23 * s, "fhz": -0.19 + 0.15 * max(s, 0), "fhy": 0.13, "fel": -135})


add(drawn("run", [(2, _stride(i / 15)) for i in range(15)], loop=True))


def legs(name, *over, ticks=None):
    """The katana's legs under another upper body."""
    c = again(name, *[{}], ticks=ticks)
    keep = lambda p: {k: v for k, v in p.items() if k not in ("wr", "wy")}
    return drawn(name, [(d, P(keep(c.pose(t)), **over[min(i, len(over) - 1)])) for i, (t, d) in enumerate(c.frames)], c.loop, c.events)


add(legs("run_start", dict(hz=0.81, hyaw=6, syaw=12, hpitch=14, spitch=10, nhx=0.36, nhz=0.08, nhy=-0.16, nel=-100, wa=64, fhx=-0.20, fhz=-0.36, fhy=0.16),
         dict(hyaw=-10, hpitch=22, spitch=14, nhx=0.02, nhz=-0.44, nhy=-0.24, nel=-150, wa=238, fhx=0.10, fhz=-0.34),
         dict(hyaw=-24, hpitch=25, spitch=17, nhx=-0.40, nhz=-0.22, nhy=-0.20, nel=-165, wa=205, fhx=0.32, fhz=-0.14, fhy=0.12, fel=-120)))
add(legs("run_stop", dict(hz=0.80, hyaw=-16, hpitch=-9, spitch=-3, kpitch=2, nhx=-0.34, nhz=-0.28, nhy=-0.2, nel=-170, wa=212, fhx=0.30, fhz=0.02, fhy=0.16, fel=-90),
         dict(hz=0.80, hyaw=4, syaw=8, hpitch=-6, spitch=0, nhx=0.06, nhz=-0.48, nhy=-0.18, wa=276, wr=0, fhx=0.12, fhz=-0.34, fhy=0.18),
         dict(hz=0.85, hyaw=-10, hpitch=0, spitch=4, nhx=0.46, nhz=-0.20, nhy=-0.14, nel=-100, wa=-6, fhx=-0.24, fhz=-0.34, fhy=0.16),
         dict(hz=0.90, hyaw=-10, hpitch=-1, spitch=3, kpitch=5, kyaw=14, nfx=0.34, ffx=-0.29, nhx=0.36, nhz=-0.35, nhy=-0.12, nel=-110, wa=-38, fhx=-0.23, fhz=-0.40, fhy=0.14, fel=-120)))
add(legs("turn", dict(hyaw=16, syaw=14, hpitch=14, spitch=12, nhx=0.30, nhz=-0.06, nhy=-0.24, nel=-120, wa=44, wy=30, fhx=0.16, fhz=-0.36, fhy=0.14),
         dict(hyaw=-10, syaw=4, hpitch=24, spitch=16, nhx=-0.02, nhz=-0.42, nhy=-0.26, nel=-150, wa=236, wy=20, fhx=0.30, fhz=-0.24),
         dict(hyaw=-24, hpitch=25, spitch=17, nhx=-0.40, nhz=-0.22, nhy=-0.20, nel=-165, wa=205, fhx=0.30, fhz=-0.18, fhy=0.12, fel=-120)))

# ================================================================== in the air: the chain trails behind like a ribbon
add(legs("jump", dict(hpitch=12, nhx=-0.06, nhz=-0.44, nhy=-0.2, nel=-150, wa=248, fhx=0.18, fhz=-0.10, fhy=0.2, fel=-60),
         dict(hpitch=8, nhx=-0.22, nhz=-0.40, nhy=-0.2, nel=-160, wa=236, fhx=0.30, fhz=0.20, fhy=0.2, fel=-60),
         dict(hpitch=7, nhx=-0.32, nhz=-0.33, nhy=-0.2, nel=-165, wa=226, fhx=0.30, fhz=0.30, fhy=0.2, fel=-60),
         dict(hpitch=7, nhx=-0.38, nhz=-0.24, nhy=-0.2, nel=-170, wa=216, fhx=0.32, fhz=0.22, fhy=0.2, fel=-60)))
add(legs("apex", dict(hpitch=9, nhx=-0.43, nhz=-0.12, nhy=-0.2, nel=-175, wa=203, fhx=0.34, fhz=0.10, fhy=0.22, fel=-70),
         dict(hpitch=8, nhx=-0.45, nhz=0.00, nhy=-0.2, nel=-180, wa=188, fhx=0.36, fhz=0.04, fhy=0.22, fel=-70),
         dict(hpitch=7, nhx=-0.44, nhz=0.11, nhy=-0.2, nel=-184, wa=173, fhx=0.36, fhz=0.04, fhy=0.24, fel=-70)))
add(legs("fall", dict(hpitch=4, nhx=-0.40, nhz=0.22, nhy=-0.2, nel=-188, wa=157, fhx=0.36, fhz=0.08, fhy=0.24, fel=-60),
         dict(hpitch=3, nhx=-0.34, nhz=0.32, nhy=-0.18, nel=-192, wa=142, fhx=0.36, fhz=0.16, fhy=0.24, fel=-50),
         dict(hpitch=2, nhx=-0.28, nhz=0.38, nhy=-0.18, nel=-196, wa=130, fhx=0.34, fhz=0.22, fhy=0.26, fel=-50),
         {}))
_f = CLIPS["fall"]                                      # it waves to and fro between two drawings
add(drawn("fall", [(d, _f.pose(min(t, 6) if i < 3 else 3)) for i, (t, d) in enumerate(_f.frames)], _f.loop, _f.events))
_dip = dict(hz=0.60, hyaw=-14, hpitch=20, spitch=17, kpitch=8, kyaw=10, nfx=0.42, ffx=-0.36, ffa=14, ffz=0.125, nel=-120)
add(drawn("land", [(3, P(_dip, nhx=0.24, nhz=0.24, nhy=-0.2, nel=-100, wa=58, fhx=-0.20, fhz=-0.34, fhy=0.2, sqx=1.05, sqz=0.95)),
                   (3, P(_dip, hz=0.68, hpitch=15, spitch=13, nhx=0.46, nhz=-0.16, nhy=-0.14, wa=-8, fhx=-0.24, fhz=-0.38, fhy=0.16)),
                   (3, P(_dip, hz=0.80, hpitch=6, spitch=7, nfx=0.36, ffx=-0.31, ffa=6, ffz=0.105, nhx=0.38, nhz=-0.34, nhy=-0.12, wa=-34, fhx=-0.24, fhz=-0.40, fhy=0.14))]))
_deep = dict(hz=0.475, hyaw=-18, hpitch=32, spitch=28, kpitch=6, kyaw=8, nfx=0.46, ffx=-0.50, ffz=0.18, ffa=48, fk=2, nhx=-0.36, nhz=0.22, nhy=-0.2, nel=-190, wa=146, fhx=0.24, fhz=-0.62, fhy=0.10, fel=-150)
add(drawn("land_hard", [(3, P(_deep, sqx=1.06, sqz=0.94)), (6, P(_deep, hz=0.49, nhz=0.18, wa=150)), (4, P(_deep, hz=0.53, hpitch=28, nhx=-0.26, nhz=0.30, wa=122, fhz=-0.58)),
                        (4, P(_dip, hz=0.68, hpitch=15, spitch=13, nhx=0.46, nhz=-0.16, nhy=-0.14, wa=-8, fhx=-0.24, fhz=-0.38, fhy=0.16)),
                        (4, P(_dip, hz=0.80, hpitch=6, spitch=7, nfx=0.36, ffx=-0.31, ffa=6, ffz=0.105, nhx=0.38, nhz=-0.34, nhy=-0.12, wa=-34, fhx=-0.24, fhz=-0.40, fhy=0.14))]))

# ================================================================== 1: the lash. The arm goes first, then the shoulder pulls it out straight
_lunge = dict(hz=0.665, hyaw=-34, syaw=-14, hpitch=16, spitch=9, kpitch=5, kyaw=4, nfx=0.74, nfy=-0.10, ffx=-0.72, ffz=0.178, ffa=34, ffy=0.10,
              nhx=0.55, nhz=0.00, nhy=-0.06, nel=-90, wa=0, fhx=-0.34, fhz=-0.28, fhy=0.12, fel=-150)
DRAW = P(hz=0.80, hyaw=-14, syaw=-2, hpitch=2, spitch=2, kpitch=4, kyaw=10, nfx=0.50, ffx=-0.42, ffz=0.12, ffa=12, nhx=0.32, nhz=-0.10, nhy=-0.18, nel=-120, wa=22, fhx=-0.24, fhz=-0.36, fhy=0.14, fel=-130)
LOOSE = P(STAND, hz=0.90, hpitch=0, nfx=0.36, nhx=0.34, nhz=-0.34, wa=-36)
add(drawn("atk1", [
    (2, P(hz=0.84, hyaw=20, syaw=20, hpitch=-8, spitch=-6, kpitch=2, kyaw=18, nfx=0.36, nfz=0.18, nfa=-8, ffx=-0.36, ffz=0.10, nhx=-0.34, nhz=0.26, nhy=-0.14, nel=180, wa=146, fhx=0.42, fhz=-0.02, fhy=0.08, fel=-80)),
    (2, P(hz=0.78, hyaw=-2, syaw=8, hpitch=4, spitch=4, kpitch=4, kyaw=12, nfx=0.66, nfz=0.15, nfa=-12, ffx=-0.50, ffz=0.13, ffa=18, nhx=-0.06, nhz=0.44, nhy=-0.18, nel=60, wa=104, fhx=0.20, fhz=-0.24, fhy=0.16, fel=-120)),
    (2, P(_lunge, hz=0.70, hyaw=-24, syaw=-8, hpitch=14, nfx=0.72, ffx=-0.62, ffa=26, nhx=0.46, nhz=0.24, wa=24, fhx=-0.20, fhz=-0.34)),
    (3, P(_lunge)), (6, P(_lunge, hz=0.675, nhz=-0.03, wa=-5)),
    (4, DRAW), (4, LOOSE)], events={"hit": 6}))


# ================================================================== 2: the ring. Once around on the front foot, the arm stretched out
def _turn(yaw, lead=50, reach=0.52, up=-0.02, **more):
    """yaw: which way her chest faces: 0 ahead, 90 to the viewer, -90 away. lead: how far to her right the arm points."""
    y = (yaw + 180) % 360 - 180
    a, b = math.radians(yaw), math.radians(yaw + lead)
    f = (math.cos(a), -math.sin(a))                                # x and depth of where she faces
    r = (f[1], -f[0])                                              # and of her right side
    k = 0.30
    wide = lambda s: (f[0] * 0.10 * s + r[0] * k * s, f[1] * 0.10 * s + r[1] * k * s)
    (nx, ny), (fx, fy) = wide(1), wide(-1)
    ax, ay = math.cos(b), -math.sin(b)
    p = dict(hz=0.70, hyaw=y, syaw=0, hpitch=7 * math.cos(a), spitch=5, kpitch=2, kyaw=max(min(y, 60), -60) if abs(y) < 110 else y,
             nfx=nx, nfy=ny * 0.5 - 0.02, nfz=0.11, ffx=fx, ffy=fy * 0.5 + 0.02, ffz=0.152, ffa=20,
             nhx=ax * reach, nhy=ay * reach * 0.9, nhz=up, nel=-90, fhx=-ax * 0.34, fhy=-ay * 0.30, fhz=-0.16, fel=-100)
    p.update(wa=0 if ax >= 0 else 180, wy=math.degrees(math.asin(max(-1, min(1, -ay)))))
    p.update(more)
    return P(p)


add(drawn("atk2", [
    (2, P(hz=0.72, hyaw=34, syaw=26, hpitch=8, spitch=6, kpitch=2, kyaw=24, nfx=0.34, ffx=-0.40, ffz=0.12, ffa=12, nhx=-0.40, nhz=-0.20, nhy=-0.24, nel=-170, wa=190, fhx=0.30, fhz=-0.16, fhy=0.04, fel=-90)),
    (2, _turn(-6, 40, 0.46, -0.10)),
    (2, _turn(-52, 44, 0.54, 0.0, hz=0.72, nfx=0.40, ffx=-0.34, ffz=0.15)),
    (2, _turn(-112, 46)), (2, _turn(-168, 40, 0.50)), (2, _turn(-212, 34, 0.54, 0.02, hz=0.72, hpitch=-6)), (2, _turn(-272, 40, 0.48)), (2, _turn(-326, 36, 0.48, -0.06)),
    (4, P(_lunge, hz=0.70, hyaw=-20, syaw=-10, hpitch=10, spitch=7, nfx=0.60, ffx=-0.52, ffa=20, ffz=0.13, nhx=0.54, nhz=-0.06, wa=-4)),
    (4, DRAW), (4, LOOSE)], events={"hit": 5}))

# ================================================================== 3: over everybody's head. She leaps, the arm draws the arc, it comes down far ahead
_leap = dict(hyaw=-26, syaw=-8, hpitch=10, spitch=8, kpitch=8, kyaw=4, nfx=0.34, nfz=0.36, nfa=8, ffx=-0.40, ffz=0.30, ffa=66, nk=14, fk=4, hz=0.94)
add(drawn("atk3", [
    (3, P(hz=0.62, hyaw=8, syaw=14, hpitch=22, spitch=14, kpitch=2, kyaw=14, nfx=0.40, ffx=-0.40, ffz=0.13, ffa=18, nhx=-0.36, nhz=-0.28, nhy=-0.2, nel=-170, wa=214, fhx=0.30, fhz=-0.26, fhy=0.08, fel=-110)),
    (2, P(_leap, hz=1.02, hyaw=0, syaw=10, hpitch=-6, spitch=-6, kpitch=-8, nfx=0.26, nfz=0.32, nfa=40, ffx=-0.20, ffz=0.13, ffa=70, nhx=-0.22, nhz=0.42, nhy=-0.12, nel=150, wa=120, fhx=0.34, fhz=0.12, fhy=0.12, fel=-60, oz=0.10)),
    (2, P(_leap, hz=0.99, hyaw=-14, syaw=0, hpitch=0, spitch=0, nhx=0.12, nhz=0.50, nhy=-0.12, nel=60, wa=78, fhx=0.20, fhz=-0.10, fhy=0.2, fel=-90, oz=0.27)),
    (2, P(_leap, nhx=0.46, nhz=0.26, nhy=-0.08, nel=-60, wa=40, fhx=-0.28, fhz=-0.20, fhy=0.16, fel=-150, oz=0.32)),
    (3, P(_leap, hpitch=14, nhx=0.54, nhz=-0.04, nhy=-0.06, nel=-90, wa=16, fhx=-0.38, fhz=-0.12, fhy=0.14, fel=-160, oz=0.25)),
    (3, P(_lunge, hz=0.60, hyaw=-26, hpitch=22, spitch=13, nfx=0.62, ffx=-0.60, ffa=30, nhx=0.52, nhz=-0.16, wa=8, fhx=-0.38, fhz=-0.14, sqx=1.03, sqz=0.97)),
    (6, P(_lunge, hz=0.625, hyaw=-26, hpitch=20, spitch=12, nfx=0.62, ffx=-0.60, ffa=30, nhx=0.52, nhz=-0.18, wa=4, fhx=-0.36, fhz=-0.20)),
    (4, DRAW), (4, LOOSE)], events={"hit": 11}))

# ================================================================== 4: reel in. Out, hooked, cranked home, and onto the point
_pull = dict(hz=0.70, hyaw=-24, syaw=-4, hpitch=-15, spitch=-3, kpitch=2, kyaw=6, nfx=0.66, nfz=0.12, nfa=-14, nfy=-0.10, ffx=-0.34, ffz=0.10, nhx=0.26, nhz=-0.24, nhy=-0.16, nel=-150, wa=5, fel=-100)
_point = dict(hz=0.665, hyaw=-22, syaw=-12, hpitch=20, spitch=11, kpitch=6, kyaw=6, nfx=0.68, nfy=-0.10, ffx=-0.78, ffz=0.192, ffa=42, ffy=0.10, nhx=0.44, nhz=-0.20, nhy=-0.12, nel=-120, wa=2, fhx=0.30, fhz=-0.26, fhy=0.04, fel=-120, grip=1.0)
add(drawn("atk4", [
    (2, P(hz=0.76, hyaw=10, syaw=14, hpitch=0, spitch=4, kpitch=3, kyaw=16, nfx=0.36, ffx=-0.42, ffz=0.115, ffa=10, nhx=-0.14, nhz=-0.22, nhy=-0.24, nel=-175, wa=4, fhx=0.34, fhz=-0.14, fhy=0.04, fel=-90)),
    (7, P(_lunge, hz=0.675, hyaw=-30, nhx=0.55, nhz=0.03, wa=3)),
    (3, P(_pull, fhx=0.42, fhz=-0.08, fhy=-0.02)),
    (3, P(_pull, hz=0.72, hpitch=-19, nhx=0.20, nhz=-0.24, wa=7, fhx=0.40, fhz=-0.22, fhy=-0.02)),
    (3, P(_pull, hz=0.69, hpitch=-12, nhx=0.24, nhz=-0.26, wa=4, fhx=0.32, fhz=-0.06, fhy=-0.02)),
    (3, P(_pull, hz=0.68, hyaw=4, syaw=10, hpitch=-6, spitch=2, kyaw=12, nfx=0.50, nfz=0.16, nfa=-10, nhx=-0.10, nhz=-0.24, nhy=-0.24, nel=-175, wa=3, fhx=0.06, fhz=-0.28, fhy=-0.06, grip=1.0)),
    (10, P(_point, nfx=0.73)),
    (4, DRAW), (4, LOOSE)], events={"hit": 24}))

# ================================================================== out of a run: low, the arm swings through from below, the chain races over the ground
_skid = dict(hz=0.535, hyaw=-24, syaw=-10, hpitch=24, spitch=14, kpitch=6, kyaw=6, nfx=0.76, nfy=-0.10, nfa=-8, nfz=0.115, ffx=-0.62, ffz=0.185, ffa=52, ffy=0.10, fk=4)
RISE = P(_skid, hz=0.66, hyaw=-18, syaw=-4, hpitch=12, spitch=9, nfx=0.56, nfa=0, nfz=0.10, ffx=-0.46, ffz=0.13, ffa=20, nhx=0.36, nhz=-0.14, nhy=-0.16, nel=-120, wa=18, fhx=-0.28, fhz=-0.32, fhy=0.14, fel=-140)
add(drawn("rush", [
    (2, P(_skid, hz=0.60, hyaw=10, syaw=12, hpitch=20, nfx=0.50, nfz=0.16, nfa=-14, nhx=-0.44, nhz=-0.16, nhy=-0.18, nel=-170, wa=200, fhx=0.36, fhz=-0.18, fhy=0.08, fel=-100)),
    (2, P(_skid, hz=0.55, hyaw=-4, syaw=2, nhx=0.04, nhz=-0.48, nhy=-0.22, nel=-140, wa=-70, fhx=0.14, fhz=-0.34, fhy=0.14, fel=-120)),
    (3, P(_skid, nhx=0.52, nhz=-0.18, nhy=-0.08, nel=-100, wa=-6, fhx=-0.38, fhz=-0.10, fhy=0.16, fel=-160, sqx=1.03, sqz=0.98)),
    (6, P(_skid, hz=0.545, nhx=0.52, nhz=-0.14, nhy=-0.08, nel=-100, wa=0, fhx=-0.36, fhz=-0.16, fhy=0.16, fel=-160)),
    (3, RISE),
    (4, LOOSE)], events={"hit": 5}))

# ================================================================== in the air
AIR = {k: v for k, v in dict(_up, nfx=0.26, nfz=0.46, nfa=20, ffx=-0.26, ffz=0.30, ffa=66, nk=20, fk=6, hz=0.98).items() if k not in ("wa", "wy", "wr")}
DOWN = P(AIR, hyaw=-32, syaw=-10, hpitch=20, spitch=14, kpitch=16, nhx=0.52, nhz=-0.20, nhy=-0.08, nel=-90, wa=-26, fhx=-0.36, fhz=0.04, fhy=0.16, fel=-170)
OPEN = P(AIR, hyaw=-24, hpitch=10, spitch=9, kpitch=11, nhx=0.38, nhz=-0.30, nhy=-0.12, nel=-110, wa=-42, fhx=-0.28, fhz=0.02, fhy=0.22, fel=-160)
add(drawn("air1", [
    (2, P(AIR, hyaw=8, syaw=16, hpitch=-6, spitch=-8, kpitch=2, nhx=-0.30, nhz=0.34, nhy=-0.14, nel=165, wa=138, fhx=0.38, fhz=0.04, fhy=0.12, fel=-70)),
    (2, P(AIR, hyaw=-18, syaw=0, hpitch=8, spitch=4, kpitch=10, nhx=0.32, nhz=0.38, nhy=-0.12, nel=-20, wa=48, fhx=0.06, fhz=-0.22, fhy=0.2, fel=-120)),
    (7, DOWN), (60, OPEN)], events={"hit": 5}))
_wheel = dict(AIR, hyaw=-46, syaw=-8, spitch=6, kpitch=6, kyaw=-8)
add(drawn("air2", [
    (2, P(_wheel, hpitch=-2, nhx=0.04, nhz=0.52, nhy=-0.10, nel=20, wa=92, fhx=-0.30, fhz=-0.22, fhy=0.14, fel=-150)),
    (2, P(_wheel, hpitch=8, nhx=0.55, nhz=0.06, nhy=-0.06, nel=-80, wa=4, fhx=-0.38, fhz=0.0, fhy=0.12, fel=-170)),
    (2, P(_wheel, hpitch=14, nhx=0.16, nhz=-0.48, nhy=-0.14, nel=-160, wa=-86, fhx=-0.22, fhz=0.28, fhy=0.16, fel=160)),
    (2, P(_wheel, hyaw=-14, syaw=14, hpitch=4, nhx=-0.44, nhz=0.02, nhy=-0.16, nel=-180, wa=180, fhx=0.38, fhz=0.0, fhy=0.12, fel=-80)),
    (2, P(_wheel, hpitch=-2, nhx=0.04, nhz=0.52, nhy=-0.10, nel=20, wa=92, fhx=-0.30, fhz=-0.22, fhy=0.14, fel=-150)),
    (6, DOWN), (60, OPEN)], events={"hit": 5}))

# straight down along her own chain: the point is in the ground before she is
_dive = dict(AIR, hyaw=-22, syaw=-4, hpitch=16, spitch=14, kpitch=28, nfx=0.14, nfz=0.62, nfa=50, ffx=-0.10, ffz=0.50, ffa=70, nk=30, fk=30)
add(drawn("slam_fall", [
    (3, P(_dive, hpitch=2, spitch=-2, kpitch=16, nhx=0.24, nhz=0.44, nhy=-0.14, nel=0, wa=-40, fhx=-0.20, fhz=0.20, fhy=0.2, fel=170)),
    (3, P(_dive, nhx=0.32, nhz=-0.14, nhy=-0.10, nel=-60, wa=-88, wr=0, fhx=0.10, fhz=-0.10, fhy=0.16, fel=-100)),
    (60, P(_dive, hpitch=20, spitch=18, nhx=0.22, nhz=-0.40, nhy=-0.06, nel=-150, wa=-90, wr=0, grip=1.0))]))
_plant = dict(hz=0.48, hyaw=-20, syaw=-4, hpitch=34, spitch=24, kpitch=8, kyaw=8, nfx=0.46, ffx=-0.52, ffz=0.18, ffa=48, fk=4)
add(drawn("slam_land", [
    (3, P(_plant, hz=0.465, nhx=0.36, nhz=-0.36, nhy=-0.08, nel=-140, wa=-34, wr=0, grip=1.0, sqx=1.07, sqz=0.93)),
    (6, P(_plant, hz=0.50, hyaw=-34, syaw=-16, hpitch=24, spitch=16, nfx=0.54, ffx=-0.46, nhx=0.54, nhz=-0.22, nhy=-0.06, nel=-90, wa=-4, fhx=-0.38, fhz=0.02, fhy=0.12, fel=-170)),
    (3, RISE),
    (3, DRAW), (3, LOOSE)], events={"hit": 0}))

# ================================================================== what is the same with every weapon: the blade shut, close to her
_b = dict(wy=0, wr=180)
add(shared("roll", D, dict(_b, way=200)))
add(shared("slide", D, *[dict(wy=0, wr=0, wz=-0.15, way=w) for w in (-34, 0, 12, 10, 11, 4, -22)]))      # shut, the point first, the handle behind her arm
add(shared("low", D, *[dict(wy=0, wr=0, wz=-0.15, way=w) for w in (6, 1, -1, 0)]))
add(shared("flip", D, dict(_b, way=205)))
add(shared("mantle", D, dict(_b, way=250), dict(_b, way=236), dict(_b, way=212), dict(_b, way=206), dict(_b, way=202)))
add(shared("heal", D, dict(wy=0, wr=0, way=-56)))
add(shared("hurt", D, dict(_b, way=168), dict(_b, way=176), dict(_b, way=196)))
add(shared("death", D, dict(_b, way=168), dict(_b, way=196), dict(_b, way=204), dict(_b, way=200), dict(_b, way=196), dict(_b, way=194)))
add(shared("iai", D, dict(_b, way=186), dict(wy=0, wr=0, way=-10), dict(wy=0, wr=0, way=6), dict(wy=0, wr=0, way=10), dict(wy=0, wr=0, way=8)))
