"""Tools for the Red Storm pictures: the game's camera, cloth in true perspective with drawn folds, finished drawings hung in
space, light in two hard tones. World in cells: x to the right, y up from the floor she runs on, z towards the viewer."""
import ctypes, json, math, os
import numpy as np, cv2
from PIL import Image
cv2.setNumThreads(2)
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = '/home/user/Dead-Sols/'
PA = REPO + 'art/paintover/'
PLATES = os.path.dirname(HERE) + '/plates/'
PW, PH, CELL = 2880, 1620, 124.6
HOR, FEET = 0.466 * PH, 0.76 * PH
INK = '0f1318'
_l = ctypes.CDLL(HERE + '/ras.so')
fp = np.ctypeslib.ndpointer(np.float32, flags='C'); ip = np.ctypeslib.ndpointer(np.int32, flags='C'); bp = np.ctypeslib.ndpointer(np.int8, flags='C')
_l.ras.argtypes = [ctypes.c_int] * 4 + [ip, fp, fp, fp, fp, bp]


def rgb(h):
    if not isinstance(h, str):
        return np.array(h, np.float32)
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32)


def mix(a, b, t):
    return rgb(a) * (1 - t) + rgb(b) * t


class Cam:
    """win: middle x, y and width of the window in pixels of the plate. roll in degrees. D: distance for the depth of things."""
    def __init__(s, W, H, win=(PW / 2, PH / 2, PW), roll=0.0, D=16.0):
        s.W, s.H, s.win, s.roll, s.D = W, H, win, roll, D
        s.k = W / win[2]
        a = math.radians(roll); c, n = math.cos(a) * s.k, math.sin(a) * s.k
        s.M = np.array([[c, -n, W / 2 - c * win[0] + n * win[1]], [n, c, H / 2 - n * win[0] - c * win[1]]], np.float64)
        s.line = 2.1 * W / 1920 * 1.0

    def plate(s, p):
        p = np.asarray(p, np.float64)
        return p @ s.M[:, :2].T + s.M[:, 2]

    def at(s, P, D=None):
        """points (…,3) -> x, y on the picture and the distance"""
        P = np.asarray(P, np.float64); D = D or s.D
        d = np.maximum(D - P[..., 2], 0.05); f = CELL * D
        ey = (FEET - HOR) / CELL
        q = np.stack([PW / 2 + f * P[..., 0] / d, HOR - f * (P[..., 1] - ey) / d], -1)
        return s.plate(q), d

    def cell(s, z=0.0, D=None):
        D = D or s.D
        return CELL * s.k * D / (D - z)

    def world(s, x, y, z=0.0):
        """the point at depth z that is seen at x, y (0..1 of the picture)"""
        A = np.linalg.inv(np.vstack([s.M, [0, 0, 1]])); q = A @ np.array([x * s.W, y * s.H, 1])
        d = s.D - z; f = CELL * s.D
        return np.array([(q[0] - PW / 2) * d / f, (FEET - HOR) / CELL - (q[1] - HOR) * d / f, z])


# ------------------------------------------------------------------------------------------------ canvas
def over(can, box, col, a):
    """box x0,y0; col (h,w,3) or one colour; a (h,w) 0..1"""
    x0, y0 = box; h, w = a.shape
    H, W = can.shape[:2]
    X0, Y0, X1, Y1 = max(x0, 0), max(y0, 0), min(x0 + w, W), min(y0 + h, H)
    if X1 <= X0 or Y1 <= Y0:
        return
    a = a[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0, None].astype(np.float32)
    if isinstance(col, np.ndarray) and col.ndim == 3:
        col = col[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]
    else:
        col = rgb(col)
    c = can[Y0:Y1, X0:X1].astype(np.float32)
    can[Y0:Y1, X0:X1] = np.clip(c + (col - c) * a + 0.5, 0, 255).astype(np.uint8)


def _box(p, m, H, W):
    x0, y0 = np.floor(p.min(0) - m).astype(int); x1, y1 = np.ceil(p.max(0) + m).astype(int)
    x0, y0, x1, y1 = max(x0, -4), max(y0, -4), min(x1, W + 4), min(y1, H + 4)
    return x0, y0, max(x1 - x0, 1), max(y1 - y0, 1)


