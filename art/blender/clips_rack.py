"""Rackmother. She carries an engine on her back every day of her life, and nothing about her is in a hurry: the hips go first and take the
weight with them, the chest follows, the bar comes last. When she lets go of a blow it is all of that at once.

Every drawing is a pose of its own. What hangs on her is not posed: apron, ends of the sash, hair and the rack on its straps are worked out here on the whole
stretch of time a move takes, with the way the game carries her through the level in it (`way`), and written into the poses.

Wrists and feet are given in cells of the world, seen from the point between her feet.
"""
import math

import numpy as np

import rack as R
import rig
from rig import DEFAULT, Clip, periodic

CLIPS = {}
AIR = .72                                               # how much of the way she carries her cloth along; the rest it trails
STEP = 4                                                # steps of the cloth in one tick
BASE = dict(hz=1.43, hx=-.02, hyaw=50, hroll=0, hpitch=3, spitch=3, syaw=10, sroll=0, kpitch=4, kyaw=30, kroll=0, nfx=-.66, nfy=-.20, nfz=.13, nfa=0, ffx=.60, ffy=.16, ffz=.13, ffa=0, nk=4, fk=14,
            nel=195, fel=-95, wa=-46, wy=4, wr=0, slip=.13)


def tread(z, a):
    """No toe and no heel goes into the ground: how high the ankle has to be for a foot that is tilted by a."""
    a = math.radians(a)
    return max(z, .13 * math.cos(a) + (.37 if a > 0 else .13) * abs(math.sin(a)))


def pose(base=None, hand=None, far=None, deep=-.52, wide=.36, **k):
    """hand: the wrist of the near arm, the one with the bar. far: the other one. deep, wide: how far to the viewer and into the picture (minus: to the viewer)."""
    p = {**DEFAULT, **R.MORE, **BASE, **(base or {}), **k}
    p["nfz"], p["ffz"] = tread(p["nfz"], p["nfa"]), tread(p["ffz"], p["ffa"])
    if hand or far:
        mid = rig.solve(p, R.D)["chest"] @ R.Vector((0, R.SH_UP, 0))
        if hand:
            p.update(nhx=hand[0] - mid.x, nhz=hand[1] - mid.z, nhy=deep - mid.y)
        if far:
            p.update(fhx=far[0] - mid.x, fhz=far[1] - mid.z, fhy=wide - mid.y)
    return p


# ------------------------------------------------------------------ what hangs
APRON = np.array([[tuple(p) for p in R.strand(k)] for k in range(len(R.COLS))])
TAIL = np.array([[tuple(p) for p in R.tail(k)] for k in range(len(R.TAILS))])
RB = np.linalg.inv(np.array(R.REST["hips"]))
SIDE = np.linalg.norm(np.diff(APRON, axis=0), axis=2)                      # how wide the cloth is between two strands
OUT = np.array([(math.cos(math.radians(a)), math.sin(math.radians(a))) for a in R.COLS])


def drape(rest, seg, spread, joint, fwd, more):
    """How it hangs when she stands like this for ever: straight down from the waist, over whatever leg is in front."""
    p = rest.copy()
    lean = spread * .10 + np.array([0, 0, -1.0])
    lean = lean / np.linalg.norm(lean, axis=1, keepdims=True)
    for i in range(1, p.shape[1]):
        p[:, i] = p[:, i - 1] + lean * seg[:, i - 1]
        for _ in range(3):
            q = clear(p[:, i], joint, fwd, more)
            d = q - p[:, i - 1]
            p[:, i] = p[:, i - 1] + d / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6) * seg[:, i - 1]
    return p


def balls(joint, fwd):
    """Both legs as a row of balls: (ahead, sideways, height, radius)"""
    lat, out = np.array([-fwd[1], fwd[0], 0.0]), []
    for t in "NF":
        a, b, c = (joint[x + t] for x in ("thigh", "shin", "foot"))
        e = b + (c - b) * .62
        for p0, p1, r0, r1, n in ((a, b, .235, .272, 7), (b, e, .272, .235, 5), (e, c, .20, .13, 4)):
            u = np.linspace(0, 1, n)[:, None]
            o = p0 + (p1 - p0) * u
            out.append(np.concatenate([o @ fwd[:, None], o @ lat[:, None], o[:, 2:], r0 + (r1 - r0) * u], 1))
    return np.concatenate(out)


