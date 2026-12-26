"""Drawing tools for the signs and posters: curves through hand-set points (Hobby's splines), strokes that swell and taper,
paint in layers that are then cut from each other so that neighbours share their edges, the file, and honest comparisons.
Everything is drawn in pixels of the reference picture (x to the right, y down) and only turned into shares of the height at the end."""
import json, math, os
import cv2, numpy as np, shapely, shapely.prepared
from shapely.geometry import Polygon, MultiPolygon, LineString, Point, box
from shapely import affinity

HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.join(HERE, "work")
LOC = "/tmp/claude-0/s/214224207069/scratchpad/loc/"
ORDER = ["deep", "mid", "light", "line"]
_pics = {}

def picture(name):
    if name not in _pics: _pics[name] = cv2.cvtColor(cv2.imread(LOC + name + ".png"), cv2.COLOR_BGR2RGB)
    return _pics[name]

# ------------------------------------------------------------------ curves
FINE = .02                                              # largest error of a curve cut into straight pieces, in pixels of the reference picture
def resolution(high):
    """high: height of the figure in the picture. Curves are cut so finely that they are true to a fiftieth of a pixel at 1500 high, however small the figure is in the picture."""
    global FINE; FINE = .02 * high / 1500

def _bez(p0, p1, p2, p3, fine):
    """A cubic as points (without the first), as many as it needs: 'fine' is the largest error in pixels."""
    dd = max(np.hypot(*(p0 - 2 * p1 + p2)), np.hypot(*(p1 - 2 * p2 + p3)))
    n = max(1, int(math.ceil(math.sqrt(math.sqrt(3) / 18 * 6 * 1.75 * dd / fine)))); n = min(n, 400)
    t = np.linspace(0, 1, n + 1)[1:, None]; u = 1 - t
    return u ** 3 * p0 + 3 * u * u * t * p1 + 3 * u * t * t * p2 + t ** 3 * p3

def _rho(a, b):
    s2 = math.sqrt(2); ca, cb, sa, sb = math.cos(a), math.cos(b), math.sin(a), math.sin(b)
    return (2 + s2 * (sa - sb / 16) * (sb - sa / 16) * (ca - cb)) / (3 * (1 + .5 * (math.sqrt(5) - 1) * ca + .5 * (3 - math.sqrt(5)) * cb))

def hobby(pts, closed=False, d0=None, d1=None, curl=1.0, tension=1.0):
    """Hobby's spline through the points: list of (p0, c1, c2, p3). d0, d1: directions (radians) at its two ends."""
    P = np.asarray(pts, float); n = len(P)
    if not closed and n == 2 and d0 is None and d1 is None:
        return [(P[0], P[0] + (P[1] - P[0]) / 3, P[1] - (P[1] - P[0]) / 3, P[1])]
    m = n if closed else n - 1
    D = np.array([P[(i + 1) % n] - P[i] for i in range(m)]); L = np.hypot(D[:, 0], D[:, 1]) + 1e-9; A = np.arctan2(D[:, 1], D[:, 0])
    turn = lambda a: (a + math.pi) % (2 * math.pi) - math.pi
    M = np.zeros((n, n)); r = np.zeros(n)
    if closed:
        psi = np.array([turn(A[i] - A[i - 1]) for i in range(n)])
        for i in range(n):
            h, j = (i - 1) % n, (i + 1) % n
            M[i, h] += 1 / L[h]; M[i, i] += 2 / L[h] + 2 / L[i]; M[i, j] += 1 / L[i]
            r[i] = -2 * psi[i] / L[h] - psi[j] / L[i]
    else:
        psi = np.zeros(n)
        for i in range(1, n - 1): psi[i] = turn(A[i] - A[i - 1])
        if d0 is None: M[0, 0] = curl * 1 + 2; M[0, 1] = 2 * curl + 1; r[0] = -(2 * curl + 1) * psi[1] if n > 2 else 0
        else: M[0, 0] = 1; r[0] = turn(d0 - A[0])
        for i in range(1, n - 1):
            M[i, i - 1] = 1 / L[i - 1]; M[i, i] = 2 / L[i - 1] + 2 / L[i]; M[i, i + 1] = 1 / L[i]
            r[i] = -2 * psi[i] / L[i - 1] - (psi[i + 1] / L[i] if i + 1 < n - 1 else 0)
        if d1 is None: M[-1, -1] = curl * 1 + 2; M[-1, -2] = 2 * curl + 1; r[-1] = 0
        else: M[-1, -1] = 1; r[-1] = turn(d1 - A[-1])
    th = np.linalg.solve(M, r); out = []
    for i in range(m):
        j = (i + 1) % n; a = th[i]; b = -psi[j] - th[j] if (closed or j < n - 1) else -th[j]
        if not closed and j == n - 1: b = -th[j]
        a, b = max(-2.6, min(2.6, a)), max(-2.6, min(2.6, b))
        ra, rb = min(4, abs(_rho(a, b))) / tension, min(4, abs(_rho(b, a))) / tension
        e = D[i] / L[i]; rot = lambda v, t: np.array([v[0] * math.cos(t) - v[1] * math.sin(t), v[0] * math.sin(t) + v[1] * math.cos(t)])
        out.append((P[i], P[i] + rot(e, a) * L[i] * ra, P[j] - rot(e, -b) * L[i] * rb, P[j]))
    return out

