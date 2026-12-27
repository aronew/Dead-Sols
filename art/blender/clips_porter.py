"""The clips of the Drowned Porter. Every one is a motion in time, not a row of poses: tracks of keys for what he wants to do, tick by tick, and springs for all
that only hangs on him: the crate on its straps, the barrels on his arms, the head under the shell, the rings of his belly. They hear of every step
and every blow a little later than the body, go past the mark and come back. A drawing is one moment of it.
All numbers are cells, ticks (60 a second) and degrees.

The words of a pose. h.. the hips, c.. the middle of the shell: x y z, yaw (0: to the right, 90: at us), pitch (nods to the front), roll. look, nod: the
head. b..: how the crate sits, against its place. For each arm (n near, f far): x y z of the wrist, z is how high the lowest finger is over the floor; yaw
pitch roll of the hand; beat: the fingers one after the other; ex ey ez: where the elbow points; sx sz: the shoulder pushed forward, up; slip, twist: the barrel on
the arm; and the shares of the ways a hand is held (porter.GRIPS). For each foot (nf, ff): x y z, a heel up, w its yaw; k: knee out."""
import math

S, C, TAU = math.sin, math.cos, math.tau
D = math.radians
HANDS = ("side", "flat", "open", "claw", "limp", "fist")
REST = dict(yaw=0, pitch=0, roll=0, beat=0, sx=0, sz=0, twist=0, slip=0, **{h: 0 for h in HANDS})

# he stands on his hands: the author's drawing
STAND = dict(hx=-.12, hy=.45, hz=.80, hyaw=67, hpitch=8, hroll=0, cx=-.09, cy=.0, cz=1.33, cyaw=67, cpitch=0, croll=0, look=8, nod=0, bx=0, bz=0, bpitch=0, broll=0, wobble=0,
             **{"n" + k: v for k, v in dict(REST, x=-.88, y=-.70, z=0, yaw=108, ex=-1, ey=-.6, ez=-.3).items()},
             **{"f" + k: v for k, v in dict(REST, x=.86, y=.34, z=0, yaw=10, ex=1, ey=-1, ez=-.2, sz=-.02, side=1).items()},
             nfx=-.42, nfy=.38, nfz=0, nfa=0, nfw=98, nk=.35, ffx=.20, ffy=.66, ffz=0, ffa=0, ffw=60, fk=.35,
             eye="open", lamp="lamp", sx=1, sz=1, x=0, z=0, mirror=False)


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
                assert k in base, k
                self.at.setdefault(k, []).append((t, v, how[0] if how else "soft"))
        for q in self.at.values():
            q.sort(key=lambda key: key[0])

    def __call__(self, t):
        p = dict(self.base)
        for k, q in self.at.items():
            if isinstance(q[0][1], (str, bool)):
                p[k] = next((v for a, v, _ in reversed(q) if t >= a), self.base[k])
                continue
            if t <= q[0][0]:
                a = self.base[k]
                p[k] = a + (q[0][1] - a) * ease(t / q[0][0], q[0][2]) if q[0][0] > 0 else q[0][1]
                continue
            for (a, v, _), (b, w, how) in zip(q, q[1:]):
                if t <= b:
                    p[k] = v + (w - v) * ease((t - a) / (b - a), how)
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
LOOSE = dict(bpitch=(2.5, .20, 90, 120, 1.5), broll=(2.2, .18, 25, 150, .7), bz=(3.6, .26, -.9, 0, .012), nod=(3.8, .24, 260, 60, 2.6), look=(2.8, .26, 0, 190, 1.0),
             wobble=(3.4, .20, 90, 150, 1.4), nslip=(5.0, .22, -1.6, .3, .012), fslip=(4.6, .22, -1.5, .3, .011), ntwist=(3.4, .20, 60, 260, 2.4), ftwist=(3.1, .20, -60, 240, -2.2))
LIMIT = dict(bpitch=7, broll=5, bz=.07, nod=13, look=12, wobble=9, nslip=.05, fslip=.05, ntwist=11, ftwist=11)


class Clip(dict):
    """holds: how many ticks every drawing stays. wants(t): the pose he wants at tick t. knocks: [(tick, how hard)], when the floor or a blade answers.
    skip: ticks that are over at the first drawing. loose: how much of the springs shows."""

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

        def trunk(t):                                       # the middle of the crate
            p = want(t)
            a = D(p["cpitch"])
            m = -1 if p["mirror"] else 1
            return m * (p["cx"] + .5 * S(a) * C(D(p["cyaw"])) + .5 * S(D(p["croll"])) * S(D(p["cyaw"]))) + p["x"], p["cz"] + p["z"] + .5 * C(a)
        x, v = {k: 0.0 for k in LOOSE}, {k: 0.0 for k in LOOSE}
        first = -4 * total if self["loop"] else 0
        shots, sub = {}, 4
        for n in range((self.skip + total - first) * sub + 1):
            t = first + n / sub
            if n % sub == 0:
                if round(t) in marks:
                    p = want(t)
                    for k in LOOSE:
                        p[k] = p[k] + x[k] * self.loose
                    shots[round(t)] = p
                for at, hard in self.knocks:
                    if round(t) == at or (self["loop"] and round(t) % total == at % total):
                        for k, w in LOOSE.items():
                            v[k] += w[4] * hard
                a, b, c = trunk(t - 1), trunk(t), trunk(t + 1)
                ax, az = (max(-.03, min(.03, a[i] - 2 * b[i] + c[i])) for i in (0, 1))
            for k, (hz, own, up, along, _) in LOOSE.items():
                w = TAU * hz / 60
                small = k in ("bz", "nslip", "fslip")
                f = -w * w * x[k] - 2 * own * w * v[k] + (up * az + along * ax) * (.5 if small else .6 * w * w)
                v[k] += f / sub
                x[k] += v[k] / sub
                if abs(x[k]) > LIMIT[k]:
                    x[k] = math.copysign(LIMIT[k], x[k])
                    v[k] *= -.3
        self.shots = [shots[m] for m in marks]


