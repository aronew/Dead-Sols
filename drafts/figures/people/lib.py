#!/usr/bin/env python3
"""lib.py: what all people of this folder share.

curve()    a smooth curve through a few points set by hand (Hobby's splines, as in METAFONT), corners where they are meant
tube()     a limb: a bent middle line with a thickness that changes
ink()      a line that swells and tapers
cut()      layers painted over each other -> tones that share their edges exactly, without slits or crumbs
save()     the file, as DISTRICTS.md section 4 wants it
paint(), strip(), beside()   pictures of it, for looking hard"""
import json, math, os, sys
sys.dont_write_bytecode = True
import cv2, numpy as np, shapely, shapely.ops
from shapely.geometry import Polygon, LineString, Point, box
from shapely import affinity
HERE = os.path.dirname(os.path.abspath(__file__))
LOC = "/tmp/claude-0/s/214224207069/scratchpad/loc/"
TOL = 0.00004                                   # how far a flattened curve may be from the true one (shares of the height); cut() thins it out later
GRID = 1e-5
ORDER = ["deep", "mid", "light", "line"]
V = lambda *a: np.array(a, float)

# ---------------------------------------------------------------- curves

def _f(t, p):
    return (2 + math.sqrt(2) * (math.sin(t) - math.sin(p) / 16) * (math.sin(p) - math.sin(t) / 16) * (math.cos(t) - math.cos(p))) / \
           (3 * (1 + .5 * (math.sqrt(5) - 1) * math.cos(t) + .5 * (3 - math.sqrt(5)) * math.cos(p)))

_wrap = lambda a: (a + math.pi) % (2 * math.pi) - math.pi

def _open(P, d0=None, d1=None, curl=1.0):
    """Hobby's curve through P (open). d0, d1: directions at its ends in degrees. -> list of cubic pieces"""
    P = [np.asarray(p, float) for p in P]; n = len(P) - 1
    c = [P[i + 1] - P[i] for i in range(n)]; d = [max(np.hypot(*v), 1e-12) for v in c]; a = [math.atan2(v[1], v[0]) for v in c]
    if n == 1 and d0 is None and d1 is None: return [(P[0], None, None, P[1])]
    psi = [0.0] + [_wrap(a[k] - a[k - 1]) for k in range(1, n)] + [0.0]
    A = np.zeros((n + 1, n + 1)); R = np.zeros(n + 1)
    if d0 is not None: A[0, 0] = 1; R[0] = _wrap(math.radians(d0) - a[0])
    else: A[0, 0] = curl + 2; A[0, 1] = 2 * curl + 1; R[0] = -(2 * curl + 1) * psi[1]
    for k in range(1, n):
        A[k, k - 1] = 1 / d[k - 1]; A[k, k] = 2 / d[k - 1] + 2 / d[k]; A[k, k + 1] = 1 / d[k]; R[k] = -2 / d[k - 1] * psi[k] - psi[k + 1] / d[k]
    if d1 is not None: A[n, n] = 1; R[n] = _wrap(math.radians(d1) - a[n - 1])
    else: A[n, n] = curl + 2; A[n, n - 1] = 2 * curl + 1
    th = np.linalg.solve(A, R); out = []
    for k in range(n):
        t, p = th[k], (-psi[k + 1] - th[k + 1])
        u = P[k] + _f(t, p) * d[k] * V(math.cos(a[k] + t), math.sin(a[k] + t)); v = P[k + 1] - _f(p, t) * d[k] * V(math.cos(a[k] - p), math.sin(a[k] - p))
        out.append((P[k], u, v, P[k + 1]))
    return out

