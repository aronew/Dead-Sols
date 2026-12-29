"""Kuri. He is heavy and careful: he goes slowly into a thing and comes softly out of it, and only the hammer is fast. He kneels in all of it, his knees never
leave the mat; when he strikes, the blow begins in the hips, runs up the iron back and arrives in the arm last.

Every drawing is a pose of its own and is held. A drawing may come more than once, it is drawn only once (art/redraw/layout.py). The five handles in his back
are loose: how they shake is worked out here over the whole time of a move and is no new drawing.

The times of the work are those of the trade (game/src/forge.gd): the hammer falls at 11 and hits at 14, a light runs over the weapon until
30, there the second blow lands; at 45 it leaves the anvil and at 56 she has it.
"""
import math
import os

import kuri as K
import rig
from rig import Clip

CLIPS = {}
SPLIT = 3                                               # while the handles still shake, a drawing that is held is written every so many ticks


def pose(base=K.IDLE, **k):
    bad = set(k) - set(K.IDLE)
    if bad:
        raise KeyError(bad)
    return {**base, **k}


def carries(p, x, z, a=0.0, near=.235, far=.235, up=(178, 178), wrist=(8, 6), curl=.16, **k):
    """Both hands lie open under the weapon, its middle at x, z. near, far: how far from that middle."""
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    deep = .075                                          # from the middle of the weapon down to the middle of a hand
    n, f = (x - near * c + deep * s, z - near * s - deep * c), (x + far * c + deep * s, z + far * s - deep * c)
    out = {}
    for h, (hx, hz), y, r, w in (("n", n, -.15, up[0], wrist[0]), ("f", f, .13, up[1], wrist[1])):
        t = math.radians(a + w)
        out.update({h + "x": hx - .115 * math.cos(t), h + "z": hz - .115 * math.sin(t), h + "y": y, h + "a": a + w, h + "b": 0, h + "r": r, **{h + str(i): curl + .03 * i for i in range(4)}, h + "4": .15, h + "fan": 3})
    return pose(p, hold=0, lx=x, lz=z, la=a, **{**out, **k})


# ------------------------------------------------------------------ the drawings
IDLE = pose()
ANVIL = dict(lx=1.70, lz=.83, la=0)
BRACED = dict(nx=.455, ny=-.345, nz=.455, na=-40, nr=48, nel=-150)
KNEEHAND = dict(nx=.36, ny=-.335, nz=.500, na=-30, nr=48, nel=-100)

# she comes: his chin goes down first, then the head comes up and he sees her
DIP = pose(hpitch=4, spitch=11, kpitch=15, kx=.01, eye=1, fx=.690, fz=.955, wa=84, nsz=-.012)
UP = pose(hpitch=-1, spitch=1, kpitch=-11, sz=.012, breath=1, eye=4, brow=1, mouth=1, fx=.655, fz=.985, wa=99, nsz=.012, fsz=.012, sh=-1, nx=.265, nz=.486)
HALF = pose(hpitch=1, spitch=7, kpitch=3, kyaw=7, breath=.6, eye=0, brow=1, mouth=1, fx=.670, fz=.915, wa=81, nx=.430, ny=-.470, nz=.920, na=66, nb=6, nr=52, nel=-95, nout=.3, n0=.26, n1=.28, n2=.32, n3=.38, n4=.4, nsz=.02, nsx=.02)
SHY = pose(hpitch=3, spitch=12, kpitch=15, kyaw=12, kx=.01, breath=.4, eye=3, brow=2, mouth=1, fx=.665, fz=.860, wa=74, nx=.455, ny=-.420, nz=1.075, na=126, nb=-10, nr=30, nel=-100, nout=.25, n0=.20, n1=.22, n2=.25, n3=.3, n4=.3, nsz=.045, nsx=.03, fsz=.03, sh=1)

