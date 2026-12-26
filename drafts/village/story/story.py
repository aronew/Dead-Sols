"""story.py one N OUT.png [px]     one picture of the way (13-15: the other way round, numbered 14-16 on its sheet)
story.py way [N,N] OUT.png       all of them small
story.py whole|both OUT.png      the whole place with the way (both: turned round, with its own way)
story.py sheet [N,N] OUT.png     the picture sheet, each picture for itself in the folder story beside it (N counts from 0, -1 the whole place: only these again)
story.py turned [N,N] OUT.png    the second sheet: the other way round (12, 13, 14, -2)"""
import math, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import place
from ink import View, shade
from things import *
INTER = '/usr/share/fonts/opentype/inter/Inter-%s.otf'; CREAM, BLUE, NIGHT = '#ffe9b0', '#a9dcff', '#0b1522'
T = (.95, .95, 1.0); TW = (1.04, .97, .92)
def slash(k, x, z, way, r=1.75, c='#fff6e0'):
    """the bright arc of her blade"""
    with k.at(FLAT, -.3, 1), k.g(0):
        a = [(-.95 + 2.1 * i / 20) for i in range(21)]; o = [(x + way * r * math.cos(t), -.3, z + r * .92 * math.sin(t)) for t in a]; n = [(x + way * (r - .62 * math.sin(math.pi * i / 20) ** .8) * math.cos(t) - way * .08, -.3, z + (r - .62 * math.sin(math.pi * i / 20) ** .8) * .92 * math.sin(t)) for i, t in enumerate(a)]
        k.q(o + n[::-1], '#9fc4ea', .55); m = [tuple(p * .6 + q * .4 for p, q in zip(e, f)) for e, f in zip(o, n)]; k.q(o + m[::-1], c, .95)
        for i in range(7): t = -.5 + .25 * i; k.l([(x + way * (r + .1) * math.cos(t), -.31, z + (r + .1) * math.sin(t)), (x + way * (r + .35 + .3 * (i % 3)) * math.cos(t + .05), -.31, z + (r + .35 + .3 * (i % 3)) * math.sin(t + .05))], '#ffd79a', .045)
def splash(k, x, y=-.2):
    with k.at(FLAT, y, 2), k.g(0):
        for i in range(17): a = math.pi * (.08 + .84 * i / 16); l = .5 + 1.0 * place.r01(i); X, Z = x + .35 * math.cos(a), WATER + .05; k.q([(X - .05, y, Z), (X + .05, y, Z), (X + l * .8 * math.cos(a), y, Z + l * math.sin(a))], '#cfe0ee', .8); k.q([(X + l * 1.0 * math.cos(a) + .05 * math.cos(j), y, Z + l * 1.12 * math.sin(a) + .05 * math.sin(j)) for j in range(6)], '#e6f1f8', .9)
def rings(k, x, y=0.0, n=3, r=.55):
    with k.at(FLAT, y + .3, 3), k.g(0):
        for i in range(n): q = r * (1 + i * .85); k.l([(x + q * math.cos(j * .262), y + q * .75 * math.sin(j * .262), WATER) for j in range(25)], '#bcd2e6', .05 - .01 * i, .75 - .2 * i)
def birds(k, B):
    """small grey birds on what carries her; up=1: they fly up"""
    for i, (x, z, w, up) in enumerate(B):
        c = '#5d6a80' if i % 2 else '#77849a'; X = lambda a, b: (x + w * a * .9, -.5, z + b * .9)
        with k.at(FLAT, -.5, 4), k.g(0):
            if up:
                f = (.9, .35, 1.1)[i % 3]; far = [X(.05, .06), X(-.06, .10 + .26 * f), X(-.34, .10 + .42 * f), X(-.50, .04 + .44 * f), X(-.30, .02 + .22 * f), X(-.14, .03)]; near_ = [X(.12, .06), X(.16, .12 + .28 * f), X(.40, .12 + .50 * f), X(.60, .06 + .54 * f), X(.40, .02 + .26 * f), X(.16, .0), X(-.04, .02)]
                k.q(smooth(far + far[:1], 3), shade(c, .62)); k.q(smooth([X(-.40, .0), X(-.14, .10), X(.12, .12), X(.26, .10), X(.36, .05), X(.24, -.02), X(.02, -.05), X(-.20, -.02), X(-.40, .0)], 3), shade(c, .9)); k.q(smooth(near_ + near_[:1], 3), shade(c, 1.25))
            else: k.q(smooth([X(-.36, .10), X(-.10, .20), X(.10, .30), X(.20, .36), X(.27, .30), X(.20, .20), X(.10, .07), X(-.10, .05), X(-.36, .10)], 3), c, 1, .028); k.q([X(-.32, .11), X(-.02, .19), X(.05, .12), X(-.12, .08)], shade(c, .7)); k.l([X(-.02, .06), X(-.02, 0)], '#c9785a', .025); k.l([X(.06, .06), X(.06, 0)], '#c9785a', .025); k.q([X(.26, .31), X(.34, .28), X(.26, .27)], '#caa36a')
