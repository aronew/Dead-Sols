"""thin.py: few points on a curve, so that it still looks round.
Between corners the points stand close where it bends and far apart where it is straight; each one is moved a hair
to the outside, so that the straight pieces swing evenly round the true curve (half the error for the same number)."""
import numpy as np
from shapely.geometry import LineString
from scipy.ndimage import gaussian_filter1d

def _res(c, step):
    d = np.hypot(*np.diff(c, axis=0).T); k = np.r_[True, d > 1e-7]; c = c[k]; s = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]
    m = max(4, int(np.ceil(s[-1] / step)) + 1); u = np.linspace(0, s[-1], m)
    return np.stack([np.interp(u, s, c[:, 0]), np.interp(u, s, c[:, 1])], 1), s[-1]

def corners(c, arm=.9, deg=30):
    """numbers of the points at which the line really turns a corner"""
    c = np.array(LineString(c).simplify(.03, preserve_topology=False).coords); s = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]
    out = []
    at = lambda u: np.array([np.interp(u, s, c[:, 0]), np.interp(u, s, c[:, 1])])
    for i in range(1, len(c) - 1):
        a = c[i] - at(max(0, s[i] - arm)); b = at(min(s[-1], s[i] + arm)) - c[i]
        g = np.degrees(np.arccos(np.clip(a @ b / (np.hypot(*a) * np.hypot(*b) + 1e-12), -1, 1)))
        if g > deg: out.append((s[i], g))
    keep = []                                                   # of several close together the sharpest
    for u, g in out:
        if keep and u - keep[-1][0] < arm * .8:
            if g > keep[-1][1]: keep[-1] = (u, g)
        else: keep.append((u, g))
    return [at(u) for u, _ in keep], [u for u, _ in keep], s[-1]

def smooth_piece(c, tol, wide=60):
    Q, L = _res(c, .25)
    if L < .5 or len(Q) < 5: return np.array([c[0], c[-1]])
    sg = min(2.4, len(Q) / 8)
    def soft(v):                                                # ends stay where they are
        n = min(len(v) - 1, int(4 * sg) + 1); a = 2 * v[0] - v[n:0:-1]; b = 2 * v[-1] - v[-2:-n - 2:-1]
        return gaussian_filter1d(np.concatenate([a, v, b]), sg, axis=0)[n:n + len(v)]
    S = soft(Q); S[0], S[-1] = Q[0], Q[-1]
    d1 = np.gradient(S, axis=0); ds = np.hypot(*d1.T) + 1e-12; d2 = np.gradient(d1, axis=0)
    k = (d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]) / ds ** 3; k = gaussian_filter1d(k, 3, mode='nearest')
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(S, axis=0).T))]
    rho = np.maximum(np.sqrt(np.abs(k) / (16 * tol)), 1 / wide); I = np.r_[0, np.cumsum((rho[1:] + rho[:-1]) / 2 * np.diff(s))]
    N = np.stack([d1[:, 1], -d1[:, 0]], 1) / ds[:, None]        # left hand on the screen
    n = max(1, int(np.ceil(I[-1] - .25)))
    for _ in range(6):
        u = np.interp(np.linspace(0, I[-1], n + 1), I, s)
        P = np.stack([np.interp(u, s, S[:, 0]), np.interp(u, s, S[:, 1])], 1)
        if n > 1:
            h = np.diff(u); hm = ((h[1:] ** 2 + h[:-1] ** 2) / 2); kk = np.interp(u[1:-1], s, k)
            nn = np.stack([np.interp(u[1:-1], s, N[:, 0]), np.interp(u[1:-1], s, N[:, 1])], 1)
            P[1:-1] += nn * (kk * hm / 16)[:, None]
        l = LineString(P); e = max(l.distance(p) for p in _pts(Q[::2]))
        if e <= tol * 1.7: break
        n += 1
    return P

def _pts(Q):
    from shapely import points
    return points(Q)

def thin(c, tol):
    c = np.asarray(c, float); closed = np.hypot(*(c[0] - c[-1])) < 1e-9
    at, us, L = corners(np.concatenate([c, c[1:3]]) if closed else c)
    if closed:
        if at: j = int(np.hypot(*(c - at[0]).T).argmin())
        else: j = int(np.hypot(*(c - c.mean(0)).T).argmax())
        c = np.concatenate([c[j:], c[1:j + 1]]); at, us, L = corners(c)
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]
    cut = [0]
    for p in at:
        j = int(np.hypot(*(c - p).T).argmin())
        if j > cut[-1]: cut.append(j)
    if cut[-1] < len(c) - 1: cut.append(len(c) - 1)
    if closed and len(cut) == 2: cut = [0, int(np.searchsorted(s, s[-1] / 2)), len(c) - 1]
    out = [smooth_piece(c[a:b + 1], tol) for a, b in zip(cut, cut[1:])]
    return np.concatenate([p[:-1] for p in out] + [out[-1][-1:]])
