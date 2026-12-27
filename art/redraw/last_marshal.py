"""The last touches by hand on the finished drawings of the Signal Marshal: run it after fit.py, before pack.py. It can run twice without harm.

  python3 art/redraw/last_marshal.py
"""
import glob
import os

import cv2
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/paintover/marshal/"
INK, BRONZE, TRIM, COAT, DARK = "0c1016", "c07c55", "b06c4c", "46435f", "201e29"
F = 4


def paint(im, shape, colour, line=0.0):
    """A flat shape, with an ink line round it: drawn four times finer and laid over the picture."""
    big = np.zeros((im.shape[0] * F, im.shape[1] * F), np.uint8)
    q = np.round(np.array(shape, np.float64) * F).astype(np.int32)
    for part, c in ((line, INK), (0.0, colour)) if line else ((0.0, colour),):
        m = big.copy()
        cv2.fillPoly(m, [q], 255)
        if part:
            cv2.polylines(m, [q], True, 255, int(part * 2 * F), cv2.LINE_AA)
        a = cv2.resize(m, (im.shape[1], im.shape[0]), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255.0
        rgb = np.array([int(c[i:i + 2], 16) for i in (4, 2, 0)], np.float32)
        im[..., :3] = im[..., :3] * (1 - a) + rgb * a
        im[..., 3:] = np.maximum(im[..., 3:], a * 255)


def turned(shape, at, way):
    c, s = np.cos(way), np.sin(way)
    return [(at[0] + x * c - y * s, at[1] + x * s + y * c) for x, y in shape]


for name in sorted(glob.glob(HERE + "pulse_*.png")):
    n = int(name[-6:-4])
    im = cv2.imread(name, cv2.IMREAD_UNCHANGED).astype(np.float32)
    if n < 2:                                          # the handle lies inside of the sleeve: the cuff goes on over it
        paint(im, [(440, 494), (452, 494), (468, 502), (456, 518), (446, 520), (440, 508)], COAT)
        paint(im, [(484, 507), (483, 524), (474, 524), (464, 527), (460, 536), (452, 541), (450, 530)], DARK)
        paint(im, [(446.5, 519), (456, 509), (467, 500), (474, 498.5), (484, 507), (472, 516), (461, 527), (453, 538), (445, 534)], TRIM)
    elif n > 5:                                        # what sticks out of his fist is the end of the handle: it has its bronze cap
        paint(im, turned([(-11, -6), (-8, -9), (6, -9), (8, -6), (8, 6), (6, 9), (-8, 9), (-11, 6)], (450, 487), 0.80), BRONZE, 3.2)
    cv2.imwrite(name, np.clip(im + 0.5, 0, 255).astype(np.uint8))

name = HERE + "strike_00.png"                          # his near cuff was taken for hair there
im = cv2.imread(name, cv2.IMREAD_UNCHANGED).astype(np.float32)
part = im[372:402, 290:342]
grey = (np.ptp(part[..., :3], axis=2) < 26) & (part[..., :3].mean(2) > 95) & (part[..., 3] > 200)
grey[:12, 46:] = False
part[grey, :3] = [int(TRIM[i:i + 2], 16) for i in (4, 2, 0)]
cv2.imwrite(name, np.clip(im + 0.5, 0, 255).astype(np.uint8))

for n in range(7, 12):                                 # the far tail of the coat had a frayed hem in the long rest on the blade
    name = HERE + "strike_%02d.png" % n
    im = cv2.imread(name, cv2.IMREAD_UNCHANGED).astype(np.float32)
    paint(im, [(383, 682.5), (408, 663), (437, 646), (440, 647), (434, 657), (425, 668), (413, 677), (400, 682), (384, 684)], "a34a43", 3.4)
    paint(im, [(376, 677), (383, 681.5), (408, 661.5), (438, 644.5), (430, 640), (400, 655)], DARK)
    cv2.imwrite(name, np.clip(im + 0.5, 0, 255).astype(np.uint8))
