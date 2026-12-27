"""Continuity Clerk. Every move is slow, exact and a little contemptuous: nothing swings that he has not told to, only the hem of the robe lives. When
he calls up the wall the hand does it alone, as if it signed a paper; the rest of him hardly bothers. Struck, he folds like a paper figure:
hard creases, no weight, and unfolds again from below, the head last.

Every drawing is written as a pose of its own. What hangs loose is worked out here, on the whole stretch of time a move takes, with the way
the game carries him in it (`way`), and written into the poses as points: robe, pale panel, hair, cape, and the swing of the seal.
"""
import math

import numpy as np

import clerk as K
import rig
from rig import DEFAULT, Clip

CLIPS = {}
STEP = 4                                                # steps of the cloth in one tick

BASE = dict(hx=0, hz=1.345, hyaw=46, hpitch=-1, hroll=0, spitch=-3, syaw=2, sroll=0, kpitch=-13, kyaw=13, kroll=0,
            nfx=-.24, nfy=-.06, nfz=.12, nfa=0, nt=58, nk=25, ffx=.25, ffy=.05, ffz=.12, ffa=0, ft=12, fk=10,
            nhx=-.47, nhz=-.83, nhy=.02, nel=200, fhx=.36, fhz=-.62, fhy=-.02, fel=-70, wa=-28, wy=0, wr=150,
            f0=.16, f1=.24, f2=.30, f3=.36, f4=.45, fan=5, da=0, dy=-24, dt=0, cp=0, cr=0, stands=0,
            wind=0, lift=0, flare=0, spread=14, sway=0, wave=0)


def pose(base=BASE, **k):
    return {**DEFAULT, **base, **k}


# ------------------------------------------------------------------ cloth, hair, cape and seal
RB = {b: np.linalg.inv(np.array(K.REST[b])) for b in ("spine", "chest", "head")}
N = K.ROWS
SEG = {"c": np.array([l / (N - 1) for _, l, _ in K.ROBE]), "p": np.array([l / (N - 1) for _, l, _ in K.PANEL])}
TOP = {"c": np.array([tuple(K.strand(k)[0]) for k in range(len(K.ROBE))]), "p": np.array([tuple(K.strand(k, K.PANEL)[0]) for k in range(len(K.PANEL))])}
ANGLE = {"c": np.radians([a for a, _, _ in K.ROBE]), "p": np.radians([a for a, _, _ in K.PANEL])}
PART = {"c": np.interp(np.arange(len(K.ROBE)), [0, 1, 2, len(K.ROBE) - 3, len(K.ROBE) - 2, len(K.ROBE) - 1], [-1, -.35, 0, 0, .35, 1]), "p": np.zeros(len(K.PANEL))}      # which way each strand moves when the slit opens
HAIR = np.array([[tuple(p) for p in K.lock(k)] for k in range(len(K.LOCKS))])
FAR = {"c": (.04, .10, .18, .27, .36), "p": (.03, .07, .12, .18, .25)}      # so far each point of a strand may be from where it would hang


def _go(M, pts):
    return pts @ M[:3, :3].T + M[:3, 3]


def legs(T, kneels=False):
    """The legs as a row of balls: (middle, radius)."""
    q, r = [], []
    for t in "NF":
        h, k, a = (np.array(T[b + t].translation) for b in ("thigh", "shin", "foot"))
        d = np.array(T["foot" + t].col[1])[:3]
        for u in np.linspace(0, 1, 6):
            q.append(h + (k - h) * u); r.append(.140 - .045 * u)
        for u in np.linspace(.2, 1, 5):
            q.append(k + (a - k) * u); r.append(.095 - .022 * u)
        q.append(a + d * .17); r.append(.05)
        q.append(a - d * (.10 if kneels else .07)); r.append(.085 if kneels else .05)       # on his knees the heels stand up under the cloth
    q.append(np.array(T["hips"].translation) + np.array([0, 0, .06])); r.append(.205)
    return np.array(q), np.array(r)