def lit(k, x, z, r=2.6, c='#ff9a4a', a=.3): k.s.glow(x, -.35, z, r, c, a)
def V(cap, x, z, way=1, clip='run', i=6, cam=None, floor=None, foes=(), go=(), turned=False, tint=T, look=None, wide=None, after=(), y=0.0, far=1.0, size=(23.1, 13.0), **kw):
    return dict(cap=cap, cam=max(11.55, x + 2.9 * way) if cam is None else cam, floor=z if floor is None else floor, who=[(*f, *([1] if len(f) < 6 else []), T) if len(f) < 7 else f for f in foes] + ([('hero', clip, i, x, z, way, tint, y)] if clip else []), go=go, turned=turned, look=look, wide=wide, after=after, far=far, size=size, kw=kw)
WAY = [
 V('A still night on the black river', 4.9, 0, clip='stand', cam=11.55, after=[(birds, [(12.6, 0, -1, 0), (13.1, 0, 1, 0), (15.6, 0, -1, 0)])]),
 V('The boat is empty. In the water its man is still there', 4.9, 0, clip=None, cam=11.55, look=(-3.22, -2.07), wide=4.4),
 V('Under the houses: whoever fights here fights twice', 36.7, -2, 1, 'atk1', 4, cam=38.0, floor=-2, foes=[('tech', 'hurt', 0, 39.0, -2, -1), ('riot', 'walk', 3, 43.4, -1, -1)], after=[(rings, 36.7), (rings, 39.1), (splash, 38.9), (slash, 36.9, -.9, 1)]),
 V('Only the way up is lit: the wheel lifts her', 47.6, 1.9, clip='stand', cam=45.2, floor=1.3, lift=1.9, go=([(39.2, -2), (41.2, -1.2), (45.6, -1)], [(48.0, 5.0), (48.0, 7.8)]), way=-1),
 V('The house of masks. One is missing', 41.8, 7, -1, 'atk1', 4, cam=37.4, foes=[('tech', 'hurt', 0, 39.5, 7, 1), ('riot', 'walk', 3, 32.2, 7, 1)], lift=7, after=[(slash, 41.6, 8.1, -1)], go=([(48, 7), (44, 7)], [(37.6, 7), (33.8, 7)])),
 V('Up the white wall. Somebody walks behind the cloths', 26.9, 11, 1, 'stand', 0, cam=29.4, floor=10.0, shadow=(28.4, 11.0), go=([(31.2, 7.1), (29.4, 9.1), (28.2, 10.2), (27.6, 11)], [(25.4, 13.6), (24.9, 14.2), (25.8, 16.4), (28.2, 17.6), (30.6, 16.2)]), man=False),
 V('Over the dark roofs, a fight before the moon', 41.3, 15.5, 1, 'atk1', 4, cam=36.2, floor=12.4, foes=[('archer', 'draw', 4, 43.6, 15, -1), ('riot', 'walk', 3, 46.4, 13, -1)], go=([(33.0, 16), (36, 14.5), (38.0, 13.7), (39.9, 15.3)],), after=[(slash, 41.5, 16.6, 1)]),
 V('Supper is still steaming. Behind the table the floor ends', 52.7, 17, clip='stand', i=0, cam=55.4, floor=16.2, go=([(48.6, 15.1), (50.0, 17)], [(55.6, 17), (58.6, 17), (61.4, 17.9), (63.0, 16.0)])),
 V('Jump! There is a tower down there, but only in the water', 64.0, 17.1, 1, 'fall', 0, cam=71.4, floor=4.5, far=1.82, size=(42.0, 24.85), go=([(52.8, 17), (58.4, 17), (60.4, 18.8), (62.2, 18.8)], [(65.9, 14.3), (67.5, 11.8), (69.4, 8.3), (71.4, 4.6), (73.4, .8), (74.2, -.8)]), after=[(birds, [(60.8, 14.4, -1, 1), (59.9, 15.9, -1, 1), (61.6, 12.9, 1, 1), (67.4, 16.6, 1, 1), (68.8, 17.9, 1, 1)])]),
 V('Above the water she is alone', 73.4, -2, 1, 'stand', 0, cam=77.4, floor=-3.6, after=[(rings, 73.4)]),
 V('The empty boat again. Its man lifts his hat to her', 0, 0, clip=None, cam=80.4, floor=-2.6, look=(3.6, -2.5), wide=11.5),
 V('The red gate has the first real light', 88.6, -.7, i=0, clip='stand', cam=84.45, floor=-1.0, go=([(80.4, -2), (85.4, -2), (87.2, -1.6)], [(90.2, 0), (93.6, 0)]), after=[(birds, [(91.6, 0, -1, 0), (92.2, 0, -1, 0)])]),
 # the other way round (second sheet)
 V('The way back begins at the red gate. The tower comes first', 82.4, -2, -1, 'stand', 0, cam=77.4, floor=-3.6, turned=True, go=([(93.6, 0), (90, 0), (86.4, -1.9)],), after=[(rings, 82.4)]),
 V('Up through the open rooms. In every hole hangs a lamp', 54.3, 8.9, -1, 'jump', 1, cam=59.6, floor=6.4, turned=True, size=(14.6, 26.53), far=1.8, go=([(66.6, -1.9), (58.4, 2.4), (55.4, 3.9), (54.2, 5.6)], [(54.0, 9.4), (55.6, 8.3), (58.0, 9.6), (57.7, 12.3), (56.0, 12.7), (54.3, 13.6), (54.3, 15.6), (55.2, 17.1), (57.0, 17.1)])),
 V('One long leap along the lamps, home', 20.9, 12.8, -1, 'fall', 0, cam=17.6, floor=5.2, turned=True, far=1.5, size=(39.7, 22.35), go=([(30.4, 16.2), (26.6, 16.6), (24.9, 15.3), (23.0, 14.9)], [(19.0, 10.0), (18.1, 8.4), (17.1, 6.7), (16.1, 4.9), (15.1, 3.1), (14.2, 1.2)])),
]
FIRST = 12
BIG = (0, 8)
SPOT = {0: (0, 0), 1: (2, 0), 2: (2, 1), 3: (0, 2), 4: (1, 2), 5: (2, 2), 6: (0, 3), 7: (0, 4), 8: (1, 3)}
def soft(p, n=12): return [(a, b) for a, b in smooth([tuple(q) for q in p], n)]
def dashes(im, P, pts, lift, unit, arrow=True, w=.13, dash=.46, gap=.34, k=2, a=1.0, c=CREAM):
    """a cream dashed line with a dark edge along pts (cells)"""
    big = Image.new('RGBA', (im.width * k, im.height * k), (0, 0, 0, 0)); d = ImageDraw.Draw(big); run, rest = [], 0.0; pts = soft(pts)
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        l = math.hypot(x1 - x0, z1 - z0); t = .04 - rest
        while t <= l: run.append((x0 + (x1 - x0) * t / l, z0 + lift + (z1 - z0) * t / l)); t += .04
        rest = (rest + l) % .04 if l else rest
    step, long = int((dash + gap) / .04), int(dash / .04); run = run[::-1]; first = int(.30 / .04) if arrow else 0; seg = [run[i:i + long] for i in range(first, len(run), step)]; seg = [q for q in seg if len(q) > 3]; Q = lambda p: tuple(v * k for v in P(*p)); tip, back = run[0], run[min(len(run) - 1, 10)]
    for c, ww in ((NIGHT, w * 2.0), (c, w)):
        r = ww * unit * k / 2
        for q in seg: d.line([Q(p) for p in q], fill=c, width=max(1, int(2 * r)), joint='curve'); [d.ellipse([Q(p)[0] - r, Q(p)[1] - r, Q(p)[0] + r, Q(p)[1] + r], fill=c) for p in (q[0], q[-1])]
        if arrow:
            (x, y), (u, v) = Q(tip), Q(back); l = math.hypot(x - u, y - v) or 1; e, f = (x - u) / l, (y - v) / l; g = (ww - w) * unit * k * .5; h = w * 2.6 * unit * k
            d.polygon([(x + e * (h * 1.25 + g * 2), y + f * (h * 1.25 + g * 2)), (x - f * (h + g * 1.6) - e * g, y + e * (h + g * 1.6) - f * g), (x + f * (h + g * 1.6) - e * g, y - e * (h + g * 1.6) - f * g)], fill=c)
    big = big.resize(im.size, Image.LANCZOS)
    if a < 1: big.putalpha(big.getchannel('A').point(lambda v: int(v * a)))
    out = im.convert('RGBA'); out.alpha_composite(big); return out.convert('RGB')