def shape(can, p, col, ink=0.0, inkcol=INK, alpha=1.0, holes=None):
    p = np.asarray(p, np.float64); H, W = can.shape[:2]
    if len(p) < 3 or p[:, 0].max() < -50 or p[:, 1].max() < -50 or p[:, 0].min() > W + 50 or p[:, 1].min() > H + 50:
        return
    p = np.clip(p, -6000, 12000)
    x0, y0, w, h = _box(p, ink + 3, H, W)
    q = [np.round((np.asarray(r, np.float64) - [x0, y0] - 0.5) * 16).astype(np.int32) for r in [p] + list(holes or [])]
    m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, q, 255, cv2.LINE_AA, 4)
    if ink > 0:
        k = np.zeros((h, w), np.uint8)
        cv2.polylines(k, q, True, 255, max(int(round(ink * 2)), 1), cv2.LINE_AA, 4)
        over(can, (x0, y0), inkcol, np.maximum(k, m) / 255.0 * alpha)
        over(can, (x0, y0), col, (m / 255.0) * (1 - 0) * alpha if ink <= 0 else np.minimum(m, 255 - 0) / 255.0 * alpha * 1.0)
        # the line sits half outside: draw its inner half again, thinner
        k2 = np.zeros((h, w), np.uint8); cv2.polylines(k2, q, True, 255, max(int(round(ink)), 1), cv2.LINE_AA, 4)
        over(can, (x0, y0), inkcol, k2 / 255.0 * alpha)
    else:
        over(can, (x0, y0), col, m / 255.0 * alpha)


def stroke(pts, w):
    """a tapered stroke as an outline: pts (n,2), w (n) full width"""
    p = np.asarray(pts, np.float64); t = np.gradient(p, axis=0); t /= np.maximum(np.linalg.norm(t, axis=1), 1e-6)[:, None]
    n = np.stack([-t[:, 1], t[:, 0]], 1) * (np.asarray(w)[:, None] / 2)
    return np.vstack([p + n, (p - n)[::-1]])


