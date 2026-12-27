"""The clips of the Prism Orb. Nothing here is posed by hand: every clip only says what the ball wants to do, tick by tick, and what pushes it.
The fins hang on springs and follow: each a little later than the one before, past the mark and back; they stream in the wind of its flight, whip when
it is thrown, and hang down when nothing holds them. So parts always lag, overshoot and settle, and every drawing is one moment of one motion."""
import math

S, C, TAU = math.sin, math.cos, math.tau
LATE = (0.0, 2.2, 1.1)                                  # ticks by which a fin hears later of what the ball wants
BEAT = (4.7, 5.4, 5.0)                                  # how fast each of them swings by itself, a second
REST = dict(at=(0, 0), turn=(0, 0, 0), lead=54.0, way=-36.0, roll=0.0, eye=1.0, state="on",
            swing=0.0, out=0.0, lag=0.0, twist=0.0, long=1.0, push=(0, 0), stiff=1.0, damp=.24, snap=1.0, shake=0.0)
FIVE = ("swing", "out", "lag", "twist", "long")


def ease(t, a, b, x=0.0, y=1.0):
    """From x to y between the ticks a and b, softly at both ends."""
    u = min(max((t - a) / (b - a), 0.0), 1.0)
    return x + (y - x) * u * u * (3 - 2 * u)


class Clip(dict):
    """holds: how many ticks every drawing stays. wants(t): what the ball wants at tick t, all in the words of orb.pose, and
    push: the wind or the pull on the fins, across and up; stiff: how firmly the fins are held; snap: how firmly the ball is; shake: how much it trembles.
    before: a clip it follows, whose end it takes over (how far things are and how fast they move). first: the pose it starts from, if not the calm one.
    skip: so many ticks have gone by at the first drawing, for a blow must show at once."""

    def __init__(self, name, holds, wants, loop=False, before=None, first=None, skip=0):
        super().__init__(n=len(holds), dur=holds, loop=loop, f=self.drawing)
        self.name, self.holds, self.wants, self.before, self.first, self.skip = name, holds, wants, before, first, skip
        self.shots = self.end = None

    def drawing(self, i):
        if self.shots is None:
            self.run()
        return self.shots[i]

    def want(self, t, wants=None):
        w = dict(REST)
        w.update((wants or self.wants)(t))
        for k in FIVE:
            if not isinstance(w[k], (tuple, list)):
                w[k] = (w[k],) * 3
        return w

    def run(self):
        import orb
        from mathutils import Vector
        total, sub = sum(self.holds) + self.skip, 4
        w = self.want(0, self.wants if self["loop"] else self.first or (lambda t: {}))
        ball = lambda w: [*w["at"], *w["turn"], w["lead"], w["way"], w["roll"], w["eye"]]
        if self.before:
            if self.before.end is None:
                self.before.run()
            x, v, fx, fv = [list(q) for q in self.before.end[:2]] + [{k: list(q[k]) for k in FIVE} for q in self.before.end[2:]]
        else:
            x, v = ball(w), [0.0] * 9
            fx, fv = {k: list(w[k]) for k in FIVE}, {k: [0.0] * 3 for k in FIVE}
        marks, at = [], self.skip
        for h in self.holds:
            marks.append(at)
            at += h
        rounds = 6 if self["loop"] else 1
        shots, tilt = [], None
        for n in range(rounds * total * sub + 1):
            t = n / sub - (rounds - 1) * total
            if n % sub == 0 and round(t) in marks and t >= 0:
                w = self.want(t)
                now = {k: tuple(fx[k]) for k in FIVE}
                q = w["shake"] * (1 if len(shots) % 2 else -1)                              # a tremble, one drawing this way, one that way
                now["swing"] = tuple(a + q * b for a, b in zip(now["swing"], (1, -1, .8)))
                now["lag"] = tuple(a + q * b for a, b in zip(now["lag"], (-.6, .5, .7)))
                shots.append(dict(at=(x[0] + .0016 * q, x[1] - .0010 * q), turn=tuple(x[2:5]), lead=x[5], way=x[6], roll=x[7], eye=x[8] + .006 * q, state=w["state"], **now))
            if n == rounds * total * sub:
                break
            w = self.want(t % total if self["loop"] else t)
            go = ball(w)
            f, z = w["snap"] * TAU * 7.5 / 60, .62
            acc = [f * f * (g - a) - 2 * z * f * b for g, a, b in zip(go, x, v)]
            if n % sub == 0:                             # which way every fin can move, in this pose
                p = dict(at=(0, 0), turn=tuple(x[2:5]), lead=x[5], way=x[6], roll=x[7], **{k: tuple(fx[k]) for k in FIVE})
                tilt = [m.to_3x3() for _, m in orb.frames(p)[1]]
            pull = Vector((w["push"][0] - acc[0] * 420, 0, w["push"][1] - acc[1] * 420))
            for k in range(3):
                want = self.want((t - LATE[k]) % total) if self["loop"] else self.want(max(t - LATE[k], 0))
                b = TAU * BEAT[k] / 60
                turned = -(acc[2] * (1, -.5, -.5)[k] + acc[4] * (.4, -.6, .5)[k]) * .30     # the ball turns, the fins stay behind
                for c, hold, own, force in (("swing", b * b * w["stiff"], w["damp"], pull.dot(tilt[k] @ Vector((0, 0, -1)))),
                                            ("lag", b * b * 1.5 * w["stiff"], w["damp"] + .06, pull.dot(tilt[k] @ Vector((0, 1, 0))) * .45 + turned),
                                            ("twist", b * b * 1.8, w["damp"], pull.dot(tilt[k] @ Vector((0, 1, 0))) * .55),
                                            ("out", b * b * 2.4, .34, 0.0), ("long", b * b * 5.0, .5, 0.0)):
                    a = hold * (want[c][k] - fx[c][k]) - 2 * own * math.sqrt(max(hold, .02)) * fv[c][k] + force
                    fv[c][k] += a / sub
                    fx[c][k] += fv[c][k] / sub
                if fx["swing"][k] < -58 or fx["swing"][k] > 78:                             # it knocks against its stop
                    fx["swing"][k] = min(max(fx["swing"][k], -58), 78)
                    fv["swing"][k] *= -.35
            for i in range(9):
                v[i] += acc[i] / sub
                x[i] += v[i] / sub
        self.shots, self.end = shots, (x, v, fx, fv)


