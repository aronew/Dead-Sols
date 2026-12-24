"""draw.py: small helpers to draw a figure by hand as smooth curves over a picture.

A path is a text of points "x,y" in pixels of the picture (0,0 = its upper left corner, a pixel is 1 wide).
Behind a point:  *  a corner (else the curve runs through smoothly),  |  a corner, and the piece up to the next point is hidden
(a straight line, not fitted to the picture).
A stroke is a text of points "x,y,w": w = its width there.
"""
import re, numpy as np, cv2
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.ndimage import map_coordinates, gaussian_filter
from shapely.geometry import Polygon, LineString
from shapely import make_valid

ALPHA = .6      # how the curve's clock runs: 0.5 centripetal, 1 along its length

def parse(text):
    P, c, h, w = [], [], [], []
    for t in text.split():
        m = re.fullmatch(r"(-?[\d.]+),(-?[\d.]+)(?:,([\d.]+))?([*|]*)", t)
        if not m: raise ValueError("cannot read point " + t)
        P.append((float(m[1]), float(m[2]))); w.append(float(m[3]) if m[3] else np.nan)
        c.append(m[4] != ""); h.append("|" in m[4])
    return np.array(P), np.array(c), np.array(h), np.array(w)

def clock(P):
    d = np.hypot(*np.diff(P, axis=0).T) ** ALPHA
    return np.concatenate([[0], np.cumsum(np.maximum(d, 1e-6))])

class Piece:
    """a run between two corners: its points (numbers in the path) and its curve"""
    def __init__(s, idx, hidden=False, round=False): s.idx, s.hidden, s.round = idx, hidden, round

def pieces(P, corner, hidden, closed):
    n = len(P)
    if not closed: 
        ks = [0] + [i for i in range(1, n - 1) if corner[i]] + [n - 1]
        return [Piece(list(range(a, b + 1)), hidden[a]) for a, b in zip(ks[:-1], ks[1:])]
    ks = [i for i in range(n) if corner[i]]
    if not ks: return [Piece(list(range(n)) + [0], False, True)]
    out = []
    for a, b in zip(ks, ks[1:] + [ks[0] + n]): out.append(Piece([i % n for i in range(a, b + 1)], hidden[a]))
    return out

def spline(Q, round=False):
    t = clock(Q)
    if len(Q) == 2: return t, (lambda u, nu=0: (Q[0] + (Q[1] - Q[0]) * np.asarray(u)[:, None] / t[-1]) if nu == 0 else np.repeat(((Q[1] - Q[0]) / t[-1])[None], len(u), 0))
    cs = CubicSpline(t, Q, bc_type="periodic" if round else ("not-a-knot" if len(Q) > 3 else "natural"))
    return t, cs

def basis(Q, round, u):
    """how much each point of the piece moves the curve at u"""
    t = clock(Q); n = len(Q)
    if n == 2: a = u / t[-1]; return np.stack([1 - a, a], 1)
    if round:
        E = np.eye(n)[:, :-1]; E[-1] = E[0]; B = CubicSpline(t, E, bc_type="periodic")(u); return np.concatenate([B, np.zeros((len(u), 1))], 1)
    return CubicSpline(t, np.eye(n), bc_type="not-a-knot" if n > 3 else "natural")(u)

def sample(Q, round=False, step=.25):
    t, cs = spline(Q, round); m = max(8, int(np.hypot(*np.diff(Q, axis=0).T).sum() / step)); u = np.linspace(0, t[-1], m + 1)
    return u, np.asarray(cs(u)), np.asarray(cs(u, 1))