def clear(q, legs, fwd, more=0.0):
    """The cloth lies in front of both legs, always: ahead of whatever part of a leg stands at its height and at its side."""
    f, l, z = q @ fwd, q[..., 1] * fwd[0] - q[..., 0] * fwd[1], q[..., 2]
    d = (legs[:, 3] + more) ** 2 - (l[..., None] - legs[:, 1]) ** 2 - (z[..., None] - legs[:, 2]) ** 2
    need = np.where(d > 0, legs[:, 0] + np.sqrt(np.maximum(d, 0)), -9.0).max(-1)
    q = q + fwd * np.maximum(need - f, 0)[..., None]
    q[..., 2] = np.maximum(q[..., 2], .05)
    return q


def hang(at, times, end, way=lambda t: 0.0, before=60, loop=False):
    """at(t): the pose at a tick -> {time: everything loose}. way(t): how far she has been carried by then."""
    dt = 1 / (60 * STEP)
    out, want, n = {}, sorted(set(times)), 0
    sets = [dict(rest=APRON, more=.075, k=(230, 150, 105, 78, 60), c=(17, 11.5, 8.6, 7.0, 6.0)), dict(rest=TAIL, more=.13, k=(150, 90, 60), c=(11, 8, 6.4))]
    for c in sets:
        c["seg"], c["p"] = np.linalg.norm(np.diff(c["rest"], axis=1), axis=2)[..., None], None
        c["k"], c["c"] = np.array(c["k"], float)[None, :, None], np.array(c["c"], float)[None, :, None]
    # springs that lag behind: bone, where on it (up, forward), from which pivot, how stiff, how damped, how far at most
    lag = dict(hb=dict(b="head", at=(.38, -.14), o=(.24, 0), k=170.0, c=13.0, most=30), rb=dict(b="chest", at=(R.TOP, -R.BACK), o=(R.SH_UP, -.16), k=900.0, c=16.0, most=3.5),
               bw=dict(b="hips", at=(-.12, .36), o=(.19, .33), k=110.0, c=10.0, most=34))
    t0 = -before if not loop else -2 * end
    for s in range(int((max(want) - t0) * STEP) + 2):
        t = t0 + s / STEP
        P = at(t % end if loop else max(t, 0.0))
        X = np.array([way(t) if (loop or t > 0) else 0.0, 0, 0])
        T = rig.solve(P, R.D)
        M = np.array(T["hips"])
        joint = {b: np.array(T[b].translation) for t_ in "NF" for b in ("thigh" + t_, "shin" + t_, "foot" + t_)}
        fwd, lat = M[:3, 2] * (1, 1, 0), M[:3, 0] * (1, 1, 0)
        fwd, lat = fwd / max(np.linalg.norm(fwd), .05), lat / max(np.linalg.norm(lat), .05)
        joint = balls(joint, fwd)
        for c in sets:
            apron = c is sets[0]
            top = (c["rest"].reshape(-1, 3) @ (M @ RB)[:3, :3].T + (M @ RB)[:3, 3]).reshape(c["rest"].shape)
            goal = drape(top, c["seg"], OUT[:, :1] * fwd + OUT[:, 1:] * lat if apron else fwd[None] * .5, joint, fwd, c["more"]) + X
            if c["p"] is None:
                c["p"], c["v"], c["was"] = goal.copy(), np.zeros_like(goal), goal.copy()
            p, v = c["p"], c["v"]
            carry = np.zeros_like(p[:, 1:])                 # what the part above does, the part below is dragged into
            carry[:, 1:] = ((p - goal)[:, 1:-1]) * .75
            v[:, 1:] += ((goal[:, 1:] + carry - p[:, 1:]) * c["k"] - (v[:, 1:] - AIR * (goal - c["was"])[:, 1:] / dt) * c["c"]) * dt
            p[:, 1:] += v[:, 1:] * dt
            c["was"] = goal
            p[:, 0] = goal[:, 0]
            q = p - X
            for i in range(1, p.shape[1]):
                d = clear(q[:, i], joint, fwd, c["more"]) - q[:, i - 1]
                q[:, i] = q[:, i - 1] + d / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6) * c["seg"][:, i - 1]
            if apron:                                       # it is one cloth: neighbours neither part nor meet
                for k in range(q.shape[0] - 1):
                    d = q[k + 1, 1:] - q[k, 1:]
                    l = np.linalg.norm(d, axis=1, keepdims=True)
                    d *= (np.clip(l, SIDE[k, 1:, None] * .7, SIDE[k, 1:, None] * 1.15) - l) / np.maximum(l, 1e-6) * .3
                    q[k + 1, 1:] += d
                    q[k, 1:] -= d
            q[:, 1:] = clear(q[:, 1:], joint, fwd, c["more"])
            p[:] = q + X
        swing = {}
        for name, c in lag.items():
            m = np.array(T[c["b"]])
            g = m[:3, 3] + m[:3, 1] * c["at"][0] + m[:3, 2] * c["at"][1] + X
            if "p" not in c:
                c["p"], c["v"] = g.copy(), np.zeros(3)
            c["v"] += ((g - c["p"]) * c["k"] - c["v"] * c["c"] + 0) * dt
            c["p"] += c["v"] * dt
            off = c["p"] - g
            u, f = c["at"][0] - c["o"][0], c["at"][1] - c["o"][1]
            a = (-u * (off @ m[:3, 2]) + f * (off @ m[:3, 1])) / (u * u + f * f)
            if name == "bw":                                # this one hangs: turned the other way round
                a = -a
            swing[name] = math.degrees(max(min(a, math.radians(c["most"])), -math.radians(c["most"]))) + P.get(name + "0", 0)
        while n < len(want) and t >= want[n] - 1e-6:
            got = dict(swing)
            for name, c in zip("at", sets):
                q = c["p"] - X
                for k in range(q.shape[0]):
                    for i in range(q.shape[1]):
                        got[f"{name}{k}{i}x"], got[f"{name}{k}{i}y"], got[f"{name}{k}{i}z"] = (float(z) for z in q[k, i])
            out[want[n]] = got
            n += 1
    return out


