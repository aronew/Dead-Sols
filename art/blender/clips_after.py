"""Afterimage. He moves like water: low, long, never a straight line; the hips go first, the chest follows, the arm comes last, and coat,
sleeves and hair arrive when he is already somewhere else.

Every drawing is written as a pose of its own. What hangs loose is not posed: it is worked out here, on the whole stretch of time a move
takes, with the way the game carries him through the level in it (`way`), and written into the poses as points.
"""
import math

import numpy as np
from mathutils import Vector

import after as A
import rig
from rig import DEFAULT, Clip, periodic

CLIPS = {}
STEP = 4                                                # steps of the cloth in one tick

BASE = dict(hx=.05, hz=.93, hyaw=88, hpitch=11, spitch=5, syaw=6, kpitch=18, kyaw=50, kroll=0, nfx=-.92, nfy=-.02, nfz=.12, nfa=0, nt=165, nk=100, ffx=1.00, ffy=-.06, ffz=.12, ffa=0, ft=82, fk=70,
            nhx=-.88, nhz=-.47, nhy=-.08, nel=165, fhx=.68, fhz=-.55, fhy=-.12, fel=40, wa=-42, wy=0, lamp=1, wind=0, lift=0, flare=0, open=0, stream=0, sa=-40, wave=0, sway=0, spread=.4)


def pose(base=BASE, **k):
    return {**DEFAULT, **base, **k}


# ------------------------------------------------------------------ cloth and hair
def _numbers(T, P):
    M = {b: np.array(T[b]) for b in ("hips", "chest", "head", "uarmN", "uarmF", "farmN", "farmF")}
    for t in "NF":
        for b in ("thigh", "shin", "foot"):
            M[b + t] = np.array(T[b + t].translation)
    return M


RB = {b: np.linalg.inv(np.array(A.REST[b])) for b in ("hips", "chest", "head", "uarmN", "uarmF")}
SKIRT = np.array([[tuple(p) for p in A.strand(k)] for k in range(len(A.SKIRT))])
HAIR = np.array([[tuple(p) for p in A.lock(k)] for k in range(len(A.LOCKS))])
SLEEVE = {t: np.array([tuple(p) for p in A.mouth(t)]) for t in "NF"}


OVER = np.array([(1, .1), (1, .5), (.4, 1), (-1, .5), (-1, 0), (-1, 0), (-1, 0)])        # which side of a leg each strand slips to: to the front, up
WIDE = np.linalg.norm(np.diff(SKIRT, axis=0), axis=2) * 1.35 + .05
ROUND = np.array([(math.cos(math.radians(a)), math.sin(math.radians(a))) for a, _ in A.SKIRT])      # which way each strand hangs, seen from above: forward, to the far side
FAN = np.array([-26.0, -14, 6, 22, 12, -12, -36])
LONG = np.linalg.norm(np.diff(SKIRT, axis=1), axis=2)


def drape(M, P):
    """How the skirt of the coat would hang if he stood still like this: down, a little outward, and pushed out by the legs: the flap on the
    far side lies over its thigh and falls from the knee, the one on the near side stays behind its leg. -> the links of every strand"""
    fwd, lat = M["hips"][:3, 2] * (1, 1, 0), M["hips"][:3, 0] * (1, 1, 0)
    fwd, lat = fwd / np.linalg.norm(fwd), lat / np.linalg.norm(lat)
    slope = np.full(len(ROUND), .16 + P["flare"])
    for t, near in (("N", True), ("F", False)):
        d = M["shin" + t] - M["thigh" + t]
        z = max(-d[2], .22)
        f, l = d @ fwd / z, d @ lat / z
        if near:
            push = np.maximum(-f, 0) * np.maximum(-ROUND[:, 0], 0) ** 1.5
        else:
            n = max(math.hypot(f, l), 1e-6)
            push = (1 - P["open"]) * n * np.maximum((f * ROUND[:, 0] + l * ROUND[:, 1]) / n, 0) ** 3
        slope = np.maximum(slope, np.minimum(push, 2.6))
    out = []
    for i in range(LONG.shape[1]):
        s = slope * (1, 1, .85, .35)[i] + (0, 0, 0, .10)[i]
        d = (ROUND[:, :1] * fwd + ROUND[:, 1:] * lat) * s[:, None] + np.array([0, 0, -1.0])
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        if P["stream"]:                                    # or it streams out behind him, spread like a fan
            a = np.radians(P["sa"] + FAN + 20 * np.sin(math.tau * (P["wave"] - i * .24 - np.arange(len(FAN)) * .07)))
            e = np.stack([-np.cos(a), ROUND[:, 1] * lat[1] * P["spread"], np.sin(a)], 1)
            d = d * (1 - P["stream"]) + e / np.linalg.norm(e, axis=1, keepdims=True) * P["stream"]
            d /= np.linalg.norm(d, axis=1, keepdims=True)
        out.append(d * LONG[:, i:i + 1])
    return np.stack(out, 1)


