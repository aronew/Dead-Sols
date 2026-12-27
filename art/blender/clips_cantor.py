"""The clips of the Relay Cantor. Nothing here is posed by hand: every clip only says what the machine wants to do, tick by tick, and what pushes it.
Panels, hose and the plates of its shell hang on springs and follow: a panel feels its root being pulled away, its tip lags and whips after it, it feathers
in the air while it moves; the hose drags behind both its ends. So parts lag, overshoot and settle, and every drawing is one moment of one motion.

Panels and lights are given in the order L (at the side of the hose), M (the middle one), R (ahead)."""
import math

import numpy as np

S, TAU = math.sin, math.tau
SIDES = (-1, 0, 1)
# calm: hanging shut, the two side panels folded in behind the middle one
CALM = dict(at=(0, 0), swing=0.0, nod=0.0, yaw=9.0, plug=0.0,
            spread=(4, 0, 4), lean=(0, 0, 0), tilt=(0, 0, 0), twist=(-24, 0, 24), out=(-.045, -.03, -.045), curl=(0, 0, 0),
            gape=0.0, size=1.0, ray=1.0, bars=1.0, lamp="on", light=("dim", "dim", "dim"),
            snap=1.0, stiff=1.0, damp=.34, limp=0.0, wind=0.0, sag=0.0, slack=1.0)
OWN = (3.3, 2.9, 3.6)                                   # how fast each panel swings by itself, a second
BODY = ("x", "z", "swing", "nod", "yaw", "plug")


def ease(t, a, b, x=0.0, y=1.0):
    """From x to y between the ticks a and b, softly at both ends."""
    u = min(max((t - a) / (b - a), 0.0), 1.0)
    return x + (y - x) * u * u * (3 - 2 * u)


def noise(t, k):
    """Between -1 and 1, never the same, and the same every time."""
    return (S(t * 1.7 + k * 2.1) + S(t * 2.9 + k * 4.7) + S(t * 4.3 + k * 1.3)) / 3


def beat(t, at, long):
    """A blow that dies away."""
    return math.exp(-(t - at) / long) if t >= at else 0.0


three = lambda v: tuple(v) if isinstance(v, (tuple, list)) else (v,) * 3


