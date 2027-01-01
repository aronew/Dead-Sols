"""The trees of the place atrium. Three kinds, each drawn by hand as a skeleton of limbs and a few heaps of leaves, so that no two look alike in one picture:
  broad    low and wide like a garden pine, its leaves lie in flat pads one above the other
  tall     slim and open, small heaps at the ends of its twigs, and the sky shows between them
  leaning  one bent trunk that leans far out, with a heavy crown at its end and a small one that grows back

A heap is one shape with an edge of leaf tips, in three tones: its dark underside, the heap itself, and where the sun falls a torn patch and a few loose leaves.
The limbs taper, fork and run in between the heaps: what lies behind them is painted first. The sun stands on the right in the room as it is drawn and in the
turned one, so every tree is there twice with the same shape, and only the light lies on the other side.
Everything is a share of the size k; shapes() gives the painted shapes from the farthest to the nearest, stand() puts a tree into the place."""
import math
import random

# a limb: its points from the root to the tip, and how wide it is at both ends. a heap: middle, half as wide, half as high, how far it is tilted, 0 behind the limbs or 1 before them
KINDS = {
    "broad": dict(
        limbs=[([(.02, 0), (-.05, .12), (-.06, .50), (.05, 1.02)], .19, .100), ([(.05, 1.00), (-.42, 1.42), (-1.02, 1.66), (-1.62, 2.02)], .085, .024), ([(.05, 1.0), (.16, 1.62), (-.08, 2.20), (-.02, 2.90)], .080, .022),
               ([(.07, 1.05), (.62, 1.36), (1.06, 1.86), (1.72, 2.10)], .078, .022), ([(-.72, 1.54), (-.80, 1.95), (-.62, 2.42)], .040, .016), ([(.86, 1.60), (.80, 2.05), (1.02, 2.50)], .038, .016), ([(-.26, 1.27), (-.50, 1.30), (-.98, 1.24)], .030, .012)],
        heaps=[(-.20, 2.05, .78, .24, 4, 0), (1.10, 2.02, .62, .20, -4, 0), (-1.10, 1.98, .60, .20, 6, 0),
               (-1.66, 2.16, .74, .27, 6, 1), (1.78, 2.24, .76, .28, -7, 1), (-.72, 2.62, .88, .31, 5, 1), (.94, 2.70, .86, .31, -5, 1), (.06, 3.12, .96, .36, 1, 1), (-1.02, 1.32, .34, .13, 8, 1)]),
    "tall": dict(
        limbs=[([(0, 0), (.02, .15), (.06, 1.1), (-.03, 2.3), (.08, 3.5), (.02, 4.75)], .105, .018), ([(.05, 1.35), (.34, 1.92), (.72, 2.30), (.90, 2.72)], .044, .014), ([(-.01, 1.85), (-.36, 2.30), (-.62, 2.86)], .042, .013),
               ([(.0, 2.60), (.38, 3.05), (.56, 3.62)], .036, .012), ([(.03, 3.05), (-.30, 3.45), (-.42, 4.02)], .032, .011), ([(.40, 2.00), (.42, 2.42), (.30, 2.74)], .022, .009), ([(-.40, 2.36), (-.74, 2.44), (-1.02, 2.40)], .024, .010), ([(.07, 3.7), (.26, 4.0), (.40, 4.40)], .022, .009)],
        heaps=[(.26, 2.78, .34, .22, 0, 0), (-.34, 3.34, .34, .24, 0, 0), (.16, 3.92, .32, .26, 0, 0),
               (.98, 2.78, .46, .30, -8, 1), (-.70, 3.00, .48, .32, 10, 1), (-1.06, 2.40, .34, .20, 6, 1), (.62, 3.68, .46, .32, -6, 1), (-.48, 4.10, .42, .30, 8, 1), (.06, 4.82, .50, .40, 0, 1), (.46, 4.42, .28, .20, -10, 1)]),
    "leaning": dict(
        limbs=[([(-.34, 0), (-.27, .15), (-.14, .55), (.26, 1.16), (.92, 1.62), (1.56, 2.14)], .165, .046), ([(1.10, 1.76), (1.62, 1.90), (2.14, 1.86)], .050, .016), ([(1.20, 1.84), (1.18, 2.34), (.98, 2.80)], .050, .016), ([(1.56, 2.12), (1.92, 2.46), (2.22, 2.60)], .040, .014),
               ([(.10, .96), (-.06, 1.52), (-.46, 2.00), (-.60, 2.46)], .060, .018), ([(-.20, 1.72), (-.02, 2.08), (.06, 2.36)], .030, .012), ([(-.14, .62), (-.44, .82), (-.66, 1.12)], .026, .011)],
        heaps=[(1.46, 2.28, .74, .32, -6, 0), (-.28, 2.22, .46, .22, 0, 0),
               (2.16, 1.90, .62, .28, -14, 1), (-.66, 2.56, .62, .33, 9, 1), (.10, 2.46, .44, .25, -4, 1), (2.14, 2.72, .68, .34, -12, 1), (.96, 2.92, .80, .36, 4, 1), (1.60, 3.22, .72, .36, -5, 1), (-.72, 1.20, .30, .15, 6, 1)])}


