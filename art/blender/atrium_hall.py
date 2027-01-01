"""The hall on the ground floor of the place atrium. From left to right its back wall is three things: a warm room with a long white desk under the gallery, a tall
curtain of dark glass with a quiet court of bamboo behind it, and a white wall with a large round opening in which a tree stands before the sky.
The hanging ramp runs across all of it, and its foot, the arrow on the white wall and the sun on the floor are in one place."""
import math
import random

import atrium_parts as K
import atrium_people as P
import atrium_trees as T
from atrium_parts import C, F, N, circle, flat, lines, rect, roof

S = None
BACK, TOP = 9.0, 13.0                                                       # how deep the hall is, and how high
DESK, GLASS, WALL = (24.0, 33.6), (33.6, 42.6), (42.6, 58.0)                # the three parts, from x to x
HOLE = (50.5, 6.9, 3.45)                                                    # the round opening: x, height, radius


def floor():
    with S.part("floor of the hall, behind", floor=1, sun=0, line=.4) as p:
        flat(p, [(24, 2.4, 0), (41, 3.0, 0), (41, BACK, 0), (24, BACK, 0)], C + "deck_l"); flat(p, [(44, 3.0, 1), (58, 3.0, 1), (58, BACK, 1), (44, BACK, 1)], C + "deck_l")
        flat(p, [(41, 3.0, 0), (44, 3.0, 1), (44, BACK, 1), (41, BACK, 0)], C + "deck_m")
    lines("floor of the hall, joints", C + "front", [([(x, F + .13, .004), (x, BACK, .004)], .40) for x in (29, 35)] + [([(x, F + .13, 1.004), (x, BACK, 1.004)], .40) for x in (47.5, 53)], floor=1, sun=0)


def desk():
    """Under the gallery: warm wood and light, a desk that seems to float, somebody behind it, somebody before it, and a branch in flower."""
    a, b = DESK
    with S.part("hall, warm wall", sun=0, cast=0, line=.6) as p:
        p.mark(rect(a, b, 7, TOP), BACK, C + "wall_l", 0); p.mark(rect(a, b, 0, 7), BACK, N + "oak", 0); p.mark(rect(a, b, 0, 1.5), BACK - .02, N + "oak_d", 0)
    lines("hall, warm wall, boards", N + "oak", [([(x, BACK - .03, 1.5), (x, BACK - .03, 7)], .35) for x in (26.1, 28.2, 30.3, 32.4)], sun=0)
    with S.part("hall, warm wall, light", sun=0, cast=0, line=0) as p:
        p.mark(rect(a + .6, b - .6, 4.72, 4.84), BACK - .04, N + "room_l", 0); p.mark(rect(a + .6, b - .6, 4.20, 4.72), BACK - .035, N + "oak_l", 0)
    with S.part("desk", sun=0, cast=0, line=.8) as p:
        p.box(26.5, 32.0, 6.5, 7.0, 0, .18, C + "grey", skip="tkb"); p.box(26.1, 32.4, 6.2, 7.1, .18, 1.06, C + "white", top=C + "white_b", left=C + "shade_w", right=C + "wall_l", bottom=C + "belly", skip="k")
    with S.part("desk, light", sun=0, cast=0, line=0) as p:
        p.mark(rect(26.14, 32.36, .84, .92), 6.19, C + "cyan", 0); flat(p, [(26.0, 5.95, .006), (32.5, 5.95, .006), (32.5, 7.1, .006), (26.0, 7.1, .006)], C + "shade")
    lines("desk, joints", C + "white", [([(x, 6.19, .20), (x, 6.19, .82)], .4) for x in (28.2, 30.3)], sun=0)
    who = lambda *a_, **k: P.somebody(S, *a_, **k)
    who("she at the desk", "desk", 29.4, 7.25, 0, 1.76, -1, foot=.53, coat="coat_g", hair="hair", skin="skin_c")
    who("guest at the desk", "talk", 27.3, 5.6, 0, 1.82, 1, coat="coat_s", legs="trousers", hair="hair_g", skin="skin")
    x, y, z = 31.5, 6.7, 1.06                                               # the vase and its branch
    with S.part("vase", sun=0, cast=0, line=.6, clean=1) as p:
        p.lathe(x, y, [(.10, z), (.20, z + .22), (.19, z + .48), (.08, z + .72), (.10, z + .80)], C + "coat_t", 14)
    B = [[(x, z + .78), (x - .05, z + 1.5), (x + .22, z + 2.3), (x + .10, z + 3.0)], [(x - .02, z + 1.35), (x - .55, z + 1.9), (x - .80, z + 2.55)], [(x + .15, z + 2.1), (x + .75, z + 2.5), (x + 1.05, z + 2.45)], [(x - .40, z + 1.75), (x - .95, z + 1.95)]]
    with S.part("vase, branch", sun=0, cast=0, line=0, clean=1) as p:
        for i, q in enumerate(B):
            q = K.finer(q, 4); w = [(.045 if i == 0 else .032) * (1 - .6 * j / (len(q) - 1)) for j in range(len(q))]
            p.mark([K.aside(q, -v)[j] for j, v in enumerate(w)] + [K.aside(q, v)[j] for j, v in enumerate(w)][::-1], y - .02, C + "hair", 0)
    r = random.Random(5)
    with S.part("vase, blossoms", sun=0, cast=0, line=.35, clean=1) as p:
        for i, (u, v) in enumerate([(.10, 3.02), (.24, 2.72), (.02, 2.45), (.20, 2.18), (-.80, 2.58), (-.72, 2.28), (-.52, 2.0), (1.06, 2.46), (.80, 2.62), (.55, 2.32), (-.96, 1.96), (-.10, 1.72), (.10, 1.50)]):
            k = r.uniform(.13, .20); p.mark([(x + u + k * (.72 + .28 * math.cos(5 * t)) * math.cos(t), z + v + k * (.72 + .28 * math.cos(5 * t)) * math.sin(t)) for t in (math.tau * j / 20 for j in range(20))], y - .05 - i * .006, C + ("white_b", "shirt")[i % 2], 0)