def _split(pts):
    """(x, y), (x, y, "c") corner, (x, y, "t") where a straight line runs smoothly into a curve, (x, y, 6.0) corner rounded by 6."""
    xy = np.array([p[:2] for p in pts], float); f = [p[2] if len(p) > 2 else "" for p in pts]; return xy, f

def _fillet(a, p, b, r):
    u, v = a - p, b - p; lu, lv = np.hypot(*u), np.hypot(*v); u, v = u / lu, v / lv
    ang = math.acos(max(-1, min(1, float(u @ v)))); d = min(r / math.tan(ang / 2), .5 * lu, .5 * lv); r = d * math.tan(ang / 2)
    return p + u * d, p + v * d, r, ang

def ring(pts, fine=None):
    """A closed outline. Two corners in a row give a straight line, points without a mark a smooth curve through them."""
    fine = fine or FINE; xy, f = _split(pts); n = len(xy); br = [i for i in range(n) if f[i] != ""]
    if not br:
        out = [xy[0]]
        for s in hobby(xy, True): out += list(_bez(*s, fine))
        return np.array(out[:-1])
    out = []
    for a, b in zip(br, br[1:] + [br[0] + n]):
        run = [xy[i % n] for i in range(a, b + 1)]
        if len(run) == 2: out.append(("l", run, a, b % n)); continue
        d0 = d1 = None
        if f[a] == "t": v = xy[a] - xy[(a - 1) % n]; d0 = math.atan2(v[1], v[0])
        if f[b % n] == "t": v = xy[(b + 1) % n] - xy[b % n]; d1 = math.atan2(v[1], v[0])
        out.append(("s", run, a, b % n, d0, d1))
    P = []
    for s in out:
        a, b = s[2], s[3]; run = s[1]
        if isinstance(f[a], (int, float)):              # a rounded corner between two straight lines
            q0, q1, r, ang = _fillet(xy[(a - 1) % n], xy[a], xy[(a + 1) % n], f[a])
            c = q0 + (xy[a] - q0) * .5523 * (ang and 1); k = 4 / 3 * math.tan((math.pi - ang) / 4) * r
            u0 = (xy[a] - q0) / (np.hypot(*(xy[a] - q0)) + 1e-9); u1 = (xy[a] - q1) / (np.hypot(*(xy[a] - q1)) + 1e-9)
            P += [q0] + list(_bez(q0, q0 + u0 * k, q1 + u1 * k, q1, fine))
        else: P.append(run[0])
        if s[0] == "s":
            for g in hobby(run, False, s[4], s[5]): P += list(_bez(*g, fine))
            P.pop()
    P = np.array(P); keep = np.hypot(*(P - np.roll(P, 1, 0)).T) > 1e-6
    return P[keep]

def line(pts, fine=None):
    """An open curve through the points (the same marks)."""
    fine = fine or FINE; xy, f = _split(pts); n = len(xy); br = sorted({0, n - 1, *[i for i in range(n) if f[i] != ""]}); P = [xy[0]]
    for a, b in zip(br, br[1:]):
        run = xy[a:b + 1]
        if len(run) == 2: P.append(run[1]); continue
        d0 = d1 = None
        if f[a] == "t" and a > 0: v = xy[a] - xy[a - 1]; d0 = math.atan2(v[1], v[0])
        if f[b] == "t" and b < n - 1: v = xy[b + 1] - xy[b]; d1 = math.atan2(v[1], v[0])
        for g in hobby(run, False, d0, d1): P += list(_bez(*g, fine))
    return np.array(P)

