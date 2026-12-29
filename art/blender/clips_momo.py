"""Momo's moves. Two things run beside each other. Her body: twenty-four drawings (B). And the machine arm, which is exact and in no drawing. For the
arm there are only aims (what it should do, and when); springs carry it there, the upper arm heavy and slow, the forearm and the hand later, the
fingers light. So it lags, goes a little too far, and settles, and the three fingers close one after the other.

No drawing of her body stands still either. Her bones and her hair hang on springs that follow the drawings (flow): each one comes in a little on the
side of the one before, swings past its place and settles, breathes while it is held, and her hair comes after. How far she is from the drawing in
every picture goes to bends_momo.py, and mend_momo.py bends the drawing by so much. HELD=1 in the environment leaves all that out: the pictures the
sheets for the drawings are made from.
"""
import math
import os

from mathutils import Vector

import momo
from momo import HERS, MORE, REF, _REF  # noqa: F401
from moves import drawn
from rig import DEFAULT, solve

BARE = {**momo.D, "more": {}}
WRIST = REF["hips"].inverted() @ REF["handN"].translation                # her hand on her hip, as in the design


def _sole(p, foot, turn, x, side=0.0, z=-.116):
    """A spot of a boot in the picture, seen from the ankle: x along the sole."""
    a, y = math.radians(p[foot + "a"]), math.radians(p[turn])
    along = Vector((math.cos(a) * math.cos(y), -math.cos(a) * math.sin(y), -math.sin(a)))
    beside = Vector((math.sin(y), math.cos(y), 0))
    up = beside.cross(along)
    return along * x + beside * side + (up if up.z > 0 else -up) * z


def planted(p, free):
    """A boot that is tipped stands on its ball or on its heel, and that spot stays where it is on the floor."""
    q = dict(p)
    for foot, turn in (("nf", "nt"), ("ff", "ft")):
        if foot in free or not p[foot + "a"]:
            continue
        x = .17 if p[foot + "a"] > 0 else -.11
        flat = {**p, foot + "a": 0, turn: _REF.get(turn, HERS[turn])}
        d = _sole(flat, foot, turn, x) - _sole(p, foot, turn, x)
        q[foot + "x"], q[foot + "y"] = p[foot + "x"] + d.x, p[foot + "y"] + d.y
        q[foot + "z"] = .004 - min(_sole(p, foot, turn, u, w).z for u in (-.118, -.03, .235, .266) for w in (-.1, .1))
    return q


MADE = {}                                                                # id of a pose: (hand on, free feet, the numbers before the feet were planted)


def body(on="hip", free=(), **over):
    """One drawing of her. on: her own hand is on the "hip", at a place in the picture (x, depth, height), or
    stretched out from the shoulder (which way in degrees, how far). free: the feet that are off the floor."""
    raw = {**DEFAULT, **HERS, **{k: v for k, v in _REF.items() if k not in MORE}, **over}
    p = planted(raw, free)
    T = solve(p, BARE)
    mid = T["chest"] @ Vector((0, momo.D["sh_up"], 0))
    if len(on) == 2:
        a = math.radians(on[0])
        on = T["uarmN"].translation + Vector((math.cos(a), -.25, math.sin(a))) * on[1]
    want = T["hips"] @ WRIST if on == "hip" else Vector(on)
    d = want - mid
    hand = dict(nhx=d.x, nhy=d.y, nhz=d.z)
    out = {**p, **hand}
    MADE[id(out)] = on, free, {**raw, **hand}
    return out


