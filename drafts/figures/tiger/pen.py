"""pen.py: the drawing kit for the tiger. Everything is in pixels of the reference picture (oldtown.png), y down;
the middle of the first pixel is at 0.5, 0.5.

A curve is written as text: "x,y x,y *x,y ...". A star marks a corner, all other points are run through smoothly.
  Curve(text, closed)          a spline through the points (C2 between corners)
  .fit(sign)                   moves the control points (few, so it stays smooth) onto the edge in the picture;
                               sign +1: brighter on the left hand of the way, -1: darker, 0: either
  .line(step)                  the curve as an array of points
  stroke(curve, widths)        a thin drawn line that swells and tapers, as a polygon
  rim(curve, widths, side)     the same, but one edge lies exactly on the curve
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ.setdefault(_k, "1")
import json, hashlib, atexit
import numpy as np, cv2, shapely
cv2.setNumThreads(1)
from scipy.interpolate import CubicSpline
from scipy.ndimage import map_coordinates, gaussian_filter
from shapely.geometry import Polygon, MultiPolygon, LineString, Point

PIC = '/tmp/claude-0/s/214224207069/scratchpad/loc/oldtown.png'
IMG = cv2.imread(PIC)
G = gaussian_filter(IMG[:, :, 1].astype(np.float64) * .8 + IMG[:, :, 0] * .1 + IMG[:, :, 2] * .1, .55)
gy, gx = np.gradient(G)


_KF = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'work', 'fits.json')      # fits are kept: the same curve is fitted once
KEPT = json.load(open(_KF)) if os.path.exists(_KF) else {}
atexit.register(lambda: json.dump(KEPT, open(_KF, 'w')))


def parse(text):
    """a star: corner; an exclamation mark: fixed, the fine-fit leaves it where it is"""
    pts, cor, fix = [], [], []
    for w in text.replace('\n', ' ').split():
        q = w.lstrip('*!'); m = w[:len(w) - len(q)]
        x, y = q.split(',')
        pts.append((float(x), float(y))); cor.append('*' in m); fix.append('!' in m)
    return np.array(pts), np.array(cor), np.array(fix)


class Curve:
    def __init__(self, text, closed=False, alpha=.85):
        self.P, self.C, self.F = parse(text)
        self.closed, self.alpha = closed, alpha
        n = len(self.P)
        self.runs = []                                          # lists of control point numbers
        if closed:
            cs = [i for i in range(n) if self.C[i]]
            if not cs: self.runs = [('loop', list(range(n)) + [0])]
            else:
                for a, b in zip(cs, cs[1:] + [cs[0] + n]): self.runs.append(('open', [i % n for i in range(a, b + 1)]))
        else:
            cs = [0] + [i for i in range(1, n - 1) if self.C[i]] + [n - 1]
            for a, b in zip(cs, cs[1:]): self.runs.append(('open', list(range(a, b + 1))))

    def basis(self, step=1.0):
        """matrix from control points to samples, run by run"""
        n = len(self.P); rows = []
        for kind, ix in self.runs:
            Q = self.P[ix]; d = np.maximum(np.hypot(*np.diff(Q, axis=0).T), 1e-6); t = np.r_[0, np.cumsum(d ** self.alpha)]
            L = d.sum(); m = max(2, int(np.ceil(L / step)) + 1)
            # samples spread evenly over the length: a first pass along the chord
            u = np.interp(np.linspace(0, L, m), np.r_[0, np.cumsum(d)], t)
            k = len(ix)
            if kind == 'loop':
                E = np.eye(k); E[-1] = 0; E[-1, 0] = 1
                B = CubicSpline(t, E, bc_type='periodic')(u)
            elif k == 2:
                s = u / t[-1]; B = np.stack([1 - s, s], 1)
            else:
                B = CubicSpline(t, np.eye(k), bc_type='not-a-knot' if k > 3 else 'natural')(u) if k != 3 else self._three(t, u)
            M = np.zeros((m, n))
            for j, i in enumerate(ix): M[:, i] += B[:, j]
            rows.append(M[:-1] if (self.closed or (kind, ix) != self.runs[-1]) else M)
        return rows

    @staticmethod
    def _three(t, u):                                           # three points: a parabola
        a, b, c = t
        return np.stack([(u - b) * (u - c) / ((a - b) * (a - c)), (u - a) * (u - c) / ((b - a) * (b - c)), (u - a) * (u - b) / ((c - a) * (c - b))], 1)

    def line(self, step=.35):
        return np.concatenate([M @ self.P for M in self.basis(step)])

    def poly(self, step=.35):
        p = Polygon(self.line(step))
        return p if p.is_valid else p.buffer(0)

    def fit(self, sign=1, reach=2.6, rounds=5, hold=.02, stiff=.25, ends=True, show=False):
        """sign: +1 the left-hand side of the way is brighter (for a ring that runs clockwise on the screen that is the outside)"""
        n = len(self.P); P0 = self.P.copy()
        key = hashlib.md5(repr((np.round(P0, 3).tolist(), self.C.tolist(), self.F.tolist(), self.closed, self.alpha, sign, reach, rounds, hold, stiff, ends)).encode()).hexdigest()
        if key in KEPT:
            self.P = np.array(KEPT[key]); self.moved = np.hypot(*(self.P - P0).T); return self
        for r in range(rounds):
            R = reach * (1 - .5 * r / max(1, rounds - 1)); A, b, w = [], [], []
            for M in self.basis(.8):
                X = M @ self.P; u = M.any(0)
                if len(X) < 3 or self.F[u].all(): continue
                free = 1 - np.abs(M[:, self.F]).sum(1)          # next to a fixed point the edge counts less
                T = np.gradient(X, axis=0); T /= np.hypot(*T.T)[:, None] + 1e-9
                N = np.stack([T[:, 1], -T[:, 0]], 1)            # left hand on the screen (y down)
                o = np.arange(-R, R + .01, .2)
                q = X[:, None] + N[:, None] * o[None, :, None]
                v = map_coordinates(gx, [q[..., 1] - .5, q[..., 0] - .5], order=1, mode='nearest') * N[:, None, 0] + map_coordinates(gy, [q[..., 1] - .5, q[..., 0] - .5], order=1, mode='nearest') * N[:, None, 1]
                s = np.abs(v) if sign == 0 else np.clip(v * sign, 0, None)
                s = s * np.exp(-.5 * (o / (R * .6)) ** 2)
                j = np.clip(s.argmax(1), 1, len(o) - 2); i = np.arange(len(X))
                y0, y1, y2 = s[i, j - 1], s[i, j], s[i, j + 1]; den = y0 - 2 * y1 + y2
                off = o[j] + np.where(np.abs(den) > 1e-9, .5 * (y0 - y2) / np.where(np.abs(den) > 1e-9, den, 1), 0) * .2
                ww = np.clip((y1 - 1.5) / 10, 0, 1) * np.clip(free * 1.5, 0, 1)
                L = len(X); e = min(3, L // 6)                  # near a corner the edge is not to be trusted
                if e: ww[:e] *= .25; ww[-e:] *= .25
                A.append(np.concatenate([M * N[:, :1], M * N[:, 1:]], 1)); b.append(off); w.append(ww)
            if not A: break                                     # nothing to move
            A, b, w = np.concatenate(A), np.concatenate(b), np.concatenate(w)
            h = np.where(np.r_[self.F, self.F], 1e4, hold); h = np.sqrt(h * max(w.sum() / n, 1))
            reg = [np.eye(2 * n) * h[:, None]]; rb = [np.concatenate([(P0 - self.P)[:, 0], (P0 - self.P)[:, 1]]) * h]
            D = []                                              # neighbours move alike
            for kind, ix in self.runs:
                for a, c in zip(ix, ix[1:]):
                    for k in (0, n):
                        row = np.zeros(2 * n); row[a + k] += 1; row[c + k] -= 1; D.append(row)
            D = np.array(D) * np.sqrt(stiff * max(w.sum() / n, 1)); reg.append(D); rb.append(np.zeros(len(D)))
            x = np.zeros(2 * n); rw = np.ones(len(b)); R0 = np.concatenate(reg); H = R0.T @ R0; h0 = R0.T @ np.concatenate(rb)
            for _ in range(5):
                Aw = A * (w * rw)[:, None]
                x = np.linalg.solve(Aw.T @ A + H, Aw.T @ b + h0)
                rw = 1 / (1 + ((A @ x - b) / .5) ** 2)
            d = np.stack([x[:n], x[n:]], 1); m = np.hypot(*d.T); d *= np.minimum(1, 1.6 / np.maximum(m, 1e-9))[:, None]
            if not ends and not self.closed: d[0] = d[-1] = 0
            self.P = self.P + d
        self.moved = np.hypot(*(self.P - P0).T); KEPT[key] = np.round(self.P, 4).tolist()
        return self

    def turn(self):
        """+1: the ring runs clockwise on the screen (its outside is at the left hand)"""
        x, y = self.line(2).T
        return 1 if (x * np.roll(y, -1) - np.roll(x, -1) * y).sum() > 0 else -1

    def snap(self, inside=1, **k):
        """a ring whose inside is brighter (1) or darker (-1) than what is round it"""
        return self.fit(-inside * self.turn(), **k)

    def cut(self, a, b):
        """the piece from share a to share b of the length, as points"""
        L = self.line(.35); s = np.r_[0, np.cumsum(np.hypot(*np.diff(L, axis=0).T))]; s /= s[-1]
        k = (s >= a) & (s <= b); return L[k]


def widths(w, m):
    """w: a number, or a list of (share, width): smooth swelling between them"""
    if np.isscalar(w): return np.full(m, float(w))
    s = np.linspace(0, 1, m); k = np.array([a for a, _ in w], float); v = np.array([b for _, b in w], float)
    if len(k) == 2: t = (s - k[0]) / (k[1] - k[0]); return v[0] + (v[1] - v[0]) * np.clip(t, 0, 1)
    from scipy.interpolate import PchipInterpolator
    return PchipInterpolator(k, v)(np.clip(s, k[0], k[-1]))


def _even(L, step):
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(L, axis=0).T))]; k = np.r_[True, np.diff(s) > 1e-9]; L, s = L[k], s[k]
    m = max(3, int(np.ceil(s[-1] / step)) + 1); u = np.linspace(0, s[-1], m)
    return np.stack([np.interp(u, s, L[:, 0]), np.interp(u, s, L[:, 1])], 1)


def band(L, a, b, step=.5):
    """the area between two offsets of a way: a and b are offsets to its left hand (screen), each a widths() list"""
    L = _even(np.asarray(L, float), step); m = len(L)
    T = np.gradient(L, axis=0)
    T = T / (np.hypot(*T.T)[:, None] + 1e-9); N = np.stack([T[:, 1], -T[:, 0]], 1)
    A, B = L + N * widths(a, m)[:, None], L + N * widths(b, m)[:, None]
    qs = []
    for i in range(m - 1):
        q = Polygon([A[i], A[i + 1], B[i + 1], B[i]])
        if q.area < 1e-9: continue
        qs.append(q if q.is_valid else q.convex_hull)
    whole = Polygon(np.concatenate([A, B[::-1]]))
    if whole.is_valid: return whole
    return shapely.union_all(qs, grid_size=1e-6).buffer(.002).buffer(-.002)


def stroke(c, w, step=.5):
    L = c if isinstance(c, np.ndarray) else (c if isinstance(c, Curve) else Curve(c)).line(.3)
    if np.isscalar(w): h = w / 2; return band(L, h, -h, step)
    h = [(s, v / 2) for s, v in w]; return band(L, h, [(s, -v) for s, v in h], step)


def rim(c, w, side=-1, step=.5):
    """one edge on the curve, the other w away; side +1: to the left hand of the way, -1: to the right hand"""
    L = c if isinstance(c, np.ndarray) else (c if isinstance(c, Curve) else Curve(c)).line(.3)
    if np.isscalar(w): return band(L, 0., side * w, step)
    return band(L, 0., [(s, side * v) for s, v in w], step)
