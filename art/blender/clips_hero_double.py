"""The double-barrel: two shots, then two new shells. She wears it on her shoulder like something that is hers, and every shot throws
her about: on the ground she lands on her heels, in the air it lifts her. After loading she goes on with her sword.
"""
import math

from mathutils import Vector

from hero_double import D
from moves import DEFAULT, _run, _up, again, drawn, pose, shared, solve

CLIPS = {}
K = D["scale"]


def add(c):
    CLIPS[c.name] = c


def P(base=None, **k):
    """A pose of hers with the gun in one hand (`other`: the far one). at: where its grip is, to: where her other fist is, in cells
    ahead of her and above the ground."""
    k = {"wy": 0, "grip": 0.0, "pick": 1, "pick2": 1, "other": 0, "va": 0, "vy": 0, "vr": 0, **(base or {}), **k}
    at, to = k.pop("at", None), k.pop("to", None)
    p = {**{q: v for q, v in pose().items() if q != "wr" or q in k}, **k}
    p.setdefault("wr", 180 if math.cos(math.radians(p["wa"] - p.get("brot", 0))) < -0.05 else 0)      # its hammer stays on top
    gun, free = ("fh", "nh") if p["other"] else ("nh", "fh")
    still = {**DEFAULT, **p, "brot": 0, "ox": 0, "oz": 0}
    for h, goal in ((gun, at), (free, to)):
        if not goal:
            continue
        for _ in range(14):
            T = solve(still, D)
            now = T["weapon"].translation if h == gun else T["handN" if h == "nh" else "handF"] @ Vector((0, D["hand"] * 0.6, 0))
            for q, d in ((h + "x", goal[0] - now.x), (h + "z", goal[1] - now.z)):
                still[q] += d / K
        off = math.hypot(goal[0] - now.x, goal[1] - now.z)
        if off > 0.04:
            print(f"{h} at {goal} is {off:.2f} out of her reach")
        p.update({h + "x": still[h + "x"], h + "z": still[h + "z"]})
        while math.hypot(p[h + "x"], p[h + "z"]) > 0.62:
            p[h + "x"], p[h + "z"] = p[h + "x"] * 0.98, p[h + "z"] * 0.98
    return p


def legs(name, *over, ticks=None):
    """The katana's legs under another upper body."""
    c = again(name, *[{}], ticks=ticks)
    keep = lambda p: {k: v for k, v in p.items() if k not in ("wr", "wy", "wz", "grip", "pick", "pick2", "swing", "other")}
    return drawn(name, [(d, P(keep(c.pose(t)), **over[min(i, len(over) - 1)])) for i, (t, d) in enumerate(c.frames)], c.loop, c.events)


# ================================================================== standing: chest to us, the gun on her shoulder, two shells ready
STAND = dict(hz=0.955, hx=-0.02, hyaw=46, syaw=6, hpitch=-3, spitch=-3, kpitch=2, kyaw=14, kroll=-3, nfx=-0.32, nfy=-0.10, nfz=0.10, ffx=0.35, ffy=0.05, ffz=0.10, nk=190, fk=0,
             at=(-0.40, 1.73), wa=146, wy=24, nhy=-0.12, nel=-95, to=(0.38, 1.80), fhy=0.02, fel=-85, va=3, pick2=2)
add(drawn("idle", [(60, P(STAND))], loop=True))
_last = P(STAND, hz=0.875, hyaw=38, hpitch=4, spitch=2, nfx=-0.33, ffx=0.37, at=(-0.42, 1.50), wa=152, wy=12, to=(0.36, 1.40), fel=-95, pick2=1)

# ================================================================== running: her back to us, the gun trails in the far hand, the near fist pumps
def _stride(u):
    s, c, s2 = math.sin(math.tau * u), math.cos(math.tau * u), math.sin(2 * math.tau * u)
    r = _run(u)
    up = 0.25 * (r["hz"] - 0.89)
    return P({**r, "hyaw": -38 + 5 * s, "hpitch": 17, "spitch": 13 + 2 * s2, "syaw": -10 - 6 * s, "kpitch": 4 + 2 * s2, "kyaw": 6},
             other=1, at=(-0.55 - 0.04 * c, 1.21 + 0.04 * s + up), wa=197 - 4 * s, fhy=0.18, fel=172, to=(0.62 + 0.04 * c, 1.35 + 0.05 * s + up), nhy=-0.12, nel=-92)