def one(v, px=50, ss=2, line=True):
    after = lambda k: [f(k, *a) for f, *a in v['after']]
    s = place.build(who=v['who'], turned=v['turned'], after=after, **v['kw']); W, H = v['size']; z = W / v['wide'] if v['wide'] else 1.0
    w = View(v['cam'], v['floor'], px * z, ss, far=v['far'], wide=W / z, high=H / z, look=v['look']); im = Image.fromarray(w.picture(s, v['turned']))
    def P(x, z): a, b = w.at((x, -.1, z)); return (im.width - a / ss if v['turned'] else a / ss), b / ss
    for i, p in enumerate(v['go']): im = im if not p or not line else dashes(im, P, p, .5, px, i > 0, w=.11, a=1.0 if i else .62)
    return im
LINE = [(2.2, 0), (12, 0), (18, 0), (20, 1), (22, 2), (24, 2), (27, .5), (30, -1), (33.6, -1), (34.8, -1.9), (37, -2), (40.2, -2), (41.4, -1.1), (45, -1), (47.6, -.9), (48.4, .4), (48.4, 5.4), (47.6, 6.8), (46, 7.05), (38, 7), (32, 7.05), (30.6, 7.7), (29.6, 9.0), (28.2, 9.9), (27.2, 11), (26.0, 12.6), (24.9, 14), (25.0, 15.4), (26.4, 17.0), (28.6, 17.6), (30.8, 16.3), (33, 16), (36, 14.5), (39, 13.05), (45.6, 13), (47.4, 13.8), (48.8, 15.05), (50.0, 16.6), (51.4, 17), (57.6, 17)] + [(59.4, 18.4), (60.6, 19.3), (61.6, 19.2), (63.5, 17.7), (65.5, 15.0), (67.5, 11.8), (69.4, 8.3), (71.4, 4.6), (73.4, .8), (74.8, -1.9), (76, -2), (85.6, -2), (88, -1), (90, 0), (93.6, 0)]
BACK = [(93.6, 0), (90, 0), (86, -2), (68, -2), (62, .6), (57.6, 2.8), (55.2, 4.0), (54.1, 6.4), (54.1, 8.8), (55.8, 8.4), (57.9, 9.6), (57.6, 12.2), (55.6, 12.8), (54.3, 13.7), (54.2, 15.6), (53.6, 17.1), (50.4, 17.1), (48.6, 15.2), (46.4, 13.3), (39.4, 13.1), (33.4, 15.9), (30.6, 16.2), (28.4, 16.8), (25.6, 15.0), (24.2, 15.3), (22.7, 14.7), (20.9, 12.8), (19.0, 10.0), (17.1, 6.7), (15.1, 3.1), (13.4, .1), (11, 0), (2.2, 0)]
DOTS = [(4.0, .2), (13.4, -4.9), (37.6, -2.4), (48.6, 1.6), (38, 7), (27.4, 11.6), (39.8, 13.2), (53.0, 17.2), (66.6, 8.6), (74.6, -2), (83.4, -6.6), (89.0, -.6)]
DOTS2 = [(80.6, -2), (57.6, 7.4), (20.2, 9.4)]
def whole(width=2352, x0=-2.6, x1=97.0, z0=-8.6, z1=27.8, back=False):
    """the whole place from far away, with the way and the numbers of the pictures. back: the same place turned round, with its own way"""
    px = width / (x1 - x0); v = View((x0 + x1) / 2, 0, px, 2, far=5.0, wide=x1 - x0, high=z1 - z0, eye=(z0 + z1) / 2); im = Image.fromarray(v.picture(place.build(who=[('hero', 'stand', 0, 92.4 if back else 4.9, 0, -1 if back else 1, T)], turned=back), back, glow=.35))
    P = lambda x, z: (((x1 - x) if back else (x - x0)) * px, (z1 - z) * px); im = dashes(im, P, BACK if back else LINE, .55, px, w=.17, dash=.65, gap=.42, c=CREAM); k = 2; big = im.resize((im.width * k, im.height * k), Image.LANCZOS); d = ImageDraw.Draw(big); f = ImageFont.truetype(INTER % 'Bold', int(1.02 * px * k))
    for i, (x, z) in enumerate(DOTS2 if back else DOTS): (cx, cy), r = P(x, z + 3.1), .86 * px * k; cx, cy = cx * k, cy * k; d.ellipse([cx - r * 1.12, cy - r * 1.12, cx + r * 1.12, cy + r * 1.12], fill=NIGHT); d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=CREAM); d.text((cx, cy), str(i + 1 + (FIRST + 1 if back else 0)), font=f, fill='#14202e', anchor='mm')
    return big.resize(im.size, Image.LANCZOS)