def shape(pts, *holes, fine=None):
    p = Polygon(ring(pts, fine), [ring(h, fine) for h in holes]); return p if p.is_valid else p.buffer(0)

def _pchip(x, y, q):
    from scipy.interpolate import PchipInterpolator
    return PchipInterpolator(x, y)(q)

def stroke(pts, wide=None, ends="taper", fine=None):
    """A line that swells and tapers. pts: (x, y, w) with the width at each point, or (x, y) and one width. A fourth value "c": corner."""
    fine = fine or FINE; P = np.array([p[:2] for p in pts], float); W = np.array([p[2] if len(p) > 2 else wide for p in pts], float)
    f = [p[3] if len(p) > 3 else "" for p in pts]; br = [0] + [i for i in range(1, len(P) - 1) if f[i] == "c"] + [len(P) - 1]
    C, S = [P[0]], [0]                                  # the middle line and which point it belongs to
    for a, b in zip(br, br[1:]):
        for k, g in enumerate(hobby(P[a:b + 1])):
            q = np.concatenate([_bez(*g, fine / 3)]); m = max(1, int(6 / max(1, len(q)))); C += list(q); S += list(a + k + np.arange(1, len(q) + 1) / len(q))
    C, S = np.array(C), np.array(S); keep = np.r_[True, np.hypot(*np.diff(C, axis=0).T) > 1e-7]; C, S = C[keep], S[keep]
    if len(C) < 24:                                     # long straight pieces need points as well, for the width
        t = np.r_[0, np.cumsum(np.hypot(*np.diff(C, axis=0).T))]; q = np.unique(np.r_[t, np.linspace(0, t[-1], 24)])
        C = np.stack([np.interp(q, t, C[:, 0]), np.interp(q, t, C[:, 1])], 1); S = np.interp(q, t, S)
    w = np.interp(S, np.arange(len(P)), W) if len(P) < 3 else _pchip(np.arange(len(P)), W, S)
    w = np.maximum(w, 0) / 2
    T = np.gradient(C, axis=0); T /= np.hypot(*T.T)[:, None] + 1e-12; N = np.stack([-T[:, 1], T[:, 0]], 1)
    quads = []
    A, B = C + N * w[:, None], C - N * w[:, None]
    body = Polygon(np.r_[A, B[::-1]])
    if not body.is_valid:                               # tight bends: piece by piece
        body = shapely.union_all([Polygon([A[i], A[i + 1], B[i + 1], B[i]]).buffer(1e-6) for i in range(len(C) - 1)])
    parts = [body]
    if ends == "round": parts += [Point(C[0]).buffer(w[0], 24), Point(C[-1]).buffer(w[-1], 24)]
    return shapely.union_all(parts)

def ellipse(cx, cy, rx, ry=None, rot=0.0, n=None, fine=None):
    fine = fine or FINE; ry = ry or rx; n = n or max(24, int(math.pi / math.acos(max(0, 1 - fine / max(rx, ry))))); a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    p = np.stack([rx * np.cos(a), ry * np.sin(a)], 1); c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    return Polygon(np.stack([cx + p[:, 0] * c - p[:, 1] * s, cy + p[:, 0] * s + p[:, 1] * c], 1))

def polys(g):
    if g is None or g.is_empty: return []
    if g.geom_type == "Polygon": return [g]
    return [p for q in g.geoms for p in polys(q)] if hasattr(g, "geoms") else []

# ------------------------------------------------------------------ fitting curves to what the picture shows
def fit(points, corners=(), err=.35, closed=True):
    """Long smooth cubics through a traced outline (Schneider's fit), cut only at the given corners. Returns a ring of points."""
    P = np.asarray(points, float); n = len(P)
    ix = sorted({int(np.argmin(((P - np.array(c[:2])) ** 2).sum(1))) for c in corners})
    if not ix: ix = [0]; loop = True
    else: loop = False
    out = []
    for a, b in zip(ix, ix[1:] + [ix[0] + n]):
        run = P[np.arange(a, b + 1) % n]
        if loop:
            t = P[2 % n] - P[-2]; t /= np.hypot(*t); segs = _fitcubic(run, t, -t, err)
        else: segs = _fitcubic(run, _tan(run), _tan(run[::-1]), err)
        for s in segs: out.append(s)
    return out

