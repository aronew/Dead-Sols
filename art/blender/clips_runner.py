"""How the Sweep Runner moves. Sixty ticks are a second; every clip says how long each drawing is held.

A clip gives some of the pose's numbers (runner.REST) at certain ticks. Between them they run along a curve; whatever is in
SOFT then hangs on a spring behind that curve, so heavy parts start late, swing past and settle. loop: the last drawing leads
into the first. also(t): what is easier said as a formula, added on top.
"""
import math

CLIPS = {}
YAW = 46                                                   # how it stands: as in the drawing, turned a little more to the side
SOFT = dict(pitch=(6.5, .42), bz=(7.0, .42), head=(6.0, .38), hyaw=(6.0, .50), roll=(5.0, .40), camber=(9, .5), camberN=(9, .5), camberF=(8, .5),
            flapF=(5.0, .32), flapN=(6, .4), reach=(7, .45), hroll=(5, .4))         # swings a second, and how soon that dies
CURVES = dict(lin=lambda u: u, soft=lambda u: u * u * (3 - 2 * u), slow=lambda u: u ** 2.2, fast=lambda u: 1 - (1 - u) ** 2.6, snap=lambda u: 1 - (1 - u) ** 5, jump=lambda u: 1.0)


def at(keys, t):
    """keys: [(tick, value, curve that leads there), ...]"""
    if t <= keys[0][0]:
        return keys[0][1]
    for a, b in zip(keys, keys[1:]):
        if t < b[0]:
            u = (t - a[0]) / (b[0] - a[0])
            return a[1] + (b[1] - a[1]) * CURVES[b[2] if len(b) > 2 else "soft"](u)
    return keys[-1][1]


def Clip(name, held, loop=False, also=None, soft=None, says=None, **keys):
    """held: ticks of each drawing. keys: a number, or keys as in at(). says: {what is not a number: [(from tick, value), ...]}"""
    soft = dict(SOFT, **(soft or {}))
    starts = [sum(held[:i]) for i in range(len(held))]
    state, out, n = {}, [], 8
    keys = {k: v if isinstance(v, list) else [(0, v)] for k, v in keys.items()}
    for k, v in keys.items():
        state[k] = [at(v, 0), 0.0]
    step = 0
    for i, t0 in enumerate(starts):
        while step < t0 * n:                               # the springs live between the drawings too
            t = step / n
            for k, v in keys.items():
                aim = at(v, t)
                if k in soft and len(v) > 1:
                    w, z = math.tau * soft[k][0] / 60, soft[k][1]
                    s = state[k]
                    s[1] += ((aim - s[0]) * w * w - 2 * z * w * s[1]) / n
                    s[0] += s[1] / n
                else:
                    state[k][0] = aim
            step += 1
        p = {k: (state[k][0] if k in soft and len(v) > 1 else at(v, t0)) for k, v in keys.items()}
        for k, v in (also(t0) if also else {}).items():
            p[k] = p.get(k, 0) + v
        for k, v in (says or {}).items():
            p[k] = [w for t, w in v if t <= t0][-1]
        out.append({k: (round(v, 4) if isinstance(v, float) else v) for k, v in p.items()})
    CLIPS[name] = dict(n=len(held), dur=list(held), loop=loop, f=lambda i: out[i])


wave = lambda t, long, shift=0.0: math.sin(math.tau * (t / long + shift))

# ---------------------------------------------------------------- standing: it breathes, looks at you, listens behind it
Clip("idle", [11, 11, 11, 11, 2, 2, 3, 4, 10, 9, 9, 9, 2, 2, 3, 9, 8, 9, 3, 3, 4, 8, 8, 9], loop=True, yaw=YAW,
     also=lambda t: dict(bz=.026 * wave(t, 80), pitch=2.2 * wave(t, 80, .12), head=-2.2 * wave(t, 80, .02), camberN=.8 * wave(t, 160), camberF=-.8 * wave(t, 160)),
     hyaw=[(0, 0), (43, 0), (47, -30, "fast"), (91, -30), (96, 15, "fast"), (124, 15), (130, 0)],
     head=[(0, 0), (43, 0), (47, -7, "fast"), (91, -7), (96, -17, "fast"), (124, -17), (130, 0)],
     hroll=[(0, 0), (43, 0), (47, -8, "fast"), (91, -8), (96, 7, "fast"), (124, 7), (130, 0)],
     roll=[(0, 0), (43, 0), (49, 3), (91, 3), (98, -2.5), (124, -2.5), (132, 0)],
     spin=[(0, 0), (44, 0), (50, 5), (91, 5), (98, -4), (124, -4), (134, 0)])

