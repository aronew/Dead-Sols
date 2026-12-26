#!/usr/bin/env python3
"""cook.py: the cook of the old town. All points are read off the reference picture: x and y in its pixels, counted from pixel (134, 621), y down.
The counter lies at y 92, the crown of his head at y 10: that is the height 1. x 46 is the middle.

  python3 cook.py            draws trials into work/
  python3 cook.py write      writes the files and the pictures beside them"""
import sys
from lib import *
U = 1 / 82.0; XM, YF = 46.0, 92.0
P = lambda x, y, *r: ((x - XM) * U, (YF - y) * U, *[(-v if isinstance(v, (int, float)) else v) for v in r])            # directions are given as in the picture, too: 90 = down
A = lambda *p: shape([P(*q) for q in p])                                                                                # an area
C = lambda *p, **k: curve([P(*q) for q in p], **k)                                                                      # a line
B = lambda *p, bend=2.5: bent([P(*q) for q in p], bend * U)                                                             # a line with rounded bends
R = lambda *r: [(s, q * U) for s, q in r]
OUT, IN, FOLD = 1.05, .78, .60                       # outlines, lines inside, folds, in its pixels (his own are about 1.8 everywhere)
UP = lambda g, x, y: move(g, x * U, y * U)           # shifted by his pixels, y up

class Sheet:
    """Colours of several files painted over each other, and the drawn lines with everything hidden taken away."""
    def __init__(s): s.c, s.l, s.t = [], [], []                          # colours, dark ink, brown ink
    def put(s, key, area, w=OUT, **k):
        s.c.append((key, area)); s.hide(area)
        if w: s.l.append(("line", outline(area, w * U, **k)))
        return area
    def hide(s, area): s.l.append((None, area)); s.t.append((None, area))
    def lines(s, tol):
        """The dark ink always lies over the brown one."""
        d = cut(s.l, tol=tol)["line"]; t = cut(s.t, tol=tol).get("trace", []); return cut([("trace", g) for g in t] + [("line", g) for g in d], tol=tol / 2)
    def tint(s, key, area, on): s.c.append((key, both(area, on)))
    def ink(s, g, on=None, tone="line"): (s.t if tone == "trace" else s.l).append((tone, both(g, on) if on is not None else g))
    def pen(s, w, line, start=0, end=0, on=None, tone=None, **k):
        """Folds and small lines in the brown ink (`trace`), borders of things in the dark one."""
        s.ink(pen(line, w * U, start * U, end * U, **k), on, tone or ("trace" if w <= FOLD else "line"))
    def cut(s, keep):
        """Nothing below the counter."""
        s.c = [(t, both(g, keep)) for t, g in s.c]; s.l = [(t, both(g, keep)) for t, g in s.l]; s.t = [(t, both(g, keep)) for t, g in s.t]; return s
GROUND = box(-3, 0, 3, 3)