add(drawn("run", [(2, _stride(i / 15)) for i in range(15)], loop=True))
_back = dict(other=1, fhy=0.18, fel=172, nhy=-0.14, nel=-95)
add(legs("run_start", dict(_back, hz=0.78, hyaw=0, syaw=-6, hpitch=16, spitch=12, at=(-0.34, 0.98), wa=212, to=(0.30, 1.02)),
         dict(_back, hz=0.82, hyaw=-20, syaw=-10, hpitch=18, spitch=13, at=(-0.46, 1.08), wa=204, to=(0.48, 1.20)),
         dict(_back, hyaw=-34, syaw=-12, hpitch=18, spitch=13, at=(-0.54, 1.17), wa=198, to=(0.60, 1.32))))
add(legs("run_stop", dict(_back, hyaw=-26, syaw=-10, hpitch=-8, spitch=4, at=(-0.50, 1.24), wa=186, to=(0.46, 1.34)),
         dict(_back, hyaw=-12, syaw=-6, hpitch=-6, spitch=3, at=(-0.40, 1.08), wa=206, to=(0.36, 1.18)),
         dict(hz=0.84, hyaw=16, syaw=2, hpitch=-3, spitch=0, kyaw=16, nfx=-0.30, ffx=0.34, at=(-0.40, 1.16), wa=186, nhy=-0.14, nel=170, to=(0.26, 1.12), fhy=0.06, fel=-110),
         _last))
add(legs("turn", dict(hyaw=34, syaw=16, hpitch=4, spitch=4, kyaw=24, at=(-0.50, 1.10), wa=196, nhy=-0.14, nel=175, to=(0.34, 1.18), fhy=0.06, fel=-110),
         dict(hyaw=8, syaw=4, hpitch=10, spitch=8, kyaw=14, at=(-0.16, 0.86), wa=246, nhy=-0.16, nel=170, to=(0.26, 1.10), fhy=0.10, fel=-120),
         dict(_back, hyaw=-24, syaw=-10, hpitch=16, spitch=12, at=(-0.46, 1.06), wa=206, to=(0.46, 1.22)), ticks=(3, 3, 3)))

# ================================================================== in the air: up with the gun behind her, down with it aimed at the ground
_air = dict(kyaw=14, nhy=-0.34, nel=175, fhy=0.12, fel=-80, wz=0.3)
add(legs("jump", dict(_air, hyaw=2, syaw=4, hpitch=6, spitch=6, nhx=-0.28, nhz=-0.42, wa=226, fhx=0.26, fhz=0.02),
         dict(_air, hyaw=8, syaw=6, hpitch=4, spitch=4, nhx=-0.31, nhz=-0.40, wa=224, fhx=0.35, fhz=0.10),
         dict(_air, hyaw=14, syaw=8, hpitch=4, spitch=4, nhx=-0.31, nhz=-0.39, wa=227, fhx=0.38, fhz=0.19),
         dict(_air, hyaw=18, syaw=8, hpitch=5, spitch=5, nhx=-0.28, nhz=-0.42, wa=232, fhx=0.37, fhz=0.28)))
add(legs("apex", dict(_air, hyaw=20, syaw=8, hpitch=7, spitch=7, nhx=-0.10, nhz=-0.50, wa=254, fhx=0.31, fhz=0.39),
         dict(_air, hyaw=18, syaw=6, hpitch=8, spitch=8, nhx=0.12, nhz=-0.49, wa=-78, wr=0, nel=-160, fhx=0.14, fhz=0.50, fel=-50),
         dict(_air, hyaw=14, syaw=4, hpitch=8, spitch=8, nhx=0.27, nhz=-0.42, wa=-62, wr=0, nel=-140, fhx=-0.10, fhz=0.44, fel=-20)))
_f = again("fall", {})
_drop = dict(_air, hyaw=10, syaw=2, hpitch=7, spitch=7, wr=0, nel=-130, fel=10)
_over = [dict(_drop, nhx=0.33, nhz=-0.37, wa=-57, fhx=-0.20, fhz=0.41), dict(_drop, nhx=0.35, nhz=-0.35, wa=-55, fhx=-0.25, fhz=0.38),
         dict(_drop, nhx=0.36, nhz=-0.34, wa=-54, fhx=-0.28, fhz=0.36), dict(_drop, nhx=0.35, nhz=-0.35, wa=-55, fhx=-0.24, fhz=0.39)]
