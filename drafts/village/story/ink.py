"""ink.py: the painter of the picture sheet. It draws flat paint, ink and light, given in cells, as the game's camera sees them: 16 cells in
front of y = 0, its eye 3.38 above her feet, picture 23.1 x 13 cells. Open water is the game's own shader (game/src/water.gdshader) in numpy.

A Scene is a list of groups. Inside a group things are painted in the order they were given, groups from far to near by their key.
    with s.g(key, only=None, cull=None, fog=0):   only='water': seen only in the water. only='air': only above it. cull=(point, normal): only from that side
        s.poly(pts, colour, a)   s.line(pts, colour, w, a)   s.pic(rgba, x0, x1, z0, z1, y, a)   s.glow(x, y, z, r, colour, a)
    s.haze(y, z0, z1, colour, a)   s.water(z, far)
    View(cam, floor, px).picture(s, turned)"""
import math, functools
import numpy as np, cv2
FEET, HIGH, WIDE = 0.76, 13.0, 23.1
EYE = (FEET - .5) * HIGH
MIST = (66, 88, 112)
def rgb(h):
    if not isinstance(h, str): return tuple(h)
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def mix(a, b, t): a, b = rgb(a), rgb(b); return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))
def shade(c, k): return tuple(max(0., min(255., v * k)) for v in rgb(c))
def smooth(p, n=8):
    """a soft line through the points"""
    if len(p) < 3: return [tuple(q) for q in p]
    q = [tuple(2 * a - b for a, b in zip(p[0], p[1]))] + [tuple(v) for v in p] + [tuple(2 * a - b for a, b in zip(p[-1], p[-2]))]; out = []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        for i in range(n): t = i / n; out.append(tuple(.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3) for k in range(len(b))))
    return out + [tuple(p[-1])]

@functools.lru_cache(None)
def noise(w, h, cell, seed, octaves=3, stretch=1.0):
    """soft noise 0 to 1, w x h, wraps around sideways"""
    r = np.random.RandomState(seed); out = np.zeros((h, w), 'float32'); a, tot = 1.0, 0.0
    for o in range(octaves):
        nx, ny = max(2, int(w / (cell * stretch))), max(2, int(h / cell)); g = r.rand(ny + 3, nx).astype('float32'); g = np.concatenate([g[:, -1:], g, g[:, :3]], 1)
        o0 = int(round(w / nx)); big = cv2.resize(g, (int(round(w * (nx + 4) / nx)), int(h * (ny + 3) / ny)), interpolation=cv2.INTER_CUBIC)[:h, o0:o0 + w]; out += big * a; tot += a; a *= .5; cell = max(2, cell / 2)
    return np.clip(out / tot, 0, 1)

class Group:
    __slots__ = ('key', 'only', 'cull', 'fog', 'P', 'box', 'n')
class Scene:
    def __init__(s): s.groups, s.now, s.tint = [], None, None
    def g(s, key, only=None, cull=None, fog=0.0):
        class _:
            def __enter__(me):
                q = Group(); up = s.now; q.key, q.only, q.cull, q.fog, q.P, q.box, q.n = key, only or (up.only if up else None), cull, fog or (up.fog if up else 0.0), [], None, len(s.groups); s.groups.append(q); me.was, s.now = up, q; return q
            def __exit__(me, *a): s.now = me.was
        return _()
    def c(s, c): c = rgb(c); return mix(c, MIST, s.now.fog) if s.now.fog else c
    def poly(s, pts, c, a=1.0, add=False): s.now.P.append(('a' if add else 'p', pts, s.c(c), a))
    def line(s, pts, c, w=.05, a=1.0): s.now.P.append(('l', pts, s.c(c), w, a * (1 - .5 * s.now.fog)))
    def pic(s, im, x0, x1, z0, z1, y, a=1.0): s.now.P.append(('i', im, x0, x1, z0, z1, y, a))
    def glow(s, x, y, z, r, c, a=.5, flat=1.0):
        if s.now is None:
            with s.g(y): return s.glow(x, y, z, r, c, a, flat)
        s.now.P.append(('o', x, y, z, r, rgb(c), a, flat))
    def haze(s, y, z0, z1, c, a, seed=1, only=None, x0=None, x1=None, cut=.35):
        with s.g(y, only): s.now.P.append(('h', y, z0, z1, rgb(c), a, seed, x0, x1, cut))
    def water(s, z, far):
        with s.g(far): s.now.P.append(('w', z, far))

