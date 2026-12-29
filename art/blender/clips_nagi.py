"""How Nagi moves. BASE is the pose of her picture; every clip goes out from it and comes back to it.

idle     stands and breathes. The tray does not move by a hair: that is her pride
busy     nobody is near: takes the glass nearest to her off the tray ("lift"), holds it to the light, turns it, puts it back ("put")
greet    sees her: eyes shut for a moment, then chest and head come round, half a smile. Goes on into near
near     the same, held, breathing
leave    from near back to idle
offer    a breath back, a small step, hips first, and the tray comes forward and down. Goes on into wait
wait     holds it there
taken    one glass is gone: the tray is lighter, a short nod, she stands up again. Goes on into near
back     nothing was taken: the way back from wait into near

The sheets hold 23 drawings of her, each with a name; nagi_sheet.json keeps the poses they were drawn over, hair and all (clip "sheet": only for the sheets, never
in the game). Every drawing of every clip is bent out of one of them by art/redraw/mend_nagi.py. A name with "~" is one that lies near to the one before it. "<" and
">" stand on the way from one drawing to the next: "<" is bent out of the one before, ">" out of the one after. Where she moves there is a new picture every
two or three ticks."""
import json
import math
import os

import numpy as np

import nagi as N
import rig
from rig import DEFAULT, Clip

CLIPS = {}
BASE = dict(hx=-.022, hy=0, hz=1.3985, hyaw=26, hpitch=6, hroll=0, spitch=-14, syaw=9, sroll=0, kpitch=0, kyaw=10, kroll=0,
            nfx=-.063, nfy=-.066, nfz=.288, nfa=0, nt=8, nk=0, ffx=-.072, ffy=.062, ffz=.288, ffa=0, ft=10, fk=0,
            nel=180, fel=-105, tx=.576, ty=.040, tz=1.912, lid=0, smile=0, hip=1, wx=0, wy=-.2, wz=1.48, gust=0,
            nba=16, nby=-4, nbr=-52, n0=.30, n1=.33, n2=.36, n3=.40, n4=.2, nfan=16, fba=15, fby=0, fbr=0, f0=-.07, f1=-.09, f2=-.10, f3=-.06, f4=.1, ffan=12)
HIPHAND = (-.215, .072, -.030)                           # wrist of the hand on her hip, seen from the hips: to the far side, up, forward


def _mid(T):
    c = T["chest"]
    return c.translation + c.col[1].xyz * N.D["sh_up"]


def fix(P):
    """Puts the far hand under the tray, wherever the body is, and the near one on her hip (hip = 1) or to its own place in the picture (wx, wy, wz)."""
    P = dict(P)
    T = rig.solve({**P, "nhx": 0, "nhz": -.6, "nhy": -.1, "fhx": .3, "fhz": -.2, "fhy": .1}, N.D)
    m, h = _mid(T), P["hip"]
    w = (T["hips"] @ N.Vector(HIPHAND)) * h + N.Vector((P["wx"], P["wy"], P["wz"])) * (1 - h)
    P["nhx"], P["nhy"], P["nhz"] = w - m
    P["fhx"], P["fhy"], P["fhz"] = N.Vector((P["tx"] + N.UNDER[0], P["ty"], P["tz"] + N.UNDER[1])) - m
    return P


def pose(base=BASE, **k):
    return {**DEFAULT, **base, **k}


def heel(x, up=0.0, tag="f"):
    """A foot that stands at x (where its ankle is when it is flat), the heel lifted by so many degrees; below 0 the toes are. It turns about the toes, or the heel."""
    a, p = math.radians(up), .19 if up > 0 else -.05
    return {f"{tag}fx": x + p - p * math.cos(a) + N.ANKLE * math.sin(a), f"{tag}fz": p * math.sin(a) + N.ANKLE * math.cos(a), f"{tag}fa": up}


