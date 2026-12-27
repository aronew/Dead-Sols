"""Glass Duelist. The point of her rapier says where. Everything before the lunge is one circle of that point, which ends dead still on a line; the
lunge is that line. She has a straight back and one hand behind it, she takes small quick steps and never makes a move she does not need, until the
blade sticks in the floor: then both hands come out, and there is nothing elegant left.

Every drawing is written as a pose of its own, in cells of the world, seen from the point between her feet: where the hilt is (`hilt`), or where the
point of the blade is (`tip`), or both (`stuck`: then the blade bends as much as it has to). What hangs loose is worked out here over the whole
stretch of time a move takes, with the way the game carries her in it (`way`), and written into the poses as points.
"""
import math

import numpy as np
from mathutils import Vector

import duelist as A
import rig
from rig import DEFAULT, Clip

CLIPS = {}
STEP = 4                                                # steps of the cloth in one tick
LINE = 1.09                                             # the height at which she aims, and strikes
BASE = dict(hx=0, hz=1.155, hyaw=26, hpitch=2, spitch=-3, syaw=2, kpitch=2, kyaw=24, nfx=-.07, nfy=-.09, nfz=.17, nt=28, nk=10, ffx=.08, ffy=.09, ffz=.17, ft=12, fk=10, nel=-150, fel=185, wa=-56, wy=4, wind=0, lift=0)
BEHIND = dict(off=(-.17, 1.235), wide=.13, fel=178, cr=70, cw=-20)                  # the far hand rests behind her back


def _chord(bend):
    p, a = Vector((A.BELL, 0)), 0.0
    for s in (1.5, 1.35, 1.15, .9, .65, .45):
        a += math.radians(bend * s / A.LINKS_B)
        p = p + Vector((math.cos(a), math.sin(a))) * (A.POINT - A.BELL) / A.LINKS_B
    return p.length, math.degrees(math.atan2(p.y, p.x))


def _foot(p, t, spot):
    """("ball", x, tilt): stands on the ball of the foot at x with the heel up. ("heel", x, tilt): on its heel with the toes up. ("air", x, z, tilt): the ankle is there."""
    kind, x, *more = spot
    if kind == "reach":                                     # ("reach", tilt): on the ball of the foot so far behind her that the leg is stretched
        q = rig.solve(p, A.D)["thigh" + ("N" if t == "nf" else "F")].translation
        a, at = math.radians(x), -.17 - .075 * min(max(x - 4, 0) / 20, 1)
        z = -at * math.sin(a) + .17 * math.cos(a)
        p[t + "x"], p[t + "z"], p[t + "a"] = q.x - math.sqrt(.977 ** 2 - (q.z - z) ** 2 - (q.y - p[t + "y"]) ** 2), z, x
        return
    if kind == "air":
        p[t + "x"], p[t + "z"], p[t + "a"] = x, more[0], more[1]
        return
    a, turn = math.radians(more[0] if more else 0), math.cos(math.radians(p["nt" if t == "nf" else "ft"]))
    at = -.17 - .075 * min(max((more[0] if more else 0) - 4, 0) / 20, 1) if kind == "ball" else .045
    p[t + "x"], p[t + "z"], p[t + "a"] = x + (at * math.cos(a) + .17 * math.sin(a)) * turn, -at * math.sin(a) + .17 * math.cos(a), math.degrees(a)


WHERE = dict(hilt=None, tip=None, stuck=None, off=None, deep=-.24, wide=.22, near=None, far=None, side=1, level=None, taut=False, by=0.0)


