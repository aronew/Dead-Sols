"""How the Eave Widow moves. widow.py says what the numbers of a stance mean.

A clip is a target for every tick; what hangs loose on her (the hooks that hold nothing, the shells) follows it a little later on springs.
Nothing starts all at once: the eye goes first, the body after it, then the legs, one by one.
"""
import copy
import math

from mathutils import Vector

import widow

BEAM = widow.BEAM
CLIPS = {}
ALL = ("N1", "N2", "N3", "F1", "F2", "F3")
HOOKS = ("N1", "F1")
HOLD = ("F2", "N2", "F3", "N3")


# ---------------------------------------------------------------- tools
def st(base, dx=0, dy=0, dz=0, **new):
    """The same stance with some numbers changed. dx, dz: the body moves that far, the claws stay where they hold."""
    S = copy.deepcopy(base)
    for k, v in new.items():
        if isinstance(v, dict):
            S[k].update(v)
        else:
            S[k] = v
    S["at"] = tuple(a + b for a, b in zip(S["at"], (dx, dy, dz)))
    return S


L = lambda T, d, b, c: dict(T=T, d=d, b=b, c=c)
EASE = dict(lin=lambda u: u, soft=lambda u: u * u * (3 - 2 * u), fall=lambda u: u * u, whip=lambda u: u ** 3, land=lambda u: 1 - (1 - u) ** 2, snap=lambda u: 1 - (1 - u) ** 4,
            over=lambda u: 1 + 2.4 * (u - 1) ** 3 + 1.4 * (u - 1) ** 2)
mixv = lambda a, b, u: tuple(x + (y - x) * u for x, y in zip(a, b))


def mix(A, B, u, **own):
    """Between two stances, or a little past the second. own: another u for body, look, or a leg."""
    S = {}
    w = lambda k: own.get(k, own.get("legs", u) if k in ALL else own.get("body", u) if k in ("at", "yaw", "pitch", "roll") else u)
    for k in ("yaw", "pitch", "roll", "slit"):
        S[k] = A[k] + (B[k] - A[k]) * w(k)
    for k in ("at", "look", "lift"):
        S[k] = mixv(A[k], B[k], w(k))
    S["hot"], S["beam"] = (B if u >= .5 else A)["hot"], (B if u >= 1 else A)["beam"]
    for k in ALL:
        q = w(k)
        S[k] = {v: mixv(A[k][v], B[k][v], q) for v in "Tdbc"}
    return S


def flipped(S):
    """The mirror image of a stance: near legs and far legs change places."""
    m = lambda v: (-v[0], v[1], v[2])
    Q = dict(copy.deepcopy(S), at=m(S["at"]), yaw=-180 - S["yaw"], roll=-S["roll"], look=(-S["look"][0], S["look"][1]))
    for k in ALL:
        Q[k] = {v: m(w) for v, w in S["NF"[k[0] == "N"] + k[1]].items()}
    return Q


def tuck(S, k, T, d, b, c):
    """A claw held at a place of the body, not of the world."""
    B = widow.body(S)
    r = B.to_3x3()
    S[k] = dict(T=tuple(B @ Vector(T)), d=tuple(r @ Vector(d)), b=tuple(r @ Vector(b)), c=tuple(r @ Vector(c)))
    return S


def Track(*keys, steps=()):
    """keys: (tick, stance, how it gets there, {body, look or leg: ticks later}). steps: (leg, from, to, where its claw goes, over which hill, how).
    A leg with steps stands still between them."""
    first = {}

    def at(t):
        def between(t):
            if t <= keys[0][0]:
                return keys[0][1], keys[0][1], 0
            for (t0, A, *_), (t1, B, *how) in zip(keys, keys[1:]):
                if t < t1:
                    return A, B, EASE[how[0] if how else "soft"]((t - t0) / (t1 - t0))
            return keys[-1][1], keys[-1][1], 0
        S = mix(*between(t))
        late = {}
        for q in keys:
            if len(q) > 3:
                late = q[3] if t <= q[0] + 12 else late
                if t <= q[0]:
                    break
        for who, n in late.items():
            Q = mix(*between(max(t - n, 0)))
            for k in (("yaw", "pitch", "roll") if who == "turn" else (who,)):
                S[k] = Q[k]
        for k in ALL:
            mine = [s for s in steps if s[0] == k]
            if not mine:
                continue
            now = keys[0][1][k]
            for _k, a, b, to, hill, *how in mine:
                if t >= b:
                    now = to
                elif t > a:
                    u = EASE[how[0] if how else "soft"]((t - a) / (b - a))
                    h = math.sin(math.pi * (t - a) / (b - a))
                    now = {v: mixv(now[v], to[v], u) for v in "Tdbc"}
                    now["T"] = tuple(p + q * h for p, q in zip(now["T"], hill))
            S[k] = copy.deepcopy(now)
        return S
    return at


