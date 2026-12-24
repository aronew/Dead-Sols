"""make.py: puts the tiger together and writes tiger.json.
Layers from the back to the front; every layer is painted over the ones before it, so the tones never overlap.
At the end all edges become one net of shared lines: neighbours have exactly the same points, also when it bends."""
import sys, json, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from pen import *
import body, head
from shapely.ops import polygonize, linemerge

LW = 0.86                                                       # drawn lines: share of the width they have in the picture
FINE = 0.045                                                    # how far a straight piece may leave the true curve (picture pixels)
X0, Y0, H = 1143.3, 391.5, 340.3                                # middle, foot and height of the figure in the picture
GRID = 1e-4
TONES = ['deep', 'mid', 'light', 'line']
T = {k: Polygon() for k in TONES}

def areas(p):                                                   # only the areas of a cut, no stray lines or points
    if p.geom_type in ('Polygon', 'MultiPolygon'): return p
    q = [a for a in getattr(p, 'geoms', []) if a.geom_type in ('Polygon', 'MultiPolygon') and not a.is_empty]
    return shapely.union_all(q, grid_size=GRID) if q else Polygon()
g = lambda p: areas(shapely.set_precision(p if p.is_valid else p.buffer(0), GRID))
minus = lambda a, b: areas(shapely.difference(a, b, grid_size=GRID))
plus = lambda a, b: areas(shapely.union(a, b, grid_size=GRID))
both = lambda a, b: areas(shapely.intersection(a, b, grid_size=GRID))
def poly(*parts): return g(Polygon(np.concatenate([np.atleast_2d(np.asarray(p, float)) for p in parts])))
def paint(tone, p, clip=None):
    p = g(p)
    if clip is not None: p = both(p, clip)
    if p.is_empty: return
    for k in TONES:
        if k != tone and T[k].intersects(p): T[k] = minus(T[k], p)
    T[tone] = plus(T[tone], p)
def ring(text, tone='light', fit=True):
    c = Curve(text, True)
    if fit: c.snap(-1 if tone[-1] == '-' else 1)
    return g(c.poly())
def shapes(lst, clip, fit=True):
    for tone, name, text in lst: paint(tone.strip('-'), ring(text, tone, fit), clip)
def way(text, sign): return Curve(text).fit(sign).line(.35)
def w(lst): return [(s, v * LW) for s, v in lst]
def edge(L, wl, clip):                                          # a drawn outline: its outer edge is the outline itself
    L = np.asarray(L, float); t = np.gradient(L, axis=0); t /= np.hypot(*t.T)[:, None] + 1e-9; q = L + np.stack([t[:, 1], -t[:, 0]], 1) * .8
    side = 1 if shapely.contains_xy(clip, q[:, 0], q[:, 1]).mean() > .5 else -1          # the side that lies inside
    paint('line', rim(L, w(wl), side), clip)
def draw(text, wl, clip=None):
    paint('line', stroke(Curve(text), w(wl)), clip)
def near(L, p): return int(np.hypot(*(L - p).T).argmin())

# ---- ways -------------------------------------------------------------------------------------------------------------
W = {k: way(v, -1 if k in ('hump', 'back', 'rump', 'fore_back', 'farfore_back', 'farhind_back') else 1)
     for k, v in body.WAYS.items() if k not in ('fore', 'farfore', 'groin', 'farhind')}
P = head.PAWS
W['fore'] = way(body.WAYS['fore'] + ' ' + P['fore']['rim'], 1)
W['farfore'] = way(body.WAYS['farfore'] + ' ' + P['farfore']['rim'], 1)
W['groin'] = way(body.WAYS['groin'] + ' ' + P['hind']['rim'], 1)
W['farhind'] = way(body.WAYS['farhind'] + ' ' + P['farhind']['rim'], 1)
for k, v in head.WAYS.items(): W[k] = way(v, -1 if k in ('ear', 'farear') else 1)
rev = lambda k: W[k][::-1]