def drape(T, P, which):
    """How the cloth would hang if he stood still like this: straight down from the waist, a little outward, over whatever stands out further
    above it, a hip, a knee, a heel; on the floor it spreads. -> the links of every strand, and what it must not go into"""
    M = np.array(T["spine"])
    fwd, lat = M[:3, 2] * (1, 1, 0), M[:3, 0] * (1, 1, 0)
    lat = lat / np.linalg.norm(lat)
    fwd = np.array([lat[1], -lat[0], 0.0])
    top = _go(M @ RB["spine"], TOP[which])
    axis = _go(M @ RB["spine"], np.array([0, 0, K.WAIST[2]]))
    axis[2] = 0
    Q, R = legs(T, P["stands"] > 0)
    if which == "p":
        R = R - .052
    n = len(top)
    p, links, need = top, [], []
    wide = K.WAIST[1] - (.01 if which == "c" else .035)
    for i in range(N - 1):
        a = ANGLE[which] + np.radians(P["spread"]) * PART[which] * (i + 1) / (N - 1)
        r = fwd * np.cos(a)[:, None] + lat * np.sin(a)[:, None]
        reach = (Q - axis) @ r.T + R[:, None]                     # how far every ball stands out, for every strand
        L = SEG[which]
        s = np.zeros(n)
        # as wide as a bell, whatever is in it
        bell = (.245 if which == "c" else .190) + P["flare"] * (i + 1) / (N - 1) + (np.array([f for _, _, f in K.ROBE]) if which == "c" else 0)
        for _ in range(44):
            d = (r * s[:, None] - np.array([0, 0, 1.0])) / np.sqrt(1 + s * s)[:, None]
            e = p + d * L[:, None]
            h = np.where(Q[:, 2:3] >= e[None, :, 2] - .03, reach, -9).max(0)
            h = np.maximum(h, wide + bell * (top[:, 2] - e[:, 2]))
            if which == "c":                                 # it spans from one thing that stands out to the next: no dents and no bumps
                for _ in range(3):
                    h[1:-1] = np.maximum(h[1:-1], (h[:-2] + h[2:]) * .49)
            low = ((e - axis) @ r.T).diagonal() < h - .002
            if not low.any():
                break
            s = np.where(low & (s < 9), s * 1.08 + .025, s)
        e = p + d * L[:, None]
        flat = e[:, 2] < .035                                     # it lies on the floor
        if flat.any():
            dz = np.maximum(p[:, 2] - .035, 0)
            out = np.sqrt(np.maximum(L * L - np.minimum(dz, L) ** 2, 0)) * .8
            e = np.where(flat[:, None], np.stack([p[:, 0], p[:, 1], np.full(n, .035)], 1) + r * out[:, None] * .14, e)
        links.append(e - p)
        need.append((r, reach, Q[:, 2]))
        p = e
    return top, np.stack(links, 1), need, axis