def idle(t):
    """It breathes: the fins open and close one after the other, the ball rocks under them, now and then the lens narrows."""
    u = TAU * t / 100
    return dict(swing=[3 + 8 * S(u - k * TAU / 3) for k in range(3)], out=[.010 + .012 * S(u - k * TAU / 3 - .5) for k in range(3)], lag=[3 * S(u * 2 + k) for k in range(3)],
                turn=(2.5 * S(u), 4 * S(u + 1), 0), way=-36 + 3 * S(u + 2.2), lead=54 + 3 * C(u), eye=.72 if 62 <= t < 67 else 1.0)


def flying(way):
    """Leaning into its flight; the wind of it holds the fins back and makes them flutter."""
    def wants(t):
        u = TAU * t / 30
        wind = way * (7.0 + 1.3 * S(u) + .8 * S(2 * u + 1))
        return dict(lead=46, turn=(-9 * way + 1.5 * S(u), 0, 0), swing=[-4 + 4 * S(2 * u + k * 2.1) for k in range(3)], twist=[4 * S(2 * u + k * 2.6) for k in range(3)], push=(-wind, .5 * S(u)), stiff=.9)
    return wants


def leave(t):
    """Into the wind: it tips over, and the fins are blown back one after the other."""
    return flying(1)(t - 16)


def leave_back(t):
    return flying(-1)(t - 16)


