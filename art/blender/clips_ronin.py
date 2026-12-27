"""Backstreet Ronin. He is about WHEN: he does as little as he can, and the longer he stands still the worse it gets. So there is nothing in him that
fidgets: every move goes out of one stillness into the next, quick at first and then slower and slower. Only the coat is late, always.

Feet, hands, scabbard and katana are given in cells of the world, seen from the point between his feet. The coat below the waist is not posed: it is
worked out here on the whole stretch of time a move takes, with the way the game carries him in it, and written into the poses as points.
"""
import math

import numpy as np
from mathutils import Matrix, Vector

import ronin as R
import rig
from rig import DEFAULT, Clip

CLIPS = {}
STEP = 4                                                # steps of the cloth in one tick
CLOTH = dict(wind=0.0, lift=0.0, flare=0.0, stream=0.0, up=0.0, spread=1.0, wave=0.0, stiff=1.0, long=1.0, over=0.0)
STAND = dict(hx=-.01, hz=1.245, hyaw=30, hpitch=2, spitch=3, syaw=4, kpitch=4, kyaw=20, nfx=-.13, nfy=-.12, nfz=.13, ffx=.13, ffy=.12, ffz=.13, nel=-170, fel=-150, nk=4, fk=4)
FIST = R.D["hand"] * .6


def tread(z, a):
    """No toe and no heel goes into the ground: how high the ankle has to be for a foot that is tilted by a."""
    a = math.radians(a)
    return max(z, .13 * math.cos(a) + (.29 if a > 0 else .11) * abs(math.sin(a)))


def reach(p, tag, goal):
    """Moves the target of a hand until its palm lies at goal. Returns where the palm is: an arm is only so long."""
    a, h = ("nh", "handN") if tag == "N" else ("fh", "handF")
    for _ in range(12):
        T = rig.solve(p, R.D)
        q = T[h].translation + T[h].col[1].xyz * FIST
        sh = T["uarm" + tag].translation
        mid = T["chest"] @ Vector((0, R.SH_UP, 0))
        d = goal - q
        if d.length < .002:
            break
        v = mid + Vector((p[a + "x"], p[a + "y"], p[a + "z"])) + d - sh
        most = R.D["uarm"] + R.D["farm"]
        if v.length > most:                                # further than the arm is long the next round would start from nowhere
            v *= most / v.length
        v = v + sh - mid
        p[a + "x"], p[a + "y"], p[a + "z"] = v
    return q


short = {}


def pose(base=None, saya=None, hold=.05, out=0.0, sword=None, palm=None, name="", **k):
    """saya: (x, z, angle, depth, towards the viewer) of its mouth. hold: how far from the mouth the far hand has it. out: how far the katana is
    drawn, if it is still in there. sword: (x, z, angle, depth, towards the viewer) of the fist, once it is out. palm: where the near hand is if
    it holds nothing (x, z, depth)."""
    p = {**DEFAULT, **R.MORE, **CLOTH, **STAND, **(base or {}), **k}
    p["nfz"], p["ffz"] = tread(p["nfz"], p["nfa"]), tread(p["ffz"], p["ffa"])
    x, z, a, y, w = (*saya, *(-.05, 0)[len(saya) - 3:])
    p.update(sx=x, sz=z, sa=a, sy=y, sw=w)
    u = R.way(a, w)
    mouth = Vector((x, y, z))
    miss = [reach(p, "F", mouth + u * hold) - mouth - u * hold]
    mouth += miss[0]                                       # what a hand holds goes with it
    p.update(sx=mouth.x, sy=mouth.y, sz=mouth.z)
    if sword:
        x, z, a, y, w = (*sword, *(-.35, 0)[len(sword) - 3:])
        v = R.way(a, w)
        p.update(ka=a, kw=w, fist=1)
        q = reach(p, "N", Vector((x, y, z)))
        miss.append(q - Vector((x, y, z)))
        g = q + v * R.HOLD
        p.update(kx=g.x, ky=g.y, kz=g.z)
    else:
        g = mouth - u * out
        p.update(kx=g.x, ky=g.y, kz=g.z, ka=p["sa"], kw=p["sw"], kr=p["sr"], fist=1 if palm is None else 0)
        if p["fist"]:
            miss.append(reach(p, "N", g - u * R.HOLD) - g + u * R.HOLD)
        else:
            reach(p, "N", Vector((palm[0], palm[2] if len(palm) > 2 else -.30, palm[1])))
    if max(q.length for q in miss) > .02:
        short[name or str(len(short))] = [round(q.length, 3) for q in miss]
    return p


