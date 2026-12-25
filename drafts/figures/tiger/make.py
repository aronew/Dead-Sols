"""make.py: puts the tiger together and writes tiger.json.
Layers from the back to the front; every layer is painted over the ones before it, so the tones never overlap.
At the end all edges become one net of shared lines: neighbours have exactly the same points, also when it bends."""
import sys, json, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from pen import *
import body, head
from thin import thin
from shapely.ops import polygonize, linemerge

LW = 0.86                                                       # drawn lines: share of the width they have in the picture
MOST = 5750                                                     # points in the file
X0, Y0, H = 1143.3, 391.5, 340.3                                # middle, foot and height of the figure in the picture
GRID = 1e-4
TONES = ['deep', 'mid', 'light', 'line']

def areas(p):                                                   # only the areas of a cut, no stray lines or points
    if p.geom_type in ('Polygon', 'MultiPolygon'): return p
    q = [a for a in getattr(p, 'geoms', []) if a.geom_type in ('Polygon', 'MultiPolygon') and not a.is_empty]
    return shapely.union_all(q, grid_size=GRID) if q else Polygon()
g = lambda p: areas(shapely.set_precision(p if p.is_valid else p.buffer(0), GRID))
minus = lambda a, b: areas(shapely.difference(a, b, grid_size=GRID))
plus = lambda a, b: areas(shapely.union(a, b, grid_size=GRID))
both = lambda a, b: areas(shapely.intersection(a, b, grid_size=GRID))
def poly(*parts): return g(Polygon(np.concatenate([np.atleast_2d(np.asarray(p, float)) for p in parts]))).simplify(.006)
PAINT = []                                                      # everything in the order in which it is painted: tone, area, inside of what
def paint(tone, p, clip=None):
    p = p if p.is_valid else p.buffer(0)
    PAINT.append((tone, p.simplify(.006), clip))
def ring(text, tone='light', fit=True):
    c = Curve(text, True)
    if fit: c.snap(-1 if tone[-1] == '-' else 1)
    return c.poly()
def shapes(lst, clip, fit=True):
    for tone, name, text in lst: paint(tone.strip('-'), ring(text, tone, fit), clip)
def way(text, sign): return Curve(text).fit(sign).line(.35)
def w(lst): return [(s, v * LW) for s, v in lst]
def edge(L, wl, clip, joint=(1, 1)):                                      # a drawn outline: its outer edge is the outline itself
    L = np.asarray(L, float); t = np.gradient(L, axis=0); t /= np.hypot(*t.T)[:, None] + 1e-9; q = L + np.stack([t[:, 1], -t[:, 0]], 1) * .8
    side = 1 if shapely.contains_xy(clip, q[:, 0], q[:, 1]).mean() > .5 else -1          # the side that lies inside
    paint('line', rim(L, w(wl), side), clip)
    for p, v, on in ((L[0], wl[0][1], joint[0]), (L[-1], wl[-1][1], joint[1])):
        if on: paint('line', Point(p).buffer(v * LW, 12), clip)     # round joint, no notch at corners
def draw(text, wl, clip=None):
    paint('line', stroke(Curve(text), w(wl)), clip)
def near(L, p): return int(np.hypot(*(L - p).T).argmin())

def outline(L, marks, clip, inside=None):
    """one unbroken contour: marks = [(x, y, width)] in the order of the way"""
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(L, axis=0).T))]; s /= s[-1]; wl = []; a = 0
    for x, y, v in marks:
        d = np.hypot(*(L[a:] - (x, y)).T); a = a + int(d.argmin())
        if d.min() > 6: print('   mark far from the way', (x, y), round(float(d.min()), 1))
        if wl and s[a] <= wl[-1][0]: continue
        wl.append((float(s[a]), v))
    wl[0] = (0., wl[0][1]); wl[-1] = (1., wl[-1][1])
    edge(L, wl, clip, (0, 0))