def _band(L, w0, w1, n=3):
    """A limb that tapers, as one outline, and its side that lies in the shade."""
    for _ in range(n):                                                       # the bends are bows
        L = [L[0]] + [v for a, b in zip(L, L[1:]) for v in ((a[0] * .75 + b[0] * .25, a[1] * .75 + b[1] * .25), (a[0] * .25 + b[0] * .75, a[1] * .25 + b[1] * .75))] + [L[-1]] if n > 1 else L
        n -= 1
    run = [0.0]
    for a, b in zip(L, L[1:]):
        run.append(run[-1] + math.dist(a, b))
    A, B = [], []
    for i, p in enumerate(L):
        a, b = L[max(0, i - 1)], L[min(len(L) - 1, i + 1)]; l = math.dist(a, b) or 1; w = w0 + (w1 - w0) * (run[i] / run[-1]) ** .8
        nx, ny = -(b[1] - a[1]) / l * w, (b[0] - a[0]) / l * w; A.append((p[0] + nx, p[1] + ny)); B.append((p[0] - nx, p[1] - ny))
    return A, B, L


def _leaf(x, z, turn, long, wide=.34):
    """One leaf, its stalk at x, z."""
    c, s = math.cos(turn), math.sin(turn); q = [(0, 0), (.38, wide * .5), (1, .02), (.50, -wide * .5)]
    return [(x + long * (u * c - v * s), z + long * (u * s + v * c)) for u, v in q]


def _heap(r, x, z, a, b, tilt, tip, droop=.30, lumps=3, skip=0.0):
    """The outline of a heap of leaves: an oval with a few bows in it, and its edge is made of leaf tips, short and long, that hang a little."""
    round_ = math.pi * (3 * (a + b) - math.sqrt((3 * a + b) * (a + 3 * b))); n = max(8, round(round_ / (tip * 1.06))); f = r.uniform(0, 6); o = []
    c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))

    def at(t, more=0.0):
        k = 1 + .13 * abs(math.sin(lumps * t / 2 + f)) + .05 * math.sin(2 * t + f); u, v = a * k * math.cos(t), b * k * math.sin(t) * (1 if math.sin(t) > 0 else .82)
        nx, ny = math.cos(t) / a, math.sin(t) / b; l = math.hypot(nx, ny); u, v = u + more * nx / l, v + more * ny / l
        return (x + u * c - v * s, z + u * s + v * c)
    for i in range(n):
        t = math.tau * (i + r.uniform(-.24, .24)) / n; d = math.tau / n; calm = .62 if math.sin(t) > .25 else 1.0                # above it is calmer than below
        l = tip * calm * (r.uniform(1.0, 1.6) if r.random() < .25 else r.uniform(.40, .85))
        side = 1 if math.cos(t) > 0 else -1; p = at(t + d * .5 * side * r.uniform(.3, 1.1), l); e = at(t + d * .10 * side, l * .62)
        q = (p[0], p[1] - droop * l); mid = (e[0], e[1] - droop * .2 * l)
        o += [at(t - d * .36, -tip * .10)] + ([mid, q] if side > 0 else [q, mid])
    return o


