"""Takes the crumbs out of the Clerk's fitted drawings: specks of shade in the black of his robe and on his arm, chips of bronze at his collar, the bites
in the clasp of his belt, and the piece of the seal that shows between his hand and his robe.
Run it once after fit.py (and after mend.py, which lays the drawings anew):  python3 art/redraw/clean_clerk.py [name ..]"""
import glob
import os
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
INK, ROBE, STEEL, GOLD, CREAM = (np.array(c) for c in ([12, 15, 18], [61, 57, 76], [69, 68, 80], [169, 130, 83], [220, 206, 192]))
WAIST = 228
SHADES = [np.array(c) for c in ([28, 26, 36], [37, 36, 47], [24, 26, 33], [31, 29, 38], [49, 47, 62])]
# where the clasp of the belt is (x0, y0, x1, y1), and where a chip of bronze sits at the collar
BELT = {n: (255, 205, 290, 235) for n in ("idle_00", "idle_01", "idle_02", "call_01", "call_02", "call_03", "call_04", "call_05", "back_00", "back_01", "back_02", "hold_01")}
BELT["call_00"] = (255, 212, 282, 240)
COLLAR = {n: (255, 138, 282, 157) for n in list(BELT)}
COLLAR["call_00"] = (262, 145, 285, 165)
# between the hand and the robe: what is not robe there is seal
SEAL = {"call_04": [(199, 293), (214, 293), (214, 330), (192, 330), (196, 316), (199, 306)], "hold_01": [(204, 288), (218, 288), (204, 334), (186, 334), (187, 319), (199, 317), (203, 308)],
    "back_00": [(199, 293), (213, 293), (205, 338), (184, 338), (186, 319), (195, 317), (198, 306)], "back_01": [(198, 293), (213, 293), (208, 312), (203, 334), (182, 334), (184, 320), (193, 317), (197, 306)]}


def near(a, colours, r):
    return np.any([np.abs(a[..., :3].astype(int) - c).max(-1) <= r for c in colours], 0) & (a[..., 3] > 250)


def window(a, box):
    x0, y0, x1, y1 = box
    return a[y0:y1, x0:x1]


for f in sorted(glob.glob(f"{ROOT}/art/paintover/clerk/*.png")):
    name = os.path.basename(f)[:-4]
    if len(sys.argv) > 1 and name not in sys.argv[1:]:
        continue
    a = np.array(Image.open(f).convert("RGBA"))
    n = 0
    ids, k = nd.label(near(a, SHADES, 5))
    size_of = np.bincount(ids.ravel())
    for i, box in enumerate(nd.find_objects(ids), 1):
        if not 9 <= size_of[i] <= 95 or not nd.binary_erosion(ids[box] == i, np.ones((2, 2))).any():   # the soft edge between two colours stays
            continue
        b = tuple(slice(max(q.start - 4, 0), q.stop + 4) for q in box)
        w, m = a[b], ids[b] == i
        ring = nd.binary_dilation(m, iterations=3) & ~m & (w[..., 3] > 250)
        what = [(near(w, [INK], 6) & ring).sum(), (near(w, [ROBE], 5) & ring).sum(), (near(w, [STEEL], 5) & ring).sum()]
        what[1 if what[1] > what[2] else 2] += min(what[1:])
        soft = nd.binary_dilation(m, iterations=1) & (w[..., 3] > 250) & ~near(w, [INK, ROBE, STEEL, CREAM, GOLD], 6)
        w[m | soft, :3] = [INK, ROBE, STEEL][int(np.argmax([what[0], what[1] * 1.3, what[2] * 1.3]))]
        n += 1
    if name in COLLAR:
        w = window(a, COLLAR[name])
        chip = (w[..., 0].astype(int) - w[..., 2] > 12) & (w[..., 0] < 190) & (w[..., 3] > 250)
        ids, k = nd.label(chip)
        for i in range(1, k + 1):
            if (ids == i).sum() < 40:
                w[ids == i, :3] = INK
    if name in BELT:
        w = window(a, BELT[name])
        ys, xs = np.nonzero(near(w, [GOLD, np.array([168, 133, 90]), np.array([184, 146, 95])], 9))
        x1, y0, y1 = xs.max(), ys.min(), ys.max()
        x0 = min(xs.min(), x1 - 9)
        w[y0 - 1:y1 + 2, x0 - 1:x1 + 2, :3] = INK
        w[y0:y1 + 1, x0:x1 + 1, :3] = GOLD
    if name in SEAL:
        solid = a[..., 3] > 128
        rows = np.arange(302, 352)
        pts = np.array([(np.argmax(solid[y]), y) for y in rows], float)
        m = np.c_[pts * 2, np.ones(len(pts))]
        q = np.linalg.lstsq(m, (pts ** 2).sum(1), rcond=None)[0]
        c, r = q[:2], np.sqrt(q[2] + (q[:2] ** 2).sum())
        yy, xx = np.mgrid[:a.shape[0], :a.shape[1]]
        far = np.hypot(xx - c[0], yy - c[1])
        clean = (xx < c[0] - 12) & (yy < c[1] - 8)
        line = {int(v): np.median(a[clean & (np.round(far * 2) == v)], 0) for v in range(40, int(r * 2) + 5) if (clean & (np.round(far * 2) == v)).any()}
        line.update({v: [143, 109, 71, 255] for v in range(0, 50)})                # inside of the rings, before the square
        poly = Image.new("L", (a.shape[1], a.shape[0]))
        ImageDraw.Draw(poly).polygon(SEAL[name], fill=1)
        robe = nd.binary_dilation(nd.binary_opening(near(a, [ROBE], 8), np.ones((4, 4))) & ((xx > 196) | ((yy > 317) & (xx > 184))), iterations=2)
        hand = near(a, [STEEL], 5)
        for y, x in np.argwhere((np.array(poly) > 0) & ~robe & ~hand):
            v = int(round(far[y, x] * 2))
            if v in line:
                a[y, x] = line[v]
        a[(np.array(poly) > 0) & robe & ~near(a, [ROBE], 8)] = [*INK, 255]
        print("   seal at %.1f %.1f, radius %.1f, off by %.2f" % (*c, r, np.abs(np.hypot(*(pts - c).T) - r).max()))
    Image.fromarray(a).save(f)
    print(name, n)

# he stands still: in all three idle drawings everything above his waist, and the arm that holds the seal, is that of the first one
if len(sys.argv) == 1 or any(q.startswith("idle") for q in sys.argv[1:]):
    one = np.array(Image.open(f"{ROOT}/art/paintover/clerk/idle_00.png").convert("RGBA"))
    for k in (1, 2):
        f = f"{ROOT}/art/paintover/clerk/idle_{k:02d}.png"
        a = np.array(Image.open(f).convert("RGBA"))
        a[:WAIST] = one[:WAIST]
        for y in range(WAIST, 288):
            gap = [np.nonzero((q[y, 160:260, 3] < 20))[0] for q in (one, a)]
            both = np.intersect1d(*[np.arange(160, 260)[g] for g in gap])
            both = both[(one[y, :, 3].cumsum()[both] > 0)]
            if len(both):
                x = int(both[len(both) // 2])
                a[y, :x] = one[y, :x]
        Image.fromarray(a).save(f)