def pose(base=None, **k):
    """deep, wide: how far towards the viewer the grip is, and how far into the picture the far hand. near, far: the feet (_foot).
    level: the sword arm is stretched out as far as it goes, with the hilt at that height. taut: she pulls, from the shoulder to the point it is one line. by: all of it so far to the side."""
    p = {**DEFAULT, **A.MORE, **BASE, **WHERE, **(base or {}), **k}
    hilt, tip, stuck, off, deep, wide, near, far, side, level, taut, by = (p.pop(q) for q in WHERE)
    if by:
        p["hx"] += by
        hilt, tip, stuck, off = ((q[0] + by, q[1]) if q else q for q in (hilt, tip, stuck, off))
        near, far = ((q[0], q[1] + by, *q[2:]) if q and q[0] != "reach" else q for q in (near, far))
    for t, spot in (("nf", near), ("ff", far)):
        if spot:
            _foot(p, t, spot)
    if taut:                                                # where a stretched arm and a straight blade meet
        q, t = rig.solve(p, A.D)["uarmN"].translation, Vector(stuck)
        a, b = math.sqrt(.632 ** 2 - (deep - q.y) ** 2) + .054, A.POINT
        d = Vector((t.x - q.x, t.y - q.z))
        l = d.length
        u = min((a * a - b * b + l * l) / (2 * l), a)
        if l > a + b:
            print(f"she is too far away to pull by {l - a - b:.3f}")
        h = math.sqrt(max(a * a - u * u, 0))
        d /= l
        hilt = (q.x + d.x * u - d.y * h * side, q.z + d.y * u + d.x * h * side)
    if stuck:                                               # the grip here, the point there: bent as much as it takes
        g, t = Vector(hilt), Vector(stuck)
        long, lo, hi = (t - g).length, 0.0, 170.0
        for _ in range(30):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if _chord(mid)[0] > long else (lo, mid)
        p["bend"] = side * lo if long < A.POINT - .0005 else 0.0
        p["wa"] = math.degrees(math.atan2(t.y - g.y, t.x - g.x)) - side * _chord(lo)[1] * (long < A.POINT - .0005)
        p["wy"] = 0
    elif tip:
        d, w = _chord(abs(p["bend"]))
        w = math.radians(p["wa"] + math.copysign(w, p["bend"]))
        hilt = (tip[0] - d * math.cos(w) * math.cos(math.radians(p["wy"])), tip[1] - d * math.sin(w))
    mid = rig.solve(p, A.D)["chest"] @ Vector((0, A.D["sh_up"], 0))
    if level:
        q = rig.solve(p, A.D)["uarmN"].translation
        hilt = (q.x + math.sqrt(max(.632 ** 2 - (level - q.z) ** 2 - (deep - q.y) ** 2, 0)) + .054, level)
    if off:
        p.update(fhx=off[0] - mid.x, fhz=off[1] - mid.z, fhy=wide - mid.y)
    if hilt:
        p.update(nhx=hilt[0] - mid.x, nhz=hilt[1] - mid.z, nhy=deep - mid.y)
        for _ in range(10):
            w = rig.solve(p, A.D)["weapon"].translation
            p["nhx"] += hilt[0] - w.x
            p["nhz"] += hilt[1] - w.z
        w = rig.solve(p, A.D)["weapon"].translation
        miss = math.hypot(hilt[0] - w.x, hilt[1] - w.z)
        if miss > .012:
            s = rig.solve(p, A.D)["uarmN"].translation
            print(f"the arm is too short by {miss:.3f}: grip {hilt}, shoulder {s.x:.2f} {s.z:.2f}")
    return p


# ------------------------------------------------------------------ what is loose
RB = {b: np.linalg.inv(np.array(A.REST[b])) for b in ("chest", "head", "uarmN", "uarmF")}
HAIR = np.array([[tuple(p) for p in A.lock(k)] for k in range(len(A.LOCKS))])
SEG = np.linalg.norm(np.diff(HAIR, axis=1), axis=2)
HEM = np.array([tuple(A.hem(k)) for k in range(len(A.HEM))])
OUTW = np.array([(math.cos(math.radians(a)), math.sin(math.radians(a)), 0) for a, _ in A.HEM])
ROOT = np.array([(A.HEMR[0] * .93 * x, A.HEMR[1] * .96 * y, A.CHEST + .02) for x, y, _ in OUTW])      # where each point of the hem hangs from
MOUTH = {t: np.array([tuple(p) for p in A.mouth(t)]) for t in "NF"}
SHOULDER = {t: np.array([(p.x * .80, p.y * .94, A.SH - .06) for p in A.mouth(t)]) for t in "NF"}


def _go(M, pts):
    return pts @ M[:3, :3].T + M[:3, 3]


def _unit(d):
    return d / np.maximum(np.linalg.norm(d, axis=-1, keepdims=True), 1e-6)


def _limit(d, ref, most):
    c = np.sum(d * ref, axis=1, keepdims=True)
    lim = math.cos(math.radians(most))
    return np.where(c < lim, ref * lim + _unit(d - ref * c) * math.sin(math.radians(most)), d)


def _hang(root, tip, out, k):
    """Cloth that hangs from `root`: it falls straight down as far as nothing is under it (`out`: which way is away from the body)."""
    long = np.linalg.norm(tip - root, axis=1, keepdims=True)
    d = _unit(tip - root)
    free = np.clip(-out[:, 2:3] * 2.2 + .15, 0, 1) * k
    return root + _unit(d * (1 - free) + np.array([0, 0, -1.0]) * free) * long


