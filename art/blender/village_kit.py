"""What the river village is made of: timbers with grain, plank walls, rough stone, moss, ivy, tiled roofs with turned-up ends, houses on
crooked poles, dull lanterns, the houses in the mist. Used by village.py and its parts (village_far, _front, _low, _high).

Everything works on a Part of place_kit.py, in its own x, y, z. A house that stands at an angle to the river is built straight and turned
by frame(): `with S.part("name") as p: p.move = frame(13.55, 12.8, -35)`. Rows of the palette: all begin with village_ (art/areas/village.json, made by
make_area.py). Rows of the kind "painted" have no outline: use them for what lies flat on a surface.
"""
import math
import random

from mathutils import Matrix, Vector

V = "village_"
WATER = -1.8
BEAM, BEAM_B, BEAM_D, HL, GRAIN = V + "beam", V + "beam_b", V + "beam_d", V + "beam_hl", V + "grain"
BOARDS = (V + "board_a", V + "board_a", V + "board_b", V + "board_c")
DARK_BOARDS = (V + "board_d", V + "board_d", V + "board_c")
BLACK, GLOOM = V + "black", V + "gloom"
PLANKS = (V + "plank_a", V + "plank_a", V + "plank_b", V + "plank_c")
BLOCKS = (V + "block_a", V + "block_a", V + "block_b", V + "block_c", V + "block_c")
DARK_BLOCKS = (V + "block_d", V + "block_d", V + "block_c")
TILES = (V + "tile_a", V + "tile_a", V + "tile_b", V + "tile_c")
LEAVES = (V + "leaf_c", V + "leaf_a", V + "leaf_b")
MOSS = V + "moss_a"
FRONT, UP, DOWN, LEFT, RIGHT = (0, -1, 0), (0, 0, 1), (0, 0, -1), (-1, 0, 0), (1, 0, 0)


def frame(x, y, deg=0.0):
    """Puts a thing at x, y, its front turned by so many degrees (above 0: its right end is farther away)."""
    return Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(deg), 4, "Z")


def smooth(p, n=5):
    """A soft line through these points."""
    if len(p) < 3:
        return [tuple(q) for q in p]
    q = [tuple(2 * a - b for a, b in zip(p[0], p[1]))] + [tuple(v) for v in p] + [tuple(2 * a - b for a, b in zip(p[-1], p[-2]))]
    out = []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        for i in range(n):
            t = i / n
            out.append(tuple(.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3) for k in range(len(b))))
    return out + [tuple(p[-1])]


def face(p, pts, mat, to=FRONT, soft=False):
    """A flat shape in space that is seen from the direction to. Points may run either way round. Not for shapes with dents deeper than a hand: see patch().
    Faces of a part that meet share their corners, so the edge between them is one line. soft: a piece of something round, without lines between the pieces."""
    n = Vector((0, 0, 0))
    for a, b in zip(pts, list(pts[1:]) + [pts[0]]):
        n += Vector(a).cross(Vector(b))
    if not hasattr(p, "met"):
        p.met = {}
    i = []
    for q in pts if n.dot(Vector(to)) > 0 else list(pts)[::-1]:
        key = tuple(round(c, 4) for c in p.move @ Vector(q))
        if key not in p.met:
            p.met[key] = p.pts([q])[0]
        if p.met[key] not in i:
            i.append(p.met[key])
    if len(i) > 2:
        p.face(i, mat, soft)


def patch(p, L, y, mat, lift=0.006):
    """A patch on a wall that faces the viewer, outline in x and z."""
    p.mark(L, y, mat, lift)


def blob(r, x, z, w, h, n=7, rough=.3):
    return [(x + w * math.cos(math.tau * i / n) * r.uniform(1 - rough, 1 + rough), z + h * math.sin(math.tau * i / n) * r.uniform(1 - rough, 1 + rough)) for i in range(n)]


# ================================================================== wood
def grain(p, at, long, wide, much=1.0, mat=GRAIN):
    """Strokes along a piece of wood: long thin triangles. at(a, b): the point so far along it and across it."""
    r = p.rng
    much *= 1 if p.move[1][3] < 6 else .5                                # fewer on a house that stands farther back
    for _ in range(int(long * wide * 8.0 * much + r.random())):
        a, b, e = r.uniform(0, long * .92), r.uniform(.14, .86) * wide, r.uniform(.18, .75)
        t = min(r.uniform(.018, .034), wide * .2)
        e = min(long, a + e)
        face(p, [at(a, b - t / 2), at(a + (e - a) * .3, b + t / 2), at(e, b)], mat, p.see)


def timber(p, a, b, w, mat=BEAM, d=None, hl=True, much=1.0, see=FRONT, ends=True):
    """A squared pole from the point a to the point b, w wide as one sees it and d deep. Its middle line runs from a to b."""
    a, b, v = Vector(a), Vector(b), Vector(see)
    t = (b - a).normalized()
    s = t.cross(v).normalized()                      # to its side, seen from the front
    f = s.cross(t).normalized()
    f = f if f.dot(v) > 0 else -f
    d = d or w * .8
    q = {(i, j, k): c + s * (i * w / 2) + f * (j * d / 2) for k, c in ((0, a), (1, b)) for i in (-1, 1) for j in (-1, 1)}
    face(p, [q[-1, 1, 0], q[1, 1, 0], q[1, 1, 1], q[-1, 1, 1]], mat, f)
    for i in (-1, 1):
        face(p, [q[i, 1, 0], q[i, -1, 0], q[i, -1, 1], q[i, 1, 1]], mat, s * i)
    if ends:
        face(p, [q[i, j, 0] for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], mat, -t)
        face(p, [q[i, j, 1] for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], mat, t)
    p.see = tuple(f)
    long = (b - a).length
    at = lambda u, o, z=.006: tuple(a + t * u + s * (o - w / 2) + f * (d / 2 + z))
    if hl:                                            # its edge towards the sky, or the left one of an upright pole
        k = 1 if (s.z if abs(t.z) < .75 else -s.x) > 0 else -1
        o = lambda q_: w / 2 + k * (w / 2 - q_)
        face(p, [at(.01, o(.012)), at(long - .01, o(.012)), at(long - .01, o(w * .17)), at(.01, o(w * .17))], HL, f)
    grain(p, lambda u, o: at(u, o, .009), long, w, much)
    p.see = FRONT


def beam(p, x0, x1, y0, y1, z0, z1, mat=BEAM, hl=True, much=1.0, skip="kb"):
    """A squared timber along the axes. Its upper edge, or its left one when it stands, is worn pale."""
    p.box(x0, x1, y0, y1, z0, z1, mat, skip=skip)
    W, H = x1 - x0, z1 - z0
    up = H > W
    p.see = FRONT
    if hl:
        if up:
            patch(p, [(x0 + .012, z0), (x0 + W * .18, z0), (x0 + W * .18, z1), (x0 + .012, z1)], y0, HL)
        else:
            patch(p, [(x0, z1 - H * .18), (x1, z1 - H * .18), (x1, z1 - .012), (x0, z1 - .012)], y0, HL)
    at = (lambda a, b: (x0 + b, y0 - .009, z0 + a)) if up else (lambda a, b: (x0 + a, y0 - .009, z0 + b))
    grain(p, at, max(W, H), min(W, H), much)


