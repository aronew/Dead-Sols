"""The laser cannon: heavy, slow, and it throws her back. On the move she carries it low; to fire it she goes down on one knee, lets it
fill up, and is pushed over the floor by her own beam. Then it is empty and smokes, and she has a moment to blow at her hair.

How many of its five lamps are lit is up to the game (art/weapons/plates.json, "turns").
"""
import math

from hero_laser import D
from moves import DEFAULT, _run, _up, READY, again, drawn, pose, shared, solve

CLIPS = {}
K = D["scale"]


def add(c):
    CLIPS[c.name] = c


def P(base=None, at=None, **k):
    """A pose of hers with both hands on the cannon. at: where its grip is, in cells ahead of her and above the ground."""
    k = {"wy": 0, "grip": 1.0, "swing": 0, "wz": -0.05, **(base or {}), **k}      # wz: her near arm lies over the stock
    at = at or k.pop("at", None)
    k.pop("at", None)
    p = {**{q: v for q, v in pose().items() if q != "wr" or q in k}, **k}
    p.setdefault("wr", 180 if math.cos(math.radians(p["wa"] - p.get("brot", 0))) < 0 else 0)      # the lamps stay above
    if at:
        still = {**DEFAULT, **p, "brot": 0, "ox": 0, "oz": 0}
        for _ in range(12):
            g = solve(still, D)["weapon"].translation
            for q, d in (("nhx", at[0] - g.x), ("nhz", at[1] - g.z)):
                still[q] += d / K
        p.update(nhx=still["nhx"], nhz=still["nhz"])
        off = math.hypot(at[0] - g.x, at[1] - g.z)
        if off > 0.03:
            print(f"the grip at {at} is {off:.2f} out of her reach")
        while math.sqrt(p["nhx"] ** 2 + p["nhz"] ** 2) > 0.62:
            p["nhx"], p["nhz"] = p["nhx"] * 0.98, p["nhz"] * 0.98
    return p


def legs(name, *over, ticks=None):
    """The katana's legs under another upper body."""
    c = again(name, *[{}], ticks=ticks)
    keep = lambda p: {k: v for k, v in p.items() if k not in ("wr", "wy", "wz", "grip", "pick", "pick2", "swing")}
    return drawn(name, [(d, P(keep(c.pose(t)), **over[min(i, len(over) - 1)])) for i, (t, d) in enumerate(c.frames)], c.loop, c.events)


# ================================================================== standing: wide, the cannon across her hip, level
_feet = dict(nfx=-0.42, nfy=-0.10, ffx=0.42, ffy=0.05, nfz=0.10, ffz=0.10, nk=190, fk=0)
STAND = dict(_feet, hz=0.915, hyaw=34, syaw=6, hpitch=-3, spitch=4, kpitch=2, kyaw=20, at=(-0.03, 1.19), nhy=-0.27, nel=200, wa=0, fel=-70)
add(drawn("idle", [(60, P(STAND))], loop=True))

# ================================================================== running: bent forward over it, the muzzle low
_hold = dict(hyaw=6, syaw=20, hpitch=14, spitch=14, kpitch=5, kyaw=10, nhy=-0.27, nel=175, fel=-80)


def _stride(u):
    s, c, s2 = math.sin(math.tau * u), math.cos(math.tau * u), math.sin(2 * math.tau * u)
    r = _run(u)
    hz = r["hz"] - 0.01
    return P({**r, **_hold, "hz": hz, "hyaw": 2 + 7 * s, "syaw": 22 - 6 * s, "spitch": 14 + 2 * s2, "kpitch": 5 + 2 * s2},
             at=(0.02 + 0.015 * c, 1.17 + 0.6 * (hz - 0.89)), wa=-21 + 2 * s2, swing=-13 + 9 * math.cos(2 * math.tau * u + 0.6))


add(drawn("run", [(2, _stride(i / 15)) for i in range(15)], loop=True))
add(legs("run_start", dict(_hold, hz=0.80, hyaw=26, syaw=10, hpitch=14, spitch=12, at=(-0.06, 1.05), wa=-12, swing=6),
         dict(_hold, hz=0.83, hyaw=14, syaw=14, hpitch=16, spitch=14, at=(-0.01, 1.08), wa=-19, swing=-16),
         dict(_hold, hz=0.88, hyaw=8, syaw=18, at=(0.02, 1.16), wa=-21, swing=-20)))