# ------------------------------------------------------------------ he stands and breathes
def idle(t):
    """The shell fills and sinks, water runs in the crate, it comes a beat later. He puts his weight from one hand to the other; the lamp looks about."""
    u = t / 112
    b = round_([(0, 0), (.16, .45), (.36, 1.0), (.50, .82), (.72, .12), (.88, -.10)], u)
    late = round_([(0, 0), (.16, .45), (.36, 1.0), (.50, .82), (.72, .12), (.88, -.10)], u - .08)
    p = dict(STAND)
    p.update(cz=1.315 + .045 * b, hz=.79 + .022 * b, cpitch=1.5 - 4.5 * b, croll=1.6 * S(TAU * u), cx=-.09 - .022 * S(TAU * u), cyaw=67 + 1.6 * S(TAU * (u + .2)), hroll=1.0 * S(TAU * (u - .1)),
             nod=-3 * late, look=8 + 9 * round_([(0, 0), (.20, 0), (.30, -1), (.52, -1), (.62, .7), (.84, .7), (.93, 0)], u), bpitch=1.6 * late - .8, broll=-1.4 * S(TAU * (u - .1)), nsz=.018 * late, fsz=-.02 + .018 * late,
             nbeat=5 * round_([(0, 0), (.55, 0), (.61, -1.6), (.67, .4), (.73, -1.2), (.80, 0)], u))
    p["eye"] = "thin" if .28 <= u < .36 or .88 <= u < .92 else "open"
    return p


def asleep(t):
    """Nobody is here. He hangs over his hands, the lamp is out, only the river in him rises and falls."""
    u = t / 128
    b = .5 - .5 * C(TAU * u)
    late = .5 - .5 * C(TAU * (u - .1))
    p = dict(STAND)
    p.update(cz=1.07 + .04 * b, hz=.66 + .015 * b, cpitch=27 - 4 * b, hpitch=18, croll=-6 + 1.0 * b, cx=-.05, nod=16 - 4 * late, look=0, bpitch=4 - 2 * late, broll=-3, eye="thin", lamp="dim", nsz=.10, fsz=-.02, nbeat=0)
    return p


# ------------------------------------------------------------------ the walk: hand, foot, hand, foot
WALK = 72                                               # ticks for two steps of the hands
PACE = .018                                             # cells a tick: what `stride` has to be in the game
STANDS = .66                                            # the share of the time a hand or a foot stands
FALL = [(0, .012), (.07, -.050), (.17, -.078), (.38, -.020), (.62, .040), (.82, .052), (.93, .040)]      # how high the shell is within one step
FIRST = 8                                               # the clip starts here


def walk(t):
    u = ((t + FIRST) % WALK) / WALK
    p = dict(STAND)
    q = (2 * u) % 1.0                                    # within one step: 0 is where a hand comes down
    p["cz"] = 1.315 + round_(FALL, q)
    p["hz"] = .775 + .55 * round_(FALL, q - .16)
    p["cx"] = -.07 + round_([(0, .030), (.12, .055), (.30, .020), (.55, -.036), (.76, -.034), (.90, 0)], q)
    p["hx"] = -.11 + .7 * round_([(0, .030), (.12, .055), (.30, .020), (.55, -.036), (.76, -.034), (.90, 0)], q - .15)
    p["cyaw"] = 60 + 10 * C(TAU * (u - .03))              # the shoulder of the hand that reaches goes ahead
    p["hyaw"] = 60 - 6 * C(TAU * (u - .10))
    p["croll"] = -5.2 * C(TAU * (u - .16))                # and he sinks over the hand that carries him
    p["hroll"] = 4.0 * C(TAU * (u - .20))
    p["cpitch"] = 3 + round_([(0, 2), (.12, 6.5), (.40, 1), (.72, -3.5)], q)
    p["look"] = 14 - 6 * C(TAU * (u - .12))
    p["nod"] = -2 + round_([(.10, 0), (.24, 5), (.55, 0), (.85, -3)], q)
    reach = STANDS * WALK * PACE
    for l, shift, c, y, yaw in (("n", 0.0, -.80, -.68, 104), ("f", .5, .82, .34, 14)):
        s = (u - shift) % 1.0
        if s < STANDS:
            x, z, w = c + reach / 2 - s * WALK * PACE, 0.0, 0.0
            off = ease((s - .52) / (STANDS - .52), "fall 2")         # the heel of the hand comes up first
            p[l + "pitch"] = 30 * off
            p[l + "flat"] = max(0.0, .9 * (1 - s / .16))
            p[l + "slip"] = -.03 * max(0.0, 1 - s / .10)
        else:
            w = (s - STANDS) / (1 - STANDS)
            x = c - reach / 2 + reach * ease(w, "soft 1.8") + .03 * S(math.pi * min(w * 1.1, 1))
            z = .27 * round_([(0, 0), (.20, .55), (.46, 1.0), (.70, .88), (.90, .34)], w) if w < .985 else 0.0
            p[l + "pitch"] = 30 + (-46 if l == "f" else -8) * ease(w * 1.5, "soft 1.5") + (16 if l == "f" else -22) * ease((w - .72) / .28, "fall 1.5")
            p[l + "limp"] = .9 * S(math.pi * min(1, w * 1.7)) if w < .6 else 0
            p[l + "open"] = (.8 if l == "f" else .35) * S(math.pi * max(0, (w - .45) / .55))
            p[l + "flat"] = .9 * ease((w - .8) / .2, "flat")
            p[l + "roll"] = (10 if l == "n" else -10) * S(math.pi * w)
        p[l + "x"], p[l + "y"], p[l + "z"], p[l + "yaw"] = x, y + (.10 if l == "f" else -.06) * S(math.pi * w), z, yaw + 8 * S(math.pi * w)
        p[l + "sx"] = .10 * C(TAU * (s - .02))
        p[l + "sz"] = (-.02 if l == "f" else 0) + .06 * S(math.pi * w)
    for l, shift, c, yaw in (("nf", .56, -.44, 82), ("ff", .06, .16, 52)):
        s = (u - shift) % 1.0
        k = "nfw" if l == "nf" else "ffw"
        if s < STANDS:
            x, z = c + reach / 2 - s * WALK * PACE, 0.0
            a = -8 * max(0.0, 1 - s / .04) + 30 * ease((s - .48) / (STANDS - .48), "fall 2")
        else:
            w = (s - STANDS) / (1 - STANDS)
            x = c - reach / 2 + reach * ease(w, "soft 1.75")
            z = .16 * round_([(0, 0), (.22, .62), (.48, 1.0), (.72, .82), (.90, .30)], w) if w < .985 else 0.0
            a = 30 - 38 * ease(w * 1.25, "soft 1.6")
        p[l + "x"], p[l + "z"], p[l + "a"], p[k] = x, z, a, yaw
    return p