def boards(p, x0, x1, z0, z1, y, mats=BOARDS, step=.42, gap=.03, much=1.0, lying=False, back=True, top=None):
    """A wall of boards at the depth y, upright or lying, with dark joints between them. top(x): its upper edge, if that is not level."""
    r = p.rng
    p.see = FRONT
    if back:
        L = [(x0, z0), (x1, z0), (x1, z1 if not top else top(x1)), (x0, z1 if not top else top(x0))]
        face(p, [(x, y, z) for x, z in L], BLACK)
    a0, a1 = (z0, z1) if lying else (x0, x1)
    n = max(1, round((a1 - a0) / step))
    a = a0
    for i in range(n):
        b = a0 + (a1 - a0) * (i + 1) / n + (r.uniform(-.06, .06) if i < n - 1 else 0)
        lo, hi = a + gap / 2, b - gap / 2
        if lying:
            L = [(x0, lo), (x1, lo), (x1, hi), (x0, hi)]
        else:
            L = [(lo, z0), (hi, z0), (hi, top(hi) if top else z1), (lo, top(lo) if top else z1)]
        patch(p, L, y, r.choice(mats), .012)
        H = (x1 - x0) if lying else (min(L[2][1], L[3][1]) - z0)
        if not lying:
            patch(p, [(lo, z0), (lo + .028, z0), (lo + .028, z0 + H), (lo, z0 + H)], y, V + "board_hl", .017)
        else:
            patch(p, [(x0, hi - .028), (x1, hi - .028), (x1, hi), (x0, hi)], y, V + "board_hl", .017)
        at = (lambda u, o, lo=lo: (x0 + u, y - .018, lo + o)) if lying else (lambda u, o, lo=lo: (lo + o, y - .018, z0 + u))
        grain(p, at, H, hi - lo, .55 * much)
        a = b


def planks(p, x0, x1, z, y0=-1.3, y1=.68, thick=.34, step=.78, r=None, ends=0):
    """Thick planks across the way: worn tops, dark joints, chipped front ends with a pale edge. For a part with floor=1."""
    r = r or p.rng
    n = max(1, round((x1 - x0) / step))
    xs = [x0 + (x1 - x0) * i / n + (r.uniform(-.09, .09) if 0 < i < n else 0) for i in range(n + 1)]
    lean = [r.uniform(-.10, .10) if 0 < i < n else 0 for i in range(n + 1)]
    g = .017
    for x, l in zip(xs, lean):                                             # dark under every joint, never one sheet under all of them: floors are cut at y 0, and its back half would lie over the front one
        a, b, m = max(x0, x - .035), min(x1, x + .035), y1 * .5 + y0 * .5
        face(p, [(a, y0 + .03, z - .03), (b, y0 + .03, z - .03), (min(x1, b + l), y1, z - .03), (max(x0, a + l), y1, z - .03)], V + "crack", UP)
    face(p, [(x0, y0 + .03, z - thick + .02), (x1, y0 + .03, z - thick + .02), (x1, y0 + .03, z - .02), (x0, y0 + .03, z - .02)], BLACK)
    face(p, [(x0, y0, z - thick), (x1, y0, z - thick), (x1, y1, z - thick), (x0, y1, z - thick)], GLOOM, DOWN)
    for i, (a, b) in enumerate(zip(xs, xs[1:])):
        a, b, la, lb = a + g, b - g, lean[i], lean[i + 1]
        h, dz = thick - r.uniform(0, .03), r.uniform(0, .014)
        face(p, [(a, y0, z), (b, y0, z), (b + lb, y1, z), (a + la, y1, z)], PLANKS[r.randrange(4)], UP)
        c = .035                                                           # the front end with its corners worn round
        patch(p, [(a + c, z - h), (b - c, z - h), (b, z - h + c), (b, z - c), (b - c, z - dz), (a + c, z - dz), (a, z - c), (a, z - h + c)], y0, V + "front", 0)
        patch(p, [(a + c, z - .05), (b - c, z - .05), (b - c * .6, z - dz), (a + c * .6, z - dz)], y0, V + "front_hl", .004)
        p.see = FRONT
        grain(p, lambda u, o, a=a: (a + .05 + u, y0 - .007, z - h + .03 + o), b - a - .1, h - .1, 1.5)
        for _ in range(3):                                                 # cracks and worn places on the top
            x, y = r.uniform(a + .07, b - .07), r.uniform(y0 + .05, y1 - .5)
            e = min(y1, y + r.uniform(.3, 1.2)); q = r.uniform(.012, .024)
            face(p, [(x - q, y, z + .004), (x + q, y, z + .004), (x + r.uniform(-.03, .03), e, z + .004)], V + "plank_grain" if r.random() < .7 else V + "plank_worn", UP)
    if ends:
        for x, to in ((x0, LEFT), (x1, RIGHT)):
            face(p, [(x, y0, z - thick), (x, y1, z - thick), (x, y1, z), (x, y0, z)], V + "front", to)


def rail(p, x0, x1, y, z, h=1.2, step=.32, mat=BEAM, posts=(), thin=.05):
    """The wooden railing of a gallery: many thin uprights between three level bars."""
    n = max(1, round((x1 - x0) / step))
    for i in range(1, n):
        x = x0 + (x1 - x0) * i / n
        p.box(x - thin, x + thin, y + .32, y + .38, z, z + h, BEAM_D, skip="kbt")
    for a, b, o in ((.12, .27, .05), (.70, .80, .05), (.97, 1.12, .08)):
        beam(p, x0, x1, y - o, y + .06, z + h * a, z + h * b, mat, much=.5, skip="klr")
    for x in posts:
        beam(p, x - .12, x + .12, y - .11, y + .11, z - .22, z + h + .3, BEAM_B, much=.5, skip="kb")
        p.box(x - .15, x + .15, y - .14, y + .14, z + h + .28, z + h + .40, BEAM, skip="k")


def trunk(p, pts, r0, r1=None, mat=BEAM_D, n=7):
    """A crooked fir trunk through these points."""
    p.tube(smooth(pts, 3), r0, mat, n, True, r1 or r0 * .9)


def moss_edge(r, X, z, h, n):
    """The upper edge of moss, from right to left (X(0) to X(1)): round tufts, each of its own height."""
    out = [(X(0), z)]
    for i in range(n):
        t = z + h * r.uniform(.1, 1)
        out += [(X((i + .22) / n), t - h * .10), (X((i + .55) / n), t), (X((i + .86) / n), t - h * .18), (X((i + 1) / n), z + h * r.uniform(-.25, .1))]
    return out


def pile(p, x, y, z0, z1, w=.6, mat=BEAM_B, lean=0.0, moss=.5, d=None):
    """A squared pile in the river, green where the water reaches. z0: its foot."""
    d = d or w * .85
    timber(p, (x + lean, y, z0), (x, y, z1), w, mat, d, much=1.2, ends=False)
    if moss:
        r, h, yf = p.rng, z1 - z0, y - d / 2
        X = lambda z, o: x + lean * (1 - (z - z0) / h) + o * w
        n = 7
        wet = [(X(z0, -.5), z0), (X(z0, .5), z0)] + moss_edge(r, lambda t: X(z0 + moss * 1.6, .5 - t), z0 + moss * 1.5, moss * .25, 3)
        patch(p, wet, yf, V + "wetwood", .010)
        top = moss_edge(r, lambda t: X(z0 + moss, .5 - t), z0 + moss * .55, moss * .55, 5)
        patch(p, [(X(z0, -.5), z0), (X(z0, .5), z0)] + top, yf, MOSS, .014)
        for _ in range(5):
            patch(p, blob(r, X(z0, r.uniform(-.38, .38)), z0 + moss * r.uniform(.05, .85), r.uniform(.03, .08), r.uniform(.03, .06), 6), yf, r.choice((V + "moss_b", V + "moss_b", V + "moss_c")), .018)


# ================================================================== stone and what grows on it
def stone(p, x0, x1, z0, z1, y, course=.66, mats=BLOCKS, moss=.25, gap=.05, long=1.0, back=True, fine=1.0, r=None, top=None):
    """A wall of rough blocks with worn round corners, at the depth y. moss: how much of it grows in the joints, most at its foot."""
    r = r or p.rng
    n = max(1, round((z1 - z0) / course))
    if back:
        face(p, [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], V + "joint")
    zs = [z0 + (z1 - z0) * i / n + (r.uniform(-.05, .05) if 0 < i < n else 0) for i in range(n + 1)]
    for i in range(n):
        a, b, x = zs[i], zs[i + 1], x0
        while x < x1 - .02:
            e = x + r.uniform(.62, 1.5) * course * 1.35 * long
            if x1 - e < .4 * course:
                e = x1
            block(p, x + gap / 2, e - gap / 2, a + gap / 2, b - gap / 2, y - .01, r.choice(mats), r, fine)
            if r.random() < moss * (1.7 - 1.4 * i / n):
                mossy(p, x + gap, e - gap, a + gap / 2, a + gap / 2 + (b - a) * r.uniform(.25, .8), y - .02, r)
            x = e