def hang(at, times, end, way=lambda t: 0.0, before=70, loop=False):
    """at(t): the pose at a tick. -> where everything loose is at each of `times`"""
    dt = 1 / (60 * STEP)
    out, want, n = {}, sorted(set(times)), 0
    p, v, was = {}, {}, {}
    swing, cape = np.zeros(4), np.zeros(4)                # seal: ahead, to the viewer, and how fast; cape: back, away from him
    hand, back = None, None
    t0 = -before if not loop else -3 * end
    for tick in range(int(max(want) - t0) + 2):
        t = t0 + tick
        P = at(t % end if loop else max(t, 0.0))
        T = rig.solve(P, K.D)
        X = np.array([way(t) if (loop or t > 0) else 0.0, 0, 0])
        now = {}
        for w in "cp":
            top, links, need, axis = drape(T, P, w)
            now[w] = (top + X, links, need, axis + X)
        m = np.array(T["head"]) @ RB["head"]
        goal = _go(m, HAIR.reshape(-1, 3)).reshape(HAIR.shape) + X
        now["h"] = (goal[:, 0], np.diff(goal, axis=1), None, None)
        gust = .5 * math.sin(t * .23) + .5 * math.sin(t * .11 + 1.3)
        for w in "cph":
            top, links, need, axis = now[w]
            m_ = links.shape[1]
            if w not in p:
                p[w] = np.concatenate([top[:, None], top[:, None] + np.cumsum(links, 1)], 1)
                v[w] = np.zeros_like(p[w])
                was[w] = top
            seg = np.linalg.norm(links, axis=2)
            hangs = np.cumsum(links, 1)
            for s in range(STEP):
                root = was[w] + (top - was[w]) * (s + 1) / STEP
                step = (top - was[w]) / STEP
                q, u = p[w], v[w]
                old = q.copy()
                hold = np.array([.95, .88, .80, .72, .66])[:m_] if w != "h" else np.array([.9, .8, .7])
                q[:, 0] = root
                q[:, 1:] += step[:, None] * hold[None, :, None]
                for i in range(1, m_ + 1):
                    d = links[:, i - 1]
                    if i > 1:                              # what the part before it does, the next one goes on doing
                        d = d + (q[:, i - 1] - q[:, i - 2] - links[:, i - 2]) * .72
                    k = (190.0 if w != "h" else 420.0) / (.6 + .4 * i)
                    a = (q[:, i - 1] + d - q[:, i]) * k
                    a[:, 0] += P["wind"] * (.5 + .5 * i) + gust * i * (.35 if w != "h" else .8) * (P["sway"] == 0)
                    a[:, 2] += P["lift"] * (.5 + .5 * i) - (3 if w == "h" else 0)
                    if P["sway"]:                          # a breath of air that runs round and down it once in a round
                        late = np.arange(len(q)) * .055 + i * .11
                        a[:, 0] += P["sway"] * i * np.sin(math.tau * (P["wave"] - late))
                        a[:, 2] += P["sway"] * i * .45 * np.sin(math.tau * (P["wave"] - late - .2))
                    u[:, i] += (a - u[:, i] * (14 if w != "h" else 13)) * dt
                    q[:, i] += u[:, i] * dt
                for i in range(1, m_ + 1):                 # it does not stretch, does not go into him, nor through the floor
                    here, push = q[:, i].copy(), 0
                    if need is not None:
                        r, reach, high = need[i - 1]
                        h = np.where(high[:, None] >= q[None, :, i, 2] - .03, reach, -9).max(0)
                        short = h - ((q[:, i] - axis) * r).sum(1)
                        push = np.maximum(short, 0)[:, None]
                        q[:, i] += r * push
                    d = q[:, i] - q[:, i - 1]
                    d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6)
                    if i > 1:                              # and never folds back on itself
                        e = q[:, i - 1] - q[:, i - 2]
                        e /= np.maximum(np.linalg.norm(e, axis=1, keepdims=True), 1e-6)
                        c, most = np.sum(d * e, 1, keepdims=True), math.radians(46 if w != "h" else 30)
                        side = d - e * c
                        side /= np.maximum(np.linalg.norm(side, axis=1, keepdims=True), 1e-6)
                        d = np.where(c < math.cos(most), e * math.cos(most) + side * math.sin(most), d)
                    q[:, i] = q[:, i - 1] + d * seg[:, i - 1:i]
                    if need is not None:                   # what is pushed out takes along all that hangs on it, and gets no speed from it
                        go = (q[:, i] - here) * (push > 0)
                        q[:, i + 1:] += go[:, None]
                        old[:, i:] += go[:, None] * .85
                    if need is not None:                   # nor does it fly further from where it would hang than heavy cloth can
                        off = q[:, i] - hangs[:, i - 1] - root
                        l = np.linalg.norm(off, axis=1, keepdims=True)
                        off = off * (1 - np.minimum(1, FAR[w][i - 1] / np.maximum(l, 1e-6)))
                        q[:, i] -= off
                        old[:, i] -= off
                        q[:, i, 2] = np.maximum(q[:, i, 2], .03)
                u[:, 1:] = (q - old)[:, 1:] / dt - step[:, None] * hold[None, :, None] / dt
                u[:, 0] = 0
                fast = np.linalg.norm(u, axis=2, keepdims=True)
                u *= np.minimum(1, 5.0 / np.maximum(fast, 1e-6))
            was[w] = top
        # the seal hangs from the wrist: it stays behind and comes after. The cape stays behind the shoulder
        W = np.array(T["handN"])[:3, 3] + X
        C = np.array(T["chest"])
        S = _go(C @ RB["chest"], np.array([0, -.04, K.SH + .05])) + X
        if hand is None:
            hand, back = [W, np.zeros(3)], [S, np.zeros(3)]
        vw, vs = (W - hand[0]) * 60, (S - back[0]) * 60
        aw, as_ = (vw - hand[1]) * 60, (vs - back[1]) * 60
        hand, back = [W, vw], [S, vs]
        cy, sy = math.cos(math.radians(P["dy"])), math.sin(math.radians(P["dy"]))
        ahead, toward = np.clip(aw[0] * cy - aw[1] * sy, -60, 60), np.clip(-(aw[0] * sy + aw[1] * cy), -60, 60)
        free = 1 - P.get("stands", 0)                      # it stands on the floor
        for _ in range(STEP):
            swing[2:] += (np.array([-ahead, -toward * .5]) * .9 * free - swing[:2] * 34 - swing[2:] * 5.0) * dt
            swing[:2] += swing[2:] * dt
        f = C[:3, 2] * (1, 1, 0)
        f /= np.linalg.norm(f)
        cape_a = np.array([np.clip(as_ @ f, -50, 50), np.clip(as_[2], -50, 50)])
        for _ in range(STEP):
            cape[2:] += (np.array([cape_a[0] * 1.0, -cape_a[1] * .9]) - cape[:2] * 60 - cape[2:] * 8) * dt
            cape[:2] += cape[2:] * dt
        while n < len(want) and t >= want[n] - 1e-6:
            got = {}
            for w in "cph":
                q = p[w] - X
                for k in range(q.shape[0]):
                    for i in range(q.shape[1]):
                        got[f"{w}{k:x}{i}x"], got[f"{w}{k:x}{i}y"], got[f"{w}{k:x}{i}z"] = (float(x) for x in q[k, i])
            got["da"] = P["da"] + math.degrees(float(np.clip(swing[0], -.7, .7))) * free
            got["dt"] = P["dt"] + math.degrees(float(np.clip(swing[1], -.3, .3))) * free
            # the upper arm lifts the cape
            ua = (C[:3, :3] @ RB["chest"][:3, :3]).T @ np.array(T["uarmN"])[:3, 1]
            back_, away = math.degrees(math.atan2(-ua[0], max(-ua[2], .05))), math.degrees(math.atan2(-ua[1], max(-ua[2], .05)))
            got["cp"] = P["cp"] + (back_ - 6) * (.80 if back_ > 6 else .5) + math.degrees(float(np.clip(cape[0], -.6, .6)))
            got["cr"] = P["cr"] + max(away - 16, 0) * .7 + math.degrees(float(np.clip(cape[1], -.1, .6)))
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


