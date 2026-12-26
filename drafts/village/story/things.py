"""things.py: what the river village is made of. Every thing is drawn in a frame (u along its front, v into the picture, z up), so a house can stand
at an angle to the river. Tones are the ones measured in the night reference (../measure.py)."""
import math, random
from ink import mix, shade, rgb, smooth
INK, DEEP = '#0c0a10', '#0c0d13'
WOOD, WOOD_L, WOOD_D, BEAM, BEAM_L = '#3a2f38', '#4b3d46', '#251f27', '#57434c', '#886e74'
DECK, DECK_L, DECK_F, DECK_E = '#7e6b6e', '#927d81', '#4d4049', '#b09ba0'
STONE, STONE_L, STONE_D, JOINT = '#5e5e68', '#77757f', '#3b3f49', '#13181b'
MOSS, MOSS_L, MOSS_D = '#3f4a35', '#5b6644', '#2a3329'
LEAF, LEAF_L, LEAF_D = '#4c6245', '#6d8456', '#22302c'
TILE, TILE_L, TILE_D, RIDGE, RIDGE_L = '#4e5970', '#6b768e', '#2c3242', '#7d8599', '#a5adbf'
PLASTER, PLASTER_L, PLASTER_D = '#7c7b86', '#908d97', '#565664'
RED, RED_L, RED_D, HOT = '#8d3a40', '#c74f43', '#4a2027', '#ffb27a'
LIT, LITH, LITD = '#ffb450', '#ffe0a0', '#c97e3c'
INDIGO, INDIGO_L, INDIGO_D, CHALK = '#263a72', '#3a5294', '#182448', '#9aa8c8'
SANDST = '#6e4c4a'; STRAW, STRAW_D = '#a58a66', '#6f5c49'; BAMBOO = '#857065'
WATER = -1.8

class Frame:
    """origin, angle of the front to the river (degrees; positive: its right end is farther away)"""
    def __init__(f, x=0, y=0, deg=0): f.x, f.y, a = x, y, math.radians(deg); f.c, f.s = math.cos(a), math.sin(a)
    def __call__(f, u, v, z): return (f.x + u * f.c - v * f.s, f.y + u * f.s + v * f.c, z)
    def n(f, u, v, z=0): return (u * f.c - v * f.s, u * f.s + v * f.c, z)                     # a direction