# he takes it with both hands
STOW = pose(hpitch=-4, spitch=0, kpitch=-7, breath=.6, eye=0, brow=1, mouth=0, fx=.02, fy=.42, fz=.73, wa=97, fel=185, nx=.47, ny=-.30, nz=.70, na=12, nr=70, nel=-110, n0=.18, n1=.2, n2=.24, n3=.28, sh=-1, fsx=-.05)
REACH = carries(pose(up=35, hpitch=13, spitch=15, kpitch=3, eye=0, brow=1, mouth=0, nsx=.07, fsx=.07, nel=-95, fel=-95, sh=-2), 1.27, 1.06, 9, near=.20, far=.17, curl=.10)
WEIGHT = carries(pose(up=28, hpitch=15, spitch=24, kpitch=24, eye=4, brow=1, mouth=3, nsx=.05, fsx=.05, nsz=-.035, fsz=-.035, nel=-95, fel=-95, sh=3), 1.19, .885, -5, near=.20, far=.17, curl=.24)
CRADLE = carries(pose(up=24, hpitch=4, spitch=18, kpitch=31, kx=.02, kyaw=8, eye=1, brow=1, mouth=0, nsx=.02, fsx=.04, nel=-105, fel=-100, sh=1), .815, .925, 8, near=.20, far=.20, curl=.24)
LAY = pose(up=42, hpitch=24, spitch=24, kpitch=40, eye=1, brow=1, mouth=0, hold=0, nsx=.05, fsx=.07, nx=.790, ny=-.20, nz=.735, na=4, nr=178, nel=-95, n0=.14, n1=.16, n2=.2, n3=.24, n4=.15, fx=1.285, fy=.10, fz=.925, fa=-12, fr=0, fel=-60, f0=.12, f1=.12, f2=.14, f3=.18, f4=.3, sh=2, **ANVIL)

# he listens, with the ear on it: to her weapon, or only to his anvil
AIM = pose(up=30, hpitch=17, spitch=22, kpitch=36, kyaw=12, eye=1, brow=1, mouth=0, fx=1.185, fy=.12, fz=1.155, wa=4, fel=-40, fout=1.6, fsx=.05, sh=2, **BRACED)
TAP = pose(up=36, hpitch=28, spitch=30, kpitch=64, kyaw=48, eye=5, brow=4, mouth=4, fx=1.265, fy=.16, fz=1.052, wa=-18, fel=20, fout=1.6, fsx=.05, sh=3, **BRACED)
LISTEN = pose(up=37, hpitch=31, spitch=33, kpitch=78, kyaw=64, eye=6, brow=4, mouth=4, fx=1.27, fy=.18, fz=1.165, wa=-6, fel=30, fout=1.6, fsx=.05, sh=4, **BRACED)
RISE = pose(up=26, hpitch=7, spitch=17, kpitch=15, breath=.5, eye=0, brow=1, mouth=1, fx=.80, fy=.075, fz=.93, wa=66, **KNEEHAND)

# he strikes
SET = pose(up=26, hpitch=16, spitch=25, kpitch=33, eye=0, brow=3, mouth=3, nx=.70, ny=-.27, nz=.885, na=-6, nr=22, nel=-140, fx=1.125, fy=.08, fz=.955, wa=-3, fel=-30, fout=3.0, sh=3)
LIFT = pose(up=40, hpitch=9, spitch=12, kpitch=24, eye=0, brow=3, mouth=3, nx=.72, ny=-.30, nz=.900, na=-4, nr=22, nel=-120, fx=.86, fy=.16, fz=1.50, wa=42, fel=-60, fsz=.04, fsx=.03, sh=1)
TOP = pose(up=58, hpitch=-4, spitch=-12, kpitch=20, kx=.02, eye=0, brow=3, mouth=3, breath=1, nx=.60, ny=-.36, nz=1.080, na=-14, nr=16, nel=-90, nfan=9, n0=.05, n1=.05, n2=.08, n3=.12, fx=-.05, fy=.22, fz=2.105, wa=150, fel=75, fout=.35, fsz=.11, fsx=-.03, sh=-2)
FORCE = pose(up=66, hpitch=20, spitch=14, kpitch=42, eye=0, brow=3, mouth=3, nx=.10, ny=-.47, nz=1.00, na=-158, nr=-20, nel=-170, n0=.5, n1=.5, n2=.55, n3=.6, fx=1.17, fy=.14, fz=1.985, wa=122, fel=-40, fsz=.10, fsx=.08, sh=-3)
HIT = pose(up=33, hpitch=21, spitch=23, kpitch=37, eye=2, brow=3, mouth=3, nx=.40, ny=-.34, nz=.500, na=-34, nr=48, nel=-170, fx=1.125, fy=.08, fz=.950, wa=-3, fel=-30, fout=2.6, fsx=.04, fsz=-.03, sh=5)
BOUNCE = pose(up=38, hpitch=14, spitch=16, kpitch=27, eye=1, brow=3, mouth=3, nx=.40, ny=-.34, nz=.500, na=-34, nr=48, nel=-150, fx=1.02, fy=.10, fz=1.27, wa=33, fel=-50, fout=1.2, fsz=.03, sh=-2)
SEAL = pose(up=22, hpitch=25, spitch=27, kpitch=52, kx=-.055, eye=2, brow=3, mouth=3, nx=.43, ny=-.35, nz=.475, na=-36, nr=48, nel=180, fx=1.125, fy=.08, fz=.950, wa=-3, fel=-20, fout=3.0, fsx=.075, fsz=-.055, nsz=.03, sh=7)

