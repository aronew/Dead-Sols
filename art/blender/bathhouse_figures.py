"""The drawings of the bath house. python3 art/blender/bathhouse_figures.py writes art/source/holo/bathhouse_*.json (needs shapely).

The tiger who takes a bath has the head and the back of the tiger of the roofs (tiger.json). The cat in the tub lies exactly as he does, and both move as one."""
import json
import math
import os
import sys

sys.path = [q for q in sys.path if os.path.abspath(q or ".") != os.path.dirname(os.path.abspath(__file__))]      # a file here is called platform.py

import shapely
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.append(f"{ROOT}/art/ink")
import figures as ink_figures                                              # what makes the triangles of the game out of these files
HOLO = f"{ROOT}/art/source/holo"


def polys(g):
    return [q for q in (g.geoms if hasattr(g, "geoms") else [g]) if isinstance(q, Polygon) and q.area > 2e-6]


def shapes(g, digits=5):
    ring = lambda c: [[round(x, digits), round(z, digits)] for x, z in c.coords[:-1]]
    return [[ring(q.exterior)] + [ring(h) for h in q.interiors] for q in polys(shapely.set_precision(g, 10 ** -digits)) if q.area > 1e-5]


def load(name):
    f = json.load(open(f"{HOLO}/{name}.json"))
    return f, {t: [Polygon(s[0], s[1:]).buffer(0) for s in q] for t, q in f["tones"].items()}


def save(name, about, tones, **more):
    d = {"about": about, "kind": "flat", "tones": {t: [s for g in tones.get(t, []) for s in shapes(g)] for t in ("deep", "mid", "light", "line")}, "bends": [], "rings": [], "foot": 0}
    d.update(more)
    json.dump(d, open(f"{HOLO}/{name}.json", "w"), separators=(",", ":"))
    print(name, sum(len(v) for v in d["tones"].values()), "shapes")


# ================================================================== people, drawn here point by point. Measures in cells
def curve(pts, n=6):
    """A closed smooth outline through the given points."""
    m, out = len(pts), []
    for i in range(m):
        a, b, c, d = (pts[(i + k) % m] for k in (-1, 0, 1, 2))
        for j in range(n):
            t = j / n
            out.append(tuple(0.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3) for k in (0, 1)))
    return Polygon(out).buffer(0)


def oval(x, z, a, b, turn=0.0):
    return affinity.rotate(affinity.translate(affinity.scale(Point(0, 0).buffer(1, 12), a, b), x, z), turn)


def bar(pts, w0, w1=None, n=5):
    """A limb: round at both ends, along a line, w0 to w1 wide."""
    w1 = w0 if w1 is None else w1; m = len(pts); q = []
    for i in range(m - 1):
        for j in range(n):
            t = (i + j / n) / (m - 1); a, b = pts[i], pts[i + 1]; q.append(Point(a[0] + (b[0] - a[0]) * j / n, a[1] + (b[1] - a[1]) * j / n).buffer((w0 + (w1 - w0) * t) / 2, 8))
    q.append(Point(*pts[-1]).buffer(w1 / 2, 8))
    return unary_union([unary_union([u, v]).convex_hull for u, v in zip(q, q[1:])])


def line(*pts, w=0.02):
    return LineString(pts).buffer(w / 2, 3, cap_style="round")


class Sheet:
    """Shapes laid over each other, the last one on top; what is hidden is cut away, so the file holds no two shapes at one spot.
    Every shape belongs to a family (skin, coat, steel): each becomes a file of its own, all of them for the same place."""

    def __init__(self, ink=0.022):
        self.all, self.ink = [], ink

    def put(self, family, tone, g, edge=True, inside=None, ink=None):
        """inside: only where this shape is, for shade and light on it. ink: the line round it is so wide, for small things.
        What comes back is the shape inside its line, so that nothing laid into it covers the line."""
        ink = ink or self.ink
        g = g if inside is None else g.intersection(inside)
        for q in self.all:
            q[2] = q[2].difference(g)
        self.all.append([family, tone, g])
        if edge and inside is None:
            rim = g.buffer(0.001).difference(g.buffer(-ink))
            for q in self.all:
                q[2] = q[2].difference(rim)
            self.all.append([family, "line", rim]); g = g.buffer(-ink)
        return g

    def ink_line(self, family, *pts, w=None, inside=None):
        g = line(*pts, w=w or self.ink * 0.8)
        g = g if inside is None else g.intersection(inside)
        for q in self.all:
            q[2] = q[2].difference(g)
        self.all.append([family, "line", g])

    def save(self, name, about, high=None, bends=(), cut=True, fine=0.0034):
        """high: what moves with the bends of the bath is cut off at the water and measured by its height, as finish() does it."""
        big = lambda g: affinity.scale(g.intersection(OVER) if cut else g, 1 / high, 1 / high, origin=(0, 0)) if high else g
        more = dict(bends=[dict(b, at=[v / high for v in b["at"]], long=b["long"] / high) for b in bends], mist=0, net=0) if high else {}
        for f in dict.fromkeys(q[0] for q in self.all):
            lines = unary_union([s for g, t, s in self.all if g == f and t == "line"]).buffer(0.004)
            for much in range(12):                                          # a hair so thin that no triangle fits into it stops the build: then all of it a little coarser
                T = {}; k = fine * 1.06 ** much
                for g, t, s in self.all:
                    if g == f:
                        s = s.simplify(k).buffer(-0.0022, 1).buffer(0.0022, 1).simplify(k * 0.5)
                        T.setdefault(t, []).extend(big(q) for q in polys(s) if q.area > 1.2e-4 and (t == "line" or q.difference(lines).area > 1.5e-4))
                save(f"{name}_{f}", about, T, **more)
                if bends or all(len(u) for h in ink_figures.shapes(ink_figures.read(f"{name}_{f}"), False, None, ()).values() for u in h.uv):
                    break


def steel_arm(S, a, b, c, w=0.23, open_=True, fam="steel"):
    """An arm of steel from the shoulder a over the elbow b to the wrist c, its plate on the lower arm taken off."""
    up = S.put(fam, "mid", bar([a, b], w * 1.05, w * 0.85)); S.put(fam, "light", affinity.translate(up, 0, w * 0.62), inside=up); S.put(fam, "deep", affinity.translate(up, 0, -w * 0.66), inside=up)
    lo = S.put(fam, "mid", bar([b, c], w * 0.95, w * 0.62)); S.put(fam, "light", affinity.translate(lo, 0, w * 0.60), inside=lo); S.put(fam, "deep", affinity.translate(lo, 0, -w * 0.58), inside=lo)
    if open_:
        m = lambda t, h: (b[0] + (c[0] - b[0]) * t, b[1] + (c[1] - b[1]) * t + h)
        S.put(fam, "deep", Polygon([m(0.22, -0.045), m(0.80, -0.035), m(0.80, 0.05), m(0.22, 0.065)]))
        for h in (-0.020, 0.036):
            S.put("wire", "mid" if h > 0 else "light", line(m(0.24, h), m(0.5, h + 0.012), m(0.78, h), w=0.022), edge=False)
    for q, k in ((a, 0.72), (b, 0.52), (c, 0.40)):
        j = S.put(fam, "deep", oval(*q, w * k, w * k)); S.put(fam, "light", oval(q[0] - w * 0.08, q[1] + w * 0.08, w * k * 0.42, w * k * 0.42))


