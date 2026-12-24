# seen.py FOLDER : the pictures taken on the way, on one sheet
import glob, sys
from PIL import Image, ImageDraw
o = sys.argv[1]; f = sorted(glob.glob(o + '/[0-9][0-9].png'))
if f:
    f = f[::max(1, (len(f) + 8) // 9)]; c, w, h = 3, 640, 360
    s = Image.new('RGB', (c * w, ((len(f) + c - 1) // c) * h)); d = ImageDraw.Draw(s)
    for i, p in enumerate(f):
        s.paste(Image.open(p).convert('RGB').resize((w, h), Image.LANCZOS), (i % c * w, i // c * h))
        d.rectangle((i % c * w, i // c * h, i % c * w + 26, i // c * h + 24), fill='black'); d.text((i % c * w + 8, i // c * h + 6), str(i + 1), fill='white')
    s.save(o + '/on_the_way.png')
