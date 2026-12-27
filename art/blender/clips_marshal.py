"""Signal Marshal. Old and calm: he never hurries, and nothing he begins can be stopped. The hips go first, the chest follows, the blade
comes last and pulls him after it; coat, sleeves and hair arrive when he already stands still again.

What hangs loose is not posed: it is worked out here, on the whole stretch of time a move takes, and written into the poses as points.
The fan needs no drawing of its own: one drawing of him can hold while the plates go on (`cards`).
"""
import math

import numpy as np
from mathutils import Vector

import marshal_figure as A
import rig
from rig import DEFAULT, Clip

CLIPS = {}
ANKLE, TOE, HEEL = .13, .29, .115                      # height of the ankle; toe and heel as far from it
AIR = .30                                               # a heavy coat: the air he walks through moves it only so much
STEP = 4                                                # steps of the cloth in one tick
FAN = ("fo", "fa", "fw", "fs")

BASE = dict(swap=0, hx=.0, hz=1.385, hyaw=50, hpitch=0, hroll=0, spitch=1, syaw=12, sroll=0, kpitch=0, kyaw=30, kroll=0,
            nfx=-.31, nfy=-.12, nfz=.13, nfa=0, nt=70, nk=60, ffx=.31, ffy=.08, ffz=.13, ffa=0, ft=16, fk=20,
            nhx=-.46, nhz=-.78, nhy=-.30, nel=175, fhx=.62, fhz=.0, fhy=.12, fel=-85, wa=-80, wy=0,
            fo=1, fa=0, fw=0, fs=0, wind=0, lift=0, flare=0, stream=0, sa=-40, wave=0, sway=0, spread=.4, open=0)


def pose(base=BASE, **k):
    P = {**DEFAULT, **base, **k}
    for f in "nf":                                         # a tipped foot stands on its toe or its heel, never in the floor
        a = math.radians(P[f + "fa"])
        P[f + "fz"] = max(P[f + "fz"], (TOE if a > 0 else HEEL) * abs(math.sin(a)) + ANKLE * math.cos(a))
    return P


def _mid(P):
    T = rig.solve(P, A.D)
    return T, T["chest"] @ Vector((0, A.D["sh_up"], 0))


SECOND = -.24                                           # where the near hand holds, along the blade from the far one


def hold(P, at=None, near=False, second=SECOND):
    """at: where the far hand closes round the grip, in the world (x, z) or (x, z, y). near: the other hand holds it as well."""
    P = dict(P)
    if P.get("swap", 0) > .5:                              # the blade in the near hand, `near`: the far one holds it as well
        P["nhx"], P["nhz"] = at[0] - P["hx"], at[1] - 2.0
        for _ in range(8):
            T, mid = _mid(P)
            w = T["weapon"].translation
            P["nhx"] += at[0] - w.x
            P["nhz"] += at[1] - w.z
            P["nhy"] += at[2] - w.y
        for _ in range(8 if near else 0):
            T, mid = _mid(P)
            to = T["weapon"] @ Vector((0, second, 0)) - T["handF"].col[1].xyz * A.D["hand"] * .6 - mid
            P["fhx"], P["fhz"], P["fhy"] = to.x, to.z, to.y
        return P
    if at:
        P["fhx"], P["fhz"] = at[0] - P["hx"], at[1] - 2.0
        for _ in range(8):
            T, mid = _mid(P)
            w = T["weapon"].translation
            P["fhx"] += at[0] - w.x
            P["fhz"] += at[1] - w.z
            if len(at) > 2:
                P["fhy"] += at[2] - w.y
    if near:
        for _ in range(8):
            T, mid = _mid(P)
            goal = T["weapon"] @ Vector((0, second, 0))
            h = T["handN"]
            to = goal - h.col[1].xyz * A.D["hand"] * .6 - mid
            P["nhx"], P["nhz"], P["nhy"] = to.x, to.z, to.y
    return P


def short(P):
    """How far the hands stay away from where they should be (an arm that is too short)."""
    T, mid = _mid(P)
    out = []
    for t in "NF":
        k = t.lower()
        goal = mid + Vector((P[k + "hx"], P[k + "hy"], P[k + "hz"]))
        out.append(round((goal - T["hand" + t].translation).length, 3))
    return out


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
ROUND = np.array([(math.cos(math.radians(a)), math.sin(math.radians(a))) for a, _ in A.SKIRT])      # which way each strand hangs, seen from above: forward, to the far side
WIDE = np.linalg.norm(np.diff(SKIRT, axis=0), axis=2) * 1.25 + .05
SPREAD = np.array([-34.0, -24, -8, 8, 22, 10, -6, -22, -34])
OUTER = np.array([.50, .42, .32, .32, .42, .46, .40, .30, .36])      # how far each strand stands off when he does nothing
LONG = np.linalg.norm(np.diff(SKIRT, axis=1), axis=2)


