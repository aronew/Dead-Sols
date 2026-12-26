import json, sys, cv2, numpy as np
from compare import *
def ink(im): return cv2.cvtColor(im, cv2.COLOR_RGB2BGR)
w = WHERE["globe"]; name = next((a for a in sys.argv[1:] if a.endswith(".json")), "globe.json"); f = json.load(open(name)); im, big = cut(w["pic"], w["box"], w["times"])
B = frame(w); x0, x1, y0, y1 = w["box"]; yy, xx = np.mgrid[:im.shape[0], :im.shape[1]]; d = np.hypot(xx - w["mid"], yy - w["foot"] + w["high"] / 2)
sky = np.median(im[y0:y1, x0:x1][(d[y0:y1, x0:x1] > 160) & (d[y0:y1, x0:x1] < 168)], 0); mask = d < w["high"] / 2 + 5
# the white ring as well: whatever is much paler than the sky, near the globe
pale = (im.astype(int).min(2) > 212) & (d < 225); mask |= cv2.dilate(pale.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
clean = im.copy(); clean[mask] = sky; soft = cv2.GaussianBlur(cv2.GaussianBlur(clean, (0, 0), 6), (0, 0), 6); clean[mask] = soft[mask]
back = cv2.resize(clean[y0:y1, x0:x1], None, fx=w["times"], fy=w["times"], interpolation=cv2.INTER_CUBIC)
def ours(near, below=14, **more): return on_picture(f, w, back, near=near, below=below, **more)
near, through = ours(True), ours(False)
try: r = json.load(open("globe_ring.json"))
except OSError: r = None
if r:
    from figure import draw
    near = on_picture_pair(f, r, w, back, True); through = on_picture_pair(f, r, w, back, False)
half = cv2.addWeighted(big[:near.shape[0], :near.shape[1]], .5, near, .5, 0)
out = np.vstack([np.hstack([label(big, "reference picture"), label(near, "ours, seen from 14 degrees below, nearest faces")]), np.hstack([label(half, "both laid over each other, half and half"), label(through, "ours, all faces show through")])])
cv2.imwrite("work/_g_big.png", ink(big)); cv2.imwrite("work/_g_near.png", ink(near)); cv2.imwrite("work/_g_half.png", ink(half))
cv2.imwrite("compare_globe.png", ink(cv2.resize(out, None, fx=.65, fy=.65, interpolation=cv2.INTER_AREA))); print(out.shape)
