# strip.py OUT FOLDER [COLUMNS] [WIDTH] : all pictures of a folder on one sheet, numbered
import sys, glob
from PIL import Image, ImageDraw, ImageFont
out, d = sys.argv[1:3]; c = int(sys.argv[3]) if len(sys.argv) > 3 else 3; w = int(sys.argv[4]) if len(sys.argv) > 4 else 640
f = sorted(glob.glob(d + '/*.png')); h = w * 9 // 16
im = Image.new('RGB', (c * (w + 8), (len(f) + c - 1) // c * (h + 8)), 'white'); dr = ImageDraw.Draw(im)
for i, q in enumerate(f):
    x, y = i % c * (w + 8), i // c * (h + 8)
    im.paste(Image.open(q).convert('RGB').resize((w, h), Image.LANCZOS), (x, y)); dr.rectangle([x, y + h - 22, x + 26, y + h], fill='black'); dr.text((x + 6, y + h - 18), str(i + 1), fill='white')
im.save(out)
