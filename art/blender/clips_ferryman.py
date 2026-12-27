"""Pole Ferryman. He has stood on a boat all his life: his weight is low, the hips go first, the chest follows, the pole last, and he is never quite
upright. All he has to say he says with his hands: both at the rear end of the pole, a long thrust; slid to its middle, a low sweep.

Feet, hands and pole are given in cells of the world, seen from the point between his feet. Cape, sash and hair are not posed: they are worked out here
on the whole stretch of time a move takes, with the way the game carries him in it, and written into the poses as points.
"""
import math

import numpy as np
from mathutils import Vector

import ferryman as R
import rig
from rig import DEFAULT, Clip

CLIPS = {}
STEP = 4                                                # steps of the cloth in one tick
CLOTH = dict(wind=0.0, lift=0.0, flare=0.0)
GUARD = dict(hx=-.03, hz=1.145, hyaw=40, hpitch=-3, spitch=1, syaw=4, kpitch=-4, kyaw=20, nfx=-.58, nfy=-.12, nfz=.16, nfw=78, ffx=.52, ffy=.12, ffz=.16, ffw=-14, nel=-150, fel=-110, nk=168, fk=14)
FIST = R.D["hand"] * .6
HELD = .30                                              # so far apart the fists are at the rear end of the pole
Kx, Kz = R.KNUCKLE


def tread(z, a):
    """No finger and no thumb of a foot goes into the ground: how high its ankle has to be when it is tilted by a."""
    s, c = math.sin(math.radians(abs(a))), math.cos(math.radians(a))
    return max(z, Kz + Kx * s + (R.ANKLE - Kz) * c if a > 0 else R.ANKLE * c + (R.BACK - .02) * s)


def reach(p, tag, goal):
    """Moves the target of a hand until its palm lies at goal. Returns where the palm is: an arm is only so long."""
    a, h = ("nh", "handN") if tag == "N" else ("fh", "handF")
    for _ in range(14):
        T = rig.solve(p, R.D)
        q = T[h].translation + T[h].col[1].xyz * FIST
        sh = T["uarm" + tag].translation
        mid = T["chest"] @ Vector((0, R.SH_UP, 0))
        d = goal - q
        if d.length < .002:
            break
        v = mid + Vector((p[a + "x"], p[a + "y"], p[a + "z"])) + d - sh
        most = R.D["uarm"] + R.D["farm"]
        if v.length > most:
            v *= most / v.length
        p[a + "x"], p[a + "y"], p[a + "z"] = v + sh - mid
    return q


short = {}


def pose(base=None, pole=None, at=(.85, 1.72), palm=None, name="", **k):
    """pole: (x, z, angle, depth, towards the viewer) of the near fist on it. at: how far from its rear end the near and the far fist are. palm: where the
    near hand is if it has let go (x, z, depth)."""
    p = {**DEFAULT, **R.MORE, **CLOTH, **GUARD, **(base or {}), **k}
    p["nfz"], p["ffz"] = tread(p["nfz"], p["nfa"]), tread(p["ffz"], p["ffa"])
    x, z, a, y, w = (*pole, *(-.36, -6)[len(pole) - 3:]) if len(pole) < 5 else pole
    p.update(qx=x, qz=z, qa=a, qy=y, qw=w, gn=at[0], gf=at[1], grab=1 if palm is None else 0)
    u, near = R.way(a, w), Vector((x, y, z))
    miss = []
    if palm is None:
        miss.append(reach(p, "N", near) - near)
    else:
        reach(p, "N", Vector((palm[0], palm[2] if len(palm) > 2 else -.34, palm[1])))
    far = near + u * (at[1] - at[0])
    miss.append(reach(p, "F", far) - far)
    if max(q.length for q in miss) > .02:
        short[name or str(len(short))] = [tuple(round(v, 2) for v in q) for q in miss]
    return p