def drape(M, P):
    """How the skirt of the coat would hang if he stood still like this: down, a little outward, and pushed out by the legs, each on its own side."""
    fwd, lat = M["hips"][:3, 2] * (1, 1, 0), M["hips"][:3, 0] * (1, 1, 0)
    fwd, lat = fwd / np.linalg.norm(fwd), lat / np.linalg.norm(lat)
    slope = np.maximum(OUTER + P["flare"], .02)
    for t, sd in (("N", -1), ("F", 1)):
        d = M["shin" + t] - M["thigh" + t]
        z = max(-d[2], .22)
        f, l = d @ fwd / z, d @ lat / z
        n = max(math.hypot(f, l), 1e-6)
        mine = np.clip(.65 + sd * ROUND[:, 1] * 1.3, 0, 1)
        slope = np.maximum(slope, np.minimum(mine * n * np.maximum((f * ROUND[:, 0] + l * ROUND[:, 1]) / n, 0) ** 2, 2.4))
    out = []
    for i in range(LONG.shape[1]):
        s = slope * (1, .95, .7, .35)[i] + (0, 0, .02, .06)[i]
        d = (ROUND[:, :1] * fwd + ROUND[:, 1:] * lat) * s[:, None] + np.array([0, 0, -1.0])
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        if P["stream"]:                                    # or it streams out behind him, spread like a fan
            a = np.radians(P["sa"] + SPREAD + 16 * np.sin(math.tau * (P["wave"] - i * .22 - np.arange(len(SPREAD)) * .06)))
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
    chains = [dict(rest=SKIRT, on="hips", g=0.0, k=125.0, drag=8.5, bend=30), dict(rest=HAIR, on="head", g=1.0, k=240.0, drag=9.0, bend=26)]
    for c in chains:
        c["seg"] = np.linalg.norm(np.diff(c["rest"], axis=1), axis=2)
        c["p"] = None
    soft = {t: None for t in "NF"}
    t0 = -before if not loop else -3 * end
    for s in range(int((max(want) - t0) * STEP) + 1):
        t = t0 + s / STEP
        P = at(t % end if loop else max(t, 0.0))
        X = np.array([way(t) * AIR if (loop or t > 0) else 0.0, 0, 0])
        M = _numbers(rig.solve(P, A.D), P)
        gust = (.5 * math.sin(t * .23) + .5 * math.sin(t * .11 + 1.3)) * (1 - min(P["sway"], 1))
        for c in chains:
            m = M[c["on"]] @ RB[c["on"]]
            goal = _go(m, c["rest"].reshape(-1, 3)).reshape(c["rest"].shape) + X
            if c["p"] is None:
                c["p"], c["v"] = goal.copy(), np.zeros_like(goal)
            p, v = c["p"], c["v"]
            v[:, 0], old = 0, p.copy()
            step = goal[:, :1] - p[:, :1]
            drag = c["drag"] + (34 * P["stream"] ** 2 if c["on"] == "hips" else 0)
            keep = (.15, .6, .72) if c["on"] == "head" else (.92 * P["stream"], .3, .55)
            p[:, 1:] += step * keep                        # hair is light: it goes up and down with him, mostly
            p[:, 0] = goal[:, 0]
            n_ = p.shape[1]
            if c["on"] == "hips":
                ways = drape(M, P)
            else:                                          # half of it follows the nod of the head, half stays as the wind has it
                f = m[:3, :3] @ np.array([1.0, 0, 0])
                y = math.atan2(f[1], f[0]) * .6
                turn = np.array([[math.cos(y), -math.sin(y), 0], [math.sin(y), math.cos(y), 0], [0, 0, 1]])
                ways = np.diff(goal, axis=1) * .55 + np.diff(HAIR, axis=1) @ turn.T * .45
            for i in range(1, n_):
                d = ways[:, i - 1]
                if i > 1:                                  # a lock or a hem also goes on the way the part before it has been bent
                    e, w0 = p[:, i - 1] - p[:, i - 2], ways[:, i - 2]
                    d = d + (e - w0) * .6 * c["seg"][:, i - 1:i] / c["seg"][:, i - 2:i - 1]
                a = (p[:, i - 1] + d - p[:, i]) * (c["k"] + (560 * P["stream"] ** 2 if c["on"] == "hips" else 0)) / (.5 + .5 * i) + step[:, 0] / dt * drag * (.5 if c["on"] == "head" else 0, 0, 0)
                a[:, 2] -= c["g"]
                a[:, 0] += P["wind"] * (.6 + .4 * i) + (gust * (.9 if c["on"] == "head" else .5)) * i * .5 - (2.0 if c["on"] == "head" else 0)
                a[:, 2] += P["lift"] * (.6 + .4 * i)
                if P["sway"]:                              # a breeze that runs through it once in a round
                    late = np.arange(p.shape[0]) * .06 + i * .12
                    a[:, 0] += P["sway"] * i * (2.0 if c["on"] == "hips" else 2.6) * np.sin(math.tau * (P["wave"] - late))
                    a[:, 2] += P["sway"] * i * (.6 if c["on"] == "hips" else 1.1) * np.sin(math.tau * (P["wave"] - late - .2))
                v[:, i] += (a - v[:, i] * drag) * dt
                p[:, i] = p[:, i] + v[:, i] * dt
            for _ in range(3):
                for i in range(1, n_):
                    d = p[:, i] - p[:, i - 1]
                    d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6)
                    if i > 1 or c["on"] == "head":         # cloth never folds back on itself
                        e = p[:, i - 1] - p[:, i - 2] if i > 1 else ways[:, 0]
                        d = _limit(d, e / np.linalg.norm(e, axis=1, keepdims=True), c["bend"])
                    if c["on"] == "hips":                  # heavy cloth: it flies out, but hardly ever up
                        d[:, 2] = np.minimum(d[:, 2], (-.72, -.55, -.38, -.22)[i - 1] + .02 * P["lift"])
                        d /= np.linalg.norm(d, axis=1, keepdims=True)
                    if c["on"] == "head":
                        d = _limit(d, ways[:, i - 1] / np.linalg.norm(ways[:, i - 1], axis=1, keepdims=True), 18 + 7 * i)
                    p[:, i] = p[:, i - 1] + d * c["seg"][:, i - 1:i]
                if c["on"] == "hips":
                    q = p - X
                    for k in range(q.shape[0] - 1):        # it is one cloth: neighbours do not part
                        d = q[k + 1, 1:] - q[k, 1:]
                        l = np.linalg.norm(d, axis=1, keepdims=True)
                        d *= (np.minimum(l, WIDE[k, 1:, None]) - l) / np.maximum(l, 1e-6) * .5
                        q[k + 1, 1:] += d
                        q[k, 1:] -= d
                    side = (ROUND[:, :1] * M["hips"][:3, 2] + ROUND[:, 1:] * M["hips"][:3, 0])[:, None, :] * .35
                    for t_ in "NF":
                        q[:, 1:] = _out(q[:, 1:], M["thigh" + t_], M["shin" + t_], .19, .215, side)
                        q[:, 1:] = _out(q[:, 1:], M["shin" + t_], M["foot" + t_], .215, .13, side)
                    q[:, 1:, 2] = np.maximum(q[:, 1:, 2], .05)
                    p[:] = q + X
            v[:, 1:] = (p - old)[:, 1:] / dt * .999 - step * keep / dt
        # the mouths of the sleeves: they sink, and swing after the arm
        for t_ in "NF":
            m = M["uarm" + t_] @ RB["uarm" + t_]
            m2 = M["farm" + t_]
            goal = _go(m, SLEEVE[t_])
            goal = goal + (m2[:3, 1]) * .045
            mid = goal.mean(0)
            low = np.clip((mid[2] - goal[:, 2]) / .16, -1, 1)
            goal[:, 2] -= (.02 + .11 * np.clip(low, 0, 1)) * (.30 + .70 * np.sqrt(max(0.0, 1 - (m[2, 2]) ** 2)))
            goal = goal + X
            if soft[t_] is None:
                soft[t_] = [goal.copy(), np.zeros_like(goal)]
            p, v = soft[t_]
            v += ((goal - p) * 900.0 - v * 26.0) * dt
            p += v * dt
            off = p - goal
            l = np.linalg.norm(off, axis=1, keepdims=True)
            p[:] = goal + off * np.minimum(1, .11 / np.maximum(l, 1e-6))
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