class Clip(dict):
    """holds: how many ticks every drawing stays. wants(t): what it wants at tick t, in the words of CALM:
      at, swing (lower end ahead), nod (looks up), yaw (turned ahead), plug      the body
      spread (how far each panel is opened), lean (all of it turned ahead), tilt, twist, out, curl     the panels, see cantor.REST
      gape    how far the plates of the shell are lifted, one number or seven
      size, ray, bars, lamp, light     the lamp, its rays, the bars on the panels
      snap, stiff, damp     how firmly body and panels are held, and how soon they are still
      limp    0 to 1: nothing holds the panels, they only hang;  wind, sag: what pushes hose and panels ahead (or back) and down;  slack: how loose the hose is
    kicks: {tick: {name: push}}, sudden pushes. before: the clip it follows, whose end it takes over. into: the clip that follows; from the tick `melt` on it
    already wants what that one wants, so the two join. skip: so many ticks have gone by at the first drawing, for a blow must show at once.
    glide: over so many ticks at its end what still swings is led into the first drawing of the clip that follows, so nothing jumps there."""

    def __init__(self, name, holds, wants, loop=False, before=None, into=None, melt=0, kicks=None, skip=0, glide=0):
        super().__init__(n=len(holds), dur=list(holds), loop=loop, f=self.drawing)
        self.name, self.holds, self.wants, self.before, self.into, self.melt, self.kicks, self.skip = name, holds, wants, before, into, melt, kicks or {}, skip
        self.glide = glide
        self.total = sum(holds) + skip
        self.shots = self.end = self.start = None

    def drawing(self, i):
        if self.shots is None:
            self.run()
        return self.shots[i]

    def want(self, t):
        if self["loop"]:
            t %= self.total
        t = max(t, 0)
        w = dict(CALM)
        if self.into and t >= self.melt:
            w = self.into.want(t - self.total)
            if t < self.melt + 8:                        # the change takes a moment
                u = ease(t, self.melt, self.melt + 8)
                old = dict(CALM)
                old.update(self.wants(t))
                w = {k: mix(old[k], w[k], u) for k in w}
        else:
            w.update(self.wants(t))
        for k in ("spread", "lean", "tilt", "twist", "out", "curl"):
            w[k] = three(w[k])
        g = w["gape"]
        w["gape"] = tuple(g) if isinstance(g, (tuple, list)) else (g,) * 7
        return w

    def run(self):
        import cantor
        n_ = cantor.NODES
        # the hose swings as a string does: in one belly, in two, in three
        where = np.linspace(0, 1, n_)
        bows = np.array([np.sin(m * math.pi * where) * np.sin(math.pi * where) ** .35 for m in (1, 2, 3)])
        own = np.array([1.75, 3.3, 5.2]) * TAU / 60
        still = np.array([.15, .19, .24])
        sub = 4
        body = lambda w: np.array([w["at"][0], w["at"][1], w["swing"], w["nod"], w["yaw"], w["plug"]], float)
        angle = lambda w, swing: np.array([swing + w["lean"][k] + SIDES[k] * w["spread"][k] for k in range(3)], float)
        frame = lambda b, a, e: cantor.frames(dict(cantor.REST, at=(b[0], b[1]), swing=b[2], nod=b[3], yaw=b[4], plug=b[5], ang=tuple(a), tilt=tuple(e["tilt"]), twist=tuple(e["twist"]), out=tuple(e["out"])))
        w = self.want(self.start_at() if self["loop"] else 0)
        if self.before is not None:
            if self.before.end is None:
                self.before.run()
            b, bv, a, av, e, ev, h, hv = [q.copy() if isinstance(q, np.ndarray) else {k: v.copy() for k, v in q.items()} for q in self.before.end]
        else:
            b, bv = body(w), np.zeros(6)
            a, av = angle(w, b[2]), np.zeros(3)
            e = dict(tilt=np.array(w["tilt"], float), twist=np.array(w["twist"], float), out=np.array(w["out"], float), curl=np.array(w["curl"], float), bend=np.zeros(3), gape=np.array(w["gape"], float), lamp=np.array([w["size"], w["ray"]], float))
            ev = {k: np.zeros_like(v) for k, v in e.items()}
            h, hv = np.zeros((3, 3)), np.zeros((3, 3))
        lies = lambda M, h: np.array([tuple(q) for q in cantor.hose_rest(M)]) + (h.T @ bows).T
        lay = None
        marks, t0 = [], self.skip
        for q in self.holds:
            marks.append(t0)
            t0 += q
        rounds = max(4, math.ceil(500 / self.total)) if self["loop"] else 1
        shots, past = [], None
        end = rounds * self.total
        for n in range(end * sub + 1):
            t = n / sub - (rounds - 1) * self.total
            if n % sub == 0 and t >= 0 and round(t) in marks:
                w = self.want(t)
                bars = w["bars"]
                shots.append(dict(at=(b[0], b[1]), swing=b[2], nod=b[3], yaw=b[4], plug=b[5], ang=tuple(a), tilt=tuple(e["tilt"]), twist=tuple(e["twist"]), out=tuple(e["out"]), bend=tuple(e["bend"]), curl=tuple(e["curl"]),
                                  gape=tuple(e["gape"]), size=float(e["lamp"][0]), ray=float(e["lamp"][1]), lamp=w["lamp"], light=w["light"], bars=bars if isinstance(bars, (tuple, list)) else ((bars,) * 4,) * 3, hose=[tuple(q) for q in lies(frame(b, a, e), h)]))
            if n == end * sub:
                break
            if n % sub == 0:
                for name, push in (self.kicks.get(int(t % self.total) if self["loop"] else int(t)) or {}).items():
                    if name in BODY:
                        bv[BODY.index(name)] += push
                    elif name == "ang":
                        av += np.array(push, float)
                    else:
                        ev[name] += np.array(push, float)
            w = self.want(t)
            # the body
            f = 3.4 * w["snap"] * TAU / 60
            bv += (f * f * (body(w) - b) - 2 * .62 * f * bv) / sub
            b = b + bv / sub
            M = frame(b, a, e)
            roots = np.array([tuple(M["body"] @ cantor.ROOT[k]) for k in "LMR"])
            if past is None:
                past = [roots, np.zeros_like(roots)]
            v = (roots - past[0]) * sub
            pull = (v - past[1]) * sub if n > 1 else np.zeros_like(v)
            past = [roots, v]
            # the panels
            r = np.radians(a)
            go = angle(w, b[2])
            for k in range(3):
                f = OWN[k] * w["stiff"] * TAU / 60
                lag = -88 * (1.15 - .75 * w["limp"]) * (pull[k, 0] * math.cos(r[k]) + pull[k, 2] * S(r[k])) + w["wind"] * 1.0 * math.cos(r[k])
                hang = (1.7 * TAU / 60) ** 2 * (-57.3 * S(r[k]))                 # its own weight
                held = f * f * (go[k] - a[k])
                acc = held * (1 - w["limp"]) + hang * w["limp"] + lag - 2 * (w["damp"] * f * (1 - w["limp"]) + .024 * w["limp"]) * av[k]
                av[k] += acc / sub
                a[k] += av[k] / sub
                over = a[k] - b[2] - max(min(a[k] - b[2], 96), -96)          # further than that it cannot turn at its root: it knocks and comes back
                if over:
                    a[k] -= over
                    av[k] = bv[2] - .25 * (av[k] - bv[2])
            for name, f, z, to in (("tilt", 3.2, .36, np.array(w["tilt"])), ("twist", 3.4, .34, np.array(w["twist"]) - np.clip(av, -14, 14) * (3.2 - 2.2 * w["limp"])), ("out", 5.5, .45, np.array(w["out"])), ("curl", 3.6, .32, np.array(w["curl"])),
                                   ("bend", 4.6, .27, -np.clip(av, -14, 14) * 2.1), ("gape", 9.0, .22, np.array(w["gape"])), ("lamp", 6.0, .36, np.array([w["size"], w["ray"]]))):
                f *= TAU / 60
                ev[name] += (f * f * (to - e[name]) - 2 * z * f * ev[name]) / sub
                e[name] = e[name] + ev[name] / sub
            low = e["gape"] < 0                              # a plate knocks back onto the shell
            e["gape"][low] = 0
            ev["gape"][low] *= -.3
            # the hose
            T = np.array([tuple(q) for q in cantor.hose_rest(M)])
            if lay is None:
                lay = [T, np.zeros_like(T)]
            v = (T - lay[0]) * sub
            jerk = v - lay[1] if n > 1 else np.zeros_like(v)               # its two ends are pulled along; the rest stays where it was
            lay = [T, v]
            hv -= 2 * (bows @ jerk) / n_ * np.array([1.0, .8, .6])[:, None]
            f = own * w["slack"]
            push = np.zeros((3, 3))
            push[0] = (w["wind"] * .0038, 0, -w["sag"] * .0022)
            hv += (-(f * f)[:, None] * h - 2 * (still * f)[:, None] * hv + push) / sub
            h = h + hv / sub
            big = np.abs(h).max()
            if big > .30:
                h, hv = h * .30 / big, hv * .8
        if self.glide:
            if self.into.shots is None:
                self.into.run()
            to = self.into.shots[0]
            for n, t in enumerate(marks):
                u = ease(t, end - self.glide, end)
                if u > 0:
                    shots[n] = {k: v if k in ("lamp", "light") else mix(v, to[k], u) for k, v in shots[n].items()}
        self.shots, self.end = shots, (b, bv, a, av, e, ev, h, hv)

    def start_at(self):
        return 0