def drawn(name, drawings, loop=False, events=None):
    """A clip drawing by drawing: [(ticks, pose)]"""
    times, t = [], 0
    for d, _ in drawings:
        times.append((t, d))
        t += d
    find = {round(a, 3): p for (a, _), (_, p) in zip(times, drawings)}
    at = lambda t: find.get(round(t, 3)) or drawings[max(k for k, (s, _) in enumerate(times) if s <= max(t, 0) + 1e-6)][1]
    CLIPS[name] = Clip(name, [], times, loop=loop, func=at, events=events)


def between(keys):
    """The pose at any moment between the drawings, for the cloth."""
    def at(t):
        if t <= keys[0][0]:
            return keys[0][1]
        for (a, p), (b, q) in zip(keys, keys[1:]):
            if t <= b:
                u = (t - a) / max(b - a, 1e-6)
                return {k: p[k] + (q.get(k, p[k]) - p[k]) * u for k in p}
        return keys[-1][1]
    return at


def play(drawings, start=None, way=lambda t: 0.0, loop=False, ahead=.5, exact=None):
    """[(ticks, pose)] -> the same with everything loose in it. A drawing shows the moment it begins, or a little later (ahead)."""
    keys, times, t = [], [], 0
    for d, p in drawings:
        keys.append((t, p))
        if not loop and d > 3:
            keys.append((t + d - 3, p))
        times.append(t + (0 if loop else max(min(d * ahead, d - 3, 5), 0)))
        t += d
    shift = 0
    if start:
        shift = 4
        keys = [(0, start)] + [(a + shift, p) for a, p in keys]
    if loop:
        keys.append((t, keys[0][1]))
    got = hang(exact or between(keys), [x + shift for x in times], t + shift, lambda s: way(s - shift) if s > shift else way(0), loop=loop)
    return [(d, {**p, **got[x + shift]}) for (d, p), x in zip(drawings, times)]