# ------------------------------------------------------------------ round he goes: up from the hands, round over the feet, down again. In the
# middle he is his own mirror image, there the drawings change over (mirror)
MID = dict(STAND, hx=0, hy=.42, hz=.90, hyaw=90, hpitch=2, cx=0, cy=.10, cz=1.62, cyaw=90, cpitch=-7, croll=0, look=0, nod=4,
           nx=-.98, ny=-.34, nz=.42, nyaw=112, npitch=22, nroll=0, nex=-1, ney=.25, nez=.1, nsz=0, nlimp=.8, fx=.98, fy=-.34, fz=.42, fyaw=68, fpitch=22, froll=0, fex=1, fey=.25, fez=.1, fsz=0, flimp=.8, fside=0,
           nfx=-.34, nfy=.46, nfz=.0, nfa=0, nfw=112, ffx=.34, ffy=.46, ffz=.0, ffa=0, ffw=68)
TURN = 40


def turn(t):
    if t < TURN / 2 - .01:
        return _round(t)
    p = _down(t - TURN / 2)
    p["mirror"] = True
    return p


_round = Track(STAND, [
    (5, dict(cz=1.20, hz=.72, cyaw=63, hyaw=65, cpitch=9, look=-6, nod=8, nclaw=.35, fclaw=.35, croll=2), "land"),              # down first,
    (20, {k: MID[k] for k in ("cz", "cx", "cy", "hx", "hy", "cpitch", "croll", "look", "nod", "hroll", "hpitch")}, "land 1.7"), (17, dict(hz=.92)), (20, dict(hz=.90)),
    (5, dict(cyaw=63, hyaw=65)), (20, dict(cyaw=90, hyaw=90), "fall 1.7"),
    (6, dict(nx=-.88, ny=-.70, nz=0, npitch=0, nflat=0, nlimp=0, nyaw=108)), (20, {k: MID[k] for k in ("nx", "ny", "nz", "nyaw", "npitch", "nex", "ney", "nez", "nlimp", "nsz")}, "soft 1.7"), (9, dict(nclaw=.2)), (13, dict(nclaw=0)),
    (8, dict(fx=.86, fy=.34, fz=0, fpitch=0, flimp=0, fyaw=10, fside=1)), (20, {k: MID[k] for k in ("fx", "fy", "fz", "fyaw", "fpitch", "fex", "fey", "fez", "flimp", "fside", "fsz")}, "soft 1.6"), (9, dict(fclaw=.2)), (13, dict(fclaw=0)),
    (9, dict(nfx=-.42, nfz=0, nfw=98, nfy=.38)), (14, dict(nfz=.10)), (19, dict(nfx=-.34, nfz=0, nfw=112, nfy=.46)),
    (4, dict(ffx=.20, ffz=0, ffw=60, ffy=.66)), (9, dict(ffz=.10)), (15, dict(ffx=.34, ffz=0, ffw=68, ffy=.46)),
    (0, dict(eye="open")), (4, dict(eye="thin")), (14, dict(eye="open")),
])
_down = Track(MID, [
    (7, dict(cyaw=73, hyaw=74), "land 1.4"), (12, dict(cyaw=64, hyaw=66), "land"), (20, dict(cyaw=67, hyaw=67)),
    (3, dict(cz=1.62, cpitch=-7)), (11, dict(cz=1.205, cpitch=11, cx=-.07, cy=0, nod=10), "fall 1.6"), (16, dict(cz=1.36, cpitch=-1, cx=-.09, nod=-2)), (20, dict(cz=1.33, cpitch=0, nod=0)),
    (11, dict(hz=.72, hx=-.10, hy=.45, hpitch=10)), (16, dict(hz=.815)), (20, dict(hz=.80, hx=-.12, hpitch=8)), (8, dict(croll=-4)), (15, dict(croll=2)), (20, dict(croll=0)), (12, dict(look=14)), (20, dict(look=8)),
    (6, dict(nx=-1.02, nz=.30, npitch=-6, nopen=.5, nlimp=0)), (10, dict(nx=-.88, ny=-.70, nz=0, npitch=0, nyaw=108, nflat=1, nopen=0, nex=-1, ney=-.6, nez=-.3), "fall 1.5"), (17, dict(nflat=0)),
    (3, dict(fx=1.0, fz=.38, fpitch=0, flimp=.2, fopen=.4)), (8, dict(fx=.86, fy=.34, fz=0, fyaw=10, flimp=0, fopen=0, fflat=1, fex=1, fey=-1, fez=-.2, fsz=-.02), "fall 1.4"), (15, dict(fflat=0, fside=1)),
    (2, dict(nfx=-.34, nfz=0)), (7, dict(nfz=.09)), (12, dict(nfx=-.42, nfy=.38, nfw=98, nfz=0)), (1, dict(ffx=.34, ffz=0)), (5, dict(ffz=.09)), (9, dict(ffx=.20, ffy=.66, ffw=60, ffz=0)),
])