def _ring(P):
    """Hobby's curve through P, closed and without a corner."""
    P = [np.asarray(p, float) for p in P]; n = len(P)
    c = [P[(i + 1) % n] - P[i] for i in range(n)]; d = [max(np.hypot(*v), 1e-12) for v in c]; a = [math.atan2(v[1], v[0]) for v in c]
    psi = [_wrap(a[k] - a[k - 1]) for k in range(n)]; A = np.zeros((n, n)); R = np.zeros(n)
    for k in range(n):
        A[k, k - 1] += 1 / d[k - 1]; A[k, k] += 2 / d[k - 1] + 2 / d[k]; A[k, (k + 1) % n] += 1 / d[k]; R[k] = -2 / d[k - 1] * psi[k] - psi[(k + 1) % n] / d[k]
    th = np.linalg.solve(A, R); out = []
    for k in range(n):
        j = (k + 1) % n; t, p = th[k], -psi[j] - th[j]
        out.append((P[k], P[k] + _f(t, p) * d[k] * V(math.cos(a[k] + t), math.sin(a[k] + t)), P[j] - _f(p, t) * d[k] * V(math.cos(a[k] - p), math.sin(a[k] - p)), P[j]))
    return out

def _flat(pieces, tol):
    out = [pieces[0][0]]
    for p0, u, v, p1 in pieces:
        if u is None: out.append(p1); continue
        m = max(np.hypot(*(p0 - 2 * u + v)), np.hypot(*(u - 2 * v + p1))); n = max(1, math.ceil(math.sqrt(.75 * m / tol))); t = np.linspace(0, 1, n + 1)[1:, None]
        out.extend((1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * u + 3 * (1 - t) * t * t * v + t ** 3 * p1)
    return np.array(out)

def curve(pts, closed=False, tol=None, d0=None, d1=None):
    """Through pts. A point is (x, z) or (x, z, "c"): a corner there. (x, z, 30): a corner that the curve leaves in the direction of 30 degrees;
    (x, z, 30, 45): it comes in at 30 and leaves at 45 (None: free). Between two corners without anything between them the line is straight."""
    tol = tol or TOL; P = [V(p[0], p[1]) for p in pts]; n = len(P)
    def look(p):
        if len(p) == 2: return None
        if p[2] == "c": return (None, None)
        return (p[2], p[3]) if len(p) == 4 else (None, p[2])
    C = [look(p) for p in pts]; k = [i for i, c in enumerate(C) if c is not None]
    if closed and not k: return _flat(_ring(P), tol)[:-1]
    if closed:
        order = [(k[0] + i) % n for i in range(n + 1)]
    else:
        order = list(range(n)); C[0] = C[0] or (None, d0); C[-1] = C[-1] or (d1, None)
    out, seg = [], [order[0]]
    for i in order[1:]:
        seg.append(i)
        if C[i] is not None:
            q = _flat(_open([P[j] for j in seg], C[seg[0]][1], C[i][0]), tol); out.extend(q if not out else q[1:]); seg = [i]
    return np.array(out[:-1] if closed else out)

def shape(pts, **k):
    """A filled shape with this outline."""
    return clean(Polygon(curve(pts, closed=True, **k)))

def clean(g):
    if g.is_valid: return g
    g = shapely.make_valid(g, method="structure"); return only(g)

def only(g):
    """Only the areas of whatever came out of a cut."""
    ps = [p for p in shapely.get_parts(shapely.get_parts(g)) if p.geom_type == "Polygon" and p.area > 1e-9]
    return shapely.union_all(ps) if ps else Polygon()

def along(p, n):
    """n points at even distances on the line p."""
    p = np.asarray(p, float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; t = np.linspace(0, s[-1], n)
    return np.stack([np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])], 1), s[-1]

def bent(pts, soft=.04, tol=None):
    """A line with straight parts and rounded bends: thigh, knee, shin."""
    P = [V(*p[:2]) for p in pts]; out = [P[0]]
    for i in range(1, len(P) - 1):
        a, b = P[i - 1] - P[i], P[i + 1] - P[i]; q = min(soft, .48 * np.hypot(*a), .48 * np.hypot(*b)); p0 = P[i] + a / np.hypot(*a) * q; p1 = P[i] + b / np.hypot(*b) * q
        n = max(3, math.ceil(math.sqrt(np.hypot(*(p0 - 2 * P[i] + p1)) / 4 / (tol or TOL)))); t = np.linspace(0, 1, n + 1)[:, None]; out.extend((1 - t) ** 2 * p0 + 2 * (1 - t) * t * P[i] + t * t * p1)
    return np.array(out + [P[-1]])