# ------------------------------------------------------------------ she stands, and breathes with her whole back
IDLE = pose(hand=(-.66, 1.42), far=(.86, 1.55), open=1, cr=-20)
_idle = play([
    (24, IDLE),
    (22, pose(hz=1.465, hx=-.03, spitch=-3, syaw=12, sroll=-3, kpitch=-1, hand=(-.69, 1.51), far=(.90, 1.65), open=1, cr=-24, wa=-43)),
    (20, pose(hz=1.435, hx=.01, spitch=2, syaw=9, sroll=2, kpitch=5, hand=(-.65, 1.43), far=(.89, 1.555), open=1, cr=-14, wa=-47)),
], loop=True)
drawn("idle", _idle, loop=True)
STAND = _idle[0][1]

# ------------------------------------------------------------------ the walk. Every step is a decision: the weight goes over, comes down, and only then the other foot leaves
TICKS, DUTY, FRONT, BACK = 64.0, .62, .56, -.58
STRIDE = (FRONT - BACK) / DUTY / TICKS                   # cells she moves on in a tick of the drawings, so that no foot slides (Walker.stride)


def _flat(x, a):
    """The ankle over a foot that is planted at x and tipped: over its ball (a > 0) or its heel."""
    r = math.radians(abs(a))
    c, s = math.cos(r), math.sin(r)
    return (x + .27 - .27 * c + .13 * s, .27 * s + .13 * c, a) if a > 0 else (x - .14 + .14 * c - .13 * s, .14 * s + .13 * c, a)


def _foot(u):
    u %= 1.0
    if u < DUTY:
        x = FRONT + (BACK - FRONT) * u / DUTY
        a = -20 * max(1 - u / .075, 0) if u < .30 else 46 * max((u - .40) / (DUTY - .40), 0) ** 1.5
        return _flat(x, a)
    w = (u - DUTY) / (1 - DUTY)
    (x0, z0, a0), (x1, z1, a1) = _flat(BACK, 46), _flat(FRONT, -20)
    e = w * w * (3 - 2 * w)
    v = STRIDE * TICKS * (1 - DUTY) * .6
    x = x0 + (x1 - x0) * e - v * (w * (1 - w) ** 2 - w * w * (1 - w)) * .5
    z = z0 + (z1 - z0) * e + .15 * math.sin(math.pi * w) ** 1.2
    return x, z, a0 + 12 * math.sin(math.pi * min(w * 2.2, 1)) + (a1 - a0) * min(w * 1.12, 1) ** 1.3


def _walk(t):
    u = t / TICKS
    nx, nz, na = _foot(u)
    fx, fz, fa = _foot(u + .5)
    c = lambda late, n=1: math.cos(math.tau * n * (u - late))           # 1 when it is due. The near foot lands at 0, the far one at a half
    arm, bar = math.radians(-13 + 13 * -c(.10)), -58 + 7 * -c(.20) + 3 * c(.14, 2)
    p = pose(hx=.02 + .02 * c(.34, 2), hz=1.418 - .036 * c(.085, 2) - .008 * c(.09), hyaw=40 - 9 * c(.02), hroll=-4.5 * c(.17), hpitch=8 + 1.5 * c(.12, 2),
             spitch=6 + 2.5 * c(.15, 2), syaw=4 + 15 * c(.07), sroll=5.5 * c(.20), kpitch=7 + 2.5 * c(.21, 2), kyaw=24 + 2 * c(.12), kroll=-2 * c(.24),
             nfx=nx, nfz=nz, nfa=na, ffx=fx, ffz=fz, ffa=fa, nfy=-.17, ffy=.14, nk=2, fk=8, nel=200, fel=-140, wa=bar, wy=3, slip=.13, open=0)
    mid = rig.solve(p, R.D)["uarmN"].translation
    p = pose(p, hand=(mid.x + .855 * math.sin(arm), mid.z - .855 * math.cos(arm)), deep=-.68)
    s = c(.06)
    p.update(fhx=.20 + .26 * s, fhz=-.80 + .06 * abs(s) + .05 * s, fhy=.30)
    return p


