"""Lantern Keeper. She does not walk, she glides: the head stays level, the robe hardly moves, and then the hem comes after, late. Everything about her is calm
but two things: the arm that throws the light down, and the moment after it, when her lantern is out and she bends down to look for the flame.

Every drawing is written as a pose of its own. What hangs loose, the robe and the sleeves, is worked out here, on the whole stretch of time a
move takes, with the way the game carries her in it (`way`), and written into the poses as points.
"""
import math

import numpy as np

import keeper as K
import rig
from rig import DEFAULT, Clip

CLIPS = {}
STEP = 4                                                # steps of the cloth in one tick

BASE = dict(hx=0, hz=1.40, hyaw=44, hpitch=0, hroll=0, spitch=-4, syaw=2, sroll=0, kpitch=-9, kyaw=15, kroll=0,
            nfx=.285, nfy=-.13, nfz=.13, nfa=0, nt=14, nk=10, ffx=-.12, ffy=.06, ffz=.13, ffa=0, ft=30, fk=10,
            nhx=-.27, nhz=-.765, nhy=-.05, nel=205, nw=0, nr=0, va=0, vs=0, cl=7, open=0, fhx=.47, fhz=-.63, fhy=-.02, fel=-100, wa=-7, wy=0, wr=0, hs=0,
            f0=.16, f1=.24, f2=.30, f3=.36, f4=.45, fan=6, wind=0, lift=0, flare=0, kneels=0, shoe=1, sway=0, wave=0)


def pose(base=BASE, **k):
    return {**DEFAULT, **base, **k}


# ------------------------------------------------------------------ robe and sleeves
RB = np.linalg.inv(np.array(K.REST["spine"]))
N, SEG = K.ROWS, np.array([l / (K.ROWS - 1) for l in K.LONG])
TOP = np.array([tuple(K.strand(k)[0]) for k in range(len(K.ROBE))])
ANGLE = np.radians([a for a, _, _ in K.ROBE])
FOLD = np.array([f for _, _, f in K.ROBE])
TRAIL = np.array([1.0 if z < 0 else .15 for _, z, _ in K.ROBE])
FAR = (.02, .05, .09, .145, .21, .29)                    # so far each point of a strand may be from where it would hang
G = np.array([0, 0, -1.0])


def heap(i, P):
    """How low point i of a strand can lie: on the floor, but on her knees over the folds that lie there already."""
    return .012 + .066 * max(N - 1 - i, 0) * min(max(P.get("kneels", 0), 0), 1)


def _go(M, pts):
    return pts @ M[:3, :3].T + M[:3, 3]


def legs(T, kneels=False):
    """The legs as a row of balls: (middle, radius)."""
    q, r = [], []
    for t in "NF":
        h, k, a = (np.array(T[b + t].translation) for b in ("thigh", "shin", "foot"))
        d = np.array(T["foot" + t].col[1])[:3]
        for u in np.linspace(0, 1, 6):
            q.append(h + (k - h) * u); r.append(.115 - .035 * u)
        for u in np.linspace(.2, 1, 5):
            q.append(k + (a - k) * u); r.append(.080 - .030 * u)
        if kneels:
            q.append(a - d * .06); r.append(.07)
    q.append(np.array(T["hips"].translation) + np.array([0, 0, .05])); r.append(.165)
    return np.array(q), np.array(r)