def _go(M, pts):
    return pts @ M[:3, :3].T + M[:3, 3]


def _out(p, a, b, r0, r1, side):
    """Pushes points out of a limb, more to that side of it."""
    d = b - a
    u = np.clip(((p - a) @ d) / max(d @ d, 1e-9), 0, 1)[..., None]
    q, r = p - (a + u * d), r0 + (r1 - r0) * u
    l = np.linalg.norm(q, axis=-1, keepdims=True)
    w = q + side
    w /= np.maximum(np.linalg.norm(w, axis=-1, keepdims=True), 1e-6)
    b_ = np.sum(q * w, axis=-1, keepdims=True)                         # along that way to the surface
    far = -b_ + np.sqrt(np.maximum(b_ * b_ - l * l + r * r, 0))
    return np.where(l < r, p + w * far, p)


def _limit(d, ref, most):
    c = np.sum(d * ref, axis=1, keepdims=True)
    lim = math.cos(math.radians(most))
    side = d - ref * c
    side /= np.maximum(np.linalg.norm(side, axis=1, keepdims=True), 1e-6)
    return np.where(c < lim, ref * lim + side * math.sin(math.radians(most)), d)


def hang(at, times, end, way=lambda t: 0.0, before=60, loop=False):
    """at(t): the pose at a tick. Works out where everything loose is at each of `times`. way(t): how far he has been carried by then."""
    dt = 1 / (60 * STEP)
    out, want, n = {}, sorted(set(times)), 0
    chains = [dict(rest=SKIRT, on="hips", g=0.0, k=95.0, drag=8.0, bend=50), dict(rest=HAIR, on="head", g=1.2, k=230.0, drag=9.0, bend=26)]
    for c in chains:
        c["seg"] = np.linalg.norm(np.diff(c["rest"], axis=1), axis=2)
        c["p"] = None
    soft = {t: None for t in "NF"}
    t0 = -before if not loop else -3 * end
    for s in range(int((max(want) - t0) * STEP) + 1):
        t = t0 + s / STEP
        P = at(t % end if loop else max(t, 0.0))
        X = np.array([way(t) if (loop or t > 0) else 0.0, 0, 0])
        M = _numbers(rig.solve(P, A.D), P)
        gust = (.5 * math.sin(t * .23) + .5 * math.sin(t * .11 + 1.3)) * (1 - P["sway"])
        for c in chains:
            m = M[c["on"]] @ RB[c["on"]]
            goal = _go(m, c["rest"].reshape(-1, 3)).reshape(c["rest"].shape) + X
            if c["p"] is None:
                c["p"], c["v"] = goal.copy(), np.zeros_like(goal)
            p, v = c["p"], c["v"]
            v[:, 0], old = 0, p.copy()
            step = goal[:, :1] - p[:, :1]
            drag = c["drag"] + (34 * P["stream"] ** 2 if c["on"] == "hips" else 0)
            hold = (.15, .6, .72) if c["on"] == "head" else (.92 * P["stream"], .3, .55)
            p[:, 1:] += step * hold                        # hair is light: it goes up and down with him, mostly
            p[:, 0] = goal[:, 0]
            n_ = p.shape[1]
            if c["on"] == "hips":
                ways = drape(M, P)
            else:                                          # half of it follows the nod of the head, half stays as the wind has it
                f = m[:3, :3] @ np.array([1.0, 0, 0])
                y = math.atan2(f[1], f[0]) * .6
                turn = np.array([[math.cos(y), -math.sin(y), 0], [math.sin(y), math.cos(y), 0], [0, 0, 1]])
                ways = np.diff(goal, axis=1) * .4 + np.diff(HAIR, axis=1) @ turn.T * .6
            for i in range(1, n_):
                d = ways[:, i - 1]
                if i > 1:                                  # a lock or a hem also goes on the way the part before it has been bent
                    e, w0 = p[:, i - 1] - p[:, i - 2], ways[:, i - 2]
                    d = d + (e - w0) * .6 * c["seg"][:, i - 1:i] / c["seg"][:, i - 2:i - 1]
                a = (p[:, i - 1] + d - p[:, i]) * (c["k"] + (560 * P["stream"] ** 2 if c["on"] == "hips" else 0)) / (.5 + .5 * i) + step[:, 0] / dt * drag * (.5 if c["on"] == "head" else 0, 0, 0)
                a[:, 2] -= c["g"]
                a[:, 0] += P["wind"] * (.6 + .4 * i) + (gust * (.9 if c["on"] == "head" else .5)) * i * .5 - (3.0 if c["on"] == "head" else 0)
                a[:, 2] += P["lift"] * (.6 + .4 * i)
                if P["sway"]:                              # a breeze that runs through it once in a round
                    late = np.arange(p.shape[0]) * .06 + i * .12
                    a[:, 0] += P["sway"] * i * (2.2 if c["on"] == "hips" else 2.6) * np.sin(math.tau * (P["wave"] - late))
                    a[:, 2] += P["sway"] * i * (.8 if c["on"] == "hips" else 1.1) * np.sin(math.tau * (P["wave"] - late - .2))
                v[:, i] += (a - v[:, i] * drag) * dt
                p[:, i] = p[:, i] + v[:, i] * dt
            for _ in range(3):
                for i in range(1, n_):
                    d = p[:, i] - p[:, i - 1]
                    d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6)
                    if i > 1 or c["on"] == "head":         # cloth never folds back on itself
                        e = p[:, i - 1] - p[:, i - 2] if i > 1 else ways[:, 0]
                        d = _limit(d, e / np.linalg.norm(e, axis=1, keepdims=True), c["bend"])
                    if c["on"] == "head":
                        d = _limit(d, ways[:, i - 1] / np.linalg.norm(ways[:, i - 1], axis=1, keepdims=True), 20 + 8 * i)
                    p[:, i] = p[:, i - 1] + d * c["seg"][:, i - 1:i]
                if c["on"] == "hips":
                    q = p - X
                    for k in range(q.shape[0] - 1):        # it is one cloth: neighbours do not part
                        d = q[k + 1, 1:] - q[k, 1:]
                        l = np.linalg.norm(d, axis=1, keepdims=True)
                        d *= (np.minimum(l, WIDE[k, 1:, None]) - l) / np.maximum(l, 1e-6) * .5
                        q[k + 1, 1:] += d
                        q[k, 1:] -= d
                    over = OVER * (1 - P["open"]) + np.array([(-1.0, .1)]) * P["open"]
                    side = (over[:, :1] * M["hips"][:3, 2] + over[:, 1:] * np.array([0, 0, 1.0]) + M["hips"][:3, 0] * ROUND[:, 1:] * 2 * P["open"])[:, None, :] * .30
                    thin = 1 - .40 * P["open"]
                    for t_ in "NF":
                        wide = (.18, .215, .12) if t_ == "N" else (.17, .29, .16)
                        q[:, 1:] = _out(q[:, 1:], M["thigh" + t_], M["shin" + t_], wide[0] * thin, wide[1] * thin, side)
                        q[:, 1:] = _out(q[:, 1:], M["shin" + t_], M["foot" + t_], wide[1] * thin, wide[2] * thin, side)
                    q[:, 1:, 2] = np.maximum(q[:, 1:, 2], .05)
                    p[:] = q + X
            v[:, 1:] = (p - old)[:, 1:] / dt * .999 - step * hold / dt
        # the mouths of the sleeves: they sink, and swing after the arm
        for t_ in "NF":
            m = M["uarm" + t_] @ RB["uarm" + t_]
            m2 = M["farm" + t_]
            goal = _go(m, SLEEVE[t_])
            mid = goal.mean(0)
            goal = mid + (goal - mid) * 1.0 + (m2[:3, 1]) * .035
            low = np.clip((mid[2] - goal[:, 2]) / .16, -1, 1)
            hang_ = np.sqrt(max(0.0, 1 - (m[2, 2]) ** 2)) if True else 1
            goal[:, 2] -= (.03 + .13 * np.clip(low, 0, 1)) * (.35 + .65 * hang_)
            goal = goal + X
            if soft[t_] is None:
                soft[t_] = [goal.copy(), np.zeros_like(goal)]
            p, v = soft[t_]
            v += ((goal - p) * 900.0 - v * 26.0) * dt
            p += v * dt
            off = p - goal
            l = np.linalg.norm(off, axis=1, keepdims=True)
            p[:] = goal + off * np.minimum(1, .13 / np.maximum(l, 1e-6))
        while n < len(want) and t >= want[n] - 1e-6:
            got = {}
            for name, q in (("c", chains[0]["p"] - X), ("h", chains[1]["p"] - X)):
                for k in range(q.shape[0]):
                    for i in range(q.shape[1]):
                        got[f"{name}{k}{i}x"], got[f"{name}{k}{i}y"], got[f"{name}{k}{i}z"] = (float(v_) for v_ in q[k, i])
            for t_ in "NF":
                for i, q in enumerate(soft[t_][0] - X):
                    got[f"s{t_}{i}x"], got[f"s{t_}{i}y"], got[f"s{t_}{i}z"] = (float(v_) for v_ in q)
            out[want[n]] = got
            n += 1
    return out