def cards(drawings, every, fan):
    """Cuts every drawing into pieces of about so many ticks and lets the fan go on in them. fan(t): its numbers t ticks after the first drawing begins."""
    out, t = [], 0
    for d, p in drawings:
        n = max(round(d / every), 1)
        cut = [round(d * (i + 1) / n) - round(d * i / n) for i in range(n)]
        for c in cut:
            out.append((c, {**p, **fan(t)}))
            t += c
    return out


def curve(*keys):
    """(tick, fo, fa, fw, fs), ...: the fan between them, eased."""
    def at(t):
        if t <= keys[0][0]:
            k = keys[0]
            return dict(zip(FAN, k[1:]))
        for a, b in zip(keys, keys[1:]):
            if t <= b[0]:
                u = (t - a[0]) / (b[0] - a[0])
                u = u * u * (3 - 2 * u)
                return {n: x + (y - x) * u for n, x, y in zip(FAN, a[1:], b[1:])}
        return dict(zip(FAN, keys[-1][1:]))
    return at


# ------------------------------------------------------------------ he stands: the blade planted before him, the fan open
PLANT = (.80, 2.02, .14)
TICK = 8                                                # so often the fan moves while he holds a drawing


def _idle(u):
    w = lambda late: math.sin(math.tau * (u - late))
    return hold(pose(hz=1.385 - .010 * w(.0), spitch=1 - 1.4 * w(.05), hpitch=.4 * w(.1), kpitch=1.2 * w(.18), nhz=-.78 + .012 * w(.1), nhx=-.46 + .01 * w(.2), sway=.22, wave=u), PLANT)