def bather():
    """He sits in the hot water, his back towards us, his head turned to what stands in the steam. Of his right arm only a stump in a socket of steel is his own."""
    S = Sheet(0.020)
    # his own left arm hangs in the water
    arm = S.put("skin", "mid", curve([(-0.36, 1.02), (-0.50, 1.03), (-0.61, 0.93), (-0.655, 0.74), (-0.645, 0.50), (-0.655, 0.28), (-0.64, 0.10), (-0.65, -0.08), (-0.47, -0.08), (-0.47, 0.14), (-0.455, 0.36), (-0.44, 0.60), (-0.38, 0.80)]))
    S.put("skin", "deep", curve([(-0.60, 1.06), (-0.545, 0.92), (-0.565, 0.74), (-0.545, 0.55), (-0.575, 0.38), (-0.56, 0.14), (-0.57, -0.1), (-0.8, -0.1), (-0.8, 1.0)]), inside=arm)
    back = S.put("skin", "mid", curve([(-0.335, -0.08), (-0.335, 0.16), (-0.375, 0.38), (-0.425, 0.58), (-0.455, 0.76), (-0.470, 0.92), (-0.440, 1.015), (-0.32, 1.075), (-0.20, 1.125), (-0.125, 1.22), (0.0, 1.26), (0.13, 1.22), (0.19, 1.135), (0.31, 1.08), (0.44, 1.03), (0.535, 0.95), (0.545, 0.84), (0.50, 0.74), (0.455, 0.60), (0.40, 0.40), (0.355, 0.17), (0.35, -0.08)], 7))
    # one large shadow on the side away from the lamps; its edge runs down over the shoulder blade
    S.put("skin", "deep", curve([(-0.50, 1.00), (-0.34, 0.985), (-0.235, 0.90), (-0.17, 0.76), (-0.20, 0.64), (-0.255, 0.60), (-0.235, 0.44), (-0.175, 0.26), (-0.185, 0.08), (-0.17, -0.1), (-0.5, -0.1), (-0.6, 0.6)], 7), inside=back)
    S.put("skin", "mid", curve([(-0.40, 0.90), (-0.30, 0.86), (-0.25, 0.77), (-0.29, 0.70), (-0.36, 0.72), (-0.41, 0.80)]), inside=back)      # the blade itself stands out of it again
    S.put("skin", "deep", curve([(0.115, 0.98), (0.145, 0.84), (0.135, 0.70), (0.19, 0.60), (0.29, 0.575), (0.36, 0.62), (0.28, 0.635), (0.215, 0.69), (0.205, 0.82), (0.165, 0.96)]), inside=back)
    A, R = ribbon([(0.000, 1.07), (0.012, 0.84), (0.002, 0.56), (0.010, 0.30), (0.004, 0.03)], lambda t: 0.003 + 0.0125 * math.sin(math.pi * min(1, 0.15 + t))); S.put("skin", "deep", Polygon(A + R[::-1]).buffer(0), inside=back)
    S.put("skin", "light", curve([(0.145, 1.20), (0.215, 1.10), (0.33, 1.045), (0.45, 0.99), (0.505, 0.90), (0.50, 0.80), (0.60, 0.82), (0.58, 1.02), (0.36, 1.12), (0.2, 1.2)]), inside=back)
    S.put("skin", "light", curve([(0.455, 0.62), (0.385, 0.56), (0.335, 0.40), (0.305, 0.22), (0.315, 0.02), (0.42, 0.02), (0.46, 0.4)]), inside=back)
    S.ink_line("skin", (0.385, 0.335), (0.325, 0.315), (0.285, 0.325), w=0.013); S.ink_line("skin", (0.14, 0.12), (0.10, 0.09), w=0.013); S.ink_line("skin", (-0.115, 0.13), (-0.075, 0.10), w=0.013); S.ink_line("skin", (-0.462, 0.80), (-0.452, 0.60), (-0.405, 0.44), w=0.017)
    # the head: one sees it from behind and a little from the side, the cheek and the tip of the nose just come past the ear
    S.put("skin", "deep", Polygon(at_the_rim([(-0.128, 1.20), (-0.12, 1.29), (0.02, 1.27), (0.125, 1.26), (0.13, 1.20), (0.05, 1.165), (-0.06, 1.15)], 5)).buffer(0), edge=False)
    head = S.put("skin", "mid", curve([(0.105, 1.255), (0.185, 1.34), (0.212, 1.47), (0.180, 1.60), (0.08, 1.695), (-0.06, 1.705), (-0.165, 1.64), (-0.203, 1.565), (-0.214, 1.510), (-0.204, 1.468), (-0.222, 1.430), (-0.240, 1.398), (-0.224, 1.376), (-0.209, 1.345), (-0.198, 1.285), (-0.155, 1.235), (-0.09, 1.228), (-0.01, 1.255)], 7))
    S.put("skin", "deep", curve([(-0.13, 1.40), (-0.155, 1.31), (-0.215, 1.27), (-0.15, 1.20), (-0.02, 1.22), (0.02, 1.34), (-0.06, 1.36)]), inside=head)
    hair = S.put("hair", "deep", curve([(-0.178, 1.60), (-0.146, 1.545), (-0.150, 1.475), (-0.126, 1.415), (-0.112, 1.475), (-0.070, 1.510), (-0.028, 1.480), (-0.018, 1.405), (-0.036, 1.335), (-0.018, 1.262), (0.022, 1.298), (0.046, 1.232), (0.082, 1.285), (0.128, 1.240), (0.235, 1.34), (0.26, 1.60), (0.10, 1.76), (-0.10, 1.76)], 6), inside=head)
    for q in (((0.060, 1.60), (0.125, 1.53), (0.140, 1.42), (0.158, 1.43), (0.150, 1.55), (0.078, 1.625)), ((0.010, 1.55), (0.062, 1.47), (0.070, 1.37), (0.086, 1.38), (0.082, 1.49), (0.030, 1.57)), ((0.165, 1.56), (0.190, 1.47), (0.182, 1.38), (0.196, 1.40), (0.204, 1.49), (0.180, 1.57))):
        S.put("hair", "mid", curve(q, 4), inside=hair)
    ear = S.put("skin", "mid", curve([(-0.094, 1.362), (-0.116, 1.410), (-0.112, 1.462), (-0.074, 1.486), (-0.038, 1.462), (-0.040, 1.418), (-0.062, 1.390), (-0.070, 1.360)], 5), ink=0.012); S.put("skin", "deep", curve([(-0.088, 1.395), (-0.096, 1.440), (-0.070, 1.462), (-0.054, 1.440), (-0.072, 1.420)], 4), inside=ear)
    S.ink_line("skin", (-0.200, 1.482), (-0.180, 1.476), (-0.168, 1.462), w=0.012)
    # the towel: folded to a flat packet, its layers show at the right, one corner has slipped down over his hair
    flap = S.put("towel", "deep", Polygon([(0.085, 1.700), (0.215, 1.690), (0.262, 1.570), (0.215, 1.545), (0.120, 1.640)]).buffer(0.008, 2), ink=0.015)
    pack = S.put("towel", "mid", curve([(-0.225, 1.672), (-0.05, 1.680), (0.10, 1.690), (0.222, 1.676), (0.240, 1.720), (0.236, 1.800), (0.218, 1.826), (0.08, 1.835), (-0.08, 1.824), (-0.222, 1.812), (-0.236, 1.742)], 4), ink=0.016)
    S.put("towel", "deep", Polygon([(-0.3, 1.60), (0.3, 1.60), (0.3, 1.712), (0.0, 1.716), (-0.3, 1.702)]), inside=pack)
    S.ink_line("towel", (-0.20, 1.752), (0.02, 1.764), (0.226, 1.756), w=0.011, inside=pack)
    for u in (-0.135, -0.095):
        S.ink_line("band", (u, 1.60), (u + 0.004, 1.90), w=0.020, inside=pack)
    # the arm of steel, from the socket in his shoulder to the finger tips
    sock = S.put("steel", "deep", affinity.rotate(Polygon(curve([(0.455, 0.745), (0.560, 0.745), (0.600, 0.780), (0.600, 0.985), (0.560, 1.020), (0.455, 1.020)], 3)), 4)); S.put("steel", "mid", affinity.translate(sock, 0.0, 0.10), inside=sock); S.put("steel", "light", affinity.translate(sock, 0.0, 0.215), inside=sock); S.ink_line("steel", (0.508, 0.76), (0.498, 1.005), w=0.013)
    for v in (0.80, 0.88, 0.96):
        S.put("steel", "light", oval(0.476, v, 0.012, 0.012), edge=False)
    up = S.put("steel", "mid", curve([(0.590, 0.800), (0.700, 0.762), (0.830, 0.768), (0.925, 0.800), (0.930, 0.900), (0.840, 0.945), (0.700, 0.985), (0.595, 0.965)], 5)); S.put("steel", "deep", curve([(0.57, 0.84), (0.70, 0.815), (0.83, 0.815), (0.95, 0.842), (0.95, 0.72), (0.57, 0.72)], 5), inside=up); S.put("steel", "light", curve([(0.60, 0.925), (0.70, 0.942), (0.83, 0.905), (0.90, 0.882), (0.90, 0.905), (0.84, 0.950), (0.70, 0.975), (0.60, 0.955)], 4), inside=up); S.ink_line("steel", (0.735, 0.77), (0.728, 0.972), w=0.013)
    lo = S.put("steel", "mid", curve([(0.930, 0.792), (1.010, 0.766), (1.110, 0.782), (1.215, 0.818), (1.290, 0.826), (1.290, 0.896), (1.215, 0.912), (1.110, 0.952), (1.010, 0.962), (0.930, 0.922)], 5)); S.put("steel", "deep", curve([(0.90, 0.826), (1.01, 0.806), (1.11, 0.816), (1.22, 0.845), (1.31, 0.850), (1.31, 0.76), (0.90, 0.72)], 5), inside=lo)
    S.put("steel", "deep", Polygon([(1.035, 0.842), (1.205, 0.856), (1.205, 0.900), (1.035, 0.930)])); S.put("wire", "mid", LineString(at_the_rim([(1.04, 0.895), (1.09, 0.915), (1.15, 0.880), (1.20, 0.886)], 4)).buffer(0.0095), edge=False); S.put("wire", "light", LineString(at_the_rim([(1.04, 0.868), (1.10, 0.872), (1.16, 0.866), (1.20, 0.870)], 4)).buffer(0.0075), edge=False)
    lid = S.put("steel", "light", Polygon([(1.030, 0.934), (1.200, 0.904), (1.172, 0.965), (1.010, 0.998)]), ink=0.011)      # its little door stands open
    cuff = S.put("steel", "deep", Polygon([(1.285, 0.812), (1.325, 0.814), (1.325, 0.910), (1.285, 0.908)]).buffer(0.004), ink=0.010); S.put("steel", "light", box(1.28, 0.878, 1.33, 0.898), inside=cuff)
    elbow = S.put("steel", "deep", oval(0.932, 0.858, 0.088, 0.088)); S.put("steel", "mid", oval(0.932, 0.858, 0.056, 0.056), ink=0.012); S.put("steel", "light", oval(0.922, 0.870, 0.024, 0.024), edge=False)
    # the hand lies open: palm, thumb, four fingers of two joints each
    for (a, b, c) in (((1.395, 0.842), (1.475, 0.846), (1.525, 0.822)), ((1.405, 0.862), (1.490, 0.876), (1.548, 0.858)), ((1.400, 0.884), (1.485, 0.908), (1.542, 0.902))):
        S.put("steel", "mid", bar([a, b], 0.042, 0.036), ink=0.009); S.put("steel", "light", bar([b, c], 0.034, 0.026), ink=0.009)
    palm = S.put("steel", "mid", curve([(1.325, 0.828), (1.380, 0.820), (1.425, 0.838), (1.432, 0.880), (1.400, 0.908), (1.325, 0.900)], 4), ink=0.012); S.put("steel", "deep", box(1.3, 0.80, 1.5, 0.848), inside=palm)
    S.put("steel", "mid", bar([(1.360, 0.895), (1.398, 0.942)], 0.044, 0.038), ink=0.009); S.put("steel", "light", bar([(1.398, 0.942), (1.448, 0.958)], 0.036, 0.028), ink=0.009)
    S.save("bathhouse_bather", "The man in the bath who has his steel arm mended (z 0: the water). Lay the files over each other at one spot.")