# ---------------------------------------------------------------- rolling: half a turn of the rings, 2.32 cells
Clip("walk", [3] * 16, loop=True, yaw=44, spin=[(0, 0), (48, 180, "lin")], pitch=3.0, reach=.02,
     also=lambda t: dict(bz=.016 * wave(t, 24), pitch=1.5 * wave(t, 48, .1), roll=2.2 * wave(t, 48, .3), head=-1.8 * wave(t, 48, .02), hyaw=5 * wave(t, 48, .45),
                         camberN=1.8 * wave(t, 48), camberF=1.8 * wave(t, 48, .38), liftN=.012 * (1 + wave(t, 24, .2)), liftF=.012 * (1 + wave(t, 24, .6))))

# ---------------------------------------------------------------- turning on the spot, past the viewer: the head goes first, the rings run against each other
Clip("turn", [2, 2, 2, 2, 2, 2, 2, 2, 3, 3], yaw=[(0, YAW), (3, YAW - 5), (11, 112, "soft"), (16, 140, "fast"), (20, 180 - YAW)],
     hyaw=[(0, 0), (4, -46, "fast"), (9, -30), (14, 0)], head=[(0, 0), (4, -10), (12, -4), (16, 0)], hroll=[(0, 0), (6, -9), (13, 0)],
     bz=[(0, 0), (3, -.05), (8, .05), (13, -.05), (17, 0)], pitch=[(0, 0), (4, 4), (9, -5), (13, 3), (17, 1)], bank=[(0, 0), (8, 3.5), (14, -4), (19, 0)],
     camber=[(0, 0), (7, 6), (13, -4), (18, 0)], spinN=[(0, 0), (3, 8), (19, -180, "soft")], spinF=[(0, 0), (3, -8), (19, 180, "soft")])

# ---------------------------------------------------------------- the warning, 48 ticks. It lifts, slams its rings into the floor, and looks down along the lane (14: the lane stands)
Clip("brace", [2, 2, 2, 2, 2, 2, 2, 3, 3, 3, 3], yaw=[(0, YAW), (3, YAW + 3), (8, 42), (26, 41)],
     pitch=[(0, 0), (2, -14, "snap"), (5, -12), (6, 18, "snap"), (11, 11), (26, 12)], bz=[(0, 0), (3, .10, "fast"), (5, .10), (6, -.10, "snap"), (11, -.05), (26, -.06)],
     head=[(0, 0), (3, -20, "fast"), (7, -18), (9, 2, "snap"), (14, -5), (15, 1, "snap"), (26, -1)], reach=[(0, 0), (4, -.05), (9, .08, "fast"), (26, .05)],
     bx=[(0, 0), (3, -.07, "fast"), (8, .08, "fast"), (26, .05)], camber=[(0, 0), (3, 6, "fast"), (5, 6), (6, -16, "snap"), (12, -11), (26, -11)],
     wide=[(0, 0), (4, -.04), (7, .10, "fast"), (26, .08)], squash=[(0, 0), (5, 0), (7, .06, "fast"), (12, 0)], hop=[(0, 0), (4, .045, "fast"), (6, 0, "slow")],
     spin=[(0, 0), (4, -16, "fast"), (6, -16), (12, -8), (26, 96, "slow")], says=dict(lamp=[(0, "glow"), (15, "hot"), (18, "glow")]))

# the lamp flares (glint and sound), the head snaps down, the rings race on the spot; then the whole machine draws back
Clip("tilt", [2, 2, 2, 2, 2, 3, 3, 3, 3], yaw=[(0, 41), (22, 38)], pitch=[(0, 12), (2, 16, "snap"), (8, 12), (13, 12), (20, 8)], bz=[(0, -.06), (2, -.085), (8, -.06), (13, -.06), (20, -.12)],
     head=[(0, -1), (1, 15, "snap"), (6, 7), (13, 8), (20, 3)], reach=[(0, .05), (2, .11, "snap"), (12, .08), (20, -.03)], bx=[(0, .05), (3, .07), (12, .04), (20, -.16)],
     camber=[(0, -11), (13, -12), (20, -8)], wide=[(0, .08), (13, .09), (20, .05)], lean=[(0, 0), (12, 0), (20, -.13)], slant=[(0, 0), (13, 0), (20, -.04)], sx=[(0, 1), (13, 1), (20, .96)],
     spin=[(0, 76), (22, 476, "lin")], says=dict(lamp=[(0, "hot")], race=[(0, False), (4, True)]),
     also=lambda t: dict(bz=.008 * (-1) ** int(t / 2.4), bx=.007 * (-1) ** int(t / 2.4 + .5), pitch=.7 * (-1) ** int(t / 2.4)))

