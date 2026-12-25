"""make.py: takes the curves of shapes.py, pulls them onto the picture's edges, cuts them from each other and gives the four tones.
python3 make.py            writes woman.json
Other scripts import it: layers(), tones(), draw()."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"): os.environ.setdefault(_v, "1")
import json, sys, pickle, hashlib, cv2, numpy as np, shapely
from shapely.geometry import Polygon, MultiPolygon, Point, LineString
from shapely.ops import polygonize
from shapely import make_valid
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import draw, shapes
PIC = "/tmp/claude-0/s/214224207069/scratchpad/loc/harbour.png"
TOP, FOOT, MIDDLE = 19.2, 697.5, 1192.7          # the figure in the picture: z 1, z 0, x 0 (pixels)
HIGH = FOOT - TOP
# which tone each kind of shape gets
TONE = {"hair": "deep", "dark": "deep", "ink": "deep", "half2": "mid", "half": "mid", "shade": "mid", "soft": "mid", "main": "light", "skin": "light", "rim": "light", "glow": "line"}
GRID = 1e-3
TOL = .08                                        # how far a corner's line may lie from the true curve (pixels of the picture)

def channels():
    im = cv2.imread(PIC).astype(np.float32); raw = .55 * im[..., 2] + .45 * im[..., 1]
    out = raw.copy()
    for size in (5, 7):
        for K in (np.ones((1, size), np.uint8), np.ones((size, 1), np.uint8)):
            o = cv2.morphologyEx(out, cv2.MORPH_OPEN, K); t = out - o; m = ((t > 3) & (t < 60)).astype(np.float32); m = cv2.GaussianBlur(cv2.dilate(m, np.ones((3, 3))), (0, 0), .7); out = out * (1 - m) + o * m
    return {"raw": raw, "cape": cv2.GaussianBlur(out, (0, 0), .6)}

def refined():
    """fits every curve once and keeps the result (work/fit.pkl) until the curve or draw.py changes"""
    code = open(os.path.join(HERE, "draw.py"), "rb").read(); f = os.path.join(HERE, "work", "fit.pkl"); old = pickle.load(open(f, "rb")) if os.path.exists(f) else {}; new = {}; ch = None
    if not isinstance(old, dict): old = {}
    for e in shapes.ALL:
        p = e["path"]
        if p is None: continue
        key = hashlib.md5(code + repr((p.P.tolist(), p.corner.tolist(), p.hidden.tolist(), p.w.tolist(), p.fit, p.stiff, p.closed, e["pic"], e["kind"])).encode()).hexdigest()
        if getattr(p, "done", None): continue
        if key in old: p.P, p.moved = old[key]
        elif p.fit: ch = ch or channels(); p.refine(ch[e["pic"]], e["kind"])
        new[key] = (p.P, p.moved); p.done = True
    if new and set(new) != set(old): pickle.dump(new, open(f, "wb"))

def polys_only(g):
    if g.is_empty: return g
    return shapely.union_all([q for q in getattr(g, "geoms", [g]) if q.geom_type in ("Polygon", "MultiPolygon")])

def run_along(e):
    """the narrow shape of an edge(): its outer side lies beyond the contour and is cut off by it"""
    C = shapes.BY[e["base"]]["path"].dense(.25); R = e["run"]; k = [int(np.hypot(*(C - r[:2]).T).argmin()) for r in R]; n = len(C); step = 1 if sum(((b - a + n // 2) % n) - n // 2 for a, b in zip(k, k[1:])) > 0 else -1; t = [0]
    for a, b in zip(k, k[1:]): t.append(t[-1] + (b - a) * step % n)
    i = np.arange(t[0], t[-1] + 1); P = C[(k[0] + step * i) % n]; w = PchipInterpolator(t, R[:, 2])(i)
    if len(P) > 9: P = np.stack([gaussian_filter1d(P[:, j], 2, mode="nearest") for j in (0, 1)], 1)
    D = np.gradient(P, axis=0); N = np.stack([-D[:, 1], D[:, 0]], 1) / np.maximum(np.hypot(*D.T), 1e-9)[:, None]; area = .5 * np.sum(C[:, 0] * np.roll(C[:, 1], -1) - np.roll(C[:, 0], -1) * C[:, 1]); N *= np.sign(area) * step
    a, b = draw.thin(P + N * w[:, None], TOL), draw.thin(P - N * np.minimum(w, .8)[:, None], TOL); g = Polygon(np.concatenate([a, b[::-1]])); return g if g.is_valid else make_valid(g)

def layers():
    refined(); P = {}; out = []
    for e in shapes.ALL:
        g = e["path"].polygon(tol=TOL) if e["path"] else run_along(e)
        if e["clip"]: g = g.intersection(shapely.union_all([P[c] for c in e["clip"]]))
        g = polys_only(shapely.set_precision(polys_only(g), GRID)); P[e["name"]] = g; out.append((e["name"], e["what"], g))
    return out

def tones(L=None, tone=TONE, crumbs=1.5, thin=.22):
    L = L or layers(); lines = shapely.union_all([g.boundary for _, _, g in L], grid_size=GRID); faces = [f for f in polygonize(lines) if f.area > 1e-7]
    tree = shapely.STRtree([g for _, _, g in L]); lab = []
    for f in faces:
        p = f.representative_point(); hit = tree.query(p, predicate="within"); lab.append(tone[L[max(hit)][1]] if len(hit) else None)
    keep = [(f, t) for f, t in zip(faces, lab) if t]; faces = [f for f, _ in keep]; lab = [t for _, t in keep]
    for _ in range(4):                                                     # crumbs and slivers go to the neighbour they touch most
        groups = {t: shapely.union_all([f for f, l in zip(faces, lab) if l == t]) for t in set(lab)}; parts = [(q, t) for t, g in groups.items() for q in getattr(g, "geoms", [g])]
        small = [i for i, (q, t) in enumerate(parts) if q.area < crumbs or 2 * q.area / q.length < thin]
        if not small: break
        T = shapely.STRtree([q for q, _ in parts]); new = [t for _, t in parts]; done = 0
        for i in sorted(small, key=lambda i: parts[i][0].area):
            q, t = parts[i]; best = {}
            for j in T.query(q.buffer(.01)):
                if j != i and j not in small: s = q.boundary.intersection(parts[j][0].buffer(.002)).length; best[parts[j][1]] = best.get(parts[j][1], 0) + s
            if best and max(best.values()) > .05: new[i] = max(best, key=best.get); done += 1
            else: new[i] = None if q.area < crumbs else t
        faces = [q for (q, _), t in zip(parts, new) if t]; lab = [t for t in new if t]
        if not done: break
    G = {t: polys_only(shapely.union_all([f for f, l in zip(faces, lab) if l == t], grid_size=GRID)) for t in ("deep", "mid", "light", "line") if t in lab}
    return share(G)

def share(G):
    """every corner that lies on a neighbour's edge becomes a corner of the neighbour too: so nothing opens when the figure bends"""
    pts = np.unique(np.round(np.concatenate([shapely.get_coordinates(g) for g in G.values()]), 6), axis=0); tree = shapely.STRtree(shapely.points(pts)); out = {}
    def ring(r):
        c = np.round(np.asarray(r.coords)[:-1], 6); res = []
        for a, b in zip(c, np.roll(c, -1, 0)):
            res.append(a); s = LineString([a, b]); near = pts[tree.query(s, predicate="dwithin", distance=GRID * 1.6)]
            if len(near) > 2:
                d = b - a; L = d @ d; t = (near - a) @ d / L; ok = (t > 1e-6) & (t < 1 - 1e-6); res += [p for _, p in sorted(zip(t[ok], near[ok].tolist()))]
        return np.array(res)
    for t, g in G.items(): out[t] = [[ring(q.exterior)] + [ring(h) for h in q.interiors] for q in getattr(g, "geoms", [g])]
    return out

