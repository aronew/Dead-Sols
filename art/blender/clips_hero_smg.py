"""The red SMG: light, quick, and it never stops. It points ahead of her in every move, so that she can fire in every one of them;
only her arm knows about it, her legs do what they always do. With the trigger down a dodge becomes a slide on both knees, the second
jump a somersault that fires on the way round, and whoever comes after her while she runs is shot at over her shoulder.

Whether the magazine is in is up to the game (art/weapons/plates.json, "turns").
"""
import math

from hero_smg import D
from moves import DEFAULT, _ball, _run, _up, READY, again, drawn, pose, shared, solve

CLIPS = {}
K = D["scale"]


def add(c):
    CLIPS[c.name] = c


def P(base=None, at=None, **k):
    """A pose of hers with the gun in one hand (`other`: the far one). at: where its grip is, in cells ahead of her and above the ground."""
    k = {"wy": 0, "grip": 0.0, "pick2": 1, "other": 0, "va": 0, "vy": 0, "vr": 0, **(base or {}), **k}
    at = at or k.pop("at", None)
    k.pop("at", None)
    p = {**{q: v for q, v in pose().items() if q != "wr" or q in k}, **k}
    p.setdefault("wr", 180 if math.cos(math.radians(p["wa"] - p.get("brot", 0))) < 0 else 0)      # its sight stays on top
    if at:
        h = "fh" if p["other"] else "nh"
        still = {**DEFAULT, **p, "brot": 0, "ox": 0, "oz": 0}
        for _ in range(14):
            g = solve(still, D)["weapon"].translation
            for q, d in ((h + "x", at[0] - g.x), (h + "z", at[1] - g.z)):
                still[q] += d / K
        p.update({h + "x": still[h + "x"], h + "z": still[h + "z"]})
        off = math.hypot(at[0] - g.x, at[1] - g.z)
        if off > 0.03:
            print(f"the grip at {at} is {off:.2f} out of her reach")
        while math.hypot(p[h + "x"], p[h + "z"]) > 0.62:
            p[h + "x"], p[h + "z"] = p[h + "x"] * 0.98, p[h + "z"] * 0.98
    return p


def legs(name, *over, ticks=None):
    """The katana's legs under another upper body."""
    c = again(name, *[{}], ticks=ticks)
    keep = lambda p: {k: v for k, v in p.items() if k not in ("wr", "wy", "wz", "grip", "pick", "pick2", "swing", "other")}
    return drawn(name, [(d, P(keep(c.pose(t)), **over[min(i, len(over) - 1)])) for i, (t, d) in enumerate(c.frames)], c.loop, c.events)


# ================================================================== standing: chest to us, the gun out at arm's length, a hand on her hip
STAND = dict(hz=0.955, hx=-0.02, hyaw=44, syaw=14, hpitch=-2, spitch=-4, kpitch=5, kyaw=22, kroll=-5, nfx=-0.29, nfy=-0.10, nfz=0.10, ffx=0.31, ffy=0.05, ffz=0.10, nk=190, fk=0,
             other=1, at=(0.80, 1.53), wa=0, fhy=0.10, fel=-90, nhx=-0.17, nhz=-0.405, nhy=-0.16, nel=172)
add(drawn("idle", [(60, P(STAND))], loop=True))
_set = P(STAND, at=(0.785, 1.535), wa=1.5, spitch=-5, kpitch=4)
add(drawn("shoot", [(2, P(STAND, at=(0.755, 1.55), wa=5, syaw=11, spitch=-7, kpitch=3, nhx=-0.18)), (3, _set), (2, P(STAND, at=(0.765, 1.54), wa=3, syaw=12, spitch=-6, kpitch=1, nhx=-0.175, nhz=-0.40)), (3, _set)], loop=True))

# ================================================================== running: her back to us, the arm straight out over her front foot
BACK = dict(fhx=-0.42, fhz=-0.22, fhy=0.14, fel=175)