FIST = dict(f0=1.0, f1=1.0, f2=1.0, f3=1.0, f4=1.0, fan=0)
LOOSE = dict(f0=.45, f1=.5, f2=.55, f3=.6, f4=.45, fan=8)
B = dict(
    # ---- she stands: breath in the chest, the hair a drawing later
    out=body(hz=1.006, hpitch=1, spitch=-2, kpitch=2, hb=-2, hc=-2),
    mid=body(hz=1.011, spitch=-5, kpitch=0, hb=-4, hc=-5, ht=-3, hf=-4),
    full=body(hz=1.018, hpitch=-1, spitch=-9, kpitch=-3, hb=4, hc=5, ht=3, hf=3, br=.004),
    # ---- a knock on the engine
    back=body(hx=-.105, hz=.985, hyaw=40, hpitch=-5, spitch=-9, syaw=-16, kpitch=-2, kyaw=8, ffa=-6, hb=4, hc=8, ka=-6, kb=-8, mouth=2, br=.004),
    hit=body((205, .64), hx=.150, hz=.955, hyaw=50, hpitch=9, spitch=13, syaw=12, kpitch=9, kyaw=8, nfa=24, nt=50, hb=16, hc=22, ht=8, hf=-14, ka=-16, kb=-12, pn=-10, nw=-10, nr=60, **LOOSE),
    half=body(hx=.03, hz=.975, hyaw=44, hpitch=2, spitch=2, syaw=-4, kpitch=4, hb=-8, hc=-14, ht=-6, hf=8, ka=10, kb=8, pn=6),
    ear=body((.225, -.27, 1.735), hx=.150, hz=.935, nfa=10, nt=70, hyaw=44, hpitch=13, spitch=13, syaw=6, kpitch=12, kyaw=36, kroll=12, eye=1, mouth=2, nel=192, nw=62, nr=150, f0=.2, f1=.2, f2=.2, f3=.25, f4=.3, fan=4, hb=-4, hc=-4, ka=14, kb=10, pn=8),
    ear2=body((.265, -.27, 1.705), hx=.175, hz=.925, nfa=13, nt=68, hyaw=44, hpitch=15, spitch=14, syaw=8, kpitch=12, kyaw=34, kroll=17, iz=.006, nel=192, nw=62, nr=150, f0=.2, f1=.2, f2=.2, f3=.25, f4=.3, fan=4, br=.014, mouth=3, hb=-2, hc=0, ka=12, kb=9, pn=6),
    # ---- greeting
    up=body(hx=-.03, hz=1.026, hpitch=-2, spitch=-9, kpitch=-7, kyaw=12, br=.014, mouth=1, hb=-8, hc=-10, ht=-4),
    coil=body((.27, -.34, 1.36), hx=-.13, hz=.945, hyaw=28, hpitch=5, spitch=8, syaw=-32, kpitch=4, kyaw=12, ffa=-8, hb=8, hc=12, ht=6, hf=6, ka=-10, kb=-14, pn=-8, nw=30, nr=30, **LOOSE),
    swing=body((213, .64), hx=.09, hz=.985, hyaw=52, hpitch=3, spitch=1, syaw=14, kpitch=0, kyaw=14, nfa=14, nt=62, mouth=1, hb=20, hc=30, ht=12, hf=-18, ka=-22, kb=-18, pn=-14, pf=-8, nw=-20, nr=40, **LOOSE),
    over=body((-.40, -.36, 1.27), hx=.01, hz=1.024, hyaw=50, hpitch=-3, spitch=-11, syaw=8, kpitch=-7, kyaw=14, mouth=1, br=.010, hb=-14, hc=-22, ht=-8, hf=14, ka=16, kb=14, pn=10, pf=8, nw=28, nr=60, **LOOSE),
    offer=body(hx=-.035, hz=1.010, hyaw=48, hpitch=-2, spitch=-9, syaw=3, kpitch=2, kyaw=12, hb=2, hc=3),
    offer2=body(hx=-.040, hz=1.016, hyaw=48, hpitch=-3, spitch=-12, syaw=3, kpitch=-3, kyaw=16, kroll=6, br=.012, bt=4, hb=-3, hc=-4, ht=-3, hf=3),
    # ---- something lands in the hand
    catch=body(hx=.045, hz=.978, hyaw=48, hpitch=5, spitch=7, syaw=6, kpitch=18, kyaw=14, iz=-.007, br=.014, mouth=3, hb=-12, hc=-18, ht=-8, hf=6, ka=8, kb=6),
    draw=body(hx=.000, hz=1.000, hyaw=46, hpitch=2, spitch=5, syaw=0, kpitch=10, kyaw=12, iz=-.004, hb=6, hc=8, ht=2),
    look=body(hx=.030, hz=.990, hyaw=46, hpitch=4, spitch=13, syaw=2, kpitch=12, kyaw=12, br=-.003, hb=2, hc=2),
    glad=body(hx=-.020, hz=1.020, hyaw=46, hpitch=-2, spitch=-6, syaw=0, kpitch=-9, kyaw=16, br=.014, mouth=1, hb=-10, hc=-16, ht=-6, hf=8),
    # ---- into the fire with it
    wind=body((.42, -.36, 1.56), hx=-.215, hz=.905, hyaw=20, hpitch=7, spitch=6, syaw=-44, kpitch=0, kyaw=6, ffa=-22, hb=8, hc=10, ka=-12, kb=-16, pn=-10, nw=20, nr=20, mouth=2, f0=.05, f1=.9, f2=1, f3=1, f4=.7, fan=0),
    drive=body((.20, -.40, 1.18), hx=.050, hz=.880, hyaw=40, hpitch=10, spitch=16, syaw=-14, kpitch=6, kyaw=6, nfa=10, nt=62, hb=14, hc=24, ht=10, hf=-14, ka=-20, kb=-16, pn=-14, nw=0, nr=40, **LOOSE),
    let=body((218, .63), hx=.205, hz=.985, hyaw=56, hpitch=3, spitch=-3, syaw=20, kpitch=-2, kyaw=8, nfa=36, nt=46, mouth=1, hb=20, hc=34, ht=14, hf=-20, ka=-26, kb=-22, pn=-18, pf=-10, nw=-20, nr=40, **LOOSE),
    high=body((200, .62), hx=.235, hz=1.085, hyaw=58, hpitch=-3, spitch=-14, syaw=24, kpitch=-9, kyaw=10, ffa=26, nfx=-.40, nfz=.31, nfa=58, nt=40, free=("nf",), mouth=1, br=.012, hb=-6, hc=6, ht=2, hf=0, ka=-10, kb=-4, pn=-6, nw=10, nr=50, **LOOSE),
    land=body((236, .64), hx=.055, hz=.915, hyaw=48, hpitch=6, spitch=9, syaw=2, kpitch=4, kyaw=12, hb=-26, hc=-36, ht=-14, hf=18, ka=22, kb=18, pn=16, pf=12, nw=-10, nr=60, **LOOSE),
    proud=body((.10, -.40, 1.84), hx=-.03, hz=1.022, hyaw=46, hpitch=-3, spitch=-10, syaw=-2, kpitch=-12, kyaw=16, eye=1, mouth=1, br=.010, hb=6, hc=10, ht=4, nel=-100, nw=0, nr=70, **FIST),
)