def drape(T, P):
    """How the robe would hang if she stood still like this: straight down from the waist, a little outward, over whatever stands out further
    above it; on the floor it spreads. -> the links of every strand, and what it must not go into"""
    M = np.array(T["spine"])
    lat = M[:3, 0] * (1, 1, 0)
    lat = lat / np.linalg.norm(lat)
    fwd = np.array([lat[1], -lat[0], 0.0])
    top = _go(M @ RB, TOP)
    axis = _go(M @ RB, np.array([0, 0, K.WAIST[2]]))
    axis[2] = 0
    Q, R = legs(T, P.get("kneels", 0) > 0)
    p, links, need, n = top, [], [], len(top)
    for i in range(N - 1):
        a = ANGLE
        r = fwd * np.cos(a)[:, None] + lat * np.sin(a)[:, None]
        reach = (Q - axis) @ r.T + R[:, None]                     # how far every ball stands out, for every strand
        s, L = np.zeros(n), SEG
        bell = K.BELL + (P["flare"] + FOLD * .5) * (i + 1) / (N - 1)
        for _ in range(44):
            d = (r * s[:, None] - np.array([0, 0, 1.0])) / np.sqrt(1 + s * s)[:, None]
            e = p + d * L[:, None]
            h = np.where(Q[:, 2:3] >= e[None, :, 2] - .03, reach, -9).max(0)
            h = np.maximum(h, K.WAIST[1] - .01 + bell * (top[:, 2] - e[:, 2]))
            for _ in range(3):                                   # it spans from one thing that stands out to the next: no dents and no bumps
                h[1:-1] = np.maximum(h[1:-1], (h[:-2] + h[2:]) * .49)
            low = ((e - axis) @ r.T).diagonal() < h - .002
            if not low.any():
                break
            s = np.where(low & (s < 9), s * 1.08 + .025, s)
        e = p + d * L[:, None]
        fl = heap(i + 1, P)
        flat = e[:, 2] < fl                                      # it lies on the floor
        if flat.any():
            dz = np.maximum(p[:, 2] - fl, 0)
            out = np.sqrt(np.maximum(L * L - np.minimum(dz, L) ** 2, 0)) * .8
            e = np.where(flat[:, None], np.stack([p[:, 0], p[:, 1], np.full(n, fl)], 1) + r * (out * (.25 + .6 * TRAIL))[:, None], e)
        links.append(e - p)
        need.append((r, reach, Q[:, 2]))
        p = e
    return top, np.stack(links, 1), need, axis


def smooth(x, a, b):
    x = min(max((x - a) / (b - a), 0), 1)
    return x * x * (3 - 2 * x)


def arm(T, tag, rows):
    """Where a sleeve would hang if the arm were still: for every ring the point on the arm, the one below it, and to which side of the arm that is.
    The side is the same from the shoulder to the hand: below an arm that is stretched out, behind one that hangs. Only behind an arm that is flung back it changes."""
    s, e, w = (np.array(T[b + tag].translation) for b in ("uarm", "farm", "hand"))
    a1, a2 = (e - s) / np.linalg.norm(e - s), (w - e) / np.linalg.norm(w - e)
    whole = (w - s) / max(np.linalg.norm(w - s), 1e-6)
    lat = np.array(T["chest"])[:3, 0]
    ahead = 1.0 if lat[1] > -.10 else -1.0                         # she has turned round: behind is the other side
    turn = -ahead if whole[0] * ahead < -.60 else ahead
    up = smooth(a2[2], -.05, .75)                                  # a raised arm: the wide sleeve slides down to the elbow
    top, low, sides, least = [], [], [], []
    for u, deep, _ in rows:
        if u > .9:
            u = .9 + (u - .9) * (1 - .62 * up)
        c = smooth(u, .75, 1.25)
        a = a1 * (1 - c) + a2 * c
        a /= np.linalg.norm(a)
        p = s + (e - s) * u if u < 1 else e + (w - e) * (u - 1)
        if u < 0:                                                  # the beginning is on her shoulder, not over the arm
            p = s + (np.array(T["neck"].translation) - s) * -u * 1.7
        q = np.array([a[2], 0, -a[0]]) * turn
        q /= max(np.linalg.norm(q), 1e-6)
        hangs_ = smooth(-a[2], .45, .95)
        d = a * -a[2] * (1 - .52 * hangs_) + q * max(-q[2], .62)
        above = (.062 if u > -.10 else .040) + .022 * hangs_ * min(u, 1.5) + .030 * math.exp(-((u - 1) / .22) ** 2)
        t = p - q * above
        least.append(above + .085)
        top.append(t)
        low.append(t + d * deep)
        sides.append(q)
    return np.array(top), np.array(low), np.array(sides), np.array(least)[:, None]


SLEEVES = (("sN", "N", K.STN), ("sF", "F", K.STN), ("tN", "N", K.TIER))