# he gives it back
OFFER = pose(up=31, hpitch=11, spitch=14, kpitch=-5, breath=.6, eye=0, brow=1, mouth=1, nx=.92, ny=-.28, nz=1.020, na=10, nr=172, nel=-95, nsx=.07, n0=.14, n1=.12, n2=.14, n3=.2, n4=.1, nfan=6, fx=.72, fy=.09, fz=.86, wa=70, sh=-1)
BOW = pose(up=24, hpitch=17, spitch=22, kpitch=47, eye=2, brow=0, mouth=0, fx=.660, fy=.16, fz=.735, wa=36, fel=-110, sh=2, **KNEEHAND)

# he is sorry
SORRY = pose(up=24, hpitch=5, spitch=14, kpitch=17, eye=1, brow=2, mouth=2, nsz=-.025, fsz=-.025, fx=.675, fz=.845, wa=68, nx=.34, ny=-.37, nz=.525, na=-12, nr=150, n0=.18, n1=.2, n2=.24, n3=.3, n4=.2, sh=1)
NO_NEAR = pose(SORRY, kyaw=47, kpitch=13, eye=5, brow=5, mouth=5)
NO_FAR = pose(SORRY, kyaw=-27, kpitch=13, eye=0)


ALL = [IDLE, DIP, UP, HALF, SHY, STOW, REACH, WEIGHT, CRADLE, LAY, SORRY, NO_NEAR, NO_FAR, AIM, TAP, LISTEN, RISE, SET, LIFT, TOP, FORCE, HIT, BOUNCE, SEAL, OFFER, BOW]


NAME = "idle dip up half shy stow reach weight cradle lay sorry no_near no_far aim tap listen rise set lift top force hit bounce seal offer bow".split()      # art/paintover/kuri/body
for _i, _p in enumerate(ALL):
    _p["pick"] = 101 + _i

# ------------------------------------------------------------------ the handles, loose in the iron
def shaken(frames, loop):
    """How far each handle hangs behind on every tick. frames: [(pose, ticks)]"""
    at, t = [], 0
    for p, d in frames:
        at.append((t, p["hpitch"] + p["spitch"] + p["sh"], p["up"]))
        t += d
    total, n = t, len(at)

    def back(t):
        """The turn of his back, going softly from one drawing to the next. It has arrived when the next drawing stands."""
        if loop:
            t %= total
        i = max(k for k in range(n) if at[k][0] <= max(t, 0))
        a, d = at[i - 1] if i or loop else at[0], at[i]
        u = min(max(t - d[0], 0) / 2.5, 1)
        return a[1] + (d[1] - a[1]) * (1 - (1 - u) ** 2)
    out, dt = {}, 1 / 8
    q, v = [0.0] * 5, [0.0] * 5
    f = [2 * math.pi * h / 60 for h in (7.6, 8.8, 6.4, 9.8, 7.0)]
    for step in range(int((-total if loop else 0) / dt), int(total / dt) + 1):
        t = step * dt
        kick = (back(t + dt) - 2 * back(t) + back(t - dt)) / dt / dt
        if t >= 0 and abs(t - round(t)) < 1e-6:
            out[round(t)] = [max(-13.0, min(13.0, x)) for x in q]
        for i in range(5):
            v[i] += (-f[i] ** 2 * q[i] - 2 * .17 * f[i] * v[i] + kick * .42) * dt
            q[i] += v[i] * dt
    return out


# A drawing that is held is not left lying there. It arrives a little short of its place, goes a hair too far and comes to rest, and in what is held long he
# breathes, chuckles, weighs, nestles. All of that is the same finished drawing, bent (art/redraw/mend_kuri.py); `pick` says which one it is.
BODY = "up hpitch spitch kpitch kx kz sh shx shz sx sz breath nsx nsz fsx fsz fan".split()
HANDS = (("nx", "ny", "nz"), "na nb nr nel nout".split()), (("fx", "fy", "fz"), "fa fb fr fel fout wa wy".split())
FAR, TWIST = .10, 13.0                                   # no hand is pulled further than so many cells, nor turned by more degrees