def cook():
    S = Sheet()
    # ---------------- far arm: forearm, sleeve
    far = A((56.0, 76.0, "c"), (60.4, 80.4), (63.4, 84.2), (65.4, 89.0), (66.0, 97, "c"), (80, 97, "c"), (78.4, 90.0), (75.6, 86.4), (72.0, 82.8), (68.6, 79.0), (65.0, 74.0, "c")); S.put("skin/mid", far)
    S.tint("skin/deep", A((55, 73, "c"), (69, 72, "c"), (69.6, 77.4), (66.8, 79.0), (65.6, 81.2), (68.2, 85.6), (69.6, 97, "c"), (55, 97, "c")), far)
    fs = A((58.0, 43.0, "c"), (61.6, 43.8), (64.0, 47.4), (65.6, 53.0), (66.3, 59.5), (66.4, 66.0), (66.9, 70.0), (67.9, 73.2, "c"), (63.6, 74.6), (56.0, 76.8, "c")); S.put("shirt/deep", fs)
    S.tint("shirt/mid", A((60.0, 43.0, "c"), (63.6, 48.0), (65.0, 53.6), (65.0, 59.0), (64.4, 64.0), (65.2, 69.0), (66.9, 74.6, "c"), (71, 74, "c"), (71, 43, "c")), fs)
    S.pen(FOLD, C((64.6, 55.0), (63.6, 60.0), (63.0, 65.0), (61.4, 70.4)), 5, 5, fs); S.pen(FOLD, C((65.6, 65.0), (64.9, 68.6), (63.2, 72.2)), 4, 3, fs)
    # ---------------- body: the back of the shirt, the chest
    back = A((24.0, 50.5, "c"), (20.6, 56.2), (17.0, 62.2), (14.1, 68.6), (12.3, 75.0), (12.9, 80.0), (16.4, 83.2), (24.0, 86.0, "c"), (40.0, 88.0, "c"), (56.0, 80.0, "c"), (60.4, 62.0, "c"), (60.4, 44.0, "c"), (56.0, 40.0, "c"), (43.0, 35.0, "c")); S.put("shirt/mid", back)
    S.tint("shirt/deep", A((21.6, 55.0, "c"), (18.6, 63.0), (17.0, 70.5), (16.8, 77.0), (18.6, 82.0), (22.0, 87.5, "c"), (30, 87.5, "c"), (30, 55, "c")), back)
    S.tint("shirt/deep", A((38.4, 52.0, "c"), (44.5, 50.0, "c"), (43.6, 60.0), (40.0, 66.6), (34.0, 73.0, "c"), (33.0, 68.0, "c")), back)
    S.tint("shirt/mid", A((43.6, 53.6, "c"), (42.8, 58.6), (40.2, 63.6), (37.0, 67.8, "c"), (40.0, 67.6, "c"), (46, 60, "c"), (46, 53, "c")), back)
    # ---------------- neck and collar
    neck = A((51.0, 29.0, "c"), (49.4, 33.4), (48.4, 37.0), (49.0, 41.4), (51.2, 45.8), (53.8, 49.0), (55.6, 50.4, "c"), (57.4, 47.6), (58.4, 44.6), (59.6, 41.6, "c"), (62, 34, "c")); S.put("skin/mid", neck, IN)
    S.tint("skin/deep", A((54.4, 30.0, "c"), (54.8, 35.6), (56.0, 40.4), (56.0, 45.0), (55.2, 51.0, "c"), (60, 50, "c"), (64, 40, "c"), (62, 30, "c")), neck)
    col = A((43.4, 35.4, "c"), (46.6, 33.0), (49.8, 32.6, "c"), (48.4, 37.0), (49.0, 41.4), (51.2, 45.8), (53.8, 49.0), (55.6, 50.6, "c"), (52.4, 50.6), (49.4, 48.2), (46.9, 43.6), (45.2, 39.2)); S.put("shirt/light", col, IN); S.tint("shirt/mid", less(col, UP(col, .8, .8)), col)
    colr = A((59.6, 41.4, "c"), (58.4, 44.6), (57.4, 47.6), (55.6, 50.6, "c"), (58.4, 50.2), (61.2, 47.0, "c")); S.put("shirt/light", colr, IN)
    S.pen(FOLD, C((55.5, 50.4), (55.6, 54.8)), 0, 2.5); S.ink(Point(P(54.1, 53.4)).buffer(.45 * U, 12))
    # ---------------- apron
    ap = A((39.8, 36.7, "c"), (43.2, 34.9, "c"), (45.6, 39.6), (46.9, 45.0), (47.1, 50.5), (46.7, 56.5, "c"), (53.0, 58.0), (59.7, 58.6, "c"), (59.9, 51.0), (59.6, 43.2, "c"), (61.0, 44.2, "c"), (62.0, 49.5), (62.1, 55.0), (61.5, 60.5), (60.2, 67.0), (58.2, 73.4), (57.0, 79.0), (57.2, 86.0), (57.8, 96.0, "c"),
           (12.0, 96.0, "c"), (12.2, 88.0), (12.8, 80.6, "c"), (17.0, 83.8), (25.0, 86.4), (34.0, 86.8, "c"), (34.8, 75.0, "c"), (36.6, 69.8), (40.0, 65.4), (42.6, 59.6), (43.7, 53.6), (43.8, 47.8), (42.6, 42.0)); apl = outline(ap, OUT * U); S.put("apron/mid", ap)
    S.tint("apron/deep", A((8, 82.0, "c"), (22.0, 85.6), (36.0, 88.6), (48.0, 88.6), (60.0, 85.0, "c"), (60, 97, "c"), (8, 97, "c")), ap)
    S.tint("apron/deep", A((62.6, 44.0, "c"), (60.6, 52.0), (60.4, 58.0), (58.6, 65.0), (56.0, 72.0), (54.6, 80.0, "c"), (60, 82, "c"), (66, 60, "c")), ap)
    S.tint("apron/light", A((41.0, 36.0, "c"), (43.2, 34.6, "c"), (45.6, 39.8), (46.7, 45.2), (46.6, 50.4), (45.2, 56.4, "c"), (45.1, 50.6), (44.5, 45.2), (43.1, 40.2)), ap)
    S.pen(FOLD, C((45.6, 58.6), (53.0, 60.4), (62.4, 61.1)), 0, 0, ap); S.pen(FOLD, C((51.6, 65.0), (52.0, 71.0), (50.6, 77.4)), 6, 5, ap)
    # a folded cloth lies on the counter in front of him; the apron is tied at his back
    tw = A((26.4, 87.6), (30.0, 87.2), (41.6, 87.6), (43.6, 89.4), (43.4, 92.4), (43, 96, "c"), (26, 96, "c"), (25.8, 90.6)); S.put("shirt/deep", tw, IN); S.tint("shirt/mid", A((24, 85, "c"), (45, 85, "c"), (45, 89.6, "c"), (34, 89.7), (24, 89.2, "c")), tw); S.pen(FOLD, C((43.4, 90.4), (36.0, 90.4), (28.2, 89.8)), 0, 4, tw)
    for q, f in ((((12.9, 81.6, "c"), (10.0, 79.4), (6.4, 79.6), (5.2, 82.2), (7.4, 84.4), (12.6, 83.4, "c")), ((11.8, 82.4), (9.4, 81.7), (7.4, 82.0))), (((12.4, 82.8, "c"), (9.4, 85.6), (8.0, 89.4), (7.8, 96, "c"), (11.4, 96, "c"), (11.8, 90.4), (13.6, 84.6, "c")), ((12.2, 85.0), (10.5, 88.2), (10.1, 91.2)))):
        g = S.put("apron/mid", A(*q), IN); S.tint("apron/light", less(g, UP(g, .6, -1.1)), g); S.pen(FOLD * .85, C(*f), 0, 2.2, g)
    S.put("apron/mid", A((11.8, 81.4), (13.6, 81.0), (14.7, 82.4), (14.2, 84.2), (12.4, 84.4), (11.4, 83.0)), IN)
    # ---------------- head: face, hair, ear, cloth
    prof = [(76.0, 24.8, "c"), (75.3, 26.8), (73.9, 28.6), (71.9, 30.5), (71.6, 32.4), (72.3, 34.7), (72.1, 36.5), (70.8, 37.6), (69.0, 37.9, "c"), (68.3, 38.8), (68.1, 39.7), (67.3, 40.3), (67.2, 41.2), (66.2, 42.1), (65.4, 43.3), (63.2, 44.2)]
    face = A((60.0, 20.0, "c"), *prof, (60.6, 43.0), (58.2, 40.6), (56.6, 37.4), (55.6, 33.6), (55.0, 28.0), (57.0, 22.0)); S.put("skin/mid", face, IN); S.pen(OUT, C(*prof, (60.8, 43.2)), 0, 6)
    S.tint("skin/deep", A((55.0, 32.0, "c"), (58.0, 32.0, "c"), (58.2, 36.0), (60.4, 39.4), (63.2, 41.5), (66.0, 42.0, "c"), (68, 46, "c"), (55, 46, "c")), face)
    S.tint("skin/deep", A((60.0, 20.0, "c"), (78.0, 24.4, "c"), (76.0, 27.5, "c"), (71.6, 26.1), (67.6, 25.6), (64.8, 27.0), (62.7, 30.2), (60.6, 34.4, "c"), (56, 30, "c")), face)
    S.tint("skin/light", less(face, UP(face, -.95, .1)).intersection(A((72.6, 29.0, "c"), (77, 30, "c"), (77, 38.0, "c"), (69.6, 37.4, "c"), (70.4, 33.6))), face)
    hair = A((55.0, 17.4, "c"), (66.0, 21.0, "c"), (69.6, 24.2, "c"), (66.8, 24.7), (64.4, 26.4), (62.5, 29.2), (60.7, 33.2, "c"), (59.7, 30.0), (58.6, 27.0), (56.0, 28.0), (55.2, 31.4), (53.2, 32.2), (50.6, 33.8, "c"), (49.6, 32.6), (47.4, 31.9, "c"), (47.9, 30.3), (47.4, 28.9), (45.3, 27.4, "c"), (46.4, 25.6), (47.2, 22.6), (49.4, 19.6), (52.6, 17.8)); S.put("hair/deep", hair, IN)
    S.tint("hair/mid", A((49.6, 28.6, "c"), (48.8, 25.8), (49.5, 23.0), (51.4, 20.8, "c"), (50.4, 23.2), (50.0, 25.8)), hair)
    ear = A((57.0, 33.4), (55.5, 32.0), (54.6, 28.4), (55.3, 25.2), (57.6, 24.1), (59.4, 25.7), (59.5, 28.6), (58.7, 31.0), (58.3, 32.7)); S.put("skin/mid", ear, IN); S.tint("skin/deep", A((56.4, 30.6), (55.9, 28.0), (57.1, 26.2), (58.3, 27.2), (57.7, 29.6)), ear)
    S.pen(FOLD * .9, C((56.0, 28.9), (56.4, 26.6), (57.8, 26.0), (58.4, 27.5), (57.6, 29.6)), 1.6, 1.8, ear)
    crown = A((57.0, 14.2, "c"), (60.0, 11.8), (64.4, 10.4), (69.0, 10.9), (73.0, 13.3), (75.7, 17.0), (76.9, 21.4, "c"), (70, 20, "c")); S.put("hair/mid", crown)
    S.tint("hair/deep", A((55.0, 12.6, "c"), (62.0, 13.4), (68.0, 15.0), (73.0, 17.8), (77.0, 22.0, "c"), (77, 25, "c"), (56, 19, "c")), crown)
    band = A((56.6, 13.4, "c"), (63.0, 15.7), (70.0, 17.9), (77.0, 19.7, "c"), (77.3, 22.8), (76.5, 26.1, "c"), (70.0, 23.9), (62.0, 21.1), (55.0, 18.3, "c")); S.put("shirt/light", band)
    S.tint("shirt/mid", less(band, UP(band, .3, 1.7)), band); S.tint("skin/deep", Point(P(71.6, 21.0)).buffer(1.05 * U, 32), band)
    S.pen(FOLD * .8, C((56.0, 16.0), (59.8, 17.1), (63.4, 18.0)), 0, 3, band); S.pen(FOLD * .8, C((55.6, 17.2), (57.8, 18.2), (60.0, 18.9)), 0, 2.5, band)
    for q, f in ((((56.2, 15.0, "c"), (54.2, 13.6), (52.8, 11.6, "c"), (55.0, 10.9, "c"), (56.4, 12.4), (57.6, 14.6, "c")), ((56.4, 14.4), (55.2, 13.2), (54.4, 12.0))), (((56.0, 15.6, "c"), (52.8, 16.6), (50.4, 18.8, "c"), (51.8, 20.8, "c"), (54.0, 19.2), (56.6, 17.8, "c")), ((55.2, 17.0), (53.4, 18.0), (52.2, 19.2)))):
        g = S.put("shirt/mid", A(*q), IN); S.pen(FOLD * .8, C(*f), 0, 1.8, g)
    S.put("shirt/light", A((55.5, 14.2), (57.0, 13.7), (58.0, 14.6), (57.6, 17.0), (56.4, 18.4), (54.9, 17.9), (54.7, 16.0)), IN)
    # ---------------- what he looks like: lids lowered to his hands, brow, nose, a closed mouth
    Q = lambda *p: C(*[(x - 1.55, y - .35, *r) for x, y, *r in p])
    S.tint("skin/light", clean(Polygon(np.r_[Q((66.8, 31.4), (69.0, 31.2), (71.2, 32.6), (71.2, 33.8), (69.4, 33.9), (67.8, 32.9), (66.8, 31.4))])), face)
    lid = Q((65.9, 31.5), (68.2, 30.9), (70.4, 31.6), (71.9, 33.2)); iris = affinity.rotate(affinity.scale(Point(P(70.3 - 1.55, 32.8 - .35)).buffer(U, 32), .8, 1.25), -20); S.ink(less(iris, Polygon(np.r_[lid, [P(73, 28), P(64, 28)]])))
    S.pen(.92, lid, 2.4, 1.0, more=.1); S.pen(.4, Q((68.0, 33.9), (69.6, 34.5), (71.2, 34.3)), 1.2, 1.2); S.pen(1.12, Q((65.7, 28.6), (68.3, 27.7), (71.0, 28.2), (73.2, 29.5)), 3.2, 2.0, face, more=.1)
    S.pen(.6, Q((71.3, 35.7), (70.2, 36.7), (70.5, 38.2)), 1.4, 0); S.pen(.62, Q((69.3, 40.5), (67.6, 40.5), (65.3, 40.1)), 0, 2.0, tone="line"); S.pen(.45, Q((66.4, 42.3), (67.3, 42.6), (68.0, 42.4)), 1, .3)
    S.tint("skin/deep", pen(Q((69.4, 36.9), (67.4, 37.9), (66.0, 39.6), (65.4, 41.4)), .7 * U, 1.2 * U, 3 * U), face); S.tint("skin/deep", pen(Q((67.6, 35.0), (69.4, 35.4), (70.9, 34.8)), .5 * U, 1.4 * U, 1.2 * U), face)
    # ---------------- near sleeve
    sl = A((39.8, 36.7, "c"), (35.6, 37.9), (31.4, 40.6), (27.8, 44.4), (25.0, 49.0), (22.6, 54.6), (20.4, 61.0), (18.9, 67.0), (18.2, 73.6, "c"), (21.6, 71.8), (25.4, 70.7), (28.8, 70.9), (31.8, 72.4), (35.2, 75.8, "c"), (35.7, 70.6), (36.4, 65.4), (37.6, 60.8), (39.8, 55.6), (42.6, 51.4), (43.8, 47.8), (42.6, 42.0)); S.put("shirt/mid", sl)
    S.hide(pen(C((40.6, 37.6), (42.6, 42.0), (43.8, 47.8), (43.7, 52.0)), 2.6 * U, more=0)); S.hide(A((36.9, 74.6, "c"), (34.6, 74.4, "c"), (34.0, 66.0, "c"), (36.0, 58.0, "c"), (40.0, 50.0, "c"), (46.0, 48, "c"), (45.0, 52.0, "c"), (39.4, 60.0, "c")))
    S.ink(both(apl, A((38, 34.8, "c"), (46, 34.8, "c"), (46, 60, "c"), (37.0, 72.6, "c"), (36.4, 69.6, "c"), (41.0, 60.0, "c"))))       # the seam comes out of the cloth, the strap keeps its line
    S.pen(OUT * .95, C((40.2, 53.4), (38.4, 58.0), (36.9, 63.4), (35.9, 69.0), (35.1, 75.3)), 8, 0, more=.1)
    S.tint("shirt/light", A((41.0, 34.0, "c"), (34.0, 36.0), (27.0, 41.0), (21.0, 54.0), (21.4, 58.0, "c"), (25.2, 51.0), (29.4, 45.6), (34.2, 42.0), (38.4, 40.4), (42.6, 40.2, "c")), sl)
    S.tint("shirt/deep", A((17.6, 69.6, "c"), (22.0, 67.8), (27.0, 67.2), (31.2, 68.6), (33.6, 70.6), (34.4, 66.0), (35.6, 61.6), (37.6, 57.0), (39.8, 53.6, "c"), (42, 56, "c"), (38, 78, "c"), (17, 78, "c")), sl)
    S.tint("shirt/deep", pen(C((37.2, 46.4), (37.5, 51.0), (36.6, 56.4)), 1.7 * U, 5 * U, 5 * U), sl)
    S.pen(FOLD, C((24.0, 63.8), (27.6, 64.6), (31.2, 67.2)), 4, 3.4, sl); S.pen(FOLD, C((22.8, 58.0), (24.6, 58.6), (26.4, 59.8)), 0, 3, sl)
    # ---------------- a bowl of noodles; his far hand holds it from behind
    nd = A((71.0, 85.6, "c"), (73.0, 82.7), (76.6, 81.1), (80.8, 80.9), (84.8, 82.3), (87.4, 85.6, "c")); S.put("shirt/light", nd, IN); S.tint("shirt/mid", A((70, 87, "c"), (71, 80, "c"), (74.4, 82.0), (77.0, 84.0), (81.0, 85.4), (84, 87, "c")), nd)
    for q in (((81.0, 84.9), (82.6, 83.2), (85.0, 83.2)), ((80.6, 82.6), (82.0, 82.0), (83.6, 82.3))): S.pen(.55, C(*q), 1.8, 1.8, nd)
    bowl = A((70.0, 84.8, "c"), (88.4, 84.8, "c"), (87.6, 87.4), (85.4, 89.9), (83.0, 91.2, "c"), (83.0, 96, "c"), (75.4, 96, "c"), (75.4, 91.2, "c"), (73.0, 89.9), (70.8, 87.4)); S.put("shirt/light", bowl)
    S.tint("shirt/mid", A((69, 86.4, "c"), (74.6, 87.0), (78.6, 88.6), (81.4, 90.6), (84, 91.2, "c"), (84, 97, "c"), (69, 97, "c")), bowl); S.pen(.55, C((70.6, 86.8), (79.2, 87.3), (87.8, 86.8)), .6, .6, bowl)
    return S.cut(GROUND)

