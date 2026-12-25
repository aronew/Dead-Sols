"""Rough views of the plan, only boxes: what the camera sees at a spot. python3 views.py OUT.png "x,height;x,height;..."  (height of her feet)
Camera: 16 before her, 2.86 over her feet, 23.1 x 13 cells, kept inside the room. Numbers of the plan stand here and nowhere else."""
import json, math, os, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'bin'))
HERE = os.path.dirname(os.path.abspath(__file__)); OWN = Image.open(HERE + '/../../loc/oldtown.png').convert('RGB'); OW, OH = OWN.size
from opening import THINGS, TIGER, place
W = 91; WATER = -4.8; PXH = 720; SC = PXH / 13; PXW = round(23.1 * SC)
TX = (TIGER['x'] - TIGER['wide'] / 2, TIGER['x'] + TIGER['wide'] / 2, TIGER['z'], TIGER['z'] + TIGER['high'])
prims = []                                                        # (depth, points, colour, alpha)
def poly(pts, col, a=255, d=None): prims.append((sum(p[1] for p in pts) / len(pts) if d is None else d, pts, col, a))
def box(x0, x1, y0, y1, z0, z1, col, top=None, side=None, under=None):
    dk = lambda c, f: tuple(int(v * f) for v in c)
    poly([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], col, d=y0)
    e = 0.01
    poly([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], top or dk(col, 1.25), d=y0 + e)
    poly([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], under or dk(col, 0.45), d=y0 + e)
    for x in (x0, x1): poly([(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)], side or dk(col, 0.7), d=y0 + e)
C = dict(dark=(38, 36, 38), stone=(74, 72, 66), plaster=(168, 142, 112), rust=(150, 82, 64), green=(38, 74, 56), warm=(222, 158, 78), red=(176, 52, 48), deck=(66, 62, 64), rim=(214, 196, 168),
         tower=(74, 74, 104), towerb=(92, 88, 126), far=(116, 104, 148), wood=(110, 78, 54), floor=(120, 108, 104), glow=(110, 214, 150), cream=(214, 196, 160), pot=(196, 170, 120), cook=(230, 210, 180), wood2=(140, 96, 60), lantern=(240, 90, 50), tube=(255, 226, 150), greend=(34, 56, 48), ac=(176, 172, 160), pipe=(84, 66, 60), hand=(250, 240, 220), bridge=(70, 70, 104), violet=(150, 100, 160), android=(130, 200, 170), towerg=(84, 130, 116), pink=(200, 134, 184), ring=(250, 206, 130), deckd=(50, 48, 54))
