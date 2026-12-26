"""What is drawn by hand in the storm: the great cut, wind, tiles, lanterns, dust, splashes. Everything flat, with one ink line."""
from lib import *
FOAM, PALE, DEEP = 'fffaea', '9fd0c4', '3d8a8c'


def plane(cam, C, e1, e2, pts, D=None):
    """points of a flat drawing (in cells) laid on a tilted plane"""
    p = np.asarray(pts, np.float64); P = np.asarray(C, float) + p[:, :1] * np.asarray(e1, float) + p[:, 1:2] * np.asarray(e2, float)
    return cam.at(P, D)[0]


def tilt(rx, ry, rz):
    """two directions of a plane that is turned (degrees) around x, y, z; at 0 it faces the viewer"""
    a, b, c = map(math.radians, (rx, ry, rz))
    X = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    Y = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    Z = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    R = Z @ Y @ X
    return R[:, 0], R[:, 1]


def arc(r, a0, a1, th, lead=0.68, n=160, p=0.9):
    """a crescent from a0 (its thin old end) to a1 (where the blade is): outer edge r, thickest at lead"""
    t = np.linspace(0, 1, n); a = np.radians(a0 + (a1 - a0) * t)
    f = np.where(t < lead, (t / lead) ** 1.35, ((1 - t) / (1 - lead)) ** p)
    ri = r * (1 - th * f)
    return a, np.full(n, float(r)), ri, t


def ring(a, r):
    return np.stack([np.cos(a) * r, np.sin(a) * r], 1)


def band(can, A, B, col, lw, inkcol=INK, alpha=1.0):
    """a tapered shape between two edges with a line that gets thinner with it"""
    A, B = np.asarray(A, float), np.asarray(B, float); d = A - B; w = np.linalg.norm(d, axis=1)
    if lw > 0:
        t = np.gradient((A + B) / 2, axis=0); t /= np.maximum(np.linalg.norm(t, axis=1), 1e-6)[:, None]; n = np.stack([-t[:, 1], t[:, 0]], 1)
        sg = np.sign((d * n).sum(1)); sg = np.where(sg == 0, 1, sg); m = np.sign(sg.sum()) or 1
        e = (lw * np.clip(w / (3.5 * lw), 0.0, 1))[:, None] * n * m
        shape(can, np.vstack([A + e, (B - e)[::-1]]), inkcol, 0, alpha=alpha)
    shape(can, np.vstack([A, B[::-1]]), col, 0, alpha=alpha)


def cut(can, cam, C, e1, e2, r, a0, a1, th, lead=0.68, seed=1, cols=(FOAM, PALE, DEEP), ink=1.0, squeeze=1.0, D=None, torn=5, fan=0.0, fancol='1d5566', reach=2.4):
    rg = np.random.default_rng(seed); lw = cam.line * ink
    sq = np.array([1.0, squeeze])
    a, ro, ri, t = arc(r, a0, a1, th, lead)
    out = lambda q: plane(cam, C, e1, e2, q * sq, D)
    if fan:                                      # the air the blade has just gone through: one flat tone, torn at its end
        f0 = np.where(t < lead, (t / lead) ** 0.8, ((1 - t) / (1 - lead)) ** 0.6)
        saw = 1 + 0.05 * np.sin(t * 9 + seed)
        shape(can, np.vstack([out(ring(a, ro)), out(ring(a, r * (1 - np.minimum(th * reach * f0 * saw, .70))))[::-1]]), fancol, 0, alpha=fan)
    # loose strokes that lag behind along the inner edge, thick to thin, in groups
    for k in range(torn):
        u0 = 0.02 + 0.10 * k + rg.uniform(-.03, .03); u1 = u0 + rg.uniform(.30, .52); u1 = min(u1, .93)
        rr = r * (1 - th * (0.34 + 0.20 * k) * rg.uniform(.9, 1.1) - 0.03 * k)
        n = 60; tt = np.linspace(u0, u1, n); aa = np.radians(a0 + (a1 - a0) * tt); s = np.linspace(0, 1, n)
        w = r * th * rg.uniform(.05, .11) * np.sin(np.pi * s ** 1.7) ** 0.9
        band(can, out(ring(aa, rr + w / 2)), out(ring(aa, rr - w / 2)), cols[1] if k % 2 else cols[0], lw * .8)
    band(can, out(ring(a, ro)), out(ring(a, ri)), cols[1], lw)
    f = np.where(t < lead, (t / lead) ** 1.35, ((1 - t) / (1 - lead)) ** 0.9)
    r2 = r * (1 - th * f * (0.52 + 0.10 * np.sin(t * 9 + seed)))
    shape(can, out(np.vstack([ring(a, ro), ring(a, r2)[::-1]])), cols[0], 0)
    for k in range(3):                          # dark slits that follow the arc
        u0 = rg.uniform(.18, .5); u1 = u0 + rg.uniform(.16, .30); n = 50; tt = np.linspace(u0, u1, n)
        aa = np.radians(a0 + (a1 - a0) * tt); ff = np.where(tt < lead, (tt / lead) ** 1.35, ((1 - tt) / (1 - lead)) ** 0.9)
        rr = r * (1 - th * ff * (0.60 + 0.12 * k)); w = r * th * 0.045 * np.sin(np.pi * np.linspace(0, 1, n))
        shape(can, out(np.vstack([ring(aa, rr + w), ring(aa, rr - w)[::-1]])), cols[2], 0)