def toward(p, q, w):
    """The drawing p, bent by the share w towards q."""
    out = dict(p)
    for k in BODY:
        out[k] = p[k] + w * (q[k] - p[k])
    for i, (at, turns) in enumerate(HANDS):
        if i and p["hold"] != q["hold"]:                 # the fist with the hammer and the open hand are not the same hand
            continue
        d = [q[k] - p[k] for k in at]
        u = min(1, FAR / max(math.hypot(*d) * abs(w), 1e-6)) * w
        for k, v in zip(at, d):
            out[k] = p[k] + u * v
        for k in turns:
            v = u * (q[k] - p[k])
            out[k] = p[k] + max(-TWIST, min(TWIST, v))
    if p["hold"] < .5 and p["lx"] < 1.5:                 # what lies in his hands goes with them
        out["lx"] += (out["nx"] - p["nx"] + out["fx"] - p["fx"]) / 2
        out["lz"] += (out["nz"] - p["nz"] + out["fz"] - p["fz"]) / 2
    return out


def plus(p, **k):
    return {**p, **{n: p[n] + v for n, v in k.items()}}


def alive(frames, loop):
    """[(drawing, ticks, how)] -> [(pose, ticks)]. how: come, how far short of its place it begins; over, how far it goes past it; go, how far it leans to the next
    one before it leaves (or (ticks, share)); does, what he does while it is held: [(ticks, {change})]; since, the drawing he comes from, if it is not in this move."""
    out, n = [], len(frames)
    for i, fr in enumerate(frames):
        p, d, how = fr[0], fr[1], dict(fr[2]) if len(fr) > 2 else {}
        a, b = how["since"] if "since" in how else frames[i - 1][0] if i or loop else K.IDLE, frames[i + 1][0] if i + 1 < n else frames[0][0] if loop else K.IDLE
        come, over, go = how.get("come", .30 if d >= 8 else .20 if d >= 5 else 0), how.get("over", .06 if d >= 12 else 0), how.get("go", .10 if d >= 12 else 0)
        head = [(2, come)] if come else []
        if come:
            head += ([(3, come * .22)] if d >= 8 else []) + ([(3, -over)] if over else [])
        tail = [go if isinstance(go, tuple) else (3, go)] if go else []
        rest = d - sum(q[0] for q in head + tail)
        if rest < 0:
            raise ValueError((i, d))
        out += [(toward(p, a, w), t) for t, w in head]
        for t, change in how.get("does", []):
            out.append((plus(p, **change), t))
            rest -= t
        if rest > 0:
            out.append((p, rest))
        out += [(toward(p, b, w), t) for t, w in tail]
        if sum(q[1] for q in out) != sum(q[1] for q in frames[:i + 1]):
            raise ValueError((i, d, "does too much"))
    return out


def drawn(name, frames, loop=False, events=None, shake=True):
    frames = alive(frames, loop) if shake else frames
    lag = shaken(frames, loop) if shake else None
    t, keys, fr = 0, [], []
    for p, d in frames:
        a = 0
        while a < d:
            now = lag[t + a] if lag else [0] * 5
            left = [max(abs(x) for x in lag[k]) for k in range(t + a, t + d)] if lag else [0]
            b = min(SPLIT, d - a) if max(left) > 1.6 and d > SPLIT else d - a
            keys.append((t + a, {**p, **{f"q{i}": round(p[f"q{i}"] + now[i], 2) for i in range(5)}}, "hold"))
            fr.append((t + a, b))
            a += b
        t += d
    CLIPS[name] = Clip(name, keys, fr, loop=loop, base=K.IDLE, events=events)


def breath(p, n, dur, deep, blink=None):
    """One drawing that breathes: the chest fills, the shell opens and lifts, the handles spread; the hips, knees and boots stand still. Drawn once, bent by art/redraw/mend_kuri.py."""
    out, dur = [], dur if isinstance(dur, (list, tuple)) else [dur] * n
    t = 0
    for i in range(n):
        u = t / sum(dur)
        b = (1 - math.cos(math.tau * u)) / 2
        b = b ** 1.25                                     # he breathes in quicker than out, and rests at the bottom
        late = (1 - math.cos(math.tau * (u - .09))) / 2
        q = {**p, "breath": p["breath"] + deep * b, "sz": p["sz"] + .010 * deep * b, "spitch": p["spitch"] - 1.2 * deep * b, "kpitch": p["kpitch"] - 1.4 * deep * late, "nsz": p["nsz"] + .010 * deep * b, "fsz": p["fsz"] + .010 * deep * b,
             "fz": p["fz"] + .012 * deep * late, "fan": p["fan"] + 1.8 * deep * late, "lz": p["lz"]}
        if blink and i in blink:
            q["lid"] = 1
        out.append((q, dur[i]))
        t += dur[i]
    return out


BLINK = [12] * 11 + [8, 7, 12, 12, 8, 8]                 # the lid comes down at 140
drawn("idle", breath(IDLE, 17, BLINK, 1.7, blink=(12,)), True, shake=False)