def stem(p, x, lean, w, y, mat, r, top=TOP, gap=.95):
    """One bamboo, from the floor up to the ceiling: pieces that do not quite meet, each a little shorter than the one below it."""
    z = 0.0
    while z < top:
        e = min(top, z + gap * r.uniform(.85, 1.1)); u, v = x + lean * (z / top) ** 1.5, x + lean * (e / top) ** 1.5
        p.mark([(u - w, z + .03), (u + w, z + .03), (v + w * .92, e - .03), (v + w * 1.12, e), (v - w * 1.12, e), (v - w * .92, e - .03)], y, mat, 0); z = e; gap *= .985


def spray(p, x, z, way, k, y, mat, r):
    """A thin twig with a few long leaves that hang from it."""
    q = [(x + way * k * t, z + k * (.42 * t - .50 * t * t)) for t in (0, .25, .5, .75, 1)]; p.mark(K.aside(q, -.012) + K.aside(q, .012)[::-1], y, mat, 0)
    for i in range(7):
        t = .30 + .70 * i / 6; u, v = x + way * k * t, z + k * (.42 * t - .50 * t * t); a = math.radians(-90 + way * r.uniform(18, 62) * (1 if i % 2 else .55)); l = k * r.uniform(.34, .52); c, d = math.cos(a), math.sin(a); w = l * .085
        p.mark([(u, v), (u + l * .38 * c - w * d, v + l * .38 * d + w * c), (u + l * c, v + l * d), (u + l * .38 * c + w * d, v + l * .38 * d - w * c)], y, mat, 0)