def _tan(run, reach=3.0):
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(run, axis=0).T))]; k = max(1, int(np.searchsorted(d, min(reach, d[-1] * .4)))); v = run[k] - run[0]
    return v / (np.hypot(*v) + 1e-9)

def _fitcubic(P, t1, t2, err, depth=0):
    if len(P) <= 2: d = np.hypot(*(P[-1] - P[0])) / 3; return [(P[0], P[0] + t1 * d, P[-1] + t2 * d, P[-1])]
    u = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; u /= u[-1]
    for k in range(12):
        b = _gen(P, u, t1, t2); q = _at(b, u); e = ((q - P) ** 2).sum(1); m = int(e.argmax())
        if e[m] < err * err: return [b]
        if e[m] > (err * 6) ** 2 and k > 1: break
        u = _newton(b, P, u)
    m = min(max(m, 2), len(P) - 3) if len(P) > 6 else len(P) // 2
    w = min(8, m, len(P) - 1 - m); t = P[m - w] - P[m + w]; t /= np.hypot(*t) + 1e-9
    return _fitcubic(P[:m + 1], t1, t, err, depth + 1) + _fitcubic(P[m:], -t, t2, err, depth + 1)

def _at(b, u):
    u = np.asarray(u)[:, None]; v = 1 - u; return v ** 3 * b[0] + 3 * v * v * u * b[1] + 3 * v * u * u * b[2] + u ** 3 * b[3]

def _gen(P, u, t1, t2):
    v = 1 - u; b0, b1, b2, b3 = v ** 3, 3 * u * v * v, 3 * u * u * v, u ** 3
    A1, A2 = t1 * b1[:, None], t2 * b2[:, None]; R = P - (P[0] * (b0 + b1)[:, None] + P[-1] * (b2 + b3)[:, None])
    c = np.array([[(A1 * A1).sum(), (A1 * A2).sum()], [(A1 * A2).sum(), (A2 * A2).sum()]]); x = np.array([(A1 * R).sum(), (A2 * R).sum()])
    L = np.hypot(*(P[-1] - P[0])); det = np.linalg.det(c)
    a1, a2 = np.linalg.solve(c, x) if abs(det) > 1e-9 else (L / 3, L / 3)
    if a1 < L * .02 or a2 < L * .02 or a1 > L * 3 or a2 > L * 3: a1 = a2 = L / 3
    return (P[0], P[0] + t1 * a1, P[-1] + t2 * a2, P[-1])

def _newton(b, P, u):
    b = [np.asarray(q) for q in b]; d1 = [3 * (b[i + 1] - b[i]) for i in range(3)]; d2 = [2 * (d1[i + 1] - d1[i]) for i in range(2)]
    t = u[:, None]; v = 1 - t; q = _at(b, u); a = v * v * d1[0] + 2 * v * t * d1[1] + t * t * d1[2]; c = v * d2[0] + t * d2[1]
    f = ((q - P) * a).sum(1); g = (a * a).sum(1) + ((q - P) * c).sum(1)
    return np.maximum.accumulate(np.clip(np.where(np.abs(g) > 1e-9, u - f / np.where(np.abs(g) > 1e-9, g, 1), u), 0, 1))