def thin(P, tol=.03, far=14.):
    """fewer points: none may lie farther than tol from the curve, none farther apart than far"""
    keep = np.zeros(len(P), bool); keep[[0, -1]] = True; todo = [(0, len(P) - 1)]
    while todo:
        a, b = todo.pop()
        if b - a < 2: continue
        d = P[b] - P[a]; L = np.hypot(*d); q = P[a + 1:b] - P[a]
        e = np.abs(q[:, 0] * d[1] - q[:, 1] * d[0]) / L if L > 1e-9 else np.hypot(*q.T)
        k = int(e.argmax())
        if e[k] > tol or L > far:
            k = a + 1 + (k if e[k] > tol else (b - a) // 2 - 1); keep[k] = True; todo += [(a, k), (k, b)]
    return P[keep]

class Path:
    def __init__(s, text, closed=True, fit=1.2, stiff=0.):
        s.P, s.corner, s.hidden, s.w = parse(text); s.closed = closed; s.fit = fit; s.moved = np.zeros(len(s.P)); s.stiff = stiff
    def pieces(s): return pieces(s.P, s.corner, s.hidden, s.closed)
    def dense(s, step=.25):
        out = []
        for p in s.pieces():
            Q = s.P[p.idx]; q = Q if p.hidden else sample(Q, p.round, step)[1]
            out.append(q[:-1])
        if not s.closed: out.append(s.P[-1:])
        return np.concatenate(out)
    def ring(s, tol=.03, far=14.):
        out = []
        for p in s.pieces():
            Q = s.P[p.idx]; q = Q if p.hidden else thin(sample(Q, p.round)[1], tol, far)
            out.append(q[:-1])
        if not s.closed: out.append(s.P[-1:])
        return np.concatenate(out)
    def polygon(s, **k):
        g = Polygon(s.ring(**k)); return g if g.is_valid else make_valid(g)

    # ---- pulled onto the edge in the picture ----
    def refine(s, img, kind="edge", reach=None, rounds=3, weak=6.):
        """img: one channel. kind: edge (between light and dark), dark (the middle of a dark line), bright"""
        reach = reach or s.fit
        if not reach: return s
        P0 = s.P.copy(); n = len(P0)
        for r in range(rounds):
            R = reach * (1, .75, .6)[min(r, 2)]; A, b = [], []
            for p in s.pieces():
                if p.hidden: continue
                Q = s.P[p.idx]; u, C, D = sample(Q, p.round, .5); L = np.hypot(*D.T); N = np.stack([-D[:, 1], D[:, 0]], 1) / np.maximum(L, 1e-9)[:, None]
                o = np.arange(-R - .6, R + .61, .1); X = C[:, None] + N[:, None] * o[None, :, None]
                V = map_coordinates(img, [X[..., 1] - .5, X[..., 0] - .5], order=1, mode="nearest"); V = gaussian_filter(V, (1.2, 3.))
                if kind == "edge": g = np.abs(np.gradient(V, .1, axis=1))
                else: g = np.gradient(np.gradient(V, .1, axis=1), .1, axis=1) * (1 if kind == "dark" else -1) * .6
                g = g * np.exp(-(o / (R * .9)) ** 2 / 2); g[:, np.abs(o) > R] = 0; k = g.argmax(1); peak = g[np.arange(len(k)), k]
                w = np.clip((peak - weak) / 30, 0, 1); off = o[k]
                s0 = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(C, axis=0).T))]); 
                if not p.round: near = np.minimum(s0, s0[-1] - s0); w = w * np.clip(near / 1.5, 0, 1)      # near a corner the other side disturbs
                B = basis(Q, p.round, u); M = np.zeros((len(u), 2 * n))
                for j, i in enumerate(p.idx): M[:, 2 * i] += B[:, j] * N[:, 0]; M[:, 2 * i + 1] += B[:, j] * N[:, 1]
                A.append((M, off, w))
            if not A: return s
            M = np.concatenate([a[0] for a in A]); off = np.concatenate([a[1] for a in A]); w = np.concatenate([a[2] for a in A]); x = np.zeros(2 * n); h = np.ones(len(w))
            mu = .6 + s.stiff
            for _ in range(5):
                W = (w * h)[:, None]; H = M.T @ (M * W) + mu * np.eye(2 * n); x = np.linalg.solve(H, (M * W).T @ off); e = np.abs(M @ x - off); h = 1 / np.maximum(1, e / .25)
            d = x.reshape(-1, 2); s.P = s.P + d
        s.moved = np.hypot(*(s.P - P0).T)
        return s

class Stroke(Path):
    """a line that swells and tapers"""
    def __init__(s, text, fit=.8, stiff=0.): super().__init__(text, False, fit, stiff)
    def polygon(s, tol=.03, far=14., grow=1.):
        C, W = [], []
        for p in s.pieces():
            Q = s.P[p.idx]; u, q, _ = sample(Q, False, .25); t = clock(Q); w = PchipInterpolator(t, s.w[p.idx])(u) if len(t) > 2 else np.interp(u, t, s.w[p.idx])
            C.append(q if not C else q[1:]); W.append(w if len(C) == 1 else w[1:])
        C = np.concatenate(C); W = np.concatenate(W) * grow; D = np.gradient(C, axis=0); N = np.stack([-D[:, 1], D[:, 0]], 1) / np.maximum(np.hypot(*D.T), 1e-9)[:, None]
        a, b = C + N * W[:, None] / 2, C - N * W[:, None] / 2; a, b = thin(a, tol, far), thin(b, tol, far)
        r = np.concatenate([a, b[::-1]]); k = np.concatenate([[True], np.hypot(*np.diff(r, axis=0).T) > 1e-6]); g = Polygon(r[k])
        if not g.is_valid:
            g = make_valid(g); g = max((q for q in getattr(g, "geoms", [g]) if q.geom_type in ("Polygon", "MultiPolygon")), key=lambda q: q.area)
        return g