# ------------------------------------------------------------------ the coat
RB = np.linalg.inv(np.array(R.REST["hips"]))
COAT = np.array([[tuple(p) for p in R.strand(k)] for k in range(len(R.COAT))])
LONG = np.linalg.norm(np.diff(COAT, axis=1), axis=2)
WIDE = np.linalg.norm(np.diff(COAT, axis=0), axis=2) * 1.45 + .03
ROUND = np.array([(math.cos(math.radians(a)), math.sin(math.radians(a))) for a, _ in R.COAT])
# where a strand slips to when a leg comes in its way: forwards, up, to the far side
SLIP = np.array([(1, 0, .1), (1, .1, .5), (.2, .3, 1), (-.6, .1, .8), (-1, 0, 0), (-.8, 0, -.6), (-.3, .1, -1), (.7, .05, -1), (1, 0, -.4)])
# in the deep stance the far front of the coat falls over the thigh and hangs before it: seen from the middle of the hips
OVER_THIGH = np.array([[(.27, -.205, -.065), (.335, -.250, -.205), (.395, -.270, -.345), (.445, -.275, -.475)],
                       [(.36, -.125, -.045), (.450, -.225, -.150), (.520, -.255, -.285), (.580, -.260, -.415)],
                       [(.33, .010, .000), (.480, -.110, -.045), (.590, -.195, -.150), (.675, -.215, -.275)]])
FAN = np.array([12 - 34 * abs(a - 180) / 150 for a, _ in R.COAT])     # in the wind the back flies highest


def _out(p, a, b, r0, r1, side):
    """Pushes points out of a limb, more to that side of it."""
    d = b - a
    u = np.clip(((p - a) @ d) / max(d @ d, 1e-9), 0, 1)[..., None]
    q, r = p - (a + u * d), r0 + (r1 - r0) * u
    l = np.linalg.norm(q, axis=-1, keepdims=True)
    w = q + side
    w /= np.maximum(np.linalg.norm(w, axis=-1, keepdims=True), 1e-6)
    b_ = np.sum(q * w, axis=-1, keepdims=True)
    far = -b_ + np.sqrt(np.maximum(b_ * b_ - l * l + r * r, 0))
    return np.where(l < r, p + w * far, p)


def _limit(d, ref, most):
    c = np.sum(d * ref, axis=1, keepdims=True)
    lim = math.cos(math.radians(most))
    side = d - ref * c
    side /= np.maximum(np.linalg.norm(side, axis=1, keepdims=True), 1e-6)
    return np.where(c < lim, ref * lim + side * math.sin(math.radians(most)), d)


def _joints(P):
    T = rig.solve(P, R.D)
    return {b: np.array(T[b]) for b in ("hips", "chest", "head")}, {b: np.array(T[b].translation) for b in ("thighN", "thighF", "shinN", "shinF", "footN", "footF")}


def hangs(M, P):
    """The way every link of the coat hangs if he stands still like this: down, and a little outward."""
    fwd, lat = M["hips"][:3, 2] * (1, 1, 0), M["hips"][:3, 0] * (1, 1, 0)
    fwd, lat = fwd / max(np.linalg.norm(fwd), 1e-6), lat / max(np.linalg.norm(lat), 1e-6)
    out = []
    for i in range(LONG.shape[1]):
        d = (ROUND[:, :1] * fwd + ROUND[:, 1:] * lat) * (.12 + .02 * i + P["flare"]) + np.array([0, 0, -1.0])
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        if P["stream"]:                                    # or it stands out in the wind of his own way, like a flag
            a = np.radians(P["up"] + FAN * P["spread"] + 10 * np.sin(math.tau * (P["wave"] - i * .23 - np.arange(len(FAN)) * .06)))
            e = np.stack([-np.cos(a), ROUND[:, 1] * np.sign(lat[1]) * .52, np.sin(a)], 1)
            d = d * (1 - P["stream"]) + e / np.linalg.norm(e, axis=1, keepdims=True) * P["stream"]
            d /= np.linalg.norm(d, axis=1, keepdims=True)
        out.append(d * LONG[:, i:i + 1] * P["long"])
    return np.stack(out, 1)


