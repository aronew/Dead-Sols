"""The seven trades of the rain bridge as flat shapes: tea, paper, pots, fans, keys, lamps, cloth. The same board hangs over a shut stall of the street
(rainbridge_street.py) and over its open twin in the water (rainbridge_water.py), so both draw it from here.

A shape is a list of (tone, outline). Outlines are about one high round 0, 0. Tones: a the thing itself, b its dark parts, c what is pale on it.
"""
import math

import village_kit as K
from village_kit import V, patch

STALLS = (("paper", 24.2, 27.8), ("keys", 30.9, 33.9), ("cloth", 34.6, 37.6), ("pots", 60.9, 64.4), ("fans", 65.9, 69.0), ("lamps", 70.7, 73.8), ("tea", 74.7, 77.8))


def ring(x, z, r, r2=None, n=12, a0=0.0, a1=math.tau):
    full = a1 - a0 >= math.tau - 1e-6
    return [(x + r * math.cos(a0 + (a1 - a0) * i / (n if full else n - 1)), z + (r2 or r) * math.sin(a0 + (a1 - a0) * i / (n if full else n - 1))) for i in range(n)]


def bow(x, z, r, w, a0, a1, n=7, r2=None):
    """A bent bar: a piece of a ring, w thick, as pieces that lie side by side."""
    k = (r2 or r) / r
    at = lambda a, q: (x + q * math.cos(a), z + q * k * math.sin(a))
    s = [a0 + (a1 - a0) * i / n for i in range(n + 1)]
    return [[at(a, r - w / 2), at(b, r - w / 2), at(b, r + w / 2), at(a, r + w / 2)] for a, b in zip(s, s[1:])]


def _tea():
    out = [("a", q) for q in bow(0, .06, .27, .07, -.05, math.pi + .05, 7, .40)]
    out += [("a", [(.22, -.06), (.50, .20), (.56, .16), (.50, .05), (.34, -.22)]), ("a", ring(0, -.10, .35, .28, 14)), ("b", ring(.02, .135, .17, .045, 8)), ("a", [(-.13, .13), (.17, .13), (.10, .21), (-.06, .21)]), ("a", ring(.02, .245, .045, n=7)),
            ("c", [(-.25, -.02), (-.14, .09), (-.10, .06), (-.20, -.06)]), ("b", [(-.24, -.40), (.24, -.40), (.20, -.34), (-.20, -.34)])]
    return out


def _paper():
    out = [("a", [(-.27, -.38), (.27, -.38), (.27, .40), (-.27, .40)]), ("b", [(-.35, .38), (.35, .38), (.35, .46), (-.35, .46)]), ("b", [(-.35, -.46), (.35, -.46), (.35, -.37), (-.35, -.37)])]
    for x, zs in ((.14, ((.28, .14), (.08, -.10), (-.16, -.28))), (-.02, ((.28, .20), (.14, -.02), (-.08, -.20))), (-.17, ((.28, .06), (.0, -.10)))):
        out += [("b", [(x - .035, b), (x + .03, b), (x + .035, a), (x - .03, a)]) for a, b in zs]
    out += [("c", [(.06, -.30), (.12, -.33), (.50, .30), (.44, .33)]), ("b", [(-.02, -.47), (.13, -.34), (.05, -.29)])]      # the brush that lies over it
    return out


def _pots():
    out = [("a", q) for s in (-1, 1) for q in bow(s * .29, .15, .10, .055, math.pi / 2 - s * 1.9, math.pi / 2 + .5 * (1 - s) * 0 - s * 1.9 + s * 2.9, 5)]
    out += [("a", [(-.20, -.44), (.20, -.44), (.33, -.16), (.35, .08), (.24, .26), (.15, .31), (.19, .42), (-.19, .42), (-.15, .31), (-.24, .26), (-.35, .08), (-.33, -.16)]),
            ("b", [(-.22, .40), (.22, .40), (.19, .47), (-.19, .47)]), ("b", [(-.345, .00), (.345, .00), (.345, .07), (-.345, .07)]), ("c", [(-.26, -.16), (-.19, -.18), (-.20, -.05), (-.27, -.04)]), ("c", [(-.24, .10), (-.17, .10), (-.14, .22), (-.19, .22)])]
    return out


