"""The people of the river village: whom only the water shows. python3 art/ink/village_people.py writes art/source/holo/village_*.json (needs shapely).

Every drawing is a pile of shapes, the last one on top. Each shape that makes the outline brings a dark rim along. Out of the pile come flat tones that do not
overlap and one closed ink line, as art/ink/figures.py wants them. Numbers are those of a person 1.7 high; in the file all is a share of the height.
Whoever needs more than four tones is two drawings that stand in the same place (boatman and boatman_hat, washer and washer_cloth).
"""
import json
import math
import os

import shapely
from shapely.geometry import LineString, Polygon

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
INK = .034


def smooth(p, n=3):
    q = [tuple(2 * a - b for a, b in zip(p[0], p[1]))] + list(p) + [tuple(2 * a - b for a, b in zip(p[-1], p[-2]))]
    out = []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        for i in range(n):
            t = i / n
            out.append(tuple(.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3) for k in (0, 1)))
    return out + [tuple(p[-1])]


def ring(x, z, r, r2=None, n=11):
    return [(x + r * math.cos(i * math.tau / n), z + (r2 or r) * math.sin(i * math.tau / n)) for i in range(n)]


class Pile:
    def __init__(self, way=1):
        self.t, self.way = {}, way

    def add(self, g, tone, rim=INK):
        g = g if g.is_valid else g.buffer(0)
        body = g.buffer(rim, join_style="mitre", mitre_limit=1.6) if rim else g
        for k in self.t:
            self.t[k] = self.t[k].difference(body)
        if rim:
            self.t["line"] = self.t.get("line", Polygon()).union(body.difference(g))
        self.t[tone] = self.t.get(tone, Polygon()).union(g)

    def shape(self, L, tone, rim=INK):
        self.add(Polygon(L), tone, rim)

    def pen(self, L, w, tone="line", rim=0):
        self.add(LineString(L).buffer(w / 2, cap_style="round", quad_segs=2, join_style="round"), tone, rim)

    def limb(self, L, w, tone):
        self.add(LineString(L).buffer(w / 2, cap_style="flat", join_style="round", quad_segs=2), tone)

    def tones(self, k=1 / 1.7):
        out = {}
        for t, g in self.t.items():
            some = []
            for p in shapely.get_parts(g.simplify(.011)):
                if p.geom_type == "Polygon" and p.area > .0006:
                    some.append([[[round(self.way * x * k, 4), round(z * k, 4)] for x, z in list(r.coords)[:-1]] for r in (p.exterior, *p.interiors) if Polygon(r).area > .0004])
            if some:
                out[t] = some
        return out


def write(name, poses, beat, about):
    f = dict(about=about, kind="flat")
    f.update(dict(poses=[dict(tones=p) for p in poses], beat=beat) if len(poses) > 1 else dict(tones=poses[0]))
    f.update(bends=[], rings=[], foot=0)
    json.dump(f, open(f"{ROOT}/art/source/holo/village_{name}.json", "w"), separators=(",", ":"))
    print(name, len(poses), "drawings", sum(len(r) for p in poses for v in p.values() for s in v for r in s), "points")


