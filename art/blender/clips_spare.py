"""How the Sparehand moves. Every drawing is a stance (spare.py says what the numbers mean) and the ticks it is held for.

It is uncanny because its middle hardly moves while everything on it does: ten fingers run in one wave, and the hand in front goes on feeling
the air like something of its own. Nothing starts or stops all at once: the middle leads, the wrists follow, the fingers come last.
"""
import copy
import math

import spare

CLIPS = {}


def Clip(name, drawings, loop=False):
    CLIPS[name] = dict(n=len(drawings), dur=[t for _s, t in drawings], loop=loop, f=lambda i: drawings[i][0])


# as it stands on its sheet
STAND = dict(
    at=(.037, 0, .687), yaw=0, pitch=5, roll=0, flare=0,
    R=dict(az=226, el=-1.5, ro=-7, ext=0), F=dict(az=-21, el=-33, ro=-35, ext=0), U=dict(az=-8, el=28, ro=-67, ext=0),
    Rd=dict(a=("t", -.530, -.31, 0), b=("t", -.775, -.13, 0), c=("t", -.975, .22, 0), t=("t", -.040, .20, 0), u=("t", -.13, .46, 0)),
    Fd=dict(a=("t", .800, -.04, 0), b=("t", .925, .42, 0), c=("t", .75, .58, 0), t=("t", .365, -.02, 0), u=("t", .235, .30, 0)),
    Ud=dict(a=("a", 6, 14, 48, 56), b=("a", -5, -8, 42, 36), c=("a", -15, -18, 40, 42), t=("a", -60, -100, 80, 20)))


# ---------------------------------------------------------------- tools
def st(base=STAND, dx=0, dz=0, **new):
    """The same stance with some numbers changed. dx, dz: the middle piece moves that far, the tips stay where they stand."""
    S = copy.deepcopy(base)
    for k, v in new.items():
        if isinstance(v, dict):
            S[k].update(v)
        else:
            S[k] = v
    S["at"] = (S["at"][0] + dx, S["at"][1], S["at"][2] + dz)
    return S


def held(s, *b, thumb=None, step=0.0, only="abctu"):
    """All fingers of a hand alike. s: how wide they are spread, b: their bends. step: every next one is bent that much more. thumb: its own bends."""
    out = {}
    for k in only:
        if k in "tu":
            out[k] = ("a", *(thumb or (s * .5, b[0] * .5, b[1] * .7, b[2] * .7)))
        else:
            i = "abc".index(k) - 1
            out[k] = ("a", -s * i, b[0] + step * i, *(v + step * i for v in b[1:]))
    return out


def dirs(S, hand, k):
    if S[hand + "d"][k][0] == "d":
        return S[hand + "d"][k][1]
    return spare.solve(S)["hands"][hand][2][k]


def mix(A, B, u, lift=0.0, **own):
    """A stance between two others, or a little past the second (u above 1). own: another u for a part (body, R, F, U, Rd, Fd, Ud): that is how
    parts lead and lag. lift: tips that walk from one place to another go over a hill this high."""
    w = lambda k: own.get(k, own.get(k[0], u) if len(k) == 2 else u)
    S = dict(flare=A.get("flare", 0) + (B.get("flare", 0) - A.get("flare", 0)) * min(max(w("body"), 0), 1))
    q = w("body")
    S["at"] = tuple(a + (b - a) * q for a, b in zip(A["at"], B["at"]))
    for k in ("yaw", "pitch", "roll"):
        S[k] = A[k] + (B[k] - A[k]) * q
    S["floor"] = A.get("floor") or B.get("floor")
    for h in "RFU":
        q = w(h)
        S[h] = {k: A[h].get(k, 0) + (B[h].get(k, 0) - A[h].get(k, 0)) * q for k in ("az", "el", "ro", "ext")}
        S[h + "d"] = {}
        q = w(h + "d")
        for k, a in A[h + "d"].items():
            b, v = B[h + "d"][k], q[k] if isinstance(q, dict) else q
            if a[0] == b[0] == "t":
                hill = lift * math.sin(math.pi * min(max(v, 0), 1)) if math.dist(a[1:4], b[1:4]) > .03 else 0
                S[h + "d"][k] = ("t", *(x + (y - x) * v for x, y in zip(a[1:3], b[1:3])), max(a[3] + (b[3] - a[3]) * v, 0) + hill, *(a if v < .5 else b)[4:])
            elif a[0] == b[0] == "a":
                n = max(len(a), len(b))
                a, b = (tuple(t) + (t[-1],) * (n - len(t)) for t in (a, b))
                S[h + "d"][k] = ("a", *(x + (y - x) * v for x, y in zip(a[1:], b[1:])))
            else:
                v = min(max(v, 0), 1)
                S[h + "d"][k] = ("d", [((x + (X - x) * v).normalized(), (z + (Z - z) * v).normalized()) for (x, z), (X, Z) in zip(dirs(A, h, k), dirs(B, h, k))])
    return S