def drawn(name, clips, loop=False, events=None):
    """A clip drawing by drawing: [(ticks, pose)]"""
    times, t = [], 0
    for d, _ in clips:
        times.append((t, d))
        t += d
    find = {round(a, 3): p for (a, _), (_, p) in zip(times, clips)}
    at = lambda t: find.get(round(t, 3)) or clips[max(k for k, (s, _) in enumerate(times) if s <= max(t, 0) + 1e-6)][1]
    CLIPS[name] = Clip(name, [], times, loop=loop, func=at, events=events)


def between(keys):
    """The pose at any moment between the drawings, for the cloth."""
    ts = [k[0] for k in keys]

    def at(t):
        if t <= ts[0]:
            return keys[0][1]
        for (a, p), (b, q) in zip(keys, keys[1:]):
            if t <= b:
                u = (t - a) / max(b - a, 1e-6)
                return {k: p[k] + (q[k] - p[k]) * u for k in p}
        return keys[-1][1]
    return at


def play(drawings, start=None, way=lambda t: 0.0, loop=False, ahead=.5, exact=None, longer={}):
    """[(ticks, pose)] -> the same with everything loose in it. A drawing shows the moment it begins, or a little later (ahead)."""
    keys, times, t = [], [], 0
    for i, (d, p) in enumerate(drawings):
        keys.append((t, p))
        if i in longer:                                    # for the cloth this one lasts so long: it comes to rest in it
            d = longer[i]
        if not loop and d > 3:
            keys.append((t + d - 3, p))
        times.append(t + (0 if loop else d - 3 if i in longer else max(min(d * ahead, d - 3, 4), 0)))
        t += d
    if start:
        keys = [(-4, start)] + keys
        shift = 4
        keys = [(a + shift, p) for a, p in keys]
        got = hang(between(keys), [x + shift for x in times], t + shift, lambda s: way(s - shift))
        return [(d, {**p, **got[x + shift]}) for (d, p), x in zip(drawings, times)]
    if loop:
        keys.append((t, keys[0][1]))
    got = hang(exact or between(keys), times, t, way, loop=loop)
    return [(d, {**p, **got[x]}) for (d, p), x in zip(drawings, times)]