# ------------------------------------------------------------------ the blow
UP = dict(STAND, hx=-.04, hy=.24, hz=.945, hyaw=78, hpitch=-6, cx=-.10, cy=.20, cz=2.09, cyaw=71, cpitch=-19, croll=-6, look=-2, nod=10, bpitch=-3,
          nx=-.79, ny=-.02, nz=3.16, nyaw=76, npitch=-18, nroll=20, nclaw=1.0, nopen=0, nex=-1, ney=.1, nez=-.12, nsz=.16, nsx=-.10,
          fx=.66, fy=.12, fz=3.40, fyaw=94, fpitch=-20, froll=-6, fclaw=1.0, fopen=0, fside=0, fex=1, fey=.25, fez=-.12, fsz=.18, fsx=-.10,
          nfx=-.42, nfy=.30, nfw=106, ffx=.36, ffy=.46, ffw=56, nk=.5, fk=.5)
windup = Track(STAND, [
    # he sinks on his hands, the fingers dig into the boards, the crate dips on his neck
    (7, dict(cz=1.12, hz=.68, cpitch=14, hpitch=16, cx=-.05, cy=-.06, nod=-12, look=2, nclaw=.7, fclaw=.7, fside=.3, nsz=.08, fsz=-.04), "land 1.8"),
    # then he tears himself off the floor: the belly first, the shell over it, the hands come after
    (8, dict(cz=1.12, hz=.68)), (19, dict(cz=2.13), "soft 1.55"), (24, dict(cz=2.045)), (31, dict(cz=2.07)), (41, dict(cz=2.115)),
    (15, dict(hz=.97, hpitch=-8, hx=-.02, hy=.26), "soft 1.5"), (22, dict(hz=.94)), (34, dict(hz=.955, hx=-.04, hy=.24, hpitch=-6)),
    (11, dict(cpitch=2)), (20, dict(cpitch=-17, cx=-.03, cy=.20), "soft 1.6"), (26, dict(cpitch=-9)), (32, dict(cpitch=-12, cx=-.07)), (43, dict(cpitch=-20, cx=-.10)),
    (9, dict(cyaw=66, hyaw=67)), (20, dict(cyaw=80, hyaw=80)), (30, dict(cyaw=77, hyaw=79)), (43, dict(cyaw=71, hyaw=80)), (14, dict(croll=5)), (23, dict(croll=-4)), (31, dict(croll=-1)), (43, dict(croll=-6)),
    (14, dict(nod=16, look=0)), (22, dict(nod=4)), (32, dict(nod=11, look=-2)),
    # hands: they hang on to the floor, are pulled off, swing out, and up over the crate
    (9, dict(nx=-.88, ny=-.70, nz=0, npitch=0, nyaw=108)), (13, dict(nx=-1.02, ny=-.60, nz=.30, npitch=38, nyaw=112, nclaw=.1, nlimp=1.0)), (18, dict(nx=-1.34, ny=-.20, nz=1.35, npitch=20, nroll=30, nyaw=140)), (23, dict(nx=-1.16, ny=.02, nz=2.58, npitch=-30, nroll=26, nyaw=104, nlimp=.4), "flat"),
    (29, dict(nx=-.74, ny=.08, nz=3.24, npitch=-66, nroll=12, nyaw=86, nlimp=0, nclaw=.55, nopen=.45), "land 1.8"), (35, dict(nz=3.10, nx=-.74, npitch=-56, nclaw=.8, nopen=.2)), (43, dict(nx=-.79, ny=-.02, nz=3.16, npitch=-18, nroll=20, nyaw=76, nclaw=1.0, nopen=0)),
    (10, dict(fx=.86, fy=.34, fz=0, fpitch=0, fyaw=10)), (15, dict(fx=1.02, fy=.20, fz=.36, fpitch=38, fyaw=30, fclaw=.1, flimp=1.0, fside=0)), (20, dict(fx=1.36, fy=.20, fz=1.45, fpitch=20, froll=-30, fyaw=44)), (25, dict(fx=1.16, fy=.28, fz=2.66, fpitch=-30, froll=-26, fyaw=66, flimp=.4), "flat"),
    (31, dict(fx=.76, fy=.34, fz=3.30, fpitch=-66, froll=-12, fyaw=74, flimp=0, fclaw=.55, fopen=.45), "land 1.8"), (37, dict(fz=3.17, fpitch=-56, fclaw=.8, fopen=.2)), (43, dict(fx=.66, fy=.12, fz=3.40, fpitch=-20, froll=-6, fyaw=94, fclaw=1.0, fopen=0)),
    (11, dict(nex=-1, ney=-.5, nez=-.2)), (19, dict(nex=-1, ney=.3, nez=.1)), (27, dict(nex=-1, ney=.1, nez=-.12)), (12, dict(fex=1, fey=-.3, fez=-.2)), (21, dict(fex=1, fey=.3, fez=.1)), (29, dict(fex=1, fey=.25, fez=-.12)),
    (12, dict(nsz=.02, nsx=.08)), (26, dict(nsz=.18, nsx=-.10)), (14, dict(fsz=-.05, fsx=.08)), (28, dict(fsz=.20, fsx=-.10)),
    # the feet take the weight: one step out with each
    (9, dict(nfx=-.42, nfy=.38, nfz=0, nfa=0, nfw=98)), (13, dict(nfz=.07)), (17, dict(nfx=-.42, nfy=.30, nfz=0, nfw=106), "fall"), (15, dict(ffx=.20, ffy=.66, ffz=0, ffa=0, ffw=60)), (20, dict(ffx=.32, ffz=.12, ffa=8)), (24, dict(ffx=.36, ffy=.46, ffz=0, ffa=0, ffw=56), "fall 1.6"),
    (18, dict(nk=.5, fk=.5)),
    # and the way down begins at the hips
    (38, dict(nfa=0)), (44, dict(hz=.90, hy=.14, hpitch=6, nfa=12, ffa=8, cz=2.11, cy=.17, nod=0), "fall 1.6"),
    (0, dict(eye="open")), (3, dict(eye="thin")), (13, dict(eye="wide")), (26, dict(eye="wide", lamp="hot")), (0, dict(lamp="lamp")),
])
# where it ends: both hands in the boards, the head between them, the crate over it
STUCK = dict(STAND, hx=-.02, hy=.58, hz=.74, hyaw=80, hpitch=20, cx=-.02, cy=-.02, cz=1.02, cyaw=80, cpitch=34, croll=0, look=0, nod=2, bpitch=4,
             nx=-1.18, ny=-.52, nz=-.045, nyaw=112, npitch=6, nflat=.8, nex=-1, ney=.4, nez=.9, nsz=.08, fx=1.18, fy=-.36, fz=-.045, fyaw=58, fpitch=6, fflat=.8, fside=0, fex=1, fey=.4, fez=.9, fsz=.08,
             nfx=-.42, nfy=.36, nfa=22, nfw=106, ffx=.38, ffy=.52, ffa=18, ffw=56, nk=.6, fk=.6)