add(legs("run_stop", dict(_hold, hz=0.80, hyaw=20, syaw=16, hpitch=-8, spitch=6, kpitch=2, at=(-0.02, 1.07), wa=-9, swing=24),
         dict(_hold, hz=0.79, hyaw=24, syaw=14, hpitch=-7, spitch=6, kpitch=2, at=(-0.03, 1.06), wa=-6, swing=16),
         {**_hold, **_feet, **dict(hz=0.85, hyaw=28, syaw=10, hpitch=-4, spitch=5, kpitch=2, nfx=-0.38, ffx=0.40, at=(-0.03, 1.12), wa=-3, swing=-8)},
         dict(STAND, hz=0.90, nfx=-0.40, ffx=0.42, at=(-0.03, 1.175), wa=-1, swing=3)))
add(legs("turn", dict(_hold, hyaw=40, syaw=10, hpitch=6, spitch=8, kyaw=20, at=(0.24, 1.12), nhy=-0.20, nel=-20, wa=196, fel=200, swing=20),
         dict(_hold, hyaw=52, syaw=10, hpitch=12, spitch=10, kyaw=26, at=(0.02, 1.08), nhy=-0.10, wa=-30, wy=50, fel=-90, swing=26),
         dict(_hold, hyaw=16, hpitch=12, spitch=12, at=(0.00, 1.10), wa=-18, swing=8), ticks=(3, 3, 3)))

# ================================================================== in the air: close to her on the way up, its weight ahead of her on the way down
_air = dict(hyaw=18, syaw=32, kyaw=10, nhy=-0.26, nel=190, fel=-70)
add(legs("jump", dict(_air, hpitch=4, spitch=4, nhx=-0.02, nhz=-0.36, wa=-4, swing=-30), dict(_air, hpitch=2, spitch=2, nhx=0.02, nhz=-0.32, wa=6, swing=-34),
         dict(_air, hpitch=2, spitch=2, nhx=0.02, nhz=-0.32, wa=5, swing=-30), dict(_air, hpitch=4, spitch=4, nhx=0.01, nhz=-0.33, wa=0, swing=-18)))
add(legs("apex", dict(_air, hpitch=7, spitch=8, nhx=0.00, nhz=-0.33, wa=-6, swing=-4), dict(_air, hpitch=8, spitch=9, nhx=0.00, nhz=-0.32, wa=-12, swing=8),
         dict(_air, hpitch=8, spitch=9, nhx=-0.01, nhz=-0.31, wa=-17, swing=18)))
add(legs("fall", dict(_air, hpitch=7, spitch=8, nhx=-0.02, nhz=-0.28, wa=-22, swing=26), dict(_air, hpitch=7, spitch=8, nhx=-0.03, nhz=-0.25, wa=-27, swing=32),
         dict(_air, hpitch=7, spitch=8, nhx=-0.03, nhz=-0.23, wa=-30, swing=36), {}))
_f = CLIPS["fall"]
add(drawn("fall", [(d, _f.pose(min(t, 6) if i < 3 else 3)) for i, (t, d) in enumerate(_f.frames)], _f.loop, _f.events))
_dip = dict(_feet, hz=0.60, hyaw=26, syaw=12, hpitch=14, spitch=12, kpitch=6, kyaw=18, nfx=-0.44, ffx=0.42, nfa=14, nfz=0.125, nk=0, fk=0, nhy=-0.27, nel=190, fel=-70)
_rise = [P(_dip, hz=0.70, hpitch=9, spitch=9, nfa=8, nfz=0.115, at=(-0.01, 0.98), wa=-14, swing=-12), P(STAND, hz=0.82, hpitch=2, spitch=6, at=(-0.02, 1.08), wa=-6, swing=5)]
add(drawn("land", [(3, P(_dip, at=(0.02, 0.84), wa=-22, swing=0, sqx=1.05, sqz=0.95)), (3, _rise[0]), (3, _rise[1])]))
_deep = dict(_dip, hz=0.46, hyaw=22, hpitch=24, spitch=18, kpitch=4, nfx=-0.50, ffx=0.46, nfz=0.205, nfa=46, nk=4)
add(drawn("land_hard", [(3, P(_deep, at=(0.08, 0.74), wa=-15, sqx=1.06, sqz=0.94)), (6, P(_deep, hz=0.475, at=(0.08, 0.73), wa=-16)),
                        (4, P(_deep, hz=0.54, hpitch=19, nfa=30, nfz=0.15, at=(0.04, 0.84), wa=-16, swing=-8)), (4, _rise[0]), (4, _rise[1])]))