# ------------------------------------------------------------------------------------------------ cloth
class Cloth:
    """P (n,3) the middle line, wide (n), roll (n) in radians around the line, up: what its width points to at roll 0.
    wave: function (s, v) -> height of the folds in cells; s runs in cells along the line, v from 0 to 1 across."""
    def __init__(s, P, wide, roll, wave=None, up=(0, 1, 0), nv=25, ups=None):
        P = np.asarray(P, np.float64); n = len(P)
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
        up = np.tile(np.asarray(up, np.float64), (n, 1)) if ups is None else np.asarray(ups, np.float64)
        B = up - (up * T).sum(1)[:, None] * T; B /= np.maximum(np.linalg.norm(B, axis=1), 1e-6)[:, None]
        N = np.cross(T, B)
        c, k = np.cos(roll)[:, None], np.sin(roll)[:, None]
        B, N = B * c + N * k, N * c - B * k
        v = np.linspace(0, 1, nv)
        h = np.zeros((n, nv)) if wave is None else wave(L[:, None], v[None, :])
        S = P[:, None] + (v[None, :, None] - 0.5) * np.asarray(wide)[:, None, None] * B[:, None] + h[..., None] * N[:, None]
        du = np.gradient(S, axis=0); dv = np.gradient(S, axis=1)
        nn = np.cross(du, dv); nn /= np.maximum(np.linalg.norm(nn, axis=2), 1e-9)[..., None]
        s.S, s.L, s.v, s.nn, s.n, s.nv, s.wide, s.P = S, L, v, nn, n, nv, np.asarray(wide), P

    def draw(s, can, cam, look, i0=0, i1=None, D=None):
        """The stretch between points i0 and i1. look: colours and folds."""
        i1 = s.n - 1 if i1 is None else i1
        g = max(6, int(0.004 * s.n))
        a, b = max(i0 - g, 0), min(i1 + g, s.n - 1)
        xy, d = cam.at(s.S[a:b + 1], D)
        H, W = can.shape[:2]
        fin = xy.reshape(-1, 2); m = 12
        x0 = int(max(math.floor(fin[:, 0].min()) - m, 0)); y0 = int(max(math.floor(fin[:, 1].min()) - m, 0))
        x1 = int(min(math.ceil(fin[:, 0].max()) + m, W)); y1 = int(min(math.ceil(fin[:, 1].max()) + m, H))
        if x1 - x0 < 2 or y1 - y0 < 2:
            return
        w, h = x1 - x0, y1 - y0; nu = b - a + 1; nv = s.nv
        P = np.concatenate([xy - [x0, y0], d[..., None]], -1).astype(np.float32).reshape(-1, 3).copy()
        Lg = np.asarray(look.get('light', (0.5, 0.8, 0.5)), np.float64); Lg = Lg / np.linalg.norm(Lg)
        eye = np.array([0, (FEET - HOR) / CELL, D or cam.D]) - s.S[a:b + 1]; eye /= np.linalg.norm(eye, axis=-1)[..., None]
        att = np.stack([np.repeat(s.L[a:b + 1, None], nv, 1), np.repeat(s.v[None], nu, 0), (s.nn[a:b + 1] * Lg).sum(-1), (s.nn[a:b + 1] * eye).sum(-1)], -1).astype(np.float32).reshape(-1, 4).copy()
        I, J = np.meshgrid(np.arange(nu - 1), np.arange(nv - 1), indexing='ij'); q = I * nv + J
        tri = np.stack([q, q + nv, q + nv + 1, q, q + nv + 1, q + 1], -1).reshape(-1, 3).astype(np.int32).copy()
        Z = np.full((h, w), 1e9, np.float32); out = np.zeros((4, h, w), np.float32); face = np.zeros((h, w), np.int8)
        _l.ras(w, h, 4, len(tri), tri, P, att, Z, out, face)
        U, V, N, Q = out; m = face != 0
        if look.get('tail'):                      # cut like a swallow's tail at the beginning of the line
            m &= U > look['tail'] * (1 - np.abs(2 * V - 1))
        if look.get('tail2'):
            m &= U < s.L[-1] - look['tail2'] * (1 - np.abs(2 * V - 1))
        if not m.any():
            return
        face = np.where(m, face, 0)
        front = (face * look.get('flip', 1)) > 0
        N = np.where(front, N, -N) * look.get('flip', 1)
        if look.get('soft'):                      # even out the steps between the little faces
            g = look['soft'] * cam.W / 1920; w0 = cv2.GaussianBlur(m.astype(np.float32), (0, 0), g); N = np.where(m, cv2.GaussianBlur(np.where(m, N, 0).astype(np.float32), (0, 0), g) / np.maximum(w0, 1e-3), N)
        # tones
        cut = look.get('cut', (0.05, 0.05)); sh = np.where(front, N < cut[0], N < cut[1]) & m
        sh |= m & (np.abs(Q) < look.get('rim', 0.0))
        gu = [np.abs(np.gradient(U, axis=1)), np.abs(np.gradient(U, axis=0))]; gv = [np.abs(np.gradient(V, axis=1)), np.abs(np.gradient(V, axis=0))]
        hi = np.zeros_like(m)
        if 'band' in look:                        # the lengthwise shadow of the game's own sash
            lo = look['band'](U); sh |= m & (V < lo)
        if 'gleam' in look:
            c0, w0 = look['gleam'](U); hi |= m & (np.abs(V - c0) < w0) & ~sh
        ink = np.zeros((h, w), bool)
        lw = look.get('line', 1.0) * cam.line
        # folds: (where along, from which edge, how far across, slant, bend, width of its shadow in cells, only on this side or 0)
        for s0, edge, far, slant, bend, wd, side in look.get('folds', []):
            if s0 < s.L[i0] - 3 or s0 > s.L[i1] + 3:
                continue
            t = V if edge == 0 else 1 - V
            line = s0 + slant * t + bend * t * t; e = U - line
            r = np.clip(1 - t / far, 0, 1)
            here = m & (t < far) & (np.abs(e) < 3)
            if side:
                here &= front if side > 0 else ~front
            if not here.any():
                continue
            sh |= here & (e > 0) & (e < wd * r ** 0.8)
            ds = slant + 2 * bend * t
            sg = 1 if edge == 0 else -1
            ge = np.hypot(np.gradient(U, axis=1) - ds * sg * np.gradient(V, axis=1), np.gradient(U, axis=0) - ds * sg * np.gradient(V, axis=0))
            ink |= here & (np.abs(e) < np.maximum(ge, 1e-6) * lw * 0.5 * r ** 0.5)
        # long folds that run with the cloth: (from, to, v there, v here, bow, how thick its shadow, which side of it, ink 0..1)
        gs = np.hypot(np.gradient(V, axis=1), np.gradient(V, axis=0)); gs = np.maximum(gs, 1e-6)
        for s0, s1, v0, v1, bow, th, sd, iw in look.get('flows', []):
            if s1 < s.L[i0] or s0 > s.L[i1]:
                continue
            t = (U - s0) / (s1 - s0); here = m & (t > 0) & (t < 1)
            if not here.any():
                continue
            tt = np.clip(t, 0, 1); ln = v0 + (v1 - v0) * tt + bow * np.sin(np.pi * tt); e = (V - ln) * sd
            f = np.sin(np.pi * tt ** 0.75) ** 0.8
            sh |= here & (e > 0) & (e < th * f)
            ge = np.hypot(np.gradient(V - ln, axis=1), np.gradient(V - ln, axis=0))
            ink |= here & (np.abs(e) < np.maximum(ge, 1e-6) * lw * 0.55 * iw * np.minimum(1, f * 1.6))
        hem = np.zeros_like(m)
        if 'hem' in look:
            for q in (look['hem'], 1 - look['hem']):
                hem |= m & (np.abs(V - q) < gs * lw * 0.42)
        c = look['col']
        col = np.zeros((h, w, 3), np.float32)
        for f, base in ((True, 0), (False, 1)):
            q = m & (front == f)
            col[q & ~sh] = rgb(c[base][0]); col[q & sh] = rgb(c[base][1])
            if len(c[base]) > 2:
                col[q & hi] = rgb(c[base][2])
        if 'hem' in look:
            col[hem & front] = rgb(look.get('hems', ('7f1a20', '3c0a12'))[0]); col[hem & ~front] = rgb(look.get('hems', ('7f1a20', '3c0a12'))[1])
        if 'haze' in look:                        # what is farther away leans to the air
            hz, z0, z1 = look['haze']; f = (np.floor(np.clip((Z - z0) / (z1 - z0), 0, 1) * 3 + 0.5) / 3)[..., None]
            col = col * (1 - f * hz[1]) + rgb(hz[0]) * f * hz[1]
        # the outline: where cloth ends, where it jumps in depth, where it turns over
        E = np.zeros((h, w), bool); Zm = np.where(m, Z, 1e9)
        lim = look.get('jump', 0.35)
        for ax in (0, 1):
            sl0 = [slice(None)] * 2; sl1 = [slice(None)] * 2; sl0[ax] = slice(0, -1); sl1[ax] = slice(1, None); sl0, sl1 = tuple(sl0), tuple(sl1)
            j = np.abs(Zm[sl1] - Zm[sl0]) > lim
            fl = (face[sl1] != face[sl0]) & m[sl1] & m[sl0]
            near0 = Zm[sl0] <= Zm[sl1]
            E[sl0] |= (j | fl) & near0; E[sl1] |= (j | fl) & ~near0
        E &= m; ink &= m
        inr = (U >= s.L[i0] - 1e-4) if i0 > 0 else np.ones_like(m)
        inr &= (U <= s.L[i1] + 1e-4) if i1 < s.n - 1 else True
        E &= inr; m2 = m & inr; ink &= inr
        r = lw * look.get('edge', 1.0)
        dist = cv2.distanceTransform((~E).astype(np.uint8), cv2.DIST_L2, 5)
        ea = np.clip(r * 0.5 + 0.5 - dist + 0.5, 0, 1)
        A = cv2.GaussianBlur(m2.astype(np.float32), (3, 3), 0.6)
        A = np.where(m2, 1.0, 0.0)
        over(can, (x0, y0), col, A)
        over(can, (x0, y0), look.get('ink', INK), np.maximum(ea, ink * 1.0))
        if look.get('mask') is not None:
            mm = look['mask'][y0:y1, x0:x1]; mm |= (m2 | (ea > 0.5))