def hang(at, times, end, way=lambda t: 0.0, before=60, loop=False):
    """at(t): the pose at a tick. Where the points of the coat are at each of `times`, and how far the hair swings. way(t): how far he has been carried."""
    dt, out, want, n = 1 / (60 * STEP), {}, sorted(set(times)), 0
    p = v = None
    hair, hv, last = 0.0, 0.0, None
    t0 = -before if not loop else -3 * end
    for s in range(int((max(want) - t0) * STEP) + 1):
        t = t0 + s / STEP
        P = at(t % end if loop else max(t, 0.0))
        X = np.array([way(t) if (loop or t > 0) else 0.0, 0, 0])
        M, J = _joints(P)
        m = M["hips"] @ RB
        top = COAT[:, :1] @ m[:3, :3].T + m[:3, 3] + X
        ways = hangs(M, P)
        if p is None:
            p = np.concatenate([top, top + np.cumsum(ways, 1)], 1)
            v = np.zeros_like(p)
            last = M["head"][:3, 3] + X
        old = p.copy()
        air = np.array([(way(t) - way(t - 1)) * 60 * (.72 if loop else P["stream"]), 0, 0])        # in a steady walk most of the air goes with him, and stream says itself what the wind does
        p[:, 0] = top[:, 0]
        st = P["stream"]
        for i in range(1, p.shape[1]):
            d = ways[:, i - 1]
            if i > 1:                                      # it goes on the way the part before it has been bent
                d = d + (p[:, i - 1] - p[:, i - 2] - ways[:, i - 2]) * .72 * LONG[:, i - 1:i] / LONG[:, i - 2:i - 1]
            a = (p[:, i - 1] + d - p[:, i]) * (230 * P["stiff"] + 2600 * st) / (.5 + .5 * i)
            a[:, 0] += P["wind"] * (.6 + .4 * i)
            a[:, 2] += P["lift"] * (.6 + .4 * i)
            a[:3] = a[:3] * (1 - P["over"]) + ((M["hips"][:3, 3] + X + OVER_THIGH[:, i - 1] - p[:3, i]) * (420 - 60 * i) + np.array([P["wind"] * .5 * i, 0, 0])) * P["over"]
            v[:, i] += (a - (v[:, i] - air) * (12 + 60 * st)) * dt
            p[:, i] = p[:, i] + v[:, i] * dt
        side = (SLIP[:, :1] * M["hips"][:3, 2] + SLIP[:, 1:2] * np.array([0, 0, 1.0]) + SLIP[:, 2:] * M["hips"][:3, 0])[:, None, :] * .30
        side = side * (1 - st) + np.stack([0 * SLIP[:, 0], ROUND[:, 1] * np.sign(M["hips"][1, 0]) * .5, .16 - .16 * abs(ROUND[:, 1])], 1)[:, None, :] * st      # beside the legs, not over them
        for _ in range(3):
            for i in range(1, p.shape[1]):                 # every link keeps its length and does not fold back on itself
                d = p[:, i] - p[:, i - 1]
                d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6)
                e = p[:, i - 1] - p[:, i - 2] if i > 1 else ways[:, 0]
                d = _limit(d, e / np.maximum(np.linalg.norm(e, axis=1, keepdims=True), 1e-6), 44 if i > 1 else 88)
                p[:, i] = p[:, i - 1] + d * LONG[:, i - 1:i] * P["long"]
            q = p - X
            for k in range(q.shape[0] - 1):                # it is one cloth: neighbours do not part
                d = q[k + 1, 1:] - q[k, 1:]
                l = np.linalg.norm(d, axis=1, keepdims=True)
                d *= (np.minimum(l, WIDE[k, 1:, None] * (1 + .7 * st)) - l) / np.maximum(l, 1e-6) * .5
                q[k + 1, 1:] += d
                q[k, 1:] -= d
            free = q[:, 1:].copy()
            for g in "NF":
                q[:, 1:] = _out(q[:, 1:], J["thigh" + g], J["shin" + g], .205, .222, side)
                q[:, 1:] = _out(q[:, 1:], J["shin" + g], J["foot" + g], .222, .120, side)
            q[:3, 1:] += (free[:3] - q[:3, 1:]) * min(P["over"] * 1.5, 1)
            q[:, 1:] += (free - q[:, 1:]) * st                 # in the wind it is wide enough to pass the legs
            q[:, 1:, 2] = np.maximum(q[:, 1:, 2], .04)
            p[:] = q + X
        v[:, 1:] = (p - old)[:, 1:] / dt * .999
        # the hair: a stiff brush on a spring
        now = M["head"][:3, 3] + X
        go = (now - last) / dt
        last = now
        hv += ((min(max(go[0] * 5.0 + go[2] * -3.0, -34), 34) - hair) * 420 - hv * 24) * dt
        hair += hv * dt
        while n < len(want) and t >= want[n] - 1e-6:
            got = dict(hb=float(np.clip(hair, -34, 34)))
            for k in range(p.shape[0]):
                for i in range(p.shape[1]):
                    for c, z in zip("xyz", p[k, i] - X):
                        got[f"c{k}{i}{c}"] = float(z)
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
    """[(ticks, pose)] -> the same with the coat in it. A drawing shows the moment it begins, or a little later (ahead)."""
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