# ---- far hind leg ----------------------------------------------------------------------------------------------------
S = poly(W['farhind'], rev('farhind_back'))
paint('deep', S); shapes(body.FARHIND, S)
L = W['farhind']; a = near(L, (1178, 274)); e = near(L, (1229.4, 274.5))
edge(rev('farhind_back'), [(0, 1.8), (.5, 2.1), (1, 1.4)], S)
edge(L[e - 60:], [(0, 1.6), (1, 1.8)], S)
edge(L[:a], [(0, 1.6), (.35, 3), (.8, 3), (1, 1.6)], S)
edge(L[a:e - 50], [(0, 1.8), (.12, 2.2), (.25, 2.6), (.4, 2.2), (.55, 1.6), (.7, 2), (.85, 2.2), (1, 1.6)], S)
for t, wl in P['farhind']['lines']: draw(t, wl, S)

# ---- tail ------------------------------------------------------------------------------------------------------------
L = W['back']; r = near(L, (1262, 72))
S = poly(L[r:], [(1300, 160), (1262, 110)])
paint('deep', S); shapes(body.TAIL, S)
tip = near(L, (1570, 130.6)) - r; n = len(L) - r
edge(L[r:], [(0, 3.3), (.12, 3.1), (.3, 2.5), (tip / n * .85, 2.4), (tip / n, 2.9), (tip / n * 1.2, 2.3), (.8, 2.9), (.93, 3.4), (1, 2.6)], S)

# ---- far foreleg -----------------------------------------------------------------------------------------------------
S = poly(W['farfore'], rev('farfore_back'))
paint('deep', S)
paint('mid', poly([(700, 326), (772, 326), (792, 336), (815, 330), (830, 392), (700, 392)]), S)
shapes(body.FARFORE, S)
for t in P['farfore']['light']: paint('light', ring(t), S)
L = W['farfore']; a = near(L, (851.5, 243.5)); b = near(L, (751.6, 329.7)); c = near(L, (728.9, 348.4)); d = near(L, (733.8, 378.9))
edge(L[:a + 1], [(0, 2), (.4, 2.8), (1, 2.6)], S)
edge(L[a:b], [(0, 2.4), (.12, 4), (.4, 4.4), (.62, 4.6), (.85, 4.2), (1, 2.4)], S)
edge(L[b:c], [(0, 2.2), (.4, 3.4), (.8, 3), (1, 1.8)], S)
edge(L[c:d], [(0, 1.8), (.35, 3), (.75, 2.8), (1, 1.4)], S)
edge(L[d:], [(0, 1.4), (.25, 1.8), (.5, 1.6), (.8, 1.8), (1, 2.2)], S)
edge(rev('farfore_back'), [(0, 2.4), (.1, 2.4), (.3, 3.4), (.62, 3.8), (.72, 4.6), (.82, 3), (1, 2)], S)
for t, wl in P['farfore']['lines']: draw(t, wl, S)

# ---- trunk with the near hind leg ------------------------------------------------------------------------------------
L = W['back']; r2 = near(L, (1283, 81.3))
S = poly(W['hump'], L[:r2], W['rump'], rev('groin'), rev('belly'), [(1040, 250), (985, 262)], rev('chest'), [(876, 200), (840, 170), (812, 122)])
TRUNK = S
paint('deep', S)
def stripes(lst, clip):
    for tone, name, text in lst:
        q = ring(text, tone); paint(tone.strip('-'), q, clip)
        for t2, n2, x2 in body.SPLIT:
            if n2 == name: paint(t2, both(q, ring(x2, fit=False)), clip)
