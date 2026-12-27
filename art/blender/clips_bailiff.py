"""The clips of the Gate Bailiff. Every one is a motion in time, not a row of poses: tracks of keys for what he wants to do, tick by tick, and springs for all
that only hangs on him: the cuffs of the shoulders, the plates before him and over the hips, the shield over his head. They hear of every step and every blow a
little later than the body, go past the mark and come back. A drawing is one moment of it.
All numbers are cells in the picture, ticks (60 a second) and degrees; the words are those of bailiff.REST."""
import math

S, C, TAU = math.sin, math.cos, math.tau
D = math.radians
LONG = 1.95                                             # from the upper edge of a shield to its lower one


def foot_at(t, x, z, turn, **k):
    """A shield whose lower edge stands at x, z, turned in the picture by so much. t: 'n' over him, 'f' before him"""
    return {t + "x": round(x + LONG * S(D(turn)), 4), t + "z": round(z + LONG * C(D(turn)), 4), t + "rot": turn, **{t + a: v for a, v in k.items()}}


# he stands: one shield before him on the floor, the other one over his head
GUARD = dict(hx=.14, hy=0, hz=1.19, hyaw=55, hpitch=2, hroll=0, syaw=0, spitch=4, sroll=0,
             nfx=-.66, nfy=-.32, nfz=0, nfa=0, nfw=64, ffx=.50, ffy=.28, ffz=0, ffa=0, ffw=46, nk=0, fk=0,
             nx=.88, ny=-.56, nz=2.90, nrot=83, nyaw=150, ntilt=0, nel=205, nely=-1.6,
             fx=1.17, fy=-.66, fz=1.95, frot=0, fyaw=60, ftilt=0, fel=-70, fely=.6,
             padn=0, padf=0, padnx=0, padfx=0, aprA=0, aprB=0, skn=0, skf=0, nlong=1, eye="open", lamp="lamp", sx=1, sz=1, slant=0, x=0, z=0)


def mirror(p):
    """The same pose seen in a mirror: left and right change places, and so do his two sides."""
    q = dict(p)
    for k, v in p.items():
        if k in ("hx", "x", "hroll", "syaw", "sroll", "slant"):
            q[k] = -v
        elif k == "hyaw":
            q[k] = 180 - v
        elif k[0] in "nf" and k[1:] in ("x", "y", "z", "rot", "yaw", "tilt", "el", "ely", "fx", "fy", "fz", "fa", "fw", "k", "long"):
            o, w = ("f" if k[0] == "n" else "n") + k[1:], k[1:]
            if o in q or o in p:
                q[o] = -v if w in ("x", "rot", "fx") else 180 - v if w in ("yaw", "el", "fw") else v
        elif k in ("padn", "padf", "padnx", "padfx", "skn", "skf"):
            q[k.replace("padn", "padF").replace("padf", "padN").replace("skn", "skF").replace("skf", "skN").lower()] = v
    return q


# ------------------------------------------------------------------ tracks
def ease(u, how):
    """soft: at both ends. fall: gets quicker and quicker. land: arrives slowly. flat: even. A number behind it: how much of that."""
    kind, _, n = how.partition(" ")
    n = float(n or 2)
    u = min(max(u, 0.0), 1.0)
    if kind == "fall":
        return u ** n
    if kind == "land":
        return 1 - (1 - u) ** n
    if kind == "flat":
        return u
    a = u ** n
    return a / (a + (1 - u) ** n)


class Track:
    """keys: [(tick, {word: value}, how it gets there)]. A word goes from one key that names it to the next one that does."""

    def __init__(self, base, keys):
        self.base, self.at = base, {}
        for t, words, *how in keys:
            for k, v in words.items():
                self.at.setdefault(k, []).append((t, v, how[0] if how else "soft"))
        for q in self.at.values():
            q.sort(key=lambda key: key[0])

    def __call__(self, t, late=None):
        p = dict(self.base)
        for k, q in self.at.items():
            s = t - (late(k) if late else 0)
            if isinstance(q[0][1], str):
                p[k] = next((v for a, v, _ in reversed(q) if t >= a), self.base[k])
                continue
            if s <= q[0][0]:
                a = self.base.get(k, q[0][1])
                p[k] = a + (q[0][1] - a) * ease(s / q[0][0], q[0][2]) if q[0][0] > 0 else q[0][1]
                continue
            for (a, v, _), (b, w, how) in zip(q, q[1:]):
                if s <= b:
                    p[k] = v + (w - v) * ease((s - a) / (b - a), how)
                    break
            else:
                p[k] = q[-1][1]
        return p


