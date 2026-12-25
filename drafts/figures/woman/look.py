"""look.py x0 y0 x1 y1 scale OUT.png [side|over|lines|num] : the picture and the drawing in one box. side: beside each other; lines: outlines over the picture; num: with point numbers"""
import make, sys, cv2, numpy as np, shapes
from draw import Path
def pic(box, s):
    x0, y0, x1, y1 = box; im = cv2.imread(make.PIC); pad = 40; P = cv2.copyMakeBorder(im, pad, pad, pad, pad, cv2.BORDER_REPLICATE)
    c = P[y0 + pad:y1 + pad, x0 + pad:x1 + pad]; return cv2.cvtColor(cv2.resize(c, None, fx=s, fy=s, interpolation=cv2.INTER_LANCZOS4), cv2.COLOR_BGR2RGB)
def outlines(img, box, s, num=False, names=None):
    x0, y0, x1, y1 = box; L = make.layers(); col = {"hair": (90, 255, 90), "dark": (90, 255, 90), "ink": (60, 220, 255), "half": (255, 255, 90), "half2": (255, 200, 40), "shade": (255, 255, 90), "soft": (255, 255, 90), "glow": (255, 255, 255), "rim": (255, 255, 255), "main": (120, 160, 255), "skin": (120, 255, 200)}
    for (n, w, g) in L:
        if names and n not in names: continue
        for q in getattr(g, "geoms", [g]):
            for r in [q.exterior, *q.interiors]:
                p = np.asarray(r.coords); p = np.round(np.stack([(p[:, 0] - x0) * s - .5, (p[:, 1] - y0) * s - .5], 1) * 16).astype(np.int32); cv2.polylines(img, [p], True, col[w], 1, cv2.LINE_AA, 4)
    if num:
        for e in shapes.ALL:
            if (names and e["name"] not in names) or not e["path"]: continue
            for i, (x, y) in enumerate(e["path"].P):
                if x0 <= x < x1 and y0 <= y < y1:
                    X, Y = int((x - x0) * s), int((y - y0) * s); cv2.circle(img, (X, Y), 2, (255, 0, 255), -1); cv2.putText(img, str(i), (X + 3, Y - 2), cv2.FONT_HERSHEY_SIMPLEX, .36, (0, 0, 0), 2, cv2.LINE_AA); cv2.putText(img, str(i), (X + 3, Y - 2), cv2.FONT_HERSHEY_SIMPLEX, .36, (255, 255, 255), 1, cv2.LINE_AA)
    return img
if __name__ == "__main__":
    a = sys.argv; box = tuple(map(int, a[1:5])); s = float(a[5]); mode = a[7] if len(a) > 7 else "side"; names = a[8].split(",") if len(a) > 8 else None
    p = pic(box, s)
    if mode == "lines": out = outlines(p.copy(), box, s, False, names)
    elif mode == "num": out = outlines(p.copy(), box, s, True, names)
    else:
        T = make.tones(); d = make.draw_tones(T, box, s); out = np.hstack([p, d]) if mode == "side" else (p.astype(np.float32) * .5 + d * .5).astype(np.uint8)
    cv2.imwrite(a[6], cv2.cvtColor(out, cv2.COLOR_RGB2BGR)); print(out.shape)