def tube(line, radii, ends=(True, True), n=90):
    """A limb round the line; radii: [(share of its length, half thickness), …], joined smoothly. ends: round at the start, at the end?"""
    from scipy.interpolate import PchipInterpolator
    q, L = along(line, n); s = np.linspace(0, 1, n); rs = np.array(radii, float); r = PchipInterpolator(rs[:, 0], rs[:, 1])(s) if len(rs) > 1 else np.full(n, rs[0, 1])
    t = np.gradient(q, axis=0); t /= np.hypot(*t.T)[:, None]; m = np.stack([-t[:, 1], t[:, 0]], 1); dr = np.clip(np.gradient(r) / (L / (n - 1)), -.95, .95)
    a = q - t * (r * dr)[:, None] + m * (r * np.sqrt(1 - dr ** 2))[:, None]; b = q - t * (r * dr)[:, None] - m * (r * np.sqrt(1 - dr ** 2))[:, None]
    ps = [Polygon([a[i], a[i + 1], b[i + 1], b[i]]) for i in range(n - 1)]; ps = [p if p.is_valid else p.convex_hull for p in ps]
    if ends[0]: ps.append(Point(q[0]).buffer(r[0], 48))
    if ends[1]: ps.append(Point(q[-1]).buffer(r[-1], 48))
    g = shapely.union_all(ps, grid_size=1e-7); g = max(shapely.get_parts(g), key=lambda p: p.area); return Polygon(g.exterior)

def limb(line, radii, **k):
    """As tube(), and also its open outline: from the left side of its beginning round its end back to the right side of its beginning (for pen())."""
    g = tube(line, radii, **k); q, _ = along(line, 90); t = q[1] - q[0]; t /= np.hypot(*t); m = V(-t[1], t[0]) * radii[0][1]; e = LineString(g.exterior.coords); L = e.length
    a, b, z = (e.project(Point(p)) for p in (q[0] + m, q[0] - m, q[-1])); run = lambda u, v: shapely.get_coordinates(shapely.ops.substring(e, u, v)) if v >= u else np.r_[shapely.get_coordinates(shapely.ops.substring(e, u, L)), shapely.get_coordinates(shapely.ops.substring(e, 0, v))]
    way = run(a, b) if ((z - a) % L) <= ((b - a) % L) else run(b, a)[::-1]; return g, way

def ink(pts, wide=.004, taper=(1, 1), swell=.5, line=None, tol=None, d0=None, d1=None):
    """A drawn line: thin at its ends, thickest at `swell` of its length. taper: 1 = comes to a point there, 0 = keeps its width."""
    p = np.asarray(line, float) if line is not None else curve(pts, tol=tol, d0=d0, d1=d1); s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; L = s[-1]
    q = np.array(p); step = max(L / 120, .0012)                                                       # enough points for the width to swell evenly
    q = shapely.get_coordinates(shapely.segmentize(LineString(q), step)); s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))] / L
    u = np.where(s < swell, s / max(swell, 1e-6), (1 - s) / max(1 - swell, 1e-6)); tp = np.where(s < swell, taper[0], taper[1])
    w = wide / 2 * (1 - tp * (1 - np.sin(np.clip(u, 0, 1) * math.pi / 2) ** .8)); w = np.maximum(w, wide * .04)
    t = np.gradient(q, axis=0); t /= np.maximum(np.hypot(*t.T), 1e-12)[:, None]; m = np.stack([-t[:, 1], t[:, 0]], 1); g = Polygon(np.r_[q + m * w[:, None], (q - m * w[:, None])[::-1]])
    return g if g.is_valid else only(shapely.union_all([g.buffer(0), LineString(q).buffer(wide * .2)]))