def _cloth(M):
    """Where the hem of the jacket and the mouths of the cape would hang if she stood still, and which way is out of her body there."""
    m = M["chest"] @ RB["chest"]
    parts, out = [_hang(_go(m, ROOT), _go(m, HEM), OUTW @ m[:3, :3].T, .75)], OUTW @ m[:3, :3].T
    for tag in "NF":
        u = M["uarm" + tag] @ RB["uarm" + tag]
        root, q = _go(u, SHOULDER[tag]), _go(u, MOUTH[tag])
        axis = _go(u, np.array([[0, MOUTH[tag][:, 1].mean(), A.SH], [0, MOUTH[tag][:, 1].mean(), A.SH - .3]]))
        e = _unit((q - axis[0]) - ((q - axis[0]) @ _unit(axis[1] - axis[0]))[:, None] * _unit(axis[1] - axis[0]))
        parts.append(_hang(root, q, e, .8))
    return np.concatenate(parts), out


def hang(at, moments, end, way=lambda t: 0.0, before=40, loop=False):
    """at(t): the pose at a tick. moments: [(tick, pose of the drawing)]. Works out how far everything loose is behind at that tick and hangs it so on
    the pose of the drawing. way(t): how far she has been carried by then."""
    dt, out, want, n = 1 / (60 * STEP), {}, sorted(moments, key=lambda q: q[0]), 0
    hair = hv = cloth = cv = None
    for s in range(int((want[-1][0] + (before if not loop else 3 * end)) * STEP) + 1):
        t = -(before if not loop else 3 * end) + s / STEP
        P = at(t % end if loop else max(t, 0.0))
        X = np.array([way(t) if (loop or t > 0) else 0.0, 0, 0])
        T = rig.solve(P, A.D)
        M = {b: np.array(T[b]) for b in RB}
        gust = .5 * math.sin(t * .23) + .5 * math.sin(t * .11 + 1.3)
        # hair: half of it follows the nod of the head, half stays as the wind has it. It is light, and swept back with something that holds it
        m = M["head"] @ RB["head"]
        goal = _go(m, HAIR.reshape(-1, 3)).reshape(HAIR.shape) + X
        f = m[:3, :3] @ np.array([1.0, 0, 0])
        y = math.atan2(f[1], f[0]) * .85
        turn = np.array([[math.cos(y), -math.sin(y), 0], [math.sin(y), math.cos(y), 0], [0, 0, 1]])
        ways = np.diff(goal, axis=1) * .40 + np.diff(HAIR, axis=1) @ turn.T * .60
        if hair is None:
            hair, hv = goal.copy(), np.zeros_like(goal)
        old, step = hair.copy(), goal[:, :1] - hair[:, :1]
        hair[:, 1:] += step * (.25, .55, .65)
        hair[:, 0], hv[:, 0] = goal[:, 0], 0
        for i in range(1, A.LINKS):
            d = ways[:, i - 1]
            if i > 1:
                d = d + (hair[:, i - 1] - hair[:, i - 2] - ways[:, i - 2]) * .55
            a = (hair[:, i - 1] + d - hair[:, i]) * 300 / (.5 + .5 * i) + step[:, 0] / dt * 9 * (.4, 0, 0)
            a[:, 0] += (P["wind"] + gust * .8) * i * .5 - 2.5
            a[:, 2] += P["lift"] * i * .5 - 2.5
            hv[:, i] += (a - hv[:, i] * 10) * dt
            hair[:, i] += hv[:, i] * dt
        for _ in range(3):
            for i in range(1, A.LINKS):
                w = _unit(ways[:, i - 1])
                d = _unit(hair[:, i] - hair[:, i - 1])
                d = _limit(d, _unit(hair[:, i - 1] - hair[:, i - 2]) if i > 1 else w, 24)
                d = _limit(d, w, 20 + 9 * i)
                hair[:, i] = hair[:, i - 1] + d * SEG[:, i - 1:i]
        hv[:, 1:] = (hair - old)[:, 1:] / dt - step * (.25, .55, .65) / dt
        # the hem of the jacket, and the mouths of the cape
        goal, ways_out = _cloth(M)
        goal = goal + X
        if cloth is None:
            cloth, cv = goal.copy(), np.zeros_like(goal)
        air = np.array([P["wind"] * .8 + gust * .25, 0, P["lift"] * .8])
        cv += ((goal - cloth) * 420.0 - cv * 17.0 + air) * dt
        cloth = cloth + cv * dt
        lag = cloth - goal
        l = np.linalg.norm(lag, axis=1, keepdims=True)
        most = np.array([.10] * len(HEM) + [.075] * (2 * A.MOUTH))[:, None]
        soft = most * np.tanh(l / most) / np.maximum(l, 1e-6)
        while n < len(want) and t >= want[n][0] - 1e-6:
            Q = rig.solve(want[n][1], A.D)
            Q = {b: np.array(Q[b]) for b in RB}
            own, outw = _cloth(Q)
            shown = own + lag * soft
            inside = np.minimum(np.sum((shown - own)[:len(HEM)] * outw, axis=1, keepdims=True), 0)       # never into her body
            shown[:len(HEM)] -= outw * inside * .8
            locks = hair - hair[:, :1] + _go(Q["head"] @ RB["head"], HAIR[:, 0])[:, None]
            got = {}
            put = lambda name, v: got.update({name + c: float(round(q, 5)) for c, q in zip("xyz", v)})
            for k in range(locks.shape[0]):
                for i in range(locks.shape[1]):
                    put(f"h{k}{i}", locks[k, i])
            for k in range(len(HEM)):
                put(f"j{k}", shown[k])
            for q, tag in enumerate("NF"):
                for i in range(A.MOUTH):
                    put(f"s{tag}{i}", shown[len(HEM) + q * A.MOUTH + i])
            out[want[n][0]] = got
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
    def at(t):
        if t <= keys[0][0]:
            return keys[0][1]
        for (a, p), (b, q) in zip(keys, keys[1:]):
            if t <= b:
                u = (t - a) / max(b - a, 1e-6)
                return {k: p[k] + (q[k] - p[k]) * u for k in p}
        return keys[-1][1]
    return at