drawn("walk", [(4, q) for _, q in play([(4, _walk(i * 4.0)) for i in range(16)], way=lambda t: STRIDE * t, loop=True, exact=_walk)], loop=True)

# ------------------------------------------------------------------ she turns through the front and hands the bar over before her: it ends in the hand that will be behind her
drawn("turn", play([
    (9, pose(hz=1.40, hx=-.03, hyaw=66, syaw=8, hpitch=5, spitch=4, sroll=4, kyaw=78, kpitch=8, nfx=-.56, ffx=.52, ffz=.17, ffa=12, hand=(-.50, 1.36), deep=-.62, far=(.62, 1.44), wa=-60, slip=.08)),
    (8, pose(hz=1.38, hx=.02, hyaw=96, syaw=2, hpitch=6, spitch=6, sroll=0, kyaw=128, kpitch=10, nfx=-.44, nfz=.16, nfa=10, nfy=-.10, ffx=.42, ffy=.05, nk=20, fk=30, hand=(-.10, 1.42), deep=-.72, wide=-.50, wa=-34, grip=1, slip=.0, fel=-60)),
    (8, pose(hz=1.40, hx=.05, hyaw=122, syaw=8, hpitch=5, spitch=5, sroll=-5, kyaw=152, kpitch=8, nfx=-.50, nfy=.02, ffx=.48, ffy=-.06, ffz=.16, ffa=10, nk=60, fk=60, hand=(.36, 1.46), deep=-.66, wide=-.56, wa=-112, grip=1, slip=.0, fel=-40, nel=-120)),
    (9, pose(hz=1.42, hx=.02, hyaw=124, syaw=4, hpitch=3, spitch=3, sroll=-2, kyaw=150, kpitch=5, nfx=-.58, nfy=.10, ffx=.62, ffy=-.10, nk=110, fk=70, hand=(-.74, 1.62), deep=-.50, far=(.64, 1.42), wide=-.50, wa=-130, other=1, slip=.10, fel=-10, nel=-80)),
], STAND))

# ------------------------------------------------------------------ the swing. 38 ticks up and back, the claw comes to rest behind her head; then low through and up in four
COIL = dict(hz=1.35, hx=-.10, hyaw=58, syaw=24, hpitch=0, spitch=-3, sroll=-8, kpitch=6, kyaw=26, nfx=-.70, ffx=.64, grip=1, wr=180, slip=0, wy=0, nel=-165, fel=-75, wa=130)
_r = [(4, pose(hz=1.37, hx=.06, hyaw=40, syaw=2, hpitch=9, spitch=8, sroll=5, kpitch=10, kyaw=24, nfa=10, hand=(-.22, 1.38), far=(.36, 1.42), deep=-.62, wide=-.20, wa=-24, slip=.06, fel=-70)),
      (4, pose(hz=1.38, hx=-.02, hyaw=50, syaw=18, hpitch=6, spitch=5, sroll=-2, kpitch=8, kyaw=24, hand=(-.46, 1.52), deep=-.58, grip=1, wr=180, slip=0, wa=-142, fel=-70, nel=190)),
      (5, pose(COIL, hz=1.44, hx=-.06, syaw=22, sroll=-10, hand=(-.68, 2.02), deep=-.50, wa=-196, nel=180)),
      (5, pose(COIL, hz=1.485, hx=-.05, syaw=20, spitch=-8, sroll=-12, kpitch=1, hand=(-.44, 2.50), deep=-.44, wa=-250, nfa=8)),
      (9, pose(COIL, hand=(-.46, 2.27), deep=-.44)),
      (11, pose(COIL, hz=1.275, hx=-.17, hyaw=62, syaw=28, sroll=-11, spitch=1, hpitch=2, kpitch=11, kyaw=22, ffa=-9, hand=(-.60, 2.17), deep=-.44, wa=139))]
