"""The river village: B the gallery and the house of the masks (floor at 7, up to the underside of its roof), B2 the white wall with the arch's upper part, its tiled steps and the cloths (x 24.55 to 33.3).
village.py calls build(S). What stands here goes into BUILT, so that village.py no longer draws bare ground there.

Borders: the underside of the floor at 6, the arch and all of the wall below 6 stand in village_under.py; the roofs, with all one sees from below, begin at 12.4 in village_roofs.py.
The cloths and the one who walks behind them are drawings (art/source/holo/village_cloth_*.json, village_shadow.json); draw() makes them.
"""
import json
import math
import random

import village_kit as K
from place_kit import ROOT
from village_kit import BEAM, BEAM_B, BEAM_D, BLACK, BOARDS, DARK_BOARDS, DOWN, FRONT, GLOOM, LEFT, RIGHT, UP, V, beam, blob, boards, bush, face, frame, lantern, patch, planks, rail, ribbon, smooth, tiles, timber, window

BUILT = [(24, 30, 6, 15), (30, 46, 6, 7)]                                  # boxes that need no bare ground any more: (x from, x to, height from, height to), whole cells
M = V + "mk_"
FLOOR, BACK = 7.0, 3.55                                                    # the gallery, and the wall with the masks


def build(S):
    draw()
    gallery(S)
    workshop(S)
    faces(S)
    bench(S)
    white_wall(S)
    cloths(S)


# ================================================================== shapes that lie over each other, like cut paper
class Paper:
    """Flat shapes one over the other, each with a thin line round it. A line ends where a later shape lies over it: ink shines through what is less than a hand before it."""

    def __init__(self):
        self.all = []

    def add(self, L, mat, ink=0.0, open_=False):
        self.all.append(([tuple(q) for q in L], mat, ink, open_))

    def line(self, L, w):
        self.all.append(([tuple(q) for q in L], None, w, True))

    @staticmethod
    def inside(L, x, z):
        hit = False
        for (a, b), (c, d) in zip(L, L[1:] + L[:1]):
            if (b > z) != (d > z) and x < a + (c - a) * (z - b) / (d - b):
                hit = not hit
        return hit

    def lay(self, p, y, step=.0045):
        top = y - step * (len(self.all) + 2)
        for n, (L, mat, ink, open_) in enumerate(self.all):
            if mat:
                p.mark(L, y, mat, step * (n + 1))
            if not ink:
                continue
            over = [q for q, m, w, o in self.all[n + 1:] if m and w]
            run = []
            for (a, b), (c, d) in zip(L, L[1:] + ([] if open_ else L[:1])):
                k = max(1, int(math.hypot(c - a, d - b) / .07)) if over else 1
                for i in range(k):
                    s, e = [(a + (c - a) * t, b + (d - b) * t) for t in (i / k, (i + 1) / k)]
                    if any(self.inside(q, (s[0] + e[0]) / 2, (s[1] + e[1]) / 2) for q in over):
                        if len(run) > 1:
                            p.wire([(u, top, v) for u, v in run], ink)
                        run = []
                    else:
                        run = run or [s]
                        run.append(e) if i == k - 1 or not over else run.append(e)
            if len(run) > 1:
                p.wire([(u, top, v) for u, v in run], ink)


# ================================================================== B: the gallery
def gallery(S):
    with S.part("gallery, deck", floor=1) as p:
        p.rng = random.Random(51)
        planks(p, 30.0, 39.2, FLOOR, -1.3, BACK)
        planks(p, 39.2, 46.0, FLOOR, -1.3, 1.62, ends=1)
    with S.part("gallery, beam") as p:
        p.rng = random.Random(52)
        beam(p, 30.0, 46.0, -1.12, -.70, 6.02, 6.66, BEAM, skip="kl")
        patch(p, [(30, 6.52), (46, 6.52), (46, 6.66), (30, 6.66)], -1.12, V + "grain", .012)      # the shadow of the planks on it
        for u in (30.6, 33.9, 37.2, 40.4, 43.4, 45.7):                     # the ends of the bearers that lie across it
            beam(p, u - .2, u + .2, -1.27, -.9, 5.78, 6.46, BEAM_B, much=.8, skip="k")
    with S.part("gallery, railing") as p:
        p.rng = random.Random(53)
        rail(p, 39.42, 42.45, 1.5, FLOOR, 1.25, .34); rail(p, 42.75, 45.80, 1.5, FLOOR, 1.25, .34)
        beam(p, 45.80, 45.98, 1.40, 1.60, FLOOR, 8.40, BEAM_B, much=.5, skip="kb")
        rail(p, 30.42, 31.38, 1.5, FLOOR, 1.25, .30)
        beam(p, 31.40, 31.62, 1.38, 1.62, FLOOR, 8.40, BEAM_B, much=.5, skip="kb")
    with S.part("gallery, posts") as p:
        p.rng = random.Random(54)
        for a, b, m in ((30.0, 30.4, BEAM), (39.0, 39.4, BEAM), (42.45, 42.75, BEAM_D)):
            beam(p, a, b, 1.34, 1.70, FLOOR, 12.4, m, skip="kbt")
            beam(p, a - .06, b + .06, 1.28, 1.76, FLOOR, FLOOR + .22, BEAM_B, much=.4, skip="kb")
    lantern(S, "lantern of the masks", 39.2, -1.3, 11.7, 1.15, .42)
    lantern(S, "lantern at the hoist", 45.4, -1.3, 11.7, 1.15, .42)