def feel(S, t, much=1.0, times=2):
    """The hand in front feels the air: a ripple runs over its fingers, each joint a little later than the one before. t: 0 to 1, once round."""
    a = math.tau * t
    U = S["U"]
    wave = lambda late, n=1: math.sin(n * a - late) + math.sin(late)          # nothing at t = 0: the first drawing is the stance itself
    U["az"] += 7 * much * wave(0)
    U["el"] += 4.5 * much * wave(.9)
    U["ro"] += 5 * much * wave(1.4)
    for i, k in enumerate("cba"):
        d = S["Ud"][k]
        if d[0] == "a":
            p = i * .95
            S["Ud"][k] = ("a", d[1] + 3 * much * wave(i), d[2] + 9 * much * wave(p, times), d[3] + 11 * much * wave(p + .8, times), d[4] + 11 * much * wave(p + 1.6, times))
    return S


def tap(S, hand, k, high, dx=0.0):
    d = S[hand + "d"][k]
    S[hand + "d"][k] = ("t", d[1] + dx, d[2], d[3] + high, *d[4:])


# ---------------------------------------------------------------- standing: it breathes, feels, and now and then drums with its fingers
def _idle(i, n=16):
    t = i / n
    a = math.tau * t
    S = st(dx=.007 * math.sin(a + 1), dz=.011 * math.sin(a), pitch=5 + 1.1 * math.sin(a - .7), roll=1.2 * math.sin(a + 2))
    S["R"]["el"] += 1.5 * math.sin(a - .5)
    S["F"]["el"] -= 1.5 * math.sin(a - .5)
    feel(S, t)
    for hand, k, at in (("F", "b", 8), ("F", "a", 9), ("F", "t", 10), ("F", "b", 11), ("F", "a", 12), ("F", "t", 13)):      # far, near, thumb, and once more
        q = (i - at) % n
        if q < 2:
            tap(S, hand, k, (.075, .030)[q], (.012, .02)[q])
    return S


Clip("idle", [(_idle(i), 5) for i in range(16)], loop=True)

# ---------------------------------------------------------------- the scuttle: one wave through ten fingers
LOOPS = 1.30                    # cells it covers in one round of the twelve drawings
STANDS = 0.27                   # the share of the round a finger stands on the floor
LOW = st(dz=-.085, dx=.02, pitch=-1, R=dict(el=4), F=dict(el=-24), U=dict(az=-6, el=21, ro=-58, ext=.02),
         Rd=dict(a=("t", -.52, -.29, 0), b=("t", -.71, -.14, 0), c=("t", -.82, .20, 0), t=("t", -.12, .10, 0), u=("t", -.17, .36, 0)),
         Fd=dict(a=("t", .73, -.08, 0), b=("t", .80, .32, 0), c=("t", .66, .48, 0), t=("t", .38, -.08, 0), u=("t", .29, .27, 0)),
         Ud=dict(a=("a", 14, 8, 30, 34), b=("a", -4, -8, 38, 40), c=("a", -16, -14, 44, 42), t=("a", -60, -100, 80, 20)))
