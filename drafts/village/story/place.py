"""place.py: the river village's first place as numbers, one function for each part. x, y, z in cells as in ../plan.md"""
import math, random, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ink import Scene, mix, shade, smooth, rgb
from things import *
DEEPWATER = 62.0

def river(k, turned=False):
    s = k.s; s.water(WATER, DEEPWATER)
    # the woods, from far to near. The gap at x 34-52 is where the moon comes up once she is on the roofs
    forest(s, 90, [(-130, 12), (-96, 22), (-70, 26), (-52, 34), (-36, 31), (-22, 24), (-12, 17), (0, 10), (16, 7), (34, 8), (52, 12), (76, 17), (100, 25), (124, 30), (150, 25), (190, 28)], '#37526c', size=2.2, seed=4, hi='#436079')
    s.haze(86, -2, 11, '#4a6682', .75, 3)
    forest(s, 74, [(-130, 9), (-104, 14), (-80, 26), (-60, 34), (-44, 32), (-30, 27), (-18, 24), (-8, 22.5), (0, 24), (6, 21), (12, 14)], '#2b4559', size=1.7, seed=1, hi='#375469')
    forest(s, 74, [(44, 4), (58, 8), (70, 12), (84, 13), (98, 17), (112, 24), (130, 30), (160, 33)], '#2b4559', size=1.7, seed=9, hi='#375469')
    s.haze(72, -2, 9, '#4d6a87', .75, 5)
    forest(s, 64, [(-24, 3), (-16.5, 6.5), (-8, 11), (2, 15), (9, 20.4), (16, 24), (23, 27), (29.5, 26.4), (33.5, 31), (40, 33), (46, 34.5), (50, 32), (54, 32.5), (57, 29), (60, 24.5), (64, 23.5), (67, 19), (70, 13.5), (74, 12), (79, 7.5), (87, 5.5), (94, 5)], '#1b3343', size=1.9, seed=2, hi='#294757')
    forest(s, 64, [(92, 3), (104, 8), (114, 14), (124, 20), (136, 27), (156, 34)], '#1b3343', size=1.8, seed=7, hi='#294757')
    forest(s, 60, [(24, 3), (30, 8), (36, 13), (41, 14.5), (46, 18), (51, 17), (55, 12), (60, 9), (65, 7.5), (71, 4), (76, 2)], '#223e50', size=1.5, seed=12, hi='#315164')
    s.haze(59, -2.6, 7, '#5a7896', .9, 8, cut=.3)
def moon(k, x=95, z=30.5, y=84, r=6.0):
    s = k.s
    with s.g(y + 20):
        for q, a in ((3.4, .10), (2.3, .12), (1.5, .16)): s.glow(x, y, z, r * q, '#b9cbe4', a * 1.6)
        s.poly([(x + r * math.cos(i * .1309), y, z + r * math.sin(i * .1309)) for i in range(48)], '#e4e9ee')
        rr = random.Random(5)
        for i in range(9): a, d, q = rr.uniform(0, 6.3), rr.uniform(0, .7) * r, rr.uniform(.1, .34) * r; s.poly([(x + d * math.cos(a) + q * math.cos(j * .6) * rr.uniform(.8, 1.2), y, z + d * math.sin(a) + q * math.sin(j * .6) * rr.uniform(.7, 1.1)) for j in range(11)], '#c8d3df', .55)

def far_village(k):
    """the houses in the mist across the river, the arched bridge"""
    s = k.s
    H = lambda x, y, deg, w, d, zf, ze, zr, seed, fog, **a: _far(k, x, y, deg, w, d, zf, ze, zr, seed, fog, **a)
    H(-9.5, 44, 10, 8.5, 6, 2.2, 5.6, 8.4, 31, 0.70, lamps=0); H(-3.2, 47, 8, 8, 6, 3.4, 8.2, 11.2, 32, 0.76, white=True, lamps=0)
    H(-7.6, 37, 12, 7.6, 5, 1.4, 5.6, 8.0, 33, 0.57, lamps=2, low=True); H(-1.4, 40, 10, 7.4, 6, 2.0, 6.3, 9.0, 34, 0.65, white=True); H(-.4, 38.6, 10, 3.2, 3, .6, 2.6, 3.9, 35, 0.62, white=True, low=True)
    H(6, 52, 6, 6, 5, 1.5, 4.8, 6.8, 36, 0.84, lamps=0); H(11.6, 57, 4, 6, 5, .8, 3.2, 4.8, 37, 0.84, lamps=0)
    H(10.6, 38, -14, 6.8, 6, 2.0, 6.0, 8.9, 38, 0.57, lamps=1); H(13.6, 34, -12, 6, 5, .9, 3.6, 5.2, 39, 0.54, low=True); H(17.6, 42, -10, 7, 6, 2.6, 7.4, 10.4, 40, 0.66, white=True, lamps=0); H(24.2, 44, -8, 8, 6, 2, 6, 9, 41, 0.70, lamps=0)
    # bridge
    with s.g(38.5, fog=.60):
        n = 26; X = lambda i: 1.0 + 12.6 * i / n; Z = lambda i: .35 + 1.55 * math.sin(math.pi * i / n) ** .8 if 0 < i < n else .35
        for x in (4.6, 9.6):
            s.poly([(x - .75, 38, WATER), (x + .75, 38, WATER), (x + .75, 38, 1.2), (x - .75, 38, 1.2)], STONE_D); s.poly([(x - 1.0, 38, .7), (x + 1.0, 38, .7), (x + .85, 38, 1.4), (x - .85, 38, 1.4)], STONE)
        s.poly([(X(i), 38, Z(i)) for i in range(n + 1)] + [(X(i), 38, Z(i) - .62) for i in range(n, -1, -1)], BEAM); s.line([(X(i), 37.9, Z(i)) for i in range(n + 1)], BEAM_L, .14)
        for h in (.55, 1.05): s.line([(X(i), 37.8, Z(i) + h) for i in range(n + 1)], WOOD, .15)
        for i in range(0, n + 1, 2): s.line([(X(i), 37.8, Z(i)), (X(i), 37.8, Z(i) + (1.5 if i % 6 == 2 else 1.1))], WOOD_D if i % 6 == 2 else WOOD, .30 if i % 6 == 2 else .17)
    s.haze(58, 4, 15, '#4c6784', .75, 21, x0=-40, x1=24, cut=.42); s.haze(36.5, -1.0, 4.6, '#56728e', .50, 23, x0=-24, x1=30, cut=.35)
    s.haze(36, -2.6, 1.3, '#5f7c98', .92, 11, x0=-24, x1=40, cut=.2); s.haze(29, -2.3, -.2, '#6885a3', .62, 12, cut=.25)