def shapes(kind, seed=1, sun=1, way=1, much=1.0):
    """The painted shapes of a tree, one cell of its drawing is 1: [(depth, row, outline)], the farthest first. sun: 1 the light comes from the right. way=-1: the tree is turned round."""
    r = random.Random(seed); K = KINDS[kind]; out = []; tip = .135; sun = sun * way                # the whole is turned round at the end, and with it the light
    jig = lambda v, d: v + r.uniform(-d, d)
    limbs = [([(u + (0 if z < .01 else r.uniform(-.03, .03)), z) for u, z in L], a, b) for L, a, b in K["limbs"]]
    heaps = [(jig(x, .05), jig(z, .04), a * r.uniform(.93, 1.07), b * r.uniform(.93, 1.07), t + r.uniform(-3, 3), m) for x, z, a, b, t, m in K["heaps"]]
    wood = [_band(*q) for q in limbs]

    def leaves(level, dep):
        own = [h for h in heaps if h[5] == level]; drawn = [(h, _heap(r, h[0], h[1], h[2], h[3], h[4], tip)) for h in own]
        for i, ((x, z, a, b, t, _), q) in enumerate(drawn):
            d = dep + i * .012; low = level == 0
            out.append((d, "ink", grown(q, .020))); out.append((d + .002, "leaf_c" if low else "leaf_b", q))
            if low:
                continue
            c, s = math.cos(math.radians(t)), math.sin(math.radians(t)); put = lambda u, v: (x + u * a * c - v * b * s, z + u * a * s + v * b * c)
            m = put(-.10 * sun, -.62); g = _heap(r, m[0], m[1], a * .80, b * .36, t - 5 * sun, tip * .8, .1, 4); out.append((d + .004, "leaf_c", within(g, q)))          # its underside
            m = put(.20 * sun, .30); g = _heap(r, m[0], m[1], a * .66, b * .44, t - 7 * sun, tip * .95, .45, 5); out.append((d + .006, "leaf", g))                       # where the sun falls
            for _ in range(round(a * 9 * much)):                             # and the leaves that catch it beside that
                u, v = r.uniform(-.75, .80), r.uniform(-.30, .62)
                if (u * sun - .15) ** 2 / .55 + (v - .30) ** 2 / .30 > .8:
                    p = put(u, v); out.append((d + .008, "leaf" if v > -.1 else "leaf_b", _leaf(*p, r.choice((-.5, -.9, math.pi + .5, math.pi + .9)) + r.uniform(-.3, .3), tip * r.uniform(.8, 1.3))))
            for _ in range(round(a * 3.4 * much)):                           # a few hang out of it alone
                u = r.uniform(-.9, .9); p = put(u, -1.05 * math.sqrt(1 - .7 * u * u) - r.uniform(.02, .30)); out.append((d + .003, "leaf_c", _leaf(*p, -math.pi / 2 + r.uniform(-.8, .8), tip * r.uniform(.7, 1.1))))
    leaves(0, 0.0)
    for A, B, _ in wood:
        w = .020; out.append((.10, "ink", [v for v in grown(A + B[::-1], w)]))
    for A, B, L in wood:
        out.append((.102, "bark", A + B[::-1])); far = A if sun > 0 else B; mid = [(p[0] + (q[0] - p[0]) * .30, p[1] + (q[1] - p[1]) * .30) for p, q in zip(L, far)]
        out.append((.104, "bark_d", far + mid[::-1]))
    leaves(1, .14)
    out.sort(key=lambda q: q[0])
    return [(d, m, [(u * way, v) for u, v in q][::way]) for d, m, q in out if len(q) > 2]


def outline(kind, seed=1):
    """Only what a hard shadow shows of a tree: its limbs, and its heaps a little smaller and with few large tips."""
    r = random.Random(seed); wood = [_band(*q) for q in KINDS[kind]["limbs"]]
    return [A + B[::-1] for A, B, _ in wood] + [_heap(r, x, z, a * .86, b * .80, t, .26, .1, 2) for x, z, a, b, t, _ in KINDS[kind]["heaps"]]