def brake(way):
    """It stops: the ball throws its weight against its flight, the fins fly on, past the ball, and swing home."""
    return lambda t: dict(turn=(12 * way if t < 5 else 0, 0, 0), push=(4.5 * way * ease(t, 0, 2) * ease(t, 4, 9, 1, 0), 0), at=(-.02 * way if t < 5 else 0, 0), damp=.22, snap=.9)


def opening(t):
    """A short breath in, then half open, one fin after the other, while the three of them turn out of the way of the line."""
    return dict(swing=-22 if t < 6 else 10, out=-.02 if t < 6 else .06, roll=-8 if t < 6 else 24, lead=58 if t < 6 else 52, eye=.70 if t < 6 else 1.12,
                shake=ease(t, 13, 21, 0, 1.2), damp=.30)


def locked(t):
    """Wide open with one crack, past the mark, a fin on either side of the line and one behind. Then it stands and trembles, more and more; just before it
    fires it draws in."""
    near = ease(t, 30, 38)
    c, s = C(math.radians(-36)), S(math.radians(-36))
    return dict(swing=12 - 17 * near, out=.17 - .10 * near, long=1.16 if t < 5 else 1.03, roll=49, lead=50, eye=(1.30 if t < 5 else 1.12) - .32 * near, at=(-c * .05 * near, -s * .05 * near),
                state="hot" if t >= 2 else "on", shake=ease(t, 13, 34, 1.2, 4.6) if t > 12 else 0, damp=.24, snap=1.25)


def fire(t):
    """The light tears out: the ball is thrown back along the line, the fins are blown open and whip after it."""
    c, s = C(math.radians(-36)), S(math.radians(-36))
    k = -.17 if t < 3 else -.10 * ease(t, 5, 14, 1, 0)
    return dict(at=(c * k, s * k), turn=(7 if t < 4 else 2, 0, 0), swing=52 if t < 5 else 12, out=.20 if t < 5 else .08, roll=49, lead=50, long=1.12 if t < 4 else 1.0, eye=1.42 if t < 4 else 1.05, state="hot", snap=1.7, stiff=1.3)


def cool(t):
    """Burnt out: nothing holds the fins any more, they fall and swing out, the ball sinks and hangs. Then one after the other they are pulled up again."""
    wake = [ease(t, 34 + 4 * k, 42 + 4 * k) for k in range(3)]
    slack = t < 35
    on = t >= 46 or 38 <= t < 40 or 42 <= t < 44
    return dict(at=(0, -.05 * ease(t, 2, 16) * ease(t, 36, 48, 1, 0)), turn=(ease(t, 3, 18, 0, 9) * ease(t, 36, 46, 1, 0), 0, 0), lead=ease(t, 2, 16, 50, 58) if slack else 54,
                way=ease(t, 2, 18, -36, -52) if slack else -36, roll=ease(t, 6, 30, 49, 0), swing=[-38 + 38 * w for w in wake], out=[-.02 + .02 * w for w in wake], eye=ease(t, 1, 8, 1.0, .74) if slack else 1.0,
                state="hot" if t < 5 else "on" if on else "dim", stiff=ease(t, 2, 6, 1, .30) if slack else 1.1, push=(0, -4.2 * ease(t, 1, 5) * ease(t, 34, 40, 1, 0)), damp=.20 if slack else .30)


def hurt(t):
    """The blow throws the ball over backwards; the fins stay where they were, then they come after it."""
    hit = t < 3
    return dict(turn=(-34 if hit else 0, -14 if hit else 0, -22 if hit else 0), at=(-.10 if hit else 0, .05 if hit else 0), swing=[(-26, 34, 20)[k] if hit else 0 for k in range(3)], out=.05 if hit else 0, eye=.6 if t < 9 else 1.0,
                state="dim" if 1 <= t < 4 else "on", long=1.06 if hit else 1.0, snap=1.5 if hit else .8, damp=.20)