def arm():
    """The working arm by itself: it lies over everything else and has a bend of its own. tones: deep, mid = skin, light = wood, line = ink"""
    S = Sheet()
    for a, b in (((41.4, 73.6), (78.2, 83.7)), ((42.0, 71.2), (78.8, 82.6))): S.put("light", tube(B(a, b), R((0, .66), (.6, .56), (1, .3))), .5, more=.15)
    hem = outline(A((18.2, 73.6, "c"), (21.6, 71.8), (25.4, 70.7), (28.8, 70.9), (31.8, 72.4), (35.2, 75.8, "c"), (30, 60, "c"), (20, 60, "c")), OUT * U); above = A((17.6, 73.7, "c"), (18.2, 73.6, "c"), (21.6, 71.8), (25.4, 70.7), (28.8, 70.9), (31.8, 72.4), (35.2, 75.8, "c"), (35.6, 75.8, "c"), (40, 60, "c"), (10, 60, "c"))
    fore = A((20.3, 72.6, "c"), (28, 68, "c"), (35.2, 75.2, "c"), (39.2, 77.5), (43.6, 78.9), (47.4, 79.2), (50.6, 78.6), (53.8, 77.6), (57.2, 77.3), (59.6, 78.6), (61.4, 82.0), (60.6, 86.0), (58.2, 88.4), (54.8, 87.8), (51.2, 86.3), (47.4, 85.3), (43.0, 85.7), (36.0, 86.4), (28.0, 86.2), (22.7, 84.9), (20.6, 80.6))
    one, _ = limb(B((57.6, 79.2), (63.8, 76.5), (67.6, 77.4), (70.0, 79.4), bend=2.4), R((0, 1.9), (.5, 1.75), (.8, 1.45), (1, 1.1)))
    two, way2 = limb(B((58.0, 81.9), (65.0, 80.7), (68.2, 82.2), (69.2, 84.6), bend=2.4), R((0, 1.95), (.5, 1.85), (.8, 1.5), (1, 1.15)))
    three = C((57.0, 83.0), (61.6, 82.9), (64.9, 84.4), (66.0, 86.8), (64.6, 88.9), (61.6, 89.6)); four = C((55.4, 86.0), (59.4, 86.0), (62.6, 87.3), (63.6, 89.4), (61.9, 91.2), (58.4, 91.1), (54.8, 88.9), (51.4, 86.5), (47.4, 85.3), (43.0, 85.7))
    hand = fill(join(fore, one, A((52, 82, "c"), (58, 83.0, "c"), (61.0, 84.0), (62.4, 86.4), (60.6, 89.4), (56.6, 89.4), (51.6, 86.6, "c"))), .8 * U); t3 = clean(Polygon(three)); t4 = clean(Polygon(np.r_[four, [P(51.6, 85), P(54, 84.6)]]))
    S.put("mid", hand, OUT); S.tint("deep", less(one, UP(one, .4, 1.2)).difference(fore), one)
    S.c.append(("mid", two)); S.hide(two); S.pen(IN, way2, 6, 3); S.tint("deep", less(two, UP(two, .4, 1.3)).difference(fore), two)
    S.c.append(("mid", t3)); S.hide(t3); S.pen(IN, three, 5, 0); S.c.append(("mid", t4)); S.hide(t4); S.pen(IN * 1.05, four, 5, 6)
    S.tint("deep", A((19, 79, "c"), (22.4, 82.2), (28.0, 83.8), (35.0, 83.9), (42.0, 83.2), (47.6, 82.7), (52.4, 84.2), (57.0, 87.4), (61.0, 89.2), (64.4, 89.4, "c"), (64, 94, "c"), (19, 94, "c")), join(hand, t4))
    S.tint("deep", A((60.6, 87.0, "c"), (63.0, 86.9), (66.8, 87.4, "c"), (66, 90, "c"), (62, 90, "c")), less(t3, t4))
    S.pen(.6, C((55.0, 89.0), (57.2, 88.4), (59.8, 89.0)), 0, 2.2, tone="line")
    S.tint("deep", A((18, 66, "c"), (38, 66, "c"), (37.4, 78.0, "c"), (32.6, 74.9), (28.8, 73.2), (25.2, 73.1), (20.4, 75.6, "c")), fore)
    S.pen(.5, C((49.0, 80.8), (49.5, 82.3), (49.0, 83.9)), 1.2, 1.2, tone="line")
    keep = less(GROUND, above.buffer(-.0)); S.c = [(t, both(g, keep)) for t, g in S.c]; S.l = [(t, both(g, keep)) for t, g in S.l]
    return S