def run_on(e, on):
    """a line goes on straight; its last pixel, which the fit may have pulled aside, is left out"""
    if len(e) > 24: e = e[:-4]; t = e[-1] - e[-10]
    else: t = e[-1] - e[0]
    return np.vstack([e, e[-1] + t / np.hypot(*t) * on])
def far_out(c, OUT, reach=5., on=9.):
    """the ring of a shape; edges that end at the contour run on under it, so that no stub shows"""
    B = c.basis(.35); R = c.runs; n = len(R); hid = lambda i: bool(c.F[i]); near_ = lambda i: OUT.distance(Point(c.P[i])) < reach
    if R[0][0] == 'loop': return B[0] @ c.P
    E = [np.vstack([B[k] @ c.P, c.P[R[k][1][-1]]]) for k in range(n)]
    off = lambda k: len(R[k][1]) == 2 and (hid(R[k][1][0]) or hid(R[k][1][1]))      # a straight run into the hidden part
    for k in range(n):
        ix = R[k][1]
        if off(k): continue
        if not hid(ix[-1]) and off((k + 1) % n) and near_(ix[-1]):
            E[k] = run_on(E[k], on); E[(k + 1) % n] = E[(k + 1) % n][-1:]
        if not hid(ix[0]) and off((k - 1) % n) and near_(ix[0]):
            E[k] = run_on(E[k][::-1], on)[::-1]; E[(k - 1) % n] = E[(k - 1) % n][:1]
    return np.concatenate(E)

# ---- ways -------------------------------------------------------------------------------------------------------------
def join(*texts):
    """several texts as one way; a point that stands at a joint twice counts once"""
    out = []
    for t in texts:
        for w_ in t.split():
            if out and out[-1].lstrip('*!') == w_.lstrip('*!'):
                if '!' in w_ and '!' not in out[-1]: out[-1] = w_
                continue
            out.append(w_)
    return ' '.join(out)
back = lambda t: ' '.join(reversed(t.split()))
P, B = head.PAWS, body.WAYS
W = dict(top=way(join(B['hump'], B['back']), -1), belly=way(B['belly'], 1), chest=way(B['chest'], 1),
         farhind=way(join(B['farhind'], P['farhind']['rim'], back(B['farhind_back'])), 1),
         farfore=way(join(B['farfore'], P['farfore']['rim'], back(B['farfore_back'])), 1),
         hind=way(join(B['groin'], P['hind']['rim'], back(B['rump'])), 1), thigh=way(B['thigh'], 1),
         fore=way(join(B['fore_top'], B['fore'], P['fore']['rim'], back(B['fore_back']), back(B['shoulder'])), 1))
for k, v in head.WAYS.items(): W[k] = way(v, -1 if k in ('ear', 'farear') else 1)
rev = lambda k: W[k][::-1]
def toe_shadows(p, tone, clip):
    for t, wl, sh in p['toes']:
        if sh: paint(tone, rim(Curve(t), sh, -1), clip)         # on the outer side of the line, tapers at both ends
def toes(p, clip):
    for t, wl, sh in p['toes']: draw(t, wl, clip)
    for t, wl in p['lines']: draw(t, wl, clip)
ALL = shapely.geometry.MultiLineString([LineString(W[k]) for k in ('top', 'belly', 'chest', 'farhind', 'farfore', 'hind', 'thigh')] + [LineString(W['fore'][near(W['fore'], (972, 262)):near(W['fore'], (1053.2, 209.8))])])

# ---- far hind leg ----------------------------------------------------------------------------------------------------
O = W['farhind']
S = poly(O, [(1222, 150), (1135, 150)])
paint('mid', S); shapes(body.FARHIND, S); toe_shadows(P['farhind'], 'deep', S)
outline(O, [(1128, 208, 2), (1141, 234, 3), (1167, 262.5, 3), (1178, 274, 2.6), (1168, 298, 2.4), (1149.5, 321.3, 2.6), (1128, 333, 2.4), (1124.6, 345.6, 2.2), (1131.5, 354.5, 1.5),
            (1159, 359, 1.7), (1187, 354.4, 1.7), (1202, 329, 2), (1228.6, 281.6, 2.2), (1222.5, 261, 2), (1211, 241, 2.2), (1224.5, 205, 1.8)], S)