slam = Track(windup(44), [
    (0, dict(hz=.90, cz=2.09)), (3, dict(hz=.76, hy=.40, hpitch=16, hx=-.03, hyaw=80), "fall 1.4"),
    (1, dict(cz=2.00, cy=.02, cpitch=-2, cyaw=78), "flat"), (2, dict(cz=1.78, cy=-.10, cpitch=16, cyaw=79), "flat"), (3, dict(cz=1.36, cy=-.10, cpitch=32, cyaw=80, cx=-.03), "flat"), (2, dict(nod=-6, look=0, croll=0)),
    (1, dict(nx=-.90, ny=-.14, nz=3.34, npitch=-44, nyaw=90, nclaw=.3, nflat=.6, nopen=0, nroll=8), "flat"), (2, dict(nx=-1.16, ny=-.72, nz=2.55, npitch=-22, nyaw=104, nclaw=0, nflat=1, nroll=0), "flat"), (3, dict(nx=-1.26, ny=-.80, nz=1.02, npitch=10, nyaw=110), "flat"),
    (1, dict(fx=.84, fy=.04, fz=3.45, fpitch=-44, fyaw=80, fclaw=.3, fflat=.6, fopen=0, froll=-4), "flat"), (2, dict(fx=1.16, fy=-.54, fz=2.60, fpitch=-22, fyaw=64, fclaw=0, fflat=1, froll=0), "flat"), (3, dict(fx=1.26, fy=-.62, fz=1.05, fpitch=10, fyaw=60), "flat"),
    (3, dict(nex=-1, ney=.4, nez=.6, fex=1, fey=.4, fez=.6, nsx=.14, fsx=.14, nsz=.10, fsz=.10)), (3, dict(nfa=24, ffa=20)),
])
stuck = Track(dict(STUCK, eye="thin"), [
    # the floor answers: the shell goes on down, the crate jumps on its straps, then everything comes back up and hangs
    (0, dict(cz=.93, cpitch=42, hz=.66, hpitch=26, cy=-.10, nod=-18, bz=-.02, bpitch=0, nz=-.03, fz=-.03, nflat=1.2, fflat=1.2, nsz=.18, fsz=.18, nsx=.1, fsx=.1)),
    (2, dict(cz=.885, cpitch=45, hz=.64, nod=-22, bz=.085, bpitch=-5, nz=-.05, fz=-.05), "land"), (5, dict(bz=.10, bpitch=2)), (8, dict(cz=1.10, cpitch=30, hz=.80, hpitch=16, cy=0, nod=6, bz=-.03, bpitch=8, nsx=0, fsx=0, nsz=.06, fsz=.06)),
    (8, dict(nflat=.7, fflat=.7)), (13, dict(cz=1.00, cpitch=36, hz=.725, hpitch=21, bz=.01, bpitch=3, nod=0)), (18, dict(cz=1.035, cpitch=33, hz=.745, hpitch=20, bz=0, bpitch=4, nod=4, nsz=.08, fsz=.08)),
    # he pulls. Nothing. He pulls again, with his whole back
    (23, dict(cz=.99, cpitch=37, hz=.72, croll=0, nod=-4)), (29, dict(cz=1.115, cpitch=25, hz=.83, hy=.62, hpitch=14, croll=-3, nsz=-.05, fsz=-.05, nod=8, npitch=11, fpitch=9), "land 1.8"), (33, dict(cz=1.085, cpitch=27, croll=-2)), (39, dict(cz=1.00, cpitch=36, hz=.73, hy=.58, hpitch=20, croll=0, nsz=.08, fsz=.08, nod=0, npitch=6, fpitch=6)),
    (43, dict(cz=.975, cpitch=39, hz=.71, croll=1, nod=-6)), (50, dict(cz=1.165, cpitch=19, hz=.87, hy=.66, hpitch=9, croll=4, nsz=-.09, fsz=-.09, nod=12, npitch=15, fpitch=17), "land 1.8"), (54, dict(cz=1.13, cpitch=22, hz=.85)), (60, dict(cz=1.05, cpitch=31, hz=.77, hy=.60, hpitch=16, croll=1, nsz=.03, fsz=.03, nod=2, npitch=8, fpitch=8)),
    (0, dict(eye="thin", lamp="hot")), (3, dict(lamp="lamp")), (10, dict(eye="open")), (24, dict(eye="thin")), (34, dict(eye="open")), (44, dict(eye="thin")), (55, dict(eye="open")),
])
lift = Track(stuck(60), [
    # they come out, first the near one, with a jerk; he sets them down again where he stands
    (3, dict(cz=.985, cpitch=37, hz=.72)), (7, dict(cz=1.34, cpitch=6, hz=.86, hy=.56, hpitch=8, croll=6, cx=-.10, cyaw=74, nod=12), "land 1.6"), (12, dict(cz=1.40, cpitch=-5, croll=-5, hz=.85, hy=.48, cx=-.06, cyaw=70, hyaw=70, nod=0)), (18, dict(cz=1.24, cpitch=6, croll=-1, hz=.755, nod=6)), (24, dict({k: STAND[k] for k in ("cz", "cpitch", "croll", "hz", "hy", "hx", "hpitch", "cx", "cy", "cyaw", "hyaw", "nod", "look", "bpitch")})),
    (4, dict(nx=-1.18, ny=-.52, nz=-.045, npitch=8, nflat=.7, nclaw=0)), (7, dict(nx=-1.10, ny=-.62, nz=.42, npitch=30, nflat=0, nlimp=1, nex=-1, ney=0, nez=.3), "land"), (13, dict(nx=-.88, ny=-.70, nz=0, npitch=0, nyaw=108, nlimp=0, nflat=.9, nex=-1, ney=-.6, nez=-.3), "fall 1.5"), (20, dict(nflat=0, nsz=0, nsx=0)),
    (8, dict(fx=1.18, fy=-.36, fz=-.045, fpitch=8, fflat=.7)), (11, dict(fx=1.10, fy=-.10, fz=.44, fpitch=30, fflat=0, flimp=1, fex=1, fey=0, fez=.3), "land"), (17, dict(fx=.86, fy=.34, fz=0, fpitch=0, fyaw=10, flimp=0, fflat=.9, fex=1, fey=-1, fez=-.2, fsz=-.02), "fall 1.5"), (23, dict(fflat=0, fside=1, fsx=0)),
    (6, dict(nfa=0)), (4, dict(ffa=18, ffx=.38, ffz=0, ffy=.52)), (9, dict(ffx=.28, ffz=.10, ffa=6, ffy=.60)), (14, dict(ffx=.20, ffy=.66, ffz=0, ffa=0, ffw=60), "fall"), (13, dict(nfx=-.42, nfy=.36, nfz=0)), (16, dict(nfz=.05)), (20, dict(nfx=-.42, nfy=.38, nfz=0, nfw=98, nk=.35, fk=.35)),
    (0, dict(eye="thin")), (6, dict(eye="wide")), (14, dict(eye="open")),
])