INKS = {"shirt/deep": "#bd865b", "shirt/mid": "#deab6f", "shirt/light": "#f4d3a2", "skin/deep": "#a4583a", "skin/mid": "#c8764a", "skin/light": "#e0905c", "apron/deep": "#463b2e", "apron/mid": "#5d503d", "apron/light": "#786b52", "hair/deep": "#26201d", "hair/mid": "#5a3d29",
        "arm/deep": "#a4583a", "arm/mid": "#c8764a", "arm/light": "#eec688", "line": "#24170c", "trace": "#4b3423"}
def look(img, x, z0, H, tol=.0002, T=None):
    if T is None: S, W = cook(), arm(); T = cut(S.c, tol=tol), S.lines(tol), cut(W.c, tol=tol), cut(W.l, tol=tol)
    for k, v in T[0].items(): paint(img, {"deep": rings({"deep": v})["deep"]}, {"deep": [INKS[k], 1]}, x, z0, H)
    paint(img, {**rings(T[1]), "light": rings({"light": T[1].get("trace", [])})["light"]}, {"line": [INKS["line"], 1], "light": [INKS["trace"], 1]}, x, z0, H)
    for k, v in T[2].items(): paint(img, {"deep": rings({"deep": v})["deep"]}, {"deep": [INKS["arm/" + k], 1]}, x, z0, H)
    paint(img, rings(T[3]), {"line": [INKS["line"], 1]}, x, z0, H); return T