FLAT = Frame()
class Kit:
    def __init__(k, s): k.s, k.F, k.key, k.r, k.only, k.fog = s, FLAT, 0, random.Random(1), None, 0
    def at(k, F=None, key=None, seed=None, only=0, fog=None):
        class _:
            def __enter__(me):
                me.o = (k.F, k.key, k.r, k.only, k.fog); k.F = F or k.F; k.key = k.key if key is None else key; k.r = random.Random(seed) if seed is not None else k.r; k.only = k.only if only == 0 else only; k.fog = k.fog if fog is None else fog; return k
            def __exit__(me, *a): k.F, k.key, k.r, k.only, k.fog = me.o
        return _()
    def g(k, d=0, cull=None, only=None): return k.s.g(k.key + d, only or k.only, cull, k.fog)
    def P(k, u, v, z): return k.F(u, v, z)
    # ---- plain shapes
    def f(k, u0, u1, z0, z1, v, c, a=1.0): F = k.F; k.s.poly([F(u0, v, z0), F(u1, v, z0), F(u1, v, z1), F(u0, v, z1)], c, a)
    def q(k, pts, c, a=1.0, ink=0): p = [k.F(*q) for q in pts]; k.s.poly(p, c, a); ink and k.s.line(p + p[:1], INK, ink)
    def l(k, pts, c, w=.05, a=1.0): k.s.line([k.F(*q) for q in pts], c, w, a)
    def fr(k, u0, u1, z0, z1, v, w=.05, c=INK): k.l([(u0, v, z0), (u1, v, z0), (u1, v, z1), (u0, v, z1), (u0, v, z0)], c, w)
    # ---- wood
    def beam(k, u0, u1, z0, z1, v, c=BEAM, ink=.05, grain=1.0, light=True):
        """a squared timber seen from the front, grain along its longer side"""
        r = k.r; c = shade(c, r.uniform(.93, 1.07)); k.f(u0, u1, z0, z1, v, c); W, H = u1 - u0, z1 - z0; up = H > W; L, T = (H, W) if up else (W, H)
        pt = (lambda a, b: (u0 + b, v, z0 + a)) if up else (lambda a, b: (u0 + a, v, z0 + b))
        if light:
            if up: k.f(u0, u0 + T * .22, z0, z1, v, shade(c, 1.16)); k.f(u1 - T * .2, u1, z0, z1, v, shade(c, .8))
            else: k.f(u0, u1, z1 - T * .24, z1, v, shade(c, 1.22)); k.f(u0, u1, z0, z0 + T * .2, v, shade(c, .8))
        for i in range(int(L * T * 7 * grain) + (2 if grain else 0)):
            a = r.uniform(0, L); b = r.uniform(.12, .88) * T; e = min(L, a + r.uniform(.15, .8)); m = r.uniform(-.02, .02); k.l([pt(a, b), pt((a + e) / 2, b + m), pt(e, b)], shade(c, r.choice((.55, .62, .7, 1.25))), r.uniform(.012, .028))
        if ink: k.fr(u0, u1, z0, z1, v, ink)
    def timber(k, a, b, w, c=BEAM, side=.0, ink=.045, grain=1.0):
        """a pole or brace from point a to point b (u, v, z), w thick, seen from the front"""
        r = k.r; (u0, v0, z0), (u1, v1, z1) = a, b; d = math.hypot(u1 - u0, z1 - z0) or 1; nu, nz = -(z1 - z0) / d * w / 2, (u1 - u0) / d * w / 2; c = shade(c, r.uniform(.92, 1.08))
        at = lambda t, o: (u0 + (u1 - u0) * t + nu * o, v0 + (v1 - v0) * t, z0 + (z1 - z0) * t + nz * o)
        s = 1 if nu < 0 else -1; k.q([at(0, -1), at(1, -1), at(1, 1), at(0, 1)], c); k.q([at(0, s), at(1, s), at(1, s * .5), at(0, s * .5)], shade(c, 1.2)); k.q([at(0, -s), at(1, -s), at(1, -s * .55), at(0, -s * .55)], shade(c, .74))
        for i in range(int(d * w * 9 * grain) + (2 if grain else 0)): t = r.uniform(0, .9); e = min(1, t + r.uniform(.08, .5) / d); o = r.uniform(-.7, .7); k.l([at(t, o), at(e, o + r.uniform(-.1, .1))], shade(c, r.choice((.55, .66, 1.28))), r.uniform(.012, .026))
        if ink: k.l([at(0, -1), at(1, -1), at(1, 1), at(0, 1), at(0, -1)], INK, ink)
    def boards(k, u0, u1, z0, z1, v, c=WOOD, step=.42, ink=.03, flat=False):
        """a wall of upright boards (flat: lying ones)"""
        r = k.r; L, H = (z1 - z0, u1 - u0) if flat else (u1 - u0, z1 - z0); n = max(1, int(round(L / step))); k.f(u0, u1, z0, z1, v, shade(c, .5)); a = 0
        for i in range(n):
            b = L * (i + 1) / n + (r.uniform(-.06, .06) if i < n - 1 else 0); t = shade(c, r.uniform(.82, 1.14)); q = (lambda p, o: (u0 + o, v, z0 + p)) if flat else (lambda p, o: (u0 + p, v, z0 + o))
            k.q([q(a + ink / 2, 0), q(b - ink / 2, 0), q(b - ink / 2, H), q(a + ink / 2, H)], t); k.l([q(a + ink, .02), q(a + ink, H - .02)], shade(t, 1.24), .02, .8)
            for j in range(int(H * 1.1)): h = r.uniform(0, H * .9); o = r.uniform(a + .06, max(a + .07, b - .06)); k.l([q(o, h), q(o + r.uniform(-.015, .015), min(H, h + r.uniform(.12, .7)))], shade(t, r.choice((.6, .7, 1.2))), .016, .9)
            a = b
    def rail(k, u0, u1, z, v, h=1.2, c=BEAM, step=.3, d=0, posts=()):
        """the railing of a gallery"""
        r = k.r; n = max(1, int(round((u1 - u0) / step)))
        for i in range(n + 1): u = u0 + (u1 - u0) * i / n; w = .055; k.f(u - w, u + w, z + .1, z + h, v, shade(c, r.uniform(.72, .9))); k.f(u - w, u - w + .035, z + .1, z + h, v, shade(c, 1.08)); k.l([(u + w, v, z + .1), (u + w, v, z + h)], INK, .024)
        k.beam(u0 - .06, u1 + .06, z + .14, z + .27, v - .02, c, .032, .5); k.beam(u0 - .06, u1 + .06, z + h * .74, z + h * .74 + .1, v - .02, c, .03, .4); k.beam(u0 - .1, u1 + .1, z + h - .02, z + h + .16, v - .04, shade(c, 1.08), .04, .6)
        for u in posts: k.beam(u - .13, u + .13, z - .25, z + h + .32, v - .06, shade(c, 1.05), .045); k.beam(u - .16, u + .16, z + h + .28, z + h + .42, v - .07, shade(c, 1.15), .035, 0)
    def moss(k, u0, u1, z0, z1, v, thick=.3, a=1.0, c=MOSS):
        """a green edge that climbs from below"""
        r = k.r; n = max(3, int((u1 - u0) / .09)); top = [(u0 + (u1 - u0) * i / n, v, z0 + (z1 - z0) * (.45 + .55 * r.random())) for i in range(n + 1)]
        k.q([(u0, v, z0)] + top + [(u1, v, z0)], c, a)
        for i in range(int((u1 - u0) * 9) + 2): u, z = r.uniform(u0, u1), r.uniform(z0, z0 + (z1 - z0) * .85); q = r.uniform(.03, .08); k.q([(u + q * math.cos(j * 1.05) * r.uniform(.7, 1.2), v, z + q * .8 * math.sin(j * 1.05)) for j in range(6)], r.choice((MOSS_L, MOSS_D, MOSS_L)), a * .9)
    def post(k, u, v, z0, z1, w=.6, c='#665660', lean=0.0, foot=True, ink=.055, side=.0):
        """a pile that stands in the water, green at its foot"""
        r = k.r; at = lambda t, o: (u + o + lean * (1 - t), v, z0 + (z1 - z0) * t); h = z1 - z0; c = shade(c, r.uniform(.94, 1.08))
        k.q([at(0, -w / 2), at(0, w / 2), at(1, w / 2), at(1, -w / 2)], c); k.q([at(0, -w / 2), at(0, -w * .32), at(1, -w * .32), at(1, -w / 2)], shade(c, 1.2)); k.q([at(0, w * .3), at(0, w / 2), at(1, w / 2), at(1, w * .3)], shade(c, .72))
        for i in range(int(h * w * 11) + 2): t = r.uniform(0, .92); o = r.uniform(-.42, .42) * w; k.l([at(t, o), at(min(1, t + r.uniform(.1, .5) / h), o + r.uniform(-.02, .02))], shade(c, r.choice((.5, .6, .7, 1.25))), r.uniform(.014, .032))
        if foot:
            m = min(.5, h * .4) / h; k.q([at(0, -w / 2), at(0, w / 2), at(m * 1.5, w / 2), at(m * 1.7, 0), at(m * 1.4, -w / 2)], '#2c2a2e', .45); n = 7; tp = [at(m * (.45 + .6 * r.random()), -w / 2 + w * i / n) for i in range(n + 1)]; k.q([at(0, -w / 2)] + tp + [at(0, w / 2)], MOSS)
            for i in range(6): t, o = r.uniform(0, m * .8), r.uniform(-.45, .4) * w; q = r.uniform(.04, .09); a, b, d = at(t, o); k.q([(a + q * math.cos(j * 1.05), b, d + q * .7 * math.sin(j * 1.05)) for j in range(6)], r.choice((MOSS_L, MOSS_D)))
        k.l([at(0, -w / 2), at(1, -w / 2)], INK, ink); k.l([at(0, w / 2), at(1, w / 2)], INK, ink)
        if foot: k.ripple(u + lean, v, w * .9)
    def ripple(k, u, v, w, a=.5):
        """the pale line where something stands in the water"""
        r = k.r; k.l([(u - w, v - .06, WATER), (u - w * .2, v - .08, WATER - .02), (u + w, v - .06, WATER)], '#6f8ca6', .03, a); k.l([(u - w * 1.5, v - .3, WATER), (u + w * r.uniform(.2, 1.2), v - .3, WATER)], '#5a7790', .022, a * .6)
    # ---- stone, plants
    def stone(k, u0, u1, z0, z1, v, course=.62, c=STONE, moss=.25, gap=.05, ink=.05, dark=0, long=1.0):
        """rough courses of rounded blocks"""
        r = k.r; n = max(1, int(round((z1 - z0) / course))); k.f(u0, u1, z0, z1, v, JOINT); zs = [z0 + (z1 - z0) * i / n + (r.uniform(-.05, .05) if 0 < i < n else 0) for i in range(n + 1)]
        for i in range(n):
            a, b = zs[i], zs[i + 1]; u = u0
            while u < u1 - .02:
                w = r.uniform(.6, 1.5) * course * 1.35 * long; e = u + w
                if u1 - e < .35 * course: e = u1
                t = shade(r.choice((c, c, mix(c, STONE_L, .5), mix(c, STONE_D, .55), mix(c, '#4a4d50', .5))), r.uniform(.92, 1.1) * (1 - dark)); g = gap / 2; q = min(.13, (b - a) * .25, (e - u) * .25) * r.uniform(.6, 1.2)
                p = [(u + g + q, v, a + g), (e - g - q, v, a + g), (e - g, v, a + g + q), (e - g, v, b - g - q), (e - g - q, v, b - g), (u + g + q, v, b - g), (u + g, v, b - g - q), (u + g, v, a + g + q)]
                k.q(p, t); k.q([(u + g + q, v, b - g), (e - g - q, v, b - g), (e - g - q * 1.4, v, b - g - .07), (u + g + q * 1.4, v, b - g - .07)], shade(t, 1.22)); k.q([(u + g + q, v, a + g), (e - g - q, v, a + g), (e - g, v, a + g + q), (e - g - .02, v, a + g + .09), (u + g + .02, v, a + g + .09), (u + g, v, a + g + q)], shade(t, .76))
                for j in range(int((e - u) * (b - a) * 5)):                                      # stains and pores
                    x, z = r.uniform(u + .1, max(u + .11, e - .1)), r.uniform(a + .1, max(a + .11, b - .1)); m = r.uniform(.03, .13); k.q([(x + m * math.cos(h * .9) * r.uniform(.6, 1.3), v, z + m * .7 * math.sin(h * .9)) for h in range(7)], shade(t, r.choice((.84, .88, 1.1))), .8)
                if r.random() < .35: x = r.uniform(u + .1, max(u + .11, e - .15)); k.l([(x, v, b - g - .02), (x + r.uniform(-.06, .06), v, b - g - .14), (x + r.uniform(-.1, .1), v, b - g - r.uniform(.2, .3))], INK, .018, .8)
                if r.random() < moss * (1.7 - 1.4 * i / n): k.moss(u + g + .02, e - g - .02, a + g, a + g + (b - a) * r.uniform(.3, .85), v, a=.92)
                u = e
        if ink: k.fr(u0, u1, z0, z1, v, ink)
    def slabs(k, u0, u1, v0, v1, z, step=.9, c=DECK, joint=.045, wob=.06, rows=1, up=None):
        """a floor seen from above: planks or slabs that run into the picture. up(u): its height if it slopes"""
        r = k.r; up = up or (lambda u: z); n = max(1, int(round((u1 - u0) / step))); us = [u0 + (u1 - u0) * i / n + (r.uniform(-.1, .1) * step if 0 < i < n else 0) for i in range(n + 1)]; j = [r.uniform(-1, 1) * wob for _ in us]
        k.q([(u, v0, up(u)) for u in us] + [(u, v1, up(u)) for u in us[::-1]], shade(c, .30))
        for i in range(n):
            a, b = us[i], us[i + 1]
            for m in range(rows):
                p0, p1 = v0 + (v1 - v0) * m / rows, v0 + (v1 - v0) * (m + 1) / rows - (joint if m < rows - 1 else 0); t = shade(c, r.uniform(.88, 1.1)); q = joint / 2
                k.q([(a + q, p0, up(a)), (b - q, p0, up(b)), (b - q + j[i + 1], p1, up(b)), (a + q + j[i], p1, up(a))], t)
                for h in range(3): u = r.uniform(a + .08, b - .08); w0 = r.uniform(p0, p1); k.l([(u, w0, up(u)), (u + r.uniform(-.03, .03), min(p1, w0 + r.uniform(.3, 1.1)), up(u))], shade(t, r.choice((.72, 1.14, .8))), .02, .9)
                k.l([(a + q, p0, up(a)), (b - q, p0, up(b))], shade(t, 1.30), .045)
    def deck(k, u0, u1, z, v0=-1.5, v1=1.5, th=.32, step=.78, c=DECK, front=DECK_F, top=None):
        """thick planks across the way, as in the reference picture: worn tops, dark joints, chipped front ends"""
        r = k.r; n = max(1, int(round((u1 - u0) / step))); us = [u0 + (u1 - u0) * i / n + (r.uniform(-.09, .09) if 0 < i < n else 0) for i in range(n + 1)]
        with k.s.g(max(.9, v1 - .15) if top is None else top, k.only, (k.F(0, 0, z), (0, 0, 1)), k.fog): k.slabs2(us, v0, v1, z, c)                 # painted before her: she stands on it
        with k.g(.02, cull=(k.F(0, 0, z - th), (0, 0, -1))): k.q([(u0, v0, z - th), (u1, v0, z - th), (u1, v1, z - th), (u0, v1, z - th)], '#1a161d'); [k.l([(u, v0, z - th), (u, v1, z - th)], '#0d0b10', .05) for u in us]
        with k.g(0):
            k.f(u0, u1, z - th, z, v0, INK)
            for a, b in zip(us, us[1:]):
                t = shade(front, r.uniform(.92, 1.16)); g = .02; h = th - r.uniform(0, .025); k.q([(a + g + .03, v0 - .01, z - h), (b - g - .03, v0 - .01, z - h), (b - g, v0 - .01, z - h + .04), (b - g, v0 - .01, z - .05), (b - g - .04, v0 - .01, z - .01), (a + g + .04, v0 - .01, z - .01), (a + g, v0 - .01, z - .05), (a + g, v0 - .01, z - h + .04)], t)
                k.f(a + g + .03, b - g - .03, z - .05, z - .01, v0 - .012, DECK_E, .75)
                for i in range(4): u = r.uniform(a + .06, b - .2); h = r.uniform(z - th * .8, z - .08); k.l([(u, v0 - .013, h), (u + r.uniform(.08, .3), v0 - .013, h + r.uniform(-.01, .01))], shade(t, r.choice((.55, .62, 1.25))), .018)
            k.l([(u0, v0 - .014, z - th), (u1, v0 - .014, z - th)], INK, .06); k.l([(u0, v1, z), (u1, v1, z)], INK, .05)
    def slabs2(k, us, v0, v1, z, c):
        r = k.r; j = [r.uniform(-.12, .12) for _ in us]; k.q([(us[0], v0, z), (us[-1], v0, z), (us[-1], v1, z), (us[0], v1, z)], INK)
        for i in range(len(us) - 1):
            a, b = us[i], us[i + 1]; t = shade(c, r.uniform(.90, 1.1)); q = .018; k.q([(a + q, v0, z), (b - q, v0, z), (b - q + j[i + 1], v1, z), (a + q + j[i], v1, z)], t); m = r.uniform(.25, .7); k.q([(a + q, v0, z), (a + (b - a) * m, v0, z), (a + (b - a) * m * .8 + j[i], v1, z), (a + q + j[i], v1, z)], shade(t, 1.07))
            for h in range(4): u = r.uniform(a + .06, b - .06); w0 = r.uniform(v0, v1 - .2); k.l([(u, w0, z), (u + r.uniform(-.04, .04), min(v1, w0 + r.uniform(.3, 1.4)), z)], shade(t, r.choice((.66, .74, 1.16))), .02)
    def leaf(k, u, v, z, a, n, c, ink=.022):
        ca, sa = math.cos(a), math.sin(a); p = [(0, 0), (.28, .30), (.62, .30), (1, 0), (.62, -.30), (.28, -.30)]; q = [(u + n * (x * ca - y * sa * .9), v, z + n * (x * sa + y * ca * .9)) for x, y in p]; k.q(q, c); k.l([(u, v, z), (u + n * .8 * ca, v, z + n * .8 * sa)], shade(c, .7), .014, .8); ink and k.l(q + q[:1], '#121a18', ink)
    def bush(k, u, v, z, ru, rz, n=26, size=.3, seed=None, tones=(LEAF_D, LEAF, LEAF_L), up=False):
        """leaves with a dark heart: ivy on a wall, a fern on a step (up)"""
        r = random.Random(seed) if seed is not None else k.r
        for i in range(max(4, n // 4)): a = r.uniform(0, 6.3); d = r.random() ** .5 * .7; q = min(ru, rz) * r.uniform(.3, .5); x, y = u + ru * d * math.cos(a), z + rz * d * math.sin(a) + (rz * .4 if up else 0); k.q([(x + q * math.cos(h * .8) * r.uniform(.8, 1.2), v, y + q * math.sin(h * .8)) for h in range(8)], shade(tones[0], .62))
        for i in range(n):
            t = i / n; d = r.random() ** .5
            if up: a = r.uniform(.35, 2.8); x, y = u + ru * d * math.cos(a), z + rz * d * math.sin(a); b = a + r.uniform(-.5, .5)
            else: a = r.uniform(0, 6.3); x, y = u + ru * d * math.cos(a), z + rz * d * math.sin(a); b = r.uniform(-2.6, .4)
            k.leaf(x, v - .01, y, b, size * r.uniform(.7, 1.25), mix(tones[0] if t < .35 else tones[1] if t < .75 else tones[2], tones[1], r.uniform(0, .4)))
    def grass(k, u, v, z, w, h, n=14, c=LEAF, seed=None):
        r = random.Random(seed) if seed is not None else k.r
        for i in range(n): x = u + r.uniform(-w, w); b = r.uniform(-.35, .35) * h; e = h * r.uniform(.6, 1.1); k.q([(x - .03, v, z), (x + .03, v, z), (x + b * .4 + .02, v, z + e * .6), (x + b, v, z + e)], shade(c, r.uniform(.6, 1.15)))
    # ---- roofs
    def tiles(k, A, B, C, D, rows=8, cols=14, sag=.25, lift=.0, c=TILE, ink=.028, cap=True, vary=1.0):
        """a slope of loose clay tiles, laid in rows that run down the slope: every row a chain of half-round tiles with a dark gutter beside it. A left and B right end of
        its eaves, C right and D left end of its ridge (u, v, z)"""
        r = k.r
        def at(a, t):                                                                              # a along, t from the ridge (0) down to the eaves (1)
            L = [D[i] + (A[i] - D[i]) * t for i in range(3)]; R = [C[i] + (B[i] - C[i]) * t for i in range(3)]; p = [L[i] + (R[i] - L[i]) * a for i in range(3)]; p[2] += -sag * math.sin(math.pi * t) + lift * abs(2 * a - 1) ** 7 * t * t; return tuple(p)
        k.q([at(i / 12, 1) for i in range(13)] + [at(1, 1 - i / 6) for i in range(7)] + [at(1 - i / 12, 0) for i in range(13)] + [at(0, i / 6) for i in range(7)], shade(c, .34)); g = .11
        for i in range(cols):
            a0, a1 = (i + g * .5) / cols, (i + 1 - g * .5) / cols; w = a1 - a0; off = r.uniform(0, .75); tone = r.uniform(.93, 1.07); ts = [0.0] + [min(1, (j + off + r.uniform(-.08, .08)) / rows) for j in range(1 if off > .3 else 1, rows) if (j + off) / rows < .97] + [1.0]; ts = [ts[0]] + [q for q in ts[1:] if q > .2 / rows]
            for t0, t1 in list(zip(ts, ts[1:]))[::-1]:                                                # from the eaves up: each tile lies over the one below it
                t = shade(c, tone * r.uniform(.86, 1.16) ** vary); t = mix(t, TILE_L, .30) if r.random() < .12 else t; e = min(1.012, t1 + .10 / rows); dt = .30 / rows; low = [(0, 0), (.18, .55), (.5, 1), (.82, .55), (1, 0)]; edge = [at(a0 + w * q, min(1.02, e + dt * h - dt * .4)) for q, h in low]
                k.q([at(a0, t0), *edge, at(a1, t0)], t); k.q([at(a0 + w * .66, t0), at(a0 + w * .72, e), at(a1, e - dt * .4), at(a1, t0)], shade(t, .74)); k.q([at(a0 + w * .14, t0 + (e - t0) * .30), at(a0 + w * .16, e - dt * .2), at(a0 + w * .40, e + dt * .15), at(a0 + w * .36, t0 + (e - t0) * .30)], shade(t, 1.26), .85); k.q([at(a0, t0), at(a0, t0 + (e - t0) * .22), at(a1, t0 + (e - t0) * .22), at(a1, t0)], shade(t, .62), .7)
                if ink: k.l(edge, '#0f131d', ink)
        if cap:                                                                                    # the round pale ends of the lowest tiles
            p = []; n = cols
            for i in range(n):
                for q, h in ((.02, .03), (.2, -.07), (.5, -.12), (.8, -.07), (.98, .03)): x = at((i + q) / n, 1); p.append((x[0], x[1] - .02, x[2] + h))
            top = [(x[0], x[1] - .02, x[2] + .10) for x in (at(1 - i / 12, 1) for i in range(13))]; k.q(p + top, mix(TILE_L, RIDGE, .25)); k.l(p, INK, ink * 1.7 if ink else .04)
        return at
    def ridge(k, L, R_, h=.2, curl=.7, ink=.045, c=RIDGE, ends=(1, 1), joints=True, tip=.75):
        """the pale top of a roof with its ends turned up"""
        (a, v, z), (b, v2, z2) = L, R_; n = 10; path = []
        if ends[0]: path += [(a - .55 * curl, v, z + tip * curl), (a - .50 * curl, v, z + .38 * curl), (a - .22 * curl, v, z + .07 * curl)]
        path += [(a + (b - a) * i / n, v + (v2 - v) * i / n, z + (z2 - z) * i / n - .06 * math.sin(math.pi * i / n) * curl) for i in range(n + 1)]
        if ends[1]: path += [(b + .22 * curl, v2, z2 + .07 * curl), (b + .50 * curl, v2, z2 + .38 * curl), (b + .55 * curl, v2, z2 + tip * curl)]
        p = smooth(path, 5); m = len(p); lo, hi = [], []
        for i, q in enumerate(p):
            e = p[min(m - 1, i + 1)]; o = p[max(0, i - 1)]; du, dz = e[0] - o[0], e[2] - o[2]; d = math.hypot(du, dz) or 1; w = h * (1 if not ((ends[0] and i < 12) or (ends[1] and i > m - 13)) else .35 + .65 * min(1, (i if i < m / 2 else m - 1 - i) / 12)); lo.append((q[0], q[1] - .03, q[2])); hi.append((q[0] - dz / d * w, q[1] - .03, q[2] + du / d * w))
        k.q(lo + hi[::-1], c); mid = [tuple((x + 2 * y) / 3 for x, y in zip(e, f)) for e, f in zip(lo, hi)]; k.q(mid + hi[::-1], RIDGE_L if c == RIDGE else shade(c, 1.3)); k.l(lo + hi[::-1] + lo[:1], INK, ink); k.l(mid, shade(c, .55), ink * .6)
        if joints:
            for i in range(0, m, 5): k.l([lo[i], hi[i]], INK, ink * .7)
    def under(k, u0, u1, v0, z0, v1, z1, c=BEAM, th=.2, rafters=0):
        """the board under the eaves with the ends of the rafters"""
        k.q([(u0, v0, z0), (u1, v0, z0), (u1, v1, z1), (u0, v1, z1)], DEEP); n = rafters or int((u1 - u0) / .85)
        for i in range(n + 1): u = u0 + .15 + (u1 - u0 - .3) * i / n; k.q([(u - .07, v0, z0 - .02), (u + .07, v0, z0 - .02), (u + .07, v1, z1), (u - .07, v1, z1)], shade(c, .55))
        k.beam(u0, u1, z0 - th, z0, v0, c, .045, .6)
    # ---- light, small things
    def lantern(k, u, v, z, h=1.0, lit=.7, only=None, glow=True, d=0, tassel=True):
        """a red paper lantern. z: where it hangs from. lit 0: cold, .6: the dull ones of the picture, 1: burning"""
        r = h * .36; cz = z - .22 * h; bot = cz - h; body = lambda q: [(u + q * r * x, v, cz - h * y) for x, y in ((-.62, 0), (.62, 0), (.93, .12), (1, .32), (1, .68), (.93, .88), (.62, 1), (-.62, 1), (-.93, .88), (-1, .68), (-1, .32), (-.93, .12))]; c = mix(RED_D, RED, min(1, lit * 1.5)); hot = mix(c, RED_L, lit)
        with k.g(d, only=only):
            k.l([(u, v, z + .06), (u, v, cz + .1 * h)], INK, .05 * h + .01); k.f(u - r * .5, u + r * .5, cz - .02 * h, cz + .09 * h, v, shade(c, .8)); k.f(u - r * .5, u + r * .5, bot - .09 * h, bot + .02 * h, v, shade(c, .7)); k.q(body(1), c)
            if lit > 0:
                k.q([(u + r * .86 * x, v - .001, cz - h * y) for x, y in ((-.6, .3), (-.3, .18), (.3, .18), (.6, .3), (.8, .55), (.7, .86), (.3, .95), (-.3, .95), (-.7, .86), (-.8, .55))], hot, .5 + .3 * lit); k.q([(u + r * .6 * math.cos(i * .52), v - .002, cz - h * .72 + h * .2 * math.sin(i * .52)) for i in range(12)], mix(hot, HOT, .35 + .3 * lit), .8)
            for q in (-.62, -.25, .25, .62): k.l([(u + q * r * .8, v - .003, cz - .01), (u + q * r * 1.12, v - .003, cz - h * .3), (u + q * r * 1.12, v - .003, cz - h * .7), (u + q * r * .8, v - .003, bot + .01)], shade(c, .62), .022 * h, .85)
            if lit > 0: k.f(u - .075 * h, u + .075 * h, bot + .2 * h, bot + .32 * h, v - .004, mix(HOT, LITH, lit))
            k.fr(u - r * .5, u + r * .5, cz - .02 * h, cz + .09 * h, v - .004, .03 * h + .008); k.fr(u - r * .5, u + r * .5, bot - .09 * h, bot + .02 * h, v - .004, .03 * h + .008); b = body(1); k.l(b + b[:1], INK, .04 * h + .008)
            if tassel: k.l([(u, v, bot - .09 * h), (u, v, bot - .2 * h)], c, .05 * h); k.q([(u - .035 * h, v, bot - .2 * h), (u + .035 * h, v, bot - .2 * h), (u + .08 * h, v, bot - .55 * h), (u - .08 * h, v, bot - .55 * h)], hot); k.l([(u - .08 * h, v, bot - .55 * h), (u - .035 * h, v, bot - .2 * h), (u + .035 * h, v, bot - .2 * h), (u + .08 * h, v, bot - .55 * h)], INK, .022)
            if lit > 0 and glow: x, y, w = k.F(u, v, cz - h * .62); k.s.glow(x, y - .1, w, h * 2.1, '#ff7a4a', .10 + .40 * max(0, lit - .4)); k.s.glow(x, y - .1, w, h * .8, '#ff8a4a', .04 + .5 * lit * lit)
    def window(k, u0, u1, z0, z1, v, nu=3, nz=3, c=BEAM, lit='water', d=0, warm=1.0, frame=.12):
        """a lattice window: dark over the water, lit in it (lit: 'water', True or None)"""
        pane = lambda hot: (k.f(u0, u1, z0, z1, v, mix('#5a3a28', LIT, warm)), k.f(u0, u1, z0, z0 + (z1 - z0) * .55, v - .001, mix(LIT, LITH, .35), .8 * warm)) if hot else (k.f(u0, u1, z0, z1, v, '#1b1e27'), k.q([(u0 + (u1 - u0) * .1, v - .001, z0), (u0 + (u1 - u0) * .42, v - .001, z0), (u0 + (u1 - u0) * .85, v - .001, z1), (u0 + (u1 - u0) * .55, v - .001, z1)], '#2d3340', .8))
        if lit == 'water' and k.only is None:
            with k.g(d, only='air'): pane(False)
            with k.g(d, only='water'):
                pane(True); x, y, z = k.F((u0 + u1) / 2, v - .05, (z0 + z1) / 2); k.s.glow(x, y, z, max(u1 - u0, z1 - z0) * 1.1, '#ffa04a', .35)
        else:
            with k.g(d): pane(lit is True)
        with k.g(d):
            for i in range(1, nu): u = u0 + (u1 - u0) * i / nu; k.f(u - .035, u + .035, z0, z1, v - .02, c); k.l([(u + .035, v - .02, z0), (u + .035, v - .02, z1)], INK, .018)
            for i in range(1, nz): z = z0 + (z1 - z0) * i / nz; k.f(u0, u1, z - .03, z + .03, v - .021, shade(c, 1.06)); k.l([(u0, v - .021, z - .03), (u1, v - .021, z - .03)], INK, .018)
            f = frame; k.beam(u0 - f, u1 + f, z1, z1 + f, v - .03, c, .03, .4); k.beam(u0 - f, u1 + f, z0 - f, z0, v - .03, c, .03, .4); k.beam(u0 - f, u0, z0, z1, v - .03, c, .03, .4); k.beam(u1, u1 + f, z0, z1, v - .03, c, .03, .4)
    def blind(k, u0, u1, z0, z1, v, d=0, c=BAMBOO):
        with k.g(d):
            n = int((z1 - z0) / .09)
            for i in range(n): a = z1 - (z1 - z0) * i / n; b = a - (z1 - z0) / n; w = .02 * math.sin(i * 1.3); k.f(u0 + w, u1 + w, b, a, v, shade(c, k.r.uniform(.8, 1.18))); k.l([(u0 + w, v - .001, b), (u1 + w, v - .001, b)], shade(c, .5), .016)
            for q in (.2, .5, .8): u = u0 + (u1 - u0) * q; k.l([(u, v - .002, z0), (u, v - .002, z1)], shade(c, .45), .025)
            k.fr(u0, u1, z0, z1, v - .003, .032)
    def maize(k, u, v, z, n=3, d=0):
        with k.g(d):
            for i in range(n):
                x = u + i * .34; h = k.r.uniform(.8, 1.35); k.l([(x, v, z + .1), (x + .03, v, z - h)], '#4c403b', .04)
                for j in range(int(h / .16)): e = z - .12 - j * .16; k.leaf(x, v - .01, e, -1.2 + (j % 2) * -.8, .24, shade('#7c6348', k.r.uniform(.8, 1.2)), .02)
    # ---- a house on its poles
    def house(k, w, d, zf, ze, zr, seed=1, body='wood', wins=((.12, .5),), foot=WATER, gallery=1.0, over=.75, key=0, rows=8, tile=.42, poles=True, lamps=(), blind=None, white=None, gable=(1, 1), rise=1.2, lean=.5, dark=1.0, people=0, porch=True, lit='water', curl=.7, bay=None, ends=(1, 1), wdz=(1.05, .55), pfoot=True):
        """front at v = 0, floor zf, eaves ze, ridge zr, d deep, gallery so deep before its wall. The roof's ridge runs along the front"""
        W = shade(WOOD, dark); B = shade(BEAM, dark); r = k.r = random.Random(seed); F = k.F; k.key = key; gv = gallery; x = lambda u, v, z: F(u, v, z)
        left, right = dict(cull=(F(0, d / 2, zf), F.n(-1, 0))), dict(cull=(F(w, d / 2, zf), F.n(1, 0)))
        if poles and foot is not None:
            n = max(2, int(w / 1.75)); us = [.25 + (w - .5) * i / n for i in range(n + 1)]
            with k.g(1.2): k.q([(0, d, foot), (w, d, foot), (w, d, zf), (0, d, zf)], '#0f131b', .0)
            with k.g(1):
                for i, u in enumerate(us): k.timber((u + r.uniform(-.7, .7) * lean, d, foot), (u, d, zf), .3, shade(W, .62), ink=.03, grain=.3)
                for i, u in enumerate(us[:-1]): k.timber((u + .9 + r.uniform(-.6, .6) * lean, d * .55, foot), (u + .5, d * .55, zf), .28, shade(W, .72), ink=.03, grain=.3)
                h = zf - foot; k.beam(.1, w - .1, foot + h * .62, foot + h * .62 + .22, d * .55, shade(W, .66), .03, .3)
                k.q([(0, .1, zf - .35), (w, .1, zf - .35), (w, d, zf - .3), (0, d, zf - .3)], DEEP)
            with k.g(.6):
                for i, u in enumerate(us):
                    o = r.uniform(-1, 1) * lean; k.post(u, .15, foot, zf - .3, .34, shade(B, 1.02), o, pfoot, .045)
                    if i % 2 == 0 and h > 2.5: k.timber((u + o * .5, .2, foot + h * .42), (min(w - .2, u + 1.25), .2, zf - .35), .2, shade(B, .9), ink=.035)
        with k.g(.5):
            k.q([(0, 0, zf - .42), (w, 0, zf - .42), (w, gv + .1, zf), (0, gv + .1, zf)], DEEP); k.q([(0, 0, zf), (w, 0, zf), (w, gv, zf), (0, gv, zf)], shade(B, .8))
        wv = gv                                                                                        # the wall stands behind the gallery
        with k.g(.45):
            if body == 'wood': k.boards(0, w, zf, ze, wv, W)
            else:
                m = body[1] if isinstance(body, tuple) else zf; k.f(0, w, m, ze, wv, shade(PLASTER, dark)); k.patches(0, w, m, ze, wv, dark)
                if m > zf: k.boards(0, w, zf, m, wv, W); k.beam(0, w, m - .12, m + .12, wv - .02, B)
        for a, b, c in ((left, 0, -1), (right, w, 1)):
            with k.g(.4, **a):
                q = Side(k, b, c); n = max(1, int((d - wv) / .45))
                if body == 'wood': q.boards(wv, d, zf, ze, W, n)
                else: m = body[1] if isinstance(body, tuple) else zf; q.fill(wv, d, m, ze, shade(PLASTER_D, dark * 1.08)); m > zf and q.boards(wv, d, zf, m, W, n)
                k.q([(b, wv, ze), (b, d, ze), (b, d * .5, zr - .1)], shade(W if body == 'wood' else PLASTER_D, .85 if body == 'wood' else dark), 1, .04)
                q.bar(wv, wv + .24, zf, ze, B); q.bar(d - .24, d, zf, ze, shade(B, .8)); q.bar(wv, d, ze - .12, ze + .12, B); q.bar(0, d, zf - .42, zf, B); q.bar(d * .5 - .12, d * .5 + .12, ze + .1, zr - .2, shade(B, .85))
        z0, z1 = zf + wdz[0], ze - wdz[1]
        for a, b in wins: k.window(w * a, w * b, z0, z1, wv - .02, max(2, int(w * (b - a) / .38)), 3, B, lit, .38)
        with k.g(.35):
            for i in range(max(2, int(w / 2.6)) + 1): u = .13 + (w - .26) * i / max(2, int(w / 2.6)); k.beam(u - .13, u + .13, zf, ze, wv - .06, shade(B, .92), .04, .8)
            k.beam(0, w, ze - .34, ze - .12, wv - .07, shade(B, .85), .035, .5)
            k.f(0, w, ze - .55, ze - .3, wv - .04, INK, .35)                                       # shadow under the eaves
        if people:
            for i in range(people): k.person(w * (i + .5 + r.uniform(-.25, .25)) / people, .4, zf, r.uniform(1.5, 1.8), seed * 7 + i, d=.3, only='water')
        with k.g(.2):
            k.beam(-.12, w + .12, zf - .42, zf, 0, B, .055)
            for i in range(max(2, int(w / 1.5)) + 1): u = .15 + (w - .3) * i / max(2, int(w / 1.5)); k.beam(u - .14, u + .14, zf - .62, zf - .30, -.08, shade(B, 1.12), .04, .4)
        with k.g(.1):
            if porch:
                us = [.0, w] if w < 4.6 else [0, w * .5, w]
                for u in us: k.beam(u - .14, u + .14, zf, ze - .05, .02, B, .05)
                for a, b in zip(us, us[1:]): k.rail(a + .14, b - .14, zf, .04, rise, B)
        k.roof(-over, w + over, -.45, d + .45, ze, zr, rows, max(6, int((w + 2 * over) / tile)), .0, gable, curl, B, ends)
        if blind: k.blind(w * blind[0], w * blind[1], ze - blind[2] - .3, ze - .3, .02, .05)
        for u, h in lamps: k.lantern(u, -.5, ze - .28, h, .55, d=-.05)
    def patches(k, u0, u1, z0, z1, v, dark=1.0, n=None):
        """stained, peeled plaster"""
        r = k.r; w, h = u1 - u0, z1 - z0
        for i in range(int(w * h * .9)): u, z = r.uniform(u0, u1), r.uniform(z0, z1); q = r.uniform(.12, .5); k.q([(min(u1, max(u0, u + q * math.cos(j * .7) * r.uniform(.6, 1.4))), v - .001, min(z1, max(z0, z + q * .7 * math.sin(j * .7) * r.uniform(.6, 1.4)))) for j in range(9)], shade(PLASTER, dark * r.choice((.93, .96, 1.06))), .7)
        for i in range(int(w * h * .10) + 1):
            u, z = r.uniform(u0 + .2, u1 - .2), r.choice((z0 + r.uniform(.05, .3) * h, r.uniform(z0, z1))); q = r.uniform(.14, .42); p = [(min(u1, max(u0, u + q * math.cos(j * .63) * r.uniform(.55, 1.4))), v - .002, min(z1, max(z0, z + q * .9 * math.sin(j * .63) * r.uniform(.55, 1.4)))) for j in range(10)]; k.q(p, shade('#4b4a56', dark)); k.l(p[:6], shade('#a5a3ad', dark), .02, .7)
        for i in range(int(w * 1.6)): u = r.uniform(u0, u1); q = r.uniform(.3, .9) * h; k.q([(u - .03, v - .002, z1), (u + .05, v - .002, z1), (u + .02, v - .002, z1 - q)], shade(PLASTER_D, dark), .35)
    def roof(k, u0, u1, v0, v1, ze, zr, rows=8, cols=14, lift=0.0, gable=(1, 1), curl=.7, B=BEAM, ends=(1, 1), sag=None, c=TILE):
        vm = (v0 + v1) / 2; F = k.F; sag = .10 * (zr - ze) if sag is None else sag
        with k.g(.09, cull=(F(0, 0, ze), (0, 0, -1))):
            k.q([(u0, v0, ze), (u1, v0, ze), (u1, v1, ze), (u0, v1, ze)], '#17141b'); m = int((u1 - u0) / .8)
            for i in range(m + 1): u = u0 + .1 + (u1 - u0 - .2) * i / m; k.q([(u - .08, v0, ze - .01), (u + .08, v0, ze - .01), (u + .08, v1, ze - .01), (u - .08, v1, ze - .01)], shade(B, .5), 1, .022)
        with k.g(.08): k.under(u0 + .1, u1 - .1, v0 + .04, ze - .02, (v0 * .4 + vm * .6), ze + .1, B)
        with k.g(.07): k.tiles((u0, v0, ze), (u1, v0, ze), (u1, vm, zr), (u0, vm, zr), rows, cols, sag, lift, c)
        for u, n, on in ((u0, -1, gable[0]), (u1, 1, gable[1])):
            if on:
                with k.g(.06, cull=(F(u, vm, ze), F.n(n, 0))):
                    k.q([(u, v0, ze - .1), (u, (v0 + vm) / 2, (ze + zr) / 2 - sag - .1), (u, vm, zr - .1), (u, (v1 + vm) / 2, (ze + zr) / 2 - sag - .1), (u, v1, ze - .1)], '#1b171e')
                    p = [(u, v0, ze - .06), (u, (v0 + vm) / 2, (ze + zr) / 2 - sag - .06), (u, vm, zr - .04)]; q = [(u, v1, ze - .06), (u, (v1 + vm) / 2, (ze + zr) / 2 - sag - .06), (u, vm, zr - .04)]
                    for e in (p, q): lo = [(a, b, c - .30) for a, b, c in e]; k.q(e + lo[::-1], shade(B, .8 if e is q else 1.0), 1, .045); k.l([(a, b, c + .05) for a, b, c in e], TILE_L, .10); k.l([(a, b, c + .11) for a, b, c in e], INK, .035)
        with k.g(.05): k.ridge((u0 + .1, vm, zr), (u1 - .1, vm, zr), .2, curl, ends=ends)
    # ---- people: only the water shows them
    def person(k, u, v, z, h=1.7, seed=1, d=0, only='water', way=1, lamp=None, pose='walk', hat=False, coat=None, warm=.5, child=False):
        """somebody of that evening. way: which way he looks. lamp: None, 'stick' or 'hand'"""
        r = random.Random(seed); k0 = h / 1.7; X = lambda x, y: (u + way * x * k0, v, z + y * k0); coat = coat or r.choice(('#8e5a46', '#55618f', '#7c4650', '#6d6a54', '#8a7350', '#4c6a6c')); coat = mix(coat, '#ffb56a', warm * .35); leg = mix(r.choice(('#3a3142', '#4a3a38', '#2f3650')), '#c97e3c', warm * .15); skin = mix('#c98d66', '#ffc98c', warm * .5); hair = '#241a20'
        st = r.uniform(.10, .22) if pose == 'walk' else .07; ln = .03 * k0
        with k.g(d, only=only):
            for q, t in ((-st, .8), (st, 1.0)): p = [X(-.11 + q * .2, .82), X(.13 + q * .2, .82), X(.08 + q, .06), X(.16 + q, 0), X(-.08 + q, 0), X(-.08 + q, .08)]; k.q(p, shade(leg, t), 1, ln)
            body = smooth([X(-.15, 1.36), X(-.23, 1.18), X(-.24, .95), X(-.27, .62), X(-.05, .58), X(.24, .62), X(.21, .95), X(.20, 1.18), X(.13, 1.37), X(0, 1.42)], 3); k.q(body, coat, 1, ln); k.q([X(.06, 1.38), X(.18, 1.2), X(.20, .95), X(.23, .64), X(.06, .62)], mix(coat, '#ffc27a', .35), .8); k.l([X(-.02, 1.36), X(.07, 1.1), X(.04, .62)], shade(coat, .55), .022 * k0); k.q([X(-.23, .98), X(.21, .98), X(.21, .90), X(-.24, .90)], shade(coat, .5))
            up = pose == 'lift'; hand = (.62, 1.86) if up else (.42, 1.12) if lamp else (.20, .78); k.l([X(-.14, 1.28), X(-.26, 1.02), X(-.2, .8)], shade(coat, .72), .13 * k0); k.l([X(.08, 1.28), X((hand[0] + .08) * .55, (hand[1] + 1.28) / 2 - (.10 if not up else -.02)), X(*hand)], INK, .15 * k0); k.l([X(.08, 1.28), X((hand[0] + .08) * .55, (hand[1] + 1.28) / 2 - (.10 if not up else -.02)), X(*hand)], shade(coat, 1.08), .11 * k0); c = X(*hand); k.q([(c[0] + .055 * k0 * math.cos(i), v, c[2] + .055 * k0 * math.sin(i)) for i in range(6)], skin)
            hd = [X(.02 + .125 * math.cos(i * .52), 1.56 + .15 * math.sin(i * .52)) for i in range(12)]; k.q(hd, skin, 1, ln); hr = smooth([X(.10, 1.70), X(-.02, 1.75), X(-.13, 1.68), X(-.15, 1.52), X(-.10, 1.44), X(-.05, 1.55), X(.02, 1.64), X(.12, 1.66)], 3); k.q(hr, hair, 1, ln * .7)
            if r.random() < .5 and not hat and not up: k.q([X(-.13 + .07 * math.cos(i), 1.74 + .07 * math.sin(i)) for i in range(6)], hair)
            H = lambda x, y, a: k.q([X(x - .42 * math.cos(a) , y - .42 * math.sin(a)), X(x + .42 * math.cos(a), y + .42 * math.sin(a)), X(x + .02 - .26 * math.sin(a), y + .27 * math.cos(a))], mix(STRAW, LITH, warm * .5), 1, ln * 1.2)
            if hat: H(.02, 1.62, -.05)
            if up: H(.80, 1.92, .5)
        if lamp:
            if lamp == 'stick':
                with k.g(d, only=only): k.l([X(.36, 1.02), X(.95, 1.62)], '#8a6a48', .035 * k0)
                a, _, b = X(.95, 1.60)
            else: a, _, b = X(.42, 1.08)
            k.lantern(a, v - .02, b, .42 * k0, 1.0, only=only, d=d, tassel=False)
            with k.g(d, only=only): x, y, w = k.F(a, v - .1, b - .3 * k0); k.s.glow(x, y, w, 1.1 * k0, '#ffb060', .45)
    def boat(k, w, seed=1, d=0, h=1.0, canopy=True):
        """the covered boat of the picture: w long, its hull on the water"""
        r = k.r = random.Random(seed); z = WATER; C = '#3f3338'; T = '#57464c'; dv = 1.3 * h; top = lambda t: z + h * (.42 + .42 * (2 * t - 1) ** 4); n = 12
        with k.g(d + .4): k.q([(w * i / n, dv, top(i / n)) for i in range(n + 1)] + [(w * .9, dv, z), (w * .1, dv, z)], shade(C, .5))
        if canopy:
            with k.g(d + .3):
                for t in (.25, .44, .62, .8): k.beam(w * t - .05 * h, w * t + .05 * h, z + .4 * h, z + 1.72 * h, dv - .1, shade(T, .7), .02, 0)
            with k.g(d + .2):
                a, b = w * .53, w * .80; k.f(a, b, z + .4 * h, z + 1.05 * h, .35, shade(C, .8)); k.boards(a, b, z + .4 * h, z + 1.0 * h, .34, C, .3, .02); k.beam(a, b, z + 1.0 * h, z + 1.1 * h, .33, T, .02, 0)
                for i in range(3): k.beam(a + (b - a) * i / 2 - .05, a + (b - a) * i / 2 + .05, z + 1.0 * h, z + 1.75 * h, .32, T, .02, 0)
                k.f(w * .42, w * .53, z + .4 * h, z + .72 * h, .36, shade(C, .9))
        with k.g(d + .1):
            for t in (.245, .395, .53, .80):
                if canopy: k.beam(w * t - .055 * h, w * t + .055 * h, z + .35 * h, z + 1.75 * h, .05, T, .028, .3)
            hull = [(w * i / n, 0, top(i / n)) for i in range(n + 1)]; lo = smooth([(w, 0, top(1)), (w * .97, 0, z + .45 * h), (w * .87, 0, z + .02), (w * .5, 0, z - .02), (w * .13, 0, z + .02), (w * .03, 0, z + .45 * h), (0, 0, top(0))], 4); k.q(hull + lo[1:-1], C, 1, .05 * h); k.q([(a, b, c - .1 * h) for a, b, c in hull] + hull[::-1], T); k.l([(a, b, c - .1 * h) for a, b, c in hull], INK, .025 * h); k.l(hull, mix(T, DECK_E, .5), .04 * h)
            for i in range(3): e = .2 + .16 * i; k.l([(w * (.08 + .05 * i), -.01, z + h * (.42 - .12 * i)), (w * .5, -.01, z + h * (.3 - .1 * i)), (w * (.92 - .05 * i), -.01, z + h * (.42 - .12 * i))], shade(C, .6), .022 * h)
        if canopy:
            with k.g(d):
                a, b = w * .20, w * .84; k.q([(a, -.12, z + 1.72 * h), (b, -.12, z + 1.72 * h), (b - .12 * w, dv * .5, z + 2.12 * h), (a + .1 * w, dv * .5, z + 2.12 * h)], T, 1, .045 * h); k.beam(a - .02, b + .02, z + 1.68 * h, z + 1.80 * h, -.13, shade(T, 1.2), .035 * h, .5)
                for i in range(1, 7): u = a + (b - a) * i / 7; k.l([(u, -.121, z + 1.8 * h), (u + (.1 * w - .22 * w * i / 7) * .9, dv * .5, z + 2.1 * h)], shade(T, .65), .022 * h)
                k.l([(a + .1 * w, dv * .5, z + 2.12 * h), (b - .12 * w, dv * .5, z + 2.12 * h)], mix(T, DECK_E, .5), .05 * h)
        with k.g(d): k.l([(w * .02, -.2, z), (w * .3, -.25, z - .01), (w * .98, -.2, z)], '#7d99b1', .03, .45)
    def rope(k, a, b, sag=.5, w=.05, c='#3f3438', d=0, ink=True):
        with k.g(d): n = 12; p = [tuple(a[i] + (b[i] - a[i]) * j / n - (sag * math.sin(math.pi * j / n) if i == 2 else 0) for i in range(3)) for j in range(n + 1)]; ink and k.l(p, INK, w * 1.7); k.l(p, c, w)
        return p
class Side:
    """the side wall of a house: b its u, c its outward side"""
    def __init__(q, k, b, c): q.k, q.b, q.c = k, b, c
    def fill(q, v0, v1, z0, z1, c): b = q.b; q.k.q([(b, v0, z0), (b, v1, z0), (b, v1, z1), (b, v0, z1)], c)
    def bar(q, v0, v1, z0, z1, c): b = q.b + q.c * .03; q.k.q([(b, v0, z0), (b, v1, z0), (b, v1, z1), (b, v0, z1)], shade(c, .78), 1, .04)
    def boards(q, v0, v1, z0, z1, c, n):
        for i in range(n): a, b = v0 + (v1 - v0) * i / n, v0 + (v1 - v0) * (i + 1) / n; t = shade(c, q.k.r.uniform(.62, .82)); q.fill(a, b, z0, z1, t); q.k.l([(q.b, a, z0), (q.b, a, z1)], INK, .035)

def crown(x, y, z, q, r, flat=.74, n=13):
    """the outline of one tree crown: a round heap with a leafy, scalloped edge"""
    o = r.uniform(0, 1); w = 1 + .16 * math.sin(o * 9); p = []
    for i in range(n):
        a0, a1 = -.35 + (math.pi + .7) * i / n, -.35 + (math.pi + .7) * (i + 1) / n; k = q * (1 + .10 * math.sin(i * 2.3 + o * 7) + r.uniform(-.05, .05))
        for h in range(4): t = a0 + (a1 - a0) * h / 4; b = k * (1 + .115 * math.sin(math.pi * (h + .15) / 4)); p.append((x + b * w * math.cos(t), y, z + b * flat * math.sin(t)))
    return p
def forest(s, y, line, c, fog=0.0, size=1.0, seed=1, foot=-2, inner=True, hi=None):
    """a wooded hill: tree crowns stand along its edge, and over its slope the moon catches the upper rim of some. line: [(x, z)]"""
    r = random.Random(seed); hi = hi or mix(c, '#6b86a4', .16)
    with s.g(y, fog=fog):
        L = smooth(line, 6); dist = 0; pos = []
        for (a, b), (e, f) in zip(L, L[1:]): pos.append((dist, a, b)); dist += math.hypot(e - a, f - b)
        d = 0; i = 0
        while d < dist:
            while i + 1 < len(pos) and pos[i + 1][0] < d: i += 1
            a, b = pos[i][1], pos[i][2]; e, f = L[min(i + 1, len(L) - 1)]; t = (d - pos[i][0]) / (math.hypot(e - a, f - b) or 1); q = size * (r.uniform(.55, .95) if r.random() < .55 else r.uniform(1.0, 1.75)); p = crown(a + (e - a) * t, y, b + (f - b) * t - q * .30, q, r, r.uniform(.70, .95)); s.poly(p, c)
            if q > size and r.random() < .5: q2 = q * .42; s.poly(crown(a + (e - a) * t + q * r.uniform(-.7, .7), y, b + (f - b) * t + q * .30, q2, r, .9, 9), c)      # a tree that stands higher
            d += q * r.uniform(.75, 1.25)
        s.poly([(L[0][0], y, foot)] + [(a, y, b - size * .1) for a, b in L] + [(L[-1][0], y, foot)], c)
        if inner:
            H = lambda x: next((b0 + (b1 - b0) * (x - a0) / ((a1 - a0) or 1) for (a0, b0), (a1, b1) in zip(L, L[1:]) if a0 <= x <= a1), foot); rows = []
            for j in range(int((L[-1][0] - L[0][0]) * 2.1 / size)):
                a = r.uniform(L[0][0], L[-1][0]); b = H(a); z = foot + (b - foot) * r.uniform(.10, .93); q = size * r.uniform(.8, 1.7)
                if z < b - q * 1.1: rows.append((z, a, q, (z - foot) / max(1, b - foot)))
            for z, a, q, t in sorted(rows, reverse=True):
                al = .16 + .42 * t; p = crown(a, y, z, q, r, .62, 11); lit = r.random() < .30; s.poly(p, hi if lit else mix(c, hi, .55), al + (.18 if lit else 0)); s.poly([(a + (x - a) * .95 + q * .10, y, z + (w - z) * .82 - q * .10) for x, _, w in p], mix(c, hi, r.uniform(.04, .30) * (.4 + t)), .95); s.poly([(a + q * 1.12 * math.cos(h * .6), y, z - q * .46 + q * .27 * math.sin(h * .6)) for h in range(11)], c, .9)