def contour(area, wide, more=.35, dark=(-.55, -.83), line=None):
    """The drawn line round an area: thicker on the side that lies in shadow (`dark`), thinner towards the light. line: only along this open line, the area on its right."""
    q = np.asarray(line, float) if line is not None else np.asarray(area.exterior.coords)[::(-1 if area.exterior.is_ccw else 1)]; closed = line is None; L = LineString(q).length
    q = shapely.get_coordinates(shapely.segmentize(LineString(q), max(wide * .6, .002))); d = np.diff(q, axis=0); keep = np.r_[True, np.hypot(*d.T) > 1e-9]; q = q[keep]; d = np.diff(q, axis=0); t = d / np.hypot(*d.T)[:, None]
    n = np.stack([-t[:, 1], t[:, 0]], 1); w = 1 + more * (n @ (np.array(dark) / np.hypot(*dark)))                                                   # outward: left of the way when the area lies on the right
    k = max(1, int(round(.02 / max(L / len(w), 1e-9)))); ker = np.hanning(2 * k + 3)[1:-1]; ker /= ker.sum(); pad = np.r_[w[-k - 1:], w, w[:k + 1]] if closed else np.r_[np.full(k + 1, w[0]), w, np.full(k + 1, w[-1])]
    w = np.convolve(pad, ker, "same")[k + 1:-k - 1] * wide / 2; ps = []
    for i in range(len(t)):
        a, b, m = q[i], q[i + 1], n[i]; ps.append(Polygon([a + m * w[i], b + m * w[i], b - m * w[i], a - m * w[i]]))
        if i or closed: ps.append(Point(a).buffer(w[i], 6))
    return only(shapely.union_all(ps, grid_size=1e-7))

def outline(area, wide, more=.35, dark=(-.55, -.83), inside=.45):
    """The drawn line round a whole area, as with a brush held slanting: thick where the outside looks towards `dark`, thin on the other side, round at the corners.
    wide: its middle width; more: how much it swells; inside: which share of the thin width lies within the area."""
    d = np.array(dark, float) / np.hypot(*dark); a, s = wide * (1 - more), 2 * wide * more; g = area.buffer(a * (1 - inside), 32)
    g = shapely.union_all([affinity.translate(g, *(d * s * t)) for t in (0, .25, .5, .75, 1)]); return only(g.difference(area.buffer(-a * inside, 32)))

def pen(line, wide, start=0.0, end=0.0, more=.25, dark=(-.55, -.83), shift=0.0):
    """A drawn line along an open line: it comes out of nothing over the length `start` and runs out over the length `end` (0: it ends full and round).
    It swells by `more` where the line runs across `dark`. shift: moves it to the left of its way, in its own widths."""
    q = np.asarray(line, float); q = shapely.get_coordinates(shapely.segmentize(LineString(q), max(wide * .5, .0015))); keep = np.r_[True, np.hypot(*np.diff(q, axis=0).T) > 1e-9]; q = q[keep]
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; L = s[-1]; t = np.gradient(q, axis=0); t /= np.maximum(np.hypot(*t.T), 1e-12)[:, None]; n = np.stack([-t[:, 1], t[:, 0]], 1); d = np.array(dark, float) / np.hypot(*dark)
    w = 1 + more * (2 * np.abs(n @ d) - 1); k = max(1, int(round(.02 / max(L / len(w), 1e-9)))); ker = np.hanning(2 * k + 3)[1:-1]; ker /= ker.sum(); w = np.convolve(np.r_[np.full(k + 1, w[0]), w, np.full(k + 1, w[-1])], ker, "same")[k + 1:-k - 1]
    up = lambda x: np.sin(np.clip(x, 0, 1) * math.pi / 2) ** .85
    if start: w = w * np.maximum(up(s / start), .05)
    if end: w = w * np.maximum(up((L - s) / end), .05)
    w = w * wide / 2; q = q + n * (shift * wide); ps = [Polygon([q[i] + n[i] * w[i], q[i + 1] + n[i + 1] * w[i + 1], q[i + 1] - n[i + 1] * w[i + 1], q[i] - n[i] * w[i]]) for i in range(len(q) - 1)]
    ps = [p if p.is_valid else p.convex_hull for p in ps] + [Point(p).buffer(r, 16) for p, r in zip(q, w)]
    return only(shapely.union_all(ps, grid_size=1e-7))