# ------------------------------------------------------------------ the arm: what it can aim for
HANG = dict(mu=-17, mf=-22, mh=-24, a0=14, a1=18, a2=12, b0=14, b1=22, b2=16, t0=8, t1=14)          # at ease before her, half closed
OPEN = dict(mu=0, mf=0, mh=0, a0=0, a1=0, a2=0, b0=0, b1=0, b2=0, t0=0, t1=0)                       # as in the design: held out, open
SHUT = dict(a0=30, a1=52, a2=46, b0=22, b1=60, b2=52, t0=34, t1=38)
HOLDS = dict(a0=24, a1=40, a2=34, b0=14, b1=44, b2=38, t0=24, t1=26)                                 # closed round something small
WEIGHT = dict(mu=(2.3, .62), mf=(2.9, .56), mh=(3.6, .52), mc=(2.0, .7), ms=(3.0, .6), mq=(3.0, .6), my=(3, .8))      # how often a second it would swing, and how soon it is still
LIGHT = (6.5, .50)
AFTER = dict(mf=2, mh=4, a0=0, a1=1, a2=2, b0=4, b1=5, b2=6, t0=8, t1=9)                             # ticks each part waits: the forearm for the upper arm, the hand for both, a finger for the one before


def arm(start, keys, ticks, loop=False):
    """keys: (tick, aims, how much quicker than usual, pushes). Gives {name: value} for every tick."""
    x, v = {k: start.get(k, 0.0) for k in MORE}, dict.fromkeys(MORE, 0.0)
    out, rounds = [], 3 if loop else 1
    for r in range(rounds):
        for t in range(ticks):
            for k in MORE:
                aim, fast, wait = start.get(k, 0.0) if not (loop and r) else last.get(k, start.get(k, 0.0)), 1.0, AFTER.get(k, 0)  # noqa: F821
                for key in keys:
                    at, to, *more = key
                    speed = more[0] if more else 1.0
                    if k in to and t >= at + wait / speed:
                        aim, fast = to[k], speed
                    if len(more) > 1 and t == at:
                        v[k] += more[1].get(k, 0.0)
                f, z = WEIGHT.get(k, LIGHT)
                for _ in range(4):
                    w = math.tau * f * fast
                    v[k] += (w * w * (aim - x[k]) - 2 * z * w * v[k]) / 240
                    x[k] += v[k] / 240
            if r == rounds - 1:
                out.append(dict(x))
        last = {}
        for key in keys:
            last.update(key[1])
    return out