def sharpen(c, corners, near=2.4, far=7.0, reach=4.5):
    """A traced outline is round at its points (the picture is blurred there). For every corner: forget the outline within 'near',
    lay a line through what follows up to 'far' on both sides and put the point where the two lines meet."""
    P = np.asarray(c, float); n = len(P); done = []; cut = np.zeros(n, bool); put = {}
    step = np.hypot(*(np.roll(P, -1, 0) - P).T); 
    for q in corners:
        r = q[2] if len(q) > 2 else near; f = q[3] if len(q) > 3 else far
        i = int(np.argmin(((P - np.array(q[:2])) ** 2).sum(1))); sides = []
        if r == 0: put[i] = P[i]; continue                                   # a soft notch: stays as traced
        for d in (1, -1):
            s, j = 0.0, i; seg = []; gone = []
            while s < f:
                j2 = (j + d) % n; s += np.hypot(*(P[j2] - P[j])); j = j2
                (gone if s < r else seg).append(j)
            sides.append((np.array(seg), gone))
        L = []
        for seg, _ in sides:
            Q = P[seg]; m = Q.mean(0); u = np.linalg.svd(Q - m)[2][0]; L.append((m, u))
        (m1, u1), (m2, u2) = L; M = np.stack([u1, -u2], 1)
        X = m1 + u1 * np.linalg.solve(M, m2 - m1)[0] if abs(np.linalg.det(M)) > .08 else P[i]
        if np.hypot(*(X - P[i])) > reach: X = P[i] + (X - P[i]) / np.hypot(*(X - P[i])) * reach
        for _, g in sides: cut[g] = True
        cut[i] = True; put[i] = X
    out, marks = [], []
    for i in range(n):
        if i in put: marks.append(tuple(put[i])); out.append(put[i])
        elif not cut[i]: out.append(P[i])
    return np.array(out), marks

def flat(segs, fine=None):
    fine = fine or FINE; out = [segs[0][0]]
    for s in segs: out += list(_bez(*[np.asarray(q, float) for q in s], fine))
    return np.array(out[:-1]) if np.hypot(*(out[-1] - out[0])) < 1e-6 else np.array(out)

def outline(mask_values, level, x0=0, y0=0, k=1.0):
    """Borders of a smooth field (float picture) at a level, finer than a pixel, longest first, in pixels of the reference picture."""
    from skimage import measure
    c = [np.stack([q[:, 1], q[:, 0]], 1) for q in measure.find_contours(mask_values, level)]
    c = [((q + .5) / k - .5 + .5 + np.array([x0, y0])) for q in c if len(q) > 8]
    return sorted(c, key=lambda q: -abs(Polygon(q).area if len(q) > 3 else 0))

# ------------------------------------------------------------------ the figure
def thin_out(names, shapes, err, grid):
    """Takes points out of a set of neighbouring shapes. Every border runs as one line from knot to knot and is thinned once, so neighbours keep sharing it."""
    knots = shapely.line_merge(shapely.union_all([p.boundary for p in shapes])); lines = [g.simplify(err, preserve_topology=True) for g in (knots.geoms if hasattr(knots, "geoms") else [knots])]
    faces = [f for f in shapely.polygonize([shapely.union_all(lines, grid_size=grid / 20)]).geoms]; tree = shapely.STRtree(shapes); got = {}
    for f in faces:
        hit = tree.query(f.representative_point(), predicate="within")
        if len(hit): got.setdefault(int(hit[0]), []).append(f)
    order = sorted(got); return [names[i] for i in order], [shapely.union_all(got[i]) if len(got[i]) > 1 else got[i][0] for i in order]