def hang(at, times, end, way=lambda t: 0.0, before=70, loop=False):
    """at(t): the pose at a tick. -> where everything loose is at each of `times`"""
    dt = 1 / (60 * STEP)
    out, want, n = {}, sorted(set(times)), 0
    q = u = was = None
    soft = {}
    t0 = -before if not loop else -3 * end
    for tick in range(int(max(want) - t0) + 2):
        t = t0 + tick
        P = at(t % end if loop else max(t, 0.0))
        T = rig.solve(P, K.D)
        X = np.array([way(t) if (loop or t > 0) else 0.0, 0, 0])
        top, links, need, axis = drape(T, P)
        top, axis = top + X, axis + X
        gust = (.5 * math.sin(t * .23) + .5 * math.sin(t * .11 + 1.3)) * (P["sway"] == 0)
        if q is None:
            q = np.concatenate([top[:, None], top[:, None] + np.cumsum(links, 1)], 1)
            u, was = np.zeros_like(q), top
        seg, hangs, m_ = np.linalg.norm(links, axis=2), np.cumsum(links, 1), N - 1
        hold = np.linspace(.98, .72, m_)
        for s in range(STEP):
            root, step = was + (top - was) * (s + 1) / STEP, (top - was) / STEP
            old = q.copy()
            q[:, 0] = root
            q[:, 1:] += step[:, None] * hold[None, :, None]
            for i in range(1, m_ + 1):
                d = links[:, i - 1]
                if i > 1:                                  # what the part before it does, the next one goes on doing
                    d = d + (q[:, i - 1] - q[:, i - 2] - links[:, i - 2]) * .74
                a = (q[:, i - 1] + d - q[:, i]) * 170.0 / (.6 + .4 * i)
                a[:, 0] += P["wind"] * (.5 + .5 * i) + gust * i * .25
                a[:, 2] += P["lift"] * (.5 + .5 * i)
                if P["sway"]:                              # a breath of air that runs round and down it once in a round
                    late = np.arange(len(q)) * .055 + i * .11
                    a[:, 0] += P["sway"] * i * np.sin(math.tau * (P["wave"] - late))
                    a[:, 2] += P["sway"] * i * .45 * np.sin(math.tau * (P["wave"] - late - .2))
                u[:, i] += (a - u[:, i] * 11) * dt
                q[:, i] += u[:, i] * dt
            for i in range(1, m_ + 1):                     # it does not stretch, does not go into her, nor through the floor
                here = q[:, i].copy()
                r, reach, high = need[i - 1]
                h = np.where(high[:, None] >= q[None, :, i, 2] - .03, reach, -9).max(0)
                push = np.maximum(h - ((q[:, i] - axis) * r).sum(1), 0)[:, None]
                q[:, i] += r * push
                d = q[:, i] - q[:, i - 1]
                d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6)
                if i > 1:                                  # and never folds back on itself
                    e = q[:, i - 1] - q[:, i - 2]
                    e /= np.maximum(np.linalg.norm(e, axis=1, keepdims=True), 1e-6)
                    c, most = np.sum(d * e, 1, keepdims=True), math.radians(56)
                    side = d - e * c
                    side /= np.maximum(np.linalg.norm(side, axis=1, keepdims=True), 1e-6)
                    d = np.where(c < math.cos(most), e * math.cos(most) + side * math.sin(most), d)
                q[:, i] = q[:, i - 1] + d * seg[:, i - 1:i]
                go = (q[:, i] - here) * (push > 0)         # what is pushed out takes along all that hangs on it, and gets no speed from it
                q[:, i + 1:] += go[:, None]
                old[:, i:] += go[:, None] * .85
                off = q[:, i] - hangs[:, i - 1] - root     # nor does it fly further from where it would hang than heavy cloth can
                l = np.linalg.norm(off, axis=1, keepdims=True)
                off = off * (1 - np.tanh(l / FAR[i - 1]) * FAR[i - 1] / np.maximum(l, 1e-6))
                q[:, i] -= off
                old[:, i] -= off
                q[:, i, 2] = np.maximum(q[:, i, 2], heap(i, P))
            for v in (q, old):                             # it is closed: the last strand is the first
                v[0] = v[-1] = (v[0] + v[-1]) / 2
            u[:, 1:] = (q - old)[:, 1:] / dt - step[:, None] * hold[None, :, None] / dt
            u[:, 0] = 0
            fast = np.linalg.norm(u, axis=2, keepdims=True)
            u *= np.minimum(1, 5.0 / np.maximum(fast, 1e-6))
        was = top
        # the sleeves: the lower edge sinks, and swings after the arm
        for name, tag, rows in SLEEVES:
            a, b, side, least = arm(T, tag, rows)
            a, b = a + X, b + X
            if name not in soft:
                soft[name] = [b.copy(), np.zeros_like(b), b.copy(), a]
            p, v, goal0, _ = soft[name]
            deep = np.array([r[1] for r in rows])[:, None]
            for s in range(STEP):
                g_ = goal0 + (b - goal0) * (s + 1) / STEP
                v += ((g_ - p) * (150.0 / (.35 + deep * 1.6)) - v * 15.0 + np.array([P["wind"] * .4, 0, P["lift"] * .6])) * dt
                p += v * dt
                off = p - g_
                l = np.linalg.norm(off, axis=1, keepdims=True)
                p[:] = g_ + off * np.minimum(1, deep * 1.7 / np.maximum(l, 1e-6))
                d = p - a                                         # it does not stretch
                l = np.linalg.norm(d, axis=1, keepdims=True)
                p[:] = a + d * np.clip(np.linalg.norm(b - a, axis=1, keepdims=True) / np.maximum(l, 1e-6), .8, 1.0 / .97)
                c = ((p - a) * side).sum(1, keepdims=True)        # and the arm stays inside it
                p += side * np.maximum(least - c, 0)
                p[:, 1] += (g_[:, 1] - p[:, 1]) * .6              # nor does it hang behind towards the viewer or away from him: the elbow would look through
            soft[name][2:] = [b.copy(), a]
        while n < len(want) and t >= want[n] - 1e-6:
            got = {}
            here = q - X
            if P["kneels"] > 0:                                   # on her knees the whole hem lies on the floor: nobody looks under it
                here[:, -1, 2] += (.012 - here[:, -1, 2]) * P["kneels"]
            for k in range(here.shape[0]):
                for i in range(here.shape[1]):
                    got[f"c{k:x}{i}x"], got[f"c{k:x}{i}y"], got[f"c{k:x}{i}z"] = (float(x) for x in here[k, i])
            for name, (p, _, _, a) in soft.items():
                for i in range(len(p)):
                    for e, z in (("a", a[i] - X), ("b", p[i] - X)):
                        got[f"{name}{i}{e}x"], got[f"{name}{i}{e}y"], got[f"{name}{i}{e}z"] = (float(x) for x in z)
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
                u = u * u * (3 - 2 * u)
                return {k: p[k] + (q[k] - p[k]) * u for k in p}
        return keys[-1][1]
    return at