# ------------------------------------------------------------------ what hangs on him
class Cloth:
    """Strands of points: the first `held` of each go with a bone, the others hang, are blown and lag."""

    def __init__(self, bone, strands, held, round_, stiff, follow, wide=None):
        self.bone, self.held, self.stiff, self.follow = bone, held, stiff, follow
        self.back = np.linalg.inv(np.array(R.REST[bone]))
        self.rest = np.array([[tuple(p) for p in s] for s in strands])
        self.long = np.linalg.norm(np.diff(self.rest, axis=1), axis=2)
        self.round = np.array(round_)                      # which way each strand looks, seen from above: forward, to the far side
        self.wide = np.linalg.norm(np.diff(self.rest, axis=0), axis=2) * 1.35 + .02 if wide else None
        self.p = self.v = None
        self.arms = [np.clip(self.round @ np.array([0, sd]), 0, 1)[:, None] ** 1.5 for sd in (-1.0, 1.0)]         # how much of each strand lies over that arm

    def begin(self, m, X):
        self.p = self.rest @ m[:3, :3].T + m[:3, 3] + X
        self.v = np.zeros_like(self.p)


def _unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-6)


def _out(p, a, b, r0, r1, side):
    """Pushes points out of a limb, more to that side of it."""
    d = b - a
    u = np.clip(((p - a) @ d) / max(d @ d, 1e-9), 0, 1)[..., None]
    q, r = p - (a + u * d), r0 + (r1 - r0) * u
    l = np.linalg.norm(q, axis=-1, keepdims=True)
    w = _unit(q * 1.0 + side)
    b_ = np.sum(q * w, axis=-1, keepdims=True)
    far = -b_ + np.sqrt(np.maximum(b_ * b_ - l * l + r * r, 0))
    return np.where(l < r, p + w * far, p)


def _limit(d, ref, most):
    c = np.sum(d * ref, axis=1, keepdims=True)
    lim = math.cos(math.radians(most))
    side = _unit(d - ref * c)
    return np.where(c < lim, ref * lim + side * math.sin(math.radians(most)), d)


def _systems():
    face = lambda a: (math.cos(math.radians(a)), math.sin(math.radians(a)))
    return [Cloth("chest", [R.strand(k) for k in range(len(R.CAPE))], 2, [face(a) for a, _ in R.CAPE], 1.0, .30, True),
            Cloth("hips", [R.tail(k) for k in range(len(R.SASH))], 1, [(1, 0)] * len(R.SASH), 1.0, .05)]