def mix(a, b, u):
    if isinstance(a, str) or isinstance(b, str):
        return b
    if isinstance(a, (tuple, list)) or isinstance(b, (tuple, list)):
        n = len(a) if isinstance(a, (tuple, list)) else len(b)
        A = a if isinstance(a, (tuple, list)) else (a,) * n
        B = b if isinstance(b, (tuple, list)) else (b,) * n
        return tuple(mix(p, q, u) for p, q in zip(A, B))
    return a + (b - a) * u


def score(t, loud, long=100):
    """The bars on the panels, like the notes of what it sings: how far each of them reaches."""
    u = TAU * t / long
    bar = lambda p, k: max(.18, min(1.0, 1 - loud * (.5 + .5 * S(u * (2 + (k * 7 + p * 3) % 3) + k * 1.9 + p * 2.3))))
    return tuple(tuple(bar(p, k) for k in range((4, 3, 4)[p])) for p in range(3))


def running(t, long):
    """A note runs down the panels, from the hub to the ends: one bar after the other burns bright, on the middle panel a moment later."""
    q = (t % long) / long
    return tuple(tuple("hot" if 0 <= (q - .06 * (p == 1) - .09 * k) % 1 < .16 else "on" for k in range((4, 3, 4)[p])) for p in range(3))