toes(P['farhind'], S)

# ---- tail ------------------------------------------------------------------------------------------------------------
L = W['top']; r = near(L, (1262, 72))
TAILS = poly(L[r:], [(1300, 160), (1262, 110)])
paint('deep', TAILS); shapes(body.TAIL, TAILS)

# ---- far foreleg -----------------------------------------------------------------------------------------------------
O = W['farfore']
S = poly(O, [(938, 180), (862, 180)])
paint('deep', S); shapes(body.FARFORE, S); toe_shadows(P['farfore'], 'mid', S)
outline(O, [(858, 213.5, 2.4), (851.5, 243.5, 3), (840, 250, 4), (808, 273.5, 4.4), (788, 305.5, 4.6), (774.4, 325, 4.2), (760.5, 331, 3), (751.6, 329.7, 2.4), (748, 332.7, 2.4), (737.3, 334.5, 3.2),
            (730.6, 344.8, 2.4), (728.9, 348.4, 2), (722.1, 355.6, 3), (721.1, 364.5, 2.8), (725.8, 377.2, 2), (733.8, 378.9, 1.5), (754, 383.8, 1.7), (782, 382.4, 1.7), (797.3, 372.6, 1.9),
            (808.4, 354.2, 2.4), (819, 341, 3.2), (821, 331, 4), (848, 312, 3.6), (890, 294, 3.4), (911, 283.5, 3.2), (918.5, 274, 3), (922.5, 254, 2.4), (931, 232, 2)], S)
toes(P['farfore'], S)

# ---- trunk with the near hind leg ------------------------------------------------------------------------------------
r2 = near(L, W['hind'][-1])
S = poly(L[:r2], rev('hind'), rev('belly'), [(1040, 250), (985, 262)], rev('chest'), [(876, 200), (840, 170), (812, 122)])
TRUNK = S
paint('deep', S)
def stripes(lst, clip):
    for tone, name, text in lst:
        c = Curve(text, True)
        if '*!' not in text or any(not f for f in c.F): c.snap(-1 if tone[-1] == '-' else 1)
        q = Polygon(far_out(c, ALL)); q = q if q.is_valid else q.buffer(0); paint(tone.strip('-'), q, clip)
        for t2, n2, x2 in body.SPLIT:
            if n2 == name: paint(t2, both(q, ring(x2, fit=False)), clip)
stripes(body.TORSO, S); toe_shadows(P['hind'], 'mid', S)
outline(W['chest'], [(884, 209.5, 4), (908, 217.5, 4.4), (939, 238, 3.9), (973, 266.5, 3)], S)
BL = W['belly']; paint('light', rim(BL[:near(BL, (1090, 239.5))], [(0, 3.5), (.5, 3.9), (.8, 3.6), (1, .3)], 1), S)            # pale band where the belly begins
outline(W['belly'], [(1041, 258.9, .2), (1062, 252.5, .5), (1070, 249.8, 1.8), (1078, 246.3, 3.3), (1108, 229, 4.2), (1158, 200.5, 4), (1204, 190.5, 3.6)], S)
O = np.concatenate([W['thigh'], W['hind'][1:]])
outline(O, [(1167.2, 177.4, .3), (1171.5, 178.2, 1), (1177.5, 180, 1.6), (1183.5, 181.7, 2), (1189.5, 183.8, 2.7), (1195.5, 186.2, 3.3), (1204.6, 190.6, 3.9), (1222, 203.5, 4), (1280, 248.5, 4.2), (1326, 265, 3.8), (1337.5, 270.5, 3.2), (1347.5, 295, 3.2), (1343.4, 328.5, 3), (1328, 336, 2.8),
            (1307.4, 348, 2.8), (1306, 361, 2.4), (1315, 368.7, 1.7), (1337.5, 373, 1.8), (1366, 371.8, 1.8), (1382.3, 353.6, 2), (1390.8, 298, 2.6), (1390.7, 281, 3), (1390, 260, 3.2), (1386.5, 241.5, 3),
            (1369, 232.4, 2.8), (1347, 216, 3), (1329, 180, 3.6), (1310.5, 125, 4), (1290, 93, 4.2), (1276.5, 80.4, 3.4), (1268, 75.2, 2.4)], S)