# ================================================================== 1: charge. Down on one knee, cheek on the stock, and it fills up
KNEEL = dict(hz=0.532, hx=0.0, hyaw=36, syaw=18, hpitch=6, spitch=6, kpitch=9, kyaw=8, nfx=-0.36, nfz=0.236, nfa=62, nfy=-0.12, nk=-64, ffx=0.43, ffz=0.10, ffa=0, ffy=0.08, fk=42,
             nhy=-0.24, nel=215, fel=-80, at=(0.16, 1.06), wa=0)
HOLD = [P(KNEEL), P(KNEEL, hz=0.526, spitch=7.5, kpitch=10, at=(0.155, 1.048), wa=0.6)]
FULL = P(KNEEL, hz=0.522, hx=-0.02, hpitch=8, spitch=9, kpitch=12, at=(0.135, 1.045), wa=0.3)
add(drawn("charge", [
    (2, P(STAND, hz=0.80, hyaw=34, syaw=10, hpitch=4, spitch=8, nfx=-0.40, ffx=0.42, at=(0.02, 1.12), wa=5, swing=-14)),
    (3, P(KNEEL, hz=0.64, hpitch=9, spitch=9, nfx=-0.40, nfz=0.186, nfa=44, nk=-30, ffx=0.43, at=(0.11, 1.10), wa=3, swing=22)),
    (2, P(KNEEL, hz=0.545, hx=0.02, hpitch=10, spitch=10, kpitch=13, nfz=0.24, at=(0.165, 1.03), wa=-3, swing=-16)),
    (4, HOLD[0]), (4, HOLD[1]), (4, FULL)], events={"hit": 7}))

# ================================================================== 2: fire. Off the knee, leaning into a push that comes from the front
FIRE = dict(hz=0.70, hx=-0.10, hyaw=30, syaw=26, hpitch=-14, spitch=-2, kpitch=-5, kyaw=14, nfx=-0.50, nfz=0.10, nfa=0, nfy=-0.12, nk=200, ffx=0.60, ffz=0.10, ffa=0, ffy=0.08, fk=0,
            nhy=-0.18, nel=200, fel=-70, at=(-0.05, 1.13), wa=0)
SLIDE = [P(FIRE), P(FIRE, hz=0.688, hpitch=-15.5, spitch=0, at=(-0.075, 1.115), wa=0.6, swing=5), P(FIRE, hz=0.694, hpitch=-16.5, spitch=-3, kpitch=-8, at=(-0.09, 1.13), wa=1.2, swing=9)]
add(drawn("fire", [
    (2, P(FIRE, hz=0.66, hx=-0.04, hpitch=-8, spitch=-8, kpitch=-10, nfx=-0.44, nfz=0.12, nfa=12, ffx=0.52, ffz=0.13, ffa=-14, at=(-0.02, 1.10), wa=4, swing=34)),
    (2, P(FIRE, hz=0.70, hpitch=-19, spitch=-4, kpitch=-10, ffz=0.12, ffa=-10, at=(-0.13, 1.14), wa=2, swing=26)),
    (3, SLIDE[0]), (3, SLIDE[1]), (3, SLIDE[2]), (3, P(FIRE, hz=0.705, hx=-0.08, hpitch=-13, spitch=1, kpitch=-2, nfx=-0.49, ffx=0.57, at=(-0.055, 1.12), wa=-0.6, swing=-8)),
    (4, P(FIRE, hz=0.76, hx=-0.04, hpitch=-8, spitch=2, kpitch=0, nfx=-0.44, ffx=0.50, at=(-0.05, 1.13), wa=-5, swing=-12)),
    (4, P(STAND, hz=0.86, hpitch=-1, spitch=6, nfx=-0.38, ffx=0.40, at=(-0.02, 1.14), wa=-14, swing=6))], events={"hit": 0}))

# ================================================================== 3: from the air. Curled up behind it, and it kicks her up again
_curl = dict(_up, hz=0.98, hyaw=22, syaw=30, kyaw=10, hpitch=24, spitch=16, kpitch=28, nfx=-0.12, nfz=0.52, nfa=48, nfy=-0.10, ffx=0.12, ffz=0.46, ffa=30, ffy=0.08, nk=6, fk=14,
             nhy=-0.22, nel=170, fel=-60, nhx=0.06, nhz=-0.10, wa=-45, wz=0.06)