def play(drawings, start=None, way=lambda t: 0.0, loop=False, exact=None, longer={}, late={}):
    """[(ticks, pose)] -> the same with everything loose in it. A drawing is reached when it begins to be shown, and shows its cloth `late` ticks after that
    (a third of its time, at most 4). longer: for the cloth this one lasts so long, and is drawn at the end of it: it has come to rest."""
    keys, times, t = [], [], 0
    lead = 4 if start else 0
    if start:
        keys.append((0, start))
    for i, (d, p) in enumerate(drawings):
        keys.append((t + lead, p))
        e = longer.get(i, d)
        move = min(4, e * .5)
        shows = 0 if loop else e - move if i in longer else round(late.get(i, min(e / 3, 4)))
        if not loop:                                       # the body is still for as long as the cloth needs to be where it is drawn
            keys.append((t + lead + max(e - move, shows), p))
        times.append(t + lead + shows)
        t += e
    if loop:
        keys.append((t, keys[0][1]))
    times = [round(x) for x in times]
    got = hang(exact or between(keys), times, t + lead, lambda s: way(s - lead), loop=loop)
    return [(d, {**p, **got[x]}) for (d, p), x in zip(drawings, times)]


# ------------------------------------------------------------------ she stands, the lantern low. Nothing moves but the hem
IDLE = pose()


def _idle(t):
    return pose(sway=.11, wave=t / 78.0)