# ------------------------------------------------------------------ her body between the drawings
HELD = os.environ.get("HELD") == "1"
SAME = dict(mid="out", full="out", offer2="offer")          # drawings so alike that they would flicker: one of them is bent into the other
HAIR = dict(hb=(2.7, .34), hc=(2.1, .28), ht=(3.4, .36), hf=(3.6, .36), ka=(2.4, .34), kb=(2.1, .32), pn=(3.0, .4), pf=(3.0, .4))        # how often a second it swings, how soon it is still
STEPS = ("eye", "mouth", "f0", "f1", "f2", "f3", "f4", "fan", "br", "bt", "ix", "iz", "nw", "nr", "nel", "nk", "fk", "kn", "kf", "nt", "ft", "nfa", "ffa", "nfx", "nfy", "nfz", "ffx", "ffy", "ffz")       # these are as drawn
FAR, WIDE = .085, 26                                                     # no more than so many cells, and her hair so many degrees, from the drawing
NEAR = dict(drive=.02, ear=.05, ear2=.05, proud=.05, coil=.05)             # nor so far where her own arm lies across her
JOINTS = ("head", "chest", "hips", "uarmN", "farmN", "handN", "shinN", "shinF")


def breath(t, long):
    """0 breathed out, 1 full."""
    u = (t / long) % 1.0
    return .5 - .5 * math.cos(math.pi * u / .45) if u < .45 else .5 + .5 * math.cos(math.pi * (u - .45) / .55)


def life(who, u, n, name, t):
    """What she does while a drawing is held: u ticks in, of n. Adds to the numbers of the drawing."""
    if name == "idle":
        a, b, c = breath(t, 100), breath(t - 7, 100), breath(t - 15, 100) - breath(t - 9, 100)
        slow = math.sin(math.tau * t / 200)
        return dict(hz=.009 * a, hpitch=-1.4 * a, spitch=-5.0 * a, kpitch=-3.6 * b, hx=.006 * slow, hb=5 + 26 * c + 1.6 * math.sin(math.tau * t / 100 + 1), hc=6 + 44 * c + 3.0 * math.sin(math.tau * t / 100 + .2),
                    ht=2.5 * math.sin(math.tau * t / 50), hf=3 * math.sin(math.tau * t / 50 + 2), ka=2.2 * math.sin(math.tau * t / 100 + .6), kb=2.6 * math.sin(math.tau * t / 100 + .1))
    if name == "offer":
        a, b, c = breath(t, 108), breath(t - 7, 108), breath(t - 15, 108) - breath(t - 9, 108)
        return dict(hz=.007 * a, hpitch=-1 * a, spitch=-3.6 * a, kpitch=-5 * b, kroll=5 * b, hb=26 * c, hc=44 * c + 2.4 * math.sin(math.tau * t / 54), ht=2 * math.sin(math.tau * t / 54 + 1), hf=2.5 * math.sin(math.tau * t / 54 + 2),
                    ka=2 * math.sin(math.tau * t / 108 + .5), kb=2.4 * math.sin(math.tau * t / 108))
    if who in ("proud", "glad"):                                             # she laughs
        k = min(u / 6, 1) * min((n - u) / 8, 1)
        s, l = math.sin(math.tau * u / 13), math.sin(math.tau * (u - 2) / 13)
        return dict(hz=.0045 * s * k, spitch=-1.7 * s * k, kpitch=-2.6 * l * k, hb=-4 * l * k, hc=-7 * l * k)
    if n > 30:                                                               # ear, ear2, look: she draws a breath, and leans in a little further
        e = min(u / n, 1)
        a = breath(u, 60)
        return dict(hz=.004 * a, spitch=1.6 * e - 1.2 * a, kpitch=1.2 * e, hb=2 * math.sin(math.tau * u / 50), hc=3.5 * math.sin(math.tau * u / 50 - .8), hf=2.5 * math.sin(math.tau * u / 40))
    return {}