WAVE = dict(Rc=.0, Fb=.1, Rb=.2, Fa=.3, Ra=.4, Ft=.5, Rt=.6, Fu=.7, Ru=.8, Fc=.9)


def _step(x, y, u):
    """Where a tip is in its round. It stands still on the floor while the body passes, then it is flicked ahead."""
    long = LOOPS * STANDS
    if u < STANDS:
        return x + long * (.5 - u / STANDS), y, 0.0
    v = (u - STANDS) / (1 - STANDS)
    go = v * v * (3 - 2 * v)
    return x + long * (go - .5) + .05 * math.sin(math.pi * v) * (v - .3), y, .155 * math.sin(math.pi * v ** .8) ** 1.1


def _scuttle(i, n=12):
    t = i / n
    a = math.tau * t
    S = st(LOW, dz=.007 * math.sin(2 * a), pitch=-1 + 1.0 * math.sin(2 * a + 1), roll=1.4 * math.sin(a))
    for key, at in WAVE.items():
        h, k = key
        _t, x, y, _z = LOW[h + "d"][k]
        S[h + "d"][k] = ("t", *_step(x, y, (t + at) % 1))
    S["R"]["az"] += 5 * math.sin(a)
    S["F"]["az"] += 5 * math.sin(a + 2)
    feel(S, t, 1.15, times=1)
    return S


Clip("walk", [(_scuttle(i), 2) for i in range(12)], loop=True)

# ---------------------------------------------------------------- it turns: the raised hand goes first, the fingers scramble after it. It has a lamp on
# either side, so after half a turn it is its own mirror image, and there the game mirrors it
_swap = lambda S, h, **k: {new: ("t", -S[h + "d"][old][1], S[h + "d"][old][2], 0) for new, old in k.items()}
ROUND = dict(copy.deepcopy(STAND), at=(-.037, 0, .687), yaw=-180, R=dict(az=134, el=-1.5, ro=7, ext=0), F=dict(az=21, el=-33, ro=35, ext=0), U=dict(az=8, el=28, ro=67, ext=0),
             Rd=_swap(STAND, "R", c="a", b="b", a="c", t="u", u="t"), Fd=_swap(STAND, "F", c="a", b="b", a="c", t="u", u="t"))
ROUND["Ud"] = {"a": STAND["Ud"]["c"], "b": STAND["Ud"]["b"], "c": STAND["Ud"]["a"], "t": STAND["Ud"]["t"]}
ROUND["Ud"]["a"] = ("a", 15, -18, 40, 42)
ROUND["Ud"]["c"] = ("a", -6, 14, 48, 56)


def _turn(u, dz, lead, high, reach=0.0):
    """u: how far round. Tips go round with it on a circle, not straight across."""
    A, B = STAND, ROUND
    S = mix(A, B, u, U=min(u + lead, 1.04))
    S["R"]["az"] = 226 - 92 * u
    for h in "RF":
        for k, a in A[h + "d"].items():
            b = B[h + "d"][k]
            r0, r1, t0, t1 = math.hypot(a[1], a[2]), math.hypot(b[1], b[2]), math.atan2(a[2], a[1]), math.atan2(b[2], b[1])
            while t1 > t0:
                t1 -= math.tau
            if t0 - t1 > math.tau * .8:
                t1 += math.tau
            late = min(max(u * 1.12 - .06 * ("cbatu".index(k) % 3), 0), 1)
            r, t = (r0 + (r1 - r0) * late) * (1 - .22 * math.sin(math.pi * late)), t0 + (t1 - t0) * late
            step = (high if ("abctu".index(k) + (h == "F")) % 2 else high * .25) if 0 < late < 1 else 0
            S[h + "d"][k] = ("t", r * math.cos(t), r * math.sin(t), step)
    S["at"] = (S["at"][0], 0, S["at"][2] + dz)
    S["U"]["ext"] = reach
    return S


