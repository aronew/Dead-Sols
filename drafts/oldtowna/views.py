"""Rough views of the plan, only boxes: what the camera sees at a spot. python3 views.py OUT.png "x,height;x,height;..."  (height of her feet)
Camera: 16 before her, 2.86 over her feet, 23.1 x 13 cells, kept inside the room. Numbers of the plan stand here and nowhere else."""
import json, math, os, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'bin'))
from where import where
HERE = os.path.dirname(os.path.abspath(__file__)); OWN = Image.open(HERE + '/../../loc/oldtown.png').convert('RGB'); OW, OH = OWN.size
W = 91; TX = (6.0, 60.6, 12.0, 32.7); WATER = -4.8; TIGER = 64; PXH = 720; SC = PXH / 13; PXW = round(23.1 * SC)
prims = []                                                        # (depth, points, colour, alpha)
def poly(pts, col, a=255, d=None): prims.append((sum(p[1] for p in pts) / len(pts) if d is None else d, pts, col, a))
def box(x0, x1, y0, y1, z0, z1, col, top=None, side=None, under=None):
    dk = lambda c, f: tuple(int(v * f) for v in c)
    poly([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], col, d=y0)
    e = 0.01
    poly([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], top or dk(col, 1.25), d=y0 + e)
    poly([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], under or dk(col, 0.45), d=y0 + e)
    for x in (x0, x1): poly([(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)], side or dk(col, 0.7), d=y0 + e)
def own(share, y, col, thick=0.3, a=255):                         # a thing of the owner's picture at its place
    x0, x1, z0, z1 = where(*share, y); poly([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], col, a); return x0, x1, z0, z1
C = dict(dark=(38, 36, 38), stone=(74, 72, 66), plaster=(168, 142, 112), rust=(150, 82, 64), green=(38, 74, 56), warm=(222, 158, 78), red=(176, 52, 48), deck=(66, 62, 64), rim=(214, 196, 168),
         tower=(74, 74, 104), towerb=(92, 88, 126), far=(116, 104, 148), wood=(110, 78, 54), floor=(120, 108, 104), glow=(110, 214, 150), cream=(214, 196, 160))
def edge(x): # front edge of the railway: level with her plane from x 26.5 on, then a bend of radius 18 to 33 degrees, then straight into the picture
    if x >= 26.5: return -1.5
    if x >= 16.7: return -1.5 + 18 - math.sqrt(324 - (26.5 - x) ** 2)
    return 1.4 + (16.7 - x) * 0.65