_air_legs = lambda c, i: {k: v for k, v in c.pose(c.frames[i][0]).items() if k in ("hz", "hx", "kpitch", "nfx", "nfz", "nfa", "nfy", "ffx", "ffz", "ffa", "ffy", "nk", "fk")}
add(drawn("fall", [(d, P(_air_legs(_f, 1 if i == 3 else i), **_over[i])) for i, (t, d) in enumerate(_f.frames)], _f.loop, _f.events))

_dip = dict(hz=0.60, hyaw=8, syaw=4, hpitch=18, spitch=14, kpitch=5, kyaw=12, nfx=-0.36, nfy=-0.12, nfz=0.152, nfa=22, ffx=0.42, ffy=0.08, ffz=0.10, nk=0, fk=0,
            at=(-0.38, 0.72), wa=206, nhy=-0.16, nel=172, to=(0.44, 0.82), fhy=0.10, fel=-110)
_mid = P(_dip, hz=0.72, hyaw=22, syaw=6, hpitch=11, spitch=9, nfx=-0.33, nfz=0.11, nfa=8, at=(-0.44, 1.10), wa=172, to=(0.40, 1.10))
add(drawn("land", [(3, P(_dip, sqx=1.05, sqz=0.95)), (3, _mid), (3, _last)]))
_deep = dict(_dip, hz=0.45, hyaw=4, syaw=2, hpitch=30, spitch=20, kpitch=2, nfx=-0.46, nfz=0.205, nfa=46, ffx=0.42, at=(-0.46, 0.66), wa=200, to=(0.42, 0.50))
add(drawn("land_hard", [(3, P(_deep, sqx=1.06, sqz=0.94)), (6, P(_deep, hz=0.465, at=(-0.46, 0.69))), (4, P(_deep, hz=0.54, hpitch=23, spitch=17, nfx=-0.42, nfz=0.178, nfa=34, at=(-0.44, 0.80), wa=192, to=(0.42, 0.66))), (4, _mid), (4, _last)]))

# ================================================================== 1: point blank. Out at arm's length, and it throws her on her heels
FIRE = dict(hz=0.90, hx=-0.17, hyaw=42, syaw=16, hpitch=-13, spitch=-13, kpitch=12, kyaw=10, nfx=-0.62, nfy=-0.10, nfz=0.10, nk=190, ffx=0.68, ffy=0.06, ffz=0.135, ffa=-38, fk=4,
            other=1, at=(0.47, 1.42), wa=0, fhy=0.08, fel=-90, to=(-0.90, 1.02), nhy=-0.08, nel=165)
_ready = P(FIRE, hz=0.87, hx=-0.06, hyaw=40, syaw=12, hpitch=-3, spitch=-2, kpitch=4, kyaw=12, nfx=-0.50, ffx=0.48, ffz=0.10, ffa=0, at=(0.52, 1.24), wa=-12, to=(-0.46, 1.08))
add(drawn("blast", [
    (3, P(hz=0.885, hx=-0.03, hyaw=36, syaw=-4, hpitch=2, spitch=0, kpitch=4, kyaw=12, nfx=-0.34, nfy=-0.10, ffx=0.36, ffy=0.05, nk=190, fk=0, other=1, at=(0.44, 1.38), wa=64, fhy=0.0, fel=-100, to=(0.10, 1.26), nhy=-0.24, nel=-130)),
    (2, P(FIRE, hz=0.84, hx=0.07, hyaw=30, syaw=28, hpitch=11, spitch=8, kpitch=2, nfx=-0.54, nfz=0.152, nfa=22, nk=0, ffx=0.44, ffz=0.10, ffa=0, at=(0.86, 1.43), wa=3, to=(-0.40, 1.10))),
    (3, P(FIRE)),
    (3, P(FIRE, hz=0.88, hx=-0.23, hpitch=-17, spitch=-17, kpitch=8, ffx=0.66, ffz=0.25, ffa=-46, at=(0.26, 1.72), wa=48, to=(-0.94, 1.10))),
    (6, P(FIRE, hz=0.865, hx=-0.17, hpitch=-11, spitch=-9, kpitch=8, ffx=0.62, ffz=0.125, ffa=-24, at=(0.36, 1.50), wa=22, to=(-0.78, 1.02))),
    (8, _ready), (7, _last)], events={"hit": 5, "next": 17}))