# ------------------------------------------------------------------ what is done to him
hurt = Track(STAND, [
    (1, dict(cz=1.27, cx=-.24, cpitch=-13, croll=-11, cyaw=75, nod=-16, look=26, bpitch=-6, broll=8, hx=-.18), "land"), (4, dict(cz=1.20, cx=-.19, cpitch=8, croll=-5, nod=12, bpitch=7, broll=-5)), (8, dict(cz=1.34, cx=-.08, cpitch=-1, croll=1, broll=2)), (14, {k: STAND[k] for k in ("cz", "cx", "cpitch", "croll", "cyaw", "nod", "look", "bpitch", "broll", "hx")}),
    (0, dict(eye="wide")), (3, dict(eye="thin")), (9, dict(eye="open")),
])
# down on his knees and elbows, the crate over his head
KNEEL = dict(STAND, hx=-.04, hy=.50, hz=.43, hyaw=66, hpitch=24, hroll=6, cx=-.14, cy=-.16, cz=.70, cyaw=62, cpitch=31, croll=17, look=-8, nod=20, bpitch=8, broll=5, bz=0,
             nx=-1.24, ny=-.60, nz=0, nyaw=146, npitch=0, nroll=0, nlimp=.5, nflat=.7, nex=-.7, ney=.5, nez=1, nsz=.12, fx=.92, fy=-.42, fz=0, fyaw=52, fpitch=0, froll=-18, flimp=.8, fflat=.2, fside=0, fex=1, fey=.6, fez=.9, fsz=.06,
             nfx=-.46, nfy=.62, nfa=62, nfw=92, nk=.9, ffx=.40, ffy=.84, ffa=60, ffw=58, fk=.9, eye="thin", lamp="dim")