def reach(p, tag, at):
    """The same pose with that wrist at a place in the world."""
    T = rig.solve(p, K.D)
    mid = T["chest"].translation + (T["chest"].to_3x3() @ K.Vector((0, 1, 0))) * K.SHUP
    h = tag.lower() + "h"
    return {**p, h + "x": at[0] - mid.x, h + "y": at[1] - mid.y, h + "z": at[2] - mid.z}


# ------------------------------------------------------------------ he stands. Nothing moves but the hem
IDLE = pose()


def _idle(t):
    return pose(sway=.34, wave=t / 78.0)


drawn("idle", play([(26, _idle(i * 26.0)) for i in range(3)], loop=True, exact=_idle), loop=True)

# ------------------------------------------------------------------ the walk: long even steps, the head stays level, as if he were drawn along on a string
TICKS, DUTY, FRONT, BACK = 80.0, .62, .50, -.49         # a foot is on the ground for DUTY of the round, and goes from FRONT to BACK under him meanwhile
STRIDE = (FRONT - BACK) / DUTY / TICKS                  # cells he moves on in a tick of the drawings, so that no foot slides (Walker.stride)


def _flat(x, a):
    """The ankle over a foot that is planted at x and tipped: over its ball (a > 0) or its heel."""
    r = math.radians(abs(a))
    c, s = math.cos(r), math.sin(r)
    return (x + .22 - .22 * c + .12 * s, .22 * s + .12 * c, a) if a > 0 else (x - .085 + .085 * c - .12 * s, .085 * s + .12 * c, a)


