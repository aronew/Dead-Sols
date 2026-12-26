"""One picture of the storm: the street in its colours, the great ribbon, whoever hangs in it, and she."""
from light import *

RED = [('e03c31', 'a5232b', 'f77a5e'), ('8b1a23', '581019')]


def flows(L, seed, step=(1.6, 3.2)):
    r = np.random.default_rng(seed); out = []; s = 0.5
    while s < L:
        ln = r.uniform(2.6, 6.5); v0 = r.uniform(.12, .88); v1 = np.clip(v0 + r.uniform(-.45, .45), .08, .92)
        out.append((s, s + ln, v0, v1, r.uniform(-.10, .10), r.uniform(.05, .20), r.choice([-1, 1]), r.uniform(.7, 1.0) if r.random() < .75 else 0)); s += r.uniform(*step)
    return out


def folds(L, seed, step=(1.4, 4.2)):
    r = np.random.default_rng(seed); out = []; s = 0.8
    while s < L:
        out.append((s, int(r.random() < .5), r.uniform(.25, .7), r.uniform(1.0, 2.6) * r.choice([-1, 1]), r.uniform(-1, 1), r.uniform(.10, .35), 0)); s += r.uniform(*step)
    return out


def look(c, seed=3, **kw):
    r = np.random.default_rng(seed); ph = r.uniform(0, 6, 8)
    d = dict(col=RED, light=(0.35, 0.8, 0.5), cut=(-0.12, -0.05), flip=-1,
             band=lambda s: 0.05 + 0.10 * np.sin(s * 0.9 + ph[0]) + 0.08 * np.sin(s * 0.37 + ph[1]),
             gleam=lambda s: (0.78 + 0.08 * np.sin(s * .5 + ph[2]), 0.045 * np.clip(np.sin(s * 0.7 + ph[3]) - .1, 0, 1)),
             folds=folds(c.L[-1], seed), flows=flows(c.L[-1], seed + 50), tail=1.1, hem=0.045)
    d.update(kw); return d


def wave(a, seed):
    r = np.random.default_rng(seed); p = r.uniform(0, 6, 8)
    return lambda s, v: a * (np.sin(s * 1.25 + p[0] + 3.0 * v) * (0.4 + 0.6 * np.abs(2 * v - 1)) + 0.55 * np.sin(s * 2.7 + p[1] - 4.2 * v) * np.abs(2 * v - 1) ** 1.3)