def idle(t):
    """It hangs and hums: a slow sway on an eight, the shut panels breathe one after the other like gills."""
    u = TAU * t / 120
    gill = [.5 + .5 * S(2 * u - 1.25 * k) for k in range(3)]
    return dict(at=(.045 * S(u - .5), .030 * S(2 * u + .9)), swing=4.2 * S(u), nod=2.5 * S(2 * u + .4), yaw=8 + 7 * S(u - 1.0), spread=(1.5 + 6 * gill[0], 0, 1.5 + 6 * gill[2]), lean=(0, 2.5 * S(u - .8), 0),
                tilt=(0, 5 * gill[1], 0), curl=(0, 4 * gill[1], 0), gape=.004 + .005 * gill[1], size=.96 + .10 * gill[1], ray=.86 + .20 * gill[1], bars=score(t, .35, 120))


def flying(way):
    """Leaning into its flight: everything under it and the hose stream behind."""
    def wants(t):
        u = TAU * t / 48
        return dict(at=(0, .018 * S(2 * u)), swing=way * (-11 + 1.8 * S(u)), nod=-3 + 1.5 * S(2 * u), yaw=16 if way > 0 else 2, spread=[9 + 3.5 * S(u - .9 * k) for k in range(3)], lean=[-way * (8 + 4 * S(u - .8 * k)) for k in range(3)],
                    twist=(-24 + 8 * S(2 * u), 7 * S(u + 1), (8 if way > 0 else 24) + 5 * S(2 * u + 2)), tilt=(0, 3 * S(2 * u), 0), wind=-way * (.55 + .75 * S(2 * u)), slack=.95, gape=.003, bars=score(t, .35, 48), size=1.0, ray=.95)
    return wants


def turning(t):
    """It spins once round itself, and looks the other way: the panels fly out like a skirt, the hose comes round the back after it."""
    u = ease(t, -3, 15)
    fast = math.exp(-((t - 6) / 4.5) ** 2)
    return dict(yaw=-378 + 387 * u, plug=180 * (1 - ease(t, 0, 13)), at=(0, .05 * fast), spread=4 + 32 * fast, twist=(-24 - 10 * fast, -14 * fast, 24 - 26 * fast), swing=-4 * fast, nod=4 * fast, out=(-.045 + .06 * fast, -.03, -.045 + .06 * fast), snap=2.6, stiff=1.25, slack=1.15)


def notice(t):
    """It has heard her: draws itself up, the three panels prick one after the other, the lamp goes wide."""
    up = 3 <= t < 13
    flick = [16 if 3 + 2 * k <= t < 9 + 2 * k else 0 for k in (2, 1, 0)]
    return dict(at=(0, -.03 if t < 3 else .05 if up else 0), nod=-5 if t < 3 else 8 if up else 0, yaw=14 if t >= 3 else 6, spread=(4 + flick[0], 0, 4 + flick[2]), tilt=(0, flick[1], 0), size=.75 if t < 3 else 1.28 if t < 12 else 1.0, ray=.7 if t < 3 else 1.12 if t < 12 else .95,
                gape=.0 if t < 3 else .020 if up else .004, light=("on", "on", "on") if 5 <= t < 14 else ("dim",) * 3, snap=1.6, stiff=1.3, bars=score(t, .35, 120))


WIDE = (50, 0, 50)


def opening(t):
    """A breath in: it bows and presses its panels together. Then they open like a hand, one after the other, each past its mark and back; the shell
    lifts, and with the last one the lamp goes white."""
    r, m, l = t >= 7, t >= 11, t >= 14
    if t < 6:
        return dict(at=(0, -.11), nod=-19, yaw=9, swing=1.5, spread=(0, 0, 0), twist=(-30, 0, 30), out=(-.11, -.095, -.11), size=.66, ray=.55, gape=0.0, snap=1.35, stiff=1.6, damp=.5)
    lit = lambda k, on: "hot" if t >= 18 else "on" if on else "dim"
    return dict(at=(-.02 if r and not l else 0, .055 if t < 20 else .02), nod=7 if t < 17 else 2, yaw=14 if not l else 7, swing=-5.5 if r and not l else 4.0 if l and t < 21 else 0,
                spread=(WIDE[0] + 4 if l else 1, 0, WIDE[2] + 4 if r else 1), tilt=(0, 17 if m and t < 18 else 8 if m else 0, 0), curl=(14 if l else 0, 20 if m and t < 18 else 8 if m else 0, 14 if r else 0),
                twist=(0 if l else -30, 0, 0 if r else 30), out=(.02 if l else -.10, .0 if m else -.085, .02 if r else -.10), gape=(.012 if t < 14 else .040), size=.80 if t < 15 else 1.42 if t < 22 else 1.2, ray=.75 if t < 15 else 1.12,
                lamp="hot" if t >= 15 else "on", light=(lit(0, l), lit(1, m), lit(2, r)), bars=score(t - 30, .5) if t >= 18 else 1.0, snap=1.5, stiff=1.45, damp=.40)