W = 2400; GAP = 24; CAP = 58; w3 = (W - 4 * GAP) // 3; h3 = round(w3 * 13 / 23.1); W2 = 2 * w3 + GAP; H2 = 2 * h3 + CAP; wh = (W - 3 * GAP) // 2; WF = W - 2 * GAP
def size_of(i): return (W2, H2) if i in BIG else (WF, round(WF * 13 / 23.1)) if i == 9 else (wh, round(wh * 13 / 23.1)) if i in (10, 11) else (wh, round(wh * 13 / 23.1)) if i in (12, 14) else (w3, h3)
def job(a):
    if a < 0: return whole(back=a == -2)
    v = WAY[a]; w = size_of(a)[0] if a != 13 else 1030; return one(v, max(50, min(102, math.ceil(w * (1.12 if a != 9 else 1.0) / v['size'][0]))))
def singles(folder, todo):
    from multiprocessing import Pool
    name = lambda i: '%s/%s.png' % (folder, {-1: '13', -2: '17'}.get(i) or '%02d' % (i + 1 + (1 if i >= FIRST else 0)))
    with Pool(3) as p:
        for i, m in zip(todo, p.imap(job, todo, 1)): m.save(name(i))
    return name
def put_on(S, d, m, x, y, a, b, t, text, size=26):
    r = max(a / m.width, b / m.height); m = m.resize((max(a, round(m.width * r)), max(b, round(m.height * r))), Image.LANCZOS); o, u = (m.width - a) // 2, (m.height - b) // 2; S.paste(m.crop((o, u, o + a, u + b)), (x, y)); f, g = ImageFont.truetype(INTER % 'Bold', size), ImageFont.truetype(INTER % 'Medium', size); t += '  '
    while d.textlength(t, font=f) + d.textlength(text, font=g) > a - 4: size -= 1; f, g = ImageFont.truetype(INTER % 'Bold', size), ImageFont.truetype(INTER % 'Medium', size)
    d.text((x + 2, y + b + 12), t, font=f, fill='#ffd79a'); d.text((x + 2 + d.textlength(t, font=f), y + b + 12), text, font=g, fill='#e8eef4')