def mender():
    """She kneels on the tiles beside him, a lens on a strap before her eye: one hand holds the arm, the other turns a screw in it. Faces left. z 0: the floor."""
    S = Sheet(0.020)
    # the arm behind her body: it holds the steel arm down
    far = S.put("coat", "deep", curve([(-0.10, 0.90), (-0.27, 0.80), (-0.42, 0.62), (-0.515, 0.515), (-0.455, 0.420), (-0.34, 0.47), (-0.18, 0.58), (-0.02, 0.70)], 5)); S.put("coat", "mid", curve([(-0.12, 0.93), (-0.29, 0.82), (-0.46, 0.63), (-0.54, 0.52), (-0.51, 0.49), (-0.40, 0.58), (-0.26, 0.72), (-0.10, 0.83)], 5), inside=far)
    wrist = S.put("skin", "deep", curve([(-0.500, 0.500), (-0.620, 0.375), (-0.690, 0.320), (-0.640, 0.262), (-0.560, 0.315), (-0.450, 0.430)], 4)); S.put("skin", "mid", curve([(-0.53, 0.52), (-0.64, 0.40), (-0.71, 0.33), (-0.675, 0.305), (-0.59, 0.37), (-0.48, 0.47)], 4), inside=wrist)
    for q in (((-0.760, 0.285), (-0.815, 0.235), (-0.822, 0.175)), ((-0.728, 0.262), (-0.772, 0.205), (-0.772, 0.150)), ((-0.695, 0.250), (-0.728, 0.190), (-0.722, 0.142))):
        S.put("skin", "mid", bar(q, 0.046, 0.034), ink=0.009)
    S.put("skin", "mid", curve([(-0.640, 0.350), (-0.715, 0.335), (-0.780, 0.305), (-0.785, 0.262), (-0.735, 0.235), (-0.672, 0.232), (-0.618, 0.285)], 4), ink=0.012); S.put("skin", "mid", bar([(-0.655, 0.272), (-0.668, 0.215), (-0.690, 0.175)], 0.044, 0.034), ink=0.009)
    # she sits on her heels: foot, lower leg, thigh
    foot = S.put("sock", "mid", curve([(0.40, 0.005), (0.62, 0.0), (0.735, 0.025), (0.745, 0.075), (0.66, 0.115), (0.52, 0.165), (0.40, 0.15)], 5)); S.put("sock", "deep", box(0.3, -0.05, 0.9, 0.055), inside=foot)
    shin = S.put("trousers", "mid", curve([(-0.30, 0.03), (0.0, 0.0), (0.30, 0.0), (0.50, 0.02), (0.53, 0.13), (0.42, 0.22), (0.0, 0.22), (-0.28, 0.20)], 5)); S.put("trousers", "deep", curve([(-0.4, -0.05), (0.6, -0.05), (0.56, 0.14), (0.30, 0.10), (0.0, 0.11), (-0.26, 0.09)], 5), inside=shin)
    thigh = S.put("trousers", "mid", curve([(-0.345, 0.13), (-0.355, 0.24), (-0.28, 0.335), (-0.10, 0.380), (0.14, 0.42), (0.40, 0.46), (0.54, 0.34), (0.525, 0.20), (0.34, 0.155), (0.05, 0.145), (-0.20, 0.085)], 6)); S.put("trousers", "deep", curve([(-0.38, 0.12), (-0.24, 0.165), (0.05, 0.215), (0.30, 0.225), (0.56, 0.30), (0.6, 0.1), (-0.2, 0.0)], 5), inside=thigh); S.put("trousers", "light", curve([(-0.33, 0.255), (-0.26, 0.325), (-0.10, 0.366), (0.06, 0.392), (0.06, 0.358), (-0.10, 0.325), (-0.24, 0.275)], 5), inside=thigh)
    S.ink_line("trousers", (-0.235, 0.10), (-0.205, 0.17), (-0.225, 0.23), w=0.013); S.ink_line("trousers", (0.16, 0.165), (0.10, 0.225), w=0.013)
    # the neck, then her round back in the blue coat
    neck = S.put("skin", "deep", curve([(-0.185, 1.03), (-0.215, 1.15), (-0.10, 1.24), (0.045, 1.20), (0.065, 1.05), (-0.06, 0.96)], 4))
    body = S.put("coat", "mid", curve([(-0.175, 0.985), (-0.135, 1.065), (-0.02, 1.085), (0.075, 1.125), (0.205, 1.085), (0.355, 0.965), (0.470, 0.785), (0.535, 0.575), (0.545, 0.385), (0.475, 0.285), (0.27, 0.300), (0.06, 0.345), (-0.005, 0.455), (-0.045, 0.620), (-0.125, 0.790)], 7))
    S.put("coat", "deep", curve([(-0.14, 0.86), (-0.04, 0.80), (0.07, 0.66), (0.14, 0.52), (0.28, 0.43), (0.44, 0.40), (0.57, 0.43), (0.57, 0.2), (-0.05, 0.25), (-0.1, 0.5)], 6), inside=body)
    S.put("coat", "light", curve([(0.06, 1.16), (0.06, 1.095), (0.19, 1.045), (0.325, 0.930), (0.430, 0.760), (0.492, 0.575), (0.500, 0.45), (0.56, 0.44), (0.58, 0.6), (0.50, 0.82), (0.37, 1.0), (0.22, 1.12)], 6), inside=body)
    S.put("coat", "deep", curve([(0.265, 0.800), (0.345, 0.700), (0.385, 0.570), (0.400, 0.585), (0.370, 0.720), (0.290, 0.815)], 4), inside=body); S.put("coat", "deep", curve([(0.175, 0.925), (0.265, 0.865), (0.305, 0.800), (0.285, 0.870), (0.190, 0.945)], 4), inside=body)
    S.ink_line("coat", (0.03, 0.335), (0.06, 0.43), (0.04, 0.55), w=0.013)
    tie = S.put("band", "mid", curve([(-0.030, 0.525), (0.15, 0.475), (0.35, 0.460), (0.555, 0.475), (0.552, 0.535), (0.35, 0.522), (0.15, 0.540), (-0.045, 0.590)], 5)); S.put("band", "mid", curve([(0.440, 0.500), (0.475, 0.555), (0.515, 0.545), (0.500, 0.495)], 4)); S.put("band", "mid", curve([(0.455, 0.490), (0.430, 0.400), (0.455, 0.335), (0.480, 0.350), (0.468, 0.410), (0.490, 0.485)], 4))
    collar = S.put("towel", "mid", curve([(-0.185, 1.005), (-0.150, 0.955), (-0.045, 1.020), (0.060, 1.105), (0.085, 1.150), (0.030, 1.145), (-0.08, 1.085)], 5)); S.put("towel", "deep", curve([(-0.2, 0.985), (-0.15, 0.94), (-0.04, 1.01), (0.08, 1.11), (0.06, 1.125), (-0.06, 1.04)], 4), inside=collar)
    # her head looks down at the work
    turn = lambda g: affinity.translate(affinity.rotate(affinity.scale(g, 1.06, 1.06, origin=(0, 0)), 17, origin=(0, 0)), -0.135, 1.305); at = lambda *q: [turn(Point(*p)).coords[0] for p in q]
    face = S.put("skin", "mid", turn(curve([(-0.150, 0.145), (-0.180, 0.085), (-0.190, 0.040), (-0.172, 0.010), (-0.196, -0.030), (-0.233, -0.068), (-0.226, -0.086), (-0.188, -0.092), (-0.200, -0.112), (-0.182, -0.127), (-0.196, -0.143), (-0.178, -0.162), (-0.190, -0.188), (-0.172, -0.222), (-0.120, -0.232), (-0.045, -0.185), (0.020, -0.120), (0.10, -0.04), (0.08, 0.12), (-0.04, 0.20)], 5)))
    S.put("skin", "deep", turn(curve([(-0.172, -0.228), (-0.150, -0.190), (-0.095, -0.170), (-0.050, -0.110), (-0.045, -0.040), (-0.010, 0.02), (0.06, 0.0), (0.06, -0.20), (-0.10, -0.28)], 5)), inside=face); S.put("skin", "deep", turn(curve([(-0.186, 0.018), (-0.150, 0.022), (-0.118, 0.000), (-0.140, -0.022), (-0.168, -0.012)], 4)), inside=face); S.put("skin", "light", turn(curve([(-0.176, 0.120), (-0.150, 0.110), (-0.158, 0.060), (-0.20, 0.03), (-0.21, 0.09)], 4)), inside=face)
    S.ink_line("skin", *at((-0.190, -0.126), (-0.160, -0.128), (-0.138, -0.142)), w=0.014); S.ink_line("skin", *at((-0.178, -0.085), (-0.158, -0.080), (-0.146, -0.100), (-0.146, -0.118)), w=0.010); S.ink_line("skin", *at((-0.112, -0.040), (-0.092, -0.075), (-0.094, -0.110)), w=0.010)
    hair = S.put("hair", "mid", turn(curve([(-0.158, 0.130), (-0.120, 0.196), (-0.030, 0.232), (0.070, 0.218), (0.150, 0.150), (0.172, 0.055), (0.150, -0.045), (0.092, -0.110), (0.060, -0.075), (0.046, -0.010), (0.042, 0.045), (-0.006, 0.066), (-0.040, 0.040), (-0.062, 0.010), (-0.078, 0.060), (-0.115, 0.092)], 6))); S.put("hair", "light", turn(curve([(-0.13, 0.17), (-0.06, 0.205), (0.04, 0.205), (0.12, 0.15), (0.10, 0.135), (0.03, 0.172), (-0.05, 0.172), (-0.11, 0.148)], 5)), inside=hair); S.put("hair", "deep", turn(curve([(0.19, 0.06), (0.125, 0.04), (0.105, -0.03), (0.070, -0.06), (0.09, -0.14), (0.20, -0.05)], 5)), inside=hair)
    S.ink_line("hair", *at((-0.10, 0.112), (-0.01, 0.110), (0.09, 0.060), (0.140, -0.01)), w=0.010); S.ink_line("hair", *at((-0.07, 0.150), (0.03, 0.150), (0.12, 0.100)), w=0.010)
    ear = S.put("skin", "mid", turn(curve([(-0.030, -0.045), (-0.040, 0.000), (-0.022, 0.034), (0.014, 0.036), (0.030, 0.008), (0.010, -0.022), (-0.008, -0.055)], 4)), ink=0.012); S.put("skin", "deep", turn(curve([(-0.018, -0.018), (-0.020, 0.012), (0.006, 0.018), (0.010, 0.002)], 4)), inside=ear)
    bun = S.put("hair", "mid", turn(oval(0.205, 0.135, 0.085, 0.078))); S.put("hair", "light", turn(oval(0.190, 0.170, 0.055, 0.032)), inside=bun); S.put("hair", "deep", turn(oval(0.235, 0.085, 0.07, 0.04)), inside=bun); S.ink_line("hair", *at((0.145, 0.10), (0.20, 0.13), (0.27, 0.12)), w=0.010)
    S.put("band", "mid", bar(at((0.150, 0.235), (0.275, 0.045)), 0.034, 0.022), ink=0.008)
    # the lens: a short tube of brass with a glass, a strap round the head
    S.put("lens", "mid", LineString(at((-0.160, 0.020), (-0.06, 0.052), (0.05, 0.075), (0.158, 0.085))).buffer(0.013), edge=False); tube_ = S.put("brass", "mid", turn(Polygon([(-0.140, -0.030), (-0.214, -0.044), (-0.226, 0.040), (-0.152, 0.056)])), ink=0.011); S.put("brass", "deep", turn(box(-0.25, -0.06, -0.1, -0.008)), inside=tube_); S.put("lens", "light", turn(affinity.rotate(oval(-0.226, -0.002, 0.017, 0.046), 4)), ink=0.008)
    # the arm in front: shoulder, a fold at the elbow, the sleeve rolled up
    sleeve = S.put("coat", "mid", curve([(0.155, 0.975), (0.020, 1.010), (-0.095, 0.930), (-0.165, 0.790), (-0.265, 0.640), (-0.320, 0.535), (-0.255, 0.445), (-0.120, 0.470), (0.035, 0.560), (0.135, 0.720), (0.190, 0.870)], 7))
    S.put("coat", "deep", curve([(0.20, 0.93), (0.110, 0.860), (0.055, 0.730), (-0.030, 0.620), (-0.130, 0.545), (-0.240, 0.515), (-0.28, 0.42), (-0.10, 0.42), (0.08, 0.55), (0.22, 0.80)], 6), inside=sleeve); S.put("coat", "light", curve([(0.03, 1.02), (-0.050, 0.945), (-0.115, 0.820), (-0.215, 0.665), (-0.285, 0.555), (-0.34, 0.54), (-0.27, 0.68), (-0.17, 0.83), (-0.10, 0.96), (0.0, 1.03)], 6), inside=sleeve)
    S.put("coat", "deep", curve([(-0.215, 0.690), (-0.120, 0.655), (-0.055, 0.665), (-0.125, 0.635), (-0.235, 0.655)], 4), inside=sleeve); S.ink_line("coat", (-0.115, 0.475), (-0.085, 0.545), (-0.020, 0.600), w=0.013); S.ink_line("coat", (-0.055, 0.505), (0.010, 0.575), w=0.011)
    cuff = S.put("coat", "light", curve([(-0.345, 0.560), (-0.300, 0.600), (-0.265, 0.575), (-0.205, 0.465), (-0.215, 0.425), (-0.265, 0.420), (-0.320, 0.485)], 4)); S.put("coat", "mid", curve([(-0.22, 0.52), (-0.27, 0.47), (-0.28, 0.40), (-0.18, 0.40), (-0.18, 0.50)], 4), inside=cuff)
    fore = S.put("skin", "mid", curve([(-0.325, 0.540), (-0.400, 0.445), (-0.475, 0.365), (-0.440, 0.300), (-0.370, 0.330), (-0.245, 0.430)], 5)); S.put("skin", "deep", curve([(-0.22, 0.47), (-0.35, 0.385), (-0.450, 0.325), (-0.46, 0.27), (-0.2, 0.36)], 4), inside=fore)
    S.ink_line("brass", (-0.525, 0.300), (-0.668, 0.150), w=0.020); S.put("band", "mid", bar([(-0.490, 0.338), (-0.545, 0.280)], 0.046, 0.040), ink=0.010)
    S.put("skin", "mid", curve([(-0.425, 0.408), (-0.490, 0.400), (-0.552, 0.362), (-0.572, 0.312), (-0.530, 0.272), (-0.460, 0.268), (-0.408, 0.320)], 4), ink=0.012)
    for q in (((-0.548, 0.350), (-0.606, 0.318), (-0.612, 0.272)), ((-0.532, 0.312), (-0.580, 0.278), (-0.572, 0.238)), ((-0.492, 0.290), (-0.528, 0.250), (-0.512, 0.216))):
        S.put("skin", "mid", bar(q, 0.046, 0.034), ink=0.009)
    S.save("bathhouse_mender", "The old woman who mends arms in the steam (z 0: the floor she kneels on). Lay the files over each other at one spot.")