IDLE = pose()


def _idle(t):
    u = t / 64.0
    w = lambda late: math.sin(math.tau * (u - late))
    return pose(hz=.93 - .008 * w(.0), spitch=5 + 1.0 * w(.1), kpitch=18 + 1.5 * w(.2), nhz=-.47 + .014 * w(.2), fhz=-.55 + .010 * w(.25), wa=-42 + 1.5 * w(.3), sway=1, wave=u)


drawn("idle", play([(16, _idle(i * 16.0)) for i in range(4)], loop=True, exact=_idle), loop=True)

# ------------------------------------------------------------------ the walk: long and low, the hips stay level, the rest of him runs through like a wave
TICKS, DUTY, FRONT, BACK = 48.0, .58, .80, -.78         # a foot is on the ground for DUTY of the round, and goes from FRONT to BACK under him meanwhile
STRIDE = (FRONT - BACK) / DUTY / TICKS                  # cells he moves on in a tick of the drawings, so that no foot slides (Walker.stride)


def _flat(x, a):
    """The ankle over a foot that is planted at x and tipped: over its ball (a > 0) or its heel."""
    r = math.radians(abs(a))
    c, s = math.cos(r), math.sin(r)
    return (x + .19 - .19 * c + .12 * s, .19 * s + .12 * c, a) if a > 0 else (x - .09 + .09 * c - .12 * s, .09 * s + .12 * c, a)