def _reach(a, b):
    """How far the joints of two poses are from each other in the picture, in cells."""
    A, Q = solve(a, BARE), solve(b, BARE)
    ends = [(A[k].translation, Q[k].translation) for k in JOINTS] + [(A["head"] @ Vector((0, .3, 0)), Q["head"] @ Vector((0, .3, 0)))]
    return max(math.hypot(p.x - q.x, p.z - q.z) for p, q in ends)


def finish(who, raw):
    """A pose out of its numbers: the feet planted, her own hand on her hip if it lies there in the drawing."""
    on, free, own = MADE[id(B[who])]
    p = planted(raw, free)
    if on == "hip":
        T = solve(p, BARE)
        d = T["hips"] @ WRIST - T["chest"] @ Vector((0, momo.D["sh_up"], 0))
        p.update(nhx=d.x, nhy=d.y, nhz=d.z)
    return p


def flow(beats, name, first):
    """Her body at every tick: [pose]. first: the drawing she comes from."""
    drawn_ = lambda w: SAME.get(w, w)
    raw = {w: MADE[id(B[w])][2] for w in B}
    keys = [k for k in raw["out"] if k not in MORE]
    x = dict(raw[drawn_(first)])
    v = dict.fromkeys(keys, 0.0)
    out, t = [], 0
    for who, n, *_ in beats:
        w = drawn_(who)
        quick = max(3.3, min(9.0, 54 / n))
        for u in range(n):
            aim = {**raw[w]}
            more = life(who, u, n, name, t)
            for k, a in more.items():
                aim[k] = raw[w][k] + a
            for k in keys:
                if k in STEPS:
                    x[k] = raw[w][k]
                    continue
                if name in ("idle", "offer"):                               # round and round: exactly as written
                    x[k] = aim[k]
                    continue
                f, z = HAIR.get(k, (quick, .56))
                if u:
                    for _ in range(4):
                        o = math.tau * f
                        v[k] += (o * o * (aim[k] - x[k]) - 2 * z * o * v[k]) / 240
                        x[k] += v[k] / 240
            base, far = B[w], {}
            far = finish(w, {k: x[k] if k in x else raw[w][k] for k in raw[w]})
            d = _reach(far, base)
            r = NEAR.get(w, FAR)
            r = r * (1 - math.exp(-d / r)) / d if d > 1e-6 else 1.0
            now = {k: raw[w][k] + (x[k] - raw[w][k]) * r if k in x and k not in HAIR else raw[w][k] for k in raw[w]}
            for k in HAIR:
                e = x[k] - raw[w][k]
                now[k] = raw[w][k] + WIDE * math.tanh(e / WIDE)
            out.append(base if HELD else finish(w, now))
            t += 1
    return out