def hang(at, times, end, way=lambda t: 0.0, before=60, loop=False):
    """at(t): the pose at a tick. Where all the points are at each of `times`, and how far the lock swings. way(t): how far he has been carried."""
    dt, out, want, n = 1 / (60 * STEP), {}, sorted(set(times)), 0
    S = _systems()
    hair, hv, last = 0.0, 0.0, None
    t0 = -before if not loop else -3 * end
    for s in range(int((max(want) - t0) * STEP) + 1):
        t = t0 + s / STEP
        P = at(t % end if loop else max(t, 0.0))
        X = np.array([way(t) if (loop or t > 0) else 0.0, 0, 0])
        T = rig.solve(P, R.D)
        J = {b: np.array(T[b].translation) for b in ("uarmN", "uarmF", "farmN", "farmF", "handN", "handF", "thighN", "thighF", "shinN", "shinF", "footN", "footF", "hips", "chest", "neck")}
        for c in S:
            m = np.array(T[c.bone]) @ c.back
            if c.p is None:
                c.begin(m, X)
            goal = c.rest @ m[:3, :3].T + m[:3, 3] + X      # where they were if the cloth were made of wood
            old = c.p.copy()
            p, v = c.p, c.v
            p[:, :c.held] = goal[:, :c.held]
            fwd, lat = _unit(m[:3, 0] * (1, 1, 0)), _unit(m[:3, 1] * (1, 1, 0))
            out_ = c.round[:, :1] * fwd + c.round[:, 1:] * lat
            air = np.array([(way(t) - way(t - 1)) * 60 * (.45 if loop else .0), 0, 0])
            ways = []
            for i in range(c.held, p.shape[1]):
                stiffly = goal[:, i] - goal[:, i - 1]
                d = _unit(out_ * ((.42 if c.held == 2 else .10) + P["flare"]) + np.array([0, 0, -1.0])) * (1 - c.follow) + _unit(stiffly) * c.follow
                if c.held == 2:                              # over a raised arm the cape lies like a sleeve
                    for g, w in zip("NF", c.arms):
                        d = _unit(d * (1 - .72 * w) + (_unit(J["farm" + g] - J["uarm" + g]) + out_ * .30) * .72 * w)
                d = _unit(d) * c.long[:, i - 1:i]
                ways.append(d)
                k = i - c.held
                if k > 0:                                    # it goes on the way the part before it has been bent
                    d = d + (p[:, i - 1] - p[:, i - 2] - ways[-2]) * .62 * c.long[:, i - 1:i] / c.long[:, i - 2:i - 1]
                a = (p[:, i - 1] + d - p[:, i]) * 230 * c.stiff / (.6 + .4 * k)
                a[:, 0] += P["wind"] * (.6 + .4 * k)
                a[:, 2] += P["lift"] * (.6 + .4 * k)
                v[:, i] += (a - (v[:, i] - air) * (11 if c.held == 2 else 15)) * dt
                p[:, i] = p[:, i] + v[:, i] * dt
            for _ in range(3):
                for i in range(c.held, p.shape[1]):          # every link keeps its length and does not fold back on itself
                    d = _unit(p[:, i] - p[:, i - 1])
                    e = p[:, i - 1] - p[:, i - 2] if i > 1 else np.tile([0, 0, -1.0], (len(p), 1))
                    d = _limit(d, _unit(e), 62 if i == c.held and c.held == 2 else 46 if i > 1 else 105)
                    d = _limit(d, _unit(ways[i - c.held]), (34, 46, 56)[i - c.held] if c.held == 2 else 34 + 13 * i)      # heavy cloth
                    p[:, i] = p[:, i - 1] + d * c.long[:, i - 1:i]
                if c.held == 2:                              # and never flies over his face
                    p[:, 2:, 2] = np.minimum(p[:, 2:, 2], p[:, 1:2, 2] + .07 * np.arange(1, p.shape[1] - 1))
                q = p - X
                if c.wide is not None:                       # it is one cloth: neighbours do not part, and do not run into each other
                    for k in range(q.shape[0] - 1):
                        d = q[k + 1, c.held:] - q[k, c.held:]
                        l = np.linalg.norm(d, axis=1, keepdims=True)
                        w = c.wide[k, c.held:, None]
                        d *= (np.clip(l, w * .42, w * 1.15) - l) / np.maximum(l, 1e-6) * .5
                        q[k + 1, c.held:] += d
                        q[k, c.held:] -= d
                    free = q[:, c.held:]
                    free = _out(free, J["hips"], J["neck"], .150, .150, out_[:, None, :] * .3)
                    for g in "NF":
                        free = _out(free, J["uarm" + g], J["farm" + g], .112, .104, out_[:, None, :] * .05 + np.array([0, 0, .45]))
                        free = _out(free, J["thigh" + g], J["shin" + g], .190, .200, np.array([0, -.25, .35]))
                        free = _out(free, J["farm" + g], J["hand" + g], .084, .070, out_[:, None, :] * .05 + np.array([0, .30 if g == "N" else 0, .05]))
                        fist = J["hand" + g] + (J["hand" + g] - J["farm" + g]) * .18         # and falls behind his hands, not over them
                        free = _out(free, fist, fist + .01, .115, .115, np.array([0, .45, .10]))
                    q[:, c.held:] = free
                else:                                        # the sash falls before his legs, never through them
                    free = q[:, c.held:]
                    for g in "FN":
                        side = np.array([.02, -.35, .0])
                        free = _out(free, J["thigh" + g], J["shin" + g], .195, .215, side)
                        free = _out(free, J["shin" + g], J["foot" + g], .235, .120, side)
                    for g in "FN":                           # it goes round the outside of a hand
                        fist = J["hand" + g] + (J["hand" + g] - J["farm" + g]) * .18
                        free = _out(free, J["farm" + g], fist, .13, .16, np.array([.45, 0, -.1]) if P["hz"] < .7 else np.array([.05, .1, 0]))
                    q[:, c.held:] = free
                    q[..., 2] = np.maximum(q[..., 2], .10)
                p[:] = q + X
            v[:, c.held:] = (p - old)[:, c.held:] / dt * .999
        now = np.array(T["head"])[:3, 3] + X
        go = (now - last) / dt if last is not None else np.zeros(3)
        last = now
        hv += ((min(max(go[0] * 9.0 + go[2] * -5.0, -55), 55) - hair) * 300 - hv * 14) * dt
        hair += hv * dt
        while n < len(want) and t >= want[n] - 1e-6:
            got = dict(hb=float(np.clip(hair, -60, 60)))
            for c, letter in zip(S, "cs"):
                for k in range(c.p.shape[0]):
                    for i in range(c.p.shape[1]):
                        for a, z in zip("xyz", c.p[k, i] - X - (0, .045 * (letter == "s" and k == 0 and i > 0), 0)):      # one end of the sash lies before the other
                            got[f"{letter}{k:x}{i}{a}"] = float(z)
            out[want[n]] = got
            n += 1
    return out


