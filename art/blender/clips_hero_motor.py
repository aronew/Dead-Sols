"""The motor sword: loud, and stronger than she is. The saw always goes first and she comes after it: it pulls her through the air,
rips itself up out of the ground, swings her round like a hammer thrower, and at the end she stands on it and presses.
"""
import math

from hero_motor import D
from moves import _run, _top, _up, READY, again, drawn, pose, shared

CLIPS = {}


def add(c):
    CLIPS[c.name] = c


def way(a):
    """The tank stays above, whichever way it points."""
    return 180 if math.cos(math.radians(a)) < 0 else 0


def P(base=None, **k):
    """A pose of hers with both hands on the motor sword."""
    k = {"wy": 0, "grip": 1.0, **(base or {}), **k}
    p = {**{q: v for q, v in pose().items() if q != "wr" or q in k}, **k}
    p.setdefault("wr", way(p["wa"] - p.get("brot", 0)))
    return p


def legs(name, *over, ticks=None):
    """The katana's legs under another upper body."""
    c = again(name, *[{}], ticks=ticks)
    keep = lambda p: {k: v for k, v in p.items() if k not in ("wr", "wy", "grip")}
    return drawn(name, [(d, P(keep(c.pose(t)), **over[min(i, len(over) - 1)])) for i, (t, d) in enumerate(c.frames)], c.loop, c.events)


# ================================================================== standing: wide, planted, the saw across the front of her
STAND = dict(hz=0.915, hyaw=42, syaw=2, hpitch=-3, spitch=4, kpitch=4, kyaw=30, nfx=-0.40, nfy=-0.10, ffx=0.42, ffy=0.05, nfz=0.10, ffz=0.10, nk=200, fk=0,
             nhx=-0.28, nhz=-0.45, nhy=-0.24, nel=-165, wa=-18, fhx=0.30, fhz=-0.40, fhy=-0.1, fel=-60)
add(drawn("idle", [(60, P(STAND))], loop=True))


# ================================================================== running: level at the hip, it pulls and she runs after it, upright
def _stride(u):
    s, c, s2 = math.sin(math.tau * u), math.cos(math.tau * u), math.sin(2 * math.tau * u)
    r = _run(u)
    return P({**r, "hz": r["hz"] - 0.02, "hyaw": -6 + 7 * s, "hpitch": 13, "spitch": 8 + 2 * s2, "syaw": 8 - 7 * s, "kpitch": 4 + 2 * s2, "kyaw": 4,
              "nhx": -0.24 + 0.015 * c, "nhz": -0.40 + 0.015 * s2, "nhy": -0.24, "nel": -168, "wa": 1 + 1.6 * s2, "fel": -70})


add(drawn("run", [(2, _stride(i / 15)) for i in range(15)], loop=True))