Clip("turn", [(_turn(.04, -.05, .16, .03), 2), (_turn(.24, -.07, .28, .12, .02), 2), (_turn(.50, -.05, .26, .15, .03), 1), (_turn(.76, -.06, .22, .12, .02), 1), (_turn(.96, -.04, .08, .05), 2),
              (st(ROUND, dz=-.015, U=dict(el=31)), 2)])

# ---------------------------------------------------------------- the tell: the raised hand shuts, is thrown up and springs open. Then it only sinks, lower and lower
FIST = held(0, 66, 78, 62, thumb=(-30, 40, 50, 40), only="abct")
STAR = held(27, -14, 12, 12, thumb=(8, -8, 14, 12), step=2, only="abct")
SHUT = st(dz=-.030, dx=.030, pitch=-2, U=dict(az=-14, el=14, ro=-70, ext=-.02), Ud=FIST)
OPEN = st(dz=-.075, dx=-.020, pitch=9, flare=1, U=dict(az=-10, el=58, ro=-74, ext=.035), Ud=STAR)
COIL = st(dz=-.205, dx=-.085, pitch=16, flare=1, U=dict(az=-14, el=66, ro=-80, ext=.0), Ud=held(30, -20, 16, 18, thumb=(12, -14, 18, 16), step=2, only="abct"))


def _tense(u, shake, dz=0.0):
    S = mix(OPEN, COIL, u)
    S["at"] = (*S["at"][:2], S["at"][2] + dz)
    for i, k in enumerate("abc"):
        d = S["Ud"][k]
        S["Ud"][k] = ("a", d[1] + shake * (1, -.6, -1)[i], d[2] + shake * (.8, -1, .7)[i], d[3], d[4])
    S["U"]["ro"] += shake * .5
    return S


Clip("spread", [
    (mix(STAND, SHUT, 1, U=.8, Ud=.75), 2),
    (mix(SHUT, OPEN, .45, body=.3, U=.62, Ud=dict(a=.05, b=.12, c=.2, t=0)), 2),
    (mix(SHUT, OPEN, 1, body=.62, U=1.10, Ud=dict(a=1.05, b=1.12, c=1.18, t=.9)), 2),
    (mix(SHUT, OPEN, 1, body=1.0, U=1.05, Ud=1.10), 2),
    (_tense(.10, -1.5), 3), (_tense(.32, 1.5), 3), (_tense(.52, -1.8), 4), (_tense(.68, 2.0), 4), (_tense(.80, -2.2), 4), (_tense(.90, 2.6), 4), (_tense(1.0, -3.0, -.01), 3),
    (_tense(1.14, 3.2, -.035), 3)])

# ---------------------------------------------------------------- the leap. The game carries it along the arc; here it uncoils, gathers itself, and reaches for the floor
FLY = dict(flare=1, floor=False)
LONG = st(at=(.10, 0, .96), pitch=38, R=dict(az=196, el=-24, ro=-6, ext=.05), F=dict(az=-14, el=-104, ro=-20, ext=.05), U=dict(az=-6, el=8, ro=-66, ext=.06),
          Rd=held(10, 4, 8, 10), Fd=held(9, 2, 8, 12), Ud=held(18, -6, 14, 18, thumb=(0, 0, 14, 14), only="abct"), **FLY)
TUCK = st(at=(.03, 0, .84), pitch=20, R=dict(az=214, el=-6, ro=-10), F=dict(az=-20, el=-58, ro=-28), U=dict(az=-10, el=30, ro=-68),
          Rd=held(17, 34, 40, 34), Fd=held(16, 38, 46, 40), Ud=held(24, -10, 34, 40, thumb=(6, 0, 24, 24), only="abct"), **FLY)