# ------------------------------------------------------------------------------------------------ drawings
U = 3                                                       # drawings are worked on this many times finer, so every edge stays round
_c = {}


class Pic:
    """a drawing, cut to its figure: a = the finer picture (colour, alpha 0..255), o = where its corner lies in the original's pixels"""
    def __init__(s, a, o):
        s.a, s.o = a, np.asarray(o, float)

    def copy(s):
        return Pic(s.a.copy(), s.o)


def finer(im):
    """im: a drawing with alpha. Three times as large, with clean round edges between its flat colours"""
    ys, xs = np.where(im[..., 3] > 4); m = 6
    x0, x1, y0, y1 = max(xs.min() - m, 0), min(xs.max() + m, im.shape[1]), max(ys.min() - m, 0), min(ys.max() + m, im.shape[0])
    im = im[y0:y1, x0:x1].astype(np.float32).copy(); a = im[..., 3:] / 255
    # let the colours run on under the edge, so nothing dark or light creeps in
    c = im[..., :3] * a; b, w = cv2.GaussianBlur(c, (0, 0), 1.2), cv2.GaussianBlur(a, (0, 0), 1.2)[..., None]
    im[..., :3] = np.where(a > .6, im[..., :3], b / np.maximum(w, 1e-3))
    h, w = im.shape[:2]; up = cv2.resize(im, (w * U, h * U), interpolation=cv2.INTER_CUBIC)
    up = cv2.GaussianBlur(up, (0, 0), .55 * U); k = np.ones((int(1.7 * U) | 1,) * 2, np.uint8)
    lo, hi = cv2.erode(up, k), cv2.dilate(up, k)
    sh = up + 2.6 * (up - cv2.GaussianBlur(up, (0, 0), 1.0 * U))
    return Pic(np.clip(np.clip(sh, lo, hi), 0, 255), (x0, y0))