def tall(P, reach=.995):
    """Puts her hips so high that the straighter leg is nearly stretched: she never crouches."""
    P = dict(P)
    full = N.D["thigh"] + N.D["shin"]
    for _ in range(30):
        T = rig.solve({**P, "nhx": 0, "nhz": -.6, "nhy": -.1, "fhx": .3, "fhz": -.2, "fhy": .1}, N.D)
        d = max((T["thigh" + t].translation - T["foot" + t].translation).length for t in "NF")
        lo = max((T["thigh" + t].translation - N.Vector((P[k + "x"], P[k + "y"], P[k + "z"]))).length for t, k in (("N", "nf"), ("F", "ff")))
        P["hz"] += (reach * full - max(d, lo)) * .9
    return P


def through(keys):
    """The pose at any moment, along a smooth curve through [(tick, pose)] that never swings past a pose."""
    names = [n for n in keys[0][1]]
    t = np.array([k[0] for k in keys], float)
    y = np.array([[k[1][n] for n in names] for k in keys], float)
    d = np.zeros_like(y)
    if len(t) > 2:
        h = np.diff(t)[:, None]
        e = np.diff(y, axis=0) / h
        w1, w2 = 2 * h[1:] + h[:-1], h[1:] + 2 * h[:-1]
        same = e[:-1] * e[1:] > 0
        d[1:-1] = np.where(same, (w1 + w2) / np.where(same, w1 / np.where(same, e[:-1], 1) + w2 / np.where(same, e[1:], 1), 1), 0)

    def at(x):
        x = min(max(x, t[0]), t[-1])
        i = min(int(np.searchsorted(t, x, "right")) - 1, len(t) - 2) if len(t) > 1 else 0
        if len(t) == 1:
            return dict(zip(names, y[0]))
        h = t[i + 1] - t[i]
        u = (x - t[i]) / h
        a, b, c, g = (1 + 2 * u) * (1 - u) ** 2, u * (1 - u) ** 2, u * u * (3 - 2 * u), u * u * (u - 1)
        return dict(zip(names, (y[i] * a + d[i] * h * b + y[i + 1] * c + d[i + 1] * h * g).tolist()))
    return at


# ------------------------------------------------------------------ the hair
STEP = 4                                                # steps of the hair in one tick
K, R = len(N.STRANDS), N.ROWS
REST = np.array([[tuple(p) for p in N.strand(k)] for k in range(K)])                      # strand, row, xyz: her head at x = 0, looking forward
LOCKS = {t: np.array([tuple(p) for p in N.lock(t)]) for t in "NF"}
HEAD = np.linalg.inv(np.array(N.REST["head"]))
SEG = np.linalg.norm(REST[:, 1:] - REST[:, :-1], axis=2)


def _go(M, p):
    return p @ M[:3, :3].T + M[:3, 3]


def _yaw(M):
    """Which way a bone looks, seen from above: angle towards the viewer."""
    x, y = M[0, 0], M[1, 0]
    return math.atan2(x, y)


def smooth(x, a, b):
    x = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return x * x * (3 - 2 * x)


def body(T):
    """The middle line of her body and how far her back is behind it, for any height: [(height, x, y, half depth, half width)]"""
    out = []
    for z in np.linspace(1.24, 2.07, 18):
        b = "chest" if z > N.CHEST else "spine" if z > N.HIP + N.S0 else "hips"
        m, rx, ry = N.at(N.BODY if z > 1.60 else N.SKIRT, z)
        p = np.array(T[b] @ N.REST[b].inverted() @ N.Vector((m, 0, z)))
        out.append((p[2], p[0], p[1], rx + .03, ry + .03))
    return np.array(sorted(out))