class Fig:
    """Paint shapes one over the other, then cut: every point belongs to the topmost paint, neighbours share their edges."""
    def __init__(s, name, about):
        s.name, s.about, s.coat, s.extra = name, about, [], {}
    def paint(s, tone, *gs):
        for g in gs:
            g = g if g.is_valid else g.buffer(0); s.coat.append((tone, g))
        return s
    def wipe(s, *gs):
        for g in gs: s.coat.append((None, g))
        return s
    def tones(s):
        out = {k: [] for k in ORDER}; over = Polygon()
        for tone, g in reversed(s.coat):
            v = g.difference(over) if not over.is_empty else g
            if tone: out[tone].append(v)
            over = over.union(g)
        return {k: shapely.union_all(v) if v else Polygon() for k, v in out.items()}
    def make(s, x0, foot, high, crumb=1.2, thin=.12, fine=.06, grid=2e-5, bends=None, rings=None, dissolve=0):
        """x0: middle, foot: lowest line, high: height, all in pixels of the picture. crumb: smallest area in square pixels at 1500 high.
        All borders become one net on a fine grid; each mesh of it gets the topmost paint. So neighbours share every point."""
        k = 1 / high; px = 1 / 1500.0
        to = lambda g: shapely.transform(g, lambda p: np.stack([(p[:, 0] - x0) * k, (foot - p[:, 1]) * k], 1))
        coat = [(t, to(g)) for t, g in s.coat if not g.is_empty]
        net = shapely.union_all([p.boundary for _, g in coat for p in polys(g)], grid_size=grid)
        faces = list(shapely.polygonize([net]).geoms) if net.geom_type != "LineString" else [Polygon(net)]
        tree = [shapely.prepared.prep(g) for _, g in coat]
        items = []
        for p in faces:
            q = p.representative_point(); t = next((coat[i][0] for i in range(len(coat) - 1, -1, -1) if tree[i].contains(q)), None); items.append([t, p])
        # crumbs go to the neighbour with which they share the most border
        small = lambda p: p.area < crumb * px * px or p.buffer(-thin * px).is_empty
        for _ in range(12):
            bad = [i for i, (t, p) in enumerate(items) if small(p)]
            if not bad: break
            idx = shapely.STRtree([p for _, p in items]); is_bad = set(bad); gets = {}; gone = set()
            for i in bad:                                                    # all crumbs of one round at once, however many share a neighbour
                p = items[i][1]; best, much = None, 0
                for j in idx.query(p, predicate="intersects"):
                    if j == i or j in is_bad: continue
                    m = p.boundary.intersection(items[j][1].boundary).length
                    if m > much: best, much = int(j), m
                if best is not None: gets.setdefault(best, []).append(i); gone.add(i)
            if not gone:                                                     # only crumbs among themselves: nothing to give them to
                items = [[t, p] for i, (t, p) in enumerate(items) if i not in is_bad]; break
            items = [[t, shapely.union_all([p] + [items[g][1] for g in gets[i]], grid_size=grid) if i in gets else p] for i, (t, p) in enumerate(items) if i not in gone]
        T = {t: shapely.union_all([p for u, p in items if u == t], grid_size=grid) for t in ORDER if any(u == t for u, _ in items)}
        flat_ = [(t, p) for t in ORDER for p in polys(T.get(t))]
        clean = shapely.coverage_clean([p for _, p in flat_], gap_width=.35 * px)                 # hairline gaps left by the grid go to a neighbour
        flat_, geo = thin_out(flat_, clean, fine * px, grid)                                      # largest error of an edge: 'fine' pixels at 1500 high
        s.done = {t: [] for t in ORDER}
        for (t, _), p in zip(flat_, geo):
            for q in polys(p):
                q = shapely.geometry.polygon.orient(q)
                s.done[t].append([[[round(float(x), 5), round(float(z), 5)] for x, z in list(r.coords)[:-1]] for r in [q.exterior, *q.interiors]])
        s.data = {"about": s.about, "kind": "flat", "tones": {t: v for t, v in s.done.items() if v}}
        if bends: s.data["bends"] = bends
        if rings: s.data["rings"] = rings
        s.data["foot"] = dissolve; s.data.update(s.extra); s.place = (x0, foot, high)
        path = os.path.join(HERE, s.name + ".json"); json.dump(s.data, open(path, "w"), ensure_ascii=False, separators=(",", ":"))
        n = sum(len(r) for v in s.done.values() for q in v for r in q)
        ps = [Polygon(q[0], q[1:]) for v in s.done.values() for q in v]
        u = shapely.union_all(ps); r = .175 * px; closed = u.buffer(r, join_style="mitre", mitre_limit=4).buffer(-r, join_style="mitre", mitre_limit=4).difference(u.buffer(.004 * px))
        gaps = sum(max(g.bounds[2] - g.bounds[0], g.bounds[3] - g.bounds[1]) > 8 * px for g in polys(closed))     # unpainted places narrower than .35 px and longer than 8 px; shorter ones are the tips of notches
        print(f"{s.name}: {len(ps)} shapes, {n} points, {os.path.getsize(path) / 1024:.0f} KB; " + ", ".join(f"{t} {len(v)}" for t, v in s.done.items() if v) +
              f"; broken {sum(not p.is_valid for p in ps)}, neighbours fit {bool(shapely.coverage_is_valid(ps))}, hairline gaps {gaps}, smallest {min(p.area for p in ps) / px / px:.1f} px2")
        return s

# ------------------------------------------------------------------ pictures of it
def hexrgb(h): return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32)