def sheet(out, only=None):
    """the sheet of the way: 12 pictures and the whole place"""
    folder = os.path.join(os.path.dirname(out), 'story'); os.makedirs(folder, exist_ok=True); L = list(range(FIRST)) + [-1]; name = singles(folder, [i for i in L if only is None or i in only]); o = lambda i: Image.open(name(i)).convert('RGB')
    f = size_of(9)[1]; b = size_of(10)[1]; tail = o(-1); H = GAP + 5 * (h3 + CAP) + (f + CAP) + (b + CAP) + tail.height + CAP + 6; S = Image.new('RGB', (W, H), '#0c131d'); d = ImageDraw.Draw(S)
    for i, (c, r) in SPOT.items(): put_on(S, d, o(i), GAP + c * (w3 + GAP), GAP + r * (h3 + CAP), *size_of(i), str(i + 1), WAY[i]['cap'], 36 if i in BIG else 26)
    y = GAP + 5 * (h3 + CAP); put_on(S, d, o(9), GAP, y, *size_of(9), '10', WAY[9]['cap'], 36); y += f + CAP
    for c, i in enumerate((10, 11)): put_on(S, d, o(i), GAP + c * (wh + GAP), y, *size_of(i), str(i + 1), WAY[i]['cap'], 30)
    y += b + CAP; put_on(S, d, tail, GAP, y, tail.width, tail.height, '13', 'The whole place, and the way through it', 34); S.save(out); return S.size
