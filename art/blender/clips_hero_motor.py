"""The motor sword: loud, and stronger than she is. The saw always goes first and she comes after it: it pulls her through the air,
rips itself up out of the ground, swings her round like a hammer thrower, and at the end she stands on it and presses.
"""
import math

from hero_motor import D
from moves import DEFAULT, _run, _top, _up, READY, again, drawn, pose, shared, solve

CLIPS = {}
K = D["scale"]


def add(c):
    CLIPS[c.name] = c


def way(a):
    """The tank stays above, whichever way it points."""
    return 180 if math.cos(math.radians(a)) < 0 else 0


def P(base=None, at=None, **k):
    """A pose of hers with both hands on the motor sword. at: where the throttle is, in cells ahead of her and above the ground."""
    k = {"wy": 0, "grip": 1.0, **(base or {}), **k}
    at = at or k.pop("at", None)
    k.pop("at", None)
    p = {**{q: v for q, v in pose().items() if q != "wr" or q in k}, **k}
    p.setdefault("wr", way(p["wa"] - p.get("brot", 0)))
    if at:
        still = {**DEFAULT, **p, "brot": 0, "ox": 0, "oz": 0}
        for _ in range(12):                                    # the hand goes to wherever the throttle has to be
            g = solve(still, D)["weapon"].translation
            for q, d in (("nhx", at[0] - g.x), ("nhz", at[1] - g.z)):
                still[q] += d / K
        p.update(nhx=still["nhx"], nhz=still["nhz"])
        off = math.hypot(at[0] - g.x, at[1] - g.z)
        if off > 0.03:
            print(f"the throttle at {at} is {off:.2f} out of her reach")
        while math.sqrt(p["nhx"] ** 2 + p["nhz"] ** 2) > 0.62:       # a stretched arm, not one that points past the end of itself
            p["nhx"], p["nhz"] = p["nhx"] * 0.98, p["nhz"] * 0.98
    return p


def legs(name, *over, ticks=None):
    """The katana's legs under another upper body."""
    c = again(name, *[{}], ticks=ticks)
    keep = lambda p: {k: v for k, v in p.items() if k not in ("wr", "wy", "grip")}
    return drawn(name, [(d, P(keep(c.pose(t)), **over[min(i, len(over) - 1)])) for i, (t, d) in enumerate(c.frames)], c.loop, c.events)


# ================================================================== standing: wide, planted, the saw across the front of her
_feet = dict(nfx=-0.42, nfy=-0.10, ffx=0.42, ffy=0.05, nfz=0.10, ffz=0.10, nk=190, fk=0)
STAND = dict(_feet, hz=0.915, hyaw=38, syaw=2, hpitch=-3, spitch=5, kpitch=4, kyaw=30, at=(-0.20, 1.10), nhy=-0.22, nel=185, wa=-17, fel=-40)
add(drawn("idle", [(60, P(STAND))], loop=True))


# ================================================================== running: level at the hip, it pulls and she runs after it, upright
_hold = dict(hyaw=6, syaw=18, hpitch=8, spitch=8, kpitch=3, kyaw=12, nhy=-0.25, nel=185, fel=-60)


def _stride(u):
    s, c, s2 = math.sin(math.tau * u), math.cos(math.tau * u), math.sin(2 * math.tau * u)
    r = _run(u)
    hz = r["hz"] - 0.015
    return P({**r, **_hold, "hz": hz, "hyaw": 2 + 7 * s, "syaw": 20 - 6 * s, "spitch": 8 + 2 * s2, "kpitch": 3 + 2 * s2},
             at=(-0.16 + 0.015 * c, 1.12 + 0.55 * (hz - 0.89)), wa=2 + 1.5 * s2)


add(drawn("run", [(2, _stride(i / 15)) for i in range(15)], loop=True))

add(legs("run_start", dict(_hold, hz=0.80, hyaw=26, syaw=10, hpitch=10, spitch=10, at=(-0.22, 1.02), wa=4),
         dict(_hold, hz=0.83, hyaw=14, syaw=14, hpitch=-2, spitch=4, at=(0.10, 1.08), wa=6),
         dict(_hold, hz=0.88, hyaw=8, syaw=16, hpitch=2, spitch=6, at=(0.02, 1.12), wa=3)))