def between(keys):
    """The pose at any moment between the drawings, for the cloth."""
    ts = [k[0] for k in keys]

    def at(t):
        if t <= ts[0]:
            return keys[0][1]
        for (a, p), (b, q) in zip(keys, keys[1:]):
            if t <= b:
                u = (t - a) / max(b - a, 1e-6)
                return {k: p[k] + (q[k] - p[k]) * u for k in p if k in q}
        return keys[-1][1]
    return at


def play(drawings, start=None, way=lambda t: 0.0, loop=False, ahead=.5, exact=None, before=60):
    """[(ticks, pose)] -> the same with everything loose in it. A drawing shows the moment it begins, or a little later (ahead)."""
    keys, times, t = [], [], 0
    lead = 4 if start else 0
    for d, p in drawings:
        keys.append((t + lead, p))
        if not loop and d > 3:
            keys.append((t + lead + d - 3, p))
        times.append(t + lead + (0 if loop else max(min(d * ahead, d - 3, 4), 0)))
        t += d
    if start:
        keys = [(0, start)] + keys
    if loop:
        keys.append((t, keys[0][1]))
    got = hang(exact or between(keys), times, t + lead, lambda s: way(s - lead), before, loop)
    return [(d, {**p, **got[x], "hb": p["hb"] + got[x]["hb"]}) for (d, p), x in zip(drawings, times)]


def drawn(name, clips, loop=False, events=None):
    """A clip drawing by drawing: [(ticks, pose)]"""
    times, t = [], 0
    for d, _ in clips:
        times.append((t, d))
        t += d
    find = {round(a, 3): p for (a, _), (_, p) in zip(times, clips)}
    at = lambda t: find.get(round(t, 3)) or clips[max(k for k, (s, _) in enumerate(times) if s <= max(t, 0) + 1e-6)][1]
    CLIPS[name] = Clip(name, [], times, loop=loop, func=at, events=events)


# ------------------------------------------------------------------ he stands on his guard, as on a boat. The game lets him breathe
IDLE = pose(pole=(-.47, 1.07, 17), name="idle")
drawn("idle", play([(16, IDLE)], loop=True), loop=True)
# and as long as he sees nobody: upright, the pole beside him like a mast
REST = pose(hx=-.02, hz=1.265, hyaw=30, hpitch=-2, hroll=-3, spitch=2, sroll=3, syaw=2, kpitch=-3, kyaw=16, nfx=-.10, nfy=-.10, nfw=6, ffx=.09, ffy=.12, ffw=-6, nk=20, fk=10, fel=-100, nel=-160,
            pole=(.48, 1.00, 90, -.02, 0), at=(1.00, 1.50), palm=(-.10, .98, -.36), name="rest")
drawn("rest", play([(16, REST)], loop=True), loop=True)

