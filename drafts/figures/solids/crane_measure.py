#!/usr/bin/env python3
"""crane_measure.py: the folds of the paper crane in the reference picture, exactly.
Every fold is given roughly (in pixels of the crop work/crane4.png: 4 times as large, from x 240, y 25); the brightest line near it is
looked for, a straight line laid through it, and the corners are where these lines meet. Writes work/crane_corners.json (pixels of the crop)."""
import json, cv2, numpy as np
from scipy.ndimage import map_coordinates, gaussian_filter
im = cv2.imread("/tmp/claude-0/s/214224207069/scratchpad/loc/harbour.png").astype(float)
g = gaussian_filter(im @ np.array([.4, .4, .2]), .5)                 # blue and green: the light of the crane
ROUGH = {"wing_left": [(102, 72), (372, 735)], "wing_right": [(102, 72), (675, 573)], "wing_foot": [(376, 745), (397, 795)],
         "hump_left": [(455, 775), (720, 545)], "hump_right": [(720, 545), (815, 760)], "hump_far": [(720, 545), (845, 655)],
         "base_back": [(397, 795), (455, 775)], "base": [(455, 775), (815, 760)], "low_top": [(58, 803), (397, 797)], "low_1": [(58, 803), (470, 885)],
         "low_2": [(470, 885), (680, 940)], "low_3": [(680, 940), (850, 1025)], "front": [(815, 760), (850, 1025)], "neck_foot": [(817, 765), (858, 930)],
         "neck_left": [(815, 722), (1060, 277)], "ridge": [(866, 925), (1092, 285)], "neck_right": [(911, 1020), (1104, 338)],
         "head_back": [(1060, 276), (1118, 252)], "beak_top": [(1118, 252), (1270, 384)], "beak_low": [(1094, 321), (1268, 384)], "beak_mid": [(1100, 287), (1200, 325)],
         "head_fold": [(1116, 254), (1096, 282)], "head_small": [(1064, 278), (1094, 287)], "foot_left": [(852, 1023), (888, 965)], "foot_mid": [(871, 1002), (910, 1023)], "foot_in": [(889, 965), (902, 1010)],
         "back_small": [(376, 736), (455, 772)]}
W = {}
for name, (a, b) in ROUGH.items():
    a, b = (np.array(p, float) / 4 + (240 - .375, 25 - .375) for p in (a, b)); d = b - a; L = np.hypot(*d); d /= L; n = np.array([-d[1], d[0]])
    t = np.linspace(.12, .88, max(8, int(L * 2))) * L; s = np.linspace(-2.5, 2.5, 51)
    P = a + t[:, None, None] * d + s[None, :, None] * n
    v = map_coordinates(g, [P[..., 1], P[..., 0]], order=3)
    # a line is brighter than the mean of both its sides
    w = v - np.minimum.accumulate(v, 1); w = np.minimum(w, v - np.minimum.accumulate(v[:, ::-1], 1)[:, ::-1])
    k = w.argmax(1); q = s[k]; good = w.max(1) > .35 * np.median(w.max(1))
    for _ in range(4):
        c = np.polyfit(t[good], q[good], 1); r = np.abs(np.polyval(c, t) - q); good = r < max(.25, 1.5 * np.median(r[good]))
    W[name] = (a + n * c[1], d + n * c[0], c, float(r[good].mean()), int(good.sum()), len(t))
    # how wide the line is at half its strength
    prof = v[good].mean(0); base = min(prof[:8].min(), prof[-8:].min()); top = prof.max(); wide = (prof > (base + top) / 2).sum() * (s[1] - s[0])
    print(f"{name:11s} moved {np.polyval(c, t[0])*4:+.1f} {np.polyval(c, t[-1])*4:+.1f}  rest {W[name][3]*4:.2f}  points {W[name][4]}/{W[name][5]}  strength {top-base:.0f}  wide {wide:.2f} px")
def meet(x, y):
    (p, u), (q, v) = W[x][:2], W[y][:2]; t = np.linalg.solve(np.stack([u, -v], 1), q - p); return (p + u * t[0] - (240 - .375, 25 - .375)) * 4
C = {"T2": ("wing_left", "wing_right"), "H": ("hump_left", "hump_right"), "H'": ("hump_left", "hump_far"), "B1": ("hump_left", "base"), "B1'": ("base", "base_back"), "F1": ("hump_right", "base"), "F1'": ("base", "front"),
     "F1''": ("neck_foot", "base"), "W": ("wing_right", "hump_left"), "T1": ("low_top", "low_1"), "R": ("wing_foot", "base_back"), "R'": ("low_top", "base_back"), "S": ("wing_left", "wing_foot"), "L2": ("low_1", "low_2"), "L1": ("low_2", "low_3"),
     "K": ("low_3", "front"), "K'": ("front", "foot_left"), "Nb": ("neck_foot", "ridge"), "Hb": ("neck_left", "head_back"), "Ht": ("head_back", "beak_top"), "Bk": ("beak_top", "beak_low"), "Bm": ("beak_mid", "beak_top"),
     "Rt": ("ridge", "head_fold"), "Jl": ("beak_low", "neck_right"), "Jr": ("beak_low", "ridge"), "Nf": ("neck_right", "foot_mid"), "Ni": ("foot_left", "foot_mid"), "Nc": ("foot_left", "foot_in"), "G": ("hump_far", "neck_left"), "Ng": ("neck_left", "hump_right")}
out = {}
for k, (x, y) in C.items(): p = meet(x, y); out[k] = [round(float(v), 1) for v in p]; print(f"{k:5s} {p[0]:7.1f} {p[1]:7.1f}")
json.dump(out, open("work/crane_corners.json", "w"))
# show it
big = cv2.resize(im[25:325, 240:615].astype(np.uint8), None, fx=4, fy=4, interpolation=cv2.INTER_LANCZOS4)
for a, d, *_ in W.values():
    n = [k for k in W if W[k][0] is a][0]; L = np.hypot(*(np.array(ROUGH[n][1]) - ROUGH[n][0])) / 4
    p, q = ((a - (240 - .375, 25 - .375)) * 4, (a + d * L - (240 - .375, 25 - .375)) * 4); cv2.line(big, tuple(np.round(p * 16).astype(int).tolist()), tuple(np.round(q * 16).astype(int).tolist()), (40, 40, 255), 1, cv2.LINE_AA, 4)
cv2.imwrite("work/crane_lines.png", big)