toes(P['hind'], S)
draw("1259.5,72.8 1264.8,76.4 1270.2,81.3 1275.6,87.8 1280.5,95.2", [(0, 2.6), (.3, 2), (.7, 1.1), (1, .3)], S)       # light edge of the last stripe
outline(L, [(805, 108.6, 2.6), (823, 92.3, 4), (856, 72, 4.4), (891, 54.4, 3.4), (912, 51.2, 2.9), (936, 54, 3.2), (956, 62, 3.4), (968, 68.7, 3), (990, 73.3, 2.9), (1033, 75.8, 2.9), (1085, 69.8, 3), (1142, 65.6, 3.2),
            (1195, 58.4, 3.3), (1240, 64.4, 3.3), (1272, 76.6, 3.2), (1320, 102.5, 3), (1376, 145, 2.6), (1432, 182, 2.5), (1498, 198.2, 2.5), (1541, 183.5, 2.6), (1557, 150, 2.9), (1570, 130.6, 2.9), (1588.5, 147, 2.4),
            (1577, 185.5, 2.6), (1550, 209, 2.8), (1498, 225.8, 3.1), (1430, 211, 3.4), (1365, 172.5, 3.4), (1318, 145.5, 3)], plus(TAILS, TRUNK))

# ---- near foreleg: one contour from the shoulder over the paw and up the back to the shoulder ------------------------
O = W['fore']
S = poly(O); BOTH = plus(S, TRUNK)
paint('light', minus(S, TRUNK))
stripes(body.FORELEG, S); toe_shadows(P['fore'], 'mid', S)
outline(O, [(1001, 219, .3), (988, 227.5, 1.4), (976, 243, 2.7), (972.3, 262, 3.5), (975, 294, 3.8), (972, 330, 3.8), (967, 343, 3), (964, 349.6, 2.2), (952.2, 350, 2.2), (940, 352.5, 3.2), (932.4, 362.5, 3), (930, 373, 2.6),
            (934.3, 383.7, 2), (944.8, 386.2, 1.6), (966, 391, 1.9), (994, 391, 1.8), (1007.5, 383.2, 2), (1013.4, 370, 2.4), (1018, 338, 3), (1031, 303, 3.4), (1046.5, 268.5, 3.6), (1052.4, 233, 3.4),
            (1053.4, 209.7, 3.8), (1036, 179, 3.5), (1027.2, 164.3, 3.4), (1025, 150.5, 3.1), (1021.7, 135, 1.9), (1014.7, 118, .8), (1009.2, 110, .2)], S)
toes(P['fore'], S)

# ---- far ear ---------------------------------------------------------------------------------------------------------
S = poly(W['farear'], [(790, 122), (775, 134)])
paint('mid', S); shapes(head.FAREAR, S)
L = W['farear']; a = near(L, (765.4, 100.8))
edge(L[:a + 1], [(0, 1), (.5, 1.7), (1, 1.5)], S); edge(L[a:], [(0, 1.5), (.4, 2), (1, 1)], S)