def round_(keys, u):
    """A smooth curve that closes: keys [(0 to 1, value)]"""
    u %= 1.0
    n = len(keys)
    i = max(j for j in range(n) if keys[j][0] <= u + 1e-9) if u >= keys[0][0] else n - 1
    at = lambda j: (keys[j % n][0] + (j // n), keys[j % n][1])
    (t0, a), (t1, b), (t2, c), (t3, d) = at(i - 1), at(i), at(i + 1), at(i + 2)
    if u < keys[0][0]:
        u += 1
    m1, m2 = (c - a) / (t2 - t0), (d - b) / (t3 - t1)
    h = t2 - t1
    s = (u - t1) / h
    return b * (2 * s ** 3 - 3 * s * s + 1) + m1 * h * (s ** 3 - 2 * s * s + s) + c * (3 * s * s - 2 * s ** 3) + m2 * h * (s ** 3 - s * s)


# ------------------------------------------------------------------ what hangs on him
# word: (swings a second, how soon it rests, answer to the body's rise and fall, to its going, to a blow from below)
LOOSE = dict(padn=(4.6, .24, 620, 60, 2.6), padf=(4.2, .24, 560, -60, -2.3), padnx=(3.6, .28, 0, 420, .9), padfx=(3.8, .28, 0, 380, -.8), aprA=(2.5, .20, 60, -520, -1.1), aprB=(3.4, .18, 120, -760, 1.9),
             skn=(3.7, .22, -300, 120, 1.7), skf=(3.4, .22, -280, 100, 1.5), nz=(3.0, .34, -1.5, 0, -.016), nrot=(2.7, .30, 260, -160, .75))
LIMIT = dict(padn=17, padf=17, padnx=12, padfx=12, aprA=20, aprB=26, skn=16, skf=16, nz=.14, nrot=11)


class Clip(dict):
    """holds: how many ticks every drawing stays. wants(t): the pose he wants at tick t. knocks: [(tick, how hard)], when the floor or a blade answers.
    loose: how much of the springs the shield over him feels (0 while it is swung). skip: ticks that are over at the first drawing."""

    def __init__(self, name, holds, wants, loop=False, knocks=(), loose=1.0, skip=0, events=None):
        super().__init__(n=len(holds), dur=list(holds), loop=loop, f=self.drawing, events=events or {})
        self.name, self.holds, self.wants, self.knocks, self.loose, self.skip, self.shots = name, holds, wants, knocks, loose, skip, None

    def drawing(self, i):
        if self.shots is None:
            self.run()
        return self.shots[i]

    def run(self):
        total = sum(self.holds)
        marks, at = [], self.skip
        for h in self.holds:
            marks.append(at)
            at += h
        want = (lambda t: self.wants(t % total)) if self["loop"] else (lambda t: self.wants(max(t, 0.0)))

        def trunk(t):                                       # the middle of his chest
            p = want(t)
            a = D(p["spitch"] + p["hpitch"])
            return p["hx"] + p["x"] + .8 * S(a) * C(D(p["hyaw"] + p["syaw"])), p["hz"] + p["z"] + .8 * C(a)
        x, v = {k: 0.0 for k in LOOSE}, {k: 0.0 for k in LOOSE}
        first = -4 * total if self["loop"] else 0
        shots, sub = {}, 4
        for n in range((self.skip + total - first) * sub + 1):
            t = first + n / sub
            if n % sub == 0:
                if round(t) in marks:
                    p = want(t)
                    q = p.get("loose", 1.0) * self.loose
                    for k in LOOSE:
                        p[k] = p[k] + x[k] * (q if k in ("nz", "nrot") else 1.0)
                    p.pop("loose", None)
                    shots[round(t)] = p
                for at, hard in self.knocks:
                    if round(t) == at or (self["loop"] and round(t) % total == at % total):
                        for k, w in LOOSE.items():
                            v[k] += w[4] * hard
                a, b, c = trunk(t - 1), trunk(t), trunk(t + 1)
                ax, az = (max(-.03, min(.03, a[i] - 2 * b[i] + c[i])) for i in (0, 1))
            for k, (hz, own, up, along, _) in LOOSE.items():
                w = TAU * hz / 60
                f = -w * w * x[k] - 2 * own * w * v[k] + (up * az + along * ax) * (.10 if k != "nz" else 1.0) * (w * w * 6 if k != "nz" else .5)
                v[k] += f / sub
                x[k] += v[k] / sub
                if abs(x[k]) > LIMIT[k]:
                    x[k] = math.copysign(LIMIT[k], x[k])
                    v[k] *= -.3
        self.shots = [shots[m] for m in marks]


# ------------------------------------------------------------------ the walk: each step is a decision
WALK = 72                                               # ticks for two steps
PACE = .022                                             # cells a tick: what `stride` has to be in the game
STEP = WALK * PACE / 2
STAND = .63                                             # the share of the time a foot stands


FALL = [(0, .006), (.09, -.058), (.18, -.074), (.40, -.022), (.64, .038), (.83, .050), (.94, .036)]      # how high the hips are within one step
FIRST = 42                                              # the clip starts here: his near foot is behind him, as when he stands, and about to leave the floor


def walk(t):
    u = ((t + FIRST) % WALK) / WALK
    p = dict(GUARD)
    q = (2 * u) % 1.0                                    # within one step: 0 is where the foot comes down
    side = C(TAU * u)                                    # 1: the near foot is in front
    # he holds back while the leg swings, then he lets himself fall on it; the floor stops him
    p["hz"] = 1.160 + round_(FALL, q)
    p["hx"] = .14 + round_([(0, .030), (.12, .058), (.30, .022), (.55, -.040), (.76, -.038), (.90, -.004)], q) - .035 * S(TAU * u)
    p["hyaw"] = 53 - 8 * C(TAU * (u - .02))
    p["hroll"] = 3.6 * S(TAU * (u - .03))
    p["hpitch"] = 4 + round_([(0, 1), (.16, 4.5), (.45, 0), (.75, -2.5)], q)
    p["syaw"] = 2 + 11 * C(TAU * (u - .07))
    p["sroll"] = -4.2 * S(TAU * (u - .09))
    p["spitch"] = 6 + round_([(.06, 0), (.22, 7.0), (.55, .5), (.86, -4.0)], q)
    for l, shift, c in (("n", 0.0, -.20), ("f", .5, .44)):
        s = (u - shift) % 1.0
        reach = STAND * WALK * PACE
        if s < STAND:
            x, z = c + reach / 2 - s * WALK * PACE, 0.0
            a = -9 * max(0.0, 1 - s / .035) + 24 * ease((s - .44) / (STAND - .44), "fall 2")
        else:
            w = (s - STAND) / (1 - STAND)
            x = c - reach / 2 + reach * ease(w, "soft 1.75") + .035 * S(math.pi * min(w * 1.1, 1))
            z = .21 * round_([(0, 0), (.22, .62), (.48, 1.0), (.72, .82), (.90, .30)], w) if w < .985 else 0.0
            a = 24 + (-33) * ease(w * 1.25, "soft 1.6")
        p[l + "fx"], p[l + "fz"], p[l + "fa"] = x, z, a
    p["nfw"], p["ffw"] = 60, 48
    # the shield before him: after every step he picks it up, thrusts it on and sets it down, one beat behind the foot
    up, down = .10, .50
    go = STEP * (1 - (down - up))                        # what the floor carries it back while it stands
    if up <= q < down:
        w = (q - up) / (down - up)
        fx = 1.17 - go / 2 + go * ease(w, "soft 2.0")
        lift = .115 * round_([(0, 0), (.25, .55), (.55, 1.0), (.80, .70), (.93, .22)], w)
        lean = 5.5 * S(math.pi * min(w * 1.15, 1)) - 4.5 * ease((w - .55) / .45, "soft")
    else:
        w = ((q - down) % 1.0) / (1 - (down - up))
        fx, lift = 1.17 + go / 2 - go * w, 0.0
        lean = -4.5 * max(0.0, 1 - w / .10) + 1.6 * ease((w - .6) / .4, "soft")
    p.update(foot_at("f", fx, lift, lean))
    # the one over him rides on the arm, later still
    back = lambda e: round_(FALL, q - e)
    p["nz"] = 2.875 + back(.13) * 1.15
    p["nx"] = p["hx"] + .72 - .05 * C(TAU * (u - .12))
    p["nrot"] = 83 + round_([(0, -3.4), (.20, 3.2), (.38, 4.0), (.70, -1.4)], q - .10) + 1.6 * S(TAU * (u - .1))
    p["nyaw"] = 150 + 4 * S(TAU * (u - .1))
    p["x"] = 0.0
    return p


def idle(t):
    """The pumps breathe: the chest swells, the shield over him sinks and is heaved up again. Once in a round he narrows his eye and looks along the edge."""
    u = t / 96
    b = round_([(0, 0), (.16, .55), (.34, 1.0), (.50, .80), (.70, .15), (.86, -.12)], u)
    late = round_([(0, 0), (.16, .55), (.34, 1.0), (.50, .80), (.70, .15), (.86, -.12)], u - .09)
    p = dict(GUARD)
    p.update(hz=1.175 + .030 * b, hx=.14 - .018 * b, hpitch=2 - 1.0 * b, spitch=6.5 - 5.0 * late, syaw=3.0 * S(TAU * (u - .2)), sroll=.9 * S(TAU * u), hroll=.8 * S(TAU * (u + .1)),
             nz=2.865 + .060 * late, nx=.88 - .025 * late, nrot=84.5 - 3.4 * late, padn=-3.4 * b, padf=3.0 * b, aprB=-2 * b, skn=1.8 * b, skf=1.4 * b)
    p.update(foot_at("f", 1.17, 0, .8 - 1.3 * b))
    p["eye"] = "thin" if .56 <= u < .74 else "open"
    return p


# ------------------------------------------------------------------ round he goes: the shields change places
def _turn():
    end = mirror(GUARD)
    keys = [
        # the near foot goes first, back into the picture; then the far one, towards us
        (3, dict(nfx=-.66, nfz=0, nfa=0, nfy=-.32, nfw=64)), (9, dict(nfz=.15, nfa=14, nfx=-.62, nfy=-.02, nfw=100)), (15, dict(nfx=end["nfx"], nfy=end["nfy"], nfw=end["nfw"], nfz=0, nfa=0), "fall 1.6"),
        (20, dict(ffx=.50, ffy=.28, ffz=0, ffa=0, ffw=46)), (26, dict(ffx=.60, ffy=-.06, ffz=.17, ffa=16, ffw=86)), (32, dict(ffx=end["ffx"], ffy=end["ffy"], ffz=0, ffa=0, ffw=end["ffw"]), "fall 1.6"),
        # the hips lead, the chest comes after them
        (4, dict(hz=1.13, hx=.10, hyaw=53)), (15, dict(hz=1.17, hyaw=84, hx=.02)), (18, dict(hz=1.11, hx=-.02)), (27, dict(hz=1.20, hyaw=112, hx=-.06)), (34, dict(hz=1.12, hx=-.16)), (38, dict(hyaw=126)), (41, dict(hz=end["hz"], hx=end["hx"], hyaw=end["hyaw"])),
        (5, dict(syaw=-9, spitch=8)), (16, dict(syaw=-14, spitch=2)), (28, dict(syaw=-9, spitch=6)), (36, dict(syaw=5, spitch=8)), (41, dict(syaw=0, spitch=4)),
        # the one over his head swings down on the new side and stands,
        (4, dict(nx=.80, nz=2.78, nrot=88, nyaw=150, ny=-.58)), (9, dict(ny=-.86)), (12, dict(nx=.10, nz=3.02, nrot=52, nyaw=146, ny=-.86), "soft"), (19, dict(foot_at("n", -1.20, .05, 9), nyaw=128, ny=-.70), "soft 1.5"), (22, dict(foot_at("n", -1.17, 0, -3), nyaw=122), "fall"),
        (27, dict(foot_at("n", -1.17, 0, 1), nyaw=120, ny=-.66)), (41, dict(foot_at("n", -1.17, 0, 0))),
        # and the one that stood is heaved over his head
        (16, dict(foot_at("f", 1.17, 0, 0), fyaw=60, fy=-.66)), (21, dict(foot_at("f", 1.12, .03, -8), fyaw=58, fy=-.72), "fall"), (29, dict(fx=.12, fz=3.02, frot=-52, fyaw=36, fy=-.82), "soft 1.7"), (36, dict(fx=-.92, fz=2.98, frot=-90, fyaw=29, fy=-.60), "land"),
        (41, dict(fx=end["fx"], fz=end["fz"], frot=end["frot"], fyaw=end["fyaw"], fy=end["fy"])),
        (3, dict(nel=205, nely=-1.6)), (8, dict(nel=235, nely=.6)), (15, dict(nel=240, nely=.8)), (22, dict(nel=250, nely=.6)), (44, dict(nel=end["nel"], nely=end["nely"])),
        (18, dict(fel=-70, fely=.6)), (28, dict(fel=-55, fely=.7)), (34, dict(fel=-25, fely=-1.6)), (44, dict(fel=end["fel"], fely=end["fely"])),
        (0, dict(eye="open")), (6, dict(eye="thin")), (22, dict(eye="open")),
    ]
    return Track(GUARD, keys)


turn = _turn()

# ------------------------------------------------------------------ the blow
UP = dict(hx=.04, hz=1.20, hyaw=60, hpitch=-3, syaw=20, spitch=-13, sroll=-4, nx=-.12, nz=3.16, nrot=158, nyaw=160, ny=-.62, nel=192, nely=-.95)
windup = Track(GUARD, [
    # first he goes down and takes a run: the shield sinks on his head
    (6, dict(hx=.20, hz=1.08, hpitch=6, spitch=13, syaw=-7, nx=.93, nz=2.70, nrot=88, nyaw=150, ny=-.58), "land 1.7"), (8, dict(nel=205, nely=-1.6)), (0, dict(loose=1.0)), (8, dict(loose=1.0)),
    # then the hips throw it up: upright it stands over his head, as high again as he is
    (13, dict(hx=.06, hz=1.23, hpitch=-3)), (17, dict(syaw=21, spitch=-15, sroll=-4)), (15, dict(nx=.30, nz=3.06, nrot=118, nyaw=154, nel=186, nely=-1.1), "soft 1.8"), (21, dict(nx=-.16, nz=3.20, nrot=166, nyaw=161, ny=-.62, nel=192, nely=-.95), "land 1.8"),
    (27, dict(UP)), (12, dict(loose=.25)), (30, dict(loose=.25)),
    (13, dict(fx=1.17, frot=0, fz=1.95)), (22, dict(foot_at("f", 1.17, 0, -2.5))),
    # there he hangs and coils
    (35, dict(hx=.00, hz=1.17, syaw=25, spitch=-17, nx=-.24, nz=3.10, nrot=149)),
    # the far foot goes up and stamps, the hips are on their way, the shield still falls back
    (31, dict(ffx=.50, ffz=0, ffa=0)), (36, dict(ffx=.62, ffz=.20, ffa=-12)), (41, dict(ffx=.90, ffz=0, ffa=0), "fall 1.7"), (34, dict(nfa=0)), (43, dict(nfa=15, nfx=-.70)),
    (43, dict(hx=.27, hz=1.08, hyaw=48, hpitch=4), "fall 1.7"), (44, dict(syaw=20, spitch=-15, nx=-.20, nz=3.18, nrot=146)), (48, dict(syaw=20)),
    (0, dict(eye="open")), (9, dict(eye="wide")), (24, dict(eye="wide", lamp="hot")), (0, dict(lamp="lamp")),
])
# where it ends: the shield in the floor, he over it
STUCK = dict(GUARD, hx=.42, hz=.93, hyaw=25, hpitch=17, hroll=0, syaw=-16, spitch=33, sroll=3, nfx=-.80, nfz=0, nfa=36, nfy=-.34, nfw=58, ffx=.90, ffz=0, ffa=0, ffy=.30, ffw=40,
             **foot_at("n", 2.93, -.13, -41), ny=-.66, nyaw=97, nel=95, nely=-.5, **foot_at("f", 1.02, 0, -7), fy=.66, fyaw=52, fel=150, fely=.9, eye="open", lamp="lamp", loose=0.0)
slam = Track(dict(windup(44), loose=0.0), [
    (0, dict(hx=.30, hz=1.10, nx=.02, nz=3.34, nrot=164, nel=170, nely=-.5, nyaw=160, syaw=14, spitch=-10)),
    (1, dict(hx=.38, hz=1.08, hyaw=38, syaw=0, spitch=2, nx=.52, nz=3.30, nrot=196, nyaw=132, nel=150, nely=-.7, nlong=1.05), "flat"),
    (2, dict(hx=.45, hz=1.03, hyaw=30, syaw=-10, hpitch=10, spitch=17, nx=1.20, nz=2.80, nrot=238, nyaw=112, nel=125, nely=-.8, nlong=1.13), "flat"),
    (3, dict(hx=.48, hz=.95, hyaw=26, syaw=-17, hpitch=16, spitch=33, nx=1.68, nz=2.02, nrot=281, nyaw=100, nel=105, nely=-.7, nlong=1.15), "flat"),
    (0, dict(nfa=20, nfx=-.74)), (3, dict(nfa=32, nfx=-.80, ffx=.90, ffz=0)),
    (0, dict(fx=1.17, fy=-.66, fz=1.95, frot=-2.5, fel=-70, fely=.6)), (1, dict(foot_at("f", 1.14, .02, -6), fy=-.66, fyaw=60, fel=-70, fely=.6), "flat"), (2, dict(foot_at("f", 1.10, .06, -10), fy=.60, fyaw=54, fel=150, fely=.9), "flat"), (3, dict(foot_at("f", 1.06, .10, -13), fy=.66, fyaw=52), "flat"),
])
T2 = dict(STUCK, nrot=STUCK["nrot"] + 360)
stuck = Track(dict(T2), [
    # the floor answers: he goes on down on it, comes back up, and only then his other shield arrives
    (0, dict(hx=.50, hz=.80, hpitch=21, spitch=44, syaw=-20, sroll=6, **foot_at("n", 2.96, -.24, 324), nlong=.97, **foot_at("f", 1.05, .13, -15))),
    (2, dict(hx=.52, hz=.77, spitch=47, **foot_at("n", 2.97, -.26, 325.5), nlong=.97), "land"),
    (6, dict(hx=.42, hz=.985, hpitch=14, spitch=27, syaw=-13, sroll=0, nlong=1.0, **foot_at("n", 2.93, -.13, 317))),
    (5, dict(foot_at("f", 1.02, 0, -4)), "fall"), (9, dict(foot_at("f", 1.02, 0, -8.5))), (14, dict(foot_at("f", 1.02, 0, -7))),
    (9, dict(foot_at("n", 2.93, -.13, 320.5))), (12, dict(hx=.42, hz=.90, hpitch=18, spitch=36, syaw=-17, sroll=4, **foot_at("n", 2.93, -.13, 318.4))), (15, dict(foot_at("n", 2.93, -.13, 319))),
    (20, dict(hz=.935, spitch=32, syaw=-16)),
    # he pulls. Nothing. He pulls again, with his whole weight
    (24, dict(hx=.45, hz=.91, spitch=36, hyaw=25)), (30, dict(hx=.27, hz=.90, spitch=25, syaw=-9, hyaw=30, **foot_at("n", 2.93, -.12, 316.6)), "land"), (33, dict(hx=.29, spitch=27, **foot_at("n", 2.93, -.12, 317.6))),
    (38, dict(hx=.44, hz=.92, spitch=35, syaw=-16, hyaw=25, **foot_at("n", 2.93, -.13, 319))),
    (42, dict(hx=.47, hz=.89, spitch=39)), (49, dict(hx=.16, hz=.88, spitch=17, syaw=-3, hyaw=35, **foot_at("n", 2.92, -.10, 314.5)), "land"), (52, dict(hx=.19, spitch=20, **foot_at("n", 2.92, -.10, 315.8))),
    (58, dict(hx=.30, hz=.90, spitch=29, syaw=-10, hyaw=30, **foot_at("n", 2.92, -.10, 317))),
    (0, dict(eye="wide", lamp="hot")), (4, dict(eye="thin", lamp="lamp")), (24, dict(eye="open")), (27, dict(eye="thin")), (36, dict(eye="open")), (44, dict(eye="thin")), (53, dict(eye="open")),
])
_free = dict(stuck(58), loose=1.0)
_free["nrot"] -= 360
lift = Track(_free, [
    # it comes out with a jerk, he falls back under it, and it swings up over his head
    (3, dict(hx=.06, hz=.95, hyaw=42, hpitch=2, spitch=8, syaw=4, nx=1.26, nz=1.72, nrot=-20, nyaw=112, nel=200, nely=-.8), "land 1.6"),
    (7, dict(nx=.98, nz=2.62, nrot=34, nyaw=132, ny=-.84, nel=200, nely=-.4), "flat"), (10, dict(nx=.72, nz=3.05, nrot=80, nyaw=148, ny=-.62, nel=205, nely=-1.6), "land 1.5"), (14, dict(nx=.90, nz=2.84, nrot=87, nyaw=150, ny=-.56)),
    (2, dict(ffx=.90, ffz=0, ffa=0)), (6, dict(ffx=.68, ffz=.12, ffa=6)), (10, dict(ffx=.50, ffz=0, ffa=0, ffy=.28, ffw=46), "fall 1.5"), (7, dict(nfa=0, nfx=-.66, nfy=-.32, nfw=64)),
    (8, dict(hx=.06, hz=1.20, hpitch=-1, spitch=-4, syaw=5, hyaw=52)), (12, dict(hz=1.12, hx=.14, hpitch=3, spitch=8, sroll=0)), (14, dict(hz=1.15, hyaw=55, syaw=0, spitch=7, hpitch=2)),
    (3, dict(foot_at("f", 1.02, .02, -4), fy=.60, fyaw=52, fel=150, fely=.9)), (6, dict(foot_at("f", 1.20, .10, 3), fy=-.20, fyaw=58, fel=-70, fely=.6)), (10, dict(foot_at("f", 1.20, .06, 2), fy=-.66, fyaw=60)), (12, dict(foot_at("f", 1.17, 0, -2)), "fall"), (14, dict(foot_at("f", 1.17, 0, 0))),
    (0, dict(eye="wide")), (9, dict(eye="open")),
])

# ------------------------------------------------------------------ the thrust with the shield
shove = Track(GUARD, [
    (9, dict(hx=.00, hz=1.08, hpitch=5, spitch=12, syaw=-12, hyaw=52, nx=.70, nz=2.76, nrot=86, **foot_at("f", 1.00, .03, -6)), "land 1.6"),
    (18, dict(hx=-.05, hz=1.06, syaw=-15, spitch=13, nx=.65, nz=2.74, **foot_at("f", .95, .03, -8))),
    # hips, foot, shield
    (22, dict(hx=.20, hz=1.05)), (24, dict(hx=.44, hz=1.03, hyaw=64, hpitch=10, spitch=13, syaw=16, nx=1.02, nz=2.80, nrot=70, nfa=26, nfx=-.70, **foot_at("f", 2.02, .05, 7)), "fall 1.5"),
    (19, dict(ffx=.50, ffz=0, ffa=0)), (21, dict(ffx=.62, ffz=.13, ffa=-10)), (24, dict(ffx=.96, ffz=0, ffa=0), "fall 1.3"), (19, dict(nfa=0, nfx=-.66)),
    (27, dict(hx=.50, hz=.98, spitch=17, nx=1.16, nz=2.72, nrot=86, **foot_at("f", 2.10, .00, 3)), "land"), (31, dict(hx=.48, hz=1.02, spitch=13, nx=1.12, nz=2.86, nrot=80, **foot_at("f", 2.08, 0, 4))),
    (33, dict(ffx=.96, ffz=0, ffa=0)), (37, dict(ffx=.72, ffz=.12, ffa=8)), (41, dict(ffx=.50, ffz=0, ffa=0), "fall 1.5"), (38, dict(nfa=0, nfx=-.66)),
    (40, dict(hx=.18, hz=1.13, hyaw=56, hpitch=2, spitch=5, syaw=4, nx=.90, nz=2.90, nrot=82, **foot_at("f", 1.30, .08, 4))), (43, dict(foot_at("f", 1.18, 0, -2)), "fall"), (46, dict(GUARD)),
    (0, dict(eye="open", lamp="lamp")), (5, dict(eye="thin")), (20, dict(eye="wide", lamp="hot")), (30, dict(eye="open", lamp="lamp")),
])

# ------------------------------------------------------------------ what is done to him
block = Track(GUARD, [
    (1, dict(hx=.03, hz=1.13, hpitch=-3, spitch=-3, syaw=-6, nx=.76, nz=2.84, nrot=78, nfa=0, **foot_at("f", 1.05, 0, -9)), "land"), (3, dict(hx=.01, hz=1.10, spitch=2, nz=2.78, nrot=88, **foot_at("f", 1.03, 0, -8))),
    (8, dict(hx=.18, hz=1.15, hpitch=5, spitch=9, syaw=3, nx=.92, nrot=85, nz=2.86, **foot_at("f", 1.20, .015, 3))), (11, dict(foot_at("f", 1.18, 0, 1))), (15, dict(GUARD)),
    (0, dict(eye="thin")), (6, dict(eye="open")),
])
hurt = Track(GUARD, [
    (1, dict(hx=.26, hz=1.10, hpitch=8, spitch=-12, syaw=10, sroll=5, nx=1.02, nz=2.98, nrot=70, **foot_at("f", 1.17, 0, 5)), "land"), (4, dict(hx=.30, hz=1.07, spitch=10, nz=2.76, nrot=90)), (12, dict(GUARD)),
    (0, dict(eye="wide")), (4, dict(eye="thin")), (9, dict(eye="open")),
])
# down on his knee, hanging on the shield that stands in the floor
KNEEL = dict(STUCK, hx=.24, hz=.66, hyaw=50, hpitch=9, spitch=24, syaw=-6, sroll=9, nfx=-.86, nfa=62, nfy=-.36, ffx=.78, nk=.25, **foot_at("n", 2.86, -.10, -47), **foot_at("f", 1.20, 0, 9), fy=.62, eye="thin", lamp="dim")
stagger = Track(dict(STUCK), [
    (1, dict(hx=.40, hz=1.02, hpitch=4, spitch=2, syaw=-3, sroll=-9, hyaw=36, **foot_at("n", 2.90, -.10, -34), **foot_at("f", 1.06, .06, -16)), "land"),
    (4, dict(hx=.42, hz=1.05, spitch=-5, syaw=1, sroll=-12, **foot_at("n", 2.90, -.10, -32), **foot_at("f", 1.10, .08, -20))), (4, dict(nfa=24, nfx=-.82)), (5, dict(ffx=.90, ffz=0)), (9, dict(ffx=.78, ffz=.06)), (12, dict(ffz=0)),
    (12, dict(hx=.26, hz=.60, hpitch=16, spitch=38, syaw=-12, sroll=13, hyaw=42, nfa=64, nfx=-.86, nk=.25, **foot_at("n", 2.86, -.10, -49), **foot_at("f", 1.18, 0, 12)), "fall 1.8"),
    (17, dict(hz=.70, spitch=20, hpitch=8, hyaw=49, **foot_at("f", 1.20, 0, 7))), (22, dict(KNEEL)),
    (0, dict(eye="wide", lamp="hot")), (2, dict(lamp="dim", eye="open")), (5, dict(lamp="lamp")), (7, dict(lamp="dim")), (11, dict(eye="thin")),
])


def stunned(t):
    """He hangs there. The lamp comes and goes, the pumps try, something in him slips."""
    u = t / 72
    b = round_([(0, 0), (.14, .8), (.26, 1.0), (.40, .1), (.48, .0), (.62, .45), (.74, .5), (.86, .05)], u)
    p = dict(KNEEL)
    p.update(hz=.66 + .055 * b, hx=.24 - .03 * b, spitch=24 - 10 * b, sroll=9 - 5 * b + 2 * S(TAU * u), syaw=-6 + 5 * S(TAU * u), lamp="lamp" if .16 <= u < .25 or .62 <= u < .70 else "dim", eye="thin")
    p.update(foot_at("n", 2.86, -.10, -47 + 1.4 * b))
    p.update(foot_at("f", 1.20, 0, 9 - 1.5 * b))
    return p


rise = Track(dict(KNEEL, loose=0.0), [
    # the lamp burns again; he puts his weight on the shield, stands, and tears it out
    (4, dict(hz=.62, spitch=32, hx=.32, hyaw=44)), (12, dict(hx=.40, hz=.94, hpitch=12, spitch=28, sroll=2, hyaw=30, nfa=30, nfx=-.80, nk=0, **foot_at("n", 2.90, -.12, -40), **foot_at("f", 1.05, 0, -3))), (15, dict(hx=.44, hz=.90, spitch=34)),
    (18, dict(hx=.08, hz=.98, hyaw=42, hpitch=2, spitch=9, syaw=4, nx=1.32, nz=1.80, nrot=-20, nyaw=112, nel=200, nely=-.8), "land 1.6"),
    (22, dict(nx=.98, nz=2.64, nrot=36, nyaw=132, ny=-1.02, nel=228, nely=.7), "flat"), (25, dict(nx=.74, nz=3.04, nrot=80, nyaw=148, ny=-.70, nel=205, nely=-1.6), "land 1.5"), (30, dict(nx=.89, nz=2.84, nrot=87, nyaw=150, ny=-.56)),
    (16, dict(ffx=.78, ffz=0, ffa=0)), (20, dict(ffx=.62, ffz=.12, ffa=6)), (24, dict(ffx=.50, ffz=0, ffa=0, ffy=.28, ffw=46), "fall 1.5"), (21, dict(nfa=0, nfx=-.66, nfy=-.32, nfw=64)),
    (23, dict(hx=.06, hz=1.21, hpitch=-1, spitch=-4, syaw=5, hyaw=52)), (27, dict(hz=1.12, hx=.14, hpitch=3, spitch=8, sroll=0)), (30, dict(hz=1.15, hyaw=55, syaw=0, spitch=7, hpitch=2)),
    (17, dict(foot_at("f", 1.05, .02, -4), fy=.60, fyaw=52, fel=150, fely=.9)), (20, dict(foot_at("f", 1.20, .10, 3), fy=-.20, fyaw=58, fel=-70, fely=.6)), (24, dict(foot_at("f", 1.20, .06, 2), fy=-.66, fyaw=60)), (27, dict(foot_at("f", 1.17, 0, -2)), "fall"), (30, dict(foot_at("f", 1.17, 0, 0))),
    (0, dict(lamp="dim", eye="thin")), (3, dict(lamp="lamp")), (5, dict(lamp="dim")), (7, dict(lamp="lamp", eye="open")), (15, dict(eye="wide")), (25, dict(eye="open")), (0, dict(loose=0.0)), (24, dict(loose=0.0)), (25, dict(loose=1.0)),
])

CLIPS = {c.name: c for c in (
    Clip("idle", [12] * 8, idle, loop=True),
    Clip("walk", [3] * 24, walk, loop=True, knocks=[(31, 1.0), (48, .45), (67, 1.0), (12, .45)]),
    Clip("turn", [3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 5], turn, knocks=[(15, .8), (22, 1.0), (32, .9)], loose=0.0),
    Clip("windup", [3, 3, 3, 2, 2, 2, 2, 3, 4, 4, 3, 3, 2, 2, 60], windup, knocks=[(41, 1.2)], skip=1),
    Clip("slam", [1, 1, 1, 60], slam, loose=0.0),
    Clip("stuck", [1, 1, 2, 2, 3, 3, 4, 5, 5, 4, 4, 4, 4, 4, 4, 4, 60], stuck, knocks=[(0, 2.2), (5, .7), (30, .5), (49, .8)], loose=0.0),
    Clip("lift", [2, 2, 2, 2, 2, 2, 2], lift, knocks=[(2, 1.2), (10, .8), (12, .6)], skip=1),
    Clip("shove", [3, 3, 4, 5, 4, 1, 1, 1, 1, 2, 3, 4, 3, 3, 3, 3, 3], shove, knocks=[(24, 1.6), (41, .8), (43, .5)], skip=1),
    Clip("block", [1, 2, 2, 3, 3, 4], block, knocks=[(0, 1.4)], skip=1),
    Clip("hurt", [1, 2, 3, 3, 3], hurt, knocks=[(0, 1.6)], skip=1),
    Clip("stagger", [1, 2, 2, 2, 2, 2, 3, 4, 4], stagger, knocks=[(0, 2.0), (12, 1.8)], skip=1, loose=0.0),
    Clip("stunned", [12] * 6, stunned, loop=True, loose=0.0),
    Clip("rise", [3, 3, 3, 3, 3, 2, 2, 2, 2, 2, 3], rise, knocks=[(3, .5), (17, 1.2), (24, .8), (27, .6)], skip=2),
)}


class Parts(dict):
    """Not a motion: every piece he bursts into by itself, for art/chunks/bailiff.json. pack.py leaves it out."""

    def __init__(self, *poses):
        super().__init__(n=len(poses), dur=60, loop=False, f=lambda i: dict(GUARD, lamp="dim", loose=0, **poses[i]) if "nrot" not in poses[i] else {**GUARD, "lamp": "dim", **poses[i]})


_flat = dict(hyaw=62, hpitch=0, spitch=0)
CLIPS["parts"] = Parts(
    dict(only=("shieldN",), **foot_at("n", .2, .3, 0), nyaw=66, ny=-.6), dict(only=("shieldF",), **foot_at("f", .2, .3, 0), fyaw=60),
    dict({**_flat, "only": ("chest", "apron", "eye_"), "nrot": 83}), dict({**_flat, "only": ("hips", "belly", "skirt"), "nrot": 83}),
    dict({**_flat, "only": ("padN",), "nrot": 83}), dict({**_flat, "only": ("padF",), "nrot": 83}),
    dict({**_flat, "only": ("uarmN", "elbowN", "farmN"), "nrot": 83}), dict({**_flat, "only": ("uarmF", "elbowF", "farmF"), "nrot": 83, **foot_at("f", 1.35, .5, 0), "fyaw": 50}),
    dict({**_flat, "only": ("thighN", "kneeN", "shinN", "footN"), "nrot": 83}), dict({**_flat, "only": ("thighF", "kneeF", "shinF", "footF"), "nrot": 83}))
# for art/clips.py: Clip("parts")
