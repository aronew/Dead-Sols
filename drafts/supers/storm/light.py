"""Second pass: light that is tied to the ribbon (one closed band), cut faces that end at the body's own outline, the great sweep of
the blade made of strands, the flash of a hit. Everything in drawings' pixels unless it says otherwise."""
from fxs import *


def _shift(m, dx, dy):
    return cv2.warpAffine(m, np.float32([[1, 0, dx], [0, 1, dy]]), (m.shape[1], m.shape[0]), flags=cv2.INTER_NEAREST, borderValue=0)


def way(an, turn=0.0, mirror=False):
    """a direction on the picture (degrees, down is +90) as a direction in the drawing that is turned and perhaps mirrored"""
    a = math.radians(an - turn); x, y = math.cos(a), math.sin(a)
    return np.array([-x if mirror else x, y])


def lit(P, turn=0.0, mirror=False, tint=(1, 1, 1), rims=(), shade=None, close=16):
    """tint multiplies. rims: (where the light is, degrees on the picture; colour; width in pixels of the drawing). shade: (where the
    light is, tint, width): the side away from it falls into the darker tone. All bands are cut from the closed outline of the whole
    figure, so each is one piece."""
    P = P.copy(); im = P.a; h, w = im.shape[:2]; a = (im[..., 3] > 128).astype(np.uint8); raw = im[..., :3].copy()
    lum = raw @ np.array([.3, .59, .11], np.float32); c = raw * rgb([t for t in tint])[None, None]
    f = 3; pad = 30; sm = cv2.copyMakeBorder(cv2.resize(a, (w // f + 1, h // f + 1), interpolation=cv2.INTER_NEAREST), pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=0)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(close * U / f) | 1,) * 2); full = cv2.morphologyEx(sm, cv2.MORPH_CLOSE, k)
    full = (cv2.GaussianBlur(full.astype(np.float32), (0, 0), 2.0 * U / f) > .5).astype(np.uint8)

    thin = full & ~cv2.morphologyEx(full, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(17 * U / f) | 1,) * 2))      # a bow, a stick: only a hair of light

    def side(an, wd):
        if wd > 6:
            return np.maximum(side_(an, wd, 1 - thin), side_(an, 4, thin))
        return side_(an, wd, 1)

    def side_(an, wd, where):
        d = way(an, turn, mirror) * wd * U / f; m = full & ~_shift(full, -d[0], -d[1]) & np.uint8(where)
        n, lab, st, _ = cv2.connectedComponentsWithStats(m, connectivity=8)
        if n > 1:
            keep = st[1:, 4] > max(.16 * st[1:, 4].max(), 30); m = np.isin(lab, 1 + np.flatnonzero(keep)).astype(np.uint8)
        m = cv2.resize(m[pad:-pad, pad:-pad].astype(np.float32), (w, h), interpolation=cv2.INTER_LINEAR); m = cv2.GaussianBlur(m, (0, 0), 1.6 * U)
        return np.clip((m - .5) * 6 + .5, 0, 1)
    line = np.clip((lum - 34) / 10, 0, 1); navy = ((raw[..., 2] - raw[..., 0] > 14) & (lum < 95))[..., None]
    steel = cv2.dilate(((lum > 229) & (raw.max(-1) - raw.min(-1) < 24)).astype(np.uint8), np.ones((4 * U + 1,) * 2, np.uint8)).astype(np.float32)
    if shade is not None:
        m = (side(shade[0] + 180, shade[2]) * line * (1 - steel))[..., None]; c = c * (1 - m) + c * rgb([x for x in shade[1]]) * m
    for an, col, wd in rims:
        m = (side(an, wd) * line * (1 - steel))[..., None]; R = rgb(col); R = np.where(navy, R * .62 + raw * .2, R * (.72 + .28 * np.clip(lum[..., None] / 200, 0, 1))); c = c * (1 - m) + R * m
    P.a[..., :3] = np.clip(c, 0, 255); return P


# ---------------------------------------------------------------------------------------------- cut faces, on the drawing itself
def grow(P, m):
    a = cv2.copyMakeBorder(P.a, m * U, m * U, m * U, m * U, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0)); return Pic(a, P.o - m)