def steam():
    """Steam as a painter cuts it: round heads, three flat tones one can see through. A long bank on the water, a tall curl over it."""
    import random
    soft = lambda g, k: g.buffer(k).buffer(-2 * k).buffer(k)
    for name, seed, wide, high, n in (("bank_a", 3, 7.0, 1.0, 26), ("bank_b", 8, 5.2, 1.3, 22)):
        r = random.Random(seed); balls = []
        for i in range(n):
            u = -1 + 2 * (i + 0.5) / n; h = high * (1 - u * u) ** 0.55 * r.uniform(0.35, 1.0); balls.append(oval(u * wide / 2, h * 0.45, wide / n * r.uniform(1.1, 2.0), h * 0.55))
        body = soft(unary_union(balls + [oval(0, 0.05, wide * 0.52, 0.12)]), 0.05).intersection(box(-9, 0, 9, 9))
        inner = soft(affinity.translate(body, 0.10, -0.17 * high).intersection(body), 0.04); core = soft(affinity.translate(inner, 0.14, -0.20 * high).intersection(inner), 0.04)
        save(f"bathhouse_steam_{name}", "A bank of steam on the water.", dict(deep=[body.difference(inner).simplify(0.006)], mid=[inner.difference(core).simplify(0.006)], light=[core.simplify(0.006)]), bends=[{"what": "all of it breathes", "at": [0, 0.1], "way": [0, 1], "long": high, "degrees": 2.2, "seconds": 11, "late": 0.1 * seed}])
    for name, seed in (("curl_a", 5), ("curl_b", 12)):
        r = random.Random(seed); balls = []
        for i in range(30):
            t = i / 29; x = 0.42 * math.sin(t * 4.4 + seed) * (0.25 + t); w = 0.34 * math.sin(math.pi * min(1, t * 1.02 + 0.10)) ** 0.7 * r.uniform(0.6, 1.15); balls.append(oval(x + r.uniform(-0.1, 0.1), t * 3.6, w + 0.02, 0.24))
        body = soft(unary_union(balls), 0.045).intersection(box(-9, 0, 9, 9)); inner = soft(affinity.translate(body, 0.11, -0.10).intersection(body), 0.03)
        save(f"bathhouse_steam_{name}", "Steam that rises from the pool.", dict(deep=[body.difference(inner).simplify(0.006)], mid=[inner.simplify(0.006)]), bends=[{"what": "it leans", "at": [0, 0.2], "way": [0, 1], "long": 3.4, "degrees": 4.5, "seconds": 9 + seed % 5, "late": 0.13 * seed}])