# she brakes with its nose on the floor
add(legs("run_stop", dict(_hold, hz=0.80, hyaw=20, syaw=16, hpitch=-10, spitch=6, kpitch=2, at=(-0.17, 1.03), wa=-32),
         dict(_hold, hz=0.79, hyaw=24, syaw=14, hpitch=-6, spitch=7, at=(-0.14, 1.02), wa=-32),
         {**_hold, **_feet, **dict(hz=0.85, hyaw=26, syaw=8, hpitch=-4, spitch=5, nfx=-0.38, ffx=0.40, at=(-0.12, 1.07), wa=-26)},
         dict(STAND, hz=0.90, nfx=-0.40, ffx=0.42, at=(-0.19, 1.09), wa=-20)))
add(legs("turn", dict(_hold, hyaw=44, syaw=10, hpitch=6, spitch=8, kyaw=20, at=(0.26, 1.10), nhy=-0.20, nel=-20, wa=172, fel=200),
         dict(_hold, hyaw=54, syaw=10, hpitch=12, spitch=10, kyaw=26, at=(0.00, 1.04), nhy=-0.06, wa=-26, wy=54, fel=-90),
         dict(_hold, hyaw=16, hpitch=10, spitch=8, at=(-0.12, 1.08), wa=-2), ticks=(3, 3, 3)))

# ================================================================== in the air: its nose goes first, up as well as down
_air = dict(hyaw=14, syaw=14, kyaw=14, nhy=-0.20, nel=190, fel=-60)
add(legs("jump", dict(_air, hpitch=2, spitch=2, nhx=-0.10, nhz=-0.42, wa=26), dict(_air, hpitch=0, spitch=0, nhx=-0.04, nhz=-0.38, wa=38),
         dict(_air, hpitch=0, spitch=0, nhx=-0.02, nhz=-0.38, wa=36), dict(_air, hpitch=2, spitch=2, nhx=-0.05, nhz=-0.40, wa=28)))
add(legs("apex", dict(_air, hpitch=5, spitch=6, nhx=-0.08, nhz=-0.40, wa=18), dict(_air, hpitch=6, spitch=8, nhx=-0.10, nhz=-0.38, wa=7),
         dict(_air, hpitch=7, spitch=8, nhx=-0.12, nhz=-0.36, wa=-4)))
add(legs("fall", dict(_air, hpitch=6, spitch=8, nhx=-0.13, nhz=-0.32, wa=-15), dict(_air, hpitch=6, spitch=8, nhx=-0.14, nhz=-0.28, wa=-24),
         dict(_air, hpitch=6, spitch=8, nhx=-0.14, nhz=-0.26, wa=-29), {}))
_f = CLIPS["fall"]                                      # it shakes to and fro between two drawings
add(drawn("fall", [(d, _f.pose(min(t, 6) if i < 3 else 3)) for i, (t, d) in enumerate(_f.frames)], _f.loop, _f.events))
_dip = dict(_feet, hz=0.60, hyaw=26, syaw=10, hpitch=16, spitch=14, kpitch=8, kyaw=20, nfx=-0.44, ffx=0.42, nfa=14, nfz=0.125, nk=0, fk=0, nhy=-0.22, nel=185, fel=-50)
_rise = [P(_dip, hz=0.70, hpitch=9, spitch=10, nfa=8, nfz=0.115, at=(-0.14, 0.98), wa=-22), P(STAND, hz=0.82, hpitch=2, spitch=7, at=(-0.18, 1.05), wa=-19)]
add(drawn("land", [(3, P(_dip, at=(-0.10, 0.90), wa=-27, sqx=1.05, sqz=0.95)), (3, _rise[0]), (3, _rise[1])]))
_deep = dict(_dip, hz=0.46, hyaw=22, hpitch=28, spitch=22, kpitch=6, nfx=-0.50, ffx=0.46, nfz=0.205, nfa=46, nk=4)
add(drawn("land_hard", [(3, P(_deep, at=(-0.06, 0.78), wa=-23, sqx=1.06, sqz=0.94)), (6, P(_deep, hz=0.475, at=(-0.05, 0.76), wa=-22)), (4, P(_deep, hz=0.54, hpitch=22, nfa=30, nfz=0.15, at=(-0.09, 0.86), wa=-24)),
                        (4, _rise[0]), (4, _rise[1])]))

# ================================================================== 1: the thrust. It pulls, she flies after it. Then it saws for as long as she likes
_fly = dict(hz=0.75, hyaw=4, syaw=26, hpitch=58, spitch=16, kpitch=14, kyaw=8, nfx=-0.66, nfz=0.28, nfa=72, nfy=-0.08, ffx=-0.34, ffz=0.38, ffa=64, ffy=0.08, nk=10, fk=24,
            nhy=-0.08, nel=-100, fel=-90, wa=0)
