"""beside.py OWNER.png OURS.png OUT.png : two pictures side by side, what remains of both from far away, and where their colours differ.
Third row: how far apart the colours are, tile by tile (0 the same, 10 one notices it, 25 another colour)."""
import sys
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

own, our, out = sys.argv[1:4]
W, H, NX, NY = 960, 540, 32, 18
a, b = (Image.open(f).convert('RGB').resize((W, H), Image.LANCZOS) for f in (own, our))
lab = lambda im: cv2.cvtColor((np.asarray(im).astype(np.float32) / 255), cv2.COLOR_RGB2Lab)
tiles = lambda im: cv2.resize(lab(im), (NX, NY), interpolation=cv2.INTER_AREA)
back = lambda t: Image.fromarray((np.clip(cv2.cvtColor(t, cv2.COLOR_Lab2RGB), 0, 1) * 255 + .5).astype(np.uint8)).resize((W, H), Image.NEAREST)
ta, tb = tiles(a), tiles(b); d = tb - ta; e = np.sqrt((d ** 2).sum(2))
sheet = Image.new('RGB', (W * 2, H * 3), '#808080')
for i, (x, y) in enumerate(((a, b), (back(ta), back(tb)))): sheet.paste(x, (0, i * H)); sheet.paste(y, (W, i * H))
f = ImageFont.truetype('/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf', 13); m = Image.new('RGB', (W * 2, H), '#101010'); g = ImageDraw.Draw(m)
for j in range(NY):
    for i in range(NX):
        for k, (v, far, words) in enumerate(((e[j, i], 40, f'{e[j, i]:.0f}'), (d[j, i, 0], 40, f'{d[j, i, 0]:+.0f}'))):
            s = min(1, abs(v) / far); c = (int(40 + 200 * s), int(40 + 60 * (1 - s)), 50) if k == 0 or v < 0 else (60, int(60 + 60 * s), int(60 + 190 * s))
            x, y = i * 30 + k * W, j * 30; g.rectangle((x, y, x + 29, y + 29), fill=c); g.text((x + 3, y + 8), words, fill='#ffffff', font=f)
g.text((6, H - 16), 'left: how far apart the colours are   right: how much lighter (+, blue) or darker (-, red) ours is', fill='#ffffff', font=f); sheet.paste(m, (0, 2 * H)); sheet.save(out)
hexa = lambda t: '#%02x%02x%02x' % tuple(int(v) for v in np.asarray(back(t[None, None].astype(np.float32)).resize((1, 1)))[0, 0])
print(f'colours apart: {e.mean():.1f} in the middle, {np.percentile(e, 90):.1f} for the worst tenth; ours is {d[..., 0].mean():+.1f} lighter')
for k in np.argsort(-e.ravel())[:10]:
    j, i = divmod(int(k), NX); print(f'  x {(i + .5) / NX:.2f} y {(j + .5) / NY:.2f}: owner {hexa(ta[j, i])}, ours {hexa(tb[j, i])}')