def drape(T):
    """How her hair would hang if she stood still like this: from her head straight down, behind her shoulders, over her back. -> strand, row, xyz"""
    h, c = np.array(T["head"]), np.array(T["chest"])
    root = _go(h @ HEAD, REST[:, 0])
    a, b = _yaw(h), _yaw(c)
    axis = _go(h @ HEAD, np.array([0, 0, N.CROWN]))
    B = body(T)
    out = np.zeros((K, R, 3))
    out[:, 0] = root
    for i in range(1, R):
        u = i / (R - 1)
        y = a + (b - a) * float(smooth(u, .05, .62)) * .28
        f, l = np.array([math.cos(y), -math.sin(y), 0]), np.array([math.sin(y), math.cos(y), 0])
        o = REST[:, i] - [0, 0, N.CROWN]
        p = axis + o[:, :1] * f + o[:, 1:2] * l
        p[:, 2] = root[:, 2] + (REST[:, i, 2] - REST[:, 0, 2])
        out[:, i] = p
    fb, lb = np.array([math.cos(b), -math.sin(b), 0]), np.array([math.sin(b), math.cos(b), 0])
    for i, held in ((1, .80), (2, .42), (3, .12)):        # near her head it goes with her head
        out[:, i] += (_go(h @ HEAD, REST[:, i]) - out[:, i]) * held
    for i in range(1, R):                                 # her back is in the way
        push(out[:, i], B, fb, lb, i)
    return out, (B, fb, lb)


SIDES = None                                            # strand, row: how far behind the middle of her body each place of her hair lies when she just stands


def push(p, B, f, l, row, more=.0):
    """What would be inside her goes out behind her, and it stays behind her shoulders when she bends forward."""
    z = p[:, 2]
    x, y, rx, ry = (np.interp(z, B[:, 0], B[:, j]) for j in (1, 2, 3, 4))
    d = p - np.stack([x, y, z], 1)
    lat, fwd = np.clip((d @ l) / ry, -.96, .96), d @ f
    need = -rx * np.sqrt(1 - lat ** 2)
    off = np.minimum(need - fwd, 0)
    p += off[:, None] * f * (z < B[-1, 0] + .02)[:, None]
    if SIDES is not None:
        over = np.maximum((p - np.stack([x, y, z], 1)) @ f - SIDES[:, row] - more, 0)
        p -= over[:, None] * f * smooth(z, B[-1, 0] + .10, B[-1, 0] - .12)[:, None]


def hang(at, times, end, loop=False, tune={}, before=60):
    """at(t): the pose at a tick. -> where all her hair is at each of `times`. Every place on it is a weight on a soft spring about where it would hang by
    itself: the lower, the softer. So it starts late, swings through once, and comes to rest. Its length never changes, and it never goes into her back."""
    g = dict(top=26.0, low=6.2, damp=.46, most=.34)
    g.update(tune)
    dt, want, n, out = 1 / (60 * STEP), sorted(set(times)), 0, {}
    down = np.arange(R) / (R - 1)
    w = (g["low"] + (g["top"] - g["low"]) * (1 - down) ** 2.2)[None, :, None]
    lw = np.array([40.0, 24.0, 17.0, 13.0])[:, None]
    e = v = was = None
    lk = {}
    t0 = -before if not loop else -2 * end
    for tick in range(int(max(want) - t0) + 2):
        t = t0 + tick
        P = at(t % end if loop else max(t, 0.0))
        T = rig.solve(P, N.D)
        goal, (B, fb, lb) = drape(T)
        h, y = np.array(T["head"]) @ HEAD, _yaw(np.array(T["head"]))
        f, l = np.array([math.cos(y), -math.sin(y), 0]), np.array([math.sin(y), math.cos(y), 0])
        lock = {}
        for tag, r in LOCKS.items():
            o = r - r[0]
            free = _go(h, r[0]) + o[:, :1] * f + o[:, 1:2] * l + o[:, 2:] * [0, 0, 1.0]
            lock[tag] = free + (_go(h, r) - free) * (.45 if tag == "N" else .95)
        if was is None:
            was, before_, e, v = goal, goal, np.zeros_like(goal), np.zeros_like(goal)
            lk = {k: [q, q, np.zeros_like(q), np.zeros_like(q)] for k, q in lock.items()}
        push_ = (goal - 2 * was + before_) * 3600                  # how hard she pulls at it
        wind = np.zeros_like(e)
        wind[:, :, 0] = P["gust"] * down ** 1.6 * w[0, :, 0] ** 2
        for _ in range(STEP):
            v += (-w * w * e - 2 * g["damp"] * w * v - push_ + wind) * dt
            v[:, 0] = 0
            e += v * dt
        far = np.linalg.norm(e, axis=2, keepdims=True)
        lim = g["most"] * down[None, :, None] ** 1.7 + 1e-6        # it cannot swing out farther than this, and next to her head hardly at all
        soft_ = lim * np.tanh(far / lim) / np.maximum(far, 1e-6)
        before_, was = was, goal
        q = goal + e * soft_
        for i in range(1, R):
            for _ in range(2):
                d = q[:, i] - q[:, i - 1]
                q[:, i] = q[:, i - 1] + d / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6) * SEG[:, i - 1:i]
                push(q[:, i], B, fb, lb, i, .02)
        ends = {}
        for tag, now in lock.items():
            p0, p1, le, lv = lk[tag]
            pull = (now - 2 * p1 + p0) * 3600
            for _ in range(STEP):
                lv += (-lw * lw * le - 1.0 * lw * lv - pull) * dt
                lv[0] = 0
                le += lv * dt
            lk[tag] = [p1, now, le, lv]
            far = np.linalg.norm(le, axis=1, keepdims=True)
            p = now + le * .045 * np.tanh(far / .045) / np.maximum(far, 1e-6)
            for i in range(1, len(p)):
                d = p[i] - p[i - 1]
                p[i] = p[i - 1] + d / max(np.linalg.norm(d), 1e-6) * np.linalg.norm(now[i] - now[i - 1])
            ends[tag] = p
        while n < len(want) and t >= want[n] - 1e-6:
            got = {}
            for k in range(K):
                for i in range(R):
                    for x, u in zip("xyz", q[k, i]):
                        got[f"h{k}{i}{x}"] = float(u)
            for tag, p in ends.items():
                for i in range(len(p)):
                    for x, u in zip("xyz", p[i]):
                        got[f"l{tag}{i}{x}"] = float(u)
            out[want[n]] = got
            n += 1
    return out