MID = "Same middle and same height as the other cook files: put cook_shirt, cook_apron, cook_skin, cook_lines, cook_arm over each other in this order at the same x, z and high; z 0 is the counter's edge."
NOD = dict(what="head", at=[round(v, 4) for v in P(53.5, 38.0)], way=[1, 1], long=round(15 * U, 4), degrees=1.8, seconds=7.4, late=0.0)
WORK = [dict(what="forearm", at=[round(v, 4) for v in P(29.0, 79.0)], way=[1, -.12], long=round(30 * U, 4), degrees=2.0, seconds=3.1, late=0.0), dict(what="hand", at=[round(v, 4) for v in P(48.5, 82.4)], way=[1, -.1], long=round(12 * U, 4), degrees=1.6, seconds=3.1, late=-.12)]
def files(T):
    """The parts, each running on a little under the ones that are drawn after it, so that no seam shows between two files."""
    order = ["shirt", "apron", "skin", "hair"]; own = {f: {k.split("/")[1]: shapely.union_all(v) for k, v in T[0].items() if k.startswith(f + "/")} for f in order}; out = {}
    ink_ = shapely.union_all(T[1]["line"] + T[1]["trace"])
    for i, f in enumerate(order[:3]):
        before = [g for q in order[:i] for g in own[q].values()]; vis = [(t, g) for t, g in own[f].items()]
        L = [(t, g.buffer(.4 * U, 8)) for t, g in vis] + [(None, less(shapely.union_all(before), ink_))] * bool(before) + vis; air = less(shapely.union_all([g for q in order for g in own[q].values()] + [ink_]).envelope.buffer(.1), *[g for q in order for g in own[q].values()], ink_)
        out[f] = cut(L + [(None, air)], tol=.00012)
    out["lines"] = cut([("deep", own["hair"]["deep"]), ("mid", own["hair"]["mid"]), ("light", shapely.union_all(T[1]["trace"])), ("line", shapely.union_all(T[1]["line"]))], tol=.00006); return out
