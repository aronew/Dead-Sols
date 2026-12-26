import json, cv2, numpy as np, sys
from compare import *
from figure import turned, at_of
w = WHERE["crane"]; f = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "crane.json")); im, big = cut(w["pic"], w["box"], w["times"])
# the reference's crane painted out: everything our outline covers, a little wider
P = turned(f, 0)[:, (0, 2)] * w["high"]; mask = np.zeros(im.shape[:2], np.uint8)
for a in f["faces"]: cv2.fillPoly(mask, [np.round(np.stack([w["mid"] + P[at_of(a)][:, 0], w["foot"] - P[at_of(a)][:, 1]], 1) * 16).astype(np.int32)], 255, cv2.LINE_8, 4)
mask = cv2.dilate(mask, np.ones((13, 13), np.uint8)) > 0
x0, x1, y0, y1 = w["box"]; back = cv2.resize(paint_out(im, mask)[y0:y1, x0:x1], None, fx=w["times"], fy=w["times"], interpolation=cv2.INTER_CUBIC)
through = on_picture(f, w, back, thick=.0085 if "--thick" in sys.argv else .003); near = on_picture(f, w, back, near=True)
# laid over: our outline and folds in red over the reference picture
over = big.copy(); B = frame(w); k = big.shape[0] / (B[3] - B[2]); Q = turned(f, 0)
for l in f["lines"]:
    p = [((Q[i, 0] - B[0]) * k, (B[3] - Q[i, 2]) * k) for i in l]; cv2.line(over, *[tuple(int(round((v - .5) * 16)) for v in q) for q in p], (255, 40, 40), 1, cv2.LINE_AA, 4)
cv2.imwrite("work/_c_through.png", cv2.cvtColor(through, cv2.COLOR_RGB2BGR)); cv2.imwrite("work/_c_near.png", cv2.cvtColor(near, cv2.COLOR_RGB2BGR)); cv2.imwrite("work/_c_over.png", cv2.cvtColor(over, cv2.COLOR_RGB2BGR))
top = np.hstack([label(big, "reference picture"), label(through, "ours, all faces show through")]); low = np.hstack([label(over, "our folds (red) over the picture"), label(near, "ours, nearest faces only (--near)")])
out = np.vstack([top, low]); cv2.imwrite("compare_crane.png", cv2.cvtColor(cv2.resize(out, None, fx=.72, fy=.72, interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2BGR)); print(out.shape)