def rim(area, wide, inside=0.0):
    """The ink round an area: `wide` outward, `inside` inward. One even width."""
    return only(area.buffer(wide, 24).difference(area.buffer(-inside, 24) if inside else area))

def fill(g, r):
    """Rounds the creases where parts meet; leaves points and corners alone."""
    return only(g.buffer(r, 24).buffer(-r, 24))

def soft(g, r):
    """Rounds everything sharper than r, creases and corners."""
    return only(g.buffer(-r, 24).buffer(2 * r, 24).buffer(-r, 24))

def join(*g): return only(shapely.union_all([x for x in g if x is not None]))
def less(a, *b): return only(a.difference(shapely.union_all(list(b))))
def both(a, b): return only(a.intersection(b))
def move(g, dx=0, dz=0): return affinity.translate(g, dx, dz)
def turn(g, deg, at): return affinity.rotate(g, deg, origin=tuple(at))
def grow(g, k, at=(0, 0)): return affinity.scale(g, k, k, origin=tuple(at))
def rot(p, deg, at=(0, 0)):
    p, at = np.asarray(p, float), V(*at); a = math.radians(deg); q = p - at
    return at + np.stack([q[..., 0] * math.cos(a) - q[..., 1] * math.sin(a), q[..., 0] * math.sin(a) + q[..., 1] * math.cos(a)], -1)

# ---------------------------------------------------------------- tones

def cut(layers, least=4e-6, thin=.0007, tol=.00022, k=1.0, dx=0.0, dz=0.0):
    """layers: [(tone, area), …] from the back to the front, tone None cuts a hole. k, dx, dz: makes them smaller and shifts them first.
    -> {tone: [Polygon, …]}: every spot belongs to the tone that lies on top there; neighbours share their edges point by point."""
    L = [(t, affinity.translate(affinity.scale(g, k, k, origin=(0, 0)), dx, dz)) for t, g in layers if g is not None and not g.is_empty]
    edge = shapely.union_all([g.boundary for _, g in L], grid_size=GRID)
    faces = [f for f in shapely.get_parts(shapely.polygonize(shapely.get_parts(shapely.line_merge(edge)))) if f.area > 0]
    pre = [(t, g, shapely.prepare(g)) for t, g in L]; own = []
    for f in faces:
        p = shapely.point_on_surface(f); own.append(next((t for t, g, _ in reversed(pre) if g.intersects(p)), None))
    # crumbs go to the neighbour they share most of their edge with
    for _ in range(3):
        done = True
        for i, f in enumerate(faces):
            w = 2 * f.area / f.length
            if f.area >= least and w >= thin * (.35 if str(own[i]).endswith("line") else 1): continue
            best, long = own[i], 0.0; free = f.length
            for j, g in enumerate(faces):
                if j == i or not shapely.intersects(shapely.envelope(f), shapely.envelope(g)): continue
                s = shapely.length(shapely.intersection(f.boundary, g.boundary)); free -= s
                if s > long and own[j] != own[i]: best, long = own[j], s
            if own[i] is None or long <= 0: continue
            mine = sum(shapely.length(shapely.intersection(f.boundary, g.boundary)) for j, g in enumerate(faces) if j != i and own[j] == own[i] and shapely.intersects(f, g))
            if mine >= long or free > long: continue
            own[i] = best; done = False
        if done: break
    tones = {t: shapely.coverage_union_all([f for f, o in zip(faces, own) if o == t]) for t in dict.fromkeys(ORDER + [t for t, _ in L]) if t and t in own}
    if tol:                                                                                             # fewer points: every border once, never farther than tol from the true curve
        arcs = shapely.get_parts(shapely.line_merge(shapely.union_all([g.boundary for g in tones.values()], grid_size=GRID))); thin_ = [shapely.simplify(q, tol, preserve_topology=False) for q in arcs]
        thin_ = [n if len(n.coords) > 3 or not q.is_ring else q for q, n in zip(arcs, thin_)]
        f2 = [f for f in shapely.get_parts(shapely.polygonize(shapely.get_parts(shapely.line_merge(shapely.union_all(thin_, grid_size=GRID))))) if f.area > 0]; by = {t: [] for t in tones}
        for g in tones.values(): shapely.prepare(g)
        for f in f2:
            p = shapely.point_on_surface(f); t = next((t for t, g in tones.items() if g.intersects(p)), None)
            if t: by[t].append(f)
        tones = {t: shapely.coverage_union_all(v) for t, v in by.items() if v}
    out = {}
    for t, g in tones.items():
        ps = [p for p in shapely.get_parts(g) if p.area > least / 2]; out[t] = [Polygon(np.round(p.exterior.coords, 5), [np.round(r.coords, 5) for r in p.interiors if Polygon(r).area > least / 4]) for p in ps]
    return out