# ------------------------------------------------------------------ he stands: the katana in his left hand, the other arm hangs. The game lets him breathe
IDLE = pose(spitch=3, kpitch=4, kyaw=20, saya=(.265, 1.355, -105, -.03, 4), hold=.045, palm=(-.13, 1.075, -.44), wind=-.8, name="idle")
drawn("idle", play([(16, IDLE)], loop=True), loop=True)

# ------------------------------------------------------------------ the walk: unhurried, the head stays on one line, the coat does the rest
TICKS, DUTY, FRONT, BACK = 64.0, .58, .54, -.62         # a foot is on the ground for DUTY of the round, and goes from FRONT to BACK under him meanwhile
STRIDE = (FRONT - BACK) / DUTY / TICKS                  # cells he moves on in a tick of the drawings, so that no foot slides (Walker.stride)


def _flat(x, a):
    """The ankle over a foot that is planted at x and tipped: over its ball (a > 0) or its heel."""
    r = math.radians(abs(a))
    c, s = math.cos(r), math.sin(r)
    return (x + .20 - .20 * c + .13 * s, .20 * s + .13 * c, a) if a > 0 else (x - .10 + .10 * c - .13 * s, .10 * s + .13 * c, a)


def _foot(u):
    u %= 1.0
    if u < DUTY:
        a = -17 * max(1 - u / .07, 0) if u < .30 else 50 * max((u - .36) / (DUTY - .36), 0) ** 1.6
        return _flat(FRONT + (BACK - FRONT) * u / DUTY, a)
    w = (u - DUTY) / (1 - DUTY)
    (x0, z0, a0), (x1, z1, a1) = _flat(BACK, 50), _flat(FRONT, -17)
    e = w * w * (3 - 2 * w)
    v = STRIDE * TICKS * (1 - DUTY) * .6                 # it leaves the ground and comes down as fast as the ground goes by
    x = x0 + (x1 - x0) * e - v * (w * (1 - w) ** 2 - w * w * (1 - w)) * .5
    z = z0 + (z1 - z0) * e + .10 * math.sin(math.pi * w) ** 1.2
    return x, z, a0 + 14 * math.sin(math.pi * min(w * 2.2, 1)) + (a1 - a0) * min(w * 1.15, 1) ** 1.3


def _walk(t):
    u = t / TICKS
    nx, nz, na = _foot(u)
    fx, fz, fa = _foot(u + .5)
    w = lambda late, n=1: math.cos(math.tau * n * (u - late))           # 1 when it is due, and again a step (n=2) or two steps later
    return pose(hx=.01 * w(.2, 2), hz=1.165 - .026 * w(.055, 2), hyaw=27 - 9 * w(.02), hroll=-3 * w(.18), hpitch=5 + 1 * w(.1, 2), spitch=5 + 1.5 * w(.14, 2), syaw=6 + 15 * w(.07), sroll=2.5 * w(.22),
                kpitch=5 + 1.2 * w(.2, 2), kyaw=20 + 2 * w(.1), nfx=nx, nfz=nz, nfa=na, nfy=-.10, ffx=fx, ffz=fz, ffa=fa, ffy=.10, nk=6, fk=6,
                saya=(.27 + .035 * w(.12), 1.315 + .018 * w(.12, 2), -124 + 4 * w(.24) + 1.5 * w(.2, 2), .16, 4), hold=.05, nel=-160,
                palm=(-.02 - .27 * w(.13), 1.115 + .035 * w(.13) ** 2 - .03 * w(.13), -.40), wind=-1.5, name=f"walk{t:.0f}")