def scene():
    # far city
    import random; r = random.Random(4)
    for i in range(46):
        x = -70 + i * 6.2 + r.uniform(-2, 2); w = r.uniform(5, 9); h = r.uniform(22, 58)
        box(x, x + w, 90 + r.uniform(0, 30), 122, -30, h, C['far'] if i % 3 else (104, 94, 140))
    for sh, y, c in (((0.4, 0.56, 0.38, 0.8), 66, C['tower']), ((0.56, 0.64, 0.39, 0.46), 67, C['tower']), ((0.635, 0.76, 0.28, 0.6), 62, C['tower']), ((0.76, 0.87, 0.3, 0.6), 62, C['towerb']), ((0.27, 0.375, 0.28, 0.6), 60, C['towerb'])):
        x0, x1, z0, z1 = where(*sh, y); box(x0, x1, y, y + 8, -12, 12.0 if y > 65 else z1, c)
    own((0.48, 0.545, 0.455, 0.865), 65.9, (150, 100, 160)); own((0.604, 0.63, 0.6, 0.75), 60, (196, 130, 180))
    x0, x1, z0, z1 = where(0.42, 0.63, 0.75, 0.80, 30); box(-60, 150, 30, 33, z0, z1, (70, 70, 100))
    for x in range(-52, 150, 9): box(x, x + 1.6, 30.4, 32.6, -8, z0, (64, 64, 94))
    x0, x1, z0, z1 = where(0.183, 0.289, 0.105, 0.317, 30); n = 28; cx, cz, q = (x0 + x1) / 2, (z0 + z1) / 2, (z1 - z0) / 2
    for i in range(n):
        a, b = math.tau * i / n, math.tau * (i + 0.8) / n; poly([(cx + q * k * math.cos(t), 30, cz + q * k * math.sin(t)) for k, t in ((1, a), (1, b), (.88, b), (.88, a))], (250, 206, 130))
    # houses of the first picture (y 2 to 10)
    box(-6, 3.9, 2.4, 10, -0.0, 4.5, C['plaster']); own((0.01, 0.195, 0.545, 0.865), 2.3, C['warm']); own((0.018, 0.193, 0.76, 0.865), 2, C['wood']); own((0.045, 0.195, 0.57, 0.65), 1.8, C['red'])
    for s in ((0.012, 0.045, 0.555, 0.665), (0.163, 0.197, 0.555, 0.665)): own(s, 1.6, (240, 90, 50))
    box(-6, 3.7, 1.0, 4, 4.0, 4.5, C['rust']); box(-6, 4.2, 3.9, 10, 4.5, 6.1, C['plaster']); box(-6, 4.4, 3.4, 10, 6.0, 6.3, C['rust']); box(-6, 0, 6, 10, 6.3, 7.6, C['dark'])
    box(3.9, 9.3, 2.6, 10, 0, 4.2, C['plaster']); own((0.2, 0.383, 0.575, 0.865), 2.5, C['green']); box(4.2, 9.5, 1.5, 5, 4.0, 4.3, C['rust']); box(5.2, 9.3, 3, 10, 4.3, 4.9, C['stone']); own((0.22, 0.268, 0.397, 0.462), 3, (170, 166, 156))
    box(15.9, 27, 2.6, 10, 0, 4.9, C['plaster']); own((0.725, 0.95, 0.565, 0.865), 2.5, (92, 74, 54)); own((0.752, 0.842, 0.6, 0.775), 2.45, C['warm']); own((0.742, 0.947, 0.462, 0.555), 2.3, C['cream'])
    box(24.4, 25.8, 2.5, 2.7, 0, 3.2, C['green']); box(15.6, 27, 1.5, 9, 4.8, 5.3, C['rust']); box(22.8, 27, 5, 10, 5.3, 7.5, C['plaster']); box(19.9, 22.8, 4, 8, 5.3, 6.1, C['stone'])
    # the dam: street, lane, yard
    st = [(-9, 0), (23, 0), (26, -1), (43, -1), (46, 0), (57, 0)]
    for (a, za), (b, zb) in zip(st, st[1:]):
        poly([(a, -1.5, za), (b, -1.5, zb), (b, 10, zb), (a, 10, za)], C['floor'], d=9); poly([(a, -1.5, -12), (b, -1.5, -12), (b, -1.5, zb), (a, -1.5, za)], C['stone'], d=-1.5); poly([(a, -1.51, za - .1), (b, -1.51, zb - .1), (b, -1.51, zb), (a, -1.51, za)], C['rim'], d=-1.6)
    # covered lane
    box(27, 49, 7, 7.2, -1, 6, (120, 98, 78))
    for x in (30, 38.5, 45): poly([(x, 6.9, 0), (x + 3.4, 6.9, 0), (x + 3.4, 6.9, 3.4), (x, 6.9, 3.4)], C['green'] if x != 38.5 else C['warm'])
    box(33, 37, 1.6, 3.6, -1, 2, C['wood']); [box(x, x + .7, 1.2, 1.9, 2.6 + (x % 2) * .5, 3.7 + (x % 2) * .5, (240, 96, 56)) for x in (32, 33.2, 35, 36.6, 38, 41)]
    box(26, 33, -1.5, 4.9, 6, 7, C['rust']); box(33, 49, -1.5, 8.5, 6, 7, C['rust']); box(26, 27, -1.5, 4.9, 5, 6, C['plaster']); poly([(26, -1.52, 6.88), (49, -1.52, 6.88), (49, -1.52, 7), (26, -1.52, 7)], C['rim'], d=-1.6)
    for a, b, za, zb in ((31, 37, 10, 7),): poly([(a, -1.5, 7), (b, -1.5, 7), (b, -1.5, zb), (a, -1.5, za)], C['rust'], d=-1.5); poly([(a, -1.5, za), (b, -1.5, zb), (b, 4, zb), (a, 4, za)], (170, 96, 74), d=3.9)
    box(27, 31, -1.5, 4, 7, 10, C['plaster']); box(27, 29, -1.4, 3, 10, 12, C['rust']); box(26, 27, -1.5, 4, 7, 14, C['plaster'])
    box(40, 44, 0.6, 3, 7, 9, C['wood'])
    # viaduct
    xs = [60, 31] ; ug = 13.8
    box(31, 60, -1.5, 2.1, ug, 15, C['deck'], under=(30, 28, 32))
    q = [31 - 1.0 * i for i in range(0, 92)]
    for b, a in zip(q, q[1:]):
        fa, fb = edge(a), edge(b); hole = a >= 27 and b <= 31; f = 1.0
        if hole: fa = fb = 1.0
        ba = max(edge(a), -1.5) + 3.6; bb = max(edge(b), -1.5) + 3.6
        ba += .7 * min(1, max(0, (26 - a) / 9)); bb += .7 * min(1, max(0, (26 - b) / 9))
        poly([(a, fa, ug), (b, fb, ug), (b, fb, 15), (a, fa, 15)], C['deck']); poly([(a, fa, ug), (b, fb, ug), (b, bb, ug), (a, ba, ug)], (30, 28, 32), d=(fa + bb) / 2 + .2); poly([(a, fa, 15), (b, fb, 15), (b, bb, 15), (a, ba, 15)], (96, 90, 92), d=(fa + bb) / 2 + .1)
        if int(a) % 5 == 0: poly([(a, (fa + ba) / 2 - .1, ug - .02), (b, (fb + bb) / 2 - .1, ug - .02), (b, (fb + bb) / 2 + .15, ug - .02), (a, (fa + ba) / 2 + .15, ug - .02)], (250, 196, 96), d=fa)
        if a < 20: poly([(a, fa, 15), (b, fb, 15), (b, fb, 15.9), (a, fa, 15.9)], (52, 48, 52))
        if not hole and a >= 20: poly([(a, fa - .01, 14.88), (b, fb - .01, 14.88), (b, fb - .01, 15), (a, fa - .01, 15)], C['rim'], d=fa - .1)
    for x in range(33, 60, 5): poly([(x, 0, ug - .02), (x + 1.2, 0, ug - .02), (x + 1.2, .3, ug - .02), (x, .3, ug - .02)], (250, 196, 96), d=-1.3)
    poly([(31, -1.52, 14.88), (60, -1.52, 14.88), (60, -1.52, 15), (31, -1.52, 15)], C['rim'], d=-1.6)
    box(-12.0, -9.3, 24.5, 27, -1, ug, C['dark']); box(-13.2, -8.4, 23, 28.4, 12.6, ug, C['dark'])
    for x in (31.4,): box(x, x + 1.4, 4.2, 5.4, -1, 13, (52, 50, 54)); box(x - .2, x + 1.6, -.6, 5.4, 13, ug, (44, 42, 46))
    box(40, 48, -1.3, 1.4, 15.35, 16, (92, 70, 58)); [box(x, x + .8, -1.3, -1.1, 15, 15.7, C['dark']) for x in (41, 42.4, 45, 46.4)]; box(43, 46, -.6, 1.2, 16, 18, C['wood'])
    # cat and projector
    box(21.8, 24.8, 1.8, 3.2, 15, 15.9, (44, 44, 48)); box(25.0, 26.4, 1.6, 3.0, 15, 17.4, (54, 58, 60))
    poly([(22.3, 1.9, 15.95), (24.3, 1.9, 15.95), (24.3, 1.9, 16.71), (22.3, 1.9, 16.71)], 'cat', d=1.9)
    x0, x1, z0, z1 = TX
    lens = (23.3, 2.5, 16.5); far = [(x0 + (x1 - x0) * s, TIGER - 2, z0 + (z1 - z0) * t) for s, t in ((0, 0), (0, .55), (.22, 1), (.7, .95), (1, .7), (1, .45), (.8, 0))]
    for i in range(6):
        t = (i + 1) / 6; poly([lens] + [tuple(lens[k] + (p[k] - lens[k]) * t for k in range(3)) for p in far], C['glow'], 22, d=3.5 + i)
    poly([(x0, TIGER, z0), (x1, TIGER, z0), (x1, TIGER, z1), (x0, TIGER, z1)], 'tiger')
    box(20, 21, -.2, 1.6, 15, 16, C['wood'])
    # freight, pier, canal
    box(50, 53, -1.4, 1.2, 0, 2, C['wood']); box(53, 57, -1.4, 1.4, 0, 4, (124, 92, 62))
    box(57, 60, -1.5, 2.4, -12, ug, C['stone']); poly([(57, -.9, 4), (57, 2.6, 4), (57, 2.6, 8), (57, -.9, 8)], C['dark'], d=-1.45)
    box(49, 55, 8, 10, -6, 5.5, C['plaster'])
    poly([(60, -1.5, -5), (73, -1.5, -5), (73, 3, -5), (60, 3, -5)], (84, 92, 110), 90, d=2.9)
    for a, b, za, zb in ((73, 79, -5, -3), (79, 98, -3, -3)):
        poly([(a, -1.5, za), (b, -1.5, zb), (b, 4.5, zb), (a, 4.5, za)], C['floor'], d=4.4); poly([(a, -1.5, -12), (b, -1.5, -12), (b, -1.5, zb), (a, -1.5, za)], C['stone'], d=-1.5); poly([(a, -1.52, za - .12), (b, -1.52, zb - .12), (b, -1.52, zb), (a, -1.52, za)], C['rim'], d=-1.6)
    box(86, 99, -1.5, 9, 2, 26, (84, 56, 52)); box(86, 99, 4.5, 9, -3, 2, C['warm'])
    for x in (78.6, 82.1): box(x, x + .3, 1.6, 2.2, -3, 25, C['rust']); box(x, x + .3, 4, 4.4, -3, 25, C['dark'])
    box(67, 79, -1.4, 2, 19, 20, C['deck']); box(79.1, 81.9, -1.4, 2, -3.2, -3, (200, 170, 70)); poly([(67.6, 1, 11.4), (69.2, 1, 11.4), (69.2, 1, 18.4), (67.6, 1, 18.4)], (226, 70, 60)); box(68.3, 68.5, 1.1, 1.3, 18.4, 19, C['dark'])