# ================================================================== those who walk over the stones
def walker(i, many=6, lamp=None, hat=False, child=False, long=.20, stand=False):
    """One drawing of a slow walk to the right. deep: the shaded half of the coat, mid: the coat, light: its lit edge, face and hands, straw; dark: legs and hair."""
    p = Pile()
    up = .012 * math.cos(2 * math.tau * i / many)
    if stand:                                                               # only breathes
        up, long, i = .010 * math.sin(math.tau * i / many), .075, 0
    X = lambda x, z: (x, z + up)

    def leg(u):
        u %= 1
        if u < .5:
            x, z = long - 4 * long * u, 0
        else:
            s = (u - .5) * 2
            x, z = -long + 2 * long * s * s * (3 - 2 * s), .07 * math.sin(math.pi * s)
        p.shape([X(-.11 + x * .3, .82), X(.13 + x * .3, .82), (.09 + x, .08 + z), (.17 + x, .035 + z), (.16 + x, z), (-.08 + x, z), (-.08 + x, .09 + z)], "dark")
    leg(i / many + .5); leg(i / many)
    swing = math.sin(math.tau * i / many)
    if not lamp:
        p.limb([X(.06, 1.27), X(.10 + .10 * swing, 1.03), X(.12 + .22 * swing, .82)], .12, "deep")
    p.shape(smooth([X(-.15, 1.36), X(-.23, 1.18), X(-.24, .95), X(-.29 - .02 * swing, .56), X(-.05, .52), X(.26 + .02 * swing, .56), X(.21, .95), X(.20, 1.18), X(.13, 1.37), X(0, 1.42)]), "mid")
    p.shape([X(-.21, 1.18), X(-.10, 1.33), X(-.06, .95), X(-.10, .55), X(-.27, .58), X(-.23, .95)], "deep", 0)
    p.shape([X(.10, 1.36), X(.185, 1.18), X(.195, .95), X(.235, .58), X(.12, .56), X(.11, .98)], "light", 0)
    p.pen([X(-.22, .94), X(.20, .94)], .07, "dark")
    if lamp:
        hand = (.42, 1.12)
        p.limb([X(-.13, 1.28), X(-.24, 1.04), X(-.16, .84)], .13, "deep")
        p.limb([X(.05, 1.28), X(.24, 1.08), X(*hand)], .12, "mid")
        p.shape([X(x, z) for x, z in ring(*hand, .055, n=7)], "light", INK * .8)
        if lamp == "stick":
            p.pen([(.36, 1.04), (.95, 1.62)], .035, "light", INK * .5)
    else:
        p.limb([X(-.03, 1.28), X(-.08 - .12 * swing, 1.04), X(-.02 - .22 * swing, .82)], .12, "mid")
        p.shape([X(x, z) for x, z in ring(-.01 - .24 * swing, .77, .05, n=7)], "light", INK * .8)
    m = 1.24 if child else 1.0                                              # a child has a larger head
    H = lambda x, z: X(.02 + (x - .02) * m, 1.41 + (z - 1.41) * m)
    p.shape([H(x, z) for x, z in ring(.02, 1.56, .125, .15, 12)], "light")
    p.shape(smooth([H(.11, 1.70), H(-.02, 1.75), H(-.13, 1.68), H(-.155, 1.52), H(-.10, 1.43), H(-.04, 1.55), H(.02, 1.64), H(.13, 1.655)]), "dark", INK * .6)
    if hat:
        p.shape([X(-.43, 1.61), X(.01, 1.92), X(.05, 1.92), X(.45, 1.58), X(.26, 1.56), X(-.22, 1.57)], "light")
        p.shape([X(-.43, 1.61), X(.01, 1.92), X(-.09, 1.60), X(-.22, 1.57)], "mid", 0)
    elif child:
        p.shape([H(x, z) for x, z in ring(-.07, 1.76, .055, n=8)], "dark", INK * .5)
    else:
        p.shape([H(x, z) for x, z in ring(-.13, 1.72, .07, n=8)], "dark", INK * .5)
    return p.tones()


# ================================================================== the man of the second boat: he takes off his hat, holds it high and stays like that
LIFT = (((.38, 1.02), (.30, .80), None, (0, 1.77, 0)), ((.52, 1.30), (.40, 1.62), 1, (0, 1.77, 0)), ((.54, 1.40), (.42, 1.84), 1, (.12, 1.98, -.12)),
        ((.53, 1.45), (.58, 1.86), 1, (.52, 2.06, -.32)), ((.50, 1.46), (.66, 1.80), 1, (.80, 1.98, -.45)))      # elbow, hand, and where the hat is: x, height, how it leans