def load(name):
    if name not in _c:
        _c[name] = finer(np.array(Image.open(PA + name + '.png').convert('RGBA'), np.float32))
    return _c[name].copy()


_h = None


def hero(name, gun=True):
    """Her drawing with the red gun on her back as the game hangs it. Returns the picture and its points: hips, neck, hand, tip."""
    global _h
    if _h is None:
        _h = json.load(open(REPO + 'game/art/hero/hero.json'))
    im = np.array(Image.open(PA + 'hero/' + name + '.png').convert('RGBA'), np.float32); clip, i = name.rsplit('_', 1); fr = _h['clips'][clip]['frames'][int(i)]
    ys, xs = np.where(im[..., 3] > 0)
    o = np.array([xs.min(), ys.min()]) - np.array(fr['o'])
    J = {k: o + np.array(fr[k]) * 144 for k in ('neck', 'head', 'hips', 'hand', 'tip')}
    if (name, gun) in _c:
        return _c[(name, gun)].copy(), J
    from scipy import ndimage as nd                       # pinholes in the drawing: the storm's light must not shine through her
    h = nd.binary_fill_holes(im[..., 3] > 200) & (im[..., 3] <= 200); lab, k = nd.label(h)
    if k:
        n = nd.sum(h, lab, range(1, k + 1)); h = np.isin(lab, 1 + np.flatnonzero(np.asarray(n) <= 9)); i = nd.distance_transform_edt(h, return_distances=False, return_indices=True); im[h] = im[i[0][h], i[1][h]]
    P = finer(im)
    if gun:
        g = np.array(Image.open(REPO + 'game/art/arms/smg.png').convert('RGBA'), np.float32); g[..., :3] *= g[..., 3:] / 255
        back = (J['neck'] - J['hips']) / 144; up = back / np.linalg.norm(back)
        lean = math.atan2(back[0], -back[1]); turn = lean + 0.10 * math.sin(lean) * max(math.cos(lean), 0)
        way = np.array([math.cos(math.radians(95) + turn), math.sin(math.radians(95) + turn)])
        sd = -1 if name in ('atk3_05',) else 1               # here she looks over the other shoulder: her back is on the right
        at = J['hips'] / 144 + back * 0.62 + np.array([up[1], -up[0]]) * 0.34 * sd
        way = np.array([way[0] * sd, way[1]]); x = way / 2; y = np.array([-way[1], way[0]]) / 2 * sd
        q = (at * 144 - x * (89.4 + 0.05 * 288) - y * 64.75 - P.o) * U
        M = np.array([[x[0] * U, y[0] * U, q[0]], [x[1] * U, y[1] * U, q[1]]])
        G = cv2.warpAffine(g, M, (P.a.shape[1], P.a.shape[0]), flags=cv2.INTER_CUBIC); G = np.clip(G, 0, 255)
        a = P.a[..., 3:] / 255; ga = G[..., 3:] / 255
        A = a + ga * (1 - a); C = P.a[..., :3] * a + G[..., :3] * (1 - a)      # the gun hangs behind her, whichever way she turns
        P.a = np.concatenate([np.where(A > .02, C / np.maximum(A, 1e-3), P.a[..., :3]), A * 255], -1).astype(np.float32)
    _c[(name, gun)] = P
    return P.copy(), J