OVER = st(at=(.0, 0, .84), pitch=-4, R=dict(az=214, el=12, ro=-10), F=dict(az=-18, el=-30, ro=-30), U=dict(az=-8, el=18, ro=-52, ext=.02),
          Rd=held(20, 10, 40, 42), Fd=held(20, 8, 40, 44), Ud=held(28, -22, 40, 46, thumb=(12, -6, 26, 28), only="abct"), **FLY)
DIVE = st(at=(-.02, 0, .94), pitch=-27, R=dict(az=206, el=22, ro=-8, ext=.02), F=dict(az=-14, el=-22, ro=-28, ext=.04), U=dict(az=-6, el=12, ro=-46, ext=.06),
          Rd=held(17, 12, 26, 28), Fd=held(24, -12, 22, 28), Ud=held(31, -28, 26, 38, thumb=(16, -12, 22, 26), only="abct"), **FLY)
REACH = st(at=(-.01, 0, .90), pitch=-18, R=dict(az=214, el=-2, ro=-8, ext=.03), F=dict(az=-14, el=-34, ro=-26, ext=.05), U=dict(az=-6, el=-4, ro=-34, ext=.06),
           Rd=held(20, 14, 24, 26), Fd=held(24, 4, 20, 24), Ud=held(30, -16, 26, 34, thumb=(14, -4, 22, 24), only="abct"), **FLY)
Clip("leap", [
    (LONG, 2), (mix(LONG, TUCK, .28, body=.2, U=.1, Rd=.1, Fd=.2), 2), (mix(LONG, TUCK, 1, U=.9, Rd=.72, Fd=.85), 3), (mix(TUCK, OVER, .62, body=.55, Rd=.4), 4),
    (mix(OVER, DIVE, .20, body=.15, Rd=.05), 5), (mix(OVER, DIVE, .82, body=.72, Ud=1.05), 5), (mix(DIVE, REACH, .30, body=.2), 4), (REACH, 3)])

# ---------------------------------------------------------------- it comes down on its knuckles: the fingers buckle, the middle nearly hits the floor, and for a while it hangs there
_buck = lambda out: dict(
    Rd=dict(a=("t", -.40 - out * .7, -.24 - out, 0), b=("t", -.58 - out, -.10 - out * .3, 0), c=("t", -.62 - out, .20 + out * .4, 0), t=("t", -.14, .05 - out * .3, 0), u=("t", -.20, .30, 0)),
    Fd=dict(a=("t", .66 + out, -.10 - out * .5, 0), b=("t", .72 + out, .20 + out * .3, 0), c=("t", .60 + out * .7, .36 + out * .6, 0), t=("t", .38, -.16 - out * .5, 0), u=("t", .30, .20, 0)))
SLAM = st(at=(.03, 0, .335), pitch=-9, R=dict(az=222, el=12, ro=-8), F=dict(az=-22, el=-6, ro=-26), U=dict(az=-8, el=14, ro=-30, ext=.07), flare=0, floor=True,
          Ud=held(30, 6, 24, 38, thumb=(14, 14, 24, 24), only="abct"), **_buck(.10))
FLAT = st(SLAM, at=(.02, 0, .275), pitch=-5, R=dict(el=20), F=dict(el=4), U=dict(el=9, ext=.06), Ud=held(34, -4, 30, 44, thumb=(18, 8, 28, 30), only="abct"), **_buck(.17))
HANG = st(SLAM, at=(.015, 0, .335), pitch=-6, R=dict(el=14), F=dict(el=-4), U=dict(az=-6, el=27, ro=-34, ext=.05), Ud=held(18, 34, 34, 30, thumb=(-20, 10, 30, 30), step=6, only="abct"), **_buck(.13))
Clip("land", [
    (SLAM, 2), (FLAT, 2), (mix(FLAT, st(HANG, dz=.085, pitch=1, U=dict(el=42)), 1, U=.8, Ud=.5), 2), (mix(FLAT, HANG, 1, Ud=.8), 3), (st(HANG, dz=-.018), 4),
    (st(HANG, dz=-.030, pitch=-7, U=dict(el=22)), 5), (mix(HANG, STAND, .20, body=.16, U=.06, Ud=0, Rd=.0, Fd=0), 6), (mix(HANG, STAND, .66, lift=.06, body=.70, U=.45, Ud=.30, Rd=dict(a=.4, b=1, c=.3, t=1, u=.5), Fd=dict(a=1, b=.3, c=1, t=.4, u=1)), 5),
    (mix(HANG, STAND, 1, body=1.05, U=.92, Ud=.75), 5)])