def court():
    """The tall curtain of dark glass. Behind it, hardly lighter than the glass itself, stands bamboo: upright and quiet, so that it shows nobody a way."""
    a, b = GLASS; r = random.Random(12)
    with S.part("curtain of glass", sun=0, cast=0, line=.8) as p:
        p.mark(rect(a, b, 0, TOP), BACK, N + "glass", 0)
    for n, (mat, L) in enumerate((("court", ((34.1, .25, .05), (35.9, -.2, .045), (37.6, .2, .05), (39.9, -.3, .05), (41.6, .2, .045))), ("court_b", ((34.9, -.2, .085), (35.35, .30, .07), (38.5, .15, .09), (40.75, .35, .08), (41.15, -.2, .07))))):
        y = BACK - .010 - .006 * n
        with S.part(f"court behind the glass {n}", sun=0, cast=0, line=0) as p:
            for x, lean, w in L:
                stem(p, x, lean, w, y, N + mat, r)
                for z, way, k in ((r.uniform(7.0, 8.0), r.choice((-1, 1)), 1.2), (r.uniform(9.0, 9.8), r.choice((-1, 1)), 1.35), (r.uniform(10.4, 11.4), r.choice((-1, 1)), 1.25)) + (((r.uniform(3.6, 4.8), r.choice((-1, 1)), .9),) if n else ()):
                    u = x + lean * (z / TOP) ** 1.5; k = min(k, (b - .15 - u if way > 0 else u - a - .15))
                    if k > .45:
                        spray(p, u, z, way, k, y, N + mat, r)
            if n:                                                          # low leaves on the ground, where the eye comes down
                for i in range(26):
                    x = a + .3 + (b - a - .6) * (i + r.uniform(-.3, .3)) / 25; h = r.uniform(.35, .95); l = r.uniform(-.35, .35); x = min(b - .5, max(a + .5, x)); p.mark([(x - .05, .18), (x + .05, .18), (x + l * .5 + .05, .18 + h * .7), (x + l, .18 + h), (x + l * .5 - .05, .18 + h * .7)], y, N + mat, 0)
    with S.part("curtain of glass, sheen", sun=0, cast=0, line=0) as p:
        for u, w in ((34.2, .9), (36.0, .35), (39.3, 1.3)):
            p.mark([(u, 0), (u + w, 0), (min(b, u + w + 2.9), 6.2), (min(b, u + 2.9), 6.2)], BACK - .022, N + "sheen", 0)
    lines("curtain of glass, bars", N + "glass", [([(a + (b - a) * i / 5, BACK - .03, 0), (a + (b - a) * i / 5, BACK - .03, TOP)], .7) for i in range(1, 5)] + [([(a, BACK - .03, 6.3), (b, BACK - .03, 6.3)], .5)], sun=0)
    with S.part("curtain of glass, foot", sun=0, cast=0, line=0) as p:
        p.mark(rect(a + .1, b - .1, .10, .18), BACK - .04, C + "cyan", 0)


SIDE, DOWN = .42, .60                                                       # so far to the left, and so far towards us, the light of the opening goes for every cell it falls


def sun_from_the_opening():
    """The light that falls through the round opening: a long slanting oval on the floor with the tree in it as a shadow, over the end of the bench too, and a faint beam in the air."""
    x, z, r = HOLE; ring = circle(x, z, r - .05, 64); tree = T.outline("leaning", 7); tx, tz, k = TREE
    wide = (BACK + 16) / (TREE_Y + 16); tree = [[(x + (tx + k * u - x) * wide, z + (tz + k * v - z) * wide) for u, v in q] for q in tree]          # as it stands in the opening, seen from the hall
    tree = [q for q in (K.inside(q, ring) for q in tree) if len(q) > 2]

    def level(p, q, h, mat, hull=None):
        o = [(u - SIDE * (v - h), BACK - DOWN * (v - h)) for u, v in q]; o = K.inside(o, hull) if hull else o
        if len(o) > 2:
            flat(p, [(*v, h + (.006 if mat == C + "sun_w" else .010)) for v in o], mat)
    x0, x1, y0, y1, top = *BENCH, 1.46
    with S.part("sun on the floor of the hall", floor=1, sun=0, cast=0, line=0) as p:
        level(p, ring, 1.0, C + "sun_w")
    with S.part("shadow of the tree on the floor", floor=1, sun=0, cast=0, line=0) as p:
        for q in tree:
            level(p, q, 1.0, C + "deck_l")
    with S.part("sun on the bench", sun=0, cast=0, line=0) as p:
        seat, front = rect(x0, x1, y0, y1), rect(x0, x1, top - .16, top); ahead = lambda q: K.inside([(u - SIDE * (BACK - y0) / DOWN, v - (BACK - y0) / DOWN) for u, v in q], front)
        level(p, ring, top, C + "sun_w", seat); p.mark(ahead(ring), y0 - .006, C + "sun_w", 0)
        for q in tree:
            level(p, q, top, C + "white_b", seat); o = ahead(q)
            if len(o) > 2:
                p.mark(o, y0 - .010, C + "white", 0)
    with S.part("sun in the air of the hall", sun=0, cast=0, line=0) as p:  # only the side of the beam that looks at us
        n = len(ring); on = lambda u, v: (u - SIDE * (v - 1), BACK - DOWN * (v - 1), 1.012); mid = K.Vector(on(x, z)); k_ = K.Skin(p, (x, -16, 5))
        for i, (c, d) in enumerate(zip(ring, ring[1:] + ring[:1])):
            q = [K.Vector(v) for v in ((c[0], BACK - .03, c[1]), (d[0], BACK - .03, d[1]), on(*d), on(*c))]; m = (q[1] - q[0]).cross(q[3] - q[0]); out = (q[0] + q[1]) / 2 - K.Vector((x, BACK, z)); m = m if m.dot(out) > 0 else -m
            if m.y < 0:
                k_.face([tuple(v) for v in q], N + "beam", soft=True)