_saw = dict(hz=0.71, hyaw=20, syaw=16, hpitch=15, spitch=13, kpitch=8, kyaw=14, nfx=-0.62, nfz=0.178, nfa=34, nfy=-0.10, ffx=0.50, ffz=0.10, ffa=0, ffy=0.08, nk=2, fk=0,
            nhy=-0.22, nel=195, fel=-70, at=(0.16, 0.98), wa=1)
SAWS = [P(_saw), P(_saw, hz=0.70, hpitch=16, at=(0.13, 0.965), wa=2.5), P(_saw, hz=0.717, hpitch=14, spitch=15, at=(0.18, 0.985), wa=-0.5)]
OUT = [P(_saw, hz=0.80, hyaw=26, syaw=8, hpitch=-6, spitch=2, kpitch=4, kyaw=20, nfx=-0.48, nfz=0.11, nfa=6, ffx=0.46, ffa=-6, nk=180, at=(-0.10, 1.10), wa=13), P(STAND, hz=0.88, hpitch=-5, at=(-0.19, 1.09), wa=-9)]
add(drawn("atk1", [
    (2, P(STAND, hz=0.82, hyaw=34, syaw=10, hpitch=6, spitch=8, nfx=-0.44, ffx=0.40, ffz=0.13, ffa=-10, at=(-0.36, 1.06), wa=-6)),
    (3, P(STAND, hz=0.68, hyaw=28, syaw=16, hpitch=20, spitch=16, kpitch=8, kyaw=20, nfx=-0.44, nfa=16, nfz=0.125, nk=0, ffx=0.36, ffz=0.18, ffa=-14, at=(-0.36, 0.94), wa=-3)),
    (2, P(_fly, hz=0.70, hyaw=10, syaw=18, hpitch=34, spitch=16, kpitch=10, nfx=-0.70, nfz=0.20, nfa=52, ffx=0.16, ffz=0.32, ffa=20, at=(0.30, 0.98), wa=1)),
    (4, P(_fly, at=(0.57, 0.99), wa=1)),
    (4, P(_fly, hz=0.76, hpitch=62, nfx=-0.70, nfz=0.36, ffx=-0.44, ffz=0.32, ffa=60, at=(0.58, 1.01), wa=-1)),
    (3, P(_fly, hz=0.72, hpitch=46, spitch=16, kpitch=12, nfx=-0.66, nfz=0.32, nfa=70, ffx=0.08, ffz=0.28, ffa=24, at=(0.44, 0.98), wa=0)),
    (3, P(_saw, hz=0.66, hpitch=26, spitch=16, nfx=-0.64, nfz=0.20, nfa=50, ffx=0.42, ffz=0.105, ffa=-4, at=(0.28, 0.95), wa=1)),
    (2, SAWS[0]), (2, SAWS[1]), (2, SAWS[2]), (4, OUT[0]), (4, OUT[1])], events={"hit": 7}))
add(drawn("saw", [(2, SAWS[0]), (2, SAWS[1]), (2, SAWS[2])], loop=True, events={"hit": 0}))

# ================================================================== 2: its nose goes into the floor and rips itself out again, upwards
_bite = dict(_saw, hz=0.66, hyaw=26, syaw=14, hpitch=20, spitch=16, nfx=-0.56, ffx=0.50, at=(-0.02, 1.02), wa=-34)
_rip = dict(hz=0.655, hyaw=22, syaw=10, hpitch=-14, spitch=-12, kpitch=-6, kyaw=12, nfx=-0.76, nfz=0.12, nfa=8, nfy=-0.10, ffx=0.76, ffz=0.10, ffa=0, ffy=0.06, nk=200, fk=0,
            nhy=-0.24, nel=-120, fel=-100, at=(0.16, 0.92), wa=48)
add(drawn("atk2", [
    (2, P(_bite)), (3, P(_bite, hz=0.615, hpitch=25, spitch=18, at=(-0.08, 0.95), wa=-33)),
    (2, P(_rip, hz=0.63, hyaw=24, syaw=12, hpitch=0, spitch=0, kpitch=0, nfx=-0.70, ffx=0.70, at=(0.10, 0.86), wa=6)),
    (3, P(_rip)), (3, P(_rip, hz=0.70, hpitch=-18, spitch=-14, kpitch=-8, ffz=0.13, ffa=-14, at=(0.10, 1.06), wa=66)),
    (5, P(_rip, hz=0.68, hpitch=-15, spitch=-12, at=(0.12, 1.00), wa=59)),
    (4, P(_rip, hz=0.80, hpitch=-6, spitch=-2, kpitch=0, nfx=-0.52, nfa=0, nfz=0.10, ffx=0.50, at=(-0.02, 1.10), wa=34)), (4, OUT[1])], events={"hit": 7}))