stagger = Track(UP, [
    # the blow takes the lift out of him: the shell is thrown back, the hands fly apart, for a moment he hangs over his heels
    (1, dict(cz=2.00, cpitch=-24, cy=.32, croll=-8, nod=-16, bpitch=-7, hz=.90, nx=-1.12, nz=3.0, nroll=30, nclaw=0, nopen=1.1, fx=1.12, fz=2.96, froll=-30, fclaw=0, fopen=1.1), "land"),
    (7, dict(cz=1.90, cpitch=-27, cy=.40, croll=-12, hz=.82, hy=.20, hpitch=-14, nod=10, bpitch=-3, broll=-5, nx=-1.40, ny=.16, nz=2.42, npitch=10, nopen=.2, nlimp=.8, fx=1.40, fy=.40, fz=2.52, fpitch=10, fopen=.2, flimp=.8)),
    (3, dict(nfa=0, ffa=0, ffx=.36, ffy=.46)), (8, dict(ffx=.40, ffy=.62, ffz=.05, ffa=-14)), (12, dict(ffx=.36, ffy=.74, ffz=0, ffa=20)),
    # then the crate wins, and he goes down under it
    (10, dict(cz=1.86, cpitch=-18, cy=.36)), (17, dict(cz=.66, cpitch=38, cy=-.16, cx=-.10, croll=4, cyaw=66, hyaw=68, hz=.40, hy=.52, hx=-.06, hpitch=26, nod=-16, bpitch=-2, broll=0, bz=.05), "fall 1.9"),
    (12, dict(nx=-1.42, ny=-.10, nz=1.95, npitch=34)), (16, dict(nx=-1.24, ny=-.60, nz=.0, npitch=0, nroll=0, nyaw=146, nopen=0, nlimp=0, nflat=1.1, nex=-.6, ney=.5, nez=1, nsz=.2, nsx=0), "fall 1.6"),
    (13, dict(fx=1.40, fy=.20, fz=1.95, fpitch=34)), (18, dict(fx=.92, fy=-.42, fz=.0, fpitch=0, froll=0, fyaw=52, fopen=0, flimp=0, fflat=1.1, fex=.7, fey=.5, fez=1, fsz=.14, fsx=0), "fall 1.6"),
    (11, dict(nfx=-.42, nfy=.30)), (17, dict(nfx=-.46, nfy=.62, nfa=62, nfw=92, nk=.9, ffx=.40, ffy=.84, ffa=60, ffw=58, fk=.9)),
    (21, dict(cz=.86, cpitch=24, hz=.50, nod=14, bz=.09, bpitch=12, croll=9)), (26, dict(cz=.68, cpitch=33, hz=.42, bz=-.01, bpitch=8, croll=19, nod=22, broll=5)), (32, {k: v for k, v in KNEEL.items() if not isinstance(v, (str, bool))}),
    (0, dict(eye="wide", lamp="hot")), (2, dict(lamp="dim")), (5, dict(lamp="lamp")), (8, dict(lamp="dim", eye="open")), (14, dict(lamp="lamp")), (17, dict(lamp="dim", eye="thin")),
])


def stunned(t):
    """He lies on his elbows. The lamp comes and goes, he tries to rise, the crate holds him down."""
    u = t / 72
    b = round_([(0, 0), (.14, .75), (.26, 1.0), (.40, .1), (.48, .0), (.62, .45), (.74, .5), (.86, .05)], u)
    late = round_([(0, 0), (.14, .75), (.26, 1.0), (.40, .1), (.48, .0), (.62, .45), (.74, .5), (.86, .05)], u - .07)
    p = dict(KNEEL)
    p.update(cz=.70 + .10 * b, hz=.43 + .04 * b, cpitch=31 - 9 * b, croll=17 - 9 * b, nod=20 - 12 * late, bpitch=8 - 5 * late, broll=5 + 2.5 * S(TAU * u), nbeat=6 * late, look=-8 + 8 * S(TAU * u),
             lamp="lamp" if .16 <= u < .25 or .62 <= u < .70 else "dim", eye="thin")
    return p