IDLE = _idle(0.0)
_i = play([(24, _idle(i / 4)) for i in range(4)], loop=True, exact=lambda t: _idle(t / 96))
_i[2] = (24, _i[0][1])                                  # three drawings: in, full, back by the first, out
_breath = lambda t: dict(fo=1 + .012 * math.sin(math.tau * t / 96), fa=1.6 * math.sin(math.tau * (t / 96 - .10)), fw=2.4 * math.sin(math.tau * (t / 96 - .22)), fs=0)
drawn("idle", cards(_i, TICK, _breath), loop=True)

# ------------------------------------------------------------------ the walk: upright, heavy, even. The blade lies on the far shoulder, the fan is folded
TICKS, DUTY, FRONT, BACK = 64.0, .60, .64, -.68         # a foot is on the ground for DUTY of the round, and goes from FRONT to BACK under him meanwhile
STRIDE = (FRONT - BACK) / DUTY / TICKS                  # cells he moves on in a tick of the drawings, so that no foot slides (Walker.stride)


def _flat(x, a):
    """The ankle over a foot that is planted at x and tipped: over its ball (a > 0) or its heel."""
    r = math.radians(abs(a))
    c, s = math.cos(r), math.sin(r)
    return (x + TOE - TOE * c + ANKLE * s, TOE * s + ANKLE * c, a) if a > 0 else (x - HEEL + HEEL * c - ANKLE * s, HEEL * s + ANKLE * c, a)


def _foot(u):
    u %= 1.0
    if u < DUTY:
        x = FRONT + (BACK - FRONT) * u / DUTY
        a = -20 * max(1 - u / .08, 0) if u < .30 else 46 * max((u - .36) / (DUTY - .36), 0) ** 1.6
        return _flat(x, a)
    w = (u - DUTY) / (1 - DUTY)
    (x0, z0, a0), (x1, z1, a1) = _flat(BACK, 46), _flat(FRONT, -20)
    e = w * w * (3 - 2 * w)
    v = STRIDE * TICKS * (1 - DUTY) * .6                 # it leaves the ground and comes down as fast as the ground goes by
    x = x0 + (x1 - x0) * e - v * (w * (1 - w) ** 2 - w * w * (1 - w)) * .5
    z = z0 + (z1 - z0) * e + .10 * math.sin(math.pi * w) ** 1.2
    a = a0 + 12 * math.sin(math.pi * min(w * 2.2, 1)) + (a1 - a0) * min(w * 1.15, 1) ** 1.3
    return x, z, a


def _walk(t):
    u = t / TICKS
    nx, nz, na = _foot(u)
    fx, fz, fa = _foot(u + .5)
    w = lambda late, n=1: math.sin(math.tau * n * (u - late))
    P = pose(hx=.02 + .012 * w(.1, 2), hz=1.335 - .026 * w(-.02, 2), hyaw=40 + 8 * w(.02), hroll=3.0 * w(.0), hpitch=4, spitch=3 + 1.6 * w(.12, 2), syaw=10 - 11 * w(.08), sroll=-2.5 * w(.08),
             kpitch=2 - 1.2 * w(.2, 2), kyaw=24 + 2 * w(.3),
             nfx=nx, nfz=nz, nfa=na, nfy=-.10, nt=20, nk=12, ffx=fx, ffz=fz, ffa=fa, ffy=.08, ft=14, fk=12,
             nhx=-.30 - .24 * w(.12), nhz=-.77 + .035 * w(.20, 2), nhy=-.30, nel=188, fel=-75, wa=157 + 1.8 * w(.10, 2))
    return hold(P, (P["hx"] + .62 + .02 * w(.10), 2.06 - .024 * w(.06, 2), .30))