def play(drawings, start=None, way=lambda t: 0.0, loop=False, ahead=.5, exact=None, settled=()):
    """[(ticks, pose)] -> the same with everything loose in it. A drawing shows the moment a little after it begins; those in `settled` the moment
    everything has come to rest in them."""
    keys, times, t = [(-4, start)] if start else [], [], 0
    for i, (d, p) in enumerate(drawings):
        keys.append((t, p))
        if not loop and d > 3:
            keys.append((t + d - 2, p))
        times.append(t + (0 if loop else d - 2 if i in settled else min(d * ahead, 4)))
        t += d
    if loop:
        keys.append((t, keys[0][1]))
    shift = 4 if start else 0
    keys = [(a + shift, p) for a, p in keys]
    got = hang(exact or between(keys), [(x + shift, p) for x, (_, p) in zip(times, drawings)], t + shift, (lambda s: way(s - shift)) if start else way, loop=loop)
    return [(d, {**p, **got[x + shift]}) for (d, p), x in zip(drawings, times)]


# ------------------------------------------------------------------ standing, and the greeting: she has seen her
STAND = pose(BEHIND, near=("ball", .10, 0), far=("ball", .25, 0), hilt=(.06, 1.035), deep=-.30)
drawn("idle", play([(60, STAND)], settled=(0,)))
_g0 = pose(BEHIND, near=("ball", .10, 0), far=("ball", .25, 0), hz=1.165, spitch=-5, kpitch=-3, kyaw=20, hyaw=30, hilt=(.27, 1.60), deep=-.12, wa=86, wy=0, nel=-70)
_g1 = pose(BEHIND, near=("ball", .09, 4), far=("ball", .28, 0), hz=1.12, hx=.03, spitch=1, hpitch=4, kpitch=5, kyaw=16, hyaw=18, syaw=-4, hilt=(.50, 1.29), deep=-.22, wa=-32, wy=0, nel=-60, bend=-10)
drawn("salute", play([(8, _g0), (6, _g1)], STAND))

# ------------------------------------------------------------------ the walk: heels, a straight back, short quick steps. The point goes ahead of her and does not swing
TICKS, WAY, DUTY = 36.0, 1.36, .60                       # ticks and cells of two steps, and how much of them a foot is on the ground
FRONT, BACK = .405, .405 - WAY * DUTY                    # there the heel comes down, and there the ball of the foot leaves (both counted at the ankle)