def to_figure(T):
    f = lambda r: [[round((x - MIDDLE) / HIGH, 5), round((FOOT - y) / HIGH, 5)] for x, y in r]
    def clean(r):
        q = f(r); q = [p for i, p in enumerate(q) if p != q[i - 1]]; return q
    return {t: [[clean(r) for r in s] for s in T[t]] for t in ("deep", "mid", "light", "line") if t in T}

def count(T): return sum(len(r) for v in T.values() for s in v for r in s)

# ------------------------------------------------------------------ pictures for looking
FLAT = {"deep": "#8c5a63", "mid": "#dc7468", "light": "#fa9172", "line": "#ffc49a"}
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
def draw_tones(T, box, s, colours=None, on=None, ss=4):
    """T: rings in pixels of the picture. box: x0, y0, x1, y1. s: pixels per picture pixel. colours: tone -> (#, alpha). Every spot gets one tone, as in the game"""
    x0, y0, x1, y1 = box; W, H = round((x1 - x0) * s), round((y1 - y0) * s); C = colours or {k: (v, 1) for k, v in FLAT.items()}
    img = np.full((H, W, 3), rgb("#2b3a55"), np.float32) if on is None else on.astype(np.float32).copy()
    to = lambda p: np.round(np.stack([(p[:, 0] - x0) * s * ss - .5, (p[:, 1] - y0) * s * ss - .5], 1) * 64).astype(np.int32)
    lab = np.zeros((H * ss, W * ss), np.uint8); names = ["deep", "mid", "light", "line"]
    for i, t in enumerate(names):
        for sh in T.get(t, []):
            M = np.zeros_like(lab); cv2.fillPoly(M, [to(np.asarray(r, float)) for r in sh], 1, cv2.LINE_8, 6); lab[M > 0] = i + 1
    for i, t in enumerate(names):
        v = cv2.resize((lab == i + 1).astype(np.float32), (W, H), interpolation=cv2.INTER_AREA)[..., None] * C[t][1]
        img = img if i else img; add = v * rgb(C[t][0]); cover = v if not i else cover + v; tot = add if not i else tot + add
    return np.clip(img * (1 - cover) + tot, 0, 255).astype(np.uint8)

if __name__ == "__main__":
    L = layers(); T = tones(L); n = count(T); print("points", n, {k: len(v) for k, v in T.items()})
    pickle.dump(T, open(os.path.join(HERE, "work", "tones.pkl"), "wb"))