def edge(x): return 1.4 + (16.7 - x) * 0.65              # front edge of the far piece of the railway (x up to 13), as in the owner's picture
def scene():
    import random; r = random.Random(4)
    for i in range(46):
        x = -70 + i * 6.2 + r.uniform(-2, 2); w = r.uniform(5, 9); h = r.uniform(22, 58)
        box(x, x + w, 90 + r.uniform(0, 30), 122, -30, h, C['far'] if i % 3 else (104, 94, 140))
    for x, w, h, y in ((52, 9, 14, 71), (63, 8, 20, 74), (76, 10, 13, 72), (90, 9, 22, 74), (103, 9, 15, 71)): box(x, x + w, y, y + 6, -14, h, C['tower'])
    # the first picture: every thing of the table
    for n, s, y, c, _ in THINGS:
        x0, x1, z0, z1 = place(n, s, y)
        if c == 'bridge': box(-60, 150, y, y + 3, z0, z1, C[c]); [box(x, x + 1.6, y + .4, y + 2.6, -8, z0, (64, 64, 94)) for x in range(-52, 150, 9)]; continue
        if c == 'ring':
            n = 28; cx, cz, q = (x0 + x1) / 2, (z0 + z1) / 2, (z1 - z0) / 2
            for i in range(n): a, b = math.tau * i / n, math.tau * (i + 0.8) / n; poly([(cx + q * k * math.cos(t), 30, cz + q * k * math.sin(t)) for k, t in ((1, a), (1, b), (.88, b), (.88, a))], C[c])
            continue
        if y >= 60 and c.startswith('tower'): box(x0, x1, y, y + 6, z0 if 'bridge' in n else -14, z1, C[c]); continue
        if 'pillar' in n or 'its head' in n: box(x0, x1, y, y + 3, z0, z1, C[c]); continue
        d = {'awning of the stand': (1, 2.6), 'roof over the shutter': (1.5, 5), 'parapet over it': (3, 5), 'wall of the upper floor': (4, 9), 'upper tin roof': (3.5, 9), 'roof block': (6, 9), 'tin roof': (1.5, 9), 'attic box on the roof': (4, 8), 'upper storey': (5, 9), 'dark block on it': (7, 7.6)}.get(n)
        if d: box(x0, x1, d[0], d[1], z0, z1, C[c])
        elif 'Limb shop' in n: box(x0 - .9, 28, 2.6, 10, 0, z1, C[c])
        else: poly([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], C[c])
    box(-6, 4.0, 2.05, 2.4, 0, 4.0, C['plaster']); box(-6, 4.0, 4, 9, 0, 4.7, C['plaster']); box(3.9, 9.4, 2.55, 5, 0, 4.0, C['plaster'])
    # the dam: street, lane, yard. In the gap its back edge is at y 3, elsewhere the houses stand on it
    st = [(-9, 0), (25, 0), (28, -1), (44, -1), (47, 0), (57, 0)]
    for (a, za), (b, zb) in zip(st, st[1:]):
        bk = 3.2 if a < 0 else 10
        poly([(a, -1.5, za), (b, -1.5, zb), (b, bk, zb), (a, bk, za)], C['floor'], d=9 if bk > 5 else 5.05); poly([(a, -1.5, -12), (b, -1.5, -12), (b, -1.5, zb), (a, -1.5, za)], C['stone'], d=-1.5); poly([(a, -1.51, za - .1), (b, -1.51, zb - .1), (b, -1.51, zb), (a, -1.51, za)], C['rim'], d=-1.6)
    box(9.4, 15.9, 3.0, 3.2, 0, .12, C['stone'])
    # covered lane, its roof, attic, chimney, loft
    box(28, 46, 7, 7.2, -1, 6, (120, 98, 78))
    for x, w in ((30.5, 3.2), (39.2, 3.2), (43.2, 2.4)): poly([(x, 6.9, -1), (x + w, 6.9, -1), (x + w, 6.9, 2.6), (x, 6.9, 2.6)], C['green'] if x != 39.2 else C['warm'])
    box(34, 38, 1.6, 3.6, -1, 2, C['wood']); [box(x, x + .7, 1.2, 1.9, 2.7 + (i % 3) * .4, 3.7 + (i % 3) * .4, (240, 96, 56) if i != 3 else (110, 200, 130)) for i, x in enumerate((32.6, 33.8, 35, 36.4, 37.5, 38.7, 40.4, 42.6))]
    box(29, 46, -1.5, 8.5, 6, 7, C['rust']); box(27, 29, -1.5, 2, 6, 7, C['rust']); poly([(27, -1.52, 6.88), (46, -1.52, 6.88), (46, -1.52, 7), (27, -1.52, 7)], C['rim'], d=-1.6)
    for x in (29.6, 38, 45.6): box(x, x + .22, -1.3, -1.1, -1, 6, C['dark'])
    poly([(31, -1.5, 7), (37, -1.5, 7), (31, -1.5, 10)], C['rust'], d=-1.5); poly([(31, -1.5, 10), (37, -1.5, 7), (37, 2, 7), (31, 2, 10)], (170, 96, 74), d=1.9)
    box(27, 31, -1.5, 2, 7, 10, C['plaster']); box(27, 29, -1.4, 1.8, 10, 12, C['rust']); box(26, 27, -1.5, 1.6, 5, 13.8, C['plaster']); box(39, 43, 0.6, 3, 7, 9, C['wood'])
    # island, far piece, long piece of the track
    for a, b, y0, y1 in ((21, 27, -1.5, 2.6), (31, 59, -1.5, 1.6)):
        box(a, b, y0, y1, 13.8, 15, C['deck'], under=(30, 28, 32), top=(96, 90, 92)); poly([(a, -1.52, 14.88), (b, -1.52, 14.88), (b, -1.52, 15), (a, -1.52, 15)], C['rim'], d=-1.6)
    for y in (-.3, 1.0): [poly([(a, y, 15.12), (b, y, 15.12), (b, y, 15.02), (a, y, 15.02)], (150, 110, 90), d=y) for a, b in ((22, 27.8), (30.2, 59.8))]
    poly([(26, -.4, 10.6), (26, -.4, 11.6), (22.6, -.4, 13.8), (21.6, -.4, 13.8)], C['pipe'], d=-.4)
    q = [13 - 1.0 * i for i in range(0, 60)]
    for b, a in zip(q, q[1:]):
        fa, fb, w = edge(a), edge(b), 4.3
        poly([(a, fa, 13.8), (b, fb, 13.8), (b, fb, 15), (a, fa, 15)], C['deck']); poly([(a, fa, 15), (b, fb, 15), (b, fb, 15.9), (a, fa, 15.9)], (52, 48, 52)); poly([(a, fa, 13.8), (b, fb, 13.8), (b, fb + w, 13.8), (a, fa + w, 13.8)], (30, 28, 32), d=(fa + fb) / 2 + w / 2)
        poly([(a, fa, 15), (b, fb, 15), (b, fb + w, 15), (a, fa + w, 15)], (96, 90, 92), d=(fa + fb) / 2 + w / 2 - .1)
        if int(a) % 5 == 0: poly([(a, fa + 1.9, 13.78), (b, fb + 1.9, 13.78), (b, fb + 2.2, 13.78), (a, fa + 2.2, 13.78)], (250, 196, 96), d=fa); poly([(a + .2, fa - .02, 15.2), (b - .2, fb - .02, 15.2), (b - .2, fb - .02, 15.45), (a + .2, fa - .02, 15.45)], (250, 196, 96), d=fa - .1)
    poly([(13, edge(13), 13.8), (13, edge(13) + 4.3, 13.8), (13, edge(13) + 4.3, 15), (13, edge(13), 15)], (44, 40, 44), d=edge(13))
    box(31.4, 32.8, 4.2, 5.4, -1, 13, (52, 50, 54)); box(31.2, 33, -.6, 5.4, 13, 13.8, (44, 42, 46))
    box(39, 47, -1.3, 1.4, 15.35, 16, (92, 70, 58)); [box(x, x + .8, -1.3, -1.1, 15, 15.7, C['dark']) for x in (40, 41.4, 44, 45.4)]; box(42, 45, .5, 1.3, 16, 18, C['wood'])
    # buffer stop, cat, plate, projector
    box(21, 22, -.8, 1.2, 15, 17, C['wood']); box(22.4, 25.2, 1.5, 2.6, 15, 15.7, (44, 44, 48)); poly([(22.5, 1.5, 15.72), (25.1, 1.5, 15.72), (25.1, 2.6, 15.72), (22.5, 2.6, 15.72)], C['glow'], d=1.4); box(25.5, 26.7, 1.4, 2.6, 15, 17.2, (54, 58, 60))
    poly([(22.8, 1.9, 15.75), (24.8, 1.9, 15.75), (24.8, 1.9, 16.5), (22.8, 1.9, 16.5)], 'cat', d=1.3)
    x0, x1, z0, z1 = TX; poly([(22.7, 2.2, 15.75), (24.9, 2.2, 15.75), (25.6, 2.2, 18.6), (22.0, 2.2, 18.6)], C['glow'], 40, d=2.2)
    poly([(24.5, -1.0, 15.6), (27, -1.0, 15.6), (33, -1.0, 9), (30.4, -1.0, 9)], C['glow'], 46, d=-1.2)
    poly([(x0, TIGER['y'], z0), (x1, TIGER['y'], z0), (x1, TIGER['y'], z1), (x0, TIGER['y'], z1)], 'tiger')
    # yard: freight, gangway, wall with arrow, steel leg with the gate
    box(49, 52, -1.4, 1.2, 0, 2, C['wood']); box(52, 55, -1.4, 1.4, 0, 4, (124, 92, 62)); box(47.5, 55, 8, 10, -6, 6.2, C['plaster'])
    poly([(46, -1.2, 7), (52, -1.2, 4), (52, .6, 4), (46, .6, 7)], (150, 116, 84), d=.3); poly([(46, -1.22, 6.8), (52, -1.22, 3.8), (52, -1.22, 4), (46, -1.22, 7)], C['rim'], d=-1.3)
    for p in (((53, 0.8), (53, 3.6), (50.2, 5.4), (50.2, 6.0), (48.8, 5.2), (50.2, 4.3), (50.2, 4.8), (52.4, 3.3), (52.4, .8)),): poly([(x, 7.9, z) for x, z in p], (190, 58, 48), d=7.9)
    box(55, 57, -1.5, 2.4, -12, 0, C['stone'])
    for y0, y1 in ((1.7, 2.3), (-1.5, -.9)):
        for x in (55, 56.5): box(x, x + .5, y0, y1, 0, 13.8, (86, 62, 58))
        for i in range(3): z = 4.2 * i + .8; [poly([(a, y0, z), (a + .25, y0, z), (b + .25, y0, z + 4.2), (b, y0, z + 4.2)], (86, 62, 58), d=y0 + .05) for a, b in ((55.3, 56.5), (56.5, 55.3))]
    poly([(55.02, -.9, 0), (55.02, 1.7, 0), (55.02, 1.7, 6), (55.02, -.9, 6)], C['dark'], d=-.5)
    # canal, sunken wagon, slipway, quay, warehouse, tower, arm
    poly([(57, -1.5, -5), (76, -1.5, -5), (76, 3, -5), (57, 3, -5)], (84, 92, 110), 90, d=2.9)
    poly([(59.5, 6, -6.5), (67.5, 6, -4.6), (66.9, 6, -1.6), (58.9, 6, -3.5)], (110, 74, 58), d=6); poly([(58.9, 6, -3.5), (66.9, 6, -1.6), (66.9, 8.4, -1.2), (58.9, 8.4, -3.1)], (150, 100, 76), d=7.4)
    for a, b, za, zb in ((76, 80, -5, -3), (80, 98, -3, -3)):
        poly([(a, -1.5, za), (b, -1.5, zb), (b, 4.5, zb), (a, 4.5, za)], C['floor'], d=4.4); poly([(a, -1.5, -12), (b, -1.5, -12), (b, -1.5, zb), (a, -1.5, za)], C['stone'], d=-1.5); poly([(a, -1.52, za - .12), (b, -1.52, zb - .12), (b, -1.52, zb), (a, -1.52, za)], C['rim'], d=-1.6)
    box(86, 99, -1.5, 9, 2, 26, (84, 56, 52)); box(86, 99, 4.5, 9, -3, 2, C['warm'])
    for x in (80.6, 84.1): box(x, x + .3, 1.6, 2.2, -3, 23, C['rust']); box(x, x + .3, 4, 4.4, -3, 23, C['dark'])
    box(71, 81, -1.4, 2, 17, 18, C['deck']); box(68, 71, -1.4, 1.6, 17.75, 18, C['wood']); box(81.1, 83.9, -1.4, 2, -3.2, -3, (200, 170, 70))
    poly([(72, 1, 9.6), (73.6, 1, 9.6), (73.6, 1, 16.4), (72, 1, 16.4)], (226, 70, 60)); box(72.7, 72.9, 1.1, 1.3, 16.4, 17, C['dark']); box(69.4, 69.55, .9, 1.05, -2.6, 17.7, (196, 60, 50)); box(69.1, 69.85, .8, 1.2, -3.2, -2.4, (196, 60, 50))
    if TURNED:   # the string of lanterns from the buffer stop down to the noodle stand
        for i in range(15): t = i / 14; x = 21 - 11.6 * t; z = 4.7 + 13 * (1 - t) ** 2; box(x - .28, x + .28, 1.2, 1.7, z - .7, z, (240, 90, 50))
        box(21.4, 21.55, .9, 1.05, 15, 18.2, C['dark'])
TURNED = os.environ.get('TURNED') == '1'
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