CURL = [P(_curl), P(_curl, hz=0.985, spitch=17.5, nfz=0.53, ffz=0.47, wa=-44)]
add(drawn("air_charge", [
    (2, P(_curl, hpitch=12, spitch=12, kpitch=12, nfx=-0.20, nfz=0.42, nfa=60, ffx=0.20, ffz=0.40, ffa=20, nhx=0.02, nhz=-0.22, wa=-22, swing=20)),
    (3, P(_curl, hpitch=20, spitch=14, kpitch=20, nfz=0.48, ffz=0.44, nhx=0.05, nhz=-0.14, wa=-38, swing=26)), (4, CURL[0]), (4, CURL[1])], events={"hit": 5}))
_kick = dict(_curl, hpitch=6, spitch=6, kpitch=12, nfx=0.00, nfz=0.60, nfa=44, ffx=0.26, ffz=0.56, ffa=18, nhx=0.02, nhz=-0.13)
add(drawn("air_fire", [
    (2, P(_kick, nhx=-0.02, nhz=-0.10, wa=-41, swing=-30)), (3, P(_kick, hpitch=2, spitch=4, kpitch=8, nfx=0.02, nfz=0.58, nfa=42, ffz=0.52, ffa=16, wa=-42, swing=-38)),
    (3, P(_kick, hpitch=7, kpitch=10, nfx=-0.02, nfz=0.54, ffx=0.24, ffz=0.48, wa=-43, swing=-28)),
    (3, P(_kick, hpitch=9, spitch=7, kpitch=11, nfx=-0.08, nfz=0.50, nfa=50, ffx=0.24, ffz=0.43, ffa=17, nhx=0.02, nhz=-0.15, wa=-40, swing=-18)),
    (5, P(_curl, hpitch=11, spitch=9, kpitch=10, nfx=-0.14, nfz=0.44, nfa=56, ffx=0.24, ffz=0.38, ffa=16, nhx=0.01, nhz=-0.20, wa=-33, swing=-8))], events={"hit": 0}))

# ================================================================== 4: cool down. It hangs from one hand and smokes; she blows at her hair
COOL = dict(hz=0.945, hx=-0.03, hyaw=40, syaw=0, hpitch=-3, spitch=-2, kpitch=-4, kyaw=14, nfx=-0.12, nfz=0.10, nfa=0, nfy=-0.10, nk=185, ffx=0.40, ffz=0.13, ffa=-16, ffy=0.06, fk=0,
            nhy=-0.24, nel=200, at=(0.16, 1.00), wa=-58, wz=0.0, grip=0.0, fhx=0.20, fhz=-0.44, fhy=0.12, fel=-60)
add(drawn("cool", [
    (4, P(COOL, hz=0.90, hpitch=2, spitch=6, kpitch=12, nfx=-0.26, ffx=0.40, ffa=-8, ffz=0.115, at=(0.10, 1.02), wa=-44, swing=8, fhx=0.24, fhz=-0.36)),
    (6, P(COOL, kpitch=10, swing=-6)), (5, P(COOL, hz=0.95, spitch=-6, kpitch=-13, at=(0.15, 1.01))), (5, P(COOL, hz=0.948, spitch=-5, kpitch=-9, at=(0.153, 1.008), wa=-59)),
    (28, P(COOL)), (5, P(COOL, hz=0.93, spitch=3, kpitch=6, ffa=-6, ffz=0.11, at=(0.06, 1.06), wa=-34, swing=5)),
    (5, P(STAND, hz=0.89, spitch=5, nfx=-0.34, ffx=0.40, at=(-0.02, 1.14), wa=-10, swing=-4))]))

# ================================================================== what she does with one hand free: it trails behind her
_trail = dict(floor=(1.17, 0.10, 170, 262), wy=0, wr=180, wz=-9)
add(shared("roll", D, _trail))
add(shared("slide", D, *[dict(wy=0, wr=0, way=w, swing=s) for w, s in ((-4, -26), (1, -18), (2, -8), (3.5, -4), (2.5, -6), (0, 16), (-3, 8))]))      # one hand is enough here
add(shared("low", D, *[dict(wy=0, wr=0, way=w, swing=s, short=u) for w, s, u in ((2, -9, 0.05), (0, -6, 0.095), (1, -3, 0.085), (-0.5, -5, 0.09))]))      # its battery just over the floor
add(shared("flip", D, wy=0, wr=180, wz=-9))
add(shared("mantle", D, dict(way=236, wy=0, wr=180, wz=-9), dict(way=228, wy=0, wr=180, wz=-9), _trail))
add(shared("heal", D, dict(way=-52, wy=0, wr=0)))
add(shared("hurt", D, _trail))
add(shared("death", D, dict(way=-30, wy=0, wr=0), dict(floor=(1.17, 0.26, 10, -70), wy=0, wr=0)))