def smoke():
    """What the chimney of the boiler room sends into the evening: thin flat ribbons, they bend over to the right, grow wide and fade. 1 is one cell."""
    import random
    for name, seed, far, up, wide in (("a", 4, 7.6, 2.0, 0.34), ("b", 9, 5.4, 1.1, 0.24)):
        r = random.Random(seed); n = 34; path = []
        for i in range(n + 1):
            t = i / n; path.append((far * t ** 1.25, up * (1 - (1 - t) ** 2.4) + 0.20 * math.sin(t * 9.5 + seed) * t, wide * (0.30 + 1.5 * t * (1.25 - t)) * (1 + 0.30 * math.sin(t * 17 + seed * 2)) * r.uniform(0.9, 1.12)))
        band = lambda a, b, k=1.0: unary_union([oval(x, z, w * k * 1.5, w * k) for x, z, w in path[round(a * n):round(b * n) + 1]]).buffer(0.10).buffer(-0.17).buffer(0.07).simplify(0.012)
        near, middle, whole = band(0, 0.40, 0.72), band(0, 0.72, 0.86), band(0, 1.0)
        save(f"bathhouse_smoke_{name}", "Smoke of the chimney, it drifts to the right.", dict(deep=[near.intersection(middle).intersection(whole)], mid=[middle.intersection(whole).difference(near)], light=[whole.difference(middle)]), bends=[{"what": "the wind carries it", "at": [0, 0.2], "way": [1, 0.25], "long": far, "degrees": 3.0, "seconds": 13 + seed % 5, "late": 0.07 * seed}])