def _stride(u):
    s, c, s2 = math.sin(math.tau * u), math.cos(math.tau * u), math.sin(2 * math.tau * u)
    r = _run(u)
    return P({**r, "hyaw": -40 + 5 * s, "hpitch": 17, "spitch": 13 + 2 * s2, "syaw": -20 - 5 * s, "kpitch": 7 + 2 * s2, "kyaw": 4, "fhx": -0.42 + 0.03 * c, "fhz": -0.22 + 0.05 * s, "fhy": 0.14, "fel": 175},
             at=(0.945 + 0.008 * c, 1.45 + 0.25 * (r["hz"] - 0.89)), nhy=-0.03, nel=-100, wa=0.8 * s2)


add(drawn("run", [(2, _stride(i / 15)) for i in range(15)], loop=True))


def _behind(u):
    """The same legs, but her chest to us, and the gun looks back."""
    s, c, s2 = math.sin(math.tau * u), math.cos(math.tau * u), math.sin(2 * math.tau * u)
    r = _run(u)
    return P({**r, "hyaw": 26 + 6 * s, "hpitch": 12, "spitch": 8 + 2 * s2, "syaw": 22 + 4 * s, "kpitch": 2 + 2 * s2, "kyaw": 24, "fhx": 0.38 + 0.03 * c, "fhz": -0.10 + 0.05 * s, "fhy": 0.04, "fel": -100},
             at=(-0.62 + 0.008 * c, 1.49 + 0.25 * (r["hz"] - 0.89)), nhy=-0.10, nel=-90, wa=180 + 0.8 * s2, wr=180)


add(drawn("run_back", [(2, _behind(i / 15)) for i in range(15)], loop=True))
_lean = dict(nhy=-0.04, nel=-100, wa=0)
add(legs("run_start", dict(_lean, hz=0.78, hyaw=-6, syaw=-10, hpitch=16, spitch=12, at=(0.80, 1.36), wa=2, fhx=0.34, fhz=-0.20, fhy=0.08, fel=-110),
         dict(_lean, hz=0.82, hyaw=-26, syaw=-16, hpitch=18, spitch=13, at=(0.90, 1.38), wa=1, fhx=-0.06, fhz=-0.44, fhy=0.16, fel=-150),
         dict(_lean, **BACK, hyaw=-36, syaw=-18, hpitch=18, spitch=13, at=(0.94, 1.43))))
add(legs("run_stop", dict(_lean, hyaw=-30, syaw=-16, hpitch=-8, spitch=4, at=(0.68, 1.42), wa=3, fhx=-0.34, fhz=-0.10, fhy=0.18, fel=170),
         dict(_lean, hyaw=-18, syaw=-12, hpitch=-6, spitch=3, at=(0.66, 1.42), wa=2, fhx=-0.24, fhz=-0.26, fhy=0.18, fel=-170),
         {**_lean, **dict(hz=0.84, hyaw=14, syaw=6, hpitch=-3, spitch=0, kyaw=16, nfx=-0.30, ffx=0.34, other=1, at=(0.62, 1.42), wa=4, fhy=0.04, fel=-100, nhx=0.24, nhz=-0.16, nhy=-0.16)},
         dict(STAND, hz=0.90, hyaw=36, nfx=-0.30, ffx=0.33, at=(0.76, 1.49), wa=2, nhx=-0.06, nhz=-0.40)))
add(legs("turn", dict(hyaw=34, syaw=22, hpitch=4, spitch=4, kyaw=24, at=(-0.52, 1.30), nhy=-0.12, nel=-90, wa=184, wr=180, fhx=0.34, fhz=-0.24, fhy=0.06, fel=-110),
         dict(hyaw=10, syaw=6, hpitch=10, spitch=8, kyaw=14, nhx=0.16, nhz=0.12, nhy=-0.24, nel=-60, wa=96, fhx=0.02, fhz=-0.44, fhy=0.16, fel=-140),
         dict(_lean, hyaw=-26, syaw=-14, hpitch=16, spitch=12, at=(0.84, 1.36), wa=8, fhx=-0.36, fhz=-0.28, fhy=0.16, fel=175), ticks=(3, 3, 3)))