_still, (_B, _f, _l) = drape(rig.solve(fix(pose()), N.D))
SIDES = np.stack([(_still[:, i] - np.stack([np.interp(_still[:, i, 2], _B[:, 0], _B[:, 1]), np.interp(_still[:, i, 2], _B[:, 0], _B[:, 2]), _still[:, i, 2]], 1)) @ _f for i in range(R)], 1)


# ------------------------------------------------------------------ putting a clip together
DRAWN = {}                                              # name of a drawing: its pose, where it was shown first
SHEET = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "nagi_sheet.json")))
SHOWN = {}                                              # clip: which drawings of the sheets its own are bent out of, in order


def drawn(name, seq, start=None, loop=False, events=None, tune={}):
    """seq: [(name of the drawing, ticks, pose)]. A pose that is left out: the same as where that name was first. "~name": bent out of name; "~": out of the one before.
    ("<" or ">", ticks): on the way from one to the next, bent out of the one before or the one after; a third entry says what is different there (lid=1).
    start: the drawing she comes from. The hair goes on from one to the next."""
    seq = [(q + (None,))[:3] for q in seq]
    way = lambda n: n in ("<", ">")
    t, keys, here = 0, [], {n: P for n, _, P in seq if P and not way(n)}
    for n, d, P in seq:
        if not way(n):
            keys.append((t, P or here.get(n) or DRAWN[n]))
        t += d
    keys = [(t_, {k: P[k] for k in {**DEFAULT, **BASE}}) for t_, P in keys]
    if loop:
        at = through(keys + [(t, keys[0][1])])
    else:
        a = {k: DRAWN[start][k] for k in {**DEFAULT, **BASE}} if start else keys[0][1]
        at = through([(-5, a)] + keys)
    lead = 0 if loop else 5
    times = [sum(q[1] for q in seq[:i]) for i in range(len(seq))]
    got = hang(lambda x: fix(at(x - lead)), [x + lead for x in times], t, loop=loop, tune=tune)
    out, last, like = [], start, []
    plain = lambda n, last: (n[1:] or last) if n[0] == "~" else n
    for i, ((n, d, P), x) in enumerate(zip(seq, times)):
        p = {**fix(at(x)), **got[x + lead]}
        p["lid"], p["smile"] = round(p["lid"]), round(p["smile"])
        if way(n):
            p.update(P or {})
            like.append(last if n == "<" else plain(next(q[0] for q in seq[i:] if not way(q[0])), last))
        else:
            last = plain(n, last)
            like.append(last)
            DRAWN.setdefault(last, p)
        out.append(p)
    SHOWN[name] = like
    show = dict(zip(times, out))
    CLIPS[name] = Clip(name, [], [(x, q[1]) for x, q in zip(times, seq)], loop=loop, func=lambda x: show[min(show, key=lambda q: abs(q - x))], events=events or {})