# ================================================================== what hangs on the lines. All are 1 high, their upper edge is the line
def cloths():
    open_ = lambda pts, n=6: at_the_rim(pts, n); ink = 0.011
    def hang(name, about, body, folds, prints=(), pegs=(), swing=2.6, seconds=5.0, late=0.0):
        """A piece of cloth: folds are darker, prints lie over them, pegs hold it."""
        body = body.buffer(0).simplify(0.0024); fold = unary_union(folds).simplify(0.0026).intersection(body); light = unary_union(list(prints)).intersection(body) if prints else Polygon(); rim = unary_union([body.buffer(ink).difference(body), *[box(x - 0.012, 0.955, x + 0.012, 1.035) for x in pegs]]); over = body.difference(rim)
        save(f"bathhouse_cloth_{name}", about, dict(deep=[fold.intersection(over).difference(light)], mid=[over.difference(fold).difference(light)], light=[light.intersection(over)], line=[rim]), bends=[{"what": "the wind is in it", "at": [0, 1], "way": [0, -1], "long": 1.0, "degrees": swing, "seconds": seconds, "late": late}, {"what": "its lower half comes after", "at": [0, 0.55], "way": [0, -1], "long": 0.5, "degrees": swing * 1.5, "seconds": seconds, "late": late + 0.22}])
    wedge = lambda x, w0, w1, top, low, lean=0.0: Polygon(open_([(x - w0 / 2, top), (x - w0 / 2 - 0.008 + lean * 0.4, (top + low) / 2), (x - w1 / 2 + lean, low)]) + open_([(x + w1 / 2 + lean, low), (x + w0 / 2 + 0.006 + lean * 0.5, (top + low) / 2), (x + w0 / 2, top)])).buffer(0)
    def sheet(w, top, low, seed):
        import random
        r = random.Random(seed); n = 8; up = [(-w / 2 + w * i / n, 1 - (0.016 if i % 2 else 0.0) * top) for i in range(n + 1)]; dn = [(w * 0.50 - w * i / n + (0.012 if i in (0, n) else 0), low * (1 if i % 2 else -0.4) + r.uniform(0, 0.012)) for i in range(n + 1)]
        return Polygon(open_(up, 4) + open_(dn, 5)), [x for x, _ in up[::2]]
    b, g = sheet(0.86, 1, 0.022, 1)
    hang("a", "A large bath sheet on the line.", b, [wedge(-0.30, 0.012, 0.075, 0.97, -0.05, 0.02), wedge(-0.09, 0.016, 0.055, 0.98, 0.16, -0.01), wedge(0.08, 0.012, 0.085, 0.97, -0.05, 0.015), wedge(0.27, 0.014, 0.05, 0.97, 0.22, 0.01), wedge(0.40, 0.010, 0.05, 0.9, -0.05, -0.01)], pegs=g, seconds=5.4)
    b, g = sheet(0.62, 1, 0.020, 2); wave = []
    for row in range(3):                                                    # waves, as the bath prints them on its curtains
        for i in range(-3, 4):
            c = (i * 0.13 + (row % 2) * 0.065, 0.10 + 0.085 * row); wave += [Point(c).buffer(0.058, 4).difference(Point(c).buffer(0.044, 4)).intersection(box(-1, c[1], 1, 2)), Point(c).buffer(0.026, 3).difference(Point(c).buffer(0.013, 2)).intersection(box(-1, c[1], 1, 2))]
    hang("b", "A curtain of the bath with waves along its foot.", b, [wedge(-0.19, 0.012, 0.06, 0.97, -0.05, 0.01), wedge(0.02, 0.012, 0.055, 0.97, 0.30, 0.0), wedge(0.20, 0.012, 0.06, 0.97, -0.05, -0.01)], prints=wave, pegs=g, seconds=4.8, late=0.3)
    robe = Polygon(open_([(-0.38, 0.985), (-0.12, 1.0), (0.0, 0.985), (0.12, 1.0), (0.38, 0.985)], 3) + [(0.385, 0.62), (0.215, 0.60), (0.20, 0.50)] + open_([(0.225, 0.02), (0.11, 0.035), (0.0, 0.0), (-0.11, 0.03), (-0.225, 0.01)], 4) + [(-0.20, 0.50), (-0.215, 0.60), (-0.385, 0.62)])
    hang("c", "A light robe of the bath, hung up by its sleeves.", robe, [wedge(-0.13, 0.01, 0.05, 0.9, -0.05, 0.0), wedge(0.12, 0.01, 0.05, 0.55, -0.05, 0.01), Polygon([(0.0, 0.99), (0.03, 0.99), (0.055, 0.5), (0.05, 0.0), (0.02, 0.0), (0.025, 0.5)]), wedge(-0.30, 0.01, 0.04, 0.9, 0.62, 0.0), wedge(0.30, 0.01, 0.04, 0.9, 0.62, 0.0)], prints=[Polygon([(-0.19, 0.60), (0.195, 0.60), (0.19, 0.555), (-0.185, 0.555)])], pegs=(-0.33, 0.33), swing=3.4, seconds=4.4, late=0.55)
    b, g = sheet(0.62, 0.6, 0.02, 4)
    hang("d", "A small towel.", b, [wedge(-0.12, 0.014, 0.07, 0.97, -0.05, 0.01), wedge(0.14, 0.014, 0.07, 0.97, 0.1, 0.0)], prints=[box(-1, 0.12, 1, 0.155), box(-1, 0.18, 1, 0.195)], pegs=(-0.27, 0.27), swing=4.5, seconds=3.6, late=0.15)


# ================================================================== the two who lie in the bath: one pose, one movement
def at_the_rim(pts, n=7):
    """A smooth open line through the given points."""
    out = []
    for i in range(len(pts) - 1):
        a, b, c, d = (pts[min(max(i + k, 0), len(pts) - 1)] for k in (-1, 0, 1, 2))
        for j in range(n):
            t = j / n
            out.append(tuple(0.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3) for k in (0, 1)))
    return out + [pts[-1]]


def ribbon(pts, wide):
    """A band along a line; wide(t) is half its width at the share t of its length. Gives its outline and the lines across it."""
    P = at_the_rim(pts, 9); m = len(P) - 1; L, R = [], []
    for i, q in enumerate(P):
        a, b = P[max(i - 1, 0)], P[min(i + 1, m)]; k = math.hypot(b[0] - a[0], b[1] - a[1]); n = (-(b[1] - a[1]) / k, (b[0] - a[0]) / k); w = wide(i / m); L.append((q[0] + n[0] * w, q[1] + n[1] * w)); R.append((q[0] - n[0] * w, q[1] - n[1] * w))
    return L, R