# ---------------------------------------------------------------- the charge: three drawings to get going, then six that go round
Clip("launch", [2, 2, 2], yaw=[(0, 34), (6, 34)], pitch=[(0, -3), (4, 7)], bz=[(0, -.04), (5, -.08)], head=[(0, -18), (4, -12)], reach=[(0, .20), (5, .12)], bx=[(0, .20), (5, .10)],
     lean=[(0, .24), (5, .11)], slant=[(0, .10), (5, .04)], sx=[(0, 1.20), (5, 1.05)], sz=[(0, .90), (5, .97)], camber=[(0, 2), (5, -3)], spin=[(0, 0), (6, 90, "lin")],
     says=dict(lamp=[(0, "hot")], race=[(0, True)], trail=[(0, 3), (2, 1), (4, 2)]))
Clip("charge", [2] * 6, loop=True, yaw=34, pitch=8.0, bz=-.08, head=-12.0, reach=.12, bx=.10, lean=.11, slant=.04, sx=1.05, sz=.97, camber=-3.0, spin=[(0, 0), (12, 180, "lin")],
     also=lambda t: dict(bz=.012 * wave(t, 4, .1), pitch=1.4 * wave(t, 6), head=1.6 * wave(t, 6, .3), roll=1.8 * wave(t, 12), camberN=2.6 * wave(t, 6, .2), camberF=2.6 * wave(t, 6, .7), lean=.012 * wave(t, 4)),
     says=dict(lamp=[(0, "hot")], race=[(0, True)], trail=[(0, 1), (2, 2), (4, 3), (6, 1), (8, 2), (10, 3)]))

# ---------------------------------------------------------------- braking, 50: the rings lock, it swings round broadside and slides, rocks over the leading ring, drops back
Clip("brake", [2, 2, 2, 2, 3, 4, 5, 4, 3, 3, 3, 3, 3, 3, 3, 5], yaw=[(0, 34), (2, 40), (8, 83, "soft"), (13, 75), (24, 77), (33, 73), (45, YAW)],
     bank=[(0, 0), (2, 5, "fast"), (7, -11, "soft"), (13, -7), (22, -6), (28, 13, "fast"), (33, -4, "slow"), (37, 2.5), (42, 0)],
     pitch=[(0, 8), (2, 18, "snap"), (8, -14), (24, -10), (28, 9, "fast"), (34, -5), (44, 0)], bz=[(0, -.08), (3, -.12), (9, .02), (24, 0), (28, .06), (33, -.12, "fast"), (40, 0)],
     hyaw=[(0, 0), (6, 40, "fast"), (12, 26), (22, 10), (32, 0)], head=[(0, -12), (3, 8, "fast"), (10, -16), (22, -8), (28, 14), (35, 8), (43, 0)], reach=[(0, .12), (3, .16), (9, -.02), (28, .05), (36, 0)],
     bx=[(0, .10), (3, .16, "fast"), (9, 0), (27, .05), (34, 0)], roll=[(0, 0), (8, -7), (22, -5), (28, 10), (35, -4), (42, 0)],
     lean=[(0, .11), (3, -.10, "fast"), (9, 0)], sx=[(0, 1.05), (3, .95), (8, 1)], camberN=[(0, -3), (7, -9), (24, -7), (29, 6), (36, 0)], camberF=[(0, -3), (7, 8), (24, 6), (29, -7), (36, 0)],
     spin=[(0, 0), (3, 24, "fast"), (33, 24), (45, 0)], also=lambda t: dict(bank=.9 * (-1) ** int(t / 3) if 7 < t < 24 else 0, bz=.010 * (-1) ** int(t / 3 + .5) if 7 < t < 24 else 0),
     says=dict(lamp=[(0, "hot"), (4, "dim"), (42, "glow")], race=[(0, False)]))

# ---------------------------------------------------------------- hit: thrown back at once, then it swings home
Clip("hurt", [2, 2, 2, 3, 3, 3, 3], yaw=[(0, YAW + 7), (5, YAW + 4), (14, YAW)], pitch=[(0, -19), (2, -15), (6, 7), (10, 0)], head=[(0, -30), (3, -20), (7, 10), (11, 0)], hyaw=[(0, 16), (4, 8), (10, 0)],
     bx=[(0, -.15), (4, -.10), (9, .03), (13, 0)], bz=[(0, .05), (4, 0), (9, 0)], camber=[(0, 8), (3, 4), (8, 0)], spin=[(0, -14), (4, -20, "fast"), (15, 0)], bank=[(0, -7), (4, -3), (9, 2), (13, 0)],
     lean=[(0, -.08), (6, .02), (12, 0)], roll=[(0, 6), (5, -3), (12, 0)], says=dict(lamp=[(0, "dim"), (4, "glow")]))