def _far(k, x, y, deg, w, d, zf, ze, zr, seed, fog, white=False, lamps=1, low=False):
    """a house in the mist: simple shapes, no ink"""
    s = k.s; F = Frame(x, y, deg); r = random.Random(seed); P = lambda u, v, z: F(u, v, z); body = PLASTER if white else WOOD
    with s.g(y, fog=fog):
        q = lambda pts, c, a=1.0: s.poly([P(*p) for p in pts], c, a); f = lambda u0, u1, z0, z1, v, c: q([(u0, v, z0), (u1, v, z0), (u1, v, z1), (u0, v, z1)], c)
        n = max(4, int(w / .95))
        for i in range(n + 1): u = .15 + (w - .3) * i / n; s.line([P(u + r.uniform(-.7, .7), .2, WATER), P(u + r.uniform(-.12, .12), .2, zf)], WOOD_D if i % 3 else WOOD, r.uniform(.15, .27))
        for i in range(max(1, n // 3)): u = r.uniform(.2, w - 1.4); a = WATER + (zf - WATER) * r.uniform(.3, .6); s.line([P(u, .15, a), P(u + r.uniform(.8, 1.5), .15, zf)], WOOD_D, .14)
        f(0, w, zf - .4, zf, 0, BEAM); f(.1, w - .1, zf, ze, .3, body)
        if white: f(.1, w - .1, zf, zf + (ze - zf) * .4, .29, WOOD)
        m = max(2, int(w / 1.7))
        for i in range(m): a = .4 + (w - .8) * i / m; b = a + (w - .8) / m * .72; f(a, b, zf + (ze - zf) * .48, ze - .6, .28, '#262a36'); s.line([P((a + b) / 2, .27, zf + (ze - zf) * .48), P((a + b) / 2, .27, ze - .6)], WOOD, .10)
        for h in (.5, 1.05): s.line([P(0, .0, zf + h), P(w, 0, zf + h)], BEAM, .14)
        for i in range(int(w / .5)): u = .25 + i * .5; s.line([P(u, 0, zf), P(u, 0, zf + 1.05)], WOOD, .09)
        for u in (0, w / 2, w): s.line([P(u, 0, zf), P(u, 0, ze)], BEAM, .24)
        for u, c in ((w, 1),):
            q([(w, .3, zf), (w, d, zf), (w, d, ze), (w, d / 2, zr), (w, .3, ze)], shade(body, .8))
        o = .8; q([(-o, -.6, ze - .1), (w + o, -.6, ze - .1), (w + o * .7, d / 2, zr), (-o * .7, d / 2, zr)], TILE)
        for i in range(int(w / .42)): a = i / int(w / .42); s.line([P(-o + (w + 2 * o) * a, -.6, ze - .1), P(-o * .7 + (w + 1.4 * o) * a, d / 2, zr)], TILE_D, .06, .7)
        for i in range(1, 6): t = i / 6; s.line([P(-o + .3 * o * t, -.6 + (d / 2 + .6) * t, ze - .1 + (zr - ze + .1) * t), P(w + o - .3 * o * t, -.6 + (d / 2 + .6) * t, ze - .1 + (zr - ze + .1) * t)], TILE_D, .05, .5)
        s.line([P(-o - .2, -.6, ze + .25), P(-o, -.6, ze - .05), P(w + o, -.6, ze - .05), P(w + o + .2, -.6, ze + .25)], RIDGE, .15); s.line(smooth([P(-o - .3, d / 2, zr + .9), P(-o * .5, d / 2, zr + .12), P(w * .5, d / 2, zr), P(w + o * .5, d / 2, zr + .12), P(w + o + .3, d / 2, zr + .9)], 5), RIDGE_L, .22)
    for i in range(lamps):
        u = w * (i + .6) / (lamps + .3); a, b, c = P(u, -.7, ze - .5)
        with s.g(y - .8, fog=fog * .35): s.poly([(a - .34, b, c - .2), (a + .34, b, c - .2), (a + .42, b, c - .55), (a + .34, b, c - 1.25), (a - .34, b, c - 1.25), (a - .42, b, c - .55)], '#b0484c'); s.poly([(a - .2, b, c - .6), (a + .2, b, c - .6), (a + .2, b, c - 1.15), (a - .2, b, c - 1.15)], '#d8685a'); s.line([(a, b, c - 1.2), (a, b, c - 1.8)], '#b0484c', .1)

def opening(k, turned=False):
    """the night reference, thing for thing: x 0-23"""
    s, r = k.s, random.Random(3)
    # the three houses at the right, their fronts turned towards the bend
    with k.at(Frame(13.55, 12.8, -35), 12.0): k.house(4.3, 4.6, 4.15, 7.55, 10.5, seed=11, wins=((.64, .92),), blind=(.12, .56, 1.75), people=2, key=12.0, over=.75, dark=1.02, tile=.40, rows=9, curl=.62, gallery=.9)
    with k.at(Frame(13.55, 12.6, -35), 11.7): k.lantern(-.30, -.35, 7.35, 1.3, .42)
    with k.at(Frame(19.6, 12.9, -41), 11.0):
        k.house(4.2, 5.0, 3.1, 9.9, 12.9, seed=12, body=('white', 6.5), wins=((.36, .72),), wdz=(4.45, .75), gallery=.5, people=2, key=11.0, porch=False, over=.8, tile=.42, rows=9, curl=.62, dark=1.02)
        with k.g(.0): k.f(-.1, 4.2, 3.2, 5.9, -.35, '#17151c')                                          # the glazed gallery before its lower storey, with a small roof of its own
        k.window(.30, 1.35, 4.55, 5.7, -.40, 3, 3, BEAM); k.window(1.55, 2.6, 4.55, 5.7, -.40, 3, 3, BEAM); k.window(3.25, 3.7, 4.7, 5.6, -.38, 2, 2, BEAM, lit=True, warm=.9, frame=.03)
        with k.g(-.02):
            k.boards(-.1, 4.2, 3.1, 4.3, -.5, shade(WOOD, 1.25), .34); k.beam(-.2, 4.3, 4.28, 4.48, -.55, BEAM, .045); k.beam(-.3, 4.4, 2.8, 3.12, -.56, BEAM, .05)
            for u in (-.05, 1.45, 2.8, 4.15): k.beam(u - .1, u + .1, 3.1, 6.0, -.56, BEAM, .045)
            k.f(.1, 4.1, 5.75, 6.0, -.42, INK, .6)
        with k.g(-.04): k.under(-.6, 4.6, -1.15, 5.9, -.1, 6.1)
        with k.g(-.05): k.tiles((-.65, -1.2, 5.93), (4.65, -1.2, 5.93), (4.5, .45, 6.85), (-.5, .45, 6.85), 4, 12, .08)
    with k.at(Frame(24.0, 11.2, -38), 9.0):
        k.house(6.6, 6.0, 4.15, 8.7, 12.0, seed=13, wins=((.10, .62),), gallery=1.1, people=3, key=9.0, over=.9, tile=.44, rows=9, rise=1.35, curl=.7, wdz=(1.35, .75), dark=1.02); k.maize(.35, -.42, 8.4, 5, -.03)
    with k.at(Frame(24.0, 10.8, -38), 8.8): k.lantern(5.0, -.4, 8.55, 1.6, .42)
    with k.at(FLAT, 14.0, 5):                                                                         # thin dark piles behind, the river shines through between them
        with k.g(0):
            for x in (14.4, 15.6, 17.0, 18.6, 20.0, 21.2, 23.4): k.timber((x, 17, WATER), (x + r.uniform(-.7, .7), 17, 4), .26, '#1c1e27', ink=0, grain=0)
    s.haze(13.0, -1.9, .1, '#54728f', .34, 21, x0=6, x1=26); s.haze(9.8, -1.8, -.7, '#4c6a86', .24, 22, x0=8, x1=26)
    # stone feet under the last house, the worn steps
    with k.at(FLAT, 5.0, 8):
        with k.g(0): k.stone(21.6, 27, WATER, 3.9, 5.2, .72, STONE_D, .3, dark=.12); k.q([(22.5, 5.1, 4.0), (27, 5.1, 4.0), (27, 5.1, 4.4), (22.5, 5.1, 4.4)], WOOD_D)
        with k.g(-.4): k.timber((23.0, 4.6, 1.4), (23.0, 4.6, 4.3), .42, BEAM); k.timber((24.6, 4.6, 1.4), (25.0, 4.6, 4.3), .42, BEAM)
        with k.g(-.6): k.stone(24.8, 28, 1.6, 4.0, 4.0, .66, STONE, .2)
        with k.g(-.7): k.bush(23.4, 3.6, 2.35, .95, .55, 46, .34, 3, up=True); k.bush(24.7, 3.6, 2.7, .7, .5, 30, .32, 4, up=True)
    steps(k)
    boardwalk(k); left_house(k)
def steps(k):
    s = k.s
    for i, (a, h) in enumerate(((21.0, 2.0), (20.0, 1.5), (19.0, 1.0), (18.0, .5))):
        with k.at(FLAT, 3.0 - i * .12, 40 + i):
            y0 = -1.45 + .02 * i; e = 24.6
            with k.g(0):
                k.slabs(a, e if i == 0 else a + 1.35, y0, 3.2, h, 1.15, STONE_L, .06, .12, 2); k.stone(a, e, h - .5, h, y0 - .005, .5, STONE, .30, long=1.5)
                k.l([(a + .03, y0 - .01, h - .01), (e, y0 - .01, h - .01)], '#a5a3aa', .055)
                for j in range(4): y1, y2 = y0 + (3.2 - y0) * j / 4, y0 + (3.2 - y0) * (j + 1) / 4; k.q([(a, y1 + .04, h - .5), (a, y2, h - .5), (a, y2, h - .02), (a, y1 + .04, h - .02)], shade(STONE_D, .8 + .3 * r01(i * 5 + j)), 1, .035)
    with k.at(FLAT, 2.3, 47):
        with k.g(0): k.stone(18.9, 24.6, WATER, .04, -1.46, .60, mix(STONE, STONE_D, .25), .5, long=1.25); k.moss(18.9, 24.6, WATER, -1.35, -1.47)
        with k.g(-.05): k.bush(21.4, -1.5, -.55, .45, .32, 15, .3, 6); k.bush(23.2, -1.5, .75, .5, .34, 16, .3, 7); k.bush(19.7, -1.5, -.9, .35, .22, 10, .26, 8)
def boardwalk(k, a=-5.5, b=18.7):
    with k.at(FLAT, 1.2, 21):
        with k.g(.3): k.f(a, 13.6, WATER, -.5, 1.6, '#10141b'); k.stone(a, 9.3, WATER, -.62, 1.55, .5, STONE_D, .15, dark=.35, ink=0)
        for x in (-3.4, .2, 2.6, 4.9, 7.4, 9.9, 13.0, 15.8, 17.9):
            with k.g(.1): k.post(x + .35, 1.2, WATER, -.3, .52, '#2c272f', ink=.03)
        with k.g(0): k.beam(a, 13.6, -.82, -.5, .4, WOOD, .04)
        with k.g(-.05): k.beam(15.1, b, -.82, -.5, .4, WOOD, .04)
    with k.at(FLAT, -.6, 22):
        for x, w in ((-3.2, .62), (-.9, .6), (1.75, .62), (4.8, .62), (9.05, .62), (12.3, .60), (13.35, .55), (15.65, .60), (18.15, .6)):
            with k.g(0): k.post(x, -1.05, WATER, -.3, w)
        for x, q in ((1.35, -1), (2.15, 1), (5.2, 1), (9.45, 1), (12.7, 0), (17.75, -1), (18.5, 0)):
            if q:
                with k.g(-.02): k.timber((x, -1.0, -1.15), (x + q * 1.05, -1.0, -.42), .26, BEAM)
    with k.at(FLAT, -1.3, 23):
        k.deck(a, 13.75, 0, -1.3, .68, .34); k.deck(15.1, b, 0, -1.3, .68, .34)
        with k.s.g(1.0): k.q([(a, .66, 0), (5.95, .66, 0), (5.95, 1.95, 0), (a, 1.95, 0)], '#191419'); k.l([(a, .68, 0), (5.95, .68, 0)], INK, .06)                              # the dark sill of the house behind it
        with k.g(.05): k.slabs2([13.6, 14.05, 14.5, 14.9, 15.2], -1.1, .60, -.14, shade(DECK, .92)); 
        with k.g(.04): k.beam(13.65, 15.2, -.42, -.15, -1.12, DECK_F, .05); k.beam(13.4, 13.7, -.75, -.3, -1.0, WOOD_D, .04); k.beam(15.1, 15.4, -.75, -.3, -1.0, WOOD_D, .04)
def left_house(k):
    """the wooden house on its stone foot, whose upper storey hangs over the boardwalk"""
    s = k.s; W, B = '#352b33', BEAM
    with k.at(FLAT, 3.0, 31):
        with k.g(.5): k.f(-5.5, 5.75, -.1, 6.6, 2.7, '#121016')
        with k.g(.3):
            k.boards(2.55, 5.5, 0, 4.75, 2.55, W, .42); k.boards(2.7, 5.4, 4.75, 5.9, 2.56, shade(W, .72), .8); k.beam(2.5, 5.5, 4.62, 4.98, 2.5, B, .045); k.beam(2.5, 5.5, .05, .42, 2.5, shade(W, 1.1), .045); k.beam(2.55, 2.85, 0, 4.7, 2.5, shade(W, 1.15), .04)
            k.f(2.95, 4.2, .42, 4.35, 2.49, INK); k.boards(3.0, 4.15, .5, 3.95, 2.48, shade(W, .88), .36); k.beam(2.95, 4.2, 3.95, 4.3, 2.47, shade(W, 1.18), .04); k.beam(2.95, 4.2, 2.15, 2.45, 2.46, shade(W, 1.2), .04)
            k.f(2.5, 5.5, 5.3, 6.6, 2.45, '#0d0c11', .75)
        with k.g(.1): k.beam(5.45, 5.95, 0, 6.3, 2.05, shade(B, .92), .06); k.beam(4.0, 5.6, 5.55, 5.85, 2.3, shade(W, .9), .04)
        with k.g(0): k.stone(-5.5, 1.95, -.02, 5.95, 1.85, .72, STONE, .16); k.beam(-5.5, 2.3, 5.95, 6.35, 1.8, W, .05); k.beam(1.95, 2.45, 0, 5.9, 1.75, B, .06)
        with k.g(-.1):
            k.bush(.55, 1.7, 4.45, 1.15, .75, 52, .52, 5); k.bush(.9, 1.7, 3.45, .8, .5, 26, .46, 6); k.bush(1.4, 1.7, 2.85, .4, .3, 9, .4, 7)
            k.bush(2.35, 1.6, 1.0, .35, .3, 12, .42, 8, up=True); k.bush(2.7, 1.5, .05, .45, .95, 24, .42, 9, up=True); k.bush(.55, 1.7, 1.25, .3, .28, 10, .36, 10); k.bush(1.5, 1.7, .3, .3, .5, 12, .34, 11, up=True)
            k.moss(-1, 1.0, 1.55, 2.35, 1.83)
    # the upper storey
    with k.at(FLAT, 2.2, 32):
        with k.g(.6): k.q([(-5.5, .5, 6.45), (5.4, .5, 6.45), (5.4, 6.2, 6.45), (-5.5, 6.2, 6.45)], '#0b0a0e')
        with k.g(.5): k.f(-5.5, 4.95, 7, 12, 3.2, '#100f14'); k.f(3.3, 4.0, 7.4, 11, 3.15, '#1d1921'); k.beam(3.85, 4.2, 7, 12, 3.1, shade(W, .9), .04, .4); k.beam(-5.5, 5, 9.7, 10.1, 3.0, shade(W, .8), .04, .4)
        with k.g(.4): k.boards(-5.5, 2.55, 6.9, 12, .85, W, .55); k.beam(-5.5, 2.5, 9.05, 9.5, .72, B, .05); k.beam(-5.5, .75, 9.5, 9.75, .74, shade(B, .9), .04)
        # the gallery's side, that runs away from us
        with k.g(.35):
            x = 5.3
            for y in (6.2, 5.3, 4.5, 3.8, 3.1, 2.5, 1.95, 1.45, 1.0): k.q([(x, y, 7.0), (x, y + .16, 7.0), (x, y + .16, 9.0), (x, y, 9.0)], shade(B, .82), 1, .035)
            for z, h in ((7.25, .22), (8.35, .2), (8.95, .24)): k.q([(x, .5, z), (x, 6.4, z), (x, 6.4, z + h), (x, .5, z + h)], shade(B, 1.0), 1, .045)
            k.q([(x, .5, 6.45), (x, 6.5, 6.45), (x, 6.5, 7.0), (x, .5, 7.0)], shade(B, .95), 1, .05); k.q([(x, 6.2, 6.2), (x, 6.6, 6.2), (x, 6.6, 11.4), (x, 6.2, 11.4)], shade(B, .8), 1, .05); k.q([(x, 6.0, 5.8), (x, 6.6, 5.8), (x, 6.6, 6.5), (x, 6.0, 6.5)], shade(B, 1.0), 1, .05)
            k.timber((5.75, 2.4, 4.3), (5.6, 6.0, 6.5), .30, WOOD); k.timber((5.7, 2.4, 5.3), (5.5, 4.4, 6.5), .26, WOOD_D); k.q([(x, .5, 10.2), (x, 7.0, 10.2), (x, 7.0, 10.6), (x, .5, 10.6)], '#16141a', 1, .03); k.timber((x, 6.3, 9.7), (6.6, 5.0, 11.0), .28, WOOD_D)
        with k.g(.2):
            k.rail(2.98, 4.85, 7.05, .5, 2.05, B, .42); k.beam(-5.5, 2.55, 6.45, 6.95, .46, B, .06); k.beam(2.95, 5.42, 6.45, 7.02, .44, B, .06)
            k.timber((2.35, .7, 4.35), (3.75, .7, 6.45), .36, B); k.timber((4.15, 1.6, 5.3), (4.85, 1.6, 6.3), .28, shade(W, .9))
        with k.g(0): k.beam(2.5, 2.9, 5.7, 12, .40, shade(B, .96), .06); k.beam(2.75, 2.95, 6.3, 12, .41, shade(B, .82), .04); k.beam(4.83, 5.37, 5.95, 12, .38, B, .06); k.beam(4.8, 5.4, 5.75, 6.5, .36, shade(B, 1.12), .05); k.beam(.85, 1.35, 5.85, 6.45, .4, B, .05)
    # its roof: one long slope that comes down to the river, with a turned-up end
    with k.at(FLAT, 1.6, 33):
        E = [(3.4, 11.55), (5.4, 10.85), (7.2, 10.05), (8.55, 9.45)]
        with k.g(.2): k.q([(2.6, 5.5, 11.3), (8.7, 5.5, 9.2), (8.7, 1.5, 9.3), (2.6, 1.5, 11.6)], '#0c0b10'); k.timber((5.4, 5.8, 9.9), (7.9, 2.0, 9.6), .2, WOOD_D, grain=0); 
        with k.g(.1):
            for t in (.14, .38, .60, .82): x, z = 3.4 + 5.15 * t, 11.55 - 2.1 * t; k.beam(x - .14, x + .2, z - .62, z - .22, 1.52, B, .045, .5)
        with k.g(0): k.timber((2.6, 1.5, 11.62), (8.75, 1.5, 9.18), .46, shade(B, .92)); 
        with k.g(-.1):
            top = [(3.0, 1.4, 12.3), (5.2, 1.4, 11.35), (7.0, 1.4, 10.55), (8.2, 1.4, 10.05), (9.1, 1.4, 9.85)]; low = [(9.1, 1.4, 9.45), (8.0, 1.4, 9.6), (6.6, 1.4, 10.1), (5.0, 1.4, 10.8), (3.0, 1.4, 11.65)]; k.q(top + low, TILE_D, 1, .05)
            for i in range(17):                                                                         # tiles that end at its edge
                t = i / 16; x, z = 3.0 + 5.95 * t, 11.72 - 2.22 * t - .16 * math.sin(math.pi * t) + .02; q = smooth([(x - .20, 1.38, z + .30), (x - .16, 1.38, z - .08), (x + .08, 1.38, z - .18), (x + .28, 1.38, z - .04), (x + .24, 1.38, z + .18)], 3); k.q(q, mix(TILE_L, RIDGE_L, .1 + .3 * r01(i)), 1, .035)
        with k.g(-.15):
            p = smooth([(3.0, 1.35, 12.6), (5.0, 1.35, 11.62), (6.8, 1.35, 10.72), (8.0, 1.35, 10.22), (8.8, 1.35, 10.06), (9.35, 1.35, 10.16), (9.72, 1.35, 10.52)], 6); q = smooth([(3.0, 1.35, 12.2), (5.0, 1.35, 11.22), (6.8, 1.35, 10.34), (8.0, 1.35, 9.82), (8.9, 1.35, 9.66), (9.58, 1.35, 9.88), (9.72, 1.35, 10.52)], 6); k.q(p + q[::-1], TILE_L, 1, .055); k.q(p + [tuple(a * .55 + b * .45 for a, b in zip(e, f)) for e, f in zip(p, q)][::-1], RIDGE_L)
            for i in range(3, len(p) - 6, 4): k.l([p[i], q[i]], INK, .03)
    with k.at(FLAT, 1.6, 35):                                                                              # its upper half: only seen from the leap off the white wall and on the map
        T = lambda x: 12.6 + (3.05 - x) * .49; r = k.r
        with k.g(.45): k.q([(-9.5, .9, 11.6), (3.4, .9, 11.6), (3.4, .9, T(3.4) - .5), (-9.5, .9, T(-9.5) - .5)], '#1b161c')
        with k.g(.4):
            for i in range(20): a = -9.5 + .6 * i; k.q([(a, .84, 11.9), (a + .57, .84, 11.9), (a + .57, .84, T(a + .57) - .5), (a, .84, T(a) - .5)], shade(W, r.uniform(.85, 1.12)), 1, .025)
            k.beam(-9.5, 2.9, 11.75, 12.2, .72, B, .05); k.beam(-9.5, -.4, 13.7, 14.0, .74, shade(B, .9), .045); k.timber((2.2, .74, 12.3), (-1.4, .74, 14.1), .24, B)
        k.window(-3.4, -1.6, 12.6, 13.6, .74, 5, 2, B, d=-.35)
        with k.g(-.12):
            k.timber((3.2, 1.45, T(3.2) - .75), (-9.5, 1.45, T(-9.5) - .75), .44, shade(B, .92))
            for i in range(33): x = 3.2 - .39 * i; z = T(x) - .55; k.q(smooth([(x + .20, 1.38, z + .22), (x + .16, 1.38, z - .10), (x - .08, 1.38, z - .12), (x - .28, 1.38, z + .06), (x - .24, 1.38, z + .32)], 3), mix(TILE_L, RIDGE_L, .1 + .3 * r01(i)), 1, .035)
        with k.g(-.14):
            k.q([(3.1, 1.36, T(3.1)), (-9.5, 1.36, T(-9.5)), (-9.5, 1.36, T(-9.5) - .4), (3.1, 1.36, T(3.1) - .4)], TILE_L, 1, .055); k.q([(3.1, 1.35, T(3.1)), (-9.5, 1.35, T(-9.5)), (-9.5, 1.35, T(-9.5) - .18), (3.1, 1.35, T(3.1) - .18)], RIDGE_L); k.l([(3.1, 1.34, T(3.1)), (-9.5, 1.34, T(-9.5))], INK, .055)
            for i in range(13): x = 2.2 - .9 * i; k.l([(x, 1.33, T(x)), (x - .16, 1.33, T(x) - .33)], INK, .03)
    with k.at(FLAT, 1.0, 34): k.lantern(7.95, 1.3, 9.15, 1.5, .42)
def r01(i): return random.Random(i * 7 + 1).random()


# ------------------------------------------------------------------ behind the houses: the far bank, the island with the tower that only the water shows
def far_row(k, x0, x1, y, seed, fog, tall=1.0):
    """an unbroken row of houses wall to wall, roofs at jumping heights, their fronts on many thin poles. Dark in the air, every window lit in the water"""
    s = k.s; r = random.Random(seed); x = x0; i = 0
    while x < x1:
        w = r.uniform(4.2, 7.6); zf = r.choice((1.4, 2.0, 2.6, 3.3)) + r.uniform(-.2, .3); h = r.choice((3.0, 3.8, 5.6, 6.6, 7.6)) * tall; zr = zf + h + r.uniform(2.0, 2.9); yy = y + r.uniform(-1.4, 1.6); d = r.uniform(-7, 7); white = r.random() < .36
        _far(k, x, yy, d, w, 6, zf, zf + h, zr, seed * 50 + i, fog + r.uniform(-.05, .05), white=white, lamps=0)
        if h > 5: F = Frame(x, yy, d); _low_roof(k, F, w, zf + h * .46, yy, fog)                       # two storeys: a narrow roof between them
        F = Frame(x, yy, d)
        with s.g(yy - .5, only='water'):                                                                # that evening every window was lit
            fl = [(zf + .5, zf + h * .40), (zf + h * .60, zf + h - .5)] if h > 5 else [(zf + h * .38, zf + h - .5)]
            for a, b in fl:
                m = max(2, int(w / 1.7))
                for j in range(m):
                    if r.random() < .86: u0 = .4 + (w - .8) * j / m; u1 = u0 + (w - .8) / m * .72; c = r.choice(('#ffb450', '#ffc26a', '#f79e42')); s.poly([F(u0, -.1, a), F(u1, -.1, a), F(u1, -.1, b), F(u0, -.1, b)], c, .92)
            q = F(w / 2, -.5, zf + h / 2); s.glow(*q, w * .8, '#ff9a4a', .30)
            for j in range(r.choice((1, 2, 2))): q = F(w * (j + .5) / 2, -.8, zf + h - .9); s.poly([(q[0] + .40 * math.cos(e), q[1], q[2] + .55 * math.sin(e)) for e in range(7)], '#ff7048'); s.glow(*q, 1.8, '#ff8a4a', .4)
        x += w * r.uniform(.90, .97); i += 1
def _low_roof(k, F, w, z, y, fog):
    s = k.s
    with s.g(y - .3, fog=fog):
        s.poly([F(-.5, -1.0, z - .1), F(w + .5, -1.0, z - .1), F(w + .3, .3, z + .75), F(-.3, .3, z + .75)], TILE)
        for i in range(int(w / .5)): a = i / int(w / .5); s.line([F(-.5 + (w + 1) * a, -1.0, z - .1), F(-.3 + (w + .6) * a, .3, z + .75)], TILE_D, .08, .8)
        s.line([F(-.7, -1.0, z + .2), F(-.5, -1.0, z - .06), F(w + .5, -1.0, z - .06), F(w + .7, -1.0, z + .2)], RIDGE, .13)
def far_bank(k):
    s = k.s
    far_row(k, 27, 69, 53.5, 5, .50); far_row(k, 33, 62, 58.5, 6, .64, 1.35); far_row(k, 91, 150, 50.5, 8, .48); far_row(k, 97, 140, 56, 9, .62, 1.3)
    s.haze(49, -2.8, 2.6, '#5a7691', .95, 13, x0=24, x1=220, cut=.18); s.haze(48.5, -2.6, .7, '#6885a0', .60, 17, x0=24, x1=220, cut=.3); s.haze(34, -2.3, -.7, '#5f7c98', .34, 14, x0=34, x1=200)
ISLE = (77, 47)
def island(k):
    s = k.s; X, Y = ISLE
    with k.at(Frame(X, Y, 0), Y, 9, fog=.24):
        with k.g(4): k.q([(-9, 4, WATER), (9, 4, WATER), (7.6, 4, -.9), (4, 4, -.5), (-5, 4, -.4), (-8, 4, -1)], '#26333d')
        with k.g(1): k.q([(-8.6, 0, WATER), (8.8, 0, WATER), (7.4, 0, -1.15), (5.2, 0, -.9), (-5.4, 0, -.85), (-7.8, 0, -1.2)], '#38444c'); [k.grass(x, 0, -1.2, .5, .9, 9, '#33463f') for x in (-8, -7.2, -6.6, 6.4, 7.3, 8)]
        with k.g(0):
            k.stone(-5.6, 5.6, -1.2, .1, -1, .66, '#7b8088', .2, ink=.06); k.q([(-5.8, -1, .1), (5.8, -1, .1), (5.3, 3, .1), (-5.3, 3, .1)], '#969aa3', 1, .05); k.stone(-5.1, 5.1, .1, 1.0, -.2, .5, '#83878f', .1, ink=.06); k.q([(-5.3, -.2, 1.0), (5.3, -.2, 1.0), (4.9, 2.6, 1.0), (-4.9, 2.6, 1.0)], '#a3a7af', 1, .05)
            for i in range(5): k.f(-1.3, 1.3, WATER + .35 * i, WATER + .35 * (i + 1), -2.4 + .28 * i, shade('#8f939b', .8 + .06 * i)); k.l([(-1.3, -2.4 + .28 * i, WATER + .35 * (i + 1)), (1.3, -2.4 + .28 * i, WATER + .35 * (i + 1))], '#b5b9c0', .07)
        with k.g(-.2):
            for u in (-4.7, -1.65, 1.65, 4.7): k.beam(u - .28, u + .28, 1.0, 1.5, -.3, '#8a8e96', .05, 0)                                          # foot stones of pillars that are not there
            k.bush(-4.6, -1.2, .1, .8, .4, 16, .4, 3, up=True); k.bush(4.9, -1.2, -.6, .7, .5, 16, .4, 4, up=True)
    s.haze(45, -2.2, -1.0, '#64819f', .35, 31, x0=62, x1=94)
def tower(k, top=20.8, n=7):
    """a slender pale river tower, seven slim storeys, a lamp at every corner of its thin roofs. Only the water has it"""
    s = k.s; X, Y = ISLE; z = 1.0; hs = [2.85 - .17 * i for i in range(n)]; f = (top - 3.4 - z) / sum(hs); W0 = 3.0; LN = '#5d4436'; ST, SD, SH = '#f1dcae', '#cfae80', '#fff3d2'
    with k.at(Frame(X, Y, 0), Y - 1, 5, only='water'):
        with k.g(3): s.glow(X, Y, 11, 15, '#ffa45a', .40); s.glow(X, Y, 6, 8, '#ffb870', .30)
        for i in range(n):
            h = hs[i] * f; w = W0 * (1 - .078 * i); w1 = W0 * (1 - .078 * (i + 1)); c = .46 * w; zr = z + h * .80; e = w + 1.05
            with k.g(1.0 - i * .1):
                k.f(-w, -c, z, zr, .02, SD); k.f(c, w, z, zr, .02, SD); k.f(-c, c, z, zr, 0, ST)                      # three of its eight sides
                k.f(-w, w, zr - .22, zr + .05, -.01, '#e08a4a', .75)
                arch = lambda u, q, z0, z1: [(u - q, -.03, z0), (u - q, -.03, z1 - q)] + [(u - q * math.cos(math.pi * j / 8), -.03, z1 - q + q * math.sin(math.pi * j / 8)) for j in range(9)] + [(u + q, -.03, z0)]
                k.q(arch(0, .50 - .03 * i, z + .1, zr - .28), '#ffb45a', 1, 0); k.q(arch(0, .36 - .02 * i, z + .1, zr - .45), '#fff6da'); p = arch(0, .50 - .03 * i, z + .1, zr - .28); k.l(p, LN, .075)
                for u in (-.73 * w, .73 * w): p = arch(u, .24, z + .55, zr - .45); k.q(p, '#ffc060'); k.l(p + p[:1], LN, .055)
                for u in (-w, -c, c, w): k.l([(u, -.04, z), (u, -.04, zr)], LN, .085)
                k.l([(-w - .28, -.3, z + .50), (w + .28, -.3, z + .50)], '#9a6a4c', .09); k.l([(-w - .28, -.3, z + .06), (w + .28, -.3, z + .06)], '#8a5c44', .12); m = int(w * 3)
                for j in range(m + 1): u = -w - .2 + (2 * w + .4) * j / m; k.l([(u, -.3, z + .05), (u, -.3, z + .5)], '#9a6a4c', .05)
            with k.g(.6 - i * .1):
                q = zr; P = smooth([(-e - .55, -1, q + .95), (-e - .28, -1, q + .34), (-e + .30, -1, q + .06), (-c, -1, q - .04), (0, -1, q - .06), (c, -1, q - .04), (e - .30, -1, q + .06), (e + .28, -1, q + .34), (e + .55, -1, q + .95)], 5); T = z + h
                up = [(w1 + .10, .4, T), (-w1 - .10, .4, T)] if i < n - 1 else [(.22, 1, T + 1.1), (-.22, 1, T + 1.1)]; k.q(P + up, '#31405c'); k.l(P + up + P[:1], '#171d2e', .075)
                for j in range(1, 12): v = j / 12; a = P[int(v * (len(P) - 1))]; g = up[1][0] + (up[0][0] - up[1][0]) * v; k.l([a, (g, .4, up[0][2])], '#4a5b7c', .055)
                k.l([(a, b - .02, c_ + .02) for a, b, c_ in P], '#c4cede', .13)
                for u in (-e - .30, e + .30): k.l([(u, -1.05, q + .3), (u, -1.05, q - .05)], '#2a2024', .05); k.q([(u + .23 * math.cos(j * .7), -1.05, q - .32 + .32 * math.sin(j * .7)) for j in range(9)], '#ff8a4c'); k.q([(u + .12 * math.cos(j * .7), -1.06, q - .36 + .17 * math.sin(j * .7)) for j in range(9)], '#fff0c4')
            with k.g(.55 - i * .1):
                for u in (-e - .30, e + .30): s.glow(X + u, Y - 1.1, q - .32, 1.5, '#ff9a55', .42)
            z = z + h
        with k.g(-.4): zz = z + 1.0; k.l([(0, .5, zz - .2), (0, .5, zz + 2.3)], '#f0cf8a', .17); [k.q([(q * math.cos(j * .7), .4, zz + b + q * .8 * math.sin(j * .7)) for j in range(9)], '#ffe6ac') for b, q in ((.25, .42), (.85, .31), (1.35, .21))]
# ------------------------------------------------------------------ the lane, the white wall, the cloths
def coping(k, u0, u1, z, v0=-1.0, v1=1.2, over=.28, step=.42, ends=(1, 1)):
    """the tiled top of a white wall, she runs on it"""
    n = max(2, int(round((u1 - u0 + 2 * over) / step))); a, b = u0 - over, u1 + over
    with k.g(.02): k.q([(a, v0 - .25, z - .42), (b, v0 - .25, z - .42), (b, v0 + .15, z - .36), (a, v0 + .15, z - .36)], TILE_D); k.f(u0, u1, z - .72, z - .42, v0 - .02, INK, .55)
    with k.g(0): k.tiles((a, v0 - .30, z - .40), (b, v0 - .30, z - .40), (b, v0 + .45, z - .04), (a, v0 + .45, z - .04), 2, n, .0, ink=.03)
    with k.g(-.01): k.q([(a, v0 + .3, z - .06), (b, v0 + .3, z - .06), (b, v0 + .9, z + .0), (a, v0 + .9, z + .0)], RIDGE, 1, .045); k.beam(a, b, z - .14, z + .0, v0 + .28, RIDGE, .045, 0); [k.l([(a + (b - a) * i / n, v0 + .27, z - .14), (a + (b - a) * i / n, v0 + .27, z)], INK, .03) for i in range(n)]
def lane(k):
    s = k.s
    H = lambda x: 2 - 3 * max(0, min(1, (x - 24) / 6))
    with k.at(FLAT, 2.4, 61):                                                                              # the paved lane down to the water
        with k.g(.2): k.slabs(21.9, 24.1, -1.4, 3.0, 2, 1.1, STONE_L, .06, .1, 3); k.slabs(24, 30.2, -1.4, 3.0, 0, 1.0, STONE_L, .06, .1, 3, up=H)
        with k.g(-3.9):
            for i in range(13): a, b = 24.0 + .48 * i, 24.0 + .48 * (i + 1); z = H((a + b) / 2)
            p = [(22, -1.42, 2), (24, -1.42, 2), (30, -1.42, -1), (30.4, -1.42, -1), (30.4, -1.42, WATER), (22, -1.42, WATER)]; k.q(p, JOINT)
            r = k.r
            for j in range(6):
                z1 = 2 - .62 * j; z0 = z1 - .62; u = 21.95 + (j % 2) * .0
                while u < 30.3:
                    e = min(30.4, u + r.uniform(.7, 1.7)); top = H(e); hi = min(z1, top - .06)
                    if hi - z0 > .12 and z0 >= WATER - .4: k.q([(u + .03, -1.43, max(z0, WATER) + .03), (e - .03, -1.43, max(z0, WATER) + .03), (e - .03, -1.43, min(hi, H(e) - .05)), (u + .03, -1.43, min(z1 - .03, H(u) - .05))], shade(mix(STONE, STONE_D, r.random() * .6), r.uniform(.9, 1.1)), 1, .02); r.random() < .4 and k.moss(u + .05, e - .05, max(z0, WATER) + .03, max(z0, WATER) + .3, -1.44)
                    u = e
            k.l([(22, -1.44, 1.98), (24, -1.44, 1.98), (30, -1.44, -1.02)], '#a5a3aa', .07); k.moss(24.6, 30.4, WATER, -1.25, -1.45)
def firewall(k):
    """the white wall between two houses: its foot stands back behind the lane, an arch through it; its upper part comes forward over the lane on stone brackets"""
    s = k.s; r = random.Random(8)
    with k.at(FLAT, 1.9, 62):
        with k.g(.1):                                                                                      # the foot with its arch
            ax, ar, L, R = 27.5, 2.25, 24.55, 30.4; A = [(ax - ar * math.cos(math.pi * i / 16), 1.9, 2.4 + 2.5 * math.sin(math.pi * i / 16)) for i in range(17)]
            k.q([(L, 1.9, .8), (L, 1.9, 6.2), (ax, 1.9, 6.2)] + A[8::-1] + [(ax - ar, 1.9, .3)], shade(PLASTER, .80)); k.q([(ax, 1.9, 6.2), (R, 1.9, 6.2), (R, 1.9, -1.2), (ax + ar, 1.9, -1.2)] + A[:7:-1], shade(PLASTER, .80))
            k.patches(L + .05, ax - ar, .9, 6.1, 1.89, .8); k.patches(ax + ar, R - .05, -.5, 6.1, 1.89, .8)
            for i in range(15): a0, a1 = math.pi * i / 15, math.pi * (i + 1) / 15; q = lambda a, R: (ax - R * math.cos(a), 1.86, 2.4 + R * 1.11 * math.sin(a)); k.q([q(a0 + .015, ar), q(a1 - .015, ar), q(a1 - .015, ar + .5), q(a0 + .015, ar + .5)], shade(STONE, r.uniform(.8, 1.1)), 1, .03)
            k.stone(ax - ar - .55, ax - ar, .4, 2.45, 1.85, .5, STONE, .2, ink=.04); k.stone(ax + ar, ax + ar + .55, -1.2, 2.45, 1.85, .5, STONE, .4, ink=.04)
        for u in (24.8, 26.6, 28.4, 30.1):                                                                 # brackets
            with k.g(-.6): k.q([(u - .22, 1.6, 4.6), (u + .22, 1.6, 4.6), (u + .22, -.9, 5.6), (u + .22, -.9, 6.0), (u - .22, -.9, 6.0), (u - .22, -.9, 5.6)], shade(STONE, .75), 1, .05); k.beam(u - .22, u + .22, 5.55, 6.0, -.92, STONE, .05, 0)
        with k.g(-.4): k.q([(24.1, -1, 6.0), (30.1, -1, 6.0), (30.1, 1.9, 6.0), (24.6, 1.9, 6.0)], '#15161d')
    with k.at(FLAT, -.9, 63):                                                                              # the upper wall, stepped
        P = [(24, 6), (30, 6), (30, 9), (28, 9), (28, 11), (26, 11), (26, 14), (25, 14), (25, 15), (24, 15)]
        with k.g(.05):
            k.q([(a, -.95, b) for a, b in P], PLASTER, 1, .06)
            k.patches(24.1, 29.9, 6.1, 8.3, -.96); k.patches(24.1, 27.9, 8.4, 10.3, -.96); k.patches(24.1, 25.9, 10.5, 13.3, -.96)
            for u0, u1, z in ((28, 30, 9), (26, 28, 11), (24, 26, 14)): k.f(u0, u1, z - 1.0, z - .7, -.965, PLASTER_D, .8)
            k.f(24, 30, 6, 6.35, -.97, shade(STONE, .9)); k.l([(24, -.975, 6.35), (30, -.975, 6.35)], INK, .035)
            q = [(26.1 + .62 * math.cos(i * .262), -.97, 8.0 + .62 * math.sin(i * .262)) for i in range(24)]; k.q(q, '#15161d', 1, .06); k.l([(25.5, -.975, 8), (26.7, -.975, 8)], shade(STONE, .9), .09); k.l([(26.1, -.975, 7.4), (26.1, -.975, 8.6)], shade(STONE, .9), .09)      # a round window with a stone cross
        coping(k, 28, 30.0, 9); coping(k, 26, 28, 11); coping(k, 24, 26, 14)
        with k.g(-.02): k.f(24, 25, 14, 14.6, -.95, PLASTER); k.fr(24, 25, 14, 14.6, -.95, .05)
        with k.g(-.03):                                                                                    # its turned-up end
            a = smooth([(25.5, -.98, 14.75), (24.9, -.98, 14.95), (24.2, -.98, 15.05), (23.7, -.98, 15.35), (23.35, -.98, 16.0)], 5); b = smooth([(25.5, -.98, 14.45), (24.9, -.98, 14.6), (24.1, -.98, 14.7), (23.5, -.98, 15.0), (23.35, -.98, 16.0)], 5); k.q(a + b[::-1], RIDGE, 1, .055); k.q(a + [tuple(x * .55 + y * .45 for x, y in zip(e, f)) for e, f in zip(a, b)][::-1], RIDGE_L); k.q([(24, -.97, 14.75), (25.3, -.97, 14.75), (25.3, .4, 15.0), (24, .4, 15.0)], RIDGE, 1, .04)
        with k.g(-.04): k.bush(29.5, -1.0, 6.3, .7, .4, 22, .34, 21); k.bush(24.4, -1.0, 9.6, .35, .7, 20, .3, 22)
def cloths(k, shadow=None):
    """long blue cloths drying in the yard behind the wall"""
    s = k.s
    with k.at(FLAT, 2.6, 71):
        with k.g(.3):
            k.timber((25.3, 2.7, 8), (25.3, 2.7, 21.2), .32, BAMBOO); k.timber((33.4, 2.7, 15.2), (33.4, 2.7, 21.3), .32, BAMBOO)
            k.timber((24.7, 2.65, 20.6), (34.1, 2.65, 20.9), .26, BAMBOO); k.timber((24.7, 3.2, 17.2), (34.1, 3.2, 17.4), .2, shade(BAMBOO, .7))
        r = random.Random(6)
        for i, (x, w, lo) in enumerate(((25.6, 1.45, 9.4), (27.2, 1.45, 8.6), (28.8, 1.45, 8.0), (30.4, 1.4, 12.4), (31.9, 1.4, 12.4))):
            hi = 20.7; n = 14; sw = lambda t, e: x + e * w + .32 * t * t * math.sin(2.2 * t + i * 1.3) + .06 * math.sin(9 * t + i) * t; Z = lambda t: hi + (lo - hi) * t; c = shade(INDIGO, r.uniform(.85, 1.15)); y = 2.6 - .02 * i
            with k.g(.2 - .02 * i):
                k.q([(sw(j / n, 0), y, Z(j / n)) for j in range(n + 1)] + [(sw(j / n, 1), y, Z(j / n)) for j in range(n, -1, -1)], c)
                for e0, e1, m in ((0, .13, 1.32), (.36, .52, .74), (.78, 1, .8)): k.q([(sw(j / n, e0), y - .005, Z(j / n)) for j in range(n + 1)] + [(sw(j / n, e1 - .04 * math.sin(j)), y - .005, Z(j / n)) for j in range(n, -1, -1)], shade(c, m), .8)
                t = .05 + .03 * (i % 3); j = i
                while t < .95:                                                                              # its pattern: a hat, a wave, a hat
                    X = sw(t, .5); q = w * .27
                    if j % 2 == 0: k.q([(X - q, y - .01, Z(t) - .16), (X + q, y - .01, Z(t) - .16), (X + .04, y - .01, Z(t) + .22), (X - .04, y - .01, Z(t) + .22)], CHALK, .82)
                    else:
                        for o in (0, .17): k.l(smooth([(X + q * 1.3 * a, y - .01, Z(t) - o + .07 * (1 if b % 2 else -1)) for b, a in enumerate((-1, -.5, 0, .5, 1))], 4), CHALK, .055, .8)
                    t += .078; j += 1
                k.l([(sw(j / n, 0), y - .01, Z(j / n)) for j in range(n + 1)], INK, .045); k.l([(sw(j / n, 1), y - .01, Z(j / n)) for j in range(n + 1)], INK, .045); k.l([(sw(1, 0), y - .01, lo), (sw(1, 1), y - .01, lo)], INK, .05)
        if shadow is not None:                                                                             # somebody walks behind them, the moon throws his shadow on the cloth
            x, z = shadow; k0 = 1.55
            with k.g(-.1):
                pts = lambda P: k.q([(x + a * k0, 2.45, z + b * k0) for a, b in P], '#080d24', .74)
                pts([(-.62, 1.66), (.62, 1.66), (.05, 2.02), (-.05, 2.02)]); pts(smooth([(-.12, 1.68), (-.26, 1.36), (-.32, .9), (-.36, .55), (.34, .55), (.28, .95), (.24, 1.36), (.12, 1.68)], 3)); pts([(-.26, .58), (-.02, .58), (-.20, 0), (-.42, 0)]); pts([(.04, .58), (.3, .58), (.46, .02), (.24, .0)]); pts([(.2, 1.3), (.30, 1.24), (.98, 1.9), (.92, 1.98)]); pts([(.55, -.1), (.61, -.1), (1.18, 2.9), (1.12, 2.9)])
# ------------------------------------------------------------------ under the houses: stage, washing stones, landing, hoist, wheel
def below(k, u0, u1, z, v0, v1, n=9, a=.22, seed=1):
    """the light that comes up out of the water: soft, with thin moving lines in it"""
    r = random.Random(seed)
    for i in range(max(2, int((u1 - u0) / 2.2))): x, y, w = k.F(u0 + (u1 - u0) * (i + .5) / max(2, int((u1 - u0) / 2.2)), (v0 + v1) / 2, z); k.s.glow(x, y, w, 2.6, '#ff9440', a * 1.1, .34)
    for i in range(n * 2):
        x, y = r.uniform(u0, u1), r.uniform(v0, v1); w = r.uniform(.5, 1.3); d = r.uniform(.04, .10); o = r.uniform(0, 6); p = [(max(u0, min(u1, x - w + 2 * w * j / 9)), max(v0, min(v1, y + .16 * math.sin(j * .8 + o))), z) for j in range(10)]; k.s.poly([k.F(*q) for q in p] + [k.F(q[0], q[1] + d * math.sin(math.pi * j / 9), q[2]) for j, q in list(enumerate(p))[::-1]], '#ffb060', a * r.uniform(.6, 1.3), add=True)
def warm(k, u0, u1, z0, z1, v, a=.16, n=6, up=False, c='#ff9040'):
    """a warm light from below that fades upwards"""
    for i in range(n): t = (i + 1) / n; k.s.poly([k.F(u0, v, z0), k.F(u1, v, z0), k.F(u1, v, z0 + (z1 - z0) * t), k.F(u0, v, z0 + (z1 - z0) * t)], c, a / n * 1.6, add=True)
def undercroft(k):
    s = k.s; r = random.Random(12)
    with k.at(FLAT, 8.4, 81, fog=.16):                                                                              # its back stands on the bank: a wall of old stone. In front of it nothing but poles
        with k.g(.8): k.stone(26.0, 38.4, WATER, 6.0, 8.4, .92, '#2b3541', .10, ink=0, dark=.05, long=1.5, gap=.035)
        with k.g(.75): k.stone(38.3, 39.6, WATER, 3.2, 8.3, .92, '#2b3541', .3, ink=0, gap=.035); k.stone(39.5, 40.7, WATER, .6, 8.2, .92, '#2b3541', .4, ink=0, gap=.035); k.bush(38.9, 8.1, 3.4, .8, .5, 18, .4, 77, tones=('#1c2a2c', '#2f4540', '#456050')); [k.moss(x, x + 3, WATER, -.9, 8.25, a=.7, c='#2a3a34') for x in (27, 31, 35)]
        with k.g(.7): [s.glow(x, 8.0, WATER + .1, 3.4, '#c97a3c', .20, .45) for x in (29, 33, 37)]
    with k.at(FLAT, 7.5, 81):                                                                              # dark floor over her head
        with k.g(.6): k.q([(29.6, -1.3, 6.0), (46.2, -1.3, 6.0), (46.2, 8, 6.0), (29.6, 8, 6.0)], '#17131a'); [k.q([(u - .13, -1.2, 5.98), (u + .13, -1.2, 5.98), (u + .13, 8, 5.98), (u - .13, 8, 5.98)], '#2a2129', 1, .03) for u in (31.4, 34.2, 37.0, 39.8, 42.6, 45.4)]; below(k, 30, 46, 5.97, 0, 7.5, 34, .34, 3)
        with k.g(-2.7):                                                                                    # the poles: thin fir trunks, crooked, of unequal length, each on a footing of its own
            for u, l in ((30.8, .5), (32.7, -.4), (34.9, .7), (36.2, -.6), (38.0, .4)): k.timber((u + l, 4.8, WATER), (u, 4.8, 6), .20, '#33303a', ink=.03, grain=.3)
        s.haze(4.4, -2.0, -.2, '#7a6f6c', .30, 24, x0=26, x1=54)
        with k.g(-5.4):
            for i, (u, l, w, f) in enumerate(((30.7, .30, .28, .25), (31.9, -.55, .24, 0), (34.0, .22, .30, .4), (35.6, -.30, .25, 0), (37.6, .55, .27, .2), (38.6, -.20, .30, .55), (40.4, .35, .26, 0), (45.75, -.25, .30, .3))):
                if f: k.stone(u + l - .36, u + l + .36, WATER, WATER + f + .1, 1.98, .4, STONE_D, .8, ink=.035)
                m = .45 + .1 * r01(i); k.timber((u + l, 2.1, WATER + f), (u + l * .35 + .10 * (-1) ** i, 2.1, WATER + 7.8 * m), w, '#5a4a52', ink=.04, grain=.8); k.timber((u + l * .35 + .10 * (-1) ** i, 2.1, WATER + 7.8 * m - .1), (u, 2.1, 6.0), w * .92, '#5a4a52', ink=.04, grain=.8)
                if i % 3 == 0: z = WATER + 7.8 * m; k.beam(u + l * .35 + .10 * (-1) ** i - w * .62, u + l * .35 + .10 * (-1) ** i + w * .62, z - .22, z + .14, 2.05, '#8a7458', .03, 0); [k.l([(u + l * .35 + .10 * (-1) ** i - w * .6, 2.04, z - .14 + .1 * j), (u + l * .35 + .10 * (-1) ** i + w * .6, 2.04, z - .12 + .1 * j)], '#4a3a30', .025) for j in range(3)]        # mended with a rope
                k.moss(u + l - w * .5, u + l + w * .5, WATER, WATER + .7 + f * .4, 2.05); k.ripple(u + l, 2.0, w * 1.2)
            for u, q in ((34.0, 1), (38.6, -1), (45.75, -1)): k.timber((u, 2.05, 4.6), (u + 1.1 * q, 2.05, 5.95), .2, '#5a4a52', ink=.04)
    # what the water has under the houses: lamps along the beam, the evening's washing
    for u in (32.4, 35.4, 38.6, 41.8):
        with k.at(FLAT, 3.4, 82): k.lantern(u, 3.4, 5.6, 1.15, 1.0, only='water')
    with s.g(3.0, only='water'): s.glow(37, 3, 3.5, 7, '#ff9a4a', .30)
    for u, y, z, sd in ((33.0, -1.35, -1, 4), (42.2, -1.35, -1, 9)): washer(k, u, y, z, sd)
    k.at(FLAT, 1.0, 1); 
    with k.at(FLAT, .6, 1): k.person(31.0, -1.2, -1, 1.7, 21, lamp='hand', way=1); k.person(44.2, -1.2, -1, 1.72, 27, lamp='stick', way=1); k.person(45.4, -1.1, -1, 1.2, 28, way=1)
    # stage, washing stones, landing
    with k.at(FLAT, -1.2, 83):
        for u in (30.7, 32.3, 33.7):
            with k.g(.4): k.post(u, -.9, WATER, -1.2, .5)
        k.deck(29.9, 34.05, -1, -1.45, 1.6, .30)
        with k.at(FLAT, 0, 86): stones(k, 34.1, 41.0, 1.4, 5, rough=.75, rows=((-2.3, -.95), (-.45, .85)))        # washing stones: worn round, the same sort of stone as on the drowned road
        for u in (41.4, 43.6, 45.9):
            with k.g(.4): k.post(u, -.9, WATER, -1.2, .55)
        k.deck(41, 46.0, -1, -1.45, 1.6, .32)
        with k.g(2.6): k.slabs(46, 50.1, -1.4, 1.6, -1.3, 1.2, STONE_L, .06, .1, 2)
        with k.g(.02): k.stone(46.0, 50.1, WATER, -1.3, -1.4, .5, STONE, .5, ink=.05)
    boat_over(k)
def washer(k, x, y, z, seed):
    """a woman who kneels at the edge and rinses a red cloth. Only the water has her"""
    r = random.Random(seed); w = 1 if seed % 2 == 0 else -1; X = lambda a, b: (x + w * a, y, z + b); c = r.choice(('#7a6a58', '#7f7468')); ln = .035
    with k.at(FLAT, y, seed, only='water'):
        with k.g(0):
            k.q(smooth([X(-.62, .02), X(-.55, .42), X(-.25, .58), X(.18, .40), X(.30, .05)], 3), '#4c4660', 1, ln); k.q(smooth([X(-.42, .42), X(-.40, .95), X(-.12, 1.18), X(.14, 1.08), X(.12, .75), X(-.02, .44)], 3), mix(c, '#ffc27a', .3), 1, ln); k.l([X(.02, 1.0), X(.42, .72), X(.66, .30)], INK, .15); k.l([X(.02, 1.0), X(.42, .72), X(.68, .30)], mix(c, '#ffd29a', .45), .11)
            k.q([X(.16 + .16 * math.cos(i * .6), 1.30 + .17 * math.sin(i * .6)) for i in range(11)], '#eeb080', 1, ln); k.q(smooth([X(.28, 1.44), X(.14, 1.56), X(-.06, 1.52), X(-.16, 1.34), X(-.26, 1.20), X(-.04, 1.18), X(.06, 1.36)], 3), '#3f569c', 1, ln); k.l(smooth([X(.24, 1.42), X(.08, 1.47), X(-.10, 1.36)], 3), '#93a4d6', .035)
            k.q(smooth([X(.52, .34), X(.78, .36), X(.98, .02), X(1.12, -.40), X(1.02, -.78), X(.82, -.74), X(.78, -.2)], 3), '#3a52a0', 1, ln); k.l([X(.66, .28), X(.90, .0), X(.96, -.70)], '#a9b8e2', .04); [k.q([X(.93 - .07, a - .04), X(.93 + .07, a - .04), X(.93, a + .07)], '#c9d4f2') for a in (-.15, -.38, -.6)]
        x2, _, z2 = X(-.9, 0); k.lantern(x2, y, z + 1.0, .5, 1.0, only='water', tassel=False)
def boat_over(k):
    """an upturned boat on two trestles, freshly tarred"""
    with k.at(FLAT, -.6, 85):
        for u in (31.5, 33.4):
            with k.g(.3): k.timber((u - .35, .5, -1), (u, .5, .35), .16, BEAM); k.timber((u + .35, -.4, -1), (u, -.4, .35), .16, BEAM); k.timber((u - .35, -.45, -1), (u, -.45, .35), .16, BEAM)
        with k.g(0):
            top = smooth([(30.55, -.6, .28), (31.1, -.6, .78), (32.0, -.6, 1.0), (33.2, -.6, 1.0), (34.0, -.6, .74), (34.45, -.6, .24)], 6); k.q(top + [(34.3, -.6, .12), (32.5, -.6, .2), (30.7, -.6, .12)], '#241f27', 1, .055); m = len(top)
            for e in (.35, .62): k.l([(a, -.61, .16 + (b - .16) * e) for a, _, b in top[2:-2]], '#3b333d', .04)
            k.l([(a, -.61, b - .03) for a, _, b in top[3:-3]], '#7b8597', .055); k.q([(31.6, -.61, .5), (32.3, -.61, .55), (32.2, -.61, .72), (31.7, -.61, .70)], '#59636f', .8)
        with k.g(-.1): k.beam(34.0, 34.35, -1.0, -.62, -1.0, WOOD, .04); k.l([(34.12, -1.0, -.62), (34.3, -1.0, .0)], '#7a5a48', .05)
WHEEL = (43.1, 7.2, 2.5, 4.7)
def wheel(k, turn=.12):
    """the great water wheel, whole, in the blue mist behind the poles: two rims, ten thin spokes, buckets, dripping. A rope runs from its axle to the hoist"""
    s = k.s; cx, cy, cz, R = WHEEL; n = 10; W, WL = '#3d4452', '#5a6474'
    P = lambda a, q, v: (cx + q * math.cos(a), cy + v, cz + q * math.sin(a))
    with k.at(FLAT, cy, 91, fog=.34):
        def rim(v, c, ink):
            for q0, q1 in ((R, R - .24), (R - .82, R - .98)):
                for i in range(40): a, b = turn + i * math.pi / 20, turn + (i + 1) * math.pi / 20; k.q([P(a, q0, v), P(b, q0, v), P(b, q1, v), P(a, q1, v)], shade(c, .95 + .1 * r01(i) + .22 * math.sin(a)))
                for q in (q0, q1): k.l([P(turn + i * math.pi / 40, q, v) for i in range(81)], '#1a2029', ink)
            for i in range(n): a = turn + i * 2 * math.pi / n; k.timber(tuple(P(a, .35, v)), tuple(P(a, R - .2, v)), .12, c, ink=ink * .8, grain=0)
        with k.g(.9): rim(1.1, shade(W, .72), .02)
        with k.g(.5):
            for i in range(24): a = turn + i * math.pi / 12; k.q([P(a, R + .30, 0), P(a, R + .30, 1.1), P(a + .06, R - .9, 1.1), P(a + .06, R - .9, 0)], shade(WL, .66 + .35 * abs(math.cos(a))), 1, .02)
        with k.g(.2): rim(0, W, .028); k.q([P(i * .4, .62, -.05) for i in range(16)], WL, 1, .035); k.q([P(i * .4, .26, -.1) for i in range(16)], '#20262f', 1, .03)
        with k.g(.1):                                                                                      # wet: the moon on its upper rim, drops
            k.l([P(math.pi * (.22 + .56 * i / 20), R - .02, -.02) for i in range(21)], '#a9bdd4', .06, .9); r = random.Random(2)
            for i in range(24): a = r.uniform(-1.2, 1.2); x, y, z = P(a, R + .1, .3); l = r.uniform(.3, 1.6); k.l([(x, y, z), (x, y, max(WATER, z - l))], '#b4c8dc', .03, .6)
    with k.at(FLAT, 4.4, 91), k.g(0):
        for o in (0, .32): k.l([(43.1 + o, 6.6, 2.5 + .26 - o), (47.7 + o * 1.6, 1.4, 11.45 - o)], INK, .075); k.l([(43.1 + o, 6.6, 2.5 + .26 - o), (47.7 + o * 1.6, 1.4, 11.45 - o)], '#8a7a66', .04)
def hoist(k, z=-1.0):
    """the sack hoist: the wheel turns its drum, a platform hangs from it on four ropes. The light of the water gate falls on it"""
    with k.at(FLAT, 1.4, 92):
        with k.g(0):
            for u in (46.15, 49.75): k.beam(u - .13, u + .13, -1, 13, 1.4, shade(BEAM, .95), .05)
            k.beam(45.8, 50.1, 11.3, 11.6, 1.35, BEAM, .05); k.q([(48 + .55 * math.cos(i * .45), 1.2, 11.0 + .55 * math.sin(i * .45)) for i in range(14)], '#5c4b52', 1, .05); k.l([(48, 1.1, 11), (48, 1.1, 11.01)], INK, .2)
        with k.g(-.05):                                                                                    # a white arrow on a board, painted by those who worked here. It stands clear of the platform
            k.beam(44.86, 45.10, -1, 1.2, 1.32, '#5a4a52', .045, .4); k.beam(44.42, 45.54, .75, 2.95, 1.28, '#4a3a42', .05, .5); U = lambda a, b: (44.98 + a, 1.26, 1.85 + b); k.q([U(-.13, -.75), U(.13, -.72), U(.12, .10), U(.40, .08), U(.02, .82), U(-.40, .10), U(-.13, .10)], '#e9e6da')
    with k.at(FLAT, -.9, 93):
        ap = (48, .1, z + 4.3); R1, R2 = '#d9b98a', INK
        with k.g(1.4): [(k.l([p, ap], R2, .11), k.l([p, ap], R1, .06)) for p in ((46.25, 1.2, z), (49.75, 1.2, z))]; k.l([ap, (48, .3, 10.6)], R2, .13); k.l([ap, (48, .3, 10.6)], R1, .075)
        with k.g(1.3): k.q([(48 + .16 * math.cos(i * .7), .08, z + 4.3 + .16 * math.sin(i * .7)) for i in range(9)], '#4a4a52', 1, .05)
        with k.g(1.75): k.q([(46.05, -1.1, z), (49.95, -1.1, z), (49.95, 1.3, z), (46.05, 1.3, z)], mix(DECK_L, '#ffb878', .30), 1, .05); [k.l([(u, -1.1, z), (u, 1.3, z)], INK, .035) for u in (46.7, 47.35, 48, 48.65, 49.3)]
        with k.g(1.7, only='air'): k.s.poly([k.F(47.0, -1.1, z + .01), k.F(49.95, -1.1, z + .01), k.F(49.95, 1.3, z + .01), k.F(48.0, 1.3, z + .01)], '#ffa850', .28, add=True)
        with k.g(0): k.beam(46.0, 50.0, z - .30, z, -1.15, mix(DECK_F, '#c98a5a', .25), .055); k.l([(46.05, -1.17, z - .03), (49.95, -1.17, z - .03)], '#f0d2ac', .06)
        with k.g(-.01): [(k.l([p, (ap[0], -.2, ap[2])], R2, .10), k.l([p, (ap[0], -.2, ap[2])], R1, .055)) for p in ((46.12, -1.05, z), (49.88, -1.05, z))]
def millfoot(k):
    """the mill's stone foot with the barred water gate, its wall above"""
    s = k.s
    with k.at(FLAT, -1.2, 95):
        with k.g(.6): k.f(50.05, 53.6, WATER, 5, .9, '#0f1016')
        with k.g(.45, cull=((53.1, 0, 0), (1, 0, 0))):
            for i in range(11): z = WATER + .63 * i; [k.q([(53.1, a, z), (53.1, min(1.1, a + .8), z), (53.1, min(1.1, a + .8), z + .63), (53.1, a, z + .63)], shade(STONE_D, .7 + .3 * r01(i * 4 + j)), 1, .035) for j, a in enumerate((-1.2, -.4, .4))]
            [k.q([(53.1, -1.2 + .46 * j, 5.23), (53.1, -.74 + .46 * j, 5.23), (53.1, -.74 + .46 * j, 12.6), (53.1, -1.2 + .46 * j, 12.6)], shade(WOOD, .6 + .2 * r01(j)), 1, .025) for j in range(5)]
            k.q([(53.1, -1.2, 12.6), (53.1, 1.1, 12.6), (53.1, 1.1, 15.9), (53.1, -1.2, 15.9)], shade(PLASTER_D, .85), 1, .04); k.q([(53.1, -.8, 15.9), (53.1, 1.1, 15.9), (53.1, 1.1, 16.6), (53.1, -.8, 16.6)], shade(BEAM, .6), 1, .04)
        with k.g(.45, cull=((50, 0, 0), (-1, 0, 0))):
            for j in range(4):
                for i in range(11): a, b = -1.2 + .9 * j + (.45 if i % 2 else 0), min(2.6, -1.2 + .9 * (j + 1) + (.45 if i % 2 else 0)); k.q([(50, a, WATER + .63 * i), (50, b, WATER + .63 * i), (50, b, WATER + .63 * (i + 1)), (50, a, WATER + .63 * (i + 1))], shade(STONE_D, .75 + .35 * r01(i * 4 + j)), 1, .035)
            for j in range(8): a = -1.2 + .48 * j; k.q([(50, a, 5.23), (50, a + .48, 5.23), (50, a + .48, 12.6), (50, a, 12.6)], shade(WOOD, .62 + .2 * r01(j)), 1, .025)
            k.q([(50, -1.2, 12.6), (50, 2.6, 12.6), (50, 2.6, 15.9), (50, -1.2, 15.9)], shade(PLASTER_D, .85), 1, .04); k.q([(50, -.8, 15.9), (50, 2.6, 15.9), (50, 2.6, 16.6), (50, -.8, 16.6)], shade(BEAM, .6), 1, .04); [k.q([(50, a, 15.8), (50, a + .16, 15.8), (50, a + .1, 15.8 - l)], shade(PLASTER_D, .66), .6) for a, l in ((-.8, 1.4), (-.2, .8), (.5, 1.8), (1.3, 1.1), (2.0, 1.5))]; k.q([(50, .1, 13.4), (50, 1.0, 13.5), (50, 1.1, 14.1), (50, .6, 14.4), (50, .0, 14.0)], '#4b4a56', 1, .03)
        with k.g(.35, only='air'): k.f(50.75, 52.65, WATER, -.8, -.86, '#7a4a26', .45); s.glow(51.7, .6, -1.5, 2.2, '#ff9a40', .42); s.glow(51.6, .6, -1.7, 1.0, '#ffc070', .30); below(k, 50.6, 52.8, 2.0, -.5, .8, 6, .30, 5)
        with k.g(.35, only='water'):
            k.f(50.6, 52.75, WATER, 2.4, -.86, '#d9822c'); k.f(51.1, 52.3, WATER, 1.0, -.87, '#ffc870'); s.glow(51.7, .6, 0, 2.6, '#ffa040', .5)
        with k.at(FLAT, 1.2, 96), k.g(0, only='air'): s.glow(49.4, .4, -.8, 4.6, '#ff9a48', .30, .62); s.glow(48.4, .4, -.9, 2.4, '#ffb468', .26, .4)
        with k.g(.2):
            for u in (50.75, 51.2, 51.65, 52.1, 52.55): k.l([(u, -.9, WATER), (u, -.9, 2.5)], INK, .15); k.l([(u, -.91, WATER), (u, -.91, 2.5)], '#3a3a44', .085)
            for z in (-.9, .2, 1.3): k.l([(50.4, -.92, z), (52.9, -.92, z)], INK, .14); k.l([(50.4, -.93, z + .01), (52.9, -.93, z + .01)], '#474752', .075)
        with k.g(0):
            k.stone(50, 50.55, WATER, 5.2, -1.2, .62, STONE, .4, ink=0); k.stone(52.75, 53.15, WATER, 5.2, -1.2, .62, STONE, .4, ink=0); k.stone(50.4, 52.9, 2.95, 5.2, -1.2, .62, STONE, .2, ink=0)
            for i in range(9): a0, a1 = math.pi * i / 9, math.pi * (i + 1) / 9; q = lambda a, R: (51.65 - R * math.cos(a), -1.22, 1.55 + R * 1.08 * math.sin(a)); k.q([q(a0 + .02, 1.12), q(a1 - .02, 1.12), q(a1 - .02, 1.62), q(a0 + .02, 1.62)], shade(STONE_L, .82 + .25 * r01(i)), 1, .035)
            k.fr(50, 53.15, WATER, 5.2, -1.2, .055); k.ripple(51.6, -1.2, 1.5)
            k.boards(50, 53.1, 5.2, 12.6, -1.15, WOOD, .5); k.beam(49.9, 53.2, 5.1, 5.5, -1.2, BEAM, .055); k.beam(49.9, 53.2, 9.0, 9.35, -1.2, BEAM, .05); k.beam(50, 50.35, 5.5, 12.6, -1.21, BEAM, .05); k.beam(52.8, 53.15, 5.5, 12.6, -1.21, BEAM, .05)
        k.window(50.9, 52.3, 6.6, 8.3, -1.18, 4, 4, BEAM, d=0)
        with k.g(0): k.f(50, 53.1, 12.6, 15.9, -1.15, PLASTER); k.patches(50, 53.1, 12.6, 15.9, -1.16); k.fr(50, 53.1, 12.6, 15.9, -1.16, .055); k.f(50, 53.1, 16.2, 16.7, -.9, '#120f15'); k.beam(49.95, 53.15, 15.9, 16.3, -1.1, shade(BEAM, .85), .05); [k.beam(u - .18, u + .18, 16.3, 16.72, -1.05, shade(WOOD, 1.25), .045, .3) for u in (50.3, 51.15, 52.0, 52.85)]
        k.window(51.0, 52.4, 13.4, 14.8, -1.18, 3, 3, BEAM, d=0)
# ------------------------------------------------------------------ the gallery and the house of the masks (floor 7)
# twelve faces, every one another: (outline, colour, dark colour, eyes, brows, nose, mouth, extras). Old carved wood with real holes for eyes. The tenth nail is empty
SHAPE = dict(long=[(0, 1.05), (.45, .96), (.70, .5), (.66, -.1), (.46, -.75), (0, -1.10)], round=[(0, .98), (.58, .84), (.90, .25), (.80, -.42), (.46, -.86), (0, -.98)], square=[(0, .96), (.66, .92), (.80, .4), (.80, -.45), (.56, -.92), (0, -1.0)], heart=[(0, .82), (.45, 1.0), (.86, .55), (.68, -.12), (.33, -.80), (0, -1.10)], gourd=[(0, 1.02), (.46, .88), (.58, .35), (.84, -.22), (.58, -.82), (0, -1.0)], drop=[(0, 1.12), (.34, .84), (.66, .25), (.80, -.30), (.52, -.82), (0, -1.0)])
MASK = (('long', '#96714c', '#5f4630', 'round', 'bush', 'broad', 'grin', 'beard'), ('round', '#7e3431', '#4e2022', 'ring', 'flame', 'broad', 'tusk', 'horns'), ('long', '#b9ac92', '#80745e', 'drop', 'thin', 'long', 'o', 'crack'), ('square', '#4c5f50', '#2f3d36', 'round', 'bar', 'broad', 'teeth', 'topknot'),
        ('heart', '#2f2c36', '#1c1a22', 'ring', 'thin', 'long', 'small', 'stripes'), ('gourd', '#a5803f', '#6d5229', 'hollow', 'bush', 'hook', 'wail', 'moon'), ('drop', '#6e6a78', '#46434f', 'drop', 'bar', 'long', 'sad', 'leaf'), ('square', '#8a4a34', '#583024', 'hollow', 'flame', 'broad', 'teeth', 'ears'), ('round', '#c2b8a4', '#8b8272', 'round', 'thin', 'long', 'small', 'half'),
        ('drop', '#737a52', '#474d35', 'ring', 'thin', 'hook', 'tusk', 'stripes'), ('heart', '#6b5138', '#443324', 'hollow', 'bar', 'hook', 'wail', 'antlers'), ('gourd', '#3e5270', '#28364d', 'ring', 'bush', 'broad', 'grin', 'beard2'))
def mask(k, u, v, z, h, kind, seed=0):
    """a carved wooden face with dark holes for eyes"""
    form, c, d, eye, brow, nose, mouth, ex = MASK[kind % 12]; q = h / 2; X = lambda x, y: (u + x * q, v, z + y * q); ln = .02 + .02 * h; r = random.Random(seed + kind); H = '#08070b'; pal = mix(c, '#ffffff', .38)
    half = SHAPE[form]; face = smooth([X(x, y) for x, y in half] + [X(-x, y) for x, y in half[-2:0:-1]] + [X(*half[0])], 4)
    if ex in ('beard', 'beard2'): b = '#b9b09c' if ex == 'beard' else '#6e5a44'; k.q([X(-.60, -.45), X(-.66, -1.0), X(-.42, -1.35), X(-.36, -1.12), X(-.16, -1.72), X(0, -1.25), X(.18, -1.66), X(.34, -1.12), X(.48, -1.38), X(.66, -1.0), X(.60, -.45)], b, 1, ln)
    if ex == 'horns': [k.q(smooth([X(e * .36, .82), X(e * .62, 1.12), X(e * .60, 1.50), X(e * .92, 1.10), X(e * .74, .62)], 3), '#cbbd9c', 1, ln) for e in (-1, 1)]
    if ex == 'antlers': [(k.l([X(e * .34, .86), X(e * .56, 1.30), X(e * .48, 1.62)], INK, .11 * h + .03), k.l([X(e * .34, .86), X(e * .56, 1.30), X(e * .48, 1.62)], '#a08a66', .08 * h), k.l([X(e * .56, 1.28), X(e * .84, 1.46)], INK, .09 * h + .03), k.l([X(e * .56, 1.28), X(e * .84, 1.46)], '#a08a66', .06 * h)) for e in (-1, 1)]
    if ex == 'ears': [k.q(smooth([X(e * .74, .30), X(e * 1.12, .52), X(e * 1.10, -.05), X(e * .76, -.30)], 3), d, 1, ln) for e in (-1, 1)]
    if ex == 'topknot': k.q([X(.26 * math.cos(j), 1.12 + .22 * math.sin(j)) for j in range(7)], '#1f1c22', 1, ln)
    if ex == 'leaf': k.q(smooth([X(0, .95), X(-.30, 1.30), X(0, 1.72), X(.30, 1.30), X(0, .95)], 3), '#4a5c46', 1, ln)
    k.q(face, c, 1, ln); m = len(face) // 2; k.q(face[:m] + [X(.22, -.9), X(.40, -.35), X(.44, .3), X(.24, .9)], d, .62)                 # its side in shadow
    if ex == 'half': k.q(smooth([X(-x, y) for x, y in half] + [X(0, -.4), X(.06, .3), X(0, .98)], 3), '#7e3431', .85)
    if ex == 'stripes': [k.q([X(e * .20, y), X(e * .74, y + .12), X(e * .72, y - .02), X(e * .20, y - .10)], '#c9c2b2', .9) for e in (-1, 1) for y in (-.22, -.48)]
    if ex == 'moon': k.q(smooth([X(-.24, .86), X(-.06, .62), X(.20, .70), X(.02, .74), X(-.10, .90)], 3), '#e4d9b8')
    for i in range(5): a = r.uniform(-.5, .5); y = r.uniform(-.7, .7); k.l([X(a, y), X(a + r.uniform(-.05, .05), y + r.uniform(.15, .35))], d, .014 * h + .006, .6)       # grain of the wood
    for e in (-1, 1):
        ex_, ey = e * .36, .16
        if eye == 'ring': k.q([X(ex_ + .30 * math.cos(j * .52), ey + .28 * math.sin(j * .52)) for j in range(12)], '#d8cfb8' if form != 'round' else '#c9a24e', 1, ln * .7); k.q([X(ex_ + .16 * math.cos(j * .52), ey + .16 * math.sin(j * .52)) for j in range(12)], H)
        elif eye == 'round': k.q([X(ex_ + .24 * math.cos(j * .52), ey + .23 * math.sin(j * .52)) for j in range(12)], pal, .55); k.q([X(ex_ + .19 * math.cos(j * .52), ey + .18 * math.sin(j * .52)) for j in range(12)], H)
        elif eye == 'hollow': k.q(smooth([X(ex_ - .22, ey + .10), X(ex_, ey + .26), X(ex_ + .24, ey + .06), X(ex_ + .10, ey - .24), X(ex_ - .16, ey - .18), X(ex_ - .22, ey + .10)], 3), H)
        else: k.q(smooth([X(ex_, ey + .22), X(ex_ + .15, ey), X(ex_ + .11 * e + .04, ey - .24), X(ex_ - .13, ey - .06), X(ex_, ey + .22)], 3), H)
        B = {'bush': [(.08, .42), (.36, .68), (.80, .62), (.66, .44), (.36, .46)], 'flame': [(.06, .36), (.26, .52), (.36, .84), (.50, .56), (.82, .74), (.62, .40), (.34, .40)], 'thin': [(.12, .48), (.40, .60), (.70, .48), (.40, .52)], 'bar': [(.06, .38), (.10, .56), (.74, .62), (.72, .44)]}[brow]
        k.q([X(e * a, b) for a, b in B], '#cfc6b0' if (brow == 'bush' and kind == 0) else d if brow == 'bar' else '#1b161a', 1, ln * .5)
    N = {'broad': [(-.07, .30), (.07, .30), (.13, .0), (.27, -.22), (.12, -.32), (-.12, -.32), (-.27, -.22), (-.13, .0)], 'long': [(-.06, .36), (.07, .36), (.15, -.30), (.02, -.38), (-.13, -.30)], 'hook': [(-.07, .34), (.08, .34), (.20, .02), (.16, -.34), (.02, -.50), (-.10, -.30), (-.14, .0)]}[nose]; k.q([X(*p) for p in N], shade(c, 1.24), 1, ln * .6); k.q([X(*p) for p in N[len(N) // 4 + 1: len(N) // 2 + 1] + [(.03, .2)]], d, .6)
    M = dict(grin=[(-.48, -.44), (0, -.56), (.48, -.44), (.28, -.82), (-.28, -.82)], tusk=[(-.42, -.72), (0, -.52), (.42, -.72), (.22, -.80), (-.22, -.80)], o=[(.15 * math.cos(j * .7), -.66 + .19 * math.sin(j * .7)) for j in range(9)], teeth=[(-.46, -.48), (.46, -.48), (.42, -.78), (-.42, -.78)], small=[(-.20, -.62), (0, -.57), (.20, -.62), (0, -.70)], wail=[(-.20, -.50), (.20, -.50), (.27, -.86), (0, -.94), (-.27, -.86)], sad=[(-.32, -.74), (0, -.56), (.32, -.74), (.26, -.82), (0, -.67), (-.26, -.82)])[mouth]; k.q([X(*p) for p in M], H, 1, ln * .6)
    if mouth in ('grin', 'teeth'): t = -.52 if mouth == 'teeth' else -.57; [k.q([X(a - .055, t), X(a + .055, t), X(a + .045, t - .12), X(a - .045, t - .12)], '#d8cdb0') for a in ((-.30, -.15, 0, .15, .30) if mouth == 'teeth' else (-.2, 0, .2))]
    if mouth == 'teeth': [k.q([X(a - .055, -.75), X(a + .055, -.75), X(a, -.63)], '#d8cdb0') for a in (-.22, -.07, .08, .23)]
    if mouth == 'tusk': [k.q([X(e * .26, -.74), X(e * .38, -.72), X(e * .36, -.42)], '#e2d8bc', 1, ln * .5) for e in (-1, 1)]
    if ex == 'crack': k.l([X(.16, 1.0), X(.24, .62), X(.12, .40), X(.30, .10), X(.24, -.20)], H, .03 * h + .006)
def gallery(k):
    s = k.s; r = random.Random(31)
    with k.at(FLAT, 3.6, 101):                                                                             # house of the masks: open to the river side, its back wall full of faces
        with k.g(.5): k.f(29.9, 39.3, 7, 12.6, 3.6, '#1a151b'); k.boards(30, 39.2, 7, 12.4, 3.55, '#2c242c', .5)
        with k.g(.45): k.q([(30, -1.3, 12.3), (39.3, -1.3, 12.3), (39.3, 3.6, 12.3), (30, 3.6, 12.3)], '#141117'); [k.q([(u - .13, -1.3, 12.25), (u + .13, -1.3, 12.25), (u + .13, 3.6, 12.25), (u - .13, 3.6, 12.25)], '#2a2229', 1, .03) for u in (31.5, 33, 34.5, 36, 37.5)]
        for u0, u1 in ((30.3, 31.6), (37.6, 38.9)): k.window(u0, u1, 8.6, 11.0, 3.5, 4, 5, '#4a3b44', d=.4)
        with k.g(.38):
            for z in (8.30, 9.92, 11.55): k.beam(31.9, 37.3, z - .10, z, 3.45, '#3b2f38', .025, .4)
            j = 0
            for z in (9.05, 10.55):
                for u in (32.3, 33.25, 34.2, 35.15, 36.1, 37.0):
                    if (u, z) == (35.15, 9.05):                                                            # one nail is empty: the wall is pale where the mask has hung
                        k.q(smooth([(u, 3.44, z + .56), (u + .34, 3.44, z + .36), (u + .36, 3.44, z - .15), (u, 3.44, z - .56), (u - .36, 3.44, z - .15), (u - .34, 3.44, z + .36), (u, 3.44, z + .56)], 4), '#75636a', .75); k.l([(u, 3.40, z + .52), (u + .02, 3.36, z + .44)], INK, .07); k.l([(u, 3.39, z + .53), (u + .02, 3.35, z + .46)], '#a9b0bd', .035)
                    else: mask(k, u, 3.42, z, .84, {2: 8, 9: 9}.get(j, 11 - j), j)
                    j += 1
            for u, h in ((32.5, .26), (33.4, .34), (34.6, .22), (36.2, .3), (36.9, .2)): k.f(u - .13, u + .13, 11.55, 11.55 + h, 3.42, '#53434c'); k.fr(u - .13, u + .13, 11.55, 11.55 + h, 3.42, .025)
        with k.g(0):                                                                                       # work bench with a half finished face, shavings
            k.beam(32.6, 36.4, 7.85, 8.05, 2.2, BEAM, .05); [k.beam(u - .09, u + .09, 7, 7.85, 2.2, BEAM, .04, .3) for u in (32.8, 36.2)]; k.q([(32.6, 2.2, 8.05), (36.4, 2.2, 8.05), (36.3, 3.1, 8.05), (32.7, 3.1, 8.05)], shade(BEAM, 1.25), 1, .035)
            mask(k, 33.75, 2.15, 8.36, .54, 2, 3); k.l([(33.0, 2.1, 8.1), (33.5, 2.1, 8.16)], '#a9b0bd', .06); [k.l([(34.9 + .25 * i, 2.1, 8.1), (35.0 + .25 * i, 2.1, 8.2 + .03 * i)], STRAW, .05) for i in range(4)]
            for i in range(9): x = r.uniform(32.4, 36.6); k.l(smooth([(x, 1.6, 7.04), (x + .12, 1.6, 7.14), (x + .22, 1.6, 7.05), (x + .15, 1.6, 7.02)], 3), STRAW, .035)
        with k.g(-2.4): k.beam(30, 30.4, 7, 12.4, 1.5, BEAM, .055); k.beam(39.0, 39.4, 7, 12.6, 1.5, BEAM, .055); k.beam(34.7, 35.0, 7.0, 12.4, 3.3, BEAM, .0, 0) if 0 else None
    with k.at(FLAT, 1.6, 103):                                                                             # the gallery before the wheel
        with k.g(.1): k.rail(39.5, 45.9, 7, 1.5, 1.25, BEAM, .34, posts=(42.6,)); k.beam(42.45, 42.75, 8.5, 12.3, 1.55, BEAM, .05)
        with k.g(-.1): k.rail(30.4, 32.0, 7, 1.45, 1.25, BEAM, .34)
    with k.at(FLAT, -.6, 104):
        with k.g(4.4, cull=((0, 0, 7), (0, 0, 1))): k.slabs2([30 + .8 * i for i in range(13)], 1.5, 3.6, 7, shade(DECK, .8))
        k.deck(30, 46, 7, -1.45, 1.6, .36, .82)
        with k.g(.03): k.beam(29.9, 46.1, 6.0, 6.64, -1.38, BEAM, .055); [k.beam(u - .2, u + .2, 5.75, 6.5, -1.44, shade(BEAM, 1.12), .05, .5) for u in (30.6, 33.9, 37.2, 40.4, 43.4, 45.7)]
        with k.g(.02, only='air'):
            warm(k, 30, 46, 6.0, 6.5, -1.4, .20)
    with k.at(FLAT, -.9, 106): k.lantern(39.2, -1.3, 11.7, 1.15, .42); k.lantern(45.4, -1.3, 11.7, 1.15, .42)
# ------------------------------------------------------------------ the roofs
def slope(k, u0, z0, u1, z1, v0, v1, rows, cols, back=None, edge=True, n=13):
    """a tiled slope that falls to the right, the same half-round tiles as on every roof here. From above one sees its rows, from below the boards and rafters. back: how far the
    underside may be seen (a wall stands there)"""
    N = (z0 - z1, 0, u1 - u0); r = k.r; at = lambda u: z0 + (z1 - z0) * (u - u0) / (u1 - u0); back = v1 if back is None else back
    with k.g(0, cull=((u0, v0, z0), N)): k.tiles((u1, v0, z1), (u1, v1, z1), (u0, v1, z0), (u0, v0, z0), rows, cols, .04, cap=False)
    with k.g(0, cull=((u0, v0, z0 - .1), (-N[0], 0, -N[2]))):
        k.q([(u0, v0, z0 - .12), (u1, v0, z1 - .12), (u1, back, z1 - .12), (u0, back, z0 - .12)], '#1a161c'); m = max(2, int((u1 - u0) / .8))
        for i in range(m + 1): u = u0 + .1 + (u1 - u0 - .2) * i / m; k.q([(u - .06, v0, at(u - .06) - .14), (u + .06, v0, at(u + .06) - .14), (u + .06, back, at(u + .06) - .14), (u - .06, back, at(u - .06) - .14)], '#3c3038', 1, .02)
        for v in [v0 + .5 + .9 * i for i in range(int((back - v0 - .4) / .9) + 1)]: k.q([(u0, v - .08, z0 - .16), (u1, v - .08, z1 - .16), (u1, v + .08, z1 - .16), (u0, v + .08, z0 - .16)], '#4a3b44', 1, .025)
    if edge:
        with k.g(-.02):
            k.q([(u0, v0 - .01, z0 - .10), (u1, v0 - .01, z1 - .10), (u1, v0 - .01, z1 - .42), (u0, v0 - .01, z0 - .42)], shade(BEAM, .95), 1, .05)                   # the verge board, on it the last row of tiles
            for i in range(n - 1, -1, -1): a, b = u0 + (u1 - u0) * i / n, u0 + (u1 - u0) * (i + 1) / n; k.q(smooth([(a, v0 - .02, at(a) + .04), (b + .04, v0 - .02, at(b) + .10), (b + .13, v0 - .02, at(b) - .02), (b + .05, v0 - .02, at(b) - .16), (a + .02, v0 - .02, at(a) - .14)], 2), mix(TILE_L, RIDGE_L, .15 + .3 * r01(i)), 1, .035)
def roofs(k):
    s = k.s
    with k.at(FLAT, 0, 111):
        H = lambda x: 16 if x <= 33 else 16 - .5 * (x - 33) if x < 39 else 13
        with k.g(.6): k.q([(30, -1.1, 12.3), (30, -1.1, 16), (33, -1.1, 16), (39, -1.1, 13), (39, -1.1, 12.3)], shade(WOOD, .9), 1, .05); k.boards(30, 33.2, 12.4, 15.8, -1.12, WOOD, .5)          # its gable
        with k.g(.58):
            r = random.Random(4)
            for i in range(12): u = 33.2 + .48 * i; k.q([(u, -1.13, 12.4), (u + .45, -1.13, 12.4), (u + .45, -1.13, H(u + .45) - .15), (u, -1.13, H(u) - .15)], shade(WOOD, r.uniform(.8, 1.12)), 1, .025)
            k.beam(29.9, 39.3, 12.2, 12.6, -1.2, BEAM, .055); k.beam(32.8, 33.2, 12.6, 15.7, -1.18, BEAM, .05); k.beam(30, 38, 13.9, 14.15, -1.17, BEAM, .045); k.timber((33.2, -1.17, 15.4), (36.2, -1.17, 12.7), .24, BEAM)
        k.window(30.5, 32.4, 12.9, 13.7, -1.15, 5, 2, BEAM, d=.57)
        with k.g(.5): k.q([(33, -1.6, 15.3), (29.8, -1.6, 15.3), (29.8, -1.6, 15.68), (33, -1.6, 15.68)], shade(BEAM, .95), 1, .05)
        with k.at(FLAT, .47, 112): slope(k, 33, 16, 39.4, 12.8, -1.6, 2.6, 8, 9, back=-1.05)                 # the slope she runs down
        coping(k, 30, 33.2, 16, -1.35, 1.2, .25)
        with k.g(-.02): p = smooth([(33.0, -1.3, 16.02), (33.35, -1.3, 16.05), (33.6, -1.3, 16.4)], 4); k.l(p, INK, .26); k.l(p, RIDGE, .17)
        # the gallery's roof: she runs along its top
        with k.g(.4): k.f(39.3, 48, 12.2, 12.62, -2.1, INK, .0); k.q([(39.2, -2.0, 12.0), (50, -2.0, 12.0), (50, -1.2, 12.5), (39.2, -1.2, 12.5)], '#121017'); k.beam(39.2, 50, 11.9, 12.16, -2.0, BEAM, .05)
        with k.g(.35): k.tiles((39.0, -2.2, 12.12), (50.1, -2.2, 12.12), (50.1, .2, 12.97), (39.0, .2, 12.97), 6, 26, .04)
        with k.g(.3): k.q([(39.0, .1, 12.9), (50, .1, 12.9), (50, .75, 13.0), (39.0, .75, 13.0)], RIDGE, 1, .05); k.beam(38.9, 50, 12.86, 13.0, .08, RIDGE, .045, 0); [k.l([(39.0 + .5 * i, .07, 12.87), (39.0 + .5 * i, .07, 13)], INK, .03) for i in range(22)]
        with k.g(.6): k.tiles((39.0, 3.4, 12.1), (50, 3.4, 12.1), (50, .7, 12.98), (39.0, .7, 12.98), 5, 26, 0) if 0 else None
        # smoke hood
        with k.g(.29):
            for u in (42.3, 44.7): k.beam(u - .12, u + .12, 12.9, 14.6, .4, BEAM, .045); k.beam(u - .12, u + .12, 12.6, 14.6, -.9, BEAM, .045)
            k.f(42.4, 44.6, 12.95, 14.5, .6, '#17131a'); [k.beam(42.4, 44.6, 13.1 + .34 * i, 13.24 + .34 * i, .5, shade(BEAM, .75), .025, .2) for i in range(4)]
        with k.g(.28): k.tiles((41.8, -1.6, 14.42), (45.2, -1.6, 14.42), (45.05, .3, 14.96), (41.95, .3, 14.96), 4, 9, 0); k.ridge((42.0, .3, 14.86), (45.0, .3, 14.86), .16, .42)
        # stepped top of the mill's white wall
        with k.g(.27): k.f(48, 50, 12.3, 14.6, -1.05, PLASTER); k.patches(48.05, 49.95, 12.4, 14.4, -1.06); k.fr(48, 50, 12.3, 14.6, -1.05, .055)
        k.key = .24; coping(k, 48, 49.9, 15, -1.05, 1.2, .22)
    with k.at(FLAT, -1.4, 113): k.lantern(33.9, -1.9, 12.1, .0, 0) if 0 else None
# ------------------------------------------------------------------ the top room of the mill, and what is left of the house beside it
def supper(k):
    s = k.s; r = random.Random(55)
    with k.at(FLAT, 4.4, 121):
        with k.g(.5): k.boards(50, 57.2, 17, 22.3, 4.4, '#2a232b', .55); k.f(50, 57.2, 21.2, 22.4, 4.38, INK, .5)
        with k.g(.49, cull=((50, 0, 17), (-1, 0, 0))): [k.q([(50, -1.3 + .57 * j, 17), (50, -.73 + .57 * j, 17), (50, -.73 + .57 * j, 22.2), (50, -1.3 + .57 * j, 22.2)], shade(WOOD, .7 + .25 * r01(j)), 1, .03) for j in range(10)]
        with k.g(.49, cull=((50, 0, 17), (1, 0, 0))): [k.q([(50, -1.3 + .57 * j, 17), (50, -.73 + .57 * j, 17), (50, -.73 + .57 * j, 22.2), (50, -1.3 + .57 * j, 22.2)], shade(WOOD, .55 + .2 * r01(j)), 1, .03) for j in range(10)]
        k.window(50.8, 53.0, 18.6, 20.8, 4.35, 5, 4, '#57454d', d=.4)
        with k.g(.38):                                                                                     # moonlight from the window on the floor, a shelf, a paper with a hat on it
            k.s.poly([k.F(51.6, 3.6, 17.02), k.F(54.0, 3.6, 17.02), k.F(55.4, -1.0, 17.02), k.F(52.6, -1.0, 17.02)], '#5d7ca4', .35, add=True)
            k.beam(53.9, 56.6, 19.3, 19.42, 4.3, BEAM, .03, .3); [k.q([(u + .16 * math.cos(i * .9) * q, 4.28, 19.42 + .17 * q + .17 * q * math.sin(i * .9)) for i in range(7)], c, 1, .028) for u, q, c in ((54.3, 1, '#6e7f95'), (54.75, 1.2, '#8a5a4e'), (55.3, .9, '#7b8a6a'), (55.8, 1.3, '#6e7f95'), (56.3, 1, '#a5927a'))]
            k.f(54.7, 55.7, 19.9, 21.2, 4.33, '#8d8472'); k.fr(54.7, 55.7, 19.9, 21.2, 4.33, .03); k.q([(54.85, 4.32, 20.45), (55.55, 4.32, 20.45), (55.25, 4.32, 20.75), (55.15, 4.32, 20.75)], '#3a3338')
        with k.g(.3): k.q([(50, -1.3, 22.2), (57.3, -1.3, 22.2), (57.3, 4.4, 22.2), (50, 4.4, 22.2)], '#120f15'); [k.q([(u - .14, -1.3, 22.15), (u + .14, -1.3, 22.15), (u + .14, 4.4, 22.15), (u - .14, 4.4, 22.15)], '#2b232a', 1, .03) for u in (51, 52.6, 54.2, 55.8)]
    with k.at(FLAT, 2.2, 122):                                                                             # the table: laid for five, one bowl still steams
        with k.g(.1):
            for u in (51.6, 52.9, 54.6, 55.9): k.q([(u + .34 * math.cos(i * .6), 3.2 + .2 * math.sin(i * .6), 17.62) for i in range(11)], '#5b474d', 1, .035); [k.l([(u + q, 3.1, 17.55), (u + q * 1.2, 3.1, 17.0)], '#4a3a41', .08) for q in (-.22, .22)]
        with k.g(0):
            k.q([(51.0, 1.5, 17.95), (56.4, 1.5, 17.95), (56.0, 3.0, 17.95), (51.4, 3.0, 17.95)], '#7d656a', 1, .045); k.beam(51.0, 56.4, 17.78, 17.95, 1.48, BEAM, .05); [k.beam(u - .1, u + .1, 17, 17.8, 1.6, BEAM, .045, .3) for u in (51.35, 56.05)]
            for i, (u, y) in enumerate(((51.75, 1.9), (52.8, 2.5), (53.9, 1.9), (54.8, 2.5), (55.7, 1.95))):
                c = ('#7f93ad', '#a7b4c4', '#8f5a4e', '#a7b4c4', '#7f93ad')[i]; k.q([(u - .24, y, 18.2), (u + .24, y, 18.2), (u + .12, y, 17.97), (u - .12, y, 17.97)], c, 1, .032); k.q([(u + .24 * math.cos(j * .6), y + .02, 18.2 + .05 * math.sin(j * .6)) for j in range(11)], '#e2d8c2' if i == 2 else '#4a3f44', 1, .022); k.l([(u + .32, y, 17.98), (u + .56, y - .1, 17.98)], STRAW, .035); k.l([(u + .32, y, 18.02), (u + .56, y - .1, 18.02)], STRAW, .035)
            k.q([(53.2, 2.8, 17.95), (53.5, 2.8, 17.95), (53.45, 2.8, 18.5), (53.25, 2.8, 18.5)], '#5c6b80', 1, .03); k.q([(52.2, 2.2, 17.96), (52.2, 2.2, 18.12), (52.32, 2.2, 18.12), (52.32, 2.2, 17.96)], '#a7b4c4', 1, .025)
            for d in (0, .16, -.14):                                                                       # steam
                k.l(smooth([(53.9 + d + .12 * math.sin(i * 1.4 + d * 9) * (i / 5), 1.85, 18.28 + .24 * i) for i in range(6)], 5), '#cfd9e6', .06, .5)
    s.glow(53.9, 1.7, 18.7, .9, '#a9c0dd', .20)
    with k.at(FLAT, -.6, 123):
        with k.g(3.4, cull=((0, 0, 17), (0, 0, 1))): k.slabs2([50 + .8 * i for i in range(10)], 1.4, 4.4, 17, shade(DECK, .8))
        k.deck(50, 58.5, 17, -1.4, 1.5, .34, .8)
        with k.g(.01):                                                                                     # the last boards: broken off, one hangs
            for u, l, y in ((58.45, .75, -1.3), (58.45, .4, -.5), (58.45, .95, .2), (58.45, .6, .9)): k.q([(u, y, 17), (u + l, y, 16.97), (u + l - .15, y + .3, 16.97), (u + l + .05, y + .6, 16.97), (u, y + .62, 17)], shade(DECK, r.uniform(.8, 1.05)), 1, .045); k.q([(u, y, 16.75), (u + l, y, 16.74), (u + l, y, 16.97), (u, y, 17)], DECK_F, 1, .04)
            k.timber((58.7, -1.35, 16.9), (59.15, -1.35, 15.7), .22, DECK)
        with k.g(-.02):
            for u in (50.1, 53.0, 57.1): k.beam(u - .2, u + .2, 17, 22.2, -1.25, BEAM, .055) if u != 53.0 else None
            k.beam(50, 57.4, 21.8, 22.25, -1.3, BEAM, .055)
    with k.at(FLAT, -1.5, 124):
        zr, ze, vm = 24.9, 22.1, 1.6; Z = lambda t: zr + (ze - zr) * t; VV = lambda t: vm + (-2.3 - vm) * t
        with k.g(.12):                                                                                     # rafters that carry nothing any more
            for u, t in ((57.2, .98), (57.95, .74), (58.65, .90), (59.3, .46)): k.timber((u, VV(0), Z(0) - .12), (u + .05, VV(t), Z(t) - .16), .17, '#5a4650')
            k.timber((56.4, vm, zr - .1), (59.7, vm, zr - .22), .24, BEAM); k.timber((56.6, VV(.52), Z(.52) - .1), (58.5, VV(.52), Z(.52) - .16), .13, '#5a4650')
        k.roof(49.3, 56.7, -2.3, 5.5, ze, zr, 7, 17, curl=.75, ends=(1, 0), gable=(1, 0))
        with k.g(.06): [k.tiles((u, VV(t1), Z(t1)), (u + w, VV(t1), Z(t1)), (u + w, VV(t0), Z(t0)), (u, VV(t0), Z(t0)), max(1, int(7 * (t1 - t0))), n, .02, cap=False) for u, w, t0, t1, n in ((56.68, .44, 0, .86, 1), (57.10, .44, 0, .55, 1), (57.52, .44, .10, .40, 1), (57.96, .44, 0, .24, 1))]
        with k.g(.04): k.ridge((56.6, vm, zr), (58.3, vm, zr - .05), .2, .75, ends=(0, 0)); k.q([(57.35, -1.5, 22.9), (57.75, -1.5, 22.75), (57.68, -1.5, 22.3), (57.28, -1.5, 22.45)], TILE, 1, .04)       # one tile hangs
def slant(k, u0, z0, u1, z1, v0, v1, th=.26, step=.7, c=DECK, seed=1):
    """a floor that has given way at one end"""
    r = random.Random(seed); n = max(2, int(round((u1 - u0) / step))); at = lambda u: z0 + (z1 - z0) * (u - u0) / (u1 - u0)
    with k.s.g(max(.9, v1 - .15), None, ((u0, v0, z0), (z0 - z1, 0, u1 - u0))):
        for i in range(n): a, b = u0 + (u1 - u0) * i / n, u0 + (u1 - u0) * (i + 1) / n; e0, e1 = r.uniform(-.1, .1), r.uniform(-.15, .3); k.q([(a, v0, at(a)), (b, v0, at(b)), (b, v1 + e1, at(b)), (a, v1 + e1, at(a))], shade(c, r.uniform(.82, 1.12)), 1, .035); k.l([(a + .2, v0 + .3, at(a + .2)), (a + .22, v1 - .3, at(a + .22))], shade(c, .6), .02, .6)
    with k.s.g(max(.9, v1 - .15), None, ((u0, v0, z0 - th), (z1 - z0, 0, u0 - u1))):
        k.q([(u0, v0, z0 - th), (u1, v0, z1 - th), (u1, v1, z1 - th), (u0, v1, z0 - th)], '#1b171d', 1, .04); [k.q([(u0, v - .09, z0 - th - .02), (u1, v - .09, z1 - th - .02), (u1, v + .09, z1 - th - .02), (u0, v + .09, z0 - th - .02)], '#3f323a', 1, .025) for v in (v0 + .4, (v0 + v1) / 2, v1 - .4)]
    with k.g(0): k.timber((u0, v0, z0 - th * .5), (u1, v0, z1 - th * .5), th, DECK_F, ink=.05); k.l([(u0, v0 - .02, z0 - .02), (u1, v0 - .02, z1 - .02)], DECK_L, .05)
    with k.g(-.01):                                                                                        # splintered ends
        for y, l in ((v0, .7), (v0 + .6, .35), (v0 + 1.3, .8)): d = (z1 - z0) / (u1 - u0); k.q([(u1, y, z1), (u1 + l, y + .05, z1 + d * l), (u1 + l - .18, y + .3, z1 + d * l), (u1 + l * .8, y + .55, z1 + d * l), (u1, y + .6, z1)], shade(c, r.uniform(.8, 1.0)), 1, .04)
def wreck(k, turned=False):
    """the other half of the house has gone into the river: its storeys stand open like shelves, the lowest two have given way. The way up of the other way round goes from hole to hole"""
    s = k.s; r = random.Random(77)
    with k.at(FLAT, 3.8, 131):
        with k.g(.5):                                                                                      # the rooms' back wall, torn at its right side: boards, paper, plaster
            k.boards(53, 58.3, 2.6, 8, 3.8, '#39323f', .5); k.f(53, 58.6, 8, 13.4, 3.8, '#47424f'); k.patches(53, 58.6, 8, 13.2, 3.79, .55); k.boards(53, 58.0, 12.6, 16.7, 3.78, '#38303a', .5)
            k.q([(58.2, 3.77, 8), (58.7, 3.77, 8), (58.7, 3.77, 13.4), (58.35, 3.77, 12.1), (58.5, 3.77, 11.0), (58.2, 3.77, 10.2), (58.45, 3.77, 9.2)], '#2a2530'); k.f(53, 58.4, 7.5, 8, 3.77, INK, .5); k.f(53, 58.2, 16.1, 16.7, 3.77, INK, .5); k.q([(53, 3.77, 13.9), (58.3, 3.77, 11.4), (58.3, 3.77, 10.9), (53, 3.77, 13.4)], INK, .45)
        k.window(55.9, 57.5, 8.95, 11.0, 3.75, 3, 4, '#5a4751', d=.45); k.window(54.0, 55.3, 14.4, 15.9, 3.74, 3, 3, '#4e3f47', d=.45)
        with k.g(.49, cull=((53, 0, 5), (1, 0, 0))): [k.q([(53, -1.2 + .5 * j, 3), (53, -.7 + .5 * j, 3), (53, -.7 + .5 * j, 16.6), (53, -1.2 + .5 * j, 16.6)], shade(WOOD, .6 + .25 * r01(j + 3)), 1, .03) for j in range(10)]
        with k.g(.44): k.beam(58.3, 58.7, 2.4, 16.9, 3.6, '#4a3b44', .05); [k.beam(53, 58.5, z - .3, z, 3.7, '#3a2f37', .04, .4) for z in (8, 16.7)]; k.timber((53, 3.7, 13.8), (58.4, 3.7, 11.2), .3, '#3a2f37')
        with k.g(.3):                                                                                      # what is left in the rooms: a cupboard, a chest that slid down the floor, a robe on its peg
            k.beam(57.3, 58.2, 8.0, 10.0, 3.3, '#4a3a41', .045) if 0 else None; k.beam(55.0, 55.8, 8.0, 10.3, 3.4, '#4a3a41', .045); [k.l([(55.05, 3.38, 8.45 + .45 * i), (55.75, 3.38, 8.45 + .45 * i)], INK, .035) for i in range(4)]
            k.l([(56.4, 3.6, 15.6), (57.2, 3.6, 15.6)], INK, .06); k.q(smooth([(56.35, 3.6, 15.6), (56.8, 3.6, 15.75), (57.25, 3.6, 15.6), (57.15, 3.6, 14.3), (57.3, 3.6, 13.4), (56.8, 3.6, 13.2), (56.4, 3.6, 13.4), (56.5, 3.6, 14.3), (56.35, 3.6, 15.6)], 3), '#44588f', 1, .04); k.l([(56.8, 3.58, 15.6), (56.75, 3.58, 13.4)], '#2c3a63', .04)
    with k.at(FLAT, -.6, 132):
        with k.g(1.8): k.timber((58.55, 1.4, WATER), (58.35, 1.4, 16.9), .36, shade(BEAM, .85)); k.timber((58.4, 1.35, 5.2), (56.6, 1.35, 7.9), .22, shade(BEAM, .8)); k.timber((58.4, 1.35, 13.9), (56.9, 1.35, 16.6), .22, shade(BEAM, .8))
        k.deck(55.1, 58.7, 8, -1.2, 1.4, .28, .8)
        with k.g(.01):                                                                                     # the hole at the wall: broken ends
            for y, l in ((-1.2, .5), (-.5, .9), (.2, .35), (.8, .7)): k.q([(55.12, y, 8), (55.1 - l, y + .06, 7.94), (55.1 - l + .2, y + .3, 7.94), (55.1 - l * .8, y + .52, 7.94), (55.12, y + .58, 8)], shade(DECK, r.uniform(.78, 1.0)), 1, .04)
            k.beam(53.0, 53.55, 7.72, 8.0, -1.18, DECK_F, .05); k.timber((55.0, -1.22, 7.75), (54.55, -1.22, 6.9), .2, DECK)
        slant(k, 53, 14, 57, 12, -1.2, 1.4, seed=5)
        slant(k, 53, 5, 57, 3, -1.25, 1.6, th=.3, seed=8)
        with k.g(1.3): Q = lambda u, h, v=.95: (u, v, 5 - .5 * (u - 53) + h); k.q([Q(55.3, .02), Q(56.5, .02), Q(56.5, .72), Q(55.3, .72)], '#5a4650', 1, .05); k.q([Q(55.3, .72), Q(56.5, .72), Q(56.5, .72, 1.5), Q(55.3, .72, 1.5)], '#7a626c', 1, .04); k.l([Q(55.3, .46), Q(56.5, .46)], INK, .04); k.q([Q(55.78, .36), Q(56.02, .36), Q(56.02, .56), Q(55.78, .56)], '#a08a5a', 1, .025)      # a chest that slid down to the wall
        with k.g(.04): k.stone(53, 55.4, WATER, 3.2, -1.2, .62, STONE, .5); k.q([(53, -1.19, 3.2), (55.4, -1.19, 3.2), (55.4, -1.19, 3.55), (53, -1.19, 4.75)], '#17141b'); k.timber((53.9, -1.2, 3.1), (53.9, -1.2, 4.4), .26, BEAM); k.stone(55.3, 57.05, WATER, 1.4, -1.2, .62, STONE_D, .5); k.q([(55.4, -1.19, 1.4), (57.1, -1.19, 1.4), (57.1, -1.19, 2.7), (55.4, -1.19, 3.55)], '#17141b'); k.timber((56.6, -1.2, 1.2), (56.3, -1.2, 3.1), .24, BEAM); k.beam(53.0, 53.35, 4.6, 16.6, -1.15, BEAM, .055)
        with k.g(.03): k.moss(53, 57, WATER, -1.2, -1.26); k.bush(55.6, -1.3, 1.5, .5, .3, 12, .28, 44)
    for x, z, h in ((55.4, 7.35, .8), (53.95, 11.6, .85), (58.05, 15.3, .85), (55.6, 16.5, .7)):                             # a lamp in every hole she must find
        with k.at(FLAT, .9, 133), k.g(.05): k.l([(x, .9, z + .05), (x, .9, z + (.4 if z < 8 or z > 16 else 1.4))], INK, .05)
        with k.at(FLAT, .9, 133): k.lantern(x, .9, z, h, 1.0 if turned else .10)
    # the fallen roof: it goes on where the lowest floor ends and runs down into the river
    with k.at(FLAT, -.2, 134):
        L = lambda u: 3 - .5 * (u - 57)
        with k.g(1.9): k.q([(57, 2.6, 2.9), (66.0, 2.6, -1.7), (57, 2.6, WATER)], '#17151c')
        with k.at(FLAT, 1.0, 134): slope(k, 56.9, 3.05, 66.4, -1.7, -1.7, 2.7, 12, 9, n=20)
        with k.g(.1):
            k.q([(57, -1.66, 2.55), (64.9, -1.66, -1.4), (64.2, -1.66, WATER), (57, -1.66, 2.1)], shade(BEAM, .9), 1, .05); [k.timber((58.5 + 2 * i, -1.6, L(58.5 + 2 * i) - .5), (58.3 + 2 * i, -1.6, WATER), .22, WOOD) for i in range(3)]
        with k.g(.05): k.bush(58.0, -1.75, 2.2, .7, .4, 18, .3, 41); k.grass(62.5, -1.75, .1, .4, .6, 9)
    with k.at(FLAT, 5.0, 135):                                                                             # its ridge, a stump of wall, beams that stand in the river
        with k.g(0): k.timber((60.5, 5.4, WATER), (59.6, 5.4, 3.6), .4, '#40343d'); k.timber((63.4, 6.5, WATER), (64.6, 6.5, 1.8), .34, '#40343d'); k.timber((66.2, 5.6, WATER), (65.9, 5.6, .5), .34, '#40343d'); k.timber((58.4, 5.2, 3.0), (64.6, 6.2, .9), .26, '#40343d')
# ------------------------------------------------------------------ the drowned road, the ramp, the gate, the boat
TOP = WATER + .08                                                                                       # the stones' tops, a finger over the water
def stones(k, x0, x1, pitch=1.28, seed=1, rough=0.0, rows=((-2.35, -1.05), (-.60, .62))):
    """a close double row of square stepping stones, as they lie across the river of the real place: pale worn tops just over the water, a dark joint between two of them. She runs
    along the front row, her floor (z -2) is level all the way"""
    r = random.Random(seed); n = int(round((x1 - x0) / pitch))
    for m, (v0, v1) in enumerate(rows[::-1]):
        with k.g(1.2 if m == 0 else .95):
            for i in range(n):
                a = x0 + (x1 - x0) * i / n + .07 + r.uniform(0, .05) + (.22 if m == 0 else 0); b = x0 + (x1 - x0) * (i + 1) / n - .07 - r.uniform(0, .05) + (.22 if m == 0 else 0); y0, y1 = v0 + r.uniform(-.08, .08) * (1 + rough), v1 + r.uniform(-.08, .08) * (1 + rough); t = shade('#8e969e' if m else '#7c858f', r.uniform(.86, 1.10)); c = .12 + .22 * rough
                k.q([(a - .05, y0 - .16, WATER), (b + .05, y0 - .16, WATER), (b + .05, y1, WATER), (a - .05, y1, WATER)], '#07121a', .75)                                                                                   # its dark body under the water
                p = [(a + c, y0, TOP), (b - c, y0, TOP), (b, y0 + c * 1.5, TOP), (b, y1 - c, TOP), (b - c, y1, TOP), (a + c, y1, TOP), (a, y1 - c, TOP), (a, y0 + c * 1.5, TOP)]
                k.q([(a + c, y0, WATER - .02), (b - c, y0, WATER - .02), (b, y0 + c * 1.5, WATER - .02), (b, y0 + c * 1.5, TOP), (b - c, y0, TOP), (a + c, y0, TOP), (a, y0 + c * 1.5, TOP), (a, y0 + c * 1.5, WATER - .02)], shade(t, .42), 1, .03)
                k.q(p, t, 1, .035); k.l([(a + c, y0 + .02, TOP), (b - c, y0 + .02, TOP)], shade(t, 1.42), .05)
                for j in range(4): u, w = r.uniform(a + .15, b - .2), r.uniform(y0 + .15, y1 - .15); q = r.uniform(.07, .22); k.q([(u + q * math.cos(h * .9), w + q * 1.2 * math.sin(h * .9), TOP) for h in range(7)], shade(t, r.choice((.84, .9, 1.1))), .8)
                if r.random() < .4: u = r.uniform(a + .1, b - .3); k.q([(u, y1 - .05, TOP), (u + .3, y1 - .02, TOP), (u + .22, y1 - .5, TOP), (u + .05, y1 - .35, TOP)], MOSS, .9)
                k.l([(a - .12, y0 - .10, WATER), (b + .12, y0 - .10, WATER)], '#a9c0d4', .03, .55)
def road(k, crowd=True, turned=False):
    s = k.s; r = random.Random(88)
    with k.at(FLAT, 0, 141): stones(k, 65.4, 87.0, seed=88)
    with k.at(FLAT, 2.4, 142):
        for x in (67.3,):                                                                              # two old marker stones, where the row begins and where it ends
            with k.g(0): k.q([(x - .22, 2.5, WATER), (x + .22, 2.5, WATER), (x + .19, 2.5, -.95), (x, 2.5, -.78), (x - .19, 2.5, -.95)], '#7c828b', 1, .05); k.moss(x - .22, x + .22, WATER, -1.3, 2.49); k.ripple(x, 2.5, .4)
    if crowd:                                                                                               # the people of that evening walk on the back row, beside her. Nobody before the tower
        for i, (x, y, way, lamp, h, hat) in enumerate(((62.6, .3, 1, 'hand', 1.7, False), (64.6, -.2, 1, None, 1.72, False), (65.5, -.3, 1, 'stick', 1.18, False), (68.0, .2, 1, 'stick', 1.78, False), (69.2, -.2, 1, None, 1.66, False), (71.4, -.1, 1, 'hand', 1.72, True), (72.5, .1, 1, None, 1.12, False), (74.6, .0, 1, 'stick', 1.70, False))):
            with k.at(FLAT, y, i): k.person(x, y, -1.72, h, 40 + i, way=way, lamp=lamp, hat=hat, pose='walk', warm=.75, child=h < 1.2)
    with k.at(FLAT, 2.2, 145):                                                                             # the paved boat ramp up to the gate
        H = lambda x: -2 + .5 * max(0, min(4, x - 86))
        with k.g(.3): k.slabs(86.6, 90, -1.45, 2.6, 0, .85, STONE_L, .06, .1, 3, up=H); k.slabs(90, 97, -1.45, 2.6, 0, 1.2, STONE_L, .06, .1, 3)
        with k.g(-3.6): p = [(86.5, -1.46, WATER), (90, -1.46, 0), (97, -1.46, 0), (97, -1.46, WATER)]; k.q(p, STONE_D, 1, .05); [(k.q([(x, -1.465, z0 + .03), (x + w - .04, -1.465, z0 + .03), (x + w - .04, -1.465, max(z0 + .05, min(z0 + .52, H(x + w) - .07))), (x, -1.465, max(z0 + .05, min(z0 + .52, H(x) - .07)))], shade(mix(STONE, STONE_D, .5 * r01(int(x * 9))), .82 + .3 * r01(int(x * 7) + j)), 1, .03), k.moss(x + .05, x + w - .1, z0 + .03, z0 + .24, -1.47, a=.9) if j == 0 else None) for j, (z0, xs) in enumerate(((WATER, (87.2, 88.0, 89.1)), (-1.15, (88.05, 88.9)), (-.58, (89.0,)))) for x, w in zip(xs, [d - c - 0.0 for c, d in zip(xs, xs[1:] + (90,))])]; k.stone(90, 97, WATER, -.02, -1.47, .56, STONE, .5); k.l([(86.6, -1.48, WATER), (90, -1.48, -.02), (97, -1.48, -.02)], '#a5a3aa', .06)
def gate_old(k):
    s = k.s; C = SANDST; r = random.Random(99)
    with k.at(FLAT, 1.8, 151):
        with k.g(.4): k.f(92, 98, 0, 5.0, 2.6, '#1a1116'); k.stone(92.2, 98, 0, 5, 2.55, .75, shade(C, .55), 0, ink=0, long=1.4); s.glow(94, 2.0, 2.4, 3.2, '#ff8a4a', .22)
        with k.g(.3): k.q([(92, -1.3, 5), (98, -1.3, 5), (98, 2.6, 5), (92, 2.6, 5)], '#130d12')
        with k.g(.2): k.stone(91.2, 92.3, 0, 5.0, 1.9, .74, C, .1, long=1.1)
    with k.at(FLAT, -1.3, 152):
        with k.g(.1): k.stone(91.6, 98, 5.0, 10.6, -1.25, .78, C, .03, ink=0, long=1.5); k.beam(91.3, 98, 10.4, 10.9, -1.35, shade(C, 1.15), .055, 0); k.beam(91.5, 98, 4.9, 5.35, -1.33, shade(C, 1.15), .055, 0); k.l([(91.6, -1.26, 5), (91.6, -1.26, 10.6)], INK, .06)
        with k.g(.05):                                                                                     # a plain tablet with a lantern carved in it
            k.f(93.2, 95.2, 7.0, 8.9, -1.3, shade(C, .62)); k.fr(93.2, 95.2, 7.0, 8.9, -1.3, .06); k.q([(94.2 + .38 * math.cos(i * .785 + .39), -1.31, 7.95 + .5 * math.sin(i * .785 + .39)) for i in range(8)], shade(C, 1.25), 1, .035); [k.l([(94.2 + q, -1.32, 7.5), (94.2 + q, -1.32, 8.4)], shade(C, .7), .035) for q in (-.15, .15)]; k.l([(94.2, -1.32, 8.4), (94.2, -1.32, 8.75)], shade(C, 1.25), .05); [k.l([(94.2 + q, -1.32, 7.47), (94.2 + q, -1.32, 7.28)], shade(C, 1.25), .05) for q in (-.2, -.07, .07, .2)]
            for i in range(5): u = 92 + 1.35 * i; k.f(u, u + .7, 10.9, 11.6, -1.3, shade(C, .9)); k.fr(u, u + .7, 10.9, 11.6, -1.3, .05)
        with k.g(0): k.house(7.5, 5, 12.0, 15.4, 18.2, seed=91, wins=((.1, .45), (.55, .9)), foot=None, poles=False, gallery=.8, key=.4, lamps=()) if 0 else None
    with k.at(Frame(91.9, 1.0, 0), .9, 5): k.house(8, 5, 11.4, 14.8, 17.6, seed=91, wins=((.08, .34), (.4, .7)), foot=None, poles=False, gallery=.8, key=.9)
    with k.at(FLAT, -1.6, 153): k.lantern(91.0, -1.5, 5.0, 1.55, 1.0); k.lantern(96.8, -1.5, 5.0, 1.55, 1.0); 
    with k.at(FLAT, -1.55, 154), k.g(0): k.beam(90.6, 92.0, 4.98, 5.15, -1.5, BEAM, .045, .3)
    s.glow(91.0, -1.3, .05, 3.4, '#ff8a4a', .30, .22)
def gate(k):
    """the gate tower of red sandstone: a high round arch, open, and behind it a warm lane that goes on"""
    s = k.s; C = '#94493b'; CD = '#6b332c'; r = random.Random(99); AX, AR, AZ = 93.30, 1.95, 2.45; YF, YB = -1.2, 2.7
    arc = lambda R, n=18, y=YF: [(AX - R * math.cos(math.pi * i / n), y, AZ + R * 1.04 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    with k.at(FLAT, 6.0, 151):                                                                             # the lane behind: steps up between two houses, a lit door, lamps
        with k.g(5): k.f(96.6, 114, 0, 7.6, 11.5, '#3a2630')
        with k.g(4.6):
            k.boards(96.7, 100.6, 0, 7.2, 10.5, '#7a483c', .5); k.boards(102.4, 108, 0, 7.4, 9.8, '#6a3e38', .5); k.f(100.5, 102.5, 0, 7.6, 11, '#8a5644')
            for i in range(5): k.f(100.4, 102.6, .28 * i, .28 * (i + 1), 10.1 + .1 * i, shade('#a8745c', .8 + .08 * i)); k.l([(100.4, 10.08 + .1 * i, .28 * (i + 1)), (102.6, 10.08 + .1 * i, .28 * (i + 1))], '#dca27c', .06)
            k.f(97.6, 99.3, 0, 3.3, 10.4, '#ffbe66'); k.f(97.8, 99.1, 0, 2.7, 10.39, '#ffe0a0'); k.fr(97.6, 99.3, 0, 3.3, 10.35, .14, '#4a2420'); k.l([(98.45, 10.3, 0), (98.45, 10.3, 3.3)], '#4a2420', .1); k.f(103.4, 105.0, 2.2, 4.0, 9.7, '#ffbe66'); k.fr(103.4, 105.0, 2.2, 4.0, 9.65, .14, '#4a2420')
            for u, z, v in ((100.0, 5.4, 10.0), (101.6, 6.4, 9.4), (102.7, 4.8, 8.8)): k.lantern(u, v, z, .95, 1.0, tassel=False)
        with k.g(4.0): k.q([(91.4, 2.6, 0), (99, 2.6, 0), (110, 11.2, 0), (96.6, 11.2, 0)], '#a87a66'); [k.l([(91.4 + 5.2 * t, 2.6 + 8.6 * t, 0), (99 + 11 * t, 2.6 + 8.6 * t, 0)], '#6e4a40', .05) for t in (.12, .26, .42, .6, .8)]; [k.l([(91.4 + 1.3 * i, 2.6, 0), (96.6 + 2.2 * i, 11.2, 0)], '#6e4a40', .045) for i in range(1, 6)]; s.glow(100, 8, 1.6, 6.0, '#ff9a50', .42); s.glow(97.5, 6, .1, 5, '#ffb060', .30, .3)
    with k.at(FLAT, 1.8, 152):
        with k.g(.9):                                                                                      # the thickness of the arch: its far side and its underside, lit
            F, B = arc(AR), arc(AR, y=YB)
            for i in range(18):
                a, b, c, d = F[i], F[i + 1], B[i + 1], B[i]; t = .50 + .55 * abs(math.cos(math.pi * (i + .5) / 18)); s_ = shade('#b8623f', t)
                with k.s.g(2.7, None, (a, (math.cos(math.pi * (i + .5) / 18), 0, -math.sin(math.pi * (i + .5) / 18)))): k.q([a, b, c, d], s_, 1, .025)
            k.q([(AX + AR, YF, 0), (AX + AR, YB, 0), (AX + AR, YB, AZ), (AX + AR, YF, AZ)], '#a85a3c', 1, .04); [k.l([(AX + AR, YF, .6 * j), (AX + AR, YB, .6 * j)], '#5c2c26', .035) for j in range(1, 4)]
    with k.at(FLAT, 2.7, 152):                                                                             # what one sees of it from the left: the pillar at the back, and the side over the opening
        with k.g(.3): [(k.f(91.0, 91.62, .66 * j, .66 * j + .66, YB, shade('#7c3c32', .85 + .3 * r01(j + 9))), k.fr(91.0, 91.62, .66 * j, .66 * j + .66, YB, .04)) for j in range(8)]
        with k.g(-1.0, cull=((91.0, 0, 5), (-1, 0, 0))): k.q([(91.0, YF, 4.75), (91.0, YB, 4.75), (91.0, YB, 10.6), (91.0, YF, 10.6)], '#5e2c28', 1, .05); [k.l([(91.0, YF, .66 * j), (91.0, YB, .66 * j)], INK, .035) for j in range(8, 16)]; [k.l([(91.0, YF + (1.3 if j % 2 else 2.4), .66 * j), (91.0, YF + (1.3 if j % 2 else 2.4), .66 * j + .66)], INK, .035) for j in range(8, 16)]; k.q([(91.0, YF, 4.62), (91.0, YB, 4.62), (91.0, YB, 5.28), (91.0, YF, 5.28)], '#7c4034', 1, .05)
    with k.at(FLAT, -1.2, 153):
        with k.g(.1):                                                                                      # the front, laid round the arch: courses of red stone
            z = 0.0; j = 0
            k.q([(91.0, YF, 0)] + arc(AR)[:1] + arc(AR)[:10] + [(AX, YF, 10.6), (91.0, YF, 10.6)], JOINT); k.q(arc(AR)[9:] + [(AX + AR, YF, 0), (98, YF, 0), (98, YF, 10.6), (AX, YF, 10.6)], JOINT)
            while z < 10.4:
                h = .66; u = 91.0 + (0 if j % 2 else -.0); first = True
                while u < 98:
                    w = r.uniform(.8, 1.6) * (.6 if first and j % 2 else 1); e = min(98, u + w); first = False; zz = z + h / 2; dz = zz - AZ; hole = AR + .50 if dz < 0 else (math.sqrt(max(0, 1 - (dz / 1.04 / (AR + .50)) ** 2)) * (AR + .50) if dz < (AR + .5) * 1.04 else 0)
                    pieces = [(u, e)] if not hole else [q for q in ((u, min(e, AX - hole)), (max(u, AX + hole), e)) if q[1] - q[0] > .12]
                    for a, b in pieces: t = shade(mix(C, CD, r.random() * .7), r.uniform(.88, 1.08)); k.q([(a + .03, YF - .01, z + .03), (b - .03, YF - .01, z + .03), (b - .03, YF - .01, z + h - .03), (a + .03, YF - .01, z + h - .03)], t); k.l([(a + .05, YF - .02, z + h - .06), (b - .05, YF - .02, z + h - .06)], shade(t, 1.25), .04); r.random() < .3 and k.q([(a + .1, YF - .02, z + .1), (a + .4, YF - .02, z + .14), (a + .3, YF - .02, z + .34), (a + .12, YF - .02, z + .3)], shade(t, .82))
                    u = e
                z += h; j += 1
        with k.g(.08):                                                                                     # its ring of wedge stones, two pale bands
            n = 13; q = lambda a, R: (AX - R * math.cos(a), YF - .03, AZ + R * 1.04 * math.sin(a))
            for i in range(n): a0, a1 = math.pi * i / n, math.pi * (i + 1) / n; k.q([q(a0 + .012, AR), q(a1 - .012, AR), q(a1 - .012, AR + (.62 if i == n // 2 else .52)), q(a0 + .012, AR + (.62 if i == n // 2 else .52))], shade('#b9705a', r.uniform(.86, 1.08)), 1, .035)
            for e in (-1, 1):
                for j in range(3): a, b = sorted((AX + e * AR, AX + e * (AR + .52))); k.f(a, b, AZ / 3 * j + .02, AZ / 3 * (j + 1) - .02, YF - .03, shade('#b9705a', r.uniform(.84, 1.05))); k.fr(a, b, AZ / 3 * j + .02, AZ / 3 * (j + 1) - .02, YF - .035, .035)
            k.beam(90.7, 98, 5.35, 5.75, YF - .10, '#a8604e', .055, 0); k.beam(90.7, 98, 10.3, 10.8, YF - .10, '#a8604e', .055, 0); k.l([(91.0, YF - .02, 0), (91.0, YF - .02, 10.4)], INK, .065)
        with k.g(.05):                                                                                     # a plain tablet with a lantern carved in it, over the arch
            u0, z0 = AX, 7.9; k.f(u0 - 1.0, u0 + 1.0, z0 - .95, z0 + .95, YF - .05, shade(C, .60)); k.fr(u0 - 1.0, u0 + 1.0, z0 - .95, z0 + .95, YF - .05, .06); k.q([(u0 + .38 * math.cos(i * .785 + .39), YF - .06, z0 + .5 * math.sin(i * .785 + .39)) for i in range(8)], '#c98468', 1, .035); [k.l([(u0 + q, YF - .07, z0 - .45), (u0 + q, YF - .07, z0 + .45)], CD, .035) for q in (-.15, .15)]; k.l([(u0, YF - .07, z0 + .45), (u0, YF - .07, z0 + .8)], '#c98468', .05)
            for i in range(6): u = 91 + 1.35 * i; k.f(u, u + .7, 10.8, 11.5, YF - .05, shade(C, .9)); k.fr(u, u + .7, 10.8, 11.5, YF - .05, .05)
    with k.at(Frame(91.6, 1.0, 0), .9, 5): k.house(8, 5, 11.3, 14.7, 17.5, seed=91, wins=((.08, .34), (.4, .7)), foot=None, poles=False, gallery=.8, key=.9)
    with k.at(FLAT, -1.6, 154): k.lantern(90.15, -1.45, 5.0, 1.35, 1.0); k.lantern(97.0, -1.45, 4.9, 1.45, 1.0)
    with k.at(FLAT, -1.5, 155), k.g(0): k.beam(89.8, 91.2, 4.98, 5.16, -1.42, BEAM, .045, .3)
    s.glow(AX - .5, -1.0, .05, 4.6, '#ff9a55', .34, .20); s.glow(AX, 1.0, 2.2, 3.6, '#ff9048', .30)
def right_bank(k):
    for x, y, d, w, zf, ze, zr, sd, b in ((101, 14, -14, 7, 3.2, 7.4, 10.4, 61, 'wood'), (110, 13, -10, 7, 3.8, 8.6, 11.6, 62, ('white', 6)), (120, 14, -8, 8, 3.2, 7.6, 10.6, 63, 'wood')):
        with k.at(Frame(x, y, d), y): k.house(w, 5, zf, ze, zr, seed=sd, body=b, wins=((.08, .30), (.38, .62), (.7, .92)), people=3, key=y, dark=.95)
def boatman(k, x, y, z, h, lift=False, way=1):
    """the man of the boat: indigo coat, red sash, grey beard, a wide straw hat. Only the water has him"""
    q = h / 1.7; X = lambda a, b: (x + way * a * q, y, z + b * q); ln = .042 * q; C, CL = '#4f62a8', '#8fa0d8'; S = '#dca070'; ST, SD = '#e8c47c', '#a87c42'
    k.q([X(-.20, .70), X(.22, .70), X(.26, 0), X(.05, 0), X(.01, .5), X(-.05, 0), X(-.25, 0)], '#3a3444', 1, ln)
    k.q(smooth([X(-.30, .56), X(-.27, .95), X(-.30, 1.28), X(-.14, 1.43), X(.14, 1.43), X(.30, 1.28), X(.27, .95), X(.32, .56), X(0, .52)], 3), C, 1, ln); k.q([X(.08, 1.40), X(.25, 1.28), X(.22, .95), X(.27, .60), X(.10, .57)], CL)
    k.q([X(-.11, 1.42), X(.11, 1.42), X(.02, 1.24)], '#c9b896', 1, ln * .5); k.q([X(-.28, .99), X(.27, .99), X(.28, .87), X(-.28, .87)], '#d0503c', 1, ln * .7)
    a = [X(-.24, 1.28), X(-.46, 1.12), X(-.62, 1.24)]; k.l(a, INK, .21 * q); k.l(a, C, .15 * q); k.q([X(-.64 + .075 * math.cos(i), 1.26 + .075 * math.sin(i)) for i in range(6)], S, 1, ln * .6)
    b = [X(.24, 1.28), X(.50, 1.46), X(.66, 1.80)] if lift else [X(.24, 1.28), X(.38, 1.02), X(.30, .80)]; k.l(b, INK, .21 * q); k.l(b, CL, .15 * q); u, _, w = b[-1]; k.q([(u + .075 * q * math.cos(i), y, w + .075 * q * math.sin(i)) for i in range(6)], S, 1, ln * .6)
    k.q([X(.01 + .165 * math.cos(i * .52), 1.60 + .185 * math.sin(i * .52)) for i in range(12)], S, 1, ln)
    if lift: k.q(smooth([X(-.17, 1.60), X(-.13, 1.76), X(.0, 1.82), X(.13, 1.76), X(.17, 1.62), X(.09, 1.70), X(-.06, 1.70)], 3), '#5a5560', .9); k.q([X(.0 + .07 * math.cos(i), 1.85 + .07 * math.sin(i)) for i in range(6)], '#5a5560', 1, ln * .5)
    k.q([X(-.09, 1.51), X(.11, 1.51), X(.06, 1.42), X(.01, 1.37), X(-.05, 1.42)], '#a9a6ac'); [k.l([X(e - .035, 1.625), X(e + .035, 1.625)], INK, .035 * q) for e in (-.065, .085)]
    H = lambda x0, z0, g: (lambda R: (k.q([R(-.52, -.02), R(-.02, .34), R(.02, .34), R(.52, -.02), R(.30, -.08), R(-.30, -.08)], ST, 1, ln * 1.1), k.q([R(-.52, -.02), R(-.02, .34), R(-.12, .0), R(-.30, -.08)], SD), [k.l([R(0, .33), R(v, -.05)], SD, .022 * q) for v in (.02, .2, .36)]))(lambda a, b: X(x0 + a * math.cos(g) - b * math.sin(g), z0 + a * math.sin(g) + b * math.cos(g)))
    H(.80, 1.98, -.45) if lift else H(.0, 1.77, 0)
def big_boat(k, man=True):
    with k.at(Frame(82.3, 4.6, 0), 5.0, 161): k.boat(6.2, h=1.40)
    if man:
        with k.at(FLAT, 4.4, 162):
            with k.g(0, only='water'): k.s.glow(83.0, 4.6, .3, 2.4, '#ffb060', .30); k.l([(83.95, 4.52, WATER - .4), (84.1, 4.52, 2.4)], '#e6c07a', .085); boatman(k, 83.1, 4.45, -1.10, 2.15, True, -1)
            k.lantern(84.6, 4.35, .85, .58, 1.0, only='water', tassel=False)
def first_boat(k, man=True):
    with k.at(Frame(-.60, 26, 0), 25, 4): k.boat(6.9, h=1.30)
    if man:
        with k.at(FLAT, 25.4, 5):
            with k.g(0, only='water'): k.s.glow(.6, 25.45, -.4, 3.2, '#ffb060', .50); k.l([(-.42, 25.42, WATER - .3), (-.56, 25.42, 1.7)], '#f0cd86', .11); boatman(k, .30, 25.35, -1.62, 1.92)
            k.lantern(1.75, 25.3, .24, .68, 1.0, only='water', tassel=False)
def near(k):
    """dark things close to the eye, outside the way"""
    s = k.s
    with k.at(FLAT, -5.2, 171):
        with k.g(0):
            for x, h in (): k.q([(x - .05, -5.2, -4), (x + .05, -5.2, -4), (x + .25, -5.2, -4 + h), (x + .28, -5.2, -4 + h)], '#101a20')
def lanterns_turned(k):
    """in the turned room a rope with lamps runs from the horn down to a pole beside the boardwalk. Her long fall goes just over it"""
    A, B = (24.05, 1.5, 15.0), (12.7, 1.5, 2.1); at = lambda t: (A[0] + (B[0] - A[0]) * t, 1.5, A[2] + (B[2] - A[2]) * t - .55 * math.sin(math.pi * t))
    with k.at(FLAT, 1.5, 181):
        with k.g(.1): k.timber((12.75, 1.55, WATER - .1), (12.6, 1.55, 2.5), .24, '#5a4a52', ink=.045); k.beam(12.3, 12.95, 2.06, 2.22, 1.5, BEAM, .045)
        with k.g(0): p = [at(i / 24) for i in range(25)]; k.l(p, INK, .085); k.l(p, '#a08a6c', .045)
        for i in range(10): x, y, z = at((i + .6) / 10.2); k.lantern(x, y - .05, z, .82, 1.0)
ALL = 'river far moon opening boat lane wall cloths under wheel hoist foot gallery roofs supper wreck road gate bank isle tower bigboat near'.split()
def build(who=(), turned=False, only=(), lift=-1.0, shadow=None, man=True, crowd=True, after=None):
    s = Scene(); k = Kit(s); on = lambda n: not only or n in only
    on('river') and river(k, turned)
    if on('far'): far_village(k); far_bank(k)
    on('moon') and moon(k); on('opening') and opening(k, turned); on('boat') and first_boat(k, man)
    on('lane') and lane(k); on('wall') and firewall(k); on('cloths') and cloths(k, shadow); on('under') and undercroft(k); on('wheel') and wheel(k); on('hoist') and hoist(k, lift); on('foot') and millfoot(k)
    on('gallery') and gallery(k); on('roofs') and roofs(k); on('supper') and supper(k); on('wreck') and wreck(k, turned); on('road') and road(k, crowd, turned); on('gate') and gate(k); on('bank') and right_bank(k)
    on('isle') and island(k); on('tower') and tower(k); (on('bigboat') and not turned) and big_boat(k); on('near') and near(k); turned and lanterns_turned(k)
    from figs import put
    for w in who: put(s, *w)
    after and after(k)
    return s