def lowest(p):
    """How high the lowest finger is over the floor."""
    T = solve(p, BARE)
    q = momo.chain(p, T)
    out = 9
    for joint, spots in (("A2", ((1150, 275), (1167, 356), (1215, 348), (1263, 322), (1250, 287))), ("B2", ((1175, 408), (1178, 485), (1240, 496), (1290, 448))), ("T1", ((1012, 682), (1098, 677), (1158, 618))),
                         ("A1", ((1073, 312), (1090, 385))), ("B1", ((1092, 505),)), ("T0", ((1003, 671), (945, 622)))):
        at, a = q[joint]
        for x, y in spots:
            d = Vector((momo.px(x, y)[0], 0, momo.px(x, y)[1])) - momo.J[momo.PIVOT[joint]]
            r = math.radians(a)
            out = min(out, at.z + d.x * math.sin(r) + d.z * math.cos(r))
    return out


def clear(p, way):
    """The arm is longer than her shoulder is high: on its way past her legs the elbow gives, and the hand trails."""
    p = dict(p)
    for _ in range(45):
        if lowest(p) > .05:
            break
        p["mf"] -= way * 1.0
        p["mh"] -= way * 2.4
    return p


ENDS, SHOWN = {}, {}                                                     # SHOWN: the drawing of every picture