# ---- head ------------------------------------------------------------------------------------------------------------
S = poly(W['crown'], W['brow'], W['lid'], W['nose'], [(757.7, 246.6)], W['chin'], W['jaw'], W['ruff'], [(852.6, 139.8), (834.8, 139.4), (826, 133)])
HEAD = S
paint('deep', S); shapes(head.HEAD, S)
paint('light', poly(W['lid'], [(748, 199), (749.5, 190), (746, 184)]), S); shapes(head.FAREYE, S)
paint('line', ring(head.GLINT, fit=False), S)
paint('deep', ring(head.PUPIL, fit=False), S)
edge(W['crown'], [(0, 1), (.12, 2), (.45, 2.3), (.8, 2.4), (1, 1.6)], S)
edge(W['brow'], [(0, 1.6), (1, 1.8)], S, (1, 0)); edge(W['lid'], [(0, .8), (.5, 1.9), (1, 1.4)], S, (0, 1))
edge(W['nose'], [(0, 1.5), (.35, 2.6), (.6, 2.8), (.8, 1.8), (1, 1)], S)
edge(W['chin'], [(0, 1), (.2, 1.8), (.6, 1.7), (1, 1)], S)
J = W['jaw']; j1 = near(J, (821, 221.6)); j2 = near(J, (840.5, 217.6))
edge(J[:j1], [(0, 1), (.6, 2.2), (1, 1.4)], S); edge(J[j1:j2], [(0, 1.2), (.5, 1.2), (1, 1)], S); edge(J[j2:], [(0, 1), (.5, 2.8), (1, 1.8)], S)
R = W['ruff']; r2 = near(R, (901.4, 182)); r3 = near(R, (898.7, 157)); r4 = near(R, (871, 141)); r5 = near(R, (879.3, 139.9))
edge(R[:r2], [(0, 1.6), (.35, 2.8), (.7, 1.6), (1, .9)], S); edge(R[r2:r3], [(0, .9), (.5, 2), (1, 1.5)], S)
edge(R[r3:r4], [(0, 1.5), (.45, 3), (1, .5)], S, (1, 0)); edge(R[r5:], [(0, .6), (.5, 1.5), (1, 1.5)], S, (0, 1))
for t, wl in head.LINES: draw(t, wl, S)

# ---- near ear --------------------------------------------------------------------------------------------------------
t, n, x = head.EARFOOT; paint(t, ring(x), HEAD)
E = W['ear']; base = Curve("*852.6,139.8 843,140 *834.8,139.4 828,135.6 *822.3,129.8").line(.35)
S = poly(E, base)
paint('mid', S); shapes(head.EAR, S)
a = near(E, (852.8, 95.8)); b = near(E, (864.5, 118.3))
edge(E[:a + 1], [(0, .8), (.25, 2.2), (.6, 2.9), (1, 2.2)], S); edge(E[a:b], [(0, 2.2), (.5, 2.2), (.85, 2.4), (1, 3.2)], S); edge(E[b:], [(0, 3.2), (.2, 2.6), (.6, 2.3), (1, 1.2)], S)
draw("834.8,139.6 843,140 852.4,139.8", [(0, .3), (.6, 1.4), (1, 1.4)], plus(S, HEAD))

# ---- whiskers --------------------------------------------------------------------------------------------------------
for t, wl in head.WHISKERS: draw(t, wl)


# ---- one net of edges, thinned out once, and back to shapes ----------------------------------------------------------
import time; t0 = time.time()
def arcs_of(T):
    lines = linemerge(shapely.union_all([shapely.boundary(v) for v in T.values() if not v.is_empty], grid_size=GRID))
    return [np.array(l.coords) for l in (lines.geoms if hasattr(lines, 'geoms') else [lines])]
def contract(arcs, eps=.6):
    """nodes closer together than eps become one, so that no knots of points remain"""
    key = lambda p: (round(p[0], 3), round(p[1], 3)); par = {}
    def root(k):
        while par.get(k, k) != k: k = par[k]
        return k
    for c in arcs:
        a, b = key(c[0]), key(c[-1])
        if a != b and np.hypot(*np.diff(c, axis=0).T).sum() < eps:
            ra, rb = root(a), root(b)
            if ra != rb: par[ra] = rb
    out = []
    for c in arcs:
        a, b = key(c[0]), key(c[-1]); L_ = np.hypot(*np.diff(c, axis=0).T).sum(); ra, rb = np.array(root(a)), np.array(root(b))
        if L_ < eps * 2 and np.hypot(*(ra - rb)) < 1e-6: continue
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]; f = np.clip(1 - s / 2.5, 0, 1)[:, None]; g_ = np.clip(1 - (s[-1] - s) / 2.5, 0, 1)[:, None]
        d = c + (ra - c[0]) * f + (rb - c[-1]) * g_; d[0], d[-1] = ra, rb; out.append(d)
    return out