def relit(P, tint=(1, 1, 1), rims=(), shade=None, sat=1.0, soft=9.0):
    """tint: multiplies. rims: (angle of the light in degrees on the picture, colour, how wide 0..1, strength). shade: (angle, tint,
    how wide) a hard shadow on the side away from that light."""
    P = P.copy(); im = P.a; a = im[..., 3] / 255; c = im[..., :3]
    if sat != 1:
        g = c @ np.array([.3, .59, .11], np.float32); c = g[..., None] + (c - g[..., None]) * sat
    raw = im[..., :3].copy(); lum = raw @ np.array([.3, .59, .11], np.float32)
    c = c * rgb([t for t in tint])[None, None]
    S = soft * U; sm = cv2.resize(a, None, fx=1 / U, fy=1 / U, interpolation=cv2.INTER_AREA)
    pad = int(soft * 3); b = cv2.GaussianBlur(cv2.copyMakeBorder(sm, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=0), (0, 0), soft)
    gx, gy = -cv2.Sobel(b, cv2.CV_32F, 1, 0, ksize=3) * soft / 2.0, -cv2.Sobel(b, cv2.CV_32F, 0, 1, ksize=3) * soft / 2.0
    gx, gy = [cv2.resize(q[pad:-pad, pad:-pad], (a.shape[1], a.shape[0]), interpolation=cv2.INTER_CUBIC) for q in (gx, gy)]
    line = np.clip((lum - 30) / 10, 0, 1)            # leave the ink black
    navy = ((raw[..., 2] - raw[..., 0] > 14) & (lum < 95))[..., None]                 # hair and navy cloth only shine, they do not turn white
    skin = ((raw[..., 0] - raw[..., 2] > 52) & (raw[..., 0] - raw[..., 1] > 22) & (lum > 120))[..., None]
    steel = cv2.dilate(((lum > 229) & (raw.max(-1) - raw.min(-1) < 24)).astype(np.uint8), np.ones((4 * U + 1,) * 2, np.uint8)).astype(np.float32)
    if shade is not None:
        an, t, wd = shade; q = gx * math.cos(math.radians(an)) + gy * math.sin(math.radians(an))
        k = np.clip((-q - (0.5 - wd)) * 40 + 0.5, 0, 1)[..., None]; c = c * (1 - k) + c * rgb([x for x in t]) * k
    for an, col, wd, st in rims:
        q = gx * math.cos(math.radians(an)) + gy * math.sin(math.radians(an))
        k = np.clip((q - (0.62 - wd)) * 40 + 0.5, 0, 1) * line * st; R = rgb(col)
        k = k * (1 - steel)                          # nothing sticks to the bare blade
        w = np.where(navy, raw * .55 + R * .30, np.where(skin, raw * (.80 if R[1] < 120 else .5) + R * (.10 if R[1] < 120 else .5), R))
        c = c * (1 - k[..., None]) + w * k[..., None]
    P.a[..., :3] = np.clip(c, 0, 255)
    return P


def flat(P, col):
    P = P.copy(); P.a[..., :3] = rgb(col); return P


def matrix(cam, pos, pivot, turn=0.0, mirror=False, size=1.0, D=None, px=144.0):
    """from pixels of a drawing to the picture: pivot (a pixel of the drawing) lands on pos (in cells)"""
    q, d = cam.at(np.asarray(pos, np.float64), D); k = cam.cell(pos[2], D) / px * size
    a = math.radians(turn + cam.roll); c, s = math.cos(a) * k, math.sin(a) * k
    A = np.array([[c, -s], [s, c]]) @ np.diag([-1.0 if mirror else 1.0, 1.0])
    return np.hstack([A, (q - A @ np.asarray(pivot, np.float64))[:, None]])