def arcs(c, axisz):
    z = c.P[:, 2] - axisz; k = [0] + list(np.where(np.diff(np.sign(z)) != 0)[0]) + [c.n - 1]
    return [(a, b, c.P[(a + b) // 2, 2]) for a, b in zip(k[:-1], k[1:]) if b - a > 3]


_bg = {}


def street(plate='00.png', deep=1.0, tiger=.8):
    """the street as the storm sees it: everything falls into a few violets, the tiger stays as a pale green drawing"""
    if (plate, deep, tiger) in _bg:
        return _bg[(plate, deep, tiger)]
    src = np.array(Image.open(HERE + '/plates/' + plate).convert('RGB')).astype(np.float32)
    dark = ramp(src, [(0, '0b0a16'), (40, '141329'), (80, '262049'), (120, '3b3168'), (165, '5e4d8f'), (205, '8a76ac'), (255, 'cdb2cf')])
    g = np.clip((src[..., 1] - np.maximum(src[..., 0], src[..., 2]) - 14) / 40, 0, 1)
    yy, xx = np.mgrid[0:PH, 0:PW]
    zone = (yy < 645) & (xx > 1070) & (xx < 2760)
    T = np.array([(1178,158),(1200,196),(1235,170),(1290,130),(1350,95),(1405,80),(1470,90),(1530,112),(1600,118),(1700,110),(1800,95),(1860,92),(1930,105),(2000,140),(2060,190),(2130,250),(2200,300),(2260,330),(2340,335),(2400,300),(2410,250),(2400,210),(2420,190),(2445,205),(2445,250),(2420,300),(2370,335),(2290,343),(2220,335),(2140,290),(2060,240),(2035,225),(2050,290),(2080,330),(2143,370),(2143,455),(2080,455),(2060,400),(2000,360),(1900,290),(1885,390),(1810,392),(1790,385),(1745,330),(1700,360),(1620,390),(1610,430),(1590,500),(1565,545),(1565,572),(1440,572),(1450,545),(1500,530),(1515,480),(1500,400),(1440,350),(1420,400),(1340,440),(1290,470),(1250,520),(1235,572),(1118,572),(1120,540),(1150,515),(1200,480),(1250,420),(1290,380),(1300,330),(1240,370),(1200,405),(1160,385),(1145,330),(1140,280),(1160,220),(1185,190)], np.float32) * (2880 / 2576)
    m = np.zeros((PH, PW), np.uint8); cv2.fillPoly(m, [np.round(T).astype(np.int32)], 1); m = m.astype(np.float32); g = g * zone
    teal = ramp(src, [(0, '0c1626'), (70, '1c2f4c'), (110, '24505e'), (150, '2f7072'), (190, '4a9586'), (225, '86ccb0'), (255, 'b8ecd2')])
    a = (np.maximum(g, m * .9) * tiger)[..., None]
    _bg[(plate, deep, tiger)] = dark * (1 - a) + teal * a
    return _bg[(plate, deep, tiger)]


FLOOR = (1160, 1274)


def glow(img, mask, amount=1.0, warm=((0, '120a18'), (40, '26102a'), (80, '4a1a3c'), (120, '74264a'), (165, 'a83d52'), (205, 'd9685f'), (255, 'ffb49a'))):
    """the red light of the storm on what stands there: the same lightness in other colours"""
    r = ramp(img, warm); a = (mask * amount)[..., None]; return img * (1 - a) + r * a


def wetfloor(bg, x0=700, x1=2300, thr=96):
    """the wet floor shows the ribbon: its bright strokes turn red"""
    g = bg.copy(); y0, y1 = FLOOR; f = bg[y0:y1]; l = f @ np.array([.3, .59, .11], np.float32)
    xx = np.arange(PW)[None, :]; e = np.clip(1.15 - np.abs((xx - (x0 + x1) / 2) / ((x1 - x0) / 2)) ** 2, 0, 1)
    m = (l > thr - 26 * e) & (e > 0); r = ramp(f, [(0, '1a0d20'), (70, '6c1f35'), (110, 'b5322f'), (150, 'e8503f'), (255, 'ffa184')])
    g[y0:y1] = np.where(m[..., None], r, f); return g


def box(n):
    b = Image.open(PA + n + '.png').getbbox(); return ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)


def halves(P, p, q, gap=0):
    """a drawing cut along the line p-q (in its own pixels): what lies left of it, what lies right of it"""
    H, W = P.a.shape[:2]; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); xx = xx / U + P.o[0]; yy = yy / U + P.o[1]
    p, q = np.array(p, float), np.array(q, float); d = q - p; d /= np.linalg.norm(d)
    s = (xx - p[0]) * d[1] - (yy - p[1]) * d[0]; P = P.copy()
    k = np.clip((gap + 3.0 - np.abs(s)) * U * .7 + .5, 0, 1)[..., None]; P.a[..., :3] = P.a[..., :3] * (1 - k) + rgb(INK) * k
    A, B = P.copy(), P.copy()
    A.a[..., 3] *= np.clip((s - gap) * U + .5, 0, 1); B.a[..., 3] *= np.clip((-s - gap) * U + .5, 0, 1)
    return A, B


def face(can, M, im, p, q, stuff='flesh', deep=.22, line=2.0, parts=None):
    """the flat cut face along p-q: an ellipse for every stretch of the line that lies in the body. parts: what each stretch is made of"""
    p, q = np.array(p, float), np.array(q, float); n = 600; t = np.linspace(0, 1, n); P = p + (q - p) * t[:, None]
    G = im.a; X = (P - im.o) * U; ok = (X[:, 0] >= 0) & (X[:, 1] >= 0) & (X[:, 0] < G.shape[1]) & (X[:, 1] < G.shape[0])
    a = ok & (G[np.clip(X[:, 1].astype(int), 0, G.shape[0] - 1), np.clip(X[:, 0].astype(int), 0, G.shape[1] - 1), 3] > 128)
    e = np.flatnonzero(np.diff(np.r_[0, a.astype(int), 0])); L = np.linalg.norm(q - p); u = (q - p) / L; v = np.array([-u[1], u[0]])
    st = list(zip(e[::2], e[1::2]))
    if parts and isinstance(parts[0], tuple):          # stretches given by hand, as shares of the line
        st = [(int(s * n), int(z * n)) for s, z, _ in parts]; parts = [k for _, _, k in parts]
    for i, (s, z) in enumerate(st):
        kind = parts[i] if parts else stuff
        if (z - s) / n * L < 8 or kind is None:
            continue
        main, dark, light = {'flesh': ('c2202b', '7d0f1b', 'f08a78'), 'metal': ('444b57', '15171c', 'a9b8bb'), 'thing': ('bda584', None, None)}[kind]
        c = p + (q - p) * (s + z) / 2 / n; r = (z - s) / n * L / 2; w = np.linspace(0, 2 * math.pi, 60); dp = min(deep * r, 16) if kind != 'thing' else 5
        E = lambda k, o=(0, 0): (c[None] + np.outer(np.cos(w) * r * k + o[0] * r, u) + np.outer(np.sin(w) * dp * k + o[1] * dp, v)) @ M[:, :2].T + M[:, 2]
        shape(can, E(1), main, line)
        if dark: shape(can, E(.66, (.10, .12)), dark, 0)
        if light and kind == 'metal':
            shape(can, E(.20, (-.18, 0)), light, 0); shape(can, E(.13, (.35, .1)), 'c07a48', 0)