def block(p, a, b, z0, z1, y, mat, r, fine=1.0):
    q = min(.13, (z1 - z0) * .25, (b - a) * .25) * r.uniform(.7, 1.25)
    k = [q * r.uniform(.6, 1.3) for _ in range(4)]
    dark = mat in DARK_BLOCKS[:1]
    patch(p, [(a + k[0], z0), (b - k[1], z0), (b, z0 + k[1]), (b, z1 - k[2]), (b - k[2], z1), (a + k[3], z1), (a, z1 - k[3]), (a, z0 + k[0])], y, mat)
    if not dark and fine > .4:
        h = (z1 - z0)
        patch(p, [(a + k[3], z1), (b - k[2], z1), (b - k[2] * 1.5, z1 - .06), (a + k[3] * 1.5, z1 - .06)][::-1], y, V + "block_hl", .010)
        r.random() < .65 and patch(p, [(a + k[0], z0), (b - k[1], z0), (b, z0 + k[1]), (b, z0 + h * .45), (b - .07, z0 + h * .3), (b - .09, z0 + .09), (a + .1, z0 + .08)], y, V + "block_sh", .010)
    for _ in range(int((b - a) * (z1 - z0) * 2.0 * fine + r.random())):              # stains
        patch(p, blob(r, r.uniform(a + .14, max(a + .15, b - .14)), r.uniform(z0 + .12, max(z0 + .13, z1 - .12)), r.uniform(.03, .10), r.uniform(.02, .06), 6), y, r.choice((V + "block_sh", V + "block_sh", V + "block_hl")) if not dark else V + "block_c", .012)
    if r.random() < .28 * fine:
        x = r.uniform(a + .15, max(a + .16, b - .15)); w = r.uniform(-.1, .1)
        p.wire([(x, y - .016, z1), (x + w * .6, y - .016, z1 - (z1 - z0) * .3), (x + w * 1.4, y - .016, z1 - (z1 - z0) * r.uniform(.45, .7))], .45)


def mossy(p, x0, x1, z0, z1, y, r=None, dots=1.0):
    """A green cushion that climbs from below."""
    r = r or p.rng
    n = max(2, int((x1 - x0) / .34))
    patch(p, [(x0, z0), (x1, z0)] + moss_edge(r, lambda t: x1 - (x1 - x0) * t, z0 + (z1 - z0) * .5, (z1 - z0) * .5, n), y, MOSS)
    for _ in range(int((x1 - x0) * 2.6 * dots) + 1):
        patch(p, blob(r, r.uniform(x0 + .04, x1 - .04), z0 + (z1 - z0) * r.uniform(.1, .7), r.uniform(.025, .075), r.uniform(.02, .05), 6), y, r.choice((V + "moss_b", V + "moss_b", V + "moss_c")), .010)


def leaf(p, x, y, z, a, n, mat, shade=None, ink=V + "line"):
    """One leaf, with its point in the direction a, n long: a dark one, the coloured one before it, its lower half in the tone shade. No ink lines of its own."""
    c, s = math.cos(a), math.sin(a)

    def L(k, up=1.0, dn=1.0):
        q = lambda u, v: (x + n * (u * c - v * s), z + n * (u * s + v * c))
        return [q(.5 + (u - .5) * k, v * k) for u, v in ((0, 0), (.17, -.21 * dn), (.42, -.29 * dn), (.72, -.20 * dn), (1.02, .02), (.70, .22 * up), (.40, .30 * up), (.16, .21 * up)) if v or u in (0, 1.02)]
    if ink:
        p.mark(L(1 + .055 / n), y, ink, 0)
    p.mark(L(1), y, mat, .004)
    if shade:
        p.mark(L(1, -.06 if s * 0 + c > 0 else 1.0, 1.0 if c > 0 else -.06), y, shade, .008)