ROWS = {"shirt": {"deep": INKS["shirt/deep"], "mid": INKS["shirt/mid"], "light": INKS["shirt/light"]}, "apron": {"deep": INKS["apron/deep"], "mid": INKS["apron/mid"], "light": INKS["apron/light"]}, "skin": {"deep": INKS["skin/deep"], "mid": INKS["skin/mid"], "light": INKS["skin/light"]},
        "lines": {"deep": INKS["hair/deep"], "mid": INKS["hair/mid"], "light": INKS["trace"], "line": INKS["line"]}, "arm": {"deep": INKS["arm/deep"], "mid": INKS["arm/mid"], "light": INKS["arm/light"], "line": INKS["line"]}}
WHAT = {"shirt": "his white shirt, the head cloth, a bowl of noodles and a folded cloth on the counter", "apron": "his apron with its bow", "skin": "face, neck, far arm", "lines": "all ink (line the dark, light the brown one for folds) and his hair (deep, mid)", "arm": "the working arm with the long chopsticks, over everything else; it bends at the elbow and the wrist"}
def build():
    S, W = cook(), arm(); T = [cut(S.c, tol=.00008), S.lines(.00013)]; F = files(T); F["arm"] = cut([(t, g) for t, g in W.c] + [(t, g) for t, g in W.l if t], tol=.00012) if False else join_arm(W)
    for f, t in F.items():
        hue = ", ".join(f"{k} {v}" for k, v in ROWS[f].items()); save("cook_" + f, f"The cook of the old town (oldtown.png, x 0.085 to 0.125): {WHAT[f]}. {MID} Colours: {hue}.", tones=t, bends=WORK if f == "arm" else [] if f == "apron" else [NOD])