def _tread(u):
    u %= 1.0
    if u < DUTY:
        x = FRONT + (BACK - FRONT) * u / DUTY
        a = -20 * max(1 - u / .08, 0) if u < .30 else 46 * max((u - .33) / (DUTY - .33), 0) ** 1.4
    else:
        w = (u - DUTY) / (1 - DUTY)
        e = w * w * (3 - 2 * w)
        x = BACK + .06 + (FRONT - BACK - .06) * e - .05 * math.sin(math.tau * w)
        a = 46 + 14 * math.sin(math.pi * min(w * 2, 1)) - 66 * min(w * 1.12, 1) ** 1.6
    r = math.radians(a)
    if a >= 0:
        q = .17 + .075 * min(max(a - 4, 0) / 20, 1)
        z = q * math.sin(r) + .17 * math.cos(r)
        x += q - q * math.cos(r) + .17 * math.sin(r) if u < DUTY else (q - q * math.cos(r) + .17 * math.sin(r)) * (1 - (u - DUTY) / (1 - DUTY)) ** 2
    else:
        z = -.045 * math.sin(r) + .17 * math.cos(r)
    if u >= DUTY:
        w = (u - DUTY) / (1 - DUTY)
        z += .065 * math.sin(math.pi * w) ** 1.3
    return x, z, a


def _walk(t):
    u = t / TICKS
    nx, nz, na = _tread(u)
    fx, fz, fa = _tread(u + .5)
    w = lambda late, n=1: math.sin(math.tau * n * (u - late))
    c = lambda late, n=1: math.cos(math.tau * n * (u - late))
    return pose(BEHIND, off=(-.15 - .006 * c(.05), 1.235 + .010 * c(.32, 2)), hx=.06, hz=1.118 + .027 * c(.30, 2), hyaw=20 - 9 * c(.02), hroll=2.5 * w(.02), hpitch=3, spitch=-1 + .8 * c(.15, 2), syaw=-2 + 13 * c(.06), sroll=-2.5 * w(.04), kpitch=2 - .8 * c(.2, 2), kyaw=16,
                nfx=nx, nfz=nz, nfa=na, nfy=-.05, nt=6, nk=6, ffx=fx, ffz=fz, ffa=fa, ffy=.05, ft=4, fk=6, hilt=(.13 - .055 * c(.10), 1.055 + .012 * c(.36, 2)), deep=-.29, wa=-40 - 2.5 * c(.16), wy=5, nel=-150)


drawn("walk", [(3, q) for _, q in play([(3, _walk(i * 3.0)) for i in range(12)], way=lambda t: WAY / TICKS * t, loop=True, exact=_walk)], loop=True)

# ------------------------------------------------------------------ on guard: the feet never pass each other, the head stays level, the point stays where it is. Backwards she plays it backwards
STEPS, FAR = 16.0, .50                                   # ticks and cells of one step


def _shuffle(u, mid, late):
    u = (u - late) % 1.0
    on = .66
    if u < on:
        w = u / on
        return ("heel", mid - .115 + FAR * on * (.5 - w), -14 * (1 - w / .14)) if w < .14 and mid > 0 else ("ball", mid + .10 + FAR * on * (.5 - w), 24 * max((w - .72) / .28, 0) if mid < 0 else 8 * max((w - .85) / .15, 0))
    w = (u - on) / (1 - on)
    e = w * w * (3 - 2 * w)
    x = mid - .07 + FAR * on * (e - .5)
    return ("air", x, .17 + .045 * math.sin(math.pi * w), (-14 * w if mid > 0 else 24 * (1 - w)))


def _guard(t):
    u = t / STEPS
    c = lambda late: math.cos(math.tau * (u - late))
    return pose(BEHIND, off=(-.17, 1.10), hx=-.02 + .015 * c(.2), hz=1.03 + .008 * c(.5), hyaw=34, hpitch=2, spitch=-1 + 1.2 * c(.3), syaw=-10, kpitch=3, kyaw=14, near=_shuffle(u, -.31, .50), nfy=-.10, nt=58, nk=20, far=_shuffle(u, .36, .0), ffy=.07, ft=6, fk=20,
                hilt=(.47 + .012 * c(.75), 1.36), deep=-.20, wa=3, wy=0, nel=-85)


_s = play([(2, _guard(i * 2.0)) for i in range(8)], way=lambda t: FAR / STEPS * t, loop=True, exact=_guard)
drawn("step", _s, loop=True)
drawn("guard", [(60, _s[4][1])])