def tex():
    b = OWN.crop((int(.43 * OW), int(.05 * OH), int(.95 * OW), int(.40 * OH))); m = Image.new('L', b.size); p = b.load(); q = m.load()
    for i in range(b.size[0]):
        for j in range(b.size[1]):
            r, g, bl = p[i, j]; v = g - (r + bl) / 2; q[i, j] = max(0, min(235, int((v - 14) * 7)))
    return b, m
TB, TM = tex()
def view(cx, cz, mark=None):
    def P(p, wl=None):
        x, y, z = p; z = 2 * wl - z if wl is not None else z; k = 16 / (16 + max(y, -11)); return ((x - cx) * k * SC + PXW / 2, PXH / 2 - (z - cz) * k * SC)
    im = Image.new('RGB', (PXW, PXH)); d = ImageDraw.Draw(im)
    for j in range(PXH): t = j / PXH; d.line([(0, j), (PXW, j)], fill=(int(116 + 60 * t), int(92 + 46 * t), int(150 + 20 * t)))
    def paint(im, wl):
        for dep, pts, col, a in sorted(prims, key=lambda q: -q[0]):
            q = [P(p, wl) for p in pts]
            if col in ('tiger', 'cat'):
                w, h = int(abs(q[1][0] - q[0][0])), int(abs(q[2][1] - q[1][1]))
                if w < 2 or h < 2: continue
                t, m = TB.resize((w, h)), TM.resize((w, h))
                if col == 'cat': t = Image.new('RGB', (w, h), (214, 132, 70)); 
                if wl is not None: t, m = t.transpose(Image.FLIP_TOP_BOTTOM), m.transpose(Image.FLIP_TOP_BOTTOM)
                im.paste(t, (int(min(q[0][0], q[1][0])), int(min(q[0][1], q[2][1]))), m); continue
            if max(p[0] for p in q) < 0 or min(p[0] for p in q) > PXW or max(p[1] for p in q) < 0 or min(p[1] for p in q) > PXH: continue
            if a == 255: ImageDraw.Draw(im).polygon(q, fill=col, outline=(20, 18, 24) if dep < 12 else None)
            else: o = Image.new('L', im.size, 0); ImageDraw.Draw(o).polygon(q, fill=a); im.paste(Image.new('RGB', im.size, col), (0, 0), o)
    mir = im.copy(); paint(mir, WATER); mir = Image.blend(mir, Image.new('RGB', mir.size, (70, 66, 110)), 0.35)
    mk = Image.new('L', im.size, 0); ImageDraw.Draw(mk).polygon([P(p) for p in ((-90, -10.9, WATER), (210, -10.9, WATER), (210, 75, WATER), (-90, 75, WATER))], fill=255); im.paste(mir, (0, 0), mk)
    paint(im, None)
    if mark: x, z = mark; a, b = P((x - .34, 0, z)), P((x + .34, 0, z + 2.2)); ImageDraw.Draw(im).rectangle([a[0], b[1], b[0], a[1]], fill=(244, 240, 230), outline=(176, 40, 40), width=4)
    return im
if __name__ == '__main__':
    scene(); spots = [tuple(map(float, s.split(','))) for s in sys.argv[2].split(';')]; ims = []
    for i, (x, z) in enumerate(spots): ims.append(view(min(max(x, 11.55), W - 11.55), z + 2.86, (x, z)))
    n = 2 if len(ims) > 1 else 1; rows = -(-len(ims) // n); k = 1 if n == 1 else 0.78; w, h = int(PXW * k), int(PXH * k)
    sh = Image.new('RGB', (n * w + (n - 1) * 8, rows * h + (rows - 1) * 8), 'white'); f = ImageFont.load_default(26)
    for i, im in enumerate(ims):
        t = im.resize((w, h), Image.LANCZOS); ImageDraw.Draw(t).text((8, h - 34), f'{i + 1}: x {spots[i][0]:g}, height {spots[i][1]:g}', fill='white', font=f, stroke_width=2, stroke_fill='black'); sh.paste(t, ((i % n) * (w + 8), (i // n) * (h + 8)))
    sh.save(sys.argv[1]); print(sys.argv[1], sh.size)