def boatman(i):
    """Two drawings: body (dark leg and hair, deep coat, mid its lit side, light sash) and what is over it (deep hat in the shade, mid skin, light straw, dark beard)."""
    elbow, hand, off, (hx, hz, g) = LIFT[i]
    a, b = Pile(-1), Pile(-1)
    a.shape([(-.20, .70), (.22, .70), (.26, 0), (.05, 0), (.01, .5), (-.05, 0), (-.25, 0)], "dark")
    a.shape(smooth([(-.30, .56), (-.27, .95), (-.30, 1.28), (-.14, 1.43), (.14, 1.43), (.30, 1.28), (.27, .95), (.32, .56), (0, .52)]), "deep")
    a.shape([(.10, 1.41), (.27, 1.27), (.24, .95), (.29, .57), (.12, .545), (.13, .98)], "mid", 0)
    a.pen([(-.02, 1.40), (.05, 1.16), (.02, .60)], .022)
    a.shape([(-.285, .99), (.285, .99), (.29, .87), (-.285, .87)], "light")
    a.limb([(-.24, 1.28), (-.46, 1.12), (-.62, 1.24)], .16, "deep")
    a.limb([(.22, 1.28), elbow, hand], .16, "mid")
    b.shape(ring(-.64, 1.26, .078, n=8), "mid", INK * .8)
    b.shape(ring(*hand, .078, n=8), "mid", INK * .8)
    b.shape(ring(.01, 1.60, .165, .185, 13), "mid")
    if off and hz > 1.8:
        b.shape(smooth([(-.17, 1.60), (-.13, 1.76), (0, 1.83), (.13, 1.76), (.17, 1.62), (.09, 1.70), (-.06, 1.70)]), "dark", INK * .5)
        b.shape(ring(-.02, 1.87, .065, n=8), "dark", INK * .5)
    b.shape([(-.12, 1.53), (-.03, 1.505), (.06, 1.505), (.14, 1.54), (.08, 1.42), (.02, 1.34), (-.07, 1.42)], "dark", 0)
    for e in (-.06, .085):
        b.pen([(e - .035, 1.625), (e + .035, 1.62)], .032)
    R = lambda x, z: (hx + x * math.cos(g) - z * math.sin(g), hz + x * math.sin(g) + z * math.cos(g))
    b.shape([R(-.54, -.03), R(-.02, .34), R(.02, .34), R(.54, -.03), R(.30, -.09), R(-.30, -.09)], "light", INK * 1.1)
    b.shape([R(-.54, -.03), R(-.02, .34), R(-.14, 0), R(-.30, -.09)], "deep", 0)
    for v in (.06, .24, .40):
        b.pen([R(.01, .32), R(v, -.05)], .016, "deep")
    return a.tones(), b.tones()


# ================================================================== a woman who kneels at the edge and rinses patterned cloth
def washer(i):
    """body: dark skirt, mid coat, light skin, deep the coat's shade. cloth: her head cloth and what she rinses, deep indigo, light its pattern."""
    s, c = math.sin(math.tau * i / 4), math.cos(math.tau * i / 4)
    a, b = Pile(), Pile()
    lean = .03 * s
    X = lambda x, z: (x + lean * max(0, z - .4), z)
    a.shape(smooth([(-.62, .02), (-.55, .42), (-.25, .58), (.18, .40), (.30, .03), (-.2, 0)]), "dark")
    a.shape(smooth([X(-.42, .42), X(-.40, .95), X(-.12, 1.18), X(.14, 1.08), X(.12, .75), X(-.02, .44)]), "mid")
    a.shape([X(-.40, .46), X(-.385, .93), X(-.24, 1.08), X(-.26, .75), X(-.30, .44)], "deep", 0)
    h = (.68 + .06 * c, .30 + .09 * s)
    a.limb([X(.02, 1.0), X(.40, .74), h], .13, "mid")
    a.shape(ring(*h, .06, n=7), "light", INK * .8)
    a.shape([X(x, z) for x, z in ring(.17, 1.29, .16, .17, 11)], "light")
    b.shape([X(x, z) for x, z in smooth([(.29, 1.43), (.14, 1.56), (-.06, 1.52), (-.16, 1.34), (-.28, 1.16), (-.04, 1.16), (.05, 1.35)])], "deep")
    b.pen([X(x, z) for x, z in smooth([(.23, 1.45), (.08, 1.48), (-.10, 1.36)])], .032, "light")
    w = .10 * c
    L = smooth([(h[0] - .16, h[1] + .04), (h[0] + .10, h[1] + .06), (.98 + w * .4, .02), (1.10 + w, -.40), (1.00 + w * 1.3, -.78), (.80 + w * 1.3, -.74), (.78 + w * .6, -.2)])
    b.shape(L, "deep")
    for q, k in ((-.12, .7), (-.36, 1.0), (-.60, 1.2)):
        u = .93 + w * k
        b.shape([(u - .075, q - .04), (u + .075, q - .04), (u, q + .08)], "light", 0)
    return a.tones(), b.tones()