THROW = dict(grip=1, wr=180, slip=0, wy=0, nel=-120, fel=-100)
_s = [(2, pose(THROW, hz=1.20, hx=.10, hyaw=30, syaw=30, hpitch=16, spitch=12, sroll=6, kpitch=14, kyaw=16, nfx=-.70, nfa=22, ffx=.90, ffz=.22, ffa=-14, hand=(-.20, 1.34), deep=-.60, wa=-150, nel=190)),
      (2, pose(THROW, hz=1.10, hx=.52, hyaw=16, syaw=-6, hpitch=30, spitch=14, sroll=-4, kpitch=16, kyaw=12, nfx=-.78, nfa=48, ffx=1.20, ffz=.13, hand=(1.80, 1.36), deep=-.38, wa=-3)),
      (4, pose(THROW, hz=1.32, hx=.46, hyaw=8, syaw=-22, hpitch=8, spitch=-2, sroll=-12, kpitch=-4, kyaw=12, nfx=-.74, nfa=54, ffx=1.16, hand=(1.30, 2.52), deep=-.30, wa=66)),
      (7, pose(THROW, hz=1.38, hx=.38, hyaw=14, syaw=-16, hpitch=0, spitch=-10, sroll=-8, kpitch=-2, kyaw=16, nfx=-.70, nfa=40, ffx=1.10, hand=(.72, 2.76), deep=-.26, wa=116)),
      (8, pose(THROW, hz=1.30, hx=.14, hyaw=34, syaw=6, hpitch=6, spitch=2, sroll=2, kpitch=8, kyaw=22, nfx=-.68, nfa=12, ffx=.86, ffz=.17, ffa=-12, hand=(-.02, 2.32), deep=-.44, wa=150)),
      (7, pose(hz=1.38, hx=.00, hyaw=46, syaw=16, hpitch=5, spitch=4, sroll=-3, kpitch=6, kyaw=28, ffx=.62, hand=(-.72, 1.66), deep=-.56, far=(.66, 1.70), open=1, wa=-128, slip=.06, wr=180))]
_all = play(_r + _s, STAND)
drawn("raise", _all[:6])
drawn("swing", _all[6:], events={"hit": 2})

# ------------------------------------------------------------------ the grab. The hands on her back do it, but she throws the whole rack after them
SPREAD = dict(hyaw=52, syaw=12, open=1, cr=-30, wa=-72, slip=.13, nel=215, fel=-80)
_o = [(6, pose(SPREAD, hz=1.29, hx=.02, hpitch=12, spitch=14, kpitch=20, hand=(-.46, 1.18), far=(.62, 1.30), wa=-50)),
      (7, pose(SPREAD, hz=1.475, hx=-.06, hpitch=-6, spitch=-13, kpitch=-4, nfa=6, hand=(-1.10, 1.72), far=(1.00, 2.02), wa=-106, cr=-40)),
      (15, pose(SPREAD, hz=1.415, hx=-.05, hpitch=-3, spitch=-8, kpitch=3, hand=(-1.06, 1.60), far=(.98, 1.86), wa=-92, cr=-36)),
      (18, pose(SPREAD, hz=1.31, hx=-.20, hyaw=56, hpitch=-2, spitch=-6, kpitch=9, kyaw=26, ffa=-14, hand=(-1.12, 1.44), far=(.84, 1.74), wa=-84, cr=-30))]
BOW = dict(hyaw=34, syaw=-4, nel=170, fel=170, wr=0, slip=.10, open=0)
_g = [(2, pose(BOW, hz=1.26, hx=.12, hyaw=42, hpitch=30, spitch=16, kpitch=16, kyaw=18, nfx=-.92, nfa=44, ffx=.92, ffz=.44, ffa=-16, hand=(-.78, 1.70), far=(-.10, 1.60), wide=.55, wa=-154)),
      (3, pose(BOW, hz=1.08, hx=.16, hpitch=62, spitch=26, kpitch=30, kyaw=16, nfx=-1.02, nfa=48, ffx=1.02, hand=(-.66, 1.56), far=(-.42, 1.28), wide=.50, wa=-160)),
      (6, pose(BOW, hz=.98, hx=.12, hpitch=72, spitch=36, kpitch=52, kyaw=18, nfx=-1.00, nfa=42, ffx=1.02, hand=(-.72, 1.38), far=(-.30, .98), wide=.44, wa=-172))]
