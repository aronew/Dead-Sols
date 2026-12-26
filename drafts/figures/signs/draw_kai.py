"""kai: the broken ring of light with the brush letter 改, from the reference picture 'oldtown'.
The arcs were read off the picture unrolled along the ring's own ellipse (work/kai_fit.py): angle, and how far inside the ellipse
their outer and inner edge run. The letter: its edge traced finer than a pixel, then fitted with long curves, corners given by hand."""
import sys
from lib import *
resolution(200)                                         # height in the picture: how finely curves are cut

ROWS = {"mid": ["#edc4a4", .85], "light": ["#fad9a4", .97], "line": ["#fff0cf", .97]}
SKY = "#80687a"
EX, EY, A, B, ROT = 394.11, 200.52, 81.51, 102.53, 30.36          # the ellipse of the ring's outer edge

def at(t, o):
    t = np.radians(np.asarray(t, float)); o = np.asarray(o, float); x, y = A * np.cos(t), B * np.sin(t); nx, ny = np.cos(t) / A, np.sin(t) / B; m = np.hypot(nx, ny)
    x, y = x - o * nx / m, y - o * ny / m; c, s = math.cos(math.radians(ROT)), math.sin(math.radians(ROT))
    return np.stack([EX + x * c - y * s, EY + x * s + y * c], -1)

def arc(outer, inner):
    """outer, inner: (angle, offset) pairs, smooth between them; the ends are straight cuts from the one to the other."""
    def run(k):
        k = np.array(k, float); t = np.linspace(k[0, 0], k[-1, 0], max(8, int(abs(k[-1, 0] - k[0, 0]) * 3)))
        o = np.interp(t, k[:, 0], k[:, 1]) if len(k) < 3 else __import__("scipy.interpolate", fromlist=["x"]).PchipInterpolator(k[:, 0], k[:, 1])(t)
        return at(t, o)
    return Polygon(np.r_[run(outer), run(inner)[::-1]])

RING = [arc([(227.4, 0.05), (261.3, 0.0)], [(226.8, 7.5), (240, 8.1), (260.8, 9.3)]),                         # the top, thick
        arc([(207.0, 0.9), (212, 0.15), (227.5, 0.05)], [(207.0, 1.0), (212, 1.8), (220, 2.1), (227.5, 2.7)]),    # its thin tail
        arc([(263.0, 0.0), (314.7, 0.0)], [(265.0, 12.3), (272, 13.1), (285, 14.1), (300, 14.75), (316.0, 15.1)]),   # top right, the thickest
        arc([(328.0, 0.0), (350, 0.0), (362, -.4), (372, -.8), (386.1, -1.7)], [(328.2, 7.3), (342, 7.0), (354, 6.9), (363, 6.1), (371, 4.9), (378, 4.1), (384.7, 3.7)]),   # right
        arc([(388.0 + 1.6, .4), (400, 0.0), (415, -.4), (430, -.6), (446.4, -1.4)], [(389.5, 3.9), (400, 4.25), (420, 4.6), (435, 4.8), (447.8, 5.4)]),     # foot
        arc([(449.4, -3.5), (460, -2.9), (480, -2.45), (494.6, -1.95)], [(451.8, 9.2), (465, 9.2), (480, 9.6), (496.2, 9.95)]),                             # lower left, thick
        arc([(147.3, -.25), (170, -.1), (201.7, 0.3)], [(148.0, 3.9), (158, 3.85), (170, 3.3), (180, 2.7), (190, 2.4), (202.4, 1.4)])]                      # left
INNER = [arc([(329.0, 10.2), (340, 10.1), (347.6, 10.9)], [(329.6, 12.7), (340, 12.5), (347.4, 11.6)]),
         arc([(368.0, 7.6), (372, 6.9), (385, 6.2), (400, 5.9), (414.7, 6.4)], [(365.6, 10.9), (380, 10.7), (395, 10.6), (414.2, 11.2)]),
         arc([(170.5, 5.7), (175, 4.8), (181, 4.25), (195, 4.35), (210, 4.75), (222.2, 5.1)], [(170.5, 7.7), (175, 7.5), (182, 7.05), (195, 7.0), (210, 7.8), (221.4, 8.9)])]
DASH = [arc([(318.4, 6.2), (327.4, 6.2)], [(318.4, 8.2), (327.4, 8.2)]), arc([(136.7, 2.45), (144.6, 2.45)], [(136.9, 4.45), (144.8, 4.45)]),
        arc([(148.6, 6.0), (155.0, 6.0)], [(148.8, 8.0), (155.2, 8.0)]), arc([(164.2, 6.05), (168.6, 5.9)], [(164.2, 7.9), (168.6, 7.85)]),
        arc([(441.5, 7.7), (447.4, 6.6)], [(441.5, 7.8), (447.8, 8.7)])]

CORNERS_L = [(366.9, 179.3), (353.2, 233.2), (379.7, 202.2), (356.2, 212.8), (374.9, 188.6, 0), (348.4, 205.2, 0)]
CORNERS_R = [(401.4, 173.4), (417.6, 175.8), (413.9, 212.7), (454.8, 231.3), (406.2, 225.8), (369.0, 249.9), (396.4, 217.6), (402.2, 207.0), (411.1, 179.7), (398.2, 137.2, 0), (400.4, 140.2, 0)]

def letter(err=.45):
    lum = np.load(os.path.join(WORK, "kai_lum.npy")); k = 6; out = []
    lum = cv2.GaussianBlur(lum, (0, 0), 2.2)
    cs = [c for c in outline(lum, 182, 296, 94, k) if len(c) > 400]
    for inside, corners in (((350, 245), CORNERS_L), ((430, 230), CORNERS_R)):
        c = next(c for c in cs if Polygon(c).contains(Point(inside)) and Polygon(c).area < 4000 and np.ptp(c[:, 0]) < 90)
        q, marks = sharpen(c[:-1], corners); segs = fit(q, marks, err); out.append((c, segs, Polygon(flat(segs))))
    return out

def rim(g, w): return g.difference(g.buffer(-w, quad_segs=8))

def kai(edge=.6):
    L = letter(); strokes = [p for _, _, p in L]
    f = Fig("kai", "ring of light, broken, with a second thin ring inside it, and the brush letter 改 (renew) in it, from the picture 'oldtown'")
    whole = [*RING, *INNER]; 
    thick = [RING[i] for i in (0, 1, 2, 3, 4, 5, 6)]; body = [shapely.union_all(RING[:2]), *RING[2:], *strokes]
    f.paint("mid", *DASH); f.paint("line", *body); f.paint("light", *[g.buffer(-edge, quad_segs=8, join_style="mitre", mitre_limit=8) for g in body], *INNER)
    return f, L

if __name__ == "__main__":
    f, L = kai(); print([len(s) for _, s, _ in L], "curves in the letter")
    P = np.concatenate([np.asarray(p.exterior.coords) for p in RING]); y0, y1 = P[:, 1].min(), P[:, 1].max(); print(P.min(0), P.max(0))
    f.make(394.1, y1, y1 - y0, fine=.07)
    compare(f, "oldtown", (298, 490, 96, 304), 6, ROWS, SKY, os.path.join(HERE, "compare_kai.png"))
    show("kai", ROWS, SKY)