# ================================================================== in the air: the gun stays where it is, everything else floats
_air = dict(hyaw=-30, syaw=-20, kyaw=6, nhx=0.60, nhz=0.0, nhy=-0.02, nel=-100, wa=0, fhy=0.20)
add(legs("jump", dict(_air, hpitch=6, spitch=6, fhx=-0.34, fhz=-0.34, fel=-160), dict(_air, hpitch=4, spitch=4, fhx=-0.42, fhz=-0.22, fel=-165),
         dict(_air, hpitch=4, spitch=4, fhx=-0.44, fhz=-0.14, fel=-170), dict(_air, hpitch=5, spitch=5, fhx=-0.44, fhz=-0.04, fel=-175)))
add(legs("apex", dict(_air, hpitch=7, spitch=7, fhx=-0.42, fhz=0.08, fel=180), dict(_air, hpitch=8, spitch=8, nhz=0.01, fhx=-0.38, fhz=0.18, fel=175),
         dict(_air, hpitch=8, spitch=8, nhz=0.015, fhx=-0.34, fhz=0.26, fel=170)))
_drop = dict(_air, hpitch=7, spitch=7, nhz=0.02)
_f = again("fall", {})
_over = [dict(_drop, fhx=-0.30, fhz=0.31, fel=165), dict(_drop, fhx=-0.27, fhz=0.35, fel=160), dict(_drop, fhx=-0.25, fhz=0.37, fel=160), dict(_drop, fhx=-0.27, fhz=0.35, fel=160)]
_air_legs = lambda c, i: {k: v for k, v in c.pose(c.frames[i][0]).items() if k in ("hz", "hx", "kpitch", "nfx", "nfz", "nfa", "nfy", "ffx", "ffz", "ffa", "ffy", "nk", "fk")}
add(drawn("fall", [(d, P(_air_legs(_f, 1 if i == 3 else i), **_over[i])) for i, (t, d) in enumerate(_f.frames)], _f.loop, _f.events))

# ================================================================== hanging in the air on her own fire (the drink Hang Time): her legs tread it, her arm goes down ahead of her
def _hang(down):
    """down: so many degrees the gun points below level. Her body is that of the end of a jump and the beginning of a fall (art/weapons/hang.py)."""
    turn, out = math.radians(down), []
    for c, i, over in ((again("apex", {}), 2, dict(_air, hpitch=8, spitch=8, fhx=-0.34, fhz=0.26, fel=170)), (_f, 0, _over[0]), (_f, 1, _over[1])):
        p = P(_air_legs(c, i), **over)
        s = solve({**DEFAULT, **p}, D)
        arm, grip = s["uarmN"].translation, s["weapon"].translation
        far = math.hypot(grip.x - arm.x, grip.z - arm.z)
        aim = dict(wa=-down, kpitch=p["kpitch"] + 0.22 * down, at=(arm.x + far * math.cos(turn), arm.z - far * math.sin(turn)))
        out.append((7, P(_air_legs(c, i), **{**over, **aim})))
    return out + out[1:2]                                                         # and back again


add(drawn("hang_far", _hang(19), loop=True))
add(drawn("hang", _hang(39), loop=True))
add(drawn("hang_near", _hang(59), loop=True))

_dip = dict(hz=0.60, hyaw=-14, syaw=-12, hpitch=18, spitch=14, kpitch=5, kyaw=8, nfx=-0.36, nfy=-0.12, nfz=0.152, nfa=22, ffx=0.42, ffy=0.08, ffz=0.10, nk=0, fk=0,
            at=(0.80, 1.02), nhy=-0.06, nel=-100, wa=0, fhx=-0.20, fhz=-0.44, fhy=0.18, fel=-160)
_mid = P(_dip, hz=0.72, hyaw=6, syaw=2, hpitch=11, spitch=9, nfx=-0.33, nfz=0.11, nfa=8, at=(0.78, 1.22), fhx=0.14, fhz=-0.34, fhy=0.12, fel=-130)
_last = P(STAND, hz=0.85, hyaw=34, syaw=10, hpitch=3, spitch=2, nfx=-0.31, ffx=0.35, at=(0.78, 1.42), wa=0, nhx=-0.04, nhz=-0.42)
add(drawn("land", [(3, P(_dip, sqx=1.05, sqz=0.95)), (3, _mid), (3, _last)]))
_deep = dict(_dip, hz=0.45, hyaw=-20, syaw=-14, hpitch=30, spitch=20, kpitch=2, nfx=-0.46, nfz=0.205, nfa=46, ffx=0.42, at=(0.84, 0.86), fhx=-0.10, fhz=-0.50)
add(drawn("land_hard", [(3, P(_deep, sqx=1.06, sqz=0.94)), (6, P(_deep, hz=0.465, at=(0.835, 0.88))), (4, P(_deep, hz=0.54, hpitch=23, spitch=17, nfx=-0.42, nfz=0.178, nfa=34, at=(0.82, 0.98), fhx=-0.16)), (4, _mid), (4, _last)]))