# ---------------------------------------------------------------- hit from the side, and hit from above
KICK = st(at=(-.075, 0, .725), pitch=19, roll=-5, floor=True, R=dict(el=-12), F=dict(el=-50, ro=-28), U=dict(az=-20, el=62, ro=-40, ext=.03), Ud=held(13, -26, 44, 50, thumb=(-20, 0, 30, 30), step=3, only="abct"),
          Fd=dict(a=("t", .74, -.05, .10), t=("t", .30, -.04, .05), b=("t", .88, .40, .04)))
CRINGE = st(at=(-.105, 0, .640), pitch=13, roll=-3, U=dict(az=-24, el=60, ro=-80, ext=-.02), Ud=held(4, 48, 62, 54, thumb=(-20, 20, 40, 40), only="abct"))
Clip("hurt", [(KICK, 2), (mix(KICK, CRINGE, .75, Ud=.55, F=.9), 3), (mix(CRINGE, STAND, .35, body=.45, Ud=.15), 3), (mix(CRINGE, STAND, .92, body=1.08, U=.8, Ud=.6), 4)])
PRESS = st(SLAM, at=(.01, 0, .40), pitch=-12, U=dict(az=-8, el=16, ro=-34, ext=.03), Ud=held(12, 40, 40, 36, thumb=(0, 30, 30, 30), only="abct"), flare=0)
Clip("hurt2", [(PRESS, 2), (mix(PRESS, HANG, .7, U=.5), 3), (mix(PRESS, STAND, .40, body=.45, U=.25, Ud=.2, Rd=.3, Fd=.3), 3), (mix(PRESS, STAND, .95, body=1.05, U=.85, Ud=.7), 4)])

# ---------------------------------------------------------------- struck while it coils or flies: thrown over, on to its back
HIT = st(at=(-.10, 0, .74), pitch=34, roll=-22, flare=0, R=dict(az=214, el=-20, ro=-4, ext=.03), F=dict(az=-10, el=-40, ro=-20, ext=.03), U=dict(az=-20, el=88, ro=-80, ext=.05),
         Rd=held(16, -6, 14, 16), Fd=held(20, -20, 10, 12), Ud=held(26, -34, 4, 6, thumb=(14, -24, 6, 6), only="abct"), floor=True)
OVER1 = st(at=(-.14, 0, .80), pitch=30, roll=-92, flare=0, R=dict(az=200, el=4, ro=0, ext=.02), F=dict(az=-4, el=-24, ro=-10, ext=.02), U=dict(az=-10, el=58, ro=-60, ext=.02),
           Rd=held(22, 10, 26, 28), Fd=held(24, 4, 24, 28), Ud=held(26, -10, 24, 28, thumb=(12, 0, 20, 20), only="abct"), floor=True)
BACK = st(at=(-.06, 0, .235), pitch=0, roll=-180, flare=0, R=dict(az=168, el=-34, ro=0), F=dict(az=12, el=-74, ro=0), U=dict(az=4, el=-6, ro=40),
          Rd=held(20, 6, 42, 44, step=4), Fd=held(20, 4, 44, 46, step=-4), Ud=held(20, 6, 40, 44, thumb=(4, 10, 24, 24), step=4, only="abct"), floor=True)