# ---- the second one from the hip, the other way round, and it flies up over her head
add(drawn("blast2", [
    (3, P(hz=0.76, hx=-0.08, hyaw=0, syaw=-18, hpitch=8, spitch=8, kpitch=4, kyaw=10, nfx=-0.44, nfy=-0.11, nfz=0.142, nfa=18, ffx=0.42, ffy=0.08, at=(-0.02, 1.02), wa=8, nhy=-0.22, nel=175, to=(0.36, 1.10), fhy=0.08, fel=-110)),
    (3, P(hz=0.69, hx=0.06, hyaw=-34, syaw=-18, hpitch=14, spitch=10, kpitch=2, kyaw=6, nfx=-0.62, nfy=-0.11, nfz=0.178, nfa=34, ffx=0.52, ffy=0.08, at=(0.66, 1.08), wa=1, nhy=-0.12, nel=-100, to=(-0.62, 1.16), fhy=0.16, fel=172)),
    (3, P(hz=0.78, hx=-0.12, hyaw=-18, syaw=-26, hpitch=-8, spitch=-8, kpitch=12, kyaw=8, nfx=-0.58, nfy=-0.11, nfz=0.105, nfa=4, ffx=0.52, ffy=0.08, ffz=0.18, ffa=-28, at=(0.24, 1.86), wa=78, nhy=-0.16, nel=-80, to=(-0.62, 1.24), fhy=0.16, fel=172)),
    (6, P(hz=0.86, hx=-0.10, hyaw=12, syaw=-6, hpitch=-6, spitch=-5, kpitch=8, kyaw=12, nfx=-0.44, nfy=-0.11, ffx=0.44, ffy=0.06, nk=190, at=(-0.42, 1.84), wa=126, nhy=-0.16, nel=-110, to=(0.10, 1.12), fhy=0.12, fel=-130)),
    (8, _last)], events={"hit": 3, "next": 12}))

# ================================================================== 2: straight down between her feet, and up she goes
SQUAT = dict(hz=0.99, hx=0.0, hyaw=86, syaw=2, hpitch=6, spitch=24, kpitch=8, kyaw=82, nfx=-0.21, nfy=-0.12, nfz=0.53, nfa=60, nk=182, ffx=0.21, ffy=-0.12, ffz=0.53, ffa=60, fk=-2)
add(drawn("lift", [
    (2, P(SQUAT, hz=0.94, hyaw=60, hpitch=6, spitch=16, kyaw=44, nfx=-0.24, nfy=-0.10, nfz=0.38, nfa=44, ffx=0.27, ffy=-0.04, ffz=0.42, ffa=40, at=(-0.10, 1.06), wa=-84, wr=0, nhy=-0.24, nel=175, to=(0.56, 1.64), fhy=0.06, fel=-70)),
    (3, P(SQUAT, at=(-0.18, 0.86), wa=-90, wr=0, nhy=-0.24, nel=178, to=(0.74, 1.92), fhy=0.02, fel=-60)),
    (4, P(SQUAT, hz=1.02, hyaw=66, hpitch=0, spitch=6, kpitch=4, kyaw=48, nfx=-0.20, nfy=-0.10, nfz=0.38, nfa=64, ffx=0.22, ffy=-0.06, ffz=0.52, ffa=50, at=(0.08, 1.20), wa=-46, wr=0, nhy=-0.26, nel=-150, to=(0.66, 2.02), fhy=0.02, fel=-50)),
    (5, P(SQUAT, hz=0.985, hyaw=42, hpitch=4, spitch=2, kpitch=4, kyaw=20, nfx=-0.20, nfz=0.24, nfa=62, nk=196, ffx=0.18, ffy=0.0, ffz=0.42, ffa=40, fk=6, at=(0.02, 1.06), wa=-66, wr=0, nhy=-0.24, nel=172, to=(0.48, 2.06), fhy=0.04, fel=-50))], events={"hit": 2}))