def lifted(g, share=.8):
    """The arm drawn a little higher, so that at its lowest the hand just comes to the counter."""
    from figure import bend
    up = [dict(b, late=0.0, seconds=4.0, degrees=b["degrees"] * share) for b in WORK]; return shapely.transform(shapely.segmentize(g, .01), lambda q: bend(q, up, 1.0))
def join_arm(W):
    """Colours and ink of the arm as one set of tones."""
    W.c = [(t, lifted(g)) for t, g in W.c if not g.is_empty]; W.l = [("line" if t else t, lifted(g)) for t, g in W.l if not g.is_empty]
    c = cut(W.c, tol=.00008); l = cut(W.l, tol=.00008); return cut([(t, g) for t, v in c.items() for g in v] + [("line", g) for g in l["line"]], tol=.0001)
def show(img, x, z0, H, t=0.0, col=ROWS):
    """The finished files over each other, as the game puts them."""
    for f in ("shirt", "apron", "skin", "lines", "arm"): paint(img, shapes(load("cook_" + f), 0, t), {k: [v, 1] for k, v in col[f].items()}, x, z0, H)
    return img

def compare(out, T=None, k=11):
    """His picture and ours at the same size, and our lines laid over his picture."""
    x0, y0, w, h = 134 - 6, 621 + 4, 100, 92; his = part("oldtown", x0 / 1672, (x0 + w) / 1672, y0 / 941, (y0 + h) / 941, k)[:h * k, :w * k]
    X, Z, H = (134 + XM - x0) * k, (621 + YF - y0) * k, 82 * k; ours = page(w * k, h * k, "#3a2f20"); show(ours, X, Z, H); ours[int(Z):] = rgb("#c9953e")
    over = his * .75 + 60; a = dict(line=["#00a0ff", .85])
    for f in ("lines", "arm"): paint(over, shapes(load("cook_" + f)), a, X, Z, H)
    beside([his, ours, over], out)