def _foot(u):
    u %= 1.0
    if u < DUTY:
        x = FRONT + (BACK - FRONT) * u / DUTY
        a = -16 * max(1 - u / .07, 0) if u < .30 else 52 * max((u - .34) / (DUTY - .34), 0) ** 1.6
        return _flat(x, a)
    w = (u - DUTY) / (1 - DUTY)
    (x0, z0, a0), (x1, z1, a1) = _flat(BACK, 52), _flat(FRONT, -16)
    e = w * w * (3 - 2 * w)
    v = STRIDE * TICKS * (1 - DUTY) * .6                 # it leaves the ground and comes down as fast as the ground goes by
    x = x0 + (x1 - x0) * e - v * (w * (1 - w) ** 2 - w * w * (1 - w)) * .5
    z = z0 + (z1 - z0) * e + .13 * math.sin(math.pi * w) ** 1.2
    a = a0 + 14 * math.sin(math.pi * min(w * 2.2, 1)) + (a1 - a0) * min(w * 1.15, 1) ** 1.3
    return x, z, a


def _walk(t):
    u = t / TICKS
    nx, nz, na = _foot(u)
    fx, fz, fa = _foot(u + .5)
    w = lambda late, n=1: math.sin(math.tau * n * (u - late))
    return pose(hx=.02 + .015 * w(.1, 2), hz=.945 + .022 * w(.05, 2), hyaw=58 + 11 * w(.02), hroll=3 * w(.0), hpitch=13, spitch=9 + 2.5 * w(.12, 2), syaw=8 - 12 * w(.10), sroll=-3 * w(.08),
                kpitch=9 - 2 * w(.2, 2), kyaw=28 + 3 * w(.3), kroll=2 * w(.22),
                nfx=nx, nfz=nz, nfa=na, nfy=-.10, nt=24, nk=14, ffx=fx, ffz=fz, ffa=fa, ffy=.08, ft=18, fk=14,
                nhx=-.46 - .20 * w(.16), nhz=-.47 + .05 * w(.20, 2), nhy=-.16, nel=185,
                fhx=.50 + .13 * w(.14), fhz=-.56 + .035 * w(.26, 2), fhy=-.02, fel=-60, wa=-38 - 9 * w(.24), wy=4, open=1, stream=.85, sa=-39 + 7 * w(.2, 2), wave=2 * u)


drawn("walk", [(3, q) for _, q in play([(3, _walk(i * 3.0)) for i in range(16)], way=lambda t: STRIDE * t, loop=True, exact=_walk)], loop=True)

# ------------------------------------------------------------------ he turns through the front, low, the knife crosses under him. In the last drawing he already stands the other way round
_t0 = pose(hz=.89, hx=.02, hyaw=92, syaw=12, kyaw=112, kpitch=12, kroll=-8, hpitch=4, spitch=2, nfx=-.70, nt=140, ffx=.66, ft=90, fk=70, nhx=-.70, nhz=-.36, fhx=.52, fhz=-.58, fhy=-.34, wa=-70)
_t1 = pose(hz=.80, hx=-.02, hyaw=100, syaw=22, kyaw=142, kpitch=12, kroll=-5, hpitch=0, spitch=-3, nfx=-.62, nfz=.16, nfa=14, nt=140, ffx=.60, ft=80, fk=70, nhx=-.68, nhz=-.24, fhx=.24, fhz=-.68, fhy=-.22, fel=-10, wa=-124, flare=.35)
_t2 = pose(hz=.87, hx=-.05, hyaw=112, syaw=20, kyaw=144, kpitch=15, kroll=0, hpitch=-7, spitch=-6, nfx=-.86, nt=110, ffx=.78, ft=30, fk=80, nhx=-.70, nhz=-.40, nhy=-.02, fhx=-.12, fhz=-.62, fhy=-.34, fel=-20, wa=-152, flare=.25)
drawn("turn", play([(6, _t0), (5, _t1), (6, _t2)], IDLE))