stripes(body.TORSO, S)
G = W['groin']; k0 = near(G, (1337.5, 270.5)); k1 = near(G, (1315, 368.7)); k2 = near(G, (1390.6, 281))
edge(W['chest'], [(0, 4), (.3, 4.4), (.7, 3.8), (1, 2.6)], S)
edge(W['belly'], [(0, 1.6), (.12, 1.8), (.2, 3), (.5, 4.4), (.75, 4), (1, 3.6)], S)
draw("1206.5,189.6 1198,186.4 1188,182.8 1178,180 1168.5,178.2 1156,176.3", [(0, 3), (.4, 2), (.8, 1), (1, .3)], S)
edge(G[:k0 + 1], [(0, 3.6), (.15, 4), (.6, 4.2), (1, 3.4)], S)
edge(G[k0:k1], [(0, 2.8), (.3, 3.2), (.6, 3), (.8, 3), (1, 1.6)], S)
edge(G[k1:], [(0, 1.6), (.2, 1.8), (.45, 1.6), (.7, 2.4), (1, 3)], S)
R = W['rump']; q = near(R, (1386.5, 241.5))
draw("1262.5,76.3 1268.5,80.2 1274.3,86 1279.6,93", [(0, 2.2), (.5, 1.3), (1, .3)], S)
edge(np.concatenate([L[near(L, (1262, 72)):near(L, (1276, 78.2))], R]), [(0, .6), (.05, 2), (.12, 4), (.3, 4.2), (.55, 3.6), (.8, 2.8), (.88, 3.2), (1, 3)], S)
edge(np.concatenate([W['hump'], L[1:r2]]), [(0, 2.6), (.05, 4.2), (.13, 4.4), (.2, 3), (.27, 3.4), (.32, 3), (.36, 2.8), (.5, 2.9), (.75, 3.2), (.92, 3.4), (1, 3.2)], S)

# ---- near foreleg ----------------------------------------------------------------------------------------------------
F = W['fore']
S = poly(F, rev('fore_back'), [(1045, 205), (1000, 212), (975, 240)])
BOTH = plus(S, TRUNK)
paint('light', minus(S, TRUNK))
stripes(body.FORELEG, BOTH)
for t in P['fore']['mid']: paint('mid', ring(t, 'mid-'), S)
f0 = near(F, (964, 349.6)); f1 = near(F, (944.8, 386.2))
# the back of the shoulder: from the hump down over the elbow into the back of the leg
sh = Curve("947,63.5 957,69.5 968,76.5 980,85.2 992,95.8 1003.5,107.6 1012.5,119 1018.8,130.5 1022.4,144 *1025.4,166.3 1033,179.5 1041.5,194 *1051.7,211.2").line(.35)
draw_sh = stroke(sh, w([(0, .4), (.12, 1), (.35, 1.4), (.45, 2.6), (.62, 3.2), (.68, 3.4), (.85, 3.6), (1, 3.4)])); paint('line', draw_sh, BOTH)
edge(W['fore_back'], [(0, 3.2), (.2, 3), (.35, 3.4), (.6, 3.6), (.85, 3), (1, 2.4)], S)
edge(F[:f0], [(0, 2.4), (.2, 3.4), (.5, 3.8), (.8, 3.4), (1, 2.4)], S)
edge(F[f0:f1], [(0, 2), (.12, 3), (.25, 2), (.5, 3), (.8, 2.6), (1, 1.4)], S)
edge(F[f1:], [(0, 1.4), (.2, 1.8), (.4, 1.6), (.65, 1.8), (1, 2.4)], S)
draw("973.2,252 975.6,245 978.8,238.7 983,233.2 988.8,228.4 995.5,223.6 1001.3,219.2", [(0, 2.6), (.3, 2.2), (.7, 1.2), (1, .3)], BOTH)
for t, wl in P['fore']['lines']: draw(t, wl, S)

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
edge(W['brow'], [(0, 1.6), (1, 1.8)], S); edge(W['lid'], [(0, .8), (.5, 1.9), (1, 1.4)], S)
edge(W['nose'], [(0, 1.5), (.35, 2.6), (.6, 2.8), (.8, 1.8), (1, 1)], S)
edge(W['chin'], [(0, 1), (.2, 1.8), (.6, 1.7), (1, 1)], S)
J = W['jaw']; j1 = near(J, (821, 221.6)); j2 = near(J, (840.5, 217.6))
edge(J[:j1], [(0, 1), (.6, 2.2), (1, 1.4)], S); edge(J[j1:j2], [(0, 1.2), (.5, 1.2), (1, 1)], S); edge(J[j2:], [(0, 1), (.5, 2.8), (1, 1.8)], S)
R = W['ruff']; r1 = near(R, (893.6, 189.6)); r2 = near(R, (901.4, 182)); r3 = near(R, (898.7, 157)); r4 = near(R, (871, 141)); r5 = near(R, (879.3, 139.9))
edge(R[:r1], [(0, 1.6), (.5, 2.8), (1, 1.4)], S); edge(R[r1:r2], [(0, 1.2), (.5, 1.5), (1, 1)], S); edge(R[r2:r3], [(0, 1), (.5, 2), (1, 1.4)], S)
edge(R[r3:r4], [(0, 1.6), (.45, 3), (1, .8)], S); edge(R[r5:], [(0, .8), (.5, 1.5), (1, 1.5)], S)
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
def net():
    tones = [k for k in TONES if not T[k].is_empty]
    lines = shapely.union_all([shapely.boundary(T[k]) for k in tones], grid_size=GRID)
    lines = linemerge(lines)
    arcs = [l for l in (lines.geoms if hasattr(lines, 'geoms') else [lines])]
    out = []
    for l in arcs:
        c = np.array(l.coords)
        if l.is_ring:                                           # a closed line has no ends: keep two points of it
            j = int(np.hypot(*(c - c[0]).T).argmax())
            a, b = LineString(c[:j + 1]), LineString(c[j:])
            out += [np.array(a.simplify(FINE, preserve_topology=False).coords), np.array(b.simplify(FINE, preserve_topology=False).coords)]
        else: out.append(np.array(l.simplify(FINE, preserve_topology=False).coords))
    faces = [f for f in polygonize(shapely.union_all([LineString(c) for c in out], grid_size=GRID)) if f.area > 1e-9]
    for k in tones: shapely.prepare(T[k])
    tone = []
    for f in faces:
        q = f.representative_point(); hit = [k for k in tones if T[k].contains(q)]
        if not hit:
            ar = {k: T[k].intersection(f).area for k in tones}; k = max(ar, key=ar.get); hit = [k] if ar[k] > .5 * f.area else [None]
        tone.append(hit[0])
    return faces, tone