def Clip(name, n, at, holds, loop=False, loose=(), swing=(.055, .13), rattle=1.0, floor=False, events=None, start=None):
    """n: how many ticks. at(t): the stance it wants to be in. holds: ticks of every drawing. loose: legs that hang and lag behind: their T moves with the
    body. swing: how stiff and how damped. rattle: how much the shells answer. start: the clip before, whose swing goes on in this one."""
    if isinstance(holds, int):
        holds = [holds] * (n // holds)
    assert sum(holds) == n, (name, sum(holds), n)
    want = [at(t) for t in range(n)]
    runs = 5 if loop else 1
    P, V = {}, {}
    sh, shv = [0.0] * 3, [0.0] * 3
    out = []
    seq = [want[t % n] for t in range(n * runs)]
    before = start[-1] if start else None
    for i, S in enumerate(seq):
        S = copy.deepcopy(S)
        a, b, c = (seq[max(j, 0)]["at"][2] + .004 * seq[max(j, 0)]["pitch"] for j in (i - 1, i, min(i + 1, len(seq) - 1) - len(seq)))
        if i + 1 >= len(seq):
            c = 2 * b - a
        acc = a + c - 2 * b if i else 0
        for k in range(3):                                  # the shells jump when the body drops away under them, and clap shut
            shv[k] += -(.20 + .03 * k) * sh[k] - .20 * shv[k] - acc * (75 + 35 * k) * rattle
            sh[k] = max(sh[k] + shv[k], 0)
            shv[k] = shv[k] * (-.35) if sh[k] == 0 and shv[k] < 0 else shv[k]
        S["lift"] = tuple(v + min(q, 26) for v, q in zip(S["lift"], sh))
        for k in loose:
            goal = Vector(S[k]["T"])
            if k not in P:
                P[k], V[k] = (Vector(before[k]["T"]), Vector()) if before else (goal.copy(), Vector())
            V[k] += (goal - P[k]) * swing[0] - V[k] * swing[1]
            P[k] += V[k]
            off = P[k] - goal
            if off.length > .30:
                P[k] = goal + off * (.30 / off.length)
            S[k]["T"] = tuple(P[k])
            S[k]["d"] = tuple(Vector(S[k]["d"]).normalized() + (P[k] - goal) * 2.2)
        if floor:
            for k in ALL:
                x, y, z = S[k]["T"]
                S[k]["T"] = (x, y, max(z, 0))
        out.append(S)
    out = out[-n:]
    ticks = [sum(holds[:i]) for i in range(len(holds))]
    CLIPS[name] = dict(n=len(holds), dur=list(holds), loop=loop, events=events or {}, f=lambda i: out[ticks[i]], ticks=out)
    return out


ride = lambda S, k, T: tuple(a + b for a, b in zip(S["at"], T))
wave = lambda t, n, late=0.0: math.sin(math.tau * (t / n) - late)

# ---------------------------------------------------------------- under the beam. As she hangs on her sheet: two legs hold, four are left to hang
HANG = dict(at=(-.12, .10, 1.13), yaw=-40, pitch=15, roll=22, look=(-6, 4), slit=1.0, hot=0, lift=(0, 0, 0), beam=1,
            N1=L((.34, -.42, .06), (.50, 0, -.85), (.7, -.3, .6), (1, 0, .3)), F1=L((.72, -.10, .29), (.15, 0, -1), (.6, 0, .8), (-1, 0, -.1)),
            N2=L((-.36, -.46, .50), (.45, 0, -.9), (-.6, -.3, .1), (.8, 0, .4)), N3=L((-.84, -.1, .66), (.25, 0, -1), (-.3, 0, 1), (1, 0, .2)),
            F2=L((.56, -.06, 2.0), (.12, 0, 1), (.5, -.1, -.6), (-.5, 1, 0)), F3=L((-.44, -.06, 2.0), (.08, 0, 1), (-.5, 0, -.2), (.5, 1, 0)))


def hang(t, n=120):
    """She breathes, her hooks feel the air, and the eye does not stay where it is."""
    S = st(HANG, dx=.030 * wave(t, n, .4), dz=.020 * wave(t, n / 2) - .004, yaw=-40 + 4.5 * wave(t, n, .4), roll=22 + 2.6 * wave(t, n, 1.2), pitch=15 + 2.2 * wave(t, n / 2, .7))
    for k in ("N1", "F1", "N2", "N3"):                      # they hang on the body
        S[k]["T"] = tuple(a + (b - c) for a, b, c in zip(HANG[k]["T"], S["at"], HANG["at"]))
    x, y, z = S["N1"]["T"]
    S["N1"]["T"] = (x + .045 * wave(t, n, 1.0), y, z + .018 + .018 * wave(t, n, 2))
    x, y, z = S["F1"]["T"]
    S["F1"]["T"] = (x - .040 * wave(t, n, 1.6), y, z + .03 * wave(t, n, .5))
    x, y, z = S["N2"]["T"]
    q = max(0, 1 - abs(t - 74) / 5) + .7 * max(0, 1 - abs(t - 84) / 4)              # twice it taps against nothing
    S["N2"]["T"] = (x + .02 * wave(t, n, 2.2) + .06 * q, y, z + .10 * q)
    u = min(max((t - 26) / 4, 0), 1) - min(max((t - 58) / 4, 0), 1)                # it looks aside, and back
    S["look"] = (-6 - 21 * u, 4 + 7 * u - 3 * wave(t, n, 1))
    S["slit"] = .14 if 94 <= t < 98 else 1 - .25 * u
    return S


H = Clip("hang", 120, hang, 5, loop=True, loose=("N1", "F1", "N2", "N3"), swing=(.05, .16), rattle=0)

# ---------------------------------------------------------------- creeping: four legs walk under the beam, two hang down and feel ahead
SPEED = .045                    # cells a tick
ROUND = 24                      # ticks of one round
STANDS = .70                    # the share of it a claw holds
CREEP = st(HANG, yaw=-36, pitch=17, roll=18, look=(-2, -10), at=(-.02, .10, 1.15),
           N1=L((.40, -.40, .10), (.35, 0, -.95), (.7, -.3, .6), (1, 0, .3)), F1=L((.80, -.06, .34), (.25, 0, -1), (.6, 0, .8), (-1, 0, -.1)),
           F2=L((.40, -.05, 1.98), (.12, 0, 1), (.8, -.1, -.1), (-.5, 1, 0)), F3=L((.06, -.05, 1.98), (.05, 0, 1), (.5, -.2, .2), (-.5, 1, 0)),
           N2=L((-.27, -.10, 1.95), (.0, .10, 1), (-.6, -.7, .1), (.4, 1, 0)), N3=L((-.60, -.08, 1.95), (-.10, .10, 1), (-.8, -.4, .1), (.5, 1, 0)))
# two and two, with a wait between them
WHEN = dict(N3=.00, N2=.21, F3=.50, F2=.71)


def walked(t, k, home, way=1.0, n=ROUND):
    """Where a claw is in its round. It holds the beam while the body passes under it; then it lets go, reaches far ahead, and stabs."""
    long = SPEED * n * STANDS
    u = ((t / n) - WHEN[k]) % 1.0
    x, y, z = home["T"]
    q = copy.deepcopy(home)
    lean = home["d"][0]
    if u < STANDS:
        s = u / STANDS
        x += long * (.5 - s) * way
        z -= .035 * max(0, 1 - u * n / 1.6) * 0
        q["d"] = (lean + (.42 - .84 * s) * way, *home["d"][1:])
    else:
        v = (u - STANDS) / (1 - STANDS)
        go = v ** 1.5 * (2.5 - 1.5 * v)                     # slow to let go, quick to reach
        x += long * (go - .5) * way + .06 * math.sin(math.pi * v) * way
        h = math.sin(math.pi * min(v * 1.08, 1)) ** .8
        z -= .20 * h
        y -= .05 * h
        q["d"] = (lean + (-.42 + .84 * go + .55 * h) * way, home["d"][1], 1 - .15 * h)
        q["b"] = mixv(home["b"], (.8 * way, -.3, .5), h * .5)
    q["T"] = (x, y, z)
    return q


def creep(t, way=1.0):
    n = ROUND
    S = st(CREEP, dx=.022 * wave(t, n / 2, 1.2), dz=.026 * wave(t, n / 2, 2.6) + .010 * wave(t, n, .5), yaw=-36 + 4.0 * wave(t, n, .3), roll=18 + 4.5 * wave(t, n, 1.5),
           pitch=17 + 2.6 * wave(t, n / 2, 2.0), look=(-2 - 3 * wave(t, n, .3), -10 - 2.0 * wave(t, n / 2, 2.0)))
    for k in HOLD:
        S[k] = walked(t, k, CREEP[k], way)
    for k in HOOKS:
        S[k]["T"] = tuple(a + (b - c) * 1.6 for a, b, c in zip(CREEP[k]["T"], S["at"], CREEP["at"]))
    x, y, z = S["F1"]["T"]
    S["F1"]["T"] = (x + .06 * wave(t, n, 1), y, z + .06 * wave(t, n, 2.2))
    x, y, z = S["N1"]["T"]
    S["N1"]["T"] = (x - .06 * wave(t, n, 1.3), y, z + .04 * wave(t, n, 3.6))
    return S


W = Clip("creep", ROUND, creep, 1, loop=True, loose=HOOKS, swing=(.075, .17), rattle=.5, events={k: round(((1 + WHEN[k]) % 1) * ROUND) for k in HOLD})

# ---------------------------------------------------------------- she notices: the eye snaps down, she sags, and the two legs that hung there find the beam
C0 = W[0]
AWAKE = st(HANG, dz=-.035, look=(4, -26), slit=1.3)
Clip("notice", 24, Track((0, H[0]), (3, st(HANG, dz=.015, look=(4, -22), slit=1.45), "snap"), (10, AWAKE), (18, st(C0, dz=-.02, dx=-.03)), (24, C0),
                         steps=[("N3", 5, 11, C0["N3"], (-.10, -.05, -.05), "fall"), ("N2", 10, 16, C0["N2"], (-.10, -.15, -.05), "fall"), ("F3", 15, 20, C0["F3"], (.05, 0, -.18), "fall"), ("F2", 18, 23, C0["F2"], (0, 0, -.14), "fall")]),
     [2, 1, 2, 2, 2, 2, 1, 2, 2, 1, 2, 2, 1, 2], loose=HOOKS, swing=(.09, .22), rattle=.6)

# ---------------------------------------------------------------- she turns under the beam, her eye first, and comes round past the viewer
C1 = flipped(C0)
turned = lambda u, **k: mix(C0, C1, u, **k)
Clip("turnup", 22, Track((0, C0), (4, st(turned(-.05), look=(-26, -10), dz=-.02)), (13, st(turned(.72), look=(-14, -12), dz=-.045), "soft"), (18, st(turned(1.05), look=(3, -10), dz=.02), "land"), (22, C1),
                         steps=[("F2", 3, 8, C1["F2"], (.10, -.05, -.22), "fall"), ("N3", 6, 11, C1["N3"], (0, -.10, -.22), "fall"), ("N2", 9, 14, C1["N2"], (0, .05, -.22), "fall"), ("F3", 12, 18, C1["F3"], (0, -.10, -.24), "fall"),
                                ("F1", 4, 15, C1["F1"], (0, -.25, .06), "soft"), ("N1", 5, 17, C1["N1"], (0, .10, .10), "soft")]),
     [2] * 11, loose=HOOKS, swing=(.10, .20), rattle=.5)

# ---------------------------------------------------------------- the tell: she stops over her, digs in with all four, draws herself up, and the hooks spring open
wide = lambda k, x, lean, z=0.0: dict(C0[k], T=(x, C0[k]["T"][1], C0[k]["T"][2] + .03 + z), d=(lean, *C0[k]["d"][1:]))
DIG = {k: wide(k, *v) for k, v in dict(F2=(.56, .42), N3=(-.74, -.40), N2=(-.34, -.18), F3=(.16, .22)).items()}
SHUT = dict(N1=L((.30, -.42, .46), (.30, 0, -.9), (-.7, -.3, .3), (1, 0, .3)), F1=L((.62, -.10, .56), (-.15, 0, -1), (1, 0, .4), (-1, 0, .1)))
OPEN = dict(N1=L((-.10, -.44, .20), (-.30, 0, -1), (-1, -.3, .5), (1, 0, -.35)), F1=L((.86, -.10, .30), (.36, 0, -1), (1, 0, .6), (-1, 0, -.35)))
FULL = dict(N1=L((-.19, -.44, .26), (-.52, 0, -1), (-1, -.3, .6), (1, 0, -.6)), F1=L((.95, -.10, .37), (.62, 0, -1), (1, 0, .8), (-1, 0, -.6)))
GRIP = st(C0, at=(.02, .10, 1.235), yaw=-30, pitch=30, roll=12, look=(-20, -14), **DIG)
TENSE = st(GRIP, at=(.0, .10, 1.325), pitch=34, look=(-40, -14), slit=1.5, hot=1, **FULL)


def scrape(t):
    S = _scrape(t)
    if 11 <= t < 28:                                        # the claws grind towards her in small jerks, and all of her trembles
        k = (t - 11) // 4 + min(((t - 11) % 4) / 1.5, 1)
        for q, way in (("F2", -1), ("F3", -.6), ("N2", .6), ("N3", 1)):
            x, y, z = S[q]["T"]
            S[q]["T"] = (x + way * .024 * k, y, z)
        S = st(S, dx=.007 * (-1) ** (t // 2) * (t - 8) / 20, dz=.006 * (-1) ** ((t + 1) // 2) * (t - 8) / 20)
    elif t >= 28:
        for q, way in (("F2", -1), ("F3", -.6), ("N2", .6), ("N3", 1)):
            x, y, z = S[q]["T"]
            S[q]["T"] = (x + way * .10, y, z)
    return S


_scrape = Track((0, C0), (4, st(C0, dx=.10, dz=-.045, yaw=-30, pitch=22, look=(-10, -18), slit=1.2), "land"), (9, st(GRIP, dz=.02, **SHUT), "soft"), (11, st(GRIP, dz=-.015, hot=1, slit=1.5, look=(-40, -14), **SHUT), "soft"),
                (14, st(GRIP, dz=-.03, hot=1, slit=1.6, look=(-40, -14), **OPEN), "snap"), (27, TENSE, "soft"), (30, st(TENSE, dz=.045, pitch=37, **OPEN), "fall"),
                steps=[("F2", 1, 5, DIG["F2"], (.04, 0, -.22), "whip"), ("N3", 3, 7, DIG["N3"], (-.04, 0, -.20), "whip"), ("N2", 5, 9, DIG["N2"], (0, -.05, -.20), "whip"), ("F3", 7, 11, DIG["F3"], (0, 0, -.22), "whip")])
G = Clip("scrape", 30, scrape, [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 2, 2, 2, 2, 2, 2, 2, 2], loose=HOOKS, swing=(.42, .62), rattle=.6)

# ---------------------------------------------------------------- the drop: every claw lets go at once, the legs are drawn up, and then she only falls
FOLD = dict(at=(.0, .0, .78), yaw=-36, pitch=24, roll=13, look=(-40, -10), slit=1.4, hot=1, lift=(7, 11, 15), beam=0)
for k, T, d, b, c in (("N1", (.46, -.34, -.36), (.10, 0, -1), (.6, -.8, 1), (-1, 0, 0)), ("N2", (-.12, -.56, -.30), (.2, .1, -1), (-.1, -1, 1.2), (1, 0, 0)), ("N3", (-.60, -.36, -.24), (.25, 0, -1), (-.8, -.4, 1), (1, 0, 0)),
                      ("F1", (.62, .30, -.36), (.0, 0, -1), (.8, .5, 1), (-1, 0, 0)), ("F2", (.16, .50, -.26), (0, -.1, -1), (.2, 1, 1.2), (-1, 0, 0)), ("F3", (-.42, .44, -.22), (.2, 0, -1), (-.6, .8, 1), (1, 0, 0))):
    tuck(FOLD, k, T, d, b, c)
LETGO = st(G[-1], at=(.0, .08, 1.16), pitch=30, beam=0, **{k: dict(T=(G[-1][k]["T"][0] * .92, G[-1][k]["T"][1], z)) for k, z in dict(F2=1.80, F3=1.76, N2=1.72, N3=1.74).items()},
           N1=L((.10, -.44, .20), (-.05, 0, -1), (-1, -.3, .5), (1, 0, 0)), F1=L((.74, -.10, .26), (.05, 0, -1), (1, 0, .6), (-1, 0, 0)))
D_ = Clip("drop", 30, Track((0, LETGO), (4, st(mix(LETGO, FOLD, .8, legs=.75), dz=.02), "soft"), (6, st(FOLD, dz=-.03)), (9, FOLD), (30, FOLD)), [1, 1, 1, 1, 1, 1, 2, 2, 20], rattle=.35)

# ---------------------------------------------------------------- on the floor. How she stands there, and how she lies there
foot = lambda x, y, z, lean, b, c=1: L((x, y, z), (lean, 0, -1), b, (c, 0, 0))
STAND = dict(at=(-.02, 0, .50), yaw=-38, pitch=8, roll=15, look=(-4, 2), slit=1.0, hot=0, lift=(0, 0, 0), beam=0,
             N1=foot(.10, -.62, 0, .10, (.1, -.6, 1)), F1=foot(.88, .10, .05, .25, (.6, .2, 1), -1), N2=foot(-.46, -.62, 0, -.15, (-.3, -.5, 1)), F2=foot(.46, .50, .07, .10, (.2, .4, 1), -1),
             N3=foot(-.94, -.30, 0, -.30, (-.6, 0, 1)), F3=foot(-.56, .40, .07, -.20, (-.4, .3, 1)))
SPLAY = dict(N1=foot(.14, -.72, 0, .35, (.1, -.6, 1)), F1=foot(1.04, .10, .05, .60, (.5, .2, 1), 1), N2=foot(-.62, -.66, 0, -.50, (-.4, -.4, 1), -1), F2=foot(.62, .52, .07, .40, (.3, .4, 1)),
             N3=foot(-1.10, -.30, 0, -.62, (-.6, 0, 1), -1), F3=foot(-.72, .40, .07, -.55, (-.4, .3, 1), -1))
TOUCH = st(FOLD, at=(0, 0, .66), pitch=16, **{k: dict(SPLAY[k], T=(SPLAY[k]["T"][0] * .84, SPLAY[k]["T"][1], SPLAY[k]["T"][2])) for k in ALL})
SLAM = st(FOLD, at=(0, 0, .255), pitch=3, roll=11, look=(-2, 8), hot=0, slit=1.0, **{k: dict(SPLAY[k], T=(SPLAY[k]["T"][0] * 1.04, SPLAY[k]["T"][1], SPLAY[k]["T"][2])) for k in ALL})
LYING = st(SLAM, at=(-.02, 0, .275), pitch=-15, yaw=-42, roll=16, look=(-6, 16), slit=.7, **SPLAY)
Clip("land", 4, Track((0, TOUCH), (1, st(SLAM, dz=.10), "lin"), (2, SLAM, "lin"), (4, st(SLAM, dz=-.012))), 1, floor=True, rattle=0)


def lie(t):
    S = _lie(t)
    q = max(0, 1 - t / 18)
    S = st(S, dx=.016 * q * (-1) ** t, dz=.006 * q * (-1) ** ((t + 1) // 2))
    if t < 26:
        S["slit"] = (.2, .7, .35, .6)[(t // 3) % 4]
    for k, a, n, h in (("N1", 19, 9, .10), ("F1", 25, 8, .09), ("N3", 22, 6, .06)):              # they try to come free, and fall back
        if a <= t < a + n:
            u = math.sin(math.pi * ((t - a) / n) ** 1.6)
            x, y, z = S[k]["T"]
            S[k]["T"] = (x - math.copysign(.05, x) * u, y, z + h * u)
    return S


low = st(STAND, at=(-.02, 0, .40))
_lie = Track((0, st(SLAM, dz=-.012, lift=(9, 13, 16))), (3, st(SLAM, dz=.105, pitch=-4, lift=(3, 5, 7)), "land"), (7, st(LYING, dz=-.015, pitch=0), "fall"), (10, st(LYING, dz=.035)), (14, LYING), (24, st(LYING, dz=-.012, look=(-24, 26))),
             (32, st(LYING, dz=.02, look=(10, 20), roll=13)), (40, mix(LYING, low, .75, legs=0)), (48, low),
             steps=[("N2", 33, 38, STAND["N2"], (0, 0, .14)), ("F3", 35, 40, STAND["F3"], (0, 0, .14)), ("N3", 37, 42, STAND["N3"], (0, 0, .16)), ("F2", 38, 42, STAND["F2"], (0, 0, .14)), ("N1", 40, 45, STAND["N1"], (0, 0, .16)), ("F1", 42, 47, STAND["F1"], (0, 0, .16))])
Y = Clip("lie", 48, lie, [1, 1, 1, 1, 1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3, 3, 3, 2, 2, 2, 2, 2, 2, 2], floor=True, rattle=.8)

# ---------------------------------------------------------------- standing on the floor
Clip("idle", 72, lambda t: st(STAND, dz=.016 * wave(t, 72) - .004, roll=15 + 1.5 * wave(t, 72, 1), yaw=-38 + 2 * wave(t, 72, 2), look=(-4 - 14 * (22 <= t < 46), 2 + 4 * (22 <= t < 46)), slit=.15 if 54 <= t < 60 else 1.0), 6, loop=True, floor=True, rattle=0)

# ---------------------------------------------------------------- the scuttle: three and three, so fast that one sees only a wave
RUNS, BEAT, HALF = .085, 12, .54
SET = dict(N3=.00, F2=.05, N1=.10, F3=.50, N2=.55, F1=.60)
LOW = st(STAND, at=(.0, 0, .415), pitch=11, roll=13, slit=1.1, N1=dict(T=(.12, -.60, 0)), F1=dict(T=(.80, .10, .05)), N3=dict(T=(-.86, -.30, 0)), F3=dict(T=(-.52, .40, .07)))


def stride(t, k, home):
    long = RUNS * BEAT * HALF
    u = (t / BEAT - SET[k]) % 1
    x, y, z = home["T"]
    lean = home["d"][0]
    if u < HALF:
        s = u / HALF
        return dict(home, T=(x + long * (.5 - s), y, z), d=(lean + .3 - .6 * s, 0, -1))
    v = (u - HALF) / (1 - HALF)
    go = v * v * (3 - 2 * v)
    h = math.sin(math.pi * v ** .85)
    return dict(home, T=(x + long * (go - .5), y, z + .19 * h), d=(lean - .3 + .6 * go + .5 * h * (1 - v), 0, -1))


def scuttle(t):
    S = st(LOW, dz=.018 * wave(t, BEAT / 2, 1), dx=.012 * wave(t, BEAT / 2), yaw=-38 + 4 * wave(t, BEAT), roll=13 + 3.5 * wave(t, BEAT, 1.2), pitch=11 + 2 * wave(t, BEAT / 2, 2))
    for k in ALL:
        S[k] = stride(t, k, LOW[k])
    return S


K = Clip("walk", BEAT, scuttle, 1, loop=True, floor=True, rattle=.5, events={k: round((v % 1) * BEAT) for k, v in SET.items()})

# ---------------------------------------------------------------- round on the spot
S1 = flipped(STAND)
goes = lambda u, **k: mix(STAND, S1, u, **k)
Clip("turn", 12, Track((0, STAND), (2, st(goes(.02), dz=-.05, look=(-30, 4))), (8, st(goes(.80), dz=-.075, look=(-12, 4)), "soft"), (10, st(goes(1.03), dz=-.02), "land"), (12, S1),
                       steps=[(k, a, a + 5, S1[k], (0, y, .15), "soft") for k, a, y in (("F1", 1, -.2), ("N2", 2, 0), ("F3", 1, .1), ("N1", 5, .1), ("F2", 5, .1), ("N3", 3, -.1))]), [1] * 2 + [1] * 8 + [2], floor=True, rattle=.5)

# ---------------------------------------------------------------- up again: she coils, throws herself at the beam with all six, and two legs catch it
COIL = st(STAND, at=(-.04, 0, .285), pitch=-22, roll=13, look=(0, 30), slit=1.3)
SHOOT = st(COIL, at=(.02, 0, .84), pitch=-34, roll=16, look=(2, 34), N1=foot(.18, -.55, -.10, .05, (.6, -.3, .3)), F1=L((.84, -.05, 1.05), (.5, 0, 1), (1, 0, -.4), (-1, 0, .2)), N2=foot(-.42, -.55, -.12, -.05, (-.4, -.5, .4)), N3=foot(-.84, -.30, -.12, -.12, (-.6, 0, .4)),
           F3=foot(-.42, .40, -.05, -.05, (-.4, .3, .4)), F2=L((.52, .10, 1.30), (.3, 0, 1), (1, 0, -.3), (-.6, .4, 0)))
REACH = st(SHOOT, at=(-.10, .08, 1.10), pitch=-20, yaw=-40, roll=20, look=(0, 20), F2=L((.52, -.04, 1.84), (.18, 0, 1), (.6, -.1, -.4), (-.5, 1, 0)), F3=L((-.36, -.04, 1.76), (.0, 0, 1), (-.5, 0, .1), (.5, 1, 0)),
           N1=L((.16, -.42, .10), (-.12, 0, -1), (.7, -.3, .5), (1, 0, .2)), F1=L((.70, -.08, .46), (.30, 0, -1), (.8, 0, .6), (-1, 0, 0)), N2=L((-.50, -.46, .34), (-.25, 0, -1), (-.6, -.4, .2), (.8, 0, .2)), N3=L((-.86, -.12, .40), (-.30, 0, -1), (-.5, 0, .8), (1, 0, 0)))
Clip("leap", 24, Track((0, low), (5, COIL, "soft"), (8, st(COIL, dz=-.02), "soft"), (10, SHOOT, "snap"), (17, REACH, "soft"), (24, st(REACH, dz=-.01, F2=dict(T=(.54, -.05, 1.93)), F3=dict(T=(-.42, -.05, 1.90))), "fall")), [2, 2, 2, 2, 1, 1, 1, 1, 2, 2, 2, 3, 3], rattle=.4)
GRAB = st(REACH, beam=1, at=(-.10, .10, 1.13), F2=HANG["F2"], F3=HANG["F3"])
Clip("catch", 26, Track((0, GRAB), (4, st(HANG, dx=.05, dz=.115, pitch=2, look=(-2, 14)), "land"), (10, st(HANG, dx=.03, dz=-.085, pitch=22, look=(0, -12)), "soft"), (16, st(HANG, dx=-.035, dz=.03, pitch=11)), (21, st(HANG, dx=.012, dz=-.012)), (26, H[0])),
     [1, 1, 1, 1, 2, 2, 2, 2, 2, 2, 2, 2, 3, 3], loose=("N1", "F1", "N2", "N3"), swing=(.10, .14), rattle=.7)

# ---------------------------------------------------------------- brought down before she falls by herself: every leg flies off, and she goes over on to her back
def spread(S, far=1.0, up=0.0, own=()):
    for k, T, d, b, c in (("N1", (.55, -.75, -.10), (.4, -1, .1), (.2, 0, 1), (0, 0, -1)), ("N2", (-.24, -.95, -.02), (-.1, -1, .2), (0, 0, 1), (0, 0, -1)), ("N3", (-.95, -.55, .02), (-1, -.5, .1), (0, 0, 1), (0, 0, -1)),
                          ("F1", (.80, .62, -.10), (.7, .8, .1), (.2, 0, 1), (0, 0, -1)), ("F2", (.22, .98, -.02), (.1, 1, .2), (0, 0, 1), (0, 0, -1)), ("F3", (-.80, .75, .02), (-.8, .8, .1), (0, 0, 1), (0, 0, -1))):
        r = widow.LEGS[k][0]
        T = tuple(q + (p - q) * far for p, q in zip(T, r))
        tuck(S, k, (T[0], T[1], T[2] + up), d, b, c)
    return S


def curled(S, a=0.0, much=1.0, much_own=None):
    """On her back: every claw stands up out of the belly and curls inwards. a: where they are in their kicking."""
    for i, (k, (x, y, z)) in enumerate(dict(N1=(.44, -.46, -.62), N2=(-.16, -.62, -.56), N3=(-.66, -.40, -.52), F1=(.58, .34, -.62), F2=(.14, .52, -.58), F3=(-.44, .46, -.52)).items()):
        p = a - i * 1.9
        s, c, w = math.sin(p) * much, math.cos(p) * much, -1 if k[0] == "N" else 1
        out = Vector((x * .9, y, 0)).normalized()
        T = Vector((x, y, z)) + out * .13 * s + Vector((.07 * c, 0, .09 * c))
        d = Vector((0, 0, -1)) - out * (.35 - .45 * s)
        tuck(S, k, T, d, out - Vector((0, 0, .25)), -out)
    return S


HIT = spread(st(C0, dx=-.05, dz=.03, roll=30, pitch=6, look=(8, 26), slit=1.6, hot=1, beam=0), .92, .05)
OVER = spread(st(HIT, at=(-.06, 0, .82), roll=104, pitch=0, yaw=-42, look=(6, 20), hot=0, slit=.8), .80, .25)
BACK = curled(st(OVER, at=(0, 0, .300), roll=162, pitch=-5, yaw=-38, look=(-4, 10), slit=.45))
TRAIL = curled(st(BACK, at=(-.02, 0, .55), roll=158, pitch=4), .6, .7)
Clip("fall", 24, Track((0, HIT), (2, st(HIT, dz=-.06, roll=44), "land"), (7, OVER, "soft"), (12, TRAIL, "land"), (24, TRAIL)), [1, 1, 1, 1, 1, 1, 1, 2, 2, 13], rattle=.5)
FLAT = spread(st(BACK, at=(0, 0, .272), roll=166, pitch=-2), .88, -.06)
Clip("stagger", 18, Track((0, st(mix(TRAIL, FLAT, .8), at=(0, 0, .30))), (2, FLAT, "land"), (6, st(mix(FLAT, curled(st(BACK, roll=150, dz=.10)), .6), dz=.03), "land"), (10, curled(st(BACK, dz=-.02, roll=168), .3, .9), "fall"), (13, curled(st(BACK, dz=.02, roll=160), .2, .6)), (18, curled(st(BACK), 0, 1))),
     [1, 1, 1, 1, 2, 2, 2, 2, 2, 2, 2], rattle=.4)


def kicks(t, n=40):
    S = st(BACK, roll=162 + 6 * wave(t, n, .5), yaw=-38 + 3 * wave(t, n, 2), pitch=-5 + 3 * wave(t, n, 1), dz=.010 * wave(t, n / 2), dx=.02 * wave(t, n, .5), slit=(.12, .5, .3, .6, .2)[(t // 4) % 5], look=(-4 + 14 * wave(t, n, 1), 10 + 8 * wave(t, n, 2.5)))
    return curled(S, math.tau * t / n * 1.0, .75 + .25 * abs(wave(t, n)))


Q = Clip("stunned", 40, kicks, 2, loop=True, rattle=0)
BALL = curled(st(BACK, dz=-.015, roll=176, pitch=-8), 0, .0)
FLIP = st(STAND, at=(-.02, 0, .60), roll=66, pitch=4, yaw=-40, look=(0, 0), slit=.9)
spread(FLIP, .80, -.22)
Clip("rise", 28, Track((0, Q[0]), (6, BALL, "soft"), (9, st(BALL, dz=.05, roll=150), "fall"), (13, FLIP, "lin"), (16, st(STAND, dz=-.02, roll=22), "land"), (19, st(STAND, dz=-.17, pitch=3, roll=12), "land"), (24, st(STAND, dz=.02), "soft"), (28, STAND)), [2, 2, 2, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 2, 2, 2, 3, 3], floor=True, rattle=.7)

# ---------------------------------------------------------------- struck while she stands, and while she lies there
KICK = st(STAND, dx=-.10, dz=.05, pitch=-14, roll=22, yaw=-46, look=(10, 24), slit=.3, N1=dict(T=(.06, -.60, .10), d=(.45, 0, -1)), F1=dict(T=(.80, .10, .22), d=(.6, 0, -1)))
Clip("hurt", 14, Track((0, KICK), (2, st(KICK, dx=-.02, pitch=-17), "land"), (6, st(STAND, dx=-.07, dz=-.10, pitch=2)), (10, st(STAND, dz=.015)), (14, STAND)), [1, 1, 2, 2, 2, 3, 3], floor=True, rattle=.9)
Clip("hurt2", 12, Track((0, st(LYING, dz=-.03, dx=-.03, pitch=4, look=(10, 30), slit=1.5, lift=(12, 15, 18), N1=dict(T=(.18, -.72, .10)), F1=dict(T=(1.02, .10, .16)))), (3, st(LYING, dz=.05, pitch=-10, lift=(4, 6, 8)), "land"), (7, st(LYING, dz=-.02, pitch=-4)), (12, LYING)), [1, 1, 2, 2, 3, 3], floor=True, rattle=.8)

# ---------------------------------------------------------------- not a motion: every part by itself, for the pieces she bursts into (art/chunks/widow.json)
LAID = st(STAND, at=(0, 0, 1.0), yaw=-12, pitch=0, roll=34, look=(-30, 0), slit=.3)
for k in ALL:                                               # the legs lie half bent, flat to the viewer
    h, w = widow.body(LAID) @ widow.LEGS[k][0], -1 if k[1] == "3" else 1
    LAID[k] = L((h.x + .56 * w, h.y - .05, h.z - .52), (.25 * w, 0, -1), (.5 * w, 0, 1), (-w, 0, 0))
PARTS = [dict(copy.deepcopy(LAID), only=k) for k in ("hull", "eye", "shell0", "shell1", "shell2") + ALL]
PARTS[0]["only"] = "body"
CLIPS["parts"] = dict(n=len(PARTS), dur=[1] * len(PARTS), loop=False, f=lambda i: PARTS[i])
# for art/clips.py: Clip("parts")