# ------------------------------------------------------------------ the walk: low, the hips lead, and his feet feel for the ground with their fingers first
TICKS, DUTY, FRONT, BACK = 64.0, .60, .47, -.60
STRIDE = (FRONT - BACK) / DUTY / TICKS                  # cells he moves on in a tick of the drawings, so that no foot slides (Walker.stride)


def _flat(x, a):
    """The ankle over a foot that is planted at x and stands on its fingers, tipped by a."""
    r = math.radians(max(a, 0))
    c, s = math.cos(r), math.sin(r)
    return x + Kx - Kx * c + (R.ANKLE - Kz) * s, Kz + Kx * s + (R.ANKLE - Kz) * c, a


def _foot(u):
    """x, z, tilt, how much its fingers are curled"""
    u %= 1.0
    if u < DUTY:
        a = 26 * max(1 - u / .11, 0) ** 1.3 if u < .30 else 58 * max((u - .38) / (DUTY - .38), 0) ** 1.7
        return *_flat(FRONT + (BACK - FRONT) * u / DUTY, a), 0
    w = (u - DUTY) / (1 - DUTY)
    (x0, z0, a0), (x1, z1, a1) = _flat(BACK, 58), _flat(FRONT, 26)
    e = w * w * (3 - 2 * w)
    v = STRIDE * TICKS * (1 - DUTY) * .6                 # it leaves the ground and comes down as fast as the ground goes by
    x = x0 + (x1 - x0) * e - v * (w * (1 - w) ** 2 - w * w * (1 - w)) * .5
    z = z0 + (z1 - z0) * e + .15 * math.sin(math.pi * w) ** 1.2
    return x, z, a0 + (a1 - a0) * e + 8 * math.sin(math.pi * w), 34 * math.sin(math.pi * min(w * 1.25, 1))


def _walk(t):
    u = t / TICKS
    nx, nz, na, nc = _foot(u)
    fx, fz, fa, fc = _foot(u + .5)
    w = lambda late, n=1: math.cos(math.tau * n * (u - late))           # 1 when it is due, and again a step (n=2) or two steps later
    return pose(hx=.02 + .025 * w(.22, 2), hz=1.125 - .036 * w(.06, 2), hyaw=30 - 17 * w(.0), hroll=-7 * w(.20), hpitch=-3 + 1.5 * w(.1, 2), spitch=6 + 3 * w(.16, 2), syaw=6 + 13 * w(.08), sroll=9 * w(.24),
                kpitch=1 + 1.2 * w(.2, 2), kyaw=18 + 2 * w(.1), nfx=nx, nfz=nz, nfa=na, nfc=nc, nfy=-.10, nfw=6, ffx=fx, ffz=fz, ffa=fa, ffc=fc, ffy=.10, ffw=-6, nk=20, fk=10,
                pole=(-.40 - .045 * w(.14), 1.095 + .028 * w(.12, 2), 17 + 5 * w(.20) + 1.5 * w(.2, 2), -.36, -6), at=(.85, 1.66), name=f"walk{t:.0f}")


drawn("walk", [(4, q) for _, q in play([(4, _walk(i * 4.0)) for i in range(16)], way=lambda t: STRIDE * t, loop=True, exact=_walk)], loop=True)

# ------------------------------------------------------------------ back, if she is inside: the pole keeps her off, the feet feel behind him
BACKWARDS = .05                                         # cells a tick (Ferryman steps back so fast)
_b = dict(hz=1.05, hyaw=36, hpitch=2, spitch=8, syaw=2, kpitch=0, kyaw=14, nfw=30, ffw=-6, nk=150, fk=14)
drawn("back", play([
    (6, pose(_b, hx=.02, hz=1.09, nfx=-.22, nfz=.27, nfa=34, nfc=30, ffx=.12, pole=(-.42, 1.12, 9), name="back0")),
    (6, pose(_b, hx=-.10, hz=1.04, hroll=4, nfx=-.70, nfz=.20, nfa=22, nfc=10, ffx=.42, ffa=16, pole=(-.46, 1.08, 6), name="back1")),
    (6, pose(_b, hx=-.08, hz=1.02, nfx=-.80, ffx=.58, ffz=.30, ffa=40, ffc=30, pole=(-.46, 1.04, 5), name="back2")),
    (6, pose(_b, hx=.0, hz=1.07, hroll=-4, nfx=-.50, ffx=.12, ffz=.24, ffa=24, ffc=22, pole=(-.42, 1.08, 8), name="back3")),
], way=lambda t: -BACKWARDS * t, loop=True), loop=True)