def lamp():
    """Her paper lamp as light: it hangs from (0, 0) downwards and is one high."""
    body = [(-.22, -.12), (.22, -.12), (.33, -.24), (.36, -.42), (.36, -.72), (.33, -.90), (.22, -1.0), (-.22, -1.0), (-.33, -.90), (-.36, -.72), (-.36, -.42), (-.33, -.24)]
    r = lambda L: [[round(x, 4), round(z, 4)] for x, z in L]
    big, small = Polygon(ring(0, -.58, .27, .34, 14)), Polygon(ring(0, -.63, .15, .19, 11))
    out = lambda g: [[r(list(q.coords)[:-1]) for q in (p.exterior, *p.interiors)] for p in shapely.get_parts(g)]
    dark = [Polygon([(-.20, -.02), (.20, -.02), (.20, -.12), (-.20, -.12)]), Polygon([(-.20, -1.0), (.20, -1.0), (.20, -1.09), (-.20, -1.09)]), Polygon([(-.03, 0), (.03, 0), (.03, .08), (-.03, .08)])]
    t = dict(deep=out(Polygon(body).difference(big)), mid=out(big.difference(small)), light=out(small), dark=[s for d in dark for s in out(d)])
    f = dict(about="a small paper lamp that burns: S.hologram, colours village_road_lamp. It hangs from its point 0, 0", kind="flat", tones=t, net=0, bends=[], rings=[], foot=0)
    json.dump(f, open(f"{ROOT}/art/source/holo/village_lamp.json", "w"), separators=(",", ":")); print("lamp")


if __name__ == "__main__":
    how = "one of those who walked over the stones that evening, to the right. 6 drawings, two steps; one round of 2 seconds takes her .8 of a cell on (1.7 high)"
    for name, more in dict(walker_stick=dict(lamp="stick"), walker_hand=dict(lamp="hand"), walker=dict(), walker_hat=dict(lamp="hand", hat=True), walker_child=dict(lamp="stick", child=True)).items():
        write(name, [walker(i, **more) for i in range(6)], 3, how)
    for name, more in dict(stand_stick=dict(lamp="stick"), stand_hand=dict(lamp="hand"), stand_child=dict(child=True)).items():
        write(name, [walker(i, 4, stand=True, **more) for i in range(4)], 2, "one who stands and waits at the landing, and breathes")
    pairs = [boatman(i) for i in range(5)]
    write("boatman", [a for a, _ in pairs], 7, "the man of the second boat, his body. 5 drawings: his arm goes to his hat and lifts it")
    write("boatman_hat", [b for _, b in pairs], 7, "the same, what lies over it: face, beard, hands and the straw hat.")
    pairs = [washer(i) for i in range(4)]
    write("washer", [a for a, _ in pairs], 3, "a woman who kneels and rinses, her body"); write("washer_cloth", [b for _, b in pairs], 3, "the same, her head cloth and the patterned cloth in her hands")
    lamp()