_fold = lambda t: dict(fo=.03 + .02 * math.sin(math.tau * (2 * t / TICKS - .3)), fa=2.5 * math.sin(math.tau * (2 * t / TICKS - .22)), fw=0, fs=0)
drawn("walk", [(4, {**q, **_fold(i * 4.0)}) for i, (_, q) in enumerate(play([(4, _walk(i * 4.0)) for i in range(16)], way=lambda t: STRIDE * t, loop=True, exact=_walk))], loop=True)
CARRY = hold(pose(hz=1.365, hyaw=44, wa=157, fel=-75, nhx=-.38, fo=.03), (.63, 2.08, .30))      # standing with it on the shoulder

# ------------------------------------------------------------------ up on the shoulder, and back again when it plays backwards
_l0 = hold(pose(hz=1.30, hx=.10, hyaw=44, syaw=4, hpitch=8, spitch=8, kpitch=8, kyaw=26, wa=-64, nhx=-.52, nhz=-.72, fel=-60), (.90, 1.80, .12))
_l1 = hold(pose(hz=1.27, hx=.02, hyaw=50, syaw=14, hpitch=3, spitch=2, kpitch=6, kyaw=28, wa=-14, nhx=-.58, nhz=-.66, fel=-70), (.70, 1.52, .0))
_l2 = hold(pose(hz=1.34, hx=-.05, hyaw=54, syaw=16, hpitch=-3, spitch=-6, kpitch=0, kyaw=30, wa=62, nhx=-.56, nhz=-.70, fel=-80), (.62, 1.94, .05))
_l3 = hold(pose(hz=1.385, hx=-.03, hyaw=50, syaw=12, hpitch=-1, spitch=-2, kpitch=-2, kyaw=28, wa=122, nhx=-.44, nhz=-.77, fel=-80), (.62, 2.12, .28))
_f = curve((0, 1, 0, 0, 0), (4, 1, -4, 6, 0), (18, .03, 3, 0, 0))
drawn("lift", cards(play([(5, _l0), (4, _l1), (4, _l2), (5, _l3)], IDLE), 3, _f))

# ------------------------------------------------------------------ he turns through the front, the blade goes over his head. In the last drawing he already looks the other way
_t0 = hold(pose(hz=1.33, hyaw=64, syaw=14, kyaw=66, kpitch=4, hpitch=2, wa=122, nfx=-.30, nt=90, ffx=.28, ft=40, fk=40, nhx=-.44, nhz=-.60, nel=200, fel=-60), (.56, 2.06, .10))
_t1 = hold(pose(hz=1.36, hyaw=88, syaw=6, kyaw=106, kpitch=4, hpitch=0, spitch=0, wa=92, nfx=-.27, nt=112, nk=80, ffx=.27, ft=66, fk=60, fel=-60, nel=200), (.38, 1.86, -.34), near=True)
_t2 = hold(pose(hz=1.36, hyaw=112, syaw=4, kyaw=144, kpitch=4, hpitch=0, spitch=0, wa=76, nfx=-.28, nt=140, nk=120, ffx=.26, ft=104, fk=90, swap=1, fel=-20, nel=240), (-.42, 1.88, -.30), near=True)
_t3 = hold(pose(hz=1.35, hyaw=132, syaw=8, kyaw=152, kpitch=2, wa=32, nfx=-.29, nt=166, nk=150, ffx=.28, ft=126, fk=120, swap=1, fhx=.42, fhz=-.72, fhy=-.34, fel=0, nel=-105), (-.60, 2.18, .30))
_f = curve((0, .03, 0, 0, 0), (10, .10, 8, 6, 0), (22, .10, 22, 0, 0), (30, .03, 28, 0, 0))
drawn("turn", cards(play([(7, _t0), (7, _t1), (8, _t2), (8, _t3)], CARRY), 4, _f))

# ------------------------------------------------------------------ the blow. Tick 0 is where he takes the grip with both hands; the blade is in the floor at 46
_top = dict(BASE, hyaw=48, syaw=14, fel=60, nel=195, nfx=-.40, nt=62, ffx=.36, ft=10)
_w0 = hold(pose(_top, hz=1.29, hx=-.02, hpitch=5, spitch=6, kpitch=6, kyaw=24, wa=152, fel=-60, nel=-60), (.44, 2.02, .20), near=True)
_w1 = hold(pose(_top, hz=1.32, hx=-.02, hpitch=0, spitch=0, kpitch=2, kyaw=26, wa=136, fel=-30, nel=-20), (.46, 2.26, .14), near=True)
_w2 = hold(pose(_top, hz=1.39, hx=-.02, hpitch=-3, spitch=-5, kpitch=-3, kyaw=26, wa=112, fel=20, nel=40), (.32, 2.62, .06), near=True)
_w3 = hold(pose(_top, hz=1.40, hx=-.07, hpitch=-5, spitch=-9, kpitch=-2, kyaw=24, wy=14, wa=121, ffx=.42, ffz=.20, ffa=-14), (-.06, 2.74, .04), near=True)
_w4 = hold(pose(_top, hz=1.36, hx=-.12, hyaw=52, hpitch=-5, spitch=-10, kpitch=3, kyaw=22, wy=14, wa=133, nfx=-.42, ffx=.52, ffz=.13), (-.26, 2.66, .06), near=True)
_w5 = hold(pose(_top, hz=1.33, hx=-.16, hyaw=54, syaw=17, hpitch=-5, spitch=-11, kpitch=6, kyaw=20, wy=14, wa=140, nfx=-.42, ffx=.52, ffz=.13), (-.33, 2.62, .06), near=True)
_w6 = hold(pose(_top, hz=1.29, hx=-.21, hyaw=57, syaw=20, hpitch=-5, spitch=-12, kpitch=8, kyaw=18, wy=14, wa=148, nfx=-.42, ffx=.52, ffz=.17, ffa=-12), (-.40, 2.56, .06), near=True)
WIND, LAND = 42, 46
TIP = (2.38, -.10)                                      # the corner of the blade, in the floor. It does not move any more until he tears it out