def put(can, P, M, alpha=1.0, mask=None):
    H, W = can.shape[:2]; im = P.a; N = M.copy().astype(np.float64)
    N[:, 2] = M[:, :2] @ (P.o + .5 / U - .5) + M[:, 2]; N[:, :2] = M[:, :2] / U
    h, w = im.shape[:2]; k = math.hypot(N[0, 0], N[1, 0])
    c = np.array([[0, 0], [w, 0], [w, h], [0, h]]) @ N[:, :2].T + N[:, 2]
    x0, y0 = np.floor(c.min(0)).astype(int) - 2; x1, y1 = np.ceil(c.max(0)).astype(int) + 2
    x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, W), min(y1, H)
    if x1 <= x0 or y1 <= y0:
        return None
    N[:, 2] -= [x0, y0]
    pre = im.copy(); pre[..., :3] *= pre[..., 3:] / 255
    if k < 0.62:
        f = max(int(round(1 / k)), 2); hh, ww = h // f * f, w // f * f
        pre = cv2.resize(pre[:hh, :ww], (ww // f, hh // f), interpolation=cv2.INTER_AREA); N[:, 2] += N[:, :2] @ np.array([(f - 1) / 2] * 2); N[:, :2] *= f
    out = cv2.warpAffine(pre, N, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR)
    a = np.clip(out[..., 3:] / 255, 0, 1) * alpha; C = np.clip(out[..., :3], 0, 255) * alpha
    if mask is not None:
        a = a * mask[y0:y1, x0:x1, None]; C = C * mask[y0:y1, x0:x1, None]
    t = can[y0:y1, x0:x1].astype(np.float32)
    can[y0:y1, x0:x1] = np.clip(t * (1 - a) + C + 0.5, 0, 255).astype(np.uint8)
    return (x0, y0), a[..., 0]


def back(cam, name):
    im = np.array(Image.open(PLATES + name).convert('RGB'))
    return cv2.warpAffine(im, cam.M, (cam.W, cam.H), flags=cv2.INTER_CUBIC if cam.k > 1 else cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)


def ramp(im, stops):
    """a picture's lightness turned into a few colours: [(lightness 0..255, colour)], straight between them"""
    l = (im.astype(np.float32) @ np.array([.3, .59, .11], np.float32))
    xs = [s[0] for s in stops]; cs = np.array([rgb(s[1]) for s in stops])
    return np.stack([np.interp(l, xs, cs[:, i]) for i in range(3)], -1)


def helix(rows, n=2400, axis=(0.0, 0.0)):
    """rows: t, turns, radius, height, x of the axis, z of the axis -> n points"""
    from scipy.interpolate import PchipInterpolator as F
    r = np.array(rows, np.float64); t = np.linspace(r[0, 0], r[-1, 0], n)
    c = [F(r[:, 0], r[:, i])(t) for i in range(1, r.shape[1])]
    a = c[0] * 2 * math.pi
    x = c[3] if len(c) > 3 else axis[0]; z = c[4] if len(c) > 4 else axis[1]
    return np.stack([x + np.sin(a) * c[1], c[2], z + np.cos(a) * c[1]], 1)


def bez(a, b, c, d, n=300):
    t = np.linspace(0, 1, n)[:, None]; a, b, c, d = map(np.asarray, (a, b, c, d))
    return a * (1 - t) ** 3 + 3 * b * t * (1 - t) ** 2 + 3 * c * t * t * (1 - t) + d * t ** 3


def even(P, n):
    from scipy.interpolate import interp1d
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; k = np.r_[True, np.diff(L) > 1e-9]
    return interp1d(L[k], P[k], axis=0)(np.linspace(0, L[-1], n))


def save(can, path, W, H):
    im = Image.fromarray(can)
    if im.size != (W, H):
        im = im.resize((W, H), Image.LANCZOS if im.size[0] < 2.2 * W else Image.BOX)
    im.save(path)