def breath(P, n, ticks, count, deep=1.0, wind=.040, blink=None, **more):
    """A held drawing that breathes: chest up and out, head a little later, hair last. The hips and the feet stay, and so does the tray.
    blink: in this one she shuts her eyes for a moment."""
    out, long = [], []
    for i in range(count):
        long.append((ticks, int(i == blink)))
    t = 0
    for i, (d, lid) in enumerate(long):
        u = t / (ticks * count)
        t += d
        lung = float(smooth(u, .0, .38) * (1 - smooth(u, .46, .92)))
        nod = float(smooth(u, .12, .50) * (1 - smooth(u, .56, 1.0)))
        p = dict(P, spitch=P["spitch"] - 2.6 * deep * lung, hz=P["hz"] + .0035 * deep * lung, kpitch=P["kpitch"] - 1.6 * deep * nod, gust=wind * math.sin(math.tau * (u + .47)))
        for k, f in more.items():
            p[k] = p[k] + f(u)
        if lid:
            p["lid"] = 1
        out.append((n if i == 0 else "~", d, p))
    return out


def hold(n, P, ticks, count=1, key=0, **to):
    """A drawing that is held for long and lives a little: one of them (key) is drawn, the others are bent out of it on the way to
    somewhere near (to: how far, added). ticks: of each; a list, where the first ones go by faster because her hair still swings."""
    out = []
    ticks = ticks if isinstance(ticks, list) else [ticks] * count
    for i, d in enumerate(ticks):
        a = float(smooth(sum(ticks[:i]) / sum(ticks), 0, 1))
        out.append((n if i == key else "~" + n, d, dict(P, **{k: P[k] + v * a for k, v in to.items()})))
    return out


# ------------------------------------------------------------------ she stands and breathes. The tray does not
STAND = pose()
drawn("idle", breath(STAND, "stand", 8, 24, blink=16), loop=True)