# ------------------------------------------------------------------ the blow. One stretch of time, 87 ticks, cut into three clips
_w0 = pose(hz=1.02, hx=.10, hyaw=80, syaw=2, hpitch=2, spitch=-6, kpitch=4, kyaw=34, nfx=-.90, ffx=.98, nhx=-.70, nhz=-.30, fhx=.70, fhz=-.36, wa=-14, fel=-30)
_w1 = pose(hz=.86, hx=-.10, hyaw=88, syaw=14, hpitch=8, spitch=4, kpitch=12, kyaw=36, ffx=1.00, nhx=-.72, nhz=-.18, fhx=.40, fhz=-.60, fhy=-.30, wa=-50, fel=-20)
_low = dict(BASE, hz=.68, hx=-.26, hyaw=94, syaw=26, hpitch=12, spitch=10, kpitch=10, kyaw=30, nfx=-.92, ffx=1.00, nhx=-.64, nhz=.06, nhy=-.02, nel=150, fhx=.02, fhz=-.60, fhy=-.34, fel=-60, wa=-12, wy=4)
_w2 = pose(_low, hz=.66, wa=-26, fhz=-.63, nhz=.02)
_w3 = pose(_low, hz=.70, nhz=.10, wa=-16)
_w4 = pose(_low, hz=.71, hx=-.20, hpitch=16, spitch=12, kpitch=2, kyaw=22, fhx=.06, fhz=-.50, wa=-3, nhx=-.60, nhz=.24)
_w5 = pose(_low, hz=.64, hx=-.36, hyaw=98, syaw=32, hpitch=16, spitch=14, kpitch=2, kyaw=20, fhx=-.12, fhz=-.46, wa=0, nhx=-.54, nhz=.34, ffz=.16, ffa=-14)
_h0 = pose(hz=.74, hx=.06, hyaw=72, syaw=22, hpitch=24, spitch=14, kpitch=6, kyaw=18, nfx=-.94, nfa=16, nfz=.17, nt=60, nk=40, ffx=1.02, ffz=.24, ffa=-18, ft=40, fk=60, nhx=-.66, nhz=.04, fhx=.12, fhz=-.38, fhy=-.42, fel=-70, wa=-2, open=1, stream=.7, sa=-14, spread=.3)
_h1 = pose(hz=.76, hx=.42, hyaw=52, syaw=0, hpitch=34, spitch=14, kpitch=6, kyaw=14, nfx=-.98, nfa=44, nfz=.24, nt=30, nk=10, ffx=1.34, ffz=.30, ffa=-22, ft=20, fk=50, nhx=-.68, nhz=.10, fhx=.52, fhz=-.20, fhy=-.10, fel=-70, wa=-1, open=1, stream=1, sa=20, wave=.1, wind=0, spread=.3)
_hit = dict(BASE, hz=.62, hx=.56, hyaw=38, syaw=-14, hpitch=44, spitch=12, kpitch=4, kyaw=10, nfx=-1.02 + .18, nfa=52, nfz=.27, nt=20, nk=0, ffx=1.36, ffz=.12, ffa=0, ft=14, fk=50, nhx=-.66, nhz=.16, nhy=-.18, nel=120, fhx=.74, fhz=-.09, fhy=.02, fel=-80, wa=-1, wy=0, open=1, stream=1, sa=24, wave=.3, wind=0, spread=.3)
_h2 = pose(_hit)
_h3 = pose(_hit, hz=.555, hx=.60, hyaw=52, syaw=-6, hpitch=42, spitch=15, kpitch=16, kyaw=18, nhx=-.64, nhz=.02, fhz=-.14, wa=-5, sa=15, wave=.6, wind=0)
_h4 = pose(_hit, hz=.60, hx=.52, hyaw=58, syaw=-4, hpitch=36, spitch=14, kpitch=24, kyaw=22, nhx=-.56, nhz=-.40, fhx=.70, fhz=-.26, wa=-10, stream=.85, sa=4, wave=.9, wind=0)
_r0 = pose(hz=.76, hx=.20, hyaw=76, syaw=4, hpitch=18, spitch=8, kpitch=16, kyaw=32, nfx=-.92, nfa=14, nfz=.16, nt=120, nk=70, ffx=1.12, ffz=.18, ffa=-8, ft=50, nhx=-.68, nhz=-.50, fhx=.66, fhz=-.42, wa=-24)
_r1 = pose(hz=.90, hx=.07, hpitch=12, nhx=-.82, nhz=-.50, wa=-38)
WIND, CARRY = 41, 1.8