drawn("idle", play([(26, _idle(i * 26.0)) for i in range(3)], loop=True, exact=_idle), loop=True)

# ------------------------------------------------------------------ she glides: no foot, no step, the head as if on a rail. Only the hem lives, a long wave that runs through it
GLIDE, BACK = .045, -.060                               # cells a tick the drawings are made for (Walker.stride)


def _glide(t):
    return pose(hx=.03, hz=1.395, hpitch=4, spitch=-2, kpitch=-7, hyaw=36, syaw=4, nfx=.02, ffx=-.06, nhx=-.32, nhz=-.75, fhx=.49, fhz=-.62, shoe=0, sway=2.6, wave=t / 48.0)


def _back(t):
    return pose(hx=-.03, hz=1.395, hpitch=-3, spitch=-5, kpitch=-6, hyaw=48, syaw=2, nfx=.02, ffx=-.06, nhx=-.29, nhz=-.76, fhx=.51, fhz=-.61, shoe=0, sway=2.6, wave=t / 42.0)


drawn("walk", play([(6, _glide(i * 6.0)) for i in range(8)], way=lambda t: GLIDE * t, loop=True, exact=_glide), loop=True)
drawn("back", play([(7, _back(i * 7.0)) for i in range(6)], way=lambda t: BACK * t, loop=True, exact=_back), loop=True)
# she has stopped, and the hem has not
drawn("halt", play([(6, pose(hx=-.02, spitch=-6)), (9, IDLE)], _back(0), way=lambda t: BACK * min(t, 0)))

# ------------------------------------------------------------------ she turns on the spot, through the front, and the robe winds round her
_t0 = pose(shoe=0, hyaw=74, syaw=16, kyaw=60, kpitch=-7, nfx=.02, nhx=-.16, nhz=-.77, nhy=-.20, fhx=.34, fhz=-.63, fhy=-.22, wa=-10)
_t1 = pose(shoe=0, hyaw=106, syaw=16, kyaw=132, kpitch=-7, nfx=.0, nhx=.05, nhz=-.77, nhy=-.24, fhx=.30, fhz=-.60, fhy=-.34, wa=-14, flare=.05)
_t2 = pose(shoe=0, hyaw=138, syaw=6, kyaw=165, kpitch=-9, nfx=-.02, nhx=.22, nhz=-.77, nhy=-.10, fhx=-.14, fhz=-.63, fhy=-.34, wa=-172, wr=180, flare=.04)
drawn("turn", play([(6, _t0), (5, _t1), (6, _t2)], IDLE))

# ------------------------------------------------------------------ she looks for the place: she bows to the floor, and the light goes out ahead of her
_s0 = pose(hx=-.02, hpitch=2, spitch=2, kpitch=4, kyaw=18, fhx=.38, fhz=-.60, wa=-2)
_s1 = pose(hx=.04, hz=1.385, hpitch=9, spitch=11, kpitch=22, kyaw=14, hyaw=38, fhx=.60, fhz=-.56, wa=-14, nhx=-.34, nhz=-.73)
_s2 = pose(hx=.05, hz=1.38, hpitch=10, spitch=13, kpitch=26, kyaw=12, hyaw=36, fhx=.63, fhz=-.52, wa=-9, nhx=-.36, nhz=-.72)
drawn("seek", play([(7, _s0), (8, _s1), (25, _s2)], IDLE))

# ------------------------------------------------------------------ 36 ticks: down for a breath, and up with the lantern, as high as she can reach. Two dry knocks, then silence
_l0 = pose(hx=-.03, hz=1.30, hpitch=10, spitch=12, kpitch=30, kyaw=16, hyaw=50, fhx=.30, fhz=-.66, wa=-32, nhx=-.30, nhz=-.74)
_l1 = pose(hx=.05, hz=1.40, hpitch=-2, spitch=-2, kpitch=0, kyaw=14, hyaw=36, fhx=.72, fhz=-.02, wa=-24, nhx=-.32, nhz=-.70)
_l2 = pose(hx=.02, hz=1.455, nfa=24, nfz=.185, ffa=28, ffz=.20, hpitch=-5, spitch=-9, kpitch=-24, kyaw=12, hyaw=40, fhx=.46, fhz=.66, wa=80, nhx=.02, nhz=-.36, nhy=-.27, nel=-120, nw=24)
_l3 = pose(hx=.0, hz=1.42, hpitch=-3, spitch=-6, kpitch=-17, kyaw=13, hyaw=44, fhx=.58, fhz=.54, wa=52, nhx=.02, nhz=-.33, nhy=-.27, nel=-120, nw=48, va=6, cl=16)
_f = play([(4, _l0), (3, _l1), (4, _l2), (25, _l3)], _s2)
_open, _shut = _f[3][1], {**_f[3][1], "cl": 1}
drawn("lift", _f[:3] + [(4, _open), (2, _shut), (5, _open), (2, _shut), (12, {**_open, "cl": 5})], events={"knock1": 4, "knock2": 6})