# ------------------------------------------------------------------ nobody is near: she takes a glass off the tray, holds it to the light, turns it, puts it back
GLASS = BASE["tx"] - .104                               # the one nearest to her
reach = dict(n0=.34, n1=.36, n2=.42, n3=.50, n4=.55, nfan=5)
busy1 = pose(hip=0, wx=-.175, wy=-.215, wz=1.52, nel=196, nba=8, nby=0, nbr=-20, n0=.25, n1=.32, n2=.4, n3=.45, n4=.3, nfan=8, syaw=2, spitch=-12, kpitch=9, kyaw=8, hx=-.026)
busy2 = pose(hip=0, wx=.150, wy=-.190, wz=1.800, nel=236, nba=22, nby=-6, nbr=0, n0=.12, n1=.18, n2=.26, n3=.34, n4=.25, nfan=12, syaw=-14, spitch=-10, kpitch=13, kyaw=6, hyaw=22)
busy3 = pose(hip=0, wx=GLASS - .187, wy=-.060, wz=1.934, nel=250, nba=-4, nby=-14, nbr=0, **reach, syaw=-22, spitch=-8, kpitch=13, kyaw=4, hyaw=20, hx=-.016)
busy4 = pose(hip=0, wx=.365, wy=-.110, wz=2.075, nel=256, nba=22, nby=-8, nbr=0, **reach, syaw=-22, spitch=-12, kpitch=3, kyaw=6, hyaw=22)
busy5 = pose(hip=0, wx=.395, wy=-.130, wz=2.190, nel=262, nba=34, nby=-4, nbr=0, **reach, syaw=-12, spitch=-17, kpitch=-9, kyaw=10, hyaw=24, hx=-.028)
busy6 = pose(hip=0, wx=.385, wy=-.140, wz=2.200, nel=262, nba=42, nby=-22, nbr=34, **reach, syaw=-8, spitch=-16, kpitch=-6, kyaw=18, kroll=6, hyaw=24, hx=-.028, smile=1)
busy7 = pose(hip=0, wx=.250, wy=-.180, wz=1.900, nel=240, nba=40, nby=6, nbr=-10, n0=.02, n1=.10, n2=.20, n3=.30, n4=.05, nfan=20, syaw=-10, spitch=-15, kpitch=-4, kyaw=12, hyaw=24, smile=1)
BUSY = ([("<", 3), ("busy1", 4, busy1), ("<", 3), (">", 3), ("busy2", 3, busy2), (">", 3), ("busy3", 11, busy3), (">", 3), ("busy4", 3, busy4), (">", 3)] +
        hold("busy5", busy5, [4, 4, 4, 4, 8, 8, 8], key=2, spitch=-2.0, kpitch=-2.0, wz=.012) + [(">", 4)] + hold("busy6", busy6, 8, 5, spitch=1.5, kpitch=1.5, wz=-.012) +
        [(">", 4), ("busy5", 7), (">", 3), ("busy4", 3), (">", 3), ("busy3", 10), (">", 3)] + hold("busy7", busy7, 7, 4, 1, spitch=1.5, wz=-.02, wx=-.015) +
        [("<", 3), (">", 3), ("busy1", 4), (">", 4), ("~stand", 6, STAND), ("~stand", 8, STAND)])
grasp = [sum(q[1] for q in BUSY[:i]) for i, q in enumerate(BUSY) if q[0] == "busy3"]
drawn("busy", BUSY, start="stand", events={"lift": grasp[0] + 5, "put": grasp[1] + 5})

# ------------------------------------------------------------------ she sees her: eyes shut for a moment, then chest and head come round, chin first, half a smile
greet1 = pose(tz=1.904, kpitch=8, kyaw=12, spitch=-10, hz=BASE["hz"] - .006, lid=1)
greet2 = pose(tz=1.930, kpitch=-2, kyaw=24, kroll=2, spitch=-16, syaw=14, hyaw=28, smile=1)
greet3 = pose(tz=1.962, tx=.572, kpitch=-8, kyaw=36, kroll=6, spitch=-20, syaw=18, hyaw=30, hx=-.030, smile=1)
NEAR = pose(kpitch=-2, kyaw=32, kroll=7, spitch=-17, syaw=16, hyaw=30, hx=-.028, smile=1)
drawn("near", breath(NEAR, "near", 8, 21, wind=.036, blink=14), loop=True)
drawn("greet", [("<", 3, dict(lid=1)), ("greet1", 5, greet1), ("<", 2, dict(lid=1)), (">", 3, dict(lid=1)), ("greet2", 3, greet2), (">", 3), ("greet3", 6, greet3), ("<", 3), ("<", 3),
                ("~near", 6, NEAR), ("~near", 8, NEAR), ("~near", 8, NEAR), ("~near", 10, NEAR), ("~near", 12, NEAR)], start="stand")
drawn("leave", [("<", 3, dict(lid=1)), (">", 3, dict(lid=1)), ("greet1", 6), ("<", 3, dict(lid=1)), (">", 3), ("~stand", 6, STAND), ("~stand", 8, STAND), ("~stand", 8, STAND), ("~stand", 10, STAND)], start="near")