# ================================================================== 3: open it. The old shells fly over her shoulder, new ones out of her sash
_work = dict(hz=0.95, hx=0.02, hyaw=34, syaw=0, hpitch=1, spitch=3, kpitch=14, kyaw=14, kroll=-4, nfx=-0.30, nfy=-0.10, nfz=0.10, nk=190, ffx=0.33, ffy=0.05, ffz=0.10, fk=0, nhy=-0.26, nel=-150, fhy=0.0, fel=-110)
add(drawn("open", [
    (3, P(STAND, hz=0.945, hyaw=34, at=(-0.40, 1.64), wa=116, wy=0, to=(0.36, 1.24), pick2=1)),
    (9, P(hz=0.94, hx=0.03, hyaw=30, syaw=4, hpitch=4, spitch=0, kpitch=-1, kyaw=12, nfx=-0.42, nfy=-0.10, nfz=0.142, nfa=18, nk=10, ffx=0.42, ffy=0.06, ffz=0.115, ffa=-14, fk=0,
          at=(-0.37, 1.76), wa=212, wr=180, nhy=-0.14, nel=-85, to=(0.50, 1.08), fhy=0.06, fel=-120)),
    (4, P(_work, at=(0.10, 1.20), wa=12, to=(0.16, 1.10))),
    (5, P(_work, at=(0.11, 1.18), wa=10, to=(0.30, 1.44), pick2=2, va=-24, kpitch=12)),
    (4, P(_work, at=(0.10, 1.17), wa=7, to=(0.40, 1.42), kpitch=13)),
    (3, P(_work, at=(0.16, 1.38), wa=58, spitch=-2, kpitch=4, to=(0.40, 1.16))),
    (5, P(_work, at=(0.14, 1.34), wa=36, spitch=0, kpitch=5, to=(0.36, 1.18))),
    (6, _last)], events={"out": 4, "in": 23, "shut": 25}))

# ================================================================== 4: on with the sword. Over the near shoulder comes whichever she carries
def carried(name, which, way=-25, down=-14):
    """way: where it points as it lies on her shoulder. A heavy one points behind her."""
    k, back = dict(pick2=which, other=1), 180 if math.cos(math.radians(way)) < 0 else 0
    return drawn(name, [
        (4, P(k, hz=0.90, hx=0.0, hyaw=40, syaw=2, hpitch=2, spitch=2, kpitch=2, kyaw=12, nfx=-0.40, nfy=-0.10, ffx=0.42, ffy=0.05, nk=190, fk=0, at=(0.46, 1.08), wa=-34, fhy=0.06, fel=-120,
              to=(-0.34, 1.74), nhy=-0.10, nel=-160, va=-64, vz=-9)),
        (3, P(k, hz=0.95, hx=0.0, hyaw=44, syaw=6, hpitch=-4, spitch=-4, kpitch=4, kyaw=12, nfx=-0.44, nfy=-0.10, ffx=0.46, ffy=0.05, nk=190, fk=0, at=(0.54, 1.10), wa=-42, fhy=0.06, fel=-120,
              to=(-0.24, 2.04), nhy=-0.12, nel=-170, va=118, vr=180, vz=0)),
        (12, P(k, hz=0.88, hx=0.0, hyaw=48, syaw=6, hpitch=-2, spitch=-2, kpitch=3, kyaw=8, nfx=-0.64, nfy=-0.10, ffx=0.64, ffy=0.05, nk=190, fk=0, at=(0.60, 1.00), wa=-49, fhy=0.06, fel=-120,
               to=(-0.33, 1.80), nhy=-0.16, nel=-168, va=way, vr=back, vz=0.35)),
        (5, P(k, hz=0.86, hx=0.02, hyaw=6, syaw=-2, hpitch=6, spitch=6, kpitch=3, kyaw=8, nfx=-0.40, nfy=-0.11, ffx=0.40, ffy=0.08, nk=0, fk=0, at=(-0.24, 1.10), wa=204, wz=-9, fhy=0.22, fel=175,
              to=(0.36, 1.12), nhy=-0.18, nel=-120, va=down, vz=0.2))], events={"out": 4, "away": 19})


add(carried("on_katana", 3))
add(carried("on_giant", 4, 146, -20))
add(carried("on_twin", 5))
add(carried("on_long", 6))
add(carried("on_whip", 7))
add(carried("on_motor", 8, 150, -20))

# ================================================================== what is the same with every weapon
_trail = dict(wy=0, wr=180, wz=-0.05, pick2=1)
add(shared("roll", D, dict(_trail, way=196)))
add(shared("slide", D, *[dict(wy=0, wr=0, pick=1, pick2=1, way=w) for w in (-4, 2, 3, 5, 3.5, 0, -4)]))      # both barrels ahead
add(shared("low", D, *[dict(wy=0, wr=0, pick=1, pick2=1, way=w) for w in (2, 0, 1, -0.5)]))
add(shared("flip", D, dict(_trail, way=188)))
add(shared("mantle", D, dict(_trail, way=236), dict(_trail, way=214), dict(_trail, way=196)))
add(shared("heal", D, dict(way=-62, wy=0, wr=0, pick2=1)))
add(shared("hurt", D, dict(_trail, way=172), dict(_trail, way=186)))
add(shared("death", D, dict(_trail, way=172), dict(_trail, way=196), dict(way=-40, wy=0, wr=0, pick2=1)))