# ================================================================== the house of the masks
def workshop(S):
    with S.part("mask house, back wall", sun=0) as p:
        p.rng = random.Random(55)
        boards(p, 30.0, 39.2, FLOOR, 12.62, BACK, DARK_BOARDS, .5, much=.7)
        beam(p, 30.0, 39.2, BACK - .12, BACK, FLOOR, FLOOR + .26, BEAM_D, much=.4)
        for u0, u1 in ((30.55, 31.55), (37.75, 38.75)):
            window(p, u0, u1, 8.7, 10.9, BACK - .02, 4, 5, fr=.11, mat=BEAM_D)
    with S.part("mask house, shade under the roof", sun=0, cast=0, line=0) as p:                        # one slanted edge across the wall: below it the night comes in
        face(p, [(30.0, BACK - .14, 12.62), (39.2, BACK - .14, 12.62), (39.2, BACK - .14, 11.72), (34.6, BACK - .14, 11.72 - .52), (30.0, BACK - .14, 9.3)], M + "shade")
    for name, F, w in (("left, outside", frame(30.0, BACK, -90), BACK - 1.7), ("left, inside", frame(30.12, 1.7, 90), BACK - 1.7), ("right, inside", frame(39.08, BACK, -90), BACK - 1.7), ("right, outside", frame(39.2, 1.7, 90), BACK - 1.7)):
        with S.part("mask house, side wall " + name, sun=0) as p:
            p.move, p.rng = F, random.Random(name)
            boards(p, 0, w, FLOOR, 12.4, 0, DARK_BOARDS if "inside" in name else BOARDS, .46, much=.6)
    with S.part("mask house, shelves", sun=0) as p:
        p.rng = random.Random(56)
        for z in (8.30, 9.95, 11.60):
            beam(p, 31.85, 37.45, 3.32, BACK - .03, z - .09, z, BEAM_D, much=.5, skip="k")
        for u, w, h, m in ((32.15, .15, .30, "jar"), (32.52, .12, .22, "jar_b"), (33.55, .17, .36, "jar"), (35.9, .13, .24, "jar_b"), (36.25, .15, .33, "jar"), (36.95, .20, .18, "jar_b")):
            q = Paper()                                                    # pots of paint and blocks of wood on the upper board
            L = [(u - w * .8, 11.60), (u + w * .8, 11.60), (u + w, 11.60 + h * .45), (u + w * .7, 11.60 + h * .86), (u + w * .7, 11.60 + h), (u - w * .7, 11.60 + h), (u - w * .7, 11.60 + h * .86), (u - w, 11.60 + h * .45)]
            q.add(L, M + m, .6)
            q.add([(u + w * .15, 11.61), (u + w * .75, 11.61), (u + w * .92, 11.60 + h * .45), (u + w * .62, 11.60 + h * .84), (u + w * .3, 11.60 + h * .84)], M + "jar_l")
            q.lay(p, 3.36, .006)
    S.shine(38.0, 3.0, 10.3, 3.4, V + "glow", .10)


SHAPE = dict(long=[(0, 1.05), (.45, .96), (.70, .5), (.66, -.1), (.46, -.75), (0, -1.10)], round=[(0, .98), (.58, .84), (.90, .25), (.80, -.42), (.46, -.86), (0, -.98)],
             square=[(0, .96), (.66, .92), (.80, .4), (.80, -.45), (.56, -.92), (0, -1.0)], heart=[(0, .82), (.45, 1.0), (.86, .55), (.68, -.12), (.33, -.80), (0, -1.10)],
             gourd=[(0, 1.02), (.46, .88), (.58, .35), (.84, -.22), (.58, -.82), (0, -1.0)], drop=[(0, 1.12), (.34, .84), (.66, .25), (.80, -.30), (.52, -.82), (0, -1.0)])
MASK = (("long", "round", "bush", "broad", "grin", "beard"), ("round", "ring", "flame", "broad", "tusk", "horns"), ("long", "drop", "thin", "long", "o", "crack"), ("square", "round", "bar", "broad", "teeth", "topknot"),
        ("heart", "ring", "thin", "long", "small", "stripes"), ("gourd", "hollow", "bush", "hook", "wail", "moon"), ("drop", "drop", "bar", "long", "sad", "leaf"), ("square", "hollow", "flame", "broad", "teeth", "ears"),
        ("round", "round", "thin", "long", "small", "half"), ("drop", "ring", "thin", "hook", "tusk", "stripes"), ("heart", "hollow", "bar", "hook", "wail", "antlers"), ("gourd", "ring", "bush", "broad", "grin", "beard2"))


def outline(form, X, n=3):
    half = SHAPE[form]
    return [q[:2] for q in smooth([X(x, y) for x, y in half] + [X(-x, y) for x, y in half[-2:0:-1]] + [X(*half[0])], n)][:-1]