def grown(L, d):
    """A closed outline, wider by d all round."""
    n = len(L); o = []; turn = 1 if sum(L[i][0] * L[(i + 1) % n][1] - L[(i + 1) % n][0] * L[i][1] for i in range(n)) > 0 else -1
    for i in range(n):
        a, p, b = L[i - 1], L[i], L[(i + 1) % n]; la, lb = math.dist(a, p) or 1, math.dist(p, b) or 1
        na, nb = ((p[1] - a[1]) / la, -(p[0] - a[0]) / la), ((b[1] - p[1]) / lb, -(b[0] - p[0]) / lb); m = (na[0] + nb[0], na[1] + nb[1]); k = min(2.2, 2 / max(.35, m[0] ** 2 + m[1] ** 2))
        o.append((p[0] + m[0] * k * d * turn, p[1] + m[1] * k * d * turn))
    return o


def within(q, hull):
    """A shape pulled in until every corner of it lies inside another one: each corner that is outside goes towards the middle of that one."""
    cx, cz = sum(u for u, _ in hull) / len(hull), sum(v for _, v in hull) / len(hull); o = []
    for u, v in q:
        for _ in range(14):
            if _in(hull, u, v):
                break
            u, v = u + (cx - u) * .07, v + (cz - v) * .07
        o.append((u, v))
    return o


def _in(q, x, y):
    n = False
    for (ax, ay), (bx, by) in zip(q, q[1:] + q[:1]):
        if (ay > y) != (by > y) and x < ax + (y - ay) / (by - ay) * (bx - ax):
            n = not n
    return n


def stand(S, name, kind, x, y, z, k=1.0, seed=1, way=1, row="atrium_", when=0, **how):
    """Puts a tree into the place, its foot at x, y, z, one cell of its drawing k cells large."""
    for side in (1, 2):
        if when in (0, side):
            with S.part(f"{name}, {side}", **{**dict(sun=0, cast=0, line=0, when=side, clean=1), **how}) as p:
                for d, m, q in shapes(kind, seed, 1 if side == 1 else -1, way):
                    p.mark([(x + k * u, z + k * v) for u, v in q], y - d * k, row + m, 0)


def shade(S, name, kind, x, y, z, k=1.0, seed=1, way=1):
    """The hard shadow of its crown on a floor: the same heaps, lying flat just over it. Nobody sees them, only what they keep the sun from."""
    r = random.Random(seed)
    with S.part(name, draw=0) as p:
        for u, v, a, b, t, _ in KINDS[kind]["heaps"]:
            q = _heap(r, u * way - .28 * (v - 2.6), (v - 2.6) * .75, a * .92, b * .85, 0, .22, 0); q = [(x + k * c, y + k * d, z + .05) for c, d in q]
            p.poly(q if sum(q[i - 1][0] * q[i][1] - q[i][0] * q[i - 1][1] for i in range(len(q))) > 0 else q[::-1], "towers_white")


if __name__ == "__main__":                                                   # python3 atrium_trees.py OUT.png : all of them on one sheet, as large as in the game
    import sys
    from PIL import Image, ImageDraw
    tone = dict(ink="#24403b", leaf="#8bb79b", leaf_b="#659a83", leaf_c="#467666", bark="#cfc8cf", bark_d="#8c8ca2")
    A = 3; W, H, cell = 1900, 1000, 83 * .82; img = Image.new("RGB", (W * A, H * A), "#c9c7df"); d = ImageDraw.Draw(img)
    for i, (kind, k, seed, way) in enumerate((("leaning", 1.0, 1, 1), ("broad", 1.25, 2, 1), ("tall", 1.05, 3, 1), ("tall", 1.0, 4, -1), ("broad", 1.0, 5, -1), ("leaning", 1.3, 6, -1))):
        ox, oz = 300 + (i % 3) * 620, 480 + (i // 3) * 490
        for _, m, q in shapes(kind, seed, 1, way):
            d.polygon([((ox + u * k * cell) * A, (oz - v * k * cell) * A) for u, v in q], fill=tone[m])
    img.resize((W, H), 1).save(sys.argv[1])