def singing(t):
    """It sings, and what it sings stands on its panels as bars of light. Two long notes in a round: with each the shell opens, the lamp grows and the panels
    lift like arms; between them it sinks a little."""
    u = TAU * t / 100
    note = .5 + .5 * S(2 * u - .9)
    note = note * note * (3 - 2 * note)
    return dict(at=(.030 * S(u), .034 * (note - .5)), swing=2.6 * S(u + .3), nod=1 + 4 * note, yaw=8 + 7 * S(u - .8), spread=(WIDE[0] - 3 + 7 * note, 0, WIDE[2] - 3 + 7 * (.5 + .5 * S(2 * u - 1.5))), lean=(0, 3 * S(u - .5), 0),
                tilt=(2 + 6 * note, 6 + 9 * (.5 + .5 * S(2 * u - 2.0)), 2 + 6 * note), curl=(8 + 8 * note, 6 + 9 * note, 8 + 8 * note), twist=(4 * S(2 * u), 5 * S(u), -4 * S(2 * u)), out=(.01 + .02 * note, 0, .01 + .02 * note),
                gape=.010 + .026 * note, size=1.04 + .24 * note, ray=.98 + .16 * note, lamp="hot", light=running(t + 12, 50), bars=score(t, .55), stiff=1.0, damp=.42)


def shutting(t):
    """The last note: it lifts once more, then folds its hand from the hose forwards, quietly, each panel with a little bounce."""
    l, m, r = t >= 5, t >= 9, t >= 13
    dark = lambda on: "dim" if on else "on"
    return dict(at=(0, .03 if t < 5 else -.03 if t < 20 else 0), nod=5 if t < 5 else -4 if t < 20 else 0, yaw=9, swing=-2.5 if l and not r else 2.5 if r and t < 19 else 0, spread=(4 if l else 57, 0, 4 if r else 57), tilt=(0, 14 if t < 9 else 0, 0), curl=(12 if not l else 0, 10 if not m else 0, 12 if not r else 0),
                twist=(-24 if l else 0, 0, 24 if r else 0), out=(-.045 if l else .02, -.03 if m else .01, -.045 if r else .02), gape=.03 if t < 5 else .004, size=1.2 if t < 5 else .86 if t < 18 else 1.0, ray=1.1 if t < 5 else .8 if t < 18 else .95,
                lamp="hot" if t < 6 else "on", light=(dark(l), dark(m), dark(r)), bars=score(t, .4), stiff=1.15, damp=.36, snap=1.1)


def hurt(t):
    """The blow throws the egg back and tears the hand wide open. Then it claps shut in the wrong order: the middle one first and too far, the front one across it,
    and the last one finds no room, rattles, and slams in when the others give way."""
    hit = t < 4
    jam = 13 <= t < 23
    q = 1 if int(t) // 2 % 2 else -1
    if hit:
        return dict(at=(-.20, .07), swing=22, nod=16, yaw=-14, spread=(66, 0, 74), lean=(0, 26, 0), tilt=(10, 34, -14), curl=(22, 30, -20), twist=(20, -30, 34), out=(.05, .03, .05), gape=(.10, .03, .06, .09, .02, .07, .03), size=.6, ray=.5, lamp="dim", light=("dim", "on", "dim"),
                    snap=2.3, stiff=2.0, damp=.4, bars=1.0)
    return dict(at=(0, 0), swing=0, nod=-3 if t < 18 else 0, yaw=9, spread=(4 if t >= 23 else 36 + 6 * q if jam else 40, 0, 4 if t >= 21 else -27 if t >= 7 else 62), lean=(0, -15 if t < 11 else 2 if t < 21 else 0, 0), tilt=(0, 8 if 7 <= t < 21 else 0, -5 if 7 <= t < 21 else 0),
                twist=(-24 if t >= 23 else 12 * q if jam else 0, 0, 24 if t >= 21 else 6), out=(-.045 if t >= 23 else .03, -.03, -.045 if t >= 8 else .03), gape=[(.012 + .012 * noise(t, k)) if t < 24 else .004 for k in range(7)], size=.7 if t < 16 else 1.0, ray=.6 if t < 16 else .92,
                lamp="dim" if t < 7 or 10 <= t < 14 or 17 <= t < 19 else "on", light=("dim",) * 3, bars=score(t, .5), snap=.62, stiff=1.5, damp=.30)