def clean(faces, tone, small=.7):
    """crumbs go to the neighbour with which they share the longest edge"""
    from shapely.strtree import STRtree
    for _ in range(4):
        tree = STRtree(faces); n = 0
        for i in sorted(range(len(faces)), key=lambda i: faces[i].area):
            if tone[i] is None: continue
            f = faces[i]; thin = f.area / max(f.length, 1e-9) < .09                 # under .18 px wide in the mean
            if f.area > small and not thin: continue
            if tone[i] == 'line' and f.area > .25 and not thin: continue
            best, who = 0, None
            for j in tree.query(f):
                if j == i or tone[j] is None or tone[j] == tone[i]: continue
                s = shapely.intersection(shapely.boundary(f), shapely.boundary(faces[j])).length
                if s > best: best, who = s, tone[j]
            if who and best > .15 * f.length: tone[i] = who; n += 1
        if not n: break
    return tone

faces, tone = net(); tone = clean(faces, tone)
OUT = {k: shapely.coverage_union_all([f for f, t in zip(faces, tone) if t == k]) for k in TONES}
def norm(c): return [[round((x - X0) / H, 5), round((Y0 - y) / H, 5)] for x, y in c[:-1]]
def listed(gm):
    r = []
    for p in (gm.geoms if hasattr(gm, 'geoms') else [gm]):
        if p.is_empty: continue
        r.append([norm(np.array(shapely.geometry.polygon.orient(p).exterior.coords))] + [norm(np.array(i.coords)) for i in shapely.geometry.polygon.orient(p).interiors])
    return sorted(r, key=lambda s: -Polygon(s[0]).area)
tones = {k: listed(OUT[k]) for k in TONES}
import bends
fig = {"about": "giant tiger of green light walking to the left over the roofs, traced from the old town picture; hidden paws and both hind feet drawn on", "kind": "flat",
       "tones": tones, "bends": bends.BENDS, "rings": bends.RINGS, "foot": bends.FOOT}
json.dump(fig, open(os.path.join(HERE, 'tiger.json'), 'w'), separators=(',', ':'))
n = sum(len(r) for v in tones.values() for s in v for r in s); xs = np.concatenate([np.array(s[0]) for v in tones.values() for s in v])
print({k: len(v) for k, v in tones.items()}, 'points', n, 'x', xs[:, 0].min(), xs[:, 0].max(), 'z', xs[:, 1].min(), xs[:, 1].max(), 'left out', sum(t is None for t in tone))