def wind(can, cam, rows, col, alpha=1.0, ink=0, axis=(0.4, 0), D=None):
    """rows: turns from, turns to, radius, height from, height to, width in cells"""
    for t0, t1, r, y0, y1, w in rows:
        n = 90; t = np.linspace(t0, t1, n) * 2 * math.pi; s = np.linspace(0, 1, n)
        P = np.stack([axis[0] + np.sin(t) * r, y0 + (y1 - y0) * s, axis[1] + np.cos(t) * r], 1); ww = w * np.sin(np.pi * s ** 1.5) ** 0.8 / 2
        a = cam.at(P + np.stack([0 * s, ww, 0 * s], 1), D)[0]; b = cam.at(P - np.stack([0 * s, ww, 0 * s], 1), D)[0]
        band(can, a, b, col, ink, alpha=alpha)


def block(can, cam, pos, size, rot, cols, ink=1.0, D=None):
    """a small box (a tile, a plank, a stool's seat): cols for the light, the middle and the dark side"""
    a, b, c = map(math.radians, rot)
    X = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    Y = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    Z = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    R = Z @ Y @ X; h = np.array(size) / 2
    F = [((0, 1, 2), 1), ((0, 1, 2), -1), ((1, 2, 0), 1), ((1, 2, 0), -1), ((2, 0, 1), 1), ((2, 0, 1), -1)]
    eye = np.array([0, (FEET - HOR) / CELL, cam.D]); L = np.array([.45, .75, .5]); L /= np.linalg.norm(L)
    for (i, j, k), s in F:
        n = R[:, k] * s; m = np.asarray(pos) + n * h[k]
        if n @ (eye - m) <= 0:
            continue
        P = [m + R[:, i] * h[i] * u + R[:, j] * h[j] * v for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        d = n @ L; shape(can, cam.at(np.array(P), D)[0], cols[0] if d > .35 else cols[1] if d > -.25 else cols[2], cam.line * ink)


def splash(can, cam, p0, way, long, wide, seed, cols=('b3161f', '6d0c16'), bend=0.5, n=5, spread=26, drops=10, D=None):
    """liquid torn off by the blow: p0 on the picture (pixels), way in degrees, long and wide in pixels. A few long tongues with round
    heads that bend with the storm, then drops that fly on along the same bends."""
    r = np.random.default_rng(seed); lw = cam.line * .8
    T = []
    for i in range(n):
        a = way + (i - (n - 1) / 2) * spread / max(n - 1, 1) + r.uniform(-4, 4); L = long * (1 - 0.55 * abs(i - (n - 1) / 2) / n) * r.uniform(.6, 1.05); b = bend * r.uniform(.6, 1.3)
        t = np.linspace(0, 1, 40); an = np.radians(a + b * 60 * t); st = L / 39
        p = np.asarray(p0) + np.r_[[[0, 0]], np.cumsum(np.stack([np.cos(an), np.sin(an)], 1)[:-1] * st, 0)]
        w = wide * r.uniform(.35, .8) * ((1 - t) ** 0.7 * 0.55 + 0.18 * (1 + np.sin(t * 14 + i * 2)) * (1 - t * .6)) * np.minimum(1, (1 - t) * 6); T.append((p, w, a + b * 60, L))
    for k in (0, 1):
        for p, w, a, L in T:
            if k == 0:
                shape(can, stroke(p, w + np.minimum(lw * 1.6, w * .8)), INK, 0)
                shape(can, stroke(p, w), cols[0], 0)
            else:
                m = int(len(p) * .72); nrm = np.array([math.sin(math.radians(a)), -math.cos(math.radians(a))])
                shape(can, stroke(p[2:m] - nrm * w[2:m, None] * .20, w[2:m] * .36 * np.sin(np.pi * np.linspace(0.05, 1, m - 2)) ** .6), cols[1], 0)
    for i in range(drops):
        p, w, a, L = T[r.integers(len(T))]; f = r.uniform(1.03, 1.55); a2 = a + (f - 1) * 40 * bend; q = p[-1] + np.array([math.cos(math.radians(a2)), math.sin(math.radians(a2))]) * L * (f - 1) + r.normal(0, wide * .35, 2)
        s = wide * r.choice([.07, .10, .16], p=[.5, .35, .15]) * r.uniform(.8, 1.2); an = np.linspace(0, 2 * math.pi, 22)
        x = np.cos(an) * s * r.uniform(1.3, 2.4); y = np.sin(an) * s * (0.55 + 0.45 * np.cos(an)); c, z = math.cos(math.radians(a2)), math.sin(math.radians(a2))
        shape(can, np.stack([q[0] + x * c - y * z, q[1] + x * z + y * c], 1), cols[0], lw * .8)


def tongues(can, cam, rows, col, shade, axis=(0.2, 0), ink=1.0, D=None):
    """dust and water torn along the ground: rows of (turn, radius, height it starts, length in turns, how high it is thrown, thickness)"""
    for t0, r, y0, L, up, th in rows:
        n = 50; s = np.linspace(0, 1, n); t = (t0 + L * s) * 2 * math.pi; R = r + 0.55 * s ** 2
        a = np.stack([axis[0] + np.sin(t) * R, y0 + up * s ** 1.9, axis[1] + np.cos(t) * R], 1)
        w = th * (1 - s) ** 0.8 * np.minimum(1, s * 7 + .15)
        b = a + np.stack([0 * s, w, 0 * s], 1)
        A, B = cam.at(a, D)[0], cam.at(b, D)[0]
        band(can, B, A, col, cam.line * ink * .8)
        C = B + (A - B) * (0.55 + 0.25 * np.sin(s * 5 + t0 * 9))[:, None]; m = int(n * .86)
        shape(can, np.vstack([C[1:m], A[1:m][::-1]]), shade, 0)


def rotm(rot):
    a, b, c = map(math.radians, rot)
    X = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    Y = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    Z = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    return Z @ Y @ X


def solid(can, cam, pos, rot, parts, cols, size=1.0, ink=1.0, light=(.45, .75, .5), D=None):
    """a thing made of boxes ((middle), (size)), turned as one; cols: light, middle, dark"""
    R = rotm(rot); eye = np.array([0, (FEET - HOR) / CELL, cam.D]); L = np.array(light, float); L /= np.linalg.norm(L); F = []
    for m, sz in parts:
        h = np.array(sz) / 2 * size; m0 = np.asarray(pos) + R @ (np.array(m) * size)
        for i, j, k in ((0, 1, 2), (1, 2, 0), (2, 0, 1)):
            for s in (1, -1):
                n = R[:, k] * s; q = m0 + n * h[k]
                if n @ (eye - q) <= 0:
                    continue
                P = np.array([q + R[:, i] * h[i] * u + R[:, j] * h[j] * v for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
                F.append((np.linalg.norm(eye - m0) + .3 * np.linalg.norm(eye - q), P, n @ L))
    for _, P, d in sorted(F, key=lambda f: -f[0]):
        shape(can, cam.at(P, D)[0], cols[0] if d > .35 else cols[1] if d > -.30 else cols[2], cam.line * ink)


STOOL = [((0, .42, 0), (.62, .10, .40))] + [((x, .18, z), (.09, .40, .09)) for x in (-.24, .24) for z in (-.14, .14)] + [((0, .16, .14), (.46, .05, .04))]
TILE = [((x, .012 if i % 2 else -.012, 0), (.13, .03, .46)) for i, x in enumerate((-.26, -.13, 0, .13, .26))]
PLANK = [((0, 0, 0), (.95, .05, .14))]


def lantern(can, cam, pos, turn, size=1.0, lit=True, D=None, ink=1.0):
    q, _ = cam.at(np.asarray(pos, float), D); u = cam.cell(pos[2], D) * size; a = math.radians(turn); c, s = math.cos(a), math.sin(a)
    T = lambda p: q + np.stack([np.asarray(p)[:, 0] * c - np.asarray(p)[:, 1] * s, np.asarray(p)[:, 0] * s + np.asarray(p)[:, 1] * c], 1) * u
    lw = cam.line * ink; w = np.linspace(0, 2 * math.pi, 72, endpoint=False); e = lambda rx, ry, k=.72: np.stack([np.sign(np.cos(w)) * np.abs(np.cos(w)) ** k * rx, np.sign(np.sin(w)) * np.abs(np.sin(w)) ** k * ry], 1)
    R = lambda x, y, W, H: [(x - W / 2, y - H / 2), (x + W / 2, y - H / 2), (x + W / 2, y + H / 2), (x - W / 2, y + H / 2)]
    for y in (-.62, .60): shape(can, T(R(0, y, .07, .26)), '2b2430' if y < 0 else 'c2452f', lw)
    for y in (-.42, .42): shape(can, T(R(0, y, .34, .13)), '3a3040', lw)
    shape(can, T(e(.36, .38)), 'f0592f' if lit else '8a5a86', lw)
    if lit:
        shape(can, T(e(.25, .29, .85)), 'ff9340', 0); shape(can, T(e(.13, .19, 1) + [0, .03]), 'ffd07a', 0)
    for y in np.linspace(-.27, .27, 6):
        x = .36 * (1 - abs(y / .38) ** 2.8) ** (1 / 2.8); t = np.linspace(-1, 1, 20); shape(can, stroke(T(np.stack([t * x, y + .02 * np.sign(y) * (1 - t * t)], 1)), np.full(20, lw * .7)), 'a83320' if lit else '4b3459', 0)


def star(can, cam, p, ang, long, short, seed=1, n=9, col=FOAM, edge=PALE, ink=1.0):
    """a hit: one long spear of light along the cut, uneven teeth around it"""
    r = np.random.default_rng(seed); lw = cam.line * ink
    def S(k, cl, e):
        r = np.random.default_rng(seed); q = []
        for i in range(2 * n):
            a = math.pi * i / n; d = abs(math.cos(a))
            R = (short + (long - short) * d ** 14) * (1 if i in (0, n) else r.uniform(.55, 1.1)) if i % 2 == 0 else short * r.uniform(.26, .36)
            q.append((math.cos(a) * R * k, math.sin(a) * R * k))
        q = np.array(q); c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        shape(can, np.asarray(p) + np.stack([q[:, 0] * c - q[:, 1] * s, q[:, 0] * s + q[:, 1] * c], 1), cl, e)
    S(1, edge, lw); S(.72, col, 0)


def swirl(can, cam, rows, col, shade, axis=(.2, 0), ink=.8, D=None):
    """sheets of dust and puddle water that run round the foot of the storm: (turn from, turn to, radius, height, tall, curl)"""
    for t0, t1, r, y0, tall, curl in rows:
        n = 90; s = np.linspace(0, 1, n); t = (t0 + (t1 - t0) * s) * 2 * math.pi; R = r + curl * s ** 2.5
        w = tall * np.sin(np.pi * np.clip(s, 0, 1) ** .62) ** .75 * (1 + .16 * np.sin(s * 17 + t0 * 31) * s); w[-1] = 0
        lift = y0 + tall * .75 * s ** 3
        lo = np.stack([axis[0] + np.sin(t) * R, lift, axis[1] + np.cos(t) * R], 1); hi = lo + np.stack([np.sin(t) * w * .45, w, np.cos(t) * w * .45], 1)
        A, B = cam.at(hi, D)[0], cam.at(lo, D)[0]
        band(can, A, B, col, cam.line * ink); m = slice(4, int(n * .9)); f = (.42 + .20 * np.sin(s * 9 + t0 * 7))[:, None]
        shape(can, np.vstack([(A * (1 - f) + B * f)[m], B[m][::-1]]), shade, 0)


def bits(can, cam, seed, n, t0, t1, r0, r1, y0, y1, size, cols, axis=(.2, 0), ink=.8, D=None):
    """few small splinters and drops on the way of the storm, long in the direction they fly"""
    g = np.random.default_rng(seed)
    for i in range(n):
        t = g.uniform(t0, t1) * 2 * math.pi; r = g.uniform(r0, r1); y = g.uniform(y0, y1); e = size * g.choice([.5, 1, 1.9], p=[.5, .35, .15])
        P = np.array([axis[0] + math.sin(t) * r, y, axis[1] + math.cos(t) * r]); T = np.array([math.cos(t), .35, -math.sin(t)]); T /= np.linalg.norm(T)
        a, b = cam.at(np.array([P - T * e, P + T * e]), D)[0]; d = b - a; L = np.linalg.norm(d) + 1e-6; nrm = np.array([-d[1], d[0]]) / L; w = max(e * cam.cell(P[2], D) * g.uniform(.18, .34), 1.2)
        q = np.array([a, a + d * .3 + nrm * w, a + d * .72 + nrm * w * .8, b, a + d * .6 - nrm * w * .7]); shape(can, q, cols[i % len(cols)], cam.line * ink)