# ================================================================== 3: the weight of it swings her round like a hammer thrower
def _whirl(way, tilt=0.0, reach=0.18, lead=46, head=None, **k):
    """way: where the saw points, seen from above: 0 ahead, -90 away from the viewer, -180 back. She hangs on the other end."""
    b, yaw = math.radians(way), way + lead
    d = (math.cos(b), -math.sin(b))
    y, r = (yaw + 180) % 360 - 180, math.radians(yaw)
    lift = 0.5 - 0.5 * math.cos(r)
    p = dict(hz=0.84 + 0.06 * lift, hx=-0.08 * d[0], hyaw=y, syaw=0, hpitch=-15 * d[0], spitch=-10 * d[0], kpitch=2 * d[0], kyaw=y if head is None else head,
             nhx=d[0] * reach, nhy=d[1] * reach, nhz=-0.30, nel=-90, fel=-90, wa=0 if d[0] >= 0 else 180, wy=math.degrees(math.asin(-d[1])),
             nfx=-0.24 * math.cos(r) - 0.10 * math.sin(r), nfy=-0.10 - 0.06 * math.sin(r), nfz=0.11 + 0.03 * lift, nfa=8,
             ffx=0.30 * math.cos(r) + 0.06 * d[0], ffy=0.08 - 0.10 * math.sin(r), ffz=0.13 + 0.28 * lift, ffa=6 + 40 * lift, nk=180, fk=10)
    p.update(k)
    return P(p, wr=0 if d[0] >= 0 else 180, wa=(tilt if d[0] >= 0 else 180 - tilt))


_front = dict(hz=0.945, hx=-0.06, hyaw=30, syaw=6, hpitch=-18, spitch=-12, kpitch=-4, kyaw=16, nfx=-0.10, nfz=0.10, nfa=0, nfy=-0.08, ffx=0.60, ffz=0.40, ffa=-34, ffy=0.05, nk=0, fk=20,
              nhy=-0.18, nel=-120, fel=-90, at=(0.00, 1.29), wa=1)
_seen = lambda way: 10 if way > -70 else None if way > -250 else 10
add(drawn("atk3", [
    (2, _whirl(14, -10, head=16, hz=0.80)), (2, _whirl(20, -14, head=18, hz=0.77, hpitch=-6, spitch=0))]
    + [(2, _whirl(w, t, head=_seen(w))) for w, t in ((-20, -6), (-60, -2), (-114, 0), (-150, 1), (-186, 1), (-222, 1), (-252, 0), (-294, -1), (-326, -1))]
    + [(3, P(_front, hz=0.925, at=(-0.03, 1.25), wa=-2, ffz=0.32)), (5, P(_front)), (4, P(_front, hz=0.93, hpitch=-8, spitch=-4, kpitch=0, ffx=0.54, ffz=0.20, ffa=-20, at=(0.06, 1.26), wa=5)),
       (4, P(STAND, hz=0.88, hpitch=2, spitch=6, nfx=-0.30, ffx=0.46, at=(0.00, 1.14), wa=-4))], events={"hit": 8}))

# ================================================================== 4: full weight. Up with it, down through whatever is there, one boot on the blade, and then she presses
_press = dict(hz=0.83, hx=0.17, hyaw=30, syaw=14, hpitch=24, spitch=24, kpitch=22, kyaw=22, nfx=-0.50, nfz=0.178, nfa=34, nfy=-0.10, ffx=0.80, ffz=0.50, ffa=26, ffy=-0.24, nk=0, fk=44,
              nhy=-0.24, nel=190, fel=-30, at=(0.06, 0.93), wa=-31)
_up4 = dict(hz=0.95, hx=-0.02, hyaw=26, syaw=12, hpitch=-8, spitch=-8, kpitch=-6, kyaw=16, nfx=-0.22, nfz=0.10, nfa=0, nfy=-0.10, ffx=0.30, ffz=0.36, ffa=10, ffy=0.05, nk=0, fk=18,
            nhy=-0.16, nel=180, fel=-60, at=(0.30, 1.42), wa=70)