def _slide(t):
    u = min(max((t - WIND) / 5.0, 0), 1)
    return CARRY * (1 - (1 - u) ** 2) + .12 * min(max((t - WIND - 5) / 12, 0), 1)


_all = play([(3, _w0), (4, _w1), (6, _w2), (7, _w3), (12, _w4), (9, _w5), (2, _h0), (2, _h1), (7, _h2), (9, _h3), (14, _h4)], IDLE, _slide)
_all[5] = (60, _all[5][1])
_all[10] = (60, _all[10][1])
_back = play([(7, _r0), (5, _r1)], pose(_r0, hz=.66, hx=.40, open=0), longer={1: 8})
drawn("windup", _all[:6])
drawn("thrust", _all[6:11], events={"hit": 4})
drawn("recover", _back)

# ------------------------------------------------------------------ the blow of his picture: up high and down. Only light does this, so the lamp is missing
_o = dict(lamp=0)
_o0 = pose(hz=.84, hx=.10, hyaw=66, syaw=12, hpitch=18, spitch=8, kyaw=28, nfx=-.62, nfa=30, nfz=.19, nt=70, nk=30, ffx=.80, ffz=.16, ffa=-8, ft=40, fhx=.56, fhz=-.52, wa=-54, nhx=-.66, nhz=-.30, **_o)
_o1 = pose(hz=.96, hx=.10, hyaw=78, syaw=16, hpitch=4, spitch=-4, kyaw=30, nfx=-.66, nt=110, ffx=.74, ft=60, fhx=.70, fhz=.02, wa=38, nhx=-.66, nhz=-.46, **_o)
_o2 = pose(hz=1.06, hx=.06, hyaw=86, syaw=20, hpitch=-6, spitch=-10, kpitch=2, kyaw=32, nfx=-.66, nt=120, ffx=.66, ft=70, fhx=.40, fhz=.58, wa=78, nhx=-.70, nhz=-.28, **_o)
_o3 = pose(hz=1.10, hx=.02, hyaw=92, syaw=26, hpitch=-9, spitch=-14, kpitch=2, kyaw=32, nfx=-.66, nt=120, ffx=.62, ffz=.17, ffa=14, ft=70, fhx=.10, fhz=.66, wa=112, nhx=-.70, nhz=-.10, **_o)
_o4 = pose(hz=.92, hx=.16, hyaw=74, syaw=14, hpitch=10, spitch=2, kpitch=8, kyaw=26, nfx=-.66, nfa=12, nfz=.16, nt=100, ffx=.86, ffz=.26, ffa=-14, ft=50, fhx=.30, fhz=.60, wa=96, nhx=-.68, nhz=.04, **_o)
_o5 = pose(hz=.74, hx=.26, hyaw=58, syaw=0, hpitch=28, spitch=14, kpitch=14, kyaw=22, nfx=-.66, nfa=26, nfz=.18, nt=70, nk=40, ffx=1.04, ffz=.12, ft=40, fhx=.66, fhz=.10, wa=28, nhx=-.70, nhz=.02, **_o)
_o6 = pose(hz=.66, hx=.30, hyaw=52, syaw=-10, hpitch=36, spitch=20, kpitch=20, kyaw=20, nfx=-.66, nfa=34, nfz=.20, nt=60, nk=40, ffx=1.06, ft=40, fhx=.56, fhz=-.46, wa=-44, nhx=-.70, nhz=-.02, **_o)
_o7 = pose(hz=.62, hx=.32, hyaw=56, syaw=-14, hpitch=38, spitch=24, kpitch=26, kyaw=22, nfx=-.66, nfa=30, nfz=.19, nt=60, nk=40, ffx=1.06, ft=40, fhx=.48, fhz=-.40, wa=-50, nhx=-.64, nhz=-.34, **_o)
_o8 = pose(hz=.78, hx=.18, hyaw=74, syaw=0, hpitch=20, spitch=12, kpitch=18, kyaw=32, nfx=-.70, nt=120, ffx=1.02, ft=60, fhx=.58, fhz=-.58, wa=-56, nhx=-.70, nhz=-.48, **_o)
drawn("high", play([(3, _o0), (3, _o1), (3, _o2), (5, _o3), (2, _o4), (2, _o5), (6, _o6), (10, _o7), (14, _o8)], pose(**_o), lambda t: 0), events={"hit": 18})