drawn("walk", [(4, q) for _, q in play([(4, _walk(i * 4.0)) for i in range(16)], way=lambda t: STRIDE * t, loop=True, exact=_walk)], loop=True)

# ------------------------------------------------------------------ he turns on the spot: the head first, then the hips, the coat last
drawn("turn", play([
    (5, pose(hz=1.225, nk=70, fk=45, hyaw=62, syaw=14, hpitch=3, spitch=4, kyaw=74, kpitch=6, nfx=-.12, ffx=.14, nfa=0, ffz=.16, ffa=12, saya=(.24, 1.33, -100, -.20, 4), palm=(-.24, 1.10, -.36), nfw=-20, name="turn0")),
    (4, pose(hz=1.205, nk=115, fk=90, hyaw=104, syaw=10, hpitch=2, spitch=4, kyaw=134, kpitch=6, nfx=-.16, nfy=-.04, nfz=.17, nfa=14, ffx=.16, ffy=.0, saya=(.16, 1.27, -96, -.36, 4), palm=(-.28, 1.12, -.30), nfw=40, ffw=-10, name="turn1")),
    (5, pose(hz=1.225, nk=150, fk=130, hyaw=132, syaw=2, hpitch=2, spitch=4, kyaw=158, kpitch=4, nfx=-.13, nfy=.04, ffx=.14, ffy=-.06, ffz=.16, ffa=10, saya=(-.06, 1.32, -92, -.40, 4), palm=(-.36, 1.12, -.36), nfw=66, ffw=44, name="turn2")),
], IDLE))

# ------------------------------------------------------------------ the blow, one stretch of time: 14 to sink, 21 at most to stand still, 25 from the click to the cut, 9 for the cut, 62 to put the blade away
STANCE = dict(over=1, hx=-.17, hz=.965, hyaw=58, hpitch=9, spitch=11, syaw=14, sroll=-7, kpitch=9, kyaw=34, kroll=-3, nfx=-.62, ffx=.60, nfy=-.10, ffy=.06, nk=150, fk=20, nel=165, fel=-20)
SLANT = (-.12, 1.08, -28, -.42, 8)


def stance(down=0.0, back=0.0, out=0.0, **k):
    x, z, a, y, w = SLANT
    return pose({**STANCE, "hz": STANCE["hz"] - down, "hx": STANCE["hx"] - back}, saya=(x - back, z - down, a, y, w), hold=.30, out=out, **k)