def bush(p, x, y, z, w, h, n=26, size=.3, seed=1, up=False, deep=.25):
    """Leaves round a dark heart: ivy that hangs on a wall, or a fern on a step (up). It reads as one dark mass; only the leaves in its upper third are pale."""
    r, deep = random.Random(seed), max(deep, .014 * n)
    for _ in range(max(4, n // 6)):
        a, d, q = r.uniform(0, 6.3), r.random() ** .5 * .55, min(w, h) * r.uniform(.38, .52)
        patch(p, blob(r, x + w * d * math.cos(a), z + h * d * math.sin(a) + (h * .4 if up else 0), q, q * .9, 8, .15), y + .02, V + "moss_c", 0)
    way = lambda a: a + r.uniform(-.5, .5) if up else r.uniform(-2.7, -.3)
    for i in range(n // 2):                                               # dark leaves without a line: the edge of the heart
        a, d = r.uniform(.2, 2.9) if up else r.uniform(0, 6.3), r.uniform(.55, 1.0)
        leaf(p, x + w * d * math.cos(a), y - .001 * i, z + h * d * math.sin(a), way(a), size * r.uniform(1.0, 1.4), V + "moss_c", None, None)
    order = list(range(n)); r.shuffle(order)
    for i, k in enumerate(order):                                         # evenly spread, in any order from back to front
        t, d, a = i / n, ((k + .5) / n) ** .5, (k * 2.39996 + r.uniform(-.25, .25)) % math.tau
        if up:
            a = .25 + a / math.tau * 2.65
        b = way(a)
        k = math.sin(a) * d + r.uniform(-.22, .22)                         # how high it sits in the bunch
        m = 2 if k > .42 and t > .35 else 1 if k > -.25 and t > .2 or r.random() < .16 else 0
        leaf(p, x + w * d * math.cos(a), y - deep * t - .02, z + h * d * math.sin(a), b, size * r.uniform(.72, 1.25), LEAVES[m], LEAVES[1] if m == 2 else None)


# ================================================================== roofs
def tiles(p, A, B, C, D, rows=8, cols=14, sag=.2, caps=True, r=None, fine=1.0):
    """A slope of loose clay tiles, laid in rows that run down it, each lying over the next one below. A left, B right end of its eaves; C right, D
    left end of its ridge."""
    r = r or p.rng
    A, B, C, D = (Vector(q) for q in (A, B, C, D))
    n = (B - A).cross(D - A).normalized()
    n = n if n.z > 0 else -n
    S = lambda t: Vector((0, 0, -sag * math.sin(math.pi * t)))
    at = lambda a, t, h=0.0: tuple((D + (A - D) * t) * (1 - a) + (C + (B - C) * t) * a + S(t) + n * h)
    for i in range(3):                                                    # the board under them, in three pieces that follow the sag
        t0, t1 = i / 3, (i + 1) / 3
        face(p, [at(0, t0), at(1, t0), at(1, t1), at(0, t1)], V + "tile_gap", n)
    g = .10
    for i in range(cols):
        a0, a1 = (i + g / 2) / cols, (i + 1 - g / 2) / cols
        w, off = a1 - a0, r.uniform(0, .75)
        ts = [0.0] + [min(1, (j + off + r.uniform(-.07, .07)) / rows) for j in range(1 if off < .3 else 0, rows) if .25 < j + off < .95 * rows] + [1.0]
        for t0, t1 in zip(ts, ts[1:]):
            m = r.choice(TILES)
            e, dt = min(1.012, t1 + .06 / rows), .30 / rows
            edge = [at(a0 + w * q, min(1.02, e + dt * h - dt * .4), .055) for q, h in ((0, 0), (.18, .55), (.5, 1), (.82, .55), (1, 0))]
            face(p, [at(a0, t0, .012), *edge, at(a1, t0, .012)], m, n)
            face(p, [at(a0 + w * .68, t0, .018), at(a0 + w * .74, e, .060), at(a1, e - dt * .4, .060), at(a1, t0, .018)], V + "tile_sh", n)
            if fine > .5 and r.random() < .6:
                face(p, [at(a0 + w * .14, t0 + (e - t0) * .30, .03), at(a0 + w * .16, e - dt * .2, .062), at(a0 + w * .38, e + dt * .1, .062), at(a0 + w * .34, t0 + (e - t0) * .30, .03)], V + "tile_hl", n)
                face(p, [at(a0, t0, .020), at(a1, t0, .020), at(a1, t0 + (e - t0) * .20, .028), at(a0, t0 + (e - t0) * .20, .028)], V + "tile_sh", n)
            p.wire(edge, .62)
    if caps:                                                              # the round pale ends of the lowest tiles
        for i in range(cols):
            a0, w = i / cols, 1 / cols
            top = [at(a0 + w * q, 1.0, .06) for q in (.97, .03)]
            low = [tuple(Vector(at(a0 + w * q, 1.0)) + Vector((0, 0, -h))) for q, h in ((.03, .04), (.2, .12), (.5, .17), (.8, .12), (.97, .04))]
            f = (0, -1, .3) if n.y < 0 else (0, 1, .3)
            face(p, [tuple(Vector(q) + Vector((0, -.03 if n.y < 0 else .03, 0))) for q in top + low], V + "ridge", f)
            p.wire([tuple(Vector(q) + Vector((0, -.036 if n.y < 0 else .036, 0))) for q in low], .7)
    return at


def ridge(p, a, b, h=.2, curl=.7, d=.24, tip=.75, ends=(1, 1), joints=.45, mat=V + "ridge", hl=V + "ridge_hl", fine=5):
    """The pale top of a roof from the point a to the point b, its ends turned up."""
    (x0, y0, z0), (x1, y1, z1) = a, b
    path = []
    if ends[0]:
        path += [(x0 - .55 * curl, y0, z0 + tip * curl), (x0 - .50 * curl, y0, z0 + .38 * curl), (x0 - .22 * curl, y0, z0 + .07 * curl)]
    path += [(x0 + (x1 - x0) * i / 4, y0 + (y1 - y0) * i / 4, z0 + (z1 - z0) * i / 4 - .06 * math.sin(math.pi * i / 4) * curl) for i in range(5)]
    if ends[1]:
        path += [(x1 + .22 * curl, y1, z1 + .07 * curl), (x1 + .50 * curl, y1, z1 + .38 * curl), (x1 + .55 * curl, y1, z1 + tip * curl)]
    q = smooth(path, max(2, fine - 2))
    ribbon(p, q, h, d, mat, hl, joints, ends)


def ribbon(p, q, h, d, mat, hl, joints=.45, ends=(1, 1)):
    """A squared band that stands on this line, thin at its turned-up ends."""
    m = len(q)
    lo, hi = [], []
    for i, c in enumerate(q):
        e, o = Vector(q[min(m - 1, i + 1)]), Vector(q[max(0, i - 1)])
        t = (e - o).normalized()
        u = Vector((0, -1, 0)).cross(t)
        u = (u if u.z > 0 or abs(u.z) < .3 and True else -u).normalized()
        if t.x < 0:
            u = -u if u.z < 0 else u
        k = min(1.0, min(i if ends[0] else 99, m - 1 - i if ends[1] else 99) / 5)
        lo.append(Vector(c)); hi.append(Vector(c) + u * h * (.30 + .70 * k))
    f = Vector((0, -d / 2, 0))
    for i in range(m - 1):
        a, b, c, e = lo[i], lo[i + 1], hi[i + 1], hi[i]
        face(p, [tuple(a + f), tuple(b + f), tuple(c + f), tuple(e + f)], mat)
        face(p, [tuple(e + f), tuple(c + f), tuple(c - f), tuple(e - f)], hl, tuple(c - a + e - b), True)
        face(p, [tuple(a - f), tuple(b - f), tuple(c - f), tuple(e - f)], mat, (0, 1, 0))
        k = .62
        g = Vector((0, -.006, 0))
        face(p, [tuple(a.lerp(e, k) + f + g), tuple(b.lerp(c, k) + f + g), tuple(c + f + g), tuple(e + f + g)], hl)
    for i, c in ((0, -1), (m - 1, 1)):
        face(p, [tuple(lo[i] + f), tuple(hi[i] + f), tuple(hi[i] - f), tuple(lo[i] - f)], mat, (c, 0, 0))
    if joints:
        run = 0.0
        for i in range(1, m - 1):
            run += (lo[i] - lo[i - 1]).length
            if run > joints:
                run = 0.0
                p.wire([tuple(lo[i] + f * 1.05), tuple(hi[i] + f * 1.05)], .6)


# ================================================================== light, windows, small things
def lantern(S, name, x, y, z, h=1.0, lit=.42, only="", tassel=True, fog=0.0, glow=True, n=14, when=0):
    """A red paper lantern that hangs from the height z, h high. The dull ones of the village: lit .42."""
    r, top = h * .36, z - .22 * h
    low = top - h
    how = dict(sun=0, cast=0, fog=fog, when=when, **({"only": only} if only else {}))
    prof = [(.62, 0), (.93, .12), (1, .30), (1, .70), (.93, .88), (.62, 1)]
    burns = lit > .9
    n = max(n, 20) if burns and h >= 1 else n
    rows = 4 if h >= 1 else 2
    with S.part(name, **how) as p:
        p.lathe(x, y, [(r * q, top - h * t) for q, t in prof][::-1], V + "lan", n)
        for a, b in ((top - .02 * h, top + .09 * h), (low - .09 * h, low + .02 * h)):
            p.lathe(x, y, [(r * .56, a), (r * .56, b)], V + "lan_rib", n)

        def wide(t):                                                       # how wide the paper is at this height
            for (q, u), (w, v) in zip(prof, prof[1:]):
                if t <= v:
                    return q + (w - q) * (t - u) / (v - u)
            return prof[-1][0]

        def glow_on(w, k, t0, m, row, o):                                  # an oval in upright strips, each bent down the paper: it touches it everywhere and has no edge of its own
            at = lambda u, t: (x + r * u, y - r * math.sqrt(max(.02, wide(t) ** 2 - u * u)) - o, top - h * t)
            us = [-w * math.cos(math.pi * i / m) for i in range(m + 1)]
            hs = [k * math.sqrt(max(0, 1 - (u / w) ** 2)) for u in us]
            for u0, u1, a, b in zip(us, us[1:], hs, hs[1:]):
                for j in range(rows):
                    c, d = -1 + 2 * j / rows, -1 + 2 * (j + 1) / rows
                    L = [at(u0, t0 + b_ * a) if q == 0 else at(u1, t0 + b_ * b) for q, b_ in ((0, d), (1, d), (1, c), (0, c))]
                    face(p, L[:4] if a > 1e-6 and b > 1e-6 else ([L[0], L[1], L[2]] if a <= 1e-6 else [L[0], L[1], L[3]]), row and V + row, FRONT)
        for q in ((.66, .37, .54, 8, "then_red", .014), (.48, .27, .57, 8, "then_lit", .020), (.27, .15, .60, 6, "then_hot", .026)) if burns else ((.60, .31, .56, 6, "lan_hot", .016), (.42, .20, .62, 6, "lan_warm", .022), (.20, .10, .66, 6, "lan_core", .028)):
            glow_on(*q[:3], q[3] if h >= 1 else 6, q[4], q[5] * h)
        for u in () if burns and h < 1 else (-.86, -.52, -.17, .17, .52, .86):       # its ribs. On a small one they would only be scribble
            p.wire([(x + r * u * k, y - r * math.sqrt(max(.0, k * k - (u * k) ** 2)) - .034 * h, top - h * t) for k, t in ((.66, .01), (.95, .12), (1, .3), (1, .5), (1, .7), (.95, .88), (.66, .99))], .45)
        p.wire([(x, y, z + .06), (x, y, top + .08 * h)], .8)
        if tassel:
            p.box(x - .03 * h, x + .03 * h, y - .03 * h, y + .03 * h, low - .22 * h, low - .09 * h, V + "lan_rib", skip="kb")
            p.extrude([(x - .035 * h, low - .20 * h), (x + .035 * h, low - .20 * h), (x + .08 * h, low - .55 * h), (x - .08 * h, low - .55 * h)][::-1], "xz", y - .04 * h, y + .04 * h, V + "lan", back=False)
    if glow:
        S.shine(x, y - r - .06, low + .38 * h, 1.7 * h, V + "lan_glow", .13 + .25 * max(0, lit - .42), only=only, when=when)


def window(p, x0, x1, z0, z1, y, nx=3, nz=3, lit=None, fr=.10, mat=BEAM, pane=V + "pane"):
    """A lattice window: dark panes with a pale slanted glare, thin bars, a frame that stands out. lit: another row for its panes."""
    patch(p, [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], y, lit or pane, .02)
    if lit:
        patch(p, [(x0, z0), (x1, z0), (x1, z0 + (z1 - z0) * .5), (x0, z0 + (z1 - z0) * .5)], y, V + "lit_hot", .024)
    else:
        w = x1 - x0
        patch(p, [(x0 + w * .12, z0), (x0 + w * .40, z0), (x0 + w * .82, z1), (x0 + w * .56, z1)], y, V + "pane_hl", .024)
    b = .032
    for i in range(1, nx):
        x = x0 + (x1 - x0) * i / nx
        p.box(x - b, x + b, y - .06, y - .02, z0, z1, mat, skip="ktb")
    for i in range(1, nz):
        z = z0 + (z1 - z0) * i / nz
        p.box(x0, x1, y - .07, y - .02, z - b, z + b, mat, skip="klr")
    if fr:
        beam(p, x0 - fr, x1 + fr, y - .11, y, z1, z1 + fr, mat, much=.4, skip="k"); beam(p, x0 - fr, x1 + fr, y - .13, y, z0 - fr, z0, mat, much=.4, skip="k")
        beam(p, x0 - fr, x0, y - .10, y, z0, z1, mat, much=.4, skip="ktb"); beam(p, x1, x1 + fr, y - .10, y, z0, z1, mat, much=.4, skip="ktb")


def blind(p, x0, x1, z0, z1, y, n=None):
    """A bamboo blind that hangs a little crooked."""
    r = p.rng
    n = n or int((z1 - z0) / .10)
    face(p, [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], V + "blind_b")
    for i in range(n):
        a, w = z1 - (z1 - z0) * i / n, .02 * math.sin(i * 1.3)
        patch(p, [(x0 + w, a - (z1 - z0) / n * .74), (x1 + w, a - (z1 - z0) / n * .74), (x1 + w, a), (x0 + w, a)], y, V + "blind_a" if r.random() < .8 else V + "blind_hl", .008)
    for q in (.2, .5, .8):
        x = x0 + (x1 - x0) * q
        patch(p, [(x - .012, z0), (x + .012, z0), (x + .012, z1), (x - .012, z1)], y, GRAIN, .012)
    p.wire([(x0, y - .014, z0), (x1, y - .014, z0), (x1, y - .014, z1), (x0, y - .014, z1), (x0, y - .014, z0)], .8)


def maize(p, x, y, z, n=5):
    r = p.rng
    for i in range(n):
        u, h = x + i * .30, r.uniform(.75, 1.25)
        p.wire([(u, y, z + .1), (u + .03, y, z - h)], .7)
        for j in range(int(h / .15)):
            leaf(p, u, y - .02 - .01 * j, z - .12 - j * .15, -1.2 - (j % 2) * .8, .25, V + "maize", V + "blind_a")


def plaster(p, x0, x1, z0, z1, y, wins=(), shade=(.62, .34)):
    """An old white wall, the one calm pale surface of a house: one hard shadow of the eaves with a slanted edge, two or three flaked places low at its right end
    and beside a window, dark bricks in them. For a part with sun=0. wins: its windows (x0, x1, z0, z1). shade: how far down the shadow reaches at the left and at the right end."""
    r, w, h = p.rng, x1 - x0, z1 - z0
    face(p, [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], V + "plaster")
    a, b = shade
    patch(p, [(x0, z1 - h * a), (x0 + w * .34, z1 - h * b * .98), (x1, z1 - h * b * .66), (x1, z1), (x0, z1)], y, V + "plaster_s", .006)
    spots = [(x1 - .52, z0 + h * .13, .50, .34)] + [(b1 + .34, b2 + (b3 - b2) * .62, .24, .34) for _, b1, b2, b3 in wins[-1:] if b1 + .7 < x1] + ([(x0 + w * .60, z0 + .10, .30, .16)] if w > 5 else [])
    for x, z, q, k in spots:
        L = [(min(x1, max(x0, u)), min(z1, max(z0, v))) for u, v in blob(r, x, z, q, k, 11, .30)]
        patch(p, L, y, V + "plaster_c", .010)
        for c in range(3):                                                 # bricks, only well inside it
            for d in (-1, 0, 1):
                u, v = x + d * q * .52 + (c % 2) * q * .24 - q * .12, z + (c - 1) * k * .44
                if ((u - x) / q) ** 2 + ((v - z) / k) ** 2 < .30:
                    patch(p, [(u - q * .22, v - k * .16), (u + q * .22, v - k * .16), (u + q * .22, v + k * .16), (u - q * .22, v + k * .16)], y, V + "brick", .014)


# ================================================================== a house on its poles
def house(S, name, x, y, deg, w, d, zf, ze, zr, seed=1, white=None, wins=(), wz=(1.05, .55), gallery=1.0, over=.75, rows=9, tile=.42, curl=.62, foot=WATER, porch=True, rise=1.15, lean=.45, fine=1.0, fog=0.0, more=None, ends=(1, 1), behind=True):
    """A house, its front along the river: w wide, d deep, floor at zf, eaves at ze, ridge at zr. x, y: its left front corner, deg: how far it is turned. white: from this
    height on its walls are plastered. wins: windows, from and to as shares of its width. gallery: so far behind its railing stands the wall. foot: where its poles end; None:
    it has none. more(p): what else belongs to its front, in its own x, y, z."""
    F, r = frame(x, y, deg), random.Random(seed)
    part = lambda what, **how: _part(S, f"{name}, {what}", F, seed, fog=fog, **how)
    if foot is not None:                                                  # ---- poles: crooked, thin, no two alike
        n = max(2, int(w / 1.75))
        xs = [.25 + (w - .5) * i / n for i in range(n + 1)]
        h = zf - foot
        with part("poles behind", line=.7) as p:
            for u in xs:
                timber(p, (u + r.uniform(-.7, .7) * lean, d * .92, foot), (u, d * .92, zf), .3, BEAM_D, hl=False, much=.3, ends=False)
            for u in xs[:-1]:
                timber(p, (u + .9 + r.uniform(-.6, .6) * lean, d * .5, foot), (u + .5, d * .5, zf), .28, BEAM_D, hl=False, much=.4, ends=False)
            beam(p, .1, w - .1, d * .5 - .2, d * .5 - .05, foot + h * .62, foot + h * .62 + .2, BEAM_D, hl=False, much=.4, skip="k")
        with part("poles") as p:
            for i, u in enumerate(xs):
                o = r.uniform(-1, 1) * lean
                pile(p, u, .22, foot, zf - .3, .30, BEAM_D if i % 3 == 1 else BEAM, o, .42)
                if h > 2.5 and i < n:
                    q = u + (xs[1] - xs[0]) * r.uniform(.85, 1.15)
                    if i % 2:
                        timber(p, (q, -.17, foot + h * r.uniform(.30, .42)), (u + .16, -.17, zf - .52), .17, BEAM_D, .14, much=.5)
                    else:
                        timber(p, (u + o * .5, -.17, foot + h * r.uniform(.34, .46)), (min(w - .2, q), -.17, zf - .52), .19, BEAM_D, .14, much=.5)
    wv = gallery
    with part("body") as p:
        face(p, [(0, 0, zf - .42), (w, 0, zf - .42), (w, d, zf - .42), (0, d, zf - .42)], BLACK, DOWN)
        face(p, [(0, 0, zf), (w, 0, zf), (w, wv, zf), (0, wv, zf)], BEAM_D, UP)
        m = zf if white is True else white if white else ze
        if m > zf:
            boards(p, 0, w, zf, m, wv)
        if white:
            if m > zf:
                beam(p, 0, w, wv - .08, wv + .02, m - .12, m + .12, BEAM_D, much=.5)
        for a, b in wins:
            window(p, w * a, w * b, zf + wz[0], ze - wz[1], wv, max(2, round(w * (b - a) / .42)), 3)
        k = max(2, int(w / 2.6))
        for i in range(k + 1):
            u = .13 + (w - .26) * i / k
            if any(w * a - .3 < u < w * b + .3 for a, b in wins):
                continue
            beam(p, u - .13, u + .13, wv - .12, wv, zf, ze - .34, BEAM, much=.6, skip="kbt")     # up to the beam, not behind it
        beam(p, 0, w, wv - .13, wv, ze - .34, ze - .12, BEAM_D, much=.6)
    if white:
        with part("plaster", sun=0) as p:
            plaster(p, 0, w, m, ze, wv, [(w * a, w * b, zf + wz[0], ze - wz[1]) for a, b in wins])
    for side, u, to in (("left side", 0, LEFT), ("right side", w, RIGHT)):  # ---- its two ends
        with part(side) as p:
            q = lambda a, b, z0, z1, mat, o=.0: face(p, [(u + to[0] * o, a, z0), (u + to[0] * o, b, z0), (u + to[0] * o, b, z1), (u + to[0] * o, a, z1)], mat, to)
            q(wv, d, zf, ze, BLACK if not white or m > zf else V + "plaster_c")
            k = max(1, round((d - wv) / .45))
            for i in range(k):
                a, b = wv + (d - wv) * i / k + .02, wv + (d - wv) * (i + 1) / k - .02
                if m > zf:
                    q(a, b, zf, m, r.choice(DARK_BOARDS), .01)
            if white:
                q(wv, d, m, ze, V + "plaster_c", .012)
            gm = V + "board_c" if not white else V + "plaster_c"
            face(p, [(u, .4, ze), (u, d, ze), (u, d * .5, zr - .15)], gm, to)
            for a, b, z0, z1, mat in ((wv, wv + .24, zf, ze, BEAM), (d - .24, d, zf, ze, BEAM_D), (0, d, ze - .12, ze + .12, BEAM), (0, d, zf - .42, zf, BEAM), (d * .5 - .12, d * .5 + .12, ze + .1, zr - .3, BEAM_D)):
                p.box(min(u, u + to[0] * .07), max(u, u + to[0] * .07), a, b, z0, z1, mat, skip="lb" if to[0] > 0 else "rb")
    with part("gallery") as p:                                            # ---- its front: floor beam, posts, railing
        beam(p, -.14, w + .14, -.32, .2, zf - .42, zf, BEAM)
        for i in range(max(2, int(w / 1.5)) + 1):
            u = .15 + (w - .3) * i / max(2, int(w / 1.5))
            p.box(u - .13, u + .13, -.12, .3, zf - .64, zf - .42, BEAM_B, skip="kt")
        if porch:
            us = [0.0, w] if w < 4.6 else [0.0, w / 2, w]
            for u in us:
                beam(p, u - .14, u + .14, -.30, -.02, zf, ze - .05, BEAM_B, much=.7, skip="kbt")
            for a, b in zip(us, us[1:]):
                rail(p, a + .14, b - .14, .06, zf, rise)
    if more:
        with part("things") as p:
            more(p)
    roof(S, name, F, -over, w + over, -.45, d + .45, ze, zr, rows, max(6, round((w + 2 * over) / tile)), curl, seed, ends, fine, fog, behind)
    return F


def _part(S, name, F, seed, **how):
    p = S.part(name, **how)
    p.move, p.rng = F, random.Random(f"{name}{seed}")
    return p


def roof(S, name, F, x0, x1, y0, y1, ze, zr, rows=8, cols=14, curl=.7, seed=1, ends=(1, 1), fine=1.0, fog=0.0, behind=True, sag=None):
    """A roof with its ridge along the front: tiles before, tiles behind (plain), dark boards and rafters under its eaves, pale boards at its gables."""
    ym = (y0 + y1) / 2
    sag = .10 * (zr - ze) if sag is None else sag
    part = lambda what, **how: _part(S, f"{name}, {what}", F, seed, fog=fog, **how)
    with part("roof", line=.9) as p:
        tiles(p, (x0, y0, ze), (x1, y0, ze), (x1, ym, zr), (x0, ym, zr), rows, cols, sag, fine=fine)
        if behind:
            face(p, [(x0, y1, ze), (x1, y1, ze), (x1, ym, zr), (x0, ym, zr)], V + "tile_c", (0, 1, 1))
    with part("under the roof", cast=0, line=0) as p:
        n = (0, (zr - ze) / (ym - y0), 1)
        dz = lambda y: ze - .14 + (zr - ze) * min(1, (y - y0) / (ym - y0))
        face(p, [(x0, y0, ze - .14), (x1, y0, ze - .14), (x1, ym, zr - .14), (x0, ym, zr - .14)], BLACK, DOWN)
        face(p, [(x0, y1, ze - .14), (x1, y1, ze - .14), (x1, ym, zr - .14), (x0, ym, zr - .14)], BLACK, DOWN)
        k = int((x1 - x0) / .62)
        for i in range(k + 1):                                            # the ends of the rafters
            u = x0 + .16 + (x1 - x0 - .32) * i / k
            a, b = y0 + .06, y0 + 1.5
            p.poly([(u - .07, a, dz(a) - .10), (u - .07, b, dz(b) - .10), (u + .07, b, dz(b) - .10), (u + .07, a, dz(a) - .10)], BEAM_D)
            face(p, [(u - .07, a, dz(a) - .10), (u + .07, a, dz(a) - .10), (u + .07, a, dz(a)), (u - .07, a, dz(a))], BEAM)
        beam(p, x0 + .05, x1 - .05, y0 + .5, y0 + .7, dz(y0 + .5) - .32, dz(y0 + .5) - .10, BEAM_D, much=.5)
    with part("gables") as p:                                             # pale boards along the slopes of both gables, tiles on them
        for u, to in ((x0, LEFT), (x1, RIGHT)):
            for a, b in ((y0, ym), (y1, ym)):
                mid = ((a + b) / 2, (ze + zr) / 2 - sag)
                line = [(a, ze), mid, (b, zr)]
                for (ya, za), (yb, zb) in zip(line, line[1:]):
                    v = u + to[0] * .05
                    face(p, [(v, ya, za - .34), (v, yb, zb - .34), (v, yb, zb - .02), (v, ya, za - .02)], BEAM, to)
                    face(p, [(v + to[0] * .01, ya, za - .06), (v + to[0] * .01, yb, zb - .06), (v + to[0] * .01, yb, zb + .06), (v + to[0] * .01, ya, za + .06)], V + "ridge", to)
                    face(p, [(u - to[0] * .16, ya, za + .06), (u - to[0] * .16, yb, zb + .06), (v, yb, zb + .06), (v, ya, za + .06)], V + "ridge_hl", UP)
    with part("ridge") as p:
        ridge(p, (x0 + .1, ym, zr), (x1 - .1, ym, zr), .25, curl * 1.35, ends=ends)


# ================================================================== houses in the mist: no ink, few tones
def far_house(p, x, y, deg, w, d, zf, ze, zr, seed, white=False, behind=False, lit=None, pale=False):
    """p: a part with fog, line=0, sun=0. pale: the ridge is a pale stroke whose ends turn up high, as on the far bank. lit: a second part (only="water") that gets its lit windows and lamps; then nothing of it burns in the air."""
    r, F = random.Random(seed), frame(x, y, deg)
    keep, p.move = p.move, F
    bar = lambda a, b, t, mat, dy=0.0: _bar(p, a, b, t, mat, dy)
    q = lambda x0, x1, z0, z1, y_, mat: face(p, [(x0, y_, z0), (x1, y_, z0), (x1, y_, z1), (x0, y_, z1)], mat)
    body = V + "plaster" if white else V + "board_b"
    n = max(3, int(w / 1.1))
    for i in range(0 if behind else n + 1):                               # many thin poles
        u = .15 + (w - .3) * i / n
        bar((u + r.uniform(-.7, .7), .2, WATER), (u + r.uniform(-.12, .12), .2, zf), r.uniform(.15, .27), V + "board_a" if i % 3 else BEAM_D)
    for _ in range(0 if behind else max(1, n // 3)):
        u, a = r.uniform(.2, w - 1.4), WATER + (zf - WATER) * r.uniform(.3, .6)
        bar((u, .15, a), (u + r.uniform(.8, 1.5), .15, zf), .14, V + "board_a")
    q(0, w, zf - .4, zf, 0, BEAM)
    q(.1, w - .1, zf, ze, .3, body)
    if white:
        q(.1, w - .1, zf, zf + (ze - zf) * .4, .29, V + "board_b")
    two = ze - zf > 5
    fl = [(zf + .5, zf + (ze - zf) * .40), (zf + (ze - zf) * .60, ze - .5)] if two else [(zf + (ze - zf) * .42, ze - .55)]
    m = max(2, int(w / 1.7))
    for z0, z1 in fl:
        for i in range(m):
            a = .4 + (w - .8) * i / m
            b = a + (w - .8) / m * .72
            q(a, b, z0, z1, .26, V + "pane")
            bar(((a + b) / 2, .24, z0), ((a + b) / 2, .24, z1), .09, BEAM_D)
            if lit and r.random() < .86:
                lit.move = F
                face(lit, [(a, .10, z0), (b, .10, z0), (b, .10, z1), (a, .10, z1)], r.choice((V + "then_lit", V + "then_lit", V + "lit")))
                face(lit, [((a + b) / 2 - .05, .08, z0), ((a + b) / 2 + .05, .08, z0), ((a + b) / 2 + .05, .08, z1), ((a + b) / 2 - .05, .08, z1)], V + "then_wood")
    for h in () if behind else (.5, 1.05):
        bar((0, 0, zf + h), (w, 0, zf + h), .13, BEAM)
    for i in range(0 if behind else int(w / .7)):
        bar((.3 + i * .7, 0, zf), (.3 + i * .7, 0, zf + 1.05), .09, BEAM_D, .01)
    for u in (0, w / 2, w):
        bar((u, 0, zf), (u, 0, ze), .22, BEAM)
    for u, to in ((w, RIGHT), (0, LEFT)):
        face(p, [(u, .3, zf), (u, d, zf), (u, d, ze), (u, d / 2, zr), (u, .3, ze)], V + "plaster_c" if white else V + "board_c", to)
    far_slope(p, -.8, w + .8, -.6, d / 2, ze - .1, zr, .56)
    if pale:
        far_ridge(p, -1.25, w + 1.25, d / 2 - .1, zr + .05, up=.95, mat=V + "ridge_hl", thick=1.35)
    else:
        far_ridge(p, -1.0, w + 1.0, d / 2, zr, fine=1 if behind else 2)
    if two:
        z = zf + (ze - zf) * .46
        p.move = F
        far_slope(p, -.5, w + .5, -1.0, .3, z - .1, z + .75, .3)
    if lit:
        for i in range(r.choice((1, 2, 2))):
            _ball(lit, F, w * (i + .5) / 2, -.8, ze - .9, .40, .55)
    p.move = keep


def far_slope(p, x0, x1, y0, y1, ze, zr, side):
    """The front slope of a roof far away: one tone, thin dark lines down it, a pale edge."""
    face(p, [(x0, y0, ze), (x1, y0, ze), (x1 - side * .3, y1, zr), (x0 + side * .3, y1, zr)], V + "tile_a", (0, -1, 1))
    n = int((x1 - x0) / .85)
    for i in range(1, n):
        a = i / n
        _bar(p, (x0 + (x1 - x0) * a, y0 - .02, ze + .02), (x0 + side * .3 + (x1 - x0 - side * .6) * a, y1 - .02, zr + .02), .07, V + "tile_c", 0, (0, -1, 1))
    for t in (.33, .66):
        L = lambda x, k: (x, y0 + (y1 - y0) * t - .03, ze + (zr - ze) * t + .03)
        _bar(p, L(x0 + side * .3 * t, 0), L(x1 - side * .3 * t, 0), .06, V + "tile_c", 0, (0, -1, 1))
    L = [(x0 - .08, ze + .13), (x0 + .28, ze + .035), (x0 + .62, ze), (x1 - .62, ze), (x1 - .28, ze + .035), (x1 + .08, ze + .13)]      # the edge of its eaves rises a little at both ends
    band(p, L, [.05, .10, .15, .15, .10, .05], y0 - .02, V + "ridge")


def band(p, L, T, y, mat):
    """A stroke of paint through the points L (x, z) that is T thick at each of them, without kinks."""
    lo, hi = [], []
    for i, (x, z) in enumerate(L):
        (a, b), (c, d) = L[max(0, i - 1)], L[min(len(L) - 1, i + 1)]
        q = math.hypot(c - a, d - b) or 1
        u, v = -(d - b) / q * T[i] / 2, (c - a) / q * T[i] / 2
        lo.append((x - u, y, z - v)); hi.append((x + u, y, z + v))
    for i in range(len(L) - 1):
        face(p, [lo[i], lo[i + 1], hi[i + 1], hi[i]], mat)


def far_ridge(p, x0, x1, y, z, up=.45, fine=2, mat=V + "ridge", thick=1.0):
    """The ridge of a far roof as one shape: thick in its middle, thin at its tips, which are turned up a little."""
    left = [(x0, z + up), (x0 + .16, z + up * .52), (x0 + .42, z + up * .20), (x0 + .80, z + up * .04)] if fine > 1 else [(x0, z + up), (x0 + .5, z + up * .12)]
    t = [.04, .09, .14, .19] if fine > 1 else [.05, .16]
    t, m = [q * thick for q in t], .20 * thick
    right = [(x0 + x1 - a, b) for a, b in left[::-1]]
    band(p, left + [((x0 + x1) / 2, z - .04)] + right, t + [m] + t[::-1], y - .02, mat)


def _bar(p, a, b, t, mat, dy=0.0, to=FRONT):
    """A stroke of paint from a to b, t thick, towards the viewer."""
    a, b = Vector(a), Vector(b)
    s = (b - a).cross(Vector(to))
    s = s.normalized() * (t / 2)
    o = Vector((0, -dy, 0))
    face(p, [tuple(a - s + o), tuple(b - s + o), tuple(b + s + o), tuple(a + s + o)], mat, to)


def _ball(p, F, x, y, z, w, h):
    keep, p.move = p.move, F
    face(p, [(x + w * math.cos(i * math.tau / 9), y, z + h * math.sin(i * math.tau / 9)) for i in range(9)], V + "then_red")
    face(p, [(x + w * .5 * math.cos(i * math.tau / 7), y - .02, z - h * .2 + h * .45 * math.sin(i * math.tau / 7)) for i in range(7)], V + "then_hot")
    p.move = keep


# ================================================================== the covered boat
def boat(S, name, x, y, w, h=1.0, seed=1, fog=0.0, only="", deep=1.3, canopy=True, line=1.0, when=0):
    """The covered boat of the village, w long, its left end at x, its near side at the depth y."""
    z, dv, n = WATER, deep * h, 14
    top = lambda t: z + h * (.42 + .42 * (2 * t - 1) ** 4)
    B, T, HB = V + "boat", V + "boat_b", V + "boat_hl"
    how = dict(fog=fog, line=line, when=when, **({"only": only} if only else {}))
    wide = lambda t: dv / 2 * (1 - abs(2 * t - 1) ** 2.6) + .10 * h        # half as wide as it is there
    with S.part(name + ", hull", **how) as p:
        p.rng = random.Random(seed); p.see = FRONT
        ts = [i / n for i in range(n + 1)]
        ym = y + dv / 2 + .10 * h
        foot = lambda t: x + w * (.10 + .80 * t)
        rim = lambda t, s: (x + w * t, ym + s * wide(t), top(t))
        keel = lambda t, s: (foot(t), ym + s * wide(t) * .72, z - .15)
        for a, b in zip(ts, ts[1:]):
            face(p, [keel(a, -1), keel(b, -1), rim(b, -1), rim(a, -1)], B, FRONT, True)
            face(p, [rim(a, -1), rim(b, -1), rim(b, 1), rim(a, 1)][::1], V + "black", UP)
            q = lambda t, k, o: tuple(Vector(rim(t, -1)).lerp(Vector(keel(t, -1)), k) + Vector((0, -o, 0)))
            face(p, [q(a, .22, .03), q(b, .22, .03), q(b, -.04, .03), q(a, -.04, .03)], T, FRONT, True)
            face(p, [q(a, .05, .035), q(b, .05, .035), q(b, -.04, .035), q(a, -.04, .035)], HB, FRONT, True)
            far = lambda t, dz: tuple(Vector(rim(t, 1)) + Vector((0, 0, dz)))
            face(p, [far(a, -.12 * h), far(b, -.12 * h), far(b, .0), far(a, .0)], T, FRONT, True)
        for k in (.42, .64):
            p.wire([tuple(Vector(rim(t, -1)).lerp(Vector(keel(t, -1)), k) + Vector((0, -.02, 0))) for t in ts[1:-1]], .6)
        for t, s in ((0, LEFT), (1, RIGHT)):
            face(p, [rim(t, -1), rim(t, 1), keel(t, 1), keel(t, -1)], T, s)
    if canopy:
        with S.part(name + ", roof", **how) as p:
            p.rng = random.Random(seed + 1); p.see = FRONT
            yn, yf = y + .05, y + dv - .1
            for t in (.245, .395, .53, .80):
                for yy, m in ((yf, B), (yn, T)):
                    u = x + w * t
                    beam(p, u - .055 * h, u + .055 * h, yy, yy + .11 * h, z + .38 * h, z + 1.72 * h, m, much=0, hl=yy == yn, skip="kbt")
            a, b = x + w * .53, x + w * .80                                # its cabin of planks
            boards(p, a, b, z + .4 * h, z + 1.0 * h, y + .34, (B, B, T), .3 * h, .025, .5)
            beam(p, a, b, y + .26, y + .36, z + 1.0 * h, z + 1.1 * h, T, much=.4)
            p.box(x + w * .42, a, y + .4, y + dv - .2, z + .35 * h, z + .72 * h, B, skip="kb")
            a, b = x + w * .20, x + w * .84
            u, v = a + .10 * w, b - .12 * w
            zt, zb = z + 2.12 * h, z + 1.72 * h
            face(p, [(a, y - .12, zb), (b, y - .12, zb), (v, y + dv * .5, zt), (u, y + dv * .5, zt)], T, (0, -1, 1))
            face(p, [(b, y - .12, zb), (b, y + dv + .1, zb), (v, y + dv * .5, zt)], B, (1, 0, .5)); face(p, [(a, y - .12, zb), (a, y + dv + .1, zb), (u, y + dv * .5, zt)], B, (-1, 0, .5))
            face(p, [(a, y + dv + .1, zb), (b, y + dv + .1, zb), (v, y + dv * .5, zt), (u, y + dv * .5, zt)], B, (0, 1, 1))
            face(p, [(a, y - .12, zb), (b, y - .12, zb), (b, y + dv + .1, zb), (a, y + dv + .1, zb)], BLACK, DOWN)
            beam(p, a - .04, b + .04, y - .17, y - .05, zb - .06 * h, zb + .08 * h, T, much=.4)
            for i in range(1, 7):
                t = i / 7
                p.wire([(a + (b - a) * t, y - .13, zb + .05 * h), (u + (v - u) * t, y + dv * .5, zt)], .6)
            _bar(p, (u, y + dv * .5 - .03, zt), (v, y + dv * .5 - .03, zt), .07 * h, HB)


def K_way(L):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(L, L[1:] + L[:1]))


def man(p, x, y, z, h, lift=False, way=1, legs=True):
    """The man of the boats: indigo coat, red sash, grey beard, a wide straw hat. lift: he takes it off and holds it high. way -1: turned round. p: a part with only="water", sun=0, line=0."""
    q, M, n = h / 1.7, V + "man_", [0]
    X = lambda a, b: (x + way * a * q, z + b * q)

    def f(L, mat):                                                         # every shape that makes his outline gets a dark rim behind it. No ink lines: far away they would shine through him
        if mat in ("leg", "coat", "skin", "hat") or mat == "coat_l" and len(L) == 4:
            s, m, t = 1 if K_way(L) > 0 else -1, len(L), .034 * q
            out = []
            for i in range(m):
                (a, b), (c, d), (e, g) = L[i - 1], L[i], L[(i + 1) % m]
                u, v = Vector((d - b, a - c)).normalized() * s, Vector((g - d, c - e)).normalized() * s
                o = (u + v) / max(.5, (u + v).dot(u))
                out.append((c + o.x * t, d + o.y * t))
            n[0] += 1
            p.mark(out, y, V + "line", .012 * n[0])
        n[0] += 1
        p.mark(L, y, M + mat, .012 * n[0])

    def arm(a, mat, w):
        for (x0, z0), (x1, z1) in zip(a, a[1:]):
            d = math.hypot(x1 - x0, z1 - z0); u, v = -(z1 - z0) / d * w * q / 2, (x1 - x0) / d * w * q / 2
            f([(x0 + u, z0 + v), (x0 - u, z0 - v), (x1 - u, z1 - v), (x1 + u, z1 + v)], mat)
    ring = lambda a, b, r, r2=None, m=9: [X(a + r * math.cos(i * math.tau / m), b + (r2 or r) * math.sin(i * math.tau / m)) for i in range(m)]
    if legs:                                                               # not for one who stands inside a boat
        f([X(-.20, .70), X(.22, .70), X(.26, 0), X(.05, 0), X(.01, .5), X(-.05, 0), X(-.25, 0)], "leg")
    flat = lambda L: [(a, b) for a, b, _ in smooth([(*c, 0) for c in L], 2)]
    f(flat([X(-.30, .56), X(-.27, .95), X(-.30, 1.28), X(-.14, 1.43), X(.14, 1.43), X(.30, 1.28), X(.27, .95), X(.32, .56), X(0, .52)]), "coat")
    f([X(.08, 1.40), X(.25, 1.28), X(.22, .95), X(.27, .60), X(.10, .57)], "coat_l")
    f([X(-.28, .99), X(.27, .99), X(.28, .87), X(-.28, .87)], "sash")
    arm([X(-.24, 1.28), X(-.46, 1.12), X(-.62, 1.24)], "coat", .17); f(ring(-.64, 1.26, .08), "skin")
    b = [X(.24, 1.28), X(.50, 1.46), X(.66, 1.80)] if lift else [X(.24, 1.28), X(.38, 1.02), X(.30, .80)]
    arm(b, "coat_l", .17); f(ring(.66 if lift else .30, 1.82 if lift else .78, .08), "skin")
    f(ring(.01, 1.60, .165, .185, 11), "skin")
    f([X(-.10, 1.52), X(.12, 1.52), X(.07, 1.42), X(.01, 1.36), X(-.06, 1.42)], "beard")
    if lift:
        f([X(-.17, 1.60), X(-.13, 1.76), X(0, 1.83), X(.13, 1.76), X(.17, 1.62), X(.09, 1.70), X(-.06, 1.70)], "leg")
    x0, z0, g = (.80, 1.98, -.45) if lift else (0, 1.77, 0)
    R = lambda a, c: X(x0 + a * math.cos(g) - c * math.sin(g), z0 + a * math.sin(g) + c * math.cos(g))
    f([R(-.52, -.02), R(-.02, .34), R(.02, .34), R(.52, -.02), R(.30, -.08), R(-.30, -.08)], "hat")
    f([R(-.52, -.02), R(-.02, .34), R(-.12, 0), R(-.30, -.08)], "hat_d")