TREE, TREE_Y = (50.0, 1.5, 1.62), 12.6                                     # the tree behind the opening: x and height of its foot, how large, how deep
BENCH = (50.8, 54.2, 6.3, 6.92)


def opening():
    """The white wall with the round opening. Behind it a tree and the sky; before it the sun lies on the floor as a hard bright round, and a bench in it."""
    a, b = WALL; x, z, r = HOLE
    with S.part("wall with the opening", sun=0, cast=0, line=.8) as p:
        p.extrude([rect(a, b, 0, TOP), circle(x, z, r, 72)], "xz", BACK, BACK + .7, C + "white_b", front=C + "wall_l", side=C + "white", back=False)
    with S.part("wall with the opening, rim", sun=0, cast=0, line=.4) as p:
        A, B, k = circle(x, z, r + .17, 72), circle(x, z, r, 72), K.Skin(p, K.Vector((x, -16, z)))
        for i in range(72):
            j = (i + 1) % 72; k.face([(u, BACK - .02, v) for u, v in (A[i], A[j], B[j], B[i])], C + "white_b", soft=True)
    T.stand(S, "tree behind the opening", "leaning", TREE[0], TREE_Y, TREE[1], TREE[2], 7)
    lines("wall with the opening, joints", C + "wall_l", [([(u, BACK - .01, 0), (u, BACK - .01, TOP)], .4) for u in (45.2, 55.8)] + [([(a, BACK - .01, 11.3), (b, BACK - .01, 11.3)], .4)], sun=0)
    with S.part("wall with the opening, light", sun=0, cast=0, line=0) as p:
        p.mark(rect(a + .5, b - .5, 11.86, 11.98), BACK - .02, N + "room_l", 0)
    sun_from_the_opening()
    K.bench("bench of the hall", 50.8, 54.2, 6.3, 1)
    who = lambda *a_, **k: P.somebody(S, *a_, **k)
    who("somebody reads on the bench", "sit", 53.5, 6.35, 1, 1.74, -1, coat="coat_v", legs="trousers", hair="hair", skin="skin_b")
    who("somebody before the tree", "cup", 47.4, 7.4, 1, 1.74, 1, coat="coat", legs="trousers", hair="hair_b", skin="skin_c")
    K.leaf_pot("plant in the corner", 57.0, 6.9, 1, 1.45)


def above():
    """The underside of the offices over the hall, with two long slots of light in it."""
    with S.part("ceiling of the hall, slots", sun=0, cast=0, line=0) as p:
        for y in (1.2, 5.4):
            roof(p, [(34.2, y, TOP - .01), (57.4, y, TOP - .01), (57.4, y + .16, TOP - .01), (34.2, y + .16, TOP - .01)], C + "lamp_w")


def signs():
    K.big_arrow("hall, arrow up the ramp", 56.0, 5.9, 2.5, BACK, 72, 1)
    K.arrow_sign("hall, sign to the bridge", 24.25, 2.62, "left", 2, 1.6, .62)          # on the pier at the way out, so low that one sees it only from the floor of the hall
    with S.part("hall, sign post", sun=0, cast=0, line=.7, when=2, clean=1) as p:    # at the foot of the ramp in the turned room: the way goes back below it
        p.box(51.44, 51.56, 2.46, 2.58, 1, 2.72, C + "steel_c", skip="tb")
    K.arrow_sign("hall, sign back under the ramp", 51.5, 2.95, "left", 2, 2.5, .62)


def build(place):
    global S
    S = place; floor(); desk(); court(); opening(); above(); signs()