def faces_of(arcs, T):
    faces = [f for f in polygonize(shapely.union_all([LineString(c) for c in arcs], grid_size=GRID)) if f.area > 1e-9]
    live = [k for k in TONES if not T[k].is_empty]; tone = []
    for k in live: shapely.prepare(T[k])
    for f in faces:
        q = f.representative_point(); hit = [k for k in live if T[k].contains(q)]
        if not hit:
            ar = {k: T[k].intersection(f).area for k in live}; k = max(ar, key=ar.get); hit = [k] if ar[k] > .5 * f.area else [None]
        tone.append(hit[0])
    return faces, tone
def clean(faces, tone, small=.7):
    """thin slivers and crumbs go to the tone with which they share the longest edge; a piece that hangs together with
    its own tone stays. First piece by piece, then island by island"""
    from shapely.strtree import STRtree
    tree = STRtree(faces); thin_ = lambda f: f.area / max(f.length, 1e-9) < .09; done = 0            # under .18 px wide in the mean
    edge_of = [shapely.boundary(f) for f in faces]
    for _ in range(3):
        n = 0
        for i in sorted((i for i, f in enumerate(faces) if tone[i] is not None and (thin_(f) or f.area < small)), key=lambda i: faces[i].area):
            share = {}
            for j in tree.query(faces[i]):
                if j != i and tone[j] is not None:
                    l = shapely.intersection(edge_of[i], edge_of[j]).length
                    if l: share[tone[j]] = share.get(tone[j], 0) + l
            if not share: continue
            k = max(share, key=share.get)
            if k != tone[i] and share[k] > 1.02 * share.get(tone[i], 0) and (thin_(faces[i]) or share.get(tone[i], 0) == 0) and not (tone[i] == 'line' and faces[i].area > .25 and not thin_(faces[i])):
                tone[i] = k; n += 1
        done += n
        if not n: break
    spots = shapely.point_on_surface(np.array(faces)); live = np.array([t is not None for t in tone])
    for _ in range(3):
        T_ = {k: shapely.union_all([f for f, t in zip(faces, tone) if t == k], grid_size=GRID) for k in TONES}; n = 0
        for k in TONES:
            for p in getattr(T_[k], 'geoms', [T_[k]]):
                if p.is_empty or not (p.area < small * (.4 if k == 'line' else 1) or thin_(p)): continue
                share = {q: shapely.intersection(shapely.boundary(p), shapely.boundary(T_[q])).length for q in TONES if q != k}; q = max(share, key=share.get)
                if share[q] < .1 * p.length: continue
                for i in np.where(shapely.contains(p.buffer(1e-3), spots) & live)[0]:
                    if tone[i] == k: tone[i] = q; n += 1
        done += n
        if not n: break
    return tone, done
def together(faces, tone): return {k: areas(shapely.union_all([f for f, t in zip(faces, tone) if t == k], grid_size=GRID)) for k in TONES}

def net():
    """all painted edges in one net; every face takes the tone that was painted last over it"""
    from shapely.strtree import STRtree
    L = shapely.union_all([shapely.boundary(p) for _, p, _ in PAINT], grid_size=GRID)
    faces = [f for f in polygonize(L) if f.area > 1e-9]
    q = shapely.point_on_surface(np.array(faces)); top = np.full(len(faces), -1)
    clips = {}
    for i, (t, p, c) in enumerate(PAINT):
        shapely.prepare(p); k = shapely.contains(p, q)
        if c is not None:
            if id(c) not in clips: shapely.prepare(c); clips[id(c)] = shapely.contains(c, q)
            k &= clips[id(c)]
        top[k] = i
    return faces, [PAINT[i][0] if i >= 0 else None for i in top]