def stuck(P, wa, near=True, y=.06, tip=None):
    r, TIP = math.radians(wa), tip or globals()["TIP"]
    long = A.D["blade"] * math.cos(math.radians(P["wy"]))
    return hold({**P, "wa": wa}, (TIP[0] - long * math.cos(r), TIP[1] - long * math.sin(r), y), near=near)


_low = dict(BASE, hyaw=30, syaw=-6, kyaw=14, nfx=-.74, nfa=38, nfz=.235, nt=26, nk=0, ffx=.80, ffz=.13, ft=8, fk=40, fel=-50, nel=-70)
_s0 = hold(pose(_low, hz=1.24, hx=.02, hyaw=46, syaw=16, hpitch=4, spitch=-8, kpitch=8, kyaw=16, wy=14, wa=156, nfx=-.50, nfa=14, nfz=.17, nk=20, ffx=.76, ffz=.26, ffa=-16, fel=70, nel=190), (-.10, 2.56, .06), near=True)
_s1 = hold(pose(_low, hz=1.17, hx=.24, hyaw=34, syaw=0, hpitch=20, spitch=10, kpitch=2, wa=30, nfx=-.66, nfa=30, nfz=.21, ffx=.86, ffz=.19, ffa=-10, fel=-60, nel=-60), (1.12, 1.90, .02), near=True)
_s2 = stuck(pose(_low, flare=.15, wind=-4, hz=1.02, hx=.10, hpitch=22, spitch=17, kpitch=12, kyaw=12), -37)
_s3 = stuck(pose(_low, flare=.75, wind=-26, hz=.955, hx=.07, hpitch=25, spitch=21, kpitch=26, kyaw=16), -37.5)
_s4 = stuck(pose(_low, flare=.5, wind=-14, hz=1.01, hx=.07, hyaw=34, hpitch=22, spitch=19, kpitch=20, kyaw=18, nfa=32, nfz=.215), -38)
_p0 = stuck(pose(_low, flare=.2, wind=-5, hz=1.08, hx=.24, hyaw=38, syaw=-2, hpitch=24, spitch=20, kpitch=28, kyaw=20, nfx=-.70, nfa=28, nfz=.20), -42)      # he leans on it,
_p1 = stuck(pose(_low, hz=1.03, hx=.06, hyaw=40, syaw=0, hpitch=18, spitch=14, kpitch=12, kyaw=18, nfx=-.70, nfa=18, nfz=.175), -40)       # and pulls
# everything goes to the lamp: the near fist to his ribs, the head down, the coat in. The other hand never leaves the blade
_c = dict(_low, hyaw=50, syaw=8, nel=170, fel=-60, nfx=-.66)
_c0 = stuck(pose(_c, hz=1.13, hx=.24, hpitch=16, spitch=15, kpitch=24, kyaw=24, nfa=22, nfz=.19, nhx=-.26, nhz=-.52, nhy=-.36), -45, near=False)
_c1 = stuck(pose(_c, hz=1.10, hx=.22, hyaw=54, syaw=12, hpitch=17, spitch=20, kpitch=36, kyaw=30, nfa=22, nfz=.19, nhx=-.22, nhz=-.42, nhy=-.40, flare=-.14), -45.5, near=False)
_c2 = stuck(pose(_c, hz=1.05, hx=.19, hyaw=58, syaw=15, hpitch=17, spitch=25, kpitch=47, kyaw=36, nfa=22, nfz=.19, nhx=-.19, nhz=-.35, nhy=-.42, flare=-.22), -45, near=False)
_c3 = stuck(pose(_c, hz=1.01, hx=.16, hyaw=61, syaw=17, hpitch=17, spitch=28, kpitch=54, kyaw=40, nfa=22, nfz=.19, nhx=-.17, nhz=-.31, nhy=-.43, flare=-.26), -44, near=False)
# and the pulse throws it all open
_b = dict(_low, hyaw=56, syaw=10, nfx=-.62, nfa=0, nfz=.13, nt=60, nk=40, fel=-50, nel=200)
_b0 = stuck(pose(_b, wy=12, hz=1.20, hx=.10, hpitch=-6, spitch=-14, kpitch=-22, kyaw=26, nhx=-.72, nhz=-.30, nhy=-.24, nel=240, flare=1.9, lift=22, wind=-8), -44, near=False)
_b1 = stuck(pose(_b, wy=12, hz=1.25, hx=.10, hpitch=-7, spitch=-15, kpitch=-25, kyaw=24, nhx=-.84, nhz=-.06, nhy=-.18, nel=240, flare=1.5, lift=12, wind=-6), -45, near=False)
_b2 = stuck(pose(_b, wy=12, hz=1.23, hx=.14, hpitch=2, spitch=-2, kpitch=-4, kyaw=24, nhx=-.62, nhz=-.52, nhy=-.30, flare=.10), -46, near=False)
# he tears it out and sets it up before him again
_e0 = stuck(pose(_low, hz=1.12, hx=.28, hyaw=40, syaw=-2, hpitch=18, spitch=14, kpitch=16, kyaw=20, nfx=-.60, nfa=20, nfz=.18, ffx=.74), -44)
_e1 = hold(pose(_low, wind=10, lift=-10, hz=1.16, hx=-.06, hyaw=48, syaw=8, hpitch=0, spitch=-4, kpitch=4, kyaw=22, nfx=-.52, nfa=0, nfz=.13, nt=50, ffx=.60, ffz=.18, ffa=-12, wa=-20, fel=-80, nel=-110), (.62, 1.50, .04), near=True)
_e2 = hold(pose(wind=16, lift=-16, hz=1.34, hx=.0, hyaw=48, syaw=8, hpitch=3, spitch=3, kpitch=5, kyaw=26, nfx=-.42, ffx=.36, wa=-66, nhx=-.40, nhz=-.68, nhy=-.36, fel=-70), (.86, 1.96, .12))