# ------------------------------------------------------------------ and the light falls. One arm, all of her behind it
_k0 = pose(shoe=0, hx=.14, hz=1.31, hpitch=22, spitch=20, kpitch=32, kyaw=6, hyaw=20, syaw=-8, nfx=.40, ffx=-.30, ffa=30, ffz=.20, fhx=.70, fhz=-.34, wa=-52, nhx=-.60, nhz=-.28, nhy=-.02, nel=185, va=-14, cl=12)
_k1 = pose(shoe=0, hx=.13, hz=1.30, hpitch=23, spitch=24, kpitch=37, kyaw=6, hyaw=22, syaw=-6, nfx=.40, ffx=-.30, ffa=30, ffz=.20, fhx=.62, fhz=-.50, wa=-72, nhx=-.56, nhz=-.40, nel=188, va=-8)
_k2 = pose(hx=.06, hz=1.35, hpitch=11, spitch=16, kpitch=26, kyaw=12, hyaw=34, fhx=.58, fhz=-.54, wa=-40, nhx=-.38, nhz=-.66)
_g = play([(2, _k0), (3, _k1), (3, _k2)], _l3, late={0: 1, 1: 1, 2: 1})
drawn("strike", _g, events={"hit": 0})

# ------------------------------------------------------------------ and her lantern is out. For the first time she is helpless: she bends down and looks for the flame
_d0 = pose(hx=-.03, hz=1.385, hpitch=0, spitch=2, kpitch=16, kyaw=20, hyaw=44, fhx=.44, fhz=-.26, wa=6, nhx=-.26, nhz=-.70, nhy=-.10)
_d1 = pose(hx=-.10, hz=1.36, hpitch=18, spitch=20, kpitch=40, kyaw=18, hyaw=40, fhx=.54, fhz=-.36, wa=4, nhx=.10, nhz=-.72, nhy=-.18, nel=-160, open=1, nw=20, nr=-80, vs=-8)
_d2 = pose(hx=-.20, hz=1.34, hpitch=30, spitch=30, kpitch=46, kyaw=14, hyaw=38, fhx=.44, fhz=-.40, wa=8, nhx=.54, nhz=-.64, nhy=-.24, nel=-140, open=1, nw=34, nr=-85, f0=.05, f1=.12, f2=.20, f3=.28, f4=.1, fan=10, vs=0)
_d3 = pose(hx=-.19, hz=1.32, hpitch=33, spitch=32, kpitch=58, kyaw=22, kroll=-8, hyaw=40, fhx=.44, fhz=-.36, wa=12, nhx=.50, nhz=-.70, nhy=-.24, nel=-140, open=1, nw=52, nr=-85, f0=.15, f1=.22, f2=.30, f3=.36, f4=.2, fan=8, vs=4)
_dk = play([(5, _d0), (7, _d1), (22, _d2), (16, _d3)], _k2)
drawn("dark", _dk)
# ------------------------------------------------------------------ there it is again. She takes herself together, from below upwards, the head last
_r0 = pose(hx=-.15, hz=1.35, hpitch=22, spitch=22, kpitch=24, kyaw=16, hyaw=40, fhx=.46, fhz=-.48, wa=8, nhx=.32, nhz=-.70, nhy=-.22, nel=-140, open=1, nw=10, nr=-80, f0=.3, f1=.35, f2=.4, f3=.45, vs=-10)
_r1 = pose(hx=-.05, hz=1.38, hpitch=8, spitch=8, kpitch=20, kyaw=16, hyaw=42, fhx=.46, fhz=-.60, wa=0, nhx=-.18, nhz=-.76, nhy=-.12)
_r2 = pose(hz=1.40, hpitch=1, spitch=-1, kpitch=3, kyaw=15, nhx=-.26)
drawn("relight", play([(6, _r0), (6, _r1), (8, _r2)], _d3))