# ------------------------------------------------------------------ hit
_a0 = pose(hz=.94, hx=-.14, hyaw=82, syaw=8, hpitch=-14, spitch=-14, kpitch=-26, kyaw=30, kroll=-12, nfx=-.88, ffx=.84, ffz=.22, ffa=-20, ft=50, nhx=-.66, nhz=-.16, fhx=.70, fhz=-.02, fel=-60, wa=36)
_a1 = pose(hz=.90, hx=-.06, hyaw=86, hpitch=-2, spitch=0, kpitch=8, kyaw=36, kroll=6, nfx=-.90, ffx=.92, nhx=-.72, nhz=-.36, fhx=.70, fhz=-.38, wa=-16)
drawn("hurt", play([(5, _a0), (7, _a1)], IDLE))
_b0 = pose(hz=.80, hx=-.20, hyaw=74, syaw=-6, hpitch=34, spitch=30, kpitch=52, kyaw=34, kroll=10, nfx=-.90, ffx=.90, nhx=-.40, nhz=-.56, fhx=.52, fhz=-.40, wa=-50)
_b1 = pose(hz=.87, hx=-.08, hyaw=82, hpitch=20, spitch=16, kpitch=34, kyaw=38, kroll=-4, nfx=-.91, ffx=.95, nhx=-.62, nhz=-.54, fhx=.58, fhz=-.56, wa=-54)
drawn("hurt2", play([(5, _b0), (7, _b1)], IDLE))
# broken: thrown open, then down on one knee, the knife is all that holds him up
_c0 = pose(hz=.88, hx=-.24, hyaw=86, syaw=14, hpitch=-22, spitch=-18, kpitch=-32, kyaw=36, kroll=-8, nfx=-.90, ffx=.72, ffz=.26, ffa=-24, ft=50, nhx=-.64, nhz=.20, fhx=.66, fhz=.18, fel=-60, wa=70)
_knee = dict(BASE, hz=.715, hx=.0, hyaw=70, syaw=6, hpitch=20, spitch=18, kpitch=38, kyaw=36, nfx=-.62, nfz=.225, nfa=62, nt=25, nk=-30, ffx=.52, ffz=.12, ft=45, fk=60, nhx=-.34, nhz=-.58, nhy=-.24, nel=165, fhx=.54, fhz=-.36, fhy=-.08, fel=35, wa=-84, open=.7, stream=.35, sa=-64)
_c1 = pose(_knee, hz=.69, hpitch=24, spitch=24, kpitch=50, fhz=-.24)
_s0, _s1, _s2 = pose(_knee), pose(_knee, hz=.73, spitch=13, kpitch=26, kroll=14, kyaw=48, sroll=3), pose(_knee, hz=.705, spitch=17, kpitch=32, kroll=-14, kyaw=22, sroll=-3)
_f = play([(6, _c0), (8, _c1), (14, _s0), (14, _s1), (14, _s2)], IDLE)
drawn("stagger", _f[:2])
drawn("stunned", play([(14, _s0), (14, _s1), (14, _s2)], loop=True), loop=True)