def turned_sheet(out, only=None):
    """the second sheet: the same place the other way round"""
    folder = os.path.join(os.path.dirname(out), 'story'); os.makedirs(folder, exist_ok=True); L = [-2, 12, 13, 14]; name = singles(folder, [i for i in L if only is None or i in only]); o = lambda i: Image.open(name(i)).convert('RGB')
    top = o(-2); tw = 910; ww = W - 3 * GAP - tw; hh = round(ww * 13 / 23.1); th = 2 * hh + CAP; S = Image.new('RGB', (W, GAP + top.height + CAP + th + CAP + 6), '#0c131d'); d = ImageDraw.Draw(S); put_on(S, d, top, GAP, GAP, top.width, top.height, '', 'The same place the other way round: in by the red gate, out over the boardwalk', 34)
    y = GAP + top.height + CAP; put_on(S, d, o(12), GAP, y, ww, hh, '14', WAY[12]['cap'], 30); put_on(S, d, o(14), GAP, y + hh + CAP, ww, hh, '16', WAY[14]['cap'], 30); put_on(S, d, o(13), 2 * GAP + ww, y, tw, th, '15', WAY[13]['cap'], 30); S.save(out); return S.size
if __name__ == '__main__':
    t = time.time(); what, out = sys.argv[1], sys.argv[-1]
    if what == 'one': im = one(WAY[int(sys.argv[2]) - 1], int(sys.argv[4]) if len(sys.argv) > 4 else 50); im.save(sys.argv[3]); print(im.size, '%.1f s' % (time.time() - t))
    elif what in ('whole', 'both'): m = whole(back=what == 'both'); m.save(out); print(m.size, '%.1f s' % (time.time() - t))
    elif what in ('sheet', 'turned'): print(out, (sheet if what == 'sheet' else turned_sheet)(out, only=[int(v) for v in sys.argv[2].split(',')] if len(sys.argv) > 3 else None), '%.1f s' % (time.time() - t))
    elif what == 'way':
        from multiprocessing import Pool
        pick = [int(v) - 1 for v in sys.argv[2].split(',')] if len(sys.argv) > 3 else range(len(WAY)); L = [WAY[i] for i in pick]
        with Pool(3) as p: ims = p.starmap(one, [(v, 50) for v in L], 1)
        c = 2; w, h = ims[0].size; S = Image.new('RGB', (c * (w + 8) - 8, ((len(ims) + c - 1) // c) * (h + 8) - 8), '#000'); [S.paste(m.resize((w, h)) if m.width / m.height > 1.5 else m.resize((int(m.width * h / m.height), h)), ((i % c) * (w + 8), (i // c) * (h + 8))) for i, m in enumerate(ims)]; S.save(out); print(S.size, '%.1f s' % (time.time() - t))