HOLD = dict(BOW, nfx=-.86, ffx=.92)
_k = [(9, pose(HOLD, hz=1.05, hx=.04, hpitch=62, spitch=34, kpitch=40, nfa=20, hand=(-.62, 1.24), far=(.10, .92), wide=.30, wa=-150)),
      (11, pose(HOLD, hz=1.13, hx=-.18, hpitch=52, spitch=28, kpitch=20, kyaw=20, ffa=-6, hand=(-.80, 1.32), far=(.16, 1.02), wide=.30, wa=-158)),
      (10, pose(HOLD, hz=1.02, hx=.03, hpitch=64, spitch=36, kpitch=60, kyaw=22, nfa=14, hand=(-.60, 1.16), far=(.12, .86), wide=.30, wa=-146)),
      (8, pose(HOLD, hz=1.12, hx=-.32, hpitch=48, spitch=24, sroll=-6, kpitch=10, kyaw=20, ffa=-16, hand=(-.98, 1.42), far=(.04, 1.12), wide=.34, wa=-166)),
      (5, pose(HOLD, hz=1.31, hx=-.34, hyaw=42, syaw=10, hpitch=14, spitch=4, sroll=-10, kpitch=-14, kyaw=26, nfx=-.80, ffx=.76, ffz=.26, ffa=-18, hand=(-1.16, 1.62), far=(.62, 1.62), wide=.50, open=1, wa=-140, cr=-20, nel=190, fel=-90)),
      (6, pose(hz=1.44, hx=-.14, hyaw=48, syaw=14, hpitch=-6, spitch=-8, sroll=-5, kpitch=-6, kyaw=28, nfx=-.74, ffx=.72, ffz=.22, ffa=-14, hand=(-.94, 1.70), far=(.84, 1.86), open=1, wa=-112, cr=-20))]
_all = play(_o + _g + _k, STAND, lambda t: 1.4 * min(max((t - 46) / 3, 0), 1))
drawn("open", _all[:4])
drawn("grab", _all[4:7], events={"hit": 2})
drawn("stuck", _all[7:])

# they have got somebody: she hauls them in and rams the butt of the bar into them, 22 ticks after the grab
_b = [(7, pose(hz=1.30, hx=-.10, hyaw=48, syaw=14, hpitch=18, spitch=10, kpitch=14, nfx=-.74, ffx=.76, hand=(-.72, 1.72), far=(.52, 1.62), open=1, wa=-190, slip=-.12, nel=180)),
      (12, pose(hz=1.36, hx=-.18, hyaw=58, syaw=26, hpitch=0, spitch=-2, sroll=-6, kpitch=8, kyaw=22, nfx=-.74, ffx=.70, ffa=-8, hand=(-.86, 1.98), deep=-.52, far=(.62, 1.86), open=1, wa=-187, slip=-.28, nel=170)),
      (4, pose(hz=1.17, hx=.40, hyaw=14, syaw=-18, hpitch=24, spitch=10, sroll=-4, kpitch=8, kyaw=14, nfx=-.80, nfa=44, ffx=1.04, hand=(1.50, 1.70), deep=-.40, far=(-.10, 1.52), wide=.60, wa=177, slip=-.34, nel=-120, fel=170)),
      (10, pose(hz=1.32, hx=.14, hyaw=34, syaw=0, hpitch=12, spitch=8, kpitch=10, kyaw=20, nfx=-.74, nfa=14, ffx=.80, hand=(.42, 1.52), deep=-.56, far=(.34, 1.40), wa=-172, slip=-.20, nel=-130))]
drawn("butt", play(_b, _g[2][1]), events={"hit": 19})