def stagger(t):
    """Out of balance: it goes over on its side, nothing holds panels and hose any more, it swings like something hung on a nail and sputters. Then the lamp
    catches, it jerks itself straight and gathers its panels in."""
    if t < 5:
        return dict(at=(-.30, -.05), swing=78, nod=20, yaw=-30, spread=(60, 0, 50), lean=(0, 30, 0), tilt=(20, 30, -20), curl=(20, 24, -20), twist=(20, -30, 30), out=.04, gape=(.11, .04, .07, .10, .03, .08, .04), size=.6, ray=.4, lamp="dim", snap=1.7, stiff=1.6)
    wake = t >= 62
    if not wake:
        s = 76 * math.cos((t - 5) * TAU / 48) * math.exp(-(t - 5) / 36)
        on = not (t < 12 or 17 <= t < 22 or 25 <= t < 34 or 38 <= t < 40 or 45 <= t < 57)
        return dict(at=(-.55 * S(math.radians(s)), -.16 * ease(t, 4, 24) - .1 * (1 - math.cos(math.radians(s)))), swing=s, nod=10 * S(t * .13), yaw=9 + 34 * S(t * .085 + 2.6) * ease(t, 60, 20), limp=.93, tilt=(6, 10, -4), curl=(8, 12, 4), twist=(-12, 8, 20), out=.03, sag=1.4, slack=.62,
                    gape=(.02, .012, .012, .05, .012, .012, .012), size=.72, ray=.5, lamp="on" if on else "dim", light=("dim",) * 3, bars=.45, snap=1.5)
    k = [t >= 65, t >= 68, t >= 71]
    return dict(at=(0, .07 if t < 71 else 0), nod=9 if t < 70 else 0, yaw=9, size=1.35 if t < 70 else 1.0, ray=1.1 if t < 70 else .95, gape=.024 if t < 68 else .004, spread=(4 if k[0] else 24, 0, 4 if k[2] else 24), snap=1.7, stiff=1.5, damp=.34, lamp="on", bars=score(t, .35, 120))


CLIPS = {c.name: c for c in (
    Clip("idle", [5] * 24, idle, loop=True),
    Clip("move", [4] * 12, flying(1), loop=True),
    Clip("back", [4] * 12, flying(-1), loop=True),
    Clip("held", [4] * 25, singing, loop=True),
)}
CLIPS["turn"] = Clip("turn", [2] * 9 + [3, 3], turning, into=CLIPS["idle"], melt=16, glide=12)
CLIPS["notice"] = Clip("notice", [2] * 7 + [3, 3], notice, before=None, into=CLIPS["idle"], melt=14, glide=9)
CLIPS["open"] = Clip("open", [2, 2, 2, 1, 1, 1, 1, 1, 1, 1, 1, 2, 2, 2, 2, 2, 3, 3], opening, before=CLIPS["idle"], into=CLIPS["held"], melt=22, glide=11)
CLIPS["shut"] = Clip("shut", [2] * 12 + [3] * 4, shutting, before=CLIPS["held"], into=CLIPS["idle"], melt=22)
CLIPS["hurt"] = Clip("hurt", [1, 1, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 3, 3, 3, 3], hurt, before=CLIPS["held"], into=CLIPS["idle"], melt=30, skip=3, glide=16, kicks={9: dict(swing=-2.2, x=-.008, gape=(.012, .006, .010, .0, .012, .004, .008)), 23: dict(swing=1.5, x=.010, z=-.006, gape=(.004, .012, .006, .010, .004, .010, .006)), 26: dict(swing=-1.0)})
CLIPS["stagger"] = Clip("stagger", [1, 1, 2, 2, 2, 2] + [3] * 18 + [2] * 6 + [3, 3], stagger, before=CLIPS["held"], into=CLIPS["idle"], melt=74, skip=3)


class Parts(dict):
    """Not a motion: every part of it by itself, for art/chunks/cantor.json."""

    def __init__(self, *poses):
        super().__init__(n=len(poses), dur=60, loop=False, f=lambda i: poses[i])


CLIPS["parts"] = Parts(dict(only="egg", yaw=8), dict(only="lamp", yaw=8, size=1.15), *(dict(only=k, light=("dim",) * 3, bend=(6, 5, -6), curl=(8, 6, 8)) for k in "LMR"), dict(only="hose"))
# for art/clips.py: Clip("parts")