def soften(g, sigma=.4, step=.04):
    """rounds an outline by a bell curve along its length: takes out faint angles and hairline steps, keeps the shape"""
    from scipy.ndimage import gaussian_filter1d
    out = []
    for p in polys(g):
        def go(r):
            L = r.length; n = max(16, int(L / step)); P = np.array([r.interpolate(t).coords[0] for t in np.linspace(0, L, n, endpoint=False)])
            return gaussian_filter1d(P, sigma / (L / n), axis=0, mode="wrap")
        out.append(Polygon(go(p.exterior), [go(h) for h in p.interiors]).buffer(0))
    return shapely.union_all(out)

def render(data, colours, W, H, to, ground, SS=4):
    """Each fine pixel belongs to one tone, then averaged: no false seams. to: figure units -> pixels. ground: colour or picture."""
    lab = np.zeros((H * SS, W * SS), np.uint8)
    for i, t in enumerate(ORDER):
        for s in data["tones"].get(t, []):
            M = np.zeros_like(lab); cv2.fillPoly(M, [np.round(to(np.asarray(r, float)) * SS * 16).astype(np.int32) for r in s], 1, cv2.LINE_8, 4); lab[M > 0] = i + 1
    img = np.empty((H, W, 3), np.float32); img[:] = hexrgb(ground) if isinstance(ground, str) else ground
    foot = data.get("foot") or 0
    for i, t in enumerate(ORDER):
        if t not in colours: continue
        v = cv2.resize((lab == i + 1).astype(np.float32), (W, H), interpolation=cv2.INTER_AREA)[..., None]
        c, a = colours[t]; img = img + (hexrgb(c) - img) * v * a
    return np.clip(img, 0, 255).astype(np.uint8)

def crop(pic, x0, x1, y0, y1, k):
    im = picture(pic)[int(y0):int(y1), int(x0):int(x1)]; return cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_LANCZOS4)

def compare(fig, pic, box_, k, colours, ground, out=None, edges=True, cut=None):
    """The picture, the figure at the same size, and the figure's outlines over the picture. box_ = x0, x1, y0, y1 in the picture."""
    x0, x1, y0, y1 = [int(v) for v in box_]; a = crop(pic, x0, x1, y0, y1, k); H, W = a.shape[:2]; fx, foot, high = fig.place
    to = lambda p: np.stack([(fx + p[:, 0] * high - x0) * k, (foot - p[:, 1] * high - y0) * k], 1)
    b = render(fig.data, colours, W, H, to, ground if isinstance(ground, str) else ground)
    c = a.copy(); hues = {"deep": (0, 200, 255), "mid": (255, 230, 0), "light": (255, 40, 160), "line": (0, 255, 60)}
    for t in ORDER:
        for s in fig.data["tones"].get(t, []):
            for r in s: cv2.polylines(c, [np.round(to(np.asarray(r)) * 16).astype(np.int32)], True, hues[t], 1, cv2.LINE_AA, 4)
    gap = np.full((H, 8, 3), 255, np.uint8); sheet = np.hstack([a, gap, b, gap, c]) if edges else np.hstack([a, gap, b])
    if out: cv2.imwrite(out, cv2.cvtColor(sheet, cv2.COLOR_RGB2BGR)); print(out, sheet.shape[1], "x", sheet.shape[0])
    return a, b, c

def save(img, out): cv2.imwrite(out, cv2.cvtColor(img, cv2.COLOR_RGB2BGR)); print(out, img.shape[1], "x", img.shape[0])

def show(name, colours, ground, high=1200, out=None):
    """The figure alone and large."""
    d = json.load(open(os.path.join(HERE, name + ".json"))); P = np.concatenate([np.asarray(s[0]) for v in d["tones"].values() for s in v])
    x0, x1, z0, z1 = P[:, 0].min(), P[:, 0].max(), P[:, 1].min(), P[:, 1].max(); m = .04; k = high / (z1 - z0 + 2 * m); W = int(round((x1 - x0 + 2 * m) * k))
    to = lambda p: np.stack([(p[:, 0] - x0 + m) * k, (z1 + m - p[:, 1]) * k], 1)
    save(render(d, colours, W, high, to, ground), out or os.path.join(HERE, f"show_{name}.png"))