# he laughs into his collar: three times the shoulders go up, the last time only a little
HOME = dict(go=(2, .30))                                 # on the way back to where he always sits
GIGGLE = [(5, {}), (3, dict(nsz=.034, fsz=.034, sz=.014, kpitch=-3.0, breath=.5)), (4, dict(nsz=-.006, fsz=-.006, kpitch=2.0)), (3, dict(nsz=.030, fsz=.030, sz=.012, kpitch=-2.4, breath=.4)), (4, dict(nsz=-.006, fsz=-.006, kpitch=1.6)),
          (3, dict(nsz=.016, fsz=.016, sz=.006, kpitch=-1.0))]
drawn("greet", [(DIP, 6), (UP, 9), (HALF, 5), (SHY, 46, dict(does=GIGGLE)), (HALF, 5), (RISE, 6, HOME)])
# it is heavy: his hands go down with it, then he weighs it
WEIGH = [(6, {}), (4, dict(nz=.021, fz=.022, lz=.0215, spitch=-.8)), (5, dict(nz=.038, fz=.040, lz=.039, spitch=-1.4, breath=.4)), (4, dict(nz=-.012, fz=-.013, lz=-.0125, spitch=.6)), (4, dict(nz=.010, fz=.010, lz=.010))]
drawn("take", [(STOW, 8), (REACH, 8), (WEIGHT, 6, dict(come=.35)), (CRADLE, 40, dict(does=WEIGH, go=0))], events=dict(carry=[16, 62]))
drawn("holds", breath(CRADLE, 14, [12] * 12 + [8, 8], 1.1), True, dict(carry=[0, 9999]), shake=False)
# the ear is on it: he settles, and breathes as softly as he can
NESTLE = [(6, {}), (6, dict(kpitch=1.4, kx=.004, spitch=.4)), (6, dict(kpitch=2.0, kx=.006, spitch=.6)), (9, dict(kpitch=1.4, kx=.004, breath=.7, nsz=.006, fsz=.006, sz=.004)), (9, dict(kpitch=1.0, kx=.003, breath=1.2, nsz=.010, fsz=.010, sz=.007))]
FREE = {**CRADLE, **ANVIL}                               # his hands come up empty again
drawn("listen", [(LAY, 9, dict(since=CRADLE)), (FREE, 3), (STOW, 5, dict(come=0)), (RISE, 3), (AIM, 7), (TAP, 6, dict(come=0)), (LISTEN, 56, dict(does=NESTLE)), (RISE, 10, HOME)], events=dict(carry=[0, 0], tap=[27, 27]))
drawn("tap", [(RISE, 6), (AIM, 10), (TAP, 4), (AIM, 7), (TAP, 6, dict(come=0)), (LISTEN, 60, dict(does=NESTLE)), (AIM, 8), (RISE, 12, HOME)], events=dict(tap=[16, 27]))
drawn("strike", [(SET, 5, dict(since=CRADLE)), (LIFT, 3), (TOP, 4, dict(come=.16)), (FORCE, 2), (HIT, 4, dict(go=(2, .14))), (BOUNCE, 3), (LIFT, 2), (TOP, 5, dict(come=.16)), (FORCE, 2), (SEAL, 7, dict(come=0, go=(3, .10))), (BOUNCE, 3), (RISE, 4)], events=dict(hit=[14, 30]))
drawn("give", [(OFFER, 9, dict(since=RISE)), (RISE, 4), (BOW, 30, dict(does=[(8, {}), (9, dict(breath=.6, nsz=.010, fsz=.010))])), (RISE, 8, HOME)], events=dict(off=[1, 1]))
STAY = dict(come=0, over=0, go=0)                        # only the head turns
drawn("sorry", [(SORRY, 12, dict(go=0)), (NO_NEAR, 12, STAY), (SORRY, 5, STAY), (NO_FAR, 12, STAY), (SORRY, 5, STAY), (NO_NEAR, 11, STAY),
                (SORRY, 22, dict(come=0, over=0, does=[(4, {}), (4, dict(breath=.7, nsz=.010, fsz=.010, sz=.005)), (5, dict(breath=-.5, nsz=-.012, fsz=-.012, sz=-.004, kpitch=1.5))]))])
# every drawing once, in the order of the sheets: only to look at them (KURI_ALL=1)
if os.environ.get("KURI_ALL"):
    CLIPS["all"] = Clip(events=None, name="all", keys=[(i, p, "hold") for i, p in enumerate(ALL)], frames=[(i, 1) for i in range(len(ALL))], base=K.IDLE)