FLOP = st(BACK, dz=-.035, pitch=-4, R=dict(el=-6), F=dict(el=-20), U=dict(el=22, az=-2), Rd=held(28, -30, 14, 18), Fd=held(28, -28, 14, 18), Ud=held(28, -24, 12, 16, thumb=(16, -16, 10, 10), only="abct"))
Clip("stagger", [
    (HIT, 2), (mix(HIT, OVER1, .5, body=.55, Rd=.3, Fd=.3, Ud=.3), 2), (OVER1, 3), (mix(OVER1, BACK, .52, body=.60, R=.35, F=.35, U=.35, Rd=.2, Fd=.2, Ud=.2), 3), (FLOP, 2),
    (mix(FLOP, st(BACK, dz=.075, pitch=5, roll=-172), .9, Rd=.45, Fd=.45, Ud=.45), 3), (mix(FLOP, BACK, .8, body=1.1, Rd=.7, Fd=.6, Ud=.6), 3), (st(BACK, roll=-184), 4)])


def _beetle(i, n=8):
    """On its back: all hands in the air, and none of them finds anything to hold on to."""
    a = math.tau * i / n
    S = st(BACK, roll=-180 + 7 * math.sin(a), pitch=2.5 * math.sin(a + 1), dz=.006 * math.sin(2 * a), dx=.012 * math.sin(a))
    for h, late, al, az in (("R", 0, 9, 9), ("F", 2.2, 8, 9), ("U", 4.1, 11, 10)):
        S[h]["el"] += al * math.sin(a - late)
        S[h]["az"] += az * math.sin(a - late - 1.2)
        for j, k in enumerate(S[h + "d"]):
            d, p = S[h + "d"][k], a - late - j * 1.05
            S[h + "d"][k] = ("a", d[1] + 4 * math.sin(p), d[2] + 24 * math.sin(p), d[3] + 20 * math.sin(p - .9), d[4] + 20 * math.sin(p - 1.8))
    return S


Clip("stunned", [(_beetle(i), 4) for i in range(8)], loop=True)

# ---------------------------------------------------------------- up again: everything shuts, then it throws itself round and lands on its fingers
BALL = st(BACK, dz=-.015, roll=-196, R=dict(el=-46), F=dict(el=-66), U=dict(el=-34), Rd=held(6, 50, 60, 50), Fd=held(6, 50, 60, 50), Ud=held(6, 52, 60, 50, thumb=(-10, 40, 40, 40), only="abct"))
HEAVE = st(at=(-.03, 0, .40), pitch=6, roll=-118, floor=True, flare=0, R=dict(az=190, el=-8, ro=0, ext=.03), F=dict(az=-8, el=-34, ro=-10, ext=.03), U=dict(az=0, el=30, ro=-20, ext=.03),
           Rd=held(24, 0, 12, 14), Fd=held(24, 0, 12, 14), Ud=held(26, -16, 12, 14, thumb=(12, -8, 12, 12), only="abct"))
WHIRL = st(at=(.02, 0, .66), pitch=8, roll=-48, floor=True, flare=0, R=dict(az=212, el=2, ro=-4, ext=.02), F=dict(az=-14, el=-30, ro=-24, ext=.02), U=dict(az=-6, el=46, ro=-50, ext=.03),
           Rd=held(22, 14, 26, 30), Fd=held(22, 14, 28, 32), Ud=held(26, -14, 26, 30, thumb=(10, 0, 20, 20), only="abct"))
Clip("rise", [
    (mix(BACK, BALL, .7, body=.5), 3), (BALL, 3), (mix(BALL, HEAVE, .75, body=.7, Rd=.9, Fd=.9, Ud=.5), 2), (mix(HEAVE, WHIRL, .55, Ud=.3), 2), (mix(HEAVE, WHIRL, 1, body=1.15), 2),
    (mix(SLAM, STAND, .30, U=.9, Ud=.55, Rd=.45, Fd=.45), 2), (mix(SLAM, STAND, .80, body=.70, U=1.1, Ud=1.2, Rd=1, Fd=1), 3), (st(dz=.012, U=dict(el=31)), 3)])