def keyed(name, start, beats, keys, loop=False, events=None, first="out"):
    """beats: (drawing, ticks, how many pictures of the arm in that time)."""
    n = sum(b[1] for b in beats)
    way = arm(start, keys, n + 1, loop)
    out, t = [], 0
    her, SHOWN[name] = flow(beats, name, first), []
    for who, ticks, parts in beats:
        for i in range(parts):
            a, b = round(ticks * i / parts), round(ticks * (i + 1) / parts)
            now = clear({**her[t + (a + b) // 2], **way[t + a]}, math.copysign(1, way[min(t + a + 1, n)]["mu"] - way[t + a]["mu"]))
            out.append((b - a, {**now, **{k: round(now[k], 2) for k in MORE}}))
            SHOWN[name].append(who if HELD else SAME.get(who, who))
        t += ticks
    ENDS[name] = way[-1]
    return drawn(name, out, loop, events)


def roll(t, size=1.0, gap=6):
    """The three fingers tap once, one after the other."""
    keys = []
    for i, (d, low) in enumerate((("b", 20), ("a", 20), ("t", 14))):
        up = {d + "0": HANG[d + "0"] - 8 * size, d + "1": HANG[d + "1"] - 10 * size}
        down = {d + "0": HANG[d + "0"] + low * .6 * size, d + "1": HANG[d + "1"] + low * size}
        keys += [(t + i * gap, up, 1.3), (t + i * gap + 7, down, 1.6), (t + i * gap + 13, {d + "0": HANG[d + "0"], d + "1": HANG[d + "1"]}, 1.0)]
    return keys


up = lambda base, **by: {**base, **{k: base.get(k, 0) + v for k, v in by.items()}}
RAISED = up(HANG, mu=1.2, mf=2.0, mh=2.4)
CLIPS = {c.name: c for c in (
    keyed("idle", HANG, [("out", 200, 36)],
        [(0, HANG, .5), (50, RAISED, .5), (92, HANG, .5), *roll(100), *roll(128, .8, 5), (150, RAISED, .5), (190, HANG, .5)], loop=True),
    keyed("knock", HANG, [("back", 16, 5), ("hit", 7, 3), ("half", 9, 3), ("hit", 7, 3), ("half", 12, 4), ("ear", 46, 9), ("ear2", 34, 8), ("mid", 8, 3), ("proud", 30, 9), ("out", 14, 4)],
        [(0, {**SHUT, "mu": -34, "mf": 46, "mh": 44}, 1.2), (12, dict(mu=34, mf=6, mh=0), 2.6), (18, dict(mu=26, mf=0, mh=-6), 2.0, dict(mu=-60, mf=-260, mh=-420)), (23, dict(mu=10, mf=26, mh=24), 1.8),
         (30, dict(mu=34, mf=6, mh=0), 2.6), (35, dict(mu=26, mf=0, mh=-6), 2.0, dict(mu=-50, mf=-220, mh=-360)), (42, {**OPEN, "mu": 8, "mf": 4, "mh": 34, "a0": -6, "b0": -4, "t0": -6}, 1.0),
         (132, {**HANG, "mu": -24, "mf": 34, "mh": 40, **SHUT}, 1.2), (160, HANG, .9)], events={"knock": 18, "again": 35}),
    keyed("greet", HANG, [("up", 12, 4), ("coil", 16, 5), ("swing", 9, 4), ("over", 12, 5), ("offer", 24, 6)],
        [(0, up(HANG, mu=8, mf=12, mh=16), 1.2), (9, {**HANG, "mu": -74, "mf": -112, "mh": -128, "a1": 30, "b1": 34}, 1.3), (24, {**OPEN, "mu": 14, "mf": 22, "mh": 30, "a0": -10, "b0": -8, "t0": -12}, 1.45), (44, OPEN, 1.0)],
        events={"open": 48}),
    keyed("offer", OPEN, [("offer", 108, 20)],
        [(0, OPEN, .6), (58, up(OPEN, mu=2, mf=2.5, mh=3), .6), (62, dict(b0=8, b1=26, b2=20), 1.3), (68, dict(a0=8, a1=26, a2=20), 1.3), (76, dict(b0=0, b1=0, b2=0), 1.2), (82, dict(a0=0, a1=0, a2=0), 1.2), (100, OPEN, .6)], loop=True, first="offer"),
    keyed("take", OPEN, [("catch", 22, 7), ("draw", 14, 4), ("look", 56, 10), ("glad", 28, 8)],
        [(0, dict(mu=-11, mf=-15, mh=-12), 1.3, dict(mu=-90, mf=-160, mh=-240)), (8, HOLDS, 1.0), (16, dict(mu=-26, mf=34, mh=46), .95), (46, dict(mf=37, mh=52, a0=2, a1=8, a2=4), .9), (56, dict(t0=4, t1=8), .9), (82, HOLDS, 1.3), (90, dict(mu=-22, mf=42, mh=54), 1.0)],
        events={"land": 0, "closed": 20}, first="offer"),
    keyed("feed", {**HOLDS, "mu": -22, "mf": 42, "mh": 54}, [("coil", 10, 3), ("wind", 24, 6), ("drive", 5, 2), ("let", 10, 4), ("high", 17, 6), ("land", 14, 5), ("mid", 6, 2), ("proud", 44, 12), ("out", 22, 5)],
        [(0, dict(mu=-60, mf=-60, mh=-60), 1.5), (10, dict(mu=-104, mf=-168, mh=-186), 1.4), (33, dict(mu=92, mf=112, mh=126), 1.2), (39, {**{k: v for k, v in OPEN.items() if k[0] in "abt"}, "a0": -14, "b0": -10, "t0": -14}, 2.6), (48, dict(mu=80, mf=100, mh=104), .8),
         (64, HANG, 1.2), (88, {**SHUT, "mu": -26, "mf": 40, "mh": 48}, 1.4), (102, dict(mf=16, mh=18), 1.5), (110, dict(mf=40, mh=48), 1.5), (128, HANG, .9)],
        events={"release": 40, "in": 56}, first="glad"),
    keyed("back", OPEN, [("offer", 12, 4), ("out", 32, 9)],
        [(0, {**SHUT, "a0": 20, "a1": 30, "b0": 24, "b1": 34, "t0": 6, "t1": 8}, 1.1), (4, {k: HANG[k] for k in ("mu", "mf", "mh")}, 1.15), (20, HANG, 1.0)], first="offer"),
)}
look = lambda name, poses: drawn(name, poses)                                                       # only to look at, in no picture of the game
CLIPS["ref"] = look("ref", [(10, dict(_REF))])
CLIPS["all"] = look("all", [(8, {**MORE, **p, **a}) for p, a in ((B[k], dict(OPEN) if k.startswith("offer") else dict(HANG)) for k in B)])


def _miss():
    """How far the arm is from where the next clip begins, in degrees."""
    for a, to in (("knock", HANG), ("greet", OPEN), ("take", {**HOLDS, "mu": -22, "mf": 42, "mh": 54}), ("feed", HANG), ("back", HANG)):
        yield a, max(abs(ENDS[a][k] - to.get(k, 0)) for k in MORE)


print("arm ends off by", {a: round(d, 1) for a, d in _miss()})