def tail(pts, wide, bands, ink):
    """A tail that comes up out of the water, with dark rings. bands: (from, to) as shares of its length."""
    L, R = ribbon(pts, wide); m = len(L) - 1; k = lambda u: min(m, max(0, u * m)); mix = lambda a, b, t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
    def spot(u, v):
        i = min(m - 1, int(k(u))); t = k(u) - i; return mix(mix(L[i], L[i + 1], t), mix(R[i], R[i + 1], t), v)
    body = Polygon(L + R[::-1]).buffer(0).union(Point(*mix(L[-1], R[-1], 0.5)).buffer(wide(1.0), 10)); rim = body.buffer(ink).difference(body); out = lambda v: 0.028 * math.sin(math.pi * v)
    cut = lambda a, b: Polygon([spot(a + out(v / 6), v / 6) for v in range(7)] + [spot(a + (b - a) * q / 5, 1) for q in range(1, 5)] + [spot(b + out(v / 6) * 1.2, v / 6) for v in range(6, -1, -1)] + [spot(b + (a - b) * q / 5, 0) for q in range(1, 5)]).buffer(0)
    dark = unary_union([cut(a, b) for a, b in bands]).intersection(body); low = Polygon([spot(i / 30, 0.66) for i in range(31)] + [spot(i / 30, 1.1) for i in range(30, -1, -1)]).buffer(0)
    return dict(deep=dark, mid=body.difference(dark).intersection(low), light=body.difference(dark).difference(low), line=rim), body.union(rim)


OVER = box(-3, 0, 4, 4)                                                     # what the water leaves of them


def finish(name, about, layers, bends, high, **more):
    """Layers of tones, the last one on top, cut off where the water or the rim of the tub stands. high: its height, which becomes 1."""
    T, done = {t: [] for t in ("deep", "mid", "light", "line")}, Polygon(); big = lambda g: affinity.scale(g, 1 / high, 1 / high, origin=(0, 0))
    for tones, whole in layers[::-1]:
        for t, g in tones.items():
            T[t].append(big(g.difference(done).intersection(OVER)))
        done = done.union(whole)
    save(name, about, {t: [q for g in gs for q in polys(g.buffer(0)) if q.area > 2e-5 and not q.buffer(-0.0008).is_empty] for t, gs in T.items()}, bends=[dict(b, at=[v / high for v in b["at"]], long=b["long"] / high) for b in bends], rings=[], **more)
    return big(done.intersection(OVER))


BATH = [dict(what="head, a slow nod on the water", at=[-0.42, 0.10], way=[-1, 0.0], long=0.6, degrees=1.6, seconds=7, late=0.0), dict(what="tail", at=[0.98, 0.05], way=[1, 0.0], long=0.40, degrees=7, seconds=7, late=0.3)]


TURN, SIZE, HX, HIGH = 17, 1.16, -0.86, 0.58


def tiger_in_the_bath():
    """The tiger of the roofs lies in the pool: his own head (tiger.json), turned so that his chin lies on the water, his eyes shut; his own back, as far as the water leaves it; a new tail."""
    f, T = load("tiger")
    C = lambda X, Y: (-1.3284 + X * 0.000415, 0.8879 - Y * 0.000415)         # X, Y: dots of a large picture of his head
    head = Polygon([C(*q) for q in ((505, 90), (645, 178), (700, 140), (810, 113), (945, 116), (985, 133), (1131, 44), (1178, 100), (1208, 160), (1217, 208), (1180, 311), (1330, 353), (1280, 363), (1462, 475), (1461, 560), (1480, 656), (1443, 666), (1427, 712), (1356, 888), (1300, 874), (1170, 889), (1125, 1100), (900, 1230), (700, 1300), (100, 1400), (-60, 1400), (-60, 900), (250, 640), (470, 120))])
    chin = C(620, 1235)
    lay = lambda g: affinity.translate(affinity.scale(affinity.rotate(affinity.translate(g, -chin[0], -chin[1]), -TURN, origin=(0, 0)), SIZE, SIZE, origin=(0, 0)), HX, -0.012)
    eye = Polygon([C(*q) for q in ((582, 655), (600, 655), (640, 638), (676, 628), (690, 650), (668, 700), (640, 720), (605, 716), (590, 690))]).buffer(0.003); far = Point(*C(381, 737)).buffer(0.0062)
    lid = Polygon([C(*q) for q in ((556, 686), (600, 704), (640, 700), (684, 668), (716, 630), (704, 684), (662, 728), (610, 738), (574, 718))])
    H = {t: unary_union([g.intersection(head) for g in gs]).difference(unary_union([eye, far, lid])) for t, gs in T.items()}
    H["deep"] = H["deep"].union(eye.union(far)).difference(lid); H["line"] = H["line"].union(lid)
    H = {t: lay(g).buffer(0) for t, g in H.items()}; hole = unary_union([Polygon(q.exterior) for q in polys(unary_union(list(H.values())).buffer(0.0012).buffer(-0.0012))])
    # his back: what lies over CUT, a little higher than it is long
    CUT, UP, LONG, X0 = 0.632, 1.58, 0.98, -0.97
    over = box(-1.02, CUT, 0.60, 2).difference(Polygon([(0.357, 1.2), (0.357, 0.932), (0.395, 0.885), (0.437, 0.795), (0.480, 0.690), (0.506, 0.55), (0.9, 0.5), (0.9, 1.2)]))
    move = lambda g: affinity.translate(affinity.scale(affinity.translate(g, -X0, -CUT), LONG, UP, origin=(0, 0)), HX - 0.02, 0)
    back = {t: move(unary_union([g.intersection(over).difference(head) for g in gs])) for t, gs in T.items()}; whole = unary_union(list(back.values())).buffer(0)
    edge = at_the_rim([((x - X0) * LONG + HX - 0.02, (z - CUT) * UP) for x, z in ((0.360, 0.926), (0.395, 0.885), (0.437, 0.795), (0.480, 0.690), (0.506, 0.55))], 5); rim = LineString(edge).buffer(0.0085, 3); whole = whole.union(rim); back = {t: (g.union(rim) if t == "line" else g.difference(rim)) for t, g in back.items()}
    t, tw = tail(TAIL, lambda u: 0.056 - 0.012 * u, [(a, a + 0.085) for a in (0.10, 0.27, 0.44, 0.60, 0.76, 0.92)], 0.0075)
    return finish("bathhouse_tiger", "The tiger of the roofs in the bath, chin on the water. His head and his back are those of tiger.json. The cat in the tub (bathhouse_cat) lies the same way and moves the same way.", [(t, tw), (back, whole), (H, hole)], BATH, HIGH, mist=0.5, net=0)


TAIL = [(0.80, -0.12), (0.80, 0.08), (0.85, 0.27), (0.97, 0.365), (1.10, 0.325), (1.155, 0.215), (1.125, 0.135)]


