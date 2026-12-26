#!/usr/bin/env python3
"""compare.py NAME: the reference picture and our figure side by side at the same size, and laid over each other. Writes compare_NAME.png and show_NAME.png.
Every figure says here where it stands in the picture: the pixel of its middle (x 0), of its foot (z 0) and its height in pixels."""
import json, sys, cv2, numpy as np
from figure import draw
L = "/tmp/claude-0/s/214224207069/scratchpad/loc/"
WHERE = {"crane": dict(pic="harbour", mid=240 - .375 + 661.5 / 4, foot=25 - .375 + 1026 / 4, high=954 / 4, box=(240, 615, 25, 325), times=4, colours="cyan", show="#123a50"),
    "globe": dict(pic="towers", mid=1036.42, foot=159.97 + 145.99, high=2 * 145.99, box=(840, 1240, 4, 324), times=4, colours="amber", show="#c3c3de")}
def cut(pic, box, times):
    im = cv2.cvtColor(cv2.imread(L + pic + ".png"), cv2.COLOR_BGR2RGB); x0, x1, y0, y1 = box
    return im, cv2.resize(im[y0:y1, x0:x1], None, fx=times, fy=times, interpolation=cv2.INTER_LANCZOS4)
def frame(w):
    """the part of the picture in the figure's own measure"""
    x0, x1, y0, y1 = w["box"]; k = w["high"]; return ((x0 - .5 - w["mid"]) / k, (x1 - .5 - w["mid"]) / k, (w["foot"] - y1 + .5) / k, (w["foot"] - y0 + .5) / k)
def paint_out(im, mask):
    """the picture without the thing under the mask: every row goes over from what is left of it to what is right of it"""
    out = im.astype(np.float32).copy(); soft = cv2.GaussianBlur(out, (1, 9), 0)
    for y in np.nonzero(mask.any(1))[0]:
        m = mask[y].astype(np.int8); d = np.diff(np.r_[0, m, 0]); a, b = np.nonzero(d == 1)[0], np.nonzero(d == -1)[0]
        for i, j in zip(a, b):
            l = soft[y, max(i - 6, 0):i].mean(0) if i else soft[y, j:j + 6].mean(0); r = soft[y, j:j + 6].mean(0) if j < len(m) else l
            t = np.linspace(0, 1, j - i)[:, None]; out[y, i:j] = l * (1 - t) + r * t
    out = np.where(mask[..., None], cv2.GaussianBlur(out, (0, 0), 2), out); return np.clip(out, 0, 255).astype(np.uint8)
def on_picture(f, w, back, **more):
    """the figure drawn over a picture that shows exactly the part w['box'], as large as `back`"""
    cv2.imwrite("work/_back.png", cv2.cvtColor(back, cv2.COLOR_RGB2BGR)); B = frame(w); flat = np.zeros((1, 1, 3))
    a, _ = draw(f, w["colours"], "#000000", back.shape[0], box=B, check=False, **more); b, _ = draw(f, w["colours"], "#ffffff", back.shape[0], box=B, check=False, **more)
    h, wd = min(a.shape[0], back.shape[0]), min(a.shape[1], back.shape[1]); a, b, back = a[:h, :wd], b[:h, :wd], back[:h, :wd].astype(np.float32)
    return np.clip(a + (b - a) / 255 * back, 0, 255).astype(np.uint8)
def label(im, text):
    im = im.copy(); s = im.shape[1] / 1500; cv2.rectangle(im, (0, 0), (int(len(text) * 19 * s) + 30, int(46 * s)), (24, 28, 40), -1); cv2.putText(im, text, (int(14 * s), int(33 * s)), 0, 1.0 * s, (255, 255, 255), max(1, round(2 * s)), cv2.LINE_AA); return im