SINK = [
    (3, pose(hz=1.262, hx=-.02, hyaw=36, hpitch=0, spitch=-4, kpitch=-4, kyaw=22, saya=(.17, 1.44, -82, -.14, 4), hold=.09, palm=(-.03, 1.27, -.44), name="sink0")),
    (4, pose(hz=1.115, hx=-.08, hyaw=48, hpitch=7, spitch=8, syaw=10, kpitch=10, kyaw=28, nfx=-.43, nfz=.17, nfa=14, ffx=.38, ffz=.17, ffa=-10, nk=100, nel=170, saya=(-.01, 1.245, -50, -.38, 8), hold=.20, palm=(-.19, 1.34, -.50), name="sink1")),
    (3, stance(.045, .02, hpitch=13, spitch=14, kpitch=17, name="sink2")),
    (2, stance(.022, .01, hpitch=11, spitch=12, kpitch=12, name="sink3")),
    (2, stance(wind=-2.5, name="still")),                  # and this one stays: from here on nothing in him moves
]
HOLDS = [(21, stance(wind=-2.5))]
READY = [(25, stance(.004, out=.17, kpitch=8, wind=-2.5, name="ready"))]
CUT = [
    (2, pose(hx=.20, hz=.90, hyaw=34, hpitch=34, spitch=12, syaw=4, kpitch=12, kyaw=14, nfx=-.90, nfa=50, ffx=.74, ffz=.27, ffa=-14, nk=30, nel=175, fel=-170, stream=.95, up=-6, spread=1.3, wave=.0, long=1.15,
             saya=(-.42, 1.06, -160, -.10, 0), hold=.07, sword=(.46, 1.24, -166, -.46, 6), kr=20, name="cut0")),
    (5, pose(hx=.16, hz=.845, hyaw=0, hpitch=34, spitch=12, syaw=-32, sroll=-4, kpitch=12, kyaw=10, nfx=-1.04, nfa=54, ffx=.94, ffz=.19, ffa=-12, nk=30, fk=40, nel=-90, fel=-170, stream=1, up=-14, spread=1.35, wave=.2, long=1.28,
             saya=(-.66, 1.10, -157, .10, 0), hold=.07, sword=(1.6, 1.45, 1, -.20, 3), kr=0, name="cut1")),
    (2, pose(hx=.06, hz=.875, hyaw=4, hpitch=20, spitch=8, syaw=-26, kpitch=10, kyaw=12, nfx=-.92, nfa=36, ffx=.84, ffz=.17, ffa=-10, nk=30, fk=40, nel=-90, fel=-170, stream=.7, up=-22, spread=.9, wave=.5, long=1.12,
             saya=(-.60, 1.08, -150, .10, 0), hold=.07, sword=(1.4, 1.26, -9, -.40, 14), kr=0, name="cut2")),
]
LUNGE = dict(nfx=-.88, nfa=26, ffx=.82, nk=30, fk=40, nel=-90, fel=-170, kr=0)
OVER = dict(hz=.83, hx=.20, hyaw=10, hpitch=30, spitch=18, syaw=-18, kpitch=24, kyaw=16)
REST = dict(hz=.855, hx=.14, hyaw=14, hpitch=21, spitch=15, syaw=-14, kpitch=25, kyaw=18)
HALF = dict(hz=1.055, hx=.02, hyaw=28, hpitch=8, spitch=6, syaw=0, kpitch=12, kyaw=20, nfx=-.70, nfa=14, ffx=.40, nk=30, fk=30, nel=-140, fel=-170, kr=0)
HOME = dict(hyaw=42, syaw=6, sroll=-6, nfx=-.22, ffx=.27, nel=172, fel=-60)
SHEATHE = [
    (5, pose(LUNGE, **OVER, saya=(-.52, .98, -152, .06, 0), hold=.07, sword=(1.10, .98, -24, -.50, 22), name="sheathe0")),
    (9, pose(LUNGE, **REST, saya=(-.52, 1.04, -150, .06, 0), hold=.07, sword=(1.02, 1.09, -17, -.50, 20), name="sheathe1")),
    (3, pose(HALF, spitch=10, saya=(-.36, 1.12, -146, .04, 0), hold=.07, sword=(.36, 1.00, -74, -.62, 30), ffz=.16, ffa=-8, name="sheathe2")),
    (8, pose(HALF, hz=1.07, saya=(-.34, 1.16, -146, .04, 0), hold=.07, sword=(.46, 1.05, -50, -.60, 26), name="sheathe3")),
    (7, pose(HOME, hz=1.165, hx=.0, hpitch=3, spitch=5, kpitch=22, kyaw=34, nfx=-.30, nfz=.16, nfa=12, ffx=.36, saya=(.10, 1.27, -66, -.34, 0), hold=.07, out=.76, name="sheathe4")),
    (6, pose(HOME, hz=1.195, hpitch=4, spitch=9, kpitch=25, kyaw=32, saya=(.08, 1.295, -67, -.36, 0), hold=.07, out=.52, name="sheathe5")),
    (6, pose(HOME, hz=1.202, hpitch=5, spitch=11, kpitch=27, kyaw=31, saya=(.07, 1.30, -68, -.36, 0), hold=.07, out=.34, name="sheathe6")),
    (8, pose(HOME, hz=1.207, hpitch=5, spitch=12, kpitch=29, kyaw=30, saya=(.07, 1.305, -68, -.36, 0), hold=.07, out=.17, name="sheathe7")),
    (10, pose(HOME, hz=1.235, hx=-.01, hyaw=36, hpitch=3, spitch=5, kpitch=12, kyaw=24, nfx=-.18, ffx=.20, saya=(.11, 1.335, -76, -.30, 0), hold=.06, name="sheathe8")),
]
T0, FAR = 60, 5.2                                       # the tick at which the cut begins, and how far it carries him


def _way(t):
    return FAR * min(max((t - T0) / 8.0, 0), 1) + .30 * (1 - math.exp(-max(t - T0 - 8, 0) / 5.0))


