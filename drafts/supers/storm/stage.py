"""A picture in the making: things are hung into the storm with their depth and painted from the back to the front."""
from scene import *

TINT = (.86, .76, .93)
RIM = [(-60, 'ffd9c2', .09, 1), (100, 'e8503f', .10, 1)]
OIL = ('171a21', '5d6c76')
BLOOD = ('b3161f', '6d0c16')
ROOF = ('b7798a', '7a4a66', '33203f'); WOOD = ('d9a07a', '94554a', '452338')


def beam(sun, red='ff5b43', w=11, dark=(.70, .62, .84), dw=32, extra=()):
    """the light of the ribbon on somebody: sun = where the bright winding is, in degrees on the picture (right 0, down 90)"""
    return ((), None) if sun is None else (((sun, red, w),) + tuple(extra), (sun, dark, dw) if dw else None)


class Stage:
    def __init__(s, W, win, roll=0, D=11, bg=None, ax=(.2, 0.), dim=.94, H=None):
        s.W, s.H = W, H or W * 9 // 16
        s.cam = Cam(s.W, s.H, win, roll, D); s.ax = ax; s.lay = []; s.at = s.cam.world
        bg = street() if bg is None else bg
        s.can = np.clip(cv2.warpAffine(np.clip(bg * dim, 0, 255).astype(np.float32), s.cam.M, (s.W, s.H), flags=cv2.INTER_CUBIC if s.cam.k > 1 else cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE), 0, 255).astype(np.uint8)
        n = np.zeros((PH, PW), np.uint8)
        cv2.fillPoly(n, [np.array([[0, 480], [700, 480], [860, 600], [1110, 640], [1200, 740], [1160, 1166], [0, 1166]]), np.array([[1810, 690], [2080, 570], [2880, 560], [2880, 1166], [1860, 1166]])], 255)
        s.near = cv2.warpAffine(n, s.cam.M, (s.W, s.H), flags=cv2.INTER_AREA)

    def pt(s, x, y): return np.array([x * s.W, y * s.H])

    def add(s, z, f): s.lay.append((z, f))

    def veil(s, t0, t1, y0, y1, r, w, am, z=-2.4):
        """the ribbon's red light on the walls behind it, a hard shape"""
        n = 80; q = np.linspace(0, 1, n); t = (t0 + (t1 - t0) * q) * 2 * math.pi; w = w * np.sin(np.pi * q ** .8) ** .6
        P = np.stack([s.ax[0] + np.sin(t) * r, y0 + (y1 - y0) * q, np.full(n, z)], 1); o = np.stack([0 * q, w / 2, 0 * q], 1)
        A, B = s.cam.at(P + o)[0], s.cam.at(P - o)[0]; m = np.zeros((s.H, s.W), np.uint8)
        cv2.fillPoly(m, [np.round(np.vstack([A, B[::-1]]) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
        s.can[:] = np.clip(glow(s.can.astype(np.float32), np.minimum(m, s.near) / 255.0, am), 0, 255).astype(np.uint8)

    # ---- she
    def her(s, name, x, y, z, turn=0, mirror=False, size=1.0, rims=((-40, 'fffaea', .045, 1), (110, 'e8503f', .10, 1)), tint=(1, 1, 1), lz=None, gun=True, draw=True, world=None):
        im, J = hero(name, gun); s.hp = s.at(x, y, z) if world is None else np.asarray(world, float); s.J = J
        s.M = matrix(s.cam, s.hp, (J['hips'] + J['neck']) / 2 if world is None else J['foot'] if 'foot' in J else (J['hips'] + J['neck']) / 2, turn, mirror, size)
        s.mirror, s.turn = mirror, turn
        if draw:
            e = relit(im, tint, rims=rims); M = s.M; s.add(z + .05 if lz is None else lz, lambda: put(s.can, e, M))
        return s.M

    def px(s, p): return np.asarray(p, float) @ s.M[:, :2].T + s.M[:, 2]

    def knot(s, back=(-14, -20), lift=0.0):
        """where the ribbon leaves her, and which way it comes from: from behind her along her back"""
        k = s.px(s.J['hips'] + np.array(back)); K = s.at(k[0] / s.W, k[1] / s.H, s.hp[2] - .1)
        a = math.radians(s.turn + s.cam.roll + lift); d = np.array([math.cos(a), -math.sin(a), 0])
        if s.mirror:
            a = math.radians(s.turn + s.cam.roll - lift); d = np.array([-math.cos(a), math.sin(a), 0])
        return K, d

    # ---- the ribbon: rows as in helix(), then a bow into her waist (or none)
    def ribbon(s, rows, wide, roll, seed=3, amp=.12, knot=None, bow=(.42, .55), n=5200, soft=200, split=0.0, nv=25, lay=None, **kw):
        P = helix(rows, 1800)
        if knot is not None:
            K, way = knot; T = P[-1] - P[-8]; T /= np.linalg.norm(T); g = np.linalg.norm(K - P[-1])
            P = np.vstack([P, bez(P[-1], P[-1] + T * g * bow[0], K - way * g * bow[1], K, 600)[1:]])
        P = even(P, n); g = np.exp(-np.linspace(-2.5, 2.5, 61) ** 2); g /= g.sum(); P = np.stack([np.convolve(np.pad(P[:, i], 30, 'reflect', reflect_type='odd'), g, 'valid') for i in range(3)], 1)
        u = np.linspace(0, 1, n); wd = np.interp(u, *wide); rr = np.interp(u, *roll)
        q = np.exp(-np.linspace(-2.5, 2.5, 2 * soft + 1) ** 2); rr = np.convolve(np.pad(rr, soft, 'edge'), q / q.sum(), 'valid')
        c = Cloth(P, wd, rr, wave(amp, seed - 1), nv=nv); kw.setdefault('rim', .16); lk = look(c, seed, **kw)
        for k, (a, b, z) in enumerate(arcs(c, split)):
            s.add(lay.get(k - len(arcs(c, split)), z) if lay else z, lambda a=a, b=b: c.draw(s.can, s.cam, lk, a, b))
        s.arc = [(a / n, b / n, z) for a, b, z in arcs(c, split)]
        return c

    # ---- the others
    def foe(s, n, x, y, z, t=0, mi=False, size=1.0, tint=TINT, sun=None, lz=None, world=None, foot=False, **kw):
        e = lit(load(n), t + s.cam.roll, mi, tint, *beam(sun, **kw)); b = box(n); p = s.at(x, y, z) if world is None else np.asarray(world, float)
        M = matrix(s.cam, p, b, t, mi, size); s.add(p[2] if lz is None else lz, lambda: put(s.can, e, M)); return M

    def split(s, n, x, y, z, t, l0, l1, A, B, lz=None, size=1.0, mi=False, stuff='flesh', up=1, tint=TINT, sun=None, deep=.2, parts=None, seed=1, cables=3, **kw):
        """somebody cut in two along l0-l1; A and B: how far each half has gone (cells) and turned; up: which halves show their cut face"""
        raw = load(n); b = box(n); p = s.at(x, y, z); R = []; up = up if isinstance(up, tuple) else (up,)
        for i, (dx, dy, dt) in enumerate((A, B)):
            M = matrix(s.cam, p + np.array([dx, dy, 0]), b, t + dt, mi, size); R.append(M)
            h = halves(lit(raw, t + dt + s.cam.roll, mi, tint, *beam(sun if not isinstance(sun, list) else sun[i], **kw)), l0, l1, .6)[i]
            if i in up: h = lid(h, raw, l0, l1, (1, -1)[i], stuff, deep, parts, seed + i, cables)
            s.add((z if lz is None else lz) + i * .001, lambda h=h, M=M: put(s.can, h, M))
        return R

    def ghost(s, n, x, y, z, t=0, mi=False, col='d8392f', lz=None, size=1.0):
        e = flat(hero(n)[0], col); b = box('hero/' + n); M = matrix(s.cam, s.at(x, y, z), b, t, mi, size); s.add(z if lz is None else lz, lambda: put(s.can, e, M))

    # ---- what the storm carries
    def thing(s, x, y, z, rot, parts, cols, size=1.0, lz=None, ink=.55):
        p = s.at(x, y, z); s.add(z if lz is None else lz, lambda: solid(s.can, s.cam, p, rot, parts, cols, size, ink))

    def lamp(s, x, y, z, t=0, size=1.0, lz=None, lit=True, ink=.55):
        p = s.at(x, y, z); s.add(z if lz is None else lz, lambda: lantern(s.can, s.cam, p, t, size, lit, ink=ink))

    def cut(s, x, y, z, e, r, a0, a1, th, lead=.74, lz=None, **kw):
        C = s.at(x, y, z); s.add(z if lz is None else lz, lambda: cut(s.can, s.cam, C, e[0], e[1], r, a0, a1, th, lead, **kw))

    def oil(s, x, y, way, long, wide, seed, z, cols=OIL, bend=.5, n=3, spread=40, drops=8):
        s.add(z, lambda: splash(s.can, s.cam, s.pt(x, y), way, s.W * long, s.W * wide, seed, cols, bend, n, spread, drops))

    def wind(s, z, rows, col, alpha=1.0, ink=0): s.add(z, lambda: wind(s.can, s.cam, rows, col, alpha, s.cam.line * ink, s.ax))

    def swirl(s, z, rows, col='8272b0', shade='54448a'): s.add(z, lambda: swirl(s.can, s.cam, rows, col, shade, s.ax))

    def bits(s, z, *a, **k): s.add(z, lambda: bits(s.can, s.cam, *a, axis=s.ax, **k))

    def paint(s):
        for z, f in sorted(s.lay, key=lambda t: t[0]): f()
        return s.can

    def save(s, path, w): save(s.can, path, w, w * 9 // 16)


# ---------------------------------------------------------------------------------------------- for the pictures on the ground
def feet(im):
    """where a drawing stands: middle of its feet, lowest row"""
    a = im.a[..., 3] > 128; ys = np.where(a.any(1))[0]; b = ys.max(); xs = np.where(a[max(b - 24 * U // 2, 0):b + 1].any(0))[0]
    return np.array([(xs.min() + xs.max()) / 2, b]) / U + im.o, (xs.max() - xs.min()) / U / 144


def stand(s, n, x, z=0.0, mi=False, size=1.0, y=0.0, t=0, tint=(1, 1, 1), sun=None, shadow=True, lz=None, gun=True, sh='0c0a18', sa=.62, **kw):
    """somebody on the street: x in cells from the middle of the plate"""
    if n.startswith('hero/'):
        im, J = hero(n[5:], gun)
    else:
        im, J = load(n), None
    p, w = feet(im); e = lit(im, t + s.cam.roll, mi, tint, *beam(sun, **kw)); M = matrix(s.cam, (x, y, z), p, t, mi, size)
    if shadow: s.add(-8 + z * .01, lambda: pool(s, x, z, w * size * .62 + .12, .15, sh, sa))
    s.add(z if lz is None else lz, lambda: put(s.can, e, M))
    if J: s.J, s.M, s.mirror, s.turn, s.hp = J, M, mi, t, np.array([x, 1.0, z])
    return M


def pool(s, x, z, rx, rz, col, al=1.0, wob=0.0, seed=1, ink=0):
    """a flat shape on the floor (the floor of the plate rises towards the back: 1 cell of depth is .46 cell of height)"""
    r = np.random.default_rng(seed); a = np.linspace(0, 2 * math.pi, 90, endpoint=False); k = 1 + wob * (np.sin(a * 3 + r.uniform(0, 6)) * .5 + np.sin(a * 5 + r.uniform(0, 6)) * .35 + np.sin(a * 8 + r.uniform(0, 6)) * .2)
    c = s.cam.at(np.array([x, 0, z]))[0]; u = s.cam.cell(z); q = math.radians(s.cam.roll)
    X = np.stack([np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .9 * rx * k, np.sin(a) * rz * k], 1) * u; R = np.array([[math.cos(q), -math.sin(q)], [math.sin(q), math.cos(q)]])
    P = c + X @ R.T; shape(s.can, P, col, s.cam.line * ink, alpha=al); return P


def floorlight(s, x, rx, y0=-.42, y1=.60, am=.85, z=-9):
    """red light on the floor round her: a hard-edged patch, in it the floor's own drawing in reds"""
    def f():
        m = np.zeros((s.H, s.W), np.uint8); a = np.linspace(0, 2 * math.pi, 90, endpoint=False); u = s.cam.cell(0); c = s.cam.at(np.array([x, 0, 0]))[0]; q = math.radians(s.cam.roll)
        X = np.stack([np.cos(a) * rx, np.clip(np.sin(a) * 1.0, y0, y1)], 1) * u; R = np.array([[math.cos(q), -math.sin(q)], [math.sin(q), math.cos(q)]])
        cv2.fillPoly(m, [np.round((c + X @ R.T) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
        s.can[:] = np.clip(glow(s.can.astype(np.float32), m / 255., am), 0, 255).astype(np.uint8)
    s.add(z, f)


def redfloor(s, x, y, rx, ry, am=.95):
    """the ribbon's light on the floor: a whole ellipse, in it the floor's own drawing in reds, a brighter one inside"""
    a = np.linspace(0, 2 * math.pi, 160, endpoint=False); c = s.cam.at(np.array([x, y, 0]))[0]; u = s.cam.cell(0); r = math.radians(s.cam.roll); R = np.array([[math.cos(r), math.sin(r)], [-math.sin(r), math.cos(r)]])
    for k, w in ((1, ((0, '120a18'), (60, '4a1a36'), (100, '7d2440'), (150, 'b03a48'), (255, 'ff9a84'))), (.66, ((0, '1a0c1a'), (60, '6e2038'), (100, 'a62f3c'), (150, 'd64a42'), (255, 'ffb49a')))):
        m = np.zeros((s.H, s.W), np.uint8); cv2.fillPoly(m, [np.round((c + (np.stack([np.cos(a) * rx * k, np.sin(a) * ry * k], 1) * u) @ R) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
        s.can[:] = np.clip(glow(s.can.astype(np.float32), m / 255., am, w), 0, 255).astype(np.uint8)


def dusk(mul=(1, 1, 1), plate='00.png', violet=0.0, tiger=1.0):
    src = np.array(Image.open(HERE + '/plates/' + plate).convert('RGB')).astype(np.float32); a = src * np.array(mul, np.float32)
    return a * (1 - violet) + street(plate) * violet if violet else a


def path(s, P, wide, roll, seed=3, amp=.06, z=.1, n=2600, up=(0, 1, 0), **kw):
    """a ribbon along any line of points"""
    from scipy.interpolate import PchipInterpolator as F
    P = np.asarray(P, float); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    Q = np.stack([F(t, P[:, i])(np.linspace(0, t[-1], n)) for i in range(3)], 1); k = 90; q = np.exp(-np.linspace(-2.5, 2.5, 2 * k + 1) ** 2); q /= q.sum()
    Q = np.stack([np.convolve(np.pad(Q[:, i], k, 'reflect', reflect_type='odd'), q, 'valid') for i in range(3)], 1); Q = even(Q, n); u = np.linspace(0, 1, n)
    c = Cloth(Q, np.interp(u, *wide), np.interp(u, *roll), wave(amp, seed - 1), up=up); kw.setdefault('rim', .16); lk = look(c, seed, **kw); s.add(z, lambda: c.draw(s.can, s.cam, lk)); return c


def edge(s, c, u0, u1, th, cols=(FOAM, PALE), split=0.0, lead=.6, dz=.02, out=.0):
    """the outer edge of a ribbon as a blade: a cream crescent with a pale green one inside it"""
    a, b = int(u0 * (c.n - 1)), int(u1 * (c.n - 1)); O = c.S[a:b, 0] if np.linalg.norm(c.S[a:b, 0][:, [0, 2]], axis=1).mean() > np.linalg.norm(c.S[a:b, -1][:, [0, 2]], axis=1).mean() else c.S[a:b, -1]
    t = np.linspace(0, 1, b - a); f = np.where(t < lead, (t / lead) ** 1.2, ((1 - t) / (1 - lead)) ** .9); r = np.linalg.norm(O[:, [0, 2]], axis=1)[:, None]; n = np.stack([O[:, 0], 0 * t, O[:, 2]], 1) / r
    A, B, C = O + n * out, O + n * (out + th * f[:, None]), O + n * (out + th * .45 * f[:, None])
    z = O[:, 2] - split; k = [0] + list(np.where(np.diff(np.sign(z)) != 0)[0]) + [len(z) - 1]
    for i, j in zip(k[:-1], k[1:]):
        if j - i < 8: continue
        def f(i=i, j=j + 1):
            q = [s.cam.at(p[i:j])[0] for p in (A, B, C)]; band(s.can, q[1], q[0], cols[1], s.cam.line * .9); shape(s.can, np.vstack([q[1], q[2][::-1]]), cols[0], 0)
        s.add(O[(i + j) // 2, 2] + dz, f)


def fallen(s, n, x, z, fr, gap, mi=False, slant=.12, stuff='flesh', tint=(1, 1, 1), sun=None, turn=(0, 0), drop=(0, 0), pivot=None, size=1.0, horizontal=False, up=1, base=0, parts=None, deep=.3, sh=True, seed=1, cables=2, cut=None, **kw):
    """somebody who lies there in two parts: cut at the share fr of the drawing"""
    raw = load(n); a = raw.a[..., 3] > 128; ys, xs = np.where(a); x0, x1, y0, y1 = [v / U for v in (xs.min(), xs.max(), ys.min(), ys.max())]; x0 += raw.o[0]; x1 += raw.o[0]; y0 += raw.o[1]; y1 += raw.o[1]
    if horizontal:
        c = y0 + (y1 - y0) * fr; d = slant * (x1 - x0); p, q = (x0 - 8, c - d / 2), (x1 + 8, c + d / 2)
    else:
        c = x0 + (x1 - x0) * fr; d = slant * (y1 - y0); p, q = (c - d / 2, y0 - 8), (c + d / 2, y1 + 8)
    if cut: p, q = cut
    up = up if isinstance(up, tuple) else (up,); h = list(halves(lit(raw, s.cam.roll, mi, tint, *beam(sun, **kw)), p, q, .6))
    for i in (0, 1):
        ys, xs = np.where(h[i].a[..., 3] > 128); mx, my = (xs.min() + xs.max()) / 2 / U + raw.o[0], ys.max() / U + raw.o[1]; w = (xs.max() - xs.min()) / U / 144
        cx = (mx - (x0 + x1) / 2) / 144 * size * (-1 if mi else 1) + (gap if (i == 1) ^ mi else -gap) / 2 if not horizontal else (mx - (x0 + x1) / 2) / 144 * size * (-1 if mi else 1) + gap * (i - .5) * 2
        M = matrix(s.cam, (x + cx, drop[i], z), (mx, my), turn[i], mi, size)
        # what lies turned must touch the floor again
        a = np.stack([xs[::50] / U + raw.o[0], ys[::50] / U + raw.o[1]], 1) @ M[:, :2].T + M[:, 2]; low = a[:, 1].max(); want = s.cam.at(np.array([x + cx, drop[i], z]))[0][1]; M[1, 2] += want - low
        if sh: s.add(-8 + z * .01, lambda cx=cx, w=w: pool(s, x + cx, z, w * .62 * size + .1, .13, '0c0a18', .55))

        if i in up: h[i] = lid(h[i], raw, p, q, (1, -1)[i], stuff, deep, parts, seed + i, cables)
        s.add(z + base + i * .01, lambda i=i, M=M: put(s.can, h[i], M))


def hoop(s, x, y, rx, ry, a0, a1, w, col, ink=.8, z=0, al=1.0):
    """a stroke of wind that lies on the floor, thick to thin"""
    n = 90; q = np.linspace(0, 1, n); a = np.radians(a0 + (a1 - a0) * q); c = s.cam.at(np.array([x, y, 0]))[0]; u = s.cam.cell(0); r = math.radians(s.cam.roll); R = np.array([[math.cos(r), math.sin(r)], [-math.sin(r), math.cos(r)]])
    f = np.sin(np.pi * q ** 1.6) ** .9 * w; O = np.stack([np.cos(a) * rx, np.sin(a) * ry], 1); I = np.stack([np.cos(a) * (rx - f), np.sin(a) * (ry - f * .62)], 1)
    s.add(z, lambda: band(s.can, c + (O * u) @ R, c + (I * u) @ R, col, s.cam.line * ink, alpha=al))