def far(poses, k, limit=2000):
    """The same poses for people far away (up to some 150 pixels high): no thin strokes, coarser borders."""
    q = [[(t, g) for t, g in L if g is not None and not g.is_empty and not (t == "line" and 2 * g.area / g.length < .0058)] for L in poses]; return fit(q, limit, k, least=3e-5, thin=.003)[0]

def fit(poses, limit=5950, k=None, high=1.0, **more):
    """All poses (lists of layers) -> their tones, as fine as `limit` points allow. k: the same scale for all, so that the highest point of all is at `high`."""
    k = k or high / max(g.bounds[3] for L in poses for _, g in L if g is not None and not g.is_empty); lo, hi = .00015, .0016
    best = [cut(L, k=k, tol=lo, **more) for L in poses]
    if sum(count(t) for t in best) > limit:
        hi = .005; best = [cut(L, k=k, tol=hi, **more) for L in poses]
        for _ in range(8):
            m = math.sqrt(lo * hi); t = [cut(L, k=k, tol=m, **more) for L in poses]
            if sum(count(q) for q in t) > limit: lo = m
            else: hi, best = m, t
        lo = hi
    print(f"  scale {k:.4f}, border error {lo:.5f}"); return best, k

def rings(tones): return {t: [[[[round(float(x), 5), round(float(z), 5)] for x, z in r.coords[:-1]] for r in (p.exterior, *p.interiors)] for p in tones.get(t, [])] for t in ORDER}
def count(tones): return sum(len(r.coords) - 1 for v in tones.values() for p in v for r in (p.exterior, *p.interiors))
def whole(tones): return shapely.union_all([p for v in tones.values() for p in v])

def save(name, about, tones=None, poses=None, bends=(), beat=6, foot=0, **more):
    f = {"about": about, "kind": "flat"}
    if poses: f["poses"] = [{"tones": rings(t)} for t in poses]; f["beat"] = beat
    else: f["tones"] = rings(tones)
    f["bends"] = list(bends); f["rings"] = []; f["foot"] = foot; f.update(more)
    p = os.path.join(HERE, name + ".json"); json.dump(f, open(p, "w"), separators=(",", ":"), ensure_ascii=False)
    n = sum(count(t) for t in (poses or [tones])); print(f"{name}.json: {n} points" + (f" in {len(poses)} poses ({', '.join(str(count(t)) for t in poses)})" if poses else "") + f", {os.path.getsize(p) // 1024} kB"); return p

# ---------------------------------------------------------------- pictures