# The whole stretch in one piece: the cloth knows nothing of clips
_line = [(4, _w0), (4, _w1), (5, _w2), (6, _w3), (8, _w4), (7, _w5), (8, _w6), (2, _s0), (2, _s1), (4, _s2), (6, _s3), (10, _s4), (6, _p0), (6, _p1), (12, _c0), (12, _c1), (12, _c2), (12, _c3),
         (3, _b0), (9, _b1), (12, _b2), (8, _e0), (6, _e1), (8, _e2)]
_all = play(_line, CARRY)
_at = [sum(d for d, _ in _line[:i]) for i in range(len(_line) + 1)]
_f = curve((0, .03, 0, 0, 0), (8, .06, -6, 0, 0), (24, 1.03, -4, 14, 0), (32, 1, 0, -4, 0), (42, 1, 4, 3, 0), (44, 1, 12, 16, 0), (47, 1.0, -14, -20, 0), (52, .98, 6, 10, 2), (58, 1, -3, -5, 0), (66, 1, 0, 0, 0), (78, 1, 0, 0, 0),
           (82, 1.02, -2, 4, 0), (120, .02, 6, 0, 0), (125, .02, 8, 0, 1), (126, .45, 0, 0, 0), (128, 1.14, -10, -8, 0), (131, 1.06, 2, 12, 0), (136, .98, -2, -6, 0), (142, 1, 0, 2, 0), (150, 1, 0, 0, 0), (158, 1, -4, 6, 0), (164, 1, 2, -4, 0), (172, 1, 0, 0, 0))


def carried(name, a, b, every, **k):
    drawn(name, cards(_all[a:b], every, lambda t: _f(t + _at[a])), **k)


carried("windup", 0, 7, 3)
carried("strike", 7, 12, 2, events={"hit": 4})
carried("stuck", 12, 14, 6)
carried("contract", 14, 18, 3)
carried("pulse", 18, 21, 2, events={"hit": 0})
carried("free", 21, 24, 4)