# ------------------------------------------------------------------ struck: it takes a lot to move her, and what moves first is the head
drawn("hurt", play([
    (5, pose(hz=1.41, hx=-.12, hyaw=48, syaw=22, hpitch=-7, spitch=-12, sroll=-7, kpitch=-24, kyaw=38, ffz=.17, ffa=-12, hand=(-.86, 1.62), far=(.66, 2.02), open=1, wa=-84, cr=-60, cw=20)),
    (7, pose(hz=1.40, hx=-.07, hyaw=48, syaw=14, hpitch=1, spitch=0, sroll=2, kpitch=4, kyaw=30, hand=(-.70, 1.48), far=(.76, 1.74), open=1, wa=-58, cr=-30)),
], STAND))
drawn("hurt2", play([
    (5, pose(hz=1.27, hx=-.12, hyaw=46, syaw=4, hpitch=24, spitch=26, sroll=5, kpitch=46, kyaw=32, nfa=6, hand=(-.52, 1.16), far=(.44, 1.18), wa=-44)),
    (7, pose(hz=1.35, hx=-.07, hyaw=48, syaw=8, hpitch=13, spitch=14, sroll=2, kpitch=22, kyaw=30, hand=(-.60, 1.32), far=(.66, 1.38), open=1, wa=-48)),
], STAND))
# brought to her knees: thrown open, then the bar is all that holds her and the rack up
KNEEL = dict(hz=.90, hx=-.04, hyaw=44, syaw=4, hpitch=18, spitch=22, sroll=4, kpitch=42, kyaw=34, nfx=-.70, nfz=.30, nfa=70, nk=-40, ffx=.50, fk=16, wa=-93, wr=0, slip=0, nel=-150, open=0, fel=-150)
_f = [(8, pose(hz=1.36, hx=-.22, hyaw=50, syaw=26, hpitch=-14, spitch=-18, sroll=-12, kpitch=-30, kyaw=42, nfx=-.78, ffx=.40, ffz=.36, ffa=-26, hand=(-1.02, 2.30), far=(.56, 2.36), open=1, wa=-176, slip=.06, cr=-40, cw=30, nel=170, fel=-40)),
      (10, pose(KNEEL, hz=.86, spitch=28, kpitch=56, hand=(.46, 1.30), deep=-.50, far=(.44, .96), wide=.20))]
_n = [(16, _f[1][1]),
      (15, pose(KNEEL, hz=.905, spitch=17, kpitch=24, kroll=10, hand=(.46, 1.30), deep=-.50, far=(.45, .99), wide=.20)),
      (15, pose(KNEEL, hz=.885, hx=-.06, spitch=21, kpitch=30, kroll=-8, kyaw=50, sroll=1, hand=(.46, 1.30), deep=-.50, far=(.43, .97), wide=.20))]
_all = play(_f + _n[1:], STAND)
drawn("stagger", _all[:2])
drawn("stunned", [(16, _all[1][1]), (15, _all[2][1]), (15, _all[3][1])], loop=True)
drawn("rise", play([
    (8, pose(hz=1.12, hx=.06, hyaw=40, syaw=0, hpitch=34, spitch=20, sroll=6, kpitch=12, kyaw=26, nfx=-.66, nfz=.16, nfa=26, ffx=.52, hand=(.52, 1.38), deep=-.52, far=(.52, 1.20), wide=.24, wa=-96, slip=-.08, nel=-150, fel=-150)),
    (5, pose(hz=1.31, hx=.00, hyaw=46, syaw=6, hpitch=18, spitch=10, sroll=2, kpitch=6, kyaw=26, nfx=-.66, nfa=14, ffx=.56, hand=(.30, 1.58), deep=-.58, far=(.56, 1.30), wide=.30, wa=-92, slip=-.04, nel=-160, fel=-120)),
    (8, pose(hz=1.42, hx=-.06, hyaw=50, syaw=12, hpitch=4, spitch=0, sroll=-4, kpitch=0, kyaw=30, nfx=-.66, ffx=.58, hand=(-.34, 1.60), deep=-.60, far=(.76, 1.66), open=1, wa=-70, slip=.02)),
], _all[3][1]))