def _foot(u):
    u %= 1.0
    if u < DUTY:
        x = FRONT + (BACK - FRONT) * u / DUTY
        a = -13 * max(1 - u / .08, 0) if u < .30 else 34 * max((u - .36) / (DUTY - .36), 0) ** 1.7
        return _flat(x, a)
    w = (u - DUTY) / (1 - DUTY)
    (x0, z0, a0), (x1, z1, a1) = _flat(BACK, 34), _flat(FRONT, -13)
    e = w * w * (3 - 2 * w)
    v = STRIDE * TICKS * (1 - DUTY) * .6                 # it leaves the ground and comes down as fast as the ground goes by
    x = x0 + (x1 - x0) * e - v * (w * (1 - w) ** 2 - w * w * (1 - w)) * .5
    z = z0 + (z1 - z0) * e + .045 * math.sin(math.pi * w) ** 1.3
    a = a0 + 12 * math.sin(math.pi * min(w * 2.4, 1)) + (a1 - a0) * min(w * 1.1, 1) ** 1.2
    return x, z, a


def _walk(t):
    u = t / TICKS
    nx, nz, na = _foot(u)
    fx, fz, fa = _foot(u + .5)
    w = lambda late, n=1: math.sin(math.tau * n * (u - late))
    return pose(hx=.0, hz=1.312 + .012 * w(.06, 2), hyaw=38 + 7 * w(.02), hroll=1.5 * w(.0), hpitch=2, spitch=-3 + 1.0 * w(.12, 2), syaw=6 - 8 * w(.08), sroll=-1.5 * w(.05),
                kpitch=-11, kyaw=12, nfx=nx, nfz=nz, nfa=na, nfy=-.075, nt=14, nk=8, ffx=fx, ffz=fz, ffa=fa, ffy=.06, ft=6, fk=8,
                nhx=-.49 - .055 * w(.16), nhz=-.835 + .012 * w(.2, 2), nhy=.0, fhx=.30 + .085 * w(.15), fhz=-.76 + .02 * w(.2, 2), fhy=-.04, fel=-75, wa=-52 + 14 * w(.27), wr=140, spread=9)


drawn("walk", play([(5, _walk(i * 5.0)) for i in range(16)], way=lambda t: STRIDE * t, loop=True, exact=_walk), loop=True)

# ------------------------------------------------------------------ he turns through the front, behind his seal: it goes across before him, the robe comes round after. In the last drawing he already looks the other way
_t0 = pose(hyaw=72, syaw=14, kyaw=58, kpitch=-9, hz=1.335, nfx=-.20, nt=80, ffx=.20, ft=45, nhx=-.24, nhz=-.80, nhy=-.46, dy=-8, dt=9, nel=190, fhx=.30, fhz=-.70, fhy=-.16, wa=-60, spread=6)
_t1 = pose(hyaw=102, syaw=12, kyaw=132, kpitch=-10, hz=1.325, nfx=-.17, nt=110, nfz=.13, nfa=8, ffx=.19, ft=80, nhx=.02, nhz=-.80, nhy=-.48, dy=4, dt=9, nel=200, fhx=.34, fhz=-.66, fhy=-.26, wa=-95, wr=100, spread=4, flare=.06)
_t2 = pose(hyaw=134, syaw=6, kyaw=164, kpitch=-13, hz=1.34, nfx=-.22, nt=165, ffx=.22, ft=120, nhx=.30, nhz=-.80, nhy=-.46, dy=18, dt=11, nel=215, fhx=.40, fhz=-.60, fhy=-.16, wa=-110, wr=60, spread=6, flare=.04)
drawn("turn", play([(6, _t0), (5, _t1), (6, _t2)], IDLE))

