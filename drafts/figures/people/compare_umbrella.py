#!/usr/bin/env python3
"""compare_umbrella.py: the reference's people under umbrellas and ours, side by side and in the reference picture."""
from lib import *
def main():
    k = 9.0; ims = []
    # left: his person 2 and 4; right: ours, as high, on a clean part of the same background
    for (x0, x1, y0, y1), (cx, foot), tall, name, pose, bg in (((.6135, .6665, .755, .827), (.6405, .8235), 62.5, "umbrella_man", 0, (.668, .721)), ((.930, .986, .742, .827), (.9585, .8235), 70.5, "umbrella_woman", 0, None)):
        a = part("harbour", x0, x1, y0, y1, k); W = a.shape[1]
        b = part("harbour", bg[0], bg[1], y0, y1, k)[:, :W].copy() if bg else np.repeat(np.median(a[:, 60:200], axis=1, keepdims=True), W, 1)
        paint(b, shapes(load(name), pose), HARBOUR, W * .47, (foot - y0) * 941 * k, tall * k); ims += [a, b]
    beside(ims, HERE + "/compare_umbrella.png")
    # true size in his picture (three of ours between his four), and the same three times as large
    p = part("harbour", .38, 1, .70, .87); 
    for x, n, i, h in ((.505, "umbrella_man", 0, 62.5), (.722, "umbrella_woman", 2, 62.5), (.862, "umbrella_man_waits", None, 62.5), (.905, "umbrella_woman_waits", None, 60)):
        paint(p, shapes(load(n), i or 0), HARBOUR, (x - .38) * 1672, (.8235 - .70) * 941, h)
    write(HERE + "/compare_umbrella_place.png", cv2.resize(p, None, fx=2, fy=2, interpolation=cv2.INTER_LANCZOS4))
main()