class View:
    def __init__(v, cam, floor, px=68, ss=2, far=1.0, wide=WIDE, high=HIGH, eye=None, look=None):
        v.cam, v.eye, v.px, v.ss, v.D = cam, floor + EYE if eye is None else eye, px * ss, ss, 16.0 * far
        v.W, v.H = int(round(wide * px)) * ss, int(round(high * px)) * ss; v.turned = False; v.far = far; v.tear = 1.0; v.smooth = look is not None; ox, oz = look or (0, 0); v.CX, v.CY = v.W / 2 - ox * v.px, v.H / 2 + oz * v.px
    def at(v, p, zw=None):
        x, y, z = p; z = 2 * zw - z if zw is not None else z; k = v.D / (v.D + y); return (v.CX + (x - v.cam) * k * v.px, v.CY - (z - v.eye) * k * v.px)
    def sky(v):
        """blue, long calm clouds. They stand very far away: half a cell for ten cells of her way"""
        a = np.linspace(0, 1, v.H, dtype='float32')[:, None]; stops = [np.array(rgb(q), 'float32') for q in ('#2b4059', '#38516e', '#486280', '#56718d')]
        t = np.clip(a * 3 * 1.15, 0, 2.999); i = t.astype(int); f = (t - i); base = np.array(stops)[i] * (1 - f[..., None]) + np.array(stops)[np.minimum(i + 1, 3)] * f[..., None]; im = np.repeat(base, v.W, 1)
        X = ((np.arange(v.W, dtype='float32') - v.CX) / v.px * 68 + v.cam * 5.0 + 900); Y = (np.arange(v.H, dtype='float32') - v.CY) / v.px * 68 * .8 - (v.eye - 3.38) * 6 + 330; X, Y = np.meshgrid(X, Y)
        w1, w2 = noise(1024, 1024, 128, 91, 3), noise(1024, 1024, 128, 92, 3); g = lambda n, a, b: cv2.remap(n, (a % 1024).astype('float32'), np.abs((b + 512) % 2046 - 1023).astype('float32'), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
        X2, Y2 = X * .30 + 90 * g(w1, X * .4, Y * .9 + 60), Y * 1.5 + 90 * g(w2, X * .4 + 300, Y * .9 + 60); m = g(noise(1024, 1024, 150, 5, 5), X2, Y2 + 90) * .8 + .2 * g(noise(1024, 1024, 60, 15, 4), X * .5, Y * 2.6)
        for lo, hi, c, k in ((.50, .57, '#4a6584', .60), (.585, .64, '#5a7594', .55), (.44, .36, '#2a3f58', .55)):
            t = np.clip((m - lo) / (hi - lo), 0, 1)[..., None] * k; im = im * (1 - t) + np.array(rgb(c), 'float32') * t
        return np.clip(im, 0, 255).astype('uint8')
    def render(v, sc, zw=None):
        im = v.sky(); im = im[::-1].copy() if zw is not None else im; W, H, CX, CY = v.W, v.H, v.CX, v.CY; eyez = v.eye if zw is None else 2 * zw - v.eye; not_here = 'water' if zw is None else 'air'; D, px, cam, eye = v.D, v.px, v.cam, v.eye; S = 8
        for g in sorted(sc.groups, key=lambda g: (-g.key, g.n)):
            if g.only == not_here or not g.P or g.key < 2.5 - D: continue
            if g.cull:
                (a, b, c), (nx, ny, nz) = g.cull
                if nx * (cam - a) + ny * (-D - b) + nz * (eyez - c) <= 0: continue
            if g.box is None:
                q = [p for e in g.P if e[0] in 'apl' for p in e[1]]; g.box = (min(p[0] for p in q), max(p[0] for p in q), max(p[1] for p in q), min(p[1] for p in q), len(q)) if q and all(e[0] in 'apl' for e in g.P) else ()
            if g.box:
                b = g.box; kf, kn = D / (D + b[2]), D / (D + max(b[3], 2 - D)); l = min((b[0] - cam) * kf, (b[0] - cam) * kn) * px + CX; r = max((b[1] - cam) * kf, (b[1] - cam) * kn) * px + CX
                if r < -20 or l > W + 20: continue
            for e in g.P:
                t = e[0]
                if t in 'apl':
                    p = e[1]
                    if zw is not None:
                        zs = [q[2] for q in p]
                        if max(zs) <= zw + .01: continue
                        if min(zs) < zw:
                            if t == 'l': p = [(x, y, max(z, zw)) for x, y, z in p]
                            else:
                                o = []
                                for i, a in enumerate(p):
                                    b = p[(i + 1) % len(p)]
                                    if a[2] >= zw: o.append(a)
                                    if (a[2] >= zw) != (b[2] >= zw): f = (zw - a[2]) / (b[2] - a[2]); o.append((a[0] + f * (b[0] - a[0]), a[1] + f * (b[1] - a[1]), zw))
                                p = o
                                if len(p) < 3: continue
                        w = [(CX + (x - cam) * D / (D + y) * px, CY - (2 * zw - z - eye) * D / (D + y) * px) for x, y, z in p]
                    else: w = [(CX + (x - cam) * D / (D + y) * px, CY - (z - eye) * D / (D + y) * px) for x, y, z in p]
                    xs = [q[0] for q in w]; ys = [q[1] for q in w]; a0, a1, b0, b1 = min(xs), max(xs), min(ys), max(ys)
                    if a1 < 0 or a0 > W or b1 < 0 or b0 > H: continue
                    q = np.array(w, 'float32')
                    if abs(q).max() > 30000: q = q.clip(-30000, 30000)
                    q = np.round(q * S).astype('int32'); c = e[2]
                    if t == 'l':
                        th = e[3] * px * D / (D + p[0][1]); al = e[4]
                        if th < .25: continue
                        if th < 1.4: al *= th / 1.4; th = 1
                        th = max(1, int(round(th)))
                        if al >= .97: cv2.polylines(im, [q], False, c, th, cv2.LINE_AA, 3); continue
                        x0, x1, y0, y1 = max(0, int(a0) - th - 2), min(W, int(a1) + th + 3), max(0, int(b0) - th - 2), min(H, int(b1) + th + 3)
                        if x1 <= x0 or y1 <= y0: continue
                        roi = im[y0:y1, x0:x1]; lay = roi.copy(); cv2.polylines(lay, [q - np.array([x0 * S, y0 * S], 'int32')], False, c, th, cv2.LINE_AA, 3); cv2.addWeighted(lay, al, roi, 1 - al, 0, roi); continue
                    if a1 - a0 < .4 and b1 - b0 < .4: continue
                    al = e[3]
                    if t == 'p' and al >= .99: cv2.fillPoly(im, [q], c, cv2.LINE_AA, 3); continue
                    x0, x1, y0, y1 = max(0, int(a0) - 1), min(W, int(a1) + 2), max(0, int(b0) - 1), min(H, int(b1) + 2)
                    if x1 <= x0 or y1 <= y0: continue
                    roi = im[y0:y1, x0:x1]; q = q - np.array([x0 * S, y0 * S], 'int32')
                    if t == 'p': lay = roi.copy(); cv2.fillPoly(lay, [q], c, cv2.LINE_AA, 3); cv2.addWeighted(lay, al, roi, 1 - al, 0, roi)
                    else: lay = np.zeros_like(roi); cv2.fillPoly(lay, [q], tuple(u * al for u in c), cv2.LINE_AA, 3); roi[:] = 255 - cv2.multiply(255 - roi, 255 - lay, scale=1 / 255)
                elif t == 'i':
                    _, pic, x0, x1, z0, z1, y, al = e
                    if zw is not None and z1 <= zw: continue
                    (a, b), (c, d) = v.at((x0, y, z1), zw), v.at((x1, y, z0), zw); w, h = c - a, abs(d - b); top = min(b, d)
                    if w < 1 or h < 1 or a > W or c < 0 or top > H or top + h < 0: continue
                    if zw is not None: pic = pic[::-1]
                    X0, X1, Y0, Y1 = max(0, int(a)), min(W, int(c) + 1), max(0, int(top)), min(H, int(top + h) + 1)
                    if X1 <= X0 or Y1 <= Y0: continue
                    kx, ky = pic.shape[1] / w, pic.shape[0] / h; M = np.float32([[kx, 0, (X0 + .5 - a) * kx - .5], [0, ky, (Y0 + .5 - top) * ky - .5]])
                    src = pic if kx < 1.6 else cv2.resize(pic, None, fx=1 / kx, fy=1 / ky, interpolation=cv2.INTER_AREA)
                    if kx >= 1.6: M = np.float32([[1, 0, X0 - a], [0, 1, Y0 - top]])
                    lay = cv2.warpAffine(src, M, (X1 - X0, Y1 - Y0), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderValue=(0, 0, 0, 0)); m = lay[..., 3:].astype('float32') / 255 * al
                    if zw is not None: zz = zw - v.eye; cut = int(CY - zz * D / (D + y) * px); m[:max(0, min(m.shape[0], cut - Y0))] = 0        # what stands under water does not show
                    roi = im[Y0:Y1, X0:X1]; roi[:] = (roi * (1 - m) + lay[..., :3] * m).astype('uint8')
                elif t == 'o':
                    _, x, y, z, r, c, al, flat = e
                    if zw is not None and z <= zw: continue
                    (a, b) = v.at((x, y, z), zw); R = r * D / (D + y) * px; X0, X1, Y0, Y1 = max(0, int(a - R)), min(W, int(a + R) + 1), max(0, int(b - R * flat)), min(H, int(b + R * flat) + 1)
                    if X1 <= X0 or Y1 <= Y0: continue
                    yy, xx = np.ogrid[Y0:Y1, X0:X1]; d = np.clip(1 - np.sqrt(((xx - a) / R) ** 2 + ((yy - b) / (R * flat)) ** 2), 0, 1).astype('float32'); m = (d * d * (3 - 2 * d) * al)[..., None]; roi = im[Y0:Y1, X0:X1]; roi[:] = (255 - (255 - roi.astype('float32')) * (1 - m * np.array(c, 'float32') / 255)).clip(0, 255).astype('uint8')
                elif t == 'h':
                    _, y, z0, z1, c, al, seed, xa, xb, cut = e; k = D / (D + y) * px; z = eye - (np.arange(H, dtype='float32') - CY) / k
                    if zw is not None: z = 2 * zw - z
                    x = cam + (np.arange(W, dtype='float32') - CX) / k; u = (x * 14 + seed * 311) % 2400; n = noise(2400, 128, 60, seed, 3, 3.2); lift = n[20][u.astype(int)] - .5
                    rows = np.where((z > z0 - 3 * (z1 - z0)) & (z < z1 + (z1 - z0)))[0]
                    if not len(rows): continue
                    a, b = rows[0], rows[-1] + 1; t_ = (z1 + lift[None] * (z1 - z0) * .9 - z[a:b, None]) / (z1 - z0); t_ = np.clip(t_, 0, 1); t_ = t_ * t_ * (3 - 2 * t_)
                    dn = min(2.2 * (z1 - z0), 1.1); low = np.clip((z[a:b, None] - (z0 - dn)) / dn, 0, 1) ** 1.5; v2 = np.clip(((z[a:b] - z0) * 9 + 64), 0, 127).astype(int); tex = n[v2][:, u.astype(int)]; t_ = t_ * low * al * np.clip(1 - cut + 2 * cut * (tex - .1), 0, 1.15)
                    if xa is not None: t_ = t_ * np.clip((x - xa) / 4, 0, 1) * np.clip((xb - x) / 4, 0, 1)
                    im[a:b] = (im[a:b] * (1 - t_[..., None]) + np.array(c, 'float32') * t_[..., None]).astype('uint8')
                elif t == 'w' and zw is None: v.pour(im, sc, e[1], e[2])
        return im
    # ------------------------------------------------ open water: the game's shader, line by line
    def pour(v, im, sc, zw, far):
        W, H, CX, CY, px, D = v.W, v.H, v.CX, v.CY, v.px, v.D; h = v.eye - zw
        if h <= .05: return
        top = int(math.ceil(CY + h * D / (D + far) * px))
        if top >= H: return
        top = max(top, 0); deep = v.render(sc, zw).astype('float32'); r = np.arange(top, H, dtype='float32') + .5; dist = h * D * px / (r - CY)                       # how far away the water lies at each row
        near16 = dist / (D / 16)                                                                          # as the game's camera would count it
        hsh = lambda n, seed: np.random.RandomState(seed).rand(8192).astype('float32')[(n.astype('int64') % 8192)]
        x = v.cam + (np.arange(W, dtype='float32') - CX)[None] / px * (dist[:, None] / D); Y = near16[:, None]; ns = noise(2400, 600, 14, 77, 1)
        def soft(a, b): return cv2.remap(ns, ((a * 14) % 2380).astype('float32'), ((b * 14) % 590).astype('float32'), cv2.INTER_LINEAR)
        n = -534.0 * np.power(Y, -.35); n = np.repeat(n, W, 1).astype('float32'); n = n + 1.6 * soft(x * 3.2 / Y + 7, n * .22 + 200); st = np.floor(n); st0 = st + 4000
        a, b = hsh(st0, 3) * 2 - 1, hsh(st0, 5) * 2 - 1; wave = np.sin(st * .62 + 3 * soft(st * .21, np.full_like(st, 2.))) * (.35 + .65 * soft(st * .13, np.full_like(st, 9.)))
        # the strokes swing together and flow into each other (calm water, plan.md chapter 5): an upright edge becomes one unbroken, gentle wave; one stroke in thirty breaks out a little
        f = n - st; f = f * f * (3 - 2 * f); w2 = np.sin((st + 1) * .62 + 3 * soft((st + 1) * .21, np.full_like(st, 2.))) * (.35 + .65 * soft((st + 1) * .13, np.full_like(st, 9.)))
        calm = (.10 + .10 * np.clip((Y - 9) / 30, 0, 1)) * v.tear; sx = (.085 * (wave * (1 - f) + w2 * f) + np.where(hsh(st0, 7) > .965, .09 * a, 0)) * calm * 2
        sy = .004 * b * v.tear; k = (.25 + .05 * Y / (1 + Y / 55)) * 16 / Y
        cc = np.repeat(np.arange(W, dtype='float32')[None], H - top, 0) - sx * k * px; rr = np.repeat(r[:, None] - .5, W, 1) + sy * k * px
        c = cv2.remap(deep, cc, rr, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); L = np.array([.3, .6, .1], 'float32') / 255; br = c @ L
        pull = (hsh(st0, 23) - .55) * .30 * (.55 + .018 * Y) * 16 / Y * px; l = cv2.remap(deep, cc, rr + pull, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); t = np.clip((l @ L - br - .14) / .08, 0, 1)[..., None]; c = c + (l - c) * t; br = c @ L
        base = np.array(rgb('#0b1e2b'), 'float32') * (.62 + .38 * np.clip((Y[..., None] - 10) / 22, 0, 1)).astype('float32'); bb = base @ L; much = .60 + .36 * np.clip((br - bb + .04) / .24, 0, 1); much = much * np.where(hsh(st0, 11) < .04, .82, 1); much = much * (1 - .22 * np.clip((h / Y - .15) / .45, 0, 1)) * (.70 + .30 * np.clip((Y - 10) / 12, 0, 1)); c = base + (c - base) * much[..., None]
        r1, r2 = hsh(st0, 13), hsh(st0, 17); g = x * 5.4 / Y + r1 * 9; here = hsh(np.floor(g) * 131 + st0 * 7 + 40, 19); lie, ac = g - np.floor(g), n - st                     # a few pale glints
        m = ((here > .93) & (lie > here - .80) & (lie < here - .80 + .5 * r2 + .10) & (ac > .25) & (ac < .72)); pale = np.array(rgb('#8ba4bd'), 'float32'); c = np.where(m[..., None], c + (pale - c) * .26, c)
        near = np.clip((17 - Y) / 3, 0, 1)                                                                # long lens-shaped strokes close to us, as in the reference picture
        g2 = noise(2400, 600, 30, 31, 2, 5.0); q = cv2.remap(g2, ((x * 60) % 2380).astype('float32'), np.repeat((Y * 95) % 590, W, 1).astype('float32'), cv2.INTER_LINEAR); t = (np.clip((q - .665) / .012, 0, 1) * near * .40)[..., None]; c = c + (np.array(rgb('#2f4b60'), 'float32') - c) * t
        im[top:] = np.clip(c, 0, 255).astype('uint8')
    def picture(v, sc, turned=False, glow=.40):
        im = v.render(sc); a = im.astype('float32'); mx, mn = a.max(2), a.min(2); hot = (np.clip((mx - 170) / 60, 0, 1) * np.clip((mx - mn - 40) / 70, 0, 1))[..., None]
        b = cv2.resize(a * hot, (v.W // 4, v.H // 4), interpolation=cv2.INTER_AREA); u = v.px / 4; soft = cv2.GaussianBlur(b, (0, 0), .10 * u) * .5 + cv2.GaussianBlur(b, (0, 0), .42 * u) * .7; soft = cv2.resize(soft, (v.W, v.H), interpolation=cv2.INTER_LINEAR)
        a = 255 - (255 - a) * (1 - np.clip(soft * glow / 255, 0, 1)); im = cv2.resize(a.clip(0, 255).astype('uint8'), (v.W // v.ss, v.H // v.ss), interpolation=cv2.INTER_AREA); return im[:, ::-1].copy() if turned else im