# ------------------------------------------------------------------ the call: 48 ticks. The hand goes to the belt as if for a pen, up, offers the ring, writes, lifts the pen; then it shuts
_c0 = pose(hz=1.318, hx=-.02, hpitch=2, spitch=3, kpitch=-5, kyaw=20, hyaw=54, syaw=6, fhx=.21, fhz=-.44, fhy=-.22, fel=-50, wa=-62, wr=70, f0=.35, f1=.55, f2=.65, f3=.7, f4=.8, fan=2)
_c1 = pose(hz=1.340, hpitch=0, spitch=-3, kpitch=-11, hyaw=48, syaw=4, fhx=.47, fhz=.02, fhy=-.08, fel=-75, wa=-48, wr=150, f0=.45, f1=.55, f2=.6, f3=.65, f4=.6, fan=3)
_c2 = pose(wind=-1, hz=1.358, hx=.01, hpitch=-3, spitch=-8, kpitch=-20, hyaw=42, syaw=-2, fhx=.56, fhz=.50, fhy=.0, fel=-60, wa=106, wr=70, f0=-.10, f1=-.02, f2=.05, f3=.10, f4=.0, fan=14)
_c3 = pose(wind=-2.2, hpitch=-2, spitch=-4, kpitch=-15, hyaw=44, fhx=.72, fhz=.02, fhy=.0, fel=-80, wa=8, wr=-34, f0=.06, f1=.20, f2=.26, f3=.28, f4=.05, fan=11)
_c4 = pose(wind=-3, hpitch=0, spitch=-2, kpitch=-12, hyaw=42, syaw=0, fhx=.86, fhz=.04, fhy=-.02, fel=-80, wa=-26, wr=112, f0=.04, f1=.62, f2=.74, f3=.80, f4=.75, fan=2)
_c5 = pose(wind=-3.4, hz=1.350, hx=-.035, hpitch=-5, spitch=-7, kpitch=-19, hyaw=50, syaw=4, fhx=.52, fhz=.36, fhy=-.04, fel=-45, wa=82, wr=150, f0=.02, f1=.50, f2=.66, f3=.72, f4=.7, fan=3)
_h0 = pose(wind=-7, hz=1.312, hx=.055, hpitch=5, spitch=5, kpitch=-4, kyaw=10, hyaw=30, syaw=-8, nfa=16, nfz=.163, nhx=-.46, nhz=-.80, da=-12, cp=10, fhx=1.02, fhz=-.10, fhy=.06, fel=-85, wa=-9, wr=150, f0=-.12, f1=-.10, f2=-.08, f3=-.04, f4=.0, fan=16)
_h1 = pose(wind=-4, hz=1.335, hx=.02, hpitch=0, spitch=-2, kpitch=-13, hyaw=42, fhx=.84, fhz=-.24, fhy=.0, fel=-85, wa=-34, wr=170, f0=.45, f1=.60, f2=.70, f3=.75, f4=.7, fan=4)
_b0 = pose(wind=-2, hz=1.340, hx=.01, fhx=.58, fhz=-.36, fhy=-.02, fel=-90, wa=-2, wr=160, f0=.30, f1=.40, f2=.46, f3=.52, f4=.5, fan=5)
_b1 = pose(fhx=.45, fhz=-.55, fhy=-.02, fel=-80, wa=-14, wr=152, f0=.12, f1=.20, f2=.26, f3=.32, fan=6)
_b2 = pose(fhx=.375, fhz=-.63, fhy=-.02, fel=-72, wa=-36, wr=150)
_f = play([(7, _c0), (3, _c1), (4, _c2), (14, _c3), (10, _c4), (10, _c5), (5, _h0), (17, _h1), (7, _b0), (7, _b1), (8, _b2)], IDLE)
drawn("call", _f[:6], events={"hit": 6})
drawn("hold", _f[6:8])
drawn("back", _f[8:])