sys.path.insert(0, os.path.join(HERE, "../../bin"))
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
HARBOUR = {"deep": ["#1f374d", 1], "mid": ["#2f4a68", 1], "light": ["#525b73", 1], "line": ["#13263a", 1]}
TOWERS = {"deep": ["#3f5c6c", 1], "mid": ["#577787", 1], "light": ["#8494a0", 1], "line": ["#2c4452", 1]}

def load(name): return json.load(open(name if os.path.exists(name) else os.path.join(HERE, name + ".json")))

def shapes(f, pose=0, t=0.0):
    from figure import flat_shapes
    return flat_shapes(f, pose, t)

def paint(img, S, col, x, z0, high, ss=3, clear=1.0):
    """Draws the shapes S (tone -> list of ring lists) into img (float RGB): x its middle, z0 the row of its foot, high in pixels."""
    pts = np.concatenate([np.asarray(s[0]) for v in S.values() for s in v if s]); H, W = img.shape[:2]
    a, b = max(0, int(x + pts[:, 0].min() * high) - 2), min(W, int(x + pts[:, 0].max() * high) + 3); c, d = max(0, int(z0 - pts[:, 1].max() * high) - 2), min(H, int(z0 - pts[:, 1].min() * high) + 3)
    if a >= b or c >= d: return img
    for tone in ORDER:
        if not S.get(tone) or tone not in col: continue
        M = np.zeros(((d - c) * ss, (b - a) * ss), np.uint8)
        for s in S[tone]:
            m = np.zeros_like(M); cv2.fillPoly(m, [np.round(np.stack([(np.asarray(r)[:, 0] * high + x - a) * ss, (z0 - np.asarray(r)[:, 1] * high - c) * ss], 1) * 16 - 8).astype(np.int32) for r in s], 255, cv2.LINE_8, 4); M |= m
        v = cv2.resize(M, (b - a, d - c), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255 * col[tone][1] * clear
        img[c:d, a:b] += (rgb(col[tone][0]) - img[c:d, a:b]) * v
    return img

def write(path, img): cv2.imwrite(path, cv2.cvtColor(np.clip(img, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR)); print(path, img.shape[1], "x", img.shape[0])
def page(w, h, c): return np.full((h, w, 3), rgb(c), np.float32)
def part(p, x0, x1, y0, y1, k=1.0):
    """A part of the reference picture (shares), k times as large, as float RGB."""
    i = cv2.cvtColor(cv2.imread(LOC + p + ".png"), cv2.COLOR_BGR2RGB); H, W = i.shape[:2]; c = i[round(y0 * H):round(y1 * H), round(x0 * W):round(x1 * W)]
    return cv2.resize(c, None, fx=k, fy=k, interpolation=cv2.INTER_LANCZOS4 if k > 1 else cv2.INTER_AREA).astype(np.float32)

def strip(name, out, high=420, col=HARBOUR, on="#4a86ad", step=None, gap=.62, rows=1):
    """All poses side by side on one ground."""
    f = load(name); n = len(f["poses"]); per = math.ceil(n / rows); w = round(gap * high); img = page(w * per + 40, round(high * 1.12) * rows, on)
    for i in range(n):
        r = i // per; g = round(high * 1.12) * (r + 1) - round(high * .06); img[g:g + 3, :] = rgb("#1d3347"); paint(img, shapes(f, i), col, 20 + w * (i % per + .5), g, high)
        cv2.putText(img, str(i), (round(24 + w * (i % per)), g - round(high * 1.0)), cv2.FONT_HERSHEY_SIMPLEX, .6, (235, 240, 245), 1, cv2.LINE_AA)
    write(out, img)

def beside(ims, out, gap=10, on="#0c1118"):
    h = max(i.shape[0] for i in ims); r = []
    for i in ims:
        p = page(i.shape[1], h, on); p[:i.shape[0]] = i; r += [p, page(gap, h, on)]
    write(out, np.hstack(r[:-1]))