_all = play(SINK + HOLDS + READY + CUT + SHEATHE, IDLE, _way)
assert sum(d for d, _ in SINK + HOLDS + READY) == T0 and sum(d for d, _ in CUT) == 9 and sum(d for d, _ in SHEATHE) == 62
_n = np.cumsum([0] + [len(q) for q in (SINK, HOLDS, READY, CUT, SHEATHE)])
_part = [_all[a:b] for a, b in zip(_n, _n[1:])]
_still = play(HOLDS)[0][1]                              # hung out
_ready = {**READY[0][1], **{k: v for k, v in _still.items() if k[0] == "c" and k[1:-1].isdigit()}}      # and the coat does not know yet what the thumb has done
drawn("sink", _part[0][:-1] + [(SINK[-1][0], _still)])
drawn("still", [(21, _still)], loop=True)
drawn("ready", [(25, _ready)])
drawn("cut", _part[3], events={"hit": 0})
drawn("sheathe", _part[4])

# ------------------------------------------------------------------ being struck
drawn("hurt", play([
    (5, pose(hz=1.20, hx=-.13, hyaw=36, syaw=16, hpitch=-13, spitch=-16, sroll=-5, kpitch=-32, kyaw=30, kroll=-8, nfx=-.30, ffx=.17, ffz=.24, ffa=-20, saya=(.38, 1.40, -72, .0, 6), palm=(-.52, 1.30, -.44), name="hurt0")),
    (7, pose(hz=1.20, hx=-.08, hyaw=32, syaw=8, hpitch=-2, spitch=2, kpitch=6, kyaw=24, kroll=4, nfx=-.30, ffx=.18, saya=(.28, 1.34, -96, .0, 4), palm=(-.24, 1.08, -.40), name="hurt1")),
], IDLE))
drawn("hurt2", play([
    (5, pose(hz=1.06, hx=-.18, hyaw=36, syaw=4, hpitch=32, spitch=30, kpitch=52, kyaw=28, kroll=6, nfx=-.30, ffx=.22, saya=(.46, 1.05, -58, -.06, 4), palm=(.22, 1.10, -.42), name="hurt20")),
    (7, pose(hz=1.13, hx=-.12, hyaw=34, syaw=6, hpitch=19, spitch=17, kpitch=28, kyaw=24, nfx=-.30, ffx=.22, saya=(.36, 1.20, -76, -.04, 4), palm=(.08, 1.12, -.42), name="hurt21")),
], IDLE))
# broken: thrown open with the blade out, then down on one knee, and the katana is all that holds him up
STUCK = (.62, 1.105, -81, -.36, 4)
KNEEL = dict(hx=-.06, hz=.73, hyaw=40, syaw=4, hpitch=18, spitch=26, sroll=6, kpitch=42, kyaw=32, nfx=-.54, nfz=.20, nfa=74, nk=-34, ffx=.33, fk=40, nel=-160, fel=-160, kr=0)


_KNEEL = pose(KNEEL, hz=.73, saya=(-.02, .80, -152, .12, 0), hold=.06, sword=STUCK, wind=-1, name="kneel")
_fall = play([
    (6, pose(hz=1.09, hx=-.24, hyaw=46, syaw=24, hpitch=-22, spitch=-16, sroll=-8, kpitch=-34, kyaw=36, kroll=-8, nfx=-.46, ffx=.24, ffz=.38, ffa=-30, nel=175, fel=-40, kr=0, over=.7, saya=(.52, 1.56, -36, .10, 0), hold=.06, sword=(-.84, 1.66, 152, -.40, 8), name="stagger0")),
    (8, _KNEEL),
], IDLE)
_kneels = play([(16, _KNEEL)], loop=True)
drawn("stagger", [_fall[0], (8, _kneels[0][1])])
drawn("stunned", _kneels, loop=True)
# up again: he pushes himself off the blade, and puts it away. Those drawings are the ones of the blow
_up = play([(7, pose(hx=.02, hz=.97, hyaw=36, hpitch=28, spitch=14, kpitch=10, kyaw=24, nfx=-.46, nfz=.23, nfa=30, ffx=.33, nk=20, fk=40, nel=-160, fel=-160, kr=0, saya=(-.10, 1.02, -150, .10, 0), hold=.06, sword=STUCK, name="rise0"))], _kneels[0][1])
drawn("rise", _up + [(5, _part[4][4][1]), (4, _part[4][6][1]), (6, _part[4][8][1])])
if short:
    print("out of reach:", short)