PRESS = [P(_press), P(_press, hz=0.82, hpitch=26, at=(0.055, 0.915), wa=-31.5), P(_press, hz=0.835, hpitch=23, spitch=25, at=(0.07, 0.935), wa=-30.5)]
add(drawn("atk4", [
    (3, P(_up4, hz=0.88, hpitch=-4, spitch=0, ffz=0.18, ffa=-6, ffx=0.40, at=(0.04, 1.24), wa=38)), (4, P(_up4)), (3, P(_up4, hz=0.97, hpitch=-12, spitch=-12, ffz=0.46, at=(0.32, 1.46), wa=84)),
    (2, P(_up4, hz=0.94, hx=0.08, hpitch=8, spitch=8, kpitch=8, ffx=0.56, ffz=0.50, ffa=10, at=(0.14, 1.34), wa=18)),
    (3, P(_press, hz=0.80, hpitch=28, spitch=26, at=(0.08, 0.90), wa=-31, sqx=1.04, sqz=0.96)), (2, PRESS[0]), (2, PRESS[1]), (2, PRESS[2]),
    (4, P(_press, hz=0.76, hpitch=32, spitch=28, ffz=0.455, at=(0.06, 0.86), wa=-32)),
    (3, P(_rip, hz=0.74, hpitch=-12, spitch=-8, kpitch=0, nfx=-0.62, ffx=0.60, ffz=0.16, ffa=-16, at=(0.02, 1.02), wa=20)), (5, OUT[0]), (5, OUT[1])], events={"hit": 12}))
add(drawn("press", [(2, PRESS[0]), (2, PRESS[1]), (2, PRESS[2])], loop=True, events={"hit": 0}))

# ================================================================== out of the dodge: its nose bites into the floor and tows her along on her heels
_tow = dict(hz=0.645, hx=-0.02, hyaw=26, syaw=28, hpitch=-20, spitch=0, kpitch=-6, kyaw=16, nfx=0.20, nfz=0.12, nfa=-16, nfy=-0.12, ffx=0.56, ffz=0.13, ffa=-22, ffy=0.06, nk=30, fk=30,
            nhy=-0.16, nel=-150, fel=-60, at=(-0.03, 0.95), wa=-29)
add(drawn("rush", [
    (2, P(_deep, hz=0.56, hpitch=26, spitch=18, nfx=-0.56, ffx=0.30, ffz=0.16, ffa=-8, at=(-0.10, 0.86), wa=-20)), (2, P(_deep, hz=0.60, hpitch=14, spitch=14, nfx=-0.40, nfz=0.15, nfa=24, ffx=0.52, ffz=0.12, ffa=-10, at=(0.10, 0.84), wa=-25)),
    (4, P(_tow)), (4, P(_tow, hz=0.63, hpitch=-22, nfx=0.16, ffx=0.54, at=(-0.05, 0.925), wa=-28)), (4, P(_tow, hz=0.655, hpitch=-18, nfx=0.12, nfa=-8, ffa=-14, at=(-0.03, 0.965), wa=-30)),
    (4, P(_rip, hz=0.72, hpitch=-8, spitch=-6, kpitch=0, nfx=-0.30, ffx=0.56, ffa=-6, at=(0.06, 1.02), wa=22)), (4, OUT[0]), (4, OUT[1])], events={"hit": 4}))

# ================================================================== in the air: down through it, and then it rips itself up and takes her over backwards
_a1 = dict(_up, hz=0.98, hyaw=18, syaw=14, kyaw=14, nhy=-0.18, nel=-150, fel=-80)
add(drawn("air1", [(3, P(_a1, hpitch=-6, spitch=-8, kpitch=-4, nfx=0.14, nfz=0.52, nfa=32, ffx=-0.28, ffz=0.36, ffa=68, nhx=0.27, nhz=-0.16, wa=78)), (2, P(_a1, hpitch=6, spitch=4, kpitch=4, nfx=0.18, nfz=0.50, nfa=32, ffx=-0.36, ffz=0.42, ffa=74, nhx=0.08, nhz=-0.12, wa=24)),
                   (3, P(_a1, hpitch=22, spitch=18, kpitch=12, nfx=0.10, nfz=0.50, nfa=36, ffx=-0.48, ffz=0.48, ffa=80, nhx=0.00, nhz=-0.21, wa=-28)), (4, P(_a1, hpitch=28, spitch=22, kpitch=16, nfx=0.08, nfz=0.56, nfa=40, ffx=-0.44, ffz=0.54, ffa=80, nhx=-0.02, nhz=-0.13, wa=-52)),
                   (5, P(_a1, hpitch=14, spitch=12, kpitch=10, nfx=0.12, nfz=0.50, nfa=34, ffx=-0.32, ffz=0.42, ffa=64, nhx=-0.08, nhz=-0.30, wa=-36))], events={"hit": 5}))