# ------------------------------------------------------------------ he turns on the spot: the head first, then the hips; the pole goes over him, upright
drawn("turn", play([
    (5, pose(hx=.0, hz=1.10, hyaw=62, syaw=6, hpitch=0, spitch=3, kyaw=88, kpitch=2, nfx=-.40, nfw=40, ffx=.36, ffz=.22, ffa=20, ffw=0, nk=165, fk=15, pole=(-.36, 1.02, 48, -.42, 0), at=(.90, 1.55), name="turn0")),
    (6, pose(hx=.0, hz=1.06, hyaw=100, syaw=4, hpitch=0, spitch=3, kyaw=150, kpitch=2, nfx=-.36, nfw=30, ffx=.32, ffw=-26, nk=172, fk=8, pole=(-.02, 1.00, 92, -.50, 0), at=(1.00, 1.50), name="turn1")),
    (5, pose(hx=.02, hz=1.09, hyaw=138, syaw=-2, hpitch=0, spitch=3, kyaw=166, kpitch=0, nfx=-.40, nfz=.22, nfa=20, nfw=60, ffx=.44, ffw=-10, nk=172, fk=8, pole=(-.28, 1.34, 142, -.40, 0), at=(1.62, .95), name="turn2")),
], IDLE))

# ------------------------------------------------------------------ the thrust: 34 of warning, 4 of blow, 52 behind the pole. Then the sweep: 30, 4 and 40
END = (.13, .13 + HELD)
LUNGE = .9                                              # so far the thrust carries him
WIND = [
    (4, pose(hx=-.02, hz=1.17, hyaw=42, spitch=0, nfx=-.58, pole=(-.36, 1.20, 9), at=(.60, 1.30), name="wind0")),
    (5, pose(hx=-.09, hz=1.13, hyaw=46, hpitch=-4, spitch=-1, pole=(-.48, 1.24, 3), at=(END[0], .72), name="wind1")),
    (6, pose(hx=-.25, hz=1.05, hyaw=50, hpitch=-11, spitch=-7, syaw=6, kpitch=0, nfx=-.62, ffx=.56, ffa=0, pole=(-.76, 1.20, 1), at=END, name="wind2")),
    (12, pose(hx=-.32, hz=1.01, hyaw=52, hpitch=-16, spitch=-13, syaw=8, kpitch=8, nfx=-.62, ffx=.58, pole=(-.93, 1.19, .5), at=END, name="wind3")),
    (7, pose(hx=-.37, hz=.96, hyaw=55, hpitch=-19, spitch=-16, syaw=10, kpitch=12, nfx=-.62, ffx=.54, ffz=.27, ffa=-16, ffc=-14, pole=(-1.01, 1.23, 1), at=END, name="wind4")),
]
_long = dict(nfw=16, ffw=-4, nk=30, fk=30, nel=-100, fel=-100)
STRIKE = [
    (3, pose(_long, hx=-.80, hz=.87, hyaw=20, hpitch=36, spitch=10, syaw=-2, kpitch=5, kyaw=12, nfx=-1.50, nfa=50, ffx=.08, pole=(.20, 1.40, 0, -.26, 0), at=END, qb=5, name="strike0")),
    (4, pose(_long, hx=-.76, hz=.83, hyaw=16, hpitch=42, spitch=12, syaw=-4, kpitch=8, kyaw=8, nfx=-1.50, nfa=56, ffx=.08, pole=(.23, 1.37, -1, -.26, 0), at=END, qb=-9, name="strike1")),
    (5, pose(_long, hx=-.76, hz=.92, hyaw=24, hpitch=26, spitch=12, syaw=0, kpitch=14, kyaw=12, nfx=-1.44, nfa=34, ffx=.08, pole=(.18, 1.39, 0, -.26, 0), at=END, qb=5, name="strike2")),
]
_hung = dict(_long, hx=-.86, hz=.93, hyaw=28, hpitch=14, spitch=29, syaw=0, kpitch=50, kyaw=16, nfx=-1.40, nfa=0, nfw=44, ffx=.08)
SPENT = [(5, pose(_hung, pole=(.12, 1.36, -1, -.28, 0), at=END, qb=-5, name="spent"))]
SPENT += [(d, {**SPENT[0][1], "qb": b}) for d, b in ((6, 3), (7, -3), (26, 0))]      # only the pole goes on trembling
SHIFT = [
    (4, pose(hx=-.40, hz=1.07, hyaw=24, hpitch=6, spitch=8, syaw=0, kpitch=2, nfx=-1.02, nfz=.22, nfa=36, nfw=30, ffx=.30, nk=60, fk=20, pole=(-.42, 1.25, 4, -.30, -4), at=(.13, 1.12), name="shift0")),
    (4, pose(hx=-.20, hz=1.10, hyaw=38, hpitch=0, spitch=4, syaw=6, nfx=-.66, ffx=.46, pole=(-.50, 1.06, 15), at=(.86, 1.62), name="shift1")),
    (14, pose(hx=-.08, hz=.71, hyaw=66, hpitch=14, spitch=12, syaw=8, sroll=-6, kpitch=2, kyaw=18, nfx=-.72, ffx=.62, nfw=70, nk=140, fk=36, pole=(-.46, .62, 23), at=(1.12, 1.70), name="shift2")),
    (8, pose(hx=-.18, hz=.67, hyaw=76, hpitch=16, spitch=14, syaw=16, sroll=-9, kpitch=6, kyaw=18, nfx=-.72, ffx=.62, nfw=70, nk=140, fk=40, pole=(-.66, .62, 17, -.44, 20), at=(1.12, 1.70), name="shift3")),
]
_low = dict(nfw=30, ffw=-8, nk=60, fk=40, kyaw=12)
SWEEP = [
    (2, pose(_low, hx=-.02, hz=.64, hyaw=58, hpitch=32, spitch=18, syaw=8, kpitch=8, nfx=-.84, nfa=30, ffx=.56, pole=(.16, .46, -2, -.56, 14), at=(1.10, 1.60), qb=-7, name="sweep0")),
    (3, pose(_low, hx=.16, hz=.59, hyaw=18, hpitch=46, spitch=18, syaw=2, kpitch=16, nfx=-.98, nfa=56, ffx=.56, pole=(.78, .34, -2, -.38, -4), at=(1.02, 1.55), qb=8, name="sweep1")),
    (7, pose(_low, hx=.12, hz=.62, hyaw=14, hpitch=42, spitch=20, syaw=-6, kpitch=18, kyaw=6, nfx=-.98, nfa=46, ffx=.54, pole=(.60, .33, -4, -.26, -18), at=(1.05, 1.58), qb=-3, name="sweep2")),
    (12, pose(_low, hx=-.08, hz=.50, hyaw=66, hpitch=21, spitch=24, syaw=0, sroll=2, kpitch=2, kyaw=20, nfx=-.72, nfw=74, ffx=.64, nk=130, fk=46, pole=(-.16, .20, 0, -.42, 0), at=(1.24, 1.74), name="sweep3")),
    (20, pose(hx=-.06, hz=.95, hyaw=42, hpitch=8, spitch=14, syaw=4, kpitch=6, nfx=-.60, ffx=.54, pole=(-.44, .80, 9), at=(1.00, 1.72), name="sweep4")),
]
T0 = 34


