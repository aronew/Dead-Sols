"""Block-out pictures: what the camera of the game sees of the plan at a spot. Flat shapes only, to check where things stand and what hides what. Not the art.
python3 view.py OUT.png "x,height;x,height;…"  (picture middle = x, kept inside the room as in the game)"""
import sys, math
from PIL import Image, ImageDraw, ImageFilter
import json
K = 50; WIDE, HIGH = 23.1, 13.0
SKY, PALE, WHITE, SHADE, DARK, GLASS, CYAN, AMBER = '#c4c4e2', '#d3d0e2', '#ebe6ec', '#a9acc6', '#2c3444', '#33566a', '#7df3ea', '#f0b45a'
room = json.load(open('game/rooms/towersa_01.json')); G = room['ground']
def share(xs, ys, y):            # a point of the owner's picture, at depth y: x, z in the room
    k = (16 + y) / 16; return 11.55 + (xs - .5) * WIDE * k, 2.86 + (.5 - ys * .8276) * HIGH * k
class View:
    def __init__(s, x, h):
        s.cx = min(max(x, WIDE / 2), 90 - WIDE / 2); s.cz = h + 2.86
        s.im = Image.new('RGB', (int(WIDE * K), int(HIGH * K)), SKY); s.d = ImageDraw.Draw(s.im, 'RGBA')
    def p(s, x, y, z):
        k = 16 / (16 + y); return ((x - s.cx) * k + WIDE / 2) * K, (HIGH / 2 - (z - s.cz) * k) * K
    def poly(s, pts, y, c, line='#22283a', w=1):
        q = [s.p(x, y, z) for x, z in pts]; s.d.polygon(q, fill=c)
        if line: s.d.line(q + [q[0]], fill=line, width=w)
    def poly3(s, pts, c, line='#22283a', w=1):
        q = [s.p(*a) for a in pts]; s.d.polygon(q, fill=c)
        if line: s.d.line(q + [q[0]], fill=line, width=w)
    def line3(s, pts, c, w=2): s.d.line([s.p(*a) for a in pts], fill=c, width=w)
    def box(s, x0, x1, z0, z1, y0, y1, front, top=None, side=None, under=None):
        if s.cz > z1: s.poly3([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], top or WHITE)
        if s.cz < z0: s.poly3([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], under or DARK)
        if s.cx < x0: s.poly3([(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)], side or SHADE)
        if s.cx > x1: s.poly3([(x1, y0, z0), (x1, y0, z1), (x1, y1, z1), (x1, y1, z0)], side or SHADE)
        s.poly([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], y0, front)
    def ring(s, cx, cy, z, r, y0=-99, n=90):
        return [(cx + r * math.cos(a * 2 * math.pi / n), max(y0, cy + r * math.sin(a * 2 * math.pi / n)), z) for a in range(n)]
    def her(s, x, h):
        q = [s.p(x - .3, 0, h), s.p(x + .3, 0, h), s.p(x + .35, 0, h + 1.5), s.p(x + .2, 0, h + 2.2), s.p(x - .2, 0, h + 2.2), s.p(x - .35, 0, h + 1.5)]
        s.d.polygon(q, fill='#c03a34'); s.d.line(q + [q[0]], fill='black', width=2)
exec(open('things.py').read())
if __name__ == '__main__':
    shots = [tuple(map(float, q.split(','))) for q in sys.argv[2].split(';')]; ims = []
    flip = len(sys.argv) > 3            # 3rd argument: the turned room; spots stay as drawn, the picture is mirrored
    for x, h, *m in shots:
        if flip and not m: m = [-1.9]
        v = View(x + (m[0] if m else 1.9), h + (m[1] if len(m) > 1 else 0)); draw(v, x, h); v.her(x, h)
        if flip: v.im = v.im.transpose(Image.FLIP_LEFT_RIGHT)
        ImageDraw.Draw(v.im).text((8, 8), f'x {x:g}, height {h:g}', fill='black'); ims.append(v.im)
    if len(ims) == 1: ims[0].save(sys.argv[1])
    else:
        c = 2 if len(ims) < 5 else 3; w, hh = ims[0].size; f = .62 if c == 3 else .8; w, hh = int(w * f), int(hh * f); r = math.ceil(len(ims) / c)
        sheet = Image.new('RGB', (c * (w + 6), r * (hh + 6)), 'white')
        for i, m in enumerate(ims): sheet.paste(m.resize((w, hh)), ((i % c) * (w + 6), i // c * (hh + 6)))
        sheet.save(sys.argv[1])