# ------------------------------------------------------------------ below half of his life: he tears it out at once and strikes again. 15 ticks, then `strike`
_a0 = stuck(pose(_low, hz=1.00, hx=.02, hyaw=42, syaw=6, hpitch=14, spitch=8, kpitch=6, kyaw=16, nfa=20, nfz=.18, ffz=.13), -37)
_a1 = hold(pose(_low, hz=1.12, hx=-.04, hyaw=48, syaw=12, hpitch=0, spitch=-6, kpitch=2, kyaw=18, nfx=-.62, nfa=6, nfz=.14, nt=40, wa=8, fel=-60, nel=-60), (.62, 1.86, .04), near=True)
_a2 = hold(pose(_low, hz=1.26, hx=-.10, hyaw=52, syaw=16, hpitch=-5, spitch=-12, kpitch=0, kyaw=20, nfx=-.56, nfa=0, nfz=.13, nt=56, ffx=.70, ffz=.20, ffa=-12, wy=14, wa=78, fel=30, nel=60), (.30, 2.56, .04), near=True)
_a3 = hold(pose(_low, hz=1.24, hx=-.14, hyaw=54, syaw=18, hpitch=-4, spitch=-12, kpitch=6, kyaw=18, nfx=-.54, nfa=0, nfz=.13, nt=58, ffx=.70, ffz=.22, ffa=-14, wy=14, wa=142, fel=60, nel=195), (-.26, 2.54, .06), near=True)
_f2 = curve((0, 1, 0, 0, 0), (5, 1, 4, 6, 0), (9, 1, 10, 18, 0), (15, 1, 2, -6, 0))
drawn("again", cards(play([(5, _a0), (3, _a1), (3, _a2), (4, _a3)], _p0), 2, _f2))

# ------------------------------------------------------------------ hit. He gives way by a hand's breadth, no more
_h0 = hold(pose(hz=1.355, hx=-.07, hyaw=56, syaw=16, hpitch=-4, spitch=-7, kpitch=-10, kyaw=36, kroll=-6, nhx=-.54, nhz=-.66, wa=-77), (.74, 2.00, .14))
drawn("hurt", cards(play([(12, _h0)], IDLE), 4, curve((0, 1, -5, 10, 3), (6, 1, 2, -5, 0), (12, 1, 0, 0, 0))))
# broken: thrown back, then down on one knee. The blade holds him up, the fan falls half shut
_g0 = hold(pose(hz=1.27, hx=-.24, hyaw=60, syaw=18, hpitch=-14, spitch=-16, kpitch=-28, kyaw=38, kroll=-8, nfx=-.56, nt=80, ffx=.34, ffz=.30, ffa=-24, fk=30, nhx=-.70, nhz=-.02, nhy=-.26, wa=-34, fel=-40), (.52, 2.02, .10))
_knee = dict(BASE, hz=.83, hx=-.02, hyaw=48, syaw=6, hpitch=14, spitch=16, kpitch=40, kyaw=32, nfx=-.66, nfz=.26, nfa=66, nt=24, nk=-32, ffx=.42, ffz=.13, ft=14, fk=72, nhx=-.30, nhz=-.70, nhy=-.34, nel=175, fel=-40)
PROP = (1.27, -.45)                                     # the blade he leans on while he kneels
_g1 = stuck(pose(_knee, hz=.80, hx=-.14, hpitch=20, spitch=24, kpitch=52), -72, False, .12, PROP)
_k = [stuck(pose(_knee, **k), a, False, .12, PROP) for a, k in ((-74, {}), (-74.6, dict(hz=.85, spitch=12, kpitch=30, kroll=9, kyaw=40)), (-73.6, dict(hz=.82, spitch=18, kpitch=44, kroll=-9, kyaw=24)))]
_f3 = curve((0, 1, 0, 0, 0), (4, 1.05, -10, 16, 5), (14, .46, 10, -8, 3), (20, .40, 12, 4, 1), (30, .42, 12, 0, 0))
_g = play([(6, _g0), (8, _g1), (16, _k[0]), (16, _k[1]), (16, _k[2])], IDLE)
drawn("stagger", cards(_g[:2], 3, _f3))
_droop = lambda t: dict(fo=.42 + (.05 if 20 <= t < 26 else 0), fa=12 + 1.5 * math.sin(math.tau * t / 48), fw=0, fs=2.0 if 22 <= t < 26 else 0)      # it tries to open, once in a round
drawn("stunned", cards(play([(16, k) for k in _k], loop=True), 4, _droop), loop=True)
_r0 = stuck(pose(_knee, hz=.98, hx=-.05, hpitch=22, spitch=18, kpitch=22, kyaw=26, nfx=-.58, nfz=.24, nfa=46, nhx=.30, nhz=-.30, fel=-60, nel=-120), -74.5, True, .12, PROP)
_r1 = hold(pose(hz=1.26, hx=.06, hyaw=48, hpitch=10, spitch=8, kpitch=8, kyaw=28, nfx=-.44, nfz=.15, nfa=8, wa=-76, nhx=-.40, nhz=-.74), (.80, 1.94, .14))
drawn("rise", cards(play([(10, _r0), (9, _r1)], _k[0]), 3, curve((0, .42, 12, 0, 0), (12, 1.05, -4, 10, 0), (19, 1, 0, 0, 0))))