# ================================================================== 1: the slide. Down on both knees, leaning back, and it goes on firing
KNEES = dict(hz=0.395, hx=-0.10, hyaw=30, syaw=20, hpitch=-26, spitch=-12, sroll=10, kpitch=1, kyaw=16, nfx=-0.20, nfy=-0.13, nfz=0.115, nfa=168, nk=-4, ffx=-0.06, ffy=0.13, ffz=0.115, ffa=168, fk=2,
             other=1, at=(0.56, 1.01), wa=0, fhy=0.08, fel=-80, nhx=-0.36, nhz=-0.48, nhy=-0.14, nel=150)
add(drawn("slide", [
    (2, P(hz=0.62, hyaw=4, syaw=4, hpitch=6, spitch=8, kpitch=4, kyaw=12, nfx=-0.30, nfy=-0.12, nfz=0.195, nfa=42, nk=-20, ffx=0.36, ffy=0.10, ffz=0.14, ffa=-10, fk=10, other=1, at=(0.72, 1.12), wa=0, fhy=0.06, fel=-90, nhx=0.20, nhz=-0.34, nhy=-0.2, nel=-140)),
    (3, P(KNEES, hz=0.44, hpitch=-14, spitch=-6, nfz=0.13, nfa=140, ffz=0.14, ffa=130, at=(0.60, 1.04), nhx=-0.20, nhz=-0.52, sqx=1.04, sqz=0.97)),
    (4, P(KNEES)), (4, P(KNEES, hz=0.39, hpitch=-29, spitch=-13, kpitch=-1, at=(0.53, 1.005), wa=2, nhx=-0.38, nhz=-0.47)), (4, P(KNEES, hpitch=-27, kpitch=2, at=(0.55, 1.01), wa=0.5, nhx=-0.35, nhz=-0.49)),
    (3, P(hz=0.53, hx=-0.02, hyaw=16, syaw=12, hpitch=2, spitch=6, kpitch=4, kyaw=14, nfx=-0.36, nfy=-0.13, nfz=0.236, nfa=62, nk=-60, ffx=0.36, ffy=0.10, ffz=0.10, ffa=0, fk=36, other=1, at=(0.70, 1.12), wa=0, fhy=0.06, fel=-90, nhx=-0.20, nhz=-0.46, nhy=-0.18, nel=170)),
    (4, P(hz=0.70, hyaw=-14, syaw=-6, hpitch=18, spitch=14, kpitch=6, kyaw=8, nfx=-0.50, nfy=-0.10, nfz=0.205, nfa=46, nk=0, ffx=0.30, ffy=0.08, ffz=0.10, ffa=0, at=(0.86, 1.22), wa=0, nhy=-0.05, nel=-100, fhx=0.10, fhz=-0.40, fhy=0.14, fel=-140))]))
add(shared("low", D, *[dict(wy=0, wr=0, pick2=1, way=w) for w in (0.5, 0, 1, -0.5)]))              # under an edge, her back nearly flat: the body of the others

# ================================================================== 2: the somersault. Her body goes round, the gun does not
_tuck = dict(_ball, hz=0.92, hyaw=-52, syaw=-14, hpitch=20, spitch=22, kpitch=20, kyaw=-20, nfx=0.16, nfz=0.54, nfa=46, ffx=0.05, ffz=0.46, ffa=58, nk=34, fk=30, bpz=0.10, fhx=-0.24, fhz=-0.36, fhy=0.14, fel=-150)
_tuck = {k: v for k, v in _tuck.items() if k not in ("wa", "wy", "wr", "nhx", "nhz")}