# ------------------------------------------------------------------ she turns on her toes, head first; the blade goes round upright, close to her. In the last drawing she already stands the other way round
_t0 = pose(BEHIND, off=(-.14, 1.235), wide=.16, hz=1.185, hyaw=52, syaw=14, kyaw=74, kpitch=4, hpitch=1, spitch=-2, near=("ball", .04, 14), nt=50, nk=50, far=("ball", .17, 16), ft=40, fk=44, hilt=(.13, 1.17), deep=-.32, wa=-70, wy=0)
_t1 = pose(BEHIND, off=(-.02, 1.24), wide=.20, hz=1.225, hyaw=100, syaw=10, kyaw=134, kpitch=3, hpitch=0, spitch=-2, near=("ball", .00, 26), nfy=-.06, nt=96, nk=96, far=("ball", .06, 24), ffy=.05, ft=92, fk=92, hilt=(-.19, 1.20), deep=-.26, wa=-99, wy=0, fel=100, nel=-120)
_t2 = pose(BEHIND, off=(.14, 1.235), wide=.02, hz=1.18, hyaw=142, syaw=8, kyaw=160, kpitch=2, hpitch=-2, spitch=0, near=("ball", -.02, 6), nfy=.02, nt=140, nk=140, far=("ball", -.10, 10), ffy=-.02, ft=150, fk=150, hilt=(-.24, 1.10), deep=-.12, wa=-122, wy=0, fel=60, nel=-60)
drawn("turn", play([(6, _t0), (5, _t1), (6, _t2)], STAND))