# from above: it is pressed to the floor and springs up again
Clip("hurt2", [2, 2, 2, 3, 3, 3, 3], yaw=[(0, YAW), (14, YAW)], pitch=[(0, 16), (3, 12), (7, -6), (11, 0)], head=[(0, 24), (3, 14), (7, -12), (12, 0)], bz=[(0, -.22), (3, -.17), (7, .08), (12, 0)],
     camber=[(0, -17), (3, -13), (8, 4), (12, 0)], wide=[(0, .14), (4, .10), (9, -.02), (13, 0)], squash=[(0, .09), (4, .03), (8, 0)], sx=[(0, 1.03), (5, 1)], spin=[(0, 0), (4, 10), (13, 0)],
     says=dict(lamp=[(0, "dim"), (4, "glow")]))

# ---------------------------------------------------------------- tipped over: it goes down on the near ring and stays on its side; the upper ring runs on
LIE = dict(yaw=40, tip=79, wideN=-.52, wideF=-.42, flapF=-17, head=-13, up=9, x=.40)
Clip("stagger", [2, 2, 2, 2, 2, 2, 2, 2, 3, 3, 4, 4, 5], yaw=[(0, YAW + 4), (12, 40), (28, 40)], up=[(0, 5), (12, 9)], x=[(0, 0), (10, .34, "slow"), (16, .40)],
     tip=[(0, 9), (3, 22), (10, 82, "slow"), (13, 72, "fast"), (17, 81, "slow"), (20, 77), (28, 79)], wideN=[(0, 0), (6, -.05), (10, -.30), (12, -.56, "fast"), (20, -.52)], wideF=[(0, .05), (8, .02), (12, -.34), (15, -.50, "fast"), (22, -.42)],
     soft=dict(flapF=(5.0, .55)), flapF=[(0, 12), (6, 15), (10, 8), (13, -30, "fast"), (18, -9), (28, -17)], flapN=[(0, -6), (8, 0)], roll=[(0, -14), (6, -8), (12, 9), (18, 0)], pitch=[(0, -12), (5, 5), (12, 0)],
     head=[(0, -26), (6, 10), (11, 24, "fast"), (16, -20), (26, -13)], hyaw=[(0, 14), (6, -12), (13, 8), (20, 0)], bank=[(0, -10), (5, -4), (11, 4), (16, 0)], camber=[(0, 6), (6, 0)],
     spinF=[(0, 0), (28, 170, "lin")], spinN=[(0, -10), (8, 20)], says=dict(lamp=[(0, "dim"), (2, "glow"), (4, "dim")]))
Clip("stunned", [5] * 6, loop=True, spinF=[(0, 0), (30, 180, "lin")], spinN=20, also=lambda t: dict(flapF=3.4 * wave(t, 30), tip=.8 * wave(t, 30, .3), head=2.5 * wave(t, 30, .55), hyaw=3 * wave(t, 30, .2), up=0),
     says=dict(lamp=[(0, "dim"), (15, "glow"), (20, "dim")]), **LIE)
# a kick from the lower ring, over, too far, and home
Clip("rise", [3, 2, 2, 2, 2, 2, 3, 3, 3, 3, 3], yaw=[(0, 40), (12, YAW)], up=[(0, 9), (10, 5)], x=[(0, .40), (3, .40), (10, 0)], tip=[(0, 79), (4, 85), (11, -14, "soft"), (15, 5, "soft"), (19, 0)],
     wideN=[(0, -.52), (4, -.60), (7, -.22), (11, .06), (15, 0)], wideF=[(0, -.42), (4, -.50), (7, -.34), (11, .05), (15, 0)], flapF=[(0, -17), (4, -26), (8, 8), (14, 0)], flapN=[(0, 0), (6, 8), (13, 0)],
     roll=[(0, 0), (5, 10), (11, -8), (16, 0)], head=[(0, -13), (4, 8), (9, -14), (15, 0)], bz=[(0, 0), (9, .06), (14, -.09, "fast"), (18, 0)], hop=[(0, 0), (7, 0), (9, .10, "fast"), (12, 0, "slow")],
     spinN=[(0, 20), (11, 180, "fast")], spinF=[(0, 0), (13, 180, "fast")], says=dict(lamp=[(0, "dim"), (3, "glow"), (15, "hot"), (18, "glow")]))

# ---------------------------------------------------------------- what it bursts into (art/chunks/runner.json): each piece by itself, whole, where it is when the machine stands. The rings are turned
# to the side, so that they can roll. These are not a clip of the game: art/render.sh runner piece
PIECES = [dict(only="ringF", toeF=23), dict(only="armF"), dict(only="hull"), dict(only="plate"), dict(only="head", lamp="dim"), dict(only="armN"), dict(only="ringN", toeN=-23)]
CLIPS["piece"] = dict(n=len(PIECES), dur=[1] * len(PIECES), loop=False, f=lambda i: dict(yaw=YAW, **PIECES[i]))