# ------------------------------------------------------------------ the tray comes to her hand: a breath back, a small step, hips first, the tray last
offer1 = pose(NEAR, hx=-.050, spitch=-20, tx=.540, tz=1.935, kpitch=7, kyaw=22, kroll=3, syaw=12)
offer2 = tall(pose(NEAR, hx=.012, hpitch=8, spitch=-12, tx=.612, tz=1.880, kpitch=6, kyaw=18, kroll=1, syaw=12, hyaw=32, **heel(.050, 12), nfa=0))
offer3 = tall(pose(NEAR, hx=.050, hpitch=11, spitch=-8, tx=.700, tz=1.760, kpitch=6, kyaw=18, kroll=0, syaw=13, hyaw=33, fel=-102, **heel(.150, -9)))
offer4 = tall(pose(NEAR, hx=.082, hpitch=13, spitch=-3, tx=.790, tz=1.600, kpitch=7, kyaw=18, kroll=0, syaw=13, hyaw=34, fel=-98, **heel(.165, 0), **heel(BASE["nfx"], 4, "n")))
offer5 = tall(pose(NEAR, hx=.108, hpitch=16, spitch=2, tx=.858, tz=1.468, kpitch=11, kyaw=20, kroll=2, syaw=14, hyaw=35, fel=-95, **heel(.165, 0), **heel(BASE["nfx"], 10, "n")), .990)
WAIT = tall(pose(NEAR, hx=.092, hpitch=13, spitch=0, tx=.825, tz=1.510, kpitch=4, kyaw=26, kroll=6, syaw=14, hyaw=34, fel=-95, **heel(.165, 0), **heel(BASE["nfx"], 7, "n")))
drawn("wait", breath(WAIT, "wait", 8, 21, wind=.036, blink=8), loop=True)
drawn("offer", [("<", 3), ("offer1", 6, offer1), ("<", 3, dict(lid=1)), ("offer2", 2, offer2), (">", 2), ("offer3", 2, offer3), (">", 2), ("offer4", 2, offer4), (">", 2), ("offer5", 3, offer5), ("~offer5", 2, offer5), ("<", 3), ("<", 3),
                ("~wait", 6, WAIT), ("~wait", 8, WAIT), ("~wait", 10, WAIT), ("~wait", 12, WAIT)], start="near")

# ------------------------------------------------------------------ one glass is gone: the tray is lighter, a short nod, and she stands up again
taken1 = pose(WAIT, tz=1.545, kpitch=9, kyaw=20, kroll=2, spitch=-3)
taken2 = tall(pose(WAIT, hx=.060, hpitch=10, spitch=-5, tx=.775, tz=1.640, kpitch=17, kyaw=18, kroll=0, lid=1))
taken3 = tall(pose(NEAR, hx=.005, hpitch=6, spitch=-12, tx=.640, tz=1.850, kpitch=12, kyaw=20, kroll=1, hyaw=32, lid=1, **heel(.050, 12)))
taken4 = pose(NEAR, hx=-.040, spitch=-20, tx=.560, tz=1.935, kpitch=-7, kyaw=30, kroll=4)
taken5 = pose(NEAR, hx=-.030, spitch=-16, kpitch=-1)
HOME = [("taken4", 3), ("~taken4", 2, taken4), ("<", 3), ("taken5", 5), ("<", 3), ("<", 3), ("~near", 6, NEAR), ("~near", 8, NEAR), ("~near", 10, NEAR), ("~near", 12, NEAR)]
drawn("taken", [("<", 3), ("taken1", 5, taken1), ("<", 3), (">", 3), ("taken2", 4, taken2), ("<", 3, dict(lid=1)), (">", 2), ("taken3", 3, taken3), ("<", 2, dict(lid=1)), (">", 3, dict(lid=1)), ("taken4", 3, taken4)] + HOME[1:3] + [("taken5", 5, taken5)] + HOME[4:], start="wait")
drawn("back", [("<", 3), ("offer4", 3), ("<", 2), (">", 2, dict(lid=1)), ("taken3", 3), ("<", 2, dict(lid=1)), (">", 3, dict(lid=1))] + HOME, start="wait")

# ------------------------------------------------------------------ what the sheets are drawn over: art/render.sh nagi sheet. art/clips.py does not see it, so it stays out of the game
SHEETS = "sheet"
CLIPS[SHEETS] = Clip(SHEETS, [], [(i, 1) for i in range(len(SHEET))], func=lambda x: list(SHEET.values())[min(max(round(x), 0), len(SHEET) - 1)])
SHOWN[SHEETS] = list(SHEET)