_loop = dict(_a1, hz=0.96, hpitch=-16, spitch=-14, kpitch=-12, nfx=0.10, nfz=0.38, nfa=44, ffx=-0.18, ffz=0.30, ffa=66, nk=10, fk=10, nhx=0.10, nhz=-0.22, nel=-120, wa=18, bpz=0.30)
add(drawn("air2", [(3, P(_a1, hpitch=20, spitch=18, kpitch=14, nfx=0.12, nfz=0.60, nfa=44, ffx=-0.20, ffz=0.54, ffa=70, nhx=-0.03, nhz=-0.20, wa=-40))]
          + [(2, P(_loop, brot=-r, wr=0)) for r in (10, 52, 104, 158, 212, 262, 304, 336)] + [(5, P(_a1, hpitch=2, spitch=2, nfx=0.16, nfz=0.48, nfa=32, ffx=-0.26, ffz=0.36, ffa=62, nhx=-0.04, nhz=-0.36, wa=26))], events={"hit": 4}))

# ================================================================== from above: she stands on the engine and rides it down like a drill
_ride = dict(_a1, hz=1.02, hx=-0.10, hyaw=20, syaw=12, hpitch=26, spitch=18, kpitch=30, kyaw=16, nfx=0.10, nfz=0.60, nfa=6, nfy=-0.14, ffx=0.18, ffz=0.62, ffa=4, ffy=0.10, nk=10, fk=16, nhx=0.12, nhz=-0.06, nhy=-0.10, nel=170, fel=-20, wa=-86)
add(drawn("slam_fall", [(2, P(_a1, hpitch=-4, spitch=-4, nfx=0.14, nfz=0.56, nfa=30, ffx=-0.10, ffz=0.52, ffa=50, nhx=0.20, nhz=-0.20, wa=60)), (2, P(_ride, hpitch=14, spitch=12, kpitch=18, nhx=0.08, nhz=-0.10, wa=-24)),
                        (3, P(_ride)), (60, P(_ride, hz=1.03, nfz=0.61, ffz=0.63, wa=-88))]))
_drill = dict(hz=0.80, hx=-0.02, hyaw=26, syaw=10, hpitch=26, spitch=24, kpitch=26, kyaw=18, nfx=-0.34, nfz=0.10, nfa=0, nfy=-0.16, ffx=0.52, ffz=0.10, ffa=0, ffy=0.10, nk=150, fk=10,
              nhy=-0.12, nel=180, fel=-20, at=(0.31, 1.10), wa=-74)
add(drawn("slam_land", [(3, P(_drill, hz=0.72, hpitch=32, at=(0.34, 1.00), wa=-75, sqx=1.06, sqz=0.94)), (3, P(_drill, at=(0.31, 1.085))), (3, P(_drill, hz=0.79, hpitch=27, at=(0.32, 1.07), wa=-73)), (3, P(_drill, at=(0.31, 1.085))),
                        (3, P(_bite, hz=0.72, hpitch=2, spitch=6, nfx=-0.46, nfz=0.12, nfa=10, at=(0.04, 1.06), wa=-22)), (4, OUT[0]), (4, OUT[1])], events={"hit": 1}))

# ================================================================== what she does with one hand free, or turning with it
_trail = dict(floor=(1.60, -0.10, 172, 262), wy=0, wr=180, wz=-9)
add(shared("roll", D, _trail))
add(shared("slide", D, *[dict(wy=0, wr=0, wz=-0.15, way=w) for w in (-30, -13, -7, -9, -8, -13, -22)]))      # at arm's length, low, the teeth first
add(shared("low", D, *[dict(wy=0, wr=0, wz=-0.15, way=w) for w in (-8, -6, -7, -5)]))
add(shared("flip", D, wy=0, wr=180, wz=-9))
add(shared("mantle", D, dict(way=246, wy=0, wr=180, wz=-9), dict(way=238, wy=0, wr=180, wz=-9), _trail))
add(shared("heal", D, dict(floor=(1.60, -0.06, 0, -70), wy=0, wr=0)))
add(shared("hurt", D, _trail))
add(shared("death", D, _trail))
add(shared("iai", D, dict(way=184, wy=0, wr=180), dict(wy=0, wr=0)))