def _fans():
    at = lambda a, q: (q * math.sin(a), -.40 + q * math.cos(a))
    n, w = 8, 1.18
    s = [-w + 2 * w * i / n for i in range(n + 1)]
    out = []
    for i, (a, b) in enumerate(zip(s, s[1:])):
        out += [("b", [at(a, .0), at(a + .03, .36), at(a - .03, .36)]), ("a" if i % 2 else "c", [at(a, .34), at(b, .34), at(b, .82), at(a, .82)])]
    return out + [("b", ring(0, -.40, .05, n=7))]


def _keys():
    out = [("a", q) for q in bow(0, .28, .16, .085, 0, math.tau, 12)]
    out += [("a", [(-.05, -.46), (.05, -.46), (.05, .16), (-.05, .16)]), ("a", [(.04, -.46), (.24, -.46), (.24, -.35), (.13, -.35), (.13, -.28), (.24, -.28), (.24, -.17), (.04, -.17)]), ("a", [(-.10, .05), (.10, .05), (.10, .12), (-.10, .12)]),
            ("c", [(-.035, -.42), (-.01, -.42), (-.01, .04), (-.035, .04)])]
    return out


def _lamps():
    out = [("a", [(-.19, -.26), (.19, -.26), (.33, .20), (-.33, .20)]), ("c", [(-.065, -.25), (.065, -.25), (.11, .19), (-.11, .19)]), ("b", [(-.42, .19), (.42, .19), (.24, .33), (-.24, .33)]), ("b", [(-.05, .33), (.05, .33), (.05, .44), (-.05, .44)]),
           ("b", [(-.23, -.34), (.23, -.34), (.23, -.26), (-.23, -.26)]), ("b", [(-.03, -.50), (.03, -.50), (.03, -.34), (-.03, -.34)])]
    out += [("b", [(a * .58 - .015, -.26), (a * .58 + .015, -.26), (a + .015, .20), (a - .015, .20)]) for a in (-.325, -.12, .12, .325)]
    return out


def _cloth():
    out = [("a", [(-.34, .24), (.34, .24), (.34, -.34), (.17, -.42), (.0, -.32), (-.17, -.42), (-.34, -.34)]), ("c", [(-.42, .20), (.42, .20), (.45, .32), (.42, .44), (-.42, .44), (-.45, .32)]), ("b", [(-.42, .20), (-.32, .20), (-.32, .44), (-.42, .44)])]
    out += [("c", [(x - .07, z), (x, z - .07), (x + .07, z), (x, z + .07)]) for x, z in ((-.20, .08), (.0, .08), (.20, .08), (-.10, -.08), (.10, -.08), (-.20, -.24), (.0, -.20), (.20, -.24))]
    return out


SHAPES = dict(tea=_tea(), paper=_paper(), pots=_pots(), fans=_fans(), keys=_keys(), lamps=_lamps(), cloth=_cloth())
WIDE = dict(tea=1.0, paper=.75, pots=.85, fans=1.55, keys=.6, lamps=.9, cloth=.95)


def lay(p, kind, x, y, z, s, C, lift=.02):
    """Draws the sign of a trade, s high, its middle at x, z, on a wall at the depth y. C: the rows for its tones a, b, c."""
    for i, (t, L) in enumerate(SHAPES[kind]):
        patch(p, [(x + a * s, z + b * s) for a, b in L], y, C[t], lift + .003 * i)


def board(p, kind, x, y, z, s, C, wood, frame):
    """The board of a stall with the sign of its trade: a plate with cut corners in a frame."""
    w, h = (.38 + .5 * WIDE[kind]) * s, .66 * s
    cut = lambda a, b, c: [(x - a + c, z - b), (x + a - c, z - b), (x + a, z - b + c), (x + a, z + b - c), (x + a - c, z + b), (x - a + c, z + b), (x - a, z + b - c), (x - a, z - b + c)]
    K.face(p, [(a, y, b) for a, b in cut(w, h, .14 * s)], frame)
    K.face(p, [(a, y + .07, b) for a, b in cut(w, h, .14 * s)], frame, (0, 1, 0))
    patch(p, cut(w - .07 * s, h - .07 * s, .12 * s), y, wood, .008)
    lay(p, kind, x, y, z, s, C)
    return w, h