# ------------------------------------------------------------------ struck: a paper figure. It folds in one hard crease, and unfolds from below, the head last
_a0 = pose(hz=1.335, hx=.03, hpitch=-4, spitch=-30, kpitch=-54, kyaw=20, kroll=-6, hyaw=44, nfx=-.27, ffx=.24, ffa=-10, ffz=.135, nhx=-.56, nhz=-.72, nhy=.0, da=-14, fhx=.66, fhz=-.08, fhy=-.04, fel=-60, wa=-72, wr=170, f0=.3, f1=.35, f2=.4, f3=.45, f4=.3)
_a1 = pose(hz=1.32, hx=-.03, hpitch=6, spitch=14, kpitch=18, kyaw=20, kroll=4, hyaw=46, nhx=-.38, nhz=-.84, fhx=.30, fhz=-.74, fhy=-.06, wa=-78, wr=160, f0=.3, f1=.35, f2=.4, f3=.45)
drawn("hurt", play([(5, _a0), (7, _a1)], IDLE))
_l0 = pose(hz=1.30, hx=-.20, hpitch=26, spitch=52, kpitch=92, kyaw=30, kroll=0, hyaw=34, nfx=-.22, ffx=.26, nhx=-.16, nhz=-.90, nhy=-.10, fhx=.20, fhz=-.86, fhy=.04, fel=-60, nel=200, wa=-84, wr=170, f0=.15, f1=.2, f2=.25, f3=.3)
_l1 = pose(hz=1.33, hx=-.09, hpitch=10, spitch=30, kpitch=58, kyaw=26, hyaw=40, nhx=-.32, nhz=-.86, nhy=-.02, fhx=.24, fhz=-.82, fhy=.0, fel=-65, wa=-74, wr=160)
_l0, _l1 = reach(_l0, "N", (-.34, -.37, 1.04)), reach(_l1, "N", (-.48, -.26, 1.10))
drawn("hurt2", play([(5, _l0), (7, _l1)], IDLE))
# broken: thrown open to the sky, then he folds up in three creases, knees, waist, neck; the seal stands on its rim and holds him
_s0 = pose(hz=1.30, hx=-.10, hpitch=-14, spitch=-26, kpitch=-50, kyaw=18, kroll=-6, hyaw=46, nfx=-.42, nfa=10, nfz=.15, ffx=.30, ffa=-18, ffz=.16, nhx=-.60, nhz=-.60, nhy=-.02, da=-30, nel=170, fhx=.56, fhz=.46, fhy=.0, fel=-40, wa=104, wr=20, f0=-.05, f1=.10, f2=.22, f3=.30, f4=-.1, fan=20)
_knee = pose(hz=.720, hx=-.02, hpitch=20, spitch=42, kpitch=86, kyaw=24, hyaw=36, nfx=-.50, nfz=.285, nfa=62, nfy=-.10, nt=14, nk=-8, ffx=-.40, ffz=.285, ffa=62, ffy=.08, ft=8, fk=-8, fhx=.12, fhz=-.86, fhy=.06, fel=-40, wa=-70, wr=170, f0=.2, f1=.25, f2=.3, f3=.35, dy=-10, da=0, stands=1, nel=170, spread=6)
SEALED = (-.50, -.16, K.DROP + K.SEAL + .012)           # where his wrist is while the seal stands on the floor
_s1 = pose(_knee, hz=.98, hx=-.10, hpitch=8, spitch=24, kpitch=30, kroll=8, nfx=-.36, nfz=.236, nfa=38, ffx=.02, ffz=.13, ffa=8, fhx=.42, fhz=-.46, wa=-30, stands=.6)
_s1 = reach(_s1, "N", (-.54, -.12, 1.12))
_k0, _k1, _k2 = (reach(reach(p, "F", (.44, .10, .385)), "N", SEALED) for p in (pose(_knee), pose(_knee, hz=.727, spitch=37, kpitch=76, kroll=10, sroll=2), pose(_knee, hz=.716, spitch=44, kpitch=94, kroll=-9, sroll=-2)))
_f = play([(6, _s0), (8, _s1), (14, _k0), (14, _k1), (14, _k2)], IDLE)
drawn("stagger", _f[:2])
drawn("stunned", play([(14, _k0), (14, _k1), (14, _k2)], loop=True), loop=True)
_r0 = pose(hz=1.16, hx=-.12, hpitch=30, spitch=46, kpitch=88, kyaw=26, hyaw=38, nfx=-.24, ffx=.22, nhx=-.26, nhz=-.84, nhy=-.08, fhx=.32, fhz=-.82, fhy=.04, fel=-60, wa=-76, wr=170)
_r1 = pose(hz=1.325, hx=-.04, hpitch=4, spitch=12, kpitch=42, kyaw=20, hyaw=44, nhz=-.86, fhx=.38, fhz=-.75, wa=-58, wr=158)
_r0 = reach(_r0, "N", (-.44, -.34, 1.00))
drawn("rise", play([(8, _r0), (9, _r1)], _k0))