# ------------------------------------------------------------------ struck: a wooden doll. The joints give, one after the other
_a0 = pose(hx=-.07, hz=1.38, hpitch=-6, spitch=-20, kpitch=-40, kyaw=20, kroll=-6, hyaw=46, fhx=.56, fhz=-.16, wa=26, nhx=-.44, nhz=-.62, nel=190, va=-14, cl=16)
_a1 = pose(hx=-.04, hz=1.375, hpitch=4, spitch=8, kpitch=20, kyaw=18, hyaw=46, fhx=.42, fhz=-.62, wa=-20, nhx=-.22, nhz=-.77)
drawn("hurt", play([(5, _a0), (7, _a1)], IDLE))
_b0 = pose(hx=-.18, hz=1.33, hpitch=24, spitch=38, kpitch=74, kyaw=24, hyaw=36, fhx=.34, fhz=-.72, wa=-46, nhx=-.02, nhz=-.77, nhy=-.16, nel=200, va=6)
_b1 = pose(hx=-.09, hz=1.36, hpitch=11, spitch=18, kpitch=44, kyaw=20, hyaw=40, fhx=.42, fhz=-.66, wa=-22, nhx=-.16, nhz=-.77, nhy=-.10)
drawn("hurt2", play([(5, _b0), (7, _b1)], IDLE))
# broken: thrown back, then she goes down where she stands, and the robe lies round her
_g0 = pose(hx=-.13, hz=1.34, hpitch=-12, spitch=-24, kpitch=-48, kyaw=18, kroll=-6, hyaw=46, nfx=.30, fhx=.54, fhz=.36, wa=70, nhx=-.56, nhz=-.40, nhy=-.02, nel=175, va=-20, cl=22)
_kn = pose(shoe=0, hx=-.06, hz=.76, hpitch=12, spitch=30, kpitch=66, kyaw=24, hyaw=38, nfx=-.48, nfz=.20, nfa=70, nfy=-.08, nt=10, nk=-10, ffx=-.44, ffz=.20, ffa=70, ffy=.07, ft=6, fk=-10, kneels=1,
           fhx=.50, fhz=-.46, fhy=.02, fel=-80, wa=4, nhx=.06, nhz=-.74, nhy=-.24, nel=190, va=20, flare=.05)
_g1 = pose(_kn, hx=-.10, hz=1.06, hpitch=6, spitch=14, kpitch=22, kroll=6, nfx=-.36, nfz=.22, nfa=40, ffx=-.10, ffz=.13, ffa=0, kneels=0, fhx=.46, fhz=-.36, wa=22, nhx=-.30, nhz=-.70, nhy=-.10, va=0)
_n0, _n1, _n2 = _kn, pose(_kn, hz=.768, spitch=26, kpitch=54, kroll=8), pose(_kn, hz=.756, spitch=33, kpitch=74, kroll=-7)
_f = play([(6, _g0), (8, _g1), (14, _n0), (14, _n1), (14, _n2)], IDLE)
drawn("stagger", _f[:2])
drawn("stunned", play([(14, _n0), (14, _n1), (14, _n2)], loop=True), loop=True)
_u0 = pose(shoe=0, hx=-.10, hz=1.16, hpitch=18, spitch=26, kpitch=60, kyaw=22, hyaw=40, fhx=.46, fhz=-.62, wa=-8, nhx=-.08, nhz=-.76, nhy=-.14)
_u1 = pose(hx=-.04, hz=1.36, hpitch=5, spitch=6, kpitch=28, kyaw=18, hyaw=42, fhx=.46, fhz=-.63, wa=-8, nhx=-.22, nhz=-.77)
drawn("rise", play([(8, _u0), (9, _u1)], _n0))