rise = Track(KNEEL, [
    (4, dict(cz=.74, cpitch=36, hz=.44, nod=0, nclaw=.5, fclaw=.5, nlimp=0, flimp=0), "land"), (12, dict(cz=1.16, cpitch=16, hz=.70, hpitch=12, croll=-4, bpitch=-4, nod=12, nsz=.02, fsz=-.04), "soft 1.7"), (15, dict(cz=1.12, cpitch=20)),
    (21, dict(cz=1.42, cpitch=-5, hz=.85, hy=.45, croll=3, bpitch=-3, broll=0, cx=-.09, cy=0, cyaw=67, hyaw=67, hpitch=6)), (26, dict(cz=1.27, cpitch=5, hz=.77, nod=6, croll=-1)), (32, {k: v for k, v in STAND.items() if not isinstance(v, (str, bool))}),
    (11, dict(nfx=-.46, nfy=.62, nfa=40, nfz=0)), (14, dict(nfx=-.45, nfz=.08, nfa=20)), (18, dict(nfx=-.42, nfy=.38, nfz=0, nfa=0, nfw=98, nk=.35), "fall"), (15, dict(ffx=.40, ffy=.84, ffa=40, ffz=0)), (18, dict(ffz=.08, ffa=20)), (22, dict(ffx=.20, ffy=.66, ffz=0, ffa=0, ffw=60, fk=.35), "fall"),
    (16, dict(nx=-1.24, ny=-.60, nz=0, nyaw=146, nex=-.8, ney=.2, nez=.6)), (20, dict(nx=-1.0, nz=.16, nlimp=.4, nflat=0, nclaw=0)), (24, dict(nx=-.88, ny=-.70, nz=0, nyaw=108, nex=-1, ney=-.6, nez=-.3, nlimp=0, nflat=.7), "fall"), (30, dict(nflat=0)),
    (19, dict(fx=.92, fy=-.42, fz=0, fyaw=52, froll=-10, fex=.8, fey=.2, fez=.6)), (23, dict(fx=.95, fz=.16, flimp=.4, fflat=0, fclaw=0)), (27, dict(fx=.86, fy=.34, fz=0, fyaw=10, froll=0, fex=1, fey=-1, fez=-.2, flimp=0, fflat=.7), "fall"), (32, dict(fflat=0, fside=1)),
    (0, dict(lamp="dim", eye="thin")), (3, dict(lamp="lamp")), (5, dict(lamp="dim")), (7, dict(lamp="lamp")), (12, dict(eye="open")), (18, dict(eye="wide")), (28, dict(eye="open")),
])
_sleep = asleep(0)
wake = Track(_sleep, [
    # the lamp catches, the head comes up, and then he shakes the river out of himself
    (10, dict(cz=1.04, nod=20, cpitch=29)), (17, dict(nod=-10, look=14, cz=1.17, cpitch=14), "land"), (24, dict(cz=1.22, cpitch=9, look=10)),
    (28, dict(croll=0, broll=0)), (30, dict(croll=9, cyaw=61, look=-6)), (33, dict(croll=-10, cyaw=73, broll=5, look=20)), (36, dict(croll=9, cyaw=61, broll=-6, look=-4)), (39, dict(croll=-7, cyaw=71, broll=5, look=16)), (42, dict(croll=4, cyaw=65, broll=-3, look=6)), (46, dict(croll=-1, cyaw=68, broll=1, look=9)), (52, dict(croll=0, cyaw=67, broll=0, look=8)),
    (28, dict(cz=1.24, hz=.74)), (34, dict(cz=1.36, hz=.82, cpitch=-2, hpitch=6)), (44, dict(cz=1.30, cpitch=2)), (52, {k: STAND[k] for k in ("cz", "hz", "cpitch", "hpitch", "nod", "nsz", "fsz", "bpitch", "cx")}),
    (0, dict(lamp="dim", eye="thin")), (4, dict(lamp="lamp")), (6, dict(lamp="dim")), (11, dict(lamp="lamp")), (13, dict(lamp="dim")), (15, dict(lamp="lamp", eye="open")), (18, dict(eye="wide")), (28, dict(eye="thin")), (44, dict(eye="open")),
])

CLIPS = {c.name: c for c in (
    Clip("idle", [7] * 16, idle, loop=True),
    Clip("walk", [3] * 24, walk, loop=True, knocks=[(28, .9), (64, .9)]),
    Clip("turn", [3, 3, 3, 3, 3, 3, 2, 2, 2, 2, 2, 2, 3, 3, 4], turn, knocks=[(28, .8), (31, .9)], skip=0),
    Clip("windup", [2, 2, 3, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 3, 3, 3, 3, 3, 60], windup, knocks=[(9, .6), (24, .5)], skip=1),
    Clip("slam", [1, 1, 1, 60], slam, loose=0.0),
    Clip("stuck", [1, 1, 2, 2, 3, 3, 4, 4, 4, 3, 3, 4, 4, 4, 3, 3, 4, 4, 60], stuck, loose=0.0),
    Clip("lift", [2, 2, 2, 2, 2, 2, 2, 2, 2, 3, 3], lift, knocks=[(5, 1.0), (13, .8), (17, .9)], skip=1),
    Clip("hurt", [1, 2, 3, 4, 4], hurt, knocks=[(0, 1.2)], skip=1),
    Clip("stagger", [1, 2, 3, 3, 2, 2, 2, 2, 2, 3, 4, 6], stagger, knocks=[(0, 1.6)], skip=1, loose=.5),
    Clip("stunned", [9] * 8, stunned, loop=True, loose=0.0),
    Clip("rise", [3, 3, 3, 3, 3, 3, 2, 2, 2, 2, 2, 3], rise, knocks=[(18, .5), (24, .8), (27, .8)], skip=1),
    Clip("asleep", [16] * 8, asleep, loop=True, loose=0.0),
    Clip("wake", [4, 4, 4, 4, 5, 5, 2, 2, 2, 2, 2, 2, 2, 2, 4, 5], wake, skip=1, loose=.6),
)}


class Parts(dict):
    """Not a motion: every piece he bursts into by itself, for art/chunks/porter.json. pack.py leaves it out."""

    def __init__(self, *poses):
        super().__init__(n=len(poses), dur=60, loop=False, f=lambda i: dict(STAND, **{**dict(eye="thin", lamp="dim"), **poses[i]}))


_hangs = {l + k: v for l, s in (("n", -1), ("f", 1)) for k, v in dict(x=1.22 * s, y=.0, z=.42, yaw=90, pitch=62, ex=.4 * s, ey=-.1, ez=1, sz=0, side=0, limp=.5).items()}
_finger = ("hand", "f0?", "f1?", "f2?", "f3?", "t0", "t1")
CLIPS["parts"] = Parts(
    dict(only=("chest", "cap?", "head", "eye_*")), dict(only=("hips", "belly?"), cz=1.72, cpitch=-8, hz=.94, hpitch=-4, nz=1, fz=1),
    *(dict(_hangs, only=("farm" + t, "elbow" + t)) for t in "NF"), *(dict(_hangs, only=tuple(q + t for q in _finger)) for t in "NF"), *(dict(_hangs, only=("uarm" + t,)) for t in "NF"),
    *(dict(only=("thigh" + t, "knee" + t, "shin" + t, "foot" + t), hz=.94) for t in "NF"),
    *(dict(only=("x_" + q,)) for q in ("wallA", "wallB", "lid", "plank", "slat", "jar", "coat", "lamp")))
# for art/clips.py: Clip("parts")