faces, tone = net(); print('painted', len(PAINT), 'faces', len(faces), round(time.process_time(), 1), 's')
tone, done = clean(faces, tone); T = together(faces, tone)
print('crumbs given to a neighbour', done, round(time.process_time(), 1), 's')
# thinning: strong edges (bright line against dark) exact, soft inner edges a little freer; the whole stays under MOST points
LUM = dict(deep=105, mid=147, light=190, line=232, out=70)
def beside(c):
    """the two tones at the sides of an arc"""
    d = np.hypot(*np.diff(c, axis=0).T); s = np.r_[0, np.cumsum(d)]; u = s[-1] / 2; j = min(max(1, int(np.searchsorted(s, u))), len(c) - 1)
    a, b = c[j - 1], c[j]; t = (b - a) / (np.hypot(*(b - a)) + 1e-12); q = a + (b - a) * .5; n = np.array([t[1], -t[0]]) * .02
    r = []
    for p in (q + n, q - n):
        h = [k for k in TONES if shapely.contains_xy(T[k], *p)]; r.append(h[0] if h else 'out')
    return r
for k in TONES: shapely.prepare(T[k])
A = arcs_of(T); n0 = len(A); A = contract(A); print('arcs', n0, 'after joining close nodes', len(A)); SIDE = [beside(c) for c in A]
WEIGHT = [max(.35, min(1.6, abs(LUM[a] - LUM[b]) / 90)) for a, b in SIDE]; COST = [2 - (('out' in s) and 1) for s in SIDE]
def thinned(tau): return [thin(c, tau / w_) for c, w_ in zip(A, WEIGHT)]
lo, hi = .02, .3
for _ in range(7):                                              # the finest setting that keeps the number of points
    tau = (lo * hi) ** .5; B_ = thinned(tau); n = sum((len(c) - 1) * k for c, k in zip(B_, COST))
    if n > MOST: lo = tau
    else: hi = tau; best = B_; at = tau
print('tolerance', round(at, 4), 'px of the picture; arcs', len(A), 'length', round(sum(np.hypot(*np.diff(c, axis=0).T).sum() for c in A)))
A = best
faces, tone = faces_of(A, T); tone, done = clean(faces, tone); OUT = together(faces, tone); print('second cleaning', done)
print('net', round(time.process_time(), 1), 's')
def norm(c): return [[round((x - X0) / H, 5), round((Y0 - y) / H, 5)] for x, y in c[:-1]]
def listed(gm):
    r = []
    for p in (gm.geoms if hasattr(gm, 'geoms') else [gm]):
        if p.is_empty: continue
        o = shapely.geometry.polygon.orient(p)
        r.append([norm(np.array(o.exterior.coords))] + [norm(np.array(i.coords)) for i in o.interiors])
    return sorted(r, key=lambda s: -Polygon(s[0]).area)
tones = {k: listed(OUT[k]) for k in TONES}
import bends
fig = {"about": "giant tiger of green light walking to the left over the roofs, traced from the old town picture; hidden paws and both hind feet drawn on", "kind": "flat",
       "tones": tones, "bends": bends.BENDS, "rings": bends.RINGS, "foot": bends.FOOT}
json.dump(fig, open(os.path.join(HERE, 'tiger.json'), 'w'), separators=(',', ':'))
n = sum(len(r) for v in tones.values() for s in v for r in s); xs = np.concatenate([np.array(s[0]) for v in tones.values() for s in v])
print({k: len(v) for k, v in tones.items()}, 'points', n, 'x', xs[:, 0].min(), xs[:, 0].max(), 'z', xs[:, 1].min(), xs[:, 1].max(), 'left out', sum(t is None for t in tone))