# ------------------------------------------------------------------ the blow. One stretch of time, 108 ticks, cut into four clips
KNEE = dict(hyaw=40, near=("ball", -.72, 74), nfy=-.09, nt=12, nk=-60, far=("ball", .52, 0), ffy=.08, ft=8, fk=50)
_w0 = pose(hz=1.06, hx=.05, hyaw=22, syaw=-4, hpitch=9, spitch=4, kpitch=12, kyaw=14, near=("ball", -.16, 20), nt=30, far=("ball", .46, 0), hilt=(.42, 1.10), deep=-.24, wa=-47, wy=0, nel=-110, bend=-8, off=(-.02, 1.16), wide=.20, fel=190)
_w1 = pose(hz=.80, hx=-.08, hyaw=42, syaw=16, hpitch=20, spitch=10, kpitch=6, kyaw=12, near=("ball", -.60, 34), nt=30, far=("ball", .52, 0), hilt=(-.42, .93), deep=-.40, wa=198, wy=0, nel=140, bend=14, off=(.58, 1.12), wide=.16, fel=-90, cr=-20, cw=-24)
_w2 = pose(KNEE, hz=.60, hx=-.12, hyaw=48, syaw=24, hpitch=6, spitch=0, kpitch=0, kyaw=12, hilt=(-.42, 1.26), deep=-.34, wa=112, wy=0, nel=170, bend=22, off=(.56, 1.02), wide=.10, fel=-90, cr=-20, cw=-30)
_w3 = pose(KNEE, hz=.575, hx=-.13, syaw=30, hpitch=9, spitch=3, kpitch=4, kyaw=10, hilt=(-.20, LINE + .015), deep=-.33, wa=-3, wy=0, nel=176, bend=-7, off=(.55, .71), wide=.12, fel=-95, cr=-24, cw=-40)
_w4 = pose(KNEE, hz=.585, hx=-.13, syaw=30, hpitch=8, spitch=2, kpitch=3, kyaw=10, tip=(.985, LINE), deep=-.33, wa=0, wy=0, nel=176, off=(.54, .74), wide=.12, fel=-95, cr=-22, cw=-34)
_w5 = pose(KNEE, hz=.60, hx=-.29, near=("ball", -.76, 52), hyaw=46, syaw=34, hpitch=26, spitch=9, kpitch=5, kyaw=8, tip=(.90, LINE), deep=-.34, wa=0, wy=0, nel=178, off=(.50, .72), wide=.14, fel=-95, cr=-22, cw=-48, far=("ball", .52, 0))
_l0 = pose(by=-.15, hz=.78, hx=-.14, hyaw=24, syaw=-12, hpitch=34, spitch=8, kpitch=6, kyaw=8, near=("reach", 44), nfy=-.07, nt=16, nk=0, far=("air", .44, .33, -16), ffy=.05, ft=4, fk=60, level=LINE, deep=-.16, wa=0, wy=0, nel=-90, off=(-.02, .92), wide=.24, fel=200, cr=10, cw=10)
_l1 = pose(by=-.15, hz=.75, hx=-.10, hyaw=12, syaw=-24, hpitch=55, spitch=6, kpitch=10, kyaw=6, near=("reach", 54), nfy=-.05, nt=8, nk=0, far=("air", .72, .25, -26), ffy=.05, ft=0, fk=50, level=LINE, deep=-.10, wa=0, wy=0, nel=-90, off=(-.42, 1.16), wide=.22, fel=100, cr=30, cw=16)
_l2 = pose(by=-.15, hz=.66, hx=-.10, hyaw=16, syaw=-20, hpitch=42, spitch=6, kpitch=8, kyaw=8, near=("reach", 40), nfy=-.07, nt=30, nk=0, far=("ball", .72, 0), ffy=.06, ft=2, fk=50, level=LINE - .01, deep=-.10, wa=-1, wy=0, nel=-90, off=(-.42, .96), wide=.24, fel=100, cr=30, cw=10)
SPOT = (1.60, -.055)                                     # there the point is in the floor
LEGS = dict(by=-.15, near=("ball", -.86, 34), nfy=-.07, nt=30, nk=0, far=("ball", .72, 0), ffy=.06, ft=2, fk=50, nel=-90, deep=-.10)
_k0 = pose(LEGS, hz=.60, hx=.08, hyaw=20, syaw=-16, hpitch=54, spitch=10, kpitch=30, kyaw=14, hilt=(.855, .765), stuck=SPOT, off=(-.24, 1.18), wide=.26, fel=110, cr=30, cw=-10)
_k1 = pose(LEGS, hz=.64, hx=.02, hyaw=22, syaw=-12, hpitch=42, spitch=12, kpitch=22, kyaw=20, hilt=(.78, .80), stuck=SPOT, off=(-.34, .80), wide=.26, fel=150, cr=30, cw=0)
_k2 = pose(LEGS, hz=.72, hx=-.10, hyaw=30, syaw=-8, hpitch=30, spitch=0, kpitch=16, kyaw=20, near=("ball", -.72, 14), far=("heel", .54, -16), stuck=SPOT, taut=True, off=(-.36, 1.12), wide=.26, fel=120, cr=30, cw=-20)
_k3 = pose(LEGS, hz=.80, hx=.14, hyaw=24, syaw=-6, hpitch=34, spitch=16, kpitch=48, kyaw=22, near=("ball", -.30, 16), nt=40, nk=10, far=("ball", .72, 0), hilt=(.86, .92), stuck=SPOT, shut=1, off=(.78, .94), wide=-.06, fel=-80)
_k4 = pose(LEGS, hz=.62, hx=-.03, hyaw=26, syaw=-6, hpitch=20, spitch=8, kpitch=16, kyaw=26, near=("ball", -.12, 6), nt=40, nk=44, far=("heel", .64, -20), fk=54, stuck=SPOT, taut=True, shut=1, grip=1, hold=.02, off=(.66, .84), wide=-.10, fel=-80)
_k5 = pose(LEGS, hz=.47, hx=.05, hyaw=30, syaw=-4, hpitch=-10, spitch=2, kpitch=-34, kyaw=30, kroll=-8, near=("ball", .12, 16), nt=44, nk=52, far=("heel", .72, -30), fk=52, stuck=SPOT, taut=True, shut=1, grip=1, hold=.02, off=(.53, .90), wide=-.10, fel=-80)
_u0 = pose(hz=1.00, hx=-.26, hyaw=40, syaw=16, hpitch=-16, spitch=-12, kpitch=-16, kyaw=26, near=("ball", -.36, 0), nt=40, nk=20, far=("air", .46, .42, -30), ft=10, fk=40, hilt=(.02, 1.66), deep=-.36, wa=66, wy=0, nel=-40, bend=26, off=(.46, 1.50), wide=.34, fel=-60, cr=0, cw=30)
_u1 = pose(hz=.98, hx=-.10, hyaw=34, syaw=2, hpitch=16, spitch=12, kpitch=22, kyaw=20, near=("ball", -.34, 14), nt=40, nk=16, far=("ball", .36, 0), ft=8, fk=30, hilt=(.40, 1.12), deep=-.30, wa=-26, wy=0, nel=-110, bend=-22, off=(.30, 1.12), wide=.30, fel=-120, cr=0, cw=0)
_u2 = pose(hz=1.165, hx=.0, hyaw=24, syaw=-4, hpitch=0, spitch=-6, kpitch=-6, kyaw=16, near=("ball", .05, 4), nt=28, far=("ball", .27, 0), hilt=(.19, 1.08), deep=-.34, wa=-49, wy=0, nel=-120, bend=-10, off=(-.04, 1.18), wide=.30, fel=190, cr=50, cw=-10)


