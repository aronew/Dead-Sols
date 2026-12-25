"""Rough block pictures with the game's camera: where things stand and what hides what, not how they look. Shadows, lines and people are missing.
python3 view.py OUT.png "x,height;x,height,dir;…"  [turned]   x and heights as drawn. dir -1: she runs to the left"""
import sys, math, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sketch'))
from PIL import Image, ImageDraw
from where76 import px
K, WIDE, HIGH = 50, 23.1, 13.0
SKY, PALE, WHITE, SHADE, DARK, GLASS, CYAN, AMBER, UNDER, SLAB, INK = '#c6c6e1', '#d6d2e3', '#ece5e6', '#a6abc4', '#2c3444', '#33566a', '#7df3ea', '#f4bd62', '#565b74', '#d9cfcc', '#22283a'
class View:
    def __init__(s, x, h, d=1):
        s.cx = max(x + 1.6 * d, WIDE / 2); s.cz = h + 3.38
        s.im = Image.new('RGB', (int(WIDE * K), int(HIGH * K)), SKY); s.d = ImageDraw.Draw(s.im, 'RGBA')
    def p(s, x, y, z): k = 16 / (16 + y); return ((x - s.cx) * k + WIDE / 2) * K, (HIGH / 2 - (z - s.cz) * k) * K
    def poly3(s, pts, c, line=INK, w=1):
        q = [s.p(*a) for a in pts]; s.d.polygon(q, fill=c)
        if line: s.d.line(q + [q[0]], fill=line, width=w)
    def poly(s, pts, y, c, line=INK, w=1): s.poly3([(x, y, z) for x, z in pts], c, line, w)
    def line3(s, pts, c, w=2): s.d.line([s.p(*a) for a in pts], fill=c, width=w)
    def box(s, x0, x1, z0, z1, y0, y1, front, top=WHITE, side=SHADE, under=UNDER):
        if s.cz > z1: s.poly3([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], top)
        if s.cz < z0: s.poly3([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], under)
        if s.cx < x0: s.poly3([(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)], side)
        if s.cx > x1: s.poly3([(x1, y0, z0), (x1, y0, z1), (x1, y1, z1), (x1, y1, z0)], side)
        s.poly([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], y0, front)
    def ring(s, cx, cy, z, r, y0=-99, n=120, ry=None): return [(cx + r * math.cos(a * 2 * math.pi / n), max(y0, cy + (ry or r) * math.sin(a * 2 * math.pi / n)), z) for a in range(n)]
    def her(s, x, h):
        q = [s.p(x - .3, 0, h), s.p(x + .3, 0, h), s.p(x + .35, 0, h + 1.5), s.p(x + .2, 0, h + 2.2), s.p(x - .2, 0, h + 2.2), s.p(x - .35, 0, h + 1.5)]
        s.d.polygon(q, fill='#c03a34'); s.d.line(q + [q[0]], fill='black', width=2)
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'things.py')).read())
if __name__ == '__main__':
    turned = len(sys.argv) > 3; ims = []
    for q in sys.argv[2].split(';'):
        x, h, *m = map(float, q.split(',')); d = m[0] if m else (-1 if turned else 1)
        v = View(x, h, d); draw(v, x, h, turned); v.her(x, h)
        if turned: v.im = v.im.transpose(Image.FLIP_LEFT_RIGHT)
        ImageDraw.Draw(v.im).text((8, 8), f'x {x:g}, height {h:g}', fill='black'); ims.append(v.im)
    if len(ims) == 1: ims[0].save(sys.argv[1])
    else:
        c = 2 if len(ims) < 5 else 3; f = .8 if c == 2 else .58; w, hh = int(ims[0].width * f), int(ims[0].height * f); r = math.ceil(len(ims) / c)
        sheet = Image.new('RGB', (c * (w + 6), r * (hh + 6)), 'white')
        for i, m in enumerate(ims): sheet.paste(m.resize((w, hh)), ((i % c) * (w + 6), i // c * (hh + 6)))
        sheet.save(sys.argv[1])