def _way(t):
    u = min(max((t - T0) / 3.0, 0), 1)
    return LUNGE * (1 - (1 - u) ** 2)


_all = play(WIND + STRIKE + SPENT + SHIFT + SWEEP, IDLE, lambda t: .45 * _way(t))       # the cloth would fly over his head
assert [sum(d for d, _ in q) for q in (WIND, STRIKE + SPENT, SHIFT, SWEEP)] == [34, 56, 30, 44]
_n = np.cumsum([0] + [len(q) for q in (WIND, STRIKE, SPENT, SHIFT, SWEEP)])
_part = [_all[a:b] for a, b in zip(_n, _n[1:])]
_part[2] = [(d, {**_part[2][-1][1], "qb": p["qb"]}) for d, p in _part[2]]              # one body
drawn("wind", _part[0])
drawn("thrust", _part[1], events={"hit": 0})
drawn("spent", _part[2])
drawn("shift", _part[3])
drawn("sweep", _part[4], events={"hit": 0})

# ------------------------------------------------------------------ being struck
drawn("hurt", play([
    (5, pose(hx=-.18, hz=1.12, hyaw=44, syaw=12, hpitch=-14, spitch=-16, sroll=-5, kpitch=-34, kyaw=28, kroll=-8, nfx=-.62, ffx=.44, ffz=.30, ffa=-22, ffc=-16, pole=(-.58, 1.22, 40), name="hurt0")),
    (7, pose(hx=-.12, hz=1.09, hyaw=40, hpitch=0, spitch=6, kpitch=8, kroll=4, nfx=-.60, ffx=.48, pole=(-.52, 1.06, 22), name="hurt1")),
], IDLE))
drawn("hurt2", play([
    (5, pose(hx=-.20, hz=1.00, hyaw=40, hpitch=24, spitch=34, syaw=2, kpitch=54, kyaw=26, kroll=6, nfx=-.62, ffx=.46, pole=(-.34, .92, -8), name="hurt20")),
    (7, pose(hx=-.13, hz=1.05, hyaw=40, hpitch=10, spitch=20, kpitch=26, kyaw=22, nfx=-.60, ffx=.50, pole=(-.42, 1.00, 5), name="hurt21")),
], IDLE))
# broken: the pole is knocked up and one hand off it. Then it stands on the boards, and he hangs on it and sways like a man on a boat that has lost its way
_hang = dict(hyaw=34, hpitch=2, spitch=20, syaw=0, kyaw=26, nfx=-.74, nfa=52, nfw=10, ffx=.42, ffw=-4, nk=0, fk=20, nel=-100, fel=-90)
_SWAY = [pose(_hang, hx=x, hz=z, sroll=r, kpitch=k, kroll=r * 1.5, pole=(.52 - b * .021, 1.22, 90 + b, -.24, 0), at=(1.22, 1.46), name=f"sway{i}")
         for i, (x, z, r, k, b) in enumerate(((-.24, .76, 5, 44, 7), (-.18, .74, 0, 56, 4), (-.10, .76, -5, 48, 0)))]
_dizzy = play([(14, _SWAY[0]), (14, _SWAY[1]), (14, _SWAY[2])], loop=True)
_fall = play([
    (6, pose(hx=-.26, hz=1.07, hyaw=48, syaw=22, hpitch=-20, spitch=-18, sroll=-8, kpitch=-36, kyaw=34, kroll=-8, nfx=-.66, ffx=.40, ffz=.42, ffa=-30, ffc=-20, pole=(-.36, 1.42, 60, -.30, 0), at=(1.10, 1.62), palm=(-.98, 1.72, -.40), name="stagger0")),
    (8, _SWAY[0]),
], IDLE)
drawn("stagger", [_fall[0], (8, _dizzy[0][1])])
drawn("stunned", _dizzy + [_dizzy[1]], loop=True)       # there and back again: the last drawing is the second once more
drawn("rise", play([(8, pose(hx=-.06, hz=.92, hyaw=42, hpitch=8, spitch=10, kpitch=4, kyaw=22, nfx=-.54, ffx=.42, nk=150, fk=24, pole=(.18, 1.10, 74, -.32, 0), at=(1.12, 1.62), name="rise0"))], _dizzy[2][1]) + [(6, _part[4][4][1])])
if short:
    print("out of reach:", short)