def inside(P, poly, col, line=0.0, ink=INK):
    """a shape on the drawing whose line lies inside it, so it is exactly as wide as asked"""
    X = (np.asarray(poly, float) - P.o) * U; H, W = P.a.shape[:2]; x0, y0 = np.maximum(np.floor(X.min(0)).astype(int) - 3, 0); x1, y1 = np.minimum(np.ceil(X.max(0)).astype(int) + 4, [W, H])
    if x1 - x0 < 2 or y1 - y0 < 2: return
    m = np.zeros((y1 - y0, x1 - x0), np.uint8); cv2.fillPoly(m, [np.round((X - [x0, y0]) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4); q = m / 255.0
    t = P.a[y0:y1, x0:x1]; C = np.broadcast_to(rgb(col), t[..., :3].shape).copy()
    if line:
        d = cv2.distanceTransform((m > 127).astype(np.uint8), cv2.DIST_L2, 5); k = np.clip(d - line * U + .5, 0, 1)[..., None]; C = rgb(ink) * (1 - k) + C * k
    q = q[..., None]; t[..., :3] = t[..., :3] * (1 - q) + C * q; t[..., 3:] = np.maximum(t[..., 3:], q * 255)


KIND = {'flesh': ('b01c26', '6a0e17', None), 'metal': ('39414e', '14171d', '7f8f97'), 'shield': ('6e5a52', '3d3236', None), 'cloth': ('1d2230', '10131b', None)}


def lid(P, raw, p, q, sign, kind='metal', deep=.2, parts=None, seed=1, cables=3, line=3.0, hang=0.0):
    """the cut face along p-q on the half P. sign: which side of the line the other half was on (+1, -1). parts: (share from, share to, kind)
    of the line by hand, otherwise every stretch that lies in the body. Torn cables hang from a machine's face."""
    r = np.random.default_rng(seed); P = grow(P, 60); p, q = np.array(p, float), np.array(q, float); L = np.linalg.norm(q - p); u = (q - p) / L; v = np.array([-u[1], u[0]]) * sign
    n = 1200; t = np.linspace(0, 1, n); X = (p + (q - p) * t[:, None] - raw.o) * U; G = raw.a
    ok = (X[:, 0] >= 0) & (X[:, 1] >= 0) & (X[:, 0] < G.shape[1]) & (X[:, 1] < G.shape[0])
    a = ok & (G[np.clip(X[:, 1].astype(int), 0, G.shape[0] - 1), np.clip(X[:, 0].astype(int), 0, G.shape[1] - 1), 3] > 128)
    if parts:
        st = []
        for s, z, k in parts:
            i = np.flatnonzero(a[int(s * n):int(z * n)]) + int(s * n)
            if len(i): st.append((i.min(), i.max() + 1, k))
    else:
        e = np.flatnonzero(np.diff(np.r_[0, a.astype(int), 0])); st = [(s, z, kind) for s, z in zip(e[::2], e[1::2])]
    w = np.linspace(0, 2 * math.pi, 90)
    for s, z, k in st:
        rr = (z - s) / n * L / 2
        if rr < 5 or k is None: continue
        c = p + (q - p) * (s + z) / 2 / n; dp = np.clip(deep * rr * (.7 if k in ('flesh', 'shield') else 1), 3.5, 15); main, dark, pale = KIND[k]
        E = lambda f, o=0., g=1.: c + np.outer(np.cos(w) * rr * f, u) + np.outer(np.sin(w) * dp * f * g + o * dp, v)
        inside(P, E(1), main, line)
        if pale and rr > 14: # the lit rim of the wall, then the hollow
            inside(P, E(.86), pale, 0)
        if rr > 10: inside(P, E(.72, .06), dark, 0)
        if k == 'metal' and cables and rr > 14:
            for i in range(cables):
                x = ((i + .5) / cables * 2 - 1) * .62 * rr + r.uniform(-.06, .06) * rr; ln = (.42, .85, .55)[(i + seed) % 3] * np.clip(rr, 22, 46)
                h = np.linspace(0, 1, 40); b = r.uniform(.5, 1.1) * (-1) ** (i + seed) + hang; an = math.atan2(v[1], v[0]) + b * h ** 1.5
                C = c + u * x + np.r_[[[0, 0]], np.cumsum(np.stack([np.cos(an), np.sin(an)], 1)[:-1] * ln / 39, 0)]; th = (10, 7.5, 9)[i % 3]
                inside(P, stroke(np.vstack([C, C[-1:] + (C[-1:] - C[-6:-5]) * 1.3]), np.r_[np.full(40, 4.4), 3.0]), 'e8b070', 1.0)
                inside(P, stroke(C, np.full(40, th)), ('2a303b', '8c2c2e', '5a6a72')[i % 3], 2.6)
    return P


# ---------------------------------------------------------------------------------------------- strokes of light, on the picture
def ell(c, rx, ry, rot, a0, a1, n=240):
    a = np.radians(np.linspace(a0, a1, n)); q = math.radians(rot); x, y = np.cos(a) * rx, np.sin(a) * ry
    return np.stack([c[0] + x * math.cos(q) - y * math.sin(q), c[1] + x * math.sin(q) + y * math.cos(q)], 1)


def sweep(can, lw, OUT, INN, rows, slits=(), slit='3d8a8c'):
    """the way the blade has gone: OUT and INN are its two edges (n points each, from the blade back to the old end). rows: strands
    (share from, share to of the width, counted from the inner edge; where it ends along the way; length of its point; towards which edge
    the point leans 0..1; colour), painted one over the other, with one line round all of them."""
    n = len(OUT); t = np.linspace(0, 1, n); at = lambda r: INN * (1 - r[:, None]) + OUT * r[:, None]; Q = []
    for r0, r1, e, pt, lean, col in rows:
        m = max(int(e * n), 8); s = t[:m]; k = np.clip((s - (e - pt)) / pt, 0, 1) ** 1.25; mid = r0 + (r1 - r0) * lean
        A = (r0 + (mid - r0) * k); B = (r1 + (mid - r1) * k); a = INN[:m] * (1 - A[:, None]) + OUT[:m] * A[:, None]; b = INN[:m] * (1 - B[:, None]) + OUT[:m] * B[:, None]
        Q.append((np.vstack([b, a[::-1]]), col))
    for q, _ in Q: # the line round all
        x = np.clip(q, -4000, 9000); k = np.zeros(can.shape[:2], np.uint8); cv2.polylines(k, [np.round(x * 16).astype(np.int32)], True, 255, max(int(round(lw * 2)), 1), cv2.LINE_AA, 4); over(can, (0, 0), INK, k / 255.0)
    for q, col in Q: shape(can, q, col, 0)
    for r0, r1, a0, a1, th in slits:
        m = 80; s = np.linspace(a0, a1, m); i = np.clip((s * (n - 1)).astype(int), 0, n - 1); g = np.linspace(0, 1, m); rr = r0 + (r1 - r0) * g; w = th * np.sin(np.pi * g ** .7) ** .9 / 2
        A = INN[i] * (1 - rr - w)[:, None] + OUT[i] * (rr + w)[:, None]; B = INN[i] * (1 - rr + w)[:, None] + OUT[i] * (rr - w)[:, None]; shape(can, np.vstack([A, B[::-1]]), slit, 0)


def needle(p, an, a, b, w, bend=0.0, n=40):
    """a thin stroke through p: a backwards, b forwards, w at its thickest"""
    q = math.radians(an); s = np.linspace(-a, b, n); d = np.array([math.cos(q), math.sin(q)]); m = np.array([-d[1], d[0]]); f = np.where(s < 0, 1 + s / max(a, 1e-6), 1 - s / max(b, 1e-6)) ** 1.35
    return stroke(np.asarray(p) + np.outer(s, d) + np.outer(bend * (s / max(a, b)) ** 2, m), w * f + 1e-3)


def contact(can, p, an, R, seed=2, col=FOAM, inner='ffffff', far=1.0, sp=((14, .30, .055), (-19, .52, .045), (33, .78, .05), (-6, .98, .035))):
    """a hit with a direction: a long needle along the blade, a short one across, a few splinters thrown on ahead"""
    shape(can, needle(p, an, R * .55, R, R * .085), col, 0); shape(can, needle(p, an + 78, R * .24, R * .32, R * .055), col, 0)
    shape(can, needle(p, an + 40, R * .10, R * .16, R * .05), col, 0)
    for d, f, w in sp:
        q = math.radians(an + d); c = np.asarray(p) + np.array([math.cos(q), math.sin(q)]) * R * f * far; shape(can, needle(c, an + d, R * w * 1.4, R * w * 3.2, R * w * .8), col, 0)