def mask(p, u, z, h, kind, y, seed=0, lean=0.0, shadow=None):
    """A carved wooden face with dark holes for eyes. The light comes from the right, where the lantern hangs. shadow: the depth of the wall behind it."""
    form, eye, brow, nose, mouth, ex = MASK[kind]
    q, r, c, d, l = h / 2, random.Random(seed + kind), f"{M}{kind}", f"{M}{kind}_d", f"{M}{kind}_l"
    co, si = math.cos(lean), math.sin(lean)
    X = lambda a, b: (u + (a * co - b * si) * q, z + (a * si + b * co) * q)
    P, H, I, J = Paper(), M + "hole", 1.0, .5
    soft = lambda L, n=3: [e[:2] for e in smooth([X(*e) for e in L], n)]
    ring = lambda a, b, s, t, m=12: [X(a + s * math.cos(i * math.tau / m), b + t * math.sin(i * math.tau / m)) for i in range(m)]
    if shadow:
        p.mark([(a - .10 * h, b - .13 * h) for a, b in outline(form, X, 2)], shadow, V + "crack", .02)
    if ex in ("beard", "beard2"):
        m = M + ("beard" if ex == "beard" else "hair")
        P.add([X(-.60, -.45), X(-.66, -1.0), X(-.42, -1.35), X(-.36, -1.12), X(-.16, -1.72), X(0, -1.25), X(.18, -1.66), X(.34, -1.12), X(.48, -1.38), X(.66, -1.0), X(.60, -.45)], m, I)
        for a in (-.3, -.02, .3):
            P.line([X(a, -.95), X(a * .9, -1.3)], J)
    for e in (-1, 1):
        if ex == "horns":
            P.add(soft([(e * .36, .82), (e * .62, 1.12), (e * .60, 1.50), (e * .92, 1.10), (e * .74, .62)]), M + "bone", I)
        if ex == "antlers":
            for w, *L in ((.13, (.34, .80), (.56, 1.30), (.48, 1.66)), (.10, (.55, 1.22), (.86, 1.50))):
                a = [X(e * (s - w / 2), t) for s, t in L]; b = [X(e * (s + w / 2), t - .03) for s, t in L]
                P.add(a + b[::-1], M + "bone_d", J)
        if ex == "ears":
            P.add(soft([(e * .70, .34), (e * 1.14, .52), (e * 1.10, -.05), (e * .72, -.30)]), d, I)
    if ex == "topknot":
        P.add(ring(0, 1.10, .28, .24, 9), M + "dark", I)
    if ex == "leaf":
        P.add(soft([(0, .95), (-.30, 1.30), (0, 1.74), (.30, 1.30), (0, .95)]), M + "leaf", I); P.line([X(0, 1.0), X(0, 1.5)], J)
    P.add(outline(form, X), c, I)
    half = [e[:2] for e in smooth([X(-a, b) for a, b in SHAPE[form]], 3)]
    P.add(half + [X(-.16, -.86), X(-.42, -.40), X(-.48, .25), X(-.26, .88)], d)                              # its side away from the lamp
    P.add(soft([(.10, .84), (.36, .82), (.56, .52), (.30, .62)], 2), l)                                     # forehead and cheek in its light
    P.add(soft([(.40, -.10), (.60, -.06), (.56, -.36), (.42, -.42)], 2), l)
    if ex == "half":
        P.add([e[:2] for e in smooth([X(-a, b) for a, b in SHAPE[form]] + [X(0, -.4), X(.06, .3)], 3)], M + "1")
    if ex == "stripes":
        for e in (-1, 1):
            for b, w in ((-.20, .60 if form == "heart" else .68), (-.46, .42 if form == "heart" else .66)):
                P.add([X(e * .22, b), X(e * w, b + .12 * w / .72), X(e * (w - .05), b - .03), X(e * .22, b - .11)], M + "bone")
    if ex == "moon":
        P.add(soft([(-.24, .86), (-.06, .60), (.20, .70), (.02, .74), (-.10, .90)]), M + "bone")
    for _ in range(2):                                                     # the grain of the wood
        a, b = r.uniform(-.2, .5), r.uniform(-.55, .4); t = r.uniform(.25, .4)
        P.add([X(a, b), X(a + .05, b + t * .5), X(a + .02, b + t)], d)
    for e in (-1, 1):
        a, b = e * .36, .16
        if eye == "ring":
            P.add(ring(a, b, .30, .28), M + ("gold" if form == "round" else "bone"), J); P.add(ring(a, b, .16, .16, 9), H)
        elif eye == "round":
            P.add(ring(a, b, .25, .24), l); P.add(ring(a, b, .19, .18, 10), H)
        elif eye == "hollow":
            P.add(soft([(a - .22 * e, b + .10), (a, b + .26), (a + .24 * e, b + .06), (a + .10 * e, b - .24), (a - .16 * e, b - .18), (a - .22 * e, b + .10)], 2), H)
        else:
            P.add(soft([(a, b + .22), (a + .15, b), (a + .11 * e + .04, b - .24), (a - .13, b - .06), (a, b + .22)], 2), H)
        B = dict(bush=[(.08, .42), (.36, .68), (.80, .62), (.66, .44), (.36, .46)], flame=[(.06, .36), (.26, .52), (.36, .84), (.50, .56), (.82, .74), (.62, .40), (.34, .40)], thin=[(.12, .47), (.40, .61), (.72, .48), (.40, .52)], bar=[(.06, .38), (.10, .56), (.74, .62), (.72, .44)])[brow]
        P.add([X(e * s, t) for s, t in B], M + "beard" if brow == "bush" and kind == 0 else d if brow == "bar" else M + "dark", J if brow != "thin" else 0)
    N = dict(broad=[(-.07, .30), (.07, .30), (.13, .0), (.27, -.22), (.12, -.32), (-.12, -.32), (-.27, -.22), (-.13, .0)], long=[(-.06, .36), (.07, .36), (.15, -.30), (.02, -.38), (-.13, -.30)], hook=[(-.07, .34), (.08, .34), (.20, .02), (.16, -.34), (.02, -.50), (-.10, -.30), (-.14, .0)])[nose]
    P.add([X(*e) for e in N], l, J)
    low = min(b for _, b in N)
    P.add([X(-.01, .30), X(-.06, .30), X(N[-1][0], N[-1][1]), X(-.10, low + .05), X(.02, low + .03)], d)
    L = dict(grin=[(-.48, -.44), (0, -.56), (.48, -.44), (.28, -.82), (-.28, -.82)], tusk=[(-.42, -.72), (0, -.52), (.42, -.72), (.22, -.80), (-.22, -.80)], o=[(.15 * math.cos(j * .7), -.66 + .19 * math.sin(j * .7)) for j in range(9)], teeth=[(-.46, -.48), (.46, -.48), (.42, -.78), (-.42, -.78)],
             small=[(-.22, -.62), (0, -.56), (.22, -.62), (0, -.71)], wail=[(-.20, -.52), (.20, -.52), (.27, -.86), (0, -.94), (-.27, -.86)], sad=[(-.34, -.78), (0, -.56), (.34, -.78), (.26, -.86), (0, -.69), (-.26, -.86)])[mouth]
    P.add([X(*e) for e in L], H)
    if mouth in ("grin", "teeth"):
        t = -.51 if mouth == "teeth" else -.57
        for a in (-.32, -.16, 0, .16, .32) if mouth == "teeth" else (-.2, 0, .2):
            P.add([X(a - .06, t), X(a + .06, t), X(a + .05, t - .13), X(a - .05, t - .13)], M + "bone")
    if mouth == "teeth":
        for a in (-.24, -.08, .08, .24):
            P.add([X(a - .055, -.76), X(a + .055, -.76), X(a, -.65)], M + "bone")
    if mouth == "tusk":
        for e in (-1, 1):
            P.add([X(e * .24, -.76), X(e * .40, -.72), X(e * .37, -.38)], M + "bone", J)
    if ex == "crack":
        P.line([X(.16, 1.0), X(.24, .62), X(.12, .40), X(.30, .10), X(.24, -.20)], .8)
    P.lay(p, y)