def _dash(t):
    return 5.0 * min(max((t - 40) / 8.0, 0), 1)


_all = play([(3, _w0), (4, _w1), (3, _w2), (5, _w3), (16, _w4), (9, _w5), (2, _l0), (3, _l1), (3, _l2), (4, _k0), (8, _k1), (7, _k2), (6, _k3), (9, _k4), (14, _k5), (4, _u0), (4, _u1), (4, _u2)], STAND, _dash, settled=(4,))
drawn("windup", _all[:6])
drawn("lunge", _all[6:9], events={"hit": 0})
drawn("stuck", _all[9:15])
drawn("up", _all[15:])

# ------------------------------------------------------------------ hit: glass rings before it breaks
_a0 = pose(hz=1.10, hx=-.16, hyaw=38, syaw=18, hpitch=-14, spitch=-14, kpitch=-28, kyaw=30, kroll=-8, near=("ball", -.20, 10), nt=36, far=("heel", .34, -18), ft=10, hilt=(.12, 1.64), deep=-.40, wa=34, wy=0, nel=-60, bend=24, off=(.38, 1.56), wide=.34, fel=-60, cw=26)
_a1 = pose(hz=1.08, hx=-.09, hyaw=34, syaw=6, hpitch=2, spitch=2, kpitch=8, kyaw=22, near=("ball", -.20, 8), nt=36, far=("ball", .36, 0), ft=8, hilt=(.30, 1.20), deep=-.34, wa=-22, wy=0, nel=-120, bend=-10, off=(.22, 1.20), wide=.30, fel=-140)
drawn("hurt", play([(5, _a0), (7, _a1)], STAND))
_b0 = pose(hz=.96, hx=-.20, hyaw=30, syaw=-4, hpitch=34, spitch=30, kpitch=50, kyaw=26, near=("ball", -.28, 22), nt=36, far=("ball", .38, 0), ft=8, fk=26, hilt=(.36, .92), deep=-.36, wa=-38, wy=0, nel=-120, bend=14, off=(.14, .98), wide=.02, fel=-140)
_b1 = pose(hz=1.03, hx=-.10, hyaw=32, syaw=0, hpitch=18, spitch=16, kpitch=26, kyaw=22, near=("ball", -.22, 14), nt=36, far=("ball", .36, 0), ft=8, fk=20, hilt=(.36, 1.04), deep=-.34, wa=-42, wy=0, nel=-120, bend=-8, off=(.08, 1.08), wide=.10, fel=-160)
drawn("hurt2", play([(5, _b0), (7, _b1)], STAND))
# broken: flung open, then on one knee; the rapier is all that holds her up
_c0 = pose(hz=1.05, hx=-.24, hyaw=44, syaw=26, hpitch=-24, spitch=-18, kpitch=-34, kyaw=36, kroll=-10, near=("ball", -.30, 24), nt=40, nk=24, far=("air", .28, .36, -34), ft=12, fk=30, hilt=(-.16, 1.82), deep=-.44, wa=122, wy=0, nel=60, bend=-30, off=(.30, 1.70), wide=.40, fel=-40, cw=34)
PROP = (.98, -.05)
DOWN = dict(KNEE, hz=.60, hx=-.10, hyaw=34, syaw=4, hpitch=18, spitch=20, kpitch=44, kyaw=26, near=("ball", -.70, 74), far=("ball", .50, 0), deep=-.20, nel=-150, off=(.42, .735), wide=.10, fel=-170, cr=20, cw=-30)
_d0 = pose(DOWN, hz=.585, spitch=26, kpitch=54, hilt=(.745, 1.11), stuck=PROP)
_d1 = pose(DOWN, hz=.60, spitch=17, kpitch=28, kroll=13, kyaw=40, sroll=3, hilt=(.76, 1.125), stuck=PROP)
_d2 = pose(DOWN, hz=.59, spitch=21, kpitch=34, kroll=-13, kyaw=14, sroll=-3, hilt=(.75, 1.115), stuck=PROP)
_f = play([(6, _c0), (8, _d0), (14, _d0), (14, _d1), (14, _d2)], STAND, settled=(1,))
drawn("stagger", _f[:2])
drawn("stunned", [(14, _f[1][1])] + play([(14, _d0), (14, _d1), (14, _d2)], loop=True)[1:], loop=True)
drawn("rise", [(8, _all[16][1]), (9, _all[17][1])])