def _round(turn, aim, side=-0.26, **k):
    """turn: how far she has gone round, aim: where the gun points in the world. Her arm goes past everything on our side of her."""
    a = math.radians(aim + turn)
    return P({**_tuck, **k}, nhx=math.cos(a) * 0.55, nhz=math.sin(a) * 0.55, nhy=side, nel=math.degrees(a) - 100, wa=math.degrees(a), wr=0, wz=0.12, brot=turn)


add(drawn("flip_fire", [
    (2, _round(16, -10, -0.06, hpitch=12, spitch=12, kpitch=8, nfx=0.22, nfz=0.52, nfa=50, ffx=-0.10, ffz=0.26, ffa=66)),
    (3, _round(58, -22, kpitch=-6)), (3, _round(104, -32, hpitch=14, kpitch=-8)), (3, _round(150, -37, hpitch=10, spitch=16, kpitch=4)), (3, _round(192, -38, hpitch=10, spitch=14, kpitch=2)), (3, _round(236, -36, hpitch=12, spitch=14, kpitch=6)), (3, _round(280, -28)),
    (3, _round(322, -16, -0.20, hpitch=14, spitch=16, kpitch=10, nfz=0.52, ffx=-0.06, ffz=0.40)), (3, _round(348, -6, -0.08, hpitch=9, spitch=10, kpitch=5, nfx=0.12, nfz=0.50, nfa=40, ffx=-0.18, ffz=0.34, ffa=62, fhx=-0.36, fhz=0.06))]))

# ================================================================== 4: the reload. The gun goes up beside her chin, the other hand does the work
UP = dict(STAND, hz=0.965, hyaw=26, syaw=0, hpitch=0, spitch=2, kpitch=8, kyaw=24, kroll=-7, nfx=-0.24, ffx=0.27, other=0, nhy=-0.30, nel=-84, fhy=0.02, fel=-110)
SPARE = dict(pick2=2)
add(drawn("reload", [
    (3, P(UP, at=(0.47, 1.50), wa=10, hyaw=34, fhx=0.44, fhz=-0.06, kpitch=6)),
    (3, P(UP, at=(0.33, 1.63), wa=44, spitch=-3, kpitch=3, fhx=0.20, fhz=-0.38)),
    (6, P(UP, at=(0.38, 1.57), wa=22, fhx=0.06, fhz=-0.47, fhy=0.06, fel=-130)),
    (3, P({**UP, **SPARE}, at=(0.38, 1.58), wa=22, va=-14, fhx=0.20, fhz=-0.46)),
    (13, P({**UP, **SPARE}, at=(0.39, 1.59), wa=23, va=-4, fhx=0.34, fhz=-0.32)),
    (3, P({**UP, **SPARE}, at=(0.38, 1.57), wa=19, va=10, fhx=0.21, fhz=-0.21, kpitch=7)),
    (4, P(UP, at=(0.36, 1.65), wa=32, spitch=0, kpitch=4, fhx=0.175, fhz=-0.15, fhy=-0.02)),
    (6, P(UP, at=(0.39, 1.57), wa=18, fhx=0.24, fhz=0.13, fhy=0.04, fel=-60)),
    (5, P(UP, at=(0.48, 1.53), wa=8, hyaw=36, syaw=6, spitch=-1, kpitch=6, fhx=0.40, fhz=-0.06, fhy=0.06)),
    (5, P(STAND, at=(0.70, 1.53), wa=3, nhx=0.02, nhz=-0.36, nhy=-0.2))], events={"out": 3, "in": 31, "bolt": 35}))

# ================================================================== what is the same with every weapon
_trail = dict(wy=0, wr=180, wz=-0.05, pick2=1)
add(shared("roll", D, dict(_trail, way=196)))
add(shared("flip", D, dict(_trail, way=188)))
add(shared("mantle", D, dict(_trail, way=236), dict(_trail, way=214), dict(_trail, way=196)))
add(shared("heal", D, dict(way=-62, wy=0, wr=0, pick2=1)))
add(shared("hurt", D, dict(_trail, way=172), dict(_trail, way=186)))
add(shared("death", D, dict(_trail, way=172), dict(_trail, way=196), dict(way=-40, wy=0, wr=0, pick2=1)))