def faces(S):
    """Twelve places, eleven masks. Where the twelfth has hung the wall is pale."""
    xs = [32.2 + .97 * i for i in range(6)]
    with S.part("masks", sun=0, cast=0) as p:
        for j, kind in enumerate((11, 10, 8, None, 7, 6, 5, 4, 3, 9, 1, 0)):
            u, z = xs[j % 6], (9.12, 10.76)[j // 6]
            if kind is not None:
                mask(p, u, z, .90, kind, 3.08, j, (0, .04, -.03, 0, .03, -.05, .02, -.04, .03, 0, -.03, .02)[j], BACK - .02)
                continue
            q = lambda a, b, k=1.0: (u + a * k, z + b * k)
            L = lambda k: [q(a, b, k) for a, b in [e[:2] for e in smooth([(0, .54), (.30, .42), (.38, .02), (.24, -.36), (0, -.52), (-.24, -.36), (-.38, .02), (-.30, .42), (0, .54)], 3)][:-1]]
            p.mark(L(1.12), BACK - .02, M + "dust", .02); p.mark(L(1.0), BACK - .02, M + "pale", .028)
            p.mark([(u - .10, z + .30), (u - .04, z + .28), (u + .02, z + .50), (u - .02, z + .52)], BACK - .02, V + "crack", .034)     # the shadow of the nail
            p.box(u - .022, u + .022, BACK - .17, BACK - .02, z + .47, z + .515, M + "jar_b", skip="k")
            p.mark([(u + .042 * math.cos(i * math.tau / 7), z + .49 + .042 * math.sin(i * math.tau / 7)) for i in range(7)], BACK - .175, M + "steel")


def bench(S):
    r = random.Random(57)
    x0, x1, y0, y1, z = 32.7, 36.4, 2.05, 2.95, 7.90
    with S.part("bench", sun=0) as p:
        p.rng = r
        p.poly([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], BEAM_B)
        beam(p, x0, x1, y0, y0 + .1, z - .2, z, BEAM, skip="kt")
        for u in (x0 + .12, x1 - .32):
            for y, m in ((y1 - .3, BEAM_D), (y0 + .06, BEAM)):
                p.box(u, u + .2, y, y + .16, FLOOR, z - .2, m, skip="kbt")
        p.box(x0 + .32, x1 - .32, y0 + .10, y0 + .2, FLOOR + .26, FLOOR + .38, BEAM_D, skip="klr")
        face(p, [(x0 + .1, y0 + .3, z - .2), (x1 - .1, y0 + .3, z - .2), (x1 - .1, y1, z - .2), (x0 + .1, y1, z - .2)], BLACK, DOWN)
    with S.part("bench, what lies on it", sun=0, cast=0) as p:
        p.rng = r
        q = Paper()                                                        # a block he leans on, a pot with chisels, the knife
        q.add([(33.92, z + .01), (34.26, z + .01), (34.24, z + .22), (33.95, z + .24)], M + "8_d", .6)
        q.lay(p, 2.52)
        mask(p, 33.80, z + .335, .60, 2, 2.30, 3, .12)
        q = Paper()
        for a, b, c in ((35.80, 35.74, .36), (35.90, 35.92, .44), (36.0, 36.07, .34)):
            q.add([(a - .02, z + .15), (a + .02, z + .15), (b + .03, z + c), (b - .03, z + c)], M + "straw", .5)
            q.add([(b - .035, z + c), (b + .035, z + c), (b + .03, z + c + .09), (b - .03, z + c + .09)], M + "steel", .5)
        q.add([(35.73, z), (36.07, z), (36.10, z + .22), (35.70, z + .22)], M + "jar", .6)
        q.add([(35.95, z + .01), (36.05, z + .01), (36.07, z + .21), (35.97, z + .21)], M + "jar_l")
        q.lay(p, 2.45)
        q = Paper()
        q.add([(32.86, z + .02), (33.30, z + .02), (33.32, z + .075), (32.94, z + .085)], M + "steel", .5); q.add([(33.30, z + .005), (33.60, z + .005), (33.60, z + .085), (33.30, z + .085)], M + "hair", .5)
        q.lay(p, 2.12)
        for x, y, f in [(34.55 + .26 * i + r.uniform(-.05, .05), 2.25 + r.uniform(0, .4), z) for i in range(4)] + [(r.uniform(32.5, 36.6), r.uniform(1.75, 2.0), FLOOR) for _ in range(8)]:
            s = r.uniform(.8, 1.35)                                        # shavings: small curls
            L = [(x + a * s, f + .012 + b * s) for a, b in ((0, 0), (.05, .09), (.13, .12), (.20, .07), (.17, .02), (.14, .05), (.12, .08), (.07, .06), (.04, 0))]
            p.mark(L, y, M + "straw"); p.wire([(a, y - .01, b) for a, b in L[1:5]], .45)


# ================================================================== B2: the white wall
Y0, Y1 = -.95, 1.0                                                         # its front, and its back
STEPS = ((28.0, 30.0, 9.0), (26.0, 28.0, 11.0), (24.0, 26.0, 14.0))        # from x, to x, height: what she runs up


def white_wall(S):
    r = random.Random(61)
    with S.part("white wall", sun=0, tuck=1) as p:
        p.rng = r
        Z = [6.0, 8.6, 10.6, 13.6]                                         # up to under its tiles
        for i, x0 in enumerate((28.0, 26.0, 24.0)):
            for z0, z1 in zip(Z, Z[1:i + 2]):
                face(p, [(x0, Y0, z0), (x0 + 2, Y0, z0), (x0 + 2, Y0, z1), (x0, Y0, z1)], V + "plaster")
            face(p, [(x0 + 2, Y0, Z[i]), (x0 + 2, Y1, Z[i]), (x0 + 2, Y1, Z[i + 1]), (x0 + 2, Y0, Z[i + 1])], V + "plaster", RIGHT)
        face(p, [(24.0, Y0, 6.0), (24.0, .5, 6.0), (24.0, .5, 13.6), (24.0, Y0, 13.6)], V + "plaster_c", LEFT)      # only so deep: its back edge must not come into the first picture
        face(p, [(24.0, Y0, 6.0), (30.0, Y0, 6.0), (30.0, 1.9, 6.0), (25.2, 1.9, 6.0), (24.15, .3, 6.0)], GLOOM, DOWN)
        on = lambda L, m, o=.006: patch(p, L, Y0, m, o)
        for x0, x1, z in STEPS:                                            # the shadow under its tiles, and where the rain has run down
            on([(x0, z - .6), (x1, z - .6), (x1, z - .82), (x1 - .30, z - .98), (x0, z - .98)], V + "plaster_s")
            for _ in range(4):
                x, w, h = r.uniform(x0 + .15, x1 - .15), r.uniform(.03, .08), r.uniform(.5, 1.6)
                on([(x - w, z - .98), (x + w, z - .98), (x + w * .5, z - .98 - h), (x - w * .2, z - .98 - h * .9)], V + "plaster_r", .005)
        for x, z, w, h in ((25.1, 12.0, .55, .32), (29.0, 7.6, .5, .30), (27.3, 9.3, .42, .30), (24.6, 7.3, .35, .5)):      # damp places, hardly darker
            on(blob(r, x, z, w, h, 11, .22), V + "plaster_b", .004)
        for x, z, w, h in ((25.45, 10.55, .34, .30), (28.95, 8.02 - .75, .0, .0), (27.25, 8.30, .40, .24), (24.75, 6.95, .30, .22)):      # here it has come off
            if w:
                on(blob(r, x, z, w, h, 9, .24), V + "plaster_c", .010)
                for a, b in ((-.40, .28), (.12, .28), (-.14, -.18), (.38, -.18)):
                    u, v = x + a * w, z + b * h
                    on([(u - w * .22, v - h * .18), (u + w * .22, v - h * .18), (u + w * .22, v + h * .18), (u - w * .22, v + h * .18)], V + "brick", .014)
        for L in (((25.45, 10.85), (25.55, 11.2), (25.42, 11.5), (25.50, 11.85)), ((27.6, 8.42), (27.85, 8.6), (27.95, 8.95)), ((29.5, 7.9), (29.35, 7.5), (29.42, 7.2))):
            p.wire([(a, Y0 - .014, b) for a, b in L], .5)
        window_of_stone(p, 26.05, 7.85)
    with S.part("white wall, foot of stone") as p:                         # a course of dressed stone along its lower edge
        p.rng = r
        p.box(24.0, 30.0, Y0 - .07, Y0, 6.0, 6.34, V + "joint", skip="kr")
        x = 24.0
        while x < 29.95:
            e = min(30.0, x + r.uniform(.8, 1.3)); e = 30.0 if 30.0 - e < .5 else e
            K.block(p, x + .02, e - .02, 6.02, 6.32, Y0 - .08, V + r.choice(("block_a", "block_b", "block_c")), r, .8); x = e
    with S.part("white wall, brackets") as p:                              # they carry it out over the lane
        for u in (24.85, 26.60, 28.40, 29.76):
            bow = [(1.55 - 2.40 * math.sin(a), 5.66 - .86 * math.cos(a)) for a in (math.pi / 2 * i / 6 for i in range(7))]
            p.extrude([(1.9, 6.0), (1.9, 4.80), *bow, (-.88, 5.70), (-.88, 6.0)], "yz", u - .20, u + .20, V + "block_d", front=V + "block_d", side=V + "stone_edge")
    for n, (x0, x1, z) in enumerate(STEPS):
        coping(S, f"white wall, top {n}", x0, x1, z, 24.0 < x0 < 28.5)
    with S.part("white wall, its end", tuck=1) as p:                               # the small block under the horn
        p.rng = r
        p.box(24.0, 25.0, -.56, .56, 14.0, 14.62, V + "plaster", skip="kb", left=V + "plaster_c")
        patch(p, [(24.0, 14.40), (25.0, 14.40), (25.0, 14.62), (24.0, 14.62)], -.56, V + "plaster_s")
    horn(S)
    with S.part("ivy on the white wall", line=.6) as p:
        for x, z, w, h, n, q, s in ((24.45, 9.9, .42, .55, 20, .30, 22), (24.62, 9.05, .26, .50, 11, .27, 23), (29.45, 6.55, .52, .30, 16, .28, 21)):
            bush(p, x, Y0 - .10, z, w, h, n, q, s)


def horn(S):
    """The turned-up end of the wall: level where she can stand (24 to 25, 15 high), then one long curve that runs out in a point."""
    up = smooth([(25.0, 15.0), (24.5, 15.0), (24.08, 15.03), (23.76, 15.20), (23.50, 15.58), (23.33, 16.18), (23.27, 16.62)], 3)
    low = smooth([(25.0, 14.62), (24.45, 14.62), (23.95, 14.68), (23.56, 14.90), (23.32, 15.34), (23.24, 15.98), (23.27, 16.62)], 3)
    n = len(up) - 1
    d = [.60 * (1 if i < 7 else max(.04, 1 - (i - 6) / (n - 5.6))) for i in range(n + 1)]           # half as deep as it is there
    with S.part("white wall, horn", floor=1, cast=0) as p:
        for i in range(n):
            (a, b), (c, e), (f, g), (h, k) = up[i], up[i + 1], low[i], low[i + 1]
            q, w = d[i], d[i + 1]
            face(p, [(f, -q, g), (a, -q, b), (c, -w, e), (h, -w, k)], V + "ridge", FRONT, True)
            t = lambda x0, z0, x1, z1, m: (x0 + (x1 - x0) * m, z0 + (z1 - z0) * m)
            (u0, v0), (u1, v1) = t(a, b, f, g, .40), t(c, e, h, k, .40)
            face(p, [(u0, -q - .006, v0), (a, -q - .006, b), (c, -w - .006, e), (u1, -w - .006, v1)], V + "cope_l")
            face(p, [(a, -q, b), (a, q, b), (c, w, e), (c, -w, e)], V + "cope", (.6, 0, 1), True)
            face(p, [(f, -q, g), (f, q, g), (h, w, k), (h, -w, k)], V + "stone_edge", (-.6, 0, -1), True)
        p.wire([(x, -y - .012, z) for (x, z), y in zip(up, d)], 1.0); p.wire([(x, -y - .012, z) for (x, z), y in zip(low, d)], 1.0)
        p.box(25.0, 25.10, -.64, .64, 14.56, 15.0, V + "ridge", skip="lk")                             # a plate closes its other end
        for x in (24.45,):
            p.wire([(x, -.615, 14.63), (x, -.615, 14.99)], .6)


def window_of_stone(p, x, z, R=.74, r=.62):
    """A round hole with a ring of dressed stone and a cross of bars."""
    at = lambda q, a: (x + q * math.cos(a), z + q * math.sin(a))
    n = 24
    patch(p, [at(R + .05, i * math.tau / n) for i in range(n)], Y0, V + "joint", .008)
    for i in range(n):                                                     # one plain ring, its lower half in the light from the river
        a, b = i * math.tau / n, (i + 1) * math.tau / n
        patch(p, [at(R, a), at(R, b), at(r, b), at(r, a)], Y0, V + ("block_b" if i < n / 2 else "block_a"), .016)
    patch(p, [at(r - .02, i * math.tau / n) for i in range(n)], Y0, BLACK, .020)
    for w, m, o in ((.075, "block_c", .026), (.045, "block_a", .032)):
        for L in ([(x - r, z - w), (x + r, z - w), (x + r, z + w), (x - r, z + w)], [(x - w, z - r), (x + w, z - r), (x + w, z + r), (x - w, z + r)]):
            patch(p, L, Y0, V + m, o)


def coping(S, name, x0, x1, h, inner):
    """The tiled top of the wall she runs on: a flat pale ridge, and tiles that hang out over the front."""
    a, b = x0 - (.22 if x0 < 24.5 else 0), x1 + .14
    n = max(3, round((b - a) / .40))
    with S.part(name, floor=1, cast=0) as p:
        f, k = -.60, 1.05
        p.box(a, b, f, k, h - .17, h, V + "cope", skip="kb" + ("l" if x0 > 24.5 else ""), front=V + "ridge")
        patch(p, [(a, h - .06), (b, h - .06), (b, h), (a, h)], f, V + "cope_l", .005)
        for i in range(1, n):
            x = a + (b - a) * i / n
            face(p, [(x - .016, f, h + .005), (x + .016, f, h + .005), (x + .016, k, h + .005), (x - .016, k, h + .005)], V + "crack", UP)
            p.wire([(x, f - .012, h - .165), (x, f - .012, h - .065)], .55)
    with S.part(name + ", tiles", line=.9, cast=0) as p:
        p.rng = random.Random(name)
        tiles(p, (a, -1.26, h - .52), (b, -1.26, h - .52), (b, -.58, h - .13), (a, -.58, h - .13), 2, n, .0)
        face(p, [(a, -1.26, h - .60), (b, -1.26, h - .60), (b, Y0, h - .60), (a, Y0, h - .60)], BLACK, DOWN)
        for x, to in ((b, RIGHT),) + (((a, LEFT),) if x0 < 24.5 else ()):
            o = .012 * to[0]
            face(p, [(x, -.95, h - .60), (x, 1.05, h - .60), (x, 1.05, h - .17), (x, -.60, h - .17), (x, -.95, h - .34)], V + "plaster_c", to)
            face(p, [(x, -1.26, h - .60), (x, -.90, h - .60), (x, -.52, h - .17), (x, -.60, h - .13), (x, -1.26, h - .49)], V + "tile_c", to)
            face(p, [(x + o, -1.28, h - .50), (x + o, -.60, h - .11), (x + o, -.60, h - .18), (x + o, -1.28, h - .57)], V + "ridge_hl", to)
            p.wire([(x + o, -1.28, h - .57), (x + o, -.60, h - .18), (x + o, 1.05, h - .18)], .6)


# ================================================================== the cloths, and somebody behind them
BAR = lambda x: 20.66 + .025 * (x - 24.6)                                # the bar they hang from
WIDE = 1.46
CLOTH = ((25.52, 9.4), (27.02, 8.6), (28.52, 8.0), (30.04, 12.7), (31.54, 12.7))      # left edge, lower end


def cloths(S):
    with S.part("frame of the cloths", cast=0) as p:
        # the left post starts behind the wall and just outside the first picture (its edge at 25.2)
        for x, low, d in ((25.36, 10.2, .02), (33.38, 12.5, -.08)):
            bamboo(p, (x, 2.76, low), (x + d, 2.76, 21.45), .15)
        bamboo(p, (24.60, 2.40, BAR(24.60)), (34.10, 2.40, BAR(34.10)), .12); bamboo(p, (24.72, 3.1, 17.2), (34.05, 3.1, 17.42), .10)
        for x in (25.38, 33.31):                                           # rope round the crossings
            z = BAR(x)
            for a in (-.10, 0, .10):
                timber(p, (x - .16, 2.24, z + a - .13), (x + .16, 2.24, z + a + .13), .06, V + "bamboo", .03, hl=False, much=0)
    dress = dict(dark=M + "cloth", mid=M + "cloth_l", deep=M + "cloth_d", light=M + "mark", line=M + "ink")
    for i, (x, low) in enumerate(CLOTH):
        S.figure(f"cloth {i}", f"village_cloth_{i}", x + WIDE / 2, 2.60 - .03 * (i % 2), low, BAR(x + WIDE / 2) + .02 - low, dict(dress, dark=M + ("cloth_b" if i % 2 else "cloth")))
    who = dict(deep=M + "walker", mid=M + "walker", light=M + "walker", line=M + "walker")
    # he walks once: when she comes up the wall, and in the turned room when she stands on the ridge
    S.figure("somebody behind the cloths", "village_shadow", 30.1, 2.42, 11.0, 3.1, who, goes=(-3.1, 0, 5.6), when=1, starts=(24.0, 30.3, 8.8, 13.0))
    S.figure("somebody behind the cloths, turned round", "village_shadow_back", 27.35, 2.42, 13.3, 3.1, who, goes=(3.0, 0, 5.4), when=2, starts=(29.8, 33.6, 15.4, 18.0))


def bamboo(p, a, b, r):
    p.cyl(a, b, r, V + "bamboo", 8)
    A, B = K.Vector(a), K.Vector(b)
    t = (B - A).normalized(); s = t.cross(K.Vector((0, -1, 0))).normalized()
    k = 1 if (s.z if abs(t.z) < .7 else s.x) > 0 else -1
    f = K.Vector((0, -r * 1.02, 0))
    face(p, [tuple(A + f + s * k * r * .22), tuple(B + f + s * k * r * .22), tuple(B + f + s * k * r * .55), tuple(A + f + s * k * r * .55)], V + "bamboo_l")
    u, long = .5, (B - A).length
    while u < long - .2:
        c = A + t * u + f * 1.05
        p.wire([tuple(c - s * r * .92), tuple(c + t * .02), tuple(c + s * r * .92)], .7)
        u += .92


def draw():
    """The drawings of this stretch, as art/ink/figures.py reads them: all sizes are shares of their height, x from the middle, z from the foot."""
    out = lambda name, d: open(f"{ROOT}/art/source/holo/{name}.json", "w").write(json.dumps(d, separators=(",", ":")))
    for i, (x, low) in enumerate(CLOTH):
        H = BAR(x + WIDE / 2) + .02 - low
        n = 9 if low < 12 else 7
        side = lambda t, e: (e - .5) * WIDE + .13 * t * t * math.sin(2.2 * t + i * 1.3) + .035 * math.sin(9 * t + i) * t       # t: 0 at the bar, 1 at its lower end
        P = lambda t, e, o=0.0: [round((side(t, e) + o) / H, 5), round(1 - t, 5)]
        band = lambda e0, e1, t0=0.0, t1=1.0: [P(t0 + (t1 - t0) * j / n, e0(j / n)) for j in range(n + 1)] + [P(t0 + (t1 - t0) * j / n, e1(j / n)) for j in range(n, -1, -1)]
        c = lambda v: (lambda s: v)
        thin = lambda m, w: (lambda s: m(s) - w * math.sin(math.pi * s) ** .6, lambda s: m(s) + w * math.sin(math.pi * s) ** .6)
        r = random.Random(70 + i)
        tones = dict(dark=[[band(c(0), c(1))]], light=[], line=[])
        tones["mid"] = [[band(c(.05), lambda s: .15 + .03 * math.sin(7 * s + i))], [band(*thin(lambda s: .63 + .025 * math.sin(5 * s + i), .032), .04, .86)]]
        tones["deep"] = [[band(lambda s: .33 + .03 * math.sin(6 * s + i), lambda s: .44 + .04 * math.sin(4 * s + 2 * i), .0, 1)], [band(lambda s: .82 + .03 * math.sin(5 * s + i), c(.985))]]
        t, j = .055 + (.045 if i % 2 else .015), (0, 1, 2, 5, 4)[i]                          # its pattern: hat, waves, hat, waves, waves
        while t * H < H - .5:
            q, m = WIDE * .27, side(t, .5) / H
            z = 1 - t
            if j % 5 in (0, 2):
                tones["light"].append([[[round(m + a * q / H, 5), round(z + b / H, 5)] for a, b in ((-1.02, -.17), (-.92, -.20), (.92, -.20), (1.02, -.17), (.12, .20), (0, .245), (-.12, .20))]])
            else:
                for o in (0, .19):
                    L = [e[:2] for e in smooth([(q * 1.3 * a, (.055 if b % 2 else -.055) - o) for b, a in enumerate((-1, -.6, -.2, .2, .6, 1))], 2)]
                    w = [.030 * min(1, .25 + min(k, len(L) - 1 - k) / 1.6) for k in range(len(L))]
                    tones["light"].append([[[round(m + a / H, 5), round(z + (b + v) / H, 5)] for (a, b), v in zip(L, w)] + [[round(m + a / H, 5), round(z + (b - v) / H, 5)] for (a, b), v in list(zip(L, w))[::-1]]])
            t += .95 / H * r.uniform(.97, 1.03); j += 1
        w = .021
        for e in (0, 1):                                                   # its outline
            tones["line"].append([[P(j / n, e, -w) for j in range(n + 1)] + [P(j / n, e, w) for j in range(n, -1, -1)]])
        tones["line"].append([[[P(1, 0)[0] - w / H, -w / H], [P(1, 1)[0] + w / H, -w / H], [P(1, 1)[0] + w / H, w / H], [P(1, 0)[0] - w / H, w / H]]])
        out(f"village_cloth_{i}", dict(about="a long blue cloth with waves and hats, hangs from a bar and hardly moves", kind="flat", tones=tones, rings=[], foot=0,
                                       bends=[dict(at=[0, 1], way=[0, -1], long=1.0, degrees=.75 if low < 12 else .6, seconds=9.0 + i * .7, late=.13 * i)]))
    for name, way in (("village_shadow", 1), ("village_shadow_back", -1)):
        out(name, dict(about="a man with a wide hat and a pole on his shoulder, one flat shadow. 12 poses = two steps", kind="flat", beat=4.6, bends=[], rings=[], foot=0, poses=[dict(tones=walker(k / 12, way)) for k in range(12)]))


def walker(t, way):
    """One drawing of his walk, 2.0 high before it becomes a share. He walks to the left; way -1: to the right."""
    f, up = 1 / 2.05, .035 * abs(math.sin(math.tau * t))
    q = lambda L, dz=up: [[round(way * x * f, 5), round((z + dz) * f, 5)] for x, z in L]
    shapes = [q([(-.64, 1.62), (-.30, 1.80), (-.06, 2.0), (.06, 2.0), (.30, 1.80), (.64, 1.62), (.30, 1.655), (-.30, 1.655)]),
              q([(-.12, 1.70), (-.13, 1.50), (-.27, 1.38), (-.30, 1.0), (-.36, .52), (.38, .50), (.31, 1.0), (.28, 1.36), (.13, 1.50), (.12, 1.70)]),
              q([(-.24, 1.36), (-.56, 1.10), (-.62, 1.24), (-.52, 1.30), (-.46, 1.22), (-.20, 1.10)]),                                  # the arm that holds the pole
              q([(-1.02, .93), (-1.0, .87), (1.52, 2.14), (1.50, 2.20)] if way > 0 else [(-1.02, .93), (-1.0, .87), (.92, 1.838), (.90, 1.898)])]      # shorter where he starts at the edge of the cloths
    for s in (0, .5):
        a = math.tau * (t + s)
        x, z = -.27 * math.cos(a), max(0.0, .15 * math.sin(a))             # the foot: forward, and lifted on its way there
        k = (x * .5 - .05, .32 + z * .5)
        shapes.append([[round(way * u * f, 5), round(v * f, 5)] for u, v in ((-.11, .62), (.11, .62), (k[0] + .09, k[1]), (x + .07, z + .07), (x + .08, z), (x - .16, z), (x - .15, z + .05), (x - .06, z + .09), (k[0] - .09, k[1]))])
    return dict(deep=[[L] for L in shapes])