def place(out, k=5):
    """Ours put into his picture at its true size (then shown k times as large), beside his."""
    i = cv2.cvtColor(cv2.imread(LOC + "oldtown.png"), cv2.COLOR_BGR2RGB).astype(np.float32); x0, y0, w, h = 50, 602, 235, 140; his = i[y0:y0 + h, x0:x0 + w].copy(); m = i.copy()
    X, Z = 134 + XM, 621 + YF; wall = m[640:700, 128:140].reshape(-1, 3).mean(0); m[633:713, 133:214] = np.array([58, 47, 31]); m[629:634, 185:214] = np.array([58, 47, 31]); keep = i[713:].copy(); show(m, X, Z, 82); m[713:] = keep
    big = lambda c: cv2.resize(np.clip(c, 0, 255), None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC); beside([big(his), big(m[y0:y0 + h, x0:x0 + w])], out)

if __name__ == "__main__":
    img = page(1500, 1400, "#3a2f20"); T = look(img, 690, 1350, 1300); write(HERE + "/work/k0.png", img); print([count(t) for t in T])
    img = page(1500, 1050, "#3a2f20"); look(img, 150, 1020, 2600, T=T); write(HERE + "/work/k1.png", img); img = page(1300, 1200, "#3a2f20"); look(img, 100, 2650, 2600, T=T); write(HERE + "/work/k2.png", img)
    if "write" in sys.argv:
        build(); img = page(1700, 1560, "#3a2f20"); img[1500:] = rgb("#c9953e"); show(img, 760, 1500, 1400); write(HERE + "/show_cook.png", img); compare(HERE + "/compare_cook.png"); place(HERE + "/compare_cook_place.png")
        im = [page(620, 640, "#3a2f20") for _ in range(4)]; [show(q, 270, 620, 560, t=v) for q, v in zip(im, (.8, 1.6, 2.4, 5.5))]; beside(im, HERE + "/work/k_times.png")