def stagger(t):
    """Out of balance: it goes once right over, with its fins flung out, hangs crooked and sputters, and shakes itself straight again."""
    over = 372 * (1 - (1 - t / 24) ** 2.2) if t < 24 else ease(t, 24, 34, 372, 344) if t < 34 else ease(t, 48, 56, 344, 360)
    slack = 20 < t < 46
    on = not (3 <= t < 9 or 14 <= t < 18 or 24 <= t < 31 or 34 <= t < 36 or 39 <= t < 44)
    q = (1 if int(t) // 2 % 2 else -1) * (ease(t, 44, 48) * ease(t, 50, 58, 1, 0))
    return dict(turn=(-over, 26 * S(t * .16) * ease(t, 24, 48, 1, 0), 20 * S(t * .21 + 1) * ease(t, 24, 48, 1, 0) + 9 * q), swing=[(34, 18, 46)[k] if t < 18 else (-22 if slack else 0) for k in range(3)],
                out=.07 if t < 16 else 0, push=(0, -3.4 if slack else 0), stiff=.34 if slack else 1.0, lead=54, eye=.72 if t < 44 else 1.1 if t < 50 else 1.0, state="on" if on else "dim", snap=1.6 if t < 22 else 1.1, damp=.19)


def turning(t):
    """It looks round past the one who watches: from the other side to this one. The fins come after."""
    u = ease(t, 0, 11)
    return dict(way=-144 + 108 * u, roll=98 * (1 - u), lead=54 + 24 * S(math.pi * min(max(t / 11, 0), 1)), swing=-10 * S(math.pi * min(t / 9, 1)), eye=1.0, snap=1.6)


def notice(t):
    """It has seen her: the fins prick up, the lens goes wide, then it narrows."""
    return dict(swing=-14 if t < 3 else 24 if t < 9 else 0, out=.05 if 3 <= t < 9 else 0, eye=.7 if t < 3 else 1.32 if t < 10 else 1.0, lead=48, at=(0, .03 if 3 <= t < 9 else 0), damp=.27)


CLIPS = {c.name: c for c in (
    Clip("idle", [5] * 20, idle, loop=True),
    Clip("move", [3] * 10, flying(1), loop=True),
    Clip("back", [3] * 10, flying(-1), loop=True),
    Clip("turn", [2] * 8, turning, first=turning),
    Clip("notice", [2] * 9, notice),
    Clip("open", [2] * 11, opening),
)}
CLIPS["move_in"] = Clip("move_in", [2] * 8, leave)
CLIPS["back_in"] = Clip("back_in", [2] * 8, leave_back)
CLIPS["move_out"] = Clip("move_out", [2] * 10, brake(1), before=CLIPS["move"], skip=1)
CLIPS["back_out"] = Clip("back_out", [2] * 10, brake(-1), before=CLIPS["back"], skip=1)
CLIPS["locked"] = Clip("locked", [1, 1, 1, 1] + [2] * 18, locked, before=CLIPS["open"], skip=1)
CLIPS["fire"] = Clip("fire", [1, 1, 1, 1, 2, 2, 2, 2], fire, before=CLIPS["locked"], skip=1)
CLIPS["cool"] = Clip("cool", [2] * 9 + [3] * 12, cool, before=CLIPS["fire"])
CLIPS["hurt"] = Clip("hurt", [1, 1, 2, 2, 2, 2, 2, 2, 2, 2], hurt, skip=2)
CLIPS["stagger"] = Clip("stagger", [1, 1] + [2] * 17 + [3] * 8 + [2], stagger, skip=2)


class Parts(dict):
    """Not a motion: every part of it by itself, for art/chunks/orb.json."""

    def __init__(self, *poses):
        super().__init__(n=len(poses), dur=60, loop=False, f=lambda i: poses[i])


CLIPS["parts"] = Parts(dict(only="ball", state="dim"), dict(only="lens", lead=78, state="dim"), dict(only="fin0", swing=(16, 0, 0)), dict(only="fin1", swing=(0, 14, 0)), dict(only="fin2", swing=(0, 0, -24), twist=(0, 0, 10)))
# for art/clips.py: Clip("parts")