def cat_in_the_tub():
    """The cat sleeps in its tub as he lies in the pool: chin on the rim, eyes shut, a high shoulder, a long back, the tail a hook. But it is a cat: a short round head seen from the side, one ear up and one folded, one paw over the rim."""
    S = Sheet(0.019); ink = lambda *pts, w=0.016, inside=None: S.ink_line("fur", *at_the_rim(pts, 4), w=w, inside=inside)
    # the tail, with dark rings
    t, tw = tail(TAIL, lambda u: 0.066 - 0.016 * u, [(a, a + 0.085) for a in (0.10, 0.27, 0.44, 0.60, 0.76, 0.92)], 0.0)
    T = S.put("fur", "light", tw); S.put("fur", "mid", t["mid"], inside=T); S.put("fur", "deep", t["deep"], inside=T)
    # its back, low and round, with bands that taper off downwards and lean with the body
    L = at_the_rim([(-0.70, -0.1), (-0.66, 0.16), (-0.57, 0.36), (-0.43, 0.49), (-0.27, 0.535), (-0.08, 0.495), (0.12, 0.475), (0.31, 0.515), (0.47, 0.485), (0.60, 0.36), (0.665, 0.15), (0.67, -0.1)], 9); n = len(L)
    body = S.put("fur", "light", Polygon(L).buffer(0))
    S.put("fur", "mid", curve([(-0.75, 0.24), (-0.52, 0.20), (-0.36, 0.25), (-0.18, 0.16), (0.02, 0.13), (0.16, 0.20), (0.24, 0.13), (0.42, 0.10), (0.56, 0.16), (0.72, 0.20), (0.72, -0.2), (-0.75, -0.2)], 5), inside=body)
    for u, w, far, a, b in ((0.395, 0.019, 0.24, -0.010, 0.030), (0.455, 0.024, 0.32, 0.020, 0.055), (0.515, 0.020, 0.20, 0.030, 0.055), (0.570, 0.025, 0.31, 0.040, 0.060), (0.625, 0.020, 0.20, 0.040, 0.055), (0.680, 0.026, 0.33, 0.050, 0.050), (0.735, 0.022, 0.22, 0.045, 0.030), (0.790, 0.026, 0.33, 0.045, 0.005), (0.845, 0.022, 0.20, 0.020, -0.030), (0.895, 0.020, 0.17, -0.030, -0.075)):
        x, z = L[round(u * (n - 1))]; A, R = ribbon([(x - 0.012, z + 0.03), (x + a * 0.7, z - far * 0.3), (x + a, z - far * 0.65), (x + b, z - far)], lambda q, w=w: 0.0008 + w * (1 - q) ** 0.55); S.put("fur", "deep", Polygon(A + R[::-1]).buffer(0), inside=body)
    ink((0.40, 0.395), (0.29, 0.36), (0.225, 0.26), (0.215, 0.13), (0.24, 0.02), inside=body); ink((-0.47, 0.30), (-0.40, 0.22), (-0.385, 0.10), (-0.41, 0.0), inside=body)
    # the head
    far = S.put("fur", "mid", curve([(-0.985, 0.300), (-0.990, 0.385), (-0.968, 0.462), (-0.930, 0.478), (-0.870, 0.440), (-0.820, 0.370), (-0.88, 0.30)], 4))      # the far ear, its tip folded over
    S.put("fur", "light", Polygon([(-0.995, 0.395), (-0.962, 0.475), (-0.925, 0.480), (-0.935, 0.410)]), inside=far); S.ink_line("fur", (-0.984, 0.398), (-0.930, 0.408), (-0.922, 0.462), w=0.012)
    head = S.put("fur", "light", curve([(-1.066, 0.132), (-1.052, 0.188), (-1.022, 0.262), (-0.960, 0.345), (-0.860, 0.392), (-0.745, 0.378), (-0.645, 0.305), (-0.598, 0.195), (-0.625, 0.095), (-0.705, 0.030), (-0.820, 0.008), (-0.930, 0.008), (-1.015, 0.020), (-1.052, 0.055), (-1.076, 0.098)], 6))
    S.put("fur", "mid", curve([(-0.61, 0.40), (-0.675, 0.28), (-0.71, 0.17), (-0.79, 0.095), (-0.90, 0.060), (-0.97, -0.03), (-0.60, -0.06), (-0.5, 0.2)], 5), inside=head)
    for q in (((-0.975, 0.37), (-0.935, 0.305), (-0.895, 0.262)), ((-0.895, 0.41), (-0.862, 0.335), (-0.825, 0.285)), ((-0.59, 0.235), (-0.660, 0.220), (-0.725, 0.235)), ((-0.60, 0.145), (-0.670, 0.135), (-0.735, 0.150))):
        A, R = ribbon(q, lambda k: 0.001 + 0.022 * (1 - k) ** 0.6); S.put("fur", "deep", Polygon(A + R[::-1]).buffer(0), inside=head)
    S.put("cream", "mid", curve([(-1.10, 0.115), (-1.030, 0.135), (-0.965, 0.120), (-0.930, 0.070), (-0.945, 0.015), (-1.00, -0.02), (-1.10, 0.0)], 5), inside=head)
    ear = S.put("fur", "light", curve([(-0.840, 0.360), (-0.815, 0.440), (-0.750, 0.548), (-0.725, 0.548), (-0.675, 0.450), (-0.640, 0.320), (-0.675, 0.290), (-0.760, 0.320)], 4)); S.put("fur", "deep", curve([(-0.785, 0.385), (-0.765, 0.440), (-0.733, 0.495), (-0.700, 0.430), (-0.690, 0.350), (-0.735, 0.350)], 4), inside=ear); S.put("fur", "light", curve([(-0.845, 0.368), (-0.75, 0.358), (-0.655, 0.318), (-0.665, 0.285), (-0.76, 0.30), (-0.84, 0.325)], 4), edge=False)
    ink((-0.982, 0.222), (-0.944, 0.198), (-0.894, 0.202), (-0.856, 0.230), w=0.021); S.put("fur", "line", curve([(-1.080, 0.128), (-1.046, 0.146), (-1.026, 0.130), (-1.050, 0.100), (-1.078, 0.106)], 4), edge=False); ink((-1.050, 0.098), (-1.030, 0.066), (-0.972, 0.060), w=0.012)
    S.save("bathhouse_cat", "The cat asleep in the wooden tub, chin on its rim: it lies and moves as the tiger of light in the pool does (bathhouse_tiger).", high=HIGH, bends=BATH, fine=0.0052)
    S = Sheet(0.019)
    paw = S.put("fur", "light", curve([(-0.085, 0.16), (-0.080, 0.03), (-0.083, -0.07), (-0.098, -0.15), (-0.085, -0.215), (-0.010, -0.235), (0.055, -0.215), (0.070, -0.150), (0.062, -0.05), (0.075, 0.06), (0.10, 0.16)], 5)); S.put("fur", "mid", curve([(0.02, 0.2), (0.022, 0.0), (0.028, -0.14), (0.06, -0.25), (0.12, -0.2), (0.14, 0.2)], 4), inside=paw)
    for z in (0.085, 0.005):
        S.put("fur", "deep", Polygon([(-0.12, z + 0.035), (0.02, z + 0.012), (0.02, z - 0.002), (-0.12, z - 0.012)]), inside=paw)
    S.put("cream", "mid", curve([(-0.12, -0.135), (-0.02, -0.120), (0.09, -0.135), (0.09, -0.27), (-0.12, -0.27)], 4), inside=paw); S.ink_line("fur", (-0.035, -0.222), (-0.035, -0.180), w=0.012); S.ink_line("fur", (0.018, -0.222), (0.016, -0.180), w=0.012)
    S.put("fur", "light", box(-0.066, 0.06, 0.020, 0.2), edge=False); S.put("fur", "mid", box(0.020, 0.06, 0.066, 0.2), edge=False); S.put("fur", "deep", Polygon([(-0.066, 0.113), (0.02, 0.097), (0.02, 0.083), (-0.066, 0.073)]), edge=False)
    for q in S.all:
        q[2] = q[2].difference(box(-1, 0.135, 1, 1))
    S.save("bathhouse_cat_paw", "One paw of the sleeping cat hangs over the rim of the tub.", high=HIGH, cut=False, fine=0.0045)


if __name__ == "__main__":
    tiger_in_the_bath(); cat_in_the_tub(); bather(); mender(); steam(); smoke(); cloths()
